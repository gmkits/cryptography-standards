#!/usr/bin/env python3
"""
GB/T 密码国家标准导入、新旧版本自动归档与 2024—2026 新标审计脚本

核心功能:
1. --audit: 对照 2024—2026 年 SAC/TC260 发布的 24 项新制定/修订密码国标清单（Issue #7），
   输出当前已补齐、待补新版、已归档旧版的完整进度表。
2. --import-dir <目录>: 扫描指定下载目录中的 GB/T PDF（支持从文件名或 PDF 前两页提取标准号），
   规范化命名为「GBT <编号>-<年份> <标准名称>.pdf」并导入「GBT 密码国家标准/」。
3. 自动旧版归档（默认执行）: 扫描「GBT 密码国家标准/」，若同一标准基础号（如 GB/T 35275）
   同时存在新版与旧版年份，自动将旧版无损移入「GBT 密码国家标准（废止）/」。
4. --archive-superseded-now: 不等待新版入库，立即将已知已被 2024—2026 新版替代的存量旧国标移入废止目录。

用法:
    python3 scripts/archive_gbt_pdfs.py --audit
    python3 scripts/archive_gbt_pdfs.py --dry-run
    python3 scripts/archive_gbt_pdfs.py --import-dir ~/Downloads
"""
from __future__ import annotations

import argparse
import os
import re
import shutil

import pypdfium2 as pdfium

from build_assets import parse_filename
from config import REPO_ROOT
from metadata_utils import (
    clean_text,
    extract_year,
    normalize_standard_code,
    standard_code_to_filename_prefix,
)

DIR_GBT_ACTIVE = os.path.join(REPO_ROOT, "GBT 密码国家标准")
DIR_GBT_DEPRECATED = os.path.join(REPO_ROOT, "GBT 密码国家标准（废止）")

