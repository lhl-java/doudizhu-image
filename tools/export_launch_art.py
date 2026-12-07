"""Compile and verify a self-contained Doudizhu art handoff ZIP."""
from __future__ import annotations

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import json
import os
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from export_platform_icons import validate_raster as validate_platform_icon
from launch_art.full_states import clean, copy_for
from render_launch_art import ROOT, VIEWS, intersects

GAME = "assets/game/manifest.json"
ATLAS = "assets/game/atlas.json"
INDEX = "assets/game/runtime-index.json"
FULL = "preview/full-launch-art/manifest.json"
EXTENSIONS = ("preview/launch-visuals-20261206/manifest.json", "preview/release-mode-art/manifest.json")
FONTS = "assets/fonts/ui-release/manifest.json"
BRAND = "assets/brand/exports/manifest.json"
PLATFORM_BRAND = "assets/brand/exports/platform/manifest.json"
PLATFORM_BRAND_GUIDE = "assets/brand/exports/platform/README.md"
REPORT = Path("docs/ART_HANDOFF_PACKAGE_VALIDATION.json")
DEFAULT_ZIP = Path(".work/delivery/daoyou-doudizhu-launch-art.zip")
ZIP_TIME = (2026, 12, 6, 0, 0, 0)


def read(path):
    return json.loads((ROOT / path).read_bytes())


def hash_bytes(data):
    return sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2)+"\n").encode("utf-8")


def choose(record, keys):
    return {key: record[key] for key in keys if key in record}


def file_path(name):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing repository file: {name}")
    return path


class ResourceCatalog:
    """Map existing sprites and standalone textures to one portable loading route."""

    def __init__(self, route):
        atlas = read(ATLAS)
        game = read(GAME)
        runtime = read(INDEX)
        self.textures = {}
        self.visuals = {}
        self.files = {}
        self.asset_aliases = {}
        self.repo_art = {row["file"]: row for row in game["assets"] if row["kind"]!="actor-preview-sheet"}
        self.route = route
        frames = {row["source"]: row for row in atlas["frames"]}
        metrics = {row["file"]: row for row in runtime["metrics"]}
        for file, row in self.repo_art.items():
            ident = row["id"]
            frame = frames.get(file) if route=="atlas" else None
            if frame:
                page = atlas["textures"][frame["texture"]]
                texture_file = page["file"]
                rect = frame["rect"]
                pixel_size = [page["width"],page["height"]]
                texture_hash = page["sha256"]
                assert frame["sourceSha256"]==row["sha256"],file
            else:
                texture_file = file
                pixel_size = [row["width"],row["height"]]
                rect = [0,0,*pixel_size]
                texture_hash = row["sha256"]
            self.textures.setdefault(texture_file,{"size":pixel_size,"sha256":texture_hash})
            width,height = row["width"],row["height"]
            ux,uy = rect[0],pixel_size[1]-rect[1]-height
            visual = {
                "kind": row["kind"], "texture": texture_file, "rect": rect,
                "unityRect": [ux,uy,width,height], "sourceSize": [width,height],
                "sourceSha256": row["sha256"],
            }
            useful = choose(metrics.get(file,{}),("resizeMode","nineSliceInsets","padding","minimumLogicalSize","recommendedLogicalSize","hitbox"))
            if useful:
                visual["metrics"] = useful
                if border := useful.get("nineSliceInsets"):
                    visual["unityBorder"] = [border[k] for k in ("left","bottom","right","top")]
            self.visuals[ident] = visual
            self.asset_aliases[file] = ident
        self.bindings = {
            key: self.replace_art(runtime[key]) for key in ("scenes","tables","controls","cards","icons","skins","brand","events")
        }
        self.actors = {}
        for ident,row in runtime["actors"].items():
            anchor = row["anchor"]
            self.actors[ident] = self.replace_art(choose(row,("name","master","win","lose","expressions","anchor")))
            self.actors[ident]["pivotUnity"]=[anchor[0]/1024,1-anchor[1]/1024]
            self.actors[ident]["expressionAnchor"]=[128,244]
        self.costumes = {}
        for costume in runtime["costumes"]:
            output = choose(costume,("name","file","anchor","poses","characterId"))
            output["characterId"]="daotong"
            output.setdefault("anchor",runtime["actors"]["daotong"]["anchor"])
            if "poses" not in output:
                output["poses"]={role:runtime["actors"]["daotong"][role] for role in ("master","win","lose")}
            self.costumes[costume["id"]]=self.replace_art(output)
        for file, row in self.textures.items():
            path = file_path(file)
            assert hash_bytes(path.read_bytes())==row["sha256"], file
            self.files[file]=path

    def replace_art(self, value):
        if isinstance(value,str) and value.endswith(".png"):
            return self.asset_aliases[value]
        if isinstance(value,list):
            return [self.replace_art(child) for child in value]
        if isinstance(value,dict):
            return {key:self.replace_art(child) for key,child in value.items()}
        return value

    def ready_metadata(self):
        return {"schemaVersion":1,"loadingRoute":self.route,"pixelCoordinates":"top-left, x right, y down, straight alpha",
                "textures":self.textures,"assets":self.visuals,"byRepositoryPath":self.asset_aliases,
                "bindings":self.bindings,"actors":self.actors,"costumes":self.costumes}


