"""Use the shipped festive artwork for progression, competition and entitlements."""

JADE = "#235548"
CREAM = "#fff4d6"
MUTED = "#4c6758"
CINNABAR = "#963c2b"


def backdrop(a, title, back="返回大厅"):
    a.cover(a.index["scenes"]["cny-lobby"], "春节庭院环境", center=(.5, .56))
    a.solid((0, 0, a.width, a.height), (13, 53, 39, 38))
    w = min(a.width - 140, 1556)
    x = (a.width - w) // 2
    a.patch(a.index["controls"]["panel"], (x, 149, w, 585), f"{title}纸绢面板")
    a.sprite(a.index["controls"]["title-primary"], (a.width/2-229, 30, 458, 161), "卷云玉绿场景标题牌")
    a.label(title, (a.width/2-148, 76, 296, 74), 40, "场景主标题", CREAM, font="title")
    a.button(back, (x, 54, 178, 62), "返回上一页", kind="secondary")
    return x, w


def icon(a, key, box, purpose):
    a.sprite(a.index["icons"][key], box, purpose)


def slot(a, kind, box, purpose):
    a.patch(a.index["skins"][kind], box, purpose)


def puzzle(a):
    x, w = backdrop(a, "道门残局塔")
    left = x + 45
    right = x + w - 412
    grid_w = right - left - 24
    a.label("残局关卡", (left+6, 189, 170, 61), 35, "关卡路线标题", font="title", align="left")
    a.label("已通关  7 / 20", (left+grid_w-228, 201, 224, 42), 27, "已通关数")
    stage_left = left + 143
    step = (grid_w - 143) / 5
    for row, rank in enumerate(("初窥门径", "精妙破阵", "宗师博弈", "仙尊绝杀")):
        y = 259 + row*105
        a.solid((left, y+8, grid_w, 81), (208, 202, 164, 76), radius=12)
        a.label(rank, (left+5, y+21, 133, 58), 27, "关卡阶级", font="title")
        for column in range(5):
            stage = row*5+column+1
            xx = stage_left + column*step
            kind = "item-normal" if stage < 8 else "item-selected" if stage == 8 else "item-locked"
            a.guard(f"第{stage}关入口", (xx, y, step-11, 92))
            a.sprite(a.index["skins"][kind], (xx, y, step-11, 92), f"第{stage}关{kind}状态")
            number_y = y+16 if stage < 8 else y+26 if stage == 8 else y+34
            a.label(str(stage), (xx+4, number_y, step-19, 39), 29,
                    f"第{stage}关编号", CREAM if stage == 8 else JADE)
            if stage < 8:
                icon(a, "check", (xx+(step-11)/2-11, y+56, 22, 21), f"第{stage}关已通关")
    slot(a, "item-normal", (right, 201, 364, 467), "当前关卡详情与首通奖励")
    icon(a, "icon-puzzle-tower", (right+88, 218, 188, 154), "道门残局塔原创图标")
    a.label("第8关 · 三带二控尾", (right+24, 369, 316, 56), 34, "当前关卡名称", font="title")
    a.label("精妙破阵", (right+26, 417, 312, 36), 23, "当前关卡难度", MUTED)
    slot(a, "list-row-normal", (right+23, 453, 318, 64), "首通奖励底条")
    icon(a, "coin", (right+51, 467, 34, 34), "首通铜钱奖励图标")
    a.label("首通铜钱  1,600", (right+85, 456, 217, 60), 24, "首通奖励")
    a.label("免费悔牌，可重复使用", (right+25, 526, 314, 39), 24, "免费悔牌规则")
    a.button("开始挑战", (right+46, 584, 272, 64), "进入当前关卡")


def three_rounds(a):
    x, w = backdrop(a, "仙门大奖赛", "返回赛事")
    left, span = x+49, w-98
    medal_w = 290
    slot(a, "item-normal", (left, 205, medal_w, 349), "仙门大奖赛主视觉卡")
    icon(a, "tournament", (left+39, 231, 212, 184), "仙门大奖赛金杯")
    a.label("三轮淘汰晋级", (left+18, 417, medal_w-36, 55), 36, "仙门大奖赛规则标题", font="title")
    a.label("晋级后进入下一轮", (left+18, 479, medal_w-36, 40), 24, "晋级规则")
    rx, rw = left+medal_w+22, span-medal_w-22
    a.label("赛程", (rx+12, 203, 190, 57), 35, "三轮赛事赛程标题", font="title", align="left")
    step = rw/3
    for i, (stage, value, state) in enumerate((("初赛", "1 倍", "待开赛"), ("复赛", "2 倍", "晋级后解锁"), ("决赛", "4 倍", "晋级后解锁"))):
        sx = rx + i*step
        slot(a, "item-selected" if i == 0 else "item-normal", (sx, 276, step-12, 209), f"{stage}倍数卡")
        color = CREAM if i == 0 else JADE
        a.label(stage, (sx+7, 291, step-26, 52), 32, f"{stage}轮次", color, font="title")
        a.label(value, (sx+7, 348, step-26, 61), 44, f"{stage}倍率", color)
        a.label(state, (sx+7, 419, step-26, 41), 24, f"{stage}锁定状态", color)
    slot(a, "list-row-normal", (rx, 504, rw-12, 70), "赛事奖励条")
    icon(a, "icon-tournament-ticket", (rx+41, 516, 47, 47), "仙门奖券图标")
    a.label("赛事奖励  ·  仙门奖券与大师分", (rx+100, 509, rw-174, 58), 26,
            "仙门大奖赛奖励规则", align="left")
    a.button("查看规则", (x+w/2-246, 624, 224, 68), "查看赛事规则", kind="secondary")
    a.button("报名参赛", (x+w/2+22, 624, 224, 68), "报名仙门大奖赛")


