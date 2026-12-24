#!/usr/bin/env node
// Selbsttest der Präsentation «Funktionen und ihre Transformationen» (praesentationen/funktionen-transformationen.html),
// ohne Browser: Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_funktionen-transformationen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Funktion oder nicht (Thema 1): Jeder gelieferte y-Wert erfüllt die Gleichung der Kurve (implizit, mit Brüchen bzw. math);
//     die Anzahl stimmt mit der Anzahl Lösungen der Gleichung überein; D und W gegen ein Abtasten der Kurve.
//   - Grundfunktionen (Thema 2): Werte mit math nachgerechnet; definiert genau auf D, Werte in W, markante Punkte auf dem Graphen;
//     die Schreibweise von D und W (ℝ₀⁺ …) gegen eine eigene Tabelle.
//   - Transformationen (Themen 3 bis 8): Die TeX- und Klartext-Terme (trafoTeX, trafoTxt) werden zurückgelesen und an Stützstellen
//     ausgewertet; sie müssen a·f(b(x − u)) + v ergeben, ebenso die Werte von trafo. Bildpunkte (bild) liegen auf dem neuen Graphen.
//   - Vom Graphen zur Gleichung (Thema 8): P und Q liegen auf dem Graphen; Scheitel, Startpunkt bzw. Asymptoten durch Abtasten.
//   - Schnittpunkte (Thema 9, alle Reglerwerte): Diskriminante exakt mit Brüchen, Anzahl Lösungen, jeder Schnittpunkt auf beiden Graphen.
//   - Ungleichungen (Thema 10, alle Reglerwerte, alle vier Zeichen): Zugehörigkeit zur Lösungsmenge an Stützstellen gegen die
//     Ungleichung selbst (exakt mit Brüchen); die TeX-Schreibweisen (Intervalle und Bedingung) werden zurückgelesen.
//   - Fenster (Thema 11): Scheitel exakt und durch Abtasten, Scheitelform zurückgelesen.
//   - Behälter (Thema 12): Oberfläche aus Boden und Wänden; Wertetabellen, Umkehr und Einkreisen exakt mit Brüchen; das wahre
//     Minimum (dritte Wurzel aus 2V) liegt zwischen den Nachbarzeilen.
//   - Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'funktionen-transformationen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, gl, horner, polyTeX, iv, inMenge, ivTeX, REL1, yWerte, GAL, MUTTER, trafo, bild, trafoTeX, trafoTxt,
  pktTeX, pktTxt, aAusPunkt, EX8, quadGl, schnittPG, P9, P10, ungl, unglTeX, bedTeX, GIEBEL, giebelY, giebelA, giebelC, scheitel, sfTeX,
  VOL, behH, behO, tabelle, umkehr, tabZeile, TAB_KOPF, einkreisen };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const endl = v => (Number.isFinite(v) ? v : null);
const d = {};

// 1 Funktion oder nicht: alle Reglerwerte
d.rel = K.REL1.map((R, k) => ({ n: R.n, D: R.D || null, W: R.W || null, Dtex: R.D ? K.ivTeX(R.D) : null, Wtex: R.W ? K.ivTeX(R.W) : null,
  y: bereich(-5, 5, 0.25).map(x => [x, K.yWerte(k, x)]) }));
// 2 Grundfunktionen
d.gal = K.GAL.map(G => { kaputt(G.bes + G.Dt + G.Wt, 'Galerie ' + G.n);
  return { n: G.n, D: G.D, W: G.W, Dt: G.Dt, Wt: G.Wt, P: G.P.map(p => [p[0], p[1]]), w: bereich(-6, 6, 0.25).map(x => [x, endl(G.f(x)), K.inMenge(G.D, x)]) }; });
// 3 bis 7 Transformationen: Gitter der Parameter
const XS = [-3.5, -2, -1.25, -0.5, 0, 0.5, 1, 2.75, 4];
d.trafo = [];
const dazu = (m, T) => { const g = K.trafo(m, T), M = K.MUTTER[m], tex = K.trafoTeX(m, T), txt = K.trafoTxt(m, T), bunt = K.trafoTeX(m, T, { a: 'ca', b: 'cc', u: 'cb', v: 'ch' });
  kaputt(tex + txt + bunt, 'Term ' + m + ' ' + JSON.stringify(T));
  d.trafo.push({ m, T: { a: T.a ?? 1, b: T.b ?? 1, u: T.u ?? 0, v: T.v ?? 0 }, tex, txt, bunt, w: XS.map(x => endl(g(x))),
    bild: [M.p, M.anker, ...M.xs.map(x => [x, M.f(x)])].map(P => [P, K.bild(P, T)]) }); };
