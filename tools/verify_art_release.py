"""Verify the release art, portable indexes and offline review entry points."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import json
import re
import subprocess

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def local(filename):
    path = (ROOT / filename).resolve()
    assert path.is_relative_to(ROOT) and path.is_file(), filename
    return path


def read(filename):
    return json.loads(local(filename).read_bytes())


def digest(filename):
    return sha256(local(filename).read_bytes()).hexdigest()


class ReviewLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.links.update(values[key] for key in ("src", "href", "poster") if key in values)
        if values.get("id"):
            assert values["id"] not in self.anchors, values["id"]
            self.anchors.add(values["id"])


def link_target(page, entry):
    url = urlsplit(entry)
    assert not url.scheme and not url.netloc, (page, entry)
    target = local((Path(page).parent / unquote(url.path)).as_posix() if url.path else page)
    if url.fragment and target.suffix == ".html":
        parser = ReviewLinks()
        parser.feed(target.read_text(encoding="utf-8"))
        assert unquote(url.fragment) in parser.anchors, (page, entry)
    return target


def review_links(filename):
    markup = local(filename).read_text(encoding="utf-8")
    review = ReviewLinks()
    review.feed(markup)
    css_paths = {match[1] for match in re.findall(r'url\((["\x27]?)([^)\x27"]+)\1\)', markup)}
    return len({link_target(filename, path) for path in review.links | css_paths})


def verify_asset_package():
    manifest = read("assets/game/manifest.json")
    index = read("assets/game/runtime-index.json")
    atlas = read("assets/game/atlas.json")
    plan = read("assets/game/loading-plan.json")
    kit = read("assets/ui/runtime-kit/manifest.json")
    metrics = read("assets/ui/runtime-kit/control-metrics.json")["assets"]
    chosen = read("assets/ui/runtime-kit/release-art-assets-20261206.json")
    by_id = {asset["id"]: asset for asset in manifest["assets"]}
    by_file = {asset["file"]: asset for asset in manifest["assets"]}
    assert len(by_id) == len(by_file) == manifest["total"]
    assert Counter(row["kind"] for row in by_id.values()) == manifest["counts"]
    assert index["assetCount"] == len(by_id) and index["metrics"] == metrics
    assert len(metrics) == len({m["key"] for m in metrics}) == 132
    assert {a["file"] for a in index["previewAssets"]} == by_file.keys()
    for filename, asset in by_file.items():
        assert digest(filename) == asset["sha256"], filename
        local(asset["record"])
        with Image.open(local(filename)) as image:
            assert image.format == "PNG" and image.size == (asset["width"], asset["height"]), filename
            image.load()
    kit_icons = {item["id"]: item for item in kit["assets"] if item["kind"] == "icon"}
    assert len(kit_icons) == kit["counts"]["icons"] == 92
    for name in ("gourd", "thunder"):
        ident = f"icon-emote-{name}"
        asset = by_id[ident]
        assert asset["file"] == kit_icons[ident]["file"] == index["icons"][ident]
        assert digest(asset["record"]) == asset["recordSha256"]
        export = read(asset["record"])
        assert export["sha256"] == asset["sha256"] and export["alphaExtrema"] == [0, 255]
        assert digest(export["derivedFrom"]["file"]) == export["derivedFrom"]["sha256"]
        with Image.open(local(asset["file"])) as image:
            assert image.mode == "RGBA" and image.getchannel("A").getextrema() == (0, 255)
    reviewed_sources = read("docs/UI_SIX_PROVENANCE_20261206.json")
    assert reviewed_sources["counts"]["byteExactHistoricalExportReplays"] == 14
    release_provenance = {row["id"]: row for row in reviewed_sources["assets"]}
    for source in chosen["assets"]:
        ident, filename = source["id"], source["file"]
        assert filename == index["icons"][ident] == by_id[ident]["file"] == kit_icons[ident]["file"]
        assert source["sha256"] == by_id[ident]["sha256"] == kit_icons[ident]["sha256"]
        assert source["recordSha256"] == digest(source["record"])
        assert source["status"] == "candidate_pending_user_review"
        with Image.open(local(filename)) as image:
            assert image.mode == "RGBA"
            bounds = image.getchannel("A").getbbox()
            assert bounds and all(x > 0 for x in (bounds[0], bounds[1], image.width-bounds[2], image.height-bounds[3]))
        if ident in release_provenance:
            evidence = release_provenance[ident]
            assert digest(evidence["native"]["file"]) == evidence["native"]["sha256"]
            assert digest(evidence["prompt"]["file"]) == evidence["prompt"]["sha256"]

    textures, frames = atlas["textures"], atlas["frames"]
    assert len(textures) == 6 and len(frames) == len({f["source"] for f in frames}) == 236
    margin = atlas["gutter"]
    assert margin == 4 and atlas["scale"] == 1
    for i, texture in enumerate(textures):
        assert digest(texture["file"]) == texture["sha256"]
        areas = []
        with Image.open(local(texture["file"])) as page:
            assert page.mode == "RGBA" and page.size == (texture["width"], texture["height"])
            for n, frame in enumerate(frames):
                if frame["texture"] != i:
                    continue
                x,y,w,h = frame["rect"]
                assert x >= margin and y >= margin and x+w+margin <= page.width and y+h+margin <= page.height
                assert not frame["rotated"] and not frame["trimmed"]
                assert by_file[frame["source"]]["sha256"] == frame["sourceSha256"]
                with Image.open(local(frame["source"])) as sprite:
                    assert page.crop((x,y,x+w,y+h)).tobytes() == sprite.convert("RGBA").tobytes(), frame["source"]
                for xx, yy, ww, hh in areas:
                    assert x+w+margin <= xx or xx+ww+margin <= x or y+h+margin <= yy or yy+hh+margin <= y
                areas.append((x,y,w,h))
                tres = local(f"assets/game/godot/sprite-{n:03}.tres").read_text(encoding="utf-8")
                assert f'path="res://{texture["file"]}"' in tres and f"region = Rect2({x}, {y}, {w}, {h})" in tres
                for edge in ((x-margin,y-margin,x+w+margin,y),(x-margin,y+h,x+w+margin,y+h+margin),
                             (x-margin,y,x,y+h),(x+w,y,x+w+margin,y+h)):
                    assert page.crop(edge).getchannel("A").getbbox() is None, frame["source"]
    assert plan["counts"]["sourcePngs"] == len(by_file)
    assert plan["counts"]["atlasCoveredSources"] == len(frames)
    assert plan["counts"]["atlasTextures"] == len(textures)
    assert plan["checks"]["errors"] == []
    assert plan["counts"]["productionStandaloneSources"] == len(by_file)-len(frames)-manifest["counts"]["actor-preview-sheet"]
    for evidence in plan["inputEvidence"]:
        assert digest(evidence["file"]) == evidence["sha256"], evidence["file"]
    return manifest, index, plan, chosen


def verify_states_and_motion(manifest, index, loading):
    screens = read("runtime/screens.json")["screens"]
    design_scope = read("docs/UI_SCOPE.json")["pages"]
    filemap = read("assets/ui/runtime-kit/mapping.json")
    assert digest("assets/ui/runtime-kit/mapping.json") == read("assets/game/resolved-screen-art.json")["sourceSha256"]
    assert len(screens) == len(design_scope) == len(filemap["pages"]) == 60
    assert sum(len(s["states"]) for s in screens) == len(read("runtime/state-art.json")["states"]) == 223
    for page in design_scope:
        for key in ("output", "generation", "stateSpec"):
            local(page[key])
    assert len(index["cards"]) == 54 and len(index["actors"]) == 3 and len(index["animations"]) == 15
    mode_screen = next(s for s in screens if s["id"] == "03-classic-select")
    assert [v["icon"] for v in mode_screen["items"]] == ["classic", "icon-mode-noshuffle-standard", "icon-mode-laizi", "icon-mode-tiandi-laizi"]
    for page in screens:
        for control in page["items"] + page["controls"]:
            if control["icon"]:
                assert control["icon"] in index["icons"], (page["id"], control["icon"])
    mode_path = manifest["modeArtBindings"]
    assert mode_path == index["modeArtBindings"]
    modes = read(mode_path)
    assert [a["tier"] for a in modes["modeTiles"]] == list(range(1,12))
    entries = modes["tableStates"] + modes["supportingScreens"] + modes["additionalStates"] + modes["modeTiles"]
    for row in entries:
        for icon in (row.get("icons", []) + ([row["icon"]] if row.get("icon") else []) +
                     [team["icon"] for team in row.get("teams", [])]):
            local(index["icons"][icon])
        if link := (row.get("review") or row.get("preview")):
            link_target("README.md", link)

    motion_path = manifest["extendedTableMotion"]
    assert motion_path == index["extendedTableMotion"] == modes["motionManifest"]
    motion = read(motion_path)
    clips = {clip["id"]: clip for clip in motion["clips"]}
    emotes = {"ingot": "reward-sparkle", "flower": "spring-petals", "gourd": "play-glow", "thunder": "bomb-burst"}
    assert clips.keys() == {"card-warning-bell", "wildcard-bomb-soft", "wildcard-bomb-hard", "wildcard-bomb-pure",
                            *(f"flying-{key}" for key in emotes)}
    fx_durations = {row["id"]: read(row["timeline"])["durationMs"] for row in read("assets/fx/manifest.json")["assets"]}
    puzzle_path = manifest["puzzleTower"]
    assert index["puzzleTower"] == puzzle_path
    puzzles = read(puzzle_path)
    assert [row["number"] for row in puzzles["puzzles"]] == list(range(1, 21))
    assert puzzles["start"]["openHandSeats"] == [1, 2]
    contracts = {mode_path,motion_path,puzzle_path}
    for clip in clips.values():
        assert clip["loop"] is False
        assert digest(clip["source"]) == clip["sourceSha256"]
        assert digest(clip["timeline"]) == clip["timelineSha256"]
        if clip["id"].startswith("flying-"):
            key = clip["id"].removeprefix("flying-")
            playback = read(clip["timeline"])
            assert playback["triggers"] == {"type": "emote", "id": key, "changesGameValues": False}
            hit = playback["impact"]
            assert hit["effectId"] == emotes[key] and hit["anchor"] == "toSeat"
            assert hit["atMs"] == playback["path"]["durationMs"] == 520
            assert clip["durationMs"] == hit["atMs"] + fx_durations[hit["effectId"]]
            assert index["tableEffects"][clip["id"]]["timeline"] == clip["timeline"]
        contracts.add(clip["timeline"])
        sample = clip["review"]
        assert digest(sample["image"]) == sample["sha256"]
        local(sample["record"])
        with Image.open(local(sample["image"])) as image:
            assert image.is_animated
            durations = []
            for i in range(image.n_frames):
                image.seek(i)
                image.load()
                assert image.mode == "RGBA"
                durations.append(image.info["duration"])
            assert sum(durations) == sample["durationMs"] >= clip["durationMs"]
    for route in loading["loadingRoutes"]:
        assert contracts <= set(route["files"]), route["id"]
    font = read("assets/game/font-requirements.json")
    for e in font["inputEvidence"] + [font["characterSet"],font["css"]]:
        assert digest(e["file"]) == e["sha256"]
    charset=local(font["characterSet"]["file"]).read_text(encoding="utf-8")
    assert set("癞青龙朱雀接风晋级") <= set(charset)
    return {"baseUiDesigns":len(design_scope), "visualStates":223, "modeTiers":len(modes["modeTiles"]),
            "variantArtBindings":len(entries), "characterMotionClips":len(index["animations"]),
            "extendedMotionClips":{key:clip["durationMs"] for key,clip in clips.items()},
            "requiredTextCodepoints":font["characterSet"]["uniqueCodepoints"]}


def node_checks():
    tools = {
        "tools/verify_art_runtime.mjs":"docs/RUNTIME_INTEGRATION_VALIDATION.json",
        "tools/verify_state_semantics.mjs":"docs/STATE_SEMANTICS_VALIDATION_20261127.json",
    }
    checks = {}
    for tool, destination in tools.items():
        prior = local(destination).read_bytes()
        try:
            run = subprocess.run(["node",str(local(tool))],cwd=ROOT,check=True,
                                 capture_output=True,text=True,encoding="utf-8")
            checks[tool] = json.loads(run.stdout)
        finally:
            (ROOT/destination).write_bytes(prior)
    return checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", default="docs/ART_RELEASE_VALIDATION_20261206.json")
    args=parser.parse_args()
    manifest,index,plan,chosen=verify_asset_package()
    states=verify_states_and_motion(manifest,index,plan)
    report_path=ROOT/args.report
    assert report_path.resolve().is_relative_to(ROOT)
    if not report_path.exists():
        report_path.write_text("{}\n",encoding="utf-8")
    review_files=(
        "preview/review-current.html","preview/release-art-20261206/index.html",
        "preview/release-mode-art/index.html","preview/wildcard-bomb-feedback/index.html",
        "preview/review-extended-table-20261206/index.html","preview/review-extended-lobby-20261206/index.html",
        "preview/release-extended-motion-20261206/index.html","preview/review-ui-gaps-20261206/index.html",
        "preview/review-ui-six-20261204/index.html",
    )
    report = {
        "schemaVersion":1,"verifiedAt":datetime.now(timezone.utc).isoformat(),
        "status":"technically_verified_art_release_candidate_pending_visual_acceptance",
        "userArtApproval":False,"productionClientAcceptanceVerified":False,"browserOrGuiUsed":False,
        "review":review_files[1],"counts":plan["counts"],
        "verifiedReleaseSprites":len(chosen["assets"]),"layoutAndMotion":states,
        "reviewLocalFiles":{path:review_links(path) for path in review_files},"nodeMockChecks":node_checks(),
        "notes":["以真实 PNG、图集、控件与旁置来源记录核对画面素材包。",
                 "浏览器和客户端没有运行；人工画面、平台字体和真机性能验收状态单列。"],
    }
    report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps({"counts":report["counts"],"layoutAndMotion":states,"reviewLocalFiles":report["reviewLocalFiles"],
                      "nodeMockChecks":report["nodeMockChecks"]},ensure_ascii=False))


if __name__ == "__main__":
    main()