# 2024—2026 密码国家标准追踪注册表（同步 Issue #7: https://github.com/gmkits/cryptography-standards/issues/7）
KNOWN_2024_2026_GBT_UPDATES = [
    # 一、修订替代存量国标（15 项：7 项自主制定已全数补齐 + 8 项 ISO/IEC 采标受版权限制官网无免费 PDF）
    {"code": "GB/T 35275-2026", "title": "网络安全技术 SM2密码算法加密签名消息格式", "pub": "2026-04-30", "imp": "2026-11-01", "replaces": "GB/T 35275-2017", "downloadable": True},
    {"code": "GB/T 33560-2026", "title": "网络安全技术 密码应用标识", "pub": "2026-05-25", "imp": "2026-12-01", "replaces": "GB/T 33560-2017", "downloadable": True},
    {"code": "GB/T 32915-2026", "title": "网络安全技术 二元序列随机性检测方法", "pub": "2026-05-25", "imp": "2026-12-01", "replaces": "GB/T 32915-2016", "downloadable": True},
    {"code": "GB/T 19713-2025", "title": "网络安全技术 公钥基础设施 在线证书状态协议", "pub": "2025-02-28", "imp": "2025-09-01", "replaces": "GB/T 19713-2005", "downloadable": True},
    {"code": "GB/T 19714-2025", "title": "网络安全技术 公钥基础设施 证书管理协议", "pub": "2025-08-01", "imp": "2026-02-01", "replaces": "GB/T 19714-2005", "downloadable": True},
    {"code": "GB/T 19771-2025", "title": "网络安全技术 公钥基础设施 PKI组件最小互操作规范", "pub": "2025-08-01", "imp": "2026-02-01", "replaces": "GB/T 19771-2005", "downloadable": True},
    {"code": "GB/T 20520-2025", "title": "网络安全技术 公钥基础设施 时间戳规范", "pub": "2025-08-01", "imp": "2026-02-01", "replaces": "GB/T 20520-2006", "downloadable": True},
    {"code": "GB/T 15843.2-2024", "title": "网络安全技术 实体鉴别 第2部分：采用鉴别式加密的机制", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "GB/T 15843.2-2017", "downloadable": False, "adopt": "MOD ISO/IEC 9798-2:2019"},
    {"code": "GB/T 15843.4-2024", "title": "网络安全技术 实体鉴别 第4部分：采用密码校验函数的机制", "pub": "2024-03-15", "imp": "2024-10-01", "replaces": "GB/T 15843.4-2008", "downloadable": False, "adopt": "MOD ISO/IEC 9798-4:1999"},
    {"code": "GB/T 15852.2-2024", "title": "网络安全技术 消息鉴别码 第2部分：采用专门设计的杂凑函数的机制", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "GB/T 15852.2-2012", "downloadable": False, "adopt": "MOD ISO/IEC 9797-2:2021"},
    {"code": "GB/T 17903.1-2024", "title": "信息技术 安全技术 抗抵赖 第1部分：概述", "pub": "2024-03-15", "imp": "2024-10-01", "replaces": "GB/T 17903.1-2008", "downloadable": False, "adopt": "IDT ISO/IEC 13888-1:2020"},
    {"code": "GB/T 17903.3-2024", "title": "信息技术 安全技术 抗抵赖 第3部分：采用非对称技术的机制", "pub": "2024-03-15", "imp": "2024-10-01", "replaces": "GB/T 17903.3-2008", "downloadable": False, "adopt": "MOD ISO/IEC 13888-3:2020"},
    {"code": "GB/T 18238.1-2024", "title": "网络安全技术 杂凑函数 第1部分：总则", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "GB/T 18238.1-2000", "downloadable": False, "adopt": "MOD ISO/IEC 10118-1:2016"},
    {"code": "GB/T 18238.2-2024", "title": "网络安全技术 杂凑函数 第2部分：采用分组密码的杂凑函数", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "GB/T 18238.2-2002", "downloadable": False, "adopt": "MOD ISO/IEC 10118-2:2010"},
    {"code": "GB/T 18238.3-2024", "title": "网络安全技术 杂凑函数 第3部分：专门设计的杂凑函数", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "GB/T 18238.3-2002", "downloadable": False, "adopt": "MOD ISO/IEC 10118-3:2018"},
    # 二、全新制定国标（9 项：6 项自主制定已全数补齐 + 3 项 ISO/IEC 采标受版权限制官网无免费 PDF）
    {"code": "GB/T 47471-2026", "title": "网络安全技术 SM9密码算法加密签名消息格式", "pub": "2026-04-30", "imp": "2026-11-01", "replaces": "", "downloadable": True},
    {"code": "GB/T 47687-2026", "title": "网络安全技术 秘密分享技术机制", "pub": "2026-05-25", "imp": "2026-12-01", "replaces": "", "downloadable": False, "adopt": "NEQ ISO/IEC 19592-1:2016, 19592-2:2017"},
    {"code": "GB/T 47679.1-2026", "title": "网络安全技术 量子密钥分发的安全要求、测试和评估方法 第1部分：要求", "pub": "2026-05-25", "imp": "2026-12-01", "replaces": "", "downloadable": False, "adopt": "IDT ISO/IEC 23837-1:2023"},
    {"code": "GB/T 47679.2-2026", "title": "网络安全技术 量子密钥分发的安全要求、测试和评估方法 第2部分：测试和评估方法", "pub": "2026-05-25", "imp": "2026-12-01", "replaces": "", "downloadable": False, "adopt": "IDT ISO/IEC 23837-2:2023"},
    {"code": "GB/T 46795-2025", "title": "网络安全技术 公钥密码应用技术体系框架", "pub": "2025-12-02", "imp": "2026-07-01", "replaces": "", "downloadable": True},
    {"code": "GB/T 46798-2025", "title": "网络安全技术 标识密码认证系统密码及其相关安全技术要求", "pub": "2025-12-02", "imp": "2026-07-01", "replaces": "", "downloadable": True},
    {"code": "GB/T 45230-2025", "title": "数据安全技术 机密计算通用框架", "pub": "2025-01-24", "imp": "2025-08-01", "replaces": "", "downloadable": True},
    {"code": "GB/T 45112-2024", "title": "基于LTE的车联网无线通信技术 安全证书管理系统技术要求", "pub": "2024-09-29", "imp": "2025-04-01", "replaces": "", "downloadable": True},
    {"code": "GB/T 43779-2024", "title": "网络安全技术 基于密码令牌的主叫用户可信身份鉴别技术规范", "pub": "2024-04-25", "imp": "2024-11-01", "replaces": "", "downloadable": True},
]

KNOWN_BY_CODE = {item["code"]: item for item in KNOWN_2024_2026_GBT_UPDATES}
SUPERSEDED_MAP = {
    item["replaces"]: item["code"]
    for item in KNOWN_2024_2026_GBT_UPDATES
    if item["replaces"]
}


def sanitize_filename_title(title: str) -> str:
    text = clean_text(title)
    text = text.replace("/", "／").replace("\\", "＼").replace(":", "：")
    text = re.sub(r'[<>"|?*]', "", text)
    return re.sub(r"\s+", " ", text).strip()


def split_base_and_year(code: str) -> tuple[str, int]:
    norm = normalize_standard_code(code)
    if not norm:
        return "", 0
    base = re.sub(r"-(?:19|20)\d{2}$", "", norm)
    yr_str = extract_year(norm)
    return base, int(yr_str) if yr_str.isdigit() else 0


