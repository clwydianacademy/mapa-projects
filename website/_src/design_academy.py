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
import salon_design
import showcase

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
PATHS = {"home": {"en": "/", "cy": "/cy/"}, "courses": {"en": "/courses/", "cy": "/cy/cyrsiau/"}, "calendar": {"en": "/courses/cpd-calendar/", "cy": "/cy/cyrsiau/calendr-dpp/"}}
KEYS = {"home": "home", "courses": "courses", "cpd-calendar": "calendar"}          # pages.json key -> the page here
UNIT_BASE = {"en": "/design/academy/courses/", "cy": "/cy/design/academy/courses/"}   # the CPD course pages: still preview only
REAL = {"apprenticeships": {"en": "/apprenticeships/", "cy": "/cy/prentisiaethau/"}, "for_salons": {"en": "/for-salons/", "cy": "/cy/i-salonau/"}, "funding": {"en": "/funding/", "cy": "/cy/ffioedd-a-chyllid/"},
        "about": {"en": "/about/", "cy": "/cy/amdanom/"}, "contact": {"en": "/contact/", "cy": "/cy/cysylltu/"}, "salon": {"en": "/salon/", "cy": "/cy/salon/"}, "privacy": {"en": "/privacy/", "cy": "/cy/preifatrwydd/"}}
REAL["guides"] = {"en": "/guides/", "cy": "/cy/canllawiau/"}
MONTHS = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
          "cy": ["Ionawr", "Chwefror", "Mawrth", "Ebrill", "Mai", "Mehefin", "Gorffennaf", "Awst", "Medi", "Hydref", "Tachwedd", "Rhagfyr"]}
DAYS_CY = {"Monday": "Dydd Llun", "Tuesday": "Dydd Mawrth", "Wednesday": "Dydd Mercher", "Thursday": "Dydd Iau", "Friday": "Dydd Gwener"}
e = html.escape
WORK_ON = False     # set by the build: with the showcase on, the nav gains the learner-work page
REAL["work"] = {"en": "/work/", "cy": "/cy/gwaith/"}

