// Bildschirmfotos einzelner Teile der Seite (braucht den Vorschau-Server auf Port 8952):
//   node scripts/lp/potenzen-wurzeln/bilder.mjs <Breite> <h|d> <Zielpräfix> <CSS-Selektor> …
import { chromium } from 'playwright';
const [,, breite, dunkel, aus, ...sel] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: +breite, height: 900 }, colorScheme: dunkel === 'd' ? 'dark' : 'light' });
const p = await ctx.newPage();
const fehler = []; p.on('pageerror', e => fehler.push(String(e))); p.on('console', m => { if (m.type() === 'error') fehler.push(m.text()); });
await p.goto('http://localhost:8952/leitprogramme/potenzen-wurzeln.html');
await p.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
await p.waitForTimeout(1500);
await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
await p.waitForTimeout(800);
let k = 0;
for (const s of sel){ await p.locator(s).first().screenshot({ path: `${aus}-${k++}.png` }); }
if (fehler.length) console.log('Fehler:', fehler);
await b.close();
