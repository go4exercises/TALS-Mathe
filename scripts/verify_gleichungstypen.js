#!/usr/bin/env node
// Selbsttest der Präsentation Gleichungstypen (praesentationen/gleichungstypen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_gleichungstypen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - Potenzgleichung (alle Reglerwerte, n = 2 … 5): je monotonem Ast von xⁿ höchstens eine Lösung, durch Halbieren gesucht; der Text nennt gleich viele.
//   - Wurzelgleichung √(x + 2) = x − t (alle Reglerwerte): statt zu quadrieren mit y = √(x + 2) substituiert (y² − y − (2 + t) = 0, nur y ≥ 0);
//     jeder Kandidat erfüllt die quadrierte Gleichung, jede Scheinlösung die Gleichung mit −√.
//   - Bruchgleichungen (Themen 3 und 4, alle Reglerwerte): exaktes Einsetzen mit Brüchen auf einem Gitter aller Viertel bzw. Vieta und
//     Scheitelwert statt Lösungsformel; die Polstelle ist nie Lösung.
//   - Exponentialgleichungen: Exponentenvergleich exakt mit Brüchen, a^x = b durch Potenzieren statt Logarithmieren, die Substitution durch
//     Einsetzen in die ursprüngliche Gleichung; der Gleichungstext wird zurückgelesen und mit (u − 4)(u − q) verglichen.
//   - Logarithmusgleichung (alle Reglerwerte): die linke Seite ist in D streng wachsend, die eine Lösung wird durch Halbieren gesucht.
//   - Ungleichungen (Betrag, linear, quadratisch, Produkt, Bruch; alle Reglerwerte und Zeichen): Die Intervalle aus ungl() werden auf einem
//     Gitter von Sechzehnteln Punkt für Punkt mit der direkt ausgewerteten Ungleichung verglichen (exakt mit Brüchen); die Schreibweise
//     ]a; b[ aus ivTeX wird zurückgelesen und muss dieselben Intervalle ergeben.
//   - Vorzeichentabelle: jedes Vorzeichen an der Teststelle direkt ausgerechnet; die Teststellen liegen in ihren Abschnitten.
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'gleichungstypen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, sauber, istRund, polyTeX, xMinus, menge, LTeX, quad, potenzgl, potenzText, wurzelgl, bruchLin, bruchQuad,
  BAS5, expvgl, potTeX, expgl, BAS6, expsub, expsubGl, loggl, ungl, ivTeX, ITeX, REL, RELTEX, dreh, betraggl, betragungl, polygl, linungl,
  quadungl, vzTab, prodLF, produngl, lfTeX, bruchungl };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const iv = I => I.map(q => ({ a: Number.isFinite(q.a) ? q.a : null, b: Number.isFinite(q.b) ? q.b : null, za: q.za, zb: q.zb }));   // ±∞ als null
const mitTeX = (I, wo) => { const tex = K.ivTeX(I), L = K.ITeX(I); kaputt(tex + L, wo); return { I: iv(I), tex, L }; };
const d = {};

// 1 Potenzgleichung
d.potenz = [];
for (const n of [2, 3, 4, 5]) for (const a of bereich(-9, 9, 0.5)) { const text = K.potenzText(n, a); kaputt(text, `Potenz n=${n} a=${a}`); d.potenz.push({ n, a, L: K.potenzgl(n, a), text }); }
// 2 Wurzelgleichung
d.wurzel = [...bereich(-3, 4, 0.25), -2.26, -2.24, 0.01, 1.37].map(t => { const W = K.wurzelgl(t); kaputt(K.polyTeX(W.c, 4) + K.LTeX(W.L), 'Wurzel t=' + t); return { t, c: W.c, D: W.D, K: W.K, L: W.L, tex: K.polyTeX(W.c, 4) }; });
// 3, 4 Bruchgleichungen
d.bruchLin = bereich(-3, 5, 0.5).map(t => ({ t, ...K.bruchLin(t) }));
d.bruchQuad = bereich(-2, 6, 0.25).map(k => { const B = K.bruchQuad(k); kaputt(K.polyTeX(B.c) + K.LTeX(B.L), 'Bruch k=' + k); return { k, c: B.c, D: B.D, K: B.K, L: B.L }; });
// 5, 6, 7 Exponentialgleichungen
d.expvgl = [];
K.BAS5.forEach(B => bereich(-2, 3, 1).forEach(m => d.expvgl.push({ a: B.a, m, x: K.expvgl(m), tex: K.potTeX(B.a, m), y: B.y })));
d.expgl = [];
K.BAS6.forEach(B => bereich(-4, 12, 0.5).forEach(b => d.expgl.push({ a: B.a, b, x: K.expgl(B.a, b) })));
d.bas6 = K.BAS6.map(B => [B.a, B.tex]);
d.expsub = bereich(-4, 8, 1).map(q => { const E = K.expsub(q), gl = K.expsubGl(q); kaputt(gl + K.polyTeX(E.c, 2, 'u') + K.LTeX(E.X), 'Substitution q=' + q); return { q, c: E.c, U: E.U, X: E.X, gl, utex: K.polyTeX(E.c, 2, 'u') }; });
// 8 Logarithmusgleichung
d.log = bereich(-6, 6, 1).map(t => { const G = K.loggl(t); kaputt(K.polyTeX(G.c) + K.xMinus(t) + K.LTeX(G.L), 'Logarithmus t=' + t); return { t, c: G.c, g: G.g, K: G.K, L: G.L }; });
// 9 Betrag
d.betrag = [];
for (const c of bereich(-4, 4, 0.5)) for (const r of bereich(-2, 6, 0.5)) {
  const o = { c, r, L: K.betraggl(c, r), le: mitTeX(K.betragungl(c, r, '<='), `Betrag ≤ c=${c} r=${r}`), gt: mitTeX(K.betragungl(c, r, '>'), `Betrag > c=${c} r=${r}`) };
  kaputt(K.LTeX(o.L), `Betrag c=${c} r=${r}`); d.betrag.push(o); }
