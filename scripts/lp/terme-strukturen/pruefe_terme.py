"""Rechnet alle Terme und Zahlen des Leitprogramms Struktur-Blick auf Terme unabhängig vom Seitenskript nach (24.12.2026).

  python3 scripts/lp/terme-strukturen/pruefe_terme.py

1. Umformer (Kapitel 2 und 4): Alle Zeilen einer Aufgabe und jede Muster-Eingabe haben an Zufallsstellen denselben
   Wert wie der Ausgangsterm (aus der gebauten Seite gelesen, Testhaken fig.__aufgaben).
2. Übungen: je Typ 300 Zufallsaufgaben (über dump.mjs aus der gebauten Seite): Soll stimmt mit einer eigenen Rechnung
   überein, jeder Fehlerkandidat weicht ab und bekommt eine Meldung.
3. Feste Rechnungen der Seite, der Clips und der PDFs: Liste FEST (linke Seite = rechte Seite) und UNGLEICH
   (Gegenbeispiele: linke Seite ≠ rechte Seite).
Gerechnet wird mit Fraction; die Terme werden mit einem eigenen kleinen Übersetzer nach Python gebracht.
"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as F
from math import isqrt

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
random.seed(11)
fehler = []


def W(x):
    """Wurzel aus einer Quadratzahl (auch als Bruch); alles andere ist hier ein Fehler."""
    x = F(x)
    z, n = isqrt(x.numerator), isqrt(x.denominator)
    assert z * z == x.numerator and n * n == x.denominator, 'keine Quadratzahl: %s' % x
    return F(z, n)


def py(t):
    t = t.replace(' ', '').replace('−', '-').replace('·', '*').replace(':', '/').replace('[', '(').replace(']', ')')
    t = re.sub(r'(?<=[0-9a-z)])(?=[a-zW(])', '*', t)
    t = re.sub(r'(?<=\))(?=[0-9])', '*', t)
    t = t.replace('W*(', 'W(').replace('^', '**')
    return re.sub(r'(\d+)', r'F(\1)', t).replace('**F(', '**int(')


def wert(t, env=None):
    try:
        return eval(py(t), {'F': F, 'int': int, 'W': W}, env or {})
    except ZeroDivisionError:
        return None


def gleichwertig(a, b, n=12):
    v = sorted(set(re.findall(r'[a-z]', a + b)))
    treffer = 0
    for _ in range(60):
        env = {x: F(random.randint(-9, 9), random.randint(1, 4)) for x in v}
        wa, wb = wert(a, env), wert(b, env)
        if wa is None or wb is None:
            continue
        if wa != wb:
            return False
        treffer += 1
        if treffer >= n:
            return True
    return treffer > 0


# ------------------------------------------------------------------ 1 · Umformer
JS = r'''
import { chromium } from 'playwright';
const b = await chromium.launch(), p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('file://' + process.argv[2]);
await p.waitForTimeout(400);
const aus = await p.evaluate(() => ['sim2', 'sim4'].map(id => document.getElementById(id).__aufgaben.map(a => ({ id, text: a.text,
  k: Object.fromEntries(Object.entries(a.k).map(([n, q]) => [n, { t: q.t || null, bsp: q.feld ? q.feld.beispiel : null, nach: q.feld ? q.feld.nach : null,
    w: (q.w || []).map(w => w[1]) }])) }))).flat());
console.log(JSON.stringify(aus));
await b.close();
'''
tmp = HIER + '_umformer.mjs'
open(tmp, 'w').write(JS)
try:
    r = subprocess.run(['node', tmp, R + 'leitprogramme/terme-strukturen.html'], capture_output=True, text=True, cwd=R)
finally:
    os.remove(tmp)
if r.returncode:
    sys.exit(r.stderr[-1500:])
n_zeilen = 0
for A in json.loads(r.stdout.strip().splitlines()[-1]):
    start = A['k']['a']['t']
    for name, q in A['k'].items():
        if q['t']:
            n_zeilen += 1
            if not gleichwertig(start, q['t']):
                fehler.append('Umformer %s «%s»: Zeile %s (%s) ist nicht gleichwertig zu %s' % (A['id'], A['text'][:40], name, q['t'], start))
        if q['bsp']:
            b = q['bsp']
            e = b.get('t') or b.get('q') or ('(%s)/(%s)' % (b['z'], b['n']))
            n_zeilen += 1
            if not gleichwertig(start, e):
                fehler.append('Umformer %s «%s»: Muster-Eingabe %s (%s) ist nicht gleichwertig zu %s' % (A['id'], A['text'][:40], name, e, start))
            if q['nach'] not in A['k']:
                fehler.append('Umformer %s: Feld in %s führt zu unbekanntem Knoten %s' % (A['id'], name, q['nach']))
        for ziel in q['w']:
            if not ziel.startswith('!') and ziel not in A['k']:
                fehler.append('Umformer %s: Knopf in %s führt zu unbekanntem Knoten %s' % (A['id'], name, ziel))
print('Umformer: %d Zeilen und Muster-Eingaben geprüft' % n_zeilen)

# ------------------------------------------------------------------ 2 · Übungen
r = subprocess.run(['node', HIER + 'dump.mjs', '300', '--json'], capture_output=True, text=True, cwd=R)
if r.returncode:
    sys.exit(r.stderr[-1500:])
je = {}
for A in json.loads(r.stdout.strip().splitlines()[-1]):
    typ, term, soll = A['typ'], A['term'], A['soll']
    je[typ] = je.get(typ, 0) + 1
    ok = True
    if typ in ('potenz-produkt', 'baustein-binom', 'klammer-baustein'):
        ok = gleichwertig(term, soll['t'])
        falsch = [f[0]['t'] for f in A['fehler']]
        for k in falsch:
            if gleichwertig(term, k):
                fehler.append('%s %s: Fehlerkandidat %s ist richtig' % (typ, term, k))
    elif typ == 'kuerzen-struktur':
        ok = gleichwertig(term, '(%s)/(%s)' % (soll['z'], soll['n']))
        for f in A['fehler']:
            if gleichwertig(term, '(%s)/(%s)' % (f[0]['z'], f[0]['n'])):
                fehler.append('%s %s: Fehlerkandidat %s ist richtig' % (typ, term, f[0]))
    elif typ == 'gegenbeispiel':
        m = re.search(r'a = (\d+)\\\) und \\\(b = (\d+)', A['text'])
        a, b = int(m.group(1)), int(m.group(2))
        if 'sqrt{a + b}' in A['text']:
            l, r_ = W(a + b), W(a) + W(b)
        elif 'sqrt{a - b}' in A['text']:
            l, r_ = W(a - b), W(a) - W(b)
        elif '(a + b)^2' in A['text']:
            l, r_ = (a + b) ** 2, a * a + b * b
        else:
            l, r_ = (a - b) ** 2, a * a - b * b
        ok = F(soll['l']) == l and F(soll['r']) == r_ and wert(term) == l
        if l == r_:
            fehler.append('gegenbeispiel %s: kein Gegenbeispiel, beide Seiten %s' % (term, l))
    elif typ in ('wurzel-struktur', 'binom3-kopf', 'quadrat-kopf', 'diff-quadrate'):
        ok = wert(term) == F(soll['w'])
    elif typ == 'mittelglied':
        k = int(soll['k'])
        m = re.match(r'(\d*)([a-z])\^2 \+ (\d+)([a-z]{2}) \+ (\d*)([a-z])\^2$', term)
        p2, q2 = int(m.group(1) or 1), int(m.group(5) or 1)
        ok = int(m.group(3)) == k and k * k == 4 * p2 * q2 and gleichwertig(term, '(%d%s+%d%s)^2' % (isqrt(p2), m.group(2), isqrt(q2), m.group(6)))
    elif typ == 'doppelbruch':
        ok = wert(term) == wert(soll['q']) and F(wert(soll['q'])) == F(*[int(x) for x in (soll['q'] + '/1').split('/')[:2]])
        z, n_ = [int(x) for x in (soll['q'] + '/1').split('/')[:2]]
        if F(z, n_).denominator != n_:
            fehler.append('doppelbruch %s: Soll %s ist nicht gekürzt' % (term, soll['q']))
    else:
        fehler.append('unbekannter Typ ' + typ)
    if not ok:
        fehler.append('%s %s: Soll %s stimmt nicht' % (typ, term, soll))
    for f in A['fehler']:
        if not f[1] or len(f[1]) < 8:
            fehler.append('%s %s: Fehlerkandidat %s ohne Meldung' % (typ, term, f[0]))
        if typ not in ('potenz-produkt', 'baustein-binom', 'klammer-baustein', 'kuerzen-struktur') and f[0] == soll:
            fehler.append('%s %s: Fehlerkandidat gleich Soll' % (typ, term))
print('Übungen: ' + ', '.join('%s %d' % kv for kv in sorted(je.items())))

# ------------------------------------------------------------------ 3 · feste Rechnungen
FEST = [
    # Vortest
    ('2*(-3)^2-(-3)', '21'), ('(x+5)^2', 'x^2+10x+25'), ('(2x-3)(2x+3)', '4x^2-9'), ('6x^2+15x', '3x(2x+5)'), ('x^2-81', '(x+9)(x-9)'),
    ('2/3+1/4', '11/12'), ('(3/5)/(9/10)', '2/3'), ('W(49)', '7'),
    # Kapitel 1: Clip, Simulation, Festhalten, Aufgaben
    ('(2*3)^2', '36'), ('3^2*2^2', '36'), ('(2+3)^2', '25'), ('2^2+3^2', '13'), ('2*2*3', '12'), ('W(9*16)', '12'), ('W(9+16)', '5'), ('W(9)+W(16)', '7'),
    ('(a*b)^2', 'a^2*b^2'), ('(2x)^3', '8x^3'), ('(a+b)^2', 'a^2+2ab+b^2'), ('W(36+64)', '10'), ('W(36)+W(64)', '14'), ('6*8', '48'),
    ('(0+5)^2', '0^2+5^2'), ('(1+5)^2', '36'), ('1^2+5^2', '26'),
    ('(3+5)^2', '64'), ('3^2+5^2', '34'), ('64-34', '30'), ('W(4*9)', '6'), ('W(4)*W(9)', '6'), ('(5-5)^2', '5^2-5^2'), ('(5-2)^2', '9'), ('5^2-2^2', '21'),
    ('(5xy)^2', '25x^2y^2'), ('W(49*81)', '63'), ('W(16*25)', '20'), 
    ('(a+b)(a+b)', 'a^2+ab+ba+b^2'),
    # Kapitel 2
    ('(2x+3y)^2', '4x^2+12xy+9y^2'), ('2*2x*3y', '12xy'), ('9a^2-4b^2', '(3a+2b)(3a-2b)'), ('(x+1)^2-9', '(x+4)(x-2)'),
    ('x^2+10xy+25y^2', '(x+5y)^2'), ('49a^2-4b^2', '(7a+2b)(7a-2b)'), ('9x^2+12xy+4y^2', '(3x+2y)^2'), ('(x+3)^2-16', '(x+7)(x-1)'),
    ('25x^2-20xy+4y^2', '(5x-2y)^2'), ('16a^2-49b^2', '(4a+7b)(4a-7b)'), ('(3x+4y)^2', '9x^2+24xy+16y^2'), 
    ('2x^3-8xy^2', '2x(x+2y)(x-2y)'), 
    ('9x^2+30xy+25y^2', '(3x+5y)^2'), ('2*2x*3y', '12xy'), 
    ('36x^2-25y^2', '(6x+5y)(6x-5y)'), ('(2a-7b)^2', '4a^2-28ab+49b^2'),
    ('(5x+y)(5x-y)', '25x^2-y^2'), ('a^2+10ab+25b^2', '(a+5b)^2'), 
    ('x^2+6xy+9y^2', '(x+3y)^2'), 
    # Kapitel 3
    ('17*23', '391'), ('20^2-3^2', '391'), ('65^2-35^2', '3000'), ('100*30', '3000'), ('25*16+25*4', '500'), ('13^2-9', '160'), ('16*10', '160'),
    ('28*32', '896'), ('47*53', '2491'), ('12*37+12*63', '1200'), ('104^2-16', '10800'), ('104^2', '10816'), ('108*100', '10800'),
    ('18*22', '396'), ('900-16', '26*34'), ('50^2-2^2', '2496'), ('15^2-2^2', '221'), ('13*17', '221'),
    ('61^2', '3721'), ('3600+120+1', '3721'), ('79^2', '6241'), ('6400-160+1', '6241'), ('75^2-25^2', '5000'), ('18*24', '432'), ('21^2-3^2', '432'),
    ('14*46+14*54', '1400'), ('52^2', '2704'), ('98^2', '9604'), ('85^2-15^2', '7000'), 
    ('(12/10)^2-(8/10)^2', '8/10'), ('2*(4/10)', '8/10'), ('(144/100)-(64/100)', '8/10'), ('(n-1)(n+1)', 'n^2-1'), ('29*31', '899'), ('199*201', '39999'),
    # Kapitel 4
    ('(6x+9)/3', '2x+3'), ('(6+6)/6', '2'), ('(1/2+1/3)/(1/6)', '5'), ('1/2+1/3', '5/6'),
    ('(4x+8)/4', 'x+2'), ('(2/3+1/6)/(5/12)', '2'), ('2/3+1/6', '5/6'), ('(5/6)*(12/5)', '2'), 
    ('(4x^2-12xy+9y^2)/(4x^2-9y^2)', '(2x-3y)/(2x+3y)'), ('(6a+9b)/(4a^2-9b^2)', '3/(2a-3b)'),
    ('(6*2+9)/(4*4-9)', '3'), ('(3/4-1/2)/(3/8)', '2/3'), ('(1/4)*(8/3)', '2/3'), ('(6-4)/3', '2/3'), ('((x+2)^2-4)/x', 'x+4'), ('(1+1/x)/(1-1/x)', '(x+1)/(x-1)'),
    ('(1+1/2)/(1-1/2)', '3'), ('(12a+18b)/6', '2a+3b'), ('(x^2-25)/(2x+10)', '(x-5)/2'), ('(3/4+1/8)/(7/16)', '2'), ('(2/3-1/2)/(5/6-1/2)', '1/2'),
    ('(a^2-2ab+b^2)/(a^2-b^2)', '(a-b)/(a+b)'), 
    ('(1-1/x^2)/(1+1/x)', '(x-1)/x'), ('(3/4)/(3/2)', '1/2'),
    # Gesamttest und Bewertungspaket
    ('(1+7)^2', '64'), ('1+49', '50'), ('(x+7)^2', 'x^2+14x+49'), ('W(25-9)', '4'), ('W(25)-W(9)', '2'), 
    ('49x^2-28xy+4y^2', '(7x-2y)^2'), ('81a^2-16b^2', '(9a+4b)(9a-4b)'), ('(2x+1)^2-36', '(2x+7)(2x-5)'), ('(2x+1)^2-36', '4x^2+4x-35'),
    ('38*42', '1596'), ('103^2', '10609'), ('15*27+15*73', '1500'), ('95^2-25', '9000'), ('95^2', '9025'),
    ('(13/2)^2-(7/2)^2', '30'), ('(13/2+7/2)*(13/2-7/2)', '30'), ('(169/4)-(49/4)', '30'), ('(13/2-7/2)^2', '9'),
    ('(x^2+6x+9)/(3x+9)', '(x+3)/3'), ('(4+12+9)/(6+9)', '5/3'), ('(2+3)/3', '5/3'), ('(2/3+1/2)/(7/9)', '3/2'), ('2/3+1/2', '7/6'), ('(3/5)*(9/7)', '27/35'), ('(7/6)*(7/9)', '49/54'),
    ('(7/6)*(9/7)', '63/42'),
    # Nach der Prüfung vom 24.12.2026 geänderte und neue feste Rechnungen (Seite, Clips, PDFs)
    ('W(144)', '12'), ('(2x)^4', '16x^4'), ('(2x/3)^2', '4x^2/9'), ('W((-4)*(-9))', '6'), ('W(25+144)', '13'), ('5+12', '17'), ('(6ab)^2', '36a^2b^2'),
    ('(3a/4)^2', '9a^2/16'), ('W(81+144)', '15'), ('9+12', '21'), ('W(100-36)', '8'), ('(3*2)^3', '216'), ('3*2^3', '24'), ('(3a)^3', '27a^3'),
    ('(8+15)^2', '529'), ('W(64+225)', '17'), ('W(64)+W(225)', '23'), ('(4*10)^2', '1600'), ('4^2*10^2', '1600'),
    ('(1+2)^2', '9'), ('1^2+2^2', '5'), ('(5x)^2', '25x^2'),
    ('(2x+3)^2-16', '(2x+7)(2x-1)'), ('25-(x+2)^2', '(x+7)(3-x)'), ('25-(x+2)^2', '-x^2-4x+21'), ('(5+x+2)(5-x-2)', '(x+7)(3-x)'),
    ('(2a+b)^2-(a-b)^2', '3a(a+2b)'), ('(2a+b)^2-(a-b)^2', '3a^2+6ab'), ('(2*3+1)^2-(3-1)^2', '45'), ('3*3^2', '27'),
    ('(x+y)^2+2(x+y)+1', '(x+y+1)^2'), ('(3*2+4*1)^2', '100'), ('9*2^2+16*1^2', '52'),
    ('4a^2-20ab+25b^2', '(2a-5b)^2'), ('121a^2-64b^2', '(11a+8b)(11a-8b)'), ('2^2+5*2*1+25*1^2', '39'), ('(2+5*1)^2', '49'),
    ('(x-4)^2-9y^2', '(x-4+3y)(x-4-3y)'), ('(6-4)^2-9*2^2', '-32'), ('(6-4+3*2)*(6-4-3*2)', '-32'),
    ('x^2+6x+9', '(x+3)^2'), ('97^2+6*97+9', '10000'), ('94*106', '9964'), ('71*69', '4899'), ('(15/2)^2-(5/2)^2', '50'), ('(225/4)-(25/4)', '50'),
    ('(x^2-4)/(2x-4)', '(x+2)/2'), ('(16-4)/(8-4)', '3'), ('(4+2)/2', '3'), ('4/2-1', '1'), ('(2+4)/(3+4)', '6/7'),
    ('(25-20+4)/(25-4)', '3/7'), ('(5-2)/(5+2)', '3/7'), ('(2+5)/(5+5)', '7/10'), ('(x^2-4x)/(x-4)', 'x'), ('(25-20)/(5-4)', '5'),
    ('(1/6)/(5/12)+2/3', '16/15'), ('(16-24+9)/(16-9)', '1/7'), ('(-24+9)/(-9)', '5/3'), ('(3+2)/1', '5'),
    ('(2xy)^3', '8x^3y^3'), ('W(36*121)', '66'), ('W(9-9)', 'W(9)-W(9)'), ('(3a-5b)^2', '9a^2-30ab+25b^2'), ('9x^2-25y^2', '(3x+5y)(3x-5y)'),
    ('9*4-25', '11'), ('(6-5)^2', '1'), ('9*25-25*9', '(15-15)^2'), ('38*40+38*2', '1596'), ('40*42-2*42', '1596'), ('103*100+103*3', '10609'),
    ('(100-5)^2-25', '9000'), ('(4+12)/6', '8/3'), ('(12+9)/14', '3/2'),
]
UNGLEICH = [('(a+b)^2', 'a^2+b^2'), ('(a-b)^2', 'a^2-b^2'), ('4x^2+6xy+9y^2', '(2x+3y)^2'), ('a^2+5ab+25b^2', '(a+5b)^2'), ('9x^2-25y^2', '(3x-5y)^2'), ('(x^2-4)/(2x-4)', 'x/2-1'), ('(x^2-4x)/(x-4)', '0'), ('(3a)^3', '3a^3'), ('(2a+b)^2-(a-b)^2', '3a^2'),
            ('(x+6)/6', 'x'), ('(6x+9)/3', '2x+9'), ('(a+c)/(b+c)', 'a/b'), ('(x+5)/(y+5)', 'x/y'), ('(5x)^2', '5x^2'), ('(6ab)^2', '6a^2b^2'), ('75^2-25^2', '50^2'),
            ('(1+1/x)/(1-1/x)', '1'), ('(x+7)^2', 'x^2+49')]
for l, r_ in FEST:
    if not gleichwertig(l, r_):
        fehler.append('FEST: %s ist nicht %s (Werte z. B. %s | %s)' % (l, r_, wert(l, {c: F(2) for c in 'abcnxy'}), wert(r_, {c: F(2) for c in 'abcnxy'})))
for l, r_ in UNGLEICH:
    if gleichwertig(l, r_):
        fehler.append('UNGLEICH: %s ist doch gleichwertig zu %s' % (l, r_))
print('Feste Rechnungen: %d Gleichungen, %d Ungleichungen' % (len(FEST), len(UNGLEICH)))
for f in fehler[:40]:
    print('[FEHLER]', f)
print('\n%d Problem(e).' % len(fehler) if fehler else '\nALLE RECHNUNGEN BESTANDEN')
sys.exit(1 if fehler else 0)
