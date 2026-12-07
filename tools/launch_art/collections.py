"""Full-size wallet, event and round settlement art compositions."""


def panel_base(a, title, page_id):
    w = a.width
    a.cover(a.index["scenes"]["cny-lobby"], "春节庭院远景", center=(.52, .5))
    a.solid((0,0,w,810),(17,39,30,46))
    a.button("返回", (58,51,145,61), "返回大厅", kind="secondary")
    a.patch(a.index["controls"]["panel"], (w*.08,151,w*.84,557), page_id + "纸绢台面")
    a.sprite(a.index["controls"]["title-primary"], (w*.5-235,38,470,161), page_id + "玉绿标题牌")
    a.label(title, (w*.5-153,83,306,72), 39, page_id+"标题", color="#fff4d8", font="title")


def wallet(a):
    w=a.width
    panel_base(a, "钱包与兑换", "钱库")
    content_left,content_w=w*.12,w*.76
    s=content_w/2-10
    for i,(name,count,icon) in enumerate((("铜钱","12,800","coin"),("玉牌","120","token"))):
        x=content_left+i*(s+20)
        a.patch(a.index["skins"]["item-normal"], (x,201,s,173), f"{name}资源卡")
        a.sprite(a.index["icons"][icon],(x+35,236,100,101),f"{name}资源图标")
        a.label(name,(x+153,225,s-174,54),33,f"{name}币种名称",font="title",align="left")
        a.label(count,(x+153,281,s-174,59),37,f"{name}示例动态余额",align="left")
    a.label("奖励兑换", (content_left+8,398,260,49), 32, "奖励兑换分区",font="title",align="left")
    a.patch(a.index["skins"]["list-row-normal"], (content_left,461,content_w,150), "奖励兑换兑换行")
    a.sprite(a.index["icons"]["icon-tournament-ticket"], (content_left+28,484,102,102), "仙门奖券图标")
    a.label("仙门奖券", (content_left+151,473,content_w-370,51), 33, "奖券名称",align="left")
    a.label("可用于兑换外观", (content_left+151,529,content_w-370,43), 24, "奖券用途",align="left")
    a.button("查看可兑换", (content_left+content_w-232,501,196,69), "查看外观兑换")


def spring_event(a):
    w=a.width
    panel_base(a,"春节活动","春节活动")
    x=w*.12
    board_w=w*.76
    left=board_w*.58
    a.patch(a.index["skins"]["item-normal"], (x,209,left,453), "新春活动大卡")
    a.sprite(a.index["events"]["spring-festival"], (x+17,223,left-34,260), "春节手绘无字活动横幅")
    a.label("新春招财", (x+34,477,left-68,54), 38, "春节活动名称",font="title")
    a.label("节庆牌桌与招财玩法", (x+34,529,left-68,40), 24, "春节活动说明")
    a.button("前往活动", (x+left/2-105,581,210,65), "前往春节活动")
    rx=x+left+20
    right=board_w-left-20
    a.patch(a.index["skins"]["item-normal"], (rx,209,right,218), "节庆桌主题卡")
    a.sprite(a.index["tables"]["cny-fortune"], (rx+10,221,right-20,149), "春节招财牌桌缩览")
    a.label("春节招财牌桌", (rx+20,366,right-40,46),29,"牌桌主题名称",font="title")
    a.patch(a.index["skins"]["item-normal"], (rx,443,right,218), "聚宝盆活动说明卡")
    a.sprite(a.index["icons"]["icon-cny-treasure-bowl"], (rx+right/2-63,454,126,127), "聚宝盆彩金主图")
    a.label("聚宝盆彩金", (rx+18,584,right-36,44),29,"彩金活动项目",font="title")


