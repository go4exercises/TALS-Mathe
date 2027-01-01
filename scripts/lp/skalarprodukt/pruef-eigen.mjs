// Prüfung der Sperrliste, die die allgemeinen Werkzeuge nicht leisten (HOWTO-leitprogramme §14/§15):
//
//   node scripts/lp/skalarprodukt/pruef-eigen.mjs [http://localhost:8964]
//
// 20 000 Würfe je Übungstyp über «Neue Zahlen». Verglichen wird NICHT mit den Schlüsseln (die bildet sperre.py,
// und ein falsch gebildeter Schlüssel sperrt nichts), sondern mit FEST unten: einer zweiten, von Hand geschriebenen
// Aufstellung der festen Aufgaben. Jeder Wurf wird an den Feldern von box.__aufgabe gemessen — an dem, was die
// Aufgabe wirklich stellt (Vektorpaar ohne Reihenfolge, Dreieck als Punktmenge, Quader als Kantenmenge).
// Kein Wurf darf eine feste Aufgabe sein; jeder Typ muss mindestens 20 verschiedene Aufgaben hergeben.
// Wer eine feste Aufgabe ändert oder ergänzt (Seite, Leiste, Clip, Gesamttest), trägt sie HIER von Hand nach;
// die Sperrliste selbst entsteht ohne Zutun neu (seite.py ruft sperre.py).
// Gegenprobe: GEGENPROBE=1 node …/pruef-eigen.mjs leert die Liste im Browser — dann müssen Treffer fallen.
// Die Aufgabenleisten löst pruef-sims.mjs (jede Aufgabe mit ihrem Weg). Braucht einen laufenden Server im
// Repo-Root (python3 -m http.server 8964). Exit 1 bei Fehlern.
import { chromium } from 'playwright';

const basis = process.argv[2] || 'http://localhost:8964';

