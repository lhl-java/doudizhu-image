# 道友请出牌 · 斗地主美术项目

游戏名定为 **《道友请出牌》**，玩法副标 **“斗地主”**，宣传语 **“三位道友，一桌好牌。”**。品牌唯一配置见 [config/brand.json](config/brand.json)。

## 上线美术成图与资源包

请直接审核 60 个正式界面和 223 个对应状态，均可切换 16:9、16:10 与超宽画面。每张成图和状态层附真实来源、图层坐标和独立文字位置。[全界面上线美术](preview/full-launch-art/index.html) · [全量核对报告](docs/FULL_LAUNCH_ART_VALIDATION.json) · [扩展玩法成图](preview/launch-visuals-20261206/index.html)

全套资源包含 291 张索引 PNG、236 个原尺寸图集切片、60 套界面与 223 项状态，附角色换装和牌桌动效。软炸、硬炸与纯癞子炸各有独立透明原画、倍率文字和时序。[癞子炸弹动效](preview/wildcard-bomb-feedback/index.html) · [全套资源与动作](preview/release-art-20261206/index.html) · [装载说明](assets/game/README.md)

独立美术 ZIP 把纹理、图层坐标、各档牌局、动画和随包简中字体汇为同一份接入资料。支持按界面取图，也可重新导出逐 PNG 路线。[独立交付包说明](assets/game/LAUNCH_ART_HANDOFF.md) · [归档校验](docs/ART_HANDOFF_PACKAGE_VALIDATION.json) · [观战与特殊玩法成图](preview/release-mode-art/index.html)

离线审核 ZIP 使用 `python tools/export_art_review.py` 生成。解压后打开包内 `index.html` 查看正式画面、玩法反馈、角色动图及 14 张 UI 的原图、提示词和参考来源。[离线审核包校验](docs/ART_OFFLINE_REVIEW_VALIDATION.json)

## 2026-12-06 · 扩展玩法美术

新增癞子金角标底、青龙和朱雀队徽、报单报双警钟，逐图保存原图、提示词、实际参考与透明导出。请检查四席、33 张双行手牌、队友牌可见提示、角标和警钟，再看九个扩展场次入口、赛事和 20 关残局塔。[扩展牌桌](preview/review-extended-table-20261206/index.html) · [扩展入口](preview/review-extended-lobby-20261206/index.html) · [扩展玩法美术核对](docs/EXTENDED_MODE_ART_SCOPE_20261206.json)

## 2026-12-06 · 经典玩法入口与原画归档

新增通用「不洗牌」图标，并用现有经典和两种癞子图标组合成离线摆位页。请比较通用入口与天劫场，查看选中、锁定、规则提示及小尺寸表现。[经典玩法审核](preview/review-ui-gaps-20261206/index.html) · [整套美术核对](docs/FULL_GAME_ART_CHECK_20261206.json)

14 张既有候选的原画和逐字提示词已找回，历史导出能复现相同哈希。六张贴边图提供保留原像素的透明留边修正版。[原画与修正版审核](preview/review-ui-six-20261204/index.html) · [逐图来源](docs/UI_SIX_PROVENANCE_20261206.json)

## 请审核这一批 · 玩法与扩展 UI（2026-12-05）

接续 12 月 1 至 4 日的 14 张透明图标，按用途汇成玩法入口、游历与权益、赛事、牌桌操作、快捷表情和残局挑战六组。请在深浅底上比较癞子与天地癞子、双人和多人入口，以及小尺寸的反加倍与元宝表情轮廓。[本批审核预览](preview/review-ui-six-20261204/index.html)

两张候选图集已按独立 PNG 逐像素复核。逐图清单列出沿用回执、参考路径、可验证的本地文件与缺失的原始来源。[逐图与图集清单](assets/ui/runtime-kit/ui-six-additions-20261204.json) · [离线检查](docs/UI_SIX_ADDITIONS_VALIDATION_20261204.json) · [美术审核总入口](preview/review-current.html)

## 请审核这一批 · 春节招财（2026-11-30）

