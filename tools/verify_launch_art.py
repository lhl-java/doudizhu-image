"""Validate, index and present the two-ratio launch art compositions."""
from collections import Counter
from hashlib import sha256
from html import escape
from pathlib import Path
import json
import posixpath
import re

from PIL import Image, ImageStat

from render_launch_art import ROOT, VIEWS, intersects


REVIEW = Path("preview/launch-visuals-20261206")
REPORT = Path("docs/ART_VISUAL_COMPLETION_20261206.json")
SECTIONS = {
    "front_door": "启动、大厅与角色",
    "table": "牌桌与对局操作",
    "progression": "赛事、残局与权益",
    "collections": "玩法、活动与结算",
}


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write_json(path, contents):
    (ROOT / path).write_text(json.dumps(contents, ensure_ascii=False, indent=2)+"\n",
                             encoding="utf-8", newline="\n")


def checksum(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def inside(box, canvas):
    x, y, right, bottom = box
    return canvas[0] <= x < right <= canvas[2] and canvas[1] <= y < bottom <= canvas[3]


def verify(compositions):
    cases = {}
    sources = set()
    hashes = set()
    count = Counter()
    for item in compositions:
        name, layout = item["case"], item["layout"]
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), name
        assert item["section"] in SECTIONS, name
        assert item["file"] == (REVIEW / f"{name}-{layout}.webp").as_posix(), item["file"]
        assert item["record"] == (REVIEW / f"{name}-{layout}.derivation.json").as_posix(), item["record"]
        versions = cases.setdefault(name, {})
        assert layout not in versions, name
        versions[layout] = item
        record = read(item["record"])
        for key in ("case", "title", "section", "layout", "file", "sha256", "canvas"):
            assert item[key] == record[key], (name, key)
        assert record["userArtApproval"] is False and record["clientCapture"] is False, name
        assert checksum(item["file"]) == item["sha256"] not in hashes, item["file"]
        hashes.add(item["sha256"])
        dimensions = VIEWS[layout]
        with Image.open(ROOT / item["file"]) as image:
            assert image.format == "WEBP" and image.mode == "RGB" and image.size == dimensions, item["file"]
            image.load()
            assert min(ImageStat.Stat(image.resize((72, 32))).stddev) > 12, item["file"]
        canvas = (0, 0, *dimensions)
        assert tuple(record["canvas"]) == dimensions and inside(record["safeRect"], canvas), name
        assert len(record["typesetText"]) == item["actualTextRuns"] > 0, name
        assert len(record["assetGeometries"]) == item["actualLayerCount"] > 0, name
        assert len(record["checkedBounds"]) == item["checkedBounds"] > 0, name
        for i, label in enumerate(record["typesetText"]):
            box = label["inkRect"]
            assert inside(box, record["safeRect"]) and label["fontPx"] >= 12, (name, label)
            assert not any(intersects(box, prior["inkRect"]) for prior in record["typesetText"][:i]), (name, label)
        for guard in record["checkedBounds"]:
            assert inside(guard["rect"], record["safeRect"]), (name, guard)
        used = {source["file"]: source for source in record["derivedFrom"]}
        actual_inputs = set()
        for layer in record["assetGeometries"]:
            x, y, w, h = layer["rect"]
            assert inside((x, y, x+w, y+h), canvas), (name, layer)
            if "file" in layer:
                actual_inputs.add(layer["file"])
                assert layer["purpose"] in used[layer["file"]]["purposes"], (name, layer)
        assert actual_inputs == used.keys(), name
        for file, source in used.items():
            if file not in sources:
                assert (ROOT / file).resolve().is_relative_to(ROOT), file
                assert checksum(file) == source["sha256"], file
                with Image.open(ROOT / file) as original:
                    assert original.format == "PNG" and list(original.size) == source["nativeSize"], file
                if source["provenanceRecord"]:
                    read(source["provenanceRecord"])
            sources.add(file)
        count.update(images=1, textRuns=item["actualTextRuns"], bounds=item["checkedBounds"], layers=item["actualLayerCount"])
    for name, versions in cases.items():
        assert versions.keys() == VIEWS.keys(), name
        assert len({row["title"] for row in versions.values()}) == 1, name
        assert len({row["section"] for row in versions.values()}) == 1, name
    assert {row["section"] for row in compositions} == SECTIONS.keys()
    return cases, {"scenes": len(cases), "uniqueSourcePngs": len(sources), **count}


