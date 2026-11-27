# AGENTS.md

给在本仓库工作的 AI 与开发者。**动手前先读本文件**；新增或修改功能前先过「二、设计自检」。
本文件与 `ComfyUI-GuliNodes/AGENTS.md` 同源，规则能共用就共用，本项目另有出入的地方写在对应条目里。

## 一、项目与落位

把白模（3D mannequin 线稿）姿态图库搬进画布，并扩展出平行图库：主节点 **GG 姿态库**（`GuliPosePicker`）、
服装穿搭 **GG 服装库**（`GuliGarmentPicker`）、深度图 **GG 深度库**（`GuliDepthPicker`）、历代服装 **GG 中国历代服装库**（`GuliShiseiPicker`）、在线图库 **GG 动漫服装库**（`GuliAnimeCostumePicker`）与 **GG 二次元服装库**（`GuliCharaDBPicker`）、**GG 二次元发型与五官库**（`GuliCharaDBHairPicker`）及 **GG 二次元动作库**（`GuliCharaDBPosePicker`），同属分类 `GuliPoses`，节点内画廊选图、只输出一张图。
后端以「库（lib）」抽象：`pose`=姿态库、`garment`=服装库、`face`=脸模库、`depth`=深度图库、`shisei`=历代服装、`anime`=ギア动漫服装、`charadb`=CharaDB 服装、`charadb_hair`=发型与五官、`charadb_pose`=动作姿势；加库需在 `pose_db.LIB_DIRS` 加一项并写一个 `GuliXxxPicker` 节点；素材要求不同的库使用专用建库 / 导入工具。
定位是**轻量、中文友好、零额外 Python 依赖**。

