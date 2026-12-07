const hand = [
  'spades-2', 'hearts-A', 'spades-A', 'hearts-K', 'spades-K', 'hearts-Q',
  'clubs-Q', 'clubs-J', 'hearts-10', 'spades-9', 'hearts-9', 'clubs-8',
  'spades-7', 'hearts-7', 'diamonds-7', 'clubs-6', 'spades-5',
  'hearts-4', 'clubs-4', 'diamonds-3',
];
const originalHand = hand.filter(card => !['spades-A', 'hearts-K', 'diamonds-3'].includes(card));
const bottom = ['spades-A', 'hearts-K', 'diamonds-3'];
const tablePhases = {
  '11-deal-bid': { label: '叫地主', detail: '底牌未公开', waiting: true },
  '12-rob-landlord': { label: '抢地主', detail: '等待确认地主', waiting: true },
  '13-double': { label: '明牌与加倍', detail: '底分 100　倍数 ×2' },
  '14-play-turn': { label: '轮到你出牌', detail: '底分 100　倍数 ×4', interactive: true },
  '15-follow-pass': { label: '跟牌或不出', detail: '底分 100　倍数 ×4', interactive: true, previous: ['clubs-10', 'spades-10'] },
  '16-trustee': { label: '托管中', detail: '系统代为出牌' },
  '17-reconnect': { label: '正在重连', detail: '本局座位保留' },
  '22-replay-history': { label: '回放 · 第 4 手', detail: '底分 100　倍数 ×4', previous: ['clubs-10', 'spades-10'] },
  '31-puzzle-play': { interactive: true, puzzle: true },
  '56-offline-playing': { label: '单机练习 · 入门', detail: '无需网络 · 本地对局美术示例' },
};
const ordinary = { label: '经典牌局', detail: '底分 100　倍数 ×4' };
const labels = { spades: '黑桃', hearts: '红桃', clubs: '梅花', diamonds: '方块' };
const ranks = ['3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A', '2'];
const suits = Object.keys(labels);
const cardRank = id => id >= 52 ? id - 39 : Math.floor(id / 4);
const puzzleCards = cards => [...cards].sort((a, b) => cardRank(b) - cardRank(a) || a - b)
  .map(id => id === 53 ? 'joker-big' : id === 52 ? 'joker-small' : `${suits[id % 4]}-${ranks[cardRank(id)]}`);
const cardLabel = id => {
  const [suit, rank] = id.split('-');
  return suit === 'joker' ? rank === 'big' ? '大王' : '小王' : labels[suit] + rank;
};

export function renderTableArt(page, { I, actorId, tableSkin, art, actorImg, button, escape, puzzleTower }) {
  const phase = tablePhases[page.id] || ordinary;
  const puzzle = phase.puzzle ? puzzleTower.puzzles.find(stage => stage.number === 8) : null;
  const cards = phase.waiting ? originalHand : puzzle ? puzzleCards(puzzle.playerHand) : hand;
  const opponents = puzzle ? ['taohua', 'hulu'] : Object.keys(I.actors).filter(id => id !== actorId);
  const cardsSource = 'assets/ui/cards-source/';
  const peach = tableSkin === 'peach';
  const back = cardsSource + (peach ? 'back-ivory.png' : 'back-jade.png');
  const role = name => phase.waiting ? '' : art(cardsSource + name + '.png',
    'class="seat-role" alt="' + (name === 'landlord' ? '地主' : '农民') + '"');
  const seat = (id, side, count) => actorImg(id, 'master', 'table-player ' + side)
    + '<div class="table-name ' + side + '">'
    + art(I.actors[id].expressions.smile, 'class="seat-avatar" alt=""')
    + '<span>' + escape(I.actors[id].name) + '<small>' + count + ' 张</small></span>'
    + role('farmer') + '</div>';
  const reserve = puzzle ? '' : '<div class="bottom-cards" aria-label="底牌">'
    + bottom.map(key => phase.waiting ? art(back, 'alt="未公开底牌"')
      : art(I.cards[key], 'alt="' + cardLabel(key) + '"')).join('') + '</div>';
  const openHand = (name, keys) => '<div class="puzzle-open-hand" aria-label="' + name + '明牌"><strong>' + name
    + ' · 明牌</strong><div>' + puzzleCards(keys).map(key => art(I.cards[key], 'alt="' + cardLabel(key) + '"')).join('')
    + '</div></div>';
  const puzzleReveal = puzzle ? '<div class="puzzle-open-hands">' + openHand('桃花守擂', puzzle.seat1OpenHand)
    + openHand('葫芦守擂', puzzle.seat2OpenHand) + '</div>' : '';
  const previous = phase.previous ? '<div class="played-cards" aria-label="上手出牌">'
    + phase.previous.map(key => art(I.cards[key], 'alt="' + cardLabel(key) + '"')).join('') + '</div>' : '';
  const handCards = cards.map((key, i) => {
    const face = art(I.cards[key], 'alt="' + cardLabel(key) + '"');
    const pos = 'style="--position:' + i / (cards.length - 1) + '"';
    return phase.interactive
      ? '<button type="button" class="card" data-card="' + i + '" aria-pressed="false" ' + pos + '>' + face + '</button>'
      : '<span class="card" ' + pos + '>' + face + '</span>';
  }).join('');
  const actionLabels = puzzle ? ['免费悔牌', '重开本关', '不出', '提示', '出牌'] : page.actions;
  const actions = actionLabels.map((label, i) => button(label, i < actionLabels.length - 1,
    'data-action="' + escape(label) + '"' + (label === '出牌' || puzzle && ['免费悔牌', '不出'].includes(label) ? ' disabled' : ''))).join('');
  const detail = puzzle ? `底分 ${puzzle.baseScore}　倍数 ×${puzzleTower.start.initialMultiplier}` : phase.detail;
  return art(I.tables[tableSkin] || I.tables.jade, 'class="table-layer" alt="' + (peach ? '桃花牌桌' : '玉绿牌桌') + '"')
    + seat(opponents[0], 'left', puzzle ? puzzle.seat1OpenHand.length : 17)
    + seat(opponents[1], 'right', puzzle ? puzzle.seat2OpenHand.length : 17)
    + actorImg(actorId, 'master', 'self')
    + '<div class="bottom-name">' + role('landlord') + '<span>' + escape(I.actors[actorId].name)
    + '<small><span id="handCount">' + cards.length + '</span> 张</small></span></div>'
    + reserve + previous + puzzleReveal
    + '<div class="table-phase"><strong>' + escape(puzzle?.title ?? phase.label) + '</strong><small>' + detail + '</small></div>'
    + (phase.interactive && !puzzle ? '<span class="table-clock" aria-label="示例倒计时 18 秒">18</span>' : '')
    + (phase.interactive ? '<div class="table-selection" id="tableSelection" aria-live="polite">已选 0 张</div>' : '')
    + '<div class="table-actions">' + actions + '</div>'
    + '<div class="hand' + (puzzle ? ' short-hand' : '') + '">' + handCards + '</div>';
}
