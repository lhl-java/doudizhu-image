"""Use the existing tournament artwork for authoritative result and redemption states."""

from functools import partial

from launch_art.progression import CINNABAR, JADE, MUTED, backdrop, icon, slot


# DefaultTournaments: tour_challenge_5. StageMultiplier(3) = 4, and stage-4 loss pays half.
CHALLENGE_STAGE_THREE = (2000, 40, 80)
# DefaultJJCups: jj_6p_blitz. Finish ratios come from the three rank branches in jj_cup.go.
JJ_FINALS_REWARDS = ((3600, 60, 100), (1440, 30, 50), (720, 15, 25))
JJ_FACES = (("青篱", "daotong", 1380), ("竹露", "taohua", 1160), ("葫芦长者", "hulu", 1080))


def reward_rows(a, left, top, width, values, *, outcome, spacing=74):
    rows = zip((('铜钱', 'coin'), ('仙门奖券', 'icon-tournament-ticket'), ('大师分', 'star')), values)
    for i, ((name, key), amount) in enumerate(rows):
        y = top + i*spacing
        slot(a, "list-row-normal", (left, y, width, spacing-8), f"{outcome}{name}底板")
        icon(a, key, (left+23, y+11, 46, spacing-31), f"{name}资源原图")
        a.label(name, (left+79, y+3, width*.53, spacing-15), 29,
                f"{outcome}{name}", JADE, align="left")
        a.label(f"+{amount:,}", (left+width*.56, y+3, width*.31, spacing-15), 31,
                f"{outcome}{name}数额", JADE)


