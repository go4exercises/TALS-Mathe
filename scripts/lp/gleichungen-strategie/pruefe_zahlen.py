"""Rechnet alle festen Zahlen und die Zufallsübungen des Leitprogramms Gleichungen: Typ und Strategie unabhängig vom
Seitenskript nach (25.12.2026, nach der Prüfung vom 26.12.2026 nachgeführt).

  python3 scripts/lp/gleichungen-strategie/pruefe_zahlen.py

1. FEST: jede feste Gleichung der Seite (Vortest, Festhalten, Umformer, Kapitelaufgaben), der Clips und der PDFs mit
   ihrer Lösungsmenge. Geprüft wird: Jede genannte Lösung erfüllt die Gleichung, jeder genannte Scheinkandidat erfüllt
   sie nicht, und im Bereich −60 … 1100 gibt es genau so viele Lösungen wie genannt (Vorzeichenwechsel von
   linke Seite − rechte Seite auf einem feinen Raster, Definitionslücken ausgenommen).
2. WERTE: einzelne Zahlen (Funktionswerte der Tabellen, Proben, Fehlerwerte des Bewertungspakets).
3. Übungen: je Typ 300 Zufallsaufgaben aus der gebauten Seite (dump.mjs); das Soll wird hier aus dem Schlüssel der
   Aufgabe neu gerechnet und mit dem Soll der Seite verglichen.
"""
import json
import math
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
fehler = []
sqrt, lg, log2 = math.sqrt, math.log10, math.log2


def wert(f, x):
    try:
        v = f(x)
        return v if isinstance(v, (int, float)) and math.isfinite(v) else None
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def anzahl(f, a=-60.0, b=1100.0):
    """Zählt die Lösungen von f(x) = 0 auf [a, b]: exakte Nullen auf dem Raster und Vorzeichenwechsel ohne Lücke."""
    n, alt, h = 0, None, 1 / 512
    for i in range(int((b - a) / h) + 1):
        x = a + i * h
        v = wert(f, x)
        if v is None or abs(v) > 1e6 and alt is not None and abs(alt) > 1e6 and v * alt < 0:
            alt = None
            continue
        if abs(v) < 1e-12:
            n += 1
            alt = None
            continue
        if alt is not None and alt * v < 0 and abs(v - alt) < 50:
            n += 1
        alt = v
    return n


