#!/usr/bin/env node
// Selbsttest der Präsentation Stereometrie (praesentationen/stereometrie.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_stereometrie.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Projektion (blick): Die drei Bildrichtungen sind orthonormal und rechtshändig, d ist die Richtung zum Betrachter,
//     w ist die Umkehrung der Drehung.
//   - Sichtbarkeit (konvex): Strahl vom Flächenschwerpunkt bzw. von der Kantenmitte zum Betrachter, geschnitten mit allen
//     Flächen des Körpers (statt Normalen und Nachbarflächen).
//   - Körper {V, F}: Volumen aus dem Gaußschen Satz über die in Dreiecke zerlegten Flächen. Quader, Schichten des Prismas
//     (jede Schichtzahl, jede Verschiebung), schiefes Prisma (Cavalieri), drei Pyramiden des Würfels (gleich gross, zusammen a³),
//     Pyramide, Pyramidenstumpf, Treppenkörper (dazu exakt mit Brüchen: Summe der Quadrate).
//   - Formeln mit π: Volumen als Scheibensumme, Mantelflächen als Mantel einbeschriebener Vielecke (Dreiecke bzw. Trapeze),
//     Kugel- und Kappenfläche als Summe schmaler Kegelstumpfbänder aus eigenen Koordinaten.
//   - Strecken und Winkel (Diagonalen, h_s, s, m, Neigungen, Öffnungswinkel) aus Koordinaten mit Abstand und Skalarprodukt.
//   - Abrollen des Zylindermantels und Abwickeln des Kegelmantels: Bogenlänge bleibt 2πr, jeder Punkt behält den Abstand m
//     zur Spitze, am Ende liegt alles in einer Ebene; Sektorwinkel aus den Endpunkten.
//   - Kugelnetz: eigenes Netz, Fläche und Volumen aus Dreiecken; nähert sich 4πr² und 4πr³/3 von unten.
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'stereometrie.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, gl, blick, konvex, prismaK, quadrat, quaderK, stumpfK, wuerfelDrei, quader, vieleckFl, seitenkante, G2, H2,
  zylinder, abroll, treppe, pyramide, kegel, abwickel, ergaenzung, schnitt, stumpfV, kegelstumpf, cavalieri, kugel, netzEcke, netzFlaeche,
  vieleck3, kugelnetz, kugelteil, zusammen, HK13 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const d = {};

// Zahlenformat
for (const [x, n, soll] of [[0.1 + 0.2, 2, '0.3'], [-0.001, 2, '0'], [5, 2, '5'], [2.5, 1, '2.5'], [-3.14159, 2, '-3.14'], [1 / 3, 4, '0.3333']])
  if (K.z(x, n) !== soll) melde('z() rundet falsch', `${x} → ${K.z(x, n)} statt ${soll}`);
if (K.zk(-2.5) !== '−2.5') melde('zk() ohne Minuszeichen', K.zk(-2.5));
if (K.gl(5) !== '=' || K.gl(Math.sqrt(2)) !== '\\approx' || K.gl(1.005, 3) !== '=') melde('gl() falsch', '');

// Projektion
const BLICKE = [[-80, 20], [-50, 20], [-25, 20], [0, 20], [13, 20], [80, 20], [0, 55], [0, 90], [37, 5]];
d.blick = BLICKE.map(([phi, theta]) => { const B = K.blick(phi, theta);
  return { phi, theta, ex: B.p([1, 0, 0]), ey: B.p([0, 1, 0]), ez: B.p([0, 0, 1]), d: B.d, w: B.w(1.5, -2, 0.7), pw: B.p(B.w(1.5, -2, 0.7)) }; });
// Körper und Sichtbarkeit
const koerper = [];
const dazu = (name, Kp, extra = {}) => koerper.push({ name, V: Kp.V, F: Kp.F, ...extra });
for (const [a, b, c] of [[4, 3, 2], [1, 8, 8], [8, 1, 0.5], [6, 3, 2], [4, 4, 4]]) dazu('Quader', K.quaderK(a, b, c), { soll: a * b * c, q: K.quader(a, b, c), abc: [a, b, c] });
d.G2 = K.G2; d.H2 = K.H2; d.G2fl = K.vieleckFl(K.G2);
d.schichten = [];
for (const n of [1, 2, 7, 20, 40]) for (const v of [0, 1.3, 4]) {
  const S = Array.from({ length: n }, (_, i) => K.prismaK(K.G2, i * K.H2 / n, (i + 1) * K.H2 / n, v * ((i + .5) / n - .5)));
  d.schichten.push({ n, v, S });
}
for (const v of [0, 0.7, 3, 4]) dazu('schiefes Prisma', K.prismaK(K.G2, 0, K.H2, -v / 2, v / 2), { soll: d.G2fl * K.H2, v, kante: K.seitenkante(K.H2, v) });
d.wuerfel = [2, 4, 5].map(a => ({ a, T: K.wuerfelDrei(a) }));
d.wuerfel.forEach(w => w.T.forEach(t => dazu('Würfelpyramide', t)));
d.pyr = [];
for (const a of bereich(2, 8, 1.5)) for (const h of bereich(2, 8, 1.5)) { const Kp = K.stumpfK(a, 0, 0, h); d.pyr.push({ a, h, P: K.pyramide(a, h), V: Kp.V, F: Kp.F }); dazu('Pyramide', Kp, { soll: a * a * h / 3 }); }
for (const [a0, a1, h] of [[12, 6, 6], [12, 4, 8], [12, 10, 2], [5, 5, 3]]) dazu('Pyramidenstumpf', K.stumpfK(a0, a1, 0, h), { soll: K.stumpfV(a0 * a0, a1 * a1, h) });
d.koerper = koerper.map(k => ({ ...k, sicht: BLICKE.filter(b => b[1] < 90).map(([phi, theta]) => { const r = K.konvex(k.V, k.F, K.blick(phi, theta).d); return { d: K.blick(phi, theta).d, vis: r.vis, kanten: r.kanten }; }) }));
d.treppe = [1, 2, 3, 4, 10, 40, 50].map(n => ({ n, t: K.treppe(n), S: Array.from({ length: n }, (_, i) => K.stumpfK(4 * (n - i) / n, 4 * (n - i) / n, i * 4 / n, (i + 1) * 4 / n)),
  I: Array.from({ length: n }, (_, i) => K.stumpfK(4 * (n - i - 1) / n, 4 * (n - i - 1) / n, i * 4 / n, (i + 1) * 4 / n)).filter((_, i) => i < n - 1) }));
