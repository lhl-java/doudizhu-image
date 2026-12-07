"""Normalize the selected wildcard effect originals and register their production art."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import runpy

from PIL import Image, ImageOps

from launch_art.wildcard_bomb_spec import SPECS, asset_id, sprite_path

ROOT = Path(__file__).resolve().parents[1]
MOTIONS = Path("assets/animations/table-extended/manifest.json")
ASSETS = Path("assets/game/manifest.json")
INDEX = Path("assets/game/runtime-index.json")
MODES = Path("assets/ui/runtime-kit/extended-mode-bindings.json")
REVIEW = Path("preview/wildcard-bomb-feedback/index.html")
REPORT = Path("docs/WILDCARD_BOMB_FEEDBACK_VALIDATION.json")


def relative(path):
    return path.relative_to(ROOT).as_posix()


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, document):
    destination = ROOT / path
    newline = "\r\n" if destination.is_file() and b"\r\n" in destination.read_bytes() else "\n"
    destination.write_text(json.dumps(document, ensure_ascii=False, indent=2)+"\n",
                           encoding="utf-8", newline=newline)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def export_sprite(key,spec):
    native = ROOT / "designs/fx/launch-wildcard" / f"{key}-native-v1.png"
    original = native.with_name(native.name+".generation.json")
    generation = read(original)
    assert generation["sha256"]==digest(native)
    assert generation["promptSha256"]==digest(ROOT / generation["prompt"])
    assert len(generation["references"])==4
    for source in generation["references"]:
        assert source["sha256"]==digest(ROOT / source["file"]), source["file"]
    with Image.open(native) as png:
        assert png.mode=="RGBA" and png.getchannel("A").getextrema()==(0,255)
        assert list(png.size)==[generation["width"],generation["height"]]
        image = png.copy()
    floor = spec["floor"]
    curve = [max(0,round((alpha-floor)*255/(255-floor))) for alpha in range(256)]
    alpha = image.getchannel("A").point(curve)
    box = alpha.getbbox()
    assert box and min(box[0],box[1],image.width-box[2],image.height-box[3])>=20,key
    image.putalpha(alpha)
    crop = ImageOps.contain(image.crop(box),(392,392),Image.Resampling.LANCZOS)
    final = Image.new("RGBA",(512,512))
    dst=((512-crop.width)//2,(512-crop.height)//2)
    final.alpha_composite(crop,dst)
    delivered = ROOT / sprite_path(key)
    delivered.parent.mkdir(parents=True,exist_ok=True)
    final.save(delivered,"PNG",optimize=True)
    with Image.open(delivered) as checked:
        channel=checked.getchannel("A")
        bounds=channel.getbbox()
        assert checked.mode=="RGBA" and checked.size==(512,512) and channel.getextrema()==(0,255)
        assert min(bounds[0],bounds[1],512-bounds[2],512-bounds[3])>=60
    record = delivered.with_suffix(".derivation.json")
    info = {
        "file":relative(delivered),"record":relative(record),"kind":"table-fx",
        "id":asset_id(key),"width":512,"height":512,"format":"PNG","pixelMode":"RGBA",
        "alphaExtrema":[0,255],"sha256":digest(delivered),
    }
    write(record, {
        "schemaVersion":1,**{k:v for k,v in info.items() if k!="record"},"userArtApproval":False,
        "derivedFrom":[{
            "file":relative(native),"absolutePath":native.resolve().as_posix(),"sha256":generation["sha256"],
            "record":relative(original),"recordSha256":digest(original),"purpose":spec["purpose"],
        }],
        "referenceUse":generation["references"],
        "operation":"Remove the low-alpha outer veil with a linear opacity remap, crop the remaining alpha envelope, then center a downsampled sprite on a transparent canvas.",
        "alphaFloor":floor,"sourceCropXYXY":list(box),"placementXY":list(dst),
        "outputAlphaBoundsXYXY":list(bounds),"outputPixels":list(crop.size),
    })
    return info


def timeline(key,spec,build_motion):
    name = asset_id(key)
    return build_motion({
        "id":name,"label":spec["label"],"sourceFile":sprite_path(key),"sourceId":name,
        "purpose":spec["purpose"],"durationMs":spec["duration"],
        "trigger":{"type":"wildcardBombPlayed","variant":key,"multiplier":spec["multiplier"]},
        "anchors":{"effectCenter":[.5,.48]},"basis":"fixed_point",
        "baseSizeViewportHeight":spec["relativeSize"],"arcLiftViewportHeight":0,
        "textSeparate":[spec["label"],f"×{spec['multiplier']}"],
        "keys":[(at,0,opacity,scale,rotation) for at,opacity,scale,rotation in spec["frames"]],
    })


def update_indexes(assets,clips):
    game = read(ASSETS)
    index = read(INDEX)
    new_ids={row["id"] for row in assets}
    finished=[row for row in game["assets"] if row["id"] not in new_ids]+assets
    assert len({row["id"] for row in finished})==len(finished)
    game["assets"]=finished
    game["counts"]=dict(Counter(row["kind"] for row in finished))
    game["total"]=len(finished)
    index["assetCount"]=len(finished)
    index["previewAssets"]=[row for row in index["previewAssets"] if row["id"] not in new_ids]+assets
    index.setdefault("tableEffects", {}).update({clip["id"]:{
        "source":clip["source"],"timeline":clip["timeline"],"durationMs":clip["durationMs"],
        "independentText":clip["playback"]["textSeparate"],
    } for clip in clips})
    mode = read(MODES)
    bomb = next(row for row in mode["additionalStates"] if row["key"]=="wildcard-bombs")
    bomb["review"]=REVIEW.as_posix()
    bomb["motionByBombType"]={key:asset_id(key) for key in SPECS}
    bomb["stagesByBombType"]={key:"table-"+asset_id(key) for key in SPECS}
    manifest = read(MOTIONS)
    manifest["clips"]=[clip for clip in manifest["clips"] if clip["id"] not in new_ids]+clips
    manifest["wildcardBombReview"]=REVIEW.as_posix()
    for path,doc in ((ASSETS,game),(INDEX,index),(MODES,mode),(MOTIONS,manifest)):
        write(path,doc)


def review_page(clips):
    samples=[]
    for (key,spec),clip in zip(SPECS.items(),clips):
        name=clip["id"]
        media="../../"+clip["review"]["image"]
        sprite="../../"+clip["source"]
        samples.append(f'''
<article id="{name}"><h2>{spec["label"]} ×{spec["multiplier"]}</h2>
<div class="images"><img src="{sprite}" width="512" height="512" alt="{spec["label"]}透明图">
<div><img src="{media}" width="400" height="225" alt="{spec["label"]}动画" data-play="{media}">
<button type="button" data-replay>重播动效</button></div></div>
<div class="links"><a href="../release-mode-art/index.html#table-{name}">牌桌画面</a>
<a href="../../{clip["timeline"]}">时序</a>
<a href="../../designs/fx/launch-wildcard/{key}-native-v1.png">原画</a>
<a href="../../prompts/fx/launch-wildcard/{key}-v1.txt">提示词</a>
<a href="../../designs/fx/launch-wildcard/{key}-native-v1.png.generation.json">实际参考与生成记录</a>
<a href="../../{clip["sourceRecord"]}">透明导出记录</a>
<a href="../../{clip["review"]["record"]}">逐帧核对</a></div></article>''')
    output = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>道友请出牌 · 癞子炸弹动效</title>
<style>
:root {{font:18px/1.55 system-ui,"Microsoft YaHei",sans-serif;background:#f5ead4;color:#223f36}}
body,h1,h2,p {{margin:0}} header {{background:#1f493a;color:#fff4d8;border-bottom:4px solid #b39156}}
.wrap {{width:min(1170px,100%);margin:auto;padding:25px;box-sizing:border-box}}
h1 {{font:700 clamp(2rem,4vw,3rem)/1.2 KaiTi,serif;margin-bottom:8px}}
article {{background:#fff9ee;border:1px solid #c7ab76;border-radius:11px;margin-bottom:17px;padding:17px}}
.images {{display:grid;grid-template-columns:1fr 2fr;gap:10px;margin:10px 0;background:#225042;border-radius:8px;padding:7px}}
img {{display:block;width:100%;height:auto;max-height:280px;object-fit:contain}} a {{color:#1a624b}}
.links {{display:flex;flex-wrap:wrap;gap:8px 20px}}
button {{font:inherit;color:#fff4d8;background:#1c4b3b;border:1px solid #d2af70;border-radius:6px;padding:4px 12px;cursor:pointer}}
:focus-visible {{outline:3px solid #bc6745;outline-offset:2px}} header a {{color:#f6d395}}
</style></head><body>
<header><div class="wrap"><h1>道友请出牌 · 癞子炸弹动效</h1>
<p>三种牌型使用独立透明素材。牌型和倍率由单独的文字层显示。</p>
<a href="../review-current.html">全套审核</a></div></header>
<main class="wrap">{''.join(samples)}</main>
<script>
document.addEventListener('click', event => {{
  const button = event.target.closest('[data-replay]');
  if (!button) return;
  const image = button.parentElement.querySelector('[data-play]');
  image.src = image.dataset.play + '?play=' + Date.now();
}});
</script></body></html>
'''
    draft=ROOT / REVIEW
    draft.parent.mkdir(parents=True,exist_ok=True)
    draft.write_text(output,encoding="utf-8",newline="\n")


def main():
    engine = runpy.run_path(str(ROOT / "assets/animations/table-extended/build_review.py"))
    images = [export_sprite(key,spec) for key,spec in SPECS.items()]
    clips = [timeline(key,spec,engine["build"]) for key,spec in SPECS.items()]
    update_indexes(images,clips)
    review_page(clips)
    write(REPORT,{
        "schemaVersion":1,"status":"candidate_pending_user_review","userArtApproval":False,
        "scope":"Three independently illustrated wildcard feedback sprites and transparent one-shot timelines.",
        "review":REVIEW.as_posix(),"productionSprites":images,
        "motionClips":[{**clip,"normalizedFrames":clip["review"]["frameCount"]} for clip in clips],
        "checks":["Exact source, prompt and reference hashes","RGBA sprites with at least 60px of transparent perimeter",
                  "WebP decoded frames match rendered visible RGB, alpha and timing; transparent first and last frames"],
    })
    print(json.dumps({"productionSprites":len(images),"motionClips":len(clips),
                      "verifiedFrames":sum(clip["review"]["frameCount"] for clip in clips)}))


if __name__=="__main__":
    main()
