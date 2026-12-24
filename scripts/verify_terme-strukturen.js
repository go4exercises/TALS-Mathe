#!/usr/bin/env node
// Selbsttest der Präsentation «Terme und ihre Struktur» (praesentationen/terme-strukturen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_terme-strukturen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen):
//   - Termauswerter (parse, wert): Derselbe Text wird von Pythons eigenem Parser gelesen und mit Fraction ausgewertet,
//     für jede Belegung eines Gitters; «nicht definiert» muss genau dort stehen, wo Python durch null teilt.
//   - Termname (letzte Operation): aus Pythons Syntaxbaum (ast) abgelesen. Blätter des Termbaums: gezählt am Syntaxbaum.
//   - TeX-Ausgabe (tex): Der TeX-Text wird von einem eigenen kleinen Leser in python3 zurückgelesen (Bruch, Malpunkt,
//     Nebeneinanderstellen, Hochzahl, Klammern) und muss für jede Belegung denselben Wert geben wie der Term. Das prüft die Klammern.
//   - Rechenkette (setze, reduziere, kette): Jede Zeile hat denselben Wert, die letzte ist die Zahl.
//   - Jede gezeigte Umformung ist wertgleich (Faktorisieren, Kürzen, Addieren, Teilterme, Zusammenfassen), jede als falsch
//     gezeigte ist es nicht (Summanden kürzen, Zähler plus Zähler, 8x³, a² + b², Wurzel aus der Summe).
//   - Hauptnenner aus den Faktoren: Vielfachheiten mit Counter; Produkt der Faktoren = Nenner.
//   - Flächenmodell und binomische Formeln: alle Reglerwerte.
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'terme-strukturen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, Q, qTeX, qTxt, qGleich, parse, wert, ART, termname, variablen, tex, setze, reduziere, kette, baum, teil, faerbe, ersetze,
  zusammen, gWert, gliedTeX, gliedTxt, summeTeX, flaechen, binom, R8, regel, hauptnenner, spalten, T1, T2, N2, G3, T6, T7, T9, summe9, T10 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const q2 = w => w ? [w.n, w.d] : null;
const d = {};

// Alle Terme der Folien, dazu Prüfterme für Klammern, Vorzeichen und Hierarchie
const texte = new Set([...K.T1.flat(), ...K.T2, ...K.N2,
  ...K.T6.flatMap(e => [e.s, e.p]), ...K.T7.flatMap(e => [e.l, e.r].filter(Boolean)),
  ...K.T9.flatMap(e => [K.summe9(e), e.hn, e.e, e.r, e.f, ...e.n, ...e.z, ...e.N.flat()]),
  ...K.T10.flatMap(e => [...e.weg, ...Object.values(e.sub)]),
  'a - (b - c)', 'a - (b + c)', 'a - b - c', 'a - b + c', 'a/(b/c)', 'a/b/c', 'a/b*c', 'a*(b/c)', '(a*b)^2', 'a*b^2', '(a/b)^2', '(a^2)^3', 'a^2^3', '-a^2', '(-a)^2', '-(a + b)', 'a*-b', 'a + -b', 'a - -b',
  '2*3*x', 'x*2', '(x + 1)*x', 'x*(x + 1)', '(x + 1)*(x - 1)', '2*(x + 1)^3', '(a + b)/c - 1', '(x - 1)*(x + 1) + 4', '3*x^2 - 2*x + 1', '(x + 1)/(x - 1) + x/(x + 2)', '((x + 1)/x)^2', '1/2 + 1/x',
  '2^3*x', 'x^2*y', 'a*b*c', '(a + b)*(c + d)', 'a*(c + d)', '(a - b)^2', '(a + b)^2', '-3^2*x', '5 - 3*x^2', '(5 - 3*x)^2', '(1/3 + 1/x)/(1/(3*x))', '(3*x - 1)^2 - 16', '(3*x - 5)*(3*x + 3)']);
