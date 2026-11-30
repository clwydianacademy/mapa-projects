"""design_components.py — the shared components, on one page (round D2 of the 29 Nov 2026 plan).

The ten components of the plan's section 4, built once for both sites, shown working on a page
that a PREVIEW build writes at /design/components/ and /cy/design/components/. No real page uses
them yet (that is D3 to D5); this is where they are checked — by keyboard, with reduced motion,
and with JavaScript off — before a page depends on them.

Nothing on it is typed that the site holds as data: prices and times come from the booking
system's feed, courses and dates from _data/cpd-2027.json, photographs and their descriptions
from the 19 Nov set. Facts nobody has confirmed (parking, access, the map) are marked [TBC].
"""
import html
import json
import os

import cpd
import salon
import showcase

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "_design")
PATHS = {"en": "/design/components/", "cy": "/cy/design/components/"}

T = {
 "en": {
  "title": "Shared components", "skip": "Skip to the components", "other": "Cymraeg", "specimen": "Design specimen",
  "brand_small": "Training salon", "menu": "Menu", "book": "Book", "book_long": "Book an appointment",
  "nav": [("salon", "Salon"), ("academy", "Courses"), ("work", "Learner work"), ("visit", "Visit")],
  "mega": {"salon": [("Services", "Cuts, colour and treatments", "salon-cut-01", "#matrix"), ("Barbering", "Cuts, fades and beards", "salon-gents-01", "#band"), ("How it works", "Learners, checked by an educator", "salon-colour-01", "#steps"), ("Be a model", "Hair for assessments", "salon-waves-01", "#tiles")]},
  "eyebrow": "Training salon · St Asaph", "h1": "Shared components", "line": "Ten parts, built once, for the salon and the academy.", "see": "See the parts",
  "play": "Play film", "pause": "Pause film",
  "s_header": ("01–04", "Header, menu, hero, Book bar", "The header above is transparent over the picture and turns solid when you scroll. “Salon” opens a menu of picture tiles: it closes on Esc and on a click outside. On a phone the nav is one menu, and a Book bar comes up from the foot of the screen once the picture has gone. The hero takes a 16:9 picture on a wide screen and a 4:5 one on a phone, and has room for a muted film later."),
  "s_trust": ("05", "Trust strip, tiles, steps, split row, image band"),
  "trust": ["Supervised by qualified educators", "Learner prices", "Adults aged 18 and over", "Free parking [TBC]"],
  "tiles": [("Cut and blow-dry", "cut-blow-dry", "salon-cut-02"), ("Colour", "full-head-colour", "salon-colour-03"), ("Balayage", "balayage", "salon-blonde-01"), ("Gents cut", "gents-cut", "salon-gents-02")],
  "from": "from", "steps_h": "How it works",
  "steps": [("Choose a service and a level", "Level 2 or Level 3. The price and the time to allow are shown before you book."), ("Allow the time", "A learner takes longer than a qualified stylist. That is the point of a training salon."), ("An educator checks the work", "Every appointment starts with a consultation and ends with a check.")],
  "split_h": "A working salon, built for training", "split_p": "Every chair is a place to learn and a place to be looked after. You are a client, not a practice head.", "split_a": "How it works",
  "band_eyebrow": "Barbering", "band_h": "Cuts, fades and beards", "band_a": "See barbering",
  "s_matrix": ("06", "Price matrix", "A table on a wide screen. On a phone, one card a service with a Level 2 / Level 3 switch — two radio buttons, so it works with JavaScript off. Every figure is the booking system’s."),
  "matrix_cap": "Cutting and styling: price at each level and time to allow", "service": "Service", "l2": "Level 2", "l3": "Level 3", "time": "Time to allow", "na": "Not offered", "placeholder": "Placeholder prices, until Mark signs them off.", "show": "Show prices for",
  "s_courses": ("07", "Course cards and filters", "The academy’s card, on real courses from the 2027 calendar. With JavaScript off there are no filters and every course is listed. With it on, the chips narrow the list, the number left is announced, and the choice is kept in the address so it can be shared."),
  "f_level": "Level", "f_day": "Day", "f_length": "Length", "f_price": "Price", "level_n": "Level {n}", "len_short": "1 day", "len_mid": "5 to 6 days", "len_long": "8 days or more", "p_low": "Under £450", "p_mid": "£450 to £650", "p_high": "Over £650",
  "count_one": "Showing {n} course of {total}", "count_many": "Showing {n} courses of {total}", "clear": "Clear filters", "none": "No course matches all of those. Clear a filter to see more.",
  "c_length": "Length", "c_next": "Starts", "c_price": "Price", "days": lambda n: "1 day" if n == 1 else "%d days" % n, "tag": "CPD · Level {n}", "seats": "{n} places in each group",
  "s_faq": ("08", "FAQ, before and after, a strip you scroll"),
  "faq": [("Who does my hair?", "A learner working towards a Level 2 or Level 3 qualification, supervised by a qualified educator who checks the work before you leave."), ("Why does it take longer?", "Learners work carefully and are checked at each stage. The time shown when you book is the time to allow."), ("Do I need an allergy alert test?", "For colour, yes: at least 48 hours before your appointment.")],
  "ba_h": "Before and after", "before": "Before", "after": "After", "ba_range": "How much of the after picture is shown", "ba_value": "{n} per cent before, the rest after", "ba_note": "The two pictures are stand-ins from the approved set, not one client’s before and after.",
  "strip_h": "Learner work", "strip_note": "Scroll sideways. Nothing moves by itself.",
  "s_arrival": ("09", "Arrival block"), "arr_h": "Find the salon",
  "arrival": [("pin", "Address", "St Asaph Business Park, St Asaph, Denbighshire. [TBC: unit and postcode]"), ("clock", "Sessions", None), ("car", "Parking", "[TBC] Free parking at the door."), ("door", "Access", "[TBC] Step-free entrance and an accessible toilet."), ("road", "By road", "[TBC] Two minutes from the A55, junction 26.")],
  "map": "Open the map", "map_alt": "A drawn map: the A55, junction 26 and St Asaph Business Park. Not to scale; a real map image follows.",
  "s_footer": ("10", "Footer"), "f_salon": "The salon", "f_academy": "The academy", "f_visit": "Visit and contact",
  "f_links": {"salon": ["Services and prices", "Barbering", "How it works", "Be a model", "Policies"], "academy": ["Courses", "CPD calendar", "Apprenticeships", "For salon owners"], "visit": ["Find the salon", "Contact"]},
  "to": "to", "closed_out": "Term time only.",
 },
 "cy": {
  "title": "Cydrannau a rennir", "skip": "Neidio i’r cydrannau", "other": "English", "specimen": "Sbesimen dylunio",
  "brand_small": "Salon hyfforddi", "menu": "Dewislen", "book": "Archebu", "book_long": "Archebu apwyntiad",
  "nav": [("salon", "Salon"), ("academy", "Cyrsiau"), ("work", "Gwaith dysgwyr"), ("visit", "Ymweld")],
  "mega": {"salon": [("Gwasanaethau", "Torri, lliwio a thriniaethau", "salon-cut-01", "#matrix"), ("Barbwr", "Torri, pylu a barfau", "salon-gents-01", "#band"), ("Sut mae’n gweithio", "Dysgwyr, wedi’u gwirio gan addysgwr", "salon-colour-01", "#steps"), ("Bod yn fodel", "Gwallt ar gyfer asesiadau", "salon-waves-01", "#tiles")]},
  "eyebrow": "Salon hyfforddi · Llanelwy", "h1": "Cydrannau a rennir", "line": "Deg rhan, wedi’u hadeiladu unwaith, ar gyfer y salon a’r academi.", "see": "Gweld y rhannau",
  "play": "Chwarae’r ffilm", "pause": "Oedi’r ffilm",
  "s_header": ("01–04", "Pennyn, dewislen, arwr, bar Archebu", "Mae’r pennyn uchod yn dryloyw dros y llun ac yn troi’n solet wrth i chi sgrolio. Mae “Salon” yn agor dewislen o deils llun: mae’n cau gydag Esc a gyda chlic y tu allan. Ar ffôn un ddewislen yw’r llywio, a daw bar Archebu i fyny o waelod y sgrin unwaith y bydd y llun wedi mynd. Mae’r arwr yn cymryd llun 16:9 ar sgrin lydan ac un 4:5 ar ffôn, ac mae lle i ffilm ddistaw yn nes ymlaen."),
  "s_trust": ("05", "Stribed ymddiriedaeth, teils, camau, rhes hollt, band llun"),
  "trust": ["Dan oruchwyliaeth addysgwyr cymwysedig", "Prisiau dysgwyr", "Oedolion 18 oed a throsodd", "Parcio am ddim [TBC]"],
  "tiles": [("Torri a chwythsychu", "cut-blow-dry", "salon-cut-02"), ("Lliw", "full-head-colour", "salon-colour-03"), ("Balayage", "balayage", "salon-blonde-01"), ("Toriad dynion", "gents-cut", "salon-gents-02")],
  "from": "o", "steps_h": "Sut mae’n gweithio",
  "steps": [("Dewiswch wasanaeth a lefel", "Lefel 2 neu Lefel 3. Dangosir y pris a’r amser i’w ganiatáu cyn i chi archebu."), ("Caniatewch yr amser", "Mae dysgwr yn cymryd mwy o amser na steilydd cymwysedig. Dyna bwrpas salon hyfforddi."), ("Mae addysgwr yn gwirio’r gwaith", "Mae pob apwyntiad yn dechrau gydag ymgynghoriad ac yn gorffen gyda gwiriad.")],
  "split_h": "Salon sy’n gweithio, wedi’i adeiladu i hyfforddi", "split_p": "Mae pob cadair yn lle i ddysgu ac yn lle i gael gofal. Cleient ydych chi, nid pen ymarfer.", "split_a": "Sut mae’n gweithio",
  "band_eyebrow": "Barbwr", "band_h": "Torri, pylu a barfau", "band_a": "Gweld y barbwr",
  "s_matrix": ("06", "Matrics prisiau", "Tabl ar sgrin lydan. Ar ffôn, un cerdyn i bob gwasanaeth gyda switsh Lefel 2 / Lefel 3 — dau fotwm radio, felly mae’n gweithio heb JavaScript. Ffigurau’r system archebu yw pob un."),
  "matrix_cap": "Torri a steilio: y pris ar bob lefel a’r amser i’w ganiatáu", "service": "Gwasanaeth", "l2": "Lefel 2", "l3": "Lefel 3", "time": "Amser i’w ganiatáu", "na": "Heb ei gynnig", "placeholder": "Prisiau dros dro, nes i Mark eu cymeradwyo.", "show": "Dangos prisiau ar gyfer",
  "s_courses": ("07", "Cardiau cwrs a hidlwyr", "Cerdyn yr academi, ar gyrsiau go iawn o galendr 2027. Heb JavaScript nid oes hidlwyr ac mae pob cwrs wedi’i restru. Gydag ef, mae’r sglodion yn culhau’r rhestr, cyhoeddir y nifer sydd ar ôl, a chedwir y dewis yn y cyfeiriad er mwyn ei rannu."),
  "f_level": "Lefel", "f_day": "Diwrnod", "f_length": "Hyd", "f_price": "Pris", "level_n": "Lefel {n}", "len_short": "1 diwrnod", "len_mid": "5 i 6 diwrnod", "len_long": "8 diwrnod neu fwy", "p_low": "Dan £450", "p_mid": "£450 i £650", "p_high": "Dros £650",
  "count_one": "Yn dangos {n} cwrs o {total}", "count_many": "Yn dangos {n} cwrs o {total}", "clear": "Clirio’r hidlwyr", "none": "Nid oes cwrs yn cyfateb i’r rheini i gyd. Cliriwch hidlydd i weld mwy.",
  "c_length": "Hyd", "c_next": "Yn dechrau", "c_price": "Pris", "days": lambda n: "1 diwrnod" if n == 1 else "%d diwrnod" % n, "tag": "DPP · Lefel {n}", "seats": "{n} lle ym mhob grŵp",
  "s_faq": ("08", "Cwestiynau, cyn ac ar ôl, stribed i’w sgrolio"),
  "faq": [("Pwy sy’n gwneud fy ngwallt?", "Dysgwr sy’n gweithio tuag at gymhwyster Lefel 2 neu Lefel 3, dan oruchwyliaeth addysgwr cymwysedig sy’n gwirio’r gwaith cyn i chi adael."), ("Pam mae’n cymryd mwy o amser?", "Mae dysgwyr yn gweithio’n ofalus ac yn cael eu gwirio ar bob cam. Yr amser a ddangosir wrth archebu yw’r amser i’w ganiatáu."), ("A oes angen prawf rhybudd alergedd arnaf?", "Ar gyfer lliw, oes: o leiaf 48 awr cyn eich apwyntiad.")],
  "ba_h": "Cyn ac ar ôl", "before": "Cyn", "after": "Ar ôl", "ba_range": "Faint o’r llun ar ôl sy’n cael ei ddangos", "ba_value": "{n} y cant cyn, y gweddill ar ôl", "ba_note": "Lluniau dros dro o’r set a gymeradwywyd yw’r ddau, nid cyn ac ar ôl un cleient.",
  "strip_h": "Gwaith dysgwyr", "strip_note": "Sgroliwch i’r ochr. Nid oes dim yn symud ar ei ben ei hun.",
  "s_arrival": ("09", "Bloc cyrraedd"), "arr_h": "Dod o hyd i’r salon",
  "arrival": [("pin", "Cyfeiriad", "Parc Busnes Llanelwy, Llanelwy, Sir Ddinbych. [TBC: uned a chod post]"), ("clock", "Sesiynau", None), ("car", "Parcio", "[TBC] Parcio am ddim wrth y drws."), ("door", "Mynediad", "[TBC] Mynedfa heb risiau a thoiled hygyrch."), ("road", "Ar y ffordd", "[TBC] Dau funud o’r A55, cyffordd 26.")],
  "map": "Agor y map", "map_alt": "Map wedi’i luniadu: yr A55, cyffordd 26 a Pharc Busnes Llanelwy. Nid yw wrth raddfa; daw delwedd map go iawn.",
  "s_footer": ("10", "Troedyn"), "f_salon": "Y salon", "f_academy": "Yr academi", "f_visit": "Ymweld a chysylltu",
  "f_links": {"salon": ["Gwasanaethau a phrisiau", "Barbwr", "Sut mae’n gweithio", "Bod yn fodel", "Polisïau"], "academy": ["Cyrsiau", "Calendr DPP", "Prentisiaethau", "I berchnogion salon"], "visit": ["Dod o hyd i’r salon", "Cysylltu"]},
  "to": "tan", "closed_out": "Yn ystod y tymor yn unig.",
 },
}

