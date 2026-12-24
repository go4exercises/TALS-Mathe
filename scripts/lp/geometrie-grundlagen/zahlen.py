"""Rechnet alle Zahlen des Leitprogramms Geometrie-Grundlagen nach (GF 5.1, 24.12.2026): Seite, Arbeitsbereiche, Clips,
Kontrollfragen, Gesamttest und Bewertungspaket samt den Fehlerwerten. Dazu: Jede feste Aufgabe steht mit ihrem
Schlüssel auf der Sperrliste in seite.js (die 20 000 Würfe je Typ macht pruef-sperre.mjs).

  python3 scripts/lp/geometrie-grundlagen/zahlen.py        →  ALLE ZAHLEN STIMMEN
"""
import math
import os
import re
import sys
from fractions import Fraction as B

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(HIER + '../../..') + '/'
FEHLER = []
N = [0]


def gl(name, ist, soll, tol=0.005):
    N[0] += 1
    if isinstance(soll, (int, float)) and isinstance(ist, (int, float)):
        gut = abs(ist - soll) <= tol
    else:
        gut = ist == soll
    if not gut:
        FEHLER.append('%s: gerechnet %r, im Text %r' % (name, ist, soll))


def rad(g):
    """Grad → Bruchteil von π."""
    return B(g, 180)


def grad(z, n):
    return B(z, n) * 180


def hyp(a, b):
    return math.hypot(a, b)


def kat(c, a):
    return math.sqrt(c * c - a * a)


G = 180 / math.pi

# ───────────────────────────── Kapitel 0 · Vortest
gl('0b Rechteck 8 × 5: Umfang', 2 * (8 + 5), 26)
gl('0b Rechteck 8 × 5: Fläche', 8 * 5, 40)
gl('0c Katheten 6 und 8', hyp(6, 8), 10)
gl('0d 48/180 gekürzt', B(48, 180), B(4, 15))
gl('0d 210/180 gekürzt', B(210, 180), B(7, 6))
gl('0e Umfang r = 1', 2 * math.pi * 1, 6.28)

# ───────────────────────────── Kapitel 1 · Winkel und Winkelpaare
gl('Clip: Nebenwinkel von 55°', 180 - 55, 125)
gl('Clip: Komplement von 55°', 90 - 55, 35)
gl('Clip: h um 15° gedreht, Stufenwinkel', 55 - 15, 40)
gl('Clip: Q1 auf h', 3.5 + 4 / math.tan(math.radians(55)), 6.301, 0.001)
gl('Kontrolle F2: Nebenwinkel von 64°', 180 - 64, 116)
gl('Kontrolle F2: Falle 90 − 64', 90 - 64, 26)
gl('Kontrolle F4: 60° gegen h um 12° gedreht', 60 - 12, 48)
gl('Kontrolle F5: Komplement von 37°', 90 - 37, 53)
gl('Kontrolle F5: Falle Supplement', 180 - 37, 143)
gl('Kontrolle F5: Falle volle Drehung', 360 - 37, 323)
gl('sim1 A2: Nebenwinkel doppelt so gross', (180 - 60, 2 * 60), (120, 120))
gl('sim1 A8: β zu α = 40°', 180 - 40, 140)
gl('1a: 38°', (180 - 38, 38), (142, 38))
gl('1b: 112°', (112, 180 - 112), (112, 68))
gl('1c: 34°', (90 - 34, 180 - 34), (56, 146))
gl('1e: Nebenwinkel von 104°', 180 - 104, 76)
gl('1e: nicht parallel', 76 != 74, True)

