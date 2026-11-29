"""design_academy.py — the academy in the design system: a first slice, for approval (round D5).

Three pages, each in English and Welsh, written by a PREVIEW build only, at addresses of their
own so that no live academy page is replaced until Mark has seen them:

    /design/academy/                the home page: one H1, four audience buttons, the next CPD dates
    /design/academy/courses/        every course as a card, with filters
    /design/academy/cpd-calendar/   the 2027 CPD dates as a list grouped by month

Built from Mark's research ("Design Teardown and Build Direction", docs/RESEARCH-design-teardown.md)
and the plan's section 6: organised by audience and by course, navy to structure the page, Deep
heather for what is interactive, the same heavy type as the salon.

ONE SOURCE FOR EVERY FACT. CPD courses, dates, lengths and prices are _data/cpd-2027.json through
cpd.py; the three diplomas are _data/courses.json. Nothing here types a date or a price. The
research's own warning is the reason: the site it admires says 21 months in one place and 15 in
another on the same page.
"""
import html
import json
import os
import re

import cpd
import showcase

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
PATHS = {"home": {"en": "/", "cy": "/cy/"}, "courses": {"en": "/courses/", "cy": "/cy/cyrsiau/"}, "calendar": {"en": "/courses/cpd-calendar/", "cy": "/cy/cyrsiau/calendr-dpp/"}}
KEYS = {"home": "home", "courses": "courses", "cpd-calendar": "calendar"}          # pages.json key -> the page here
UNIT_BASE = {"en": "/design/academy/courses/", "cy": "/cy/design/academy/courses/"}   # the CPD course pages: still preview only
REAL = {"apprenticeships": {"en": "/apprenticeships/", "cy": "/cy/prentisiaethau/"}, "for_salons": {"en": "/for-salons/", "cy": "/cy/i-salonau/"}, "funding": {"en": "/funding/", "cy": "/cy/ffioedd-a-chyllid/"},
        "about": {"en": "/about/", "cy": "/cy/amdanom/"}, "contact": {"en": "/contact/", "cy": "/cy/cysylltu/"}, "salon": {"en": "/salon/", "cy": "/cy/salon/"}, "privacy": {"en": "/privacy/", "cy": "/cy/preifatrwydd/"}}
MONTHS = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          "cy": ["Ionawr", "Chwefror", "Mawrth", "Ebrill", "Mai", "Mehefin", "Gorffennaf", "Awst", "Medi", "Hydref", "Tachwedd", "Rhagfyr"]}
DAYS_CY = {"Monday": "Dydd Llun", "Tuesday": "Dydd Mawrth", "Wednesday": "Dydd Mercher", "Thursday": "Dydd Iau", "Friday": "Dydd Gwener"}
e = html.escape

