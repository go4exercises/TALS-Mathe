#!/usr/bin/env node
// Selbsttest der Präsentation Polynomfunktionen (praesentationen/polynomfunktionen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_polynomfunktionen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen):
//   - Produktform → Grundform (ausLF): eigenes Ausmultiplizieren mit Brüchen; die TeX-Texte von polyTeX, polyTxt und lfTeX
//     werden zurückgelesen und müssen dasselbe Polynom ergeben (alle Reglerwerte von Folie 1, ein Gitter von Folie 3 und 4).
//   - Nullstellen (Halbieren, Berührstellen): quadratfreier Teil über den ggT mit der Ableitung, dann Durand-Kerner.
//   - Extrempunkte (Abtasten, Goldener Schnitt, ohne Ableitung): Nullstellen der Ableitung mit Vorzeichenwechsel.
//   - Symmetrie aus den Exponenten: f(−x) mit f(x) und −f(x) an Stützstellen verglichen.
//   - Verhalten aussen: Vorzeichen von f(±1000).
//   - Vorzeichenverlauf nach der Regel «Wechsel bei ungerader Vielfachheit»: Funktionswert in jeder Intervallmitte.
//   - Streckfaktor aus einem Punkt (ganzes Zugfeld von Folie 6): f(x_P) = y_P mit dem ausmultiplizierten Polynom.
//   - Schachtel: Volumen aus Länge, Breite, Höhe; Maximum aus der quadratischen Gleichung V'(x) = 0 (Lösungsformel).
//   - Biquadratische Gleichung (alle Reglerwerte von Folie 9): reelle Nullstellen von x⁴ + px² + q; der Text nennt gleich viele.
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'polynomfunktionen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, horner, grad, polymul, ausLF, prodLF, ausRM, polyTeX, polyTxt, lfTeX, gold, nullstellen, extrema,
  symmetrie, aussen, aAusPunkt, vorzeichen, vzStelle, schachtel, biquad, menge, biquadText,
  tabelle, umkehr, tabZeile, TAB_KOPF, einkreisen, F2, E5, R6, F7, F8, F9T, START9T, G9, BLECH };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const d = {};

