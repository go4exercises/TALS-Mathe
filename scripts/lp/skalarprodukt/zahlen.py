"""Rechnet die Zahlen des Leitprogramms Skalarprodukt nach (Seite, Clips, Gesamttest, Bewertungspaket) — 27.12.2026.

  python3 scripts/lp/skalarprodukt/zahlen.py

Jede Zeile nennt die Stelle und vergleicht den dort gedruckten Wert mit der Rechnung. Winkel auf zwei Dezimalen,
Cosinuswerte auf vier. Am Schluss: Punkte- und Zeitsummen und ob die gedruckten Werte in den Quellen wirklich stehen.
"""
import math
import os
import re
import sys

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
n_ok, fehler = 0, []


def sp(a, b):
    return sum(x * y for x, y in zip(a, b))


def btr(a):
    return math.sqrt(sp(a, a))


def cosw(a, b):
    return sp(a, b) / math.sqrt(sp(a, a) * sp(b, b))


def wi(a, b):
    return math.degrees(math.acos(max(-1, min(1, cosw(a, b)))))


def d(p, q):                      # Vektor von p nach q
    return tuple(y - x for x, y in zip(p, q))


def proj(a, b):                   # Normalprojektion von b auf a
    k = sp(a, b) / sp(a, a)
    return tuple(k * x for x in a)


def ok(wo, ist, soll, st=None):
    global n_ok
    if isinstance(soll, (tuple, list)):
        gut = len(ist) == len(soll) and all(abs(x - y) < 1e-9 for x, y in zip(ist, soll))
    elif st is None:
        gut = abs(ist - soll) < 1e-9
    else:
        gut = round(ist, st) == soll or abs(round(ist, st) - soll) < 1e-12
    if gut:
        n_ok += 1
    else:
        fehler.append('%s: gerechnet %r, gedruckt %r' % (wo, ist, soll))


# ---------------------------------------------------------------- Vortest
ok('0a AB', d((2, -1), (-3, 4)), (-5, 5)); ok('0a |AB|', btr((-5, 5)), 7.07, 2)
ok('0b', btr((2, -6, 3)), 7)
for w, c in ((60, 0.5), (90, 0), (120, -0.5), (180, -1)):
    ok('0c cos %d' % w, math.cos(math.radians(w)), c, 9)
ok('0d Cosinussatz', math.sqrt(64 + 9 - 2 * 8 * 3 * math.cos(math.radians(60))), 7, 9)
ok('0e i', math.degrees(math.acos(0.4)), 66.42, 2); ok('0e ii', math.degrees(math.acos(-0.4)), 113.58, 2)

# ---------------------------------------------------------------- Kapitel 1
ok('F1 Beispiel Raum', sp((2, -1, 3), (4, 5, -2)), -3)
ok('F1 (a·b)c', tuple(sp((1, 0), (1, 1)) * x for x in (0, 2)), (0, 2)); ok('F1 a(b·c)', tuple(sp((1, 1), (0, 2)) * x for x in (1, 0)), (2, 0))
ok('F1 kürzen 1', sp((2, 1), (3, 0)), 6); ok('F1 kürzen 2', sp((2, 1), (1, 4)), 6)
ok('1a i', sp((5, -2), (3, 4)), 7); ok('1a ii', sp((-6, 1), (2, 9)), -3); ok('1a iii', sp((1, -4, 2), (3, 2, 5)), 5)
ok('1b Weg 1', sp((2, -3), (3, 6)), -12); ok('1b ab', sp((2, -3), (4, 1)), 5); ok('1b ac', sp((2, -3), (-1, 5)), -17)
ok('1c ab', sp((1, 3), (5, 2)), 11); ok('1c bc', sp((5, 2), (-1, 4)), 3)
ok('1d', sp((3, 1), (2, 2)), 8); ok('1d c1', sp((3, 1), (1, 5)), 8); ok('1d c2', sp((3, 1), (3, -1)), 8)
ok('1e', sp((4, 3), (4, -2)), 10)
# Leiste 1
ok('L1.2', sp((3, 2), (4, -1)), 10)
for b in ((6, 0), (3, 2), (0, 4)):
    ok('L1.3 %r' % (b,), sp((2, 3), b), 12)
