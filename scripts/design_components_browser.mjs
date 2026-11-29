// design_components_browser.mjs — the shared components, used in a real browser (round D2).
//
//     node scripts/design_components_browser.mjs [--shots DIR]
//
// Builds a PREVIEW, serves it, and on /design/components/ in English and Welsh USES each part:
// by keyboard, on a phone and a desk, with reduced motion, and with JavaScript switched off.
// The plan's acceptance for D2 is "keyboard, reduced motion, JS-off where stated".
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
  try { ({ chromium } = createRequire('/home/user/')('playwright')); } catch { console.log('design_components_browser: Playwright is not on this machine — NOT TESTED'); process.exit(3); }
}
const out = mkdtempSync(path.join(os.tmpdir(), 'design-components-'));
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
const cpd = JSON.parse(readFileSync(path.join(REPO, '_data/cpd-2027.json'), 'utf8'));
const axePath = [path.join(REPO, 'node_modules/axe-core/axe.min.js'), '/tmp/claude-0/-home-user/b7783828-5981-52ae-b32b-0fd9c15f098e/scratchpad/axe/node_modules/axe-core/axe.min.js'].find((p) => existsSync(p));

let passed = 0; let failed = 0;
const check = (ok, what, detail = '') => { if (ok) { passed += 1; console.log(`  ok    ${what}`); } else { failed += 1; console.log(`  FAIL  ${what}${detail ? `\n        ${String(detail).slice(0, 700)}` : ''}`); } };
const browser = await chromium.launch();
const open = async (url, opts = {}) => {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, ...opts });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('requestfailed', (r) => errors.push(`failed: ${r.url()}`));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(B + url, { waitUntil: 'networkidle' });
  return { ctx, page, errors };
};
const overflow = (page) => page.evaluate(() => ({ over: document.documentElement.scrollWidth - window.innerWidth, wide: [...document.querySelectorAll('body *')].filter((n) => n.getBoundingClientRect().right > window.innerWidth + 1 && n.offsetParent && !n.closest('.strip') && !n.closest('.scroll') && !n.closest('.matrix thead') && !(n.closest('details:not([open])') && !n.closest('summary'))).slice(0, 3).map((n) => `${n.tagName}.${n.className}`) }));

