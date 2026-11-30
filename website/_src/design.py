"""design.py — the design system's specimen page (round D1 of the 29 Nov 2026 plan).

One page, English and Welsh, that shows the system and nothing else: the type scale, the ten
colours with their measured contrast, the buttons, a hero and a price row. It is written by a
PREVIEW build only (build.py --preview / --vercel); a production build never calls this, so the
deployed site carries none of it until Mark says "push".

The page stands on website/_design/design.css alone — not main.css, not showcase.css — so what
Mark approves is the new system and not the new system leaning on the old one.
"""
import html, json, os, shutil

import salon

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "_design")
GLYPHS = "Ŵŷ âêîôû ïë ẁẃẅ ỳý — Gwasanaethau Trin Gwallt a Barbwro"
PATHS = {"en": "/design/specimen/", "cy": "/cy/design/specimen/"}
TOKENS = [("ink", "#0B0B0C"), ("paper", "#F5F2EC"), ("white", "#FFFFFF"), ("grey-700", "#4A4A4A"), ("heather", "#2B1A35"), ("heather-tint", "#EDE8F1"),
          ("gold", "#D1A23F"), ("bronze", "#7A5C2E"), ("navy", "#120A17"), ("forest", "#0E2A1C"), ("error", "#B3261E")]
PAIRS = [("white", "heather"), ("heather", "paper"), ("gold", "heather"), ("ink", "heather-tint"), ("ink", "paper"), ("grey-700", "paper"),
         ("white", "navy"), ("gold", "navy"), ("gold", "ink"), ("bronze", "paper"), ("error", "white")]

