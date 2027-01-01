"""Rechnet die festen Zahlen des Leitprogramms Geraden in Ebene und Raum nach (27.12.2026) — unabhängig vom Seitencode.

  python3 scripts/lp/geraden-im-raum/pruefe_zahlen.py

(1) Jede feste Aufgabe (Vortest, Beispiele, Aufgaben der Kapitel, Clips, Gesamttest samt Fehlerfällen im Raster) wird
    mit exakten Brüchen neu gerechnet und mit dem hier von Hand abgeschriebenen Ergebnis verglichen.
(2) Die gerundeten Ergebnisse stehen wörtlich in den Quellen (Seite, Drehbücher, .tex).
(3) Feste Aufgaben sind paarweise verschieden: Keine ausgeschriebene Gerade des Gesamttests kommt auf der Seite oder in
    einem Clip vor, keine eines Clips in den Aufgaben der Seite, keine in zwei verschiedenen Aufgaben der Seite.
(4) Punktsummen: Vortest 10, Kapitel 12/12/15/12/12, Gesamttest 28 = Summe der Rasterzeilen.
(5) Kontrollclips: Die richtige Antwort steht in jedem Clip an allen drei Stellen; kein Fragetext beginnt mit «Stelle».
"""
import glob
import json
import math
import os
import re
import sys
from fractions import Fraction as Fr

HIER = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
sys.path.insert(0, HIER)
import sperre  # noqa: E402

FEHLER = []
N = [0]


def ok(bed, was):
    N[0] += 1
    if not bed:
        FEHLER.append(was)


def pkt(A, u, t):
    return tuple(a + Fr(t) * b for a, b in zip(A, u))


def sub(P, Q):
    return tuple(p - q for p, q in zip(P, Q))


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def d3(u):
    return tuple(u) + (0,) * (3 - len(u))


def kreuz(a, b):
    a, b = d3(a), d3(b)
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def koll(u, v):
    return not any(kreuz(u, v))


def param(A, u, P):
    """Parameterwerte je Zeile (None: Zeile ohne t, erfüllt; 'x': Zeile ohne t, verletzt)."""
    aus = []
    for a, b, p in zip(A, u, P):
        aus.append((None if p == a else 'x') if b == 0 else Fr(p - a, b))
    return aus


def auf(A, u, P):
    w = [x for x in param(A, u, P) if x is not None]
    return 'x' not in w and len(set(w)) <= 1


def lage(A, u, B, v):
    if koll(u, v):
        return ('identisch',) if auf(A, u, B) else ('echt parallel',)
    n, w = kreuz(u, v), sub(d3(B), d3(A))
    if dot(w, n) != 0:
        return ('windschief',)
    # t·u − s·v = w: zwei Zeilen mit Determinante ≠ 0
    U, V = d3(u), d3(v)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = U[i] * (-V[j]) - (-V[i]) * U[j]
        if det:
            t = Fr(w[i] * (-V[j]) - (-V[i]) * w[j], det)
            s = Fr(U[i] * w[j] - w[i] * U[j], det)
            S = pkt(A, u, t)
            assert S == pkt(B, v, s)
            return ('schneidend', t, s, S)


def betrag2(u):
    return dot(u, u)


def winkel(u, v, betrag=True):
    c = dot(u, v) / math.sqrt(betrag2(u) * betrag2(v))
    return math.degrees(math.acos(abs(c) if betrag else c))


def lot(A, u, P):
    t = Fr(dot(sub(P, A), u), betrag2(u))
    F = pkt(A, u, t)
    return t, F, betrag2(sub(F, P))


def r2(x):
    return '%.2f' % x


