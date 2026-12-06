"""Composite layered launch artwork directly from the game's shipped PNGs."""
from __future__ import annotations

from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
INDEX = json.loads((ROOT / "assets/game/runtime-index.json").read_bytes())
METRICS = {item["file"]: item for item in INDEX["metrics"]}
MANIFEST = json.loads((ROOT / "assets/game/manifest.json").read_bytes())
SOURCE_RECORDS = {item["file"]: item["record"] for item in MANIFEST["assets"]}
FONT_FILES = {
    "title": Path("C:/Windows/Fonts/simkai.ttf"),
    "body": Path("C:/Windows/Fonts/msyh.ttc"),
}
RESAMPLE = Image.Resampling.LANCZOS
VIEWS = {"wide": (1920, 810), "standard": (1440, 810), "desktop": (1296, 810)}


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=256)
def asset(file: str) -> tuple[Image.Image, str]:
    path = (ROOT / file).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Missing artwork: {file}")
    with Image.open(path) as opened:
        return opened.convert("RGBA"), digest(path)


@lru_cache(maxsize=128)
def text_font(role: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_FILES[role]), size)


def pixels(box) -> tuple[int, int, int, int]:
    return tuple(round(v) for v in box)


def edges(box) -> tuple[int, int, int, int]:
    x, y, w, h = pixels(box)
    return x, y, x + w, y + h


def intersects(first, second) -> bool:
    return (min(first[2], second[2]) - max(first[0], second[0]) > 2
            and min(first[3], second[3]) - max(first[1], second[1]) > 2)


