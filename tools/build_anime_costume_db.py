"""Build the remote-only ギア anime costume index (images stay on the source site)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import garment_classify as classify  # noqa: E402
from extra_costume_common import load_snapshot, make_series_counts, write_index  # noqa: E402

SOURCE = "ギア · 动漫服装图库（在线原图；项目仅保存索引）"
INDEX_FILE = ROOT / "anime_costume" / "index.json"
ANGLE_LABELS = {"front": "正面"}
CODE_RE = re.compile(r"([A-Z]{3}-\d{4})$")


def validate_url(value: str, folder: str, suffix: str) -> None:
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.hostname != "ai-costume-anime-gallery.pages.dev"
            or parsed.query or parsed.fragment or parsed.username or parsed.password or parsed.port):
        raise ValueError(f"动漫服装图片域名异常：{value}")
    if not re.fullmatch(rf"/{folder}/[A-Z0-9_-]+\.{suffix}", parsed.path):
        raise ValueError(f"动漫服装图片路径异常：{value}")


def main() -> None:
    rows = load_snapshot("data/costume-gia-anime-zh.json", 1320)
    poses = []
    for row in rows:
        match = CODE_RE.search(row.get("id", ""))
        if not match:
            raise ValueError(f"动漫服装编号异常：{row.get('id')}")
        code = match.group(1)
        thumb_url, image_preview_url, image_url = row["缩略图"], row["预览图"], row["原图"]
        validate_url(thumb_url, "thumbs", "webp")
        validate_url(image_preview_url, "img", "webp")
        validate_url(image_url, "png", "png")
        series_key, _series_name, _detail = classify.classify(f"ANM-{code}", row.get("关键词", ""))
        source_category = (row.get("分类") or "动漫服装").strip()
        name = (row.get("服装名称") or code).strip()
        poses.append({
            "no": row["id"],
            "series": series_key,
            "code": code,
            "cat": source_category,
            "name": name,
            "nameJp": name,
            "keywords": " ".join([name, source_category, " ".join(row.get("标签", [])), row.get("关键词", "")]),
            "season": source_category,
            "angles": {
                "front": {
                    "img": f"{code}.webp",
                    "thumb": f"{code}_thumb.webp",
                    "url": image_url,
                    "img_url": image_preview_url,
                    "thumb_url": thumb_url,
                }
            },
            "label": f"{source_category} {code}",
            "source": "ギア · 动漫服装",
            "sourceUrl": "https://ai-costume-anime-gallery.pages.dev/",
        })
    series = make_series_counts(poses, classify.SERIES_NAME)
    write_index(
        "anime", INDEX_FILE, SOURCE, ANGLE_LABELS, series, poses
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as err:
        raise SystemExit(f"动漫服装建库失败：{err}") from err
