"""Authored screen compositions for competitive play, challenges and appearance."""

from launch_art.collections import panel_base, ranked
from launch_art.front_door import character_select, wardrobe
from launch_art.progression import puzzle, three_rounds
from launch_art.table import card_row, hand, message, own_seat, seat, table_base


INK = '#244438'
JADE = '#287158'
PAPER = '#fff3d4'
GOLD = '#b68536'
RED = '#a5442e'


def ico(a, key, box, context):
    a.sprite(a.index['icons'][key], box, context)


def title(a, text, box, size=34, *, left=False, color=INK):
    a.label(text, box, size, text, color=color, font='title', align='left' if left else 'center')


def label(a, text, box, size=24, *, left=False, color=INK):
    a.label(text, box, size, text, color=color, align='left' if left else 'center')


def content(a):
    left = round(a.width*.115)
    return left, a.width-2*left


def panel(a, rect, purpose, selected=False):
    a.patch(a.index['skins']['item-selected' if selected else 'item-normal'], rect, purpose)


def ribbon(a, rect, purpose):
    a.patch(a.index['skins']['list-row-normal'], rect, purpose)


def rank_progress(a):
    panel_base(a,'段位赛季进度','排位赛季道境养成')
    x,w=content(a)
    title(a,'本赛季段位与奖励',(x+23,190,w-46,52),38,left=True)
    label(a,'紫霄排位  ·  当前积分 1280',(x+26,243,w-52,35),24,left=True)
    gap=13
    tile=(w-3*gap)//4
    for i,(name, blurb, state, badge) in enumerate((
        ('元婴境','1000 积分','已达成','rank-tier-4'),
        ('化神境','1200 积分','奖励可领','rank-tier-5'),
        ('炼虚境','1500 积分','尚未达成','rank-tier-6'),
        ('渡劫境','1800 积分','尚未达成','rank-tier-7'),
    )):
        xx=x+i*(tile+gap)
        panel(a,(xx,300,tile,248),name+'进度节点',i==1)
        ico(a,badge,(xx+tile/2-60,322,120,108),name+'道境徽章')
        color=PAPER if i==1 else INK
        label(a,name,(xx+12,436,tile-24,39),26,color=color)
        label(a,blurb,(xx+12,480,tile-24,36),23,color=color)
        label(a,state,(xx+10,556,tile-20,38),24,color=JADE if i<2 else INK)
    a.button('领取奖励',(a.width/2-137,622,274,60),'领取当前道境奖励')


def rank_result(a):
    panel_base(a,'排位结算','紫霄排位获胜')
    x,w=content(a)
    left=w*.42
    panel(a,(x+12,214,left-23,421),'新排位段位展示')
    ico(a,'rank-tier-5',(x+left*.5-95,244,190,179),'升入化神境徽章')
    title(a,'晋升化神境',(x+35,444,left-70,62),39)
    label(a,'恭喜晋段',(x+34,522,left-68,51),25,color=JADE)
    rx=x+left+19
    right=w-left-32
    title(a,'紫霄排位 · 获胜',(rx+8,226,right-18,65),38,left=True)
    for i,(name, value) in enumerate((('竞技积分','+32'),('当前积分','1280'),('星级变化','+1 星'))):
        y=314+i*85
        ribbon(a,(rx,y,right,73),name+'分数底板')
        label(a,name,(rx+43,y+13,right*.50,47),25,left=True)
        label(a,value,(rx+right*.59,y+12,right*.27,48),29,color=JADE)
    a.button('返回大厅',(rx,609,(right-13)/2,67),'排位结算返回',kind='secondary')
    a.button('继续排位',(rx+(right+13)/2,609,(right-13)/2,67),'继续排位')


def tour_lobby(a):
    panel_base(a,'赛事大厅','当前赛事入口')
    x,w=content(a)
    gap=19
    card=(w-2*gap)/3
    events=(
        ('仙门大奖赛','三轮晋级','trophy','可报名'),
        ('五关翻倍闯关赛','五关逐级翻倍','icon-tournament-ticket','开放中'),
        ('定局杯赛','打立出局 · 三副决赛','icon-jj-swiss-cup','满员开赛'),
    )
    for i,(name, blurb, art, gate) in enumerate(events):
        xx=x+i*(card+gap)
        panel(a,(xx,215,card,350),name+'赛事卡片',i==0)
        ico(a,art,(xx+card/2-73,245,146,145),name+'专属赛事标识')
        color=PAPER if i==0 else INK
        title(a,name,(xx+25,401,card-50,53),32,color=color)
        label(a,blurb,(xx+25,477,card-50,40),23,color=color)
        label(a,gate,(xx+25,575,card-50,35),23,color=JADE)
    a.button('查看赛事',(a.width/2-120,626,240,61),'查看所选比赛')