class LayoutCompiler:
    def __init__(self, catalog, fonts):
        self.catalog = catalog
        self.fonts = fonts
        self.font_paths = {role: file_path(entry["file"]) for role,entry in fonts.items()}
        self.cmaps = {role: set(TTFont(path).getBestCmap()) for role,path in self.font_paths.items()}
        self.draw = ImageDraw.Draw(Image.new("RGB",(1,1)))
        self.fallbacks = Counter()
        self.text_runs = 0

    @lru_cache(maxsize=192)
    def font(self, role, size):
        return ImageFont.truetype(str(self.font_paths[role]),size)

    def text(self, row):
        value, preferred = row["text"], row["fontRole"]
        required = {ord(c) for c in value if c not in "\n\r\t"}
        role = preferred if required <= self.cmaps[preferred] else "body"
        assert required <= self.cmaps[role],value
        if role != preferred:
            self.fallbacks[preferred] += 1
        x,y,width,height = row["box"]
        prior = row["inkRect"]
        # Use the original ink envelope so a metrically different open font cannot cover art or adjacent text.
        ink_width,ink_height = prior[2]-prior[0],prior[3]-prior[1]
        align = "left" if prior[0]==x and ink_width<width-1 else "center"
        for size in range(row["fontPx"],9,-1):
            face = self.font(role,size)
            bounds = self.draw.multiline_textbbox((0,0),value,font=face,spacing=4,align=align)
            text_w,text_h = bounds[2]-bounds[0],bounds[3]-bounds[1]
            if text_w<=ink_width and text_h<=ink_height:
                break
        else:
            raise ValueError(f"Bundled font does not fit: {value!r} in {row['box']}")
        px = x if align=="left" else x+(width-text_w)//2
        py = y+(height-text_h)//2
        self.text_runs += 1
        return {"value":value,"fontRole":role,"preferredRole":preferred,"sizePx":size,"color":row["color"],
                "align":align,"lineSpacingPx":4,"rect":row["box"],"inkRect":[px,py,px+text_w,py+text_h],
                "drawingOrigin":[px-bounds[0],py-bounds[1]],"fitReference":"preview ink envelope",
                "purpose":row["purpose"]}

    def layers(self, record):
        typeset = [self.text(row) for row in record["typesetText"]]
        for index,row in enumerate(typeset):
            assert not any(intersects(row["inkRect"], prior["inkRect"]) for prior in typeset[:index]), row["value"]
        objects = []
        refs = set()
        for layer in record["assetGeometries"]:
            if "textIndex" in layer:
                objects.append({"type":"text",**typeset[layer["textIndex"]]})
            elif "file" in layer:
                ident = self.catalog.asset_aliases[layer["file"]]
                refs.add(ident)
                props = choose(layer,("rect","fit","purpose","cropCenter","sourceCrop","sourceSlice","displayedSlice"))
                objects.append({"type":"image","asset":ident,**props})
            else:
                objects.append({"type":"solid",**choose(layer,("rect","fill","radiusPx"))})
        return {"layers":objects,"textureFiles":sorted({self.catalog.visuals[ref]["texture"] for ref in refs})}

    def views(self, view_rows):
        return {view: self.compile_view(row) for view,row in view_rows.items()}

    def compile_view(self, row):
        record = read(row["record"])
        return {"canvas":record["canvas"],"safeRect":record["safeRect"],
                "sourceDerivation":row["record"], **self.layers(record)}

    def all(self):
        full = read(FULL)
        screens = {ident:{"title":row["title"],"views":self.views(row["views"])}
                   for ident,row in full["screens"].items()}
        contexts = {ident:self.views(row) for ident,row in full["contexts"].items()}
        state_rows = {}
        for ident,row in full["states"].items():
            state = choose(row,("screen","index","name","title","mode","modal","context","layout"))
            if row["mode"]=="layer":
                state.update(self.layers(row))
            state_rows[ident] = state
        extension_views = {}
        for manifest in EXTENSIONS:
            if not (ROOT / manifest).is_file():
                continue
            for record in read(manifest)["compositions"]:
                row = extension_views.setdefault(record["case"],{"title":record["title"],"views":{}})
                assert record["layout"] not in row["views"],record["file"]
                row["views"][record["layout"]]=self.compile_view(record)
        coordinate = full["stateCoordinateSpace"]["canvas"]
        return {"schemaVersion":1,"canvas":VIEWS,"stateLayerCanvas":coordinate,
                "stateLayerOffset":"center relative; add (target width - reference width) / 2 to x",
                "modalBackgroundRGBA":[20,42,33,138],
                "screens":screens,"contexts":contexts,"states":state_rows,"extendedStages":extension_views}


