// Gleicht die Zufallsübungen maschinell mit ALLEN festen Termen des Leitprogramms ab (HOWTO §15, Sperrliste):
// Seite (jede Formel im HTML, auch die in den Skripttexten: Umformer, Festhalten, Kapitelaufgaben, Vortest),
// Clips (Formeln, Notizen, Fragen und Antworten aller g1-3-lp-*.json) und Gesamttest samt Bewertungspaket (.tex).
//   node scripts/lp/algebraische-terme/pruefe_sperre.mjs [Würfe je Typ = 20000]
// Jede Formel wird an «=», «;», «≠», «\quad» … zerlegt, von LaTeX in die Eingabeschreibweise übersetzt und mit dem
// Termkern der Seite gelesen; was sich nicht lesen lässt (Sätze, Mengen), fällt weg. Verglichen wird der Wert,
// unabhängig vom Variablennamen: Jeder wertgleiche feste Term zählt (Aufgabe und Ergebnis stehen immer zusammen
// da, «(x + 2)(x + 3)» und «x² + 5x + 6» sind dieselbe Aufgabe). Ausnahme Kapitel 1 (zusammenfassen, Klammern):
// Dort hat fast jede Aufgabe denselben Wert wie irgendeine Zwischenzeile der Seite («2x + 6 − 12»), ohne
// dieselbe Aufgabe zu sein; verglichen wird darum die Schreibweise (ohne Leerzeichen, Variable egal).
// Ausgabe: je Typ Würfe, verschiedene Aufgaben, Treffer auf feste Terme (muss 0 sein), häufigste Aufgabe.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 20000);

function klammer(s, i){            // s[i] === '{' → [Inhalt, Index nach '}']
  let t = 1, j = i + 1;
  for (; j < s.length && t; j++){ if (s[j] === '{') t++; else if (s[j] === '}') t--; }
  return [s.slice(i + 1, j - 1), j];
}
function tex(s){                    // LaTeX → Eingabeschreibweise; null, wenn etwas Unbekanntes bleibt
  s = s.replace(/\\(left|right|displaystyle|,|;|!|:)/g, ' ').replace(/\\\s/g, ' ');
  for (let n = 0; n < 60; n++){
    let m = s.match(/\\(?:d|t)?frac\s*(?=\{)/);
    if (m){
      const [a, i] = klammer(s, m.index + m[0].length);
      if (s[i] !== '{'){ const z = s.slice(i).match(/^\s*(\w)\s*(\w)?/); return null; }
      const [b, j] = klammer(s, i);
      s = s.slice(0, m.index) + '((' + a + ')/(' + b + '))' + s.slice(j); continue;
    }
    m = s.match(/\\(?:f[a-e]|textcolor\{[^}]*\}|mathbf|boldsymbol|cancel|underline|color\{[^}]*\})\s*(?=\{)/);
    if (m){ const [a, i] = klammer(s, m.index + m[0].length); s = s.slice(0, m.index) + a + s.slice(i); continue; }
    m = s.match(/\^\s*\{/);
    if (m){ const [a, i] = klammer(s, m.index + m[0].length - 1); s = s.slice(0, m.index) + '^(' + a + ')' + s.slice(i); continue; }
    break;
  }
  s = s.replace(/\\cdot/g, '*').replace(/\\bigl|\\bigr|\\Bigl|\\Bigr/g, '').replace(/\[/g, '(').replace(/\]/g, ')');
  s = s.replace(/[\u2212\u2013]/g, '-').replace(/\u00b7/g, '*').replace(/\u00b2/g, '^2').replace(/\u00b3/g, '^3');
  s = s.replace(/\^\((\d+)\)/g, '^$1').replace(/\s+/g, ' ').trim();
  if (/\\|[{}]|[A-ZÄÖÜäöüß«»?!]|[a-z]{2,}/.test(s)) return null;
  return s;
}
function stuecke(formel){
  return formel.split(/=|;|\\neq|\\ne\b|\\quad|\\qquad|\\approx|\\to|\\Rightarrow|\\text\{[^}]*\}|\\mid|&|\\\\|,(?=\s)|≠|→|\?|\|/).map(tex).filter(x => x && /[a-z]/.test(x) && x.length > 2);
}
const fest = new Map();             // Termtext → Quelle
function nimm(formel, quelle){ for (const t of stuecke(formel)) if (!fest.has(t)) fest.set(t, quelle); }

