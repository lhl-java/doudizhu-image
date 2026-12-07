"""Paint the actual state layers over the authored base screens."""
import re

from launch_art.wildcard_bomb_spec import SPECS, sprite_path


JADE = '#244438'
CREAM = '#fff3d4'
RED = '#903a2a'
GOLD = '#d9a946'

BASE_EQUIVALENTS = {
    '01-launch-login.state.0', '02-lobby.state.0', '04-stakes-select.state.0', '05-matchmaking.state.0',
    '06-friend-room-entry.state.0', '08-join-room.state.0', '11-deal-bid.state.0',
    '12-rob-landlord.state.0', '13-double.state.0', '14-play-turn.state.1', '15-follow-pass.state.0',
    '16-trustee.state.0', '18-round-win.state.0', '19-round-loss.state.0', '20-room-summary.state.1',
    '22-replay-history.state.1', '23-ranked-lobby.state.0', '25-ranked-result.state.2',
    '27-tournament-detail.state.0', '28-tournament-waiting.state.1', '29-tournament-result.state.0',
    '30-puzzle-select.state.0', '31-puzzle-play.state.0', '32-puzzle-result.state.0', '36-shop.state.0',
    '37-item-detail.state.0', '38-wallet.state.0', '39-inventory.state.0', '40-player-profile.state.0',
    '42-leaderboard.state.0', '44-sign-in.state.0', '45-events.state.0', '46-mail.state.1',
    '48-help-rules.state.0', '49-support-notices.state.0', '53-table-chat.state.0', '54-disband-vote.state.0',
    '55-card-counter.state.0', '56-offline.state.0', '57-hero-skills.state.2',
}

COPY = {
    '01-launch-login.state.1': ('请先同意协议', '阅读并同意用户协议与隐私政策后，即可进入游戏。'),
    '02-lobby.state.1': ('新消息', '有一封未读邮件。'),
    '03-classic-select.state.2': ('经典叫分规则', '三人对局，使用一副 54 张牌。\n地主和两位农民分队，先出完手牌的一方获胜。'),
    '05-matchmaking.state.1': ('已取消匹配', '可返回场次选择，或再次寻找牌友。'),
    '11-deal-bid.state.1': ('已叫 3 分', '等待其他牌友响应。'),
    '11-deal-bid.state.2': ('不叫', '等待下一位牌友叫分。'),
    '11-deal-bid.state.3': ('无人叫分', '正在重新发牌…'),
    '13-double.state.0': ('请选择是否加倍', '加倍后，本方对应结算倍数提高。'),
    '14-play-turn.state.2': ('无法出牌', '所选牌无法组成有效牌型。'),
    '14-play-turn.state.3': ('报单', '上家只剩最后 1 张牌。'),
    '15-follow-pass.state.1': ('要不起', '当前手牌无法压过上家，请选择不出。'),
    '17-reconnect.state.2': ('已恢复连接', '已回到牌桌，可以继续当前牌局。'),
    '22-replay-history.state.3': ('回放已结束', '可以重新观看，或返回战绩列表。'),
    '26-tournament-lobby.state.3': ('赛事已结束', '本期比赛已结束，可在赛事大厅查看其他赛程。'),
    '38-wallet.state.3': ('兑换成功', '铜钱 +1,000\n玉牌 −100'),
    '41-friends.state.3': ('好友申请', '青竹客 · 2 分钟前\n申请添加你为好友。'),
    '56-offline.state.1': ('轮到你出牌', '单机练习 · 入门'),
    '60-account-notices.state.2': ('正在更新', '正在下载美术资源，请保持网络连接。'),
}


def clean(text):
    for old, new in (('仙豆', '铜钱'), ('欢乐豆', '铜钱'), ('玉珠', '玉牌'), ('春日牌会', '春节牌会')):
        text = text.replace(old, new)
    return text.strip()


