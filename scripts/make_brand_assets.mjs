// make_brand_assets.mjs — redraws the raster brand marks from the two SVGs that are their design.
//
//     node scripts/make_brand_assets.mjs && python3 scripts/make_brand_assets.py
//
// site/assets/img/seal.svg  -> seal-48/64/512/1024.png (transparent ground)
// site/favicon.svg          -> apple-touch-icon.png (180, on a heather square) and the three sizes favicon.ico is made of
// Change a colour in the SVGs, run this, commit. Needs Playwright on the machine; the .ico step needs Pillow.
import path from 'node:path';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { ({ chromium } = createRequire('/home/user/')('playwright')); }
const seal = readFileSync(path.join(REPO, 'site/assets/img/seal.svg'), 'utf8');
const fav = readFileSync(path.join(REPO, 'site/favicon.svg'), 'utf8');
const heather = fav.match(/<circle[^>]*fill="(#[0-9A-Fa-f]{6})"/)[1];
const tmp = path.join(REPO, 'site/assets/img/.ico-parts'); mkdirSync(tmp, { recursive: true });
const browser = await chromium.launch();
const shot = async (svg, size, file, ground) => {
  const page = await browser.newPage({ viewport: { width: size, height: size }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><html><body style="margin:0;background:${ground || 'transparent'}">${svg.replace('<svg ', `<svg width="${size}" height="${size}" style="display:block" `)}</body></html>`);
  writeFileSync(file, await page.screenshot({ type: 'png', omitBackground: !ground }));
  await page.close();
};
for (const size of [48, 64, 512, 1024]) await shot(seal, size, path.join(REPO, `site/assets/img/seal-${size}.png`));
await shot(fav, 180, path.join(REPO, 'site/assets/img/apple-touch-icon.png'), heather);
for (const size of [16, 32, 48]) await shot(fav, size, path.join(tmp, `${size}.png`));
await browser.close();
console.log('wrote the seal PNGs, the touch icon and the favicon parts');
