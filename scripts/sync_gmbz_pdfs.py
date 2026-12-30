#!/usr/bin/env python3
"""
一键同步 gmbz.org.cn 最新密码行业标准：
1. 拉取最新 normsearch.json 元数据（可选 --offline 使用本地缓存）
2. 拼接 http://www.gmbz.org.cn/file/{NORM_APP_ADDR} 自动下载本地缺失的 PDF
3. 按 GM/T、GM/Z、GM/Y 及现行/废止状态自动归入对应目录
4. 若下载了同编号新年份版本，自动将旧版归档至「GMT 密码行业标准（废止）」

用法:
    python scripts/sync_gmbz_pdfs.py
    python scripts/sync_gmbz_pdfs.py --dry-run
    python scripts/sync_gmbz_pdfs.py --offline --dry-run
"""
import argparse
import os
import re
import shutil
import urllib.request

import pypdfium2 as pdfium

from build_assets import scan_pdfs
from config import REPO_ROOT
from fetch_remote_metadata import BASE_ORIGIN, REFERER, USER_AGENT, create_gmbz_opener, run_fetch
from metadata_utils import (
    clean_text,
    extract_year,
    load_remote_metadata,
    normalize_standard_code,
    standard_code_to_filename_prefix,
)

DIR_GMT_ACTIVE = os.path.join(REPO_ROOT, "GMT 密码行业标准（现行）")
DIR_GMZ_ACTIVE = os.path.join(REPO_ROOT, "GMZ 密码行业指导性标准")
DIR_GMY_ACTIVE = os.path.join(REPO_ROOT, "GMY 密码行业研究报告")
DIR_DEPRECATED = os.path.join(REPO_ROOT, "GMT 密码行业标准（废止）")


def sanitize_filename_title(title: str) -> str:
    text = clean_text(title)
    text = text.replace("/", "／").replace("\\", "＼").replace(":", "：")
    text = re.sub(r'[<>"|?*]', "", text)
    return re.sub(r"\s+", " ", text).strip()


def pick_target_dir(standard_code: str, status_label: str, is_older_than_existing: bool) -> str:
    if status_label == "废止" or is_older_than_existing:
        return DIR_DEPRECATED
    if standard_code.startswith("GM/Z"):
        return DIR_GMZ_ACTIVE
    if standard_code.startswith("GM/Y"):
        return DIR_GMY_ACTIVE
    return DIR_GMT_ACTIVE


def split_base_and_year(code: str) -> tuple[str, int]:
    norm = normalize_standard_code(code)
    if not norm:
        return "", 0
    base = re.sub(r"-(?:19|20)\d{2}$", "", norm)
    yr_str = extract_year(norm)
    return base, int(yr_str) if yr_str.isdigit() else 0


def sync_pdfs(offline: bool = False, dry_run: bool = False):
    if not offline:
        run_fetch()

    payload = load_remote_metadata()
    if not payload:
        raise RuntimeError("未找到远端元数据快照，请先运行 fetch_remote_metadata.py")

    records = payload.get("records", [])
    local_pdfs = scan_pdfs()

    local_by_code: dict[str, list[dict]] = {}
    local_by_base: dict[str, list[dict]] = {}
    for item in local_pdfs:
        code = normalize_standard_code(item["standardCode"])
        if not code:
            continue
        local_by_code.setdefault(code, []).append(item)
        base, _ = split_base_and_year(code)
        if base:
            local_by_base.setdefault(base, []).append(item)

    missing_with_pdf = []
    missing_without_pdf = []

    for rec in records:
        code = normalize_standard_code(rec.get("standardCode"))
        if not code or code in local_by_code:
            continue
        if rec.get("remotePdfPath"):
            missing_with_pdf.append(rec)
        else:
            missing_without_pdf.append(rec)

    print(f"\n[AUDIT] 远端有效记录: {len(records)} 条")
    print(f"[AUDIT] 本地缺失且可下载 PDF: {len(missing_with_pdf)} 条")
    print(f"[AUDIT] 官网尚未上传 PDF: {len(missing_without_pdf)} 条")
    for rec in missing_without_pdf:
        print(f"  - [官网未上传] {rec.get('standardCode')} {rec.get('title')}")

    if not missing_with_pdf:
        print("[OK] 本地标准库已与 gmbz.org.cn 最新可下载文件完全同步！")
        return

    opener = None if dry_run else create_gmbz_opener()

    for rec in missing_with_pdf:
        code = normalize_standard_code(rec["standardCode"])
        base, new_year = split_base_and_year(code)
        existing_same_base = local_by_base.get(base, [])
        max_existing_year = max(
            (split_base_and_year(x["standardCode"])[1] for x in existing_same_base),
            default=0,
        )
        is_older = bool(new_year and max_existing_year and new_year < max_existing_year)
        target_dir = pick_target_dir(code, rec.get("statusLabel", ""), is_older)
        fname_prefix = standard_code_to_filename_prefix(code)
        safe_title = sanitize_filename_title(rec.get("title", ""))
        filename = f"{fname_prefix} {safe_title}.pdf" if safe_title else f"{fname_prefix}.pdf"
        dst_path = os.path.join(target_dir, filename)
        pdf_url = f"{BASE_ORIGIN}/file/{rec['remotePdfPath']}"

        if dry_run:
            print(f"[DRY-RUN] 下载 {pdf_url} -> {os.path.relpath(dst_path, REPO_ROOT)}")
        else:
            os.makedirs(target_dir, exist_ok=True)
            req = urllib.request.Request(
                pdf_url,
                headers={"User-Agent": USER_AGENT, "Referer": REFERER},
            )
            with opener.open(req, timeout=60) as resp:
                pdf_bytes = resp.read()
            if not pdf_bytes.startswith(b"%PDF-"):
                raise RuntimeError(f"下载内容不是有效 PDF: {code} ({pdf_url})")
            with open(dst_path, "wb") as f:
                f.write(pdf_bytes)
            doc = pdfium.PdfDocument(dst_path)
            pages = len(doc)
            doc.close()
            print(f"[DOWNLOADED] {os.path.relpath(dst_path, REPO_ROOT)} ({len(pdf_bytes)/1024:.1f} KB, {pages} 页)")

        # 若新下载版本比现行目录中的同编号旧版年份更新，自动将旧版归档至废止目录
        if target_dir != DIR_DEPRECATED and new_year > 0:
            for old_item in existing_same_base:
                _, old_year = split_base_and_year(old_item["standardCode"])
                if old_item["category"] in ("gmt", "gmz", "gmy") and 0 < old_year < new_year:
                    archived_path = os.path.join(DIR_DEPRECATED, old_item["filename"])
                    if dry_run:
                        print(f"[DRY-RUN] 归档旧版 {old_item['rel_path']} -> {os.path.relpath(archived_path, REPO_ROOT)}")
                    elif os.path.exists(old_item["abs_path"]):
                        os.makedirs(DIR_DEPRECATED, exist_ok=True)
                        shutil.move(old_item["abs_path"], archived_path)
                        print(f"[ARCHIVED] {old_item['rel_path']} -> {os.path.relpath(archived_path, REPO_ROOT)}")


def main():
    parser = argparse.ArgumentParser(description="同步 gmbz.org.cn 缺失的 PDF 标准文件并自动分类")
    parser.add_argument("--offline", action="store_true", help="使用本地已缓存的远端元数据快照")
    parser.add_argument("--dry-run", action="store_true", help="仅预览将要下载和归档的文件")
    args = parser.parse_args()
    sync_pdfs(offline=args.offline, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
