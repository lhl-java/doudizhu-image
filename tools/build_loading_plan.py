"""Derive texture loading costs from current local PNG bytes; no renderer is used."""
from __future__ import annotations

import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/game/loading-plan.json"
MIB = 1024 * 1024
inputs: dict[str, dict] = {}


def local(file: str) -> Path:
    candidate = (ROOT / file).resolve()
    if not candidate.is_relative_to(ROOT):
        raise ValueError("Path escapes this project: " + file)
    return candidate


def read(file: str) -> dict:
    data = local(file).read_bytes()
    inputs[file] = {
        "file": file,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    return json.loads(data.decode("utf-8-sig"))


def png(file: str) -> dict:
    data = local(file).read_bytes()
    if data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError("Not a PNG with a valid first IHDR: " + file)
    width, height, depth, color_type = struct.unpack(">IIBB", data[16:26])
    if not width or not height:
        raise ValueError("Invalid PNG dimensions: " + file)
    return {
        "file": file,
        "width": width,
        "height": height,
        "pngBitDepth": depth,
        "pngColorType": color_type,
        "diskBytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "rgba8Bytes": width * height * 4,
    }


def total(rows: list[dict]) -> dict:
    decoded = sum(row["rgba8Bytes"] for row in rows)
    return {
        "files": len(rows),
        "diskBytes": sum(row["diskBytes"] for row in rows),
        "rgba8Bytes": decoded,
        "rgba8MiB": round(decoded / MIB, 6),
    }


def runtime_contracts(manifest: dict) -> list[dict]:
    paths = []
    if bindings := manifest.get("modeArtBindings"):
        read(bindings)
        paths.append(bindings)
    if puzzle_tower := manifest.get("puzzleTower"):
        read(puzzle_tower)
        paths.append(puzzle_tower)
    if motion := manifest.get("extendedTableMotion"):
        paths.append(motion)
        for clip in read(motion)["clips"]:
            timeline = clip["timeline"]
            read(timeline)
            paths.append(timeline)
    return [inputs[path] for path in dict.fromkeys(paths)]


def main() -> None:
    manifest = read("assets/game/manifest.json")
    atlas = read("assets/game/atlas.json")
    fx_manifest = read("assets/fx/manifest.json")
    scenes = read("assets/scenes/scenes.json")
    screens = read("runtime/screens.json")["screens"]
    metrics = read("assets/ui/runtime-kit/control-metrics.json")
    font = read("assets/ui/runtime-kit/font-contract.json")
    contracts = runtime_contracts(manifest)
    atlas_sources = {row["source"]: (i, row) for i, row in enumerate(atlas["frames"])}
    if len(atlas_sources) != len(atlas["frames"]):
        raise ValueError("Duplicate atlas source files")

    source_files = []
    for entry in manifest["assets"]:
        actual = png(entry["file"])
        if [actual["width"], actual["height"]] != [entry["width"], entry["height"]]:
            raise ValueError("Manifest dimensions differ: " + entry["file"])
        if actual["sha256"] != entry["sha256"]:
            raise ValueError("Manifest source hash differs: " + entry["file"])
        packed = atlas_sources.get(entry["file"])
        preview = entry["kind"] == "actor-preview-sheet"
        actual.update({
            "id": entry["id"],
            "kind": entry["kind"],
            "usage": "review-only-preview-sheet" if preview else "production-art-source",
            "textureRoute": "atlas-or-source-exclusive" if packed else "standalone",
            "atlasSpriteIndex": packed[0] if packed else None,
        })
        if packed:
            index, frame = packed
            resource = f"assets/game/godot/sprite-{index:03}.tres"
            texture = atlas["textures"][frame["texture"]]["file"]
            tres = local(resource).read_text(encoding="utf-8")
            expected_region = "region = Rect2(" + ", ".join(map(str, frame["rect"])) + ")"
            if f'path="res://{texture}"' not in tres or expected_region not in tres:
                raise ValueError("Godot atlas resource differs: " + resource)
            if frame["sourceSha256"] != actual["sha256"]:
                raise ValueError("Atlas source hash differs: " + entry["file"])
            actual["atlasAlternative"] = {
                "texture": texture,
                "rect": frame["rect"],
                "godotAtlasTexture": resource,
                "requiresWholeTextureAllocation": True,
            }
        source_files.append(actual)
    if set(atlas_sources) - {row["file"] for row in source_files}:
        raise ValueError("Atlas contains a source missing from the game manifest")

    atlas_files = []
    for index, entry in enumerate(atlas["textures"]):
        actual = png(entry["file"])
        if [actual["width"], actual["height"]] != [entry["width"], entry["height"]] or actual["sha256"] != entry["sha256"]:
            raise ValueError("Atlas texture dimensions or hash differ: " + entry["file"])
        actual.update({"index": index, "spriteCount": sum(f["texture"] == index for f in atlas["frames"]), "allocation": "whole-texture"})
        atlas_files.append(actual)

    fx_rows = []
    for effect in fx_manifest["assets"]:
        sequence = read(effect["frames"])
        timeline = read(effect["timeline"])
        frames, cursor = [], 0
        for frame in sequence["frames"]:
            actual = png(frame["file"])
            if actual["sha256"] != frame["sha256"] or [actual["width"], actual["height"]] != [frame["width"], frame["height"]]:
                raise ValueError("FX frame dimensions or hash differ: " + frame["file"])
            if frame["atMs"] != cursor:
                raise ValueError("Noncontiguous FX sequence: " + effect["id"])
            actual.update({"atMs": frame["atMs"], "durationMs": frame["durationMs"]})
            frames.append(actual)
            cursor += frame["durationMs"]
        sentinel = 0 if effect["loop"] else 1
        if cursor != effect["durationMs"] + sentinel or timeline["durationMs"] != effect["durationMs"]:
            raise ValueError("FX duration/sentinel differs: " + effect["id"])
        fx_rows.append({
            "id": effect["id"], "sourceFile": effect["file"], "timeline": effect["timeline"],
            "sequence": effect["frames"], "durationMs": effect["durationMs"],
            "loop": effect["loop"], "transparentEndSentinelMs": sentinel,
            "sequenceDurationIncludingSentinelMs": cursor, "blend": effect["blend"],
            "anchorNormalized": sequence["anchor"], "total": total(frames), "frames": frames,
        })

    preview = [row for row in source_files if row["usage"] == "review-only-preview-sheet"]
    production = [row for row in source_files if row not in preview]
    packed = [row for row in production if row["atlasSpriteIndex"] is not None]
    standalone = [row for row in production if row["atlasSpriteIndex"] is None]
    fx_sources = [row for row in production if row["kind"] == "fx"]
    baked_frames = [frame for effect in fx_rows for frame in effect["frames"]]
    body_sources = [row for row in production if row["kind"] in {"actor", "costume", "costume-pose"}]
    all_rows = source_files + atlas_files + baked_frames
    if len({row["file"] for row in all_rows}) != len(all_rows):
        raise ValueError("Duplicate image files across loading routes")

    canvas = screens[0]["logicalCanvas"]
    reference = metrics["referenceCanvas"]
    if any(screen["logicalCanvas"] != canvas for screen in screens):
        raise ValueError("Mixed UI logical canvases need an explicit conversion")
    scale = reference[0] / canvas[0]
    if reference[1] / canvas[1] != scale:
        raise ValueError("Reference/UI canvases have different aspect ratios")

    doc = {
        "schemaVersion": 1, "generatedAt": datetime.now(timezone.utc).isoformat(),
        "generator": {"file": "tools/build_loading_plan.py", "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
        "status": "calculated_loading_plan_pending_target_client_measurement",
        "method": "Project-local JSON, PNG IHDR dimensions, disk bytes, SHA256, frame timing and Godot AtlasTexture path/region checks. No renderer, browser, GUI, image generation or client execution.",
        "userArtApproval": False, "targetClientVerified": False, "memoryBudgetPass": False,
        "measurementBoundary": {
            "rgba8BytesFormula": "width * height * 4 bytes per image, full-resolution RGBA8 base level",
            "notMeasured": ["Actual decoder residency/eviction", "GPU texture formats/compression", "GPU/CPU duplicate copies", "Mipmap allocation", "Row alignment/allocator overhead", "Canvas backing stores", "Render-target residency", "Device maximum texture size", "Peak frame rate or memory"],
            "diskVsDecoded": "PNG disk size is compressed transfer/storage size; rgba8Bytes is a mathematical base-level allocation model, not measured application RAM or VRAM.",
            "mipmapEstimate": "A complete 2D mip chain tends toward 4/3 of base-level texels; neither mipmaps nor their import settings are asserted here.",
        },
        "counts": {"sourcePngs": len(source_files), "productionSourcePngs": len(production), "reviewPreviewSheets": len(preview), "atlasCoveredSources": len(packed), "productionStandaloneSources": len(standalone), "atlasTextures": len(atlas_files), "bakedFxSequences": len(fx_rows), "bakedFxFrames": len(baked_frames)},
        "totals": {
            "allManifestSourcePngs": total(source_files), "productionSourcePngs": total(production),
            "reviewPreviewSheets": total(preview), "atlasCoveredSourcePngs": total(packed),
            "productionStandalonePngs": total(standalone), "atlasTextures": total(atlas_files),
            "staticFxSourcePngs": total(fx_sources), "bakedFxFrames": total(baked_frames),
            "allFullBodyPoseAndCostumeSources": total(body_sources),
        },
        "loadingRoutes": [
            {"id": "production-source-timelines", "files": [row["file"] for row in production], "total": total(production), "strategy": "Load standalone source PNGs needed by the active screen. Evaluate actor/FX timelines from those sources. Do not also load replacement atlas textures or FX baked frames for the same presentation."},
            {"id": "production-atlas-timelines", "files": [row["file"] for row in atlas_files + standalone], "total": total(atlas_files + standalone), "strategy": f"Use {len(atlas_files)} atlas textures for {len(packed)} sprites and standalone files for the other {len(standalone)} production assets. Each AtlasTexture region shares its parent texture."},
            {"id": "production-source-baked-fx", "files": [row["file"] for row in production if row["kind"] != "fx"] + [row["file"] for row in baked_frames], "total": total([row for row in production if row["kind"] != "fx"] + baked_frames), "strategy": "Alternative to source FX timelines: use baked 384x384 sequences and omit the 12 static FX source PNGs. Load only active effect sequences. One-shots contain a final transparent 1ms sentinel; loop sequences do not."},
        ],
        "routeComparison": {
            "atlasPaddingOverCoveredSourcesRGBA8Bytes": total(atlas_files)["rgba8Bytes"] - total(packed)["rgba8Bytes"],
            "bakedFxExtraVsStaticSourcesRGBA8Bytes": total(baked_frames)["rgba8Bytes"] - total(fx_sources)["rgba8Bytes"],
            "bakedFxAddedToAtlasRouteRGBA8Bytes": total(baked_frames)["rgba8Bytes"],
            "allSourceAtlasAndFxFramesAccidentallyResident": total(all_rows),
            "notes": ["These are all-files-resident comparison scenarios, not recommended simultaneous loading sets or device budgets.", "Packing reduces texture bindings; it does not guarantee smaller decoded memory. Transparent gaps/power-of-two padding remain part of the atlas allocation.", "When baked FX are combined with the shared atlas route, static FX regions still occupy the atlas: they cannot be unloaded independently from the parent texture.", "The 15 base-costume actor preview sheets are review assets; production HD actor playback reads full-size stills and JSON keyframes. Alternate costume sheets are not required by the current contract."],
        },
        "coordinateContract": {
            "uiLogicalCanvas": canvas, "controlAndFontReferenceCanvas": reference,
            "uiToReferenceScale": scale, "referenceToUiScale": 1 / scale,
            "conversion": "1920x810 and 2560x1080 share 64:27 aspect; multiply UI coordinates/sizes by 4/3 to use the 2560x1080 reference, and by 3/4 for the inverse. Apply viewport scale once after choosing one coordinate space.",
            "uiSafeRects": [{"screen": screen["id"], "rectXYWH": screen["safeRect"], "units": "1920x810 UI logical pixels"} for screen in screens],
            "uiSafeRectMeaning": "Design-time UI inset rectangle. It is not a phone notch/navigation-bar safe area and does not assert that the HTML preview enforces device safe insets.",
            "sceneProtectionAreas": [{"id": row["id"], "file": row["file"], "safeAreaNormalized": row["safeAreaNormalized"], "fit": row["fit"], "anchorNormalized": row["anchor"]} for row in scenes["assets"]],
            "sceneSafeAreaMeaning": "Source-art protection region for background cover crop or table placement. Do not reinterpret it as the screen UI safeRect or a device safe-area inset.",
            "supportedReviewAspects": ["64:27 wide", "16:9 standard"],
            "deviceSafeArea": "Obtain target OS safe insets at runtime and keep interactive UI within the resulting viewport. Actual device values and layout approval remain pending the target client.",
            "anchors": {"fullBodySourceCanvas": [1024, 1024], "fullBodyFootAnchorPx": [512, 920], "portraitSourceCanvas": [256, 256], "portraitBottomAnchorPx": [128, 244], "actorPreviewFrame": [160, 200], "actorPreviewPivotPx": [80, 180], "atlasPivot": "atlas.json pivot is normalized texture-region geometry; character/portrait source anchors remain defined by character manifests, not the generic atlas centre."},
        },
        "fontHandoff": {
            "contract": "assets/ui/runtime-kit/font-contract.json", "units": font["units"],
            "bundledFonts": font["bundledFonts"], "requestedStacks": font["stacks"],
            "targetOSAndFontResolutionVerified": False, "actualGlyphBoundsVerified": False,
            "requirements": font["validationRequired"],
            "boundary": "System font stacks are requested fallbacks, not font binaries or proof of glyph availability on Android/iOS. The runtime/target client must implement stack selection, a missing-font diagnostic and actual glyph/overflow measurement; these are not validated by this loading calculation.",
        },
        "sourceFiles": source_files, "atlasTextures": atlas_files, "bakedFx": fx_rows,
        "inputEvidence": list(inputs.values()),
        "checks": {"sourceDimensionsAndHashes": len(source_files), "atlasTextureDimensionsAndHashes": len(atlas_files), "godotResourceTextureAndRegionPaths": len(packed), "fxFrameDimensionsAndHashes": len(baked_frames), "fxContiguousTimingAndSentinels": len(fx_rows), "coordinateCanvasUniformity": len(screens), "errors": []},
    }
    for route in doc["loadingRoutes"]:
        route["textureTotal"] = route["total"].copy()
        route["contractFiles"] = [row["file"] for row in contracts]
        route["files"].extend(route["contractFiles"])
        route["total"]["files"] += len(contracts)
        route["total"]["diskBytes"] += sum(row["bytes"] for row in contracts)

    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"file": OUT.relative_to(ROOT).as_posix(), "counts": doc["counts"], "sourceRGBA8": doc["totals"]["productionSourcePngs"], "atlasRGBA8": doc["totals"]["atlasTextures"], "bakedFxRGBA8": doc["totals"]["bakedFxFrames"], "errors": doc["checks"]["errors"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
