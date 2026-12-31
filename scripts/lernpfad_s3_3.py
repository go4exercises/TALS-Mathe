r"""Lernpfad 3.3 Polynomfunktionen (Schwerpunktfach): Linearfaktoren und Nullstellen, Verlauf des Graphen, Extremstellen, Modelle.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Transformationen und Extremwertaufgaben allgemein gehören zu 3.1, Potenzfunktionen zu 3.2, das Lösungsverfahren für
Polynomgleichungen und Ungleichungen zu 2.2, Körper mit Volumenformeln zu 4.2. Extremstellen ohne Ableitung: mit der Tabellenfunktion.

HILFEN    rechnen mit den Koeffizienten, die koeff(f) aus Funktionswerten bestimmt, also ohne den Term zu lesen: nst(f) Nullstellen
          mit Vielfachheit, anz(f) ihre Anzahl (Sturmsche Kette), enden(f), symm(f), nv(f) und steckbrief(f) als fertiger Satz.
          hoch, tief suchen Stelle und Wert des Extremums auf einem Raster, unabhängig vom Lösungsweg.
"""
import functools
import re
from fractions import Fraction

import numpy as np

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, figur, name, schrift, strecke, tabelle, tafel, vieleck
from lernpfad_bild import graph as graph_roh

SEITE = dict(datei='lernpfade/polynomfunktionen.html', nr='3.3', titel='Polynomfunktionen', matrix='s3', nav='s3-3',
             lead='§A Aufgaben mit §T Teilaufgaben, von den Nullstellen in der Produktform bis zu Modellen mit Polynomfunktionen. Zu jeder '
                  'Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Quadratische Terme zerlegen und quadratische Gleichungen lösen, zum Beispiel \(x^2 - 2x - 8 = (x - 4)(x + 2)\), Gleichungssysteme mit zwei und drei Unbekannten lösen und '
                       r'Potenzfunktionen wie \(y = x^3\) und \(y = x^4\) skizzieren.',
             vorlink=[('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html'),
                      ('Themenseite Lineare Gleichungssysteme', 'grundlagen/g2-3-lineare-gleichungssysteme.html'),
                      ('Themenseite Potenzfunktionen', 'schwerpunkt/s3-2a-potenzfunktionen.html')],
             kurz=['Linearfaktoren und Nullstellen', 'Verlauf des Graphen', 'Nullstellen und Extremwerte'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, was gefragt ist, und prüfe, welche Werte zur Sache passen.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[85, 58, 76], vertiefung=[30, 8, 10], zusatz=[10, 0, 12], anwendung=65)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.3-1'): 40, ('kern', '3.3-2'): 26, ('kern', '3.3-3'): 22,
          ('vertiefung', '3.3-1'): 9, ('vertiefung', '3.3-2'): 3, ('vertiefung', '3.3-3'): 2,
          ('zusatz', '3.3-1'): 2, ('zusatz', '3.3-3'): 2, ('anwendung', ''): 15}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/polynomfunktionen.html#thema={n}') for n in range(1, 12)}


def t(text, resultat, loesung, pruefung, werte=None, f=None, g=None, x=None, **mehr):
    """Teilaufgabe; f und g sind Terme in x, x die Zahlen, die im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g)) if s})
    if x is not None:
        w['x'] = ['x'] + [str(z) for z in x]
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def koeff(f, n=9):
    """Koeffizienten von f, höchste Potenz zuerst, aus n + 1 Funktionswerten (Differenzenschema mit Brüchen)."""
    xs = [Fraction(k) for k in range(n + 1)]
    d = [Fraction(f(z)).limit_denominator(10 ** 6) for z in xs]
    for i in range(1, n + 1):
        for k in range(n, i - 1, -1):
            d[k] = (d[k] - d[k - 1]) / i
    p = [d[n]]
    for k in range(n - 1, -1, -1):
        p = [a - xs[k] * b for a, b in zip(p + [0], [0] + p)]
        p[-1] += d[k]
    while len(p) > 1 and p[0] == 0:
        p = p[1:]
    return p


def rest(a, b):
    a = list(a)
    while len(a) >= len(b) and any(a):
        q = a[0] / b[0]
        a = [u - q * v for u, v in zip(a, list(b) + [0] * (len(a) - len(b)))][1:]
    while a and a[0] == 0:
        a = a[1:]
    return a


ableitung = lambda p: [c * (len(p) - 1 - i) for i, c in enumerate(p[:-1])]


def anz(f):
    """Anzahl verschiedener reeller Nullstellen, exakt mit der Sturmschen Kette."""
    p = koeff(f)
    kette = [p, ableitung(p)]
    while len(kette[-1]) > 1 and (r := rest(kette[-2], kette[-1])):
        kette.append([-c for c in r])
    wechsel = lambda zeichen: sum(a * b < 0 for a, b in zip(zeichen, zeichen[1:]))
    kette = [q for q in kette if q]
    return wechsel([q[0] * (-1) ** (len(q) - 1) for q in kette]) - wechsel([q[0] for q in kette])


def nst(f):
    """Reelle Nullstellen mit Vielfachheit: einfache Nullstellen von p : ggT(p, p'), dann zählen, wie viele Ableitungen verschwinden."""
    p = koeff(f)
    a, b = p, ableitung(p)
    while b:
        a, b = b, rest(a, b)
    q, r = [], list(p)
    while len(r) >= len(a):
        q.append(r[0] / a[0])
        r = [u - q[-1] * v for u, v in zip(r, list(a) + [0] * (len(r) - len(a)))][1:]
    aus = []
    for z in sorted(w.real for w in np.roots([float(c) for c in q]) if abs(w.imag) < 1e-9):
        m, d = 0, p
        while abs(np.polyval([float(c) for c in d], z)) < 1e-6:
            m, d = m + 1, ableitung(d)
        aus.append((round(z, 9) + 0.0, m))
    return aus


ns = lambda f: [z for z, _ in nst(f)]
grad = lambda f: len(koeff(f)) - 1
leit = lambda f: float(koeff(f)[0])
WORT = ['', 'einfach', 'doppelt', 'dreifach', 'vierfach']
nv = lambda f: ', '.join(rf'\({z:g}\) ({WORT[m]})' for z, m in nst(f))
steckbrief = lambda f: rf'{nv(f)}. Grad \({grad(f)}\), Leitkoeffizient {"positiv" if leit(f) > 0 else "negativ"}'
enden = lambda f: f'links {"unten" if leit(f) * (-1) ** grad(f) < 0 else "oben"}, rechts {"oben" if leit(f) > 0 else "unten"}'


def symm(f):
    p = koeff(f)[::-1]
    g, u = any(p[0::2]), any(p[1::2])
    return 'weder noch' if g and u else 'achsensymmetrisch zur y-Achse' if g else 'punktsymmetrisch zum Ursprung'


def tief(f, von, bis, stelle=False, n=600):
    """Kleinster Wert auf einem Raster, das um die beste Stelle herum feiner wird (stelle=True: diese Stelle)."""
    a, b = von, bis
    for _ in range(4):
        x = min((a + (b - a) * i / n for i in range(n + 1)), key=f)
        a, b = max(von, x - 2 * (b - a) / n), min(bis, x + 2 * (b - a) / n)
    return round(x, 3) if stelle else f(x)


def hoch(f, von, bis, stelle=False):
    x = tief(lambda z: -f(z), von, bis, stelle)
    return x if stelle else -x


# Anzahl Nullstellen mit einer offenen Zahl: x(x² − 6x + k) in v3, Höhe p im Graphen von k21
wie_viele = functools.lru_cache(maxsize=None)(lambda k: anz(lambda x: x * (x * x - 6 * x + Fraction(k).limit_denominator(10 ** 5))))
treffer = functools.lru_cache(maxsize=None)(lambda p: anz(lambda x: -x ** 3 + 6 * x ** 2 - 9 * x + 3 - Fraction(p).limit_denominator(10 ** 5)))
wie = lambda *faelle: 'immer' if all(faelle) else 'manchmal' if any(faelle) else 'nie'

FORM = {'Bild A': lambda x: (x + 2) ** 2 * (x - 3) / 6, 'Bild B': lambda x: (x + 2) * (x - 3) ** 2 / 6, 'Bild C': lambda x: -(x + 2) * (x - 3) ** 2 / 6,
        'Bild D': lambda x: (x + 2) ** 2 * (x - 3) ** 2 / 12, 'Bild E': lambda x: (x + 2) ** 3 * (x - 3) / 20, 'Bild F': lambda x: -(x + 2) * (x - 3) ** 3 / 20}
GRUNDFORM = {'Bild A': lambda x: x ** 3 - 3 * x + 1, 'Bild B': lambda x: 1 + 3 * x - x ** 3, 'Bild C': lambda x: x ** 4 - 3 * x ** 2 + 1,
             'Bild D': lambda x: 3 * x ** 2 - x ** 4 + 1, 'Bild E': lambda x: x ** 3 - 3 * x - 1, 'Bild F': lambda x: 3 * x ** 2 - x ** 4 - 1}


def bild_zu(tafel_, f):
    treffer = [n for n, g in tafel_.items() if koeff(g) == koeff(f)]
    return treffer[0] if len(treffer) == 1 else f'{len(treffer)} Bilder passen'


HILFEN = dict(koeff=koeff, anz=anz, nst=nst, ns=ns, grad=grad, leit=leit, nv=nv, steckbrief=steckbrief, enden=enden, symm=symm, tief=tief,
              hoch=hoch, wie=wie, wie_viele=wie_viele, treffer=treffer, FORM=FORM, GRUNDFORM=GRUNDFORM, bild_zu=bild_zu)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def graph(*args, sparsam=False, **rest_):
    """Wie graph_frei aus lernpfad_bild, aber Zahlen der x-Achse dürfen auch schräg ausweichen: An einer steilen Nullstelle liegt die
    Kurve sonst oben und unten auf der Zahl. Dabei darf keine Zahl an eine andere stossen. sparsam=True (kleine Bilder): Eine Zahl der
    y-Achse, die links und rechts auf der Kurve läge, fällt weg."""
    svg = graph_roh(*args, **rest_)
    ecken = [[(float(a), float(b)) for a, b in re.findall(r'(-?[\d.]+) (-?[\d.]+)', d)] for d in re.findall(r'<path d="(M[^"]*)"[^>]*stroke-linejoin', svg)]
    kurve = [(a + (c - a) * i / 4, b + (d - b) * i / 4) for zug in ecken for (a, b), (c, d) in zip(zug, zug[1:]) if abs(c - a) < 60 for i in range(5)]
    kurve += [(float(a) + 3 * i, float(b) + 3 * k) for a, b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg) for i in (-1, 0, 1) for k in (-1, 0, 1)]
    zahlen = list(re.finditer(r'<text x="(?P<x>[\d.]+)" y="(?P<y>[\d.]+)"[^>]*>(?P<zahl>−?[\d.]+)</text>', svg))
    ende = lambda m: 'text-anchor="end"' in m[0]

    def feld(m, dx=0, dy=0):
        lang = 6.5 * len(m['zahl'])
        return float(m['x']) + dx - lang / (1 if ende(m) else 2), float(m['y']) + dy, lang
    felder = [feld(m) for m in zahlen]

    def kosten(i, dx, dy):
        x, y, lang = feld(zahlen[i], dx, dy)
        rand = 4 if sparsam and not ende(zahlen[i]) else 1.5
        andere = any(x - 6 < a + l and a < x + lang + 6 and abs(b - y) < 11 for k, (a, b, l) in enumerate(felder) if k != i)
        return sum(x - rand < a < x + lang + rand and y - 10 < b < y + 1 for a, b in kurve) + (40 if ende(zahlen[i]) else 1000) * andere
    wege = {}
    for i, m in enumerate(zahlen):
        breit = felder[i][2]
        wege[i] = min([(0, 0), (breit + 10, 0)] if ende(m) else [(0, 0), (0, -20), (7, -20), (-7, -20), (5, 0), (-5, 0), (9, 0), (-9, 0), (10, -20), (-10, -20)], key=lambda d: kosten(i, *d))
        felder[i] = feld(m, *wege[i])
        if sparsam and ende(m) and kosten(i, *wege[i]) > 1:
            wege[i] = None
    for weg, m in zip(reversed(wege.values()), reversed(zahlen)):
        dx, dy = weg or (0, 0)
        neu = '' if weg is None else m[0].replace(f'x="{m["x"]}"', f'x="{float(m["x"]) + dx:g}"', 1).replace(f' y="{m["y"]}"', f' y="{float(m["y"]) + dy:g}"', 1)
        svg = svg[:m.start()] + neu + svg[m.end():]
    return svg


def klein(alt, f, fenster=(-3, 4, -4, 4), einheit=(14, 13)):
    return re.sub(r'max-width:[\d.]+px', 'max-width:180px', graph(alt, fenster, [dict(f=f, farbe=BLAU)], einheit=einheit, text=(2, 2), sparsam=True))


def skizze(alt, fenster, f, punkte=(), **rest_):
    return graph(alt, fenster, [dict(f=f, farbe=GRUEN)] if callable(f) else f, punkte, **rest_)


BILD_FORM = tafel([(n, klein(alt, FORM[n], (-4, 5, -4, 4), (12, 13))) for n, alt in (
    ('Bild A', 'Kurve von links unten: berührt die x-Achse bei −2 von unten, schneidet sie bei 3 und läuft nach rechts oben.'),
    ('Bild B', 'Kurve von links unten: schneidet die x-Achse bei −2, berührt sie bei 3 von oben und läuft nach rechts oben.'),
    ('Bild C', 'Kurve von links oben: schneidet die x-Achse bei −2, berührt sie bei 3 von unten und läuft nach rechts unten.'),
    ('Bild D', 'Kurve in Form eines W: berührt die x-Achse bei −2 und bei 3 von oben, beide Enden zeigen nach oben.'),
    ('Bild E', 'Kurve von links oben: geht bei −2 flach durch die x-Achse, hat einen tiefsten Punkt und schneidet die x-Achse bei 3.'),
    ('Bild F', 'Kurve von links unten: schneidet die x-Achse bei −2, hat einen höchsten Punkt und geht bei 3 flach durch die x-Achse nach unten.'))], 3)

BILD_GRUNDFORM = tafel([(n, klein(alt, GRUNDFORM[n], (-3, 3, -4, 4), (16, 13))) for n, alt in (
    ('Bild A', 'Kurve von links unten nach rechts oben, schneidet die y-Achse auf der Höhe 1.'),
    ('Bild B', 'Kurve von links oben nach rechts unten, schneidet die y-Achse auf der Höhe 1.'),
    ('Bild C', 'Kurve in Form eines W, schneidet die y-Achse auf der Höhe 1.'),
    ('Bild D', 'Kurve in Form eines M, schneidet die y-Achse auf der Höhe 1.'),
    ('Bild E', 'Kurve von links unten nach rechts oben, schneidet die y-Achse auf der Höhe −1.'),
    ('Bild F', 'Kurve in Form eines M, schneidet die y-Achse auf der Höhe −1.'))], 3)

BILD_GLEICHUNG = tafel([
    ('Graph A', graph('Kurve von links unten: schneidet die x-Achse bei −1, geht durch den markierten Punkt (0 | 2), berührt die x-Achse bei 4 und steigt.', (-3, 7, -4, 6), [lambda x: (x + 1) * (x - 4) ** 2 / 8],
                      [(-1, 0), (4, 0), (0, 2)], einheit=(20, 15), text=(1, 2))),
    ('Graph B', graph('Kurve in Form eines W: berührt die x-Achse bei −3 und bei 1 von oben und geht durch den markierten Punkt (−1 | 2).', (-6, 4, -2, 6), [lambda x: (x + 3) ** 2 * (x - 1) ** 2 / 8],
                      [(-3, 0), (1, 0), (-1, 2)], einheit=(20, 17), text=(1, 2))),
    ('Graph C', graph('Kurve von links oben: geht bei −2 flach durch die x-Achse, weiter durch den markierten Punkt (0 | −4) und schneidet die x-Achse bei 1.', (-5, 3, -6, 4), [lambda x: (x + 2) ** 3 * (x - 1) / 2],
                      [(-2, 0), (1, 0), (0, -4)], einheit=(22, 15), text=(1, 2), sparsam=True))], 2, 200)

