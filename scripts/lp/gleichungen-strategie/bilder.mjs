// Bildschirmfotos einzelner Teile der Seite (braucht den Server auf Port 8954):
//   node scripts/lp/gleichungen-strategie/bilder.mjs <Breite> <h|d> <Zielpräfix> <CSS-Selektor> …
import { chromium } from 'playwright';
const [,, breite, dunkel, aus, ...sel] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: +breite, height: 900 }, colorScheme: dunkel === 'd' ? 'dark' : 'light' });
const p = await ctx.newPage();
await p.goto('http://localhost:8954/leitprogramme/gleichungen-strategie.html');
await p.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
await p.waitForTimeout(1500);
await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
await p.waitForTimeout(800);
let k = 0;
for (const s of sel){ await p.locator(s).first().screenshot({ path: `${aus}-${k++}.png` }); }
await b.close();
