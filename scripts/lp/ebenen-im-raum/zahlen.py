#!/usr/bin/env python3
"""Rechnet jede Zahl des Leitprogramms «Ebenen im Raum» nach — exakt, mit Brüchen (fractions), unabhängig von seite.js.

    python3 scripts/lp/ebenen-im-raum/zahlen.py

Geprüft werden: Vortest, die Beispiele der Clips, die Leistenaufgaben der fünf Arbeitsbereiche, alle Kapitelaufgaben,
der Gesamttest und die Bildregel der Arbeitsbereiche (die getönte Ebene wird in keiner Reglerstellung zum Strich).
Jede Zeile nennt die Stelle; bricht mit AssertionError ab, wenn eine Zahl nicht stimmt. Die Sonderfälle (kollinear,
parallel, Gerade in der Ebene) werden über den Rang bzw. die Determinante entschieden, nicht über die Rechnung der Seite.
"""
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raum import Sicht  # noqa: E402

n_ok = 0


def ok(bed, was):
    global n_ok
    assert bed, was
    n_ok += 1


def F(x):
    return Fr(str(x))


def V(*a):
    return tuple(F(x) for x in a)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mal(k, a):
    return tuple(F(k) * x for x in a)


def kreuz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def skal(a, b):
    return sum(x * y for x, y in zip(a, b))


def kollinear(a, b):
    return kreuz(a, b) == (0, 0, 0)


def punkt(A, u, v, s, t):
    return add(A, add(mal(s, u), mal(t, v)))


def probe(A, u, v, P):
    """Punktprobe: (s, t) oder None. Löst über die Normalgleichungen der Ebene (unabhängig von der Wahl der Gleichungen)."""
    n = kreuz(u, v)
    assert n != (0, 0, 0), 'Spannvektoren kollinear'
    w = sub(P, A)
    if skal(n, w) != 0:
        return None
    # w = s u + t v: Cramer in den zwei Koordinaten mit der grössten Determinante
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = u[i] * v[j] - u[j] * v[i]
        if det != 0:
            return ((w[i] * v[j] - w[j] * v[i]) / det, (u[i] * w[j] - u[j] * w[i]) / det)


def durchstoss(A, u, v, Q, d):
    """('punkt', r, s, t, D) | ('parallel',) | ('in',)"""
    n = kreuz(u, v)
    nd = skal(n, d)
    if nd == 0:
        return ('in',) if skal(n, sub(Q, A)) == 0 else ('parallel',)
    r = skal(n, sub(A, Q)) / nd
    D = add(Q, mal(r, d))
    s, t = probe(A, u, v, D)
    return ('punkt', r, s, t, D)


def lage_ee(A, u, v, B, p, q):
    n = kreuz(u, v)
    if skal(n, p) != 0 or skal(n, q) != 0:
        return 'schnitt'
    return 'identisch' if skal(n, sub(B, A)) == 0 else 'parallel'


# ------------------------------------------------------------------ Vortest
ok(sub(V(5, 3, 1), V(2, -1, 4)) == V(3, 4, -3), '0a')
ok(sub(mal(3, V(1, 2, 0)), mal(2, V(-2, 1, 3))) == V(7, 4, -6), '0b')
ok(kollinear(V(6, -3, 9), V(-4, 2, -6)) and mal(Fr(-2, 3), V(6, -3, 9)) == V(-4, 2, -6), '0c (1)')
ok(not kollinear(V(2, 4, 1), V(4, 8, 3)), '0c (2)')
ok(add(V(1, 2, 0), mal(2, V(2, -1, 3))) == V(5, 0, 6), '0d (a)')
ok(add(V(1, 2, 0), mal(-2, V(2, -1, 3))) == V(-3, 4, -6), '0d (b)')
ok(2 * 3 + 1 == 7 and 3 - 1 == 2, '0e')

