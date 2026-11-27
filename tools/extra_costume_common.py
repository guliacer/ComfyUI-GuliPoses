"""Shared builders for the three additional costume catalogs."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_MANIFEST = ROOT / "data" / "extra-costume-sources.json"


def load_snapshot(relative: str, expected_count: int) -> list[dict]:
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    record = manifest.get("files", {}).get(relative)
    if not record:
        raise ValueError(f"来源清单未登记：{relative}")
    path = ROOT / relative
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != record["sha256"]:
        raise ValueError(f"来源快照校验失败：{relative}（SHA-256 不匹配）")
    rows = json.loads(raw.decode("utf-8"))
    if not isinstance(rows, list) or len(rows) != expected_count:
        raise ValueError(f"来源记录数异常：{relative}（得到 {len(rows) if isinstance(rows, list) else '非列表'}，预期 {expected_count}）")
    return rows


def make_series_counts(poses: list[dict], series_names: dict[str, str]) -> list[dict]:
    counts: dict[str, int] = {}
    for pose in poses:
        key = pose["series"]
        counts[key] = counts.get(key, 0) + 1
    return [
        {"key": key, "name": name, "nameJp": name, "short": name[:4], "count": counts[key]}
        for key, name in series_names.items()
        if counts.get(key, 0)
    ]


def write_index(lib: str, path: Path, source: str, angles: dict[str, str], series: list[dict], poses: list[dict]) -> None:
    categories: dict[str, int] = {}
    for pose in poses:
        categories[pose["cat"]] = categories.get(pose["cat"], 0) + 1
    data = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": source,
        "lib": lib,
        "poseCount": len(poses),
        "imageCount": sum(len(pose["angles"]) for pose in poses),
        "angles": [{"key": key, "label": label} for key, label in angles.items()],
        "series": series,
        "poses": poses,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    temp = path.with_name(path.name + ".tmp")
    with temp.open("wb") as out:
        out.write(payload)
        out.flush()
    temp.replace(path)
    print(f"已写入 {path}：{len(poses)} 条 / {data['imageCount']} 个视角 / {len(series)} 个系列 / {len(categories)} 个分类")


def source_code(value: str, prefix: str, number: int) -> str:
    """生成可读且符合旧工作流回查规则的稳定编号。"""
    return f"{prefix}-{number:04d}"
