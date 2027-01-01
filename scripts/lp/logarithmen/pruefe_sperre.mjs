// Gleicht die Zufallsübungen maschinell mit allen festen AUFGABEN und BEISPIELEN des Leitprogramms ab (HOWTO §15,
// Sperrliste): Seite (Aufgabentexte der Kapitel und des Vortests, Festhalten, Leistentexte der Simulationen,
// Startterme des Umformers), Clips (Formeln und Notizen der Szenen, Fragetexte) und Gesamttest.
// Gesperrt wird, was GESTELLT ist, nicht jeder Zwischenschritt einer Lösung (Entscheid nach der Prüfung vom
// 25.12.2026 — sonst blieben den Übungen nur die schweren Fälle): Nicht gelesen werden darum die aufklappbaren
// Lösungen, das Bewertungspaket, die Rückmeldungen und falschen Antworten der Clip-Fragen, und von jeder Rechenkette
// zählt nur, was vor dem ersten Gleichheitszeichen steht (Fortsetzungszeilen «= …» gar nicht).
// Leistenziele, die nur in Worten dastehen, nennt die Liste WORT.
//
//   node scripts/lp/logarithmen/pruefe_sperre.mjs [Würfe je Typ = 20000] [--fuellen] [--liste]
//
// Jeder feste Logarithmus bekommt denselben Schlüssel wie in seite.js: «Basis|Argument» (Argument ausgerechnet, neun
// gültige Stellen). Dazu kommen
//   – die Bauart des Arguments: «P:2:8:2» für log₂(8²), «W:10:1000:2» für lg(√1000), «K:7:2» für log₇(1/√7),
//     «Z:10:100:3:/1» für lg(100x³/y), «e|3» für ln(e³);
//   – Paare in einer Rechnung: «6|4+6|9» (sortiert), «3|54-3|2», «3*6|2+6|27», «-10|4»;
//   – Potenzgleichungen: 6^x = 1296 zählt wie log₆(1296).
// Die Übungen der Seite nennen ihre Aufgabe im Feld term in derselben Schreibweise. Ein Treffer heisst: Eine
// Zufallsübung hat eine feste Aufgabe gestellt. Mit --fuellen trägt der Prüfer die Treffer in die Liste SPERRE von
// seite.js ein, baut die Seite neu und wiederholt, bis keiner bleibt.
// Gegenprobe des Prüfers: Die Liste MUSS nennt feste Stücke aus jeder Quelle; liest er eines nicht, bricht er ab.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);
const FUELLEN = process.argv.includes('--fuellen');

