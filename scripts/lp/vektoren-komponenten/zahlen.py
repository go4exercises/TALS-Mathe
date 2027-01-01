#!/usr/bin/env python3
"""Rechnet jede Zahl des Leitprogramms «Vektoren: Begriff und Komponenten» nach (27.12.2026).

    python3 scripts/lp/vektoren-komponenten/zahlen.py

Jede Zeile ist eine Behauptung, die auf der Seite, in einem Clip, im Gesamttest oder im Bewertungspaket steht.
Schlägt eine fehl, bricht das Skript ab. Die Ausgabe nennt die gerundeten Werte, wie sie im Text stehen müssen.
"""
import math
from fractions import Fraction as F


def v(*k):
    return tuple(k)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mal(s, a):
    return tuple(s * x for x in a)


def betrag(a):
    return math.sqrt(sum(x * x for x in a))


def polar(a):
    """(r, phi) mit 0 <= phi < 360, phi gegen die positive x-Achse."""
    r = betrag(a)
    return r, math.degrees(math.atan2(a[1], a[0])) % 360


def komp(r, phi):
    return r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi))


def roh(a):
    """Was der Rechner mit arctan(a2/a1) zeigt."""
    return math.degrees(math.atan(a[1] / a[0]))


def r2(x):
    """Runden wie von Hand (halbe vom Betrag weg), zwei Dezimalen."""
    return math.copysign(math.floor(abs(x) * 100 + 0.5) / 100, x) + 0.0


def gleich(a, b, tol=1e-9):
    assert all(abs(x - y) < tol for x, y in zip(a, b)), (a, b)


def nah(x, soll, tol=0.005):
    assert abs(x - soll) <= tol + 1e-12, (x, soll)


def lgs(a, b, c):
    """s·a + t·b = c, exakt."""
    det = a[0] * b[1] - a[1] * b[0]
    assert det != 0
    return F(c[0] * b[1] - c[1] * b[0], det), F(a[0] * c[1] - a[1] * c[0], det)


# ------------------------------------------------------------------ Vortest
assert math.hypot(8, 15) == 17 and math.sqrt(6.5 ** 2 - 2.5 ** 2) == 6
nah(12 * math.cos(math.radians(35)), 9.83); nah(12 * math.sin(math.radians(35)), 6.88)
nah(math.degrees(math.atan(5 / 8)), 32.01)
assert math.cos(math.radians(160)) < 0 < math.sin(math.radians(160))
nah(math.tan(math.radians(220)), math.tan(math.radians(40)), 1e-9)
assert 2 * 2 + 3 == 7 and 2 - 3 * 3 == -7
assert math.sqrt(2 ** 2 + 6 ** 2 + 9 ** 2) == 11

# ------------------------------------------------------------------ Kapitel 1
gleich(sub(v(6, 2), v(1, 4)), v(5, -2))                    # Festhalten: A(1|4), B(6|2)
gleich(sub(v(5, 1, -1), v(2, -1, 3)), v(3, 2, -4))         # Festhalten 3D
gleich(sub(v(2, 1), v(-4, -3)), v(6, 4))                   # Leiste 3
gleich(sub(v(4, -1), v(6, 3)), v(-2, -4))                  # Leiste 5
gleich(sub(v(-1, 4), v(3, -2)), v(-4, 6))                  # 1a (i)
gleich(sub(v(5, -1), v(-2, -5)), v(7, 4))                  # 1a (ii)
gleich(sub(v(1, 5, 2), v(4, 0, -3)), v(-3, 5, 5))          # 1a (iii)
PF = {'p1': (v(-6, 2), v(-2, 3)), 'p2': (v(0, -4), v(4, -3)), 'p3': (v(1, 1), v(5, 0)), 'p4': (v(-1, -1), v(-5, -2)), 'p5': (v(2, 1), v(3, 5))}
assert [sub(b, a) for a, b in PF.values()] == [(4, 1), (4, 1), (4, -1), (-4, -1), (1, 4)]   # 1b
gleich(add(v(1, 1), sub(v(8, 5), v(6, 2))), v(3, 4)); gleich(sub(v(8, 5), v(3, 4)), sub(v(6, 2), v(1, 1)))   # 1c: D(3|4)
gleich(sub(v(5, 3), v(2, 7)), v(3, -4)); gleich(add(v(2, 7), v(-3, 4)), v(-1, 11))            # 1d

