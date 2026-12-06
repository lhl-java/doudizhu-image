"""Export launcher icon artwork from the retained DaoYou brand master."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
from xml.etree import ElementTree

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = Path("assets/brand/exports/platform")
SOURCE = Path("assets/brand/app-icon.png")
SOURCE_RECORD = Path("assets/brand/app-icon.generation.json")
MANIFEST = DIRECTORY / "manifest.json"
REVIEW = DIRECTORY / "review.png"
LANCZOS = Image.Resampling.LANCZOS
JADE = "#215847"

WINDOWS_SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)
WEB_SIZES = (16, 32, 48)
MAC_ELEMENTS = (
    ("icp4", 16), ("icp5", 32), ("ic11", 32), ("ic12", 64),
    ("ic07", 128), ("ic08", 256), ("ic13", 256),
    ("ic09", 512), ("ic14", 512), ("ic10", 1024),
)
ANDROID_DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def image_bytes(image, fmt="PNG", **options):
    stream = BytesIO()
    image.save(stream, fmt, **options)
    return stream.getvalue()


def resize(image, size):
    return image.resize((size, size), LANCZOS)


def masked_tile(source, output_size, tile_size, radius, soften=0):
    artwork = resize(source, tile_size).convert("RGBA")
    offset = (output_size - tile_size) // 2
    mask = Image.new("L", (output_size, output_size))
    bounds = (offset + soften, offset + soften, output_size - offset - soften - 1,
              output_size - offset - soften - 1)
    ImageDraw.Draw(mask).rounded_rectangle(bounds, radius=radius, fill=255)
    if soften:
        mask = mask.filter(ImageFilter.GaussianBlur(soften / 3))
        mask.paste(0, (0, 0, output_size, offset))
        mask.paste(0, (0, output_size - offset, output_size, output_size))
        mask.paste(0, (0, 0, offset, output_size))
        mask.paste(0, (output_size - offset, 0, output_size, output_size))
    result = Image.new("RGBA", (output_size, output_size))
    result.paste(artwork, (offset, offset))
    result.putalpha(mask)
    return result


def ico(source, sizes):
    image = resize(source, max(sizes)).convert("RGBA")
    # Keep the face and fan of cards readable at taskbar and browser-tab sizes.
    edge = source.width
    compact = source.crop((edge * 5 // 100, edge * 7 // 100, edge * 85 // 100, edge * 87 // 100))
    exact_frames = [resize(compact if size <= 32 else source, size).convert("RGBA")
                    for size in sizes]
    return image_bytes(image, "ICO", sizes=[(size, size) for size in sizes],
                       append_images=exact_frames)


def icns(source):
    entries = [
        (kind.encode("ascii"), image_bytes(resize(source, size)))
        for kind, size in MAC_ELEMENTS
    ]
    toc = b"".join(struct.pack(">4sI", kind, len(png) + 8) for kind, png in entries)
    contents = struct.pack(">4sI", b"TOC ", len(toc) + 8) + toc
    contents += b"".join(struct.pack(">4sI", kind, len(png) + 8) + png
                         for kind, png in entries)
    return struct.pack(">4sI", b"icns", len(contents) + 8) + contents


def validate_raster(payload, fmt, size, sizes):
    with Image.open(BytesIO(payload)) as image:
        if image.format != fmt or image.size != (size, size):
            raise ValueError(f"Invalid {fmt} geometry: {image.format} {image.size}")
        if fmt == "ICO":
            expected = {(edge, edge) for edge in sizes}
            if image.ico.sizes() != expected:
                raise ValueError(f"Invalid ICO frames: {image.ico.sizes()}")
            for dimensions in expected:
                image.ico.getimage(dimensions).load()
        elif fmt == "ICNS":
            index = 8
            header = struct.unpack_from(">4sI", payload)
            if header != (b"icns", len(payload)):
                raise ValueError(f"Invalid ICNS header: {header}")
            toc_tag, toc_length = struct.unpack_from(">4sI", payload, index)
            if toc_tag != b"TOC " or toc_length != 8 + 8 * len(MAC_ELEMENTS):
                raise ValueError("Invalid ICNS table of contents")
            index += toc_length
            for entry, (expected_kind, edge) in enumerate(MAC_ELEMENTS):
                kind, length = struct.unpack_from(">4sI", payload, index)
                if (kind != expected_kind.encode("ascii")
                        or (kind, length) != struct.unpack_from(">4sI", payload, 16 + 8 * entry)):
                    raise ValueError(f"Unexpected ICNS element {kind!r}")
                with Image.open(BytesIO(payload[index + 8:index + length])) as frame:
                    if frame.format != "PNG" or frame.size != (edge, edge):
                        raise ValueError(f"Invalid ICNS frame: {kind!r} {frame.size}")
                    frame.load()
                index += length
            if index != len(payload):
                raise ValueError("ICNS has unaccounted bytes")
        else:
            image.load()


def preview_mask(image, shape):
    size = image.width
    mask = Image.new("L", image.size)
    radius = size // 2 if shape == "circle" else size // 4
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius, fill=255)
    result = image.copy().convert("RGBA")
    result.putalpha(mask)
    return result


def make_review(source, windows_data, web_data, mac_tile, android_layer,
                harmony_combined, harmony_start):
    canvas = Image.new("RGB", (1120, 505), "#f9f2e5")
    draw = ImageDraw.Draw(canvas)
    headline = ImageFont.load_default(size=28)
    title = ImageFont.load_default(size=19)
    body = ImageFont.load_default(size=15)
    draw.text((28, 22), "DaoYou  /  Launcher artwork", font=headline, fill="#192c2b")
    draw.text((28, 60), "Reference masks and native pixel sizes", font=body, fill="#465754")
    adaptive = Image.new("RGBA", android_layer.size, JADE)
    adaptive.alpha_composite(android_layer)
    inset = adaptive.width // 6
    adaptive_window = adaptive.crop((inset, inset, adaptive.width - inset, adaptive.width - inset))
    with Image.open(BytesIO(windows_data)) as windows, Image.open(BytesIO(web_data)) as web:
        windows_samples = tuple((windows.ico.getimage((edge, edge)), edge) for edge in (96, 32, 16))
        web_samples = tuple((web.ico.getimage((edge, edge)), edge) for edge in (48, 32, 16))
    panels = (
        ("Windows", windows_samples, "96 px / 32 px / 16 px"),
        ("macOS", ((mac_tile, 126),), "Dock icon with transparent edge"),
        ("iOS", ((preview_mask(source, "rounded"), 126),), "System mask preview"),
        ("Android", ((preview_mask(adaptive_window, "circle"), 85),
                     (preview_mask(adaptive_window, "rounded"), 85)), "Adaptive circular and rounded masks"),
        ("HarmonyOS NEXT", ((preview_mask(harmony_combined, "rounded"), 85),
                            (harmony_start, 73)), "Launcher and start window emblem"),
        ("Web", ((source, 96), *web_samples), "Mobile bookmark and favicon frames"),
    )
    for index, (name, symbols, caption) in enumerate(panels):
        x = 28 + (index % 3) * 359
        y = 94 + (index // 3) * 194
        draw.rounded_rectangle((x, y, x + 344, y + 180), 12, fill="#e9e1d2")
        draw.text((x + 15, y + 11), name, font=title, fill="#192c2b")
        slot = x + 16
        for icon, size in symbols:
            sample = resize(icon, size).convert("RGBA")
            canvas.paste(sample, (slot, y + 90 - size // 2), sample)
            slot += size + 14
        draw.text((x + 15, y + 155), caption, font=body, fill="#465754")
    return image_bytes(canvas)


def build_exports(source_path_used):
    source_data = (ROOT / SOURCE).read_bytes()
    source_hash = sha256(source_data).hexdigest()
    generation = json.loads((ROOT / SOURCE_RECORD).read_text(encoding="utf-8"))
    if source_hash != generation["sha256"]:
        raise ValueError("Brand source does not match its generation record")
    with Image.open(BytesIO(source_data)) as original:
        source = original.convert("RGB")
    source_record = {
        "file": SOURCE.as_posix(), "pathUsed": source_path_used,
        "sha256": source_hash, "role": "existing launcher artwork",
        "record": SOURCE_RECORD.as_posix(),
    }

    outputs = {}
    records = []

    def add(path, platform, role, payload, size=None, sizes=None):
        destination = DIRECTORY / path
        fmt = destination.suffix[1:].upper()
        if size:
            validate_raster(payload, fmt, size, sizes)
        elif fmt == "XML":
            ElementTree.fromstring(payload)
        elif fmt == "JSON":
            json.loads(payload)
        outputs[destination] = payload
        entry = {
            "file": destination.as_posix(), "platform": platform, "role": role,
            "sha256": sha256(payload).hexdigest(), "bytes": len(payload), "format": fmt,
            "width": size, "height": size, "route": "derived",
            "derivedFrom": [source_record], "record": MANIFEST.as_posix(),
            "verification": {
                "technical": "passed",
                "userVisualReview": "pending",
            },
        }
        if sizes:
            entry["sizes"] = list(sizes)
        records.append(entry)

    windows_data = ico(source, WINDOWS_SIZES)
    add("windows/DaoYou.ico", "windows", "desktop launcher and executable icon",
        windows_data, max(WINDOWS_SIZES), WINDOWS_SIZES)
    mac_tile = masked_tile(source, 1024, 824, 184, soften=2)
    add("macos/DaoYou.icns", "macos", "desktop launcher and bundle Resources icon",
        icns(mac_tile), 1024, sorted({size for _, size in MAC_ELEMENTS}))

    ios_set = "ios/AppIcon.appiconset"
    ios_file = "AppIcon-1024.png"
    ios_image = resize(source, 1024)
    add(f"{ios_set}/{ios_file}", "ios", "opaque iOS and iPadOS universal icon",
        image_bytes(ios_image), 1024)
    ios_catalog = {"images": [{"filename": ios_file, "idiom": "universal", "platform": "ios",
                               "size": "1024x1024"}], "info": {"author": "xcode", "version": 1}}
    add(f"{ios_set}/Contents.json", "ios", "Xcode asset catalog entry", json_bytes(ios_catalog))

    android = "android/res"
    android_foreground = masked_tile(source, 432, 264, 132, soften=13)
    left, top, right, bottom = android_foreground.getbbox()
    if min(left, top) < 84 or max(right, bottom) > 348:
        raise ValueError("Android artwork extends outside the centered 66 dp field")
    add(f"{android}/drawable-xxxhdpi/ic_launcher_foreground.png", "android",
        "adaptive foreground, 108 dp canvas at 4x, 66 dp centered artwork",
        image_bytes(android_foreground), 432)
    android_background = Image.new("RGB", android_foreground.size, JADE)
    add(f"{android}/drawable-xxxhdpi/ic_launcher_background.png", "android",
        "opaque adaptive background, 108 dp canvas at 4x", image_bytes(android_background), 432)
    adaptive = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@drawable/ic_launcher_background" />\n'
        '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
        '</adaptive-icon>\n'
    )
    if {element.get(f"{ANDROID_NS}drawable") for element in ElementTree.fromstring(adaptive)} != {
        "@drawable/ic_launcher_background", "@drawable/ic_launcher_foreground",
    }:
        raise ValueError("Android adaptive icon points outside the package")
    add(f"{android}/mipmap-anydpi-v26/ic_launcher.xml", "android", "API 26+ adaptive launcher",
        adaptive.encode("utf-8"))
    for density, edge in ANDROID_DENSITIES.items():
        add(f"{android}/mipmap-{density}/ic_launcher.png", "android", f"{density} legacy icon",
            image_bytes(resize(source, edge)), edge)

    harmony_media = "harmonyos/AppScope/resources/base/media"
    harmony_foreground = masked_tile(source, 1024, 762, 381, soften=25)
    harmony_background = Image.new("RGB", harmony_foreground.size, JADE)
    harmony_combined = harmony_background.convert("RGBA")
    harmony_combined.alpha_composite(harmony_foreground)
    add(f"{harmony_media}/daoyou_foreground.png", "harmonyos", "transparent launcher layer",
        image_bytes(harmony_foreground), 1024)
    add(f"{harmony_media}/daoyou_background.png", "harmonyos", "opaque launcher layer",
        image_bytes(harmony_background), 1024)
    harmony_layers = {"layered-image": {"background": "$media:daoyou_background",
                                         "foreground": "$media:daoyou_foreground"}}
    add(f"{harmony_media}/daoyou_launcher.json", "harmonyos", "launcher layer resource",
        json_bytes(harmony_layers))

    harmony_window = "harmonyos/entry/src/main/resources/base"
    harmony_start = masked_tile(source, 216, 210, 105, soften=4)
    add(f"{harmony_window}/media/daoyou_start.png", "harmonyos", "centered start window emblem",
        image_bytes(harmony_start), 216)
    harmony_colors = {"color": [{"name": "daoyou_start_background", "value": JADE}]}
    add(f"{harmony_window}/element/color.json", "harmonyos", "opaque start window color",
        json_bytes(harmony_colors))

    web_data = ico(source, WEB_SIZES)
    add("web/favicon.ico", "web", "browser tab icon", web_data, max(WEB_SIZES), WEB_SIZES)
    add("web/apple-touch-icon.png", "web", "mobile bookmark icon",
        image_bytes(resize(source, 180)), 180)

    review_data = make_review(source, windows_data, web_data, mac_tile, android_foreground,
                              harmony_combined, harmony_start)
    outputs[REVIEW] = review_data
    outputs[MANIFEST] = json_bytes({
        "schemaVersion": 1, "source": source_record, "exports": records,
        "review": {
            "file": REVIEW.as_posix(), "width": 1120, "height": 505, "format": "PNG",
            "sha256": sha256(review_data).hexdigest(), "bytes": len(review_data),
            "route": "derived", "derivedFrom": [source_record], "record": MANIFEST.as_posix(),
            "verification": {"technical": "passed", "userVisualReview": "pending"},
        },
    })
    return outputs, len(records)


def export_generic():
    """Refresh the nine original size exports and their existing receipt format."""
    source = ROOT / SOURCE
    use = {"file": SOURCE.as_posix(), "sha256": sha256(source.read_bytes()).hexdigest(),
           "record": SOURCE_RECORD.as_posix()}
    directory = ROOT / DIRECTORY.parent
    directory.mkdir(parents=True, exist_ok=True)
    entries = []
    with Image.open(source) as opened:
        image = opened.convert("RGB")
    for size in (1024, 512, 192, 180, 128, 96, 64, 48, 32):
        if size > min(image.size):
            raise ValueError("No upscaling")
        target = directory / f"app-icon-{size}.png"
        resize(image, size).save(target, optimize=True)
        filename = target.relative_to(ROOT).as_posix()
        record = target.with_suffix(".derivation.json")
        entry = {
            "file": filename, "width": size, "height": size,
            "sha256": sha256(target.read_bytes()).hexdigest(), "route": "derived",
            "operation": "Uniform Lanczos downscale of final square icon; no repainting, no AI generation, no upscaling.",
            "derivedFrom": [use],
        }
        record.write_bytes(json_bytes(entry))
        entries.append({**entry, "record": record.relative_to(ROOT).as_posix()})
    manifest = {
        "schemaVersion": 1, "createdAt": datetime.now(timezone.utc).isoformat(),
        "source": SOURCE.as_posix(), "exports": entries,
        "note": "Generic square PNG exports. Platform-native handoff files are listed separately under platform/.",
    }
    (directory / "manifest.json").write_bytes(json_bytes(manifest))
    print("Exported 9 source-derived square app icons, 32–1024px.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--verify-only", action="store_true", help="check the retained native exports")
    operation.add_argument("--native", action="store_true", help="refresh only the platform-native files")
    args = parser.parse_args()
    if not args.native and not args.verify_only:
        export_generic()
        return
    source_path_used = (ROOT / SOURCE).as_posix()
    if args.verify_only and (ROOT / MANIFEST).is_file():
        saved = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
        source_path_used = saved["source"]["pathUsed"]
    outputs, count = build_exports(source_path_used)
    if args.verify_only:
        differences = [path.as_posix() for path, data in outputs.items()
                       if not (ROOT / path).is_file() or (ROOT / path).read_bytes() != data]
        if differences:
            parser.exit(1, "Missing or changed exports:\n" + "\n".join(differences) + "\n")
    else:
        for path, data in outputs.items():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    print(f"{'Verified' if args.verify_only else 'Exported'} {count} platform icon files and review")


if __name__ == "__main__":
    main()