# ------------------------------------------------------------------ Clips
A, u, v = V(1, 0, 1), V(2, 1, 0), V(0, 1, 2)                       # Clip 1 und Festhalten 1
ok(punkt(A, u, v, 2, 1) == V(5, 3, 3), 'Clip 1: s = 2, t = 1')
ok(punkt(A, u, v, -1, 0.5) == V(-1, -0.5, 2), 'Clip 1: s = −1, t = 0.5')
ok(kollinear(u, V(4, 2, 0)) and not kollinear(u, v), 'Clip 1: kollinear')
A, B, C = V(2, 0, 1), V(4, 1, 2), V(1, 3, 3)                       # Clip 2
ok(sub(B, A) == V(2, 1, 1) and sub(C, A) == V(-1, 3, 2) and not kollinear(sub(B, A), sub(C, A)), 'Clip 2: AB, AC')
ok(sub(A, B) == V(-2, -1, -1) and sub(C, B) == V(-3, 2, 1), 'Clip 2: BA, BC')
ok(probe(B, sub(A, B), sub(C, B), A) is not None and probe(B, sub(A, B), sub(C, B), C) is not None, 'Clip 2: gleiche Ebene')
ok(sub(V(6, 2, 3), A) == mal(2, sub(B, A)), 'Clip 2: C′(6|2|3) auf der Geraden AB')
A, B, C = V(1, 1, 0), V(2, 3, 1), V(4, 2, 3)                       # Kontrolle 2 (eigene Zahlen seit 27.12.2026)
ok(sub(B, A) == V(1, 2, 1) and sub(C, A) == V(3, 1, 3) and not kollinear(sub(B, A), sub(C, A)) and add(A, B) == V(3, 4, 1) and sub(A, B) == V(-1, -2, -1), 'Kontrolle 2: AB, AC, Summe, BA')
ok(sub(V(4, 7, 3), A) == mal(3, sub(B, A)) and sub(V(4, 7, 3), A) == V(3, 6, 3), 'Kontrolle 2: (4|7|3) auf AB')
ok(skal(kreuz(sub(B, A), sub(C, A)), B) != 0 and skal(kreuz(sub(B, A), sub(C, A)), A) != 0, 'Kontrolle 2: Ortsvektoren liegen nicht in der Stellung der Ebene')
A, u, v = V(1, 0, 2), V(2, 1, 0), V(1, 3, 1)                       # Clip 3
ok(probe(A, u, v, V(6, 5, 3)) == (2, 1), 'Clip 3: P(6|5|3) → s = 2, t = 1')
ok(probe(A, u, v, V(6, 5, 4)) is None and punkt(A, u, v, -1, 2) == V(1, 5, 4), 'Clip 3: Q(6|5|4) nicht in E; s = −1, t = 2 gibt (1|5|4)')
A, u, v = V(1, 0, 0), V(1, 1, 0), V(0, 1, 2)                       # Clip 4
ok(durchstoss(A, u, v, V(0, 4, 6), V(1, -1, -2)) == ('punkt', 2, 1, 1, V(2, 2, 2)), 'Clip 4: D(2|2|2)')
ok(durchstoss(A, u, v, V(0, 0, 3), V(1, 1, 0)) == ('parallel',), 'Clip 4: echt parallel')
ok(durchstoss(A, u, v, V(2, 1, 0), V(1, 1, 0)) == ('in',), 'Clip 4: g liegt in E')
ok(lage_ee(A, u, v, V(0, 0, 3), u, v) == 'parallel', 'Clip 4: F echt parallel')
A, u, v = V(0, 0, 3), V(8, 0, 0), V(0, 4, 2)                       # Clip 5: Flugdach 8 m × 4 m, vorn 3 m, hinten 5 m
ok(punkt(A, u, v, 1, 0) == V(8, 0, 3) and punkt(A, u, v, 0, 1) == V(0, 4, 5), 'Clip 5: Ecken')
ok(punkt(A, u, v, 0.75, 0.75) == V(6, 3, 4.5), 'Clip 5: Höhe über (6|3) = 4.5 m')
ok(probe(A, u, v, V(9, 2, 4)) == (Fr(9, 8), Fr(1, 2)), 'Clip 5: (9|2) neben dem Dach, s = 9/8')

