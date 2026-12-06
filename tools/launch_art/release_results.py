"""Complete launch settlement layouts for confirmed non-classic modes."""
from collections import Counter
from functools import partial

from launch_art.collections import panel_base
from launch_art.table import (
    CLASSIC_HAND, FOUR_HAND, GOLD, IVORY, bottom_cards, hand, message, own_seat, seat, table_base,
)

GREEN = "#21483a"
RED = "#923e2a"


def outcome(a, title, summary, right_title, art, rows, follow_up):
    panel_base(a,title,title)
    w=a.width
    left=round(w*.121)
    right=round(w*.875)
    column=round(w*.29)
    a.patch(a.index["skins"]["item-normal"],(left,204,column,387),"胜负身份纸绢卡")
    file=a.index["icons"][art]
    a.sprite(file,(left+column/2-91,232,182,178),"结算规则图形 "+art)
    a.label(summary[0],(left+23,434,column-46,53),36,"本桌胜负状态",font="title")
    a.label(summary[1],(left+23,492,column-46,56),25,"当前结算倍率与判胜原因")
    x=left+column+27
    width=right-x
    a.label(right_title,(x+21,202,width-42,48),31,"分数说明",font="title",align="left")
    for i,(who,identity,icon,total) in enumerate(rows):
        y=259+i*76
        frame="list-row-selected" if i==0 else "list-row-normal"
        a.patch(a.index["skins"][frame],(x,y,width,66),who+"结算底栏")
        a.sprite(icon,(x+35,y+7,55,52),who+"对局身份图标")
        a.label(who,(x+100,y+7,width*.35-94,51),25,who+"昵称",align="left")
        a.label(identity,(x+width*.37,y+7,width*.29,51),23,who+"本局身份")
        a.label(f"{total:+,}",(x+width*.71,y+7,width*.21,51),26,who+"铜钱变化",
                color=RED if total<0 else GREEN)
    a.button("返回大厅",(x,621,(width-17)/2,65),"本局结算后返回大厅",kind="secondary")
    a.button(follow_up,(x+(width+17)/2,621,(width-17)/2,65),"本局结算后继续对局")


def two_player_win(a):
    farmer="assets/ui/cards-source/farmer.png"
    landlord="assets/ui/cards-source/landlord.png"
    outcome(a,"二人极速结算",("农民胜","剩 2 张 · 让牌数 2"),"二人对局 · 底分 100 × 4","icon-mode-two-player",
            (("玉绿道童","农民",farmer,400),("葫芦长者","地主",landlord,-400)),"再来一局")


def team_double(a):
    blue=a.index["icons"]["badge-team-qinglong"]
    red=a.index["icons"]["badge-team-zhuque"]
    outcome(a,"2v2 组队结算",("双游完胜","青龙两人先后出完 · ×2"),"两队结算 · 底分 100 × 2","badge-team-qinglong",
            (("玉绿道童","青龙队",blue,200),("桃花女修","朱雀队",red,-200),
             ("葫芦长者","青龙队",blue,200),("庆典道童","朱雀队",red,-200)),"继续组队")


def four_player_settlement(a):
    farmer="assets/ui/cards-source/farmer.png"
    landlord="assets/ui/cards-source/landlord.png"
    outcome(a,"四人两副牌结算",("地主获胜","四王天王炸 · ×4"),"底分 100 × 8 · 一名地主对三名农民","icon-mode-four-player",
            (("玉绿道童","地主",landlord,2400),("桃花女修","农民",farmer,-800),
             ("葫芦长者","农民",farmer,-800),("庆典道童","农民",farmer,-800)),"再来一局")


CARD_RANKS = ("3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2", "small", "big")
CARD_SUITS = ("spades", "hearts", "clubs", "diamonds", "joker")

# Source of outcome conditions and badge copy: server-ddz/internal/rules/two_deck.go, EvaluateBottomBonus.
BOTTOM_OUTCOMES = (
    ("bottom-dual-joker-fortune", "经典底牌奇缘 · 双王", "双王底牌 ×4", 4,
     ("joker-small", "joker-big", "spades-3")),
    ("bottom-trips-fortune", "经典底牌奇缘 · 豹子", "豹子底牌 ×4", 4,
     ("spades-7", "hearts-7", "clubs-7")),
    ("bottom-flush-fortune", "经典底牌奇缘 · 同花顺", "同花顺底牌 ×4", 4,
     ("diamonds-8", "diamonds-9", "diamonds-10")),
    ("bottom-same-suit-fortune", "经典底牌奇缘 · 同花", "同花底牌 ×3", 3,
     ("spades-3", "spades-7", "spades-K")),
    ("bottom-straight-fortune", "经典底牌奇缘 · 顺子", "顺子底牌 ×3", 3,
     ("spades-3", "hearts-4", "clubs-5")),
    ("bottom-single-joker-fortune", "经典底牌奇缘 · 单王", "单王底牌 ×2", 2,
     ("joker-big", "spades-3", "hearts-5")),
    ("bottom-three-no-bonus", "经典 · 普通底牌", "", 1,
     ("spades-3", "hearts-5", "diamonds-K")),
    ("bottom-four-heaven-jokers", "四人两副牌底牌奇缘 · 天降四王", "天降四王底牌 ×4", 4,
     ("joker-small", "joker-big", "joker-small", "joker-big", "spades-3", "hearts-4", "clubs-5", "diamonds-6")),
    ("bottom-four-three-jokers", "四人两副牌底牌奇缘 · 天赐三王", "天赐三王底牌 ×3", 3,
     ("joker-small", "joker-big", "joker-small", "spades-3", "hearts-4", "clubs-5", "diamonds-6", "spades-8")),
    ("bottom-four-hidden-bomb", "四人两副牌底牌奇缘 · 底牌藏炸", "底牌藏炸 ×2", 2,
     ("spades-7", "hearts-7", "clubs-7", "diamonds-7", "hearts-4", "clubs-5", "diamonds-6", "spades-8")),
    ("bottom-four-dual-joker", "四人两副牌底牌奇缘 · 双王", "双王底牌 ×2", 2,
     ("joker-small", "joker-big", "spades-3", "hearts-4", "clubs-5", "diamonds-6", "spades-8", "clubs-J")),
    ("bottom-four-no-bonus", "四人两副牌 · 普通底牌", "", 1,
     ("joker-big", "spades-3", "hearts-4", "clubs-5", "diamonds-6", "spades-8", "clubs-J", "hearts-Q")),
)