| 位置 | 职责 |
| --- | --- |
| `__init__.py` | 插件入口，只导入映射并声明 `WEB_DIRECTORY`，**不写逻辑**（路由在 `api_routes` 导入时自注册） |
| `nodes.py` | 九个图库节点共用 `_pick` 取图；三种取图模式、`IS_CHANGED` 缓存策略、`ui.picked` 回传 |
| `pose_db.py` | 多库（`LIB_DIRS`）索引缓存、候选池与回退链、视角解析、缺图回退；所有公开函数带 `lib` 参数，无参即 `pose`，并按编号映射 CharaDB 用户下载图 |
| `api_routes.py` | 按库前缀隔离的只读 / 上传 / 删除路由（`/guliposes/*`、`/guligarments/*`、`/gulifaces/*`、`/gulidepths/*`、`/gulishisei/*`、`/gulianimecostumes/*`、`/gulicharadb/*`、`/gulicharadb-hair/*`、`/gulicharadb-pose/*`），全部带路径穿越防护；导入时按库自注册 |
| `web/` | 前端扩展，文件名 `gg-<功能>.js`：姿态 `gg-pose-gallery.js`、服装 `gg-garment-gallery.js`、脸模 `gg-face-gallery.js`、深度 `gg-depth-gallery.js`、历代服装 `gg-shisei-gallery.js`、动漫服装 `gg-anime-costume-gallery.js`、CharaDB `gg-charadb-gallery.js`、发型/五官 `gg-charadb-hair-gallery.js`、动作 `gg-charadb-pose-gallery.js`（同构，各用独立节点名 / 路由前缀 / 防重复标记） |
| `poses/img/` | 姿态库内置原图，1439 张 900×1200 **WebP**（约 104 MB），**随仓库分发** |
| `poses/thumbs/` | 姿态库画廊缩略图，**不入库**——缺失时由 `pose_db.ensure_thumb()` 用原图现生成 |
| `poses/index.json` | 姿态库索引，**随仓库分发**；`img` 字段记实际落盘的扩展名 |
| `garment/img/` | 服装库内置原图，1405 张约 1366×2048 **WebP**，**随仓库分发**（与 `poses/` 平级，在插件根目录下） |
| `garment/thumbs/` | 服装库画廊缩略图，**不入库** |
| `garment/index.json` | 服装库索引（单角度），**随仓库分发** |
| `faces/img/` | 脸模库内置原图，默认 44 张 **WebP**，**随仓库分发**（与 `poses/` 平级，在插件根目录下） |
| `faces/thumbs/` | 脸模库画廊缩略图，**不入库** |
| `faces/index.json` | 脸模库索引（单角度），**随仓库分发** |
| `shisei/img/` | Shisei 历代服装 227 张 CC0 WebP 原图，**随仓库分发**；所有 `thumbs/` 派生、不入库 |
| `shisei/index.json` | 历代服装索引（57 套 / 10 系列 / 男装、女装），随仓库分发 |
| `anime_costume/index.json` | ギア动漫服装 1320 条在线索引；原站图像不镜像进仓库 |
| `charadb/index.json` | CharaDB 440 条中文服装索引；用户下载图自动匹配，插件本身不镜像图片 |
| `data/charadb-aux-zh.json`、`tools/build_charadb_aux_db.py` | CharaDB 发型/五官及动作元数据快照、中文索引生成器，不包含图片 |
| `charadb_hair/index.json` | 122 条发型/五官索引（6 分类），用户图片自动本地优先 |
| `charadb_pose/index.json` | 246 组动作 / 281 张图片索引；35 组正侧面合并 |
| `<user>/charadb_hair/{downloads,user_images,user_thumbs}/` | 发型/五官下载原件、中文副本与缩略图；全部仅用户本地保存 |
| `<user>/charadb_pose/{downloads,user_images,user_thumbs}/` | 动作下载原件、带视角中文副本与缩略图；全部仅用户本地保存 |
| CharaDB 本地导入规则 | 文件名末尾支持 1～4 位编号；整批无编号时按自然顺序从第 1 张适配；重复/越界/混合歧义图保留原名展示，不强行中文化 |
| `<user>/charadb/downloads/` | 用户放置自己下载的 CharaDB 服装原图；按文件尾号自动关联 O001…O440，原件不移动 |
| `<user>/charadb/user_images/` | 按索引中文分类 / 名称生成的用户本地副本；画廊和节点本地优先，发行包排除 |
| `<user>/charadb/user_thumbs/` | 用户本地副本的派生缩略图，发行包排除 |
| `anime_costume/NOTICE`、`charadb/NOTICE` | 远程图片来源、署名与上游使用条款 |
| `user/default/guliposes/depth/{img,thumbs,index.json}` | 深度图用户素材与映射索引，中文文件名，**在插件外面，不随仓库/发行包分发** |
| `faces/png/` | **用户放原始图（默认 PNG）的默认目录**，`auto_build` 自动转 `faces/img/*.webp` 并重建索引；原图**不入库**（只保留一份 README 说明） |
| `user/default/guliposes/<lib>/custom/` | 用户各自导入的姿态 / 服装 / 脸模 / 深度图 / 历代服装 / 动漫服装 / CharaDB（**在插件外面**，v1.2.2 起）；缩略图由插件生成在 `custom/thumbs/`，名称 / 分类 / 视角记在 `custom/meta.json` |
| `data/zh-dict.csv` | 日→中对照表，重建姿态索引时需要 |
| `tools/` | `build_pose_db.py`（姿态）、`build_garment_db.py`（服装）、`build_face_db.py`（脸模，含 PNG→WebP 转换）建索引、`optimize_library.py` 转 WebP；`retag_garment.py`（按类型重排服装分类）+ `garment_classify.py`（归类规则）；`userdata.py`（用户素材查看/迁移/备份）、`upgrade.py`（升级保护 + 全量替换）、`pack_release.py`（打发行包）；`tools/import_depth_db.py`（本机深度图校验、中文命名与姿态映射）；`build_shisei_db.py`、`build_anime_costume_db.py`、`build_charadb_db.py` 生成固定快照索引；`fetch_shisei_images.py` 仅抓取 Shisei CC0 清单图片；`tools/verify/*.mjs` 无头验证；`tools/verify/charadb-local-import.py` 隔离验证 CharaDB 本地导入 |

- 节点 ID `GuliPosePicker` 稳定且唯一，改动会断旧工作流。
- 显示名用**中文**，统一 `GG ` 前缀（与 GuliNodes 的 `GG 图像宽高` 等一致）。
- 分类统一 `GuliPoses`。
- 新增前端扩展放 `web/`，`app.registerExtension({ name: "ComfyUI.GGPoses.<功能>" })`。

### 图库资源（`poses/`）

- **原图用 WebP，不用 PNG**。同一批白模线稿，PNG 要 343 MB，WebP q95 只要 104 MB（实测 PSNR 50.9 dB、最大像素差 8/255、放大 2.3 倍看不出差别）。仓库体积直接决定 clone 体验，这条不要退回 PNG。转换用 `tools/optimize_library.py`，`--dry-run` 可先估算。
- **缩略图不入库**。1439 张缩略图能从原图算出来，没必要让每个人下载。`pose_db.ensure_thumb(thumb_name)` 在文件缺失时用原图现生成（同 stem 不同后缀，`xxx.webp` → `xxx.jpg`），走临时文件 + `uuid` 后缀 + 原子 `replace`，并发请求同一张不会读到半个 JPEG。实测 288 张全部现场生成 2.8 s / 单张 57 ms，浏览器懒加载只取可视区。
- **索引的 `img` 字段必须写实际存在的文件名**。`build_pose_db.py` 的 `resolve_img()` 按 `.webp` → `.png` → `.jpg` 顺序找，找到哪个写哪个；`nodes.py` 用 `Image.open()` 读，WebP 与 PNG 走同一条路径，不需要分支。
- 改图库格式后要重跑 `build_pose_db.py`，否则索引还指着旧扩展名，画廊与节点都会 404。

