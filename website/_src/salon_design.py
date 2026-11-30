"""salon_design.py — the salon's pages in the design system of 29 Nov 2026 (round D3).

The old generator (salon.py inside build.py's chrome) still runs first for every salon page: it
makes the <head> — title, description, canonical, hreflang, robots, the HairSalon structured
data — and the statutory trading line, all of which are guarded by tests and none of which
changed. restyle() keeps that head, swaps its stylesheets for the design system's, and replaces
the WHOLE body: new header, new page, new footer.

So what a page SAYS about money and time is still from one place: every price, appointment
length, deposit and opening hour is read through salon.py from the booking system's feed, and
every policy sentence is salon.py's own (the same words the terms page already carried).
Nothing here types a figure.

Seven pages, each in English and Welsh, at the slugs PR #3 already used where one existed:
  /salon/                home          /salon/prices/   services (the plan's /salon/services/)
  /salon/barbering/      barbering     /salon/how-it-works/
  /salon/models/         models        /salon/visit/    /salon/terms/  policies
"""
import html
import json
import re

import salon
import showcase

PATHS = {
    "home": {"en": "/salon/", "cy": "/cy/salon/"},
    "prices": {"en": "/salon/prices/", "cy": "/cy/salon/prisiau/"},
    "barbering": {"en": "/salon/barbering/", "cy": "/cy/salon/barbwr/"},
    "how": {"en": "/salon/how-it-works/", "cy": "/cy/salon/sut-maen-gweithio/"},
    "models": {"en": "/salon/models/", "cy": "/cy/salon/modelau/"},
    "visit": {"en": "/salon/visit/", "cy": "/cy/salon/ymweld/"},
    "terms": {"en": "/salon/terms/", "cy": "/cy/salon/telerau/"},
}
KIND = {"salon": "home", "salon-prices": "prices", "salon-barbering": "barbering", "salon-how": "how", "salon-models": "models", "salon-visit": "visit", "salon-terms": "terms"}
ACADEMY = {"en": "/", "cy": "/cy/"}
CONTACT = {"en": "/contact/", "cy": "/cy/cysylltu/"}
WORK = {"en": "/work/", "cy": "/cy/gwaith/"}
DAYS = {"mon": ("Monday", "Dydd Llun"), "tue": ("Tuesday", "Dydd Mawrth"), "wed": ("Wednesday", "Dydd Mercher"), "thu": ("Thursday", "Dydd Iau"), "fri": ("Friday", "Dydd Gwener"), "sat": ("Saturday", "Dydd Sadwrn"), "sun": ("Sunday", "Dydd Sul")}

