// Prüft die Sperrliste der Zufallsübungen des Leitprogramms Geometrie-Grundlagen (HOWTO-leitprogramme §15).
//
//   node scripts/lp/geometrie-grundlagen/pruef-sperre.mjs [http://localhost:8948] [würfe=20000]
//
// Je Typ: (1) der Typ hat einen Schlüssel (schl); (2) roh gewürfelt — wie oft träfe er eine feste Aufgabe (zeigt, dass
// die Liste greift); (3) gewürfelt wie auf der Seite (bis zu 40 Neuwürfe) — kein einziger Treffer; (4) kein
// NaN/undefined im Aufgabentext; (5) die Liste fegt den Wurfraum nicht leer (Zahl der verschiedenen Aufgaben).
// Braucht einen laufenden Server. Aufbau wie scripts/lp/datenanalyse-grundlagen/pruef-sperre.mjs.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://localhost:8948';
const N = +(process.argv[3] || 20000);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(BASIS + '/leitprogramme/geometrie-grundlagen.html');
await page.waitForTimeout(800);
const aus = await page.evaluate((N) => {
  const r = [];
  let sperre = 0;
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const t = box.__typ, S = box.__sperre, typ = box.dataset.typ;
    sperre = S.length;
    const e = { typ, schl: !!t.schl, roh: 0, seite: 0, kaputt: 0, verschieden: new Set() };
    if (!t.schl) { r.push(e); return; }
    for (let k = 0; k < N; k++) {
      let A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) e.roh++;
      for (let v = 0; v < 40 && S.indexOf(t.schl(A)) >= 0; v++) A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) e.seite++;
      if (/NaN|undefined|Infinity/.test(A.text + ' ' + t.loesung(A))) e.kaputt++;
      e.verschieden.add(t.schl(A));
    }
    e.verschieden = e.verschieden.size;
    r.push(e);
  });
  return { r, sperre };
}, N);
await browser.close();
let fehler = 0;
for (const e of aus.r) {
  const gut = e.schl && e.seite === 0 && e.kaputt === 0 && e.verschieden >= 20;
  if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${e.typ.padEnd(15)} ${N} Würfe · roh auf der Sperrliste: ${e.roh} · nach Neuwurf: ${e.seite} · verschiedene Aufgaben: ${e.verschieden}` +
    (e.schl ? '' : ' · kein Schlüssel') + (e.kaputt ? ` · ${e.kaputt} kaputte Texte` : ''));
}
console.log(fehler ? `\n${fehler} Problem(e).` : `\nSPERRLISTE BESTANDEN (${aus.r.length} Typen × ${N} Würfe, ${aus.sperre} gesperrte Schlüssel)`);
process.exit(fehler ? 1 : 0);
