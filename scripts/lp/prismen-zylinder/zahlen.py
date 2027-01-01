#!/usr/bin/env python3
"""Alle Zahlen des Leitprogramms Prismen und Zylinder, mit python3 nachgerechnet (26.12.2026).

    python3 scripts/lp/prismen-zylinder/zahlen.py

Jede Zahl, die in Seite, Simulationsaufgaben, Clips, Gesamttest oder Bewertungspaket steht, steht hier mit ihrem
gerundeten Wert. Das Skript rechnet sie aus den Angaben neu, bricht ab, wenn ein eingetragener Wert nicht stimmt,
und prüft, dass der eingetragene Wert in den Quellen auch wirklich so steht (Seite, Drehbücher, LaTeX) — eine Zahl,
die hier steht und dort nicht, ist ein Zeichen, dass jemand nur an einem Ort geändert hat.
Typische Fehlwerte (Rückmeldungen, Raster) stehen dabei, mit der Prüfung, dass keiner gleich dem Sollwert ist.
"""
import glob
import os
from math import pi, sqrt, sin, cos, radians

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/'
QUELLEN = {
    'seite': open(W + 'leitprogramme/prismen-zylinder.html').read(),
    'clips': ''.join(open(f).read() for f in sorted(glob.glob(W + 'clips/s4-2a-lp-*.json'))),
    'tex': open(W + 'downloads/leitprogramme/prismen-zylinder/gesamttest.tex').read()
           + open(W + 'downloads/leitprogramme/prismen-zylinder/bewertungspaket.tex').read(),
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
gl = lambda a: sqrt(3) / 4 * a * a           # gleichseitiges Dreieck

# ---------------- Vortest
soll('0a Dreieck', 0.5 * 8 * 5, 20); soll('0a Trapez', 0.5 * (9 + 5) * 4, 28)
soll('0b Fläche', pi * 9, 28.27); soll('0b Umfang', 2 * pi * 3, 18.85)
soll('0c Hypotenuse', sqrt(20 ** 2 + 21 ** 2), 29); soll('0c Kathete', sqrt(37 ** 2 - 12 ** 2), 35)
soll('0d Sinus', 12 * sin(radians(35)), 6.88)
soll('0e Raumdiagonale', sqrt(4 + 9 + 36), 7)

# ---------------- Kapitel 1
soll('Clip Prisma U', 3 * 6, 18, wo=C); soll('Clip Prisma M', 18 * 10, 180, wo=C)
soll('Clip Prisma G', gl(6), 15.59, wo=C); soll('Clip Prisma O', 2 * gl(6) + 180, 211.18, wo=C)
soll('Clip Quader M', 2 * (4 + 3) * 2, 28, wo=C); soll('Clip Quader O', 2 * 12 + 28, 52, wo=C)
soll('Kontrolle Prisma F1', 5 + 2, 7, wo=C); soll('Kontrolle Prisma F3', 2 * (4.5 + 2.5) * 5, 70, wo=C)
soll('Kontrolle Prisma F4 M', (3 + 4 + 5) * 4, 48, wo=C); soll('Kontrolle Prisma F4 O', 2 * 6 + 48, 60, wo=C)
soll('Fest 1 M', (9 + 12 + 15) * 7, 252); soll('Fest 1 G', 0.5 * 9 * 12, 54); soll('Fest 1 O', 2 * 54 + 252, 360)
verschieden('Fest 1: U und G', 9 + 12 + 15, 0.5 * 9 * 12); verschieden('1b: U und G', 8 + 15 + 17, 0.5 * 8 * 15)
soll('Sim 1/4', 4 * 6, 24); assert 6 * 4 == 24 and 8 * 3 == 24
soll('Sim 1/5', 60 / 5 / 3, 4); soll('Sim 1/6', (128 - 2 * 16) / 16, 6)
soll('1a Ecken', 2 * 8, 16); soll('1a Kanten', 3 * 8, 24); soll('1a Flächen', 8 + 2, 10); soll('1a n', 11 - 2, 9)
soll('1b M', (8 + 15 + 17) * 8, 320); soll('1b O', 2 * 60 + 320, 440)
soll('1c', 20 * 12 + 2 * (20 + 12) * 6, 624)
soll('1d Dreieck', gl(8), 27.71); soll('1d Quadrat', 6 * 6, 36); assert 4 * 6 == 3 * 8
soll('1e Mantel', 4 * 0.4 * 3, 4.8); soll('1e Säulen', 30 / 4.8, 6.25)

# ---------------- Kapitel 2
soll('Clip Volumen Quader', 12 * 2, 24, wo=C); soll('Clip Volumen Dreieck', gl(6) * 10, 155.88, wo=C)
soll('Clip Dach G', 0.5 * 6 * 1.5, 4.5, wo=C); soll('Clip Dach V', 4.5 * 10, 45, wo=C)
soll('Clip Liter', 112000 / 1000, 112, wo=C)
soll('Kontrolle Volumen F2', 0.5 * 9 * 4 * 5, 90, wo=C); soll('Kontrolle Volumen F3', 2.5 * 1000, 2500, wo=C)
soll('Kontrolle Volumen F4', 0.3 * 1000, 300, wo=C); assert 4 * 4 == 8 * 2
soll('Fest 2 V', 54 * 7, 378); verschieden('Fest 2: V und der Quaderfehler', 54 * 7, 9 * 12 * 7)
soll('Sim 2/2', 60 / 10, 6); soll('Sim 2/3', 56 / 14, 4); soll('Sim 2/3 G', 0.5 * 7 * 4, 14); soll('Sim 2/4', 0.5 * 8 * 6, 24); soll('Sim 2/5', 36 / 6, 6)
soll('Sim 2/6', 0.15 * 1000 / 30, 5)
soll('2a G', 0.5 * (7 + 3) * 4, 20); soll('2a V', 20 * 12, 240)
soll('2b 1', 3.2 * 1000, 3200); soll('2b 2', 750 / 1000, 0.75); soll('2b 3', 0.045 * 1000, 45)
soll('2c G', (1.2 + 2) / 2 * 25, 40); soll('2c V', 40 * 10, 400); soll('2c L', 400 * 1000, 400000, text='400\\,000')
soll('2d G', 0.5 * 8 * 3, 12); soll('2d V', 12 * 12, 144); soll('2d falsch', 8 * 3 * 12, 288)
soll('2e', 80 * 20 * 13 / 1000, 20.8)

# ---------------- Kapitel 3
soll('Clip Zylinder V', pi * 9 * 8, 226.19, wo=C); soll('Clip Zylinder M', 2 * pi * 3 * 8, 150.8, wo=C, text='150.80')
soll('Clip Zylinder O', 2 * pi * 9 + 48 * pi, 207.35, wo=C)
soll('Kontrolle Zylinder F1', pi * 25 * 12, 942.48, wo=C); soll('Kontrolle Zylinder F1 d', pi * 100 * 12, 3769.91, wo=C); soll('Kontrolle Zylinder F1 M', 2 * pi * 5 * 12, 376.99, wo=C); soll('Kontrolle Zylinder F2', 2 * pi * 4, 25.13, wo=C)
soll('Kontrolle Zylinder F3', pi * 9 + 2 * pi * 3 * 10, 216.77, wo=C); soll('Kontrolle Zylinder F3 zu', 78 * pi, 245.04, wo=C); soll('Kontrolle Zylinder F3 M', 60 * pi, 188.5, wo=C, text='188.50')
soll('Kontrolle Zylinder F5 A', 16 * 3, 48, wo=C); soll('Kontrolle Zylinder F5 B', 9 * 4, 36, wo=C)
soll('Fest 3 V', pi * 25 * 4, 314.16); soll('Fest 3 M', 2 * pi * 5 * 4, 125.66); soll('Fest 3 O', 2 * pi * 5 * 9, 282.74)
soll('Sim 3/2', 15.7 / (2 * pi), 2.5, 1); soll('Sim 3/3 a', 11.25 * pi, 35.34); soll('Sim 3/3 b', 45 * pi, 141.37)
verschieden('Sim 3/3: V und M bei r = 1.5', 11.25 * pi, 2 * pi * 1.5 * 5); verschieden('Sim 3/3: V und M bei r = 3', 45 * pi, 2 * pi * 3 * 5)
soll('Sim 3/4', pi * 3.5 ** 2 + 2 * pi * 3.5 * 9, 236.4, 1); soll('Sim 3/4 Faktor', 3.5 ** 2 + 63, 75.25)
soll('Sim 3/5', 2 * pi, 6.28); soll('Sim 3/6', pi * 4.5 ** 2 * 5, 318.09); soll('Sim 3/6 Faktor', 4.5 ** 2 * 5, 101.25)
soll('3a V', pi * 4.5 ** 2 * 14, 890.64); soll('3a M', 2 * pi * 4.5 * 14, 395.84); soll('3a O', 2 * pi * 4.5 * 18.5, 523.08)
soll('3a Faktoren', 4.5 ** 2 * 14, 283.5); soll('3a Faktor O', 2 * 4.5 * 18.5, 166.5)
soll('3b V', pi * 3.7 ** 2 * 11, 473.09); soll('3b M', 2 * pi * 3.7 * 11, 255.73); soll('3b Faktor', 2 * 3.7 * 11, 81.4)
soll('3c', pi * 1.2 * 3, 11.31)
soll('3d Blatt', 29.7 * 21, 623.7); soll('3d r lang', 29.7 / (2 * pi), 4.73); soll('3d r kurz', 21 / (2 * pi), 3.34)
soll('3d V lang', pi * (29.7 / (2 * pi)) ** 2 * 21, 1474.08); soll('3d V kurz', pi * (21 / (2 * pi)) ** 2 * 29.7, 1042.28)
soll('3d Verhältnis', 29.7 / 21, 1.41)
soll('3e', sqrt(12 ** 2 + 15 ** 2), 19.21)

# ---------------- Kapitel 4
soll('Clip Schief V', pi * 4 * 6, 75.4, wo=C, text='75.40'); soll('Clip Schief s', sqrt(36 + 2.5 ** 2), 6.5, wo=C)
soll('Clip Schief h', 10 * sin(radians(60)), 8.66, wo=C); soll('Clip Schief V2', 16 * 10 * sin(radians(60)), 138.56, wo=C)
soll('Kontrolle Schief F2', 20 * 12, 240, wo=C); soll('Kontrolle Schief F4', sqrt(100 - 36), 8, wo=C)
soll('Fest 4', sqrt(100 - 36) * 30, 240)
soll('Sim 4/2', sqrt(25 - 16), 3); soll('Sim 4/3', sqrt(7.5 ** 2 - 6 ** 2), 4.5); soll('Sim 4/3 V', 9 * 4.5, 40.5); soll('Sim 4/4', 2.25 * pi * 7, 49.48)
soll('Sim 4/5', sqrt(100 - (72 / 9) ** 2), 6)
soll('4a h', sqrt(8.5 ** 2 - 16), 7.5); soll('4a V', 25 * 7.5, 187.5)
soll('4b h', 12 * sin(radians(70)), 11.28); soll('4b V', pi * 9 * 12 * sin(radians(70)), 318.83)
soll('4c', 21 * 29.7 * 5, 3118.5)
soll('4d V', 24 * 12, 288); soll('4d v', sqrt(15 ** 2 - 12 ** 2), 9)

# ---------------- Kapitel 5
soll('Clip Rückwärts r²', 500 / (10 * pi), 15.92, wo=C); soll('Clip Rückwärts r', sqrt(500 / (10 * pi)), 3.99, wo=C)
soll('Clip Würfel a', sqrt(96 / 6), 4, wo=C); soll('Clip Würfel V', 4 ** 3, 64, wo=C)
soll('Clip Halle', 10 * 6 * 3 + 0.5 * 6 * 1.5 * 10, 225, wo=C); soll('Clip Bohrung', 216 - 6 * pi, 197.15, wo=C)
soll('Kontrolle Rückwärts F2', 360 / 72, 5, wo=C); soll('Kontrolle Rückwärts F3', sqrt(200 / 8), 5, wo=C)
soll('Kontrolle Rückwärts F4', 6 * (125 ** (1 / 3)) ** 2, 150, wo=C)
soll('Kontrolle Rückwärts F5', 2 * pi * 1 * 6 - 2 * pi, 31.4, 1, wo=C)
soll('Fest 5', sqrt(750 / (12 * pi)), 4.46)
soll('Sim 5/1', 280 / 40, 7); soll('Sim 5/2', sqrt(400 / (9 * pi)), 3.76); soll('Sim 5/3', sqrt(486 / 6), 9); verschieden('Sim 5/3', sqrt(486 / 6), 486 / 6, sqrt(486 / 4), 486 / 4, sqrt(486))
soll('Fest 5 Turm V', 10 * 6 * 4 + 27, 267); soll('Fest 5 Turm O', 248 + 54 - 18, 284); soll('Fest 5 Turm addiert', 248 + 54, 302); soll('Fest 5 Turm einmal', 248 + 54 - 9, 293)
soll('5f V', 400 + 36 * pi, 513.1, text='513.10'); soll('5f O', 340 + 24 * pi, 415.4, text='415.40')
verschieden('5f O', 340 + 24 * pi, 340 + 42 * pi, 340 + 33 * pi, 340.0)
soll('Sim 5/4', 300 / (8 * pi), 11.94); soll('Sim 5/5', 180 / 15, 12)
soll('5a', 1000 / (25 * pi), 12.73)
soll('5b a', 343 ** (1 / 3), 7); soll('5b O', 6 * 49, 294); soll('5b d', 7 * sqrt(3), 12.12)
soll('5c', pi * (25 - 16) * 200, 5654.87); soll('5c dm³', pi * 9 * 200 / 1000, 5.65)
soll('5d V', 480 - 45 * pi, 338.63); soll('5d O', 392 - 18 * pi + 30 * pi, 429.7, text='429.70')   # r = 3, nicht 2: mit r = 2 wären Lochvolumen und Innenwand beide 20π
soll('5d Quader', 2 * (96 + 60 + 40), 392)
soll('5e h', 40000 / (900 * pi), 14.15); soll('5e Schicht', 900 * pi, 2827.43); soll('5e Liter', 0.9 * pi, 2.83)

# ---------------- Gesamttest und Bewertungspaket
soll('G1 Seite', 30 / 10, 3, wo=T); soll('G1 Ecken', 2 * 10, 20, wo=T); soll('G1 Kanten', 3 * 10, 30, wo=T); soll('G1 Flächen', 12, 12, wo=T)
soll('G2 U', 2.4 + 2 + 2, 6.4, wo=T); soll('G2 M', 6.4 * 3, 19.2, wo=T); soll('G2 Giebel', 0.5 * 2.4 * 1.6, 1.92, wo=T)
soll('G2 Stoff', 2 * 2 * 3 + 2 * 1.92, 15.84, wo=T); soll('G2 Stoff anders', 19.2 + 2 * 1.92 - 2.4 * 3, 15.84, wo=T)
soll('G2 V', 1.92 * 3, 5.76, wo=T); assert abs(1.2 ** 2 + 1.6 ** 2 - 2 ** 2) < 1e-12      # der Giebel ist möglich
soll('G2 Fehler ohne ½: Stoff', 12 + 2 * 3.84, 19.68, wo=T); soll('G2 Fehler ohne ½: V', 3.84 * 3, 11.52, wo=T)
soll('G2 Fehler mit Boden', 19.2 + 2 * 1.92, 23.04, wo=T); soll('G2 Fehler ein Giebel', 12 + 1.92, 13.92, wo=T)
soll('G3 G', 60 * 20 + 30 * 20, 1800, wo=T); soll('G3 G anders', 60 * 40 - 30 * 20, 1800, wo=T); soll('G3 G m²', 1800 / 1e4, 0.18, wo=T)
soll('G3 V', 0.18 * 1.2, 0.216, 3, wo=T); soll('G3 V cm³', 1800 * 120, 216000, wo=T, text='216\\,000'); soll('G3 L', 0.216 * 1000, 216, wo=T)
soll('G3 Fehler gemischt', 1800 * 1.2, 2160, wo=T); soll('G3 Fehler Rechteck', 0.24 * 1.2, 0.288, 3, wo=T)
soll('G4 V', pi * 144 * 15, 6785.84, wo=T); soll('G4 L', pi * 144 * 15 / 1000, 6.79, wo=T)
soll('G4 Fläche', 504 * pi, 1583.36, wo=T)
soll('G4 Fehler d', pi * 576 * 15, 27143.36, wo=T, text='27\\,143.36'); soll('G4 Fehler d L', pi * 576 * 15 / 1000, 27.14, wo=T)
soll('G4 Fehler d Fläche', pi * 576 + 2 * pi * 24 * 15, 4071.5, wo=T, text='4071.50')
soll('G4 Fehler zwei Kreise', 648 * pi, 2035.75, wo=T); soll('G4 Fehler Mantel', 360 * pi, 1130.97, wo=T)
soll('G4 mit 3.14 V', 3.14 * 2160, 6782.4, wo=T, text='6782.40'); soll('G4 mit 3.14 Fläche', 3.14 * 504, 1582.56, wo=T)
soll('G4 mit 3.14 L', 3.14 * 2.160, 6.78, wo=T)
soll('G5 h', 14 * sin(radians(50)), 10.72, wo=T); soll('G5 V', 30 * 14 * sin(radians(50)), 321.74, wo=T)
soll('G5 V mit 10.72', 30 * 10.72, 321.6, wo=T, text='321.60'); soll('G5 Fehler cos h', 14 * cos(radians(50)), 9.0, wo=T, text='9.00')
soll('G5 Fehler cos V', 420 * cos(radians(50)), 269.97, wo=T); soll('G5 Fehler s', 30 * 14, 420, wo=T)
soll('G5 Bogenmass', sin(50), -0.26, wo=T)
soll('G6 a²', 507 / 12, 42.25, wo=T); soll('G6 a', sqrt(507 / 12), 6.5, wo=T)
soll('G6 Fehler halbiert', 507 / 12 / 2, 21.13, wo=T); soll('G6 Fehler durch 4', 507 / 12 / 4, 10.56, wo=T)
soll('G7 V', 64 + 8, 72, wo=T); soll('G7 O', 96 + 24 - 8, 112, wo=T); assert 96 + 4 * 4 == 112
soll('G7 Fehler', 96 + 24, 120, wo=T); soll('G7 Fehler einmal', 96 + 24 - 4, 116, wo=T)
assert 2 + 4 + 3 + 5 + 4 + 3 + 3 == 24 and 3 + 2 + 2 + 3 + 2 == 12 and 3 + 3 + 2 + 2 + 2 == 12
assert 3 + 2 + 2 + 3 + 3 == 13 and 3 + 3 + 2 + 3 == 11 and 2 + 3 + 3 + 3 + 3 == 14

# ---------------- Fehlwerte fallen nie mit dem Sollwert zusammen (feste Aufgaben mit Diagnose)
verschieden('G4 V', pi * 144 * 15, 3.14 * 144 * 15, pi * 576 * 15)
verschieden('G5', 420 * sin(radians(50)), 420, 420 * cos(radians(50)))
verschieden('G6', 6.5, 42.25, 21.125, 10.5625)
verschieden('Sim 5/2', sqrt(400 / (9 * pi)), 400 / (9 * pi), 400 / (18 * pi), sqrt(400 / 9))
verschieden('Sim 5/4', 300 / (8 * pi), 300 / (4 * pi), 300 / (16 * pi), 300 / 8)

if FEHLER:
    print('\n'.join(FEHLER))
    raise SystemExit('%d Zahl(en) stimmen nicht.' % len(FEHLER))
print('ALLE ZAHLEN STIMMEN (%d Werte gerechnet und in den Quellen gefunden).' % N[0])
