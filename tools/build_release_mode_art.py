"""Render and index release gameplay states that use the existing hand-painted art."""
from pathlib import Path
from html import escape
from importlib import import_module
from collections import defaultdict
import json

from PIL import Image

from render_launch_art import ROOT, VIEWS, digest, publish

OUT = Path("preview/release-mode-art")
MODULES = (
    "release_table_states", "release_mode_feedback", "release_results", "release_bombs",
    "release_expert_table", "release_drag", "release_benefits",
)


def gallery(compositions):
    sections = defaultdict(dict)
    for row in compositions:
        sections[row["case"]][row["layout"]] = row
    cards = []
    for versions in sections.values():
        assert versions.keys()==VIEWS.keys()
        standard=versions["standard"]
        image=Path(standard["file"]).name
        title=escape(standard["title"])
        ratios={"standard":"16:9","desktop":"16:10","wide":"超宽"}
        links=" ".join(f'<a href="{Path(versions[key]["file"]).name}">{label}</a>'
                       for key,label in ratios.items())
        cards.append(f'<figure id="{standard["case"]}"><a href="{image}"><img src="{image}" width="1440" height="810" alt="{title}" loading="lazy"></a>'
                     f'<figcaption><h2>{title}</h2><div class="links">{links} '
                     f'<a href="{Path(standard["record"]).name}">图层与来源</a></div></figcaption></figure>')
    all_cards="\n".join(cards)
    text=f"""<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>道友请出牌 · 扩展牌局成图</title>
<style>
:root {{ font:16px/1.55 system-ui,"Microsoft YaHei",sans-serif;color:#234438;background:#f2ead7 }}
* {{ box-sizing:border-box }} body,figure,h1,h2,p {{ margin:0 }} header {{ background:#1b4034;color:#fff3d7;border-bottom:4px solid #b79558 }}
.wrap {{ max-width:1320px;margin:auto;padding:clamp(16px,4vw,42px) }} h1 {{ font:700 clamp(2rem,4vw,3rem)/1.2 KaiTi,serif; margin-bottom:.3em }}
main {{ display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:20px }}
figure {{ background:#fff8e8;border:1px solid #c2a873;border-radius:12px;overflow:hidden }} img {{ width:100%;height:auto;display:block }}
figcaption {{ padding:12px 16px }} h2 {{ font-size:1.1rem;margin:0 0 .35em }} a {{ color:#215942;text-underline-offset:.2em }}
.links,nav {{ display:flex;flex-wrap:wrap;gap:8px 16px }} nav {{ margin-top:12px }} nav a {{ color:#ffe5a7 }}
:focus-visible {{ outline:2px solid #ac5b36;outline-offset:2px }}
</style></head>
<body>
<header><div class="wrap"><h1>道友请出牌 · 扩展牌局成图</h1><p>三种横屏比例，逐图附图层与来源。</p>
<nav aria-label="审核入口"><a href="../full-launch-art/index.html">全界面审核</a><a href="../wildcard-bomb-feedback/index.html">癞子炸弹动效</a><a href="../launch-visuals-20261206/index.html">其他玩法成图</a><a href="manifest.json">逐图文件清单</a></nav>
</div></header>
<main class="wrap">{all_cards}</main>
</body></html>
"""
    (ROOT/OUT/"index.html").write_text(text,encoding="utf-8",newline="\n")


def verify(result):
    hashes=set()
    formats=defaultdict(set)
    for row in result:
        image_path=ROOT/row["file"]
        record=json.loads((ROOT/row["record"]).read_bytes())
        assert digest(image_path)==row["sha256"]==record["sha256"] not in hashes
        hashes.add(row["sha256"])
        assert row["layout"] not in formats[row["case"]]
        formats[row["case"]].add(row["layout"])
        with Image.open(image_path) as image:
            assert image.format=="WEBP" and image.size==VIEWS[row["layout"]]
            image.load()
        assert all(digest(ROOT/s["file"])==s["sha256"] and s["purposes"] for s in record["derivedFrom"])
        layers=record["assetGeometries"]
        text={part["text"] for part in record["typesetText"]}
        if row["case"]=="table-public-spectator":
            visible_faces=[layer for layer in layers if layer.get("file", "").startswith("assets/ui/cards/")]
            assert len(visible_faces)==2 and all("公开打出" in layer["purpose"] for layer in visible_faces)
            assert "观战中" in text and text.isdisjoint({"提示","出牌","不出"})
        if row["case"]=="table-four-jokers-played":
            played=[layer for layer in layers if layer.get("purpose", "").startswith("本次公开打出的四张王第")]
            assert len(played)==4 and "剩余 29 张" in text
        if row["case"].startswith("table-wildcard-bomb-"):
            phase=row["case"].split("-")[-1]
            actual=[layer for layer in layers if layer.get("file", "").startswith("assets/ui/cards/")
                    and layer["purpose"].startswith("已打出的四张公开牌第")]
            wild=sum(layer["file"].endswith("-7.png") for layer in actual)
            assert len(actual)==4 and wild=={"soft":1,"hard":0,"pure":4}[phase]
            assert any(layer.get("file")==f"assets/fx/wildcard-bombs/{phase}-v1.png" for layer in layers)
    assert all(views==VIEWS.keys() for views in formats.values())
    return len(formats)


def main():
    dest=ROOT/OUT
    dest.mkdir(parents=True,exist_ok=True)
    rows=[]
    for name in MODULES:
        for ident,title,painter in import_module("launch_art."+name).CASES:
            for view in VIEWS:
                try:
                    rows.append(publish(dest,ident,title,name,view,painter,quality=89,method=4))
                except ValueError as error:
                    raise ValueError(f"{ident}/{view}: {error}") from error
    count=verify(rows)
    manifest={"schemaVersion":1,"status":"release_art_pending_user_review","userArtApproval":False,"compositions":rows}
    (dest/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    gallery(rows)
    print(json.dumps({"gameplayScenes":count,"compositions":len(rows)}))


if __name__=="__main__":
    main()