// 1 Grundform als Text: alle Reglerwerte (a3, a2 fein; a1, a0 jeder zweite Wert)
d.grundform = [];
for (const a3 of bereich(-1, 1, 0.25)) for (const a2 of bereich(-2, 2, 0.5)) for (const a1 of bereich(-4, 4, 1)) for (const a0 of bereich(-4, 4, 1)) {
  const c = [a3, a2, a1, a0], tex = K.polyTeX(c, 2), txt = K.polyTxt(c, 2);
  kaputt(tex + txt, 'Grundform ' + c);
  d.grundform.push({ c, tex, txt, grad: K.grad(c), bunt: K.polyTeX(c, 2, ['ca', 'cb', 'ch', 'cc']) });
}
// 3 und 4 Produktform: Gitter von Nullstellen und Streckfaktoren
d.produkt = [];
const gitter = bereich(-4.5, 4.5, 1.5);
for (const a of bereich(-2, 2, 0.5)) for (const r1 of gitter) for (const r2 of gitter) for (const r3 of [-3.5, -1, 0, 0.5, 2, 4.5]) {
  const R = [r1, r2, r3], c = K.ausLF(a, R);
  const o = { a, R, c, tex: K.polyTeX(c, 4), lf: K.lfTeX(a, R, 2), lf1: K.lfTeX(a, R, 2, null, false), wert: [-2.25, 0.5, 3].map(x => K.prodLF(a, R, x)) };
  kaputt(o.tex + o.lf + o.lf1, 'Produktform ' + a + ' ' + R);
  d.produkt.push(o);
}
for (const [a, R] of [[1, [-2, 1]], [0.5, [-2, 1, 1]], [0.5, [-2, 1, 1, 1]], [0.5, [-2, 0.4, 1.6]], [0.5, [-2, 0.25, 1, 1.75]], [-1, [0, 0, 3]], [1, [0]], [-0.1, K.ausRM(K.E5[1].RM)], [0.1, K.ausRM(K.E5[2].RM)]]) {
  const c = K.ausLF(a, R);
  d.produkt.push({ a, R, c, tex: K.polyTeX(c, 6), lf: K.lfTeX(a, R, 2), lf1: K.lfTeX(a, R, 2, null, false), wert: [-2.25, 0.5, 3].map(x => K.prodLF(a, R, x)) });
}
// Nullstellen und Extrempunkte: alle Funktionen der Folien, dazu Berührstellen und Sattel
const V = x => K.schachtel(K.BLECH[0], K.BLECH[1], x), VC = [4, -2 * (K.BLECH[0] + K.BLECH[1]), K.BLECH[0] * K.BLECH[1], 0];
const lf = (a, R, lo, hi) => ({ c: K.ausLF(a, R), lo, hi, a, R });   // aus der Produktform: python3 multipliziert selbst exakt aus
const kurven = [
  ...K.F2.map(c => ({ c, lo: -4, hi: 4 })), ...K.F7.map(c => ({ c, lo: -4.5, hi: 4.5 })), ...K.F8.map(c => ({ c, lo: -3, hi: 4 })),
  ...K.E5.map(e => lf(e.a, K.ausRM(e.RM), -5, 5)),
  { c: K.G9[0].c, lo: -1.5, hi: 4.5 }, { c: K.G9[1].c, lo: -3, hi: 4 },
  lf(1, [-2, 1], -4, 4), lf(0.5, [-2, 1, 1], -4, 4), lf(0.5, [-2, 1, 1, 1], -4, 4),
  lf(0.5, [-2, 0.4, 1.6], -4, 4), lf(0.5, [-2, 0.25, 1, 1.75], -4, 4),
  ...[-1, -0.5, 0.25, 1].map(a => lf(a, K.R6, -4, 6)),
  { c: VC, lo: -1, hi: 13 }, { c: [VC[0], VC[1], VC[2], -500], lo: 0, hi: 9 }, { c: [1, 0, -9, 0], lo: -4, hi: 4 }, { c: [1, 0, -13, 0, 36], lo: -4, hi: 4 },
];
d.kurven = kurven.map(q => { const fn = x => K.horner(q.c, x); return { ...q, null: K.nullstellen(fn, q.lo, q.hi), ext: K.extrema(fn, q.lo, q.hi), sym: K.symmetrie(q.c), aussen: K.aussen(q.c) }; });
d.sym = [[1, 0, -3, 0, 0, 0, 5], [2, 0, -1, 0, 4, 0], [1, 0, 0, 1], [0, 0, 1, 0, 0], [0, 2, 0], [3], [0, 0, 0], [1, 1]].map(c => ({ c, sym: K.symmetrie(c), grad: K.grad(c) }));
d.blechVC = { VC, wert: bereich(0.5, 8.5, 0.1).map(x => [x, V(x), K.horner(VC, x)]), max: K.extrema(V, 0, K.BLECH[1] / 2), blech: K.BLECH };
// 5 Vorzeichenverlauf
d.vz = [...K.E5, { a: -1, RM: [[-1, 2], [2, 1]] }, { a: 1, RM: [[0, 1], [-3, 2], [2, 3]] }, { a: -2, RM: [[1, 4]] }].map(e => ({
  a: e.a, RM: e.RM, I: K.vorzeichen(e.a, e.RM).map(i => ({ von: Number.isFinite(i.von) ? i.von : null, bis: Number.isFinite(i.bis) ? i.bis : null, s: i.s })),
  stellen: bereich(-4.5, 4.5, 0.5).map(x => ({ x, ...K.vzStelle(e.a, e.RM, x) })) }));
