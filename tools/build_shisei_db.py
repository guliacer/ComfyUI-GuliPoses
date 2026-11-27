"""Build the local Shisei historical-costume library index."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from extra_costume_common import ROOT as PROJECT_ROOT, load_snapshot, make_series_counts, write_index  # noqa: E402

SOURCE = "Shisei / wquguru · CC0 1.0 Universal"
IMAGE_DIR = ROOT / "shisei" / "img"
INDEX_FILE = ROOT / "shisei" / "index.json"
ANGLE_LABELS = {"front": "正面", "diag": "斜侧", "side": "侧面", "back": "背面"}
SERIES_KEYS = {
    "商": "shang", "汉": "han", "魏晋": "wei_jin", "唐": "tang", "宋": "song",
    "元": "yuan", "明": "ming", "清": "qing", "民国": "republic", "婚服": "wedding",
}
NAME_RE = re.compile(r"^costume_C\d{3}_(?:front|diag|side|back)\.webp$")


def main() -> None:
    source_info = json.loads((ROOT / "data" / "shisei" / "source.json").read_text(encoding="utf-8"))
    if source_info.get("repository") != "https://github.com/wquguru/shisei" or source_info.get("license") != "CC0-1.0":
        raise SystemExit("Shisei 来源或图片许可与已审核快照不一致")
    manifest = json.loads((ROOT / "data" / "shisei" / "images-manifest.json").read_text(encoding="utf-8"))
    image_manifest = {
        Path(row["path"]).name: row
        for row in manifest
        if row.get("path", "").startswith("img/costumes/shisei/")
    }
    if len(image_manifest) != 227:
        raise SystemExit(f"Shisei 原图文件数异常：{len(image_manifest)}，预期 227")

    rows = load_snapshot("data/costume-shisei-zh.json", 57)
    poses = []
    for row in rows:
        raw_id = row["id"].removeprefix("shisei-")
        match = re.fullmatch(r"C(\d{3})", raw_id)
        if not match:
            raise ValueError(f"Shisei 编号异常：{row['id']}")
        code = f"SHS-{int(match.group(1)):04d}"
        tags = row.get("标签") or []
        if len(tags) < 2 or tags[0] not in SERIES_KEYS or tags[1] not in {"男装", "女装"}:
            raise ValueError(f"Shisei 分类信息缺失：{row['id']}")
        angles = {}
        for view in row.get("views", []):
            key = view.get("id")
            if key not in ANGLE_LABELS:
                raise ValueError(f"Shisei 视角异常：{row['id']} / {key}")
            filename = Path(urlsplit(view["原图"]).path).name
            if not NAME_RE.fullmatch(filename):
                raise ValueError(f"Shisei 图片名异常：{filename}")
            manifest_row = image_manifest.get(filename)
            path = IMAGE_DIR / filename
            if not manifest_row or not path.is_file():
                raise FileNotFoundError(f"缺少 Shisei 原图：{path}。运行 python tools/fetch_shisei_images.py 下载并校验来源图。")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != manifest_row["sha256"]:
                raise ValueError(f"Shisei 图片哈希不符：{filename}")
            angles[key] = {"img": filename, "thumb": path.stem + ".jpg"}
        if not angles:
            raise ValueError(f"Shisei 记录没有有效视角：{row['id']}")
        name = row["服装名称"].strip()
        poses.append({
            "no": row["id"],
            "series": SERIES_KEYS[tags[0]],
            "code": code,
            "cat": tags[1],
            "name": name,
            "nameJp": row.get("日文名称") or name,
            "keywords": " ".join([*tags, row.get("关键词", "")]),
            "angles": angles,
            "label": f"{name} {code}",
            "source": "Shisei · wquguru",
            "sourceUrl": "https://github.com/wquguru/shisei",
        })

    image_count = sum(len(item["angles"]) for item in poses)
    if image_count != 227:
        raise ValueError(f"Shisei 视角数异常：{image_count}，预期 227")
    series_names = {key: name for name, key in SERIES_KEYS.items()}
    series = make_series_counts(poses, series_names)
    write_index("shisei", INDEX_FILE, SOURCE, ANGLE_LABELS, series, poses)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as err:
        raise SystemExit(f"Shisei 建库失败：{err}") from err
