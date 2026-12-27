#!/usr/bin/env python3
"""Alle Zahlen des Leitprogramms Pyramiden, Kegel und Stümpfe, mit python3 nachgerechnet (27.12.2026).

    python3 scripts/lp/pyramiden-kegel-stuempfe/zahlen.py

Jede Zahl, die in Seite, Simulationsaufgaben, Clips, Gesamttest oder Bewertungspaket steht, steht hier mit ihrem
gerundeten Wert. Das Skript rechnet sie aus den Angaben neu, bricht ab, wenn ein eingetragener Wert nicht stimmt,
und prüft, dass der eingetragene Wert in den Quellen auch wirklich so steht (Seite, Drehbücher, LaTeX) — eine Zahl,
die hier steht und dort nicht, ist ein Zeichen, dass jemand nur an einem Ort geändert hat.
Typische Fehlwerte (Rückmeldungen, Raster) stehen dabei, mit der Prüfung, dass keiner gleich dem Sollwert ist.
"""
import glob
import os
from math import pi, sqrt, sin, cos, tan, asin, atan, radians, degrees

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/'
QUELLEN = {
    'seite': open(W + 'leitprogramme/pyramiden-kegel-stuempfe.html').read(),
    'clips': ''.join(open(f).read() for f in sorted(glob.glob(W + 'clips/s4-2b-lp-*.json'))),
    'tex': open(W + 'downloads/leitprogramme/pyramiden-kegel-stuempfe/gesamttest.tex').read()
           + open(W + 'downloads/leitprogramme/pyramiden-kegel-stuempfe/bewertungspaket.tex').read(),
}
FEHLER, N = [], [0]


def r2(v, st=2):
    f = 10 ** st
    return round(v * f + (1e-9 if v >= 0 else -1e-9)) / f


def soll(name, wert, eingetragen, st=2, wo='seite', text=None):
    """wert: gerechnet; eingetragen: der Wert, wie er in der Quelle `wo` steht (als Zahl); text: die Schreibweise
    dort, falls sie nicht str(eingetragen) ist (etwa '150.80' oder '40\\,000')."""
    N[0] += 1
    if r2(wert, st) != eingetragen:
        FEHLER.append('%s: gerechnet %.6f → %s, eingetragen %s' % (name, wert, r2(wert, st), eingetragen))
    t = text if text is not None else (('%d' % eingetragen) if float(eingetragen).is_integer() else str(eingetragen))
    for q in ([wo] if isinstance(wo, str) else wo):
        if t not in QUELLEN[q]:
            FEHLER.append('%s: «%s» steht nicht in %s' % (name, t, q))
    return wert


def verschieden(name, sollwert, *fehlwerte):
    for f in fehlwerte:
        if abs(r2(f) - r2(sollwert)) < 0.015:
            FEHLER.append('%s: Fehlwert %.4f fällt mit dem Sollwert %.4f zusammen' % (name, f, sollwert))


S, C, T = 'seite', 'clips', 'tex'
kV = lambda r, h: pi * r * r * h / 3
wg = lambda r, m: 2 * degrees(asin(r / m))

# ---------------- Vortest
soll('0a Hypotenuse', sqrt(11 ** 2 + 60 ** 2), 61); soll('0a Kathete', sqrt(8.5 ** 2 - 4 ** 2), 7.5)
soll('0b Bogen', 150 / 360 * 2 * pi * 12, 31.42); soll('0b Fläche', 150 / 360 * pi * 144, 188.5, text='188.50')
soll('0c Parallele', 9 * 4 / 12, 3); soll('0c Fläche', 5 * 9, 45)
soll('0d Winkel', degrees(atan(5 / 8)), 32.01)
soll('0e Volumen', pi * 36 * 3.5, 395.84); soll('0e Mantel', 2 * pi * 6 * 3.5, 131.95)

