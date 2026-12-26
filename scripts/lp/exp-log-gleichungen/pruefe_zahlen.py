"""Rechnet jede feste Zahl des Leitprogramms Exponential- und Logarithmusgleichungen unabhängig nach (25.12.2026).

  python3 scripts/lp/exp-log-gleichungen/pruefe_zahlen.py

Drei Arten von Einträgen:
  gl(name, links, rechts, loesungen, D=…)   Gleichung links(x) = rechts(x): Jede genannte Lösung wird eingesetzt (Probe),
                                            und im Suchbereich wird nach WEITEREN Lösungen gesucht (Vorzeichenwechsel auf
                                            einem feinen Raster, dann Bisektion) — die Lösungsmenge muss vollständig sein.
  wert(name, ausdruck, soll, stellen)       ein genannter Zahlenwert, auf die genannten Stellen gerundet.
  falsch(name, links, rechts, kandidat)     eine «typische falsche» Zahl: Sie darf die Gleichung NICHT lösen.
Die Listen folgen der Seite (Vortest, Umformer, Festhalten, Kapitelaufgaben), den Clips und dem Gesamttest samt
Bewertungspaket. Ausgabe: je Abschnitt die Zahl der Einträge; am Schluss «ALLE ZAHLEN BESTÄTIGT» oder die Abweichungen.
"""
from math import log, log10, isfinite, sqrt

FEHLER = []
ZAEHLER = {}
ABSCHNITT = ['']


def abschnitt(name):
    ABSCHNITT[0] = name
    ZAEHLER[name] = 0


def L(a, b):
    return log(b) / log(a)


def _f(links, rechts, x):
    try:
        v = links(x) - rechts(x)
        return v if isinstance(v, float) or isinstance(v, int) else None
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def wurzeln(links, rechts, a=-30.0, b=60.0, n=90000):
    """Alle Lösungen von links = rechts in [a, b]: Vorzeichenwechsel auf feinem Raster, dann Bisektion."""
    aus = []
    h = (b - a) / n
    xv, fv = None, None
    for i in range(n + 1):
        x = a + i * h + 1.234567e-7            # kleiner Versatz: Rasterpunkte treffen keine ganzzahligen Lösungen genau
        f = _f(links, rechts, x)
        if f is not None and fv is not None and f * fv < 0:
            lo, hi, flo = xv, x, fv
            for _ in range(80):
                m = (lo + hi) / 2
                fm = _f(links, rechts, m)
                if fm is None:
                    break
                if fm * flo <= 0:
                    hi = m
                else:
                    lo, flo = m, fm
            r = (lo + hi) / 2
            fr = _f(links, rechts, r)
            if fr is not None and abs(fr) < 1e-6:      # Polstellen (Sprung) fallen hier heraus
                aus.append(r)
        xv, fv = (x, f) if f is not None else (None, None)
    return aus


def gl(name, links, rechts, loesungen, bereich=(-30.0, 60.0), tol=6e-4):
    """loesungen: genannte Lösungen (exakt oder auf drei Dezimalen). Muss mit den numerisch gefundenen übereinstimmen."""
    ZAEHLER[ABSCHNITT[0]] += 1
    gefunden = wurzeln(links, rechts, *bereich)
    for s in loesungen:
        if not any(abs(s - g) < tol for g in gefunden):
            FEHLER.append('%s: genannte Lösung %s nicht gefunden (gefunden: %s)' % (name, s, [round(g, 4) for g in gefunden]))
    for g in gefunden:
        if not any(abs(s - g) < tol for s in loesungen):
            FEHLER.append('%s: weitere Lösung %.4f nicht genannt' % (name, g))


def wert(name, ist, soll, stellen=3):
    ZAEHLER[ABSCHNITT[0]] += 1
    if abs(round(ist, stellen) - soll) > 0.5 * 10 ** (-stellen - 3):
        FEHLER.append('%s: gerechnet %.6f, genannt %s' % (name, ist, soll))


