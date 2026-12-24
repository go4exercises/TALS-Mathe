"""Rechnet alle Terme des Leitprogramms Algebraische Terme unabhängig vom Seitenskript nach (24.12.2026).

  python3 scripts/lp/algebraische-terme/pruefe_terme.py

1. Umformer: Alle Zeilen einer Aufgabe und jede Muster-Eingabe haben an Zufallsstellen denselben Wert wie der
   Ausgangsterm; die Definitionsmenge D schliesst genau die Zahlen aus, an denen der Ausgangsterm nicht definiert ist.
2. Übungen: je Typ 300 Zufallsaufgaben (über dump.mjs aus der gebauten Seite): Soll gleichwertig zum Aufgabenterm,
   jeder Fehlerkandidat nicht; Brüche vollständig gekürzt (Zähler und Nenner ohne gemeinsame Nullstelle; ein
   gemeinsamer Zahlfaktor ist ausgeschlossen, weil Zähler oder Nenner stets den Leitkoeffizienten 1 hat);
   Definitionsmenge durch Einsetzen aller ganzen Zahlen von −15 bis 15.
3. Feste Rechnungen der Seite, der Clips und der PDFs: Liste FEST (linke Seite = rechte Seite).
Gerechnet wird mit Fraction; die Terme werden mit einem eigenen kleinen Übersetzer nach Python gebracht.
"""
import json
import os
import random
import re
import subprocess
import sys
from fractions import Fraction as F
from math import gcd

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
random.seed(13)
fehler = []


def py(t):
    t = t.replace(' ', '').replace('−', '-').replace('·', '*').replace(':', '/').replace('[', '(').replace(']', ')')
    t = re.sub(r'(?<=[0-9a-z)])(?=[a-z(])', '*', t)
    t = re.sub(r'(?<=\))(?=[0-9])', '*', t)
    t = t.replace('^', '**')
    return re.sub(r'(\d+)', r'F(\1)', t).replace('**F(', '**int(')


def wert(t, env):
    try:
        return eval(py(t), {'F': F, 'int': int}, env)
    except ZeroDivisionError:
        return None


def stellen(n=8):
    aus = []
    for _ in range(n):
        aus.append({v: F(random.randint(-40, 40), random.choice([1, 1, 3, 7, 11])) + F(1, 13) for v in 'abxy'})
    return aus


def gleich(s, t):
    treffer = 0
    for env in stellen():
        a, b = wert(s, env), wert(t, env)
        if a is None or b is None:
            continue
        treffer += 1
        if a != b:
            return False
    assert treffer >= 4, (s, t)
    return True


def luecken(t, bereich=range(-15, 16)):
    return sorted(x for x in bereich if wert(t, {'x': F(x)}) is None)


daten = json.loads(subprocess.run(['node', HIER + 'dump.mjs', '300'], capture_output=True, text=True, check=True).stdout)

# 1. Umformer
nk = 0
for A in daten['umformer']:
    wo = '%s A%d' % (A['sim'], A['nr'])
    start = A['knoten']['a']['t']
    for kid, K in A['knoten'].items():
        nk += 1
        if K['t'] and not gleich(start, K['t']):
            fehler.append('%s Knoten %s: %s ist nicht gleichwertig zu %s' % (wo, kid, K['t'], start))
        bsp = K['beispiel']
        if bsp and 't' in bsp and not gleich(start, bsp['t']):
            fehler.append('%s Knoten %s: Muster %s' % (wo, kid, bsp['t']))
        if bsp and 'z' in bsp:
            if not gleich(start, '(%s)/(%s)' % (bsp['z'], bsp['n'])):
                fehler.append('%s Knoten %s: Musterbruch %s / %s' % (wo, kid, bsp['z'], bsp['n']))
            gemeinsam = [x for x in range(-15, 16) if wert(bsp['z'], {'x': F(x)}) == 0 and wert(bsp['n'], {'x': F(x)}) == 0]
            if gemeinsam:
                fehler.append('%s Knoten %s: Musterbruch nicht gekürzt (%s)' % (wo, kid, gemeinsam))
        if bsp and 'd' in bsp:
            d = sorted(int(v) for v in bsp['d'].split(';'))
            if d != luecken(start) or d != sorted(A['D']):
                fehler.append('%s Knoten %s: D %s, nachgerechnet %s, Aufgabe %s' % (wo, kid, d, luecken(start), A['D']))
        if bsp and 'r' in bsp:
            ziel = [k for k in A['knoten'].values() if k['ende']][0]['t']
            if not gleich(ziel, '(x+(%s))(x+(%s))' % (bsp['r'], bsp['s'])):
                fehler.append('%s Knoten %s: Zahlenpaar %s' % (wo, kid, bsp))
    if A['D'] is not None and sorted(A['D']) != luecken(start):
        fehler.append('%s: D %s, nachgerechnet %s' % (wo, A['D'], luecken(start)))