for (let m = 0; m < K.MUTTER.length; m++) {
  for (const a of [-3, -2, -1, -0.5, 0.25, 1, 2]) for (const u of [-4, -1.5, 0, 3]) for (const v of [-4, 0, 2.5]) dazu(m, { a, u, v });
  for (const b of [-3, -2, -1, -0.5, 0.5, 2, 3]) { dazu(m, { b }); dazu(m, { a: -2, b, u: 1, v: -1 }); dazu(m, { b, u: -2.5 }); }
  for (const v of bereich(-4, 4, 0.5)) dazu(m, { v });
  for (const u of bereich(-4, 4, 0.5)) dazu(m, { u });
  for (const a of bereich(-3, 3, 0.25)) dazu(m, { a });
}
d.namen = K.MUTTER.map(M => M.n);
// 8 Vom Graphen zur Gleichung
d.ex8 = K.EX8.map(e => ({ ...e, tex: K.trafoTeX(e.m, e), a2: K.aAusPunkt(e.m, e.u, e.v, e.Q) }));
d.a0 = [K.aAusPunkt(0, 2, -3, [2, 5]), K.aAusPunkt(1, -3, 2, [-5, 0]), K.aAusPunkt(2, 1, -2, [1, 4])];   // über dem Anker bzw. ausserhalb von D: null
// 9 Schnittpunkte, 10 Ungleichungen: alle Reglerwerte
d.s9 = bereich(-4, 3, 0.5).map(q => ({ p: K.P9, g: [1, q], ...K.schnittPG(K.P9, [1, q]) }));
d.s9.push({ p: [1, -4, 1], g: [-1, 5], ...K.schnittPG([1, -4, 1], [-1, 5]) }, { p: [-1, 0, 4], g: [1, -2], ...K.schnittPG([-1, 0, 4], [1, -2]) });
const STUETZ = bereich(-6, 6, 0.125);
d.u10 = [];
for (const [p, qs] of [[K.P10, bereich(-3, 6, 0.25)], [K.P9, bereich(-4, 3, 0.5)]]) for (const q of qs) for (let rel = 0; rel < 4; rel++) {
  const U = K.ungl(p, [1, q], rel), tex = K.unglTeX(U), bed = K.bedTeX(U, rel);
  kaputt(tex + bed, 'Ungleichung q=' + q + ' rel=' + rel);
  d.u10.push({ p, q, rel, x: U.x, I: U.I, punkt: U.punkt, tex, bed, drin: STUETZ.map(x => K.inMenge(U.I, x) || U.punkt === x) });
}
// 11 Fenster
d.giebel = [K.GIEBEL, [10, 4]].map(G => ({ G, c: K.giebelC(G), S: K.scheitel(K.giebelC(G)), sf: K.sfTeX(K.giebelC(G)),
  w: bereich(0.5, G[0] - 0.5, 0.1).map(x => [x, K.giebelY(x, G), K.giebelA(x, G)]) }));
// 12 Behälter: Tabellen und Einkreisen
d.beh = [K.VOL, 10].map(V => ({ V, w: bereich(1.5, 6, 0.05).map(x => [x, K.behH(x, V), K.behO(x, V)]), E: K.einkreisen(x => K.behO(x, V), 1, 'T') }));
d.tab = [];
for (const V of [K.VOL, 10]) for (const step of [1, 0.1, 0.01]) for (const start of [1, 2, 2.6, 3.3, 3.42, 5]) {
  const T = K.tabelle(x => K.behO(x, V), start, step), i = K.umkehr(T, 'T'), zeilen = T.map(q => K.tabZeile(q.x, q.y));
  zeilen.forEach(t => { if (/\.\d{7,}|e|NaN|,/.test(t)) melde('Tabellenzeile mit Gleitkommarest', t); });
  T.forEach(q => { if (String(q.x).length > 6) melde('Tabelle: x nicht sauber gerundet', q.x); });
  d.tab.push({ V, start, step, x: T.map(q => q.x), y: T.map(q => q.y), i, zeilen });
}
d.tabKopf = K.TAB_KOPF; d.vol = K.VOL;
d.html = html;

// Anker der Rücklinks, Anzahl Aufträge und Lösungen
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
def F(art, info): fehler.append([art, str(info)[:150]])
def nah(a, b, tol=1e-9): return a is not None and b is not None and abs(a - b) <= tol * max(1, abs(a), abs(b))

# Intervalle: Zugehörigkeit auf eigenem Weg
def drin(I, x):
    for i in I:
        lo = i['a'] is None or x > i['a'] or (i['aZu'] and x == i['a'])
        hi = i['b'] is None or x < i['b'] or (i['bZu'] and x == i['b'])
        if lo and hi: return True
    return False
