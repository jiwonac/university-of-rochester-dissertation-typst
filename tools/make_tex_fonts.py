# /// script
# requires-python = ">=3.13"
# dependencies = ["fonttools>=4.68.0"]
# ///
"""Build "Nimbus Roman TeX": URW Nimbus Roman with TeX's Times kerning and ligatures.

pdfTeX's ``times`` package sets text in URW Nimbus Roman but takes kerning
and ligatures from the PSNFSS metric files (``ptmr7t.tfm`` and friends),
which kern 462 pairs. The OpenType Nimbus Roman shipped with Ghostscript
kerns about 3800 pairs and adds ligatures such as 1/2 -> ½, so Typst output
drifts from LaTeX by about a point per line. This script copies the installed
OpenType fonts, replaces their kerning with the TFM kerning, keeps only the
f-ligatures TeX uses, and renames the family so it installs alongside the
original.

Usage::

    uv run tools/make_tex_fonts.py --output ~/.local/share/fonts/nimbus-roman-tex

Requires TeX Live (``kpsewhich``, ``tftopl``) and the URW base35 OpenType
fonts.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

FAMILY = "Nimbus Roman TeX"
POSTSCRIPT_FAMILY = "NimbusRomanTeX"
DEFAULT_SOURCE = Path("/usr/share/fonts/opentype/urw-base35")

# OpenType file style -> PSNFSS OT1 metric file.
STYLES = {
    "Regular": "ptmr7t",
    "Bold": "ptmb7t",
    "Italic": "ptmri7t",
    "BoldItalic": "ptmbi7t",
}

# Glyph names of the OT1 encoding for codes that are not printable ASCII
# letters, digits or punctuation with the same meaning.
OT1_GLYPHS = {
    0o013: "ff",
    0o014: "fi",
    0o015: "fl",
    0o016: "ffi",
    0o017: "ffl",
    0o020: "dotlessi",
    0o021: "uni0237",
    0o022: "grave",
    0o023: "acute",
    0o024: "caron",
    0o025: "breve",
    0o026: "macron",
    0o027: "ring",
    0o030: "cedilla",
    0o031: "germandbls",
    0o032: "ae",
    0o033: "oe",
    0o034: "oslash",
    0o035: "AE",
    0o036: "OE",
    0o037: "Oslash",
    0o041: "exclam",
    0o042: "quotedblright",
    0o043: "numbersign",
    0o044: "dollar",
    0o045: "percent",
    0o046: "ampersand",
    0o047: "quoteright",
    0o050: "parenleft",
    0o051: "parenright",
    0o052: "asterisk",
    0o053: "plus",
    0o054: "comma",
    0o055: "hyphen",
    0o056: "period",
    0o057: "slash",
    0o072: "colon",
    0o073: "semicolon",
    0o074: "exclamdown",
    0o075: "equal",
    0o076: "questiondown",
    0o077: "question",
    0o100: "at",
    0o133: "bracketleft",
    0o134: "quotedblleft",
    0o135: "bracketright",
    0o136: "circumflex",
    0o137: "dotaccent",
    0o140: "quoteleft",
    0o173: "endash",
    0o174: "emdash",
    0o175: "hungarumlaut",
    0o176: "tilde",
    0o177: "dieresis",
}
DIGIT_NAMES = "zero one two three four five six seven eight nine".split()

# The ligatures TeX forms with these fonts (other OT1 ligatures such as
# `` and -- are handled by Typst's markup).
TEX_LIGATURES = """
feature liga {
  sub f f i by ffi;
  sub f f l by ffl;
  sub f f by ff;
  sub f i by fi;
  sub f l by fl;
} liga;
"""


def glyph_name(token: str) -> str:
    """Translate a property-list character token (``C a`` or ``O 47``) to a glyph name."""
    kind, value = token.split(maxsplit=1)
    code = ord(value) if kind == "C" else int(value, 8)
    if code in OT1_GLYPHS:
        return OT1_GLYPHS[code]
    if chr(code).isdigit():
        return DIGIT_NAMES[int(chr(code))]
    return chr(code)


def tfm_kerns(metric: str) -> dict[tuple[str, str], float]:
    """Read the kern pairs of a TFM file, in em."""
    tfm = subprocess.run(["kpsewhich", f"{metric}.tfm"], check=True, capture_output=True, text=True)
    pl = subprocess.run(
        ["tftopl", tfm.stdout.strip()], check=True, capture_output=True, text=True
    ).stdout
    kerns: dict[tuple[str, str], float] = {}
    labels: list[str] = []
    for line in pl.splitlines():
        line = line.strip()
        if match := re.match(r"\(LABEL ((?:C|O) \S+)\)", line):
            labels.append(glyph_name(match.group(1)))
        elif match := re.match(r"\(KRN ((?:C|O) \S+) R (\S+)\)", line):
            for left in labels:
                kerns[(left, glyph_name(match.group(1)))] = float(match.group(2))
        elif line.startswith("(STOP)"):
            labels = []
    return kerns


def kern_feature(kerns: dict[tuple[str, str], float], font: TTFont) -> str:
    """Write the kern pairs as an OpenType feature file, skipping missing glyphs."""
    glyphs = set(font.getGlyphOrder())
    units = font["head"].unitsPerEm
    rules = [
        f"  pos {left} {right} {round(value * units)};"
        for (left, right), value in sorted(kerns.items())
        if left in glyphs and right in glyphs and round(value * units) != 0
    ]
    return "feature kern {\n" + "\n".join(rules) + "\n} kern;\n"


def rename(font: TTFont, style: str) -> None:
    """Rename the font to the TeX family in the name and CFF tables."""
    postscript_name = f"{POSTSCRIPT_FAMILY}-{style}"
    subfamily = font["name"].getDebugName(2)
    names = {1: FAMILY, 3: postscript_name, 4: f"{FAMILY} {subfamily}", 6: postscript_name}
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID]
        elif record.nameID == 16:
            record.string = FAMILY
    cff = font["CFF "].cff
    cff.fontNames = [postscript_name]
    top = cff.topDictIndex[0]
    top.FamilyName = FAMILY
    top.FullName = names[4]


def build(source: Path, output: Path, style: str, metric: str) -> Path:
    """Build one style and return the written path."""
    font = TTFont(source / f"NimbusRoman-{style}.otf")
    for table in ("GPOS", "GSUB"):
        if table in font:
            del font[table]
    addOpenTypeFeaturesFromString(font, kern_feature(tfm_kerns(metric), font) + TEX_LIGATURES)
    rename(font, style)
    path = output / f"{POSTSCRIPT_FAMILY}-{style}.otf"
    font.save(path)
    return path


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True, help="directory for the fonts")
    parser.add_argument(
        "--source", type=Path, default=DEFAULT_SOURCE, help="directory of NimbusRoman-*.otf"
    )
    return parser.parse_args()


def main() -> None:
    """Build all four styles."""
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for style, metric in STYLES.items():
        print(build(args.source, args.output, style, metric))


if __name__ == "__main__":
    main()