print('Umformer: %d Aufgaben, %d Knoten nachgerechnet' % (len(daten['umformer']), nk))

# 2. Übungen
for typ, liste in daten['uebungen'].items():
    n_f = 0
    for A in liste:
        s = A['soll']
        if 't' in s:
            soll = s['t']
            if not gleich(A['term'], soll):
                fehler.append('%s: %s ≠ %s' % (typ, A['term'], soll))
            for f in A['falsch']:
                n_f += 1
                if gleich(A['term'], f['t']):
                    fehler.append('%s: Fehlerkandidat %s ist richtig für %s' % (typ, f['t'], A['term']))
        elif 'z' in s:
            if not gleich(A['term'], '(%s)/(%s)' % (s['z'], s['n'])):
                fehler.append('%s: %s ≠ %s / %s' % (typ, A['term'], s['z'], s['n']))
            if [x for x in range(-15, 16) if wert(s['z'], {'x': F(x)}) == 0 and wert(s['n'], {'x': F(x)}) == 0]:
                fehler.append('%s: %s / %s nicht gekürzt' % (typ, s['z'], s['n']))
            for f in A['falsch']:
                n_f += 1
                if gleich(A['term'], '(%s)/(%s)' % (f['z'], f['n'])):
                    fehler.append('%s: Fehlerkandidat %s / %s ist richtig für %s' % (typ, f['z'], f['n'], A['term']))
        elif 'd' in s:
            d = sorted(int(v) for v in s['d'].split(';'))
            if d != luecken(A['term']):
                fehler.append('%s: D von %s ist %s, nicht %s' % (typ, A['term'], luecken(A['term']), d))
            for f in A['falsch']:
                n_f += 1
                if sorted(set(int(v) for v in f['d'].split(';'))) == d:
                    fehler.append('%s: Fehlerkandidat %s ist richtig für %s' % (typ, f['d'], A['term']))
    print('Übung %-18s %d Aufgaben, %d Fehlerkandidaten nachgerechnet' % (typ, len(liste), n_f))

