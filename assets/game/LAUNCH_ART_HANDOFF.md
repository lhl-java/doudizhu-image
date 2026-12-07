# 道友请出牌 · 上线美术交付包

交付包包含 60 个正式界面、223 个状态、三种横屏比例和扩展玩法。图像、控件、独立文字、动作关键帧和特效时序可分别读取。金币、分数、房号和昵称等示例值用于验证布局，正式值由调用方提供。

## 取包

本地生成并校验 ZIP：

~~~powershell
python tools/export_launch_art.py
python tools/export_launch_art.py --verify-only
~~~

默认生成到 .work/delivery/daoyou-doudizhu-launch-art.zip。默认使用图集路线。需要逐个 PNG 的工作流可选 --route source，并使用 --out 写到另一个文件。导出每次校验 SHA-256、PNG 解码、图集坐标和引用；两个路线均按同一组稳定资源 ID 取图。

线下审核使用 `python tools/export_art_review.py`。解压 `.work/delivery/daoyou-doudizhu-art-review.zip`，打开包内 `index.html`。它汇集三个比例的正式画面、状态、玩法示例、动图和逐图来源。

## 文件

| 文件 | 用途 |
|---|---|
| art/manifest.json | 文件字节数、SHA-256、图像与界面覆盖 |
| art/assets.json | 稳定美术 ID、文件映射、图集切片、九宫格、交互尺寸、角色和装扮 |
| art/layouts.json | 正式界面、状态和扩展场景的图层顺序、图片槽、文字、字体、画布和安全边 |
| art/motion.json | 15 段角色动作、12 种常规特效和 8 段牌桌专用动效 |
| art/scenes.json | 背景和透明牌桌的裁切、对齐与层级 |
| art/puzzle-tower.json | 20 关正式开局的牌面、底分和首通奖励 |
| art/modes.json | 玩法图标、各模式标识与相关规则界面 |
| art/locale-zh-CN.json | 简体中文界面和状态文案 |
| art/fonts.json | 随包字体、授权、哈希和缺字回退 |
| art/brand.json | 应用图标原图、导出档位、平台文件与派生记录 |
| assets/ | 实际纹理、简体中文字体及原始授权文件 |

## 坐标与读取

- 按当前视口选择 1440×810、1296×810 或 1920×810 的任一画面配方，背景 cover，人物和牌面按槽位等比摆放。每个画面的 textureFiles 可用于按页预取和释放。
- 图集像素矩形与场景画布都从左上起算，图像保留直通 Alpha。assets.json 同时给出 Unity Sprite 习惯的左下矩形和九宫格边距。图集使用原像素、无转向或裁边。角色脚底锚点和头像锚点独立记录。
- 跨画面状态层在 1440×810 参考画布绘制。叠到其他比例时，仅给 x 加目标宽度与 1440 之差的一半。状态有 context 时先切换背景画面，有 modal 时先加给定半透明底。文本使用对应盒子、字体、字号、颜色和对齐，不需要从任何截图取字。
- UI 度量继续采用源合同单位。九宫格按源图像素切片，控件设计参考画布 2560×1080，布局的实际画布高度为 810。应按各字段单位变换一次。操作区域在项目现有控件字段中有最小逻辑尺寸。
- 一次性动画在 durationMs 结束，循环动画随所在页面结束。角色路径使用现有 pose 切换和二维变换，出牌事件是表现时间点。延迟回合、发牌和结算逻辑由上层提供。
- 四种互动按发起座位和目标座位计算 520 毫秒的飞行轨迹。到达后，按 `impact.effectId` 读取同包的落点特效。时序中的坐标原点位于左上。
- 静态中文字已按随包字体的实际字形复核。正文含 GB2312 常用字符和本包实际用字，标题按固定文案裁切并在个别字形缺失时选用随包正文。用户名等运行时动态内容超出字符范围时走目标系统回退。

## 授权与验收

Daoyou UI Body 源自 Noto Sans CJK SC 2.004，Daoyou UI Title 源自霞鹜文楷 v1.520。随包保留 SIL Open Font License 1.1 与版权声明。[Noto Sans CJK 原始发行](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004) · [霞鹜文楷原始发行](https://github.com/lxgw/LxgwWenKai/releases/tag/v1.520)

从源码仓的 preview/review-current.html 进入整套人工审核。ZIP 已做独立解码、引用和哈希检查，当前版本仍待人工目验。实际引擎导入状态和各设备渲染实测单独登记。
