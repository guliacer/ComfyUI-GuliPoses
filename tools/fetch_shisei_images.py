"""Download the Shisei CC0 original WebP views listed in the pinned manifest.

Only 900px originals are stored; source thumbnails are intentionally omitted and
are generated on demand by pose_db.ensure_thumb().
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import re
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "data" / "shisei" / "source.json"
MANIFEST_FILE = ROOT / "data" / "shisei" / "images-manifest.json"
IMAGE_DIR = ROOT / "shisei" / "img"
MAX_BYTES = 2_000_000
NAME_RE = re.compile(r"^costume_C\d{3}_(?:front|diag|side|back)\.webp$")
RAW_PREFIX = "/wquguru/shisei/"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("图片源返回了重定向，已停止下载")


def _verify_image(raw: bytes, name: str) -> None:
    from io import BytesIO

    with Image.open(BytesIO(raw)) as image:
        if image.format != "WEBP" or image.width * image.height > 20_000_000:
            raise ValueError(f"图片格式或尺寸异常：{name}")
        image.verify()


def _download(entry: dict, revision: str) -> tuple[str, bool]:
    name = Path(entry["path"]).name
    if not NAME_RE.fullmatch(name):
        raise ValueError(f"清单里出现异常文件名：{name}")
    url = entry["source"]
    parsed = urlsplit(url)
    expected_path = f"{RAW_PREFIX}{revision}/images/costume/grey/w900/{name}"
    if (parsed.scheme, parsed.hostname, parsed.path, parsed.query, parsed.fragment) != (
        "https", "raw.githubusercontent.com", expected_path, "", ""
    ):
        raise ValueError(f"图片源不在固定的 Shisei 仓库快照中：{name}")

    target = IMAGE_DIR / name
    if target.is_file():
        current = target.read_bytes()
        if hashlib.sha256(current).hexdigest() == entry["sha256"]:
            return name, False
        raise ValueError(f"本地文件与固定清单哈希不一致，为避免覆盖已停止：{target}")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ComfyUI-GuliPoses Shisei image importer", "Accept": "image/webp"},
    )
    opener = urllib.request.build_opener(_NoRedirect())
    with opener.open(request, timeout=30) as response:
        if response.status != 200 or response.headers.get_content_type() != "image/webp":
            raise ValueError(f"图片源响应异常：{name}（HTTP {response.status}）")
        if int(response.headers.get("Content-Length", "0") or 0) > MAX_BYTES:
            raise ValueError(f"图片超过 2 MB：{name}")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES or len(raw) != entry["bytes"]:
        raise ValueError(f"图片大小与清单不符：{name}")
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError(f"图片 SHA-256 与清单不符：{name}")
    _verify_image(raw, name)

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{name}.", suffix=".tmp", dir=IMAGE_DIR)
    try:
        with os.fdopen(fd, "wb") as target_file:
            target_file.write(raw)
            target_file.flush()
            os.fsync(target_file.fileno())
        os.replace(temp_name, target)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
    return name, True


def main() -> None:
    source = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    if source.get("repository") != "https://github.com/wquguru/shisei" or source.get("license") != "CC0-1.0":
        raise SystemExit("Shisei 来源或图像许可信息与已审核快照不符")
    revision = source.get("revision", "")
    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    entries = [row for row in manifest if row.get("path", "").startswith("img/costumes/shisei/")]
    if len(entries) != 227 or source.get("views") != len(entries):
        raise SystemExit(f"Shisei 原图清单数量异常：{len(entries)}，预期 227")

    downloaded = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(_download, row, revision) for row in entries]
        for future in concurrent.futures.as_completed(futures):
            _name, created = future.result()
            downloaded += int(created)
    print(f"Shisei：校验 {len(entries)} 张原图，新增下载 {downloaded} 张；缩略图由节点按需生成。")
    print(f"图片目录：{IMAGE_DIR}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, urllib.error.URLError) as err:
        raise SystemExit(f"Shisei 图片准备失败：{err}") from err