def motion_catalog(catalog):
    actor_manifest = read("assets/animations/characters/manifest.json")
    actor = {}
    for entry in actor_manifest["clips"]:
        source = read(entry["file"])
        body = choose(source,("actor","action","durationMs","loop","keyframes","interpolation","pivot","events","hud"))
        actor[entry["id"]]=catalog.replace_art(body)
    fx = {}
    for entry in read("assets/fx/manifest.json")["assets"]:
        raw = read(entry["timeline"])
        record = choose(raw,("durationMs","loop","blend","event","keyframes","interpolation","translationUnit",
                             "stopEvent","anchor","z","maxDisplaySize"))
        record["sourceAsset"]=catalog.asset_aliases[entry["file"]]
        record["baseSpriteSize"]=read(entry["frames"]).get("baseSpriteSize",300)
        fx[entry["id"]] = record
    table = {}
    for entry in read("assets/animations/table-extended/manifest.json")["clips"]:
        raw = read(entry["timeline"])
        props = choose(raw,("durationMs","loop","timeUnit","interpolation","blend","spritePivotNormalized",
                            "triggers","textSeparate","anchors","baseSizeViewportHeight","path","keyframes","state","impact"))
        table[entry["id"]] = {"sourceAsset":catalog.asset_aliases[entry["source"]],"label":entry["label"],**props}
    return {"schemaVersion":1,"actors":actor,"effects":fx,"table":table}


def mode_catalog(catalog):
    def strip_review(value):
        if isinstance(value,dict):
            return {key:strip_review(child) for key,child in value.items() if key not in ("review","preview","motionManifest")}
        if isinstance(value,list):
            return [strip_review(child) for child in value]
        return value
    return catalog.replace_art(strip_review(read("assets/ui/runtime-kit/extended-mode-bindings.json")))


def locale_catalog(catalog):
    raw = read("runtime/copy.zh-CN.json")
    if branding := raw.get("brand"):
        raw["brand"] = catalog.replace_art(choose(branding,("name","subtitle","genre","displayName","slogan","logo")))
    phases = {}
    for state in read("runtime/state-art.json")["states"]:
        title, body = copy_for(state)
        actions = [{"label":clean(action["label"]),"disabled":action["disabled"]} for action in state["actions"]]
        phases[state["id"]]={"title":title,"body":body,"actions":actions}
    return {**raw,"states":phases}


