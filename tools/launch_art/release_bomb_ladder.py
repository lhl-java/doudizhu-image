"""Four-player bomb tiers and the capped classic settlement sheet."""

from collections import Counter
from functools import partial
from pathlib import Path

from launch_art.collections import panel_base
from launch_art.full_table import score_row
from launch_art.release_results import card_order
from launch_art.table import (
    DARK, GOLD, IVORY, bottom_cards, card_row, hand, icon, message, own_seat, player, seat, table_base,
)


# server-ddz/internal/rules/two_deck.go and internal/table/manager.go:HandlePlayCards.
TIERS = {4: ("四炸", 2), 5: ("五炸", 2), 6: ("六炸", 3), 7: ("七炸", 4), 8: ("八炸核爆", 4)}
EIGHTS = tuple(f"{suit}-8" for suit in ("spades", "hearts", "clubs", "diamonds"))
BOTTOM = ("diamonds-3", "hearts-4", "clubs-5", "spades-6", "clubs-9", "diamonds-J", "hearts-Q", "spades-A")
CAP_BOTTOM = ("joker-small", "diamonds-5", "clubs-9")
CAP_BOMB = ("spades-K", "hearts-K", "clubs-K", "diamonds-K")
FOUR_PLAYER_BASE, CLASSIC_BASE, CLASSIC_CAP = 500, 100, 64
PUBLIC_BOMB = "本次公开炸弹"
TOTAL = "当前牌桌动态倍数"


def bomb_faces(length):
    return tuple(sorted((EIGHTS + EIGHTS)[:length], key=card_order))


def four_player_hand(deck, played):
    known = Counter(played + BOTTOM)
    # The bottom is part of the landlord's initial 33 cards. Exclude further eights
    # so the example demonstrates exactly the tier shown in the feedback.
    required = 33 - len(played)
    remaining = list(BOTTOM)
    for card in deck:
        if card not in EIGHTS and not known[card] and not card.startswith("joker"):
            remaining.append(card)
        if len(remaining) == required:
            break
    assert len(remaining) == required and max(Counter(played + tuple(remaining)).values()) <= 2
    return sorted(remaining, key=card_order)


