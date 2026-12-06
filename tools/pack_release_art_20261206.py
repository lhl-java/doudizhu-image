from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
import json

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GAME = "assets/game"
RELEASE = "assets/ui/runtime-kit/release-art-assets-20261206.json"
MOTION = "assets/animations/table-extended/manifest.json"
MODE_BINDINGS = "assets/ui/runtime-kit/extended-mode-bindings.json"
METRICS = "assets/ui/runtime-kit/control-metrics.json"
GUTTER = 4


def local(path):
    resolved = (ROOT / path).resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError(f"Art path must stay within the repository: {path}")
    return resolved


def read(path):
    return json.loads(local(path).read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def json_bytes(path, obj):
    eol = "\r\n" if local(path).is_file() and b"\r\n" in local(path).read_bytes() else "\n"
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").replace("\n", eol).encode()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def create_page(spec, sources, texture_index):
    width, height = spec["size"]
    image = Image.new("RGBA", (width, height))
    frames = []
    for item in spec["placements"]:
        art = sources[item["id"]]
        x, y = item["origin"]
        w, h = art["width"], art["height"]
        check(x >= GUTTER and y >= GUTTER and x + w + GUTTER <= width and y + h + GUTTER <= height,
              f"Atlas rect or gutter out of bounds: {art['id']}")
        with Image.open(local(art["file"])) as sprite:
            image.paste(sprite, (x, y))
        frames.append(dict(id=art["id"], source=art["file"], sourceSha256=art["sha256"],
                           texture=texture_index, rect=[x, y, w, h], rotated=False, trimmed=False,
                           sourceSize=[w, h], pivot=[0.5, 0.5]))
    payload = BytesIO()
    image.save(payload, format="PNG", optimize=True)
    data = payload.getvalue()
    with Image.open(BytesIO(data)) as packed:
        for frame in frames:
            x, y, w, h = frame["rect"]
            with Image.open(local(frame["source"])) as source:
                check(packed.crop((x, y, x + w, y + h)).tobytes() == source.tobytes(),
                      f"Packed straight RGBA changed: {frame['source']}")
            strips = (
                (x - GUTTER, y - GUTTER, x + w + GUTTER, y),
                (x - GUTTER, y + h, x + w + GUTTER, y + h + GUTTER),
                (x - GUTTER, y, x, y + h),
                (x + w, y, x + w + GUTTER, y + h),
            )
            check(not any(any(packed.crop(strip).tobytes()) for strip in strips),
                  f"Nontransparent gutter: {frame['source']}")
    texture = dict(file=spec["file"], width=width, height=height, sha256=digest(data))
    evidence = [
        dict(file=f["source"], absolutePath=local(f["source"]).as_posix(),
             sha256=f["sourceSha256"], record=sources[f["id"]]["record"],
             purpose=sources[f["id"]]["usage"], rect=f["rect"]) for f in frames
    ]
    sidecar = texture | {
        "operation": "Source-sized straight RGBA at 1:1 with four fully transparent pixels between rects",
        "derivedFrom": evidence, "status": "candidate_pending_user_review", "userArtApproval": False,
    }
    return texture, frames, sidecar, data


def pack():
    release = read(RELEASE)
    manifest_file, index_file, atlas_file = (f"{GAME}/{name}.json" for name in ("manifest", "runtime-index", "atlas"))
    manifest, index, atlas = (read(path) for path in (manifest_file, index_file, atlas_file))
    assets = release["assets"]
    sources = {a["id"]: a for a in assets}
    ids = set(sources)
    check(len(ids) == len(assets) and len({a["file"] for a in assets}) == len(assets),
          "Release has duplicate asset IDs or files")
    pages = release["atlasPages"]
    page_paths = {p["file"] for p in pages}
    check(Counter(item["id"] for p in pages for item in p["placements"]) == Counter(ids),
          "Atlas placements must cover each selected release asset exactly once")
    for art in assets:
        data = local(art["file"]).read_bytes()
        check(digest(data) == art["sha256"] and digest(local(art["record"]).read_bytes()) == art["recordSha256"],
              f"Asset or evidence hash differs: {art['id']}")
        with Image.open(BytesIO(data)) as source:
            check(source.format == "PNG" and source.mode == "RGBA" and source.size == (art["width"], art["height"]),
                  f"Invalid runtime icon encoding: {art['id']}")
            alpha = source.getchannel("A")
            a, b, c, d = alpha.getbbox()
            border = min(a, b, source.width - c, source.height - d)
            check(border > 0 and border == art["transparentPerimeterPx"] and list(alpha.getextrema()) == art["alphaExtrema"],
                  f"Transparent edge differs: {art['id']}")
    check(atlas["gutter"] == GUTTER and atlas["scale"] == 1, "Existing atlas uses a different texture policy")
    for entries, key, expected in (
        (manifest["assets"], "id", ids),
        (index["previewAssets"], "id", ids),
        (atlas["frames"], "id", ids),
        (atlas["textures"], "file", page_paths),
    ):
        matches = [i for i, item in enumerate(entries) if item[key] in expected]
        check(not matches or (matches == list(range(len(entries) - len(expected), len(entries))) and
                               {entries[i][key] for i in matches} == expected),
              f"Existing supplemental entries must be an intact final block: {key}")
        if matches:
            del entries[matches[0]:]
    base_files = {a["file"] for a in manifest["assets"]}
    check(not base_files.intersection(a["file"] for a in assets), "New release icon file already indexed")
    check(all(id not in index["icons"] or index["icons"][id] == art["file"] for id, art in sources.items()),
          "New release icon ID would displace a different export")
    outputs = {}
    added_frames = []
    for spec in pages:
        texture, frames, sidecar, data = create_page(spec, sources, len(atlas["textures"]))
        atlas["textures"].append(texture)
        path = texture["file"]
        outputs[path] = data
        outputs[str(Path(path).with_suffix(".derivation.json").as_posix())] = json_bytes(
            str(Path(path).with_suffix(".derivation.json").as_posix()), sidecar)
        added_frames.extend(frames)

    for i, frame in enumerate(added_frames, start=len(atlas["frames"])):
        texture = atlas["textures"][frame["texture"]]["file"]
        region = ", ".join(map(str, frame["rect"]))
        tres = f"""[gd_resource type="AtlasTexture" load_steps=2 format=3]

[ext_resource type="Texture2D" path="res://{texture}" id="1"]

[resource]
atlas = ExtResource("1")
region = Rect2({region})
filter_clip = true
"""
        outputs[f"{GAME}/godot/sprite-{i:03}.tres"] = tres.encode()
    atlas["frames"].extend(added_frames)
    manifest["assets"].extend(assets)
    existing = read(manifest_file)
    if existing["assets"] != manifest["assets"]:
        manifest["updatedAt"] = datetime.now(timezone.utc).isoformat()
    manifest["counts"] = dict(Counter(row["kind"] for row in manifest["assets"]))
    manifest["total"] = len(manifest["assets"])
    manifest["scope"] = "Three-character 2D Doudizhu art and extended mode sprites, table overlays, and stage placement"
    index["previewAssets"].extend(assets)
    index["assetCount"] = len(index["previewAssets"])
    index["icons"].update((art["id"], art["file"]) for art in assets)
    index["metrics"] = read(METRICS)["assets"]
    metric_files = {row["id"]: row["file"] for row in index["metrics"]}
    check(all(metric_files.get(art["id"]) == art["file"] for art in assets), "Release icon metrics are incomplete")
    for contract in (manifest, index):
        supplemental = contract["supplementalUiArtManifests"]
        if RELEASE not in supplemental:
            supplemental.append(RELEASE)
        contract["extendedTableMotion"] = MOTION
        contract["modeArtBindings"] = MODE_BINDINGS
    for path, obj in ((manifest_file, manifest), (index_file, index), (atlas_file, atlas)):
        outputs[path] = json_bytes(path, obj)
    # Prepare every byte before replacing the individual production artifacts.
    work = local(".work")
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="release-art-", dir=work) as tempdir:
        temporary = Path(tempdir)
        for ordinal, (path, data) in enumerate(outputs.items()):
            staged = temporary / str(ordinal)
            staged.write_bytes(data)
            staged.replace(local(path))
    print(json.dumps(dict(sourcePngs=manifest["total"], atlasFrames=len(atlas["frames"]),
                          atlasTextures=len(atlas["textures"]), newSprites=len(added_frames),
                          placementMetrics=len(index["metrics"])), ensure_ascii=False))


if __name__ == "__main__":
    pack()