def falsch(name, links, rechts, kandidat, tol=1e-3):
    ZAEHLER[ABSCHNITT[0]] += 1
    f = _f(links, rechts, kandidat)
    if f is not None and abs(f) < tol:
        FEHLER.append('%s: der «falsche» Wert %s löst die Gleichung doch' % (name, kandidat))


lg = log10
log2 = lambda x: L(2, x)
C0 = lambda c: (lambda x: c)

# ═══════════════════════════════════════════════ Vortest
abschnitt('Vortest')
wert('0a 3^5', 3 ** 5, 243, 0); wert('0a 2^-5', 2 ** -5, 1 / 32, 6); wert('0a 10^-4', 10 ** -4, 0.0001, 6); wert('0a 5^0.5', 5 ** 0.5, 2.236068, 6)
wert('0c log2(64)', L(2, 64), 6, 6); wert('0c lg(0.01)', lg(0.01), -2, 6); wert('0c log4(30)', L(4, 30), 2.453)
wert('0d lg4+lg25', lg(4) + lg(25), 2, 9); wert('0d log3(18)-log3(2)', L(3, 18) - L(3, 2), 2, 9)
gl('0e u²-7u-18', lambda u: u * u - 7 * u - 18, C0(0), [9, -2])
wert('0e 2^3+1', 2 ** 3 + 1, 9, 0)

# ═══════════════════════════════════════════════ Kapitel 1
abschnitt('Kapitel 1 (Umformer, Festhalten, Aufgaben, Clips)')
gl('U1/1', lambda x: 3 ** (x + 2), C0(81), [2])
gl('U1/2', lambda x: 8 ** x, C0(32), [5 / 3])
gl('U1/3', lambda x: 5 ** (x - 1), C0(-25), [])
gl('U1/4', lambda x: 2 ** (3 * x - 4), C0(1 / 16), [0])
gl('U1/5', lambda x: 9 ** (x + 1), lambda x: 3 ** (x + 5), [3])
gl('U1/6', lambda x: 10 ** (2 * x), C0(0.001), [-1.5])
gl('F1 4^x=8', lambda x: 4 ** x, C0(8), [1.5]); falsch('F1 x=2', lambda x: 4 ** x, C0(8), 2); wert('F1 4^2', 4 ** 2, 16, 0)
gl('F1 3^x=1/9', lambda x: 3 ** x, C0(1 / 9), [-2]); gl('F1 3^x=-9', lambda x: 3 ** x, C0(-9), [])
gl('F1 2^{x+3}=4^x', lambda x: 2 ** (x + 3), lambda x: 4 ** x, [3])
wert('U1/1 Umweg +2', 4 + 2, 6, 0); wert('U1/2 Umweg 3x-3', 5 - 3, 2, 0); wert('U1/4 Umweg -4', -4 - 4, -8, 0); wert('U1/6 Umweg -2', -3 - 2, -5, 0); wert('U1/3 (-5)^2', (-5) ** 2, 25, 0)
gl('1a(1)', lambda x: 4 ** (x - 1), C0(64), [4]); gl('1a(2)', lambda x: 10 ** (3 * x), C0(0.01), [-2 / 3]); gl('1a(3)', lambda x: 7 ** (2 * x + 6), C0(1), [-3])
gl('1b(1)', lambda x: 25 ** x, C0(125), [1.5]); gl('1b(2)', lambda x: 8 ** (x + 1), lambda x: 4 ** (x + 3), [3]); gl('1b(3)', lambda x: 0.5 ** x, C0(16), [-4])
wert('1b 8^4', 8 ** 4, 4096, 0); wert('1b 4^6', 4 ** 6, 4096, 0)
gl('1c(1)', lambda x: 6 ** (x + 2), C0(-36), []); gl('1c(2)', lambda x: 6 ** (x + 2), C0(1 / 36), [-4])
gl('1d', lambda x: 16 ** x, C0(64), [1.5]); falsch('1d x=4', lambda x: 16 ** x, C0(64), 4); wert('1d 16^4', 16 ** 4, 65536, 0)
gl('1e', lambda x: 3 ** (x + 4), lambda x: 27 ** x, [2]); wert('1e 3^6', 3 ** 6, 729, 0); wert('1e 27^2', 27 ** 2, 729, 0)
gl('1f 3^x=5', lambda x: 3 ** x, C0(5), [L(3, 5)]); gl('1f 3^x=-2', lambda x: 3 ** x, C0(-2), []); gl('1f 3^x=0', lambda x: 3 ** x, C0(0), [])
gl('Clip1 2^x=64', lambda x: 2 ** x, C0(64), [6]); gl('Clip1 5^{2x-1}=125', lambda x: 5 ** (2 * x - 1), C0(125), [2])
gl('K1/1 9^x=27', lambda x: 9 ** x, C0(27), [1.5]); falsch('K1/1 x=3', lambda x: 9 ** x, C0(27), 3); falsch('K1/1 x=2/3', lambda x: 9 ** x, C0(27), 2 / 3); wert('K1/1 9^3', 9 ** 3, 729, 0)
gl('K1/2 5^x=-125', lambda x: 5 ** x, C0(-125), []); wert('K1/2 5^-3', 5 ** -3, 1 / 125, 9)
gl('K1/3', lambda x: 2 ** (x + 1), lambda x: 2 ** (3 * x - 5), [3]); falsch('K1/3 x=-2', lambda x: 2 ** (x + 1), lambda x: 2 ** (3 * x - 5), -2)
gl('K1/4 8^x=2', lambda x: 8 ** x, C0(2), [1 / 3]); falsch('K1/4 x=1/4', lambda x: 8 ** x, C0(2), 0.25); wert('K1/4 8^3', 8 ** 3, 512, 0)