# ════════════════ (1) Seite
ok(sub((-1, 4, 5), (3, -1, 2)) == (-4, 5, 3), '0a')
ok(koll((6, -9, 3), (-4, 6, -2)) and not koll((2, 3), (4, 5)), '0b')
ok(betrag2((2, -6, 3)) == 49 and betrag2((-5, 12)) == 169, '0c')
ok(dot((3, -2, 4), (2, 5, 1)) == 0, '0d')
ok(2 * 3 - 2 == 4 and 3 + 3 * 2 == 9, '0e')
# Kapitel 1
ok(sub((6, 3), (2, 5)) == (4, -2), 'K1 Festhalten')
g = ((3, -2, 1), (-1, 2, 4))
ok(pkt(*g, 2) == (1, 2, 9) and pkt(*g, -1) == (4, -4, -3), '1a')
ok(sub((4, -1), (-2, 3)) == (6, -4) and pkt((-2, 3), (6, -4), Fr(1, 2)) == (1, 1), '1b')
ok(pkt((2, 9), (8, -15), Fr(3, 2)) == (14, Fr(-27, 2)) and betrag2((8, -15)) == 17 ** 2 and betrag2((16, -30)) == 34 ** 2, '1d')
# Kapitel 2
g = ((4, -1, 3), (-2, 1, 2))
ok(param(*g, (-2, 2, 9)) == [3, 3, 3] and param(*g, (0, 1, 6)) == [2, 2, Fr(3, 2)], '2a')
ok(pkt((1, 2, -4), (3, -1, 2), 3) == (10, -1, 2), '2b')
g = ((3, 1), (2, -4))
ok(lage(*g, (0, 7), (-1, 2)) == ('identisch',) and lage(*g, (5, -2), (1, -2)) == ('echt parallel',), '2c')
ok(param(*g, (0, 7)) == [Fr(-3, 2), Fr(-3, 2)] and pkt(*g, 1) == (5, -3), '2c Werte')
g = ((2, -3, 5), (0, 4, -1))
ok(param(*g, (2, 9, 2)) == [None, 3, 3] and pkt(*g, 1) == (2, 1, 4) and lage(*g, (2, 1, 4), (0, -8, 2)) == ('identisch',), '2d')
# Kapitel 3
ok(lage((0, 3, 1), (1, -1, 2), (5, 2, 4), (3, 1, -1)) == ('schneidend', 2, -1, (2, 1, 5)), 'K3 Beispiel')
ok(lage((-1, 4), (2, -3), (6, 4), (1, 2)) == ('schneidend', 2, -3, (3, -2)), '3a')
g = ((1, 2, -1), (1, -2, 2))
ok(lage(*g, (3, -1, 4), (-3, 6, -6)) == ('echt parallel',) and lage(*g, (-1, 6, -5), (2, -4, 4)) == ('identisch',), '3b')
ok(param(*g, (3, -1, 4))[:2] == [2, Fr(3, 2)] and param(*g, (-1, 6, -5)) == [-2, -2, -2], '3b Werte')
ok(lage((3, 0, -2), (1, 2, 1), (0, 4, 6), (2, -1, -3)) == ('windschief',), '3c')
ok(3 + 1 == 2 * 2 and 2 * 1 == 4 - 2 and (-2 + 1, 6 - 3 * 2) == (-1, 0), '3c Zeilen')
ok(lage((0, 2), (2, 1), (10, 0), (-1, 3)) == ('schneidend', 4, 2, (8, 6)), '3d')
ok(pkt((0, 2), (2, 1), 2) == (4, 4) and pkt((10, 0), (-1, 3), 2) == (8, 6) and r2(math.sqrt(20)) == '4.47', '3d Abstand')
# Kapitel 4
ok(dot((1, 2, 2), (-2, 1, -2)) == -4 and r2(winkel((1, 2, 2), (-2, 1, -2))) == '63.61' and r2(math.degrees(math.acos(-4 / 9))) == '116.39', 'K4 Beispiel')
ok(dot((3, -2), (1, 5)) == -7 and r2(winkel((3, -2), (1, 5))) == '67.62', '4a')
ok(dot((2, 2, 1), (1, -4, 8)) == 2 and betrag2((2, 2, 1)) == 9 and betrag2((1, -4, 8)) == 81 and r2(winkel((2, 2, 1), (1, -4, 8))) == '85.75', '4b')
ok(dot((6, -3), (2, 4)) == 0 and dot((4, -1, -2), (3, 2, 5)) == 0, '4c')
u, v = (2, -1, 2), (-4, 0, 3)
ok(dot(u, v) == -2 and r2(winkel(u, v, False)) == '97.66' and r2(winkel(u, v)) == '82.34', '4d')
# Kapitel 5
ok(lot((1, 0, 2), (2, 1, -2), (8, -1, 4)) == (1, (3, 1, 0), 45) and r2(math.sqrt(45)) == '6.71', 'K5 Beispiel')
ok(lot((-1, -3), (3, 1), (3, 5)) == (2, (5, -1), 40) and r2(math.sqrt(40)) == '6.32', '5a')
ok(lot((0, 1, -1), (1, -2, 2), (1, -7, 4)) == (3, (3, -5, 5), 9), '5b')
ok(lot((0, 0), (4, 3), (1, 7)) == (1, (4, 3), 25), '5c')