# Kontrollclips (eigene Zahlen, nicht die der Einführungsclips)
A, u, v = V(2, 1, 0), V(1, 0, 2), V(0, 2, 1)                       # Kontrolle 1
ok(punkt(A, u, v, 2, 1) == V(4, 3, 5) and add(mal(2, u), v) == V(2, 2, 5) and punkt(A, u, v, 1, 2) == V(3, 5, 4), 'Kontrolle 1: Punkt und Fallen')
ok(V(-2, 0, -4) == mal(-2, u) and not kollinear(u, V(2, 0, 1)) and not kollinear(u, V(1, 2, 0)), 'Kontrolle 1: kollinear')
A, u, v = V(0, 1, 1), V(1, 1, 0), V(0, 2, 1)                       # Kontrolle 3
ok(probe(A, u, v, V(3, 4, 1)) == (3, 0), 'Kontrolle 3: P(3|4|1) in E')
ok(probe(A, u, v, V(3, 6, 3)) is None and punkt(A, u, v, 3, 2) == V(3, 8, 3), 'Kontrolle 3: Q(3|6|3) nicht in E')
ok(punkt(A, u, v, 1, 2) == V(1, 6, 3), 'Kontrolle 3: R(1|y|3) → y = 6')
A, u, v = V(0, 0, 1), V(1, 0, 1), V(0, 1, 1)                       # Kontrolle 4
ok(durchstoss(A, u, v, V(4, 3, 2), V(-1, -1, 0)) == ('punkt', 3, 1, 0, V(1, 0, 2)), 'Kontrolle 4: D(1|0|2)')
A, u, v = V(0, 0, 2.5), V(6, 0, 0), V(0, 4, 1)                     # Kontrolle 5
ok(punkt(A, u, v, 0.5, 0.75) == V(3, 3, 3.25) and probe(A, u, v, V(7, 2, 3)) == (Fr(7, 6), Fr(1, 2)), 'Kontrolle 5')

# ------------------------------------------------------------------ Arbeitsbereiche (Leistenaufgaben)
A, u = V(0, 1, 1), V(2, 0, 1)                                      # sim1: v(k) = (2k | 2 − k | k)
vk = lambda k: V(2 * k, 2 - k, k)
ok(punkt(A, u, vk(0), 2, 1) == V(4, 3, 3), 'sim1 A1')
ok(punkt(A, u, vk(0), 3, -1) == V(6, -1, 4), 'sim1 A2')
ok(punkt(A, u, vk(0), -1, 1.5) == V(-2, 4, 0), 'sim1 A3')
ok(all(kollinear(u, vk(F(k) / 2)) == (k == 4) for k in range(0, 5)) and vk(2) == mal(2, u), 'sim1 A5: nur k = 2 kollinear')
ok(not kollinear(u, V(1, 0, 2)) and V(-4, 0, -2) == mal(-2, u) and not kollinear(u, V(2, 1, 1)), 'sim1 A6')
A, B = V(1, 1, 1), V(3, 2, 2)                                      # sim2: C(5|3|c)
ok(sub(B, A) == V(2, 1, 1), 'sim2 A2')
ok(sub(V(5, 3, 0), A) == V(4, 2, -1), 'sim2 A3')
ok(all(kollinear(sub(B, A), sub(V(5, 3, c), A)) == (c == 3) for c in range(0, 7)), 'sim2 A4: nur c = 3')
ok(punkt(A, sub(B, A), sub(V(5, 3, 5), A), 1, 1) == V(7, 4, 6), 'sim2 A5')
ok(sub(V(5, 3, 5), B) == V(2, 1, 3) and sub(A, B) == V(-2, -1, -1), 'sim2 A6')
A, u, v = V(1, 1, 0), V(2, 0, 1), V(0, 2, 1)                       # sim3
ok(punkt(A, u, v, 2, 1) == V(5, 3, 3), 'sim3 A1/A2')
ok(probe(A, u, v, V(7, 5, 5)) == (3, 2), 'sim3 A3')
ok(probe(A, u, v, V(3, 7, 5)) is None and punkt(A, u, v, 1, 3) == V(3, 7, 4), 'sim3 A4')
ok(punkt(A, u, v, -1, 1) == V(-1, 3, 0), 'sim3 A5')
A, u, v = V(0, 0, 4), V(1, 0, -1), V(0, 2, 0)                      # sim4: g: (3|0|h) + r(0|1|c)
ok(durchstoss(A, u, v, V(3, 0, 3), V(0, 1, -1)) == ('punkt', 2, 3, 1, V(3, 2, 1)), 'sim4 Start')
ok(durchstoss(A, u, v, V(3, 0, 3), V(0, 1, -2)) == ('punkt', 1, 3, Fr(1, 2), V(3, 1, 1)), 'sim4 A1')
ok(durchstoss(A, u, v, V(1, 0, 5), V(0, 1, -1)) == ('punkt', 2, 1, 1, V(1, 2, 3)), 'sim4 A2')
for h in [F(x) / 2 for x in range(0, 11)]:
    for c in [F(x) / 2 for x in range(-4, 5)]:
        e = durchstoss(A, u, v, V(3, 0, h), V(0, 1, c))
        ok(e[0] == ('punkt' if c != 0 else 'in' if h == 1 else 'parallel'), 'sim4 Lage h=%s c=%s' % (h, c))
        if c != 0:
            ok(e[1] == (1 - h) / c and e[4] == (3, (1 - h) / c, 1), 'sim4 D h=%s c=%s' % (h, c))