T = {
 "en": {
  "skip": "Skip to the page", "brand_small": "Academy", "menu": "Menu", "main": "Main", "other": "Cymraeg", "find": "Find a course",
  "nav": [("courses", "Courses"), ("calendar", "CPD calendar"), ("apprenticeships", "Apprenticeships"), ("for_salons", "For salon owners"), ("salon", "Our Salon"), ("contact", "Contact")],
  "eyebrow": "Hairdressing training · St Asaph", "h1": "Train for the salon floor.", "line": "Diplomas, CPD and apprenticeships, taught in a working training salon.",
  "audience_h": "Where would you like to start?", "audience": [("Start a career", "Level 2 and Level 3 diplomas", "courses", "?who=new"), ("Develop as a stylist", "CPD for qualified stylists", "courses", "?who=qualified"), ("Train my team", "CPD and apprentices for salon owners", "for_salons", ""), ("Apprenticeships", "Earn while you learn", "apprenticeships", "")],
  "next_h": "Next CPD dates", "all_dates": "See every date", "families_h": "What we teach",
  "families": [("Diplomas", "Level 2 and Level 3, for a career in hair or barbering.", "courses", "?type=diploma"), ("CPD units", "One to ten days, for qualified stylists.", "courses", "?type=cpd"), ("Apprenticeships", "Work in a salon and train with us.", "apprenticeships", "")],
  "salon_h": "Learn in a working salon", "salon_p": "Our learners work on real clients in the academy’s own training salon, with a qualified educator checking every appointment.", "salon_a": "See the salon", "illus": "This photograph is for illustration. It is not the work of an academy learner.",
  "status_h": "Where we are with approval", "status_p": "VTCT centre approval is in progress. Until it is granted, our CPD masterclasses are mapped to VTCT unit standards and are not yet regulated qualifications. We will say so here the day that changes.",
  "faq_h": "Questions", "faq": [("Who are the courses for?", "Adults starting a career in hair or barbering, and qualified stylists adding a skill."), ("Where do you teach?", "In St Asaph, Denbighshire, in the academy’s own training salon. There is free parking."), ("How many learners are in a group?", "{seats} at most on each CPD course."), ("How do I pay?", "Fees and the ways to pay are on the fees and funding page.")],
  "fees": "Fees and funding",
  "courses_h1": "Courses", "courses_line": "Every course we run, in one place.", "calendar_h1": "CPD calendar 2027", "calendar_line": "Every date, with its length and price.",
  "f_who": "Who it is for", "f_type": "Type", "f_length": "Length", "f_day": "Day", "f_price": "Price",
  "who_new": "New to hair", "who_qualified": "Qualified stylist", "type_diploma": "Diploma", "type_cpd": "CPD unit", "len_short": "1 day", "len_mid": "5 to 10 days", "len_long": "Many weeks", "p_low": "Under £450", "p_mid": "£450 to £650", "p_high": "Over £650", "p_ask": "See fees",
  "count_one": "Showing {n} course of {total}", "count_many": "Showing {n} courses of {total}", "clear": "Clear filters", "none": "No course matches all of those. Clear a filter to see more.", "filters": "Filter the courses",
  "c_length": "Length", "c_next": "Next start", "c_price": "Price", "c_places": "Group size", "days": lambda n: "1 day" if n == 1 else "%d days" % n, "tag_cpd": "CPD · Level {n}", "tag_dip": "Diploma · Level {n}", "up_to": "up to {n}", "see_fees": "See fees and funding", "ask": "Ask us",
  "col_date": "Starts", "col_course": "Course", "col_length": "Length", "col_price": "Price", "col_places": "Group size", "details": "Details", "interest": "Register interest",
  "glance_h": "At a glance", "g_level": "Level", "g_hours": "Hours", "g_glh": "Guided learning hours", "g_assess": "Assessment", "g_need": "What you need", "g_includes": "Price note", "hours": "9am to 5pm, plus guided distance learning", "level_award": "Level {n} (Award)", "level_n": "Level {n}",
  "dates_h": "Dates in 2027", "dates_cap": "Dates for {c}", "col_days": "Every date", "col_day": "Day", "back": "All courses", "more_h": "What the course covers", "more_a": "Read the full course page", "who_cpd": "For qualified stylists.", "who_open": "Open to everyone. No qualification needed.", "month_cap": "CPD courses starting in {m}", "chips": "Show",
  "f_academy": "The academy", "f_salon": "The salon", "f_contact": "Contact", "about": "About", "privacy": "Privacy", "salon_home": "The training salon", "salon_prices": "Services and prices",
  "proto": "A CPD course page in the new design, for approval. It is not on the live site.",
 },
 "cy": {
  "skip": "Neidio i’r dudalen", "brand_small": "Academi", "menu": "Dewislen", "main": "Prif", "other": "English", "find": "Dod o hyd i gwrs",
  "nav": [("courses", "Cyrsiau"), ("calendar", "Calendr DPP"), ("apprenticeships", "Prentisiaethau"), ("for_salons", "I berchnogion salon"), ("salon", "Ein Salon"), ("contact", "Cysylltu")],
  "eyebrow": "Hyfforddiant trin gwallt · Llanelwy", "h1": "Hyfforddwch ar gyfer llawr y salon.", "line": "Diplomâu, DPP a phrentisiaethau, wedi’u dysgu mewn salon hyfforddi sy’n gweithio.",
  "audience_h": "Ble hoffech chi ddechrau?", "audience": [("Dechrau gyrfa", "Diplomâu Lefel 2 a Lefel 3", "courses", "?who=new"), ("Datblygu fel steilydd", "DPP i steilwyr cymwysedig", "courses", "?who=qualified"), ("Hyfforddi fy nhîm", "DPP a phrentisiaid i berchnogion salon", "for_salons", ""), ("Prentisiaethau", "Ennill wrth ddysgu", "apprenticeships", "")],
  "next_h": "Dyddiadau DPP nesaf", "all_dates": "Gweld pob dyddiad", "families_h": "Yr hyn rydym yn ei ddysgu",
  "families": [("Diplomâu", "Lefel 2 a Lefel 3, ar gyfer gyrfa mewn gwallt neu farbro.", "courses", "?type=diploma"), ("Unedau DPP", "Un i ddeg diwrnod, i steilwyr cymwysedig.", "courses", "?type=cpd"), ("Prentisiaethau", "Gweithio mewn salon a hyfforddi gyda ni.", "apprenticeships", "")],
  "salon_h": "Dysgu mewn salon sy’n gweithio", "salon_p": "Mae ein dysgwyr yn gweithio ar gleientiaid go iawn yn salon hyfforddi’r academi ei hun, gydag addysgwr cymwysedig yn gwirio pob apwyntiad.", "salon_a": "Gweld y salon", "illus": "Mae’r ffotograff hwn at ddibenion darlunio. Nid gwaith dysgwr yr academi ydyw.",
  "status_h": "Ble rydym ni gyda chymeradwyaeth", "status_p": "Mae cymeradwyaeth canolfan VTCT ar y gweill. Hyd nes y caiff ei rhoi, mae ein dosbarthiadau meistr DPP wedi’u mapio i safonau unedau VTCT ac nid ydynt eto’n gymwysterau rheoledig. Byddwn yn dweud hynny yma y diwrnod y bydd hynny’n newid.",
  "faq_h": "Cwestiynau", "faq": [("I bwy mae’r cyrsiau?", "Oedolion sy’n dechrau gyrfa mewn gwallt neu farbro, a steilwyr cymwysedig sy’n ychwanegu sgìl."), ("Ble rydych chi’n dysgu?", "Yn Llanelwy, Sir Ddinbych, yn salon hyfforddi’r academi ei hun. Mae parcio am ddim."), ("Faint o ddysgwyr sydd mewn grŵp?", "{seats} ar y mwyaf ar bob cwrs DPP."), ("Sut ydw i’n talu?", "Mae’r ffioedd a’r ffyrdd o dalu ar y dudalen ffioedd a chyllid.")],
  "fees": "Ffioedd a chyllid",
  "courses_h1": "Cyrsiau", "courses_line": "Pob cwrs rydym yn ei gynnal, mewn un lle.", "calendar_h1": "Calendr DPP 2027", "calendar_line": "Pob dyddiad, gyda’i hyd a’i bris.",
  "f_who": "I bwy mae", "f_type": "Math", "f_length": "Hyd", "f_day": "Diwrnod", "f_price": "Pris",
  "who_new": "Newydd i wallt", "who_qualified": "Steilydd cymwysedig", "type_diploma": "Diploma", "type_cpd": "Uned DPP", "len_short": "1 diwrnod", "len_mid": "5 i 10 diwrnod", "len_long": "Wythnosau lawer", "p_low": "Dan £450", "p_mid": "£450 i £650", "p_high": "Dros £650", "p_ask": "Gweld y ffioedd",
  "count_one": "Yn dangos {n} cwrs o {total}", "count_many": "Yn dangos {n} cwrs o {total}", "clear": "Clirio’r hidlwyr", "none": "Nid oes cwrs yn cyfateb i’r rheini i gyd. Cliriwch hidlydd i weld mwy.", "filters": "Hidlo’r cyrsiau",
  "c_length": "Hyd", "c_next": "Dechrau nesaf", "c_price": "Pris", "c_places": "Maint y grŵp", "days": lambda n: "1 diwrnod" if n == 1 else "%d diwrnod" % n, "tag_cpd": "DPP · Lefel {n}", "tag_dip": "Diploma · Lefel {n}", "up_to": "hyd at {n}", "see_fees": "Gweld ffioedd a chyllid", "ask": "Gofynnwch i ni",
  "col_date": "Yn dechrau", "col_course": "Cwrs", "col_length": "Hyd", "col_price": "Pris", "col_places": "Maint y grŵp", "details": "Manylion", "interest": "Cofrestru diddordeb",
  "glance_h": "Cipolwg", "g_level": "Lefel", "g_hours": "Oriau", "g_glh": "Oriau dysgu dan arweiniad", "g_assess": "Asesu", "g_need": "Beth sydd ei angen arnoch", "g_includes": "Nodyn pris", "hours": "9am i 5pm, ynghyd â dysgu o bell dan arweiniad", "level_award": "Lefel {n} (Dyfarniad)", "level_n": "Lefel {n}",
  "dates_h": "Dyddiadau yn 2027", "dates_cap": "Dyddiadau ar gyfer {c}", "col_days": "Pob dyddiad", "col_day": "Diwrnod", "back": "Pob cwrs", "more_h": "Beth mae’r cwrs yn ei gynnwys", "more_a": "Darllen tudalen lawn y cwrs", "who_cpd": "I steilwyr cymwysedig.", "who_open": "Ar agor i bawb. Nid oes angen cymhwyster.", "month_cap": "Cyrsiau DPP sy’n dechrau ym mis {m}", "chips": "Dangos",
  "f_academy": "Yr academi", "f_salon": "Y salon", "f_contact": "Cysylltu", "about": "Amdanom", "privacy": "Preifatrwydd", "salon_home": "Y salon hyfforddi", "salon_prices": "Gwasanaethau a phrisiau",
  "proto": "Tudalen cwrs DPP yn y dyluniad newydd, i’w chymeradwyo. Nid yw ar y wefan fyw.",
 },
}


