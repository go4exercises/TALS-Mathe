// Fragekasten der Kontrollclips (Muster: scripts/lp/ebenen-im-raum/pruef-seite.mjs, Teil 4):
//
//   node scripts/lp/vektoren-komponenten/pruef-kasten.mjs [http://127.0.0.1:8963]      (NUR=betrag: ein Clip; PORT=…: anderer Port)
//
// In JEDEM Zustand jeder Frage — gestellt, jede Antwort, bei Klickfragen jede Falle, daneben und Treffer (über die
// Zahlfelder «oder eingeben») — liegt der Kasten ganz in der Bühne (in Bühnenmass gerechnet: ein überstehender Kasten
// lässt die Bühne rollen und sieht am Bildschirm dann passend aus), kein Text läuft aus dem Kasten, und er verdeckt
// keine sichtbare Formel- oder Textzeile. pruef-clip und pruef-fragen sehen das nicht.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:' + (process.env.PORT || 8963);
const KONTROLL = (process.env.NUR ? [process.env.NUR] : ['pfeil-vektor', 'addieren', 'betrag', 'polarform', 'zerlegen']).map(n => 's4-3a-lp-kontrolle-' + n);
let fehler = 0;
const melde = (gut, text) => { console.log((gut ? '[OK]     ' : '[FEHLER] ') + text); if (!gut) fehler++; };
const b = await chromium.launch();
const NUR = '4';

for (const clip of NUR.includes('4') ? KONTROLL : []) {
  const URL = BASIS + '/clips/' + clip + '.html';
  const aus = []; let zustaende = 0;
  const neu = async () => {
    const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
    await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
    await p.goto(URL); return p; };
  const zeitleiste = async (p, t) => {
    const r = await p.evaluate(() => { const r = document.getElementById('bar').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2, DUR]; });
    await p.mouse.click(r[0] + t / r[3] * r[1], r[2]); };
  const offen = p => p.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 6000 }).then(() => true, () => false);
  const messen = p => p.evaluate(() => {
    const box = document.getElementById('frage'), st = document.getElementById('stage').getBoundingClientRect(), r = box.getBoundingClientRect();
    const m = [];
    // In Bühnenmass rechnen: Ein Kasten, der unten übersteht, lässt die Bühne beim Fokus auf «Weiter» rollen — am Bildschirm
    // sieht er dann passend aus, aber das ganze Bild ist verschoben.
    const B = document.getElementById('stage'), ueber = box.offsetTop + box.offsetHeight - B.offsetHeight;
    if (ueber > 0) m.push('Kasten ragt unten ' + Math.round(ueber) + ' px aus der Bühne (Bühnenmass)');
    if (B.scrollTop > 0) m.push('Bühne um ' + Math.round(B.scrollTop) + ' px gerollt');
    if (r.left < st.left - 1 || r.right > st.right + 1) m.push('Kasten ragt seitlich aus der Bühne');
    if (box.scrollHeight > box.clientHeight + 2 || box.scrollWidth > box.clientWidth + 2) m.push('Text läuft aus dem Kasten');
    box.querySelectorAll('button').forEach(k => { const q = k.getBoundingClientRect(); if (q.right > r.right + 1 || q.bottom > r.bottom + 1 || k.scrollWidth > k.clientWidth + 2) m.push('Knopf «' + k.textContent.slice(0, 20) + '» läuft über'); });
    // verdeckte Formel- und Textzeilen (Grafiken zählen nicht)
    document.querySelectorAll('.l').forEach(l => {
      if (+l.style.opacity < 0.5 || l.querySelector('svg[data-fenster], [data-fenster]')) return;
      const k = l.querySelector('mjx-container') || l.firstElementChild || l, q = k.getBoundingClientRect();
      if (!q.width || !q.height) return;
      const ux = Math.min(q.right, r.right) - Math.max(q.left, r.left), uy = Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top);
      if (ux > 4 && uy > 4) m.push('verdeckt «' + (l.textContent || '').trim().slice(0, 24) + '» um ' + Math.round(uy) + ' px');
    });
    return m; });
  let p = await neu();
  // Klickfrage: Zustände sind jede Falle, ein Punkt daneben und das Ziel — eingegeben über die Zahlfelder
  const F = await p.evaluate(() => FRAGEN.map(F => F.typ === 'klick'
    ? { t: F.t, klick: [...(F.fallen || []).map(f => f.bei), [F.ziel[0] > 0 ? F.ziel[0] - 3 : F.ziel[0] + 3, F.ziel[1]], F.ziel], n: (F.fallen || []).length + 2, richtig: (F.fallen || []).length + 1 }
    : { t: F.t, n: F.optionen.length, richtig: F.richtig }));
  await p.context().close();
  for (let i = 0; i < F.length; i++) {
    for (let j = 0; j < F[i].n; j++) {
      p = await neu();
      await p.waitForTimeout(250);
      if (i > 0 || F[0].t > 2.5) {
        if (F[0].t <= 2.5) { await offen(p); await p.evaluate(() => { const F0 = FRAGEN[0];
          if (F0.typ === 'klick') { const f = document.querySelector('#frage .fr-eingabe'), e = f.querySelectorAll('input'); e[0].value = F0.ziel[0]; e[1].value = F0.ziel[1]; f.requestSubmit(); }
          else document.querySelectorAll('#frage .fr-knoepfe button')[F0.richtig].click(); });
          await p.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 5000 }).catch(() => {}); }
        await zeitleiste(p, F[i].t - 0.8);
      }
      if (!(await offen(p))) { aus.push('Frage ' + (i + 1) + ': erscheint nicht'); await p.context().close(); continue; }
      await p.waitForTimeout(150);
      if (j === 0) { zustaende++; (await messen(p)).forEach(m => aus.push('Frage ' + (i + 1) + ' gestellt: ' + m)); }
      if (F[i].klick) await p.evaluate(z => { const f = document.querySelector('#frage .fr-eingabe'), e = f.querySelectorAll('input'); e[0].value = z[0]; e[1].value = z[1]; f.requestSubmit(); }, F[i].klick[j]);
      else await p.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[j].click(), j);
      await p.waitForTimeout(350);
      zustaende++; (await messen(p)).forEach(m => aus.push('Frage ' + (i + 1) + ' Antwort ' + (j + 1) + (j === F[i].richtig ? ' (richtig)' : '') + ': ' + m));
      await p.context().close();
    }
  }
  melde(aus.length === 0, clip + ': Fragekasten in ' + zustaende + ' Zuständen, ' + aus.length + ' Befunde' + (aus.length ? '\n           ' + [...new Set(aus)].slice(0, 30).join('\n           ') : ''));
}
await b.close();
console.log(fehler ? '\n' + fehler + ' Clip(s) mit Befund.' : '\nALLE FRAGEKÄSTEN IN DER BÜHNE');
process.exit(fehler ? 1 : 0);
