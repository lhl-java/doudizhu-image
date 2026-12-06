"""Match-scaled art for legally distinct wildcard bomb examples."""
from launch_art.table import DARK, GOLD, IVORY, card_row, hand, message, own_seat, seat, table_base
from launch_art.wildcard_bomb_spec import SPECS, sprite_path

PLAYS = {
    "soft": ("spades-Q","hearts-Q","clubs-Q","diamonds-7"),
    "hard": ("spades-Q","hearts-Q","clubs-Q","diamonds-Q"),
    "pure": ("spades-7","hearts-7","clubs-7","diamonds-7"),
}
HOLDING = (
    "joker-big","spades-2","hearts-A","clubs-A","spades-K","diamonds-K","clubs-J","diamonds-J",
    "hearts-10","spades-9","diamonds-8","clubs-7","hearts-6","clubs-5","diamonds-4","spades-3",
)
DESCRIPTIONS = {
    "soft": "三张 Q 加一张癞子 · 7 代 Q",
    "hard": "四张自然 Q · 本手无癞子",
    "pure": "四张本局癞子 · 无自然牌",
}


def paint(a, key):
    spec=SPECS[key]
    before,after=spec["before"],spec["before"]*spec["multiplier"]
    cx=a.width/2
    table_base(a,"仙符单癞子",100,after)
    cards=PLAYS[key]
    count_wild=sum(card.endswith("-7") for card in cards)
    assert count_wild=={"soft":1,"hard":0,"pure":4}[key] and len(set(cards))==4
    holding=tuple(card for card in HOLDING if card not in cards)[:13]
    seat(a,"left","桃花女修","农民",10)
    seat(a,"right","葫芦长者","地主",12)
    own_seat(a,"农民",len(holding))
    message(a,"本局癞子 · 7",(cx-133,145,266,53),"当前百搭点数 7",31,"badge-card-laizi-base")
    a.solid((cx-403,239,806,270),DARK,28)
    a.sprite(sprite_path(key),(cx-377,248,249,245),"牌型专用独立无字特效")
    a.label(f"{spec['label']} ×{spec['multiplier']}",(cx-80,252,449,52),42,"实际牌型与本次倍率",
            color=GOLD,font="title")
    card_row(a,cards,cx+142,318,(77,104),90,"已打出的四张公开牌",laizi_ranks=("7",),hand=True)
    a.label(DESCRIPTIONS[key],(cx-63,435,410,42),25,"成牌规则中文提示",color=IVORY)
    message(a,f"总倍数 ×{before} → ×{after}",(cx-175,522,350,48),"牌型生效后的总倍数",26)
    hand(a,holding,laizi_ranks=("7",))


def soft(a):
    paint(a,"soft")


def hard(a):
    paint(a,"hard")


def pure(a):
    paint(a,"pure")


CASES = [
    ("table-wildcard-bomb-soft","仙符单癞子 · 软炸反馈",soft),
    ("table-wildcard-bomb-hard","仙符单癞子 · 硬炸反馈",hard),
    ("table-wildcard-bomb-pure","仙符单癞子 · 纯癞子炸反馈",pure),
]
