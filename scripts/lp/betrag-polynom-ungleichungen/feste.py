"""Liste aller festen (gestellten) Aufgaben, soweit eine Zufallsübung sie würfeln könnte, und Sperrliste für seite.js.

  python3 scripts/lp/betrag-polynom-ungleichungen/feste.py           # schreibt FESTE in seite.js (zwischen den Marken)
  python3 scripts/lp/betrag-polynom-ungleichungen/feste.py --liste   # nur ausgeben

Jede Zeile: (Quelle, Aufgabe im Wortlaut, Schlüssel). Gesperrt wird in **Normalform** (Prüfung vom 26.12.2026, M3):
Der Schlüssel ist derselbe für jede Schreibweise derselben Aufgabe — gestellte Form, Kern nach dem Alleinstellen,
Vielfaches, ausmultiplizierte oder faktorisierte Form. Die Übungstypen in seite.js bilden ihn mit `sperr(A)`:
  B|m|r           Betragsgleichung mit Kern |x − m| = r (aus |a·x + b| = c: m = −b/a, r = c/|a|; aus k·|x − m| + d = e:
                  r = (e − d)/k)                                                       betrag-c, betrag-isol
  F|m|p|a|b       |m·x + p| = a·x + b, ganzzahlig und gekürzt, m > 0                    fall-pruefen, fall-loesen
  P|r1,r2,…       Polynomgleichung: die verschiedenen reellen Lösungen, aufsteigend     produktform, ausklammern, anzahl
  U|a|b|rel|c|d   a·x + b rel c·x + d, gekürzt; von den vier gleichwertigen Schreibweisen (Seiten getauscht, mit −1
                  multipliziert) die kleinste Zeichenkette                               lin-ungl
  BU|m|rel|r      |x − m| rel r; das Intervall [a; b] ist BU|(a+b)/2|≤|(b−a)/2          betrag-ungl, intervall-betrag
  V|a|b|rel       (x − a)(x − b) rel 0 mit a < b (auch ausmultipliziert)                vz-quadr
  Z|r^e,…         Produkt aus drei Linearfaktoren (Nullstelle^Exponent, aufsteigend)    vz-zeichen
  VB|z|n|rel      (x − z)/(x − n) rel 0 (auch die Endform einer Bruchungleichung mit rechter Seite ≠ 0)   vz-bruch
Quellen: die Seite (Clips, Simulationen, Festhalten, Aufgaben, Vortest), die Clips, die Themenseite 2.2c, der eigene
Gesamttest samt Bewertungspaket und die Gesamttests der Leitprogramme Betragsfunktionen, Polynomfunktionen,
Gleichungen: Grundlagen und Gleichungen: Typ und Strategie. Auch Zwischen- und Endformen, die ausgeschrieben dastehen.

pruefe_sperre.mjs prüft diese Liste gegen eine **zweite, unabhängige Aufstellung**: Es liest alle Gleichungen und
Ungleichungen maschinell aus denselben Quellen und vergleicht jeden Wurf rechnerisch damit (nicht über die Schlüssel).
Meldet es einen Treffer, fehlt hier ein Eintrag. Wer eine feste Aufgabe ändert oder neu schreibt, trägt sie hier ein.
"""
import os
import re
import sys
from fractions import Fraction as Fr
from functools import reduce
from math import gcd

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'


def num(v):
    """Wie num() in seite.js: auf 6 Stellen, ohne Nullen am Schluss."""
    t = ('%.6f' % float(v)).rstrip('0').rstrip('.')
    return '0' if t in ('-0', '') else t


def B(a, b, c):
    """|a·x + b| = c"""
    return 'B|%s|%s' % (num(Fr(-b) / Fr(a)), num(Fr(c) / abs(Fr(a))))


def BI(k, m, d, e):
    """k·|x − m| + d = e"""
    return 'B|%s|%s' % (num(m), num((Fr(e) - Fr(d)) / Fr(k)))