### 自定义姿态库（`poses/custom/`）

- **不进 `poses/img/`**：内置库随时可能被 `build_pose_db.py` 重建，用户数据必须分开；靠扫描合并，不写进 `index.json`。
- **不加节点参数**：导入是资源管理，结果直接落进既有的 `姿态` / `筛选系列` / `筛选分类` 下拉，参数仍是 5 个，旧工作流照常打开。**这条是设计基线，不要再改成「加一个自定义库参数」**。
- 一个文件 = **一个视角**，`root="custom"`、系列 `我的姿态`；显示名 / 分类 / 视角记在 `custom/meta.json`（`{文件名: {name, cat, angle}}`），**不要靠文件名编码这些信息**。
- **同名归并**：显示名相同 + 视角不同 = 同一个姿态的多个视角，合成一条记录；显示名相同 + 视角也相同 → 另起 `(2)` 后缀，**不覆盖、不丢图**。`label` / `no` 必须全局唯一（下拉与 `byLabel` 都按它索引），`no` 形如 `custom/<显示名>`。
- 扫描按「文件名+大小+修改时间」签名缓存；签名没变不重扫、不解码图片。`meta.json` 另按 mtime 缓存。导入/删除后把 `_custom_sig` 置 `None` 触发重扫。
- 缩略图由 `_make_thumb()` 生成（长边 320、透明铺白、JPEG 86），坏图跳过并在控制台报文件名。
- 文件名过 `safe_filename()`：去路径、去非法字符、补扩展名、躲 Windows 保留字、截 60 字符；删除走 `delete_custom()` 校验父目录，不接受任何相对路径。
- **导入接口一次收齐所有分片再落盘**：要先知道总张数，才能给「统一名称」自动补 `1 / 2 / 3` 序号。响应里带 `nos`（与 `saved` 一一对应），前端拿它跳转——显示名是用户填的，还可能在重名时被加序号，**不能从文件名反推 `no`**。
- **导入后要切到新图实际拥有的视角**：用户可能导入的是「侧面」，而画廊停在「正面」，不切就会显示「该角度缺图」。

### 多库架构（pose / garment …）

后端把姿态、穿搭和参考素材图库抽象成可实例化的**库（lib）**：`pose`、`garment`、`face`、`depth`、`shisei`、`anime`、`charadb`、`charadb_hair`、`charadb_pose` 共用同一查询、取图、自定义导入与节点机制；远程图库只保存索引，不镜像第三方原图。

