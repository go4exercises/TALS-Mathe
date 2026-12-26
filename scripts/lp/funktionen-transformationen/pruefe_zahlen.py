"""Rechnet die fest gesetzten Zahlen des Leitprogramms Funktionen: Graphen und Transformationen nach
(Seite, Clips, Gesamttest, Bewertungspaket). Jede Zeile ist eine Behauptung aus dem Material.

  python3 scripts/lp/funktionen-transformationen/pruefe_zahlen.py
"""
from math import sqrt, log2, isclose

n = 0


def ok(bed, was):
    global n
    n += 1
    if not bed:
        raise SystemExit('[FEHLER] ' + was)


def wurzel_von(f, a, b):
    for _ in range(80):
        m = (a + b) / 2
        a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
    return a


# Kapitel 1
ok(2 ** -3 == 0.125 and isclose(sqrt(0.09), 0.3) and log2(1 / 16) == -4 and isclose(1 / -0.2, -5), '1a')
ok(2 ** 3 == 8 and 3 ** 2 == 9 and 2 ** -2 == 0.25 and sqrt(9) == 3 and (-2) ** 3 == -8, '1c, Leiste 1, Kontrollclip 1')
# Kapitel 2
ok(sqrt(5 - 1) - 2 == 0 and 1 / (3 - 2) + 1 == 2 and 1 / (1 - 2) + 1 == 0 and log2(-2 + 4) - 1 == 0, '2b, 2c, 2d')
ok(2 ** (2 - 2) + 3 == 4 and sqrt(6 - 5) - 2 == -1 and 1 / (-2 + 3) + 3 == 4, 'Leiste 2')
ok(2 ** (1 - 1) - 2 == -1 and 1 / (0 + 1) + 2 == 3, 'Kontrollclip 2')
# Kapitel 3
ok(-2 * sqrt(4) == -4 and -2 / (0 + 1) + 1 == -1 and -2 ** 2 + 4 == 0 and sqrt(-(-2 - 2)) == 2 and -0.5 * (0 - 2) ** 2 + 3 == 1, 'Leiste 3')
ok(2 * sqrt(5 - 1) - 3 == 1 and 2 / (3 - 1) - 1 == 0 and 2 / (2 - 1) - 1 == 1, 'Clip 3 und Festhalten 3')
ok(-2 * sqrt(0 + 1) + 3 == 1 and -2 * sqrt(3 + 1) + 3 == -1, '3a Punkte')
ok(3 / (2 - 1) - 2 == 1 and 3 / (4 - 1) - 2 == -1 and 3 / (0 - 1) - 2 == -5, '3b')
ok(2 * 2 ** 1 - 3 == 1 and 2 * 2 ** 0 - 3 == -1, '3c')
ok(2 * (3 - 1) ** 2 - 2 == 6 and -2 / 2 + 1 == 0 and 3 * sqrt(-1 + 2) - 1 == 2 and -sqrt(4) + 2 == 0, 'Kontrollclip 3')
# Kapitel 4
ok(all(x * x - 3 == x - 1 for x in (-1, 2)) and 0 - 3 < 0 - 1 and not (4 - 3 < -2 - 1) and not (9 - 3 < 3 - 1),
   'Festhalten 4 / Clip 4: x² − 3 und x − 1, drei Testwerte')
# Festhalten 4, Beispiel mit Lücke: 2/x > x + 1 → 𝕃 = ]−∞; −2[ ∪ ]0; 1[
ok(all(isclose(2 / x, x + 1) for x in (-2, 1)) and all(x * x + x - 2 == 0 for x in (-2, 1))
   and [(2 / t, t + 1, 2 / t > t + 1) for t in (-4, -1, 0.5, 2)] == [(-0.5, -3, True), (-2, 0, False), (4, 1.5, True), (1, 3, False)],
   'Festhalten 4: 2/x > x + 1 mit Lücke')
ok(all((2 / x > x + 1) == (x < -2 or 0 < x < 1) for x in [i / 16 for i in range(-160, 161) if i not in (0, -32, 16)]),
   'Festhalten 4: Lösungsmenge von 2/x > x + 1 am Raster')
ok(2 ** 2 == 6 - 2, '2^x = 6 − x bei 2')
w = wurzel_von(lambda x: 2 ** x - (5 - x), 1, 2)
ok(1.71 < w < 1.72 and round(2 ** 1.6, 3) == 3.031 and round(2 ** 1.7, 3) == 3.249 and round(2 ** 1.8, 3) == 3.482
   and round(2 ** 1.9, 3) == 3.732, 'Tabelle 2^x = 5 − x')
ok(round(2 ** 1.715, 4) == 3.283 and isclose(5 - 1.715, 3.285) and 2 ** 1.715 < 5 - 1.715 and 1.715 < w and round(w, 2) == 1.72,
   'Festhalten 4: Wert in der Mitte, x ≈ 1.72')