const WERTE = [-4, -3, -2, -1, 0, 1, 2, 3, 5, 6];
const belegungen = V => { let L = [{}]; for (const v of V) L = L.flatMap(e => (V.length > 2 ? [-2, 0, 1, 3] : V.length > 1 ? [-3, -2, 0, 1, 2, 4] : WERTE).map(w => ({ ...e, [v]: w }))); return L; };
d.terme = [...texte].map(s => {
  const t = K.parse(s), V = K.variablen(t), B = K.baum(t), tx = K.tex(t);
  kaputt(tx, 'tex ' + s);
  const bel = belegungen(V).map(e => {
    const env = Object.fromEntries(Object.entries(e).map(([v, w]) => [v, K.Q(w)])), w = K.wert(t, env), Kt = K.kette(t, env);
    const ketteTex = Kt.map(q => K.tex(q)); ketteTex.forEach(x => kaputt(x, 'kette ' + s));
    return { e, w: q2(w), kette: ketteTex, fertig: !Kt[Kt.length - 1].k, letzt: Kt[Kt.length - 1].k ? null : q2(Kt[Kt.length - 1].q) };
  });
  return { s, V, name: K.termname(t), tex: tx, bunt: K.tex(t, { x: 'ca', a: 'ca', b: 'cb', c: 'ch' }), blaetter: B.breite, hoehe: B.hoehe, knoten: B.kn.length, bel };
});
// 3 Gleichartige Glieder
d.g3 = { G: K.G3, Z: K.zusammen(K.G3), tex: K.summeTeX(K.G3), texZ: K.summeTeX(K.zusammen(K.G3)), bunt: K.summeTeX(K.G3, { 2: 'ca', 1: 'cb', 0: 'ch' }),
  txt: K.G3.map(K.gliedTxt), werte: bereich(1.5, 3, 0.1).map(x => [x, K.gWert(K.G3, x), K.gWert(K.zusammen(K.G3), x)]),
  mehr: [[[1, 1], [-1, 1], [3, 0]], [[-1, 2], [4, 2], [-3, 0], [2, 1], [-5, 1]], [[2, 3], [1, 0], [-2, 3]]].map(G => ({ G, Z: K.zusammen(G), tex: K.summeTeX(G), texZ: K.summeTeX(K.zusammen(G)) || '0' })) };
// 4, 5 Flächen: alle Reglerwerte
d.fl = []; for (const a of bereich(1, 4, 0.5)) for (const b of bereich(1, 4, 0.5)) for (const c of bereich(1, 5, 1)) for (const dd of bereich(1, 5, 0.5)) d.fl.push([a, b, c, dd, K.flaechen(a, b, c, dd), K.flaechen(a, 0, c, dd)]);
d.bin = []; for (const v of [0, 1, 2]) for (const a of bereich(3, 5, 0.5)) for (const b of bereich(1, 2.5, 0.5)) d.bin.push([v, a, b, K.binom(v, a, b)]);
// 6, 7 Markierte Teilterme
d.t7 = K.T7.map(e => ({ ...e, teile: (e.gruen || e.rot || []).map(p => K.tex(K.teil(K.parse(e.l), p))), eltern: (e.gruen || e.rot || []).map(p => { const q = p.split('.').slice(0, -1).join('.'); return K.teil(K.parse(e.l), q).o; }),
  bunt: K.tex(K.faerbe(K.parse(e.l), e.gruen || e.rot || [], e.gruen ? 'ch' : 'cr')) }));
d.t6 = K.T6; d.t9 = K.T9.map(e => ({ ...e, summe: K.summe9(e), HN: K.hauptnenner(e.N), sp: e.N.map(L => K.spalten(L, K.hauptnenner(e.N))) }));
d.hn = [[['2', '3', 'x'], ['2', '2', 'x', 'x']], [['x'], ['x']], [['a', 'a', 'b'], ['b', 'b', 'c']], [['2'], ['3'], ['2', '2', '3']]].map(N => ({ N, HN: K.hauptnenner(N), sp: N.map(L => K.spalten(L, K.hauptnenner(N))) }));
// 8 Regeln: alle Reglerwerte
d.r8 = []; for (let i = 0; i < 4; i++) for (let a = 0; a <= 5; a++) for (let b = 0; b <= 5; b++) d.r8.push([i, a, b, K.regel(i, a, b), K.R8[i].ok]);
// 10 Teilterme
d.t10 = K.T10.map(e => { const voll = K.ersetze(K.parse(e.B), e.sub), P = e.P ? K.ersetze(K.parse(e.P), e.sub) : null;
  return { ...e, P: e.P || null, voll: K.tex(voll), Ptex: P && K.tex(P), namen: K.baum(voll).kn.filter(n => n.t.u).map(n => n.t.u),
    werte: [1, 2, 3, 4, 5, 6].map(x => [x, q2(K.wert(voll, { x: K.Q(x) })), P && q2(K.wert(P, { x: K.Q(x) }))]) }; });
