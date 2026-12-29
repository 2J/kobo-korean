"""Build a data-only Korean interface update for the Kobo Aura ONE N709."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import struct
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "sources.json").read_text())
FIRMWARE = "kobo-update-4.38.23852.zip"
PREFIX = "./usr/local/Trolltech/QtEmbedded-4.6.2-arm/lib/fonts/"
FACES = {
    "Avenir Next": ("NanumGothic", "NotoSans",
                    ("Avenir.ttf", "Avenir-Bold.ttf", "Avenir-Italic.ttf", "Avenir-BoldItalic.ttf")),
    "Georgia": ("NanumMyeongjo", "NotoSerif",
                ("georgia.ttf", "georgiab.ttf", "georgiai.ttf", "georgiaz.ttf")),
}
STYLES = ("Regular", "Bold", "Italic", "Bold Italic")
FILES = {PREFIX + name for _, _, names in FACES.values() for name in names}
JAMO = {
    0x1100: "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ",
    0x1161: "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ",
    0x11A8: "ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ",
}
KOREAN = set(range(0xAC00, 0xD7A4)) | {u+i for u,s in JAMO.items() for i in range(len(s))}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def download(cache, name):
    item = PINS[name]
    path = cache / name
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".partial")
        try:
            subprocess.run(["curl", "--disable", "--fail", "--silent", "--show-error",
                            "--location", "--proto", "=https", "--max-time", "240",
                            "--output", str(tmp), item["url"]], check=True)
            require(sha(tmp.read_bytes()) == item["sha256"], f"Unexpected download: {name}")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    require(sha(path.read_bytes()) == item["sha256"], f"Unexpected cached file: {name}")
    return path


def verify_target(archive):
    # Inspect the file list only. Never extract or copy proprietary firmware files.
    with zipfile.ZipFile(archive) as z, tarfile.open(fileobj=z.open("KoboRoot.tgz"), mode="r|gz") as stock:
        slots = [entry.name for entry in stock if entry.name in FILES and entry.isfile() and entry.size]
    require(sorted(slots) == sorted(FILES), "Unexpected firmware layout")


def add_letters(font, source, italic):
    """Copy unhinted outlines, flattening component references to the source font."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.misc.roundTools import otRound

    base = font.getBestCmap()
    glyphs = source.getGlyphSet()
    table = font["glyf"]
    scale = font["head"].unitsPerEm / source["head"].unitsPerEm
    additions = {}
    for code, old in sorted(source.getBestCmap().items()):
        if not (0x21 <= code <= 0x024F or 0x370 <= code <= 0x052F or
                0x1E00 <= code <= 0x1FFF or 0x2000 <= code <= 0x22FF):
            continue
        # Keep the regular Korean UI's original metrics where possible.
        if code in base and table[base[code]].numberOfContours and not (italic and code <= 0x024F):
            continue
        if not source["glyf"][old].numberOfContours:
            continue
        pen = DecomposingRecordingPen(glyphs)
        glyphs[old].draw(pen)
        dest = TTGlyphPen(None)
        pen.replay(TransformPen(dest, (scale, 0, 0, scale, 0, 0)))
        glyph = dest.glyph()
        glyph.recalcBounds(table)
        label = f"ui{code:04X}"
        require(label not in table, "Glyph name collision")
        table[label] = glyph
        font["hmtx"][label] = (otRound(source["hmtx"][old][0] * scale), glyph.xMin)
        additions[code] = label
    for sub in font["cmap"].tables:
        if sub.isUnicode():
            sub.cmap.update(additions)
            for k in (0xA0, 0x202F):
                sub.cmap.setdefault(k, sub.cmap[32])
            for first, letters in JAMO.items():
                for i, ch in enumerate(letters):
                    sub.cmap.setdefault(first+i, sub.cmap[ord(ch)])
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcCodePageRanges(font)
    font["OS/2"].ulCodePageRange1 |= 1 << 19


def names(font, donor, family, style, base, latin):
    # Technical aliases let Nickel resolve its two hard-coded UI families.
    table = font["name"]
    suffix = "" if style == "Regular" else " " + style
    tag = family.replace(" ", "") + (("-" + style.replace(" ", "")) if suffix else "")
    license_text = "\n\n".join((HERE / "licenses" / name).read_text(encoding="utf-8")
                               for name in (base+".txt", "Noto.txt"))
    authors = "\n".join(f["name"].getDebugName(0) for f in (font, donor))
    replacements = {
        0: authors, 1: family, 2: style, 3: "Korean UI 1.0.0 " + tag,
        4: family + suffix, 5: "Version 1.000", 6: tag,
        10: f"Korean UI based on {base} and {latin}. The family name is a Kobo compatibility alias.",
        13: license_text, 14: "https://openfontlicense.org/", 16: family, 17: style,
    }
    table.names = [n for n in table.names if n.nameID not in {*replacements,7,18,21,22,25}]
    for key, text in replacements.items():
        for params in ((3,1,0x409), (3,1,0x412), (1,0,0)):
            table.setName(text, key, *params)


