// salon_browser.mjs — the salon's pages in a real browser: the plan's twelve-point self-audit (round D3).
//
//     node scripts/salon_browser.mjs [--shots DIR]
//
// Builds a PREVIEW, serves it, and opens all fourteen salon pages (seven, in English and Welsh)
// on a phone and on a desk. Each numbered check is one line of the self-audit in
// docs/CODER-PLAN-design-rebuild-2026-11-29.md, measured rather than read.
// Needs Playwright on the machine (exit 3 = not tested). axe-core is used if it is there.
import http from 'node:http';
import { promises as fs, existsSync, readFileSync, mkdtempSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {
  try { ({ chromium } = createRequire('/home/user/')('playwright')); } catch { console.log('salon_browser: Playwright is not on this machine — NOT TESTED'); process.exit(3); }
}
const out = mkdtempSync(path.join(os.tmpdir(), 'salon-browser-'));
const built = spawnSync('python3', [path.join(REPO, 'website/_src/build.py'), '--preview', out], { encoding: 'utf8' });
if (built.status !== 0) { console.log(built.stderr); process.exit(1); }
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = http.createServer(async (req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p.endsWith('/')) p += 'index.html';
  try { const f = await fs.readFile(path.join(out, p)); res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); res.end(f); } catch { res.writeHead(404); res.end('404'); }
});
await new Promise((r) => server.listen(0, r));
const B = `http://localhost:${server.address().port}`;
const shots = process.argv.includes('--shots') ? process.argv[process.argv.indexOf('--shots') + 1] : null;
const feed = JSON.parse(readFileSync(path.join(REPO, '_data/salon/feed.json'), 'utf8'));
const axePath = [path.join(REPO, 'node_modules/axe-core/axe.min.js'), '/tmp/claude-0/-home-user/b7783828-5981-52ae-b32b-0fd9c15f098e/scratchpad/axe/node_modules/axe-core/axe.min.js'].find((p) => existsSync(p));
const PAIRS = [['home', '/salon/', '/cy/salon/'], ['services', '/salon/prices/', '/cy/salon/prisiau/'], ['barbering', '/salon/barbering/', '/cy/salon/barbwr/'], ['how-it-works', '/salon/how-it-works/', '/cy/salon/sut-maen-gweithio/'],
  ['models', '/salon/models/', '/cy/salon/modelau/'], ['visit', '/salon/visit/', '/cy/salon/ymweld/'], ['policies', '/salon/terms/', '/cy/salon/telerau/']];
const BOOK = feed.book;