d.q = [[6, -4], [0, 5], [-9, 3], [7, 1], [-1, -2]].map(([n, dd]) => ({ n, d: dd, q: q2(K.Q(n, dd)), tex: K.qTeX(K.Q(n, dd)), txt: K.qTxt(K.Q(n, dd)) }));
d.html = html;

// Anker der Rücklinks, Länge von AUF, LOE und STOFF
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
import json, math, re, sys, ast
from fractions import Fraction as Fr
from collections import Counter
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:160]])

# Weg 1: Pythons Parser. Zahlen werden zu Brüchen, ^ zu **.
def pyterm(s): return re.sub(r'(\d+)', r'Fr(\1)', s.replace('^', '**'))
def aus(s, env):
    try: v = eval(pyterm(s), {'Fr': Fr}, {k: Fr(w) for k, w in env.items()})
    except ZeroDivisionError: return None
    return v if isinstance(v, Fr) else Fr(v)
NAME = {ast.Add: 'Summe', ast.Sub: 'Differenz', ast.Mult: 'Produkt', ast.Div: 'Quotient', ast.Pow: 'Potenz'}
def name(s):
    n = ast.parse(s.replace('^', '**'), mode='eval').body
    if isinstance(n, ast.BinOp): return NAME[type(n.op)]
    if isinstance(n, ast.UnaryOp): return 'Gegenzahl'
    return 'Zahl' if isinstance(n, ast.Constant) else 'Variable'
def blaetter(s): return sum(isinstance(n, (ast.Name, ast.Constant)) for n in ast.walk(ast.parse(s.replace('^', '**'), mode='eval')))

# Weg 2: TeX zurücklesen. Farbmakros werden als Text entfernt (sie dürfen keine Klammer ersetzen).
def ohne_farbe(t):
    while True:
        m = re.search(r'\\c[abhcr]\{', t)
        if not m: return t
        i = m.end(); tiefe = 1
        while tiefe: tiefe += {'{': 1, '}': -1}.get(t[i], 0); i += 1
        t = t[:m.start()] + t[m.end():i - 1] + t[i:]
def lies_tex(t, env):
    t = ohne_farbe(t).replace('\\left', '').replace('\\right', '').replace('\\dfrac', '\\frac')
    tok = re.findall(r'\\frac|\\cdot|\d+|[a-z]|[-+(){}^]', t)
    if ''.join(tok) != t.replace(' ', ''): raise ValueError('unbekanntes Zeichen in ' + t)
    pos = [0]
    def sieh(): return tok[pos[0]] if pos[0] < len(tok) else None
    def nimm(x=None):
        v = sieh()
        if x is not None and v != x: raise ValueError('erwartet %s, gefunden %s in %s' % (x, v, t))
        pos[0] += 1; return v
    def summe():
        v = produkt()
        while sieh() in ('+', '-'):
            if nimm() == '+': v = v + produkt()
            else: v = v - produkt()
        return v
    def produkt():
        v = vorz()
        while True:
            s = sieh()
            if s == '\\cdot': nimm(); v = v * vorz()
            elif s is not None and (s.isdigit() or s.isalpha() or s in ('(', '\\frac')): v = v * potenz()
            else: return v
    def vorz():
        if sieh() == '-': nimm(); return -vorz()
        return potenz()
    def potenz():
        b = atom()
        if sieh() == '^':
            nimm(); nimm('{'); e = summe(); nimm('}')
            if e.denominator != 1 or e < 0: raise ZeroDivisionError
            if e == 0 and b == 0: raise ZeroDivisionError
            return b ** int(e)
        return b
    def atom():
        s = nimm()
        if s is None: raise ValueError('Term endet zu früh: ' + t)
        if s.isdigit(): return Fr(int(s))
        if s.isalpha(): return Fr(env[s])
        if s == '(': v = summe(); nimm(')'); return v
        if s == '\\frac':
            nimm('{'); a = summe(); nimm('}'); nimm('{'); b = summe(); nimm('}')
            return a / b
        raise ValueError('unerwartet %s in %s' % (s, t))
    try:
        v = summe()
    except ZeroDivisionError: return None
    if pos[0] != len(tok): raise ValueError('Rest in ' + t)
    return v
