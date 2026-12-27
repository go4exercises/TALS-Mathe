// Prüft die fünf Simulationen des Leitprogramms Geraden in Ebene und Raum im Browser.
//
//   node scripts/lp/geraden-im-raum/pruef-sims.mjs [http://127.0.0.1:8965]
//
// (1) Jeder Regler hat höchstens (Breite in Pixeln)/3 Stufen — bei 1280 px und bei 360 px (HOWTO §15).
// (2) Jeder Regler einzeln durch alle Stufen, die übrigen an beiden Enden und in der Mitte: kein NaN/undefined in Text
//     und Zeichnung, kein Konsolenfehler.
// (3) Jede Gerade, die eine Simulation zeigen kann, steht in der Sperrliste FEST (hier unabhängig vom Seitencode
//     aufgezählt): Die Zufallsübungen stellen keine Aufgabe, die schon in einer Simulation vorkommt.
import { chromium } from 'playwright';
import fs from 'fs';

const BASIS = process.argv[2] || 'http://127.0.0.1:8965';
const html = fs.readFileSync(new URL('../../../leitprogramme/geraden-im-raum.html', import.meta.url), 'utf8');
const FEST = JSON.parse('[' + html.match(/var FEST = \[(.*?)\];/s)[1].replace(/'/g, '"') + ']');
const browser = await chromium.launch();
let fehler = 0;
const melde = (ok, t) => { if (!ok) fehler++; console.log((ok ? '  ok       ' : '  [FEHLER] ') + t); };

for (const breite of [1280, 360]) {
  const page = await browser.newPage({ viewport: { width: breite, height: 900 } });
  const konsole = [];
  page.on('pageerror', e => konsole.push(String(e)));
  await page.route('**/vendor/mathjax/**', r => r.abort());
  await page.goto(BASIS + '/leitprogramme/geraden-im-raum.html');
  await page.waitForTimeout(600);
  const r = await page.evaluate(() => {
    const aus = [];
    document.querySelectorAll('figure.sim').forEach(sim => {
      const regler = [...sim.querySelectorAll('input[type=range]')];
      const e = { id: sim.id, stufen: [], kaputt: 0, zustaende: 0 };
      const setz = (r, v) => { r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); };
      const pruef = () => { e.zustaende++;
        if (/NaN|undefined|Infinity/.test(sim.textContent) || /NaN|undefined|Infinity/.test(sim.querySelector('svg') ? sim.querySelector('svg').innerHTML : '')) e.kaputt++; };
      regler.forEach(r => { const n = Math.round((+r.max - +r.min) / (+r.step || 1)); e.stufen.push([r.id || r.getAttribute('aria-label'), n, Math.round(r.getBoundingClientRect().width)]); });
      regler.forEach((r, i) => {
        const andere = regler.filter((x, j) => j !== i);
        ['min', 'mitte', 'max'].forEach(wo => {
          andere.forEach(a => setz(a, wo === 'min' ? a.min : wo === 'max' ? a.max : (+a.min + Math.round((+a.max - +a.min) / (+a.step || 1) / 2) * (+a.step || 1))));
          for (let v = +r.min; v <= +r.max + 1e-9; v += (+r.step || 1)) { setz(r, v); pruef(); }
        });
      });
      aus.push(e);
    });
    return aus;
  });
  console.log('Breite ' + breite + ' px');
  r.forEach(e => {
    const zuFein = e.stufen.filter(s => s[1] > s[2] / 3);
    melde(!zuFein.length && !e.kaputt, e.id + ': ' + e.stufen.map(s => s[1] + ' Stufen auf ' + s[2] + ' px').join(', ') + ' · ' + e.zustaende + ' Zustände, kaputt ' + e.kaputt);
  });
  melde(!konsole.length, 'keine Laufzeitfehler' + (konsole.length ? ': ' + konsole.slice(0, 3).join(' | ') : ''));
  if (breite === 1280) {
    const k = await page.evaluate((FEST) => {
      const S = {}; FEST.forEach(x => { S[x] = true; });
      const K = window.__lpKeys, fehlt = [];
      let n = 0;
      const g = (A, u, wo) => { if (!u.some(x => x)) return; n++; if (!S[K.gkey(A, u)]) fehlt.push(wo + ' ' + JSON.stringify([A, u])); };
      const w = (u, v, wo) => { if (!v.some(x => x)) return; n++; if (!S[K.wkey(u, v)]) fehlt.push(wo + ' ' + JSON.stringify([u, v])); };
      for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) { g([-2, 1], [a, b], 'sim1'); w([1, 3], [a, b], 'sim4'); }
      g([-1, 4], [2, -1], 'sim2');
      g([1, 2, 0], [1, 1, 1], 'sim3');
      [[6, 1, 3], [6, 1, 4], [3, 4, 2], [5, 3, 3]].forEach(B => [[-1, 2, 0], [-2, -2, -2], [2, -4, 1], [1, 0, 1]].forEach(v => g(B, v, 'sim3')));
      g([4, 4], [4, 3], 'sim5'); g([-5, -2], [2, 1], 'sim5'); g([-4, 3], [4, -2], 'sim5');
      return { n, fehlt };
    }, FEST);
    melde(!k.fehlt.length, k.n + ' Geraden und Richtungspaare der Simulationen in der Sperrliste' + (k.fehlt.length ? ' — fehlt: ' + k.fehlt.slice(0, 6).join('; ') : ''));
  }
  await page.close();
}
await browser.close();
console.log(fehler ? fehler + ' FEHLER' : 'ALLE SIMULATIONEN BESTANDEN');
process.exit(fehler ? 1 : 0);