# ------------------------------------------------------------------ Kapitel 2
a, b = v(2, 3), v(4, -1)                                    # Festhalten
gleich(add(a, b), v(6, 2)); gleich(sub(a, b), v(-2, 4)); gleich(mal(3, a), v(6, 9)); gleich(mal(-1, b), v(-4, 1))
gleich(add(v(1, -2, 4), v(3, 5, -1)), v(4, 3, 3))
gleich(mal(F(1, 2), add(v(-2, 5), v(6, 1))), v(2, 3))       # Mittelpunkt (auch 2e)
gleich(sub(v(2, 5), v(4, 1)), v(-2, 4))                     # Leiste 1: a = (4,1), Summe (2,5)
gleich(sub(v(5, 2), v(1, 4)), v(4, -2))                     # Leiste 3: a − b = (1,4)
gleich(sub(v(3, 4), v(5, 0)), v(-2, 4))                     # Leiste 4
gleich(mal(-1.5, v(4, -2)), v(-6, 3)); gleich(mal(-3, v(-2, 1)), v(6, -3))   # Leiste 5, 6
a, b = v(5, -2), v(-3, 4)                                   # 2a
gleich(add(a, b), v(2, 2)); gleich(sub(a, b), v(8, -6)); gleich(sub(mal(3, a), mal(2, b)), v(21, -14))
gleich(add(mal(-1, a), mal(0.5, b)), v(-6.5, 4))
u, w = v(2, 0, -1), v(-4, 3, 5)                             # 2b
gleich(add(u, w), v(-2, 3, 4)); gleich(sub(mal(2, u), w), v(8, -3, -7))
a, b = v(3, -1), v(2, 3)                                    # 2c
gleich(add(a, b), v(5, 2)); gleich(sub(a, b), v(1, -4))
gleich(mal(F(-2, 3), v(6, -9)), v(-4, 6)); assert F(6, 2) != F(14, 5); gleich(mal(-3, v(1, -2, 3)), v(-3, 6, -9))   # 2d
gleich(add(v(-2, 5), mal(F(1, 4), sub(v(6, 1), v(-2, 5)))), v(0, 4))        # 2e

# ------------------------------------------------------------------ Kapitel 3
assert betrag(v(-12, 16)) == 20 and betrag(v(4, -4, 7)) == 9 and (-12 / 20, 16 / 20) == (-0.6, 0.8)   # Festhalten 3
assert betrag(v(4, 3)) == 5 == betrag(v(4, -3)) and betrag(add(v(4, 3), v(4, -3))) == 8
assert betrag(v(-12, 5)) == 13 and betrag(v(1, -4, 8)) == 9
nah(betrag(v(2, -6)), 6.32); assert 2 * 2 + 6 * 6 == 40
AB, BC, AC = sub(v(7, 3), v(1, 1)), sub(v(3, 5), v(7, 3)), sub(v(3, 5), v(1, 1))       # 3b
assert [sum(x * x for x in k) for k in (AB, BC, AC)] == [40, 20, 20]
nah(betrag(AB), 6.32); nah(betrag(BC), 4.47)
assert betrag(v(-15, 8)) == 17; nah(-15 / 17, -0.88); nah(8 / 17, 0.47); gleich(mal(-2, v(-15, 8)), v(30, -16))   # 3c
assert 10 * 10 + 24 * 24 == 26 * 26 and 676 - 576 == 100     # 3d
nah(betrag(v(1, 2)), 2.24); nah(betrag(v(3, -1)), 3.16); nah(betrag(v(4, 1)), 4.12); nah(betrag(v(1, 2)) + betrag(v(3, -1)), 5.40)   # 3e
assert betrag(v(6, -8)) == 10                               # Leiste 3

