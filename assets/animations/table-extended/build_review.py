"""Render and independently verify transparent table-motion review clips."""

from hashlib import sha256
import json
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = (400, 225)
FRAME_MS = 40
FINAL_HOLD_MS = 160
ART_DIR = "assets/ui/runtime-kit/icons/"
STATUS = "candidate_pending_user_review"
FLIGHT_MS = 520
REFERENCE_TABLE_HEIGHT = 1080
EMOTES = (
    ("ingot", "飞行元宝表情", "icon-emote-ingot", f"{ART_DIR}icon-emote-ingot-v2.png", "reward-sparkle", "沿用招财元宝图标作为飞行主体。"),
    ("flower", "桃花点赞", "spring-petals", "assets/fx/spring-petals.png", "spring-petals", "沿用正式互动的轻盈桃花剪影作为飞行主体。"),
    ("gourd", "葫芦碰杯", "icon-emote-gourd", f"{ART_DIR}icon-emote-gourd-v1.png", "play-glow", "葫芦酒壶和碰杯图标作为独立飞行主体。"),
    ("thunder", "雷符助兴", "icon-emote-thunder", f"{ART_DIR}icon-emote-thunder-v1.png", "bomb-burst", "暖金雷纹符纸作为独立飞行主体。"),
)
VARIANTS = (
    {
        "id": "card-warning-bell",
        "label": "报单、报双警钟",
        "source": "icon-table-card-warning-bell-v1",
        "sourceId": "icon-table-card-warning-bell",
        "purpose": "已有警钟轻摆两次，适用于其余手牌为一或两张的降档提醒。",
        "durationMs": 640,
        "trigger": {"type": "remainingCardsChanged", "counts": [1, 2]},
        "anchors": {"seatWarning": [0.50, 0.49]},
        "basis": "fixed_point",
        "baseSizeViewportHeight": 0.36,
        "arcLiftViewportHeight": 0.0,
        "textSeparate": ["报单", "报双"],
        "keys": [
            (0, 0.0, 0.0, 0.87, 0),
            (80, 0.0, 1.0, 1.06, -11),
            (160, 0.0, 1.0, 1.03, 10),
            (240, 0.0, 1.0, 1.0, -6),
            (320, 0.0, 1.0, 1.0, 4),
            (400, 0.0, 1.0, 1.0, 0),
            (520, 0.0, 1.0, 1.0, 0),
            (640, 0.0, 0.0, 0.97, 0),
        ],
    },
)


def relative(asset):
    return asset.relative_to(ROOT).as_posix()


def digest(asset):
    return sha256(asset.read_bytes()).hexdigest()


def write(file, content):
    file.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def interpolate(keys, at, fields=("progress", "alpha", "scale", "rotationDeg")):
    for key, following in zip(keys, keys[1:]):
        if at <= following["atMs"]:
            mix = (at - key["atMs"]) / (following["atMs"] - key["atMs"])
            return {name: key[name] + (following[name] - key[name]) * mix for name in fields}
    raise ValueError(f"time outside clip: {at}")


def tone(alpha, opacity):
    return alpha.point([round(value * opacity) for value in range(256)])


def positioned_sprite(art, x, y, normalized_size, scale, alpha, rotation):
    w, h = SIZE
    draw_scale = h * normalized_size * scale / max(art.size)
    scaled = art.resize(tuple(max(1, round(length * draw_scale)) for length in art.size), Image.Resampling.LANCZOS)
    turned = scaled.rotate(-rotation, Image.Resampling.BICUBIC, expand=True)
    turned.putalpha(tone(turned.getchannel("A"), alpha))
    image = Image.new("RGBA", SIZE)
    image.alpha_composite(turned, (round(x * w - turned.width / 2), round(y * h - turned.height / 2)))
    return image