def verify_key_scenes(cases):
    logo = read("assets/game/runtime-index.json")["brand"]["title"]
    labels = {}
    for view in VIEWS:
        scenes = {name: read(versions[view]["record"]) for name, versions in cases.items()}
        for name in ("launch-login", "lobby"):
            assert logo in {row["file"] for row in scenes[name]["derivedFrom"]}, name

        four = scenes["table-four"]
        cards = [layer for layer in four["assetGeometries"] if "file" in layer]
        bottom = sum(layer["purpose"].startswith("公开底牌第") for layer in cards)
        hands = [[guard for guard in four["checkedBounds"] if guard["purpose"].startswith(prefix)]
                 for prefix in ("地主上排手牌第", "地主下排手牌第")]
        rows = [len(hand) for hand in hands]
        corner = min(guard["rect"][2]-guard["rect"][0] for hand in hands for guard in hand)
        assert bottom == 8 and rows == [17, 16] and corner >= 31, view

        private = scenes["table-team-private"]
        teammate_cards = sum(layer.get("purpose", "").startswith("仅青龙队可见的队友手牌第")
                             for layer in private["assetGeometries"] if "file" in layer)
        assert teammate_cards == 4, view
        assert any(label["text"] == "接风" for label in scenes["table-team-jiefeng"]["typesetText"]), view

        tower = scenes["puzzle-tower"]
        stages = [int(label["text"]) for label in tower["typesetText"]
                  if re.fullmatch(r"第\d+关编号", label["purpose"])]
        assert stages == list(range(1, 21)), view
        for state, pose in (("round-win", "win"), ("round-loss", "lose")):
            assert any(row["file"].endswith(f"/festival-poses/{pose}.png") for row in scenes[state]["derivedFrom"]), state
        labels[view] = {"fourPlayerBottomCards": bottom, "fourPlayerHandRows": rows,
                        "minimumExposedHandCornerPx": corner, "teamPrivateCards": teammate_cards,
                        "puzzleStages": len(stages)}
    return labels


def gallery(cases, counts):
    parts = []
    for section, title in SECTIONS.items():
        tiles = []
        for name, versions in cases.items():
            wide, standard, desktop = (versions[key] for key in ("wide", "standard", "desktop"))
            if wide["section"] != section:
                continue
            wide_img, standard_img, desktop_img = (Path(view["file"]).name for view in (wide, standard, desktop))
            wide_layers, standard_layers, desktop_layers = (Path(view["record"]).name for view in (wide, standard, desktop))
            label = escape(wide["title"])
            tiles.append(f'''<figure id="{name}">
  <a class="picture" href="{standard_img}"><img src="{standard_img}" width="1440" height="810" alt="{label} · 16:9" loading="lazy"></a>
  <figcaption><h3>{label}</h3><div class="links">
    <a href="{standard_img}">16:9</a><a href="{desktop_img}">16:10</a><a href="{wide_img}">超宽</a>
    <a href="{standard_layers}">16:9 图层</a><a href="{desktop_layers}">16:10 图层</a><a href="{wide_layers}">超宽图层</a>
  </div></figcaption>
</figure>''')
        parts.append(f'<section id="{section}"><h2>{title}</h2><div class="samples">\n'
                     + "\n".join(tiles) + "\n</div></section>")
    nav = "".join(f'<a href="#{key}">{title}</a>' for key, title in SECTIONS.items())
    body = "\n".join(parts)
    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>道友请出牌 · 上线美术成图</title>
