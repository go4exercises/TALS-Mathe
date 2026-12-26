"""Rechnet alle festen Aufgaben des Leitprogramms nach (Clips, Simulationen, Aufgaben, Gesamttest) — ohne sympy:
Gleichungen und Ungleichungen werden auf einem Raster von Zwölfteln in [−60; 60] ausgewertet (exakt, Fraction).

  python3 scripts/lp/betrag-polynom-ungleichungen/pruefe_zahlen.py

GL: (Quelle, f(x) mit f(x) == 0 ⇔ Lösung, behauptete Lösungsmenge)
UN: (Quelle, Aussage(x) → bool, behauptete Menge als Liste von Stücken (a, b, linksDabei, rechtsDabei); None = unendlich)
FEHLER: typische Fehler, die ein ANDERES Ergebnis geben müssen (sonst verdeckt das Beispiel den Fehler).
Wer eine feste Aufgabe ändert, führt sie hier nach.
"""
from fractions import Fraction as Fr
import sys

RASTER = [Fr(k, 12) for k in range(-720, 721)]
A = abs
H = Fr(1, 2)


def nd(f):                      # f darf an Definitionslücken ZeroDivisionError werfen
    def g(x):
        try:
            return f(x)
        except ZeroDivisionError:
            return None
    return g


GL = [
    # Kapitel 1
    ('Clip betrag', lambda x: A(x - 1) - 4, [-3, 5]),
    ('Clip betrag', lambda x: A(2 * x + 1) - 7, [-4, 3]),
    ('Clip betrag', lambda x: 3 * A(x - 2) - 4 - 11, [-3, 7]),
    ('Kontrolle betrag F1', lambda x: A(x - 4) - 7, [-3, 11]),
    ('Kontrolle betrag F2', lambda x: A(x + 3) - 2, [-5, -1]),
    ('Kontrolle betrag F3', lambda x: A(x + 4) - Fr(3, 2), [Fr(-11, 2), Fr(-5, 2)]),
    ('Kontrolle betrag F4', lambda x: 2 * A(x) + 6 - 4, []),
    ('Kontrolle betrag F5', lambda x: A(x - 3) - 0, [3]),
    ('Sim 1', lambda x: A(x + 2) - 6, [4, -8]),
    ('Sim 1', lambda x: A(4 * x - 8) - 12, [5, -1]),
    ('Sim 1', lambda x: A(2 * x - 5) + 4 - 1, []),
    ('Sim 1', lambda x: 2 * A(x - 1) - 3 - 7, [6, -4]),
    ('Sim 1', lambda x: A(4 * x + 2), [-H]),
    ('1a', lambda x: A(x - 6) - 2, [4, 8]),
    ('1a', lambda x: A(3 * x + 3) - 12, [-5, 3]),
    ('1a', lambda x: A(x) + 5 - 2, []),
    ('1b', lambda x: 5 - 2 * A(x + 1) + 3, [-5, 3]),
    ('1d', lambda x: A(2 * x - 2) - 4, [-1, 3]),
    ('1e', lambda x: A(x + 2) - Fr(7, 2), [Fr(-11, 2), Fr(3, 2)]),
    # Kapitel 2
    ('Clip faelle', lambda x: A(x - 3) - 2 * x, [1]),
    ('Clip faelle', lambda x: A(2 * x - 4) - (x + 1), [1, 5]),
    ('Kontrolle faelle F2', lambda x: A(x - 4) - 3 * x, [1]),
    ('Kontrolle faelle F3', lambda x: A(x) - (x - 2), []),
    ('Kontrolle faelle F4', lambda x: A(2 * x - 2) - (x + 2), [0, 4]),
    ('Kontrolle faelle F5', lambda x: A(3 * x - 3) - (x + 5), [-H, 4]),
    ('Sim 2', lambda x: A(x - 2) - 3 * x, [H]),
    ('Sim 2', lambda x: A(x + 4) - (2 * x - 1), [5]),
    ('Sim 2', lambda x: A(2 * x - 6) - x, [2, 6]),
    ('Sim 2', lambda x: A(x - 1) - (x - 5), []),
    ('2a', lambda x: A(x - 4) - (2 * x + 1), [1]),
    ('2b', lambda x: A(3 * x + 3) - (x + 7), [Fr(-5, 2), 2]),
    ('2c', lambda x: A(x + 1) - (2 * x - 4), [5]),
    ('2e', lambda x: A(x - 1) - (H * x + 1), [0, 4]),
    # Kapitel 3
    ('Clip nullprodukt', lambda x: (x + 1) * (x - 2) * (x * x - 9), [-3, -1, 2, 3]),
    ('Clip nullprodukt', lambda x: (x * x + 4) * (x - 1) ** 2 * (x + 3), [-3, 1]),
    ('Clip nullprodukt', lambda x: x ** 3 - 9 * x, [-3, 0, 3]),
    ('Clip nullprodukt', lambda x: x ** 3 - x * x - 6 * x, [-2, 0, 3]),
    ('Kontrolle nullprodukt F1', lambda x: x * (x + 2) * (x - 5), [-2, 0, 5]),
    ('Kontrolle nullprodukt F2', lambda x: (x + 6) * (x * x + 5), [-6]),
    ('Kontrolle nullprodukt F3', lambda x: x ** 3 - 16 * x, [-4, 0, 4]),
    ('Kontrolle nullprodukt F4', lambda x: (x + 1) * (x - 2) ** 2, [-1, 2]),
    ('Kontrolle nullprodukt F5', lambda x: 3 * x * (x - 2) * (x + 7), [-7, 0, 2]),
    ('Sim 3', lambda x: (x - 4) * (x + 1) * (2 * x - 3), [4, -1, Fr(3, 2)]),
    ('Sim 3', lambda x: (x + 2) * (x * x - 16) * (x * x + 9), [-4, -2, 4]),
    ('Sim 3', lambda x: x ** 3 - 4 * x * x, [0, 4]),
    ('Sim 3', lambda x: x ** 3 + 2 * x * x - 15 * x, [-5, 0, 3]),
    ('Sim 3', lambda x: x * (x + 1) ** 2 * (x * x + x - 2), [-2, -1, 0, 1]),
    ('3a', lambda x: (x - 7) * (x + 3) * (x + 8), [-8, -3, 7]),
    ('3a', lambda x: (2 * x + 5) * (x * x - 49), [-7, Fr(-5, 2), 7]),
    ('3a', lambda x: (x * x + 3) * (x - 6) ** 2, [6]),
    ('3b', lambda x: x ** 3 + 3 * x * x - 10 * x, [-5, 0, 2]),
    ('3c', lambda x: x ** 4 - 25 * x * x, [-5, 0, 5]),
    ('3d', lambda x: (x * x - 4 * x + 3) * (x * x - 4 * x + 5), [1, 3]),
    ('3e', lambda x: x ** 3 - 4 * x, [-2, 0, 2]),
    # Vortest
    ('0a', lambda x: 4 * x - 7 - (2 * x + 5), [6]),
    ('0b', lambda x: x * x + 5 * x - 14, [-7, 2]),
    ('0c', lambda x: x * x - 5 * x, [0, 5]),
    ('0c', lambda x: x * x - 49, [-7, 7]),
    # Gesamttest
    ('G1a', lambda x: A(2 * x - 3) - 9, [-3, 6]),
    ('G1b', lambda x: 6 - A(x + 4) - 8, []),
    ('G2', lambda x: A(x - 3) - 4, [-1, 7]),
    ('G3', lambda x: A(x + 5) - (3 * x - 1), [3]),
    ('G4a', lambda x: (x - 2) * (3 * x + 1) * (x * x + 7), [Fr(-1, 3), 2]),
    ('G4b', lambda x: x ** 3 + 12 * x - 8 * x * x, [0, 2, 6]),
    ('G5', lambda x: (x * x + 4) * (x * x - 4) * (x - 2), [-2, 2]),
]
N = None
UN = [
    # Kapitel 4
    ('Clip ungleichung', lambda x: 2 * x + 1 < 7, [(N, 3, 0, 0)]),
    ('Clip ungleichung', lambda x: 5 - 2 * x < 11, [(-3, N, 0, 0)]),
    ('Clip ungleichung', lambda x: A(x - 2) <= 3, [(-1, 5, 1, 1)]),
    ('Clip ungleichung', lambda x: A(x - 2) > 3, [(N, -1, 0, 0), (5, N, 0, 0)]),
    ('Kontrolle ungleichung F1', lambda x: -4 * x > 12, [(N, -3, 0, 0)]),
    ('Kontrolle ungleichung F2', lambda x: 3 * x - 2 <= 10, [(N, 4, 0, 1)]),
    ('Kontrolle ungleichung F3', lambda x: 7 - x >= 2, [(N, 5, 0, 1)]),
    ('Kontrolle ungleichung F4', lambda x: A(x - 3) <= 2, [(1, 5, 1, 1)]),
    ('Kontrolle ungleichung F5', lambda x: A(x + 1) > 4, [(N, -5, 0, 0), (3, N, 0, 0)]),
    ('Sim 4 A', lambda x: 4 - 3 * x > -5, [(N, 3, 0, 0)]),
    ('Sim 4 B', lambda x: 2 * x - 3 >= 5 * x + 6, [(N, -3, 0, 1)]),
    ('Sim 4 C', lambda x: A(x - 1) <= Fr(5, 2), [(Fr(-3, 2), Fr(7, 2), 1, 1)]),
    ('Sim 4 D', lambda x: A(x + 2) > 3, [(N, -5, 0, 0), (1, N, 0, 0)]),
    ('4a', lambda x: 8 - 3 * x <= 20, [(-4, N, 1, 0)]),
    ('4a', lambda x: 2 * (x - 1) < 5 * x + 7, [(-3, N, 0, 0)]),
    ('4a', lambda x: -x / 4 > 2, [(N, -8, 0, 0)]),
    ('4b', lambda x: A(x + 3) < 5, [(-8, 2, 0, 0)]),
    ('4b', lambda x: A(x - 1) >= 4, [(N, -3, 0, 1), (5, N, 1, 0)]),
    ('4d', lambda x: A(x - 20) <= 15, [(5, 35, 1, 1)]),
    ('4f', lambda x: A(x - 2) <= 4, [(-2, 6, 1, 1)]),
    # Kapitel 5
    ('Clip vz', lambda x: (x + 2) * (x - 1) > 0, [(N, -2, 0, 0), (1, N, 0, 0)]),
    ('Clip vz', lambda x: (x - 1) ** 2 * (x + 2) < 0, [(N, -2, 0, 0)]),
    ('Clip vz', nd(lambda x: (x + 1) / (x - 2) >= 0), [(N, -1, 0, 1), (2, N, 0, 0)]),
    ('Kontrolle vz F1', lambda x: (x - 2) * (x + 4) < 0, [(-4, 2, 0, 0)]),
    ('Kontrolle vz F2', lambda x: x * x >= 9, [(N, -3, 0, 1), (3, N, 1, 0)]),
    ('Kontrolle vz F4', nd(lambda x: (x - 1) / (x + 3) >= 0), [(N, -3, 0, 0), (1, N, 1, 0)]),
    ('Kontrolle vz F5', lambda x: (x + 1) * (x - 4) < 0, [(-1, 4, 0, 0)]),
    ('Sim 5', lambda x: (x + 1) * (x - 3) < 0, [(-1, 3, 0, 0)]),
    ('Sim 5', lambda x: x * x >= 4 * x, [(N, 0, 0, 1), (4, N, 1, 0)]),
    ('Sim 5', lambda x: (x + 3) * (x + 1) * (x - 2) <= 0, [(N, -3, 0, 1), (-1, 2, 1, 1)]),
    ('Sim 5', lambda x: (x - 2) ** 2 * (x + 1) > 0, [(-1, 2, 0, 0), (2, N, 0, 0)]),
    ('Sim 5', nd(lambda x: (x - 3) / (x + 2) <= 0), [(-2, 3, 0, 1)]),
    ('Sim 5', nd(lambda x: (x + 3) / (x - 1) <= 2), [(N, 1, 0, 0), (5, N, 1, 0)]),
    ('5a', lambda x: x * x + 2 * x - 15 < 0, [(-5, 3, 0, 0)]),
    ('5b', lambda x: (x + 4) * (x - 1) * (x - 6) >= 0, [(-4, 1, 1, 1), (6, N, 1, 0)]),
    ('5c', lambda x: x * (x - 5) ** 2 > 0, [(0, 5, 0, 0), (5, N, 0, 0)]),
    ('5d', nd(lambda x: (x + 2) / (x - 3) >= 2), [(3, 8, 0, 1)]),
    ('5e', lambda x: x * x - 2 * x - 3 <= 0, [(-1, 3, 1, 1)]),
    ('5e', lambda x: x * x - 2 * x - 3 > 0, [(N, -1, 0, 0), (3, N, 0, 0)]),
    ('5f', nd(lambda x: 3 / (x - 4) < 1), [(N, 4, 0, 0), (7, N, 0, 0)]),
    ('0e', lambda x: -1 <= x < 4, [(-1, 4, 1, 0)]),
    ('0e', lambda x: 3 * x + 2 <= 14, [(N, 4, 0, 1)]),
    # Gesamttest
    ('G6a', lambda x: 7 - 4 * x >= 19, [(N, -3, 0, 1)]),
    ('G6b', lambda x: x >= 0 and 500 - 12 * x >= 140, [(0, 30, 1, 1)]),
    ('G7a', lambda x: A(x + 2) < 6, [(-8, 4, 0, 0)]),
    ('G7b', lambda x: A(x - 25) <= Fr(2, 5), [(Fr(123, 5), Fr(127, 5), 1, 1)]),
    ('G8a', lambda x: x * x - 3 * x - 10 >= 0, [(N, -2, 0, 1), (5, N, 1, 0)]),
    ('G8b', lambda x: (x - 3) ** 2 * (x + 1) <= 0, [(N, -1, 0, 1), (3, 3, 1, 1)]),
    ('G9', nd(lambda x: (x + 5) / (x - 2) <= 0), [(-5, 2, 1, 0)]),
    ('G10', lambda x: (x + 3) * (x - 1) * (x - 4) < 0, [(N, -3, 0, 0), (1, 4, 0, 0)]),
    ('G10 (Graph mit Faktor 1/4)', lambda x: Fr(1, 4) * (x + 3) * (x - 1) * (x - 4) < 0, [(N, -3, 0, 0), (1, 4, 0, 0)]),
]
# Typische Fehler geben ein anderes Ergebnis als die richtige Rechnung (Werte in den Texten der Seite und der Clips)
FEHLER = [
    ('Clip betrag: Fälle zu früh, 3(x − 2) − 4 = −11 gibt −1/3', Fr(-11 + 4, 3) + 2, Fr(-1, 3)),
    ('Clip betrag: Probe 3·|−1/3 − 2| − 4', 3 * A(Fr(-1, 3) - 2) - 4, 3),
    ('Sim 1: 2(x − 1) − 3 = −7 gibt −1', Fr(-7 + 3, 2) + 1, -1),
    ('Sim 1: Probe 2·|−1 − 1| − 3', 2 * A(-1 - 1) - 3, 1),
    ('Clip faelle: Fall 1 von |x − 3| = 2x gibt −3', Fr(-3, 1), -3),
    ('Clip faelle: Probe links |−3 − 3|', A(-3 - 3), 6),
    ('Clip vz: (0 + 1)/(0 − 2)', Fr(1, -2), -H),
    ('G3: Fall 1 von |x + 5| = 3x − 1 gibt 3', Fr(5 + 1, 3 - 1), 3),
    ('G3: Fall 2, −x − 5 = 3x − 1 gibt −1', Fr(-5 + 1, 3 + 1), -1),
    ('G3: Probe x = −1 links', A(-1 + 5), 4),
    ('G3: Probe x = −1 rechts', 3 * (-1) - 1, -4),
    ('G3: Fehler −x + 5 = 3x − 1 gibt 1.5', Fr(5 + 1, 3 + 1), Fr(3, 2)),
    ('G3: Probe x = 1.5 links', A(Fr(3, 2) + 5), Fr(13, 2)),
    ('G3: Probe x = 1.5 rechts', 3 * Fr(3, 2) - 1, Fr(7, 2)),
    ('G3: Vorbedingung 3x − 1 ≥ 0 ab 1/3', 3 * Fr(1, 3) - 1, 0),
    ('G10: f(2) = −2.5', Fr(1, 4) * (2 + 3) * (2 - 1) * (2 - 4), Fr(-5, 2)),
    ('5e: Einsetzen −1', (-1) ** 2 - 2 * (-1) - 3, 0),
    ('5e: Einsetzen 3', 3 ** 2 - 2 * 3 - 3, 0),
    ('4e: (1200 − 150)/40 = 26.25', Fr(1200 - 150, 40), Fr(105, 4)),
    ('G7b: |24.55 − 25| = 0.45', A(Fr(2455, 100) - 25), Fr(9, 20)),
    ('0d: Abstand von −2 und 5', A(-2 - 5), 7),
]


