// Prüft die Sperrliste der Zufallsübungen des Leitprogramms Geraden in Ebene und Raum (HOWTO-leitprogramme §15).
//
//   node scripts/lp/geraden-im-raum/pruef-sperre.mjs [http://127.0.0.1:8965] [würfe=20000]
//
// (1) Die Liste FEST der Seite (von sperre.py aus den Quellen gelesen) enthält jede Gerade und jedes Richtungspaar
//     einer zweiten, hier von Hand geschriebenen Aufstellung der festen Aufgaben (Seite, Clips, Gesamttest).
// (2) Je Typ 20 000 Würfe: roh — wie oft träfe er eine feste Aufgabe (zeigt, dass die Liste greift);
//     wie auf der Seite gewürfelt (bis 200 Neuwürfe) — kein einziger Treffer; kein NaN/undefined in Text und Lösung;
//     die Liste fegt den Wurfraum nicht leer (Zahl der verschiedenen Aufgaben).
// (3) Der Zähler STATISTIK.widerspruch (Erzeuger und unabhängige Lagebestimmung uneins) bleibt 0.
// (4) Auswahl-Antworten sind verteilt (keine Antwort unter 15 %).
// (5) Die Sperre verdrängt die ebenen Aufgaben nicht: Anteil ebener Würfe roh und nach der Sperre; bei Typen, die
//     beides würfeln, bleibt mindestens die Hälfte des rohen Anteils und mindestens ein Viertel aller Würfe (Durchsicht 27.12.2026, Seite M8).
// Braucht einen laufenden Server. Aufbau wie scripts/lp/raumgeometrie-grundlagen/pruef-sperre.mjs.
import { chromium } from 'playwright';
import fs from 'fs';