T = {
 "en": {
  "skip": "Skip to the page", "brand_small": "Academy", "menu": "Menu", "main": "Main", "other": "Cymraeg", "find": "Find a course",
  "nav": [("courses", "Courses"), ("calendar", "CPD calendar"), ("apprenticeships", "Apprenticeships"), ("for_salons", "For salon owners"), ("salon", "Our Salon"), ("contact", "Contact")],
  "eyebrow": "Hairdressing training · St Asaph", "h1": "Train for the salon floor.", "line": "Diplomas, CPD and apprenticeships, taught in a working training salon.",
  "audience_h": "Where would you like to start?", "audience": [("Start a career", "Level 2 and Level 3 diplomas", "courses", "?who=new"), ("Develop as a stylist", "CPD for qualified stylists", "courses", "?who=qualified"), ("Train my team", "CPD and apprentices for salon owners", "for_salons", ""), ("Apprenticeships", "Earn while you learn", "apprenticeships", "")],
  "next_h": "Next CPD dates", "all_dates": "See every date", "families_h": "What we teach",
  "families": [("Diplomas", "Level 2 and Level 3, for a career in hair or barbering.", "courses", "?type=diploma"), ("CPD units", "One to ten days, for qualified stylists.", "courses", "?type=cpd"), ("Apprenticeships", "Work in a salon and train with us.", "apprenticeships", "")],
  "salon_h": "Learn in a working salon", "salon_p": "Our learners work on real clients in the academy’s own training salon, with a qualified educator checking every appointment.", "salon_a": "See the salon", "illus": "This photograph is for illustration. It is not the work of an academy learner.", "illus_all": "The photographs on this page are for illustration. They are not the work of academy learners.",
  "trust": ["VTCT Approved Centre", "Groups of up to {seats}", "Taught in a working salon", "Daytime and evening courses", "Free parking"],
  "menu_dip": "Diplomas", "menu_cpd": "CPD courses", "menu_more": "More", "menu_all": "All courses",
  "how_h": "How it works", "steps": [("Choose a course", "Every course is listed with its dates, its length and its price."), ("Register your interest", "Tell us which course and which date. It takes two minutes."), ("We reply within two working days", "A person answers, by email, and confirms whether the place is free.")],
  "band_eyebrow": "The training salon", "close_h": "Ready when you are", "close_p": "Choose a course and register your interest.",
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
  "salon_h": "Dysgu mewn salon sy’n gweithio", "salon_p": "Mae ein dysgwyr yn gweithio ar gleientiaid go iawn yn salon hyfforddi’r academi ei hun, gydag addysgwr cymwysedig yn gwirio pob apwyntiad.", "salon_a": "Gweld y salon", "illus": "Mae’r ffotograff hwn at ddibenion darlunio. Nid gwaith dysgwr yr academi ydyw.", "illus_all": "Mae’r ffotograffau ar y dudalen hon at ddibenion darlunio. Nid gwaith dysgwyr yr academi ydynt.",
  "trust": ["Canolfan Gymeradwy VTCT", "Grwpiau o hyd at {seats}", "Dysgu mewn salon sy’n gweithio", "Cyrsiau dydd a min nos", "Parcio am ddim"],
  "menu_dip": "Diplomâu", "menu_cpd": "Cyrsiau DPP", "menu_more": "Mwy", "menu_all": "Pob cwrs",
  "how_h": "Sut mae’n gweithio", "steps": [("Dewiswch gwrs", "Mae pob cwrs wedi’i restru gyda’i ddyddiadau, ei hyd a’i bris."), ("Cofrestrwch eich diddordeb", "Dywedwch wrthym pa gwrs a pha ddyddiad. Mae’n cymryd dau funud."), ("Rydym yn ateb o fewn dau ddiwrnod gwaith", "Mae person yn ateb, drwy e-bost, ac yn cadarnhau a yw’r lle’n rhydd.")],
  "band_eyebrow": "Y salon hyfforddi", "close_h": "Yn barod pan fyddwch chi", "close_p": "Dewiswch gwrs a chofrestrwch eich diddordeb.",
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


def header(loc, key, twin=None, here=False):
    t = T[loc]; other = "cy" if loc == "en" else "en"
    def nav():
        cur = lambda k: ((' aria-current="page"' if not twin or here else ' aria-current="true"') if k == key else "")
        # COURSES OPENS A PANEL: every course a row with a small picture beside it (Mark, 29 Nov 2026). Headings in the
        # display face, the points themselves in the text face. Every row is a real link, so it works with no script.
        row = lambda href, stem, name, note: ('<li><a class="menu-row" href="%s">%s<span class="menu-text"><span class="menu-name">%s</span><span class="menu-note">%s</span></span></a></li>'
                                              % (e(href), showcase.picture(stem, loc, "64px"), e(name), e(note)))
        recs = records(loc)
        dips = "".join(row(r["href"], r["photo"] or "salon-cut-01", r["title"], t["level_n"].replace("{n}", str(r["level"]))) for r in recs if r["type"] == "diploma")   # the level, not the length: a length here would print on every page, the barbering page among them
        cpds = "".join(row(r["href"], r["photo"] or "salon-cut-01", r["title"], "%s · £%s" % (r["length"], r["price"])) for r in recs if r["type"] == "cpd")
        # a row of picture cards across the top of the panel, then the points
        cards = "".join('<li><a class="menu-card" href="%s">%s<span>%s</span></a></li>' % (href, showcase.picture(stem, loc, "(max-width: 1320px) 60vw, 24vw"), e(lab))
                        for href, stem, lab in ((PATHS["courses"][loc], "salon-cut-01", t["menu_all"]), (PATHS["calendar"][loc], "salon-curl-01", t["nav"][1][1]), (link("salon", loc), "salon-blonde-01", t["nav"][4][1]), (link("funding", loc), "salon-waves-01", t["fees"])))
        panel = ('<li><details class="mega"><summary%s>%s</summary><div class="mega-panel"><div class="wrap"><ul class="menu-cards">%s</ul><div class="menu-cols">'
                 '<div><p class="menu-h">%s</p><ul class="menu-list">%s</ul></div><div class="menu-wide"><p class="menu-h">%s</p><ul class="menu-list menu-list--two">%s</ul></div>'
                 '</div></div></div></details></li>') % (cur("courses"), e(t["nav"][0][1]), cards, e(t["menu_dip"]), dips, e(t["menu_cpd"]), cpds)
        rest = t["nav"][1:-1] + ([("work", "Learner work" if loc == "en" else "Gwaith dysgwyr")] if WORK_ON else []) + t["nav"][-1:]
        # EVERY OTHER POINT HAS ITS PICTURE TOO (Mark, 29 Nov 2026): a round one beside the words in the Menu drawer; in the bar on a wide screen the picture is not shown
        NAV_PIC = {"calendar": "salon-curl-01", "apprenticeships": "salon-gents-01", "for_salons": "academy-styles-01", "salon": "salon-blonde-01", "contact": "salon-colour-01", "work": "salon-waves-01"}
        items = [panel] + ['<li><a class="nav-link nav-pic" href="%s"%s>%s<span>%s</span></a></li>' % (link(k, loc), cur(k), showcase.picture(NAV_PIC.get(k, "salon-cut-01"), loc, "64px"), e(lab)) for k, lab in rest]
        items.append('<li><a class="lang-switch" href="%s" lang="%s" hreflang="%s">%s</a></li>' % (twin or PATHS[key][other], other, "cy" if other == "cy" else "en-GB", e(t["other"])))
        return '<nav class="site-nav" aria-label="%s"><ul>%s</ul></nav>' % (t["main"], "".join(items))
    return ('<header class="site-header site-header--navy"><div class="wrap"><div class="bar"><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a>%s'
            '<details class="nav-toggle"><summary>%s</summary>%s</details><a class="btn btn--book btn--gold" href="%s">%s</a></div></div></header>') % (PATHS["home"][loc], e(t["brand_small"]), nav(), e(t["menu"]), nav(), PATHS["courses"][loc], e(t["find"]))


def footer(loc, legal):
    t = T[loc]; li = lambda href, lab: '<li><a href="%s">%s</a></li>' % (href, e(lab))
    col = lambda h, links: "<div><h2>%s</h2><ul>%s</ul></div>" % (e(h), links)
    return ('<footer class="site-footer site-footer--navy"><div class="wrap"><div class="cols"><div><a class="brand" href="%s"><img src="/assets/img/seal.svg" width="40" height="40" alt=""><span>Clwydian<small>%s</small></span></a></div>%s%s%s</div>'
            '<div class="legal"><p>%s</p></div></div></footer>') % (PATHS["home"][loc], e(t["brand_small"]),
            col(t["f_academy"], "".join(li(link(k, loc), lab) for k, lab in t["nav"][:4]) + li(link("funding", loc), t["fees"]) + li(link("about", loc), t["about"]) + li(link("guides", loc), "Guides" if loc == "en" else "Canllawiau")),
            col(t["f_salon"], li(link("salon", loc), t["salon_home"]) + li(link("salon", loc) + ("prices/" if loc == "en" else "prisiau/"), t["salon_prices"])),
            col(t["f_contact"], li(link("contact", loc), t["nav"][-1][1]) + li(link("privacy", loc), t["privacy"])), legal)


def records(loc):
    """Every course as one record: the three diplomas, then one for each CPD unit with its next start."""
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}; out = []
    for d in diplomas():
        out.append({"id": d["id"], "type": "diploma", "who": d["who"], "level": d["level"], "title": d["title"][loc], "line": d["line"][loc], "href": d["path"][loc], "length": d["length"][loc], "band": "long",
                    "day": "", "next": None, "price": None, "seats": None, "photo": photo_for(d["path"]["en"])})
    seen = {}
    for c in sorted(data["cohorts"], key=lambda c: c["dates"][0]):
        if c["unit"] in seen: continue
        seen[c["unit"]] = True
        days = sorted({strands[x["strand"]]["weekday"] for x in data["cohorts"] if x["unit"] == c["unit"]})
        out.append({"id": c["unit"].lower(), "type": "cpd", "who": "qualified", "level": c["level"], "title": html.unescape(cpd.title(c, loc)), "line": (" · ".join(DAYS_CY[d] if loc == "cy" else d + "s" for d in days)), "href": cpd.page_for(c, loc),
                    "length": t["days"](c["days"]), "band": "short" if c["days"] <= 1 else "mid", "day": " ".join(d.lower() for d in days), "next": c["dates"][0], "price": c["price"], "seats": data["seats_per_cohort"], "photo": photo_for(c["page_en"])})
    return out


def card(r, loc):
    t = T[loc]; band = "ask" if r["price"] is None else "low" if r["price"] < 450 else "mid" if r["price"] <= 650 else "high"
    tag = (t["tag_dip"] if r["type"] == "diploma" else t["tag_cpd"]).replace("{n}", str(r["level"]))
    rows = '<dt>%s</dt><dd>%s</dd>' % (t["c_length"], e(r["length"]))
    if r["next"]: rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_next"], e(cpd.long_date(r["next"], loc)))
    rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_price"], ('<span class="price">£%s</span>' % r["price"]) if r["price"] is not None else e(t["p_ask"]))
    if r["seats"]: rows += '<dt>%s</dt><dd>%s</dd>' % (t["c_places"], e(t["up_to"].replace("{n}", str(r["seats"]))))
    return ('<li class="card card--photo" data-course data-who="%s" data-type="%s" data-length="%s" data-day="%s" data-price="%s">%s<span class="tag">%s</span><h3><a href="%s">%s</a></h3><p>%s</p><dl>%s</dl>%s</li>'
            % (r["who"], r["type"], r["band"], r["day"], band, thumb(r["photo"] or "salon-cut-01", loc), e(tag), e(r["href"]), e(r["title"]), e(r["line"]), rows, interest(loc, r["title"], r["next"]) if r["type"] == "cpd" else ""))


def filters(loc, recs):
    t = T[loc]; data = cpd.load()
    def chips(nm, opts): return '<fieldset><legend>%s</legend><div class="chips">%s</div></fieldset>' % (e(t["f_" + nm]), "".join('<span class="chip"><input type="checkbox" id="f-%s-%s" name="%s" value="%s"><label for="f-%s-%s">%s</label></span>' % (nm, v, nm, v, nm, v, e(lab)) for v, lab in opts))
    days = [(s["weekday"].lower(), DAYS_CY[s["weekday"]] if loc == "cy" else s["weekday"]) for s in data["strands"]]
    return ('<div class="filters" role="group" data-filter-set="#course-cards" data-no-results="#no-courses" aria-label="%s">%s%s%s%s%s<div class="filter-foot"><p class="count" role="status" aria-live="polite" data-one="%s" data-many="%s"></p>'
            '<button type="button" class="clear">%s</button></div></div>') % (e(t["filters"]), chips("who", [("new", t["who_new"]), ("qualified", t["who_qualified"])]), chips("type", [("diploma", t["type_diploma"]), ("cpd", t["type_cpd"])]),
            chips("length", [("short", t["len_short"]), ("mid", t["len_mid"]), ("long", t["len_long"])]), chips("day", days), chips("price", [("low", t["p_low"]), ("mid", t["p_mid"]), ("high", t["p_high"]), ("ask", t["p_ask"])]), e(t["count_one"]), e(t["count_many"]), e(t["clear"]))


NOTE = {"en": "Photograph for illustration", "cy": "Ffotograff at ddibenion darlunio"}
TRAINING_ALT = {"en": "Learners working on clients in a training salon, with an educator guiding a cut", "cy": "Dysgwyr yn gweithio ar gleientiaid mewn salon hyfforddi, gydag addysgwr yn arwain toriad"}
# which approved photograph heads which page (licensed for this use: Mark, 29 Nov 2026 — no "for illustration" label)
PHOTO = (("/courses/cpd-calendar/", "salon-curl-01"), ("/courses/nvq-level-2-barbering/", "salon-gents-01"), ("/courses/hair-extensions-course/", "salon-waves-01"), ("/courses/perming-course/", "salon-curl-01"),
         ("/courses/hair-relaxing-course/", "salon-blonde-01"), ("/courses/colour-and-lightening/", "salon-colour-01"), ("/courses/consultation-retail-cpd/", "salon-cut-01"), ("/courses/salon-business-course/", "academy-styles-01"),
         ("/courses/skin-cancer-awareness/", "salon-blonde-01"), ("/courses/nvq-level-3-hairdressing/", "academy-styles-01"), ("/courses/", "salon-cut-01"), ("/apprenticeships/", "salon-gents-01"), ("/for-salons/", "academy-styles-01"),
         ("/funding/", "salon-waves-01"), ("/about/", "academy-styles-01"), ("/contact/", "salon-blonde-01"), ("/guides/", "salon-cut-01"))
# ONLY LANDSCAPE PHOTOGRAPHS HEAD A PAGE: the hero runs the full width, and a portrait one is cropped to a forehead and blurred.


def photo_for(path):
    return next((stem for prefix, stem in PHOTO if path.startswith(prefix)), None)


def media(stem, loc, sizes="100vw"):
    """The picture at the top of a page."""
    pic = showcase.picture(stem, loc, sizes, cls="hero-media", eager=True)
    return pic


def training_media(loc):
    """The academy home's own photograph: the training-salon scene the old home page carried."""
    ws = ((960, 640), (1440, 960), (1920, 1280), (2560, 1707)); src = lambda ext: ", ".join("/assets/img/hero-training-%d.%s %dw" % (w, ext, w) for w, _h in ws)
    return ('<picture class="hero-media"><source type="image/webp" srcset="%s" sizes="100vw"><img src="/assets/img/hero-training-960.jpg" srcset="%s" sizes="100vw" width="960" height="640" alt="%s" loading="eager" fetchpriority="high" decoding="async">'
            '</picture>') % (src("webp"), src("jpg"), e(TRAINING_ALT[loc]))


def thumb(stem, loc):
    return showcase.picture(stem, loc, "(max-width: 700px) 100vw, 420px")


STRIP = ("salon-cut-01", "salon-colour-02", "salon-waves-01", "salon-gents-01", "salon-blonde-01", "salon-colour-03", "salon-curl-01", "salon-cut-02", "salon-perm-01")


def photo_strip(loc, skip, seed):
    """Three photographs across the page, none of them the one already at its top. `seed` moves the choice from page to page."""
    pool = [x for x in STRIP if x not in (skip if isinstance(skip, (list, tuple, set)) else [skip])]; start = seed % len(pool); pick = [pool[(start + i * 2) % len(pool)] for i in range(3)]
    return '<div class="photo-strip">%s</div>' % "".join(showcase.picture(x, loc, "(max-width: 700px) 50vw, 33vw") for x in pick)


def page_top(loc, h1, line, stem):
    return '<section class="hero hero--short">%s<div class="wrap hero-body"><p class="eyebrow">%s</p><h1 class="display-l">%s</h1><p class="hero-line">%s</p></div></section>' % (media(stem, loc), e(T[loc]["eyebrow"]), e(h1), e(line))


def home(loc):
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}
    aud = "".join('<li class="tile"><a class="audience" href="%s">%s<span class="tile-body"><span class="tile-name">%s</span><span class="tile-from">%s</span>%s</span></a></li>'
                  % (link(k, loc, q), showcase.picture(stem, loc, "(max-width: 1000px) 50vw, 25vw"), e(a), e(b), salon_design.ARROW) for (a, b, k, q), stem in zip(t["audience"], ("salon-cut-01", "salon-colour-03", "academy-styles-01", "salon-gents-01")))
    trust = "".join("<li>%s<span>%s</span></li>" % (salon_design.icon(i), e(x).replace("{seats}", str(data["seats_per_cohort"]))) for i, x in zip(("check", "person", "pin", "clock", "car"), t["trust"]))
    steps = "".join("<li><h3>%s</h3><p>%s</p></li>" % (e(a), e(b)) for a, b in t["steps"])
    upcoming = sorted(data["cohorts"], key=lambda c: c["dates"][0])[:3]
    nxt = "".join('<li class="card card--photo">%s<span class="tag">%s</span><h3><a href="%s">%s</a></h3><dl><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd><span class="price">£%s</span></dd></dl>%s</li>'
                  % (thumb(photo_for(c["page_en"]) or "salon-cut-01", loc), e(t["tag_cpd"].replace("{n}", str(c["level"]))), e(cpd.page_for(c, loc)), e(html.unescape(cpd.title(c, loc))), t["c_next"], e(cpd.long_date(c["dates"][0], loc)), t["c_length"], t["days"](c["days"]), t["c_price"], c["price"], interest(loc, html.unescape(cpd.title(c, loc)), c["dates"][0])) for c in upcoming)
    fam = "".join('<li class="card card--photo">%s<h3><a href="%s">%s</a></h3><p>%s</p></li>' % (thumb(stem, loc), link(k, loc, q), e(a), e(b)) for (a, b, k, q), stem in zip(t["families"], ("salon-cut-02", "salon-colour-02", "salon-gents-01")))
    faq = "".join('<details><summary>%s</summary><div class="answer"><p>%s</p></div></details>' % (e(q), e(a).replace("{seats}", str(data["seats_per_cohort"]))) for q, a in t["faq"])
    sec = lambda ident, h, body, cls="": '<section class="section %s" id="%s" aria-labelledby="%s-h"><div class="wrap"><h2 id="%s-h">%s</h2>%s</div></section>' % (cls, ident, ident, ident, e(h), body)
    return ('<section class="hero" aria-labelledby="hero-h">%s<div class="wrap hero-body"><p class="eyebrow">%s</p><h1 class="display-xl" id="hero-h">%s</h1><p class="hero-line">%s</p><div class="btn-row"><a class="btn btn--gold" href="%s">%s</a><a class="btn btn--secondary btn--hero-2" href="%s">%s</a></div></div></section>'
            % (training_media(loc), e(t["eyebrow"]), e(t["h1"]), e(t["line"]), PATHS["courses"][loc], e(t["find"]), PATHS["calendar"][loc], e(t["all_dates"]))
            + '<div class="wrap"><ul class="trust">%s</ul></div>' % trust
            + sec("start", t["audience_h"], '<ul class="tiles audiences block">%s</ul>' % aud)
            + sec("next", t["next_h"], '<ul class="cards block">%s</ul><p class="block-s"><a class="btn btn--secondary" href="%s">%s</a></p>' % (nxt, PATHS["calendar"][loc], e(t["all_dates"])), "section--white")
            + sec("how", t["how_h"], '<ol class="steps block">%s</ol>' % steps)
            + '<section class="image-band" id="salon" aria-labelledby="salon-h">%s<div class="wrap"><p class="eyebrow">%s</p><h2 id="salon-h">%s</h2><p class="lede">%s</p><p class="band-cta"><a class="btn btn--hero" href="%s">%s</a></p></div></section>'
              % (showcase.picture("salon-blonde-01", loc, "100vw"), e(t["band_eyebrow"]), e(t["salon_h"]), e(t["salon_p"]), link("salon", loc), e(t["salon_a"]))
            + sec("families", t["families_h"], '<ul class="cards block">%s</ul>' % fam)
            + sec("faq", t["faq_h"], '<div class="faq block">%s</div><p class="block-s"><a href="%s">%s</a></p>' % (faq, link("funding", loc), e(t["fees"])))
            + '<section class="section on-navy close-band"><div class="wrap"><h2>%s</h2><p class="lede">%s</p><div class="btn-row"><a class="btn" href="%s">%s</a></div></div></section>' % (e(t["close_h"]), e(t["close_p"]), PATHS["courses"][loc], e(t["find"])))