def q(w): return None if w is None else Fr(w[0], w[1])

# Brüche kürzen und schreiben
for e in d['q']:
    f = Fr(e['n'], e['d'])
    if q(e['q']) != f or e['q'][1] <= 0 or math.gcd(e['q'][0], e['q'][1]) != 1: F('Q: Bruch nicht gekürzt', e)
    if lies_tex(e['tex'], {}) != f: F('qTeX falsch', e)
    if Fr(e['txt'].replace('−', '-')) != f: F('qTxt falsch', e)

# Termauswerter, Termname, TeX, Rechenkette
n_bel = 0
for t in d['terme']:
    s = t['s']
    if name(s) != t['name']: F('Termname falsch', '%s: %s statt %s' % (s, t['name'], name(s)))
    if blaetter(s) != t['blaetter']: F('Termbaum: Anzahl Blätter', s)
    if sorted(set(re.findall(r'[a-z]', s))) != t['V']: F('Variablen falsch', s)
    if '\\cdot \\cdot' in t['tex'] or '()' in t['tex']: F('TeX unsauber', t['tex'])
    for b in t['bel']:
        n_bel += 1; soll = aus(s, b['e']); wo = '%s mit %s' % (s, b['e'])
        if q(b['w']) != soll: F('wert falsch', wo + ': %s statt %s' % (b['w'], soll)); continue
        try:
            for tx in (t['tex'], t['bunt']):
                if lies_tex(tx, b['e']) != soll: F('tex: Text hat einen anderen Wert als der Term', wo + ': ' + tx)
            for i, tx in enumerate(b['kette']):
                if lies_tex(tx, {}) != soll and not (soll is None): F('Rechenkette: Zeile mit anderem Wert', wo + ': ' + tx)
                if re.search(r'[a-z]', ohne_farbe(tx).replace('\\left', '').replace('\\right', '').replace('\\dfrac', '').replace('\\frac', '').replace('\\cdot', '')): F('Rechenkette: Variable nicht eingesetzt', tx)
        except (ValueError, KeyError) as ex: F('tex nicht lesbar', '%s: %s' % (wo, ex))
        if (soll is not None) != b['fertig'] or (soll is not None and q(b['letzt']) != soll): F('Rechenkette endet falsch', wo)
        if soll is not None and len(b['kette']) != t['hoehe'] + 1: F('Rechenkette: nicht ein Schritt je Höhe des Baums', wo)

def gleichwertig(a, b, var='x', was=''):
    n = 0
    for x in range(-12, 13):
        u, v = aus(a, {var: x}), aus(b, {var: x})
        if u is None or v is None: continue
        n += 1
        if u != v: F('Umformung nicht wertgleich' + was, '%s und %s bei %s = %s' % (a, b, var, x)); return
    if n < 15: F('Umformung: zu wenige Stellen geprüft', a)
def verschieden(a, b, was):
    if all(aus(a, {'x': x}) == aus(b, {'x': x}) for x in range(-12, 13)): F('als falsch gezeigt, aber wertgleich: ' + was, a + ' und ' + b)

# 3 Zusammenfassen
g = d['g3']
def zus(G):
    c = Counter()
    for k, e in G: c[e] += k
    return [[k, e] for e, k in sorted(c.items(), reverse=True) if k]
def gtex(t, x): return lies_tex(re.sub(r'\^(\d)', r'^{\1}', t), {'x': x})
for G in [g] + g['mehr']:
    if G['Z'] != zus(G['G']): F('zusammen falsch', G['G'])
    for x in (Fr(-3), Fr(1, 2), Fr(2), Fr(7, 3)):
        soll = sum(Fr(k) * x ** e for k, e in G['G'])
        if gtex(G['tex'], x) != soll or gtex(G['texZ'], x) != soll: F('summeTeX: Text hat einen anderen Wert', '%s / %s' % (G['tex'], G['texZ']))