新增两张春节庭院背景、新春牌桌、扑克牌背、聚宝盆彩金图标与底板，以及两张结算和庆贺徽章。请检查道家 Q 版风格、牌桌留白、牌背与聚宝盆的小尺寸辨识，以及彩金条与徽章叠字的位置。[春节招财审核预览](preview/review-cny-fortune-20261130/index.html)

8 张独立 PNG 的尺寸、资源 ID、实际参考图与导出记录见[春节招财资源清单](assets/ui/runtime-kit/cny-fortune-20261130.json)。两张庭院背景与透明牌桌保持为独立纹理，五项牌背、图标与徽章按原尺寸入图集。彩金条、大胜与彩金到手徽章均以独立文字层叠字。[图集坐标](assets/game/atlas.json) · [资源索引](assets/game/runtime-index.json) · [装载清单](assets/game/loading-plan.json) · [文件与像素检查](docs/CNY_FORTUNE_EXPORT_VALIDATION_20261130.json)

## 同日先前的 18 项 UI 候选（2026-11-30）

新增天劫不洗牌场、明牌、实时观战、道境段位、智能理牌、断线重连与道观补豆，共 6 组 18 项透明 UI 资源。[本批浅底／深底预览](preview/review-20261130/index.html)可直接打开，每项附原尺寸 PNG、生成源图和裁片记录。请查看场次入口与角标的辨识度、明牌字样，以及 8 枚段位徽章和 2 态理牌图标缩小后的区别。

[新增资源清单](assets/ui/runtime-kit/ui-additions-20261130.json)列有资源 ID 和用途。[图集坐标](assets/game/atlas.json)、[资源索引](assets/game/runtime-index.json)和[素材总清单](assets/game/manifest.json)已同步。牌桌顶部的「天劫不洗牌」「观战中」与头像旁的「明牌」作为独立文字层示意，居中徽章的「明牌」包含在原画里。当前交接见[候选状态](docs/CURRENT_ART_STATUS.json)，汇总入口见[美术审核](preview/review-current.html)。

## 上一批整套美术审核（2026-11-28）

用户已明确“**不用管客户端**”：本轮以整套美术资源、来源记录和预览为交付范围，资源文件范围已齐，不再将客户端接入或实机验收作为前提。当前画面及动作仍待你审核。状态选择器已补“基础画面”，关闭后可直接重开第0态；资料/投票按钮反馈与当前行对应，活动图片描述随节日切换。

**本轮续修：**大厅八个入口改为明确页面跳转，60屏/223态及八个实际按钮的模拟检查通过。[逐图道家Q版参考对照](preview/reference-coverage-20261128/index.html)覆盖243张采用PNG和60张当前设计稿，可查原记录、实际参考及当前绝对路径。它核对历史记录和来源哈希，画风与游戏内效果仍待你审核；9张已清理的旧编辑目标保留原记录与哈希，不补造图片或历史操作。

**2026-11-28阶段交付：**[当前播放器离线动画与透明帧](preview/native-playback-20261128/index.html)可直接打开，包含40组独立动作、120张原样PNG关键帧，覆盖三角色和六服装的45个查看组合。它执行现用播放器并在原生Canvas上逐帧光栅化，保留绝对路径/哈希/来源记录；WebP为88质量有损预览、PNG原样复制。1568帧的透明边缘与循环端点检查通过，编码时长一致；这不是浏览器显示、实际实速或目标客户端验收。新一轮[整套审核入口](preview/review-20261128/index.html)与[历史证据适用对照](docs/EVIDENCE_APPLICABILITY_20261128.json)已更新，真人目验仍待确认。

**2026-11-27接续成果：**当前入口改为[整套美术审核](preview/review-20261128/index.html)，包含当前全部采用素材、60界面/223状态双比例直达、三角色/六服装动作和12FX。修复高清Canvas、停帧换装、异步切页回写与缓存问题，补齐详情/资料面板、准备/保座/回放/赛事按钮、总分表、记牌器及单机三人牌桌等状态对应，并提供[纹理装载清单](assets/game/loading-plan.json)及[字体需求](assets/game/font-requirements.json)。当前验收边界见[最新交接](docs/CURRENT_ART_STATUS.json)。以下2026-11-11批次保留历史来源意义，不代表最新显示已通过。

