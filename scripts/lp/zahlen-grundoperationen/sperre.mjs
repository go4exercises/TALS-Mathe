// Sperrliste des Leitprogramms «Zahlen und Grundoperationen» maschinell abgleichen.
//
// Die Zufallsübungen dürfen keine feste Aufgabe treffen (HOWTO-leitprogramme §15). Von Hand geführt hatte die
// Liste Lücken und falsch geschlüsselte Einträge (Prüfung 24.12.2026, Seite M5 / PDF N1). Dieses Skript
//   1. sammelt alle festen Texte: die gebaute Seite (ohne <script>/<style>), seite.js ausserhalb der Erzeuger
//      (Leisten, Rechenweg), die Drehbücher clips/g1-2-lp-*.json, gesamttest.tex, bewertungspaket.tex;
//   2. zieht je Übungstyp N Aufgaben ungefiltert aus der Seite (window.__sperre.TYPEN[typ].neu());
//   3. prüft für jede verschiedene Aufgabe, ob ihr Term oder ihre Zahl wörtlich in einem festen Text steht
//      (nach Normalisierung: Farbmakros, \tfrac/\dfrac, Leerraum, echtes Minus … siehe norm());
//   4. meldet Treffer, die nicht in SPERRE stehen (Exit 1), oder trägt sie mit --schreiben zwischen
//      SPERRE-AUTO:ANFANG und SPERRE-AUTO:ENDE in seite.js ein (danach seite.py neu laufen lassen);
//   5. zieht danach N Aufgaben je Typ über denselben Weg wie die Seite (window.__sperre.ziehen) und weist nach,
//      dass kein fester Text mehr getroffen wird und der Wurfraum nicht leer wird.
//
// Lieber zu viel sperren als zu wenig: Steht «−3 − 5» als Teil eines längeren Terms da, ist es trotzdem gesperrt.
// Nicht maschinell erfasst: ganze Zahlen in «Zahl einordnen» (jede ganze Zahl steht irgendwo) — sie bleiben im
// von Hand gepflegten Teil der Liste.
//
//   node scripts/lp/zahlen-grundoperationen/sperre.mjs [N] [--schreiben]
import { chromium } from '/home/paps/tals-mathe/node_modules/playwright/index.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const WURZEL = path.resolve(HIER, '../../..');
const SEITE = path.join(WURZEL, 'leitprogramme/zahlen-grundoperationen.html');
const JS = path.join(HIER, 'seite.js');
const args = process.argv.slice(2);
const SCHREIBEN = args.includes('--schreiben');
const N = +(args.find(a => /^\d+$/.test(a)) || 200000);

/* ---------- Normalisieren: aus LaTeX, HTML und Klartext dieselbe Zeichenkette ---------- */
function norm(s) {
  s = s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ');
  s = s.replace(/[−–]/g, '-').replace(/·/g, '*').replace(/\\cdot/g, '*').replace(/\\%/g, '%');
  s = s.replace(/\\(left|right|displaystyle|quad|qquad)\b/g, '').replace(/\\[,;!]/g, '');
  s = s.replace(/\\(lt)\b/g, '<').replace(/\\(gt)\b/g, '>').replace(/\\(leq|le)\b/g, '≤').replace(/\\(geq|ge)\b/g, '≥').replace(/\\mid\b/g, '|');
  let alt;
  do { alt = s; s = s.replace(/\\(f[abcd]|textcolor\{[^{}]*\}|phantom)\s*\{([^{}]*)\}/g, '$2'); } while (s !== alt);
  do { alt = s; s = s.replace(/\\[td]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, '$1/$2'); } while (s !== alt);
  return s.replace(/[\s{}]/g, '');
}
/* Kommt die Zeichenkette t in s als eigene Zahl / eigener Term vor (nicht als Teil einer längeren Zahl)? */
function drin(s, t, ohneMinusDavor) {
  for (let i = s.indexOf(t); i >= 0; i = s.indexOf(t, i + 1)) {
    const v = s[i - 1] || '', vv = s[i - 2] || '', n = s[i + t.length] || '', nn = s[i + t.length + 1] || '';
    if (/\d/.test(v) || (v === '.' && /\d/.test(vv))) continue;
    if (/\d/.test(t[0]) && v === '/') continue;                 // «3/4» in «13/4» fängt die Ziffernregel, «4» in «3/4» diese
    if (ohneMinusDavor && v === '-') continue;
    if (/\d/.test(n) || n === '^' || n === '/' || (n === '.' && /\d/.test(nn))) continue;
    return true;
  }
  return false;
}