// 6 Streckfaktor: ganzes Zugfeld
d.punkt = [];
for (const x of bereich(-3.5, 5.5, 0.5)) for (const y of bereich(-7, 7, 0.5)) d.punkt.push({ P: [x, y], a: K.aAusPunkt(K.R6, [x, y]) });
d.R6 = K.R6;
// 9 Gleichungen
d.g9 = K.G9.map(g => ({ c: g.c, L: g.L, fak: g.fak || null }));
d.biquad = bereich(-3, 6, 1).map(t => { const b = K.biquadText(t); b.text.forEach((s, i) => kaputt(s, `Substitution t=${t} Text ${i + 1}`)); return { t, x: b.x, text: b.text, roh: K.biquad(-(1 + t), t) }; });
for (const [p, q] of [[0, 1], [-4, 4], [2, 1], [0, 0], [-5, 6], [3, -4]]) d.biquad.push({ p, q, x: K.biquad(p, q).x, text: null });
// Wertetabellen: Zeilen, Umkehr, Anzeigezeilen, Einkreisen (Thema 9, Auftrag 9, Schachtel)
d.tab = [];
{ const VCt = [4, -2 * (K.BLECH[0] + K.BLECH[1]), K.BLECH[0] * K.BLECH[1], 0];
  for (const c of [K.F9T, [1, -3, -1, 4], VCt, [-1, 3, 0], [1, -3, 0], ...K.F8])   // x(3 − x): zwei gleiche Werte nebeneinander
    for (const step of [1, 0.1, 0.01]) for (const start of [-2, -1, 0, 0.2, 0.28, 1, 2.1, 2.3, 2.38, 3, 3.3])
      for (const art of ['H', 'T']) { const fn = x => K.horner(c, x), T = K.tabelle(fn, start, step), i = K.umkehr(T, art);
        const zeilen = T.map(q => K.tabZeile(q.x, q.y)); zeilen.forEach(t => { if (/\.\d{7,}|e|NaN|,/.test(t)) melde('Tabellenzeile mit Gleitkommarest', t); });
        T.forEach(q => { if (String(q.x).length > 6) melde('Tabelle: x nicht sauber gerundet', q.x); });
        d.tab.push({ c, start, step, art, x: T.map(q => q.x), y: T.map(q => q.y), i, zeilen }); }
  d.kreis = [[K.F9T, K.START9T, 'H'], [K.F9T, K.START9T, 'T'], [[1, -3, -1, 4], 0, 'T'], [VCt, 0, 'H']].map(([c, start, art]) => ({ c, start, art, E: K.einkreisen(x => K.horner(c, x), start, art) }));
  d.tabKopf = K.TAB_KOPF; }
d.html = html;

// Anker der Rücklinks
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
import json, math, re, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:140]])

def B(c): return [a if isinstance(a, Fr) else Fr(str(a)) for a in c]
def kurz(c):
    c = list(c)
    while len(c) > 1 and c[0] == 0: c = c[1:]
    return c
def wert(c, x):
    s = 0
    for a in c: s = s * x + a
    return s
def mal(p, q):
    o = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q): o[i + j] += a * b
    return o
def abl(c):
    n = len(c) - 1
    return [a * (n - i) for i, a in enumerate(c[:-1])] or [Fr(0)]
def teile(p, q):   # Polynomdivision mit Brüchen: Quotient, Rest
    p, q = kurz(p), kurz(q); quo = []
    while len(p) >= len(q):
        f = p[0] / q[0]; quo.append(f)
        p = [a - f * b for a, b in zip(p, q + [0] * (len(p) - len(q)))][1:]
    return quo or [Fr(0)], kurz(p or [Fr(0)])
def ggt(p, q):
    p, q = kurz(p), kurz(q)
    while any(q): p, q = q, teile(p, q)[1]
    return p
def quadratfrei(c):
    c = kurz(c)
    if len(c) < 2: return c
    return teile(c, ggt(c, abl(c)))[0]
def durand_kerner(c):
    c = [complex(a) / complex(c[0]) for a in c]; n = len(c) - 1
    if n < 1: return []
    R = 1 + max(abs(a) for a in c[1:]); z = [R * (0.4 + 0.9j) ** k for k in range(n)]
    for _ in range(3000):
        neu = []
        for i in range(n):
            nen = 1
            for j in range(n):
                if j != i: nen *= z[i] - z[j]
            neu.append(z[i] - wert(c, z[i]) / nen)
        dz = max(abs(a - b) for a, b in zip(neu, z)); z = neu
        if dz < 1e-15: break
    return z
