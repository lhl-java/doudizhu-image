"""Native table states for tiered open hands and the caller's final re-grab."""

from launch_art.table import (
    CLASSIC_HAND, DARK, GOLD, IVORY, bottom_cards, card_row, hand, icon,
    message, own_seat, player, seat, table_base,
)


OPEN_HAND = (
    "joker-small", "clubs-2", "spades-A", "clubs-K", "diamonds-K", "spades-Q",
    "hearts-Q", "clubs-Q", "spades-J", "hearts-J", "hearts-10", "spades-9",
    "diamonds-8", "clubs-7", "diamonds-6", "hearts-4", "spades-3",
)
PLAIN_BOTTOM = ("hearts-Q", "spades-7", "diamonds-3")
RANK_ORDER = "3 4 5 6 7 8 9 10 J Q K A 2 small big".split()


def openhand_status(a, status):
    cx = a.width / 2
    a.solid((cx-185, 133, 370, 53), DARK, 24)
    icon(a, "badge-openhand-small", (cx-180, 138, 72, 42), "分级明牌状态图标")
    a.label(status, (cx-99, 141, 268, 36), 27, "分级明牌独立状态文字", color=IVORY)
    a.guard("分级明牌状态牌", (cx-185, 133, 370, 53))


def seat_pending(a, side, name, status):
    x = 58 if side == "left" else a.width-267
    player(a, name, (x+7, 213, 195, 218), f"{side}座位角色全身立绘")
    a.solid((x, 411, 208, 75), DARK, 24)
    a.label(name, (x+17, 417, 174, 30), 24, f"{side}座位角色名", color=IVORY)
    a.label(status, (x+14, 450, 180, 27), 22, f"{side}座位公开状态", color=GOLD)


def own_pending(a, status):
    a.solid((53, 598, 187, 164), DARK, 24)
    a.sprite(a.index["skins"]["portrait-selected"], (111, 603, 72, 79), "本方等待位选中头像外框")
    player(a, "玉绿道童", (116, 605, 62, 70), "本方玉绿道童头像", "portrait")
    a.label("玉绿道童", (65, 692, 163, 27), 24, "本方座位角色名", color=IVORY)
    a.label(status, (61, 724, 171, 28), 21, "本方座位公开状态", color=GOLD)


def openhand_start_armed(a):
    cx = a.width / 2
    table_base(a, "经典 · 等待开局", 100, 1)
    seat_pending(a, "left", "桃花女修", "已准备")
    seat_pending(a, "right", "葫芦长者", "未准备")
    own_pending(a, "已预约明牌")
    openhand_status(a, "明牌开始 ×5")
    a.solid((cx-298, 255, 596, 197), DARK, 29)
    icon(a, "badge-openhand-banner", (cx-90, 264, 180, 63), "预约成功使用的既有明牌图章")
    a.label("已预约明牌开始", (cx-243, 331, 486, 46), 34, "预约已经成功", color=IVORY, font="title")
    a.label("发牌后公开你的手牌，并应用 ×5", (cx-273, 393, 546, 40), 26,
            "发牌前还没有公开手牌或应用倍数", color=GOLD)
    a.button("已预约", (cx-180, 494, 166, 64), "已预约不可重复操作", kind="disabled")
    a.button("准备", (cx+14, 494, 166, 64), "等待其他牌手前的准备操作")


def _early_open(a, x5):
    cx = a.width / 2
    multiplier = 5 if x5 else 3
    table_base(a, "经典 · 发牌叫分", 100, multiplier)
    seat_pending(a, "left", "桃花女修", "17 张 · 待叫分")
    seat_pending(a, "right", "葫芦长者", "17 张 · 已明牌")
    own_pending(a, "17 张 · 轮到你")
    openhand_status(a, "明牌开始 ×5" if x5 else "明牌抢攻 ×3")
    for i in range(3):
        icon(a, "card-back-cny", (cx-66+i*46, 193, 40, 56), f"尚未确定地主的第 {i+1} 张底牌牌背")
    a.solid((cx-367, 264, 734, 190), DARK, 27)
    a.label("葫芦长者公开全部 17 张手牌", (cx-310, 282, 620, 46), 30,
            "明牌后公开整手牌给牌桌玩家", color=IVORY, font="title")
    if len(OPEN_HAND) != 17 or len(set(OPEN_HAND)) != 17 or set(CLASSIC_HAND) & set(OPEN_HAND):
        raise ValueError("发牌后本人手牌和公开手牌必须各自完整且互不重复")
    card_row(a, OPEN_HAND, cx, 352, (62, 85), 39, "葫芦长者已公开手牌", hand=True)
    for label, shift, primary in (("不叫", -319, False), ("1 分", -153, False), ("2 分", 13, False), ("3 分", 179, True)):
        a.button(label, (cx+shift, 494, 140, 65), f"明牌提示不占用叫分操作 · {label}",
                 kind="primary" if primary else "secondary")
    hand(a, CLASSIC_HAND)


def openhand_start_dealt(a):
    _early_open(a, True)


def openhand_bid(a):
    _early_open(a, False)