/* ---------- Die festen Aufgaben, von Hand aus den Quellen abgeschrieben (Stand 27.12.2026) ---------- */
const FEST = {
  // Vektorpaare (Skalarprodukt, Winkel, Lage, Projektion, Arbeit mit Komponenten); die Reihenfolge zählt nicht
  paare: [
    // Seite Kapitel 1: Festhalten, Aufgaben 1a–1e, Leiste 1
    [[2, -1, 3], [4, 5, -2]], [[1, 0], [1, 1]], [[1, 1], [0, 2]], [[2, 1], [3, 0]], [[2, 1], [1, 4]],
    [[5, -2], [3, 4]], [[-6, 1], [2, 9]], [[1, -4, 2], [3, 2, 5]], [[2, -3], [3, 6]], [[2, -3], [4, 1]], [[2, -3], [-1, 5]],
    [[1, 3], [5, 2]], [[5, 2], [-1, 4]], [[1, 3], [-1, 4]], [[3, 1], [2, 2]], [[3, 1], [1, 5]], [[3, 1], [3, -1]], [[4, 3], [4, -2]],
    [[3, 2], [4, -1]], [[2, 3], [6, 0]], [[2, 3], [3, 2]], [[2, 3], [0, 4]], [[3, 1], [-3, -1]], [[3, 4], [3, 4]],
    // Kapitel 2: Festhalten, Aufgaben 2b–2d, Leiste 2
    [[5, 0], [3, 4]], [[2, 4], [-2, 1]], [[5, 2], [-2, 6]], [[3, -6], [4, 2]], [[1, -3, 2], [-2, 1, 1]], [[6, 4], [6, -9]],
    [[2, -1, -1], [3, 2, 4]], [[2, 4, -4], [4, 3, 5]], [[4, 0], [3, -3]], [[4, 2], [-4, -2]], [[3, 0], [2, 2]], [[3, 0], [4, 4]], [[4, 0], [2, 5]], [[3, 6], [-2, 1]], [[3, 6], [2, -1]],
    // Kapitel 3: Festhalten, Aufgaben 3a–3d, Leiste 3
    [[5, 1], [2, 4]], [[3, -1], [-2, 4]], [[2, 2, 1], [4, 0, 3]], [[7, 1], [2, 3]], [[2, -5], [-4, 3]], [[1, 2, -2], [6, 3, 2]],
    [[1, 0, 1], [0, 1, 1]], [[2, 1], [3, 1]], [[3, 1], [2, 4]], [[4, -1], [3, 6]], [[4, -1], [1, 2]], [[6, 2], [1, 5]], [[2, 2], [-3, 0]],
    // Kapitel 4: Festhalten, Aufgaben 4a–4c, 4e
    [[2, 4], [5, 0]], [[3, 1], [4, 8]], [[1, -2], [-4, 3]], [[2, 2, 1], [5, 1, 6]], [[12, -5], [6, 8]], [[4, -3], [6, 8]],
    // Kapitel 5: Vektoren der Figuren (Festhalten, 5c, 5d)
    [[5, -1], [3, 4]], [[4, 3, 2], [4, 3, 0]], [[4, 0, 2], [0, 3, 2]], [[6, 2], [-1, 3]], [[5, 5], [-7, 1]], [[-2, -2, -5], [2, -2, -5]], [[2, 2, 5], [4, 0, 0]],
    // Clips
    [[4, 1], [2, 3]], [[4, 1], [-2, 3]], [[4, 1], [-1, 4]], [[4, 1], [4, 1]], [[3, 2], [1, 5]], [[-2, 4], [3, 1]],
    [[3, 1], [1, 2]], [[3, 1], [3, -1]], [[3, 1], [-1, 3]], [[3, 1], [4, 3]], [[4, 1], [-3, 2]], [[3, 1], [2, 3]], [[3, 1], [-3, 1]], [[3, 1], [1, -2]],
    [[6, 0], [-2, 3]], [[5, 2], [1, 4]], [[1, 3], [6, -2]], [[3, 0], [-2, 2]], [[3, 0], [0, 3]], [[3, 0], [-3, 0]],
    [[4, 2], [1, 3]], [[4, 2], [-1, 2]], [[4, 2], [-3, 1]], [[6, 3], [2, 6]], [[4, 0], [2, 2]],
    // Gesamttest G1–G6
    [[3, -4], [-2, 5]], [[3, -4], [6, 1]], [[3, -4], [-8, 4]], [[3, -4], [3, -4]], [[7, -2], [3, 8]], [[2, -3, 1], [4, 2, -2]], [[1, -3, 2], [4, 2, 1]],
    [[5, 0], [-2, 4]], [[2, -1], [-4, 7]], [[2, -1], [2, 4]], [[2, -1], [-6, 3]], [[3, -2, 6], [4, 4, -2]], [[6, 1], [2, 5]], [[-6, -1], [2, 5]],
    [[4, 8, 1], [0, 8, 0]], [[0, -8, 0], [4, 0, 1]],
    // Themenseite 4.3b
    [[4, 3], [5, 0]], [[2, 5], [4, -1]], [[2, 5], [8, -5]], [[4, -1], [8, -5]], [[1, 2, 2], [2, -2, 1]], [[2, 3], [-3, 2]], [[4, 2], [3, 0]],
    [[3, 0], [4, 0]], [[4, 1], [1, 3]], [[-4, -2], [-1, 2]], [[-2, 5], [2, -5]], [[1, 1, 1], [1, 0, 0]],
  ],
  // Parameteraufgabe (a1 | t) senkrecht auf (b1 | b2): [a1, b1, b2]; (t | 4) und (6 | −9) von der Seite ist mit vertauschten
  // Komponenten dieselbe Rechnung
  parameter: [[3, 2, 4], [4, -9, 6]],
  // geometrische Form: zwei Beträge (ohne Reihenfolge) und der Winkel
  geo: [[5, 6, 60], [5, 6, 90], [5, 6, 150], [4, 5, 60], [4, 5, 120], [3, 4, 60], [5, 5, 87]],
  // Arbeit aus Kraft, Weg und Winkel
  arbeit: [[30, 25, 50], [20, 6, 60], [10, 4, 60], [50, 8, 30], [50, 8, 60], [50, 8, 90], [80, 12, 35], [6, 5, 60], [5, 4, 180], [6, 5, 90], [40, 12, 60]],
  // Dreiecke und Figuren: drei Punkte ohne Reihenfolge
  dreiecke: [
    [[1, 2], [6, 1], [4, 6]], [[-2, 1], [2, -3], [1, 6]], [[1, -2], [5, 1], [-2, 2]], [[2, 1], [8, 2], [5, 6]],        // Seite: Festhalten 5, 5a, 5b, 5e
    [[1, 1], [7, 3], [0, 4]], [[1, 1], [7, 3], [6, 6]], [[7, 3], [6, 6], [0, 4]], [[1, 1], [6, 6], [0, 4]],              // 5c
    [[8, 2], [1, 1], [7, 9]], [[1, 3], [5, 1], [8, 7]],                                                                 // Leiste 5
    [[3, 0], [1, 4], [7, 2]], [[1, 1], [5, 1], [3, 3]],                                                                 // Kontrollclip Figuren
    [[-2, 1], [4, 2], [0, 6]],                                                                                          // Gesamttest G5
    [[1, 1], [5, 2], [2, 4]], [[0, 0], [4, 2], [3, 4]],                                                                 // Themenseite
  ],
  // Quader: drei Kantenlängen ohne Reihenfolge (auch die festen Quader von Raumgeometrie: Grundlagen)
  quader: [[4, 3, 2], [4, 3, 1], [4, 3, 5], [4, 3, 6], [4, 8, 1], [4, 4, 5], [6, 3, 2], [7, 4, 2], [5, 4, 7], [8, 5, 4], [8, 7, 6]],
};

