// Gleicht die Zufallsübungen maschinell mit ALLEN festen Gleichungen und Termen des Leitprogramms ab (HOWTO §15, Sperrliste)
// und prüft, dass die festen Aufgaben (Vortest, Kapitelaufgaben, Gesamttest) unter sich und gegen alles Übrige verschieden sind.
//   node scripts/lp/gleichungen-strategie/pruefe_sperre.mjs [Würfe je Typ = 20000]
// Feste Quellen: die gebaute Seite (jede Formel im HTML, auch die in den Skripttexten: Umformer, Leisten, Festhalten,
// Kapitelaufgaben, Vortest), die Clips s2-1-lp-*.json (jede Zeichenkette), Gesamttest und Bewertungspaket (.tex), dazu die
// Themenseite schwerpunkt/s2-1-grundlagen.html und das Leitprogramm des Grundlagenfachs gleichungen-grundlagen.html.
// Verglichen wird die SCHREIBWEISE der Aufgabengleichung (erste Formel des Aufgabentexts, die nicht nur «x» ist), ohne
// Leerzeichen, Abstände und Farbbefehle — so, wie sie die Lernenden sehen. Ein Treffer nennt den Schlüssel der Aufgabe;
// sperre_fuellen.py trägt ihn in die Sperrliste von seite.js ein (zwischen SPERRE-AUTO:ANFANG und SPERRE-AUTO:ENDE).
// Ausgabe: je Typ Würfe, verschiedene Aufgaben, Treffer (muss 0 sein), Anteil der häufigsten Aufgabe.
// Braucht keinen Server: Die Seite wird von der Platte geladen (file://).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);

function norm(s){
  s = s.replace(/\\(?:f[a-e]|mathbf|boldsymbol|textcolor\{[^}]*\})\s*\{((?:[^{}]|\{[^{}]*\})*)\}/g, '$1');
  s = s.replace(/\\[dt]frac/g, '\\frac').replace(/\\(left|right|displaystyle)\b/g, '').replace(/\\[,;!: ]/g, '').replace(/\\cdot/g, '*');
  s = s.replace(/[\u2212\u2013]/g, '-').replace(/\u00b7/g, '*').replace(/\u00b2/g, '^2').replace(/\u00b3/g, '^3').replace(/\\lt\b/g, '<').replace(/\\gt\b/g, '>');
  return s.replace(/\s+/g, '').replace(/[.,;]$/, '');
}
function stuecke(f){ return f.split(/;|\\quad|\\qquad|\\Rightarrow|\\text\{[^}]*\}|\\mid|\\\\|,(?=\s)|\\to\b/).map(norm).filter(t => /x/.test(t) && t.length > 3); }
const fest = new Map();                                    // Schreibweise → Quelle (erste)
function nimm(f, quelle){ for (const t of stuecke(f)) if (!fest.has(t)) fest.set(t, quelle); }
function formeln(text){ return [...text.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)].map(m => m[1] || m[2]); }

const seite = fs.readFileSync(W + '/leitprogramme/gleichungen-strategie.html', 'utf8');
// Der Übungsteil des Skripts erzeugt die Zufallsaufgaben; seine Beispieltexte in Kommentaren zählen nicht als feste Aufgabe.
const a0 = seite.indexOf('var SPERRE = ['), a1 = seite.indexOf('window.__lpTypen = TYPEN');
if (a0 < 0 || a1 < 0) { console.error('Marken im Seitenskript nicht gefunden'); process.exit(2); }
const fix = (seite.slice(0, a0) + seite.slice(a1)).replace(/\\\\/g, '\\');
// Aufgaben der Tests je Nummer (für den Paarvergleich)
const tests = new Map();                                    // Schreibweise → [Aufgaben]
function testnimm(f, wo){ for (const t of stuecke(f)) if (/=/.test(t) && t.length > 5) { if (!tests.has(t)) tests.set(t, []); if (!tests.get(t).includes(wo)) tests.get(t).push(wo); } }
let rest = fix.replace(/<div class="test" data-test=.*?<\/ol>/gs, '');       // ohne die Tests samt ihren Lösungen
for (const m of fix.matchAll(/<span class="nr">(\w+)<\/span><span class="pkt">.*?<span class="txt">(.*?)<\/span><\/div>/gs)){
  for (const f of formeln(m[2])) testnimm(f, 'Seite ' + m[1]);
}
const gtex = fs.readFileSync(W + '/downloads/leitprogramme/gleichungen-strategie/gesamttest.tex', 'utf8');
for (const m of gtex.matchAll(/\\begin\{lpaufgabe\}\{(G\d+)\}(.*?)\\end\{lpaufgabe\}/gs))
  for (const f of m[2].matchAll(/\$([^$]+)\$/g)) testnimm(f[1], 'Gesamttest ' + m[1]);
