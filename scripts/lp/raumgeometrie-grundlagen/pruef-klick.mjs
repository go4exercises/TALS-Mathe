//   node scripts/lp/raumgeometrie-grundlagen/pruef-klick.mjs      (Server auf Port 8959; NUR=lagen K=1 für einen Clip)
// Echte Tipps auf die Klickfragen, EINGEBETTET im Leitprogramm (Clip-Bühne mit iframe) bei 1600 und 390 px:
// Ziel (Mitte, beide Enden), jede Falle (Mitte, Enden, Zwischenstellen), jede Nachbarstrecke aus NACHBAR, ein Tipp daneben.
import { chromium } from 'playwright';
const S = process.env.BILDER || '';   // Ordner für Bildschirmfotos (leer: keine)
const JOBS = (process.env.NUR ? [['s4-1-lp-kontrolle-' + process.env.NUR, +process.env.K]] : [['s4-1-lp-kontrolle-schraegbild', 1], ['s4-1-lp-kontrolle-lagen', 1], ['s4-1-lp-kontrolle-ebenenwinkel', 0]]);
const b = await chromium.launch();
let falsch = 0, gesamt = 0;
for (const [clip, k] of JOBS) for (const [vw, vh, touch] of [[1600, 1000, false], [390, 844, true]]) {
  const tipp = async (name, q, zielIdx, erwartet, bild) => {
    const ctx = await b.newContext({ viewport: { width: vw, height: vh }, hasTouch: touch });
    const p = await ctx.newPage();
    await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
    await p.goto('http://127.0.0.1:8959/leitprogramme/raumgeometrie-grundlagen.html');
    await p.evaluate(() => window.MathJax?.startup?.promise ?? null);
    const knopf = p.locator(`.clipkarte[data-clip$="${clip}.html"] .clip-start`);
    await knopf.scrollIntoViewIfNeeded(); await knopf.click();
    const el = await p.waitForSelector('.clip-buehne iframe'); const fr = await el.contentFrame();
    await fr.waitForFunction(() => typeof FRAGEN !== 'undefined' && document.getElementById('frage'));
    await fr.evaluate(() => window.MathJax?.startup?.promise ?? null);
    const ab = async () => { const r = await el.boundingBox(); return r; };
    const ft = await fr.evaluate(() => FRAGEN.map(F => F.t)), dur = await fr.evaluate(() => DUR);
    for (let j = 0; j < k; j++) {
      await fr.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 12000 }); await p.waitForTimeout(120);
      await fr.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[FRAGEN[j].richtig].click(), j);
      await fr.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 5000 });
      const r = await fr.evaluate(() => { const r = document.getElementById('bar').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2]; });
      const o = await ab(); await p.mouse.click(o.x + r[0] + (ft[j + 1] - 0.8) / dur * r[1], o.y + r[2]); }
    await fr.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 12000 });
    await p.waitForTimeout(150);
    const o = await fr.evaluate(([k, zielIdx, q]) => { const F = FRAGEN[k]; const L = [...document.querySelectorAll('.l')].find(l => +l.style.opacity > 0.5 && l.querySelector('[data-fenster]'));
      const svg = L.querySelector('svg'), [x0, x1, y0, y1, b, h, rd] = L.querySelector('[data-fenster]').dataset.fenster.split(',').map(Number), r = svg.getBoundingClientRect();
      const z = zielIdx === -1 ? F.ziel : Array.isArray(zielIdx) ? zielIdx : F.fallen[zielIdx].bei, x = z[0][0] + (z[1][0] - z[0][0]) * q, y = z[0][1] + (z[1][1] - z[0][1]) * q;
      const sx = rd + (x - x0) / (x1 - x0) * (b - 2 * rd), sy = h - rd - (y - y0) / (y1 - y0) * (h - 2 * rd);
      const st = document.getElementById('stage').getBoundingClientRect();
      return { cx: r.left + sx / b * r.width, cy: r.top + sy / h * r.height, pxJeE: (b - 2 * rd) / (x1 - x0) * r.width / b, tol: F.toleranz, fallen: (F.fallen || []).map(f => f.bei), buehne: [Math.round(st.width), Math.round(st.height)] }; }, [k, zielIdx, q]);
    const r0 = await ab();
    if (touch) await p.touchscreen.tap(r0.x + o.cx, r0.y + o.cy); else await p.mouse.click(r0.x + o.cx, r0.y + o.cy);
    await p.waitForTimeout(250);
    const rueck = await fr.evaluate(() => document.querySelector('#frage .fr-rueck')?.textContent || '');
    const ok = rueck.startsWith('✓'); gesamt++;
    const passt = ok === erwartet; if (!passt) falsch++;
    if (bild && S) await p.screenshot({ path: `${S}/${clip}-${vw}-${name}.png` });
    if (!passt || bild) console.log(`${passt ? 'ok  ' : 'FALSCH'} ${clip.slice(18)} ${vw}px ${name} q=${q}: ${ok ? 'Treffer' : 'kein Treffer'} · «${rueck.slice(0, 60)}» · Toleranz ${(o.tol * o.pxJeE).toFixed(1)} px · Bühne ${o.buehne.join('×')}`);
    await ctx.close(); return o.fallen;
  };
  const fallen = await tipp('ziel-mitte', 0.5, -1, true, true);
  await tipp('ziel-anfang', 0.03, -1, true, false); await tipp('ziel-ende', 0.97, -1, true, false);
  for (let f = 0; f < fallen.length; f++) {
    await tipp('falle' + f + '-mitte', 0.5, f, false, true);
    for (const q of [0, 0.03, 0.15, 0.3, 0.7, 0.85, 0.97, 1]) await tipp('falle' + f + '-' + q, q, f, false, false);
  }
  await tipp('daneben', 0, [[0.6, 9.4], [0.6, 9.4]], false, false);
}
console.log(`Klickfragen eingebettet: ${gesamt} Tipps, ${falsch} mit falscher Wertung`);
await b.close();