// Zylinder, Kegel
d.zyl = []; for (const r of bereich(1, 3, 0.5)) for (const h of bereich(2, 6, 1)) d.zyl.push({ r, h, Z: K.zylinder(r, h) });
d.abroll = []; for (const r of [1, 2, 3]) for (const t of [0, 0.01, 0.3, 0.77, 0.99, 1]) d.abroll.push({ r, t, P: Array.from({ length: 2001 }, (_, i) => K.abroll(r, t, -Math.PI * r + 2 * Math.PI * r * i / 2000)) });
d.kegel = []; for (const r of bereich(1, 5, 0.5)) for (const h of bereich(2, 8, 1)) d.kegel.push({ r, h, K: K.kegel(r, h) });
d.abwickel = []; for (const [r, h] of [[3, 4], [5, 2], [1, 8], [4, 3]]) for (const t of [0, 0.25, 0.6, 1]) { const m = Math.hypot(r, h);
  d.abwickel.push({ r, h, m, t, P: Array.from({ length: 2001 }, (_, i) => K.abwickel(r, m, t, -1 + 2 * i / 2000)) }); }
// Stümpfe, Ähnlichkeit
d.schnitt = []; for (const art of [0, 1]) for (const h of bereich(2, 10, 0.5)) { const Q = K.schnitt(6, 12, h, art); d.schnitt.push({ art, h, Q, x2: K.ergaenzung(6, Q.r, h) }); }
d.ks = []; for (const r of bereich(0, 5, 0.5)) for (const h of bereich(2, 8, 1.5)) { const S = K.kegelstumpf(5, r, h); d.ks.push({ R: 5, r, h, S, V2: K.stumpfV(S.G1, S.G2, h) }); }
d.ks.push({ R: 9, r: 4, h: 12, S: K.kegelstumpf(9, 4, 12), V2: K.stumpfV(81 * Math.PI, 16 * Math.PI, 12) }, { R: 6, r: 2, h: 8, S: K.kegelstumpf(6, 2, 8), V2: K.stumpfV(36 * Math.PI, 4 * Math.PI, 8) });
d.aehn = bereich(0.5, 2, 0.25).map(k => ({ k, a: K.kegel(2, 3), b: K.kegel(2 * k, 3 * k) }));
// Kugel
d.cav = bereich(0, 5, 0.1).map(x => ({ x, C: K.cavalieri(5, x) }));
d.kugel = [1, 3, 5, 6, 9].map(r => ({ r, K: K.kugel(r) }));
d.netz = [2, 3, 4, 5, 8, 14, 16].map(n => ({ n, r: 5, N: K.kugelnetz(n, 5),
  F: n <= 5 ? Array.from({ length: n }, (_, i) => Array.from({ length: 2 * n }, (_, j) => ({ P: K.netzFlaeche(n, 5, i, j), q: K.vieleck3(K.netzFlaeche(n, 5, i, j)) }))).flat() : null }));
d.teil = bereich(0.5, 9.5, 0.5).map(h => ({ r: 5, h, T: K.kugelteil(5, h) }));
d.zus = []; for (const v of [0, 1, 2]) for (const r of bereich(1, 4, 0.5)) for (const h of bereich(4, 8, 1)) d.zus.push({ v, r, h, hk: K.HK13, Q: K.zusammen(v, r, h, K.HK13) });
d.html = html;

// Anker der Rücklinks, Aufträge und Lösungen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    // Abschnitt (TH[0..2]) und Themenseite (a, b, c) jedes Themas passen zusammen
    const sek = [...html.matchAll(/^folie\(TH\[(\d)\]/gm)].map(m => +m[1]);
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if ('abc'[sek[i]] !== k) melde('Rücklink zeigt nicht auf die Themenseite des Abschnitts', `Thema ${i + 1}`);
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); }); } }