def frame(art, timeline, pose):
    anchors = timeline["anchors"]["previewDefaults"]
    if timeline["path"]["basis"] == "quadratic_arc":
        start, finish = anchors["fromSeat"], anchors["toSeat"]
        t = pose["progress"]
        x = start[0] + (finish[0] - start[0]) * t
        y = start[1] + (finish[1] - start[1]) * t - 4 * timeline["path"]["arcLiftViewportHeight"] * t * (1 - t)
    else:
        if len(anchors) != 1:
            raise ValueError("A fixed effect needs exactly one preview anchor")
        (x, y), = anchors.values()
    return positioned_sprite(art, x, y, timeline["baseSizeViewportHeight"], pose["scale"], pose["alpha"], pose["rotationDeg"])


def inspect(output, frames, wanted_durations, timeline):
    w, h = SIZE
    buffer = []
    cursor = 0
    with Image.open(output) as actual:
        assert actual.format == "WEBP" and actual.size == SIZE and actual.n_frames == len(frames)
        assert actual.info["loop"] == 1
        for i, expected in enumerate(frames):
            actual.seek(i)
            recorded = actual.convert("RGBA")
            duration = actual.info["duration"]
            assert duration == wanted_durations[i]
            alpha = recorded.getchannel("A")
            assert alpha.tobytes() == expected.getchannel("A").tobytes()
            difference = ImageChops.difference(recorded.convert("RGB"), expected.convert("RGB"))
            visible = alpha.point([0] + [255] * 255)
            assert Image.composite(difference, Image.new("RGB", SIZE), visible).getbbox() is None
            bounds = alpha.getbbox()
            if bounds:
                xmin, ymin, xmax, ymax = bounds
                assert min(xmin, ymin, w - xmax, h - ymax) >= 4
            buffer.append({"atMs": cursor, "durationMs": duration,
                           "alphaBounds": list(bounds) if bounds else None})
            cursor += duration
    assert buffer[-1]["alphaBounds"] is None
    if impact := timeline.get("impact"):
        flight = [sample for sample in buffer if sample["atMs"] < impact["atMs"]]
        assert all(sample["alphaBounds"] for sample in flight)
        centers = [(sample["alphaBounds"][0] + sample["alphaBounds"][2]) / 2 for sample in flight]
        assert centers[-1] - centers[0] > 200
        assert all(b >= a - 2 for a,b in zip(centers, centers[1:]))
        landing = [sample for sample in buffer if impact["atMs"] < sample["atMs"] < timeline["durationMs"]]
        end_x = w * timeline["anchors"]["previewDefaults"][impact["anchor"]][0]
        assert landing and all(sample["alphaBounds"] for sample in landing)
        assert all(sample["alphaBounds"][0] - 3 <= end_x <= sample["alphaBounds"][2] + 3 for sample in landing)
    else:
        assert buffer[0]["alphaBounds"] is None
        assert all(f["alphaBounds"] for f in buffer[1:-1])
        centers = [(f["alphaBounds"][0] + f["alphaBounds"][2]) / 2 for f in buffer[1:-1]]
        assert max(centers) - min(centers) < 14
    return buffer