# ═══════════════════════════════════════════════ Kapitel 2
abschnitt('Kapitel 2')
gl('U2/1', lambda x: 2 ** x, C0(11), [3.459]); wert('U2/1', L(2, 11), 3.459)
gl('U2/2', lambda x: 4 * 3 ** x, C0(100), [2.930]); wert('U2/2 log3(25)', L(3, 25), 2.930)
gl('U2/3', lambda x: 5 ** (2 * x - 1), C0(40), [1.646]); wert('U2/3', (L(5, 40) + 1) / 2, 1.646)
wert('U2/3 Diagnose log5(40)', L(5, 40), 2.292); wert('U2/3 Diagnose ohne Klammer', L(5, 40) + 1 / 2, 2.792); wert('U2/3 Diagnose erst geteilt', L(5, 40) / 2 + 1, 2.146)
wert('U2/1 Diagnose vertauscht', lg(2) / lg(11), 0.289); wert('U2/1 Diagnose lg(11/2)', lg(11 / 2), 0.740); wert('U2/2 Diagnose vertauscht', lg(3) / lg(25), 0.341)
wert('F2 7^{3x+2}=50', L(7, 50), 2.010)
gl('U2/4', lambda x: 10 ** x + 7, C0(3), [])
gl('U2/5', lambda x: 3 ** x, lambda x: 2 ** (x + 2), [3.419]); wert('U2/5', 2 * lg(2) / (lg(3) - lg(2)), 3.419); wert('U2/5 (3/2)^x=4', L(1.5, 4), 3.419)
wert('U2/5 Diagnose Nenner ohne Klammer', 2 * lg(2) / lg(3) - lg(2), 0.961); wert('U2/5 Diagnose vertauscht', L(4, 1.5), 0.292)
gl('U2/6', lambda x: 6 * 0.5 ** x, C0(0.75), [3])
gl('F2 3^x=20', lambda x: 3 ** x, C0(20), [2.727]); wert('F2 log3(20)', L(3, 20), 2.727)
gl('F2 5·2^x=60', lambda x: 5 * 2 ** x, C0(60), [3.585]); wert('F2 log2(12)', L(2, 12), 3.585); falsch('F2 lg(60)', lambda x: 5 * 2 ** x, C0(60), lg(60))
gl('F2 2^{x+1}=3^x', lambda x: 2 ** (x + 1), lambda x: 3 ** x, [1.710]); wert('F2', lg(2) / (lg(3) - lg(2)), 1.710)
wert('F2 5·4', 5 * 2 ** 2, 20, 0); wert('F2 10^2', 10 ** 2, 100, 0)
gl('2a(1)', lambda x: 7 ** x, C0(50), [2.010]); wert('2a(1)', L(7, 50), 2.010)
gl('2a(2)', lambda x: 2 * 5 ** x, C0(9), [0.935]); wert('2a(2)', L(5, 4.5), 0.935)
gl('2a(3)', lambda x: 10 ** x, C0(250), [2.398]); wert('2a(3)', lg(250), 2.398)
gl('2b', lambda x: 3 ** (2 * x + 1), C0(100), [1.596]); wert('2b log3(100)', L(3, 100), 4.192); wert('2b', (L(3, 100) - 1) / 2, 1.596)
gl('2c', lambda x: 5 ** x, lambda x: 2 ** (x + 3), [2.269]); wert('2c', 3 * lg(2) / (lg(5) - lg(2)), 2.269)
wert('2c Probe links', 5 ** 2.269, 38.5, 1); wert('2c Probe rechts', 2 ** 5.269, 38.6, 1)
gl('2d', lambda x: 3 * 2 ** x, C0(21), [2.807]); wert('2d log2(7)', L(2, 7), 2.807); wert('2d log6(21)', L(6, 21), 1.699)
wert('2d 2^1.699', 2 ** 1.699, 3.25, 2); wert('2d Probe', 3 * 2 ** 1.699, 9.74, 2)
gl('2e', lambda x: 3 ** x, C0(50), [3.561]); wert('2e 3^3', 27, 27, 0); wert('2e 3^4', 81, 81, 0)
wert('Clip2 log5(30) zwischen 2 und 3', int(L(5, 30)), 2, 0)
gl('K2/2 4·7^x=80', lambda x: 4 * 7 ** x, C0(80), [1.540]); wert('K2/2', L(7, 20), 1.540)
gl('K2/3 2^x=50', lambda x: 2 ** x, C0(50), [5.644]); wert('K2/3', L(2, 50), 5.644)
gl('K2/4', lambda x: 2 ** x, lambda x: 3 ** (x - 1), [2.710]); wert('K2/4', lg(3) / (lg(3) - lg(2)), 2.710)