ok(lage_ee(A, u, v, V(0, 0, 5), u, v) == 'parallel', 'sim4 A5')
A, u = V(0, 0, 4), V(6, 0, 0)                                      # sim5: Pultdach der Themenseite
ok(punkt(A, u, V(0, 5, 2), 0.5, 0.5) == V(3, 2.5, 5), 'sim5 A1')
ok(punkt(A, u, V(0, 5, 2), 0.25, 0.7) == V(1.5, 3.5, 5.4), 'sim5 A2')
ok(punkt(A, u, V(0, 5, 2), Fr(1, 6), 0.4)[1:] == V(2, 4.8), 'sim5 A3')
ok(punkt(A, u, V(0, 5, 3), 0.5, 0.5) == V(3, 2.5, 5.5), 'sim5 A5')
ok(punkt(A, u, V(0, 5, 3), Fr(1, 3), 0.8) == V(2, 4, 6.4) and punkt(A, u, V(0, 5, 2), Fr(1, 3), 0.8)[2] == F(5.6), 'sim5 A6')

# ------------------------------------------------------------------ Kapitelaufgaben
A, u, v = V(2, -1, 3), V(1, 0, 2), V(-1, 2, 1)                     # 1a
ok(punkt(A, u, v, 1, 1) == V(2, 1, 6) and punkt(A, u, v, 2, -1) == V(5, -3, 6) and punkt(A, u, v, 0, 3) == V(-1, 5, 6), '1a')
ok(punkt(V(0, 2, -1), V(3, 1, 0), V(1, 0, -2), -1, 2) == V(-1, 1, -5) and not kollinear(V(3, 1, 0), V(1, 0, -2)), '1b')
ok(V(-6, 3, -9) == mal(-3, V(2, -1, 3)) and not kollinear(V(1, 2, 0), V(2, 1, 0)) and V(-2, 0, 1) == mal(Fr(-1, 2), V(4, 0, -2)), '1c')
ok(V(2, 4, 6) == mal(2, V(1, 2, 3)) and not kollinear(V(1, 2, 3), V(1, 0, 0)), '1d')
A, B, C = V(1, 2, 0), V(3, 1, 4), V(0, 5, 2)                       # 2a
ok(sub(B, A) == V(2, -1, 4) and sub(C, A) == V(-1, 3, 2) and not kollinear(sub(B, A), sub(C, A)), '2a')
A, B, C = V(2, 1, -1), V(4, 4, 0), V(8, 10, 2)                     # 2b
ok(sub(B, A) == V(2, 3, 1) and sub(C, A) == V(6, 9, 3) == mal(3, sub(B, A)), '2b')
P, Q, R = V(0, 0, 2), V(3, 0, 0), V(0, 4, 0)                       # 2c
ok(sub(Q, P) == V(3, 0, -2) and sub(R, P) == V(0, 4, -2) and sub(P, Q) == V(-3, 0, 2) and sub(R, Q) == V(-3, 4, 0), '2c')
ok(probe(Q, sub(P, Q), sub(R, Q), R) == (0, 1) and probe(P, sub(Q, P), sub(R, P), V(Fr(3, 2), 2, 0)) == (Fr(1, 2), Fr(1, 2)), '2c Probe')
A, B, C = V(1, 1, 2), V(3, 0, 5), V(2, 4, 1)                       # 2d
ok(sub(B, A) == V(2, -1, 3) and sub(C, A) == V(1, 3, -1) and punkt(A, B, C, 1, 0) == V(4, 1, 7), '2d')
ok(probe(A, B, C, B) is None and probe(A, B, C, C) is None, '2d: Tims Ebene enthält weder B noch C')
A, u, v = V(2, 1, 0), V(1, 0, 2), V(0, 1, -1)                      # 3a, 3b
ok(probe(A, u, v, V(4, 3, 2)) == (2, 2), '3a')
ok(probe(A, u, v, V(1, 4, -4)) is None and punkt(A, u, v, -1, 3) == V(1, 4, -5), '3b')
ok(punkt(V(0, 1, 1), V(2, 1, 0), V(1, -1, 3), 2, 3) == V(7, 0, 10), '3c')
A, B, C = V(0, 0, 72), V(120, 0, 72.2), V(0, 80, 71.9)             # 3d (Tisch umgedreht, Zentimeter)
ok(sub(B, A) == V(120, 0, 0.2) and sub(C, A) == V(0, 80, -0.1) and probe(A, sub(B, A), sub(C, A), V(120, 80, 72.3)) is None
   and punkt(A, sub(B, A), sub(C, A), 1, 1) == V(120, 80, 72.1) and F(72.3) - F(72.1) == F(0.2), '3d')
