#!/usr/bin/env node
// Selbsttest der Präsentation Planimetrie kompakt (praesentationen/planimetrie.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_planimetrie.js      # Pre-Flight
// JS liefert, was die Figuren zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Winkel am Kreis: Peripheriewinkel aus den Koordinaten (Skalarprodukt) = halber Zentriwinkel, für jede Lage von P.
//   - Besondere Punkte (C über das ganze Zugfeld): U gleich weit von den Ecken, I gleich weit von den Seiten (= Inkreisradius),
//     H auf zwei Höhen (Skalarprodukt 0), S Mittel der Ecken; Lotfusspunkte senkrecht.
//   - sSw: C2 auf dem Strahl AC, gleich weit von B wie C, a kürzer als c, zwei Lösungen.
//   - n-Eck: Innenwinkel, Winkelsumme und Inkreisradius aus den Ecken.
//   - Viereck und Kreis: Gegenwinkel im Sehnenviereck ergänzen sich auf 180°; jede Seite des Tangentenvierecks berührt den
//     Kreis im Berührpunkt, a + c = b + d (über das ganze Zugfeld).
//   - Kreisteile: Bogen, Sektor und Segment aus Vielecken mit 4000 Ecken (Umfang, Gaussformel).
//   - Streckung: Abstände von Z mal |k|, Fläche mal k².
//   - Strahlensatz-Umkehrung: B″ gleich weit von A′ wie B′.
//   - Strecken teilen: Teilpunkt als Schnitt der Parallelen konstruiert, AT : BT = m : n; die Texte nennen dieselben Zahlen.
//   - Goldener Schnitt: x aus der Konstruktion (AP − PQ) und aus x² + x − 1 = 0 durch Halbieren.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma. Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const html = fs.readFileSync(path.join(__dirname, '..', 'praesentationen', 'planimetrie.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { rad, deg, wkl, G, sehne, pBereich, bes, inr, fuss, zweitC, vieleck, W8, tangE,
  kreisteil, ring, streck, fl, zweitB, teilung, teilText };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);
const d = {};

// 3 Winkel am Kreis (R = 1.6, Regler 40° … 180°)
d.kreis = [];
for (let g = 40; g <= 180; g++) {
  const fi = K.rad(g), [A, B] = K.sehne(fi, 1.6), [lo, hi] = K.pBereich(fi);
  d.kreis.push({ g, A, B, P: bereich(lo, hi, 24).map(p => [1.6 * Math.cos(p), 1.6 * Math.sin(p)]) });
}
// 4 Besondere Punkte; A, B wie in der Figur, C über das ganze Zugfeld
d.punkte = [];
const A4 = [-2.5, -1.4], B4 = [2.5, -1.4];
for (const x of bereich(-2.9, 2.9, 29)) for (const y of bereich(0.4, 3.1, 27)) {
  const C = [x, y];
  d.punkte.push({ C, U: K.bes(0, A4, B4, C), I: K.bes(1, A4, B4, C), H: K.bes(2, A4, B4, C), S: K.bes(3, A4, B4, C), r: K.inr(A4, B4, C),
    F: [K.fuss(A4, B4, C), K.fuss(B4, C, A4), K.fuss(C, A4, B4)] });
}
d.A4 = A4; d.B4 = B4;
// 5 sSw mit den Punkten der Figur
{ const A = [-2.6, -1.2], B = [1.1, -1.2], C = [1.9, 1.3]; d.ssw = { A, B, C, C2: K.zweitC(A, B, C).C2 }; }
// 7 n-Eck
d.eck = []; for (let n = 3; n <= 12; n++) d.eck.push({ n, ...K.vieleck(n) });
// 8 Viereck und Kreis über das Zugfeld (je Ecke 6 Lagen)
d.sehnen = []; d.tangenten = [];
const lagen = v => [0, 1, 2, 3].map(i => bereich(K.W8.lo[v][i], K.W8.hi[v][i], 5).map(K.rad));
{ const L = lagen(0);
  for (const a of L[0]) for (const b of L[1]) for (const c of L[2]) for (const e of L[3]) {
    const P = [a, b, c, e].map(w => [1.55 * Math.cos(w), 1.55 * Math.sin(w)]);
    d.sehnen.push({ P, wi: P.map((p, i) => K.wkl(p, P[(i + 3) % 4], P[(i + 1) % 4])) });
  } }
{ const L = lagen(1);
  for (const a of L[0]) for (const b of L[1]) for (const c of L[2]) for (const e of L[3]) {
    const W = [a, b, c, e]; d.tangenten.push({ W, E: K.tangE(W, 0.8) });
  } }
