"""Launch, navigation, friend rooms and the opening bid."""
from launch_art.collections import panel_base
from launch_art.front_door import lobby, login
from launch_art.table import CLASSIC_HAND, hand, message, player, table_base


JADE = '#234438'
IVORY = '#fff4d7'


def icon(a, key, rect, purpose):
    a.sprite(a.index['icons'][key], rect, purpose)


def menu_cards(a, title, rows, action):
    panel_base(a, title, title)
    x, span = round(a.width*.115), round(a.width*.77)
    gap = 17
    w = (span-(len(rows)-1)*gap)//len(rows)
    for i, (name, line, symbol) in enumerate(rows):
        left = x+i*(w+gap)
        skin = 'item-selected' if i == 0 else 'item-normal'
        a.patch(a.index['skins'][skin], (left,232,w,327), name+'入口')
        icon(a, symbol, (left+w/2-70,263,140,137), name+'标识')
        color = IVORY if i == 0 else JADE
        a.label(name,(left+22,414,w-44,55),29,name+'名称',color=color,font='title')
        a.label(line,(left+20,483,w-40,30),22,name+'说明',color=color)
    a.button(action,(a.width/2-130,611,260,69),action)


def classic_select(a):
    menu_cards(a,'经典玩法选择',(
        ('经典','三人叫分','classic'),('不洗牌','聚簇发牌','icon-mode-noshuffle-standard'),
        ('仙符单癞子','一类百搭','icon-mode-laizi'),('天地双癞子','天癞与地癞','icon-mode-tiandi-laizi'),
    ),'选择场次')


def stakes(a):
    panel_base(a,'场次选择','经典叫分场次')
    x, span = round(a.width*.117), round(a.width*.766)
    w = (span-48)//4
    for i, (title, score, threshold) in enumerate((('新手场',10,'新手可进入'),('初级场',50,'需 500 铜钱'),
                                                   ('中级场',100,'需 1,000 铜钱'),('高级场',500,'需 5,000 铜钱'))):
        left = x+i*(w+16)
        a.patch(a.index['skins']['item-selected' if i == 1 else 'item-normal'],(left,230,w,332),title+'场次卡')
        icon(a,'coin',(left+w*.5-47,252,94,102),title+'底分图标')
        color = IVORY if i == 1 else JADE
        a.label(title,(left+12,362,w-24,55),34,title+'名称',color=color,font='title')
        a.label(f'底分 {score}',(left+12,429,w-24,42),28,title+'底分样例',color=color)
        a.label(threshold,(left+16,480,w-32,38),23,title+'准入样例',color=color)
    a.button('快速开始',(a.width/2-130,611,260,69),'进入所选场次')


def matching(a):
    panel_base(a,'正在匹配','快速匹配')
    cx=a.width/2
    icon(a,'timer',(cx-76,213,152,145),'等待计时图标')
    a.label('正在寻找牌友…',(cx-240,371,480,64),45,'匹配等待主状态',font='title')
    a.label('经典叫分 · 初级场',(cx-230,451,460,46),30,'所选场地')
    a.label('00:08',(cx-105,519,210,58),38,'动态等待时长')
    a.button('取消匹配',(cx-130,610,260,70),'退出本次匹配',kind='secondary')


def friend_entry(a):
    menu_cards(a,'好友同玩',(
        ('创建房间','邀请好友同桌','friend-room'),('加入房间','输入六位房间号','add'),
        ('最近房间','查看最近的牌局','replay'),
    ),'创建房间')


def create_room(a):
    panel_base(a,'创建房间','房主建房')
    x, span = round(a.width*.123), round(a.width*.754)
    for i,(title, choices) in enumerate((('玩法',('经典叫分','二人让牌','2v2 组队','四人两副牌')),
                                         ('局数',('4 局','8 局','12 局')),
                                         ('房间权限',('房号可加入','仅邀请好友')))):
        y=232+i*120
        a.label(title,(x+4,y+8,148,62),30,title+'项目',font='title',align='left')
        cell=(span-169-12*(len(choices)-1))//len(choices)
        for j, choice in enumerate(choices):
            left=x+169+j*(cell+12)
            a.button(choice,(left,y,cell,64),title+'·'+choice,kind='primary' if j==0 else 'secondary')
    a.button('创建房间',(a.width/2-130,611,260,70),'完成建房')