ok('L1.5', sp((3, 1), (-3, -1)), -10); ok('L1.6', sp((3, 4), (3, 4)), 25)

# ---------------------------------------------------------------- Kapitel 2
ok('F2 Probe c', d((3, 4), (5, 0)), (2, -4)); ok('F2 |c|²', sp((2, -4), (2, -4)), 20); ok('F2 25+25-30', 25 + 25 - 2 * sp((5, 0), (3, 4)), 20)
ok('F2 Fehler', sp((2, 4), (-2, 1)), 0)
ok('2a i', 30 * math.cos(math.radians(60)), 15, 9); ok('2a iii', 30 * math.cos(math.radians(150)), -25.98, 2)
ok('2b i', sp((5, 2), (-2, 6)), 2); ok('2b ii', sp((3, -6), (4, 2)), 0); ok('2b iii', sp((1, -3, 2), (-2, 1, 1)), -3)
ok('2c i', sp((6, 4), (6, -9)), 0); ok('2c ii', sp((2, -1, -1), (3, 2, 4)), 0); ok('2c iii', sp((2, 4, -4), (4, 3, 5)), 0); ok('2c iii t', 20 / 5, 4)
ok('2d', sp((4, 0), (3, -3)), 12); ok('2d Winkel', wi((4, 0), (3, -3)), 45, 9); ok('2d geo', 4 * math.sqrt(18) * math.cos(math.radians(45)), 12, 9); ok('2d |b|', btr((3, -3)), math.sqrt(18)); ok('2d Schatten', 4 * 3, 12)
ok('L2.2 Schatten', sp((4, 0), (2, 5)) / 4, 2); ok('L2.2 Produkt', sp((4, 0), (2, 5)), 8); ok('L2.3 senkrecht', sp((3, 6), (-2, 1)), 0); ok('L2.3 senkrecht (zweite Lage)', sp((3, 6), (2, -1)), 0)
ok('L2.4', sp((4, 2), (-4, -2)), -20); ok('L2.5 vor', sp((3, 0), (2, 2)), 6); ok('L2.5 nach', sp((3, 0), (4, 4)), 12)
ok('L2.5 Winkel', wi((3, 0), (2, 2)), 45, 9)

# ---------------------------------------------------------------- Kapitel 3
a, b = (5, 1), (2, 4)
ok('F3 sp', sp(a, b), 14); ok('F3 cos', cosw(a, b), 0.6139, 4); ok('F3 phi', wi(a, b), 52.13, 2)
ok('F3 stumpf cos', cosw((3, -1), (-2, 4)), -0.7071, 4); ok('F3 stumpf', wi((3, -1), (-2, 4)), 135, 9)
ok('F3 Raum cos', cosw((2, 2, 1), (4, 0, 3)), 0.7333, 4); ok('F3 Raum', wi((2, 2, 1), (4, 0, 3)), 42.83, 2)
ok('F3 vorgerundet', math.degrees(math.acos(0.61)), 52.41, 2)
ok('3a i cos', cosw((7, 1), (2, 3)), 0.6668, 4); ok('3a i', wi((7, 1), (2, 3)), 48.18, 2)
ok('3a ii cos', cosw((2, -5), (-4, 3)), -0.8542, 4); ok('3a ii', wi((2, -5), (-4, 3)), 148.67, 2)
ok('3b sp', sp((1, 2, -2), (6, 3, 2)), 8); ok('3b cos', 8 / 21, 0.3810, 4); ok('3b', wi((1, 2, -2), (6, 3, 2)), 67.61, 2)
ok('3c', wi((1, 0, 1), (0, 1, 1)), 60, 9)
ok('3d falsch', 7 / math.sqrt(5), 3.13, 2); ok('3d cos', cosw((2, 1), (3, 1)), 0.9899, 4); ok('3d', wi((2, 1), (3, 1)), 8.13, 2)
ok('L3.3', wi((3, 1), (2, 4)), 45, 9); ok('L3.2 sp', sp((6, 2), (1, 5)), 16); ok('L3.2 cos', cosw((6, 2), (1, 5)), 0.4961, 4); ok('L3.2', wi((6, 2), (1, 5)), 60.26, 2)
ok('L3.4 vor', wi((4, -1), (1, 2)), 77.47, 2); ok('L3.4', wi((4, -1), (3, 6)), 77.47, 2); ok('L3.5', wi((2, 2), (-3, 0)), 135, 9)