def scene_contract(catalog):
    doc = read("assets/scenes/scenes.json")
    rows={}
    for asset in doc["assets"]:
        rows[asset["logicalId"]]={
            "asset":catalog.asset_aliases[asset["file"]],
            **choose(asset,("layer","z","fit","anchor","safeAreaNormalized","width","height"))
        }
    return {"schemaVersion":1,"logicalViewport":doc["logicalViewport"],"scenes":rows}


def brand_catalog(resources):
    manifest = read(BRAND)
    platform = read(PLATFORM_BRAND)
    source = manifest["source"]
    assert platform["source"]["file"] == source
    source_id = resources.asset_aliases[source]
    source_record = "assets/brand/app-icon.generation.json"
    exports = manifest["exports"] + platform["exports"]
    catalog = {"schemaVersion": 1, "sourceAsset": source_id, "sourceFile": source,
               "sourceRecord": source_record, "platformGuide": PLATFORM_BRAND_GUIDE, "exports": exports}
    files = {BRAND, PLATFORM_BRAND, PLATFORM_BRAND_GUIDE, source, source_record}
    for export in exports:
        files.update((export["file"], export["record"]))
    return catalog, {name: file_path(name) for name in files}


def files_to_archive(route):
    resources = ResourceCatalog(route)
    fonts = read(FONTS)["roles"]
    compiler = LayoutCompiler(resources,fonts)
    layouts = compiler.all()
    brand, brand_files = brand_catalog(resources)
    info = {
        "art/assets.json": resources.ready_metadata(),
        "art/layouts.json": layouts,
        "art/motion.json": motion_catalog(resources),
        "art/modes.json": mode_catalog(resources),
        "art/locale-zh-CN.json": locale_catalog(resources),
        "art/scenes.json": scene_contract(resources),
        "art/puzzle-tower.json": read("assets/game/puzzle-tower.json"),
        "art/brand.json": brand,
        "art/fonts.json": {"schemaVersion":1,"roles":fonts,"fixedLanguage":"zh-CN"},
    }
    files = {**resources.files, **brand_files, **{file:json_bytes(body) for file,body in info.items()}}
    for font in fonts.values():
        for key in ("file","licenseFile"):
            files[font[key]] = file_path(font[key])
    files["READ-ME.md"]=file_path("assets/game/LAUNCH_ART_HANDOFF.md")
    return files, {
        "textRunsFitted":compiler.text_runs,
        "titleFallbacksToBody":compiler.fallbacks["title"],
        "coverage": {
            "baseScreens":len(layouts["screens"]),"states":len(layouts["states"]),
            "extendedStages":len(layouts["extendedStages"]),"texturePngs":len(resources.textures),
            "spriteIds":len(resources.visuals),"actorClips":len(info["art/motion.json"]["actors"]),
            "fxClips":len(info["art/motion.json"]["effects"]),"tableClips":len(info["art/motion.json"]["table"]),
            "brandIconExports":len(brand["exports"]),
            "puzzleBoards":len(info["art/puzzle-tower.json"]["puzzles"]),
        },
    }


def safe_archive_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or str(path)!=name:
        raise ValueError(f"Invalid archive member: {name}")


def verify_package_references(value,members):
    if isinstance(value,str) and value.startswith(("assets/","runtime/","preview/","config/")):
        assert value in members,value
    elif isinstance(value,dict):
        for key,child in value.items():
            if key!="sourceDerivation":
                verify_package_references(child,members)
    elif isinstance(value,list):
        for child in value:
            verify_package_references(child,members)


def member(archive, name, data):
    safe_archive_name(name)
    info = ZipInfo(name,ZIP_TIME)
    info.compress_type = ZIP_STORED if name.endswith((".png",".otf",".ttf")) else ZIP_DEFLATED
    info.external_attr = 0o100644<<16
    archive.writestr(info,data,compresslevel=6)


