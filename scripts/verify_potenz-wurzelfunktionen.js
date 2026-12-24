#!/usr/bin/env node
// Selbsttest der Präsentation Potenz- und Wurzelfunktionen (praesentationen/potenz-wurzelfunktionen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_potenz-wurzelfunktionen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Potenzfunktionen x^n: Werte exakt mit Brüchen; D, W, Parität und gemeinsame Punkte aus abgetasteten Werten
//     (kommen negative Werte vor? die Null?), nicht aus der Fallunterscheidung des Kerns.
//   - Terme als TeX (trafoTeX, wTeX, potTeX, bruchTeX, Umkehrfunktion): Der Text wird in python3 zurückgelesen und
//     ausgewertet; er muss an Stützstellen denselben Wert geben wie a·(x − u)^n + v bzw. a·√(x − u) + v.
//   - Nullstellen (Kern: nach der Potenz auflösen, Wurzel ziehen): in python3 durch Abtasten und Halbieren.
//   - Faktor k^n beim Vervielfachen von x: exakt mit Brüchen, Text zurückgelesen.
//   - Waagrechtentest und Wurzelgleichung (Kern: Lösungsformel der quadrierten Gleichung, Probe am Vorzeichen):
//     Schnittstellen in python3 durch Abtasten und Halbieren, für die Wurzelkurve und den gespiegelten Ast getrennt.
//   - Umkehrfunktion (Kern: Formel √((x − v)/a) + u): in python3 durch Halbieren von f(s) = x auf s ≥ u; D und W aus Werten.
//   - Wurzelfunktionen: D und W aus abgetasteten Werten, Startpunkt, Intervallschreibweise.
//   - Feste Zahlen in Folientexten, Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'potenz-wurzelfunktionen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, gl, pot, hoch, potTeX, potTxt, bruchTeX, eigen, trafo, trafoTeX, nullTrafo, fakTeX, PROP,
  wurz, wurzTeX, treffer, ivTeX, versch, wtrafo, wTeX, wDW, wNull, umF, umInv, radTeX, umText, WG, wurzelSchnitt, F4, N5, A10 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const zahl = v => (Number.isFinite(v) ? v : null);
const d = {};

