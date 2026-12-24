// Schreibt die Terme des Leitprogramms als JSON auf die Standardausgabe (für pruefe_terme.py):
// alle Umformer-Knoten und je Übungstyp N Zufallsaufgaben mit Soll und Fehlerkandidaten.
//   node scripts/lp/algebraische-terme/dump.mjs [N=300]
import { chromium } from 'playwright';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 300);
const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('file://' + W + '/leitprogramme/algebraische-terme.html');
await p.waitForTimeout(800);
const daten = await p.evaluate((N) => {
  const umformer = [];
  document.querySelectorAll('figure.umformer').forEach(fig => fig.__aufgaben.forEach((A, i) => {
    const knoten = {};
    for (const id in A.k) knoten[id] = { t: A.k[id].t || null, beispiel: A.k[id].feld ? A.k[id].feld.beispiel : null, ende: A.k[id].L != null };
    umformer.push({ sim: fig.id, nr: i + 1, text: A.text, D: A.D || null, knoten });
  }));
  const uebungen = {};
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const liste = uebungen[box.dataset.typ] = [];
    for (let k = 0; k < N; k++){
      box.querySelector('.ue-neu').click();
      const A = box.__aufgabe, T = box.__typ;
      liste.push({ term: A.term, soll: T.eingabe(A), falsch: T.fehler(A).map(f => f[0]), dsoll: A.dsoll || null, weg: T.loesung(A) });
    }
  });
  return { umformer, uebungen };
}, N);
console.log(JSON.stringify(daten));
await b.close();