ok(all(isclose(4 / x, x - 3) for x in (-1, 4)), '4a (i)')
ok([(4 / t, t - 3, 4 / t > t - 3) for t in (-2, -0.5, 1, 5)] == [(-2, -5, True), (-8, -3.5, False), (4, -2, True), (0.8, 2, False)]
   and all((4 / x > x - 3) == (x < -1 or 0 < x < 4) for x in [i / 16 for i in range(-160, 161) if i not in (0, -16, 64)]),
   '4a (ii): 4/x > x − 3 → ]−∞; −1[ ∪ ]0; 4[')
ok(all(x * x - 2 * x - 3 == -x + 3 for x in (-2, 3)) and not (0 - 3 >= 3) and 16 - 8 - 3 == 5 and 9 + 6 - 3 == 12, '4b')
w = wurzel_von(lambda x: x ** 3 - (5 - x), 1, 2)
ok(1.51 < w < 1.52 and 1.5 ** 3 == 3.375 and round(1.6 ** 3, 3) == 4.096 and round(1.51 ** 3, 3) == 3.443 and round(1.52 ** 3, 3) == 3.512
   and round(1.515 ** 3, 4) == 3.4773 and isclose(5 - 1.515, 3.485) and 1.515 ** 3 < 5 - 1.515 and round(w, 2) == 1.52, '4d mit Wert in der Mitte')
f4e, g4e = (lambda x: x * x - 4 * x + 5), (lambda x: x + 1)
ok((f4e(1), g4e(1), f4e(4), g4e(4), f4e(2), g4e(2), f4e(0), g4e(0)) == (2, 2, 5, 5, 1, 3, 5, 1)
   and all((f4e(x) <= g4e(x)) == (1 <= x <= 4) for x in [i / 8 for i in range(-40, 81)]), '4e: Bild, 𝕃 = [1; 4]')
w = wurzel_von(lambda x: x ** 3 - (6 - x), 1, 2)
ok(1.5 < w < 2, 'Leiste 4, Paar C')
ok(all(x * x - 5 == 1 - x for x in (-3, 2)) and all(isclose(2 * sqrt(x), x) for x in (0, 4)), 'Leiste 4, Paare A (x² − 5, 1 − x) und B')
ok(all(x * x - 1 == 2 * x + 2 for x in (-1, 3)) and all(x * x - 1 == -x * x + 4 * x - 1 for x in (0, 2)) and (0 * 0 - 1, 2 * 2 - 1) == (-1, 3)
   and ((-2) ** 2 - 1, -(-2) ** 2 + 4 * (-2) - 1) == (3, -13), 'Kontrollclip 4, Fragen 1 und 2')
ok(all((x > 0 and 30 - 3 * x > 0) == (0 < x < 10) for x in [i / 4 for i in range(-20, 141)]) and 30 - 3 * 20 == -30
   and round(2 ** 1.715, 4) == 3.2830 and [round(x * (9 - x * x), 4) for x in (1.72, 1.73, 1.74)] == [10.3916, 10.3923, 10.3920],
   'Kontrollclip 5 Frage 5 (D = ]0; 10[), Clips: Mittenschritt 1.715 und Tabelle A = x(9 − x²)')
w = wurzel_von(lambda x: x ** 3 - (4 - x), 1, 2)
ok(1.3 < w < 1.4 and round(1.2 ** 3, 3) == 1.728 and round(1.3 ** 3, 3) == 2.197 and round(1.4 ** 3, 3) == 2.744, 'Kontrollclip 4, Frage 4')
# Kapitel 5
ok(10 * (40 - 20) == 200 and 8 * (48 - 24) == 192, 'Festhalten 5, 5a')
# Festhalten 5: Mauer nur 12 m lang → D = [14; 20[, Extremum am Rand
ok(40 - 2 * 14 == 12 and 14 * 12 == 168 and all(x * (40 - 2 * x) < 168 for x in [14 + i / 100 for i in range(1, 600)]),
   'Festhalten 5: Rand von D, 168 m²')
# 5b: Beet rundum, 32 m, x ≤ 5 → Scheitel 8 ausserhalb, Maximum am Rand
ok(16 / 2 == 8 and 5 * (16 - 5) == 55 and 4 * (16 - 4) == 48 and all(x * (16 - x) < 55 for x in [i / 100 for i in range(1, 500)]),
   '5b: Extremum am Rand, 55 m²')
ok(10 * (20 - 10) == 100, 'Rechnerclip g3-3: Zaun rundum, x(20 − x)')
A = lambda x: x * (9 - x * x)
ok([round(A(x), 3) for x in (1.6, 1.7, 1.8)] == [10.304, 10.387, 10.368] and A(1.5) == 10.125
   and [round(A(x), 4) for x in (1.72, 1.73, 1.74)] == [10.3916, 10.3923, 10.392] and round(A(1.75), 2) == 10.39, 'Rechteck unter der Parabel')
V = lambda x: x * (20 - 2 * x) * (30 - 2 * x)
ok([V(x) for x in (2, 3, 4, 5)] == [832, 1008, 1056, 1000] and round(V(3.8), 2) == 1055.49 and round(V(3.9), 2) == 1056.28
   and [round(V(x), 3) for x in (3.91, 3.92, 3.93)] == [1056.296, 1056.305, 1056.304], 'Kontrollclip 5 (Karton 20 × 30)')