# ════════════════ (1) Simulationen (Leisten)
for A, u, P, t0, dt in (((4, 4), (4, 3), (-3, 5), Fr(-5, 2), Fr(1, 8)), ((-5, -2), (2, 1), (1, 6), 0, Fr(1, 4)), ((-4, 3), (4, -2), (3, 2), Fr(-1, 2), Fr(1, 8))):
    t, F, q = lot(A, u, P)
    i = (t - t0) / dt
    ok(i.denominator == 1 and 0 <= i <= 24 and all(x.denominator == 1 for x in F), 'sim5: Lotfusspunkt auf einer Reglerstufe, ganzzahlig %s' % (A,))
RA, RU = (1, 2, 0), (1, 1, 1)
RB = [(6, 1, 3), (6, 1, 4), (3, 4, 2), (5, 3, 3)]
RV = [(-1, 2, 0), (-2, -2, -2), (2, -4, 1), (1, 0, 1)]
lagen = {}
for B in RB:
    for v in RV:
        lagen.setdefault(lage(RA, RU, B, v)[0], []).append((B, v))
ok(set(lagen) == {'identisch', 'echt parallel', 'schneidend', 'windschief'}, 'sim3: alle vier Lagen einstellbar: %s' % {k: len(x) for k, x in lagen.items()})