def reell(c, lo=-1e9, hi=1e9):   # verschiedene reelle Nullstellen, aufsteigend
    q = quadratfrei(B(c))
    return sorted(w.real for w in durand_kerner([float(a) for a in q]) if abs(w.imag) < 1e-8 and lo - 1e-9 <= w.real <= hi + 1e-9)
def gleich(A, Bq, tol=1e-6): return len(A) == len(Bq) and all(abs(a - b) <= tol for a, b in zip(A, Bq))

HOCH = {'⁰': 0, '¹': 1, '²': 2, '³': 3, '⁴': 4, '⁵': 5, '⁶': 6}
def lies_grundform(s, n):   # '-0.5x^{3} + 2x - 1' → Koeffizienten absteigend, Länge n + 1
    s = s.replace(' ', '')
    out = [Fr(0)] * (n + 1)
    if s == '0': return out
    weg = ''
    for m in re.finditer(r'([+-]?)(\d+(?:\.\d+)?)?(x(?:\^\{(\d+)\})?)?', s):
        if not m.group(0): continue
        if not m.group(2) and not m.group(3): return None
        weg += m.group(0)
        e = 0 if not m.group(3) else int(m.group(4) or 1)
        out[n - e] += (-1 if m.group(1) == '-' else 1) * (Fr(m.group(2)) if m.group(2) else 1)
    return out if weg == s else None
def lies_klartext(s, n):
    s = s.replace('−', '-')
    for k, v in HOCH.items(): s = s.replace('x' + k, 'x^{%d}' % v)
    return lies_grundform(s, n)
def lies_produkt(s):   # '0.5\,(x + 2)(x - 1)^{2}' → ausmultipliziert
    s = s.replace(' ', '')
    if s == '0': return [Fr(0)]
    m = re.match(r'(-?)(\d+(?:\.\d+)?)?(\\,)?', s); rest = s[m.end():]
    p = [(-1 if m.group(1) else 1) * (Fr(m.group(2)) if m.group(2) else 1)]
    weg = ''
    for f in re.finditer(r'(?:x|\(x([+-])(\d+(?:\.\d+)?)\))(?:\^\{(\d+)\})?', rest):
        weg += f.group(0)
        r = Fr(0) if not f.group(1) else (Fr(f.group(2)) if f.group(1) == '-' else -Fr(f.group(2)))
        for _ in range(int(f.group(3) or 1)): p = mal(p, [1, -r])
    return p if weg == rest else None

# 1 Grundform
for g in d['grundform']:
    c = B(g['c'])
    if lies_grundform(g['tex'], 3) != c: F('polyTeX: Text ergibt nicht das Polynom', '%s: %s' % (g['c'], g['tex']))
    if lies_klartext(g['txt'], 3) != c: F('polyTxt: Text ergibt nicht das Polynom', '%s: %s' % (g['c'], g['txt']))
    ohne = re.sub(r'\\c[abhc]\{([^{}]*(?:\{\d+\})?)\}', r'\1', g['bunt'])
    if lies_grundform(ohne, 3) != c: F('polyTeX mit Farben: Text ergibt nicht das Polynom', '%s: %s' % (g['c'], g['bunt']))
    gr = next((3 - i for i, a in enumerate(c) if a != 0), -1)
    if gr != g['grad']: F('Grad falsch', g['c'])

# 3, 4 Produktform
for p in d['produkt']:
    soll = [Fr(str(p['a']))]
    for r in p['R']: soll = mal(soll, [1, -Fr(str(r))])
    wo = 'a = %s, Nullstellen %s' % (p['a'], p['R'])
    if len(soll) != len(p['c']) or any(abs(float(a) - b) > 1e-9 for a, b in zip(soll, p['c'])): F('ausLF: Grundform falsch', wo)
    n = len(soll) - 1
    if lies_grundform(p['tex'], n) != soll: F('polyTeX der Grundform falsch', wo + ': ' + p['tex'])
    for name in ('lf', 'lf1'):
        q = lies_produkt(p[name])
        if q is None or kurz(q) != kurz(soll): F('lfTeX: Text ergibt nicht das Polynom', wo + ': ' + p[name])
    if any(abs(float(wert(soll, Fr(str(x)))) - w) > 1e-9 for x, w in zip((-2.25, 0.5, 3), p['wert'])): F('prodLF: Wert falsch', wo)