/* ---------- Feste Texte ---------- */
function festeTexte() {
  const teile = [];
  const html = fs.readFileSync(SEITE, 'utf8').replace(/<script[\s\S]*?<\/script>/g, '\n').replace(/<style[\s\S]*?<\/style>/g, '\n');
  html.split(/<\/?(?:p|li|div|tr|section|details|summary|h\d|figure|figcaption|button|table|ul|ol)\b[^>]*>/).forEach(t => teile.push(['Seite', t]));
  // seite.js ohne die Sperrliste und ohne die Erzeuger (TYPEN): Leisten, Rechenweg, Startwerte
  let js = fs.readFileSync(JS, 'utf8');
  const a = js.indexOf('var SPERRE = ['), b = js.indexOf('function gesperrt('), c = js.indexOf('var TYPEN = {'), d = js.indexOf('function ziehen(');
  if (a < 0 || b < a || c < b || d < c) throw new Error('seite.js: Marken für SPERRE/TYPEN nicht gefunden');
  js = js.slice(0, a) + js.slice(b, c) + js.slice(d);
  js.replace(/\\\\/g, '\\').split('\n').forEach(t => teile.push(['seite.js', t]));
  const sammeln = o => { if (typeof o === 'string') teile.push(['Clip', o]); else if (o && typeof o === 'object') Object.values(o).forEach(sammeln); };
  fs.readdirSync(path.join(WURZEL, 'clips')).filter(f => /^g1-2-lp-.*\.json$/.test(f)).forEach(f => sammeln(JSON.parse(fs.readFileSync(path.join(WURZEL, 'clips', f), 'utf8'))));
  for (const f of ['gesamttest.tex', 'bewertungspaket.tex'])
    fs.readFileSync(path.join(WURZEL, 'downloads/leitprogramme/zahlen-grundoperationen', f), 'utf8').split('\n').filter(z => !/^\s*%/.test(z)).forEach(t => teile.push([f, t]));
  return teile.map(([q, t]) => [q, norm(t)]).filter(([, t]) => t.length > 0);
}

/* ---------- Je Typ: Welche Zeichenketten verraten die Aufgabe? → [[Kette, …] (alle im selben Textstück), …] ---------- */
const dez = x => String(+(+x).toFixed(6));
function muster(typ, A) {
  if (typ === 'kleinste-menge' || typ === 'wie-viele') { const t = norm(A.tex); return /^-?\d+$/.test(t) ? [] : [[t]]; }
  // Umwandeln: Eine Zahl allein («feine Teilung 0.5», «3/4 − 1/6») ist noch keine Umwandlungsaufgabe. Gesperrt wird,
  // wenn zwei der drei Schreibweisen im selben Textstück stehen (Aufgabe mit Lösung, Beispiel, Tabellenzeile).
  if (typ === 'umwandeln' || typ === 'als-bruch') { const z = typ === 'umwandeln' ? A.p : A.z, n = typ === 'umwandeln' ? A.q : A.n;
    const f = z + '/' + n, d = dez(z / n), pr = dez(100 * z / n) + '%'; return [[f, d], [f, pr], [d, pr]]; }
  if (typ === 'runden') return [[A.xs]];
  if (typ === 'vergleichen') return [[norm(A.L.tex), norm(A.R.tex)]];
  if (typ === 'intervall') {
    const a = String(A.a), b = String(A.b);
    return [[(A.la ? '[' : ']') + a + ';' + b + (A.lb ? ']' : '[')], [(A.la ? '[' : '(') + a + ';' + b + (A.lb ? ']' : ')')],
      [a + (A.la ? '≤' : '<') + 'x' + (A.lb ? '≤' : '<') + b], ['data-iv="' + a + ',' + b + ',' + (A.la ? 1 : 0) + ',' + (A.lb ? 1 : 0) + '"']];
  }
  if (typ === 'bruch-strich' || typ === 'bruch-punkt') return [[A.p1 + '/' + A.q1 + (A.op === '*' ? '*' : A.op) + A.p2 + '/' + A.q2]];
  return [[norm(A.tex)]];                                        // strich, punkt, betrag, hierarchie
}
/* Runden hat über 100 000 verschiedene Würfe: Stichproben finden die festen nie alle. Darum umgekehrt — gesperrt
   wird jede Dezimalzahl, die in einem Textstück mit Rundungsbezug steht (≈, «Runde», «gerundet», «Nachkommastelle»),
   für jede Stellenzahl, auf die der Erzeuger sie runden könnte. Eine Zahl ohne Rundungsbezug («feine Teilung 0.5»)
   ist keine Rundungsaufgabe. */