# ═══════════════════════════════════════════════ Kapitel 3
abschnitt('Kapitel 3')
gl('U3/1', lambda x: 3 ** (x + 2) - 3 ** x, C0(72), [2])
gl('U3/2', lambda x: 9 ** x - 12 * 3 ** x + 27, C0(0), [1, 2])
gl('U3/3', lambda x: 4 ** x + 2 ** x - 20, C0(0), [2])
gl('U3/4', lambda x: 25 ** x - 6 * 5 ** x + 5, C0(0), [0, 1])
gl('U3/5', lambda x: 2 ** (x + 1) + 2 ** (x - 1), C0(20), [3])
gl('U3/6', lambda x: 3 ** x - 6, lambda x: 27 * 3 ** (-x), [2])
gl('F3 ausklammern', lambda x: 2 ** (x + 3) + 2 ** x, C0(45), [2.322]); wert('F3 log2(5)', L(2, 5), 2.322)
wert('Clip3 gliedweise', (L(2, 45) - 3) / 2, 1.246); wert('Clip3 Probe', 2 ** (1.246 + 3) + 2 ** 1.246, 21.3, 1)
gl('F3 substituieren', lambda x: 4 ** x - 2 * 2 ** x - 8, C0(0), [2]); gl('F3 u', lambda u: u * u - 2 * u - 8, C0(0), [4, -2])
gl('3a', lambda x: 2 ** (x + 4) - 2 ** x, C0(120), [3])
gl('3b', lambda x: 4 ** x - 12 * 2 ** x + 32, C0(0), [2, 3]); gl('3b u', lambda u: u * u - 12 * u + 32, C0(0), [4, 8])
gl('3c', lambda x: 25 ** x - 4 * 5 ** x - 5, C0(0), [1]); gl('3c u', lambda u: u * u - 4 * u - 5, C0(0), [5, -1])
gl('3d', lambda x: 4 ** x - 3 * 2 ** x - 4, C0(0), [2]); gl('3d u', lambda u: u * u - 3 * u - 4, C0(0), [4, -1])
gl('3e', lambda x: 7 ** (x + 1) + 7 ** x, C0(20), [0.471]); wert('3e', L(7, 2.5), 0.471)
wert('3e Probe a', 7 ** 1.471, 17.5, 1); wert('3e Probe b', 7 ** 0.471, 2.5, 1)
gl('K3/3', lambda x: 5 ** (x + 1) + 5 ** x, C0(150), [2])
wert('K3/1 9^2', 9 ** 2, 81, 0)