def join_room(a):
    panel_base(a,'加入房间','房号输入')
    cx=a.width/2
    a.label('请输入六位房间号',(cx-230,210,460,48),32,'房号录入提示',font='title')
    for i, value in enumerate(('1','2','0','8','—','—')):
        x=cx-231+i*78
        a.solid((x,274,72,75),'#c6a571',12)
        a.solid((x+3,277,66,69),'#235a47' if i==4 else '#fffbeb',9)
        a.label(value,(x+8,285,56,50),33,f'第 {i+1} 位房号',color=IVORY if i==4 else JADE)
    for i, value in enumerate(('1','2','3','4','5','6','7','8','9','清空','0','删除')):
        x=cx-218+(i%3)*148
        y=375+(i//3)*55
        a.button(value,(x,y,138,50),'六位房号键盘 '+value,kind='secondary')
    a.button('加入房间',(cx-120,610,240,69),'房号不足六位时禁用',kind='disabled')


def waiting(a):
    panel_base(a,'好友房等待','好友房等待')
    x, span = round(a.width*.125), round(a.width*.75)
    a.label('房号 120806 · 经典叫分 · 4 局',(x+7,200,span-14,48),28,'当前房间信息')
    w=(span-38)//3
    for i,(name,status,symbol) in enumerate((('玉绿道童','房主 · 已准备',None),('桃花女修','未准备',None),('空座','邀请好友','add'))):
        left=x+i*(w+19)
        a.patch(a.index['skins']['item-normal'],(left,260,w,316),'等待席位·'+name)
        if symbol:
            icon(a,symbol,(left+w/2-54,336,108,105),'空位邀请标识')
        else:
            player(a,name,(left+20,277,w-40,198),'房间玩家·'+name)
        a.label(name,(left+12,466,w-24,45),32,name+'座位名',font='title')
        a.label(status,(left+12,513,w-24,29),22,name+'准备状态')
    a.button('复制房号',(a.width/2-239,612,218,67),'复制当前房间号码',kind='secondary')
    a.button('邀请好友',(a.width/2+19,612,218,67),'好友房邀请入口')


def invite(a):
    panel_base(a,'邀请好友','邀请好友')
    x, span = round(a.width*.155), round(a.width*.69)
    for i,(name,status,cta) in enumerate((('桃花女修','在线','邀请'),('葫芦长者','邀请已送达','已邀请'),('玉绿道童','离线','暂不可邀请'))):
        y=231+i*119
        a.patch(a.index['skins']['list-row-normal'],(x,y,span,97),name+'好友信息')
        player(a,name,(x+34,y+7,84,84),name+'好友头像','portrait')
        a.label(name,(x+132,y+13,210,40),30,name+'好友昵称',font='title',align='left')
        a.label(status,(x+133,y+54,220,27),22,name+'在线状态',align='left')
        a.button(cta,(x+span-236,y+16,189,66),name+'邀请按钮',kind='primary' if i==0 else 'disabled')
    a.button('分享房号',(a.width/2-126,616,252,67),'分享当前房间号码',kind='secondary')


def deal_bid(a):
    cx=a.width/2
    table_base(a,'发牌与叫地主',50,1)
    for x, name in ((70,'桃花女修'),(a.width-265,'葫芦长者')):
        player(a,name,(x,216,195,218),'本局等待叫分角色 '+name)
        message(a,name,(x,425,195,51),'牌友名称 '+name,26)
    cover=a.index['icons']['card-back-cny']
    for i in range(3):
        a.sprite(cover,(cx-98+i*66,180,62,89),f'未公开底牌第 {i+1} 张')
    message(a,'轮到你叫分',(cx-145,292,290,66),'经典叫分待操作提示',36)
    for i, value in enumerate(('不叫','1 分','2 分','3 分')):
        a.button(value,(cx-316+i*162,485,146,68),'叫地主操作 '+value,kind='secondary' if i<3 else 'primary')
    player(a,'玉绿道童',(77,615,110,129),'尚未确定地主的本方头像','portrait')
    hand(a,CLASSIC_HAND)


def first_login(a):
    login(a,consent=False)


SCREENS = {
    '01-launch-login': first_login, '02-lobby': lobby, '03-classic-select': classic_select,
    '04-stakes-select': stakes, '05-matchmaking': matching, '06-friend-room-entry': friend_entry,
    '07-create-room': create_room, '08-join-room': join_room, '09-room-waiting': waiting,
    '10-invite-friends': invite, '11-deal-bid': deal_bid,
}