# Nullstellen, Extrempunkte, Symmetrie, Verhalten aussen
def exakt(k):   # Koeffizienten als Brüche; aus der Produktform, wo die Kurve so gegeben ist
    if 'R' not in k: return B(k['c'])
    p = [Fr(str(k['a']))]
    for r in k['R']: p = mal(p, [1, -Fr(str(r))])
    if any(abs(float(a) - b) > 1e-9 for a, b in zip(p, k['c'])): F('ausLF: Grundform der Kurve falsch', k['c'])
    return p
for k in d['kurven']:
    c = exakt(k); wo = str(k['c'])
    soll = reell(c, k['lo'], k['hi'])
    if not gleich(k['null'], soll, 1e-4): F('Nullstellen falsch', wo + ': %s statt %s' % (k['null'], soll))
    a1 = abl(c); ext = []
    for x in reell(a1, k['lo'], k['hi']):
        if x <= k['lo'] + 1e-9 or x >= k['hi'] - 1e-9: continue
        l, r = wert(a1, Fr(x) - Fr(1, 1000)), wert(a1, Fr(x) + Fr(1, 1000))
        if l > 0 > r: ext.append((x, 'H'))
        elif l < 0 < r: ext.append((x, 'T'))
    ist = [(e['x'], e['art']) for e in k['ext']]
    if len(ist) != len(ext) or any(abs(a[0] - b[0]) > 1e-5 or a[1] != b[1] for a, b in zip(ist, ext)): F('Extrempunkte falsch', wo + ': %s statt %s' % (ist, ext))
    for e in k['ext']:
        if abs(float(wert(c, Fr(e['x']))) - e['y']) > 1e-9: F('Extrempunkt: y-Wert falsch', wo)
    if len(ext) > max(0, len(kurz(c)) - 2): F('mehr als n − 1 Extremstellen', wo)
def sym(c):
    c = B(c); g = all(wert(c, Fr(x)) == wert(c, -Fr(x)) for x in (1, 2, Fr(7, 3), 5)); u = all(wert(c, Fr(x)) == -wert(c, -Fr(x)) for x in (1, 2, Fr(7, 3), 5))
    return 'gerade' if g else 'ungerade' if u else 'keine'   # Nullfunktion: beides, der Kern sagt 'gerade'
for k in d['kurven'] + d['sym']:
    if k['sym'] != sym(k['c']): F('Symmetrie falsch', '%s: %s' % (k['c'], k['sym']))
for k in d['sym']:
    c = kurz(B(k['c'])); gr = -1 if not any(c) else len(c) - 1
    if gr != k['grad']: F('Grad falsch', k['c'])
for k in d['kurven']:
    c = exakt(k); a = k['aussen']
    vz = lambda v: (v > 0) - (v < 0)
    if a is None or a['links'] != vz(wert(c, Fr(-1000))) or a['rechts'] != vz(wert(c, Fr(1000))) or a['n'] != len(kurz(c)) - 1: F('Verhalten aussen falsch', k['c'])

# 5 Vorzeichenverlauf: Funktionswert in der Mitte jedes Intervalls, dazu jede Teststelle
for v in d['vz']:
    p = [Fr(str(v['a']))]
    for r, m in v['RM']:
        for _ in range(m): p = mal(p, [1, -Fr(str(r))])
    wo = 'a = %s, %s' % (v['a'], v['RM'])
    stellen = sorted(set(r for r, m in v['RM']))
    if len(v['I']) != len(stellen) + 1: F('Vorzeichenverlauf: Anzahl Intervalle', wo); continue
    for i, I in enumerate(v['I']):
        lo = I['von'] if I['von'] is not None else stellen[0] - 2
        hi = I['bis'] if I['bis'] is not None else stellen[-1] + 2
        if (I['von'] is None) != (i == 0) or (I['bis'] is None) != (i == len(stellen)): F('Vorzeichenverlauf: Grenzen falsch', wo)
        w = wert(p, (Fr(str(lo)) + Fr(str(hi))) / 2)
        if (w > 0) - (w < 0) != I['s']: F('Vorzeichenverlauf falsch', wo + ' auf [%s, %s]' % (lo, hi))
    for s in v['stellen']:
        w = wert(p, Fr(str(s['x'])))
        if (w > 0) - (w < 0) != s['f']: F('Vorzeichen an der Teststelle falsch', wo + ', x = %s' % s['x'])
        pr = s['a']
        for q in s['fak']: pr *= q
        if pr != s['f']: F('Vorzeichen der Faktoren passen nicht zum Produkt', wo + ', x = %s' % s['x'])

