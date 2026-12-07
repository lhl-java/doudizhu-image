"""Social, support, table utilities and shared-control art."""
from launch_art.collections import panel_base, spring_event
from launch_art.table import CLASSIC_HAND, hand, own_seat, seat, table_base
from launch_art.full_states import cards as state_cards

JADE = '#234438'
CREAM = '#fff4d7'
SAND = '#f4e8c9'
GREY = '#57685b'


def ic(a, key, rect, purpose):
    a.sprite(a.index['icons'][key], rect, purpose)


def inner(a):
    return round(a.width*.126), round(a.width*.748)


def frame(a, box, purpose, selected=False):
    a.patch(a.index['skins']['item-selected' if selected else 'item-normal'], box, purpose)


def label(a, text, box, size, purpose, *, left=False, color=JADE, title=False):
    a.label(text,box,size,purpose,color=color,font='title' if title else 'body',
            align='left' if left else 'center')


def action(a, text, y=617, width=237, kind='primary'):
    a.button(text,(a.width/2-width/2,y,width,64),text,kind=kind)


def avatar(a, actor, rect, purpose):
    a.sprite(a.index['actors'][actor]['expressions']['smile'], rect, purpose)


def friends(a):
    panel_base(a,'好友与消息','好友')
    x,w=inner(a)
    for i,(name,actor,status,cta) in enumerate((
        ('桃花牌友','taohua','在线','邀请'),('云中客','daotong','在线','邀请'),
        ('葫芦长者','hulu','离线','查看资料'),
    )):
        y=220+i*119
        a.patch(a.index['skins']['list-row-normal'],(x,y,w,99),name+'好友行')
        avatar(a,actor,(x+42,y+9,86,82),name+'头像')
        label(a,name,(x+145,y+12,240,40),29,name+'昵称',left=True,title=True)
        label(a,status,(x+145,y+54,200,29),22,name+'在线状态',left=True)
        a.button(cta,(x+w-230,y+18,180,63),name+'好友操作',kind='secondary')
    action(a,'添加好友')


def leaderboard(a):
    panel_base(a,'仙榜排行','仙榜排行')
    x,w=inner(a)
    label(a,'全服铜钱榜',(x+11,197,w*.40,43),34,'排行榜排序类型',left=True,title=True)
    label(a,'铜钱降序 · 同余额比较胜场',(x+w*.52,201,w*.47,38),23,'榜单数据排序',color=GREY)
    examples = (
        ('青篱','渡劫境',7,52800,83,120),
        ('竹露','炼虚境',6,48100,76,102),
        ('葫芦长者','化神境',5,48100,69,104),
        ('桃花牌友','元婴境',4,46000,63,94),
        ('玉绿道童','炼虚境',6,42200,56,86),
    )
    for i,(name,realm,tier,beans,wins,games) in enumerate(examples):
        y=250+i*75
        own=i==4
        a.patch(a.index['skins']['list-row-selected' if own else 'list-row-normal'],
                (x,y,w,67),f'第{i+1}名排行')
        color=JADE
        label(a,f'{i+1:02d}',(x+49,y+7,59,52),28,name+'名次',color=color,title=True)
        ic(a,f'rank-tier-{tier}',(x+111,y+6,53,54),name+'真实道境徽章')
        label(a,name,(x+179,y+5,w*.23,54),27,name+'昵称',left=True,color=color)
        label(a,realm,(x+w*.42,y+5,w*.14,54),23,name+'当前道境',color=color)
        label(a,f'{beans:,} 铜钱',(x+w*.55,y+5,w*.18,54),25,name+'排行铜钱余额',color=color)
        label(a,f'{wins}胜/{games}局',(x+w*.73,y+5,w*.14,54),22,name+'胜场与对局',color=color)
        label(a,'我' if own else '道友',(x+w*.865,y+5,w*.075,54),22,name+'榜单身份',color=color)
    a.button('刷新',(x+w-192,627,182,56),'刷新排行榜',kind='secondary')


def track(a,x,y,w,p):
    a.solid((x,y,w,13),'#d6c399',6)
    a.solid((x,y,max(1,round(w*p)),13),'#39836a',6)