# ------------------------------------------------------------------ Kapitel 4
print('Festhalten (4; 150°):', [r2(x) for x in komp(4, 150)])
r, p = polar(v(-5, -2)); print('(-5,-2): r = %.4f, roh = %.4f, phi = %.4f' % (r, roh(v(-5, -2)), p))
nah(r, 5.39); nah(roh(v(-5, -2)), 21.80); nah(p, 201.80)
gleich(komp(6, 120), (-3, 5.196152), 1e-5); gleich(komp(5, 270), (0, -5)); gleich(komp(8, 300), (4, -6.928203), 1e-5)
nah(roh(komp(4, 150)), -30, 1e-9); nah(roh(komp(4, 240)), 60, 1e-9)
for r, p, soll in ((8, 40, (6.13, 5.14)), (5, 200, (-4.70, -1.71)), (12, 315, (8.49, -8.49))):   # 4a
    k = komp(r, p); print('4a', r, p, [r2(x) for x in k]); gleich([r2(x) for x in k], soll)
for a, rs, ps in ((v(7, 3), 7.62, 23.20), (v(-4, 7), 8.06, 119.74), (v(-2, -9), 9.22, 257.47)):   # 4b
    r, p = polar(a); print('4b', a, '%.4f %.4f roh %.4f' % (r, p, roh(a))); nah(r, rs); nah(p, ps)
nah(roh(v(-4, 7)), -60.26); nah(roh(v(-2, -9)), 77.47)
nah(roh(v(-6, 4)), -33.69); nah(polar(v(-6, 4))[1], 146.31); nah(betrag(v(-6, 4)), 7.21)       # 4c
F1, F2 = komp(40, 30), komp(25, 140)                         # 4d
S = add(F1, F2); r, p = polar(S)
print('4d', [r2(x) for x in F1], [r2(x) for x in F2], [r2(x) for x in S], '%.4f %.4f' % (r, p))
gleich([r2(x) for x in F1], (34.64, 20)); gleich([r2(x) for x in F2], (-19.15, 16.07)); gleich([r2(x) for x in S], (15.49, 36.07))
nah(r, 39.26); nah(p, 66.76)
# mit gerundeten Komponenten weitergerechnet: gleiche Werte?
nah(betrag(v(15.49, 36.07)), 39.26, 0.01); nah(polar(v(15.49, 36.07))[1], 66.76, 0.01)

# ------------------------------------------------------------------ Kapitel 5
assert lgs(v(3, 1), v(-1, 2), v(7, 7)) == (3, 2)             # Festhalten
assert lgs(v(3, 1), v(1, 2), v(5, 5)) == (1, 2)              # Leiste 1
assert lgs(v(2, -1), v(1, 2), v(-3, 4)) == (-2, 1)           # Leiste 2
assert lgs(v(2, 2), v(-2, 1), v(4, 1)) == (1, -1)            # Leiste 3
assert lgs(v(4, 2), v(-2, 2), v(3, 6)) == (F(3, 2), F(3, 2))  # Leiste 4
assert lgs(v(2, -1), v(1, 3), v(-5, F(5, 2))) == (F(-5, 2), 0)   # Leiste 5
for s, t in ((-1, 0), (1, -1), (-3, 1), (2, F(-3, 2))): gleich(add(mal(s, v(1, 2)), mal(t, v(2, 4))), v(-1, -2))   # Leiste 6
a, b = v(2, -5), v(3, 1)                                     # 5a
gleich(add(mal(2, a), b), v(7, -9)); gleich(add(mal(-1, a), mal(3, b)), v(7, 8))
assert lgs(v(2, 1), v(-1, 2), v(1, 8)) == (2, 3)             # 5b
assert lgs(v(2, 3), v(1, -2), v(4, -1)) == (1, 2)            # 5c
gleich(mal(2, v(1, -2)), v(2, -4))                           # 5c: Parallele trifft die Gerade von b in (2|-4)
for s_, t_ in ((5, 0), (3, 1), (1, 2)):                      # Festhalten 5: unendlich viele Zerlegungen
    gleich(add(mal(s_, v(3, 2)), mal(t_, v(6, 4))), v(15, 10))
