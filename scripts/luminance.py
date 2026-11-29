#!/usr/bin/env python3
"""luminance.py IMAGE "rgb(r, g, b)" — the WORST contrast of that text colour against the picture.

Used by design_browser.mjs: the image is a screenshot of the area behind a piece of text, taken
with the text hidden. "Worst" is against the brightest 2% of the pixels there (for light text):
an average would let a bright streak of hair hide behind a dark jacket. Prints the ratio.
"""
import re, sys
from PIL import Image

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
def lum(rgb):
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])

im = Image.open(sys.argv[1]).convert("RGB")
text = lum([int(x) for x in re.findall(r"\d+", sys.argv[2])[:3]])
ls = sorted(lum(p) for p in im.get_flattened_data()) if hasattr(im, "get_flattened_data") else sorted(lum(p) for p in im.getdata())
light_text = text > 0.4
edge = ls[int(len(ls) * 0.98)] if light_text else ls[int(len(ls) * 0.02)]
hi, lo = max(text, edge), min(text, edge)
print(round((hi + 0.05) / (lo + 0.05), 1))