def lies_menge(s):   # TeX der Seite → ('leer',) | ('R',) | ('ohne', c) | ('punkt', c) | ('iv', [(a, b, aZu, bZu), …])
    s = s.replace(' ', '').replace('\\,', '')
    s = re.sub(r'\{(-?[\d.]+|-?\\infty)\}', r'\1', s)       # Zahlen stehen in {…}
    if s == '\\{\\}': return ('leer',)
    if s == '\\mathbb{R}': return ('R',)
    m = re.fullmatch(r'\\mathbb\{R\}\\setminus\\\{(-?[\d.]+)\\\}', s)
    if m: return ('ohne', float(m.group(1)))
    m = re.fullmatch(r'\\\{(-?[\d.]+)\\\}', s)
    if m: return ('punkt', float(m.group(1)))
    out = []
    for t in s.split('\\cup'):
        m = re.fullmatch(r'\{([\[\]])\}(-\\infty|-?[\d.]+);(\\infty|-?[\d.]+)\{([\[\]])\}', t)
        if not m: return None
        a = None if 'infty' in m.group(2) else float(m.group(2)); b = None if 'infty' in m.group(3) else float(m.group(3))
        out.append((a, b, m.group(1) == '[', m.group(4) == ']'))
    return ('iv', out)
def gleich_iv(L, I, tol=0.0051):
    if L is None or L[0] != 'iv' or len(L[1]) != len(I): return False
    for (a, b, az, bz), i in zip(L[1], I):
        for p, q in ((a, i['a']), (b, i['b'])):
            if (p is None) != (q is None) or (p is not None and abs(p - q) > tol): return False
        if (i['a'] is not None and az != i['aZu']) or (i['b'] is not None and bz != i['bZu']): return False
    return True

# 1 Funktion oder nicht: implizite Gleichungen
def soll_y(k, x):
    x = Fr(str(x))
    if k == 0: return [float(x * x / 2 - 2)]
    if k == 1 or k == 3:
        r = 9 - x * x
        if r < 0: return []
        w = math.sqrt(r)
        return [w] if (k == 3 or r == 0) else [-w, w]
    r = x + 2
    if r < 0: return []
    return [0.0] if r == 0 else [-math.sqrt(r), math.sqrt(r)]
for k, R in enumerate(d['rel']):
    mehr = False; werte = []
    for x, Y in R['y']:
        soll = soll_y(k, x)
        if len(Y) != len(soll) or any(not nah(a, b) for a, b in zip(Y, soll)): F('Thema 1: y-Werte falsch', '%s bei x = %s: %s statt %s' % (R['n'], x, Y, soll))
        mehr = mehr or len(Y) > 1; werte += Y
        if R['D'] is not None and (len(Y) == 1) != drin(R['D'], x): F('Thema 1: D passt nicht zur Kurve', '%s bei x = %s' % (R['n'], x))
    if (R['D'] is None) != mehr: F('Thema 1: Funktion oder nicht falsch eingestuft', R['n'])
    if R['W'] is not None:
        if any(not drin(R['W'], y) for y in werte): F('Thema 1: Wert ausserhalb von W', R['n'])
        lo = R['W'][0]['a']; hi = R['W'][0]['b']
        if lo is not None and abs(min(werte) - lo) > 1e-9: F('Thema 1: untere Grenze von W wird nicht erreicht', R['n'])
        if hi is not None and abs(max(werte) - hi) > 1e-9: F('Thema 1: obere Grenze von W wird nicht erreicht', R['n'])
        for name in ('D', 'W'):
            L = lies_menge(R[name + 'tex']); I = R[name]
            ok = (L == ('R',) and len(I) == 1 and I[0]['a'] is None and I[0]['b'] is None) or gleich_iv(L, I)
            if not ok: F('Thema 1: Schreibweise von %s passt nicht' % name, '%s: %s' % (R['n'], R[name + 'tex']))

# 2 Grundfunktionen
def log_(x): return math.log(x) if x > 0 else None
GF = [lambda x: x, lambda x: x * x, lambda x: x ** 3, lambda x: math.sqrt(x) if x >= 0 else None, lambda x: 1 / x if x != 0 else None,
      lambda x: 2.0 ** x, log_, math.sin]
SCHREIB = {'\\mathbb{R}': lambda x: True, '\\mathbb{R}_0^+': lambda x: x >= 0, '\\mathbb{R}^+': lambda x: x > 0,
           '\\mathbb{R} \\setminus \\{0\\}': lambda x: x != 0, '[-1;\\, 1]': lambda x: -1 <= x <= 1}
