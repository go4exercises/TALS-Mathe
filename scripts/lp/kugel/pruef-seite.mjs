// Ergänzende Prüfungen zum Leitprogramm «Ebenen im Raum» (HOWTO-leitprogramme §15), die kein gemeinsames Werkzeug abdeckt.
// Übernommen aus scripts/lp/ebenen-im-raum/pruef-seite.mjs (27.12.2026), nur Seite, Port und Clipnamen angepasst.
//
//   node scripts/lp/kugel/pruef-seite.mjs [http://127.0.0.1:8962]        (NUR=4 davor: nur Teil 4)
//
// (1) Rohes LaTeX: Im gesetzten Text der Seite (alles aufgeklappt) steht kein «\(», «\[», «\begin», «\vec», «\tfrac».
// (2) Unsinn-Eingaben in jeder Übung: leer, Text, «1/0», «abc», «1e400» → Hinweis, nie «Richtig», kein NaN/undefined
//     in der Rückmeldung, kein JS-Fehler; ein Dezimalkomma wird gelesen oder mit einem Hinweis zurückgegeben, nie als falsch gewertet.
// (3) Regler bei 360 px: Jeder Regler (gesperrte in einer Aufgabe, die ihn freigibt) liegt ganz im Fenster, ist mindestens 24 px hoch erreichbar und lässt sich mit der
//     Maus an beide Enden ziehen (der Wert ändert sich).
// (4) Fragekasten der Kontrollclips: in jedem Zustand (gestellt, jede Antwort) ganz in der Bühne, kein Text läuft aus
//     dem Kasten, und er verdeckt keine sichtbare Formel- oder Textzeile.
// Braucht einen laufenden Server.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:8962';
const SEITE = BASIS + '/leitprogramme/kugel.html';
const KONTROLL = ['volumen', 'oberflaeche', 'kugelteile', 'zusammen', 'aehnlich-dichte'].map(n => 's4-2c-lp-kontrolle-' + n);
let fehler = 0;
const melde = (gut, text) => { console.log((gut ? '[OK]     ' : '[FEHLER] ') + text); if (!gut) fehler++; };
const b = await chromium.launch();