W = {
 "en": {
  "skip": "Skip to the page", "brand_small": "Training salon", "menu": "Menu", "book": "Book", "book_long": "Book an appointment", "main": "Main", "other": "Cymraeg",
  "nav_salon": "The salon", "nav_visit": "Visit", "nav_work": "Learner work", "nav_academy": "The academy",
  "tiles_nav": [("prices", "Services", "Prices at each level, and time to allow", "salon-cut-01"), ("barbering", "Barbering", "Gents cuts and fades", "salon-gents-01"), ("how", "How it works", "Learners, checked by an educator", "salon-colour-01"), ("models", "Be a model", "Hair for assessments", "salon-waves-01")],
  "eyebrow": "Training salon · St Asaph",
  "home_h1": "Train here. Be styled here.", "home_line": "Hair by our learners, checked by a qualified educator, at learner prices.", "see_prices": "See prices",
  "trust": ["Supervised by qualified educators", "Learner prices", "Adults aged 18 and over", "Free parking"],
  "level_h": "Choose your level", "level_p": "Every appointment is with a learner, and every one is checked by an educator.",
  "l2": "Level 2", "l3": "Level 3", "l2_h": "Level 2 learner", "l3_h": "Level 3 learner",
  "l2_p": "Earlier in training. The lowest prices, and the most time to allow.", "l3_p": "Further on. Creative cutting, creative colour, colour correction and occasion hair are Level 3 only.",
  "from_price": "Cut and blow-dry from", "see_level": "See all prices",
  "services_h": "Services", "tiles": [("cut-blow-dry", "Cut and blow-dry", "salon-cut-02"), ("full-head-colour", "Colour", "salon-colour-03"), ("balayage", "Balayage", "salon-blonde-01"), ("gents-cut", "Gents cut", "salon-gents-02")],
  "from": "from", "how_h": "How it works", "more_how": "More about how it works",
  "steps": [("Choose a service and a level", "The price and the time to allow are shown before you book."), ("Allow the time", "A learner takes longer than a qualified stylist. That is the point of a training salon."), ("An educator checks the work", "Every appointment starts with a consultation and ends with a check.")],
  "barber_eyebrow": "Barbering", "barber_h": "Gents cuts and fades", "barber_a": "See barbering",
  "salon_h": "A salon built for training", "salon_p": "Every chair is a place to learn and a place to be looked after. You are a client here, not a practice head.", "salon_a": "Plan your visit",
  "work_h": "Learner work", "work_p": "Hair done in the academy, shown by level and never by name.", "work_a": "See the work",
  "find_h": "Find the salon", "address": "Address", "sessions": "Sessions", "terms_k": "Term dates", "road": "By road", "parking": "Parking", "transport": "Public transport", "map": "Open the map", "map_alt": "A drawn map: the A55, junction 26 and St Asaph Business Park. Not to scale.",
  "to": "to", "close_h": "Ready when you are", "close_p": "Choose a service, a level and a time.",
  "prices_h1": "Services and prices", "prices_line": "The price at each level, and the time to allow.", "service": "Service", "time": "Time to allow", "notes_h": "Before you book", "show": "Show prices for", "jump": "Jump to",
  "barber_h1": "Barbering", "barber_line": "Gents cuts by learners, checked by an educator.", "hair": "Hair", "beard": "Beard", "shave": "Shave", "not_yet": "Not on the menu yet. It will be listed here, with its price, when it can be booked.",
  "how_h1": "How it works", "how_line": "What to expect, from booking to the mirror.", "supervision": "Supervision", "time_h": "Time to allow", "wear_h": "What to wear",
  "time_p": "A learner works carefully and is checked at each stage, so an appointment is longer than in a commercial salon. The length you are shown when you book is the time to allow.",
  "wear_p": "Wear something you do not mind near colour, with a neckline that sits clear of your hair. We gown you and protect your clothes.",
  "models_h1": "Be a model", "models_line": "Learners need real hair for their assessments.", "m_client": "Salon client", "m_client_p": "Book any service online, at learner prices.", "m_assess": "Assessment model", "m_creative": "Creative model", "m_creative_p": "For creative cutting and colour work by Level 3 learners. Tell us what you would be open to.", "m_ask": "Ask to be a model",
  "visit_h1": "Visit the salon", "visit_line": "Where we are and when we are open.", "contact": "Contact", "contact_p": "Email {email}. We do not take bookings by telephone.",
  "terms_line": "Deposit, cancellation, adults only, allergy alert tests.",
  "f_salon": "The salon", "f_academy": "The academy", "f_visit": "Visit and contact", "courses": "Courses", "contact_l": "Contact", "privacy": "Privacy",
 },
 "cy": {
  "skip": "Neidio i’r dudalen", "brand_small": "Salon hyfforddi", "menu": "Dewislen", "book": "Archebu", "book_long": "Archebu apwyntiad", "main": "Prif", "other": "English",
  "nav_salon": "Y salon", "nav_visit": "Ymweld", "nav_work": "Gwaith dysgwyr", "nav_academy": "Yr academi",
  "tiles_nav": [("prices", "Gwasanaethau", "Prisiau ar bob lefel, a’r amser i’w ganiatáu", "salon-cut-01"), ("barbering", "Barbwr", "Toriadau dynion a phylu", "salon-gents-01"), ("how", "Sut mae’n gweithio", "Dysgwyr, wedi’u gwirio gan addysgwr", "salon-colour-01"), ("models", "Bod yn fodel", "Gwallt ar gyfer asesiadau", "salon-waves-01")],
  "eyebrow": "Salon hyfforddi · Llanelwy",
  "home_h1": "Hyfforddwch yma. Cewch eich steilio yma.", "home_line": "Gwallt gan ein dysgwyr, wedi’i wirio gan addysgwr cymwysedig, am brisiau dysgwyr.", "see_prices": "Gweld y prisiau",
  "trust": ["Dan oruchwyliaeth addysgwyr cymwysedig", "Prisiau dysgwyr", "Oedolion 18 oed a throsodd", "Parcio am ddim"],
  "level_h": "Dewiswch eich lefel", "level_p": "Mae pob apwyntiad gyda dysgwr, ac mae addysgwr yn gwirio pob un.",
  "l2": "Lefel 2", "l3": "Lefel 3", "l2_h": "Dysgwr Lefel 2", "l3_h": "Dysgwr Lefel 3",
  "l2_p": "Yn gynharach yn yr hyfforddiant. Y prisiau isaf, a’r mwyaf o amser i’w ganiatáu.", "l3_p": "Ymhellach ymlaen. Lefel 3 yn unig yw torri creadigol, lliwio creadigol, cywiro lliw a gwallt achlysur.",
  "from_price": "Torri a chwythsychu o", "see_level": "Gweld yr holl brisiau",
  "services_h": "Gwasanaethau", "tiles": [("cut-blow-dry", "Torri a chwythsychu", "salon-cut-02"), ("full-head-colour", "Lliw", "salon-colour-03"), ("balayage", "Balayage", "salon-blonde-01"), ("gents-cut", "Toriad dynion", "salon-gents-02")],
  "from": "o", "how_h": "Sut mae’n gweithio", "more_how": "Mwy am sut mae’n gweithio",
  "steps": [("Dewiswch wasanaeth a lefel", "Dangosir y pris a’r amser i’w ganiatáu cyn i chi archebu."), ("Caniatewch yr amser", "Mae dysgwr yn cymryd mwy o amser na steilydd cymwysedig. Dyna bwrpas salon hyfforddi."), ("Mae addysgwr yn gwirio’r gwaith", "Mae pob apwyntiad yn dechrau gydag ymgynghoriad ac yn gorffen gyda gwiriad.")],
  "barber_eyebrow": "Barbwr", "barber_h": "Toriadau dynion a phylu", "barber_a": "Gweld y barbwr",
  "salon_h": "Salon wedi’i adeiladu i hyfforddi", "salon_p": "Mae pob cadair yn lle i ddysgu ac yn lle i gael gofal. Cleient ydych chi yma, nid pen ymarfer.", "salon_a": "Cynllunio eich ymweliad",
  "work_h": "Gwaith dysgwyr", "work_p": "Gwallt a wnaed yn yr academi, wedi’i ddangos yn ôl lefel a byth yn ôl enw.", "work_a": "Gweld y gwaith",
  "find_h": "Dod o hyd i’r salon", "address": "Cyfeiriad", "sessions": "Sesiynau", "terms_k": "Dyddiadau’r tymor", "road": "Ar y ffordd", "parking": "Parcio", "transport": "Trafnidiaeth gyhoeddus", "map": "Agor y map", "map_alt": "Map wedi’i luniadu: yr A55, cyffordd 26 a Pharc Busnes Llanelwy. Nid yw wrth raddfa.",
  "to": "tan", "close_h": "Yn barod pan fyddwch chi", "close_p": "Dewiswch wasanaeth, lefel ac amser.",
  "prices_h1": "Gwasanaethau a phrisiau", "prices_line": "Y pris ar bob lefel, a’r amser i’w ganiatáu.", "service": "Gwasanaeth", "time": "Amser i’w ganiatáu", "notes_h": "Cyn i chi archebu", "show": "Dangos prisiau ar gyfer", "jump": "Neidio i",
  "barber_h1": "Barbwr", "barber_line": "Toriadau dynion gan ddysgwyr, wedi’u gwirio gan addysgwr.", "hair": "Gwallt", "beard": "Barf", "shave": "Eillio", "not_yet": "Ddim ar y ddewislen eto. Caiff ei restru yma, gyda’i bris, pan fydd modd ei archebu.",
  "how_h1": "Sut mae’n gweithio", "how_line": "Beth i’w ddisgwyl, o archebu hyd at y drych.", "supervision": "Goruchwyliaeth", "time_h": "Amser i’w ganiatáu", "wear_h": "Beth i’w wisgo",
  "time_p": "Mae dysgwr yn gweithio’n ofalus ac yn cael ei wirio ar bob cam, felly mae apwyntiad yn hirach nag mewn salon masnachol. Yr hyd a ddangosir wrth archebu yw’r amser i’w ganiatáu.",
  "wear_p": "Gwisgwch rywbeth nad oes ots gennych ei gael ger lliw, gyda gwddf sy’n glir o’ch gwallt. Byddwn yn rhoi gŵn amdanoch ac yn diogelu eich dillad.",
  "models_h1": "Bod yn fodel", "models_line": "Mae angen gwallt go iawn ar ddysgwyr ar gyfer eu hasesiadau.", "m_client": "Cleient y salon", "m_client_p": "Archebwch unrhyw wasanaeth ar-lein, am brisiau dysgwyr.", "m_assess": "Model asesu", "m_creative": "Model creadigol", "m_creative_p": "Ar gyfer gwaith torri a lliwio creadigol gan ddysgwyr Lefel 3. Dywedwch wrthym beth fyddech yn agored iddo.", "m_ask": "Gofyn am fod yn fodel",
  "visit_h1": "Ymweld â’r salon", "visit_line": "Ble rydym ni a phryd rydym ar agor.", "contact": "Cysylltu", "contact_p": "E-bostiwch {email}. Nid ydym yn cymryd archebion dros y ffôn.",
  "terms_line": "Blaendal, canslo, oedolion yn unig, profion rhybudd alergedd.",
  "f_salon": "Y salon", "f_academy": "Yr academi", "f_visit": "Ymweld a chysylltu", "courses": "Cyrsiau", "contact_l": "Cysylltu", "privacy": "Preifatrwydd",
 },
}
ICONS = {
 "pin": '<path d="M16 29s9-8.2 9-15a9 9 0 0 0-18 0c0 6.8 9 15 9 15z"/><circle cx="16" cy="14" r="3"/>', "clock": '<circle cx="16" cy="16" r="12"/><path d="M16 9v7l5 3"/>',
 "car": '<path d="M5 20v-5l3-7h16l3 7v5M5 20h22M5 20v4h4v-4M23 20v4h4v-4"/>', "road": '<path d="M11 4 6 28M21 4l5 24M16 6v4M16 14v4M16 22v4"/>', "bus": '<rect x="6" y="5" width="20" height="19" rx="2"/><path d="M6 15h20M10 24v3M22 24v3"/>',
 "cal": '<rect x="5" y="7" width="22" height="20" rx="1"/><path d="M5 13h22M11 4v6M21 4v6"/>', "check": '<path d="M5 17l7 7L27 8"/>', "tag": '<path d="M4 4h12l12 12-12 12L4 16z"/><circle cx="10" cy="10" r="2"/>', "person": '<circle cx="16" cy="10" r="5"/><path d="M6 28c0-6 4-9 10-9s10 3 10 9"/>',
}
icon = lambda n: '<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false">%s</svg>' % ICONS[n]
ARROW = '<svg class="arrow" viewBox="0 0 40 40" width="40" height="40" aria-hidden="true" focusable="false"><path d="M8 20h24M22 10l10 10-10 10"/></svg>'
e = html.escape


