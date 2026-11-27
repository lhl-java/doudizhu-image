# 完整美术接入

`manifest.json`是243项当前采用PNG及来源记录的唯一总索引。15项是低分辨率动画预览图板，其余228项是独立游戏美术；包含五套服装10张独立胜负姿势。图板不得放大当高清角色。背景、角色、牌桌、横幅等保留独立纹理。

## 文件与坐标

- `runtime-index.json`：稳定逻辑ID到文件的映射、角色/装扮、54牌、背景与牌桌、皮肤、图标、15角色clip及12FX。
- `atlas.json`：194个切片、2张RGBA图集；左上为原点，像素矩形`[x,y,w,h]`，原图1:1，无旋转、无裁边，4像素透明间隔。`godot/sprite-*.tres` 使用 `res://assets/...`，保持目录结构即可导入Godot4。
- `../ui/runtime-kit/control-metrics.json`：88条尺寸、内距、最小尺寸与hitbox。`uniform_contain` 的流苏/雕饰框整体等比显示；仅标为九宫格的控件使用 `nineSliceInsets`。画板不能按任意宽高直接拉伸。
- `../ui/runtime-kit/font-contract.json`：文字层样式、颜色与系统字体fallback。不分发字体二进制；客户端按目标平台选择可用字体并实测字形与溢出。
- `../../runtime/screens.json` 与 `copy.zh-CN.json`：60项页面和223状态的语义绑定，铜钱/玉牌文案。设计图中的旧示意数据不作为真实账户与定价数据。

背景以cover显示，透明牌桌以contain显示。控件与字体合同使用2560×1080参考坐标，`runtime/screens.json`的60页使用1920×810 UI坐标，两者均为64:27；从UI坐标转到参考坐标统一乘4/3，反向乘3/4，再施加一次目标视口缩放。不要把两套坐标的像素值直接混用，也不要重复缩放。

60页的`safeRect=[48,32,1824,746]`是1920×810坐标中的`[x,y,width,height]`设计留边。`assets/scenes/scenes.json`的`safeAreaNormalized`是源图构图保护区域，用于背景裁切或牌桌摆放。两者都不是手机刘海、圆角或导航条的设备安全区；目标客户端仍需读取系统安全边距并实测两种横屏比例。16:9背景按源图中心cover裁切，牌桌保持contain，不能裁断轮廓。

源码实际尺寸见manifest；角色最终画布1024×1024、脚底锚点`[512,920]`，表情256×256、底部锚点`[128,244]`。atlas的通用`pivot=[0.5,0.5]`是切片几何中心，不能替代角色/头像锚点。所有图像使用straight RGBA；混色、纹理过滤、mipmap及GPU压缩由目标引擎导入设置管理，当前不宣称已完成引擎/手机验证。

字体合同列出Windows、iOS及Noto CJK候选字体栈，但不分发字体文件；字体名存在于配置不等于目标手机已具备字形。运行时与客户端需落实字体选择、缺字/字体不可用诊断，并按实际字体测量中文、数字、金额与状态文案的边界；字体可用性、换行与溢出仍待目标端审核。不要静默下载字体或把当前Windows探测当Android/iOS通过。

## 装载选择与纹理成本

[`loading-plan.json`](loading-plan.json)从当前PNG的真实IHDR尺寸、磁盘字节与SHA256生成逐文件清单，区分194个atlas覆盖源、34个独立生产素材和15张仅供审核的动画预览图板。可在项目根执行`python tools/build_loading_plan.py`重算；脚本只写本文件对应的JSON，不改原画、图集或既有验收报告。

| 装载项 | RGBA8基础层理论大小 |
|---|---|
| 243张manifest源PNG全部解码（含预览） | 260,329,156字节，约248.27 MiB |
| 228张生产源PNG全部解码（不含15预览图板） | 229,609,156字节，约218.97 MiB |
| 两张atlas：4096×4096及4096×512 | 75,497,472字节，72 MiB |
| 12组烘焙FX共192张384×384帧 | 113,246,208字节，108 MiB；每组9 MiB |
| 24张全身基础/胜负/换装源图 | 100,663,296字节，96 MiB |