if len(d['gal']) != 8: F('Thema 2: nicht acht Grundfunktionen', len(d['gal']))
for G, f in zip(d['gal'], GF):
    for x, y, inD in G['w']:
        s = f(x)
        if (s is None) != (y is None) or (s is not None and not nah(s, y)): F('Thema 2: Funktionswert falsch', '%s(%s) = %s statt %s' % (G['n'], x, y, s))
        if inD != (s is not None): F('Thema 2: D passt nicht zur Funktion', '%s bei x = %s' % (G['n'], x))
        if s is not None and not drin(G['W'], s): F('Thema 2: Wert ausserhalb von W', '%s(%s)' % (G['n'], x))
    for name, I in (('Dt', G['D']), ('Wt', G['W'])):
        if G[name] not in SCHREIB: F('Thema 2: unbekannte Schreibweise', G[name]); continue
        if any(SCHREIB[G[name]](t) != drin(I, t) for t in (-7.5, -1, -0.5, 0, 0.5, 1, 1.5, 9)): F('Thema 2: Schreibweise passt nicht zu den Intervallen', '%s %s' % (G['n'], G[name]))
    for x, y in G['P']:
        if not nah(f(x), y): F('Thema 2: markanter Punkt nicht auf dem Graphen', '%s (%s|%s)' % (G['n'], x, y))
# Wertemengen: werden die Grenzen erreicht bzw. angenähert?
for G, f, (lo, hi) in zip(d['gal'], GF, [(None, None), (0, None), (None, None), (0, None), (None, None), (0, None), (None, None), (-1, 1)]):
    W = G['W']
    if (W[0]['a'], W[-1]['b']) != (lo, hi): F('Thema 2: Grenzen von W', G['n'])

# 3 bis 7 Transformationen: Terme zurücklesen
MF = [lambda x: x * x, lambda x: math.sqrt(x), lambda x: 1 / x, lambda x: 2.0 ** x, math.sin]
def soll_t(m, T, x):
    try: return T['a'] * MF[m](T['b'] * (x - T['u'])) + T['v']
    except (ValueError, ZeroDivisionError): return None
def tex2py(s):
    s = re.sub(r'\\c[abhc]\{([^{}]*)\}', r'\1', s).replace('\\,', '*').replace('\\cdot', '*')
    s = re.sub(r'(\d)\s*(x|\()', r'\1*\2', s)
    s = re.sub(r'\\dfrac\{1\}\{([^{}]*)\}', r'(1/(\1))', s)
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s)
    s = re.sub(r'(?<![\d.])2\^\{([^{}]*)\}', r'2.0**(\1)', s)
    s = s.replace('\\sin x', 'sin(x)').replace('\\sin(', 'sin(').replace('^2', '**2')
    return s
def txt2py(s):
    s = s.replace('−', '-').replace('·', '*')
    s = re.sub(r'(\d)\s*(x|\()', r'\1*\2', s)
    s = s.replace('2ˣ', '2.0**x').replace('2^(', '2.0**(').replace('²', '**2').replace('√x', 'sqrt(x)').replace('√(', 'sqrt(').replace('sin x', 'sin(x)')
    return s
def wert(ausdruck, x):
    try: return eval(ausdruck, {'__builtins__': {}}, {'x': x, 'sqrt': math.sqrt, 'sin': math.sin})
    except (ValueError, ZeroDivisionError): return None
    except Exception as e: return 'Fehler: %s' % e
XS = [-3.5, -2, -1.25, -0.5, 0, 0.5, 1, 2.75, 4]
for t in d['trafo']:
    m, T = t['m'], t['T']; wo = '%s %s' % (d['namen'][m], T)
    for x, w in zip(XS, t['w']):
        s = soll_t(m, T, x)
        if (s is None) != (w is None) or (s is not None and not nah(s, w)): F('trafo: Funktionswert falsch', wo + ' bei x = %s: %s statt %s' % (x, w, s))
        for name, um in (('tex', tex2py), ('bunt', tex2py), ('txt', txt2py)):
            v = wert(um(t[name]), x)
            if isinstance(v, str) or (s is None) != (v is None) or (s is not None and not nah(s, v, 1e-9)):
                F('Term (%s) ergibt nicht die Funktion' % name, wo + ': %s bei x = %s: %s statt %s' % (t[name], x, v, s)); break
    for P, Q in t['bild']:
        if P[1] is None: continue                                # Stelle ausserhalb von D
        if T['b'] == 0: continue
        if not nah(Q[0], P[0] / T['b'] + T['u']) or not nah(Q[1], T['a'] * P[1] + T['v']): F('bild: Bildpunkt falsch', wo + ' %s → %s' % (P, Q))
        s = soll_t(m, T, Q[0])
        if s is None or abs(s - Q[1]) > 1e-7 * max(1, abs(s)): F('bild: Bildpunkt liegt nicht auf dem neuen Graphen', wo + ' %s → %s, Graph: %s' % (P, Q, s))

