// Gibt je Übungstyp N Zufallsaufgaben als JSON aus (Schlüssel, Aufgabe, Soll-Eingabe) — Futter für pruefe_zahlen.py.
//   node scripts/lp/gleichungen-strategie/dump.mjs [N = 300]
import { chromium } from 'playwright';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 300);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + W + '/leitprogramme/gleichungen-strategie.html');
await p.waitForFunction(() => window.__lpTypen && window.__lpWurf);
const r = await p.evaluate(N => {
  const aus = {};
  for (const k of Object.keys(__lpTypen)){
    const T = __lpTypen[k]; aus[k] = [];
    for (let i = 0; i < N; i++){ const A = __lpWurf(T); aus[k].push({ schl: T.schl(A), A: A, soll: T.eingabe ? T.eingabe(A) : null }); }
  }
  return aus;
}, N);
console.log(JSON.stringify(r));
await b.close();
