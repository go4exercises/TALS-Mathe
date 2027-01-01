// Prüfungen, die die allgemeinen Werkzeuge nicht leisten (HOWTO-leitprogramme §14/§15):
//
//   node scripts/lp/funktionen-grundlagen/pruef-eigen.mjs [http://localhost:8946] [Würfe je Typ]
//
// 1. Aufgabenleisten: Jede Aufgabe jeder Simulation wird mit ihren Zielwerten gelöst (ZIELE unten) — das ✓ muss
//    erscheinen, und beim Erscheinen der Aufgabe darf es nicht dastehen (Wechsel aus dem Endzustand der Aufgabe davor).
// 2. Sperrliste: 20 000 Würfe je Übungstyp über «Neue Zahlen», also auf dem Weg der Seite. Geprüft wird NICHT gegen
//    die Liste FEST der Seite, sondern
//      a) gegen GESTELLT unten — eine zweite, von Hand nach den Quellen geführte Aufstellung aller festen Aufgaben
//         (Seite, zehn Clips, Leistenziele, Gesamttest, Themenseite g3-1 samt ihren Clips) als mathematische Objekte. Verglichen wird, was
//         der Wurf IST (aus seinen rohen Feldern a, u, v, p, q, m, b … hier neu ausgerechnet), nicht sein Schlüssel:
//         Funktion ausmultipliziert; quadratische Gleichung auf «x² + p·x + q = 0» gebracht.
//      b) gegen die Texte: Jeder Term, der im Aufgabentext eines Wurfs steht, wird wörtlich in der gebauten Seite
//         (ohne Skripte), der Themenseite, den Drehbüchern clips/g3-1-*.json und den beiden .tex gesucht.
//    Dazu: jeder Wurf trägt einen Schlüssel; je Typ mindestens 20 verschiedene Aufgaben; nie zweimal dieselbe in Folge.
// Braucht einen laufenden Server im Repo-Root (python3 -m http.server 8946). Exit 1 bei Fehlern.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const basis = (process.argv[2] || '').startsWith('http') ? process.argv[2] : 'http://localhost:8946';
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);
const ZIELE = {
  sim1: [{ k: 3, x: -1 }, { k: 1, x: 3 }, { k: 1, x: -4 }, { k: 2, x: 0 }, { k: 3, x: -2 }, { k: 4, x: -5 }],
  sim2: [{ start: -1, step: 2 }, { fn: 1, start: -2, step: 0.5 }, { fn: 1, start: 1, step: 1 }, { fn: 3, step: 2 },
         { fn: 2, start: -4, step: 2, kurve: false }, { step: 1, kurve: true }],
  sim3: [{ a: -2, b: 2 }, { a: 0, b: 2 }, { a: -2, b: 1 }, { a: -1, b: 3 }, { a: -2, b: -1 }],
  sim4: [{ c: 3 }, { c: 0 }, { c: 4 }, { c: 2.5 }, { c: 4.5 }, { c: 5.5 }],
  sim5: [{ m: 0, b: 2 }, { m: 0, b: 4 }, { m: 3, b: 0 }, { m: 2, b: -1 }, { m: 1, b: -2 }, { m: 3, b: -2 }],
};

/* ---------- GESTELLT: alle festen Aufgaben, nach Quelle. Funktionen als [a, b, c] für a·x² + b·x + c
   (a = 0: Gerade); Gleichungen roh als [linke Seite, rechte Seite]; Geradenpaare als [[m, b], [m, b]]. ---------- */
