// Weist nach, dass keine Zufallsübung eine feste Aufgabe stellt (HOWTO-leitprogramme §15):
//   node scripts/lp/betrag-polynom-ungleichungen/pruefe_sperre.mjs [Würfe je Typ, Standard 20000] [--liste]
// Braucht den Vorschau-Server auf Port 8957 (python3 -m http.server 8957, vom Repo-Root).
//
// Zwei unabhängige Aufstellungen der festen Aufgaben (Prüfung vom 26.12.2026, M3):
//   A  feste.py — von Hand geführt, liefert die Schlüssel der Sperrliste in seite.js.
//   B  dieses Skript — liest ALLE Gleichungen und Ungleichungen in x maschinell aus den Quellen (Seite ohne den
//      Übungserzeuger, eigene Clips und die zwei Vorwissen-Clips, Themenseite 2.2c, eigener Gesamttest und
//      Bewertungspaket, Gesamttests von Betragsfunktionen, Polynomfunktionen, Gleichungen: Grundlagen und
//      Gleichungen: Typ und Strategie) und rechnet sie zu Funktionen um. Es kennt die Schlüssel nicht.
// Geprüft wird:
//   1. Die Sperrliste in der Seite ist dieselbe wie in feste.py.
//   2. Je Typ N Würfe so, wie die Übung würfelt (neu(), bei gesperrtem Schlüssel neu). Jeder Wurf wird aus seinem
//      Aufgabentext zur Funktion umgerechnet und rechnerisch mit Aufstellung B verglichen: Keiner ist dieselbe
//      Aufgabe — auch nicht als Vielfaches, ausmultipliziert, faktorisiert oder als Kern nach dem Alleinstellen.
//      «Dieselbe Aufgabe» heisst: Die Differenz linke − rechte Seite ist ein Vielfaches der Differenz der festen
//      Aufgabe (bei Ungleichungen mit passendem Relationszeichen); bei linearen Ungleichungen je Seite einzeln
//      (sonst wäre jede Ungleichung mit derselben Lösungsmenge gesperrt).
//   3. Gegenprobe: Ohne Sperre fallen feste Aufgaben (sonst prüfte der Vergleich nichts) — je Typ mindestens eine.
//   4. Sonderwerte: kein «1x», kein «+ -», kein «- -», kein «NaN/undefined».
//   5. Fallunterscheidung: zwei, eine und keine Lösung kommen je etwa gleich oft vor (Prüfung M4).
import { chromium } from 'playwright';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const WURZEL = path.resolve(HIER, '..', '..', '..');
const N = +process.argv.find(a => /^\d+$/.test(a)) || 20000;
const LISTE = process.argv.includes('--liste');