# ---------------------------------------------------------------- Kapitel 4
ok('F4 ba', proj((2, 4), (5, 0)), (1, 2)); ok('F4 Lot', sp((2, 4), (4, -2)), 0); ok('F4 ab', proj((5, 0), (2, 4)), (2, 0))
ok('4a', proj((3, 1), (4, 8)), (6, 2)); ok('4a Betrag', btr((6, 2)), 6.32, 2); ok('4a Lot', sp((3, 1), (-2, 6)), 0)
ok('4b', proj((1, -2), (-4, 3)), (-2, 4))
ok('4c', proj((2, 2, 1), (5, 1, 6)), (4, 4, 2)); ok('4c Betrag', btr((4, 4, 2)), 6); ok('4c Lot', sp((2, 2, 1), (1, -3, 4)), 0)
ok('4d i', 30 * math.cos(math.radians(50)), 19.28, 2); ok('4d ii', 30 * 25 * math.cos(math.radians(50)), 482.1, 1)
ok('4e i', sp((12, -5), (6, 8)), 32); ok('4e ii', sp((4, -3), (6, 8)), 0)
ok('L4.2', 4 * math.cos(math.radians(60)), 2, 9); ok('L4.3', 4 * 5 * math.cos(math.radians(120)), -10, 9)
ok('L4.5', 6 * 5 * math.cos(math.radians(60)), 15, 9); ok('L4.6', 5 * 4 * math.cos(math.radians(180)), -20, 9)