const RUND = /≈|\\approx|[Rr]unde|Nachkommastelle/;
function rundSchluessel(TEXTE) {
  const k = new Set();
  for (const [, t] of TEXTE) if (RUND.test(t)) for (const m of t.matchAll(/\d+\.\d+/g)) {
    const st = m[0].split('.')[1].length;           // mit und ohne Minus: «7.25» steht auch in «−7.25»
    for (let s = 0; s <= 2; s++) if (st === s + 1 || st === s + 2) { k.add('ru|' + m[0] + '|' + s); k.add('ru|-' + m[0] + '|' + s); }
  }
  return k;
}
function fundstelle(typ, A, ALLE) {
  const ms = muster(typ, A), TEXTE = typ === 'runden' ? ALLE.filter(([, t]) => RUND.test(t)) : ALLE;
  for (const [quelle, t] of TEXTE) for (const m of ms) if (m.every(k => drin(t, k, typ === 'intervall' && !k.startsWith('data-')))) return quelle + ': ' + m.join(' & ');
  return null;
}

/* ---------- Lauf ---------- */
const TEXTE = festeTexte();
const browser = await chromium.launch();
const page = await browser.newPage();
const fehlerJS = [];
page.on('pageerror', e => fehlerJS.push(String(e)));
await page.goto('file://' + SEITE);
await page.waitForFunction(() => window.__sperre);
const ziehen = (typ, n, gefiltert) => page.evaluate(([typ, n, gefiltert]) => {
  const S = window.__sperre, T = S.TYPEN[typ], m = {};
  for (let i = 0; i < n; i++) { const A = gefiltert ? S.ziehen(T) : T.neu(), k = T.schl(A); if (m[k]) m[k].n++; else m[k] = { n: 1, A: JSON.parse(JSON.stringify(A)) }; }
  return m;
}, [typ, n, gefiltert]);
const typen = await page.evaluate(() => Object.keys(window.__sperre.TYPEN).filter(t => window.__sperre.TYPEN[t].schl));
const SPERRE = new Set(await page.evaluate(() => window.__sperre.SPERRE));