# ═══════════════════════════════════════════════ Kapitel 4
abschnitt('Kapitel 4')
gl('U4/1', lambda x: L(5, 2 * x + 1), C0(2), [12])
gl('U4/2', lambda x: lg(x) + lg(x - 15), C0(2), [20]); gl('U4/2 Kandidaten', lambda x: x * x - 15 * x, C0(100), [20, -5])
gl('U4/3', lambda x: log2(x + 3) - log2(x), C0(2), [1])
gl('U4/4', lambda x: lg(x - 4), lambda x: lg(10 - x), [7])
gl('U4/5', lambda x: lg(2 * x - 9), lambda x: lg(x - 6), []); gl('U4/5 Kandidat', lambda x: 2 * x - 9, lambda x: x - 6, [3])
gl('U4/6', lambda x: lg(x * x), C0(4), [-100, 100], bereich=(-150.0, 150.0))
gl('F4', lambda x: log2(x) + log2(x - 6), C0(4), [8]); gl('F4 Kandidaten', lambda x: x * x - 6 * x, C0(16), [8, -2])
gl('F4 log3(x)=-2', lambda x: L(3, x), C0(-2), [1 / 9])
gl('Clip4 log2(x-1)=3', lambda x: log2(x - 1), C0(3), [9])
gl('4a(1)', lambda x: L(4, 3 * x - 5), C0(2), [7]); gl('4a(2)', lambda x: lg(x), C0(-3), [0.001], bereich=(-1.0, 5.0), tol=1e-6); gl('4a(3)', lambda x: L(3, x + 1), C0(0), [0])
gl('4b', lambda x: L(6, x) + L(6, x - 5), C0(2), [9]); gl('4b Kandidaten', lambda x: x * x - 5 * x - 36, C0(0), [9, -4])
gl('4c', lambda x: lg(3 * x + 2) - lg(x - 1), C0(1), [12 / 7]); wert('4c 12/7', 12 / 7, 1.714)
gl('4d', lambda x: L(3, x) + L(3, x + 6), C0(3), [3]); gl('4d Kandidaten', lambda x: x * x + 6 * x, C0(27), [3, -9])
gl('4e', lambda x: lg(x - 5), lambda x: lg(1 - x), []); gl('4e Kandidat', lambda x: x - 5, lambda x: 1 - x, [3])
gl('4f', lambda x: log2(x * x), C0(6), [-8, 8]); gl('4f 2·log2(x)=6', lambda x: 2 * log2(x), C0(6), [8])
gl('F4 lg(x^2)=2', lambda x: lg(x * x), C0(2), [-10, 10]); gl('F4 lg(x-7)=lg(2x-10) Kandidat', lambda x: x - 7, lambda x: 2 * x - 10, [3]); wert('F4 Argument', 3 - 7, -4, 0); wert('F4 Argument', 2 * 3 - 10, -4, 0)
gl('F4 lg(x-7)=lg(2x-10)', lambda x: lg(x - 7), lambda x: lg(2 * x - 10), [])
wert('4g lg(20·5)', lg(20 * 5), 2, 9); wert('4g lg((-5)·(-20))', lg((-5) * (-20)), 2, 9)
gl('K4/3', lambda x: lg(x) + lg(x - 5), C0(lg(6)), [6]); gl('K4/3 Kandidaten', lambda x: x * x - 5 * x, C0(6), [6, -1])
wert('K4/4 Probe lg5+lg2', lg(5) + lg(2), 1, 9)