// 10 Kreisteile, r = 5 cm, Regler 10° … 350°
d.teile = []; for (let g = 10; g <= 350; g++) d.teile.push({ g, ...K.kreisteil(K.rad(g), 5) });
d.ring = K.ring(6.4, 5);
// 11 Streckung mit dem Dreieck der Figur
{ const Z = [-0.6, -0.3], T = [[0.7, -0.8], [2.0, -0.4], [1.1, 0.8]];
  d.streck = { Z, T, F0: K.fl(T), bilder: bereich(-1.5, 2.2, 37).map(k => ({ k, P: K.streck(Z, T, k), F: K.fl(K.streck(Z, T, k)) })) }; }
// 12 Umkehrung des 2. Strahlensatzes über das Zugfeld
d.umkehr = [];
for (const ax of bereich(1.8, 3.2, 4)) for (const ay of bereich(-0.2, 0.6, 4)) for (const bx of bereich(1.4, 2.3, 3)) for (const by of bereich(1.0, 1.5, 3)) for (const t of [-1.2, -0.4, 1.15, 1.7, 2.3]) {
  const A = [ax, ay], B = [bx, by], lb = Math.hypot(...B), ub = [bx / lb, by / lb], A2 = [ax * t, ay * t], s1 = t * lb;
  d.umkehr.push({ A2, ub, s1, s2: K.zweitB(ub, A2, s1) });
}
// 13 Strecken teilen, alle Reglerwerte
d.teilung = [];
for (const v of [0, 1]) for (let m = 2; m <= 7; m++) for (let n = 1; n <= 6; n++) {
  const T = K.teilung(v, m, n), tx = K.teilText(v, m, T.n);
  tx.forEach((s, i) => kaputt(s, `Teilung v=${v} m=${m} n=${n} Text ${i + 1}`));
  d.teilung.push({ v, m, n: T.n, N: T.N, nen: T.nen, ratio: T.ratio, text: tx.join(' ') });
}
d.G = K.G;