- **中心配置 `pose_db.LIB_DIRS`**：各库的 `index` / `img` / `thumb` / `custom` / `custom_thumb` / `custom_meta` / `angles` 全写在这里。加库第一步就是往这里加一项。
- **所有查询函数带 `lib: str = "pose"` 形参**：`index` / `pool` / `find_pose` / `series_options` / `category_options` / `angle_choices` / `resolve` / `ensure_thumb` / 自定义读写全部如此，**无参即姿态库**，老节点签名零回归。每个库独立缓存（按 `lib` 分桶），互不污染。
- **加库三步走**：①在 `LIB_DIRS` 加一项（`index`/`img`/`thumb`/`custom` 指到该库根目录——姿态在 `poses/`，服装在 `garment/`，脸模在 `faces/`，Shisei 在 `shisei/`；这些本地库在插件根目录平级，远程库（anime / charadb*）只随包带索引、不带原图）；②写 `tools/build_<lib>_db.py` 生成 `<lib>/index.json` 并把原图平铺进 `<lib>/img/`（分类信息全写索引，不靠子目录分堆）；③加一个 `GuliXxxPicker` 节点，`INPUT_TYPES` 调 `pose_db.*("<lib>")`、`pick` 调 `_pick("<lib>", ...)`。节点 ID 稳定且唯一，不要改已有的 `GuliPosePicker` / `GuliGarmentPicker` / `GuliFacePicker`。
- **路由按前缀隔离**：`register_lib(lib, prefix)` 注册 `/<prefix>/*`，姿态=`guliposes`、服装=`guligarments`、脸模=`gulifaces`、深度=`gulidepths`、历代服装=`gulishisei`、动漫服装=`gulianimecostumes`、CharaDB 服装=`gulicharadb`、发型/五官=`gulicharadb-hair`、动作=`gulicharadb-pose`；`_serve()` 始终把目标路径限制在对应 `img` / `custom` 目录内（路径穿越防护不能省）。导入时 `register()` 按库逐个注册，脱离 ComfyUI（`PromptServer.instance` 为空）时直接跳过、不影响单独 import。
- **前端画廊同构**：`web/gg-<lib>-gallery.js` 用 `NODE_NAME` / 路由前缀 / `__<prefix>Apply` 三处参数化；深度图库与姿态库一样是五视角；单角度库（服装、脸模、动漫服装、CharaDB 服装与发型/五官）`angles` 退化为 `[{key:"front",label:"正面"}]`，`applyVisibility()` 与视角按钮栏按「不生效不展示」自动隐藏「视角」控件。单角度库的 `angle_choices()` 只返回 `["正面"]`（**不**追加「随机视角」），`pick_angle()` 把「正面」映射回 `front`。
- **索引 schema 与姿态库一致**：`angles`、`series`(key/name/nameJp/short/count)、`poses`(no/series/code/cat/name/nameJp/angles/label)。服装额外带 `keywords`（英文关键词，供画廊搜索）与 `season`（原季节：春/夏/秋/冬/内衣/派对/泳装/性感）；脸模 `cat` 统一为 `脸模`；姿态没有 `keywords`。
- **服装库的系列 = 穿搭类型，不是季节**：`dress`/`skirt`/`pants`/`top`/`innerwear`/`swimwear` 六类，`cat` 是二级细分（迷你 / 中长 / 百褶 / 牛仔 / 阔腿 / 连体 / 套装…），规则在 `tools/garment_classify.py`（只看主件；外套与配饰不参与一级判定；`LNG-` 前缀强制归内衣，因为里面的 `shorts` 是睡裤）。改规则后跑 `tools/retag_garment.py`（默认预演、`--apply` 落盘并备份），不要手改 1400 条 `cat`。`build_garment_db.py` 调同一模块，重建不会退回季节分法。
- **关键词漏了主件的个例走 `OVERRIDES`，不要放宽规则**：这 14 套的源关键词只写了材质和配饰（`satin gloves heels`、`grey pleated loafers bag`），逐张看图确认后钉在 `garment_classify.py` 的 `OVERRIDES` 里（6 套缎面及地礼服 → 连衣裙·长款，8 套阔腿/直筒/连体裤 → 裤装）。**不要**为它们把 `pleated`、`satin` 加进裙装判定——`pleated` 多数场合指裤褶，放宽会把普通长裤吸进半身裙。
- **`label` 格式是 `<cat> <code>`**（如 `半身裙·迷你 SPR-0001`），它是节点参数值，改格式等于让旧工作流的选中项失效；需要改时同步在条目里留 `labelOld`。`find_pose()` 还有第三层兜底：从任意 label 里抠编号（`SPR-0001`）按 `code` 回查，改名改过不止一轮时中间那版名字两头都对不上（`labelOld` 只留最早一版），靠编号仍能找回。
- **原始图自动转换**：`pose_db.auto_build(lib)` 扫描 `<lib>/png/`（`RAW_SUBDIR`，默认放原始图的目录；也兼容库根目录与 `img/`），把非 WebP 原始图（默认 PNG）转成 WebP（`WEBP_QUALITY=95`、`WEBP_METHOD=4`、保持原尺寸），再以 `img/*.webp` 重建索引。`index(lib)` 每次先做两道检查：`_raw_pending()`（png/ 里有新图或更新的图）与 `_img_pending()`（img/ 里的 WebP 被增删），命中就重建，所以「丢图即用、删图即消失」，都不用跑脚本。`tools/build_face_db.py` 是手动入口（`--clean` 转换后删原始 PNG）；`pose_db.raw_dir(lib)` 返回该目录，供报错信息引用。
- **`imgSig` 保护**：`auto_build` 在索引里写 `imgSig = [img/ 的 WebP 数, 最新 mtime_ns]`，`_img_pending()` 只对带该字段的索引生效。姿态库/服装库的手工索引没有这个字段 → 永不自动重建，人工整理的元数据不会被覆盖。新增库若也用 `auto_build`，这条自动生效。远程图库的原图令牌、HTTPS host、扩展名与 path 必须各自固定 allowlist；远程加载不可跟随重定向。浏览器 `<img>` 使用 `no-referrer`，不得向来源站泄露本地画布地址。Windows 的 Python TLS 回退必须使用系统 Schannel 且保持证书校验，不能关闭验证。
- **用户素材一律在插件外面，这条界线不能破**：内置素材（`img/`、`thumbs/`、`index.json`）随仓库分发，被升级覆盖是预期行为；用户自己放的东西（导入的图、原始图）必须在 `ComfyUI/user/default/guliposes/<lib>/{custom,png}/`。代码里访问这两个目录**只能**通过 `custom_dir(lib)` / `raw_dir(lib)`，不要拼 `NODE_DIR / "custom"`——插件升级有 `git pull`、删文件夹重新解压、管理器覆盖三条路，后两条会整目录替换。
- **老位置迁移只复制、不删源**：`migrate_legacy_userdata()` 默认 `move=False`，且只搬图片与 `meta.json`（`README` 之类说明文件不搬，新位置有自己的一份，搬过去会把新版说明覆盖成旧的）。`ensure_userdata()` 在 `__init__.py` 里调一次，失败只打日志、不影响节点。
- **`meta.json` 只能合并、不能覆盖**：新老位置的 meta 各有记录，直接 `copy2` 会把对方的显示名 / 分类 / 视角抹掉——图还在但全变成文件名 + 正面，等于用户自定义内容失效。走 `_merge_meta_file()`，并集里新位置优先。
- **收件箱结算规则**：两个位置（插件内 `inbox/` 与 `USER_DATA_ROOT/inbox/`）都扫；只搬图片（`IMAGE_EXTS`）和 `.zip`，**非图片文件（readme、txt、psd）一个都不删**；搬完删源、清空壳目录，`inbox/` 根目录本身保留当入口。单张超过 `MAX_INBOX_FILE`、zip 超过 `MAX_ZIP_ENTRIES` 的一律跳过并打日志，别让一个几百 MB 的包把启动卡住。
- **深度图按原站编号映射**：`tools/import_depth_db.py` 按上游图库 D 清单的系列顺序（`full_sexy` → `full_single` → `upper80v2` → `pair60`）及 `poses/index.json` 的姿态 / 视角顺序，将连续编号文件复制到用户数据目录并命名为「系列_编号_动作_视角」；不能直接沿用本地 index 的系列排列。源文件不改，严格校验重复、缺号和解码失败；映射库不启用 `auto_build`，以免丢失多角度动作元数据。
- **视角靠文件名后缀推断**（`_split_angle`）：`front/side/high/low/diag/back` 与中文「正面/侧面/俯视/仰视/斜侧/背面」，分隔符 `_ - 空格 ·`。单角度库（服装 / 脸模）没有 side 这些角度，但**后缀照样要剥**，只是角度按正面——不剥会在显示名里留个没用的 `_side`。
- **全量替换必须走 `tools/upgrade.py`，不许手写 rm/copy**：顺序是「快照 → 搬素材 → 结算收件箱 → 逐文件 sha256 校验 → 对齐目录」，校验有差异就拒绝删原件。替换时 `.git`、`.workbuddy*`、`inbox`、`dist` 四类永不参与删除——前两个是版本库与项目记忆，`inbox` 里是用户没结算的图包，`dist` 放发行包。改这段逻辑要同步跑 `full --dry-run` 看删除清单。
- **发行包不许带用户数据**：`tools/pack_release.py` 的排除规则里，`poses|garment|faces/{custom,png}/` 下的图片、`meta.json`、`thumbs/` 一律剔除，`.workbuddy*` 与 `MANIFEST.txt`（打出来的产物）同样剔除，否则下次打包会把上次的清单吃回去。改规则后跑 `--list` 用 `grep` 确认零命中。
- **缓存精度**：`_builtin` 的缓存键用 `st_mtime_ns`（秒级会在同一秒内重建后读到旧数据）；`_convert_to_webp` 同样按纳秒比较，同名覆盖源图能识别出来。
- 验证多库时务必确认**跨库不串**：`pool(lib="pose")` 仍应只有姿态、`pool(lib="garment")` 只有服装、`pool(lib="face")` 只有脸模、`pool(lib="depth")` 只有深度图，自定义图按各自 `custom/` 落盘。