nah(betrag(v(1.0, 2.4)), 2.6, 1e-9); nah(math.degrees(math.atan(2.4 / 1.0)), 67.38); assert 120 / 2.4 == 50 and 50 * 1.0 == 50   # 5d
nah(betrag(v(50, 120)), 130, 1e-9)
gleich(mal(-3, v(2, -1)), v(-6, 3))                          # 5e
for s_, t_ in ((-4, 0), (-1, 1), (2, 2)):                    # 5e (ii)
    gleich(add(mal(s_, v(2, -1)), mal(t_, v(-6, 3))), v(-8, 4))
gleich(add(v(-6, 3), mal(3, v(2, -1))), v(0, 0))

# ------------------------------------------------------------------ Gesamttest (Fassung nach der Prüfung, 27.12.2026)
# G1: Bild A(−5 | 2), B(4 | −1); Pfeil endet in D(6 | 4); Abstand im Raum
gleich(sub(v(4, -1), v(-5, 2)), v(9, -3)); gleich(sub(v(6, 4), v(9, -3)), v(-3, 7))
gleich(sub(v(3, -13, 15), v(1, -3, 4)), v(2, -10, 11)); assert betrag(v(2, -10, 11)) == 15 and 11 ** 2 == 121
# G2: a + 2x = b; Kette, Differenz; k für kollinear
a, b = v(-1, 5), v(5, 1)
gleich(mal(F(1, 2), sub(b, a)), v(3, -2)); gleich(add(a, mal(2, v(3, -2))), b)
gleich(add(a, b), v(4, 6)); gleich(sub(a, b), v(-6, 4)); gleich(mal(-3, a), v(3, -15))
# G3: Betrag, Einheitsvektor, 50 Einheiten von A(3 | −10) aus, Betrag der Summe
assert betrag(v(-7, 24)) == 25 and 24 ** 2 == 576; gleich(mal(1 / 25, v(-7, 24)), v(-0.28, 0.96))
gleich(mal(50, v(-0.28, 0.96)), v(-14, 48)); gleich(add(v(3, -10), mal(2, v(-7, 24))), v(-11, 38))
assert betrag(add(v(-7, 24), v(7, 24))) == 48 and betrag(v(7, 24)) == 25
# G4: c = 2a − b; Schnittpunkte der Parallelen im Lösungsbild
assert lgs(v(5, 2), v(1, -3), v(9, 7)) == (2, -1)
gleich(mal(2, v(5, 2)), v(10, 4)); gleich(mal(-1, v(1, -3)), v(-1, 3)); gleich(add(v(10, 4), v(-1, 3)), v(9, 7))
# G5
k = komp(9, 250); print('G5a', [r2(x) for x in k]); gleich([r2(x) for x in k], (-3.08, -8.46))
r, p = polar(v(-7, 4)); print('G5b %.4f %.4f roh %.4f' % (r, p, roh(v(-7, 4)))); nah(r, 8.06); nah(p, 150.26); nah(roh(v(-7, 4)), -29.74)
nah(roh(v(-8, -3)), 20.56); nah(polar(v(-8, -3))[1], 200.56); nah(polar(v(8, 3))[1], 20.56); assert F(-3, -8) == F(3, 8) == F(375, 1000)
# G6: g = v + w, gesucht v = g − w
G, Wd = komp(210, 65), komp(50, 200)
V = sub(G, Wd); r, p = polar(V)
print('G6', [r2(x) for x in G], [r2(x) for x in Wd], [r2(x) for x in V], '%.4f %.4f' % (r, p))
gleich([r2(x) for x in G], (88.75, 190.32)); gleich([r2(x) for x in Wd], (-46.98, -17.10)); nah(r, 247.89); nah(p, 56.80)
Vr = (r2(88.75 + 46.98), r2(190.32 + 17.10)); gleich(Vr, (135.73, 207.42)); gleich([r2(x) for x in V], (135.73, 207.43))
print('G6 mit gerundeten Komponenten:', betrag(Vr), polar(Vr)[1]); nah(betrag(Vr), 247.88); nah(polar(Vr)[1], 56.80)
print('alle Zahlen bestätigt')

