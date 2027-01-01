// Prüfungen, die die allgemeinen Werkzeuge nicht leisten (HOWTO-leitprogramme §14/§15):
//
//   node scripts/lp/vektoren-komponenten/pruef-eigen.mjs [http://localhost:8963]
//
// 1. Sperrliste: 20 000 Würfe je Übungstyp über «Neue Zahlen». Verglichen wird NICHT mit den Schlüsseln
//    (die bildet sperre.py, und ein falsch gebildeter Schlüssel sperrt nichts), sondern mit FEST unten: einer
//    zweiten, von Hand geschriebenen Aufstellung der festen Aufgaben als Aufgabenbeschreibung. Jeder Wurf wird
//    an den Feldern von box.__aufgabe gemessen — an dem, was die Aufgabe wirklich stellt.
//    Kein Wurf darf eine feste Aufgabe sein; jeder Typ muss mindestens 20 verschiedene Aufgaben hergeben.
//    Wer eine feste Aufgabe ändert oder ergänzt (Seite, Leiste, Clip, Gesamttest), trägt sie HIER von Hand nach;
//    die Sperrliste selbst entsteht ohne Zutun neu (seite.py ruft sperre.py).
//    Gegenprobe: GEGENPROBE=1 node …/pruef-eigen.mjs leert die Liste im Browser — dann müssen Treffer fallen.
// 2. Unsinnige Eingaben: leer, Text, «1/0», «1/», «--2» in jedem Feld jedes Typs. Keine davon darf als richtig
//    oder als falsch gewertet werden (ein Fehlversuch für einen Tippfehler wäre unfair) — es muss der Hinweis
//    kommen. Dazu die Gegenrichtung: Bruch «6/2» und Dezimalkomma «1,5» müssen als Zahl gelesen werden.
// 3. Rohes LaTeX: Nach dem Formelsatz darf in Aufgabe, Eingabe und Rückmeldung kein «\(» und kein «\vec» stehen.
// Braucht einen laufenden Server im Repo-Root (python3 -m http.server 8963). Exit 1 bei Fehlern.
import { chromium } from 'playwright';

const basis = process.argv[2] || 'http://localhost:' + (process.env.PORT || 8963);
const SEITE = '/leitprogramme/vektoren-komponenten.html';