## 二、动手前：设计自检（强制）

**适用范围**：新增节点、新增前端扩展、给节点加参数/选项/输出、重写已有能力。
**先过一遍下面 6 项并把结论说出来，再动代码。** 最常见的返工不是写错，而是「做出来了但本来不该做」。

1. **必要性**——已有能力换个用法能不能覆盖？是用户明确要求，还是「顺手加的」（顺手加的不做）？
2. **闭环**——后端 `pick`、前端交互、错误信息、文档四处都跟上了吗？空库 / 缺图 / 空候选集都想过吗？
   错误信息是中文且能说清「哪错了 + 怎么改」吗？新参数进旧工作流会不会回退默认？
3. **更优方案**——至少想两个再选一个。优先级：ComfyUI 原生机制 > 复用已有函数 > 新写前端补丁。
   **能用「把名字取成中文」解决的，就不要写显示层补丁**（见「三」）。
4. **中文参数**——显示名、参数名、选项值、输出名、分类、提示与错误信息一律中文（技术专名除外）。
5. **可简化**——参数越少越好：一个选择器能推导出来的不要暴露两个输入；选择器让某些输入失效时按「四」隐藏；默认值要能「不填也能用」。
6. **收尾**——同步中英双份 README（含更新记录）与致谢。

**结论指向「不做」或「改成改已有实现」时，这就是正确结果**，不要因为已经动手了就硬推下去。