# 3. Feste Rechnungen (Seite: Festhalten, Aufgaben, Vortest · Clips · Gesamttest). Je Eintrag: alle Terme gleichwertig.
FEST = [
    # nach der Prüfung vom 24.12.2026: neue Aufgaben 3e, Festhalten Kapitel 2, Gesamttest G2(b), G2(c), G3(b), G6(b)
    ['(x+1)^2', 'x^2+2x+1'], ['(2x-3)^2', '4x^2-12x+9'], ['(2x+1)^2', '4x^2+4x+1'], ['(2x+1)(2x-1)', '4x^2-1'],
    ['(2x+1)^2-(2x+1)(2x-1)', '4x^2+4x+1-(4x^2-1)', '4x+2'], ['x^2+10x+16', '(x+2)(x+8)'], ['(x+5)^2', 'x^2+10x+25'],
    ['2/(x-3)-12/(x^2-9)', '(2(x+3)-12)/((x+3)(x-3))', '(2x-6)/((x+3)(x-3))', '2/(x+3)'],
    ['(x+2)(3x-3)', '3x^2+3x-6'], ['(x-1)(x^2-4)', 'x^3-x^2-4x+4'], ['(x+4)^2', 'x^2+8x+16'],
    ['4x^2+4x+1-4x^2-1', '4x'], ['2(x-3)-12', '2x-18'], ['2(x+3)+12', '2x+18'],
    # Clips (clips.py) und Fehlerwerte des Bewertungspakets
    ['2x+3+x+1', '3x+4'], ['5x+3-2x+7', '3x+10'], ['9-(4x-6)', '9-4x+6', '15-4x'], ['3(x+2)', '3x+6'], ['-2(x-5)', '-2x+10'],
    ['3x+5+4x-2', '7x+3'], ['6-(2x-4)', '6-2x+4', '10-2x'], ['4(x+3)', '4x+12'], ['2(x+3)', '2x+6'],
    ['(x+2)(x+3)', 'x^2+3x+2x+6', 'x^2+5x+6'], ['(x+3)^2', 'x^2+6x+9'], ['(3a+4)(3a-4)', '9a^2-16'],
    ['(x+1)(x+4)', 'x^2+5x+4'], ['(x+4)^2', 'x^2+8x+16'], ['(3x-1)^2', '9x^2-6x+1'], ['(x+5)(x-5)', 'x^2-25'],
    ['6x+9', '3(2x+3)'], ['x^2-49', '(x+7)(x-7)'], ['12x^2-8x', '4x(3x-2)'], ['x^2-81', '(x+9)(x-9)'],
    ['x^2+7x+12', '(x+3)(x+4)'], ['(x-9)^2', 'x^2-18x+81'], ['(x-2)^2', 'x^2-4x+4'],
    ['(x/(x+1))*((x^2-1)/(2x))', '(x-1)/2'], ['(x^2-4)/(x^2+2x)', '(x-2)/x'], ['(x/3):(x^2/6)', '2/x'],
    ['2x/(x^2-4)-1/(x-2)', '(2x-(x+2))/((x+2)(x-2))', '1/(x+2)'], ['5(x-1)-2(x+1)', '5x-5-2x-2', '3x-7'], ['(x+1)(x-3)', 'x^2-2x-3'],
    ['6x-3-4x-5', '2x-8'], ['2a-(-a-3)', '3a+3'], ['(x-2)(x+4)', 'x^2+2x-8'], ['(2x+10)(x-5)', '2x^2-50'],
    ['((x-2)/(x+3))*((2x+6)/(x^2-4))', '2/(x+2)'], ['4(x+1)-2(x-3)', '2x+10'], ['4x-12-2x+2', '2x-10'],
    # Festhalten
    ['4x^2+3x-x^2+2x-5', '3x^2+5x-5'], ['5-(3x-2)', '5-3x+2', '7-3x'], ['2(3x-4)', '6x-8'],
    ['(2x-5)^2', '4x^2-20x+25'], ['-(x-1)(x+1)', '-(x^2-1)', '-x^2+1'],
    ['6x^2+9x', '3x(2x+3)'], ['2x^3-18x', '2x(x^2-9)', '2x(x+3)(x-3)'], ['3(x^2-4)', '3(x+2)(x-2)'],
    ['(x^2-9)/(x^2+6x+9)', '((x+3)(x-3))/((x+3)^2)', '(x-3)/(x+3)'],
    ['3/(x-2)+2/(x+2)', '(3(x+2)+2(x-2))/((x-2)(x+2))', '(5x+2)/((x-2)(x+2))'],
    # Aufgaben Kapitel 1
    ['6x-5+2x+9', '6x+2x-5+9', '8x+4'], ['2x^2+7x-5x^2-x+4', '2x^2-5x^2+7x-x+4', '-3x^2+6x+4'],
    ['12-(5x+4)', '12-5x-4', '8-5x'], ['6x-(2x-7)', '6x-2x+7', '4x+7'], ['4(2x-1)-3(x+2)', '8x-4-3x-6', '5x-10'],
    ['7-(2x-3)', '7-2x+3', '10-2x'], ['3a-[2a-(5-a)]', '3a-[2a-5+a]', '3a-[3a-5]', '3a-3a+5', '5'],
    ['2(3x+2)+2(x-1)', '6x+4+2x-2', '8x+2'],
    # Aufgaben Kapitel 2
    ['(x+4)(x-6)', 'x^2-6x+4x-24', 'x^2-2x-24'], ['(3x+2)(x-5)', '3x^2-15x+2x-10', '3x^2-13x-10'],
    ['(x-7)^2', 'x^2-14x+49'], ['(5x+2)^2', '25x^2+20x+4'], ['(2x+7)(2x-7)', '4x^2-49'], ['(x+5)^2', 'x^2+10x+25'],
    ['(x+3)^2-(x-3)^2', 'x^2+6x+9-(x^2-6x+9)', 'x^2+6x+9-x^2+6x-9', '12x'], ['(x+4)(x+2)', 'x^2+4x+2x+8', 'x^2+6x+8'],
    # Aufgaben Kapitel 3
    ['8x^2+12x', '4x(2x+3)'], ['10x^3-15x^2', '5x^2(2x-3)'], ['x^2-36', '(x+6)(x-6)'], ['4x^2-25', '(2x+5)(2x-5)'],
    ['x^2-12x+36', '(x-6)^2'], ['x^2+9x+20', '(x+4)(x+5)'], ['x^2-3x-10', '(x+2)(x-5)'], ['x^2-8x+15', '(x-3)(x-5)'],
    ['5x^2-45', '5(x^2-9)', '5(x+3)(x-3)'], ['2x^3-4x^2-30x', '2x(x^2-2x-15)', '2x(x+3)(x-5)'], ['(x+3)^2', 'x^2+6x+9'],
    ['7x^2-14x', '7x(x-2)'], ['x^2-100', '(x+10)(x-10)'], ['x^2+3x-18', '(x+6)(x-3)'], ['x^2-16x+64', '(x-8)^2'],
    # Aufgaben Kapitel 4
    ['(x^2-16)/(x^2+4x)', '((x+4)(x-4))/(x(x+4))', '(x-4)/x'], ['(2x+6)/(x^2-9)', '(2(x+3))/((x+3)(x-3))', '2/(x-3)'],
    ['((x^2-9)/(2x))*((4x^2)/(x-3))', '((x+3)(x-3)*4x^2)/(2x*(x-3))', '2x(x+3)'],
    ['((x-3)/(x+1)):((x^2-9)/(2x+2))', '((x-3)/(x+1))*((2(x+1))/((x+3)(x-3)))', '2/(x+3)'],
    # Aufgaben Kapitel 5
    ['3/(x+1)+2/(x-2)', '(3(x-2)+2(x+1))/((x+1)(x-2))', '(3x-6+2x+2)/((x+1)(x-2))', '(5x-4)/((x+1)(x-2))'],
    ['4/(x-1)-3/(x+2)', '(4(x+2)-3(x-1))/((x-1)(x+2))', '(4x+8-3x+3)/((x-1)(x+2))', '(x+11)/((x-1)(x+2))'],
    ['8/(x^2-16)+1/(x+4)', '(8+(x-4))/((x+4)(x-4))', '(x+4)/((x+4)(x-4))', '1/(x-4)'],
    ['1/x+1/(x+2)', '((x+2)+x)/(x(x+2))', '(2x+2)/(x(x+2))'],
    ['x/(x-2)-4/(x^2-2x)', '(x*x-4)/(x(x-2))', '((x+2)(x-2))/(x(x-2))', '(x+2)/x'],
    # Gesamttest
    ['3(2x-1)-(4x-5)', '6x-3-4x+5', '2x+2'], ['2a-[a-(3-2a)]', '2a-[a-3+2a]', '2a-[3a-3]', '2a-3a+3', '-a+3'],
    ['(2x-3)(x+5)', '2x^2+10x-3x-15', '2x^2+7x-15'], ['(3x-4)^2', '9x^2-24x+16'],
    ['(x+5)^2-(x+5)(x-5)', 'x^2+10x+25-(x^2-25)', 'x^2+10x+25-x^2+25', '10x+50'],
    ['9x^2-6x', '3x(3x-2)'], ['x^2-2x-8', '(x+2)(x-4)'], ['x^2+8x+16', '(x+4)^2'], ['2x^2-50', '2(x^2-25)', '2(x+5)(x-5)'],
    ['(x^2-4)/(x^2-4x+4)', '((x+2)(x-2))/((x-2)^2)', '(x+2)/(x-2)'],
    ['((x+3)/(x-2)):((2x+6)/(x^2-4))', '((x+3)/(x-2))*(((x+2)(x-2))/(2(x+3)))', '(x+2)/2'],
    ['2/(x-1)+3/(x+2)', '(2(x+2)+3(x-1))/((x-1)(x+2))', '(2x+4+3x-3)/((x-1)(x+2))', '(5x+1)/((x-1)(x+2))'],
    ['4/(x+1)-2/(x-3)', '(4(x-3)-2(x+1))/((x+1)(x-3))', '(4x-12-2x-2)/((x+1)(x-3))', '(2x-14)/((x+1)(x-3))', '(2(x-7))/((x+1)(x-3))'],
]
ZAHLEN = [  # (Ausdruck in Python, Wert)
    ('21**2', 441), ('400+40+1', 441), ('19*21', 399), ('F(1+10,1+5)', F(11, 6)), ('2**2+1', 5), ('(2+1)**2', 9),
    ('(2*1-3)**2', 1), ('4*1**2-9', -5), ('4-12+9', 1), ('2*4', 8), ('2+8', 10), ('5**2', 25), ('4**2', 16),
    ('10-(4-1)', 7), ('10-4+1', 7), ('2*(1+3)', 8), ('2*1+3', 5), ('6-(2*1-4)', 8), ('10-2*1', 8), ('F(0+6,0+2)', 3), ('F(2+6,2+2)', 2),
    ('F(6+6,6+2)', F(3, 2)), ('F(4+8,4+4)', F(3, 2)), ('F(1,2)+F(1,3)', F(5, 6)), ('F(1,4)+F(1,6)', F(5, 12)), ('F(6,5)-1', F(1, 5)),
    ('F(2*3,3**2-4)-F(1,3-2)', F(1, 5)), ('F(1,3+2)', F(1, 5)), ('(1+4)**2', 25), ('1+16', 17), ('5*(-5)', -25), ('0-10*0+25', 25),
    ('7-3*(2-5)', 16), ('-2**2+(-2)**2', 0), ('F(3,4)+F(1,6)', F(11, 12)), ('F(2,3)*F(9,4)', F(3, 2)), ('gcd(12,18)', 6),
    ('F(2+6,2+10)', F(2, 3)), ('F(6,10)', F(3, 5)), ('41**2', 1681), ('39*41', 1599), ('7-(2*1-3)', 8), ('4-2*1', 2),
    ('(1+5)**2', 36), ('1+25', 26), ('(3+4)**2', 49), ('3**2+4**2', 25), ('F(1+6,1+2)', F(7, 3)), ('1+F(1,3)', F(4, 3)),
    ('F(2,2*1+2)', F(1, 2)), ('F(2*1+2,1*(1+2))', F(4, 3)), ('(1**2-9)/F(1**2+3*1)', -2), ('F(-9,3)', -3),
    ('7*2+4', 18), ('11*2', 22), ('8-(3-5)', 10), ('8-3-5', 0),
]
for kette in FEST:
    for t in kette[1:]:
        if not gleich(kette[0], t):
            fehler.append('FEST: %s ≠ %s' % (kette[0], t))