T = {
 "en": {
  "title": "Design specimen", "skip": "Skip to the specimen", "other": "Cymraeg", "lang_nav": "Language", "ribbon": "Preview · design specimen · not the live site",
  "eyebrow": "Training salon · St Asaph", "h1": "Train here. Be styled here.", "line": "Hair by our learners, checked by a qualified educator, at learner prices.",
  "book": "Book an appointment", "prices": "See prices",
  "hero_note": "The hero: a full-bleed picture, an eyebrow, a heading of seven words or fewer, one line and two buttons. The headline is the plan's default and is Mark's to change.",
  "type_h": "Type", "type_p": "Two typefaces and no third. Archivo for display, heavy and condensed; Inter for everything you read.",
  "xl": "Be styled here", "l": "Prices and time to allow", "h2": "How it works", "h3": "An educator checks every appointment",
  "eb": "Eyebrow and label", "body": "Body text is 19 pixels, the same as the booking pages, with room between the lines. A line holds between sixty and seventy-five characters, so a paragraph reads like a paragraph and not like a column of a newspaper or the width of a screen.",
  "names": {"xl": "Display XL · hero", "l": "Display L · H1", "h2": "H2", "h3": "H3 · sentence case", "eb": "Eyebrow · label", "body": "Body · 19px", "price": "Price · tabular", "btn": "Button"},
  "glyph_h": "Welsh letters", "glyph_p": "Every accented Welsh letter is drawn by the typeface itself, in both faces. If one fell back to another font it would look wrong here first.",
  "colour_h": "Colour", "colour_p": "Ink, paper and white carry the page. Deep heather is the one brand accent. Gold is for dark surfaces only: on a light one it cannot be read.",
  "roles": {"ink": "Text, dark surfaces, salon buttons", "paper": "Page background", "white": "Cards, salon background", "grey-700": "Secondary text", "heather": "The brand accent", "heather-tint": "Tags and panels",
            "gold": "Rules and labels on dark", "bronze": "Gold-family text on light", "navy": "Academy header and footer", "error": "Form errors, with icon and text", "forest": "Draft notices, with white words"},
  "contrast_h": "Contrast, measured", "contrast_region": "Contrast table", "contrast_cap": "Contrast ratio of each pairing the system uses, calculated from the colour values", "on": "on", "pair": "Pairing", "ratio": "Ratio", "use": "Passes",
  "aa": "AA", "aaa": "AAA", "labels": "labels only",
  "buttons_h": "Buttons", "buttons_p": "56 pixels high. One primary action on a screen.",
  "b_salon": "Salon, on light", "b_dark": "Salon, on ink", "b_acad": "Academy, on light", "b_navy": "Academy, on navy",
  "primary": "Book", "secondary": "See the work", "a_primary": "Find a course", "a_secondary": "CPD calendar",
  "price_h": "A price row", "price_p": "Service, each level, and the time to allow. The figures come from the booking system, not from this page.",
  "l2": "Level 2", "l3": "Level 3", "time": "Time to allow", "from": "from", "na": "Not offered", "placeholder": "Placeholder price", "book_this": "Book",
  "band_h": "Barbering", "band_p": "The inverted band: ink, white type, a gold hairline.",
  "hr": lambda m: ("%d hr %d min" % (m // 60, m % 60)) if m % 60 and m >= 60 else ("%d hr" % (m // 60) if m >= 60 else "%d min" % m),
 },
 "cy": {
  "title": "Sbesimen dylunio", "skip": "Neidio i’r sbesimen", "other": "English", "lang_nav": "Iaith", "ribbon": "Rhagolwg · sbesimen dylunio · nid y wefan fyw",
  "eyebrow": "Salon hyfforddi · Llanelwy", "h1": "Hyfforddwch yma. Cewch eich steilio yma.", "line": "Gwallt gan ein dysgwyr, wedi’i wirio gan addysgwr cymwysedig, am brisiau dysgwyr.",
  "book": "Archebu apwyntiad", "prices": "Gweld y prisiau",
  "hero_note": "Yr arwr: llun lled llawn, label, pennawd o saith gair neu lai, un llinell a dau fotwm. Pennawd diofyn y cynllun yw hwn; Mark sy’n penderfynu arno.",
  "type_h": "Teip", "type_p": "Dau deip a dim trydydd. Archivo ar gyfer penawdau, yn drwm ac yn gul; Inter ar gyfer popeth a ddarllenwch.",
  "xl": "Cewch eich steilio yma", "l": "Prisiau a faint o amser i’w ganiatáu", "h2": "Sut mae’n gweithio", "h3": "Mae addysgwr yn gwirio pob apwyntiad",
  "eb": "Label ac is-bennawd", "body": "Mae testun y corff yn 19 picsel, yr un fath â’r tudalennau archebu, gyda lle rhwng y llinellau. Mae llinell yn dal rhwng chwe deg a saith deg pump o nodau, fel bod paragraff yn darllen fel paragraff ac nid fel colofn papur newydd na lled sgrin.",
  "names": {"xl": "Arddangos XL · arwr", "l": "Arddangos L · H1", "h2": "H2", "h3": "H3 · llythrennau arferol", "eb": "Label", "body": "Corff · 19px", "price": "Pris · rhifau tabl", "btn": "Botwm"},
  "glyph_h": "Llythrennau Cymraeg", "glyph_p": "Mae pob llythyren Gymraeg ag acen yn cael ei lluniadu gan y teip ei hun, yn y ddau deip. Pe bai un yn disgyn yn ôl i ffont arall, yma y byddai’n edrych o’i le gyntaf.",
  "colour_h": "Lliw", "colour_p": "Inc, papur a gwyn sy’n cario’r dudalen. Grug dwfn yw unig acen y brand. Mae aur ar gyfer arwynebau tywyll yn unig: ar un golau ni ellir ei ddarllen.",
  "roles": {"ink": "Testun, arwynebau tywyll, botymau’r salon", "paper": "Cefndir y dudalen", "white": "Cardiau, cefndir y salon", "grey-700": "Testun eilaidd", "heather": "Acen y brand", "heather-tint": "Tagiau a phaneli",
            "gold": "Llinellau a labeli ar dywyll", "bronze": "Testun lliw aur ar olau", "navy": "Pennyn a throedyn yr academi", "error": "Gwallau ffurflen, gydag eicon a thestun", "forest": "Hysbysiadau drafft, gyda geiriau gwyn"},
  "contrast_h": "Cyferbyniad, wedi’i fesur", "contrast_region": "Tabl cyferbyniad", "contrast_cap": "Cymhareb cyferbyniad pob pâr y mae’r system yn ei ddefnyddio, wedi’i chyfrifo o werthoedd y lliwiau", "on": "ar", "pair": "Pâr", "ratio": "Cymhareb", "use": "Yn pasio",
  "aa": "AA", "aaa": "AAA", "labels": "labeli yn unig",
  "buttons_h": "Botymau", "buttons_p": "56 picsel o uchder. Un prif weithred ar sgrin.",
  "b_salon": "Salon, ar olau", "b_dark": "Salon, ar inc", "b_acad": "Academi, ar olau", "b_navy": "Academi, ar las tywyll",
  "primary": "Archebu", "secondary": "Gweld y gwaith", "a_primary": "Dod o hyd i gwrs", "a_secondary": "Calendr DPP",
  "price_h": "Rhes brisiau", "price_p": "Y gwasanaeth, pob lefel, a faint o amser i’w ganiatáu. Daw’r ffigurau o’r system archebu, nid o’r dudalen hon.",
  "l2": "Lefel 2", "l3": "Lefel 3", "time": "Amser i’w ganiatáu", "from": "o", "na": "Heb ei gynnig", "placeholder": "Pris dros dro", "book_this": "Archebu",
  "band_h": "Barbwr", "band_p": "Y band gwrthdro: inc, teip gwyn, llinell aur fain.",
  "hr": lambda m: ("%d awr %d mun" % (m // 60, m % 60)) if m % 60 and m >= 60 else ("%d awr" % (m // 60) if m >= 60 else "%d mun" % m),
 },
}

def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(fg, bg):
    v = dict(TOKENS); a, b = sorted((_lum(v[fg]), _lum(v[bg])), reverse=True)
    return (a + 0.05) / (b + 0.05)

def copy_assets(out):
    for sub, dst in (("fonts", "assets/fonts"),):
        os.makedirs(os.path.join(out, dst), exist_ok=True)
        for name in sorted(os.listdir(os.path.join(ASSETS, sub))):
            shutil.copyfile(os.path.join(ASSETS, sub, name), os.path.join(out, dst, name))
    for name, dst in (("design.css", "assets/css"), ("design.js", "assets/js")):
        if os.path.exists(os.path.join(ASSETS, name)):
            os.makedirs(os.path.join(out, dst), exist_ok=True)
            shutil.copyfile(os.path.join(ASSETS, name), os.path.join(out, dst, name))

def copy_photos(out):
    """The hero's 16:9 and 4:5 crops."""
    target = os.path.join(out, "assets", "img", "design"); os.makedirs(target, exist_ok=True)
    for name in sorted(os.listdir(os.path.join(ASSETS, "photos"))):
        if name != "manifest.json":
            shutil.copyfile(os.path.join(ASSETS, "photos", name), os.path.join(target, name))

def _picture(stem, alt, sizes, manifest):
    dims = manifest[stem]; base = "/assets/img/photos/" + stem
    srcset = lambda ext: ", ".join("%s-%d.%s %dw" % (base, w, ext, w) for w, _h in dims)
    w, h = dims[0]
    return ('<source type="image/webp" srcset="%s" sizes="%s">' % (srcset("webp"), sizes), '<img src="%s-%d.jpg" srcset="%s" sizes="%s" width="%d" height="%d" alt="%s" loading="eager" fetchpriority="high" decoding="async">' % (base, w, srcset("jpg"), sizes, w, h, html.escape(alt)))

def page(loc, manifest, photo_alt, ribbon="", legal=""):
    t = T[loc]; e = html.escape
    lang = "en-GB" if loc == "en" else "cy"
    other = "cy" if loc == "en" else "en"
    f = salon.feed(); s = f["services"][0]
    # the service's Welsh name is in _data/salon/policy.json (the feed holds figures, not translations)
    names = {x["id"]: x["name"] for x in json.load(open(salon.DATA_PATH, encoding="utf-8"))["services"]}
    name = names.get(s["id"], {}).get(loc) or s["name"]
    def cell(level, label):
        fig = s["levels"].get(level)
        if not fig: return '<div class="cell"><span class="label">%s</span><span class="secondary">%s</span></div>' % (label, t["na"])
        return '<div class="cell"><span class="label">%s</span><span class="price">%s£%s</span></div>' % (label, (t["from"] + " ") if fig.get("from") else "", fig["price"])
    longest = max(v["minutes"] for v in s["levels"].values() if v)
    book = e(s["book"] + ("&lang=cy" if loc == "cy" else ""))
    wide = _picture("showcase-hero", photo_alt, "100vw", manifest)
    tall = _picture("showcase-hero-portrait", photo_alt, "100vw", manifest)
    swatches = "".join('<li class="swatch"><span class="chip" style="background:%s"></span><strong>--%s</strong><code>%s</code><span class="secondary">%s</span></li>' % (v, n, v, e(t["roles"][n])) for n, v in TOKENS)
    def grade(fg, bg):
        r = contrast(fg, bg)
        if fg == "gold": return "%s — %s" % (t["aa"], t["labels"])
        return t["aaa"] if r >= 7 else t["aa"] if r >= 4.5 else "—"
    rows = "".join('<tr><th scope="row"><span class="pair" style="background:%s;color:%s">Aa</span> --%s %s --%s</th><td class="num">%.1f:1</td><td>%s</td></tr>' % (dict(TOKENS)[bg], dict(TOKENS)[fg], fg, t["on"], bg, contrast(fg, bg), grade(fg, bg)) for fg, bg in PAIRS)
    spec = lambda key, inner: '<div class="spec"><p class="spec-name">%s</p>%s</div>' % (t["names"][key], inner)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])} — Clwydian Academy</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#2B1A35">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" hreflang="{"cy" if loc == "en" else "en-GB"}" href="{PATHS[other]}">
<link rel="preload" href="/assets/fonts/archivo-light-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/design.css">
<link rel="stylesheet" href="/assets/css/design-specimen.css">
</head>
<body class="ds ds--salon">
<a class="skip" href="#main">{e(t["skip"])}</a>
{ribbon}
<div class="ribbon"><span>{e(t["ribbon"])}</span> · <nav class="site-nav" aria-label="{e(t["lang_nav"])}"><a class="lang-switch" href="{PATHS[other]}" lang="{"cy" if loc == "en" else "en"}" hreflang="{"cy" if loc == "en" else "en-GB"}">{e(t["other"])}</a></nav></div>
<main id="main">
<section class="hero" aria-labelledby="hero-h">
  <picture class="hero-media"><source media="(max-width: 700px)" type="image/webp" srcset="{tall[0].split('srcset="')[1].split('"')[0]}" sizes="100vw">{wide[0]}{wide[1]}</picture>
  <div class="wrap hero-body">
    <p class="eyebrow">{e(t["eyebrow"])}</p>
    <h1 class="display-xl" id="hero-h">{e(t["h1"])}</h1>
    <p class="hero-line">{e(t["line"])}</p>
    <div class="btn-row on-dark-row"><a class="btn btn--hero" href="{book}">{e(t["book"])}</a><a class="btn btn--secondary btn--hero-2" href="#price">{e(t["prices"])}</a></div>
  </div>
</section>
<section class="section" aria-labelledby="type-h"><div class="wrap">
  <p class="secondary note">{e(t["hero_note"])}</p>
  <p class="eyebrow">01</p><h2 id="type-h">{e(t["type_h"])}</h2><p class="lede">{e(t["type_p"])}</p>
  {spec("xl", '<p class="display-xl">%s</p>' % e(t["xl"]))}
  {spec("l", '<p class="display-l">%s</p>' % e(t["l"]))}
  {spec("h2", '<p class="h2">%s</p>' % e(t["h2"]))}
  {spec("h3", '<p class="h3">%s</p>' % e(t["h3"]))}
  {spec("eb", '<p class="eyebrow">%s</p>' % e(t["eb"]))}
  {spec("body", '<p>%s</p>' % e(t["body"]))}
  {spec("price", '<p class="price">£26.00 &nbsp; £118.50 &nbsp; £7.00</p>')}
</div></section>
<section class="section tint" aria-labelledby="glyph-h"><div class="wrap">
  <p class="eyebrow">02</p><h2 id="glyph-h">{e(t["glyph_h"])}</h2><p class="lede">{e(t["glyph_p"])}</p>
  <p class="glyphs glyphs--display" lang="cy" data-glyph-test="Archivo">{GLYPHS}</p>
  <p class="glyphs glyphs--text" lang="cy" data-glyph-test="Inter">{GLYPHS}</p>
</div></section>
<section class="section" aria-labelledby="colour-h"><div class="wrap">
  <p class="eyebrow">03</p><h2 id="colour-h">{e(t["colour_h"])}</h2><p class="lede">{e(t["colour_p"])}</p>
  <ul class="swatches">{swatches}</ul>
  <h3 id="contrast-h">{e(t["contrast_h"])}</h3>
  <div class="scroll" tabindex="0" role="region" aria-label="{e(t["contrast_region"])}"><table class="contrast"><caption class="visually-hidden">{e(t["contrast_cap"])}</caption>
  <thead><tr><th scope="col">{e(t["pair"])}</th><th scope="col" class="num">{e(t["ratio"])}</th><th scope="col">{e(t["use"])}</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
<section class="section" aria-labelledby="buttons-h"><div class="wrap">
  <p class="eyebrow">04</p><h2 id="buttons-h">{e(t["buttons_h"])}</h2><p class="lede">{e(t["buttons_p"])}</p>
  <div class="button-grid">
    <div class="panel"><p class="spec-name">{e(t["b_salon"])}</p><div class="btn-row"><a class="btn" href="{book}">{e(t["primary"])}</a><a class="btn btn--secondary" href="#type-h">{e(t["secondary"])}</a></div></div>
    <div class="panel on-dark"><p class="spec-name">{e(t["b_dark"])}</p><div class="btn-row"><a class="btn" href="{book}">{e(t["primary"])}</a><a class="btn btn--secondary" href="#type-h">{e(t["secondary"])}</a></div></div>
    <div class="panel ds--academy paper"><p class="spec-name">{e(t["b_acad"])}</p><div class="btn-row"><a class="btn" href="#colour-h">{e(t["a_primary"])}</a><a class="btn btn--secondary" href="#colour-h">{e(t["a_secondary"])}</a></div></div>
    <div class="panel ds--academy on-navy"><p class="spec-name">{e(t["b_navy"])}</p><div class="btn-row"><a class="btn" href="#colour-h">{e(t["a_primary"])}</a></div></div>
  </div>
</div></section>
<section class="section" id="price" aria-labelledby="price-h"><div class="wrap">
  <p class="eyebrow">05</p><h2 id="price-h">{e(t["price_h"])}</h2><p class="lede">{e(t["price_p"])}</p>
  <div class="price-row"><div class="service"><a href="{book}">{e(name)}</a> <span class="placeholder-mark">{e(t["placeholder"])}</span></div>{cell("l2", t["l2"])}{cell("l3", t["l3"])}<div class="cell"><span class="label">{e(t["time"])}</span><span class="time">{t["hr"](longest)}</span></div></div>
</div></section>
<section class="section on-dark" aria-labelledby="band-h"><div class="wrap">
  <hr class="rule-gold"><p class="eyebrow band-eyebrow">06</p><h2 id="band-h">{e(t["band_h"])}</h2><p class="lede">{e(t["band_p"])}</p>
  <div class="btn-row"><a class="btn" href="{book}">{e(t["primary"])}</a></div>
</div></section>
</main>
<footer class="specimen-footer on-navy"><div class="wrap"><p><span class="sc-legal">{legal}</span></p></div></footer>
</body>
</html>
'''

def build(out, write, manifest, photo_alt, ribbon, legal):
    """Write the specimen pages and their assets into a PREVIEW build. `ribbon` is the build's own
    "this is a preview" strip and `legal` its statutory trading line per language: every page a
    preview serves carries both, and this one is no exception."""
    copy_assets(out)
    shutil.copyfile(os.path.join(ASSETS, "design-specimen.css"), os.path.join(out, "assets", "css", "design-specimen.css"))
    for loc, path in PATHS.items():
        write(path.strip("/") + "/index.html", page(loc, manifest, photo_alt[loc], ribbon, legal[loc]))
        print("built", path.strip("/") + "/index.html", "(design specimen, preview only)")
    # round D2: the shared components, on one page, and the hero's two crops
    import design_components
    copy_photos(out)
    for loc, path in design_components.PATHS.items():
        write(path.strip("/") + "/index.html", design_components.page(loc, ribbon, legal[loc]))
        print("built", path.strip("/") + "/index.html", "(shared components, preview only)")