# ------------------------------------------------------------------ Bewertungspaket: Fehlerfälle und Folgewerte
gleich(sub(v(-5, 2), v(4, -1)), v(-9, 3)); gleich(add(v(6, 4), v(9, -3)), v(15, 1)); gleich(sub(v(6, 4), v(-9, 3)), v(15, 1))   # G1
gleich(add(v(1, -3, 4), v(3, -13, 15)), v(4, -16, 19)); assert 2 - 10 + 11 == 3 and math.sqrt(4 - 100 + 121) == 5
gleich(sub(a, b), v(-6, 4)); gleich(mal(F(1, 2), sub(a, b)), v(-3, 2)); gleich(mal(F(1, 2), add(a, b)), v(2, 3)); gleich(sub(b, a), v(6, -4))   # G2
gleich(v(a[0] - b[0], a[1] + b[1]), v(-6, 6)); assert F(3, -1) * 5 == -15 and F(-1, 5) * 3 == F(-3, 5) and 5 / F(3, -1) == F(-5, 3)   # k: richtig · Verhältnis über Kreuz · Faktor verkehrt
assert -7 + 24 == 17 and 7 + 24 == 31; print('G3 falsch: Minus nicht geklammert', r2(math.sqrt(-49 + 576))); nah(math.sqrt(527), 22.96)       # G3
gleich(add(v(3, -10), mal(50, v(0.28, 0.96))), v(17, 38)); gleich(add(v(3, -10), v(-7, 24)), v(-4, 14))
gleich(add(v(3, -10), mal(-2, v(-7, 24))), v(17, -58)); gleich(add(v(3, -10), mal(50, v(-7, 24))), v(-347, 1190))
assert lgs(v(5, 1), v(2, -3), v(9, 7)) == (F(41, 17), F(-26, 17))                                                                       # G4: Zeilen und Spalten gemischt
k = komp(9, 250); print('G5a vertauscht', r2(k[1]), r2(k[0]), '· RAD', r2(9 * math.cos(250)), r2(9 * math.sin(250)))
gleich((r2(9 * math.cos(250)), r2(9 * math.sin(250))), (2.17, -8.73))
assert -7 + 4 == -3 and 7 + 4 == 11; nah(math.sqrt(49 - 16), 5.74); nah(-roh(v(-7, 4)), 29.74); nah(roh(v(-7, 4)) + 360, 330.26)        # G5b
nah(polar(v(-7, 4))[1] - 360, -209.74); nah(polar(v(-7, 4))[1] + 360, 510.26)
G2_, W2_ = (G[1], G[0]), (Wd[1], Wd[0]); V2 = sub(G2_, W2_)                                                                            # G6: cos und sin vertauscht
print('G6 vertauscht', [r2(x) for x in G2_], [r2(x) for x in W2_], [r2(x) for x in V2], r2(betrag(V2)), r2(polar(V2)[1]))
nah(betrag((207.42, 135.73)), 247.88); nah(polar((207.42, 135.73))[1], 33.20)
W3 = komp(50, 20); V3 = sub(G, W3); S = add(G, Wd)                                                                                     # Wind mit 20° = Wind addiert
gleich([r2(x) for x in W3], (46.98, 17.10)); gleich([r2(x) for x in V3], (41.77, 173.22)); gleich([r2(x) for x in S], (41.77, 173.22))
nah(betrag((41.77, 173.22)), 178.19); nah(polar((41.77, 173.22))[1], 76.44)
assert 210 - 50 == 160 and 210 + 50 == 260 and (65 + 200) / 2 == 132.5
Vg = (round(G[0]) - round(Wd[0]), round(G[1]) - round(Wd[1])); assert Vg == (136, 207) and round(betrag(Vg)) == 248 and round(polar(Vg)[1]) == 57
gleich((r2(210 * math.cos(65)), r2(210 * math.sin(65))), (-118.12, 173.63)); gleich((r2(50 * math.cos(200)), r2(50 * math.sin(200))), (24.36, -43.66))   # RAD
print('Bewertungspaket bestätigt')

