#!/usr/bin/env node
// Selbsttest der Präsentation Logarithmen (praesentationen/logarithmen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_logarithmen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen (dort mit Math.log gerechnet); python3 prüft es auf einem anderen Weg:
//   - Logarithmen (logB): Halbieren an der Potenz a^x = b, ohne Logarithmusfunktion; kein Logarithmus für a = 1 und b ≤ 0.
//   - Exakte Werte (exaktLog, «=» statt «≈»): mit Brüchen, a^p = b^q; der TeX- und der Klartext von logWert werden zurückgelesen.
//   - Folie 1 (frage): ganze Nachbarn aus Zweierpotenzen mit Brüchen.   - Folie 3 (sonder): Fallunterscheidung.
//   - Folie 4 (leiterB): jede Reglerstelle gibt eine Zahl nahe bei 10^t, mit höchstens zwei geltenden Ziffern oder eine Zweierpotenz;
//     die Ziele der Schritte (1000, 500, 64) und die Zahl des Auftrags (420) sind erreichbar.
//   - Folie 5 (schieber) und 7 (fehler): Zehnerlogarithmen mit Decimal (28 Stellen); «zufällig gleich» nach der exakten Bedingung.
//   - Folie 8 (BSP8): Der Klartext jedes Glieds wird als Term gelesen und ausgewertet; alle Zeilen eines Beispiels haben denselben Wert,
//     und kein Glied geht von einer Zeile zur nächsten verloren.
//   - Folie 9 (huepfer): volle Schritte aus ganzzahligen Potenzen.   - Folie 10 (faktor, faktorTeX, pH): Zehnerpotenzen mit Brüchen.
//   - Feste Zahlen in Aufträgen, Lösungen und Schritten: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf der Themenseite.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'logarithmen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, sig, gruppe, lg, logB, exaktLog, logWert, logT, logK, tief, frage, sonder, NICE, leiterB, schieber, fehler,
  gleichK, relT, BSP8, zeilenWert, huepfer, SKALEN, faktor, faktorTeX, pH };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
  if (/\d\.\d{7,}/.test(t)) melde('Gleitkommarest im Text', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const d = {};

// Logarithmen: alle Reglerwerte der Folien 1, 3 und 9, dazu die drei Basen der Leiter
d.log = [];
const basen = [...bereich(0.25, 4, 0.25), 5, 6, 7, 8, 9, 10];
const werte = [...new Set([...bereich(-2, 8, 0.5), ...bereich(0.25, 16, 0.25), ...bereich(2, 100, 1), ...K.NICE, 0.001, 0.01, 0.1, 1000, 200, 420, 500, 1 / 9, 1 / 8])];
for (const a of basen) for (const b of werte) {
  const x = K.logB(a, b), e = K.exaktLog(a, b), w = K.logWert(a, b);
  if (w) kaputt(w.tex + w.txt, `logWert(${a}, ${b})`);
  d.log.push({ a, b, x, e, w: w && { rel: w.rel, tex: w.tex, txt: w.txt, x: w.x, exakt: w.exakt } });
}
d.logE = werte.filter(b => b > 0).map(b => ({ b, x: K.logB(Math.E, b), e: K.exaktLog(Math.E, b) }));
d.namen = [2, 3, 10, Math.E].map(a => [K.logT(a), K.logK(a)]);
// 1 Frage nach dem Exponenten
d.frage = bereich(0.25, 16, 0.25).map(b => { const f = K.frage(2, b); return { b, n: f.n, ganz: f.ganz, x: f.x }; });
// 3 Grenzen
d.sonder = [];
for (const a of bereich(0.25, 4, 0.25)) for (const b of bereich(-2, 8, 0.5)) d.sonder.push({ a, b, ...K.sonder(a, b) });
// 4 Leiter
d.leiter = bereich(-1, 3, 0.01).map(t => ({ t, b: K.leiterB(t) }));
d.ziele = [1000, 500, 64, 420].map(b => ({ b, ist: K.leiterB(Math.round(Math.log10(b) * 100) / 100), genau: K.leiterB(Math.log10(b)) }));
d.nice = K.NICE;
// 5 Rechenschieber
d.schieber = [];
for (const u of bereich(1, 10, 0.5)) for (const v of bereich(1, 10, 0.5)) d.schieber.push({ u, v, ...K.schieber(u, v) });
// 7 falsche Regeln
d.fehler = [];
for (const m of [0, 1, 2]) for (const u of bereich(2, 100, 1)) for (const v of bereich(2, 100, m === 1 ? 49 : 1)) d.fehler.push({ m, u, v, ...K.fehler(m, u, v) });
// 8 Terme
d.terme = K.BSP8.map(B => ({ name: B.name, regeln: B.regel.length,
  zeilen: B.zeilen.map(Z => Z.map(g => ({ t: g.t, s: g.s, p: g.p }))),
  werte: bereich(1, 10, 0.5).flatMap(x => [1, 2.5, 5, 10].map(y => ({ x, y, z: B.zeilen.map(Z => K.zeilenWert(Z, x, y)), g: B.zeilen.map(Z => Z.map(g => g.e(x, y))) }))) }));
// 9 Schritte
d.huepfer = [];
for (const a of bereich(2, 10, 1)) for (const b of bereich(2, 100, 1)) d.huepfer.push({ a, b, ...K.huepfer(a, b) });
// 10 Skalen
d.skalen = K.SKALEN.map(sk => { const W = bereich(sk.von, sk.bis, sk.step), P = [];
  for (const A of W) for (const B of W) { const f = K.faktor(sk, A, B), t = K.faktorTeX(Math.abs(f.d)); kaputt(t, 'faktorTeX ' + f.d); P.push({ A, B, d: f.d, f: f.f, tex: t }); }
  if (sk.A < sk.von || sk.A > sk.bis || sk.B < sk.von || sk.B > sk.bis) melde('Skala: Startwert ausserhalb', sk.name);
  sk.bsp.forEach(([w]) => { if (w < sk.von || w > sk.bis) melde('Skala: Beispiel ausserhalb', sk.name); });
  return { name: sk.name, stufe: sk.stufe, ri: sk.ri, P }; });
d.pH = [2.5e-4, 1e-7, 0.01].map(c => [c, K.pH(c)]);
d.fmt = [[0, K.z(-0.0001)], [1, K.z(1.005, 2)], [2, K.gruppe(100000)], [3, K.gruppe(1000)], [4, K.gleichK(0.5)], [5, K.gleichK(1 / 3)], [6, K.relT(2)], [7, K.relT(Math.log10(2))], [8, K.zk(-2.5)]];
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
from decimal import Decimal as D, getcontext
getcontext().prec = 40
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def B(v):   # 0.1111111111111111 aus JS ist 1/9
    if isinstance(v, Fr) or isinstance(v, int): return Fr(v)
    f = Fr(repr(v)); g = f.limit_denominator(1000)
    return g if abs(f - g) < Fr(1, 10 ** 12) else f

def log_halb(a, b):   # a^x = b durch Halbieren, ohne Logarithmusfunktion
    f = (lambda x: a ** x - b) if a > 1 else (lambda x: b - a ** x)   # wachsend in x
    lo, hi = -80.0, 80.0
    for _ in range(200):
        m = (lo + hi) / 2
        if f(m) < 0: lo = m
        else: hi = m
    return (lo + hi) / 2
def hoch(a, p):   # Bruch hoch ganze Zahl, exakt
    return a ** p if p >= 0 else Fr(1) / (a ** (-p))
def exakt(a, b):   # kleinstes q ≤ 4 mit a^p = b^q
    a, b = B(a), B(b)
    for q in range(1, 5):
        for p in range(-40, 41):
            if hoch(a, p) == b ** q: return [p, q]
    return None
def lg(v): return D(repr(v) if isinstance(v, float) else v).log10()

# Logarithmen
for e in d['log']:
    a, b = e['a'], e['b']; wo = 'log_%s(%s)' % (a, b)
    if a == 1 or b <= 0:
        if e['x'] is not None or e['w'] is not None or e['e'] is not None: F('Logarithmus, wo es keinen gibt', wo)
        continue
    x = log_halb(a, b)
    if e['x'] is None or abs(e['x'] - x) > 1e-9 * max(1, abs(x)): F('logB falsch', wo + ': %s statt %s' % (e['x'], x)); continue
    ex = exakt(a, b)
    if ex != e['e']: F('exaktLog falsch', wo + ': %s statt %s' % (e['e'], ex))
    w = e['w']
    if (w['rel'] == '=') != (ex is not None) or w['exakt'] != (ex is not None): F('logWert: = oder ≈ falsch', wo)
    t = w['tex']; m = re.fullmatch(r'(-?)\\dfrac\{(\d+)\}\{(\d+)\}', t)
    wert = (-1 if m.group(1) else 1) * Fr(int(m.group(2)), int(m.group(3))) if m else Fr(t)
    if ex is not None:
        if wert != Fr(ex[0], ex[1]): F('logWert: exakter Wert falsch', wo + ': ' + t)
    elif abs(float(wert) - x) > 0.0005 + 1e-9: F('logWert: gerundeter Wert falsch', wo + ': ' + t)
    k = w['txt'].replace('−', '-'); teil = k.split(' ', 1)
    if teil[0] != ('=' if ex is not None else '≈') or abs(float(Fr(teil[1])) - float(wert)) > 1e-12: F('logWert: Klartext passt nicht zum TeX', wo + ': ' + w['txt'])
for e in d['logE']:
    if e['x'] is None or abs(e['x']) > 50 or abs(math.e ** e['x'] - e['b']) > 1e-9 * max(1, e['b']): F('ln falsch', e['b'])
    if e['e'] is not None and e['b'] != 1: F('ln: exakter Wert behauptet', e['b'])
if d['namen'] != [['\\log_{2}', 'log₂'], ['\\log_{3}', 'log₃'], ['\\lg', 'lg'], ['\\ln', 'ln']]: F('Namen der Logarithmen', d['namen'])

# 1 Frage: 2^n ≤ b < 2^(n+1)
for f in d['frage']:
    b = B(f['b']); n = f['n']
    if n is None or abs(n) > 60: F('frage: ganze Nachbarn falsch', f); continue
    if not (hoch(Fr(2), n) <= b < hoch(Fr(2), n + 1)): F('frage: ganze Nachbarn falsch', f)
    if f['ganz'] != (hoch(Fr(2), n) == b): F('frage: ganz falsch', f)
# 3 Grenzen
for s in d['sonder']:
    soll = 'basis1' if s['a'] == 1 else 'nichtpositiv' if s['b'] <= 0 else 'ok'
    if s['art'] != soll: F('sonder: Fall falsch', s)
    if soll == 'ok' and (s['x'] is None or abs(s['x']) > 60): F('sonder: x falsch', s); continue
    if soll == 'ok' and abs(s['a'] ** s['x'] - s['b']) > 1e-9 * max(1, s['b']): F('sonder: x falsch', s)
    if soll != 'ok' and s['x'] is not None: F('sonder: x ohne Logarithmus', s)
# 4 Leiter
def ziffern(v):   # geltende Ziffern eines Dezimalbruchs
    t = D(repr(v)).normalize().as_tuple(); return len(t.digits)
erreicht = set()
for l in d['leiter']:
    b, t = l['b'], l['t']; erreicht.add(b)
    if b <= 0 or abs(math.log10(b) - t) > 0.0225: F('Leiter: Zahl passt nicht zur Reglerstelle', l)
    if ziffern(b) > 2 and b not in d['nice']: F('Leiter: mehr als zwei geltende Ziffern', l)
for n in d['nice']:
    if n not in erreicht: F('Leiter: Zweierpotenz nicht erreichbar', n)
    if exakt(2, n) is None: F('Leiter: keine Zweierpotenz', n)
for q in d['ziele']:
    if q['ist'] != q['b'] or q['genau'] != q['b']: F('Leiter: Ziel nicht erreichbar', q)
# 5 Rechenschieber
for s in d['schieber']:
    u, v = s['u'], s['v']
    if B(s['p']) != B(u) * B(v): F('Rechenschieber: Produkt falsch', s)
    if abs(D(repr(s['lu'])) - lg(u)) > D('1e-12') or abs(D(repr(s['lv'])) - lg(v)) > D('1e-12') or abs(D(repr(s['l'])) - lg(float(B(u) * B(v)))) > D('1e-12'): F('Rechenschieber: Längen falsch', s)
# 7 falsche Regeln
for f in d['fehler']:
    m, u, v = f['m'], int(f['u']), int(f['v']); a, b = lg(u), lg(v)
    A, Bq, C = [(lg(u + v), a + b, lg(u * v)), (a * a, 2 * a, lg(u * u)), (a / b, a - b, lg(Fr(u, v).numerator) - lg(Fr(u, v).denominator))][m]
    if any(abs(D(repr(x)) - y) > D('1e-11') for x, y in zip((f['A'], f['B'], f['C']), (A, Bq, C))): F('falsche Regel: Werte falsch', f)
    if abs(Bq - C) > D('1e-30'): F('richtiges Gesetz stimmt nicht', f)
    gleich = (u + v == u * v) if m == 0 else (u in (1, 100)) if m == 1 else abs(A - Bq) < D('1e-20')
    if f['gleich'] != gleich: F('falsche Regel: «zufällig gleich» falsch', f)
if not any(f['gleich'] and f['m'] == 0 and f['u'] == 2 and f['v'] == 2 for f in d['fehler']): F('Auftrag 7: u = v = 2 ist nicht gleich', '')
# 8 Terme: Klartext als Term lesen
def lies(t, x, y):
    s = t.replace('·', '*').replace('x³', 'x**3').replace('y²', 'y**2').replace('lg(', 'math.log10(')
    if not re.fullmatch(r'[0-9xy*/+\-(). a-z]*', s.replace('math.log10', '')): raise ValueError(t)
    return eval(s, {'math': math, 'x': x, 'y': y})
for T in d['terme']:
    Z = T['zeilen']
    if T['regeln'] != len(Z) - 1: F('Terme: Regeln und Zeilen passen nicht', T['name'])
    for i, z in enumerate(Z):
        if i == 0:
            if any(g['p'] for g in z): F('Terme: erste Zeile mit Herkunft', T['name'])
            continue
        benutzt = set(p for g in z for p in g['p'])
        if benutzt != set(range(len(Z[i - 1]))) or any(not g['p'] for g in z): F('Terme: Glied geht verloren oder hat keine Herkunft', '%s Zeile %d' % (T['name'], i + 1))
    for w in T['werte']:
        x, y = w['x'], w['y']
        soll = [sum(g['s'] * lies(g['t'], x, y) for g in z) for z in Z]
        if any(abs(a - b) > 1e-9 for a, b in zip(soll, w['z'])): F('Terme: Wert der Zeile passt nicht zum Text', '%s x=%s y=%s' % (T['name'], x, y))
        if max(soll) - min(soll) > 1e-9: F('Terme: Zeilen nicht gleichwertig', '%s x=%s y=%s: %s' % (T['name'], x, y, soll))
        for z, gw in zip(Z, w['g']):
            if any(abs(lies(g['t'], x, y) - v) > 1e-9 for g, v in zip(z, gw)): F('Terme: Glied passt nicht zum Text', T['name'])
# 9 Schritte
for h in d['huepfer']:
    a, b = int(h['a']), int(h['b']); n = 0
    while a ** (n + 1) <= b: n += 1
    if h['ganz'] != n: F('Schritte: volle Schritte falsch', h)
    if h['rest'] is None or (h['rest'] == 0) != (a ** n == b) or not (0 <= h['rest'] < 1): F('Schritte: Rest falsch', h)
    if h['x'] is None or abs(h['x']) > 60 or abs(a ** h['x'] - b) > 1e-9 * b: F('Schritte: Logarithmus falsch', h)
# 10 Skalen
for sk in d['skalen']:
    for p in sk['P']:
        dd = sk['ri'] * (B(p['A']) - B(p['B'])) / sk['stufe']
        if B(p['d']) != dd: F('Skala: Stufen falsch', '%s %s' % (sk['name'], p)); continue
        soll = 10 ** float(dd)
        if abs(p['f'] - soll) > 1e-9 * soll: F('Skala: Faktor falsch', p)
        a = abs(dd); t = p['tex'].replace('\\,', '')
        if a == 0: ok = t == '1'
        elif a > 6: ok = t == '10^{%s}' % (int(a) if a.denominator == 1 else float(a))
        elif a.denominator == 1: ok = t == '10^{%d} = %d' % (a, 10 ** int(a))
        else:
            m = re.fullmatch(r'10\^\{([\d.]+)\} \\approx ([\d.]+)', t); ok = bool(m) and Fr(m.group(1)) == a and abs(float(m.group(2)) / 10 ** float(a) - 1) < 0.002
        if not ok: F('Skala: Faktor als Text falsch', '%s: %s' % (float(dd), p['tex']))
for c, v in d['pH']:
    if abs(10 ** (-v) - c) > 1e-12 * c + 1e-18: F('pH falsch', c)
if [x[1] for x in d['fmt']] != ['0', '1', '100\\,000', '1000', '= 0.5', '≈ 0.333', '=', '\\approx', '−2.5'] and [x[1] for x in d['fmt']] != ['0', '1.01', '100\\,000', '1000', '= 0.5', '≈ 0.333', '=', '\\approx', '−2.5']: F('Zahlformat', d['fmt'])

# Feste Zahlen in Aufträgen, Lösungen und Schritten: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def r(v, n): return ('%.*f' % (n, v)).rstrip('0').rstrip('.') if '.' in '%.*f' % (n, v) else '%.*f' % (n, v)
L = lambda a, b: log_halb(a, b)
steht('\\\\(2^x = 5\\\\) gibt \\\\(x \\\\approx %s\\\\)' % r(L(2, 5), 2), 'Lösung 1')
n = 0
while 2 ** (n + 1) <= 50: n += 1
steht('\\\\(2^%d = %d \\\\lt 50 \\\\lt %d = 2^%d\\\\)' % (n, 2 ** n, 2 ** (n + 1), n + 1), 'Lösung 1')
steht('zwischen \\\\(%d\\\\) und \\\\(%d\\\\) (genauer: \\\\(x \\\\approx %s\\\\))' % (n, n + 1, r(L(2, 50), 2)), 'Lösung 1')
steht('\\\\(2^x = 8\\\\)', 'Folie 1'); steht('\\\\(\\\\cb{x = %d}\\\\)' % round(L(2, 8)), 'Folie 1')
if exakt(2, 8) != [3, 1] or exakt(2, 10) is not None: F('Folie 1: 8 und 10', '')
steht('\\\\(\\\\log_3(81) = %d\\\\), \\\\(\\\\lg(0.01) = %d\\\\), \\\\(5^3 = %d\\\\) und \\\\(2^{-3} = \\\\tfrac{1}{%d}\\\\)' % (exakt(3, 81)[0], exakt(10, Fr(1, 100))[0], 5 ** 3, 2 ** 3), 'Lösung 2')
if 3 ** 4 != 81 or exakt(5, 125) != [3, 1] or exakt(2, Fr(1, 8)) != [-3, 1]: F('Auftrag 2', '')
steht('\\\\(%d\\\\), \\\\(%d\\\\), \\\\(%d\\\\) und \\\\(%d\\\\), denn \\\\(3^{-2} = \\\\tfrac{1}{9}\\\\)' % (exakt(7, 1)[0], exakt(7, 7)[0], exakt(2, 2 ** 10)[0], exakt(3, Fr(1, 9))[0]), 'Lösung 3')
steht('\\\\(%d\\\\), \\\\(%d\\\\) und \\\\(%d\\\\). Wegen \\\\(10^2 = 100 \\\\lt 420 \\\\lt 1000 = 10^3\\\\)' % (exakt(10, 100000)[0], exakt(10, Fr(1, 100))[0], exakt(2, 64)[0]), 'Lösung 4')
steht('\\\\(\\\\lg(420) \\\\approx %s\\\\)' % r(L(10, 420), 2), 'Lösung 4')
steht('\\\\(\\\\lg(1000) = %d\\\\), \\\\(\\\\lg(0.1) = %d\\\\)' % (exakt(10, 1000)[0], exakt(10, Fr(1, 10))[0]), 'Folie 4')
steht('\\\\(\\\\lg(500) \\\\approx %s\\\\)' % r(L(10, 500), 1), 'Folie 4'); steht('e \\\\approx %s' % r(math.e, 3), 'Folie 4')
l2, l3 = L(10, 2), L(10, 3)
steht('\\\\(\\\\lg(2) \\\\approx %s\\\\) und \\\\(\\\\lg(3) \\\\approx %s\\\\)' % (r(l2, 3), r(l3, 3)), 'Auftrag 5')
steht('\\\\approx %s\\\\). \\\\(\\\\lg(20) = \\\\lg(2) + \\\\lg(10) \\\\approx %s\\\\). \\\\(\\\\lg(12) = \\\\lg(2) + \\\\lg(2) + \\\\lg(3) \\\\approx %s\\\\)' % (r(L(10, 6), 3), r(L(10, 20), 3), r(L(10, 12), 3)), 'Lösung 5')
g2, g3 = Fr('0.301'), Fr('0.477')   # mit den gegebenen Näherungen gerechnet kommt dasselbe heraus
if [float(g2 + g3), float(g2 + 1), float(2 * g2 + g3)] != [float(r(L(10, 6), 3)), float(r(L(10, 20), 3)), float(r(L(10, 12), 3))]: F('Lösung 5: Näherungen passen nicht', '')
steht('\\\\approx %s\\\\). \\\\(\\\\lg(5) = \\\\lg(10) - \\\\lg(2) \\\\approx %s\\\\)' % (r(L(10, 8), 3), r(L(10, 5), 3)), 'Lösung 6')
steht('\\\\tfrac{1}{2}\\\\lg(2) \\\\approx %s\\\\). \\\\(\\\\lg(0.25) = -2\\\\lg(2) \\\\approx %s\\\\)' % (r(L(10, math.sqrt(2)), 3), r(L(10, 0.25), 3)), 'Lösung 6')
if [float(3 * g2), float(1 - g2), float(-2 * g2)] != [float(r(L(10, 8), 3)), float(r(L(10, 5), 3)), float(r(L(10, 0.25), 3))]: F('Lösung 6: Näherungen passen nicht', '')
steht('\\\\(u = v = 2\\\\), denn \\\\(2 + 2 = 2 \\\\cdot 2\\\\)', 'Lösung 7')
for x, y in ((2.0, 3.0), (7.5, 0.4)):
    if abs(math.log2(8 * math.sqrt(x) / y ** 2) - (3 + 0.5 * math.log2(x) - 2 * math.log2(y))) > 1e-12: F('Lösung 8: Zerlegung', '')
    if abs(2 * math.log10(x) - math.log10(y) + 2 - math.log10(100 * x * x / y)) > 1e-12: F('Lösung 8: Zusammenfassung', '')
steht('= 3 + \\\\tfrac{1}{2}\\\\log_2(x) - 2\\\\log_2(y)\\\\)', 'Lösung 8'); steht('\\\\lg\\\\!\\\\left(\\\\dfrac{100a^2}{b}\\\\right)', 'Lösung 8')
steht('\\\\(\\\\log_5(200) = \\\\dfrac{\\\\lg(200)}{\\\\lg(5)} \\\\approx %s\\\\)' % r(L(5, 200), 2), 'Lösung 9')
e9 = exakt(8, 32)
steht('= \\\\dfrac{%d\\\\lg(2)}{%d\\\\lg(2)} = \\\\dfrac{%d}{%d}\\\\)' % (exakt(2, 32)[0], exakt(2, 8)[0], e9[0], e9[1]), 'Lösung 9')
steht('\\\\(8^{%d/%d} = 2^%d = 32\\\\)' % (e9[0], e9[1], exakt(2, 32)[0]), 'Lösung 9')
steht('\\\\(c = 2.5 \\\\cdot 10^{-4}\\\\text{ mol/l}\\\\)', 'Auftrag 10')
steht('\\\\approx %s\\\\). Der Unterschied von \\\\(%d\\\\text{ dB}\\\\) sind drei Zehnerstufen' % (r(-L(10, 2.5e-4), 1), 85 - 55), 'Lösung 10')
steht('\\\\(10^3 = %d\\\\)-mal' % 10 ** ((85 - 55) // 10), 'Lösung 10')
steht('Der Ausschlag ist \\\\(%d\\\\)-mal so gross' % 10 ** (6 - 4), 'Folie 10'); steht('«\\\\(%s\\\\)-mal»' % r(6 / 4, 1), 'Folie 10')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Logarithmen: ${d.log.length} Logarithmen (Halbieren, exakte Werte mit Brüchen), ${d.leiter.length} Stellen der Leiter, ${d.schieber.length} Rechenschieber-Paare, ` +
  `${d.fehler.length} Proben der falschen Regeln, ${d.terme.reduce((s, t) => s + t.werte.length, 0)} Termproben, ${d.huepfer.length} Basiswechsel, ` +
  `${d.skalen.reduce((s, k) => s + k.P.length, 0)} Skalenpaare · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