def in_menge(x, st):
    for a, b, lz, rz in st:
        if (a is None or x > a or (lz and x == a)) and (b is None or x < b or (rz and x == b)):
            return True
    return False


fehler = 0
for q, f, L in GL:
    ist = sorted(x for x in RASTER if f(x) == 0)
    soll = sorted(Fr(v) for v in L)
    if ist != soll:
        fehler += 1
        print('[FEHLER] Gleichung', q, 'Raster:', [str(v) for v in ist], 'behauptet:', [str(v) for v in soll])
for q, f, st in UN:
    for x in RASTER:
        w = f(x)
        if bool(w) != in_menge(x, st) and not (w is None and not in_menge(x, st)):
            fehler += 1
            print('[FEHLER] Ungleichung', q, 'bei x =', x, ': Aussage', w, 'Menge', in_menge(x, st))
            break
for q, ist, soll in FEHLER:
    if Fr(ist) != Fr(soll):
        fehler += 1
        print('[FEHLER]', q, ':', ist, '≠', soll)
print('%d Gleichungen, %d Ungleichungen, %d Einzelwerte auf dem Zwölftel-Raster in [−60; 60] nachgerechnet' % (len(GL), len(UN), len(FEHLER)))
print('ALLE ZAHLEN STIMMEN' if not fehler else '%d FEHLER' % fehler)
sys.exit(1 if fehler else 0)
