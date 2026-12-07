"""Recompose all 20 official puzzle starts from the existing card art."""

from functools import partial
from pathlib import Path
import json

from launch_art.table import DARK, GOLD, IVORY, card_row, hand, message, own_seat, seat, table_base


SOURCE = Path(__file__).resolve().parents[2] / 'assets/game/puzzle-tower.json'
DOCUMENT = json.loads(SOURCE.read_bytes())
STAGES = {row['number']: row for row in DOCUMENT['puzzles']}
START = DOCUMENT['start']
RANKS = ('3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A', '2')
SUITS = ('spades', 'hearts', 'clubs', 'diamonds')
JOKERS = ('joker-small', 'joker-big')
PLAYER_CARDS = '玩家初始手牌'
PEACH_CARDS = '桃花守擂明牌'
GOURD_CARDS = '葫芦守擂明牌'
FEEDBACK = {
    'hint': ('出牌提示 · 可先出一对 5', (8, 9)),
    'invalid': ('选中的牌无法组成有效牌型', (53, 8)),
    'undo': ('免费悔牌成功 · 已退回上一步', ()),
    'restart': ('已重开本关 · 轮到你出牌', ()),
}


def card_key(card):
    if card >= 52:
        return JOKERS[card - 52]
    rank, suit = divmod(card, 4)
    return f'{SUITS[suit]}-{RANKS[rank]}'


def ordered(ids):
    return sorted(ids, key=lambda card: (-(card // 4 if card < 52 else card - 39), card))


def reveal(a, center, title, cards, purpose):
    a.solid((center - 155, 251, 310, 146), DARK, 22)
    a.label(title, (center - 145, 261, 290, 34), 24, purpose + '状态', color=GOLD)
    card_row(a, tuple(map(card_key, ordered(cards))), center, 308, (59, 77), 38, purpose, hand=True)


def draw(a, number, phase='start'):
    stage = STAGES[number]
    cx = a.width / 2
    player = ordered(stage['playerHand'])
    peach, gourd = stage['seat1OpenHand'], stage['seat2OpenHand']
    table_base(a, '道门残局塔', stage['baseScore'], START['initialMultiplier'])
    seat(a, 'left', '桃花女修', '农民', len(peach))
    seat(a, 'right', '葫芦长者', '农民', len(gourd))
    own_seat(a, '地主', len(player))

    message(a, stage['title'], (cx - 258, 151, 516, 56), '正式残局关卡名', 34)
    a.solid((cx - 202, 209, 404, 36), DARK, 16)
    a.label(f"{stage['tier']} · 首通 {stage['firstClearReward']:,} 铜钱",
            (cx - 225, 210, 450, 34), 24, '关卡阶梯和首通奖励', color=IVORY)
    reveal(a, cx - 174, '桃花守擂 · 明牌', peach, PEACH_CARDS)
    reveal(a, cx + 174, '葫芦守擂 · 明牌', gourd, GOURD_CARDS)

    status, selection = FEEDBACK.get(phase, ('你先出牌 · 率先出完手牌', ()))
    message(a, status, (cx - 245, 420, 490, 49), '残局阶段反馈', 29)
    actions = (('免费悔牌', 'disabled'), ('重开本关', 'secondary'),
               ('不出', 'disabled'), ('提示', 'secondary'),
               ('出牌', 'primary' if phase == 'hint' else 'disabled'))
    for i, (caption, kind) in enumerate(actions):
        a.button(caption, (cx - 379 + i * 154, 491, 142, 60), '残局操作 · ' + caption, kind=kind)
    picked = tuple(i for i, card in enumerate(player) if card in selection)
    hand(a, tuple(map(card_key, player)), picked=picked, prefix=PLAYER_CARDS)


def verify_published(number, record, phase='start'):
    stage = STAGES[number]
    layers = record['assetGeometries']
    text = {row['purpose']: row['text'] for row in record['typesetText']}
    assert text['正式残局关卡名'] == stage['title']
    assert text['当前牌桌底分'] == f"底分 {stage['baseScore']}"
    assert text['当前牌桌动态倍数'] == f"×{START['initialMultiplier']}"
    assert not any(row.get('purpose', '').startswith('公开底牌') for row in layers)
    for purpose, field in ((PLAYER_CARDS, 'playerHand'), (PEACH_CARDS, 'seat1OpenHand'), (GOURD_CARDS, 'seat2OpenHand')):
        rows = [row for row in layers if row.get('purpose', '').startswith(purpose) and
                row.get('file', '').startswith('assets/ui/cards/')]
        expected = [f'assets/ui/cards/{card_key(card)}.png' for card in ordered(stage[field])]
        assert [row['file'] for row in rows] == expected, (number, purpose)
        corners = [row for row in record['checkedBounds'] if row['purpose'].startswith(purpose) and
                   '无遮挡左上角点数花色' in row['purpose']]
        assert len(corners) == len(expected)
    assert text['残局阶段反馈'] == FEEDBACK.get(phase, ('你先出牌 · 率先出完手牌', ()))[0]
    selected = [row for row in layers if row.get('file') == 'assets/ui/cards-source/selection.png']
    assert len(selected) == len(FEEDBACK.get(phase, ('', ()))[1])
    for caption in ('免费悔牌', '不出', '出牌'):
        option = next(row for row in layers if row.get('purpose') == '残局操作 · ' + caption)
        variant = 'normal' if phase == 'hint' and caption == '出牌' else 'disabled'
        assert option['file'].endswith(f'primary-{variant}.png')


CASES = [
    (f'puzzle-tower-{number:02}', stage['title'], partial(draw, number=number))
    for number, stage in STAGES.items()
] + [
    ('puzzle-tower-undo', '道门残局塔 · 免费悔牌后恢复初始牌面', partial(draw, number=8, phase='undo')),
    ('puzzle-tower-restart', '道门残局塔 · 重开本关后恢复初始牌面', partial(draw, number=8, phase='restart')),
]
