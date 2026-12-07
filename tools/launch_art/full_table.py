"""Canonical artwork for table play, settlement, settings and replay."""
from launch_art.collections import panel_base
from launch_art.table import (
    CLASSIC_HAND, DARK, GOLD, IVORY, action_row, bottom_cards, card_row, emblem,
    hand, icon, message, own_seat, player, seat, table_base,
)

INK = "#234438"
RUST = "#993c2e"
MUTED = "#5a624f"
NAMES = ("玉绿道童", "桃花女修", "葫芦长者")
LANDLORD_HAND = CLASSIC_HAND + ("clubs-Q", "hearts-8", "diamonds-5")


def prior_seats(a, role="农民", counts=(17, 17, 17)):
    own, left, right = counts
    other = "地主" if role == "农民" else "农民"
    seat(a, "left", NAMES[1], "农民", left, warning=left in (1, 2))
    seat(a, "right", NAMES[2], other, right, warning=right in (1, 2))
    own_seat(a, role, own)


def rob_landlord(a):
    cx = a.width / 2
    table_base(a, "抢地主", 100, 2)
    seat(a, "left", NAMES[1], "待叫分", 17)
    seat(a, "right", NAMES[2], "待叫分", 17)
    own_seat(a, "待叫分", 17)
    for i in range(3):
        icon(a, "card-back-cny", (cx-95+i*65, 167, 60, 82), f"尚未归属的第{i+1}张底牌牌背")
    message(a, "底牌待归属", (cx-95, 256, 190, 41), "确定地主后才公开底牌", 23)
    message(a, "轮到你抢地主", (cx-207, 318, 414, 65), "当前轮到本方抢地主", 36, "icon-mode-grab")
    message(a, "桃花女修已叫地主", (cx-163, 397, 326, 48), "上一家叫地主结果", 26)
    a.button("不抢", (cx-176, 487, 155, 67), "放弃抢地主", kind="secondary")
    a.button("抢地主", (cx+10, 487, 177, 67), "本方抢地主")
    hand(a, CLASSIC_HAND)


def doubling(a):
    cx = a.width / 2
    table_base(a, "明牌与加倍", 100, 3)
    prior_seats(a, counts=(17, 17, 20))
    bottom_cards(a, ("clubs-4", "diamonds-8", "spades-9"))
    message(a, "选择是否加倍", (cx-183, 273, 366, 55), "地主已确定，农民选择加倍", 34)
    a.solid((cx-274, 344, 548, 96), DARK, 22)
    icon(a, "badge-openhand-small", (cx-255, 358, 72, 69), "明牌徽章")
    a.label("明牌后向全桌公开手牌", (cx-171, 364, 421, 54), 29, "明牌公开范围", color=IVORY)
    buttons = (("不加倍", "secondary"), ("加倍", "primary"), ("明牌", "secondary"))
    for i, (label, style) in enumerate(buttons):
        a.button(label, (cx-267+i*183, 486, 168, 66), f"本局选择{label}", kind=style)
    hand(a, CLASSIC_HAND)


def play_turn(a):
    cx = a.width / 2
    table_base(a, "主动出牌", 100, 3)
    prior_seats(a, role="地主", counts=(20, 17, 17))
    bottom_cards(a, ("clubs-Q", "hearts-8", "diamonds-5"))
    message(a, "轮到你领出", (cx-159, 266, 318, 55), "地主首轮轮到本方", 34)
    card_row(a, ("spades-K", "hearts-K"), cx, 330, (81, 117), 86, "本方已选的对子预览")
    message(a, "已选 2 张 · 对 K", (cx-146, 448, 292, 43), "已抬起对子可出", 24)
    a.solid((cx-252, 498, 97, 52), DARK, 24)
    icon(a, "timer", (cx-248, 504, 39, 39), "本方领出计时器")
    a.label("15", (cx-204, 501, 40, 46), 25, "回合剩余 15 秒", color=GOLD)
    a.button("提示", (cx-136, 495, 150, 61), "获取本轮首攻提示", kind="secondary")
    a.button("出牌", (cx+36, 495, 204, 61), "提交当前有效对子")
    hand(a, LANDLORD_HAND, width=99, picked=(5, 6))


def follow(a):
    cx = a.width / 2
    table_base(a, "跟牌与不出", 100, 4)
    prior_seats(a, counts=(17, 6, 12))
    bottom_cards(a, ("hearts-3", "diamonds-5", "diamonds-9"))
    message(a, "上家出牌 · 对 Q", (cx-177, 259, 354, 53), "上家待压制的对子", 31)
    card_row(a, ("hearts-Q", "spades-Q"), cx, 329, (90, 121), 83, "上家已经打出的对 Q")
    action_row(a, "出牌", seconds=12)
    hand(a, CLASSIC_HAND, picked=(5, 6))


