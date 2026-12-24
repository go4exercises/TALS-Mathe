// Zeigt je Übungstyp einige Zufallsaufgaben samt Lösung, Fehlerkandidaten und Rückmeldung (zum Gegenlesen und für
// die Gegenrechnung in pruefe_terme.py):  node scripts/lp/terme-strukturen/dump.mjs [Anzahl = 4] [--json]
import { chromium } from 'playwright';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 4), JSON_ = process.argv.includes('--json');
const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('file://' + W + '/leitprogramme/terme-strukturen.html');
await p.waitForTimeout(400);
const aus = await p.evaluate((N) => {
  const r = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')){
    for (let i = 0; i < N; i++){
      box.querySelector('.ue-neu').click();
      const A = box.__aufgabe, T = box.__typ;
      r.push({ typ: box.dataset.typ, term: A.term, text: A.text, soll: T.eingabe(A), weg: T.loesung(A), tipp: A.tipp,
        fehler: T.fehler(A).map(f => { const m = T.pruefen(A, f[0]); return [f[0], m]; }) });
    }
  }
  return r;
}, N);
await b.close();
if (JSON_) console.log(JSON.stringify(aus));
else for (const a of aus){ console.log('\n[' + a.typ + '] ' + a.term + '\n  ' + a.text + '\n  soll ' + JSON.stringify(a.soll) + '\n  weg  ' + a.weg + '\n  tipp ' + a.tipp); for (const f of a.fehler) console.log('  falsch ' + JSON.stringify(f[0]) + ' → ' + f[1]); }