// 10 Polynomgleichung
d.poly = bereich(-3, 6, 0.5).map(k => ({ k, L: K.polygl(k) }));
// 11 Lineare Ungleichung (auf der Folie nur «<» und c = 6; hier alle Zeichen und weitere rechte Seiten)
d.lin = [];
for (const k of bereich(-3, 3, 0.5)) for (const c of [6, -4, 0]) for (const rel of K.REL) d.lin.push({ k, c, rel, ...mitTeX(K.linungl(k, c, rel), `linear k=${k}`) });
// 12 Quadratische Ungleichung
d.quad = [];
for (const c of bereich(-8, 4, 0.5)) for (const rel of K.REL) { const Q = K.quadungl(-2, c, rel); d.quad.push({ p: -2, q: c, rel, N: Q.N, D: Q.D, ...mitTeX(Q.I, `quadratisch c=${c} ${rel}`) }); }
for (const [p, q] of [[-1, -6], [4, 5], [0, -4], [6, 9]]) for (const rel of K.REL) { const Q = K.quadungl(p, q, rel); d.quad.push({ p, q, rel, N: Q.N, D: Q.D, ...mitTeX(Q.I, `quadratisch ${p} ${q}`) }); }
// 13 Vorzeichentabelle: Gitter von Nullstellen (auch doppelte und dreifache)
d.prod = [];
const gitter = bereich(-4.5, 4.5, 1.5);
for (const r1 of gitter) for (const r2 of gitter) for (const r3 of [-3, -1.5, 0, 0.5, 1, 3, 4.5]) { const R = [r1, r2, r3], T = K.vzTab(R);
  kaputt(K.lfTeX(R), 'Produkt ' + R);
  d.prod.push({ R, N: T.N, M: T.M, fak: T.fak, prod: T.prod, lf: K.lfTeX(R), rel: K.REL.map(rel => ({ rel, ...mitTeX(K.produngl(R, rel), 'Produkt ' + R) })) }); }
// 14 Bruchungleichung
d.bruchungl = [];
for (const c of bereich(-3, 3, 0.5)) for (const rel of K.REL) { const B = K.bruchungl(c, rel); kaputt(K.polyTeX(B.zn), 'Bruchungleichung c=' + c);
  d.bruchungl.push({ c, rel, zn: B.zn, x0: B.x0, K: B.K, zntex: K.polyTeX(B.zn), ...mitTeX(B.I, `Bruchungleichung c=${c} ${rel}`) }); }
d.dreh = K.REL.map(r => [r, K.dreh(r)]);
d.html = html;

// Anker der Rücklinks, Zahl der Aufträge und Lösungen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (themen !== 14) melde('nicht 14 Themen', themen);
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    // der Abschnitt jeder Folie (TH[0], TH[1], TH[2]) passt zur Themenseite des Rücklinks (a, b, c)
    const sec = [...html.matchAll(/^folie\(TH\[(\d)\]/gm)].map(m => +m[1]);
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if ('abc'[sec[i]] !== k) melde('Rücklink zeigt auf die Themenseite eines anderen Abschnitts', `Thema ${i + 1}`);
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); }); } }