// ───────────────────────────────────────────── Text → Funktion
const XS = [-7.3, -5.1, -3.7, -2.2, -0.9, 0.4, 1.3, 2.6, 3.8, 5.9, 7.7, 9.1];
const REL = '<>=≤≥';
const DREH = { '<': '>', '>': '<', '≤': '≥', '≥': '≤', '=': '=' };
function glaetten(t){
  t = t.replace(/\\\\/g, '\\').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&minus;|−|–/g, '-')
       .replace(/&le;/g, '≤').replace(/&ge;/g, '≥').replace(/&nbsp;|\u00a0|\u202f|\u2009/g, ' ');
  t = t.replace(/\\(leq|le)(?![a-zA-Z])/g, '≤').replace(/\\(geq|ge)(?![a-zA-Z])/g, '≥').replace(/\\lt(?![a-zA-Z])/g, '<').replace(/\\gt(?![a-zA-Z])/g, '>');
  t = t.replace(/\\(cdot|times)(?![a-zA-Z])|·/g, '*').replace(/\\(left|right|displaystyle)(?![a-zA-Z])/g, '').replace(/\\[,;!: ]/g, ' ');
  t = t.replace(/\\[dt]frac/g, '\\frac').replace(/\\f[a-e]\{/g, '{').replace(/\\(mid|quad|qquad)(?![a-zA-Z])/g, ' ; ').replace(/\\[{}]/g, ' ; ').replace(/\\[lr]?vert(?![a-zA-Z])/g, '|');
  t = t.replace(/²/g, '^2').replace(/³/g, '^3').replace(/⁴/g, '^4');
  for (let i = 0; i < 6; i++) t = t.replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, '(($1)/($2))');
  return t.replace(/\{/g, '(').replace(/\}/g, ')');
}
function seite(s){            // eine Seite der Relation → JS-Ausdruck
  let aus = '', offen = false;
  for (const c of s){ if (c === '|'){ aus += offen ? ')' : 'A('; offen = !offen; } else aus += c; }
  if (offen) return null;
  aus = aus.replace(/\s+/g, '').replace(/\^/g, '**');
  aus = aus.replace(/(\d|x|\))(?=x|\(|A)/g, '$1*').replace(/(\d|x|\))(?=x|\(|A)/g, '$1*');
  aus = aus.replace(/(^|[(*\/+\-])-/g, '$1(-1)*').replace(/(^|[(*\/+\-])-/g, '$1(-1)*');
  return aus;
}
function lesen(lauf){         // «…L rel R…» → { rel, L, R, fl, fr, txt } oder null
  let t = lauf.trim().replace(/^[)*\/^.\s=]+/, '').replace(/[(+\-*\/^.\s]+$/, '');
  {                                // Klammern, die nicht zum Ausdruck gehören («\\((x + 4)… », «(a) x² …», «… = 0)»): ohne Partner streichen
    const stapel = [], weg = new Set();
    [...t].forEach((c, i) => { if (c === '(') stapel.push(i); else if (c === ')'){ if (stapel.length) stapel.pop(); else weg.add(i); } });
    stapel.forEach(i => weg.add(i));
    t = [...t].filter((c, i) => !weg.has(i)).join('').trim().replace(/^[)*\/^.\s=]+/, '').replace(/[(+\-*\/^.\s]+$/, '');
  }
  if (/^\(x\)\s*[<>=≤≥]/.test(t)) return null;        // «f(x) = …» ist eine Funktionsgleichung, keine Aufgabe in x
  const rels = [...t].filter(c => REL.includes(c));
  if (rels.length !== 1 || !t.includes('x')) return null;
  const k = t.indexOf(rels[0]), L = t.slice(0, k).trim(), R = t.slice(k + 1).trim();
  if (!L || !R) return null;
  const jl = seite(L), jr = seite(R); if (!jl || !jr) return null;
  let fl, fr;
  try { fl = new Function('x', 'A', 'return ' + jl + ';'); fr = new Function('x', 'A', 'return ' + jr + ';'); fl(1.37, Math.abs); fr(1.37, Math.abs); }
  catch { return null; }
  const l = XS.map(x => fl(x, Math.abs)), r = XS.map(x => fr(x, Math.abs));
  if (![...l, ...r].every(Number.isFinite)) return null;
  const ohneBetrag = (L + '=' + R).replace(/\|[^|]*\|/g, '');
  const art = /\|/.test(L + R) ? (ohneBetrag.includes('x') ? 'betrag-aussen' : 'betrag') : /\/\([^()]*x/.test(jl + jr) || /\/\(\(?[^=]*x/.test(jl + jr) ? 'bruch' : 'poly';
  let grad = -1;
  if (art === 'poly'){        // Grad über Differenzen an ganzzahligen Stellen
    let d = Array.from({ length: 9 }, (_, i) => fl(i, Math.abs) - fr(i, Math.abs));
    for (grad = 0; grad < 8; grad++){ if (d.every(v => Math.abs(v) < 1e-7)){ grad--; break; } d = d.slice(1).map((v, i) => v - d[i]); }
  }
  const gl = rels[0] === '=';
  const fam = art === 'betrag' ? (gl ? 'betrag' : 'betragungl') : art === 'betrag-aussen' ? (gl ? 'fall' : null)
            : art === 'bruch' ? (gl ? null : 'bruch') : grad === 1 ? (gl ? null : 'linungl') : grad >= 2 ? (gl ? 'poly' : 'polyungl') : null;
  if (!fam) return null;
  return { rel: rels[0], l, r, d: l.map((v, i) => v - r[i]), fam, grad, txt: t };
}
function vielfach(a, b){      // a = λ·b? → λ oder null
  let lam = null;
  for (let i = 0; i < a.length; i++) if (Math.abs(b[i]) > 1e-9 && Math.abs(a[i]) > 1e-9){ lam = a[i] / b[i]; break; }
  if (lam === null) return a.every(v => Math.abs(v) < 1e-9) && b.every(v => Math.abs(v) < 1e-9) ? 1 : null;
  return a.every((v, i) => Math.abs(v - lam * b[i]) <= 1e-7 * (1 + Math.abs(v))) ? lam : null;
}
function gleich(w, f, fam){   // Wurf w dieselbe Aufgabe wie feste Aufgabe f?
  if (fam === 'linungl'){
    let a = vielfach(w.l, f.l), b = vielfach(w.r, f.r);
    if (a !== null && b !== null && Math.abs(a - b) < 1e-9 && w.rel === (a > 0 ? f.rel : DREH[f.rel])) return true;
    a = vielfach(w.l, f.r); b = vielfach(w.r, f.l);
    return a !== null && b !== null && Math.abs(a - b) < 1e-9 && w.rel === (a > 0 ? DREH[f.rel] : f.rel);
  }
  const lam = vielfach(w.d, f.d); if (lam === null) return false;
  if (fam === 'betrag' || fam === 'fall' || fam === 'poly' || fam === 'zeichen') return true;
  return w.rel === (lam > 0 ? f.rel : DREH[f.rel]);
}

// ───────────────────────────────────────────── Aufstellung B: maschinell aus den Quellen
const quellen = [];
const lies = (name, datei, f = t => t) => { quellen.push([name, f(fs.readFileSync(path.join(WURZEL, datei), 'utf8'))]); };
lies('Seite', 'leitprogramme/betrag-polynom-ungleichungen.html', t => {
  const a = t.indexOf('var TYPEN = {'), b = t.indexOf('window.__lpTypen');      // ohne den Erzeuger der Zufallsübungen
  if (a < 0 || b < 0) throw new Error('Marken des Übungserzeugers nicht gefunden');
  return t.slice(0, a) + t.slice(b);
});
for (const f of fs.readdirSync(path.join(WURZEL, 'clips')).filter(f => /^s2-2c-lp-.*\.json$/.test(f)).sort()) lies('Clip ' + f.slice(9, -5), 'clips/' + f);
lies('Clip g1-2-betrag (Vorwissen)', 'clips/g1-2-betrag.json');
lies('Clip g2-2a-loesungsmenge-intervall (Vorwissen)', 'clips/g2-2a-loesungsmenge-intervall.json');
lies('Themenseite', 'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html');
lies('Gesamttest', 'downloads/leitprogramme/betrag-polynom-ungleichungen/gesamttest.tex');
lies('Bewertungspaket', 'downloads/leitprogramme/betrag-polynom-ungleichungen/bewertungspaket.tex');
for (const lp of ['betragsfunktionen', 'polynomfunktionen', 'gleichungen-grundlagen', 'gleichungen-strategie'])
  lies('Gesamttest ' + lp, 'downloads/leitprogramme/' + lp + '/gesamttest.tex');
const FEST = {}; let laeufe = 0;
for (const [name, text] of quellen){
  for (const m of glaetten(text).matchAll(/[0-9x.+\-*\/^()| <>=≤≥]{3,}/g)){
    if (!m[0].includes('x') || ![...m[0]].some(c => REL.includes(c))) continue;
    laeufe++;
    const e = lesen(m[0]); if (!e) continue;
    const liste = FEST[e.fam] = FEST[e.fam] || [];
    const schon = liste.find(f => f.rel === e.rel && vielfach(e.l, f.l) === 1 && vielfach(e.r, f.r) === 1);
    if (schon){ if (!schon.wo.includes(name)) schon.wo.push(name); } else liste.push({ ...e, wo: [name] });
  }
}
FEST.zeichen = (FEST.polyungl || []).filter(f => f.grad >= 3);
const anz = Object.fromEntries(Object.entries(FEST).map(([k, v]) => [k, v.length]));
console.log('Aufstellung B (maschinell): ' + laeufe + ' Formeln mit x und Relationszeichen gelesen; feste Aufgaben je Familie: ' + JSON.stringify(anz));
if (LISTE){ for (const [fam, l] of Object.entries(FEST)) for (const f of l) console.log(fam.padEnd(11) + f.txt.padEnd(44) + f.wo.join(', ')); process.exit(0); }

// ───────────────────────────────────────────── Würfe aus der Seite
const liste = execFileSync('python3', [path.join(HIER, 'feste.py'), '--liste'], { encoding: 'utf8' })
  .trim().split('\n').map(z => z.trim().split(/\s+/).pop());
const browser = await chromium.launch();
const page = await browser.newPage();
const fehler = [];
page.on('pageerror', e => fehler.push('JS: ' + e.message));
await page.goto('http://127.0.0.1:8957/leitprogramme/betrag-polynom-ungleichungen.html');
await page.waitForFunction(() => window.__lpTypen && document.querySelector('.uebung .ue-aufgabe')?.textContent);
const erg = await page.evaluate(({ N, liste }) => {
  const T = window.__lpTypen, F = window.__lpFeste, aus = { typen: {}, fehler: [] };
  const soll = Array.from(new Set(liste)).sort(), ist = F.slice().sort();
  if (JSON.stringify(soll) !== JSON.stringify(ist)) aus.fehler.push('Sperrliste der Seite ≠ feste.py (' + ist.length + ' / ' + soll.length + ')');
  const sp = (t, A) => [].concat(t.sperr(A)).map(String);
  const formel = (name, A) => name === 'intervall-betrag' ? '|x - (' + A.m + ')| ≤ ' + A.r : (A.text.match(/\\\((.*?)\\\)/) || [])[1] + (name === 'vz-zeichen' ? ' > 0' : '');
  for (const name of Object.keys(T)){
    const t = T[name]; let gesperrt = 0, sonder = 0; const bsp = [], mit = {}, ohne = {}, anzahlen = {};
    for (let i = 0; i < N; i++){
      let A = t.neu(); const roh = formel(name, A);
      ohne[roh] = (ohne[roh] || 0) + 1;
      if (sp(t, A).some(k => F.includes(k))) gesperrt++;
      for (let v = 0; v < 200 && sp(t, A).some(k => F.includes(k)); v++) A = t.neu();
      if (sp(t, A).some(k => F.includes(k))){ sonder++; if (bsp.length < 3) bsp.push('GESPERRT GESTELLT ' + A.text); }
      const fo = formel(name, A); mit[fo] = (mit[fo] || 0) + 1;
      if (name.indexOf('fall') === 0) anzahlen[A.L.length] = (anzahlen[A.L.length] || 0) + 1;
      const txt = A.text + ' ' + t.loesung(A) + ' ' + (typeof t.muster === 'function' ? t.muster(A) : '');
      if (/(^|[^0-9.])1x|\+ -|- -|\+ \+|NaN|undefined|Infinity|[^0-9]0x|\(x\)/.test(txt)){ sonder++; if (bsp.length < 3) bsp.push('SONDER ' + txt); }
    }
    aus.typen[name] = { gesperrt, sonder, bsp, mit, ohne, anzahlen };
  }
  return aus;
}, { N, liste });
await browser.close();

const FAM = { 'betrag-c': 'betrag', 'betrag-isol': 'betrag', 'fall-pruefen': 'fall', 'fall-loesen': 'fall', 'produktform': 'poly', 'ausklammern': 'poly',
  'anzahl': 'poly', 'lin-ungl': 'linungl', 'betrag-ungl': 'betragungl', 'intervall-betrag': 'betragungl', 'vz-quadr': 'polyungl', 'vz-zeichen': 'zeichen', 'vz-bruch': 'bruch' };
let ok = true;
for (const [n, r] of Object.entries(erg.typen)){
  const fam = FAM[n], fest = FEST[fam] || [];
  const treffer = (zaehl) => { let anz = 0, unles = 0; const bsp = [];
    for (const [fo, k] of Object.entries(zaehl)){
      const w = lesen(glaetten(fo)); if (!w){ unles += k; if (bsp.length < 2) bsp.push('UNLESBAR ' + fo); continue; }
      const f = fest.find(f => gleich(w, f, fam));
      if (f){ anz += k; if (bsp.length < 3) bsp.push(fo + '  =  ' + f.txt + '  [' + f.wo.join(', ') + ']'); }
    }
    return { anz, unles, bsp }; };
  const m = treffer(r.mit), o = treffer(r.ohne);
  const gut = m.anz === 0 && m.unles === 0 && r.sonder === 0 && o.anz > 0; if (!gut) ok = false;
  console.log((gut ? '[OK]     ' : '[FEHLER] ') + n.padEnd(18) + N + ' Würfe · ' + Object.keys(r.mit).length + ' verschiedene · ' + r.gesperrt + ' von der Sperre abgefangen · '
    + m.anz + ' feste Aufgaben gestellt · ohne Sperre wären es ' + o.anz + ' · ' + r.sonder + ' Sonderwerte' + (m.unles ? ' · ' + m.unles + ' unlesbar' : ''));
  for (const b of m.bsp.concat(r.bsp)) console.log('           ' + b);
  if (o.anz === 0) console.log('           Gegenprobe leer: Der Vergleich findet ohne Sperre keine feste Aufgabe — er prüft nichts.');
  if (n.indexOf('fall') === 0){
    const a = r.anzahlen, t = [0, 1, 2].map(k => (100 * (a[k] || 0) / N).toFixed(1) + ' % ' + ['keine', 'eine', 'zwei'][k]);
    const aus = [0, 1, 2].every(k => (a[k] || 0) / N > 0.28 && (a[k] || 0) / N < 0.39); if (!aus) ok = false;
    console.log((aus ? '[OK]     ' : '[FEHLER] ') + n.padEnd(18) + 'Lösungen: ' + t.join(', '));
  }
}
for (const f of erg.fehler.concat(fehler)){ ok = false; console.log('[FEHLER] ' + f); }
console.log(ok ? '\nSPERRLISTE BESTANDEN (' + Object.keys(erg.typen).length + ' Typen × ' + N + ' Würfe, gegen die maschinelle Aufstellung)' : '\nSPERRLISTE: FEHLER');
process.exit(ok ? 0 : 1);
