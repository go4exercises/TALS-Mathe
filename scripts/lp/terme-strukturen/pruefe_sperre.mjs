// Gleicht die Zufallsübungen maschinell mit ALLEN festen Termen und Rechnungen des Leitprogramms ab (HOWTO §15, Sperrliste):
// Seite (jede Formel im HTML, auch die in den Skripttexten: Umformer, Simulationen, Festhalten, Kapitelaufgaben, Vortest),
// Clips (Formeln, Notizen, Fragen und Antworten aller s1-1-lp-*.json) und Gesamttest samt Bewertungspaket (.tex).
//   node scripts/lp/terme-strukturen/pruefe_sperre.mjs [Würfe je Typ = 20000]
// Jede Formel wird an «=», «;», «≠», «\quad» … zerlegt, von LaTeX in die Eingabeschreibweise übersetzt (\sqrt{…} → W(…)).
// Terme mit Variablen: mit dem Termkern der Seite gelesen und nach ihrem WERT verglichen, unabhängig vom Variablennamen
// (Aufgabe und Ergebnis stehen immer zusammen da; «(2x + 3y)²» und «4x² + 12xy + 9y²» sind dieselbe Aufgabe).
// Reine Zahlenrechnungen («17 · 23», «√(9 + 16)», «65² − 35²», Doppelbrüche): nach ihrer Schreibweise ohne Leerzeichen
// und Klammern, Summanden und Faktoren eines Zahlenpaars sortiert («3 + 5» = «5 + 3») — der Wert taugt hier nicht,
// sonst wäre jede Aufgabe mit dem Ergebnis 400 dieselbe.
// Ausgabe: je Typ Würfe, verschiedene Aufgaben, Treffer auf feste Terme (muss 0 sein), häufigste Aufgabe.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);

