// Sperrliste des Leitprogramms Gleichungen: Grundlagen prüfen (HOWTO-leitprogramme §15).
//
//   node scripts/lp/gleichungen-grundlagen/pruefe.mjs [Würfe je Typ, Standard 20000]
//
// 1. Jeder Übungstyp hat einen Schlüssel (schl).
// 2. Je Typ N Aufgaben so würfeln, wie die Seite es tut (bis 60 Neuwürfe bei einem Treffer): Keine darf in der
//    Sperrliste stehen. Dazu, wie oft der rohe Wurf getroffen hätte und wie viele verschiedene Aufgaben entstehen.
// 3. Jeder Fehlerkandidat (fehler(A)) wird von pruefen(A, e) abgelehnt, die Eingabe der Lösung (eingabe(A)) angenommen.
// Den Abgleich der Sperrliste mit den festen Aufgaben macht sperrliste.py.
import { chromium } from 'playwright';
import path from 'path';
import { fileURLToPath } from 'url';
const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const N = +process.argv[2] || 20000;
const b = await chromium.launch();
const p = await b.newPage();
const fehler = [];
p.on('pageerror', e => fehler.push(String(e)));
await p.goto('file://' + path.join(WURZEL, 'leitprogramme/gleichungen-grundlagen.html'));
const r = await p.evaluate((N) => {
  const T = window.__lpTypen, S = window.__lpSperre, aus = [];
  for (const name of Object.keys(T)) {
    const t = T[name], z = { name, schl: !!t.schl, roh: 0, treffer: 0, verschieden: 0, fehlerAngenommen: 0, loesungAbgelehnt: 0, bsp: '' };
    const gesehen = new Set();
    for (let i = 0; i < N && t.schl; i++) {
      let A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) z.roh++;
      for (let v = 0; v < 60 && S.indexOf(t.schl(A)) >= 0; v++) A = t.neu();
      if (S.indexOf(t.schl(A)) >= 0) z.treffer++;
      gesehen.add(A.text);
      // Lösung als Eingabe
      let e = {};
      if (t.eingabe) e = t.eingabe(A); else t.felder.forEach(f => { e[f] = String(A[f]); });
      const lese = o => { const q = {}; for (const k in o) q[k] = (k === 'L' || isNaN(parseFloat(o[k])) || /[{}≤≥<>+−·:]/.test(o[k]) && !/^-?[\d.]+$/.test(o[k])) ? o[k] : parseFloat(o[k]); return q; };
      if (t.pruefen(A, lese(e)) !== null) { z.loesungAbgelehnt++; if (!z.bsp) z.bsp = A.text + ' → ' + JSON.stringify(e); }
      for (const f of (t.fehler ? t.fehler(A) : [])) if (t.pruefen(A, lese(f[0])) === null) { z.fehlerAngenommen++; if (!z.bsp) z.bsp = A.text + ' ✗ ' + JSON.stringify(f[0]); }
    }
    z.verschieden = gesehen.size;
    aus.push(z);
  }
  return { aus, sperre: S.length, doppelt: S.filter((s, i) => S.indexOf(s) !== i) };
}, N);
await b.close();
let schlecht = fehler.length;
for (const z of r.aus) {
  const ok = z.schl && z.treffer === 0 && z.fehlerAngenommen === 0 && z.loesungAbgelehnt === 0;
  if (!ok) schlecht++;
  console.log((ok ? '[OK]    ' : '[FEHLER]') + ' ' + z.name.padEnd(11) + ' Schlüssel ' + (z.schl ? 'ja' : 'NEIN') + ' · ' + N + ' Würfe · roh gesperrt ' + z.roh
    + ' · nach Neuwurf gesperrt ' + z.treffer + ' · verschiedene Aufgaben ' + z.verschieden + ' · Fehlerkandidat angenommen ' + z.fehlerAngenommen
    + ' · Lösung abgelehnt ' + z.loesungAbgelehnt + (z.bsp ? '\n          ' + z.bsp : ''));
}
console.log('Sperrliste: ' + r.sperre + ' Einträge' + (r.doppelt.length ? ', doppelt: ' + r.doppelt.join(' ') : ''));
fehler.forEach(f => console.log('JS-Fehler: ' + f));
console.log(schlecht ? '\nSPERRLISTE: ' + schlecht + ' FEHLER' : '\nSPERRLISTE BESTANDEN (' + r.aus.length + ' Typen, je ' + N + ' Würfe, 0 gesperrte Aufgaben)');
process.exit(schlecht ? 1 : 0);