# ---------------- Kapitel 1
soll('K1 Festhalten h_s', sqrt(15 ** 2 + 8 ** 2), 17); soll('K1 Festhalten s', sqrt(15 ** 2 + 128), 18.79)
soll('K1 Festhalten M', 2 * 16 * 17, 544); soll('K1 Festhalten O', 256 + 544, 800)
soll('1b h_s', sqrt(64 + 36), 10); soll('1b s', sqrt(64 + 72), 11.66); soll('1b M', 2 * 12 * 10, 240); soll('1b O', 144 + 240, 384)
soll('1c h_s', sqrt(144 + 81), 15); soll('1c M', 2 * 18 * 15, 540); verschieden('1c', 540, 2 * 18 * 12)
soll('1d h', sqrt(81 - 18), 7.94); soll('1d h_s', sqrt(81 - 9), 8.49); soll('1d M', 2 * 6 * sqrt(72), 101.82)
soll('1e h1', sqrt(64 + 36), 10); soll('1e h2', sqrt(64 + 64), 11.31); soll('1e M', 16 * 10 + 12 * sqrt(128), 295.76)
soll('Sim1 h_s', sqrt(36 + 6.25), 6.5); soll('Sim1 s', sqrt(49 + 32), 9); soll('Sim1 M', 2 * 9 * sqrt(36 + 20.25), 135); soll('Sim1 O', 9 + 2 * 3 * sqrt(4 + 2.25), 24)
soll('Clip Pyramide h_s', sqrt(16 + 9), 5, wo=C); soll('Clip Pyramide s', sqrt(16 + 18), 5.83, wo=C)
soll('Clip Pyramide M', 2 * 6 * 5, 60, wo=C); soll('Clip Pyramide O', 36 + 60, 96, wo=C)
soll('Kontrolle Pyramide 1', sqrt(144 + 25), 13, wo=C); soll('Kontrolle Pyramide 2', sqrt(4 + 32), 6, wo=C)
soll('Kontrolle Pyramide 3', 2 * 16 * sqrt(36 + 64), 320, wo=C)

# ---------------- Kapitel 2
soll('K2 Festhalten Pyramide', 81 * 10 / 3, 270); soll('K2 Festhalten Kegel', kV(5, 9), 235.62)
soll('K2 Festhalten Radius', sqrt(3 * 200 / (pi * 6)), 5.64)
soll('2a', 12 * 7 * 10 / 3, 280); soll('2b', kV(7, 15), 769.69); soll('2c', 8 * 3, 24)
soll('2d r', sqrt(3 * 12 / (pi * 1.8)), 2.52); soll('2d d', 2 * sqrt(3 * 12 / (pi * 1.8)), 5.05)
soll('2e', sqrt(3 * 147 / 9), 7)
soll('Sim2 Pyramide', 25 * 6 / 3, 50); soll('Sim2 Kegel', kV(3, 7), 65.97)
soll('Clip Drittel Würfel', 6 ** 3, 216, wo=C); soll('Clip Drittel Pyramide', 216 / 3, 72, wo=C)
soll('Clip Drittel Beispiel 1', 36 * 4 / 3, 48, wo=C); soll('Clip Drittel Beispiel 2', kV(3, 4), 37.7, wo=C, text='37.70')
soll('Kontrolle Drittel 1', 30 * 7 / 3, 70, wo=C); soll('Kontrolle Drittel 2', 3 * 15, 45, wo=C)
soll('Kontrolle Drittel 3', 3 * 64 / 24, 8, wo=C); soll('Kontrolle Drittel 5', sqrt(300 / 12), 5, wo=C)
verschieden('Kontrolle Drittel 3', 8, 64 / 24, 64 / 72); soll('Kontrolle Drittel 3 falsch', 64 / 24, 2.67, wo=C); soll('Kontrolle Drittel 3 falsch 2', 64 / 72, 0.89, wo=C)
soll('Kontrolle Drittel 5 falsch', sqrt(100 / 12), 2.89, wo=C)