def _hours(m, loc):
    h, mins = divmod(m, 60); hr, mn = ("hr", "min") if loc == "en" else ("awr", "mun")
    return ("%d %s %d %s" % (h, hr, mins, mn)) if h and mins else ("%d %s" % (h, hr) if h else "%d %s" % (mins, mn))


class Ctx:
    """What a page needs: the language, the words, the policy, the feed's figures, the site's facts."""
    def __init__(self, loc, site, preview, work):
        self.loc, self.site, self.preview, self.work = loc, site, preview, work
        self.w = W[loc]; self.p = salon.raw()
        self.services = [s for s in self.p["services"] if salon.priced(s)]
        self.by_id = {s["id"]: s for s in self.services}
        self.book_home = e(salon.raw()["booking_url"])
    def path(self, key): return PATHS[key][self.loc]
    def name(self, s): return e(s["name"][self.loc])
    def book(self, s): return e(salon.book_url(s, self.loc))
    def pic(self, stem, sizes): return showcase.picture(stem, self.loc, sizes)
    def low(self, s): return min(f["price"] for f in (salon.figures(s, l) for l in ("l2", "l3")) if f)
    def old_prices(self):
        """salon.py's prices page, as it writes it: the rows, cells and notes the price guards read."""
        if not hasattr(self, "_old"): self._old = salon.prices_body(self.loc, self.site)
        return self._old
    def dress(self, fragment):
        """The old generator's markup in the design system's classes. Not a word or a figure changes."""
        w = self.w
        f = fragment.replace('class="salon-prices"', 'class="salon-prices matrix"').replace('class="salon-notice salon-draft"', 'class="notice notice--draft"').replace('class="salon-notice"', 'class="notice"')
        f = re.sub(r'<div class="(notice[^"]*)" role="note">\s*<h2>(.*?)</h2>', r'<div class="\1" role="note"><p class="notice-h">\2</p>', f, flags=re.S)
        f = f.replace(' class="salon-h2 mt-3"', "").replace(' class="mt-1 measure"', "").replace('class="salon-table-wrap"', 'class="scroll salon-table-wrap"').replace('class="sr-only"', 'class="visually-hidden"')
        for level in ("l2", "l3"): f = f.replace('data-level="%s">' % level, 'data-level="%s" data-label="%s">' % (level, w[level]))
        # A level a service is not sold at: the old cell is a dash for the eye and words for a screen
        # reader. On a phone only one level is on screen, so the cell must say which level it is and
        # say the words to everybody. Cells come in the order of the levels: Level 2, then Level 3.
        def row(m):
            cells = iter(("l2", "l3"))
            def cell(c):
                level = next(cells, None)
                if 'class="salon-na"' not in c.group(0) or not level: return c.group(0)
                return c.group(0).replace('<td class="salon-na">', '<td class="salon-na" data-level="%s" data-label="%s">' % (level, w[level])).replace('<span class="visually-hidden">', '<span class="na-words">')
            return re.sub(r"<td\b[^>]*>.*?</td>", cell, m.group(0), flags=re.S)
        f = re.sub(r'<tr data-service="[^"]+">.*?</tr>', row, f, flags=re.S)
        return f
    def rows(self, ids):
        """The old generator's own <tr> for each of these services, in this order."""
        old = self.old_prices()
        return "".join(m.group(0) for i_ in ids for m in [re.search(r'<tr data-service="%s">.*?</tr>' % re.escape(i_), old, re.S)] if m)
    def table(self, ids, label):
        head = re.search(r"<thead>.*?</thead>", self.old_prices(), re.S).group(0)
        return self.dress('<div class="salon-table-wrap" tabindex="0" role="region" aria-label="%s"><table class="salon-prices">%s<tbody>%s</tbody></table></div>' % (e(label), head, self.rows(ids)))
    def switch(self):
        w = self.w
        return ('<fieldset class="matrix-switch"><legend class="visually-hidden">%s</legend><input type="radio" name="lvl" id="lvl-l2" checked><label for="lvl-l2">%s</label>'
                '<input type="radio" name="lvl" id="lvl-l3"><label for="lvl-l3">%s</label></fieldset>') % (e(w["show"]), w["l2"], w["l3"])
    def draft(self):
        """salon.py's own Draft notice, in the new clothes: unconfirmed figures are only ever shown under it."""
        return salon.draft_notice(self.loc).replace('class="salon-notice salon-draft"', 'class="notice notice--draft"').replace("<h2>", '<p class="notice-h">').replace("</h2>", "</p>")
    def soon(self):
        return salon.soon(self.loc, self.site).replace('class="salon-notice"', 'class="notice"').replace("<h2>", '<p class="notice-h">').replace("</h2>", "</p>")