const GESTELLT = {
  funktionen: [
    // Clip «zuordnung» und Kontrolle
    [1, 0, -5], [0, 0.5, -1], [1, 3, 0],
    // Clip «darstellungen» und Kontrolle
    [0, -2, 16], [1, 0, 0], [0, 1, 1], [0, 3, 5], [0, 2, 1],
    // Clip «definitionsmenge» und Kontrolle
    [0.5, 0, -1], [-1, 2, 2], [0, 2, 0],
    // Clip «gleichung-sehen» und Kontrolle
    [1, -2, -3], [0.5, -1, -4], [-1, 4, 0], [0, 3, -6], [1, -2, -8],
    // Clip «schnittpunkte» und Kontrolle
    [0, -4, 60], [0, 6, 10], [0, 1, 2], [0, 0.5, 1], [0, -1, 4], [0, 2, -2], [0, -1, 10], [1, 0, -4], [0, 2, -1], [0, -1, 6], [0, 1, 30], [0, 4, 0],
    // Rechnerclip g3-1-ti30x-wertetabelle
    [1, -4, 3], [0, 2, -1],
    // Simulationen 1 bis 5 (Kurven, Funktionen A–C, Leistenziele)
    [0.5, 0, -3], [0, -0.5, 3], [1, -2, -1], [1, 0, -2], [-0.5, -1, 4], [0, 0, 4], [0, 3, 0], [0, 3, -2],
    // Seite: Vorwissen, Festhalten, Aufgaben der Kapitel 1 bis 5
    [3, -2, 0], [1, -5, 6], [1, 0, -16], [1, -4, 1], [-0.5, 0, 2], [0.5, -2, 0], [1, 0, 3], [1, 0, 1], [-1, 0, 4], [1, -2, -2],
    [1, 0, -9], [1, 1, -6], [1, 0, -7], [1, 3, -10], [1, 0, -3], [1, 0, 2],
    [0, -0.5, 1], [0, 15, 120], [0, -3, 1800], [0, -2, 7], [0, 3, -5], [0, -1, 7], [0, -2, 0], [0, 0.1, 15], [0, 0.25, 0], [0, 5, -8], [0, 2, 7],
    // Gesamttest
    [2, -3, -4], [0, 4, 20], [1, 0, -6], [0.5, 4, 6], [1, -2, 0], [0, 1, 4], [0, 25, 50], [0, -50, 350],
    // Themenseite g3-1: Beispiele, Animationen, Mini-Checks, Aufgaben A1 bis A7, Clips der Seite (Stand 01.01.2027)
    [0, 3, 0], [5, 0, 0], [1, 0, 0], [0, 2, 1], [0, 3, -1], [0, 2, -6], [1, 0, -4], [0, 2, -4], [1, -2, -1], [0, -1, 5], [0, 1, 1], [1, 0, -1],
    [0, 2, -1], [0, 1, 6], [1, -1, -2], [1, -1, -6], [1, -4, 3],
    [0, -3, 5], [1, 0, -7], [0, -2, 8], [0, 1, 2], [0, -8, 200], [0, 5, 10], [0, 2, 25],
  ],
  gleichungen: [   // [links, rechts], je [a, b, c]
    [[1, -2, -3], [0, 0, 5]], [[1, 0, 0], [0, 2, 3]], [[1, 0, 0], [0, 2, 8]],                 // Clip 4 und Kontrolle
    [[-1, 4, 0], [0, 0, 3]], [[-1, 4, 0], [0, 0, 5]],
    [[1, 0, 0], [0, 1, 2]], [[1, 0, -4], [0, 2, -1]],                                         // Clip 5 und Kontrolle
    [[-0.5, -1, 4], [0, 0, 3]], [[-0.5, -1, 4], [0, 0, 0]], [[-0.5, -1, 4], [0, 0, 4]],       // Simulation 4, Leiste
    [[-0.5, -1, 4], [0, 0, 2.5]], [[-0.5, -1, 4], [0, 0, 4.5]], [[-0.5, -1, 4], [0, 0, 5.5]],
    [[1, 0, 0], [0, 0, 2]], [[1, 0, 0], [0, 0, 4]], [[1, 0, 0], [0, 3, 0]], [[1, 0, 0], [0, 2, -1]],   // Simulation 5, Leiste
    [[1, 0, 0], [0, 1, -2]], [[1, 0, 0], [0, 3, -2]],
    [[1, 3, 0], [0, 0, 10]], [[1, -4, 3], [0, 0, 3]], [[1, -4, 3], [0, 0, -1]], [[1, -4, 3], [0, 0, -2]],   // Festhalten 4, Aufgabe 4b
    [[1, 1, 0], [0, 0, 6]], [[1, 0, -3], [0, -2, 0]], [[1, 0, 2], [0, 2, 1]],                 // Aufgaben 4c, 5b, 5d
    [[0.5, 4, 6], [0, 0, 6]], [[0.5, 4, 6], [0, 0, -2]], [[1, -2, 0], [0, 1, 4]],             // Gesamttest G5, G6
    [[1, 0, -4], [0, 0, 5]], [[1, 0, -4], [0, 0, -4]], [[1, 0, -4], [0, 0, -5]], [[1, 0, -1], [0, 1, 1]], [[1, 0, 0], [0, 1, 6]],   // Themenseite
  ],
  paare: [
    [[-4, 60], [6, 10]], [[0.5, 1], [-1, 4]], [[2, -2], [-1, 10]], [[1, 30], [4, 0]],        // Clips
    [[3, -5], [-1, 7]], [[0.1, 15], [0.25, 0]], [[5, -8], [2, 7]],                            // Aufgaben 5a, 5c, 5d-Umfeld
    [[25, 50], [-50, 350]],                                                                   // Gesamttest G7
    [[2, -4], [-1, 5]], [[1, 2], [-2, 8]], [[5, 10], [2, 25]], [[2, -1], [-1, 5]],            // Themenseite: Beispiel 1, A5, A7, Clip
  ],
  defmengen: [['wurzel', -2], ['bruch', 1], ['bruch', -2], ['wurzel', 3], ['bruch', 4], ['wurzel', -1], ['bruchwurzel', 5], ['bruch', 3], ['wurzelminus', 4],
    ['bruch', 0], ['wurzel', 0], ['bruch', 2], ['wurzel', -5], ['bruchwurzel', 0]],            // Themenseite: Theorie, Mini-Check, A2
  tabellen: [[[1, 2, 2, 3], [4, 5, 7, 8]], [[-2, -1, 1, 2], [4, 1, 1, 4]], [[1, 2, 3, 4], [2, 2, 2, 2]], [[0, 1, 1, 4], [0, 1, -1, 2]],
             [[-1, 0, 1, 2], [3, 0, 3, 12]], [[-1, 0, 2, 3], [6, 2, 2, 6]],
             [[0, 1, 2, 3], [0, 5, 20, 45]], [[0, 1, 2, 3], [0, 1, 4, 9]]],                   // Themenseite
  quadrate: [[1, 2], [2, 3], [1, 3]],
};
const rund = n => { const r = Math.round(n * 10000) / 10000; return Object.is(r, -0) ? 0 : r; };
const fKey = f => f.map(rund).join(',');
// Gleichung links = rechts → x² + p·x + q = 0 (quadratisch) bzw. unverändert als Paar (linear: nicht verglichen)
const gKey = (l, r) => { const d = l.map((v, i) => v - r[i]); return d[0] === 0 ? null : rund(d[1] / d[0]) + ',' + rund(d[2] / d[0]); };
const pKey = (g, h) => [fKey([0, ...g]), fKey([0, ...h])].sort().join('|');
const SOLL = {
  f: new Set(GESTELLT.funktionen.map(fKey)),
  g: new Set([...GESTELLT.gleichungen.map(([l, r]) => gKey(l, r)), ...GESTELLT.funktionen.filter(f => f[0] !== 0).map(f => gKey(f, [0, 0, 0]))]),
  p: new Set(GESTELLT.paare.map(([g, h]) => pKey(g, h))),
  d: new Set(GESTELLT.defmengen.map(d => d.join(','))),
  t: new Set(GESTELLT.tabellen.map(([x, y]) => x.join(',') + '|' + y.join(','))),
  a: new Set(GESTELLT.quadrate.map(q => q.join(','))),
};
/* Was ist der Wurf? Aus den rohen Feldern, ohne A.schluessel. → Liste von Treffern in GESTELLT */
function treffer(typ, A) {
  const aus = [], F = f => { if (SOLL.f.has(fKey(f))) aus.push('Funktion ' + fKey(f)); },
    G = (l, r) => { const k = gKey(l, r); if (k !== null && SOLL.g.has(k)) aus.push('Gleichung x²+px+q=0 mit p,q = ' + k); },
    P = (g, h) => { if (SOLL.p.has(pKey(g, h))) aus.push('Geradenpaar ' + pKey(g, h)); };
  const scheitel = () => [A.a, -2 * A.a * A.u, A.a * A.u * A.u + A.v];
  if (typ === 'wert-einsetzen') F([A.a, A.b, A.c]);
  else if (typ === 'tabelle-funktion') { if (SOLL.t.has(A.xs.join(',') + '|' + A.ys.join(','))) aus.push('Tabelle'); }
  else if (typ === 'graf-wert') F(scheitel());
  else if (typ === 'text-term' || typ === 'stelle-zu-wert') F([0, A.m, A.b]);
  else if (typ === 'aenderung') { if (A.quadrat) { if (SOLL.a.has(A.s1 + ',' + A.s2)) aus.push('Quadrat ' + A.s1 + '→' + A.s2); } else F([0, A.m, A.b]); }
  else if (typ === 'def-menge') { if (SOLL.d.has(A.form + ',' + A.p)) aus.push('Definitionsmenge ' + A.form + ',' + A.p); }
  else if (typ === 'werte-menge') F([A.s, 0, A.c]);
  else if (typ === 'achsenschnitte') { const f = [A.a, -A.a * (A.p + A.q), A.a * A.p * A.q]; F(f); G(f, [0, 0, 0]); }
  else if (typ === 'anzahl-loesungen') { F(scheitel()); G(scheitel(), [0, 0, A.c]); }
  else if (typ === 'schnitt-geraden') { P([A.m1, A.b1], [A.m2, A.b2]); F([0, A.m1, A.b1]); F([0, A.m2, A.b2]); }
  else if (typ === 'schnitt-parabel') G([1, 0, 0], [0, A.m, A.q]);
  else if (typ === 'tarif') P([A.pA, A.gA], [A.pB, A.gB]);
  else aus.push('Typ ' + typ + ' kennt pruef-eigen.mjs nicht');
  return aus;
}