def scan_dir_gbt(folder: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if not os.path.isdir(folder):
        return out
    for fname in sorted(os.listdir(folder)):
        if not fname.lower().endswith(".pdf"):
            continue
        abs_path = os.path.join(folder, fname)
        code, title, year = parse_filename(fname)
        norm_code = normalize_standard_code(code)
        if norm_code:
            out[norm_code] = {
                "code": norm_code,
                "title": title,
                "year": year,
                "filename": fname,
                "abs_path": abs_path,
            }
    return out


def detect_gbt_code_from_pdf(pdf_path: str) -> tuple[str, str]:
    """从文件名或 PDF 前两页文本中识别 GB/T 标准号与标题。"""
    fname = os.path.basename(pdf_path).replace("+", " ")
    code, title, _ = parse_filename(fname)
    norm_code = normalize_standard_code(code)
    if norm_code and norm_code.startswith("GB/"):
        known = KNOWN_BY_CODE.get(norm_code)
        return norm_code, (known["title"] if known else title)

    try:
        doc = pdfium.PdfDocument(pdf_path)
        head_text = ""
        for idx in range(min(2, len(doc))):
            head_text += "\n" + (doc[idx].get_textpage().get_text_range() or "")
        doc.close()
        m = re.search(r"GB\s*/?\s*[TZ]\s*[\d.]+\s*[-—–−－]\s*(?:19|20)\d{2}", head_text, re.I)
        if m:
            norm_code = normalize_standard_code(m.group(0))
            known = KNOWN_BY_CODE.get(norm_code)
            return norm_code, (known["title"] if known else "")
    except Exception:
        pass
    return "", ""


def import_gbt_from_dir(import_dir: str, dry_run: bool = False) -> int:
    import_dir = os.path.expanduser(import_dir)
    if not os.path.isdir(import_dir):
        raise FileNotFoundError(f"导入目录不存在: {import_dir}")

    existing_active = scan_dir_gbt(DIR_GBT_ACTIVE)
    existing_dep = scan_dir_gbt(DIR_GBT_DEPRECATED)
    imported = 0

    for fname in sorted(os.listdir(import_dir)):
        if not fname.lower().endswith(".pdf"):
            continue
        src_path = os.path.join(import_dir, fname)
        code, detected_title = detect_gbt_code_from_pdf(src_path)
        if not code or not code.startswith("GB/"):
            continue
        if code in existing_active or code in existing_dep:
            continue

        prefix = standard_code_to_filename_prefix(code)
        safe_title = sanitize_filename_title(detected_title)
        target_name = f"{prefix} {safe_title}.pdf" if safe_title else f"{prefix}.pdf"
        dst_path = os.path.join(DIR_GBT_ACTIVE, target_name)

        if dry_run:
            print(f"[DRY-RUN IMPORT] {src_path} -> {os.path.relpath(dst_path, REPO_ROOT)}")
        else:
            os.makedirs(DIR_GBT_ACTIVE, exist_ok=True)
            shutil.copy2(src_path, dst_path)
            print(f"[IMPORTED] {code} -> {os.path.relpath(dst_path, REPO_ROOT)}")
        imported += 1

    return imported


def sync_gbt_archives(dry_run: bool = False, archive_superseded_now: bool = False) -> int:
    os.makedirs(DIR_GBT_DEPRECATED, exist_ok=True)
    active = scan_dir_gbt(DIR_GBT_ACTIVE)
    by_base: dict[str, list[tuple[int, dict]]] = {}
    for code, item in active.items():
        base, yr = split_base_and_year(code)
        if base and yr:
            by_base.setdefault(base, []).append((yr, item))

    archived = 0
    # 1. 同标准基础号存在新旧多个年份时，自动归档所有旧年份版本
    for base, versions in sorted(by_base.items()):
        if len(versions) <= 1:
            continue
        versions.sort(key=lambda x: x[0])
        newest_yr, newest_item = versions[-1]
        for old_yr, old_item in versions[:-1]:
            dst_path = os.path.join(DIR_GBT_DEPRECATED, old_item["filename"])
            if dry_run:
                print(
                    f"[DRY-RUN ARCHIVE] {old_item['code']} (被同库 {newest_item['code']} 替代) "
                    f"-> {os.path.relpath(dst_path, REPO_ROOT)}"
                )
            else:
                shutil.move(old_item["abs_path"], dst_path)
                print(
                    f"[ARCHIVED] {old_item['code']} (被 {newest_item['code']} 替代) "
                    f"-> {os.path.relpath(dst_path, REPO_ROOT)}"
                )
            archived += 1

    # 2. 可选强制模式：不等新版入库，直接将已知被 2024—2026 新版替代的旧国标移入废止目录
    if archive_superseded_now:
        active = scan_dir_gbt(DIR_GBT_ACTIVE)
        for old_code, new_code in sorted(SUPERSEDED_MAP.items()):
            if old_code in active:
                old_item = active[old_code]
                dst_path = os.path.join(DIR_GBT_DEPRECATED, old_item["filename"])
                if dry_run:
                    print(
                        f"[DRY-RUN FORCE ARCHIVE] {old_code} (官方已发布 {new_code}) "
                        f"-> {os.path.relpath(dst_path, REPO_ROOT)}"
                    )
                else:
                    shutil.move(old_item["abs_path"], dst_path)
                    print(
                        f"[FORCE ARCHIVED] {old_code} (官方已发布 {new_code}) "
                        f"-> {os.path.relpath(dst_path, REPO_ROOT)}"
                    )
                archived += 1

    return archived


def run_audit():
    active = scan_dir_gbt(DIR_GBT_ACTIVE)
    deprecated = scan_dir_gbt(DIR_GBT_DEPRECATED)

    collected_new = [x for x in KNOWN_2024_2026_GBT_UPDATES if x["code"] in active]
    open_dl_total = [x for x in KNOWN_2024_2026_GBT_UPDATES if x["downloadable"]]
    open_dl_done = [x for x in open_dl_total if x["code"] in active]
    archived_old = [x for x in KNOWN_2024_2026_GBT_UPDATES if x["replaces"] and x["replaces"] in deprecated]
    retained_old = [x for x in KNOWN_2024_2026_GBT_UPDATES if x["replaces"] and x["replaces"] in active]

    print("================================================================")
    print("GB/T 密码国家标准（2024—2026 批次 · Issue #7）收录与归档审计")
    print("================================================================")
    print(f"现行目录国标总数 : {len(active)} 份 ({os.path.relpath(DIR_GBT_ACTIVE, REPO_ROOT)}/)")
    print(f"废止目录国标总数 : {len(deprecated)} 份 ({os.path.relpath(DIR_GBT_DEPRECATED, REPO_ROOT)}/)")
    print(
        f"2024-2026 新国标 : 已收录 {len(collected_new)} / {len(KNOWN_2024_2026_GBT_UPDATES)} 项 "
        f"(其中官网免费公开自主国标 {len(open_dl_done)} / {len(open_dl_total)} 项，其余 {len(KNOWN_2024_2026_GBT_UPDATES) - len(open_dl_total)} 项均为 ISO/IEC 采标)"
    )
    print(f"15 项被替代旧国标: 已归档 {len(archived_old)} 项，暂留现行待新版替换 {len(retained_old)} 项\n")

    for idx, item in enumerate(KNOWN_2024_2026_GBT_UPDATES, 1):
        code = item["code"]
        rep = item["replaces"]
        dl_tag = "官网可下PDF" if item["downloadable"] else "ISO采标受限"
        adopt_note = f" [{item['adopt']}]" if item.get("adopt") else ""
        if code in active:
            status = "已收录新版"
        elif rep and rep in active:
            status = f"待补新版 (现存 {rep})"
        else:
            status = "待新增收录"
        print(f"  {idx:02d}. [{status:24s}] [{dl_tag}] {code:18s} {item['title']}{adopt_note}")


def main():
    parser = argparse.ArgumentParser(description="GB/T 密码国家标准导入、旧版自动归档与 2024-2026 新标审计")
    parser.add_argument("--audit", action="store_true", help="输出 24 项 2024-2026 新国标收录与旧版归档审计表")
    parser.add_argument("--import-dir", type=str, default="", help="从指定目录自动识别导入新下载的 GB/T PDF")
    parser.add_argument("--archive-superseded-now", action="store_true", help="立即将已知被替代的 15 项旧国标移入废止目录")
    parser.add_argument("--dry-run", action="store_true", help="仅预览导入与归档动作，不修改文件")
    args = parser.parse_args()

    if args.import_dir:
        import_gbt_from_dir(args.import_dir, dry_run=args.dry_run)

    archived = sync_gbt_archives(
        dry_run=args.dry_run,
        archive_superseded_now=args.archive_superseded_now,
    )
    if not args.audit and not args.import_dir and archived == 0:
        print("[OK] 当前「GBT 密码国家标准/」无重复年份标准需归档（可加 --audit 查看 24 项新国标追踪进度）。")

    if args.audit:
        run_audit()


if __name__ == "__main__":
    main()
