#!/usr/bin/env node
// Selbsttest der Präsentation Raumgeometrie (praesentationen/raumgeometrie-grundlagen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_raumgeometrie-grundlagen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen, wo es geht):
//   - Schrägbild (alle Reglerwerte): Front in wahrer Grösse, Tiefenkante im Bild q-mal so lang unter dem Winkel alpha (aus dem Bild
//     zurückgemessen), parallele Kanten bleiben parallel; die Blickrichtung d wird auf den Nullpunkt abgebildet.
//   - Drehbare Ansicht: Zeilen der Abbildung stehen senkrecht aufeinander und haben die Länge 1, d ebenso (senkrechte Projektion).
//   - Sichtbare und verdeckte Kanten des Quaders (Normalen der Flächen): Gegenprobe mit einem Sehstrahl von der Kantenmitte.
//   - Bildwinkel der drei rechten Winkel von Folie 2: mit komplexen Zahlen aus den Bildpunkten; in der Zielansicht genau 90°.
//   - Würfelnetze (falten um Kanten): alle 216 Anordnungen von sechs Quadraten durch Abrollen eines Würfels geprüft; python3 zählt
//     unabhängig 35 verschiedene Anordnungen, davon 11 Netze. Gefaltete Flächen bleiben Quadrate, Faltkanten bleiben verbunden.
//   - Quadernetz: zugeklappt liegen alle Ecken auf Ecken des Quaders, jede Fläche einmal; Flächeninhalt gleich Oberfläche.
//   - Lage zweier Geraden (Kreuzprodukt, Spatprodukt): alle Paare aus Kanten, Flächen- und Raumdiagonalen, in python3 durch
//     Auflösen des Gleichungssystems mit Brüchen. Zählung zu jeder Kante: 3 parallel, 4 schneidend, 4 windschief.
//   - Gerade und Ebene, zwei Ebenen (alle Reglerwerte von Folie 5): Durchstosspunkt und Schnittgerade aus den Strahlensätzen.
//   - Winkel Gerade–Ebene (über die Projektion) gegen die Formel mit der Normalen; Winkel zur Hilfsgeraden gegen cos ψ = cos φ · cos δ.
//   - Winkel zwischen zwei Ebenen (Senkrechte zur Schnittgeraden) gegen den Winkel der Normalen und den Cosinussatz im Dreieck.
//   - Herausklappen des Stützdreiecks: Abstände bleiben erhalten, das Dreieck liegt danach parallel zur Bildebene.
//   - Mast, Fenster der Plausibilität, Stapel (Volumen als Summe mit Brüchen, Oberfläche des schiefen Körpers aus Kreuzprodukten).
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf der Themenseite.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'raumgeometrie-grundlagen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, gl, glk, grd, bog, vadd, vsub, vmul, dot, kreuz, laenge, abb, schraeg, blick, misch, winkel3, bildwinkel, konvex, prismaK,
  NAM, quaderK, KANTEN, lageGG, kantenLagen, ebene, lot, lageGE, lageEE, winkelGE, winkelEE, schatten, ebenenMess, drehAchse, falte, netzAus,
  wuerfelnetz, quaderNetz, flaeche2, netzFlaeche, quader, drehZ, drehX, stuetzWinkel, PLATZ, mast, fenster, urteil, STAPEL, NN, stapel,
  schichtEcken, stapelV, schiefO, P1, W2, NETZE, PAARE4, Q5 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const d = {};

// 1 Schrägbild: alle Winkel, q in Schritten von 0.05, dazu die üblichen Paare
const Q1 = K.quaderK(5, 4, 3);
d.schraeg = [];
for (const [al, q] of [...bereich(15, 75, 5).flatMap(al => bereich(0.2, 1, 0.05).map(q => [al, q])), ...K.P1]) {
  const A = K.schraeg(al, q);
  d.schraeg.push({ al, q, bild: Q1.V.map(P => A.p(P)), d: A.d, pd: A.p(A.d), kanten: K.konvex(Q1.V, Q1.F, A.d).kanten });
}
d.q1 = Q1.V;
d.kantenListe = K.KANTEN;
// Drehbare Ansicht und Übergang
d.blick = [];
for (const phi of bereich(-180, 180, 15)) for (const th of [0, 10, 20, 35, 60, 90]) {
  const A = K.blick(phi, th), Qz = K.quaderK(5, 4, 3, [-2.5, -2, -1.5]);
  d.blick.push({ phi, th, r1: A.r1, r2: A.r2, d: A.d, V: Qz.V, kanten: K.konvex(Qz.V, Qz.F, A.d).kanten });
}
d.misch = bereich(0, 1, 0.125).map(t => { const A = K.misch(K.schraeg(45, 0.5), K.blick(-45, 0), t); return { t, r1: A.r1, r2: A.r2, d: A.d, pd: A.p(A.d) }; });
// 2 Bildwinkel im Würfel
{ const V = K.quaderK(4, 4, 4, [-2, -2, -2]).V, S = K.schraeg(45, 0.5);
  d.winkel2 = K.W2.map(W => ({ n: W.n, P: V[W.p], A: V[W.a], B: V[W.b], raum: K.winkel3(V[W.p], V[W.a], V[W.b]), schraeg: K.bildwinkel(S, V[W.p], V[W.a], V[W.b]),
    ziel: K.bildwinkel(K.blick(W.ziel[0], W.ziel[1]), V[W.p], V[W.a], V[W.b]), zielBlick: W.ziel,
    bilder: bereich(-180, 180, 45).flatMap(phi => [0, 20, 90].map(th => ({ phi, th, w: K.bildwinkel(K.blick(phi, th), V[W.p], V[W.a], V[W.b]) }))) }));
  if (K.NAM !== 'ABCDEFGH') melde('Eckennamen geändert', K.NAM); }