## 三、命名与文案

- 用户可见的一切用中文：节点显示名、参数名、选项值、输出名、分类、tooltip、错误信息。
  技术专名保持原样（`IMAGE`、`Latent`、`PNG`、`lanczos` 等）。
- **参数名直接写成中文**（`模式` / `姿态` / `视角` / `筛选系列` / `筛选分类`），不要用英文标识符 + 显示层映射：
  ComfyUI 1.5x 前端的下拉框把 `widget.name` 直接画在按钮里，**不读 `widget.label` / `displayName`**。
  为这个写过「绘制期临时改 `name` 再还原」的补丁，属于能避免的复杂度，已删除。参数名中文同时让 `graphToPrompt()`
  的键、报错信息、第三方 API 调用全是中文，闭环一致。
- 同一概念跨插件用同一个词：与 GuliNodes 统一「视角」「系列」「分类」「模式」。
- 错误信息中文、可行动：说清哪里错了 + 怎么改，不要只抛原始异常。
- JS 用现代 ES module 写法，优先 `const` / `let`。
- 文件含中文与 Unicode，编辑时保持 UTF-8、换行 LF。

## 四、显示规则：不生效不展示

**原则（输入、输出都适用）**：节点只展示当前选择下真正生效的内容。
`pick()` 只在某个 `模式` 取值下才读的输入，对其它取值就是失效输入，必须隐藏。

当前口径（`applyVisibility()`）：

| 模式 | 露出 |
| --- | --- |
| 固定选中 | 模式 / 姿态 / 视角 |
| 全库随机 | 模式 / 视角 |
| 范围内随机 | 模式 / 视角 / 筛选系列 / 筛选分类 |

### 为什么这里是前端隐藏，而不是 `DynamicCombo`

GuliNodes 首选后端 `io.DynamicCombo`，本项目不适用：本节点含 **DOM 面板**、`IS_CHANGED` 与 `onExecuted` 联动，
且模式切换要同步重绘画廊——这些都必须由前端在同一时刻知道「现在是哪个模式」。所以照该文件「四」的例外分支走前端隐藏。

- 隐藏手法：`widget.computeSize = () => [0, -4]` + `widget.hidden = true`，原始 `computeSize` 存 Map 以便还原；
  收完之后 `node.setSize([w, node.computeSize()[1]])`。
- `applyVisibility()` 必须**幂等**、能在切换后重新同步、并对找不到的控件安全跳过；
  用 key 串（`showPose|showFilters`）去重，避免每次同步都重排节点。
- 三个调用点都不能少：`syncFromWidgets()` 末尾、`loadDB().then` 末尾（恢复工作流时模式可能不是固定）、`setup()` 末尾。
- 隐藏只影响绘制，`widgets_values` 的顺序与长度不变，提交与存档正常。

### 输出侧

- 只有一个输出 `姿态图`，**永远显示**，不做任何端口隐藏。
- **不要从 `node.outputs` 里删有效槽**：后端按 `origin_slot` 下标取 `cached.outputs[index]`，删下标会让后续端口错位。
- 旧工作流的兼容清理是唯一例外：历史上本节点有 `image / pose_name / pose_info` 三个槽，
  存档里的 `outputs` 数组会被 litegraph 原样恢复。`trimOutputs()` 只做「多余的尾巴从末尾往前摘」，
  始终保留下标 0，且包在 `try/catch` 里——清理失败不能连带把工作流打开搞崩。

## 五、前端红线

- 包装 LiteGraph / ComfyUI 原型方法时：**保存原函数、幂等安装、失败回退**。
  原型标记用 `__gpPosePatched`，实例标记用 `__guliposesApply`——**两者不能同名**，
  否则实例读 `this._xInstalled` 会顺着原型链拿到 `true`，整段逻辑被静默跳过。
  **多库各自用独立标记**：服装画廊用 `__gpGarmentPatched` / `__guligarmentsApply`，不要跨库复用姿态库的标记，
  避免将来两个画廊守卫同一个原型时误判「已打过补丁」而整段跳过。