def regrab_choice(a):
    cx = a.width / 2
    table_base(a, "欢乐抢地主", 200, 2)
    seat_pending(a, "left", "桃花女修", "已抢地主")
    seat_pending(a, "right", "葫芦长者", "不抢地主")
    own_pending(a, "原叫主 · 待反抢")
    for i in range(3):
        icon(a, "card-back-cny", (cx-94+i*65, 165, 58, 81), f"反抢前第 {i+1} 张未公开底牌")
    message(a, "原叫主终局反抢", (cx-203, 271, 406, 65), "终局只由原叫主最后决定", 38, "icon-mode-grab")
    message(a, "当前 ×2 · 反抢后 ×4", (cx-174, 369, 348, 54), "乘算本次反抢倍数", 28)
    a.button("不反抢", (cx-197, 490, 178, 67), "原叫主拒绝最后一次抢地主", kind="secondary")
    a.button("反抢地主", (cx+17, 490, 182, 67), "原叫主确认最后一次抢地主")
    hand(a, CLASSIC_HAND)


def regrab_confirmed(a):
    cx = a.width / 2
    table_base(a, "欢乐抢地主", 200, 4)
    keys = CLASSIC_HAND + PLAIN_BOTTOM
    if len(set(keys)) != 20:
        raise ValueError("底牌归入地主后必须显示不重复的二十张牌")
    keys = tuple(sorted(keys, key=lambda key: RANK_ORDER.index(key.rsplit("-", 1)[1]), reverse=True))
    seat(a, "left", "桃花女修", "农民", 17)
    seat(a, "right", "葫芦长者", "农民", 17)
    own_seat(a, "地主", len(keys))
    bottom_cards(a, PLAIN_BOTTOM)
    a.solid((cx-270, 268, 540, 177), DARK, 27)
    emblem = "assets/ui/cards-source/landlord.png"
    a.sprite(emblem, (cx-95, 277, 190, 60), "反抢胜出后的地主身份牌")
    a.label("原叫主反抢成功", (cx-225, 338, 450, 42), 34, "反抢已经完成", color=IVORY, font="title")
    a.label("玉绿道童成为地主 · 当前 ×4", (cx-233, 397, 466, 32), 24,
            "确认后的地主身份和倍数", color=GOLD)
    a.button("不加倍", (cx-175, 490, 157, 67), "地主确认后选择不加倍", kind="secondary")
    a.button("加倍", (cx+17, 490, 157, 67), "地主确认后进入加倍操作")
    hand(a, keys, width=99)


# Fixed seed 2026 from the production NewNoShuffleDeck packet deal. Seat 0 is landlord.
NO_SHUFFLE_INITIAL = (
    "spades-K", "hearts-K", "clubs-K", "diamonds-K", "diamonds-10", "spades-9",
    "diamonds-9", "hearts-8", "clubs-8", "diamonds-8", "spades-6", "clubs-6",
    "spades-5", "hearts-5", "clubs-5", "diamonds-5", "hearts-4",
)
NO_SHUFFLE_BOTTOM = ("spades-10", "diamonds-6", "spades-4")
SUIT_ORDER = ("spades", "hearts", "clubs", "diamonds")


def no_shuffle_landlord(a):
    cx = a.width / 2
    opened = NO_SHUFFLE_INITIAL[:4]
    remaining = tuple(sorted(NO_SHUFFLE_INITIAL[4:] + NO_SHUFFLE_BOTTOM,
                             key=lambda key: (-RANK_ORDER.index(key.split("-")[1]),
                                              SUIT_ORDER.index(key.split("-")[0]))))
    if len(remaining) != 16 or len(set(remaining + opened)) != 20:
        raise ValueError("天劫场地主的 20 张牌打出四张 K 后应余 16 张")
    table_base(a, "天劫不洗牌", 300, 4)
    seat(a, "left", "桃花女修", "农民", 17)
    seat(a, "right", "葫芦长者", "农民", 17)
    own_seat(a, "地主", len(remaining))
    bottom_cards(a, NO_SHUFFLE_BOTTOM)

    a.solid((a.width-313, 118, 246, 45), DARK, 20)
    a.label("场次封顶 ×2048", (a.width-305, 123, 230, 34), 23, "天劫场倍数上限", color=GOLD)
    a.solid((cx-280, 254, 560, 218), DARK, 29)
    icon(a, "icon-mode-noshuffle", (cx-255, 267, 75, 77), "天劫不洗牌玩法图标")
    burst = next(row["file"] for row in a.index["fx"] if row["id"] == "bomb-burst")
    a.sprite(burst, (cx-151, 270, 302, 159), "现有炸弹冲击特效在公开牌面后")
    a.label("地主打出四张 K", (cx-164, 268, 328, 44), 29, "天劫场地主公开炸弹", color=IVORY)
    card_row(a, opened, cx, 323, (66, 88), 77, "天劫场已打出的炸弹")
    a.label("炸弹 ×2 · 总倍数 ×2 → ×4", (cx-238, 425, 476, 33), 24,
            "本次炸弹前后倍数", color=GOLD)
    message(a, "轮到桃花女修", (cx-158, 490, 316, 56), "地主出牌后下一座可操作", 28, "timer")
    hand(a, remaining, width=99, prefix="打出四张 K 后地主余牌")

CASES = [
    ("table-openhand-start-armed", "等待开局 · 明牌开始 ×5 已预约", openhand_start_armed),
    ("table-openhand-start-dealt", "发牌后 · 预约明牌已经公开 ×5", openhand_start_dealt),
    ("table-openhand-bid", "叫分阶段 · 明牌抢攻 ×3", openhand_bid),
    ("table-landlord-regrab-choice", "欢乐抢地主 · 原叫主终局反抢", regrab_choice),
    ("table-landlord-regrab-confirmed", "欢乐抢地主 · 反抢成功与地主确认", regrab_confirmed),
    ("table-no-shuffle-landlord", "天劫不洗牌 · 地主四张 K 炸弹与场次倍率", no_shuffle_landlord),
]