def tour_waiting(a):
    panel_base(a,'赛事候场晋级','三轮赛晋级候场')
    x,w=content(a)
    split=round(w*.43)
    panel(a,(x,217,split-19,433),'晋级等待计时版')
    ico(a,'timer',(x+split/2-76,242,141,128),'下一轮开始计时')
    title(a,'00:18',(x+25,380,split-70,67),51)
    label(a,'复赛开赛倒计时',(x+26,460,split-70,47),25)
    label(a,'当前候场  5 / 6',(x+26,535,split-70,41),25,color=JADE)
    xx=x+split+16
    right=w-split-18
    title(a,'仙门大奖赛 · 已晋级',(xx+12,221,right-24,52),36,left=True)
    for i,(key,val) in enumerate((('轮次','复赛 · 2 倍'),('初赛名次','第 2 名'),('累计积分','860 分'))):
        yy=290+i*90
        ribbon(a,(xx,yy,right,76),key+'候场数据底板')
        label(a,key,(xx+30,yy+15,right*.40,46),24,left=True)
        label(a,val,(xx+right*.55,yy+12,right*.35,51),26,color=JADE)
    a.button('取消报名',(xx+(right-226)/2,604,226,65),'退出候场',kind='secondary')


def tour_result(a):
    panel_base(a,'赛事成绩','仙门大奖赛成绩')
    x,w=content(a)
    hero=w*.39
    ico(a,'trophy',(x+hero/2-114,214,228,209),'冠军奖杯')
    title(a,'仙门大奖赛冠军',(x+25,426,hero-50,57),37)
    label(a,'第 1 名',(x+30,501,hero-60,60),38,color=JADE)
    xx=x+hero+20
    right=w-hero-30
    for i,(key,val,icon) in enumerate((('总积分','2,480','rank'),('大师分','+60','star'),('仙门奖券','+12','icon-tournament-ticket'))):
        yy=234+i*108
        ribbon(a,(xx,yy,right,88),key+'奖励明细底板')
        ico(a,icon,(xx+36,yy+13,61,62),key+'奖励图标')
        label(a,key,(xx+109,yy+14,right*.41,60),26,left=True)
        label(a,val,(xx+right*.69,yy+14,right*.24,60),31,color=JADE)
    a.button('返回大厅',(xx,587,(right-16)/2,73),'赛事结算返回',kind='secondary')
    a.button('领取奖励',(xx+(right+16)/2,587,(right-16)/2,73),'领取冠军奖励')


def puzzle_play(a):
    cx=a.width/2
    table_base(a,'残局挑战',0,1)
    seat(a,'left','桃花女修','农民',5)
    seat(a,'right','葫芦长者','农民',2,warning=True)
    own_seat(a,'地主',7)
    message(a,'第 8 关 · 三带二控尾',(cx-218,183,436,62),'当前残局关卡',32)
    message(a,'目标 · 率先出完手牌',(cx-207,256,414,49),'残局获胜目标',26)
    card_row(a,('hearts-Q','clubs-Q','diamonds-Q','clubs-4','spades-4'),cx,322,(86,115),79,'对手已出 3 张 Q 带一对 4')
    for i,(text,kind) in enumerate((('悔牌一步','secondary'),('重开本关','secondary'),('提示','secondary'),('出牌','primary'))):
        a.button(text,(cx-345+i*177,496,159,64),'残局操作 · '+text,kind=kind)
    hand(a,('clubs-A','hearts-A','spades-K','clubs-K','hearts-K','clubs-7','diamonds-7'),picked=(2,3,4,5,6))


def puzzle_result(a):
    panel_base(a,'残局结果','道门残局塔通关')
    cx=a.width/2
    ico(a,'icon-puzzle-tower',(cx-106,206,212,167),'残局通关塔标识')
    title(a,'第 8 关挑战成功',(cx-304,385,608,56),46)
    for i in range(3):
        ico(a,'star',(cx-109+i*76,450,64,63),f'通关评价第 {i+1} 星')
    ribbon(a,(cx-230,527,460,70),'首次通关奖励条')
    ico(a,'coin',(cx-182,539,48,46),'铜钱奖励图标')
    label(a,'首通奖励　1,600 铜钱',(cx-121,536,310,48),25)
    a.button('重玩本关',(cx-260,614,241,66),'再次挑战当前残局',kind='secondary')
    a.button('下一关',(cx+19,614,241,66),'进入下一道残局')