if gtex(g['bunt'], Fr(5, 3)) != gtex(g['tex'], Fr(5, 3)): F('summeTeX mit Farben falsch', g['bunt'])
if g['txt'] != ['2x²', '3x', '1', 'x²', '2x']: F('gliedTxt falsch', g['txt'])
for x, a, b in g['werte']:
    soll = sum(k * x ** e for k, e in g['G'])
    if abs(a - soll) > 1e-9 or abs(b - soll) > 1e-9: F('gWert falsch', x)
    s8 = g['Z'][0][0] + g['Z'][1][0]
    if abs(s8 * x ** 3 - soll) < 1e-6 or abs(s8 * x ** 2 - soll) < 1e-6: F('als falsch gezeigt, aber gleich: 8x³ oder 8x²', x)
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
steht('\\\\(%dx^2 + %dx\\\\) ist weder \\\\(%dx^2\\\\) noch \\\\(%dx^3\\\\)' % (g['Z'][0][0], g['Z'][1][0], g['Z'][0][0] + g['Z'][1][0], g['Z'][0][0] + g['Z'][1][0]), 'Folie 3')

# 4, 5 Flächen
for a, b, c, dd, f4, f2 in d['fl']:
    if abs(sum(f4) - (a + b) * (c + dd)) > 1e-9 or f4 != [a * c, a * dd, b * c, b * dd]: F('Flächenmodell: vier Rechtecke', (a, b, c, dd))
    if abs(sum(f2) - a * (c + dd)) > 1e-9: F('Flächenmodell: zwei Rechtecke', (a, c, dd))
    if abs(f4[0] + f4[3] - sum(f4)) < 1e-9: F('als falsch gezeigt, aber gleich: ac + bd', (a, b, c, dd))
for v, a, b, w in d['bin']:
    a_, b_ = Fr(str(a)), Fr(str(b))
    soll = [(a_ + b_) ** 2, (a_ - b_) ** 2, (a_ + b_) * (a_ - b_)][v]
    zerlegt = [w['a2'] + 2 * w['ab'] + w['b2'], w['a2'] - 2 * w['ab'] + w['b2'], w['a2'] - w['b2']][v]
    if abs(w['links'] - float(soll)) > 1e-9 or abs(zerlegt - float(soll)) > 1e-9: F('Binomische Formel: Flächen', (v, a, b))
    if v == 0 and abs(w['a2'] + w['b2'] - float(soll)) < 1e-9: F('als falsch gezeigt, aber gleich: a² + b²', (a, b))
    if b >= a: F('Binomische Formel: b nicht kleiner als a', (a, b))

# 6 Faktorisieren
for e in d['t6']:
    gleichwertig(e['s'], e['p'], was=' (Faktorisieren)')
    if name(e['p']) != 'Produkt' or name(e['s']) not in ('Summe', 'Differenz'): F('Faktorisieren: Struktur', e)
steht('Faktor \\\\(3x\\\\)', 'Folie 6'); gleichwertig('6*x^2 + 15*x', '3*x*(2*x) + 3*x*5')
steht('Produkt \\\\(%d\\\\) und Summe \\\\(%d\\\\), also \\\\(2\\\\) und \\\\(5\\\\)' % (2 * 5, 2 + 5), 'Folie 6')
gleichwertig('x^2 + 7*x + 10', 'x^2 + (2 + 5)*x + 2*5'); steht('\\\\(x^2 - 4^2\\\\)', 'Folie 6'); gleichwertig('x^2 - 16', 'x^2 - 4^2')