# ---------------------------------------------------------------- Kapitel 5
A, B, C = (1, 2), (6, 1), (4, 6)
ok('F5 AB', d(A, B), (5, -1)); ok('F5 AC', d(A, C), (3, 4)); ok('F5 sp', sp(d(A, B), d(A, C)), 11)
ok('F5 cos', cosw(d(A, B), d(A, C)), 0.4315, 4); ok('F5 alpha', wi(d(A, B), d(A, C)), 64.44, 2)
ok('F5 beta', wi(d(B, A), d(B, C)), 56.89, 2); ok('F5 gamma', wi(d(C, A), d(C, B)), 58.67, 2)
ok('F5 Summe', 64.44 + 56.89 + 58.67, 180.00, 2); ok('F5 Nebenwinkel', wi(d(B, A), d(A, C)), 115.56, 2)
ok('F5 Quader cos', cosw((4, 3, 2), (4, 3, 0)), 0.9285, 4); ok('F5 Quader', wi((4, 3, 2), (4, 3, 0)), 21.80, 2)
ok('F5 Hilfsdreieck', math.degrees(math.atan(2 / 5)), 21.80, 2)
ok('F5 AF·AH', sp((4, 0, 2), (0, 3, 2)), 4); ok('F5 AF/AH cos', cosw((4, 0, 2), (0, 3, 2)), 0.2481, 4); ok('F5 AF/AH', wi((4, 0, 2), (0, 3, 2)), 75.64, 2)
A, B, C = (-2, 1), (2, -3), (1, 6)
ok('5a cos a', cosw(d(A, B), d(A, C)), -0.2425, 4); ok('5a alpha', wi(d(A, B), d(A, C)), 104.04, 2)
ok('5a cos b', cosw(d(B, A), d(B, C)), 0.7809, 4); ok('5a beta', wi(d(B, A), d(B, C)), 38.66, 2)
ok('5a cos c', cosw(d(C, A), d(C, B)), 0.7954, 4); ok('5a gamma', wi(d(C, A), d(C, B)), 37.30, 2)
ok('5a Summe', 104.04 + 38.66 + 37.30, 180.00, 2)
P, Q, Rr = (1, -2), (5, 1), (-2, 2)
ok('5b P', sp(d(P, Q), d(P, Rr)), 0); ok('5b Q', sp(d(Q, P), d(Q, Rr)), 25); ok('5b R', sp(d(Rr, P), d(Rr, Q)), 25); ok('5b A', 0.5 * btr(d(P, Q)) * btr(d(P, Rr)), 12.5)
A, B, C, D = (1, 1), (7, 3), (6, 6), (0, 4)
ok('5c AB=DC', d(A, B), d(D, C)); ok('5c AB·AD', sp(d(A, B), d(A, D)), 0); ok('5c AC·BD', sp(d(A, C), d(B, D)), -30)
A, B, S = (0, 0, 0), (4, 0, 0), (2, 2, 5)
ok('5d i sp', sp(d(S, A), d(S, B)), 25); ok('5d i cos', cosw(d(S, A), d(S, B)), 0.7576, 4); ok('5d i', wi(d(S, A), d(S, B)), 40.75, 2)
ok('5d ii cos', cosw(d(A, S), d(A, B)), 0.3482, 4); ok('5d ii', wi(d(A, S), d(A, B)), 69.63, 2)
A, B, C = (2, 1), (8, 2), (5, 6)
ok('5e sp', sp(d(B, A), d(B, C)), 14); ok('5e cos', cosw(d(B, A), d(B, C)), 0.4603, 4); ok('5e', wi(d(B, A), d(B, C)), 62.59, 2)
ok('5e falsch', wi(d(A, B), d(B, C)), 117.41, 2)
# Leisten 5 und 6
ok('L5.2', sp(d((8, 2), (1, 1)), d((8, 2), (7, 9))), 0)
A, B, C, D = (1, 3), (5, 1), (8, 7), (4, 9)
for X, Y, Z in ((A, B, D), (B, A, C), (C, B, D), (D, A, C)):
    ok('L5.5 Rechteck', sp(d(X, Y), d(X, Z)), 0)
ok('L6.2', wi((4, 3, 5), (4, 3, 0)), 45, 9); ok('L6.3', wi((4, 0, 1), (0, 3, 1)), 85.60, 2); ok('L6.4', wi((4, 3, 6), (0, 0, 6)), 39.81, 2)
ok('L6.4 c=5', wi((4, 3, 5), (0, 0, 5)) >= 40, True)

# ---------------------------------------------------------------- Clips
ok('C komponenten', sp((4, 1), (2, 3)), 11); ok('C komp. links', sp((4, 1), (-2, 3)), -5); ok('C komp. null', sp((4, 1), (-1, 4)), 0)
ok('C komp. a·a', sp((4, 1), (4, 1)), 17)
ok('CK1 F1', sp((3, 2), (1, 5)), 13); ok('CK1 F2', sp((-2, 4), (3, 1)), -2)
for v, w in (((1, 2), 5), ((3, -1), 8), ((-1, 3), 0), ((4, 3), 15)):
    ok('CK1 F3 %r' % (v,), sp((3, 1), v), w)
