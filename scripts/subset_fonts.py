#!/usr/bin/env python3
"""subset_fonts.py — cut Archivo and Inter down to what the site prints.

    python3 scripts/subset_fonts.py ARCHIVO.ttf INTER.ttf

The sources are the full variable fonts from github.com/google/fonts (ofl/archivo
"Archivo[wdth,wght].ttf", ofl/inter "Inter[opsz,wght].ttf"), both SIL OFL 1.1; they are not kept
in this repository. This writes website/_design/fonts/archivo-display.woff2 (weights 700–900,
widths 62–100) and inter-text.woff2 (weights 400–700, optical size fixed at 14).

Characters kept: Basic Latin, Latin-1, every Welsh accented letter (ŵ ŷ and the grave, acute and
diaeresis forms of w and y), dashes, quotes, the pound and euro signs, arrows. The Inter the site
had before (website/_showcase/fonts/inter-400-700.woff2) lacks ẁ ẃ ẅ ỳ; this one does not.
Needs fonttools and brotli. scripts/test_design.py checks the result.
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "website", "_design", "fonts")
UNICODES = sorted(set(range(0x20, 0x7F)) | set(range(0xA0, 0x100)) | {0x174, 0x175, 0x176, 0x177, 0x1E80, 0x1E81, 0x1E82, 0x1E83, 0x1E84, 0x1E85, 0x1EF2, 0x1EF3,
    0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x00D7, 0x2713, 0x2032, 0x2033, 0x2011})

def make(src, name, limits, features):
    # Subset first, to a plain TTF, THEN narrow the axes: the other order fails on Inter.
    font = TTFont(src)
    options = subset.Options(); options.layout_features = features; options.notdef_outline = True
    s = subset.Subsetter(options); s.populate(unicodes=UNICODES); s.subset(font)
    tmp = os.path.join(OUT, name + ".tmp.ttf"); font.save(tmp)
    font = instancer.instantiateVariableFont(TTFont(tmp), limits); os.remove(tmp)
    font.flavor = "woff2"; path = os.path.join(OUT, name); font.save(path)
    print("%s: %d bytes" % (name, os.path.getsize(path)))

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    make(sys.argv[1], "archivo-display.woff2", {"wght": (700, 900), "wdth": (62, 100)}, ["kern", "liga", "calt", "ccmp", "locl", "mark", "mkmk"])
    make(sys.argv[2], "inter-text.woff2", {"wght": (400, 700), "opsz": 14}, ["kern", "liga", "calt", "ccmp", "locl", "mark", "mkmk", "tnum", "case"])