DAYS_CY = {"Monday": "Dydd Llun", "Tuesday": "Dydd Mawrth", "Wednesday": "Dydd Mercher", "Thursday": "Dydd Iau", "Friday": "Dydd Gwener", "Saturday": "Dydd Sadwrn", "Sunday": "Dydd Sul"}
ICONS = {
 "pin": '<path d="M16 29s9-8.2 9-15a9 9 0 0 0-18 0c0 6.800 9 15 9 15z"/><circle cx="16" cy="14" r="3"/>',
 "clock": '<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 3"/>',
 "car": '<path d="M5 20v-5l3-7h16l3 7v5M5 20h22M5 20v4h4v-4M23 20v4h4v-4"/><circle cx="10" cy="16" r="1"/><circle cx="22" cy="16" r="1"/>',
 "door": '<path d="M9 28V5h14v23M5 28h22"/><circle cx="19" cy="17" r="1"/>',
 "road": '<path d="M11 4 6 28M21 4l5 24M16 6v4M16 14v4M16 22v4"/>',
 "check": '<path d="M5 17l7 7L27 8"/>', "tag": '<path d="M4 4h12l12 12-12 12L4 16z"/><circle cx="10" cy="10" r="2"/>', "person": '<circle cx="16" cy="10" r="5"/><path d="M6 28c0-6 4-9 10-9s10 3 10 9"/>',
}
icon = lambda name: '<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false">%s</svg>' % ICONS[name]
ARROW = '<svg class="arrow" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><path d="M8 20h24M22 10l10 10-10 10"/></svg>'


