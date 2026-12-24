// Prüft die Sperrliste der Zufallsübungen gegen ALLE festen Aufgaben des Leitprogramms (HOWTO-leitprogramme §15):
// Vortest, Festhalten, Kapitelaufgaben, Leistenaufgaben der Simulationen (seite.js), die acht Clips samt
// Kontrollfragen (clips/g1-1-lp-*.json) und Gesamttest mit Bewertungspaket (.tex).
//
//   node scripts/lp/arithmetik-grundlagen/pruef-sperre.mjs [würfe=100000] [--roh]
//
// Je Übungstyp wird gewürfelt wie auf der Seite (bis 40 neue Versuche, solange gesperrt); jede Aufgabe wird auf
// eine neutrale Schreibweise gebracht und in allen festen Texten gesucht. Mit --roh wird OHNE Sperre gewürfelt:
// Die Ausgabe ist dann die Liste der Schlüssel, die in SPERRE stehen müssen. Exit 1, wenn trotz Sperre eine feste
// Aufgabe fällt. Startet einen eigenen Server auf einem freien Port; MathJax wird nicht geladen.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';

const WURZEL = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv.find(a => /^\d+$/.test(a)) || 100000), ROH = process.argv.includes('--roh');
const HIER = path.join(WURZEL, 'scripts/lp/arithmetik-grundlagen/');