def five_rounds(a):
    x, w = backdrop(a, "五关翻倍闯关赛", "返回赛事")
    left, span = x+57, w-114
    a.label("第 3 关晋级成功", (left, 195, span, 71), 50, "第三关获胜与晋级状态", JADE, font="title")
    a.label("当前 4 倍，续战进入第 4 关", (left, 267, span, 43), 27, "当前倍率与下一关")
    step = span/5
    for i, times in enumerate((1, 2, 4, 8, 16)):
        sx = left + i*step
        status = "已通过" if i < 3 else "下一关" if i == 3 else "待解锁"
        slot(a, "item-selected" if i == 3 else "item-normal", (sx+5, 325, step-14, 175), f"第{i+1}关倍率与状态底板")
        color = CREAM if i == 3 else JADE
        a.label(f"第 {i+1} 关", (sx+10, 355, step-24, 38), 24, "倍率关口", color)
        a.label(f"{times} 倍", (sx+10, 394, step-24, 51), 39, "对应关卡倍数", color)
        a.label(status, (sx+10, 448, step-24, 33), 23, "关卡完成或开放状态", color)
    slot(a, "list-row-selected", (left+5, 515, span-10, 66), "晋级奖励翻倍说明")
    icon(a, "icon-tournament-ticket", (left+58, 530, 42, 39), "奖券翻倍奖励图标")
    a.label("底分、铜钱、仙门奖券与大师分随晋级翻倍", (left+120, 518, span-250, 57),
            27, "可累计或带走的赛事奖励")
    a.button("落袋领奖", (x+w/2-296, 617, 272, 67), "保留本轮收益", kind="secondary")
    a.button("晋级续战", (x+w/2+24, 617, 272, 67), "进入第四关")


def cup_elimination(a):
    x, w = backdrop(a, "定局杯赛 · 初赛", "返回赛事")
    left = x+47
    rx = x+w-402
    list_w = rx-left-24
    a.label("打立出局", (left+10, 186, list_w-20, 55), 39, "初赛打立出局赛制", font="title", align="left")
    column = ((.05, .14, "名次"), (.19, .34, "道友"), (.54, .23, "积分"), (.77, .16, "状态"))
    for start, factor, name in column:
        origin = left + start*list_w
        a.label(name, (origin, 246, factor*list_w, 37), 24, f"{name}列标题", MUTED)
    rows = (("青篱", "960", "晋级"), ("竹露", "895", "晋级"), ("砚山", "840", "晋级"),
            ("空岩", "790", "淘汰"), ("凌霄", "740", "淘汰"), ("丹雀", "630", "淘汰"))
    for i, (name, points, state) in enumerate(rows):
        y = 289+i*56+(16 if i >= 3 else 0)
        slot(a, "list-row-selected" if i == 2 else "list-row-normal", (left, y, list_w, 50), f"第{i+1}名积分状态")
        for (start, factor, _), value in zip(column, (f"{i+1:02}", name, points, state)):
            origin = left + start*list_w
            a.label(value, (origin, y+2, factor*list_w, 44), 25, f"{name}·{value}",
                    CINNABAR if value == "淘汰" else JADE)
    a.solid((left+26, 462, list_w-52, 3), (149, 58, 37, 198), radius=1)
    slot(a, "item-normal", (rx, 207, 354, 457), "淘汰线和杯赛资格")
    icon(a, "icon-jj-swiss-cup", (rx+68, 221, 218, 180), "定局杯赛节庆奖杯原画")
    a.label("本轮淘汰线", (rx+16, 398, 322, 49), 33, "动态淘汰线标签", CINNABAR, font="title")
    a.label("800 分", (rx+16, 451, 322, 57), 43, "样例动态淘汰线数值", CINNABAR)
    a.label("底分递增，淘汰线随轮次变化", (rx+18, 512, 318, 39), 22, "动态淘汰规则说明")
    a.button("进入三强决赛", (rx+38, 582, 278, 62), "初赛晋级后进入决赛")