def header(c, key, over_hero, twin=None, work_here=False):
    """`key` is one of the seven salon pages, or None for a page that only wears the header (learner
    work), in which case `twin` is its other-language address."""
    w = c.w; loc = c.loc; other = "cy" if loc == "en" else "en"
    def nav():
        tiles = "".join('<li class="mega-tile"><a href="%s"%s>%s<span class="label">%s</span><span class="tagline">%s</span></a></li>' % (c.path(k), ' aria-current="page"' if k == key else "", c.pic(stem, "(max-width: 1000px) 64px, 25vw"), e(lab), e(tag)) for k, lab, tag, stem in w["tiles_nav"])
        items = ['<li><details class="mega"><summary>%s</summary><div class="mega-panel"><div class="wrap"><ul class="mega-tiles">%s</ul></div></div></details></li>' % (e(w["nav_salon"]), tiles),
                 '<li><a class="nav-link nav-pic" href="%s"%s>%s<span>%s</span></a></li>' % (c.path("visit"), ' aria-current="page"' if key == "visit" else "", c.pic("salon-blonde-01", "64px"), e(w["nav_visit"]))]
        if c.work: items.append('<li><a class="nav-link nav-pic" href="%s"%s>%s<span>%s</span></a></li>' % (WORK[loc], ' aria-current="page"' if work_here else "", c.pic("salon-waves-01", "64px"), e(w["nav_work"])))
        items.append('<li><a class="nav-link nav-pic" href="%s">%s<span>%s</span></a></li>' % (ACADEMY[loc], c.pic("academy-styles-01", "64px"), e(w["nav_academy"])))
        items.append('<li><a class="lang-switch" href="%s" lang="%s" hreflang="%s">%s</a></li>' % (twin or PATHS[key][other], other, "cy" if other == "cy" else "en-GB", e(w["other"])))
        return '<nav class="site-nav" aria-label="%s"><ul>%s</ul></nav>' % (w["main"], "".join(items))
    return ('<header class="site-header%s"><div class="wrap"><div class="bar"><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a>%s'
            '<details class="nav-toggle"><summary>%s</summary>%s</details><a class="btn btn--book" href="%s">%s</a></div></div></header>') % (
            " site-header--over-hero" if over_hero else "", c.path("home"), e(w["brand_small"]), nav(), e(w["menu"]), nav(), c.book_home, e(w["book"]))