def manifest():
    return json.load(open(os.path.join(ASSETS, "photos", "manifest.json"), encoding="utf-8"))


def hero_picture(alt):
    """The hero's two crops: 4:5 on a phone, 16:9 on anything wider. One <img>, sized."""
    m = manifest(); base = "/assets/img/design/"
    src = lambda stem, ext: ", ".join("%s%s-%d.%s %dw" % (base, stem, w, ext, w) for w, _h in m[stem])
    w, h = m["hero-16x9"][0]
    return ('<picture class="hero-media">'
            '<source media="(max-width: 700px)" type="image/webp" srcset="%s" sizes="100vw">'
            '<source media="(max-width: 700px)" srcset="%s" sizes="100vw">'
            '<source type="image/webp" srcset="%s" sizes="100vw">'
            '<img src="%shero-16x9-%d.jpg" srcset="%s" sizes="100vw" width="%d" height="%d" alt="%s" loading="eager" fetchpriority="high" decoding="async">'
            '</picture>') % (src("hero-4x5", "webp"), src("hero-4x5", "jpg"), src("hero-16x9", "webp"), base, w, src("hero-16x9", "jpg"), w, h, html.escape(alt))


def hours(m, loc):
    h, mins = divmod(m, 60)
    hr, mn = ("hr", "min") if loc == "en" else ("awr", "mun")
    return ("%d %s %d %s" % (h, hr, mins, mn)) if h and mins else ("%d %s" % (h, hr) if h else "%d %s" % (mins, mn))


