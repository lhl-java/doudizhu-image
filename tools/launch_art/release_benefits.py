"""Release artwork for reward choices and the shared Spring Festival table."""

from launch_art.progression import CINNABAR, JADE, MUTED, backdrop, icon, slot
from launch_art.table import (
    CLASSIC_HAND, action_row, bottom_cards, card_row, hand, message, own_seat,
    seat, table_base,
)


def rewarded(a, *, enabled):
    title = "免广告领奖" if enabled else "自愿领奖"
    x, width = backdrop(a, title, "返回游历")
    left, right = x+58, x+width-58
    gap = 24
    prize_width = round((right-left-gap)*.43)
    route_left = left+prize_width+gap
    route_width = right-route_left

    slot(a, "item-normal", (left, 204, prize_width, 424), "游历外观奖励纸绢卡")
    icon(a, "gift", (left+prize_width/2-108, 224, 216, 184), "游历奖励礼物主图")
    a.label("游历奖励", (left+28, 424, prize_width-56, 58), 39, "领奖类别", JADE, font="title")
    a.label("本次激励奖励可领取", (left+28, 494, prize_width-56, 46), 26, "当前奖励可用状态", MUTED)
    slot(a, "list-row-normal", (left+24, 551, prize_width-48, 52), "游历外观奖励归属底条")
    a.label("领取后可在背包中查看", (left+36, 555, prize_width-72, 44), 22, "领取奖励后查看路径", JADE)

    slot(a, "item-normal", (route_left, 204, route_width, 424), "可选领取方式纸绢卡")
    route_icon = "icon-ad-free-card" if enabled else "replay"
    route_title = "永久免广告特权已启用" if enabled else "自愿观看激励视频"
    route_sub = "使用已有权益即可领取本次奖励" if enabled else "看完视频即可领取本次奖励"
    route_note = "直接到账 · 无需等待视频" if enabled else "由你决定 · 可返回继续游历"
    route_button = "免广告直接领取" if enabled else "自愿看视频领取"

    icon(a, route_icon, (route_left+route_width/2-96, 227, 192, 166), "当前领取方式图标")
    a.label(route_title, (route_left+24, 407, route_width-48, 53), 34,
            "当前领取方式标题", JADE, font="title")
    a.label(route_sub, (route_left+24, 467, route_width-48, 39), 25, "当前领取方式说明", MUTED)
    a.label(route_note, (route_left+24, 514, route_width-48, 35), 23, "当前领取方式边界",
            JADE if enabled else CINNABAR)
    a.button(route_button, (route_left+route_width/2-154, 556, 308, 54), "选择当前领取方式")
    a.button("稍后再说" if enabled else "跳过",
             (x+width/2-121, 654, 242, 58), "不领取并继续游历", kind="secondary")


def opt_in_video(a):
    rewarded(a, enabled=False)


def ad_free_direct(a):
    rewarded(a, enabled=True)


def shared_table(a):
    cx = a.width/2
    cards = CLASSIC_HAND[:10]
    table_base(a, "共享牌桌", 100, 2)
    seat(a, "left", "桃花女修", "农民", 7)
    seat(a, "right", "葫芦长者", "农民", 5)
    own_seat(a, "地主", len(cards))

    bottom_cards(a, ("diamonds-6", "diamonds-9", "hearts-10"))
    message(a, "全桌共享 · 春节招财", (cx-223, 255, 446, 60),
            "当前房间共享桌面主题", 32, "icon-cny-treasure-bowl")
    a.label("同桌玩家可见同一牌桌外观", (cx-220, 324, 440, 37), 25,
            "共享桌面可见范围", "#214d40")
    card_row(a, ("diamonds-8",), cx, 381, (67, 90), 67, "当前桌面公开已出牌")
    action_row(a, "出牌", seconds=14)
    hand(a, cards)


CASES = [
    ("reward-video-opt-in", "游历奖励 · 自愿观看激励视频", opt_in_video),
    ("reward-ad-free-direct", "游历奖励 · 永久免广告直接领取", ad_free_direct),
    ("shared-cny-table", "全桌共享 · 春节招财牌桌", shared_table),
]
