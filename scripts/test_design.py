#!/usr/bin/env python3
"""test_design.py — the design system of 29 Nov 2026: tokens, fonts, and the specimen page.

    python3 scripts/test_design.py

Reads the stylesheet, the font files and a PREVIEW build. What only a browser can see — a glyph
falling back, a line overflowing, a button's real height — is scripts/design_browser.mjs.
Standard library, plus fonttools for the glyph table (without it that one check says DID NOT RUN).
"""
import json, os, re, shutil, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DESIGN = os.path.join(REPO, "website", "_design")
passed = failed = 0
def check(ok, what, detail=""):
    global passed, failed
    if ok: passed += 1; print("  ok    " + what)
    else: failed += 1; print("  FAIL  " + what + ("\n        " + str(detail)[:500] if detail else ""))

css = open(os.path.join(DESIGN, "design.css"), encoding="utf-8").read()
plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

# 1. the colours, exactly, and no others: the plan's ten, and the forest green of the Draft notices (Mark, 29 Nov 2026)
TOKENS = {"ink": "#0B0B0C", "paper": "#F5F2EC", "white": "#FFFFFF", "grey-700": "#4A4A4A", "heather": "#2B1A35", "heather-tint": "#EDE8F1", "gold": "#D1A23F", "bronze": "#7A5C2E", "navy": "#120A17", "error": "#B3261E", "forest": "#0E2A1C"}
for name, value in TOKENS.items():
    check(re.search(r"--%s:\s*%s\s*;" % (re.escape(name), value), plain, re.I), "--%s is %s" % (name, value))
used = set(h.upper() for h in re.findall(r"#[0-9a-fA-F]{6}\b", plain))
check(used <= set(TOKENS.values()), "no colour is written in the stylesheet that is not one of the ten", sorted(used - set(TOKENS.values())))
check("574463" not in css and "4e1622" not in css.lower(), "neither the retired heather nor the other business's colour is in it")

# 2. contrast, re-measured (the plan's figures were calculated; these are computed here)
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b):
    la, lb = sorted((lum(TOKENS[a]), lum(TOKENS[b])), reverse=True); return (la + 0.05) / (lb + 0.05)
PAIRS = [("white", "heather", 7), ("heather", "paper", 7), ("gold", "heather", 4.5), ("ink", "heather-tint", 7), ("ink", "paper", 7), ("ink", "white", 7), ("white", "ink", 7), ("grey-700", "paper", 7), ("grey-700", "white", 7),
         ("white", "navy", 7), ("gold", "navy", 4.5), ("gold", "ink", 4.5), ("navy", "gold", 4.5), ("bronze", "paper", 4.5), ("bronze", "white", 4.5), ("error", "paper", 4.5), ("error", "white", 4.5), ("heather", "white", 7), ("heather", "heather-tint", 7)]
measured = {}
for fg, bg, need in PAIRS:
    r = ratio(fg, bg); measured["%s on %s" % (fg, bg)] = round(r, 1)
    check(r >= need, "%s on %s is %.1f:1 (needs %s)" % (fg, bg, r, need))
check(ratio("gold", "paper") < 3 and ratio("gold", "white") < 3, "gold on a light background fails contrast (%.1f:1) — which is why the rule 'never text on light' exists" % ratio("gold", "paper"))
# TEXT colour only: `color:` at the start of a declaration, not border-color or outline-color.
# The dark surfaces are the ones the stylesheet paints ink, navy or heather.
gold_text = [r for r in re.findall(r"[^{}]*\{[^{}]*\}", plain) if re.search(r"(?:\{|;)\s*color:\s*var\(--gold\)", r)]
DARK = r"on-dark|on-navy|on-heather|\.hero|\.page-hero|\.site-footer|\.image-band|\.btn--gold:hover"
check(gold_text and all(all(re.search(DARK, sel) for sel in rule.split("{")[0].split(",")) for rule in gold_text), "every rule that sets gold TEXT is for a dark surface (%d rules)" % len(gold_text), [r.split("{")[0].strip() for r in gold_text])