# ═══════════════════════════════════════════════ Kapitel 5
abschnitt('Kapitel 5')
gl('U5/1', lambda x: 2 ** (x + 5), lambda x: 8 ** (x - 1), [4])
gl('U5/2', lambda x: 6 ** x, C0(15), [1.511]); wert('U5/2', L(6, 15), 1.511); wert('U5/2 Diagnose', L(15, 6), 0.662); wert('U5/5 Diagnose', L(3, 5), 1.465)
gl('U5/3', lambda x: 16 ** x - 5 * 4 ** x + 4, C0(0), [0, 1])
gl('U5/4', lambda x: lg(x + 1) + lg(x - 2), C0(1), [4]); gl('U5/4 Kandidaten', lambda x: (x + 1) * (x - 2), C0(10), [4, -3])
gl('U5/5', lambda x: 5 ** (x + 1) - 5 ** x, C0(12), [0.683]); wert('U5/5 log5(3)', L(5, 3), 0.683)
wert('U5/6 Wald n', L(1.03, 1.25), 7.55, 2); wert('U5/6 nach 7', 12000 * 1.03 ** 7, 14758.49, 2); wert('U5/6 nach 8', 12000 * 1.03 ** 8, 15201.24, 2)
gl('F5 27^x=9^{x+1}', lambda x: 27 ** x, lambda x: 9 ** (x + 1), [2])
gl('F5/Clip5 8^x=4^{x+1}', lambda x: 8 ** x, lambda x: 4 ** (x + 1), [2])
gl('Clip5 5^x=12', lambda x: 5 ** x, C0(12), [1.544]); wert('Clip5 log5(12)', L(5, 12), 1.544)
gl('Clip5 4^x-6·2^x+8', lambda x: 4 ** x - 6 * 2 ** x + 8, C0(0), [1, 2])
wert('F5 Kapital n', lg(1.25) / lg(1.025), 9.04, 2); wert('F5 nach 9', 4000 * 1.025 ** 9, 4995.45, 2); wert('F5 nach 10', 4000 * 1.025 ** 10, 5120.34, 2)
wert('F5 fehlen', 5000 - 4000 * 1.025 ** 9, 4.55, 2)
f5 = lambda x: 2 ** x - x - 3
for x_, s_ in ((2, -1), (3, 2), (2.4, -0.122), (2.5, 0.157), (2.44, -0.014), (2.45, 0.014), (-3, 0.125), (-2, -0.75)):
    wert('F5 f(%s)' % x_, f5(x_), s_)
gl('F5 2^x=x+3', lambda x: 2 ** x, lambda x: x + 3, [2.4449, -2.8625], tol=1e-3)
gl('5a(1)', lambda x: 49 ** x, lambda x: 7 ** (x + 3), [3]); gl('5a(2)', lambda x: 2 ** x, C0(0.3), [-1.737]); wert('5a(2)', L(2, 0.3), -1.737)
gl('5a(3)', lambda x: L(5, x - 4), C0(1), [9]); gl('5a(4)', lambda x: 4 ** x - 9 * 2 ** x + 8, C0(0), [0, 3])
wert('5b', lg(0.25) / lg(0.85), 8.53, 2); wert('5b eine Dezimale', lg(0.25) / lg(0.85), 8.5, 1)
wert('5c n', lg(1.2) / lg(1.015), 12.25, 2); wert('5c nach 12', 2500 * 1.015 ** 12, 2989.05, 2); wert('5c nach 13', 2500 * 1.015 ** 13, 3033.88, 2)
gl('5d', lambda x: 2 ** x + 2 ** (x + 1), C0(24), [3]); falsch('5d falsch', lambda x: 2 ** x + 2 ** (x + 1), C0(24), (L(2, 24) - 1) / 2)
g5 = lambda x: 3 ** x - x - 4
for x_, s_ in ((1, -2), (2, 3), (1.5, -0.304), (1.6, 0.200), (1.56, -0.010), (1.57, 0.042), (1.565, 0.016)):
    wert('5e f(%s)' % x_, g5(x_), s_)
