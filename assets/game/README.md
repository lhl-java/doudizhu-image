# 完整美术接入

[上线美术交付包](LAUNCH_ART_HANDOFF.md)汇总可搬迁的 ZIP、三比例图层、动画、美术 ID、九宫格与随包简中字体。可先查看[归档校验](../../docs/ART_HANDOFF_PACKAGE_VALIDATION.json)。

本版[素材总清单](manifest.json)核对 288 张 PNG，其中 273 张用于界面、角色、场景与牌桌，15 张为动画预览图板。本次补入早先待审核的 19 张独立 UI 图，包含六张透明留边修正版，并整理扩展玩法摆位与两段可按时间线播放的动效。

2026-11-30 春节招财候选新增 8 张 PNG。两张庭院背景和透明牌桌独立装载，五项牌背、图标和徽章收录于第四张图集。前三张图集和 212 个切片坐标沿用。[春节招财资源 ID 与来源](../ui/runtime-kit/cny-fortune-20261130.json) · [春节招财审核预览](../../preview/review-cny-fortune-20261130/index.html)

同日先前一批有 6 组共 18 项 UI 美术，收录于第三张图集。[18 项资源 ID 与来源](../ui/runtime-kit/ui-additions-20261130.json) · [深浅底审核预览](../../preview/review-20261130/index.html)

[19 张新增资源、选择版本与来源](../ui/runtime-kit/release-art-assets-20261206.json) · [统一审核入口](../../preview/release-art-20261206/index.html) · [离线验收](../../docs/ART_RELEASE_VALIDATION_20261206.json)

## 文件与坐标

- `runtime-index.json`：稳定逻辑ID到文件的映射、角色/装扮、54牌、背景与牌桌、皮肤、图标、15角色clip及12FX。
- `atlas.json`：236 个切片、6 张 RGBA 图集；左上为原点，像素矩形`[x,y,w,h]`，原图1:1，无旋转、无裁边，4像素透明间隔。`godot/sprite-*.tres` 使用 `res://assets/...`，保持目录结构即可导入Godot4。
- `../ui/runtime-kit/control-metrics.json`：130 条尺寸、内距、最小尺寸与 hitbox。`uniform_contain` 的流苏/雕饰框整体等比显示；仅标为九宫格的控件使用 `nineSliceInsets`。画板不能按任意宽高直接拉伸。
- `../ui/runtime-kit/font-contract.json`：原生预览的文字层样式与系统字体参考。独立交付 ZIP 另附两套已验证字形的简中字体和 OFL 授权，按目标平台实测文字排版。
- `../ui/runtime-kit/extended-mode-bindings.json`：11 档入口，四席、二人让牌、换三张、癞子牌角标、赛事、残局塔与权益。保留独立的牌面、身份徽记、控件和本地化文字。
- `../animations/table-extended/manifest.json`：可动态指定起终点的飞行元宝（720 ms）及相对座位摆放的剩牌警钟（640 ms）。两者在生产装载路线中使用 PNG 与时间线，WebP 用于离线审核。
- `../../runtime/screens.json` 与 `copy.zh-CN.json`：60项页面和223状态的语义绑定，铜钱/玉牌文案。设计图中的旧示意数据不作为真实账户与定价数据。

背景以cover显示，透明牌桌以contain显示。控件与字体合同使用2560×1080参考坐标，`runtime/screens.json`的60页使用1920×810 UI坐标，两者均为64:27；从UI坐标转到参考坐标统一乘4/3，反向乘3/4，再施加一次目标视口缩放。不要把两套坐标的像素值直接混用，也不要重复缩放。

60页的`safeRect=[48,32,1824,746]`是1920×810坐标中的`[x,y,width,height]`设计留边。`assets/scenes/scenes.json`的`safeAreaNormalized`是源图构图保护区域，用于背景裁切或牌桌摆放。两者都不是手机刘海、圆角或导航条的设备安全区；目标客户端仍需读取系统安全边距并实测两种横屏比例。16:9背景按源图中心cover裁切，牌桌保持contain，不能裁断轮廓。

源码实际尺寸见manifest；角色最终画布1024×1024、脚底锚点`[512,920]`，表情256×256、底部锚点`[128,244]`。atlas的通用`pivot=[0.5,0.5]`是切片几何中心，不能替代角色/头像锚点。所有图像使用straight RGBA；混色、纹理过滤、mipmap及GPU压缩由目标引擎导入设置管理，当前不宣称已完成引擎/手机验证。

原生预览字体合同列出 Windows、iOS 及 Noto CJK 候选字体栈。独立交付包通过实际字体文件核对当前文案字形和字宽，目录 `assets/fonts/ui-release` 保留开放授权与来源。动态昵称、其他语言和目标端的换行及字形落地留待平台实测。

## 装载选择与纹理成本

[`loading-plan.json`](loading-plan.json)从当前PNG的真实IHDR尺寸、磁盘字节与SHA256生成逐文件清单，覆盖 236 个图集源、37 个独立生产素材和 15 张动画预览图板。基础尺寸和字节计算沿用 `tools/build_loading_plan.py`。