// 1) Seite: \( … \) und \[ … \] im gebauten HTML; in Skripttexten stehen die Backslashes doppelt
const html = fs.readFileSync(W + '/leitprogramme/algebraische-terme.html', 'utf8').replace(/\\\\/g, '\\');
for (const m of html.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'Seite');
// Umformer-Knoten und Übungs-Sperrliste selbst stehen als Eingabetext da: t: '…'
for (const m of html.matchAll(/\bt:\s*'([^']+)'/g)) nimm(m[1], 'Seite (Umformer)');
// 2) Clips
for (const f of fs.readdirSync(W + '/clips').filter(f => /^g1-3-lp-.*\.json$/.test(f))){
  const geh = o => {
    if (typeof o === 'string'){
      nimm(o, f);
      for (const m of o.matchAll(/@([^@]+)@/g)) nimm(m[1], f);
      // Klartext der Fragen: «Was ist der Hauptnenner von 2/(x² − 9) und 1/(x − 3)?» → Wörter als Trenner
      for (const t of o.split(/\s+[A-Za-zÄÖÜäöüß«»:.,]{2,}(?=\s|$)|[:?«»]|,\s/)) nimm(t, f);
    }
    else if (Array.isArray(o)) o.forEach(geh);
    else if (o && typeof o === 'object') for (const k in o) if (k !== 'sprecher' && k !== 'sprich') geh(o[k]);
  };
  geh(JSON.parse(fs.readFileSync(W + '/clips/' + f, 'utf8')));
}
// 3) Gesamttest und Bewertungspaket
for (const f of ['gesamttest.tex', 'bewertungspaket.tex']){
  const t = fs.readFileSync(W + '/downloads/leitprogramme/algebraische-terme/' + f, 'utf8').replace(/^%.*$/gm, '');
  for (const m of t.matchAll(/\$([^$]+)\$/g)) nimm(m[1], f);
}

const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
const fehler = [];
p.on('pageerror', e => fehler.push(String(e)));
await p.goto('file://' + W + '/leitprogramme/algebraische-terme.html');
await p.waitForTimeout(800);
const erg = await p.evaluate(({ liste, N }) => {
  const T = window.__lpTerme, F = [];
  for (const [text, quelle] of liste){
    let L; try { L = T.lies(T.aufX(text)); } catch (e) { L = null; }
    if (!L || !L.w) continue;
    F.push({ text, quelle, w: L.w, kurz: T.aufX(text).replace(/\s+/g, ''), gesperrt: T.gesperrt(text) });
  }
  const K1 = { 'zusammenfassen': 1, 'minusklammer': 1, 'faktor-klammer': 1 }, aus = {};
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const typ = box.dataset.typ, zahl = new Map(), treffer = new Map();
    for (let k = 0; k < N; k++){
      box.querySelector('.ue-neu').click();
      const term = box.__aufgabe.term, x = T.aufX(term);
      zahl.set(x, (zahl.get(x) || 0) + 1);
      if (zahl.get(x) > 1) continue;
      const w = T.lies(x).w;
      for (const f of F) if (K1[typ] ? f.kurz === x.replace(/\s+/g, '') : T.gleich(f.w, w)){ treffer.set(term, f.text + '  [' + f.quelle + ']'); break; }
    }
    let max = 0, wer = ''; zahl.forEach((n, t) => { if (n > max){ max = n; wer = t; } });
    aus[typ] = { verschieden: zahl.size, treffer: [...treffer], max, wer };
  });
  return { aus, gelesen: F.length, offen: F.filter(f => !f.gesperrt).length };
}, { liste: [...fest], N });
await b.close();
console.log(`feste Formelstücke: ${fest.size}, davon als Term lesbar: ${erg.gelesen}`);
let schlecht = fehler.length;
fehler.forEach(f => console.log('JS-Fehler:', f));
for (const typ in erg.aus){
  const a = erg.aus[typ];
  console.log(`${typ.padEnd(18)} ${N} Würfe · ${String(a.verschieden).padStart(5)} verschiedene · häufigste ${(100 * a.max / N).toFixed(2)} % (${a.wer}) · Treffer auf feste Terme: ${a.treffer.length}`);
  a.treffer.slice(0, 40).forEach(t => console.log('     ' + t[0] + '   ≙   ' + t[1]));
  schlecht += a.treffer.length;
}
const alle = [].concat(...Object.values(erg.aus).map(a => a.treffer.map(t => t[0].replace(/\s+/g, ''))));
if (alle.length) console.log('Für SPERRE: ' + alle.map(t => "'" + t + "'").join(', '));
console.log(schlecht ? `SPERRLISTE UNVOLLSTÄNDIG (${schlecht})` : `SPERRLISTE BESTANDEN (${Object.keys(erg.aus).length} Typen × ${N} Würfe, kein fester Term gewürfelt)`);
process.exit(schlecht ? 1 : 0);