def F(m, p, a, b):
    """|m·x + p| = a·x + b"""
    w = [Fr(str(v)) for v in (m, p, a, b)]
    if w[0] < 0:
        w[0], w[1] = -w[0], -w[1]
    nenner = reduce(lambda u, v: u * v // gcd(u, v), [v.denominator for v in w], 1)
    g = [int(v * nenner) for v in w]
    t = reduce(gcd, [abs(v) for v in g])
    return 'F|' + '|'.join(str(v // t) for v in g)


def P(*r):
    return 'P|' + ','.join(num(v) for v in sorted(set(Fr(str(v)) for v in r)))


def U(a, b, rel, c, d):
    """a·x + b rel c·x + d in Normalform wie uNorm() in seite.js: gekürzt, kleinste der vier gleichwertigen Schreibweisen."""
    dr = {'<': '>', '≤': '≥', '>': '<', '≥': '≤'}
    g = reduce(gcd, [abs(v) for v in (a, b, c, d)]) or 1
    a, b, c, d = a // g, b // g, c // g, d // g
    return sorted('U|%s|%s|%s|%s|%s' % t for t in [(a, b, rel, c, d), (c, d, dr[rel], a, b), (-a, -b, dr[rel], -c, -d), (-c, -d, rel, -a, -b)])[0]


def BU(m, rel, r):
    return 'BU|%s|%s|%s' % (num(m), rel, num(r))


def I(a, b):
    a, b = Fr(str(a)), Fr(str(b))
    return BU((a + b) / 2, '≤', (b - a) / 2)


def V(a, b, rel):
    a, b = sorted((a, b))
    return 'V|%s|%s|%s' % (a, b, rel)


def Z(*re_):
    return 'Z|' + ','.join('%s^%s' % (r, e) for r, e in sorted(re_))


def VB(z, n, rel):
    return 'VB|%s|%s|%s' % (z, n, rel)


GT_BF = 'Gesamttest Betragsfunktionen'
GT_ST = 'Gesamttest Gleichungen: Typ und Strategie'
TS = 'Themenseite'
FEST = [
    # ── Betragsgleichungen, Kern |x − m| = r
    (TS + ', Clip betrag', '|2x + 1| = 7', B(2, 1, 7)),
    (TS, '|x − 3| = 5', B(1, -3, 5)),
    (TS + ' Mini-Check', '|x − 2| = −3', B(1, -2, -3)),
    (TS, '|3x − 6| = 12', B(3, -6, 12)),
    ('Clip betrag', '|x − 1| = 4', B(1, -1, 4)),
    ('Clip betrag, Festhalten 1', '3|x − 2| − 4 = 11 (Kern |x − 2| = 5)', BI(3, 2, -4, 11)),
    ('Clip kontrolle-betrag F1', '|x − 4| = 7', B(1, -4, 7)),
    ('Clip kontrolle-betrag F2', '|x + 3| = 2', B(1, 3, 2)),
    ('Clip kontrolle-betrag F3', '|x + 4| = 1.5', B(1, 4, 1.5)),
    ('Clip kontrolle-betrag F4', '2|x| + 6 = 4 (Kern |x| = −1)', BI(2, 0, 6, 4)),
    ('Clip kontrolle-betrag F5', '|x − 3| = 0', B(1, -3, 0)),
    ('Simulation 1', '|x + 2| = 6', B(1, 2, 6)),
    ('Simulation 1', '|4x − 8| = 12', B(4, -8, 12)),
    ('Simulation 1', '2|x − 1| − 3 = 7 (Kern |x − 1| = 5)', BI(2, 1, -3, 7)),
    ('Simulation 1', '|2x − 5| + 4 = 1 (Kern |2x − 5| = −3)', B(2, -5, -3)),
    ('Simulation 1', '|4x + 2| = 0', B(4, 2, 0)),
    ('Aufgabe 1a', '|x − 6| = 2', B(1, -6, 2)),
    ('Aufgabe 1a', '|3x + 3| = 12', B(3, 3, 12)),
    ('Aufgabe 1a', '|x| + 5 = 2 (Kern |x| = −3)', B(1, 0, -3)),
    ('Aufgabe 1b', '5 − 2|x + 1| = −3 (Kern |x + 1| = 4)', BI(-2, -1, 5, -3)),
    ('Aufgabe 1d', '|2x − 2| = 4', B(2, -2, 4)),
    ('Aufgabe 1e', '|x + 2| = 3.5', B(1, 2, 3.5)),
    ('Aufgabe 2d', '|x − 3| = 5', B(1, -3, 5)),
    ('Gesamttest G1', '|2x − 3| = 9', B(2, -3, 9)),
    ('Gesamttest G1', '6 − |x + 4| = 8 (Kern |x + 4| = −2)', BI(-1, -4, 6, 8)),
    ('Gesamttest G2 (Lösung)', '|x − 3| = 4, auch |2x − 6| = 8', B(1, -3, 4)),
    ('Bewertungspaket G2 (Fehlerwerte)', '|x − 4| = 3', B(1, -4, 3)),
    ('Bewertungspaket G2 (Fehlerwerte)', '|x + 3| = 4', B(1, 3, 4)),
    ('Bewertungspaket G2 (Fehlerwerte)', '|x − 3| = 8', B(1, -3, 8)),
    (GT_BF + ', ' + GT_ST, '|3x − 6| = 9', B(3, -6, 9)),
    # ── Fallunterscheidung |m·x + p| = a·x + b
    ('Clip faelle, Festhalten 2', '|x − 3| = 2x', F(1, -3, 2, 0)),
    ('Clip faelle', '|2x − 4| = x + 1', F(2, -4, 1, 1)),
    ('Clip kontrolle-faelle', '|x − 4| = 3x', F(1, -4, 3, 0)),
    ('Clip kontrolle-faelle', '|x| = x − 2', F(1, 0, 1, -2)),
    ('Clip kontrolle-faelle, Aufgabe 2e', '|2x − 2| = x + 2, |x − 1| = 0.5x + 1', F(2, -2, 1, 2)),
    ('Clip kontrolle-faelle', '|3x − 3| = x + 5', F(3, -3, 1, 5)),
    ('Simulation 2', '|x + 4| = 2x − 1', F(1, 4, 2, -1)),
    ('Simulation 2', '|x − 2| = 3x', F(1, -2, 3, 0)),
    ('Simulation 2', '|2x − 6| = x', F(2, -6, 1, 0)),
    ('Simulation 2', '|x − 1| = x − 5', F(1, -1, 1, -5)),
    ('Aufgabe 2a', '|x − 4| = 2x + 1', F(1, -4, 2, 1)),
    ('Aufgabe 2b', '|3x + 3| = x + 7', F(3, 3, 1, 7)),
    ('Aufgabe 2c', '|x + 1| = 2x − 4', F(1, 1, 2, -4)),
    ('Gesamttest G3', '|x + 5| = 3x − 1', F(1, 5, 3, -1)),
    # ── Polynomgleichungen: verschiedene reelle Lösungen
    (TS + ', Clip nullprodukt, Festhalten 3', '(x + 1)(x − 2)(x² − 9) = 0', P(-3, -1, 2, 3)),
    (TS + ' (früher)', 'x³ = 9x', P(-3, 0, 3)),
    ('Themenseite s2-1, Clip nullprodukt, Festhalten 3', 'x³ = 49x', P(-7, 0, 7)),
    (TS + ' Mini-Check', '2x(x − 5)(x + 7) = 0', P(-7, 0, 5)),
    (TS, '(x + 1)(x − 2)(x − 5) = 0', P(-1, 2, 5)),
    (TS + ' (als Ungleichung)', '(x + 2)(x − 1)(x − 4)', P(-2, 1, 4)),
    ('Clip nullprodukt', '(x² + 4)(x − 1)²(x + 3) = 0', P(-3, 1)),
    ('Clip nullprodukt', 'x³ − x² − 6x = 0, x(x + 2)(x − 3) = 0', P(-2, 0, 3)),
    ('Clip kontrolle-nullprodukt F1', 'x(x + 2)(x − 5) = 0', P(-2, 0, 5)),
    ('Clip kontrolle-nullprodukt F2', '(x + 6)(x² + 5) = 0', P(-6)),
    ('Clip kontrolle-nullprodukt F3', 'x³ = 16x', P(-4, 0, 4)),
    ('Clip kontrolle-nullprodukt F4', '(x + 1)(x − 2)² = 0', P(-1, 2)),
    ('Clip kontrolle-nullprodukt F5', '3x(x − 2)(x + 7) = 0', P(-7, 0, 2)),
    ('Simulation 3', '(x − 4)(x + 1)(2x − 3) = 0', P(-1, 1.5, 4)),
    ('Simulation 3', '(x + 2)(x² − 16)(x² + 9) = 0', P(-4, -2, 4)),
    ('Simulation 3', 'x³ = 4x²', P(0, 4)),
    ('Simulation 3', 'x³ + 2x² − 15x = 0', P(-5, 0, 3)),
    ('Simulation 3', 'x(x + 1)²(x² + x − 2) = 0', P(-2, -1, 0, 1)),
    ('Aufgabe 3a', '(x − 7)(x + 3)(x + 8) = 0', P(-8, -3, 7)),
    ('Aufgabe 3a', '(2x + 5)(x² − 49) = 0', P(-7, -2.5, 7)),
    ('Aufgabe 3a', '(x² + 3)(x − 6)² = 0', P(6)),
    ('Aufgabe 3b', 'x³ + 3x² = 10x, x(x + 5)(x − 2) = 0', P(-5, 0, 2)),
    ('Aufgabe 3c', 'x⁴ = 25x²', P(-5, 0, 5)),
    ('Aufgabe 3d', '(x² − 4x + 3)(x² − 4x + 5) = 0', P(1, 3)),
    ('Aufgabe 3e', 'x³ − 4x = 0', P(-2, 0, 2)),
    ('Vortest 0b', 'x² + 5x − 14 = 0', P(-7, 2)),
    ('Vortest 0c', 'x² − 5x = 0', P(0, 5)),
    ('Vortest 0c', 'x² = 49', P(-7, 7)),
    ('Simulation 5 (als Ungleichung)', '(x + 3)(x + 1)(x − 2)', P(-3, -1, 2)),
    ('Aufgabe 5b (als Ungleichung)', '(x + 4)(x − 1)(x − 6)', P(-4, 1, 6)),
    ('Gesamttest G4', '(x − 2)(3x + 1)(x² + 7) = 0', P(Fr(-1, 3), 2)),
    ('Gesamttest G4', 'x³ + 12x = 8x², x(x − 2)(x − 6) = 0', P(0, 2, 6)),
    ('Bewertungspaket G4 (Fehlerwert)', 'x(x² + 8x + 12) = 0', P(-6, -2, 0)),
    ('Gesamttest G5', '(x² + 4)(x² − 4)(x − 2) = 0', P(-2, 2)),
    ('Gesamttest G10 (als Ungleichung)', '(x + 3)(x − 1)(x − 4)', P(-3, 1, 4)),
    # ── Lineare Ungleichungen a·x + b rel c·x + d
    (TS + ', Clip ungleichung, Festhalten 4', '5 − 2x < 11', U(-2, 5, '<', 0, 11)),
    ('Clip ungleichung', '2x + 1 < 7', U(2, 1, '<', 0, 7)),
    ('Clip kontrolle-ungleichung F2', '3x − 2 ≤ 10', U(3, -2, '≤', 0, 10)),
    ('Clip kontrolle-ungleichung F3', '7 − x ≥ 2', U(-1, 7, '≥', 0, 2)),
    ('Simulation 4', '4 − 3x > −5', U(-3, 4, '>', 0, -5)),
    ('Simulation 4', '2x − 3 ≥ 5x + 6', U(2, -3, '≥', 5, 6)),
    ('Aufgabe 4a', '8 − 3x ≤ 20', U(-3, 8, '≤', 0, 20)),
    ('Aufgabe 4a', '2(x − 1) < 5x + 7', U(2, -2, '<', 5, 7)),
    ('Vortest 0e', '3x + 2 ≤ 14', U(3, 2, '≤', 0, 14)),
    ('Simulation 5 (falsche Wahl)', 'x + 3 ≤ 2', U(1, 3, '≤', 0, 2)),
    ('Gesamttest G6', '7 − 4x ≥ 19', U(-4, 7, '≥', 0, 19)),
    # ── Betragsungleichungen |x − m| rel r und Intervalle [a; b]
    (TS + ', Clip ungleichung', '|x − 2| ≤ 3, [−1; 5]', BU(2, '≤', 3)),
    ('Clip ungleichung', '|x − 2| > 3', BU(2, '>', 3)),
    (TS + ' Mini-Check', '|x| > 4', BU(0, '>', 4)),
    (TS + ' Mini-Check', '|x + 1| < 2', BU(-1, '<', 2)),
    (TS, '|x − 10| ≤ 0.2, [9.8; 10.2]', BU(10, '≤', 0.2)),
    ('Clip g1-2-betrag (Vorwissen)', '|x − 1| ≤ 3, [−2; 4]', BU(1, '≤', 3)),
    ('Clip kontrolle-ungleichung F4', '|x − 3| ≤ 2, [1; 5]', BU(3, '≤', 2)),
    ('Clip kontrolle-ungleichung F5', '|x + 1| > 4', BU(-1, '>', 4)),
    ('Simulation 4', '|x − 1| ≤ 2.5, [−1.5; 3.5]', BU(1, '≤', 2.5)),
    ('Simulation 4', '|x + 2| > 3', BU(-2, '>', 3)),
    ('Aufgabe 4b', '|x + 3| < 5', BU(-3, '<', 5)),
    ('Aufgabe 4b', '|x − 1| ≥ 4', BU(1, '≥', 4)),
    ('Aufgabe 4d', '[5; 35], |x − 20| ≤ 15', I(5, 35)),
    ('Aufgabe 4f', '[−2; 6], |x − 2| ≤ 4', I(-2, 6)),
    ('Gesamttest G7', '|x + 2| < 6', BU(-2, '<', 6)),
    ('Gesamttest G7', '[24.6; 25.4], |m − 25| ≤ 0.4', I(24.6, 25.4)),
    ('Bewertungspaket G7 (Fehlerwert)', '|m − 25| ≤ 0.8', BU(25, '≤', 0.8)),
    (GT_BF, '|x + 1| ≥ 2', BU(-1, '≥', 2)),
    # ── Quadratische Ungleichungen (x − a)(x − b) rel 0
    (TS + ', Clip vorzeichentabelle, Festhalten 5', '(x + 2)(x − 1) > 0', V(-2, 1, '>')),
    (TS, '(x + 3)(x − 2) ≥ 0', V(-3, 2, '≥')),
    (TS, '(x − 1)(x + 3) < 0', V(-3, 1, '<')),
    ('Clip kontrolle-vorzeichentabelle', '(x − 1)(x + 4) < 0', V(-4, 1, '<')),
    ('Clip kontrolle-vorzeichentabelle F1', '(x − 2)(x + 4) < 0', V(-4, 2, '<')),
    ('Clip kontrolle-vorzeichentabelle F2', 'x² ≥ 9', V(-3, 3, '≥')),
    ('Clip kontrolle-vorzeichentabelle F5', '(x + 1)(x − 4) < 0', V(-1, 4, '<')),
    ('Clip kontrolle-vorzeichentabelle F5', '(x + 1)(x − 4) > 0', V(-1, 4, '>')),
    ('Simulation 5', '(x + 1)(x − 3) < 0', V(-1, 3, '<')),
    ('Simulation 5', 'x² ≥ 4x', V(0, 4, '≥')),
    ('Festhalten 5 (häufiger Fehler)', 'x² > 4', V(-2, 2, '>')),
    ('Aufgabe 5a', 'x² + 2x − 15 < 0', V(-5, 3, '<')),
    ('Aufgabe 5e', 'x² − 2x − 3 ≤ 0', V(-1, 3, '≤')),
    ('Aufgabe 5e', 'x² − 2x − 3 > 0', V(-1, 3, '>')),
    ('Gesamttest G8', 'x² − 3x − 10 ≥ 0', V(-2, 5, '≥')),
    # ── Vorzeichen eines Produkts aus drei Linearfaktoren
    (TS, '(x + 2)(x − 1)(x − 4)', Z((-2, 1), (1, 1), (4, 1))),
    ('Simulation 5', '(x + 3)(x + 1)(x − 2)', Z((-3, 1), (-1, 1), (2, 1))),
    ('Aufgabe 5b', '(x + 4)(x − 1)(x − 6)', Z((-4, 1), (1, 1), (6, 1))),
    ('Gesamttest G10', '(x + 3)(x − 1)(x − 4)', Z((-3, 1), (1, 1), (4, 1))),
    # ── Bruchungleichungen (x − z)/(x − n) rel 0
    ('Clip vorzeichentabelle', '(x + 1)/(x − 2) ≥ 0', VB(-1, 2, '≥')),
    ('Clip kontrolle-vorzeichentabelle F4', '(x − 1)/(x + 3) ≥ 0', VB(1, -3, '≥')),
    ('Simulation 5', '(x − 3)/(x + 2) ≤ 0', VB(3, -2, '≤')),
    ('Simulation 5, Festhalten 5', '(x + 3)/(x − 1) ≤ 2 → (5 − x)/(x − 1) ≤ 0', VB(5, 1, '≥')),
    ('Aufgabe 5d', '(x + 2)/(x − 3) ≥ 2 → (8 − x)/(x − 3) ≥ 0', VB(8, 3, '≤')),
    ('Aufgabe 5f', '3/(x − 4) < 1 → (7 − x)/(x − 4) < 0', VB(7, 4, '>')),
    ('Gesamttest G9', '(x + 5)/(x − 2) ≤ 0', VB(-5, 2, '≤')),
    # ── Themenseite seit der Prüfung vom 01.01.2027
    (TS, '|x| = 7, |x + 2| = 9, |x + 4| = 6', B(1, 0, 7)), (TS, '|x + 2| = 9', B(1, 2, 9)), (TS, '|x + 4| = 6', B(1, 4, 6)),
    (TS, '3|2x − 5| − 4 = 17 (Kern |2x − 5| = 7)', B(2, -5, 7)),
    (TS, '|x − 7| − 3 = 3x', F(1, -7, 3, 3)), (TS, '|x + 8| = 2x + 1', F(1, 8, 2, 1)),
    (TS, '(x − 1)(x + 2) = 4', P(-3, 2)), (TS, 'x³ = 2x² + 15x', P(-3, 0, 5)), (TS, '(x − 4)(x² + 1) = 0', P(4)),
    (TS, 'x² = 4x', P(0, 4)), (TS, '(2x + 3)(x² − 2x − 24) = 0', P(-4, -1.5, 6)), (TS, 'x³ + 4x² = 12x', P(-6, 0, 2)),
    (TS, 'x⁴ − 5x² − 36 = 0', P(-3, 3)),
    (TS, '4 < 2x + 2', U(0, 4, '<', 2, 2)), (TS, '7 − 4x ≥ −5', U(-4, 7, '≥', 0, -5)), (TS, '4 − 3x ≤ 19', U(-3, 4, '≤', 0, 19)),
    (TS, '|2x + 3| ≤ 5', BU(-1.5, '≤', 2.5)), (TS, '|x − 30| < 20', BU(30, '<', 20)),
    (TS, 'x² < 2 − x', V(-2, 1, '<')),
    (TS, '(x + 3)(x − 2)(x − 4) > 0', Z((-3, 1), (2, 1), (4, 1))), (TS, '(x − 4)²(x + 2) ≤ 0', Z((-2, 1), (4, 2))),
    (TS, '(x + 1)²(x − 4) < 0', Z((-1, 2), (4, 1))), (TS, 'x³ + 5x² > 6x', Z((-6, 1), (0, 1), (1, 1))),
    (TS, '(x − 5)/(x + 2) ≥ 0', VB(5, -2, '≥')), (TS, '4/(x + 1) < 2, umgeformt (x − 1)/(x + 1) > 0', VB(1, -1, '>')),
]

if __name__ == '__main__':
    schl = sorted(set(s for _, _, s in FEST))
    if '--liste' in sys.argv:
        for q, a, s in FEST:
            print('%-40s %-32s %s' % (q, a, s))
        sys.exit()
    js = open(HIER + 'seite.js').read()
    zeilen = []
    for i in range(0, len(schl), 6):
        zeilen.append('      ' + ', '.join("'%s'" % s for s in schl[i:i + 6]))
    neu = '/*FESTE:ANFANG*/\n    var FESTE = [\n' + ',\n'.join(zeilen) + '\n    ];\n    /*FESTE:ENDE*/'
    js2, n = re.subn(r'/\*FESTE:ANFANG\*/.*?/\*FESTE:ENDE\*/', lambda m: neu, js, flags=re.S)
    assert n == 1, 'Marken FESTE:ANFANG/ENDE fehlen in seite.js'
    if js2 != js:
        open(HIER + 'seite.js', 'w').write(js2)
    print('%d feste Aufgaben, %d Schlüssel in seite.js' % (len(FEST), len(schl)))
