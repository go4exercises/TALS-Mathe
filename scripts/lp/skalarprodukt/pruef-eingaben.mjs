// Zwei Prüfungen, die pruef-uebungen und pruef-formelsatz nicht leisten (Auftrag §6, Nachtrag):
//
//   node scripts/lp/skalarprodukt/pruef-eingaben.mjs [http://localhost:8964]
//
// 1. Unsinnige Eingaben: Je Übungstyp 40 Würfe; in jedes Feld der Reihe nach leer, Text, «1/0», «0/0», «--3», «3 4»,
//    die anderen Felder richtig. Nichts davon darf als richtig gelten, und jede Rückmeldung muss ein Satz sein.
//    Dazu Schreibweisen, die gelten MÜSSEN: Dezimalkomma statt Dezimalpunkt, Leerzeichen am Rand.
// 2. Rohes LaTeX: MathJax läuft hier wirklich. Der sichtbare Text jeder Leistenaufgabe (alle Aufgaben jeder
//    Simulation durchgeklickt) und jeder Übung (60 Würfe: Aufgabe, Rückmeldung nach falscher Eingabe, Lösung)
//    darf ausserhalb der gesetzten Formeln keinen Rückstrich, kein «\(», kein «undefined» und kein «NaN» enthalten,
//    und keine Formel darf einen MathJax-Fehler tragen.
// Braucht einen laufenden Server im Repo-Root (python3 -m http.server 8964). Exit 1 bei Fehlern.
import { chromium } from 'playwright';

const basis = process.argv[2] || 'http://localhost:8964';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const jsFehler = [];
page.on('pageerror', e => jsFehler.push(e.message));
await page.goto(basis + '/leitprogramme/skalarprodukt.html');
await page.evaluate(() => window.MathJax?.startup?.promise ?? null);
await page.waitForTimeout(500);
let fehler = 0;