def diplomas():
    return json.load(open(os.path.join(REPO, "_data", "courses.json"), encoding="utf-8"))["diplomas"]


def interest(loc, title, start=None, cls="btn"):
    """The 'Register interest' button for one course: the contact form, with the course (and its start) already written in."""
    from urllib.parse import urlencode
    q = {"enquiry": "cpd", "course": title}
    if start: q["start"] = cpd.long_date(start, loc)
    return '<a class="%s interest" href="%s?%s#register">%s<span class="visually-hidden">: %s</span></a>' % (cls, REAL["contact"][loc], e(urlencode(q)), e(T[loc]["interest"]), e(title))


def link(key, loc, query=""):
    return (PATHS[key][loc] if key in PATHS else REAL[key][loc]) + query


def header(loc, key, twin=None):
    t = T[loc]; other = "cy" if loc == "en" else "en"
    def nav():
        items = ['<li><a class="nav-link" href="%s"%s>%s</a></li>' % (link(k, loc), ' aria-current="page"' if k == key and not twin else "", e(lab)) for k, lab in t["nav"]]
        items.append('<li><a class="lang-switch" href="%s" lang="%s" hreflang="%s">%s</a></li>' % (twin or PATHS[key][other], other, "cy" if other == "cy" else "en-GB", e(t["other"])))
        return '<nav class="site-nav" aria-label="%s"><ul>%s</ul></nav>' % (t["main"], "".join(items))
    return ('<header class="site-header site-header--navy"><div class="wrap"><div class="bar"><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a>%s'
            '<details class="nav-toggle"><summary>%s</summary>%s</details><a class="btn btn--book btn--gold" href="%s">%s</a></div></div></header>') % (PATHS["home"][loc], e(t["brand_small"]), nav(), e(t["menu"]), nav(), PATHS["courses"][loc], e(t["find"]))