// 3 Netze: alle Anordnungen von sechs Quadraten (fest, also mit Drehungen und Spiegelungen: 216)
{ const key = Z => Z.map(c => c[0] + ',' + c[1]).sort().join(' ');
  const norm = Z => { const mx = Math.min(...Z.map(c => c[0])), my = Math.min(...Z.map(c => c[1])); return Z.map(c => [c[0] - mx, c[1] - my]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); };
  let stufe = new Map([[key([[0, 0]]), [[0, 0]]]]);
  for (let n = 1; n < 6; n++) { const neu = new Map();
    for (const Z of stufe.values()) for (const c of Z) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const q = [c[0] + dx, c[1] + dy]; if (Z.some(e => e[0] === q[0] && e[1] === q[1])) continue;
      const N = norm([...Z, q]); neu.set(key(N), N); }
    stufe = neu; }
  d.hexominos = [...stufe.values()].map(Z => { const W = K.wuerfelnetz(Z); return { Z, ok: W.ok, grund: W.grund, doppelt: W.doppelt.length }; });
  d.netze = K.NETZE.map(N => { const W = K.wuerfelnetz(N.z); return { n: N.n, Z: N.z, ok: W.ok, doppelt: W.doppelt,
    falt: [0, 0.3, 0.77, 1].map(t => ({ t, P: K.falte(W.F, t * Math.PI / 2), v: W.F.map(f => f.v) })) }; });
  d.qnetz = [[5, 4, 3], [2, 2, 2], [6, 1, 2.5]].map(([a, b, c]) => { const F = K.quaderNetz(a, b, c);
    return { a, b, c, zu: K.falte(F, Math.PI / 2), halb: K.falte(F, 0.6), v: F.map(f => f.v), art: F.map(f => f.art), flaeche: K.netzFlaeche(F), O: K.quader(a, b, c).O }; }); }
// 4 Lage zweier Geraden: Kanten, Flächendiagonalen, Raumdiagonalen
{ const V = K.quaderK(5, 4, 3, [-2.5, -2, -1.5]).V, G = [];
  for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) G.push([i, j]);
  d.geraden = { V, paare: [] };
  for (let i = 0; i < G.length; i++) for (let j = i; j < G.length; j++) {
    const L = K.lageGG(V[G[i][0]], V[G[i][1]], V[G[j][0]], V[G[j][1]]);
    d.geraden.paare.push({ g: G[i], h: G[j], lage: L.lage, S: L.S || null, abst: L.abst == null ? null : L.abst }); }
  d.kantenLagen = K.KANTEN.map((_, i) => K.kantenLagen(V, i));
  const idx = s => [...s].map(c => K.NAM.indexOf(c));
  d.paare4 = K.PAARE4.map(s => ({ s, lage: K.lageGG(...idx(s).map(i => V[i])).lage }));
  d.auf4 = ['ADFG', 'BFEH', 'AGBH', 'BDFH'].map(s => { const L = K.lageGG(...idx(s).map(i => V[i])); return { s, lage: L.lage, mitte: L.S ? K.laenge(L.S) < 1e-9 : false }; });
  // 5 Gerade und Ebene, zwei Ebenen: Auftrag
  const E = s => K.ebene(...idx(s).slice(0, 3).map(i => V[i]));
  d.auf5 = [K.lageGE(V[5], V[6], E('ABCD')).lage, K.lageGE(V[0], V[6], E('BCGF')), K.lageEE(E('ABFE'), E('DCGH')).lage, K.lageEE(E('ABCD'), E('ACGE'))];
  d.auf5V = V; }
// 5 Folie: Q wandert
{ const [a, b, c] = K.Q5, V = K.quaderK(a, b, c).V, E1 = { E0: V[0], n: [0, 0, 1] };
  d.folie5 = bereich(-2, 2, 0.1).map(h => { const Q = [a, b, h], L = K.lageGE(V[4], Q, E1), E2 = K.ebene(V[4], V[5], Q), M = K.lageEE(E1, E2);
    return { h, E: V[4], F: V[5], Q, lage: L.lage, S: L.S || null, lageE: M.lage, P: M.P || null, r: M.r || null }; });
  d.q5 = K.Q5; }
// 6 Winkel Gerade–Ebene
d.schatten = [];
for (const h of bereich(0.5, 5, 0.25)) for (const de of bereich(-90, 90, 15)) { const W = K.schatten(3.5, h, de); d.schatten.push({ p: 3.5, h, de, phi: W.phi, psi: W.psi, F: W.F }); }
{ const W = K.quaderK(1, 1, 1).V, Q = K.quaderK(4, 3, 2).V, B = V => K.ebene(V[0], V[1], V[2]);
  d.winkelGE = [{ n: 'Würfel: Raumdiagonale', V: W, g: [0, 6], e: [0, 1, 2], w: K.winkelGE(W[0], W[6], B(W)) },
    { n: 'Quader 4 × 3 × 2', V: Q, g: [0, 6], e: [0, 1, 2], w: K.winkelGE(Q[0], Q[6], B(Q)) },
    { n: 'Würfel: AF gegen ACE', V: W, g: [0, 5], e: [0, 2, 4], w: K.winkelGE(W[0], W[5], K.ebene(W[0], W[2], W[4])) },
    { n: 'Lotgerade', V: W, g: [2, 6], e: [0, 1, 2], w: K.winkelGE(W[2], W[6], B(W)) },
    { n: 'in der Ebene', V: W, g: [0, 2], e: [0, 1, 3], w: K.winkelGE(W[0], W[2], K.ebene(W[0], W[1], W[3])) }]; }