- **优先包装原型，不要挂到画布实例的自有属性上**（`app.canvas.drawNode = ...` 会遮蔽原型，让其它扩展的补丁静默失效）。
- 绘制期临时改控件值必须在 `finally` 里还原，且**还原用启动时记下的原值**，不要用「当前值」——嵌套绘制会把值弄脏。
- **面板高度由用户决定，代码不许改节点高度**。`gallery.computeSize` 反算：
  `[width ?? node.size[0], max(MIN_GALLERY_H, node.size[1] - chromeHeight())]`——
  画廊吃掉节点剩余高度，用户拉高节点画廊就变高、栅格多显示几行。
  `chromeHeight()` = 标题栏 + 内边距 + **当前可见**的参数行数 × 24，参数显隐切换后画廊自然接管多出来的空间。
  `node.computeSize()` 求和时会回到 `node.size[1]`，自洽、不递归。
  - **禁止在 `applyVisibility()` 里 `node.setSize(...)`**：曾经那里有一行「切模式后按 computeSize 收紧高度」，
    导致 900 高的节点一切「全库随机」就被吸回 672。用户拉过的尺寸要被记住，切模式、切视角、换筛选都不许动它。
  - `trimOutputs()` 同理**只补高不压低**：摘掉旧输出槽后只在 `node.size[1] < need` 时补，绝不往回缩。
  - 没有采用 GuliNodes 的 `gg-panel-fit.js` 闭环（那是为「量内容 → 定高」的多段面板写的），
    这里画廊是「吃满剩余高度」的单一弹性块，方向相反。**改动超出这个前提时要重新量**，
    判据是 `host.scrollHeight` 与容器 `clientHeight` 相等（`tools/verify/layout.mjs` 已经在测），
    以及拉伸后 `rootH` 必须真的变大（`tools/verify/mode-visibility.mjs` 顺带量高度不变）。
- 面板宽度只能跟着节点走：`computeSize` 第一个返回值是 `width ?? node.size[0]`，不要给独立最小宽度。
- **栅格按条数平均分布，别固定列数**：先按可用宽度算 `maxCols`，再用 `ceil(n / ceil(n / maxCols))` 反推列数。
  7 张、上限 6 列时排 4 + 3，而不是 6 + 1。数量不超过一屏时保持 CSS `auto-fill`（格子不被拉大）。
  列数要跟着宽度重算（`ResizeObserver` + `requestAnimationFrame` 合并）。
- **CSS 变量 + `[data-*]` 属性表达状态，不写内联颜色**。本插件自带 `--gp-*` 变量（回退到 `--comfy-*`），
  不依赖 GuliNodes 的 `gg-ui-design.js`——两个插件必须能单独安装。
  深色 / 浅色都要可读：次要文字用 `color:var(--gp-fg);opacity:.55`，不要用 `--gp-dim`（浅色主题下太淡）。
- 不要用全局轮询做高频重绘；`MutationObserver` / `ResizeObserver` 回调必须防抖或 rAF 合并，
  回调里禁止整文档 `querySelectorAll` 或读 `offsetHeight` 这类强制回流的操作。
- **按钮一律用各自独立的类名 + 提前取好的引用，禁止 `querySelector(".共用类名")`**。
  曾经「导入」和「随机」共用 `gp-rnd`，随机逻辑用 `root.querySelector(".gp-rnd")` 取，而「导入」在 DOM 里排在前面 →
  它的 `onclick` 被随机逻辑覆盖，**点「导入」实际在随机抽一张**，浏览器根本没收到 `input.click()`。
- **验证必须点真实按钮**。用 `page.setInputFiles()` 直接往 `<input type=file>` 塞文件会**绕过按钮**，
  上面那个 bug 因此整整漏测一轮。回归用 `page.waitForEvent("filechooser")` 配合 `page.click(".gp-imp")`。
- 面板内的浮层（导入对话框）用 `.gp-dlg` 绝对定位盖在 `.gp-root` 上，`.gp-root` 需要 `position:relative`；
  隐藏用 `[hidden]{display:none}` 配 `el.hidden = true`，不要只靠 `display:flex`。
- 拖拽与粘贴都要在面板这一层 `preventDefault + stopPropagation`，否则画布会把图当节点素材吞掉。
  `paste` 监听挂 `document` 时要加「选中本节点 / 指针在面板上 / 对话框开着」的门槛，并在 `node.onRemoved` 里摘掉。

## 六、依赖策略

维持**零额外 Python 依赖**：只用 ComfyUI 环境自带的 `torch`、`PIL`、`numpy`。
不要引入 `cv2`、`kornia`、`mediapipe` 之类重包。前端无构建步骤，直接 ES module。

## 七、出处与致谢

- **`anhao/ai-pose-gallery-zh` 是灵感 + 数据双来源，用户明确要求「不能缺失」**，任何改 README 都要保留。
- 上游链条：`anhao/ai-pose-gallery-zh`（中文镜像 + 中文对照表）→ 原作者 ギア（`@giaaibusi` / `ai-pose-gallery.pages.dev`）。
- 图片与原始数据著作权归 ギア，本插件只做本地索引与画布内浏览；`LICENSE` 的 MIT 只覆盖代码。
- 借鉴外部实现要写进致谢表：**来源名称 + URL + 实际参考的功能**，三类引用别混——
  桥接（运行时调外部）、适配（基于已有实现改造）、思路参考（形态受启发、源码重写）。

