"""从本地中文元数据生成 CharaDB 发型/五官与动作图库索引（不复制图片）。"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "charadb-aux-zh.json"

HAIR_SERIES = {
    "hairstyle": "发型", "hair_color": "发色", "hair_accessories": "发饰", "eyes": "眼睛",
}
ANGLE_LABELS = {"front": "正面", "side": "侧面"}
POSE_SERIES = {
    "standing": "站立", "sitting": "坐姿", "lying": "躺卧", "crouching": "蹲姿与跪姿",
    "upper_body": "上半身与手势", "action": "动态动作", "duo": "双人互动", "daily": "日常动作",
}
POSE_CATEGORY_KEYS = {name: key for key, name in POSE_SERIES.items()}


def _series(poses: list[dict], labels: dict[str, str]) -> list[dict]:
    counts = Counter(p["series"] for p in poses)
    return [
        {"key": key, "name": name, "nameJp": name, "short": name, "count": counts[key]}
        for key, name in labels.items() if counts[key]
    ]


def _keywords(item: dict) -> str:
    return " ".join(filter(None, [
        item.get("name") or item.get("nameZh"), item.get("cat") or item.get("catZh"),
        item.get("nameJp") or item.get("jp"), item.get("tags", ""),
        item.get("color_jp", ""), item.get("color", ""), item.get("jp", ""),
    ]))


def build_hair(rows: list[dict]) -> dict:
    if len(rows) != 122 or [r["sourceIndex"] for r in rows] != list(range(1, 123)):
        raise ValueError("发型元数据需要按上游展示顺序包含完整的 122 项")
    poses = []
    for row in rows:
        number = row["sourceIndex"]
        code = f"CHA-{number:04d}"
        token = f"{row['id']}.jpg"
        poses.append({
            "no": f"charadb-hair-{row['id']}", "series": row["seriesKey"], "code": code,
            "sourceId": row["id"], "sourceIndex": number, "cat": row["catZh"],
            "name": row["nameZh"], "nameJp": row["jp"], "keywords": _keywords(row),
            "angles": {"front": {
                "img": token, "thumb": f"{row['id']}.webp", "downloadNumber": number,
                "url": f"https://charadb-2fi.pages.dev/img/{token}",
                "img_url": f"https://charadb-2fi.pages.dev/img/{token}",
                "thumb_url": f"https://charadb-2fi.pages.dev/thumb/{row['id']}.webp",
            }},
            "label": f"{row['catZh']} {row['nameZh']} {code}",
            "source": "CharaDB · Taki", "sourceUrl": "https://charadb-2fi.pages.dev/",
        })
    return _index("charadb_hair", "CharaDB 二次元发型、发色、发饰与眼部素材", poses, HAIR_SERIES, {"front": "正面"})


def build_pose(rows: list[dict]) -> dict:
    if len(rows) != 281 or [r["sourceIndex"] for r in rows] != list(range(1, 282)):
        raise ValueError("动作元数据需要按上游图片顺序包含完整的 281 张")
    groups: dict[str, dict] = {}
    for row in rows:
        source_id = row["id"]
        root_id = row.get("parent") or source_id
        if root_id not in groups:
            code = f"CAP-{len(groups) + 1:04d}"
            groups[root_id] = {
                "no": f"charadb-pose-{root_id}", "series": row["seriesKey"], "code": code,
                "sourceId": root_id, "cat": row["catZh"], "name": row["baseNameZh"],
                "nameJp": row["jp"], "keywords": "", "angles": {},
                "label": f"{row['catZh']} {row['baseNameZh']} {code}",
                "source": "CharaDB · Taki", "sourceUrl": "https://charadb-2fi.pages.dev/",
            }
        angle = "side" if row.get("parent") else "front"
        series_key = POSE_CATEGORY_KEYS[row["catZh"]]
        groups[root_id]["series"] = series_key
        token = f"{source_id}.jpg"
        groups[root_id]["angles"][angle] = {
            "img": token, "thumb": f"{source_id}.webp", "downloadNumber": row["sourceIndex"],
            "url": f"https://charadb-2fi.pages.dev/img/{token}",
            "img_url": f"https://charadb-2fi.pages.dev/img/{token}",
            "thumb_url": f"https://charadb-2fi.pages.dev/thumb/{source_id}.webp",
        }
        groups[root_id]["keywords"] += " " + _keywords(row)
    poses = list(groups.values())
    return _index(
        "charadb_pose", "CharaDB 二次元动作与姿势", poses, POSE_SERIES, ANGLE_LABELS,
        image_count=len(rows),
    )


def _index(lib: str, source: str, poses: list[dict], series_labels: dict[str, str], angles: dict[str, str], image_count=None) -> dict:
    counts = Counter(p["cat"] for p in poses)
    categories = []
    for name, _count in counts.most_common():
        key = next((k for k, label in series_labels.items() if label == name), name)
        categories.append({"key": key, "name": name, "count": _count})
    return {
        "generated": datetime.now().strftime("%Y-%m-%d"), "source": source, "lib": lib,
        "poseCount": len(poses), "imageCount": image_count if image_count is not None else len(poses),
        "angles": [{"key": k, "label": v} for k, v in angles.items()],
        "series": _series(poses, series_labels), "categories": categories, "poses": poses,
    }


def main() -> None:
    manifest = json.loads(SOURCE.read_text(encoding="utf-8"))
    outputs = {
        "charadb_hair": build_hair(manifest["hair"]),
        "charadb_pose": build_pose(manifest["pose"]),
    }
    for lib, data in outputs.items():
        target = ROOT / lib / "index.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = target.with_suffix(".json.tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        temp.replace(target)
        print(f"{target.relative_to(ROOT)}：{data['poseCount']} 条 / {data['imageCount']} 张")


if __name__ == "__main__":
    main()
