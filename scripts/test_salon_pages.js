#!/usr/bin/env node
/* test_salon_pages.js — the training salon's marketing pages, and the switch that keeps them off.

       node --test scripts/test_salon_pages.js

   No dependencies (Node's built-in test runner, and python3 for the build). Two builds are read:

     - the COMMITTED output in site/, which must contain no trace of the salon while
       "public" is false in _data/salon/policy.json — merging must change nothing public;
     - a PREVIEW build with the salon switched on, made in a temporary folder by
       `build.py --salon-preview DIR`, which is what the pages will be when Mark says go.

   The booking engine is not in this repository. It lives in its own repository and its own
   Vercel project; these pages only link to it.
*/
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const REPO = path.join(__dirname, "..");
const SITE = path.join(REPO, "site");
const POLICY = JSON.parse(fs.readFileSync(path.join(REPO, "_data", "salon", "policy.json"), "utf8"));
const BOOK = "https://book.clwydianacademy.co.uk/book/";
const PAGES = ["salon", "salon/prices", "salon/barbering", "salon/how-it-works", "salon/models", "salon/visit", "salon/terms",
  "cy/salon", "cy/salon/prisiau", "cy/salon/barbwr", "cy/salon/sut-maen-gweithio", "cy/salon/modelau", "cy/salon/ymweld", "cy/salon/telerau"];   // seven pages, twice (round D3 added three)

const PREVIEW = fs.mkdtempSync(path.join(os.tmpdir(), "salon-preview-"));
execFileSync("python3", [path.join(REPO, "website", "_src", "build.py"), "--salon-preview", PREVIEW], { encoding: "utf8" });
test.after(() => fs.rmSync(PREVIEW, { recursive: true, force: true }));

const read = (root, p) => fs.readFileSync(path.join(root, p), "utf8");
const page = (p) => read(PREVIEW, path.join(p, "index.html"));
const visible = (html) => html.slice(html.indexOf("<body")).replace(/<script[\s\S]*?<\/script>/g, " ").replace(/<[^>]+>/g, " ").replace(/&pound;/g, "£").replace(/&rsquo;/g, "’").replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n))).replace(/\s+/g, " ");
const row = (html, name) => { const m = html.match(new RegExp('<tr\\b[^>]*><th scope="row">' + name + "[\\s\\S]*?</tr>")); assert.ok(m, "no row: " + name); return visible("<body>" + m[0]); };
// THE BOOKING SYSTEM'S OWN FIGURES: the only place a price, a time or an opening hour may come from
const FEED = JSON.parse(fs.readFileSync(path.join(REPO, "_data", "salon", "feed.json"), "utf8"));
function walk(dir, out) { for (const f of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, f.name); if (f.isDirectory()) walk(p, out); else out.push(p); } return out; }

// =================================================================================================
// The switch is OFF: the committed site has no salon in it
// =================================================================================================
// THE SALON IS ON. Mark, 29 Nov 2026: "turn the salon on". These four tests used to hold the switch
// OFF; they now say what "on" must still mean: the showcase stays off, there is no staff page and
// no salon function on this site, nothing unconfirmed is indexed, and a production deployment's
// build step leaves the committed folder alone.
test("salon on: the policy says so, and the showcase switch is still off", () => {
  assert.equal(POLICY.public, true, "_data/salon/policy.json 'public' is the switch Mark turned on, 29 Nov 2026");
  assert.equal(JSON.parse(read(REPO, path.join("_data", "showcase.json"))).public, false, "the showcase is a separate switch and is still off");
});