def bomb_art(a, cards, label, detail):
    cx = a.width / 2
    a.solid((cx-340, 252, 680, 252), DARK, 30)
    fx = next(row["file"] for row in a.index["fx"] if row["id"] == "bomb-burst")
    a.sprite(fx, (cx-247, 260, 494, 217), "四至八炸共用既有炸弹光效")
    message(a, label, (cx-228, 264, 456, 56), "实际牌型和本次倍率", 37)
    card_row(a, cards, cx, 333, (70, 99), min(82, 536 // (len(cards)-1)), PUBLIC_BOMB, hand=True)
    a.label(detail, (cx-297, 450, 594, 36), 26, "炸弹触发前后总倍数", color=GOLD)


def four_player_bomb(a, tier):
    label, factor = TIERS[tier]
    cards = bomb_faces(tier)
    remaining = four_player_hand(a.index["cards"], cards)
    table_base(a, "四人两副牌", FOUR_PLAYER_BASE, 2 * factor)
    seat(a, "left", "桃花女修", "农民", 25)
    seat(a, "right", "庆典道童", "农民", 25)
    seat(a, "across", "葫芦长者", "农民", 25, offset=-382)
    own_seat(a, "地主", len(remaining))
    bottom_cards(a, BOTTOM)
    bomb_art(a, cards, f"{label} ×{factor}", f"总倍数 ×2 → ×{2 * factor}")
    line = (len(remaining)+1) // 2
    hand(a, remaining[:line], y=545, height=103, width=79, prefix="炸弹打出后地主上排余牌")
    hand(a, remaining[line:], y=663, height=103, width=79, prefix="炸弹打出后地主下排余牌")


def cap_play(a):
    cx = a.width/2
    remaining = tuple(sorted(("joker-small", "spades-A", "diamonds-A", "hearts-Q", "diamonds-J", "clubs-9",
                              "clubs-7", "diamonds-5", "spades-4", "spades-3"), key=card_order))
    assert set(CAP_BOTTOM) <= set(remaining) and set(CAP_BOMB).isdisjoint(remaining)
    table_base(a, "青云新手场", CLASSIC_BASE, CLASSIC_CAP)
    seat(a, "left", "桃花女修", "农民", 5)
    seat(a, "right", "葫芦长者", "农民", 7)
    own_seat(a, "地主", len(remaining))
    bottom_cards(a, CAP_BOTTOM)
    bomb_art(a, CAP_BOMB, "炸弹 ×2", "原倍数 ×48 ×2 · 按场次封顶计 ×64")
    message(a, "已触达青云新手场封顶", (cx-213, 510, 426, 48), "封顶反馈", 26)
    hand(a, remaining, prefix="触发封顶后地主余牌")


def cap_result(a):
    panel_base(a, "单局结算", "新手场倍率封顶")
    left = a.width*.12
    width = a.width*.76
    x = left+width*.31
    content = width*.69
    player(a, "玉绿道童", (left, 267, width*.28, 291), "地主本方失败造型", pose="lose")
    a.label("农民获胜", (left, 565, width*.28, 51), 33, "本局获胜方", font="title")
    a.label("青云新手场 · 底分 100", (x+8, 200, content-20, 46), 29, "实际场次与底分", font="title", align="left")
    a.label("终局 ×64 · 已触本场封顶", (x+8, 246, content-20, 44), 27, "正式封顶的结算倍数", align="left")
    unit = CLASSIC_BASE * CLASSIC_CAP
    for i, (name, delta) in enumerate((("玉绿道童", -unit*2), ("桃花女修", unit), ("葫芦长者", unit))):
        score_row(a, x, 301+i*76, content, name, "地主" if i == 0 else "农民", f"{delta:+,}", self_row=i == 0)
    icon(a, "icon-cny-treasure-bowl", (x+10, 538, 47, 48), "聚宝盆彩金图标")
    a.label("聚宝盆 400 铜钱 · 两名农民各另得 200", (x+64, 539, content-68, 45), 23, "独立于零和分数的彩金", align="left")
    a.button("返回大厅", (x, 617, (content-16)/2, 65), "离开结算", kind="secondary")
    a.button("再来一局", (x+(content+16)/2, 617, (content-16)/2, 65), "返回同场匹配")


def verify_published(row, record):
    case = row["case"]
    labels = {item["purpose"]: item["text"] for item in record["typesetText"]}
    if case == "table-multiplier-capped-result":
        assert labels["正式封顶的结算倍数"].startswith("终局 ×64")
        assert {"-12,800", "+6,400"} <= set(labels.values())
        return
    is_classic_cap = case == "table-multiplier-cap-bomb"
    expected = CAP_BOMB if is_classic_cap else bomb_faces(int(case.rsplit("-", 1)[1]))
    shown = tuple(Path(layer["file"]).stem for layer in record["assetGeometries"]
                  if layer.get("purpose", "").startswith(PUBLIC_BOMB))
    assert shown == expected and len(shown) == len(expected), case
    actual_factor = CLASSIC_CAP if is_classic_cap else 2 * TIERS[len(expected)][1]
    assert labels[TOTAL] == f"×{actual_factor}", case
    assert any(layer.get("file") == "assets/fx/bomb-burst.png" for layer in record["assetGeometries"]), case


CASES = [(f"table-four-player-bomb-{tier}", f"四人两副牌 · {label} ×{factor}", partial(four_player_bomb, tier=tier))
         for tier, (label, factor) in TIERS.items()] + [
    ("table-multiplier-cap-bomb", "青云新手场 · 炸弹触发倍率封顶", cap_play),
    ("table-multiplier-capped-result", "青云新手场 · 按封顶倍率结算", cap_result),
]