class Artwork:
    """Paint placed source layers and retain their geometry for visual handoff."""

    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.index = INDEX
        self.image = Image.new("RGBA", (width, height), (24, 58, 47, 255))
        self.safe_rect = (round(width / 40), 32, width - round(width / 40), height - 32)
        self.sources = {}
        self.layers = []
        self.texts = []
        self.guards = []

    def _use(self, file, purpose):
        image, checksum = asset(file)
        evidence = self.sources.setdefault(file, {
            "file": file, "absolutePath": (ROOT / file).resolve().as_posix(),
            "sha256": checksum, "nativeSize": list(image.size),
            "provenanceRecord": SOURCE_RECORDS.get(file), "purposes": [],
        })
        if purpose not in evidence["purposes"]:
            evidence["purposes"].append(purpose)
        return image

    def _layer(self, file, box, method, purpose):
        self.layers.append({"file": file, "rect": list(pixels(box)),
                            "fit": method, "purpose": purpose})

    def cover(self, file, purpose, center=(.5, .5)):
        image = self._use(file, purpose)
        cover = ImageOps.fit(image, self.image.size, RESAMPLE, centering=center)
        self.image.alpha_composite(cover)
        self._layer(file, (0, 0, self.width, self.height), "cover", purpose)
        self.layers[-1]["cropCenter"] = list(center)

    def sprite(self, file, box, purpose):
        x, y, w, h = pixels(box)
        if min(w, h) < 1:
            raise ValueError(f"Empty sprite rectangle: {purpose}")
        src = self._use(file, purpose)
        item = ImageOps.contain(src, (min(w, src.width), min(h, src.height)), RESAMPLE)
        self.image.alpha_composite(item, (x + (w - item.width) // 2, y + (h - item.height) // 2))
        self._layer(file, (x, y, w, h), "contain", purpose)

    def patch(self, file, box, purpose):
        insets = METRICS.get(file, {}).get("nineSliceInsets")
        if not insets:
            self.sprite(file, box, purpose)
            return
        x, y, w, h = pixels(box)
        src = self._use(file, purpose)
        left, top, right, bottom = (insets[key] for key in ("left", "top", "right", "bottom"))
        if min(w, h) < 3:
            raise ValueError(f"Empty nine-slice rectangle: {purpose}")
        s = min(1.0, (w-1)/max(1, left+right), (h-1)/max(1, top+bottom))
        l, t, r, b = (round(side*s) for side in (left, top, right, bottom))
        sx, sy = [0, left, src.width-right, src.width], [0, top, src.height-bottom, src.height]
        dx, dy = [0, l, w-r, w], [0, t, h-b, h]
        for i in range(3):
            for j in range(3):
                dw, dh = dx[i+1]-dx[i], dy[j+1]-dy[j]
                if not dw or not dh:
                    continue
                tile = src.crop((sx[i], sy[j], sx[i+1], sy[j+1])).resize((dw, dh), RESAMPLE)
                self.image.alpha_composite(tile, (x+dx[i], y+dy[j]))
        self._layer(file, (x, y, w, h), "nine-slice", purpose)

    def solid(self, box, color, radius=0):
        x, y, w, h = pixels(box)
        if min(w, h) <= 0:
            raise ValueError(f"Empty backing rectangle: {box}")
        layer = Image.new("RGBA", (w, h))
        ImageDraw.Draw(layer).rounded_rectangle((0, 0, w-1, h-1), round(radius), fill=color)
        self.image.alpha_composite(layer, (x, y))
        self.layers.append({"rect": [x, y, w, h], "fit": "solid", "fill": color,
                            "radiusPx": round(radius)})

    def guard(self, name, box):
        rect = edges(box)
        x0, y0, x1, y1 = self.safe_rect
        if not (x0 <= rect[0] < rect[2] <= x1 and y0 <= rect[1] < rect[3] <= y1):
            raise ValueError(f"Outside safe area {self.safe_rect}: {name} {rect}")
        self.guards.append({"purpose": name, "rect": list(rect)})

    def label(self, text, box, size, purpose, color="#234438", font="body", align="center"):
        x, y, w, h = pixels(box)
        draw = ImageDraw.Draw(self.image)
        request = round(size)
        actual = request
        min_font = max(12, round(request * .7))
        while actual >= min_font:
            face = text_font(font, actual)
            measured = draw.multiline_textbbox((0,0), text, font=face, spacing=4, align=align)
            tw, th = measured[2]-measured[0], measured[3]-measured[1]
            if tw <= w and th <= h:
                break
            actual -= 1
        else:
            raise ValueError(f"Cannot fit '{text}' at a readable size in {box}")
        left = x if align == "left" else x + (w-tw)//2
        top = y + (h-th)//2
        actual_box = (left, top, left+tw, top+th)
        if any(intersects(actual_box, row["inkRect"]) for row in self.texts):
            overlap = [row["text"] for row in self.texts if intersects(actual_box, row["inkRect"])]
            raise ValueError(f"Text collision for '{text}' with {overlap}")
        self.guard(purpose, (left, top, tw, th))
        draw.multiline_text((left-measured[0], top-measured[1]), text, font=face, spacing=4, align=align, fill=color)
        self.texts.append({"text":text, "fontRole":font, "fontPx":actual, "color":color,
                           "inkRect":list(actual_box), "box":list(pixels(box)), "purpose":purpose})
        self.layers.append({"textIndex":len(self.texts)-1, "rect":list(pixels(box)), "purpose":purpose})

    def button(self, text, box, purpose, kind="primary"):
        button_id = {"primary":"primary-normal", "secondary":"secondary-normal", "disabled":"primary-disabled"}[kind]
        self.guard(purpose, box)
        file = self.index["controls"][button_id]
        source = self._use(file, purpose)
        alpha = source.getchannel("A")
        left, top, right, bottom = alpha.point(lambda value: 255 if value >= 32 else 0).getbbox()
        crop = (max(0, left-2), max(0, top-2), min(source.width, right+2), min(source.height, bottom+2))
        source = source.crop(crop)
        x, y, w, h = pixels(box)
        cap = 72
        dest_cap = min((w-1)//2, round(cap * h / source.height))
        source_edges = (0, cap, source.width-cap, source.width)
        dest_edges = (0, dest_cap, w-dest_cap, w)
        for segment in range(3):
            left, right = source_edges[segment:segment+2]
            start, end = dest_edges[segment:segment+2]
            tile = source.crop((left, 0, right, source.height)).resize((end-start, h), RESAMPLE)
            self.image.alpha_composite(tile, (x+start, y))
        self._layer(file, box, "alpha-trimmed-horizontal-slice", purpose)
        self.layers[-1].update(sourceCrop=list(crop), sourceSlice=cap, displayedSlice=dest_cap)
        self.label(text, (x+17,y+3,w-34,h-6), min(31,h*.46), purpose+"文案",
                   "#284239" if kind == "secondary" else "#fff3d2", font="body")


def publish(out: Path, ident, title, section, view, painter, *, quality=92, method=6):
    width,height = VIEWS[view]
    board = Artwork(width,height)
    painter(board)
    filename = out / f"{ident}-{view}.webp"
    board.image.convert("RGB").save(filename,"WEBP",quality=quality,method=method)
    record = filename.with_suffix(".derivation.json")
    evidence = {
        "schemaVersion":1, "file":filename.relative_to(ROOT).as_posix(), "sha256":digest(filename),
        "title":title,"case":ident,"section":section,"layout":view,"canvas":[width,height],"safeRect":list(board.safe_rect),
        "operation":"Layer existing independent art at authored positions; fit real PNG materials; typeset editable native text; export WebP for visual review.",
        "previewCompression":{"format":"WebP","quality":quality},"clientCapture":False,
        "assetGeometries":board.layers,"typesetText":board.texts,"checkedBounds":board.guards,
        "fonts":[{"role":role,"file":FONT_FILES[role].as_posix(),"sha256":digest(FONT_FILES[role])}
                 for role in sorted({item["fontRole"] for item in board.texts})],
        "derivedFrom":list(board.sources.values()),"userArtApproval":False,
    }
    record.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    return {k:evidence[k] for k in ("file","sha256","title","case","section","layout","canvas")}|{
        "record":record.relative_to(ROOT).as_posix(), "actualTextRuns":len(board.texts),
        "actualLayerCount":len(board.layers), "checkedBounds":len(board.guards),
    }


def main():
    import importlib

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--group", action="append", choices=("front_door","table","progression","collections"), default=[])
    parser.add_argument("--out", default="preview/launch-visuals-20261206")
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT):
        raise ValueError("Output must stay inside the art repository.")
    out.mkdir(parents=True,exist_ok=True)
    cases = [(group, *case) for group in (args.group or ["front_door","table","progression","collections"])
             for case in importlib.import_module("launch_art."+group).CASES]
    chosen = [case for case in cases if not args.case or case[1] in args.case]
    if not chosen or set(args.case)-{case[1] for case in chosen}:
        raise ValueError(f"Unknown composition case: {args.case}")
    results=[]
    for section,ident,title,painter in chosen:
        for view in VIEWS:
            try:
                result=publish(out,ident,title,section,view,painter)
            except ValueError as error:
                raise ValueError(f"{ident}/{view}: {error}") from error
            results.append(result)
    (out/"manifest.json").write_text(json.dumps({"schemaVersion":1,"userArtApproval":False,
          "status":"launch_art_compositions_pending_user_review","compositions":results},ensure_ascii=False,indent=2)+"\n",
          encoding="utf-8",newline="\n")
    print(json.dumps({"cases":len(chosen),"compositions":len(results),"textRuns":sum(r["actualTextRuns"] for r in results),
                      "checkedBounds":sum(r["checkedBounds"] for r in results)}))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