def footer(loc, legal):
    t = T[loc]; li = lambda href, lab: '<li><a href="%s">%s</a></li>' % (href, e(lab))
    col = lambda h, links: "<div><h2>%s</h2><ul>%s</ul></div>" % (e(h), links)
    return ('<footer class="site-footer site-footer--navy"><div class="wrap"><div class="cols"><div><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a></div>%s%s%s</div>'
            '<div class="legal"><p>%s</p></div></div></footer>') % (PATHS["home"][loc], e(t["brand_small"]),
            col(t["f_academy"], "".join(li(link(k, loc), lab) for k, lab in t["nav"][:4]) + li(link("funding", loc), t["fees"]) + li(link("about", loc), t["about"])),
            col(t["f_salon"], li(link("salon", loc), t["salon_home"]) + li(link("salon", loc) + ("prices/" if loc == "en" else "prisiau/"), t["salon_prices"])),
            col(t["f_contact"], li(link("contact", loc), t["nav"][-1][1]) + li(link("privacy", loc), t["privacy"])), legal)


def records(loc):
    """Every course as one record: the three diplomas, then one for each CPD unit with its next start."""
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}; out = []
    for d in diplomas():
        out.append({"id": d["id"], "type": "diploma", "who": d["who"], "level": d["level"], "title": d["title"][loc], "line": d["line"][loc], "href": d["path"][loc], "length": d["length"][loc], "band": "long",
                    "day": "", "next": None, "price": None, "seats": None})
    seen = {}
    for c in sorted(data["cohorts"], key=lambda c: c["dates"][0]):
        if c["unit"] in seen: continue
        seen[c["unit"]] = True
        days = sorted({strands[x["strand"]]["weekday"] for x in data["cohorts"] if x["unit"] == c["unit"]})
        out.append({"id": c["unit"].lower(), "type": "cpd", "who": "qualified", "level": c["level"], "title": html.unescape(cpd.title(c, loc)), "line": (" · ".join(DAYS_CY[d] if loc == "cy" else d + "s" for d in days)), "href": cpd.page_for(c, loc),
                    "length": t["days"](c["days"]), "band": "short" if c["days"] <= 1 else "mid", "day": " ".join(d.lower() for d in days), "next": c["dates"][0], "price": c["price"], "seats": data["seats_per_cohort"]})
    return out