# ---------------- Kapitel 3
soll('K3 Festhalten m', sqrt(49 + 576), 25); soll('K3 Festhalten α', 7 / 25 * 360, 100.8); soll('K3 Festhalten M', pi * 7 * 25, 549.78)
soll('K3 Festhalten O', pi * 49 + pi * 175, 703.72); soll('K3 Festhalten w', wg(7, 25), 32.52)
soll('3a m', sqrt(81 + 144), 15); soll('3a M', pi * 9 * 15, 424.12); soll('3a O', pi * 81 + pi * 135, 678.58)
soll('3b α', 4 / 9 * 360, 160)
soll('3c r', 20 / 4, 5); soll('3c h', sqrt(400 - 25), 19.36); soll('3c w', wg(5, 20), 28.96)
soll('3d r', 30 * sin(radians(20)), 10.26); soll('3d h', 30 * cos(radians(20)), 28.19); soll('3d M', pi * 30 * 30 * sin(radians(20)), 967.04)
soll('3e m', sqrt(400 + 441), 29); soll('3e M', pi * 20 * 29, 1822.12); soll('3e falsch', pi * 20 * 21, 1319.47)
soll('Sim3 m', sqrt(36 + 20.25), 7.5); soll('Sim3 α', 6 / 7.5 * 360, 288); soll('Sim3 M', pi * 4 * 5, 62.83); soll('Sim3 O', pi * 4 + pi * 2 * 2.5, 28.27)
soll('Clip Kegel m', sqrt(9 + 16), 5, wo=C); soll('Clip Kegel α', 3 / 5 * 360, 216, wo=C); soll('Clip Kegel M', pi * 15, 47.12, wo=C)
soll('Clip Kegel O', pi * 24, 75.4, wo=C, text='75.40'); soll('Clip Kegel w/2', degrees(asin(0.6)), 36.87, wo=C); soll('Clip Kegel w', wg(3, 5), 73.74, wo=C)
soll('Kontrolle Kegel 1', sqrt(25 + 144), 13, wo=C); soll('Kontrolle Kegel 1 falsch', sqrt(144 - 25), 10.91, wo=C)
soll('Kontrolle Kegel 2', 2 / 8 * 360, 90, wo=C); soll('Kontrolle Kegel 2 falsch', wg(2, 8), 28.96, wo=C)
soll('Kontrolle Kegel 3', 12 * 120 / 360, 4, wo=C); soll('Kontrolle Kegel 3 falsch', 2 * pi * 12 / 3, 25.13, wo=C)
soll('Kontrolle Kegel 4', pi * 8 * 17, 427.26, wo=C); soll('Kontrolle Kegel 4 falsch', pi * 8 * 15, 376.99, wo=C); soll('Kontrolle Kegel 4 falsch 2', 2 * pi * 8 * 17, 854.51, wo=C)
soll('Kontrolle Kegel 4 Höhe', sqrt(17 ** 2 - 64), 15); soll('Kontrolle Kegel 5', wg(6, 12), 60, wo=C)

# ---------------- Kapitel 4
soll('K4 Festhalten Spitze', 0.6 ** 3 * 500, 108); soll('K4 Festhalten Stumpf', 500 - 108, 392)
soll('4a O', 2.5 ** 2 * 120, 750); soll('4a V', 2.5 ** 3 * 64, 1000); soll('4a k³', 2.5 ** 3, 15.625, st=3)
soll('4b', 0.75 ** 3 * 2, 0.84)
soll('4c Höhe', 0.32 * 50, 16); soll('4c Fläche', 150 * 2500 / 10000, 37.5); soll('4c Volumen', 2.4 * 50 ** 3 / 1000, 300)
soll('4d', 10 * 0.5 ** (1 / 3), 7.94)
soll('4e k', sqrt(125 / 45) * 3, 5); soll('4e V', (5 / 3) ** 3 * 54, 250)
soll('Clip Ähnlichkeit ganz', kV(6, 12) / pi, 144, wo=C); soll('Clip Ähnlichkeit Spitze', kV(3, 6) / pi, 18, wo=C)
soll('Clip Ähnlichkeit Stumpf', 126 * pi, 395.84, wo=C); soll('Clip Ähnlichkeit k', (640 / 10) ** (1 / 3), 4, wo=C)
soll('Kontrolle Ähnlichkeit 1', 5 ** 3, 125, wo=C); soll('Kontrolle Ähnlichkeit 2', 4 * 100, 400, wo=C)
soll('Kontrolle Ähnlichkeit 3', 0.4 ** 3 * 250, 16, wo=C); soll('Kontrolle Ähnlichkeit 3 k³', 0.4 ** 3, 0.064, st=3, wo=C)
soll('Kontrolle Ähnlichkeit 4', (54 / 2) ** (1 / 3) * 5, 15, wo=C)

