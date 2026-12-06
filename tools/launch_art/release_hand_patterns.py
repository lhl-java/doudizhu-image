"""Public card layouts for the twelve ordinary hands and the two-joker rocket."""

from collections import Counter
from functools import partial

from launch_art.table import (
    CLASSIC_HAND, DARK, GOLD, IVORY, bottom_cards, card_row, hand,
    message, own_seat, seat, table_base,
)


RANKS = ("big", "small", "2", "A", "K", "Q", "J", "10", "9", "8", "7", "6", "5", "4", "3")
SUITS = ("spades", "hearts", "clubs", "diamonds")
DECK = ("joker-big", "joker-small") + tuple(
    f"{suit}-{rank}" for rank in RANKS[2:] for suit in SUITS
)
BOTTOM = ("spades-2", "diamonds-8", "clubs-3")
PUBLIC_CARDS = "地主实际公开打出的牌"
PUBLIC_NAME = "服务器确认的公开牌型"
COUNT_LABEL = "公开出牌张数"
MULTIPLIER_LABEL = "当前牌桌动态倍数"
EXAMPLES = (
    ("single", "单张", ("clubs-10",)),
    ("pair", "对子", ("spades-J", "clubs-J")),
    ("triple", "三张", ("hearts-Q", "clubs-Q", "diamonds-Q")),
    ("triple-single", "三带一", ("hearts-Q", "clubs-Q", "diamonds-Q", "hearts-8")),
    ("triple-pair", "三带二", ("hearts-Q", "clubs-Q", "diamonds-Q", "spades-5", "diamonds-5")),
    ("straight", "顺子", ("hearts-A", "diamonds-K", "spades-Q", "clubs-J", "hearts-10")),
    ("consecutive-pairs", "连对", (
        "spades-J", "clubs-J", "hearts-10", "diamonds-10", "spades-9", "clubs-9",
    )),
    ("airplane", "飞机", (
        "hearts-Q", "clubs-Q", "diamonds-Q", "spades-J", "hearts-J", "clubs-J",
    )),
    ("airplane-singles", "飞机带单", (
        "hearts-Q", "clubs-Q", "diamonds-Q", "spades-J", "hearts-J", "clubs-J",
        "diamonds-10", "hearts-7",
    )),
    ("airplane-pairs", "飞机带对", (
        "spades-K", "clubs-K", "diamonds-K", "hearts-Q", "clubs-Q", "diamonds-Q",
        "spades-J", "hearts-J", "clubs-J", "hearts-7", "diamonds-7", "spades-6",
        "clubs-6", "hearts-5", "diamonds-5",
    )),
    ("four-two-singles", "四带二", (
        "spades-Q", "hearts-Q", "clubs-Q", "diamonds-Q", "spades-9", "hearts-6",
    )),
    ("four-two-pairs", "四带两对", (
        "spades-Q", "hearts-Q", "clubs-Q", "diamonds-Q", "spades-9", "clubs-9",
        "hearts-6", "diamonds-6",
    )),
    ("rocket", "王炸！！", ("joker-big", "joker-small")),
)


def rank(card):
    return card.rpartition("-")[2]


def is_run(ranks):
    values = sorted(RANKS.index(value) for value in ranks)
    return all(value >= RANKS.index("A") for value in values) and all(
        second - first == 1 for first, second in zip(values, values[1:])
    )