def hero(c, h1, line, buttons, inverted=False):
    m = json.load(open(showcase.os.path.join(showcase.HERE, "..", "_design", "photos", "manifest.json"), encoding="utf-8")); base = "/assets/img/design/"
    src = lambda stem, ext: ", ".join("%s%s-%d.%s %dw" % (base, stem, w_, ext, w_) for w_, _h in m[stem])
    w0, h0 = m["hero-16x9"][0]; alt = showcase.photos()["showcase-hero"]["alt"][c.loc]
    pic = ('<picture class="hero-media"><source media="(max-width: 700px)" type="image/webp" srcset="%s" sizes="100vw"><source media="(max-width: 700px)" srcset="%s" sizes="100vw"><source type="image/webp" srcset="%s" sizes="100vw">'
           '<img src="%shero-16x9-%d.jpg" srcset="%s" sizes="100vw" width="%d" height="%d" alt="%s" loading="eager" fetchpriority="high" decoding="async"></picture>') % (src("hero-4x5", "webp"), src("hero-4x5", "jpg"), src("hero-16x9", "webp"), base, w0, src("hero-16x9", "jpg"), w0, h0, e(alt))
    btns = "".join('<a class="btn %s" href="%s">%s</a>' % ("btn--hero" if i == 0 else "btn--secondary btn--hero-2", href, e(lab)) for i, (lab, href) in enumerate(buttons))
    return ('<section class="hero%s" aria-labelledby="hero-h">%s<div class="wrap hero-body"><p class="eyebrow">%s</p><h1 class="display-xl" id="hero-h">%s</h1><p class="hero-line">%s</p><div class="btn-row">%s</div></div>'
            '<button type="button" class="hero-pause" hidden></button></section>') % (" hero--short" if inverted else "", pic, e(c.w["eyebrow"]), e(h1), e(line), btns)


def page_head(c, h1, line, inverted=False, stem=None):
    """The top of an inner page: a full-width photograph with the eyebrow, the H1 and one line in a panel on it
    (Mark, 29 Nov 2026: "heroes on all"). With no photograph named, the plain top it was before."""
    if stem:
        return '<section class="hero hero--short">%s<div class="wrap hero-body"><p class="eyebrow">%s</p><h1 class="display-l">%s</h1><p class="hero-line">%s</p></div></section>' % (showcase.picture(stem, c.loc, "100vw", cls="hero-media", eager=True), e(c.w["eyebrow"]), e(h1), e(line))
    return '<section class="page-top%s"><div class="wrap"><p class="eyebrow">%s</p><h1 class="display-l">%s</h1><p class="hero-line">%s</p></div></section>' % (" on-dark" if inverted else "", e(c.w["eyebrow"]), e(h1), e(line))


def sessions(c):
    hrs = salon.sessions(); keys = [k for k in DAYS if k in hrs]
    d = lambda k: DAYS[k][0 if c.loc == "en" else 1]
    first = hrs[keys[0]][0]
    same = all(hrs[k] == hrs[keys[0]] for k in keys)
    return ("%s %s %s, %s–%s" % (d(keys[0]), c.w["to"], d(keys[-1]), first["open"], first["close"])) if same else "; ".join("%s %s–%s" % (d(k), hrs[k][0]["open"], hrs[k][-1]["close"]) for k in keys)


def arrival(c, full=False):
    w = c.w; a = c.site["salon_address"]; f = a["find_us"]["value"][c.loc]
    terms = "; ".join("%s %s %s" % (salon.long_date(t_["from"], c.loc), w["to"], salon.long_date(t_["to"], c.loc)) for t_ in salon.terms())
    rows = [("pin", w["address"], e(a["confirmed_part"][c.loc])), ("clock", w["sessions"], e(sessions(c)) + ". " + salon.t("open_p", c.loc)), ("cal", w["terms_k"], e(terms))]
    rows.append(("car", w["parking"], e(f["parking"])))                       # free parking: confirmed by Mark, 29 Nov 2026
    if full: rows += [("road", w["road"], e(f["road"])), ("bus", w["transport"], e(f["transport"]))]
    dl = "".join("<div>%s<dt>%s</dt><dd>%s</dd></div>" % (icon(i), k, v) for i, k, v in rows)
    art = ('<svg class="map-art" viewBox="0 0 400 300" role="img" aria-label="%s"><rect width="400" height="300" fill="#EDE8F1"/><path d="M-10 210 C120 170 250 190 410 120" fill="none" stroke="#0B0B0C" stroke-width="10"/>'
           '<path d="M-10 210 C120 170 250 190 410 120" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="14 12"/><path d="M215 183 C215 140 250 120 268 96" fill="none" stroke="#0B0B0C" stroke-width="4"/>'
           '<rect x="246" y="62" width="48" height="34" fill="#2B1A35"/><circle cx="215" cy="183" r="9" fill="#FFFFFF" stroke="#0B0B0C" stroke-width="3"/><text x="24" y="250" font-family="Inter, sans-serif" font-weight="700" font-size="20" fill="#0B0B0C">A55</text></svg>') % e(w["map_alt"])
    return '<div class="arrival"><dl>%s</dl><a class="map" href="https://www.openstreetmap.org/search?query=St%%20Asaph%%20Business%%20Park" rel="noopener">%s<span>%s%s</span></a></div>' % (dl, art, e(w["map"]), ARROW)


