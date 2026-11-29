#!/usr/bin/env python3
"""welsh_review.py — every page's English and Welsh side by side, for a Welsh speaker to read in one sitting.

    python3 scripts/welsh_review.py [out.html]      (default: docs/welsh-review.html)

Reads the BUILT site (site/), pairs each English page with its Welsh mirror from website/_src/pages.json, and lays
the text of the two out block by block. Nothing is translated or judged here: it is a reading copy. The Welsh on
this site is machine-written and has not been reviewed (CLAUDE.md, "Bilingual").
"""
import html, json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "docs", "welsh-review.html")
BLOCK = re.compile(r"<(h1|h2|h3|p|li|dt|dd|summary|th|td|label|button|figcaption|legend|option)\b[^>]*>(.*?)</\1>", re.S)

def blocks(path):
    f = os.path.join(REPO, "site", path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(REPO, "site", path.strip("/"))
    if not os.path.exists(f): return None
    h = open(f, encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", h, re.S); desc = re.search(r'<meta name="description" content="([^"]*)"', h)
    body = h[h.index("<main"):h.index("</main>")] if "<main" in h else h
    body = re.sub(r"<(script|style|svg|noscript)\b.*?</\1>", " ", body, flags=re.S)
    out = [("title", html.unescape(title.group(1)).strip() if title else ""), ("description", html.unescape(desc.group(1)) if desc else "")]
    seen = set()
    for tag, inner in BLOCK.findall(body):
        if re.search(r"<(p|li|dl|ul|ol|table|div|h[1-6])\b", inner): continue          # a container: its children are listed themselves
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
        if len(text) < 2 or text in seen: continue
        seen.add(text); out.append((tag, text))
    return out

pages = json.load(open(os.path.join(REPO, "website", "_src", "pages.json"), encoding="utf-8"))
pages = pages["pages"] if isinstance(pages, dict) else pages
e = html.escape; rows = []; nav = []; total = 0
for n, p in enumerate(pages):
    en, cy = blocks(p["en"]["path"]), blocks(p["cy"]["path"]) if (p.get("cy") or {}).get("path") else None
    if not en or not cy: continue
    total += len(cy)
    nav.append('<li><a href="#p%d">%s</a></li>' % (n, e(p["en"]["path"])))
    rows.append('<section id="p%d"><h2>%s <span>%s</span></h2>%s<table><thead><tr><th>English</th><th>Cymraeg</th><th>Notes</th></tr></thead><tbody>' % (
        n, e(p["en"]["path"]), e(p["cy"]["path"]), "" if len(en) == len(cy) else '<p class="warn">The two pages have a different number of blocks (%d and %d), so rows below may not line up exactly.</p>' % (len(en), len(cy))))
    for i in range(max(len(en), len(cy))):
        a = en[i] if i < len(en) else ("", ""); b = cy[i] if i < len(cy) else ("", "")
        rows.append('<tr><td><small>%s</small>%s</td><td lang="cy"><small>%s</small>%s</td><td class="notes"></td></tr>' % (e(a[0]), e(a[1]), e(b[0]), e(b[1])))
    rows.append("</tbody></table></section>")
doc = """<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Welsh review copy</title><style>
:root{--ink:#0B0B0C;--paper:#F5F2EC;--line:#c9c4ba;--accent:#2B1A35;--card:#fff}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--ink:#F5F2EC;--paper:#120A17;--line:#3a3040;--accent:#D1A23F;--card:#1b1222}}
:root[data-theme="dark"]{--ink:#F5F2EC;--paper:#120A17;--line:#3a3040;--accent:#D1A23F;--card:#1b1222}
body{margin:0;padding:16px;background:var(--paper);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
h1{font-size:1.6rem;margin:.5rem 0}h2{font-size:1.15rem;margin:2.5rem 0 .5rem;padding-top:1rem;border-top:2px solid var(--ink);overflow-wrap:anywhere}h2 span{font-weight:400;opacity:.75}
table{width:100%%;border-collapse:collapse;table-layout:fixed;background:var(--card)}th,td{border:1px solid var(--line);padding:.5rem .6rem;vertical-align:top;text-align:left;overflow-wrap:anywhere}
th:nth-child(3),td.notes{width:16%%}small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;opacity:.6}
.warn{padding:.5rem .75rem;border:2px solid var(--accent)}nav ul{columns:2;padding-left:1.1rem}a{color:var(--accent)}
@media (max-width:700px){nav ul{columns:1}th:nth-child(3),td.notes{display:none}}@media print{td.notes{width:22%%}a{color:inherit}}
</style></head><body><h1>Clwydian Academy website: Welsh review copy</h1>
<p>Every page's English and Welsh, side by side, as the site is built today. The Welsh is machine-written and has not been reviewed by a Welsh speaker. %d pages, about %d Welsh blocks. Print it, or read it here and write corrections in the Notes column of a printed copy.</p>
<nav aria-label="Pages"><ul>%s</ul></nav>%s</body></html>""" % (len(nav), total, "".join(nav), "".join(rows))
os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, "w", encoding="utf-8").write(doc)
print("wrote %s: %d pages, %d Welsh blocks, %d KB" % (os.path.relpath(OUT, REPO), len(nav), total, len(doc) // 1024))