<style>
:root {{ color-scheme: light; font: 16px/1.6 system-ui,"Microsoft YaHei",sans-serif; color: #263f35; background: #f3ead7; }}
* {{ box-sizing: border-box; }}
body, figure, h1, h2, h3, p {{ margin: 0; }}
header {{ background: #21473a; color: #fff4d4; border-block-end: 4px solid #b59054; }}
.frame {{ width: min(1380px, 100%); margin: auto; padding: clamp(18px, 4vw, 48px); }}
h1 {{ font: 700 clamp(2rem, 5vw, 3.6rem)/1.2 "KaiTi","Microsoft YaHei",serif; margin-bottom: .28em; }}
h2 {{ font: 700 1.75rem/1.3 "KaiTi","Microsoft YaHei",serif; margin-bottom: 16px; }}
h3 {{ font-size: 1.08rem; line-height: 1.35; }}
a {{ color: #225340; text-underline-offset: .22em; }}
nav, .links {{ display: flex; flex-wrap: wrap; gap: 8px 17px; }}
nav {{ margin-top: 1.2rem; }}
nav a {{ color: #ffe0a7; }}
section {{ margin-bottom: 38px; scroll-margin-top: 18px; }}
.samples {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr)); gap: 18px; }}
figure {{ background: #fff9eb; border: 1px solid #cdb88d; border-radius: 12px; overflow: hidden; }}
.picture {{ display: block; background: #d1d9bf; }}
.picture img {{ display: block; width: 100%; height: auto; }}
figcaption {{ padding: 13px 15px 15px; }}
.links {{ font-size: .89rem; margin-top: .55em; }}
a:focus-visible {{ outline: 3px solid #b75236; outline-offset: 3px; }}
footer {{ border-top: 1px solid #c2ab7b; margin-top: 10px; padding-top: 20px; }}
</style>
</head>
<body>
<header><div class="frame"><h1>道友请出牌 · 上线美术成图</h1>
<p>{counts["scenes"]} 个场景，每个提供 16:9、16:10 和超宽成图。图层记录附源图、坐标和文字。</p>
<nav aria-label="成图分组">{nav}</nav></div></header>
<main class="frame">
{body}
<footer><p>当前批次请人工目验。点击画面可查看原尺寸。</p>
<div class="links"><a href="../release-art-20261206/index.html">整套资源与来源</a>
<a href="../review-20261128/index.html">60 个界面与 223 个状态</a>
<a href="../native-playback-20261128/index.html">角色、服装及动作逐帧</a>
<a href="../release-extended-motion-20261206/index.html">飞行元宝与报单报双动效</a>
<a href="../../docs/ART_VISUAL_COMPLETION_20261206.json">成图核对报告</a>
<a href="manifest.json">成图文件清单</a></div></footer>
</main></body></html>
'''
    for link in re.findall(r'(?:src|href)="([^"#]+)"', html):
        assert (ROOT / Path(posixpath.normpath(f"{REVIEW.as_posix()}/{link}"))).is_file(), link
    (ROOT / REVIEW / "index.html").write_text(html, encoding="utf-8", newline="\n")


def main():
    rows = read(REVIEW / "manifest.json")["compositions"]
    cases, counts = verify(rows)
    release = read("docs/ART_RELEASE_VALIDATION_20261206.json")
    report = {
        "schemaVersion": 1,
        "status": "launch_compositions_verified_pending_user_art_review",
        "scope": "Current art package, finished layered compositions, and their source/geometry records.",
        "reviewPage": (REVIEW / "index.html").as_posix(),
        "userArtApproval": False,
        "productionClientCapture": False,
        "counts": counts,
        "views": VIEWS,
        "keySceneGeometry": verify_key_scenes(cases),
        "coverage": {section: [name for name, views in cases.items() if views["wide"]["section"] == section]
                     for section in SECTIONS},
        "existingArtPackage": {"record": "docs/ART_RELEASE_VALIDATION_20261206.json",
                               **release["counts"], **release["layoutAndMotion"]},
        "checks": ["WebP pixel decode and nonblank image variance", "Unique image hashes and correct output dimensions",
                   "All actually composited PNGs linked by hash and purpose", "Safe area bounds and measured text collision",
                   "Asset layer rectangles and all gallery files present"],
        "archive": "Legacy visual design archives preserve period text and are available through the earlier review pages.",
    }
    write_json(REPORT, report)
    gallery(cases, counts)
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