def card(r, loc):
    t = T[loc]; band = "ask" if r["price"] is None else "low" if r["price"] < 450 else "mid" if r["price"] <= 650 else "high"
    tag = (t["tag_dip"] if r["type"] == "diploma" else t["tag_cpd"]).replace("{n}", str(r["level"]))
    rows = '<dt>%s</dt><dd>%s</dd>' % (t["c_length"], e(r["length"]))
    if r["next"]: rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_next"], e(cpd.long_date(r["next"], loc)))
    rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_price"], ('<span class="price">£%s</span>' % r["price"]) if r["price"] is not None else e(t["p_ask"]))
    if r["seats"]: rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_places"], e(t["up_to"].replace("{n}", str(r["seats"]))))
    return ('<li class="card" data-course data-who="%s" data-type="%s" data-length="%s" data-day="%s" data-price="%s"><span class="tag">%s</span><h3><a href="%s">%s</a></h3><p>%s</p><dl>%s</dl>%s</li>'
            % (r["who"], r["type"], r["band"], r["day"], band, e(tag), e(r["href"]), e(r["title"]), e(r["line"]), rows, interest(loc, r["title"], r["next"]) if r["type"] == "cpd" else ""))


def filters(loc, recs):
    t = T[loc]; data = cpd.load()
    def chips(nm, opts): return '<fieldset><legend>%s</legend><div class="chips">%s</div></fieldset>' % (e(t["f_" + nm]), "".join('<span class="chip"><input type="checkbox" id="f-%s-%s" name="%s" value="%s"><label for="f-%s-%s">%s</label></span>' % (nm, v, nm, v, nm, v, e(lab)) for v, lab in opts))
    days = [(s["weekday"].lower(), DAYS_CY[s["weekday"]] if loc == "cy" else s["weekday"]) for s in data["strands"]]
    return ('<div class="filters" role="group" data-filter-set="#course-cards" data-no-results="#no-courses" aria-label="%s">%s%s%s%s%s<div class="filter-foot"><p class="count" role="status" aria-live="polite" data-one="%s" data-many="%s"></p>'
            '<button type="button" class="clear">%s</button></div></div>') % (e(t["filters"]), chips("who", [("new", t["who_new"]), ("qualified", t["who_qualified"])]), chips("type", [("diploma", t["type_diploma"]), ("cpd", t["type_cpd"])]),
            chips("length", [("short", t["len_short"]), ("mid", t["len_mid"]), ("long", t["len_long"])]), chips("day", days), chips("price", [("low", t["p_low"]), ("mid", t["p_mid"]), ("high", t["p_high"]), ("ask", t["p_ask"])]), e(t["count_one"]), e(t["count_many"]), e(t["clear"]))


