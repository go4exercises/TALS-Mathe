// Fragekasten der Kontrollclips in JEDEM Zustand (Hinweis aus dem Bau SP 4.3d, 27.12.2026; Muster:
// scripts/lp/ebenen-im-raum/pruef-seite.mjs Teil 4) — pruef-clip und pruef-fragen sehen das nicht:
//
//   node scripts/lp/skalarprodukt/pruef-kasten.mjs [http://127.0.0.1:8964]      (BILDER=<ordner> legt je Zustand ein Bild ab; NUR=winkel prüft einen Clip)
//
// Je Frage: gestellt, jede Antwort (Wahlfrage) bzw. Tipp aufs Ziel, auf jede Falle und daneben (Klickfrage, echte Maus).
// Der Kasten liegt ganz in der Bühne (in Bühnenmass, die Bühne ist nicht gerollt), kein Text und kein Knopf läuft über,
// und er verdeckt keine sichtbare Formel- oder Textzeile. Exit 1 bei Befunden.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:8964';
const KONTROLL = (process.env.NUR ? [process.env.NUR] : ['komponenten', 'schatten', 'winkel', 'projektion', 'figuren']).map(n => 's4-3b-lp-kontrolle-' + n);   // NUR=winkel: ein Clip
const S = process.env.BILDER || '';
let fehler = 0, alle = 0;
const b = await chromium.launch();

