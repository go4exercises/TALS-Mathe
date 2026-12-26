// Weist nach, dass keine Zufallsübung eine feste Aufgabe des Leitprogramms würfelt (HOWTO-leitprogramme §15).
//
//   node scripts/lp/potenz-wurzel-bruchgleichungen/pruefe_sperre.mjs [Würfe je Typ = 20000]
//
// Zwei unabhängige Proben je Wurf (über den Knopf «Neue Zahlen», also mit der Sperre der Seite):
//   1. Schlüssel: T.schl(A) steht nicht in der Sperrliste, die sperre_fuellen.py aus feste.py erzeugt hat
//      (trifft auch dieselbe Gleichung in anderer Schreibweise, z. B. 5x³ + 40 = 0 und 5x³ = −40).
//   2. Schreibweise: Die Gleichung der Aufgabe steht nirgends als Formel in der gebauten Seite (Clips-Fragen, Umformer,
//      Festhalten, Aufgaben, Vortest), in den Drehbüchern clips/s2-2a-lp-*.json oder in gesamttest.tex /
//      bewertungspaket.tex. Verglichen wird nach Entfernen von Leerzeichen, Klammern {}, Farbmakros und \dfrac/\tfrac.
//      Diese Liste entsteht maschinell aus den Quellen, nicht aus feste.py — sie fängt, was dort vergessen ging.
//      Seit der Prüfung vom 26.12.2026 zusätzlich: (a) jede gewürfelte Gleichung wird auch mit VERTAUSCHTEN Seiten
//      nachgeschlagen; (b) gelesen werden auch die Themenseite 2.2a und die Gesamttests samt Bewertungspaketen der
//      Nachbar-Leitprogramme (Liste NACHBARN) — gestellte Aufgaben dort darf eine Übung hier ebenfalls nicht würfeln.
// Dazu je Typ: Anzahl verschiedener Aufgaben und Anteil der häufigsten (Vielfalt). Exit 1 bei einem Treffer.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 20000);
const NAME = 'potenz-wurzel-bruchgleichungen';

function norm(s){
  return s.replace(/\\[dt]frac/g, '\\frac').replace(/\\f[a-e](?![a-z])/g, '').replace(/\\(left|right)/g, '').replace(/\\sqrt(\[[^\]]*\])?\{([^{}]*)\}/g, '\\sqrt$1($2)')   /* Radikand bleibt geklammert: √(x + 2) ist nicht √x + 2 */.replace(/\\[,;!: ]/g, '')
    .replace(/[{}\s]/g, '').replace(/\u2212/g, '-').replace(/[.;]$/, '');
}
const fest = new Map();
function nimm(formel, quelle){
  for (const teil of formel.split(/\\quad|\\qquad|\\text\{[^}]*\}|\\Rightarrow|\\iff|\\mid/)){
    if (!teil.includes('=')) continue;
    const k = norm(teil); if (k.length > 4 && !fest.has(k)) fest.set(k, quelle);
  }
}
const html = fs.readFileSync(`${W}/leitprogramme/${NAME}.html`, 'utf8').replace(/\\\\/g, '\\');
for (const m of html.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'Seite');
for (const f of fs.readdirSync(`${W}/clips`).filter(f => /^s2-2a-lp-.*\.json$/.test(f))){
  const lauf = o => { if (typeof o === 'string'){ nimm(o, f); for (const m of o.matchAll(/@([^@]+)@/g)) nimm(m[1], f); }
    else if (Array.isArray(o)) o.forEach(lauf); else if (o && typeof o === 'object') Object.values(o).forEach(lauf); };
  lauf(JSON.parse(fs.readFileSync(`${W}/clips/${f}`, 'utf8')));
}
for (const f of ['gesamttest.tex', 'bewertungspaket.tex']){
  const p = `${W}/downloads/leitprogramme/${NAME}/${f}`; if (!fs.existsSync(p)) { console.log('[WARN] fehlt:', f); continue; }
  const t = fs.readFileSync(p, 'utf8');
  for (const m of t.matchAll(/\$([^$]+)\$|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], f);
}
const eigen = fest.size;
const NACHBARN = ['gleichungen-grundlagen', 'gleichungen-strategie'];
for (const n of NACHBARN) for (const f of ['gesamttest.tex']){
  const p = `${W}/downloads/leitprogramme/${n}/${f}`; if (!fs.existsSync(p)) { console.log('[WARN] fehlt:', n + '/' + f); continue; }
  for (const m of fs.readFileSync(p, 'utf8').matchAll(/\$([^$]+)\$|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], n + '/' + f);
}
{ const ts = `${W}/schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html`;
  if (fs.existsSync(ts)) for (const m of fs.readFileSync(ts, 'utf8').replace(/<script[\s\S]*?<\/script>/g, '').matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'Themenseite 2.2a');
  else console.log('[WARN] Themenseite fehlt'); }
