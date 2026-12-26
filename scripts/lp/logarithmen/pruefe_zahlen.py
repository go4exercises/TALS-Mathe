"""Rechnet alle festen Zahlen des Leitprogramms Logarithmen in python3 nach (24.12.2026).

  python3 scripts/lp/logarithmen/pruefe_zahlen.py

Jede Zeile der Liste FEST ist eine Behauptung der Seite, eines Clips oder der PDFs: (Quelle, Wert, Soll, Stellen).
Stellen = None: exakt (auf 1e-9); sonst: auf so viele Dezimalen gerundet. Nach jeder Änderung an festen Aufgaben
diese Liste nachführen.
"""
from math import log, log10, sqrt, e
from fractions import Fraction as F


def lg(x):
    return log10(x)


def lb(a, b):
    return log(b) / log(a)


FEST = [
    # Vortest
    ('0a', 2**6, 64, None), ('0a', 10**-3, 0.001, None), ('0a', 5**0, 1, None), ('0a', F(1, 2)**-2, 4, None),
    ('0b', 3**4 * 3**2, 3**6, None), ('0b', (2**3)**4, 2**12, None), ('0b', 10**7 / 10**2, 10**5, None),
    ('0c', 9**0.5, 3, None), ('0c', 8**(1 / 3), 2, None), ('0c', 16**0.75, 8, None),
    ('0d', 10**-4, 0.0001, None), ('0d', 10**6, 1000000, None), ('0d', 10**0.5, sqrt(10), None),
    ('0e', 2**5, 32, None), ('0e', 2**-3, 1 / 8, None), ('0e', 2**0.5, sqrt(2), None),
    # Kapitel 1: Clips, Festhalten, Simulation, Aufgaben
    ('Clip exponent', lb(2, 32), 5, None), ('Clip exponent', lb(3, 81), 4, None), ('Clip exponent', lb(10, 10000), 4, None),
    ('Clip exponent', lb(6, 36), 2, None), ('Clip exponent', lb(2, 0.25), -2, None),
    ('Kontrolle exponent', lb(4, 16), 2, None), ('Kontrolle exponent', lb(7, 49), 2, None), ('Kontrolle exponent', lb(2, 1 / 8), -3, None),
    ('Fest 1', lb(2, 8), 3, None), ('Fest 1', lb(8, 2), 1 / 3, None),
    ('Sim 1', lb(4, 64), 3, None), ('Sim 1', lb(6, 1296), 4, None), ('Sim 1', lb(3, 243), 5, None), ('Sim 1', lb(7, 1 / 343), -3, None), ('Sim 1', lb(0.5, 8), -3, None),
    ('Sim 1', lb(8, 64), 2, None),
    ('1a', lb(5, 625), 4, None), ('1a', lb(3, 1 / 27), -3, None), ('1a', 2**7, 128, None),
    ('1b', lb(9, 81), 2, None), ('1b', lb(8, 1), 0, None), ('1b', lb(1 / 3, 9), -2, None), ('Fest 1', lb(0.5, 8), -3, None), ('Fest 1', lb(0.5, 0.25), 2, None),
    ('Kontrolle exponent', lb(0.5, 4), -2, None), ('Kontrolle exponent', 0.5**2, 0.25, None),
    ('1c', 11**2, 121, None), ('1c', 3**6, 729, None), ('1d', 4**-2, 1 / 16, None), ('1e', 2**9, 512, None),
    # Kapitel 2
    ('Clip ohne-rechner', lb(5, 125), 3, None), ('Clip ohne-rechner', lg(100000), 5, None), ('Clip ohne-rechner', lg(0.01), -2, None),
    ('Clip ohne-rechner', lb(9, 3), 0.5, None), ('Clip ohne-rechner', lb(8, 2), 1 / 3, None),
    ('Clip ohne-rechner', int(lb(2, 20)), 4, None), ('Clip ohne-rechner', 2**lb(2, 20), 20, None),
    ('Kontrolle ohne-rechner', lb(4, 256), 4, None), ('Kontrolle ohne-rechner', lg(0.001), -3, None),
    ('Kontrolle ohne-rechner', lb(16, 4), 0.5, None), ('Kontrolle ohne-rechner', int(lb(3, 40)), 3, None),
    ('Fest 2', lb(2, 24), 4.58, 2),
    ('Sim 2', 2**5.6, 48.50, 2), ('Sim 2', 2**5.7, 51.98, 2), ('Sim 2', 10**3.8, 6309.6, 1), ('Sim 2', 10**3.9, 7943.3, 1),
    ('Sim 2', 4**2.5, 32, None), ('Sim 2', 5**2.8, 90.60, 2), ('Sim 2', 5**2.9, 106.42, 2),
    ('2a', lb(6, 216), 3, None), ('2a', lb(2, 1 / 32), -5, None), ('2a', lb(7, sqrt(7)), 0.5, None),
    ('2b', lg(1000000), 6, None), ('2b', lg(0.1), -1, None), ('2b', lg(sqrt(10)), 0.5, None),
    ('2c', int(lb(2, 100)), 6, None), ('2c', int(lg(350)), 2, None), ('2d', 3**lb(3, 7), 7, None), ('2d', lb(5, 5**-4), -4, None),
    ('2e', -lg(1e-5), 5, None), ('2e', -lg(0.0001), 4, None),
    # Kapitel 3
    ('Clip produkt', lb(2, 4) + lb(2, 8), lb(2, 32), None), ('Clip produkt', lb(2, 32 / 4), 3, None),
    ('Clip produkt', lb(6, 4) + lb(6, 9), 2, None), ('Clip produkt', lb(3, 54) - lb(3, 2), 3, None),
    ('Clip produkt', lg(10 + 90), 2, None), ('Clip produkt', lg(10) + lg(90), 2.95, 2),
    ('Kontrolle produkt', lb(3, 9 * 27), 5, None), ('Kontrolle produkt', lg(2) + lg(50), 2, None), ('Kontrolle produkt', -lg(4), lg(1 / 4), None),
    ('Kontrolle produkt', lg(100) - lg(10), 1, None), ('Kontrolle produkt', lg(100 - 10), 1.95, 2), ('Kontrolle produkt', lg(100) / lg(10), 2, None),
    ('Fest 3', lb(2, 8) + lb(3, 9), 5, None), ('Fest 3', lg(2 + 2), lg(2) + lg(2), None),
    ('Sim 3', 8 * 125, 1000, None), ('Sim 3', lg(100) + lg(100), 4, None), ('Sim 3', 500 / 5, 100, None), ('Sim 3', lg(1 / 1000), -3, None),
    ('3a', lb(4, 2) + lb(4, 8), 2, None), ('3a', lb(5, 50) - lb(5, 2), 2, None), ('3a', lg(250) + lg(4), 3, None),
    ('3b', 6 * 7, 42, None), ('3b', 48 / 6, 8, None),
    ('3c', lg(2), 0.301, 3), ('3c', lg(7), 0.845, 3), ('3c', 0.301 + 0.845, 1.146, 3), ('3c', lg(14), 1.146, 3),
    ('3c', 0.845 - 0.301, 0.544, 3), ('3c', lg(3.5), 0.544, 3), ('3c', lg(70), 1.845, 3),
    ('3d', lg(20) + lg(30), lg(600), None), ('3e', lb(3, 9 * 81), 6, None),
    # Kapitel 4
    ('Clip potenz', lb(2, 8**2), 6, None), ('Clip potenz', lg(sqrt(1000)), 1.5, None), ('Clip potenz', 3 * lb(6, 2) + lb(6, 27), 3, None),
    ('Clip potenz', lg(1000**2), 6, None), ('Clip potenz', 2 * lg(5) + lg(4), 2, None),
    ('Kontrolle potenz', lb(3, 9**5), 10, None), ('Kontrolle potenz', lg(100**(1 / 3)), 2 / 3, None), ('Kontrolle potenz', 3 * lg(2) + lg(125), 3, None),
    ('Fest 4', lg((-10)**2), 2, None),
    ('Umformer 3', 2 * lg(5) + lg(40), 3, None), ('Umformer 5', lg(sqrt(100)), 1, None), ('Umformer 5', sqrt(lg(100)), sqrt(2), None),
    ('4a', lb(2, 4**7), 14, None), ('4a', lg(sqrt(10**5)), 2.5, None), ('4a', lb(5, 25**(1 / 3)), 2 / 3, None),
    ('4b', lb(2, 16), 4, None), ('4b', lg(100), 2, None),
    ('4c', 2 * lb(3, 6) - lb(3, 4), 2, None), ('4c', 0.5 * lb(2, 36) - lb(2, 3), 1, None),
    ('4d', lg(10**2), 2, None), ('4d', lg(10)**2, 1, None), ('4d', lg(100**2), lg(100)**2, None), ('4e', 10 * lg(2), 3.01, 2),
    # Kapitel 5
    ('Clip basiswechsel', lg(20), 1.301, 3), ('Clip basiswechsel', lg(2), 0.301, 3), ('Clip basiswechsel', lb(2, 20), 4.32, 2),
    ('Clip basiswechsel', log(20), 2.996, 3), ('Clip basiswechsel', log(2), 0.693, 3), ('Clip basiswechsel', e, 2.718, 3),
    ('Clip basiswechsel', lb(4, 8), 1.5, None), ('Clip basiswechsel', lb(8, 4), 2 / 3, None), ('Clip basiswechsel', lg(20 / 2), 1, None),
    ('Kontrolle basiswechsel', lb(9, 27), 1.5, None), ('Kontrolle basiswechsel', lb(2, 7), 2.81, 2), ('Kontrolle basiswechsel', 1 / 2.81, 0.36, 2),
    ('Kontrolle basiswechsel', lg(80) / lg(2), lb(2, 80), None),
    ('Fest 5', lg(2) / lg(20), 0.23, 2), ('Fest 5', 1.3 / 0.3, 4.33, 2),
    ('Sim 5', lb(8, 32), 5 / 3, None), ('Sim 5', lb(25, 5), 0.5, None), ('Sim 5', lb(100, 1000), 1.5, None), ('Sim 5', lb(2, 1000), 9.966, 3),
    ('5a', lb(16, 8), 0.75, None), ('5a', lb(27, 81), 4 / 3, None), ('5a', lb(100, 0.1), -0.5, None),
    ('5b', lb(3, 50), 3.56, 2), ('5b', lb(7, 300), 2.93, 2), ('5b', lb(0.5, 10), -3.32, 2), ('5b', 2**3.32, 10, 0),
    ('5c', lb(2, 5), 2.32, 2), ('5c', 1 / 2.32, 0.43, 2), ('5c', lb(5, 2), 0.43, 2), ('5c', 2 * 2.32, 4.64, 2), ('5c', lb(2, 25), 4.64, 2),
    ('5c', 2.32 / 2, 1.16, 2), ('5c', lb(4, 5), 1.16, 2),
    ('5d', lb(2, 12), 3.58, 2), ('5d', lg(12) - lg(2), 0.78, 2), ('5e', lb(0.8, 0.5), 3.11, 2), ('5e', 0.8**3, 0.512, None),
    ('Fest 2', lb(5, 100), 2.86, 2), ('Fest 2', lb(5, 100), 2.9, 1), ('3e', lb(4, 16 * 64), 5, None), ('3e', lb(4, 16) + lb(4, 64), 5, None),
    ('4d', lb(5, 1000) - lb(5, 8), 3, None), ('4d', 3 * lb(5, 1.25), 0.42, 2), ('Umformer 3', 2 * lg(4) + lg(625), 4, None),
    ('Sim 3', lg(40) + lg(25), 3, None), ('Sim 5', lb(32, 16), 0.8, None), ('Kontrolle produkt', lg(100) - lg(10), 1, None),
    ('Kontrolle produkt', lg(90), 1.95, 2), ('Kontrolle produkt', lg(100) / lg(10), 2, None), ('Clip produkt', lg(900), 2.95, 2),
    ('Clip potenz', lg(1000**2), 6, None), ('Clip potenz', lg(1000)**2, 9, None), ('Kontrolle basiswechsel', lb(5, 12), 1.54, 2),
    # Gesamttest und Bewertungspaket (samt Fehlerwerten), Fassung vom 25.12.2026
    ('G1', 3**-4, 1 / 81, None), ('G1', 7**3, 343, None), ('G1 Fehler', 343 / 3, 114.3, 1),
    ('G2', lb(0.25, 16), -2, None), ('G2', 0.25**-2, 16, None), ('G2 Fehler', 0.25**2, 1 / 16, None),
    ('G3', lg(0.000001), -6, None), ('G3', lb(36, 6), 0.5, None), ('G3', 5**lb(5, 9), 9, None), ('G3', 3**2, 9, None), ('G3', 3**3, 27, None),
    ('G3', lb(3, 10), 2.1, 1), ('G3', lb(3, 20), 2.73, 2),
    ('G4', lb(12, 3) + lb(12, 48), 2, None), ('G4', lg(30), 1.477, 3), ('G4', lg(0.3), -0.523, 3),
    ('G4 Fehler', 3 + 48, 51, None), ('G4 Fehler', 0.477 / 10, 0.0477, None), ('G4 Fehler', 0.3 * 0.477, 0.1431, None), ('G4 Fehler', 10 * 0.477, 4.77, None),
    ('G5', lb(2, 8 * 32), 8, None), ('G5', lb(2, 8) + lb(2, 32), 8, None), ('G5', 8 * 32, 256, None), ('G5', 2**8, 256, None),
    ('G5', lb(2, 4 + 4), 3, None), ('G5', lb(2, 4) + lb(2, 4), 4, None),
    ('G6', lb(3, 27**4), 12, None), ('G6', lg(1000), 3, None), ('G6', lb(6, 8) / 3 + lb(6, 18), 2, None), ('G6', 8**(1 / 3), 2, None),
    ('G6 Fehler', 4 * 27, 108, None), ('G6 Fehler', 8 / 3 * 18, 48, None), ('G6 Fehler', 8 * 18, 144, None),
    ('G7', lb(125, 25), 2 / 3, None), ('G7 Fehler', 25 / 125, 0.2, None), ('G7 Fehler', lb(25, 125), 1.5, None),
    ('G8', lb(6, 40), 2.06, 2), ('G8', lb(1.2, 5), 8.83, 2), ('G8', 1.2**8, 4.3, 1), ('G8', 1 / 1.77, 0.56, 2), ('G8', lb(7, 3), 0.56, 2),
    ('G8', 1.77 / 2, 0.885, None), ('G8', lb(9, 7), 0.89, 2), ('G8', lb(3, 7), 1.77, 2), ('G8', lb(7, 3), 0.5646, 4), ('G8', lb(9, 7), 0.8856, 4),
    ('G8 Fehler', lg(40 / 6), 0.82, 2), ('G8 Fehler', lg(6) / lg(40), 0.49, 2), ('G8 Fehler', 1.60 / 0.78, 2.05, 2), ('G8 Fehler', 5 / 1.2, 4.17, 2),
    ('G8 Fehler', lb(5, 1.2), 0.11, 2), ('G8 Fehler', 0.699 / 0.079, 8.85, 2), ('G8 Fehler', 0.7 / 0.079, 8.86, 2), ('G8 Fehler', 0.70 / 0.08, 8.75, None),
    ('G8 Fehler', 2 * 1.77, 3.54, None), ('G8 Fehler', 3 * 1.77, 5.31, None), ('G8 Fehler', 1.77 / 3, 0.59, None), ('G8 Fehler', 1.77**2, 3.13, 2),
]

fehler = 0
for quelle, wert, soll, stellen in FEST:
    wert, soll = float(wert), float(soll)
    ok = abs(wert - soll) < 1e-9 * max(1, abs(soll)) if stellen is None else round(wert, stellen) == round(soll, stellen)
    if not ok:
        fehler += 1
        print('FALSCH', quelle, wert, soll, stellen)
# G5-Sonderfall im Raster: 8 : 2 = 4 (der Divisionsfehler gibt links zufällig den Wert der rechten Seite)
assert 8 / 2 == 4 and 4 / 2 == 2
# Einschachteln der Themen: 16 < 20 < 32, 27 < 40 < 81, 64 < 100 < 128, 100 < 350 < 1000, 125 < 200 < 625
assert 1.2**8 < 5 < 1.2**9 and 5**2.8 < 100 < 5**2.9
for a, b, n in [(2, 20, 4), (3, 40, 3), (2, 100, 6), (10, 350, 2), (2, 50, 5), (10, 7000, 3), (5, 100, 2)]:
    assert a**n < b < a**(n + 1), (a, b, n)
print('%d Behauptungen geprüft, %d falsch' % (len(FEST), fehler))
raise SystemExit(1 if fehler else 0)