本地审核可运行 `powershell -ExecutionPolicy Bypass -File tools/start_preview.ps1 -View review`，再由用户打开 <http://127.0.0.1:8771/preview/review-current.html>。没有自动操作浏览器或桌面。

当前候选版已修复面板/角色卡裁切、键盘适配、特效切页残留、部分状态显示绑定及大厅八个功能入口的页面跳转。[当前审核总入口](preview/review-20261128/index.html)列出60界面、223状态，提供两种比例的逐态直达链接；[2026-11-11历史审核](preview/review-20261111/index.html)和[历史动作录像](preview/review-20261111/motion/index.html)保留原版本的截图、58段实速录像及固定来源说明。

用户要求“不要用 computer use”“告诉我审核就行”，因此不再自动操作浏览器或桌面。当前新修改、界面显示和实速效果均**待用户审核**，历史录像和代理观察不能作为最终版本用户PASS。离线合同仍另行核验；整款美术终验尚未完成。最新交接见[当前候选版状态](docs/CURRENT_ART_STATUS.json)；[2026-11-11交接](docs/BROWSER_REVIEW_HANDOFF_20261111.json)仅适用于其固定批次。

当前唯一目录为 `E:/work/doudizhu-image`。本地服务已开启时，可打开 <http://127.0.0.1:8771/preview/review-current.html>；否则先运行下述本地HTTP预览命令，再由用户查看页面。

参照源已由用户于2026-11-12确认为**手机端《欢乐斗地主》**，见[最新参照源记录](docs/REFERENCE_CLIENT.json)。具体版本未锁定，历史网页版本不代替真实客户端；按用户“不用管客户端”的说明，此信息不再作为本次美术交付前提。2026-11-11审核批次与交接保留当时的固定记录，最新名称澄清以此记录为准。

- [透明Logo PNG](assets/brand/daoyou-qing-chupai/logo-v1.png)（1902×1015，原图1:1加透明留白）
- [原生生成图](assets/brand/daoyou-qing-chupai/logo-native-v1.png)（1774×887）、[1024宽导出](assets/brand/daoyou-qing-chupai/logo-1024.png)
- [Logo深浅底预览](assets/brand/daoyou-qing-chupai/preview.html)、[提示词](prompts/brand/daoyou-logo-v1.txt)、[生成记录](assets/brand/daoyou-qing-chupai/logo-native-v1.generation.json)

按腾讯《欢乐斗地主》的斗地主相关功能梳理，延续相邻 image 项目已确认的道家 Q 版高清手绘风格。按用户最新要求先交付UI、角色和地图场景：现有设计与独立资源已覆盖三位原创角色、五套换装、场景、牌桌、扑克牌、图标、品牌及活动。五套服装新增10张独立胜负姿势并接入预览，223状态已有26类显式原生展示布局。资源包离线合同与[全包校验](docs/FULL_GAME_ART_VALIDATION.json)仅证明对应文件范围；当前画面和动作仍待用户审核，客户端接入已按用户要求排除本轮范围。最新品牌见[品牌交付报告](docs/BRAND_DELIVERY.json)。

## 完整美术入口

- [原生分层预览](runtime/art-preview.html)：60 项界面绑定、223 个状态文案、角色动作、换装和 12 种特效。对局可切换日间或月夜、玉绿或桃花牌桌，以及超宽屏或 16:9。
- [角色动画播放器](assets/animations/characters/index.html)：三位角色各 5 组动作，含逐帧与时间轴。
- [五套服装胜负姿势检查](assets/characters/review/costume-poses-light-dark.png)、[10姿势验收](docs/COSTUME_POSES_VALIDATION.json)、[223状态布局](runtime/state-art.json)。
- [独立素材与接入清单](assets/game/manifest.json)、[引擎接入说明](assets/game/README.md)、[纹理图集](assets/game/atlas.json)。
- [大厅旧版存档](preview/integration/lobby.png)、[对局旧版存档](preview/integration/table-day.png)、[换装旧版存档](preview/integration/wardrobe.png)。
- [日夜场景与横屏对照](preview/integration/table-variants.png)展示两套牌桌、两种横屏比例和 20 张手牌的选中效果，附[离线合成来源](preview/integration/table-variants.derivation.json)。