// 7 Winkel zwischen zwei Ebenen
d.ebenen = [];
for (const w of bereich(10, 90, 5)) for (const de of bereich(0, 70, 5)) { const M = K.ebenenMess(w, de); d.ebenen.push({ w, de, psi: M.psi, phi: M.phi, u1: M.u1, u2: M.u2 }); }
d.dach = [[10, 2], [6, 1.5], [8, 3]].map(([b, h]) => ({ b, h, w: K.winkelEE({ E0: [0, 0, 0], n: [0, 0, 1] }, K.ebene([0, 0, 0], [0, 1, 0], [b / 2, 0, h])) }));
// 8 Stützdreieck
d.stuetz = [];
for (const a of bereich(2, 5, 0.5)) for (const b of bereich(2, 4, 0.5)) for (const c of bereich(1, 3, 0.5)) {
  const V = K.quaderK(a, b, c).V, q = K.quader(a, b, c), w0 = K.stuetzWinkel(a, b);
  d.stuetz.push({ a, b, c, q, w0, A2: K.drehZ(V[0], V[2], w0), Ah: K.drehZ(V[0], V[2], 0.4 * w0), C1: K.drehX(V[2], V[0], Math.PI / 2), Ch: K.drehX(V[2], V[0], 0.7), C: V[2], G: V[6], B: V[1] });
}
d.quader8 = K.quader(6, 2, 3);
// 9 Mast
d.mast = [...bereich(4, 12, 0.5), 24].map(h => ({ h, ...K.mast(h) }));
d.platz = K.PLATZ;
// 10 Fenster
d.fenster = [];
for (const a of bereich(1, 6, 0.5)) for (const b of bereich(1, 6, 0.5)) for (const c of bereich(0, 6, 0.5)) { const F = K.fenster(a, b, c); d.fenster.push({ a, b, c, ...F, urteil: F.res.map(r => K.urteil(r, F)) }); }
// 11 Stapel
d.stapel = [];
for (const n of K.NN) for (const s of bereich(-2, 2, 0.5)) for (const form of [0, 1, 2]) { const [a, b, h] = K.STAPEL, S = K.stapel(n, h, s, form);
  d.stapel.push({ n, s, form, S, ecken: S.map(L => K.schichtEcken(L, a, b)), V: K.stapelV(S, a, b), O: K.schiefO(a, b, h, s) }); }
d.stapelMass = K.STAPEL; d.NN = K.NN;
// Zahlen als Text
for (const x of [0, -0, 0.1 + 0.2, 1 / 3, -1e-9, 104.6388, 5.385, 2.5]) kaputt(K.z(x) + K.zk(x) + K.gl(x) + K.glk(x), 'Zahl ' + x);
if (K.z(-1e-9) !== '0' || K.z(0.1 + 0.2) !== '0.3' || K.zk(-2.5) !== '−2.5' || K.gl(1 / 3) !== '\\approx' || K.gl(0.5) !== '=') melde('z, zk oder gl falsch', '');
d.html = html;

// Anker der Rücklinks, Aufträge und Lösungen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); }); } }

