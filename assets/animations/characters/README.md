# 角色 UI 关键帧动画

3 位角色各有 `idle / think / play / win / lose`，共 15 个 clip、240 帧透明烘焙预览。全部艺术来自已有角色姿态、思考头像、头像框和玉绿牌背；这是 CPU 合成与整体变换，没有新生图、AI 视频、关节骨骼或全身连续动作。

入口为 `manifest.json`。`clips[]` 包含 `id / actor / action / file / sheet / frameSize / frames / durationsMs / loop / record`。各 clip JSON 提供毫秒关键帧、原 1024 角色画布 pivot `[512,920]`、步进姿态切换、smoothstep 数值插值、事件、来源路径及哈希。`engine.json` 是通用引擎图集导入数据，帧矩形按左上角像素坐标 `[x,y,w,h]`。

| 动作 | 长度 | 循环 | 行为 |
| --- | --- | --- | --- |
| idle | 1600ms | 是 | 整体呼吸，最大纵向缩放 1.2%、位移 5/1024 画布单位 |
| think | 1920ms | 是 | 整体轻倾斜、独立思考头像 HUD 渐入渐出 |
| play | 960ms | 否 | 整体前倾反馈，240ms 起显示已有牌背的视觉飞行与拖影 |
| win | 1680ms | 否 | 120ms 切真实 win 图，保持后在 1440ms 回 master |
| lose | 1680ms | 否 | 120ms 切真实 lose 图，保持后在 1440ms 回 master |

事件均为 `visualOnly` 展示提示。牌背飞行不会选牌、扣手牌、提交回合或决定胜负；这些由游戏控制器处理。循环每轮触发一次，seek 默认不触发。`clip_complete` 建议转回 idle，直接图集播放也可停在最后的 master 帧。

每个 PNG 为 640×800 的 4×4 图集，单帧 160×200，预览 pivot `[80,180]`，保留真实 RGBA。为控制本批在 10 MiB 内，烘焙预览使用小尺寸；高清运行使用原有 1024 PNG 加 JSON 时序。`player.mjs` 保持320×400逻辑坐标，实际Canvas像素随显示尺寸和DPR调整，并以原图采样上限限制密度，不放大低清预览帧。`index.html` 可切换三人五动作及道童换装，需以项目根为静态站点访问。

```js
import { createActorPlayer } from './assets/animations/characters/player.mjs';
const player = await createActorPlayer(canvas, { actor: 'daotong', onEvent: console.log });
await player.setSkin('daotong_festival');
player.play('win');
// 释放时调用 player.destroy()。
```

五套道童换装复用关键帧，当前`character.json`各skin的`poses`含其master和独立win/lose PNG。胜负在120ms切到本服装独立姿势，1440ms回本服装master；不会切回基础青云衣。没有同服装思考头像时隐藏头像HUD。既有烘焙图集展示基础服装，高清换装动作使用原图与JSON时序，未重复导出五套皮肤的全部图集。

每人 `*-all-actions.webp` 为五动作串接的 7840ms 动画预览，WebP 质量 65、有 alpha，编码器可能合并相邻相同帧但保留时间。透明 PNG 图集与 JSON 是帧和时序依据。所有 PNG/WebP/验收图都有 `.derivation.json` 来源记录。图集制作先在不超过原图分辨率的中间画布做仿射，再以预乘 alpha 的 LANCZOS 缩小，避免小尺寸直接采样锯齿。

`validation.json` 保留240帧透明边界、六段循环首尾逐字节一致、来源哈希、120/1440ms姿态、无放大与三份WebP解码/时长的历史检查。2026-11-27播放器补正了暂停或结束后换装不重绘、异步销毁后回写及高清画布不足；最新纯Node时序/来源/生命周期检查见 `docs/CHARACTER_PLAYER_VALIDATION_20261127.json`。共享图像缓存有8项LRU上限，活动播放器直接持有的图片不受缓存淘汰影响；这是缓存策略，非实机内存测量。

用户要求不进行浏览器/桌面自动化，当前视觉与实速结果由用户通过 `preview/review-current.html` 审核。历史截图和录像保留原固定版本范围，不作为最新播放器或目标客户端已批准的证明。

纯Node复核可运行 `node tools/character_animations/check_player_lifecycle.mjs`，默认结果写入本项目忽略的`.work/character-player-lifecycle/result.json`；旧`check_player.mjs`兼容入口转到该检查，不再用旧规则覆盖历史`player-validation.json`。