def courses(loc):
    t = T[loc]; recs = records(loc)
    return page_top(loc, t["courses_h1"], t["courses_line"], "salon-cut-01") + '<section class="section"><div class="wrap">%s<ul class="cards" id="course-cards">%s</ul><p class="no-results" id="no-courses" hidden>%s</p></div></section>' % (filters(loc, recs), "".join(card(r, loc) for r in recs), e(t["none"]))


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
    return page_top(loc, t["calendar_h1"], t["calendar_line"], "salon-curl-01") + '<section class="section"><div class="wrap">%s%s<p class="block-s"><a href="%s">%s</a></p></div></section>' % (chips, "".join(blocks), link("funding", loc), e(t["fees"]))


def dates_section(unit, loc):
    """Every 2027 date of one CPD course, each with its own Register interest button — put on the course's own page."""
    t = T[loc]; data = cpd.load(); strands = {s["id"]: s for s in data["strands"]}
    group = sorted([c for c in data["cohorts"] if c["unit"] == unit], key=lambda c: c["dates"][0])
    name = html.unescape(cpd.title(group[0], loc))
    rows = "".join('<tr><th scope="row">%s</th><td data-label="%s">%s</td><td data-label="%s">%s</td><td class="num" data-label="%s"><span class="price">£%s</span></td><td class="book-cell">%s</td></tr>'
                   % (e(cpd.long_date(x["dates"][0], loc)), t["col_day"], e(DAYS_CY[strands[x["strand"]]["weekday"]] if loc == "cy" else strands[x["strand"]]["weekday"] + "s"), t["col_days"], html.unescape(cpd.date_run(x["dates"], loc)).replace("&middot;", "·"),
                      t["col_price"], x["price"], interest(loc, name, x["dates"][0], "btn btn--small")) for x in group)
    table = ('<table class="matrix calendar course-dates"><caption class="visually-hidden">%s</caption><thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col" class="num">%s</th><th scope="col"><span class="visually-hidden">%s</span></th></tr></thead><tbody>%s</tbody></table>'
             % (e(t["dates_cap"].replace("{c}", name)), t["col_date"], t["col_day"], t["col_days"], t["col_price"], t["interest"], rows))
    return '<section class="section section--white course-dates-section" id="dates"><div class="wrap"><h2>%s</h2><div class="block-s">%s</div></div></section>' % (e(t["dates_h"]), table)