A, u, v = V(0, 1, 2), V(1, 0, 1), V(0, 1, -1)                      # 4a–4e
ok(durchstoss(A, u, v, V(4, 0, 1), V(-1, 1, 1)) == ('punkt', 2, 2, 1, V(2, 2, 3)), '4a')
ok(durchstoss(A, u, v, V(1, 1, 5), V(1, 2, -1)) == ('parallel',), '4b')
ok(durchstoss(A, u, v, V(2, 0, 5), V(2, 1, 1)) == ('in',) and punkt(A, u, v, 2, -1) == V(2, 0, 5), '4c')
ok(lage_ee(A, u, v, V(3, 2, 0), V(1, 1, 0), V(0, 2, -2)) == 'parallel' and add(u, v) == V(1, 1, 0) and mal(2, v) == V(0, 2, -2)
   and punkt(A, u, v, 3, 1) == V(3, 2, 4), '4d')
ok(lage_ee(A, u, v, A, u, V(0, 0, 1)) == 'schnitt', '4e')
A, u, v = V(0, 0, 0), V(3, 0, 0), V(0, 6, 0.9)                     # 5a Rampe
ok(punkt(A, u, v, Fr(1, 3), Fr(2, 3)) == V(1, 4, 0.6) and punkt(A, u, v, 0, 0.5)[1:] == V(3, 0.45), '5a')
A, u, v = V(1, 0, 2), V(4, 0, 0), V(0, 3, 2)                       # 5b Solarpanel
ok(sub(V(5, 0, 2), A) == u and sub(V(1, 3, 4), A) == v and punkt(A, u, v, 1, 1) == V(5, 3, 4) and punkt(A, u, v, 0.5, 0.5) == V(3, 1.5, 3), '5b')
A, u, v = V(0, 0, 5), V(20, 0, 0), V(0, 12, 3)                     # 5c Halle
ok(punkt(A, u, v, 0.4, 0.75) == V(8, 9, 7.25) and punkt(A, u, v, 0.5, Fr(1, 3)) == V(10, 4, 6), '5c')
A, u, v = V(0, 0, 70), V(120, 0, 0), V(0, 60, 12)                  # 5d Pult (cm)
ok(punkt(A, u, v, 0.5, 0.5) == V(60, 30, 76) and punkt(A, u, v, 0.25, 0.75) == V(30, 45, 79), '5d')