# 3. type: two families, the scale as the plan gives it
families = set(re.findall(r'font-family:\s*"([^"]+)"', re.sub(r"\{[^{}]*\}", lambda m: m.group(0), plain.split(":root")[0])))
# RESTATED 30 Nov 2026 — MARK: "tweaking the fonts, eg changing them regularly … to get that feeling of luxury". A third face, an italic
# serif, is the accent: opening lines, quotations and the step numerals. Headings stay Archivo, reading text stays Inter.
check(families == {"Archivo", "Inter", "Cormorant Garamond"}, "three typefaces are declared — Archivo, Inter and the accent serif — and no fourth", families)
check("Fraunces" not in css and "Jost" not in css, "Fraunces and Jost are not in the design system")
check(css.count("font-display: swap") == 6 and css.count("@font-face") == 6, "all four font files use font-display: swap (two were added on 29 Nov 2026: Archivo's lighter weights)")
def rule(selector):
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", plain); return m.group(1) if m else ""
xl = rule(".ds .display-xl")
check(re.search(r"--font-accent:\s*\"Cormorant Garamond\", [^;]*serif;", css) and "var(--font-accent)" in rule(".ds .lede") and "italic" in rule(".ds .lede"), "the accent face has a token, and the opening line under a heading is set in it, italic")
check("var(--font-text)" in rule("body.ds") and "var(--font-accent)" not in rule(".ds .price") and "var(--font-accent)" not in rule(".ds .btn"), "reading text, prices and buttons are never the accent serif")
# RESTATED 29 Nov 2026 — MARK'S RULING ("3. Change"): page headings are light capitals set wide, like the menu and the
# buttons, in place of the heavy condensed ones; the hero's words and the section titles are centred.
check("font-weight: 400" in xl and "font-stretch: 100%" in xl and "letter-spacing: 0.1em" in xl and "uppercase" in xl and "font-weight: 900" not in xl, "display-xl: Archivo 400 at full width, +0.1em, uppercase", xl)
l = rule(".ds .display-l, .ds h1")
check("font-weight: 400" in l and "font-stretch: 100%" in l and "letter-spacing: 0.1em" in l and "uppercase" in l, "display-l / h1: Archivo 400 at full width, +0.1em, uppercase", l)
check("font-weight: 400" in rule(".ds h2, .ds .h2") and "letter-spacing: 0.12em" in rule(".ds h2, .ds .h2") and "uppercase" in rule(".ds h2, .ds .h2"), "h2: Archivo 400, +0.12em, uppercase")
check(not re.search(r"font-weight:\s*(8\d\d|9\d\d)[^}]*text-transform:\s*uppercase[^}]*\}", "".join(re.findall(r"[^{}]*\b(?:h1|h2|display-xl|display-l)\b[^{}]*\{[^}]*\}", plain))), "no h1, h2 or display rule anywhere in the stylesheet is still heavy capitals")
check("text-align: center" in rule(".ds .hero > .hero-body") and "justify-self: center" in rule(".ds .hero > .hero-body"), "the hero's words are centred")
h3 = rule(".ds h3, .ds .h3"); check("font-size: 1.5rem" in h3 and "font-weight: 700" in h3 and "text-transform: none" in h3, "h3: 1.5rem (it sits under a lighter, smaller h2 since 29 Nov 2026), 700, sentence case")
body = rule("body.ds"); check("font-size: 1.1875rem" in body and "line-height: 1.6" in body, "body: 1.1875rem (19px), line-height 1.6")
eb = rule(".ds .eyebrow"); check("0.9375rem" in eb and "font-weight: 700" in eb and "letter-spacing: 0.12em" in eb and "uppercase" in eb, "eyebrow: 0.9375rem, 700, uppercase, +0.12em")
pr = rule(".ds .price"); check("1.5rem" in pr and "font-weight: 700" in pr and "tabular-nums" in pr and "text-transform" not in pr, "price: 1.5rem, 700, tabular numerals, never uppercased")
bt = rule(".ds .btn"); check("min-height: 56px" in bt and "1.0625rem" in bt and "font-weight: 800" in bt and "letter-spacing: 0.08em" in bt, "button: 56px, 1.0625rem, Archivo 800, +0.08em")
mobile = re.search(r"@media \(max-width: 700px\) \{\s*\.ds \.display-xl \{ font-size: 1\.875rem; \}\s*\.ds \.display-l, \.ds h1 \{ font-size: 1\.75rem; \}\s*\.ds h2, \.ds \.h2 \{ font-size: 1\.5rem; \}\s*\.ds h3, \.ds \.h3 \{ font-size: 1\.25rem; \}", plain)
check(mobile, "mobile sizes (restated 29 Nov 2026 for the wide lettering): 1.875rem, 1.75rem, 1.5rem, 1.25rem")
check("hyphens: auto" in plain and "text-wrap: balance" in plain and "overflow-wrap: anywhere" in plain, "Welsh display text may hyphenate, balances, and can always break")
check(re.search(r"prefers-reduced-motion: reduce\) \{[^}]*animation: none !important; transition: none !important", plain), "every animation and transition is off under prefers-reduced-motion")
check(not any("uppercase" in rule(sel) for sel in ("body.ds", ".ds p", ".ds .price", ".ds .lede", ".ds label", ".ds .hero-line")) and not re.search(r"(^|[\s,])(\.ds )?(label|input|select|textarea)[^{]*\{[^}]*uppercase", plain), "body text, prices and form labels are never uppercased")

