// Zwei Prüfungen, die die allgemeinen Werkzeuge nicht leisten (HOWTO-leitprogramme §14/§15):
//
//   node scripts/lp/funktionen-transformationen/pruef-eigen.mjs [http://localhost:8958]
//
// 1. Aufgabenleisten: Jede Aufgabe jeder Simulation wird mit ihren Zielwerten gelöst
//    (ZIELE unten) — das ✓ muss erscheinen, und vorher darf es nicht dastehen.
// 2. Sperrliste: 20 000 Würfe je Übungstyp über «Neue Zahlen». Verglichen wird NICHT mit den Schlüsseln
//    (die bildet sperre.py, und ein falsch gebildeter Schlüssel sperrt nichts), sondern mit FEST unten: einer
//    zweiten, von Hand geschriebenen Aufstellung der festen Aufgaben als Aufgabenbeschreibung. Jeder Wurf wird
//    an den Feldern von box.__aufgabe gemessen — an dem, was die Aufgabe wirklich stellt (Kurven werden an
//    Stützstellen verglichen, nicht an a, u, v: 2·2^x und 2^(x+1) sind dieselbe Kurve).
//    Kein Wurf darf eine feste Aufgabe sein; jeder Typ muss mindestens 20 verschiedene Aufgaben hergeben.
//    Wer eine feste Aufgabe ändert oder ergänzt (Seite, Leiste, Clip, Gesamttest), trägt sie HIER von Hand nach;
//    die Sperrliste selbst entsteht ohne Zutun neu (seite.py ruft sperre.py).
//    Gegenprobe: GEGENPROBE=1 node …/pruef-eigen.mjs leert die Liste im Browser — dann müssen Treffer fallen.
// Braucht einen laufenden Server im Repo-Root (python3 -m http.server 8958). Exit 1 bei Fehlern.
import { chromium } from 'playwright';

const basis = process.argv[2] || 'http://localhost:8958';
const ZIELE = {
  // Simulation 1: Kurve 1 bis 8 = x, x², x³, √x, 1/x, 2ˣ, log₂ x, sin x
  sim1: [{ k: 2, x: 3 }, { k: 5, x: -4 }, { k: 4, x: -1 }, { k: 6, x: 2 }, { k: 2, x: 2 }, { k: 5, x: 0 }, { k: 6, x: -2 }],
  // Simulation 2: Kurve 1 bis 5 = x², √x, 1/x, 2ˣ, x³
  sim2: [{ u: 1, v: 1, k: 2 }, { k: 1, u: 2, v: -3 }, { k: 2, u: -2, v: 3 }, { k: 3, u: 1, v: -2 }, { k: 4, u: 2, v: 3 }, { k: 5, u: -1, v: -2 },
         { k: 2, u: 5, v: -2 }, { k: 3, u: -3, v: 3 }],
  // a ist der Index in [-3, -2, -1, -0.5, 0.5, 1, 2, 3]; sp = Schalter «an der y-Achse spiegeln»
  sim3: [{ a: 6, sp: true }, { k: 2, a: 1 }, { k: 3, a: 1, u: -1, v: 1 }, { k: 4, a: 2, v: 4 }, { k: 2, sp: true, u: -2 }, { k: 2, a: 5, sp: true, u: 3 },
         { k: 1, a: 3, u: 2, v: 3 }, { k: 4, sp: true }],
  sim4: [{ a: -2, b: 2 }, { p: 1, a: -3, b: 2 }, { p: 1, a: 3, b: 5 }, { p: 2, a: 0, b: 4 }, { p: 3, a: 1.5, b: 2 }, { p: 2, a: 4, b: 6 }],
  // i ist die Reglerstufe; eine Liste heisst: nacheinander einstellen
  sim5: [[{ i: 0 }, { i: 24 }], { s: 1, i: 12 }, { s: 1, i: 4 }, { s: 2, i: 15 }, { s: 3, i: 8 }, { s: 3, i: 2 }],
};