def page_top(loc, h1, line):
    return '<section class="page-top on-navy"><div class="wrap"><p class="eyebrow">%s</p><h1 class="display-l">%s</h1><p class="hero-line">%s</p></div></section>' % (e(T[loc]["eyebrow"]), e(h1), e(line))


def home(loc):
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}
    aud = "".join('<li><a class="audience" href="%s"><span class="audience-h">%s</span><span class="audience-p">%s</span></a></li>' % (link(k, loc, q), e(a), e(b)) for a, b, k, q in t["audience"])
    upcoming = sorted(data["cohorts"], key=lambda c: c["dates"][0])[:3]
    nxt = "".join('<li class="card"><span class="tag">%s</span><h3><a href="%s">%s</a></h3><dl><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd><span class="price">£%s</span></dd></dl>%s</li>'
                  % (e(t["tag_cpd"].replace("{n}", str(c["level"]))), e(cpd.page_for(c, loc)), e(html.unescape(cpd.title(c, loc))), t["c_next"], e(cpd.long_date(c["dates"][0], loc)), t["c_length"], t["days"](c["days"]), t["c_price"], c["price"], interest(loc, html.unescape(cpd.title(c, loc)), c["dates"][0])) for c in upcoming)
    fam = "".join('<li class="card"><h3><a href="%s">%s</a></h3><p>%s</p></li>' % (link(k, loc, q), e(a), e(b)) for a, b, k, q in t["families"])
    faq = "".join('<details><summary>%s</summary><div class="answer"><p>%s</p></div></details>' % (e(q), e(a).replace("{seats}", str(data["seats_per_cohort"]))) for q, a in t["faq"])
    sec = lambda ident, h, body, cls="": '<section class="section %s" id="%s" aria-labelledby="%s-h"><div class="wrap"><h2 id="%s-h">%s</h2>%s</div></section>' % (cls, ident, ident, ident, e(h), body)
    return ('<section class="page-top page-top--home on-navy"><div class="wrap"><p class="eyebrow">%s</p><h1 class="display-xl">%s</h1><p class="hero-line">%s</p><h2 class="visually-hidden">%s</h2><ul class="audiences">%s</ul></div></section>'
            % (e(t["eyebrow"]), e(t["h1"]), e(t["line"]), e(t["audience_h"]), aud)
            + sec("next", t["next_h"], '<ul class="cards block">%s</ul><p class="block-s"><a class="btn btn--secondary" href="%s">%s</a></p>' % (nxt, PATHS["calendar"][loc], e(t["all_dates"])))
            + sec("families", t["families_h"], '<ul class="cards block">%s</ul>' % fam, "section--white")
            + '<section class="section" id="salon" aria-labelledby="salon-h"><div class="wrap"><div class="split"><figure class="illus">%s<figcaption>%s</figcaption></figure><div><h2 id="salon-h">%s</h2><p>%s</p><p><a class="btn btn--secondary" href="%s">%s</a></p></div></div></div></section>' % (showcase.picture("salon-colour-01", loc, "(max-width: 800px) 100vw, 50vw"), e(t["illus"]), e(t["salon_h"]), e(t["salon_p"]), link("salon", loc), e(t["salon_a"]))
            + sec("status", t["status_h"], '<p class="lede">%s</p>' % e(t["status_p"]), "on-heather")
            + sec("faq", t["faq_h"], '<div class="faq block">%s</div><p class="block-s"><a href="%s">%s</a></p>' % (faq, link("funding", loc), e(t["fees"]))))


def courses(loc):
    t = T[loc]; recs = records(loc)
    return page_top(loc, t["courses_h1"], t["courses_line"]) + '<section class="section"><div class="wrap">%s<ul class="cards" id="course-cards">%s</ul><p class="no-results" id="no-courses" hidden>%s</p></div></section>' % (filters(loc, recs), "".join(card(r, loc) for r in recs), e(t["none"]))