A, u, v = V(0, 0, 2), V(6, 0, 0), V(0, 3, 1.5)                     # 5e Sonnensegel
ok(sub(V(6, 0, 2), A) == u and sub(V(0, 3, 3.5), A) == v, '5e (a)')
ok(durchstoss(A, u, v, V(2, -1, 0), V(1, 1, 1)) == ('punkt', 3, Fr(5, 6), Fr(2, 3), V(5, 2, 3)), '5e (b), (c)')
ok(durchstoss(A, u, v, V(4, -1, 0), V(1, 1, 1)) == ('punkt', 3, Fr(7, 6), Fr(2, 3), V(7, 2, 3)), '5e (d)')
A, u, v = V(0, 0, 3), V(8, 0, 0), V(0, 4, 2)                       # Festhalten 5, schräge Stange
ok(durchstoss(A, u, v, V(3, 0, 0), V(1, 1, 2)) == ('punkt', 2, Fr(5, 8), Fr(1, 2), V(5, 2, 4)), 'Festhalten 5 Stange')
ok(durchstoss(A, u, v, V(7, 0, 0), V(1, 1, 2)) == ('punkt', 2, Fr(9, 8), Fr(1, 2), V(9, 2, 4)), 'Festhalten 5 Stange daneben')
# Festhalten 3: beim Dach (0|0|4) + s(6|0|0) + t(0|5|2) enthalten y- und z-Zeile nur t
ok(V(6, 0, 0)[1] == 0 and V(6, 0, 0)[2] == 0 and V(0, 5, 2)[0] == 0, 'Festhalten 3 Gegenbeispiel Dach')

# ------------------------------------------------------------------ Gesamttest (27.12.2026 umgebaut)
A, u, v = V(3, 0, -1), V(1, 2, 0), V(-2, 1, 1)
ok(punkt(A, u, v, 3, -2) == V(10, 4, -3) and not kollinear(u, v), 'G1 (a)')
ok(kollinear(u, V(-3, -6, 0)) and mal(-3, u) == V(-3, -6, 0) and all(not kollinear(u, V(k, -6, 0)) for k in range(-9, 10) if k != -3), 'G1 (b) k = -3, nur dieses')
ok(add(mal(3, u), mal(-2, v)) == V(7, 4, -2) and punkt(A, u, v, -2, 3) == V(-5, -1, 2) and punkt(A, u, v, 3, 2) == V(2, 8, 1), 'G1 Fehlerfälle')
A, B, C = V(1, -1, 2), V(4, 0, 3), V(2, 2, 0)
ok(sub(B, A) == V(3, 1, 1) and sub(C, A) == V(1, 3, -2) and sub(C, B) == V(-2, 2, -3) and not kollinear(sub(B, A), sub(C, A))
   and punkt(A, B, C, 1, 0) == V(5, -1, 5) and probe(A, B, C, B) is None, 'G2')