def character_detail(a):
    panel_base(a,'角色详情','玉绿道童角色详情')
    x,w=content(a)
    actor=a.index['actors']['daotong']
    split=round(w*.40)
    panel(a,(x,212,split,445),'玉绿道童独立立绘板')
    a.sprite(actor['master'],(x+14,226,split-28,350),'玉绿道童原画全身')
    label(a,'玉绿道童',(x+16,590,split-32,46),29)
    xx=x+split+24
    right=w-split-23
    title(a,'玉绿道童',(xx+5,222,right-10,67),46,left=True)
    label(a,'青云衣 · 已拥有',(xx+6,302,right-12,43),24,left=True,color=JADE)
    label(a,'牌桌表情',(xx+6,364,right-12,45),26,left=True)
    gap=(right-15)/4
    for i,(key, name) in enumerate((('smile','微笑'),('laugh','大笑'),('thinking','沉思'),('angry','生气'))):
        left=xx+i*gap
        path=actor['expressions'][key]
        a.sprite(path,(left+8,421,gap-16,102),name+'独立角色表情')
        label(a,name,(left+4,522,gap-8,32),21)
    a.button('试听',(xx,605,(right-16)/2,64),'试听角色语音',kind='secondary')
    a.button('使用角色',(xx+(right+16)/2,605,(right-16)/2,64),'设为当前牌桌角色')


def product_art(a, name, box):
    if name=='玉绿牌背':
        a.sprite('assets/ui/cards-source/back-jade.png',box,'玉绿牌背商品源图')
    elif name=='葫芦表情包':
        a.sprite(a.index['actors']['hulu']['expressions']['laugh'],box,'葫芦长者表情商品原图')
    elif name=='桃花桌布':
        a.sprite(a.index['tables']['peach'],box,'桃花桌布独立牌桌原画')
    else:
        ico(a,{'三人头像框':'profile','记牌器':'icon-sort-rank','改名符':'token'}[name],box,name+'物品标识')


PRODUCTS=(
    ('三人头像框','主题外观','180 玉牌'),('玉绿牌背','牌面外观','120 玉牌'),('葫芦表情包','快捷表情','已拥有'),
    ('记牌器','牌桌辅助','牌局奖励'),('改名符','资料道具','已拥有'),('桃花桌布','牌桌外观','300 玉牌'),
)