for ausdruck, soll in ZAHLEN:
    if eval(ausdruck, {'F': F, 'gcd': gcd}) != soll:
        fehler.append('ZAHL: %s ist nicht %s' % (ausdruck, soll))
# Definitionsmengen der Aufgaben, Clips und des Gesamttests
DMENGEN = [('(x+1)/(x^2-9)', [-3, 3]), ('5/(x^2-4)', [-2, 2]),
           ('(x+1)/(x^2-16)', [-4, 4]), ('5/(x^2+4x)', [-4, 0]), ('(x^2-16)/(x^2+4x)', [-4, 0]), ('(2x+6)/(x^2-9)', [-3, 3]),
           ('((x^2-9)/(2x))*((4x^2)/(x-3))', [0, 3]), ('((x-3)/(x+1)):((x^2-9)/(2x+2))', [-3, -1, 3]),
           ('8/(x^2-16)+1/(x+4)', [-4, 4]), ('x/(x-2)-4/(x^2-2x)', [0, 2]), ('(x^2-9)/(x^2+6x+9)', [-3]),
           ('(x^2-4)/(x^2-4x+4)', [2]), ('((x+3)/(x-2)):((2x+6)/(x^2-4))', [-3, -2, 2]),
           ('2/(x-1)+3/(x+2)', [-2, 1]), ('4/(x+1)-2/(x-3)', [-1, 3])]
for t, d in DMENGEN:
    if luecken(t) != d:
        fehler.append('D: %s hat die Lücken %s, nicht %s' % (t, luecken(t), d))
print('Feste Rechnungen: %d Ketten, %d Zahlen, %d Definitionsmengen' % (len(FEST), len(ZAHLEN), len(DMENGEN)))

if fehler:
    print('\n%d FEHLER:' % len(fehler))
    for f_ in fehler[:40]:
        print('  ', f_)
    sys.exit(1)
print('\nALLE TERME NACHGERECHNET')