# G2 (b): B liegt nicht in Noas Ebene — y-Zeile gibt t = 1/2, z-Zeile s = 1/3, x-Zeile 1 + 4/3 + 1 = 10/3 ≠ 4
ok(Fr(-1) + 2 * Fr(1, 2) == 0 and 2 + 3 * Fr(1, 3) == 3 and 1 + 4 * Fr(1, 3) + 2 * Fr(1, 2) == Fr(10, 3), 'G2 (b) Punktprobe')
ok(sub(V(1, -1, 2), V(4, 0, 3)) == V(-3, -1, -1) and add(V(1, -1, 2), V(4, 0, 3)) == V(5, -1, 5) and V(4 - 1, 0 - 1, 3 - 2) == V(3, -1, 1), 'G2 Fehler: BA, Summe, Vorzeichen')
ok(1 + 4 * Fr(1, 2) + 2 * Fr(1, 2) == 4 and 2 + 3 * Fr(1, 2) == Fr(7, 2) and 1 + 4 * Fr(1, 3) + 2 * Fr(5, 6) == 4 and -1 + 2 * Fr(5, 6) == Fr(2, 3), 'G2 (b) andere Zeilenwahl')
A, u, v = V(0, 2, 1), V(3, 0, 1), V(1, 1, -1)
P = V(10, 4, 2)
ok(probe(A, u, v, P) is None and 2 + 2 == 4 and 1 + 3 - 2 == 2 and 3 * 3 + 2 == 11 and punkt(A, u, v, 3, 2) == V(11, 4, 2), 'G3 (a) Mias Zahlen stimmen, x-Zeile 11 ≠ 10')
ok(3 * Fr(8, 3) + 2 == 10 and 1 + Fr(8, 3) - 2 == Fr(5, 3), 'G3 (a) andere Zeilenwahl')
B, p, q = V(4, 3, 1), V(4, 1, 0), V(2, -1, 2)
ok(add(u, v) == p and sub(u, v) == q and probe(A, u, v, B) == (1, 1) and lage_ee(A, u, v, B, p, q) == 'identisch' and not kollinear(p, q), 'G3 (b) dieselbe Ebene')
ok(add(B, p) == V(8, 4, 1) and add(B, q) == V(6, 2, 3) and probe(A, u, v, V(8, 4, 1)) is not None and probe(A, u, v, V(6, 2, 3)) is not None, 'G3 (b) drei Punkte von F')
A, u, v = V(1, 1, 0), V(1, 0, 2), V(0, 1, 1)
ok(durchstoss(A, u, v, V(2, 2, 1), V(1, -1, 2)) == ('punkt', 2, 3, -1, V(4, 0, 5)) and punkt(A, u, v, 3, -1) == V(4, 0, 5), 'G4 (a)')
ok(durchstoss(A, u, v, V(1, 3, 2), V(2, 1, 5)) == ('in',) and probe(A, u, v, V(1, 3, 2)) == (0, 2) and add(mal(2, u), v) == V(2, 1, 5), 'G4 (b) h liegt in E')
ok(not kollinear(V(2, 1, 5), u) and not kollinear(V(2, 1, 5), v), 'G4 (c) Lenas Voraussetzung stimmt')
ok(skal(kreuz(u, v), V(0, 0, 1)) != 0 and durchstoss(A, u, v, V(0, 0, 0), V(0, 0, 1))[0] == 'punkt', 'G4 (c) (0|0|1) nicht kombinierbar')
A, u, v = V(2, 0, 2.4), V(8, 0, 0), V(0, 6, 0.9)
ok(F(3.3) - F(2.4) == F(0.9), 'G5 (a) Höhenunterschied')
ok(durchstoss(A, u, v, V(3, -2, 0), V(1, 2, 1)) == ('punkt', 3, Fr(1, 2), Fr(2, 3), V(6, 4, 3)), 'G5 (b) schräge Stütze')
ok(durchstoss(A, V(1, 0, 0), V(0, 1, 0.15), V(3, -2, 0), V(1, 2, 1)) == ('punkt', 3, 4, 4, V(6, 4, 3)), 'G5 andere Spannvektoren')
ok(durchstoss(V(0, 0, 2.4), u, v, V(3, -2, 0), V(1, 2, 1)) == ('punkt', 3, Fr(3, 4), Fr(2, 3), V(6, 4, 3)), 'G5 Fehler: Ecke über dem Ursprung')
ok(durchstoss(A, u, V(0, 6, 3.3), V(3, -2, 0), V(1, 2, 1))[1] == -13, 'G5 Fehler: Höhe statt Höhenunterschied')
# derselbe Buchstabe: mit t: 6t = -2 + 2t -> t = -1/2, aber 2.4 + 0.9t = t -> t = 24; mit s: s = 1/7, t = -2/7, z-Zeile falsch
ok(6 * Fr(-1, 2) == -2 + 2 * Fr(-1, 2) and F(2.4) + F(0.9) * 24 == 24 and 2 + 8 * Fr(1, 7) == 3 + Fr(1, 7)
   and 6 * Fr(-2, 7) == -2 + 2 * Fr(1, 7) and F(2.4) + F(0.9) * Fr(-2, 7) != Fr(1, 7), 'G5 Fehler: derselbe Buchstabe gibt Widerspruch')