// 1–4 Potenzfunktionen x^n
d.pot = [];
for (const n of [-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]) {
  const E = K.eigen(n), X = [-2, -1, -0.5, 0, 0.5, 1, 3];
  kaputt(K.potTeX(n) + K.potTxt(n) + K.bruchTeX(n) + E.D + E.W, 'Potenz ' + n);
  d.pot.push({ n, E, tex: K.potTeX(n), txt: K.potTxt(n), bruch: K.bruchTeX(n), X, Y: X.map(x => zahl(K.pot(x, n))) });
}
d.F4 = K.F4; d.N5 = K.N5; d.A10 = K.A10;
// 5 Strecken und verschieben: alle Reglerwerte von a, ein Gitter von u und v, alle Exponenten der Folie und zwei weitere
d.trafo = [];
for (const n of [...K.N5, 4, -3]) for (const a of bereich(-2, 2, 0.5)) for (const u of [-3, -1.5, 0, 0.5, 2, 3]) for (const v of [-3, -1.5, 0, 0.5, 2, 3]) {
  const tex = K.trafoTeX(a, u, v, n), bunt = K.trafoTeX(a, u, v, n, { a: 'cc', u: 'ca', v: 'cb' }), X = [-2.25, 0.75, 4];
  kaputt(tex + bunt, `Trafo ${a} ${u} ${v} ${n}`);
  d.trafo.push({ a, u, v, n, tex, bunt, X, Y: X.map(x => zahl(K.trafo(a, u, v, n)(x))), null: K.nullTrafo(a, u, v, n) });
}
// 6 Proportionalität
d.fak = [];
for (const k of [1, 2, 3, 4]) for (const n of [-3, -2, -1, 1, 2, 3]) d.fak.push({ k, n, tex: K.fakTeX(k, n) });
d.fakRund = [[1.5, 2], [2.5, -1], [1.25, 3]].map(([k, n]) => ({ k, n, tex: K.fakTeX(k, n) }));
d.prop = K.PROP.map(P => ({ ...P, tex: K.trafoTeX(P.c, 0, 0, P.n), paare: bereich(1, 3, 0.5).flatMap(x => [2, 3].map(k => ({ x, k, y1: P.c * K.pot(x, P.n), y2: P.c * K.pot(k * x, P.n) }))) }));
// 8 Waagrechtentest
d.treffer = [];
for (const v of [0, 1, 2]) for (const c of bereich(-1.5, 3.5, 0.25)) d.treffer.push({ v, c, T: K.treffer(v, c) });
// 9 Wurzeln
d.wurz = [];
for (const n of [2, 3, 4, 5]) { const X = [-8, -1, 0, 0.3, 1, 2, 9, 16, 32]; d.wurz.push({ n, X, Y: X.map(x => zahl(K.wurz(x, n))), tex: K.wurzTeX(n), tex2: K.wurzTeX(n, 'x - 1') }); }
// Intervalle und Verschiebungen als Text
d.iv = [[1, null], [-2.5, null], [null, 4], [null, -1], [0, null]].map(([lo, hi]) => ({ lo, hi, tex: K.ivTeX(lo, hi) }));
d.versch = [-3, -0.5, 0, 2, 3.25].map(u => ({ u, x: K.versch(u), y: K.versch(u, 'y'), far: K.versch(u, 'x', 'ca') }));
// 11 Verschobene Wurzelfunktionen: alle Reglerwerte von a, Gitter von u und v
d.wt = [];
for (const a of bereich(-2, 2, 0.5)) for (const u of [-4, -1.5, 0, 2, 6]) for (const v of bereich(-3, 3, 0.5)) {
  const tex = K.wTeX(a, u, v), bunt = K.wTeX(a, u, v, { a: 'cc', u: 'ca', v: 'cb' }), X = [u, u + 1, u + 2.25, u + 7];
  kaputt(tex + bunt, `Wurzel ${a} ${u} ${v}`);
  d.wt.push({ a, u, v, tex, bunt, X, Y: X.map(K.wtrafo(a, u, v)), links: zahl(K.wtrafo(a, u, v)(u - 0.5)), DW: K.wDW(a, u, v), null: K.wNull(a, u, v) });
}
// 10 Umkehrfunktion: alle Einstellungen der Folie
d.um = [];
for (const a of K.A10) for (const u of bereich(-1, 3, 1)) for (const v of bereich(-3, 1, 1)) {
  const T = K.umText(a, u, v), X = [v, v + 0.75, v + 2, v + 6];
  T.text.forEach((s, i) => kaputt(s, `Umkehrfunktion ${a} ${u} ${v} Text ${i + 1}`));
  d.um.push({ a, u, v, T, X, inv: X.map(K.umInv(a, u, v)), f: [u, u + 0.5, u + 2].map(K.umF(a, u, v)), fLinks: zahl(K.umF(a, u, v)(u - 1)), invLinks: zahl(K.umInv(a, u, v)(v - 1)) });
}
// 12 Wurzelgleichung: alle Reglerwerte, dazu der Berührfall und Werte dazwischen
d.ws = [...bereich(-4, 5, 0.25), -3.25, -3.1, 0.37, 2.2].map(c => ({ c, ...K.wurzelSchnitt(c) }));
d.WG = K.WG;
d.loe10 = K.umText(2, -1, -3); d.auf11 = { tex: K.wTeX(-2, -1, 4), DW: K.wDW(-2, -1, 4), null: K.wNull(-2, -1, 4) };
d.html = html;

// Anker der Rücklinks, Anzahl der Aufträge und Lösungen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    // die ersten sechs Themen gehören zu 3.2a, die übrigen zu 3.2b: Rücklink und Abschnitt (TA/TB) müssen zusammenpassen
    const secs = [...html.matchAll(/^folie\((T[AB]),/gm)].map(m => m[1]);
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if ((secs[i] === 'TA') !== (k === 'a')) melde('Rücklink zeigt auf die falsche Themenseite', `Thema ${i + 1}`);
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); }); } }

