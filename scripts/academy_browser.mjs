// academy_browser.mjs — the academy's first slice in the new design, in a real browser (round D5).
//
//     node scripts/academy_browser.mjs [--shots DIR]
//
// Builds a PREVIEW, serves it, and opens the three pages in English and Welsh on a desk, a phone
// and at 320px. Needs Playwright on the machine (exit 3 = not tested). axe-core is used if there.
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
  try { ({ chromium } = createRequire('/home/user/')('playwright')); } catch { console.log('academy_browser: Playwright is not on this machine — NOT TESTED'); process.exit(3); }
}
const out = mkdtempSync(path.join(os.tmpdir(), 'academy-browser-'));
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
const cpd = JSON.parse(readFileSync(path.join(REPO, '_data/cpd-2027.json'), 'utf8'));
const diplomas = JSON.parse(readFileSync(path.join(REPO, '_data/courses.json'), 'utf8')).diplomas;
const units = new Set(cpd.cohorts.map((c) => c.unit)).size;
const TOTAL = units + diplomas.length;
const axePath = [path.join(REPO, 'node_modules/axe-core/axe.min.js'), '/tmp/claude-0/-home-user/b7783828-5981-52ae-b32b-0fd9c15f098e/scratchpad/axe/node_modules/axe-core/axe.min.js'].find((p) => existsSync(p));
const PAGES = [['home', '/', '/cy/'], ['courses', '/courses/', '/cy/cyrsiau/'], ['calendar', '/courses/cpd-calendar/', '/cy/cyrsiau/calendr-dpp/'],
  ['nvq-level-2-hairdressing', '/courses/nvq-level-2-hairdressing/', '/cy/cyrsiau/trin-gwallt-nvq-lefel-2/'],
  ['nvq-level-3-hairdressing', '/courses/nvq-level-3-hairdressing/', '/cy/cyrsiau/trin-gwallt-nvq-lefel-3/'],
  ['cpd-courses', '/courses/cpd-courses/', '/cy/cyrsiau/cyrsiau-dpp/'],
  ['funding', '/funding/', '/cy/ffioedd-a-chyllid/'],
  ['for-salons', '/for-salons/', '/cy/i-salonau/'],
  ['train-your-team', '/for-salons/train-your-team/', '/cy/i-salonau/hyfforddi-eich-tim/'],
  ['take-an-apprentice', '/for-salons/take-an-apprentice/', '/cy/i-salonau/cymryd-prentis/'],
  ['what-it-costs', '/for-salons/what-it-costs/', '/cy/i-salonau/y-gost/'],
  ['about', '/about/', '/cy/amdanom/'],
  ['guides', '/guides/', '/cy/canllawiau/'],
  ['guide-retraining', '/guides/retraining-as-a-hairdresser-in-wales/', '/cy/canllawiau/ailhyfforddi-fel-triniwr-gwallt-yng-nghymru/'],
  ['guide-worth', '/guides/what-your-qualification-is-worth/', '/cy/canllawiau/gwerth-eich-cymhwyster/'],
  ['guide-salon', '/guides/training-your-salon-team/', '/cy/canllawiau/hyfforddi-tim-eich-salon/'],
  ['contact', '/contact/', '/cy/cysylltu/'],
  ['privacy', '/privacy/', '/cy/preifatrwydd/'],
  ['nvq-level-2-barbering', '/courses/nvq-level-2-barbering/', '/cy/cyrsiau/barbro-nvq-lefel-2/'],
  ['hair-extensions-course', '/courses/hair-extensions-course/', '/cy/cyrsiau/cwrs-estyniadau-gwallt/'],
  ['perming-course', '/courses/perming-course/', '/cy/cyrsiau/cwrs-permio/'],
  ['hair-relaxing-course', '/courses/hair-relaxing-course/', '/cy/cyrsiau/cwrs-llacio-gwallt/'],
  ['consultation-retail-cpd', '/courses/consultation-retail-cpd/', '/cy/cyrsiau/dpp-ymgynghori-a-manwerthu/'],
  ['salon-business-course', '/courses/salon-business-course/', '/cy/cyrsiau/cwrs-busnes-salon/'],
  ['skin-cancer-awareness', '/courses/skin-cancer-awareness/', '/cy/cyrsiau/ymwybyddiaeth-canser-y-croen/'],
  ['colour-and-lightening', '/courses/colour-and-lightening/', '/cy/cyrsiau/cwrs-lliwio-a-goleuo/'],
  ['apprenticeships', '/apprenticeships/', '/cy/prentisiaethau/']];