# ───────────────────────────── Kapitel 2 · Grad und Radiant
gl('Clip: 1 rad in Grad', G, 57.3, 0.005)
gl('Clip: 75° = 5π/12', rad(75), B(5, 12))
gl('Clip: 5π/12 dezimal', 5 * math.pi / 12, 1.31, 0.005)
gl('Clip: 2π/3 = 120°', grad(2, 3), 120)
gl('Clip: 30°, 45°, 60°, 90°', (rad(30), rad(45), rad(60), rad(90)), (B(1, 6), B(1, 4), B(1, 3), B(1, 2)))
gl('Clip: π/5 = 36°', grad(1, 5), 36)
gl('Clip: Nebenwinkel von π/5', 1 - B(1, 5), B(4, 5))
gl('Clip: 180 − 36', 180 - 36, 144)
gl('Kontrolle F1: 72°', rad(72), B(2, 5))
gl('Kontrolle F1: π/5 = 36°', grad(1, 5), 36)
gl('Kontrolle F2: π/10', grad(1, 10), 18)
gl('Kontrolle F3: 7π/4', grad(7, 4), 315)
gl('Kontrolle F3: Fallen', (grad(1, 4), grad(3, 2), grad(5, 4)), (45, 270, 225))
gl('Kontrolle F4: 1 rad < 60°', G < 60, True)
gl('Kontrolle F5: π − π/8', 1 - B(1, 8), B(7, 8))
gl('Kontrolle F5: Fallen', (B(1, 2) - B(1, 8), 1 + B(1, 8)), (B(3, 8), B(9, 8)))
gl('sim2 Start: 60° = π/3', (rad(60), math.pi / 3), (B(1, 3), math.pi / 3))
gl('sim2 Start: 1.047 rad', math.pi / 3, 1.047, 0.0005)
gl('sim2 A3: 3π/4', grad(3, 4), 135)
gl('sim2 A4: 11π/6', grad(11, 6), 330)
gl('sim2 A5: 240°', rad(240), B(4, 3))
gl('sim2 A6: π/3 + 45°', grad(1, 3) + 45, 105)
gl('sim2 A7: 1.5 rad', 1.5 * G, 85.94, 0.005)
gl('sim2 A7: Fehlwerte', (round(1.5 / G, 2), 1.5 * 180, round(3 * G, 2)), (0.03, 270, 171.89))
gl('sim2 A7: π/2 als Dezimalzahl', math.pi / 2, 1.57, 0.005)
gl('sim2 A8: 50° in rad', 50 / G, 0.87, 0.005)
gl('sim2 A9: 2.5 rad', 2.5 * G, 143.24, 0.005)
gl('2a: 20°, 150°, 252°', (rad(20), rad(150), rad(252)), (B(1, 9), B(5, 6), B(7, 5)))
gl('2b: 3π/10, 5π/4', (grad(3, 10), grad(5, 4)), (54, 225))
gl('2b: 1.2 rad', 1.2 * G, 68.75, 0.005)
gl('2c: 3π/5 in Grad', grad(3, 5), 108)
gl('2c: 2 rad in Grad', 2 * G, 114.59, 0.005)
gl('2c: Reihenfolge 3π/5 < 110° < 2 rad', 108 < 110 < 2 * G, True)
gl('2e: Nebenwinkel zu 4π/9', (1 - B(4, 9), grad(5, 9)), (B(5, 9), 100))

# ───────────────────────────── Kapitel 3 · Vom Text zur Skizze
gl('Clip: Leiter 5 m, 3 m', kat(5, 3), 4)
gl('Clip: Masten 3 m und 11 m, 15 m', (11 - 3, hyp(15, 8)), (8, 17.0))
gl('Clip: Giebel 16 m × 6 m', (16 / 2, hyp(8, 6)), (8, 10.0))
gl('Kontrolle F1: Leiter 6.5 m, 2.5 m (Bild)', kat(6.5, 2.5), 6)
gl('Kontrolle F2: Drehung 40°', 180 - 40, 140)
gl('Kontrolle F2: Falle', 90 - 40, 50)
gl('Kontrolle F3: Masten 2 m, 5 m', 5 - 2, 3)
gl('Kontrolle F5: Giebel 24 m × 5 m', (24 / 2, hyp(12, 5)), (12, 13.0))
gl('Clip Skizze: Drehwinkel 110°', 180 - 110, 70)
gl('sim3 Start: Drehwinkel 60°', 180 - 60, 120)
gl('sim3 A3: 75°', 180 - 75, 105)
gl('sim3 A4: Innenwinkel 40°', 180 - 40, 140)
gl('sim3 A6/A7: Masten 2 m, 6.5 m, 6 m', (6.5 - 2, hyp(6, 4.5)), (4.5, 7.5))
gl('3a: Seil 12 m / 3.5 m', hyp(12, 3.5), 12.5)
gl('3b: Schiff, 50° links', 180 - 50, 130)
gl('3c: Giebel 9 m × 2.4 m', (9 / 2, hyp(4.5, 2.4)), (4.5, 5.1))
gl('3e: Leiter 6 m / 2 m', kat(6, 2), 5.66, 0.005)
gl('3e: √32', 36 - 4, 32)
gl('3e: Fehlwert mit falscher Skizze', hyp(6, 2), 6.32, 0.005)
gl('3a: 12² + 3.5²', 144 + 12.25, 156.25)
gl('3c: 4.5² + 2.4²', 4.5 ** 2 + 2.4 ** 2, 26.01, 0.0005)