# ════════════════ (1) Clips
g = ((-3, -1), (2, 1))
ok([pkt(*g, t) for t in (1, 2, 3, Fr(1, 2), -1)] == [(-1, 0), (1, 1), (3, 2), (-2, Fr(-1, 2)), (-5, -2)], 'Clip fahrplan')
ok(sub((4, 2), (1, 4)) == (3, -2) and pkt((1, 0, 2), (1, 2, 1), 1) == (2, 2, 3) and pkt((1, 0, 2), (1, 2, 1), 2) == (3, 4, 4), 'Clip fahrplan 2')
ok(pkt((2, -1), (-1, 3), 2) == (0, 5) and pkt((0, 0), (-1, 3), 2) == (-2, 6) and pkt((2, -1), (-1, 3), 1) == (1, 2), 'Kontrolle fahrplan F1')
ok(sub((3, 5), (-1, 2)) == (4, 3) and betrag2((12, 5)) == 169 == 13 ** 2 and 12 + 5 == 17 and 12 * 5 == 60, 'Kontrolle fahrplan F2/F4')
g = ((-2, -1), (3, 2))
ok(param(*g, (4, 3)) == [2, 2] and param(*g, (7, 4)) == [3, Fr(5, 2)] and pkt(*g, 3) == (7, 5) and pkt(*g, Fr(5, 2)) == (Fr(11, 2), 4), 'Clip punktprobe')
ok(param((2, 0, 1), (1, 2, -1), (5, 6, -1)) == [3, 3, 2] and lage(*g, (4, 3), (-6, -4)) == ('identisch',), 'Clip punktprobe 2')
ok(param((1, 2), (2, -1), (7, -1)) == [3, 3] and param((0, 1, 4), (1, 2, -1), (2, 5, 3)) == [2, 2, 1], 'Kontrolle punktprobe F1/F2')
ok(lage((3, 0), (1, 2), (5, 4), (-2, -4)) == ('identisch',) and param((3, 0), (1, 2), (5, 4)) == [2, 2], 'Kontrolle punktprobe F3')
g = ((2, 5, 1), (0, 3, 1))
ok(not auf(*g, (3, 8, 2)) and pkt(*g, 1) == (2, 8, 2) and pkt(*g, -2) == (2, -1, -1), 'Kontrolle punktprobe F4')
g, h = ((2, 1, 0), (1, 2, 1)), ((1, 9, 5), (2, -1, -1))
ok(lage(*g, *h) == ('schneidend', 3, 2, (5, 7, 3)) and lage(*g, (1, 9, 6), (2, -1, -1)) == ('windschief',), 'Clip lage')
ok((2 + 3, 1 + 2 * 2) == (5, 5) and (1 + 2 * 3, 9 - 2) == (7, 7) and (3, 6 - 2) == (3, 4), 'Clip lage: angehoben, (I) und (II) geben s = 2, t = 3, (III) 3 = 4')
ok(2 + 1 == 1 + 2 * 1 and (1 + 2 * 1, 9 - 1) == (3, 8), 'Clip lage: derselbe Buchstabe')
ok(lage(*g, (5, 0, 1), (1, 2, 1)) == ('echt parallel',) and sub((5, 0, 1), (3, -1, 1)) == (2, 1, 0), 'Clip lage: Parallele')
g = ((1, 0, 2), (2, -1, 3))
ok(lage(*g, (4, 4, 0), (-4, 2, -6)) == ('echt parallel',) and param(*g, (4, 4, 0))[:2] == [Fr(3, 2), -4], 'Kontrolle lage F1')
ok(lage((1, 1), (1, 2), (6, 2), (1, -1)) == ('schneidend', 2, -3, (3, 5)) and auf((1, 1), (1, 2), (2, 3)) and not auf((6, 2), (1, -1), (2, 3)), 'Kontrolle lage F3')
u, v = (4, 1), (-2, 3)
ok(dot(u, v) == -5 and betrag2(u) == 17 and betrag2(v) == 13 and r2(winkel(u, v, False)) == '109.65' and r2(winkel(u, v)) == '70.35', 'Clip schnittwinkel')
ok(dot((3, 2), (-2, 3)) == 0 and dot((2, 1, -2), (1, 2, 2)) == 0 and Fr(6, 12) == Fr(1, 2) and r2(math.degrees(math.acos(0.5))) == '60.00', 'Clip schnittwinkel 2')
ok(lot((1, -2), (1, 2), (6, 3)) == (3, (4, 4), 5) and betrag2(sub((1, -2), (6, 3))) == 50 and r2(math.sqrt(5)) == '2.24' and r2(math.sqrt(50)) == '7.07', 'Clip lot')
ok(lot((0, 1), (1, 1), (4, 3)) == (3, (3, 4), 2) and betrag2(sub((0, 1), (4, 3))) == 20 and r2(math.sqrt(2)) == '1.41' and r2(math.sqrt(20)) == '4.47', 'Kontrolle lot')

# ════════════════ (1) Gesamttest und Raster
T_, B_ = (2, 1, 0), (8, 4, 2)
ok(sub(B_, T_) == (6, 3, 2) and pkt(T_, (6, 3, 2), Fr(1, 2)) == (5, Fr(5, 2), 1) and betrag2((6, 3, 2)) == 49 and 700 / 5 == 140, 'G1')
ok(pkt(T_, B_, Fr(1, 2)) == (6, 3, 1) and betrag2(B_) == 84 and 6 + 3 + 2 == 11 and r2(math.sqrt(84) * 100) == '916.52' and r2(math.sqrt(84) * 20) == '183.30'
   and pkt(T_, (-6, -3, -2), Fr(1, 2)) == (-1, Fr(-1, 2), -1) and 1100 / 5 == 220 and 7 / 5 == 1.4, 'G1 Fehlerfälle')