# Clips: Sonderfälle in Clip 4, Kontrollclips
A, u, v = V(1, 0, 0), V(1, 1, 0), V(0, 1, 2)
ok(durchstoss(A, u, v, V(0, 0, 3), V(1, 1, 0)) == ('parallel',) and durchstoss(A, u, v, V(2, 1, 0), V(1, 1, 0)) == ('in',)
   and probe(A, u, v, V(0, 0, 3)) is None and punkt(A, u, v, -1, 1) == V(0, 0, 2), 'Clip 4 Sonderfälle, Ebene F')
ok(sub(V(4, 2, 3), V(2, 3, 1)) == V(2, -1, 2) and sub(V(1, 1, 0), V(2, 3, 1)) == V(-1, -2, -1), 'Kontrollclip 2: BA, BC')
# Clip 7 «Zwei Ebenen»: E trifft die z-Achse in (0|0|2) (s = -1, t = 1), F hat dort den Stützpunkt (0|0|3)
ok(punkt(V(1, 0, 0), V(1, 1, 0), V(0, 1, 2), -1, 1) == V(0, 0, 2) and probe(V(1, 0, 0), V(1, 1, 0), V(0, 1, 2), V(0, 0, 3)) is None, 'Clip 7 Zwei Ebenen: Punktprobe im Bild')
ok(punkt(V(0, 0, 3), V(8, 0, 0), V(0, 4, 2), Fr(9, 8), Fr(1, 2)) == V(9, 2, 4), 'Clip 5 neben dem Dach')
ok(punkt(V(0, 0, 2.5), V(6, 0, 0), V(0, 4, 1), 0.5, 0.25) == V(3, 1, 2.75) and punkt(V(0, 0, 2.5), V(6, 0, 0), V(0, 4, 1), Fr(7, 6), 0.5)[:2] == V(7, 2), 'Kontrollclip 5')

# ------------------------------------------------------------------ Bildregel der Arbeitsbereiche
# Senkrechte Parallelprojektion, Aufsicht 30°: Breite des getönten Ebenenstücks im Bild (Fläche : längste Diagonale), in
# Pixeln des Arbeitsbereichs — für jede Reglerstellung mindestens 12 px (ausser dort, wo die Ebene absichtlich zur
# Geraden wird: sim1, Regler k gegen 2).


def breite(az, A, u, v, b, px):
    S = Sicht('ortho', az, 30)
    q = [S.p(tuple(float(x) for x in punkt(A, u, v, s, t))) for s, t in ((b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3]))]
    fl = abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))) / 2
    lg = max(math.dist(a, c) for a in q for c in q)
    return fl / lg * px


AZ = range(10, 61, 5)
m1 = min(breite(az, V(0, 1, 1), V(2, 0, 1), vk(F(k) / 2), (-1, 3, -1, 2), 36.0) for az in AZ for k in (0, 1))   # k = 0 und 0.5; mit wachsendem k dreht v auf u zu, die Ebene wird mit Absicht schmal
m2 = min(breite(az, V(1, 1, 1), V(2, 1, 1), sub(V(5, 3, c), V(1, 1, 1)), (-0.25, 1.25, -0.25, 1.25), 34.5) for az in AZ for c in range(0, 7) if c != 3)
m3 = min(breite(az, V(1, 1, 0), V(2, 0, 1), V(0, 2, 1), (-1, 3, -1, 3), 35.2) for az in AZ)
m4 = min(breite(az, V(0, 0, 4), V(1, 0, -1), V(0, 2, 0), (0, 4, -1, 2.5), 47.0) for az in AZ)
m5 = min(breite(az, V(0, 0, 4), V(6, 0, 0), V(0, 5, hk - 4), (0, 1, 0, 1), 32.7) for az in AZ for hk in (5, 5.5, 6, 6.5, 7))
for nr, m in enumerate((m1, m2, m3, m4, m5), 1):
    ok(m >= 12, 'Bildregel sim%d: Ebene nur %.1f px breit' % (nr, m))
    print('Bildregel sim%d: schmalste Ebene %.1f px' % (nr, m))

print('ALLE ZAHLEN STIMMEN (%d Prüfungen)' % n_ok)