def write_archive(output, files, report, route):
    manifest = {"schemaVersion":2,"loadingRoute":route,**report,"files":{}}
    temp = output.with_suffix(output.suffix+".tmp")
    try:
        with ZipFile(temp,"w",allowZip64=True) as archive:
            for name,value in sorted(files.items()):
                data = value.read_bytes() if isinstance(value,Path) else value
                manifest["files"][name]={"bytes":len(data),"sha256":hash_bytes(data)}
                member(archive,name,data)
            member(archive,"art/manifest.json",json_bytes(manifest))
        checked = verify_archive(temp)
        os.replace(temp,output)
    finally:
        if temp.is_file():
            temp.unlink()
    return checked


def verify_brand(archive, sprites):
    brand = json.loads(archive.read("art/brand.json"))
    source = brand["sourceFile"]
    source_checksum = hash_bytes(archive.read(source))
    source_record = json.loads(archive.read(brand["sourceRecord"]))
    assert source_record["sha256"] == source_checksum and brand["sourceAsset"] in sprites
    standard = json.loads(archive.read(BRAND))["exports"]
    platform = json.loads(archive.read(PLATFORM_BRAND))["exports"]
    assert standard + platform == brand["exports"]
    checked = set()
    for row in brand["exports"]:
        name = row["file"]
        data = archive.read(name)
        assert name not in checked and hash_bytes(data) == row["sha256"], name
        if row["record"] != PLATFORM_BRAND:
            proof = json.loads(archive.read(row["record"]))
            assert proof == {key: value for key, value in row.items() if key != "record"}, name
        if "bytes" in row:
            assert row["bytes"] == len(data), name
        assert any(entry["file"] == source and entry["sha256"] == source_checksum for entry in row["derivedFrom"]), name
        if name.endswith(".json"):
            json.loads(data)
        elif name.endswith(".xml"):
            ElementTree.fromstring(data)
        elif row.get("format") in {"ICNS", "ICO"}:
            validate_platform_icon(data, row["format"], row["width"], row["sizes"])
        else:
            with Image.open(BytesIO(data)) as image:
                image.load()
                assert image.format == row.get("format", "PNG"), name
                assert image.size == (row["width"], row["height"]), name
                if row in standard:
                    assert image.mode == "RGB", name
                if row.get("platform") == "ios" and image.format == "PNG":
                    assert image.mode == "RGB", name
        checked.add(name)
    return len(checked)