def settlement(a, victory):
    w=a.width
    a.cover(a.index["scenes"]["cny-table"], "春节牌局庭院", center=(.5,.54))
    a.sprite(a.index["tables"]["cny-fortune"], (w*.055,235,w*.89,482), "当前春节牌桌")
    a.solid((0,0,w,810),(18,40,33,90))
    width=min(int(w*.82),1370)
    x=(w-width)//2
    a.patch(a.index["controls"]["panel"], (x,138,width,579), "结算米白纸绢底板")
    title_art = "title-primary" if victory else "title-secondary"
    a.sprite(a.index["controls"][title_art], (w*.5-228,43,456,166), "结算胜负标题牌")
    a.label("新春开运大胜" if victory else "本局失利", (w*.5-193,96 if victory else 99,386,66),42,
            "结局标题",color="#fff3d5" if victory else "#294c3f",font="title")
    hero=a.index["actors"]["daotong"]
    attire=next(row for row in a.index["costumes"] if row["id"] == "daotong_festival")
    left=int(width*.39)
    a.sprite(attire["poses"]["win" if victory else "lose"], (x+22,181,left-44,422),
             "春节服装胜利姿势" if victory else "春节服装落败姿势")
    if victory:
        a.sprite(a.index["icons"]["badge-cny-win"], (x+left*.5-105,526,210,92), "大胜庆贺无字徽章")
        a.label("大胜", (x+left*.5-55,549,110,45), 29, "大胜庆贺文字层", color="#fff4cc",font="title")
    a.label(hero["name"],(x+20,620 if victory else 574,left-40,45),30,"角色名称",font="title")
    rx=x+left+14
    panel_w=width-left-43
    a.label("本局结算", (rx+34,204,panel_w-68,55),36,"对局结算分区",font="title",align="left")
    rows=[("身份","地主",None),("底分与倍数","100 × 4",None),
          ("铜钱变动","+800" if victory else "−800","coin")]
    if victory:
        rows.append(("聚宝盆彩金","+120","icon-cny-treasure-bowl"))
    for i,(key,value,icon) in enumerate(rows):
        yy=265+i*69
        a.patch(a.index["skins"]["list-row-normal"],(rx,yy,panel_w,64),key+"行状态")
        lx=rx+47
        if icon:
            a.sprite(a.index["icons"][icon],(rx+40,yy+12,39,39),key+"标识")
            lx=rx+88
        a.label(key,(lx,yy+4,panel_w-248,57),26,key+"标签",align="left")
        a.label(value,(rx+panel_w-193,yy+4,145,54),28,key+"示例动态值",
                color="#9d3e26" if victory and i>=2 else "#234438")
    a.button("返回大厅",(rx,607,(panel_w-16)//2,72),"结算后返回大厅",kind="secondary")
    a.button("再来一局",(rx+(panel_w+16)//2,607,(panel_w-16)//2,72),"结算后再来一局")


def win(a):
    settlement(a, True)


def loss(a):
    settlement(a, False)


def mode_select(a):
    panel_base(a, "玩法选择", "玩法选择")
    a_width = a.width
    modes = [
        ("经典", "新手场 · 进阶场", "classic"),
        ("紫霄排位", "道境段位", "rank"),
        ("天劫不洗牌", "聚簇发牌", "icon-mode-noshuffle"),
        ("仙符单癞子", "一类百搭", "icon-mode-laizi"),
        ("天地双癞子", "天癞 · 地癞", "icon-mode-tiandi-laizi"),
        ("欢乐抢地主", "叫主 · 抢主 · 反抢", "icon-mode-grab"),
        ("二人极速让牌", "两席 · 四十六张", "icon-mode-two-player"),
        ("疯狂换三张", "顺时针换牌", "icon-mode-swap-three"),
        ("2v2 组队开黑", "青龙对朱雀", "icon-mode-team-2v2"),
        ("四人两副牌", "四席 · 八张底牌", "icon-mode-four-player"),
    ]
    gap = 14
    left = round(a_width*.118)
    usable = a_width-2*left
    tile = (usable-4*gap)//5
    for i, (title, subtitle, icon) in enumerate(modes):
        x = left+(i%5)*(tile+gap)
        y = 207+(i//5)*196
        selected = i == 0
        skin = "item-selected" if selected else "item-normal"
        a.patch(a.index["skins"][skin], (x,y,tile,119), title+"入口底板")
        a.sprite(a.index["icons"][icon], (x+tile*.5-49,y+15,98,88), title+"玩法标识")
        a.label(title,(x+13,y+118,tile-26,34),26,title+"选择入口",font="body",
                color="#1b5e40" if selected else "#234438")
        a.label(subtitle,(x+13,y+151,tile-26,26),20,title+"玩法提示",color="#405c4d")
    a.button("玩法规则", (left,615,190,63), "查看玩法规则", kind="secondary")
    a.button("选择场次", (a_width-left-202,615,202,63), "选择经典场次")


def ranked(a):
    a_width = a.width
    panel_base(a, "紫霄排位", "道境段位")
    x = round(a_width*.117)
    width = a_width-2*x
    a.patch(a.index["skins"]["item-normal"], (x,204,width,184), "当前段位展示卡")
    a.sprite(a.index["icons"]["rank-tier-6"], (x+39,232,132,123), "炼虚当前段位徽章")
    a.label("当前道境 · 炼虚境", (x+188,230,width-388,52), 34, "选中段位和名称", font="title",align="left")
    a.label("1280 / 1300 分 · 渡劫还差 20 分", (x+189,292,width-392,41), 25, "当前积分与下阶段门槛",align="left")
    a.solid((x+190,348,256,10),"#cdbb84",radius=5)
    a.solid((x+190,348,243,10),"#397960",radius=5)
    a.button("开始排位", (a_width-x-235,251,199,73), "进入紫霄排位")
    levels=("炼气境","筑基境","金丹境","元婴境","化神境","炼虚境","渡劫境","大乘仙尊")
    a.label("道境段位图鉴", (x+9,408,width-18,42),30,"道境八阶栏",font="title",align="left")
    gap=9
    tile=(width-7*gap)//8
    for i, title in enumerate(levels):
        xx=x+i*(tile+gap)
        choice=i==5
        skin="item-selected" if choice else "item-normal"
        a.patch(a.index["skins"][skin],(xx,462,tile,151), title+"段位边框")
        a.sprite(a.index["icons"][f"rank-tier-{i+1}"],(xx+12,483,tile-24,103),title+"真实段位徽章")
        a.label(title,(xx+8,619,tile-16,37),24,title+"段位名称")


CASES = [
    ("mode-select", "十种玩法与十一场次入口", mode_select),
    ("ranked", "紫霄排位与八阶道境徽章", ranked),
    ("wallet", "钱包与资源兑换", wallet),
    ("spring-event", "春节活动首页", spring_event),
    ("round-win", "春节牌局胜利结算", win),
    ("round-loss", "春节牌局落败结算", loss),
]