/* ---------- Die festen Aufgaben, von Hand aus den Quellen abgeschrieben (Stand 27.12.2026) ---------- */
const FEST = {
  // Zwei Punkte oder zwei Vektoren, die zusammen eine Aufgabe bilden (Reihenfolge egal)
  paare: [
    // Seite, Kapitel 1: Festhalten, Aufgaben 1a bis 1d (1b: Fuss und Spitze der fünf Pfeile; 1c: auch Startpunkt und Vektor)
    [[1, 4], [6, 2]], [[2, -1, 3], [5, 1, -1]], [[3, -2], [-1, 4]], [[-2, -5], [5, -1]], [[4, 0, -3], [1, 5, 2]],
    [[-6, 2], [-2, 3]], [[0, -4], [4, -3]], [[1, 1], [5, 0]], [[-1, -1], [-5, -2]], [[2, 1], [3, 5]],
    [[1, 1], [6, 2]], [[6, 2], [8, 5]], [[1, 1], [2, 3]], [[1, 1], [3, 4]], [[3, 4], [8, 5]], [[2, 7], [5, 3]],
    // Leiste 1: Pfeil (4, −2) in A(−5 | 3); A(−4 | −3), B(2 | 1)
    [[-5, 3], [4, -2]], [[-5, 3], [-1, 1]], [[-4, -3], [2, 1]],
    // Simulation 2: Startzustand und Lösung von Aufgabe 6
    [[4, 1], [1, 3]], [[-2, 1], [6, -3]],
    // Seite, Kapitel 2: Festhalten, Aufgaben 2a bis 2e
    [[2, 3], [4, -1]], [[1, -2, 4], [3, 5, -1]], [[5, -2], [-3, 4]], [[2, 0, -1], [-4, 3, 5]], [[3, -1], [2, 3]],
    [[6, -9], [-4, 6]], [[2, 5], [6, 14]], [[1, -2, 3], [-3, 6, -9]], [[-2, 5], [6, 1]],
    // Leiste 2
    [[4, 1], [-2, 4]], [[4, 1], [-4, -1]], [[5, 2], [4, -2]], [[3, 4], [-2, 4]],
    // Seite, Kapitel 3: Häufige Fehler, Aufgaben 3b (drei Seiten) und 3e
    [[4, 3], [4, -3]], [[1, 1], [7, 3]], [[7, 3], [3, 5]], [[1, 1], [3, 5]], [[1, 2], [3, -1]],
    // Seite, Kapitel 5: Festhalten, Aufgaben 5a bis 5e
    [[3, 1], [-1, 2]], [[3, 2], [6, 4]], [[2, -5], [3, 1]], [[2, 1], [-1, 2]], [[2, 3], [1, -2]], [[0, 2.4], [1, 0]], [[2, -1], [-6, 3]],
    // Leiste 5
    [[3, 1], [1, 2]], [[2, -1], [1, 2]], [[2, 2], [-2, 1]], [[4, 2], [-2, 2]], [[2, -1], [1, 3]], [[1, 2], [2, 4]],
    // Clips Kapitel 1 (Einführung, Kontrollfragen)
    [[-6, 2], [1, -2]], [[-2, 6], [5, 1]], [[2, 1], [-1, 2]], [[2, 1], [1, 3]],
    // Clips Kapitel 2
    [[6, -1], [-1, 5]], [[3, -5], [-4, 2]], [[2, 6], [-5, -3]], [[9, -6], [-3, 2]], [[1, 3], [2, -1]],
    // Clips Kapitel 3 (Summe im Kontrollclip)
    [[-4, 3], [3, 0]],
    // Clips Kapitel 5
    [[1, -2], [3, 3]], [[3, -1], [-6, 2]], [[40, 30], [-10, 20]], [[2, 0], [0, 3]], [[4, 1], [-2, 3]],
    [[4, -2], [-2, 1]], [[30, 40], [-30, 40]], [[1, 2], [1, -1]],
    // Gesamttest G1, G2, G4
    [[-5, 2], [4, -1]], [[-5, 2], [9, -3]], [[6, 4], [9, -3]], [[-3, 7], [9, -3]], [[1, -3, 4], [3, -13, 15]], [[-1, 5], [5, 1]], [[-1, 5], [3, -2]], [[-1, 5], [3, -15]],
    [[-7, 24], [7, 24]], [[3, -10], [-14, 48]], [[3, -10], [-11, 38]], [[5, 2], [1, -3]],
    // Themenseite 4.3a (Stand 01.01.2027, nach ihrer Überarbeitung neu abgeschrieben)
    [[0, 4], [3, 0]], [[3, 1], [1, 2]], [[1, 5], [2, 1]], [[2, 1], [-1, 1]], [[4, -1], [1, 2]], [[5, 1], [3, -3]], [[1, 2], [3, -1]],
    [[3, 5], [1, -2]], [[1, 2, 8], [5, -2, 1]], [[2, -3, 5], [6, 1, -1]], [[2, -3, 5], [1, 8, 2]], [[6, 1, -1], [1, 8, 2]],
    [[-6, 3, -9], [2, -1, 3]], [[-1, 2, 4], [1, 1, 0]], [[-1, 2, 4], [5, -1, -8]], [[2, -1, -4], [6, -3, -12]],
  ],
  // Vektoren, deren Betrag (oder Einheitsvektor) eine feste Aufgabe ist. Verglichen wird seit 27.12.2026 der Vektor
  // selbst, nicht mehr die Familie ohne Vorzeichen und Reihenfolge: Jedes feste Beispiel nahm sonst acht Vektoren
  // aus dem Wurfraum, und von 14 Tripeln blieben 7 — keines mit Hypotenuse unter 20 (Prüfung Seite M2).
  betraege: [
    [-12, 16], [4, -4, 7], [4, 3], [4, -3], [-12, 5], [2, -6], [1, -4, 8], [-15, 8], [10, 24], [-10, 24], [1, 2], [3, -1], [4, 1],   // Seite Kapitel 3
    [6, 2], [-4, 2],                                                                                           // Aufgabe 3b
    [6, -8],                                                                                                   // Leiste 3
    [8, 6], [-4, 3], [5, -3], [2, 3, 6], [-5, 12], [-9, -12], [15, 20], [-2, 1, 2],                                       // Clips Kapitel 3
    [-7, 24], [2, -10, 11], [0, 48],                                                                           // Gesamttest G1, G3
    [3, 4], [2, -1, 2], [3, 2],                                                                                // Themenseite
  ],
  // Vektoren, deren Polarform oder Quadrant eine feste Aufgabe ist (genau diese Komponenten)
  einzel: [
    [-5, -2], [5, 2], [7, 3], [-4, 7], [-2, -9], [0, -3.5], [-6, 4], [6, -4],                                  // Seite Kapitel 4
    [0, -5],                                                                                                   // Leiste 4
    [6, 5], [-6, -5], [6, -5], [-3, 3], [3, 8], [-3, 8], [-3, -8], [3, -8],                                             // Clips Kapitel 4
    [-7, 4], [-8, -3], [8, 3],                                                                                 // Gesamttest G5
    [3, 4], [-2, 2], [-3, -4],                                                                                 // Themenseite
  ],
  // Polarformen (r; φ in Grad)
  polar: [
    [4, 150], [8, 40], [5, 200], [12, 315],                                                                    // Seite Kapitel 4
    [6, 120], [5, 270], [3, 225],                                                                              // Leiste 4
    [5, 35], [5, 145], [10, 120], [8, 30], [2, 90],                                                           // Clips Kapitel 4
    [9, 250], [210, 65], [50, 200],                                                                            // Gesamttest G5, G6
    [8, 150], [5, 210],                                                                                        // Themenseite
  ],
};

