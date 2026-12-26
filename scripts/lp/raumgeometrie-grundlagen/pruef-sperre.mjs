// Prüft die Sperrliste der Zufallsübungen des Leitprogramms Raumgeometrie-Grundlagen (HOWTO-leitprogramme §15).
//
//   node scripts/lp/raumgeometrie-grundlagen/pruef-sperre.mjs [http://127.0.0.1:8959] [würfe=20000]
//
// Je Typ: (1) der Typ hat einen Schlüssel (schl); (2) roh gewürfelt — wie oft träfe er eine feste Aufgabe (zeigt, dass
// die Liste greift); (3) gewürfelt wie auf der Seite (bis zu 40 Neuwürfe) — kein einziger Treffer; (4) kein
// NaN/undefined im Aufgabentext; (5) die Liste fegt den Wurfraum nicht leer (Zahl der verschiedenen Aufgaben).
// Braucht einen laufenden Server. Aufbau wie scripts/lp/datenanalyse-grundlagen/pruef-sperre.mjs.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:8959';
const N = +(process.argv[3] || 20000);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(BASIS + '/leitprogramme/raumgeometrie-grundlagen.html');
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
// ---- Gegenproben (Prüfung vom 26.12.2026), unabhängig vom Seitencode gerechnet
const gegen = await page.evaluate((N) => {
  const typ = n => { const b = document.querySelector('.uebung[data-typ="' + n + '"]'); return b && b.__typ; };
  const aus = {};
  // (1) «wahre Länge»: genau eine Strecke hat im Bild ihre wahre Länge — in jeder der drei Ansichten (30°, 45°, 60°; q = 0.5)
  const ecke = (d, c) => { const i = 'ABCDEFGH'.indexOf(c), u = i % 4; return [(u === 1 || u === 2) ? d[0] : 0, (u >= 2) ? d[1] : 0, i >= 4 ? d[2] : 0]; };
  const wl = typ('wahre-laenge'); let mehr = 0, keine = 0, knapp = 1;
  for (let k = 0; k < N; k++) {
    const A = wl.neu(); let zuviel = false, richtigOk = true;
    for (const al of [30, 45, 60]) {
      const w = al * Math.PI / 180;
      A.kand.forEach((id, i) => {
        const p = ecke(A.dims, id[0]), q = ecke(A.dims, id[1]), v = [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
        const wahr = Math.hypot(v[0], v[1], v[2]), bild = Math.hypot(v[0] + 0.5 * v[1] * Math.cos(w), v[2] + 0.5 * v[1] * Math.sin(w)), ab = Math.abs(bild - wahr) / wahr;
        if (i + 1 === A.richtig) { if (ab > 1e-9) richtigOk = false; } else { knapp = Math.min(knapp, ab); if (ab < 0.01) zuviel = true; }
      });
    }
    if (zuviel) mehr++; if (!richtigOk) keine++;
  }
  aus.wl = { mehr, keine, knapp };
  // (2) Rechenübungen: Keine hinterlegte falsche Rechnung liefert den Sollwert oder liegt näher als 0.07 daran (Sonderwerte;
  //     solche Fehlwerte streicht die Seite aus der Fehlerliste, die Eingabe gälte als richtig oder als Rundungsfehler)
  aus.sonder = {};
  ['bildlaenge', 'raumdiagonale', 'winkel-ge', 'ebenenwinkel', 'schranken-raum', 'plausibel-raum'].forEach(n => { const t = typ(n); if (!t) return; let gleich = 0, nah = 0, mit = 0;
    for (let k = 0; k < N; k++) { const A = t.neu(); if (!A.falsch || typeof A.soll !== 'number') continue; mit++;
      if (A.falsch.some(x => isFinite(x[0]) && Math.abs(Math.round(x[0] * 100) / 100 - A.soll) <= 0.07)) gleich++; }
    aus.sonder[n] = { mit, gleich, nah }; });
  // (3) Lage-Übungen: jede Antwort etwa gleich oft
  aus.lage = {};
  ['lage-geraden', 'lage-ebene'].forEach(n => { const t = typ(n), z = {}; for (let k = 0; k < N; k++) { const l = t.neu().lage; z[l] = (z[l] || 0) + 1; } aus.lage[n] = z; });
  return aus;
}, N);
await browser.close();
let fehler = 0;
console.log(`${gegen.wl.mehr + gegen.wl.keine ? '[FEHLER]' : '[OK]    '} wahre-laenge    ${N} Würfe · zweite Strecke mit wahrer Bildlänge: ${gegen.wl.mehr} · richtige Strecke nicht wahr: ${gegen.wl.keine} · kleinste Abweichung einer falschen Strecke: ${(gegen.wl.knapp * 100).toFixed(1)} %`);
if (gegen.wl.mehr + gegen.wl.keine) fehler++;
for (const [n, e] of Object.entries(gegen.sonder)) { if (!e.mit) continue; const gut = e.gleich === 0; if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${n.padEnd(15)} ${e.mit} Würfe mit Fehlerwerten · falsche Rechnung trifft den Sollwert (±0.07): ${e.gleich}`); }
for (const [n, z] of Object.entries(gegen.lage)) { const w = Object.values(z), gut = w.length === 3 && Math.min(...w) / N > 0.31 && Math.max(...w) / N < 0.36; if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${n.padEnd(15)} Antworten: ` + Object.entries(z).map(([k, v]) => `${k} ${(v / N * 100).toFixed(1)} %`).join(' · ')); }
for (const e of aus.r) {
  const gut = e.schl && e.seite === 0 && e.kaputt === 0 && e.verschieden >= 20;
  if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${e.typ.padEnd(15)} ${N} Würfe · roh auf der Sperrliste: ${e.roh} · nach Neuwurf: ${e.seite} · verschiedene Aufgaben: ${e.verschieden}` +
    (e.schl ? '' : ' · kein Schlüssel') + (e.kaputt ? ` · ${e.kaputt} kaputte Texte` : ''));
}
console.log(fehler ? `\n${fehler} Problem(e).` : `\nSPERRLISTE BESTANDEN (${aus.r.length} Typen × ${N} Würfe, ${aus.sperre} gesperrte Schlüssel)`);
process.exit(fehler ? 1 : 0);