ok('C schatten', sp((5, 0), (3, 4)), 15); ok('C schatten Winkel', wi((5, 0), (3, 4)), 53.13, 2); ok('C senkrecht', sp((2, 4), (-2, 1)), 0)
ok('CK2 F1', sp((4, 1), (-3, 2)), -10); ok('CK2 F2', 4 * 3 * math.cos(math.radians(60)), 6, 9); ok('CK2 F2 sin', 12 * math.sin(math.radians(60)), 10.39, 2)
for v, w in (((-1, 3), 0), ((2, 3), 9), ((-3, 1), -8), ((1, -2), 1)):
    ok('CK2 F3 %r' % (v,), sp((3, 1), v), w)
ok('CK2 F5', sp((6, 0), (-2, 3)), -12)
ok('C winkel sp', sp((5, 2), (1, 4)), 13); ok('C winkel cos', cosw((5, 2), (1, 4)), 0.5855, 4); ok('C winkel', wi((5, 2), (1, 4)), 54.16, 2)
ok('C winkel vorgerundet', math.degrees(math.acos(0.59)), 53.84, 2)
ok('C winkel Bogen a', math.degrees(math.atan2(2, 5)), 21.80, 2); ok('C winkel Bogen b', math.degrees(math.atan2(4, 1)), 75.96, 2)
ok('CK3 F2', wi((1, 3), (6, -2)), 90, 9); ok('CK3 F2 sp', 1 * 6 + 3 * (-2), 0); ok('CK3 F3', math.degrees(math.acos(-0.5)), 120, 9)
for v, w in (((-2, 2), 135), ((2, 2), 45), ((0, 3), 90), ((-3, 0), 180)):
    ok('CK3 F4 %r' % (v,), wi((3, 0), v), w, 9)
ok('CK3 F4 cos', cosw((3, 0), (-2, 2)), -0.7071, 4)
ok('C projektion', proj((4, 2), (1, 3)), (2, 1)); ok('C proj. Lot', sp((4, 2), (-1, 2)), 0)
ok('C proj. stumpf', proj((4, 2), (-3, 1)), (-2, -1)); ok('C proj. Betrag', 10 / math.sqrt(20), 2.24, 2)
ok('C Arbeit', 20 * 6 * math.cos(math.radians(60)), 60, 9)
ok('CK4 F1', proj((6, 3), (2, 6)), (4, 2)); ok('CK4 F4', 10 * 4 * math.cos(math.radians(60)), 20, 9); ok('CK4 F4 sin', 40 * math.sin(math.radians(60)), 34.6, 1)
ok('C figuren Rechteck', sp((4, 2), (-1, 2)), 0)
ok('CK5 F2', wi((4, 0), (2, 2)), 45, 9); ok('CK5 F2 cos', cosw((4, 0), (2, 2)), 0.7071, 4)
ok('CK5 F3 B', sp(d((3, 0), (1, 4)), d((3, 0), (7, 2))), 0)
ok('CK5 F3 A', sp(d((1, 4), (3, 0)), d((1, 4), (7, 2))) != 0, True); ok('CK5 F3 C', sp(d((7, 2), (3, 0)), d((7, 2), (1, 4))) != 0, True)
ok('CK5 F5 Bild', sp(d((1, 2), (5, 1)), d((1, 2), (2, 6))), 0)
# Kontrollclip Figuren, Frage 5 (Prüfbefund Clips M2): Die Figur der Auflösung ist ein Rechteck, aber weder Rhombus noch
# Quadrat — so stimmt von den drei Antworten genau eine.
RA, RB, RC, RD = (2, 1), (8, 3), (7, 6), (1, 4)
ok('CK5 F5 Parallelogramm', d(RA, RB), d(RD, RC)); ok('CK5 F5 rechter Winkel', sp(d(RA, RB), d(RA, RD)), 0)
ok('CK5 F5 kein Rhombus (Seiten verschieden)', sp(d(RA, RB), d(RA, RB)) != sp(d(RA, RD), d(RA, RD)), True)
ok('CK5 F5 Diagonalen nicht senkrecht', sp(d(RA, RC), d(RB, RD)) != 0, True)
ok('CK5 F5 Zeichen des rechten Winkels', math.degrees(math.atan2(2, 6)), 18.43, 2)
# Clip Projektion, Szene «Gegen a» (Prüfbefund Clips M4): b dreht mit fester Länge von (1 | 3) nach (−3 | 1)
ok('C proj |b| vorher', btr((1, 3)), math.sqrt(10)); ok('C proj |b| nachher', btr((-3, 1)), math.sqrt(10)); ok('C proj Länge', math.sqrt(10), 3.162278, 6)
ok('C proj Winkel vorher', math.degrees(math.atan2(3, 1)), 71.565, 3); ok('C proj Winkel nachher', math.degrees(math.atan2(1, -3)), 161.565, 3)
ok('C proj gegen a', sp((4, 2), (-3, 1)), -10); ok('C proj gegen a ba', proj((4, 2), (-3, 1)), (-2, -1)); ok('C proj gegen a Länge', btr((-2, -1)), 2.24, 2)
# Festhalten 3 (Prüfbefund Seite M4): Welcher Fehler gibt |cos| > 1?
ok('F3 ein Betrag fehlt', 14 / math.sqrt(26), 2.75, 2); ok('F3 Beträge addiert', 14 / (math.sqrt(26) + math.sqrt(20)), 1.46, 2)
ok('F3 ohne Wurzeln cos', 14 / (26 * 20), 0.0269, 4); ok('F3 ohne Wurzeln', math.degrees(math.acos(14 / (26 * 20))), 88.46, 2); ok('F3 richtig', wi((5, 1), (2, 4)), 52.13, 2)