const py = String.raw`
import json, math, re, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def B(x): return Fr(str(x))
def nah(a, b, tol=1e-9): return abs(a - b) <= tol * max(1, abs(a), abs(b))
def gleich(A, Bq, tol=1e-9): return len(A) == len(Bq) and all(nah(a, b, tol) for a, b in zip(A, Bq))
def halbieren(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2; fm = f(m)
        if (fm > 0) == (flo > 0): lo, flo = m, fm
        else: hi = m
    return (lo + hi) / 2
def mengen_zahl(text):   # Anzahl Elemente der letzten Menge L = {…} im Text
    m = re.findall(r'L (?:=|\\approx) \\\{(.*?)\\\}', text)[-1]
    return 0 if m.strip() == '\\,' else m.count(';') + 1

# 1 Potenzgleichung: Äste von x^n sind monoton
for p in d['potenz']:
    n, a = p['n'], p['a']; soll = []
    if n % 2 == 0:
        if a > 0: w = halbieren(lambda x: x ** n - a, 0, 10); soll = [-w, w]
        elif a == 0: soll = [0]
    else:
        soll = [0] if a == 0 else [halbieren(lambda x: x ** n - a, 0, 10)] if a > 0 else [halbieren(lambda x: x ** n - a, -10, 0)]
    if not gleich(p['L'], soll): F('Potenzgleichung: Lösungen falsch', 'n=%s a=%s: %s statt %s' % (n, a, p['L'], soll))
    if mengen_zahl(p['text']) != len(soll): F('Potenzgleichung: Text nennt nicht alle Lösungen', p['text'])
    if soll and ('%g' % round(abs(soll[-1]), 2)) not in p['text']: F('Potenzgleichung: Wert fehlt im Text', p['text'])

# 2 Wurzelgleichung über die Substitution y = sqrt(x + 2) >= 0: y^2 - y - (2 + t) = 0
for w in d['wurzel']:
    t = w['t']; D = 9 + 4 * t; soll = []
    if D >= 0:
        ys = sorted(set([(1 - math.sqrt(D)) / 2, (1 + math.sqrt(D)) / 2]))
        soll = sorted(y * y - 2 for y in ys if y >= -1e-12)
    if not gleich(w['L'], soll, 1e-7): F('Wurzelgleichung: Lösungen falsch', 't=%s: %s statt %s' % (t, w['L'], soll))
    for k in w['K']:
        x = k['x']
        if abs(x + 2 - (x - t) ** 2) > 1e-7: F('Wurzelgleichung: Kandidat löst die quadrierte Gleichung nicht', 't=%s x=%s' % (t, x))
        li, re_ = math.sqrt(max(0, x + 2)), x - t
        if abs(k['li'] - li) > 1e-9 or abs(k['re'] - re_) > 1e-9: F('Wurzelgleichung: Werte der Probe falsch', 't=%s x=%s' % (t, x))
        if k['ok'] != (abs(li - re_) < 1e-6): F('Wurzelgleichung: Probe falsch entschieden', 't=%s x=%s' % (t, x))
        if not k['ok'] and abs(-li - re_) > 1e-6: F('Wurzelgleichung: Scheinlösung liegt nicht auf dem unteren Ast', 't=%s x=%s' % (t, x))
    if not gleich(w['c'], [1, -(2 * t + 1), t * t - 2]): F('Wurzelgleichung: quadratische Gleichung falsch', t)
    if (len(w['K']) == 0) != (D < 0): F('Wurzelgleichung: Zahl der Kandidaten', t)

# 3 Bruchgleichung 2x/(x - 1) = 3 + t/(x - 1): exaktes Einsetzen auf dem Gitter aller Viertel
gitter = [Fr(i, 4) for i in range(-80, 81)]
for b in d['bruchLin']:
    t = B(b['t']); soll = [x for x in gitter if x != 1 and 2 * x / (x - 1) == 3 + t / (x - 1)]
    if [B(x) for x in b['L']] != soll: F('Bruchgleichung (linear): Lösungsmenge falsch', 't=%s: %s statt %s' % (b['t'], b['L'], soll))
    if b['ok'] != (B(b['x']) != 1) or 2 * B(b['x']) != 3 * (B(b['x']) - 1) + t: F('Bruchgleichung (linear): Kandidat falsch', b['t'])
# 4 Bruchgleichung k/(x - 2) = x - 1: Vieta und Scheitelwert statt Lösungsformel
for b in d['bruchQuad']:
    k = b['k']; xs = [q['x'] for q in b['K']]
    scheitel = (1.5 - 1) * (1.5 - 2) - k                         # kleinster Wert von (x − 1)(x − 2) − k
    n = 2 if scheitel < 0 else 1 if scheitel == 0 else 0
    if len(xs) != n: F('Bruchgleichung (quadratisch): Zahl der Kandidaten', 'k=%s' % k)
    if n == 2 and (not nah(xs[0] + xs[1], 3) or not nah(xs[0] * xs[1], 2 - k) or not xs[0] < xs[1]): F('Bruchgleichung (quadratisch): Vieta verletzt', 'k=%s %s' % (k, xs))
    if n == 1 and not nah(xs[0], 1.5): F('Bruchgleichung (quadratisch): doppelte Lösung falsch', k)
    soll = [x for x in xs if x != 2]
    for x in soll:
        if not nah(k / (x - 2), x - 1, 1e-7): F('Bruchgleichung (quadratisch): Lösung erfüllt die Gleichung nicht', 'k=%s x=%s' % (k, x))
    if b['L'] != soll or any(q['ok'] != (q['x'] != 2) for q in b['K']): F('Bruchgleichung (quadratisch): Lösungsmenge falsch', k)
    if (2 in xs) != (k == 0): F('Bruchgleichung (quadratisch): Scheinlösung nur bei k = 0', k)
    if [B(c) for c in b['c']] != [1, -3, 2 - B(k)]: F('Bruchgleichung (quadratisch): Gleichung falsch', k)

# 5 Exponentenvergleich exakt
for e in d['expvgl']:
    a, m, x = B(e['a']), e['m'], B(e['x'])
    if (2 * x - 1).denominator != 1 or a ** int(2 * x - 1) != a ** m: F('Exponentenvergleich: Lösung falsch', e)
    t = re.fullmatch(r'\\tfrac\{1\}\{(\d+)\}|(\d+)', e['tex'])
    wert = None if not t else Fr(1, int(t.group(1))) if t.group(1) else Fr(int(t.group(2)))
    if wert != a ** m: F('Exponentenvergleich: rechte Seite falsch geschrieben', e)
    if not e['y'][0] < a ** m < e['y'][1]: F('Exponentenvergleich: Wert ausserhalb der Achse', e)
# 6 a^x = b durch Potenzieren
if d['bas6'] != [[3, '3'], [2, '2'], [0.5, '0.5']]: F('Thema 6: Basen passen nicht zu den Knöpfen (Basis 3, Basis 2, Basis 0.5)', d['bas6'])
for e in d['expgl']:
    if (e['x'] is None) != (e['b'] <= 0): F('a^x = b: Lösbarkeit falsch', e)
    elif e['x'] is not None and (not nah(e['a'] ** e['x'], e['b'], 1e-9) or abs(e['x']) > 4): F('a^x = b: Lösung falsch oder ausserhalb der Achse', e)
# 7 Substitution: Einsetzen in die ursprüngliche Gleichung
for e in d['expsub']:
    q = e['q']; f = lambda x: 2 ** (2 * x) - (4 + q) * 2 ** x + 4 * q
    soll = sorted(set(math.log2(u) for u in (4, q) if u > 0))
    if not gleich(e['X'], soll) or any(abs(f(x)) > 1e-9 for x in e['X']): F('Substitution: Lösungen falsch', 'q=%s: %s statt %s' % (q, e['X'], soll))
    if sorted(set([4, q])) != e['U']: F('Substitution: u-Werte falsch', e)
    m = re.fullmatch(r'2\^\{2x\}(?: ([+-]) (?:(\d+) \\cdot )?2\^x)?(?: ([+-]) (\d+))? = 0', e['gl'])
    if not m: F('Substitution: Gleichungstext nicht lesbar', e['gl'])
    else:
        p = 0 if not m.group(1) else (1 if m.group(1) == '+' else -1) * int(m.group(2) or 1)
        c = 0 if not m.group(3) else (1 if m.group(3) == '+' else -1) * int(m.group(4))
        if [1, p, c] != [1, -(4 + q), 4 * q] or e['c'] != [1, -(4 + q), 4 * q]: F('Substitution: Gleichungstext falsch', '%s: %s' % (q, e['gl']))
# 8 Logarithmusgleichung: linke Seite in D streng wachsend
for g in d['log']:
    t = g['t']; gr = max(0, t); h = lambda x: math.log2(x) + math.log2(x - t) - 3
    soll = halbieren(h, gr + 1e-12, 100)
    if g['g'] != gr or len(g['L']) != 1 or not nah(g['L'][0], soll, 1e-7): F('Logarithmusgleichung: Lösung falsch', 't=%s: %s statt %s' % (t, g['L'], soll))
    for k in g['K']:
        if abs(k['x'] * (k['x'] - t) - 8) > 1e-7: F('Logarithmusgleichung: Kandidat falsch', t)
        if k['ok'] != (k['x'] > gr): F('Logarithmusgleichung: D falsch geprüft', t)
    if len(g['K']) != 2 or sum(1 for k in g['K'] if not k['ok']) != 1: F('Logarithmusgleichung: genau eine Scheinlösung erwartet', t)

# Ungleichungen: Intervalle Punkt für Punkt gegen die direkt ausgewertete Ungleichung
REL = {'<': lambda v: v < 0, '<=': lambda v: v <= 0, '>': lambda v: v > 0, '>=': lambda v: v >= 0}
raster = [Fr(i, 16) for i in range(-16 * 14, 16 * 14 + 1)]
def drin(I, x):
    for q in I:
        a, b = q['a'], q['b']
        if (a is None or x > a or (q['za'] and x == a)) and (b is None or x < b or (q['zb'] and x == b)): return True
    return False
def pruef(I, f, rel, wo, luecke=None):   # f: Bruch → Bruch, exakt; Grenzen, die keine Sechzehntel sind, werden ausgespart
    grenzen = [g for q in I for g in (q['a'], q['b']) if g is not None]
    for i, q in enumerate(I):
        a, b = q['a'], q['b']
        if a is not None and b is not None and (a > b or (a == b and not (q['za'] and q['zb']))): F('Intervall verkehrt', wo)
        if i and (I[i-1]['b'] is None or a is None or I[i-1]['b'] > a or (I[i-1]['b'] == a and (I[i-1]['zb'] or q['za']))): F('Intervalle nicht getrennt oder nicht geordnet', wo)
        if (a is None and q['za']) or (b is None and q['zb']): F('Unendlich als abgeschlossene Grenze', wo)
    for x in raster:
        if any(abs(float(x) - g) < 1e-6 and Fr(g).limit_denominator(16) != Fr(str(g)).limit_denominator(10**9) for g in grenzen): continue
        if any(abs(float(x) - g) < 1e-6 and abs(g * 16 - round(g * 16)) > 1e-9 for g in grenzen): continue
        soll = False if luecke is not None and x == luecke else REL[rel](f(x))
        if drin(I, float(x)) != soll: F('Ungleichung: Lösungsmenge falsch', wo + ' an der Stelle %s' % float(x)); return
def lies_iv(tex):   # Schreibweise ]a; b[ zurücklesen
    if tex == '\\{\\,\\}': return []
    if tex == '\\mathbb{R}': return [dict(a=None, b=None, za=False, zb=False)]
    out = []
    for teil in tex.split('\\;\\cup\\;'):
        m = re.fullmatch(r'\\\{(-?[\d.]+)\\\}', teil)
        if m: out.append(dict(a=float(m.group(1)), b=float(m.group(1)), za=True, zb=True)); continue
        m = re.fullmatch(r'([\[\]])\{?(-?[\d.]+|-\\infty)\}?;\\, \{?(-?[\d.]+|\\infty)\}?([\[\]])', teil)
        if not m: return None
        out.append(dict(a=None if 'infty' in m.group(2) else float(m.group(2)), b=None if 'infty' in m.group(3) else float(m.group(3)), za=m.group(1) == '[', zb=m.group(4) == ']'))
    return out
def pruef_tex(o, wo):
    L = lies_iv(o['tex'])
    if L is None or len(L) != len(o['I']): F('Intervallschreibweise nicht lesbar oder andere Anzahl', wo + ': ' + o['tex']); return
    for p, q in zip(L, o['I']):
        for k in ('a', 'b'):
            if (p[k] is None) != (q[k] is None) or (p[k] is not None and abs(p[k] - q[k]) > 0.005 + 1e-9): F('Intervallschreibweise: Grenze falsch', wo + ': ' + o['tex'])
        if p['za'] != q['za'] or p['zb'] != q['zb']: F('Intervallschreibweise: Klammer falsch', wo + ': ' + o['tex'])
    rund = all(abs(q[k] * 100 - round(q[k] * 100)) < 1e-7 for q in o['I'] for k in ('a', 'b') if q[k] is not None)
    if o['L'].startswith('L =') != rund: F('Intervallschreibweise: = oder ≈ falsch', wo + ': ' + o['L'])

# 9 Betrag
for b in d['betrag']:
    c, r = B(b['c']), B(b['r']); wo = 'Betrag c=%s r=%s' % (b['c'], b['r'])
    soll = [x for x in raster if abs(x - c) == r]
    if [B(x) for x in b['L']] != soll: F('Betragsgleichung: Lösungen falsch', wo)
    pruef(b['le']['I'], lambda x: abs(x - c) - r, '<=', wo + ' ≤'); pruef_tex(b['le'], wo + ' ≤')
    pruef(b['gt']['I'], lambda x: abs(x - c) - r, '>', wo + ' >'); pruef_tex(b['gt'], wo + ' >')
# 10 Polynomgleichung x^3 = k x: Vorzeichenwechsel von x^3 − k x auf einem feinen Gitter (alle Nullstellen sind einfach oder x = 0 dreifach)
for p in d['poly']:
    k = p['k']; f = lambda x: x ** 3 - k * x; soll = []
    xs = [-4 + i * 0.0007 for i in range(int(8 / 0.0007) + 1)]
    for a, b in zip(xs, xs[1:]):
        if f(a) == 0 or f(a) * f(b) < 0: soll.append(halbieren(f, a, b) if f(a) != 0 else a)
    if not gleich(p['L'], soll, 1e-6) or 0 not in p['L']: F('Polynomgleichung: Lösungen falsch', 'k=%s: %s statt %s' % (k, p['L'], soll))
# 11 linear
for u in d['lin']:
    k, c = B(u['k']), B(u['c']); wo = 'linear %s·x %s %s' % (u['k'], u['rel'], u['c'])
    pruef(u['I'], lambda x: k * x - c, u['rel'], wo); pruef_tex(u, wo)
if dict(d['dreh']) != {'<': '>', '<=': '>=', '>': '<', '>=': '<='}: F('Zeichen drehen falsch', d['dreh'])
# 12 quadratisch
for u in d['quad']:
    p, q = B(u['p']), B(u['q']); wo = 'quadratisch x² + %s x + %s %s 0' % (u['p'], u['q'], u['rel'])
    pruef(u['I'], lambda x: x * x + p * x + q, u['rel'], wo); pruef_tex(u, wo)
    sv_ = q - p * p / 4                                          # Scheitelwert
    if len(u['N']) != (2 if sv_ < 0 else 1 if sv_ == 0 else 0): F('quadratisch: Zahl der Nullstellen', wo)
    if any(abs(x * x + float(p) * x + float(q)) > 1e-9 for x in u['N']): F('quadratisch: Nullstelle falsch', wo)
# 13 Produkt und Vorzeichentabelle
vz = lambda v: (v > 0) - (v < 0)
for u in d['prod']:
    R = [B(r) for r in u['R']]; wo = 'Produkt %s' % u['R']
    if [B(n) for n in u['N']] != sorted(set(R)): F('Vorzeichentabelle: Nullstellen falsch', wo)
    M = [B(m) for m in u['M']]; N = sorted(set(R))
    if len(M) != len(N) + 1 or any(not (i == 0 or N[i-1] < m) or not (i == len(N) or m < N[i]) for i, m in enumerate(M)): F('Vorzeichentabelle: Teststelle nicht im Abschnitt', wo)
    for i, r in enumerate(R):
        if u['fak'][i] != [vz(m - r) for m in M]: F('Vorzeichentabelle: Zeile eines Faktors falsch', wo)
    if u['prod'] != [vz((m - R[0]) * (m - R[1]) * (m - R[2])) for m in M]: F('Vorzeichentabelle: Zeile des Produkts falsch', wo)
    fakt = re.findall(r'\(x ([+-]) ([\d.]+)\)|(x)', u['lf'])
    gelesen = sorted(Fr(0) if f[2] else (B(f[1]) if f[0] == '-' else -B(f[1])) for f in fakt)
    if gelesen != sorted(R): F('Produktform als Text falsch', wo + ': ' + u['lf'])
    for o in u['rel']:
        pruef(o['I'], lambda x: (x - R[0]) * (x - R[1]) * (x - R[2]), o['rel'], wo + ' ' + o['rel']); pruef_tex(o, wo + ' ' + o['rel'])
# 14 Bruchungleichung 3/(x − 2) rel c
for u in d['bruchungl']:
    c = B(u['c']); wo = 'Bruchungleichung 3/(x − 2) %s %s' % (u['rel'], u['c'])
    pruef(u['I'], lambda x: 3 / (x - 2) - c, u['rel'], wo, luecke=Fr(2)); pruef_tex(u, wo)
    if [B(a) for a in u['zn']] != [-c, 3 + 2 * c]: F('Bruchungleichung: Zähler falsch', wo)
    if (u['x0'] is None) != (c == 0) or (c != 0 and (-c * B(u['x0']) + 3 + 2 * c != 0)): F('Bruchungleichung: Nullstelle des Zählers falsch', wo)
    if drin(u['I'], 2.0): F('Bruchungleichung: Polstelle in der Lösungsmenge', wo)
    if u['x0'] is not None and not -5 <= u['x0'] <= 9: F('Bruchungleichung: Nullstelle ausserhalb der Achse', wo)

# Feste Zahlen in Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def qroots(a, b, c):   # ganzzahlige Lösungen von a x² + b x + c = 0 durch Probieren
    return [x for x in range(-50, 51) if a * x * x + b * x + c == 0]
g = lambda x: ('%g' % x)
# 1
if round(81 ** 0.25, 9) != 3 or (-4) ** 3 != -64: F('Lösung 1', '')
steht('\\\\(x^4 = 81\\\\): zwei Lösungen, \\\\(x = \\\\pm 3\\\\). \\\\(x^3 = -64\\\\): eine Lösung, \\\\(x = -4\\\\)', 'Lösung 1')
# 2  sqrt(2x + 3) = x
k2 = sorted(qroots(1, -2, -3), reverse=True); ok2 = [x for x in k2 if math.sqrt(2 * x + 3) == x]
steht('also \\\\(x^2 - 2x - 3 = 0\\\\) mit \\\\(x = %d\\\\) oder \\\\(x = %d\\\\). Probe: \\\\(\\\\sqrt{%d} = %d\\\\) passt, \\\\(\\\\sqrt{%d} = %d \\\\neq %d\\\\). \\\\(L = \\\\{%d\\\\}\\\\)'
      % (k2[0], k2[1], 2 * k2[0] + 3, k2[0], 2 * k2[1] + 3, math.isqrt(2 * k2[1] + 3), k2[1], ok2[0]), 'Lösung 2')
if len(ok2) != 1: F('Lösung 2: nicht genau eine Lösung', ok2)
# 3
x3 = [x for x in gitter if x + 4 == 2 * (x - 3) + 7]; l3 = [x for x in gitter if x != 3 and (x + 4) / (x - 3) == 2 + 7 / (x - 3)]
y3 = [x for x in gitter if x not in (-2, 0) and 5 / (x + 2) == 3 / x]
if x3 != [3] or l3 != [] or y3 != [3]: F('Lösung 3', (x3, l3, y3))
steht('gibt \\\\(x = 3 \\\\notin D\\\\), also \\\\(L = \\\\{\\\\,\\\\}\\\\)', 'Lösung 3'); steht('\\\\(5x = 3\\\\,(x + 2)\\\\) gibt \\\\(x = 3\\\\), \\\\(L = \\\\{3\\\\}\\\\)', 'Lösung 3')
# 4
a4 = [x for x in gitter if x != 1 and 6 / (x - 1) == x + 4]; b4 = [x for x in gitter if x != 3 and x * x / (x - 3) == 9 / (x - 3)]
if a4 != [-5, 2] or b4 != [-3] or qroots(1, 3, -10) != [-5, 2]: F('Lösung 4', (a4, b4))
steht('\\\\(x^2 + 3x - 10 = 0\\\\), \\\\(L = \\\\{-5;\\\\, 2\\\\}\\\\)', 'Lösung 4'); steht('aber \\\\(3 \\\\notin D\\\\): \\\\(L = \\\\{-3\\\\}\\\\)', 'Lösung 4')
# 5
if 3 ** (2 * 1 + 1) != 27 or 4 ** 2.5 != 32 or 2 ** 5 != 32: F('Lösung 5', '')
steht('also \\\\(2x + 1 = 3\\\\) und \\\\(x = 1\\\\)', 'Lösung 5'); steht('also \\\\(2x = 5\\\\) und \\\\(x = 2.5\\\\)', 'Lösung 5')
# 6
x6a = halbieren(lambda x: 5 ** x - 60, 0, 10); x6b = halbieren(lambda x: 1.04 ** x - 2, 0, 100)
steht('\\\\approx %.2f\\\\) und \\\\(x = \\\\dfrac{\\\\ln 2}{\\\\ln 1.04} \\\\approx %.2f\\\\)' % (x6a, x6b), 'Lösung 6')
# 7
u7 = qroots(1, -12, 27); v7 = qroots(1, -1, -6)
x7 = [x for x in gitter if 9 ** x - 12 * 3 ** x + 27 == 0]
if u7 != [3, 9] or [float(x) for x in x7] != [1, 2] or v7 != [-2, 3]: F('Lösung 7', (u7, x7, v7))
x7b = halbieren(lambda x: 4 ** x - 2 ** x - 6, 0, 5)
steht('\\\\(u = 3\\\\) oder \\\\(u = 9\\\\), also \\\\(L = \\\\{1;\\\\, 2\\\\}\\\\)', 'Lösung 7'); steht('\\\\(u = 3\\\\) oder \\\\(u = -2\\\\) (fällt weg), also \\\\(x = \\\\log_2 3 \\\\approx %.2f\\\\)' % x7b, 'Lösung 7')
# 8
k8 = qroots(1, -4, -21); l8 = [x for x in k8 if x > 6]
if k8 != [-3, 7] or l8 != [7] or not nah(math.log(9, 3) + math.log(1, 3), 2) or (7 + 2) * (7 - 6) != 9: F('Lösung 8', k8)
steht('\\\\(x^2 - 4x - 21 = 0\\\\): \\\\(x = 7\\\\) oder \\\\(x = -3 \\\\notin D\\\\). \\\\(L = \\\\{7\\\\}\\\\)', 'Lösung 8'); steht('\\\\(D = \\\\;]6;\\\\, \\\\infty[\\\\)', 'Lösung 8')
# 9
a9 = [x for x in raster if abs(x - 4) == 6]; b9 = [x for x in raster if abs(2 * x + 3) == 5]; c9 = [x for x in raster if abs(x + 1) <= 2]
if a9 != [-2, 10] or b9 != [-4, 1] or (c9[0], c9[-1]) != (-3, 1): F('Lösung 9', (a9, b9))
steht('\\\\(L = \\\\{-2;\\\\, 10\\\\}\\\\). \\\\(2x + 3 = \\\\pm 5\\\\): \\\\(L = \\\\{-4;\\\\, 1\\\\}\\\\). Abstand von \\\\(-1\\\\) höchstens \\\\(2\\\\): \\\\(L = [{-3};\\\\, 1]\\\\)', 'Lösung 9')
# 10
f10 = lambda x: (x - 5) * (2 * x + 3) * (x * x - 7) * (x * x + 2)
if any(abs(f10(x)) > 1e-9 for x in (-math.sqrt(7), -1.5, math.sqrt(7), 5)) or [x for x in raster if x ** 3 == 5 * x ** 2] != [0, 5]: F('Lösung 10', '')
n10 = sum(1 for a, b in zip([i / 1000 - 9.0005 for i in range(18001)], [i / 1000 - 8.9995 for i in range(18001)]) if f10(a) * f10(b) < 0)
if n10 != 4: F('Lösung 10: nicht vier Lösungen', n10)
steht('\\\\(L = \\\\{-\\\\sqrt{7};\\\\, -1.5;\\\\, \\\\sqrt{7};\\\\, 5\\\\}\\\\)', 'Lösung 10'); steht('also \\\\(L = \\\\{0;\\\\, 5\\\\}\\\\)', 'Lösung 10')
# 11
a11 = [x for x in raster if 7 - 3 * x <= 1]; b11 = [x for x in raster if 4 * x - 5 > 6 * x + 3]
if a11[0] != 2 or a11[-1] != raster[-1] or b11[0] != raster[0] or b11[-1] != -4 - Fr(1, 16): F('Lösung 11', '')
steht('\\\\(x \\\\geq 2\\\\), \\\\(L = [2;\\\\, \\\\infty[\\\\)', 'Lösung 11'); steht('also \\\\(x \\\\lt -4\\\\), \\\\(L = \\\\;]{-\\\\infty};\\\\, {-4}[\\\\)', 'Lösung 11')
# 12
a12 = [x for x in raster if x * x - x - 6 <= 0]; b12 = [x for x in raster if not x * x + 4 * x + 5 > 0]
if (a12[0], a12[-1]) != (-2, 3) or len(a12) != 5 * 16 + 1 or b12 or 4 * 4 - 4 * 5 != -4: F('Lösung 12', '')
steht('\\\\(L = [{-2};\\\\, 3]\\\\)', 'Lösung 12'); steht('(Diskriminante \\\\(-4\\\\))', 'Lösung 12')
# 13
if any(((x + 4) * (x - 1) * (x - 2) <= 0) != (x <= -4 or 1 <= x <= 2) for x in raster): F('Lösung 13', '')
steht('\\\\(L = \\\\;]{-\\\\infty};\\\\, {-4}]\\\\;\\\\cup\\\\;[1;\\\\, 2]\\\\)', 'Lösung 13')
# 14
if any(x != 3 and ((x + 1) / (x - 3) >= 0) != (x <= -1 or x > 3) for x in raster): F('Lösung 14 a', '')
if any(x != -1 and (4 / (x + 1) < 2) != (x < -1 or x > 1) for x in raster): F('Lösung 14 b', '')
if any(x != -1 and 4 / (x + 1) - 2 != (2 - 2 * x) / (x + 1) for x in raster): F('Lösung 14 b: Umformung', '')
steht('\\\\(L = \\\\;]{-\\\\infty};\\\\, {-1}]\\\\;\\\\cup\\\\;]3;\\\\, \\\\infty[\\\\)', 'Lösung 14'); steht('\\\\(L = \\\\;]{-\\\\infty};\\\\, {-1}[\\\\;\\\\cup\\\\;]1;\\\\, \\\\infty[\\\\)', 'Lösung 14')
# Feste Beispiele im Folientext
steht('\\\\(2^x + 2 = 10\\\\) zuerst umformen zu \\\\(2^x = %d\\\\)' % (10 - 2), 'Folie 5')
steht('Das Argument muss \\\\(2^3 = %d\\\\) sein' % 2 ** 3, 'Folie 8')
steht('\\\\(x^2 \\\\lt 4\\\\) heisst nicht \\\\(x \\\\lt \\\\pm 2\\\\), sondern \\\\(-2 \\\\lt x \\\\lt 2\\\\)', 'Folie 12')
if any((x * x < 4) != (-2 < x < 2) for x in raster): F('Folie 12', '')
steht('Die Rechnung liefert \\\\(x = 1\\\\) und \\\\(x = 2\\\\)', 'Folie 4')
if qroots(1, -3, 2) != [1, 2]: F('Folie 4', '')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
const nUngl = d.betrag.length * 2 + d.lin.length + d.quad.length + d.prod.length * 4 + d.bruchungl.length;
console.log(`Gleichungstypen: ${d.potenz.length} Potenz-, ${d.wurzel.length} Wurzel-, ${d.bruchLin.length + d.bruchQuad.length} Bruch-, ` +
  `${d.expvgl.length + d.expgl.length + d.expsub.length} Exponential-, ${d.log.length} Logarithmus-, ${d.betrag.length} Betrags-, ${d.poly.length} Polynomgleichungen, ` +
  `${nUngl} Ungleichungen, ${d.prod.length} Vorzeichentabellen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
