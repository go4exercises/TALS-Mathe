// Der Fragekasten der Kontrollclips in jedem Zustand (gestellt, jede Antwort gewählt) bei 1600 und 390 px:
// Er muss ganz in der Bühne liegen (die Bühne ist 1080 Einheiten hoch) und darf weder Bild noch Formel überdecken.
//
//   node scripts/lp/geraden-im-raum/kasten.mjs [<bildordner>]
//
// Kopie von scripts/lp/prismen-zylinder/kasten.mjs (nur Clipnamen angepasst). Nach dem Messskript der unabhängigen Prüfung vom 26.12.2026 (Befund M11: in 12 Zuständen ragte der Kasten mit der
// Rückmeldung unten aus der Bühne). Ohne Klick auf Play — der würde bei offener Frage weiterspielen.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const HIER = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HIER, '../../../');
const require = createRequire(ROOT);
const { chromium } = require('playwright');
const B = process.argv[2] || null;
const CLIPS = ['fahrplan', 'punktprobe', 'lage', 'schnittwinkel', 'lot'].map(n => 's4-3c-lp-kontrolle-' + n);
const b = await chromium.launch();
let schlecht = 0, zustaende = 0;
for (const clip of CLIPS) for (const [vw, vh] of [[1600, 1000], [390, 844]]) for (let wahl = 0; wahl < 3; wahl++) {
  const ctx = await b.newContext({ viewport: { width: vw, height: vh } });
  const p = await ctx.newPage();
  await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
  await p.goto('file://' + path.join(ROOT, 'clips', clip + '.html'));
  await p.evaluate(() => window.MathJax?.startup?.promise ?? null);
  const ft = await p.evaluate(() => FRAGEN.map(F => F.t)), dur = await p.evaluate(() => DUR);
  const mess = () => p.evaluate(() => {
    const s = document.getElementById('stage').getBoundingClientRect(), f = document.getElementById('frage').getBoundingClientRect(), k = 1080 / s.height;
    const ueber = [...document.querySelectorAll('.l')].filter(l => +l.style.opacity > 0.5).map(l => ({ t: l.textContent.trim().slice(0, 30), r: l.getBoundingClientRect() }))
      .filter(o => o.r.width && Math.min(o.r.right, f.right) - Math.max(o.r.left, f.left) > 2 && Math.min(o.r.bottom, f.bottom) - Math.max(o.r.top, f.top) > 2).map(o => o.t);
    return { oben: Math.round((f.top - s.top) * k), unten: Math.round((f.bottom - s.top) * k), links: Math.round((f.left - s.left) * k), rechts: Math.round((f.right - s.left) * k), ueber };
  });
  const pruef = async (k, zustand) => {
    const m = await mess(); zustaende++;
    const aus = m.unten > 1080 || m.oben < 0 || m.links < 0 || m.rechts > 1920;
    if (aus || m.ueber.length) { schlecht++; console.log(`${clip.slice(19)} ${vw} px Frage ${k + 1} ${zustand}: Kasten ${m.oben}–${m.unten}${aus ? ' AUSSERHALB DER BÜHNE' : ''}${m.ueber.length ? ' ÜBERDECKT ' + m.ueber.join(' | ') : ''}`); }
    if (B && (aus || m.ueber.length || (wahl === 0 && vw === 1600))) await p.screenshot({ path: path.join(B, `kasten-${clip.slice(19)}-${vw}-f${k + 1}-${zustand}.png`) });
  };
  for (let k = 0; k < ft.length; k++) {
    if (k > 0) { const r = await p.evaluate(() => { const r = document.getElementById('bar').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2]; });
      await p.mouse.click(r[0] + (ft[k] - 0.8) / dur * r[1], r[2]); }
    try { await p.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 8000 }); }
    catch { console.log(clip, vw, 'Frage', k + 1, 'ERSCHEINT NICHT'); schlecht++; break; }
    await p.waitForTimeout(150);
    if (wahl === 0) await pruef(k, 'gestellt');
    const F = await p.evaluate(k => ({ typ: FRAGEN[k].typ, richtig: FRAGEN[k].richtig }), k);
    let istR = wahl === F.richtig;
    if (F.typ === 'klick') {
      const pt = await p.evaluate(([k, wahl]) => { const F = FRAGEN[k], mi = z => Array.isArray(z[0]) ? [(z[0][0] + z[1][0]) / 2, (z[0][1] + z[1][1]) / 2] : z;
        const z = wahl === 0 ? mi(F.ziel) : wahl === 1 ? mi(F.fallen[0].bei) : [9.5, 0.6];
        const L = document.querySelector('.fr-tippbar'), svg = L.querySelector('svg'), fe = L.querySelector('[data-fenster]').dataset.fenster.split(',').map(Number);
        const [x0, x1, y0, y1, bb, h, rd] = fe, r = svg.getBoundingClientRect(), q = r.width / bb;
        return [r.left + (rd + (z[0] - x0) / (x1 - x0) * (bb - 2 * rd)) * q, r.top + (h - rd - (z[1] - y0) / (y1 - y0) * (h - 2 * rd)) * q]; }, [k, wahl]);
      await p.mouse.click(pt[0], pt[1]); istR = wahl === 0;
    } else await p.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[j].click(), wahl);
    await p.waitForTimeout(200);
    await pruef(k, istR ? 'richtig' : 'falsch' + (wahl + 1));
    if (istR) await p.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 5000 }).catch(() => {});
    else { await p.click('#frage .fr-weiter'); await p.waitForTimeout(200); }
  }
  await ctx.close();
}
await b.close();
console.log(schlecht ? `FRAGEKASTEN: ${schlecht} BEFUNDE in ${zustaende} Zuständen` : `FRAGEKASTEN BESTANDEN (${zustaende} Zustände, 1600 und 390 px: immer in der Bühne, nichts überdeckt)`);
process.exit(schlecht ? 1 : 0);