# ------------------------------------------------------------------ Clips
gleich(add(v(6, -1), v(-1, 5)), v(5, 4)); gleich(sub(v(6, -1), v(-1, 5)), v(7, -6)); gleich(mal(-2, v(-3, 1)), v(6, -2))
gleich(sub(v(1, -2), v(-6, 2)), v(7, -4)); gleich(sub(v(5, 1, -1), v(2, -3, 1)), v(3, 4, -2))
gleich(sub(v(2, 3), v(-5, 5)), v(7, -2)); gleich(add(v(3, -2), v(-5, 4)), v(-2, 2)); gleich(sub(v(5, 1), v(-2, 6)), v(7, -5))
gleich(add(v(3, -5), v(-4, 2)), v(-1, -3)); gleich(sub(v(3, -5), v(-4, 2)), v(7, -7)); gleich(add(v(2, 6), v(-5, -3)), v(-3, 3))
gleich(mal(-2, v(4, -5)), v(-8, 10)); gleich(mal(F(-1, 3), v(9, -6)), v(-3, 2)); assert F(6, 9) != F(-9, -6)
assert betrag(v(8, 6)) == 10 and betrag(v(-4, 3)) == 5 and betrag(v(2, 3, 6)) == 7 and betrag(v(-5, 12)) == 13
assert betrag(v(-6, -8)) == 10 and betrag(v(-8, -6)) == 10 and betrag(v(-2, 1, 2)) == 3
nah(betrag(v(5, -3)), 5.83); nah(betrag(add(v(8, 6), v(-4, 3))), 9.85); gleich(add(v(8, 6), v(-4, 3)), v(4, 9))
nah(betrag(add(v(-4, 3), v(3, 0))), 3.16); assert betrag(v(3, 0)) == 3
k = komp(5, 35); nah(k[0], 4.10); nah(k[1], 2.87); k = komp(5, 145); nah(k[0], -4.10); nah(k[1], 2.87)
r, p = polar(v(6, 5)); nah(r, 7.81); nah(p, 39.81); nah(polar(v(-6, -5))[1], 219.81); nah(polar(v(6, -5))[1], 320.19); nah(roh(v(6, -5)), -39.81)
k = komp(10, 120); nah(k[0], -5); nah(k[1], 8.66); k = komp(8, 30); nah(k[0], 6.93); nah(k[1], 4); k = komp(6, 270); nah(k[0], 0); nah(k[1], -6)
nah(polar(v(-3, 3))[1], 135); nah(roh(v(-3, 3)), -45)
gleich(add(mal(2, v(1, -2)), v(3, 3)), v(5, -1)); assert lgs(v(1, -2), v(3, 3), v(8, 2)) == (2, 2); assert lgs(v(1, -2), v(3, 3), v(1, 7)) == (-2, 1)
gleich(mal(-2, v(3, -1)), v(-6, 2)); gleich(add(v(40, 30), v(-10, 20)), v(30, 50)); nah(betrag(v(30, 50)), 58.31)
gleich(add(mal(2, v(-3, -1)), v(-1, 5)), v(-7, 3)); gleich(add(v(-3, -1), v(-1, 5)), v(-4, 4)); gleich(add(v(-3, -1), mal(2, v(-1, 5))), v(-5, 9))
assert lgs(v(2, 0), v(0, 3), v(6, -6)) == (3, -2); assert lgs(v(4, 1), v(-2, 3), v(8, 9)) == (3, 2)
gleich(mal(-2, v(-2, 1)), v(4, -2)); gleich(add(v(4, -2), v(-2, 1)), v(2, -1)); gleich(add(v(30, 40), v(-30, 40)), v(0, 80))
assert betrag(v(30, 40)) == 50
print('Clips bestätigt')