# 7 Kürzen
t7 = d['t7']
for i, e in enumerate(t7):
    if e.get('r'):
        if e['ok']: gleichwertig(e['l'], e['r'], was=' (Kürzen)')
        else:
            verschieden(e['l'], e['r'], 'Summanden kürzen')
            treffer = [x for x in range(-4, 7) if aus(e['l'], {'x': x}) == aus(e['r'], {'x': x})]
            if treffer != [0]: F('Summanden kürzen: zufällig gleich nicht nur bei 0', treffer)
    if 'D' in e:
        luecken = [x for x in range(-12, 13) if aus(e['l'], {'x': x}) is None]
        if luecken != [e['D']]: F('Definitionsmenge falsch', '%s: %s' % (e['l'], luecken))
    if e.get('gruen'):
        if len(set(e['teile'])) != 1 or e['eltern'] != ['*', '*']: F('Kürzen: grüne Teilterme sind nicht derselbe Faktor', e['teile'])
        if e['bunt'].count('\\ch{') != 2: F('Kürzen: Farbe fehlt', e['bunt'])
        if lies_tex(e['bunt'], {'x': 3}) != aus(e['l'], {'x': 3}): F('Kürzen: gefärbter Text hat anderen Wert', e['bunt'])
    if e.get('rot') and e['eltern'][0] != '+': F('Kürzen: roter Teilterm ist kein Summand', e['eltern'])
gleichwertig(t7[2]['l'], t7[3]['l'], was=' (erst faktorisieren)')
steht('Jetzt hängt \\\\((x + 2)\\\\)', 'Folie 7'); steht('Die \\\\(8\\\\) hängt unter einem Plus', 'Folie 7')
if t7[3]['teile'][0] != 'x + 2' or t7[1]['teile'][0] != '8': F('Folie 7: Text passt nicht zum Beispiel', t7[3]['teile'])

# 8 Verteilen
for i, a, b, (l, r), ok in d['r8']:
    soll = [((a * b) ** 2, a * a * b * b), ((a + b) ** 2, a * a + b * b), (math.sqrt(a * b), math.sqrt(a) * math.sqrt(b)), (math.sqrt(a + b), math.sqrt(a) + math.sqrt(b))][i]
    if abs(l - soll[0]) > 1e-9 or abs(r - soll[1]) > 1e-9: F('Regel: Wert falsch', (i, a, b))
    gleich = abs(l - r) < 1e-9
    if ok and not gleich: F('Regel gilt nicht', (i, a, b))
    if not ok and gleich != (a == 0 or b == 0): F('falsche Regel: gleich nicht genau bei a = 0 oder b = 0', (i, a, b))

# 9 Addieren, Hauptnenner
def prod(L, x):
    p = Fr(1)
    for f in L:
        w = aus(f, {'x': x, 'a': 2, 'b': 3, 'c': 5})
        p *= w
    return p
def hn_soll(N):
    c = Counter()
    for L in N: c |= Counter(L)
    return c
for e in d['hn'] + d['t9']:
    if Counter(e['HN']) != hn_soll(e['N']): F('Hauptnenner: Vielfachheiten', e['N'])
    if any(e['HN'][i] != e['HN'][i + 1] and e['HN'][i] in e['HN'][i + 1:] for i in range(len(e['HN']) - 1)): F('Hauptnenner: gleiche Faktoren nicht nebeneinander', e['HN'])
    for L, sp in zip(e['N'], e['sp']):
        if Counter(f for f, da in zip(e['HN'], sp) if da) != Counter(L): F('Hauptnenner: Spalten des Nenners', L)
        if Counter(f for f, da in zip(e['HN'], sp) if not da) != hn_soll(e['N']) - Counter(L): F('Hauptnenner: fehlende Faktoren', L)
for e in d['t9']:
    for x in (3, 5, 7, Fr(1, 2)):
        for L, n in zip(e['N'], e['n']):
            if prod(L, x) != aus(n, {'x': x}): F('Addieren: Faktoren ergeben nicht den Nenner', n)
        if prod(e['HN'], x) != aus(e['hn'], {'x': x}): F('Addieren: Hauptnenner falsch', e['hn'])
    s = '(%s)/(%s) + (%s)/(%s)' % (e['z'][0], e['n'][0], e['z'][1], e['n'][1])
    if s != e['summe']: F('Addieren: Summe anders gebaut', e['summe'])
    gleichwertig(s, e['e'], was=' (erweitert)'); gleichwertig(s, e['r'], was=' (Ergebnis)')
    gleichwertig(e['f'], '(%s + %s)/(%s + %s)' % (e['z'][0], e['z'][1], e['n'][0], e['n'][1]), was=' (falscher Weg anders gebaut)')
    verschieden(s, e['f'], 'Zähler plus Zähler')
    for x in range(1, 7):
        u, v = aus(s, {'x': x}), aus(e['f'], {'x': x})
        if u is not None and u == v: F('Addieren: falscher Weg trifft bei einem Reglerwert zufällig', (e['summe'], x))

