// Klickfragen der Kontrollclips mit echten Tipps — gemessen dort, wo die Lernenden tippen: im Leitprogramm, in der
// eingebetteten Clip-Bühne (iframe), bei 390 px (Handy, Touch) und bei 1600 px.
//
//   node scripts/lp/prismen-zylinder/klick.mjs <bildordner>        (braucht den Vorschau-Server auf Port 8960)
//
// Warum eingebettet: Die Clip-Datei allein hat kein <meta name="viewport">; ein Handy-Chromium legt sie auf rund
// 980 px aus, und die gemessenen Pixel sind dann die dieser Auslegung, nicht die des Bildschirms (Befund H2 der
// Prüfung vom 26.12.2026: behauptet ±17 px, wirklich ±6.5 px). Im Leitprogramm ist die Bühne bei 390 px 374 px breit.
//
// Die Tipps stehen in klickpunkte.json (clips.py schreibt sie aus der Geometrie der Figur): Ziel in der Mitte und an
// allen Rändern und Ecken, jede Falle in der Mitte, an den Rändern und nahe der gemeinsamen Kante, dazu Tipps
// daneben. Je Tipp eine frische Seite. Geprüft wird die Rückmeldung (richtig_text, Text der Falle, falsch_text) und
// dass die kleinere Toleranz am Handy mindestens MIN_PX misst.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(HIER, '../../../'));
const { chromium } = require('playwright');
const B = process.argv[2] || '.';
const MIN_PX = 14;
const PUNKTE = JSON.parse(fs.readFileSync(path.join(HIER, 'klickpunkte.json'), 'utf8'));
const b = await chromium.launch();
let schlecht = 0, tipps = 0;
for (const [vw, vh] of [[390, 844], [1600, 1000]]) for (const clip of Object.keys(PUNKTE)) {
  let kopf = false;
  for (const [name, x, y, soll] of PUNKTE[clip]) {
    const handy = vw < 1000;
    const ctx = await b.newContext({ viewport: { width: vw, height: vh }, hasTouch: handy, isMobile: handy, deviceScaleFactor: handy ? 2 : 1 });
    const p = await ctx.newPage();
    await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
    await p.goto('http://localhost:8960/leitprogramme/prismen-zylinder.html');
    await p.waitForTimeout(600);
    const k = p.locator(`.clipkarte[data-clip="clips/${clip}.html"] .clip-start`);
    await k.scrollIntoViewIfNeeded();
    if (handy) await k.tap(); else await k.click();
    let fr = null;
    for (let i = 0; i < 40 && !fr; i++) { await p.waitForTimeout(150); fr = p.frames().find(f => f.url().includes(clip)); }
    if (!fr) { console.log(vw, clip, name, 'KEIN IFRAME'); schlecht++; await ctx.close(); continue; }
    const offen = () => fr.waitForFunction(() => document.getElementById('frage').style.display === 'block' && document.querySelector('.fr-tippbar'), null, { timeout: 9000 });
    try { await offen(); } catch {
      const r = await p.evaluate(() => { const q = document.querySelector('.clip-buehne iframe').getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2]; });
      if (handy) await p.touchscreen.tap(r[0], r[1]); else await p.mouse.click(r[0], r[1]);
      try { await offen(); } catch { console.log(vw, clip, name, 'KEINE KLICKFRAGE'); schlecht++; await ctx.close(); continue; }
    }
    await p.waitForTimeout(250);
    const ifr = await p.evaluate(() => { const r = document.querySelector('.clip-buehne iframe').getBoundingClientRect(); return { l: r.left, t: r.top, w: r.width, h: r.height }; });
    const m = await fr.evaluate(([x, y]) => {
      const F = FRAGEN.find(f => f.typ === 'klick');
      const L = document.querySelector('.fr-tippbar'), svg = L.querySelector('svg'), fe = L.querySelector('[data-fenster]').dataset.fenster.split(',').map(Number);
      const [x0, x1, y0, y1, bb, h, rd] = fe, r = svg.getBoundingClientRect(), q = r.width / bb;
      return { cx: r.left + (rd + (x - x0) / (x1 - x0) * (bb - 2 * rd)) * q, cy: r.top + (h - rd - (y - y0) / (y1 - y0) * (h - 2 * rd)) * q,
        pe: (bb - 2 * rd) / (x1 - x0) * q, tol: F.toleranz, iw: innerWidth,
        texte: { ok: F.richtig_text, falsch: F.falsch_text, ...Object.fromEntries((F.fallen || []).map((f, i) => ['fall' + i, f.text])) } };
    }, [x, y]);
    const s = ifr.w / m.iw, X = ifr.l + m.cx * s, Y = ifr.t + m.cy * s;
    if (!kopf) {
      kopf = true;
      const tol = [].concat(m.tol).map(t => t * m.pe * s);
      console.log(`[${vw} px · ${clip.slice(9)}: Bühne ${Math.round(ifr.w)} × ${Math.round(ifr.h)} px, 1 Einheit = ${(m.pe * s).toFixed(1)} px, Toleranz ±${tol.map(t => t.toFixed(1)).join(' / ±')} px]`);
      if (handy && Math.min(...tol) < MIN_PX) { console.log(`   TOLERANZ UNTER ${MIN_PX} px`); schlecht++; }
    }
    if (handy) await p.touchscreen.tap(X, Y); else await p.mouse.click(X, Y);
    await p.waitForTimeout(500);
    const text = await fr.evaluate(() => (document.querySelector('#frage .fr-rueck')?.innerText || '(keine Reaktion)').replace(/\s+/g, ' ').trim());
    const gut = text.includes(m.texte[soll]) && Object.entries(m.texte).every(([k_, t]) => k_ === soll || t === m.texte[soll] || !text.includes(t));
    tipps++;
    if (!gut) schlecht++;
    console.log(`${String(vw).padStart(4)}  ${name.padEnd(46)} ${soll.padEnd(6)} ${gut ? 'ok ' : 'FALSCH'}  «${text.slice(0, 60)}»`);
    await p.screenshot({ path: path.join(B, `klick-${vw}-${clip.slice(19)}-${name.replace(/[^a-zA-Z0-9äöüÄÖÜ]+/g, '_').slice(0, 30)}.png`) });
    await ctx.close();
  }
}
await b.close();
console.log(schlecht ? `KLICKFRAGEN: ${schlecht} BEFUNDE` : `KLICKFRAGEN BESTANDEN (${tipps} Tipps im Leitprogramm, 390 und 1600 px)`);
process.exit(schlecht ? 1 : 0);
