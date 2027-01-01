#!/usr/bin/env python3
"""
构建脚本：扫描 7 大分类 PDF → 仅渲染轻量封面 cover.webp → 提取全文检索索引 → 生成 S3 直连 manifest.json

用法:
    python scripts/build_assets.py              # 增量构建
    python scripts/build_assets.py --full       # 全量重建封面
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import io
import json
import os
import re
import shutil
import time
import unicodedata

import pypdfium2 as pdfium
from PIL import Image, ImageEnhance, ImageFilter

from config import (
    ASSET_MANIFEST_PATH,
    BUILD_MAX_WORKERS,
    CATEGORY_MAP,
    DATA_OUTPUT_DIR,
    DOCS_OUTPUT_DIR,
    DOC_HASH_LENGTH,
    IMAGE_CONTRAST,
    IMAGE_COVER_QUALITY,
    IMAGE_COVER_WIDTH,
    IMAGE_SHARPEN_PERCENT,
    IMAGE_SHARPEN_RADIUS,
    IMAGE_SHARPEN_THRESHOLD,
    OUTPUT_DIR,
    PDF_HASH_LENGTH,
    RENDER_SIGNATURE,
    REPO_ROOT,
    S3_COVER_PREFIX,
    S3_PDF_PREFIX,
    S3_PUBLIC_BASE_URL,
)
from metadata_utils import (
    build_remote_indexes,
    clean_text,
    extract_standard_code,
    extract_year,
    load_remote_metadata,
    normalize_standard_code,
    normalize_title,
)


def sha256_file(path: str) -> str:
    """计算文件 sha256。"""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    """计算字符串 sha256。"""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def slugify(text: str) -> str:
    """将中文/特殊字符路径转为 URL 安全的 slug。"""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\\", "/").replace("/", "_")
    text = re.sub(r"[^\w\u4e00-\u9fff.\-]", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text


_STANDARD_CODE_RE = re.compile(
    r"(?:\(.*?\)\s*)?"
    r"((?:GB/T|GM/T|GB/Z|GM/Z|GB/Y|GM/Y|GBT|GMT|GBZ|GMZ|GBY|GMY)"
    r"[\s_]*[\d]+(?:\.[\d]+)?(?:[\s]*[-—–−－][\s]*[\d]{4})?)",
    re.IGNORECASE,
)


def parse_filename(filename: str):
    """从文件名解析 (standardCode, title, year)。"""
    stem = clean_text(os.path.splitext(filename)[0])
    m = _STANDARD_CODE_RE.search(stem)
    if m:
        raw_code = m.group(1).strip()
        raw_tail = clean_text(stem[m.end():].strip().lstrip("_-:：—– ").strip())
        code = normalize_standard_code(raw_code) or extract_standard_code(stem)
        year = extract_year(code) or extract_year(stem)
        title = raw_tail or code or stem
        return code, title, year

    title = clean_text(stem)
    return "", title, extract_year(stem)


def apply_remote_metadata(info: dict, remote_record: dict, match_confidence: str, match_key: str):
    info["standardCode"] = remote_record.get("standardCode") or info["standardCode"]
    info["title"] = remote_record.get("title") or info["title"]
    info["year"] = remote_record.get("year") or info["year"]
    info["titleEn"] = remote_record.get("titleEn", "")
    info["publishDate"] = remote_record.get("publishDate", "")
    info["implementDate"] = remote_record.get("implementDate", "")
    info["status"] = remote_record.get("status", "")
    info["statusLabel"] = remote_record.get("statusLabel", "")
    info["standardType"] = remote_record.get("standardType", "")
    info["standardTypeLabel"] = remote_record.get("standardTypeLabel", "")
    info["workingGroup"] = remote_record.get("workingGroup", "")
    info["workingGroupLabel"] = remote_record.get("workingGroupLabel", "")
    info["draftingOrg"] = remote_record.get("draftingOrg", "")
    info["responsibleOrg"] = remote_record.get("responsibleOrg", "")
    info["adoptionType"] = remote_record.get("adoptionType", "")
    info["adoptionTypeLabel"] = remote_record.get("adoptionTypeLabel", "")
    info["upgradedToNationalFlag"] = remote_record.get("upgradedToNationalFlag", "")
    info["remotePdfPath"] = remote_record.get("remotePdfPath", "")
    info["metadataSource"] = remote_record.get("remoteSource", "gmbz.org.cn")
    info["matchConfidence"] = match_confidence
    info["matchKey"] = match_key


def apply_category_status_defaults(info: dict):
    if info["category"] in ("gmt-deprecated", "gbt-deprecated"):
        info["status"] = "3"
        info["statusLabel"] = "废止"


def enrich_with_remote_metadata(pdfs: list[dict]):
    payload = load_remote_metadata()
    if not payload:
        for info in pdfs:
            info.update({
                "titleEn": "",
                "publishDate": "",
                "implementDate": "",
                "status": "",
                "statusLabel": "",
                "standardType": "",
                "standardTypeLabel": "",
                "workingGroup": "",
                "workingGroupLabel": "",
                "draftingOrg": "",
                "responsibleOrg": "",
                "adoptionType": "",
                "adoptionTypeLabel": "",
                "upgradedToNationalFlag": "",
                "remotePdfPath": "",
                "metadataSource": "local",
                "matchConfidence": "none",
                "matchKey": "",
            })
            apply_category_status_defaults(info)
        return {
            "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "remoteAvailable": False,
            "remoteSource": "gmbz.org.cn",
            "summary": {
                "totalDocs": len(pdfs),
                "remoteRecords": 0,
                "matched": 0,
                "matchedByCode": 0,
                "matchedByTitle": 0,
                "ambiguousByCode": 0,
                "ambiguousByTitle": 0,
                "unmatched": len(pdfs),
            },
            "unmatched": [
                {
                    "id": info["id"],
                    "relPath": info["rel_path"],
                    "category": info["category"],
                    "standardCode": info["standardCode"],
                    "title": info["title"],
                }
                for info in pdfs
            ],
            "ambiguous": [],
        }

    records = payload.get("records", [])
    code_index, title_index = build_remote_indexes(records)
    base_code_titles = {}
    for rec in records:
        rc = normalize_standard_code(rec.get("standardCode"))
        rt = clean_text(rec.get("title"))
        if rc and rt:
            base_rc = re.sub(r"-(?:19|20)\d{2}$", "", rc)
            base_code_titles.setdefault(base_rc, rt)

    matched_by_code = 0
    matched_by_title = 0
    ambiguous_by_code = 0
    ambiguous_by_title = 0
    unmatched = []
    ambiguous = []

    for info in pdfs:
        info.update({
            "titleEn": "",
            "publishDate": "",
            "implementDate": "",
            "status": "",
            "statusLabel": "",
            "standardType": "",
            "standardTypeLabel": "",
            "workingGroup": "",
            "workingGroupLabel": "",
            "draftingOrg": "",
            "responsibleOrg": "",
            "adoptionType": "",
            "adoptionTypeLabel": "",
            "upgradedToNationalFlag": "",
            "remotePdfPath": "",
            "metadataSource": "local",
            "matchConfidence": "none",
            "matchKey": "",
        })

        normalized_code = normalize_standard_code(info.get("standardCode"))
        normalized_title = normalize_title(info.get("title"))

        if normalized_code and normalized_code in code_index:
            matches = code_index[normalized_code]
            if len(matches) == 1:
                apply_remote_metadata(info, matches[0], "code", normalized_code)
                apply_category_status_defaults(info)
                matched_by_code += 1
                continue

            ambiguous_by_code += 1
            ambiguous.append({
                "id": info["id"],
                "relPath": info["rel_path"],
                "category": info["category"],
                "matchConfidence": "ambiguous-code",
                "matchKey": normalized_code,
                "candidates": [
                    {
                        "standardCode": candidate.get("standardCode", ""),
                        "title": candidate.get("title", ""),
                        "statusLabel": candidate.get("statusLabel", ""),
                    }
                    for candidate in matches
                ],
            })
            apply_category_status_defaults(info)
            continue

        if (not normalized_code) and normalized_title and normalized_title in title_index:
            matches = title_index[normalized_title]
            if len(matches) == 1:
                apply_remote_metadata(info, matches[0], "title", normalized_title)
                apply_category_status_defaults(info)
                matched_by_title += 1
                continue

            ambiguous_by_title += 1
            ambiguous.append({
                "id": info["id"],
                "relPath": info["rel_path"],
                "category": info["category"],
                "matchConfidence": "ambiguous-title",
                "matchKey": normalized_title,
                "candidates": [
                    {
                        "standardCode": candidate.get("standardCode", ""),
                        "title": candidate.get("title", ""),
                        "statusLabel": candidate.get("statusLabel", ""),
                    }
                    for candidate in matches
                ],
            })
            apply_category_status_defaults(info)
            continue

        if normalized_code and info.get("title") in (info.get("standardCode"), normalized_code, info.get("filename", "")):
            base_c = re.sub(r"-(?:19|20)\d{2}$", "", normalized_code)
            if base_c in base_code_titles:
                info["title"] = base_code_titles[base_c]

        apply_category_status_defaults(info)
        unmatched.append({
            "id": info["id"],
            "relPath": info["rel_path"],
            "category": info["category"],
            "standardCode": info["standardCode"],
            "title": info["title"],
        })

    return {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "remoteAvailable": True,
        "remoteSource": payload.get("source", "gmbz.org.cn"),
        "remoteFetchedAt": payload.get("fetchedAt", ""),
        "summary": {
            "totalDocs": len(pdfs),
            "remoteRecords": len(records),
            "matched": matched_by_code + matched_by_title,
            "matchedByCode": matched_by_code,
            "matchedByTitle": matched_by_title,
            "ambiguousByCode": ambiguous_by_code,
            "ambiguousByTitle": ambiguous_by_title,
            "unmatched": len(unmatched),
        },
        "unmatched": unmatched,
        "ambiguous": ambiguous,
    }


def extract_text_from_page(page) -> str:
    """从 PDFium 页面提取文本。"""
    text_page = page.get_textpage()
    try:
        return text_page.get_text_range().strip()
    finally:
        text_page.close()


def render_page_to_webp(page, width: int, quality: int) -> bytes:
    """将 PDF 首页渲染为轻量 WebP 封面缩略图。"""
    page_width, _ = page.get_size()
    zoom = width / page_width
    bitmap = page.render(scale=zoom)
    try:
        img = bitmap.to_pil()
        if img.mode != "RGB":
            img = img.convert("RGB")
        img = img.filter(
            ImageFilter.UnsharpMask(
                radius=IMAGE_SHARPEN_RADIUS,
                percent=IMAGE_SHARPEN_PERCENT,
                threshold=IMAGE_SHARPEN_THRESHOLD,
            )
        )
        img = ImageEnhance.Contrast(img).enhance(IMAGE_CONTRAST)
        buf = io.BytesIO()
        img.save(buf, format="WEBP", quality=quality, method=4)
        return buf.getvalue()
    finally:
        bitmap.close()


def is_cover_complete(doc_id: str, doc_hash: str) -> bool:
    """检查当前 hash 对应的封面缩略图是否存在。"""
    cover_path = os.path.join(DOCS_OUTPUT_DIR, doc_id, doc_hash, "cover.webp")
    return os.path.isfile(cover_path) and os.path.getsize(cover_path) > 0


def scan_pdfs():
    """扫描所有 7 个分类目录，返回 PDF 信息列表。"""
    results = []
    for dir_name, (cat_slug, cat_label) in CATEGORY_MAP.items():
        dir_path = os.path.join(REPO_ROOT, dir_name)
        if not os.path.isdir(dir_path):
            print(f"[WARN] 目录不存在，跳过: {dir_name}")
            continue
        for fname in sorted(os.listdir(dir_path)):
            if not fname.lower().endswith(".pdf"):
                continue
            fpath = os.path.join(dir_path, fname)
            if not os.path.isfile(fpath):
                continue
            rel_path = os.path.join(dir_name, fname).replace("\\", "/")
            doc_id = slugify(os.path.splitext(rel_path)[0])
            standard_code, title, year = parse_filename(fname)
            results.append({
                "id": doc_id,
                "filename": fname,
                "rel_path": rel_path,
                "abs_path": fpath,
                "file_size": os.path.getsize(fpath),
                "category": cat_slug,
                "categoryLabel": cat_label,
                "standardCode": standard_code,
                "title": title,
                "year": year,
            })
    return results


def load_asset_manifest():
    if os.path.exists(ASSET_MANIFEST_PATH):
        with open(ASSET_MANIFEST_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict) and "docs" in raw:
            return raw
        if isinstance(raw, dict):
            return {"_meta": {"render_signature": ""}, "docs": raw}
    return {"_meta": {"render_signature": ""}, "docs": {}}


def save_asset_manifest(manifest: dict):
    os.makedirs(os.path.dirname(ASSET_MANIFEST_PATH), exist_ok=True)
    with open(ASSET_MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


def cleanup_legacy_page_images(doc_id: str, keep_doc_hash: str):
    """清理历史版本遗留的 pages/ 整本切图目录与过期 hash 目录，保持 dist 轻量。"""
    doc_base = os.path.join(DOCS_OUTPUT_DIR, doc_id)
    if not os.path.isdir(doc_base):
        return
    for child in os.listdir(doc_base):
        child_path = os.path.join(doc_base, child)
        if child != keep_doc_hash:
            shutil.rmtree(child_path, ignore_errors=True)
            continue
        legacy_pages_dir = os.path.join(child_path, "pages")
        if os.path.isdir(legacy_pages_dir):
            shutil.rmtree(legacy_pages_dir, ignore_errors=True)


def process_pdf_job(info: dict, doc_hash: str, needs_cover: bool, recover_cover: bool):
    """子进程任务：提取页数与文本索引，并按需渲染首页封面缩略图。"""
    t0 = time.time()
    doc_dir = os.path.join(DOCS_OUTPUT_DIR, info["id"], doc_hash)
    cover_path = os.path.join(doc_dir, "cover.webp")
    rendered_cover = False

    doc = pdfium.PdfDocument(info["abs_path"])
    try:
        page_count = len(doc)
        text_parts = []
        for i in range(page_count):
            page = doc[i]
            try:
                if i == 0 and needs_cover:
                    os.makedirs(doc_dir, exist_ok=True)
                    cover_data = render_page_to_webp(page, IMAGE_COVER_WIDTH, IMAGE_COVER_QUALITY)
                    with open(cover_path, "wb") as f:
                        f.write(cover_data)
                    rendered_cover = True

                text = extract_text_from_page(page)
                if text:
                    text_parts.append(text)
            finally:
                page.close()
    finally:
        doc.close()

    cleanup_legacy_page_images(info["id"], doc_hash)

    full_text = "\n".join(text_parts)
    excerpt = full_text[:500].replace("\n", " ").strip() if full_text else ""

    return {
        "id": info["id"],
        "pageCount": page_count,
        "fullText": full_text,
        "excerpt": excerpt,
        "rendered": rendered_cover,
        "recovered": recover_cover and rendered_cover,
        "elapsed": time.time() - t0,
    }


def build(full_rebuild: bool = False):
    print("=" * 64)
    print("密码标准文档站 - 轻量封面与 S3 直连索引构建")
    print("=" * 64)
    if S3_PUBLIC_BASE_URL:
        print(f"S3 公共直连域名: {S3_PUBLIC_BASE_URL}")
    else:
        print("[INFO] 未设置 S3_PUBLIC_BASE_URL，manifest 将写入 S3 对象 Key（前端可通过 VITE_S3_PUBLIC_BASE_URL 解析）")

    pdfs = scan_pdfs()
    print(f"\n扫描到 {len(pdfs)} 个 PDF 文件")

    metadata_match_report = enrich_with_remote_metadata(pdfs)
    metadata_summary = metadata_match_report["summary"]
    if metadata_match_report.get("remoteAvailable"):
        print(
            "\n远端元数据匹配: "
            f"成功 {metadata_summary['matched']} "
            f"(编号 {metadata_summary['matchedByCode']}, 标题 {metadata_summary['matchedByTitle']}), "
            f"冲突 {metadata_summary['ambiguousByCode'] + metadata_summary['ambiguousByTitle']}, "
            f"未匹配 {metadata_summary['unmatched']}"
        )
    else:
        print("\n[WARN] 未找到远端元数据缓存，将仅使用本地文件名元数据")

    print("\n计算文件哈希...")
    for info in pdfs:
        h = sha256_file(info["abs_path"])
        info["sha256"] = h
        info["pdf_hash"] = h[:PDF_HASH_LENGTH]
        info["doc_hash"] = sha256_text(f"{h}:{RENDER_SIGNATURE}")[:DOC_HASH_LENGTH]

    loaded_manifest = load_asset_manifest()
    previous_render_signature = loaded_manifest.get("_meta", {}).get("render_signature", "")
    render_signature_changed = previous_render_signature != RENDER_SIGNATURE
    old_manifest = {"_meta": {"render_signature": RENDER_SIGNATURE}, "docs": {}}
    if not full_rebuild and not render_signature_changed:
        old_manifest = loaded_manifest

    new_ids = set()
    changed_ids = set()
    unchanged_ids = set()

    current_id_set = {info["id"] for info in pdfs}
    old_docs = old_manifest.get("docs", {})
    old_id_set = set(old_docs.keys())
    deleted_ids = old_id_set - current_id_set

    for info in pdfs:
        doc_id = info["id"]
        if doc_id not in old_docs:
            new_ids.add(doc_id)
        elif old_docs[doc_id] != info["sha256"]:
            changed_ids.add(doc_id)
        else:
            unchanged_ids.add(doc_id)

    to_process = new_ids | changed_ids
    print(f"\n新增: {len(new_ids)}, 变更: {len(changed_ids)}, 删除: {len(deleted_ids)}, 未变: {len(unchanged_ids)}")

    os.makedirs(DOCS_OUTPUT_DIR, exist_ok=True)
    os.makedirs(DATA_OUTPUT_DIR, exist_ok=True)

    # 清理所有已删除或历史目录遗留
    existing_doc_dirs = set(os.listdir(DOCS_OUTPUT_DIR)) if os.path.isdir(DOCS_OUTPUT_DIR) else set()
    for orphan_id in sorted(existing_doc_dirs - current_id_set):
        orphan_dir = os.path.join(DOCS_OUTPUT_DIR, orphan_id)
        shutil.rmtree(orphan_dir, ignore_errors=True)
        print(f"  [DEL] {orphan_id}")

    worker_count = max(1, BUILD_MAX_WORKERS)
    print(f"并行构建进程数: {worker_count}")

    jobs = []
    skipped_cover = 0
    for index, info in enumerate(pdfs):
        doc_id = info["id"]
        doc_hash = info["doc_hash"]
        cover_ready = is_cover_complete(doc_id, doc_hash)
        needs_cover = full_rebuild or render_signature_changed or (doc_id in to_process and not cover_ready) or (not cover_ready)
        recover_cover = (not full_rebuild) and (doc_id not in to_process) and (not cover_ready)

        if (not full_rebuild) and (not render_signature_changed) and (doc_id in to_process) and cover_ready:
            skipped_cover += 1
            needs_cover = False

        jobs.append((index, info, doc_hash, needs_cover, recover_cover))

    results_by_index = {}
    rendered_covers = 0
    recovered_covers = 0
    errors = []

    with ProcessPoolExecutor(max_workers=worker_count) as executor:
        future_map = {
            executor.submit(process_pdf_job, info, doc_hash, needs_cover, recover_cover): (index, info)
            for index, info, doc_hash, needs_cover, recover_cover in jobs
        }
        for future in as_completed(future_map):
            index, info = future_map[future]
            try:
                result = future.result()
                results_by_index[index] = result
                if result["rendered"]:
                    rendered_covers += 1
                    if result["recovered"]:
                        recovered_covers += 1
            except Exception as exc:
                errors.append({"id": info["id"], "path": info["rel_path"], "error": str(exc)})
                print(f"[ERROR] {info['rel_path']}: {exc}")

    manifest_entries = []
    search_docs = []

    for index, info in enumerate(pdfs):
        result = results_by_index.get(index)
        if result is None:
            continue

        doc_id = info["id"]
        doc_hash = info["doc_hash"]
        pdf_hash = info["pdf_hash"]
        page_count = result["pageCount"]
        full_text = result["fullText"]
        excerpt = result["excerpt"]

        pdf_key = f"{S3_PDF_PREFIX}/{doc_id}/{pdf_hash}.pdf"
        cover_key = f"{S3_COVER_PREFIX}/{doc_id}/{doc_hash}.webp"
        pdf_url = f"{S3_PUBLIC_BASE_URL}/{pdf_key}" if S3_PUBLIC_BASE_URL else ""
        cover_url = (
            f"{S3_PUBLIC_BASE_URL}/{cover_key}"
            if S3_PUBLIC_BASE_URL
            else f"/docs/{doc_id}/{doc_hash}/cover.webp"
        )

        entry = {
            "id": doc_id,
            "title": info["title"],
            "standardCode": info["standardCode"],
            "category": info["category"],
            "categoryLabel": info["categoryLabel"],
            "year": info["year"],
            "titleEn": info.get("titleEn", ""),
            "publishDate": info.get("publishDate", ""),
            "implementDate": info.get("implementDate", ""),
            "status": info.get("status", ""),
            "statusLabel": info.get("statusLabel", ""),
            "standardType": info.get("standardType", ""),
            "standardTypeLabel": info.get("standardTypeLabel", ""),
            "workingGroup": info.get("workingGroup", ""),
            "workingGroupLabel": info.get("workingGroupLabel", ""),
            "draftingOrg": info.get("draftingOrg", ""),
            "responsibleOrg": info.get("responsibleOrg", ""),
            "adoptionType": info.get("adoptionType", ""),
            "adoptionTypeLabel": info.get("adoptionTypeLabel", ""),
            "upgradedToNationalFlag": info.get("upgradedToNationalFlag", ""),
            "remotePdfPath": info.get("remotePdfPath", ""),
            "metadataSource": info.get("metadataSource", "local"),
            "matchConfidence": info.get("matchConfidence", "none"),
            "matchKey": info.get("matchKey", ""),
            "pageCount": page_count,
            "fileSize": info["file_size"],
            "sha256": info["sha256"],
            "pdfKey": pdf_key,
            "coverKey": cover_key,
            "pdfUrl": pdf_url,
            "coverUrl": cover_url,
            "localCoverPath": f"docs/{doc_id}/{doc_hash}/cover.webp",
            "sourceRelPath": info["rel_path"],
            "updatedAt": time.strftime("%Y-%m-%d"),
        }
        manifest_entries.append(entry)

        search_docs.append({
            "id": doc_id,
            "standardCode": info["standardCode"],
            "title": info["title"],
            "category": info["category"],
            "categoryLabel": info["categoryLabel"],
            "year": info["year"],
            "titleEn": info.get("titleEn", ""),
            "publishDate": info.get("publishDate", ""),
            "implementDate": info.get("implementDate", ""),
            "statusLabel": info.get("statusLabel", ""),
            "standardTypeLabel": info.get("standardTypeLabel", ""),
            "workingGroupLabel": info.get("workingGroupLabel", ""),
            "draftingOrg": info.get("draftingOrg", ""),
            "responsibleOrg": info.get("responsibleOrg", ""),
            "textExcerpt": excerpt,
            "fulltext": full_text[:5000] if full_text else "",
        })

    manifest_path = os.path.join(DATA_OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_entries, f, ensure_ascii=False, indent=2)
    print(f"\n[OK] manifest.json: {len(manifest_entries)} 条记录")

    search_path = os.path.join(DATA_OUTPUT_DIR, "search-index.json")
    with open(search_path, "w", encoding="utf-8") as f:
        json.dump(search_docs, f, ensure_ascii=False)
    print(f"[OK] search-index.json: {len(search_docs)} 条记录")

    match_report_path = os.path.join(DATA_OUTPUT_DIR, "metadata-match-report.json")
    with open(match_report_path, "w", encoding="utf-8") as f:
        json.dump(metadata_match_report, f, ensure_ascii=False, indent=2)
    print("[OK] metadata-match-report.json 已保存")

    save_asset_manifest({
        "_meta": {"render_signature": RENDER_SIGNATURE},
        "docs": {info["id"]: info["sha256"] for info in pdfs},
    })
    print(f"[OK] asset-manifest.json 已保存（新渲染封面 {rendered_covers} 个，恢复 {recovered_covers} 个，复用 {skipped_cover} 个）")

    if errors:
        errors_path = os.path.join(DATA_OUTPUT_DIR, "build-errors.json")
        with open(errors_path, "w", encoding="utf-8") as f:
            json.dump(errors, f, ensure_ascii=False, indent=2)
        print(f"[WARN] 构建中有 {len(errors)} 个文档失败，详见: {errors_path}")

    print(f"\n{'=' * 64}")
    print(f"构建完成！产物目录: {OUTPUT_DIR}")
    print(f"{'=' * 64}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="密码标准文档站 - 资源构建脚本")
    parser.add_argument("--full", action="store_true", help="全量重建封面（忽略增量缓存）")
    args = parser.parse_args()
    build(full_rebuild=args.full)
