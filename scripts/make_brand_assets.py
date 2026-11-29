#!/usr/bin/env python3
"""make_brand_assets.py — the second half of make_brand_assets.mjs: packs favicon.ico (16, 32, 48) from the parts it drew."""
import os, shutil
from PIL import Image
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
parts = os.path.join(REPO, "site", "assets", "img", ".ico-parts")
big = Image.open(os.path.join(parts, "48.png")).convert("RGBA")
big.save(os.path.join(REPO, "site", "favicon.ico"), format="ICO", sizes=[(16, 16), (32, 32), (48, 48)],
         append_images=[Image.open(os.path.join(parts, "%d.png" % n)).convert("RGBA") for n in (32, 16)])
shutil.rmtree(parts)
print("wrote site/favicon.ico")