def missions(a):
    panel_base(a,'任务与成就','任务')
    x,w=inner(a)
    for i,(name,icon,status,p,cta) in enumerate((
        ('完成 1 局对局','classic','1 / 1',1,'领取'),
        ('赢得 3 场胜利','trophy','2 / 3',2/3,'继续对局'),
        ('邀请牌友同玩','friends','0 / 1',0,'邀请好友'),
    )):
        y=219+i*121
        frame(a,(x,y,w,105),name+'任务卡')
        ic(a,icon,(x+26,y+17,74,70),name+'任务标志')
        label(a,name,(x+124,y+11,w-460,39),28,name+'任务标题',left=True)
        label(a,status,(x+124,y+53,86,31),20,name+'任务进度')
        track(a,x+221,y+64,w-516,p)
        a.button(cta,(x+w-236,y+19,192,67),name+'任务操作',kind='primary' if i==0 else 'secondary')
    label(a,'领取记录',(x+29,612,190,43),25,'任务领取历史入口',left=True)


def signin(a):
    panel_base(a,'签到福利','自愿签到')
    x,w=inner(a)
    gap=8
    cell=(w-6*gap)//7
    for i,day in enumerate('一二三四五六日'):
        xx=x+i*(cell+gap)
        a.solid((xx,239,cell,247),'#c7a46b',15)
        a.solid((xx+3,242,cell-6,241),'#246250' if i==2 else '#faf0d7',12)
        color=CREAM if i==2 else JADE
        label(a,'周'+day,(xx+8,266,cell-16,35),25,'日期',color=color)
        ic(a,'check' if i<2 else 'gift' if i==6 else 'coin',(xx+15,313,cell-30,79),'当日签到奖励')
        label(a,'已领取' if i<2 else '今日' if i==2 else '未到',
              (xx+8,416,cell-16,32),22,'当日签到状态',color=color)
    label(a,'今日奖励 · 铜钱 ×100',(x,531,w,47),27,'当日领取详情')
    action(a,'领取今日福利')


def mail(a):
    panel_base(a,'邮件通知','邮件')
    x,w=inner(a)
    left=round(w*.36)
    for i,(name,flag) in enumerate((('春节奖励','有附件'),('好友邀请','未读'),('道场公告','已读'))):
        y=220+i*110
        selected=i==0
        frame(a,(x,y,left,91),name+'邮件行',selected)
        ic(a,'mail',(x+23,y+17,51,58),name+'邮件图标')
        color=CREAM if selected else JADE
        label(a,name,(x+84,y+10,left-111,39),27,name+'标题',left=True,color=color)
        label(a,flag,(x+86,y+51,left-112,26),21,name+'邮件状态',left=True,color=color)
    right=x+left+31
    span=w-left-31
    frame(a,(right,220,span,359),'当前邮件正文卡')
    label(a,'春节奖励',(right+36,244,span-72,53),36,'选中邮件标题',left=True,title=True)
    label(a,'你的新春牌局奖励已送达。',(right+36,327,span-72,46),27,'选中邮件正文',left=True)
    ic(a,'coin',(right+29,405,73,74),'邮件铜钱附件')
    label(a,'铜钱 ×800',(right+122,416,span-165,51),31,'邮件附件数量',left=True)
    a.button('删除',(right+18,609,168,67),'删除当前邮件',kind='secondary')
    a.button('领取附件',(right+span-218,609,199,67),'领取当前邮件附件')


def settings(a):
    panel_base(a,'系统设置','系统设置')
    x,w=inner(a)
    for i,(name,ui,result) in enumerate((('背景音乐','sound','开启'),('牌局音效','sound','开启'),
                                         ('振动反馈','toggle','关闭'),('画质','quality','高清'),('语言','locale','简体中文'))):
        y=216+i*72
        a.solid((x,y,w,62),SAND,10)
        label(a,name,(x+29,y+8,190,47),26,name+'设置标签',left=True)
        if ui=='sound':
            track(a,x+278,y+29,w-526,.67 if i==0 else .85)
            label(a,'65%' if i==0 else '85%',(x+w-156,y+10,114,43),25,name+'当前音量')
        elif ui=='toggle':
            a.sprite(a.index['controls']['toggle-off'],(x+w-148,y+9,110,45),'关闭的振动开关')
            label(a,result,(x+w-254,y+10,80,43),22,'振动状态')
        else:
            label(a,result,(x+w-184,y+8,142,47),25,name+'当前值')
    action(a,'保存设置')


