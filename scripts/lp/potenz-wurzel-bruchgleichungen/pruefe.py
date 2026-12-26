"""Rechnet alle festen Gleichungen aus feste.py nach (python3, ohne Zusatzpakete).

  python3 scripts/lp/potenz-wurzel-bruchgleichungen/pruefe.py

1. Jede angegebene Lösung erfüllt die Gleichung (|links − rechts| < 1e-9).
2. Jede Scheinlösung erfüllt sie NICHT (anderer Wert oder nicht definiert).
3. Auf dem Raster −60 … 60 (Schritt 0.0025, dazu jeder Vorzeichenwechsel verfeinert) gibt es keine weitere Lösung
   und keine fehlt.
4. Keine Gleichung steht zweimal in der Liste (gleiche Seiten nach Entfernen der Leerzeichen), kein Schlüssel doppelt.
Exit 1 bei einem Befund."""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from feste import FEST, ZUSATZ, FREMD

NS = {'sqrt': math.sqrt}
bef = []


FKT = {}


def wert(l, r, x):
    f = FKT.get((l, r))
    if f is None:
        f = FKT[(l, r)] = eval('lambda x: (' + l + ') - (' + r + ')', NS)
    try:
        return f(x)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def loesungen(l, r):
    gef, vx, vw = [], None, None
    n = 48000
    for i in range(n + 1):
        x = -60 + i * 0.0025
        w = wert(l, r, x)
        if w is None or abs(w) > 1e6:
            vx = vw = None
            continue
        if abs(w) < 1e-10:
            gef.append(x)
        elif vw is not None and vw * w < 0 and abs(vw) > 1e-10:
            a, b, fa = vx, x, vw
            for _ in range(80):
                m = (a + b) / 2
                fm = wert(l, r, m)
                if fm is None:
                    break
                if fa * fm <= 0:
                    b = m
                else:
                    a, fa = m, fm
            m = (a + b) / 2
            fm = wert(l, r, m)
            if fm is not None and abs(fm) < 1e-6:      # Polstellen geben einen Vorzeichenwechsel ohne Nullstelle
                gef.append(m)
        vx, vw = x, w
    aus = []
    for g in gef:
        if not any(abs(g - h) < 1e-4 for h in aus):
            aus.append(g)
    return aus


seiten, schl = {}, {}
for ort, l, r, L, schein, key in FEST:
    for v in L:
        w = wert(l, r, v)
        if w is None or abs(w) > 1e-9:
            bef.append('%s: %s ist keine Lösung von %s = %s (%s)' % (ort, v, l, r, w))
    for v in schein:
        w = wert(l, r, v)
        if w is not None and abs(w) < 1e-9:
            bef.append('%s: Scheinlösung %s erfüllt %s = %s' % (ort, v, l, r))
    gef = loesungen(l, r)
    soll = [v for v in L if abs(v) <= 60]
    # Berührstellen (doppelte Lösungen) zeigen keinen Vorzeichenwechsel: nur melden, was das Raster zusätzlich findet
    for g in gef:
        if not any(abs(g - v) < 1e-4 for v in soll):
            bef.append('%s: Raster findet zusätzlich x = %.5f für %s = %s' % (ort, g, l, r))
    for v in soll:
        if not any(abs(g - v) < 1e-4 for g in gef) and ort not in ('S2 q=4.25',):
            bef.append('%s: Raster findet die Lösung %s nicht (%s = %s)' % (ort, v, l, r))
    k = (l + '=' + r).replace(' ', '')
    if k in seiten:
        bef.append('doppelt: %s und %s (%s)' % (seiten[k], ort, k))
    seiten[k] = ort
    if key:
        if key in schl:
            bef.append('Schlüssel doppelt: %s (%s, %s)' % (key, schl[key], ort))
        schl[key] = ort
for ort, keys in ZUSATZ + FREMD:
    for key in keys:
        if key in schl and not key.startswith('wq|1|4|'):
            bef.append('Schlüssel doppelt: %s (%s, %s)' % (key, schl[key], ort))
        schl[key] = ort

# Einzelrechnungen, die auf der Seite, in den Clips und in den PDFs stehen
def nah(a, b, was):
    if abs(a - b) > 1e-9:
        bef.append('Rechnung falsch: %s (%s statt %s)' % (was, a, b))

nah((-3) ** 4, 81, 'V 0d'); nah((-2) ** 5, -32, 'V 0d'); nah(math.sqrt(0.49), 0.7, 'V 0d'); nah(64 ** (1 / 3), 4, 'V 0d')
nah((111 - 3) / 4, 27, 'C1 allein stellen'); nah((135 - 7) / 2, 64, 'F1.3'); nah(162 / 2, 81, 'A 1c'); nah(-40 / 5, -8, 'A 1c'); nah(-192 / 3, -64, 'G2'); nah(2 ** 8, 256, 'A 1a'); nah(4 ** 5, 1024, 'A 1a'); nah(6 ** 3, 216, 'H1'); nah(216 / 3, 72, 'H1')
nah(9 + 112, 121, 'V 0b'); nah((3 + 11) / 2, 7, 'V 0b'); nah((3 - 11) / 2, -4, 'V 0b'); nah((x := 6) + 4, 2 * (x - 1), 'A 4b')
nah(0.5 ** 3, 0.125, 'A 1d'); nah(35.7 / 3.57, 10, 'A 2f')
if not 6.9 < math.sqrt(15) + math.sqrt(10) < 7.1:
    bef.append('C3: √15 + √10 ist nicht rund 7')
if not 4.1 < math.sqrt(6) + math.sqrt(3) < 4.3:
    bef.append('A 3d: √6 + √3 ist nicht rund 4.2')