# ---------------------------------------------------------------- Gesamttest
a, b, c = (3, -4), (-2, 5), (6, 1)
ok('G1a ab', sp(a, b), -26); ok('G1a ac', sp(a, c), 14); ok('G1b', sp(a, d(c, b)), -40); ok('G1b b-c', d(c, b), (-8, 4))
ok('G1c', sp(tuple(-2 * x for x in a), b), 52); ok('G1d Vektor', tuple(sp(a, b) * x for x in c), (-156, -26))
ok('G2a Komponenten', sp((5, 0), (-2, 4)), -10); ok('G2a Schatten', -(5 * 2), -10); ok('G2a geometrisch', 5 * btr((-2, 4)) * cosw((5, 0), (-2, 4)), -10, 9); ok('G2b i', sp((7, -2), (3, 8)), 5); ok('G2b ii', sp((2, -3, 1), (4, 2, -2)), 0)
ok('G2c', sp((1, -3, 2), (4, 2, 1)), 0); ok('G2d Schatten', 12 / 8, 1.5)
ok('G3 sp', sp((2, -1), (-4, 7)), -15); ok('G3 ba', proj((2, -1), (-4, 7)), (-6, 3)); ok('G3 Lot', d((-6, 3), (-4, 7)), (2, 4)); ok('G3 Probe', sp((2, -1), (2, 4)), 0)
ok('G3 Betrag', btr((-6, 3)), math.sqrt(45)); ok('G3 Betrag Formel', 15 / math.sqrt(5), math.sqrt(45)); ok('G3 Betrag 3√5', 3 * math.sqrt(5), math.sqrt(45)); ok('G3 Betrag dezimal', btr((-6, 3)), 6.71, 2)
ok('G3e cos', 240 / (40 * 12), 0.5); ok('G3e Winkel', math.degrees(math.acos(240 / (40 * 12))), 60, 9)
ok('G3 Zeichnung: Fusspunkt auf der Geraden', (-6) * (-1) - 3 * 2, 0); ok('G3 Zeichnung: Lot 2 rechts, 4 hoch', d((-6, 3), (-4, 7)), (2, 4))
a, b = (3, -2, 6), (4, 4, -2)
ok('G4 sp', sp(a, b), -8); ok('G4 |a|', btr(a), 7); ok('G4 |b|', btr(b), 6); ok('G4 cos', cosw(a, b), -0.1905, 4); ok('G4', wi(a, b), 100.98, 2)
ok('G4 falsch', math.degrees(math.acos(8 / 42)), 79.02, 2); ok('G4c -b', wi(a, tuple(-x for x in b)), 79.02, 2)
ok('G4d 3b', wi(a, tuple(3 * x for x in b)), 100.98, 2); ok('G4d -a,-b', wi(tuple(-x for x in a), tuple(-x for x in b)), 100.98, 2)
A, B, D = (-2, 1), (4, 2), (0, 6)
ok('G5 C', tuple(x + y for x, y in zip(B, d(A, D))), (6, 7)); ok('G5 sp', sp(d(A, B), d(A, D)), 17)
ok('G5 cos', cosw(d(A, B), d(A, D)), 0.5190, 4); ok('G5 alpha', wi(d(A, B), d(A, D)), 58.74, 2)
ok('G5 beta', wi(d(B, A), d(B, (6, 7))), 121.26, 2); ok('G5 BA·BC', sp(d(B, A), d(B, (6, 7))), -17)
ok('G6 |AG|', btr((4, 8, 1)), 9); ok('G6 cos', cosw((4, 8, 1), (0, 8, 0)), 0.8889, 4); ok('G6', wi((4, 8, 1), (0, 8, 0)), 27.27, 2)
ok('G6 D', sp((0, -8, 0), (4, 0, 1)), 0); ok('G6 DG', btr((4, 0, 1)), 4.12, 2); ok('G6 Kontrolle', math.degrees(math.acos(8 / 9)), 27.27, 2)
ok('G6 tan', math.degrees(math.atan(math.sqrt(17) / 8)), 27.27, 2)