def copy_for(state):
    title, body = COPY.get(state['id'], (state['title'], state['body']))
    for marker, value in state.get('visualBinding', {}).get('exampleValues', {}).items():
        body = body.replace(marker, value)
    title, body = clean(title), clean(body)
    action_names = {clean(action['label']) for action in state['actions']}
    deduped = []
    for line in body.splitlines():
        line = line.strip()
        if line and line != title and line not in action_names and not re.search(r'（示例|^示例|^\{', line):
            deduped.append(line)
    return title, deduped


def icon(a, key, box, purpose):
    a.sprite(a.index['icons'][key], box, purpose)


def choose_icon(a, state):
    layout = state['layout']
    title = state['title']
    if title == '剩余一张':
        return 'icon-table-card-warning-bell'
    if layout in ('locked','empty','reward','loading','error','badge','confirm'):
        return {'locked':'lock','empty':'inventory','reward':'gift','loading':'refresh',
                'error':'network','badge':'mail','confirm':'help'}[layout]
    key = state['icon']
    return key if key in a.index['icons'] else 'help'


def buttons(a, state, y, available=734):
    options = state['actions']
    if not options:
        return
    w = min(207,(available-12*(len(options)-1))//len(options))
    x = a.width/2-(len(options)*w+12*(len(options)-1))/2
    blocked = (state['layout'] in ('locked','resource') and
               any(s in state['name'] for s in ('不足','到期','用尽')))
    claimed = state['layout'] == 'reward' and state['name'] in ('已领取','已领','已兑')
    for i, row in enumerate(options):
        label = clean(row['label'])
        no_consent = state['screen']=='01-launch-login' and state['layout']=='login' and label=='进入游戏'
        inactive = (row['disabled'] or no_consent or (blocked and label in ('确认兑换','兑换','开始匹配','购买')) or
                    (claimed and label in ('领取','领取奖励')))
        back = label in ('返回','关闭','取消','不出','不抢','不叫') or label.startswith(('返回','退出'))
        kind = 'disabled' if inactive else 'secondary' if back or i else 'primary'
        a.button(label,(x+i*(w+12),y,w,62),'当前状态操作 · '+label,kind=kind)


def chapter(a, title, top, width=486):
    cx = a.width/2
    a.sprite(a.index['controls']['title-primary'],(cx-width/2,top,width,146),'状态玉牌标题底图')
    a.label(title,(cx-169,top+48,338,60),37,'状态正文标题',color=CREAM,font='title')


def lines(a, copy, x, y, width, count=4, step=40):
    # Short UI rows stay separated. Long CJK prose wraps at a size that remains legible.
    rows=[]
    limit=max(12,width//24)
    for line in copy:
        if len(line)>limit:
            rows += [line[i:i+limit] for i in range(0,len(line),limit)]
        else:
            rows.append(line)
    if len(rows)>count:
        merged = ' · '.join(rows)
        rows = [merged[i:i+limit] for i in range(0,len(merged),limit)]
    for j, row in enumerate(rows):
        if row:
            a.label(row,(x,y+j*step,width,step-4),25,'状态说明第 '+str(j+1)+' 行')
    return len(rows)


def notice(a, state, title, copy):
    cx=a.width/2
    layout=state['layout']
    top=243 if layout == 'badge' else 289
    h=186 if copy else 137
    a.patch(a.index['controls']['panel'],(cx-328,top,656,h),'轻提示纸绢底板')
    icon(a,choose_icon(a,state),(cx-298,top+21,69,65),'轻提示状态图标')
    a.label(title,(cx-211,top+18,440,51),34,'轻提示标题',font='title')
    if copy:
        lines(a,copy,cx-265,top+76,530,count=2,step=33)
    if state['actions']:
        buttons(a,state,top+h-51,490)


def table_state(a, state, title, copy):
    cx=a.width/2
    key=state['id']
    width=722 if len(title)<10 else 770
    a.solid((cx-width/2,255,width,310),(17,58,48,255),23)
    title_icon=choose_icon(a,state)
    if key == '14-play-turn.state.3':
        a.solid((cx-278,295,63,58),(113,55,24,255),16)
    icon(a,title_icon,(cx-285,294,66,59),'当前桌面状态标识')
    a.label(title,(cx-218,296,476,57),36,'当前桌面状态标题',color=CREAM,font='title')
    for n, row in enumerate(copy[:2]):
        a.label(row,(cx-310,359+n*33,620,31),25,'牌桌状态说明',color=CREAM)
    if state['id'] not in ('11-deal-bid.state.1','11-deal-bid.state.2','11-deal-bid.state.3'):
        buttons(a,state,485)


def cards(a,state,cx,y):
    variant=state.get('visualBinding', {}).get('cardsVariant')
    if variant == 'identities':
        assets=[('assets/ui/cards-source/landlord.png','地主'),('assets/ui/cards-source/farmer.png','农民')]
    elif variant == 'backs':
        assets=[('assets/ui/cards-source/back-jade.png','玉绿牌背'),
                ('assets/ui/cards-source/back-ivory.png','米白牌背'),
                (a.index['icons']['card-back-cny'],'春节牌背')]
    elif variant == 'static-fx':
        assets=[(a.index['icons'][key], label) for key,label in (('bomb','炸弹'),('rocket','王炸'),('icon-table-card-warning-bell','报单报双'))]
        assets.extend((sprite_path(key),spec['label']) for key,spec in SPECS.items())
    elif variant == 'counter':
        values=('大王','小王','2','A','K','Q','J','10','9','8','7','6','5','4','3')
        for i,value in enumerate(values):
            left=cx-312+i*42
            a.solid((left,y+20,39,84),'#efe1be',7)
            a.label(value,(left,y+26,39,31),19,'记牌器点数 '+value)
            a.label(str(1 if i<2 else (i+1)%5),(left,y+68,39,31),23,'记牌器剩余量 '+value)
        return
    else:
        assets=[(a.index['cards'][key],label) for key,label in (('spades-A','黑桃 A'),('hearts-K','红桃 K'),('clubs-10','梅花 10'),('diamonds-7','方片 7'))]
    for i,(file,label) in enumerate(assets):
        x=cx+(i-(len(assets)-1)/2)*(113 if len(assets)>4 else 139)-50
        if variant == 'selection' and i == 1:
            a.sprite('assets/ui/cards-source/selection.png',(x-6,y-13,112,132),'抬高牌选中边框')
        a.sprite(file,(x,y-8 if variant=='selection' and i==1 else y,100,121),label)
        if variant == 'disabled':
            a.solid((x+13,y+1,75,119),(35,58,51,104),10)
        a.label(label,(x-15,y+126,130,32),21,label+'独立标签')


def controls(a,state,cx,y):
    binding=state.get('visualBinding', {})
    flag=binding.get('controlState', '')
    layout=state['layout']
    keys={'pressed':'primary-pressed','selected':'tab-selected','focus':'input-focus','disabled':'primary-disabled'}
    if layout=='components':
        control=keys.get(flag,'primary-normal')
        a.sprite(a.index['controls'][control],(cx-172,y-24,344,150),control+'原始控件状态')
        return
    if any(word in state['name'] for word in ('滑块','音量')):
        for i, (label,ratio) in enumerate((('背景音乐',.55),('牌桌音效',.8))):
            yy=y+19+63*i
            a.label(label,(cx-282,yy,146,41),24,label,align='left')
            a.solid((cx-116,yy+17,292,12),'#cfbd91',6)
            a.solid((cx-116,yy+17,292*ratio,12),'#3c8269',6)
            a.sprite(a.index['controls']['slider'],(cx-116+292*ratio-21,yy+1,42,45),label+'滑块')
            a.label(f'{round(ratio*100)}%',(cx+192,yy,85,41),24,label+'音量')
    else:
        for i, (label,on) in enumerate((('背景音乐',True),('牌桌音效',True),('振动反馈',False))):
            yy=y+4+47*i
            a.label(label,(cx-238,yy,180,39),24,label,align='left')
            a.sprite(a.index['controls']['toggle-on' if on else 'toggle-off'],(cx+119,yy,117,39),label+'开关控件')
            a.label('开启' if on else '关闭',(cx+25,yy,84,39),21,label+'当前值')


def seat_art(a,state,cx,y):
    flags=state.get('visualBinding', {}).get('seatStatuses',['房主','已准备','空座'])
    for i,(ident,flag) in enumerate(zip(('daotong','taohua','hulu'),flags)):
        x=cx-262+i*175
        selected=flag in ('已准备','房主','你的座位已保留')
        a.patch(a.index['skins']['item-selected' if selected else 'item-normal'],(x,y,167,123),flag+'座位牌')
        if flag=='空座':
            icon(a,'add',(x+54,y+10,60,58),'空座标识')
        else:
            a.sprite(a.index['actors'][ident]['expressions']['smile'],(x+40,y+9,87,74),flag+'头像')
        a.label(flag,(x+13,y+80,141,27),22,flag+'座位标识',color=CREAM if selected else JADE)


def round_scores(a, state, cx):
    player_won = state['screen'].startswith('18-')
    winning_landlord = state['name'] in ('地主胜','春天','农民负')
    landlord_seat = 0 if winning_landlord == player_won else 2
    score_factor = 2 if state['name'] in ('春天','反春天') else 1
    total = 800*score_factor
    left = cx-61
    a.label('三人得分',(left,240,385,40),29,'胜负状态三人得分',font='title',align='left')
    names = ('玉绿道童','桃花女修','葫芦长者')
    for i,name in enumerate(names):
        landlord = i==landlord_seat
        score = (total if landlord else -total//2)*(1 if winning_landlord else -1)
        visible_id = '地主' if landlord else '农民'
        y=293+i*61
        a.solid((left,y,386,53),'#f3e5c0' if i==0 else '#fdf5e1',9)
        a.label(name,(left+13,y+7,127,39),23,name+'结算姓名',align='left')
        a.label(visible_id,(left+148,y+7,65,39),22,name+'本局身份')
        a.label(f'{score:+d}',(left+232,y+7,138,39),24,name+'结算铜钱变动',color=RED if score<0 else JADE)


def modal(a,state,title,copy):
    cx=a.width/2
    design=state.get('visualBinding',{})
    layout=state['layout']
    a.patch(a.index['controls']['panel'],(cx-393,151,786,505),'纸绢状态窗体')
    chapter(a,title,84)
    if layout=='cards':
        cards(a,state,cx,256)
    elif layout in ('components','settings'):
        controls(a,state,cx,229)
    elif layout=='seats':
        seat_art(a,state,cx,246)
    elif layout=='form':
        name='输入房间号' if '房' in state['screen'] or 'room' in state['screen'] else '请输入内容'
        a.patch(a.index['controls']['input-focus'],(cx-268,255,536,92),'焦点输入框')
        a.label(name,(cx-230,273,460,54),27,'输入占位',color='#526659',align='left')
        lines(a,copy,cx-333,377,666,step=34)
    elif layout=='login':
        a.sprite(a.index['controls']['checkbox-off'],(cx-260,260,63,65),'首次授权未勾选')
        a.label('用户协议与隐私政策',(cx-180,261,440,65),28,'协议阅读入口',align='left')
        lines(a,copy,cx-340,386,680,step=40)
    elif layout=='chat' and design.get('chatVariant')=='expressions':
        for i,key in enumerate(('smile','laugh','surprise','sad')):
            a.sprite(a.index['actors']['daotong']['expressions'][key],(cx-283+i*165,233,72,82),key+'对局快捷表情')
        flower = next(row['file'] for row in a.index['fx'] if row['id']=='spring-petals')
        foils = (('招财元宝',a.index['icons']['icon-emote-ingot']),('桃花祝福',flower),
                 ('葫芦碰杯',a.index['icons']['icon-emote-gourd']),('雷符',a.index['icons']['icon-emote-thunder']))
        a.label('飞行互动',(cx-311,328,622,44),27,'飞行互动分组',font='title',align='left')
        for i,(label,file) in enumerate(foils):
            x = cx-312+i*160
            a.patch(a.index['skins']['item-normal'],(x,377,146,144),label+'快捷互动底板')
            a.sprite(file,(x+30,383,86,84),label+'飞行互动原生图')
            a.label(label,(x+4,467,138,40),22,label+'快捷互动名称')
    elif layout=='chat':
        for i,name in enumerate(('打得不错！','合作愉快！','稍等一下。')):
            a.patch(a.index['skins']['list-row-normal'],(cx-240,247+i*72,480,61),'对局快捷语底板')
            a.label(name,(cx-202,253+i*72,404,44),25,'对局快捷语')
    elif layout=='voice':
        icon(a,'mute' if design.get('voiceMuted') else 'voice',(cx-59,223,118,123),'麦克风实时状态')
        lines(a,['麦克风已静音' if design.get('voiceMuted') else '正在向同桌传送语音'],cx-340,385,680)
    elif layout=='progress' or (layout=='loading' and '更新' in title):
        pct=design.get('progressPercent',64)
        icon(a,'timer' if layout=='loading' else 'star',(cx-56,222,112,91),'当前阶段进度图标')
        a.solid((cx-234,353,468,20),'#d6c498',9)
        a.solid((cx-234,353,468*pct/100,20),'#39816a',9)
        a.label(f'{pct}%',(cx-73,386,146,38),29,'当前阶段进度')
        lines(a,copy,cx-343,443,686,step=33)
    elif design.get('multiplierDetails'):
        for i,(name,val) in enumerate((('底分','100'),('叫分','×3'),('加倍','×2'),('当前倍数','×6'))):
            yy=240+i*62
            a.patch(a.index['skins']['list-row-normal'],(cx-302,yy,604,54),name+'倍率记录')
            a.label(name,(cx-243,yy+6,150,39),24,name+'倍率标签',align='left')
            a.label(val,(cx+95,yy+6,145,39),25,name+'实际倍率')
    elif layout in ('result','costume','profile') or design.get('actorId'):
        hero=a.index['actors'][design.get('actorId','daotong')]
        pose=design.get('pose') or ('lose' if any(word in title for word in ('败','负','淘汰','掉')) else 'win' if layout=='result' else 'master')
        outfit=next((s for s in a.index['costumes'] if s['id']==design.get('skinId')),None)
        current=outfit.get('poses',{}).get(pose,hero[pose]) if outfit else hero[pose]
        if design.get('expressionId'):
            current=hero['expressions'][design['expressionId']]
        a.sprite(current,(cx-315,233,230,266),'本状态角色 · '+hero['name'])
        if layout=='result' and state['screen'] in ('18-round-win','19-round-loss'):
            round_scores(a,state,cx)
        else:
            lines(a,copy or [hero['name']],cx-61,274,396,count=4,step=37)
    else:
        icon(a,choose_icon(a,state),(cx-54,225,108,101),'状态标识图')
        if layout=='reward':
            icon(a,'coin',(cx-130,269,53,51),'奖励铜钱标识')
            icon(a,'trophy',(cx+78,269,53,51),'奖励成就标识')
        if copy:
            lines(a,copy,cx-339,343,678,count=5,step=35)
        if layout=='error':
            a.solid((cx-91,326,182,4),RED,2)
        if layout=='selection':
            a.solid((cx-75,326,150,3),GOLD,1)
    buttons(a,state,564)


def paint(a,state):
    title, copy = copy_for(state)
    if state['layout']=='table':
        table_state(a,state,title,copy)
        return False
    if state['layout'] in ('badge','inline') and len(copy)<=2 and sum(map(len,copy))<45:
        notice(a,state,title,copy)
        return False
    modal(a,state,title,copy)
    return True


def notice_scene(a):
    a.cover(a.index['scenes']['cny-lobby'],'独立空态与反馈的春节庭院',center=(.52,.5))
    a.button('返回',(58,51,145,61),'独立反馈返回入口',kind='secondary')