def build(spec):
    name = spec["id"]
    asset = ROOT / spec.get("sourceFile", f"{ART_DIR}{spec.get('source')}.png")
    source_record = asset.with_suffix(".derivation.json")
    origin = json.loads(source_record.read_bytes())
    assert origin["sha256"] == digest(asset)
    assert origin["file"] == relative(asset)
    with Image.open(asset) as source:
        assert source.format == "PNG" and source.mode == "RGBA"
        art = source.copy()
    verify_id = relative(asset)
    timeline_file = HERE / f"{name}.timeline.json"
    timeline = {
        "schemaVersion": 1,
        "id": name,
        "status": STATUS,
        "durationMs": spec["durationMs"],
        "loop": False,
        "timeUnit": "ms",
        "interpolation": "piecewise_linear",
        "blend": "normal",
        "spritePivotNormalized": [0.5, 0.5],
        "source": verify_id,
        "sourceId": spec["sourceId"],
        "sourceSha256": digest(asset),
        "triggers": spec["trigger"],
        "textSeparate": spec["textSeparate"],
        "anchors": {
            "coordinates": "normalized to the usable table rectangle; x right, y down",
            "keys": list(spec["anchors"]),
            "previewDefaults": spec["anchors"],
            "safeInset": (
                "Keep interpolated sprite bounds inside the usable table rectangle. "
                "Use a lower base size for closer-to-edge seats if necessary."
            ),
        },
        "baseSizeViewportHeight": spec["baseSizeViewportHeight"],
        "path": {
            "basis": spec["basis"],
            "arcLiftViewportHeight": spec["arcLiftViewportHeight"],
            "quadraticArc": "P = (1-progress)*fromSeat + progress*toSeat, subtract 4*arcLiftViewportHeight*progress*(1-progress) from y"
            if spec["basis"] == "quadratic_arc" else None,
        },
        "keyframes": [dict(zip(("atMs", "progress", "alpha", "scale", "rotationDeg"), key)) for key in spec["keys"]],
    }
    assert timeline["keyframes"][-1]["atMs"] == timeline["durationMs"]
    assert [k["atMs"] for k in timeline["keyframes"]] == sorted({k["atMs"] for k in timeline["keyframes"]})
    write(timeline_file, timeline)

    preview = HERE / f"{name}.webp"
    record = HERE / f"{name}.webp.derivation.json"
    ticks = list(range(0, timeline["durationMs"] + 1, FRAME_MS))
    assert len(ticks) > 1 and ticks[-1] == timeline["durationMs"]
    samples = []
    durations = []
    for tick in ticks:
        sample = frame(art, timeline, interpolate(timeline["keyframes"], tick))
        duration = FINAL_HOLD_MS if tick == timeline["durationMs"] else FRAME_MS
        if samples and samples[-1].tobytes() == sample.tobytes():
            durations[-1] += duration
        else:
            samples.append(sample)
            durations.append(duration)
    samples[0].save(preview, save_all=True, append_images=samples[1:], duration=durations,
                    loop=1, background=(0, 0, 0, 0), lossless=True, method=6)
    checked_frames = inspect(preview, samples, durations, timeline)
    write(record, {
        "schemaVersion": 1,
        "status": STATUS,
        "userArtApproval": False,
        "file": relative(preview),
        "format": "WebP animation",
        "width": SIZE[0],
        "height": SIZE[1],
        "sha256": digest(preview),
        "derivedFrom": [{
            "file": relative(asset), "absolutePath": asset.resolve().as_posix(),
            "record": relative(source_record), "recordSha256": digest(source_record),
            "sha256": digest(asset),
            "purpose": spec["purpose"],
        }],
        "operations": [
            "Piecewise linear time interpolation of motion/scale/alpha/rotation, and geometric quadratic arc where specified.",
            "Lanczos scale; bicubic rotate; alpha composite over transparent still frames and lossless WebP encode.",
        ],
        "tool": relative(Path(__file__).resolve()),
        "timeline": relative(timeline_file),
        "timelineSha256": digest(timeline_file),
        "nativeDurationMs": spec["durationMs"],
        "reviewDurationMs": sum(durations),
        "loopCount": 1,
        "visualChecks": {
            "visibleRGBAndFullAlphaEqualToRenderedSamples": True,
            "rgbUnderZeroAlphaMayDifferByWebPDecoder": True,
            "minimumAlphaSafePerimeterPx": 4,
            "startAndEndTransparent": True,
            "interiorSamplesVisible": len(checked_frames) - 2,
            "motionDirectionOrPivotVerified": True,
            "frameCount": len(checked_frames),
            "frames": checked_frames,
        },
    })
    return {
        "id": name, "label": spec["label"], "source": relative(asset), "sourceId": spec["sourceId"],
        "sourceRecord": relative(source_record), "sourceSha256": digest(asset),
        "timeline": relative(timeline_file), "timelineSha256": digest(timeline_file),
        "durationMs": spec["durationMs"], "loop": False,
        "playback": {
            "anchors": timeline["anchors"]["keys"], "anchorsCoordinateSystem": timeline["anchors"]["coordinates"],
            "textSeparate": timeline["textSeparate"],
        },
        "review": {
            "image": relative(preview), "sha256": digest(preview), "record": relative(record),
            "durationMs": sum(durations), "loopCount": 1, "frameCount": len(checked_frames),
        },
    }