def trustee(a):
    cx = a.width / 2
    keys = CLASSIC_HAND[:12]
    table_base(a, "托管与恢复", 100, 4)
    prior_seats(a, counts=(12, 4, 8))
    bottom_cards(a, ("hearts-3", "diamonds-5", "diamonds-9"))
    message(a, "托管中 · 自动出牌", (cx-214, 261, 428, 63), "自动出牌当前状态", 33, "timer")
    card_row(a, ("clubs-9",), cx, 333, (84, 114), 84, "托管替本方打出的牌")
    message(a, "取消托管后可恢复手动操作", (cx-262, 451, 524, 44), "离开牌桌时仍保留托管", 25)
    a.button("取消托管", (cx-133, 502, 266, 66), "恢复本方手动操作")
    hand(a, keys)


def reconnect(a):
    cx = a.width / 2
    table_base(a, "掉线与重连", 100, 4)
    prior_seats(a, counts=(17, 6, 12))
    bottom_cards(a, ("hearts-3", "diamonds-5", "diamonds-9"))
    a.solid((0, 113, a.width, 480), (15, 41, 33, 92))
    a.patch(a.index["controls"]["panel"], (cx-319, 253, 638, 303), "重连纸绢提示")
    icon(a, "icon-reconnect", (cx-224, 297, 120, 120), "重连状态资源")
    a.label("网络连接已中断", (cx-86, 296, 340, 61), 35, "掉线状态标题", font="title", align="left")
    a.label("当前牌桌已保留你的座位", (cx-83, 363, 360, 45), 25, "重连后恢复牌桌状态", align="left")
    a.button("返回大厅", (cx-253, 457, 223, 62), "返回大厅保留战绩", kind="secondary")
    a.button("重连", (cx+30, 457, 223, 62), "重新连接当前牌局")
    hand(a, CLASSIC_HAND)


def score_row(a, x, y, width, name, rank, score, *, self_row=False):
    skin = "list-row-selected" if self_row else "list-row-normal"
    a.patch(a.index["skins"][skin], (x, y, width, 83), name+"积分行背景")
    player(a, name, (x+40, y+6, 67, 70), name+"牌桌头像", pose="portrait")
    a.label(name, (x+113, y+9, width*.42-105, 64), 29, name+"牌桌昵称", align="left")
    if rank in ("地主", "农民"):
        emblem(a, rank, (x+width*.46, y+12, 63, 56))
        a.label(rank, (x+width*.46+66, y+15, 76, 48), 23, name+"牌局身份")
    else:
        a.label(rank, (x+width*.45, y+13, width*.27, 54), 24, name+"战绩")
    a.label(score, (x+width*.75, y+11, width*.20, 55), 30, name+"结算得分",
            color=RUST if score.startswith("+") else INK)


def round_result(a, win):
    title = "单局胜利" if win else "单局失败"
    panel_base(a, title, "经典三人单局结算")
    left = a.width*.12
    width = a.width*.76
    badge = "trophy" if win else "classic"
    icon(a, badge, (left+width*.09, 213, 96, 89), "结算胜负图标")
    player(a, NAMES[0], (left, 300, width*.30, 276), "本方胜负角色造型", pose="win" if win else "lose")
    a.label("地主胜" if win else "农民胜", (left+16, 578, width*.28, 50), 33, "该局获胜方", font="title")
    x = left+width*.31
    content = width*.69
    a.label("三人得分", (x+7, 210, content*.45, 51), 33, "三席战绩栏名称", font="title", align="left")
    scores = ("+800", "−400", "−400") if win else ("−400", "+200", "+200")
    for i, (name, score) in enumerate(zip(NAMES, scores)):
        score_row(a, x, 269+i*91, content, name, "地主" if i == 0 else "农民", score, self_row=i == 0)
    a.label("底分 100  ·  倍数 ×4" if win else "底分 100  ·  倍数 ×2",
            (x+9, 548, content-18, 38), 25, "本局计分说明", align="left")
    a.button("返回大厅", (x+content*.03, 614, content*.44, 70), "结算返回大厅", kind="secondary")
    a.button("再来一局", (x+content*.53, 614, content*.44, 70), "继续经典叫分")


def round_win(a):
    round_result(a, True)


def round_loss(a):
    round_result(a, False)