def reader(a,title,topics,heading,body,cta):
    panel_base(a,title,title)
    x,w=inner(a)
    left=min(int(w*.34),386)
    for i,topic in enumerate(topics):
        a.button(topic,(x,218+i*69,left,58),topic+'左侧目录',kind='primary' if i==0 else 'secondary')
    xx=x+left+30
    width=w-left-30
    frame(a,(xx,218,width,360),heading+'阅读卡')
    label(a,heading,(xx+46,246,width-92,56),35,heading+'正文标题',left=True,title=True)
    for i,line in enumerate(body):
        label(a,line,(xx+46,325+i*51,width-88,43),24,heading+'正文',left=True)
    a.button(cta,(xx+width-242,610,212,67),cta,kind='secondary')


def help_rules(a):
    reader(a,'玩法规则与教学',('基础牌型','叫地主与抢地主','加倍与明牌','不洗牌','癞子与天地癞子'),
           '基础牌型',('单张、对子、三张是基础牌型。','顺子至少五张，2 和大小王不能组成顺子。','炸弹能压制普通牌型，王炸最大。'),'进入单机练习')


def support(a):
    reader(a,'公告与客服',('版本公告','活动说明','常见问题','提交反馈'),'春节版本公告',
           ('新春庭院、招财牌桌及春节牌背已开放。','如遇画面或牌局异常，可提交反馈。','反馈内容可以在处理记录中查看。'),'提交反馈')