def page(loc, ribbon, legal):
    t = T[loc]; e = html.escape
    lang = "en-GB" if loc == "en" else "cy"; other = "cy" if loc == "en" else "en"
    feed = salon.feed()
    names = {x["id"]: x["name"] for x in json.load(open(salon.DATA_PATH, encoding="utf-8"))["services"]}
    name = lambda s: names.get(s["id"], {}).get(loc) or s["name"]
    by_id = {s["id"]: s for s in feed["services"]}
    book = lambda s: e(s["book"] + ("&lang=cy" if loc == "cy" else ""))
    book_home = e(feed["book"] + ("?lang=cy" if loc == "cy" else ""))
    pic = lambda stem, sizes: showcase.picture(stem, loc, sizes)

    # ---- header + mega menu ----
    def nav(inside_toggle):
        items = []
        for key, label in t["nav"]:
            if key in t["mega"]:
                tiles = "".join('<li class="mega-tile"><a href="%s">%s<span class="label">%s</span><span class="tagline">%s</span></a></li>' % (href, pic(stem, "(max-width: 1000px) 64px, 25vw"), e(lab), e(tag)) for lab, tag, stem, href in t["mega"][key])
                items.append('<li><details class="mega"><summary>%s</summary><div class="mega-panel"><div class="wrap"><ul class="mega-tiles">%s</ul></div></div></details></li>' % (e(label), tiles))
            else:
                items.append('<li><a class="nav-link" href="#%s">%s</a></li>' % ({"academy": "courses", "work": "strip", "visit": "arrival"}[key], e(label)))
        items.append('<li><a class="lang-switch" href="%s" lang="%s" hreflang="%s">%s</a></li>' % (PATHS[other], other, "cy" if other == "cy" else "en-GB", e(t["other"])))
        return '<nav class="site-nav" aria-label="%s"><ul>%s</ul></nav>' % ("Main" if loc == "en" else "Prif", "".join(items))
    header = f'''<header class="site-header site-header--over-hero"><div class="wrap"><div class="bar">
  <a class="brand" href="{PATHS[loc]}"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>{e(t["brand_small"])}</small></span></a>
  {nav(False)}
  <details class="nav-toggle"><summary>{e(t["menu"])}</summary>{nav(True)}</details>
  <a class="btn btn--book" href="{book_home}">{e(t["book"])}</a>
</div></div></header>'''

    # ---- 5 ----
    trust = "".join("<li>%s<span>%s</span></li>" % (icon(i), e(x).replace("[TBC]", '<span class="tbc">[TBC]</span>')) for i, x in zip(("person", "tag", "check", "car"), t["trust"]))
    def tile(label, sid, stem):
        s = by_id[sid]; low = min(v["price"] for v in s["levels"].values() if v)
        return '<li class="tile"><a href="%s">%s<span class="tile-body"><span class="tile-name">%s</span><span class="tile-from">%s £%s</span>%s</span></a></li>' % (book(s), pic(stem, "(max-width: 1000px) 50vw, 25vw"), e(label), t["from"], low, ARROW)
    tiles = "".join(tile(*x) for x in t["tiles"])
    steps = "".join("<li><h3>%s</h3><p>%s</p></li>" % (e(a), e(b)) for a, b in t["steps"])

    # ---- 6: the matrix, from the feed ----
    group = feed["services"][0]["group"]
    def fig(s, level):
        f = s["levels"].get(level)
        return ('<td class="num" data-level="%s" data-label="%s"><span class="price">%s£%s</span></td>' % (level, t[level], (t["from"] + " ") if f.get("from") else "", f["price"])) if f else '<td class="num secondary" data-level="%s" data-label="%s">%s</td>' % (level, t[level], t["na"])
    rows = "".join('<tr><th scope="row"><a href="%s">%s</a></th>%s%s<td class="num" data-label="%s">%s</td><td class="book-cell"><a href="%s">%s<span class="visually-hidden">: %s</span></a></td></tr>'
                   % (book(s), e(name(s)), fig(s, "l2"), fig(s, "l3"), t["time"], hours(max(v["minutes"] for v in s["levels"].values() if v), loc), book(s), e(t["book"]), e(name(s)))
                   for s in feed["services"] if s["group"] == group)

    # ---- 7: course cards, from the CPD calendar ----
    data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}
    def band(days): return "short" if days <= 1 else "mid" if days <= 6 else "long"
    def price_band(p): return "low" if p < 450 else "mid" if p <= 650 else "high"
    cards = []
    for c in data["cohorts"]:
        day = strands[c["strand"]]["weekday"]
        cards.append('<li class="card" data-course data-level="%s" data-day="%s" data-length="%s" data-price="%s"><span class="tag">%s</span><h3><a href="%s">%s</a></h3><p>%s</p>'
                     '<dl><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd><span class="price">£%s</span></dd></dl></li>'
                     % (c["level"], day.lower(), band(c["days"]), price_band(c["price"]), e(t["tag"].replace("{n}", str(c["level"]))), e(cpd.page_for(c, loc)), e(html.unescape(cpd.title(c, loc))),   # cpd.title() may already be escaped: unescape, then escape once
                       
                        e((DAYS_CY[day] if loc == "cy" else day) + "s" * (loc == "en") + " · " + t["seats"].replace("{n}", str(data["seats_per_cohort"]))),
                        t["c_length"], t["days"](c["days"]), t["c_next"], e(cpd.long_date(c["dates"][0], loc)), t["c_price"], c["price"]))
    def chips(nm, opts): return '<fieldset><legend>%s</legend><div class="chips">%s</div></fieldset>' % (e(t["f_" + nm]), "".join('<span class="chip"><input type="checkbox" id="f-%s-%s" name="%s" value="%s"><label for="f-%s-%s">%s</label></span>' % (nm, v, nm, v, nm, v, e(lab)) for v, lab in opts))
    levels = sorted({c["level"] for c in data["cohorts"]}); weekdays = [s["weekday"] for s in data["strands"]]
    filters = ('<form class="filters" data-filter-set="#course-cards" data-no-results="#no-courses" aria-label="%s" onsubmit="return false">%s%s%s%s'
               '<div class="filter-foot"><p class="count" role="status" aria-live="polite" data-one="%s" data-many="%s"></p><button type="button" class="clear">%s</button></div></form>'
               % (e(t["s_courses"][1]), chips("level", [(str(n), t["level_n"].replace("{n}", str(n))) for n in levels]), chips("day", [(d.lower(), DAYS_CY[d] if loc == "cy" else d) for d in weekdays]),
                  chips("length", [("short", t["len_short"]), ("mid", t["len_mid"]), ("long", t["len_long"])]), chips("price", [("low", t["p_low"]), ("mid", t["p_mid"]), ("high", t["p_high"])]),
                  e(t["count_one"]), e(t["count_many"]), e(t["clear"]))).replace(' onsubmit="return false"', "")

    # ---- 8 ----
    faq = "".join("<details><summary>%s</summary><div class=\"answer\"><p>%s</p></div></details>" % (e(q), e(a)) for q, a in t["faq"])
    ph = showcase.photos(); m = showcase.manifest()
    img = lambda stem, cls: '<img class="%s" src="/assets/img/photos/%s-%d.jpg" width="%d" height="%d" alt="%s" loading="lazy" decoding="async">' % (cls, stem, m[stem][0][0], m[stem][0][0], m[stem][0][1], e(ph[stem]["alt"][loc]))
    strip = "".join('<li><figure>%s<figcaption>%s</figcaption></figure></li>' % (pic(stem, "(max-width: 700px) 78vw, 22rem"), e(t["level_n"].replace("{n}", str(n)))) for stem, n in (("salon-waves-02", 3), ("salon-perm-01", 2), ("salon-colour-02", 3), ("salon-curl-01", 2), ("salon-cut-02", 3)))

    # ---- 9: arrival; sessions from the feed's hours ----
    hrs = feed["hours"]
    sessions = "%s %s %s, %s–%s. %s" % ((DAYS_CY[hrs[0]["name"]] if loc == "cy" else hrs[0]["name"]), t["to"], (DAYS_CY[hrs[-1]["name"]] if loc == "cy" else hrs[-1]["name"]), hrs[0]["open"], hrs[0]["close"], t["closed_out"])
    tbc = lambda s: e(s).replace("[TBC]", '<span class="tbc">[TBC]</span>').replace("[TBC:", '<span class="tbc">[TBC:').replace("]", "]</span>", 1) if "[TBC:" in s else e(s).replace("[TBC]", '<span class="tbc">[TBC]</span>')
    arrival = "".join("<div>%s<dt>%s</dt><dd>%s</dd></div>" % (icon(i), e(k), tbc(v if v is not None else sessions)) for i, k, v in t["arrival"])
    map_art = ('<svg class="map-art" viewBox="0 0 400 300" role="img" aria-label="%s"><rect width="400" height="300" fill="#EDE8F1"/><path d="M-10 210 C120 170 250 190 410 120" fill="none" stroke="#0B0B0C" stroke-width="10"/>'
               '<path d="M-10 210 C120 170 250 190 410 120" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="14 12"/><path d="M215 183 C215 140 250 120 268 96" fill="none" stroke="#0B0B0C" stroke-width="4"/>'
               '<rect x="246" y="62" width="48" height="34" fill="#2B1A35"/><circle cx="215" cy="183" r="9" fill="#FFFFFF" stroke="#0B0B0C" stroke-width="3"/>'
               '<text x="24" y="250" font-family="Inter, sans-serif" font-weight="700" font-size="20" fill="#0B0B0C">A55</text><text x="196" y="218" font-family="Inter, sans-serif" font-weight="700" font-size="16" fill="#0B0B0C">26</text></svg>') % e(t["map_alt"])
    foot = lambda key, head: '<div><h2>%s</h2><ul>%s</ul></div>' % (e(head), "".join('<li><a href="#main">%s</a></li>' % e(x) for x in t["f_links"][key]))
    sec = lambda key, ident, body, cls="": '<section class="section %s" id="%s" aria-labelledby="%s-h"><div class="wrap"><p class="eyebrow">%s</p><h2 id="%s-h">%s</h2>%s%s</div></section>' % (cls, ident, ident, t[key][0], ident, e(t[key][1]), ('<p class="lede intro">%s</p>' % e(t[key][2])) if len(t[key]) > 2 else "", body)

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
<script src="/assets/js/design.js" defer></script>
</head>
<body class="ds ds--salon">
<a class="skip" href="#main">{e(t["skip"])}</a>
{ribbon}
{header}
<main id="main">
<section class="hero" aria-labelledby="hero-h">
  {hero_picture(showcase.photos()["showcase-hero"]["alt"][loc])}
  <div class="wrap hero-body">
    <p class="eyebrow">{e(t["eyebrow"])}</p>
    <h1 class="display-xl" id="hero-h">{e(t["h1"])}</h1>
    <p class="hero-line">{e(t["line"])}</p>
    <div class="btn-row"><a class="btn btn--hero" href="{book_home}">{e(t["book_long"])}</a><a class="btn btn--secondary btn--hero-2" href="#parts">{e(t["see"])}</a></div>
  </div>
  <button type="button" class="hero-pause" hidden data-play="{e(t["play"])}" data-pause="{e(t["pause"])}"></button>