g = ((2, -1, 3), (1, 3, -2))
ok(param(*g, (5, 8, -3)) == [3, 3, 3] and pkt(*g, -2) == (0, -7, 7) and pkt(*g, 2)[1] == 5, 'G2')
g, h = ((1, 1, 2), (2, 1, -1)), ((2, 9, -3), (1, -2, 1))
ok(lage(*g, *h) == ('schneidend', 2, 3, (5, 3, 0)) and lage(*g, (2, 9, 1), (1, -2, 1)) == ('windschief',) and (2 - 2, 1 + 3) == (0, 4)
   and 1 + 2 * 2 == 2 + 3 and 1 + 2 == 9 - 2 * 3, 'G3')
g = ((4, -2), (-6, 9))
ok(lage(*g, (0, 4), (2, -3)) == ('identisch',) and param(*g, (0, 4)) == [Fr(2, 3), Fr(2, 3)] and param((0, 4), (2, -3), (4, -2)) == [2, 2]
   and lage(*g, (0, 5), (2, -3)) == ('echt parallel',) and lage(*g, (0, -1), (2, -3)) == ('echt parallel',)
   and pkt(*g, 1) == (-2, 7) and lage(*g, (-2, 7), (4, -6)) == ('identisch',) and Fr(-2, 3) * -6 == 4 and Fr(-2, 3) * 9 == -6, 'G4')
u, v = (4, -4, 7), (1, 2, -2)
ok(dot(u, v) == -18 and betrag2(u) == 81 and betrag2(v) == 9 and Fr(18, 27) == Fr(2, 3) and r2(winkel(u, v)) == '48.19' and r2(winkel(u, v, False)) == '131.81'
   and r2(math.acos(2 / 3)) == '0.84' and r2(math.acos(-2 / 3)) == '2.30' and dot((-2, 5, 4), u) == 0 and 4 * -12 + 20 + 28 == 0, 'G5')
ok(lot((1, -2, 3), (2, 2, -1), (7, 1, 3)) == (2, (5, 2, 1), 9) and betrag2(sub((1, -2, 3), (7, 1, 3))) == 45 and betrag2((2, 2, -1)) == 9
   and betrag2(sub((5, 2, 1), (1, -2, 3))) == 36 and 3 * 2 == 6 and (9, -36, 45) == (4 + 4 + 1, -24 - 12, 36 + 9), 'G6')

# ════════════════ (2) gerundete Ergebnisse stehen in den Quellen
seite = open(os.path.join(R, 'leitprogramme', 'geraden-im-raum.html'), encoding='utf-8').read()
paket = open(os.path.join(R, 'downloads', 'leitprogramme', 'geraden-im-raum', 'bewertungspaket.tex'), encoding='utf-8').read()
test = open(os.path.join(R, 'downloads', 'leitprogramme', 'geraden-im-raum', 'gesamttest.tex'), encoding='utf-8').read()
clips = {os.path.basename(p)[len('s4-3c-lp-'):-5]: json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(R, 'clips', 's4-3c-lp-*.json')))}
roh = {k: json.dumps(v, ensure_ascii=False) for k, v in clips.items()}
for w in ('63.61', '116.39', '67.62', '85.75', '97.66', '82.34', '6.71', '6.32', '4.47'):
    ok(w in seite, 'Seite nennt %s' % w)
for w in ('48.19', '131.81', '0.84', '2.30', '6.71', '916.52', '183.30'):
    ok(w in paket, 'Bewertungspaket nennt %s' % w)
for k, ws in (('schnittwinkel', ('109.65', '70.35')), ('lot', ('2.24', '7.07')), ('kontrolle-lot', ('1.41', '4.47'))):
    for w in ws:
        ok(w in roh[k], 'Clip %s nennt %s' % (k, w))