function klammer(s, i){            // s[i] === '{' → [Inhalt, Index nach '}']
  let t = 1, j = i + 1;
  for (; j < s.length && t; j++){ if (s[j] === '{') t++; else if (s[j] === '}') t--; }
  return [s.slice(i + 1, j - 1), j];
}
function tex(s){                    // LaTeX → Eingabeschreibweise; null, wenn etwas Unbekanntes bleibt
  s = s.replace(/\\(left|right|displaystyle|,|;|!|:)/g, ' ').replace(/\\\s/g, ' ').replace(/\\[dt]?frac(\d)(\d)/g, '(($1)/($2))');
  s = s.replace(/\u221a\s*\(/g, 'W(').replace(/\u221a\s*(\d+)/g, 'W($1)').replace(/\u03c0/g, 'p').replace(/\\pi\b/g, 'p');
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
    m = s.match(/\\sqrt\s*(?=\{)/);
    if (m){ const [a, i] = klammer(s, m.index + m[0].length); s = s.slice(0, m.index) + 'W(' + a + ')' + s.slice(i); continue; }
    m = s.match(/\^\s*\{/);
    if (m){ const [a, i] = klammer(s, m.index + m[0].length - 1); s = s.slice(0, m.index) + '^(' + a + ')' + s.slice(i); continue; }
    break;
  }
  s = s.replace(/\\cdot/g, '*').replace(/\\bigl|\\bigr|\\Bigl|\\Bigr/g, '').replace(/\[/g, '(').replace(/\]/g, ')');
  s = s.replace(/[\u2212\u2013]/g, '-').replace(/\u00b7/g, '*').replace(/\u00b2/g, '^2').replace(/\u00b3/g, '^3');
  s = s.replace(/\^\((\d+)\)/g, '^$1').replace(/\s+/g, ' ').trim();
  if (/\\|[{}]|[A-VX-ZÄÖÜäöüß«»?!]|W(?!\()|[a-z]{2,}(?![a-z]*\^?\d*[a-z]*\b)/.test(s) || /[a-z]{4,}/.test(s)) return null;
  return s;
}
function stuecke(formel){
  return formel.replace(/\\[;,!:]/g, ' ').split(/=|;|\\neq|\\ne\b|\\quad|\\qquad|\\approx|\\to|\\Rightarrow|\\text\{[^}]*\}|\\mid|&|\\\\|,(?=\s)|≠|→|\?|\|/).map(tex).filter(x => x && x.length > 2 && (/[a-z]/.test(x) || /\d\s*[-+*\/^]|W\(/.test(x.replace(/[()]/g, ''))));
  // Die Klammern müssen vor der Probe «Ziffer, dann Rechenzeichen» weg: \frac{2}{3} wird zu ((2)/(3)), darin folgt auf keine Ziffer
  // ein Rechenzeichen — so fielen bis zur Prüfung vom 24.12.2026 alle Brüche und Doppelbrüche in LaTeX still heraus (Befund Seite M9).
}
const fest = new Map();             // Termtext → Quelle
function nimm(formel, quelle){ for (const t of stuecke(formel)) if (!fest.has(t)) fest.set(t, quelle); }

// 1) Seite: \( … \) und \[ … \] im gebauten HTML; in Skripttexten stehen die Backslashes doppelt
const html = fs.readFileSync(W + '/leitprogramme/terme-strukturen.html', 'utf8').replace(/\\\\/g, '\\');
for (const m of html.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'Seite');
// Umformer-Knoten und Übungs-Sperrliste selbst stehen als Eingabetext da: t: '…'
for (const m of html.matchAll(/\bt:\s*'([^']+)'/g)) nimm(m[1], 'Seite (Umformer)');
// 2) Clips
for (const f of fs.readdirSync(W + '/clips').filter(f => /^s1-1-lp-.*\.json$/.test(f))){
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
  const t = fs.readFileSync(W + '/downloads/leitprogramme/terme-strukturen/' + f, 'utf8').replace(/^%.*$/gm, '');
  for (const m of t.matchAll(/\$([^$]+)\$/g)) nimm(m[1], f);
}

// Gegenprobe des Prüfers selbst: Diese festen Stücke MÜSSEN gelesen sein, sonst ist der Nachweis wertlos (M9).
const MUSS = ['(2/3+1/6)/(5/12)', '(1/2+1/3)/(1/6)', '(2/3+1/2)/(7/9)', '(3/4-1/2)/(3/8)', 'W(36*121)', '38*42', '17*23'];
const istDa = t => [...fest.keys()].some(k => k.replace(/[\s()]/g, '') === t.replace(/[\s()]/g, ''));
const fehlt = MUSS.filter(t => !istDa(t));
if (fehlt.length){ console.log('PRÜFER LIEST FESTE STÜCKE NICHT: ' + fehlt.join(', ')); process.exit(2); }
const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
const fehler = [];
p.on('pageerror', e => fehler.push(String(e)));
await p.goto('file://' + W + '/leitprogramme/terme-strukturen.html');
await p.waitForTimeout(800);
const erg = await p.evaluate(({ liste, N }) => {
  const T = window.__lpTerme, FT = [], FZ = new Map();
  const kanon = t => T.zkey(t).replace(/(\d+)([+*])(\d+)/g, (m, a, o, b) => Math.min(+a, +b) + o + Math.max(+a, +b));
  for (const [text, quelle] of liste){
    if (!/[a-z]/.test(text.replace(/W\(/g, ''))){ const k = kanon(text); if (!FZ.has(k)) FZ.set(k, text + '  [' + quelle + ']'); continue; }
    let L; try { L = T.lies(T.aufXY(text)); } catch (e) { L = null; }
    if (!L || !L.w) continue;
    FT.push({ text, quelle, w: L.w });
  }
  const aus = {};
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const typ = box.dataset.typ, zahl = new Map(), treffer = new Map();
    for (let k = 0; k < N; k++){
      box.querySelector('.ue-neu').click();
      const term = box.__aufgabe.term;
      zahl.set(term, (zahl.get(term) || 0) + 1);
      if (zahl.get(term) > 1) continue;
      if (!/[a-z]/.test(term.replace(/W\(/g, ''))){ const k2 = kanon(term); if (FZ.has(k2)) treffer.set(term, FZ.get(k2)); continue; }
      const w = T.lies(T.aufXY(term)).w;
      for (const f of FT) if (T.gleich(f.w, w)){ treffer.set(term, f.text + '  [' + f.quelle + ']'); break; }
    }
    let max = 0, wer = ''; zahl.forEach((n, t) => { if (n > max){ max = n; wer = t; } });
    aus[typ] = { verschieden: zahl.size, treffer: [...treffer], max, wer, zahlen: !/[a-z]/.test(wer.replace(/W\(/g, '')) };
  });
  const probe = ['(2/3+1/6)/(5/12)', '(1/6+2/3)/(5/12)', '(1/3+1/2)/(1/6)', '(1/2+2/3)/(7/9)'].map(t => [t, FZ.has(kanon(t)), T.gesperrt(t)]);
  return { aus, gelesen: FT.length, zahlen: FZ.size, zliste: [...FZ.keys()], probe };
}, { liste: [...fest], N });
await b.close();
console.log(`feste Formelstücke: ${fest.size}, davon Terme mit Variablen: ${erg.gelesen}, Zahlenrechnungen: ${erg.zahlen}`);
if (process.argv.includes('--liste')) console.log(erg.zliste.join('  |  '));
let schlecht = fehler.length;
for (const [t, imPruefer, inSeite] of erg.probe){
  if (!imPruefer){ console.log('Gegenprobe: Der Prüfer erkennt ' + t + ' nicht als festen Doppelbruch.'); schlecht++; }
  else if (!inSeite){ console.log('Gegenprobe: Die Seite sperrt ' + t + ' nicht (Kontrollclip, Festhalten oder Gesamttest).'); schlecht++; }
}
fehler.forEach(f => console.log('JS-Fehler:', f));
for (const typ in erg.aus){
  const a = erg.aus[typ];
  console.log(`${typ.padEnd(18)} ${N} Würfe · ${String(a.verschieden).padStart(5)} verschiedene · häufigste ${(100 * a.max / N).toFixed(2)} % (${a.wer}) · Treffer auf feste Terme: ${a.treffer.length}`);
  a.treffer.slice(0, 40).forEach(t => console.log('     ' + t[0] + '   ≙   ' + t[1]));
  schlecht += a.treffer.length;
}
const tT = [], tZ = [];
for (const a of Object.values(erg.aus)) for (const t of a.treffer) (a.zahlen ? tZ : tT).push(t[0].replace(/\s+/g, ''));
if (tT.length) console.log('Für SPERRE_T: ' + tT.map(t => "'" + t + "'").join(', '));
if (tZ.length) console.log('Für SPERRE_Z: ' + tZ.map(t => "'" + t + "'").join(', '));
console.log(schlecht ? `SPERRLISTE UNVOLLSTÄNDIG (${schlecht})` : `SPERRLISTE BESTANDEN (${Object.keys(erg.aus).length} Typen × ${N} Würfe, kein fester Term gewürfelt)`);
process.exit(schlecht ? 1 : 0);