V = lambda x: x * (18 - 2 * x) * (28 - 2 * x)
xm = (46 - sqrt(18 * 18 - 18 * 28 + 28 * 28)) / 6
ok([V(x) for x in (3, 4, 5)] == [792, 800, 720] and V(3.5) == 808.5 and round(V(3.6), 2) == 808.70 and round(V(3.7), 2) == 807.93
   and [round(V(x), 3) for x in (3.56, 3.57, 3.58)] == [808.741, 808.746, 808.742] and round(xm, 2) == 3.57 and round(V(xm)) == 809,
   '5c (Karton 18 × 28)')
L = lambda x: 2 * x + 50 / x
ok(L(4) == 20.5 and L(5) == 20 and round(L(6), 2) == 20.33 and round(L(4.9), 3) == 20.004 and round(L(5.1), 3) == 20.004
   and all(isclose(L(x) - 20, 2 * (x - 5) ** 2 / x, abs_tol=1e-12) for x in (0.5, 3, 4.95, 5, 5.03, 40)) and 50 / 5 == 10, '5d')
ok(6 * (6 - 3) == 18 and all(x * (6 - 0.5 * x) == 10 for x in (2, 10)) and 2 * 6 + 72 / 6 == 24
   and all(2 * x + 72 / x == 30 for x in (3, 12)) and 2 * (8 - 4) == 8 and 3 * (6 - 3) == 9, 'Leiste 5, Kontrollclip 5')
B = lambda x: x * (10 - x * x)
ok(round(B(1.875), 2) == 12.16 and B(1.875) > B(1.75) and B(1.875) > B(2) and all(B(1.875) >= B(i / 8) for i in range(0, 25)),
   'Leiste 5, Aufgabe B (y = 10 − x²)')
# Vortest
ok(sqrt(1 + 3) == 2 and sqrt(6 + 3) == 3 and 1.5 * 2 - 3 == 0 and all((x - 3) ** 2 - 4 == 0 for x in (1, 5))
   and all(x * x - x - 12 == 0 for x in (-3, 4)) and isclose(3 ** -2, 1 / 9) and 5 ** 2 == 25, 'Vortest mit 0e')
# Kapitel 2, 3: neue Teilaufgaben und Sätze
ok(3 * sqrt(0) + 2 == 2 and 3 * (sqrt(0) + 2) == 6, '3e')
ok(all(isclose(2 ** (x - 1), 0.5 * 2 ** x) for x in (-3, 0, 1, 2.5)), 'Festhalten 3: 2^(x − 1) = 0.5 · 2^x')
# Zeit und Punkte
ok(10 + 40 + 45 + 50 + 55 + 55 + 35 == 290 and (12, 14, 15, 18, 15) == (4 + 3 + 3 + 2, 3 + 3 + 3 + 3 + 2, 3 + 4 + 3 + 3 + 2, 5 + 4 + 3 + 3 + 3, 4 + 4 + 3 + 4),
   'Zeit 290 min, Punkte je Aufgabenblock')
# Gesamttest
ok(sqrt(11 - 2) == 3 and -sqrt(3 - 2) + 3 == 2 and -sqrt(6 - 2) + 3 == 1, 'G2')
ok(all(isclose(-4 / (x + 1) + 2, y) for x, y in ((0, -2), (1, 0), (3, 1), (-2, 6), (-3, 4), (-5, 3))) and not isclose(4 / (1 - 1 + 1e-9) + 2, 0), 'G3')
ok(all(x * x - 2 * x - 1 == -x * x + 4 * x + 7 for x in (-1, 4)) and 1 + 2 - 1 == 2 and 16 - 8 - 1 == 7 and -1 < 7, 'G4')
w = wurzel_von(lambda x: 2 ** x - 4 / x, 1, 2)
ok(1.455 < w < 1.46 and round(2 ** 1.5, 2) == 2.83 and round(4 / 1.5, 2) == 2.67 and round(2 ** 1.4, 3) == 2.639 and round(4 / 1.4, 3) == 2.857
   and round(2 ** 1.45, 3) == 2.732 and round(4 / 1.45, 3) == 2.759 and round(2 ** 1.46, 3) == 2.751 and round(4 / 1.46, 3) == 2.740
   and round(2 ** 1.455, 3) == 2.742 and round(4 / 1.455, 3) == 2.749, 'G5')
V100 = lambda x: x * x * (100 - 4 * x)
ok([V100(x) for x in (5, 10, 15, 20, 16, 17, 18)] == [2000, 6000, 9000, 8000, 9216, 9248, 9072] and [round(V100(x), 2) for x in (16.6, 16.7, 16.8)] == [9258.82, 9259.15, 9257.47]
   and round(100 - 4 * 16.7, 1) == 33.2 and round(V100(50 / 3)) == 9259, 'G6')
print('ALLE ZAHLEN STIMMEN (%d Gruppen).' % n)