# (Ort, Text, f = linke Seite − rechte Seite, Lösungen, Scheinkandidaten)
FEST = [
    ('Vortest 0a', '5x − 7 = 2x + 11', lambda x: 5 * x - 7 - (2 * x + 11), [6], []),
    ('Vortest 0b', 'x² − 2x − 15 = 0', lambda x: x * x - 2 * x - 15, [-3, 5], []),
    ('Festhalten 1', 'x² = 4', lambda x: x * x - 4, [-2, 2], []),
    ('Festhalten 1', '2^x = 4', lambda x: 2 ** x - 4, [2], [-2]),
    ('1b', '(x − 5)/3 = 2', lambda x: (x - 5) / 3 - 2, [11], []),
    ('1b', '4² · x = 48', lambda x: 16 * x - 48, [3], []),
    ('1b', '(x + 1)(x − 6) = 0', lambda x: (x + 1) * (x - 6), [-1, 6], []),
    ('1d', '|x − 3| = 2', lambda x: abs(x - 3) - 2, [1, 5], []),
    ('1e', 'x² = 64', lambda x: x * x - 64, [-8, 8], []),
    ('1e', '2^x = 64', lambda x: 2 ** x - 64, [6], [-6]),
    ('Festhalten 2 / Clip umkehren', '3 · 2^x + 1 = 25', lambda x: 3 * 2 ** x + 1 - 25, [3], []),
    ('Festhalten 2 / Clip umkehren', 'x³ = −27', lambda x: x ** 3 + 27, [-3], [3]),
    ('Festhalten 2 / Clip umkehren', 'x⁴ = 81', lambda x: x ** 4 - 81, [-3, 3], []),
    ('Festhalten 2 / Clip umkehren', '|x − 4| = 9', lambda x: abs(x - 4) - 9, [-5, 13], []),
    ('Festhalten 2', 'lg(x) = 3', lambda x: lg(x) - 3, [1000], [30]),
    ('Clip umkehren', 'lg(x + 3) = 2', lambda x: lg(x + 3) - 2, [97], []),
    ('Clip umkehren', 'x(x − 3)(x + 2) = 0', lambda x: x * (x - 3) * (x + 2), [-2, 0, 3], []),
    ('2a', 'x⁵ = −243', lambda x: x ** 5 + 243, [-3], [3]),
    ('2a', '3x⁴ = 48', lambda x: 3 * x ** 4 - 48, [-2, 2], []),
    ('2a', 'x⁶ = −1', lambda x: x ** 6 + 1, [], []),
    ('2b', '7 · 2^x − 5 = 107', lambda x: 7 * 2 ** x - 5 - 107, [4], []),
    ('2b', '2 · 5^x + 4 = 54', lambda x: 2 * 5 ** x + 4 - 54, [2], []),
    ('2b', '10^x = 0.001', lambda x: 10 ** x - 0.001, [-3], []),
    ('2c', '|x − 6| = 4', lambda x: abs(x - 6) - 4, [2, 10], []),
    ('2c', '|2x + 1| = 9', lambda x: abs(2 * x + 1) - 9, [-5, 4], []),
    ('2c', '|x + 3| = −2', lambda x: abs(x + 3) + 2, [], []),
    ('2d', 'log₂(x) = 5', lambda x: log2(x) - 5, [32], []),
    ('2d', '(x + 7)(3x − 12) = 0', lambda x: (x + 7) * (3 * x - 12), [-7, 4], []),
    ('2e', 'x³ = −8', lambda x: x ** 3 + 8, [-2], [2]),
    ('Umformer 1', '2x³ = 54', lambda x: 2 * x ** 3 - 54, [3], []),
    ('Umformer 2', 'x⁴ − 5 = 11', lambda x: x ** 4 - 5 - 11, [-2, 2], []),
    ('Umformer 3', '4 · 3^x = 108', lambda x: 4 * 3 ** x - 108, [3], []),
    ('Umformer 3, Zwischenzeile', '3^x = 27', lambda x: 3 ** x - 27, [3], []),
    ('Umformer 4', '|x − 3| + 2 = 9', lambda x: abs(x - 3) + 2 - 9, [-4, 10], []),
    ('Umformer 5', 'log₂(x − 1) = 3', lambda x: log2(x - 1) - 3, [9], []),
    ('Umformer 6', 'x(x − 4)(2x + 6) = 0', lambda x: x * (x - 4) * (2 * x + 6), [-3, 0, 4], []),
    ('Festhalten 3', '√x = x', lambda x: sqrt(x) - x, [0, 1], []),
    ('Festhalten 3 / Clip gefahr', 'x² = 3x', lambda x: x * x - 3 * x, [0, 3], []),
    ('Festhalten 3 / Clip kontrolle-gefahr', '√(x + 6) = x', lambda x: sqrt(x + 6) - x, [3], [-2]),
    ('Clip gefahr', '√x = x − 2', lambda x: sqrt(x) - (x - 2), [4], [1]),
    ('3b', '√(2x + 3) = x', lambda x: sqrt(2 * x + 3) - x, [3], [-1]),
    ('3c', 'x²/(x − 2) = 4/(x − 2)', lambda x: x * x / (x - 2) - 4 / (x - 2), [-2], [2]),
    ('3d', '(x − 4)(x + 3) = 5(x − 4)', lambda x: (x - 4) * (x + 3) - 5 * (x - 4), [2, 4], []),
    ('Clip kontrolle-gefahr', 'x(x − 6) = 2x', lambda x: x * (x - 6) - 2 * x, [0, 8], []),
    ('Clip kontrolle-gefahr', '√(x + 3) = x − 3', lambda x: sqrt(x + 3) - (x - 3), [6], [1]),
    ('Festhalten 4 / Clip pruefen', 'x(x + 1) = 20', lambda x: x * (x + 1) - 20, [-5, 4], []),
    ('4a', '12/(x − 1) = x', lambda x: 12 / (x - 1) - x, [-3, 4], []),
    ('4c', '√(x + 5) = x − 1', lambda x: sqrt(x + 5) - (x - 1), [4], [-1]),
    ('4d (1)', 'x(15 − x) = 54', lambda x: x * (15 - x) - 54, [6, 9], []),
    ('4d (2)', '30t − 3t² = 48', lambda x: 30 * x - 3 * x * x - 48, [2, 8], []),
    ('Simulation 3, Start', '2√x = x − 3', lambda x: 2 * sqrt(x) - (x - 3), [9], [1]),
    ('Simulation 3, Aufgabe 2', '2√x = x − 1.25', lambda x: 2 * sqrt(x) - (x - 1.25), [6.25], [0.25]),
    ('Simulation 3, b = 0', '2√x = x', lambda x: 2 * sqrt(x) - x, [0, 4], []),
    ('Simulation 3, b = −0.75', '2√x = x + 0.75', lambda x: 2 * sqrt(x) - (x + 0.75), [0.25, 2.25], []),
    ('Simulation 3, b = −1.25 (kein Kandidat)', '2√x = x + 1.25', lambda x: 2 * sqrt(x) - (x + 1.25), [], []),
    ('Clip typ', '5^x = 125', lambda x: 5 ** x - 125, [3], []),
    ('Clip typ', 'x⁵ = 32', lambda x: x ** 5 - 32, [2], []),
    ('Clip kontrolle-typ', '|x − 1| = 3', lambda x: abs(x - 1) - 3, [-2, 4], []),
    ('Clip kontrolle-typ', '9/(x − 2) = 3', lambda x: 9 / (x - 2) - 3, [5], []),
    ('Clip kontrolle-typ', '(x + 4)/7 = 2', lambda x: (x + 4) / 7 - 2, [10], []),
    ('Clip kontrolle-umkehren', 'x⁶ = 64', lambda x: x ** 6 - 64, [-2, 2], []),
    ('Clip kontrolle-umkehren', '(2x − 1)³ = 27', lambda x: (2 * x - 1) ** 3 - 27, [2], []),
    ('Clip kontrolle-umkehren', '|x + 2| = 6', lambda x: abs(x + 2) - 6, [-8, 4], []),
    ('Clip kontrolle-umkehren', '(x − 5)(2x + 4) = 0', lambda x: (x - 5) * (2 * x + 4), [-2, 5], []),
    ('Clip kontrolle-pruefen', '|x − 2| = 0.5x + 1', lambda x: abs(x - 2) - (0.5 * x + 1), [2 / 3, 6], []),
    ('Clip kontrolle-pruefen', 'x(x + 3) = 40', lambda x: x * (x + 3) - 40, [-8, 5], []),
    ('Gesamttest G1', '5² · x = 75', lambda x: 25 * x - 75, [3], []),
    ('Gesamttest G1', 'lg(x − 4) = 1', lambda x: lg(x - 4) - 1, [14], []),
    ('Gesamttest G1', '8/(x + 3) = 2', lambda x: 8 / (x + 3) - 2, [1], []),
    ('Bewertungspaket G2', 'x² = 9', lambda x: x * x - 9, [-3, 3], []),
    ('Bewertungspaket G2', 'x⁴ = 81', lambda x: x ** 4 - 81, [-3, 3], []),
    ('Bewertungspaket G2', 'x⁶ = 729', lambda x: x ** 6 - 729, [-3, 3], []),
    ('Bewertungspaket G2', '2x² = 18', lambda x: 2 * x * x - 18, [-3, 3], []),
    ('Bewertungspaket G2', '2^x = 8', lambda x: 2 ** x - 8, [3], []),
    ('Bewertungspaket G2', '3^x = 27', lambda x: 3 ** x - 27, [3], []),
    ('Bewertungspaket G2', '5^x = 125', lambda x: 5 ** x - 125, [3], []),
    ('Bewertungspaket G2', '10^x = 1000', lambda x: 10 ** x - 1000, [3], []),
    ('Bewertungspaket G2', '2 · 3^x = 54', lambda x: 2 * 3 ** x - 54, [3], []),
    ('Bewertungspaket G2 Fehler', 'x³ = 27', lambda x: x ** 3 - 27, [3], [-3]),
    ('Bewertungspaket G2 Fehler', '3^x = 9', lambda x: 3 ** x - 9, [2], [3]),
    ('Gesamttest G3', 'x⁶ = 50', lambda x: x ** 6 - 50, [-50 ** (1 / 6), 50 ** (1 / 6)], []),
    ('Gesamttest G3', 'x⁵ = −50', lambda x: x ** 5 + 50, [-50 ** 0.2], []),
    ('Gesamttest G3', '2^x = −8', lambda x: 2 ** x + 8, [], [-3]),
    ('Gesamttest G4', '5 · log₃(x) − 4 = 6', lambda x: 5 * math.log(x, 3) - 4 - 6, [9], [8, 6]),
    ('Gesamttest G5', '|3x − 6| = 9', lambda x: abs(3 * x - 6) - 9, [-1, 5], [-5, 1, -3, 15]),
    ('Gesamttest G7', '√(x + 7) = x − 5', lambda x: sqrt(x + 7) - (x - 5), [9], [2, -2, -9]),
    ('Bewertungspaket G7', 'x² − 11x + 18 = 0', lambda x: x * x - 11 * x + 18, [2, 9], []),
    ('Bewertungspaket G7 Fehler', 'x² − x + 18 = 0', lambda x: x * x - x + 18, [], []),
    ('Gesamttest G8', 'x²/(x − 5) = 25/(x − 5)', lambda x: x * x / (x - 5) - 25 / (x - 5), [-5], [5]),
    ('Gesamttest G9', 'x³ = 4x', lambda x: x ** 3 - 4 * x, [-2, 0, 2], []),
    ('Gesamttest G11', '(20 − 2x)² = 64', lambda x: (20 - 2 * x) ** 2 - 64, [6, 14], []),
]
for ort, text, f, L, schein in FEST:
    for l in L:
        v = wert(f, l)
        if v is None or abs(v) > 1e-9:
            fehler.append('%s: %s — %s ist keine Lösung (f = %s)' % (ort, text, l, v))
    for s in schein:
        v = wert(f, s)
        if v is not None and abs(v) < 1e-9:
            fehler.append('%s: %s — %s ist doch eine Lösung' % (ort, text, s))
    n = anzahl(f)
    if n != len(L):
        fehler.append('%s: %s — %d Lösungen gezählt, %d genannt' % (ort, text, n, len(L)))


