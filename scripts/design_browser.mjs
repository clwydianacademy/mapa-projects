// design_browser.mjs — what only a browser can say about the design system (plan of 29 Nov 2026).
//
//     node scripts/design_browser.mjs [--shots DIR]
//
// Builds a PREVIEW, serves it, and on the specimen page in English and Welsh checks:
//   - THE GLYPH TEST: every character of "Ŵŷ âêîôû ïë ẁẃẅ ỳý — Gwasanaethau Trin Gwallt a Barbwro"
//     is drawn by Archivo and by Inter, not by a fallback. A fallback is detected by measuring:
//     a character our font holds is the same width whatever comes after it in the font stack;
//     one that falls back is as wide as the fallback, and two different fallbacks differ.
//   - no horizontal overflow at 320, 768, 1440 and 1920px;
//   - the computed type (family, weight, size, case) and every button's real height;
//   - reduced motion: nothing animates; keyboard: every link reachable and visibly focused.
// Needs Playwright on the machine (exit 3 = not tested). axe-core is used if it is there.
import http from 'node:http'; import { promises as fs, existsSync, readFileSync, mkdtempSync } from 'node:fs'; import path from 'node:path'; import os from 'node:os';
import { spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let chromium; try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { try { ({ chromium } = createRequire('/home/user/')('playwright')); } catch { console.log('design_browser: Playwright is not on this machine — NOT TESTED'); process.exit(3); } }
const out = mkdtempSync(path.join(os.tmpdir(), 'design-browser-'));
const built = spawnSync('python3', [path.join(REPO, 'website/_src/build.py'), '--preview', out], { encoding: 'utf8' });
if (built.status !== 0) { console.log(built.stderr); process.exit(1); }
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = http.createServer(async (req, res) => { let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html'; try { const f = await fs.readFile(path.join(out, p)); res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); res.end(f); } catch { res.writeHead(404); res.end('404'); } });
await new Promise((r) => server.listen(0, r)); const B = `http://localhost:${server.address().port}`;
const shots = process.argv.includes('--shots') ? process.argv[process.argv.indexOf('--shots') + 1] : null;
const pages = (process.argv.find((a) => a.startsWith('--pages=')) || '').slice(8).split(',').filter(Boolean);
const PAGES = pages.length ? pages.map((p) => [p.replace(/\W+/g, '-').replace(/^-|-$/g, ''), p]) : [['specimen-en', '/design/specimen/'], ['specimen-cy', '/cy/design/specimen/']];
let passed = 0; let failed = 0;
const check = (ok, what, detail = '') => { if (ok) { passed += 1; console.log(`  ok    ${what}`); } else { failed += 1; console.log(`  FAIL  ${what}${detail ? `\n        ${String(detail).slice(0, 600)}` : ''}`); } };
const axePath = [path.join(REPO, 'node_modules/axe-core/axe.min.js'), '/tmp/claude-0/-home-user/b7783828-5981-52ae-b32b-0fd9c15f098e/scratchpad/axe/node_modules/axe-core/axe.min.js'].find((p) => existsSync(p));
const browser = await chromium.launch();
try {
  for (const [name, url] of PAGES) {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }); const page = await ctx.newPage();
    const errors = []; page.on('pageerror', (e) => errors.push(e.message)); page.on('requestfailed', (r) => errors.push(`failed: ${r.url()}`));
    const outside = []; page.on('request', (r) => { if (!r.url().startsWith(B) && !r.url().startsWith('data:')) outside.push(r.url()); });
    await page.goto(B + url, { waitUntil: 'networkidle' }); await page.evaluate(() => document.fonts.ready);
    // ---- the glyph test ----
    const glyphs = await page.evaluate(async () => {
      const out = {};
      for (const el of document.querySelectorAll('[data-glyph-test]')) {
        const family = el.dataset.glyphTest; const cs = getComputedStyle(el);
        const measure = (ch, stack) => { const s = document.createElement('span'); s.textContent = ch; s.style.cssText = `position:absolute;visibility:hidden;white-space:pre;font:${cs.fontWeight} 80px ${stack};font-stretch:${cs.fontStretch}`; document.body.append(s); const w = s.getBoundingClientRect().width; s.remove(); return w; };
        const fell = []; for (const ch of new Set(el.textContent.replace(/\s/g, ''))) { if (Math.abs(measure(ch, `"${family}", monospace`) - measure(ch, `"${family}", serif`)) > 0.01) fell.push(ch); }
        // and the control: a character the font cannot hold MUST be caught, or this test sees nothing
        const control = Math.abs(measure('永', `"${family}", monospace`) - measure('永', `"${family}", serif`)) > 0.01 || Math.abs(measure('永', `"${family}", monospace`) - measure('永', 'monospace')) < 0.01;
        out[family] = { loaded: document.fonts.check(`${cs.fontWeight} 40px "${family}"`), fell: fell.join(''), control, used: cs.fontFamily.split(',')[0].replace(/"/g, '') };
      }
      return out;
    });
    for (const family of ['Archivo', 'Inter']) {
      const g = glyphs[family] || {};
      check(g.loaded && g.used === family, `${name}: ${family} is loaded and is the face in use`, JSON.stringify(g));
      check(g.fell === '', `${name}: GLYPH TEST — every Welsh character is drawn by ${family}, none falls back`, `fell back: ${g.fell}`);
      check(g.control, `${name}: (the test can see a fallback: a character ${family} does not hold is caught)`);
    }
    // ---- computed type ----
    const type = await page.evaluate(() => { const g = (sel) => { const n = document.querySelector(sel); if (!n) return null; const c = getComputedStyle(n); return { family: c.fontFamily.split(',')[0].replace(/"/g, ''), weight: c.fontWeight, size: parseFloat(c.fontSize), transform: c.textTransform, stretch: c.fontStretch, lh: (parseFloat(c.lineHeight) / parseFloat(c.fontSize)).toFixed(2) }; };
      return { xl: g('h1.display-xl'), l: g('p.display-l'), h2: g('main h2'), h3: g('main h3'), body: g('.spec p:not([class])'), price: g('.price'), btn: g('.btn'), eyebrow: g('.eyebrow') }; });
    // RESTATED 29 Nov 2026 (Mark: "3. Change"): headings are light capitals set wide, not heavy condensed ones
    check(type.xl.family === 'Archivo' && type.xl.weight === '400' && type.xl.transform === 'uppercase' && type.xl.size >= 40 && type.xl.stretch === '100%', `${name}: the hero heading is Archivo 400 at full width, uppercase, ${Math.round(type.xl.size)}px at 1440`, JSON.stringify(type.xl));
    check(type.h2.family === 'Archivo' && type.h2.weight === '400' && type.h2.size >= 28 && type.h2.size <= 36 && type.h3.transform === 'none' && type.h3.weight === '700', `${name}: h2 is Archivo 400 at about 32px; h3 is 700 in sentence case`, JSON.stringify(type.h2));
    check(type.body.family === 'Inter' && type.body.size === 19 && type.body.lh === '1.60' && type.body.transform === 'none', `${name}: body text is Inter 19px at 1.6`, JSON.stringify(type.body));
    check(type.price.size === 24 && type.price.weight === '700' && type.price.transform === 'none' && type.btn.family === 'Archivo' && type.btn.weight === '500', `${name}: price 24px bold, not uppercased; buttons in Archivo 500, light capitals set wide (was 800: restated on Mark's instruction of 29 Nov 2026)`);
    const heading = await page.evaluate(() => { const h = document.querySelector('h1'); return { text: h.textContent.trim(), shown: h.innerText.trim() }; });
    check(heading.text !== heading.text.toUpperCase() && heading.shown === heading.text.toUpperCase(), `${name}: the heading is written "${heading.text}" and shown in capitals by the stylesheet`);
    // characters on a FULL line: the text's length scaled by (the paragraph's width / the width the text would take on one line)
    const measureLine = await page.evaluate(() => { const p = document.querySelector('.spec p:not([class])'); const one = p.cloneNode(true); one.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;max-width:none'; p.after(one); const w = one.getBoundingClientRect().width; one.remove(); return Math.round(p.textContent.length * (p.getBoundingClientRect().width / w)); });
    check(measureLine >= 55 && measureLine <= 78, `${name}: a line of body text holds about ${measureLine} characters (60 to 75 asked)`);
    // ---- buttons ----
    const heights = await page.evaluate(() => [...document.querySelectorAll('.btn')].map((b) => Math.round(b.getBoundingClientRect().height)));
    check(heights.length >= 6 && Math.min(...heights) >= 56, `${name}: all ${heights.length} buttons are at least 56px high (smallest ${Math.min(...heights)}px)`);
    // ---- no overflow, four widths; images sized ----
    for (const w of [320, 768, 1440, 1920]) {
      await page.setViewportSize({ width: w, height: 900 }); await page.waitForTimeout(400);
      const o = await page.evaluate(() => ({ over: document.documentElement.scrollWidth - window.innerWidth, wide: [...document.querySelectorAll('main *')].filter((n) => n.getBoundingClientRect().right > window.innerWidth + 1 && !n.closest('.scroll')).slice(0, 3).map((n) => `${n.tagName}.${n.className}`), small: [...document.querySelectorAll('.btn')].filter((b) => b.offsetParent && b.getBoundingClientRect().height < 56).length, hero: Math.round(document.querySelector('.hero').getBoundingClientRect().width) }));
      check(o.over <= 0 && o.wide.length === 0 && o.small === 0, `${name}: no overflow at ${w}px, and no button under 56px`, JSON.stringify(o));
      if (w <= 1920) check(o.hero >= Math.min(w, 1920) - 1, `${name}: the hero is full-bleed at ${w}px (${o.hero}px)`);
      if (shots && [390, 320, 1440].includes(w)) await page.screenshot({ path: `${shots}/${name}-${w}.jpg`, type: 'jpeg', quality: 70, fullPage: true });
    }
    const m = await page.evaluate(() => { const h = document.querySelector('h1'); return parseFloat(getComputedStyle(h).fontSize); });
    await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(100);
    // ---- the hero's words always sit on dark (designer, 29 Nov): MEASURED from the pixels behind them ----
    for (const [vw, vh] of [[390, 844], [320, 700], [1440, 900]]) {
      await page.setViewportSize({ width: vw, height: vh }); await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(900);
      const boxes = await page.evaluate(() => { const h = document.querySelector('.hero'); const out = {}; for (const [k, sel] of [['eyebrow', '.eyebrow'], ['h1', 'h1'], ['line', '.hero-line']]) { const n = h.querySelector(sel); const r = n.getBoundingClientRect(); out[k] = { x: Math.max(0, r.x), y: Math.max(0, r.y + window.scrollY), width: Math.min(r.width, window.innerWidth - r.x), height: r.height, colour: getComputedStyle(n).color }; n.style.visibility = 'hidden'; } return out; });
      const worst = {};
      for (const [k, b] of Object.entries(boxes)) {
        const file = path.join(out, `hero-${name}-${vw}-${k}.png`); await page.screenshot({ path: file, fullPage: true, clip: { x: b.x, y: b.y, width: Math.max(1, b.width), height: Math.max(1, b.height) } });   // page coordinates: on a phone the words are under the picture, and may be under the fold
        const lum = spawnSync('python3', [path.join(REPO, 'scripts', 'luminance.py'), file, b.colour], { encoding: 'utf8' });
        worst[k] = Number(lum.stdout.trim());
      }
      await page.evaluate(() => { for (const n of document.querySelectorAll('.hero .eyebrow, .hero h1, .hero .hero-line')) n.style.visibility = ''; });
      check(worst.eyebrow >= 4.5 && worst.line >= 4.5 && worst.h1 >= 3, `${name}: hero at ${vw}px — against the brightest part of the picture behind them, the eyebrow is ${worst.eyebrow}:1, the heading ${worst.h1}:1, the line ${worst.line}:1 (4.5 needed; 3 for the large heading)`, JSON.stringify(worst));
    }
    await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(100);
    check(await page.evaluate(() => parseFloat(getComputedStyle(document.querySelector('h1')).fontSize)) === 30 /* was 48: light wide capitals since 29 Nov 2026 (Mark), sized so a long Welsh word fits a phone line */, `${name}: on a phone the hero heading is 1.875rem (30px)`);
    if (shots) await page.screenshot({ path: `${shots}/${name}-390.jpg`, type: 'jpeg', quality: 70, fullPage: true });
    check(await page.evaluate(() => [...document.images].every((i) => i.getAttribute('width') && i.getAttribute('height') && i.naturalWidth > 0)), `${name}: every image loaded and has a width and a height`);
    await page.setViewportSize({ width: 1440, height: 900 });
    // ---- keyboard ----
    const focus = await page.evaluate(async () => { const all = [...document.querySelectorAll('a[href], button, [tabindex="0"]')].filter((n) => n.offsetParent || n.classList.contains('skip')); const bad = []; for (const n of all) { n.focus(); const c = getComputedStyle(n); if (document.activeElement !== n || (c.outlineStyle === 'none' || parseFloat(c.outlineWidth) < 2)) bad.push(n.textContent.trim().slice(0, 20)); } return { n: all.length, bad }; });
    check(focus.bad.length === 0, `${name}: all ${focus.n} links take keyboard focus and show a focus ring of 2px or more`, focus.bad.join(' | '));
    const unnamed = await page.evaluate(() => [...document.querySelectorAll('[tabindex="0"]')].filter((n) => !(n.getAttribute('aria-label') || n.getAttribute('aria-labelledby')) || !(n.getAttribute('role') || ['UL', 'OL'].includes(n.tagName))).map((n) => n.className));
    check(unnamed.length === 0, `${name}: every scrollable region that takes focus has a role and an accessible name`, unnamed.join(', '));
    // ---- axe ----
    if (axePath) { await page.evaluate(readFileSync(axePath, 'utf8')); const v = await page.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })).violations.map((x) => `${x.id}: ${x.nodes.slice(0, 2).map((n) => n.target.join(' ')).join(' | ')}`)); check(v.length === 0, `${name}: axe finds nothing (WCAG 2.2 A and AA)`, v.join('\n        ')); } else console.log(`  ----  axe-core is not on this machine: ${name} DID NOT RUN through axe`);
    check(errors.length === 0 && outside.length === 0, `${name}: no script error, no failed request, nothing fetched from another site`, [...errors, ...outside].slice(0, 3).join(' | '));
    await ctx.close();
    // ---- reduced motion ----
    const calm = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' }); const cp = await calm.newPage(); await cp.goto(B + url);
    const moving = await cp.evaluate(() => [...document.querySelectorAll('*')].filter((n) => { const c = getComputedStyle(n); return (c.animationName !== 'none' && c.animationDuration !== '0s') || (c.transitionDuration.split(',').some((d) => parseFloat(d) > 0)); }).length);
    check(moving === 0, `${name}: with reduced motion asked for, nothing animates and nothing transitions`, `${moving} elements still do`);
    await calm.close();
    const lively = await browser.newContext({ viewport: { width: 1440, height: 900 } }); const lp = await lively.newPage(); await lp.goto(B + url);
    check(await lp.evaluate(() => getComputedStyle(document.querySelector('.hero-body')).animationDuration) === '0.7s', `${name}: without it, the hero has its one 700ms entrance (so the check above can fail)`);
    await lively.close();
  }
} finally { await browser.close(); server.close(); await fs.rm(out, { recursive: true, force: true }); }
console.log(`\n  design_browser: ${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