def dialogs(a):
    panel_base(a,'通用弹窗状态','通用反馈')
    x,w=inner(a)
    cell=(w-36)//3
    for i,(title,desc,icon) in enumerate((
        ('确认','请确认当前操作','check'),('网络错误','检查网络后重试','network'),
        ('资源不足','请检查兑换条件','coin'),('获得奖励','奖励已送达','gift'),
        ('加载中','正在读取资源','refresh'),('暂无内容','稍后再来查看','inventory'),
    )):
        xx=x+(i%3)*(cell+18)
        yy=213+(i//3)*192
        frame(a,(xx,yy,cell,172),title+'反馈样式')
        ic(a,icon,(xx+cell/2-36,yy+13,72,67),title+'反馈标志')
        label(a,title,(xx+12,yy+83,cell-24,39),27,title+'状态名',title=True)
        label(a,desc,(xx+14,yy+119,cell-28,29),21,title+'反馈说明')
    action(a,'返回',kind='secondary')



def utility_table(a, title):
    table_base(a,title,100,2)
    seat(a,'left','桃花女修','农民',12)
    seat(a,'right','葫芦长者','地主',15)
    own_seat(a,'农民',len(CLASSIC_HAND))
    hand(a,CLASSIC_HAND)


def chat(a):
    utility_table(a,'对局聊天')
    cx=a.width/2
    a.patch(a.index['controls']['panel'],(cx-360,178,720,360),'牌桌快捷聊天纸绢窗')
    for i,(tab, key) in enumerate((('快捷语','chat'),('表情','emoji'),('语音','voice'))):
        xx=cx-301+i*206
        a.button(tab,(xx,207,192,57),tab+'聊天页签',kind='primary' if i==0 else 'secondary')
        ic(a,key,(xx+14,283,40,41),tab+'聊天标志')
    for i,phrase in enumerate(('打得不错！','合作愉快！','请稍等一下。')):
        xx=cx-291+i*198
        label(a,phrase,(xx+9,335,179,48),23,'快捷语 '+phrase)
    ic(a,'icon-emote-ingot',(cx-245,417,69,69),'飞行元宝入口')
    a.button('发送表情',(cx-100,431,200,63),'发送当前快捷表情')


def vote(a):
    utility_table(a,'解散投票')
    cx=a.width/2
    a.patch(a.index['controls']['panel'],(cx-351,180,702,381),'好友房投票底板')
    label(a,'桃花女修发起解散',(cx-276,209,552,57),35,'解散投票发起人',title=True)
    for i,(actor,name,status) in enumerate((('taohua','桃花女修','同意'),('hulu','葫芦长者','待投票'),('daotong','玉绿道童','待投票'))):
        x=cx-272+i*187
        avatar(a,actor,(x+39,274,93,68),name+'投票头像')
        label(a,name,(x,343,172,30),23,name+'投票人')
        label(a,status,(x,377,172,30),21,name+'投票状态')
    label(a,'剩余 25 秒',(cx-113,419,226,32),23,'解散投票倒计时')
    a.button('拒绝',(cx-209,474,193,62),'拒绝解散房间',kind='secondary')
    a.button('同意',(cx+16,474,193,62),'同意解散房间')


def counter(a):
    utility_table(a,'记牌与倍数')
    cx=a.width/2
    a.patch(a.index['controls']['panel'],(cx-370,185,740,373),'记牌和倍率详情纸绢窗')
    label(a,'尚未打出的点数',(cx-264,223,528,49),32,'记牌器当前读数',title=True)
    state_cards(a,{'visualBinding':{'cardsVariant':'counter'}},cx,287)
    label(a,'底分 100 · 叫分 ×1 · 加倍 ×2',(cx-281,397,562,44),25,'当前倍数的计算来源')
    a.button('关闭',(cx-100,474,200,64),'关闭倍数和记牌面板',kind='secondary')


def offline(a):
    panel_base(a,'单机练习','单机练习')
    x,w=inner(a)
    cell=(w-38)//3
    for i,(name,desc,icon) in enumerate((('入门','认识基本牌型','practice'),('进阶','练习跟牌和拆牌','classic'),
                                        ('挑战','提高出牌取舍','trophy'))):
        xx=x+i*(cell+19)
        frame(a,(xx,235,cell,283),'单机难度 '+name,i==0)
        ic(a,icon,(xx+cell/2-57,270,114,114),name+'难度图标')
        color=CREAM if i==0 else JADE
        label(a,name,(xx+20,399,cell-40,50),33,name+'难度名称',color=color,title=True)
        label(a,desc,(xx+18,457,cell-36,34),23,name+'练习提示',color=color)
    label(a,'无需网络 · 练习不结算铜钱',(x,541,w,42),25,'单机局规则',color=GREY)
    action(a,'开始练习')


def offline_live(a):
    utility_table(a,'单机练习 · 入门')
    cx=a.width/2
    a.solid((cx-242,255,484,92),(17,58,48,252),20)
    label(a,'轮到你出牌',(cx-225,266,450,43),34,'单机局当前回合',color=CREAM,title=True)
    label(a,'无需网络 · 与两位电脑牌友练习',(cx-221,312,442,26),21,'单机牌桌说明',color=CREAM)
    for i,(key, name) in enumerate((('提示','单机出牌提示'),('出牌','单机出牌'),('暂停','暂停本地牌局'))):
        a.button(key,(cx-265+i*180,482,169,64),name,kind='primary' if i==1 else 'secondary')


def skills(a):
    panel_base(a,'英雄能力与选择','英雄玩法')
    x,w=inner(a)
    rail=w*.59
    cell=(rail-10)//3
    for i, ident in enumerate(('daotong','taohua','hulu')):
        actor=a.index['actors'][ident]
        xx=x+i*(cell+5)
        frame(a,(xx,243,cell,332),actor['name']+'英雄卡',i==0)
        a.sprite(actor['master'],(xx+7,267,cell-14,207),actor['name']+'技能选择立绘')
        color=CREAM if i==0 else JADE
        label(a,actor['name'],(xx+8,470,cell-16,39),26,actor['name']+'英雄名称',color=color,title=True)
        label(a,('已选用','已拥有','未解锁')[i],(xx+8,514,cell-16,29),22,actor['name']+'选用状态',color=color)
    left=x+rail+24
    span=w-rail-24
    frame(a,(left,244,span,331),'英雄技能说明卡')
    ic(a,'skills',(left+span/2-47,264,94,88),'道童技能标识')
    label(a,'静心',(left+12,365,span-24,51),33,'技能名',title=True)
    label(a,'获得一次出牌提示',(left+19,432,span-38,39),24,'技能效果')
    label(a,'仅英雄玩法生效',(left+15,486,span-30,36),22,'技能适用范围',color=GREY)
    action(a,'选择角色')


def season_shop(a):
    panel_base(a,'赛季兑换','赛季外观兑换')
    x,w=inner(a)
    label(a,'玉牌 680',(x+29,199,w-58,41),28,'玉牌余额',left=True)
    wcell=(w-48)//4
    rewards=(
        (a.index['controls']['avatar-frame'],'青云头像框','120 玉牌'),
        ('assets/ui/cards-source/back-jade.png','玉绿牌背','120 玉牌'),
        (a.index['tables']['peach'],'桃花桌布','300 玉牌'),
        (a.index['actors']['hulu']['expressions']['smile'],'葫芦表情包','180 玉牌'),
    )
    for i,(file,name,price) in enumerate(rewards):
        xx=x+i*(wcell+16)
        frame(a,(xx,254,wcell,270),name+'赛季兑换卡',i==0)
        a.sprite(file,(xx+15,274,wcell-30,122),name+'可兑换预览')
        color=CREAM if i==0 else JADE
        label(a,name,(xx+12,410,wcell-24,47),27,name+'外观名称',color=color,title=True)
        label(a,price,(xx+10,459,wcell-20,32),22,name+'兑换成本',color=color)
    action(a,'兑换选中外观')


def growth(a):
    panel_base(a,'成就与成长手册','成长')
    x,w=inner(a)
    frame(a,(x,221,w,154),'当前成长阶段')
    ic(a,'star',(x+32,247,91,89),'成长等级现有标识')
    label(a,'青云牌友 · 成长等级 4',(x+149,247,w-206,42),31,'当前成长等级',left=True,title=True)
    track(a,x+150,301,w-255,.70)
    label(a,'成长值 70 / 100',(x+151,315,w-204,30),21,'当前成长数值',left=True)
    cell=(w-40)//3
    for i,(name,status,icon) in enumerate((('初试身手','已领取','check'),('累计对局','可领取','trophy'),('牌技进阶','未达到','lock'))):
        xx=x+i*(cell+20)
        frame(a,(xx,411,cell,164),name+'成长节点',i==1)
        ic(a,icon,(xx+15,453,64,65),name+'状态图标')
        color=CREAM if i==1 else JADE
        label(a,name,(xx+90,436,cell-110,39),27,name+'节点',left=True,color=color)
        label(a,status,(xx+90,485,cell-110,38),22,name+'领奖状态',left=True,color=color)
    action(a,'领取奖励')


def account(a):
    reader(a,'账号与版本通知',('切换账号','用户协议','隐私说明','检查版本','资源下载'),'账号与资源',
           ('切换账号后将返回登录页。','已下载的美术资源会保留。','可在此查看版本与资源更新。'),'检查更新')


def components(a):
    panel_base(a,'控件状态规范','公共控件')
    x,w=inner(a)
    cell=(w-25)//2
    for i,(key,name) in enumerate((('primary-normal','主要按钮'),('tab-selected','页签选中'),
                                   ('input-focus','输入焦点'),('primary-disabled','主要按钮禁用'))):
        xx=x+(i%2)*(cell+25)
        yy=223+(i//2)*147
        frame(a,(xx,yy,cell,127),name+'控件容器')
        a.sprite(a.index['controls'][key],(xx+27,yy+12,cell*.49,99),name+'真实控件图')
        label(a,name,(xx+cell*.53,yy+34,cell*.42,52),26,name+'状态名',left=True)
    a.sprite(a.index['controls']['checkbox-on'],(x+62,544,82,64),'勾选控件')
    label(a,'已勾选',(x+146,552,143,46),24,'勾选状态',left=True)
    track(a,x+w-402,571,326,.69)
    action(a,'返回',kind='secondary')


def card_showcase(a):
    panel_base(a,'牌面身份与特效','牌面与特效')
    x,w=inner(a)
    for i,(key,text) in enumerate((('spades-A','黑桃'),('hearts-K','红桃'),('clubs-10','梅花'),
                                   ('diamonds-7','方片'),('joker-big','大王'),('joker-small','小王'))):
        cell=w/6
        xx=x+i*cell
        a.sprite(a.index['cards'][key],(xx+cell/2-52,213,104,146),text+'完整牌面')
        label(a,text,(xx+8,361,cell-16,40),24,text+'牌面说明')
    samples=(('assets/ui/cards-source/back-jade.png','玉绿牌背'),('assets/ui/cards-source/landlord.png','地主'),
             ('assets/ui/cards-source/farmer.png','农民'),(a.index['icons']['bomb'],'炸弹'),
             (a.index['icons']['rocket'],'王炸'),('assets/ui/cards-source/spring.png','春天'))
    for i,(file,text) in enumerate(samples):
        cell=w/6
        xx=x+i*cell
        a.sprite(file,(xx+cell/2-56,413,112,111),text+'独立纹理')
        label(a,text,(xx+8,532,cell-16,43),24,text+'含义')
    action(a,'返回',kind='secondary')


SCREENS = {
    '41-friends': friends, '42-leaderboard': leaderboard, '43-daily-missions': missions, '44-sign-in': signin,
    '45-events': spring_event, '46-mail': mail, '47-settings': settings, '48-help-rules': help_rules,
    '49-support-notices': support, '50-shared-dialogs': dialogs, '51-common-components': components,
    '52-card-and-effects': card_showcase, '53-table-chat': chat, '54-disband-vote': vote,
    '55-card-counter': counter, '56-offline': offline, '57-hero-skills': skills,
    '58-season-shop': season_shop, '59-achievements-growth': growth, '60-account-notices': account,
}