def calendar(loc):
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}; by = {}
    for c in sorted(data["cohorts"], key=lambda c: c["dates"][0]): by.setdefault(c["dates"][0][:7], []).append(c)
    blocks = []
    for ym, group in by.items():
        month = "%s %s" % (MONTHS[loc][int(ym[5:]) - 1], ym[:4])
        rows = "".join('<tr><td data-label="%s">%s</td><th scope="row"><a href="%s">%s</a></th><td data-label="%s">%s · %s</td><td class="num" data-label="%s"><span class="price">£%s</span></td><td class="num" data-label="%s">%s</td><td class="book-cell">%s</td></tr>'
                       % (t["col_date"], e(cpd.long_date(c["dates"][0], loc)), e(cpd.page_for(c, loc)), e(html.unescape(cpd.title(c, loc))), t["col_length"], t["days"](c["days"]), e(DAYS_CY[strands[c["strand"]]["weekday"]] if loc == "cy" else strands[c["strand"]]["weekday"] + "s"),
                          t["col_price"], c["price"], t["col_places"], e(t["up_to"].replace("{n}", str(data["seats_per_cohort"]))), interest(loc, html.unescape(cpd.title(c, loc)), c["dates"][0], "btn btn--small")) for c in group)
        blocks.append('<div class="month" id="m-%s"><h2>%s</h2><table class="matrix calendar"><caption class="visually-hidden">%s</caption><thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col" class="num">%s</th><th scope="col" class="num">%s</th><th scope="col"><span class="visually-hidden">%s</span></th></tr></thead><tbody>%s</tbody></table></div>'
                      % (ym, e(month), e(t["month_cap"].replace("{m}", month)), t["col_date"], t["col_course"], t["col_length"], t["col_price"], t["col_places"], t["interest"], rows))
    chips = '<nav class="tabs" aria-label="%s"><ul>%s</ul></nav>' % (e(t["chips"]), "".join('<li><a href="#m-%s">%s</a></li>' % (ym, MONTHS[loc][int(ym[5:]) - 1]) for ym in by))
    return page_top(loc, t["calendar_h1"], t["calendar_line"]) + '<section class="section"><div class="wrap">%s%s<p class="block-s"><a href="%s">%s</a></p></div></section>' % (chips, "".join(blocks), link("funding", loc), e(t["fees"]))


def unit_path(unit, loc):
    return UNIT_BASE[loc] + unit.lower() + "/"


def unit_page(unit, loc):
    """One CPD course: the facts, every date with its own Register interest button, and the way on to the full description."""
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}
    group = sorted([c for c in data["cohorts"] if c["unit"] == unit], key=lambda c: c["dates"][0]); c = group[0]
    name = html.unescape(cpd.title(c, loc)); tx = lambda v: html.unescape(cpd.text(v, loc))
    level = (t["level_award"] if c.get("award") else t["level_n"]).replace("{n}", str(c["level"]))
    facts = [(t["g_level"], level), (t["c_length"], t["days"](c["days"])), (t["g_hours"], t["hours"]), (t["g_glh"], str(c["glh"])), (t["c_places"], t["up_to"].replace("{n}", str(data["seats_per_cohort"]))),
             (t["g_assess"], tx(c["assessment_en"])), (t["g_need"], tx(c["requirement_en"]))]
    if c.get("price_note_en"): facts.append((t["g_includes"], tx(c["price_note_en"])))
    glance = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), e(v)) for k, v in facts)
    rows = "".join('<tr><th scope="row">%s</th><td data-label="%s">%s</td><td data-label="%s">%s</td><td class="num" data-label="%s"><span class="price">£%s</span></td><td class="book-cell">%s</td></tr>'
                   % (e(cpd.long_date(x["dates"][0], loc)), t["col_day"], e(DAYS_CY[strands[x["strand"]]["weekday"]] if loc == "cy" else strands[x["strand"]]["weekday"] + "s"), t["col_days"], html.unescape(cpd.date_run(x["dates"], loc)).replace("&middot;", "·"),
                      t["col_price"], x["price"], interest(loc, name, x["dates"][0], "btn btn--small")) for x in group)
    table = ('<table class="matrix calendar course-dates"><caption class="visually-hidden">%s</caption><thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col" class="num">%s</th><th scope="col"><span class="visually-hidden">%s</span></th></tr></thead><tbody>%s</tbody></table>'
             % (e(t["dates_cap"].replace("{c}", name)), t["col_date"], t["col_day"], t["col_days"], t["col_price"], t["interest"], rows))
    top = ('<section class="page-top on-navy"><div class="wrap"><p class="eyebrow">%s</p><h1 class="display-l">%s</h1><p class="hero-line">%s %s · <span class="price">£%s</span></p><p class="block-s">%s</p></div></section>'
           % (e(t["tag_cpd"].replace("{n}", str(c["level"]))), e(name), e(t["who_open"] if c.get("award") else t["who_cpd"]), e(t["days"](c["days"])), c["price"], interest(loc, name, c["dates"][0])))
    return (top + '<section class="section"><div class="wrap"><h2>%s</h2><dl class="glance block-s">%s</dl></div></section>' % (e(t["glance_h"]), glance)
            + '<section class="section section--white"><div class="wrap"><h2>%s</h2><div class="block-s">%s</div></div></section>' % (e(t["dates_h"]), table)
            + '<section class="section"><div class="wrap"><h2>%s</h2><p class="block-s"><a class="btn btn--secondary" href="%s">%s</a></p><p class="block-s"><a href="%s">%s</a> · <a href="%s">%s</a></p></div></section>'
              % (e(t["more_h"]), e(cpd.page_for(c, loc)), e(t["more_a"]), PATHS["courses"][loc], e(t["back"]), link("funding", loc), e(t["fees"])))


