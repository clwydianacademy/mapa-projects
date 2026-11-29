#!/usr/bin/env python3
"""recolour_assets.py — move the raster brand assets from the old heather to Deep heather.

    python3 scripts/recolour_assets.py [--check]

The plan of 29 Nov 2026 says to regenerate the seal, favicon, touch icon and social image with
`gen_assets.py`. THAT GENERATOR IS NOT IN THIS REPOSITORY (it was never committed), so these
files cannot be redrawn from their design. This does the next most honest thing: it recolours
them exactly. Every pixel is either a flat colour or an anti-aliased blend of the old heather
with one neighbouring flat colour; for a blend, the mix is solved (p = a·old + (1−a)·other) and
re-made with the new heather. Shapes, edges and every other colour are untouched.

--check changes nothing and fails if any file still holds the old colour (exit 1).
Needs Pillow and numpy.
"""
import collections, os, sys
import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OLD = np.array([87, 68, 99], dtype=float)       # the retired heather, #574463
NEW = np.array([60, 40, 72], dtype=float)       # Deep heather, #3C2848
FILES = ["site/assets/img/seal-48.png", "site/assets/img/seal-64.png", "site/assets/img/seal-512.png", "site/assets/img/seal-1024.png",
         "site/assets/img/apple-touch-icon.png", "site/assets/img/og-image.png", "site/favicon.ico"]

def old_pixels(rgb, alpha):
    """Pixels of the old heather that sit in a FLAT AREA of it (all four neighbours the same).
    A lone pixel does not count: Deep heather fading into the cream passes through the old shade
    on the way, so a correctly recoloured edge has a few single pixels of it and no area."""
    m = (np.abs(rgb - OLD).sum(axis=2) <= 3) & (alpha > 0)
    inner = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return int(inner.sum())

def recolour(im):
    a = np.asarray(im.convert("RGBA")).astype(float)
    rgb, alpha = a[..., :3], a[..., 3]
    flat = [np.array(c[:3], dtype=float) for c, n in collections.Counter(map(tuple, a.reshape(-1, 4).astype(int))).most_common(12)
            if c[3] > 0 and np.abs(np.array(c[:3]) - OLD).sum() > 24]
    out = rgb.copy(); best = np.full(rgb.shape[:2], np.inf); mix = np.zeros(rgb.shape[:2]); other = np.zeros_like(rgb)
    for c in flat:
        d = OLD - c; t = ((rgb - c) @ d) / (d @ d)                       # how much old heather is in this pixel, against this neighbour
        t = np.clip(t, 0, 1); resid = np.abs(rgb - (c + t[..., None] * d)).sum(axis=2)
        better = resid < best
        best[better] = resid[better]; mix[better] = t[better]; other[better] = np.broadcast_to(c, rgb.shape)[better]
    touched = (best <= 9) & (mix > 0.02) & (alpha > 0)                  # only pixels that really are a heather blend
    out[touched] = other[touched] + mix[touched][..., None] * (NEW - other[touched])
    exact = np.abs(rgb - OLD).sum(axis=2) <= 3
    out[exact] = NEW
    res = np.dstack([np.clip(np.rint(out), 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(res, "RGBA"), int(touched.sum() + exact.sum())

def main(check):
    bad = 0
    for rel in FILES:
        path = os.path.join(REPO, rel); im = Image.open(path)
        frames = [im.copy()] if not rel.endswith(".ico") else [Image.open(path)]
        if rel.endswith(".ico"):
            sizes = sorted(Image.open(path).info.get("sizes", {(48, 48)}))
            frames = []
            for s in sizes:
                f = Image.open(path); f.size = s; f.load(); frames.append(f.convert("RGBA"))
        left = sum(old_pixels(np.asarray(f.convert("RGBA")).astype(float)[..., :3], np.asarray(f.convert("RGBA"))[..., 3]) for f in frames)
        if check:
            print(("  FAIL  " if left else "  ok    ") + f"{rel}: {left} pixels inside an area of the old heather"); bad += bool(left); continue
        done = [recolour(f) for f in frames]
        if rel.endswith(".ico"):
            big = max((d[0] for d in done), key=lambda i: i.size[0]); big.save(path, format="ICO", sizes=[d[0].size for d in done])
        else:
            done[0][0].save(path, optimize=True)
        print(f"  recoloured {rel}: {sum(d[1] for d in done)} pixels")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