# ───────────────────────────── Kapitel 4 · Plausibilität prüfen
gl('Clip: Fehlrechnung Leiter', hyp(5, 3), 5.83, 0.005)
gl('Clip: Schranken 5 km und 2 km', (5 - 2, 5 + 2), (3, 7))
gl('Clip: 90°', hyp(5, 2), 5.39, 0.005)
gl('Clip: √29', 25 + 4, 29)
gl('Clip: Platz 48 × 21, Diagonale', hyp(48, 21), 52.39, 0.005)
gl('Clip: 48² + 21²', 48 ** 2 + 21 ** 2, 2745)
gl('Clip: aussen herum', 48 + 21, 69)
gl('Clip: Fläche', 48 * 21, 1008)
gl('Clip: 1.05 rad', 1.05 * G, 60.16, 0.005)
gl('Clip: 1.05 · 57', 1.05 * 57, 59.85, 0.005)
gl('Kontrolle F2: 8 km und 3 km', (8 - 3, 8 + 3), (5, 11))
gl('Kontrolle F3: Katheten 20 und 48', (hyp(20, 48), 20 ** 2 + 48 ** 2, 20 + 48), (52.0, 2704, 68))
gl('Kontrolle F4: 9 km, 180°, 4 km', (9 - 4, 9 + 4), (5, 13))
gl('Kontrolle F5: 31 × 19', (31 * 19, 30 * 20), (589, 600))
gl('sim4 Start: δ = 60°, b = 3', math.sqrt(16 + 9 + 2 * 4 * 3 * math.cos(math.radians(60))), 6.08, 0.005)
gl('sim4 A2/A3: b = 3', (4 + 3, 4 - 3), (7, 1))
gl('sim4 A4: b = 4', 4 - 4, 0)
gl('sim4 A5: 90°, b = 1.5', hyp(4, 1.5), 4.27, 0.005)
gl('sim4 A6: b = 6, 120°', math.sqrt(16 + 36 + 2 * 4 * 6 * math.cos(math.radians(120))), 5.29, 0.005)
gl('sim4 A6: Schranken', (6 - 4, 6 + 4), (2, 10))
gl('sim4 A6: 1.8 und 10.4 ausserhalb, 5.3 innerhalb', (1.8 < 2, 2 < 5.3 < 10, 10.4 > 10), (True, True, True))
gl('sim4 A7: b = 5.5', (5.5 - 4, 5.5 + 4), (1.5, 9.5))
gl('4a: Rechteck 20 × 21', hyp(20, 21), 29)
gl('4b: 7 km / 4 km', (7 - 4, 7 + 4), (3, 11))
gl('4c: Quadrat 98 m', 98 * math.sqrt(2), 138.6, 0.05)
gl('4d: h = 0.87 s (gleichseitig)', math.sqrt(3) / 2, 0.87, 0.005)
gl('4d: Fehlwert 1.73 s', math.sqrt(3), 1.73, 0.005)
gl('4e: 2.2 rad', 2.2 * G, 126.05, 0.005)

