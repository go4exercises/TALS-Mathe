#!/usr/bin/env python3
"""Alle Zahlen des Leitprogramms Kugel und zusammengesetzte Körper, mit python3 nachgerechnet (27.12.2026).

    python3 scripts/lp/kugel/zahlen.py

Jede Zahl, die in Seite, Simulationsaufgaben, Clips, Gesamttest oder Bewertungspaket steht, steht hier mit ihrem
gerundeten Wert. Das Skript rechnet sie aus den Angaben neu, bricht ab, wenn ein eingetragener Wert nicht stimmt,
und prüft, dass der eingetragene Wert in den Quellen auch wirklich so steht (Seite, Drehbücher, LaTeX) — eine Zahl,
die hier steht und dort nicht, ist ein Zeichen, dass jemand nur an einem Ort geändert hat.
Typische Fehlwerte (Rückmeldungen, Raster) stehen dabei, mit der Prüfung, dass keiner gleich dem Sollwert ist.
"""
import glob
import os
from math import pi, sqrt

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/'
QUELLEN = {
    'seite': open(W + 'leitprogramme/kugel.html').read(),
    'clips': ''.join(open(f).read() for f in sorted(glob.glob(W + 'clips/s4-2c-lp-*.json'))),
    'tex': open(W + 'downloads/leitprogramme/kugel/gesamttest.tex').read()
           + open(W + 'downloads/leitprogramme/kugel/bewertungspaket.tex').read(),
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
K = lambda r: 4 / 3 * pi * r ** 3              # Kugelvolumen
O = lambda r: 4 * pi * r * r                  # Kugeloberfläche
KAPPE = lambda r, h: 2 * pi * r * h
SEGM = lambda r, h: pi * h * h * (3 * r - h) / 3
SEKT = lambda r, h: 2 / 3 * pi * r * r * h
A = lambda r, h: sqrt(h * (2 * r - h))        # Radius des Schnittkreises zur Kappenhöhe h
assert abs(SEGM(13, 8) + pi * 144 * 5 / 3 - SEKT(13, 8)) < 1e-9          # Sektor = Segment + Kegel
for r_, h_ in ((5, 3), (5, 4), (10, 6), (8, 5), (20, 12)):               # Cavalieri: Kreis = Ring
    assert abs(pi * (r_ * r_ - h_ * h_) - (pi * r_ * r_ - pi * h_ * h_)) < 1e-9

# ---------------- Vortest
soll('0a U', 2 * pi * 8, 50.27); soll('0a A', pi * 64, 201.06)
soll('0b', sqrt(41 ** 2 - 9 ** 2), 40)
soll('0c V', pi * 16 * 9, 452.39); soll('0c M', 2 * pi * 4 * 9, 226.19)
soll('0d', pi * 36 * 10 / 3, 376.99)
soll('0e Länge', 3 * 4, 12); soll('0e Fläche', 9 * 10, 90)

# ---------------- Kapitel 1
soll('K1 fest', K(7.5), 1767.15); soll('K1 fest exakt', 4 / 3 * 7.5 ** 3, 562.5)
soll('1a V', K(9), 3053.63); soll('1a exakt', 4 / 3 * 729, 972); soll('1a Ball', K(11), 5575.28); soll('1a L', K(11) / 1000, 5.58)
soll('1b a', sqrt(25 ** 2 - 7 ** 2), 24); soll('1b A', pi * 576, 1809.56); 
soll('1b d', 25 / sqrt(2), 17.68); soll('1c', 39 * pi, 122.52); assert 8 * 8 - 5 * 5 == 39
soll('1d Kugel', K(20), 33510.32, text='33\\,510.32'); soll('1d klein', K(10), 4188.79)
soll('1e Zyl', pi * 3.3 ** 2 * 6.6 * 3, 677.4, text='677.40'); soll('1e Kugeln', 3 * K(3.3), 451.6, text='451.60'); soll('1e Anteil', 200 / 3, 66.67)
# Simulation 1
soll('Sim1/2 h', sqrt(6.5 ** 2 - 2.5 ** 2), 6); soll('Sim1/3', pi * (16 - 2.25), 43.2, text='43.20')
soll('Sim1/5', K(6.5), 1150.35); soll('Sim1/6 Zyl', pi * 6 ** 3 * 2, 1357.17); soll('Sim1/6 Kugel', K(6), 904.78)

# ---------------- Kapitel 2
soll('K2 fest O', O(6.5), 530.93); soll('K2 fest r² aus O', 250 / (4 * pi), 19.89); soll('K2 fest r aus O', sqrt(250 / (4 * pi)), 4.46)
soll('K2 fest r³', 2400 / (4 * pi), 190.99); soll('K2 fest r aus V', (2400 / (4 * pi)) ** (1 / 3), 5.76)
soll('2a', O(14), 2463.01); soll('2b r³', 6000 / (4 * pi), 477.46); soll('2b r', (6000 / (4 * pi)) ** (1 / 3), 7.82)
soll('2b O', O((6000 / (4 * pi)) ** (1 / 3)), 767.66)
soll('2c r²', 500 / (4 * pi), 39.79); soll('2c r', sqrt(500 / (4 * pi)), 6.31)
soll('2d Fläche', O(8) / 2, 402.12); soll('2d Farbe', O(8) / 2 / 8, 50.27)
soll('2e Würfel a', sqrt(600 / 6), 10); soll('2e r', sqrt(600 / (4 * pi)), 6.91); soll('2e V', K(sqrt(600 / (4 * pi))), 1381.98)
soll('Sim2/2', O(5.5), 380.13); soll('Sim2/3', K(2.5), 65.45); soll('Sim2/4', 2 * pi * 1.5 * 3, 28.27); soll('Sim2/6', 2 * pi * 3.5 ** 2, 76.97)
soll('Sim2/5 Grosskreis', 25 * pi, 78.54); soll('Sim2/5 O', O(5), 314.16)

# ---------------- Kapitel 3
soll('K3 fest a', A(8.5, 1), 4); soll('K3 fest Kappe', KAPPE(8.5, 1), 53.41); soll('K3 fest Segment', SEGM(8.5, 1), 25.66); soll('K3 fest Sektor', SEKT(8.5, 1), 151.32)
soll('3b a', A(15, 3), 9); soll('3b Kappe', KAPPE(15, 3), 282.74); soll('3b Segment', SEGM(15, 3), 395.84)
soll('3c Segment', SEGM(6, 4), 234.57); soll('3c Kugel', K(6), 904.78); soll('3c Anteil', SEGM(6, 4) / K(6) * 100, 25.93)
soll('3d Sektor', SEKT(12, 4), 1206.37); assert abs(SEGM(12, 4) - 512 / 3 * pi) < 1e-9 and abs(pi * 80 * 8 / 3 - 640 / 3 * pi) < 1e-9
soll('3e a', A(16, 8), 13.86)
soll('Sim3/2 h', 6.5 - sqrt(6.5 ** 2 - 36), 4); soll('Sim3/3', KAPPE(4, 3), 75.4, text='75.40'); soll('Sim3/5', SEGM(2.5, 1), 6.81)
assert abs(SEKT(6, 3) - K(6) / 4) < 1e-9                             # Sim3/6: Sektor = Viertel der Kugel

# ---------------- Kapitel 4
soll('K4 fest V', pi * 36 * 10 + 2 / 3 * pi * 216, 1583.36); soll('K4 fest O', pi * 36 + 2 * pi * 60 + 2 * pi * 36, 716.28)
soll('4a V', pi * 100 * 60 + K(10) / 2, 20943.95, text='20\\,943.95'); soll('4a O', 2 * pi * 10 * 60 + O(10) / 2, 4398.23)
soll('4b V', pi * 0.36 * 3.8 + K(0.6), 5.2, text='5.20'); soll('4b O', 2 * pi * 0.6 * 3.8 + O(0.6), 18.85)
soll('4c', pi * 36 * 11 / 3 + 2 / 3 * pi * 216, 867.08)
soll('4d falsch/π', 49 + 140 + 49 + 147, 385); soll('4d O', 287 * pi, 901.64)
soll('4e', K(10) - K(9), 1135.16)
soll('Sim4/2', pi * 6.25 * 6 + 2 / 3 * pi * 2.5 ** 3, 150.53); soll('Sim4/3 V', pi * 2.25 * 7 + K(1.5), 63.62); soll('Sim4/3 O', 2 * pi * 1.5 * 7 + O(1.5), 94.25)
soll('Sim4/5', 2 * pi * 3.5 * 5 + 2 * pi * 3.5 ** 2, 186.92)

# ---------------- Kapitel 5
soll('K5 fest V', K(1), 4.19); soll('K5 fest m', 2.4 * K(1), 10.05)
soll('5a', 10 / 4, 2.5); soll('5a k²', 2.5 ** 2, 6.25); soll('5a k³', 2.5 ** 3, 15.625, st=3)
soll('5c V', K(5), 523.6, text='523.60'); soll('5c m', 7.85 * K(5), 4110.25); soll('5c kg', 7.85 * K(5) / 1000, 4.11); soll('5c klein', 7.85 * K(2.5), 513.78)
soll('5d V', K(4), 268.08); soll('5d m', 2.4 * K(4), 643.4, text='643.40')
soll('5e V', K(4.2), 310.34); soll('5e rho', 838 / K(4.2), 2.7, text='2.70')
soll('Sim5/4', 7.85 * K(1.5), 110.98); soll('Sim5/4 gross', 7.85 * K(2.25), 374.55); soll('Sim5/5', 2.4 * K(2.5), 157.08); soll('Sim5/5 gross', 2.4 * K(5) / 1000, 1.26)

# ---------------- Clips
soll('C1 Ball', K(12), 7238.23, wo=C); soll('C1 exakt', 4 / 3 * 12 ** 3, 2304, wo=C); soll('C1 L', K(12) / 1000, 7.24, wo=C)
soll('KC1 F4', K(1.5), 14.14, wo=C); soll('KC1 F4 exakt', 4 / 3 * 1.5 ** 3, 4.5, wo=C); soll('KC1 F4 Halbkugel', 2 / 3 * 1.5 ** 3, 2.25, wo=C, text='2.25π')
soll('C2 O', O(10), 1256.64, wo=C); soll('C2 r²', 300 / (4 * pi), 23.87, wo=C); soll('C2 r aus O', sqrt(300 / (4 * pi)), 4.89, wo=C)
soll('C2 r³', 1500 / (4 * pi), 119.37, wo=C); soll('C2 r aus V', (1500 / (4 * pi)) ** (1 / 3), 4.92, wo=C)
soll('C3 a', A(13, 8), 12, wo=C); soll('C3 Kappe', KAPPE(13, 8), 653.45, wo=C); soll('C3 Segment', SEGM(13, 8), 2077.64, wo=C)
soll('C3 Sektor', SEKT(13, 8), 2831.62, wo=C); assert abs(SEGM(13, 8) - 1984 / 3 * pi) < 1e-9 and abs(SEKT(13, 8) - 2704 / 3 * pi) < 1e-9
soll('KC3 a', A(17, 2), 8, wo=C); soll('KC3 Kappe/π', 2 * 17 * 2, 68, wo=C); soll('KC3 falsch', sqrt(17 ** 2 - 2 ** 2), 16.88, wo=C)
soll('C4 V', pi * 25 * 12 + 2 / 3 * pi * 125, 1204.28, wo=C); soll('C4 O', 170 * pi, 534.07, wo=C)
soll('C4 Mulde V', 1728 - 2 / 3 * pi * 125, 1466.2, wo=C, text='1466.20'); soll('C4 Mulde O', 864 + 25 * pi, 942.54, wo=C)
soll('KC4 F2', 15 + 18, 33, wo=C); soll('KC4 F2 falsch', 15 + 36, 51, wo=C); soll('KC4 F2 falsch 2', 45 + 18, 63, wo=C)
soll('C5 V', K(2), 33.51, wo=C); soll('C5 m', 7.85 * K(2), 263.06, wo=C); soll('C5 Beton V', K(0.5), 0.5236, st=4, wo=C); soll('C5 Beton m', 2.4 * K(0.5), 1.26, wo=C)
soll('KC5 F2 falsch', sqrt(1000), 31.62, wo=C)

# ---------------- Gesamttest und Bewertungspaket (Fassung nach der Prüfung vom 27.12.2026)
# G1 Halbkugel r = 18 und Vergleichskörper, Schnitt in der Höhe 10
soll('G1 a', sqrt(324 - 100), 14.97, wo=T); soll('G1 Fläche/π', 324 - 100, 224, wo=T); soll('G1 Zylinder/π', 18 ** 3, 5832, wo=T); soll('G1 Kegel/π', 18 ** 3 / 3, 1944, wo=T)
soll('G1 V/π', 2 / 3 * 18 ** 3, 3888, wo=T); soll('G1 V', K(18) / 2, 12214.51, wo=T, text='12\\,214.51')
soll('G1 Fehler ganze Kugel', K(18), 24429.02, wo=T, text='24\\,429.02'); soll('G1 Fehler Zylinder', pi * 18 ** 3, 18321.77, wo=T, text='18\\,321.77'); soll('G1 Fehler Kegel', pi * 18 ** 3 / 3, 6107.26, wo=T)
soll('G1 Fehler Ring/π', 324 - 25, 299, wo=T)
# G2 Ballon mit 12 L, Ring 30 cm
rb = (3 * 12000 / (4 * pi)) ** (1 / 3)
soll('G2 r³', rb ** 3, 2864.79, wo=T); soll('G2 r', rb, 14.2, wo=T, text='14.20'); soll('G2 d', 2 * rb, 28.4, wo=T, text='28.40')
soll('G2 Fehler ohne Umrechnen', (3 * 12 / (4 * pi)) ** (1 / 3), 1.42, wo=T); soll('G2 Fehler Quadratwurzel', sqrt(3 * 12000 / (4 * pi)), 53.52, wo=T)
assert 2 * rb < 30 < 2 * sqrt(3 * 12000 / (4 * pi))
# G2, zweiter Weg: die grösste Kugel, die durch den Ring passt (d = 30, r = 15), fasst mehr als 12 L
soll('G2 Weg 2 V/π', 4 / 3 * 15 ** 3, 4500, wo=T); soll('G2 Weg 2 V', K(15), 14137.17, wo=T, text='14\\,137.17'); soll('G2 Weg 2 L', K(15) / 1000, 14.14, wo=T)
soll('G2 Weg 2 Fehler r = 30, V/π', 4 / 3 * 30 ** 3, 36000, wo=T, text='36\\,000\\pi'); soll('G2 Weg 2 Fehler r = 30', K(30), 113097.34, wo=T, text='113\\,097.34'); soll('G2 Weg 2 Fehler r = 30 L', K(30) / 1000, 113.1, wo=T, text='113.10')
assert K(15) > 12000 and K(30) > 12000 and (K(15) > 12000) == (2 * rb < 30)          # beide Wege entscheiden gleich
# G3 Fehler finden, O = 900
rg = sqrt(900 / (4 * pi))
soll('G3 falsches r', sqrt(900 / pi), 16.93, wo=T); soll('G3 falsches V', 4 / 3 * pi * 16.93 ** 2, 1200.61, wo=T)
soll('G3 r', rg, 8.46, wo=T); soll('G3 r genauer', rg, 8.4628, st=4, wo=T); soll('G3 V', K(rg), 2538.85, wo=T); soll('G3 V mit 8.46', K(8.46), 2536.29, wo=T)
soll('G3 Fehler nur Exponent', K(sqrt(900 / pi)), 20310.83, wo=T, text='20\\,310.83'); soll('G3 Fehler nur Radius', 4 / 3 * pi * rg ** 2, 300, wo=T, text='300.00')
soll('G3 Fehler nur Exponent, mit 16.93', K(16.93), 20326.35, wo=T, text='20\\,326.35'); soll('G3 Fehler nur Radius, mit 8.46', 4 / 3 * pi * 8.46 ** 2, 299.8, wo=T, text='299.80')
# G4 Schale: Kugelradius 12.5, Randkreis 10
hs = 12.5 - sqrt(12.5 ** 2 - 100)
soll('G4 r − h', sqrt(12.5 ** 2 - 100), 7.5, wo=T); soll('G4 h', hs, 5, wo=T); soll('G4 V', SEGM(12.5, 5), 850.85, wo=T); soll('G4 L', SEGM(12.5, 5) / 1000, 0.85, wo=T)
soll('G4 Kappe/π', 2 * 12.5 * 5, 125, wo=T); soll('G4 Kappe', KAPPE(12.5, 5), 392.7, wo=T, text='392.70')
soll('G4 Fehler h = 7.5', SEGM(12.5, 7.5), 1767.15, wo=T); soll('G4 Fehler h = 7.5 L', SEGM(12.5, 7.5) / 1000, 1.77, wo=T); soll('G4 Fehler Kappe 7.5', KAPPE(12.5, 7.5), 589.05, wo=T)
soll('G4 Fehler h = 20', SEGM(12.5, 20), 7330.38, wo=T); soll('G4 Fehler h = 20 L', SEGM(12.5, 20) / 1000, 7.33, wo=T); soll('G4 Fehler Kappe 20', KAPPE(12.5, 20), 1570.8, wo=T, text='1570.80')
soll('G4 Fehler Kreis', 100 * pi, 314.16, wo=T); soll('G4 Fehler Sektor', SEKT(12.5, 5), 1636.25, wo=T)
# G5 Zylinder r = 8, h = 10 mit Mulde (Halbkugel r = 4)
soll('G5 Zylinder/π', 64 * 10, 640, wo=T); soll('G5 V·3/π', 3 * (640 - 2 / 3 * 64), 1792, wo=T); soll('G5 V', (640 - 2 / 3 * 64) * pi, 1876.58, wo=T)
soll('G5 O/π', 64 + 160 + (64 - 16) + 32, 304, wo=T); soll('G5 O', 304 * pi, 955.04, wo=T)
soll('G5 Fehler addiert', (640 + 2 / 3 * 64) * pi, 2144.66, wo=T); soll('G5 Fehler ganze Kugel', 640 * pi - K(4), 1742.54, wo=T)
soll('G5 Fehler Loch nicht abgezogen', 320 * pi, 1005.31, wo=T); soll('G5 Fehler Mulde fehlt', 272 * pi, 854.51, wo=T); soll('G5 Fehler ohne Deckring', 240 * pi, 753.98, wo=T)
soll('G5 Fehler Kugel ganz', 336 * pi, 1055.58, wo=T)
# G6 doppelter Durchmesser, vierfacher Preis
soll('G6 k³', 2 ** 3, 8, wo=T); soll('G6 pro Franken', 8 / 4, 2, wo=T)
# G7 Hohlkugel aus Stahl: aussen 6 cm, innen 5.5 cm
soll('G7 V', K(6) - K(5.5), 207.87, wo=T); soll('G7 m', 7.85 * (K(6) - K(5.5)), 1631.77, wo=T); soll('G7 kg', 7.85 * (K(6) - K(5.5)) / 1000, 1.63, wo=T)
soll('G7 Fehler Durchmesser als Radius', K(12) - K(11.5), 867.6, wo=T, text='867.60'); soll('G7 … kg', 7.85 * (K(12) - K(11.5)) / 1000, 6.81, wo=T)
soll('G7 Fehler Durchmesser minus Wand', K(6) - K(5.75), 108.45, wo=T); soll('G7 … kg', 7.85 * (K(6) - K(5.75)) / 1000, 0.85, wo=T)
soll('G7 Fehler Kugel r = 0.5', K(0.5), 0.52, wo=T); soll('G7 … g', 7.85 * K(0.5), 4.11, wo=T)
soll('G7 Fehler volle Kugel', K(6), 904.78, wo=T); soll('G7 … kg', 7.85 * K(6) / 1000, 7.1, wo=T, text='7.10')
soll('G7 Fehler innere Kugel', K(5.5), 696.91, wo=T); soll('G7 … kg', 7.85 * K(5.5) / 1000, 5.47, wo=T)
assert 5 + 3 + 4 + 4 + 4 + 2 + 2 == 24

# ---------------- Fehlwerte fallen nie mit dem Sollwert zusammen
verschieden('G1', K(18) / 2, K(18), pi * 18 ** 3, pi * 18 ** 3 / 3)
verschieden('G2', rb, (3 * 12 / (4 * pi)) ** (1 / 3), sqrt(3 * 12000 / (4 * pi)))
verschieden('G3', K(rg), K(sqrt(900 / pi)), K(16.93), 4 / 3 * pi * rg ** 2, 4 / 3 * pi * 8.46 ** 2, 1200.61)
verschieden('G4 V', SEGM(12.5, 5), SEGM(12.5, 7.5), SEGM(12.5, 20), SEKT(12.5, 5))
verschieden('G4 Kappe', KAPPE(12.5, 5), KAPPE(12.5, 7.5), KAPPE(12.5, 20), 100 * pi)
verschieden('G5 V', 1792 / 3 * pi, (640 + 2 / 3 * 64) * pi, 640 * pi - K(4))
verschieden('G5 O', 304 * pi, 320 * pi, 272 * pi, 240 * pi, 336 * pi)
verschieden('G7', 7.85 * (K(6) - K(5.5)), 7.85 * (K(12) - K(11.5)), 7.85 * (K(6) - K(5.75)), 7.85 * K(0.5), 7.85 * K(6), 7.85 * K(5.5))

if FEHLER:
    print('\n'.join(FEHLER))
    raise SystemExit('%d Zahl(en) stimmen nicht.' % len(FEHLER))
print('ALLE ZAHLEN STIMMEN (%d Werte gerechnet und in den Quellen gefunden).' % N[0])