const atom = (a, b) => a + '|' + (+(+b).toPrecision(9));
function klammer(s, i, auf = '{', zu = '}'){            // s[i] === auf → [Inhalt, Index nach zu]
  let t = 1, j = i + 1;
  for (; j < s.length && t; j++){ if (s[j] === auf) t++; else if (s[j] === zu) t--; }
  return t ? null : [s.slice(i + 1, j - 1), j];
}
const HOCH = '⁰¹²³⁴⁵⁶⁷⁸⁹', TIEF = '₀₁₂₃₄₅₆₇₈₉';
function vorbereiten(s){              // Unicode und Farbbefehle → schlichtes LaTeX
  s = s.replace(/\\(left|right|displaystyle|,|;|!|big|Big|bigl|bigr|Bigl|Bigr)(?![a-zA-Z])/g, ' ').replace(/\\\s/g, ' ');
  s = s.replace(/[\u2212\u2013]/g, '-').replace(/\u00b7/g, '\\cdot ').replace(/\u2009|\u202f|\u00a0/g, '');
  s = s.replace(/[⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+/g, m => '^{' + [...m].map(c => c === '⁻' ? '-' : HOCH.indexOf(c)).join('') + '}');
  s = s.replace(/log([₀-₉]+)/g, (m, t) => '\\log_{' + [...t].map(c => TIEF.indexOf(c)).join('') + '}');
  s = s.replace(/(^|[^\\a-zA-Z])(lg|ln)(?=\s*\()/g, '$1\\$2');
  s = s.replace(/∛\s*(\d+)/g, '\\sqrt[3]{$1}').replace(/√\s*\(([^()]*)\)/g, '\\sqrt{$1}').replace(/√\s*(\d+)/g, '\\sqrt{$1}');
  s = s.replace(/½/g, '(1/2)').replace(/⅓/g, '(1/3)').replace(/¼/g, '(1/4)').replace(/⅛/g, '(1/8)');
  for (let n = 0; n < 80; n++){
    const m = s.match(/\\(?:f[a-e]|mathbf|boldsymbol|underline)\s*(?=\{)/);
    if (!m) break;
    const k = klammer(s, m.index + m[0].length); if (!k) break;
    s = s.slice(0, m.index) + k[0] + s.slice(k[1]);
  }
  return s.replace(/(\d)\s+(?=\d{3}(?!\d))/g, '$1');     // 1 000 000 → 1000000
}
function zahlwert(s){                  // LaTeX-Zahlenausdruck → Zahl oder null
  s = s.trim();
  for (let n = 0; n < 40; n++){
    let m = s.match(/\\[dt]?frac\s*(\d)\s*(\d)/);
    if (m){ s = s.replace(m[0], '((' + m[1] + ')/(' + m[2] + '))'); continue; }
    m = s.match(/\\[dt]?frac\s*(?=\{)/);
    if (m){ const a = klammer(s, m.index + m[0].length); if (!a || s[a[1]] !== '{') return null; const b = klammer(s, a[1]); if (!b) return null;
      s = s.slice(0, m.index) + '((' + a[0] + ')/(' + b[0] + '))' + s.slice(b[1]); continue; }
    m = s.match(/\\sqrt\s*\[(\d+)\]\s*(?=\{)/);
    if (m){ const a = klammer(s, m.index + m[0].length); if (!a) return null; s = s.slice(0, m.index) + '((' + a[0] + ')^(1/' + m[1] + '))' + s.slice(a[1]); continue; }
    m = s.match(/\\sqrt\s*(?=\{)/);
    if (m){ const a = klammer(s, m.index + m[0].length); if (!a) return null; s = s.slice(0, m.index) + '((' + a[0] + ')^(1/2))' + s.slice(a[1]); continue; }
    m = s.match(/\^\s*\{/);
    if (m){ const a = klammer(s, m.index + m[0].length - 1); if (!a) return null; s = s.slice(0, m.index) + '^(' + a[0] + ')' + s.slice(a[1]); continue; }
    break;
  }
  s = s.replace(/\\cdot/g, '*').replace(/:/g, '/').replace(/\s+/g, '');
  if (!s || !/^[\d.+\-*\/^()e]+$/.test(s) || /e\d|\de/.test(s)) return null;
  try { const v = Function('e', '"use strict"; return (' + s.replace(/\^/g, '**') + ');')(Math.E); return typeof v === 'number' && isFinite(v) ? v : null; }
  catch (x) { return null; }
}
function bauart(a, arg){               // zusätzliche Schlüssel nach der Schreibweise des Arguments
  const aus = [], t = arg.replace(/\s+/g, '');
  let m = t.match(/^(\d+)\^\{?(-?\d+)\}?$/);
  if (m) aus.push('P:' + a + ':' + m[1] + ':' + m[2]);
  m = t.match(/^\\sqrt(?:\[(\d+)\])?\{(\d+)\}$/);
  if (m) aus.push('W:' + a + ':' + m[2] + ':' + (m[1] || 2));
  m = t.match(/^\\[dt]?frac\{?1\}?\{\\sqrt(?:\[(\d+)\])?\{(\d+)\}\}$/);
  if (m && String(a) === m[2]) aus.push('K:' + m[2] + ':' + (m[1] || 2));
  const hoch = '(?:\\^\\{?(\\d+)\\}?)?';
  m = t.match(new RegExp('^\\\\[dt]?frac\\{(\\d+)[a-z]' + hoch + '\\}\\{[a-z]' + hoch + '\\}$'));
  if (m) aus.push('Z:' + a + ':' + m[1] + ':' + (m[2] || 1) + ':/' + (m[3] || 1));
  m = t.match(new RegExp('^(\\d+)[a-z]' + hoch + '[a-z]' + hoch + '$'));
  if (m) aus.push('Z:' + a + ':' + m[1] + ':' + (m[2] || 1) + ':*' + (m[3] || 1));
  return aus;
}
function eSchluessel(v){               // ln(Argument) als «e|Exponent»
  const x = Math.log(v);
  return 'e|' + (+x.toFixed(6));
}
function logs(s){                      // alle Logarithmen einer Zeichenkette: { von, bis, a, keys: [...] , haupt }
  const aus = [], re = /\\(log\s*_\s*|lg|ln)\s*/g;
  let m;
  while ((m = re.exec(s))){
    let i = m.index + m[0].length, basisT;
    if (m[1].startsWith('log')){                       // Basis: eine Ziffer, ein Buchstabe oder {…} (auch {\frac{1}{3}})
      if (s[i] === '{'){ const kb = klammer(s, i); if (!kb) continue; basisT = kb[0]; i = kb[1]; }
      else { basisT = s[i]; i++; }
      while (s[i] === ' ') i++;
    } else basisT = m[1] === 'lg' ? '10' : 'e';
    if (s[i] !== '(') continue;
    const k = klammer(s, i, '(', ')'); if (!k) continue;
    const a = basisT === 'e' ? 'e' : zahlwert(basisT);
    const eintrag = { von: m.index, bis: k[1], a, keys: [], haupt: null };
    if (a !== null){
      const v = zahlwert(k[0]);
      if (a === 'e'){ if (v !== null && v > 0){ eintrag.haupt = eSchluessel(v); eintrag.keys.push(eintrag.haupt); } }
      else {
        if (v !== null && v > 0){ eintrag.haupt = atom(a, v); eintrag.keys.push(eintrag.haupt); }
        eintrag.keys.push(...bauart(a, k[0]));
      }
    }
    aus.push(eintrag);
    re.lastIndex = k[1];
  }
  return aus;
}
const fest = new Map();                // Schlüssel → Quelle
function merke(k, quelle){ if (!fest.has(k)) fest.set(k, quelle); }
const REL = /=|\\approx|\\lt|\\gt|\\neq|\\le(?![a-z])|\\ge(?![a-z])|<|>|≈/;
function nimm(roh, quelle){
  const ganz = vorbereiten(roh);
  // Aussagen trennen; von jeder zählt der Teil vor dem ersten Relationszeichen (hat er keinen Logarithmus, der zweite)
  for (let st of ganz.split(/\\iff|\\Longleftrightarrow|\\Longrightarrow|\\qquad|\\quad|;|,(?!\d)|\\text\s*\{[^}]*\}|\|/)){
    st = st.trim(); if (!st) continue;
    gleichungen(st, quelle);
    if (new RegExp('^(' + REL.source + ')').test(st)) continue;            // Fortsetzungszeile einer Rechnung
    const teile = st.split(new RegExp(REL.source, 'g'));
    const teil = logs(teile[0]).length ? teile[0] : (teile[1] || '');
    nimmTeil(teil, quelle);
  }
}
function nimmTeil(s, quelle){
  const L = logs(s);
  L.forEach((l, i) => {
    l.keys.forEach(k => merke(k, quelle));
    if (!l.haupt) return;
    const davor = s.slice(i ? L[i - 1].bis : 0, l.von);
    const kf = davor.match(/(?:^|[=(\s:;,≈])(\d+)\s*\\cdot\s*$/);            // Faktor vor dem Logarithmus
    if (/(?:^|=|\?|:)\s*-\s*$/.test(davor) && !/[\d)]\s*-\s*$/.test(davor)) merke('-' + l.haupt, quelle);
    const n = L[i + 1];
    if (!n || !n.haupt) return;
    const zw = s.slice(l.bis, n.von).match(/^\s*([+-])\s*(?:(\d+)\s*\\cdot\s*)?$/);
    if (!zw || zw[2]) return;
    if (kf && kf[1] !== '1') merke(kf[1] + '*' + l.haupt + zw[1] + n.haupt, quelle);
    else if (zw[1] === '+') merke([l.haupt, n.haupt].sort().join('+'), quelle);
    else merke(l.haupt + '-' + n.haupt, quelle);
  });
}
function gleichungen(s, quelle){
  // Unbekannte Basis oder unbekanntes Argument: log_a(343) = 3 ist die Aufgabe log₇(343), log_3(b) = 6 ist log₃(729)
  for (const m of s.matchAll(/\\log\s*_\s*\{?[a-z]\}?\s*\(\s*([\d.]+)\s*\)\s*=\s*(-?[\d.]+)/g)){
    const b = +m[1], n = +m[2], a = Math.pow(b, 1 / n);
    if (isFinite(a) && Math.abs(a - Math.round(a)) < 1e-9){ merke(atom(Math.round(a), b), quelle); merke('U:' + atom(Math.round(a), b), quelle); }
  }
  for (const m of s.matchAll(/\\log\s*_\s*\{?([\d.]+)\}?\s*\(\s*[a-z]\s*\)\s*=\s*(-?[\d.]+)/g)){ merke(atom(m[1], Math.pow(+m[1], +m[2])), quelle); merke('U:' + atom(m[1], Math.pow(+m[1], +m[2])), quelle); }
  // Potenzgleichungen a^x = b: dieselbe Aufgabe wie log_a(b)
  for (const m of s.matchAll(/(\d+(?:\.\d+)?)\s*\^\s*(\{[^{}]*\}|-?[\da-z])\s*=\s*([^=;,?]+?)(?=$|[=;,?]|\s[A-Za-zÄÖÜäöü]|\\quad|\\qquad|\\iff|\\Longleftrightarrow|\\text|\s\s)/g)){
    const b = zahlwert(m[3]); if (b !== null && b > 0) merke(atom(m[1], b), quelle);
  }
}

// Leistenziele, die nur in Worten dastehen oder sich erst beim Lösen ergeben (Prüfung 25.12.2026, M7)
const WORT = [
  ['8|64', 'Potenz-Leiter Aufgabe 6: 64 bei der Basis 8'], ['0.5|8', 'Potenz-Leiter Aufgabe 7: Basis 1/2, Potenz 8'],
  ['2|50', 'Einschachteln Aufgabe 1 und 2'], ['4|32', 'Einschachteln Aufgabe 4'],
  ['10|25+10|40', 'Rechenschieber Aufgabe 2: 40 · 25 = 1000'], ['10|500-10|5', 'Rechenschieber Aufgabe 4: 500 : 5'],
  ['10|100+10|100', 'Rechenschieber Aufgabe 3: lg(u) + lg(v) = 4'],
  ['25|5', 'Basiswechsel Aufgabe 3: Basis und Argument getauscht'], ['32|16', 'Basiswechsel Aufgabe 4: 4/5'],
  ['100|1000', 'Basiswechsel Aufgabe 5'], ['2|512', 'Aufgabe 1e: 2 hoch t gleich 512 (in Worten)']
];
function lesen(){
  fest.clear();
  WORT.forEach(w => merke(w[0], w[1]));
  // 1) Seite. In Skripttexten stehen die Backslashes doppelt.
  const html = fs.readFileSync(W + '/leitprogramme/logarithmen.html', 'utf8').replace(/\\\\/g, '\\');
  const formeln = (t, quelle) => { for (const m of t.matchAll(/\\\((.+?)\\\)|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], quelle); };
  let n = 0;
  for (const m of html.matchAll(/<span class="txt">(.*?)<\/span><\/div>/gs)){ formeln(m[1], 'Seite: Aufgabe'); n++; }
  if (n < 30){ console.log('PRÜFER: nur ' + n + ' Aufgabentexte gefunden'); process.exit(2); }
  n = 0;
  for (const m of html.matchAll(/<div class="festhalten">(.*?)<p class="phase">|<div class="festhalten">(.*?)<h3>/gs)){ formeln(m[1] || m[2], 'Seite: Festhalten'); n++; }
  if (n !== 5){ console.log('PRÜFER: ' + n + ' Festhalten-Kästen statt 5'); process.exit(2); }
  n = 0;
  for (const m of html.matchAll(/\b(?:text:|auf\([^']*?,)\s*'((?:[^'\\]|\\.)*)'/g)){ if (/\\\(/.test(m[1])){ formeln(m[1], 'Seite: Leiste'); n++; } }
  if (n < 28){ console.log('PRÜFER: nur ' + n + ' Leistentexte gefunden'); process.exit(2); }
  // 2) Clips: Formeln und Notizen der Szenen; von den Fragen der Text, die Antworten nur, wenn der Text selbst
  //    keinen Logarithmus und keine Potenzgleichung nennt («Einen dieser Ausdrücke gibt es nicht»)
  for (const f of fs.readdirSync(W + '/clips').filter(f => /^s1-3-lp-.*\.json$/.test(f))){
    const d = JSON.parse(fs.readFileSync(W + '/clips/' + f, 'utf8'));
    const geh = o => {
      if (Array.isArray(o)) o.forEach(geh);
      else if (o && typeof o === 'object'){
        if (typeof o.text === 'string' && (o.typ === 'formel' || o.typ === 'notiz' || o.typ === 'titel')){
          if (o.typ === 'formel') nimm(o.text, f); else for (const m of o.text.matchAll(/@([^@]+)@/g)) nimm(m[1], f);
        }
        for (const k in o) if (k !== 'text') geh(o[k]);
      }
    };
    geh(d.szenen);
    for (const q of d.fragen || []){
      const vorher = fest.size;
      nimm(q.text, f + ' (Frage)');
      if (fest.size === vorher && !/log|lg|ln/.test(vorbereiten(q.text))) (q.optionen || []).forEach(o => nimm(o, f + ' (Antworten)'));
    }
  }
  // 3) Gesamttest (das Bewertungspaket enthält nur Lösungen)
  const p = W + '/downloads/leitprogramme/logarithmen/gesamttest.tex';
  if (!fs.existsSync(p)) console.log('fehlt noch: gesamttest.tex');
  else {
    const t = fs.readFileSync(p, 'utf8').replace(/^%.*$/gm, '');
    for (const m of t.matchAll(/\$([^$]+)\$|\\\[(.+?)\\\]/gs)) nimm(m[1] || m[2], 'gesamttest.tex');
  }
}

// Gegenprobe des Prüfers selbst: Diese festen Stücke MÜSSEN gelesen sein, sonst ist der Nachweis wertlos.
const MUSS = [
  ['2|32', 'Clip exponent, Festhalten 1'], ['4|16', 'Kontrollclip exponent (Klartext der Frage)'], ['7|49', 'Kontrollclip: 7² = 49 als Potenzgleichung'],
  ['2|0.125', 'Kontrollclip: log₂(1/8)'], ['6|1296', 'Potenz-Leiter: 6^x = 1296'], ['7|' + (+(1 / 343).toPrecision(9)), 'Potenz-Leiter: log₇(1/343)'],
  ['5|625', 'Aufgabe 1a: 5⁴ = 625'], ['2|512', 'Aufgabe 1e: 2^t = 512'], ['W:7:7:2', 'Aufgabe 2a: log₇(√7)'], ['10|1000000', 'Aufgabe 2b'],
  ['6|4+6|9', 'Clip produkt, Festhalten 3'], ['3|54-3|2', 'Clip produkt'], ['10|250+10|4', 'Aufgabe 3a'], ['5|50-5|2', 'Aufgabe 3a'],
  ['P:2:8:2', 'Clip potenz'], ['W:10:1000:2', 'Clip potenz, Festhalten 4'], ['3*6|2+6|27', 'Clip potenz, Festhalten 4'],
  ['2*10|4+10|625', 'Umformer Aufgabe 3'], ['0.3333333333333333|9', 'Aufgabe 1b: Basis 1/3'], ['0.5|10', 'Aufgabe 5b: Basis 0.5'], ['10|7000', 'Einschachteln Aufgabe 3'], ['8|32', 'Basiswechsel Aufgabe 2'], ['2*3|6-3|4', 'Aufgabe 4c'], ['Z:10:100:3:/1', 'Clip potenz, Festhalten 4'],
  ['Z:3:9:1:/2', 'Umformer Aufgabe 2'], ['Z:2:16:1:/4', 'Aufgabe 4b'], ['P:3:9:5', 'Kontrollclip potenz'], ['W:10:100:3', 'Kontrollclip potenz: lg(∛100)'],
  ['3*10|2+10|125', 'Kontrollclip potenz'], ['-10|4', 'Kontrollclip produkt: −lg(4)'],
  ['4|8', 'Clip basiswechsel, Festhalten 5'], ['9|243', 'Kontrollclip basiswechsel'], ['16|8', 'Aufgabe 5a'], ['3|50', 'Aufgabe 5b'], ['0.8|0.5', 'Aufgabe 5e'],
  ['7|343', 'Gesamttest G1: log_a(343) = 3'], ['U:7|343', 'Gesamttest G1 als Aufgabe mit Unbekannter'], ['U:11|121', 'Aufgabe 1c'], ['U:3|729', 'Aufgabe 1c'], ['U:3|243', 'Potenz-Leiter Aufgabe 4'], ['11|121', 'Aufgabe 1c: log_a(121) = 2'], ['3|729', 'Aufgabe 1c: log_3(b) = 6'], ['3|243', 'Potenz-Leiter: log_a(243) = 5'], ['125|25', 'Gesamttest G7'], ['6|40', 'Gesamttest G8'], ['1.2|5', 'Gesamttest G8: 1.2^t = 5'], ['7|3', 'Gesamttest G8'], ['9|7', 'Gesamttest G8'],
  ['12|3+12|48', 'Gesamttest G4'], ['P:3:27:4', 'Gesamttest G6'], ['0.25|16', 'Gesamttest G2: Basis 1/4'], ['10|0.3', 'Gesamttest G4'], ['36|6', 'Gesamttest G3'],
  ['0.5|4', 'Kontrollclip exponent Frage 5 (in Worten)'], ['0.5|8', 'Potenz-Leiter Aufgabe 7 (in Worten)']
];

let runde = 0, schlecht = 0;
for (;;){
  lesen();
  const fehlt = MUSS.filter(m => !fest.has(m[0]) && !(m[1].startsWith('Gesamttest') && !fs.existsSync(W + '/downloads/leitprogramme/logarithmen/gesamttest.tex')));
  if (fehlt.length){ console.log('PRÜFER LIEST FESTE STÜCKE NICHT:\n  ' + fehlt.map(m => m[0] + '  (' + m[1] + ')').join('\n  ')); process.exit(2); }
  const b = await chromium.launch(), p = await b.newPage();
  await p.route('**/vendor/mathjax/**', r => r.abort());
  const fehler = [];
  p.on('pageerror', e => fehler.push(String(e)));
  await p.goto('file://' + W + '/leitprogramme/logarithmen.html');
  await p.waitForTimeout(800);
  const erg = await p.evaluate(({ liste, N }) => {
    const F = new Map(liste);
    const norm = t => t.replace(/^e\|(-?\d+)\/(\d+)$/, (m, a, b) => 'e|' + (+(a / b).toFixed(6)));
    const aus = {};
    document.querySelectorAll('.uebung[data-typ]').forEach(box => {
      const typ = box.dataset.typ, zahl = new Map(), treffer = new Map();
      for (let k = 0; k < N; k++){
        box.querySelector('.ue-neu').click();
        const term = box.__aufgabe.term;
        zahl.set(term, (zahl.get(term) || 0) + 1);
        if (zahl.get(term) > 1) continue;
        if (F.has(norm(term))) treffer.set(term, F.get(norm(term)));
      }
      let max = 0, wer = ''; zahl.forEach((n, t) => { if (n > max){ max = n; wer = t; } });
      aus[typ] = { verschieden: zahl.size, treffer: [...treffer], max, wer };
    });
    const L = window.__lpLog;
    return { aus, probe: [['2|32', L.gesperrt('2|32')], ['P:2:8:2', L.gesperrt('P:2:8:2')], ['Z:10:100:3:/1', L.gesperrt('Z:10:100:3:/1')]] };
  }, { liste: [...fest], N });
  await b.close();
  console.log(`Runde ${++runde}: feste Schlüssel gelesen: ${fest.size}`);
  if (process.argv.includes('--liste')) console.log([...fest.keys()].sort().join('  '));
  schlecht = fehler.length;
  fehler.forEach(f => console.log('JS-Fehler:', f));
  const neu = [];
  for (const typ in erg.aus){
    const a = erg.aus[typ];
    console.log(`${typ.padEnd(22)} ${N} Würfe · ${String(a.verschieden).padStart(5)} verschiedene · häufigste ${(100 * a.max / N).toFixed(2)} % (${a.wer}) · Treffer auf feste Aufgaben: ${a.treffer.length}`);
    a.treffer.slice(0, 40).forEach(t => console.log('     ' + t[0] + '   ≙   ' + t[1]));
    schlecht += a.treffer.length;
    a.treffer.forEach(t => neu.push(t[0]));
    if (a.verschieden < 12){ console.log('     ZU WENIG VERSCHIEDENE AUFGABEN'); schlecht++; }
  }
  if (FUELLEN && neu.length && runde < 8){
    const pfad = W + '/scripts/lp/logarithmen/seite.js';
    let js = fs.readFileSync(pfad, 'utf8');
    const m = js.match(/var SPERRE = \[([^\]]*)\];/);
    const alt = m[1].replace(/\/\*SPERRE\*\//, '').split(',').map(x => x.trim().replace(/^'|'$/g, '')).filter(Boolean);
    const alle = [...new Set([...alt, ...neu])].sort();
    js = js.replace(m[0], 'var SPERRE = [' + alle.map(x => "'" + x + "'").join(', ') + '];');
    fs.writeFileSync(pfad, js);
    execSync('python3 ' + W + '/scripts/lp/logarithmen/seite.py', { stdio: 'inherit' });
    console.log(`→ ${neu.length} Schlüssel eingetragen (SPERRE hat jetzt ${alle.length}), neuer Durchgang`);
    continue;
  }
  for (const [t, ok] of erg.probe) if (!ok){ console.log('Gegenprobe: Die Seite sperrt ' + t + ' nicht.'); schlecht++; }
  break;
}
console.log(schlecht ? `SPERRLISTE UNVOLLSTÄNDIG (${schlecht})` : `SPERRLISTE BESTANDEN (15 Typen × ${N} Würfe, keine feste Aufgabe gewürfelt)`);
process.exit(schlecht ? 1 : 0);
