// Bildschirmfotos der drei Simulationen an Start- und Randwerten der Regler (braucht den Vorschau-Server auf Port 8952):
//   node scripts/lp/potenzen-wurzeln/bilder-sims.mjs <Breite> <h|d> <Zielpräfix>
import { chromium } from 'playwright';
const [,, breite, dunkel, aus] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: +breite, height: 900 }, colorScheme: dunkel === 'd' ? 'dark' : 'light' });
const p = await ctx.newPage();
const fehler = []; p.on('pageerror', e => fehler.push(String(e)));
await p.goto('http://localhost:8952/leitprogramme/potenzen-wurzeln.html');
await p.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
await p.waitForTimeout(1500);
const setz = async (id, w) => { await p.evaluate(([id, w]) => { const f = document.getElementById(id); for (const k in w){ const i = f.querySelector('input[data-p="' + k + '"]'); i.value = w[k]; i.dispatchEvent(new Event('input', { bubbles: true })); } }, [id, w]); await p.waitForTimeout(300); };
const bild = async (id, n) => p.locator('#' + id).screenshot({ path: `${aus}-${id}-${n}.png` });
await bild('sim1', 'start'); await setz('sim1', { p: -4, q: 4 }); await bild('sim1', 'min'); await setz('sim1', { p: 4, q: -4 }); await bild('sim1', 'max'); await setz('sim1', { p: -4, q: -4 }); await bild('sim1', 'neg'); await setz('sim1', { p: 0, q: 0 }); await bild('sim1', 'null');
await bild('sim2', 'start'); await setz('sim2', { x: 10, n: 6 }); await bild('sim2', 'max'); await setz('sim2', { x: 0.1, n: 6 }); await bild('sim2', 'min'); await setz('sim2', { x: 4, n: 3 }); await bild('sim2', 'treffer');
await bild('sim3', 'start'); await setz('sim3', { m: 8, n: 1 }); await bild('sim3', 'max'); await setz('sim3', { m: -8, n: 6 }); await bild('sim3', 'min'); await setz('sim3', { m: 2, n: 3 }); await bild('sim3', '23'); await setz('sim3', { m: -3, n: 2 }); await bild('sim3', 'neg'); await setz('sim3', { m: 5, n: 4 }); await bild('sim3', 'krumm');
if (fehler.length) console.log(fehler);
await b.close();
