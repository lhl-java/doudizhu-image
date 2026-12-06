"""Authored follow-through visuals for the shipped wildcard, swap and four-player modes."""

from collections import Counter

from launch_art.table import (
    CLASSIC_HAND, DARK, FOUR_BOTTOM, FOUR_HAND, GOLD, IVORY, LAIZI_HAND,
    action_row, bottom_cards, card_row, hand, icon, message, own_seat, seat, table_base,
)


SWAP_OUT = CLASSIC_HAND[-3:]
SWAP_IN = ("diamonds-10", "clubs-9", "diamonds-3")
RANKS = ("3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2", "small", "big")
FOUR_JOKERS = ("joker-big", "joker-big", "joker-small", "joker-small")
SINGLE_WILD_CARD = "diamonds-7"


def single_wildcard(a):
    cx = a.width / 2
    rank = SINGLE_WILD_CARD.rpartition("-")[2]
    if rank not in RANKS[:-2] or SINGLE_WILD_CARD in LAIZI_HAND:
        raise ValueError("单癞选牌须用 3–2 的独立实体牌，大小王不得作为癞子")
    table_base(a, "仙符单癞子", 100, 2)
    seat(a, "left", "桃花女修", "农民", 15)
    seat(a, "right", "葫芦长者", "地主", 16)
    own_seat(a, "农民", len(LAIZI_HAND))
    a.solid((cx-312, 171, 624, 129), DARK, 25)
    icon(a, "icon-mode-laizi", (cx-283, 198, 78, 79), "仙符单癞子玩法图标")
    card_row(a, (SINGLE_WILD_CARD,), cx-139, 181, (75, 106), 75, "本局公开翻出的单癞牌")
    a.label(f"本局癞子 · {rank}", (cx-58, 187, 308, 54), 34, "单一百搭点数", color=GOLD, font="title")
    a.label("同点数为百搭 · 大小王不作癞子", (cx-77, 244, 346, 38), 22, "单癞子适用范围", color=IVORY)
    message(a, "桃花女修 · 对 10", (cx-153, 316, 306, 45), "公开上一手牌型", 26)
    card_row(a, ("hearts-10", "spades-10"), cx, 373, (80, 104), 85, "公开上一手对子")
    action_row(a, "出牌", seconds=14)
    hand(a, LAIZI_HAND, laizi_ranks=(rank,))


def exchange_table(a):
    table_base(a, "疯狂换三张", 100, 1)
    seat(a, "left", "桃花女修", "待叫分", 17)
    seat(a, "right", "葫芦长者", "待叫分", 17)
    own_seat(a, "待叫分", 17)


def swap_waiting(a):
    cx = a.width / 2
    exchange_table(a)
    message(a, "已确认换牌", (cx-209, 206, 418, 63), "本方换牌确认状态", 38, "icon-mode-swap-three")
    a.solid((cx-251, 287, 502, 166), (21, 69, 58, 240), 27)
    for i in range(len(SWAP_OUT)):
        x = cx-119+i*82
        icon(a, "card-back-cny", (x, 306, 72, 98), f"确认后仅展示第 {i+1} 张交换背面")
    a.label("顺时针交换 · 送给左座", (cx-209, 411, 418, 37), 26, "已提交三张牌的去向",
            color=IVORY, font="title")
    message(a, "已确认", (95, 495, 132, 44), "左座已确认 · 不展示所选点数", 22, "check")
    message(a, "选择中", (a.width-228, 495, 132, 44), "右座仍在选择 · 不展示所选点数", 22, "timer")
    message(a, "等待其他玩家", (cx-160, 477, 320, 60), "等待提示 · 禁止重复确认", 31, "timer")
    hand(a, CLASSIC_HAND, prefix="等待交换完成前的本方手牌")


def swap_received(a):
    cx = a.width / 2
    exchange_table(a)
    after = tuple(sorted(CLASSIC_HAND[:-3]+SWAP_IN, key=lambda card: -RANKS.index(card.rpartition("-")[2])))
    if len(after) != 17 or len(set(after)) != 17 or Counter(after)-Counter(CLASSIC_HAND) != Counter(SWAP_IN):
        raise ValueError("换牌前后须各持 17 张，且只有收到的三张进入本方手牌")
    message(a, "换牌完成", (cx-209, 202, 418, 64), "交换成功反馈", 39, "icon-mode-swap-three")
    a.solid((cx-252, 286, 504, 190), DARK, 28)
    a.label("从右座收到 3 张 · 仅你可见", (cx-216, 301, 432, 47), 29, "收牌来源与私密范围", color=IVORY)
    card_row(a, SWAP_IN, cx, 355, (77, 108), 87, "仅本方可见的三张新收手牌")
    message(a, "接下来 · 叫地主", (cx-168, 489, 336, 54), "换牌后的下一阶段", 30)
    hand(a, after, picked=tuple(i for i, card in enumerate(after) if card in SWAP_IN),
         prefix="换牌完成后的本方手牌")


def four_jokers(a):
    cx = a.width / 2
    before_factor, bomb_factor = 2, 4
    remaining = list(FOUR_HAND[0] + FOUR_HAND[1])
    for joker in FOUR_JOKERS:
        remaining.remove(joker)
    if len(remaining) != 29 or any(key.startswith("joker") for key in remaining) or max(Counter(remaining).values()) > 2:
        raise ValueError("四王打出后，地主自 33 张减少到 29 张且不再持有王")
    table_base(a, "四人两副牌", 100, before_factor*bomb_factor)
    seat(a, "left", "桃花女修", "农民", 25)
    seat(a, "right", "庆典道童", "农民", 25)
    seat(a, "across", "葫芦长者", "农民", 25, offset=-382)
    own_seat(a, "地主", len(remaining))
    bottom_cards(a, FOUR_BOTTOM)
    a.solid((cx-270, 267, 540, 246), (16, 48, 42, 232), 40)
    rocket = next(row["file"] for row in a.index["fx"] if row["id"] == "rocket-trail")
    a.sprite(rocket, (cx-246, 287, 138, 174), "四王打出时 · 左侧原生王炸光效")
    a.sprite(rocket, (cx+108, 287, 138, 174), "四王打出时 · 右侧原生王炸光效")
    a.label("四王天王炸", (cx-166, 278, 332, 58), 42, "已打出的四王天王牌型", color=GOLD, font="title")
    card_row(a, FOUR_JOKERS, cx, 344, (79, 106), 88, "本次公开打出的四张王")
    a.label(f"本次 ×{bomb_factor}  ·  总倍数 ×{before_factor*bomb_factor}",
            (cx-194, 457, 388, 43), 26, "本次四王倍率和结算总倍数", color=IVORY)
    hand(a, remaining[:15], y=545, height=103, width=79, prefix="四王打出后地主上排余牌")
    hand(a, remaining[15:], y=663, height=103, width=79, prefix="四王打出后地主下排余牌")


CASES = [
    ("table-single-wildcard", "仙符单癞子 · 公开翻牌与本方角标", single_wildcard),
    ("table-swap-waiting", "疯狂换三张 · 确认后等待", swap_waiting),
    ("table-swap-received", "疯狂换三张 · 私密收牌", swap_received),
    ("table-four-jokers-played", "四人两副牌 · 四王天王炸已打出", four_jokers),
]
