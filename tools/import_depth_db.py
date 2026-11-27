#!/usr/bin/env python3
"""导入本机的 GG 深度图数据，并按现有姿态索引生成中文文件名与多视角映射。

只读指定的本地目录；不访问网络、不修改源文件。深度图与索引写入 ComfyUI 用户数据目录，
不会进入插件仓库或发行包。编号按原站系列顺序及 poses/index.json 的视角顺序对应。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pose_db  # noqa: E402

NUMBERED_IMAGE = re.compile(r"(?:^|[-_])(\d+)$")
FORBIDDEN = set('\\/:*?"<>|')


def numbered_images(source: Path) -> dict[int, Path]:
    """收集目录顶层编号图片；同一编号多份或缺号都由调用方明确报出。"""
    if not source.is_dir():
        raise ValueError(f"素材目录不存在：{source}")
    found: dict[int, Path] = {}
    duplicates: list[str] = []
    ignored: list[str] = []
    for path in sorted(source.iterdir(), key=lambda p: p.name.casefold()):
        if not path.is_file() or path.suffix.lower() not in pose_db.IMAGE_EXTS:
            continue
        match = NUMBERED_IMAGE.search(path.stem)
        if not match:
            ignored.append(path.name)
            continue
        number = int(match.group(1))
        if number in found:
            duplicates.append(f"{number}: {found[number].name} / {path.name}")
        else:
            found[number] = path
    if duplicates:
        raise ValueError("同一编号出现多张图片：" + "；".join(duplicates[:12]))
    if ignored:
        print(f"跳过 {len(ignored)} 个没有末尾编号的图片文件")
    return found


# 番号文件按上游图库 D 清单顺序下载；它的系列顺序与本项目 index.json 不同。
# 上游顺序：性感全身、标准全身、上半身、双人；视角顺序沿用 index.json 的五视角。
SOURCE_SERIES_ORDER = ("full_sexy", "full_single", "upper80v2", "pair60")


def ordered_angles(pose_index: dict) -> list[tuple[dict, str]]:
    result = []
    poses = pose_index["poses"]
    series_order = SOURCE_SERIES_ORDER + tuple(
        series["key"] for series in pose_index["series"]
        if series["key"] not in SOURCE_SERIES_ORDER
    )
    for series_key in series_order:
        for pose in poses:
            if pose["series"] != series_key:
                continue
            for angle in pose_index["angles"]:
                key = angle["key"]
                if key in pose["angles"]:
                    result.append((pose, key))
    return result


def safe_stem(value: str) -> str:
    result = "".join("_" if ch in FORBIDDEN or ord(ch) < 32 else ch for ch in value)
    result = re.sub(r"\s+", "_", result).strip(" ._")
    return result or "深度图"


def validate_images(files: dict[int, Path], expected: set[int]) -> tuple[tuple[int, int] | None, str | None]:
    missing = sorted(expected - files.keys())
    extra = sorted(files.keys() - expected)
    if missing or extra:
        detail = []
        if missing:
            detail.append("缺少编号 " + ", ".join(map(str, missing[:30])))
        if extra:
            detail.append("多出编号 " + ", ".join(map(str, extra[:30])))
        raise ValueError("素材编号与姿态索引不一致：" + "；".join(detail))

    sizes, modes = set(), set()
    for number in sorted(expected):
        path = files[number]
        try:
            with Image.open(path) as image:
                sizes.add(image.size)
                modes.add(image.mode)
                image.verify()
        except Exception as err:
            raise ValueError(f"图片无法解码：编号 {number} / {path.name}（{err}）") from err
    if len(sizes) > 1:
        print(f"注意：素材尺寸不统一：{sorted(sizes)}")
    if len(modes) > 1:
        print(f"注意：素材色彩模式不统一：{sorted(modes)}")
    return (next(iter(sizes)) if len(sizes) == 1 else None,
            next(iter(modes)) if len(modes) == 1 else None)


def make_index(pose_index: dict, angle_rows: list[tuple[dict, str]], files: dict[int, Path], stage_img: Path) -> dict:
    series_by_key = {series["key"]: series for series in pose_index["series"]}
    images_by_pose: dict[str, dict] = {}
    used_names: set[str] = set()
    for number, (pose, angle_key) in enumerate(angle_rows, 1):
        series = series_by_key[pose["series"]]
        angle_label = next(a["label"] for a in pose_index["angles"] if a["key"] == angle_key)
        stem = safe_stem(f"{series['short']}_{pose['code']}_{pose['name']}_{angle_label}")
        filename = f"{stem}{files[number].suffix.lower()}"
        if filename in used_names:
            filename = f"{stem}_{number:04d}{files[number].suffix.lower()}"
        used_names.add(filename)
        shutil.copy2(files[number], stage_img / filename)
        images_by_pose.setdefault(pose["no"], {})[angle_key] = {
            "img": filename,
            "thumb": f"{Path(filename).stem}.jpg",
        }

    poses = []
    for pose in pose_index["poses"]:
        record = dict(pose)
        record["angles"] = images_by_pose[pose["no"]]
        poses.append(record)
    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": "本机深度图素材；按 poses/index.json 的姿态顺序与视角顺序一一映射；不随插件分发",
        "poseCount": len(poses),
        "imageCount": len(angle_rows),
        "angles": pose_index["angles"],
        "series": pose_index["series"],
        "poses": poses,
    }


def install(source: Path, replace_existing: bool = False) -> None:
    source = source.expanduser().resolve()
    pose_index_path = ROOT / "poses" / "index.json"
    pose_index = json.loads(pose_index_path.read_text(encoding="utf-8"))
    angle_rows = ordered_angles(pose_index)
    files = numbered_images(source)
    expected = set(range(1, len(angle_rows) + 1))
    size, mode = validate_images(files, expected)
    if size == (300, 400):
        print("注意：输入是 300×400 缩略图尺寸；如果另有原尺寸深度图，可用 --replace 重新导入（旧用户数据会先备份）。")

    target_root = pose_db.user_lib_dir("depth")
    target_img = target_root / "img"
    target_index = target_root / "index.json"
    if target_root.exists() and any(target_root.iterdir()) and not replace_existing:
        raise ValueError(
            f"目標資料夾已存在且非空：{target_root}。為避免覆蓋，先檢查內容；"
            "確認要完整替換時再加 --replace（現有資料會備份）。"
        )

    target_root.parent.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=".depth-import-", dir=target_root.parent))
    try:
        stage_img = stage_root / "img"
        stage_img.mkdir()
        index_data = make_index(pose_index, angle_rows, files, stage_img)
        (stage_root / "index.json").write_text(
            json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        backup = None
        if target_root.exists() and any(target_root.iterdir()):
            backup = target_root.with_name(
                f"{target_root.name}.backup-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            )
            if backup.exists():
                raise FileExistsError(f"備份目錄已存在：{backup}")
            target_root.replace(backup)
        try:
            stage_root.replace(target_root)
        except Exception:
            if backup is not None and backup.exists() and not target_root.exists():
                backup.replace(target_root)
            raise
    finally:
        if stage_root.exists():
            shutil.rmtree(stage_root)

    print(f"已導入 {len(files)} 张深度图 / {len(pose_index['poses'])} 组姿态")
    print(f"视角映射：{len(angle_rows)} 个有效角度条目；尺寸：{size or '混合'}；模式：{mode or '混合'}")
    print(f"中文文件名目录：{target_img}")
    print(f"索引：{target_index}")
    if backup is not None:
        print(f"旧数据快照：{backup}")
    print("原始素材目录未修改。重启 ComfyUI 后在 GG 深度库节点中使用。")


def main() -> None:
    parser = argparse.ArgumentParser(description="导入本地深度图并映射到 GG 姿态索引（不联网、不改源文件）")
    parser.add_argument("--source", required=True, type=Path, help="下载好的编号深度图目录")
    parser.add_argument("--replace", action="store_true", help="将已有深度图库完整备份后替换")
    args = parser.parse_args()
    try:
        install(args.source, args.replace)
    except Exception as err:
        parser.exit(2, f"导入失败：{err}\n")


if __name__ == "__main__":
    main()
