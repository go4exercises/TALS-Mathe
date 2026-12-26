// Gleicht die Zufallsübungen maschinell mit allen festen Termen des Leitprogramms ab (HOWTO §15, Sperrliste):
// Seite (jede Formel im gebauten HTML, auch die in den Skripttexten: Simulationen, Umformer, Festhalten, Aufgaben,
// Vortest), Clips (Formeln und Notizen aller s1-2-lp-*.json) und Gesamttest samt Bewertungspaket (.tex).
//   node scripts/lp/potenzen-wurzeln/pruefe_sperre.mjs [Würfe je Typ = 20000]
// Jede Formel wird an «=», «;», «≠», «<», \quad, \text{…} … zerlegt und in eine Vergleichsform gebracht: ohne
// Leerzeichen, Farbmakros, \left/\right und \cdot (zwischen zwei Zahlen bleibt «*»), \dfrac und \tfrac als \frac, ein Bruch als Ganzes wie «A:B»,
// Variablen einheitlich «v». Dieselbe Form bekommt A.term jeder gewürfelten Aufgabe. Ein Treffer heisst: Die Übung
// hat einen Term gewürfelt, der fest im Leitprogramm steht — sein Schlüssel (T.schl) gehört in SPERRE (seite.js).
// Ausgabe: je Typ Würfe, verschiedene Aufgaben, häufigste Aufgabe, Treffer (muss 0 sein).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 20000);

function klammer(s, i){ let t = 1, j = i + 1; for (; j < s.length && t; j++){ if (s[j] === '{') t++; else if (s[j] === '}') t--; } return [s.slice(i + 1, j - 1), j]; }
function form(s){
  s = s.replace(/\\(left|right|displaystyle|,|;|!)/g, '').replace(/\\[dt]frac/g, '\\frac').replace(/\\f[a-d]\s*(?=\{)/g, '\\F');
  for (let n = 0; n < 40; n++){ const i = s.indexOf('\\F{'); if (i < 0) break; const [a, j] = klammer(s, i + 2); s = s.slice(0, i) + a + s.slice(j); }
  s = s.replace(/\\frac(\d)(\d)/g, '\\frac{$1}{$2}').replace(/(\d)\s*\\cdot\s*(?=\d)/g, '$1*').replace(/\\cdot/g, '').replace(/\s+/g, '').replace(/\u2212/g, '-');
  if (s.startsWith('\\frac{')){ const [a, i] = klammer(s, 5); if (s[i] === '{'){ const [b, j] = klammer(s, i); if (j === s.length) s = a + ':' + b; } }
  s = s.replace(/\{(-?[\dA-Za-z.]+)\}/g, (m, x, o, ganz) => /\\(sqrt|frac)$/.test(ganz.slice(0, o)) || ganz.slice(0, o).endsWith('}') || ganz.slice(0, o).endsWith(']') ? m : x);
  s = s.replace(/(?<![\\A-Za-z])[a-z](?![A-Za-z])/g, 'v').replace(/\^1(?!\d)/g, '');
  return s;
}
function stuecke(f){
  return f.split(/=|;|\\neq|\\quad|\\qquad|\\lt|\\gt|\\leq|\\geq|\\approx|\\Rightarrow|\\Longleftrightarrow|\\text\{[^}]*\}|,\\ |,(?=\s)|&|\\\\/).map(x => form(x.trim())).filter(x => x.length > 2 && /[\^:]|sqrt/.test(x));
}
const fest = new Map();
function nimm(formel, quelle){ for (const t of stuecke(formel)) if (!fest.has(t)) fest.set(t, quelle); }

const html = fs.readFileSync(W + '/leitprogramme/potenzen-wurzeln.html', 'utf8').replace(/\\\\/g, '\\');
for (const m of html.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'Seite');
for (const m of html.matchAll(/\bz:\s*'([^']+)'/g)) nimm(m[1], 'Seite (Umformer)');
for (const f of fs.readdirSync(W + '/clips').filter(f => /^s1-2-lp-.*\.json$/.test(f))){
  const geh = o => {
    if (typeof o === 'string'){ nimm(o, f); for (const m of o.matchAll(/@([^@]+)@/g)) nimm(m[1], f); }
    else if (Array.isArray(o)) o.forEach(geh);
    else if (o && typeof o === 'object') for (const k in o) if (k !== 'sprecher' && k !== 'sprich') geh(o[k]);
  };
  geh(JSON.parse(fs.readFileSync(W + '/clips/' + f, 'utf8')));
}
for (const f of ['gesamttest.tex', 'bewertungspaket.tex']){
  const p = W + '/downloads/leitprogramme/potenzen-wurzeln/' + f;
  if (!fs.existsSync(p)){ console.log('fehlt noch:', f); continue; }
  const t = fs.readFileSync(p, 'utf8').replace(/^%.*$/gm, '');
  for (const m of t.matchAll(/\$([^$]+)\$/g)) nimm(m[1], f);
  // auch abgesetzte Formeln (Prüfung 25.12.2026, N7)
  for (const m of t.matchAll(/\\\[([\s\S]*?)\\\]/g)) nimm(m[1], f);
}

const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
const fehler = []; p.on('pageerror', e => fehler.push(String(e)));
await p.goto('file://' + W + '/leitprogramme/potenzen-wurzeln.html');
await p.waitForTimeout(800);
await p.exposeFunction('formNode', form);
const erg = await p.evaluate(async (N) => {
  const aus = {};
  for (const box of document.querySelectorAll('.uebung[data-typ]')){
    const typ = box.dataset.typ, zahl = new Map();
    for (let k = 0; k < N; k++){
      box.querySelector('.ue-neu').click();
      const A = box.__aufgabe, s = box.__typ.schl(A);
      const e = zahl.get(s); if (e) e.n++; else zahl.set(s, { n: 1, term: A.term });
    }
    aus[typ] = [...zahl].map(([s, e]) => [s, e.n, e.term]);
  }
  return aus;
}, N);
await b.close();
let schlecht = fehler.length; fehler.forEach(f => console.log('JS-Fehler:', f));
const neu = [];
for (const typ in erg){
  const L = erg[typ]; let max = ['', 0]; const treffer = [];
  for (const [s, n, term] of L){ if (n > max[1]) max = [term, n]; const q = fest.get(form(term)); if (q) treffer.push([s, term, q]); }
  console.log(`${typ.padEnd(20)} ${N} Würfe · ${String(L.length).padStart(5)} verschiedene · häufigste ${(100 * max[1] / N).toFixed(2)} % (${max[0]}) · Treffer auf feste Terme: ${treffer.length}`);
  treffer.forEach(t => { console.log('     ' + t[0] + '   ' + t[1] + '   [' + t[2] + ']'); neu.push(t[0]); });
  schlecht += treffer.length;
}
if (neu.length) console.log('Für SPERRE: ' + neu.map(t => "'" + t + "'").join(', '));
if (process.argv.includes('--liste')) console.log([...fest.keys()].join('  |  '));
console.log(`feste Formelstücke: ${fest.size}`);
console.log(schlecht ? `SPERRLISTE UNVOLLSTÄNDIG (${schlecht})` : `SPERRLISTE BESTANDEN (${Object.keys(erg).length} Typen × ${N} Würfe, kein fester Term gewürfelt)`);
process.exit(schlecht ? 1 : 0);