# Werte der Zeilen «Typische Fehler» im Bewertungspaket
ok('BP G1 Folge k', 52 / 14, 26 / 7); ok('BP G1 Folge d', tuple(14 * x for x in (6, 1)), (84, 14)); ok('BP G1 über Kreuz ab', 3 * 5 + (-4) * (-2), 23); ok('BP G1 über Kreuz ac', 3 * 1 + (-4) * 6, -21)
ok('BP G1 Folge Weg 1', 14 - 14, 0)
ok('BP G2 Winkel', wi((7, -2), (3, 8)), 85.39, 2); ok('BP G2 c ohne zweites t', 6 / 4, 1.5); ok('BP G2 d verkehrt', 8 / 12, 0.67, 2); ok('BP G2 d mal', 12 * 8, 96); ok('BP G2 a |b|', btr((-2, 4)), math.sqrt(20), 9)
ok('BP G3 Faktor', -15 / math.sqrt(5), -6.71, 2); ok('BP G3 a_b', proj((-4, 7), (2, -1)), (60 / 65, -105 / 65)); ok('BP G3 a_b x', 60 / 65, 0.92, 2); ok('BP G3 a_b y', -105 / 65, -1.62, 2)
f = -15 / math.sqrt(5); bf = (2 * f, -f)
ok('BP G3 falsches ba x', bf[0], -13.42, 2); ok('BP G3 falsches ba y', bf[1], 6.71, 2); ok('BP G3 Folgelänge', btr(bf), 15, 9); ok('BP G3 Probe geht nicht auf', sp((2, -1), d(bf, (-4, 7))), 18.54, 2)
ok('BP G3 e Sinus', math.degrees(math.asin(0.5)), 30, 9); ok('BP G3 e 240:40', 240 / 40, 6)
ok('BP G4 Quadrate', math.degrees(math.acos(-8 / (49 * 36))), 90.26, 2); ok('BP G4 -0.19', math.degrees(math.acos(-0.19)), 100.95, 2)
ok('BP G4 -0.2', math.degrees(math.acos(-0.2)), 101.54, 2); ok('BP G4 rad', math.acos(-8 / 42), 1.76, 2)
ok('BP G4 -32', math.degrees(math.acos(-32 / 42)), 139.63, 2); ok('BP G4 cos abgeschnitten', math.trunc(-8 / 42 * 1e5) / 1e5, -0.19047)
# Die eine Rundungsregel: höchstens 0.05 Grad vom genauen Wert
GENAU = {'G4': math.degrees(math.acos(-8 / 42)), 'G5': math.degrees(math.acos(17 / math.sqrt(37 * 29))), 'G6': math.degrees(math.acos(8 / 9))}
for name, cosv, drin in (('G4', -0.19, True), ('G4', -0.2, False), ('G5', 0.52, False), ('G5', 0.519, True), ('G6', 0.89, False), ('G6', 0.889, True)):
    ok('Regel 0.05 %s %s' % (name, cosv), abs(math.degrees(math.acos(cosv)) - GENAU[name]) <= 0.05, drin)