// alles Übrige
const uebrig = new Map();
function uenimm(f, q){ for (const t of stuecke(f)) if (!uebrig.has(t)) uebrig.set(t, q); }
for (const f of formeln(rest)) uenimm(f, 'Seite (Festhalten, Simulation, Umformer, Lösungen)');
for (const d of fs.readdirSync(W + '/clips').filter(n => /^s2-1-lp-.*\.json$/.test(n))){
  const walk = v => { if (typeof v === 'string') { uenimm(v, 'Clip ' + d); for (const m of v.matchAll(/@([^@]+)@/g)) uenimm(m[1], 'Clip ' + d); } else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
  walk(JSON.parse(fs.readFileSync(W + '/clips/' + d, 'utf8')));
}
for (const [dat, q] of [['schwerpunkt/s2-1-grundlagen.html', 'Themenseite 2.1'], ['leitprogramme/gleichungen-grundlagen.html', 'Leitprogramm Gleichungen: Grundlagen (GF)']])
  for (const f of formeln(fs.readFileSync(W + '/' + dat, 'utf8').replace(/\\\\/g, '\\'))) uenimm(f, q);
for (const [t, wo] of tests) fest.set(t, wo.join(', '));
for (const [t, q] of uebrig) if (!fest.has(t)) fest.set(t, q);
for (const f of formeln(fix)) nimm(f, 'Seite');
for (const m of fs.readFileSync(W + '/downloads/leitprogramme/gleichungen-strategie/bewertungspaket.tex', 'utf8').matchAll(/\$([^$]+)\$/g)) nimm(m[1], 'Bewertungspaket');
for (const m of gtex.matchAll(/\$([^$]+)\$/g)) nimm(m[1], 'Gesamttest');

let probleme = 0;
console.log(`Feste Schreibweisen: ${fest.size} (davon ${tests.size} Gleichungen in Vortest, Kapitelaufgaben und Gesamttest)`);
for (const [t, wo] of tests){
  if (wo.length > 1) { probleme++; console.log(`[FEHLER] dieselbe Gleichung in mehreren festen Aufgaben: ${t} — ${wo.join(', ')}`); }
  if (uebrig.has(t)) { probleme++; console.log(`[FEHLER] feste Aufgabe steht auch anderswo: ${t} — ${wo.join(', ')} und ${uebrig.get(t)}`); }
}
if (!probleme) console.log('[OK]     feste Aufgaben: paarweise verschieden und verschieden von Clips, Simulationen, Festhalten, Themenseite und GF-Leitprogramm');

const b = await chromium.launch();
const p = await b.newPage();
await p.goto('file://' + W + '/leitprogramme/gleichungen-strategie.html');
await p.waitForFunction(() => window.__lpTypen && window.__lpSperre && window.__lpWurf);
const erg = await p.evaluate(({ N }) => {
  const aus = {};
  for (const k of Object.keys(__lpTypen)){
    const T = __lpTypen[k], z = new Map();
    for (let i = 0; i < N; i++){
      const A = __lpWurf(T), s = T.schl(A);
      const e = z.get(s); if (e) e[0]++; else z.set(s, [1, A.text]);
    }
    aus[k] = [...z].map(([s, [n, text]]) => [s, n, text]);
  }
  return { aus, sperre: __lpSperre.slice() };
}, { N });
await b.close();
const neu = [];
for (const [k, liste] of Object.entries(erg.aus)){
  let treffer = 0, max = 0;
  for (const [s, n, text] of liste){
    max = Math.max(max, n);
    const haupt = formeln(text).map(norm).find(t => t !== 'x');
    const q = haupt && fest.get(haupt);
    if (q) { treffer++; if (!neu.includes(s)) neu.push(s); if (treffer <= 6) console.log(`         Treffer ${k}: ${haupt}  [${s}] — ${q}`); }
    if (erg.sperre.includes(s)) { treffer++; console.log(`         gesperrter Schlüssel trotzdem gewürfelt: ${s}`); }
  }
  if (treffer) probleme++;
  if (liste.length < 30) { probleme++; console.log(`         zu wenig Vielfalt: ${liste.length}`); }
  console.log(`${treffer || liste.length < 30 ? '[FEHLER]' : '[OK]    '} ${k.padEnd(11)} ${N} Würfe · ${String(liste.length).padStart(4)} verschiedene Aufgaben · Treffer auf feste Aufgaben: ${treffer} · häufigste ${(100 * max / N).toFixed(1)} %`);
}
console.log(`Sperrliste: ${erg.sperre.length} Einträge`);
if (neu.length) console.log('Für SPERRE: ' + neu.map(s => `'${s}'`).join(', '));
console.log(probleme ? `\n${probleme} Problem(e).` : `\nSPERRLISTE BESTANDEN (${Object.keys(erg.aus).length} Typen × ${N} Würfe, kein Treffer auf eine feste Aufgabe)`);
process.exit(probleme ? 1 : 0);
