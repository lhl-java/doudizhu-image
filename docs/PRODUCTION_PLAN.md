# 斗地主 UI 与角色制作清单

> 当前范围已按用户后续要求扩展到整款三角色2D斗地主视觉美术，执行 [完整游戏美术合同](FULL_GAME_ART_CONTRACT.md)。独立素材、动画与接入总索引见 [assets/game/manifest.json](../assets/game/manifest.json)，离线验收见 [FULL_GAME_ART_VALIDATION.json](FULL_GAME_ART_VALIDATION.json)。以下首批“等待确认后停止”及“尚未上传”措辞仅描述2026-10-26首批历史，不是当前任务的停止条件或发布回执。

> 2026-10-26 用户已扩展为“按腾讯斗地主去把所有UI做完”。当前执行 [全量 UI 制作合同](FULL_UI_PRODUCTION.md) 和 [60 项逐页清单](UI_SCOPE.json)；下文首批停止条件已被新范围覆盖，仅保留首批历史与已出图记录。

2026-10-26 启动。用户已确认目录、GPT Image 2.5 目标和 image 项目风格；具体玩法变体、正式品牌名与客户端尺寸尚未指定。

## 2026-11-30 春节招财美术

| 美术资源 | 稳定资源 ID | 导出尺寸 |
|---|---|---|
| 大厅背景 | `courtyard-lobby-cny`（`scenes.cny-lobby`） | 1931 × 814 |
| 对局背景 | `courtyard-table-cny`（`scenes.cny-table`） | 1931 × 814 |
| 透明牌桌 | `cny-fortune-table`（`tables.cny-fortune`） | 2060 × 942 |
| 牌背 | `card-back-cny` | 218 × 286 |
| 聚宝盆图标 | `icon-cny-treasure-bowl` | 288 × 256 |
| 彩金条底板 | `badge-cny-pot` | 360 × 92 |
| 大胜徽章 | `badge-cny-win` | 360 × 240 |
| 彩金到手徽章 | `badge-cny-pot-claim` | 320 × 240 |

- [x] 8 张独立 PNG，原图、提示词、实附参考和导出来源。[春节招财资源清单](../assets/ui/runtime-kit/cny-fortune-20261130.json)
- [x] 两张庭院背景和牌桌独立装载，五项 UI 裁片原尺寸入图集。[图集坐标](../assets/game/atlas.json) · [资源索引](../assets/game/runtime-index.json) · [装载清单](../assets/game/loading-plan.json)
- [ ] 请审核春节装饰与道家 Q 版原画的协调性，对局画面留白，22 × 30 牌背和 36 × 36 聚宝盆的识别，以及三项无字底板的叠字空间。[本批审核预览](../preview/review-cny-fortune-20261130/index.html)

## 2026-11-30 新增 UI 资源

本批按道家 Q 版规范出图，新增 6 组 18 项透明 PNG。图集按原尺寸打包，裁片坐标和资源索引见[图集与坐标](../assets/game/atlas.json)与[资源索引](../assets/game/runtime-index.json)，每项都能通过[新增资源清单](../assets/ui/runtime-kit/ui-additions-20261130.json)追溯到实际源图、提示词、参考和导出记录。

| 用途 | 资源 ID |
|---|---|
| 天劫不洗牌场 | `icon-mode-noshuffle`、`badge-mode-noshuffle` |
| 明牌 | `badge-openhand-small`、`badge-openhand-banner` |
| 实时观战 | `icon-spectate`、`badge-spectating` |
| 道境段位 | `rank-tier-1` 炼气境、`rank-tier-2` 筑基境、`rank-tier-3` 金丹境、`rank-tier-4` 元婴境、`rank-tier-5` 化神境、`rank-tier-6` 炼虚境、`rank-tier-7` 渡劫境、`rank-tier-8` 大乘仙尊 |
| 智能理牌 | `icon-sort-rank`、`icon-sort-combo` |
| 断线重连与道观补豆 | `icon-reconnect`、`icon-relief-beans` |

- [x] 独立 PNG、生成与裁片记录、图集、资源索引和[深浅底预览](../preview/review-20261130/index.html)已交付。
- [ ] 请审核本批画风、角标小尺寸识别、段位递进与理牌两态区分。画面仍待用户审核。

## 首批启动范围

先交付两张独立概念成图，以便用户看到 UI 和角色的实际方向：

1. **大厅 UI v1**：横屏，优先承接参考图约 2.37:1 的宽屏比例；期望 2560×1080，实际原生尺寸依工具回执记录。玉绿标题“斗地主”；上方个人头像与设置；左侧一位 Q 版道童；右侧经典玩法、好友房两块米白卡片；明显的“快速开始”主按钮；底部角色、任务、邮件入口。数据仅作设计示意，不构成玩法或商业化定稿。
2. **角色概念 v1**：三位完整角色的清晰并列设定图，米白背景。金发带玉绿小道童、桃花玉簪女修、葫芦长者，脸型、年龄、体态与服饰各有区别；原创建模设定，不照抄其他游戏。此图是角色评审稿，不冒称已拆分的透明精灵。

两张图都实际附上两张风格参考；图库路径分别为 `designs/ui/`、`designs/characters/`。一张完成即记录并实际看图；所有输出都标记“首版待用户确认”，不能自行标为用户批准。

## 首批执行结果（2026-10-26）

- [x] 大厅 UI v1 已生成、复制到本项目并实际看图：[图片](../designs/ui/lobby-ui-v1.png)、[逐图记录](../designs/ui/lobby-ui-v1.generation.json)、[提示词](../prompts/lobby-ui-v1.txt)。原生 1930×815，不透明 PNG，首版待用户确认。配色、材质、中文与主要操作层级符合方向；手持牌花色不一致、脚部遮挡、底部入口间距列为待修项。
- [x] 三人角色概念 v1 已生成、复制到本项目并实际看图：[图片](../designs/characters/characters-trio-v1.png)、[逐图记录](../designs/characters/characters-trio-v1.generation.json)、[提示词](../prompts/characters-trio-v1.txt)。原生 1672×941，不透明 PNG，首版待用户确认；全身完整，三人通过年龄、脸型、身形、头饰及法器区分。
- [x] 两次调用均附上两张风格参考；逐图保留 SHA256、配置快照、实际提交内容、返回路径证据与时间来源。没有模型或质量选择器，实际型号和质量未披露，相关字段为 null。
- [x] README 已加入首批成图索引与预览。全部项目交付物位于 `D:\work\doudizhu-image`；未进行 API/CLI 付费生成或远端上传。
- [ ] 等待用户对首批方向反馈后，再决定修订范围、后续界面与正式切片尺寸。本轮不继续扩展整套素材。

提示词目标尺寸与实际原生尺寸分别记录，两张均未通过放大补足目标分辨率。第一张先完成落盘、旁置记录与看图检查，再开始第二张。

## 后续待细化

- 三人对局（叫地主、出牌、托管、剩余张数、计时）与胜负结算。
- 房间、角色选择、设置、任务和邮件等窗口。
- 牌面、牌背、身份徽章、按钮与通用窗口切片。
- 已确认角色的独立透明图、头像、表情与动作。

扩展前结合首批反馈和用户上传参考明确具体功能与尺寸。保留当前任务边界，首批无需制作整套客户端。

