"""Branded front door, lobby, roster and wardrobe compositions."""


PAPER_INK = "#244438"
JADE_INK = "#fff2d1"


def title(a, name):
    x = a.width / 2
    a.sprite(a.index["controls"]["title-primary"], (x-235, 32, 470, 159), name + "玉石题签")
    a.label(name, (x-151, 76, 302, 64), 43, name + "标题", color=JADE_INK, font="title")
    a.button("返回", (60, 52, 147, 59), "返回大厅", kind="secondary")


def login(a, *, consent=True):
    w = a.width
    middle = w * .405
    a.cover(a.index["scenes"]["cny-lobby"], "登录画面春节道观庭院", center=(.47, .5))
    a.sprite(a.index["brand"]["title"], (middle-362, 42, 724, 296), "正式品牌《道友请出牌》与斗地主副标")
    for ident, shift, art_box in (("taohua", -204, 352), ("hulu", 200, 324), ("daotong", 0, 407)):
        actor = a.index["actors"][ident]
        x = middle + shift - art_box / 2
        a.solid((middle+shift-70, 704, 140, 25), (43, 60, 45, 45), 13)
        a.sprite(actor["master"], (x, 734-art_box, art_box, art_box), f"登录群像·{actor['name']}原始全身立绘")

    panel = min(455, int(w*.332))
    left = w-panel-max(52, round(w*.09))
    a.patch(a.index["controls"]["panel"], (left, 246, panel, 448), "登录纸绢框")
    a.label("欢迎道友", (left+50, 287, panel-100, 60), 45, "登录欢迎语", font="title")
    a.patch(a.index["skins"]["list-row-normal"], (left+38, 370, panel-76, 73), "账号登录选项底板")
    a.sprite(a.index["icons"]["profile"], (left+76, 384, 44, 44), "账号登录图标")
    a.label("账号登录", (left+135, 377, panel-184, 55), 29, "账号登录文案", align="left")
    check_x = left + (panel-270)/2
    if consent:
        a.patch(a.index["skins"]["item-selected"], (check_x, 465, 42, 42), "已选中协议复选框")
        a.sprite(a.index["icons"]["check"], (check_x+7, 472, 28, 28), "协议已同意对勾")
    else:
        a.sprite(a.index["controls"]["checkbox-off"], (check_x, 465, 42, 42), "首次进入未勾选协议复选框")
    a.label("已阅读并同意游戏协议" if consent else "阅读用户协议与隐私政策",
            (check_x+51, 465, 245, 41), 22, "用户协议文本", align="left")
    a.button("进入游戏", (left+(panel-247)/2, 523, 247, 76), "登录主按钮",kind="primary" if consent else "disabled")
    a.label("切换账号", (left+62, 610, panel-124, 39), 23, "切换登录账号")


LOBBY_MODES = (
    ("经典模式", "classic"), ("好友同玩", "friend-room"),
    ("排位赛", "rank"), ("赛事", "tournament"),
    ("残局", "icon-puzzle-tower"), ("单机练习", "practice"),
    ("商城", "shop"), ("任务活动", "events"),
)