let passed = 0; let failed = 0;
const check = (ok, what, detail = '') => { if (ok) { passed += 1; console.log(`  ok    ${what}`); } else { failed += 1; console.log(`  FAIL  ${what}${detail ? `\n        ${String(detail).slice(0, 700)}` : ''}`); } };
const browser = await chromium.launch();
const errors = [];
const open = async (opts = {}) => {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, ...opts });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(`${page.url()}: ${e.message}`));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()}: ${r.url()}`); });
  return { ctx, page };
};
const seen = new Map();   // address -> status, for the link check
const overflow = (page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);

try {
  const desk = await open();
  const phone = await open({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const narrow = await open({ viewport: { width: 320, height: 700 } });
  for (const [name, en, cy] of PAGES) {
    for (const [loc, url] of [['en', en], ['cy', cy]]) {
      const id = `${name} (${loc})`;
      const { page } = desk;
      await page.goto(B + url);
      await page.waitForTimeout(800);   // the hero's one 700ms entrance: measure what a visitor reads, not a frame of the fade
      check(await page.locator('h1').count() === 1, `${id}: one H1`);
      check(await page.getAttribute('html', 'lang') === (loc === 'en' ? 'en-GB' : 'cy'), `${id}: the page says its language`);
      check(await page.locator('link[rel=canonical]').count() === 1 && (await page.title()).length > 10, `${id}: the page keeps its title and canonical address`);
      const other = await page.getAttribute('a.lang-switch', 'href');
      check(other === (loc === 'en' ? cy : en), `${id}: the language switch goes to the same page in the other language`, other);
      const header = await page.evaluate(() => getComputedStyle(document.querySelector('.site-header')).backgroundColor);
      check(header === 'rgb(18, 10, 23)', `${id}: the header is the dark heather`, header);
      check(await overflow(page) <= 0, `${id}: no sideways scroll on a desk`);
      for (const w of [1024, 1280]) { await page.setViewportSize({ width: w, height: 800 }); check(await overflow(page) <= 0, `${id}: no sideways scroll at ${w}px`); }
      await page.setViewportSize({ width: 1440, height: 900 });
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); await new Promise((r) => setTimeout(r, 250)); });
      const blank = await page.evaluate(() => [...document.querySelectorAll('img')].filter((i) => (i.checkVisibility ? i.checkVisibility() : i.offsetParent) && !(i.complete && i.naturalWidth > 0))   /* a picture inside a menu that is shut is not on the page yet */.map((i) => (i.currentSrc || i.src).split('/').pop()));
      check(blank.length === 0, `${id}: every picture on the page loads`, blank.join(' '));
      const ghost = await page.evaluate(() => { const bg = (n) => { for (; n; n = n.parentElement) { const c = getComputedStyle(n).backgroundColor; if (c !== 'rgba(0, 0, 0, 0)') return c; } return 'rgb(255, 255, 255)'; };
        return [...document.querySelectorAll('main h2, main h3, main p, main li, main dt, main dd, main a, main summary, main td, main th')].filter((n) => n.offsetParent && n.textContent.trim() && getComputedStyle(n).color === bg(n)).map((n) => n.textContent.trim().slice(0, 30)).slice(0, 4); });
      check(ghost.length === 0, `${id}: no text is the same colour as what it sits on`, ghost.join(' | '));
      const links = await page.evaluate(() => [...document.querySelectorAll('main a[href^="/"], header a[href^="/"], footer a[href^="/"]')].map((a) => a.getAttribute('href').split(/[?#]/)[0]));
      const dead = [];
      // each address is asked for ONCE in the whole run: the pages share a header and a footer, and asking again for
      // every page made this run twenty minutes long
      for (const href of new Set(links)) { if (!seen.has(href)) seen.set(href, (await page.request.get(B + href)).status()); if (seen.get(href) !== 200) dead.push(href); }
      check(dead.length === 0, `${id}: every link on the page goes somewhere`, dead.join(' '));
      const text = await page.evaluate(() => document.body.innerText);
      if (['home', 'courses', 'calendar'].includes(name)) check(!/PLA\b|Personal Learning Account|Cyfrif Dysgu Personol/.test(text), `${id}: no PLA`);
      check(!/\b0\d{4} ?\d{6}\b|07\d{3} ?\d{6}/.test(text), `${id}: no telephone number`);
      if (axePath) {
        await page.addScriptTag({ path: axePath });
        const res = await page.evaluate(() => window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }));
        check(res.violations.length === 0, `${id}: axe finds nothing (WCAG 2.2 AA)`, res.violations.map((v) => `${v.id}: ${v.nodes.length} ${v.nodes[0].target}`).join(' | '));
      }
      if (shots) await page.screenshot({ path: path.join(shots, `academy-${name}-${loc}-desk.png`), fullPage: true });

      await phone.page.goto(B + url);
      check(await overflow(phone.page) <= 0, `${id}: no sideways scroll on a phone`);
      const small = await phone.page.evaluate(() => [...document.querySelectorAll('main a.btn, main a.audience, .chip label, .tabs a, .filters button, .nav-toggle summary')].filter((n) => n.offsetParent && n.getBoundingClientRect().height < 44).map((n) => `${n.textContent.trim().slice(0, 20)}=${Math.round(n.getBoundingClientRect().height)}`));
      check(small.length === 0, `${id}: every button and chip is at least 44px tall on a phone`, small.join(' '));
      if (shots) await phone.page.screenshot({ path: path.join(shots, `academy-${name}-${loc}-phone.png`), fullPage: true });
      await narrow.page.goto(B + url);
      check(await overflow(narrow.page) <= 0, `${id}: no sideways scroll at 320px`);
    }
  }

  // ---- the home page ----
  const { page } = desk;
  await page.goto(B + '/');
  check(await page.locator('.audiences a.audience').count() === 4, 'home: four audience buttons');
  const first = await page.evaluate(() => [...document.querySelectorAll('#next .card')].map((c) => c.querySelector('h3').textContent.trim()));
  const want = [...cpd.cohorts].sort((a, b) => a.dates[0].localeCompare(b.dates[0])).slice(0, 3).map((c) => c.title_en);
  check(JSON.stringify(first) === JSON.stringify(want), 'home: the next three CPD dates are the data file\'s first three', `${first} / ${want}`);
  // RESTATED 29 Nov 2026 (Mark: "we have approval"): this check used to DEFEND the old claim. The home page says the academy is an approved centre, and has no approval section.
  check((await page.locator('.trust').innerText()).includes('VTCT Approved Centre') && await page.locator('#status').count() === 0 && !/in progress|not yet regulated/i.test(await page.locator('main').innerText()), 'home: says VTCT Approved Centre, and nothing says approval is pending');
  await page.locator('.audiences a.audience').first().click();
  check(page.url().endsWith('/courses/?who=new'), 'home: "Start a career" opens the courses already filtered', page.url());
  check(await page.locator('#course-cards [data-course]:visible').count() === diplomas.filter((d) => d.who === 'new').length, 'courses: arriving with ?who=new shows only those courses');

  // ---- the courses page: filters ----
  await page.goto(B + '/courses/');
  check(await page.locator('#course-cards [data-course]').count() === TOTAL, `courses: every course is a card (${TOTAL})`);
  check((await page.locator('.filters .count').innerText()).includes(String(TOTAL)), 'courses: the count says how many');
  await page.locator('label[for=f-type-cpd]').click();
  check(await page.locator('#course-cards [data-course]:visible').count() === units, 'courses: "CPD unit" leaves the CPD units');
  check(page.url().includes('type=cpd'), 'courses: the choice is in the address');
  await page.locator('label[for=f-who-new]').click();
  check(await page.locator('#no-courses').isVisible(), 'courses: nothing matching says so in words');
  await page.locator('.filters .clear').click();
  check(await page.locator('#course-cards [data-course]:visible').count() === TOTAL && !page.url().includes('?'), 'courses: Clear brings every course back');
  await page.focus('#f-who-new'); await page.keyboard.press('Space');
  check(await page.locator('#f-who-new').isChecked(), 'courses: a chip works from the keyboard');
  const prices = await page.evaluate(() => [...document.querySelectorAll('#course-cards [data-type=cpd] .price')].map((n) => n.textContent));
  const real = new Set(cpd.cohorts.map((c) => `£${c.price}`));
  check(prices.length === units && prices.every((p) => real.has(p)), 'courses: every CPD price is one from the data file', prices.join(' '));
  const nojs = await open({ javaScriptEnabled: false });
  await nojs.page.goto(B + '/courses/?type=cpd');
  check(await nojs.page.locator('#course-cards [data-course]:visible').count() === TOTAL, 'courses: with JavaScript off every course is listed');
  check(!(await nojs.page.locator('.filters').isVisible()), 'courses: with JavaScript off there are no dead filter buttons');

  // ---- the calendar ----
  await page.goto(B + '/courses/cpd-calendar/');
  check(await page.locator('.calendar tbody tr').count() === cpd.cohorts.length, `calendar: every cohort is a row (${cpd.cohorts.length})`);
  const months = await page.locator('.month').count();
  check(months === new Set(cpd.cohorts.map((c) => c.dates[0].slice(0, 7))).size && await page.locator('.tabs a').count() === months, 'calendar: one block and one jump link for each month with a start');
  check(await page.locator('.calendar caption').count() === months, 'calendar: every table has a caption');

  // ---- register interest: every CPD course and every date opens the enquiry form already filled in ----
  check(await page.locator('.calendar .interest').count() === cpd.cohorts.length, 'calendar: every date has a Register interest button');
  await page.goto(B + '/courses/');
  check(await page.locator('#course-cards [data-type=cpd] .interest').count() === units, 'courses: every CPD card has a Register interest button');
  const top = await page.evaluate(() => { const a = document.querySelector('#course-cards [data-type=cpd] .interest'); a.scrollIntoView({ block: 'center' }); const r = a.getBoundingClientRect(); return document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2).closest('a') === a; });
  check(top, 'courses: the button is what a click lands on, not the card behind it');
  await page.goto(B + '/courses/cpd-calendar/');
  const firstCohort = [...cpd.cohorts].sort((a, b) => a.dates[0].localeCompare(b.dates[0]))[0];
  await page.locator('.calendar .interest').first().click();
  await page.waitForLoadState();
  check(new URL(page.url()).pathname === '/contact/' && page.url().endsWith('#register'), 'register interest: goes to the enquiry form', page.url());
  check(await page.locator('[name=enquiry]').inputValue() === 'cpd', 'register interest: "CPD dates" is already chosen');
  const msg = await page.locator('[name=message]').inputValue();
  check(msg.includes(firstCohort.title_en) && msg.includes('2027'), 'register interest: the course and its start date are already in the message', msg);
  await page.goto(B + '/contact/?course=' + encodeURIComponent('<img src=x onerror=alert(1)>') + '#register');
  check(!(await page.locator('[name=message]').inputValue()).includes('<') && await page.locator('main img[src=x]').count() === 0, 'register interest: an address somebody tampered with cannot put markup on the page');
  await page.goto(B + '/cy/cyrsiau/calendr-dpp/');
  await page.locator('.calendar .interest').first().click();
  await page.waitForLoadState();
  check(new URL(page.url()).pathname === '/cy/cysylltu/' && (await page.locator('[name=message]').inputValue()).startsWith('Hoffwn'), 'register interest: the Welsh page goes to the Welsh form, in Welsh');

  // ---- a CPD course page: every one of its dates can be asked about, and its buttons carry its name ----
  for (const u of new Set(cpd.cohorts.map((c) => c.unit))) {
    const mine = cpd.cohorts.filter((c) => c.unit === u);
    await page.goto(B + mine[0].page_en);
    check(await page.locator('.course-dates tbody tr').count() === mine.length && await page.locator('.course-dates .interest').count() === mine.length, `course ${u}: every date is a row with its own Register interest button (${mine.length})`);
    check((await page.locator('.course-dates').innerText()).includes(`£${mine[0].price}`), `course ${u}: the price beside the dates is the data file's`);
    const hrefs = await page.evaluate(() => [...document.querySelectorAll('main a[href*="/contact/"]')].map((a) => a.getAttribute('href')));
    check(hrefs.filter((h) => h.includes('course=')).length >= 2 && !hrefs.some((h) => /\/contact\/#register$/.test(h)), `course ${u}: the enquiry buttons carry the course's name into the form; none opens it empty`, hrefs.join(' '));
  }
  for (const d of diplomas) {
    await page.goto(B + d.path.en);
    const hrefs = await page.evaluate(() => [...document.querySelectorAll('main a[href*="/contact/"]')].map((a) => a.getAttribute('href')));
    check(hrefs.length > 0 && hrefs.every((h) => h.includes('course=')), `${d.id}: every enquiry button carries the diploma's name into the form`, hrefs.join(' '));
  }
  // ---- the enquiry form itself, in the new design ----
  await page.goto(B + '/contact/');
  const field = await page.evaluate(() => { const i = document.querySelector('#f-name'); const c = getComputedStyle(i); return { h: i.getBoundingClientRect().height, border: c.borderTopWidth, label: !!document.querySelector('label[for=f-name]') }; });
  check(field.h >= 48 && field.border === '2px' && field.label, 'contact: the form fields are full-size, bordered and labelled', JSON.stringify(field));
  check(await page.locator('input[name=ts]').inputValue() !== '', 'contact: the form is time-stamped (its script runs on the new page)');

  await page.goto(B + '/courses/');
  await page.locator('#course-cards [data-type=cpd] h3 a').first().click();
  check(/^\/courses\/[a-z0-9-]+\/$/.test(new URL(page.url()).pathname) && await page.locator('h1').count() === 1, 'courses: a CPD card opens its course page', page.url());

  // ---- the Courses menu: a panel of points, each with a small picture beside it ----
  await page.setViewportSize({ width: 1680, height: 950 }); await page.goto(B + '/'); await page.waitForTimeout(800);   // the bar's own menu shows from 1521px; below that it is the Menu drawer
  const panel = page.locator('.bar > .site-nav .mega');
  check(!(await panel.locator('.mega-panel').isVisible()), 'menu: the Courses panel is shut until asked for');
  await panel.locator('summary').focus(); await page.keyboard.press('Enter'); await page.waitForTimeout(400);
  const rows = await page.evaluate(() => [...document.querySelectorAll('.bar > .site-nav .menu-row')].map((a) => { const i = a.querySelector('img'); const r = i.getBoundingClientRect(); return { ok: i.complete && i.naturalWidth > 0, w: Math.round(r.width), h: Math.round(r.height), left: r.right <= a.querySelector('.menu-name').getBoundingClientRect().left, alt: i.alt.length > 3, tall: a.getBoundingClientRect().height >= 48 }; }));
  check(rows.length === TOTAL && rows.every((r) => r.ok && r.w === 56 && r.h === 56 && r.left && r.alt && r.tall), `menu: opened from the keyboard, every one of the ${TOTAL} courses is a row with its own round 56px picture to the left of its name`, JSON.stringify(rows.filter((r) => !(r.ok && r.w === 56 && r.left)).slice(0, 2)));
  const faces = await page.evaluate(() => ({ top: getComputedStyle(document.querySelector('.bar > .site-nav .mega > summary')).fontFamily.split(',')[0].replace(/"/g, ''), head: getComputedStyle(document.querySelector('.bar > .site-nav .menu-h')).fontFamily.split(',')[0].replace(/"/g, ''), point: getComputedStyle(document.querySelector('.bar > .site-nav .menu-name')).fontFamily.split(',')[0].replace(/"/g, ''), upper: getComputedStyle(document.querySelector('.bar > .site-nav .mega > summary')).textTransform }));
  check(faces.top === 'Archivo' && faces.head === 'Archivo' && faces.point === 'Archivo' && faces.upper === 'uppercase' && await page.locator('.bar > .site-nav .menu-card').count() === 4, 'menu: light capitals set wide throughout, and four picture cards across the top of the panel', JSON.stringify(faces));
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  check(!(await panel.locator('.mega-panel').isVisible()) && await page.evaluate(() => document.activeElement.tagName === 'SUMMARY'), 'menu: Esc shuts it and gives focus back to the word that opened it');
  await panel.locator('summary').click(); await page.locator('.bar > .site-nav .menu-row').first().click(); await page.waitForLoadState();
  check(new URL(page.url()).pathname === diplomas[0].path.en, 'menu: a row goes to its course', page.url());
  const plain = await open({ javaScriptEnabled: false, viewport: { width: 1680, height: 950 } });
  await plain.page.goto(B + '/'); await plain.page.locator('.bar > .site-nav .mega > summary').click();
  check(await plain.page.locator('.bar > .site-nav .menu-row').first().isVisible(), 'menu: it opens with JavaScript off');

  // …and in the Menu drawer on a phone: the same rows, round pictures, nothing sideways
  const ph = await open({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  await ph.page.goto(B + '/'); await ph.page.locator('.nav-toggle > summary').click(); await ph.page.locator('.nav-toggle .mega > summary').click(); await ph.page.waitForTimeout(400);
  const drawer = await ph.page.evaluate(() => ({ rows: document.querySelectorAll('.nav-toggle .menu-row').length, round: getComputedStyle(document.querySelector('.nav-toggle .menu-row img')).borderRadius, over: document.documentElement.scrollWidth - innerWidth, tall: [...document.querySelectorAll('.nav-toggle .menu-row')].every((a) => a.getBoundingClientRect().height >= 48) }));
  check(drawer.rows === TOTAL && drawer.round === '50%' && drawer.over <= 0 && drawer.tall, 'menu on a phone: every course a row with a round picture, 48px or taller, and no sideways scroll', JSON.stringify(drawer));
  // ALL OF THE MENU (Mark, 29 Nov 2026): every other point in the drawer is a row with a round picture too
  await ph.page.locator('.nav-toggle .mega > summary').click(); await ph.page.waitForTimeout(600);
  const points = await ph.page.evaluate(() => [...document.querySelectorAll('.nav-toggle .site-nav > ul > li > a.nav-link')].map((a) => { const i = a.querySelector('img'); const r = a.getBoundingClientRect();
    return { name: a.textContent.trim().slice(0, 18), pic: Boolean(i && i.checkVisibility() && i.complete && i.naturalWidth > 0 && getComputedStyle(i).borderRadius === '50%' && Math.round(i.getBoundingClientRect().width) >= 44), tall: r.height >= 48 }; }));
  check(points.length >= 5 && points.every((x) => x.pic && x.tall), 'menu on a phone: every point, not only the courses, is a row with a round picture', JSON.stringify(points.filter((x) => !x.pic || !x.tall).slice(0, 4)) + ' of ' + points.length);
  check(await ph.page.evaluate(() => document.documentElement.scrollWidth - innerWidth) <= 0, 'menu on a phone: with every point a picture row, still nothing sideways');
  await page.setViewportSize({ width: 1521, height: 900 }); await page.goto(B + '/cy/'); await page.waitForTimeout(300);
  check(await page.evaluate(() => [...document.querySelectorAll('.bar > .site-nav a.nav-link img')].every((i) => !i.checkVisibility())), 'menu: in the bar on a wide screen the points stay words, with no picture squeezed in');
  check(await overflow(page) <= 0 && await page.evaluate(() => { const b = document.querySelector('.brand').getBoundingClientRect(); const n = document.querySelector('.bar > .site-nav').getBoundingClientRect(); return n.left >= b.right; }), 'menu: at the narrowest width the bar shows it (1521px, Welsh), it neither overlaps the name nor pushes the page wide');

  check(errors.length === 0, 'no script error and no missing file on any page', errors.join(' | '));
} finally { await browser.close(); server.close(); }
console.log(`\nacademy_browser: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