const browser = await chromium.launch();
const page = await browser.newPage();
const jsFehler = [];
page.on('pageerror', e => jsFehler.push(e.message));
await page.route('**/vendor/mathjax/**', r => r.abort());
// Gegenprobe: GEGENPROBE=1 leert die Sperrliste der geladenen Seite. Dann MUSS die Prüfung feste Aufgaben finden —
// sonst hätte sie keine Zähne (die Datei auf der Platte bleibt unberührt).
if (process.env.GEGENPROBE) await page.route('**/leitprogramme/skalarprodukt.html', async r => {
  const antwort = await r.fetch();
  await r.fulfill({ response: antwort, body: (await antwort.text()).replace(/var FEST = \[[^\]]*\];/, 'var FEST = [];') });
});
await page.goto(basis + '/leitprogramme/skalarprodukt.html');
await page.waitForTimeout(600);
let fehler = 0;

const N = 20000;
const sperr = await page.evaluate(([N, FEST]) => {
  const s = v => v.join(',');
  const paarName = (a, b) => [s(a), s(b)].sort().join('|');
  const PAARE = new Set(FEST.paare.map(p => paarName(p[0], p[1])));
  const dreiName = P => P.map(s).sort().join('|');
  const DREI = new Set(FEST.dreiecke.map(dreiName));
  const sortiert = l => l.slice().sort((p, q) => p - q).join(',');
  const QUADER = new Set(FEST.quader.map(sortiert));
  const GEO = new Set(FEST.geo.map(g => sortiert([g[0], g[1]]) + ':' + g[2]));
  const ARBEIT = new Set(FEST.arbeit.map(g => g.join(':')));
  const PARAM = new Set(FEST.parameter.map(g => g.join(':')));
  const paar = { fest: A => PAARE.has(paarName(A.a, A.b)), name: A => paarName(A.a, A.b) };
  const nie = name => ({ fest: () => false, name });
  // Je Typ: Ist der Wurf eine feste Aufgabe? Und woran erkennt man zwei Würfe als dieselbe Aufgabe?
  const TYP = {
    'sp2': paar, 'sp3': paar, 'lage': paar, 'winkel2': paar, 'winkel3': paar, 'proj': paar,
    'regel':     nie(A => A.schluessel.join()),            // Rechenregeln mit gewürfelten Zahlen: nichts Festes dieser Bauart
    'ausbetrag': nie(A => [A.m, A.n, A.s].join(':')),      // Winkel aus Beträgen und Skalarprodukt: nichts Festes dieser Bauart
    'geo':       { fest: A => GEO.has(sortiert([A.m, A.n]) + ':' + A.w), name: A => [A.m, A.n, A.w].join(':') },
    'senkrecht': { fest: A => A.art === 't' && PARAM.has([A.a1, A.b[0], A.b[1]].join(':')), name: A => A.art === 'v' ? 'v' + s(A.a) : 't' + [A.a1, s(A.b)].join(':') },
    'arbeit':    { fest: A => A.art === 'w' ? ARBEIT.has([A.F, A.s, A.w].join(':')) : PAARE.has(paarName(A.Fv, A.sv)),
                   name: A => A.art === 'w' ? [A.F, A.s, A.w].join(':') : paarName(A.Fv, A.sv) },
    'eckwinkel':    { fest: A => DREI.has(dreiName(A.P)), name: A => dreiName(A.P) + '@' + A.i },
    'rechtwinklig': { fest: A => DREI.has(dreiName(A.P)), name: A => dreiName(A.P) },
    'raumwinkel':   { fest: A => QUADER.has(sortiert([0, 1, 2].map(i => Math.max(Math.abs(A.u[i]), Math.abs(A.v[i]))))),
                      name: A => A.X + A.Y + A.Z + ':' + s(A.u) + '|' + s(A.v) },
  };
  // «Über Kreuz multipliziert» (a1·b2 + a2·b1) darf in der Ebene nie zufällig das richtige Skalarprodukt geben — sonst
  // verdeckt der Wurf den Fehler. Gilt für alle Typen, die ihr Paar in der Ebene würfeln.
  const KREUZ = { 'sp2': A => [A.a, A.b], 'lage': A => [A.a, A.b], 'winkel2': A => [A.a, A.b], 'arbeit': A => A.art === 'v' ? [A.Fv, A.sv] : null };
  const kreuzGleich = p => p && p[0].length === 2 && p[0][0] * p[1][1] + p[0][1] * p[1][0] === p[0][0] * p[1][0] + p[0][1] * p[1][1];
  const aus = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')) {
    const typ = box.dataset.typ, T = TYP[typ], neu = box.querySelector('.ue-neu'), gesehen = new Map(); let treffer = 0, ohne = 0, kreuz = 0, eben = 0; const beispiele = [];
    if (!T) { aus.push({ typ, unbekannt: true }); continue; }
    for (let i = 0; i < N; i++) {
      neu.click();
      const A = box.__aufgabe, n = String(T.name(A));
      if (!A.schluessel || !A.schluessel.length) ohne++;
      if (KREUZ[typ]) { const p = KREUZ[typ](A); if (p && p[0].length === 2) { eben++; if (kreuzGleich(p)) kreuz++; } }
      gesehen.set(n, (gesehen.get(n) || 0) + 1);
      if (T.fest(A)) { treffer++; const b = n + '  ' + A.schluessel.join(' '); if (beispiele.length < 3 && !beispiele.includes(b)) beispiele.push(b); }
    }
    aus.push({ typ, treffer, ohne, kreuz, eben, pruefeKreuz: !!KREUZ[typ], verschieden: gesehen.size, groesster: Math.max(...gesehen.values()) / N, beispiele });
  }
  const src = [...document.scripts].map(s => s.textContent).find(t => t.includes('var FEST = ['));
  const block = src.slice(src.indexOf('var FEST = ['), src.indexOf('];', src.indexOf('var FEST = [')));
  return { schluessel: (block.match(/'[A-Z]:[^']*'/g) || []).length, aus };
}, [N, FEST]);
console.log(`Sperrliste: ${sperr.schluessel} Schlüssel auf der Seite; ${N} Würfe je Typ gegen ${Object.values(FEST).reduce((s, l) => s + l.length, 0)} von Hand aufgestellte feste Aufgaben`);
if (sperr.schluessel < 50 && !process.env.GEGENPROBE) { console.log('[FEHLER] Die Seite trägt keine Sperrliste (seite.py neu laufen lassen).'); fehler++; }
for (const r of sperr.aus) {
  if (r.unbekannt) { console.log('[FEHLER] ' + r.typ.padEnd(14) + ' Übungstyp ohne Prüfregel in pruef-eigen.mjs'); fehler++; continue; }
  const schlecht = r.treffer > 0 || r.ohne > 0 || r.verschieden < 20;
  console.log((schlecht ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(14) + ` feste Aufgabe gewürfelt ${r.treffer} · ohne Schlüssel ${r.ohne} · verschiedene Aufgaben ${r.verschieden} · häufigste ${(100 * r.groesster).toFixed(1)} %`);
  r.beispiele.forEach(b => console.log('           gewürfelt: ' + b));
  if (schlecht) fehler++;
  if (r.pruefeKreuz) {
    const k = r.kreuz > 0 || r.eben === 0;
    console.log((k ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(14) + ` «über Kreuz» gibt zufällig das richtige Ergebnis: ${r.kreuz} von ${r.eben} Würfen in der Ebene`);
    if (k) fehler++;
  }
}
if (jsFehler.length) { console.log('[FEHLER] JS: ' + jsFehler.join(' | ')); fehler++; }
await browser.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nSPERRLISTE HÄLT.');
process.exit(fehler ? 1 : 0);