运行 `powershell -ExecutionPolicy Bypass -File tools/start_preview.ps1`，打开 <http://127.0.0.1:8771/runtime/art-preview.html>。模块与 JSON 预览须经过本地 HTTP 服务；直接双击 HTML 会受浏览器文件访问限制。

| 美术类别 | 已交付文件 |
|---|---|
| UI设计与状态 | 57 页独立界面、3 套公共图板；223 个必要状态 |
| 三位角色 | 9 张全身透明姿势、24 张表情头像；角色固定锚点 |
| 道童装扮 | 基础青云衣及5套新增独立服装；新增服装各win/lose，共10张独立姿势 |
| 公共UI | 48 个通用透明图标、18 项新增 UI 透明资源、16 种无字皮肤、24 个既有控件，另有 106 条尺寸、九宫格与 hitbox 规则 |
| 场景 | 3 张无字无人背景、2 张透明牌桌 |
| 扑克牌 | 54 张准确花色点数牌；牌背、地主/农民、选中框等16个源素材 |
| 角色动作 | 15 个可播放 clip、240 个预览帧、3 个动画 WebP；高清原图实时播放器 |
| 对局FX | 12 种透明特效、12 条时间轴、192 个导出帧 |
| 标识与活动 | 透明“道友请出牌”标题与“斗地主”副标、应用图标、3张节庆横幅、9个32–1024像素图标导出 |
| 资源接入 | 261 项总索引（含 15 张动画预览图板）、212 个 1:1 图集切片、3 张图集、Godot AtlasTexture 文件 |

动画采用真实独立姿势和表情配合位移、旋转、缩放、透明度关键帧；属于2D界面角色动画。五套新增装扮已有各自独立胜负图，复用时序并保持当前服装，不切回基础青云衣。它们没有连续全身骨骼或AI视频的验收声明。

文件/哈希、透明边界、图集逐像素还原、动画时序与引用校验已通过；[运行时检查](docs/RUNTIME_INTEGRATION_VALIDATION.json)覆盖60项/223状态的模拟执行。停止自动操作前已取得历史浏览器截图和实播记录，其固定版本范围在最新交接中说明；当前修改后的最终显示与用户美术批准仍待审核，客户端接入不在本轮范围。223 状态提供设计/文案绑定和本地反馈，不等于全部生产状态逻辑已经实现。音效配音、音乐、玩法程序、服务器与支付不在视觉美术文件范围。

对局预览分别呈现叫地主、抢地主、加倍、主动出牌、跟牌、托管、重连、回放和残局。切换玩家角色时另外两位角色自动补足座位。叫抢地主阶段展示三张扣住的底牌，主动出牌和跟牌支持选牌抬起、玉绿选中框和出牌后的手牌重排。牌面与牌局数字是美术示例。

原始特效图板曾有跨格与微小透明噪点告警，原报告保留；最终采用归属切片并另验全部成品边缘。发牌帧截边和月亮边缘异物已修复。被替换的月夜图片按用户保留规则清理，来源文字与哈希仍在。

## 查看整套结果

- [全量图形预览](preview/index.html)：筛选、搜索、逐页原图、生成证据、状态规范。
- [公共状态演示](preview/states.html)：已有透明皮肤加原生文字，提供本地按钮反馈。
- UI设计索引地址：<http://127.0.0.1:8771/preview/index.html>。也可运行 `tools/start_preview.ps1 -View design`。

## 交付范围