# ───────────────────────────── Gesamttest und Bewertungspaket
gl('G1: γ, Komplement', (180 - 122, 90 - 58), (58, 32))
gl('G1: Fehlwert Supplement', 180 - 58, 122)
gl('G1: Figur, Q bei 62°', 2 / math.tan(math.radians(62)), 1.063, 0.0005)
gl('G2a: 84°', rad(84), B(7, 15))
gl('G2a: Fehlwert verkehrter Faktor', 84 * G, 4812.85, 0.005)
gl('G2a: Fehlwert dezimal', 84 / G, 1.47, 0.005)
gl('G2a: ungekürzt 14π/30', B(14, 30), B(7, 15))
gl('G2b: 11π/12', grad(11, 12), 165)
gl('G2b: Fehlwert', 11 * math.pi / 12 / G, 0.05, 0.005)
gl('G2c: 4 rad', 4 * G, 229.18, 0.005)
gl('G2c: Fehlwert', 4 / G, 0.07, 0.005)
gl('G2d: Bogen 4 länger als der halbe Kreis', 4 > math.pi and 4 * G > 180, True)
gl('G2d: π gerundet', math.pi, 3.14, 0.005)
gl('G2e: π/4 + 50°', (grad(1, 4) + 50, rad(95)), (95, B(19, 36)))
gl('G2e: dezimal', 95 / G, 1.66, 0.005)
gl('G2e: Fehlwert gemischt', math.pi / 4 + 50, 50.79, 0.005)
gl('G3: Nebenwinkel', 1 - B(13, 20), B(7, 20))
gl('G3: 7π/20', grad(7, 20), 63)
gl('G3: 13π/20', grad(13, 20), 117)
gl('G3: Fehlwert 2π − 13π/20', 2 - B(13, 20), B(27, 20))
gl('G3: Fehlwert π/2 − 13π/20 negativ', B(1, 2) - B(13, 20) < 0, True)
gl('G4b: Winkel im Dreieck', 180 - 35, 145)
gl('G4b: Fehlwerte', (90 - 35, 360 - 35), (55, 325))
gl('G4d: wahre Luftlinie (Cosinussatz)', math.sqrt(3 ** 2 + 1.6 ** 2 - 2 * 3 * 1.6 * math.cos(math.radians(145))), 4.41, 0.005)
gl('G4d: 4.41 zwischen den Schranken, 5.1 darüber', 1.4 < 4.41 < 4.6 < 5.1, True)
gl('G4: Musterskizze, Ziel x', 3 + 1.6 * math.cos(math.radians(35)), 4.311, 0.0006)
gl('G4: Musterskizze, Ziel y', -1.6 * math.sin(math.radians(35)), -0.918, 0.0006)
gl('G4c: Schranken', (round(3 - 1.6, 2), 3 + 1.6), (1.4, 4.6))
gl('G5: Höhenunterschied', 1870 - 1150, 720)
gl('G5: Seil', hyp(960, 720), 1200)
gl('G5: 960² + 720²', 960 ** 2 + 720 ** 2, 1440000)
gl('G5: Umweg', 960 + 720, 1680)
gl('G5: Fehlwert 1870', hyp(960, 1870), 2102.02, 0.005)
gl('G5: Fehlwert 1150', hyp(960, 1150), 1498.03, 0.005)
gl('G5: Fehlwert Kathete', kat(960, 720), 634.98, 0.005)
gl('G6: Diagonale', hyp(62, 35), 71.20, 0.005)
gl('G6: 62² + 35²', 62 ** 2 + 35 ** 2, 5069)
gl('G6a: Fläche und Überschläge', (62 * 35, 60 * 35, 60 * 40, 60 * 30), (2170, 2100, 2400, 1800))
gl('G6a: zehnmal zu gross', 21700 / (62 * 35), 10)
gl('G6b: Fehlrechnung', kat(62, 35), 51.18, 0.005)
gl('G6b: kürzer als die Breite', kat(62, 35) < 62, True)
gl('G6: 0.51 rad', 0.51 * G, 29.22, 0.005)
gl('G6: wahrer Winkel nahe 0.51 rad', math.atan(35 / 62), 0.51, 0.005)
gl('G6: Fehlwert', 0.51 / G, 0.01, 0.005)
gl('Punkte Gesamttest', 4 + 5 + 3 + 6 + 4 + 3, 25)

# ───────────────────────────── Sperrliste: jede feste Aufgabe steht mit ihrem Schlüssel in seite.js
js = open(HIER + 'seite.js').read()
anfang = js.index('var SPERRE = [];')
block = js[anfang:js.index('function gesperrt', anfang)]
SPERRE = set()
for m in re.finditer(r"\[([^\]]*)\]\.forEach\(function\((\w)\)\{\s*(.*?)\}\);", block, re.S):
    werte = [w.strip().strip("'") for w in m.group(1).split(',')]
    rumpf = m.group(3)
    if 'forEach' in rumpf:      # winkelpaar: jede Art
        arten = re.search(r"\[([^\]]*)\]", rumpf).group(1)
        for w in werte:
            for a in [x.strip().strip("'") for x in arten.split(',')]:
                SPERRE.add('wp|%s|%s' % (a, w))
    else:
        vor = re.search(r"SPERRE\.push\('([^']*)'", rumpf).group(1)
        for w in werte:
            SPERRE.add(vor + w)
for m in re.finditer(r"SPERRE\.push\(((?:'[^']*'(?:,\s*)?)+)\)", block):
    for w in re.findall(r"'([^']*)'", m.group(1)):
        SPERRE.add(w)