/* Neutrale Schreibweise: ohne Leerzeichen, Farbmakros und LaTeX-Klammern; Brüche als (Z)/(N); 2·x = 2x. */
function neutral(s){
  s = s.replace(/−/g, '-').replace(/·/g, '*').replace(/²/g, '^2').replace(/³/g, '^3')
       .replace(/\\\\/g, '\\').replace(/\\cdot/g, '*').replace(/\\(left|right|,|;|!|quad|qquad|displaystyle)/g, '')
       .replace(/\\neq/g, '≠').replace(/\\[lg]e\b/g, '≤');
  for (let i = 0, alt = ''; i < 30 && alt !== s; i++){
    alt = s;
    s = s.replace(/\\f[abcd]\{([^{}]*)\}/g, '$1').replace(/\\(?:text|mbox|textbf|emph)\{([^{}]*)\}/g, ' $1 ')
         .replace(/\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)').replace(/\^\{([^{}]*)\}/g, '^$1')
         .replace(/\\sqrt\{([^{}]*)\}/g, '√($1)');
  }
  s = s.replace(/\s+/g, '').replace(/\((\d+|x)\)/g, '$1');
  for (let i = 0, alt = ''; i < 5 && alt !== s; i++){ alt = s; s = s.replace(/(\d|\))\*(?=[x(])/g, '$1'); }
  return s;
}
/* Steht «nadel» als ganzer Term in «heu»? Davor und danach darf nichts stehen, was sie zu einem anderen Term macht. */
function steckt(heu, nadel){
  for (let i = heu.indexOf(nadel); i >= 0; i = heu.indexOf(nadel, i + 1)){
    const v = i ? heu[i - 1] : ' ', n = heu[i + nadel.length] || ' ';
    if (/[0-9x^*.:\/-]/.test(v) && !(v === '-' && false)) continue;
    if (/[0-9x^*(.:\/]/.test(n)) continue;
    return true;
  }
  return false;
}

/* ---- feste Texte sammeln ---- */
const fest = [];
function nimm(quelle, text){ fest.push([quelle, neutral(text)]); }
const seitePy = fs.readFileSync(HIER + 'seite.py', 'utf8');
seitePy.split('\n').forEach((z, i) => { if (/\\\(|\\\[|data-term|data-abc/.test(z)) nimm('seite.py:' + (i + 1), z); });
const seiteJs = fs.readFileSync(HIER + 'seite.js', 'utf8');
seiteJs.split('\n').forEach((z, i) => { if (/\{ (art|text): /.test(z) || /^\s*'[^']+',?\s*(\/\/.*)?$/.test(z) && /PAAR|sim/.test(z)) nimm('seite.js:' + (i + 1), z); });
seiteJs.split('\n').forEach((z, i) => { if (/var PAAR = /.test(z)) nimm('seite.js:' + (i + 1), z.replace(/'/g, ' ')); });
for (const d of fs.readdirSync(path.join(WURZEL, 'clips')).filter(d => /^g1-1-lp-.*\.json$/.test(d))){
  const laufe = (o, wo) => { if (typeof o === 'string') nimm(d + ' ' + wo, o); else if (o && typeof o === 'object') for (const k in o) if (k !== 'sprecher' && k !== 'kurzbeschrieb') laufe(o[k], wo + '/' + k); };
  const dreh = JSON.parse(fs.readFileSync(path.join(WURZEL, 'clips', d), 'utf8'));
  laufe(dreh.szenen, 'szenen'); laufe(dreh.fragen || [], 'fragen');
}
for (const d of ['gesamttest.tex', 'bewertungspaket.tex'])
  fs.readFileSync(path.join(WURZEL, 'downloads/leitprogramme/arithmetik-grundlagen', d), 'utf8').split('\n')
    .forEach((z, i) => { if (z.includes('$') && !z.trim().startsWith('%')) nimm(d + ':' + (i + 1), z.replace(/\$/g, ' ')); });

/* ---- würfeln ---- */
const TYP = { html: 'text/html', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', json: 'application/json', woff2: 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(WURZEL, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(WURZEL) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYP[path.extname(p).slice(1)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(`http://localhost:${server.address().port}/leitprogramme/arithmetik-grundlagen.html`);
await page.waitForTimeout(500);
const wuerfe = await page.evaluate(([N, ROH]) => {
  const aus = {};
  for (const box of document.querySelectorAll('.uebung[data-typ]')){
    const typ = box.dataset.typ, T = box.__typ, G = box.__gesperrt, je = {};
    if (!T || !G) { aus[typ] = null; continue; }
    for (let k = 0; k < N; k++){
      let A = T.neu();
      if (!ROH) for (let v = 0; v < 40 && G(A); v++) A = T.neu();
      const schl = T.schl ? T.schl(A) : '(kein Schlüssel)';
      if (je[schl]) { je[schl][0]++; continue; }
      let nadeln;
      if (typ === 'minus-potenz') nadeln = ['-' + A.a + '^' + A.n, '(-' + A.a + ')^' + A.n];
      else if (typ === 'gesetz') nadeln = [A.formel];
      else if (typ === 'ausmultiplizieren') nadeln = [A.links];
      else if (typ === 'ausklammern') nadeln = [A.g * A.p + 'x' + (A.q < 0 ? '-' : '+') + Math.abs(A.g * A.q), A.g + '*(' + (A.p === 1 ? '' : A.p) + 'x' + (A.q < 0 ? '-' : '+') + Math.abs(A.q) + ')'];
      else nadeln = [A.term];
      je[schl] = [1, nadeln];
    }
    aus[typ] = je;
  }
  return aus;
}, [N, ROH]);
await browser.close(); server.close();

let treffer = 0;
const liste = [];
for (const typ in wuerfe){
  if (!wuerfe[typ]) { console.log(typ + ': Testhaken fehlt'); treffer++; continue; }
  const je = wuerfe[typ]; let t = 0;
  for (const schl in je){
    const [anz, nadeln] = je[schl];
    for (const nd of nadeln){
      const n = neutral(nd), wo = fest.filter(f => steckt(f[1], n)).map(f => f[0]);
      if (wo.length){ t++; liste.push(schl); console.log('  ' + typ + '  ' + schl + '  (' + anz + ' von ' + N + ')  «' + nd + '»  ←  ' + wo.slice(0, 3).join(' · ') + (wo.length > 3 ? ' …' : '')); break; }
    }
  }
  console.log(typ + ': ' + Object.keys(je).length + ' verschiedene Aufgaben in ' + N + ' Würfen, ' + t + ' treffen eine feste Aufgabe');
  treffer += t;
}
console.log(fest.length + ' feste Textstellen durchsucht.');
if (ROH){ console.log('\nSchlüssel für SPERRE:\n' + liste.map(s => "'" + s + "'").join(', ')); process.exit(0); }
console.log(treffer ? 'SPERRLISTE LÜCKENHAFT: ' + treffer + ' feste Aufgabe(n) erreichbar' : 'SPERRLISTE DICHT: keine feste Aufgabe in ' + N + ' Würfen je Typ');
process.exit(treffer ? 1 : 0);
