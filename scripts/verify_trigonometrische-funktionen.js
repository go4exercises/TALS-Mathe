#!/usr/bin/env node
// Selbsttest der Präsentation Trigonometrische Funktionen (praesentationen/trigonometrische-funktionen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_trigonometrische-funktionen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Winkel als Vielfache von π (piBruch, piTeX, piTxt, Achsenbeschriftung Fig.piZahl): Der Text wird zurückgelesen und
//     ausgerechnet; Brüche exakt mit Fraction, gekürzt und mit kleinstem Nenner.
//   - Schlüsselstellen aus den Formeln mit k (Nullstellen, Hoch- und Tiefpunkte, Pole): durch Abtasten der Funktion gesucht
//     (Vorzeichenwechsel und Halbieren, lokale Extrema durch Dreiteilen), ohne die Formeln.
//   - Deckung beim Verschieben (Periodizität): f(x + s) an Stützstellen mit f(x) und −f(x) verglichen.
//   - Allgemeine Sinusfunktion (alle Reglerwerte der Folien 7 bis 10): Der TeX-Text beider Formen wird zurückgelesen und
//     ausgewertet; Amplitude, Periode, Mittellinie, Startpunkt und erster Hochpunkt werden am abgetasteten Graphen gemessen.
//   - Vom Graphen zur Gleichung: Sinus- und Cosinusform aus dem Text ausgewertet, müssen dieselbe Funktion sein und die
//     abgelesenen Werte (grösster, kleinster Wert, Periode, Hochpunkt) treffen.
//   - Gleichung sin x = c (alle Reglerwerte): Lösungen durch Abtasten und Halbieren, Berührstellen bei c = ±1.
//   - Harmonische Schwingung (alle Reglerwerte): Periode, Frequenz, Nulldurchgang nach oben bei t0, erster Hochpunkt.
//   - Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf der Themenseite.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'trigonometrische-funktionen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { PI, P12, z, zk, ggT, piBruch, piTeX, piTxt, TRIG, KEY, stellen, deckung, welle, kenn, sinTeX, sinTeX2,
  ausGraph, loesSin, schwing, G11, Z10 };`, ctx);
const K = ctx.K;
// Achsenbeschriftung im Bogenmass: die statische Funktion aus dem Graph-Baukasten (ohne DOM)
const piZ = /static piZahl\(k,n\)\{[^\n]*\}\n/.exec(html);
const piZahl = piZ ? vm.runInNewContext('(class{' + piZ[0] + '}).piZahl') : null;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const PI = Math.PI, P12 = PI / 12;
const d = {};

// Winkel als Vielfache von π
d.pi = [];
for (let n = 1; n <= 24; n++) for (let k = -60; k <= 60; k++) {
  const x = k * PI / n, o = { k, n, tex: K.piTeX(x), txt: K.piTxt(x), b: K.piBruch(x) };
  kaputt(o.tex + o.txt, `π-Bruch ${k}/${n}`); d.pi.push(o);
}
d.piNicht = [1, 2, -0.4, 3.14, 0.52, 7.5].map(x => ({ x, tex: K.piTeX(x), txt: K.piTxt(x), b: K.piBruch(x) }));
if (!piZahl) melde('Fig.piZahl nicht gefunden', '');
else for (const n of [1, 2, 3, 4, 6]) for (let k = -30; k <= 30; k++)
  if (piZahl(k, n) !== K.piTxt(k * PI / n)) melde('Achsenbeschriftung weicht von piTxt ab', `${k}π/${n}: ${piZahl(k, n)} statt ${K.piTxt(k * PI / n)}`);

// Schlüsselstellen in den Fenstern der Folien
d.stellen = [];
for (const [fn, arten] of [['sin', ['n', 'h', 't']], ['cos', ['n', 'h', 't']], ['tan', ['n', 'pol']]])
  for (const [x0, x1] of [[-9 * PI / 4, 15 * PI / 4], [-PI, 2 * PI], [-PI, 3 * PI], [-7.3, 11.9]])
    for (const art of arten) d.stellen.push({ fn, art, x0, x1, L: K.stellen(fn, art, x0, x1) });

// Deckung beim Verschieben: alle Reglerwerte von Folie 5, dazu krumme Werte und die Probe von Folie 2
d.deck = [];
for (const fn of ['sin', 'cos', 'tan']) for (const s of [...bereich(0, 48, 1).map(v => v * P12), 0.3, 1, 3.14, 6.28, -PI / 2, -2 * PI])
  d.deck.push({ fn, s, d: K.deckung(fn, s) });

// Allgemeine Sinusfunktion: Reglerwerte der Folien 7 (a), 8 (b), 9 (u, v) und 10 (alle vier)
d.welle = [];
const XS = [-2.3, -0.7, 0, 0.4, 1.9, 3.3, 5.1];
const dazu = (a, b, u, v) => {
  const o = { a, b, u, v, kenn: K.kenn(a, b, u, v), tex: K.sinTeX(a, b, u, v), bunt: K.sinTeX(a, b, u, v, { a: 'ca', b: 'cb', u: 'ch', v: 'cc' }),
    tex2: K.sinTeX2(a, b, u, v), cos: K.sinTeX(a, b, u, v, {}, 'cos'), y: XS.map(x => K.welle(a, b, u, v, x)) };
  kaputt(o.tex + o.bunt + o.tex2 + o.cos, `Welle ${a} ${b} ${u} ${v}`); d.welle.push(o);
};
for (const a of bereich(-3, 3, 0.25)) if (a !== 0) dazu(a, 1, 0, 0);
for (const b of bereich(0.5, 4, 0.25)) dazu(1, b, 0, 0);
for (const u of bereich(-12, 12, 1)) for (const v of bereich(-2, 2, 0.25)) dazu(1, 1, u * P12, v);
for (const a of bereich(0.5, 3, 0.25)) for (const b of bereich(1, 3, 0.5)) for (const u of bereich(-12, 12, 3)) for (const v of bereich(-1.5, 1.5, 0.5)) dazu(a, b, u * P12, v);
for (const u of bereich(-12, 12, 1)) dazu(2, 2, u * P12, 1);
dazu(K.Z10.a, K.Z10.b, K.Z10.u, K.Z10.v); dazu(2.5, 2, -PI / 4, -1); dazu(-1, 0.5, 0, 0); dazu(-2, 3, PI / 6, 0.5);
d.z10 = { tex: K.sinTeX(K.Z10.a, K.Z10.b, K.Z10.u, K.Z10.v), tex2: K.sinTeX2(K.Z10.a, K.Z10.b, K.Z10.u, K.Z10.v) };
d.auf10 = K.sinTeX2(2.5, 2, -PI / 4, -1);

// Vom Graphen zur Gleichung
d.graph = K.G11.map(G => { const R = K.ausGraph(G);
  return { G, R, sin: K.sinTeX(R.a, R.b, R.uSin, R.v), cos: K.sinTeX(R.a, R.b, R.uCos, R.v, {}, 'cos'),
    bunt: K.sinTeX(R.a, R.b, R.uCos, R.v, { a: 'ca', b: 'cb', u: 'ch', v: 'cc' }, 'cos') }; });
d.graph.forEach((g, i) => kaputt(g.sin + g.cos, 'Graph ' + (i + 1)));

// Gleichung sin x = c: alle Reglerwerte, zwei Fenster
d.loes = [];
for (const c of bereich(-1.2, 1.2, 0.05)) for (const [x0, x1] of [[-2 * PI, 4 * PI], [0, 2 * PI]]) {
  const L = K.loesSin(c, x0, x1); d.loes.push({ c, x0, x1, x1g: L.x1, x2g: L.x2, alle: L.alle });
}

// Harmonische Schwingung: alle Reglerwerte
d.schwing = [];
for (const A of bereich(1, 4, 0.5)) for (const T of bereich(2, 6, 0.5)) for (const p of bereich(-12, 12, 1)) {
  const phi = p * P12, W = K.schwing(A, T, phi);
  d.schwing.push({ A, T, phi, om: W.om, f: W.f, t0: W.t0, th: W.th, y: [0, 0.5, 1.3, 2.7, 8].map(t => W.y(t)) });
}
d.html = html;

// Anker der Rücklinks, Anzahl der Aufträge und Lösungen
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
pi = math.pi
FN = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}

# --- TeX zurücklesen: Farbmakros weg, dann als Rechenausdruck auswerten -------------------------------------------
def ohne_farbe(s):   # \ca{…} → …, mit Klammerzählung; das {} vor einem Rechenzeichen fällt mit weg
    out = ''; i = 0
    while i < len(s):
        m = re.match(r'\\c[abhcr]\{', s[i:])
        if not m: out += s[i]; i += 1; continue
        j = i + m.end(); t = 1; k = j
        while t:
            t += (s[k] == '{') - (s[k] == '}'); k += 1
        inner = s[j:k-1]
        out += inner[2:] if inner.startswith('{}') else inner
        i = k
    return out
def ausdruck(s):   # TeX → Python-Ausdruck mit Malzeichen
    s = ohne_farbe(s)
    while True:
        t = re.sub(r'\\tfrac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        if t == s: break
        s = t
    s = s.replace('\\bigl(', '(').replace('\\bigr)', ')').replace('\\pi', ' pi ').replace('\\sin', ' sin').replace('\\cos', ' cos')
    if '\\' in s or '{' in s: return None
    tok = re.findall(r'\d+(?:\.\d+)?|sin|cos|pi|x|[()+\-*/]', s)
    if ''.join(tok) != s.replace(' ', ''): return None
    out = []
    for t in tok:
        if out and (out[-1][0].isdigit() or out[-1] in ('pi', 'x', ')')) and (t[0].isdigit() or t in ('pi', 'x', '(', 'sin', 'cos')): out.append('*')
        out.append(t)
    return ' '.join(out)
def wert(s, x=0.0):
    a = ausdruck(s)
    if a is None: return None
    try: return eval(a, {'__builtins__': {}}, {'sin': math.sin, 'cos': math.cos, 'pi': pi, 'x': x})
    except Exception: return None
def nah(a, b, tol=1e-9): return a is not None and b is not None and abs(a - b) <= tol * max(1, abs(b))

# --- Winkel als Vielfache von π ---------------------------------------------------------------------------------------
def klartext(s):   # 3π/2 → Bruch
    m = re.fullmatch(r'(−?)(\d*)π(?:/(\d+))?', s)
    if s == '0': return Fr(0)
    if not m: return None
    return (-1 if m.group(1) else 1) * Fr(int(m.group(2) or 1), int(m.group(3) or 1))
for q in d['pi']:
    soll = Fr(q['k'], q['n'])
    if not nah(wert(q['tex']), float(soll) * pi): F('piTeX: Text ergibt nicht den Winkel', '%s/%s: %s' % (q['k'], q['n'], q['tex']))
    if klartext(q['txt']) != soll: F('piTxt: Text ergibt nicht den Winkel', '%s/%s: %s' % (q['k'], q['n'], q['txt']))
    b = q['b']
    if b is None or Fr(b['k'], b['n']) != soll or b['n'] != soll.denominator or b['k'] != soll.numerator: F('piBruch: nicht gekürzt oder falsch', '%s/%s: %s' % (q['k'], q['n'], b))
    if '-0' in q['tex'] or '−0' in q['txt']: F('minus null', q['tex'])
for q in d['piNicht']:
    if q['b'] is not None: F('piBruch: kein Vielfaches von π erkannt als eines', q['x'])
    if not nah(float(q['tex']), q['x'], 0.006) or not nah(float(q['txt'].replace('−', '-')), q['x'], 0.006): F('piTeX: Dezimalzahl falsch', q)

# --- Schlüsselstellen durch Abtasten ---------------------------------------------------------------------------------
def halbiere(g, a, b):
    ga = g(a)
    for _ in range(80):
        m = (a + b) / 2; gm = g(m)
        if (ga < 0) == (gm < 0): a, ga = m, gm
        else: b = m
    return (a + b) / 2
def nullst(g, x0, x1, n=4000):   # Vorzeichenwechsel von g; Randstellen mit Wert 0 zählen mit
    R = []; h = (x1 - x0) / n
    X = [x0 + i * h for i in range(n + 1)]
    for i in range(n):
        a, b = X[i], X[i + 1]; ga, gb = g(a), g(b)
        if abs(ga) < 1e-12: R.append(a); continue
        if i == n - 1 and abs(gb) < 1e-12: R.append(b); continue
        if abs(gb) < 1e-12: continue
        if (ga < 0) != (gb < 0): R.append(halbiere(g, a, b))
    return R
def extrema(g, x0, x1, vz, n=4000):   # lokale Maxima (vz = 1) oder Minima (vz = −1) durch Dreiteilen, auch am Rand des Fensters
    R = []; h = (x1 - x0) / n; f = lambda x: vz * g(x)
    for i in range(0, n + 1):
        x = x0 + i * h
        if f(x) >= f(x - h) and f(x) > f(x + h):
            a, b = x - h, x + h
            for _ in range(200):
                m1, m2 = a + (b - a) / 3, b - (b - a) / 3
                if f(m1) < f(m2): a = m1
                else: b = m2
            xm = (a + b) / 2
            if x0 - 1e-7 <= xm <= x1 + 1e-7: R.append(xm)
    return R
def gleich(A, B, tol=1e-6): return len(A) == len(B) and all(abs(a - b) <= tol for a, b in zip(A, B))
for s in d['stellen']:
    g = FN[s['fn']]; x0, x1 = s['x0'], s['x1']; ist = [q['x'] for q in s['L']]
    if s['art'] == 'n':
        soll = [x for x in nullst(math.sin, x0, x1)] if s['fn'] != 'cos' else nullst(math.cos, x0, x1)   # tan x = 0 genau dort, wo sin x = 0
        if s['fn'] == 'tan': soll = [x for x in soll if abs(math.cos(x)) > 0.5]
    elif s['art'] == 'pol': soll = nullst(math.cos, x0, x1)                                            # Nenner null
    else: soll = extrema(g, x0, x1, 1 if s['art'] == 'h' else -1)
    if not gleich(ist, sorted(soll)): F('Schlüsselstellen falsch', '%s %s [%.2f, %.2f]: %s statt %s' % (s['fn'], s['art'], x0, x1, ['%.3f' % v for v in ist], ['%.3f' % v for v in sorted(soll)]))
    for q in s['L']:
        if s['art'] == 'h' and not nah(g(q['x']), 1): F('Hochpunkt nicht auf der Höhe 1', s['fn'])
        if s['art'] == 't' and not nah(g(q['x']), -1): F('Tiefpunkt nicht auf der Höhe −1', s['fn'])
    ks = [q['k'] for q in s['L']]
    if ks != list(range(ks[0], ks[0] + len(ks))) if ks else False: F('Schlüsselstellen: k nicht fortlaufend', s)

# --- Deckung -------------------------------------------------------------------------------------------------------
for q in d['deck']:
    g = FN[q['fn']]; s = q['s']; X = [0.137 + 0.291 * i for i in range(40)]
    ok = lambda vz: all(abs(g(x + s) - vz * g(x)) < 1e-7 * max(1, abs(g(x))) for x in X)
    soll = 'start' if abs(s) < 1e-9 else 'deckt' if ok(1) else 'gespiegelt' if ok(-1) else 'nein'
    if q['d'] != soll: F('Deckung falsch', '%s, s = %.4f: %s statt %s' % (q['fn'], s, q['d'], soll))

# --- Allgemeine Sinusfunktion ---------------------------------------------------------------------------------------
XS = [-2.3, -0.7, 0, 0.4, 1.9, 3.3, 5.1]
for w in d['welle']:
    a, b, u, v = w['a'], w['b'], w['u'], w['v']; wo = 'a=%s b=%s u=%.4f v=%s' % (a, b, u, v)
    f = lambda x: a * math.sin(b * x - b * u) + v
    if not all(nah(y, f(x), 1e-9) for x, y in zip(XS, w['y'])): F('welle: Funktionswert falsch', wo)
    for name in ('tex', 'tex2'):
        if not all(nah(wert(w[name], x), f(x), 1e-9) for x in XS): F('Gleichung als Text beschreibt eine andere Funktion (%s)' % name, wo + ': ' + w[name])
    if not all(nah(wert(w['cos'], x), a * math.cos(b * (x - u)) + v, 1e-9) for x in XS): F('Cosinusform als Text falsch', wo + ': ' + w['cos'])
    if ohne_farbe(w['bunt']).replace(' ', '') != w['tex'].replace(' ', ''): F('farbige Gleichung weicht von der einfarbigen ab', wo + ': ' + w['bunt'])
    if re.search(r'(^|[^.\d])1\\(sin|cos)|\(1x|\(1\(|[+-] 0($|[^.])|--|\+ -', w['tex'] + ' ' + w['tex2']): F('Gleichung unschön (Faktor 1, Summand 0, doppeltes Zeichen)', w['tex'] + ' | ' + w['tex2'])
    k = w["kenn"]; p = k["p"]; n = 720
    Y = [f(u + p * i / n) for i in range(n + 1)]
    if not (nah(max(Y), k['max'], 1e-6) and nah(min(Y), k['min'], 1e-6)): F('grösster oder kleinster Wert falsch', wo)
    if not nah((max(Y) - min(Y)) / 2, k['amp'], 1e-6) or not nah((max(Y) + min(Y)) / 2, k['mitte'], 1e-6) and abs(k['mitte']) > 1e-9: F('Amplitude oder Mittellinie falsch', wo)
    if abs((max(Y) + min(Y)) / 2 - k['mitte']) > 1e-6: F('Mittellinie falsch', wo)
    if not all(nah(f(x + p), f(x), 1e-9) for x in XS): F('Periode falsch: f(x + p) ist nicht f(x)', wo)
    if any(all(abs(f(x + p / m) - f(x)) < 1e-9 for x in XS) for m in (2, 3, 4)): F('Periode nicht die kleinste', wo)
    if not nah(f(k['x0']), v, 1e-9) or (f(k['x0'] + 1e-4) > v) != (a > 0): F('Startpunkt falsch', wo)
    if not nah(f(k['hoch']), k['max'], 1e-9) or not (k['x0'] < k['hoch'] < k['x0'] + p): F('erster Hochpunkt falsch', wo)
    if not all(nah(a * math.sin(b * x + k['c']) + v, f(x), 1e-9) for x in XS): F('c = −b·u falsch', wo)
if d['z10']['tex2'] != '2\\sin(2x - \\tfrac{\\pi}{2}) + 1': F('Folie 10: Beispiel in Schritt 4 passt nicht zum Ziel der Fahrt', d['z10'])
if d['auf10'] != '2.5\\sin(2x + \\tfrac{\\pi}{2}) - 1': F('Auftrag 10: Regler der Lösung geben eine andere Gleichung', d['auf10'])

# --- Vom Graphen zur Gleichung --------------------------------------------------------------------------------------
for g in d['graph']:
    G = g['G']; fs = lambda x: wert(g['sin'], x); fc = lambda x: wert(g['cos'], x)
    X = [G['xh'] + G['p'] * i / 480 for i in range(-480, 481)]
    Ys = [fs(x) for x in X]; Yc = [fc(x) for x in X]
    if None in Ys or None in Yc: F('Graph: Gleichung nicht lesbar', g['sin'] + ' | ' + g['cos']); continue
    if not all(nah(a, b, 1e-9) for a, b in zip(Ys, Yc)): F('Graph: Sinus- und Cosinusform sind nicht dieselbe Funktion', g['sin'] + ' | ' + g['cos'])
    if not nah(max(Ys), G['max'], 1e-9) or not nah(min(Ys), G['min'], 1e-9): F('Graph: grösster oder kleinster Wert nicht getroffen', g['sin'])
    if not nah(fs(G['xh']), G['max'], 1e-9) or not nah(fs(G['xh'] + G['p']), G['max'], 1e-9) or not nah(fs(G['xh'] + G['p'] / 2), G['min'], 1e-9): F('Graph: Hoch- oder Tiefpunkt nicht getroffen', g['sin'])
    if sum(1 for i in range(1, len(Ys) - 1) if Ys[i] > Ys[i-1] and Ys[i] >= Ys[i+1]) != 1: F('Graph: Periode falsch (nicht genau ein Hochpunkt zwischen den Rändern)', g['sin'])
    R = g['R']
    if not nah(fs(R['uSin']), R['v'], 1e-9) or fs(R['uSin'] + 1e-4) <= R['v']: F('Graph: Startpunkt des Sinus kein Durchgang nach oben', g['sin'])
    if ohne_farbe(g['bunt']).replace(' ', '') != g['cos'].replace(' ', ''): F('Graph: farbige Gleichung weicht ab', g['bunt'])

# --- Gleichung sin x = c ---------------------------------------------------------------------------------------------
for q in d['loes']:
    c, x0, x1 = q['c'], q['x0'], q['x1']; ist = [e['x'] for e in q['alle']]
    if abs(c) > 1: soll = []
    elif abs(abs(c) - 1) < 1e-12: soll = extrema(math.sin, x0, x1, 1 if c > 0 else -1)
    else: soll = nullst(lambda x: math.sin(x) - c, x0, x1)
    if not gleich(ist, sorted(soll), 1e-6): F('sin x = c: Lösungen falsch', 'c = %s auf [%.2f, %.2f]: %s statt %s' % (c, x0, x1, ['%.3f' % v for v in ist], ['%.3f' % v for v in sorted(soll)]))
    if abs(c) <= 1:
        if not nah(math.sin(q['x1g']), c, 1e-12) or not -pi / 2 - 1e-12 <= q['x1g'] <= pi / 2 + 1e-12: F('sin x = c: x1 falsch', c)
        if not nah(q['x1g'] + q['x2g'], pi, 1e-12): F('sin x = c: x2 ist nicht π − x1', c)
        for e in q['alle']:
            if not nah(e['x'], (q['x1g'] if e['typ'] == 1 else q['x2g']) + 2 * e['k'] * pi, 1e-9): F('sin x = c: Typ oder k falsch', c)
    elif q['x1g'] is not None: F('sin x = c: Grundlösung trotz |c| > 1', c)

# --- Harmonische Schwingung ------------------------------------------------------------------------------------------
for s in d['schwing']:
    A, T, phi = s['A'], s['T'], s['phi']; wo = 'A=%s T=%s phi=%.4f' % (A, T, phi)
    y = lambda t: A * math.sin(2 * pi * t / T + phi)
    if not all(nah(a, y(t), 1e-9) for a, t in zip(s['y'], [0, 0.5, 1.3, 2.7, 8])): F('Schwingung: Auslenkung falsch', wo)
    if not nah(s['f'] * T, 1) or not nah(s['om'], 2 * pi * s['f']) or not nah(s['om'] * T, 2 * pi): F('Schwingung: T, f, ω passen nicht zusammen', wo)
    if abs(y(s['t0'])) > 1e-9 or y(s['t0'] + 1e-4) <= 0: F('Schwingung: t0 ist kein Durchgang nach oben', wo)
    if not nah(y(s['th']), A, 1e-9) or not -1e-9 <= s['th'] < T: F('Schwingung: erster Hochpunkt falsch', wo + ' th=%s' % s['th'])

# --- Feste Zahlen: nachrechnen, dann den Wortlaut in der Seite suchen ------------------------------------------------
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def piT(x, kurz=False):   # Vielfaches von π als TeX, wie es in den Lösungen steht (im JS-Text mit doppeltem Backslash)
    q = Fr(x / pi).limit_denominator(24)
    if abs(float(q) * pi - x) > 1e-7: return '?'
    z_ = ('' if abs(q.numerator) == 1 else str(abs(q.numerator))) + '\\\\pi'
    return ('-' if q < 0 else '') + (z_ if q.denominator == 1 else '\\\\tfrac{%s}{%d}' % (z_, q.denominator))
# 1
steht('\\\\(\\\\sin\\\\tfrac{7\\\\pi}{6} = %g\\\\)' % round(math.sin(7 * pi / 6), 9), 'Lösung 1')
L = nullst(lambda x: math.sin(x) - math.sin(7 * pi / 6), 0, 2 * pi)
if len(L) != 2 or not nah(L[0], 7 * pi / 6, 1e-7): F('Lösung 1: nicht genau zwei Winkel', L)
steht('bei \\\\(x = %s\\\\)' % piT(L[1]), 'Lösung 1')
steht('\\\\(2\\\\pi \\\\approx %.2f\\\\)' % (2 * pi), 'Folie 1'); steht('\\\\(\\\\cos 0 = %d\\\\)' % math.cos(0), 'Folie 2')
# 2
L = nullst(math.cos, 0, 2 * pi)
steht('Bei \\\\(x = %s\\\\) und \\\\(x = %s\\\\)' % tuple(piT(x) for x in L), 'Lösung 2')
if any(abs(math.sin(x + pi / 2)) > 1e-9 for x in L): F('Lösung 2: Höhe von Q nicht null', L)
# 3
L = [x for x in nullst(lambda x: math.sin(x) - math.cos(x), -pi, 2 * pi) if abs(math.tan(x) - 1) < 1e-6]
steht('bei \\\\(x = %s\\\\), \\\\(%s\\\\) und \\\\(%s\\\\)' % tuple(piT(x) for x in L), 'Lösung 3')
steht('Pole bei \\\\(%s\\\\), \\\\(%s\\\\) und \\\\(%s\\\\)' % tuple(piT(x) for x in nullst(math.cos, -pi, 2 * pi)), 'Lösung 3')
# 4: Fenster der Folie aus dem Skript lesen
m = re.search(r'X0=-9\*PI/4,X1=15\*PI/4;', h)
if not m: F('Folie 4: Fenster nicht gefunden', '')
Tp = extrema(math.sin, -9 * pi / 4, 15 * pi / 4, -1)
if len(Tp) != 3: F('Folie 4: nicht drei Tiefpunkte im Bild', Tp)
else:
    ks = [round((x - 3 * pi / 2) / (2 * pi)) for x in Tp]
    steht('\\\\(\\\\left(%s \\\\mid -1\\\\right)\\\\) mit \\\\(k = %d\\\\), \\\\(\\\\left(%s \\\\mid -1\\\\right)\\\\) mit \\\\(k = %d\\\\) und \\\\(\\\\left(%s \\\\mid -1\\\\right)\\\\) mit \\\\(k = %d\\\\)' % (piT(Tp[0]), ks[0], piT(Tp[1]), ks[1], piT(Tp[2]), ks[2]), 'Lösung 4')
for fn in ('sin', 'cos'):   # im Bild liegen zu k = −1, 0, 1 je genau die drei Hoch- und Tiefpunkte
    for vz in (1, -1):
        if len(extrema(FN[fn], -9 * pi / 4, 15 * pi / 4, vz)) != 3: F('Folie 4: nicht je drei Hoch- und Tiefpunkte im Bild', fn)
# 5
steht('\\\\(\\\\sin 0.4 \\\\approx %.3f\\\\)' % math.sin(0.4), 'Auftrag 5')
steht('\\\\(\\\\sin(0.4 + 2\\\\pi) \\\\approx %.3f\\\\) und \\\\(\\\\sin(0.4 - 4\\\\pi) \\\\approx %.3f\\\\)' % (math.sin(0.4 + 2 * pi), math.sin(0.4 - 4 * pi)), 'Lösung 5')
steht('\\\\(\\\\sin(0.4 + \\\\pi) \\\\approx %.3f\\\\)' % math.sin(0.4 + pi), 'Lösung 5')
# 6
steht('\\\\(\\\\cos 1 \\\\approx %.3f\\\\) und \\\\(\\\\sin 1 \\\\approx %.3f\\\\)' % (math.cos(1), math.sin(1)), 'Auftrag 6')
steht('\\\\(\\\\cos(-1) \\\\approx %.3f\\\\) (gerade), \\\\(\\\\sin(-1) \\\\approx %.3f\\\\) (ungerade)' % (math.cos(-1), math.sin(-1)), 'Lösung 6')
steht('\\\\approx %.3f\\\\).' % math.tan(-1), 'Lösung 6')
# 7
steht('\\\\(y = -2.5 \\\\cdot %g = %g\\\\)' % (round(math.sin(pi / 6), 9), round(-2.5 * math.sin(pi / 6), 9)), 'Lösung 7')
# 8
steht('\\\\(p = \\\\tfrac{2\\\\pi}{3} \\\\approx %.2f\\\\)' % (2 * pi / 3), 'Lösung 8')
steht('\\\\(p = \\\\tfrac{2\\\\pi}{0.4} = %s \\\\approx %.2f\\\\)' % (piT(2 * pi / 0.4), 2 * pi / 0.4), 'Lösung 8')
steht('\\\\(b = \\\\tfrac{2\\\\pi}{8\\\\pi} = %g\\\\)' % (2 * pi / (8 * pi)), 'Lösung 8')
steht('\\\\(b = 0.5\\\\) verdoppelt die Periode auf \\\\(%s\\\\)' % piT(2 * pi / 0.5), 'Folie 8')
# 9
f9 = lambda x: math.sin(x + pi / 4) + 2
Y = [f9(i / 100) for i in range(-700, 700)]
steht('Die Wertemenge ist \\\\([%g;\\\\,%g]\\\\)' % (round(min(Y), 3), round(max(Y), 3)), 'Lösung 9')
if not nah(f9(-pi / 4), 2) or f9(-pi / 4 + 1e-4) <= 2: F('Lösung 9: Startpunkt', '')
# 10
f10 = lambda x: 2.5 * math.sin(2 * x + pi / 2) - 1
Y = [f10(i / 1000) for i in range(-4000, 4000)]
x0 = [x for x in nullst(lambda x: f10(x) + 1, -1.5, 0.2) if f10(x + 1e-4) > -1]
steht('Periode \\\\(p = \\\\tfrac{2\\\\pi}{2} = %s\\\\), Startpunkt \\\\(x_0 = -\\\\tfrac{c}{b} = %s\\\\), Wertemenge \\\\([%g;\\\\,%g]\\\\)' % (piT(2 * pi / 2), piT(x0[0]) if len(x0) == 1 else '?', round(min(Y), 3), round(max(Y), 3)), 'Lösung 10')
if not nah((max(Y) - min(Y)) / 2, 2.5, 1e-5) or not all(nah(f10(x + pi), f10(x), 1e-9) for x in XS): F('Lösung 10: Amplitude oder Periode', '')
steht('um \\\\(%s\\\\) verschoben, nicht um \\\\(%s\\\\)' % (piT((pi / 2) / 2), piT(pi / 2)), 'Folie 10')
# 11
fc = lambda x: 2 * math.cos(pi / 3 * x) + 3
fsn = lambda x: 2 * math.sin(pi / 3 * (x + 1.5)) + 3
if not (nah(fc(0), 5) and nah(fc(6), 5) and nah(fc(3), 1)) or not all(nah(fc(i / 7), fsn(i / 7), 1e-9) for i in range(-30, 60)): F('Lösung 11: Gleichungen treffen die Punkte nicht', '')
steht('\\\\(v = %g\\\\), \\\\(a = %g\\\\), \\\\(p = %g\\\\), also \\\\(b = \\\\tfrac{2\\\\pi}{6} = %s\\\\)' % ((5 + 1) / 2, (5 - 1) / 2, 6 - 0, piT(2 * pi / 6)), 'Lösung 11')
steht('y = 2\\\\cos\\\\!\\\\left(\\\\tfrac{\\\\pi}{3}x\\\\right) + 3', 'Lösung 11'); steht('y = 2\\\\sin\\\\!\\\\left(\\\\tfrac{\\\\pi}{3}(x + %g)\\\\right) + 3' % (6 / 4), 'Lösung 11')
# 12
T = Fr(12, 3); om = 2 * pi / float(T)
steht('\\\\(T = %g\\\\text{ s}\\\\), \\\\(f = %g\\\\text{ Hz}\\\\), \\\\(\\\\omega = \\\\tfrac{2\\\\pi}{4} \\\\approx %.2f\\\\text{ s}^{-1}\\\\)' % (float(T), float(1 / T), om), 'Lösung 12')
steht('\\\\(y = 2.5\\\\sin(%.2f\\\\,t)\\\\) und \\\\(y(0.5) \\\\approx %.2f\\\\text{ cm}\\\\)' % (om, 2.5 * math.sin(om * 0.5)), 'Lösung 12')
if '%.2f' % (2.5 * math.sin(round(om, 2) * 0.5)) != '%.2f' % (2.5 * math.sin(om * 0.5)): F('Lösung 12: gerundetes ω gibt einen anderen Wert', '')
# 13
L = nullst(lambda x: math.sin(x) + 0.5, 0, 2 * pi)
steht('L = \\\\left\\\\{%s;\\\\, %s\\\\right\\\\}' % tuple(piT(x) for x in L), 'Lösung 13')
steht('\\\\(x_1 = \\\\arcsin(-0.5) = %s\\\\)' % piT(math.asin(-0.5)), 'Lösung 13')
steht('\\\\(x_1 + 2\\\\pi = %s\\\\)' % piT(math.asin(-0.5) + 2 * pi), 'Lösung 13'); steht('\\\\(x_2 = \\\\pi - x_1 = %s\\\\)' % piT(pi - math.asin(-0.5)), 'Lösung 13')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Trigonometrische Funktionen: ${d.pi.length} Winkel als Vielfache von π, ${d.stellen.length} Listen von Schlüsselstellen, ${d.deck.length} Verschiebungen, ` +
  `${d.welle.length} Sinusfunktionen, ${d.graph.length} Graphen, ${d.loes.length} Gleichungen sin x = c, ${d.schwing.length} Schwingungen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