# 8 Vom Graphen zur Gleichung
for e in d['ex8']:
    T = {'a': e['a'], 'b': 1, 'u': e['u'], 'v': e['v']}; m = e['m']
    for name in ('P', 'Q'):
        s = soll_t(m, T, e[name][0])
        if s is None or abs(s - e[name][1]) > 1e-9: F('Thema 8: Punkt liegt nicht auf dem Graphen', '%s %s' % (name, e[name]))
    if not nah(e['a'], e['a2']): F('Thema 8: Q gibt ein anderes a als P', e)
    xs = [i / 100 for i in range(-600, 601)]
    if m == 0:      # Scheitel: kleinster bzw. grösster Wert
        w = [(soll_t(m, T, x), x) for x in xs]; sp = min(w) if e['a'] > 0 else max(w)
        if abs(sp[1] - e['u']) > 1e-9 or abs(sp[0] - e['v']) > 1e-9: F('Thema 8: Scheitel falsch', e)
    if m == 1:      # Startpunkt: erste Stelle, an der die Funktion definiert ist
        erste = next(x for x in xs if soll_t(m, T, x) is not None)
        if abs(erste - e['u']) > 1e-9 or abs(soll_t(m, T, erste) - e['v']) > 1e-9: F('Thema 8: Startpunkt falsch', e)
    if m == 2:      # Asymptoten: nicht definiert bei u, weit draussen nahe bei v
        if soll_t(m, T, e['u']) is not None or abs(soll_t(m, T, 1e9) - e['v']) > 1e-6 or abs(soll_t(m, T, -1e9) - e['v']) > 1e-6: F('Thema 8: Asymptoten falsch', e)
if d['a0'] != [None, None, None]: F('Thema 8: a aus einem ungeeigneten Punkt', d['a0'])

# 9 Schnittpunkte: exakt mit Brüchen
def B(c): return [Fr(str(a)) for a in c]
def anzahl(D): return 2 if D > 0 else 1 if D == 0 else 0
for s in d['s9']:
    p, g = B(s['p']), B(s['g']); c = [p[0], p[1] - g[0], p[2] - g[1]]; D = c[1] ** 2 - 4 * c[0] * c[2]; wo = 'Parabel %s, Gerade %s' % (s['p'], s['g'])
    if any(abs(float(a) - b) > 1e-12 for a, b in zip(c, s['c'])): F('Schnitt: Gleichung falsch', wo)
    if abs(float(D) - s['D']) > 1e-9: F('Schnitt: Diskriminante falsch', wo)
    if len(s['x']) != anzahl(D) or len(s['S']) != anzahl(D): F('Schnitt: Anzahl Lösungen falsch', wo + ': %s' % s['x'])
    if sorted(s['x']) != s['x']: F('Schnitt: Schnittstellen nicht aufsteigend', wo)
    for x, (sx, sy) in zip(s['x'], s['S']):
        fp = s['p'][0] * x * x + s['p'][1] * x + s['p'][2]; fg = s['g'][0] * x + s['g'][1]
        if abs(fp - fg) > 1e-9 or abs(sy - fg) > 1e-9 or sx != x: F('Schnitt: Punkt liegt nicht auf beiden Graphen', wo + ': %s' % [sx, sy])

