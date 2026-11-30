# ComfyUI-GuliPoses

<p align="center">
  <a href="docs/showcase.html"><img src="docs/screenshots/node-pose.png" alt="GG Pose Library" width="248"></a>
  <a href="docs/showcase.html"><img src="docs/screenshots/node-garment.png" alt="GG Garment Library" width="248"></a>
  <a href="docs/showcase.html"><img src="docs/screenshots/node-face.jpg" alt="GG Face Library" width="248"></a>
</p>

<p align="center"><sub>Pose 288 sets ｜ Garment 1405 outfits ｜ Face 44 images ｜ Depth 288 sets ｜ Shisei 57 outfits ｜ Anime Costumes 1,320 ｜ CharaDB outfits 440 ｜ Hair/appearance 122 ｜ CharaDB poses 246 — <a href="docs/showcase.html">click any image for the full-screen preview ↗</a></sub></p>

[![ComfyUI](https://img.shields.io/badge/ComfyUI-custom__nodes-4f8cff)](https://github.com/comfyanonymous/ComfyUI)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-2ea44f)](#license)
[![Poses](https://img.shields.io/badge/pose%20library-288%20sets%20%C2%B7%201439%20images-ff6b6b)](#data)
[![Garments](https://img.shields.io/badge/garment%20library-1405%20sets%20%C2%B7%206%20types-9b6bff)](#data)
[![Faces](https://img.shields.io/badge/face%20library-44%20images%20%C2%B7%20single%20angle-22c55e)](#data)

**Browse reference libraries inside the node, pick one, get an image.**

Nine libraries: poses, garments, faces, depth maps, China historical costumes, ギア anime outfits, CharaDB outfits, CharaDB hair/appearance, and CharaDB poses. Pick in the gallery to output an `IMAGE` for ControlNet / Depth / Lineart / IP-Adapter. CharaDB can prefer user-provided local images; other online catalogs continue to load from their source sites.

## Credits and Original Projects

We thank the creators and maintainers for their galleries and catalog data. Each node links to its corresponding source project at the bottom of the node for browsing and manual downloads.

The pose index (288 sets / 1,439 images / 4 series / 26 categories / 5 views) and Chinese translations come from **[anhao/ai-pose-gallery-zh](https://github.com/anhao/ai-pose-gallery-zh)**; `data/zh-dict.csv` corresponds to its `data/translations.csv`. The Shisei, ギア Anime Costume, and CharaDB Chinese catalogs also use pinned snapshots from that edition.

Original gallery author: **ギア** ([@giaaibusi](https://x.com/giaaibusi)), creator of the pose, depth, realistic costume, portrait, and anime-costume galleries. Shisei is provided by **wquguru**; CharaDB by **Taki** ([@taki_auto](https://x.com/taki_auto)). Chinese edition maintained by **Anhao** · X [@anhao_ai](https://x.com/anhao_ai) · GitHub: [anhao/ai-pose-gallery-zh](https://github.com/anhao/ai-pose-gallery-zh).

| Gallery | Original project | Node assets |
| --- | --- | --- |
| Pose library (mannequin) | [AI Pose Gallery](https://ai-pose-gallery.pages.dev/) · ギア | Local images |
| Pose depth library (Depth) | [AI Pose Depth Gallery](https://ai-pose-depth-gallery.pages.dev/) · ギア | Imported by the user; not bundled |
| Costume library | [AI Costume Gallery](https://ai-costume-gallery.pages.dev/) · ギア | Local images |
| Portrait library | [AI Portrait Gallery](https://ai-portrait-gallery.pages.dev/) · ギア | Source gallery |
| China historical costumes (Shisei) | [Shisei](https://github.com/wquguru/shisei) · wquguru; pose taxonomy based on ギア’s gallery | 57 outfits / 227 CC0 views; see `shisei/NOTICE` |
| Anime costumes | [AI Costume Anime Gallery](https://ai-costume-anime-gallery.pages.dev/) · ギア | Loaded from the source site only |
| CharaDB anime outfits | [CharaDB](https://charadb-2fi.pages.dev/) · Taki | User downloads are auto-named in user data; missing entries load online |
| CharaDB hair and appearance | [CharaDB](https://charadb-2fi.pages.dev/) · Taki | User downloads map to Chinese names by number/order and load locally |
| CharaDB poses | [CharaDB](https://charadb-2fi.pages.dev/) · Taki | User downloads are adapted to Chinese; views of one action are grouped |


Category ordering is adapted from the node-category priority extension in [ComfyUI-GuliNodes](https://github.com/guliacer/ComfyUI-GuliNodes). It only reorders category branches in Add Node and also works when installed on its own.

> Your imported images live in `ComfyUI/user/default/guliposes/`, outside the plugin folder — upgrades never touch them.

中文 · English

---

## Features

| Capability | Notes |
| --- | --- |
| No leaving the canvas | Thumbnail grid sits in the node; one click selects, columns follow node width |
| Three picking modes | Fixed pick for exact reproduction, library-wide random, range random |
| Random results are visible | The node jumps to what it actually picked; click a thumbnail to lock it, no seeds |
| Import your own images | Button, drag-and-drop, or `Ctrl+V`; set name / category / angle |
| Category priority | GuliPoses follows GuliNodes in Add Node by default; first category when GuliNodes is absent. Disable under GuliPoses → 节点菜单 → 节点分类置顶 |
| Chinese UI, zero deps | Only ComfyUI's bundled PIL / numpy / torch |

---

## Installation

```bash
cd ComfyUI/custom_nodes
git clone --depth 1 https://github.com/guliacer/ComfyUI-GuliPoses.git
```

No git? Grab the [Release archive](https://github.com/guliacer/ComfyUI-GuliPoses/releases/latest) (~244 MB) and extract it into `custom_nodes/`.

Already on an older version with your own images inside the plugin folder? **Don't delete the folder and reinstall** — upgrade like this:

```bash
python tools/upgrade.py full --from ComfyUI-GuliPoses-v1.2.4.zip --purge
```

Restart ComfyUI → right-click the canvas → **GuliPoses**, then choose a library node. Pose, realistic garment, face, and Shisei images ship with the repository; depth maps must be imported from local files. ギア Anime Costume remains online. CharaDB can use numbered images that the user places in user data, with source-site fallback for entries not imported.

---

## Nodes

All nine nodes share the same picking and gallery mechanisms, with a separate catalog per node. Parameters are Chinese; each outputs one `IMAGE` under `GuliPoses`.

| Node | Node ID | Library | Angles | Output |
| --- | --- | --- | --- | --- |
| GG 姿态库 | `GuliPosePicker` | 288 pose sets × 5 angles (1439 images, 4 series / 26 categories) | front / high / low / side / diag / random | `900×1200` |
| GG 服装库 | `GuliGarmentPicker` | 1405 outfits (6 types / 20 categories) | front only (control hidden) | `1366×2048` |
| GG 脸模库 | `GuliFacePicker` | 44 faces, extendable | front only (control hidden) | RGB |
| GG 深度库 | `GuliDepthPicker` | 288 pose sets / 1439 local depth maps; not bundled | front / high / low / side / diagonal / random | Local source size (currently 300×400) |
| GG 中国历代服装库 | `GuliShiseiPicker` | 57 outfits / 227 view images (10 historical series) | front / diagonal / side / back / random angle | Original image size |
| GG 动漫服装库 | `GuliAnimeCostumePicker` | 1,320 outfits (7 garment-type series / 8 source themes) | single angle (control hidden) | Source image size |
| GG 二次元服装库 | `GuliCharaDBPicker` | 440 outfits (15 categories / 7 garment-type series) | single angle (control hidden) | Local first, source fallback |
| GG 二次元发型与五官库 | `GuliCharaDBHairPicker` | 122 images (hair, bangs, hair colors/accessories, eye colors/shapes) | single angle (control hidden) | Local first, source fallback |
| GG 二次元动作库 | `GuliCharaDBPosePicker` | 246 actions / 281 images (8 categories, including 35 side views) | front / side / random angle | Local first, source fallback |
### Shared parameters

| Parameter | Active in | Notes |
| --- | --- | --- |
| 模式 (mode) | all | fixed pick / library-wide random / range random |
| 姿态 / 服装 / 脸模 / 深度图 / 历代服装 / 动漫服装 / 二次元服装 / 素材 / 动作 | fixed pick | Depth reuses pose action names; other libraries use their own Chinese names |
| 视角 (angle) | all | Multi-angle catalogs expose available views; single-angle catalogs hide this control |
| 筛选系列 (series) | range random | all + series of the current library |
| 筛选分类 (category) | range random | all + categories of the current library |

- No `seed`; the node does not take part in sampling. Parameters show/hide by mode, `widgets_values` order stays fixed.
- Node height is yours: drag it taller and the gallery shows more rows; switching modes never snaps it back.
- One image out; code and name are shown on the gallery badge.

### Library differences

- **Garment**: six series by outfit type — skirt 440 / dress 391 / pants 293 / innerwear·home 200 / top 58 / swimwear 23, with 20 sub-categories. The original season is kept in `season`, so the search box still finds「春」「派对」and English keywords (`pleated`, `denim`).
- **Face**: 44 by default, only a subset adapted. Want more? Drop images into `face/png/` under the user data folder; they are converted to WebP and the index is rebuilt on load.
- **Depth**: organized into the same 288 pose sets and five views as the pose library. Run `python tools/import_depth_db.py --source "your local depth-map folder"` to validate and import existing local files; they remain in user data and are not bundled.
- **China historical costumes (Shisei)**: 57 outfits and 227 front, diagonal, side, and back views across 10 historical series. The bundled original images are CC0; see `shisei/NOTICE`.
- **Anime costumes (ギア)**: 1,320 Chinese-indexed outfits. Images are loaded directly from the original gallery and are not mirrored into the repository or release archive.
- **CharaDB anime outfits**: 440 outfits across 15 source categories, grouped by garment type. Put your own numbered downloads in `charadb/downloads/`; the plugin creates Chinese-named copies and thumbnails and uses local files first.
- **CharaDB hair and appearance**: 122 images classified as hairstyles, bangs, hair colors, hair accessories, eye colors, and pupil shapes. Put downloads in `charadb_hair/downloads/`; trailing 1–4 digit numbers such as `-01`, `_001`, or `O0001` are accepted. If a whole batch has no numbers, files are matched from item 1 in natural filename order. Only reliable matches get Chinese category/name copies; ambiguous files keep their original names.
- **CharaDB poses**: 246 actions / 281 images across eight pose categories. The 35 matching front/side pairs share one action item; numbered files are matched by their trailing 1–4 digit sequence, while an entirely unnumbered batch follows natural filename order from item 1. Ambiguous files are not forced into the Chinese index and remain visible under their original filenames. Originals, copies, and thumbnails remain in user data and are excluded from source and release archives; entries without local downloads can load from the upstream gallery. See `charadb/NOTICE`.

---

## Picking modes

| Mode | Draws from | Use it for |
| --- | --- | --- |
| Fixed pick | exact「姿态」+「视角」 | you know the pose, or need to reproduce a result |
| Library-wide random | all 288 poses | batch exploration |
| Range random | intersection of series × category | a themed batch that still varies |

- Series/category are ignored in library-wide mode; the dropdown greys out.
- An empty combination does not error — it **silently widens** (series only, then whole library). The「候选 N 个」counter at the bottom shows the real pool.
- Random modes re-roll on every queue (`IS_CHANGED`, never cached); fixed pick uses the cache. To keep a result, click its thumbnail — mode switches to fixed pick and both pose and angle are written into the workflow.

---

## Gallery

The lower half of the node is a hand-drawn DOM gallery, six layers top to bottom:

| Layer | Content | Action |
| --- | --- | --- |
| Preview | current selection, badge `code · category · angle` | — |
| Angle bar | front / high / low / side / diag | one click swaps the whole grid |
| Tool row | series · search ·「导入」·「随机」 | filter / search / import / pick within view |
| Grid | columns follow node width, last row auto-balances | click to select |
| Footer | candidate count, current mode | — |
| Recommend | one line pointing at ComfyUI-GuliNodes | opens the repo |

- 「随机」picks within the **currently visible** range and switches to fixed pick — it pins that image into the workflow.
- If the preview is outside the current candidates (you just changed a filter), it dims and the badge gains a「上次 · 」prefix — that is the previous run, not an error.
- Pose codes repeat across series (`P001` exists in four), so the dropdown carries the series prefix.

---

## Data

**288 pose sets × 5 angles = 1439 images** (`full_sexy_P018` has no「仰视」; that angle falls back to front).

| Series | Poses |
| --- | --- |
| 全身单人-性感系 | 80 |
| 上半身单人 | 80 |
| 全身单人-标准系 | 73 |
| 双人互动 | 55 |

26 action categories, all names translated to Chinese with the Japanese original kept in `catJp` / `nameJp`.

### Garment library

**1405 outfits × single angle = 1405 images.** The source library was organised by season, so finding one pleated skirt meant four tabs — it is now organised by garment type: the first level picks the series, the second is the sub-type (length / cut / material).

| Series | Outfits | Sub-categories |
| --- | --- | --- |
| Skirt | 440 | mini 207 / pleated 114 / regular 82 / midi 37 |
| Dress | 391 | mini 247 / regular 94 / midi 40 / long 10 |
| Pants | 293 | long 182 / denim 68 / shorts 38 / wide 3 / jumpsuit 2 |
| Innerwear·home | 200 | set 173 / loungewear 27 |
| Top | 58 | knit 40 / shirt 13 / coat 3 / camisole 2 |
| Swimwear | 23 | swimwear |

- Classification looks only at the main garment keyword: `dress` → dress, `skirt` → skirt, otherwise pants; coats, bags and shoes never decide the first level.
- 14 outfits had the main keyword missing entirely; after checking each image they are pinned in `OVERRIDES` in `tools/garment_classify.py` (6 satin gowns → dress·long, 8 wide / straight / jumpsuit → pants).
- The original season stays in `season` (spring 213 / summer 254 / autumn 244 / winter 253 / innerwear 199 / party 48 / swimwear 54 / sexy 140) and is still searchable.

### Face library

**44 faces × single angle = 44 images**, all under the category「脸模」. Source images are PNG, converted to WebP.

It is a "parallel library" like garments: same index schema, gallery and import/delete logic, only the folder, angle set and source images differ. Adding a library = one entry in `pose_db.LIB_DIRS` + one `build_*_db.py` + one `GuliXxxPicker`.

### Layout

**Bundled assets live inside the plugin, your own assets live outside it** — upgrades only touch the plugin folder.

```
<plugin> ComfyUI/custom_nodes/ComfyUI-GuliPoses/
data/zh-dict.csv  # JP→ZH dictionary
inbox/            # ★ inbox: drop image packs here, imported on startup
poses/            # pose library · img/ thumbs/ index.json
garment/          # garment library · same
faces/            # face library · same; png/ is deprecated, keeps only a guide
shisei/           # China historical costumes · CC0 images and source notice
anime_costume/    # ギア anime outfits · index only, images linked remotely
charadb/          # CharaDB outfits · index only, images linked remotely
charadb_hair/     # CharaDB appearance metadata, no image files
charadb_pose/     # CharaDB pose metadata, no image files

<ComfyUI>/user/default/guliposes/   # ★ your assets, never touched by upgrades
├── inbox/           # second inbox, the safest one
├── pose/custom/     # imported images + meta.json + thumbs/
├── pose/png/        # conversion source: raw images go here
├── garment/…  face/…  shisei/…  anime/…
├── charadb/downloads/     # outfit originals (001–440)
├── charadb_hair/downloads/  # appearance originals (001–122)
├── charadb_hair/user_images/  # Chinese-named appearance copies
├── charadb_pose/downloads/   # pose originals (001–281)
└── charadb_pose/user_images/ # Chinese-named front/side copies
```

CharaDB imports need no script: put outfit, appearance, and pose downloads in their corresponding `downloads/` folders. Files with trailing 1–4 digit numbers are matched by number; an entirely unnumbered batch follows natural filename order from item 1. Only reliable matches get Chinese category/name copies and thumbnails; ambiguous files remain visible under their original filenames. Download originals are never moved or rewritten.

- Images are WebP (q95), not PNG: same 1439 files, 343 MB as PNG vs 104 MB as WebP.
- `<lib>/png/` is only a conversion source; the index reads WebP from `img/`. Converted output being overwritten is fine — your source images stay put and are re-converted on next start.
- Thumbnails are not shipped; an empty `thumbs/` is filled on first request (57 ms each), then served from browser cache.

Rebuild indexes only if you replaced or added bundled images:

```bash
python tools/build_pose_db.py "D:\path\to\pose-db-01"     # pose
python tools/build_garment_db.py "…\服装1407"              # garment
python tools/build_face_db.py [--clean]                   # face, --clean removes source PNGs
```

---

## Upgrades never delete your images

Your material lives in **`ComfyUI/user/default/guliposes/`**; the plugin folder only holds bundled images (overwritten on upgrade, rebuildable).

| What | Where |
| --- | --- |
| Imported images + display name / category | `user/default/guliposes/<lib>/custom/` |
| Raw images added in bulk | `user/default/guliposes/<lib>/png/` (depth uses its dedicated importer) |
| Depth maps and their index | `user/default/guliposes/depth/{img,index.json}` |
| Other libraries’ converted output, thumbnails, bundled index | inside the plugin, rebuildable |

Material left in old in-plugin locations is copied on startup (copy only, originals kept, `meta.json` merged):

```bash
python tools/userdata.py info      # how many files in each location
python tools/userdata.py migrate   # copy to the new location, keep originals
python tools/userdata.py move      # copy, then delete originals
python tools/userdata.py backup    # zip it
python tools/userdata.py prune     # list orphan thumbnails, --apply to delete
```

Move it off C: with `setx GULIPOSES_DATA_DIR "W:\AI\guliposes-data"`, then restart. Resolution order: env var → ComfyUI user dir → in-plugin `userdata/`.

### One-command upgrade

```bash
python tools/upgrade.py check                       # images left in old spots, un-drained inboxes
python tools/upgrade.py protect                     # copy only, originals untouched
python tools/upgrade.py protect --purge             # copy, verify, then delete originals
python tools/upgrade.py full --from gg-v1.2.4.zip   # protect + full replacement
```

`--from` accepts a zip or an extracted folder. It does five things in order: snapshot → move material (`meta.json` merged) → drain inboxes → per-file sha256 verify (refuses to delete originals on any difference) → align the plugin tree (`.git`, `.workbuddy*`, `inbox`, `dist` untouched).

Build your own release package:

```bash
python tools/pack_release.py            # → dist/ComfyUI-GuliPoses-v<version>.zip
python tools/pack_release.py --list     # manifest only
```

No `.git`, no `__pycache__`, and **no user material** (`custom/`, `png/` images and `meta.json` are excluded) — safe to hand to someone else.

---

## Import your own images

Click「导入」, drag images onto the panel, or press `Ctrl+V` on the canvas — all three open the import dialog. Images land in `user/default/guliposes/pose/custom/` and join the index on the next scan; no rebuild, no restart.

| Field | Purpose |
| --- | --- |
| Name | display name (defaults to filename); shared names get numbered |
| Category | pick an existing one or type a new one |
| Angle | front / high / low / side / diag |

- **One file = one angle**; same name + different angle merges into one entry, same name + same angle is saved as「名称 (2)」— nothing is overwritten.
- After import the node selects the new image and switches to an angle it actually has; random modes just add it to the pool.
- **Right-click a custom thumbnail to delete**, removing every angle of that pose (with confirmation).
- Everything lands in series「我的姿态」, sorted first; display names live in `meta.json`.

---

## Bulk import

No clicking through hundreds of files. Drop them into the **inbox** and restart ComfyUI:

```
ComfyUI/custom_nodes/ComfyUI-GuliPoses/inbox/
├── pose/      → pose library, series「我的姿态」
├── garment/   → garment library
├── face/      → face library
├── depth/     → depth library
├── shisei/    → China historical costume library
├── anime/     → ギア anime costume library
├── charadb/   → CharaDB anime costume library
└── the root also works, treated as poses
```

- **Accepted**: single images, whole folders (recursive), zip archives (any nesting).
- **Not touched**: everything else (readme, txt, psd) stays where it is.
- Drained files are **moved**, not copied; skip the restart with `python tools/import_batch.py --scan`.

**Multi-angle detection**: a filename ending in `front` / `side` / `high` / `low` / `diag` (or the Chinese equivalents, separators `_` `-` space `·`) has the suffix stripped and same-named files merged into one multi-angle pose. Single-angle libraries still strip the suffix but keep the angle at front.

| Inbox location | Notes |
| --- | --- |
| `custom_nodes/ComfyUI-GuliPoses/inbox/` | convenient, **but a delete-and-reinstall upgrade removes un-drained files** |
| `ComfyUI/user/default/guliposes/inbox/` | outside the plugin, safest |

| Command | Purpose |
| --- | --- |
| `python tools/import_batch.py --scan` | drain both inboxes |
| `python tools/import_batch.py "D:\pack" --lib garment` | import a path directly (folder or zip) |
| `--cat name` | category to use, default「自定义」 |

---

## Companion plugin

This plugin only moves a pose library into the canvas. **[ComfyUI-GuliNodes](https://github.com/guliacer/ComfyUI-GuliNodes)** is a Chinese-workflow utility collection — 38 nodes, zero extra dependencies, no conflicts.

| You want | GuliNodes has |
| --- | --- |
| Tidy the canvas, align nodes | toolbar: colour, align, equal size, auto spacing, batch tidy |
| Get 1024×1536 to line up to 8 | `GG 图像宽高` / `GG Latent` |
| Batch crop, resize, colour | `GG 图像裁剪` / `GG 图像缩放` / `GG 色彩校正` |
| Prompt writing | `GG 提示词增强qwen2.1` / `GG 提示词优化qwen2.1` |
| Free VRAM, unload models | `GG 内存清理` |

```bash
cd ComfyUI/custom_nodes && git clone https://github.com/guliacer/ComfyUI-GuliNodes.git
```

Look for the **GG** or **GuliNodes** category in the right-click menu (this plugin lives under **GuliPoses**).

---

## Changelog

### Unreleased — 2026-11-30

- Add Node places GuliPoses immediately after GuliNodes by default, or first when GuliNodes is absent.
- Added GuliPoses → 节点菜单 → 节点分类置顶; disabling immediately restores category order. Most Relevant, search relevance, node inputs, and existing workflows are preserved.

### v1.2.8 — 2026-11-27

- Added a source-project link at the bottom of each of the nine gallery nodes, so users can visit the original project and download materials themselves.
- Moved original creators, Chinese-edition credits, and all nine gallery sources near the top of the README; added CharaDB hair/appearance and pose attribution.

### v1.2.7 — 2026-11-27

- CharaDB hair/appearance and pose imports now accept 1–4 digit suffixes and match a fully unnumbered batch from item 1 in natural filename order.
- Duplicate, out-of-range, and otherwise ambiguous files are no longer forced into Chinese metadata; the original file and filename remain visible in the node.

### v1.2.6 — 2026-11-27

- Added GG CharaDB Hair & Appearance (122 images) and GG CharaDB Pose (246 actions / 281 images), with Chinese categories, names, search terms, and independent galleries.
- Appearance assets are grouped into six categories; poses are organized into eight categories, with front/side views combined under the same action.
- Drop downloads into each library's `downloads/` folder. Numbered files match by suffix, while a fully unnumbered batch follows natural filename order; only reliable matches get Chinese-named copies and thumbnails. Originals are retained and all image assets stay out of source and release archives.

### v1.2.5 — 2026-11-27

- Added GG China Historical Costumes, GG Anime Costumes, and GG CharaDB costume nodes, each with an independent gallery, index, route, and custom-image space.
- Added the Shisei local catalog (57 outfits / 227 views); ギア Anime Costume remains online. CharaDB users can drop their own numbered downloads in user data to map them to Chinese names/categories and use local copies; these images are excluded from release archives.
- Restricted remote image sources and paths, rejected redirects, and suppressed browser referrers. On Windows, Python certificate-chain errors retry through the system TLS verifier without disabling validation.
- Documented source authors, attribution, and asset-use terms in the bilingual README and notices.

### v1.2.4 — 2026-11-27

- Added the GG Depth Library node with the pose library’s actions, series, categories, and five-view behavior, under an independent route and gallery.
- Added a local depth-map importer that validates numbered images and readability, matches the source gallery’s series order, and creates Chinese filenames and the pose-mapped index while preserving the source files.
- Depth-map assets stay in ComfyUI user data and are excluded from the source repository and release archive.

### v1.2.3 — 2026-10-30

- Added the garment library (1405 outfits / 6 types) and face library (44 faces); three nodes now.
- Garment library regrouped by outfit type instead of season.
- User material moved to `user/default/guliposes/`; upgrades no longer overwrite it.
- Old in-plugin material migrates on startup; `meta.json` is merged, not replaced.
- New inbox: drop packs into `inbox/`, restart, imported — folders and zip included.
- Angle suffixes in filenames are detected and same-named files merge into multi-angle poses.
- New `upgrade.py`: move material first, verify, then replace the tree.
- New `pack_release.py`: builds the release zip without user material.
- New `userdata.py` and `import_batch.py` management scripts.
- Startup log now flushes, so redirected logs show it too.
- Fixed `meta.json` being overwritten during migration and orphan thumbnails after deletion.

### v1.0.0 — 2026-10-29

- First release: pose library with 288 sets × 5 angles, pick inside the gallery.
- Three picking modes: fixed pick / library-wide random / range random.
- Import your own images (button / drag-and-drop / `Ctrl+V`).
- Bundled images switched to WebP, repository 370 MB → 105 MB.
- Thumbnails no longer shipped, generated on first browse.

---

## Source and asset terms


- The root [MIT license](LICENSE) covers this project’s code, not source images or catalog data. The Chinese edition also says source-material rights belong to their respective creators; consult each source’s terms.
- Shisei’s upstream declares its images **CC0 1.0 Universal**. The license text and attribution notes are included in `shisei/LICENSE-images` and `shisei/NOTICE`.
- ギア’s anime-costume images load directly from the source site and are not stored in this repository or release archive. The upstream source terms prohibit redistribution, reposting, and resale of image data and restrict certain uses; see the source terms.
- CharaDB’s tag data is declared CC0; its images are not under MIT or CC0. The plugin does not download or distribute CharaDB images. Copies that a user places in `charadb/downloads/` stay in that ComfyUI user-data directory and are excluded by release packaging; entries without local copies continue to load from the source site. The upstream terms restrict image uses; see `charadb/NOTICE` and the upstream license.
- The depth importer only maps files already present on the user’s computer; it does not download depth images.

> Image and source-data rights remain with their respective creators. This project organizes indexes and displays remote images only under the applicable source terms; it does not claim rights to those assets or affiliation with their sources.

Companion: [guliacer/ComfyUI-GuliNodes](https://github.com/guliacer/ComfyUI-GuliNodes) · Framework: [ComfyUI](https://github.com/comfyanonymous/ComfyUI)

---

## License

- The **code** is MIT, see [LICENSE](LICENSE); it does not cover source images or data in any library. Each gallery has separate source terms; see Credits and the included `NOTICE` files.
- The library contains **adult-oriented content**: the sexy pose series and the sexy / innerwear / swimwear garment series are for artistic creation, pose and outfit reference, and technical study only. Not for minors.
- This project is not affiliated with any of the source repositories above.