# ---------------- Kapitel 5
kst = lambda R, r, h: pi * h / 3 * (R * R + R * r + r * r)
soll('K5 Festhalten x', 9 * 2 / (8 - 2), 3); soll('K5 Festhalten V', kst(8, 2, 9), 791.68); soll('K5 Festhalten m', sqrt(81 + 36), 10.82)
soll('K5 Festhalten M', pi * 10 * sqrt(117), 339.82); soll('K5 Festhalten O', pi * 64 + pi * 4 + pi * 10 * sqrt(117), 553.44)
soll('K5 Festhalten Differenz', (kV(8, 12) - kV(2, 3)) / pi, 252); soll('K5 Festhalten Mittelwert', (64 + 4) / 2 * 9, 306)
verschieden('K5 Festhalten', kst(8, 2, 9), pi * 306, pi * 9 / 3 * 68, kst(8, 2, 3)); verschieden('K5 Festhalten x', 3, 9)
soll('K5 Pyramidenstumpf', 9 / 3 * (100 + sqrt(100 * 16) + 16), 468)
soll('5a m', sqrt(36 + 9), 6.71); soll('5a V', kst(8, 5, 6), 810.53); soll('5a M', pi * 13 * sqrt(45), 273.97)
soll('5b V', 15 / 3 * (400 + 80 + 16), 2480); soll('5b Trapezhöhe', sqrt(225 + 64), 17); soll('5b M', 4 * (20 + 4) / 2 * 17, 816); soll('5b O', 816 + 400 + 16, 1232)
soll('5c V', kst(15, 10, 24), 11938.05, text='11\\,938.05'); soll('5c Liter', kst(15, 10, 24) / 1000, 11.94)
soll('5d x', 4 * 9 / (10 - 4), 6); soll('5d ganz', 9 + 6, 15)
soll('5e V', 6 / 3 * (100 + 50 + 25), 350); soll('5e falsch', 6 * (100 + 25) / 2, 375)
soll('Sim5 V', kst(4, 2, 7), 205.25); soll('Sim5 M', pi * 9 * sqrt(25 + 9), 164.87); soll('Sim5 m', 164.87 / (9 * pi), 5.83)
soll('Clip Stumpf x', 3 * 6 / 2, 9, wo=C); soll('Clip Stumpf V', kst(5, 3, 6), 307.88, wo=C); soll('Clip Stumpf Differenz', (kV(5, 15) - kV(3, 9)) / pi, 98, wo=C)
soll('Clip Stumpf m', sqrt(36 + 4), 6.32, wo=C); soll('Clip Stumpf M', pi * 8 * sqrt(40), 158.95, wo=C)
soll('Clip Pyramidenstumpf', 6 / 3 * (64 + 32 + 16), 224, wo=C)
soll('Kontrolle Stumpf 1', 2 * 8 / 4, 4, wo=C); soll('Kontrolle Stumpf 1 falsch', 8 * 2 / 6, 2.67, wo=C)
soll('Kontrolle Stumpf 2', sqrt(16 + 9), 5, wo=C); soll('Kontrolle Stumpf 2 falsch', sqrt(16 + 49), 8.06, wo=C); soll('Kontrolle Stumpf 2 falsch 2', sqrt(16 + 121), 11.7, wo=C, text='11.70')
soll('Kontrolle Stumpf 3', 5 / 3 * (36 + 18 + 9), 105, wo=C); soll('Kontrolle Stumpf 3 falsch', 5 * (36 + 9) / 2, 112.5, wo=C); soll('Kontrolle Stumpf 3 falsch 2', 5 / 3 * 45, 75, wo=C)
soll('Kontrolle Stumpf 5', pi * 10 * 10, 314.16, wo=C); soll('Kontrolle Stumpf 5 falsch', pi * 6 * 10, 188.5, wo=C, text='188.50'); soll('Kontrolle Stumpf 5 falsch 2', 2 * pi * 100, 628.32, wo=C)
soll('Kontrolle Stumpf 5 Höhe', sqrt(100 - 36), 8, wo=C)