# 10 Teilterme
for e in d['t10']:
    voll = e['B']
    for n, s in e['sub'].items(): voll = voll.replace(n, '(' + s + ')')
    if e['namen'] != sorted(e['sub']): F('Teilterme: Rahmen', e['namen'])
    for x, w, p in e['werte']:
        soll = aus(voll, {'x': x})
        if q(w) != soll or lies_tex(e['voll'], {'x': x}) != soll: F('Teilterme: eingesetzter Term', (e['B'], x))
        if e['P'] and (q(p) != soll or lies_tex(e['Ptex'], {'x': x}) != soll): F('Teilterme: umgeformter Bauplan', (e['P'], x))
    for wg in e['weg']: gleichwertig(voll, wg, was=' (Teilterme)')
    if e['P']: gleichwertig(e['B'], e['P'], var='u', was=' (Bauplan)')

# Feste Zahlen in Aufträgen und Lösungen
if [name(s) for s in ('2*(x + 1)^3', '(a + b)/c - 1', '(x - 1)*(x + 1) + 4')] != ['Produkt', 'Differenz', 'Summe']: F('Lösung 1', '')
steht('ist ein Produkt (zuletzt mal \\\\(2\\\\)), \\\\(\\\\frac{a + b}{c} - 1\\\\) eine Differenz, \\\\((x - 1)(x + 1) + 4\\\\) eine Summe', 'Lösung 1')
steht('\\\\(5 - 3 \\\\cdot (-2)^2 = 5 - %d = %d\\\\) (Differenz) und \\\\((5 - 3 \\\\cdot (-2))^2 = %d^2 = %d\\\\) (Potenz)' % (3 * 4, aus('5 - 3*x^2', {'x': -2}), 5 + 6, aus('(5 - 3*x)^2', {'x': -2})), 'Lösung 2')
if name('5 - 3*x^2') != 'Differenz' or name('(5 - 3*x)^2') != 'Potenz': F('Lösung 2: Namen', '')
for a in (-2, 1, 3):
    for b in (-1, 2, 5):
        if aus('4*a^2 + 3*a - a^2 + 2*a*b - 5*a + a*b', {'a': a, 'b': b}) != aus('3*a^2 - 2*a + 3*a*b', {'a': a, 'b': b}): F('Lösung 3', (a, b))
steht('Zusammen: \\\\(3a^2 - 2a + 3ab\\\\)', 'Lösung 3')
gleichwertig('4*x*(3*x + 2)', '12*x^2 + 8*x'); gleichwertig('(x + 4)*(2*x + 3)', '2*x^2 + 3*x + 8*x + 12'); gleichwertig('(x + 4)*(2*x + 3)', '2*x^2 + 11*x + 12')
steht('\\\\(4x\\\\,(3x + 2) = 12x^2 + 8x\\\\) und \\\\((x + 4)(2x + 3) = 2x^2 + 3x + 8x + 12 = 2x^2 + 11x + 12\\\\)', 'Lösung 4')
steht('\\\\(21^2 = (20 + 1)^2 = 400 + 40 + 1 = %d\\\\), \\\\(19^2 = (20 - 1)^2 = 400 - 40 + 1 = %d\\\\), \\\\(21 \\\\cdot 19 = (20 + 1)(20 - 1) = 400 - 1 = %d\\\\)' % (21 ** 2, 19 ** 2, 21 * 19), 'Lösung 5')
if (400 + 40 + 1, 400 - 40 + 1, 400 - 1) != (21 ** 2, 19 ** 2, 21 * 19): F('Lösung 5: Zwischenschritte', '')
gleichwertig('12*x^2 - 8*x', '4*x*(3*x - 2)'); gleichwertig('9*x^2 - 25', '(3*x - 5)*(3*x + 5)'); gleichwertig('x^2 - x - 12', '(x - 4)*(x + 3)')
steht('\\\\(12x^2 - 8x = 4x\\\\,(3x - 2)\\\\), \\\\(9x^2 - 25 = (3x - 5)(3x + 5)\\\\), \\\\(x^2 - x - 12 = (x - 4)(x + 3)\\\\)', 'Lösung 6')
gleichwertig('(4*x + 12)/4', 'x + 3'); gleichwertig('(x^2 - 25)/(x - 5)', 'x + 5'); verschieden('(x + 7)/7', 'x', 'Auftrag 7'); verschieden('(x + 7)/7', 'x + 1', 'Auftrag 7')
if aus('(x^2 - 25)/(x - 5)', {'x': 5}) is not None: F('Lösung 7: Ausnahme x = 5', '')
steht('\\\\(\\\\frac{4(x + 3)}{4} = x + 3\\\\). \\\\(\\\\frac{(x - 5)(x + 5)}{x - 5} = x + 5\\\\) für \\\\(x \\\\neq 5\\\\)', 'Lösung 7')
if math.sqrt(3 ** 2 + 16) != 5 or 3 + 4 != 7: F('Lösung 8', '')
for x in (0, 1, 2.5, 7):
    if abs((3 * x) ** 2 - 9 * x * x) > 1e-9 or abs(math.sqrt(9 * x * x) - 3 * x) > 1e-9: F('Lösung 8: richtige Regeln', x)