test("salon on: site/ holds the fourteen salon pages and nothing else of a salon — no staff page, no salon function, no engine script", () => {
  for (const p of PAGES) assert.ok(fs.existsSync(path.join(SITE, p, "index.html")), "site/" + p + "/ is missing");
  for (const p of ["staff", "api/salon", "api/_lib", "assets/js/salon-book.js", "assets/js/salon-staff.js", "assets/js/salon-models.js", "work", "cy/gwaith", "design"]) {
    assert.ok(!fs.existsSync(path.join(SITE, p)), "site/" + p + " must not exist");
  }
  assert.deepEqual(fs.readdirSync(path.join(SITE, "api")), ["enquiry.js"], "the only function is the enquiry form");
  for (const p of PAGES) {
    const html = read(SITE, path.join(p, "index.html"));
    assert.ok(!/sc-preview|\[TBC\]|Preview build/.test(html), p + ": a preview marker is on the live page");
    assert.match(html, /a community benefit company|cwmni budd cymunedol/i, p + ": the footer does not carry the line every live page carries");
    assert.ok(!/href="\/(cy\/)?(work|gwaith)\//.test(html), p + " links to the learner-work page, which is not live");
  }
});

test("salon on: every academy page links to the salon; nothing unconfirmed is indexed or in the sitemap; robots is as it was", () => {
  const html = walk(SITE, []).filter((f) => f.endsWith(".html"));
  assert.ok(html.length >= 71);
  // RESTATED 29 Nov 2026: since "the pictures for all of the menu" this link carries a round picture before its words. (This test had been
  // failing since that change; the report then said 15/15 without the result having been read. Corrected in RELAY.)
  assert.match(read(SITE, "index.html"), /<a class="nav-link nav-pic" href="\/salon\/">[\s\S]{0,1200}?<span>Our Salon<\/span><\/a>/);
  assert.match(read(SITE, path.join("cy", "index.html")), /<a class="nav-link nav-pic" href="\/cy\/salon\/">[\s\S]{0,1200}?<span>Ein Salon<\/span><\/a>/);
  for (const p of PAGES) assert.match(read(SITE, path.join(p, "index.html")), /<meta name="robots" content="noindex/, p + " is indexable while the salon's values are unconfirmed");
  assert.ok(!/clwydianacademy\.co\.uk\/(cy\/)?salon\//.test(read(SITE, "sitemap.xml")), "the sitemap lists a salon page");
  assert.equal(read(SITE, "robots.txt"), "User-agent: *\nAllow: /\n\nSitemap: https://www.clwydianacademy.co.uk/sitemap.xml\n");
});

test("salon on: the committed folder IS the build, and a production deployment's build step changes nothing in it", () => {
  const mine = JSON.parse(read(SITE, "vercel.json"));
  // RESTATED 30 Nov 2026: "headers" joins the three — what a browser may keep (fonts, pictures, stylesheet, script). Nothing about protection, environment or credentials.
  assert.deepEqual(Object.keys(mine).sort(), ["buildCommand", "headers", "outputDirectory", "redirects"]);
  assert.ok(mine.headers.every((h) => /^\/assets\//.test(h.source) && h.headers.length === 1 && h.headers[0].key === "Cache-Control"), "a header rule that is not a cache rule on /assets/");
  assert.equal(mine.outputDirectory, ".", "with a build command Vercel needs to be told the built site is this folder");
  assert.match(mine.buildCommand, /^cd \.\. && \(python3 website\/_src\/build\.py --vercel \|\| echo /, "the build step is not the guarded preview build");
  const state = () => execFileSync("git", ["--no-optional-locks", "status", "--porcelain", "--", "site"], { cwd: REPO, encoding: "utf8" });
  const before = state();
  for (const env of ["production", "", "development"]) {
    const r = execFileSync("python3", [path.join(REPO, "website", "_src", "build.py"), "--vercel"], { cwd: REPO, encoding: "utf8", env: { ...process.env, VERCEL_ENV: env } });
    assert.match(r, /nothing built/, "VERCEL_ENV=" + JSON.stringify(env) + " built something");
  }
  assert.equal(state(), before, "a production deployment's build step changed the deployed folder");
  // and the old heather is still gone
  let still = ""; try { still = execFileSync("git", ["--no-optional-locks", "grep", "-il", "574463", "--", "site"], { cwd: REPO, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim(); } catch { /* git grep exits 1 when it finds nothing */ }
  assert.equal(still, "", "the old heather is in site/");
});

// =================================================================================================
// The switch is ON (preview build): what the pages will be
// =================================================================================================
test("preview: the fourteen salon pages (seven, in both languages) are built, with nothing unfinished showing", () => {
  for (const p of PAGES) {
    const text = visible(page(p));
    assert.ok(!/\{[a-z_]+\}/.test(text), p + ": an unfilled {token} is visible: " + (text.match(/\{[a-z_]+\}/) || [""])[0]);
    assert.ok(!/\[\('|'\)\]|\bNone\b|\bundefined\b|<function/.test(text), p + ": generator debris is visible");
  }
  for (const gone of ["salon/book", "cy/salon/archebu", "staff"]) assert.ok(!fs.existsSync(path.join(PREVIEW, gone)), gone + " is not part of this site any more");
});

test("preview: the nav item is 'Our Salon' / 'Ein Salon' on every page, and both navs have the same number of links", () => {
  assert.match(read(PREVIEW, "index.html"), /<a class="nav-link nav-pic" href="\/salon\/">[\s\S]{0,1200}?<span>Our Salon<\/span><\/a>/);
  assert.match(read(PREVIEW, "cy/index.html"), /<a class="nav-link nav-pic" href="\/cy\/salon\/">[\s\S]{0,1200}?<span>Ein Salon<\/span><\/a>/);
  // SINCE ROUND D3 (29 Nov 2026) the salon's pages wear the salon's own header, not the academy's
  // nav: the brand goes to the salon's front page, "The academy" goes back, Book is far right, and
  // the page you are on is marked. The academy's pages still say "Our Salon" (asserted above).
  for (const [p, home, academy, back] of [["salon", "/salon/", "/", "The academy"], ["cy/salon", "/cy/salon/", "/cy/", "Yr academi"]]) {
    const header = page(p).match(/<header class="site-header[\s\S]*?<\/header>/)[0];
    assert.match(header, new RegExp('<a class="brand" href="' + home + '">'), p + ": the brand does not go to the salon's front page");
    assert.match(header, new RegExp('<a class="nav-link nav-pic" href="' + academy + '">[\\s\\S]{0,1200}?<span>' + back + "</span></a>"), p + ": no way back to the academy");
    assert.match(header, new RegExp('<a class="btn btn--book" href="' + BOOK.replace(/[.?]/g, "\\$&") + '">'), p + ": no Book button in the header");
    assert.ok(!/For Salons|I Salonau/i.test(header), p + ": the salon's header must not carry the label 'For Salons'");
  }
  for (const p of PAGES) {
    const header = page(p).match(/<header class="site-header[\s\S]*?<\/header>/);
    assert.ok(header, p + " has no salon header");
    if (!/^(cy\/)?salon$/.test(p)) assert.ok(page(p).includes('href="/' + p + '/" aria-current="page"'), p + ": no link marks the page you are on");
  }
  const count = (p) => (page(p).match(/<nav class="site-nav"[\s\S]*?<\/nav>/)[0].match(/<a /g) || []).length;
  assert.equal(count("salon"), count("cy/salon"), "the English and Welsh salon navs have different numbers of links");
});

test("preview: every 'Book' control goes to the booking site, and nothing posts to this site", () => {
  for (const p of PAGES) {
    const html = page(p);
    assert.ok(html.includes('href="' + BOOK + '"'), p + " has no link to the booking site");
    assert.ok(!/\/api\/salon|salon-book\.js|salon-staff\.js|salon-models\.js|id="salon-data"/.test(html), p + " still refers to the removed engine");
    assert.ok(!/<form\b/.test(html.slice(html.indexOf("<main"), html.indexOf("</main>"))), p + " has a form with nowhere to post");
    // a booking link is the booking page itself, or the booking page opened on ONE service the feed lists
    const cy = p.startsWith("cy/");
    const deep = new Set(FEED.services.map((s) => s.book.replace(/&/g, "&amp;") + (cy ? "&amp;lang=cy" : "")).concat(FEED.services.map((s) => s.book + (cy ? "&lang=cy" : ""))));
    for (const m of html.matchAll(/<a\b[^>]*href="(https:\/\/book\.[^"]*)"[^>]*>/g)) assert.ok(m[1] === BOOK || deep.has(m[1]), "an odd booking link: " + m[0]);
  }
});

test("preview: prices — Level 3 is the stylist price; Level 2 is 25% off cutting and styling, 20% off colour, in whole pounds", () => {
  const html = page("salon/prices");
  const want = { "Cut and blow-dry": [26, 35], "Gents cut": [14, 18], "Full head colour": [44, 55], "Root retouch": [30, 38], "Blow-dry": [17, 22], "Half head foils": [48, 60], "Full head foils": [56, 70] };
  for (const name of Object.keys(want)) {
    const r = row(html, name);
    assert.match(r, new RegExp("£" + want[name][0] + "\\b.*£" + want[name][1] + "\\b"), name + ": " + r);
  }
  // every figure on the page is the booking system's: each service in the feed, at each level it is sold at
  let n = 0;
  for (const f of FEED.services) {
    const s = POLICY.services.find((x) => x.id === f.id);
    assert.ok(s, f.id + " is sold by the booking system and is not on the website's list");
    const r = row(html, s.name.en.replace(/[()/]/g, "."));
    for (const level of ["l2", "l3"]) if (f.levels[level]) assert.ok(r.includes("£" + f.levels[level].price), f.id + " at " + level + ": expected £" + f.levels[level].price + " in: " + r);
    n += 1;
  }
  for (const s of POLICY.services) for (const k of ["stylist_price", "base_minutes"]) assert.equal(s[k], undefined, s.id + " still carries " + k + ": the website must hold no figure of its own");
  assert.ok(n >= 10);
});

test("preview: restyle, balayage, colour correction and occasion hair are Level 3 only; there is no graduate tier and no Level 1", () => {
  const html = page("salon/prices");
  for (const name of ["Restyle", "Balayage", "Colour correction", "Occasion hair"]) {
    const r = row(html, name);
    assert.match(r, /Not offered at this level/, name + " must not be offered at Level 2: " + r);
    assert.equal((r.match(/£/g) || []).length, 1, name + " has one price, the Level 3 one: " + r);
  }
  for (const p of PAGES) assert.ok(!/Graduate|graddedig|Level 1|Lefel 1/.test(visible(page(p))), p + " mentions a tier that does not exist");
  assert.deepEqual(Object.keys(POLICY.levels), ["l2", "l3"]);
});

test("preview: a value nobody has decided is never printed; a draft is printed only under a 'Draft' notice", () => {
  const html = page("salon/prices");
  // a service the booking system does not sell cannot be booked, so it is not listed at all
  assert.ok(!/Clipper cut|Hot towel shave/.test(visible(html)), "a service that is not in the booking system's catalogue is on the price list");
  assert.match(html, /Draft/, "durations, deposits and the concession are drafts, so the page says so");
  assert.match(page("cy/salon/prisiau"), /Drafft/);
});

test("preview: adults only — said on the terms page, and nothing about under-16s or guardians remains", () => {
  assert.match(visible(page("salon/terms")), /18 or over/);
  assert.match(visible(page("cy/salon/telerau")), /18 oed neu h[ŷy]n/);
  for (const p of PAGES) assert.ok(!/under 16|under 12|guardian|o dan 16|o dan 12|gwarcheidwad|Children/i.test(visible(page(p))), p + " still talks about children: " + (visible(page(p)).match(/.{30}(under 16|under 12|guardian|o dan 16|gwarcheidwad|Children).{30}/i) || [""])[0]);
});

test("preview: unconfirmed means noindex and out of the sitemap, even with the switch on", () => {
  const sitemap = read(PREVIEW, "sitemap.xml");
  for (const p of PAGES) {
    assert.match(page(p), /<meta name="robots" content="noindex, nofollow">/, p);
    assert.ok(!sitemap.includes("/" + p + "/</loc>"), p + " is in the sitemap");
  }
});

test("preview: HairSalon structured data is tied to the academy's own Organization, with no parent and no phone", () => {
  for (const p of ["salon", "cy/salon"]) {
    const blocks = [...page(p).matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((m) => JSON.parse(m[1]));
    const org = blocks.find((b) => b["@id"] === "https://www.clwydianacademy.co.uk/#organization" && b.name);
    const salon = blocks.find((b) => b["@type"] === "HairSalon");
    const link = blocks.find((b) => b.department);
    assert.ok(org && salon && link, p);
    assert.equal(link["@id"], org["@id"]); assert.equal(link.department["@id"], salon["@id"]);
    assert.equal(salon.address.streetAddress, undefined); assert.equal(salon.openingHoursSpecification, undefined);
    assert.ok(!/parentOrganization|"telephone"|"founder"|"Person"/.test(JSON.stringify(blocks)));
  }
});

test("preview: the site's own checks pass on the preview build", () => {
  for (const check of ["check_claims", "check_links", "check_locale", "check_forms"]) {
    try { execFileSync("python3", [path.join(REPO, "scripts", check + ".py"), PREVIEW], { encoding: "utf8" }); }
    catch (e) { assert.fail(check + " failed on the preview build:\n" + String(e.stdout).slice(0, 1500)); }
  }
});

test("preview: nothing names the other business, its colour, or a percentage of its prices", () => {
  for (const p of PAGES) {
    const html = page(p);
    assert.ok(!/charlotte[\s._-]*eleanor|#4e1622/i.test(html), p);
    assert.ok(!/% of\b/i.test(visible(html)), p + ": a percentage OF something is printed");
  }
  assert.ok(!/charlotte|eleanor|\bCE\b/i.test(JSON.stringify(POLICY)), "the policy file names the source");
});