def challenge_result(a, *, phase):
    x, w = backdrop(a, "五关闯关结算", "返回赛事")
    left, span = x+58, w-116
    split = (span-24)*.42
    right = left+split+24
    remaining = span-split-24
    options = {
        "advance": ("第 3 关晋级成功", "当前关卡 ×4 · 下一关 ×8", "tournament", "锁定奖励", JADE),
        "cashout": ("落袋成功", "第 3 关结束 · 本次奖励已到账", "gift", "到账奖励", JADE),
        "floor": ("止步第 4 关", "第 3 关锁定的保底已到账", "lock", "保底奖励", CINNABAR),
    }
    headline, detail, art, payout, ink = options[phase]
    slot(a, "item-normal", (left, 209, split, 364), "五关闯关结果与进度")
    icon(a, art, (left+split/2-100, 233, 200, 150), "闯关当前状态主图")
    a.label(headline, (left+18, 398, split-36, 58), 37, "五关闯关结果", ink, font="title")
    a.label(detail, (left+18, 474, split-36, 47), 25, "关卡倍率和奖励状态", MUTED)
    a.label(payout, (right+9, 207, remaining-18, 45), 31, "赛事到账状态", ink,
            font="title", align="left")

    rewards = CHALLENGE_STAGE_THREE
    if phase == "floor":
        rewards = tuple(amount // 2 for amount in rewards[:2])
    reward_rows(a, right, 262, remaining, rewards, outcome=payout)
    if phase == "advance":
        a.label("下一关若失利，保底铜钱 1,000 · 仙门奖券 20", (right+8, 498, remaining-16, 49), 24,
                "继续闯关的保底", MUTED, align="left")
        a.button("见好就收", (a.width/2-252, 620, 230, 64), "立即结算锁定奖励", kind="secondary")
        a.button("晋级第 4 关", (a.width/2+22, 620, 230, 64), "继续至八倍闯关")
    else:
        a.button("返回赛事", (a.width/2-252, 620, 230, 64), "已结算后返回赛事", kind="secondary")
        a.button("返回大厅", (a.width/2+22, 620, 230, 64), "已结束本次赛事")


def jj_result(a, *, rank):
    x, w = backdrop(a, "定局杯赛决赛", "返回赛事")
    left, span = x+52, w-104
    if rank == 0:
        title, label, focus = "最新杯赛冠军", "冠军荣耀", 1
    else:
        title = ("夺冠封尊", "荣膺亚军", "斩获季军")[rank-1]
        label, focus = "奖励已到账", rank
    a.label("六人打立出局速赛 · 定局三副已打完", (left+13, 194, span-26, 47), 31,
            "杯赛赛制和已完成副数", JADE, font="title", align="left")
    split = (span-24)*.54
    right = left+split+24
    remaining = span-split-24
    slot(a, "item-normal", (left, 252, split, 346), "三强最终名次榜")
    for i, (nickname, actor, score) in enumerate(JJ_FACES, start=1):
        y = 269+(i-1)*101
        selected = i == focus
        color = JADE if selected else MUTED
        slot(a, "list-row-selected" if selected else "list-row-normal",
             (left+18, y, split-36, 93), f"最终名次第{i}名")
        a.label(f"{i:02d}", (left+56, y+17, 94, 56), 26, f"第{i}名排名", color, font="title")
        a.sprite(a.index["actors"][actor]["expressions"]["smile"], (left+142, y+13, 65, 66), f"{nickname}头像")
        a.label(nickname, (left+218, y+15, split-348, 59), 26, f"第{i}名昵称", color, align="left")
        a.label(f"{score:,} 分", (left+split-188, y+16, 117, 58), 24, f"第{i}名终局积分", color)
    icon(a, "icon-jj-swiss-cup", (right+16, 254, 117, 105), "定局杯赛春节奖杯原图")
    a.label(title, (right+144, 263, remaining-164, 49), 36, "杯赛最终结果", JADE, font="title",
            align="left")
    a.label(label, (right+145, 313, remaining-167, 36), 24, "冠军榜或本人成绩状态", MUTED, align="left")
    values = JJ_FINALS_REWARDS[focus-1]
    if rank == 0:
        values = values[:2]
    reward_rows(a, right, 365, remaining, values, outcome=label, spacing=70)
    a.button("返回赛事", (a.width/2-121, 634, 242, 63), "最终结果查看完毕")


def ticket_redeem(a, *, equipped):
    x, w = backdrop(a, "奖券兑换", "返回商城")
    left, span = x+58, w-116
    split = (span-24)*.43
    right = left+split+24
    remaining = span-split-24
    slot(a, "item-normal", (left, 207, split, 441), "奖券可兑道童外观展示")
    outfit = next(row for row in a.index["costumes"] if row["id"] == "daotong_spring")
    a.sprite(outfit["poses"]["master"], (left+25, 226, split-50, 320), "桃花春衣原画")
    a.label("桃花春衣", (left+23, 553, split-46, 56), 37, "奖券纯外观商品名", JADE, font="title")
    a.label("兑换成功" if equipped else "仙门奖券免费兑", (right+12, 213, remaining-24, 62), 37,
            "奖券兑换业务状态", JADE, font="title", align="left")
    a.label("桃花春衣已拥有并穿戴" if equipped else "服装只改变外观", (right+12, 285, remaining-24, 44), 27,
            "兑换反馈或商品说明", MUTED, align="left")
    for i, (text, value, art) in enumerate((
        ("消耗仙门奖券" if equipped else "兑换所需奖券", "50 券", "icon-tournament-ticket"),
        ("剩余奖券" if equipped else "当前奖券", "70 券" if equipped else "120 券", "icon-tournament-ticket"),
    )):
        y = 348+i*94
        slot(a, "list-row-normal", (right, y, remaining, 76), f"{text}状态行")
        icon(a, art, (right+25, y+14, 46, 48), "仙门奖券图标")
        a.label(text, (right+82, y+7, remaining*.50, 60), 27, text, JADE, align="left")
        a.label(value, (right+remaining*.68, y+7, remaining*.26, 60), 29, f"{text}数量", JADE)
    a.button("返回商城" if equipped else "50 奖券兑换", (right+17, 570, 240, 65), "兑换完成或确认兑换")


CASES = [
    ("tournament-advance-locked", "五关翻倍 · 晋级与锁定奖励", partial(challenge_result, phase="advance")),
    ("tournament-cashout-received", "五关翻倍 · 主动落袋到账", partial(challenge_result, phase="cashout")),
    ("tournament-elimination-floor", "五关翻倍 · 止步保底", partial(challenge_result, phase="floor")),
    ("jj-cup-finals-champion", "定局杯赛 · 冠军结算", partial(jj_result, rank=1)),
    ("jj-cup-finals-runner-up", "定局杯赛 · 亚军结算", partial(jj_result, rank=2)),
    ("jj-cup-finals-third", "定局杯赛 · 季军结算", partial(jj_result, rank=3)),
    ("jj-cup-latest-champion", "定局杯赛 · 最新冠军荣耀", partial(jj_result, rank=0)),
    ("tournament-ticket-redeem-ready", "仙门奖券 · 兑换桃花春衣", partial(ticket_redeem, equipped=False)),
    ("tournament-ticket-redeem-success", "仙门奖券 · 兑换并穿戴成功", partial(ticket_redeem, equipped=True)),
]