ok('BP G5 rad', math.radians(GENAU['G5']), 1.03, 2); ok('BP G6 rad', math.radians(GENAU['G6']), 0.48, 2)
ok('BP G5 0.519', math.degrees(math.acos(0.519)), 58.73, 2); ok('BP G6 0.89', math.degrees(math.acos(0.89)), 27.13, 2); ok('BP G6 0.889', math.degrees(math.acos(0.889)), 27.25, 2)
ok('BP G5 cos abgeschnitten', math.trunc(17 / math.sqrt(37 * 29) * 1e5) / 1e5, 0.51897); ok('BP G5 Diagonale', wi((6, 1), (8, 6)), 27.41, 2); ok('BP G5 BA statt AB', wi((-6, -1), (2, 5)), 121.26, 2)
ok('BP G5 C falsch', tuple(x + y for x, y in zip((0, 6), (2, 5))), (2, 11)); ok('BP G5 C falsch sp', sp((-6, -1), (-2, 9)), 3); ok('BP G5 C falsch beta', wi((-6, -1), (-2, 9)), 86.93, 2)
ok('BP G5 Cosinussatz', math.degrees(math.acos((37 + 29 - 32) / (2 * math.sqrt(37) * math.sqrt(29)))), 58.74, 2); ok('BP G5 BD²', sp(d((4, 2), (0, 6)), d((4, 2), (0, 6))), 32)
ok('BP G6 Folge', wi((4, 8, 0), (0, 8, 0)), 26.57, 2); ok('BP G6 Folge D', sp((0, -8, 0), (4, 0, 0)), 0); ok('BP G6 cos abgeschnitten', math.trunc(8 / 9 * 1e5) / 1e5, 0.88888)
ok('BP G5 0.52', math.degrees(math.acos(0.52)), 58.67, 2); ok('BP G5 AC', d((-2, 1), (6, 7)), (8, 6))
ok('BP G6 AB', math.degrees(math.acos(4 / 9)), 63.61, 2); ok('BP G6 AE', math.degrees(math.acos(1 / 9)), 83.62, 2)

# ---------------------------------------------------------------- Summen
seite = open(R + 'scripts/lp/skalarprodukt/seite.py', encoding='utf-8').read()
pk = [int(x) for x in re.findall(r"test\('t\d', '[^']+', (\d+),", seite)]
ok('Punkte Kapitel 1–5 und Vortest', pk, [12, 12, 12, 13, 15, 10])
ok('Zeit', 10 + 40 + 45 + 40 + 40 + 45 + 45, 265)
for wort in ('rund 265 Minuten', 'Summe 265 min', '≈ 45 min · 25 Punkte'):
    ok('steht in seite.py: ' + wort, wort in seite, True)

print('%d Werte nachgerechnet' % n_ok)
if fehler:
    print('\n'.join('[FEHLER] ' + f for f in fehler))
    sys.exit(1)
print('ALLE ZAHLEN STIMMEN')