const py = String.raw`
import json, math, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info=''): fehler.append([art, str(info)[:150]])
pi = math.pi
def nah(a, b, tol=1e-9): return abs(a - b) <= tol * max(1.0, abs(a), abs(b))
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def kreuz(a, b): return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]
def lae(a): return math.sqrt(dot(a, a))
def dist(a, b): return lae(sub(a, b))
def mitte(P): return [sum(p[i] for p in P) / len(P) for i in range(3)]
def winkel(a, b): return math.degrees(math.acos(max(-1, min(1, dot(a, b) / (lae(a) * lae(b))))))

# Projektion: orthonormal, rechtshändig, d = dritte Zeile, w kehrt die Drehung um
for b in d['blick']:
    M = [[b['ex'][i], b['ey'][i], b['ez'][i]] for i in range(3)]     # Zeilen: rechts, oben, zum Betrachter
    wo = 'phi %s, theta %s' % (b['phi'], b['theta'])
    for i in range(3):
        for j in range(3):
            if not nah(dot(M[i], M[j]), 1.0 if i == j else 0.0): F('Projektion nicht orthonormal', wo)
    if not nah(dot(kreuz(M[0], M[1]), M[2]), 1.0): F('Projektion nicht rechtshändig', wo)
    if any(not nah(M[2][i], b['d'][i]) for i in range(3)): F('Blickrichtung d falsch', wo)
    if b['ez'][1] < -1e-12 or b['ez'][0] != 0: F('z zeigt im Bild nicht nach oben', wo)
    th = math.radians(b['theta'])
    soll = [1.5, 0.7 * math.cos(th) - 2 * math.sin(th), 0.7 * math.sin(th) + 2 * math.cos(th)]
    if any(not nah(x, y) for x, y in zip(b['pw'], soll)): F('w ist nicht das gedrehte System', wo)
    if not nah(b['w'][2], 0.7) or not nah(math.hypot(b['w'][0], b['w'][1]), math.hypot(1.5, 2)): F('w ist keine Drehung um z', wo)

# Körper: Volumen über den Gaußschen Satz (Flächen in Dreiecke zerlegt, nach aussen gerichtet)
def flaechen_aussen(V, Fl):
    m = mitte(V); out = []
    for f in Fl:
        P = [V[i] for i in f]; n = kreuz(sub(P[1], P[0]), sub(P[2], P[0]))
        if dot(n, sub(P[0], m)) < 0: P = P[::-1]
        out.append(P)
    return out
def volumen(V, Fl):
    s = 0.0
    for P in flaechen_aussen(V, Fl):
        for k in range(1, len(P) - 1): s += dot(P[0], kreuz(P[k], P[k + 1])) / 6
    return s
def oberflaeche(V, Fl):
    s = 0.0
    for P in flaechen_aussen(V, Fl):
        for k in range(1, len(P) - 1): s += lae(kreuz(sub(P[k], P[0]), sub(P[k + 1], P[0]))) / 2
    return s
def eben(P):
    n = kreuz(sub(P[1], P[0]), sub(P[2], P[0]))
    return all(abs(dot(n, sub(p, P[0]))) < 1e-9 * max(1, lae(n)) for p in P)
# Strahl von Q in Richtung r: trifft er das ebene konvexe Vieleck P in einem Abstand > eps?
def trifft(Q, r, P, eps=1e-7):
    n = kreuz(sub(P[1], P[0]), sub(P[2], P[0])); nr = dot(n, r)
    if abs(nr) < 1e-12: return False
    t = dot(n, sub(P[0], Q)) / nr
    if t <= eps: return False
    X = add(Q, mul(r, t)); vz = 0
    for i in range(len(P)):
        s = dot(n, kreuz(sub(P[(i + 1) % len(P)], P[i]), sub(X, P[i])))
        if abs(s) < 1e-9 * dot(n, n): return False        # genau auf dem Rand: zählt nicht
        if vz == 0: vz = 1 if s > 0 else -1
        elif (s > 0) != (vz > 0): return False
    return True
for k in d['koerper']:
    V, Fl = k['V'], k['F']
    if any(not eben([V[i] for i in f]) for f in Fl): F('Körper: Fläche nicht eben', k['name'])
    if 'soll' in k and not nah(volumen(V, Fl), k['soll'], 1e-9): F('Körper: Volumen stimmt nicht', '%s: %s statt %s' % (k['name'], volumen(V, Fl), k['soll']))
    # Euler: Ecken − Kanten + Flächen = 2
    kanten = set()
    for f in Fl:
        for i in range(len(f)): kanten.add((min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)])))
    if len(V) - len(kanten) + len(Fl) != 2: F('Körper: Eulerscher Polyedersatz verletzt', k['name'])
    for s in k['sicht']:
        if len(s['kanten']) != len(kanten): F('konvex: Anzahl Kanten', k['name'])
        # Flächen, auf die man genau von der Kante her sieht (Normale senkrecht zu d), haben im Bild keine Fläche: weder sie noch
        # ihre Kanten werden geprüft (die Kanten liegen dann auf anderen Kanten)
        streif = set(i for i, f in enumerate(Fl) if abs(dot(kreuz(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]])), s['d'])) < 1e-9)
        for i, f in enumerate(Fl):
            if i in streif: continue
            c = mitte([V[j] for j in f])
            verdeckt = any(trifft(c, s['d'], [V[j] for j in g]) for jg, g in enumerate(Fl) if jg != i)
            if verdeckt == s['vis'][i]: F('konvex: Sichtbarkeit einer Fläche falsch', '%s, d = %s' % (k['name'], s['d']))
        for e in s['kanten']:
            if any(e['a'] in Fl[i] and e['b'] in Fl[i] for i in streif): continue
            c = add(mitte([V[e['a']], V[e['b']]]), mul(s['d'], 1e-6))
            verdeckt = any(trifft(c, s['d'], [V[j] for j in g], 1e-5) for g in Fl)
            if verdeckt == e['vis']: F('konvex: Sichtbarkeit einer Kante falsch', '%s, Kante %s-%s, d = %s' % (k['name'], e['a'], e['b'], s['d']))
    if k['name'] == 'Quader':
        a, b, c = k['abc']; q = k['q']
        if not nah(q['V'], volumen(V, Fl)) or not nah(q['O'], oberflaeche(V, Fl)): F('Quader: Volumen oder Oberfläche', k['abc'])
        if not nah(q['dab'], dist(V[0], V[2])) or not nah(q['d'], dist(V[0], V[6])): F('Quader: Diagonale falsch', k['abc'])
        if not nah(max(dist(p, r) for p in V for r in V), q['d']): F('Quader: Raumdiagonale ist nicht die längste Strecke', k['abc'])
        # die beiden Stützdreiecke der Folie sind rechtwinklig, die farbigen Kanten sind a, b, c
        if abs(dot(sub(V[0], V[1]), sub(V[2], V[1]))) > 1e-12 or abs(dot(sub(V[0], V[2]), sub(V[6], V[2]))) > 1e-12: F('Quader: Stützdreieck nicht rechtwinklig', k['abc'])
        if not (nah(dist(V[0], V[1]), a) and nah(dist(V[1], V[2]), b) and nah(dist(V[2], V[6]), c)): F('Quader: Kanten a, b, c falsch zugeordnet', k['abc'])
    if k['name'] == 'schiefes Prisma':
        n = len(V) // 2
        if any(not nah(dist(V[i], V[n + i]), k['kante']) for i in range(n)): F('Schiefes Prisma: Seitenkante falsch', k['v'])
        if k['kante'] < d['H2'] - 1e-12: F('Schiefes Prisma: Seitenkante kürzer als die Höhe', k['v'])
# Grundfläche des Prismas: Dreieck über Grundseite und Höhe
g = d['G2']
if not nah(d['G2fl'], (g[1][0] - g[0][0]) * (g[2][1] - g[0][1]) / 2) or g[0][1] != g[1][1]: F('Prisma: Grundfläche falsch', d['G2fl'])
for s in d['schichten']:
    v = sum(volumen(q['V'], q['F']) for q in s['S'])
    if not nah(v, d['G2fl'] * d['H2']): F('Schichten: Summe ist nicht G·h', 'n = %s, v = %s: %s' % (s['n'], s['v'], v))
    for i, q in enumerate(s['S']):   # jede Schicht ist ein gerades Prisma; oberste und unterste um ±v(1 − 1/n)/2 verschoben
        n = len(q['V']) // 2
        if any(q['V'][j][0] != q['V'][n + j][0] for j in range(n)): F('Schichten: Schicht ist nicht gerade', s['n'])
    vers = s['S'][-1]['V'][0][0] - s['S'][0]['V'][0][0]
    if not nah(vers, s['v'] * (1 - 1 / s['n'])): F('Schichten: Verschiebung falsch', s['n'])
for w in d['wuerfel']:
    vol = [volumen(t['V'], t['F']) for t in w['T']]; a = w['a']
    if any(not nah(v, a ** 3 / 3) for v in vol) or not nah(sum(vol), a ** 3): F('Würfel: drei Pyramiden füllen ihn nicht', a)
    lang = [sorted(round(dist(t['V'][i], t['V'][j]), 9) for i in range(5) for j in range(i)) for t in w['T']]
    if lang[0] != lang[1] or lang[0] != lang[2]: F('Würfel: Pyramiden nicht kongruent', a)
    if any(t['V'][0] != w['T'][0]['V'][0] for t in w['T']): F('Würfel: keine gemeinsame Spitze', a)
    ecken = set(tuple(p) for t in w['T'] for p in t['V'])
    if len(ecken) != 8 or any(abs(c) != a / 2 for p in ecken for c in p): F('Würfel: Ecken falsch', a)
    for t in w['T']:   # Grundfläche a², Höhe a (Abstand der Spitze von der Grundfläche)
        P = t['V'][1:]; n = kreuz(sub(P[1], P[0]), sub(P[3], P[0]))
        if not nah(lae(n), a * a) or not nah(abs(dot(n, sub(t['V'][0], P[0]))) / lae(n), a): F('Würfel: Pyramide hat nicht G = a², h = a', a)
        if not nah(abs(dot(t['n'], n)) / lae(n), 1): F('Würfel: Zugrichtung nicht senkrecht zur Grundfläche', a)
for t in d['treppe']:
    n = t['n']; aus = sum(volumen(q['V'], q['F']) for q in t['S']) / 64; inn = sum(volumen(q['V'], q['F']) for q in t['I']) / 64
    ex_a = sum(Fr(k, n) ** 2 for k in range(1, n + 1)) / n; ex_i = sum(Fr(k, n) ** 2 for k in range(0, n)) / n
    if not nah(t['t']['aussen'], float(ex_a)) or not nah(t['t']['innen'], float(ex_i)): F('Treppenkörper: Anteil falsch (Summe der Quadrate)', n)
    if not nah(aus, float(ex_a)) or not nah(inn, float(ex_i)): F('Treppenkörper: Schichten der Folie ergeben nicht den Anteil', n)
    if not (ex_i < Fr(1, 3) < ex_a): F('Treppenkörper: schliesst 1/3 nicht ein', n)
t50 = d['treppe'][-1]['t']
if t50['aussen'] - t50['innen'] > 0.021: F('Treppenkörper: bei n = 50 noch weit auseinander', t50)

# Pyramide: Strecken, Flächen, Winkel aus Koordinaten
for p in d['pyr']:
    a, h, P, V = p['a'], p['h'], p['P'], p['V']; S = V[4]; Fm = mitte([V[0], V[1]]); M = [0, 0, 0]; wo = 'a = %s, h = %s' % (a, h)
    if not nah(P['hs'], dist(Fm, S)) or not nah(P['s'], dist(V[1], S)): F('Pyramide: h_s oder s falsch', wo)
    if not (h < P['hs'] < P['s']): F('Pyramide: h < h_s < s verletzt', wo)
    mantel = sum(lae(kreuz(sub(V[(i + 1) % 4], V[i]), sub(S, V[i]))) / 2 for i in range(4))
    if not nah(P['M'], mantel) or not nah(P['O'], oberflaeche(V, p['F'])) or not nah(P['V'], volumen(V, p['F'])): F('Pyramide: M, O oder V falsch', wo)
    if not nah(P['nf'], winkel(sub(M, Fm), sub(S, Fm))) or not nah(P['nk'], winkel(sub(M, V[1]), sub(S, V[1]))): F('Pyramide: Neigungswinkel falsch', wo)
    # die drei Stützdreiecke der Folie sind rechtwinklig
    if abs(dot(sub(Fm, M), sub(S, M))) > 1e-12 or abs(dot(sub(V[1], M), sub(S, M))) > 1e-12 or abs(dot(sub(V[1], Fm), sub(S, Fm))) > 1e-9: F('Pyramide: Stützdreieck nicht rechtwinklig', wo)

# Drehkörper: Scheibensumme (Volumen) und Mantel als einbeschriebenes Vieleck mit N Seiten
def scheiben(rho, z0, z1, N=20000):
    dz = (z1 - z0) / N
    return sum(pi * rho(z0 + (i + .5) * dz) ** 2 for i in range(N)) * dz
def mantel_vieleck(r0, r1, h, N=4000):   # N ebene Trapeze (bzw. Dreiecke) zwischen zwei regelmässigen N-Ecken
    w = 2 * pi / N
    A0, B0 = [r0, 0, 0], [r0 * math.cos(w), r0 * math.sin(w), 0]; A1, B1 = [r1, 0, h], [r1 * math.cos(w), r1 * math.sin(w), h]
    return N * (lae(kreuz(sub(B0, A0), sub(A1, A0))) + lae(kreuz(sub(A1, B1), sub(B0, B1)))) / 2
def baender(rho, z0, z1, N=20000):       # Fläche eines Drehkörpers aus schmalen Bändern: Umfang in der Mitte mal Länge des Profilstücks
    s = 0.0
    for i in range(N):
        a, b = z0 + (z1 - z0) * i / N, z0 + (z1 - z0) * (i + 1) / N
        s += pi * (rho(a) + rho(b)) * math.hypot(b - a, rho(b) - rho(a))
    return s
for q in d['zyl']:
    r, h, Z = q['r'], q['h'], q['Z']; wo = 'r = %s, h = %s' % (r, h)
    if not nah(Z['V'], scheiben(lambda z: r, 0, h, 200)) or not nah(Z['M'], mantel_vieleck(r, r, h), 1e-6) or not nah(Z['U'] * h, Z['M']): F('Zylinder: V oder M falsch', wo)
    if not nah(Z['O'], 2 * Z['G'] + Z['M']) or not nah(Z['G'], scheiben(lambda z: r, 0, 1, 10)): F('Zylinder: O oder G falsch', wo)
for q in d['abroll']:
    P, r, t = q['P'], q['r'], q['t']; wo = 'r = %s, t = %s' % (r, t)
    L = sum(math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1))
    if not nah(L, 2 * pi * r, 1e-5): F('Abrollen: Bogenlänge ist nicht der Umfang', wo + ': %s' % L)
    mi = P[len(P) // 2]
    if not nah(mi[0], 0) or not nah(mi[1], -r): F('Abrollen: vordere Mantellinie bewegt sich', wo)
    if t == 0 and any(not nah(math.hypot(x, y), r, 1e-9) for x, y in P): F('Abrollen: Anfang ist kein Kreis', wo)
    if t == 1 and (any(not nah(y, -r) for x, y in P) or not nah(P[-1][0] - P[0][0], 2 * pi * r)): F('Abrollen: Ende ist nicht gestreckt', wo)
    if any(not nah(P[i][0], -P[-1 - i][0], 1e-9) or not nah(P[i][1], P[-1 - i][1], 1e-9) for i in range(0, 2001, 100)): F('Abrollen: nicht symmetrisch', wo)
for q in d['kegel']:
    r, h, Kg = q['r'], q['h'], q['K']; wo = 'r = %s, h = %s' % (r, h); S = [0, 0, h]
    if not nah(Kg['m'], dist([r, 0, 0], S)): F('Kegel: Mantellinie falsch', wo)
    if not nah(Kg['V'], scheiben(lambda z: r * (1 - z / h), 0, h), 1e-7): F('Kegel: Volumen falsch', wo)
    if not nah(Kg['M'], mantel_vieleck(r, 0, h), 1e-6) or not nah(Kg['O'], Kg['M'] + pi * r * r): F('Kegel: Mantel oder Oberfläche falsch', wo)
    if not nah(Kg['w'], winkel(sub([r, 0, 0], S), sub([-r, 0, 0], S))): F('Kegel: Öffnungswinkel falsch', wo)
    if not nah(Kg['alpha'] / 360 * pi * Kg['m'] ** 2, Kg['M'], 1e-6): F('Kegel: Sektorwinkel passt nicht zum Mantel', wo)
for q in d['abwickel']:
    P, r, m, t = q['P'], q['r'], q['m'], q['t']; wo = 'r = %s, h = %s, t = %s' % (r, q['h'], t)
    if any(not nah(lae(p), m, 1e-9) for p in P): F('Abwickeln: Punkt hat nicht den Abstand m zur Spitze', wo)
    L = sum(dist(P[i], P[i + 1]) for i in range(len(P) - 1))
    if not nah(L, 2 * pi * r, 1e-5): F('Abwickeln: Bogenlänge ist nicht der Grundkreisumfang', wo + ': %s' % L)
    if t == 0 and (any(not nah(p[2], -q['h']) or not nah(math.hypot(p[0], p[1]), r) for p in P) or dist(P[0], P[-1]) > 1e-9): F('Abwickeln: Anfang ist nicht der Kegel', wo)
    if t == 1:
        if any(abs(p[2]) > 1e-9 for p in P): F('Abwickeln: Ende ist nicht eben', wo)
        al = sum(winkel(P[i], P[i + 100]) for i in range(0, 2000, 100))
        if not nah(al, 360 * r / m, 1e-6) or not nah(al, q and [k for k in d['kegel'] if k['r'] == r and k['h'] == q['h']][0]['K']['alpha'], 1e-6): F('Abwickeln: Sektorwinkel falsch', wo + ': %s' % al)

# Stumpf aus dem ganzen Körper
for q in d['schnitt']:
    h, Q, art = q['h'], q['Q'], q['art']; R, H = 6, 12; wo = 'art %s, h = %s' % (art, h)
    prof = lambda z: R * (1 - z / H)
    fl = (lambda z: 4 * prof(z) ** 2) if art else (lambda z: pi * prof(z) ** 2)
    N = 20000; vol = sum(fl((i + .5) * h / N) for i in range(N)) * h / N
    if not nah(Q['V'], vol, 1e-7): F('Stumpf: Volumen (gross minus klein) falsch', wo)
    if not nah(Q['r'], prof(h)) or not nah(Q['x'], H - h) or not nah(q['x2'], Q['x']): F('Stumpf: r oder Ergänzungshöhe falsch', wo)
    if not nah(Q['x'] / (Q['x'] + h), Q['r'] / R) or not nah(Q['k'], Q['r'] / R): F('Stumpf: Ähnlichkeit verletzt', wo)
    if not nah(Q['Vk'], Q['Vg'] * (Q['r'] / R) ** 3) or not nah(Q['Vg'], (4 * R * R if art else pi * R * R) * H / 3): F('Stumpf: Ergänzungskörper falsch', wo)
    if h == 6 and not nah(Q['V'] / Q['Vg'], 7 / 8): F('Stumpf: halbe Höhe gibt nicht 7/8', wo)
for q in d['ks']:
    R, r, h, S = q['R'], q['r'], q['h'], q['S']; wo = 'R = %s, r = %s, h = %s' % (R, r, h)
    if not nah(S['V'], scheiben(lambda z: R + (r - R) * z / h, 0, h), 1e-7) or not nah(q['V2'], S['V']): F('Kegelstumpf: Volumen falsch', wo)
    if not nah(S['m'], dist([R, 0, 0], [r, 0, h])) or not nah(S['M'], mantel_vieleck(R, r, h), 1e-6): F('Kegelstumpf: Mantellinie oder Mantel falsch', wo)
    if not nah(S['mitte'], pi * ((R + r) / 2) ** 2) or S['mitte'] * h > S['V'] + 1e-9: F('Kegelstumpf: Fläche in halber Höhe', wo)
    if not nah(S['G1'], pi * R * R) or not nah(S['G2'], pi * r * r) or not nah(S['Gm'] ** 2, S['G1'] * S['G2']): F('Kegelstumpf: Flächen falsch', wo)
    if r == 0 and not nah(S['V'], pi * R * R * h / 3): F('Kegelstumpf: Grenzfall Kegel', wo)
    if r == R and not nah(S['V'], pi * R * R * h): F('Kegelstumpf: Grenzfall Zylinder', wo)
for q in d['aehn']:
    k, a, b = q['k'], q['a'], q['b']
    if not nah(b['m'], k * a['m']) or not nah(b['M'], k * k * a['M']) or not nah(b['O'], k * k * a['O']) or not nah(b['V'], k ** 3 * a['V']) or not nah(b['w'], a['w']):
        F('Ähnlichkeit: k, k², k³ verletzt', k)

# Kugel
for q in d['cav']:
    x, C = q['x'], q['C']
    if not nah(C['kreis'], C['ring']) or not nah(C['rs'] ** 2 + x * x, 25) or not nah(C['kreis'], pi * C['rs'] ** 2): F('Cavalieri: Kreis und Ring nicht gleich', x)
halb = sum(q['C']['kreis'] for q in d['cav'][1:-1]) * 0.1 + (d['cav'][0]['C']['kreis'] + d['cav'][-1]['C']['kreis']) * 0.05      # Trapezsumme der Schnittflächen
for q in d['kugel']:
    r, Ku = q['r'], q['K']
    if not nah(Ku['V'], scheiben(lambda z: math.sqrt(max(0, r * r - z * z)), -r, r), 1e-7): F('Kugel: Volumen falsch', r)
    if not nah(Ku['O'], baender(lambda z: math.sqrt(max(0, r * r - z * z)), -r, r, 200000), 1e-5): F('Kugel: Oberfläche falsch', r)
    if not nah(Ku['V'], Ku['O'] * r / 3): F('Kugel: V = O·r/3 verletzt', r)
    if r == 5 and abs(halb - Ku['V'] / 2) > 0.5: F('Kugel: Schnittflächen der Folie ergeben nicht die Halbkugel', halb)
    if not nah(Ku['V'] / (pi * r * r * 2 * r), 2 / 3): F('Kugel: nicht 2/3 des Zylinders', r)
vor = None
for q in d['netz']:
    n, r, N = q['n'], q['r'], q['N']
    E = lambda i, j: [r * math.sin(pi * i / n) * math.cos(pi * j / n), r * math.sin(pi * i / n) * math.sin(pi * j / n), r * math.cos(pi * i / n)]
    O = V = 0.0
    for i in range(n):
        for j in range(2 * n):
            for T in ([E(i, j), E(i + 1, j), E(i + 1, j + 1)], [E(i, j), E(i + 1, j + 1), E(i, j + 1)]):
                O += lae(kreuz(sub(T[1], T[0]), sub(T[2], T[0]))) / 2; V += abs(dot(T[0], kreuz(T[1], T[2]))) / 6
    if not nah(N['O'], O, 1e-9) or not nah(N['V'], V, 1e-9) or not nah(N['hm'], 3 * V / O) or N['anzahl'] != 2 * n * n: F('Kugelnetz: Fläche oder Volumen falsch', n)
    if not (N['O'] < 4 * pi * r * r and N['V'] < 4 / 3 * pi * r ** 3 and N['hm'] < r): F('Kugelnetz: grösser als die Kugel', n)
    if vor and not (N['O'] > vor['O'] and N['V'] > vor['V'] and N['hm'] > vor['hm']): F('Kugelnetz: wächst nicht mit n', n)
    vor = N
    if q['F']:
        if len(q['F']) != 2 * n * n: F('Kugelnetz: Anzahl Flächen', n)
        for f in q['F']:
            P, g = f['P'], f['q']
            if not eben(P) or any(not nah(lae(p), r) for p in P): F('Kugelnetz: Fläche nicht eben oder Ecke nicht auf der Kugel', n)
            if any(abs(dot(sub(p, g['f']), g['f'])) > 1e-9 for p in P) or not nah(lae(g['f']), g['d']): F('Kugelnetz: Fusspunkt des Lots falsch', n)
            A = sum(lae(kreuz(sub(P[k], P[0]), sub(P[k + 1], P[0]))) / 2 for k in range(1, len(P) - 1))
            if not nah(g['A'], A): F('Kugelnetz: Fläche eines Vielecks falsch', n)
n16 = d['netz'][-1]['N']
if abs(n16['O'] / (4 * pi * 25) - 1) > 0.02 or abs(n16['hm'] / 5 - 1) > 0.02: F('Kugelnetz: n = 16 noch weit von der Kugel', n16)
for q in d['teil']:
    r, h, T = q['r'], q['h'], q['T']; prof = lambda z: math.sqrt(max(0, r * r - z * z))
    if not nah(T['Vseg'], scheiben(prof, r - h, r), 1e-7): F('Kugelsegment: Volumen falsch', h)
    if not nah(T['A'], baender(prof, r - h, r, 200000), 1e-4): F('Kugelkappe: Fläche falsch', h)
    if not nah(T['rs'], prof(r - h)) or not nah(T['rs'] ** 2 + (r - h) ** 2, r * r): F('Kugelteil: Schnittkreis falsch', h)
    kegel = pi * prof(r - h) ** 2 * abs(r - h) / 3
    if not nah(abs(T['Vkeg']), kegel) or not nah(T['Vsek'], T['Vseg'] + (kegel if h < r else -kegel)) or not nah(T['Vsek'], T['A'] * r / 3): F('Kugelsektor: Volumen falsch', h)
    if h == 5 and not nah(T['Vseg'], 2 / 3 * pi * 125): F('Kugelsegment: h = r gibt nicht die Halbkugel', h)
# Zusammengesetzte Körper: Profil des ganzen Körpers, Scheiben und Bänder
for q in d['zus']:
    v, r, h, hk, Q = q['v'], q['r'], q['h'], q['hk'], q['Q']; wo = 'v = %s, r = %s, h = %s' % (v, r, h)
    if v == 0:
        vol = scheiben(lambda z: r, 0, h, 100) + scheiben(lambda z: math.sqrt(max(0, r * r - (z - h) ** 2)), h, h + r)
        ob = pi * r * r + baender(lambda z: r, 0, h, 10) + baender(lambda z: math.sqrt(max(0, r * r - (z - h) ** 2)), h, h + r, 200000)
    elif v == 1:
        vol = scheiben(lambda z: r, 0, h, 100) + scheiben(lambda z: r * (1 - (z - h) / hk), h, h + hk)
        ob = pi * r * r + baender(lambda z: r, 0, h, 10) + baender(lambda z: r * (1 - (z - h) / hk), h, h + hk, 10)
    else:
        N = 20000; dz = hk / N
        vol = pi * r * r * (h - hk) + sum(pi * (r * r - (r * (i + .5) / N) ** 2) for i in range(N)) * dz
        ob = pi * r * r + baender(lambda z: r, 0, h, 10) + baender(lambda z: r * z / hk, 0, hk, 10)
    if not nah(Q['Vsum'], vol, 1e-7) or not nah(Q['V'][0] + Q['vz'] * Q['V'][1], Q['Vsum']): F('Zusammengesetzt: Volumen falsch', wo)
    if not nah(Q['Osum'], ob, 1e-4) or not nah(sum(Q['O']), Q['Osum']): F('Zusammengesetzt: Oberfläche falsch', wo + ': %s statt %s' % (Q['Osum'], ob))
    if not nah(Q['m'], math.hypot(r, hk)): F('Zusammengesetzt: Mantellinie falsch', wo)

# Feste Zahlen in Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
hh = d['html']
def steht(text, wozu):
    if text not in hh: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def g(x, n=2): return ('%.*f' % (n, x))
# 1
a, b, c = 6, 3, 2
steht('\\\\(a = %d\\\\), \\\\(b = %d\\\\) und \\\\(c = %d\\\\)' % (a, b, c), 'Auftrag 1')
steht('\\\\(d_{ab} = \\\\sqrt{%d + %d} = \\\\sqrt{%d} \\\\approx %s\\\\) und \\\\(d = \\\\sqrt{%d + %d} = \\\\sqrt{%d} = %d\\\\)' % (a*a, b*b, a*a + b*b, g(math.hypot(a, b)), a*a + b*b, c*c, a*a + b*b + c*c, round(math.sqrt(a*a + b*b + c*c))), 'Lösung 1')
if math.isqrt(a*a + b*b + c*c) ** 2 != a*a + b*b + c*c: F('Lösung 1: d ist nicht ganz')
steht('Stab von \\\\(%d\\\\text{ cm}\\\\)' % math.isqrt(49), 'Auftrag 1')
# 2
G, s, v = 15, 10, 6; h = math.sqrt(s*s - v*v)
steht('\\\\(G = %d\\\\text{ cm}^2\\\\). Seine Seitenkanten sind \\\\(%d\\\\text{ cm}\\\\) lang, die Deckfläche ist gegenüber der Grundfläche um \\\\(%d\\\\text{ cm}\\\\)' % (G, s, v), 'Auftrag 2')
steht('\\\\(h = \\\\sqrt{%d^2 - %d^2} = %d\\\\text{ cm}\\\\). Also \\\\(V = G \\\\cdot h = %d \\\\cdot %d = %d\\\\text{ cm}^3\\\\)' % (s, v, h, G, h, G * h), 'Lösung 2')
steht('fälschlich \\\\(%d\\\\text{ cm}^3\\\\)' % (G * s), 'Lösung 2')
# 3
dm, h = 8, 10; r = dm // 2
steht('Durchmesser \\\\(%d\\\\text{ cm}\\\\) und die Höhe \\\\(%d\\\\text{ cm}\\\\)' % (dm, h), 'Auftrag 3')
steht('\\\\(r = %d\\\\text{ cm}\\\\). Etikett: \\\\(M = 2\\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ cm}^2\\\\)' % (r, r, h, 2*r*h, g(2*pi*r*h)), 'Lösung 3')
steht('\\\\(O = 2\\\\pi \\\\cdot %d \\\\cdot (%d + %d) = %d\\\\pi \\\\approx %s\\\\text{ cm}^2\\\\), \\\\(V = \\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ cm}^3\\\\)' % (r, r, h, 2*r*(r+h), g(2*pi*r*(r+h)), r*r, h, r*r*h, g(pi*r*r*h)), 'Lösung 3')
# 4
steht('\\\\(9\\\\text{ m} \\\\times 4\\\\text{ m}\\\\), seine Höhe ist \\\\(5\\\\text{ m}\\\\)', 'Auftrag 4')
steht('\\\\(V = \\\\dfrac{1}{3} \\\\cdot 9 \\\\cdot 4 \\\\cdot 5 = %d\\\\text{ m}^3\\\\). Das Prisma fasst das Dreifache: \\\\(%d\\\\text{ m}^3\\\\)' % (Fr(9*4*5, 3), 9*4*5), 'Lösung 4')
# 5
a, h = 8, 3; hs = math.hypot(h, a/2); s2 = h*h + a*a//2
steht('\\\\(a = %d\\\\) und \\\\(h = %d\\\\) ein' % (a, h), 'Auftrag 5')
steht('\\\\(h_s = \\\\sqrt{%d^2 + %d^2} = %d\\\\) und \\\\(s = \\\\sqrt{%d^2 + %d} = \\\\sqrt{%d} \\\\approx %s\\\\). \\\\(M = 2 \\\\cdot %d \\\\cdot %d = %d\\\\), \\\\(O = %d + %d = %d\\\\). Probe: \\\\(s = \\\\sqrt{%d^2 + %d^2} = \\\\sqrt{%d}\\\\)'
      % (h, a//2, hs, h, a*a//2, s2, g(math.sqrt(s2)), a, hs, 2*a*hs, a*a, 2*a*hs, a*a + 2*a*hs, hs, a//2, hs*hs + (a//2)**2), 'Lösung 5')
if hs != int(hs) or hs*hs + (a//2)**2 != s2: F('Lösung 5: Zahlen passen nicht')
# 6
r, h = 4, 3; m = math.hypot(r, h)
steht('\\\\(r = %d\\\\text{ cm}\\\\) und \\\\(h = %d\\\\text{ cm}\\\\). Welchen Radius und welchen Winkel' % (r, h), 'Auftrag 6')
steht('\\\\(m = \\\\sqrt{%d^2 + %d^2} = %d\\\\text{ cm}\\\\). Winkel: \\\\(\\\\alpha = \\\\dfrac{%d}{%d} \\\\cdot 360^\\\\circ = %d^\\\\circ\\\\). Mantel: \\\\(M = \\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ cm}^2\\\\)'
      % (r, h, m, r, m, Fr(r * 360, int(m)), r, m, r * m, g(pi * r * m)), 'Lösung 6')
# 7
R, r, h = 6, 2, 8; x = Fr(h * r, R - r); H = x + h
steht('\\\\(R = %d\\\\), \\\\(r = %d\\\\) und \\\\(h = %d\\\\). Bestimme die Ergänzungshöhe' % (R, r, h), 'Auftrag 7')
steht('\\\\(\\\\dfrac{x}{x + %d} = \\\\dfrac{%d}{%d}\\\\) gibt \\\\(x = %d\\\\): Der ganze Kegel ist \\\\(%d\\\\) hoch. \\\\(V = \\\\dfrac{\\\\pi}{3} \\\\cdot %d \\\\cdot %d - \\\\dfrac{\\\\pi}{3} \\\\cdot %d \\\\cdot %d = \\\\dfrac{%d\\\\pi}{3} \\\\approx %s\\\\)'
      % (h, r, R, x, H, R*R, H, r*r, x, R*R*H - r*r*x, g(pi * (R*R*H - r*r*x) / 3)), 'Lösung 7')
if not nah(pi * (R*R*H - r*r*x) / 3, pi * h / 3 * (R*R + R*r + r*r)): F('Lösung 7: passt nicht zur Stumpfformel')
if H != 12: F('Lösung 7: mit dem Regler nicht einstellbar (H = 12)')
# 8
R, r, h = 9, 4, 12; m = math.hypot(h, R - r)
steht('\\\\(R = %d\\\\text{ cm}\\\\), \\\\(r = %d\\\\text{ cm}\\\\) und \\\\(h = %d\\\\text{ cm}\\\\)' % (R, r, h), 'Auftrag 8')
steht('\\\\(m = \\\\sqrt{%d^2 + %d^2} = %d\\\\text{ cm}\\\\), \\\\(M = \\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ cm}^2\\\\), \\\\(V = \\\\dfrac{%d\\\\pi}{3}\\\\,(%d + %d + %d) = %d\\\\pi \\\\approx %s\\\\text{ cm}^3\\\\)'
      % (h, R - r, m, R + r, m, (R + r) * m, g(pi * (R + r) * m), h, R*R, R*r, r*r, h * (R*R + R*r + r*r) // 3, g(pi * h * (R*R + R*r + r*r) / 3)), 'Lösung 8')
# 9
k, O, V = 50, 240, 400
steht('\\\\(1 : %d\\\\)' % k, 'Auftrag 9'); steht('Oberfläche \\\\(%d\\\\text{ cm}^2\\\\) und das Volumen \\\\(%d\\\\text{ cm}^3\\\\)' % (O, V), 'Auftrag 9')
tsd = lambda n: '{:,}'.format(n).replace(',', '\\\\,')
steht('\\\\(%d \\\\cdot %d^2 = %s\\\\text{ cm}^2 = %d\\\\text{ m}^2\\\\). Volumen: \\\\(%d \\\\cdot %d^3 = %s\\\\text{ cm}^3 = %d\\\\text{ m}^3\\\\)' % (O, k, tsd(O*k*k), O*k*k // 10**4, V, k, tsd(V*k**3), V*k**3 // 10**6), 'Lösung 9')
# 10
r, x = 5, 4
steht('Schnitthöhe \\\\(x = %d\\\\) ein' % x, 'Auftrag 10')
steht('\\\\(r_s = \\\\sqrt{%d - %d} = %d\\\\). Kreis: \\\\(%d\\\\pi \\\\approx %s\\\\). Ring: \\\\(%d\\\\pi - %d\\\\pi = %d\\\\pi\\\\), gleich gross. Kugel: \\\\(V = \\\\dfrac{4}{3}\\\\pi \\\\cdot %d^3 = \\\\dfrac{%d\\\\pi}{3} \\\\approx %s\\\\)'
      % (r*r, x*x, math.isqrt(r*r - x*x), r*r - x*x, g(pi * (r*r - x*x)), r*r, x*x, r*r - x*x, r, 4 * r**3, g(4 / 3 * pi * r**3)), 'Lösung 10')
# 11
V = 288; r3 = Fr(3 * V, 4); r = round(float(r3) ** (1 / 3))
if r ** 3 != r3: F('Lösung 11: r nicht ganz')
steht('Volumen \\\\(%d\\\\pi\\\\text{ cm}^3\\\\)' % V, 'Auftrag 11')
steht('\\\\(r^3 = \\\\dfrac{3 \\\\cdot %d}{4} = %d\\\\), also \\\\(r = %d\\\\text{ cm}\\\\). \\\\(O = 4\\\\pi \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ cm}^2\\\\). Probe: \\\\(\\\\dfrac{1}{3} \\\\cdot %d\\\\pi \\\\cdot %d = %d\\\\pi\\\\)'
      % (V, r3, r, r*r, 4*r*r, g(4*pi*r*r), 4*r*r, r, Fr(4*r*r*r, 3)), 'Lösung 11')
# 12
r, h = 5, 1
steht('Stelle \\\\(h = %d\\\\) ein' % h, 'Auftrag 12')
steht('\\\\(r_s = \\\\sqrt{%d^2 - %d^2} = %d\\\\). Kappe: \\\\(A = 2\\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\). Sektor: \\\\(V = \\\\dfrac{%d\\\\pi}{3} \\\\approx %s\\\\). Segment: \\\\(V = \\\\dfrac{\\\\pi}{3} \\\\cdot (%d - %d) = \\\\dfrac{%d\\\\pi}{3} \\\\approx %s\\\\)'
      % (r, r - h, math.isqrt(r*r - (r-h)**2), r, h, 2*r*h, g(2*pi*r*h), 2*r*r*h, g(2*pi*r*r*h/3), 3*r*h*h, h**3, h*h*(3*r - h), g(pi*h*h*(3*r - h)/3)), 'Lösung 12')
# 13
r, h, hk = 3, 6, 4; m = math.hypot(r, hk)
steht('\\\\(r = %d\\\\text{ m}\\\\) und \\\\(h = %d\\\\text{ m}\\\\) und einem Kegeldach der Höhe \\\\(%d\\\\text{ m}\\\\)' % (r, h, hk), 'Auftrag 13')
steht('\\\\(V = \\\\pi \\\\cdot %d \\\\cdot %d + \\\\dfrac{1}{3}\\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ m}^3\\\\). Mantellinie: \\\\(m = \\\\sqrt{%d^2 + %d^2} = %d\\\\text{ m}\\\\). Aussenfläche: \\\\(2\\\\pi \\\\cdot %d \\\\cdot %d + \\\\pi \\\\cdot %d \\\\cdot %d = %d\\\\pi \\\\approx %s\\\\text{ m}^2\\\\)'
      % (r*r, h, r*r, hk, r*r*h + r*r*hk // 3, g(pi * (r*r*h + r*r*hk / 3)), r, hk, m, r, h, r, m, 2*r*h + r*m, g(pi * (2*r*h + r*m))), 'Lösung 13')
if hk != d['zus'][0]['hk']: F('Auftrag 13: Kegelhöhe ist nicht die der Folie')
# feste Formeln der Folien
for t in ['d = a\\\\sqrt{3}', 'O = 2\\\\pi r^2 + 2\\\\pi r h = 2\\\\pi r\\\\,(r + h)', 'V = \\\\dfrac{1}{3}\\\\, G \\\\cdot h', 'M = \\\\pi\\\\, \\\\ca{r}\\\\, \\\\cc{m}', 'V = \\\\dfrac{h}{3}\\\\left(G_1 + \\\\sqrt{G_1 G_2} + G_2\\\\right)',
          'M = \\\\pi\\\\,(R + r)\\\\,m', 'V_{\\\\text{Kugel}} = \\\\dfrac{4}{3}\\\\,\\\\pi r^3', 'O = 4\\\\pi r^2', 'A = 2\\\\pi r h', 'V = \\\\tfrac{1}{3} A\\\\,r = \\\\tfrac{2\\\\pi r^2 h}{3}', 'V_{\\\\text{Segment}} = \\\\dfrac{\\\\pi h^2}{3}\\\\,(3r - h)',
          '\\\\left(\\\\tfrac{1}{2}\\\\right)^3 = \\\\tfrac{1}{8}']:
    steht(t, 'Formel der Folie')
if not nah(math.sqrt(3) * 4, math.sqrt(48)): F('Würfeldiagonale')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Stereometrie: ${d.blick.length} Blickrichtungen, ${d.koerper.length} Körper (Volumen, Sichtbarkeit), ${d.schichten.length} Schichtstapel, ${d.treppe.length} Treppenkörper, ` +
  `${d.zyl.length + d.kegel.length} Zylinder und Kegel, ${d.abroll.length + d.abwickel.length} Abwicklungen, ${d.schnitt.length + d.ks.length} Stümpfe, ${d.netz.length} Kugelnetze, ` +
  `${d.teil.length} Kugelteile, ${d.zus.length} zusammengesetzte Körper · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