以上是`width×height×4`的全文件常驻对比，不是建议同时加载的资源集，也不是RAM、VRAM、性能或设备预算的实测通过。PNG压缩大小不代表解码大小；数字不含mipmap、GPU压缩/副本、解码缓存、Canvas、渲染目标、行对齐和分配开销。完整mipmap链通常还会增加约1/3基础层纹素量，实际以引擎导入和设备测量为准。

- 走独立源路线时，按当前界面读取所需PNG与关键帧，不再为相同资源加载atlas副本。走atlas路线时，194个源切片改为共享两张父纹理，其余34个生产素材继续独立装载；一个AtlasTexture区域不应各复制整张父纹理。15张160×200格预览图板不放进高清运行时常驻集。
- 打包图集减少纹理切换，不保证降低纹理内存；透明间隔与补齐画布仍占基础层空间。切片不能从已分配的父atlas中单独卸载。`loadingRoutes`列出两条完整替代路线，供客户端实现按界面/角色/场景拆分装载。
- FX可选静态512源图加timeline，或384烘焙帧；同一效果的两条表现路线不重复常驻。12组烘焙帧比12张静态源多96 MiB基础层成本；若用共享atlas加烘焙帧，静态FX仍在atlas中，烘焙帧会另加108 MiB。只载入活跃效果需要的帧；单次效果结束释放实例，循环效果切页时清理。
- 角色使用当前角色、当前服装的原图与时序；换装胜负图按需读取。查看全部角色/服装后仍无限保留全部解码图会累积占用，客户端应制定缓存上限与卸载策略。目标设备的最大纹理尺寸、预算、导入格式和峰值占用尚未确定，不据此盲目重切现有图集。

## 角色与特效

角色原图与`character.json`在 `../characters/<id>/`。三人为`daotong`、`taohua`、`hulu`；地主和农民是对局身份，可绑定任意角色。每人master/win/lose三姿势、八表情。道童含基础加五套服装。

`../animations/characters/manifest.json`绑定每人idle/think/play/win/lose。高清渲染读取1024原图与clip关键帧，预览图板每格160×200，不应放大。`player.mjs`的`createActorPlayer(canvas,{actor,skin,onEvent})`返回`play`、`seek`、`setSkin`、`destroy`；出牌在240ms触发`card_flight_visual`。待机/思考循环，胜负姿势定时切换。换装时从该皮肤`poses`加载独立胜负原图，复用关键帧时序；未做连续关节或AI视频重绘。

`../fx/manifest.json`提供12个事件特效、blend、时长、loop、源图、timeline与frames路径。可直接按`frames.json`逐帧播放384×384PNG；one-shot最后1ms为透明结束哨兵，循环不追加该哨兵。或按timeline渲染源图：位移单位是384像素画布比例，常规baseSpriteSize=300，发牌光带为220，随逻辑画布等比缩小；不超过384原生帧展示尺寸。引擎需在one-shot完成后释放实例。它们是静态AI插画的2D变换动画，不是逐帧AI重绘或视频。

## 预览与验证

从项目根运行 `powershell -ExecutionPolicy Bypass -File tools/start_preview.ps1`，打开分层预览；角色独立播放器另见 `../animations/characters/index.html`。原设计索引在 `../../preview/index.html`。预览用于美术层、文字与本地反馈，无生产账号/支付/服务器。

使用安装有Pillow的Python运行 `python tools/validate_full_art.py`；Node运行 `node tools/verify_art_runtime.mjs`。前者检查真实文件/像素/透明边界与时序，后者使用模拟DOM与Canvas核对引用和交互事件。报告在项目`docs`。`preview/integration`为已有素材离线组合检查，附逐图来源链。

用户明确禁止后续浏览器/GUI自动化；既有桌面Chrome记录只证明各自记录的历史输入版本，不能用于批准当前候选。当前美术文件、装载成本计算与生产客户端最终验收分别记录；引擎导入、实机性能、真实字体排版及用户美术批准仍未通过。