const browser = await chromium.launch();
const page = await browser.newPage();
const jsFehler = [];
page.on('pageerror', e => jsFehler.push(e.message));
await page.route('**/vendor/mathjax/**', r => r.abort());
// Gegenprobe: GEGENPROBE=1 leert die Sperrliste der geladenen Seite. Dann MUSS Teil 2 feste Aufgaben finden —
// sonst hätte die Prüfung keine Zähne (die Datei auf der Platte bleibt unberührt).
if (process.env.GEGENPROBE) await page.route('**/leitprogramme/funktionen-transformationen.html', async r => {
  const antwort = await r.fetch();
  await r.fulfill({ response: antwort, body: (await antwort.text()).replace(/var FEST = \[[^\]]*\];/, 'var FEST = [];') });
});
await page.goto(basis + '/leitprogramme/funktionen-transformationen.html');
await page.waitForTimeout(600);
let fehler = 0;

for (const [id, ziele] of Object.entries(ZIELE)) {
  const r = await page.evaluate(([id, ziele]) => {
    const fig = document.getElementById(id), L = fig.querySelector('.leiste'), aus = [];
    const ok = () => (L.querySelector('.ls-ok').textContent || '').includes('✓');
    const setze = z => {
      for (const [k, v] of Object.entries(z)) {
        if (k === 'sp') { const c = fig.querySelector('.sim-schalter input'); if (c.checked !== v) { c.checked = v; c.dispatchEvent(new Event('change', { bubbles: true })); } continue; }
        const inp = fig.querySelector('input[data-p="' + k + '"]');
        inp.value = v; inp.dispatchEvent(new Event('input', { bubbles: true }));
      }
    };
    ziele.forEach((z, i) => {
      const text = L.querySelector('.ls-text').textContent.slice(0, 60);
      if (ok()) aus.push(`Aufgabe ${i + 1} schon gelöst beim Erscheinen: ${text}`);
      (Array.isArray(z) ? z : [z]).forEach(setze);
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

/* ---------- Die festen Aufgaben, von Hand aus den Quellen abgeschrieben (Stand 26.12.2026) ---------- */
const FEST = {
  // y = a·f(x − u) + v: [typ, a, u, v]
  kurven: [
    // Seite, Kapitel 2: Festhalten, Aufgaben 2a–2d
    ['wurzel', 1, 3, 1], ['wurzel', 1, -3, 0], ['kub', 1, 4, 1], ['exp', 1, -3, 0], ['hyp', 1, 0, -2], ['wurzel', 1, 1, -2], ['hyp', 1, 2, 1], ['log', 1, -4, -1],
    // Seite, Kapitel 3: Festhalten, Aufgaben 3a–3e
    ['wurzel', 2, 1, -3], ['wurzel', 1, 2, 0], ['wurzel', -1, 0, 0], ['wurzel', -2, -1, 3], ['hyp', 3, 1, -2], ['exp', 2, 0, -3], ['exp', -1, 0, 0], ['wurzel', 3, 0, 2],
    // Vortest 0c
    ['quad', 1, 3, -4],
    // Leiste 2 (Aufgaben 2 bis 8) und Leiste 3 (Aufgaben 2, 3, 4, 7), Simulation 4 Paar B
    ['quad', 1, 2, -3], ['wurzel', 1, -2, 3], ['hyp', 1, 1, -2], ['exp', 1, 2, 3], ['kub', 1, -1, -2], ['wurzel', 1, 5, -2], ['hyp', 1, -3, 3],
    ['wurzel', -2, 0, 0], ['hyp', -2, -1, 1], ['exp', -1, 0, 4], ['quad', -0.5, 2, 3], ['wurzel', 2, 0, 0],
    // Clips Kapitel 2: Einführung, Kontrollfragen (samt Antwortangeboten)
    ['wurzel', 1, 0, 2], ['wurzel', 1, 3, 0], ['kub', 1, 2, 1], ['hyp', 1, 2, -1],
    ['wurzel', 1, -3, 1], ['exp', 1, 1, -2], ['wurzel', 1, 2, -1], ['log', 1, 3, 1], ['hyp', 1, -1, 2], ['hyp', 1, -2, -1], ['hyp', 1, 1, 2],
    // Clips Kapitel 3
    ['hyp', 2, 1, -1], ['wurzel', 3, -2, -1], ['quad', 2, 1, -2], ['hyp', -2, 0, 1], ['wurzel', -1, 0, 2], ['wurzel', 1, 0, -2],
    // Gesamttest G2, G3 (richtige Gleichung und Noahs falsche)
    ['wurzel', -1, 2, 3], ['hyp', -4, -1, 2], ['hyp', 4, 1, 2],
    // Themenseite 3.1
    ['wurzel', -1, -2, 1], ['hyp', 1, 2, -3], ['exp', 1, 1, 0], ['quad', 1, -4, -1], ['quad', 1, 1, -4], ['quad', 1, 2, 5], ['quad', 2, 3, -5],
  ],
  // Wert einer Grundfunktion: [typ, x]
  werte: [
    ['exp', -3], ['wurzel', 0.09], ['log', 0.0625], ['hyp', -0.2],          // Aufgabe 1a
    ['quad', -1], ['exp', -1], ['exp', 3], ['exp', 2],                        // Stolperstein Kapitel 1, Lösungen 1c und 4c
    ['hyp', -4], ['exp', 2], ['quad', 2], ['exp', -2],                        // Leiste 1 (Aufgaben 2, 4, 5, 7)
    ['wurzel', 4], ['wurzel', 9], ['kub', -2], ['kub', -1],                   // Clips Kapitel 1, Vortest 0a
  ],
  // Steckbrief: Grundfunktion und gefragte Eigenschaften
  steckbrief: [
    { fn: 'exp2', e: ['n'] }, { fn: 'log2', e: ['n', 'd'] },                  // Aufgabe 1d, Kontrollfrage 3
    { fn: 'hyp', e: ['as', 'd'] },                                            // Kontrollfrage 4, Gesamttest G1 (b), (c)
  ],
  // zwei Parabeln: [[1, b1, c1], [-1, b2, c2]]
  parabeln: [
    [[1, 0, -1], [-1, 4, -1]],                                                // Kontrollclip Kapitel 4, Frage 2
    [[1, -2, -1], [-1, 4, 7]],                                                // Gesamttest G4
  ],
  // Parabel gegen Gerade: [[s, b, C], [m, q]]
  quadLin: [
    [[1, 0, -3], [1, -1]],                                                    // Festhalten Kapitel 4, Einführungsclip
    [[1, 0, -5], [-1, 1]],                                                    // Simulation 4, Paar A
    [[1, 0, -1], [2, 2]], [[1, 0, -4], [1, 2]],                               // Kontrollclip Kapitel 4
    [[1, -2, -3], [-1, 3]], [[1, -4, 5], [1, 1]],                             // Aufgaben 4b, 4e
    [[1, 0, -1], [1, 1]],                                                     // Themenseite, Beispiele 1 und 2
  ],
  // Hyperbel a/x gegen Gerade: [a, [m, q]]
  hypLin: [[2, [1, 1]], [4, [1, -3]]],                                        // Festhalten Kapitel 4, Aufgabe 4a
  // nicht auflösbare Gleichung: f gegen q − x ('lin') oder gegen q/x ('hyp')
  gleichungen: [
    ['exp', 'lin', 5], ['exp', 'lin', 6], ['kub', 'lin', 5], ['kub', 'lin', 6], ['kub', 'lin', 4],   // Festhalten, 4c, 4d, Simulation 4 Paar C, Kontrollclip
    ['exp', 'lin', 3],                                                        // Themenseite, Beispiel 3
    ['exp', 'hyp', 4],                                                        // Gesamttest G5
  ],
  // Zielfunktion A(x) = x·(p − k·x): [p, k]
  ziel: [
    [6, 0.5],                                                                 // Simulation 5, Aufgabe A
    [40, 2], [20, 1],                                                         // Festhalten Kapitel 5, Einführungsclip, Rechnerclip
    [48, 3], [16, 1],                                                         // Aufgaben 5a, 5b
    [6, 1], [8, 2], [30, 3], [14, 1],                                         // Kontrollclip Kapitel 5
    [60, 2],                                                                  // Themenseite (Zaun am Fluss, A4)
  ],
  // Karton a auf b
  karton: [[18, 28], [20, 30]],                                               // Aufgabe 5c, Kontrollclip Kapitel 5
};

const N = 20000;
const sperr = await page.evaluate(([N, FEST]) => {
  const G = { quad: x => x * x, kub: x => x * x * x, wurzel: x => x >= 0 ? Math.sqrt(x) : NaN, hyp: x => x === 0 ? NaN : 1 / x,
              exp: x => Math.pow(2, x), log: x => x > 0 ? Math.log2(x) : NaN };
  const kurve = (typ, a, u, v) => x => a * G[typ](x - u) + v;
  const STELLEN = [-6.3, -3.7, -1.9, -0.6, 0.4, 1.3, 2.7, 4.1, 5.8, 7.2];
  const gleich = (f, g) => STELLEN.every(x => { const p = f(x), q = g(x); return isFinite(p) === isFinite(q) && (!isFinite(p) || Math.abs(p - q) < 1e-9); });
  const festeKurven = FEST.kurven.map(k => ({ typ: k[0], f: kurve(...k) }));
  const istKurve = (typ, a, u, v) => { const f = kurve(typ, a, u, v); return festeKurven.some(k => k.typ === typ && gleich(k.f, f)); };
  const eq = (a, b) => a.length === b.length && a.every((x, i) => Math.abs(x - b[i]) < 1e-9);
  // Je Typ: Ist der Wurf eine feste Aufgabe? Und woran erkennt man zwei Würfe als dieselbe Aufgabe?
  const TYP = {
    'grundwert':        { fest: A => FEST.werte.some(w => w[0] === A.typ && Math.abs(w[1] - A.x) < 1e-9), name: A => [A.typ, A.x] },
    'graf-erkennen':    { fest: A => FEST.werte.some(w => w[0] === A.typ && Math.abs(w[1] - A.x0) < 1e-9), name: A => [A.typ, A.x0] },
    'steckbrief':       { fest: A => FEST.steckbrief.some(s => s.fn === A.S.id && A.p.some(e => s.e.includes(e))), name: A => [A.S.id, A.p.join('+')] },
    'anker':            { fest: A => istKurve(A.typ, 1, A.u, A.v), name: A => [A.typ, A.u, A.v] },
    'graf-uv':          { fest: A => istKurve(A.typ, 1, A.u, A.v), name: A => [A.typ, A.u, A.v] },
    'asym':             { fest: A => istKurve(A.typ, 1, A.u, A.v), name: A => [A.art, A.u, A.v] },
    'bildpunkt':        { fest: A => istKurve(A.typ, A.a, A.u, A.v), name: A => [A.typ, A.a, A.u, A.v, A.p] },
    'a-bestimmen':      { fest: A => istKurve(A.typ, A.a, A.u, A.v), name: A => [A.typ, A.a, A.u, A.v, A.d] },
    'graf-gleichung':   { fest: A => istKurve(A.typ, A.a, A.u, A.v), name: A => [A.typ, A.a, A.u, A.v] },
    'schnitt-parabeln': { fest: A => FEST.parabeln.some(p => eq(p[0], [1, A.b1, A.c1]) && eq(p[1], [-1, A.b2, A.c2])), name: A => [A.b1, A.c1, A.b2, A.c2] },
    'ungleichung':      { fest: A => A.luecke ? FEST.hypLin.some(h => h[0] === A.ah && eq(h[1], [1, -A.c]))
                                              : FEST.quadLin.some(p => eq(p[0], [A.s, 0, A.C]) && eq(p[1], [A.m, A.q])),
                          name: A => A.luecke ? ['hyp', A.ah, A.c, A.rel] : [A.s, A.C, A.m, A.q, A.rel] },
    'einkreisen':       { fest: A => FEST.gleichungen.some(g => g[0] === (A.typ === 'exph' ? 'exp' : A.typ) && g[1] === (A.typ === 'exph' ? 'hyp' : 'lin') && g[2] === A.q),
                          name: A => [A.typ, A.q, A.st] },
    'zaun':             { fest: A => FEST.ziel.some(z => eq(z, [A.L, A.m])), name: A => [A.art, A.L, A.m] },
    'nebenbedingung':   { fest: A => FEST.ziel.some(z => eq(z, [A.p, A.k])), name: A => [A.art, A.L] },
    'tabelle-extremum': { fest: A => FEST.karton.some(k => eq(k, [Math.min(A.a, A.b), Math.max(A.a, A.b)])), name: A => [A.a, A.b] },
  };
  const aus = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')) {
    const typ = box.dataset.typ, T = TYP[typ], neu = box.querySelector('.ue-neu'), gesehen = new Map(); let treffer = 0, ohne = 0; const beispiele = [];
    if (!T) { aus.push({ typ, unbekannt: true }); continue; }
    for (let i = 0; i < N; i++) {
      neu.click();
      const A = box.__aufgabe, n = JSON.stringify(T.name(A));
      if (!A.schluessel || !A.schluessel.length) ohne++;
      gesehen.set(n, (gesehen.get(n) || 0) + 1);
      if (T.fest(A)) { treffer++; const b = n + ' ' + A.schluessel.join(' '); if (beispiele.length < 3 && !beispiele.includes(b)) beispiele.push(b); }
    }
    aus.push({ typ, treffer, ohne, verschieden: gesehen.size, groesster: Math.max(...gesehen.values()) / N, beispiele });
  }
  const src = [...document.scripts].map(s => s.textContent).find(t => t.includes('var FEST = ['));
  const block = src.slice(src.indexOf('var FEST = ['), src.indexOf('];', src.indexOf('var FEST = [')));
  return { schluessel: (block.match(/'[A-Z]:[^']*'/g) || []).length, aus };
}, [N, FEST]);
console.log(`\nSperrliste: ${sperr.schluessel} Schlüssel auf der Seite; ${N} Würfe je Typ gegen ${Object.values(FEST).reduce((s, l) => s + l.length, 0)} von Hand aufgestellte feste Aufgaben`);
if (sperr.schluessel < 50 && !process.env.GEGENPROBE) { console.log('[FEHLER] Die Seite trägt keine Sperrliste (seite.py neu laufen lassen).'); fehler++; }
for (const r of sperr.aus) {
  if (r.unbekannt) { console.log('[FEHLER] ' + r.typ.padEnd(20) + ' Übungstyp ohne Prüfregel in pruef-eigen.mjs'); fehler++; continue; }
  const schlecht = r.treffer > 0 || r.ohne > 0 || r.verschieden < 20;
  console.log((schlecht ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(20) + ` feste Aufgabe gewürfelt ${r.treffer} · ohne Schlüssel ${r.ohne} · verschiedene Aufgaben ${r.verschieden} · häufigste ${(100 * r.groesster).toFixed(1)} %`);
  r.beispiele.forEach(b => console.log('           gewürfelt: ' + b));
  if (schlecht) fehler++;
}
if (jsFehler.length) { console.log('[FEHLER] JS: ' + jsFehler.join(' | ')); fehler++; }
await browser.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nLEISTEN LÖSBAR, SPERRLISTE HÄLT.');
process.exit(fehler ? 1 : 0);