def cup_finals(a):
    x, w = backdrop(a, "定局杯赛 · 决赛", "返回赛事")
    left, span = x+49, w-98
    icon(a, "icon-jj-swiss-cup", (left+32, 185, 106, 106), "杯赛决赛奖杯标识")
    a.label("三强轮庄 · 打满三副", (left+151, 201, span-171, 65), 36, "决赛三强三副赛制", font="title", align="left")
    step = span/3
    for i, (deal, holder, state) in enumerate((("第 1 副", "青篱坐庄", "已完成"), ("第 2 副", "竹露坐庄", "已完成"),
                                                ("第 3 副", "砚山坐庄", "即将开始"))):
        y, sx = 293, left+i*step
        selected = i == 2
        slot(a, "item-selected" if selected else "item-normal", (sx+5, y, step-13, 126), f"{deal}轮庄进度")
        a.label(deal, (sx+26, y+22, step-52, 43), 31, "决赛副数", CREAM if selected else JADE, font="title")
        a.label(f"{holder}  ·  {state}", (sx+18, y+66, step-36, 34), 24,
                "轮庄顺序和牌局状态", CREAM if selected else JADE)
    a.label("前两副累计积分", (left+12, 424, span-24, 47), 30, "决赛中途积分汇总", font="title", align="left")
    finalists = (("青篱", "1,280", "daotong"), ("竹露", "1,160", "taohua"), ("砚山", "1,080", "hulu"))
    for i, (name, points, actor) in enumerate(finalists):
        sx = left+i*step
        slot(a, "list-row-normal", (sx+4, 488, step-12, 91), f"{name}积分卡")
        a.sprite(a.index["actors"][actor]["expressions"]["smile"], (sx+51, 505, 56, 56), f"{name}原创角色头像")
        a.label(name, (sx+117, 501, step*.29, 56), 28, "决赛道友名", align="left")
        a.label(points, (sx+step*.59, 501, step*.29, 56), 30, "决赛累计积分")
    a.label("大师分与仙门奖券按最终名次发放", (left+10, 589, span-20, 39), 24, "杯赛名次奖励")
    a.button("进入第 3 副", (x+w/2-134, 632, 268, 61), "进入第三副轮庄决赛")


def journey(a):
    x, w = backdrop(a, "游历与权益")
    span = (w-100)/2
    lx, rx = x+39, x+61+span
    for sx, icon_id, title, sub in (
        (lx, "icon-journey-pass", "游历通行证", "永久有效 · 游历进度长期保留"),
        (rx, "icon-ad-free-card", "永久免广告特权卡", "已启用 · 激励奖励可直接领取"),
    ):
        slot(a, "item-normal", (sx, 199, span, 469), f"{title}权益卡")
        icon(a, icon_id, (sx+span/2-104, 220, 208, 179), f"{title}原创主图")
        a.label(title, (sx+23, 400, span-46, 50), 39, f"{title}权益名称", font="title")
        a.label(sub, (sx+20, 456, span-40, 44), 26, "当前权益有效性和领取方式", JADE)
    slot(a, "list-row-selected", (lx+35, 516, span-70, 65), "游历解锁外观奖励")
    icon(a, "wardrobe", (lx+63, 526, 43, 47), "游历纯外观奖励图标")
    a.label("已解锁外观奖励", (lx+114, 519, span-153, 59), 26, "游历阶段奖励已解锁")
    slot(a, "list-row-normal", (rx+35, 516, span-70, 65), "自愿激励奖励")
    icon(a, "gift", (rx+63, 526, 46, 47), "免广告可直接领取的礼物")
    a.label("本次激励奖励待领取", (rx+114, 519, span-153, 59), 26, "领取前状态")
    a.button("领取外观", (lx+span/2-132, 594, 264, 62), "领取游历外观奖励")
    a.button("直接领取", (rx+span/2-132, 594, 264, 62), "使用永久免广告权益领取奖励")


CASES = [
    ("puzzle-tower", "道门残局塔 · 20 关与首通奖励", puzzle),
    ("tournament-three-rounds", "仙门大奖赛 · 三轮晋级", three_rounds),
    ("tournament-five-rounds", "五关翻倍闯关赛 · 晋级与领奖", five_rounds),
    ("cup-elimination", "定局杯赛 · 初赛淘汰线", cup_elimination),
    ("cup-finals", "定局杯赛 · 三强三副轮庄决赛", cup_finals),
    ("journey-benefits", "游历通行证和永久免广告权益", journey),
]
