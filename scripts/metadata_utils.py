import html
import json
import os
import re
import unicodedata

from config import REMOTE_METADATA_NORMALIZED_PATH

_DATE_RE = re.compile(r"^\d{8}$")
_ISO_DATE_YEAR_RE = re.compile(r"^((?:19|20)\d{2})[-/.]\d{1,2}[-/.]\d{1,2}$")
_YEAR_SUFFIX_RE = re.compile(r"[-—–−－]((?:19|20)\d{2})(?:\b|$)")
_BARE_YEAR_RE = re.compile(r"^((?:19|20)\d{2})$")
_STANDARD_CODE_SEARCH_RE = re.compile(
    r"(GB/T|GM/T|GB/Z|GM/Z|GB/Y|GM/Y|GBT|GMT|GBZ|GMZ|GBY|GMY)"
    r"[\s_]*([\d]+(?:\.[\d]+)?)"
    r"(?:[\s]*[-—–−－][\s]*([\d]{4}))?",
    re.IGNORECASE,
)
_PREFIX_MAP = {
    "GBT": "GB/T",
    "GMT": "GM/T",
    "GBZ": "GB/Z",
    "GMZ": "GM/Z",
    "GBY": "GB/Y",
    "GMY": "GM/Y",
}
_VALID_REMOTE_PDF_RE = re.compile(r"^[\w./\-]+\.pdf$", re.IGNORECASE)


def clean_text(value) -> str:
    if value is None:
        return ""
    text = html.unescape(str(value))
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return "" if text == "" else text


def clean_date(value) -> str:
    text = clean_text(value)
    if not text:
        return ""
    digits = re.sub(r"[^\d]", "", text)
    if _DATE_RE.match(digits):
        return f"{digits[:4]}-{digits[4:6]}-{digits[6:8]}"
    return text


def extract_year(value) -> str:
    text = clean_text(value)
    if not text:
        return ""
    m_iso = _ISO_DATE_YEAR_RE.match(text)
    if m_iso:
        return m_iso.group(1)
    m_suffix = _YEAR_SUFFIX_RE.search(text)
    if m_suffix:
        return m_suffix.group(1)
    m_bare = _BARE_YEAR_RE.match(text)
    if m_bare:
        return m_bare.group(1)
    digits = re.sub(r"[^\d]", "", text)
    if _DATE_RE.match(digits) and digits[:2] in ("19", "20"):
        return digits[:4]
    return ""


def normalize_standard_code(value) -> str:
    text = clean_text(value).upper()
    if not text:
        return ""
    text = text.replace("／", "/")
    match = _STANDARD_CODE_SEARCH_RE.search(text)
    if not match:
        return ""
    prefix = _PREFIX_MAP.get(match.group(1).upper(), match.group(1).upper())
    number_part = match.group(2)
    year_part = match.group(3)
    if year_part:
        return f"{prefix} {number_part}-{year_part}"
    return f"{prefix} {number_part}"


def extract_standard_code(value) -> str:
    return normalize_standard_code(value)


def standard_code_to_filename_prefix(code: str) -> str:
    """将 'GM/T 0031-2025' 转为文件名安全的 'GMT 0031-2025'。"""
    normalized = normalize_standard_code(code)
    return normalized.replace("/", "")


def normalize_title(value) -> str:
    text = clean_text(value).lower()
    if not text:
        return ""
    text = re.sub(r"[^\w\u4e00-\u9fff]+", "", text)
    return text.replace("_", "")


def sanitize_remote_pdf_path(value) -> str:
    path = clean_text(value).lstrip("/")
    if not path or path.lower() == "null":
        return ""
    if not _VALID_REMOTE_PDF_RE.match(path):
        return ""
    return path


def is_valid_remote_record(record: dict) -> bool:
    """过滤密标委测试脏数据（如 GM/T 9999.9-2026 / XSS 测试条目）。"""
    raw_id = clean_text(record.get("NORM_ISO_ID") or record.get("NORM_ID"))
    title = clean_text(record.get("NORM_NAME_C"))
    if not raw_id and not title:
        return False
    if "9999.9" in raw_id:
        return False
    lowered_title = title.lower()
    if "xss" in lowered_title or lowered_title.startswith(("test", "zztest")):
        return False
    return True


def normalize_remote_record(record: dict, fetched_at: str) -> dict:
    standard_code = normalize_standard_code(
        record.get("NORM_ISO_ID") or record.get("NORM_ID") or record.get("USE_ISO_ID")
    )
    title = clean_text(record.get("NORM_NAME_C"))
    publish_date = clean_date(record.get("NORM_PUB_DATE"))
    implement_date = clean_date(record.get("NORM_IMP_DATE"))
    year = extract_year(standard_code) or extract_year(publish_date)
    remote_pdf_path = sanitize_remote_pdf_path(record.get("NORM_APP_ADDR"))
    remote_pdf_url = f"http://www.gmbz.org.cn/file/{remote_pdf_path}" if remote_pdf_path else ""
    return {
        "normId": clean_text(record.get("NORM_ID")),
        "normIsoId": clean_text(record.get("NORM_ISO_ID")),
        "pubId": clean_text(record.get("PUB_ID")),
        "standardCode": standard_code,
        "normalizedCode": normalize_standard_code(standard_code),
        "title": title,
        "normalizedTitle": normalize_title(title),
        "titleEn": clean_text(record.get("NORM_NAME_E")),
        "year": year,
        "publishDate": publish_date,
        "implementDate": implement_date,
        "status": clean_text(record.get("NORM_ZT")),
        "statusLabel": clean_text(record.get("NORM_ZT_NAME")),
        "standardType": clean_text(record.get("NORM_FLAG")),
        "standardTypeLabel": clean_text(record.get("NORM_FLAG_NAME")),
        "workingGroup": clean_text(record.get("NORM_WG")),
        "workingGroupLabel": clean_text(record.get("NORM_WG_NAME")),
        "draftingOrg": clean_text(record.get("NORM_CO_NAME")),
        "responsibleOrg": clean_text(record.get("NORM_CA_NAME")),
        "adoptionType": clean_text(record.get("USE_ISO_TYPE")),
        "adoptionTypeLabel": clean_text(record.get("USE_ISO_TYPE_NAME")),
        "upgradedToNationalFlag": clean_text(record.get("UP_GB_FLAG")),
        "remotePdfPath": remote_pdf_path,
        "remotePdfUrl": remote_pdf_url,
        "remoteSource": "gmbz.org.cn",
        "remoteFetchedAt": fetched_at,
    }


def load_remote_metadata(path: str = REMOTE_METADATA_NORMALIZED_PATH):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    if isinstance(payload, dict):
        return payload
    return {
        "fetchedAt": "",
        "source": "gmbz.org.cn",
        "records": payload,
    }


def build_remote_indexes(records):
    code_index = {}
    title_index = {}
    for record in records:
        code = record.get("normalizedCode") or normalize_standard_code(record.get("standardCode"))
        title = record.get("normalizedTitle") or normalize_title(record.get("title"))
        if code:
            code_index.setdefault(code, []).append(record)
        if title:
            title_index.setdefault(title, []).append(record)
    return code_index, title_index