# 6 Streckfaktor
grund = [Fr(1)]
for r in d['R6']: grund = mal(grund, [1, -Fr(str(r))])
for q in d['punkt']:
    x, y = q['P']
    if x in d['R6']:
        if q['a'] is not None: F('Streckfaktor über einer Nullstelle', q['P'])
    elif q['a'] is None or abs(q['a'] * float(wert(grund, Fr(str(x)))) - y) > 1e-9: F('Streckfaktor falsch: Graph geht nicht durch P', q['P'])

# 10 Schachtel
l, b = d['blechVC']['blech']
if d['blechVC']['VC'] != [4, -2 * (l + b), l * b, 0]: F('Schachtel: Grundform falsch', d['blechVC']['VC'])
for x, v1, v2 in d['blechVC']['wert']:
    soll = (l - 2 * x) * (b - 2 * x) * x
    if abs(v1 - soll) > 1e-9 or abs(v2 - soll) > 1e-9: F('Schachtel: Volumen falsch', x)
xm = (l + b - math.sqrt(l * l - l * b + b * b)) / 6          # 12x² − 4(l + b)x + lb = 0, kleinere Lösung
m = d['blechVC']['max']
if len(m) != 1 or m[0]['art'] != 'H' or abs(m[0]['x'] - xm) > 1e-6 or abs(m[0]['y'] - (l - 2 * xm) * (b - 2 * xm) * xm) > 1e-6: F('Schachtel: Maximum falsch', m)

# 9 Gleichungen
for g in d['g9']:
    if not gleich(sorted(g['L']), reell(g['c'])): F('Gleichung: Lösungsmenge falsch', g['c'])
    if g['fak']:
        p = [Fr(1)]
        for f in g['fak']: p = mal(p, B(f))
        if p != B(g['c']): F('Gleichung: Produkt der Faktoren falsch', g['fak'])
for q in d['biquad']:
    c = [1, 0, -(1 + q['t']), 0, q['t']] if 't' in q else [1, 0, q['p'], 0, q['q']]
    soll = reell(c)
    if not gleich(q['x'], soll): F('Biquadratische Gleichung: Lösungen falsch', '%s: %s statt %s' % (c, q['x'], soll))
    if q['text']:
        t = q['text'][2]; men = t[t.index('(L = '):]
        n = 0 if '\\{\\,\\}' in men else men.count(';') + 1
        if n != len(soll): F('Biquadratische Gleichung: Text nennt nicht alle Lösungen', '%s: %s' % (c, men))
        for u in q['roh']['u']:
            if abs(u * u - (1 + q['t']) * u + q['t']) > 1e-9: F('Biquadratische Gleichung: u falsch', c)
        g = lies_grundform(re.search(r'Aus \\\((.*?) = 0\\\)', q['text'][0]).group(1), 4)
        if g != B(c): F('Biquadratische Gleichung: Text nennt die falsche Gleichung', c)

h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def tex(c):   # Grundform wie in den Lösungen geschrieben (x^3 ohne Klammern)
    s = ''; n = len(c) - 1
    for i, a in enumerate(c):
        if a == 0: continue
        e = n - i; bt = abs(a); zahl = ('' if bt == 1 and e else (str(int(bt)) if bt == int(bt) else str(float(bt))))
        s += (' - ' if a < 0 else ' + ') if s else ('-' if a < 0 else '')
        s += zahl + ('' if e == 0 else 'x' if e == 1 else 'x^%d' % e)
    return s