def close_band(c):
    return '<section class="section on-dark close-band"><div class="wrap"><h2>%s</h2><p class="lede">%s</p><div class="btn-row"><a class="btn" href="%s">%s</a></div></div></section>' % (e(c.w["close_h"]), e(c.w["close_p"]), c.book_home, e(c.w["book_long"]))


def sec(ident, h2, body, cls="", eyebrow=""):
    return '<section class="section %s" id="%s" aria-labelledby="%s-h"><div class="wrap">%s<h2 id="%s-h">%s</h2>%s</div></section>' % (cls, ident, ident, ('<p class="eyebrow">%s</p>' % e(eyebrow)) if eyebrow else "", ident, e(h2), body)


# ---------------------------------------------------------------- the seven pages
def home(c):
    w = c.w
    trust = "".join("<li>%s<span>%s</span></li>" % (icon(i), e(x)) for i, x in zip(("person", "tag", "check", "car"), w["trust"]))
    cb = c.by_id["cut-blow-dry"]
    def level(l):
        f = salon.figures(cb, l)
        return '<li class="level-card"><h3>%s</h3><p>%s</p><p class="level-from">%s <span class="price">£%s</span></p><p><a href="%s">%s</a></p></li>' % (e(w[l + "_h"]), e(w[l + "_p"]), e(w["from_price"]), f["price"], c.path("prices"), e(w["see_level"]))
    tiles = "".join('<li class="tile"><a href="%s">%s<span class="tile-body"><span class="tile-name">%s</span><span class="tile-from">%s £%s</span>%s</span></a></li>' % (c.book(c.by_id[sid]), c.pic(stem, "(max-width: 1000px) 50vw, 25vw"), e(lab), w["from"], c.low(c.by_id[sid]), ARROW) for sid, lab, stem in w["tiles"])
    steps = "".join("<li><h3>%s</h3><p>%s</p></li>" % (e(a), e(b)) for a, b in w["steps"])
    strip = "".join('<li><figure>%s<figcaption>%s</figcaption></figure></li>' % (c.pic(stem, "(max-width: 700px) 78vw, 22rem"), w["l%d" % n]) for stem, n in (("salon-waves-02", 3), ("salon-perm-01", 2), ("salon-colour-02", 3), ("salon-curl-01", 2), ("salon-cut-02", 3)))
    work = sec("work", w["work_h"], '<p class="lede">%s</p><ul class="strip block" tabindex="0" role="list" aria-label="%s">%s</ul>%s' % (e(w["work_p"]), e(w["work_h"]), strip, ('<p><a class="btn btn--secondary" href="%s">%s</a></p>' % (WORK[c.loc], e(w["work_a"]))) if c.work else ""))
    return (hero(c, w["home_h1"], w["home_line"], [(w["book_long"], c.book_home), (w["see_prices"], c.path("prices"))])
            + '<div class="wrap"><ul class="trust">%s</ul>%s</div>' % (trust, c.soon())
            + sec("levels", w["level_h"], '<p class="lede">%s</p><ul class="level-cards block">%s%s</ul>' % (e(w["level_p"]), level("l2"), level("l3")))
            + sec("services", w["services_h"], '%s<ul class="tiles block">%s</ul><p class="block-s"><a class="btn btn--secondary" href="%s">%s</a></p>' % (c.draft(), tiles, c.path("prices"), e(w["see_level"])))
            + sec("how", w["how_h"], '<ol class="steps block">%s</ol><p class="block-s"><a href="%s">%s</a></p>' % (steps, c.path("how"), e(w["more_how"])))
            + '<section class="image-band" id="barbering" aria-labelledby="barbering-h">%s<div class="wrap"><p class="eyebrow">%s</p><h2 id="barbering-h">%s</h2><p class="band-cta"><a class="btn btn--hero" href="%s">%s</a></p></div></section>' % (c.pic("salon-gents-01", "100vw"), e(w["barber_eyebrow"]), e(w["barber_h"]), c.path("barbering"), e(w["barber_a"]))
            + '<section class="section" id="the-salon" aria-labelledby="the-salon-h"><div class="wrap"><div class="split">%s<div><h2 id="the-salon-h">%s</h2><p>%s</p><p><a class="btn btn--secondary" href="%s">%s</a></p></div></div></div></section>' % (c.pic("salon-colour-01", "(max-width: 800px) 100vw, 50vw"), e(w["salon_h"]), e(w["salon_p"]), c.path("visit"), e(w["salon_a"]))
            + work + sec("find-us", w["find_h"], '<div class="block">%s</div>' % arrival(c)) + close_band(c))


def prices(c):
    """The services page. Its tables, its Draft notice and its notes are salon.py's own prices page,
    word for word and figure for figure, in the design system's clothes: every row is the booking
    system's, each level has its own price AND its own time, and every "from" has its explanation
    beside it. (The plan asks for one "Time to allow" column; a Level 2 learner takes longer than a
    Level 3 one, so one column would be wrong for one of them. Each level's time is in its cell.)"""
    w = c.w; old = c.old_prices()
    inner = old[old.index('<div class="wrap">', old.index("<section", old.index("</section>"))) + len('<div class="wrap">'):old.rindex('<p class="hero-actions')]
    first = inner.index('<h2 class="salon-h2 mt-3">'); notes_at = inner.index('<h2 class="salon-h2 mt-3" id="how">')
    notices, tables, notes = inner[:first], inner[first:notes_at], inner[notes_at:]
    groups = re.findall(r'<h2 class="salon-h2 mt-3">(.*?)</h2>', tables)
    for n, g in enumerate(groups): tables = tables.replace('<h2 class="salon-h2 mt-3">%s</h2>' % g, '</div><div class="matrix-group" id="g-%d"><h2>%s</h2>' % (n, g), 1)
    tables = tables.replace("</div>", "", 1) + "</div>"
    tabs = '<nav class="tabs" aria-label="%s"><ul>%s</ul></nav>' % (e(w["jump"]), "".join('<li><a href="#g-%d">%s</a></li>' % (n, g) for n, g in enumerate(groups)))
    return (page_head(c, w["prices_h1"], w["prices_line"], stem="salon-colour-01") + '<section class="section section--flush"><div class="wrap">%s%s<div class="matrix-wrap">%s%s</div></div></section>' % (c.dress(notices), tabs, c.switch(), c.dress(tables))
            + '<section class="section section--tint" aria-label="%s"><div class="wrap"><div class="prose prose--rules">%s</div></div></section>' % (e(w["notes_h"]), c.dress(notes)) + close_band(c))