# 4. the font files: under the budget, and they hold every Welsh letter
fonts = {n: os.path.getsize(os.path.join(DESIGN, "fonts", n)) for n in os.listdir(os.path.join(DESIGN, "fonts")) if n.endswith(".woff2")}
# RESTATED 29 Nov 2026: the light capitals need Archivo below 700, which the display file does not hold. Two more files, the same licence, still under the budget.
check(set(fonts) == {"archivo-display.woff2", "archivo-light-latin.woff2", "archivo-light-latin-ext.woff2", "inter-text.woff2", "cormorant-italic-latin.woff2", "cormorant-italic-welsh.woff2"} and sum(fonts.values()) <= 150000, "six font files, %d KB in all (budget 150 KB)" % (sum(fonts.values()) / 1000), fonts)
for n in ("OFL-Archivo.txt", "OFL-Inter.txt", "OFL-Cormorant.txt"):
    check("SIL Open Font License" in open(os.path.join(DESIGN, "fonts", n), encoding="utf-8").read(), n + " is beside the font it licenses")
GLYPHS = "Ŵŷ âêîôû ïë ẁẃẅ ỳý — Gwasanaethau Trin Gwallt a Barbwro ŴŶÂÊÎÔÛÏËẀẂẄỲÝ £’‘“”"
try:
    from fontTools.ttLib import TTFont
    # the light weights are one face in two files (the browser picks by unicode-range), so they are read TOGETHER
    faces = {"archivo-display.woff2": ["archivo-display.woff2"], "inter-text.woff2": ["inter-text.woff2"], "Archivo light (both files)": ["archivo-light-latin.woff2", "archivo-light-latin-ext.woff2"], "Cormorant italic (both files)": ["cormorant-italic-latin.woff2", "cormorant-italic-welsh.woff2"]}
    for n, files in sorted(faces.items()):
        cmap = {}
        for f in files: cmap.update(TTFont(os.path.join(DESIGN, "fonts", f)).getBestCmap())
        missing = "".join(sorted(c for c in set(GLYPHS) if c != " " and ord(c) not in cmap))
        check(not missing, "%s holds every character of the Welsh glyph test" % n, "missing: " + missing)
    light = TTFont(os.path.join(DESIGN, "fonts", "archivo-light-latin.woff2")); axis = [a for a in light["fvar"].axes if a.axisTag == "wght"][0]
    check(axis.minValue <= 400 <= axis.maxValue and TTFont(os.path.join(DESIGN, "fonts", "archivo-display.woff2"))["fvar"].axes[0].minValue >= 700, "the light file really holds weight 400, and the display file does not (so 400 used to draw as 700)")
    old = TTFont(os.path.join(REPO, "website", "_showcase", "fonts", "inter-400-700.woff2")).getBestCmap()
    check(any(ord(c) not in old for c in "ẁẃẅỳ"), "(and the Inter the site had before does NOT — this check can fail)")
except ImportError:
    print("  ----  fonttools is not on this machine: the glyph tables DID NOT RUN (the browser test still does)")

