"""Shared artwork and timing contract for the three wildcard bomb effects."""

SPECS = {
    "soft": {
        "label": "软炸", "multiplier": 2, "before": 2, "floor": 52, "duration": 520, "relativeSize": .51,
        "purpose": "两道青玉云绸和米白卷云，用于混合自然牌与癞子的软炸",
        "frames": [(0,0,.82,-5),(80,1,.99,-2),(200,1,1.02,0),(360,.83,1.025,1),(520,0,1.06,2)],
    },
    "hard": {
        "label": "硬炸", "multiplier": 2, "before": 2, "floor": 16, "duration": 640, "relativeSize": .56,
        "purpose": "朱砂剪纸四瓣和暖金云心，用于四张自然同点的硬炸",
        "frames": [(0,0,.68,0),(80,1,1.13,0),(160,1,1.02,0),(400,1,1.025,0),(560,.46,1.08,0),(640,0,1.11,0)],
    },
    "pure": {
        "label": "纯癞子炸", "multiplier": 4, "before": 2, "floor": 36, "duration": 800, "relativeSize": .63,
        "purpose": "紫金双环与四枚无字符印，用于四张癞子构成的纯癞子炸",
        "frames": [(0,0,.72,7),(120,1,1.07,3),(300,1,.99,0),(520,1,1.025,-2),(680,.65,1.04,-3),(800,0,1.06,-4)],
    },
}


def asset_id(key):
    return "wildcard-bomb-"+key


def sprite_path(key):
    return f"assets/fx/wildcard-bombs/{key}-v1.png"