/* ---------- Feste Texte für die wörtliche Suche ---------- */
function norm(s) {
  s = s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ');
  s = s.replace(/[−–]/g, '-').replace(/·/g, '*').replace(/\\cdot/g, '*').replace(/²/g, '^2');
  s = s.replace(/(\d)\s*\*\s*(?=[a-z])/g, '$1');                         // «2 · x» der Themenseite = «2x»
  s = s.replace(/\\(left|right|displaystyle|quad|qquad)\b/g, '').replace(/\\[,;!]/g, '');
  let alt;
  do { alt = s; s = s.replace(/\\(f[a-e]|textcolor\{[^{}]*\}|phantom)\s*\{([^{}]*)\}/g, '$2'); } while (s !== alt);
  do { alt = s; s = s.replace(/\\[td]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, '$1/$2'); } while (s !== alt);
  return s.replace(/[\s{}]/g, '');
}
function festeTexte() {
  const teile = [];
  for (const [name, datei] of [['Seite', 'leitprogramme/funktionen-grundlagen.html'], ['Themenseite', 'grundlagen/g3-1-grundlagen.html']])
    fs.readFileSync(path.join(WURZEL, datei), 'utf8')
    .replace(/<script[\s\S]*?<\/script>/g, '\n').replace(/<style[\s\S]*?<\/style>/g, '\n').replace(/<!--[\s\S]*?-->/g, '\n')
    .split(/<\/?(?:p|li|div|tr|td|th|section|details|summary|h\d|figure|figcaption|button|table|ul|ol|span)\b[^>]*>/).forEach(t => teile.push([name, t]));
  const sammeln = (q, o) => { if (typeof o === 'string') teile.push([q, o]); else if (o && typeof o === 'object') Object.values(o).forEach(v => sammeln(q, v)); };
  fs.readdirSync(path.join(WURZEL, 'clips')).filter(f => /^g3-1-.*\.json$/.test(f))
    .forEach(f => sammeln('Clip ' + f.replace(/^g3-1-(lp-)?|\.json$/g, ''), JSON.parse(fs.readFileSync(path.join(WURZEL, 'clips', f), 'utf8'))));
  for (const f of ['gesamttest.tex', 'bewertungspaket.tex'])
    fs.readFileSync(path.join(WURZEL, 'downloads/leitprogramme/funktionen-grundlagen', f), 'utf8').split('\n').filter(z => !/^\s*%/.test(z)).forEach(t => teile.push([f, t]));
  return teile.map(([q, t]) => [q, norm(t)]).filter(([, t]) => t.length > 3);
}
/* Terme im Aufgabentext eines Wurfs: jedes \(…\), ohne «f(x) =» davor, mit Variable und mindestens fünf Zeichen. */
function terme(text) {
  const aus = [];
  for (const m of text.matchAll(/\\\(([\s\S]*?)\\\)/g)) {
    let t = norm(m[1]).replace(/^[A-Za-z](\([a-z]\))?=/, '');
    for (const teil of t.split('=')) if (teil.length >= 5 && /[xt]/.test(teil) && /\d/.test(teil)) aus.push(teil);
  }
  return aus;
}
function steht(s, t) {
  for (let i = s.indexOf(t); i >= 0; i = s.indexOf(t, i + 1)) {
    const v = s[i - 1] || '', n = s[i + t.length] || '';
    if (/[\dA-Za-z^+\-*\/.(\\]/.test(v) || /[\dA-Za-z^+\-*\/.]/.test(n)) continue;
    return true;
  }
  return false;
}
const TEXTE = festeTexte();
const imText = t => { for (const [q, s] of TEXTE) if (steht(s, t)) return q; return null; };

const browser = await chromium.launch();
const page = await browser.newPage();
const jsFehler = [];
page.on('pageerror', e => jsFehler.push(e.message));
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(basis + '/leitprogramme/funktionen-grundlagen.html');
await page.waitForTimeout(600);
let fehler = 0;

for (const [id, ziele] of Object.entries(ZIELE)) {
  const r = await page.evaluate(([id, ziele]) => {
    const fig = document.getElementById(id), L = fig.querySelector('.leiste'), aus = [];
    const ok = () => (L.querySelector('.ls-ok').textContent || '').includes('✓');
    const setze = z => {
      for (const [k, v] of Object.entries(z)) {
        if (k === 'kurve') { const c = fig.querySelector('.hilfs-schalter input'); if (c.checked !== v) { c.checked = v; c.dispatchEvent(new Event('change', { bubbles: true })); } continue; }
        const inp = fig.querySelector('input[data-p="' + k + '"]');
        inp.value = v; inp.dispatchEvent(new Event('input', { bubbles: true }));
      }
    };
    ziele.forEach((z, i) => {
      const text = L.querySelector('.ls-text').textContent.slice(0, 60);
      if (ok()) aus.push(`Aufgabe ${i + 1} schon gelöst beim Erscheinen: ${text}`);
      setze(z);
      if (!ok()) aus.push(`Aufgabe ${i + 1} mit ${JSON.stringify(z)} nicht gelöst: ${text}`);
      L.querySelector('.ls-weiter').click();
    });
    if (!/Alle \d+ Aufgaben gelöst/.test(L.querySelector('.ls-text').textContent)) aus.push('Schluss: ' + L.querySelector('.ls-text').textContent);
    return aus;
  }, [id, ziele]);
  console.log((r.length ? '[FEHLER] ' : '[OK]     ') + id + ' · ' + ziele.length + ' Aufgaben mit Zielwerten gelöst');
  r.forEach(m => console.log('           ' + m));
  fehler += r.length;
}

const wuerfe = await page.evaluate((N) => {
  const aus = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')) {
    const neu = box.querySelector('.ue-neu'), m = {}; let ohne = 0, doppelt = 0, vor = null;
    for (let i = 0; i < N; i++) {
      neu.click();
      const A = box.__aufgabe, k = A.schluessel, roh = {};
      if (!k || !k.length) ohne++;
      // «dieselbe Aufgabe» = alle rohen Felder gleich (bei Graphaufgaben steht die Funktion nicht im Text)
      for (const [f, v] of Object.entries(A)) if (typeof v !== 'function' && f !== 'O' && f !== 'K') roh[f] = v;
      const sig = JSON.stringify(roh);
      if (sig === vor) doppelt++;
      vor = sig;
      if (m[sig]) m[sig].n++; else m[sig] = { n: 1, A: roh };
    }
    aus.push({ typ: box.dataset.typ, ohne, doppelt, m });
  }
  return aus;
}, N);
console.log(`\nSperrliste: ${N} Würfe je Typ gegen GESTELLT (${SOLL.f.size} Funktionen, ${SOLL.g.size} Gleichungen, ${SOLL.p.size} Paare, `
  + `${SOLL.d.size} Definitionsmengen, ${SOLL.t.size} Tabellen, ${SOLL.a.size} Quadrate) und gegen ${TEXTE.length} feste Textstücke`);
