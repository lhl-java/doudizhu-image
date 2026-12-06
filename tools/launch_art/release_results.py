"""Complete launch settlement layouts for confirmed non-classic modes."""
from launch_art.collections import panel_base
from launch_art.table import CLASSIC_HAND, IVORY, bottom_cards, hand, message, own_seat, seat, table_base

GREEN = "#21483a"
RED = "#923e2a"


def outcome(a, title, summary, right_title, art, rows, follow_up):
    panel_base(a,title,title)
    w=a.width
    left=round(w*.121)
    right=round(w*.875)
    column=round(w*.29)
    a.patch(a.index["skins"]["item-normal"],(left,204,column,387),"胜负身份纸绢卡")
    file=a.index["icons"][art]
    a.sprite(file,(left+column/2-91,232,182,178),"结算规则图形 "+art)
    a.label(summary[0],(left+23,434,column-46,53),36,"本桌胜负状态",font="title")
    a.label(summary[1],(left+23,492,column-46,56),25,"当前结算倍率与判胜原因")
    x=left+column+27
    width=right-x
    a.label(right_title,(x+21,202,width-42,48),31,"分数说明",font="title",align="left")
    for i,(who,identity,icon,total) in enumerate(rows):
        y=259+i*76
        frame="list-row-selected" if i==0 else "list-row-normal"
        a.patch(a.index["skins"][frame],(x,y,width,66),who+"结算底栏")
        a.sprite(icon,(x+35,y+7,55,52),who+"对局身份图标")
        a.label(who,(x+100,y+7,width*.35-94,51),25,who+"昵称",align="left")
        a.label(identity,(x+width*.37,y+7,width*.29,51),23,who+"本局身份")
        a.label(f"{total:+,}",(x+width*.71,y+7,width*.21,51),26,who+"铜钱变化",
                color=RED if total<0 else GREEN)
    a.button("返回大厅",(x,621,(width-17)/2,65),"本局结算后返回大厅",kind="secondary")
    a.button(follow_up,(x+(width+17)/2,621,(width-17)/2,65),"本局结算后继续对局")


def two_player_win(a):
    farmer="assets/ui/cards-source/farmer.png"
    landlord="assets/ui/cards-source/landlord.png"
    outcome(a,"二人极速结算",("农民胜","剩 2 张 · 让牌数 2"),"二人对局 · 底分 100 × 4","icon-mode-two-player",
            (("玉绿道童","农民",farmer,400),("葫芦长者","地主",landlord,-400)),"再来一局")


def team_double(a):
    blue=a.index["icons"]["badge-team-qinglong"]
    red=a.index["icons"]["badge-team-zhuque"]
    outcome(a,"2v2 组队结算",("双游完胜","青龙两人先后出完 · ×2"),"两队结算 · 底分 100 × 2","badge-team-qinglong",
            (("玉绿道童","青龙队",blue,200),("桃花女修","朱雀队",red,-200),
             ("葫芦长者","青龙队",blue,200),("庆典道童","朱雀队",red,-200)),"继续组队")


def four_player_settlement(a):
    farmer="assets/ui/cards-source/farmer.png"
    landlord="assets/ui/cards-source/landlord.png"
    outcome(a,"四人两副牌结算",("地主获胜","四王天王炸 · ×4"),"底分 100 × 8 · 一名地主对三名农民","icon-mode-four-player",
            (("玉绿道童","地主",landlord,2400),("桃花女修","农民",farmer,-800),
             ("葫芦长者","农民",farmer,-800),("庆典道童","农民",farmer,-800)),"再来一局")


def bottom_fortune(a):
    cx=a.width/2
    table_base(a,"经典 · 底牌奇缘",100,4)
    seat(a,"left","桃花女修","农民",17)
    seat(a,"right","葫芦长者","农民",17)
    keys=CLASSIC_HAND+("diamonds-8","diamonds-9","diamonds-10")
    own_seat(a,"地主",len(keys))
    bottom_cards(a,("diamonds-8","diamonds-9","diamonds-10"))
    message(a,"底牌同花顺",(cx-155,271,310,65),"正面展示底牌同花顺",36,"icon-cny-treasure-bowl")
    message(a,"底分 100 · 倍数 ×1 → ×4",(cx-256,365,512,55),"底牌结算倍率反馈",28)
    a.button("知道了",(cx-102,487,204,62),"收起底牌倍率反馈")
    hand(a,keys,width=99)


CASES = [
    ("duel-yield-settlement","二人极速 · 让牌直接判定农民胜",two_player_win),
    ("team-double-clear-settlement","2v2 · 双游完胜结算",team_double),
    ("four-player-settlement","四人两副牌 · 三倍零和结算",four_player_settlement),
    ("bottom-flush-fortune","经典底牌奇缘 · 同花顺翻倍",bottom_fortune),
]