def barbering(c):
    w = c.w; hair = [c.by_id[i] for i in ("gents-cut", "faded-gents-cut") if i in c.by_id]
    menu = lambda h, body: '<div class="matrix-group"><h2>%s</h2>%s</div>' % (e(h), body)
    return (page_head(c, w["barber_h1"], w["barber_line"], inverted=True, stem="salon-gents-01")
            + '<section class="section on-dark barber"><div class="wrap"><hr class="rule-gold">%s<div class="matrix-wrap">%s%s</div>%s%s<div class="btn-row block"><a class="btn" href="%s">%s</a></div></div></section>'
            % (c.draft(), c.switch(), menu(w["hair"], c.table([x["id"] for x in hair], w["barber_h1"] + ": " + w["hair"]).replace('href="#how"', 'href="%s#how"' % c.path("prices"))), menu(w["beard"], "<p>%s</p>" % e(w["not_yet"])), menu(w["shave"], "<p>%s</p>" % e(w["not_yet"])), c.book_home, e(w["book_long"])))


def how(c):
    w = c.w; t = lambda k: salon.t(k, c.loc)
    parts = [(w["supervision"], t("how_level")), (w["time_h"], e(w["time_p"])), (t("test_h"), t("test_p").replace("{patch_hours}", str(c.p["patch_test"]["min_hours"])) + " " + t("how_consult")), (w["wear_h"], e(w["wear_p"])), (t("adults_h"), t("adults_p").replace("{age}", str(c.p["adults_only"]["minimum_age"])))]
    steps = "".join("<li><h3>%s</h3><p>%s</p></li>" % (e(a), e(b)) for a, b in w["steps"])
    return (page_head(c, w["how_h1"], w["how_line"], stem="salon-cut-01") + '<section class="section section--flush"><div class="wrap"><ol class="steps">%s</ol></div></section>' % steps
            + '<section class="section"><div class="wrap"><div class="prose prose--rules">%s</div></div></section>' % "".join("<h2>%s</h2><p>%s</p>" % (h, p_) for h, p_ in parts) + close_band(c))


def models(c):
    w = c.w; m = c.p["models"]; email = c.site["email"]
    what = (salon.t("models_what", c.loc).replace("{lo}", salon.money(salon.val(m["colour_product_cost"])[0])).replace("{hi}", salon.money(salon.val(m["colour_product_cost"])[1])).replace("{deposit}", salon.money(salon.val(m["refundable_deposit"])))
            if salon.printable(m) else salon.t("models_tbc", c.loc))
    # an enquiry goes through the site's own contact form (check_forms: no email link dressed as a button)
    mail = '<p><a class="btn btn--secondary" href="%s">%s</a></p>' % (CONTACT[c.loc] + "?enquiry=model#register", e(w["m_ask"]))
    cards = ('<li class="level-card"><h2 class="h3">%s</h2><p>%s</p><p><a class="btn" href="%s">%s</a></p></li>' % (e(w["m_client"]), e(w["m_client_p"]), c.book_home, e(w["book_long"]))
             + '<li class="level-card"><h2 class="h3">%s</h2><p>%s</p>%s</li>' % (e(w["m_assess"]), what, mail)
             + '<li class="level-card"><h2 class="h3">%s</h2><p>%s</p>%s</li>' % (e(w["m_creative"]), e(w["m_creative_p"]), mail))
    return (page_head(c, w["models_h1"], w["models_line"], stem="salon-waves-01") + '<section class="section section--flush"><div class="wrap">%s<ul class="level-cards level-cards--3">%s</ul><div class="prose block"><p>%s</p><p>%s</p></div></div></section>'
            % (c.draft() if salon.printable(m) else "", cards, salon.t("models_join", c.loc).replace("{email}", email), salon.t("adults_p", c.loc).replace("{age}", str(c.p["adults_only"]["minimum_age"]))))


def visit(c):
    w = c.w; email = c.site["email"]
    return (page_head(c, w["visit_h1"], w["visit_line"], stem="salon-blonde-01") + '<section class="section section--flush"><div class="wrap">%s%s<div class="prose block"><h2>%s</h2><p>%s</p></div></div></section>'
            % (c.soon(), arrival(c, full=True), e(w["contact"]), e(w["contact_p"]).replace("{email}", '<a href="mailto:%s">%s</a>' % (email, email))) + close_band(c))


def terms(c):
    """The policy sentences are salon.py's, word for word: salon.terms_body() wrote them and still does."""
    old = salon.terms_body(c.loc, c.site)
    body = old[old.index("</section>"):]                                     # past the old hero, which had its own H1
    inner = body[body.index('<div class="wrap">') + len('<div class="wrap">'):body.rindex('<p class="hero-actions')]
    top = page_head(c, "\x00", c.w["terms_line"], stem="salon-curl-01").replace("\x00", salon.t("terms_h1", c.loc))   # the old heading is already escaped
    return top + '<section class="section section--flush"><div class="wrap"><div class="prose prose--rules">%s</div></div></section>' % c.dress(inner) + close_band(c)