const py = String.raw`
import json, math, cmath, sys
from fractions import Fraction as Fr
from itertools import combinations
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def nah(a, b, tol=1e-9): return abs(a - b) <= tol
def vnah(a, b, tol=1e-9): return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))
def sub(a, b): return [x - y for x, y in zip(a, b)]
def skal(a, b): return sum(x * y for x, y in zip(a, b))
def kreuz(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): return math.sqrt(skal(a, a))
def dist(a, b): return norm(sub(a, b))

# Sichtbarkeit einer Kante am Quader mit den Ecken V (achsenparallel): Von der Kantenmitte ein kleines Stück zum Betrachter.
# Liegt dieser Punkt im Innern des Quaders, ist die Kante verdeckt.
def verdeckt(V, a, b, dd):
    lo = [min(P[k] for P in V) for k in range(3)]; hi = [max(P[k] for P in V) for k in range(3)]
    m = [(V[a][k] + V[b][k]) / 2 + 1e-4 * dd[k] / norm(dd) for k in range(3)]
    return all(lo[k] + 1e-9 < m[k] < hi[k] - 1e-9 for k in range(3))

# 1 Schrägbild
V1 = d['q1']
for s in d['schraeg']:
    al, q, B = s['al'], s['q'], s['bild']; wo = 'alpha = %s, q = %s' % (al, q)
    # Front A, B, F, E (Ecken 0, 1, 5, 4) in wahrer Grösse
    for i, j, soll in ((0, 1, 5), (1, 5, 3), (5, 4, 5), (4, 0, 3), (0, 5, math.hypot(5, 3))):
        if not nah(dist(B[i], B[j]), soll): F('Schrägbild: Front nicht in wahrer Grösse', wo)
    # Tiefenkanten: Länge q · 4, Richtung alpha, alle vier gleich (Parallelität)
    for i, j in ((0, 3), (1, 2), (5, 6), (4, 7)):
        z = complex(B[j][0] - B[i][0], B[j][1] - B[i][1])
        if not nah(abs(z), q * 4) or not nah(math.degrees(cmath.phase(z)), al, 1e-7): F('Schrägbild: Tiefenkante falsch', wo + ': %s' % z)
    for k in d['kantenListe']:      # parallele Kanten haben gleiche Bildvektoren
        for l in d['kantenListe']:
            u, v = sub(V1[k[1]], V1[k[0]]), sub(V1[l[1]], V1[l[0]])
            if vnah(u, v) and not vnah(sub(B[k[1]], B[k[0]]), sub(B[l[1]], B[l[0]])): F('Schrägbild: Parallelität verloren', wo)
    if not vnah(s['pd'], [0, 0]): F('Schrägbild: d wird nicht auf den Nullpunkt abgebildet', wo)
    if s['d'][1] >= 0: F('Schrägbild: d zeigt nicht nach vorn', wo)
    for e in s['kanten']:
        if e['vis'] == verdeckt(V1, e['a'], e['b'], s['d']): F('Schrägbild: sichtbar/verdeckt falsch', wo + ' Kante %s-%s' % (e['a'], e['b']))
    ver = sorted((e['a'], e['b']) for e in s['kanten'] if not e['vis'])
    if ver != [(0, 3), (2, 3), (3, 7)]: F('Schrägbild: verdeckt sind nicht die drei Kanten bei D', wo + ': %s' % ver)
# Drehbare Ansicht
for s in d['blick']:
    wo = 'phi = %s, theta = %s' % (s['phi'], s['th']); r1, r2, dd = s['r1'], s['r2'], s['d']
    if not (nah(norm(r1), 1) and nah(norm(r2), 1) and nah(skal(r1, r2), 0) and nah(norm(dd), 1) and nah(skal(dd, r1), 0) and nah(skal(dd, r2), 0)): F('Blick: keine senkrechte Projektion', wo)
    f, t = math.radians(s['phi']), math.radians(s['th'])
    if not vnah(dd, [-math.sin(f) * math.cos(t), -math.cos(f) * math.cos(t), math.sin(t)]): F('Blick: Richtung zum Betrachter falsch', wo)
    if not nah(r2[2], math.cos(t)) or r1[2] != 0: F('Blick: Senkrechte nicht aufrecht', wo)
    for e in s['kanten']:
        m = [(s['V'][e['a']][k] + s['V'][e['b']][k]) / 2 for k in range(3)]
        # Kante genau am Umriss (Blick längs einer Fläche): beide Antworten sind richtig
        nb = [n for n in ([1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]) if nah(skal(n, m), [2.5, 2, 1.5][[abs(x) for x in n].index(1)])]
        if any(abs(skal(n, dd)) < 1e-7 for n in nb): continue
        if e['vis'] == verdeckt(s['V'], e['a'], e['b'], dd): F('Blick: sichtbar/verdeckt falsch', wo + ' Kante %s-%s' % (e['a'], e['b']))
for s in d['misch']:
    if not vnah(s['pd'], [0, 0]) or not vnah(s['d'], kreuz(s['r1'], s['r2'])): F('Übergang: d nicht die Projektionsrichtung', s['t'])
if not vnah(d['misch'][0]['r1'], [1, 0.5 * math.cos(math.pi / 4), 0]) or not vnah(d['misch'][-1]['d'], [math.sqrt(.5), -math.sqrt(.5), 0]): F('Übergang: Anfang oder Ende falsch', '')

# 2 Bildwinkel
def bildw(r1, r2, P, A, B):
    p = lambda X: complex(skal(r1, X), skal(r2, X))
    u, v = p(A) - p(P), p(B) - p(P)
    if abs(u) < 1e-9 or abs(v) < 1e-9: return None
    return abs(math.degrees(cmath.phase(v / u)))
c45, s45 = math.cos(math.pi / 4), math.sin(math.pi / 4)
for w in d['winkel2']:
    if not nah(w['raum'], 90): F('Folie 2: Winkel im Würfel nicht 90°', w['n'])
    soll = bildw([1, .5 * c45, 0], [0, .5 * s45, 1], w['P'], w['A'], w['B'])
    if not nah(w['schraeg'], soll, 1e-7): F('Folie 2: Bildwinkel im Schrägbild falsch', '%s: %s statt %s' % (w['n'], w['schraeg'], soll))
    if w['ziel'] is None or not nah(w['ziel'], 90, 1e-7): F('Folie 2: Zielansicht zeigt nicht 90°', '%s: %s' % (w['n'], w['ziel']))
    # Zielansicht schaut senkrecht auf die Ebene des Winkels
    f, t = math.radians(w['zielBlick'][0]), math.radians(w['zielBlick'][1]); dd = [-math.sin(f) * math.cos(t), -math.cos(f) * math.cos(t), math.sin(t)]
    n = kreuz(sub(w['A'], w['P']), sub(w['B'], w['P']))
    if not nah(norm(kreuz(dd, n)), 0, 1e-7): F('Folie 2: Zielblick nicht senkrecht zur Ebene des Winkels', w['n'])
    for b in w['bilder']:
        f, t = math.radians(b['phi']), math.radians(b['th'])
        soll = bildw([math.cos(f), -math.sin(f), 0], [math.sin(f) * math.sin(t), math.cos(f) * math.sin(t), math.cos(t)], w['P'], w['A'], w['B'])
        if (soll is None) != (b['w'] is None) or (soll is not None and not nah(soll, b['w'], 1e-6)): F('Folie 2: Bildwinkel in der gedrehten Ansicht falsch', '%s %s' % (w['n'], b))
wd = {w['n']: w for w in d['winkel2']}
if not nah(wd['ABC']['schraeg'], 135, 1e-7) or not nah(wd['BCG']['schraeg'], 135, 1e-7): F('Folie 2: Winkel ABC oder BCG im Schrägbild nicht 135°', '')

# 3 Würfelnetze: einen Würfel über die Anordnung abrollen. Lage des Würfels = (unten, norden, osten) als Flächennummern.
GEGEN = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4}
def rolle(lage, dx, dy):
    u, n, o = lage
    if dx == 1: return (o, n, GEGEN[u])
    if dx == -1: return (GEGEN[o], n, u)
    if dy == 1: return (n, GEGEN[u], o)
    return (GEGEN[n], u, o)
def ist_netz(Z):
    Z = [tuple(c) for c in Z]; S = set(Z)
    if len(S) != 6: return False
    lage = {Z[0]: (0, 2, 4)}; offen = [Z[0]]
    while offen:
        c = offen.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n not in S: continue
            neu = rolle(lage[c], dx, dy)
            if n in lage:
                if lage[n] != neu: return False      # Ring aus Quadraten (2×2-Block): lässt sich nicht falten
            else: lage[n] = neu; offen.append(n)
    return len(lage) == 6 and len(set(l[0] for l in lage.values())) == 6
def frei(Z):        # Normalform unter Drehungen und Spiegelungen
    out = []
    for sp in (1, -1):
        P = [(sp * x, y) for x, y in Z]
        for _ in range(4):
            P = [(-y, x) for x, y in P]; mx = min(p[0] for p in P); my = min(p[1] for p in P)
            out.append(tuple(sorted((x - mx, y - my) for x, y in P)))
    return min(out)
if len(d['hexominos']) != 216: F('Netze: nicht 216 Anordnungen erzeugt', len(d['hexominos']))
for h in d['hexominos']:
    if h['ok'] != ist_netz(h['Z']): F('Würfelnetz falsch erkannt', '%s: JS %s (%s)' % (h['Z'], h['ok'], h['grund']))
    if (not h['ok']) and h['grund'] == 'doppelt' and h['doppelt'] < 2: F('Würfelnetz: kein Netz, aber keine doppelte Fläche genannt', h['Z'])
formen = set(frei(h['Z']) for h in d['hexominos']); netze = set(frei(h['Z']) for h in d['hexominos'] if ist_netz(h['Z']))
if len(formen) != 35 or len(netze) != 11: F('Netze: nicht 35 Anordnungen und 11 Würfelnetze', '%s, %s' % (len(formen), len(netze)))
soll_netz = {'A': True, 'B': True, 'C': True, 'D': True, 'E': False, 'F': False}
if len(set(frei(n['Z']) for n in d['netze'])) != 6: F('Netze A–F: zwei sind dieselbe Anordnung', '')
for n in d['netze']:
    if n['ok'] != ist_netz(n['Z']) or n['ok'] != soll_netz[n['n']]: F('Netz der Folie falsch eingeordnet', n['n'])
    if (not n['ok']) and len(n['doppelt']) != 2: F('Netz der Folie: nicht genau zwei Flächen fallen aufeinander', n['n'])
    for f in n['falt']:
        for i, P in enumerate(f['P']):
            L = [dist(P[k], P[(k + 1) % 4]) for k in range(4)]
            if not all(nah(x, 1) for x in L) or not nah(dist(P[0], P[2]), math.sqrt(2)) or not nah(dist(P[1], P[3]), math.sqrt(2)): F('Falten: Fläche bleibt kein Quadrat', '%s t = %s' % (n['n'], f['t']))
            m = f['v'][i]
            if m >= 0 and sum(1 for p in P if any(dist(p, q) < 1e-9 for q in f['P'][m])) != 2: F('Falten: Fläche hängt nicht mehr an ihrer Kante', '%s t = %s' % (n['n'], f['t']))
            if m >= 0 and 0 < f['t'] < 1:      # Winkel zwischen Mutter und Kind: Normalen schliessen t·90° ein
                na = kreuz(sub(P[1], P[0]), sub(P[3], P[0])); nb = kreuz(sub(f['P'][m][1], f['P'][m][0]), sub(f['P'][m][3], f['P'][m][0]))
                if not nah(math.degrees(math.acos(max(-1, min(1, skal(na, nb))))), 90 * f['t'], 1e-6): F('Falten: Winkel an der Faltkante falsch', '%s t = %s' % (n['n'], f['t']))
        if f['t'] == 0 and any(abs(p[2]) > 1e-12 for P in f['P'] for p in P): F('Falten: offenes Netz liegt nicht in der Ebene', n['n'])
        if f['t'] == 1:
            if any(p[2] < -1e-9 for P in f['P'] for p in P): F('Falten: Fläche klappt nach unten', n['n'])
            mitten = set(tuple(round(sum(p[k] for p in P) / 4 * 2) for k in range(3)) for P in f['P'])
            if (len(mitten) == 6) != n['ok']: F('Falten: geschlossener Würfel passt nicht zum Urteil', n['n'])
for q in d['qnetz']:
    a, b, c = q['a'], q['b'], q['c']; wo = 'Quader %s × %s × %s' % (a, b, c)
    if not nah(q['flaeche'], 2 * (a*b + a*c + b*c)) or not nah(q['O'], q['flaeche']): F('Quadernetz: Flächeninhalt ist nicht die Oberfläche', wo)
    ecken = [(x, y, z) for x in (0, a) for y in (0, b) for z in (0, c)]
    for P in q['zu']:
        if not all(any(dist(p, e) < 1e-9 for e in ecken) for p in P): F('Quadernetz: zugeklappt liegt eine Ecke daneben', wo)
    mitten = set(tuple(round(sum(p[k] for p in P) / 4, 6) for k in range(3)) for P in q['zu'])
    if mitten != {(a/2, b/2, 0), (a/2, b/2, c), (a/2, 0, c/2), (a/2, b, c/2), (0, b/2, c/2), (a, b/2, c/2)}: F('Quadernetz: nicht jede Fläche genau einmal', wo)
    for P, Pz in zip(q['halb'], q['zu']):
        if not all(nah(dist(P[k], P[(k+1) % 4]), dist(Pz[k], Pz[(k+1) % 4])) for k in range(4)): F('Quadernetz: Fläche beim Falten verzerrt', wo)
    paare = sorted(q['art'])
    if paare != [0, 0, 1, 1, 2, 2]: F('Quadernetz: nicht drei Paare', wo)

# 4 Lage zweier Geraden: P1 + s u = Q1 + t v mit Brüchen auflösen
def B(P): return [Fr(str(x)) for x in P]
def lage(P1, P2, Q1, Q2):
    P1, P2, Q1, Q2 = B(P1), B(P2), B(Q1), B(Q2); u, v, w = sub(P2, P1), sub(Q2, Q1), sub(Q1, P1)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = u[i] * (-v[j]) - (-v[i]) * u[j]
        if det != 0:
            s = (w[i] * (-v[j]) - (-v[i]) * w[j]) / det; t = (u[i] * w[j] - w[i] * u[j]) / det
            k = 3 - i - j
            if s * u[k] - t * v[k] == w[k]: return 'schneidend', [float(P1[m] + s * u[m]) for m in range(3)]
            return 'windschief', None
    # Richtungen sind Vielfache: liegt Q1 auf der ersten Geraden?
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if u[i] * w[j] - u[j] * w[i] != 0: return 'parallel', None
    return 'identisch', None
G = d['geraden']; zahl = {}
for p in G['paare']:
    V = G['V']; l, S = lage(V[p['g'][0]], V[p['g'][1]], V[p['h'][0]], V[p['h'][1]]); zahl[l] = zahl.get(l, 0) + 1
    if l != p['lage']: F('Lage zweier Geraden falsch', '%s, %s: %s statt %s' % (p['g'], p['h'], p['lage'], l))
    elif l == 'schneidend' and not vnah(S, p['S']): F('Schnittpunkt falsch', '%s, %s' % (p['g'], p['h']))
    elif l == 'windschief':      # Abstand: kürzeste Verbindung steht auf beiden senkrecht
        u, v, w = sub(V[p['g'][1]], V[p['g'][0]]), sub(V[p['h'][1]], V[p['h'][0]]), sub(V[p['h'][0]], V[p['g'][0]]); n = kreuz(u, v)
        if not nah(p['abst'], abs(skal(w, n)) / norm(n)) or p['abst'] < 1e-9: F('Abstand windschiefer Geraden falsch', '%s, %s' % (p['g'], p['h']))
if any(zahl.get(k, 0) == 0 for k in ('schneidend', 'windschief', 'parallel', 'identisch')): F('Lage zweier Geraden: nicht alle vier Lagen geprüft', zahl)
for i, L in enumerate(d['kantenLagen']):
    if (L['parallel'], L['schneidend'], L['windschief'], L['identisch']) != (3, 4, 4, 0): F('Kantenlagen: nicht 3 parallel, 4 schneidend, 4 windschief', 'Kante %s: %s' % (i, L))
if [p['lage'] for p in d['paare4']] != ['parallel', 'schneidend', 'windschief', 'windschief', 'schneidend']: F('Folie 4: Paare haben nicht die Lagen der Schritte', d['paare4'])
if [p['lage'] for p in d['auf4']] != ['parallel', 'windschief', 'schneidend', 'parallel'] or not d['auf4'][2]['mitte']: F('Auftrag 4: Lagen stimmen nicht mit der Lösung überein', d['auf4'])
a5 = d['auf5']; V5 = d['auf5V']
if a5[0] != 'parallel' or a5[1]['lage'] != 'Durchstosspunkt' or not vnah(a5[1]['S'], V5[6]) or a5[2] != 'parallel' or a5[3]['lage'] != 'Schnittgerade': F('Auftrag 5: Lagen stimmen nicht mit der Lösung überein', a5)
else:
    r = a5[3]['r']; ac = sub(V5[2], V5[0])
    if not nah(norm(kreuz(r, ac)), 0) or not nah(norm(kreuz(sub(a5[3]['P'], V5[0]), ac)), 0): F('Auftrag 5: Schnittgerade ist nicht AC', a5[3])

# 5 Folie: Durchstosspunkt und Schnittgerade aus dem Strahlensatz
a, b, c = d['q5']
for f in d['folie5']:
    h = Fr(str(f['h'])); wo = 'Höhe %s' % f['h']
    if h == c:
        if f['lage'] != 'parallel' or f['lageE'] != 'parallel': F('Folie 5: Q auf der Höhe von E ist nicht parallel', wo)
        continue
    lam = Fr(c) / (Fr(c) - h)                     # E liegt c über dem Boden, bis Q fällt die Gerade um c − h
    S = [float(a * lam), float(b * lam), 0.0]
    if f['lage'] != 'Durchstosspunkt' or not vnah(f['S'], S, 1e-7): F('Folie 5: Durchstosspunkt falsch', wo + ': %s statt %s' % (f['S'], S))
    elif not nah(dist(f['S'], [0, 0, 0]), float(5 * lam), 1e-7): F('Folie 5: Abstand von A falsch', wo)
    if f['lageE'] != 'Schnittgerade' or not nah(f['P'][1], float(b * lam), 1e-7) or not nah(f['P'][2], 0, 1e-9) or not nah(norm(kreuz(f['r'], [1, 0, 0])), 0, 1e-9): F('Folie 5: Schnittgerade falsch', wo + ': %s' % f['P'])
    else:      # der Punkt der Schnittgeraden liegt in der Ebene durch E, F, Q
        n = kreuz(sub(f['F'], f['E']), sub(f['Q'], f['E']))
        if not nah(skal(n, sub(f['P'], f['E'])), 0, 1e-7): F('Folie 5: Punkt der Schnittgeraden liegt nicht in E2', wo)

# 6 Winkel Gerade–Ebene
for s in d['schatten']:
    phi = math.degrees(math.asin(s['h'] / math.hypot(s['p'], s['h'])))            # Normale (0|0|1): sin φ = |u·n| / |u|
    psi = math.degrees(math.acos(math.cos(math.radians(phi)) * math.cos(math.radians(s['de']))))
    if not nah(s['phi'], phi, 1e-7) or not nah(s['psi'], psi, 1e-7): F('Folie 6: Winkel falsch', s)
    if s['psi'] < s['phi'] - 1e-9: F('Folie 6: Winkel zur Hilfsgeraden kleiner als zur Projektion', s)
    if not vnah(s['F'], [s['p'], 0, 0]): F('Folie 6: Lotfusspunkt falsch', s)
soll_w = {'Würfel: Raumdiagonale': math.degrees(math.atan(1 / math.sqrt(2))), 'Quader 4 × 3 × 2': math.degrees(math.atan(2 / 5)), 'Würfel: AF gegen ACE': 30, 'Lotgerade': 90, 'in der Ebene': 0}
for w in d['winkelGE']:
    V = w['V']; u = sub(V[w['g'][1]], V[w['g'][0]]); n = kreuz(sub(V[w['e'][1]], V[w['e'][0]]), sub(V[w['e'][2]], V[w['e'][0]]))
    soll = math.degrees(math.asin(min(1, abs(skal(u, n)) / (norm(u) * norm(n)))))
    if not nah(w['w'], soll, 1e-6) or not nah(w['w'], soll_w[w['n']], 1e-6): F('Winkel Gerade–Ebene falsch', '%s: %s statt %s' % (w['n'], w['w'], soll))

# 7 Winkel zwischen zwei Ebenen
for e in d['ebenen']:
    w, de = math.radians(e['w']), math.radians(e['de'])
    if not nah(e['phi'], e['w'], 1e-7): F('Folie 7: Ebenenwinkel ist nicht die Öffnung', e['w'])
    # Dreieck aus den Endpunkten der beiden Schenkel (Länge 1): Cosinussatz
    seite = dist(e['u1'], e['u2']); psi = math.degrees(math.acos((2 - seite ** 2) / 2))
    if not nah(e['psi'], psi, 1e-6) or not nah(math.cos(math.radians(e['psi'])), math.sin(de) ** 2 + math.cos(de) ** 2 * math.cos(w), 1e-9): F('Folie 7: gemessener Winkel falsch', e)
    if e['psi'] > e['w'] + 1e-9 or (e['de'] == 0 and not nah(e['psi'], e['w'], 1e-7)): F('Folie 7: schief gemessen nicht kleiner', e)
    if not nah(e['u1'][2], 0) or not nah(norm(e['u1']), 1) or not nah(norm(e['u2']), 1) or not nah(skal(e['u2'], [0, -math.sin(w), math.cos(w)]), 0): F('Folie 7: Schenkel liegen nicht in ihren Ebenen', e)
for q in d['dach']:
    if not nah(q['w'], math.degrees(math.atan(q['h'] / (q['b'] / 2))), 1e-7): F('Dach: Neigungswinkel falsch', q)

# 8 Stützdreieck
for s in d['stuetz']:
    a, b, c = s['a'], s['b'], s['c']; wo = 'Quader %s × %s × %s' % (a, b, c); q = s['q']
    if not nah(q['dab'], dist([0, 0, 0], [a, b, 0])) or not nah(q['d'], dist([0, 0, 0], [a, b, c])) or not nah(q['phi'], math.degrees(math.asin(c / dist([0, 0, 0], [a, b, c]))), 1e-7): F('Quader: Diagonalen oder Winkel falsch', wo)
    if not nah(q['V'], a * b * c) or not nah(q['O'], 2 * (a*b + a*c + b*c)): F('Quader: Volumen oder Oberfläche falsch', wo)
    # herausgedreht: A liegt rechts von C auf gleicher Tiefe und Höhe, Abstände zu C und G bleiben
    if not vnah(s['A2'], [a + q['dab'], b, 0], 1e-9): F('Stützdreieck: herausgedreht nicht parallel zur Bildebene', wo + ': %s' % s['A2'])
    for A_ in (s['A2'], s['Ah']):
        if not nah(dist(A_, s['C']), q['dab']) or not nah(dist(A_, s['G']), q['d']) or not nah(A_[2], 0): F('Stützdreieck: Drehung verzerrt', wo)
    if s['Ah'][1] >= b: F('Stützdreieck: dreht nicht vorn herum', wo)
    if not vnah(s['C1'], [a, 0, -b], 1e-9): F('Bodendreieck: herausgeklappt nicht in der Frontebene', wo + ': %s' % s['C1'])
    if not nah(dist(s['Ch'], s['B']), b) or not nah(dist(s['Ch'], [0, 0, 0]), q['dab']) or s['Ch'][2] >= 0: F('Bodendreieck: Klappen verzerrt', wo)

# 9 Mast
l, bb = d['platz']
for m in d['mast']:
    A = [-l / 2, -bb / 2, 0]; T = [0, 0, m['h']]
    if not nah(m['am'], dist(A, [0, 0, 0])) or not nah(m['s'], dist(A, T)) or not nah(m['phi'], math.degrees(math.asin(m['h'] / dist(A, T))), 1e-7): F('Mast: Seil oder Winkel falsch', m)
    if not (max(m['am'], m['h']) < m['s'] < m['am'] + m['h']): F('Mast: Schätzung umschliesst das Seil nicht', m)

# 10 Fenster
for f in d['fenster']:
    a, b, c = f['a'], f['b'], f['c']; dd = math.sqrt(a*a + b*b + c*c)
    if not nah(f['d'], dd) or f['lo'] != max(a, b, c) or f['hi'] != a + b + c or not vnah(f['res'], [dd, a*a + b*b + c*c, a + b + c, math.sqrt(a*a + b*b)]): F('Fenster falsch', (a, b, c))
    if not (f['lo'] < dd < f['hi']): F('Fenster: die Raumdiagonale liegt nicht darin', (a, b, c))
    for r, u in zip(f['res'], f['urteil']):
        soll = 'richtig' if abs(r - dd) < 1e-9 else 'innen' if f['lo'] + 1e-9 < r < f['hi'] - 1e-9 else 'rand' if abs(r - f['hi']) < 1e-9 or abs(r - f['lo']) < 1e-9 else 'aussen'
        if u != soll: F('Fenster: Urteil falsch', '%s: %s %s statt %s' % ((a, b, c), r, u, soll))
    if f['urteil'][0] != 'richtig' or f['urteil'][2] != 'rand': F('Fenster: richtiges Resultat oder Kantenweg falsch beurteilt', (a, b, c))

# 11 Stapel
a, b, h = d['stapelMass']
def flaeche(P):
    P = [[Fr(x).limit_denominator(10**9) for x in p] for p in P]
    return abs(sum(P[i][0] * P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
for s in d['stapel']:
    wo = 'n = %s, s = %s, Form %s' % (s['n'], s['s'], s['form'])
    if len(s['S']) != s['n'] or not nah(s['S'][0]['z0'], 0) or not nah(s['S'][-1]['z1'], h): F('Stapel: Schichten füllen die Höhe nicht', wo)
    if any(not nah(s['S'][i]['z1'], s['S'][i+1]['z0']) for i in range(s['n'] - 1)): F('Stapel: Lücke zwischen Schichten', wo)
    V = sum(float(flaeche(E)) * (L['z1'] - L['z0']) for E, L in zip(s['ecken'], s['S']))
    if not nah(V, a * b * h, 1e-7) or not nah(s['V'], a * b * h, 1e-7): F('Stapel: Volumen ändert sich', wo + ': %s' % s['V'])
    for E in s['ecken']:      # jede Schicht ist ein Rechteck a × b
        if not (nah(dist(E[0], E[1]), a) and nah(dist(E[1], E[2]), b) and nah(dist(E[0], E[2]), math.hypot(a, b))): F('Stapel: Schicht ist nicht deckungsgleich', wo)
    if s['form'] == 0:
        dx = [L['dx'] for L in s['S']]
        if not nah(dx[-1] - dx[0], s['s'] * (1 - 1 / s['n'])) or not nah(sum(dx), 0, 1e-9): F('Stapel: Verschiebung falsch', wo)
    # Oberfläche des glatten schiefen Körpers aus den sechs Flächen (Kreuzprodukte)
    sv = s['s']; U = [[0, 0, 0], [a, 0, 0], [a, b, 0], [0, b, 0]]; T = [[x + sv, y, h] for x, y, z in U]
    def pg(P, Q, R): return norm(kreuz(sub(Q, P), sub(R, P)))
    O = 2 * a * b + sum(pg(U[i], U[(i+1) % 4], T[i]) for i in range(4))
    if not nah(s['O'], O, 1e-9) or s['O'] < 2 * (a*b + a*h + b*h) - 1e-9: F('Stapel: Oberfläche des schiefen Körpers falsch', wo)
if d['NN'] != [3, 6, 12, 24, 48] or h != 3: F('Stapel: Schichtzahlen oder Höhe geändert (Einheitswürfel bei n = h)', d['NN'])

# Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachrechnen, dann den Wortlaut in der Seite suchen
H = d['html']
def steht(text, wozu):
    if text not in H: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
steht('\\\\(4.5 \\\\cdot \\\\tfrac{1}{2} = %s\\\\text{ cm}\\\\) und \\\\(4.5 \\\\cdot \\\\tfrac{1}{3} = %s\\\\text{ cm}\\\\)' % (float(Fr(9, 2) / 2), float(Fr(9, 2) / 3)), 'Lösung 1')
steht('Im Schrägbild rund \\\\(%.1f^\\\\circ\\\\), wirklich \\\\(90^\\\\circ\\\\)' % wd['ACG']['schraeg'], 'Lösung 2')
steht('um \\\\(%d^\\\\circ\\\\) drehen, nicht kippen' % abs(wd['ACG']['zielBlick'][0]), 'Lösung 2')
if wd['ACG']['zielBlick'][1] != 0: F('Lösung 2: Zielblick ist gekippt', wd['ACG']['zielBlick'])
steht('A, B, C und D sind Würfelnetze. E und F sind keine', 'Lösung 3')
steht('\\\\(O = 2 \\\\cdot (%d + %d + %d) = %d\\\\text{ cm}^2\\\\)' % (5*4, 5*3, 4*3, 2 * (5*4 + 5*3 + 4*3)), 'Lösung 3')
steht('entlang von sieben Kanten', 'Folie 3')          # 12 Kanten, 5 bleiben als Faltkanten
if 12 - 5 != 7 or any(sum(1 for v in n['falt'][0]['v'] if v >= 0) != 5 for n in d['netze']): F('Folie 3: nicht fünf Faltkanten', '')
steht('a) parallel, b) windschief, c) schneidend: Die Raumdiagonalen treffen sich in der Mitte des Quaders, d) parallel.', 'Lösung 4')
steht('a) parallel, b) Durchstosspunkt \\\\(G\\\\), c) parallel, d) Sie schneiden sich in der Geraden \\\\(AC\\\\).', 'Lösung 5')
steht('drei parallel, vier schneidend und vier windschief', 'Folie 4')
steht('also \\\\(\\\\varphi \\\\approx %.2f^\\\\circ\\\\). Nicht \\\\(45^\\\\circ\\\\)' % math.degrees(math.atan(1 / math.sqrt(2))), 'Lösung 6')
dach = d['dach'][0]
steht('Ein Satteldach ist \\\\(%d\\\\text{ m}\\\\) breit, der First liegt in der Mitte \\\\(%d\\\\text{ m}\\\\) über der Traufe' % (dach['b'], dach['h']), 'Auftrag 7')
steht('\\\\(\\\\tan\\\\varphi = %d : %d\\\\), also \\\\(\\\\varphi \\\\approx %.2f^\\\\circ\\\\). Am First: \\\\(180^\\\\circ - 2 \\\\cdot %.2f^\\\\circ \\\\approx %.2f^\\\\circ\\\\)' % (dach['h'], dach['b'] / 2, dach['w'], dach['w'], 180 - 2 * dach['w']), 'Lösung 7')
q8 = d['quader8']
steht('Ein Quader misst \\\\(6\\\\text{ cm} \\\\times 2\\\\text{ cm} \\\\times 3\\\\text{ cm}\\\\)', 'Auftrag 8')
steht('\\\\(d_{ab} = \\\\sqrt{6^2 + 2^2} = \\\\sqrt{%d} \\\\approx %.2f\\\\text{ cm}\\\\) und \\\\(d = \\\\sqrt{%d + 3^2} = %g\\\\text{ cm}\\\\). \\\\(\\\\tan\\\\varphi = 3 : \\\\sqrt{%d}\\\\), also \\\\(\\\\varphi \\\\approx %.2f^\\\\circ\\\\)' % (36 + 4, q8['dab'], 36 + 4, q8['d'], 36 + 4, q8['phi']), 'Lösung 8')
if not nah(q8['d'], 7): F('Lösung 8: Raumdiagonale nicht 7', q8['d'])
m24 = [m for m in d['mast'] if m['h'] == 24][0]
steht('Platz von \\\\(%d\\\\text{ m} \\\\times %d\\\\text{ m}\\\\)' % (l, bb), 'Folie 9')
steht('kürzer als \\\\(%g + 24 = %g\\\\text{ m}\\\\). \\\\(s = \\\\sqrt{%g^2 + 24^2} = %g\\\\text{ m}\\\\) und \\\\(\\\\varphi = \\\\arctan(24 : %g) \\\\approx %.2f^\\\\circ\\\\)' % (m24['am'], m24['am'] + 24, m24['am'], m24['s'], m24['am'], m24['phi']), 'Lösung 9')
steht('\\\\(8\\\\text{ dm} \\\\cdot 4\\\\text{ dm} \\\\cdot 5\\\\text{ dm} = %d\\\\text{ dm}^3\\\\), also \\\\(%d\\\\) Liter. \\\\(1600\\\\) Liter wären \\\\(%g\\\\) Tonnen' % (8*4*5, Fr(80*40*50, 1000), 1600 / 1000), 'Lösung 10')
steht('\\\\(V = 40 \\\\cdot 85\\\\text{ cm}^2 \\\\cdot %g\\\\text{ cm} = %d\\\\text{ cm}^3\\\\)' % (float(Fr(15, 100)), 40 * 85 * Fr(15, 100)), 'Lösung 11')
steht('\\\\(1.5\\\\text{ mm}\\\\) dick', 'Auftrag 11')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Raumgeometrie: ${d.schraeg.length} Schrägbilder, ${d.blick.length} Ansichten, ${d.hexominos.length} Anordnungen aus sechs Quadraten, ${d.geraden.paare.length} Geradenpaare, ` +
  `${d.folie5.length} Lagen zur Ebene, ${d.schatten.length + d.ebenen.length} Winkel im Raum, ${d.stuetz.length} Stützdreiecke, ${d.fenster.length} Fenster, ${d.stapel.length} Stapel · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