let passed = 0; let failed = 0;
const check = (ok, what, detail = '') => { if (ok) { passed += 1; console.log(`  ok    ${what}`); } else { failed += 1; console.log(`  FAIL  ${what}${detail ? `\n        ${String(detail).slice(0, 700)}` : ''}`); } };
const browser = await chromium.launch();
const errors = [];
const open = async (opts = {}) => {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, ...opts });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(`${page.url()}: ${e.message}`));
  page.on('requestfailed', (r) => errors.push(`failed: ${r.url()}`));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()}: ${r.url()}`); });
  return { ctx, page };
};
const settle = (page) => page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 40)); } window.scrollTo(0, 0); });

try {
  const { ctx, page } = await open();
  const phone = await open({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const structure = {};
  for (const [name, en, cy] of PAIRS) {
    for (const [loc, url] of [['en', en], ['cy', cy]]) {
      const id = `${name} (${loc})`;
      await page.goto(B + url, { waitUntil: 'networkidle' }); await page.evaluate(() => document.fonts.ready);
      const d = await page.evaluate(() => {
        const cs = (n) => getComputedStyle(n); const h1 = document.querySelector('h1'); const header = document.querySelector('.site-header'); const text = document.body.innerText;
        return {
          lang: document.documentElement.lang, h1: h1.textContent.trim(), h1n: document.querySelectorAll('h1').length, h1Font: `${cs(h1).fontFamily.split(',')[0].replace(/"/g, '')} ${cs(h1).fontWeight} ${cs(h1).textTransform}`,
          body: `${cs(document.body).fontFamily.split(',')[0].replace(/"/g, '')} ${cs(document.body).fontSize}`,
          bookHeader: [...header.querySelectorAll('a.btn--book')].map((a) => ({ href: a.getAttribute('href'), h: Math.round(a.getBoundingClientRect().height), right: Math.round(header.getBoundingClientRect().right - a.getBoundingClientRect().right) }))[0],
          links: [...document.querySelectorAll('a[href^="https://book."]')].map((a) => a.getAttribute('href')),
          imgs: [...document.images].filter((i) => !i.getAttribute('width') || !i.getAttribute('height')).length, imgCount: document.images.length,
          sections: [...document.querySelectorAll('main > *')].map((n) => `${n.tagName.toLowerCase()}.${(n.className || '').toString().split(' ')[0]}#${n.id}`),
          footerLegal: Boolean(document.querySelector('.site-footer .sc-legal')), academyLink: Boolean(header.querySelector('a.nav-link[href="/"], a.nav-link[href="/cy/"]')),
          forSalons: /For Salons|I Salonau/.test(header.innerText), moving: document.querySelectorAll('video, marquee, [class*="carousel"]').length,
          old: /at your door|your door|mobile hairdress|we come to you|travel fee|dod atoch/i.test(text), names: /Learner [A-Z][a-z]+ [A-Z]\b|stylist: /.test(text),
          adults: /18/.test(text), fonts: [...new Set([...document.querySelectorAll('h1,h2,h3,p,a,td,th,li,button,summary,label')].map((n) => cs(n).fontFamily.split(',')[0].replace(/"/g, '')))],
          oldCss: [...document.styleSheets].map((s) => s.href || '').filter((h) => /main\.css|showcase\.css|salon\.css/.test(h)).length,
        };
      });
      structure[`${name}:${loc}`] = d.sections;
      check(d.lang === (loc === 'en' ? 'en-GB' : 'cy') && d.h1n === 1 && d.h1Font === 'Archivo 400 uppercase' /* was 900 and 850: light wide capitals since 29 Nov 2026 (Mark: "3. Change") */ && d.body === 'Inter 19px' && d.fonts.every((f) => ['Archivo', 'Inter', 'Cormorant Garamond' /* the accent serif, since 30 Nov 2026 */].includes(f)) && d.oldCss === 0, `${id}: one H1 in light uppercase Archivo, body in Inter 19px, no fourth typeface and none of the old stylesheets`, JSON.stringify({ h1Font: d.h1Font, body: d.body, fonts: d.fonts, oldCss: d.oldCss }));
      check(!d.old, `${id}: [1] nothing of a mobile business — no areas, vans, "at your door" or travel fee`);
      check(d.footerLegal && d.academyLink && !d.forSalons, `${id}: [2] the shared header and footer, a way back to the academy, and no "For Salons" label to confuse`);
      check(d.bookHeader && d.bookHeader.href === BOOK && d.bookHeader.h >= 56 && d.bookHeader.right < 80, `${id}: [6] Book is in the header, far right, ${d.bookHeader && d.bookHeader.h}px`);
      const services = new Set(feed.services.map((s) => s.book + (loc === 'cy' ? '&lang=cy' : '')));
      const odd = d.links.filter((h) => h !== BOOK && !services.has(h));
      check(d.links.length >= 2 && odd.length === 0, `${id}: [8] all ${d.links.length} Book links go to the booking site — the page itself, or one service the feed lists`, odd.slice(0, 3).join(' '));
      check(!d.names, `${id}: [9] no learner is named`);
      check(d.imgs === 0, `${id}: [10] every image (${d.imgCount}) has a width and a height`);
      check(d.moving === 0, `${id}: [11] nothing on the page moves by itself`);
      for (const w of [320, 768, 1440, 1920]) {
        await page.setViewportSize({ width: w, height: 900 }); await page.waitForTimeout(80);
        const o = await page.evaluate(() => ({ over: document.documentElement.scrollWidth - window.innerWidth, wide: [...document.querySelectorAll('body *')].filter((n) => n.getBoundingClientRect().right > window.innerWidth + 1 && n.offsetParent && !n.closest('.strip, .scroll') && !n.closest('.matrix thead') && !(n.closest('details:not([open])') && !n.closest('summary'))).slice(0, 3).map((n) => `${n.tagName}.${n.className}`) }));
        check(o.over <= 0 && o.wide.length === 0, `${id}: [10] no overflow at ${w}px`, JSON.stringify(o));
      }
      await page.setViewportSize({ width: 1440, height: 900 });
      const unnamed = await page.evaluate(() => [...document.querySelectorAll('[tabindex="0"]')].filter((n) => !(n.getAttribute('aria-label') || n.getAttribute('aria-labelledby')) || !n.getAttribute('role')).length);
      check(unnamed === 0, `${id}: every scrollable region that takes focus has a role and a name`);
      if (axePath) {
        await page.evaluate(readFileSync(axePath, 'utf8'));
        const v = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`));
        check(v.length === 0, `${id}: axe finds nothing on a desk`, v.join('\n        '));
      }
      if (shots && ['home', 'services', 'barbering'].includes(name)) { await settle(page); await page.waitForLoadState('networkidle'); await page.screenshot({ path: `${shots}/${name}-${loc}-1440.jpg`, type: 'jpeg', quality: 60, fullPage: true }); }

      // ---- a phone ----
      const p = phone.page;
      await p.goto(B + url, { waitUntil: 'networkidle' });
      check(await p.locator('.site-header .btn--book').isVisible() && !(await p.locator('.book-bar').isVisible()), `${id}: [6] phone — Book is in the header at the top of the page`);
      await p.evaluate(() => window.scrollTo(0, Math.max(900, (document.querySelector('.hero, .page-top') || document.body).offsetHeight + 400))); await p.waitForTimeout(350);
      const bar = await p.locator('.book-bar').boundingBox();
      check(await p.locator('.book-bar').isVisible() && bar && Math.round(bar.y + bar.height) === 844 && await p.locator('.site-header .btn--book').isVisible(), `${id}: [6] phone — scrolled, Book is in the sticky header AND in a bar at the foot of the screen`);
      if (axePath) {
        await p.evaluate(readFileSync(axePath, 'utf8'));
        const v = await p.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`));
        check(v.length === 0, `${id}: axe finds nothing on a phone`, v.join('\n        '));
      }
      if (shots && ['home', 'services'].includes(name)) { await settle(p); await p.waitForLoadState('networkidle'); await p.waitForTimeout(150); await p.screenshot({ path: `${shots}/${name}-${loc}-390.jpg`, type: 'jpeg', quality: 60, fullPage: true }); }
    }
    check(JSON.stringify(structure[`${name}:en`]) === JSON.stringify(structure[`${name}:cy`]), `${name}: [12] the Welsh page has the same sections, in the same order, as the English (${structure[`${name}:en`].length})`, `${structure[`${name}:en`].join(' ')}\n        ${structure[`${name}:cy`].join(' ')}`);
  }

  // ---- the home page: the hero, and what is above the fold ----
  for (const [loc, url] of [['en', '/salon/'], ['cy', '/cy/salon/']]) {
    for (const [vw, vh, crop] of [[1440, 900, 'hero-16x9'], [390, 844, 'hero-4x5']]) {
      await page.setViewportSize({ width: vw, height: vh }); await page.goto(B + url, { waitUntil: 'networkidle' }); await page.waitForTimeout(900);
      const h = await page.evaluate(() => { const hero = document.querySelector('.hero'); const r = hero.getBoundingClientRect(); const fold = window.innerHeight; return { w: Math.round(r.width), src: hero.querySelector('img').currentSrc, words: hero.querySelector('h1').textContent.trim().split(/\s+/).length, buttons: hero.querySelectorAll('.btn').length, paras: [...document.querySelectorAll('main p')].filter((n) => { const b = n.getBoundingClientRect(); return b.top < fold && b.bottom > 0 && n.offsetParent && !n.classList.contains('eyebrow'); }).map((n) => n.textContent.trim().split(/\s+/).length), stats: document.querySelectorAll('[class*="stat"], [class*="counter"]').length, header: getComputedStyle(document.querySelector('.site-header')).backgroundColor }; });
      check(h.w === vw && h.src.includes(crop), `home (${loc}) at ${vw}px: [4][5] the hero is full-bleed, on the ${crop.slice(5)} crop of the one approved photograph`, h.src);
      check(h.words <= 7 && h.buttons === 2 && h.paras.length === 1 && h.paras[0] <= 16 && h.stats === 0, `home (${loc}) at ${vw}px: [5] an H1 of ${h.words} words, two buttons, one line of ${h.paras[0]} words above the fold, and no stats strip`, JSON.stringify(h.paras));
      check(h.header === 'rgba(0, 0, 0, 0)', `home (${loc}) at ${vw}px: the header is transparent over the hero`);
      const boxes = await page.evaluate(() => { const hero = document.querySelector('.hero'); const res = {}; for (const [k, sel] of [['eyebrow', '.eyebrow'], ['h1', 'h1'], ['line', '.hero-line']]) { const n = hero.querySelector(sel); const r = n.getBoundingClientRect(); res[k] = { x: Math.max(0, r.x), y: Math.max(0, r.y), width: Math.min(r.width, window.innerWidth - r.x), height: r.height, colour: getComputedStyle(n).color }; n.style.visibility = 'hidden'; } return res; });
      const worst = {};
      for (const [k, b] of Object.entries(boxes)) { const file = path.join(out, `hero-${loc}-${vw}-${k}.png`); await page.screenshot({ path: file, clip: { x: b.x, y: b.y, width: Math.max(1, b.width), height: Math.max(1, b.height) } }); worst[k] = Number(spawnSync('python3', [path.join(REPO, 'scripts', 'luminance.py'), file, b.colour], { encoding: 'utf8' }).stdout.trim()); }
      check(worst.eyebrow >= 4.5 && worst.line >= 4.5 && worst.h1 >= 3, `home (${loc}) at ${vw}px: the hero's words sit on dark — eyebrow ${worst.eyebrow}:1, heading ${worst.h1}:1, line ${worst.line}:1, against the brightest of the picture behind them`, JSON.stringify(worst));
    }
  }
  // ---- [7] prices by level, with the time to allow, marked as unconfirmed ----
  for (const [loc, url, draft] of [['en', '/salon/prices/', 'Draft'], ['cy', '/cy/salon/prisiau/', 'Drafft']]) {
    await page.setViewportSize({ width: 1440, height: 900 }); await page.goto(B + url, { waitUntil: 'networkidle' });
    const t = await page.evaluate(() => ({ rows: document.querySelectorAll('tr[data-service]').length, cells: [...document.querySelectorAll('td[data-price]')].every((td) => /£\d+/.test(td.innerText) && /\d+ (h|min|awr|mun)/.test(td.innerText)), notice: (document.querySelector('.notice--draft') || {}).innerText || '', before: Boolean(document.querySelector('.notice--draft') && document.querySelector('.notice--draft').compareDocumentPosition(document.querySelector('table')) & Node.DOCUMENT_POSITION_FOLLOWING), tabs: document.querySelectorAll('.tabs a').length, groups: document.querySelectorAll('.matrix-group').length }));
    check(t.rows === feed.services.length && t.cells, `services (${loc}): [7] all ${t.rows} services, each level with its own price and its own time to allow`);
    check(t.notice.toLowerCase().includes(draft.toLowerCase()) && t.before, `services (${loc}): [7] the figures are under a “${draft}” notice, which comes before the first table`, t.notice.slice(0, 80));
    check(t.tabs === t.groups && t.tabs >= 3, `services (${loc}): ${t.tabs} anchor tabs, one for each table`);
    await page.locator('.tabs a').nth(1).click();
    check(await page.evaluate(() => { const g = document.querySelector('#g-1'); const r = g.getBoundingClientRect(); return r.top >= 0 && r.top < 300; }), `services (${loc}): a tab jumps to its table, clear of the sticky header`);
    const p = phone.page; await p.goto(B + url, { waitUntil: 'networkidle' });
    const vis = (lvl) => p.evaluate((l) => [...document.querySelectorAll(`td[data-level="${l}"]`)].filter((td) => td.offsetParent).length, lvl);
    const a = [await vis('l2'), await vis('l3')]; await p.locator('label[for="lvl-l3"]').click(); const b = [await vis('l2'), await vis('l3')];
    check(a[0] > 0 && a[1] === 0 && b[0] === 0 && b[1] > 0, `services (${loc}): phone — cards with a Level 2 / Level 3 switch`, JSON.stringify([a, b]));
    await p.locator('label[for="lvl-l2"]').click();
    const na = await p.evaluate(() => { const row = document.querySelector('tr[data-service="restyle"]'); const cell = [...row.querySelectorAll('td')].filter((td) => td.offsetParent); return { n: cell.length, text: cell.map((td) => td.innerText.trim()).join(' | '), width: cell[0] ? cell[0].querySelector('.na-words').getBoundingClientRect().width : 0 }; });
    check(na.n === 1 && na.width > 60 && !/£/.test(na.text) && /not offered|heb ei gynnig|ddim ar gael|ni chynigir/i.test(na.text), `services (${loc}): phone — a service not sold at Level 2 says so in words there: “${na.text.replace(/\s+/g, ' ')}”`, JSON.stringify(na));
  }
  // ---- [9] adults only and the patch-test rule are stated ----
  for (const [loc, urls, adult, patch] of [['en', ['/salon/how-it-works/', '/salon/terms/', '/salon/prices/'], /18 or over/, /48 hours/], ['cy', ['/cy/salon/sut-maen-gweithio/', '/cy/salon/telerau/', '/cy/salon/prisiau/'], /18 oed/, /48 awr/]]) {
    for (const url of urls) { await page.goto(B + url); const text = await page.evaluate(() => document.body.innerText); check(adult.test(text) && patch.test(text), `${url}: [9] adults only and the 48-hour allergy alert test are stated`); }
  }
  // ---- barbering is the inverted band ----
  await page.goto(B + '/salon/barbering/');
  const inv = await page.evaluate(() => ({ top: getComputedStyle(document.querySelector('.hero > .hero-body')).backgroundColor /* since 29 Nov 2026 the page opens with a photograph; the heading's panel is the ink ground */, text: getComputedStyle(document.querySelector('h1')).color, rule: getComputedStyle(document.querySelector('.rule-gold')).borderTopColor, rows: document.querySelectorAll('tr[data-service]').length }));
  check(inv.top === 'rgb(11, 11, 12)' && inv.text === 'rgb(255, 255, 255)' && inv.rule === 'rgb(209, 162, 63)' && inv.rows === 2, `barbering: an inverted page — ink ground, white type, a gold hairline — listing the ${inv.rows} gents services the booking system sells`, JSON.stringify(inv));
  // ---- [11] reduced motion ----
  const calm = await open({ reducedMotion: 'reduce' }); await calm.page.goto(B + '/salon/');
  check(await calm.page.evaluate(() => [...document.querySelectorAll('*')].filter((n) => { const c = getComputedStyle(n); return (c.animationName !== 'none' && c.animationDuration !== '0s') || c.transitionDuration.split(',').some((x) => parseFloat(x) > 0); }).length) === 0, 'home: [11] with reduced motion asked for, nothing animates or transitions');
  await calm.ctx.close();
  // ---- JavaScript off ----
  const off = await open({ javaScriptEnabled: false }); await off.page.goto(B + '/salon/');
  const nj = await off.page.evaluate(() => ({ header: getComputedStyle(document.querySelector('.site-header')).backgroundColor, book: Boolean(document.querySelector('.site-header .btn--book').offsetParent), h1: document.querySelector('h1').getBoundingClientRect().height > 0, imgs: document.images.length }));
  check(nj.header === 'rgb(255, 255, 255)' && nj.book && nj.h1, 'home: with JavaScript off the header is solid, Book is there, and the page reads');
  await off.page.goto(B + '/salon/prices/'); await off.page.setViewportSize({ width: 390, height: 844 }); await off.page.locator('label[for="lvl-l3"]').click();
  check(await off.page.evaluate(() => [...document.querySelectorAll('td[data-level="l2"]')].filter((td) => td.offsetParent).length) === 0, 'services: with JavaScript off the level switch still works on a phone');
  await off.ctx.close();
  // ---- learner work: the gallery and a portfolio, in the new chrome, still doing what they did ----
  for (const [id, url] of [['work (en)', '/work/'], ['work (cy)', '/cy/gwaith/'], ['portfolio (en)', '/work/sample-learner-a1/'], ['portfolio (cy)', '/cy/gwaith/sample-learner-a1/']]) {
    await page.setViewportSize({ width: 1440, height: 900 }); await page.goto(B + url, { waitUntil: 'networkidle' }); await page.evaluate(() => document.fonts.ready);
    const d = await page.evaluate(() => { const cs = (n) => getComputedStyle(n); const h1 = document.querySelector('h1'); return { h1: `${cs(h1).fontFamily.split(',')[0].replace(/"/g, '')} ${cs(h1).textTransform}`, fonts: [...new Set([...document.querySelectorAll('h1,h2,h3,p,a,li,span,label,figcaption,button,summary')].filter((n) => n.offsetParent).map((n) => cs(n).fontFamily.split(',')[0].replace(/"/g, '')))], old: [...document.styleSheets].map((x) => x.href || '').filter((h) => /main\.css|showcase\.css/.test(h)).length, book: Boolean(document.querySelector('.site-header .btn--book')), legal: Boolean(document.querySelector('.site-footer .sc-legal')), sliders: document.querySelectorAll('.ba.ba-on, .ba-on .ba').length, ba: document.querySelectorAll('[data-ba]').length, imgs: [...document.images].filter((i) => !i.closest('dialog') && (!i.getAttribute('width') || !i.getAttribute('height'))).length }; });   // the lightbox's <img> is empty until it is opened
    check(d.h1 === 'Archivo uppercase' && d.fonts.every((f) => ['Archivo', 'Inter', 'Cormorant Garamond' /* the accent serif, since 30 Nov 2026 */].includes(f)) && d.old === 0 && d.book && d.legal && d.imgs === 0, `${id}: the new header (with Book), footer and type; none of the old stylesheets; every image sized`, JSON.stringify(d));
    if (d.ba) {
      const moved = await page.evaluate(() => { const ba = document.querySelector('[data-ba]'); const range = ba.querySelector('.ba-range'); const stage = ba.querySelector('.ba-stage'); const before = getComputedStyle(stage).getPropertyValue('--pos') || getComputedStyle(ba).getPropertyValue('--pos'); range.value = 80; range.dispatchEvent(new Event('input', { bubbles: true })); const after = stage.style.getPropertyValue('--pos') || ba.style.getPropertyValue('--pos'); return { visible: range.offsetParent !== null, before: before.trim(), after: after.trim(), clip: getComputedStyle(ba.querySelector('.ba-clip')).clipPath }; });
      check(moved.visible && moved.after === '80%' && /inset/.test(moved.clip), `${id}: the before/after slider still slides (${moved.before} to ${moved.after})`, JSON.stringify(moved));
    }
    const zoom = page.locator('[data-lightbox]').first();
    if (await zoom.count()) { await zoom.click(); const openNow = await page.evaluate(() => document.querySelector('dialog.sc-lightbox').open); await page.keyboard.press('Escape'); check(openNow && !(await page.evaluate(() => document.querySelector('dialog.sc-lightbox').open)), `${id}: “view larger” opens the lightbox and Esc closes it`); }
    for (const w of [320, 768, 1440, 1920]) { await page.setViewportSize({ width: w, height: 900 }); await page.waitForTimeout(80); const o = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); check(o <= 0, `${id}: no overflow at ${w}px`, String(o)); }
    await page.setViewportSize({ width: 1440, height: 900 });
    if (axePath) { await page.evaluate(readFileSync(axePath, 'utf8')); const v = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`)); check(v.length === 0, `${id}: axe finds nothing`, v.join('\n        ')); }
    if (shots && id === 'work (en)') { await settle(page); await page.waitForLoadState('networkidle'); await page.screenshot({ path: `${shots}/work-en-1440.jpg`, type: 'jpeg', quality: 60, fullPage: true }); }
  }
  // ALL OF THE MENU (Mark, 29 Nov 2026): on a phone the salon's menu is rows with round pictures, like the academy's
  for (const url of ['/salon/', '/cy/salon/']) {
    await phone.page.goto(B + url); await phone.page.locator('.nav-toggle > summary').click(); await phone.page.locator('.nav-toggle .mega > summary').click(); await phone.page.waitForTimeout(700);
    const rows = await phone.page.evaluate(() => [...document.querySelectorAll('.nav-toggle .mega-tile a, .nav-toggle .site-nav > ul > li > a.nav-link')].map((a) => { const i = a.querySelector('img'); const r = a.getBoundingClientRect();
      return { name: a.textContent.trim().slice(0, 18), pic: Boolean(i && i.checkVisibility() && i.complete && i.naturalWidth > 0 && getComputedStyle(i).borderRadius === '50%' && Math.round(i.getBoundingClientRect().width) >= 44), tall: r.height >= 48 }; }));
    check(rows.length >= 6 && rows.every((x) => x.pic && x.tall), `menu on a phone (${url}): every point is a row with a round picture, 48px or taller`, JSON.stringify(rows.filter((x) => !x.pic || !x.tall).slice(0, 4)) + ' of ' + rows.length);
    check(await phone.page.evaluate(() => document.documentElement.scrollWidth - innerWidth) <= 0, `menu on a phone (${url}): nothing sideways`);
  }
  check(errors.length === 0, 'no script error, no failed request and no 404 on any of the eighteen pages', [...new Set(errors)].slice(0, 5).join('\n        '));
  await ctx.close(); await phone.ctx.close();
} finally { await browser.close(); server.close(); await fs.rm(out, { recursive: true, force: true }); }
console.log(`\n  salon_browser: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