PAGES = {"home": home, "prices": prices, "barbering": barbering, "how": how, "models": models, "visit": visit, "terms": terms}


def footer(c, legal, key=""):
    w = c.w; here = PATHS[key][c.loc] if key else None
    link = lambda href, lab: '<li><a href="%s"%s>%s</a></li>' % (href, ' aria-current="page"' if href == here else "", e(lab))
    salon_links = "".join(link(c.path(k), lab) for k, lab, _t, _s in w["tiles_nav"]) + link(c.path("terms"), salon.t("terms", c.loc))
    academy = link(ACADEMY[c.loc], w["f_academy"]) + (link(WORK[c.loc], w["nav_work"]) if c.work else "")
    visit_links = link(c.path("visit"), w["find_h"]) + '<li><a href="mailto:%s">%s</a></li>' % (c.site["email"], c.site["email"]) + link(salon.PRIVACY[c.loc], w["privacy"])
    col = lambda h, links: '<div><h2>%s</h2><ul>%s</ul></div>' % (e(h), links)
    return ('<footer class="site-footer"><div class="wrap"><div class="cols"><div><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a></div>%s%s%s</div>'
            '<div class="legal"><p>%s</p></div></div></footer>') % (c.path("home"), e(w["brand_small"]), col(w["f_salon"], salon_links), col(w["f_academy"], academy), col(w["f_visit"], visit_links), legal)


def restyle(old, page, loc, site, preview, work, legal):
    """The old page's <head> with the design system's stylesheet, and a wholly new <body>."""
    key = KIND[page["generated"]]; c = Ctx(loc, site, preview, work)
    head = old[:old.index("</head>")]
    head = re.sub(r'\s*<link rel="(?:stylesheet|preload)"[^>]*(?:/assets/css/|/assets/fonts/)[^>]*>', "", head)
    head = re.sub(r'\s*<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>', "", head)   # no font service: the old site's four faces are not used by this design (30 Nov 2026)
    head = re.sub(r'\s*<noscript><link rel="stylesheet"[^>]*></noscript>', "", head)
    head = re.sub(r'\s*<script(?![^>]*application/ld\+json)[^>]*>.*?</script>', "", head, flags=re.S)
    head += ('\n<link rel="preload" href="/assets/fonts/archivo-light-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="/assets/css/design.css">\n<script src="/assets/js/design.js" defer></script>\n')
    ribbon = re.search(r'<aside class="sc-preview".*?</aside>', old, re.S)
    over = key == "home"
    body = ('<body class="ds ds--salon salon-%s">\n<a class="skip" href="#main">%s</a>\n%s\n%s\n<main id="main">\n%s\n</main>\n%s\n<div class="book-bar"><a class="btn" href="%s">%s</a></div>\n</body>\n</html>\n'
            % (key, e(c.w["skip"]), ribbon.group(0) if ribbon else "", header(c, key, over), PAGES[key](c), footer(c, legal, key), c.book_home, e(c.w["book_long"])))
    # every notice that says "Draft" wears the Draft notice's colours, the terms page's among them
    body = body.replace('class="notice" role="note"><p><strong>Dra', 'class="notice notice--draft" role="note"><p><strong>Dra')
    return head + "</head>\n" + body


def restyle_work(old, loc, site, preview, legal, twin, gallery):
    """The learner-work gallery and its portfolios: the old page's head and its OWN body — the
    before/after sliders, the lightbox, the filters, every word — inside the new header and footer,
    on the design system's stylesheet. Its script (showcase.js) is kept: it is what makes the
    sliders slide. Nothing about what the page says or does changes; only what it wears."""
    c = Ctx(loc, site, preview, True)
    head = old[:old.index("</head>")]
    head = re.sub(r'\s*<link rel="(?:stylesheet|preload)"[^>]*(?:/assets/css/|/assets/fonts/)[^>]*>', "", head)
    head = re.sub(r'\s*<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>', "", head)   # no font service: the old site's four faces are not used by this design (30 Nov 2026)
    head = re.sub(r'\s*<noscript><link rel="stylesheet"[^>]*></noscript>', "", head)
    head = re.sub(r'\s*<script(?![^>]*application/ld\+json)[^>]*>.*?</script>', "", head, flags=re.S)
    head += ('\n<link rel="preload" href="/assets/fonts/archivo-light-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="/assets/css/design.css">\n'
             '<script src="/assets/js/design.js" defer></script>\n<script src="/assets/js/showcase.js" defer></script>\n')
    ribbon = re.search(r'<aside class="sc-preview".*?</aside>', old, re.S)
    main = old[old.index(">", old.index("<main")) + 1:old.index("</main>")]
    tail = old[old.index("</main>") + len("</main>"):old.index("<footer")]            # the lightbox <dialog> sits after </main>
    body = ('<body class="ds ds--salon work-page">\n<a class="skip" href="#main">%s</a>\n%s\n%s\n<main id="main" class="work">\n%s\n</main>\n%s\n%s\n<div class="book-bar"><a class="btn" href="%s">%s</a></div>\n</body>\n</html>\n'
            % (e(c.w["skip"]), ribbon.group(0) if ribbon else "", header(c, None, False, twin=twin, work_here=gallery), main, tail if "<dialog" in tail else "", footer(c, legal), c.book_home, e(c.w["book_long"])))
    return head + "</head>\n" + body