const browser = await chromium.launch();
const page = await browser.newPage();
const jsFehler = [];
page.on('pageerror', e => jsFehler.push(e.message));
// Gegenprobe: GEGENPROBE=1 leert die Sperrliste der geladenen Seite. Dann MUSS Teil 1 feste Aufgaben finden —
// sonst hätte die Prüfung keine Zähne (die Datei auf der Platte bleibt unberührt).
if (process.env.GEGENPROBE) await page.route('**' + SEITE, async r => {
  const antwort = await r.fetch();
  await r.fulfill({ response: antwort, body: (await antwort.text()).replace(/var FEST = \[[^\]]*\];/, 'var FEST = [];') });
});
await page.goto(basis + SEITE);
await page.waitForFunction(() => window.MathJax && MathJax.startup && MathJax.startup.promise);
await page.evaluate(() => MathJax.startup.promise);
await page.waitForTimeout(500);
let fehler = 0;

/* ---------- 1. Sperrliste ---------- */
const N = 20000;
const sperr = await page.evaluate(([N, FEST]) => {
  const eq = (a, b) => a.length === b.length && a.every((x, i) => Math.abs(x - b[i]) < 1e-9);
  const paar = (u, v) => FEST.paare.some(p => eq(p[0], u) && eq(p[1], v) || eq(p[0], v) && eq(p[1], u));
  const ab = v => v.map(Math.abs).sort((p, q) => p - q);
  const betr = v => FEST.betraege.some(b => eq(b, v));
  const lang = v => Math.hypot(...v), r2 = x => Math.round(x * 100) / 100, nah = (x, y, t) => Math.abs(x - y) <= t;
  const einzel = v => FEST.einzel.some(b => eq(b, v));
  const TYP = {
    'verbindung':    { fest: A => paar(A.A, A.B), name: A => [A.A, A.B] },
    'endpunkt':      { fest: A => paar(A.A, A.B) || paar(A.art === 'ende' ? A.A : A.B, A.v), name: A => [A.art, A.A, A.B] },
    'pfeil-ablesen': { fest: A => paar(A.F, A.T), name: A => [A.F, A.T] },
    'summe':         { fest: A => paar(A.a, A.b), name: A => [A.a, A.b, A.op] },
    'kombi':         { fest: A => paar(A.a, A.b), name: A => [A.a, A.b, A.s, A.t] },
    'kollinear':     { fest: A => paar(A.a, A.b), name: A => [A.a, A.b, A.pos] },
    'betrag':        { fest: A => betr(A.a), name: A => [A.a] },
    'abstand':       { fest: A => paar(A.A, A.B), name: A => [A.A, A.B] },
    'laenge':        { fest: A => betr(A.a), name: A => [A.a, A.L, A.gegen] },
    'polar-komp':    { fest: A => FEST.polar.some(p => eq(p, [A.r, A.p])), name: A => [A.r, A.p] },
    'komp-polar':    { fest: A => einzel(A.a), name: A => [A.a] },
    'quadrant':      { fest: A => einzel(A.a), name: A => [A.a] },
    'linearkombi':   { fest: A => paar(A.a, A.b), name: A => [A.a, A.b, A.c] },
    'zerlegbar':     { fest: A => paar(A.a, A.b), name: A => [A.a, A.b, A.c] },
    'resultierende': { fest: A => paar(A.v, A.w), name: A => [A.art, A.v, A.w] },
  };
  // Fehlwege, die den Sollwert liefern würden (Prüfung Seite M4, N11): Die falsche Rechnung wird hier ein zweites Mal,
  // unabhängig vom Erzeuger, ausgeführt. Kein Wurf darf so gebaut sein, dass sie stimmt.
  const FEHLWEG = {
    'pfeil-ablesen': A => eq(A.F, A.v),                                                             // Koordinaten des Fusses abgelesen
    'kombi':         A => eq(A.v, [A.s * A.a[0] + A.t * A.b[0], A.a[1] + A.b[1]]) || eq(A.v, [A.a[0] + A.b[0], A.s * A.a[1] + A.t * A.b[1]]),   // Faktor nur oben / nur unten
    'betrag':        A => nah(Math.abs(A.a.reduce((p, x) => p + x, 0)), A.l, 0.011) || nah(A.a.reduce((p, x) => p + Math.abs(x), 0), A.l, 0.011),   // Komponenten addiert
    'abstand':       A => nah(r2(Math.abs(r2(lang(A.B)) - r2(lang(A.A)))), r2(A.l), 0.011),         // Beträge der Ortsvektoren subtrahiert
    'linearkombi':   A => nah(A.a[0] * A.s + A.a[1] * A.t, A.c[0], 1e-9) && nah(A.b[0] * A.s + A.b[1] * A.t, A.c[1], 1e-9),                  // Gleichungen aus den Vektoren statt aus den Zeilen
    'resultierende': A => nah(Math.abs(A.e[0]) + Math.abs(A.e[1]), A.l, 0.011) || nah(Math.abs(A.e[0] + A.e[1]), A.l, 0.011),               // Komponenten der Summe addiert
  };
  // Verteilung (Prüfung Seite M2): Was die Sperrliste vom geplanten Wurfraum übrig lässt.
  const MERKMAL = {
    'betrag':    A => [['im Raum', A.a.length === 3], ['ganzzahlig, Ebene, Betrag ≤ 20', A.a.length === 2 && Number.isInteger(A.l) && A.l <= 20], ['nicht ganzzahlig', !Number.isInteger(A.l)]],
    'laenge':    A => [['Betrag von a ≤ 20', A.la <= 20], ['verlangte Länge ≤ 60', A.L <= 60]],
    'zerlegbar': A => [['unendlich viele', A.fall === 2], ['keine', A.fall === 1]],
    'resultierende': A => [['Boot mit Strömung über 3 m/s', A.art === 'boot' && lang(A.w) > 3]],
  };
  const aus = [];
  for (const box of document.querySelectorAll('.uebung[data-typ]')) {
    const typ = box.dataset.typ, T = TYP[typ], neu = box.querySelector('.ue-neu'), gesehen = new Map(); let treffer = 0, ohne = 0; const beispiele = [];
    if (!T) { aus.push({ typ, unbekannt: true }); continue; }
    let fehlweg = 0, gerundet = 0, gerundetFalsch = 0; const fwBsp = [], merk = {}, grund = new Set();
    // Der Formelsatz von 20 000 Aufgaben wäre nur Wartezeit: hier zählt, was gewürfelt wird.
    const setzen = MathJax.typesetPromise; MathJax.typesetPromise = () => Promise.resolve();
    for (let i = 0; i < N; i++) {
      neu.click();
      const A = box.__aufgabe, n = JSON.stringify(T.name(A));
      if (!A.schluessel || !A.schluessel.length) ohne++;
      gesehen.set(n, (gesehen.get(n) || 0) + 1);
      if (FEHLWEG[typ] && FEHLWEG[typ](A)) { fehlweg++; if (fwBsp.length < 3) fwBsp.push(n); }
      if (MERKMAL[typ]) for (const [k, w] of MERKMAL[typ](A)) merk[k] = (merk[k] || 0) + (w ? 1 : 0);
      if (typ === 'laenge') {
        grund.add(JSON.stringify(A.a));
        // Prüfung Seite M3: Einheitsvektor auf zwei Dezimalen gerundet, dann mit der Länge multipliziert
        const vz = A.gegen ? -1 : 1, w = A.a.map(x => r2(vz * r2(x / A.la) * A.L));
        if (!eq(w, A.v)) { gerundet++; const m = box.__typ.pruefen(A, { x: w[0], y: w[1] }); if (m !== null && !/^Fast/.test(m)) gerundetFalsch++; }
      }
      if (T.fest(A)) { treffer++; const b = n + ' ' + A.schluessel.join(' '); if (beispiele.length < 3 && !beispiele.includes(b)) beispiele.push(b); }
    }
    MathJax.typesetPromise = setzen;
    aus.push({ typ, treffer, ohne, verschieden: gesehen.size, groesster: Math.max(...gesehen.values()) / N, beispiele, fehlweg, fwBsp, merk, gerundet, gerundetFalsch, grund: grund.size, hatFehlweg: !!FEHLWEG[typ] });
  }
  const src = [...document.scripts].map(s => s.textContent).find(t => t.includes('var FEST = ['));
  const block = src.slice(src.indexOf('var FEST = ['), src.indexOf('];', src.indexOf('var FEST = [')));
  return { schluessel: (block.match(/'[A-Z]:[^']*'/g) || []).length, aus };
}, [N, FEST]);
console.log(`Sperrliste: ${sperr.schluessel} Schlüssel auf der Seite; ${N} Würfe je Typ gegen ${Object.values(FEST).reduce((s, l) => s + l.length, 0)} von Hand aufgestellte feste Aufgaben`);
if (sperr.schluessel < 50 && !process.env.GEGENPROBE) { console.log('[FEHLER] Die Seite trägt keine Sperrliste (seite.py neu laufen lassen).'); fehler++; }
if (sperr.aus.length !== 15) { console.log('[FEHLER] ' + sperr.aus.length + ' Übungen gefunden, erwartet 15'); fehler++; }
for (const r of sperr.aus) {
  if (r.unbekannt) { console.log('[FEHLER] ' + r.typ.padEnd(16) + ' Übungstyp ohne Prüfregel in pruef-eigen.mjs'); fehler++; continue; }
  const anteil = k => 100 * (r.merk[k] || 0) / N;
  let verteilung = '';
  if (r.typ === 'betrag') { if (anteil('im Raum') < 22 || anteil('im Raum') > 38) verteilung = 'Raumanteil ' + anteil('im Raum').toFixed(1) + ' % statt rund 30 %'; if (anteil('ganzzahlig, Ebene, Betrag ≤ 20') < 8) verteilung = 'kaum kleine Tripel: ' + anteil('ganzzahlig, Ebene, Betrag ≤ 20').toFixed(1) + ' %'; }
  if (r.typ === 'laenge') { if (r.grund < 60) verteilung = 'nur ' + r.grund + ' Grundvektoren'; if (anteil('Betrag von a ≤ 20') < 30) verteilung = 'kaum kleine Tripel: ' + anteil('Betrag von a ≤ 20').toFixed(1) + ' %'; if (r.gerundetFalsch) verteilung = r.gerundetFalsch + ' gerundete Eingaben ohne die Rückmeldung «Fast»'; }
  if (r.typ === 'resultierende' && r.merk['Boot mit Strömung über 3 m/s']) verteilung = 'Strömung über 3 m/s';
  const schlecht = r.treffer > 0 || r.ohne > 0 || r.verschieden < 20 || r.fehlweg > 0 || !!verteilung;
  console.log((schlecht ? '[FEHLER] ' : '[OK]     ') + r.typ.padEnd(16) + ` feste Aufgabe gewürfelt ${r.treffer} · ohne Schlüssel ${r.ohne} · verschiedene Aufgaben ${r.verschieden} · häufigste ${(100 * r.groesster).toFixed(1)} %`);
  r.beispiele.forEach(b => console.log('           gewürfelt: ' + b));
  if (r.hatFehlweg) console.log('           Fehlweg liefert den Sollwert: ' + r.fehlweg + ' von ' + N + (r.fwBsp.length ? ' — z. B. ' + r.fwBsp.join(' ; ') : ''));
  if (Object.keys(r.merk).length) console.log('           Verteilung: ' + Object.keys(r.merk).map(k => k + ' ' + anteil(k).toFixed(1) + ' %').join(' · ') + (r.typ === 'laenge' ? ' · ' + r.grund + ' Grundvektoren · gerundeter Einheitsvektor: ' + r.gerundet + ' Würfe, davon ' + r.gerundetFalsch + ' ohne «Fast»' : ''));
  if (verteilung) console.log('           [FEHLER] ' + verteilung);
  if (schlecht) fehler++;
}

/* ---------- 2. Unsinnige Eingaben, 3. rohes LaTeX ---------- */
if (!process.env.GEGENPROBE) {
  const UNSINN = ['', '   ', 'abc', '1/0', '1/', '--2', '3..5', '2 3', '(4)', '5 cm', '∞'];
  const r = await page.evaluate(async UNSINN => {
    const aus = [], warte = () => new Promise(f => setTimeout(f, 0));
    let geprueft = 0, lesbar = 0;
    for (const box of document.querySelectorAll('.uebung[data-typ]')) {
      const typ = box.dataset.typ, rueck = box.querySelector('.ue-rueck'), knopf = box.querySelector('.ue-pruefen'), serie = box.querySelector('.ue-serie');
      box.querySelector('.ue-neu').click(); await warte();
      const felder = [...box.querySelectorAll('.ue-eingabe input')], wahlen = [...box.querySelectorAll('.ue-eingabe select')];
      const A = box.__aufgabe, soll = box.__typ.eingabe(A);
      const fuelle = () => { felder.forEach(i => { i.value = String(soll[i.dataset.f]); }); wahlen.forEach(w => { w.value = soll[w.dataset.f]; }); };
      const klasse = () => rueck.className.replace('ue-rueck', '').trim();
      // (a) gar nichts gewählt/eingetragen
      felder.forEach(i => { i.value = ''; }); wahlen.forEach(w => { w.value = ''; });
      knopf.click(); geprueft++;
      if (klasse() !== 'hinweis') aus.push(`${typ}: alles leer → «${klasse()}» statt Hinweis`);
      // (b) je Feld jeder Unsinn, die übrigen Felder richtig
      for (let k = 0; k < felder.length; k++) for (const u of UNSINN) {
        fuelle(); felder[k].value = u; knopf.click(); geprueft++;
        if (klasse() !== 'hinweis') aus.push(`${typ}: Feld ${felder[k].dataset.f} = «${u}» → «${klasse()}» statt Hinweis`);
      }
      if (/[1-9]/.test(serie.textContent)) aus.push(`${typ}: Serie nach Unsinn «${serie.textContent}»`);
      // (c) Gegenrichtung: Bruch und Dezimalkomma werden gelesen (die richtige Lösung, anders geschrieben)
      if (felder.length) {
        fuelle(); const i = felder[0], w = Number(i.value);
        i.value = Number.isInteger(w) ? (2 * w) + '/2' : String(w).replace('.', ',');
        knopf.click(); lesbar++;
        if (klasse() !== 'richtig') aus.push(`${typ}: richtige Lösung als «${i.value}» → «${klasse()}»: ${rueck.textContent.slice(0, 80)}`);
      } else { fuelle(); knopf.click(); if (klasse() !== 'richtig') aus.push(`${typ}: richtige Wahl → «${klasse()}»`); }
      // (d) rohes LaTeX nach falscher Antwort samt Lösung
      box.querySelector('.ue-neu').click(); await warte();
      const f2 = [...box.querySelectorAll('.ue-eingabe input')], w2 = [...box.querySelectorAll('.ue-eingabe select')];
      for (let n = 0; n < 2; n++) { f2.forEach(i => { i.value = '977'; }); w2.forEach(w => { w.selectedIndex = w.options.length - 1; }); knopf.click(); }
      const d = rueck.querySelector('details'); if (d) d.open = true;
      await MathJax.typesetPromise(); await warte();
      for (const el of [box.querySelector('.ue-aufgabe'), box.querySelector('.ue-eingabe'), rueck]) {
        const t = el.innerText;
        if (/\\\(|\\\)|\\vec|\\begin|\\cdot|\\text|undefined|NaN|\[object/.test(t)) aus.push(`${typ}: roher Text «${t.slice(0, 90)}»`);
      }
    }
    return { aus, geprueft, lesbar };
  }, UNSINN);
  console.log(`\nEingaben: ${r.geprueft} unsinnige Eingaben (leer, Text, 1/0 …) in 15 Typen, ${r.lesbar} Lösungen als Bruch oder mit Komma`);
  r.aus.forEach(m => console.log('[FEHLER] ' + m));
  if (!r.aus.length) console.log('[OK]     jede unsinnige Eingabe gibt den Hinweis, keine zählt als Versuch; kein rohes LaTeX');
  fehler += r.aus.length;
}
if (jsFehler.length) { console.log('[FEHLER] JS: ' + jsFehler.join(' | ')); fehler++; }
await browser.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nSPERRLISTE HÄLT, EINGABEN GEPRÜFT.');
process.exit(fehler ? 1 : 0);