FEST = {
    'Clip Winkelpaare (α = 55°)': ['pf|scheitel|55|0|0', 'pf|stufen|55|0|0', 'pf|wechsel|55|0|0', 'wp|neb|55', 'wp|stu|55', 'wp|wec|55', 'wp|kom|55', 'wp|sup|55'],
    'Kontrollclip Winkelpaare': ['pf|scheitel|75|0|0', 'pf|wechsel|60|0|0', 'wp|neb|64', 'wp|kom|37'],
    'Arbeitsbereich 1': ['pf|scheitel|65|0|0', 'pf|stufen|115|0|0', 'pf|wechsel|70|0|0', 'wp|neb|60', 'wp|neb|40', 'wp|stu|40'],
    'Aufgaben Kapitel 1': ['wp|neb|38', 'wp|sch|38', 'wp|stu|112', 'wp|stn|112', 'wp|wec|112', 'wp|kom|34', 'wp|sup|34', 'wp|neb|104', 'wp|stu|74'],
    'Clip Radiant': ['ir|75', 'ig|2|3', 'ir|30', 'ir|45', 'ir|60', 'ir|90', 'wm|neb|0|1|5', 'igd|1'],
    'Kontrollclip Radiant': ['ir|72', 'ig|1|10', 'ig|7|4', 'wm|neb|0|1|8'],
    'Arbeitsbereich 2': ['ig|3|4', 'ig|11|6', 'ir|240', 'wm|sum|45|1|3', 'igd|1.5', 'ir|50', 'igd|2.5'],
    'Aufgaben Kapitel 2': ['ir|20', 'ir|150', 'ir|252', 'ig|3|10', 'ig|5|4', 'igd|1.2', 'ig|3|5', 'igd|2', 'wm|neb|0|4|9'],
    'Clip Skizze': ['ss|leiter|5|3', 'sg|dreh|110', 'sg|mast|3|11|15', 'sg|dach|16|6'],
    'Kontrollclip Skizze': ['ss|leiter|6.5|2.5', 'sg|dreh|40', 'sg|mast|2|5|7', 'sg|dach|24|5'],
    'Arbeitsbereich 3': ['sg|dreh|60', 'sg|dreh|75', 'sg|dreh|140', 'sg|mast|2|6.5|6'],
    'Aufgaben Kapitel 3': ['ss|seil|12|3.5', 'sg|dreh|50', 'sg|dach|9|2.4', 'ss|leiter|6|2'],
    'Clip Plausibilität': ['pl|kat|5|3', 'pl|weg|2|5', 'sc|weg|2|5', 'pl|hyp|21|48', 'sc|hyp|21|48', 'pl|fl|21|48', 'pl|rad|spitz|1.05'],
    'Kontrollclip Plausibilität': ['pl|weg|3|8', 'sc|weg|3|8', 'pl|hyp|20|48', 'sc|hyp|20|48', 'pl|weg|4|9', 'pl|fl|19|31'],
    'Arbeitsbereich 4': ['pl|weg|3|4', 'sc|weg|3|4', 'sc|weg|1.5|4', 'sc|hyp|1.5|4', 'pl|weg|4|6', 'sc|weg|4|6', 'sc|weg|4|5.5'],
    'Aufgaben Kapitel 4': ['pl|hyp|20|21', 'sc|hyp|20|21', 'pl|weg|4|7', 'sc|weg|4|7', 'pl|rad|stumpf|2.2'],
    'Gesamttest': ['wp|stu|122', 'wp|sch|122', 'wp|neb|122', 'wp|wec|58', 'wp|stu|58', 'wp|kom|58', 'wp|sup|58', 'wp|kom|32', 'sg|dreh|35', 'ir|84', 'ig|11|12', 'igd|4', 'wm|sum|50|1|4', 'ir|95', 'wm|neb|0|13|20',
                   'ig|7|20', 'ig|13|20', 'sc|weg|1.6|3', 'sc|hyp|1.6|3', 'pl|hyp|35|62', 'sc|hyp|35|62', 'pl|rad|spitz|0.51', 'igd|0.51'],
}
for wo, liste in FEST.items():
    for k in liste:
        N[0] += 1
        if k not in SPERRE:
            FEHLER.append('Sperrliste: %s fehlt (%s)' % (k, wo))

if FEHLER:
    print('\n'.join(FEHLER))
    print('\n%d von %d Angaben stimmen nicht.' % (len(FEHLER), N[0]))
    sys.exit(1)
print('%d Angaben nachgerechnet, %d gesperrte Schlüssel gelesen.' % (N[0], len(SPERRE)))
print('ALLE ZAHLEN STIMMEN')
