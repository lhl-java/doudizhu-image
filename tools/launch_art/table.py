"""Daytime Spring Festival gameplay compositions for the shipped table variants."""

from collections import Counter


IVORY = "#fff5d6"
GOLD = "#f0c879"
DARK = (15, 47, 39, 236)
ROLE = {"地主": "landlord", "农民": "farmer", "青龙队": "badge-team-qinglong", "朱雀队": "badge-team-zhuque"}
HOLIDAY_OUTFITS = {"玉绿道童": "daotong", "桃花女修": "taohua", "葫芦长者": "hulu", "庆典道童": "daotong"}

CLASSIC_HAND = (
    "joker-big", "spades-2", "hearts-2", "clubs-A", "diamonds-A", "spades-K", "hearts-K", "clubs-J",
    "diamonds-J", "clubs-10", "hearts-9", "spades-8", "clubs-8", "diamonds-7", "hearts-6", "spades-4", "clubs-3",
)
TEAM_HAND = (
    "joker-small", "spades-2", "clubs-A", "hearts-K", "diamonds-J", "clubs-10", "hearts-9", "spades-8",
    "diamonds-7", "hearts-6", "spades-4",
)
FOUR_HAND = (
    (
        "joker-big", "joker-big", "joker-small", "joker-small", "spades-2", "hearts-2", "clubs-2", "diamonds-2",
        "spades-A", "hearts-A", "clubs-A", "diamonds-A", "spades-K", "spades-K", "hearts-K", "clubs-K", "diamonds-K",
    ),
    (
        "spades-Q", "hearts-Q", "clubs-Q", "hearts-J", "diamonds-J", "spades-10", "hearts-10", "clubs-10",
        "diamonds-10", "spades-9", "hearts-8", "clubs-8", "diamonds-7", "clubs-6", "diamonds-4", "spades-3",
    ),
)
FOUR_BOTTOM = ("joker-big", "clubs-2", "hearts-A", "spades-K", "hearts-Q", "clubs-10", "hearts-8", "diamonds-4")
LAIZI_HAND = (
    "joker-big", "spades-2", "hearts-A", "clubs-A", "spades-K", "diamonds-K", "hearts-Q", "clubs-J",
    "diamonds-J", "clubs-10", "hearts-9", "clubs-7", "hearts-7", "diamonds-6", "spades-5", "hearts-4", "clubs-3",
)


def icon(a, key, box, purpose):
    a.sprite(a.index["icons"][key], box, purpose)


def player(a, name, box, purpose, pose="master"):
    if name == "庆典道童" and pose == "master":
        path = next(row["file"] for row in a.index["costumes"] if row["id"] == "daotong_festival")
    else:
        character = a.index["actors"][HOLIDAY_OUTFITS[name]]
        path = character["expressions"]["smile"] if pose == "portrait" else character[pose]
    a.sprite(path, box, purpose)


def emblem(a, name, box):
    if name in ("地主", "农民"):
        a.sprite(f"assets/ui/cards-source/{ROLE[name]}.png", box, name + "身份牌")
    elif name == "待叫分":
        icon(a, "card-back-cny", box, "交换阶段尚未叫分的春节牌背")
    else:
        icon(a, ROLE[name], box, name + "队徽")


def table_base(a, name, base_score, multiplier):
    w = a.width
    a.cover(a.index["scenes"]["cny-table"], "春节版庭院牌局日景", center=(.5, .54))
    a.solid((0, 0, w, 810), (15, 42, 35, 35))
    a.sprite(a.index["tables"]["cny-fortune"], (36, 152, w-72, 556), "独立春节招财玉面牌桌与牌桌木边")
    a.solid((0, 551, w, 259), (17, 43, 33, 155))
    a.button("返回", (59, 48, 134, 53), "退出当前牌桌", kind="secondary")
    a.sprite(a.index["controls"]["title-primary"], (w/2-219, 17, 438, 123), "春节牌桌玩法标题框")
    a.label(name, (w/2-134, 58, 268, 51), 33, "牌桌玩法名", color=IVORY, font="title")
    a.solid((w-310, 46, 252, 59), DARK, 24)
    icon(a, "coin", (w-300, 55, 42, 41), "当前底分标识")
    a.label(f"底分 {base_score}", (w-254, 51, 104, 49), 23, "当前牌桌底分", color=IVORY)
    a.label(f"×{multiplier}", (w-145, 51, 72, 49), 29, "当前牌桌动态倍数", color=GOLD)