# 10 Ungleichungen: Zugehörigkeit an Stützstellen gegen die Ungleichung selbst
STUETZ = [Fr(i, 8) for i in range(-48, 49)]
VGL = [lambda a, b: a > b, lambda a, b: a >= b, lambda a, b: a < b, lambda a, b: a <= b]
for u in d['u10']:
    p = B(u['p']); q = Fr(str(u['q'])); wo = 'Parabel %s, q = %s, Zeichen %s' % (u['p'], u['q'], u['rel'])
    for x, ist in zip(STUETZ, u['drin']):
        if VGL[u['rel']](p[0] * x * x + p[1] * x + p[2], x + q) != ist: F('Ungleichung: Lösungsmenge falsch', wo + ' bei x = %s' % float(x)); break
    # Schreibweise zurücklesen
    L = lies_menge(u['tex']); I = u['I']
    if u['punkt'] is not None: ok = L is not None and L[0] == 'punkt' and abs(L[1] - u['punkt']) < 0.0051 and not I
    elif not I: ok = L == ('leer',)
    elif len(I) == 1 and I[0]['a'] is None and I[0]['b'] is None: ok = L == ('R',)
    elif len(I) == 2 and I[0]['b'] == I[1]['a']: ok = L is not None and L[0] == 'ohne' and abs(L[1] - I[0]['b']) < 0.0051
    else: ok = gleich_iv(L, I)
    if not ok: F('Ungleichung: Intervallschreibweise passt nicht', wo + ': ' + u['tex'])
    if u['bed']:
        b = u['bed'].replace('\\leq', '<=').replace('\\geq', '>=').replace('\\lt', '<').replace('\\gt', '>').replace('\\lor', 'or')
        gerundet = [dict(i, a=None if i['a'] is None else round(i['a'], 2), b=None if i['b'] is None else round(i['b'], 2)) for i in I]
        for x in [i / 16 for i in range(-96, 97)]:
            if any(g[k] is not None and abs(x - g[k]) < 0.006 and x != g[k] for g in gerundet for k in 'ab'): continue
            if bool(eval(b, {'__builtins__': {}}, {'x': x})) != drin(gerundet, x): F('Ungleichung: Bedingung passt nicht zu den Intervallen', wo + ': ' + u['bed']); break
    elif len(I) and not (len(I) == 1 and I[0]['a'] is None) and not (len(I) == 2 and I[0]['b'] == I[1]['a']): F('Ungleichung: Bedingung fehlt', wo)

# 11 Fenster in der Giebelwand
for G in d['giebel']:
    Bb, H = G['G']; c = [Fr(-H, Bb), Fr(H), Fr(0)]
    if any(abs(float(a) - b) > 1e-12 for a, b in zip(c, G['c'])): F('Fenster: Zielfunktion falsch', G['c'])
    for x, y, A in G['w']:
        ys = H * (Bb - x) / Bb                                   # ähnliche Dreiecke: Resthöhe über der Stelle x
        if abs(y - ys) > 1e-9 or abs(A - x * ys) > 1e-9: F('Fenster: y oder A falsch', x)
    xs = -c[1] / (2 * c[0]); As = c[0] * xs * xs + c[1] * xs
    if abs(G['S'][0] - xs) > 1e-12 or abs(G['S'][1] - As) > 1e-12: F('Fenster: Scheitel falsch', G['S'])
    best = max((x * H * (Bb - x) / Bb, x) for x in [i * Bb / 2000 for i in range(1, 2000)])
    if abs(best[1] - G['S'][0]) > 1e-9 or abs(best[0] - G['S'][1]) > 1e-9: F('Fenster: Scheitel ist nicht das Maximum', G['S'])
    if xs != Fr(Bb, 2) or As != Fr(Bb * H, 4): F('Fenster: nicht halbe Breite und halbe Dreiecksfläche', G['S'])
    for x in (-1.0, 0.5, 3.0):
        v = wert(tex2py(G['sf']), x)
        if isinstance(v, str) or v is None or abs(v - float(c[0] * Fr(x) ** 2 + c[1] * Fr(x))) > 1e-9: F('Fenster: Scheitelform ergibt nicht die Zielfunktion', G['sf']); break

# 12 Behälter
def dez(v): return Fr(repr(v) if not isinstance(v, int) else v)
def umkehr(Y):
    for i in range(1, len(Y) - 1):
        if Y[i] < Y[i-1] and Y[i] <= Y[i+1]: return i
    return -1
def Of(x, V): return x * x + 4 * x * (Fr(V) / (x * x))            # Boden plus vier Wände der Höhe V/x²
for b in d['beh']:
    V = b['V']
    for x, h, O in b['w']:
        if abs(h * x * x - V) > 1e-9 or abs(O - (x * x + 4 * x * h)) > 1e-9: F('Behälter: Höhe oder Oberfläche falsch', x)
    E = b['E']; start = Fr(1); xmin = (2 * V) ** (1 / 3)
    if [e['step'] for e in E] != [1, 0.1, 0.01]: F('Behälter: nicht drei Stufen', V); continue
    for e in E:
        st_ = dez(e['step']); X = [start + i * st_ for i in range(21)]; Y = [Of(x, V) for x in X]; i = umkehr(Y)
        if dez(e['start']) != start or i != e['i'] or dez(e['x']) != X[i] or dez(e['lo']) != X[i-1] or dez(e['hi']) != X[i+1] or abs(e['y'] - float(Y[i])) > 1e-9:
            F('Einkreisen: Stufe falsch', 'V = %s Step %s' % (V, e['step']))
        if not float(X[i-1]) <= xmin <= float(X[i+1]): F('Einkreisen: Minimum nicht zwischen den Nachbarzeilen', 'V = %s Step %s' % (V, e['step']))
        start = X[i-1]
    if abs(E[-1]['x'] - xmin) > 0.01: F('Einkreisen: Ergebnis weiter als eine Schrittweite vom Minimum', V)