def card_order(card):
    suit, rank = card.split("-")
    return -CARD_RANKS.index(rank), CARD_SUITS.index(suit)


def revealed_landlord_hand(deck, bottom):
    two_decks = len(bottom) == 8
    deck_count = 2 if two_decks else 1
    hand_size = 33 if two_decks else 20
    occupied = Counter(bottom)
    if set(bottom) - deck.keys() or max(occupied.values()) > deck_count:
        raise ValueError("底牌包含重复的实体牌或超出牌组的牌面")
    pool = FOUR_HAND[0] + FOUR_HAND[1] if two_decks else CLASSIC_HAND
    # Keep the approved demo hand where possible, then fill any slot taken by a revealed bottom card.
    keys = list(bottom)
    for card in pool + tuple(deck) * deck_count:
        if occupied[card] < deck_count:
            occupied[card] += 1
            keys.append(card)
        if len(keys) == hand_size:
            return sorted(keys, key=card_order)
    raise ValueError("公开底牌后无法组成合法的地主手牌")


def bottom_fortune(a, badge, multiplier, bottom):
    cx = a.width / 2
    is_four = len(bottom) == 8
    score, called = (500, 2) if is_four else (100, 1)
    total = called * multiplier
    opponent_cards = 25 if is_four else 17
    keys = revealed_landlord_hand(a.index["cards"], bottom)
    table_base(a, "四人两副牌" if is_four else "经典斗地主", score, total)
    seat(a, "left", "桃花女修", "农民", opponent_cards)
    seat(a, "right", "庆典道童" if is_four else "葫芦长者", "农民", opponent_cards)
    if is_four:
        seat(a, "across", "葫芦长者", "农民", opponent_cards, offset=-382)
    own_seat(a, "地主", len(keys))
    bottom_cards(a, bottom)

    if badge:
        a.solid((cx-249, 284, 498, 147), (15, 47, 39, 236), 28)
        sparkle = next(row["file"] for row in a.index["fx"] if row["id"] == "reward-sparkle")
        a.sprite(sparkle, (cx-239, 293, 135, 129), "掀底牌奇缘的既有庆贺光效")
        a.sprite(a.index["icons"]["badge-cny-pot-claim"], (cx-213, 318, 85, 85), "底牌翻倍奖励标识")
        a.label(badge, (cx-106, 303, 323, 61), 39, "底牌奇缘与本次倍率", color=GOLD, font="title")
        a.label(f"总倍数 ×{called} → ×{total}", (cx-106, 366, 323, 43), 26,
                "叫分倍率与底牌结算后总倍数", color=IVORY)
    else:
        message(a, f"地主已定 · 倍数 ×{total}", (cx-202, 316, 404, 59),
                "普通底牌只显示常规阶段提示", 30)

    a.button("不加倍", (cx-230, 469, 135, 60), "跳过加倍", kind="secondary")
    a.button("加倍 ×2", (cx-81, 469, 143, 60), "加倍两倍")
    a.button("超级加倍 ×4", (cx+76, 469, 172, 60), "超级加倍四倍")
    if is_four:
        hand(a, keys[:17], y=545, height=103, width=79, prefix="地主上排手牌")
        hand(a, keys[17:], y=663, height=103, width=79, prefix="地主下排手牌")
    else:
        hand(a, keys, width=99)


CASES = [
    ("duel-yield-settlement","二人极速 · 让牌直接判定农民胜",two_player_win),
    ("team-double-clear-settlement","2v2 · 双游完胜结算",team_double),
    ("four-player-settlement","四人两副牌 · 三倍零和结算",four_player_settlement),
] + [(case, title, partial(bottom_fortune, badge=badge, multiplier=multiplier, bottom=bottom))
     for case, title, badge, multiplier, bottom in BOTTOM_OUTCOMES]