BODIES = {"home": home, "courses": courses, "calendar": calendar}
TITLES = {"home": "h1", "courses": "courses_h1", "calendar": "calendar_h1"}


def restyle(old, key, loc, legal):
    """A LIVE academy page in the design system: the old page's <head> (title, description, canonical,
    hreflang, robots, structured data) on the new stylesheet, and a wholly new <body>."""
    t = T[loc]; k = KEYS[key]
    head = old[:old.index("</head>")]
    head = re.sub(r'\s*<link rel="(?:stylesheet|preload)"[^>]*(?:/assets/css/|/assets/fonts/)[^>]*>', "", head)
    head = re.sub(r'\s*<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>', "", head)   # no font service: the old site's four faces are not used by this design (30 Nov 2026)
    head = re.sub(r'\s*<noscript><link rel="stylesheet"[^>]*></noscript>', "", head)
    head = re.sub(r'\s*<script(?![^>]*application/ld\+json)[^>]*>.*?</script>', "", head, flags=re.S)
    head += ('\n<link rel="preload" href="/assets/fonts/archivo-light-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="/assets/css/design.css">\n<script src="/assets/js/design.js" defer></script>\n')
    ribbon = re.search(r'<aside class="sc-preview".*?</aside>', old, re.S)
    return (head + "</head>\n" + '<body class="ds ds--academy academy-%s">\n<a class="skip" href="#main">%s</a>\n%s\n%s\n<main id="main">\n%s\n</main>\n%s\n</body>\n</html>\n'
            % (k, e(t["skip"]), ribbon.group(0) if ribbon else "", header(loc, k), BODIES[k](loc), footer(loc, legal)))