STECK = [lambda x: -(x + 4) * (x - 1) ** 2 / 5, lambda x: x ** 3 * (x - 3) / 4, lambda x: (x + 3) * (x + 1) ** 2 * (x - 2) ** 2 / 9]
BILD_STECK = tafel([
    ('Graph 1', graph('Kurve von links oben: schneidet die x-Achse bei −4, berührt sie bei 1 von unten und läuft nach rechts unten.', (-6, 4, -4, 4), [STECK[0]], einheit=(20, 16), text=(1, 2))),
    ('Graph 2', graph('Kurve von links oben: geht bei 0 flach durch die x-Achse, hat einen tiefsten Punkt und schneidet die x-Achse bei 3.', (-4, 5, -4, 4), [STECK[1]], einheit=(20, 16), text=(1, 2))),
    ('Graph 3', graph('Kurve von links unten: schneidet die x-Achse bei −3, berührt sie bei −1 und bei 2 von oben und läuft nach rechts oben.', (-5, 4, -3, 5), [STECK[2]], einheit=(20, 16), text=(1, 2)))], 2, 190)

HALB_G, HALB_U = lambda x: x ** 4 / 8 - x ** 2 + 1, lambda x: (12 * x - x ** 3) / 8
HALB_F = (-5, 5, -4, 4)
BILD_HALB = tafel([
    ('Graph von g', graph('Rechte Hälfte eines Graphen: beginnt bei (0 | 1), fällt bis (2 | −1) und steigt dann steil.', HALB_F, [dict(f=HALB_G, von=0, farbe=BLAU)], [(0, 1), (2, -1)], einheit=(22, 22), text=(1, 1))),
    ('Graph von u', graph('Rechte Hälfte eines Graphen: beginnt im Ursprung, steigt bis (2 | 2) und fällt durch (4 | −2).', HALB_F, [dict(f=HALB_U, von=0, farbe=BLAU)], [(0, 0), (2, 2), (4, -2)], einheit=(22, 22), text=(1, 1)))], 2, 220)

F_ABLESEN = lambda x: (x ** 3 - 3 * x ** 2 - 9 * x + 3) / 8
BILD_ABLESEN = graph('Kurve von links unten durch (−3 | −3) zum markierten Punkt (−1 | 1), hinunter zum markierten Punkt (3 | −3) und hinauf durch (5 | 1).', (-4, 7, -5, 5), [dict(f=F_ABLESEN, farbe=BLAU, name='f', bei=5.6, dx=11, dy=4)],
                     [(-1, 1), (3, -3), (-3, -3), (5, 1)], einheit=(28, 24))

F_HOEHE = lambda x: -x ** 3 + 6 * x ** 2 - 9 * x + 3
BILD_HOEHE = graph('Kurve von links oben hinunter zum markierten Punkt (1 | −1), hinauf zum markierten Punkt (3 | 3) und nach rechts unten.', (-1, 6, -4, 6), [dict(f=F_HOEHE, farbe=BLAU, name='f', bei=0.05, dx=13, dy=0)],
                   [dict(x=1, y=-1, name='T', dx=0, dy=20), dict(x=3, y=3, name='H', dx=0, dy=-10)], einheit=(32, 22), text=(1, 1))


def karton():
    X, Y, b, h, x = 14, 12, 250, 200, 40
    ecken = [(0, 0), (b - x, 0), (0, h - x), (b - x, h - x)]
    r = ''.join(f'<rect x="{X + i}" y="{Y + j}" width="{x}" height="{x}" fill="{GRAU}" fill-opacity="0.22"/>' for i, j in ecken)
    schnitt = [strecke(X + p, Y + j, X + p, Y + j + x, SCHWARZ, 1.4) for p in (x, b - x) for j in (0, h - x)] + [strecke(X + i, Y + q, X + i + x, Y + q, SCHWARZ, 1.4) for q in (x, h - x) for i in (0, b - x)]
    return figur('Rechteckiges Blech. An jeder Ecke ist ein graues Quadrat der Seite x markiert, die strichlierten Linien sind Faltkanten. Gesucht sind Länge und Breite des Blechs.', 312, 236, r,
                 vieleck([(X, Y), (X + b, Y), (X + b, Y + h), (X, Y + h)], BLAU, 2), *schnitt,
                 strecke(X + x, Y + x, X + b - x, Y + x, BLAU, 1.6, '6 4'), strecke(X + x, Y + h - x, X + b - x, Y + h - x, BLAU, 1.6, '6 4'),
                 strecke(X + x, Y + x, X + x, Y + h - x, BLAU, 1.6, '6 4'), strecke(X + b - x, Y + x, X + b - x, Y + h - x, BLAU, 1.6, '6 4'),
                 name(X + x / 2, Y + x + 17, 'x', SCHWARZ, 16), name(X + x + 11, Y + x / 2 + 5, 'x', SCHWARZ, 16),
                 schrift(X + b / 2, Y + h + 18, '?', SCHWARZ, 14), schrift(X + b + 6, Y + h / 2 + 5, '?', SCHWARZ, 14, 'start'))


PUMP = lambda x: 0.006 * x * (x - 5) ** 2 * (10 - x)
BILD_PUMP = graph('Zwei gleich hohe Buckel von x = 0 bis x = 10, dazwischen berührt die Kurve bei 5 den Boden. Die Höhe ist überhöht gezeichnet.', (0, 11, 0, 1.2), [dict(f=PUMP, bis=10, farbe=BLAU, name='h', bei=2.6, dx=12, dy=-2)],
                  schritt=(1, 0.2), einheit=(26, 110), text=(1, 1), achsen=('x', 'h'))


def balken():
    x0, y0, m = 46, 52, 48                                        # 48 Pixel je Meter, Durchbiegung stark überhöht
    w = lambda x: x ** 2 * (5 - x) * (15 - 2 * x) / 162.5
    linie = 'M' + 'L'.join(f'{x0 + m * x / 20:.1f} {y0 + 42 * w(x / 20):.1f}' for x in range(101))
    schraffur = ''.join(strecke(x0 - 14, y + 10, x0, y, GRAU, 1.2) for y in range(24, 96, 10))
    e = x0 + 5 * m
    return figur('Balken, links in einer Wand eingespannt, rechts auf ein Lager gelegt. Unter der Last biegt er sich nach unten durch, am stärksten rechts der Mitte. x wird von der Wand aus gemessen, w nach unten.', 340, 160,
                 schraffur, strecke(x0, 20, x0, 106, SCHWARZ, 2), strecke(x0, y0, e, y0, GRAU, 1.4, '6 4'), f'<path d="{linie}" stroke="{BLAU}" stroke-width="5" fill="none"/>',
                 vieleck([(e, y0 + 4), (e - 11, y0 + 22), (e + 11, y0 + 22)], SCHWARZ, 1.8, '#fff'), strecke(e - 18, y0 + 23, e + 18, y0 + 23, SCHWARZ, 1.8),
                 *[strecke(x0 + 24 + 32 * i, 20, x0 + 24 + 32 * i, 42, ORANGE, 1.8, pfeil=True) for i in range(7)], schrift(e + 6, 34, 'Last', ORANGE, 13, 'start'),
                 strecke(x0, 134, e, 134, GRAU, 1.2), strecke(x0, 129, x0, 139, GRAU, 1.2), strecke(e, 129, e, 139, GRAU, 1.2), schrift(x0 + 2.5 * m, 152, '5 m', SCHWARZ, 14),
                 strecke(x0 + 2 * m, y0, x0 + 2 * m, y0 + 42 * w(2) - 4, SCHWARZ, 1.3, pfeil=True), name(x0 + 2 * m + 11, y0 + 21, 'w', SCHWARZ, 15))


LOIPE = 'lambda x: 8*x**3 - 75*x**2 + 180*x + 1100'
NICHT_TREU = '<br>Skizze, in der Höhe nicht massstäblich:'
TAB = 'Tabellenfunktion: Taste <b>table</b>, den Term bei f(x)= eintippen.'