# gerundet nie mit «=»
for name, text in [('Seite', seite), ('Paket', paket), ('Test', test)] + list(roh.items()):
    for m in re.finditer(r'=\s*(?:\\f[a-d]\{)?\s*(\d+\.\d\d)(?!\d)\s*(?:\^\\circ|°)?', text):
        if m.group(1) in ('63.61', '67.62', '85.75', '97.66', '82.34', '6.71', '6.32', '4.47', '48.19', '131.81', '116.39', '916.52', '183.30', '109.65', '70.35', '2.24', '7.07', '1.41'):
            ok(False, '%s: gerundeter Wert mit «=»: %s' % (name, text[max(0, m.start() - 40):m.end()]))
ok(len(clips) == 10, 'zehn Drehbücher')


# ════════════════ (3) feste Aufgaben paarweise verschieden (ausgeschriebene Geraden)
def geraden(text):
    keys = set()
    for z in text.split('\n'):
        T, marke = sperre.tupel(sperre.normal(z))
        for m in sperre.RE_GERADE.finditer(marke):
            i, j = int(m.group(1)), int(m.group(3))
            if len(T[i]) == len(T[j]) and not any(isinstance(x, str) for x in T[i] + T[j]):
                keys.add(sperre.gkey(T[i], T[j]))
    keys.discard(None)
    return keys


inhalt = seite[seite.index('<body>'):seite.index('/* Leitprogramm Geraden in Ebene und Raum — Simulationen')]
aufgaben = {}
for m in re.finditer(r'<div class="frage"><span class="nr">(\w+)</span>.*?</li>', inhalt, re.S):
    aufgaben[m.group(1)] = geraden(m.group(0))
ok(len(aufgaben) == 25, '25 feste Aufgaben auf der Seite gefunden (%d)' % len(aufgaben))
namen = sorted(aufgaben)
for i, a in enumerate(namen):
    for b in namen[i + 1:]:
        ok(not (aufgaben[a] & aufgaben[b]), 'Aufgaben %s und %s teilen eine Gerade: %s' % (a, b, aufgaben[a] & aufgaben[b]))
alle_aufg = set().union(*aufgaben.values())
rest = re.sub(r'<div class="frage"><span class="nr">(\w+)</span>.*?</li>', '', inhalt, flags=re.S)
ok(not (geraden(rest) & alle_aufg), 'Beispiel und Aufgabe teilen eine Gerade: %s' % (geraden(rest) & alle_aufg))
gt = geraden(test)
ok(len(gt) == 5, 'Gesamttest: 5 verschiedene ausgeschriebene Geraden (G2, G3 zwei, G4 Mia, G6; Noahs hat den Parameter c) (%d)' % len(gt))
ok(not (gt & geraden(inhalt)), 'Gesamttest und Seite teilen eine Gerade: %s' % (gt & geraden(inhalt)))
cl = {}
for k, d in clips.items():
    s = set()
    for t in sperre.strings(d):
        s |= geraden(t)
    cl[k] = s
    ok(not (s & gt), 'Clip %s und Gesamttest teilen eine Gerade: %s' % (k, s & gt))
    ok(not (s & alle_aufg), 'Clip %s und Aufgaben der Seite teilen eine Gerade: %s' % (k, s & alle_aufg))
    ok(not (s & geraden(rest)), 'Clip %s und Beispiele der Seite teilen eine Gerade: %s' % (k, s & geraden(rest)))
kn = sorted(cl)
for i, a in enumerate(kn):
    for b in kn[i + 1:]:
        if a.replace('kontrolle-', '') == b.replace('kontrolle-', ''):
            continue
        ok(not (cl[a] & cl[b]), 'Clips %s und %s teilen eine Gerade: %s' % (a, b, cl[a] & cl[b]))