def validate_example(pattern, cards):
    """Verify the visible physical cards and their pattern shape before painting."""
    if len(cards) != len(set(cards)) or set(cards) & set(BOTTOM) or set(cards).difference(DECK):
        raise ValueError(f"Invalid physical cards for {pattern}")
    groups = Counter(map(rank, cards))
    grouped = {size: [key for key, count in groups.items() if count == size] for size in (1, 2, 3, 4)}
    counts = tuple(len(grouped[size]) for size in grouped)
    # tuples contain the number of single, pair, triple, and four-card groups.
    shapes = {
        "single": (1, 0, 0, 0), "pair": (0, 1, 0, 0), "triple": (0, 0, 1, 0),
        "triple-single": (1, 0, 1, 0), "triple-pair": (0, 1, 1, 0),
        "straight": (5, 0, 0, 0), "consecutive-pairs": (0, 3, 0, 0),
        "airplane": (0, 0, 2, 0), "airplane-singles": (2, 0, 2, 0),
        "airplane-pairs": (0, 3, 3, 0), "four-two-singles": (2, 0, 0, 1),
        "four-two-pairs": (0, 2, 0, 1), "rocket": (2, 0, 0, 0),
    }
    run = {"straight": 1, "consecutive-pairs": 2, "airplane": 3, "airplane-singles": 3, "airplane-pairs": 3}
    if counts != shapes[pattern] or (pattern in run and not is_run(grouped[run[pattern]])):
        raise ValueError(f"Cards do not form {pattern}")
    if pattern == "rocket" and set(cards) != {"joker-big", "joker-small"}:
        raise ValueError("A standard rocket requires one small and one big joker")


def draw(a, pattern, label, cards):
    validate_example(pattern, cards)
    cx = a.width / 2
    is_rocket = pattern == "rocket"
    multiplier = 4 if is_rocket else 2
    landlord_remaining = 20 - len(cards)
    known_cards = set(cards + BOTTOM)
    own = tuple(key for key in dict.fromkeys(CLASSIC_HAND + DECK) if key not in known_cards)[:17]
    own = tuple(sorted(own, key=DECK.index))

    table_base(a, "经典斗地主", 100, multiplier)
    seat(a, "left", "桃花女修", "农民", 17)
    seat(a, "right", "葫芦长者", "地主", landlord_remaining)
    own_seat(a, "农民", len(own))
    bottom_cards(a, BOTTOM)

    a.solid((cx - 340, 262, 680, 224), DARK, 30)
    fx_id = "rocket-trail" if is_rocket else "play-glow"
    fx = next(row["file"] for row in a.index["fx"] if row["id"] == fx_id)
    a.sprite(fx, (cx - 142, 267, 284, 211), f"正式出牌事件共用特效 {fx_id}")
    message(a, label, (cx - 152, 271, 304, 54), PUBLIC_NAME, 35, "rocket" if is_rocket else None)
    step = min(101, 569 // max(1, len(cards) - 1))
    card_row(a, cards, cx, 333, (88, 112), step, PUBLIC_CARDS, hand=True)

    detail = f"{len(cards)} 张"
    if is_rocket:
        detail += " · 总倍数 ×2 → ×4"
    a.label(detail, (cx - 159, 447, 318, 35), 22, COUNT_LABEL, color=GOLD if is_rocket else IVORY)
    message(a, "轮到桃花女修", (cx - 156, 503, 312, 52), "下一座出牌权", 28, "timer")
    hand(a, own)


def verify_published(pattern, layers, typeset, bounds):
    """Tie the export to the exact visible cards, canonical label, and multiplier."""
    _, label, cards = next(example for example in EXAMPLES if example[0] == pattern)
    visible = [layer["file"].rsplit("/", 1)[-1].removesuffix(".png")
               for layer in layers if layer.get("purpose", "").startswith(PUBLIC_CARDS)]
    corner_guards = [part for part in bounds if part["purpose"].startswith(PUBLIC_CARDS)]
    assert tuple(visible) == cards and len(corner_guards) == len(cards)
    fx = "rocket-trail" if pattern == "rocket" else "play-glow"
    assert any(layer.get("file") == f"assets/fx/{fx}.png" for layer in layers)
    text = {part["purpose"]: part["text"] for part in typeset}
    assert text[PUBLIC_NAME] == label
    assert text[MULTIPLIER_LABEL] == ("×4" if pattern == "rocket" else "×2")


CASES = [
    (f"table-play-{pattern}", f"经典出牌 · {label.rstrip('！')}", partial(draw, pattern=pattern, label=label, cards=cards))
    for pattern, label, cards in EXAMPLES
]