def retained_sprite(file, purpose):
    asset = ROOT / file
    record = asset.with_suffix(".derivation.json")
    if not record.is_file():
        record = asset.with_suffix(".png.generation.json")
    provenance = json.loads(record.read_bytes())
    assert provenance["file"] == file and provenance["sha256"] == digest(asset)
    with Image.open(asset) as source:
        assert source.format == "PNG" and source.mode == "RGBA" and source.getchannel("A").getextrema()[0] == 0
        sprite = source.copy()
    return sprite, {
        "file": file, "absolutePath": asset.resolve().as_posix(), "record": relative(record),
        "recordSha256": digest(record), "sha256": provenance["sha256"], "purpose": purpose,
    }


def emote_frame(sprite, effect, timeline, fx, at):
    anchors = timeline["anchors"]["previewDefaults"]
    impact = timeline["impact"]
    if at < impact["atMs"]:
        path = timeline["path"]
        u = at / path["durationMs"]
        progress = 1 - (1 - u) ** 3
        arc = sin(pi * u)
        sx, sy = anchors["fromSeat"]
        ex, ey = anchors["toSeat"]
        x = sx + (ex - sx) * progress
        y = sy + (ey - sy) * progress - arc * path["liftViewportHeight"]
        return positioned_sprite(sprite, x, y, timeline["baseSizeViewportHeight"],
                                 path["baseScale"] + path["scalePulse"] * arc, 1, 0)
    sample = interpolate(fx["keyframes"], at - impact["atMs"], ("alpha", "scale", "x", "y", "rotation"))
    x, y = anchors[impact["anchor"]]
    size = impact["baseSizeViewportHeight"]
    x += sample["x"] * size * SIZE[1] / SIZE[0]
    y += sample["y"] * size
    return positioned_sprite(effect, x, y, size, sample["scale"], sample["alpha"], sample["rotation"])


