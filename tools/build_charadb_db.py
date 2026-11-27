"""Build the remote-only CharaDB 二次元 costume index (no images mirrored)."""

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

SOURCE = "たき AI · CharaDB（在线原图；项目仅保存 CC0 标签索引）"
INDEX_FILE = ROOT / "charadb" / "index.json"
ANGLE_LABELS = {"front": "正面"}
CODE_RE = re.compile(r"charadb-(O\d{3})$")


def validate_url(value: str, folder: str, suffix: str) -> None:
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.hostname != "charadb-2fi.pages.dev"
            or parsed.query or parsed.fragment or parsed.username or parsed.password or parsed.port):
        raise ValueError(f"CharaDB 图片域名异常：{value}")
    if not re.fullmatch(rf"/{folder}/O\d{{3}}\.{suffix}", parsed.path):
        raise ValueError(f"CharaDB 图片路径异常：{value}")


def main() -> None:
    rows = load_snapshot("data/costume-anime-zh.json", 440)
    poses = []
    for row in rows:
        match = CODE_RE.fullmatch(row.get("id", ""))
        if not match:
            raise ValueError(f"CharaDB 编号异常：{row.get('id')}")
        original_id = match.group(1)
        code = f"CHD-{int(original_id[1:]):04d}"
        thumb_url, image_url = row["缩略图"], row["原图"]
        validate_url(thumb_url, "thumb", "webp")
        validate_url(image_url, "img", "jpg")
        series_key, _series_name, _detail = classify.classify(code, row.get("关键词", ""))
        source_category = (row.get("分类") or "二次元服装").strip()
        name = (row.get("服装名称") or original_id).strip()
        tags = row.get("标签", [])
        poses.append({
            "no": row["id"],
            "series": series_key,
            "code": code,
            "cat": source_category,
            "name": name,
            "nameJp": (row.get("日文名称") or name).strip(),
            "keywords": " ".join([name, source_category, " ".join(tags), row.get("关键词", "")]),
            "sourceCategory": source_category,
            "angles": {
                "front": {
                    "img": f"{original_id}.jpg",
                    "thumb": f"{original_id}.webp",
                    "url": image_url,
                    "img_url": image_url,
                    "thumb_url": thumb_url,
                }
            },
            "label": f"{source_category} {code}",
            "source": "たき AI · CharaDB",
            "sourceUrl": "https://charadb-2fi.pages.dev/",
        })
    series = make_series_counts(poses, classify.SERIES_NAME)
    write_index(
        "charadb", INDEX_FILE, SOURCE, ANGLE_LABELS, series, poses
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as err:
        raise SystemExit(f"CharaDB 建库失败：{err}") from err
