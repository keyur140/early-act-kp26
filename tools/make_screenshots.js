// EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
// Author: KEYUR SHAILESHKUMAR PATEL
// ORCID: https://orcid.org/0009-0008-5261-043X
// Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
// Conducted independently; not an official Brunel University London project.
// SPDX-License-Identifier: AGPL-3.0-only
//
// Take the website screenshots used in the documents (docs/img/website_*.png).
//
// usage:  node tools/make_screenshots.js [offline-lib-folder]
//
// Needs Node.js and Playwright (npm install playwright; npx playwright install chromium).
// With no argument the pages load Leaflet and the OpenStreetMap background from the internet, as a visitor would.
// With an offline-lib-folder (a folder where you ran: npm install leaflet world-atlas topojson-client) nothing is
// downloaded: Leaflet comes from that folder, the map background is a plain sea colour and country outlines are
// drawn from world-atlas (Natural Earth, public domain). The pictures in this project were made in offline mode,
// so their map background is simplified. Dots, lists, numbers and charts are exactly what the website shows.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'docs', 'img');
const LIB = process.argv[2] ? path.resolve(process.argv[2]) : null;
const SITES = [['east_africa', path.join(ROOT, 'examples', 'east_africa', 'website')],
               ['india', path.join(ROOT, 'examples', 'india', 'website')],
               ['world', path.join(ROOT, 'examples', 'world', 'website')]].filter(([, d]) => fs.existsSync(d));
const TYPES = { '.html': 'text/html', '.js': 'application/javascript', '.json': 'application/json',
                '.css': 'text/css', '.png': 'image/png' };
// a 1x1 sea-coloured PNG, used instead of map tiles in offline mode
const SEA = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGO4/+jZfwAI8gPJkQ3yNQAAAABJRU5ErkJggg==', 'base64');

function serve(dir) {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const rel = decodeURIComponent(req.url.split('?')[0]);
      const file = path.join(dir, rel === '/' ? 'index.html' : rel);
      if (!file.startsWith(dir) || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

(async () => {
  let offline = null;
  if (LIB) {
    const nm = path.join(LIB, 'node_modules');
    const topo = require(path.join(nm, 'topojson-client'));
    const world = JSON.parse(fs.readFileSync(path.join(nm, 'world-atlas', 'countries-50m.json'), 'utf8'));
    offline = {
      js: fs.readFileSync(path.join(nm, 'leaflet', 'dist', 'leaflet.js'), 'utf8') +
          '\n;(function(){var m=L.map;L.map=function(){var x=m.apply(this,arguments);window.__map=x;return x;};})();',
      css: fs.readFileSync(path.join(nm, 'leaflet', 'dist', 'leaflet.css'), 'utf8'),
      land: topo.feature(world, world.objects.countries),
    };
  }
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  for (const [name, dir] of SITES) {
    const srv = await serve(dir);
    const url = `http://127.0.0.1:${srv.address().port}/index.html`;
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
    const page = await ctx.newPage();
    if (offline) {
      const H = { 'Access-Control-Allow-Origin': '*' };
      await page.route('**/leaflet.js', r => r.fulfill({ contentType: 'application/javascript', headers: H, body: offline.js }));
      await page.route('**/leaflet.css', r => r.fulfill({ contentType: 'text/css', headers: H, body: offline.css }));
      await page.route('**/*.tile.openstreetmap.org/**', r => r.fulfill({ contentType: 'image/png', body: SEA }));
    }
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForTimeout(2500);
    if (offline) {
      await page.evaluate((fc) => {
        const m = window.__map; m.createPane('land'); m.getPane('land').style.zIndex = 250;
        L.geoJSON(fc, { pane: 'land', style: { color: '#a9a394', weight: 1, fillColor: '#f6f3ea', fillOpacity: 1 } }).addTo(m);
      }, offline.land);
      await page.waitForTimeout(1500);
    }
    // whole page, Easy view then Expert view
    await page.screenshot({ path: path.join(OUT, `website_${name}_easy.png`), fullPage: true });
    await page.click('#bExp'); await page.waitForTimeout(1200);
    await page.screenshot({ path: path.join(OUT, `website_${name}_expert.png`), fullPage: true });
    // one market opened (second place in the watch list), Easy then Expert
    await page.click('#bEasy'); await page.waitForTimeout(600);
    await page.click('#list > *:nth-child(2)'); await page.waitForTimeout(1200);
    await (await page.$('#detail')).screenshot({ path: path.join(OUT, `website_${name}_market_easy.png`) });
    await page.click('#bExp'); await page.waitForTimeout(1000);
    await (await page.$('#detail')).screenshot({ path: path.join(OUT, `website_${name}_market_expert.png`) });
    console.log('written 4 screenshots for', name);
    await ctx.close();
    srv.close();
  }
  await browser.close();
})();