# 4b. SPEED (30 Nov 2026, Mark: "iron out any issues, slow responses"). Read from the DEPLOYED folder, every page of it.
SITE_ALL = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(REPO, "site")) for f in fs if f.endswith(".html")]
service = [os.path.relpath(p, REPO) for p in SITE_ALL if re.search(r"fonts\.googleapis\.com|fonts\.gstatic\.com", open(p, encoding="utf-8").read())]
check(len(SITE_ALL) > 60 and not service, "no deployed page asks a font service for anything (the four old faces were still being fetched, render-blocking, on every page)", "%d of %d pages, e.g. %s" % (len(service), len(SITE_ALL), service[:2]))
nopre = [os.path.relpath(p, REPO) for p in SITE_ALL if "/assets/css/design.css" in open(p, encoding="utf-8").read() and 'href="/assets/fonts/archivo-light-latin.woff2" as="font"' not in open(p, encoding="utf-8").read()]
check(not nopre, "every page preloads the face its heading is set in (Archivo light), so the heading does not redraw", "%d pages, e.g. %s" % (len(nopre), nopre[:2]))
vj = json.load(open(os.path.join(REPO, "site", "vercel.json"), encoding="utf-8"))
rules = {h["source"]: {x["key"].lower(): x["value"] for x in h["headers"]} for h in vj.get("headers", [])}
longc = [v.get("cache-control", "") for k, v in rules.items() if "fonts" in k or "img" in k]
check(len(longc) >= 2 and all(re.search(r"max-age=(\d+)", c) and int(re.search(r"max-age=(\d+)", c).group(1)) >= 2592000 for c in longc), "vercel.json tells a browser to keep the fonts and the pictures for at least 30 days", rules)
shortc = [v.get("cache-control", "") for k, v in rules.items() if "css" in k or "js" in k]
check(shortc and all("stale-while-revalidate" in c and "immutable" not in c for c in shortc), "and to keep the stylesheet and script for a short while, refreshing behind the scenes (they change, and their names do not)", rules)
check(len(vj.get("redirects", [])) >= 4 and "buildCommand" in vj, "vercel.json still carries its redirects and its build command")

# 5. the specimen: in a preview build, both languages, and nowhere in production
preview = tempfile.mkdtemp(prefix="design-preview-")
built = subprocess.run([sys.executable, os.path.join(REPO, "website", "_src", "build.py"), "--preview", preview], capture_output=True, text=True)
check(built.returncode == 0, "a preview build succeeds", built.stderr[-400:])
pages = {"en": os.path.join(preview, "design", "specimen", "index.html"), "cy": os.path.join(preview, "cy", "design", "specimen", "index.html")}
for loc, path in pages.items():
    if not os.path.exists(path): check(False, "the %s specimen page is built in a preview" % loc); continue
    h = open(path, encoding="utf-8").read()
    check(('<html lang="%s"' % ("en-GB" if loc == "en" else "cy")) in h and 'name="robots" content="noindex' in h, "%s specimen: right language, noindex" % loc)
    check(h.count('rel="preload"') == 2 and 'href="/assets/fonts/archivo-display.woff2" as="font"' in h and 'href="/assets/fonts/archivo-light-latin.woff2" as="font"' in h, "%s specimen: preloads the two Archivo files a page opens with, and nothing else (the light one since 30 Nov 2026: headings are set in it)" % loc)
    check("/assets/css/design.css" in h and "main.css" not in h and "showcase.css" not in h, "%s specimen: stands on the new stylesheet alone" % loc)
    check("Ŵŷ âêîôû ïë ẁẃẅ ỳý — Gwasanaethau Trin Gwallt a Barbwro" in h, "%s specimen: shows the glyph test string" % loc)
    check(all(v in h for v in TOKENS.values()) and "#574463" not in h, "%s specimen: shows all ten colours, and not the old heather" % loc)
    check(h.count("<h1") == 1 and 'class="display-xl"' in h and h.count('class="btn') >= 6 and 'class="price-row"' in h and 'class="hero' in h, "%s specimen: one h1, the type scale, buttons, a hero and a price row" % loc)
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S); words = len(re.sub(r"<[^>]+>", "", m.group(1)).split()) if m else 99
    check(words <= 7 and m and not re.sub(r"<[^>]+>", "", m.group(1)).isupper(), "%s specimen: the hero heading is %d words, written in sentence case" % (loc, words))
    check(all(re.search(r'\swidth="\d+"', t) and re.search(r'\sheight="\d+"', t) for t in re.findall(r"<img[^>]*>", h)), "%s specimen: every image has a width and a height" % loc)
    check(not re.search(r"<script[^>]*src=\"https?://|<link[^>]*href=\"https?://(?!www\.clwydianacademy)", h), "%s specimen: nothing is loaded from another site" % loc)
feed = json.load(open(os.path.join(REPO, "_data", "salon", "feed.json"), encoding="utf-8"))
first = feed["services"][0]
if os.path.exists(pages["en"]):
    h = open(pages["en"], encoding="utf-8").read()
    check(all(("£%s" % first["levels"][l]["price"]) in h for l in first["levels"] if first["levels"][l]) and first["book"].replace("&", "&amp;") in h, "the price row's figures and Book link are the feed's, not typed (%s)" % first["name"])
    check(open(pages["cy"], encoding="utf-8").read().count("<section") == h.count("<section"), "the Welsh specimen has the same sections as the English")
