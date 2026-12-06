"""Art compositions for smart sorting and contiguous drag selection."""

from launch_art.table import (
    DARK, GOLD, IVORY, action_row, bottom_cards, card_row, hand,
    icon, message, own_seat, seat, table_base,
)


RANK_ORDER = ("3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2", "small", "big")
BOTTOM_CARDS = ("diamonds-A", "clubs-J", "hearts-3")
STRAIGHT_HAND = (
    "joker-big", "spades-2", "clubs-A", "spades-K", "hearts-Q", "diamonds-J",
    "clubs-10", "hearts-9", "spades-8", "diamonds-7", "clubs-6", "hearts-5",
    "spades-4", "clubs-4", "diamonds-3",
)
PAIRS_HAND = (
    "joker-big", "spades-2", "clubs-A", "spades-K", "hearts-Q", "diamonds-J",
    "clubs-10", "hearts-8", "clubs-8", "spades-7", "diamonds-7", "hearts-6",
    "clubs-6", "hearts-5", "diamonds-3",
)


def rank(card):
    return RANK_ORDER.index(card.rpartition("-")[2])


def describe_selection(cards, selection, group_size):
    chosen = cards[selection]
    ranks = tuple(rank(card) for card in chosen)
    group_ranks = ranks[::group_size]
    legal_length = len(chosen) >= (5 if group_size == 1 else 6)
    complete_groups = len(chosen) % group_size == 0 and all(
        ranks[i : i + group_size] == (ranks[i],) * group_size
        for i in range(0, len(ranks), group_size)
    )
    contiguous = all(first - second == 1 for first, second in zip(group_ranks, group_ranks[1:]))
    if not (legal_length and complete_groups and contiguous and max(ranks) < RANK_ORDER.index("2")):
        raise ValueError("Drag selection must form a legal straight or consecutive pairs")
    return chosen


def sorting_table(art, cards, *, by_combination):
    if len(cards) != len(set(cards)) or set(cards) & set(BOTTOM_CARDS):
        raise ValueError("Table example must use distinct physical cards")
    if tuple(sorted(cards, key=rank, reverse=True)) != cards:
        raise ValueError("Example hand must preserve descending rank within its visible groups")
    table_base(art, "智能理牌", 100, 2)
    seat(art, "left", "桃花女修", "农民", 12)
    seat(art, "right", "葫芦长者", "地主", 14)
    own_seat(art, "农民", len(cards))
    bottom_cards(art, BOTTOM_CARDS)

    mode, key = ("按牌型排序", "icon-sort-combo") if by_combination else ("按点数排序", "icon-sort-rank")
    x = art.width - 357
    art.guard("智能理牌切换按钮", (x, 135, 298, 64))
    art.solid((x, 135, 298, 64), (20, 58, 46, 235), 27)
    icon(art, key, (x + 17, 144, 49, 47), f"智能理牌当前模式 · {mode}")
    art.label(mode, (x + 75, 141, 181, 50), 26, "智能理牌当前模式文案", color=IVORY)


def sort_ready(art):
    cx = art.width / 2
    sorting_table(art, STRAIGHT_HAND, by_combination=False)
    message(art, "轮到你领出", (cx - 175, 276, 350, 61), "新一轮由本方领出", 35)
    message(art, "点选或拖动选择手牌", (cx - 208, 384, 416, 49), "尚未选牌提示", 28)
    art.solid((cx - 314, 499, 102, 50), DARK, 23)
    icon(art, "timer", (cx - 311, 502, 43, 43), "当前回合计时器")
    art.label("15", (cx - 265, 502, 42, 44), 25, "回合剩余 15 秒", color=GOLD)
    art.button("不出", (cx - 195, 495, 132, 59), "首攻禁止不出", kind="disabled")
    art.button("提示", (cx - 49, 495, 136, 59), "查看可出牌型", kind="secondary")
    art.button("出牌", (cx + 102, 495, 172, 59), "尚未选择手牌，出牌不可用", kind="disabled")
    hand(art, STRAIGHT_HAND, prefix="按点数排序的未选手牌")


def drag_guide(art, cards, lifted):
    prefix = "拖选后的本方手牌"
    hand(art, cards, picked=lifted, prefix=prefix)
    edge_layers = {
        layer.get("purpose"): layer["rect"]
        for layer in art.layers if layer.get("file") in art.index["cards"].values()
    }
    start, end = lifted[0], lifted[-1]
    first = edge_layers[f"{prefix}第{start + 1}张 {cards[start]}"]
    last = edge_layers[f"{prefix}第{end + 1}张 {cards[end]}"]
    start_x, end_x = first[0] + 13, last[0] + 13
    art.guard("连续拖选起点和终点", (start_x - 6, 766, end_x - start_x + 12, 12))
    art.solid((start_x, 770, end_x - start_x, 4), (247, 201, 121, 216), 2)
    art.layers[-1]["purpose"] = "手牌连续拖选轨迹"
    for x, endpoint in ((start_x, "起点"), (end_x, "终点")):
        art.solid((x - 5, 767, 10, 10), (255, 229, 158, 245), 5)
        art.layers[-1]["purpose"] = f"手牌拖选轨迹{endpoint}"


def show_drag(art, cards, selection, *, pairs):
    cx = art.width / 2
    picked = tuple(range(*selection.indices(len(cards))))
    selected = describe_selection(cards, selection, group_size=2 if pairs else 1)
    sorting_table(art, cards, by_combination=pairs)
    result = "成连对" if pairs else "成顺"
    description = "三组连对 · 已选 6 张" if pairs else "五张顺子 · 已选 5 张"
    message(art, result, (cx - 140, 277, 280, 56), f"智能拖选识别为{result}", 37, "icon-sort-combo")
    card_row(art, selected, cx, 344, (75, 101), 78, f"拖选后的{result}预览")
    message(art, description, (cx - 168, 447, 336, 41), "合法牌型和所选牌数", 25)
    action_row(art, "出牌", no_pass=True, seconds=12)
    drag_guide(art, cards, picked)


def straight(art):
    show_drag(art, STRAIGHT_HAND, slice(7, 12), pairs=False)


def consecutive_pairs(art):
    show_drag(art, PAIRS_HAND, slice(7, 13), pairs=True)


CASES = [
    ("table-sort-by-rank", "智能理牌 · 按点数排序", sort_ready),
    ("table-drag-straight", "智能拖选 · 成顺", straight),
    ("table-drag-consecutive-pairs", "智能拖选 · 成连对", consecutive_pairs),
]