let fehlen = [], auto = rundSchluessel(TEXTE), probleme = 0;
for (const k of auto) if (!SPERRE.has(k)) fehlen.push(k + '  ← Zahl in einem Text mit Rundungsbezug');
console.log(`Feste Textstücke: ${TEXTE.length} · Würfe je Typ: ${N}\n`);
console.log('— Schritt 1: ungefiltert würfeln, gegen die festen Texte prüfen —');
const gezogen = new Set();
for (const typ of typen) {
  const m = await ziehen(typ, N, false);
  let treffer = 0, anteil = 0, neu = [];
  for (const [k, e] of Object.entries(m)) {
    gezogen.add(k);
    const f = fundstelle(typ, e.A, TEXTE);
    if (f) { treffer++; auto.add(k); if (!SPERRE.has(k)) neu.push(k + '  ← ' + f); }
    if (f || SPERRE.has(k)) anteil += e.n;
  }
  console.log(`${typ.padEnd(16)} ${String(Object.keys(m).length).padStart(6)} verschiedene · ${String(treffer).padStart(4)} stehen in festen Texten · ${String(neu.length).padStart(3)} davon nicht gesperrt · gesperrter Anteil der Würfe ${(100 * anteil / N).toFixed(1)} %`);
  // Die Seite versucht es 60-mal: Bei 70 % gesperrtem Anteil rutscht eine feste Aufgabe mit 0.7^61 < 1e-9 durch.
  if ((anteil / N) > 0.7) { console.log('   [FEHLER] mehr als 70 % des Wurfraums gesperrt'); probleme++; }
  neu.slice(0, 12).forEach(z => console.log('     ' + z));
  if (neu.length > 12) console.log('     … und ' + (neu.length - 12) + ' weitere');
  fehlen = fehlen.concat(neu);
}
const tot = [...SPERRE].filter(k => k !== 'ende' && !gezogen.has(k));
console.log(`\nEinträge in SPERRE, die in ${N} Würfen nie fielen (sperren vermutlich nichts): ${tot.length}` + (tot.length ? '\n   ' + tot.join('  ') : ''));

if (SCHREIBEN) {
  let js = fs.readFileSync(JS, 'utf8');
  const A0 = '/* SPERRE-AUTO:ANFANG */', E0 = '/* SPERRE-AUTO:ENDE */', i = js.indexOf(A0), j = js.indexOf(E0);
  if (i < 0 || j < i) throw new Error('Marken SPERRE-AUTO nicht gefunden');
  const liste = [...auto].sort().map(k => "'" + k.replace(/\\/g, '\\\\').replace(/'/g, "\\'") + "'");
  let block = '';
  for (let z = 0; z < liste.length; z += 8) block += '\n      ' + liste.slice(z, z + 8).join(', ') + ',';
  js = js.slice(0, i + A0.length) + block + '\n      ' + js.slice(j);
  fs.writeFileSync(JS, js);
  console.log(`\n${liste.length} Schlüssel zwischen SPERRE-AUTO:ANFANG und SPERRE-AUTO:ENDE geschrieben. Jetzt: python3 scripts/lp/zahlen-grundoperationen/seite.py, dann dieses Skript ohne --schreiben.`);
  await browser.close();
  process.exit(0);
}

console.log('\n— Schritt 2: würfeln wie die Seite (mit Sperrliste), nochmals gegen die festen Texte prüfen —');
for (const typ of typen) {
  const m = await ziehen(typ, N, true);
  let leck = [], top = 0;
  for (const [k, e] of Object.entries(m)) { top = Math.max(top, e.n); const f = fundstelle(typ, e.A, TEXTE); if (f || SPERRE.has(k)) leck.push(k + ' (' + e.n + '×)  ← ' + (f || 'SPERRE')); }
  console.log(`${typ.padEnd(16)} ${String(Object.keys(m).length).padStart(6)} verschiedene · häufigste Aufgabe ${(100 * top / N).toFixed(2)} % · feste Aufgaben getroffen: ${leck.length}`);
  leck.slice(0, 8).forEach(z => console.log('     [FEHLER] ' + z));
  probleme += leck.length;
  if (Object.keys(m).length < 20) { console.log('   [FEHLER] weniger als 20 verschiedene Aufgaben übrig'); probleme++; }
}
await browser.close();
if (fehlerJS.length) { console.log('\nJS-Fehler der Seite:\n' + fehlerJS.join('\n')); probleme++; }
if (fehlen.length) { console.log(`\n${fehlen.length} feste Aufgabe(n) nicht gesperrt — node scripts/lp/zahlen-grundoperationen/sperre.mjs --schreiben`); process.exit(1); }
if (probleme) { console.log(`\n${probleme} Problem(e).`); process.exit(1); }
console.log(`\nSPERRLISTE BESTANDEN (${typen.length} Typen × ${N} Würfe, keine feste Aufgabe würfelbar)`);