for t in d['tab']:
    V = t['V']; X = [dez(t['start']) + i * dez(t['step']) for i in range(21)]; Y = [Of(x, V) for x in X]; wo = 'V = %s Start %s Step %s' % (V, t['start'], t['step'])
    if len(t['x']) != 21 or any(dez(a) != b for a, b in zip(t['x'], X)): F('Tabelle: x-Werte falsch', wo)
    if any(abs(a - float(b)) > 1e-9 * max(1, abs(float(b))) for a, b in zip(t['y'], Y)): F('Tabelle: Funktionswerte falsch', wo)
    if umkehr(Y) != t['i']: F('Tabelle: Zeile der Umkehr falsch', wo + ': %s statt %s' % (t['i'], umkehr(Y)))
    for s, x, y in zip(t['zeilen'], X, Y):
        teile_ = s.split()
        if len(s) != len(d['tabKopf']) or len(teile_) != 2 or Fr(teile_[0]) != x or abs(Fr(teile_[1]) - y) > Fr(5, 10**6) + Fr(1, 10**9) or ('.' in teile_[1] and len(teile_[1].split('.')[-1]) > 5):
            F('Tabelle: Anzeigezeile falsch', repr(s) + ' für x = %s, y = %s' % (float(x), float(y)))

# Feste Zahlen in Folientexten, Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def g_(v): return ('%g' % float(v))
e0 = d['ex8'][0]
steht('Der Scheitel \\\\((%s \\\\mid %s)\\\\) gibt \\\\((x - %s)^2\\\\)' % (g_(e0['u']), g_(e0['v']), g_(e0['u'])), 'Thema 8')
if [e['a'] for e in d['ex8']] != [0.5, -2, 3]: F('Thema 8: andere Faktoren als geprüft', [e['a'] for e in d['ex8']])
steht('\\\\(x = %d\\\\)' % (3 ** 2), 'Lösung 3'); steht('W = {[}{-3};\\\\, \\\\infty{[}', 'Lösung 3')
if math.sqrt(9) - 3 != 0: F('Lösung 3', '')
steht('Bei \\\\((4 \\\\mid %s)\\\\)' % g_(-1.5 * math.sqrt(4)), 'Lösung 5')
for b_, per in ((4, math.pi / 2), (0.5, 4 * math.pi)):
    if any(abs(math.sin(b_ * (x + per)) - math.sin(b_ * x)) > 1e-9 for x in (0.3, 1.1, 2.9)) or all(abs(math.sin(b_ * (x + per / 2)) - math.sin(b_ * x)) < 1e-9 for x in (0.3, 1.1, 2.9)): F('Lösung 6: Periode', b_)
