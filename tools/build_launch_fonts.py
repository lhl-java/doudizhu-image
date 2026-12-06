"""Build redistributable project UI font subsets from pinned, locally downloaded originals."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import unicodedata

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path("assets/fonts/ui-release")
PREVIEWS = (
    Path("preview/full-launch-art/manifest.json"),
    Path("preview/launch-visuals-20261206/manifest.json"),
)
FEATURE_RASTERS = Path("preview/release-mode-art/manifest.json")
PROFILES = {
    "body": {
        "file": "DaoyouUIBody-Regular.ttf",
        "family": "Daoyou UI Body",
        "license": "Noto-CJK-OFL.txt",
        "upstream": "https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004",
        "licenseSource": "https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE",
    },
    "title": {
        "file": "DaoyouUITitle-Regular.ttf",
        "family": "Daoyou UI Title",
        "license": "LXGW-OFL.txt",
        "upstream": "https://github.com/lxgw/LxgwWenKai/releases/tag/v1.520",
        "licenseSource": "https://github.com/lxgw/LxgwWenKai/blob/v1.520/OFL.txt",
    },
}


def read(path):
    return json.loads((ROOT / path).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def records():
    seen = set()
    full = read(PREVIEWS[0])
    for versions in [row["views"] for row in full["screens"].values()] + list(full["contexts"].values()):
        for art in versions.values():
            seen.add(art["record"])
    for file in (*PREVIEWS[1:], FEATURE_RASTERS):
        if (ROOT / file).is_file():
            seen.update(row["record"] for row in read(file)["compositions"])
    for record in sorted(seen):
        yield from read(record)["typesetText"]
    for state in full["states"].values():
        yield from state.get("typesetText", ())


def chars(text):
    return {ord(char) for char in text if unicodedata.category(char) not in ("Cc", "Cf")}


def gb2312_characters():
    """The mobile body includes the standard GB2312 repertoire for common player names."""
    for lead in range(0xa1, 0xf8):
        for tail in range(0xa1, 0xff):
            try:
                yield ord(bytes((lead, tail)).decode("gb2312"))
            except UnicodeDecodeError:
                pass


def requirements():
    roles = defaultdict(set)
    for text in records():
        roles[text["fontRole"]].update(chars(text["text"]))
    roles["body"].update(roles["title"])
    font_contract = read("assets/game/font-requirements.json")
    source = ROOT / font_contract["characterSet"]["file"]
    roles["body"].update(chars(source.read_text(encoding="utf-8")))
    for role in PROFILES:
        roles[role].update(range(32, 127))
    return roles


def renaming(font, family):
    postscript = family.replace(" ", "")+"-Regular"
    definitions = {
        1: family, 2: "Regular", 3: postscript+"-SILOFL",
        4: family+" Regular", 6: postscript, 16: family, 17: "Regular",
    }
    names = font["name"]
    names.names = [name for name in names.names if name.nameID not in (*definitions,18,21,22)]
    for name_id, value in definitions.items():
        names.setName(value, name_id, 3, 1, 0x409)
        names.setName(value, name_id, 1, 0, 0)
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames = [postscript]
        cff.topDictIndex[0].FamilyName = family
        cff.topDictIndex[0].FullName = family+" Regular"


def build(source, profile, required, prefer_standard):
    font = TTFont(source, recalcTimestamp=False)
    if "fvar" in font:
        axes = {axis.axisTag: (400 if axis.axisTag=="wght" else axis.defaultValue) for axis in font["fvar"].axes}
        font = instantiateVariableFont(font, axes, inplace=True)
    cmap = font.getBestCmap()
    missing = required-set(cmap)
    if missing:
        raise ValueError(f"{source.name} lacks required glyphs: "+" ".join(f"U+{cp:04X}" for cp in sorted(missing)))
    desired = required | (set(gb2312_characters()) & set(cmap) if prefer_standard else set())
    options = subset.Options()
    options.name_IDs = ["*"]
    options.name_legacy = True
    options.name_languages = ["*"]
    options.recalc_timestamp = False
    cut = subset.Subsetter(options=options)
    cut.populate(unicodes=desired)
    cut.subset(font)
    renaming(font, profile["family"])
    basename = Path(profile["file"]).with_suffix(source.suffix.lower()).name
    path = ROOT / FONT_DIR / basename
    font.save(path)
    actual = TTFont(path).getBestCmap()
    assert desired <= actual.keys(), path
    return path


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--body", type=Path, required=True)
    parser.add_argument("--title", type=Path, required=True)
    parser.add_argument("--input-license-dir", type=Path, required=True)
    args = parser.parse_args()
    dest = ROOT / FONT_DIR
    dest.mkdir(parents=True, exist_ok=True)
    required = requirements()
    entries = {}
    body = None
    for role, profile in PROFILES.items():
        source = getattr(args, role)
        supported = set(TTFont(source).getBestCmap())
        local_required = required[role] if role=="body" else required[role] & supported
        font = build(source, profile, local_required, role=="body")
        cmap = TTFont(font).getBestCmap()
        license_input = args.input_license_dir / profile["license"]
        license_path = dest / profile["license"]
        license_text = license_input.read_text(encoding="utf-8")
        assert "SIL OPEN FONT LICENSE" in license_text
        license_path.write_text("\n".join(line.rstrip() for line in license_text.splitlines())+"\n",
                                encoding="utf-8",newline="\n")
        fallback = required[role]-set(cmap)
        if role=="body":
            body = set(cmap)
        else:
            assert fallback <= body
        entries[role] = {
            "file": font.relative_to(ROOT).as_posix(),
            "family": profile["family"],
            "upstreamVersionPage": profile["upstream"],
            "originalFileName": source.name,
            "originalSha256": digest(source),
            "sha256": digest(font),
            "size": font.stat().st_size,
            "license": "OFL-1.1",
            "licenseSource": profile["licenseSource"],
            "originalLicenseSha256": digest(license_input),
            "licenseFile": license_path.relative_to(ROOT).as_posix(),
            "licenseSha256": digest(license_path),
            "supportedCodepoints": len(cmap),
            "requiredCodepoints": len(required[role]),
            "bodyFallback": [f"U+{point:04X}" for point in sorted(fallback)],
        }
    (dest/"manifest.json").write_text(json.dumps({"schemaVersion":1,"roles":entries}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({role: {"glyphs":row["supportedCodepoints"],"bytes":row["size"]} for role,row in entries.items()}))


if __name__=="__main__":
    main()