def units():
    return sorted({c["unit"] for c in cpd.load()["cohorts"]})


BODIES = {"home": home, "courses": courses, "calendar": calendar}
TITLES = {"home": "h1", "courses": "courses_h1", "calendar": "calendar_h1"}


def page(key, loc, ribbon, legal, unit=None):
    t = T[loc]; other = "cy" if loc == "en" else "en"; lang = "en-GB" if loc == "en" else "cy"
    if unit:
        c = [x for x in cpd.load()["cohorts"] if x["unit"] == unit][0]
        title, twin, body = html.unescape(cpd.title(c, loc)), unit_path(unit, other), unit_page(unit, loc)
    else:
        title, twin, body = t[TITLES[key]], PATHS[key][other], BODIES[key](loc)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} — Clwydian Academy</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#14213D">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" hreflang="{"cy" if loc == "en" else "en-GB"}" href="{twin}">
<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/design.css">
<script src="/assets/js/design.js" defer></script>
</head>
<body class="ds ds--academy academy-{key}">
<a class="skip" href="#main">{e(t["skip"])}</a>
{ribbon}
<p class="proto-note">{e(t["proto"])}</p>
{header(loc, key, twin if unit else None)}
<main id="main">
{body}
</main>
{footer(loc, legal)}
</body>
</html>
'''


def restyle(old, key, loc, legal):
    """A LIVE academy page in the design system: the old page's <head> (title, description, canonical,
    hreflang, robots, structured data) on the new stylesheet, and a wholly new <body>."""
    t = T[loc]; k = KEYS[key]
    head = old[:old.index("</head>")]
    head = re.sub(r'\s*<link rel="(?:stylesheet|preload)"[^>]*(?:/assets/css/|/assets/fonts/)[^>]*>', "", head)
    head = re.sub(r'\s*<noscript><link rel="stylesheet"[^>]*></noscript>', "", head)
    head = re.sub(r'\s*<script(?![^>]*application/ld\+json)[^>]*>.*?</script>', "", head, flags=re.S)
    head += ('\n<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="/assets/css/design.css">\n<script src="/assets/js/design.js" defer></script>\n')
    ribbon = re.search(r'<aside class="sc-preview".*?</aside>', old, re.S)
    return (head + "</head>\n" + '<body class="ds ds--academy academy-%s">\n<a class="skip" href="#main">%s</a>\n%s\n%s\n<main id="main">\n%s\n</main>\n%s\n</body>\n</html>\n'
            % (k, e(t["skip"]), ribbon.group(0) if ribbon else "", header(loc, k), BODIES[k](loc), footer(loc, legal)))


def build(out, write, ribbon, legal):
    """Preview only: the CPD course pages, which are not yet on the live site."""
    for unit in units():
        for loc in ("en", "cy"):
            write(unit_path(unit, loc).strip("/") + "/index.html", page("courses", loc, ribbon, legal[loc], unit=unit))
    print("built", len(units()), "CPD course pages x2 (academy in the new design, preview only)")