const py = String.raw`
import json, math, re, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:160]])
def B(v): return Fr(str(v))
def nah(a, b, tol=1e-9): return a is not None and b is not None and abs(float(a) - float(b)) <= tol * max(1, abs(float(b)))

# TeX zurücklesen: Farbmakros weg, \dfrac, \sqrt, Hochzahlen, stilles Malzeichen; Zahlen als Brüche
def wz(r, n=2):
    r = float(r)
    if r < 0: raise ValueError('Radikand negativ')
    return r ** (1.0 / float(n))
def ausdruck(s):
    s = re.sub(r'\\c[a-z]\{([^{}]*)\}', r'\1', s)
    pat = re.compile(r'\\dfrac\{((?:[^{}]|\{[^{}]*\})*)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
    while pat.search(s): s = pat.sub(r'((\1)/(\2))', s)
    s = re.sub(r'\\sqrt\[(\d+)\]\{([^{}]*)\}', r'wz(\2,\1)', s)
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'wz(\1)', s)
    s = re.sub(r'\^\{(-?\d+)\}', r'**(\1)', s)
    s = re.sub(r'\^(\d)', r'**(\1)', s)
    s = s.replace('\\,', '*').replace(' ', '')
    if re.search(r'[\\{}]', s): return None
    s = re.sub(r'(\d+(?:\.\d+)?)', r'Z("\1")', s)
    s = re.sub(r'\)(?=[xy(wZ])', ')*', s)
    return s
def wert(tex, **var):
    a = ausdruck(tex)
    if a is None: raise ValueError('nicht lesbar: ' + tex)
    return eval(a, {'Z': Fr, 'wz': wz, '__builtins__': {}}, var)

# Nullstellen von g auf [lo, hi]: Gitter mit exakten Treffern, dazwischen Vorzeichenwechsel halbieren
def wurzeln(g, lo, hi, teile):
    R = []; X = [lo + (hi - lo) * Fr(i, teile) for i in range(teile + 1)]; Y = []
    for x in X:
        try: Y.append(g(x))
        except (ZeroDivisionError, ValueError): Y.append(None)
    for i, (x, y) in enumerate(zip(X, Y)):
        if y is None: continue
        if y == 0: R.append(float(x)); continue
        if i + 1 < len(X) and Y[i + 1] is not None and Y[i + 1] != 0 and (y > 0) != (Y[i + 1] > 0):
            a, b, fa = float(x), float(X[i + 1]), float(y)
            for _ in range(80):
                m = (a + b) / 2; fm = float(g(m))
                if (fa > 0) == (fm > 0): a, fa = m, fm
                else: b = m
            R.append((a + b) / 2)
    return R
def gleich(A, Bq, tol=1e-6): return len(A) == len(Bq) and all(abs(a - b) <= tol for a, b in zip(sorted(A), sorted(Bq)))

# 1–4 Potenzfunktionen
HOCH = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁻': '-'}
MENGE = {('R', True): '\\mathbb{R}', ('R', False): '\\mathbb{R} \\setminus \\{0\\}', ('R+', True): '\\mathbb{R}_0^+', ('R+', False): '\\mathbb{R}^+'}
gitter = [Fr(i, 8) for i in range(-40, 41)]
for p in d['pot']:
    n = p['n']; f = lambda x: x ** n
    for x, y in zip(p['X'], p['Y']):
        if n < 0 and x == 0:
            if y is not None: F('pot: Wert an der Polstelle', n)
        elif not nah(y, B(x) ** n): F('pot: Wert falsch', '%s^%s' % (x, n))
    W = [f(x) for x in gitter if not (n < 0 and x == 0)]
    neg, null = any(w < 0 for w in W), any(w == 0 for w in W)
    if p['E']['W'] != MENGE[('R' if neg else 'R+', null)]: F('Wertemenge falsch', '%s: %s' % (n, p['E']['W']))
    if p['E']['D'] != MENGE[('R', n > 0)]: F('Definitionsmenge falsch', n)
    ger = all(f(x) == f(-x) for x in gitter if x != 0); ung = all(f(x) == -f(-x) for x in gitter if x != 0)
    if p['E']['gerade'] != ger or (not p['E']['gerade']) != ung: F('Parität falsch', n)
    if p['E']['art'] != ('Parabel' if n > 0 else 'Hyperbel') or p['E']['ord'] != abs(n): F('Art des Graphen falsch', n)
    soll = [[x, int(f(Fr(x)))] for x in (-1, 0, 1) if not (n < 0 and x == 0)]
    if p['E']['punkte'] != soll: F('gemeinsame Punkte falsch', '%s: %s' % (n, p['E']['punkte']))
    for x in (Fr(-3, 2), Fr(2, 3), Fr(2)):
        if wert(p['tex'], x=x) != f(x): F('potTeX: Text ergibt nicht x^n', p['tex'])
        if wert(p['bruch'], x=x) != f(x): F('bruchTeX: Text ergibt nicht x^n', p['bruch'])
    t = p['txt']
    for k, v in HOCH.items(): t = t.replace(k, v)
    if t != ('x' if n == 1 else 'x%d' % n): F('potTxt falsch', p['txt'])
    if (n < 0) != ('dfrac' in p['bruch']): F('bruchTeX: Bruch nur bei negativem Exponenten', p['bruch'])
if d['F4'] != [4, 3, -2, -1] or d['N5'] != [2, 3, -1, -2] or d['A10'] != [0.5, 1, 2]: F('Beispiele der Folien geändert: Selbsttest anpassen', '')

# 5 Strecken und verschieben
for t in d['trafo']:
    a, u, v, n = B(t['a']), B(t['u']), B(t['v']), t['n']; wo = 'a=%s u=%s v=%s n=%s' % (t['a'], t['u'], t['v'], n)
    g = lambda x: a * (Fr(x) - u) ** n + v
    for name in ('tex', 'bunt'):
        try:
            if any(wert(t[name], x=x) != g(x) for x in (Fr(-7, 4), Fr(5, 3), Fr(9, 2)) if not (n < 0 and x == u)): F('trafoTeX: Text ergibt nicht die Funktion', wo + ': ' + t[name])
        except Exception as e: F('trafoTeX nicht lesbar', wo + ': ' + t[name] + ' ' + str(e))
    for k, far in (('a', 'cc'), ('u', 'ca'), ('v', 'cb')):
        zahl_da = {'a': a != 0 and (abs(a) != 1 or n < 0), 'u': u != 0 and a != 0, 'v': v != 0}[k]
        if (('\\' + far + '{') in t['bunt']) != zahl_da: F('trafoTeX: Farbe fehlt oder ist zu viel', wo + ': ' + t['bunt'])
    for x, y in zip(t['X'], t['Y']):
        if n < 0 and B(x) == u: continue
        if not nah(y, g(B(x))): F('trafo: Wert falsch', wo)
    soll = [] if a == 0 else wurzeln(lambda x: a * (Fr(x) - u) ** n + v if isinstance(x, Fr) else float(a) * (x - float(u)) ** n + float(v), u - 9, u + 9, 900)
    if not gleich(t['null'], soll): F('Nullstellen falsch', wo + ': %s statt %s' % (t['null'], soll))

# 6 Faktor k^n
for q in d['fak']:
    k, n = q['k'], q['n']; m = re.fullmatch(r'(\d+)\^\{(-?\d+)\} = (.*)', q['tex'])
    if not m or int(m.group(1)) != k or int(m.group(2)) != n or wert(m.group(3)) != Fr(k) ** n: F('fakTeX falsch', '%s^%s: %s' % (k, n, q['tex']))
    if (n < 0) != ('dfrac' in q['tex']): F('fakTeX: Bruch nur bei negativem Exponenten', q['tex'])
for q in d['fakRund']:
    if abs(float(q['tex']) - q['k'] ** q['n']) > 0.005: F('fakTeX gerundet falsch', q)
for P in d['prop']:
    c, n = B(P['c']), P['n']
    if wert(P['tex'], x=Fr(3, 2)) != c * Fr(3, 2) ** n: F('Proportionalität: Term falsch', P['tex'])
    for q in P['paare']:
        if not nah(q['y1'], c * B(q['x']) ** n) or not nah(q['y2'] / q['y1'], Fr(q['k']) ** n): F('Proportionalität: Faktor falsch', '%s %s' % (n, q))
        if not (P['y'][0] <= q['y1'] <= P['y'][1] and P['y'][0] <= q['y2'] <= P['y'][1] and q['k'] * q['x'] <= 10): F('Proportionalität: Punkt ausserhalb des Bildes', '%s %s' % (n, q))
if [P['n'] for P in d['prop']] != [2, 3, -1, -2]: F('Proportionalität: andere Exponenten als in den Folientexten', '')

# 8 Waagrechtentest
for t in d['treffer']:
    v, c = t['v'], B(t['c'])
    g = (lambda x: x ** 3 - c) if v == 2 else (lambda x: x * x - c)
    soll = wurzeln(g, Fr(0) if v == 1 else Fr(-4), Fr(4), 512)
    if not gleich(t['T'], soll): F('Waagrechtentest: Treffer falsch', '%s c=%s: %s statt %s' % (v, t['c'], t['T'], soll))
    if v > 0 and len(t['T']) > 1: F('Waagrechtentest: umkehrbare Funktion mit zwei Treffern', t)

# 9 Wurzeln: Vereinbarung der Themenseite, auch ungerade Wurzeln nur für x >= 0
for w in d['wurz']:
    n = w['n']
    for x, y in zip(w['X'], w['Y']):
        if x < 0:
            if y is not None: F('Wurzel: Wert für negativen Radikanden (Vereinbarung D = R0+)', '%s %s' % (n, x))
        elif y is None or y < 0 or abs(y ** n - x) > 1e-9 * max(1, x): F('Wurzel: Wert falsch', '%s %s' % (n, x))
    if abs(wert(w['tex'], x=Fr(32)) - 32 ** (1 / n)) > 1e-9 or abs(wert(w['tex2'], x=Fr(33)) - 32 ** (1 / n)) > 1e-9: F('wurzTeX falsch', w['tex'])
for i in d['iv']:
    soll = (']{-\\infty}' if i['lo'] is None else '[%g' % i['lo']) + ';\\, ' + ('+\\infty[' if i['hi'] is None else '%g]' % i['hi'])
    if i['tex'] != soll: F('Intervall falsch geschrieben', i['tex'])
for q in d['versch']:
    u = B(q['u'])
    if wert(q['x'], x=Fr(5)) != 5 - u or wert(q['y'], y=Fr(5)) != 5 - u or wert(q['far'], x=Fr(5)) != 5 - u: F('versch falsch', q)

# 11 Verschobene Wurzelfunktionen
for t in d['wt']:
    a, u, v = t['a'], t['u'], t['v']; wo = 'a=%s u=%s v=%s' % (a, u, v)
    g = lambda x: a * math.sqrt(float(x) - u) + v
    for name in ('tex', 'bunt'):
        try:
            if any(abs(wert(t[name], x=B(x)) - g(x)) > 1e-9 for x in (u, u + 1.5, u + 4)): F('wTeX: Text ergibt nicht die Funktion', wo + ': ' + t[name])
            if a != 0:
                try: wert(t[name], x=B(u) - Fr(1, 2)); F('wTeX: Radikand links vom Startpunkt nicht negativ', wo)
                except ValueError: pass
        except Exception as e: F('wTeX nicht lesbar', wo + ': ' + t[name] + ' ' + str(e))
    if any(not nah(y, g(x)) for x, y in zip(t['X'], t['Y'])): F('wtrafo: Wert falsch', wo)
    if t['links'] is not None: F('wtrafo: Wert links vom Startpunkt', wo)
    if t['Y'][0] != v: F('Startpunkt nicht (u | v)', wo)
    werte = [g(u + k * k / 16) for k in range(0, 400)]
    lo = None if min(werte) < v - 1e-12 else v; hi = None if max(werte) > v + 1e-12 else v
    if a != 0 and (lo is None) == (hi is None): F('W: Kurve weder nur steigend noch nur fallend', wo)
    if t['DW']['D'] != [u, None] or t['DW']['W'] != [lo, hi]: F('D oder W falsch', wo + ': %s' % t['DW'])
    soll = [] if a == 0 else wurzeln(lambda x: a * math.sqrt(float(x - B(u))) + v, B(u), B(u) + 40, 640)
    if not gleich(t['null'], soll): F('Wurzelfunktion: Nullstelle falsch', wo + ': %s statt %s' % (t['null'], soll))

# 10 Umkehrfunktion: f(s) = x auf s >= u halbieren
for q in d['um']:
    a, u, v = q['a'], q['u'], q['v']; T = q['T']; wo = 'a=%s u=%s v=%s' % (a, u, v)
    f = lambda s: a * (s - u) ** 2 + v
    def inv(x):
        lo, hi = float(u), float(u) + 50.0
        for _ in range(100):
            m = (lo + hi) / 2
            if f(m) < x: lo = m
            else: hi = m
        return (lo + hi) / 2
    for x, y in zip(q['X'], q['inv']):
        if not nah(y, inv(x), 1e-7): F('Umkehrfunktion: Wert falsch', wo)
        if abs(wert(T['inv'], x=B(x)) - inv(x)) > 1e-7: F('Umkehrfunktion: Term als Text falsch', wo + ': ' + T['inv'])
    for s, y in zip((u, u + 0.5, u + 2), q['f']):
        if not nah(y, f(s)) or wert(T['f'], x=B(s)) != B(a) * (B(s) - u) ** 2 + v: F('Umkehrfunktion: f falsch', wo)
    if q['fLinks'] is not None or q['invLinks'] is not None: F('Umkehrfunktion: Wert ausserhalb der Definitionsmenge', wo)
    Df = '[%g;\\, +\\infty[' % u; Wf = '[%g;\\, +\\infty[' % v
    if T['D'] != Wf or T['W'] != Df: F('Umkehrfunktion: D und W nicht getauscht', wo)
    t1, t2, t3, t4 = T['text']
    if ('D_f = ' + Df) not in t1 or ('W_f = ' + Wf) not in t1 or ('D_{f^{-1}} = ' + Wf) not in t4 or ('W_{f^{-1}} = ' + Df) not in t4: F('Umkehrfunktion: D oder W im Text falsch', wo)
    if ('(%g \\mid %g)\\) wird zum Startpunkt \\((%g \\mid %g)' % (u, v, v, u)) not in t4: F('Umkehrfunktion: Scheitel und Startpunkt im Text falsch', wo)
    m = re.search(r'wird \\\((.*?) = (.*?)\\\), also \\\(x = (.*?)\\\)', t2)
    if not m: F('Umkehrfunktion: Schritt 2 nicht lesbar', t2); continue
    for s in (Fr(u) + Fr(3, 2), Fr(u) + 4):
        y = B(a) * (s - u) ** 2 + v
        if wert(m.group(1), x=s) != wert(m.group(2), y=y): F('Umkehrfunktion: Zwischenschritt falsch', wo + ': ' + m.group(0))
        if abs(wert(m.group(3), y=y) - float(s)) > 1e-9: F('Umkehrfunktion: nach x aufgelöst falsch', wo + ': ' + m.group(3))
    if ('f^{-1}(x) = ' + T['inv']) not in t3 or ('x \\geq %g\\)' % u) not in t2: F('Umkehrfunktion: Schritt 3 oder Bedingung falsch', wo)

# 12 Wurzelgleichung: Schnitt der Geraden mit der Wurzelkurve und mit dem gespiegelten Ast, getrennt gesucht
r = d['WG']
if r != 3: F('Wurzelgleichung: anderer Radikand als in den Folientexten', r)
for q in d['ws']:
    c = B(q['c'])
    echt = wurzeln(lambda x: math.sqrt(float(x) + r) - (float(x) - float(c)), Fr(-r), Fr(14), 17 * 64)
    schein = [x for x in wurzeln(lambda x: -math.sqrt(float(x) + r) - (float(x) - float(c)), Fr(-r), Fr(14), 17 * 64) if not any(abs(x - e) < 1e-9 for e in echt)]
    if not gleich(q['echt'], echt): F('Wurzelgleichung: Lösungen falsch', 'c=%s: %s statt %s' % (q['c'], q['echt'], echt))
    if not gleich(q['schein'], schein): F('Wurzelgleichung: Scheinlösungen falsch', 'c=%s: %s statt %s' % (q['c'], q['schein'], schein))

# Feste Zahlen in Folientexten, Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
steht('\\\\(0.5^2 = %g\\\\), \\\\(0.5^4 = %g\\\\)' % (0.5 ** 2, 0.5 ** 4), 'Folie 2')
steht('\\\\((-2)^4 = %d\\\\), aber \\\\(-2^4 = %d\\\\)' % ((-2) ** 4, -(2 ** 4)), 'Folie 4')
if (2 ** 2, 2 ** 3) != (4, 8): F('Folie 6', '')
steht('viermal so gross, bei \\\\(n = 3\\\\) achtmal', 'Folie 6')
steht('Zur Seite \\\\(1.5\\\\) gehört die Fläche \\\\(%g\\\\)' % 1.5 ** 2, 'Folie 7'); steht("P\\'(%g \\\\mid 1.5)" % 1.5 ** 2, 'Folie 7')
steht('von \\\\(8\\\\) bis \\\\(9\\\\) nur noch \\\\(%.2f\\\\)' % (math.sqrt(9) - math.sqrt(8)), 'Folie 9')
if math.sqrt(1) - math.sqrt(0) != 1: F('Folie 9', '')
steht('\\\\(\\\\sqrt{10\\\\,000} = %d\\\\)' % math.isqrt(10000), 'Folie 9')
steht('\\\\(\\\\sqrt{4} = %d\\\\) und nicht' % math.isqrt(4), 'Folie 8')
steht('\\\\((-2)^5 = %d\\\\), also \\\\(n = 5\\\\)' % (-2) ** 5, 'Lösung 1'); steht('P(-2 \\\\mid %d)' % (-2) ** 5, 'Auftrag 1')
steht('etwa \\\\(%.2f \\\\lt %.2f \\\\lt %.2f\\\\)' % (0.8 ** 5, 0.8 ** 3, 0.8 ** 2), 'Lösung 2')
steht('etwa \\\\(%.2f \\\\lt %.2f \\\\lt %.2f\\\\)' % (1.2 ** 2, 1.2 ** 3, 1.2 ** 5), 'Lösung 2')
if not all((1 / Fr(x, 1000) ** 2 > 100) == (abs(Fr(x, 1000)) < Fr(1, 10)) for x in range(-500, 501) if x): F('Lösung 3', '')
steht('\\\\(x^2 \\\\lt 0.01\\\\), also \\\\(-0.1 \\\\lt x \\\\lt 0.1\\\\)', 'Lösung 3')
hh = lambda x: (x - 1) ** 2
steht('\\\\(h(1) = %d\\\\), aber \\\\(h(-1) = %d\\\\)' % (hh(1), hh(-1)), 'Lösung 4')
n5 = wurzeln(lambda x: 1 / (x + 3) ** 2 - 2, Fr(-8), Fr(2), 1000)
steht('\\\\((x + 3)^2 = %g\\\\), also \\\\(x_1 \\\\approx %.2f\\\\) und \\\\(x_2 \\\\approx %.2f\\\\)' % (1 / 2, n5[0], n5[1]), 'Lösung 5')
steht('mit \\\\(3^{-2} = \\\\dfrac{1}{%d}\\\\): \\\\(180\\\\text{ lx} : %d = %d\\\\text{ lx}\\\\)' % (3 ** 2, 3 ** 2, 180 / (6 / 2) ** 2), 'Lösung 6')
steht('\\\\((%d \\\\mid 2)\\\\): Zum Volumen \\\\(%d\\\\) gehört die Kante \\\\(2\\\\). \\\\(f^{-1}(27) = %d\\\\), denn \\\\(%d^3 = 27\\\\)' % (2 ** 3, 2 ** 3, round(27 ** (1 / 3)), round(27 ** (1 / 3))), 'Lösung 7')
if round(27 ** (1 / 3)) ** 3 != 27: F('Lösung 7', '')
steht('\\\\(f(-2) = f(2) = %d\\\\)' % 2 ** 4, 'Lösung 8')
steht('\\\\(\\\\sqrt{0.3} \\\\approx %.2f\\\\) ist kleiner als \\\\(\\\\sqrt[4]{0.3} \\\\approx %.2f\\\\)' % (0.3 ** 0.5, 0.3 ** 0.25), 'Lösung 9')
steht('\\\\(\\\\sqrt{16} = %d\\\\) ist grösser als \\\\(\\\\sqrt[4]{16} = %d\\\\)' % (16 ** 0.5, round(16 ** 0.25)), 'Lösung 9')
L10 = d['loe10']
steht('also \\\\(f^{-1}(x) = %s\\\\) mit \\\\(D = %s\\\\) und \\\\(W = %s\\\\)' % tuple(s.replace('\\', '\\\\') for s in (L10['inv'], L10['D'], L10['W'])), 'Lösung 10')
steht('\\\\(f(x) = 2\\\\,(x + 1)^2 - 3\\\\) mit \\\\(x \\\\geq -1\\\\)', 'Auftrag 10')
f10 = lambda x: 2 * (x + 1) ** 2 - 3
steht('Probe: \\\\(f(1) = %d\\\\), \\\\(f^{-1}(%d) = %d\\\\)' % (f10(1), f10(1), wert(L10['inv'], x=Fr(f10(1)))), 'Lösung 10')
steht('\\\\((x + 1)^2 = \\\\dfrac{y + 3}{2}\\\\)', 'Lösung 10')
A11 = d['auf11']
if abs(wert('-2\\sqrt{x + 1} + 4'.replace('-2\\sqrt', '-2\\,\\sqrt'), x=Fr(5)) - wert(A11['tex'], x=Fr(5))) > 1e-12: F('Auftrag 11: Term', A11['tex'])
steht('\\\\(f(x) = -2\\\\sqrt{x + 1} + 4\\\\)', 'Auftrag 11')
if A11['DW'] != {'D': [-1, None], 'W': [None, 4]}: F('Lösung 11: D oder W', A11['DW'])
n11 = wurzeln(lambda x: -2 * math.sqrt(float(x) + 1) + 4, Fr(-1), Fr(20), 2100)
steht('Startpunkt \\\\((-1 \\\\mid 4)\\\\), \\\\(D = [-1;\\\\, +\\\\infty[\\\\), \\\\(W = ]{-\\\\infty};\\\\, 4]\\\\). Nullstelle: \\\\(\\\\sqrt{x + 1} = %d\\\\), also \\\\(x_0 = %d\\\\)' % (4 / 2, n11[0]), 'Lösung 11')
if len(n11) != 1 or A11['null'] != n11: F('Lösung 11: Nullstelle', n11)
e12 = wurzeln(lambda x: math.sqrt(float(x) + 3) - (float(x) + 1), Fr(-3), Fr(10), 1300); s12 = wurzeln(lambda x: -math.sqrt(float(x) + 3) - (float(x) + 1), Fr(-3), Fr(10), 1300)
steht('Mit \\\\(c = -1\\\\): Schnittpunkt bei \\\\(x = %d\\\\), Probe \\\\(\\\\sqrt{%d} = %d\\\\) und \\\\(1 + 1 = %d\\\\). Das Quadrieren liefert zusätzlich \\\\(x = %d\\\\): eine Scheinlösung, denn \\\\(\\\\sqrt{%d} = %d\\\\), aber \\\\(-2 + 1 = %d\\\\)'
      % (e12[0], e12[0] + 3, math.sqrt(e12[0] + 3), e12[0] + 1, s12[0], s12[0] + 3, math.sqrt(s12[0] + 3), s12[0] + 1), 'Lösung 12')
if len(e12) != 1 or len(s12) != 1: F('Lösung 12: Anzahl Schnittstellen', '%s %s' % (e12, s12))
steht('\\\\(\\\\sqrt{x + 3} = x + 1\\\\)', 'Auftrag 12'); steht('\\\\(-\\\\sqrt{x + 3}\\\\)', 'Folie 12')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Potenz- und Wurzelfunktionen: ${d.pot.length} Potenzfunktionen, ${d.trafo.length} gestreckte und verschobene (Term, Nullstellen), ${d.fak.length + d.prop.length * 10} Faktoren, ` +
  `${d.treffer.length} Waagrechte, ${d.wt.length} Wurzelfunktionen, ${d.um.length} Umkehrfunktionen, ${d.ws.length} Wurzelgleichungen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