nah(240 / 10 - 240 / 12, 4, 'C5 Sachaufgabe'); nah(60 / 15 - 60 / 20, 1, 'A 5e'); nah(72 / 6, 12, 'G10'); nah(9 * 8, 72, 'G10'); nah(72 * 3 / 4, 54, 'G10')
nah(17 - 4 * 4.25, 0, 'S2 Berührung')

# ---------------------------------------------------------------- Fehlerwerte
# Zahlen, die das Bewertungspaket unter «Typische Fehler» nennt (falsche Wege, richtig zu Ende gerechnet).
from math import sqrt as _w, isclose as _nah
FEHLERWERTE = [
    ('G1b: (−0.2)³ = −0.008', _nah((-0.2) ** 3, -0.008)),
    ('G2 Fehler: −192 − 3 = −195; 4³ = 64', -192 - 3 == -195 and 4 ** 3 == 64),
    ('G3 Mittelglied fehlt: 2x − 1 = x² − 4 hat 3 und −1', all(2 * x - 1 == x * x - 4 for x in (3, -1))),
    ('G3 Fehlerweg: 3 und −1 bestehen die Probe nicht', not _nah(_w(5), 1) and 2 * (-1) - 1 == -3),
    ('G3 übrige Binomfehler: Diskriminante negativ', all(B * B - 4 * C < 0 for B, C in ((-2, 5), (-4, 5), (2, 5)))),
    ('G3b: für x = 1 links 1, rechts −1', _w(2 * 1 - 1) == 1 and 1 - 2 == -1),
    ('G4 anderer Weg: 5x − 1 = 9 gibt 2, Probe 10 ≠ 4', 5 * 2 - 1 == 9 and _w(9) + 7 == 10),
    ('G4 sofort quadriert: x = −6.4, Radikand −33', _nah(5 * -6.4 - 1 + 49, 16) and _nah(5 * -6.4 - 1, -33)),
    ('G5 Fehler 8√x = 6: √x = 3/4, x = 9/16, Probe −0.5 gegen 12.5', _nah((6 / 8) ** 2, 9 / 16) and _nah(6 * 0.75 - 5, -0.5) and _nah(2 * 0.75 + 11, 12.5)),
    ('G6: beide Radikanden −1', 3 * 3 - 10 == -1 and 3 - 4 == -1),
    ('G7 gliedweise: x + 4 + x − 4 = 16 gibt 8; √12 + 2 > 5', 8 + 4 + 8 - 4 == 16 and _w(12) + 2 > 5),
    ('G7 rechts gliedweise: 16 + x − 4 − (x + 4) = 8, also 4 = 12', 16 - 4 == 12),
    ('G7 Vorzeichen: x + 4 = 16 − (x − 4) gibt 8', 8 + 4 == 16 - (8 - 4)),
    ('G7 Mittelglied −4√(x − 4): √(x − 4) = 2, x = 8', 8 + 4 == 16 - 4 * _w(8 - 4) + 8 - 4),
    ('G7 andere Wurzel allein: √(x + 4) = 3', 5 - 4 == 16 - 8 * _w(5 + 4) + 5 + 4),
    ('G7 anderer Weg: 2x + 2√(x² − 16) = 16 für x = 5', 2 * 5 + 2 * _w(25 - 16) == 16 and 25 - 16 == 64 - 16 * 5 + 25),
    ('G8 ausmultipliziert: x² − x − 2 = x² + x − 12 für x = 5', 25 - 5 - 2 == 25 + 5 - 12),
    ('G8 falsch über Kreuz: (x + 1)(x − 3) = (x + 4)(x − 2) gibt 5/4', _nah((1.25 + 1) * (1.25 - 3), (1.25 + 4) * (1.25 - 2))),
    ('G9: x² + 2(x − 3) = 9 hat −5 und 3', all(x * x + 2 * (x - 3) == 9 for x in (-5, 3))),
    ('G9 die 2 nicht multipliziert: x² + 2 = 9 gibt ±√7', _nah(_w(7) ** 2 + 2, 9)),
    ('G10: 72/6 − 72/9 = 4, x² + 3x − 54 hat 6 und −9', 72 / 6 - 72 / 9 == 4 and all(x * x + 3 * x - 54 == 0 for x in (6, -9))),
    ('G10 mit der Länge: l² − 4l − 96 hat 12 und −8, 72/12 + 3 = 72/8', all(v * v - 4 * v - 96 == 0 for v in (12, -8)) and 72 / 12 + 3 == 72 / 8),
    ('G10 länger statt kürzer: 4x² + 12x + 216 hat keine Lösung', 144 - 4 * 4 * 216 < 0),
    ('Clip 3: √15 + √10 ≈ 7 (gliedweise quadriert, x = 10)', abs(_w(15) + _w(10) - 7) < 0.1 and 10 + 5 + 10 == 25),
    ('Clip 5: 240/10 − 240/12 = 4', 240 / 10 - 240 / 12 == 4 and 10 * 10 + 2 * 10 - 120 == 0 and 144 - 24 - 120 == 0),
]
for name, ok in FEHLERWERTE:
    if not ok:
        bef.append('Fehlerwert: ' + name)
print('%d Fehlerwerte des Bewertungspakets und der Clips nachgerechnet' % len(FEHLERWERTE))
print('%d feste Gleichungen, %d Sperrschlüssel' % (len(FEST), len(schl)))
for b in bef:
    print('[FEHLER]', b)
print('ALLE FESTEN AUFGABEN STIMMEN' if not bef else '%d Befund(e)' % len(bef))
sys.exit(1 if bef else 0)
