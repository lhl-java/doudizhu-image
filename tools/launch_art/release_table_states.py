"""Release artwork for public spectating, revealed hands and landlord redoubling."""

from launch_art.table import (
    CLASSIC_HAND, DARK, GOLD, IVORY, action_row, bottom_cards, card_row, emblem, hand,
    icon, message, own_seat, player, seat, table_base,
)


def spectator(a):
    cx = a.width/2
    table_base(a, "2v2 实时观战", 100, 2)
    seat(a, "left", "桃花女修", "朱雀队", 6)
    seat(a, "right", "庆典道童", "朱雀队", 13)
    seat(a, "across", "葫芦长者", "青龙队", 4, offset=-346)

    y = 647
    a.solid((cx-145, y, 290, 92), DARK, 25)
    player(a, "玉绿道童", (cx-139, y+7, 87, 79), "观战下方座位公开头像", "portrait")
    emblem(a, "青龙队", (cx-55, y+15, 58, 58))
    a.label("玉绿道童", (cx+10, y+13, 117, 30), 23, "观战下方座位公开昵称", color=IVORY)
    a.label("青龙 · 11 张", (cx+5, y+49, 131, 30), 22, "观战下方座位公开剩牌数", color=GOLD)

    icon(a, "badge-spectating", (cx-121, 134, 242, 73), "实时观战状态徽章")
    a.label("观战中", (cx-64, 151, 141, 39), 24, "观战徽章独立文字", color=IVORY)
    message(a, "上一手 · 庆典道童", (cx-183, 236, 366, 52), "仅显示公开的出牌者", 30)
    card_row(a, ("clubs-9", "diamonds-9"), cx, 311, (104, 142), 111, "桌面已公开打出的两张牌")
    message(a, "观战席 · 只显示公开牌面", (cx-213, 485, 426, 55), "观战非参与提示", 30, "icon-spectate")


def open_hand(a):
    cx = a.width/2
    reveal = ("joker-small", "diamonds-2", "spades-A", "clubs-Q", "hearts-10", "hearts-8", "clubs-5")
    own = CLASSIC_HAND[:12]
    table_base(a, "经典 · 明牌", 100, 4)
    seat(a, "left", "桃花女修", "农民", 11)
    seat(a, "right", "葫芦长者", "地主", len(reveal))
    own_seat(a, "农民", len(own))

    icon(a, "badge-openhand-small", (a.width-212, 178, 106, 71), "葫芦长者头像旁的明牌身份徽章")
    icon(a, "badge-openhand-banner", (cx-191, 137, 382, 98), "开明牌时牌桌上方的成品明牌徽章")
    message(a, "葫芦长者公开手牌 · 7 张", (cx-222, 236, 444, 57), "牌面向本桌全部玩家公开", 30)
    a.solid((cx-276, 304, 552, 161), (18, 61, 50, 238), 26)
    card_row(a, reveal, cx, 329, (82, 111), 65, "葫芦长者主动公开的规范牌面", hand=True)
    action_row(a, "出牌", no_pass=True, seconds=12)
    hand(a, own)


def redouble(a):
    cx = a.width/2
    current, factor = 4, 2
    own = CLASSIC_HAND+("diamonds-6", "diamonds-9", "hearts-10")
    table_base(a, "地主反加倍", 100, current)
    seat(a, "left", "桃花女修", "农民", 17)
    seat(a, "right", "葫芦长者", "农民", 17)
    own_seat(a, "地主", len(own))
    bottom_cards(a, ("diamonds-6", "diamonds-9", "hearts-10"))

    a.solid((cx-278, 269, 556, 194), (15, 57, 47, 248), 29)
    icon(a, "icon-redouble-counter", (cx-258, 290, 120, 119), "可触发反加倍提示图标")
    a.label("农民已加倍", (cx-128, 283, 370, 48), 35, "反加倍前置条件", color=IVORY, font="title")
    a.label(f"当前 ×{current}  ·  确认后 ×{current*factor}", (cx-132, 339, 383, 52),
            30, "确认前与确认后的独立倍率文案", color=GOLD)
    a.label("由地主选择是否反加倍", (cx-124, 403, 371, 38), 25, "反加倍当前操作权属地主", color=IVORY)

    a.solid((cx-290, 500, 104, 55), DARK, 23)
    icon(a, "timer", (cx-286, 505, 43, 44), "反加倍剩余时间图标")
    a.label("09", (cx-238, 505, 43, 43), 25, "反加倍剩余秒数", color=GOLD)
    a.button("不反加倍", (cx-173, 495, 167, 64), "维持现有倍率", kind="secondary")
    a.button("反加倍 ×2", (cx+13, 495, 228, 64), "确认农民加倍后的地主反加倍")
    hand(a, own, width=99)


CASES = [
    ("table-public-spectator", "2v2 实时观战 · 仅公开出牌", spectator),
    ("table-open-hand-confirmed", "经典明牌 · 对手手牌公开", open_hand),
    ("table-landlord-redouble", "农民加倍后 · 地主反加倍", redouble),
]