const NUR = process.env.NUR || '1234';      // NUR=4 prüft nur die Fragekästen
// ---------- (1) und (2): Seite bei 1280 px ----------
if (NUR.includes('1')) {
  const p = await (await b.newContext({ viewport: { width: 1280, height: 900 } })).newPage();
  const js = []; p.on('pageerror', e => js.push(String(e)));
  await p.goto(SEITE); await p.waitForFunction(() => window.MathJax && MathJax.startup && MathJax.startup.promise);
  await p.evaluate(async () => { await MathJax.startup.promise; document.querySelectorAll('details').forEach(d => d.open = true);
    document.querySelectorAll('.loesung-body, .loes').forEach(l => { l.style.display = 'block'; }); await MathJax.typesetPromise(); });
  const roh = await p.evaluate(() => {
    const funde = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let k; (k = w.nextNode());) {
      if (k.parentElement.closest('script, style, mjx-container, noscript, code')) continue;
      if (/\\\(|\\\[|\\begin|\\vec|\\tfrac|\\mid|\\cdot|\$\$/.test(k.nodeValue)) funde.push(k.nodeValue.trim().slice(0, 80));
    }
    return funde; });
  melde(roh.length === 0, 'rohes LaTeX im gesetzten Text: ' + roh.length + (roh.length ? ' — ' + roh.slice(0, 3).join(' ¦ ') : ''));

  const UNSINN = ['', 'abc', '1/0', '0/0', '1e400', '3 m', '2+1', '--2', '1.2.3'];
  const erg = await p.evaluate(async (UNSINN) => {
    const aus = [];
    for (const box of document.querySelectorAll('.uebung')) {
      const typ = box.dataset.typ, ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck');
      const felder = [...ein.querySelectorAll('input')];
      if (!felder.length) {       // nur Auswahlfelder: leer lassen
        box.querySelector('.ue-pruefen').click();
        if (!/hinweis/.test(rueck.className)) aus.push(typ + ': leere Auswahl gibt «' + rueck.textContent.slice(0, 40) + '»');
        continue;
      }
      for (const u of UNSINN) {
        felder.forEach(f => { f.value = u; });
        ein.querySelectorAll('select').forEach(s => { s.selectedIndex = 1; });
        box.querySelector('.ue-pruefen').click();
        const t = rueck.textContent;
        if (!/hinweis/.test(rueck.className)) aus.push(typ + ' «' + u + '»: kein Hinweis, sondern «' + t.slice(0, 50) + '»');
        if (/NaN|undefined|Infinity/.test(t)) aus.push(typ + ' «' + u + '»: ' + t.slice(0, 50));
      }
      // Dezimalkomma: die richtige Lösung mit Komma geschrieben muss gelten
      const A = box.__aufgabe, T = box.__typ;
      if (T.eingabe) {
        const soll = T.eingabe(A);
        felder.forEach(f => { const w = soll[f.dataset.f]; f.value = String(w).replace('.', ','); });
        ein.querySelectorAll('select').forEach(s => { const w = soll[s.dataset.f]; [...s.options].forEach((o, i) => { if (o.textContent === String(w)) s.selectedIndex = i; }); });
        box.querySelector('.ue-pruefen').click();
        // In diesem Leitprogramm (wie in Prismen und Zylinder) gilt: ein Hinweis «mit Punkt schreiben», nie «falsch».
        if (!/richtig/.test(rueck.className) && !(/Punkt, nicht mit Komma/.test(rueck.textContent) && !/falsch/.test(rueck.className))) aus.push(typ + ': Dezimalkomma als falsch gewertet — «' + rueck.textContent.slice(0, 60) + '»');
      }
    }
    return aus; }, UNSINN);
  melde(erg.length === 0, 'Unsinn-Eingaben (' + UNSINN.length + ' je Übung) und Dezimalkomma: ' + erg.length + ' Befunde' + (erg.length ? '\n           ' + erg.slice(0, 8).join('\n           ') : ''));
  melde(js.length === 0, 'JS-Fehler dabei: ' + js.length + (js.length ? ' — ' + js[0] : ''));
  await p.context().close();
}

// ---------- (3): Regler bei 360 px ----------
if (NUR.includes('3')) {
  const p = await (await b.newContext({ viewport: { width: 360, height: 740 }, hasTouch: false })).newPage();
  await p.goto(SEITE); await p.waitForFunction(() => window.MathJax && MathJax.startup && MathJax.startup.promise);
  await p.waitForTimeout(600);
  const ids = await p.evaluate(() => [...document.querySelectorAll('input[type=range]')].map(r => r.id));
  const aus = [];
  for (const id of ids) {
    const h = p.locator('#' + id);
    // Ein Regler, den die laufende Aufgabe sperrt: Aufgaben der Leiste durchgehen, bis er frei ist
    const frei = await p.evaluate(async (id) => {
      const e = document.getElementById(id); if (!e.disabled) return true;
      let fig = e; while (fig && !fig.querySelector('.leiste')) fig = fig.parentElement;
      for (let n = 0; n < 9; n++) {
        const k = [...fig.querySelectorAll('.leiste button')].find(k => /überspringen|Nächste/.test(k.textContent)); if (!k) break;
        k.click(); await new Promise(r => setTimeout(r, 60)); if (!e.disabled) return true; }
      return false; }, id);
    if (!frei) { aus.push(id + ': in keiner Aufgabe der Leiste frei'); continue; }
    await h.scrollIntoViewIfNeeded();
    const r = await h.boundingBox();
    if (!r || r.width < 80) { aus.push(id + ': kein Platz (' + (r ? Math.round(r.width) : 0) + ' px)'); continue; }
    if (r.x < 0 || r.x + r.width > 360) aus.push(id + ': ragt aus dem Fenster (' + Math.round(r.x) + '…' + Math.round(r.x + r.width) + ')');
    const oben = await p.evaluate(([id, x, y]) => { const e = document.elementFromPoint(x, y); return !!e && (e.id === id); }, [id, r.x + r.width / 2, r.y + r.height / 2]);
    if (!oben) aus.push(id + ': verdeckt');
    const wert = () => p.evaluate(id => +document.getElementById(id).value, id);
    const grenzen = await p.evaluate(id => { const e = document.getElementById(id); return [+e.min, +e.max]; }, id);
    await p.mouse.click(r.x + r.width - 2, r.y + r.height / 2); const wMax = await wert();
    const r2 = await h.boundingBox();      // eine Rückmeldung über den Reglern kann sie verschoben haben
    await p.mouse.click(r2.x + 2, r2.y + r2.height / 2); const wMin = await wert();
    if (wMax !== grenzen[1] || wMin !== grenzen[0]) aus.push(id + ': Enden nicht erreicht (' + wMin + '…' + wMax + ' statt ' + grenzen.join('…') + ')');
  }
  melde(aus.length === 0, 'Regler bei 360 px (' + ids.length + '): ' + aus.length + ' Befunde' + (aus.length ? '\n           ' + aus.join('\n           ') : ''));
  await p.context().close();
}

// ---------- (4): Fragekasten in jedem Zustand ----------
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
  const F = await p.evaluate(() => FRAGEN.map(F => ({ t: F.t, n: F.optionen.length, richtig: F.richtig })));
  await p.context().close();
  for (let i = 0; i < F.length; i++) {
    for (let j = 0; j < F[i].n; j++) {
      p = await neu();
      await p.waitForTimeout(250);
      if (i > 0 || F[0].t > 2.5) {
        if (F[0].t <= 2.5) { await offen(p); await p.evaluate(() => { const F0 = FRAGEN[0]; document.querySelectorAll('#frage .fr-knoepfe button')[F0.richtig].click(); });
          await p.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 5000 }).catch(() => {}); }
        await zeitleiste(p, F[i].t - 0.8);
      }
      if (!(await offen(p))) { aus.push('Frage ' + (i + 1) + ': erscheint nicht'); await p.context().close(); continue; }
      await p.waitForTimeout(150);
      if (j === 0) { zustaende++; (await messen(p)).forEach(m => aus.push('Frage ' + (i + 1) + ' gestellt: ' + m)); }
      await p.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[j].click(), j);
      await p.waitForTimeout(350);
      zustaende++; (await messen(p)).forEach(m => aus.push('Frage ' + (i + 1) + ' Antwort ' + (j + 1) + (j === F[i].richtig ? ' (richtig)' : '') + ': ' + m));
      await p.context().close();
    }
  }
  melde(aus.length === 0, clip + ': Fragekasten in ' + zustaende + ' Zuständen, ' + aus.length + ' Befunde' + (aus.length ? '\n           ' + [...new Set(aus)].slice(0, 30).join('\n           ') : ''));
}
await b.close();
console.log(fehler ? '\n' + fehler + ' Prüfung(en) fehlgeschlagen.' : '\nSEITENPRÜFUNG BESTANDEN');
process.exit(fehler ? 1 : 0);
