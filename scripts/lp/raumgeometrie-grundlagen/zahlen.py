"""Rechnet alle festen Zahlen des Leitprogramms Raumgeometrie-Grundlagen nach (Seite, Clips, Gesamttest) und prüft
die Raumbilder: Lagen am Quader, verdeckte Kanten beim Drehen, Bildkreuzung AC × BF, zufällige Deckungen im Bild.

  python3 scripts/lp/raumgeometrie-grundlagen/zahlen.py        → «ALLE ZAHLEN STIMMEN»
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raum import Sicht, quader, pyramide, kanten, lage, schneiden2d, sub, norm, winkel   # noqa: E402

FEHLER = 0


def gl(name, ist, soll, tol=0.005):
    global FEHLER
    if isinstance(soll, str) or isinstance(soll, bool):
        ok = ist == soll
    else:
        ok = abs(ist - soll) <= tol
    if not ok:
        FEHLER += 1
        print('FALSCH', name, ist, soll)


def at(g, a):
    return math.degrees(math.atan(g / a))


def diag(*k):
    return math.sqrt(sum(x * x for x in k))


def phi_q(a, b, c):
    """Winkel Raumdiagonale–Boden im Quader a × b × c."""
    return at(c, diag(a, b))


def phi_f(a, h):
    """Seitenfläche–Grundfläche der geraden quadratischen Pyramide."""
    return at(h, a / 2)


def phi_k(a, h):
    """Seitenkante–Grundfläche."""
    return at(h, a / math.sqrt(2))


# ---------------------------------------------------------------- Vorwissen
gl('V Rechteck 40 × 9', diag(40, 9), 41, 1e-9)
gl('V Rechteck ≠ G5-Boden', sorted((40, 9)) != sorted((12, 9)), True)
gl('V Kathete 13, 5', math.sqrt(13 ** 2 - 5 ** 2), 12, 1e-9)
gl('V arctan 5/8', at(5, 8), 32.01)
gl('V Quadrat 6 Diagonale', 6 * math.sqrt(2), 8.49)
gl('V halbe Diagonale', 3 * math.sqrt(2), 4.24)

# ---------------------------------------------------------------- Kapitel 1
gl('K1 AC 6×4', diag(6, 4), 7.21)
gl('K1 falsch (Bildlängen 6, 2)', diag(6, 2), 6.32)
s = Sicht('schraeg', al=45, q=0.5)
A, C = s.p((0, 0, 0)), s.p((6, 4, 0))
gl('K1 AC im Bild', math.hypot(C[0] - A[0], C[1] - A[1]), 7.55)
gl('K1 Clip: AC im Bild rund 7.5', math.hypot(C[0] - A[0], C[1] - A[1]), 7.5, 0.06)
gl('K1 Winkel ABC im Bild', 180 - 45, 135)
gl('K1 Tiefe 4 · 1/2', 4 * 0.5, 2)
gl('K1 sim q = 0.75', 4 * 0.75, 3)
B_, G_ = s.p((6, 0, 0)), s.p((6, 4, 3))
gl('K1 sim1 A2: BG im Bild', math.hypot(G_[0] - B_[0], G_[1] - B_[1]), 4.64)
gl('K1 sim1 A2: BG wahr', diag(4, 3), 5, 1e-9)
# H1 der Prüfung: Bei α = 60°, q = 0.5 hat AC im Bild zufällig die wahre Länge √52 — «verzerrt» gilt also nicht immer.
s60 = Sicht('schraeg', al=60, q=0.5)
gl('K1 Zufall: AC bei 60° im Bild = wahr', math.hypot(*[s60.p((6, 4, 0))[k] - s60.p((0, 0, 0))[k] for k in (0, 1)]), math.sqrt(52), 1e-9)
gl('K1 Kontrolle 8 · 1/2', 8 * 0.5, 4)
gl('1a Tiefe 5 · 1/2', 5 * 0.5, 2.5)
gl('1c 3 : 1/3', 3 / (1 / 3), 9, 1e-9)
gl('1d Ameise über Front und Deckel', diag(7, 2 + 4), 9.22)
gl('1d Raumdiagonale 7×2×4', diag(7, 2, 4), 8.31)
gl('1d andere Wege länger', min(diag(7 + 2, 4), diag(7 + 4, 2)) > diag(7, 6), True)

# ---------------------------------------------------------------- Kapitel 2: Lagen am Quader
V, F = quader(7, 5, 4)
P = dict(zip('ABCDEFGH', V))


def L(x, y):
    return lage(P[x[0]], P[x[1]], P[y[0]], P[y[1]])


for x, y, soll in [('AB', 'CG', 'windschief'), ('AB', 'DC', 'parallel'), ('AB', 'BF', 'schneidend'), ('AB', 'EF', 'parallel'),
                   ('AB', 'HG', 'parallel'), ('AG', 'CG', 'schneidend'), ('AG', 'BF', 'windschief'), ('AG', 'DC', 'windschief'),
                   ('AG', 'EH', 'windschief'), ('AC', 'BF', 'windschief'), ('AD', 'FG', 'parallel'), ('AE', 'FG', 'windschief'),
                   ('AC', 'BD', 'schneidend'), ('BG', 'DE', 'windschief'), ('AD', 'BF', 'windschief'), ('EF', 'FG', 'schneidend'),
                   ('EF', 'DC', 'parallel'), ('EF', 'AD', 'windschief'), ('AG', 'BH', 'schneidend'), ('BC', 'EF', 'windschief'),
                   ('AF', 'CH', 'windschief'), ('CE', 'DF', 'schneidend'), ('AB', 'GH', 'parallel')]:
    gl('Lage %s/%s' % (x, y), L(x, y), soll)
KANTEN = ['AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH']
gl('Kanten windschief zu AG', sum(L('AG', k) == 'windschief' for k in KANTEN), 6)
gl('Kanten schneidend zu AG', sum(L('AG', k) == 'schneidend' for k in KANTEN), 6)
gl('Kanten windschief zu AB', sum(L('AB', k) == 'windschief' for k in KANTEN), 4)
# Gerade–Ebene: z-Anteil der Richtung (Boden z = 0), Abstand zur Frontfläche y = 0
gl('FH parallel zum Boden', P['F'][2] == P['H'][2] != 0, True)
gl('EG parallel zum Boden', P['E'][2] == P['G'][2] != 0, True)
gl('AG durchstösst Boden in A', P['A'][2] == 0 and P['G'][2] != 0, True)
gl('BH durchstösst Boden in B', P['B'][2] == 0 and P['H'][2] != 0, True)
gl('CG parallel zur Frontfläche', P['C'][1] == P['G'][1] != 0, True)
gl('AH parallel zu BCGF', P['A'][0] == P['H'][0] != P['B'][0], True)
# Ebene ABGH: y·c − z·b = 0
for k in 'ABGH':
    gl('ABGH enthält ' + k, P[k][1] * 4 - P[k][2] * 5, 0, 1e-9)
gl('EF parallel zu ABGH', P['E'][1] * 4 - P['E'][2] * 5 == P['F'][1] * 4 - P['F'][2] * 5 != 0, True)
# verdeckte Kanten und Bildkreuzung beim Drehen
for (a, b, c) in [(7, 5, 4), (8, 6, 7), (5, 4, 3), (12, 4, 3), (8, 6, 2), (8, 6, 12), (4, 3, 1), (4, 3, 8)]:
    V, F = quader(a, b, c)
    for az in range(15, 76):
        s = Sicht('ortho', az, 20)
        verdeckt = sorted('ABCDEFGH'[i] + 'ABCDEFGH'[j] for i, j, sicht in kanten(V, F, s) if not sicht)
        gl('verdeckt %s az %d' % ((a, b, c), az), ','.join(verdeckt), 'AD,CD,DH')
V, F = quader(7, 5, 4)
for az in range(15, 76):
    s = Sicht('ortho', az, 20)
    p = [s.p(v) for v in V]
    gl('AC × BF im Bild az %d' % az, schneiden2d(p[0], p[2], p[1], p[5]), True)


def kreuz_auf_AC(az, k):
    """Wo die scheinbare Kreuzung AC × BF auf AC liegt: Bildabstand von A in px (k px je Einheit)."""
    s_ = Sicht('ortho', az, 20)
    q_ = [s_.p(v) for v in V]
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = q_[0], q_[2], q_[1], q_[5]
    t_ = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / ((x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3))
    return t_, t_ * math.hypot(x2 - x1, y2 - y1) * k


# sim2, Aufgabe 3 (H2 der Prüfung): Start 25°, Ziel ab 60° — der Kreis wandert auf AC deutlich (≥ 25 px bei 1280, ≥ 12 px bei 360).
t25, t60 = kreuz_auf_AC(25, 1)[0], kreuz_auf_AC(60, 1)[0]
gl('sim2 A3: Kreuzung bei 25° näher bei C', t25 > 0.5, True)
gl('sim2 A3: Kreuzung bei 60° näher bei A', t60 < 0.5, True)
gl('sim2 A3: Weg auf AC (Anteil)', t25 - t60 > 0.25, True)
# 2d: Schrägbild 45°, q = 1/2, Quader 3 × 4 × 5 — AG kreuzt die Kante BF im Bild auf der Höhe 4.36 (< 5)
gl('2d AG bei x = 3', 3 * (5 + 4 * 0.5 * math.sin(math.radians(45))) / (3 + 4 * 0.5 * math.cos(math.radians(45))), 4.36)
for a, h in [(6, 2), (6, 10), (6, 4)]:
    V, F = pyramide(a, h)
    for az in range(15, 76):
        s = Sicht('ortho', az, 20)
        verdeckt = sorted('ABCDS'[i] + 'ABCDS'[j] for i, j, sicht in kanten(V, F, s) if not sicht)
        gl('Pyramide verdeckt', ','.join(verdeckt) in ('AD,CD,DS', 'AD', 'CD'), True)   # je nach Höhe und Ansicht


def abstand_F(a, b, c, az):
    """Bildabstand der Ecke F von der Raumdiagonale AG (0 = F liegt im Bild auf der Diagonale)."""
    s = Sicht('ortho', az, 20)
    p = [s.p(v) for v in quader(a, b, c)[0]]
    (x1, y1), (x2, y2), (x, y) = p[0], p[6], p[5]
    return abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / math.hypot(x2 - x1, y2 - y1)


# Startansichten: Die Raumdiagonale darf im Bild nicht zufällig durch F und D laufen (bei 7 × 5 × 4 und 40° täte sie es).
gl('Deckung bei 40° (gemieden)', abstand_F(7, 5, 4, 40) < 0.05, True)
gl('sim2, Clip Lagen: 25°', abstand_F(7, 5, 4, 25) > 0.3, True)
for c in (6, 5, 9, 10, 11):
    gl('sim3 60°, c = %d' % c, abstand_F(8, 6, c, 60) > 0.6, True)
for c in (4, 3, 7, 1, 1.2):
    gl('sim5 45°, c = %s' % c, abstand_F(4, 3, c, 45) > 0.2, True)
gl('Clip Hilfsdreieck 62°', abstand_F(8, 6, 7, 62) > 1.0, True)
gl('Clip Plausibel 30°', abstand_F(12, 4, 3, 30) > 0.5, True)

# ---------------------------------------------------------------- Kapitel 3
gl('Clip 8×6: AC', diag(8, 6), 10, 1e-9)
gl('Clip 8×6×7: d² = 149', diag(8, 6, 7) ** 2, 149, 1e-9)
gl('Clip 8×6×7: d', diag(8, 6, 7), 12.21)
gl('Clip φ', phi_q(8, 6, 7), 34.99)
gl('Clip Winkel bei G', 90 - phi_q(8, 6, 7), 55.01)
gl('Clip Winkel zu AB (grösser)', winkel((8, 6, 7), (8, 0, 0)), 49.05)
gl('sim3 c = 5', diag(8, 6, 5), 11.18)
gl('sim3 c = 9', phi_q(8, 6, 9), 41.99)
gl('sim3 c = 9 Fehler bei G', 90 - phi_q(8, 6, 9), 48.01)
gl('sim3 c = 9 Fehler Kante 8', at(9, 8) - 0, 48.37)
gl('sim3 c = 9 Fehler zu AB', winkel((8, 6, 9), (8, 0, 0)), 53.51)
gl('sim3 c = 9 rad', math.atan(9 / 10), 0.73)
gl('sim3 45° bei c = 10', phi_q(8, 6, 10), 45, 1e-9)
gl('sim3 BG–Boden c = 11', at(11, 6), 61.39)
gl('sim3 BG Fehler bei G', 90 - at(11, 6), 28.61)
gl('sim3 BG Fehler Kante 8', at(11, 8), 53.97)
gl('sim3 BG Fehler Raumdiagonale', phi_q(8, 6, 11), 47.73)
gl('sim3 BG rad', math.atan(11 / 6), 1.07)
gl('Kontrolle Würfel 4', 4 * math.sqrt(3), 6.93)
gl('Kontrolle Würfel 4 Fläche', 4 * math.sqrt(2), 5.66)
gl('Kontrolle Würfel 4: 48', diag(4, 4, 4) ** 2, 48, 1e-9)
gl('3a AC', diag(12, 5), 13, 1e-9)
gl('3a d', diag(12, 5, 9), 15.81)
gl('3a d² = 250', diag(12, 5, 9) ** 2, 250, 1e-9)
gl('3a φ', phi_q(12, 5, 9), 34.70)
gl('3b Würfel 5', 5 * math.sqrt(3), 8.66)
gl('3b Würfel φ', phi_q(5, 5, 5), 35.26)
gl('3d MB = √32', diag(4, 4), math.sqrt(32), 1e-9)
gl('3d Kante √41', diag(4, 4, 3), 6.40)
gl('3d φ', phi_k(8, 3), 27.94)
gl('3c AFG: FG senkrecht auf AF', sum(x * y for x, y in zip((8, 0, 7), (0, 6, 0))), 0, 1e-9)
gl('Festhalten 4: h = 3 · tan 50°', 3 * math.tan(math.radians(50)), 3.58)

# ---------------------------------------------------------------- Kapitel 4
gl('Clip Quader 5×4×3: ABGH–Boden', at(3, 4), 36.87)
gl('Clip Pyramide 6/4: Fläche', phi_f(6, 4), 53.13)
gl('Clip Pyramide 6/4: Kante', phi_k(6, 4), 43.31)
gl('Clip Pyramide 6/4: NS', diag(3, 4), 5, 1e-9)
gl('sim4 h = 5', phi_f(6, 5), 59.04)
gl('sim4 h = 5 Fehler Kante', phi_k(6, 5), 49.68)
gl('sim4 h = 5 Fehler bei S', 90 - phi_f(6, 5), 30.96)
gl('sim4 h = 5 Fehler ganze Kante', at(5, 6), 39.81)
gl('sim4 h = 5 rad', math.atan(5 / 3), 1.03)
gl('sim4 45° bei h = 3', phi_f(6, 3), 45, 1e-9)
gl('sim4 h = 8 NS', diag(3, 8), 8.54)
gl('sim4 h = 8 BS', diag(3, 3, 8), 9.06)
gl('sim4 h = 7 Kante', phi_k(6, 7), 58.78)
gl('sim4 h = 7 Fehler Fläche', phi_f(6, 7), 66.80)
gl('sim4 h = 7 Fehler bei S', 90 - phi_k(6, 7), 31.22)
gl('sim4 h = 7 Fehler ganze Kante', at(7, 6), 49.40)
gl('sim4 h = 7 rad', math.atan(7 / (3 * math.sqrt(2))), 1.03)
gl('Kontrolle Pyramide 8/4', phi_f(8, 4), 45, 1e-9)
gl('Kontrolle Falle ganze Kante', at(4, 8), 26.57)
gl('Kontrolle Falle Seitenkante', phi_k(8, 4), 35.26)
gl('4a 9×6×2', at(2, 6), 18.43)
gl('4b NS', diag(5, 12), 13, 1e-9)
gl('4b Fläche', phi_f(10, 12), 67.38)
gl('4b Kante', phi_k(10, 12), 59.49)
gl('4c Dach 7 m / 2 m', at(2, 3.5), 29.74)
gl('4c Sparren', diag(3.5, 2), 4.03)
gl('4c 16.25', diag(3.5, 2) ** 2, 16.25, 1e-9)
gl('4d falsch (Kante)', phi_k(8, 6), 46.69)
gl('4d richtig', phi_f(8, 6), 56.31)

# ---------------------------------------------------------------- Kapitel 5
gl('Clip 12×4×3 d', diag(12, 4, 3), 13, 1e-9)
gl('Clip Schranke oben', 12 + 4 + 3, 19)
gl('Clip Bodendiagonale', diag(12, 4), 12.65)
gl('Clip 160', diag(12, 4) ** 2, 160, 1e-9)
gl('Clip φ', phi_q(12, 4, 3), 13.34)
gl('Clip φ verkehrt', 90 - phi_q(12, 4, 3), 76.66)
gl('Clip Würfel', at(1, math.sqrt(2)), 35.26)
gl('sim5 c = 3: d', diag(4, 3, 3), 5.83)
gl('sim5 c = 3: Schranken', 5 < diag(4, 3, 3) < 5 + 3, True)
gl('sim5 c = 7: d', diag(4, 3, 7), 8.60)
gl('sim5 c = 7: 6.4 unmöglich (< 7)', 6.4 < 7, True)
gl('sim5 c = 7: 14.2 unmöglich (> 4 + 3 + 7)', 14.2 > 14, True)
gl('sim5 c = 1.2 φ', at(1.2, 5), 13.50)
gl('sim5 c = 1.2 verkehrt', 90 - at(1.2, 5), 76.50)
gl('sim5 c = 1.2 Fehler Kante 4', at(1.2, 4), 16.70)
gl('sim5 c = 1.2 rad', math.atan(1.2 / 5), 0.24)
gl('sim5 c = 1.2: φ ≠ Clip (13.34)', abs(at(1.2, 5) - phi_q(12, 4, 3)) > 0.1, True)
gl('sim5 45° bei c = 5', at(5, 5), 45, 1e-9)
gl('Kontrolle 8×4×1', diag(8, 4, 1), 9, 1e-9)
gl('Kontrolle 8×4×1: 7.4 < 8, 13.5 > 13', 7.4 < 8 and 13.5 > 8 + 4 + 1, True)
gl('Kontrolle 12×5×13', phi_q(12, 5, 13), 45, 1e-9)
gl('5a d', diag(20, 5, 4), 21, 1e-9)
gl('5a e', diag(20, 5), 20.62)
gl('5a e + 4', diag(20, 5) + 4, 24.62)
gl('5a 20.3 und 25.4 nur mit den engen Schranken entlarvt', 20 < 20.3 < diag(20, 5) and diag(20, 5) + 4 < 25.4 < 29, True)
gl('5b Quader 4×4×5: Bodendiagonale', diag(4, 4), 5.66)
gl('5b φ', phi_q(4, 4, 5), 41.47)
gl('5c Seitenkante', diag(5, 5, 8), 10.68)
gl('5c 114', diag(5, 5, 8) ** 2, 114, 1e-9)
gl('5c 7.4 < h = 8', 7.4 < 8, True)
gl('5d Kiste 1.6 × 1 × 0.8', diag(1.6, 1, 0.8), 2.05)
gl('5d 4.2', diag(1.6, 1, 0.8) ** 2, 4.2, 1e-9)
gl('5d e', diag(1.6, 1), 1.89)
gl('5d e² = 3.56', diag(1.6, 1) ** 2, 3.56, 1e-9)
gl('5d e + 0.8', diag(1.6, 1) + 0.8, 2.69)
gl('5d grobe Schranke oben', 1.6 + 1 + 0.8, 3.4, 1e-9)

# ---------------------------------------------------------------- Gesamttest (Fassung vom 26.12.2026)
# G1: Quader 10 × 6 × 5, Schrägbild 45°, q = 1/2
gl('G1 Tiefe', 6 * 0.5, 3)
gl('G1 TikZ-Tiefe 3 · cos 45°', 3 * math.cos(math.radians(45)), 2.121, 0.0006)
gl('G1 Winkel EHG im Bild', 180 - 45, 135)
gl('G1 Netz Front + rechte Seite', diag(16, 5), 16.76)
gl('G1 Netz = √281', diag(16, 5) ** 2, 281, 1e-9)
gl('G1 eine Dezimale', round(diag(16, 5), 1), 16.8, 1e-9)
gl('G1 Front + Deckfläche √221', diag(10, 11), 14.87)
gl('G1 √221 ist der kürzeste Weg überhaupt', diag(10, 11) < min(diag(16, 5), diag(15, 6)), True)
gl('G1 Fehler Raumdiagonale', diag(10, 6, 5), 12.69)
gl('G1 Fehler Knick bei B', 10 + diag(6, 5), 17.81)
gl('G1 Fehler entlang der Kanten', 10 + 6 + 5, 21)
gl('G1 Fehler Bildtiefe', diag(13, 5), 13.93)
gl('G1 Netz ≠ Aufgabe 1d (7 + 0, 4 + 2)', sorted((16, 5)) != sorted((7, 6)), True)
# G2: Lagen (oben mit den übrigen Lagen geprüft: AB/GH, BC/EF, AF/CH, CE/DF); Ebene BCHE ∩ Front = BE
V, F = quader(7, 5, 4)
P = dict(zip('ABCDEFGH', V))
bc, be = sub(P['C'], P['B']), sub(P['E'], P['B'])
nrm = (bc[1] * be[2] - bc[2] * be[1], bc[2] * be[0] - bc[0] * be[2], bc[0] * be[1] - bc[1] * be[0])
for k in 'BCHE':
    gl('G2 Ebene BCHE enthält ' + k, sum(nrm[i] * (P[k][i] - P['B'][i]) for i in range(3)), 0, 1e-9)
gl('G2 B und E in der Front (y gleich wie A)', P['B'][1] == P['E'][1] == P['A'][1], True)
gl('G2 C und H nicht in der Front', P['C'][1] != P['A'][1] and P['H'][1] != P['A'][1], True)
# G3: Quader 6 × 3 × 2
gl('G3 d', diag(6, 3, 2), 7, 1e-9)
gl('G3 45', diag(6, 3) ** 2, 45, 1e-9)
gl('G3 AC', diag(6, 3), 6.71)
gl('G3 ABG rechtwinklig bei B', sum(x * y for x, y in zip((6, 0, 0), (0, 3, 2))), 0, 1e-9)
# alle sechs Dreiecke A?G mit Hypotenuse AG sind rechtwinklig (Raster: jedes gilt)
for k_, v_ in (('B', (6, 0, 0)), ('C', (6, 3, 0)), ('D', (0, 3, 0)), ('E', (0, 0, 2)), ('F', (6, 0, 2)), ('H', (0, 3, 2))):
    gl('G3 Dreieck A%sG rechtwinklig bei %s' % (k_, k_), sum(x * (y - x) for x, y in zip(v_, (6, 3, 2))), 0, 1e-9)
gl('G3 φ', phi_q(6, 3, 2), 16.60)
gl('G3 sin φ = 2/7', math.degrees(math.asin(2 / 7)), 16.60)
gl('G3 AF = √40', diag(6, 2) ** 2, 40, 1e-9)
gl('G3 ψ (AG–Front)', at(3, diag(6, 2)), 25.38)
gl('G3 sin ψ = 3/7', math.degrees(math.asin(3 / 7)), 25.38)
gl('G3 Fehler Kante (d)', at(2, 6), 18.43)
gl('G3 Fehler bei G (d)', 90 - phi_q(6, 3, 2), 73.40)
gl('G3 Fehler Kante (e)', at(3, 6), 26.57)
gl('G3 Fehler bei G (e)', 90 - at(3, diag(6, 2)), 64.62)
gl('G3 rad (d)', math.atan(2 / math.sqrt(45)), 0.29)
gl('G3 rad (e)', math.atan(3 / math.sqrt(40)), 0.44)
# G4: gerade Pyramide über dem Rechteck 14 × 8, Höhe 5; N Mitte von BC, K Mitte von AB
gl('G4 φ1 (BCS, MN = 7)', at(5, 7), 35.54)
gl('G4 φ1 eine Dezimale', round(at(5, 7), 1), 35.5, 1e-9)
gl('G4 φ2 (ABS, MK = 4)', at(5, 4), 51.34)
gl('G4 doppelt', 2 * at(5, 4), 102.68, 0.011)
gl('G4 Höhe 10', at(10, 4), 68.20)
gl('G4 Fehler ganze Seite φ1', at(5, 14), 19.65)
gl('G4 Fehler ganze Seite φ2', at(5, 8), 32.01)
gl('G4 halbe Diagonale √65', diag(7, 4) ** 2, 65, 1e-9)
gl('G4 Fehler Seitenkante', at(5, diag(7, 4)), 31.81)
gl('G4 Fehler verkehrt φ1', 90 - at(5, 7), 54.46)
gl('G4 Fehler verkehrt φ2', 90 - at(5, 4), 38.66)
gl('G4 Nebenwinkel φ1', 180 - at(5, 7), 144.46)
gl('G4 Nebenwinkel φ2', 180 - at(5, 4), 128.66)
gl('G4 rad φ1', math.atan(5 / 7), 0.62)
gl('G4 rad φ2', math.atan(5 / 4), 0.90)
gl('G4 rad Höhe 10', math.atan(10 / 4), 1.19)
# G5: Kiste 12 × 9 × 8 dm
gl('G5 e', diag(12, 9), 15, 1e-9)
gl('G5 d', diag(12, 9, 8), 17, 1e-9)
gl('G5 Schranken 15 < d < 23', 15 < 17 < 15 + 8, True)
gl('G5 14.2 unter der Schranke, 17 und 21.4 dazwischen', 14.2 < 15 < 17 < 21.4 < 23, True)
gl('G5 grobe Schranken', 8 < 12 < 15 and 23 < 12 + 9 + 8, True)
gl('G5 Fehler Kanten addiert', 12 + 9, 21)
gl('G5 φ < 45°: 8 < 15', at(8, 15) < 45, True)
gl('G5 45° bei Höhe 15', at(15, 15), 45, 1e-9)
gl('G5 φ mit dem Rechner (statt verglichen)', at(8, 15), 28.07)
gl('G5 Fehler Kante 12', at(12, 12), 45, 1e-9)

# ---------------------------------------------------------------- feste Aufgaben paarweise verschieden
FEST_Q = {'Clip K1 / sim1': (6, 4, 3), 'Kontrolle K1 Würfel': (4, 4, 4), '1a': (8, 5, 4), '1d': (7, 2, 4), 'sim2 / Clip K2': (7, 5, 4),
          'Clip K3': (8, 6, 7), 'Kontrolle K3 F3': (4, 4, 2), '3a': (12, 5, 9), '3b': (5, 5, 5), 'Clip K4': (5, 4, 3),
          '4a': (9, 6, 2), 'Clip K5': (12, 4, 3), 'Kontrolle K5 F1': (8, 4, 1), 'Kontrolle K5 F2': (12, 5, 13), '5a': (20, 5, 4),
          '5d': (1.6, 1, 0.8), 'G1': (10, 6, 5), 'G3': (6, 3, 2), 'G5': (12, 9, 8), '5b': (4, 4, 5)}
# (Das Bild zu 2d ist ein Quader 3 × 4 × 5; die Aufgabe nennt keine Masse und rechnet nicht — darum nicht in der Liste.)
FEST_P = {'Clip K3/K4': (6, 4), 'Kontrolle K4 F2': (8, 4), '3d': (8, 3), '4b': (10, 12), '4d': (8, 6), '5c': (10, 8), 'G4 (Rechteck 14 × 8)': ((14, 8), 5), 'Festhalten 4': (6, 3 * math.tan(math.radians(50))),
          'Kontrolle K5 F3': (None, 9)}
for (n1, q1), (n2, q2) in itertools.combinations(FEST_Q.items(), 2):
    gl('Quader %s ≠ %s' % (n1, n2), sorted(q1) != sorted(q2), True)
for (n1, q1), (n2, q2) in itertools.combinations(FEST_P.items(), 2):
    gl('Pyramide %s ≠ %s' % (n1, n2), q1 != q2, True)
# Höhen, die eine Leistenaufgabe von sim3 (8 × 6 × c) und sim5 (4 × 3 × c) festlegt: kein Quader einer anderen festen
# Aufgabe. (Frei einstellbar bleiben 8 × 6 × 7 aus dem Clip und 4 × 3 × 6, die Masse von sim1 — ohne Aufgabe dazu.)
for c in (5, 9, 10, 11):
    for n1, q1 in FEST_Q.items():
        gl('sim3 c = %d ≠ %s' % (c, n1), sorted(q1) != sorted((8, 6, c)), True)
for c in (3, 7, 1, 1.2):
    for n1, q1 in FEST_Q.items():
        gl('sim5 c = %s ≠ %s' % (c, n1), sorted(q1) != sorted((4, 3, c)), True)

# ---------------------------------------------------------------- Bildregel für die TikZ-Figuren der beiden PDFs
# Keine gezeichnete Strecke läuft näher als 2 mm an einer fremden benannten Ecke vorbei (Punkte, die genau auf der Strecke
# liegen — N auf BC, K auf AB, M auf MN —, sind gewollt und zählen nicht).
import re                                                                     # noqa: E402

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'downloads', 'leitprogramme', 'raumgeometrie-grundlagen')


def _dps(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l_ = dx * dx + dy * dy
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l_)) if l_ else 0
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy)


def tikz_figuren(datei):
    t = open(os.path.join(TEX, datei), encoding='utf-8').read()
    t = t[t.index('\\begin{document}'):]
    for nr, m in enumerate(re.finditer(r'\\begin\{tikzpicture\}(\[[^\]]*\])?(.*?)\\end\{tikzpicture\}', t, re.S), 1):
        opt, body = m.group(1) or '', m.group(2)
        k = re.search(r'scale=([\d.]+)', opt)
        kx = re.search(r'x=([\d.]+)cm', opt)
        f = float(k.group(1)) if k else float(kx.group(1)) if kx else 1.0
        pkt = {n: (float(x) * f, float(y) * f) for n, x, y in re.findall(r'\\coordinate \((\w+)\) at \(([-\d.]+),([-\d.]+)\)', body)}
        q = re.search(r'\\quader\{([\d.]+)\}\{([\d.]+)\}', body)
        seg = []
        if q:                                                                 # Makro \quader{Breite}{Höhe}: Tiefe (1.06 | 1.06) = 3 · ½ unter 45°
            b_, h_ = float(q.group(1)) * f, float(q.group(2)) * f
            d_ = 1.06 * f
            pkt = {'A': (0, 0), 'B': (b_, 0), 'C': (b_ + d_, d_), 'D': (d_, d_), 'E': (0, h_), 'F': (b_, h_), 'G': (b_ + d_, h_ + d_), 'H': (d_, h_ + d_)}
            seg = [(u[0], u[1]) for u in ('AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH')]
        for pfad in re.findall(r'\\draw[^;]*;', body):
            for stueck in re.split(r'\)\s+\(', pfad):                        # «(A) -- (B) (C) -- (D)»: zwei Züge
                zug = [n for n in re.findall(r'\b([A-Z])\b', re.sub(r'\$[^$]*\$|\{[^}]*\}', '', stueck)) if n in pkt]
                if 'cycle' in stueck and zug:
                    zug.append(zug[0])
                seg += list(zip(zug, zug[1:]))
        if pkt and seg:
            yield nr, pkt, seg


for datei in ('gesamttest.tex', 'bewertungspaket.tex'):
    for nr, pkt, seg in tikz_figuren(datei):
        eng = min([_dps(pkt[e], pkt[a], pkt[b]) for a, b in seg for e in pkt if e not in (a, b) and _dps(pkt[e], pkt[a], pkt[b]) > 0.005] or [9])
        gl('%s Figur %d (%d Ecken, %d Strecken): Strecke – fremde Ecke %.2f cm ≥ 0.2' % (datei, nr, len(pkt), len(seg), eng), eng >= 0.2, True)
        if os.environ.get('FIGUREN'):
            print('  %s Figur %d: %d Ecken, %d Strecken, engste Stelle %.2f cm' % (datei, nr, len(pkt), len(seg), eng))

print('ALLE ZAHLEN STIMMEN' if not FEHLER else '%d FEHLER' % FEHLER)
sys.exit(1 if FEHLER else 0)