steht('Periode \\\\(\\\\dfrac{2\\\\pi}{4} = \\\\dfrac{\\\\pi}{2}\\\\)', 'Lösung 6'); steht('Periode \\\\(4\\\\pi\\\\)', 'Lösung 6')
q7 = (4 - 1, -2 * math.sqrt(4) + 3)
steht('= (%d \\\\mid %d)\\\\)' % q7, 'Lösung 7')
if abs(-2 * math.sqrt(q7[0] + 1) + 3 - q7[1]) > 1e-12: F('Lösung 7: Bildpunkt nicht auf dem Graphen', q7)
a8 = Fr(2 - 4) / (1 + 1) ** 2
steht('\\\\(2 = a \\\\cdot %d + 4\\\\), also \\\\(a = %s\\\\) und \\\\(y = %s \\\\cdot (x + 1)^2 + 4\\\\)' % ((1 + 1) ** 2, g_(a8), g_(a8)), 'Lösung 8')
c9 = [1, -4 + 1, 1 - 5]; D9 = c9[1] ** 2 - 4 * c9[2]; x9 = [(-c9[1] - math.isqrt(D9)) // 2, (-c9[1] + math.isqrt(D9)) // 2]
if math.isqrt(D9) ** 2 != D9: F('Lösung 9: Diskriminante kein Quadrat', D9)
steht('gibt \\\\(x^2 - %dx - %d = 0\\\\), also \\\\(x_1 = %d\\\\) und \\\\(x_2 = %d\\\\)' % (-c9[1], -c9[2], x9[0], x9[1]), 'Lösung 9')
steht('\\\\(S_1(%d \\\\mid %d)\\\\), \\\\(S_2(%d \\\\mid %d)\\\\)' % (x9[0], -x9[0] + 5, x9[1], -x9[1] + 5), 'Lösung 9')
if any(x * x - 4 * x + 1 != -x + 5 for x in x9): F('Lösung 9: Schnittstellen', x9)
c10 = [1, 1, -4 - 2]; D10 = 1 - 4 * c10[2]; x10 = [(-1 - math.isqrt(D10)) // 2, (-1 + math.isqrt(D10)) // 2]
steht('\\\\(x^2 + x - %d = 0\\\\): \\\\(%d\\\\) und \\\\(%d\\\\)' % (-c10[2], x10[0], x10[1]), 'Lösung 10')
steht('L = {]}{-\\\\infty};\\\\, {%d}{]} \\\\cup {[}%d;\\\\, \\\\infty{[}' % tuple(x10), 'Lösung 10')
steht('Testwert \\\\(0\\\\): \\\\(%d \\\\gt %d\\\\)' % (4, -2), 'Lösung 10')
if any((-x * x + 4 <= x - 2) != (x <= x10[0] or x >= x10[1]) for x in [Fr(i, 4) for i in range(-40, 41)]): F('Lösung 10: Lösungsmenge', x10)
g11 = d['giebel'][0]; Bb, H = g11['G']
steht('\\\\(%d\\\\text{ m}\\\\) breit und \\\\(%d\\\\text{ m}\\\\) hoch' % (Bb, H), 'Thema 11')
steht('\\\\(y = %d - %sx\\\\)' % (H, g_(Fr(H, Bb))), 'Thema 11')
steht('\\\\(A(x) = x \\\\cdot (%d - %sx) = -%sx^2 + %dx\\\\)' % (H, g_(Fr(H, Bb)), g_(Fr(H, Bb)), H), 'Thema 11')
steht('Nullstellen \\\\(0\\\\) und \\\\(%d\\\\), bei \\\\(x = %d\\\\)' % (Bb, Bb // 2), 'Thema 11'); steht('Nur \\\\(0 \\\\lt x \\\\lt %d\\\\)' % Bb, 'Thema 11')
if g11['sf'] != '-0.75\\,(x - 4)^2 + 12': F('Thema 11: Scheitelform', g11['sf'])
g2 = d['giebel'][1]; B2, H2 = g2['G']
steht('\\\\(%d\\\\text{ m}\\\\) breit und \\\\(%d\\\\text{ m}\\\\) hoch' % (B2, H2), 'Auftrag 11')
steht('\\\\(y = %d - %sx\\\\) und \\\\(A(x) = -%sx^2 + %dx\\\\) mit \\\\(0 \\\\lt x \\\\lt %d\\\\). Scheitel bei \\\\(x = %s\\\\): \\\\(y = %s\\\\) und \\\\(A = %s\\\\text{ m}^2\\\\)'
      % (H2, g_(Fr(H2, B2)), g_(Fr(H2, B2)), H2, B2, g_(g2['S'][0]), g_(H2 - Fr(H2, B2) * Fr(g2['S'][0])), g_(g2['S'][1])), 'Lösung 11')
if g2['S'][1] * 2 != B2 * H2 / 2: F('Lösung 11: halbe Dreiecksfläche', g2['S'])
V = d['vol']
steht('\\\\(%d\\\\text{ dm}^3\\\\) fassen' % V, 'Thema 12'); steht('\\\\(h = \\\\tfrac{%d}{x^2}\\\\)' % V, 'Thema 12'); steht('\\\\(O(x) = x^2 + \\\\dfrac{%d}{x}\\\\)' % (4 * V), 'Thema 12')
E20 = d['beh'][0]['E']
if (E20[0]['x'], E20[1]['x'], E20[2]['x']) != (3, 3.4, 3.42): F('Thema 12: andere Stufen als geprüft', E20)
E10 = d['beh'][1]['E']
steht('\\\\(O(x) = x^2 + \\\\tfrac{%d}{x}\\\\). Step \\\\(1\\\\): \\\\(x = %g\\\\). Start \\\\(%g\\\\), Step \\\\(0.1\\\\): \\\\(x = %g\\\\). Start \\\\(%g\\\\), Step \\\\(0.01\\\\): \\\\(x = %g\\\\) mit \\\\(O \\\\approx %.2f\\\\text{ dm}^2\\\\)'
      % (4 * 10, E10[0]['x'], E10[1]['start'], E10[1]['x'], E10[2]['start'], E10[2]['x'], E10[2]['y']), 'Lösung 12')
steht('nur \\\\(10\\\\text{ dm}^3\\\\) fassen', 'Auftrag 12')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Funktionen und Transformationen: ${d.rel.length} Kurven (Senkrechtentest), ${d.gal.length} Grundfunktionen, ${d.trafo.length} transformierte Terme, ` +
  `${d.s9.length} Schnittaufgaben, ${d.u10.length} Ungleichungen, ${d.tab.length} Wertetabellen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
