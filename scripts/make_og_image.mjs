// make_og_image.mjs — draws the social-share image (site/assets/img/og-image.png, 1200 x 630).
//
//     node scripts/make_og_image.mjs
//
// The words are the home page's own. No funding claim of any kind is on this image (Mark, 29 Nov 2026).
// Needs Playwright on the machine. The fonts and the seal are the repository's own files.
import path from 'node:path';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { ({ chromium } = createRequire('/home/user/')('playwright')); }
const b64 = (rel) => readFileSync(path.join(REPO, rel)).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: Archivo; src: url(data:font/woff2;base64,${b64('website/_design/fonts/archivo-display.woff2')}); font-weight: 100 900; font-stretch: 62% 125%; }
@font-face { font-family: Inter; src: url(data:font/woff2;base64,${b64('website/_design/fonts/inter-text.woff2')}); font-weight: 100 900; }
* { margin: 0; box-sizing: border-box; }
body { width: 1200px; height: 630px; background: #120A17; color: #fff; font-family: Inter, sans-serif; padding: 64px 72px; display: flex; flex-direction: column; border-top: 10px solid #D1A23F; }
.brand { display: flex; align-items: center; gap: 20px; font-family: Archivo; font-weight: 800; font-size: 34px; letter-spacing: 0.08em; text-transform: uppercase; }
.brand img { width: 72px; height: 72px; }
.brand small { display: block; font-size: 17px; letter-spacing: 0.24em; font-weight: 600; color: #D1A23F; }
h1 { margin-top: auto; font-family: Archivo; font-weight: 900; font-stretch: 72%; font-size: 118px; line-height: 0.92; text-transform: uppercase; }
p { margin-top: 26px; font-size: 30px; line-height: 1.3; max-width: 880px; }
.url { margin-top: 30px; font-size: 22px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; color: #D1A23F; }
</style></head><body>
<div class="brand"><img src="data:image/svg+xml;base64,${b64('site/assets/img/seal.svg')}" alt=""><span>Clwydian<small>Academy · CBC</small></span></div>
<h1>Train for the salon floor.</h1>
<p>Diplomas, CPD and apprenticeships, taught in a working training salon in St Asaph.</p>
<div class="url">clwydianacademy.co.uk</div>
</body></html>`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
await page.setContent(html);
await page.evaluate(() => document.fonts.ready);
writeFileSync(path.join(REPO, 'site/assets/img/og-image.png'), await page.screenshot({ type: 'png' }));
await browser.close();
console.log('wrote site/assets/img/og-image.png');