- 57 页独立界面，覆盖登录大厅、经典与好友房、对局与结算、排位赛事、残局、角色装扮、商城背包、日常社交与设置帮助。
- 3 套公共图板：通用弹窗、24 个透明控件、牌面/身份/静态特效。
- 94 个通用 PNG 素材：24 控件、16 牌面与身份特效源、54 张准确点数花色的牌。
- 223 个必要状态：122 个主图可见，101 个以同源控件和具体原生文案/行为覆盖；0 个仅留说明。
- 三位角色的原有概念设定与全套 UI 内的角色表现保持同源。

## 文件目录

| 内容 | 入口 |
|---|---|
| 全量当前选用清单 | [UI_SCOPE.json](docs/UI_SCOPE.json) |
| 最终核验（无错误） | [FINAL_VALIDATION.json](docs/FINAL_VALIDATION.json) |
| 全量成图与状态索引 | [UI_DELIVERY_REPORT.json](docs/UI_DELIVERY_REPORT.json) |
| 大厅、房间、单机、能力、兑换 | [core](designs/ui/core/README.md) |
| 牌局、结算、聊天、记牌器 | [table](designs/ui/table/README.md) |
| 排位、赛事、残局、角色、商城 | [modes](designs/ui/modes/README.md) |
| 背包、资料、好友、任务、活动、系统 | [support](designs/ui/support/README.md) |
| 公共控件与牌面 | [components](designs/ui/components/README.md) |
| 94 素材及其来源链 | [assets/ui/manifest.json](assets/ui/manifest.json) |
| 54 张牌预览 | [deck-review.jpg](assets/ui/deck-review.jpg) |
| 三位角色概念与生成记录 | [角色图](designs/characters/characters-trio-v1.png) / [记录](designs/characters/characters-trio-v1.generation.json) |

## 尺寸与证据

整屏原生图通常约 1930–1932×814–815；公共透明图板为1448×1086，弹窗图板为1672×941。提示词尺寸目标与工具实际返回尺寸分别记录，未以放大冒充原生细节。
按 GPT Image 2.5 最高质量目标配置，内置入口未提供型号/质量选择器或返回字段，实际值仍如实记为未确认。每张生成/编辑及当前组合图均有来源记录。
54 张牌是同一生成空白牌框加原生点数/花色文字排版及两张生成大小王；不是54次独立AI生成。牌局修订组合保留实际来源链。
原 UI 公共图板中的特效为静态素材；新增完整游戏包另外交付12组可播放时间轴及192帧。客户端、服务器、支付或社交发送尚未接入。

## 参考与后续资料

首要风格图见 [references/style](references/style/manifest.json)，新需求图片放 references/uploads/，也可在制作聊天中附图。
功能核验与设计推导边界见 [REFERENCE_RESEARCH.md](docs/REFERENCE_RESEARCH.md)。制作规则见 [AGENTS.md](AGENTS.md) 和 [ART_DIRECTION.md](docs/ART_DIRECTION.md)。
公开仓库发布目标：[lhl-java/doudizhu-image](https://github.com/lhl-java/doudizhu-image)。用户于2026-10-26指定公开发布；实际创建和推送状态以远端回执为准。当前本地制作目录为 E:/work/doudizhu-image，原 image 项目的远端与上传批次独立管理。

Git按正常提交和普通push保存已核实的文件，候选修改明确待用户审核；正式图片、提示词及来源记录保持原字节，不依赖Git LFS。[PUBLISH_SNAPSHOT.json](docs/PUBLISH_SNAPSHOT.json)保留旧固定批次意义，本轮美术范围确认与预览修复见[2026-11-28美术批次清单](docs/REVIEW_PUBLICATION_MANIFEST_20261128_art_scope.json)。[参考与入口续修清单](docs/REVIEW_PUBLICATION_MANIFEST_20261128_followup.json)保留原固定批次。原[2026-11-28像素预览批次](docs/REVIEW_PUBLICATION_MANIFEST_20261128.json)、[2026-11-27](docs/REVIEW_PUBLICATION_MANIFEST_20261127.json)与[2026-11-11](docs/REVIEW_PUBLICATION_MANIFEST_20261111.json)清单保持原批次含义。