gl('5e', lambda x: 3 ** x, lambda x: x + 4, [1.5619, -3.9875], tol=1e-3)
gl('K5/1', lambda x: 25 ** x - 7 * 5 ** x + 10, C0(0), [0.431, 1]); wert('K5/1 log5(2)', L(5, 2), 0.431)
gl('K5/2', lambda x: 7 ** x, C0(3), [0.565]); wert('K5/2', L(7, 3), 0.565)
wert('K5/4 n', lg(2) / lg(1.05), 14.2, 1); wert('K5/4 1.05^14', 1.05 ** 14, 1.98, 2); wert('K5/4 1.05^15', 1.05 ** 15, 2.08, 2)
assert round(lg(2) / lg(1.05)) == 14 and 1.05 ** 14 < 2 < 1.05 ** 15      # gewöhnliches Runden gäbe die falsche Antwort

# ═══════════════════════════════════════════════ Gesamttest und Bewertungspaket
abschnitt('Gesamttest')
gl('G1a', lambda x: 9 ** (2 * x - 1), C0(27), [1.25])
for k_ in (1, 2, 5 / 6):
    falsch('G1a %s' % k_, lambda x: 9 ** (2 * x - 1), C0(27), k_)
wert('G1b', 4 ** -0.5, 0.5, 9); gl('G1b', lambda x: 4 ** x, C0(0.5), [-0.5]); wert('G1b Fehler 4^-2', 4 ** -2, 1 / 16, 9)
gl('G2a', lambda x: 2 * 7 ** x, C0(30), [L(7, 15)]); wert('G2a Näherung', L(7, 15), 1.392); falsch('G2a log14(30)', lambda x: 2 * 7 ** x, C0(30), L(14, 30)); falsch('G2a log15(7)', lambda x: 2 * 7 ** x, C0(30), L(15, 7))
wert('G2a gleichwertig', (lg(30) - lg(2)) / lg(7), round(L(7, 15), 6), 6)
gl('G2b', lambda x: 6 ** (x - 2), C0(11), [2 + L(6, 11)]); wert('G2b log6(396)', L(6, 396), round(2 + L(6, 11), 6), 6)
falsch('G2b -2', lambda x: 6 ** (x - 2), C0(11), L(6, 11) - 2); falsch('G2b log6(13)', lambda x: 6 ** (x - 2), C0(11), L(6, 13)); falsch('G2b log6(9)', lambda x: 6 ** (x - 2), C0(11), L(6, 9))
gl('G3', lambda x: 5 ** (2 * x) - 30 * 5 ** x + 125, C0(0), [1, 2]); gl('G3 u', lambda u: u * u - 30 * u + 125, C0(0), [5, 25], bereich=(-30.0, 60.0))
wert('G3 Fehler 2u-30u+125=0', 125 / 28, 4.464); falsch('G3 x=5', lambda x: 5 ** (2 * x) - 30 * 5 ** x + 125, C0(0), 5)
wert('G4a c', 5 ** 4 - 5 ** 2, 600, 0); gl('G4b', lambda x: 5 ** (x + 2) - 5 ** x, C0(600), [2]); wert('G4 600/24', 600 / 24, 25, 0)
gl('G5', lambda x: lg(x) + lg(x - 9), C0(1), [10]); gl('G5 Kandidaten', lambda x: x * x - 9 * x - 10, C0(0), [10, -1])
gl('G5 Fehler lg(2x-9)=1', lambda x: lg(2 * x - 9), C0(1), [9.5])
gl('G6a Gegenbeispiel lg(x+11)=1', lambda x: lg(x + 11), C0(1), [-1]); gl('G6a Gegenbeispiel lg(x^2)=2', lambda x: lg(x * x), C0(2), [-10, 10])
gl('G6a Gegenbeispiel log2(-x)=3', lambda x: log2(-x), C0(3), [-8]); gl('G6a lg(x)=-2', lambda x: lg(x), C0(-2), [0.01], bereich=(-1.0, 5.0), tol=1e-6)
wert('G6b x=-1', (-1) * (-1 - 4), 5, 0); wert('G6b x=2', 2 * (2 - 4), -4, 0)
gl('G7a', lambda x: 3 ** x, C0(-27), []); wert('G7a 27·3^-3', 27 * 3 ** -3, 1, 9)
gl('G7b', lambda x: log2(x), C0(5), [32]); falsch('G7b x=10', lambda x: log2(x), C0(5), 10); falsch('G7b x=25', lambda x: log2(x), C0(5), 25)
gl('G8 4^x=8', lambda x: 4 ** x, C0(8), [1.5]); gl('G8 5^x=3^x', lambda x: 5 ** x, lambda x: 3 ** x, [0]); gl('G8 2^{x+1}+2^x=12', lambda x: 2 ** (x + 1) + 2 ** x, C0(12), [2])
gl('G8 2^x+2^-x=2.5', lambda x: 2 ** x + 2 ** -x, C0(2.5), [-1, 1]); gl('G8 9^x=27', lambda x: 9 ** x, C0(27), [1.5])
gl('G8 Beispiel a', lambda x: 4 ** x, lambda x: 8 ** (x - 1), [3]); gl('G8 Beispiel c', lambda x: 9 ** x - 6 * 3 ** x + 5, C0(0), [0, L(3, 5)])
for x_, l_, r_ in ((1, 5, 9), (2, 25, 27), (3, 125, 81)):
    wert('G9a links %d' % x_, 5 ** x_, l_, 0); wert('G9a rechts %d' % x_, 3 ** (x_ + 1), r_, 0)