# ---------------- Gesamttest und Bewertungspaket
soll('G1 h_s', 1476 / 36, 41, wo=T); soll('G1 h', sqrt(41 ** 2 - 81), 40, wo=T); soll('G1 s', sqrt(1600 + 162), 41.98, wo=T)
soll('G1 s 2', sqrt(1681 + 81), 41.98, wo=T); soll('G1 V', 324 * 40 / 3, 4320, wo=T)
soll('G1 falsch h_s', 1476 / 72, 20.5, wo=T); soll('G1 Folge h', sqrt(20.5 ** 2 - 81), 18.42, wo=T)
soll('G1 Folge s', sqrt(20.5 ** 2 + 81), 22.39, wo=T); soll('G1 Folge V', 324 * sqrt(20.5 ** 2 - 81) / 3, 1989.22, wo=T)
soll('G1 falsch h', sqrt(41 ** 2 - 18 ** 2), 36.84, wo=T); soll('G1 Folge s 2', sqrt(41 ** 2 - 18 ** 2 + 162), 38.97, wo=T)
soll('G1 Folge V 2', 324 * sqrt(41 ** 2 - 18 ** 2) / 3, 3978.45, wo=T); soll('G1 falsch h 2', sqrt(41 ** 2 + 81), 41.98, wo=T)
soll('G1 falsch s', sqrt(1600 + 648), 47.41, wo=T); soll('G1 falsch V', 324 * 41 / 3, 4428, wo=T); soll('G1 falsch V 2', 324 * 40, 12960, wo=T)
soll('G2 Würfel', 12 ** 3, 1728, wo=T); soll('G2 V', 12 ** 3 / 3, 576, wo=T); soll('G2 Formel', 144 * 12 / 3, 576, wo=T); soll('G2 falsch', 1728 / 2, 864, wo=T)
soll('G3 r', 15 * 240 / 360, 10, wo=T); soll('G3 h', sqrt(125), 11.18, wo=T)
soll('G3 w', wg(10, 15), 83.62, wo=T); soll('G3 w/2', wg(10, 15) / 2, 41.81, wo=T)
soll('G3 Mantel', pi * 10 * 15 / pi, 150, wo=T); soll('G3 Sektor', 240 / 360 * 225, 150, wo=T)
soll('G3 Stumpf', 0.75 * 150, 112.5, wo=T); soll('G3 Stumpf dez', 112.5 * pi, 353.43, wo=T); soll('G3 Stumpf Formel', pi * 15 * 7.5, 353.43, wo=T)
soll('G3 falsch r', 2 * pi * 15 * 240 / 360, 62.83, wo=T); soll('G3 falsch h', sqrt(325), 18.03, wo=T)
soll('G3 falsch w', 2 * degrees(asin(sqrt(125) / 15)), 96.38, wo=T)
soll('G3 falsch d', 75 * pi, 235.62, wo=T); soll('G3 falsch d 2', 37.5 * pi, 117.81, wo=T); soll('G3 falsch d 3', 150 * pi, 471.24, wo=T)
soll('G4 k³', 135 / 40, 3.375, st=3, wo=T); soll('G4 k', (135 / 40) ** (1 / 3), 1.5, wo=T); soll('G4 O', 1.5 ** 2 * 52, 117, wo=T)
soll('G4 falsch', 3.375 ** 2 * 52, 592.31, wo=T); soll('G4 falsch k', sqrt(3.375), 1.84, wo=T); soll('G4 falsch 2', 3.375 * 52, 175.5, wo=T)
soll('G4 falsch 3', 1.5 * 52, 78, wo=T); soll('G4 falsch 4', 52 / 2.25, 23.11, wo=T)
soll('G5 x', 6 * 5 / 3, 10, wo=T); soll('G5 V', kst(9, 6, 5), 895.35, wo=T); soll('G5 Differenz', (kV(9, 15) - kV(6, 10)) / pi, 285, wo=T)
soll('G5 ganz', kV(9, 15) / pi, 405, wo=T); soll('G5 Spitze', kV(6, 10) / pi, 120, wo=T); soll('G5 Klammer', 81 + 54 + 36, 171, wo=T)
soll('G5 m', sqrt(25 + 9), 5.83, wo=T); soll('G5 M', pi * 15 * sqrt(34), 274.78, wo=T); soll('G5 M gerundet', pi * 15 * 5.83, 274.73, wo=T)
soll('G5 M Sektoren', pi * 9 * sqrt(81 + 225) - pi * 6 * sqrt(36 + 100), 274.78, wo=T)
soll('G5 falsch x', 5 * 6 / 9, 3.33, wo=T); soll('G5 Folge V', kV(9, 5 + 10 / 3) - kV(6, 10 / 3), 581.19, wo=T)
soll('G5 Folge V pi', (kV(9, 5 + 10 / 3) - kV(6, 10 / 3)) / pi, 185, wo=T)
soll('G5 falsch V', pi * 5 * (81 + 36) / 2, 918.92, wo=T); soll('G5 falsch V 2', pi * 5 / 3 * (81 + 36), 612.61, wo=T)
soll('G5 falsch m', sqrt(25 + 225), 15.81, wo=T); soll('G5 Folge M', pi * 15 * sqrt(250), 745.09, wo=T)
soll('G5 falsch M', pi * 15 * 5, 235.62, wo=T); soll('G5 falsch M 2', pi * 3 * sqrt(34), 54.96, wo=T)
soll('G6 V', 12 / 3 * (900 + sqrt(900 * 400) + 400), 7600, wo=T); soll('G6 Wurzel', sqrt(900 * 400), 600, wo=T)
soll('G6 x', 12 * 20 / 10, 24, wo=T); soll('G6 ganz', 900 * 36 / 3, 10800, wo=T); soll('G6 Spitze', 400 * 24 / 3, 3200, wo=T)
soll('G6 Trapezhöhe', sqrt(144 + 25), 13, wo=T); soll('G6 M', 4 * (30 + 20) / 2 * 13, 1300, wo=T)
soll('G6 falsch V', (900 + 400) / 2 * 12, 7800, wo=T); soll('G6 falsch V 2', 12 / 3 * (900 + 400), 5200, wo=T)
soll('G6 falsch Höhe', sqrt(144 + 100), 15.62, wo=T); soll('G6 Folge M', 4 * 25 * sqrt(244), 1562.05, wo=T)
soll('G6 falsch M', 4 * 25 * 12, 1200, wo=T); soll('G6 falsch M 2', 4 * 50 * 13, 2600, wo=T)
soll('G7 a', 18 / 3, 6, wo=T); soll('G7 k', 0.5 ** (1 / 3), 0.7937, st=4, wo=T); soll('G7 b', 18 * 0.5 ** (1 / 3), 14.29, wo=T)
soll('G7 falsch', 18 * sqrt(0.5), 12.73, wo=T); soll('G7 falsch k', sqrt(0.5), 0.71, wo=T); soll('G7 falsch 2', 18 * 0.5, 9, wo=T)
soll('G7 zwei Dezimalen', 18 * 0.79, 14.22, wo=T); soll('G7 k grob', 0.5 ** (1 / 3), 0.79, wo=T); soll('G7 zu grob', 18 * 0.8, 14.4, wo=T)
soll('G7 ohne k', 18 ** 3 / 2, 2916, wo=T); soll('G7 ohne k x', 2916 ** (1 / 3), 14.29, wo=T)
soll('G4 falsch k gerundet', 1.84 ** 2 * 52, 176.05, wo=T)
# Punkte: Kopf = Summe der Aufgaben = Summe der Rasterzeilen, in beiden PDFs
import re as _re
for _d in ('gesamttest', 'bewertungspaket'):
    _t = open(W + 'downloads/leitprogramme/pyramiden-kegel-stuempfe/' + _d + '.tex').read()
    _k = [int(x) for x in _re.findall(r'\\begin\{lpaufgabe\}\{G\d\}\{[^}]*\}\{(\d+) P\}', _t)]
    N[0] += 1
    if sum(_k) != 25 or len(_k) != 7: FEHLER.append('%s: Aufgabenpunkte %s geben nicht 25' % (_d, _k))
    if _d == 'bewertungspaket':
        _z = [len(_re.findall(r'(?m)^\([a-d]\) [^&]*& 1', a)) for a in _t.split('\\begin{lpaufgabe}')[1:]]
        if _z != _k: FEHLER.append('Rasterzeilen %s passen nicht zu den Aufgabenpunkten %s' % (_z, _k))
    if _d == 'gesamttest' and _t.count('25 Punkte') != 2 or _d == 'gesamttest' and '/ 25' not in _t: FEHLER.append('gesamttest: Kopf nennt nicht 25 Punkte')
if 'von 25' not in QUELLEN[T] or '25 Punkte' not in QUELLEN[S] or '22 – 25 P' not in QUELLEN[S] or '22 – 25 P' not in QUELLEN[T]: FEHLER.append('Gesamtpunktzahl 25 fehlt an einer Stelle')

if FEHLER:
    print('\n'.join(FEHLER))
    raise SystemExit('%d Zahl(en) stimmen nicht.' % len(FEHLER))
print('ALLE ZAHLEN STIMMEN (%d Werte gerechnet und in den Quellen gefunden).' % N[0])
