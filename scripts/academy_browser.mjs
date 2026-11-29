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
  ...[...new Set(cpd.cohorts.map((c) => c.unit))].sort().map((u) => [`course ${u}`, `/design/academy/courses/${u.toLowerCase()}/`, `/cy/design/academy/courses/${u.toLowerCase()}/`])];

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
      check(await page.locator('h1').count() === 1, `${id}: one H1`);
      check(await page.getAttribute('html', 'lang') === (loc === 'en' ? 'en-GB' : 'cy'), `${id}: the page says its language`);
      if (name.startsWith('course ')) check((await page.getAttribute('meta[name=robots]', 'content')).includes('noindex'), `${id}: not for search engines`);
      else check(await page.locator('link[rel=canonical]').count() === 1 && (await page.title()).length > 10, `${id}: the page keeps its title and canonical address`);
      const other = await page.getAttribute('a.lang-switch', 'href');
      check(other === (loc === 'en' ? cy : en), `${id}: the language switch goes to the same page in the other language`, other);
      const header = await page.evaluate(() => getComputedStyle(document.querySelector('.site-header')).backgroundColor);
      check(header === 'rgb(20, 33, 61)', `${id}: the header is navy`, header);
      check(await overflow(page) <= 0, `${id}: no sideways scroll on a desk`);
      const links = await page.evaluate(() => [...document.querySelectorAll('main a[href^="/"], header a[href^="/"], footer a[href^="/"]')].map((a) => a.getAttribute('href').split(/[?#]/)[0]));
      const dead = [];
      for (const href of new Set(links)) { const r = await page.request.get(B + href); if (r.status() !== 200) dead.push(href); }
      check(dead.length === 0, `${id}: every link on the page goes somewhere`, dead.join(' '));
      const text = await page.evaluate(() => document.body.innerText);
      check(!/PLA\b|Personal Learning Account|Cyfrif Dysgu Personol/.test(text), `${id}: no PLA`);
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
  check((await page.locator('#status').innerText()).includes('in progress'), 'home: approval is stated as in progress');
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

  // ---- a course page: its facts are the data file's, and every one of its dates can be asked about ----
  for (const u of new Set(cpd.cohorts.map((c) => c.unit))) {
    const mine = cpd.cohorts.filter((c) => c.unit === u);
    await page.goto(B + `/design/academy/courses/${u.toLowerCase()}/`);
    check(await page.locator('.course-dates tbody tr').count() === mine.length && await page.locator('.course-dates .interest').count() === mine.length, `course ${u}: every date is a row with its own Register interest button (${mine.length})`);
    const txt = await page.locator('main').innerText();
    check(txt.includes(`£${mine[0].price}`) && txt.includes(String(mine[0].glh)) && txt.includes(mine[0].assessment_en), `course ${u}: price, hours and assessment are the data file's`);
  }
  await page.goto(B + '/courses/');
  await page.locator('#course-cards [data-type=cpd] h3 a').first().click();
  check(/^\/courses\/[a-z0-9-]+\/$/.test(new URL(page.url()).pathname) && await page.locator('h1').count() === 1, 'courses: a CPD card opens its course page', page.url());

  check(errors.length === 0, 'no script error and no missing file on any page', errors.join(' | '));
} finally { await browser.close(); server.close(); }
console.log(`\nacademy_browser: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