gl('G9', lambda x: 5 ** x, lambda x: 3 ** (x + 1), [2.151]); wert('G9', lg(3) / (lg(5) - lg(3)), 2.151)
wert('G9 Fehler Klammer', lg(3) / (lg(5) - 1), -1.585); wert('G9 Fehler', lg(3) / lg(5), 0.683); wert('G9 Fehler Nenner ohne Klammer', lg(3) / lg(5) - lg(3), 0.205)
wert('G10 n', lg(7 / 6) / lg(1.02), 7.78, 2); wert('G10 nach 7', 6000 * 1.02 ** 7, 6892.11, 2); wert('G10 nach 8', 6000 * 1.02 ** 8, 7029.96, 2)
wert('G10 Fehler vertauscht', lg(1.02) / lg(7 / 6), 0.13, 2); wert('G10 einfacher Zins', 1000 / 120, 8.33, 2); wert('G10 nach 1', 6000 * 1.02, 6120, 0); wert('G10 Fehler 2^n', L(2, 7 / 6), 0.22, 2); wert('G10 Fehler 0.02^n', L(0.02, 7 / 6), -0.04, 2)

for k, v in ZAEHLER.items():
    print('%-55s %3d Einträge' % (k, v))
print('Summe: %d Einträge' % sum(ZAEHLER.values()))
if FEHLER:
    print('\n%d ABWEICHUNG(EN):' % len(FEHLER))
    for z in FEHLER:
        print('  ', z)
    raise SystemExit(1)
print('\nALLE ZAHLEN BESTÄTIGT')