def seat(a, side, name, identity, left, warning=False, offset=0):
    w = a.width
    x = 58 if side == "left" else w-267
    if side == "across":
        x = round(w/2+offset-104)
        y = 140
        a.solid((x, y, 223, 84), DARK, 24)
        player(a, name, (x+4, y+3, 74, 72), "对座角色头像", "portrait")
        a.label(name, (x+75, y+8, 116, 30), 22, "对座角色名", color=IVORY)
        emblem(a, identity, (x+79, y+42, 36, 34))
        count = f"{identity[:2]} · {left} 张" if identity.endswith("队") else f"{left} 张"
        a.label(count, (x+117, y+42, 95, 29), 19, "对座剩牌数量", color=GOLD)
        return
    player(a, name, (x+7, 213, 195, 218), f"{side}座位全身角色")
    a.solid((x, 408, 208, 78), DARK, 25)
    emblem(a, identity, (x+8, 414, 70, 63))
    a.label(name, (x+79, 416, 115, 30), 23, f"{side}座位角色名", color=IVORY)
    count = f"{identity[:2]} · {left} 张" if identity.endswith("队") else f"剩余 {left} 张"
    a.label(count, (x+78, 449, 119, 27), 21, f"{side}座位剩牌数量", color=GOLD)
    if warning:
        text = {1: "报单", 2: "报双"}[left]
        a.solid((x+47, 493, 112, 45), (92, 46, 24, 245), 21)
        icon(a, "icon-table-card-warning-bell", (x+51, 494, 43, 41), f"{text}警钟")
        a.label(text, (x+93, 499, 61, 34), 22, f"{text}提示", color=IVORY)


def own_seat(a, identity, left):
    a.solid((53, 598, 187, 164), DARK, 25)
    a.sprite(a.index["skins"]["portrait-selected"], (64, 603, 89, 89), "本方头像选中框")
    player(a, "玉绿道童", (67, 603, 83, 81), "本方玉绿道童头像", "portrait")
    emblem(a, identity, (150, 621, 78, 56))
    a.label("玉绿道童", (66, 692, 160, 27), 24, "本方座位角色名", color=IVORY)
    count = f"{identity[:2]} · 剩余 {left} 张" if identity.endswith("队") else f"剩余 {left} 张"
    a.label(count, (66, 724, 160, 28), 22, "本方剩牌数量", color=GOLD)


def card_row(a, keys, center, y, size, step, purpose, *, lifted=(), laizi_ranks=(), hand=False):
    width, height = size
    span = width+step*(len(keys)-1)
    x = round(center-span/2)
    if hand:
        corner = max(round(width*.37), 31)
        if step < corner+5:
            raise ValueError(f"{purpose} {step}px < needed {corner+5}px for rank and suit")
    for i, key in enumerate(keys):
        top = y-20 if i in lifted else y
        box = (x, top, width, height)
        if i in lifted:
            a.sprite("assets/ui/cards-source/selection.png", (x-5, top-4, width+10, height+10), f"{purpose}第{i+1}张选中框")
        a.sprite(a.index["cards"][key], box, f"{purpose}第{i+1}张 {key}")
        if hand:
            a.guard(f"{purpose}第{i+1}张无遮挡左上角点数花色 {key}", (x+4, top+4, corner, round(height*.33)))
        if key.rpartition("-")[2] in laizi_ranks:
            icon(a, "badge-card-laizi-base", (x+5, top+49, 29, 29), f"{purpose}第{i+1}张癞子底标")
            a.label("癞", (x+7, top+50, 25, 26), 16, f"{purpose}第{i+1}张癞子标签", color="#573518")
        x += step


def bottom_cards(a, keys):
    cx = a.width/2
    a.solid((cx-80, 133, 160, 35), DARK, 17)
    a.label(f"{len(keys)} 张底牌", (cx-76, 135, 152, 31), 22, "公开底牌数量", color=IVORY)
    card_row(a, keys, cx, 172, (57, 74), 57, "公开底牌")