def shop(a):
    panel_base(a,'商城','外观与表情商城')
    x,w=content(a)
    gap=15
    col=(w-2*gap)/3
    a.label('推荐 · 装扮 · 表情 · 道具',(x+10,179,w-20,44),25,'商城分类',align='left')
    for i,(item, group, value) in enumerate(PRODUCTS):
        xx=x+(i%3)*(col+gap)
        yy=230+(i//3)*178
        panel(a,(xx,yy,col,160),item+'商品卡',i==0)
        product_art(a,item,(xx+30,yy+27,col*.30,101))
        color=PAPER if i==0 else INK
        label(a,item,(xx+col*.40,yy+24,col*.55,47),26,left=True,color=color)
        label(a,group,(xx+col*.40,yy+65,col*.55,34),20,left=True,color=color)
        label(a,value,(xx+col*.40,yy+106,col*.55,33),22,left=True,color=color)
    a.button('查看详情',(a.width/2-125,615,250,67),'查看所选商品详情')


def item_detail(a):
    panel_base(a,'商品详情','玉绿牌背外观购买确认')
    x,w=content(a)
    split=round(w*.40)
    panel(a,(x,210,split-10,446),'牌背商品原尺寸展示板')
    product_art(a,'玉绿牌背',(x+21,236,split-52,348))
    title(a,'玉绿牌背',(x+21,581,split-52,54),32)
    xx=x+split+24
    right=w-split-25
    title(a,'玉绿牌背',(xx+5,231,right-10,62),42,left=True)
    label(a,'购买后可在装扮页启用。',(xx+6,307,right-12,47),26,left=True)
    label(a,'数量      −      1      ＋',(xx+6,385,right-12,48),29,left=True)
    ribbon(a,(xx,449,right,77),'商品价格与当前余额底板')
    ico(a,'token',(xx+30,460,51,51),'玉牌定价图标')
    label(a,'120 玉牌',(xx+90,462,right*.38,46),26,left=True,color=JADE)
    label(a,'余额 680',(xx+right*.61,462,right*.32,46),24)
    a.button('取消',(xx,589,(right-17)/2,73),'退出商品确认',kind='secondary')
    a.button('确认购买',(xx+(right+17)/2,589,(right-17)/2,73),'确认购买玉绿牌背')


def wallet(a):
    panel_base(a,'货币与兑换','铜钱与玉牌兑换')
    x,w=content(a)
    for i,(name,current,key) in enumerate((('铜钱','12,800','coin'),('玉牌','680','token'))):
        ww=(w-20)/2
        xx=x+i*(ww+20)
        ribbon(a,(xx,208,ww,89),name+'动态余额底板')
        ico(a,key,(xx+35,218,68,68),name+'货币图标')
        label(a,name,(xx+114,221,111,57),26,left=True)
        label(a,current,(xx+ww*.53,219,ww*.37,59),32,color=JADE)
    title(a,'兑换档位',(x+9,314,w-18,45),31,left=True)
    tile=(w-42)/4
    for i,(name,cost,key) in enumerate((('铜钱 ×1,000','100 玉牌','coin'),('铜钱 ×5,000','500 玉牌','coin'),
                                         ('铜钱 ×10,000','1,000 玉牌','coin'),('玉牌 ×20','查看说明','token'))):
        xx=x+i*(tile+14)
        panel(a,(xx,369,tile,203),name+'兑换档位',i==0)
        ico(a,key,(xx+tile/2-38,387,76,75),name+'兑换图标')
        color=PAPER if i==0 else INK
        label(a,name,(xx+10,466,tile-20,42),24,color=color)
        label(a,cost,(xx+10,520,tile-20,28),21,color=color)
    a.button('确认兑换',(a.width/2-126,615,252,69),'开始所选档位兑换')


def inventory(a):
    panel_base(a,'背包','现有物品和使用入口')
    x,w=content(a)
    tile=(w-42)/4
    items=(('记牌器','×3'),('改名符','×1'),('玉绿牌背','已拥有'),('葫芦表情包','已拥有'))
    title(a,'全部物品',(x+14,198,w-28,47),35,left=True)
    for i,(name,count) in enumerate(items):
        xx=x+i*(tile+14)
        panel(a,(xx,265,tile,261),name+'背包格',i==0)
        product_art(a,name,(xx+37,289,tile-74,117))
        color=PAPER if i==0 else INK
        label(a,name,(xx+13,424,tile-26,43),27,color=color)
        label(a,count,(xx+13,484,tile-26,31),23,color=color)
    label(a,'记牌器　·　可在支持的牌桌查看已公开的牌型信息',(x+12,547,w-24,40),24)
    a.button('使用',(a.width/2-113,614,226,69),'使用所选背包道具')


def profile(a):
    panel_base(a,'个人资料','牌友个人名片与战绩')
    x,w=content(a)
    left=round(w*.38)
    panel(a,(x,219,left,426),'玩家头像名片')
    a.sprite(a.index['skins']['portrait-selected'],(x+left/2-84,239,168,173),'玉绿边饰头像框')
    a.sprite(a.index['actors']['daotong']['expressions']['smile'],(x+left/2-79,244,158,162),'云游小道头像')
    title(a,'云游小道',(x+25,418,left-50,62),40)
    label(a,'ID  120806',(x+25,491,left-50,41),26)
    label(a,'称号 · 青云牌友',(x+25,551,left-50,43),25,color=JADE)
    xx=x+left+24
    right=w-left-22
    title(a,'牌局战绩',(xx+10,232,right-20,60),39,left=True)
    for i,(key,val,icon) in enumerate((('对局','168','classic'),('胜场','92','trophy'),('当前段位','化神境','rank-tier-5'))):
        yy=306+i*85
        ribbon(a,(xx,yy,right,71),key+'个人战绩条')
        ico(a,icon,(xx+34,yy+8,50,53),key+'图标')
        label(a,key,(xx+96,yy+12,right*.39,45),25,left=True)
        label(a,val,(xx+right*.66,yy+12,right*.25,45),27,color=JADE)
    a.button('编辑资料',(xx+right-232,592,223,70),'打开资料编辑')


SCREENS = {
    '23-ranked-lobby': ranked,
    '24-ranked-progress': rank_progress,
    '25-ranked-result': rank_result,
    '26-tournament-lobby': tour_lobby,
    '27-tournament-detail': three_rounds,
    '28-tournament-waiting': tour_waiting,
    '29-tournament-result': tour_result,
    '30-puzzle-select': puzzle,
    '31-puzzle-play': puzzle_play,
    '32-puzzle-result': puzzle_result,
    '33-character-select': character_select,
    '34-character-detail': character_detail,
    '35-wardrobe': wardrobe,
    '36-shop': shop,
    '37-item-detail': item_detail,
    '38-wallet': wallet,
    '39-inventory': inventory,
    '40-player-profile': profile,
}