# Wertetabellen: x = Start + i·Step exakt (Dezimalbrüche), Werte, Zeile der Umkehr, Anzeige
def dez(v): return Fr(repr(v) if not isinstance(v, int) else v)
def umkehr(Y, art):
    for i in range(1, len(Y) - 1):
        if (Y[i] > Y[i-1] and Y[i] >= Y[i+1]) if art == 'H' else (Y[i] < Y[i-1] and Y[i] <= Y[i+1]): return i
    return -1
for t in d['tab']:
    c = B(t['c']); X = [dez(t['start']) + i * dez(t['step']) for i in range(21)]; Y = [wert(c, x) for x in X]
    if len(t['x']) != 21 or any(dez(a) != b for a, b in zip(t['x'], X)): F('Tabelle: x-Werte falsch', '%s Start %s Step %s' % (t['c'], t['start'], t['step']))
    if any(abs(a - float(b)) > 1e-9 * max(1, abs(float(b))) for a, b in zip(t['y'], Y)): F('Tabelle: Funktionswerte falsch', '%s Start %s Step %s' % (t['c'], t['start'], t['step']))
    if umkehr(Y, t['art']) != t['i']: F('Tabelle: Zeile der Umkehr falsch', '%s Start %s Step %s %s: %s statt %s' % (t['c'], t['start'], t['step'], t['art'], t['i'], umkehr(Y, t['art'])))
    for s, x, y in zip(t['zeilen'], X, Y):
        teile_ = s.split()
        if len(s) < len(d['tabKopf']) or (abs(y) < 1000 and len(s) != len(d['tabKopf'])) or len(teile_) != 2 or Fr(teile_[0]) != x or abs(Fr(teile_[1]) - y) > Fr(5, 10**6) + Fr(1, 10**9) or len(teile_[1].split('.')[-1]) > 5 and '.' in teile_[1]:
            F('Tabelle: Anzeigezeile falsch', repr(s) + ' für x = %s, y = %s' % (float(x), float(y)))
for k in d['kreis']:
    c = B(k['c']); E = k['E']
    if [e['step'] for e in E] != [1, 0.1, 0.01]: F('Einkreisen: nicht drei Stufen', k['c']); continue
    start = dez(k['start'])
    for e in E:
        st_ = dez(e['step']); X = [start + i * st_ for i in range(21)]; Y = [wert(c, x) for x in X]; i = umkehr(Y, k['art'])
        if dez(e['start']) != start or i != e['i'] or dez(e['x']) != X[i] or dez(e['lo']) != X[i-1] or dez(e['hi']) != X[i+1] or abs(e['y'] - float(Y[i])) > 1e-9:
            F('Einkreisen: Stufe falsch', '%s Step %s' % (k['c'], e['step']))
        # die wahre Extremstelle (Nullstelle der Ableitung) liegt zwischen den Nachbarzeilen
        if not any(float(X[i-1]) <= w <= float(X[i+1]) for w in reell(abl(c))): F('Einkreisen: Extremstelle nicht zwischen den Nachbarzeilen', '%s Step %s' % (k['c'], e['step']))
        start = X[i-1]
kr = {(tuple(k['c']), k['art']): k['E'] for k in d['kreis']}
g9 = kr[((1, -3, -1, 4), 'T')]
steht('Step \\\\(1\\\\): kleinster Wert bei \\\\(x = %g\\\\). Start \\\\(%g\\\\), Step \\\\(0.1\\\\): bei \\\\(x = %g\\\\). Start \\\\(%g\\\\), Step \\\\(0.01\\\\): bei \\\\(x = %g\\\\) mit \\\\(g(%g) \\\\approx %.2f\\\\). Also \\\\(T(%g \\\\mid %.2f)\\\\)'
      % (g9[0]['x'], g9[1]['start'], g9[1]['x'], g9[2]['start'], g9[2]['x'], g9[2]['x'], g9[2]['y'], g9[2]['x'], g9[2]['y']), 'Lösung 9')