def make_face(cache, family, base, latin, style):
    from fontTools.ttLib import TTFont

    weight = "Bold" if "Bold" in style else "Regular"
    italic = "Italic" in style
    font = TTFont(cache / base.lower() / f"{base}-{weight}.ttf", recalcTimestamp=False)
    donor = TTFont(cache / "noto" / f"{latin}-{style.replace(' ', '')}.ttf", recalcTimestamp=False)
    if "DSIG" in font:
        del font["DSIG"]
    add_letters(font, donor, italic)
    names(font, donor, family, style, base, latin)
    bold = weight == "Bold"
    font["head"].macStyle = int(bold) + 2 * int(italic)
    os2 = font["OS/2"]
    os2.fsSelection = ((os2.fsSelection & ~0x261) | int(italic) |
                       (32 if bold else 0) | (64 if style == "Regular" else 0))
    os2.usWeightClass = 700 if bold else 400
    # Bound the added accents without changing Kobo's typographic line spacing.
    glyphs = font["glyf"]
    extended = [glyphs[g] for g in glyphs.keys() if g.startswith("ui") and
                hasattr(glyphs[g], "yMax")]
    os2.usWinAscent = max([os2.usWinAscent] + [g.yMax for g in extended])
    os2.usWinDescent = max([os2.usWinDescent] + [-g.yMin for g in extended])
    font["post"].italicAngle = donor["post"].italicAngle if italic else 0
    if italic:
        font["hhea"].caretSlopeRise = donor["hhea"].caretSlopeRise
        font["hhea"].caretSlopeRun = donor["hhea"].caretSlopeRun
    stream = io.BytesIO()
    font.save(stream)
    result = stream.getvalue()
    require(sum(x[0] for x in struct.iter_unpack(">I", result)) & 0xFFFFFFFF == 0xB1B0AFBA,
            "Broken TrueType checksum")
    test = TTFont(io.BytesIO(result), checkChecksums=2)
    cmap = test.getBestCmap()
    require(KOREAN <= cmap.keys(), "Missing Hangul")
    require(all(test["glyf"][cmap[k]].numberOfContours for k in KOREAN), "Empty Hangul")
    require(test["name"].getBestFamilyName() == family, "Wrong UI alias")
    return result


def write_archive(out, contents):
    require(set(contents) == FILES, "Only eight interface fonts may be packaged")
    out.mkdir(parents=True, exist_ok=True)
    target = out / "KoboRoot.tgz"
    tmp = out / ".KoboRoot.partial"
    with tmp.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0,
                                              compresslevel=8) as stream:
        with tarfile.open(fileobj=stream, mode="w|", format=tarfile.USTAR_FORMAT) as tar:
            for path, data in sorted(contents.items()):
                info = tarfile.TarInfo(path)
                info.size, info.mtime, info.mode = len(data), 1793102400, 0o644
                info.uname = info.gname = "root"
                tar.addfile(info, io.BytesIO(data))
    with tarfile.open(tmp, "r:gz") as tar:
        require(len(tar.getmembers()) == 8, "Unexpected archive size")
        for entry in tar:
            require(entry.isfile() and entry.mode == 0o644 and
                    tar.extractfile(entry).read() == contents[entry.name], "Bad archive")
    tmp.replace(target)
    checksum = sha(target.read_bytes())
    (out / "SHA256SUMS.txt").write_text(f"{checksum}  KoboRoot.tgz\n", encoding="ascii")
    print(f"{target.name}  {target.stat().st_size:,} bytes, {sum(map(len,contents.values())):,} unpacked")
    print(checksum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".cache")
    parser.add_argument("--out", type=Path, default=HERE / "dist")
    args = parser.parse_args()
    for src in PINS:
        download(args.cache, src)
    verify_target(args.cache / FIRMWARE)
    for path, label in (("nanumgothic/OFL.txt","NanumGothic"), ("nanummyeongjo/OFL.txt","NanumMyeongjo"),
                        ("noto/LICENSE","Noto")):
        require((args.cache/path).read_bytes() == (HERE/"licenses"/(label+".txt")).read_bytes(),
                "License differs from the pinned upstream source")
    faces = {}
    for family, (base, latin, files) in FACES.items():
        for style, filename in zip(STYLES, files):
            print(f"{base} + {latin} / {style}", flush=True)
            faces[PREFIX + filename] = make_face(args.cache, family, base, latin, style)
    write_archive(args.out, faces)


if __name__ == "__main__":
    main()