for (const r of wuerfe) {
  const lecks = [], cache = {};
  let top = 0;
  for (const e of Object.values(r.m)) {
    const text = e.A.text;
    top = Math.max(top, e.n);
    const t = treffer(r.typ, e.A);
    for (const term of terme(text)) { if (!(term in cache)) cache[term] = imText(term); if (cache[term]) t.push('Term «' + term + '» steht in: ' + cache[term]); }
    if (t.length) lecks.push(`${e.n}× ${JSON.stringify(e.A.schluessel)} — ${t.join('; ')}`);
  }
  const verschieden = Object.keys(r.m).length;
  const schlecht = lecks.length > 0 || r.ohne > 0 || r.doppelt > 0 || verschieden < 20;
  console.log((schlecht ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(20) + ` feste Aufgaben getroffen ${lecks.length} · ohne Schlüssel ${r.ohne} · gleiche in Folge ${r.doppelt}`
    + ` · verschiedene Aufgaben ${verschieden} · häufigste ${(100 * top / N).toFixed(2)} %`);
  lecks.slice(0, 10).forEach(z => console.log('           ' + z));
  if (lecks.length > 10) console.log('           … und ' + (lecks.length - 10) + ' weitere');
  if (schlecht) fehler++;
}
if (jsFehler.length) { console.log('[FEHLER] JS: ' + jsFehler.join(' | ')); fehler++; }
await browser.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nLEISTEN LÖSBAR, SPERRLISTE HÄLT.');
process.exit(fehler ? 1 : 0);