steht('\\\\(g(x) = %s\\\\)' % tex(B([1, -3, -1, 4])), 'Auftrag 9')
steht('Start \\\\(%d\\\\), Step \\\\(1\\\\)' % d['kreis'][0]['start'], 'Folie 9')
f9 = d['kreis'][0]['c']
if f9 != [0.5, -2, 1, 2]: F('Folie 9: andere Funktion als geprüft', f9)

# Feste Zahlen in Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
f1 = B([0.5, -1, -2, 3])
steht('\\\\(f(2) = 4 - 4 - 4 + 3 = %d\\\\)' % wert(f1, 2), 'Lösung 1')
if (Fr(1, 2) * 8, -1 * 4, -2 * 2) != (4, -4, -4): F('Lösung 1: Summanden', '')
steht('bleibt \\\\(%s\\\\)' % tex(f1[1:]), 'Lösung 1')
f3 = mal(mal(mal([Fr(1, 2)], [1, 2]), [1, -1]), [1, -3])
steht('= %s\\\\)' % tex(f3), 'Lösung 3'); steht('\\\\(f(0) = %d\\\\)' % wert(f3, 0), 'Lösung 3')
steht('Grad \\\\(1 + 2 + 3 = %d\\\\)' % (1 + 2 + 3), 'Lösung 4')
f5 = mal(mal([Fr(-1)], mal([1, 1], [1, 1])), [1, -2])
if not all((wert(f5, Fr(x, 10)) > 0) == (x < 20 and x != -10) for x in range(-60, 61)): F('Lösung 5: Vorzeichen', '')
a6 = Fr(-6) / ((1 + 1) * (1 - 2) * (1 - 5))
steht('\\\\(-6 = a \\\\cdot %d \\\\cdot (%d) \\\\cdot (%d)\\\\), also \\\\(a = %s\\\\)' % (1 + 1, 1 - 2, 1 - 5, float(a6)), 'Lösung 6')
f8 = B([0.75, -1, -3, 0, 3]); e8 = reell(abl(f8))
pkt = ['(%s \\\\mid %s)' % (int(round(x)), ('%g' % float(wert(f8, Fr(round(x)))))) for x in e8]
steht('\\\\(T_1%s\\\\), \\\\(H%s\\\\), \\\\(T_2%s\\\\)' % tuple(pkt), 'Lösung 8')
steht('\\\\{%s\\\\}' % ';\\\\, '.join('%d' % round(x) for x in reell([1, 0, -49, 0])), 'Lösung 10')
steht('\\\\{%s\\\\}' % ';\\\\, '.join('%d' % round(x) for x in reell([1, 0, -40, 0, 144])), 'Lösung 10')
x500 = reell([4, -2 * (l + b), l * b, -500], 0, b / 2)
steht('\\\\(x \\\\approx %.1f\\\\text{ cm}\\\\) (flach und breit) und \\\\(x \\\\approx %.1f\\\\text{ cm}\\\\)' % tuple(x500), 'Lösung 11')
steht('\\\\(%dx^3 - %dx^2 + %dx\\\\)' % (4, 2 * (l + b), l * b), 'Folie 11')
steht('Die Nullstellen \\\\(0\\\\), \\\\(%d\\\\) und \\\\(%d\\\\)' % (b / 2, l / 2), 'Folie 11')
vm = kr[(tuple(d['blechVC']['VC']), 'H')][-1]
xs = reell(abl(B(d['blechVC']['VC'])), 0, b / 2)[0]
if '%.2f' % vm['x'] != '3.39' or round(vm['y']) != 655 or abs(vm['x'] - xs) > 0.01: F('Schachtel: Maximum aus der Tabelle', '%s, exakt %s' % (vm, xs))
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Polynomfunktionen: ${d.grundform.length} Grundformen, ${d.produkt.length} Produktformen, ${d.kurven.length} Kurven (Nullstellen, Extrempunkte), ` +
  `${d.vz.length} Vorzeichenverläufe, ${d.punkt.length} Punktproben, ${d.tab.length} Wertetabellen, ${d.biquad.length} biquadratische Gleichungen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