def message(a, title, box, purpose, size=32, icon_key=None):
    x,y,w,h = box
    a.solid(box, DARK, h/2)
    if icon_key:
        icon(a, icon_key, (x+13, y+5, h-10, h-10), purpose + "图标")
        x += h*.65
        w -= h*.65
    a.label(title, (x+10, y+4, w-20, h-8), size, purpose, color=IVORY, font="title")


def action_row(a, action, *, no_pass=False, hint="提示", seconds=15, y=495):
    cx = a.width/2
    a.solid((cx-314, y+4, 102, 50), DARK, 23)
    icon(a, "timer", (cx-311, y+7, 43, 43), "当前回合计时器")
    a.label(str(seconds), (cx-265, y+7, 42, 44), 25, "当前回合剩余秒数", color=GOLD)
    a.button("不出", (cx-195, y, 132, 59), "本回合不出牌", kind="disabled" if no_pass else "secondary")
    a.button(hint, (cx-49, y, 136, 59), "请求当前可选牌提示", kind="secondary")
    a.button(action, (cx+102, y, 172, 59), "确认当前手牌操作")


def hand(a, keys, *, y=615, height=148, width=108, picked=(), laizi_ranks=(), prefix="本方手牌"):
    l = 259
    r = a.width-123
    center = (l+r)/2
    maximum_step = (r-l-width)//max(1, len(keys)-1)
    step = min(maximum_step, 60 if height >= 134 else 48)
    card_row(a, keys, center, y, (width,height), step, prefix, lifted=picked, laizi_ranks=laizi_ranks, hand=True)


def classic(a):
    cx = a.width/2
    table_base(a, "经典叫分 · 三人局", 100, 4)
    seat(a, "left", "桃花女修", "农民", 1, warning=True)
    seat(a, "right", "葫芦长者", "地主", 12)
    own_seat(a, "农民", len(CLASSIC_HAND))
    bottom_cards(a, ("hearts-3", "diamonds-5", "diamonds-9"))
    message(a, "桃花女修出牌", (cx-124, 252, 248, 47), "上家出牌者", 29)
    card_row(a, ("hearts-Q", "spades-Q"), cx, 317, (91,122), 85, "牌桌上一手对子")
    action_row(a, "出牌", seconds=12)
    hand(a, CLASSIC_HAND)


def duel(a):
    cx = a.width/2
    keys = ("joker-small", "hearts-2", "spades-A", "clubs-A", "hearts-K", "diamonds-K", "spades-Q", "clubs-Q",
            "spades-10", "hearts-9", "spades-8", "diamonds-8", "clubs-7", "hearts-6", "spades-5")
    if any(key.endswith(("-3", "-4")) for key in keys):
        raise ValueError("二人极速场不应出现 3 或 4")
    table_base(a, "二人极速让牌", 100, 4)
    seat(a, "right", "葫芦长者", "地主", 2, warning=True)
    own_seat(a, "农民", len(keys))
    message(a, "让牌 2 张", (cx-112, 207, 224, 47), "对局让牌数量", 31, "icon-mode-two-player")
    message(a, "农民剩余 2 张即获胜", (cx-180, 263, 360, 46), "让牌后的农民判胜条件", 26)
    card_row(a, ("hearts-J", "diamonds-J"), cx, 334, (82,112), 75, "对手最后一手对子")
    action_row(a, "出牌", seconds=13)
    hand(a, keys)


def swap(a):
    cx = a.width/2
    table_base(a, "疯狂换三张", 100, 1)
    seat(a, "left", "桃花女修", "待叫分", 17)
    seat(a, "right", "葫芦长者", "待叫分", 17)
    own_seat(a, "待叫分", len(CLASSIC_HAND))
    message(a, "顺时针交换 3 张牌", (cx-210, 210, 420, 57), "换牌方向与数量", 35, "icon-mode-swap-three")
    card_row(a, ("hearts-6", "spades-4", "clubs-3"), cx, 289, (96,129), 102, "已选换牌预览")
    message(a, "已选 3 / 3 · 交给左座", (cx-164, 431, 328, 45), "已选择换牌数量和去向", 27)
    a.solid((cx-190, 498, 104, 51), DARK, 23)
    icon(a, "timer", (cx-189, 502, 43, 43), "换牌计时器")
    a.label("08", (cx-144, 502, 46, 43), 25, "换牌剩余秒数", color=GOLD)
    a.button("重选", (cx-72, 494, 124, 59), "重新选择待交换手牌", kind="secondary")
    a.button("确认换牌", (cx+67, 494, 165, 59), "确认三张顺时针换牌")
    hand(a, CLASSIC_HAND, picked=(14, 15, 16))


