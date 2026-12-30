#!/usr/bin/env python3
"""
抓取 gmbz.org.cn 标准检索元数据，自动维护会话 Cookie 并过滤测试脏数据。

用法:
    python scripts/fetch_remote_metadata.py
    python scripts/fetch_remote_metadata.py --page-size 100
"""
import argparse
import http.cookiejar
import json
import os
import ssl
import time
import urllib.parse
import urllib.request

from config import REMOTE_METADATA_DIR, REMOTE_METADATA_NORMALIZED_PATH, REMOTE_METADATA_RAW_PATH
from metadata_utils import is_valid_remote_record, normalize_remote_record

BASE_ORIGIN = "http://www.gmbz.org.cn"
REFERER = f"{BASE_ORIGIN}/main/bzlb.html"
LANG_URL = f"{BASE_ORIGIN}/component/dataTables/language.lang"
ENDPOINT = f"{BASE_ORIGIN}/main/normsearch.json"
DEFAULT_PAGE_SIZE = 100
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

_COLUMNS = [
    ("NORM_ISO_ID", "NORM_ISO_ID"),
    ("NORM_NAME_C", "NORM_NAME_C"),
    ("NORM_ZT_NAME", "NORM_ZT"),
    ("NORM_FLAG_NAME", "NORM_FLAG_NAME"),
    ("NORM_NAME_E", "NORM_NAME_E"),
    ("NORM_CO_NAME", "NORM_CO_NAME"),
    ("NORM_CA_NAME", "NORM_CA_NAME"),
    ("NORM_PUB_DATE", "NORM_PUB_DATE"),
    ("NORM_IMP_DATE", "NORM_IMP_DATE"),
    ("UP_GB_FLAG", "UP_GB_FLAG"),
    ("10", ""),
]


def create_gmbz_opener() -> urllib.request.OpenerDirector:
    """初始化带 Cookie 会话的 Opener，先预热标准列表页防止 code=900 菜单获取失败。"""
    ssl_ctx = ssl._create_unverified_context()
    cookie_jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl_ctx),
        urllib.request.HTTPCookieProcessor(cookie_jar),
    )
    opener.open(
        urllib.request.Request(REFERER, headers={"User-Agent": USER_AGENT}),
        timeout=20,
    ).read()
    opener.open(
        urllib.request.Request(
            LANG_URL,
            headers={
                "User-Agent": USER_AGENT,
                "Referer": REFERER,
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "application/json, text/javascript, */*; q=0.01",
            },
        ),
        timeout=20,
    ).read()
    return opener


def build_form(draw: int, start: int, length: int) -> bytes:
    form = {
        "draw": str(draw),
        "start": str(start),
        "length": str(length),
        "search[value]": "",
        "search[regex]": "false",
        "norm_iso_id": "",
        "norm_flag": "",
        "norm_name_c": "",
        "norm_name_e": "",
        "norm_co_name": "",
        "norm_ca_name": "",
        "norm_zt": "",
        "norm_pub_date_begin": "",
        "norm_pub_date_end": "",
        "norm_imp_date_begin": "",
        "norm_imp_date_end": "",
        "order[0][column]": "0",
        "order[0][dir]": "asc",
    }
    for index, (data_field, name_field) in enumerate(_COLUMNS):
        form[f"columns[{index}][data]"] = data_field
        form[f"columns[{index}][name]"] = name_field
        form[f"columns[{index}][searchable]"] = "true"
        form[f"columns[{index}][orderable]"] = "true"
        form[f"columns[{index}][search][value]"] = ""
        form[f"columns[{index}][search][regex]"] = "false"
    return urllib.parse.urlencode(form).encode("utf-8")


def fetch_page(opener: urllib.request.OpenerDirector, draw: int, start: int, length: int) -> dict:
    request = urllib.request.Request(
        ENDPOINT,
        data=build_form(draw, start, length),
        headers={
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": REFERER,
            "Origin": BASE_ORIGIN,
            "User-Agent": USER_AGENT,
            "Accept": "application/json, text/javascript, */*; q=0.01",
        },
    )
    with opener.open(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload


def fetch_all(page_size: int) -> tuple[list[dict], int, int]:
    opener = create_gmbz_opener()
    start = 0
    draw = 1
    rows = []
    records_total = 0
    records_filtered = 0

    while True:
        payload = fetch_page(opener=opener, draw=draw, start=start, length=page_size)
        chunk = payload.get("data")
        if not isinstance(chunk, list):
            raise RuntimeError(f"远端返回异常: {payload}")

        rows.extend(chunk)
        records_total = int(payload.get("recordsTotal") or records_total or 0)
        records_filtered = int(payload.get("recordsFiltered") or records_filtered or len(rows))
        print(f"[FETCH] draw={draw} start={start} length={page_size} -> {len(chunk)} 条")

        if len(chunk) < page_size or len(rows) >= records_filtered:
            break
        start += page_size
        draw += 1

    return rows, records_total, records_filtered


def run_fetch(page_size: int = DEFAULT_PAGE_SIZE) -> list[dict]:
    fetched_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows, records_total, records_filtered = fetch_all(page_size=page_size)

    valid_rows = [row for row in rows if is_valid_remote_record(row)]
    skipped_count = len(rows) - len(valid_rows)
    if skipped_count:
        print(f"[FILTER] 已过滤 {skipped_count} 条异常/测试脏数据")

    normalized_records = [normalize_remote_record(row, fetched_at) for row in valid_rows]

    os.makedirs(REMOTE_METADATA_DIR, exist_ok=True)

    raw_payload = {
        "fetchedAt": fetched_at,
        "endpoint": ENDPOINT,
        "referer": REFERER,
        "pageSize": page_size,
        "recordsTotal": records_total,
        "recordsFiltered": records_filtered,
        "records": rows,
    }
    with open(REMOTE_METADATA_RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(raw_payload, f, ensure_ascii=False, indent=2)

    normalized_payload = {
        "fetchedAt": fetched_at,
        "source": "gmbz.org.cn",
        "recordsTotal": len(normalized_records),
        "recordsFiltered": len(normalized_records),
        "rawRecordsTotal": records_total,
        "records": normalized_records,
    }
    with open(REMOTE_METADATA_NORMALIZED_PATH, "w", encoding="utf-8") as f:
        json.dump(normalized_payload, f, ensure_ascii=False, indent=2)

    print(f"[OK] 原始快照: {REMOTE_METADATA_RAW_PATH}")
    print(f"[OK] 标准化快照: {REMOTE_METADATA_NORMALIZED_PATH}")
    print(f"[OK] 共保存 {len(normalized_records)} 条有效标准记录")
    return normalized_records


def main():
    parser = argparse.ArgumentParser(description="抓取 gmbz.org.cn 标准元数据")
    parser.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE, help="分页抓取大小")
    args = parser.parse_args()
    run_fetch(page_size=args.page_size)


if __name__ == "__main__":
    main()