SECTION = (("/courses/cpd-calendar/", "calendar"), ("/courses/", "courses"), ("/apprenticeships/", "apprenticeships"), ("/for-salons/", "for_salons"), ("/contact/", "contact"))


def course_title(page, loc):
    """The name to write into the enquiry form from a course page: the CPD unit's or the diploma's, from the data files."""
    for c in cpd.load()["cohorts"]:
        if c.get("page_en") == page["en"]["path"]: return html.unescape(cpd.title(c, loc)), c["unit"]
    for d in diplomas():
        if d["path"]["en"] == page["en"]["path"]: return d["title"][loc], None
    return None, None


def restyle_body(old, page, loc, legal):
    """Every other academy page: the old page's head and its OWN words, inside the new header and footer, on the
    design system's stylesheet (the `.legacy` rules in design.css dress the old markup). Nothing the page says
    changes. On a course page the enquiry buttons carry the course's name into the form, and a CPD course gains
    its 2027 dates, each with its own Register interest button."""
    t = T[loc]; other = "cy" if loc == "en" else "en"
    head = old[:old.index("</head>")]
    head = re.sub(r'\s*<link rel="(?:stylesheet|preload)"[^>]*(?:/assets/css/|/assets/fonts/)[^>]*>', "", head)
    head = re.sub(r'\s*<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>', "", head)   # no font service: the old site's four faces are not used by this design (30 Nov 2026)
    head = re.sub(r'\s*<noscript><link rel="stylesheet"[^>]*></noscript>', "", head)
    head = re.sub(r'\s*<script(?![^>]*application/ld\+json)[^>]*>.*?</script>', "", head, flags=re.S)
    main = old[old.index(">", old.index("<main")) + 1:old.index("</main>")]
    head += ('\n<link rel="preload" href="/assets/fonts/archivo-light-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/assets/fonts/archivo-display.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="/assets/css/design.css">\n<script src="/assets/js/design.js" defer></script>\n'
             + ('<script src="/assets/js/main.js" defer></script>\n' if "<form" in main else ""))
    name, unit = course_title(page, loc)
    if name:
        from urllib.parse import urlencode
        main = main.replace('href="%s"' % cpd.CONTACT[loc], 'href="%s?%s#register"' % (REAL["contact"][loc], e(urlencode({"enquiry": "cpd" if unit else "course", "course": name}))))
    if unit:
        cut = main.index("</section>") + len("</section>")
        main = main[:cut] + dates_section(unit, loc) + main[cut:]
    stem = photo_for(page["en"]["path"])
    if stem and '<section class="page-hero">' in main:
        main = main.replace('<section class="page-hero">', '<section class="page-hero page-hero--photo">' + media(stem, loc), 1)
    used = [stem]
    if stem:
        # THE FIRST TWO-COLUMN BLOCK, opened out like the salon's home page: what the course gives you beside a
        # photograph, then the facts on their own white band in two columns. The words are the page's own.
        m = re.search(r'<section class="section section--tight" style="padding-top:0">\s*<div class="wrap split" style="align-items:start">\s*(<div class="reveal">.*?)\n    (<div class="reveal" style="--d:\.12s">.*?)\n  </div>\s*</section>', main, re.S)
        if m:
            pool = [x for x in STRIP if x != stem]; second = pool[(sum(map(ord, page["en"]["path"])) + 4) % len(pool)]; used.append(second)
            main = (main[:m.start()] + '<section class="section"><div class="wrap"><div class="split">%s%s</div></div></section>' % (m.group(2), showcase.picture(second, loc, "(max-width: 800px) 100vw, 50vw"))
                    + '<section class="section section--white glance-wide"><div class="wrap">%s</div></section>' % m.group(1) + main[m.end():])
    if unit:
        data = cpd.load(); c0 = sorted([c for c in data["cohorts"] if c["unit"] == unit], key=lambda c: c["dates"][0])[0]
        facts = [("check", (t["level_award"] if c0.get("award") else t["level_n"]).replace("{n}", str(c0["level"]))), ("clock", t["days"](c0["days"])), ("tag", "£%s" % c0["price"]), ("person", t["trust"][1].replace("{seats}", str(data["seats_per_cohort"])))]
        cut = main.index("</section>") + len("</section>")
        main = main[:cut] + '<div class="wrap"><ul class="trust">%s</ul></div>' % "".join("<li>%s<span>%s</span></li>" % (salon_design.icon(i), e(x)) for i, x in facts) + main[cut:]
    if stem and "cta-banner" in main:
        cut = main.rindex("<section", 0, main.index("cta-banner"))
        main = main[:cut] + photo_strip(loc, used, sum(map(ord, page["en"]["path"]))) + main[cut:]
    key = next((k for prefix, k in SECTION if page["en"]["path"].startswith(prefix)), None)
    ribbon = re.search(r'<aside class="sc-preview".*?</aside>', old, re.S)
    return (head + "</head>\n" + '<body class="ds ds--academy academy-page">\n<a class="skip" href="#main">%s</a>\n%s\n%s\n<main id="main" class="legacy">\n%s\n</main>\n%s\n</body>\n</html>\n'
            % (e(t["skip"]), ribbon.group(0) if ribbon else "", header(loc, key, (page.get(other) or {}).get("path") or PATHS["home"][other], here=page["en"]["path"] in dict(SECTION)), main, footer(loc, legal)))
