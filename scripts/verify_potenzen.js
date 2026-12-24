#!/usr/bin/env node
// Selbsttest der Präsentation Potenzen und Wurzeln (praesentationen/potenzen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_potenzen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen und ganzen Zahlen):
//   - Punktmuster zu a^n (Folie 1): Anzahl a^n, keine zwei Zellen überlappen, alle liegen im gemeldeten Rahmen.
//   - Potenzen mit ganzen Exponenten (Folie 3): Fraction(a)**k; die Texte bruchT und bruchK werden zurückgelesen.
//     Rechteck der Fläche a^e: Breite mal Höhe, an ganzen Stellen abwechselnd durch a geteilt.
//   - Termbäume (Folie 5): Jeder Zwischenstand als TeX wird in einen Python-Ausdruck übersetzt und von Python selbst
//     ausgewertet (eigene Vorrangregeln von Python); alle Zwischenstände eines Terms müssen denselben Wert haben,
//     jede Einzelrechnung muss stimmen, und die Rangfolge der Schritte fällt nie hinter eine offene Klammer zurück.
//     Dazu steht jeder Term der Folie als unabhängig getippter Python-Ausdruck im Test.
//   - Zehnerpotenzen (Folie 6): Decimal(md)/100 · 10^k gegen die aus Ziffern gebaute Zahl, Form der Dreiergruppen.
//   - Rationale Exponenten (Folie 7, 8): Exponent als Fraction gekürzt; exakter Wert über die ganzzahlige n-te Wurzel
//     (Suche), sonst muss der Wert irrational sein; die Wurzelform im TeX wird zurückgelesen und nachgerechnet.
//   - Teilweise radizieren (Folie 9): grösste Quadratzahl durch Probieren; r quadratfrei; die TeX-Ketten zurückgelesen.
//   - (a + b)² und a² + b² (Folie 10): mit Brüchen; Lücke 2ab; Hypotenuse kleiner als a + b.
//   - Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf der Themenseite.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'potenzen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, hochTxt, ggT, kuerz, gross, grossT, bruchT, bruchK, muster, potWert, flaeche3, ratPot, wege, E8,
  teilrad, wurzelT, wurzelK, radTeX, nennerTeX, binom, texB, naechsterB, schritteB, fertigB, RANG, BAEUME, ausgeschrieben, ziffern, AS7 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
  if (/\d\.\d{7,}|\de[+-]?\d/.test(t)) melde('Gleitkommarest im Text', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const d = {};

// 1 Punktmuster: alle Reglerwerte, dazu n = 0 und n = 6
d.muster = [];
for (const a of [2, 3, 4]) for (const n of [0, 1, 2, 3, 4, 5, 6]) { if (a ** n > 1100) continue; const M = K.muster(a, n); d.muster.push({ a, n, P: M.P, w: M.w, h: M.h, txt: a + K.hochTxt(n) }); }
// 3 ganze Exponenten
d.pot = [];
for (const a of [2, 3, 4, 5, 10]) for (const k of bereich(-6, 6, 1)) { const W = K.potWert(a, k); kaputt(K.bruchT(W) + K.bruchK(W), 'Potenz'); d.pot.push({ a, k, W, tex: K.bruchT(W), txt: K.bruchK(W), hoch: K.hochTxt(k) }); }
d.fl = [];
for (const a of [2, 3]) for (const e of bereich(-3, 3, 0.05)) d.fl.push({ a, e, wh: K.flaeche3(a, e) });
d.gross = [0, 7, 999, 1024, 9999, 10000, 16777216, 531441, 1000000].map(n => ({ n, txt: K.gross(n), tex: K.grossT(n) }));
// 5 Termbäume: die der Folie und weitere Prüffälle
const mehr = [['-', 10, ['-', 4, 3]], ['-', ['-', 10, 4], 3], ['*', 2, ['+', 3, 4]], ['neg', ['^', ['+', 2, 3], 2]], ['^', 2, ['neg', 3]].slice(0, 0).length ? 0 : ['*', ['neg', ['^', 3, 2]], 2],
  ['+', 5, ['*', -2, 3]], ['^', ['-', 1, 4], 3], ['-', ['^', 2, ['^', 3, 2]], ['*', ['+', 1, 2], ['^', -2, 3]]], ['-', 1, ['neg', ['^', 2, 2]]], ['*', ['-', 2, 5], ['-', 2, 5]],
  ['+', ['*', 2, ['^', 3, 2]], ['*', ['neg', ['^', ['-', 1, 4], 2]], 2]], ['+', ['neg', ['^', 2, 4]], ['^', -2, 3]]];
d.baum = [...K.BAEUME, ...mehr].map((B, i) => { const S = K.schritteB(B);
  const o = { folie: i < K.BAEUME.length, tex0: K.texB(B), staende: S.map((s, j) => K.texB(B, K.fertigB(S, j + 1))), marken: S.map((s, j) => K.texB(B, K.fertigB(S, j), s.k)),
    rechnung: S.map(s => s.tex), p: S.map(s => s.p), v: S.map(s => s.v), rang: S.map(s => K.RANG[s.p]) };
  [o.tex0, ...o.staende, ...o.marken, ...o.rechnung].forEach(t => kaputt(t, 'Termbaum ' + (i + 1)));
  if (o.rang.some(x => !x)) melde('Termbaum: Rang ohne Namen', o.tex0);
  return o; });
// 6 Zehnerpotenzen
d.zehn = [];
for (const md of [100, 101, 110, 120, 125, 250, 300, 542, 507, 720, 485, 990, 999, ...bereich(103, 964, 41)]) for (const k of bereich(-6, 8, 1)) {
  const o = { md, k, txt: K.ausgeschrieben(md, k), tex: K.ausgeschrieben(md, k, '\\,'), zi: K.ziffern(md), m: K.z(md / 100) };
  kaputt(o.txt + o.tex + o.m, 'Zehnerpotenz'); d.zehn.push(o); }
// 7 rationale Exponenten: alle Reglerwerte, dazu weitere Basen
d.rat = [];
for (const a of [...K.AS7, 2, 3, 5, 16, 27, 32, 64, 81, 100]) for (const j of bereich(-12, 18, 1)) { const R = K.ratPot(a, j); kaputt(R.eT + R.rest, 'ratPot ' + a + ' ' + j); d.rat.push({ a, j, ...R }); }
d.as7 = K.AS7;
// 8 zwei Wege
d.wege = [];
for (const [a, m, n] of [...K.E8, [8, 2, 3], [27, 2, 3], [25, 3, 2], [256, 3, 4], [10, 2, 3], [12, 1, 2], [243, 2, 5]]) d.wege.push({ a, m, n, W: K.wege(a, m, n) });
d.e8 = K.E8;
// 9 teilweise radizieren
d.rad = bereich(1, 200, 1).map(N => { const o = { N, kr: K.teilrad(N), tex: K.radTeX(N), nenner: K.nennerTeX(N), wt: K.wurzelT(...K.teilrad(N)), wk: K.wurzelK(...K.teilrad(N)) }; kaputt(o.tex + o.nenner + o.wk, 'Radizieren ' + N); return o; });
// 10 Summen
d.binom = [];
for (const a of bereich(1, 5, 0.5)) for (const b of bereich(1, 5, 0.5)) d.binom.push({ a, b, ...K.binom(a, b) });
d.html = html;

// Anker der Rücklinks, Länge von AUF, LOE, STOFF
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
from decimal import Decimal, getcontext
getcontext().prec = 60
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
HOCH = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-'}
def tief(s): return ''.join(HOCH.get(c, c) for c in s)

# 1 Punktmuster
for m in d['muster']:
    a, n, P = m['a'], m['n'], [tuple(p) for p in m['P']]
    wo = '%d^%d' % (a, n)
    if len(P) != a ** n: F('Muster: Anzahl Punkte', wo + ': %d' % len(P))
    if len(set(P)) != len(P): F('Muster: doppelte Punkte', wo)
    S = sorted(P)
    for i in range(len(S)):
        j = i + 1
        while j < len(S) and S[j][0] - S[i][0] < 1 - 1e-9:
            if abs(S[j][1] - S[i][1]) < 1 - 1e-9: F('Muster: Zellen überlappen', wo); break
            j += 1
    if min(p[0] for p in P) != 0 or min(p[1] for p in P) != 0 or abs(max(p[0] for p in P) + 1 - m['w']) > 1e-9 or abs(max(p[1] for p in P) + 1 - m['h']) > 1e-9: F('Muster: Rahmen falsch', wo)
    if tief(m['txt']) != '%d%d' % (a, n): F('hochTxt falsch', m['txt'])

# 3 ganze Exponenten
for p in d['pot']:
    soll = Fr(p['a']) ** p['k']
    if Fr(p['W'][0], p['W'][1]) != soll or math.gcd(p['W'][0], p['W'][1]) != 1: F('potWert falsch', p)
    t = p['tex']; mm = re.fullmatch(r'\\dfrac\{(\d+)\}\{(\d+)\}', t)
    if (Fr(int(mm.group(1)), int(mm.group(2))) if mm else Fr(t)) != soll: F('bruchT falsch', t)
    if Fr(p['txt']) != soll: F('bruchK falsch', p['txt'])
    if int(tief(p['hoch'])) != p['k']: F('hochTxt falsch', p['hoch'])
for f in d['fl']:
    a, e, (w, h) = f['a'], f['e'], f['wh']
    if abs(w * h - a ** e) > 1e-9 * max(1, a ** e): F('Fläche a^e: Breite mal Höhe falsch', f)
    if w < h - 1e-12: F('Fläche a^e: höher als breit', f)
    if abs(e - round(e)) < 1e-9:
        k = round(e); ws, hs = Fr(a) ** ((k + 1) // 2), Fr(a) ** (k // 2)
        if abs(w - ws) > 1e-12 or abs(h - hs) > 1e-12: F('Fläche a^k: Seiten falsch', f)
for g in d['gross']:
    s = str(g['n']); soll = s if len(s) <= 4 else '{:,}'.format(g['n']).replace(',', ' ')
    if g['txt'] != soll or g['tex'] != soll.replace(' ', '\\,'): F('gross falsch', g)

# 5 Termbäume: TeX → Python-Ausdruck, von Python ausgewertet
def ohne_marke(s):
    i = s.find('\\cb{')
    if i < 0: return s
    t, j = 1, i + 4
    while t:
        t += {'{': 1, '}': -1}.get(s[j], 0); j += 1
    return s[:i] + s[i + 4:j - 1] + s[j:]
def py(s):
    s = ohne_marke(s)
    if '\\cb' in s: raise ValueError('zwei Marken')
    s = s.replace('\\cdot', '*').replace('^{', '**(').replace('}', ')')
    if re.search(r'[^0-9+\-*() .]', s): raise ValueError('unbekanntes Zeichen: ' + s)
    return s
FOLIE = ['4 + 3*2**3', '(7 - 9)**2*5 - 2*3**2', '-4**2 + (-4)**2', '2**(2**3) - (2**2)**3']
WERT = [28, 2, 0, 192]
for i, b in enumerate(d['baum']):
    try:
        w0 = eval(py(b['tex0']))
        if b['folie']:
            if w0 != eval(FOLIE[i]) or w0 != WERT[i]: F('Termbaum: Wert des Terms falsch', b['tex0'])
            if re.sub(r'\((\d+)\)', r'\1', py(b['tex0'])).replace(' ', '') != FOLIE[i].replace(' ', ''): F('Termbaum: TeX ist nicht der Term der Folie', b['tex0'])
        for t in b['staende'] + b['marken']:
            if eval(py(t)) != w0: F('Termbaum: Zwischenstand hat einen anderen Wert', b['tex0'] + ' → ' + t)
        if py(b['staende'][-1]).strip('() ') != str(w0): F('Termbaum: Endstand ist nicht die Zahl', b['staende'][-1])
        for r, v in zip(b['rechnung'], b['v']):
            l, rr = r.split(' = ')
            if eval(py(l)) != v or eval(py(rr)) != v: F('Termbaum: Einzelrechnung falsch', r)
        for t in [ohne_marke(b['tex0'])] + b['staende']:
            if re.search(r'(\\cdot|[+\-]) -', t): F('Termbaum: negative Zahl ohne Klammer', t)
        if len(b['staende']) != len(b['p']): F('Termbaum: Schritte', b['tex0'])
    except Exception as e:
        F('Termbaum: TeX nicht auswertbar', b['tex0'] + ': ' + str(e))
# Rangfolge der Folienterme: wie von Hand erwartet
RANG = [[3, 2, 1], [4, 3, 3, 2, 2, 1], [3, 3, 2.5, 1], [4, 3, 3, 3, 1]]
for i in range(4):
    if d['baum'][i]['p'] != RANG[i]: F('Termbaum: Rangfolge der Schritte', '%s: %s' % (d['baum'][i]['tex0'], d['baum'][i]['p']))

# 6 Zehnerpotenzen
for q in d['zehn']:
    soll = Decimal(q['md']) / 100 * Decimal(10) ** q['k']; t = q['txt']
    if Decimal(t.replace(' ', '')) != soll: F('ausgeschrieben: Wert falsch', q)
    g, _, n = t.partition('.')
    if n.endswith('0') or ('.' in t and not n) or 'E' in t.upper(): F('ausgeschrieben: Form', t)
    gs = g.replace(' ', ''); ns = n.replace(' ', '')
    if g != (gs if len(gs) <= 4 else '{:,}'.format(int(gs)).replace(',', ' ')): F('ausgeschrieben: Dreiergruppen vor dem Punkt', t)
    if n != (ns if len(ns) <= 4 else ' '.join(ns[i:i + 3] for i in range(0, len(ns), 3))): F('ausgeschrieben: Dreiergruppen nach dem Punkt', t)
    if q['tex'] != t.replace(' ', '\\,'): F('ausgeschrieben: TeX weicht ab', q['tex'])
    if Decimal(q['m']) * 100 != q['md'] or int(''.join(q['zi'])) * 10 ** (3 - len(q['zi'])) != q['md'] or q['zi'][-1] == '0': F('Mantisse oder Ziffern falsch', q)

# 7 rationale Exponenten
def nwurzel(a, n):   # ganze n-te Wurzel durch Suche, sonst None
    c = 1
    while c ** n < a: c += 1
    return c if c ** n == a else None
def lies_wurzel(s):   # \sqrt[n]{a^{b}} → (n, a, b)
    m = re.fullmatch(r'\\sqrt(?:\[(\d+)\])?\{(\d+)(?:\^\{(\d+)\})?\}', s)
    return (int(m.group(1) or 2), int(m.group(2)), int(m.group(3) or 1)) if m else None
def lies_bruch(s):
    m = re.fullmatch(r'\\dfrac\{(\d+)\}\{(\d+)\}', s)
    return Fr(int(m.group(1)), int(m.group(2))) if m else Fr(s)
for q in d['rat']:
    a, e = q['a'], Fr(q['j'], 12); wo = '%d^(%s)' % (a, e)
    if (q['m'], q['n']) != (e.numerator, e.denominator): F('ratPot: Exponent nicht gekürzt', wo)
    w = a ** float(e)
    if abs(q['wert'] - w) > 1e-9 * max(1, w): F('ratPot: Wert falsch', wo)
    c = nwurzel(a, e.denominator); soll = None if c is None else Fr(c) ** e.numerator
    ist = None if q['exakt'] is None else Fr(q['exakt'][0], q['exakt'][1])
    if ist != soll: F('ratPot: exakter Wert falsch', wo + ': %s statt %s' % (ist, soll))
    et = q['eT']; mm = re.fullmatch(r'(-?)\\frac\{(\d+)\}\{(\d+)\}', et)
    if (Fr(int(mm.group(2)), int(mm.group(3))) * (-1 if mm.group(1) else 1) if mm else Fr(et)) != e: F('ratPot: Exponent im TeX falsch', wo + ': ' + et)
    teile = [t.strip() for t in re.split(r' = | \\approx ', q['rest']) if t.strip()]
    if ('\\approx' in q['rest']) != (soll is None): F('ratPot: = und ≈ vertauscht', wo + q['rest'])
    if e.denominator > 1:
        wt = teile[0]; kehr = wt.startswith('\\dfrac{1}{')
        if kehr: wt = wt[len('\\dfrac{1}{'):-1]
        L = lies_wurzel(wt)
        if L is None or kehr != (e < 0) or L[0] != e.denominator or L[1] != a or L[2] != abs(e.numerator): F('ratPot: Wurzelform falsch', wo + ': ' + teile[0])
        if len(teile) != 2: F('ratPot: Kette', wo + q['rest'])
    elif len(teile) != 1: F('ratPot: Kette', wo + q['rest'])
    if soll is not None:
        if lies_bruch(teile[-1]) != soll: F('ratPot: Endwert im TeX falsch', wo + ': ' + teile[-1])
    elif abs(float(teile[-1]) - w) > 5.0001e-4: F('ratPot: Näherung im TeX falsch', wo + ': ' + teile[-1])
if d['as7'] != [4, 8, 9]: F('Folie 7: andere Basen als geprüft', d['as7'])

# 8 zwei Wege
for q in d['wege']:
    a, m, n, W = q['a'], q['m'], q['n'], q['W']; c = nwurzel(a, n)
    if (W is None) != (c is None): F('wege: Wurzel ganz oder nicht', q); continue
    if W and (W['c'] != c or W['am'] != a ** m or W['erg'] != c ** m or nwurzel(a ** m, n) != W['erg']): F('wege: Zahlen falsch', q)
if d['e8'] != [[16, 3, 4], [32, 2, 5], [81, 3, 4], [64, 2, 3]]: F('Folie 8: andere Beispiele als geprüft', d['e8'])

# 9 teilweise radizieren
def frei(r): return all(r % (i * i) for i in range(2, int(r ** 0.5) + 2))
for q in d['rad']:
    N, (k, r) = q['N'], q['kr']
    ks = max(i for i in range(1, N + 1) if N % (i * i) == 0)
    if k != ks or k * k * r != N or not frei(r): F('teilrad falsch', q['kr'])
    T = q['tex'].split(' = ')
    if T[0] != '\\sqrt{%d}' % N: F('radTeX: Anfang', q['tex'])
    if k == 1:
        if len(T) != 1: F('radTeX: nichts abzuspalten', q['tex'])
    elif r == 1:
        if T[1:] != [str(k)]: F('radTeX: Quadratzahl', q['tex'])
    elif T[1:] != ['\\sqrt{%d \\cdot %d}' % (k * k, r), '\\sqrt{%d} \\cdot \\sqrt{%d}' % (k * k, r), '%d\\sqrt{%d}' % (k, r)]: F('radTeX: Kette', q['tex'])
    if q['wt'] != (str(k) if r == 1 else ('' if k == 1 else str(k)) + '\\sqrt{%d}' % r): F('wurzelT falsch', q['wt'])
    mk = re.fullmatch(r'(\d*)(?:√(\d+))?', q['wk'])
    if abs(float(mk.group(1) or 1) * math.sqrt(float(mk.group(2) or 1)) - math.sqrt(N)) > 1e-9: F('wurzelK falsch', q['wk'])
    # Nenner rational: jedes Glied der Kette hat den Wert 1/√N, und der letzte Nenner ist ganz ohne Wurzel
    for t in q['nenner'].split(' = '):
        mm = re.fullmatch(r'\\dfrac\{(\d*)(?:\\sqrt\{(\d+)\})?\}\{(\d*)(?:\\sqrt\{(\d+)\})?\}', t)
        if not mm: F('nennerTeX: Form', t); continue
        zae = float(mm.group(1) or 1) * math.sqrt(float(mm.group(2) or 1)); nen = float(mm.group(3) or 1) * math.sqrt(float(mm.group(4) or 1))
        if abs(zae / nen - 1 / math.sqrt(N)) > 1e-12: F('nennerTeX: Wert falsch', q['nenner'])
    letzt = q['nenner'].split(' = ')[-1]
    if '\\sqrt' in letzt.split('}{')[-1]: F('nennerTeX: Nenner nicht rational', q['nenner'])
    mm = re.fullmatch(r'\\dfrac\{(\d*)(?:\\sqrt\{(\d+)\})?\}\{(\d+)\}', letzt)
    if mm and math.gcd(int(mm.group(1) or 1), int(mm.group(3))) != 1: F('nennerTeX: nicht gekürzt', q['nenner'])
    if mm and mm.group(2) and not frei(int(mm.group(2))): F('nennerTeX: Wurzel nicht vereinfacht', q['nenner'])

# 10 Summen
for q in d['binom']:
    a, b = Fr(str(q['a'])), Fr(str(q['b']))
    if Fr(str(q['q'])) != (a + b) ** 2 or Fr(str(q['s'])) != a * a + b * b or Fr(str(q['l'])) != (a + b) ** 2 - (a * a + b * b) or Fr(str(q['u'])) != a + b: F('binom falsch', q)
    if abs(q['h'] ** 2 - float(a * a + b * b)) > 1e-9 or not q['h'] < q['u'] or q['l'] <= 0: F('Hypotenuse falsch oder nicht kürzer als a + b', q)

# Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def T(n): return '{:,}'.format(n).replace(',', '\\\\,') if n >= 10000 else str(n)
steht('\\\\(4^5 = %d\\\\) Punkte. Dagegen ist \\\\(4 \\\\cdot 5 = %d\\\\) und \\\\(5^4 = %d\\\\)' % (4 ** 5, 4 * 5, 5 ** 4), 'Lösung 1')
steht('\\\\(x^{5+3} = x^%d\\\\) und \\\\(y^{7-4} = y^%d\\\\). Der Bruch ergibt \\\\(2^{3+6-5} = 2^%d = %d\\\\)' % (5 + 3, 7 - 4, 3 + 6 - 5, Fr(2 ** 3 * 2 ** 6, 2 ** 5)), 'Lösung 2')
steht('\\\\(2^3 + 2^4 = %d\\\\), aber \\\\(2^7 = %d\\\\)' % (2 ** 3 + 2 ** 4, 2 ** 7), 'Folie 2')
x = Fr(5) ** -2; y = Fr(10) ** -3; w = Fr(2, 3) ** -2
steht('\\\\(5^{-2} = \\\\dfrac{1}{%d} = %s\\\\), \\\\(10^{-3} = \\\\dfrac{1}{%d} = %s\\\\)' % (x.denominator, float(x), y.denominator, float(y)), 'Lösung 3')
steht('\\\\left(\\\\dfrac32\\\\right)^2 = \\\\dfrac%d%d = %s\\\\)' % (w.numerator, w.denominator, float(w)), 'Lösung 3')
if (w.numerator, w.denominator) != (9, 4): F('Lösung 3: Bruch', w)
steht('\\\\(x^{4 \\\\cdot 3} = x^{%d}\\\\) und \\\\(x^{4+3} = x^%d\\\\). Geschickt: \\\\(4^3 \\\\cdot 25^3 = %d^3 = %s\\\\) und \\\\(\\\\dfrac{14^3}{7^3} = %d^3 = %d\\\\)' % (12, 7, 4 * 25, T(4 ** 3 * 25 ** 3), 14 // 7, Fr(14 ** 3, 7 ** 3)), 'Lösung 4')
steht('\\\\(\\\\dfrac{18^3}{6^3} = %d^3 = %d\\\\)' % (18 // 6, Fr(18 ** 3, 6 ** 3)), 'Folie 4')
steht('\\\\(2 \\\\cdot %d - (%d)^2 \\\\cdot 2 = %d - %d \\\\cdot 2 = %d - %d = %d\\\\). \\\\(-2^4 + (-2)^3 = %d + (%d) = %d\\\\)'
      % (3 ** 2, 1 - 4, 2 * 3 ** 2, (1 - 4) ** 2, 2 * 3 ** 2, (1 - 4) ** 2 * 2, 2 * 3 ** 2 - (1 - 4) ** 2 * 2, -2 ** 4, (-2) ** 3, -2 ** 4 + (-2) ** 3), 'Lösung 5')
steht('\\\\(-4^2 = %d\\\\), aber \\\\((-4)^2 = %d\\\\)' % (-4 ** 2, (-4) ** 2), 'Folie 5')
steht('\\\\(2^{2^3}\\\\) wird von oben gerechnet, also \\\\(2^%d\\\\). Erst die Klammer in \\\\((2^2)^3\\\\) macht daraus \\\\(2^%d\\\\)' % (2 ** 3, 2 * 3), 'Folie 5')
def wiss(x):   # x = m·10^k mit 1 ≤ m < 10
    x = Decimal(x); k = x.adjusted(); return (x.scaleb(-k).normalize(), k)
a6, b6 = wiss('0.00072'), wiss('48500000'); p6 = wiss(Decimal(6) * 10 ** 4 * 5 * Decimal(10) ** -9)
steht('\\\\(%s \\\\cdot 10^{%d}\\\\) und \\\\(%s \\\\cdot 10^%d\\\\). Das Produkt: \\\\(6 \\\\cdot 5 \\\\cdot 10^{4-9} = %d \\\\cdot 10^{%d} = %s \\\\cdot 10^{%d}\\\\)' % (a6[0], a6[1], b6[0], b6[1], 6 * 5, 4 - 9, p6[0], p6[1]), 'Lösung 6')
steht('\\\\(0.00072\\\\) und \\\\(48\\\\,500\\\\,000\\\\)', 'Auftrag 6')
p = wiss(Decimal(2) * 10 ** 5 * 4 * Decimal(10) ** -2); n6 = wiss(30 * 10 ** 4)
steht('\\\\((2 \\\\cdot 10^5) \\\\cdot (4 \\\\cdot 10^{-2}) = %s \\\\cdot 10^%d\\\\)' % p, 'Folie 6')
steht('\\\\(30 \\\\cdot 10^4\\\\) ist nicht normiert, richtig ist \\\\(%s \\\\cdot 10^%d\\\\)' % n6, 'Folie 6')
steht('\\\\sqrt9 = %d\\\\), \\\\(8^{\\\\frac13} = \\\\sqrt[3]{8} = %d\\\\), \\\\(4^{-\\\\frac12} = \\\\dfrac{1}{\\\\sqrt4} = \\\\dfrac1%d\\\\), \\\\(9^{1.5} = 9^{\\\\frac32} = \\\\left(\\\\sqrt9\\\\right)^3 = %d\\\\)'
      % (nwurzel(9, 2), nwurzel(8, 3), nwurzel(4, 2), nwurzel(9, 2) ** 3), 'Lösung 7')
if Fr(3, 2) != Fr('1.5'): F('Lösung 7: 1.5', '')
steht('\\\\left(\\\\sqrt[5]{32}\\\\right)^3 = %d^3 = %d\\\\) und \\\\(16^{-\\\\frac34} = \\\\dfrac{1}{\\\\left(\\\\sqrt[4]{16}\\\\right)^3} = \\\\dfrac1%d\\\\)' % (nwurzel(32, 5), nwurzel(32, 5) ** 3, nwurzel(16, 4) ** 3), 'Lösung 8')
e8 = Fr(1, 3) + Fr(1, 6)
steht('\\\\(x^{\\\\frac13 + \\\\frac16} = x^{\\\\frac%d%d} = \\\\sqrt{x}\\\\)' % (e8.numerator, e8.denominator), 'Lösung 8')
e8b = Fr(1, 2) - Fr(1, 4)
steht('x^{\\\\frac12 - \\\\frac14} = x^{\\\\frac%d%d} = \\\\sqrt[%d]{x}' % (e8b.numerator, e8b.denominator, e8b.denominator), 'Folie 8')
rad = {q['N']: q['kr'] for q in d['rad']}
steht('\\\\(\\\\sqrt{72} = \\\\sqrt{%d \\\\cdot %d} = %d\\\\sqrt%d\\\\), \\\\(\\\\sqrt{75} = \\\\sqrt{%d \\\\cdot %d} = %d\\\\sqrt%d\\\\)'
      % (rad[72][0] ** 2, rad[72][1], rad[72][0], rad[72][1], rad[75][0] ** 2, rad[75][1], rad[75][0], rad[75][1]), 'Lösung 9')
steht('\\\\(\\\\dfrac{6}{\\\\sqrt3} = \\\\dfrac{6\\\\sqrt3}{3} = %d\\\\sqrt3\\\\)' % (6 // 3), 'Lösung 9')
if abs(6 / math.sqrt(3) - 2 * math.sqrt(3)) > 1e-12: F('Lösung 9: Nenner rational', '')
steht('Fläche \\\\(18\\\\) hat die Seite \\\\(\\\\sqrt{18}\\\\). Es lässt sich in \\\\(%d\\\\) gleiche Quadrate der Fläche \\\\(%d\\\\)' % (rad[18][0] ** 2, rad[18][1]), 'Folie 9')
steht('liegen \\\\(%d\\\\) kleine Quadrate mit der Seite \\\\(\\\\sqrt%d\\\\). Also ist \\\\(\\\\sqrt{18} = %d\\\\sqrt%d\\\\)' % (rad[18][0], rad[18][1], rad[18][0], rad[18][1]), 'Folie 9')
steht('\\\\((2 + 3)^2 = %d\\\\), \\\\(2^2 + 3^2 = %d\\\\): Die Lücke ist \\\\(%d = 2 \\\\cdot 2 \\\\cdot 3\\\\). Falsch: \\\\(\\\\sqrt{16 + 9} = \\\\sqrt{%d} = %d\\\\), nicht \\\\(%d\\\\)'
      % ((2 + 3) ** 2, 2 ** 2 + 3 ** 2, (2 + 3) ** 2 - 2 ** 2 - 3 ** 2, 16 + 9, nwurzel(16 + 9, 2), 4 + 3), 'Lösung 10')
steht('\\\\(\\\\sqrt{(-7)^2} = \\\\sqrt{%d} = %d\\\\)' % ((-7) ** 2, nwurzel((-7) ** 2, 2)), 'Lösung 11')
steht('\\\\sqrt[6]{(-8)^2} = \\\\sqrt[6]{%d} = %d\\\\), obwohl \\\\(%d^3 \\\\neq -8\\\\)' % ((-8) ** 2, nwurzel((-8) ** 2, 6), nwurzel((-8) ** 2, 6)), 'Folie 11')
if Fr(1, 3) != Fr(2, 6) or (-2) ** 3 != -8: F('Folie 11: Gegenbeispiel', '')
steht('\\\\(4^{-1} = \\\\dfrac14\\\\), \\\\(4^0 = 1\\\\), \\\\(4^1 = 4\\\\)', 'Folie 7')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Potenzen: ${d.muster.length} Punktmuster, ${d.pot.length} Potenzen mit ganzen Exponenten, ${d.baum.length} Termbäume, ${d.zehn.length} Zehnerpotenzen, ` +
  `${d.rat.length} rationale Exponenten, ${d.rad.length} Radikanden, ${d.binom.length} Summen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
