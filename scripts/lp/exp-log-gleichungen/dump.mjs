// Zeigt je Übungstyp einige gewürfelte Aufgaben mit Eingabe, Fehlerproben samt Rückmeldung und Lösung (Sichtprüfung der Texte).
//   node scripts/lp/exp-log-gleichungen/dump.mjs [anzahl=6] [typ]
import { chromium } from 'playwright';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 6), nur = process.argv[3];
const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('file://' + W + '/leitprogramme/exp-log-gleichungen.html');
await p.waitForTimeout(600);
const aus = await p.evaluate(({ N, nur }) => {
  const z = [];
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    if (nur && box.dataset.typ !== nur) return;
    z.push('══ ' + box.dataset.typ);
    for (let k = 0; k < N; k++){
      box.querySelector('.ue-neu').click();
      const A = box.__aufgabe, T = box.__typ;
      z.push('  ' + A.text.replace(/\\[()]/g, '') + '   → ' + JSON.stringify(T.eingabe(A)) + '   Lösung: ' + T.loesung(A));
      const felder = e => { const o = {}; for (const f in e) o[f] = f === 'L' || f === 'w' ? e[f] : +e[f]; return o; };
      for (const [w] of T.fehler(A)) z.push('      ✗ ' + JSON.stringify(w) + ' → ' + T.pruefen(A, felder(w)));
    }
  });
  return z;
}, { N, nur });
console.log(aus.join('\n'));
await b.close();