def room_summary(a):
    panel_base(a, "好友房总战绩", "好友房结束")
    cx = a.width / 2
    left = a.width*.12
    width = a.width*.76
    a.label("8 / 8 局  ·  好友房已完成", (left, 204, width, 52), 32, "固定局数进度", font="title")
    for i, (name, result, score) in enumerate(zip(NAMES, ("6 局胜", "3 局胜", "2 局胜"), ("+750", "−300", "−450"))):
        score_row(a, left, 267+i*91, width, name, result, score, self_row=i == 0)
    icon(a, "trophy", (cx-166, 544, 60, 56), "本房最佳玩家奖杯")
    a.label("最佳玩家 · 玉绿道童", (cx-93, 550, 280, 48), 26, "本房最佳玩家")
    a.button("返回大厅", (cx-238, 618, 218, 64), "退出好友房结算", kind="secondary")
    a.button("继续同玩", (cx+21, 618, 218, 64), "保留好友房并继续")


def table_settings(a):
    panel_base(a, "牌桌内设置", "牌桌设置")
    left = a.width*.12
    width = a.width*.76
    half = width*.5-12
    right = left+half+24
    a.patch(a.index["skins"]["item-normal"], (left, 217, half, 367), "音效振动设置卡")
    a.patch(a.index["skins"]["item-normal"], (right, 217, half, 367), "牌面选择设置卡")
    a.label("声音与操作", (left+26, 233, half-52, 60), 33, "声音与操作设置区", font="title")
    for i, (name, symbol, display) in enumerate((("音量", "music", "70%"), ("振动", "vibration", "开启"), ("自动托管", "timer", "关闭"))):
        y = 313+i*76
        icon(a, symbol, (left+39, y, 53, 55), name+"设置图标")
        a.label(name, (left+106, y+3, half*.39-30, 46), 27, name+"设置标签", align="left")
        if i == 0:
            a.solid((left+half*.53, y+19, half*.28, 13), "#ceb987", 6)
            a.solid((left+half*.53, y+19, half*.20, 13), "#387f67", 6)
        else:
            a.sprite(a.index["controls"]["toggle-on" if i == 1 else "toggle-off"],
                     (left+half*.57, y+3, half*.19, 46), name+"原始开关")
        a.label(display, (left+half*.82, y+3, half*.13, 46), 22, name+"当前数值")
    a.label("牌面外观", (right+26, 233, half-52, 60), 33, "牌背选择区", font="title")
    for i, (text, file) in enumerate((("春节招财", a.index["icons"]["card-back-cny"]),
                                     ("玉绿太极", "assets/ui/cards-source/back-jade.png"))):
        x = right+half*(.10+.43*i)
        a.patch(a.index["skins"]["item-selected" if i == 0 else "item-normal"], (x, 312, half*.37, 201), text+"选择框")
        a.sprite(file, (x+half*.06, 323, half*.25, 126), text+"牌背原图")
        a.label(text, (x+8, 459, half*.37-16, 36), 24, text+"牌背选项", color=IVORY if i == 0 else INK)
    a.button("玩法规则", (left+28, 613, width*.23, 67), "当前玩法规则入口", kind="secondary")
    a.button("离开牌桌", (left+width*.39, 613, width*.22, 67), "离开前提示确认", kind="secondary")
    a.button("保存设置", (left+width*.74, 613, width*.23, 67), "保存本次设置")


def replay(a):
    panel_base(a, "战绩与回放", "历史对局")
    x = a.width*.12
    width = a.width*.76
    left = width*.37
    right = x+left+19
    span = width-left-19
    a.label("最近对局", (x+12, 206, left-24, 48), 31, "回放来源列表标题", font="title", align="left")
    records = (("经典叫分", "胜利  +800"), ("好友同玩", "失败  −120"), ("经典叫分", "胜利  +400"))
    for i, (mode, score) in enumerate(records):
        y = 264+i*107
        a.patch(a.index["skins"]["item-selected" if i == 0 else "item-normal"], (x, y, left, 99),
                "第"+str(i+1)+"局回放记录")
        icon(a, "replay", (x+27, y+23, 51, 53), "回放记录标识")
        color = IVORY if i == 0 else INK
        a.label(mode, (x+93, y+8, left-123, 42), 27, "回放记录模式", color=color, align="left")
        a.label(score, (x+94, y+52, left-124, 34), 24, "回放记录净得分", color=color, align="left")
    a.solid((right, 216, span, 330), (26, 62, 50, 255), 24)
    a.sprite(a.index["tables"]["cny-fortune"], (right+26, 241, span-52, 254), "回放内春节牌桌构图")
    center = right+span/2
    a.label("第 8 手 · 葫芦长者", (right+18, 232, span-36, 48), 27, "当前回放手数和出牌者", color=IVORY)
    card_row(a, ("clubs-K", "diamonds-K"), center, 327, (80, 107), 75, "回放中该手原始牌面")
    a.solid((right+38, 487, span-76, 12), "#73917c", 6)
    a.solid((right+38, 487, (span-76)*8/18, 12), GOLD, 6)
    a.label("8 / 18", (center-53, 507, 106, 35), 22, "逐手回放进度", color=IVORY)
    gap = 12
    button = (span-2*gap)/3
    for i, (label, kind) in enumerate((("暂停", "secondary"), ("1× 速度", "secondary"), ("下一手", "primary"))):
        a.button(label, (right+i*(button+gap), 603, button, 66), "逐手回放·"+label, kind=kind)