</section>
{sec("s_header", "parts", '<p><a href="/%sdesign/specimen/">%s</a></p>' % ("cy/" if loc == "cy" else "", e(t["specimen"])))}
<section class="section" id="trust" aria-labelledby="trust-h"><div class="wrap"><p class="eyebrow">{t["s_trust"][0]}</p><h2 id="trust-h">{e(t["s_trust"][1])}</h2>
  <ul class="trust block">{trust}</ul>
  <ul class="tiles block" id="tiles">{tiles}</ul>
  <div class="block" id="steps"><h3 class="h2">{e(t["steps_h"])}</h3><ol class="steps">{steps}</ol></div>
  <div class="split block">{pic("salon-colour-01", "(max-width: 800px) 100vw, 50vw")}<div><h3 class="h2">{e(t["split_h"])}</h3><p>{e(t["split_p"])}</p><p><a class="btn btn--secondary" href="#steps">{e(t["split_a"])}</a></p></div></div>
</div></section>
<section class="image-band" id="band" aria-labelledby="band-h">{pic("salon-gents-01", "100vw")}<div class="wrap"><p class="eyebrow">{e(t["band_eyebrow"])}</p><h2 id="band-h">{e(t["band_h"])}</h2><p class="band-cta"><a class="btn btn--hero" href="#matrix">{e(t["band_a"])}</a></p></div></section>
{sec("s_matrix", "matrix", f"""<div class="matrix-wrap"><fieldset class="matrix-switch"><legend class="visually-hidden">{e(t["show"])}</legend><input type="radio" name="lvl" id="lvl-l2" checked><label for="lvl-l2">{t["l2"]}</label><input type="radio" name="lvl" id="lvl-l3"><label for="lvl-l3">{t["l3"]}</label></fieldset>
<table class="matrix"><caption class="visually-hidden">{e(t["matrix_cap"])}</caption><thead><tr><th scope="col">{t["service"]}</th><th scope="col" class="num">{t["l2"]}</th><th scope="col" class="num">{t["l3"]}</th><th scope="col" class="num">{e(t["time"])}</th><th scope="col"><span class="visually-hidden">{e(t["book"])}</span></th></tr></thead><tbody>{rows}</tbody></table>
<p class="secondary matrix-note"><span class="placeholder-mark">{e(t["placeholder"])}</span></p></div>""")}
<div class="ds--academy paper-band">{sec("s_courses", "courses", f"""{filters}<ul class="cards" id="course-cards">{"".join(cards)}</ul><p class="no-results" id="no-courses" hidden>{e(t["none"])}</p>""")}</div>
<section class="section" id="faq" aria-labelledby="faq-h"><div class="wrap"><p class="eyebrow">{t["s_faq"][0]}</p><h2 id="faq-h">{e(t["s_faq"][1])}</h2>
  <div class="faq block">{faq}</div>
  <div class="block"><h3 class="h2">{e(t["ba_h"])}</h3><div class="ba"><div class="ba-stage">{img("salon-cut-01", "ba-before")}{img("salon-cut-02", "ba-after")}<span class="ba-label ba-label--before">{e(t["before"])}</span><span class="ba-label ba-label--after">{e(t["after"])}</span></div>
    <div class="ba-controls"><button type="button" data-ba="100">{e(t["before"])}</button><input type="range" min="0" max="100" value="50" step="5" aria-label="{e(t["ba_range"])}" data-valuetext="{e(t["ba_value"])}"><button type="button" data-ba="0">{e(t["after"])}</button></div>
    <p class="secondary small">{e(t["ba_note"])}</p></div></div>
  <div class="block" id="strip"><h3 class="h2">{e(t["strip_h"])}</h3><p class="secondary small">{e(t["strip_note"])}</p><ul class="strip" tabindex="0" role="list" aria-label="{e(t["strip_h"])}">{strip}</ul></div>
</div></section>
<section class="section" id="arrival" aria-labelledby="arrival-h"><div class="wrap"><p class="eyebrow">{t["s_arrival"][0]}</p><h2 id="arrival-h">{e(t["arr_h"])}</h2>
  <div class="arrival block"><dl>{arrival}</dl><a class="map" href="https://www.openstreetmap.org/search?query=St%20Asaph%20Business%20Park" rel="noopener">{map_art}<span>{e(t["map"])}{ARROW.replace('class="arrow"', 'class="arrow" width="32" height="32"')}</span></a></div>
</div></section>
</main>
<footer class="site-footer" aria-labelledby="footer-h"><div class="wrap"><p class="eyebrow" id="footer-h">{t["s_footer"][0]} · {e(t["s_footer"][1])}</p>
  <div class="cols"><div><a class="brand" href="{PATHS[loc]}"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>{e(t["brand_small"])}</small></span></a></div>{foot("salon", t["f_salon"])}{foot("academy", t["f_academy"])}{foot("visit", t["f_visit"])}</div>
  <div class="legal"><p><span class="sc-legal">{legal}</span></p></div>
</div></footer>
<div class="book-bar"><a class="btn" href="{book_home}">{e(t["book_long"])}</a></div>
</body>
</html>
'''