const py = String.raw`
import json, math, sys
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, info])
sub = lambda p, q: (p[0] - q[0], p[1] - q[1])
dot = lambda p, q: p[0] * q[0] + p[1] * q[1]
dist = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
def winkel(V, P, Q):
    u, w = sub(P, V), sub(Q, V)
    return math.degrees(math.acos(max(-1, min(1, dot(u, w) / (math.hypot(*u) * math.hypot(*w))))))
def flaeche(P):   # Gaussformel
    return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def abst_gerade(X, P, Q):
    return abs((Q[0] - P[0]) * (X[1] - P[1]) - (Q[1] - P[1]) * (X[0] - P[0])) / dist(P, Q)

# 3 Peripheriewinkel = halber Zentriwinkel; Sehne aus den Winkeln -90° -/+ φ/2
for k in d['kreis']:
    g = k['g']
    for X, w in ((k['A'], -90 - g / 2), (k['B'], -90 + g / 2)):
        if dist(X, (1.6 * math.cos(math.radians(w)), 1.6 * math.sin(math.radians(w)))) > 1e-9: F('Sehne falsch', 'φ = %d°' % g)
    for P in k['P']:
        if abs(winkel(P, k['A'], k['B']) - g / 2) > 1e-6: F('Peripheriewinkel nicht halb so gross', 'φ = %d°, P = %s' % (g, P)); break

# 4 Besondere Punkte
A, B = d['A4'], d['B4']
for p in d['punkte']:
    C = p['C']; wo = 'C = (%.2f, %.2f)' % tuple(C)
    U = p['U']
    if max(abs(dist(U, A) - dist(U, B)), abs(dist(U, A) - dist(U, C))) > 1e-9: F('Umkreismittelpunkt falsch', wo)
    I = p['I']; r = [abst_gerade(I, A, B), abst_gerade(I, B, C), abst_gerade(I, C, A)]
    if max(r) - min(r) > 1e-9 or abs(r[0] - p['r']) > 1e-9: F('Inkreismittelpunkt oder -radius falsch', wo)
    if abs(flaeche([A, B, C]) - flaeche([A, B, I]) - flaeche([B, C, I]) - flaeche([C, A, I])) > 1e-9: F('Inkreismittelpunkt ausserhalb', wo)
    H = p['H']
    if abs(dot(sub(H, A), sub(C, B))) > 1e-9 or abs(dot(sub(H, B), sub(C, A))) > 1e-9 or abs(dot(sub(H, C), sub(B, A))) > 1e-9:
        F('Höhenschnittpunkt falsch', wo)
    S = p['S']
    if dist(S, ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)) > 1e-12: F('Schwerpunkt falsch', wo)
    for X, (P, Q, Ecke) in zip(p['F'], ((A, B, C), (B, C, A), (C, A, B))):
        if abst_gerade(X, Q, Ecke) > 1e-9 or abs(dot(sub(P, X), sub(Ecke, Q))) > 1e-9: F('Lotfusspunkt falsch', wo)

# 5 sSw
s = d['ssw']; A, B, C, C2 = s['A'], s['B'], s['C'], s['C2']
u = sub(C, A); t2 = dot(sub(C2, A), u) / dot(u, u)
if abst_gerade(C2, A, C) > 1e-9 or t2 <= 0: F('sSw: C2 nicht auf dem Strahl AC', str(C2))
if abs(dist(B, C2) - dist(B, C)) > 1e-9 or dist(C, C2) < 0.1: F('sSw: C2 nicht der zweite Schnittpunkt', str(C2))
a, c, al = dist(B, C), dist(A, B), math.radians(winkel(A, B, C))
if not (c * math.sin(al) < a < c): F('sSw: Figur zeigt nicht zwei Lösungen', 'a = %.3f, c = %.3f' % (a, c))

# 7 n-Eck aus den Ecken
for e in d['eck']:
    n = e['n']; P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    innen = winkel(P[1], P[0], P[2]); mitte = ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)
    if abs(e['phi'] - winkel((0, 0), P[0], P[1])) > 1e-9 and n > 2: F('n-Eck: Zentriwinkel falsch', str(n))
    if abs(e['innen'] - innen) > 1e-9: F('n-Eck: Innenwinkel falsch', str(n))
    if abs(e['summe'] - n * innen) > 1e-6: F('n-Eck: Winkelsumme falsch', str(n))
    if abs(e['rho'] - math.hypot(*mitte)) > 1e-9: F('n-Eck: Inkreisradius falsch', str(n))

# 8 Sehnenviereck: JS-Winkel = eigene Winkel, Gegenwinkel 180°
for q in d['sehnen']:
    P = q['P']; w = [winkel(P[i], P[(i + 3) % 4], P[(i + 1) % 4]) for i in range(4)]
    if any(abs(math.degrees(q['wi'][i]) - w[i]) > 1e-6 for i in range(4)): F('Sehnenviereck: Winkel falsch', str(P)); continue
    if abs(w[0] + w[2] - 180) > 1e-6 or abs(w[1] + w[3] - 180) > 1e-6: F('Sehnenviereck: Gegenwinkel nicht 180°', str(w))
# Tangentenviereck: Seite i berührt den Kreis (R = 0.8) im Berührpunkt i + 1; a + c = b + d
for q in d['tangenten']:
    W, E = q['W'], q['E']
    for i in range(4):
        P, Q = E[i], E[(i + 1) % 4]; T = (0.8 * math.cos(W[(i + 1) % 4]), 0.8 * math.sin(W[(i + 1) % 4]))
        if abs(abst_gerade((0, 0), P, Q) - 0.8) > 1e-9 or abst_gerade(T, P, Q) > 1e-9:
            F('Tangentenviereck: Seite berührt den Kreis nicht', str(W)); break
    s = [dist(E[i], E[(i + 1) % 4]) for i in range(4)]
    if abs(s[0] + s[2] - s[1] - s[3]) > 1e-9: F('Tangentenviereck: a + c ≠ b + d', str(W))

# 10 Kreisteile aus Vielecken mit 4000 Ecken
for k in d['teile']:
    ph = math.radians(k['g']); N = 4000
    bog = [(5 * math.cos(ph * i / N), 5 * math.sin(ph * i / N)) for i in range(N + 1)]
    laenge = sum(dist(bog[i], bog[i + 1]) for i in range(N))
    sektor, segment = flaeche([(0, 0)] + bog), flaeche(bog)
    if abs(k['b'] - laenge) > 1e-4: F('Kreisbogen falsch', '%d°' % k['g'])
    if abs(k['As'] - sektor) > 1e-3: F('Kreissektor falsch', '%d°' % k['g'])
    if abs(k['Sg'] - segment) > 1e-3: F('Kreissegment falsch', '%d°: %.4f statt %.4f' % (k['g'], k['Sg'], segment))
    if abs(k['Ad'] - flaeche([(0, 0), bog[0], bog[-1]])) > 1e-9: F('Dreieck im Kreisteil falsch', '%d°' % k['g'])
kreis = lambda r: flaeche([(r * math.cos(2 * math.pi * i / 4000), r * math.sin(2 * math.pi * i / 4000)) for i in range(4000)])
if abs(d['ring'] - (kreis(6.4) - kreis(5))) > 1e-2: F('Kreisring falsch', str(d['ring']))

# 11 Streckung
s = d['streck']; Z, T = s['Z'], s['T']
for b in s['bilder']:
    k = b['k']
    for P, Q in zip(T, b['P']):
        if abs(dist(Z, Q) - abs(k) * dist(Z, P)) > 1e-9 or abst_gerade(Q, Z, P) > 1e-9: F('Streckung: Bildpunkt falsch', 'k = %.1f' % k); break
    if abs(flaeche(b['P']) - k * k * flaeche(T)) > 1e-9 or abs(b['F'] - flaeche(b['P'])) > 1e-9: F('Streckung: Fläche nicht k²-fach', 'k = %.1f' % k)

# 12 B″ gleich weit von A′ wie B′
for q in d['umkehr']:
    B2 = (q['ub'][0] * q['s1'], q['ub'][1] * q['s1']); B3 = (q['ub'][0] * q['s2'], q['ub'][1] * q['s2'])
    if abs(dist(q['A2'], B3) - dist(q['A2'], B2)) > 1e-9: F('Umkehrung: B″ falsch', str(q['A2']))

# 13 Teilpunkt konstruieren: Einheiten auf einem Strahl unter 38°, Parallele schneiden
for q in d['teilung']:
    v, m, n = q['v'], q['m'], q['n']; L = 10.0; dr = (math.cos(math.radians(38)), math.sin(math.radians(38)))
    if v and not 1 <= n < m: F('Teilung: n nicht begrenzt', '%d : %d' % (m, n)); continue
    C = (dr[0] * (m if v else m + n), dr[1] * (m if v else m + n)); D = (dr[0] * (m - n if v else m), dr[1] * (m - n if v else m))
    durch, zu = (C, D) if v else (D, C)                 # Parallele zu (zu, B) durch «durch»
    rx, ry = L - zu[0], -zu[1]; tt = -durch[1] / ry; Tx = durch[0] + tt * rx
    if abs(Tx / L - q['ratio']) > 1e-9: F('Teilung: Verhältnis falsch', 'v=%d %d : %d' % (v, m, n))
    if abs(abs(Tx) / abs(Tx - L) - m / n) > 1e-9: F('Teilung: AT : BT ≠ m : n', 'v=%d %d : %d' % (v, m, n))
    if q['nen'] != (m - n if v else m + n) or q['N'] != (m if v else m + n): F('Teilung: Nenner oder Einheiten falsch', 'v=%d %d : %d' % (v, m, n))
    if '%d : %d' % (m, m - n if v else m + n) not in q['text']: F('Teilung: Text nennt das Verhältnis nicht', 'v=%d %d : %d' % (v, m, n))

# 14 Goldener Schnitt: Konstruktion und Gleichung
a = 1.0; P = (a, a / 2); x = dist((0, 0), P) - a / 2
lo, hi = 0.5, 0.8
for _ in range(80):
    mi = (lo + hi) / 2
    if mi * mi + mi - 1 > 0: hi = mi
    else: lo = mi
if abs(d['G'] - x) > 1e-12 or abs(d['G'] - lo) > 1e-12: F('Goldener Schnitt falsch', str(d['G']))
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 26 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Planimetrie: ${d.kreis.length} Zentriwinkel, ${d.punkte.length} Dreiecke, ${d.sehnen.length + d.tangenten.length} Vierecke, ` +
  `${d.teile.length} Kreisteile, ${d.teilung.length} Teilungen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