def lobby(a):
    w = a.width
    a.cover(a.index["scenes"]["cny-lobby"], "春节大厅架构与庭院远景", center=(.44, .5))
    a.sprite(a.index["brand"]["title"], (max(45,w*.038), 108, 450, 194), "大厅正式品牌与副标")
    a.patch(a.index["skins"]["list-row-normal"], (61, 40, 271, 72), "玩家名片底板")
    hero = a.index["actors"]["daotong"]
    a.sprite(hero["expressions"]["smile"], (77, 44, 64, 64), "大厅头像·玉绿道童笑脸")
    a.label("云游小道", (150, 46, 154, 55), 28, "示例玩家昵称", align="left")
    for i, (name, count, icon) in enumerate((("铜钱", "12,800", "coin"), ("玉牌", "120", "token"))):
        cell = w - 545 + i * 190
        a.patch(a.index["skins"]["list-row-normal"], (cell, 43, 179, 61), name + "余额底板")
        a.sprite(a.index["icons"][icon], (cell+23, 55, 38, 37), name + "图标")
        a.label(count, (cell+64, 47, 93, 48), 26, name + "动态余额")
    a.sprite(a.index["icons"]["mail"], (w-155, 45, 48, 53), "邮件入口")
    a.sprite(a.index["icons"]["settings"], (w-98, 47, 47, 49), "设置入口")
    actor_x = max(74, w*.075)
    a.solid((actor_x+144, 696, 223, 31), (50, 63, 46, 50), 16)
    a.sprite(hero["master"], (actor_x, 252, 500, 484), "大厅主角色·玉绿道童")
    a.button("装扮", (actor_x+171, 702, 154, 63), "从主角色进入装扮", kind="secondary")

    left, right = max(550, w*.38), w-64
    gap = 13
    cell = (right-left-3*gap)/4
    for i, (name, icon) in enumerate(LOBBY_MODES):
        x = left + (i%4)*(cell+gap)
        y = 179 + (i//4)*210
        box = (x, y, cell, 196)
        a.guard(name+"大厅入口", box)
        frame = "item-selected" if i == 0 else "item-normal"
        a.patch(a.index["skins"][frame], box, name+"交互卡皮肤")
        a.sprite(a.index["icons"][icon], (x+23, y+19, cell-46, 95), name+"功能图标")
        a.label(name, (x+13, y+117, cell-26, 43), 27, name+"交互卡文字",
                color=JADE_INK if i == 0 else PAPER_INK)
    a.button("快速开始", (right-266, 641, 266, 80), "大厅主要开局按钮")


def character_select(a):
    w = a.width
    a.cover(a.index["scenes"]["cny-lobby"], "角色选择春节庭院", center=(.5, .5))
    a.solid((0, 0, w, 810), (20, 42, 33, 38))
    title(a, "角色选择")
    left, right = w*.105, w*.895
    gap = 24
    cell = (right-left-2*gap)/3
    for i, ident in enumerate(("daotong", "taohua", "hulu")):
        actor = a.index["actors"][ident]
        x = left + i*(cell+gap)
        name = actor["name"]
        frame = "item-selected" if i == 0 else "item-normal"
        a.guard(name + "角色选择卡", (x, 180, cell, 474))
        a.patch(a.index["skins"][frame], (x, 180, cell, 474), name + "角色选择卡")
        a.sprite(actor["master"], (x+18, 203, cell-36, 340), name + "全身立绘")
        ink = JADE_INK if i == 0 else PAPER_INK
        a.label(name, (x+24, 538, cell-48, 49), 37, name + "显示名称", font="title", color=ink)
        a.label("已选中" if i == 0 else "可选择", (x+21, 585, cell-42, 32), 24, name + "选择状态", color=ink)
    a.button("使用角色", (w/2-132, 680, 264, 69), "应用当前选中角色")


def wardrobe(a):
    w = a.width
    a.cover(a.index["scenes"]["cny-lobby"], "角色装扮春节庭院", center=(.52, .5))
    a.solid((0, 0, w, 810), (20, 42, 33, 42))
    title(a, "角色装扮")
    left, right = w*.1, w*.9
    detail = (right-left)*.36
    a.patch(a.index["controls"]["panel"], (left, 170, detail, 546), "春节服装全身预览面板")
    selected = "daotong_festival"
    costume = next(item for item in a.index["costumes"] if item["id"] == selected)
    a.sprite(costume["file"], (left+27, 195, detail-54, 405), "春节庆典红衣选中预览")
    a.label(costume["name"], (left+25, 610, detail-50, 57), 38, "庆典红衣正式名称", font="title")
    gap = 16
    grid = left+detail+20
    cell = (right-grid-2*gap)/3
    for i, item in enumerate(a.index["costumes"]):
        x = grid+(i%3)*(cell+gap)
        y = 173+(i//3)*220
        frame = "item-selected" if item["id"] == selected else "item-normal"
        a.guard(item["name"]+"服装预览卡", (x, y, cell, 206))
        a.patch(a.index["skins"][frame], (x, y, cell, 206), item["name"]+"服装预览框")
        a.sprite(item["file"], (x+12, y+13, cell-24, 128), item["name"]+"全身服装缩略图")
        a.label(item["name"], (x+12, y+137, cell-24, 40), 25, item["name"]+"名称",
                color=JADE_INK if item["id"] == selected else PAPER_INK)
    a.button("使用装扮", (right-253, 648, 253, 68), "应用当前选中装扮")


CASES = [
    ("launch-login", "启动与登录", login),
    ("lobby", "春节主题大厅", lobby),
    ("character-select", "三个原创角色选择", character_select),
    ("wardrobe", "角色装扮与庆典红衣预览", wardrobe),
]
