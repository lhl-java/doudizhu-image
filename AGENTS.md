# 斗地主美术项目长期指令

2026-11-28用户明确“**不用管客户端**”：本次交付范围为整套道家Q版美术资源、来源记录及可复核预览，不再要求目标游戏客户端工程、接入或实机验收才能完成本次美术工作。不得因此补填客户端PASS；真人美术审核继续保留原状态，不再向用户索要客户端路径。

## 当前接续约束（2026-11-11）

2026-11-27继续执行：视觉审核仍由用户完成，不能把“继续做完”解释为撤销禁止界面自动化的要求。当前完整审核入口为 `preview/review-current.html`，当前交接见 `docs/CURRENT_ART_STATUS.json`。2026-11-11历史审核批次保留其固定版本意义。

2026-11-28补充交付：`preview/native-playback-20261128/index.html`为实际播放器在原生Canvas上的离线像素预览，可直接打开。它不是浏览器/CSS截图或实速测量；逐帧透明边界、编码时长和来源哈希检查不等于真人画面审核。每张派生预览的来源PNG绝对路径、用途和原记录见各自`.derivation.json`。正式原画保持不变，阶段候选不标整款终版。

- 当前唯一工作目录是 `E:/work/doudizhu-image`；每条命令显式指定此 workdir，文件、来源记录和 Git 操作仅限本项目。
- 用户明确要求“不要用 computer use”“告诉我审核就行”。停止 Computer Use、CUA、sky、浏览器/桌面自动操控；也不以 Playwright/headless 或其他 GUI 自动化代替。历史浏览器取证脚本只作为已有证据的来源，当前不得自动执行。文件、JSON、尺寸、Alpha、引用和哈希检查可继续。
- 需人工判断画风、动作实速、布局和游戏效果时，完整准备审核批次和现成预览入口，直接告知“请审核这一批”。本次新修改均待用户审核；自动检查和代理历史观察不等于用户批准。保留原有有效历史离线通过项。
- 用户于2026-11-12明确将“QQ斗地主”澄清为手机端《欢乐斗地主》。最新参照源记录见 `docs/REFERENCE_CLIENT.json`；手机系统、版本号、构建号和可信下载来源尚未锁定，不能套用历史网页版本。不运行来历不明客户端，不新开付费 API。
- 用户授权安全提交和普通 push；不得 force、reset/clean 或改写历史。旧发布文档的无父提交/force 流程已被本次要求替代。待审核候选如提交必须明确标候选，不宣称整款终验通过。

2026-11-27用户补充的参考选取规则：每次生图或AI修图前实际查看用途匹配的参考，并在调用中附图，优先本项目已采用同类资源。新增交付图片逐张列明实际使用的绝对路径和用途；拼图还须列拼图及所含原图，没有参考须明说。公共参考可按用途读取：

- 界面层级/颜色/材质：`F:/work/image/designs/mail-ui-v1/01-mail-event.png`
- 面板/控件：`F:/work/image/designs/team-ui-v2/team-ui-v2.png`
- 提示框纸质：`F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png`
- 地图/环境色：`F:/work/image/designs/world-map-original-20260925/world-map-original.png`
- Q版比例/服饰：`E:/work/image/Forge_道家卡牌美术_20261029_021828/references/art/character-calligrapher-style.png`

该清单是用途指引，不是已实际使用的来源证明；仅记录本次真正查看并附入调用的图片。其他项目仍只读，不操作其Git或成果。

用户于 2026-10-26 指定本项目用于斗地主 UI 与角色制作，沿用相邻 `image` 项目已确认的道家 Q 版高清手绘风格。所有工作文件放在本项目内；当前本地目录为 `D:/work/doudizhu-image`。新窗口开始工作及每次生图／AI 修图前重读本文件。

## 开始制作

1. 阅读 [风格规范](docs/ART_DIRECTION.md)、[制作清单](docs/PRODUCTION_PLAN.md)、[图像设置](config/image-generation.json)及[模型与逐图记录](docs/IMAGE_MODEL_POLICY.md)。
2. 实际查看 `references/style/01-mail-event.png` 和 `references/style/team-ui-v2.png`，在生成调用中附上实际参考图。它们是用户指定的首要依据；来源哈希见 `references/style/manifest.json`。
3. 有同功能已确认成图时继续查看并承接它。用户上传到 `references/uploads/` 的其他游戏截图默认只参考功能和布局，风格仍跟两张主参考。缺失图须报告，不从 Git 恢复已删除素材。
4. 用宿主内置 image_gen 制作位图。用户本次选择 GPT Image 2.5；具体最高质量目标只维护在配置中。无模型／质量选择器时继续内置入口，实际未披露字段按未确认记录。API／CLI 单独计费路径需要用户明确选择。
5. 新图使用新版本文件名；逐图保存提示词、真实尺寸、哈希、模型与质量证据。完成后实际看图，核对风格、文字、结构及透明度，再更新制作清单。

## 项目边界

- 品牌名称、品类副标和当前Logo读取 [config/brand.json](config/brand.json)；制作标题、启动页或品牌文案时先读取该文件。旧设计与逐图记录保留当时工作标题，不全局改写其中的“斗地主”。
- UI、角色、牌面和控件保持同一美术方向。尺寸以当前专项说明为准，原生尺寸与导出尺寸分别记录；设计稿不等于客户端已接入。
- 保留成品、当前唯一在制稿、有效风格参考和必要文字记录；成品及引用验证后清理已替代中间图片。原 `image` 项目只读，不处理其他窗口素材。
- 用户于2026-10-26指定公开发布到 GitHub [lhl-java/doudizhu-image](https://github.com/lhl-java/doudizhu-image)。按该目标核验登录账号、仓库所有者、公开可见性和实际推送回执；不得把准备发布或本地提交说成远端已成功。Git保存最新已核验文件状态，保持来源记录与字节哈希；本地运行资料在`.work/`忽略目录。原`image`项目独立，不操作其共享HEAD、index、refs或固定上传批次。