const BASIS = process.argv[2] || 'http://127.0.0.1:8965';
const N = +(process.argv[3] || 20000);
const html = fs.readFileSync(new URL('../../../leitprogramme/geraden-im-raum.html', import.meta.url), 'utf8');
const FEST = JSON.parse('[' + html.match(/var FEST = \[(.*?)\];/s)[1].replace(/'/g, '"') + ']');

// Von Hand: [Stützpunkt, Richtung] bzw. zwei Punkte ('P') bzw. Richtungspaar ('W')
const HAND = [
  // Seite
  ['P', [2, 5], [6, 3]], ['G', [0, 3, 1], [1, -1, 2]], ['G', [5, 2, 4], [3, 1, -1]], ['G', [1, 0, 2], [2, 1, -2]],
  ['G', [3, -2, 1], [-1, 2, 4]], ['G', [0, 1, -1], [1, -2, 2]], ['W', [1, 2, 2], [-2, 1, -2]],
  ['G', [1, 2, -1], [1, -2, 2]], ['G', [3, -1, 4], [-3, 6, -6]],                                   // Aufgabe 3b
  // Simulationen
  ['G', [-2, 1], [2, 1]], ['G', [-2, 1], [-4, 3]], ['G', [-1, 4], [2, -1]], ['G', [1, 2, 0], [1, 1, 1]], ['G', [6, 1, 3], [1, 0, 1]],
  ['G', [3, 4, 2], [2, -4, 1]], ['G', [4, 4], [4, 3]], ['G', [-5, -2], [2, 1]], ['G', [-4, 3], [4, -2]], ['W', [1, 3], [1, -2]],
  // Gesamttest
  ['P', [2, 1, 0], [8, 4, 2]], ['G', [2, -1, 3], [1, 3, -2]], ['G', [1, 1, 2], [2, 1, -1]], ['G', [2, 9, -3], [1, -2, 1]],
  ['G', [4, -2], [-6, 9]], ['G', [-2, 7], [4, -6]], ['G', [1, -2, 3], [2, 2, -1]], ['W', [4, -4, 7], [1, 2, -2]],
  // Clips
  ['G', [-3, -1], [2, 1]], ['P', [1, 4], [4, 2]], ['G', [1, 0, 2], [1, 2, 1]], ['G', [2, -1], [-1, 3]], ['P', [-1, 2], [3, 5]],
  ['G', [4, 1], [2, -3]], ['G', [0, 0], [12, 5]], ['G', [-2, -1], [3, 2]], ['G', [2, 0, 1], [1, 2, -1]], ['G', [1, 2], [2, -1]],
  ['G', [0, 1, 4], [1, 2, -1]], ['G', [3, 0], [1, 2]], ['G', [2, 5, 1], [0, 3, 1]], ['G', [2, 1, 0], [1, 2, 1]], ['G', [1, 9, 5], [2, -1, -1]],
  ['G', [1, 9, 6], [2, -1, -1]], ['G', [1, 0, 2], [2, -1, 3]], ['G', [4, 4, 0], [-4, 2, -6]],
  ['G', [1, 1], [1, 2]], ['G', [6, 2], [1, -1]], ['G', [1, -2], [1, 2]], ['G', [0, 1], [1, 1]],
  ['W', [4, 1], [-2, 3]], ['W', [3, 2], [-2, 3]], ['W', [2, 1, -2], [1, 2, 2]],
];

const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(BASIS + '/leitprogramme/geraden-im-raum.html');
await page.waitForTimeout(800);
const aus = await page.evaluate(({ N, FEST, HAND }) => {
  const S = {}; FEST.forEach(k => { S[k] = true; });
  const K = window.__lpKeys, T = window.__lpTypen;
  const hand = HAND.map(h => {
    const k = h[0] === 'W' ? K.wkey(h[1], h[2]) : h[0] === 'P' ? K.gkey(h[1], h[2].map((x, i) => x - h[1][i])) : K.gkey(h[1], h[2]);
    return [JSON.stringify(h), k, !!S[k]];
  });
  const r = [];
  const gesperrt = A => (A.schluessel || []).some(k => S[k]);
  Object.keys(T).forEach(typ => {
    const t = T[typ], e = { typ, schl: 0, roh: 0, seite: 0, kaputt: 0, verschieden: new Set(), antw: {}, eben0: 0, eben1: 0 };
    const dim = A => A.n || (A.a ? A.a.length : A.u ? A.u.length : 0);
    for (let k = 0; k < N; k++) {
      let A = t.neu();
      if (A.schluessel && A.schluessel.length) e.schl++;
      if (gesperrt(A)) e.roh++;
      if (dim(A) === 2) e.eben0++;
      for (let v = 0; v < 200 && gesperrt(A); v++) A = t.neu();
      if (gesperrt(A)) e.seite++;
      if (dim(A) === 2) e.eben1++;
      if (/NaN|undefined|Infinity/.test(A.text + ' ' + (A.muster || '') + ' ' + t.loesung(A))) e.kaputt++;
      e.verschieden.add((A.schluessel || []).join('#') + '§' + A.text);
      const a = A.art !== undefined ? A.art : A.auf !== undefined ? A.auf : null;
      if (a !== null) e.antw[a] = (e.antw[a] || 0) + 1;
    }
    e.verschieden = e.verschieden.size;
    r.push(e);
  });
  return { hand, r, wid: window.__lpStatistik.widerspruch, fest: FEST.length };
}, { N, FEST, HAND });
await browser.close();

let fehler = 0;
console.log('Sperrliste der Seite:', aus.fest, 'Schlüssel; von Hand geschrieben:', aus.hand.length);
aus.hand.forEach(([h, k, ok]) => { if (!ok) { fehler++; console.log('  [FEHLER] nicht in FEST:', h, k); } });
aus.r.forEach(e => {
  const antw = Object.entries(e.antw).map(([a, z]) => a + ' ' + (100 * z / N).toFixed(0) + ' %').join(', ');
  const schief = Object.values(e.antw).some(z => z / N < 0.15);
  const gemischt = e.eben0 > 0 && e.eben0 < N, verdraengt = gemischt && (e.eben1 < e.eben0 / 2 || e.eben1 < N / 4);
  const ok = e.schl === N && e.seite === 0 && e.kaputt === 0 && e.verschieden > 300 && !schief && !verdraengt;
  if (!ok) fehler++;
  console.log((ok ? '  ok      ' : '  [FEHLER]'), e.typ.padEnd(22), 'roh getroffen', String(e.roh).padStart(5), '· wie auf der Seite', e.seite,
    '· kaputt', e.kaputt, '· verschieden', e.verschieden, gemischt ? '· eben ' + (100 * e.eben0 / N).toFixed(0) + ' → ' + (100 * e.eben1 / N).toFixed(0) + ' %' : '', antw ? '· ' + antw : '');
});
if (aus.wid !== 0) { fehler++; console.log('  [FEHLER] STATISTIK.widerspruch =', aus.wid); } else console.log('  ok       STATISTIK.widerspruch = 0');
console.log(fehler ? fehler + ' FEHLER' : 'SPERRLISTE BESTANDEN (' + aus.r.length + ' Typen × ' + N + ' Würfe)');
process.exit(fehler ? 1 : 0);