# ════════════════ (4) Punktsummen
summe = {}
for m in re.finditer(r'<span class="nr">(\d)\w</span><span class="pkt">\((\d+) P\)</span>', inhalt):
    summe[m.group(1)] = summe.get(m.group(1), 0) + int(m.group(2))
ok(summe == {'0': 10, '1': 12, '2': 12, '3': 15, '4': 12, '5': 12}, 'Punktsummen der Seite: %s' % summe)
kopf = [int(x) for x in re.findall(r'\\begin\{lpaufgabe\}\{G\d\}\{[^}]*\}\{(\d+) P\}', test)]
ok(kopf == [4, 3, 6, 4, 5, 6] and sum(kopf) == 28, 'Gesamttest: Punkte %s' % kopf)
raster = []
for m in re.finditer(r'\\begin\{lpaufgabe\}\{(G\d)\}\{[^}]*\}\{(\d+) P\}(.*?)\\end\{lpaufgabe\}', paket, re.S):
    zeilen = re.findall(r'&\s*(\d)(?:\\E|\\A)?\s*&', m.group(3))
    raster.append(sum(int(z) for z in zeilen))
    ok(raster[-1] == int(m.group(2)), 'Raster %s: %d Punkte in den Zeilen, %s im Kopf' % (m.group(1), raster[-1], m.group(2)))
ok(raster == kopf, 'Raster und Test: %s / %s' % (raster, kopf))
ok('/ 28' in test and 'von 28' in paket and '25 – 28 P' in paket and '25 – 28 P' in seite and '28 Punkte' in seite and '24' not in re.sub(r'19 – 24 P', '', paket[paket.index('Selbsteinsch'):]), 'Gesamtpunktzahl 28 überall')
ok('50 Minuten' in test and '45 Minuten' not in test and '≈ 50 min · 28 Punkte' in seite and 'Rund 50 Minuten' in seite and 'rund 285 Minuten' in seite
   and '280' not in re.sub(r'viewBox="[^"]*"', '', seite[seite.index('Planung (Minuten)'):seite.index('Planung (Minuten)') + 1500])
   and 10 + 40 + 40 + 65 + 35 + 45 + 50 == 285, 'Zeiten: Gesamttest 50 min, Summe 285 min')

# ════════════════ (5) Kontrollclips
for k, d in clips.items():
    if not k.startswith('kontrolle-'):
        ok('fragen' not in d, '%s: Einführungsclip ohne Fragen' % k)
        continue
    stellen = [f['richtig'] for f in d['fragen']]
    ok(len(stellen) == 4 and set(stellen) == {0, 1, 2}, '%s: richtige Antwort an den Stellen %s' % (k, stellen))
    for f in d['fragen']:
        ok(not f['text'].startswith('Stelle'), '%s: Fragetext beginnt mit «Stelle»' % k)
        ok(len(f['optionen']) == 3 and len(set(f['optionen'])) == 3, '%s: drei verschiedene Optionen' % k)
        ok(set(f['rueck']) == {'0', '1', '2'}, '%s: Rückmeldung zu jeder Option' % k)
        for i, t in f['rueck'].items():
            if int(i) != f['richtig']:
                ok(f['optionen'][f['richtig']] not in t, '%s: Rückmeldung sagt die Lösung vor: %s' % (k, t))
for name, text in [('Seite', inhalt), ('Paket', paket), ('Test', test)] + list(roh.items()):
    ok('ß' not in text, '%s enthält ß' % name)
    ok(not re.search(r'\d,\d', re.sub(r'\[[^\]]*\]|\([^)]*\)|\{[^}]*\}', '', text)) or name not in ('Test', 'Paket'), '%s: Dezimalkomma?' % name)
    ok('Prüfung' not in text, '%s nennt «Prüfung»' % name)

if FEHLER:
    for f in FEHLER:
        print('[FEHLER]', f)
    print('%d von %d Proben falsch' % (len(FEHLER), N[0]))
    sys.exit(1)
print('ALLE ZAHLEN BESTÄTIGT (%d Proben)' % N[0])