def verify_archive(path):
    with ZipFile(path) as archive:
        all_members = archive.namelist()
        for name in all_members:
            safe_archive_name(name)
        assert len(all_members)==len(set(all_members)), "Duplicate archive member"
        manifest = json.loads(archive.read("art/manifest.json"))
        assert manifest["schemaVersion"] in (1, 2)
        assert set(all_members)-{"art/manifest.json"}==manifest["files"].keys()
        verified = 0
        for name,entry in manifest["files"].items():
            content = archive.read(name)
            assert len(content)==entry["bytes"] and hash_bytes(content)==entry["sha256"],name
            verified += 1
            if name.startswith("art/") and name.endswith(".json"):
                verify_package_references(json.loads(content),manifest["files"])
        asset_doc = json.loads(archive.read("art/assets.json"))
        layout_doc = json.loads(archive.read("art/layouts.json"))
        motion_doc = json.loads(archive.read("art/motion.json"))
        fonts = json.loads(archive.read("art/fonts.json"))["roles"]
        textures = asset_doc["textures"]
        sprites = asset_doc["assets"]
        if manifest["schemaVersion"] == 2:
            assert verify_brand(archive, sprites) == manifest["coverage"]["brandIconExports"]
        resolved = set(asset_doc["byRepositoryPath"].values())
        assert resolved==sprites.keys()
        grouped = {name:[] for name in textures}
        for ident,row in sprites.items():
            grouped[row["texture"]].append(ident)
        for texture,take in grouped.items():
            ref = textures[texture]
            data = archive.read(texture)
            assert ref["sha256"]==hash_bytes(data),texture
            with Image.open(BytesIO(data)) as image:
                image.load()
                assert image.format=="PNG" and list(image.size)==ref["size"],texture
                for ident in take:
                    value = sprites[ident]
                    x,y,w,h = value["rect"]
                    assert 0<=x<x+w<=image.width and 0<=y<y+h<=image.height,ident
                    assert value["sourceSize"]==[w,h],ident
                    assert value["unityRect"]==[x,image.height-y-h,w,h],ident
        inline = list(layout_doc["states"].values())
        screens = [variant for row in layout_doc["screens"].values() for variant in row["views"].values()]
        contexts = [variant for row in layout_doc["contexts"].values() for variant in row.values()]
        variants = [variant for row in layout_doc["extendedStages"].values() for variant in row["views"].values()]
        assert len(layout_doc["screens"])==60 and len(inline)==223
        packaged_cmap = {}
        for role,font in fonts.items():
            data = archive.read(font["file"])
            assert font["sha256"]==hash_bytes(data)
            assert font["licenseSha256"]==hash_bytes(archive.read(font["licenseFile"]))
            packaged_cmap[role]=set(TTFont(BytesIO(data)).getBestCmap())
        total = 0
        for layout in screens+contexts+variants+inline:
            if layout.get("context"):
                assert layout["context"] in layout_doc["contexts"],layout
            used = set()
            for layer in layout.get("layers",()):
                if layer["type"]=="image":
                    used.add(sprites[layer["asset"]]["texture"])
                elif layer["type"]=="text":
                    assert all(ord(ch) in packaged_cmap[layer["fontRole"]] for ch in layer["value"] if ch not in "\n\r\t")
                    total += 1
            assert used==set(layout.get("textureFiles",())),layout
        assert total==manifest["textRunsFitted"]
        assert len(motion_doc["actors"])==15 and len(motion_doc["effects"])==12
        assert len(motion_doc["table"])==manifest["coverage"]["tableClips"]
        assert all(m["sourceAsset"] in sprites for section in ("effects","table") for m in motion_doc[section].values())
        assert all(m["impact"]["effectId"] in motion_doc["effects"] for m in motion_doc["table"].values() if "impact" in m)
        if "puzzleBoards" in manifest["coverage"]:
            tower = json.loads(archive.read("art/puzzle-tower.json"))
            puzzles = tower["puzzles"]
            assert [row["number"] for row in puzzles] == list(range(1, 21))
            assert len(puzzles) == manifest["coverage"]["puzzleBoards"]
            assert all(f"puzzle-tower-{row['number']:02}" in layout_doc["extendedStages"] for row in puzzles)
        return {"checkedArchiveEntries":verified,"packedImages":len(textures),"resolvedSprites":len(sprites),
                "bundledFonts":len(fonts),"textRunsWithPackagedGlyphs":total,"screenViews":len(screens),
                "stateContextViews":len(contexts),"extendedViews":len(variants),**manifest["coverage"]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--route",choices=("atlas","source"),default="atlas")
    parser.add_argument("--out",type=Path,default=DEFAULT_ZIP)
    parser.add_argument("--verify-only",action="store_true")
    args = parser.parse_args()
    output = (ROOT/args.out).resolve()
    if not output.is_relative_to(ROOT):
        raise ValueError("The archive must be written inside the art repository.")
    output.parent.mkdir(parents=True,exist_ok=True)
    if args.verify_only:
        result = verify_archive(output)
    else:
        files,info = files_to_archive(args.route)
        result = write_archive(output,files,info,args.route)
    with ZipFile(output) as archive:
        manifest = json.loads(archive.read("art/manifest.json"))
    report = {"schemaVersion":1,"status":"portable_art_package_verified_pending_user_art_review",
              "filename":output.name,"packageBytes":output.stat().st_size,
              "packageSha256":hash_bytes(output.read_bytes()),"loadingRoute":manifest["loadingRoute"],
              "textRunsFitted":manifest["textRunsFitted"],"titleFallbacksToBody":manifest["titleFallbacksToBody"],
              "validation":result,"userArtApproval":False,"targetEngineImported":False}
    if manifest["loadingRoute"]=="atlas":
        (ROOT / REPORT).write_bytes(json_bytes(report))
    print(json.dumps(report,ensure_ascii=False))


if __name__=="__main__":
    main()