AUFGABEN = [

 # ══ 3.3-1 Linearfaktoren und Nullstellen: Kern ════════════════════════════════════════════════════
 dict(id='k1', kompetenz='3.3-1', stufe='kern', titel='Polynomfunktion oder nicht?', rechner=False, lernen='p1', lang=True, terme=False,
  auftrag=r'Ist \(f\) eine Polynomfunktion? Wenn ja, gib den Grad, den Leitkoeffizienten und das konstante Glied an. Wenn nein, begründe.', teile=[
  t(r'\(f(x) = -3\)', r'Ja: Grad \(0\), Leitkoeffizient \(-3\), konstantes Glied \(-3\)', r'\(-3 = -3x^0\). Eine Konstante ausser null ist eine Polynomfunktion vom Grad \(0\), ihr Graph ist eine horizontale Gerade.', '(grad(f), leit(f), f(0))', f='-3 + 0*x'),
  t(r'\(f(x) = \frac{3x^2 - x^6 + 12}{6}\)', r'Ja: Grad \(6\), Leitkoeffizient \(-\frac{1}{6}\), konstantes Glied \(2\)', r'Der Bruch ist nur eine Schreibweise. Jeden Summanden durch \(6\) teilen:\[ f(x) = \frac{1}{2}x^2 - \frac{1}{6}x^6 + 2 \]Der höchste Exponent bestimmt den Grad. Der Leitkoeffizient steht bei \(x^6\), nicht vorne im Term.', '(grad(f), leit(f), f(0))', f='(3*x**2 - x**6 + 12)/6'),
  t(r'\(f(x) = \frac{5}{x} + x^3 - 1\)', 'Nein', r'\(\frac{5}{x} = 5x^{-1}\) hat einen negativen Exponenten. In einer Polynomfunktion sind alle Exponenten natürliche Zahlen.<br>Kontrolle: Für \(x = 0\) ist \(f\) nicht definiert, eine Polynomfunktion ist überall definiert.', "undefiniert('5/0')", f='5/x + x**3 - 1', x=[0]),
  t(r'\(f(x) = \sqrt{7}\,x^2 - x\)', r'Ja: Grad \(2\), Leitkoeffizient \(\sqrt{7}\), konstantes Glied \(0\)', r'Die Wurzel steht nur im Koeffizienten, und Koeffizienten dürfen beliebige reelle Zahlen sein. Verboten wäre \(\sqrt{x}\). Ein konstantes Glied fehlt, es ist \(0\).', '(2, sqrt(7), f(0), gleich(f(3) + f(-3), 2*sqrt(7)*9))', f='sqrt(7)*x**2 - x'),
  t(r'\(f(x) = x(2x - 1)(x + 4)\)', r'Ja: Grad \(3\), Leitkoeffizient \(2\), konstantes Glied \(0\)', r'Beim Ausmultiplizieren entsteht die höchste Potenz aus \(x \cdot 2x \cdot x = 2x^3\). Das konstante Glied ist der Wert an der Stelle \(0\): \(f(0) = 0\).<br>Ausmultipliziert: \(f(x) = 2x^3 + 7x^2 - 4x\)', '(grad(f), leit(f), f(0))', f='x*(2*x - 1)*(x + 4)'),
 ]),

 dict(id='k2', kompetenz='3.3-1', stufe='kern', titel='Aussagen über Faktoren', rechner=False, lernen='p3',
  auftrag='Richtig oder falsch? Begründe oder gib ein Gegenbeispiel an.', teile=[
  t(r'Hat \(f\) die Nullstelle \(6\), so ist \(x + 6\) ein Linearfaktor von \(f\).', 'Falsch', r'Der Faktor muss an der Stelle \(6\) null werden: Das ist \(x - 6\). Der Faktor \(x + 6\) gehört zur Nullstelle \(-6\).', 'gleich(6 + 6, 0)'),
  t(r'\(f(x) = 4(x - 1)(x + 9)\) und \(g(x) = -(x - 1)(x + 9)\) haben dieselben Nullstellen.', 'Richtig', r'Beide sind genau dann null, wenn eine Klammer null ist, also bei \(1\) und \(-9\). Der Faktor davor streckt oder spiegelt nur.', 'ns(lambda x: 4*(x - 1)*(x + 9)) == ns(lambda x: -(x - 1)*(x + 9))'),
  t(r'Eine Polynomfunktion vom Grad \(5\) hat immer fünf Nullstellen.', 'Falsch', r'Der Grad ist nur die Höchstzahl. Gegenbeispiel: \(f(x) = x^5 + 1\) hat nur die Nullstelle \(-1\).', 'anz(f) == 5', f='x**5 + 1'),
  t(r'\(f(x) = (x^2 + 16)(x - 4)\) hat genau eine Nullstelle.', 'Richtig', r'\(x^2 + 16\) ist immer mindestens \(16\), dieser Faktor wird nie null. Es bleibt die Nullstelle \(4\).', 'anz(f) == 1', f='(x**2 + 16)*(x - 4)'),
  t(r'Der Graph von \(f(x) = 2(x + 1)(x - 5)\) schneidet die \(y\)-Achse auf der Höhe \(-5\).', 'Falsch', r'Die Höhe auf der \(y\)-Achse ist \(f(0)\), und dabei zählt der Faktor \(2\) mit:\[ f(0) = 2 \cdot 1 \cdot (-5) = -10 \]', 'gleich(f(0), -5)', f='2*(x + 1)*(x - 5)'),
 ]),

 dict(id='k3', kompetenz='3.3-1', stufe='kern', titel='Nullstellen lesen', rechner=False, lernen='p4', lang=True,
  auftrag='Gib alle Nullstellen an und schreib dazu, ob sie einfach, doppelt oder dreifach sind.', teile=[
  t(r'\(f(x) = 5x(x + 1)^2\)', r'\(-1\) (doppelt), \(0\) (einfach)', r'Ein Produkt ist null, wenn ein Faktor null ist. Der Faktor \(x\) allein gehört zur Nullstelle \(0\), der Faktor \(5\) wird nie null. Der Faktor \(x + 1\) kommt zweimal vor, darum ist \(-1\) eine doppelte Nullstelle.', 'nv(f)', f='5*x*(x + 1)**2'),
  t(r'\(f(x) = (2x - 9)(x + 4)^3\)', r'\(-4\) (dreifach), \(4.5\) (einfach)', r'\(2x - 9 = 0\) gibt \(x = 4.5\). Der Faktor \(x + 4\) kommt dreimal vor.<br>Mit reinen Linearfaktoren geschrieben: \(f(x) = 2(x - 4.5)(x + 4)^3\)', 'nv(f)', f='(2*x - 9)*(x + 4)**3', x=[4.5]),
  t(r'\(f(x) = (x^2 - 25)(x - 5)(x^2 + 9)\)', r'\(-5\) (einfach), \(5\) (doppelt)', r'Zuerst weiter zerlegen: \(x^2 - 25 = (x - 5)(x + 5)\). Der Faktor \(x^2 + 9\) ist nie null und lässt sich nicht zerlegen.\[ f(x) = (x + 5)(x - 5)^2(x^2 + 9) \]', 'nv(f)', f='(x**2 - 25)*(x - 5)*(x**2 + 9)'),
 ]),

 dict(id='k4', kompetenz='3.3-1', stufe='kern', titel='Zuordnen: Gleichung und Graph', rechner=False, lernen='p4', terme=False,
  auftrag='Welches Bild gehört zur Gleichung? Ein Bild bleibt übrig.', bild=BILD_FORM, auswahl=list(FORM), teile=[
  t(r'\(f(x) = \frac{1}{12}(x + 2)^2(x - 3)^2\)', 'Bild D', r'Beide Nullstellen sind doppelt: Der Graph berührt die \(x\)-Achse zweimal. Grad \(4\) und ein positiver Leitkoeffizient, beide Enden zeigen nach oben.', 'bild_zu(FORM, f)', f='(x + 2)**2*(x - 3)**2/12'),
  t(r'\(f(x) = \frac{1}{6}(x + 2)^2(x - 3)\)', 'Bild A', r'Bei \(-2\) doppelt (berühren), bei \(3\) einfach (schneiden). Kontrolle: \(f(0) = \frac{1}{6} \cdot 4 \cdot (-3) = -2\)', 'bild_zu(FORM, f)', f='(x + 2)**2*(x - 3)/6'),
  t(r'\(f(x) = -\frac{1}{20}(x + 2)(x - 3)^3\)', 'Bild F', r'Bei \(3\) dreifach: Der Graph geht flach durch die \(x\)-Achse. Grad \(4\) mit negativem Leitkoeffizienten, beide Enden zeigen nach unten.', 'bild_zu(FORM, f)', f='-(x + 2)*(x - 3)**3/20'),
  t(r'\(f(x) = -\frac{1}{6}(x + 2)(x - 3)^2\)', 'Bild C', r'Bei \(-2\) schneiden, bei \(3\) berühren, das zeigen Bild B und Bild C. Der Leitkoeffizient ist negativ, beim Grad \(3\) läuft der Graph also rechts nach unten. Kontrolle: \(f(0) = -3\)', 'bild_zu(FORM, f)', f='-(x + 2)*(x - 3)**2/6'),
  t(r'\(f(x) = \frac{1}{20}(x + 2)^3(x - 3)\)', 'Bild E', r'Bei \(-2\) dreifach: Der Graph geht flach durch die \(x\)-Achse. Grad \(4\) mit positivem Leitkoeffizienten, beide Enden zeigen nach oben.', 'bild_zu(FORM, f)', f='(x + 2)**3*(x - 3)/20'),
 ]),

 dict(id='k5', kompetenz='3.3-1', stufe='kern', titel='Was der Graph verrät', rechner=False, lernen='p4', terme=False, bild=BILD_STECK,
  auftrag='Alle Nullstellen sind ganzzahlig und im Bild zu sehen. Gib sie mit ihrer Vielfachheit an, dazu den kleinstmöglichen Grad und das Vorzeichen des Leitkoeffizienten.', teile=[
  t('Graph 1', r'\(-4\) (einfach), \(1\) (doppelt). Grad \(3\), Leitkoeffizient negativ', r'Bei \(-4\) schneidet der Graph die \(x\)-Achse, bei \(1\) berührt er sie. Die Vielfachheiten geben zusammen \(1 + 2 = 3\). Rechts läuft der Graph nach unten.', "steckbrief(lambda x: -(x + 4)*(x - 1)**2)"),
  t('Graph 2', r'\(0\) (dreifach), \(3\) (einfach). Grad \(4\), Leitkoeffizient positiv', r'Bei \(0\) geht der Graph flach durch die \(x\)-Achse, das ist eine dreifache Nullstelle. Bei \(3\) schneidet er sie steil. Grad \(3 + 1 = 4\), rechts nach oben.', "steckbrief(lambda x: x**3*(x - 3))"),
  t('Graph 3', r'\(-3\) (einfach), \(-1\) (doppelt), \(2\) (doppelt). Grad \(5\), Leitkoeffizient positiv', r'Schneiden bei \(-3\), berühren bei \(-1\) und bei \(2\). Grad \(1 + 2 + 2 = 5\), rechts nach oben.', "steckbrief(lambda x: (x + 3)*(x + 1)**2*(x - 2)**2)"),
 ]),

 dict(id='k6', kompetenz='3.3-1', stufe='kern', titel='Aus der Summe ein Produkt', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Zerlege den Term so weit wie möglich in Faktoren und gib die Nullstellen mit ihrer Vielfachheit an.', teile=[
  t(r'\(f(x) = 3x^3 - 9x^2 - 12x\)', r'\(f(x) = 3x(x + 1)(x - 4)\), Nullstellen \(-1\), \(0\), \(4\), alle einfach', r'Zuerst \(3x\) ausklammern, dann den quadratischen Term zerlegen:\[ f(x) = 3x(x^2 - 3x - 4) \]\[ f(x) = 3x(x + 1)(x - 4) \]', '(f(x), *ns(f), len(ns(f)) == grad(f))', f='3*x**3 - 9*x**2 - 12*x'),
  t(r'\(f(x) = x^4 - 14x^3 + 49x^2\)', r'\(f(x) = x^2(x - 7)^2\), Nullstellen \(0\) und \(7\), beide doppelt', r'\(x^2\) ausklammern, es bleibt ein vollständiges Quadrat:\[ f(x) = x^2(x^2 - 14x + 49) \]\[ f(x) = x^2(x - 7)^2 \]Der Graph berührt die \(x\)-Achse zweimal.', '(f(x), *ns(f), all(m == 2 for _, m in nst(f)))', f='x**4 - 14*x**3 + 49*x**2'),
  t(r'\(f(x) = 36x^3 - x^5\)', r'\(f(x) = -x^3(x + 6)(x - 6)\), Nullstellen \(-6\) und \(6\) einfach, \(0\) dreifach', r'\(-x^3\) ausklammern, dann die dritte binomische Formel:\[ f(x) = -x^3(x^2 - 36) \]\[ f(x) = -x^3(x + 6)(x - 6) \]', '(f(x), -6, 6, 0, nst(f) == [(-6, 1), (0, 3), (6, 1)])', f='36*x**3 - x**5'),
  t(r'\(f(x) = x^4 - 13x^2 - 48\)', r'\(f(x)\! =\! (x + 4)(x - 4)(x^2 + 3)\), Nullstellen \(-4\) und \(4\), beide einfach', r'Der Term ist quadratisch in \(x^2\). Gesucht sind zwei Zahlen mit dem Produkt \(-48\) und der Summe \(-13\), das sind \(-16\) und \(3\):\[ f(x) = (x^2 - 16)(x^2 + 3) \]Die erste Klammer mit der dritten binomischen Formel zerlegen. Die zweite ist nie null, sie lässt sich nicht zerlegen.', '(f(x), *ns(f), nst(f) == [(-4, 1), (4, 1)])', f='x**4 - 13*x**2 - 48'),
 ]),

 dict(id='k7', kompetenz='3.3-1', stufe='kern', titel='Eine Nullstelle ist bekannt', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Schreib \(f\) als Produkt von Linearfaktoren.', teile=[
  t(r'\(f(x) = x^3 + 4x^2 - 17x - 60\), eine Nullstelle ist \(4\).', r'\(f(x) = (x - 4)(x + 3)(x + 5)\)',
    r'Zur Nullstelle \(4\) gehört der Faktor \(x - 4\). Den anderen Faktor als \(x^2 + px + q\) ansetzen:\[ f(x) = (x - 4)(x^2 + px + q) \]Die Koeffizienten vergleichen:<br>bei \(x^2\): \(p - 4 = 4\), also \(p = 8\)<br>ohne \(x\): \(-4q = -60\), also \(q = 15\)<br>Kontrolle bei \(x\): \(q - 4p = 15 - 32 = -17\)<br>'
    r'Die Polynomdivision durch \(x - 4\) gibt dasselbe. Weiter zerlegen:\[ x^2 + 8x + 15 = (x + 3)(x + 5) \]', '(f(x), gleich(f(4), 0))', f='x**3 + 4*x**2 - 17*x - 60', werte=dict(p='8', q='15')),
  t(r'\(f(x) = 2x^3 - 9x^2 + 12x - 4\), eine Nullstelle ist \(2\).', r'\(f(x) = 2(x - 2)^2\left(x - \frac{1}{2}\right)\)',
    r'Der Leitkoeffizient ist \(2\), der Ansatz heisst darum:\[ f(x) = (x - 2)(2x^2 + px + q) \]Bei \(x^2\): \(p - 4 = -9\), also \(p = -5\)<br>ohne \(x\): \(-2q = -4\), also \(q = 2\)<br>Kontrolle bei \(x\): \(q - 2p = 2 + 10 = 12\)<br>Der zweite Faktor hat nochmals die Nullstelle \(2\):\[ 2x^2 - 5x + 2 = (x - 2)(2x - 1) \]\[ f(x) = (x - 2)^2(2x - 1) \]Zum Schluss \(2\) ausklammern: \(2x - 1 = 2\left(x - \frac{1}{2}\right)\)',
    '(f(x), nst(f) == [(0.5, 1), (2, 2)])', f='2*x**3 - 9*x**2 + 12*x - 4', werte=dict(p='-5', q='2')),
  t(r'\(f(x) = x^3 - 3x^2 - 10x + 24\). Suche zuerst selbst eine ganzzahlige Nullstelle.', r'\(f(x) = (x - 2)(x - 4)(x + 3)\)',
    r'Eine ganzzahlige Nullstelle teilt das konstante Glied \(24\). Der Reihe nach einsetzen:\[ f(1) = 1 - 3 - 10 + 24 = 12 \]\[ f(2) = 8 - 12 - 20 + 24 = 0 \]Abspalten: \(f(x) = (x - 2)(x^2 + px + q)\)<br>\(p - 2 = -3\) gibt \(p = -1\), \(-2q = 24\) gibt \(q = -12\).<br>Kontrolle: \(q - 2p = -12 + 2 = -10\)\[ x^2 - x - 12 = (x - 4)(x + 3) \]',
    '(f(x), ns(f) == [-3, 2, 4])', f='x**3 - 3*x**2 - 10*x + 24', werte=dict(p='-1', q='-12')),
 ]),

 dict(id='k8', kompetenz='3.3-1', stufe='kern', titel='Gleichung gesucht', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Polynomfunktion in der Produktform.', teile=[
  t(r'Grad \(3\), Nullstellen \(-3\), \(2\) und \(5\). Der Graph geht durch \((3 \mid -4)\).', r'\(f(x) = \frac{1}{3}(x + 3)(x - 2)(x - 5)\)', r'Ansatz mit dem unbekannten Faktor \(a\):\[ f(x) = a(x + 3)(x - 2)(x - 5) \]Den Punkt \((3 \mid -4)\) einsetzen:\[ -4 = a \cdot 6 \cdot 1 \cdot (-2) \]\[ -4 = -12a \]\[ a = \frac{1}{3} \]', '-4/((3 + 3)*(3 - 2)*(3 - 5))*(x + 3)*(x - 2)*(x - 5)', f='(x + 3)*(x - 2)*(x - 5)/3', werte=dict(a='1/3')),
  t(r'Grad \(3\), genau zwei Nullstellen: \(-4\) (doppelt) und \(\frac{1}{2}\). Der Graph geht durch \((-1 \mid 27)\).', r'\(f(x) = -2(x + 4)^2\left(x - \frac{1}{2}\right)\)', r'Ansatz:\[ f(x) = a(x + 4)^2\left(x - \frac{1}{2}\right) \]Den Punkt \((-1 \mid 27)\) einsetzen:\[ 27 = a \cdot 3^2 \cdot \left(-\frac{3}{2}\right) \]\[ 27 = -\frac{27}{2}a \]\[ a = -2 \]Auch \(f(x) = -(x + 4)^2(2x - 1)\) ist richtig.', '27/((-1 + 4)**2*(-1 - 1/2))*(x + 4)**2*(x - 1/2)', f='-2*(x + 4)**2*(x - 1/2)', werte=dict(a='-2')),
  t(r'Grad \(4\), der Graph ist achsensymmetrisch zur \(y\)-Achse. Zwei Nullstellen sind \(1\) und \(3\), und es gilt \(f(2) = 15\).', r'\(f(x) = -(x^2 - 1)(x^2 - 9)\)', r'Wegen der Symmetrie sind auch \(-1\) und \(-3\) Nullstellen. Je zwei Linearfaktoren zusammenfassen: \((x - 1)(x + 1) = x^2 - 1\) und \((x - 3)(x + 3) = x^2 - 9\). Ansatz:\[ f(x) = a(x^2 - 1)(x^2 - 9) \]An der Stelle \(2\):\[ 15 = a \cdot 3 \cdot (-5) \]\[ a = -1 \]Ganz in Linearfaktoren:\[ f(x) = -(x - 1)(x + 1)(x - 3)(x + 3) \]', '15/((2**2 - 1)*(2**2 - 9))*(x**2 - 1)*(x**2 - 9)', f='-(x**2 - 1)*(x**2 - 9)', werte=dict(a='-1')),
 ]),

 dict(id='k9', kompetenz='3.3-1', stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p6', lang=True, terme=False, bild=BILD_GLEICHUNG,
  auftrag='Bestimme die Gleichung mit dem kleinstmöglichen Grad. Die markierten Punkte liegen genau auf Gitterpunkten.', teile=[
  t('Graph A', r'\(f(x) = \frac{1}{8}(x + 1)(x - 4)^2\)', r'Schneiden bei \(-1\), berühren bei \(4\):\[ f(x) = a(x + 1)(x - 4)^2 \]Der markierte Punkt \((0 \mid 2)\) gibt \(a\):\[ 2 = a \cdot 1 \cdot (-4)^2 \]\[ a = \frac{1}{8} \]', '2/((0 + 1)*(0 - 4)**2)*(x + 1)*(x - 4)**2', f='(x + 1)*(x - 4)**2/8', werte=dict(a='1/8')),
  t('Graph B', r'\(f(x) = \frac{1}{8}(x + 3)^2(x - 1)^2\)', r'Der Graph berührt die \(x\)-Achse bei \(-3\) und bei \(1\), beide Nullstellen sind doppelt:\[ f(x) = a(x + 3)^2(x - 1)^2 \]Der markierte Punkt \((-1 \mid 2)\) gibt \(a\):\[ 2 = a \cdot 2^2 \cdot (-2)^2 \]\[ a = \frac{1}{8} \]', '2/((-1 + 3)**2*(-1 - 1)**2)*(x + 3)**2*(x - 1)**2', f='(x + 3)**2*(x - 1)**2/8', werte=dict(a='1/8')),
  t('Graph C', r'\(f(x) = \frac{1}{2}(x + 2)^3(x - 1)\)', r'Bei \(-2\) geht der Graph flach durch die \(x\)-Achse (dreifach), bei \(1\) schneidet er sie einfach:\[ f(x) = a(x + 2)^3(x - 1) \]Der markierte Punkt \((0 \mid -4)\) gibt \(a\):\[ -4 = a \cdot 2^3 \cdot (-1) \]\[ a = \frac{1}{2} \]Kontrolle: Grad \(4\) und \(a \gt 0\), beide Enden zeigen nach oben.', '-4/((0 + 2)**3*(0 - 1))*(x + 2)**3*(x - 1)', f='(x + 2)**3*(x - 1)/2', werte=dict(a='1/2')),
 ]),

 dict(id='k10', kompetenz='3.3-1', stufe='kern', titel='Fehlende Koeffizienten', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die unbekannten Koeffizienten.', teile=[
  t(r'\(f(x) = x^3 + bx^2 - 8x + 12\) hat die Nullstelle \(2\).', r'\(b = -1\)', r'\(f(2) = 0\) einsetzen:\[ 8 + 4b - 16 + 12 = 0 \]\[ 4b = -4 \]\[ b = -1 \]', '(0 - 2**3 + 8*2 - 12)/2**2', werte=dict(b='-1', f='lambda x: x**3 - x**2 - 8*x + 12')),
  t(r'Der Graph von \(f(x) = 2x^3 + bx^2 + cx - 5\) geht durch \((1 \mid -4)\) und \((-1 \mid -2)\).', r'\(b = 2\), \(c = -3\)', r'Beide Punkte einsetzen:\[ 2 + b + c - 5 = -4 \]\[ -2 + b - c - 5 = -2 \]Ordnen:\[ b + c = -1 \]\[ b - c = 5 \]Addieren gibt \(2b = 4\), also \(b = 2\) und \(c = -3\).', '(((-4 - 2 + 5) + (-2 + 2 + 5))/2, ((-4 - 2 + 5) - (-2 + 2 + 5))/2)', werte=dict(f='lambda x: 2*x**3 + 2*x**2 - 3*x - 5')),
  t(r'\(f(x) = x^3 + bx^2 + cx + d\): Der Graph geht durch \((0 \mid 4)\), hat die Nullstelle \(2\) und schneidet die Gerade \(y = 3x - 3\) an der Stelle \(-1\).', r'\(b = -5\), \(c = 4\), \(d = 4\)',
    r'\(f(0) = 4\) gibt \(d = 4\).<br>Nullstelle \(2\):\[ 8 + 4b + 2c + 4 = 0 \]\[ 2b + c = -6 \]Die Gerade hat an der Stelle \(-1\) die Höhe \(3 \cdot (-1) - 3 = -6\). Also ist \(f(-1) = -6\):\[ -1 + b - c + 4 = -6 \]\[ b - c = -9 \]Beide Gleichungen addieren: \(3b = -15\), also \(b = -5\) und \(c = b + 9 = 4\).',
    '(-5, 4, 4, gleich(f(0), 4), gleich(f(2), 0), gleich(f(-1), 3*-1 - 3))', f='x**3 - 5*x**2 + 4*x + 4', werte=dict(y='3*x - 3'), x=[-1]),
 ]),

 dict(id='k11', kompetenz='3.3-1', stufe='kern', titel='Durch gegebene Punkte', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Polynomfunktion mit dem kleinstmöglichen Grad, deren Graph durch alle Punkte geht. Gib die Gleichung in der Grundform an.', teile=[
  t(r'\((-2 \mid 7)\), \((1 \mid -2)\), \((3 \mid -8)\)', r'\(f(x) = -3x + 1\)', r'Drei Punkte bestimmen höchstens den Grad \(2\). Prüfe zuerst, ob schon eine Gerade genügt. Steigungen zwischen den Punkten:\[ \frac{-2 - 7}{1 + 2} = -3 \]\[ \frac{-8 + 2}{3 - 1} = -3 \]Beide sind gleich, die Punkte liegen auf einer Geraden: \(f(x) = -3x + q\). Mit \((1 \mid -2)\):\[ -2 = -3 + q \]\[ q = 1 \]', '(1 - 3*x, gleich(f(-2), 7), gleich(f(1), -2), gleich(f(3), -8))', f='-3*x + 1', werte=dict(q='1')),
  t(r'\((-2 \mid -5)\), \((0 \mid 1)\), \((2 \mid 3)\)', r'\(f(x) = -\frac{1}{2}x^2 + 2x + 1\)', r'Von \(-2\) bis \(0\) steigt der Wert um \(6\), von \(0\) bis \(2\) nur um \(2\). Eine Gerade genügt nicht. Ansatz: \(f(x) = ax^2 + bx + c\)<br>Jeder Punkt gibt eine Gleichung, drei Punkte reichen für die drei Koeffizienten.<br>\(f(0) = 1\) gibt \(c = 1\). Die anderen Punkte:\[ 4a + 2b + 1 = 3 \]\[ 4a - 2b + 1 = -5 \]Addieren: \(8a + 2 = -2\), also \(a = -\frac{1}{2}\) und \(b = 2\).', '(1 + 2*x - x**2/2, gleich(f(-2), -5), gleich(f(0), 1), gleich(f(2), 3))', f='-x**2/2 + 2*x + 1', werte=dict(a='-1/2', b='2', c='1')),
  t(r'\((-2 \mid 4)\), \((0 \mid 2)\), \((1 \mid 4)\), \((2 \mid 0)\)', r'\(f(x) = -x^3 + 3x + 2\)', r'Vier Punkte, Ansatz mit Grad \(3\): \(f(x) = ax^3 + bx^2 + cx + d\)<br>\(f(0) = 2\) gibt \(d = 2\). Die anderen Punkte:\[ -8a + 4b - 2c = 2 \]\[ a + b + c = 2 \]\[ 8a + 4b + 2c = -2 \]Die erste und die dritte Gleichung addieren: \(8b = 0\), also \(b = 0\). Damit bleibt:\[ a + c = 2 \]\[ 4a + c = -1 \]Subtrahieren: \(3a = -3\), also \(a = -1\) und \(c = 3\).',
    '(-x**3 + 3*x + 2, gleich(f(-2), 4), gleich(f(0), 2), gleich(f(1), 4), gleich(f(2), 0))', f='-x**3 + 3*x + 2', werte=dict(a='-1', b='0', c='3', d='2')),
 ]),

 # ══ 3.3-1 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.3-1', stufe='vertiefung', titel='Bedingungen neben der Achse', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Polynomfunktion.', teile=[
  t(r'Grad \(4\). Der Graph berührt die Gerade \(y = 2\) an den Stellen \(0\) und \(4\) und geht durch \((2 \mid -2)\).', r'\(f(x) = -\frac{1}{4}x^2(x - 4)^2 + 2\)', r'Verschiebt man den Graphen um \(2\) nach unten, so berührt er die \(x\)-Achse bei \(0\) und bei \(4\). Die Funktion \(f(x) - 2\) hat dort also doppelte Nullstellen:\[ f(x) - 2 = ax^2(x - 4)^2 \]Den Punkt \((2 \mid -2)\) einsetzen:\[ -4 = a \cdot 2^2 \cdot (-2)^2 \]\[ a = -\frac{1}{4} \]', '(-2 - 2)/(2**2*(2 - 4)**2)*x**2*(x - 4)**2 + 2', f='2 - x**2*(x - 4)**2/4', werte=dict(a='-1/4')),
  t(r'Grad \(3\). Der Graph schneidet die Gerade \(y = x\) an den Stellen \(-3\), \(-1\) und \(1\) und geht durch \((0 \mid -6)\).', r'\(f(x) = 2(x + 3)(x + 1)(x - 1) + x\)', r'An den drei Stellen ist \(f(x) = x\). Die Differenz \(f(x) - x\) hat dort Nullstellen:\[ f(x) - x = a(x + 3)(x + 1)(x - 1) \]An der Stelle \(0\) ist \(f(0) - 0 = -6\):\[ -6 = a \cdot 3 \cdot 1 \cdot (-1) \]\[ a = 2 \]Ausmultipliziert: \(f(x) = 2x^3 + 6x^2 - x - 6\)', '(-6 - 0)/(3*1*-1)*(x + 3)*(x + 1)*(x - 1) + x', f='2*(x + 3)*(x + 1)*(x - 1) + x', werte=dict(a='2', y='x'), x=[1]),
 ]),

 dict(id='v2', kompetenz='3.3-1', stufe='vertiefung', titel='Mit der Symmetrie rechnen', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Nutze die Symmetrie.', teile=[
  t(r'Wie heisst die allgemeine Gleichung einer Polynomfunktion vom Grad \(6\), deren Graph achsensymmetrisch zur \(y\)-Achse ist?', r'\(f(x) = ax^6 + bx^4 + cx^2 + d\)', r'Nur gerade Exponenten sind erlaubt, und das konstante Glied gehört dazu (\(d = d \cdot x^0\)). Damit der Grad \(6\) ist, muss \(a \neq 0\) sein. Statt sieben Koeffizienten sind nur vier unbekannt.', '(f(x), symm(f) == "achsensymmetrisch zur y-Achse", grad(f) == 6)', werte=dict(f='lambda x: 2*x**6 - x**4 + 3*x**2 + 5', a='2', b='-1', c='3', d='5')),
  t(r'Bestimme die Gleichung der Polynomfunktion vom Grad \(5\), deren Graph punktsymmetrisch zum Ursprung ist, die Nullstellen \(1\) und \(2\) hat und durch \((-3 \mid 60)\) geht.', r'\(f(x) = -\frac{1}{2}x(x^2 - 1)(x^2 - 4)\)', r'Wegen der Punktsymmetrie sind auch \(-1\) und \(-2\) Nullstellen, und der Graph geht durch den Ursprung. Das sind alle fünf Linearfaktoren:\[ f(x) = ax(x^2 - 1)(x^2 - 4) \]Den Punkt \((-3 \mid 60)\) einsetzen:\[ 60 = a \cdot (-3) \cdot 8 \cdot 5 \]\[ a = -\frac{1}{2} \]', '60/(-3*(9 - 1)*(9 - 4))*x*(x**2 - 1)*(x**2 - 4)', f='-x*(x**2 - 1)*(x**2 - 4)/2', werte=dict(a='-1/2')),
  t(r'Wie heisst die Polynomfunktion mit dem kleinstmöglichen Grad, die achsensymmetrisch zur \(y\)-Achse ist, genau die Nullstellen \(-4\), \(0\) und \(4\) hat und bei \(4\) das Vorzeichen wechselt? Es gilt \(f(2) = -6\).', r'\(f(x) = \frac{1}{8}x^2(x^2 - 16)\)', r'\(-4\) und \(4\) sind einfach. Mit nur einem Faktor \(x\) wäre der Term ungerade, also muss \(0\) mindestens doppelt sein:\[ f(x) = ax^2(x^2 - 16) \]\[ -6 = a \cdot 4 \cdot (-12) \]\[ a = \frac{1}{8} \]', '(-6/(2**2*(2**2 - 16))*x**2*(x**2 - 16), symm(f) == "achsensymmetrisch zur y-Achse")', f='x**2*(x**2 - 16)/8', werte=dict(a='1/8')),
  t(r'Der Graph von \(f(x) = 2x^3 + 5x^2 - 4\) wird am Ursprung gespiegelt. Gib die Gleichung des neuen Graphen an.', r'\(y = 2x^3 - 5x^2 + 4\)', r'Der Graph selbst ist nicht punktsymmetrisch, darum entsteht ein anderer. Aus \((x \mid y)\) wird \((-x \mid -y)\), also \(y = -f(-x)\):\[ f(-x) = -2x^3 + 5x^2 - 4 \]\[ -f(-x) = 2x^3 - 5x^2 + 4 \]Bei den ungeraden Exponenten ändert sich nichts, bei den geraden wechselt das Vorzeichen.', '-(2*(-x)**3 + 5*(-x)**2 - 4)', f='2*x**3 + 5*x**2 - 4', werte=dict(y='2*x**3 - 5*x**2 + 4')),
 ]),

 dict(id='z1', kompetenz='3.3-1', stufe='zusatz', titel='Drei Stellen auf einer Geraden', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Eine Gerade \(y = mx + q\) schneidet den Graphen von \(f(x) = x^3 + bx^2 + cx + d\) an drei Stellen \(x_1\), \(x_2\) und \(x_3\).', teile=[
  t('Drücke die Summe der drei Schnittstellen durch die Koeffizienten aus.', r'\(x_1 + x_2 + x_3 = -b\)', r'Die Schnittstellen sind die Nullstellen der Differenz \(f(x) - (mx + q)\). Sie hat den Leitkoeffizienten \(1\), also:\[ x^3 + bx^2 + (c - m)x + (d - q) \]\[ = (x - x_1)(x - x_2)(x - x_3) \]Beim Ausmultiplizieren der rechten Seite steht vor \(x^2\) der Koeffizient \(-(x_1 + x_2 + x_3)\). Der Vergleich mit \(b\) gibt:\[ b = -(x_1 + x_2 + x_3) \]Die Gerade kommt darin nicht vor.',
    '-(-(x_1 + x_2 + x_3))', werte=dict(b='-(x_1 + x_2 + x_3)', c='x_1*x_2 + x_1*x_3 + x_2*x_3 + m', d='q - x_1*x_2*x_3', f='lambda x: 0')),
  t(r'Eine Gerade schneidet den Graphen von \(f(x) = x^3 - 9x^2 + 4x + 11\) an den Stellen \(1\) und \(2.5\). Wo liegt die dritte Schnittstelle?', r'Bei \(5.5\)', r'Hier ist \(b = -9\), die Summe der drei Stellen ist also \(9\):\[ 1 + 2.5 + x_3 = 9 \]\[ x_3 = 5.5 \]Die Gerade musst du dafür nicht ausrechnen.',
    '(5.5, gleich((f(5.5) - f(1))/(5.5 - 1), (f(2.5) - f(1))/(2.5 - 1)))', f='x**3 - 9*x**2 + 4*x + 11', werte=dict(b='-9', x_3='5.5')),
 ]),

 # ══ 3.3-2 Verlauf des Graphen: Kern ═══════════════════════════════════════════════════════════════
 dict(id='k12', kompetenz='3.3-2', stufe='kern', titel='Zuordnen: Wohin zeigen die Enden?', rechner=False, lernen='p2', terme=False,
  auftrag='Wo verläuft der Graph ganz links und ganz rechts aussen?', auswahl=['links unten, rechts oben', 'links oben, rechts unten', 'links oben, rechts oben', 'links unten, rechts unten'], teile=[
  t(r'\(f(x) = 500x^3 - 2x^4\)', 'links unten, rechts unten', r'Für grosse \(|x|\) zählt der höchste Exponent, nicht der grösste Koeffizient: Der Leitterm ist \(-2x^4\). Gerader Grad und negatives Vorzeichen, beide Enden zeigen nach unten.', 'enden(f)', f='500*x**3 - 2*x**4'),
  t(r'\(f(x) = 0.01x^6 - 50x^5\)', 'links oben, rechts oben', r'Der Leitterm ist \(0.01x^6\). Gerader Grad, positiver Leitkoeffizient. Der Term \(-50x^5\) wirkt nur in der Mitte.', 'enden(f)', f='0.01*x**6 - 50*x**5'),
  t(r'\(f(x) = (2 - x)(x + 5)(1 - x)\)', 'links unten, rechts oben', r'Nur die Terme mit \(x\) multiplizieren: \((-x) \cdot x \cdot (-x) = x^3\). Der Leitkoeffizient ist \(1\), obwohl zwei Klammern ein Minus enthalten.', 'enden(f)', f='(2 - x)*(x + 5)*(1 - x)'),
 ]),

 dict(id='k13', kompetenz='3.3-2', stufe='kern', titel='Zuordnen: Grundform und Graph', rechner=False, lernen='p2', terme=False,
  auftrag='Welches Bild gehört zur Gleichung? Zwei Bilder bleiben übrig.', bild=BILD_GRUNDFORM, auswahl=list(GRUNDFORM), teile=[
  t(r'\(f(x) = x^3 - 3x - 1\)', 'Bild E', r'Grad \(3\), Leitkoeffizient \(1\): von links unten nach rechts oben, das zeigen A und E. Das konstante Glied entscheidet: \(f(0) = -1\).', 'bild_zu(GRUNDFORM, f)', f='x**3 - 3*x - 1'),
  t(r'\(f(x) = 1 - 3x^2 + x^4\)', 'Bild C', r'Der Leitterm ist \(x^4\), beide Enden zeigen nach oben. Das kommt nur in Bild C vor.', 'bild_zu(GRUNDFORM, f)', f='1 - 3*x**2 + x**4'),
  t(r'\(f(x) = 3x^2 - 1 - x^4\)', 'Bild F', r'Der Leitterm ist \(-x^4\), beide Enden zeigen nach unten, wie in D und F. Es gilt \(f(0) = -1\).', 'bild_zu(GRUNDFORM, f)', f='3*x**2 - 1 - x**4'),
  t(r'\(f(x) = 1 + 3x - x^3\)', 'Bild B', r'Der Leitterm ist \(-x^3\): von links oben nach rechts unten. Das kommt nur in Bild B vor.', 'bild_zu(GRUNDFORM, f)', f='1 + 3*x - x**3'),
 ]),

 dict(id='k14', kompetenz='3.3-2', stufe='kern', titel='Zuordnen: Welche Symmetrie?', rechner=False, lernen='p7', terme=False,
  auftrag=r'Wie liegt der Graph im Koordinatensystem? «Weder noch» heisst: weder achsensymmetrisch zur \(y\)-Achse noch punktsymmetrisch zum Ursprung.', auswahl=['achsensymmetrisch zur y-Achse', 'punktsymmetrisch zum Ursprung', 'weder noch'], teile=[
  t(r'\(f(x) = x^5 - 6x^3 + 2\)', 'weder noch', r'Die Exponenten \(5\) und \(3\) sind ungerade, die Konstante \(2 = 2x^0\) ist gerade. Gemischt heisst weder noch. Der Graph geht auch nicht durch den Ursprung: \(f(0) = 2\).', 'symm(f)', f='x**5 - 6*x**3 + 2'),
  t(r'\(f(x) = x(x^2 - 8)\)', 'punktsymmetrisch zum Ursprung', r'Ausmultipliziert \(x^3 - 8x\): nur ungerade Exponenten. Es gilt \(f(-x) = -f(x)\).', 'symm(f)', f='x*(x**2 - 8)'),
  t(r'\(f(x) = x^2(x - 3)(x + 3)\)', 'achsensymmetrisch zur y-Achse', r'Ausmultipliziert \(x^4 - 9x^2\): nur gerade Exponenten. Es gilt \(f(-x) = f(x)\). Auch die Nullstellen liegen symmetrisch: \(-3\), \(0\) und \(3\).', 'symm(f)', f='x**2*(x - 3)*(x + 3)'),
  t(r'\(f(x) = (x + 2)^3\)', 'weder noch', r'Ausmultipliziert \(x^3 + 6x^2 + 12x + 8\): gemischte Exponenten. Der Graph ist zwar punktsymmetrisch, aber zum Punkt \((-2 \mid 0)\), nicht zum Ursprung.', 'symm(f)', f='(x + 2)**3'),
 ]),

 dict(id='k15', kompetenz='3.3-2', stufe='kern', titel='Die andere Hälfte', rechner=False, lernen='p7', karo=60, terme=False, bild=BILD_HALB,
  auftrag=r'Von zwei Polynomfunktionen ist nur der Teil für \(x \geq 0\) gezeichnet. Übertrage ihn, ergänze den Graphen für \(x \lt 0\) und gib die Extrempunkte links der \(y\)-Achse an.', teile=[
  t(r'\(g\) hat nur gerade Exponenten.', r'Tiefpunkt \(T(-2 \mid -1)\)' + skizze('Kurve in Form eines W mit den tiefsten Punkten (−2 | −1) und (2 | −1) und der Spitze (0 | 1).', HALB_F, HALB_G, [dict(x=-2, y=-1, name='T', dx=0, dy=20), (0, 1), (2, -1)], einheit=(22, 22)),
    r'Der Graph ist achsensymmetrisch zur \(y\)-Achse. Jeder Punkt hat links sein Spiegelbild auf gleicher Höhe: Aus \((2 \mid -1)\) wird \((-2 \mid -1)\).', "punkt(-2, tief(lambda x: x**4/8 - x**2 + 1, 0, 4))", platz=0),
  t(r'\(u\) hat nur ungerade Exponenten.', r'Tiefpunkt \(T(-2 \mid -2)\)' + skizze('Kurve von links oben durch (−4 | 2) zum tiefsten Punkt (−2 | −2), durch den Ursprung zum höchsten Punkt (2 | 2) und durch (4 | −2).', HALB_F, HALB_U, [dict(x=-2, y=-2, name='T', dx=0, dy=20), (-4, 2), (0, 0), (2, 2), (4, -2)], einheit=(22, 22)),
    r'Der Graph ist punktsymmetrisch zum Ursprung. Aus \((2 \mid 2)\) wird \((-2 \mid -2)\) und aus \((4 \mid -2)\) wird \((-4 \mid 2)\). Aus dem Hochpunkt rechts wird links ein Tiefpunkt.', "punkt(-2, -hoch(lambda x: (12*x - x**3)/8, 0, 4))", platz=0),
 ]),

 dict(id='k16', kompetenz='3.3-2', stufe='kern', titel='Von der Produktform zur Skizze', rechner=False, lernen='p5', karo=65, lang=True, terme=False,
  auftrag='Skizziere den Graphen. Bestimme dazu die Nullstellen mit ihrer Vielfachheit, den Verlauf aussen und die verlangten Werte.', teile=[
  t(r'\(f(x) = -\frac{1}{4}x(x + 3)(x - 4)\), dazu \(f(-1)\) und \(f(2)\)', r'Nullstellen \(-3\), \(0\) und \(4\) (einfach), \(f(-1) = -2.5\), \(f(2) = 5\)' + skizze('Kurve von links oben, schneidet die x-Achse bei −3, 0 und 4, geht durch (−1 | −2.5) und (2 | 5) und läuft nach rechts unten.', (-5, 6, -4, 6), lambda x: -x * (x + 3) * (x - 4) / 4, [(-3, 0), (-1, -2.5), (0, 0), (2, 5), (4, 0)], einheit=(22, 20), text=(1, 2)),
    r'Drei einfache Nullstellen: \(-3\), \(0\) und \(4\). Der Graph schneidet dort die \(x\)-Achse.<br>Leitterm \(-\frac{1}{4}x^3\): links oben, rechts unten.\[ f(-1) = -\frac{1}{4} \cdot (-1) \cdot 2 \cdot (-5) = -2.5 \]\[ f(2) = -\frac{1}{4} \cdot 2 \cdot 5 \cdot (-2) = 5 \]', '(*ns(f), -(-1)*(-1 + 3)*(-1 - 4)/4, -2*(2 + 3)*(2 - 4)/4, nst(f) == [(-3, 1), (0, 1), (4, 1)])', f='-x*(x + 3)*(x - 4)/4', platz=15),
  t(r'\(f(x) = -\frac{1}{2}(x + 1)^2(x - 2)^2\), dazu \(f(1)\) und \(f(3)\)', r'Nullstellen \(-1\) und \(2\) (doppelt), \(f(1) = -2\), \(f(3) = -8\)' + skizze('Kurve in Form eines M: berührt die x-Achse bei −1 und 2 von unten, geht dazwischen durch (1 | −2) und rechts durch (3 | −8), beide Enden zeigen nach unten.', (-4, 5, -9, 2), lambda x: -(x + 1) ** 2 * (x - 2) ** 2 / 2, [(-1, 0), (1, -2), (2, 0), (3, -8)], einheit=(24, 18), text=(1, 2)),
    r'Zwei doppelte Nullstellen: \(-1\) und \(2\). Der Graph berührt dort die \(x\)-Achse.<br>Leitterm \(-\frac{1}{2}x^4\): Beide Enden zeigen nach unten. Der Graph liegt also nirgends über der \(x\)-Achse.\[ f(1) = -\frac{1}{2} \cdot 2^2 \cdot (-1)^2 = -2 \]\[ f(3) = -\frac{1}{2} \cdot 4^2 \cdot 1^2 = -8 \]', '(*ns(f), -(1 + 1)**2*(1 - 2)**2/2, -(3 + 1)**2*(3 - 2)**2/2, nst(f) == [(-1, 2), (2, 2)])', f='-(x + 1)**2*(x - 2)**2/2', platz=15),
  t(r'\(f(x) = \frac{1}{4}(x + 2)(x - 1)^3\), dazu \(f(-1)\) und \(f(2)\)', r'Nullstellen \(-2\) (einfach) und \(1\) (dreifach), \(f(-1) = -2\), \(f(2) = 1\)' + skizze('Kurve von links oben: schneidet die x-Achse bei −2, geht durch (−1 | −2), dann flach durch die x-Achse bei 1, durch (2 | 1) und nach rechts oben.', (-4, 5, -4, 5), lambda x: (x + 2) * (x - 1) ** 3 / 4, [(-2, 0), (-1, -2), (1, 0), (2, 1)], einheit=(24, 20), text=(1, 1)),
    r'\(-2\) ist einfach (schneiden), \(1\) ist dreifach (flach schneiden).<br>Leitterm \(\frac{1}{4}x^4\): Beide Enden zeigen nach oben.\[ f(-1) = \frac{1}{4} \cdot 1 \cdot (-2)^3 = -2 \]\[ f(2) = \frac{1}{4} \cdot 4 \cdot 1^3 = 1 \]', '(*ns(f), (-1 + 2)*(-1 - 1)**3/4, (2 + 2)*(2 - 1)**3/4, nst(f) == [(-2, 1), (1, 3)])', f='(x + 2)*(x - 1)**3/4', platz=15),
 ]),

 dict(id='k17', kompetenz='3.3-2', stufe='kern', titel='Von der Grundform zur Skizze', rechner=False, lernen='p5', karo=65, lang=True, terme=False,
  auftrag='Suche rechnerisch alle Nullstellen und skizziere den Graphen. Berechne so viele weitere Werte, wie du brauchst.', teile=[
  t(r'\(f(x) = -x^3 + 4x^2 - 4x\)', r'Nullstellen \(0\) (einfach) und \(2\) (doppelt)' + skizze('Kurve von links oben, schneidet die x-Achse bei 0, geht durch (1 | −1), berührt die x-Achse bei 2 und läuft durch (3 | −3) nach unten.', (-2, 5, -5, 4), lambda x: -x * (x - 2) ** 2, [(0, 0), (1, -1), (2, 0), (3, -3)], einheit=(28, 20), text=(1, 1)),
    r'\(-x\) ausklammern:\[ f(x) = -x(x^2 - 4x + 4) \]\[ f(x) = -x(x - 2)^2 \]Leitterm \(-x^3\): links oben, rechts unten. Bei \(0\) schneiden, bei \(2\) berühren.<br>Weitere Werte: \(f(1) = -1\) und \(f(3) = -3\)', '(0, 2, nst(f) == [(0, 1), (2, 2)])', f='-x**3 + 4*x**2 - 4*x', platz=15),
  t(r'\(f(x) = \frac{1}{4}x^4 - \frac{9}{4}x^2\)', r'Nullstellen \(-3\) und \(3\) (einfach), \(0\) (doppelt)' + skizze('Kurve in Form eines W: schneidet die x-Achse bei −3 und 3 und berührt sie bei 0 von unten.', (-5, 5, -6, 4), lambda x: x * x * (x * x - 9) / 4, [(-3, 0), (-2, -5), (0, 0), (2, -5), (3, 0)], einheit=(22, 19), text=(1, 2)),
    r'\(\frac{1}{4}x^2\) ausklammern:\[ f(x) = \frac{1}{4}x^2(x^2 - 9) \]\[ f(x) = \frac{1}{4}x^2(x + 3)(x - 3) \]Nur gerade Exponenten: Der Graph ist achsensymmetrisch zur \(y\)-Achse. Beide Enden zeigen nach oben, bei \(0\) berührt er die \(x\)-Achse.<br>Weitere Werte: \(f(1) = -2\) und \(f(2) = -5\), links gleich', '(-3, 3, 0, nst(f) == [(-3, 1), (0, 2), (3, 1)])', f='x**4/4 - 9*x**2/4', platz=15),
  t(r'\(f(x) = \frac{1}{4}x^4 - x^2 + 3\)', r'\(\mathbb{L} = \{\,\}\), der Graph hat keine Nullstellen' + skizze('Kurve in Form eines W, die ganz über der x-Achse liegt. Sie geht durch (−2 | 3), (0 | 3) und (2 | 3), dazwischen liegen die beiden tiefsten Punkte auf der Höhe 2.', (-5, 5, -2, 8), lambda x: x ** 4 / 4 - x * x + 3, [(-2, 3), (-1, 2.25), (0, 3), (1, 2.25), (2, 3)], einheit=(22, 19), text=(1, 2)),
    r'Die Gleichung \(f(x) = 0\) mit \(4\) multiplizieren:\[ x^4 - 4x^2 + 12 = 0 \]Das ist eine quadratische Gleichung für \(x^2\). Ihre Diskriminante \(16 - 48 = -32\) ist negativ, der Graph trifft die \(x\)-Achse nie.<br>Nur gerade Exponenten: achsensymmetrisch zur \(y\)-Achse, beide Enden zeigen nach oben. Der ganze Graph liegt also über der \(x\)-Achse.<br>Weitere Werte: \(f(0) = 3\), \(f(1) = 2.25\) und \(f(2) = 3\), links gleich', '(menge(*ns(f)), anz(f) == 0)', f='x**4/4 - x**2 + 3', platz=15),
 ]),

 dict(id='k18', kompetenz='3.3-2', stufe='kern', titel='Aussagen über den Verlauf', rechner=False, lernen='p8', lang=True,
  auftrag='Richtig oder falsch? Begründe oder gib ein Gegenbeispiel an.', teile=[
  t(r'Jede Polynomfunktion mit ungeradem Grad hat mindestens eine Nullstelle.', 'Richtig', r'Die beiden Enden zeigen in verschiedene Richtungen, eines nach oben und eines nach unten. Der Graph hat keine Lücken, also muss er die \(x\)-Achse irgendwo treffen.', 'all(anz(h) >= 1 for h in (lambda x: x**3 + 50, lambda x: -x**5 + x**2 - 9, lambda x: 2*x + 1, lambda x: x**7 + x + 1000))'),
  t(r'Eine Polynomfunktion vom Grad \(6\) kann sechs lokale Extremstellen haben.', 'Falsch', r'Es sind höchstens \(6 - 1 = 5\). Allgemein hat eine Polynomfunktion vom Grad \(n\) höchstens \(n - 1\) lokale Extremstellen.', '6 <= 6 - 1'),
  t(r'Jede Polynomfunktion vom Grad \(4\) hat ein globales Minimum.', 'Falsch', r'Das gilt nur bei positivem Leitkoeffizienten. Gegenbeispiel: \(f(x) = -x^4\) hat bei \(0\) das globale Maximum \(0\), die Werte fallen aussen beliebig tief.', 'min(-n**4 for n in range(40)) > -1000', f='-x**4'),
  t(r'Jede Polynomfunktion vom Grad \(3\) hat einen Hochpunkt und einen Tiefpunkt.', 'Falsch', r'Gegenbeispiel: \(f(x) = x^3 + 7x\) steigt überall, denn beide Summanden steigen. Grad \(3\) heisst nur: höchstens zwei Extremstellen, also zwei oder keine.', 'not all(f(k/10) < f((k + 1)/10) for k in range(-60, 60))', f='x**3 + 7*x'),
 ]),

 dict(id='k19', kompetenz='3.3-2', stufe='kern', titel='Über oder unter der Achse?', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Skizziere den Graphen grob, Nullstellen und Verlauf aussen genügen. Gib die Antwort in Intervallschreibweise an.', teile=[
  t(r'\(f(x) = (x + 6)(x + 2)(x - 3)\): Wo verläuft der Graph über der \(x\)-Achse?', r'\(\left]-6; -2\right[ \cup \left]3; +\infty\right[\)', r'Drei einfache Nullstellen, der Leitterm ist \(x^3\). Rechts von \(3\) liegt der Graph oben. Bei jeder einfachen Nullstelle wechselt das Vorzeichen:<br>rechts von \(3\) positiv, zwischen \(-2\) und \(3\) negativ, zwischen \(-6\) und \(-2\) positiv, links von \(-6\) negativ.'
    + NICHT_TREU + skizze('Kurve von links unten, schneidet die x-Achse bei −6, −2 und 3 und läuft nach rechts oben.', (-8, 5, -4, 4), lambda x: 0.07 * (x + 6) * (x + 2) * (x - 3), [(-6, 0), (-2, 0), (3, 0)], einheit=(20, 14), text=(2, 20)), "bereich('(x + 6)*(x + 2)*(x - 3) > 0')", f='(x + 6)*(x + 2)*(x - 3)', platz=14),
  t(r'\(f(x) = x^3 - 5x^2 - 6x\): Wo verläuft der Graph unter der \(x\)-Achse?', r'\(\left]-\infty; -1\right[ \cup \left]0; 6\right[\)', r'Zuerst zerlegen:\[ f(x) = x(x^2 - 5x - 6) \]\[ f(x) = x(x + 1)(x - 6) \]Der Leitterm ist \(x^3\), rechts von \(6\) liegt der Graph oben. Alle Nullstellen sind einfach, das Vorzeichen wechselt jedes Mal: negativ zwischen \(0\) und \(6\), positiv zwischen \(-1\) und \(0\), negativ links von \(-1\).'
    + NICHT_TREU + skizze('Kurve von links unten, schneidet die x-Achse bei −1, 0 und 6, liegt zwischen 0 und 6 darunter.', (-3, 8, -4, 4), lambda x: 0.07 * x * (x + 1) * (x - 6) * (1 + 6 / (1 + (x + 0.5) ** 2)), [(-1, 0), (0, 0), (6, 0)], einheit=(22, 15), text=(1, 20)), "bereich('x**3 - 5*x**2 - 6*x < 0')", f='x**3 - 5*x**2 - 6*x', platz=14),
  t(r'\(f(x) = -2(x - 1)^2(x - 5)\): Wo verläuft der Graph über der \(x\)-Achse?', r'\(\left]-\infty; 1\right[ \cup \left]1; 5\right[\)', r'Der Leitterm ist \(-2x^3\): Rechts von \(5\) liegt der Graph unten, links von \(5\) oben. Bei der doppelten Nullstelle \(1\) wechselt das Vorzeichen nicht. Dort berührt der Graph die \(x\)-Achse, darum gehört \(1\) nicht dazu.'
    + NICHT_TREU + skizze('Kurve von links oben, berührt die x-Achse bei 1 von oben, schneidet sie bei 5 und läuft nach rechts unten.', (-2, 7, -3, 4), lambda x: -0.25 * (x - 1) ** 2 * (x - 5), [(1, 0), (5, 0)], einheit=(24, 16), text=(1, 20)), "bereich('-2*(x - 1)**2*(x - 5) > 0')", f='-2*(x - 1)**2*(x - 5)', platz=14),
 ]),

 # ══ 3.3-2 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v3', kompetenz='3.3-1', stufe='vertiefung', titel='Eine Zahl entscheidet', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = x(x^2 - 6x + k)\) mit einer reellen Zahl \(k\). Für welche \(k\) hat \(f\) …', teile=[
  t('… genau eine Nullstelle?', r'\(k \gt 9\)', r'\(0\) ist immer eine Nullstelle. Die Klammer darf keine weitere liefern, ihre Diskriminante muss negativ sein:\[ 36 - 4k \lt 0 \]\[ k \gt 9 \]', "bereich('wie_viele(k) == 1', 'k')", werte=dict(k='9.5', f='lambda x: 0')),
  t('… genau zwei Nullstellen?', r'\(k = 0 \text{ oder } k = 9\)', r'Dafür gibt es zwei Möglichkeiten:<br>Die Klammer hat nur eine Nullstelle. Dann ist die Diskriminante null, \(k = 9\):\[ f(x) = x(x - 3)^2 \]Oder die Klammer hat ausser \(0\) nur eine weitere Nullstelle. Dann ist \(k = 0\):\[ f(x) = x(x^2 - 6x) = x^2(x - 6) \]', "bereich('wie_viele(k) == 2', 'k')", werte=dict(k=['0', '9'], f=['lambda x: x*(x - 3)**2', 'lambda x: x**2*(x - 6)'])),
  t('… genau drei Nullstellen?', r'\(\left]-\infty; 0\right[ \cup \left]0; 9\right[\)', r'Die Klammer braucht zwei verschiedene Nullstellen, also \(36 - 4k \gt 0\), das heisst \(k \lt 9\). Keine davon darf \(0\) sein, darum ist \(k = 0\) ausgenommen.', "bereich('wie_viele(k) == 3', 'k')", werte=dict(k=['5', '0'], f='lambda x: 0')),
 ]),

 dict(id='v4', kompetenz='3.3-2', stufe='vertiefung', titel='Immer, manchmal oder nie?', rechner=False, lernen='p8', lang=True,
  auftrag='Trifft die Aussage immer, manchmal oder nie zu? Begründe oder gib Beispiele an.', auswahl=['immer', 'manchmal', 'nie'], teile=[
  t(r'Das Produkt zweier Polynomfunktionen vom Grad \(3\) hat den Grad \(6\).', 'immer', r'Die Leitterme werden multipliziert: \(ax^3 \cdot bx^3 = abx^6\). Beide Leitkoeffizienten sind nicht null, also ist auch \(ab \neq 0\).', 'wie(*[grad(lambda x: (a*x**3 + x)*(b*x**3 - 2*x**2 + 1)) == 6 for a in (1, -2) for b in (-1, 3)])', werte=dict(a='2', b='3')),
  t(r'Die Summe zweier Polynomfunktionen vom Grad \(3\) hat den Grad \(3\).', 'manchmal', r'Meistens schon, aber die Leitterme können sich aufheben: \((x^3 + x^2) + (-x^3 + 5) = x^2 + 5\) hat nur den Grad \(2\).', 'wie(*[grad(lambda x: x**3 + x**2 + b*x**3 + 5) == 3 for b in (-1, 2, 5)])'),
  t(r'Hat eine Polynomfunktion Hoch- und Tiefpunkte, so liegt jeder Hochpunkt höher als jeder Tiefpunkt.', 'manchmal', r'Beim Grad \(3\) stimmt es immer. Ab Grad \(5\) gibt es Gegenbeispiele, zum Beispiel \(f(x) = \frac{1}{5}x^5 - \frac{5}{3}x^3 + 4x\):' + graph('Kurve von links unten nach rechts oben mit zwei Hochpunkten und zwei Tiefpunkten. Der Hochpunkt H bei −2 liegt tiefer als der Tiefpunkt T bei 2.', (-3, 3, -4, 4), [dict(f=lambda x: x ** 5 / 5 - 5 * x ** 3 / 3 + 4 * x, farbe=GRUEN)], [dict(x=-2, y=-16 / 15, name='H', dx=2, dy=20), dict(x=2, y=16 / 15, name='T', dx=0, dy=20)], einheit=(34, 22))
    + r'Der Hochpunkt \(H\) bei \(-2\) liegt auf der Höhe \(-1.07\), der Tiefpunkt \(T\) bei \(2\) auf der Höhe \(1.07\).', 'wie(hoch(lambda x: x**3 - 3*x, -2, 0) > tief(lambda x: x**3 - 3*x, 0, 2), hoch(lambda x: x**5/5 - 5*x**3/3 + 4*x, -2.5, -1) > tief(lambda x: x**5/5 - 5*x**3/3 + 4*x, 1, 2.5))', f='x**5/5 - 5*x**3/3 + 4*x'),
 ]),

 # ══ 3.3-3 Ausgezeichnete Stellen: Kern ════════════════════════════════════════════════════════════
 dict(id='k20', kompetenz='3.3-3', stufe='kern', titel='Hoch, tief und null', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_ABLESEN,
  auftrag=r'Gezeichnet ist der Graph von \(f(x) = \frac{1}{8}(x^3 - 3x^2 - 9x + 3)\). Die markierten Punkte liegen genau auf Gitterpunkten.', teile=[
  t('Gib den Hochpunkt und den Tiefpunkt an.', r'\(H(-1 \mid 1)\) und \(T(3 \mid -3)\)', r'Bei \(-1\) wechselt der Graph von steigend zu fallend, dort liegt der Hochpunkt. Bei \(3\) wechselt er von fallend zu steigend, dort liegt der Tiefpunkt.', '(punkt(hoch(f, -4, 2, True), hoch(f, -4, 2)), punkt(tief(f, 0, 6, True), tief(f, 0, 6)))', f='(x**3 - 3*x**2 - 9*x + 3)/8'),
  t('Hat die Funktion ein globales Maximum oder ein globales Minimum?', 'Nein, keines von beiden.', r'Der Grad ist ungerade. Rechts steigen die Werte über alle Grenzen, links fallen sie unter alle Grenzen. \(1\) ist nur das lokale Maximum: Schon \(f(6) \approx 7.1\) ist grösser.', '(f(6) > 1, f(-4) < -3)', f='(x**3 - 3*x**2 - 9*x + 3)/8'),
  t(r'Jetzt ist nur \(0 \leq x \leq 5\) erlaubt. Welches ist der grösste, welches der kleinste Wert, und wo?', r'Grösster Wert \(1\) bei \(x = 5\), kleinster Wert \(-3\) bei \(x = 3\)', r'Auf einem Intervall sind die Hoch- und Tiefpunkte und die beiden Ränder zu vergleichen:\[ f(0) = 0.375 \]\[ f(3) = -3 \]\[ f(5) = 1 \]Der Hochpunkt bei \(-1\) liegt ausserhalb. Der grösste Wert steht darum am Rand.', '(hoch(f, 0, 5), hoch(f, 0, 5, True), tief(f, 0, 5), tief(f, 0, 5, True))', f='(x**3 - 3*x**2 - 9*x + 3)/8', x=[5, 3]),
  t('Wie viele Nullstellen hat die Funktion, und zwischen welchen benachbarten ganzen Zahlen liegen sie?', r'Drei: zwischen \(-3\) und \(-2\), zwischen \(0\) und \(1\), zwischen \(4\) und \(5\)', r'Zwischen den ganzen Zahlen muss das Vorzeichen wechseln:\[ f(-3) = -3, \quad f(-2) = 0.125 \]\[ f(0) = 0.375, \quad f(1) = -1 \]\[ f(4) = -2.125, \quad f(5) = 1 \]Mehr als drei Nullstellen sind beim Grad \(3\) nicht möglich.', '(*[g for z in ns(f) for g in (floor(z), ceil(z))], len(ns(f)) == 3)', f='(x**3 - 3*x**2 - 9*x + 3)/8'),
 ]),

 dict(id='k21', kompetenz='3.3-3', stufe='kern', titel='Wie viele Lösungen?', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_HOEHE,
  auftrag=r'Gezeichnet ist der Graph von \(f(x) = -x^3 + 6x^2 - 9x + 3\) mit dem Tiefpunkt \(T(1 \mid -1)\) und dem Hochpunkt \(H(3 \mid 3)\).', teile=[
  t(r'Für welche Zahlen \(p\) hat die Gleichung \(f(x) = p\) genau drei Lösungen?', r'\(-1 \lt p \lt 3\)', r'Die Lösungen sind die Stellen, an denen die Horizontale auf der Höhe \(p\) den Graphen trifft. Dreimal trifft sie ihn nur, wenn sie über dem Tiefpunkt und unter dem Hochpunkt liegt.', "bereich('treffer(p) == 3', 'p')", f='-x**3 + 6*x**2 - 9*x + 3', werte=dict(p='1'), x=[2]),
  t(r'Für welche \(p\) hat sie genau zwei Lösungen?', r'\(p = -1 \text{ oder } p = 3\)', r'Auf der Höhe des Tiefpunkts oder des Hochpunkts berührt die Horizontale den Graphen an einer Stelle und schneidet ihn an einer anderen. Für alle übrigen \(p\) ausserhalb von \(\left[-1; 3\right]\) gibt es nur eine Lösung.', "bereich('treffer(p) == 2', 'p')", werte=dict(p=['-1', '3'])),
  t(r'Berechne alle Lösungen von \(f(x) = 3\).', r'\(\mathbb{L} = \{0; 3\}\)', r'\[ -x^3 + 6x^2 - 9x + 3 = 3 \]\[ -x(x^2 - 6x + 9) = 0 \]\[ -x(x - 3)^2 = 0 \]\(3\) ist eine doppelte Lösung: Dort berührt die Horizontale den Graphen im Hochpunkt.', 'menge(*ns(lambda x: f(x) - 3))', f='-x**3 + 6*x**2 - 9*x + 3'),
 ]),

 dict(id='k22', kompetenz='3.3-3', stufe='kern', titel='Alle besonderen Punkte', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag='Berechne die Nullstellen. Bestimme danach alle Hoch- und Tiefpunkte mit der Tabellenfunktion auf zwei Dezimalen.', teile=[
  t(r'\(f(x) = x^3 + x^2 - 12x\)', r'Nullstellen \(-4\), \(0\) und \(3\), Hochpunkt \(H(-2.36 \mid 20.75)\), Tiefpunkt \(T(1.69 \mid -12.60)\)',
    r'\[ f(x) = x(x^2 + x - 12) \]\[ f(x) = x(x + 4)(x - 3) \]Zwischen zwei Nullstellen liegt je ein Extrempunkt. ' + TAB + r'<br><b>Hochpunkt:</b> Mit Step \(1\) steht der grösste Wert zwischen \(-4\) und \(0\) bei \(-2\). Step \(0.1\) ab \(-3\): grösster Wert bei \(-2.4\). Step \(0.01\) ab \(-2.5\):\[ f(-2.37) \approx 20.7448 \]\[ f(-2.36) \approx 20.7453 \]\[ f(-2.35) \approx 20.7446 \]'
    r'<b>Tiefpunkt:</b> Step \(1\): Zwischen \(0\) und \(3\) steht der kleinste Wert bei \(2\). Step \(0.1\) ab \(1\): kleinster Wert bei \(1.7\). Step \(0.01\) ab \(1.6\):\[ f(1.68) \approx -12.5960 \]\[ f(1.69) \approx -12.5971 \]\[ f(1.70) = -12.597 \]', '(*ns(f), punkt(hoch(f, -4, 0, True), hoch(f, -4, 0)), punkt(tief(f, 0, 3, True), tief(f, 0, 3)))', f='x**3 + x**2 - 12*x', platz=60),
  t(r'\(f(x) = \frac{1}{2}x^4 - 5x^2 + 8\)', r'Nullstellen \(-2.83\), \(-1.41\), \(1.41\) und \(2.83\), Hochpunkt \(H(0 \mid 8)\), Tiefpunkte \(T_1(-2.24 \mid -4.50)\) und \(T_2(2.24 \mid -4.50)\)',
    r'Quadratisch in \(x^2\):\[ f(x) = \frac{1}{2}(x^4 - 10x^2 + 16) \]\[ f(x) = \frac{1}{2}(x^2 - 2)(x^2 - 8) \]\(x^2 = 2\) gibt \(x = \pm\sqrt{2} \approx \pm 1.41\), \(x^2 = 8\) gibt \(x = \pm\sqrt{8} \approx \pm 2.83\).<br>Der Graph ist achsensymmetrisch zur \(y\)-Achse, darum genügt die rechte Seite. ' + TAB + r'<br>Step \(1\) ab \(0\): \(8\), \(3.5\), \(-4\), \(3.5\). Der Tiefpunkt liegt zwischen \(1\) und \(3\). Step \(0.1\) ab \(1\): kleinster Wert bei \(2.2\). Step \(0.01\) ab \(2.1\):\[ f(2.23) \approx -4.4996 \]\[ f(2.24) \approx -4.4998 \]\[ f(2.25) \approx -4.4980 \]'
    r'Der Tiefpunkt links hat dieselbe Höhe. Bei \(0\) liegt der Hochpunkt: \(f(0) = 8\), und auf beiden Seiten sind die Werte kleiner.', '(*ns(f), punkt(0, hoch(f, -1, 1)), punkt(tief(f, -4, 0, True), tief(f, -4, 0)), punkt(tief(f, 0, 4, True), tief(f, 0, 4)))', f='x**4/2 - 5*x**2 + 8', x=['sqrt(2)', 'sqrt(8)'], platz=60),
 ]),

 dict(id='k23', kompetenz='3.3-3', stufe='kern', titel='Was die Tabelle zeigt', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Die Tabellenfunktion hat für \(f(x) = x^3 - 5x^2 + 3x + 5\) diese Werte gerechnet:' + tabelle(['−1', '0', '1', '2', '3', '4', '5'], ['−4', '5', '4', '−1', '−4', '1', '20']), teile=[
  t('In welchem Bereich der Tabelle liegt der Hochpunkt? Bestimme seine Stelle auf eine Dezimale.', r'Zwischen \(-1\) und \(1\), Stelle \(0.3\)', r'Bei \(0\) steht ein grösserer Wert als bei den Nachbarn \(-1\) und \(1\). Dazwischen liegt also ein Hochpunkt, links oder rechts von \(0\). (Bei \(5\) ist der Wert noch grösser, dort kehrt der Graph aber nicht um.) Start \(-1\), Step \(0.1\):\[ f(0.2) = 5.408 \]\[ f(0.3) = 5.477 \]\[ f(0.4) = 5.464 \]', '(-1, 1, hoch(f, -1, 1, True))', f='x**3 - 5*x**2 + 3*x + 5'),
  t(r'Für \(g(x) = 16x^3 - 8x^2 - 15x + 9\) liefert Step \(1\) ab \(-1\) die Werte \(0\), \(9\), \(2\) und \(75\). Jemand sagt: «\(-1\) ist die einzige Nullstelle.» Prüfe mit Step \(0.25\).', r'Das stimmt nicht: \(0.75\) ist auch eine Nullstelle, und zwar eine doppelte.', r'Mit Step \(0.25\) steht bei \(0.75\) der Wert \(0\):\[ g(0.5) = 1.5 \]\[ g(0.75) = 0 \]\[ g(1) = 2 \]Auf beiden Seiten ist \(g\) positiv, der Graph berührt die \(x\)-Achse nur. Mit Step \(1\) sieht man das nicht, weil das Vorzeichen nicht wechselt. Kontrolle:\[ g(x) = (x + 1)(4x - 3)^2 \]',
    '(ns(g)[1], nst(g) == [(-1, 1), (0.75, 2)])', g='16*x**3 - 8*x**2 - 15*x + 9'),
 ]),

 dict(id='k24', kompetenz='3.3-3', stufe='kern', titel='Der dritte Schnittpunkt', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Berechne die gesuchten Schnittpunkte.', teile=[
  t(r'Die Graphen von \(f(x) = x^3 + 2x^2 - 14x - 5\) und \(g(x) = -3x + 7\) schneiden sich an den Stellen \(-1\) und \(3\). Wo noch?', r'\(S(-4 \mid 19)\)', r'Gleichsetzen und alles auf eine Seite bringen:\[ x^3 + 2x^2 - 11x - 12 = 0 \]Zwei Lösungen sind bekannt, also zwei Faktoren: \((x + 1)(x - 3) = x^2 - 2x - 3\). Der dritte Faktor heisst \(x + r\). Das konstante Glied verlangt \(-3r = -12\), also \(r = 4\):\[ (x + 1)(x - 3)(x + 4) = 0 \]Dritte Stelle \(-4\), Höhe \(g(-4) = 12 + 7 = 19\).',
    '(punkt(-4, g(-4)), ns(lambda x: f(x) - g(x)) == [-4, -1, 3])', f='x**3 + 2*x**2 - 14*x - 5', g='-3*x + 7', werte=dict(r='4'), x=[-4, -1, 3]),
  t(r'Bestimme alle Schnittpunkte der Graphen von \(f(x) = \frac{1}{2}x^3 - 3x^2 + 4x + 1\) und \(p(x) = \frac{1}{2}x^2 - x + 1\).', r'\(A(0 \mid 1)\), \(B(2 \mid 1)\) und \(C(5 \mid 8.5)\)', r'Gleichsetzen, alles auf eine Seite bringen und mit \(2\) multiplizieren:\[ \frac{1}{2}x^3 - \frac{7}{2}x^2 + 5x = 0 \]\[ x^3 - 7x^2 + 10x = 0 \]\[ x(x - 2)(x - 5) = 0 \]Höhen mit der einfacheren Gleichung:\[ p(0) = 1 \]\[ p(2) = 2 - 2 + 1 = 1 \]\[ p(5) = 12.5 - 5 + 1 = 8.5 \]',
    '(punkt(0, p(0)), punkt(2, p(2)), punkt(5, p(5)), ns(lambda x: f(x) - p(x)) == [0, 2, 5])', f='x**3/2 - 3*x**2 + 4*x + 1', werte=dict(p='lambda x: x**2/2 - x + 1'), x=[0, 2, 5]),
  t(r'Der Graph von \(f(x) = (x + 2)(x - 1)(x - 5)\) schneidet die \(y\)-Achse im Punkt \(P\). Die Gerade durch \(P\) und \(N(5 \mid 0)\) schneidet ihn noch in einem dritten Punkt \(S\). Berechne \(S\).', r'\(S(-1 \mid 12)\)', r'\(f(0) = 2 \cdot (-1) \cdot (-5) = 10\), also \(P(0 \mid 10)\). Die Gerade durch \(P\) und \(N\) hat die Steigung \(-2\): \(y = -2x + 10 = -2(x - 5)\)<br>Beide Terme enthalten den Faktor \(x - 5\). Er gehört zur bekannten Stelle \(5\):\[ (x + 2)(x - 1)(x - 5) = -2(x - 5) \]Für \(x \neq 5\) darf man durch \(x - 5\) teilen:\[ (x + 2)(x - 1) = -2 \]\[ x^2 + x = 0 \]\[ x(x + 1) = 0 \]'
    r'\(x = 0\) gehört zu \(P\), neu ist \(x = -1\) mit der Höhe \(2 + 10 = 12\).', '(punkt(-1, f(-1)), ns(lambda x: f(x) - (10 - 2*x)) == [-1, 0, 5])', f='(x + 2)*(x - 1)*(x - 5)', werte=dict(P='punkt(0, 10)', N='punkt(5, 0)', y='-2*x + 10'), x=[0, -1, 5]),
 ]),

 dict(id='k25', kompetenz='3.3-3', stufe='kern', titel='Bis es passt', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Die Funktion \(f(x) = x^3 + 3x^2 - 9x\) hat den Hochpunkt \(H(-3 \mid 27)\) und den Tiefpunkt \(T(1 \mid -5)\).', teile=[
  t(r'Der Graph wird nach oben oder unten verschoben. Bei welchen Verschiebungen hat die neue Funktion genau zwei Nullstellen?', r'Um \(5\) nach oben oder um \(27\) nach unten', r'Genau zwei Nullstellen gibt es, wenn der Graph die \(x\)-Achse an einer Stelle berührt. Dann liegt der Tiefpunkt oder der Hochpunkt auf der Achse. Der Tiefpunkt liegt auf der Höhe \(-5\), er muss um \(5\) steigen. Der Hochpunkt muss um \(27\) sinken.', '(5, 27, anz(lambda x: f(x) + 5) == 2, anz(lambda x: f(x) - 27) == 2)', f='x**3 + 3*x**2 - 9*x'),
  t(r'Nimm die Verschiebung nach oben aus a). Schreib die neue Funktion in der Produktform.', r'\(y = (x - 1)^2(x + 5)\)', r'Der Tiefpunkt liegt jetzt auf der \(x\)-Achse, \(1\) ist eine doppelte Nullstelle. Der Leitkoeffizient ist \(1\):\[ x^3 + 3x^2 - 9x + 5 = (x - 1)^2(x + r) \]Das konstante Glied rechts ist \((-1)^2 \cdot r = r\), also \(r = 5\).<br>Kontrolle: \((x^2 - 2x + 1)(x + 5) = x^3 + 3x^2 - 9x + 5\)', 'f(x) + 5', f='x**3 + 3*x**2 - 9*x', werte=dict(y='x**3 + 3*x**2 - 9*x + 5', r='5')),
  t(r'Der Graph von \(f\) wird mit dem Faktor \(k \gt 0\) in \(y\)-Richtung gestaucht. Danach liegt der Hochpunkt \(8\) höher als der Tiefpunkt. Wie gross ist \(k\)?', r'\(k = \frac{1}{4}\)', r'Vorher beträgt der Höhenunterschied \(27 - (-5) = 32\). Alle Höhen werden mit \(k\) multipliziert, also auch der Unterschied:\[ 32k = 8 \]\[ k = \frac{1}{4} \]', '8/(hoch(f, -4, 0) - tief(f, 0, 3))', f='x**3 + 3*x**2 - 9*x'),
 ]),

 dict(id='k26', kompetenz='3.3-3', stufe='kern', titel='Zwei Graphen im Vergleich', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag='Vergleiche die Graphen von \\(f\\) und \\(g\\).', teile=[
  t(r'\(f(x) = -x^3 + 5x^2\) und \(g(x) = 2x^2 - 4x\): Zwischen den Schnittstellen \(0\) und \(4\) verläuft \(f\) über \(g\). An welcher Stelle ist der vertikale Abstand am grössten, und wie gross ist er? Runde auf zwei Dezimalen.', r'Bei \(x \approx 2.53\), Abstand \(13.13\)', r'Der vertikale Abstand ist die Differenz der Höhen:\[ d(x) = f(x) - g(x) \]\[ d(x) = -x^3 + 3x^2 + 4x \]' + TAB + r'<br>Step \(1\) ab \(0\): \(0\), \(6\), \(12\), \(12\), \(0\). Der grösste Abstand liegt zwischen den gleich hohen Werten bei \(2\) und \(3\).<br>Step \(0.1\) ab \(2\): grösster Wert bei \(2.5\). Step \(0.01\) ab \(2.4\):\[ d(2.52) \approx 13.1282 \]\[ d(2.53) \approx 13.1284 \]\[ d(2.54) \approx 13.1277 \]', '(hoch(lambda x: f(x) - g(x), 0, 4, True), hoch(lambda x: f(x) - g(x), 0, 4), ns(lambda x: f(x) - g(x)) == [-1, 0, 4])', f='-x**3 + 5*x**2', g='2*x**2 - 4*x', werte=dict(d='lambda x: -x**3 + 3*x**2 + 4*x'), x=[2.53]),
  t(r'Der Graph von \(g(x) = 2x^3 - x^2 + 3x\) wird um \(v\) in \(y\)-Richtung verschoben, bis er den Graphen von \(f(x) = 2x^3 - x\) genau in einem Punkt berührt. Bestimme \(v\) und den Berührpunkt.', r'\(v = -4\), Berührpunkt \(B(2 \mid 14)\)', r'Gemeinsame Stellen der Graphen von \(f\) und \(g + v\):\[ 2x^3 - x^2 + 3x + v = 2x^3 - x \]Die dritten Potenzen heben sich auf:\[ x^2 - 4x - v = 0 \]Berühren heisst, dass diese Gleichung genau eine (doppelte) Lösung hat. Die Diskriminante ist null:\[ 16 + 4v = 0 \]\[ v = -4 \]Dann ist \(x^2 - 4x + 4 = (x - 2)^2\), die Stelle ist \(2\) und die Höhe \(f(2) = 16 - 2 = 14\).', '(-4, punkt(2, f(2)), nst(lambda x: f(x) - g(x) + 4) == [(2, 2)])', f='2*x**3 - x', g='2*x**3 - x**2 + 3*x', x=[2]),
 ]),

 dict(id='k27', kompetenz='3.3-3', stufe='kern', titel='Ein Blech wird zur Wanne', rechner=False, lernen='p10', lang=True, terme=False, bild=karton(),
  auftrag=r'Aus einem rechteckigen Blech werden an den Ecken vier Quadrate der Seite \(x\) (in cm) ausgeschnitten. Dann werden die Ränder hochgebogen. Die offene Wanne hat das Volumen \(V(x) = 4x^3 - 180x^2 + 2000x\) in \(\text{cm}^3\).', teile=[
  t('Wie lang und wie breit war das Blech?', r'\(50\,\text{cm}\) lang und \(40\,\text{cm}\) breit', r'Das Volumen ist Höhe mal Länge mal Breite des Bodens, also \(x\) mal zwei Klammern. Zerlegen:\[ V(x) = 4x(x^2 - 45x + 500) \]\[ V(x) = 4x(x - 20)(x - 25) \]Auf jeder Seite des Blechs fällt zweimal \(x\) weg. Den Faktor \(4 = (-2) \cdot (-2)\) auf die Klammern verteilen:\[ V(x) = x(40 - 2x)(50 - 2x) \]Ohne Ausschnitt (\(x = 0\)) messen die Seiten \(40\) und \(50\).', '(2*ns(lambda x: 4*x**3 - 180*x**2 + 2000*x)[2], 2*ns(lambda x: 4*x**3 - 180*x**2 + 2000*x)[1])', werte=dict(V='lambda x: 4*x**3 - 180*x**2 + 2000*x', x=['x', '0']), platz=26),
  t(r'Welche Werte von \(x\) sind sinnvoll?', r'\(0 \lt x \lt 20\)', r'Alle Seiten müssen positiv sein. Die kürzere Seite setzt die Grenze:\[ 40 - 2x \gt 0 \]\[ x \lt 20 \]Zwischen \(20\) und \(25\) wäre \(V(x)\) negativ. Rechts von \(25\) wären beide Klammern negativ und das Produkt wieder positiv, eine solche Wanne gibt es aber nicht.', "bereich('x > 0 and 40 - 2*x > 0 and 50 - 2*x > 0')", werte=dict(V='lambda x: 1'), platz=26),
  t(r'Bei \(x = 5\) fasst die Wanne genau \(6\) Liter. Bei welchem anderen sinnvollen \(x\) auch?', r'\(x = 10\), also \(10\,\text{cm}\)', r'\(6\) Liter sind \(6000\,\text{cm}^3\):\[ 4x^3 - 180x^2 + 2000x = 6000 \]\[ x^3 - 45x^2 + 500x - 1500 = 0 \]Die Lösung \(5\) ist bekannt, also den Faktor \(x - 5\) abspalten:\[ (x - 5)(x^2 - 40x + 300) = 0 \]\[ (x - 5)(x - 10)(x - 30) = 0 \]\(30\) liegt nicht zwischen \(0\) und \(20\).<br>Probe: \(V(10) = 10 \cdot 20 \cdot 30 = 6000\)', '([z for z in ns(lambda x: x*(40 - 2*x)*(50 - 2*x) - 6000) if 0 < z < 20 and z != 5][0], 10)', werte=dict(V='lambda x: 4*x**3 - 180*x**2 + 2000*x', x=['5', '10']), platz=26),
 ]),

 # ══ 3.3-3 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v5', kompetenz='3.3-3', stufe='vertiefung', titel='Genau statt gerundet', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'\(x\) kommt nur als \(x^4\) und \(x^2\) vor. Bestimme alle Hoch- und Tiefpunkte exakt, ohne Tabelle. Tipp: Ergänze quadratisch.', teile=[
  t(r'\(f(x) = x^4 - 6x^2 + 2\)', r'Tiefpunkte \(T_1(-\sqrt{3} \mid -7)\) und \(T_2(\sqrt{3} \mid -7)\), Hochpunkt \(H(0 \mid 2)\)', r'Quadratische Ergänzung in \(x^2\):\[ f(x) = (x^2 - 3)^2 - 9 + 2 \]\[ f(x) = (x^2 - 3)^2 - 7 \]Ein Quadrat ist nie negativ. Der kleinste Wert ist \(-7\), er wird erreicht für \(x^2 = 3\), also bei \(x = \pm\sqrt{3}\).<br>Zwischen den beiden Tiefpunkten muss ein Hochpunkt liegen. Wegen der Symmetrie liegt er auf der \(y\)-Achse: \(f(0) = 2\)', '(punkt(-sqrt(3), f(sqrt(3))), punkt(sqrt(3), f(sqrt(3))), punkt(0, f(0)), gleich(tief(f, 0, 5), -7, 1e-6))', f='x**4 - 6*x**2 + 2', x=['sqrt(3)']),
  t(r'\(f(x) = -\frac{1}{2}x^4 + 4x^2 - 3\)', r'Hochpunkte \(H_1(-2 \mid 5)\) und \(H_2(2 \mid 5)\), Tiefpunkt \(T(0 \mid -3)\)', r'\[ f(x) = -\frac{1}{2}(x^4 - 8x^2) - 3 \]\[ f(x) = -\frac{1}{2}(x^2 - 4)^2 + 8 - 3 \]\[ f(x) = -\frac{1}{2}(x^2 - 4)^2 + 5 \]Vom Wert \(5\) wird etwas abgezogen, das nie negativ ist. Der grösste Wert ist \(5\) für \(x^2 = 4\), also bei \(-2\) und \(2\). Dazwischen liegt auf der \(y\)-Achse der Tiefpunkt: \(f(0) = -3\)', '(punkt(-2, f(2)), punkt(2, f(2)), punkt(0, f(0)), gleich(hoch(f, 0, 5), 5, 1e-6))', f='-x**4/2 + 4*x**2 - 3', x=[2]),
 ]),

 dict(id='z2', kompetenz='3.3-3', stufe='zusatz', titel='Die Spur der Tiefpunkte', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Für jede Zahl \(k \gt 0\) gibt es eine Funktion \(y = x^3 - 3k^2x\).', teile=[
  t(r'Bestimme den Tiefpunkt für \(k = 1\), \(k = 2\) und \(k = 3\) mit der Tabellenfunktion. Alle Koordinaten sind ganzzahlig. Auf welcher Kurve scheinen die Tiefpunkte zu liegen?', r'\(T_1(1 \mid -2)\), \(T_2(2 \mid -16)\), \(T_3(3 \mid -54)\). Vermutung: \(y = -2x^3\)', r'Die drei Funktionen heissen \(x^3 - 3x\), \(x^3 - 12x\) und \(x^3 - 27x\). Die Tabelle mit Start \(0\) und Step \(1\) zeigt die kleinsten Werte bei \(1\), \(2\) und \(3\), feinere Schritte ändern daran nichts.<br>Geteilt durch \(-2\) sind die Höhen \(1\), \(8\) und \(27\). Das sind die dritten Potenzen der Stellen.', '(punkt(1, tief(lambda x: x**3 - 3*x, 0, 5)), punkt(2, tief(lambda x: x**3 - 12*x, 0, 5)), punkt(3, tief(lambda x: x**3 - 27*x, 0, 6)), -2*x**3)', werte=dict(k=['1', '2', '3'], y='-2*x**3')),
  t(r'Beweise für jedes \(k \gt 0\): An der Stelle \(k\) liegt ein Tiefpunkt. Tipp: Zerlege \(x^3 - 3k^2x + 2k^3\) in Linearfaktoren.', r'Tiefpunkt \(T(k \mid -2k^3)\)', r'\(k\) ist eine Nullstelle, denn \(k^3 - 3k^3 + 2k^3 = 0\). Abspalten und weiter zerlegen:\[ x^3 - 3k^2x + 2k^3 = (x - k)(x^2 + kx - 2k^2) \]\[ x^3 - 3k^2x + 2k^3 = (x - k)^2(x + 2k) \]Für \(x \gt -2k\) ist die rechte Seite nie negativ. Dort gilt also:\[ x^3 - 3k^2x \geq -2k^3 \]Gleichheit gibt es nur bei \(x = k\). In der Umgebung von \(k\) ist \(-2k^3\) damit der kleinste Wert.', '(punkt(k, -2*k**3), gleich(x**3 - 3*k**2*x + 2*k**3, (x - k)**2*(x + 2*k)))', werte=dict(y='x**3 - 3*k**2*x', x=['x', 'k'])),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.3-1, 3.3-3', stufe='anwendung', niveau='einfach', titel='Betrieb im Hallenbad', rechner=True, lernen='p6', lang=True, terme=False, unbekannte='t',
  auftrag=r'Ein Hallenbad ist von \(9\) bis \(21\) Uhr offen. \(N(t) = a \cdot t^2(12 - t)\) beschreibt näherungsweise, wie viele Personen \(t\) Stunden nach dem Öffnen im Bad sind. Um \(15\) Uhr sind es \(270\).', teile=[
  t(r'Bestimme \(a\).', r'\(a = 1.25\)', r'\(15\) Uhr heisst \(t = 6\):\[ 270 = a \cdot 6^2 \cdot (12 - 6) \]\[ 270 = 216a \]\[ a = 1.25 \]', '270/(6**2*(12 - 6))', werte=dict(N='lambda t: 1.25*t**2*(12 - t)', t='6')),
  t('Um welche Zeit ist am meisten Betrieb, und wie viele Personen sind dann im Bad? Rechne mit ganzen Stunden.', r'Um \(17\) Uhr, \(320\) Personen', TAB + r' Der Rechner nimmt \(x\) statt \(t\).<br>Start \(0\), Step \(1\):\[ N(7) = 306.25 \]\[ N(8) = 320 \]\[ N(9) = 303.75 \]\(t = 8\) entspricht \(17\) Uhr.', '(9 + max(range(13), key=lambda t: t**2*(12 - t)), max(270/216*t**2*(12 - t) for t in range(13)))', werte=dict(N='lambda t: 1.25*t**2*(12 - t)', t='8')),
  t(r'Der Graph berührt bei \(0\) die \(t\)-Achse und schneidet sie bei \(12\). Was bedeutet das für den Betrieb, und warum gilt das Modell nur für \(0 \leq t \leq 12\)?', r'Am Morgen füllt sich das Bad langsam, am Abend leert es sich rasch. Ausserhalb von \(0 \leq t \leq 12\) ist das Bad geschlossen.', r'\(0\) ist eine doppelte Nullstelle, der Graph beginnt flach: In der ersten Stunde kommen nur wenige, \(N(1) = 13.75\). Die Nullstelle \(12\) ist einfach, der Graph fällt dort steil: Eine Stunde vor Schluss sind noch rund \(150\) Personen da, \(N(11) = 151.25\). Für \(t \gt 12\) wären die Werte negativ, das gibt es nicht.', "(bereich('0 <= t and t <= 12', 't'), gleich(270/216*1*11, 13.75), gleich(270/216*121*1, 151.25))", werte=dict(N='lambda t: 1.25*t**2*(12 - t)', t=['13', '5'])),
 ]),

 dict(id='a2', kompetenz='3.3-1, 3.3-2, 3.3-3', stufe='anwendung', niveau='mittel', titel='Welle aus Beton', rechner=True, lernen='p11', lang=True, terme=False, bild=BILD_PUMP,
  auftrag=r'In einem Park steht eine \(10\,\text{m}\) lange Welle aus Beton zum Sitzen und Klettern. Ihr Profil ist \(h(x) = 0.006x(x - 5)^2(10 - x)\) für \(0 \leq x \leq 10\), \(x\) und \(h\) in Metern. Das Bild ist überhöht gezeichnet.', teile=[
  t(r'Wo ist die Welle auf Bodenhöhe? Trifft das Profil dort schräg oder horizontal auf den Boden? Begründe.', r'Bei \(0\) und \(10\) schräg, bei \(5\) horizontal', r'Die Nullstellen stehen in den Faktoren. Bei \(0\) und \(10\) sind sie einfach, dort trifft das Profil schräg auf den Boden. Die Nullstelle \(5\) ist doppelt: Der Graph berührt die \(x\)-Achse und ist dort horizontal.', '(*[z for z, m in nst(lambda x: x*(x - 5)**2*(10 - x)) if m == 1], *[z for z, m in nst(lambda x: x*(x - 5)**2*(10 - x)) if m == 2])'),
  t('Wie hoch sind die beiden Buckel, und wo liegen ihre höchsten Punkte? Gib die Stellen auf eine Dezimale und die Höhe auf Zentimeter genau an.', r'Bei \(1.5\,\text{m}\) und bei \(8.5\,\text{m}\), beide \(0.94\,\text{m}\) hoch', TAB + r'<br>Step \(1\) ab \(0\): \(0\), \(0.864\), \(0.864\), \(0.504\), \(0.144\), \(0\). Der höchste Punkt liegt zwischen den gleich hohen Werten bei \(1\) und \(2\). Step \(0.1\) ab \(1\):\[ h(1.4) \approx 0.936 \]\[ h(1.5) \approx 0.937 \]\[ h(1.6) \approx 0.932 \]Das Profil ist symmetrisch zur Stelle \(5\): Der zweite Buckel liegt bei \(10 - 1.5 = 8.5\) und ist gleich hoch.', '(hoch(lambda x: 0.006*x*(x - 5)**2*(10 - x), 0, 5, True), hoch(lambda x: 0.006*x*(x - 5)**2*(10 - x), 5, 10, True), hoch(lambda x: 0.006*x*(x - 5)**2*(10 - x), 0, 5))', werte=dict(h='lambda x: 0.006*x*(x - 5)**2*(10 - x)')),
  t(r'Auf dem ersten Buckel wird der Teil, der höher als \(0.5\,\text{m}\) ist, rot gestrichen. Von wo bis wo reicht die Farbe, auf eine Dezimale?', r'Von \(0.4\,\text{m}\) bis \(3.0\,\text{m}\)', r'Gesucht sind die Stellen, an denen das Profil \(0.5\,\text{m}\) hoch ist. Tabelle mit Step \(0.1\):\[ h(0.4) \approx 0.488, \quad h(0.5) \approx 0.577 \]\[ h(3.0) = 0.504, \quad h(3.1) \approx 0.463 \]Links liegt die Stelle zwischen \(0.4\) und \(0.5\), rechts zwischen \(3.0\) und \(3.1\). In der Mitte entscheiden:\[ h(0.45) \approx 0.534 \gt 0.5 \]\[ h(3.05) \approx 0.484 \lt 0.5 \]Beide Stellen liegen näher bei der kleineren Zahl.', '(nullstellen(lambda x: 0.006*x*(x - 5)**2*(10 - x) - 0.5, 0, 1.4)[0], nullstellen(lambda x: 0.006*x*(x - 5)**2*(10 - x) - 0.5, 1.5, 5)[0])', werte=dict(h='lambda x: 0.006*x*(x - 5)**2*(10 - x)')),
 ]),

 dict(id='a3', kompetenz='3.3-1, 3.3-3', stufe='anwendung', niveau='mittel', titel='Griffe aus dem 3D-Drucker', rechner=True, lernen='p10', lang=True, terme=False,
  auftrag=r'Eine Firma druckt \(x\) Tausend Möbelgriffe pro Monat und verkauft sie für \(24\) CHF das Stück. Die Kosten betragen \(K(x) = x^3 - 9x^2 + 30x + 16\) (in Tausend CHF).', teile=[
  t(r'Stelle den Gewinn \(G(x)\) in Tausend CHF auf.', r'\(G(x) = -x^3 + 9x^2 - 6x - 16\)', r'\(x\) Tausend Stück zu \(24\) CHF bringen \(24x\) Tausend CHF ein. Gewinn ist Einnahmen minus Kosten:\[ G(x) = 24x - (x^3 - 9x^2 + 30x + 16) \]\[ G(x) = -x^3 + 9x^2 - 6x - 16 \]Das Minus gilt für alle Summanden der Kosten.', '24*x - (x**3 - 9*x**2 + 30*x + 16)', werte=dict(G='lambda x: 24*x - (x**3 - 9*x**2 + 30*x + 16)', K='lambda x: x**3 - 9*x**2 + 30*x + 16')),
  t(r'Bei \(2000\) Stück ist der Gewinn genau null. Bei welchen Stückzahlen macht die Firma Gewinn?', r'Zwischen \(2000\) und \(8000\) Stück', r'\(2\) ist eine Nullstelle von \(G\). Den Faktor \(x - 2\) abspalten:\[ G(x) = -(x^3 - 9x^2 + 6x + 16) \]\[ G(x) = -(x - 2)(x^2 + px + q) \]\(p - 2 = -9\) gibt \(p = -7\), \(-2q = 16\) gibt \(q = -8\). Kontrolle: \(q - 2p = -8 + 14 = 6\)\[ G(x) = -(x - 2)(x - 8)(x + 1) \]\(-1\) ist keine Stückzahl. Der Leitkoeffizient ist negativ, rechts von \(8\) ist \(G\) negativ. Zwischen \(2\) und \(8\) ist der Gewinn positiv.', '(1000*ns(lambda x: 24*x - (x**3 - 9*x**2 + 30*x + 16))[1], 1000*ns(lambda x: 24*x - (x**3 - 9*x**2 + 30*x + 16))[2])', werte=dict(G='lambda x: -x**3 + 9*x**2 - 6*x - 16', p='-7', q='-8')),
  t('Bei welcher Stückzahl ist der Gewinn am grössten, auf hundert Stück genau, und wie gross ist er, auf ganze tausend Franken?', r'Bei \(5600\) Stück, rund \(57\,000\) CHF', TAB + r'<br>Step \(1\) ab \(2\): \(G(5) = 54\), \(G(6) = 56\), \(G(7) = 40\). Der grösste Wert liegt zwischen \(5\) und \(7\). Step \(0.1\) ab \(5\):\[ G(5.5) = 56.875 \]\[ G(5.6) = 57.024 \]\[ G(5.7) = 57.017 \]\(5.6\) Tausend sind \(5600\) Stück, der Gewinn beträgt rund \(57\) Tausend CHF.', '(1000*max((k/10 for k in range(20, 81)), key=lambda x: 24*x - (x**3 - 9*x**2 + 30*x + 16)), 1000*round(hoch(lambda x: 24*x - (x**3 - 9*x**2 + 30*x + 16), 2, 8)))', werte=dict(G='lambda x: -x**3 + 9*x**2 - 6*x - 16')),
 ]),

 dict(id='a4', kompetenz='3.3-2, 3.3-3', stufe='anwendung', niveau='mittel', titel='Auf der Loipe', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Eine Langlaufloipe ist \(6\,\text{km}\) lang. \(x\) Kilometer nach dem Start liegt sie auf der Höhe \(h(x) = 8x^3 - 75x^2 + 180x + 1100\) (in Metern über Meer).', teile=[
  t('Auf welcher Höhe liegen der Start und das Ziel?', r'Start \(1100\,\text{m}\), Ziel \(1208\,\text{m}\)', r'Der Start liegt bei \(x = 0\), das Ziel bei \(x = 6\):\[ h(0) = 1100 \]\[ h(6) = 1728 - 2700 + 1080 + 1100 = 1208 \]', '(8*0 + 1100, 8*6**3 - 75*6**2 + 180*6 + 1100)', werte=dict(h=LOIPE, x=['0', '6'])),
  t('Wo liegt der höchste, wo der tiefste Punkt der Loipe? Gib die Stelle auf hundert Meter und die Höhe auf Meter genau an. Wie viele Höhenmeter fährt man vom höchsten Punkt in die Senke hinunter?', r'Höchster Punkt bei \(1.6\,\text{km}\) auf \(1229\,\text{m}\), tiefster Punkt am Start auf \(1100\,\text{m}\); hinunter sind es \(109\) Höhenmeter',
    TAB + r'<br>Start \(0\), Step \(1\): \(1100\), \(1213\), \(1224\), \(1181\), \(1132\), \(1125\), \(1208\)<br>Der Hochpunkt liegt zwischen \(1\) und \(3\), der Tiefpunkt zwischen \(4\) und \(6\). Mit Step \(0.1\):\[ h(1.5) = 1228.25 \]\[ h(1.6) \approx 1228.77 \]\[ h(1.7) \approx 1228.55 \]\[ h(4.5) = 1120.25 \]\[ h(4.6) \approx 1119.69 \]\[ h(4.7) \approx 1119.83 \]'
    r'Mit den Rändern vergleichen: Das Ziel liegt tiefer als der Hochpunkt, der Start liegt noch tiefer als die Senke. Von \(1229\,\text{m}\) auf \(1120\,\text{m}\) sind es \(109\) Höhenmeter.',
    f'(round(hoch({LOIPE}, 0, 6, True), 1), round(hoch({LOIPE}, 0, 6)), tief({LOIPE}, 0, 6), round(hoch({LOIPE}, 0, 6)) - round(tief({LOIPE}, 3, 6)), tief({LOIPE}, 0, 6, True) == 0)', werte=dict(h=LOIPE)),
  t(r'Auf welchen Abschnitten liegt die Loipe höher als \(1200\,\text{m}\)? Gib die Grenzen auf hundert Meter genau an.', r'Von \(0.8\,\text{km}\) bis \(2.6\,\text{km}\) und von \(5.9\,\text{km}\) bis zum Ziel', r'Nach der Tabelle mit Step \(1\) wird die Höhe \(1200\) dreimal erreicht: zwischen \(0\) und \(1\), zwischen \(2\) und \(3\), zwischen \(5\) und \(6\). Mit Step \(0.1\) steht der Wert, der am nächsten bei \(1200\) liegt, bei \(0.8\) und bei \(2.6\):\[ h(0.8) \approx 1200.1 \]\[ h(2.6) \approx 1201.6 \]Am Schluss entscheidet die Mitte zwischen \(5.9\) und \(6.0\):\[ h(5.9) \approx 1194.3 \]\[ h(5.95) \approx 1201.0 \]\[ h(6.0) = 1208 \]Die Höhe \(1200\) liegt vor \(5.95\), also näher bei \(5.9\).',
    'tuple(round(z, 1) for z in nullstellen(lambda x: 8*x**3 - 75*x**2 + 180*x - 100, 0, 6))', werte=dict(h=LOIPE)),
 ]),

 dict(id='a5', kompetenz='3.3-1, 3.3-2, 3.3-3', stufe='anwendung', niveau='anspruchsvoll', titel='Ein Balken biegt sich durch', rechner=True, lernen='p11', lang=True, terme=False, bild=balken(),
  auftrag=r'Ein \(5\,\text{m}\) langer Balken ist links in der Wand eingespannt und liegt rechts auf. Unter einer gleichmässigen Last biegt er sich durch. An der Stelle \(x\) (in Metern ab der Wand) beträgt die Durchbiegung \(w(x) = c \cdot x^2(5 - x)(15 - 2x)\) in Millimetern (im Bild stark überhöht).', teile=[
  t('Bestimme alle Nullstellen mit ihrer Vielfachheit. Was bedeuten sie für den Balken?', r'\(0\) (doppelt), \(5\) (einfach), \(7.5\) (einfach). An der Wand ist der Balken horizontal, auf dem Lager liegt er schräg auf. Die dritte Nullstelle hat keine Bedeutung.', r'\(x^2\) gibt die doppelte Nullstelle \(0\): Der Graph berührt die \(x\)-Achse, der Balken verlässt die Wand horizontal. \(5 - x\) gibt die einfache Nullstelle \(5\): Am Lager ist die Durchbiegung auch null, der Graph schneidet die Achse aber schräg. \(15 - 2x = 0\) gibt \(x = 7.5\), diese Stelle liegt nicht mehr auf dem Balken.', '(*ns(lambda x: x**2*(5 - x)*(15 - 2*x)), [m for _, m in nst(lambda x: x**2*(5 - x)*(15 - 2*x))] == [2, 1, 1])', werte=dict(x='7.5')),
  t(r'An welcher Stelle biegt sich der Balken am stärksten durch? Bestimme sie auf Zentimeter genau.', r'Bei \(x \approx 2.89\,\text{m}\)', r'Der Faktor \(c \gt 0\) streckt nur und ändert die Stelle nicht. Es genügt \(f(x) = x^2(5 - x)(15 - 2x)\). ' + TAB + r'<br>Step \(1\) ab \(0\): \(f(2) = 132\), \(f(3) = 162\), \(f(4) = 112\)<br>Step \(0.1\) ab \(2\): grösster Wert bei \(2.9\)<br>Step \(0.01\) ab \(2.8\):\[ f(2.88) \approx 162.477 \]\[ f(2.89) \approx 162.483 \]\[ f(2.90) \approx 162.481 \]', 'hoch(lambda x: x**2*(5 - x)*(15 - 2*x), 0, 5, True)', f='x**2*(5 - x)*(15 - 2*x)', werte=dict(x='2.8923'), bedingung='c > 0'),
  t(r'Dort beträgt die Durchbiegung \(12\,\text{mm}\). Wie gross ist sie in der Mitte des Balkens, auf eine Dezimale?', r'\(11.5\,\text{mm}\)', r'Aus der grössten Durchbiegung folgt \(c\):\[ c \cdot 162.483 = 12 \]\[ c \approx 0.07385 \]In der Mitte ist \(x = 2.5\):\[ w(2.5) = c \cdot 2.5^2 \cdot 2.5 \cdot 10 \]\[ w(2.5) = c \cdot 156.25 \approx 11.5 \][[12÷162.483×156.25|11.53966877]]', '12/hoch(lambda x: x**2*(5 - x)*(15 - 2*x), 0, 5)*2.5**2*(5 - 2.5)*(15 - 2*2.5)', werte=dict(c='12/162.483', w='lambda x: 12/162.483*x**2*(5 - x)*(15 - 2*x)', x='2.5')),
 ]),
]
for _a, _b in (('§A', len(AUFGABEN)), ('§T', sum(len(a['teile']) for a in AUFGABEN))):
    SEITE['lead'] = SEITE['lead'].replace(_a, str(_b))