def turn_state(a, variant):
    cx = a.width / 2
    table_base(a, '主动出牌', 100, 3)
    cards = LANDLORD_HAND if variant != 'warning' else LANDLORD_HAND[:9]
    prior_seats(a, role='地主', counts=(len(cards), 1 if variant == 'warning' else 17, 17))
    bottom_cards(a, ('clubs-Q','hearts-8','diamonds-5'))
    if variant == 'invalid':
        message(a,'所选牌无法组成牌型',(cx-224,259,448,57),'出牌不合法提示',32)
        card_row(a,('spades-K','clubs-J'),cx,329,(83,117),84,'两张不同点数的无效选牌')
        picked=(5,7)
    elif variant == 'warning':
        message(a,'桃花女修只剩 1 张',(cx-190,273,380,60),'上家报单与警钟',32,'icon-table-card-warning-bell')
        picked=()
    else:
        message(a,'轮到你领出',(cx-169,268,338,57),'本方尚未选择手牌',35)
        message(a,'点选手牌后出牌',(cx-143,366,286,47),'清空已选牌时的操作提示',26)
        picked=()
    a.button('提示',(cx-172,492,158,60),'可请求出牌提示',kind='secondary')
    a.button('出牌',(cx+14,492,174,60),'所选牌无效或为空时禁用出牌',kind='disabled')
    hand(a,cards,width=99,picked=picked)


def turn_no_selection(a):
    turn_state(a,'no-selection')


def turn_invalid(a):
    turn_state(a,'invalid')


def turn_warning(a):
    turn_state(a,'warning')


def follow_unbeatable(a):
    cx=a.width/2
    table_base(a,'跟牌与不出',100,4)
    keys=('joker-small','spades-2','clubs-A','diamonds-K','hearts-J','diamonds-J','clubs-10',
          'hearts-9','spades-8','diamonds-7','hearts-6','spades-4')
    prior_seats(a,counts=(len(keys),6,12))
    bottom_cards(a,('hearts-3','diamonds-5','diamonds-9'))
    message(a,'上家出牌 · 对 Q',(cx-176,259,352,53),'待压制的上一手牌',31)
    card_row(a,('hearts-Q','spades-Q'),cx,324,(88,115),83,'上家打出的对 Q')
    message(a,'当前没有能压过上家的对子',(cx-219,449,438,42),'要不起时的反馈',25)
    a.button('不出',(cx-261,502,162,60),'要不起时可不出')
    a.button('提示',(cx-83,502,155,60),'没有合法牌时停用提示',kind='disabled')
    a.button('出牌',(cx+88,502,178,60),'无法压过上一手时停用出牌',kind='disabled')
    hand(a,keys)


STATE_CONTEXTS = {
    '14-play-turn.state.0': ('turn-no-selection','主动出牌 · 未选牌',turn_no_selection),
    '14-play-turn.state.2': ('turn-invalid','主动出牌 · 无效组合',turn_invalid),
    '14-play-turn.state.3': ('turn-warning','主动出牌 · 报单',turn_warning),
    '15-follow-pass.state.1': ('unbeatable-pair','跟牌 · 要不起',follow_unbeatable),
}


SCREENS = {
    "12-rob-landlord": rob_landlord,
    "13-double": doubling,
    "14-play-turn": play_turn,
    "15-follow-pass": follow,
    "16-trustee": trustee,
    "17-reconnect": reconnect,
    "18-round-win": round_win,
    "19-round-loss": round_loss,
    "20-room-summary": room_summary,
    "21-table-settings": table_settings,
    "22-replay-history": replay,
}