| 装载项 | RGBA8基础层理论大小 |
|---|---|
| 288 张清单源 PNG 全部解码（含预览） | 290,705,484 字节，约 277.24 MiB |
| 273 张生产源 PNG 全部解码 | 259,985,484 字节，约 247.94 MiB |
| 6 张图集（保留原四张，新增 1024×1024 和 512×256） | 90,701,824 字节，约 86.50 MiB |
| 12组烘焙FX共192张384×384帧 | 113,246,208字节，108 MiB；每组9 MiB |
| 24张全身基础/胜负/换装源图 | 100,663,296字节，96 MiB |

以上是`width×height×4`的全文件常驻对比，不是建议同时加载的资源集，也不是RAM、VRAM、性能或设备预算的实测通过。PNG压缩大小不代表解码大小；数字不含mipmap、GPU压缩/副本、解码缓存、Canvas、渲染目标、行对齐和分配开销。完整mipmap链通常还会增加约1/3基础层纹素量，实际以引擎导入和设备测量为准。

- 走独立源路线时，按当前界面读取所需PNG与关键帧，不再为相同资源加载atlas副本。走atlas路线时，236 个源切片共享 6 张图集纹理，其余 37 个生产素材独立装载；一个AtlasTexture区域不应各复制整张父纹理。15张160×200格预览图板不放进高清运行时常驻集。
- 打包图集减少纹理切换，不保证降低纹理内存；透明间隔与补齐画布仍占基础层空间。切片不能从已分配的父atlas中单独卸载。`loadingRoutes`列出两条完整替代路线，供客户端实现按界面/角色/场景拆分装载。
- FX可选静态512源图加timeline，或384烘焙帧；同一效果的两条表现路线不重复常驻。12组烘焙帧比12张静态源多96 MiB基础层成本；若用共享atlas加烘焙帧，静态FX仍在atlas中，烘焙帧会另加108 MiB。只载入活跃效果需要的帧；单次效果结束释放实例，循环效果切页时清理。
- 角色使用当前角色、当前服装的原图与时序；换装胜负图按需读取。查看全部角色/服装后仍无限保留全部解码图会累积占用，客户端应制定缓存上限与卸载策略。目标设备的最大纹理尺寸、预算、导入格式和峰值占用尚未确定，不据此盲目重切现有图集。

## 角色与特效

角色原图与`character.json`在 `../characters/<id>/`。三人为`daotong`、`taohua`、`hulu`；地主和农民是对局身份，可绑定任意角色。每人master/win/lose三姿势、八表情。道童含基础加五套服装。

`../animations/characters/manifest.json`绑定每人idle/think/play/win/lose。高清渲染读取1024原图与clip关键帧，预览图板每格160×200，不应放大。`player.mjs`的`createActorPlayer(canvas,{actor,skin,onEvent})`返回`play`、`seek`、`setSkin`、`destroy`；出牌在240ms触发`card_flight_visual`。待机/思考循环，胜负姿势定时切换。换装时从该皮肤`poses`加载独立胜负原图，复用关键帧时序；未做连续关节或AI视频重绘。

`../fx/manifest.json`提供12个事件特效、blend、时长、loop、源图、timeline与frames路径。可直接按`frames.json`逐帧播放384×384PNG；one-shot最后1ms为透明结束哨兵，循环不追加该哨兵。或按timeline渲染源图：位移单位是384像素画布比例，常规baseSpriteSize=300，发牌光带为220，随逻辑画布等比缩小；不超过384原生帧展示尺寸。引擎需在one-shot完成后释放实例。它们是静态AI插画的2D变换动画，不是逐帧AI重绘或视频。

## 预览与验证

从项目根运行 `powershell -ExecutionPolicy Bypass -File tools/start_preview.ps1`，打开分层预览；角色独立播放器另见 `../animations/characters/index.html`。原设计索引在 `../../preview/index.html`。预览用于美术层、文字与本地反馈，无生产账号/支付/服务器。

2026-11-28 整套美术的离线报告覆盖当时的文件、透明边界、时序和预览交互，保留原批次范围。[整套美术离线报告](../../docs/FULL_GAME_ART_VALIDATION.json)

2026-11-30 春节招财素材已核对尺寸、透明边界、哈希、图集像素及索引一致性。[春节招财文件与像素检查](../../docs/CNY_FORTUNE_EXPORT_VALIDATION_20261130.json)

同日先前 18 项素材的检查见[既有新增资源离线报告](../../docs/UI_ADDITIONS_VALIDATION_20261130.json)。

[既有素材离线组合](../../preview/integration/lobby.png)保留逐图来源链。

用户明确禁止后续浏览器/GUI自动化；既有桌面Chrome记录只证明各自记录的历史输入版本，不能用于批准当前候选。当前美术文件、装载成本计算与生产客户端最终验收分别记录；引擎导入、实机性能、真实字体排版及用户美术批准仍未通过。