try {
  for (const [name, url, words] of [['en', '/design/components/', { salon: 'Salon', showing: /^Showing (\d+) courses? of (\d+)$/, menu: 'Menu' }], ['cy', '/cy/design/components/', { salon: 'Salon', showing: /^Yn dangos (\d+) cwrs o (\d+)$/, menu: 'Dewislen' }]]) {
    // ============ a desk, JavaScript on ============
    const { ctx, page, errors } = await open(url);
    const header = page.locator('.site-header');
    const bg = () => header.evaluate((n) => getComputedStyle(n).backgroundColor);
    check(await bg() === 'rgba(0, 0, 0, 0)', `${name}: header — transparent over the hero at the top of the page`, await bg());
    const book = header.locator('.btn--book');
    const bb = await book.boundingBox(); const hb = await header.boundingBox();
    check(await book.isVisible() && bb.height >= 56 && hb.x + hb.width - (bb.x + bb.width) < 80, `${name}: header — Book is far right and ${Math.round(bb.height)}px high`);
    const bookY = bb.y - hb.y;   // measured inside the header: on a preview the strip above it scrolls away, the header does not
    await page.evaluate(() => window.scrollTo(0, 1200)); await page.waitForTimeout(450);
    check(await bg() === 'rgb(255, 255, 255)' && await header.evaluate((n) => n.getBoundingClientRect().top) === 0, `${name}: header — solid, and still at the top, after scrolling`, await bg());
    check(Math.abs(((await book.boundingBox()).y - (await header.boundingBox()).y) - bookY) < 1 && Math.abs((await book.boundingBox()).x - bb.x) < 1 && await book.evaluate((n) => getComputedStyle(n).animationName === 'none'), `${name}: header — Book is in the same place and does not animate`);
    await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(300);

    // ---- mega-menu: disclosure, Esc, click outside, keyboard ----
    const mega = page.locator('.site-header > .wrap > .bar > .site-nav details.mega');
    const summary = mega.locator('summary');
    await summary.focus(); await page.keyboard.press('Enter');
    check(await mega.evaluate((d) => d.open) && await mega.locator('.mega-tile').count() === 4 && await mega.locator('.mega-tile img').first().isVisible(), `${name}: menu — Enter on “${words.salon}” opens four picture tiles`);
    check(await bg() !== 'rgba(0, 0, 0, 0)' || await mega.locator('.mega-panel').evaluate((n) => getComputedStyle(n).backgroundColor) === 'rgb(255, 255, 255)', `${name}: menu — the open panel is on a solid surface`);
    await page.keyboard.press('Tab');
    check(await page.evaluate(() => Boolean(document.activeElement.closest('.mega-tile'))), `${name}: menu — Tab goes into the tiles`);
    const label = await mega.locator('.mega-tile .label').first().evaluate((n) => ({ t: getComputedStyle(n).textTransform, text: n.textContent }));
    check(label.t === 'uppercase' && label.text !== label.text.toUpperCase() && await mega.locator('.mega-tile .tagline').count() === 4, `${name}: menu — each tile has an uppercase label (written in sentence case) and a tagline`);
    await page.keyboard.press('Escape');
    check(!(await mega.evaluate((d) => d.open)) && await page.evaluate(() => document.activeElement.tagName === 'SUMMARY'), `${name}: menu — Esc closes it and focus goes back to the button`);
    await summary.click(); await page.mouse.click(40, 700);   // was (700, 700): the hero's words are centred since 29 Nov 2026 and that point is now a button
    check(!(await mega.evaluate((d) => d.open)), `${name}: menu — a click outside closes it`);

    // ---- hero ----
    const hero = await page.evaluate(() => { const h = document.querySelector('.hero'); const i = h.querySelector('img'); return { w: h.getBoundingClientRect().width, src: i.currentSrc, words: h.querySelector('h1').textContent.trim().split(/\s+/).length, buttons: h.querySelectorAll('.btn').length, paras: h.querySelectorAll('p:not(.eyebrow)').length, pauseHidden: h.querySelector('.hero-pause').hidden, videos: h.querySelectorAll('video').length }; });
    check(hero.w === 1440 && /hero-16x9/.test(hero.src), `${name}: hero — full-bleed, with the 16:9 picture on a desk`, hero.src);
    check(hero.words <= 7 && hero.buttons === 2 && hero.paras === 1, `${name}: hero — an eyebrow, a heading of ${hero.words} words, one line, two buttons`);
    check(hero.videos === 0 && hero.pauseHidden, `${name}: hero — no film yet, so no pause button and nothing moving`);

    // ---- price matrix on a desk: a table, and the feed's own figures ----
    const group = feed.services[0].group; const want = feed.services.filter((s) => s.group === group);
    const rows = await page.evaluate(() => [...document.querySelectorAll('.matrix tbody tr')].map((tr) => ({ href: tr.querySelector('th a').getAttribute('href'), cells: [...tr.querySelectorAll('td.num')].map((td) => td.textContent.trim()), display: getComputedStyle(tr).display })));
    check(rows.length === want.length && rows[0].display === 'table-row' && !(await page.locator('.matrix-switch').isVisible()), `${name}: matrix — a table of ${rows.length} services on a desk, with no switch`);
    const wrongFig = want.filter((s, i) => !['l2', 'l3'].every((l, j) => (s.levels[l] ? rows[i].cells[j].endsWith(`£${s.levels[l].price}`) : !/£/.test(rows[i].cells[j]))) || !rows[i].href.startsWith(s.book));
    check(wrongFig.length === 0, `${name}: matrix — every price is the feed's, and every row links to booking on that service`, wrongFig.map((s) => s.id).join(', '));

    // ---- courses: every one listed; chips narrow; the count is said; the state is in the address ----
    const cards = page.locator('#course-cards [data-course]');
    const count = page.locator('.filters .count');
    const said = async () => (await count.textContent()).trim();
    check(await cards.count() === cpd.cohorts.length && words.showing.test(await said()) && Number((await said()).match(words.showing)[1]) === cpd.cohorts.length, `${name}: courses — all ${cpd.cohorts.length} courses of the 2027 calendar are listed: “${await said()}”`);
    check(await count.getAttribute('aria-live') === 'polite' && await count.getAttribute('role') === 'status', `${name}: courses — the count is a polite live region`);
    const prices = await cards.evaluateAll((list) => list.map((c) => c.querySelector('.price').textContent.trim()));
    check(prices.every((p, i) => p === `£${cpd.cohorts[i].price}`), `${name}: courses — every price on a card is the calendar's`, prices.join(' '));
    await page.locator('#f-level-3').focus(); await page.keyboard.press('Space');
    const l3 = cpd.cohorts.filter((c) => c.level === 3).length;
    check(await cards.evaluateAll((list) => list.filter((c) => !c.hidden).length) === l3 && Number((await said()).match(words.showing)[1]) === l3, `${name}: courses — the Level 3 chip, by keyboard, leaves ${l3}: “${await said()}”`);
    check(new URL(page.url()).searchParams.get('level') === '3', `${name}: courses — the choice is in the address (${new URL(page.url()).search})`);
    await page.reload({ waitUntil: 'networkidle' });
    check(await page.locator('#f-level-3').isChecked() && await cards.evaluateAll((list) => list.filter((c) => !c.hidden).length) === l3, `${name}: courses — opening that address shows the same filtered list`);
    await page.locator('label[for="f-length-short"]').click();
    check(await cards.evaluateAll((list) => list.filter((c) => !c.hidden).length) === 0 && await page.locator('#no-courses').isVisible(), `${name}: courses — a choice nothing matches says so in words`);
    await page.locator('.filters .clear').click();
    check(await cards.evaluateAll((list) => list.filter((c) => !c.hidden).length) === cpd.cohorts.length && new URL(page.url()).search === '', `${name}: courses — Clear filters brings them all back and empties the address`);
    const titles = await cards.evaluateAll((list) => list.map((c) => c.querySelector('h3').textContent.trim()));
    check(titles.every((t) => !/&(amp|#\d+|[a-z]+);/.test(t)), `${name}: courses — titles read as words (“${titles[0]}”), with no escaped characters showing`, titles.filter((t) => /&\w+;/.test(t)).join(' | '));
    const chip = await page.locator('.chip label').first().boundingBox();
    check(chip.height >= 48, `${name}: courses — a filter chip is ${Math.round(chip.height)}px high`);

    // ---- FAQ, before/after, strip ----
    const first = page.locator('.faq details').first();
    await first.locator('summary').focus(); await page.keyboard.press('Enter');
    check(await first.evaluate((d) => d.open) && await first.locator('.answer').isVisible(), `${name}: FAQ — a question opens from the keyboard`);
    const range = page.locator('.ba input[type=range]');
    const pos = () => page.locator('.ba').evaluate((n) => n.style.getPropertyValue('--pos'));
    await range.focus(); await page.keyboard.press('ArrowRight');
    check(await pos() === '55%' && /55/.test(await range.getAttribute('aria-valuetext')), `${name}: before/after — an arrow key moves the divide (${await pos()}) and the slider says where it is`);
    await page.locator('.ba button[data-ba="0"]').click();
    const after0 = await pos();
    await page.locator('.ba button[data-ba="100"]').click();
    check(after0 === '0%' && await pos() === '100%', `${name}: before/after — the two buttons jump to either picture`);
    const strip = page.locator('.strip');
    const left = await strip.evaluate((n) => n.scrollLeft); await page.waitForTimeout(1600);
    check(await strip.evaluate((n) => n.scrollLeft) === left && await strip.evaluate((n) => n.scrollWidth > n.clientWidth && getComputedStyle(n).scrollSnapType.includes('x') && n.tabIndex === 0), `${name}: strip — scrolls sideways with snap, takes keyboard focus, and does not move by itself`);

    // ---- arrival and footer ----
    const arrival = await page.evaluate(() => ({ rows: document.querySelectorAll('.arrival dl > div').length, tbc: document.querySelectorAll('.arrival .tbc').length, map: document.querySelector('.arrival .map').getAttribute('href'), iframes: document.querySelectorAll('iframe').length, legal: Boolean(document.querySelector('.site-footer .sc-legal')), text: document.querySelector('.arrival').innerText }));
    check(arrival.rows === 5 && /^https:\/\/www\.openstreetmap\.org\//.test(arrival.map) && arrival.iframes === 0, `${name}: arrival — address, sessions, parking, access and road; a drawn map that links out, no embedded map`);
    check(arrival.tbc >= 4 && arrival.text.includes(`${feed.hours[0].open}–${feed.hours[0].close}`), `${name}: arrival — the hours are the booking system's (${feed.hours[0].open}–${feed.hours[0].close}); the ${arrival.tbc} unconfirmed facts are marked [TBC]`);
    check(arrival.legal && await page.locator('.site-footer h2').count() === 3, `${name}: footer — three columns and the statutory line`);

    // ---- widths, images, focus, axe ----
    for (const w of [320, 768, 1440, 1920]) {
      await page.setViewportSize({ width: w, height: 900 }); await page.waitForTimeout(150);
      const o = await overflow(page);
      check(o.over <= 0 && o.wide.length === 0, `${name}: no overflow at ${w}px`, JSON.stringify(o));
      check(await header.locator('.btn--book').isVisible(), `${name}: Book is in the header at ${w}px`);
    }
    await page.setViewportSize({ width: 1440, height: 900 });
    check(await page.evaluate(() => [...document.images].every((i) => i.getAttribute('width') && i.getAttribute('height'))), `${name}: every image has a width and a height`);
    await page.keyboard.press('Tab');   // a focus ring is only owed to the KEYBOARD: tell the browser that is how we are moving
    const focus = await page.evaluate(() => { const list = [...document.querySelectorAll('a[href], button, summary, input, [tabindex="0"]')].filter((n) => n.offsetParent && !n.closest('details:not([open]) > :not(summary)')); const bad = []; for (const n of list) { n.focus(); const ring = n.matches('.chip input, .matrix-switch input') ? getComputedStyle(n.nextElementSibling) : n.matches('.card h3 a') ? getComputedStyle(n.closest('.card')) : getComputedStyle(n); if (document.activeElement !== n || ring.outlineStyle === 'none' || parseFloat(ring.outlineWidth) < 2) bad.push(`${n.tagName} ${n.textContent.trim().slice(0, 18)}`); } return { n: list.length, bad }; });
    check(focus.bad.length === 0, `${name}: all ${focus.n} controls take focus and show a ring of 2px or more`, focus.bad.slice(0, 6).join(' | '));
    if (axePath) {
      await page.evaluate(readFileSync(axePath, 'utf8'));
      const v = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`));
      check(v.length === 0, `${name}: axe finds nothing on a desk (WCAG 2.2 A and AA)`, v.join('\n        '));
    } else console.log(`  ----  axe-core is not on this machine: ${name} DID NOT RUN through axe`);
    if (shots) { await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); }); await page.waitForLoadState('networkidle'); await page.screenshot({ path: `${shots}/components-${name}-1440.jpg`, type: 'jpeg', quality: 62, fullPage: true }); }
    check(errors.length === 0, `${name}: no script error and no failed request on a desk`, errors.slice(0, 3).join(' | '));
    await ctx.close();

    // ============ a phone, JavaScript on ============
    const phone = await open(url, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
    const p = phone.page;
    const ph = await p.evaluate(() => ({ src: document.querySelector('.hero img').currentSrc, desk: getComputedStyle(document.querySelector('.site-header > .wrap > .bar > .site-nav')).display, toggle: getComputedStyle(document.querySelector('.nav-toggle')).display, h1: parseFloat(getComputedStyle(document.querySelector('h1')).fontSize) }));
    check(/hero-4x5/.test(ph.src) && ph.h1 === 30 /* was 48: light wide capitals since 29 Nov 2026 */, `${name}: phone — the hero takes the 4:5 picture and a 1.875rem heading`, ph.src);
    check(ph.desk === 'none' && ph.toggle !== 'none', `${name}: phone — the nav is one “${words.menu}” disclosure`);
    await p.locator('.nav-toggle > summary').click();
    await p.locator('.nav-toggle details.mega > summary').click();
    const mob = await p.evaluate(() => ({ tiles: document.querySelectorAll('.nav-toggle .mega-tile a').length, pics: [...document.querySelectorAll('.nav-toggle .mega-tile picture')].filter((x) => getComputedStyle(x).display !== 'none').length, h: Math.min(...[...document.querySelectorAll('.nav-toggle .site-nav a.nav-link, .nav-toggle .site-nav summary')].map((n) => n.getBoundingClientRect().height)), over: document.documentElement.scrollWidth - window.innerWidth }));
    // RESTATED 29 Nov 2026 (Mark: pictures for all of the menu): on a phone each tile is a row WITH its round picture, no longer a plain list
    check(mob.tiles === 4 && mob.pics === 4 && mob.h >= 56 && mob.over <= 0, `${name}: phone — the menu's tiles become rows with their pictures, each row ${Math.round(mob.h)}px high, nothing overflowing`, JSON.stringify(mob));
    await p.keyboard.press('Escape'); await p.keyboard.press('Escape');
    check(!(await p.locator('.nav-toggle').evaluate((d) => d.open)), `${name}: phone — Esc, twice, closes the inner menu then the nav`);
    const bar = p.locator('.book-bar');
    check(!(await bar.isVisible()), `${name}: phone — no Book bar while the hero is on screen`);
    await p.evaluate(() => window.scrollTo(0, document.querySelector('.hero').offsetHeight + 300)); await p.waitForTimeout(400);
    const barBox = await bar.boundingBox();
    check(await bar.isVisible() && barBox && Math.round(barBox.y + barBox.height) === 844 && (await bar.locator('.btn').boundingBox()).height >= 56, `${name}: phone — once the hero has gone, a Book bar is fixed to the foot of the screen`);
    // it must never sit on the thing that has focus: walk every control below the hero
    const hiddenBy = await p.evaluate(async () => { const bar = document.querySelector('.book-bar'); const list = [...document.querySelectorAll('main a[href], main button, main summary, main input, footer a')].filter((n) => n.offsetParent && !n.closest('.hero')); const bad = []; for (const n of list) { n.focus(); await new Promise((r) => setTimeout(r, 30)); if (!bar.classList.contains('is-on')) continue; const r = n.getBoundingClientRect(); const top = bar.getBoundingClientRect().top; if (r.bottom > top + 1 && r.top < window.innerHeight) bad.push(`${n.tagName} ${n.textContent.trim().slice(0, 16)} bottom ${Math.round(r.bottom)} > bar ${Math.round(top)}`); } return { n: list.length, bad }; });
    check(hiddenBy.bad.length === 0, `${name}: phone — tabbing through all ${hiddenBy.n} controls, the Book bar never covers the one in focus`, hiddenBy.bad.slice(0, 4).join(' | '));
    // the matrix: cards with a Level 2 / Level 3 switch
    await p.locator('#matrix').scrollIntoViewIfNeeded();
    const vis = (lvl) => p.evaluate((l) => [...document.querySelectorAll(`.matrix td[data-level="${l}"]`)].filter((td) => td.offsetParent).length, lvl);
    check(await p.locator('.matrix-switch').isVisible() && await vis('l2') > 0 && await vis('l3') === 0, `${name}: phone — the matrix is cards with a switch, showing Level 2`);
    await p.locator('label[for="lvl-l3"]').click();
    check(await vis('l3') > 0 && await vis('l2') === 0 && (await p.locator('label[for="lvl-l3"]').boundingBox()).height >= 56, `${name}: phone — the switch shows Level 3 instead`);
    if (shots) { await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); }); await p.waitForLoadState('networkidle'); await p.waitForTimeout(200); await p.screenshot({ path: `${shots}/components-${name}-390.jpg`, type: 'jpeg', quality: 62, fullPage: true }); }
    if (axePath) {
      await p.evaluate(readFileSync(axePath, 'utf8'));
      const v = await p.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`));
      check(v.length === 0, `${name}: axe finds nothing on a phone`, v.join('\n        '));
    }
    check(phone.errors.length === 0, `${name}: no script error on a phone`, phone.errors.slice(0, 3).join(' | '));
    await phone.ctx.close();

    // ============ JavaScript OFF ============
    const off = await open(url, { javaScriptEnabled: false });
    const o = off.page;
    const noJs = await o.evaluate(() => ({ header: getComputedStyle(document.querySelector('.site-header')).backgroundColor, filters: getComputedStyle(document.querySelector('.filters')).display, cards: [...document.querySelectorAll('[data-course]')].filter((c) => c.offsetParent).length, baControls: getComputedStyle(document.querySelector('.ba-controls')).display, baBoth: [...document.querySelectorAll('.ba-stage img')].every((i) => i.getBoundingClientRect().width > 100 && getComputedStyle(i).clipPath === 'none'), bar: getComputedStyle(document.querySelector('.book-bar')).display, book: Boolean(document.querySelector('.site-header .btn--book').offsetParent) }));
    check(noJs.header === 'rgb(255, 255, 255)', `${name}: JS off — the header is solid (never transparent text over a picture it cannot react to)`, noJs.header);
    check(noJs.filters === 'none' && noJs.cards === cpd.cohorts.length, `${name}: JS off — no filters, and all ${noJs.cards} courses are listed`);
    check(noJs.baControls === 'none' && noJs.baBoth, `${name}: JS off — before and after are shown side by side, with no dead slider`);
    check(noJs.bar === 'none' && noJs.book, `${name}: JS off — no Book bar, and Book is still in the header`);
    await o.locator('.site-header > .wrap > .bar > .site-nav details.mega > summary').click();
    check(await o.locator('.site-header > .wrap > .bar > .site-nav .mega-tile a').first().isVisible(), `${name}: JS off — the menu still opens (it is a <details>)`);
    await o.locator('.faq details summary').first().click();
    check(await o.locator('.faq .answer').first().isVisible(), `${name}: JS off — the FAQ still opens`);
    await o.setViewportSize({ width: 390, height: 844 });
    await o.locator('label[for="lvl-l3"]').click();
    check(await o.evaluate(() => [...document.querySelectorAll('.matrix td[data-level="l2"]')].filter((td) => td.offsetParent).length) === 0, `${name}: JS off — the Level 2 / Level 3 switch still works on a phone`);
    await off.ctx.close();

    // ============ reduced motion ============
    const calm = await open(url, { reducedMotion: 'reduce' });
    await calm.page.locator('.site-header > .wrap > .bar > .site-nav details.mega > summary').click();
    const moving = await calm.page.evaluate(() => [...document.querySelectorAll('*')].filter((n) => { const c = getComputedStyle(n); return (c.animationName !== 'none' && c.animationDuration !== '0s') || c.transitionDuration.split(',').some((d) => parseFloat(d) > 0); }).map((n) => n.className).slice(0, 4));
    check(moving.length === 0, `${name}: reduced motion — nothing animates or transitions, an open menu included`, moving.join(' | '));
    await calm.ctx.close();
    const lively = await open(url);
    await lively.page.locator('.site-header > .wrap > .bar > .site-nav details.mega > summary').click();
    const t = await lively.page.evaluate(() => ({ menu: getComputedStyle(document.querySelector('.mega[open] > .mega-panel')).animationDuration, hover: getComputedStyle(document.querySelector('.btn')).transitionDuration.split(',')[0].trim(), hero: getComputedStyle(document.querySelector('.hero-body')).animationDuration }));
    check(t.menu === '0.2s' && t.hover === '0.12s' && t.hero === '0.7s', `${name}: without it — hovers 120ms, the menu 200ms, the hero's one entrance 700ms`, JSON.stringify(t));
    await lively.ctx.close();
  }
} finally { await browser.close(); server.close(); await fs.rm(out, { recursive: true, force: true }); }
console.log(`\n  design_components_browser: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