def nahe(ort, ist, soll, tol=5e-4):
    if abs(ist - soll) > tol:
        fehler.append('%s: gerechnet %s, im Text %s' % (ort, ist, soll))


f1 = lambda x: 2 ** x - x - 2                    # Clip pruefen, Festhalten 4, Simulation 4
f2 = lambda x: x ** 3 + 2 * x - 20               # 4b
f3 = lambda x: x * x - x + 0.2                   # 4e
f4 = lambda x: x ** 3 + x - 5                    # Clip kontrolle-pruefen
f5 = lambda x: 2 ** x - (5 - x)                  # Gesamttest G10
f6 = lambda x: x * x - 2 ** x                    # Simulation 4, Gleichung 1
WERTE = [
    ('Vortest 0c ∛125', 125 ** (1 / 3), 5), ('Vortest 0c ⁴√16', 16 ** 0.25, 2), ('Vortest 0c 2⁵', 2 ** 5, 32), ('Vortest 0c 10⁻²', 10 ** -2, 0.01),
    ('Vortest 0d log₂ 8', log2(8), 3), ('Vortest 0d lg 1000', lg(1000), 3), ('Vortest 0d lg 0.1', lg(0.1), -1),
    ('Vortest 0e', abs(3 - 8), 5),
    ('2^x − x − 2 bei −2', f1(-2), 0.25), ('bei −1', f1(-1), -0.5), ('bei −1.7', f1(-1.7), 0.008), ('bei −1.6', f1(-1.6), -0.070), ('bei 2', f1(2), 0),
    ('4b f(0)', f2(0), -20), ('4b f(1)', f2(1), -17), ('4b f(2)', f2(2), -8), ('4b f(3)', f2(3), 13), ('4b f(4)', f2(4), 52),
    ('4b f(2.4)', f2(2.4), -1.376), ('4b f(2.5)', f2(2.5), 0.625),
    ('4c Probe 4', sqrt(9) - 3, 0), ('4c Probe −1 links', sqrt(-1 + 5), 2), ('4d (1)', 6 * 9, 54), ('4d (1) Umfang', 2 * (6 + 9), 30), ('4d (2)', 30 * 2 - 3 * 2 ** 2, 48),
    ('4d (2) Stillstand: Geschwindigkeit 30 − 6t bei t = 5', 30 - 6 * 5, 0), ('Vortest 0f f(2)', 2 * 2 ** 2 - 1, 7), ('0f f(−1)', 2 * (-1) ** 2 - 1, 1), ('0f f(3)', 2 * 3 ** 2 - 1, 17),
    ('2b', 7 * 2 ** 4 - 5, 107), ('3a', 12 - 3 * 4, 0), ('3b Probe 3', sqrt(2 * 3 + 3), 3), ('3b Probe −1', sqrt(2 * -1 + 3), 1),
    ('4e f(0)', f3(0), 0.2), ('4e f(1)', f3(1), 0.2), ('4e f(0.5)', f3(0.5), -0.05),
    ('4e Lösung 1', f3(0.5 - sqrt(0.05)), 0), ('4e Lösung 2', f3(0.5 + sqrt(0.05)), 0),
    ('Clip kontrolle-pruefen f(1)', f4(1), -3), ('f(2)', f4(2), 5), ('f(1.5)', f4(1.5), -0.125), ('f(1.6)', f4(1.6), 0.696),
    ('G10 f(0)', f5(0), -4), ('G10 f(1)', f5(1), -2), ('G10 f(2)', f5(2), 1), ('G10 f(1.7)', f5(1.7), -0.051), ('G10 f(1.8)', f5(1.8), 0.282),
    ('G10 Fehler: 2^x − 5 − x bei 3', 2 ** 3 - 5 - 3, 0), ('G10 Fehler: 3 löst nicht', 2 ** 3 - (5 - 3), 6),
    ('G3 ⁶√50', 50 ** (1 / 6), 1.92, 5e-3), ('G3 ⁵√50', 50 ** 0.2, 2.19, 5e-3), ('G3 2⁻³', 2 ** -3, 0.125),
    ('G4 Fehlerwert 3^0.4', 3 ** 0.4, 1.55, 5e-3), ('G4', 3 ** 2, 9),
    ('G7 Probe 9', sqrt(16) - (9 - 5), 0), ('G7 Probe 2 links', sqrt(9), 3), ('G7 Probe 2 rechts', 2 - 5, -3), ('G7 Fehler −2', sqrt(5) ** 2, 5), ('G7 Fehler −2 rechts', -2 - 5, -7),
    ('G8 Probe', 25 / (-5 - 5), -2.5), ('G8 Probe links', (-5) ** 2 / (-5 - 5), -2.5),
    ('G11 Seite', 20 - 2 * 6, 8), ('G11', 8 ** 2, 64), ('G11 mit 14', 20 - 2 * 14, -8),
    ('Simulation 4: x² − 2^x bei −3', f6(-3), 8.875), ('bei −2', f6(-2), 3.75), ('bei −1', f6(-1), 0.5), ('bei 0', f6(0), -1), ('bei 2', f6(2), 0), ('bei 4', f6(4), 0),
    ('Simulation 4: x² = 2^x bei −0.766665', f6(-0.766665), 0, 1e-5),
    ('Simulation 4: x³ = 3x + 1 bei 1.879385', 1.879385 ** 3 - 3 * 1.879385 - 1, 0, 1e-5),
    ('Simulation 4: bei −1.532089', (-1.532089) ** 3 + 3 * 1.532089 - 1, 0, 1e-5),
    ('Festhalten 4: 2^x = x + 2 bei −1.690093', f1(-1.690093), 0, 1e-5),
    ('Simulation 4: 4/x = 2^x bei 1.457', 4 / 1.457 - 2 ** 1.457, 0, 1e-4),
]
for w in WERTE:
    nahe(*w)
