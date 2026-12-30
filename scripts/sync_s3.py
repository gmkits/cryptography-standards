#!/usr/bin/env python3
"""
零依赖 S3 / Cloudflare R2 增量同步与 CORS 配置脚本（纯 Python 标准库 AWS Signature V4 实现）

支持任意 S3 兼容对象存储（强烈推荐 Cloudflare R2：10GB 免费存储 + 永久 0 出站流量费）。
仅上传新增或大小变更的 PDF 原件与 WebP 封面缩略图，所有对象均带不可变长缓存头。

环境变量:
    S3_ENDPOINT_URL       例如: https://<account_id>.r2.cloudflarestorage.com
    S3_BUCKET             例如: cryptography-standards
    S3_ACCESS_KEY_ID      S3 / R2 Access Key ID
    S3_SECRET_ACCESS_KEY  S3 / R2 Secret Access Key
    S3_REGION             默认: auto (Cloudflare R2 标准值；AWS/其他可填 us-east-1 等)

用法:
    python scripts/sync_s3.py --dry-run
    python scripts/sync_s3.py --configure-cors
    python scripts/sync_s3.py
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import hashlib
import hmac
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from config import DATA_OUTPUT_DIR, OUTPUT_DIR, REPO_ROOT


def _sign(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _get_signature_key(secret_key: str, date_stamp: str, region: str, service: str = "s3") -> bytes:
    k_date = _sign(("AWS4" + secret_key).encode("utf-8"), date_stamp)
    k_region = _sign(k_date, region)
    k_service = _sign(k_region, service)
    return _sign(k_service, "aws4_request")


def _encode_s3_uri_path(path: str) -> str:
    return urllib.parse.quote(path, safe="/-_.~")


class S3SigV4Client:
    """轻量纯标准库 S3 客户端（Path-Style，完美兼容 Cloudflare R2 / MinIO / B2 / AWS S3）。"""

    def __init__(self, endpoint_url: str, bucket: str, access_key: str, secret_key: str, region: str = "auto"):
        parsed = urllib.parse.urlparse(endpoint_url.strip().rstrip("/"))
        if not parsed.scheme or not parsed.netloc:
            raise ValueError(f"无效的 S3_ENDPOINT_URL: {endpoint_url}")
        self.scheme = parsed.scheme
        self.host = parsed.netloc
        self.base_path = parsed.path.rstrip("/")
        self.bucket = bucket.strip()
        self.access_key = access_key.strip()
        self.secret_key = secret_key.strip()
        self.region = (region or "auto").strip()

    def _request(
        self,
        method: str,
        key: str = "",
        query_params: dict[str, str] | None = None,
        body: bytes = b"",
        extra_headers: dict[str, str] | None = None,
    ) -> tuple[int, bytes]:
        now = datetime.datetime.now(datetime.timezone.utc)
        amz_date = now.strftime("%Y%m%dT%H%M%SZ")
        date_stamp = now.strftime("%Y%m%d")

        raw_path = f"{self.base_path}/{self.bucket}"
        if key:
            raw_path = f"{raw_path}/{key.lstrip('/')}"
        canonical_uri = _encode_s3_uri_path(raw_path)

        query_params = query_params or {}
        sorted_q = sorted(query_params.items(), key=lambda kv: (kv[0], kv[1]))
        canonical_querystring = "&".join(
            f"{urllib.parse.quote(k, safe='-_.~')}={urllib.parse.quote(v, safe='-_.~')}"
            for k, v in sorted_q
        )

        payload_hash = hashlib.sha256(body).hexdigest()
        headers_to_sign = {
            "host": self.host,
            "x-amz-content-sha256": payload_hash,
            "x-amz-date": amz_date,
        }
        if extra_headers:
            for hk, hv in extra_headers.items():
                headers_to_sign[hk.lower().strip()] = hv.strip()

        sorted_header_items = sorted(headers_to_sign.items(), key=lambda kv: kv[0])
        canonical_headers = "".join(f"{hk}:{hv}\n" for hk, hv in sorted_header_items)
        signed_headers = ";".join(hk for hk, _ in sorted_header_items)

        canonical_request = "\n".join([
            method.upper(),
            canonical_uri,
            canonical_querystring,
            canonical_headers,
            signed_headers,
            payload_hash,
        ])

        credential_scope = f"{date_stamp}/{self.region}/s3/aws4_request"
        string_to_sign = "\n".join([
            "AWS4-HMAC-SHA256",
            amz_date,
            credential_scope,
            hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
        ])

        signing_key = _get_signature_key(self.secret_key, date_stamp, self.region, "s3")
        signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

        authorization = (
            f"AWS4-HMAC-SHA256 Credential={self.access_key}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        )

        url = f"{self.scheme}://{self.host}{canonical_uri}"
        if canonical_querystring:
            url = f"{url}?{canonical_querystring}"

        req_headers = {hk: hv for hk, hv in sorted_header_items if hk != "host"}
        req_headers["Authorization"] = authorization
        if body:
            req_headers["Content-Length"] = str(len(body))

        for attempt in range(3):
            req = urllib.request.Request(
                url,
                data=body if method.upper() in ("PUT", "POST") else None,
                headers=req_headers,
                method=method.upper(),
            )
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    return resp.status, resp.read()
            except urllib.error.HTTPError as err:
                err_body = err.read().decode("utf-8", errors="replace")
                if err.code >= 500 and attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise RuntimeError(f"S3 {method} {key or '/'} 失败 (HTTP {err.code}): {err_body}") from err
            except urllib.error.URLError as err:
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise RuntimeError(f"S3 {method} {key or '/'} 网络错误: {err}") from err
        raise RuntimeError(f"S3 {method} {key or '/'} 重试耗尽")

    def list_objects(self, prefix: str = "") -> dict[str, int]:
        """调用 ListObjectsV2 返回 {key: size}。"""
        objects: dict[str, int] = {}
        continuation_token = ""
        while True:
            params = {"list-type": "2", "max-keys": "1000"}
            if prefix:
                params["prefix"] = prefix
            if continuation_token:
                params["continuation-token"] = continuation_token

            _, xml_bytes = self._request("GET", query_params=params)
            root = ET.fromstring(xml_bytes)
            ns = ""
            if root.tag.startswith("{"):
                ns = root.tag.split("}")[0] + "}"

            for contents in root.findall(f"{ns}Contents"):
                k_el = contents.find(f"{ns}Key")
                s_el = contents.find(f"{ns}Size")
                if k_el is not None and k_el.text:
                    objects[k_el.text] = int(s_el.text) if (s_el is not None and s_el.text) else 0

            is_truncated = root.findtext(f"{ns}IsTruncated", default="false").lower() == "true"
            if not is_truncated:
                break
            continuation_token = root.findtext(f"{ns}NextContinuationToken", default="")
            if not continuation_token:
                break
        return objects

    def put_object(self, key: str, data: bytes, content_type: str, cache_control: str, content_disposition: str = "inline"):
        self._request(
            "PUT",
            key=key,
            body=data,
            extra_headers={
                "content-type": content_type,
                "cache-control": cache_control,
                "content-disposition": content_disposition,
            },
        )

    def put_bucket_cors(self, allowed_origins: list[str]):
        """为存储桶配置 PDF.js 流式分片读取所需的 CORS 规则（支持 Range 与分片响应头）。"""
        origins_xml = "".join(f"<AllowedOrigin>{o}</AllowedOrigin>" for o in allowed_origins)
        cors_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<CORSConfiguration xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
            "<CORSRule>"
            f"{origins_xml}"
            "<AllowedMethod>GET</AllowedMethod>"
            "<AllowedMethod>HEAD</AllowedMethod>"
            "<AllowedHeader>*</AllowedHeader>"
            "<ExposeHeader>Accept-Ranges</ExposeHeader>"
            "<ExposeHeader>Content-Range</ExposeHeader>"
            "<ExposeHeader>Content-Length</ExposeHeader>"
            "<ExposeHeader>ETag</ExposeHeader>"
            "<MaxAgeSeconds>86400</MaxAgeSeconds>"
            "</CORSRule>"
            "</CORSConfiguration>"
        ).encode("utf-8")
        md5_b64 = base64.b64encode(hashlib.md5(cors_xml).digest()).decode("ascii")
        self._request(
            "PUT",
            query_params={"cors": ""},
            body=cors_xml,
            extra_headers={
                "content-type": "application/xml",
                "content-md5": md5_b64,
            },
        )


def collect_upload_items() -> list[dict]:
    manifest_path = os.path.join(DATA_OUTPUT_DIR, "manifest.json")
    if not os.path.exists(manifest_path):
        raise RuntimeError(f"未找到 {manifest_path}，请先运行 python scripts/build_assets.py")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    items = []
    for entry in manifest:
        rel_pdf = entry.get("sourceRelPath", "")
        abs_pdf = os.path.join(REPO_ROOT, rel_pdf)
        if not os.path.isfile(abs_pdf):
            raise RuntimeError(f"本地 PDF 文件不存在: {abs_pdf}")
        items.append({
            "key": entry["pdfKey"],
            "path": abs_pdf,
            "size": os.path.getsize(abs_pdf),
            "contentType": "application/pdf",
            "kind": "pdf",
        })

        local_cover_rel = entry.get("localCoverPath", "")
        abs_cover = os.path.join(OUTPUT_DIR, local_cover_rel)
        if os.path.isfile(abs_cover):
            items.append({
                "key": entry["coverKey"],
                "path": abs_cover,
                "size": os.path.getsize(abs_cover),
                "contentType": "image/webp",
                "kind": "cover",
            })
    return items


def main():
    parser = argparse.ArgumentParser(description="增量同步 PDF 与封面至 S3 / Cloudflare R2")
    parser.add_argument("--dry-run", action="store_true", help="仅校验本地待上传清单与体积，不连接远端 S3")
    parser.add_argument("--configure-cors", action="store_true", help="自动为 S3 / R2 存储桶写入 PDF.js 所需的 CORS 规则")
    parser.add_argument(
        "--cors-origins",
        default=os.getenv("S3_CORS_ORIGINS", "https://bz.gmkit.cn,http://localhost:5173,http://127.0.0.1:5173"),
        help="允许跨域读取 PDF 的前端域名列表（逗号分隔）",
    )
    parser.add_argument("--workers", type=int, default=6, help="并发上传线程数")
    args = parser.parse_args()

    items = collect_upload_items()
    pdf_items = [x for x in items if x["kind"] == "pdf"]
    cover_items = [x for x in items if x["kind"] == "cover"]
    total_mb = sum(x["size"] for x in items) / (1024 * 1024)
    print(f"[PLAN] 共收集 {len(pdf_items)} 个 PDF + {len(cover_items)} 个封面，总计 {total_mb:.2f} MB")

    if args.dry_run:
        for sample in pdf_items[:5]:
            print(f"  [SAMPLE] {sample['key']} ({sample['size']/1024:.1f} KB)")
        print("[DRY-RUN] 校验通过，未执行远端上传。")
        return

    endpoint = os.getenv("S3_ENDPOINT_URL", "").strip()
    bucket = os.getenv("S3_BUCKET", "").strip()
    access_key = os.getenv("S3_ACCESS_KEY_ID", "").strip()
    secret_key = os.getenv("S3_SECRET_ACCESS_KEY", "").strip()
    region = os.getenv("S3_REGION", "auto").strip() or "auto"

    missing_vars = [
        name
        for name, val in [
            ("S3_ENDPOINT_URL", endpoint),
            ("S3_BUCKET", bucket),
            ("S3_ACCESS_KEY_ID", access_key),
            ("S3_SECRET_ACCESS_KEY", secret_key),
        ]
        if not val
    ]
    if missing_vars:
        print(f"[ERROR] 缺少必需的 S3 环境变量: {', '.join(missing_vars)}", file=sys.stderr)
        sys.exit(1)

    client = S3SigV4Client(
        endpoint_url=endpoint,
        bucket=bucket,
        access_key=access_key,
        secret_key=secret_key,
        region=region,
    )

    if args.configure_cors:
        origins = [o.strip() for o in args.cors_origins.split(",") if o.strip()]
        client.put_bucket_cors(origins)
        print(f"[OK] 已成功写入存储桶 CORS 规则: {origins}")

    print(f"[S3] 正在列举存储桶 '{bucket}' 已有对象...")
    existing = client.list_objects()
    print(f"[S3] 远端已有 {len(existing)} 个对象")

    to_upload = [
        item for item in items
        if item["key"] not in existing
        or (item["kind"] == "pdf" and existing[item["key"]] != item["size"])
    ]
    skipped = len(items) - len(to_upload)
    upload_mb = sum(x["size"] for x in to_upload) / (1024 * 1024)
    print(f"[S3] 跳过未变更: {skipped} 个，本次需上传: {len(to_upload)} 个 ({upload_mb:.2f} MB)")

    if not to_upload:
        print("[OK] S3 / R2 对象已全部最新，无需上传。")
        return

    cache_control = "public, max-age=31536000, immutable"
    uploaded = 0
    failures = []

    def _upload_one(item: dict):
        with open(item["path"], "rb") as f:
            payload = f.read()
        client.put_object(
            key=item["key"],
            data=payload,
            content_type=item["contentType"],
            cache_control=cache_control,
            content_disposition="inline",
        )
        return item

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(_upload_one, item): item for item in to_upload}
        for fut in as_completed(futures):
            item = futures[fut]
            try:
                fut.result()
                uploaded += 1
                if uploaded % 20 == 0 or uploaded == len(to_upload):
                    print(f"  [UPLOAD {uploaded}/{len(to_upload)}] {item['key']}")
            except Exception as exc:
                failures.append((item["key"], str(exc)))
                print(f"  [FAIL] {item['key']}: {exc}", file=sys.stderr)

    if failures:
        print(f"[ERROR] 上传失败 {len(failures)} 个对象", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] 成功上传 {uploaded} 个对象至 {bucket}！")


if __name__ == "__main__":
    main()