/* ---------- 1. Unsinnige Eingaben ---------- */
const unsinn = await page.evaluate(() => {
  const UNSINN = ['', 'abc', '1/0', '0/0', '--3', '3 4', '∞'];
  const aus = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')) {
    const typ = box.dataset.typ, neu = box.querySelector('.ue-neu'), pruef = box.querySelector('.ue-pruefen'), rueck = box.querySelector('.ue-rueck');
    const r = { typ, proben: 0, alsRichtig: 0, stumm: 0, schreibweise: 0, schreibweiseOk: 0, meldungen: [] };
    const melde = m => { if (r.meldungen.length < 4) r.meldungen.push(m); };
    const setze = w => { for (const k in w) { const e = box.querySelector('[data-f="' + k + '"]'); if (!e) continue; e.value = w[k];
      e.dispatchEvent(new Event(e.tagName === 'SELECT' ? 'change' : 'input', { bubbles: true })); } };
    for (let i = 0; i < 40; i++) {
      neu.click();
      let A = box.__aufgabe; const T = box.__typ;
      const felder = [...box.querySelectorAll('[data-f]')].filter(e => e.offsetParent !== null);
      const soll = T.eingabe ? T.eingabe(A) : Object.fromEntries(felder.filter(e => A[e.dataset.f] !== undefined).map(e => [e.dataset.f, String(A[e.dataset.f])]));
      for (const e of felder) {
        if (e.tagName === 'SELECT') continue;
        for (const u of UNSINN) {
          neu.click(); setze(T.eingabe ? T.eingabe(box.__aufgabe) : Object.fromEntries(felder.filter(q => box.__aufgabe[q.dataset.f] !== undefined).map(q => [q.dataset.f, String(box.__aufgabe[q.dataset.f])])));
          { const jetzt = box.querySelector('[data-f="' + e.dataset.f + '"]'); if (!jetzt || jetzt.offsetParent === null || jetzt.tagName === 'SELECT') continue; }   // die neue Aufgabe hat dieses Feld nicht
          setze({ [e.dataset.f]: u }); pruef.disabled = false; pruef.click(); r.proben++;   // je Probe eine frische Aufgabe: Nach einem ✓ bliebe die Wertung stehen
          if (rueck.className.includes('richtig')) { r.alsRichtig++; melde(`«${u}» im Feld ${e.dataset.f} gilt als richtig (Soll ${JSON.stringify(soll)})`); }
          else if (rueck.textContent.trim().length < 8) { r.stumm++; melde(`«${u}» im Feld ${e.dataset.f}: keine Rückmeldung`); }
        }
      }
      // Schreibweisen, die gelten müssen: Dezimalkomma, Leerzeichen am Rand
      neu.click(); A = box.__aufgabe;
      const soll2 = T.eingabe ? T.eingabe(A) : Object.fromEntries(felder.filter(e => A[e.dataset.f] !== undefined).map(e => [e.dataset.f, String(A[e.dataset.f])]));
      const anders = Object.fromEntries(Object.entries(soll2).map(([k, v]) => [k, box.querySelector('[data-f="' + k + '"]')?.tagName === 'SELECT' ? v : /^-?\d+\.\d+$/.test(v) ? ' ' + v.replace('.', ',') + ' ' : ' ' + v + ' ']));
      if (felder.some(e => e.tagName !== 'SELECT')) {
        setze(anders); pruef.disabled = false; pruef.click(); r.schreibweise++;
        if (rueck.className.includes('richtig')) r.schreibweiseOk++; else melde(`Dezimalkomma/Leerzeichen abgelehnt: ${JSON.stringify(anders)} → ${rueck.textContent.slice(0, 90)}`);
      }
    }
    aus.push(r);
  }
  return aus;
});
console.log('1. Unsinnige Eingaben (leer, Text, 1/0, 0/0, --3, «3 4», ∞) und gleichwertige Schreibweisen');
for (const r of unsinn) {
  const schlecht = r.alsRichtig > 0 || r.stumm > 0 || r.schreibweiseOk < r.schreibweise;
  console.log((schlecht ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(14) + ` ${r.proben} Proben · als richtig gewertet ${r.alsRichtig} · ohne Rückmeldung ${r.stumm} · Dezimalkomma angenommen ${r.schreibweiseOk}/${r.schreibweise}`);
  r.meldungen.forEach(m => console.log('           ' + m));
  if (schlecht) fehler++;
}

/* ---------- 2. Rohes LaTeX ---------- */
const satz = () => page.evaluate(() => window.MathJax.typesetPromise ? window.MathJax.typesetPromise() : null).then(() => page.waitForTimeout(30));
// sichtbarer Text ohne die gesetzten Formeln
const lies = sel => page.evaluate(sel => [...document.querySelectorAll(sel)].map(e => {
  const k = e.cloneNode(true); k.querySelectorAll('mjx-container, script, style').forEach(m => m.remove());
  const roh = k.textContent.replace(/\s+/g, ' ');
  const fehl = e.querySelectorAll('mjx-merror, [data-mjx-error]').length;
  return { roh, fehl };
}), sel);
const KAPUTT = /\\|\$|undefined|NaN|\bnull\b(?! ergeben)|Infinity/;
const befunde = [];
const pruefe = (wo, liste) => { for (const { roh, fehl } of liste) {
  const m = roh.match(KAPUTT);
  if (m && !/\bnull\b/.test(m[0])) befunde.push(`${wo}: «${roh.slice(Math.max(0, m.index - 40), m.index + 40)}»`);
  if (fehl) befunde.push(`${wo}: ${fehl} Formel(n) mit MathJax-Fehler`);
} };
let gelesen = 0;
// Leisten: jede Aufgabe über «Weiter» (die Aufgabe muss dafür nicht gelöst sein — der Knopf wird freigeschaltet)
const sims = await page.evaluate(() => [...document.querySelectorAll('.leiste')].map(l => l.closest('figure, .sim, [id^="sim"]')?.id || ''));
for (const id of sims) {
  if (!id) continue;
  for (let i = 0; i < 12; i++) {
    await satz();
    pruefe(`Leiste ${id}, Aufgabe ${i + 1}`, await lies(`#${id} .leiste, #${id} .sim-formel, #${id} .sim-text`)); gelesen++;
    const weiter = await page.evaluate(id => { const k = document.querySelector('#' + id + ' .leiste .ls-weiter'); if (!k) return false; k.disabled = false; k.hidden = false; k.click(); return true; }, id);
    if (!weiter) break;
  }
}
// Übungen: Aufgabe, Rückmeldung nach falscher Eingabe, Lösung
const typen = await page.evaluate(() => [...document.querySelectorAll('.uebung[data-typ]')].map(b => b.dataset.typ));
for (const typ of typen) {
  for (let i = 0; i < 60; i++) {
    await page.evaluate(typ => {
      const box = document.querySelector('.uebung[data-typ="' + typ + '"]'); box.querySelector('.ue-neu').click();
      const A = box.__aufgabe, T = box.__typ, pruef = box.querySelector('.ue-pruefen');
      const proben = T.fehler ? T.fehler(A) : [];
      const w = proben.length ? proben[Math.floor(Math.random() * proben.length)][0] : null;
      box.querySelectorAll('[data-f]').forEach(e => { if (e.tagName === 'INPUT') e.value = '7'; });
      if (w) for (const k in w) { const e = box.querySelector('[data-f="' + k + '"]'); if (e) { e.value = w[k]; e.dispatchEvent(new Event(e.tagName === 'SELECT' ? 'change' : 'input', { bubbles: true })); } }
      pruef.disabled = false; pruef.click(); pruef.disabled = false; pruef.click(); pruef.disabled = false; pruef.click();   // dritter Versuch: Lösung
      const l = box.querySelector('.ue-loesung, .ue-zeigen'); if (l && l.tagName === 'BUTTON') l.click();
    }, typ);
    await satz();
    pruefe(`Übung ${typ}`, await lies(`.uebung[data-typ="${typ}"]`)); gelesen++;
  }
}
console.log(`\n2. Rohes LaTeX: ${gelesen} Zustände gelesen (Leisten von ${sims.filter(Boolean).length} Simulationen, ${typen.length} Übungstypen × 60 Würfe), ${befunde.length} Befunde`);
[...new Set(befunde)].slice(0, 12).forEach(b => console.log('[FEHLER] ' + b));
if (befunde.length) fehler++;
if (jsFehler.length) { console.log('[FEHLER] JS: ' + [...new Set(jsFehler)].join(' | ')); fehler++; }
await browser.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nEINGABEN UND FORMELSATZ BESTANDEN.');
process.exit(fehler ? 1 : 0);