def team(a, jiefeng):
    cx = a.width/2
    teammate_cards = () if jiefeng else ("diamonds-A", "hearts-Q", "diamonds-Q", "clubs-6")
    table_base(a, "2v2 组队开黑", 100, 2)
    seat(a, "left", "桃花女修", "朱雀队", 6)
    seat(a, "right", "庆典道童", "朱雀队", 13)
    seat(a, "across", "葫芦长者", "青龙队", len(teammate_cards))
    own_seat(a, "青龙队", len(TEAM_HAND))
    if jiefeng:
        message(a, "接风", (cx-175, 261, 350, 60), "队友出完且牌无人压制之后接风", 41, "badge-team-qinglong")
        message(a, "队友已出完 · 由你领出", (cx-186, 338, 372, 48), "接风出牌权归属", 27)
        action_row(a, "出牌", no_pass=True, seconds=15)
    else:
        a.solid((cx-213, 240, 426, 220), (21, 69, 58, 245), 30)
        icon(a, "badge-team-qinglong", (cx-185, 250, 55, 54), "青龙队私密手牌区队徽")
        a.label("队友牌 · 仅队内可见", (cx-119, 252, 300, 47), 29, "队内私密手牌区说明", color=IVORY, font="title")
        card_row(a, teammate_cards, cx, 310, (83,112), 81, "仅青龙队可见的队友手牌")
        action_row(a, "出牌", seconds=10)
    hand(a, TEAM_HAND)


def team_private(a):
    team(a, jiefeng=False)


def team_jiefeng(a):
    team(a, jiefeng=True)


def four(a):
    cx = a.width/2
    owned = Counter(FOUR_HAND[0] + FOUR_HAND[1])
    if tuple(map(len, FOUR_HAND)) != (17, 16) or len(FOUR_BOTTOM) != 8 or max(owned.values()) > 2 or Counter(FOUR_BOTTOM)-owned:
        raise ValueError("四人两副牌须为 8 张底牌和合法 17+16 张地主手牌")
    table_base(a, "四人两副牌", 100, 2)
    seat(a, "left", "桃花女修", "农民", 25)
    seat(a, "right", "庆典道童", "农民", 25)
    seat(a, "across", "葫芦长者", "农民", 25, offset=-382)
    own_seat(a, "地主", sum(map(len, FOUR_HAND)))
    bottom_cards(a, FOUR_BOTTOM)
    message(a, "轮到你领出", (cx-149, 264, 298, 60), "地主领先出牌", 36)
    message(a, "四王天王炸", (cx-141, 340, 282, 49), "四王牌型提示", 28, "rocket")
    action_row(a, "出牌", no_pass=True, y=470)
    hand(a, FOUR_HAND[0], y=545, height=103, width=79, prefix="地主上排手牌")
    hand(a, FOUR_HAND[1], y=663, height=103, width=79, prefix="地主下排手牌")


def laizi(a):
    cx = a.width/2
    table_base(a, "天地癞子", 100, 4)
    seat(a, "left", "桃花女修", "农民", 13)
    seat(a, "right", "葫芦长者", "地主", 15)
    own_seat(a, "农民", len(LAIZI_HAND))
    message(a, "天癞 7", (cx-204, 204, 183, 52), "天癞点数", 31, "badge-card-laizi-base")
    message(a, "地癞 K", (cx+21, 204, 183, 52), "地癞点数", 31, "badge-card-laizi-base")
    card_row(a, ("hearts-10", "spades-10"), cx, 322, (91,122), 86, "场上已有对子")
    action_row(a, "出牌", seconds=14)
    hand(a, LAIZI_HAND, laizi_ranks=("7", "K"))


CASES = [
    ("table-classic", "春节经典三人牌桌", classic),
    ("table-duel", "二人极速让牌", duel),
    ("table-swap", "疯狂换三张", swap),
    ("table-team-private", "2v2 队友牌私密可见", team_private),
    ("table-team-jiefeng", "2v2 队友接风", team_jiefeng),
    ("table-four", "四人两副牌 · 八底牌和 33 张地主手牌", four),
    ("table-laizi", "天地癞子 · 原牌面和分层角标", laizi),
]