check(os.path.exists(os.path.join(preview, "assets", "fonts", "archivo-display.woff2")) and os.path.exists(os.path.join(preview, "assets", "css", "design.css")), "the preview carries the fonts and the stylesheet")
# 6. round D2: the shared components page, and the hero's two crops
comp = {"en": os.path.join(preview, "design", "components", "index.html"), "cy": os.path.join(preview, "cy", "design", "components", "index.html")}
cpd_data = json.load(open(os.path.join(REPO, "_data", "cpd-2027.json"), encoding="utf-8"))
for loc, path in comp.items():
    if not os.path.exists(path): check(False, "the %s components page is built in a preview" % loc); continue
    h = open(path, encoding="utf-8").read()
    check('name="robots" content="noindex' in h and '<aside class="sc-preview"' in h and '<span class="sc-legal">' in h, "%s components: noindex, says it is a preview, carries the statutory line" % loc)
    parts = ["site-header", "mega-panel", 'class="hero"', "book-bar", 'class="trust', 'class="tile"', 'class="steps"', 'class="split', "image-band", 'class="matrix"', "matrix-switch", 'class="filters"', 'class="card"', 'class="faq', 'class="ba"', 'class="strip"', 'class="arrival', "site-footer"]
    check(all(p in h for p in parts), "%s components: all ten parts are on the page" % loc, [p for p in parts if p not in h])
    check(h.count("data-course") == len(cpd_data["cohorts"]) and all(("£%s" % c["price"]) in h for c in cpd_data["cohorts"]), "%s components: one card for each of the %d courses in the calendar, at the calendar's price" % (loc, len(cpd_data["cohorts"])))
    check("<iframe" not in h and not re.search(r'<script[^>]*src="https?://', h) and h.count("<script") == 1 and 'src="/assets/js/design.js" defer' in h, "%s components: one script, our own; no embedded map, nothing from a CDN" % loc)
    check("<video" not in h and "hero-pause" in h and "autoplay" not in h, "%s components: no film and nothing that plays by itself — but the hero has its pause button ready" % loc)
    check("&amp;amp;" not in h and "&amp;lt;" not in h, "%s components: nothing is escaped twice" % loc)
    check("hero-4x5" in h and "hero-16x9" in h and 'media="(max-width: 700px)"' in h, "%s components: the hero has a 4:5 crop for a phone and a 16:9 one for a desk" % loc)
    # whole words: "Preview build" in the ribbon is not a review
    check(not re.search(r"\breviews?\b|\bratings?\b|★|\badolygiad", re.sub(r"<[^>]+>", " ", h), re.I),"%s components: no reviews, ratings or counters (left out until they are real)" % loc)
man = json.load(open(os.path.join(DESIGN, "photos", "manifest.json"), encoding="utf-8"))
check(all(abs(w / hh - 16 / 9) < 0.01 for w, hh in man["hero-16x9"]) and all(abs(w / hh - 4 / 5) < 0.01 for w, hh in man["hero-4x5"]), "the hero crops are 16:9 and 4:5 to the pixel")
js = open(os.path.join(DESIGN, "design.js"), encoding="utf-8").read()
check(not re.search(r"https?://|\beval\(|innerHTML|document\.write|setInterval", js), "design.js loads nothing, builds no markup from strings, and runs no timer (nothing can autoplay)")
# since 29 Nov 2026 the salon is ON, so the design system's stylesheet, script and fonts ARE deployed —
# and must be the ones in the repository, byte for byte
import filecmp
check(all(filecmp.cmp(os.path.join(DESIGN, a), os.path.join(REPO, "site", "assets", b), shallow=False) for a, b in (("design.css", "css/design.css"), ("design.js", "js/design.js"), ("fonts/archivo-display.woff2", "fonts/archivo-display.woff2"), ("fonts/inter-text.woff2", "fonts/inter-text.woff2"))), "the deployed stylesheet, script and fonts are the repository's, byte for byte")
shutil.rmtree(preview, ignore_errors=True)
site = os.path.join(REPO, "site")
check(not os.path.exists(os.path.join(site, "design")) and not os.path.exists(os.path.join(site, "cy", "design")) and not os.path.exists(os.path.join(site, "assets", "css", "design-specimen.css")),
      "the specimen and components pages are preview-only: none of them is in the deployed folder")
sitemap = open(os.path.join(site, "sitemap.xml"), encoding="utf-8").read()
check("/design/" not in sitemap, "and the specimen is not in the sitemap")

if "--contrast" in sys.argv: print(json.dumps(measured, indent=1))
print("\n  %d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
