// Prüft die Sperrliste der Zufallsübungen des Leitprogramms Datenanalyse: Grundlagen (HOWTO-leitprogramme §15).
//
//   node scripts/lp/datenanalyse-grundlagen/pruef-sperre.mjs [http://localhost:8947] [würfe=20000]
//
// Je Typ: (1) der Typ hat einen Schlüssel (schl); (2) roh gewürfelt — wie oft träfe er eine feste Aufgabe (zeigt,
// dass die Liste greift); (3) gewürfelt wie auf der Seite (bis zu 40 Neuwürfe) — kein einziger Treffer;
// (4) kein NaN/undefined im Aufgabentext, die Lösung besteht die eigene Prüfung. Braucht einen laufenden Server.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://localhost:8947';
const N = +(process.argv[3] || 20000);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(BASIS + '/leitprogramme/datenanalyse-grundlagen.html');
await page.waitForTimeout(500);
const aus = await page.evaluate((N) => {
  const T = window.__lpTypen, S = window.__lpSperre, r = [];
  for (const typ of Object.keys(T)) {
    const t = T[typ], e = { typ, schl: !!t.schl, roh: 0, seite: 0, kaputt: 0, selbst: 0, verschieden: new Set() };
    if (!t.schl) { r.push(e); continue; }
    for (let k = 0; k < N; k++) {
      let A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) e.roh++;
      for (let v = 0; v < 40 && S.indexOf(t.schl(A)) >= 0; v++) A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) e.seite++;
      if (/NaN|undefined|Infinity/.test(A.text)) e.kaputt++;
      const ein = {}; t.felder.forEach(f => { ein[f] = A[f]; });
      if (t.pruefen(A, ein) !== null) e.selbst++;
      e.verschieden.add(t.schl(A));
    }
    e.verschieden = e.verschieden.size;
    r.push(e);
  }
  return { r, sperre: S.length };
}, N);
await browser.close();
let fehler = 0;
for (const e of aus.r) {
  const gut = e.schl && e.seite === 0 && e.kaputt === 0 && e.selbst === 0;
  if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${e.typ.padEnd(13)} ${N} Würfe · roh auf der Sperrliste: ${e.roh} · nach Neuwurf: ${e.seite} · verschiedene Aufgaben: ${e.verschieden}` +
    (e.schl ? '' : ' · kein Schlüssel') + (e.kaputt ? ` · ${e.kaputt} kaputte Texte` : '') + (e.selbst ? ` · ${e.selbst}-mal besteht die Lösung die eigene Prüfung nicht` : ''));
}
console.log(fehler ? `\n${fehler} Problem(e).` : `\nSPERRLISTE BESTANDEN (${aus.r.length} Typen × ${N} Würfe, ${aus.sperre} gesperrte Schlüssel)`);
process.exit(fehler ? 1 : 0);