# G10: die Lösung liegt bei 1.72 (Bewertungspaket nennt den Wert); Simulation 4: dritte Lösung von x² = 2^x
if not (f5(1.71) < 0 < f5(1.72)):
    fehler.append('G10: Lösung liegt nicht zwischen 1.71 und 1.72')
if not (f6(-0.77) > 0 > f6(-0.76) and f6(-0.8) > 0 > f6(-0.7)):
    fehler.append('Simulation 4: Lösung von x² = 2^x liegt nicht zwischen −0.77 und −0.76')
# Clip pruefen: 2^x = x + 2 hat genau zwei Lösungen; x³ = 3x + 1 drei; 4/x = 2^x eine
for text, f, n in (('2^x = x + 2', f1, 2), ('x³ = 3x + 1', lambda x: x ** 3 - 3 * x - 1, 3), ('4/x = 2^x', lambda x: 4 / x - 2 ** x, 1),
                   ('x² + 0.2 = x', f3, 2), ('x³ + 2x = 20', f2, 1), ('2^x = 5 − x', f5, 1), ('x³ + x = 5', f4, 1), ('x² = 2^x', f6, 3)):
    if anzahl(f, -20, 20) != n:
        fehler.append('%s: %d Lösungen gezählt, %d erwartet' % (text, anzahl(f, -20, 20), n))