console.log(eigen, 'feste Gleichungen aus Seite, Clips und PDFs gelesen, dazu', fest.size - eigen, 'aus Themenseite und Nachbar-Gesamttests');

const b = await chromium.launch(); const p = await b.newPage();
const fehler = []; p.on('pageerror', e => fehler.push(e.message));
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('file://' + W + `/leitprogramme/${NAME}.html`);
await p.waitForTimeout(600);
const sperre = await p.evaluate(() => { const m = document.documentElement.innerHTML.match(/var SPERRE = \[([\s\S]*?)\];/); return [...m[1].matchAll(/'([^']+)'/g)].map(x => x[1]); });
const roh = await p.evaluate((N) => {
  const aus = {};
  for (const box of document.querySelectorAll('.uebung[data-typ]')){
    const typ = box.dataset.typ, knopf = box.querySelector('.ue-neu'), z = {};
    for (let i = 0; i < N; i++){ knopf.click(); const A = box.__aufgabe, T = box.__typ; const k = T.schl(A) + '\u0001' + A.text; z[k] = (z[k] || 0) + 1; }
    aus[typ] = z;
  }
  return aus;
}, N);
await b.close();
let bef = fehler.length;
fehler.forEach(e => console.log('[FEHLER] JS:', e));
for (const [typ, z] of Object.entries(roh)){
  let tr = 0, max = 0, bei = '';
  const schl = new Set();
  for (const [k, n] of Object.entries(z)){
    const [key, text] = k.split('\u0001');
    schl.add(key);
    if (n > max){ max = n; bei = key; }
    if (sperre.includes(key)){ tr++; console.log(`  [FEHLER] ${typ}: gesperrter Schlüssel gewürfelt: ${key}`); }
    for (const m of text.replace(/\\\\/g, '\\').matchAll(/\\\((.+?)\\\)/g)){
      if (!m[1].includes('=')) continue;
      const seiten = m[1].split('=');
      const q = fest.get(norm(m[1])) || (seiten.length === 2 && fest.get(norm(seiten[1] + '=' + seiten[0])));
      if (q){ tr++; console.log(`  [FEHLER] ${typ}: feste Gleichung gewürfelt (${q}): ${m[1]}`); }
    }
  }
  bef += tr;
  console.log(`${tr ? '[FEHLER]' : '[OK]    '} ${typ.padEnd(16)} ${N} Würfe · ${String(schl.size).padStart(5)} verschiedene · häufigste ${(100 * max / N).toFixed(1)} % (${bei}) · Treffer auf feste Aufgaben: ${tr}`);
}
console.log(bef ? `\n${bef} Befund(e).` : `\nKEINE FESTE AUFGABE GEWÜRFELT (${Object.keys(roh).length} Typen × ${N} Würfe, ${sperre.length - 1} Sperrschlüssel)`);
process.exit(bef ? 1 : 0);