for (const clip of KONTROLL) {
  const aus = []; let zustaende = 0;
  const neu = async () => {
    const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
    await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
    await p.goto(BASIS + '/clips/' + clip + '.html');
    await p.waitForFunction(() => typeof FRAGEN !== 'undefined' && document.getElementById('frage'));
    await p.evaluate(() => window.MathJax?.startup?.promise ?? null);
    return p; };
  const zeitleiste = async (p, t) => {
    const r = await p.evaluate(() => { const r = document.getElementById('bar').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2, DUR]; });
    await p.mouse.click(r[0] + t / r[3] * r[1], r[2]); };
  const offen = p => p.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 8000 }).then(() => true, () => false);
  const zu = p => p.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 6000 }).catch(() => {});
  const messen = p => p.evaluate(() => {
    const box = document.getElementById('frage'), B = document.getElementById('stage'), st = B.getBoundingClientRect(), r = box.getBoundingClientRect();
    const m = [];
    const ueber = box.offsetTop + box.offsetHeight - B.offsetHeight;
    if (ueber > 0) m.push('Kasten ragt unten ' + Math.round(ueber) + ' px aus der Bühne (Bühnenmass)');
    if (B.scrollTop > 0) m.push('Bühne um ' + Math.round(B.scrollTop) + ' px gerollt');
    if (r.left < st.left - 1 || r.right > st.right + 1 || r.top < st.top - 1) m.push('Kasten ragt seitlich oder oben aus der Bühne');
    if (box.scrollHeight > box.clientHeight + 2 || box.scrollWidth > box.clientWidth + 2) m.push('Text läuft aus dem Kasten');
    box.querySelectorAll('button, input').forEach(k => { const q = k.getBoundingClientRect(); if (!q.width) return;
      if (q.right > r.right + 1 || q.bottom > r.bottom + 1 || k.scrollWidth > k.clientWidth + 2) m.push('«' + (k.textContent || k.placeholder || 'Feld').slice(0, 20) + '» läuft über'); });
    document.querySelectorAll('.l').forEach(l => {
      if (+getComputedStyle(l).opacity < 0.5 || l.querySelector('[data-fenster]')) return;
      const k = l.querySelector('mjx-container') || l.firstElementChild || l, q = k.getBoundingClientRect();
      if (!q.width || !q.height) return;
      const ux = Math.min(q.right, r.right) - Math.max(q.left, r.left), uy = Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top);
      if (ux > 4 && uy > 4) m.push('verdeckt «' + (l.textContent || '').trim().slice(0, 24) + '» um ' + Math.round(uy) + ' px');
    });
    return { m, hoehe: Math.round(box.offsetHeight), unten: Math.round(box.offsetTop + box.offsetHeight), buehne: B.offsetHeight }; });
  // Bildschirmort eines Datenpunkts im sichtbaren Fenster
  const ort = (p, pt) => p.evaluate(pt => {
    const Lg = [...document.querySelectorAll('.l')].filter(l => +getComputedStyle(l).opacity > 0.5 && l.querySelector('[data-fenster]')).pop(); if (!Lg) return null;
    const svg = Lg.querySelector('svg'), [x0, x1, y0, y1, bb, h, rd] = Lg.querySelector('[data-fenster]').dataset.fenster.split(',').map(Number), r = svg.getBoundingClientRect();
    const sx = rd + (pt[0] - x0) / (x1 - x0) * (bb - 2 * rd), sy = h - rd - (pt[1] - y0) / (y1 - y0) * (h - 2 * rd);
    return [r.left + sx / bb * r.width, r.top + sy / h * r.height]; }, pt);
  // zur Frage i: Frage 1 steht gleich am Anfang offen und sperrt die Zeitleiste — erst beantworten
  const gehe = async (p, F, i) => {
    if (i === 0) return offen(p);
    if (F[0].t <= 2.5) { await offen(p);
      await p.evaluate(() => { const F0 = FRAGEN[0]; if (F0.typ === 'klick') { const w = document.querySelector('#frage .fr-weiter'); if (w) w.click(); } else document.querySelectorAll('#frage .fr-knoepfe button')[F0.richtig].click(); });
      if (F[0].typ === 'klick') { const o = await ort(p, F[0].ziel); await p.mouse.click(o[0], o[1]); }
      await zu(p); }
    await zeitleiste(p, F[i].t - 0.8);
    return offen(p); };
  let p = await neu();
  const F = await p.evaluate(() => FRAGEN.map(F => ({ t: F.t, typ: F.typ, n: (F.optionen || []).length, richtig: F.richtig, ziel: F.ziel, fallen: (F.fallen || []).map(f => f.bei) })));
  await p.context().close();
  let maxUnten = 0;
  for (let i = 0; i < F.length; i++) {
    const faelle = F[i].typ === 'klick'
      ? [['Ziel', F[i].ziel], ...F[i].fallen.map((f, k) => ['Falle ' + (k + 1), f]), ['daneben', [F[i].ziel[0] + 1.6, F[i].ziel[1] - 1.7]]]
      : Array.from({ length: F[i].n }, (_, j) => ['Antwort ' + (j + 1) + (j === F[i].richtig ? ' (richtig)' : ''), j]);
    for (let j = 0; j < faelle.length; j++) {
      p = await neu(); await p.waitForTimeout(250);
      if (!(await gehe(p, F, i))) { aus.push('Frage ' + (i + 1) + ': erscheint nicht'); await p.context().close(); continue; }
      await p.waitForTimeout(250);
      if (j === 0) { zustaende++; const r = await messen(p); maxUnten = Math.max(maxUnten, r.unten); r.m.forEach(m => aus.push('Frage ' + (i + 1) + ' gestellt: ' + m));
        if (S) await p.screenshot({ path: `${S}/kasten-${clip.slice(19)}-f${i + 1}-gestellt.png` }); }
      if (F[i].typ === 'klick') {
        await p.waitForFunction(() => [...document.querySelectorAll('.l')].some(l => +getComputedStyle(l).opacity > 0.5 && l.querySelector('[data-fenster]')), null, { timeout: 8000 }).catch(() => {});
        const o = await ort(p, faelle[j][1]);
        if (!o) { aus.push('Frage ' + (i + 1) + ': kein Bild zum Tippen'); await p.context().close(); continue; }
        await p.mouse.click(o[0], o[1]);
      } else await p.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[j].click(), faelle[j][1]);
      await p.waitForTimeout(400);
      const da = await p.evaluate(() => document.getElementById('frage').style.display === 'block');
      if (da) { zustaende++; const r = await messen(p); maxUnten = Math.max(maxUnten, r.unten); r.m.forEach(m => aus.push('Frage ' + (i + 1) + ' ' + faelle[j][0] + ': ' + m));
        if (S) await p.screenshot({ path: `${S}/kasten-${clip.slice(19)}-f${i + 1}-${faelle[j][0].replace(/[^\wäöü]+/g, '')}.png` }); }
      await p.context().close();
    }
  }
  alle += zustaende;
  const gut = aus.length === 0; if (!gut) fehler++;
  console.log((gut ? '[OK]     ' : '[FEHLER] ') + clip + ': Fragekasten in ' + zustaende + ' Zuständen, tiefste Unterkante ' + maxUnten + ' von 1080 px, ' + aus.length + ' Befunde'
    + (aus.length ? '\n           ' + [...new Set(aus)].slice(0, 30).join('\n           ') : ''));
}
await b.close();
console.log(fehler ? '\n' + fehler + ' Clip(s) mit Befunden.' : '\nALLE FRAGEKÄSTEN IN DER BÜHNE (' + alle + ' Zustände)');
process.exit(fehler ? 1 : 0);