print('FEST: %d Gleichungen, WERTE: %d Zahlen nachgerechnet' % (len(FEST), len(WERTE)))

# ---------------------------------------------------------------- Übungen
r = subprocess.run(['node', HIER + 'dump.mjs', '300'], capture_output=True, text=True, cwd=R)
if r.returncode:
    sys.exit('dump.mjs: ' + r.stderr)
D = json.loads(r.stdout)


def menge(L):
    L = sorted(set(L))
    return '{' + '; '.join(str(int(x)) if float(x).is_integer() else str(x) for x in L) + '}'


TYPNAME = {'po': 'Potenzgleichung', 'ex': 'Exponentialgleichung', 'wz': 'Wurzelgleichung', 'ra': 'rationale Gleichung',
           'be': 'Betragsgleichung', 'lg': 'Logarithmusgleichung', 'pr': 'Produktform', 'lb': 'linear', 'le': 'linear'}
METHODE = {'po': 'Wurzel ziehen', 'wz': 'quadrieren, dann Probe', 'ra': '𝔻 notieren, mal Nenner',
           'be': 'zwei Fälle', 'lg': 'als Potenz schreiben', 'pr': 'Faktoren einzeln null setzen'}
gezaehlt = 0
for typ, liste in D.items():
    for e in liste:
        gezaehlt += 1
        A, soll, k = e['A'], e['soll'], e['schl'].split('|')
        z = [float(x) if x.lstrip('-').replace('.', '', 1).isdigit() else x for x in k[1:]]
        wo = '%s %s' % (typ, e['schl'])
        if typ in ('typ', 'methode'):
            if A['typ'] != TYPNAME[k[0]]:
                fehler.append(wo + ': Typ ' + A['typ'])
            if typ == 'methode':
                if k[0] == 'ex':
                    # a · b^x = e: Exponenten vergleichen genau dann, wenn log_b(e/a) rational ist (kleiner Nenner)
                    t = math.log(z[3] / z[0], z[1])
                    rational = any(abs(t * q - round(t * q)) < 1e-9 for q in range(1, 13))
                    m = 'Exponenten vergleichen' if rational else 'logarithmieren'
                else:
                    m = METHODE.get(k[0])
                if A['m'] != m:
                    fehler.append('%s: Methode %s, gerechnet %s' % (wo, A.get('m'), m))
            # die Gleichung selbst muss lösbar gebaut sein (ganze Lösung), ausser bei den linearen Fallen
            continue
        if typ == 'potenz':
            n, c = int(z[1]), z[2] / z[0]              # Schlüssel po|k|n|k·c: k · x^n = k · c
            L = [x for x in range(-40, 41) if x ** n == c]
            if soll['L'] != menge(L):
                fehler.append('%s: Soll %s, gerechnet %s' % (wo, soll['L'], menge(L)))
        elif typ == 'betrag':
            a, c = z
            L = [x for x in range(-200, 201) if abs(x + a) == c]
            if soll['L'] != menge(L) or anzahl(lambda x: abs(x + a) - c, -200, 200) != len(L):
                fehler.append('%s: Soll %s, gerechnet %s' % (wo, soll['L'], menge(L)))
        elif typ == 'schichten':
            kk, b, d, ee = z
            p = (ee - d) / kk
            x = math.log(p, b)
            if abs(p - float(soll['p'])) > 1e-9 or abs(x - float(soll['x'])) > 1e-9 or abs(x - round(x)) > 1e-9:
                fehler.append('%s: Soll %s, gerechnet p = %s, x = %s' % (wo, soll, p, x))
        elif typ == 'dmenge':
            art, m, q = k[1], z[1], z[2]
            g = -q / m
            zeichen = '≠' if art == 'n' else ('≥' if m > 0 else '≤') if art == 'w' else ('>' if m > 0 else '<')
            if zeichen != soll['z'] or abs(g - float(soll['g'])) > 1e-9:
                fehler.append('%s: Soll %s, gerechnet %s %s' % (wo, soll, zeichen, g))
            # Gegenprobe am Term: knapp innerhalb definiert, knapp ausserhalb nicht
            t = {'n': lambda x: 1 / (m * x + q), 'w': lambda x: sqrt(m * x + q), 'l': lambda x: lg(m * x + q)}[art]
            innen = g + (0.25 if zeichen in ('≥', '>', '≠') else -0.25)
            aussen = g - (0.25 if zeichen in ('≥', '>') else -0.25)
            if wert(t, innen) is None or (art != 'n' and wert(t, aussen) is not None) or (wert(t, g) is None) != (zeichen in ('≠', '>', '<')):
                fehler.append('%s: Term passt nicht zur Bedingung' % wo)
        elif typ == 'schein':
            art, a, b = int(z[0]), z[1], z[2]
            f = (lambda x: sqrt(x + a) - (x - b)) if art == 1 else (lambda x: sqrt(x + a) - (b - x))
            q = (lambda x: (x + a) - (x - b) ** 2) if art == 1 else (lambda x: (x + a) - (b - x) ** 2)
            kand = [x for x in range(-100, 101) if q(x) == 0]
            L = [x for x in kand if wert(f, x) is not None and abs(wert(f, x)) < 1e-9]
            if sorted(kand) != sorted(A['kand']) or soll['L'] != menge(L) or anzahl(f, -100, 100) != len(L):
                fehler.append('%s: Soll %s, Kandidaten %s; gerechnet %s, %s' % (wo, soll['L'], A['kand'], menge(L), kand))
        elif typ == 'verlust':
            art = int(z[0])
            if art == 1:
                fehler.append(wo + ': Art 1 (x² = kx) gibt es nicht mehr')
                continue
            elif art == 2:
                f = lambda x: (x - z[1]) * (x + z[2]) - z[3] * (x - z[1])
            else:
                f = lambda x: x * (x + z[1]) - z[2] * x
            L = [x for x in range(-200, 201) if f(x) == 0]
            if soll['L'] != menge(L) or len(L) != 2:
                fehler.append('%s: Soll %s, gerechnet %s' % (wo, soll['L'], menge(L)))
        elif typ == 'einkreisen':
            p, q = z
            f = lambda x: x ** 3 + p * x - q
            u, v = float(soll['u']), float(soll['v'])
            if not (f(u) * f(v) < 0) or abs(v - u - A['step']) > 1e-9 or abs(f(u) - A['fu']) > 6e-4 or abs(f(v) - A['fv']) > 6e-4 \
                    or anzahl(f, -30, 30) != 1 or not (A['start'] - 1e-9 <= u and v <= A['start'] + 5 * A['step'] + 1e-9):
                fehler.append('%s: Soll %s passt nicht (f(u) = %s, f(v) = %s)' % (wo, soll, f(u), f(v)))
        elif typ == 'plausibel':
            d, fl = z
            b, l = float(soll['b']), float(soll['l'])
            if b <= 0 or abs(b * (b + d) - fl) > 1e-9 or abs(l - b - d) > 1e-9:
                fehler.append('%s: Soll %s' % (wo, soll))
        else:
            fehler.append('unbekannter Typ ' + typ)
print('Übungen: %d Zufallsaufgaben in %d Typen nachgerechnet' % (gezaehlt, len(D)))
if fehler:
    print('\n'.join(fehler[:40]))
    sys.exit('%d Abweichung(en)' % len(fehler))
print('ALLE ZAHLEN STIMMEN')
