"""构建与 S3 同步配置常量"""
import os
from multiprocessing import cpu_count

# 仓库根目录（脚本在 scripts/ 下，向上一级）
REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))


def _load_local_env_file(env_path: str):
    """自动加载本地 .env.s3（环境变量优先于文件）。"""
    if not os.path.isfile(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip("'").strip('"')
            if key and key not in os.environ:
                os.environ[key] = val


_load_local_env_file(os.path.join(REPO_ROOT, ".env.s3"))

# PDF 分类目录映射：目录名 → (categorySlug, categoryLabel)
CATEGORY_MAP = {
    "GBT 密码国家标准":       ("gbt",            "国家标准"),
    "GBT 密码国家标准（废止）": ("gbt-deprecated", "国家标准（废止）"),
    "GMT 密码行业标准（现行）": ("gmt",            "行业标准（现行）"),
    "GMZ 密码行业指导性标准":  ("gmz",            "行业指导性标准"),
    "GMY 密码行业研究报告":    ("gmy",            "行业研究报告"),
    "GMT 密码行业标准（废止）": ("gmt-deprecated", "行业标准（废止）"),
    "公开文档":               ("public",          "公开文档"),
    "英文标准":               ("english",         "英文标准"),
}

# 封面渲染参数（仅渲染首页轻量缩略封面，正文由前端 PDF.js 从 S3 直连加载并支持批注）
IMAGE_COVER_WIDTH = 720      # 封面宽度 px（适配 2x/3x Retina 高分屏）
IMAGE_COVER_QUALITY = 82
IMAGE_SHARPEN_RADIUS = 0.8
IMAGE_SHARPEN_PERCENT = 115
IMAGE_SHARPEN_THRESHOLD = 2
IMAGE_CONTRAST = 1.05
RENDER_ENGINE = "pdfium-cover-v2"
RENDER_SIGNATURE = (
    f"{RENDER_ENGINE}-cw{IMAGE_COVER_WIDTH}-q{IMAGE_COVER_QUALITY}-"
    f"usm{IMAGE_SHARPEN_RADIUS}-{IMAGE_SHARPEN_PERCENT}-{IMAGE_SHARPEN_THRESHOLD}-"
    f"ct{IMAGE_CONTRAST}"
)

# S3 / Cloudflare R2 直连配置（不回退 GitHub）
S3_PUBLIC_BASE_URL = os.getenv("S3_PUBLIC_BASE_URL", "").strip().rstrip("/")
S3_PDF_PREFIX = os.getenv("S3_PDF_PREFIX", "pdfs").strip().strip("/") or "pdfs"
S3_COVER_PREFIX = os.getenv("S3_COVER_PREFIX", "covers").strip().strip("/") or "covers"

# 输出目录（相对于 REPO_ROOT）
OUTPUT_DIR = os.path.join(REPO_ROOT, "dist")
DOCS_OUTPUT_DIR = os.path.join(OUTPUT_DIR, "docs")
DATA_OUTPUT_DIR = os.path.join(OUTPUT_DIR, "data")

# 增量构建 manifest 文件路径
ASSET_MANIFEST_PATH = os.path.join(REPO_ROOT, "scripts", "asset-manifest.json")
REMOTE_METADATA_DIR = os.path.join(REPO_ROOT, "scripts", "remote-metadata")
REMOTE_METADATA_RAW_PATH = os.path.join(REMOTE_METADATA_DIR, "gmbz-normsearch-raw.json")
REMOTE_METADATA_NORMALIZED_PATH = os.path.join(REMOTE_METADATA_DIR, "gmbz-normsearch-normalized.json")

# 哈希截断长度
DOC_HASH_LENGTH = 8
PDF_HASH_LENGTH = 12

# 文档构建并行度：仅渲染首页封面与提取文本，可安全并行
BUILD_MAX_WORKERS = max(1, min(6, cpu_count() or 1))