def build_emote(spec):
    event_id, label, source_id, source, effect_id, purpose = spec
    name = f"flying-{event_id}"
    sprite, evidence = retained_sprite(source, purpose)
    effect, fx_evidence = retained_sprite(f"assets/fx/{effect_id}.png", f"到达目标座位后播放{label}对应反馈。")
    fx_path = ROOT / f"assets/fx/{effect_id}.timeline.json"
    fx = json.loads(fx_path.read_bytes())
    assert not fx["loop"] and fx["id"] == effect_id and fx["file"] == fx_evidence["file"]
    duration = FLIGHT_MS + fx["durationMs"]
    # Classic self and right seat, converted from the formal bottom-origin positions.
    anchors = {"fromSeat": [0.11, 0.70], "toSeat": [0.89, 0.36]}
    timeline_file = HERE / f"{name}.timeline.json"
    timeline = {
        "schemaVersion": 1, "id": name, "status": STATUS, "durationMs": duration,
        "loop": False, "timeUnit": "ms", "interpolation": "analytic_flight_then_effect",
        "blend": "normal", "spritePivotNormalized": [0.5, 0.5],
        "source": source, "sourceId": source_id, "sourceSha256": evidence["sha256"],
        "triggers": {"type": "emote", "id": event_id, "changesGameValues": False}, "textSeparate": [],
        "anchors": {"coordinates": "normalized to the usable table rectangle; x right, y down",
                    "keys": list(anchors), "previewDefaults": anchors,
                    "safeInset": "Reduce sprite size to keep both anchors and the upper flight arc clear of surrounding overlays."},
        "baseSizeViewportHeight": 96 / REFERENCE_TABLE_HEIGHT,
        "path": {"basis": "cubic_ease_out_sine_lift", "durationMs": FLIGHT_MS, "liftViewportHeight": 0.10,
                 "baseScale": 0.85, "scalePulse": 0.35,
                 "formula": "u = elapsed / durationMs; p = 1-(1-u)^3; center = lerp(fromSeat,toSeat,p); center.y -= liftViewportHeight*sin(pi*u); scale = baseScale+scalePulse*sin(pi*u)"},
        "impact": {"effectId": effect_id, "anchor": "toSeat", "atMs": FLIGHT_MS,
                   "baseSizeViewportHeight": 240 / REFERENCE_TABLE_HEIGHT},
    }
    write(timeline_file, timeline)

    preview = HERE / f"{name}.webp"
    record = HERE / f"{name}.webp.derivation.json"
    ticks = sorted({*range(0, duration, FRAME_MS), FLIGHT_MS, duration})
    durations = [end - start for start, end in zip(ticks, ticks[1:])] + [FINAL_HOLD_MS]
    frames = [emote_frame(sprite, effect, timeline, fx, tick) for tick in ticks]
    for first, second in zip(frames, frames[1:]):
        assert first.tobytes() != second.tobytes(), name
    frames[0].save(preview, save_all=True, append_images=frames[1:], duration=durations,
                   loop=1, background=(0, 0, 0, 0), lossless=True, method=6)
    checked = inspect(preview, frames, durations, timeline)
    assert checked[ticks.index(FLIGHT_MS)]["alphaBounds"] is None
    write(record, {
        "schemaVersion": 1, "status": STATUS, "userArtApproval": False,
        "file": relative(preview), "format": "WebP animation", "width": SIZE[0], "height": SIZE[1],
        "sha256": digest(preview), "derivedFrom": [evidence, fx_evidence],
        "impactTimeline": {"file": relative(fx_path), "sha256": digest(fx_path)},
        "operations": ["Cubic-eased seat position, sinusoidal lift and scale over the authoritative 520 ms flight.",
                       "At 520 ms start the existing effect timeline from the receiving seat. Render RGBA with Lanczos scale, bicubic rotation and lossless WebP encoding."],
        "tool": relative(Path(__file__).resolve()), "timeline": relative(timeline_file),
        "timelineSha256": digest(timeline_file), "nativeDurationMs": duration,
        "reviewDurationMs": sum(durations), "loopCount": 1,
        "visualChecks": {"visibleRGBAndFullAlphaEqualToRenderedSamples": True,
                         "minimumAlphaSafePerimeterPx": 4, "transparentHandoffAndEnd": True,
                         "motionDirectionAndLandingAnchorVerified": True, "frameCount": len(checked), "frames": checked},
    })
    return {
        "id": name, "label": label, "source": source, "sourceId": source_id, "sourceRecord": evidence["record"],
        "sourceSha256": evidence["sha256"], "timeline": relative(timeline_file), "timelineSha256": digest(timeline_file),
        "durationMs": duration, "loop": False,
        "playback": {"anchors": list(anchors), "anchorsCoordinateSystem": timeline["anchors"]["coordinates"],
                     "textSeparate": [], "flightDurationMs": FLIGHT_MS, "impactEffectId": effect_id},
        "review": {"image": relative(preview), "sha256": digest(preview), "record": relative(record),
                   "durationMs": sum(durations), "loopCount": 1, "frameCount": len(checked)},
    }


def main():
    clips = [build_emote(spec) for spec in EMOTES] + [build(spec) for spec in VARIANTS]
    target = HERE / "manifest.json"
    current = {}
    if target.is_file():
        current = json.loads(target.read_bytes())
        base_ids = {clip["id"] for clip in clips}
        clips.extend(clip for clip in current["clips"] if clip["id"] not in base_ids)
    write(target, {
        **current,
        "schemaVersion": 1, "status": STATUS, "userArtApproval": False,
        "deliveryMode": "source_png_and_adapter_free_timeline",
        "review": "preview/release-extended-motion-20261206/index.html",
        "reviewRasters": "lossless animated WebP, for the offline approval preview",
        "clips": clips,
    })
    print(json.dumps({clip["id"]: clip["review"] for clip in clips}, ensure_ascii=False))


if __name__ == "__main__":
    main()