steht('Für \\\\(x = 3\\\\) ist \\\\(\\\\sqrt{25} = 5\\\\), aber \\\\(3 + 4 = 7\\\\)', 'Lösung 8')
gleichwertig('2/x + 3/(x - 1)', '(2*(x - 1) + 3*x)/(x*(x - 1))'); gleichwertig('2/x + 3/(x - 1)', '(5*x - 2)/(x*(x - 1))')
steht('Probe mit \\\\(x = 2\\\\): \\\\(%d + %d = %d\\\\) und \\\\(\\\\frac{%d}{%d} = %d\\\\)' % (aus('2/x', {'x': 2}), aus('3/(x - 1)', {'x': 2}), aus('2/x + 3/(x - 1)', {'x': 2}), 5 * 2 - 2, 2 * (2 - 1), aus('(5*x - 2)/(x*(x - 1))', {'x': 2})), 'Lösung 9')
steht('\\\\(\\\\frac{2(x - 1) + 3x}{x(x - 1)} = \\\\frac{5x - 2}{x(x - 1)}\\\\)', 'Lösung 9')
gleichwertig('(3*x - 1)^2 - 16', '(3*x - 5)*(3*x + 3)'); gleichwertig('(1/3 + 1/x)/(1/(3*x))', 'x + 3'); gleichwertig('1/3 + 1/x', '(x + 3)/(3*x)')
if aus('(1/3 + 1/x)/(1/(3*x))', {'x': 0}) is not None: F('Lösung 10: Ausnahme x = 0', '')
steht('\\\\((u - 4)(u + 4) = (3x - 5)(3x + 3)\\\\). Doppelbruch: \\\\(\\\\frac{x + 3}{3x} \\\\cdot 3x = x + 3\\\\) für \\\\(x \\\\neq 0\\\\)', 'Lösung 10')
# Feste Aussagen der Folien
if aus('-3^2', {}) != -9 or aus('(-3)^2', {}) != 9: F('Folie 2: −3²', '')
steht('\\\\(-3^2 = -9\\\\)', 'Folie 2'); steht('\\\\((-3)^2 = 9\\\\)', 'Folie 2'); steht('\\\\(-3^2 = -(3 \\\\cdot 3) = -9\\\\)', 'Folie 2')
gleichwertig('x^2 - 9', '(x - 3)*(x + 3)')
json.dump([fehler, n_bel], sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
const [fehler, nBel] = JSON.parse(r.stdout);
for (const [art, info] of fehler) melde(art, info);
console.log(`Terme und ihre Struktur: ${d.terme.length} Terme mit ${nBel} Belegungen (Wert, Name, TeX, Rechenkette), ${d.fl.length} Flächenmodelle, ${d.bin.length} binomische Flächen, ` +
  `${d.r8.length} Regelproben, ${d.t9.length + d.hn.length} Hauptnenner, ${d.t7.length} Kürzbeispiele, ${d.t10.length} Baupläne · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