## 八、文档

- `README.md` 与 `README_EN.md` **逐节对齐**，改一份必须同步另一份。
- 用户可感知的改动写进 `README.md` 的「更新记录」；只写结果（行为、参数、错误信息、兼容性），不写实现过程。
- 数字口径固定：**288 组姿态 / 1439 张图 / 4 系列 / 26 分类 / 5 视角**（姿态库）；
  **1405 套穿搭 / 1405 张图 / 6 类型（半身裙 440 / 连衣裙 391 / 裤装 293 / 内衣·家居 200 / 上装 58 / 泳装 23）/ 20 分类 / 1 视角（正面）**（服装库）；深度库 **288 组 / 1439 张**，五视角中 P018 缺仰视，图片只在本机用户数据目录；历代服装 **57 套 / 227 张 / 10 系列 / 2 分类**（本地 CC0 原图）；ギア动漫 **1320 套 / 7 类型系列 / 8 原始分类**（索引本地、图片在线）；CharaDB 服装 **440 套 / 15 分类 / 7 类型系列**；发型/五官 **122 张 / 6 分类**；动作 **246 组 / 281 张 / 8 分类 / 35 组正侧视角**（索引本地，用户下载后本地优先，未导入时在线）。
  上游仓库简介写的「1439 组 / 2878 张」是把文件数当组数了，不要照抄。

## 九、验证

- Python：`python -m py_compile nodes.py pose_db.py api_routes.py __init__.py`
- JS：`node --check web/gg-pose-gallery.js && node --check web/gg-garment-gallery.js && node --check web/gg-depth-gallery.js && node --check web/gg-shisei-gallery.js && node --check web/gg-anime-costume-gallery.js && node --check web/gg-charadb-gallery.js && node --check web/gg-charadb-hair-gallery.js && node --check web/gg-charadb-pose-gallery.js`
- 独立导入（不启动 ComfyUI）：`importlib` 载入包 → 打印 `NODE_CLASS_MAPPINGS`、`INPUT_TYPES()` 键名、
  `IS_CHANGED` 两种返回值。确认没把 `__init__` 写成必须依赖 `PromptServer` 才能导入。
- 起**隔离实例**再跑（不要动用户正在用的 8188）：

  ```bash
  python -s ComfyUI/main.py --port 8189 --cpu --disable-all-custom-nodes \
    --whitelist-custom-nodes ComfyUI-GuliPoses --disable-auto-launch
  ```

  ```bash
  COMFY_PORT=8189 node tools/verify/frontend-modes.mjs    # 筛选交集 / 仅分类 / 全库随机锁下拉 / 序列化恢复
  COMFY_PORT=8189 node tools/verify/queue-roundtrip.mjs   # 随机两次都重抽、固定第二次命中缓存、picked 回传
  COMFY_PORT=8189 node tools/verify/layout.mjs            # 无溢出、栅格高度、推荐行可见
  COMFY_PORT=8189 node tools/verify/mode-visibility.mjs   # 各模式可见控件与节点高度
  COMFY_PORT=8189 node tools/verify/custom-import.mjs     # 导入闭环（点导入弹框 / 名称分类视角 / 同名合并 / 剪贴板 / 右键删除 / 清场复原）
  COMFY_PORT=8189 node tools/verify/garment-types.mjs     # 服装库 6 类型 tab / 20 分类 / 三代旧名迁移（含编号兜底）
  ```

- 改到工具行或面板布局时要重量：`layout.mjs` 之外再量 `.gp-tools` 的 `getBoundingClientRect().height`
  与 `scrollWidth - clientWidth`，判断有没有换行或溢出（440 宽下工具行应保持 23px 一行）。
- **凡是「显示效果」的验证，一律以截图为准**。读 JS 对象的 `label` / `name` 只能证明数据对，
  证明不了画布上画的是什么——本项目中文化曾因此误判通过一轮。
- **服务端对 ≠ 画布对**：`/object_info` 返回 `output:["IMAGE"]` 时画布仍可能挂着 3 个输出槽（存档带出来的）。
  两边都要查。
- 清场：验证完停 8189、删临时目录；不要 kill 用户的 8188。

## 十、工作方式

- 先读相关文件，再改代码。
- 保持改动聚焦，不做无关格式化。
- 不要删除用户已有改动。
- 改完按「九、验证」跑一遍再交付；跑不过就如实说，不要报「已完成」。
