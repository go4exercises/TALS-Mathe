r"""Lernpfad 3.1 Funktionen und Transformationen (Schwerpunktfach): Graph und Gleichung, Schnittpunkte, Gleichungen und Ungleichungen
am Graphen, Extremwertaufgaben, Verschieben, Strecken und Spiegeln.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Die einzelnen Funktionstypen (3.2 bis 3.6) und die Umkehrfunktion (3.2, 3.4) haben eigene Lernpfade, Körper mit
Volumenformeln gehören zu 4.2. Extremwerte ohne Ableitung: Scheitel oder Tabellenfunktion.

HILFEN    f1, f2 sind die gezeichneten Streckenzüge. bild_zu(TAFEL, f) nennt das Bild, dessen Kurve überall mit f übereinstimmt.
          tief(f, von, bis) und hoch(f, von, bis) suchen Stelle und Wert des Extremums auf einem Raster, unabhängig vom Lösungsweg.
"""
import math
import re

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, achse, figur, name, schrift, strecke, tabelle, tafel, vieleck, zug
from lernpfad_bild import graph_frei as graph

SEITE = dict(datei='lernpfade/funktionen-transformationen.html', nr='3.1', titel='Grundlagen', matrix='s3', nav='s3-1',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Ablesen am Graphen bis zu Extremwertaufgaben. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Quadratische Gleichungen lösen, zum Beispiel \(x^2 - 2x - 8 = 0\), und die Scheitelform der Parabel, zum Beispiel '
                       r'\(y = (x - 3)^2 + 1\) mit dem Scheitel \((3 \mid 1)\). Dazu Logarithmen, zum Beispiel \(\log_2(8) = 3\).',
             vorlink=[('Themenseite Quadratische Funktionen', 'grundlagen/g3-3-quadratische-funktionen.html'),
                      ('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html'),
                      ('Themenseite Logarithmen', 'schwerpunkt/s1-3-logarithmen.html')],
             kurz=['Graph und Gleichung', 'Schnittpunkte', 'Gleichungen und Ungleichungen am Graphen', 'Extremwertaufgaben', 'Transformationen'],
             anwendung='Hier sind die fünf Kompetenzen gemischt. Entscheide selbst, was gefragt ist und welches Verfahren passt.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[67, 36, 38, 58, 44], vertiefung=[14, 15, 8, 12, 20], zusatz=[0, 0, 0, 14, 10], anwendung=70)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.1-1'): 34, ('kern', '3.1-2'): 12, ('kern', '3.1-3'): 13, ('kern', '3.1-4'): 17, ('kern', '3.1-5'): 25,
          ('vertiefung', '3.1-1'): 4, ('vertiefung', '3.1-2'): 3, ('vertiefung', '3.1-3'): 3, ('vertiefung', '3.1-4'): 2, ('vertiefung', '3.1-5'): 6,
          ('zusatz', '3.1-4'): 2, ('zusatz', '3.1-5'): 3, ('anwendung', ''): 16}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/funktionen-transformationen.html#thema={n}') for n in range(1, 13)}


def t(text, resultat, loesung, pruefung, werte=None, y=None, f=None, g=None, h=None, x=None, **mehr):
    """Teilaufgabe; y, f, g, h sind Terme in x und x die Zahlen, die im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g), ('h', h)) if s})
    if y:
        w['y'] = y
    if x is not None:
        w['x'] = ['x'] + [str(z) for z in x]
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung und Bilder ───────────────────────────────────────────────────────────
def wert(f, x):
    try:
        y = f(x)
        return None if isinstance(y, complex) else y
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


log2 = lambda x: math.log(x) / math.log(2)
F1 = [(-5, 1), (-3, 4), (1, -2), (4, 1), (6, 1)]
f1 = zug(*F1)
F2 = [(-2, -1), (0, 2), (1, 2), (3, 0)]
f2 = zug(*F2)
F3 = [(-4, 1), (-2, -1), (1, 2), (3, 2)]
f3 = zug(*F3)
GRUND = {'Bild A': log2, 'Bild B': lambda x: 0.5 ** x, 'Bild C': lambda x: x ** 3, 'Bild D': lambda x: 1 / x, 'Bild E': lambda x: 2 ** x, 'Bild F': math.sqrt}
GEMISCHT = {'Bild A': lambda x: -(x - 1) ** 2 + 3, 'Bild B': lambda x: 2 ** x - 2, 'Bild C': lambda x: 1 / (x + 2) + 1, 'Bild D': lambda x: log2(x + 3),
            'Bild E': lambda x: 2 - x ** 3, 'Bild F': lambda x: -(x + 1) ** 2 + 3, 'Bild G': lambda x: 0.5 ** x - 2, 'Bild H': lambda x: math.sqrt(x + 4) - 3}
WANDEL = {'Bild A': lambda x: f2(x - 1), 'Bild B': lambda x: -f2(x), 'Bild C': lambda x: f2(2 * x), 'Bild D': lambda x: f2(x + 1), 'Bild E': lambda x: f2(-x), 'Bild F': lambda x: 2 * f2(x)}


def bild_zu(tafel_, f):
    treffer = [n for n, g in tafel_.items() if all(
        (a is None) == (b is None) and (a is None or abs(a - b) < 1e-9) for a, b in ((wert(f, k / 7), wert(g, k / 7)) for k in range(-35, 36)))]
    return treffer[0] if len(treffer) == 1 else f'{len(treffer)} Bilder passen'


def tief(f, von, bis, stelle=False, n=600):
    """Kleinster Wert auf einem Raster, das dreimal um die beste Stelle herum feiner wird (stelle=True: diese Stelle)."""
    a, b = von, bis
    for _ in range(4):
        x = min((a + (b - a) * i / n for i in range(n + 1)), key=f)
        a, b = max(von, x - 2 * (b - a) / n), min(bis, x + 2 * (b - a) / n)
    return round(x, 3) if stelle else f(x)


def hoch(f, von, bis, stelle=False):
    x = tief(lambda z: -f(z), von, bis, stelle)
    return x if stelle else -x


HILFEN = dict(F_TIEF=tief(lambda x: x ** 4 / 4 - 2 * x * x + 3, -4, 4), f1=f1, f2=f2, f3=f3, GRUND=GRUND, GEMISCHT=GEMISCHT, WANDEL=WANDEL, bild_zu=bild_zu, hoch=hoch, tief=tief, log2=log2)


def rueck(svg, stelle, dx, dy=0):
    """Eine Zahl der x-Achse verschieben, wo der Graph die Achse genau dort steil schneidet."""
    neu, n = re.subn(rf'<text x="([\d.]+)" y="([\d.]+)"([^>]*text-anchor="middle"[^>]*>{stelle}</text>)', lambda m: f'<text x="{float(m[1]) + dx:g}" y="{float(m[2]) + dy:g}"{m[3]}', svg)
    assert n == 1, (stelle, n)
    return neu


def klein(alt, f, fenster=(-4, 4, -4, 4), einheit=(16, 16), text=(2, 2)):
    return re.sub(r'max-width:[\d.]+px', 'max-width:230px', graph(alt, fenster, [dict(f=f, farbe=BLAU)], einheit=einheit, text=text))


BILD_GRUND = tafel([
    ('Bild A', klein('Steigende Kurve rechts der y-Achse durch (1 | 0) und (2 | 1), nahe der y-Achse fällt sie steil ab.', GRUND['Bild A'])),
    ('Bild B', klein('Fallende Kurve über der x-Achse durch (−2 | 4), (0 | 1) und (1 | 0.5).', GRUND['Bild B'])),
    ('Bild C', klein('Kurve von links unten nach rechts oben durch (−1 | −1), (0 | 0) und (1 | 1), aussen sehr steil.', GRUND['Bild C'])),
    ('Bild D', achse(klein('Zwei Äste, rechts oben durch (1 | 1) und links unten durch (−1 | −1), beide nähern sich den Achsen.', GRUND['Bild D']), 'y', -22)),
    ('Bild E', klein('Steigende Kurve über der x-Achse durch (−1 | 0.5), (0 | 1) und (2 | 4).', GRUND['Bild E'])),
    ('Bild F', klein('Kurve ab (0 | 0) durch (1 | 1) und (4 | 2), sie steigt immer langsamer.', GRUND['Bild F']))], 3)

BILD_GEMISCHT = tafel([
    ('Bild A', klein('Nach unten geöffnete Parabel mit höchstem Punkt (1 | 3).', GEMISCHT['Bild A'])),
    ('Bild B', klein('Steigende Kurve durch (0 | −1) und (1 | 0), links nähert sie sich der Höhe −2.', GEMISCHT['Bild B'])),
    ('Bild C', klein('Zwei Äste um die Stelle −2 und die Höhe 1, durch (−1 | 2) und (−3 | 0).', GEMISCHT['Bild C'])),
    ('Bild D', klein('Steigende Kurve rechts der Stelle −3 durch (−2 | 0), (−1 | 1) und (1 | 2).', GEMISCHT['Bild D'], text=(4, 2))),
    ('Bild E', klein('Fallende Kurve durch (−1 | 3), (0 | 2) und (1 | 1), aussen sehr steil.', GEMISCHT['Bild E'], text=(2, 4))),
    ('Bild F', klein('Nach unten geöffnete Parabel mit höchstem Punkt (−1 | 3).', GEMISCHT['Bild F'])),
    ('Bild G', klein('Fallende Kurve durch (−1 | 0) und (0 | −1), rechts nähert sie sich der Höhe −2.', GEMISCHT['Bild G'])),
    ('Bild H', klein('Kurve ab (−4 | −3) durch (−3 | −2) und (0 | −1), sie steigt immer langsamer.', GEMISCHT['Bild H']))])

W_FENSTER = (-4, 4, -3, 5)
BILD_WANDEL = (graph('Graph von f: Streckenzug von (−2 | −1) über (0 | 2) und (1 | 2) nach (3 | 0).', W_FENSTER, [dict(f=f2, farbe=ORANGE, name='f', bei=2, dx=9, dy=-6)], einheit=(18, 15), text=(2, 4))
               + tafel([(n, klein('Streckenzug mit den Ecken ' + ecken + '.', WANDEL[n], W_FENSTER, einheit=(16, 13), text=(2, 4))) for n, ecken in (
                   ('Bild A', '(−1 | −1), (1 | 2), (2 | 2), (4 | 0)'), ('Bild B', '(−2 | 1), (0 | −2), (1 | −2), (3 | 0)'), ('Bild C', '(−1 | −1), (0 | 2), (0.5 | 2), (1.5 | 0)'),
                   ('Bild D', '(−3 | −1), (−1 | 2), (0 | 2), (2 | 0)'), ('Bild E', '(−3 | 0), (−1 | 2), (0 | 2), (2 | −1)'), ('Bild F', '(−2 | −2), (0 | 4), (1 | 4), (3 | 0)'))], 3))

BILD_GLEICHUNG = tafel([
    ('Graph A', graph('Nach unten geöffnete Parabel, Scheitel (−3 | 2), weiterer Punkt (−1 | 0).', (-7, 2, -4, 4), [lambda x: -0.5 * (x + 3) ** 2 + 2], [(-3, 2), (-1, 0)], einheit=(19, 19), text=(2, 2))),
    ('Graph B', graph('Wurzelkurve ab (−4 | −2) durch (0 | 1).', (-5, 6, -4, 4), [lambda x: 1.5 * math.sqrt(x + 4) - 2], [(-4, -2), (0, 1)], einheit=(17, 19), text=(2, 2))),
    ('Graph C', graph('Hyperbel mit den gestrichelten Asymptoten x = −1 und y = 2, ein Ast geht durch (0 | 0), der andere durch (−2 | 4).', (-6, 4, -3, 7), [lambda x: -2 / (x + 1) + 2], [(0, 0), (-2, 4)], einheit=(17, 17), text=(2, 2), waag=[2], senk=[-1])),
    ('Graph D', graph('Steigende Exponentialkurve durch (1 | −2) und (3 | 1), gestrichelte Asymptote auf der Höhe −3.', (-4, 5, -5, 4), [lambda x: 2 ** (x - 1) - 3], [(1, -2), (3, 1)], einheit=(19, 19), text=(2, 2), waag=[-3])),
    ('Graph E', graph('Steigende Logarithmuskurve durch (−1 | 0) und (2 | 2), gestrichelte Asymptote bei x = −2.', (-3, 6, -4, 4), [lambda x: log2(x + 2)], [(-1, 0), (2, 2)], einheit=(19, 19), text=(2, 2), senk=[-2]))], 3, 200)

F_ZWEI = lambda x: (x + 2) * (x - 1) * (x - 3) / 6
BILD_ZWEI = rueck(rueck(graph('Graph f: Kurve von links unten, sie schneidet die x-Achse bei −2, 1 und 3. Gerade g steigt durch (1 | 0). Gemeinsame Punkte bei −3, 1 und 4.', (-4, 5, -6, 5),
                  [dict(f=F_ZWEI, farbe=BLAU, name='f', bei=-0.6, dx=-3, dy=-9), dict(f=lambda x: x - 1, farbe=GRUEN, name='g', bei=-1.5, dx=12, dy=12)],
                  [dict(x=-3, y=-4), dict(x=1, y=0), dict(x=4, y=3)], einheit=(28, 22), text=(1, 2)), '−2', -10, -20), '3', -8)

BILD_AUSSEN = graph('Nach oben geöffnete Parabel f mit Scheitel (0 | −2) und steigende Gerade g durch (−4 | 2) und (0 | 6). Im Bild schneiden sie sich in (−4 | 2).', (-6, 6, -3, 8),
                    [dict(f=lambda x: x * x / 4 - 2, farbe=BLAU, name='f', bei=4, dx=12, dy=8), dict(f=lambda x: x + 6, farbe=GRUEN, name='g', bei=0.8, dx=12, dy=8)], einheit=(24, 22), text=(2, 4))

BILD_ABSTAND = graph('Nach unten geöffnete Parabel f und steigende Gerade g. Eine senkrechte Strecke verbindet die Graphen an einer Stelle x zwischen den Schnittpunkten.', (-2, 6, -3, 8),
                     [dict(f=lambda x: -x * x + 4 * x + 3, farbe=BLAU, name='f', bei=1, dx=-12, dy=-4), dict(f=lambda x: x - 1, farbe=GRUEN, name='g', bei=5.2, dx=2, dy=20)],
                     einheit=(30, 22), text=(1, 2),
                     extra=strecke(14 + 5 * 30, 14 + 2 * 22, 14 + 5 * 30, 14 + 6 * 22, ORANGE, 3) + name(14 + 5 * 30 - 11, 14 + 4 * 22 + 5, 'd', ORANGE, 16))

BILD_GERADE = graph('Fallende Gerade durch (0 | 6) und (12 | 0). Darunter ein Rechteck mit einer Ecke im Ursprung, die gegenüberliegende Ecke P liegt auf der Geraden.', (0, 13, 0, 7),
                    [dict(f=lambda x: 6 - x / 2, bis=12, farbe=BLAU)], [dict(x=8, y=2, name='P', dx=11, dy=-7)], einheit=(22, 24), text=(2, 2), flaechen=[(lambda x: 2, lambda x: 0, 0, 8)],
                    extra=strecke(30, 14 + 5 * 24, 30 + 8 * 22, 14 + 5 * 24, ORANGE, 2) + strecke(30 + 8 * 22, 14 + 5 * 24, 30 + 8 * 22, 14 + 7 * 24, ORANGE, 2))

BILD_PARABEL = graph('Nach unten geöffnete Parabel mit Scheitel (0 | 8) und den Nullstellen −4 und 4. Darunter ein Rechteck, symmetrisch zur y-Achse, mit der rechten oberen Ecke P auf der Parabel.', (-5, 5, 0, 9),
                     [dict(f=lambda x: 8 - x * x / 2, von=-4, bis=4, farbe=BLAU)], [dict(x=3, y=3.5, name='P', dx=11, dy=-7)], einheit=(26, 24), text=(2, 3), flaechen=[(lambda x: 3.5, lambda x: 0, -3, 3)],
                     extra=''.join(strecke(14 + a * 26, 14 + b * 24, 14 + c * 26, 14 + d * 24, ORANGE, 2) for a, b, c, d in ((2, 9, 2, 5.5), (2, 5.5, 8, 5.5), (8, 5.5, 8, 9))))

F_VIER = lambda x: x ** 4 / 4 - 2 * x * x + 3
BILD_VIER = graph('Kurve in Form eines W mit den tiefsten Punkten (−2 | −1) und (2 | −1) und der Spitze der mittleren Welle in (0 | 3).', (-4, 4, -3, 6), [dict(f=F_VIER, farbe=BLAU, name='f', bei=2.95, dx=12, dy=8)],
                  [(-2, -1), (0, 3), (2, -1)], einheit=(28, 24), text=(1, 1))

BILD_WELLE = graph('Wasserstand p in Metern über der Zeit t in Stunden: Streckenzug von (0 | 1) über (4 | 1), (10 | 4) und (18 | 2) nach (24 | 1).', (0, 26, 0, 5),
                   [dict(f=zug((0, 1), (4, 1), (10, 4), (18, 2), (24, 1)), farbe=BLAU, name='p', bei=13, dx=8, dy=-8)], schritt=(2, 1), einheit=(12, 34), text=(2, 1), achsen=('', ''), extra=schrift(346, 176, '<tspan font-style="italic">t</tspan> in h', SCHWARZ, 14, 'end') + schrift(38, 14, '<tspan font-style="italic">p</tspan> in m', SCHWARZ, 14, 'start'))


def skizze(alt, fenster, f, punkte=(), **rest):
    return graph(alt, fenster, [dict(f=f, farbe=GRUEN)] if callable(f) else f, punkte, **rest)


def strich(abbildung, *orte):
    """Bildpunkte A′ bis D′ der Ecken von F3; orte: Lage der Namen."""
    return [dict(zip('xy', abbildung(*ecke)), name=n + '′', dx=dx, dy=dy, farbe=GRUEN) for ecke, n, (dx, dy) in zip(F3, 'ABCD', orte)]


def vergleich(alt, fenster, links, rechts, einheit, text=(2, 2), f=None, g=None):
    """Skizze zum Lösungsweg: linke Seite f blau, rechte Seite g grün; f, g = Lage der Namen."""
    links, rechts = (k if isinstance(k, dict) else dict(f=k) for k in (links, rechts))
    return graph(alt, fenster, [{**links, 'farbe': BLAU, 'name': 'f', **f}, {**rechts, 'farbe': GRUEN, 'name': 'g', **g}], einheit=einheit, text=text)


VERGLEICH = dict(
    k14a=vergleich('Parabel f und steigende Gerade g, gemeinsame Punkte (−1 | 0) und (3 | 12).', (-4, 5, -2, 14), lambda x: x * x + x, lambda x: 3 * x + 3, (26, 13), (2, 4), f=dict(bei=-3.5, dx=14, dy=0), g=dict(bei=1.5, dx=-12, dy=-4)),
    k14b=vergleich('Hyperbel f mit zwei Ästen und steigende Gerade g, gemeinsame Punkte (−2 | −4) und (4 | 2).', (-7, 7, -7, 7), lambda x: 8 / x, lambda x: x - 2, (20, 16), (2, 4), f=dict(bei=1.5, dx=10, dy=0), g=dict(bei=6.4, dx=-6, dy=-10)),
    k14c=vergleich('Wurzelkurve f ab (−6 | 0) und steigende Gerade g durch den Ursprung, gemeinsamer Punkt (3 | 3).', (-7, 6, -4, 6), dict(f=lambda x: math.sqrt(x + 6), von=-6), lambda x: x, (22, 22), f=dict(bei=-4, dx=-4, dy=-10), g=dict(bei=4.6, dx=-10, dy=-6)),
    k16a=vergleich('Steigende Exponentialkurve f und fallende Gerade g, ein gemeinsamer Punkt zwischen 2 und 3.', (-3, 7, -1, 8), lambda x: 1.5 ** x, dict(f=lambda x: 6 - x, bis=6.6), (26, 20), (2, 4), f=dict(bei=4.4, dx=-10, dy=-6), g=dict(bei=0.6, dx=10, dy=-6)),
    k16b=vergleich('Exponentialkurve f und steilere Gerade g, gemeinsame Punkte kurz nach −1 und kurz vor 4.', (-4, 5, -2, 17), lambda x: 2 ** x, lambda x: 3 * x + 3, (28, 12), (2, 4), f=dict(bei=2.5, dx=12, dy=8), g=dict(bei=2, dx=-12, dy=-4)))


def regal():
    x0, x1, y0, y1 = 70, 210, 16, 226
    hoehen = [y0, y0 + 70, y0 + 140, y1]
    bretter = ''.join(strecke(x0, y, x1, y, BLAU, 6) for y in hoehen)
    return figur('Gestell von vorn: zwei senkrechte Pfosten der Höhe h und vier Querlatten der Breite b.', 280, 262, strecke(x0, y0 - 3, x0, y1 + 3, ORANGE, 6), strecke(x1, y0 - 3, x1, y1 + 3, ORANGE, 6), bretter,
                 strecke(40, y0, 40, y1, GRAU, 1.2), strecke(35, y0, 45, y0, GRAU, 1.2), strecke(35, y1, 45, y1, GRAU, 1.2), name(24, 126, 'h', SCHWARZ, 16),
                 strecke(x0, 240, x1, 240, GRAU, 1.2), strecke(x0, 235, x0, 245, GRAU, 1.2), strecke(x1, 235, x1, 245, GRAU, 1.2), name(140, 257, 'b', SCHWARZ, 16))


def grundstueck():
    return figur('Rechteckiges Grundstück an einer Strasse. Die Seite an der Strasse heisst x, die Seite senkrecht dazu y.', 300, 190,
                 f'<rect x="10" y="150" width="280" height="30" fill="{GRAU}" fill-opacity="0.22"/>', schrift(150, 170, 'Strasse', GRAU, 14),
                 f'<rect x="70" y="24" width="150" height="116" fill="{BLAU}" fill-opacity="0.1"/>', strecke(70, 140, 70, 24, BLAU, 3), strecke(70, 24, 220, 24, BLAU, 3), strecke(220, 24, 220, 140, BLAU, 3),
                 strecke(70, 140, 220, 140, ORANGE, 5), name(145, 131, 'x', SCHWARZ, 16), name(234, 86, 'y', SCHWARZ, 16), schrift(145, 86, '84 m²', SCHWARZ, 14))


def netz():
    s, b, h, x = 8, 252, 178, 38                                  # 0.85 Pixel je mm, der Einschnitt ist 45 mm
    a = (s, s + 4)
    ecken = [(0, 0), (b - x, 0), (0, h - x), (b - x, h - x)]
    r = ''.join(f'<rect x="{a[0] + i}" y="{a[1] + j}" width="{x}" height="{x}" fill="{GRAU}" fill-opacity="0.22"/>' for i, j in ecken)
    X0, X1, Y0, Y1 = a[0] + x, a[0] + b - x, a[1] + x, a[1] + h - x
    return figur('Blatt von 29.7 cm auf 21 cm. An jeder Ecke ist ein graues Quadrat der Seite x markiert, die gestrichelten Linien sind Faltkanten.', 312, 214, r,
                 vieleck([(a[0], a[1]), (a[0] + b, a[1]), (a[0] + b, a[1] + h), (a[0], a[1] + h)], BLAU, 2),
                 strecke(X0, a[1] + x, X0, Y1, BLAU, 1.6, '6 4'), strecke(X1, Y0, X1, Y1, BLAU, 1.6, '6 4'), strecke(X0, Y0, X1, Y0, BLAU, 1.6, '6 4'), strecke(X0, Y1, X1, Y1, BLAU, 1.6, '6 4'),
                 *[strecke(p, a[1] + j, p, a[1] + j + x, SCHWARZ, 1.4) for p in (X0, X1) for j in (0, h - x)], *[strecke(a[0] + i, q, a[0] + i + x, q, SCHWARZ, 1.4) for q in (Y0, Y1) for i in (0, b - x)],
                 name(a[0] + x / 2, a[1] + x + 17, 'x', SCHWARZ, 16), name(a[0] + x + 11, a[1] + x / 2 + 5, 'x', SCHWARZ, 16), schrift(a[0] + b / 2, a[1] + h + 17, '29.7 cm', SCHWARZ, 14),
                 schrift(a[0] + b + 5, a[1] + h / 2 + 5, '21 cm', SCHWARZ, 13, 'start'))


def infotafel():
    x0, y0, b, h = 90, 12, 150, 208                               # Masse im Verhältnis zu 15 cm auf 26 cm ungefähr
    return figur('Rechteckige Tafel mit einem bedruckten Feld in der Mitte. Der Rand ist oben und unten 4 cm, links und rechts 2.5 cm breit. Das Feld ist x breit und y hoch.', 330, 250,
                 f'<rect x="{x0}" y="{y0}" width="{b}" height="{h}" fill="none" stroke="{BLAU}" stroke-width="2.4"/>', f'<rect x="{x0 + 25}" y="{y0 + 40}" width="{b - 50}" height="{h - 80}" fill="{BLAU}" fill-opacity="0.14" stroke="{ORANGE}" stroke-width="2"/>',
                 schrift(x0 + b / 2, y0 + h / 2 + 5, '600 cm²', SCHWARZ, 14), name(x0 + b / 2, y0 + h - 47, 'x', SCHWARZ, 16), name(x0 + b - 35, y0 + h / 2 - 22, 'y', SCHWARZ, 16),
                 schrift(x0 + b / 2, y0 + 25, '4 cm', SCHWARZ, 13), schrift(x0 + b / 2, y0 + h - 14, '4 cm', SCHWARZ, 13),
                 strecke(x0 + 12, y0 + 112, x0 - 20, y0 + 112, GRAU, 1.2), schrift(x0 - 24, y0 + 116, '2.5 cm', SCHWARZ, 13, 'end'), strecke(x0 + b - 12, y0 + 112, x0 + b + 20, y0 + 112, GRAU, 1.2), schrift(x0 + b + 24, y0 + 116, '2.5 cm', SCHWARZ, 13, 'start'))


def gewoelbe(bis, punkte=(), alt=''):
    return graph('Parabelbogen von (−6 | 0) über den Scheitel (0 | 6) nach (6 | 0). Vom linken Fuss geht ein gestrichelter Lichtstrahl schräg nach rechts oben' + alt + '.', (-7, 7, 0, 7),
                 [dict(f=lambda x: 6 - x * x / 6, von=-6, bis=6, farbe=BLAU), dict(f=lambda x: 0.5 * (x + 6), von=-6, bis=bis, farbe=ORANGE, art='7 5')], [dict(x=-6, y=0, farbe=ORANGE), *punkte], einheit=(22, 26), text=(2, 4))

TAB = 'Tabellenfunktion: Taste <b>table</b>, den Term bei f(x)= eintippen.'

AUFGABEN = [

 # ══ 3.1-1 Graph und Gleichung: Kern ═══════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='3.1-1', stufe='kern', titel='Was zeigt der Graph?', rechner=False, lernen='p1',
  auftrag=r'Das ist der ganze Graph einer Funktion \(f\). Richtig oder falsch? Begründe am Bild.',
  bild=graph('Streckenzug von (−5 | 1) über (−3 | 4), (1 | −2) und (4 | 1) nach (6 | 1).', (-6, 7, -3, 5), [dict(f=f1, farbe=BLAU, name='f', bei=-2.4, dx=12, dy=-4)], [(-5, 1), (6, 1)], einheit=(22, 22), text=(1, 1)), teile=[
  t(r'Die Definitionsmenge ist \(\left[-5; 6\right]\).', 'Richtig', r'Der Graph beginnt bei \(x = -5\) und endet bei \(x = 6\). Dazwischen gibt es zu jeder Stelle einen Punkt.',
    'gleich(f1.von, -5) and gleich(f1.bis, 6)', x=[-5, 6]),
  t(r'Die Wertemenge ist \(\left[1; 4\right]\).', 'Falsch', r'Der tiefste Punkt liegt auf der Höhe \(-2\), der höchste auf der Höhe \(4\). Die Wertemenge ist \(\left[-2; 4\right]\). Wo der Graph beginnt und endet, spielt dafür keine Rolle.',
    'gleich(tief(f1, -5, 6), 1)'),
  t(r'Es gilt \(f(-4) \gt f(0)\).', 'Richtig', r'Bei \(-4\) liegt der Graph auf der Höhe \(2.5\), bei \(0\) auf der Höhe \(-0.5\).\[ f(-4) = 2.5 \gt -0.5 = f(0) \]', 'f1(-4) > f1(0)', f='f1(x)'),
  t(r'Weil \(f\) eine Funktion ist, gehört zu jedem \(y\)-Wert nur eine Stelle.', 'Falsch', r'Eindeutig ist nur die andere Richtung: Zu jedem \(x\) gehört genau ein \(y\). Den Wert \(1\) gibt es hier zum Beispiel bei \(-5\), bei \(-1\) und überall zwischen \(4\) und \(6\).',
    'not (gleich(f1(-5), f1(-1)) and gleich(f1(-1), f1(5)))'),
 ]),

 dict(id='k2', kompetenz='3.1-1', stufe='kern', titel='Erlaubte Stellen, mögliche Werte', rechner=False, lernen='p2', lang=True,
  auftrag='Gib die Definitionsmenge und die Wertemenge an.', teile=[
  t(r'\(f(x) = x^2 + 5\)', r'Definitionsmenge \(\mathbb{R}\), Wertemenge \(\left[5; \infty\right[\)', r'Einsetzen darf man jede Zahl. Ein Quadrat ist nie negativ, und es ist \(0\) für \(x = 0\). Darum ist \(5\) der kleinste Wert, nach oben gibt es keine Grenze.',
    "(None, bereich('x >= 5'))", f='x**2 + 5', schein=[0]),
  t(r'\(f(x) = \frac{1}{x - 4}\)', r'Definitionsmenge \(\mathbb{R} \setminus \{4\}\), Wertemenge \(\mathbb{R} \setminus \{0\}\)', r'Der Nenner darf nicht \(0\) sein, also fällt \(4\) weg. Ein Bruch mit dem Zähler \(1\) ist nie \(0\), alle anderen Werte kommen vor. Die Grundfunktion \(\frac{1}{x}\) ist hier nur nach rechts verschoben.',
    "(None, None, undefiniert('1/(4 - 4)'))", f='1/(x - 4)'),
  t(r'\(f(x) = 3 - \sqrt{x}\)', r'Definitionsmenge \(\left[0; \infty\right[\), Wertemenge \(\left]-\infty; 3\right]\)', r'Unter der Wurzel steht \(x\), also \(x \geq 0\). Von \(3\) wird etwas abgezogen, das nie negativ ist. Der grösste Wert ist \(f(0) = 3\), nach unten gibt es keine Grenze.',
    "(bereich('x >= 0'), bereich('x <= 3'))", f='3 - sqrt(x)'),
 ]),

 dict(id='k3', kompetenz='3.1-1', stufe='kern', titel='Zuordnen: Welche Grundfunktion?', rechner=False, lernen='p2',
  auftrag='Welches Bild gehört zur Gleichung? Ein Bild bleibt übrig.', bild=BILD_GRUND, auswahl=list(GRUND), teile=[
  t(r'\(y = \sqrt{x}\)', 'Bild F', r'Die Wurzel gibt es erst ab \(0\). Der Graph beginnt im Ursprung und geht durch \((1 \mid 1)\) und \((4 \mid 2)\).', 'bild_zu(GRUND, lambda x: sqrt(x))', y='sqrt(x)'),
  t(r'\(y = x^3\)', 'Bild C', r'\((-1)^3 = -1\) und \(1^3 = 1\): Der Graph geht durch \((-1 \mid -1)\), \((0 \mid 0)\) und \((1 \mid 1)\) und ist überall definiert.', 'bild_zu(GRUND, lambda x: x**3)', y='x**3'),
  t(r'\(y = 2^x\)', 'Bild E', r'\(2^0 = 1\) und \(2^2 = 4\): Der Graph geht durch \((0 \mid 1)\) und \((2 \mid 4)\) und steigt. In Bild B fallen die Werte, dort ist die Basis \(\frac{1}{2}\).', 'bild_zu(GRUND, lambda x: 2**x)', y='2**x'),
  t(r'\(y = \log_2(x)\)', 'Bild A', r'Den Logarithmus gibt es nur für \(x \gt 0\). Die Nullstelle ist \(1\), denn \(\log_2(1) = 0\). Die Wurzelkurve hat dagegen einen Startpunkt und wird nie negativ.', 'bild_zu(GRUND, lambda x: log(2, x))', y='log(2, x)'),
  t(r'\(y = \frac{1}{x}\)', 'Bild D', r'Bei \(0\) ist die Funktion nicht definiert, der Graph hat zwei Äste. Beide Achsen sind Asymptoten.', 'bild_zu(GRUND, lambda x: 1/x)', y='1/x'),
 ]),

 dict(id='k4', kompetenz='3.1-1', stufe='kern', titel='Skizzieren', rechner=False, lernen='p7', karo=120, lang=True,
  auftrag='Skizziere den Graphen in ein Koordinatensystem und gib die gefragten Punkte an.', teile=[
  t(r'\(y = \log_2(x)\) mit den Punkten \(P\) bei \(x = 1\) und \(Q\) bei \(x = 4\)', r'\(P(1 \mid 0)\) und \(Q(4 \mid 2)\)' + skizze('Logarithmuskurve durch (0.5 | −1), (1 | 0), (2 | 1) und (4 | 2).', (-1, 6, -3, 4), log2, [dict(x=1, y=0, name='P', dx=12, dy=17), dict(x=4, y=2, name='Q', dx=2, dy=-10)]),
    r'\(\log_2(1) = 0\) und \(\log_2(4) = 2\). Dazu passen \(\log_2(2) = 1\) und \(\log_2(0.5) = -1\). Die \(y\)-Achse ist Asymptote, links von ihr gibt es keinen Graphen.', '(punkt(1, log(2, 1)), punkt(4, log(2, 4)))', y='log(2, x)', x=[1, 4], platz=0),
  t(r'\(y = -(x + 1)^2 + 4\) mit Scheitel \(S\) und Nullstellen', r'\(S(-1 \mid 4)\), Nullstellen \(-3\) und \(1\)' + skizze('Nach unten geöffnete Parabel mit Scheitel (−1 | 4) und den Nullstellen −3 und 1.', (-5, 3, -4, 5), lambda x: 4 - (x + 1) ** 2, [dict(x=-1, y=4, name='S', dx=0, dy=-10), (-3, 0), (1, 0)], text=(2, 1)),
    r'Die Normalparabel ist an der \(x\)-Achse gespiegelt, um \(1\) nach links und um \(4\) nach oben verschoben. Nullstellen:\[ (x + 1)^2 = 4 \]\[ x + 1 = \pm 2 \]\[ x = -3 \text{ oder } x = 1 \]', '(punkt(-1, 4), -3, 1)', y='-(x + 1)**2 + 4', x=[-3, 1], platz=0),
  t(r'\(y = 2\sqrt{x + 3} - 1\) mit dem Startpunkt \(S\) und dem Punkt \(P\) bei \(x = 1\)', r'\(S(-3 \mid -1)\) und \(P(1 \mid 3)\)' + skizze('Wurzelkurve ab (−3 | −1) durch (−2 | 1) und (1 | 3).', (-4, 5, -2, 5), lambda x: 2 * math.sqrt(x + 3) - 1, [dict(x=-3, y=-1, name='S', dx=12, dy=14), dict(x=1, y=3, name='P', dx=2, dy=-10)], text=(2, 1)),
    r'Der Startpunkt der Wurzelkurve wandert um \(3\) nach links und um \(1\) nach unten. Bei \(x = 1\):\[ 2 \cdot \sqrt{1 + 3} - 1 = 2 \cdot 2 - 1 = 3 \]Ein dritter Punkt ist \((-2 \mid 1)\).', '(punkt(-3, 2*sqrt(-3 + 3) - 1), punkt(1, 2*sqrt(1 + 3) - 1))', y='2*sqrt(x + 3) - 1', x=[1, -3], platz=0),
  t(r'\(y = -\frac{2}{x - 1}\) mit den Punkten \(P\) bei \(x = 0\) und \(Q\) bei \(x = 2\)', r'\(P(0 \mid 2)\) und \(Q(2 \mid -2)\)' + achse(achse(skizze('Hyperbel mit der gestrichelten Asymptote x = 1, linker Ast durch (−1 | 1) und (0 | 2), rechter Ast durch (2 | −2) und (3 | −1).', (-4, 6, -5, 5), lambda x: -2 / (x - 1), [dict(x=0, y=2, name='P', dx=-12, dy=-7), dict(x=2, y=-2, name='Q', dx=13, dy=9)], einheit=(22, 20), text=(1, 2), senk=[1]), 'y', -22), 'x', 0, -27),
    r'Die Hyperbel ist um \(1\) nach rechts verschoben, ihre senkrechte Asymptote liegt bei \(x = 1\). Der negative Faktor spiegelt sie: Der linke Ast liegt oben, der rechte unten.\[ -\frac{2}{0 - 1} = 2 \]\[ -\frac{2}{2 - 1} = -2 \]', '(punkt(0, -2/(0 - 1)), punkt(2, -2/(2 - 1)))', y='-2/(x - 1)', x=[2, 0, 1], platz=0, bedingung='x > 1.2'),
 ]),

 dict(id='k5', kompetenz='3.1-1', stufe='kern', titel='Gleichung gesucht', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag='Bestimme die Funktionsgleichung.', teile=[
  t(r'Zur Wertetabelle gehört eine Potenzfunktion oder eine Exponentialfunktion.' + tabelle(['−1', '0', '1', '2'], ['0.25', '1', '4', '16']), r'\(y = 4^x\)',
    r'Geht \(x\) um \(1\) weiter, wird \(y\) mit \(4\) multipliziert. Das ist eine Exponentialfunktion mit der Basis \(4\). Bei einer Potenzfunktion wäre der Wert an der Stelle \(0\) nicht \(1\).<br>Kontrolle: \(4^0 = 1\), \(4^2 = 16\) und \(4^{-1} = 0.25\)', '(4**x, gleich(4**-1, 0.25), gleich(4**2, 16))', y='4**x'),
  t(r'Eine Hyperbel \(y = \frac{a}{x - u} + v\) hat die Asymptoten \(x = -5\) und \(y = 3\) und geht durch \((-3 \mid -1)\).', r'\(y = -\frac{8}{x + 5} + 3\)',
    r'Die Asymptoten geben die Verschiebung: \(u = -5\) und \(v = 3\). Punkt einsetzen:\[ -1 = \frac{a}{-3 + 5} + 3 \]\[ -4 = \frac{a}{2} \]\[ a = -8 \]', '(-8/(x + 5) + 3, gleich(-8/(-3 + 5) + 3, -1))', werte=dict(a='-8', u='-5', v='3', y=['-8/(x + 5) + 3', '3'], x=['x', '-5'])),
  t(r'Eine Parabel hat die Nullstellen \(-1\) und \(7\). Ihr kleinster \(y\)-Wert ist \(-8\).', r'\(y = \frac{1}{2}(x - 3)^2 - 8\)',
    r'Der Scheitel liegt in der Mitte der Nullstellen, bei \(\frac{-1 + 7}{2} = 3\), und auf der Höhe \(-8\). Ansatz: \(y = a(x - 3)^2 - 8\). Die Nullstelle \(7\) einsetzen:\[ 0 = a \cdot (7 - 3)^2 - 8 \]\[ 16a = 8 \]\[ a = \frac{1}{2} \]'
    r'Auch \(y = \frac{1}{2}(x + 1)(x - 7)\) ist richtig.', '(0.5*(x + 1)*(x - 7), gleich(0.5*(3 + 1)*(3 - 7), -8))', y='0.5*(x + 1)*(x - 7)', werte=dict(a='0.5')),
 ]),

 dict(id='k6', kompetenz='3.1-1', stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p8', terme=False,
  auftrag='Bestimme die Gleichung des Graphen. Die markierten Punkte liegen genau auf Gitterpunkten, die Form der Gleichung ist angegeben.', bild=BILD_GLEICHUNG, lang=True, teile=[
  t(r'Graph A: \(y = a(x - u)^2 + v\)', r'\(y = -\frac{1}{2}(x + 3)^2 + 2\)', r'Scheitel \((-3 \mid 2)\), also \(u = -3\) und \(v = 2\). Den Punkt \((-1 \mid 0)\) einsetzen:\[ 0 = a \cdot (-1 + 3)^2 + 2 \]\[ 4a = -2 \]\[ a = -\frac{1}{2} \]',
    '(-0.5*(x + 3)**2 + 2, gleich(-0.5*(-1 + 3)**2 + 2, 0))', y='-0.5*(x + 3)**2 + 2', werte=dict(a='-0.5', u='-3', v='2'), platz=5),
  t(r'Graph B: \(y = a\sqrt{x - u} + v\)', r'\(y = \frac{3}{2}\sqrt{x + 4} - 2\)', r'Startpunkt \((-4 \mid -2)\), also \(u = -4\) und \(v = -2\). Den Punkt \((0 \mid 1)\) einsetzen:\[ 1 = a \cdot \sqrt{0 + 4} - 2 \]\[ 3 = 2a \]\[ a = \frac{3}{2} \]',
    '(1.5*sqrt(x + 4) - 2, gleich(1.5*sqrt(0 + 4) - 2, 1))', y='1.5*sqrt(x + 4) - 2', werte=dict(a='1.5', u='-4', v='-2'), platz=5),
  t(r'Graph C: \(y = \frac{a}{x - u} + v\)', r'\(y = -\frac{2}{x + 1} + 2\)', r'Die Asymptoten liegen bei \(-1\) (senkrecht) und auf der Höhe \(2\) (waagrecht), also \(u = -1\) und \(v = 2\). Den Punkt \((0 \mid 0)\) einsetzen:\[ 0 = \frac{a}{0 + 1} + 2 \]\[ a = -2 \]Kontrolle mit \((-2 \mid 4)\):\[ -\frac{2}{-2 + 1} + 2 = 2 + 2 = 4 \]',
    '(-2/(x + 1) + 2, gleich(-2/(0 + 1) + 2, 0), gleich(-2/(-2 + 1) + 2, 4))', y='-2/(x + 1) + 2', werte=dict(a='-2', u='-1', v='2'), platz=5),
  t(r'Graph D: \(y = b^{x - u} + v\)', r'\(y = 2^{x - 1} - 3\)', r'Die Asymptote liegt auf der Höhe \(-3\), also \(v = -3\). Der Punkt \((1 \mid -2)\) liegt genau \(1\) über der Asymptote:\[ b^{1 - u} = 1 \]Das gilt, wenn der Exponent \(0\) ist, also \(u = 1\). Den Punkt \((3 \mid 1)\) einsetzen:\[ 1 = b^{3 - 1} - 3 \]\[ b^2 = 4 \]\[ b = 2 \]Die Lösung \(-2\) fällt weg, eine Basis ist positiv.',
    '(2**(x - 1) - 3, gleich(2**(1 - 1) - 3, -2), gleich(2**(3 - 1) - 3, 1))', y='2**(x - 1) - 3', werte=dict(b='2', u='1', v='-3'), platz=5),
  t(r'Graph E: \(y = \log_b(x - u)\)', r'\(y = \log_2(x + 2)\)', r'Die senkrechte Asymptote liegt bei \(-2\), also \(u = -2\). Den Punkt \((2 \mid 2)\) einsetzen:\[ 2 = \log_b(2 + 2) \]\[ b^2 = 4 \]\[ b = 2 \]Kontrolle mit der Nullstelle: \(\log_2(-1 + 2) = \log_2(1) = 0\)',
    '(log(2, x + 2), gleich(log(2, 2 + 2), 2), gleich(log(2, -1 + 2), 0))', y='log(2, x + 2)', werte=dict(b='2', u='-2'), platz=5),
 ]),

 dict(id='k7', kompetenz='3.1-1', stufe='kern', titel='Zuordnen: Bild und Gleichung', rechner=False, lernen='p8',
  auftrag='Welches Bild gehört zur Gleichung? Zwei Bilder bleiben übrig.', bild=BILD_GEMISCHT, auswahl=list(GEMISCHT), teile=[
  t(r'\(y = -(x - 1)^2 + 3\)', 'Bild A', r'Parabel, nach unten geöffnet, Scheitel \((1 \mid 3)\). Bild F hat den Scheitel \((-1 \mid 3)\), dort stünde \((x + 1)^2\).', 'bild_zu(GEMISCHT, lambda x: -(x - 1)**2 + 3)', y='-(x - 1)**2 + 3'),
  t(r'\(y = \sqrt{x + 4} - 3\)', 'Bild H', r'Wurzelkurve mit dem Startpunkt \((-4 \mid -3)\).', 'bild_zu(GEMISCHT, lambda x: sqrt(x + 4) - 3)', y='sqrt(x + 4) - 3'),
  t(r'\(y = 2^{-x} - 2\)', 'Bild G', r'Das Minus im Exponenten spiegelt an der \(y\)-Achse: Die Kurve fällt. Die Asymptote liegt auf der Höhe \(-2\). Kontrolle: \(2^{-(-1)} - 2 = 0\), der Graph geht durch \((-1 \mid 0)\).', 'bild_zu(GEMISCHT, lambda x: 2**(-x) - 2)', y='2**(-x) - 2'),
  t(r'\(y = \frac{1}{x + 2} + 1\)', 'Bild C', r'Hyperbel mit der senkrechten Asymptote bei \(-2\) und der waagrechten auf der Höhe \(1\).', 'bild_zu(GEMISCHT, lambda x: 1/(x + 2) + 1)', y='1/(x + 2) + 1'),
  t(r'\(y = \log_2(x + 3)\)', 'Bild D', r'Logarithmuskurve, um \(3\) nach links verschoben: Asymptote bei \(-3\), Nullstelle bei \(-2\), denn \(\log_2(-2 + 3) = 0\).', 'bild_zu(GEMISCHT, lambda x: log(2, x + 3))', y='log(2, x + 3)'),
  t(r'\(y = -x^3 + 2\)', 'Bild E', r'Der Graph von \(x^3\) ist an der \(x\)-Achse gespiegelt und um \(2\) nach oben verschoben. Er fällt überall und geht durch \((0 \mid 2)\) und \((1 \mid 1)\).', 'bild_zu(GEMISCHT, lambda x: -x**3 + 2)', y='-x**3 + 2'),
 ]),

 dict(id='k8', kompetenz='3.1-1', stufe='kern', titel='Asymptoten und Nullstellen', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag='Gib alle waagrechten und senkrechten Asymptoten des Graphen an und berechne die Nullstelle.', teile=[
  t(r'\(f(x) = \frac{4}{x + 3} - 2\)', r'\(x = -3\) und \(y = -2\), Nullstelle \(-1\)', r'Die Hyperbel ist um \(3\) nach links und um \(2\) nach unten verschoben, die Asymptoten wandern mit. Nullstelle:\[ \frac{4}{x + 3} = 2 \]\[ 4 = 2(x + 3) \]\[ x = -1 \]', '(-3, -2, -1, gleich(4/(-1 + 3) - 2, 0))', f='4/(x + 3) - 2', schein=[-1, -3]),
  t(r'\(f(x) = 3^x - 9\)', r'\(y = -9\), Nullstelle \(2\)', r'\(3^x\) nähert sich links der \(0\), also nähert sich \(3^x - 9\) der Höhe \(-9\). Eine senkrechte Asymptote gibt es nicht. Nullstelle:\[ 3^x = 9 \]\[ x = 2 \]', '(-9, 2, gleich(3**2 - 9, 0))', f='3**x - 9', schein=[2]),
  t(r'\(f(x) = \log_5(x - 4)\)', r'\(x = 4\), Nullstelle \(5\)', r'Der Logarithmus ist für \(x \gt 4\) definiert. Nahe bei \(4\) fällt der Graph steil ab, dort liegt die senkrechte Asymptote. Nullstelle:\[ \log_5(x - 4) = 0 \]\[ x - 4 = 5^0 = 1 \]\[ x = 5 \]', '(4, 5, gleich(log(5, 5 - 4), 0))', f='log(5, x - 4)', schein=[5, 4]),
  t(r'\(f(x) = (x + 1)^3 - 27\)', r'Keine Asymptoten, Nullstelle \(2\)', r'Der Graph von \(x^3\) hat keine Asymptoten, und Verschieben ändert daran nichts. Nullstelle:\[ (x + 1)^3 = 27 \]\[ x + 1 = 3 \]\[ x = 2 \]', '(2, gleich((2 + 1)**3 - 27, 0))', f='(x + 1)**3 - 27', schein=[2]),
 ]),

 # ══ 3.1-1 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.1-1', stufe='vertiefung', titel='Versteckte Hyperbel', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Schreib den Term in der Form \(\frac{a}{x - u} + v\) und gib beide Asymptoten an.', teile=[
  t(r'\(f(x) = \frac{3x - 5}{x - 2}\)', r'\(f(x) = \frac{1}{x - 2} + 3\), Asymptoten \(x = 2\) und \(y = 3\)', r'Im Zähler den Nenner suchen: \(3(x - 2) = 3x - 6\), es fehlt noch \(1\).\[ \frac{3(x - 2) + 1}{x - 2} = 3 + \frac{1}{x - 2} \]Die Hyperbel ist um \(2\) nach rechts und um \(3\) nach oben verschoben.',
    '((3*x - 5)/(x - 2), 2, 3)', f='(3*x - 5)/(x - 2)', werte=dict(x=['x', '2'])),
  t(r'\(f(x) = \frac{6x - 1}{2x - 3}\)', r'\(f(x) = \frac{4}{x - 1.5} + 3\), Asymptoten \(x = 1.5\) und \(y = 3\)', r'\(3(2x - 3) = 6x - 9\), es fehlen noch \(8\).\[ \frac{3(2x - 3) + 8}{2x - 3} = 3 + \frac{8}{2x - 3} \]Im Nenner muss \(x\) allein stehen. Mit \(2\) kürzen:\[ 3 + \frac{4}{x - 1.5} \]', '((6*x - 1)/(2*x - 3), 1.5, 3)', f='(6*x - 1)/(2*x - 3)', werte=dict(x=['x', '1.5'])),
 ]),

 dict(id='v2', kompetenz='3.1-1', stufe='vertiefung', titel='Zwei Punkte, zwei Unbekannte', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag='Der Graph geht durch beide Punkte. Bestimme die Gleichung.', teile=[
  t(r'\(y = a\sqrt{x} + v\) durch \((4 \mid 1)\) und \((25 \mid -8)\)', r'\(y = -3\sqrt{x} + 7\)', r'Beide Punkte einsetzen:\[ 2a + v = 1 \]\[ 5a + v = -8 \]Die erste Gleichung von der zweiten subtrahieren:\[ 3a = -9 \]\[ a = -3 \]\[ v = 1 - 2 \cdot (-3) = 7 \]', '(-3*sqrt(x) + 7, gleich(-3*sqrt(4) + 7, 1), gleich(-3*sqrt(25) + 7, -8))', y='-3*sqrt(x) + 7', werte=dict(a='-3', v='7')),
  t(r'\(y = \log_b(x) + v\) durch \((3 \mid 2)\) und \((81 \mid 5)\)', r'\(y = \log_3(x) + 1\)', r'\[ \log_b(3) + v = 2 \]\[ \log_b(81) + v = 5 \]Subtrahieren, die Differenz gehört zum Quotienten:\[ \log_b\left(\frac{81}{3}\right) = 3 \]\[ b^3 = 27 \]\[ b = 3 \]\[ v = 2 - \log_3(3) = 1 \]', '(log(3, x) + 1, gleich(log(3, 3) + 1, 2), gleich(log(3, 81) + 1, 5))', y='log(3, x) + 1', werte=dict(b='3', v='1')),
 ]),

 # ══ 3.1-2 Schnittpunkte: Kern ═════════════════════════════════════════════════════════════════════
 dict(id='k9', kompetenz='3.1-2', stufe='kern', titel='Schnittpunkte berechnen', rechner=False, lernen='p9', lang=True,
  auftrag='Berechne die Schnittpunkte der beiden Graphen.', teile=[
  t(r'\(f(x) = x^2 + x - 7\) und \(g(x) = -x^2 + 3x + 5\)', r'\(S_1(-2 \mid -5)\) und \(S_2(3 \mid 5)\)', r'Gleichsetzen und alles auf eine Seite bringen:\[ x^2 + x - 7 = -x^2 + 3x + 5 \]\[ 2x^2 - 2x - 12 = 0 \]\[ x^2 - x - 6 = 0 \]\[ (x + 2)(x - 3) = 0 \]\[ x = -2 \text{ oder } x = 3 \]In \(f\) einsetzen: \(f(-2) = 4 - 2 - 7 = -5\) und \(f(3) = 9 + 3 - 7 = 5\)',
    '(punkt(-2, (-2)**2 - 2 - 7), punkt(3, 3**2 + 3 - 7), gleich((-2)**2 - 2 - 7, -(-2)**2 + 3*(-2) + 5), gleich(3**2 + 3 - 7, -3**2 + 3*3 + 5))', f='x**2 + x - 7', g='-x**2 + 3*x + 5', schein=[-2, 3]),
  t(r'\(f(x) = \frac{6}{x}\) und \(g(x) = 2x - 4\)', r'\(S_1(-1 \mid -6)\) und \(S_2(3 \mid 2)\)', r'\[ \frac{6}{x} = 2x - 4 \]Mit \(x\) multiplizieren, \(x \neq 0\):\[ 6 = 2x^2 - 4x \]\[ x^2 - 2x - 3 = 0 \]\[ (x + 1)(x - 3) = 0 \]\[ x = -1 \text{ oder } x = 3 \]In \(f\) einsetzen: \(f(-1) = -6\) und \(f(3) = 2\)',
    '(punkt(-1, 6/-1), punkt(3, 6/3), gleich(6/-1, 2*-1 - 4), gleich(6/3, 2*3 - 4))', f='6/x', g='2*x - 4', schein=[-1, 3]),
  t(r'\(f(x) = \sqrt{4x + 1}\) und \(g(x) = x - 1\)', r'\(S(6 \mid 5)\)', r'\[ \sqrt{4x + 1} = x - 1 \]Beide Seiten quadrieren:\[ 4x + 1 = x^2 - 2x + 1 \]\[ x^2 - 6x = 0 \]\[ x(x - 6) = 0 \]\[ x = 0 \text{ oder } x = 6 \]Quadrieren kann Scheinlösungen erzeugen, darum die Probe:<br>'
    r'\(f(0) = 1\), aber \(g(0) = -1\): \(0\) ist keine Schnittstelle.<br>\(f(6) = 5\) und \(g(6) = 5\): Das stimmt.', '(punkt(6, sqrt(4*6 + 1)), gleich(sqrt(4*6 + 1), 6 - 1), not gleich(sqrt(4*0 + 1), 0 - 1))', f='sqrt(4*x + 1)', g='x - 1', schein=[6, 0]),
 ]),

 dict(id='k10', kompetenz='3.1-2', stufe='kern', titel='Ablesen und nachrechnen', rechner=False, lernen='p9', lang=True, bild=BILD_AUSSEN,
  auftrag=r'Gezeichnet sind die Parabel zu \(f(x) = \frac{1}{4}x^2 - 2\) und eine Gerade \(g\). Die Gerade geht durch Gitterpunkte.', teile=[
  t(r'Lies die Gleichung der Geraden ab.', r'\(g(x) = x + 6\)', r'Die Gerade schneidet die \(y\)-Achse bei \(6\) und geht durch \((-4 \mid 2)\). Die Steigung ist \(\frac{6 - 2}{0 - (-4)} = 1\).', '(x + 6, gleich(-4 + 6, 2))', g='x + 6'),
  t(r'Lies den Schnittpunkt im Bild ab und prüfe ihn durch Einsetzen.', r'\(S_1(-4 \mid 2)\)', r'\(f(-4) = \frac{1}{4} \cdot 16 - 2 = 2\) und \(g(-4) = -4 + 6 = 2\): Beide Werte sind gleich.', '(punkt(-4, (-4)**2/4 - 2), gleich((-4)**2/4 - 2, -4 + 6))', f='x**2/4 - 2', g='x + 6'),
  t(r'Hat die Gerade noch einen zweiten Schnittpunkt mit der Parabel? Berechne ihn.', r'Ja, \(S_2(8 \mid 14)\)', r'\[ \frac{1}{4}x^2 - 2 = x + 6 \]\[ x^2 - 8 = 4x + 24 \]\[ x^2 - 4x - 32 = 0 \]\[ (x + 4)(x - 8) = 0 \]Die zweite Schnittstelle ist \(8\), sie liegt ausserhalb des Bildes. Die Höhe ist \(g(8) = 14\).', '(punkt(8, 8 + 6), gleich(8**2/4 - 2, 8 + 6))', f='x**2/4 - 2', g='x + 6', schein=[-4, 8]),
 ]),

 dict(id='k11', kompetenz='3.1-2', stufe='kern', titel='Krumm trifft krumm', rechner=False, lernen='p9', lang=True,
  auftrag='Berechne alle Schnittpunkte.', teile=[
  t(r'\(f(x) = \left(\frac{1}{2}\right)^x\) und \(g(x) = 4^{x + 3}\)', r'\(S(-2 \mid 4)\)', r'Beide Seiten als Potenz von \(2\) schreiben: \(\frac{1}{2} = 2^{-1}\) und \(4 = 2^2\).\[ 2^{-x} = 2^{2(x + 3)} \]\[ -x = 2x + 6 \]\[ -3x = 6 \]\[ x = -2 \]Die Höhe ist \(g(-2) = 4^1 = 4\).', '(punkt(-2, 0.5**-2), gleich(0.5**-2, 4**(-2 + 3)))', f='0.5**x', g='4**(x + 3)', schein=[-2]),
  t(r'\(f(x) = x^3\) und \(g(x) = 5x^2 - 6x\)', r'\(S_1(0 \mid 0)\), \(S_2(2 \mid 8)\) und \(S_3(3 \mid 27)\)', r'Alles auf eine Seite bringen und ausklammern. Durch \(x\) teilen darf man nicht, sonst geht die Lösung \(0\) verloren.\[ x^3 - 5x^2 + 6x = 0 \]\[ x(x^2 - 5x + 6) = 0 \]\[ x(x - 2)(x - 3) = 0 \]Die Schnittstellen sind \(0\), \(2\) und \(3\). In \(f\) einsetzen: \(f(0) = 0\), \(f(2) = 8\), \(f(3) = 27\)',
    '(punkt(0, 0), punkt(2, 2**3), punkt(3, 3**3), gleich(2**3, 5*2**2 - 6*2), gleich(3**3, 5*3**2 - 6*3))', f='x**3', g='5*x**2 - 6*x', schein=[0, 2, 3]),
  t(r'\(f(x) = \sqrt{x}\) und \(g(x) = \frac{1}{8}x^2\)', r'\(S_1(0 \mid 0)\) und \(S_2(4 \mid 2)\)', r'\[ \sqrt{x} = \frac{1}{8}x^2 \]Quadrieren:\[ x = \frac{1}{64}x^4 \]\[ x^4 - 64x = 0 \]\[ x(x^3 - 64) = 0 \]\[ x = 0 \text{ oder } x = 4 \]Probe: \(f(0) = g(0) = 0\) und \(f(4) = g(4) = 2\)', '(punkt(0, 0), punkt(4, sqrt(4)), gleich(sqrt(4), 4**2/8))', f='sqrt(x)', g='x**2/8', schein=[0, 4]),
 ]),

 dict(id='k12', kompetenz='3.1-2', stufe='kern', titel='Die Gerade wandert', rechner=False, lernen='p9', lang=True,
  auftrag=r'Gegeben sind die Parabel \(f(x) = x^2 - 2x\) und die Geraden \(g(x) = 2x + q\).', teile=[
  t(r'Berechne die Schnittpunkte für \(q = 45\).', r'\(S_1(-5 \mid 35)\) und \(S_2(9 \mid 63)\)', r'\[ x^2 - 2x = 2x + 45 \]\[ x^2 - 4x - 45 = 0 \]\[ (x + 5)(x - 9) = 0 \]In \(g\) einsetzen: \(g(-5) = 35\) und \(g(9) = 63\)', '(punkt(-5, 2*-5 + 45), punkt(9, 2*9 + 45), gleich((-5)**2 + 10, 35), gleich(81 - 18, 63))', f='x**2 - 2*x', g='2*x + 45', schein=[-5, 9], werte=dict(q='45')),
  t(r'Für welches \(q\) berührt die Gerade die Parabel? Gib den Berührungspunkt \(B\) an.', r'\(q = -4\), \(B(2 \mid 0)\)', r'\[ x^2 - 2x = 2x + q \]\[ x^2 - 4x - q = 0 \]Eine einzige Lösung gibt es, wenn die Diskriminante \(0\) ist:\[ D = (-4)^2 - 4 \cdot 1 \cdot (-q) = 16 + 4q \]\[ 16 + 4q = 0 \]\[ q = -4 \]Dann ist \(x = \frac{4}{2} = 2\) und \(f(2) = 0\).',
    '(-4, punkt(2, 2**2 - 2*2), gleich(2*2 - 4, 0))', f='x**2 - 2*x', x=[2], werte=dict(q='-4', D='16 + 4*(-4)')),
  t(r'Für welche \(q\) gibt es keinen gemeinsamen Punkt?', r'\(q \lt -4\)', r'Keine Lösung gibt es, wenn die Diskriminante negativ ist:\[ 16 + 4q \lt 0 \]\[ q \lt -4 \]Die Gerade verläuft dann ganz unter der Parabel.', "bereich('16 + 4*q < 0', 'q')", werte=dict(q='-5')),
 ]),

 # ══ 3.1-2 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v3', kompetenz='3.1-2', stufe='vertiefung', titel='Sehne und Tangenten', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag=r'Gegeben ist die Parabel \(p(x) = x^2 - 2x - 5\) mit dem Scheitel \(S\).', teile=[
  t(r'Die Gerade \(g(x) = 2x\) schneidet die Parabel in \(A\) und \(B\). Berechne die Länge der Strecke \(\overline{AB}\) und den Flächeninhalt des Dreiecks \(ABS\).', r'\(\overline{AB} = 6\sqrt{5}\), Flächeninhalt \(24\)',
    r'Gleichsetzen:\[ x^2 - 2x - 5 = 2x \]\[ x^2 - 4x - 5 = 0 \]\[ (x + 1)(x - 5) = 0 \]Die Punkte sind \(A(-1 \mid -2)\) und \(B(5 \mid 10)\). Sie liegen waagrecht um \(6\) und senkrecht um \(12\) auseinander:\[ \overline{AB} = \sqrt{6^2 + 12^2} = \sqrt{180} = 6\sqrt{5} \]Scheitel: \(p(1) = -6\), also \(S(1 \mid -6)\).<br>'
    r'Senkrecht über \(S\) liegt auf der Geraden der Punkt mit der Höhe \(g(1) = 2\). Der Abstand bis \(S\) ist \(2 - (-6) = 8\). Diese Strecke teilt das Dreieck in zwei Teile mit den Breiten \(2\) und \(4\):\[ \frac{8 \cdot 2}{2} + \frac{8 \cdot 4}{2} = 8 + 16 = 24 \]',
    '(norm(v(5 + 1, 10 + 2)), abs((5 + 1)*(-6 + 2) - (10 + 2)*(1 + 1))/2)', g='2*x', schein=[-1, 5], werte=dict(p='lambda x: x**2 - 2*x - 5', A='punkt(-1, -2)', B='punkt(5, 10)', S='punkt(1, -6)', str_AB='sqrt(180)')),
  t(r'Welche Gerade mit der Steigung \(4\) berührt die Parabel? Gib auch den Berührungspunkt \(T\) an.', r'\(y = 4x - 14\), \(T(3 \mid -2)\)', r'Ansatz \(y = 4x + q\):\[ x^2 - 2x - 5 = 4x + q \]\[ x^2 - 6x - 5 - q = 0 \]Berühren heisst \(D = 0\):\[ D = 36 - 4(-5 - q) = 56 + 4q \]\[ 56 + 4q = 0 \]\[ q = -14 \]'
    r'Die Berührstelle ist \(x = \frac{6}{2} = 3\), die Höhe \(4 \cdot 3 - 14 = -2\).', '(4*x - 14, punkt(3, 3**2 - 2*3 - 5), gleich(4*3 - 14, 3**2 - 2*3 - 5), gleich(6**2 - 4*(-5 + 14), 0))', werte=dict(y='4*x - 14', q='-14', D='0', x=['x', '3'])),
  t(r'Durch den Punkt \(P(1 \mid -7)\) gibt es zwei Tangenten an die Parabel. Bestimme ihre Gleichungen.', r'\(t_1(x) = 2x - 9\) und \(t_2(x) = -2x - 5\)', r'Eine Gerade durch \(P\) mit der Steigung \(m\) hat die Gleichung \(y = m(x - 1) - 7\). Gleichsetzen:\[ x^2 - 2x - 5 = mx - m - 7 \]\[ x^2 - (2 + m)x + 2 + m = 0 \]Berühren heisst \(D = 0\):'
    r'\[ (2 + m)^2 - 4(2 + m) = 0 \]\[ m^2 - 4 = 0 \]\[ m = 2 \text{ oder } m = -2 \]Für \(m = 2\) ist \(2(x - 1) - 7 = 2x - 9\), für \(m = -2\) ist \(-2(x - 1) - 7 = -2x - 5\).',
    '(2*x - 9, -2*x - 5, gleich(2*1 - 9, -7), gleich(-2*1 - 5, -7), gleich(4**2 - 4*4, 0), gleich(0**2 - 4*0, 0))',
    werte=dict(m=['2', '-2'], x=['x', '2', '0'], y='2*(x - 1) - 7', t_1='lambda x: 2*x - 9', t_2='lambda x: -2*x - 5', P='punkt(1, -7)')),
 ]),

 # ══ 3.1-3 Gleichungen und Ungleichungen am Graphen: Kern ══════════════════════════════════════════
 dict(id='k13', kompetenz='3.1-3', stufe='kern', titel='Am Bild ablesen', rechner=False, lernen='p10', lang=True, bild=BILD_ZWEI,
  auftrag=r'Gezeichnet sind die Graphen von \(f\) und \(g\). Alle Nullstellen und alle gemeinsamen Punkte sind im Bild, sie liegen bei ganzzahligen Stellen. Gib die Lösungsmenge an.', teile=[
  t(r'\(f(x) = g(x)\)', r'\(\mathbb{L} = \{-3; 1; 4\}\)', r'Gesucht sind die Stellen, an denen sich die Graphen treffen. Die Lösungen stehen auf der \(x\)-Achse: \(-3\), \(1\) und \(4\).', '(menge(-3, 1, 4), gleich((-3+2)*(-3-1)*(-3-3)/6, -4), gleich((4+2)*(4-1)*(4-3)/6, 3))', f='(x + 2)*(x - 1)*(x - 3)/6', g='x - 1'),
  t(r'\(f(x) \gt g(x)\)', r'\(\mathbb{L} = \left]-3; 1\right[ \cup \left]4; \infty\right[\)', r'Gesucht sind die Stellen, über denen \(f\) höher liegt als \(g\). Das gilt zwischen \(-3\) und \(1\) und rechts von \(4\). Die Schnittstellen gehören nicht dazu.', "bereich('(x + 2)*(x - 1)*(x - 3)/6 > x - 1 + 1e-9')", f='(x + 2)*(x - 1)*(x - 3)/6', g='x - 1'),
  t(r'\(f(x) \geq 0\)', r'\(\mathbb{L} = \left[-2; 1\right] \cup \left[3; \infty\right[\)', r'Gesucht sind die Stellen, an denen der Graph von \(f\) auf oder über der \(x\)-Achse liegt. Die Nullstellen \(-2\), \(1\) und \(3\) gehören dazu.', "bereich('(x + 2)*(x - 1)*(x - 3)/6 >= 0')", f='(x + 2)*(x - 1)*(x - 3)/6', g='x - 1'),
  t(r'\(f(x) \lt 0\) und gleichzeitig \(g(x) \gt 0\)', r'\(\mathbb{L} = \left]1; 3\right[\)', r'\(g\) ist rechts von \(1\) positiv. Dort liegt \(f\) nur bis \(3\) unter der \(x\)-Achse. Beide Bedingungen gelten zwischen \(1\) und \(3\).', "bereich('(x + 2)*(x - 1)*(x - 3) < 0 and x - 1 > 0')", f='(x + 2)*(x - 1)*(x - 3)/6', g='x - 1'),
 ]),

 dict(id='k14', kompetenz='3.1-3', stufe='kern', titel='Oberhalb oder unterhalb?', rechner=False, lernen='p10', lang=True,
  auftrag='Fasse beide Seiten als Funktionen auf, skizziere die Graphen und bestimme die Lösungsmenge.', teile=[
  t(r'\(x^2 + x \geq 3x + 3\)', r'\(\mathbb{L} = \left]-\infty; -1\right] \cup \left[3; \infty\right[\)', 'So liegen die Graphen:' + VERGLEICH['k14a'] + r'Schnittstellen der Parabel mit der Geraden:\[ x^2 - 2x - 3 = 0 \]\[ (x + 1)(x - 3) = 0 \]Die Parabel ist nach oben geöffnet. Ausserhalb der Schnittstellen \(-1\) und \(3\) liegt sie über der Geraden. Testwert \(4\): \(20 \geq 15\) stimmt. Gleichheit ist erlaubt, darum gehören die Schnittstellen dazu.', "bereich('x**2 + x >= 3*x + 3')", schein=[-1, 3], x=[-1, 3], platz=45),
  t(r'\(\frac{8}{x} \geq x - 2\)', r'\(\mathbb{L} = \left]-\infty; -2\right] \cup \left]0; 4\right]\)', 'So liegen die Graphen:' + VERGLEICH['k14b'] + r'Schnittstellen, mit \(x\) multipliziert (\(x \neq 0\)):\[ 8 = x^2 - 2x \]\[ x^2 - 2x - 8 = 0 \]\[ (x + 2)(x - 4) = 0 \]Die Schnittstellen \(-2\) und \(4\) und die Lücke \(0\) teilen die \(x\)-Achse in vier Abschnitte. Je ein Testwert:<br>'
    r'Bei \(-4\) steht links \(-2\), rechts \(-6\): stimmt.<br>Bei \(-1\) steht links \(-8\), rechts \(-3\): stimmt nicht.<br>Bei \(1\) steht links \(8\), rechts \(-1\): stimmt.<br>Bei \(8\) steht links \(1\), rechts \(6\): stimmt nicht.<br>Bei \(0\) ist die linke Seite nicht definiert, diese Stelle gehört nie dazu.', "bereich('x != 0 and 8/(x or 1) >= x - 2')", schein=[-2, 4], x=[-2, 4], platz=50),
  t(r'\(\sqrt{x + 6} \gt x\)', r'\(\mathbb{L} = \left[-6; 3\right[\)', 'So liegen die Graphen:' + VERGLEICH['k14c'] + r'Schnittstelle:\[ \sqrt{x + 6} = x \]\[ x^2 - x - 6 = 0 \]\[ (x + 2)(x - 3) = 0 \]Probe: \(\sqrt{-2 + 6} = 2\), aber rechts stünde \(-2\). Nur \(3\) ist eine Schnittstelle.<br>Die Wurzelkurve beginnt bei \(-6\) und liegt bis zur Schnittstelle über der Geraden. Testwert \(-6\): \(0 \gt -6\) stimmt.', "bereich('x >= -6 and sqrt(max(x + 6, 0)) > x')", schein=[-2, 3], x=[-2, 3], platz=50),
 ]),

 dict(id='k15', kompetenz='3.1-3', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p10', lang=True,
  auftrag='Richtig oder falsch? Begründe mit den Graphen.', teile=[
  t(r'Die Ungleichung \((x - 3)^2 \leq 0\) hat keine Lösung.', 'Falsch', r'Der Graph von \((x - 3)^2\) liegt nie unter der \(x\)-Achse, aber er berührt sie bei \(3\). Dort gilt das Gleichheitszeichen: \(\mathbb{L} = \{3\}\).', 'not (3 - 3)**2 <= 0'),
  t(r'Der Graph von \(f\) steigt überall, der Graph von \(g\) fällt überall. Dann hat \(f(x) = g(x)\) genau eine Lösung.', 'Falsch', r'Es gibt <strong>höchstens</strong> eine Lösung. Bei \(f(x) = 2^x\) und \(g(x) = -2^x\) gibt es keine: Der eine Graph liegt über der \(x\)-Achse, der andere darunter.', 'any(gleich(2**(k/4), -2**(k/4)) for k in range(-40, 40))', f='2**x', g='-2**x'),
  t(r'Verschiebt man beide Graphen um \(4\) nach oben, so ändern sich die Lösungen von \(f(x) = g(x)\) nicht.', 'Richtig', r'Auf beiden Seiten kommt \(4\) dazu:\[ f(x) + 4 = g(x) + 4 \]Das ist genau dann erfüllt, wenn \(f(x) = g(x)\) gilt. Die Schnittpunkte wandern mit nach oben, die Schnittstellen bleiben.', 'gleich(2**2 + 4, 2*2 + 4) and gleich(2**2, 2*2)', f='x**2', g='2*x', x=[2]),
  t(r'Hat \(f(x) = g(x)\) die Lösungen \(2\) und \(7\), so liegt \(f\) zwischen \(2\) und \(7\) über \(g\).', 'Falsch', r'Es kann auch umgekehrt sein. Gegenbeispiel: \(f(x) = (x - 2)(x - 7)\) und \(g(x) = 0\). Bei \(3\) ist \(f(3) = -4\), \(f\) liegt also darunter. Welcher Graph oben liegt, zeigt erst ein Testwert.', '(3 - 2)*(3 - 7) > 0', f='(x - 2)*(x - 7)', g='0'),
 ]),

 dict(id='k16', kompetenz='3.1-3', stufe='kern', titel='Nicht nach x auflösbar', rechner=True, lernen='p10', lang=True,
  auftrag=r'Bestimme alle Lösungen mit der Tabellenfunktion auf zwei Dezimalen. Überlege zuerst mit einer Skizze, wie viele es gibt.', teile=[
  t(r'\(1.5^x = 6 - x\)', r'\(x \approx 2.84\)', 'So liegen die Graphen:' + VERGLEICH['k16a'] + r'\(f(x) = 1.5^x\) steigt überall, \(g(x) = 6 - x\) fällt überall. Es gibt also höchstens eine Schnittstelle.<br>Tabellenfunktion: Taste <b>table</b>, beide Terme bei f(x)= und g(x)= eintippen.<br>Step \(1\): Bei \(2\) liegt \(f\) noch unter \(g\), bei \(3\) schon darüber.\[ f(2) = 2.25 \lt 4 = g(2) \]\[ f(3) = 3.375 \gt 3 = g(3) \]'
    r'Step \(0.1\): Der Wechsel liegt zwischen \(2.8\) und \(2.9\). Step \(0.01\): Er liegt zwischen \(2.83\) und \(2.84\).<br>In der Mitte entscheiden:\[ f(2.835) \approx 3.157 \lt 3.165 = g(2.835) \]Der Wechsel kommt erst nach \(2.835\), gerundet wird auf \(2.84\) auf.', '(nullstellen(lambda x: 1.5**x - 6 + x, 0, 8)[0], len(nullstellen(lambda x: 1.5**x - 6 + x, -20, 20)) == 1)', f='1.5**x', g='6 - x', terme=False, platz=50),
  t(r'\(2^x = 3x + 3\)', r'\(x \approx -0.81\) oder \(x \approx 3.87\)', 'So liegen die Graphen:' + VERGLEICH['k16b'] + r'Die Exponentialkurve \(f(x) = 2^x\) schneidet die Gerade \(g(x) = 3x + 3\) zweimal: Bei \(0\) liegt sie darunter, weit links und weit rechts darüber.<br>Step \(1\): Wechsel zwischen \(-1\) und \(0\) und zwischen \(3\) und \(4\). Verfeinern mit Step \(0.1\) und \(0.01\), dann in der Mitte entscheiden:'
    r'\[ f(-0.815) \approx 0.568 \gt 0.555 = g(-0.815) \]\[ f(-0.805) \approx 0.572 \lt 0.585 = g(-0.805) \]Die linke Lösung liegt zwischen \(-0.815\) und \(-0.805\).\[ f(3.865) \approx 14.57 \lt 14.595 = g(3.865) \]\[ f(3.875) \approx 14.67 \gt 14.625 = g(3.875) \]Die rechte liegt zwischen \(3.865\) und \(3.875\).',
    '(*nullstellen(lambda x: 2**x - 3*x - 3, -6, 6), len(nullstellen(lambda x: 2**x - 3*x - 3, -20, 20)) == 2)', f='2**x', g='3*x + 3', terme=False, platz=55),
 ]),

 # ══ 3.1-3 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v4', kompetenz='3.1-3', stufe='vertiefung', titel='Wie viele Lösungen?', rechner=False, lernen='p10', lang=True, bild=BILD_VIER,
  auftrag=r'Gezeichnet ist der Graph von \(f\). Die markierten Punkte sind \((-2 \mid -1)\), \((0 \mid 3)\) und \((2 \mid -1)\). Links und rechts steigt der Graph immer weiter.', teile=[
  t(r'Wie viele Lösungen hat die Gleichung \(f(x) = 1\)?', r'\(4\) Lösungen', r'Die Waagrechte auf der Höhe \(1\) liegt zwischen den tiefsten Punkten und dem mittleren Hochpunkt. Sie trifft den Graphen viermal.', 'len(nullstellen(lambda x: x**4/4 - 2*x**2 + 2, -6, 6.01))', terme=False, f='x**4/4 - 2*x**2 + 3', x=['sqrt(4 + 2*sqrt(2))']),
  t(r'Für welche Zahlen \(k\) hat \(f(x) = k\) genau zwei Lösungen?', r'\(k = -1 \text{ oder } k \gt 3\)', r'Auf der Höhe \(-1\) berührt die Waagrechte den Graphen in den beiden tiefsten Punkten. Über der Höhe \(3\) trifft sie nur noch die beiden äusseren Äste. Dazwischen gibt es vier Lösungen, auf der Höhe \(3\) drei, unter \(-1\) keine.', "bereich('k == -1 or k > 3', 'k')", werte=dict(f='lambda x: 5', k=['5', '-1'])),
  t(r'Der Graph wird um \(v\) in \(y\)-Richtung verschoben. Für welche \(v\) hat \(f(x) + v = 0\) keine Lösung?', r'\(v \gt 1\)', r'Es gibt keine Nullstelle, wenn auch die tiefsten Punkte über der \(x\)-Achse liegen. Sie wandern auf die Höhe \(-1 + v\):\[ -1 + v \gt 0 \]\[ v \gt 1 \]', "bereich('F_TIEF + v > 0', 'v')", terme=False, werte=dict(f='lambda x: -1.5', v='1.5')),
 ]),

 # ══ 3.1-4 Extremwertaufgaben: Kern ════════════════════════════════════════════════════════════════
 dict(id='k17', kompetenz='3.1-4', stufe='kern', titel='Grösster und kleinster Wert', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Bestimme die gesuchten Zahlen.', teile=[
  t(r'Eine Werkstatt fertigt \(n\) gleiche Teile. Die Kosten pro Teil betragen \(K(n) = 3n^2 - 20n + 80\) Franken. Für welche Stückzahl sind sie am kleinsten, und wie hoch sind sie dann?', r'Bei \(n = 3\), Kosten \(47\) Franken pro Teil', r'Der Scheitel liegt bei \(\frac{20}{2 \cdot 3} = \frac{10}{3} \approx 3.33\). Eine Stückzahl ist eine natürliche Zahl, darum beide Nachbarn vergleichen:\[ K(3) = 27 - 60 + 80 = 47 \]\[ K(4) = 48 - 80 + 80 = 48 \]', '(min(range(1, 50), key=lambda n: 3*n**2 - 20*n + 80), min(3*n**2 - 20*n + 80 for n in range(1, 50)))', werte=dict(K='lambda x: 3*x**2 - 20*x + 80', n='3')),
  t(r'Wie gross wird \(T(x) = -x^2 + 6x + 10\) höchstens, wenn nur \(5 \leq x \leq 9\) erlaubt ist?', r'Höchstens \(15\)', r'Scheitelform: \(T(x) = -(x - 3)^2 + 19\). Der Scheitel bei \(3\) ist nicht erlaubt. Rechts von ihm fallen die Werte, darum liegt der grösste am linken Rand:\[ T(5) = -25 + 30 + 10 = 15 \]', 'hoch(lambda x: -x**2 + 6*x + 10, 5, 9)', werte=dict(T='lambda x: -x**2 + 6*x + 10', x='5')),
  t(r'Zwei Zahlen haben die Differenz \(10\). Ihr Produkt soll möglichst klein sein. Wie heissen die Zahlen?', r'\(-5\) und \(5\), Produkt \(-25\)', r'Kleinere Zahl \(x\), grössere Zahl \(x + 10\). Zielfunktion:\[ P(x) = x(x + 10) \]Die Nullstellen sind \(-10\) und \(0\). Der Scheitel liegt in der Mitte bei \(-5\), die Parabel ist nach oben geöffnet.\[ P(-5) = -5 \cdot 5 = -25 \]', '(tief(lambda x: x*(x + 10), -50, 50, True), tief(lambda x: x*(x + 10), -50, 50, True) + 10, tief(lambda x: x*(x + 10), -50, 50))', werte=dict(P='lambda x: x*(x + 10)')),
 ]),

 dict(id='k18', kompetenz='3.1-4', stufe='kern', titel='Ein Gestell aus Latten', rechner=False, lernen='p11', lang=True, terme=False, bild=regal(),
  auftrag=r'Aus Latten von zusammen \(480\,\text{cm}\) Länge entsteht ein Gestell mit zwei Pfosten der Höhe \(h\) und vier Querlatten der Breite \(b\). Alles Material wird gebraucht. Die Fläche \(A = b \cdot h\) des Gestells soll möglichst gross sein.', teile=[
  t(r'Stelle die Zielfunktion \(A(b)\) auf und gib die Definitionsmenge an.', r'\(A(b) = b(240 - 2b)\), Definitionsmenge \(\left]0; 120\right[\)', r'Nebenbedingung: vier Querlatten und zwei Pfosten.\[ 4b + 2h = 480 \]\[ h = 240 - 2b \]In \(A = b \cdot h\) einsetzen:\[ A(b) = b(240 - 2b) = -2b^2 + 240b \]Beide Längen sind positiv: \(b \gt 0\) und \(240 - 2b \gt 0\), also \(b \lt 120\).', "(b*(480 - 4*b)/2, bereich('x > 0 and 480 - 4*x > 0'))", werte=dict(A=['b*(240 - 2*b)', 'lambda b: b*(240 - 2*b)'], h='240 - 2*b')),
  t(r'Bei welchen Massen ist die Fläche am grössten, und wie gross ist sie?', r'\(b = 60\,\text{cm}\), \(h = 120\,\text{cm}\), \(A = 7200\,\text{cm}^2\)', r'Die Nullstellen von \(A(b) = b(240 - 2b)\) sind \(0\) und \(120\). Der Scheitel liegt in der Mitte bei \(60\), die Parabel ist nach unten geöffnet.\[ h = 240 - 2 \cdot 60 = 120 \]\[ A = 60 \cdot 120 = 7200 \]', '(hoch(lambda b: b*(480 - 4*b)/2, 0, 120, True), 240 - 2*hoch(lambda b: b*(480 - 4*b)/2, 0, 120, True), hoch(lambda b: b*(480 - 4*b)/2, 0, 120))', werte=dict(A=['7200', 'lambda b: b*(240 - 2*b)'], b='60', h='120')),
  t(r'Das Gestell darf höchstens \(100\,\text{cm}\) hoch sein. Welche Masse sind jetzt am besten?', r'\(b = 70\,\text{cm}\), \(h = 100\,\text{cm}\), \(A = 7000\,\text{cm}^2\)', r'\[ 240 - 2b \leq 100 \]\[ b \geq 70 \]Der Scheitel bei \(60\) ist nicht mehr erlaubt. Rechts davon fällt die Parabel, darum ist die kleinste erlaubte Breite die beste, \(b = 70\).\[ A = 70 \cdot 100 = 7000 \]', '(hoch(lambda b: b*(480 - 4*b)/2, 70, 120, True), 100, hoch(lambda b: b*(480 - 4*b)/2, 70, 120), gleich((480 - 4*70)/2, 100))', werte=dict(A='7000', b='70', h='100')),
 ]),

 dict(id='k19', kompetenz='3.1-4', stufe='kern', titel='Rechteck unter einer Geraden', rechner=False, lernen='p11', lang=True, terme=False, bild=BILD_GERADE,
  auftrag=r'Der Punkt \(P(x \mid y)\) wandert auf der Geraden \(y = -\frac{1}{2}x + 6\) zwischen den beiden Achsen. Er bestimmt das eingezeichnete Rechteck.', teile=[
  t(r'Gib den Flächeninhalt \(A(x)\) des Rechtecks und die Definitionsmenge an.', r'\(A(x) = -\frac{1}{2}x^2 + 6x\), Definitionsmenge \(\left]0; 12\right[\)', r'Die Zielgrösse ist Breite mal Höhe. Nebenbedingung: \(P\) liegt auf der Geraden, die Höhe ist also \(-\frac{1}{2}x + 6\).\[ A(x) = x\left(-\frac{1}{2}x + 6\right) = -\frac{1}{2}x^2 + 6x \]Die Gerade schneidet die \(x\)-Achse bei \(12\). Der Punkt \(P\) liegt dazwischen.', "(x*(6 - x/2), bereich('x > 0 and 6 - x/2 > 0'))", werte=dict(A='lambda x: x*(6 - x/2)')),
  t(r'Für welchen Punkt \(P\) ist der Flächeninhalt am grössten, und wie gross ist er?', r'\(P(6 \mid 3)\), Flächeninhalt \(18\)', r'Die Nullstellen der Zielfunktion \(A(x) = -\frac{1}{2}x^2 + 6x\) sind \(0\) und \(12\), der Scheitel liegt in der Mitte bei \(6\).\[ y = -\frac{1}{2} \cdot 6 + 6 = 3 \]\[ A(6) = 6 \cdot 3 = 18 \]', '(punkt(hoch(lambda x: x*(6 - x/2), 0, 12, True), 6 - hoch(lambda x: x*(6 - x/2), 0, 12, True)/2), hoch(lambda x: x*(6 - x/2), 0, 12))', werte=dict(A='lambda x: x*(6 - x/2)', y='3')),
  t(r'Für welchen Punkt \(P\) ist das Rechteck ein Quadrat? Um wie viel ist sein Flächeninhalt kleiner als der grösste?', r'\(P(4 \mid 4)\), um \(2\) kleiner', r'Im Quadrat sind Breite und Höhe gleich:\[ x = -\frac{1}{2}x + 6 \]\[ \frac{3}{2}x = 6 \]\[ x = 4 \]Das Quadrat hat den Flächeninhalt \(4 \cdot 4 = 16\). Der grösste ist \(18\), der Unterschied ist \(18 - 16 = 2\).', '(punkt(4, 6 - 4/2), hoch(lambda x: x*(6 - x/2), 0, 12) - 4*(6 - 4/2))', x=[4]),
 ]),

 dict(id='k20', kompetenz='3.1-4', stufe='kern', titel='Abstand zwischen zwei Graphen', rechner=False, lernen='p11', lang=True, terme=False, bild=BILD_ABSTAND,
  auftrag=r'Gegeben sind \(f(x) = -x^2 + 4x + 3\) und \(g(x) = x - 1\). Zwischen den beiden Schnittpunkten verbindet an der Stelle \(x\) eine senkrechte Strecke der Länge \(d\) die beiden Graphen.', teile=[
  t(r'Stelle \(d(x)\) auf und gib an, für welche \(x\) die Strecke zwischen den Schnittpunkten liegt.', r'\(d(x) = -x^2 + 3x + 4\) für \(-1 \leq x \leq 4\)', r'Oben liegt \(f\), unten \(g\). Der Abstand ist die Differenz der Höhen:\[ d(x) = f(x) - g(x) \]\[ = -x^2 + 4x + 3 - (x - 1) \]\[ = -x^2 + 3x + 4 \]Schnittstellen: \(d(x) = 0\), also \((x + 1)(x - 4) = 0\) mit den Lösungen \(-1\) und \(4\).', "(-x**2 + 4*x + 3 - (x - 1), bereich('-x**2 + 4*x + 3 >= x - 1'))", f='-x**2 + 4*x + 3', g='x - 1', werte=dict(d='lambda x: -x**2 + 3*x + 4', x=['x', '4', '0.5'])),
  t(r'An welcher Stelle ist der senkrechte Abstand am grössten, und wie gross ist er dort?', r'Bei \(x = 1.5\), Abstand \(6.25\)', r'Der Scheitel von \(d(x) = -x^2 + 3x + 4\) liegt in der Mitte der Nullstellen \(-1\) und \(4\):\[ x = \frac{-1 + 4}{2} = 1.5 \]\[ d(1.5) = -2.25 + 4.5 + 4 = 6.25 \]', '(hoch(lambda x: -x**2 + 4*x + 3 - (x - 1), -1, 4, True), hoch(lambda x: -x**2 + 4*x + 3 - (x - 1), -1, 4))', werte=dict(d='lambda x: -x**2 + 3*x + 4')),
 ]),

 dict(id='k31', kompetenz='3.1-4', stufe='kern', titel='Rechteck unter einer Parabel', rechner=True, lernen='p12', lang=True, terme=False, bild=BILD_PARABEL,
  auftrag=r'Ein Rechteck liegt symmetrisch zur \(y\)-Achse unter der Parabel \(y = 8 - \frac{1}{2}x^2\), eine Seite auf der \(x\)-Achse. Die rechte obere Ecke \(P(x \mid y)\) liegt auf der Parabel.', teile=[
  t(r'Gib den Flächeninhalt \(A(x)\) des Rechtecks und die Definitionsmenge an.', r'\(A(x) = 16x - x^3\), Definitionsmenge \(\left]0; 4\right[\)', r'Das Rechteck reicht von \(-x\) bis \(x\), es ist \(2x\) breit. Nebenbedingung: \(P\) liegt auf der Parabel, die Höhe ist also \(8 - \frac{1}{2}x^2\).\[ A(x) = 2x\left(8 - \frac{1}{2}x^2\right) = 16x - x^3 \]Rechts schneidet die Parabel die \(x\)-Achse bei \(4\), denn \(8 - \frac{1}{2} \cdot 4^2 = 0\). Der Punkt \(P\) liegt zwischen \(0\) und \(4\).', "((x + x)*(8 - x**2/2), bereich('x > 0 and 8 - x**2/2 > 0'))", werte=dict(A='lambda x: 2*x*(8 - x**2/2)')),
  t(r'Für welches \(x\) ist der Flächeninhalt am grössten, und wie gross ist er? Gib beides auf eine Dezimale an.', r'\(x \approx 2.3\), \(A \approx 24.6\)', r'Die Zielfunktion ist nicht quadratisch, einen Scheitel gibt es nicht. ' + TAB + r'<br>Start \(1\), Step \(1\):\[ A(1) = 15 \]\[ A(2) = 24 \]\[ A(3) = 21 \]Das Maximum liegt zwischen \(1\) und \(3\).<br>Start \(1\), Step \(0.1\):\[ A(2.2) \approx 24.55 \]\[ A(2.3) \approx 24.63 \]\[ A(2.4) \approx 24.58 \]Am grössten ist der Wert bei \(2.3\).', '(hoch(lambda x: 2*x*(8 - x**2/2), 0, 4, True), hoch(lambda x: 2*x*(8 - x**2/2), 0, 4))', werte=dict(A=['24.633', 'lambda x: 2*x*(8 - x**2/2)'], x='2.3')),
 ]),

 dict(id='k21', kompetenz='3.1-4', stufe='kern', titel='Günstig einzäunen', rechner=True, lernen='p12', lang=True, terme=False, bild=grundstueck(),
  auftrag=r'Ein rechteckiges Grundstück von \(84\,\text{m}^2\) wird eingezäunt. Der Zaun an der Strasse kostet \(40\) CHF pro Meter, an den anderen drei Seiten \(22\) CHF pro Meter.', teile=[
  t(r'Stelle die Kosten \(K(x)\) in CHF als Funktion der Seite \(x\) an der Strasse auf.', r'\(K(x) = 62x + \frac{3696}{x}\) mit \(x \gt 0\)', r'Nebenbedingung: \(x \cdot y = 84\), also \(y = \frac{84}{x}\). Teuer ist nur eine Seite \(x\):\[ K = 40x + 22x + 2 \cdot 22 \cdot y \]\[ K(x) = 62x + 44 \cdot \frac{84}{x} = 62x + \frac{3696}{x} \]Die Länge \(x\) ist positiv, sonst gibt es keine Grenze.', '40*x + 22*(x + 2*84/x)', werte=dict(y='84/x', K=['40*x + 22*x + 2*22*84/x', 'lambda x: 62*x + 3696/x'])),
  t(r'Bei welchen Massen ist der Zaun am günstigsten (auf eine Dezimale), und was kostet er (auf ganze Franken)?', r'\(x \approx 7.7\,\text{m}\), \(y \approx 10.9\,\text{m}\), \(K \approx 957\) CHF', r'Die Zielfunktion ist nicht quadratisch, einen Scheitel gibt es nicht. ' + TAB + r'<br>Start \(1\), Step \(1\): Die Werte fallen bis \(8\) und steigen danach.\[ K(7) = 962 \]\[ K(8) = 958 \]\[ K(9) \approx 968.67 \]Das Minimum liegt zwischen \(7\) und \(9\).<br>'
    r'Start \(7\), Step \(0.1\):\[ K(7.6) \approx 957.52 \]\[ K(7.7) = 957.4 \]\[ K(7.8) \approx 957.45 \]Am kleinsten ist der Wert bei \(7.7\). Die andere Seite ist \(y = \frac{84}{7.7} \approx 10.9\).', '(tief(lambda x: 40*x + 22*(x + 2*84/x), 1, 60, True), 84/tief(lambda x: 40*x + 22*(x + 2*84/x), 1, 60, True), tief(lambda x: 40*x + 22*(x + 2*84/x), 1, 60))', werte=dict(K=['957.39', 'lambda x: 62*x + 3696/x'], y='84/7.7', x='7.7')),
 ]),

 dict(id='k22', kompetenz='3.1-4', stufe='kern', titel='Schachtel aus einem A4-Blatt', rechner=True, lernen='p12', lang=True, terme=False, bild=netz(),
  auftrag=r'Von einem A4-Blatt (\(21\,\text{cm}\) auf \(29.7\,\text{cm}\)) werden an den Ecken vier Quadrate der Seite \(x\) weggeschnitten. Aus dem Rest wird eine oben offene Schachtel gefaltet.', teile=[
  t(r'Stelle das Volumen \(V(x)\) in \(\text{cm}^3\) auf und gib die Definitionsmenge an.', r'\(V(x) = x(21 - 2x)(29.7 - 2x)\) mit der Definitionsmenge \(\left]0; 10.5\right[\)', r'Auf jeder Seite fällt zweimal \(x\) weg. Der Boden misst \(21 - 2x\) auf \(29.7 - 2x\), die Höhe ist \(x\).\[ V(x) = x(21 - 2x)(29.7 - 2x) \]Alle drei Längen sind positiv. Die kürzere Seite setzt die Grenze: \(21 - 2x \gt 0\), also \(x \lt 10.5\).', "((21 - x - x)*(29.7 - x - x)*x, bereich('x > 0 and 21 - 2*x > 0 and 29.7 - 2*x > 0'))", werte=dict(V='lambda x: x*(21 - 2*x)*(29.7 - 2*x)', x=['x', '3'])),
  t(r'Für welches \(x\) ist das Volumen am grössten (auf Millimeter genau), und wie gross ist es (auf ganze \(\text{cm}^3\))?', r'\(x \approx 4.0\,\text{cm}\), \(V \approx 1128\,\text{cm}^3\)', r'Die Zielfunktion ist nicht quadratisch. ' + TAB + r'<br>Start \(1\), Step \(1\):\[ V(3) = 1066.5 \]\[ V(4) = 1128.4 \]\[ V(5) = 1083.5 \]Das Maximum liegt zwischen \(3\) und \(5\).<br>Start \(3\), Step \(0.1\):\[ V(3.9) \approx 1127.4 \]\[ V(4.0) = 1128.4 \]\[ V(4.1) \approx 1128.3 \]'
    r'Am grössten ist der Wert bei \(4.0\).', '(hoch(lambda x: (21 - x - x)*(29.7 - x - x)*x, 0, 10.5, True), hoch(lambda x: (21 - x - x)*(29.7 - x - x)*x, 0, 10.5))', werte=dict(V=['1128.4', 'lambda x: x*(21 - 2*x)*(29.7 - 2*x)'], x='4.0')),
 ]),

 # ══ 3.1-4 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v5', kompetenz='3.1-4', stufe='vertiefung', titel='Am nächsten', rechner=True, lernen='p12', lang=True, terme=False,
  auftrag=r'Der Punkt \(Q\) wandert auf dem Graphen. Wo liegt er am nächsten beim Punkt \(P\), und wie gross ist der Abstand dort? Gib alles auf zwei Dezimalen an. Tipp: Ist der Abstand am kleinsten, so ist es auch sein Quadrat.', teile=[
  t(r'Graph von \(y = \sqrt{x}\), \(P(4 \mid 0)\)', r'\(Q(3.50 \mid 1.87)\), Abstand \(1.94\)', r'Für den Punkt \((x \mid \sqrt{x})\) gibt der Satz des Pythagoras:\[ d^2 = (x - 4)^2 + \left(\sqrt{x}\right)^2 = x^2 - 7x + 16 \]Das ist quadratisch, der Scheitel liegt bei \(\frac{7}{2} = 3.5\).\[ d^2 = 3.5^2 - 7 \cdot 3.5 + 16 = 3.75 \]\[ d = \sqrt{3.75} \approx 1.94 \]Die Höhe von \(Q\) ist \(\sqrt{3.5} \approx 1.87\).',
    '(punkt(tief(lambda x: (x - 4)**2 + x, 0, 9, True), sqrt(tief(lambda x: (x - 4)**2 + x, 0, 9, True))), sqrt(tief(lambda x: (x - 4)**2 + x, 0, 9)))', werte=dict(y='sqrt(x)', d=['sqrt((x - 4)**2 + x)', 'sqrt(3.75)'], P='punkt(4, 0)')),
  t(r'Graph von \(y = x^2\), \(P(3 \mid 1)\)', r'\(Q(1.29 \mid 1.66)\), Abstand \(1.83\)', r'Für den Punkt \((x \mid x^2)\):\[ d^2 = (x - 3)^2 + \left(x^2 - 1\right)^2 \]Das ist nicht quadratisch. Tabellenfunktion mit \(f(x) = (x - 3)^2 + (x^2 - 1)^2\):<br>Step \(1\): Der kleinste Wert steht bei \(1\), \(f(1) = 4\). Das Minimum liegt zwischen \(0\) und \(2\).<br>Step \(0.1\): Der kleinste Wert steht bei \(1.3\).<br>Start \(1.2\), Step \(0.01\):\[ f(1.28) \approx 3.3660 \]\[ f(1.29) \approx 3.3651 \]\[ f(1.30) = 3.3661 \]'
    r'Also \(x \approx 1.29\), die Höhe ist \(1.29^2 \approx 1.66\) und der Abstand \(d \approx \sqrt{3.3651} \approx 1.83\).', '(punkt(tief(lambda x: (x - 3)**2 + (x*x - 1)**2, 0, 4, True), tief(lambda x: (x - 3)**2 + (x*x - 1)**2, 0, 4, True)**2), sqrt(tief(lambda x: (x - 3)**2 + (x*x - 1)**2, 0, 4)))', f='(x - 3)**2 + (x**2 - 1)**2', werte=dict(y='x**2', d=['sqrt((x - 3)**2 + (x**2 - 1)**2)', '1.8344'], P='punkt(3, 1)', x=['x', '1.29'])),
 ]),

 # ══ 3.1-4 Zusatz ══════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.1-4', stufe='zusatz', titel='Allgemein und am Rand', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Löse mit einer Zielfunktion.', teile=[
  t(r'Ein Rechteck hat den Umfang \(U\). Zeige: Den grössten Flächeninhalt hat immer das Quadrat.', r'Beide Seiten sind \(\frac{U}{4}\) lang, der Flächeninhalt ist \(\frac{U^2}{16}\).',
    r'Eine Seite ist \(x\). Beide Seiten zusammen sind der halbe Umfang, die andere Seite ist also \(\frac{U}{2} - x\).\[ A(x) = x\left(\frac{U}{2} - x\right) \]Die Nullstellen sind \(0\) und \(\frac{U}{2}\), die Parabel ist nach unten geöffnet. Der Scheitel liegt in der Mitte bei \(x = \frac{U}{4}\). Die andere Seite ist dann:\[ \frac{U}{2} - \frac{U}{4} = \frac{U}{4} \]Beide Seiten sind gleich lang, das Rechteck ist ein Quadrat.\[ A = \frac{U}{4} \cdot \frac{U}{4} = \frac{U^2}{16} \]Das gilt für jeden Umfang \(U\).',
    '(max(range(2001), key=lambda k: (U*k/4000)*(U/2 - U*k/4000))*U/4000, max((U*k/4000)*(U/2 - U*k/4000) for k in range(2001)))', werte=dict(A=['U**2/16', 'lambda x: x*(U/2 - x)'], x=['x', 'U/4'])),
  t(r'Ein Draht von \(60\,\text{cm}\) wird in zwei Stücke zerschnitten. Aus jedem Stück wird ein Quadrat gebogen. Wie muss man schneiden, damit die Summe der beiden Flächen möglichst klein wird? Warum gibt es keinen besten Schnitt, wenn sie möglichst gross werden soll?', r'In der Mitte schneiden, Summe \(112.5\,\text{cm}^2\). Ein Maximum gibt es nicht.',
    r'Ein Stück ist \(x\) lang, das andere \(60 - x\). Die Seiten der Quadrate sind ein Viertel davon.\[ S(x) = \left(\frac{x}{4}\right)^2 + \left(\frac{60 - x}{4}\right)^2 \]\[ = \frac{2x^2 - 120x + 3600}{16} \]\[ = \frac{1}{8}(x - 30)^2 + 112.5 \]Der tiefste Punkt liegt bei \(x = 30\).<br>'
    r'Die Parabel ist nach oben geöffnet, die Summe wächst zu den Rändern hin. Bei \(x = 0\) wäre sie \(225\). Dann gäbe es aber nur noch ein Stück. Mit zwei Stücken kommt man beliebig nahe an \(225\), erreicht den Wert aber nie.', 'tief(lambda x: (x/4)**2 + ((60 - x)/4)**2, 0, 60)', werte=dict(S='lambda x: (x/4)**2 + ((60 - x)/4)**2', x=['x', '30', '0'])),
 ]),

 # ══ 3.1-5 Transformationen: Kern ══════════════════════════════════════════════════════════════════
 dict(id='k23', kompetenz='3.1-5', stufe='kern', titel='Passend verschieben', rechner=False, lernen='p3', terme=False,
  auftrag=r'Der Graph wird nur nach oben oder unten verschoben. Gib die neue Gleichung an.', teile=[
  t(r'\(y = x^2\), der neue Graph geht durch \((3 \mid 5)\).', r'\(y = x^2 - 4\)', r'An der Stelle \(3\) ist \(3^2 = 9\), gebraucht wird \(5\). Der Graph rückt um \(4\) nach unten.', '(x**2 + (5 - 3**2), gleich(3**2 - 4, 5))', werte=dict(y=['x**2', 'x**2 - 4'])),
  t(r'\(y = \sqrt{x}\), der neue Graph hat die Nullstelle \(25\).', r'\(y = \sqrt{x} - 5\)', r'An der Stelle \(25\) ist \(\sqrt{25} = 5\), gebraucht wird \(0\). Der Graph rückt um \(5\) nach unten.', '(sqrt(x) - sqrt(25), gleich(sqrt(25) - 5, 0))', werte=dict(y=['sqrt(x)', 'sqrt(x) - 5'])),
  t(r'\(y = 2^x\), der neue Graph hat die Wertemenge \(\left]7; \infty\right[\).', r'\(y = 2^x + 7\)', r'\(2^x\) hat die Wertemenge \(\left]0; \infty\right[\). Sie beginnt neu bei \(7\), also rückt der Graph um \(7\) nach oben. Die waagrechte Asymptote wandert mit.', '2**x + 7', werte=dict(y=['2**x', '2**x + 7'])),
 ]),

 dict(id='k24', kompetenz='3.1-5', stufe='kern', titel='Links oder rechts?', rechner=False, lernen='p4', lang=True,
  auftrag='Richtig oder falsch? Prüfe mit einem Punkt.', teile=[
  t(r'Verschiebt man den Graphen von \(y = \sqrt{x}\) um \(8\) nach links, so heisst die neue Gleichung \(y = \sqrt{x + 8}\).', 'Richtig', r'Nach links heisst: \(x\) durch \(x + 8\) ersetzen. Probe: Der Startpunkt liegt neu bei \(-8\), denn \(\sqrt{-8 + 8} = 0\).', 'gleich(sqrt(-8 + 8), 0) and gleich(sqrt(1 + 8), sqrt(9))'),
  t(r'Der Graph von \(y = 2^{x - 3}\) geht durch \((-3 \mid 1)\).', 'Falsch', r'Die Höhe \(1\) gibt es beim Exponenten \(0\), also bei \(3\): \(2^{3 - 3} = 2^0 = 1\). Der Punkt \((0 \mid 1)\) der Grundfunktion ist um \(3\) nach rechts gewandert, nicht nach links.', 'gleich(2**(-3 - 3), 1)'),
 ]),

 dict(id='k25', kompetenz='3.1-5', stufe='kern', titel='Ein Punkt wandert mit', rechner=False, lernen='p5', terme=False,
  auftrag=r'Der Punkt \(P(6 \mid -4)\) liegt auf dem Graphen von \(y = f(x)\). Welchen Punkt \(Q\) des neuen Graphen erhält man daraus?', teile=[
  t(r'\(y = 2.5 \cdot f(x)\)', r'\(Q(6 \mid -10)\)', r'Die Stelle bleibt, die Höhe wird mit \(2.5\) multipliziert: \(2.5 \cdot (-4) = -10\)', 'punkt(6, 2.5*-4)', werte=dict(f='lambda x: -4', y='-10')),
  t(r'\(y = -\frac{1}{2} \cdot f(x) + 3\)', r'\(Q(6 \mid 5)\)', r'Zuerst multiplizieren, dann addieren:\[ -\frac{1}{2} \cdot (-4) + 3 = 2 + 3 = 5 \]', 'punkt(6, -0.5*-4 + 3)', werte=dict(f='lambda x: -4', y='5')),
  t(r'\(y = f(2x)\)', r'\(Q(3 \mid -4)\)', r'Den Wert \(-4\) liefert \(f\) an der Stelle \(6\). In der Klammer steht \(2x\), also muss \(2x = 6\) sein:\[ x = 3 \]Der Graph wird in \(x\)-Richtung auf die Hälfte gestaucht, die Höhe bleibt.', 'punkt(6/2, -4)', werte=dict(f='lambda x: -4', y='-4', x='3')),
 ]),

 dict(id='k26', kompetenz='3.1-5', stufe='kern', titel='Zuordnen: Was ist mit f geschehen?', rechner=False, lernen='p6',
  auftrag=r'Oben ist der Graph von \(f\). Welches Bild gehört zur Gleichung? Ein Bild bleibt übrig.', bild=BILD_WANDEL, auswahl=list(WANDEL), teile=[
  t(r'\(y = -f(x)\)', 'Bild B', r'Jede Höhe wechselt das Vorzeichen: Der Graph ist an der \(x\)-Achse gespiegelt.', 'bild_zu(WANDEL, lambda x: -f2(x))', werte=dict(f='lambda x: 1', y='-1'), platz=0),
  t(r'\(y = f(-x)\)', 'Bild E', r'Links und rechts sind vertauscht: Der Graph ist an der \(y\)-Achse gespiegelt. Aus der Ecke \((3 \mid 0)\) wird \((-3 \mid 0)\).', 'bild_zu(WANDEL, lambda x: f2(-x))', werte=dict(f='lambda x: 1', y='1'), platz=0),
  t(r'\(y = f(2x)\)', 'Bild C', r'Jede Stelle wird halbiert, die Höhen bleiben: Aus der Ecke \((3 \mid 0)\) wird \((1.5 \mid 0)\). Der Graph ist in \(x\)-Richtung gestaucht.', 'bild_zu(WANDEL, lambda x: f2(2*x))', werte=dict(f='lambda x: 1', y='1'), platz=0),
  t(r'\(y = 2 \cdot f(x)\)', 'Bild F', r'Jede Höhe wird verdoppelt, die Stellen bleiben: Aus der Ecke \((0 \mid 2)\) wird \((0 \mid 4)\). Die Nullstellen bleiben gleich.', 'bild_zu(WANDEL, lambda x: 2*f2(x))', werte=dict(f='lambda x: 1', y='2'), platz=0),
  t(r'\(y = f(x + 1)\)', 'Bild D', r'\(x + 1\) verschiebt um \(1\) nach links. Aus der Ecke \((3 \mid 0)\) wird \((2 \mid 0)\). In Bild A ist der Graph nach rechts verschoben, dort stünde \(x - 1\).', 'bild_zu(WANDEL, lambda x: f2(x + 1))', werte=dict(f='lambda x: 1', y='1'), platz=0),
 ]),

 dict(id='k27', kompetenz='3.1-5', stufe='kern', titel='Parameter lesen', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Der Graph von \(g(x) = a \cdot f(x - u) + v\) entsteht aus dem Graphen von \(f\). Bestimme \(a\), \(u\) und \(v\) und beschreibe die Wirkung.', teile=[
  t(r'\(f(x) = 2^x\), \(g(x) = 4 - 2^{x + 1}\)', r'Zum Beispiel \(a = -1\), \(u = -1\), \(v = 4\)', r'Umordnen: \(g(x) = -2^{x + 1} + 4\). An der \(x\)-Achse spiegeln, dann um \(1\) nach links und um \(4\) nach oben verschieben.<br>Auch richtig ist \(a = -2\), \(u = 0\), \(v = 4\), denn \(2^{x + 1} = 2 \cdot 2^x\): Verschieben nach links wirkt hier wie Strecken.', '(-1, -1, 4, gleich(4 - 2**(x + 1), -1*2**(x - (-1)) + 4), gleich(4 - 2**(x + 1), -2*2**(x - 0) + 4))', werte=dict(a=['-1', '-2'], u=['-1', '0']), f='2**x', g='4 - 2**(x + 1)'),
  t(r'\(f(x) = \frac{1}{x}\), \(g(x) = 2 - \frac{5}{x - 3}\)', r'\(a = -5\), \(u = 3\), \(v = 2\)', r'\[ g(x) = -5 \cdot \frac{1}{x - 3} + 2 \]Mit dem Faktor \(5\) in \(y\)-Richtung strecken, an der \(x\)-Achse spiegeln, dann um \(3\) nach rechts und um \(2\) nach oben verschieben.', '(-5, 3, 2, gleich(2 - 5/(x - 3), -5*(1/(x - 3)) + 2))', f='1/x', g='2 - 5/(x - 3)'),
  t(r'\(f(x) = x^2\), \(g(x) = x^2 - 10x + 21\)', r'\(a = 1\), \(u = 5\), \(v = -4\)', r'Zuerst quadratisch ergänzen:\[ g(x) = x^2 - 10x + 25 - 25 + 21 \]\[ = (x - 5)^2 - 4 \]Um \(5\) nach rechts und um \(4\) nach unten verschieben, die Form bleibt.', '(1, 5, -4, gleich(x**2 - 10*x + 21, 1*(x - 5)**2 - 4))', f='x**2', g='x**2 - 10*x + 21'),
 ]),

 dict(id='k28', kompetenz='3.1-5', stufe='kern', titel='Eins nach dem andern', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Führe die Schritte in der angegebenen Reihenfolge aus und gib die Gleichung des letzten Graphen an.', teile=[
  t(r'\(y = \sqrt{x}\): zuerst in \(y\)-Richtung mit dem Faktor \(3\) strecken, dann um \(4\) nach unten verschieben', r'\(y = 3\sqrt{x} - 4\)', r'Strecken gibt \(3\sqrt{x}\). Danach kommt \(-4\) dazu.', '3*sqrt(x) - 4', werte=dict(y=['sqrt(x)', '3*sqrt(x) - 4'])),
  t(r'\(y = \sqrt{x}\): zuerst um \(4\) nach unten verschieben, dann in \(y\)-Richtung mit dem Faktor \(3\) strecken', r'\(y = 3\sqrt{x} - 12\)', r'Verschieben gibt \(\sqrt{x} - 4\). Der Faktor wirkt auf die ganze Höhe, darum die Klammer:\[ 3\left(\sqrt{x} - 4\right) = 3\sqrt{x} - 12 \]Die Verschiebung wird mitgestreckt. Die Reihenfolge spielt hier eine Rolle.', '3*(sqrt(x) - 4)', werte=dict(y=['sqrt(x)', '3*sqrt(x) - 12'])),
  t(r'\(y = \frac{1}{x}\): zuerst um \(2\) nach links verschieben, dann an der \(y\)-Achse spiegeln', r'\(y = \frac{1}{-x + 2}\)', r'Nach links gibt \(\frac{1}{x + 2}\). Spiegeln an der \(y\)-Achse heisst: \(x\) durch \(-x\) ersetzen, sonst nichts ändern:\[ \frac{1}{-x + 2} \]Kontrolle: Die senkrechte Asymptote wandert von \(0\) nach \(-2\) und durch das Spiegeln nach \(2\).', '1/(2 - x)', werte=dict(y=['1/x', '1/(2 - x)'])),
 ]),

 dict(id='k29', kompetenz='3.1-5', stufe='kern', titel='Am Term gerechnet', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r'Der Graph von \(f(x) = x^2 - 3x + 4\) wird abgebildet. Gib die Gleichung des neuen Graphen an und multipliziere aus.', teile=[
  t(r'an der \(x\)-Achse spiegeln, dann um \(1\) nach oben verschieben', r'\(y = -x^2 + 3x - 3\)', r'\[ -f(x) + 1 = -(x^2 - 3x + 4) + 1 \]\[ = -x^2 + 3x - 3 \]Das Minus gilt für den ganzen Term.', '-(x**2 - 3*x + 4) + 1', f='x**2 - 3*x + 4', y='-x**2 + 3*x - 3'),
  t(r'in \(x\)-Richtung mit dem Faktor \(\frac{1}{2}\) stauchen', r'\(y = 4x^2 - 6x + 4\)', r'Innen wirkt es gegenläufig: Für den Faktor \(\frac{1}{2}\) wird \(x\) durch \(2x\) ersetzt.\[ f(2x) = (2x)^2 - 3 \cdot 2x + 4 \]\[ = 4x^2 - 6x + 4 \]', '(2*x)**2 - 3*(2*x) + 4', f='x**2 - 3*x + 4', y='4*x**2 - 6*x + 4'),
  t(r'am Ursprung spiegeln', r'\(y = -x^2 - 3x - 4\)', r'Aus dem Punkt \((x \mid y)\) wird \((-x \mid -y)\). Das ist die Spiegelung an beiden Achsen nacheinander:\[ f(-x) = (-x)^2 - 3(-x) + 4 = x^2 + 3x + 4 \]\[ -f(-x) = -(x^2 + 3x + 4) \]\[ = -x^2 - 3x - 4 \]', '-((-x)**2 - 3*(-x) + 4)', f='x**2 - 3*x + 4', y='-x**2 - 3*x - 4'),
 ]),

 dict(id='k30', kompetenz='3.1-5', stufe='kern', titel='Verwandelte Graphen zeichnen', rechner=False, lernen='p7', karo=95, lang=True, terme=False,
  auftrag=r'Der Graph von \(f\) ist der Streckenzug durch \(A(-4 \mid 1)\), \(B(-2 \mid -1)\), \(C(1 \mid 2)\) und \(D(3 \mid 2)\). Zeichne den neuen Graphen und gib die Bilder der vier Ecken an.',
  bild=graph('Streckenzug f durch A(−4 | 1), B(−2 | −1), C(1 | 2) und D(3 | 2).', (-5, 5, -3, 4), [dict(f=f3, farbe=BLAU, name='f', bei=2.2, dx=0, dy=20)], [dict(x=x, y=y, name=n, dx=dx, dy=dy) for (x, y), n, dx, dy in zip(F3, 'ABCD', (-2, 10, -2, 6), (-9, 17, -9, -9))], einheit=(24, 24), text=(2, 2)), teile=[
  t(r'\(y = f(x - 2) - 1\)', r"\(A'(-2 \mid 0)\), \(B'(0 \mid -2)\), \(C'(3 \mid 1)\), \(D'(5 \mid 1)\)" + graph('Grau f, grün der neue Streckenzug durch (−2 | 0), (0 | −2), (3 | 1) und (5 | 1).', (-5, 6, -3, 4), [dict(f=f3, farbe=GRAU, art='5 4'), dict(f=lambda x: f3(x - 2) - 1, farbe=GRUEN)], strich(lambda x, y: (x + 2, y - 1), (0, -11), (13, 15), (0, -10), (2, -10)), einheit=(24, 24), text=(4, 3)),
    r'\(x - 2\) schiebt um \(2\) nach rechts, \(-1\) um \(1\) nach unten: Jede Stelle wird um \(2\) grösser, jede Höhe um \(1\) kleiner.', '(punkt(-4 + 2, 1 - 1), punkt(-2 + 2, -1 - 1), punkt(1 + 2, 2 - 1), punkt(3 + 2, 2 - 1))', werte=dict(f='lambda x: 1', y='0'), platz=0),
  t(r'\(y = -2 \cdot f(x)\)', r"\(A'(-4 \mid -2)\), \(B'(-2 \mid 2)\), \(C'(1 \mid -4)\), \(D'(3 \mid -4)\)" + graph('Grau f, grün der neue Streckenzug durch (−4 | −2), (−2 | 2), (1 | −4) und (3 | −4).', (-5, 5, -5, 4), [dict(f=f3, farbe=GRAU, art='5 4'), dict(f=lambda x: -2 * f3(x), farbe=GRUEN)], strich(lambda x, y: (x, -2 * y), (0, 18), (0, -10), (0, 18), (2, 18)), einheit=(24, 24), text=(2, 3)),
    r'Die Stellen bleiben, jede Höhe wird mit \(-2\) multipliziert. Der Graph ist gestreckt und an der \(x\)-Achse gespiegelt.', '(punkt(-4, -2*1), punkt(-2, -2*-1), punkt(1, -2*2), punkt(3, -2*2))', werte=dict(f='lambda x: 1', y='-2'), platz=0),
  t(r'\(y = f(-x) + 1\)', r"\(A'(4 \mid 2)\), \(B'(2 \mid 0)\), \(C'(-1 \mid 3)\), \(D'(-3 \mid 3)\)" + graph('Grau f, grün der neue Streckenzug durch (−3 | 3), (−1 | 3), (2 | 0) und (4 | 2).', (-5, 5, -3, 5), [dict(f=f3, farbe=GRAU, art='5 4'), dict(f=lambda x: f3(-x) + 1, farbe=GRUEN)], strich(lambda x, y: (-x, y + 1), (4, -10), (0, 19), (2, -10), (0, -10)), einheit=(24, 24), text=(4, 3)),
    r'\(-x\) spiegelt an der \(y\)-Achse, jede Stelle wechselt das Vorzeichen. Danach wird jede Höhe um \(1\) grösser.', '(punkt(4, 1 + 1), punkt(2, -1 + 1), punkt(-1, 2 + 1), punkt(-3, 2 + 1))', werte=dict(f='lambda x: 1', y='2'), platz=0),
 ]),

 # ══ 3.1-5 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v6', kompetenz='3.1-5', stufe='vertiefung', titel='Schritt für Schritt', rechner=False, bereich=(-9, 9), lernen='p7', lang=True, terme=False,
  auftrag='Achte auf die Reihenfolge und schreib nach jedem Schritt die Gleichung auf.', teile=[
  t(r'\(f(x) = \sqrt{x}\): um \(3\) nach rechts verschieben, an der \(y\)-Achse spiegeln, in \(y\)-Richtung mit dem Faktor \(2\) strecken, um \(5\) nach unten verschieben', r'\(y = 2\sqrt{-x - 3} - 5\)', r'Nach rechts: \(\sqrt{x - 3}\)<br>An der \(y\)-Achse spiegeln, nur \(x\) durch \(-x\) ersetzen: \(\sqrt{-x - 3}\)<br>Strecken: \(2\sqrt{-x - 3}\)<br>Nach unten: \(2\sqrt{-x - 3} - 5\)<br>Kontrolle mit dem Startpunkt: \((0 \mid 0)\) wandert nach \((3 \mid 0)\), \((-3 \mid 0)\) und \((-3 \mid -5)\).',
    '2*sqrt((-x) - 3) - 5', y='2*sqrt(-x - 3) - 5', bedingung='x < -3.5'),
  t(r'\(f(x) = 2^x\): in \(x\)-Richtung mit dem Faktor \(\frac{1}{3}\) stauchen, um \(2\) nach links verschieben, an der \(x\)-Achse spiegeln, um \(1\) nach oben verschieben', r'\(y = -2^{3x + 6} + 1\)', r'Stauchen, \(x\) durch \(3x\) ersetzen: \(2^{3x}\)<br>Nach links, \(x\) durch \(x + 2\) ersetzen: \(2^{3(x + 2)} = 2^{3x + 6}\)<br>Spiegeln: \(-2^{3x + 6}\)<br>Nach oben: \(-2^{3x + 6} + 1\)<br>Die Verschiebung betrifft nur \(x\), nicht \(3x\). Darum steht im Exponenten \(+6\) und nicht \(+2\).',
    '-(2**(3*(x + 2))) + 1', f='2**x', y='-2**(3*x + 6) + 1', bedingung='x < 3'),
  t(r'Umgekehrt: Mit welchen Schritten entsteht der Graph von \(y = \log_2(8 - 4x)\) aus dem Graphen der Grundfunktion \(\log_2(x)\)?', r'An der \(y\)-Achse spiegeln, in \(x\)-Richtung mit dem Faktor \(\frac{1}{4}\) stauchen, um \(2\) nach rechts verschieben',
    r'Zuerst den Faktor bei \(x\) ausklammern:\[ 8 - 4x = -4(x - 2) \]Das Minus spiegelt an der \(y\)-Achse: \(\log_2(-x)\)<br>Der Faktor \(4\) staucht: \(\log_2(-4x)\)<br>\(x - 2\) schiebt um \(2\) nach rechts: \(\log_2(-4(x - 2)) = \log_2(8 - 4x)\)<br>Kontrolle: Die senkrechte Asymptote liegt bei \(2\).<br>'
    r'Auch richtig: statt zu stauchen um \(2\) nach oben verschieben, denn \(\log_2(4) = 2\).',
    '(None, None, 1/4, 2, gleich(log(2, -4*(x - 2)), log(2, 8 - 4*x)), gleich(log(2, -(x - 2)) + 2, log(2, 8 - 4*x)))', y='log(2, 8 - 4*x)', bedingung='x < -0.5'),
 ]),

 dict(id='v7', kompetenz='3.1-5', stufe='vertiefung', titel='Andere Spiegelachsen', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Der Graph von \(f(x) = x^2 - 6x\) wird gespiegelt. Gib die Gleichung des Spiegelbilds an und multipliziere aus.', teile=[
  t(r'an der waagrechten Geraden \(y = 3\)', r'\(y = -x^2 + 6x + 6\)', r'Die Spiegelgerade liegt immer in der Mitte zwischen Punkt und Bildpunkt. Ist die neue Höhe \(h\), so gilt:\[ \frac{f(x) + h}{2} = 3 \]\[ h = 6 - f(x) = -x^2 + 6x + 6 \]Kontrolle: Der Scheitel \((3 \mid -9)\) liegt \(12\) unter der Geraden, sein Bild \((3 \mid 15)\) liegt \(12\) darüber.', '2*3 - (x**2 - 6*x)', f='x**2 - 6*x', werte=dict(h='6 - x**2 + 6*x', y=['-x**2 + 6*x + 6', '3'])),
  t(r'an der senkrechten Geraden \(x = 1\)', r'\(y = x^2 + 2x - 8\)', r'Gleich hoch wie an der Stelle \(x\) war der Graph vorher an der Stelle \(2 - x\), denn \(1\) ist die Mitte von \(x\) und \(2 - x\).\[ f(2 - x) = (2 - x)^2 - 6(2 - x) \]\[ = 4 - 4x + x^2 - 12 + 6x \]\[ = x^2 + 2x - 8 \]Kontrolle: Der Scheitel wandert von der Stelle \(3\) nach \(-1\).', '(2 - x)**2 - 6*(2 - x)', f='x**2 - 6*x', werte=dict(y='x**2 + 2*x - 8', x=['x', '1'])),
  t(r'am Punkt \(P(5 \mid 0)\)', r'\(y = -x^2 + 14x - 40\)', r'Bei der Punktspiegelung wechselt die Höhe das Vorzeichen, und die Stelle wird zu \(10 - x\), denn \(5\) ist die Mitte von \(x\) und \(10 - x\).\[ -f(10 - x) = -\left((10 - x)^2 - 6(10 - x)\right) \]\[ = -(100 - 20x + x^2 - 60 + 6x) \]\[ = -x^2 + 14x - 40 \]Kontrolle: Der Scheitel wandert von \((3 \mid -9)\) nach \((7 \mid 9)\).', '-((10 - x)**2 - 6*(10 - x))', f='x**2 - 6*x', werte=dict(y='-x**2 + 14*x - 40', P='punkt(5, 0)')),
 ]),

 # ══ 3.1-5 Zusatz ══════════════════════════════════════════════════════════════════════════════════
 dict(id='z2', kompetenz='3.1-5', stufe='zusatz', titel='Zwei Wege, ein Graph', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Zeige mit einer Rechnung, dass beide Wege denselben Graphen geben.', teile=[
  t(r'\(y = 2^x\): um \(3\) nach links verschieben oder in \(y\)-Richtung mit dem Faktor \(8\) strecken', r'Beide Wege geben \(y = 8 \cdot 2^x\).', r'Der erste Weg gibt \(2^{x + 3}\). Eine Summe im Exponenten gehört zu einem Produkt:\[ 2^{x + 3} = 2^x \cdot 2^3 = 8 \cdot 2^x \]Das ist der zweite Weg.', '2**(x + 3)', werte=dict(y=['8*2**x', '2**x'])),
  t(r'\(y = \sqrt{x}\): in \(x\)-Richtung mit dem Faktor \(\frac{1}{9}\) stauchen oder in \(y\)-Richtung mit dem Faktor \(3\) strecken', r'Beide Wege geben \(y = 3\sqrt{x}\).', r'Stauchen heisst \(x\) durch \(9x\) ersetzen:\[ \sqrt{9x} = \sqrt{9} \cdot \sqrt{x} = 3\sqrt{x} \]', 'sqrt(9*x)', werte=dict(y=['3*sqrt(x)', 'sqrt(x)'])),
  t(r'\(y = \frac{1}{x}\): in beiden Richtungen mit demselben Faktor \(k \gt 0\) strecken oder nur in \(y\)-Richtung mit dem Faktor \(k^2\)', r'Beide Wege geben \(y = \frac{k^2}{x}\).', r'In \(x\)-Richtung mit \(k\) strecken heisst \(x\) durch \(\frac{x}{k}\) ersetzen, in \(y\)-Richtung kommt der Faktor \(k\) davor:\[ k \cdot \frac{1}{\frac{x}{k}} = k \cdot \frac{k}{x} = \frac{k^2}{x} \]Alle Hyperbeln \(y = \frac{a}{x}\) mit \(a \gt 0\) sind also Vergrösserungen oder Verkleinerungen von \(y = \frac{1}{x}\).', 'k*(1/(x/k))', werte=dict(y=['k**2/x', '1/x', 'a/x'])),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.1-1, 3.1-3', stufe='anwendung', niveau='einfach', titel='Lieferzeit', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Eine Velokurierin fährt \(12\,\text{km}\) mit der mittleren Geschwindigkeit \(v\) (in km/h). Für das Abholen und Übergeben braucht sie zusätzlich \(0.2\) Stunden.', teile=[
  t(r'Gib die gesamte Zeit \(t(v)\) in Stunden an. Was bedeutet die waagrechte Asymptote des Graphen?', r'\(t(v) = \frac{12}{v} + 0.2\). Unter \(0.2\) Stunden (\(12\) Minuten) kommt sie nie, auch wenn sie noch so schnell fährt.', r'Fahrzeit ist Weg durch Geschwindigkeit, dazu kommen \(0.2\) Stunden:\[ t(v) = \frac{12}{v} + 0.2 \]Für grosse \(v\) wird \(\frac{12}{v}\) beinahe \(0\). Der Graph nähert sich der Höhe \(0.2\), das sind \(0.2 \cdot 60 = 12\) Minuten.', '(12/v + 0.2, 0.2, 0.2*60)', werte=dict(t='lambda v: 12/v + 0.2')),
  t(r'Die Lieferung soll höchstens \(48\) Minuten dauern. Wie schnell muss sie mindestens fahren?', r'Mindestens \(20\,\frac{\text{km}}{\text{h}}\)', r'\(48\) Minuten sind \(0.8\) Stunden.\[ \frac{12}{v} + 0.2 \leq 0.8 \]\[ \frac{12}{v} \leq 0.6 \]\(v\) ist positiv, darum darf man mit \(v\) multiplizieren:\[ 12 \leq 0.6v \]\[ v \geq 20 \]Der Graph fällt: Wer schneller fährt, bleibt unter der Grenze.', '12/(48/60 - 0.2)', werte=dict(v='20')),
 ]),

 dict(id='a2', kompetenz='3.1-3, 3.1-5', stufe='anwendung', niveau='einfach', titel='Hochwasser', rechner=False, lernen='p7', lang=True, terme=False, bild=BILD_WELLE,
  auftrag=r'Der Graph zeigt den Wasserstand \(p(t)\) eines Flusses in Metern, \(t\) Stunden nach Mitternacht, an der Messstelle A. Weiter flussabwärts liegt die Messstelle B. Dort gilt \(q(t) = 0.6 \cdot p(t - 3) + 1\).', teile=[
  t(r'Zwischen welchen Zeiten steht das Wasser bei A höher als \(2\,\text{m}\)?', r'Zwischen \(6\) Uhr und \(18\) Uhr', r'Gesucht ist, wo der Graph über der Höhe \(2\) liegt: \(p(t) \gt 2\). Er steigt von \(4\) bis \(10\) Uhr um \(3\,\text{m}\), also um \(0.5\,\text{m}\) pro Stunde, und erreicht die Höhe \(2\) um \(6\) Uhr. Beim Sinken trifft er sie um \(18\) Uhr.', '(4 + (2 - 1)/((4 - 1)/(10 - 4)), 18)', werte=dict(p='lambda x: 3', t='10')),
  t(r'Wann ist der Höchststand bei B, und wie hoch ist er?', r'Um \(13\) Uhr, \(3.4\,\text{m}\)', r'Bei A liegt der höchste Punkt bei \((10 \mid 4)\). Der Term \(t - 3\) verschiebt ihn um \(3\) nach rechts, die Welle kommt also drei Stunden später an.\[ q(13) = 0.6 \cdot p(10) + 1 = 0.6 \cdot 4 + 1 = 3.4 \]', '(10 + 3, 0.6*4 + 1)', werte=dict(p='lambda x: 4', q='lambda x: 3.4', t='13')),
  t(r'Um wie viele Meter steigt das Wasser bei A und bei B vom Tiefststand zum Höchststand? Welche der Zahlen \(0.6\), \(3\) und \(1\) in der Gleichung ist für den Unterschied verantwortlich?', r'Bei A um \(3\,\text{m}\), bei B um \(1.8\,\text{m}\). Verantwortlich ist der Faktor \(0.6\).', r'Bei A steigt es von \(1\,\text{m}\) auf \(4\,\text{m}\). Bei B ist der Tiefststand \(0.6 \cdot 1 + 1 = 1.6\), der Höchststand \(3.4\), der Anstieg also \(3.4 - 1.6 = 1.8\). Das ist \(0.6\)-mal so viel wie bei A: Der Faktor \(0.6\) staucht alle Höhenunterschiede. Die Zahl \(3\) verschiebt die Welle in der Zeit, die Zahl \(1\) hebt das ganze Niveau.', '(4 - 1, (0.6*4 + 1) - (0.6*1 + 1))'),
 ]),

 dict(id='a3', kompetenz='3.1-1, 3.1-2, 3.1-3', stufe='anwendung', niveau='mittel', titel='Licht im Gewölbe', rechner=True, lernen='p9', lang=True, terme=False, bild=gewoelbe(-2.5),
  auftrag=r'Ein Gewölbe hat einen parabelförmigen Querschnitt. Am Boden ist es \(12\,\text{m}\) breit, in der Mitte \(6\,\text{m}\) hoch. Der Ursprung liegt in der Mitte des Bodens, eine Einheit ist \(1\,\text{m}\).', teile=[
  t(r'Bestimme die Gleichung der Parabel.', r'\(y = -\frac{1}{6}x^2 + 6\)', r'Der Scheitel ist \((0 \mid 6)\), also \(y = ax^2 + 6\). Der rechte Fuss \((6 \mid 0)\) liegt darauf:\[ 0 = 36a + 6 \]\[ a = -\frac{1}{6} \]', '(-x**2/6 + 6, gleich(-36/6 + 6, 0))', werte=dict(y='-x**2/6 + 6', a='-1/6')),
  t(r'Am linken Fuss des Gewölbes steht ein Scheinwerfer. Sein Strahl hat die Steigung \(0.5\). Wo trifft er auf das Gewölbe?', r'Im Punkt \(T(3 \mid 4.5)\)', r'Gerade durch \((-6 \mid 0)\) mit der Steigung \(0.5\): \(y = 0.5(x + 6)\). Gleichsetzen:\[ -\frac{1}{6}x^2 + 6 = 0.5x + 3 \]\[ x^2 + 3x - 18 = 0 \]\[ (x + 6)(x - 3) = 0 \]\(-6\) ist der Standort des Scheinwerfers, der Strahl trifft bei \(3\) auf. Die Höhe ist \(0.5 \cdot (3 + 6) = 4.5\).' + gewoelbe(3, [dict(x=3, y=4.5, name='T', dx=12, dy=-6)], ' bis zum Punkt T auf dem Bogen'), '(punkt(3, 0.5*(3 + 6)), gleich(-9/6 + 6, 0.5*(3 + 6)))', werte=dict(y='0.5*(x + 6)', x=['x', '3', '-6'])),
  t(r'In einem Streifen in der Mitte ist das Gewölbe mindestens \(2.5\,\text{m}\) hoch. Wie breit ist er, auf zwei Dezimalen?', r'\(9.17\,\text{m}\)', r'\[ -\frac{1}{6}x^2 + 6 \geq 2.5 \]\[ x^2 \leq 21 \]Das gilt zwischen \(-\sqrt{21}\) und \(\sqrt{21}\). Die Breite ist:\[ 2 \cdot \sqrt{21} \approx 9.17 \][[2×√(21)|9.16515139]]', '2*sqrt((6 - 2.5)*6)', werte=dict(x='4')),
 ]),

 dict(id='a4', kompetenz='3.1-3, 3.1-4', stufe='anwendung', niveau='mittel', titel='Der beste Preis', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag=r'Ein Schulteam verkauft Kapuzenpullover. Zum Preis von \(45\) CHF würden \(80\) Stück verkauft. Eine Umfrage zeigt: Mit jedem Franken, um den der Preis sinkt, kommen \(4\) Stück dazu. \(x\) ist die Preissenkung in Franken.', teile=[
  t(r'Stelle die Einnahmen \(E(x)\) in CHF als Funktion von \(x\) auf und gib die Definitionsmenge an.', r'\(E(x) = -4x^2 + 100x + 3600\), Definitionsmenge \(\left[0; 45\right]\)', r'Einnahmen sind Preis mal Stückzahl. Der Preis ist \(45 - x\), die Stückzahl \(80 + 4x\).\[ E(x) = (45 - x)(80 + 4x) \]\[ = 3600 + 180x - 80x - 4x^2 \]\[ = -4x^2 + 100x + 3600 \]Der Preis kann höchstens um \(45\) CHF sinken, sonst wird er negativ.', "((45 - x)*(80 + 4*x), bereich('x >= 0 and 45 - x >= 0'))", werte=dict(E='lambda x: (45 - x)*(80 + 4*x)')),
  t(r'Bei welchem Preis sind die Einnahmen am grössten, und wie gross sind sie?', r'Preis \(32.50\) CHF, Einnahmen \(4225\) CHF', r'Die Nullstellen von \(E(x) = (45 - x)(80 + 4x)\) sind \(45\) und \(-20\). Der Scheitel liegt in der Mitte:\[ x = \frac{45 + (-20)}{2} = 12.5 \]Diese Zahl liegt in der Definitionsmenge. Der Preis ist \(45 - 12.5 = 32.5\), verkauft werden \(80 + 4 \cdot 12.5 = 130\) Stück.\[ E(12.5) = 32.5 \cdot 130 = 4225 \]', '(45 - hoch(lambda x: (45 - x)*(80 + 4*x), 0, 45, True), hoch(lambda x: (45 - x)*(80 + 4*x), 0, 45))', werte=dict(E='lambda x: (45 - x)*(80 + 4*x)', x='12.5')),
  t(r'Bei welchen Preisen betragen die Einnahmen mindestens \(4000\) CHF?', r'Von \(25\) CHF bis \(40\) CHF', r'\[ -4x^2 + 100x + 3600 \geq 4000 \]\[ x^2 - 25x + 100 \leq 0 \]\[ (x - 5)(x - 20) \leq 0 \]Die nach oben geöffnete Parabel liegt zwischen \(5\) und \(20\) unter der \(x\)-Achse. Eine Senkung um \(5\) bis \(20\) CHF gibt Preise von \(40\) bis \(25\) CHF.', '(45 - nullstellen(lambda x: (45 - x)*(80 + 4*x) - 4000, 10, 45)[0], 45 - nullstellen(lambda x: (45 - x)*(80 + 4*x) - 4000, 0, 10)[0])', werte=dict(x='10')),
 ]),

 dict(id='a5', kompetenz='3.1-3, 3.1-4', stufe='anwendung', niveau='mittel', titel='Leistung einer Batterie', rechner=True, lernen='p12', lang=True, terme=False,
  auftrag=r'Eine Batterie mit \(12\,\text{V}\) Spannung und \(2\,\text{Ohm}\) Innenwiderstand ist an einen Widerstand \(R\) angeschlossen. Dieser nimmt die Leistung \(P(R) = \frac{144R}{(R + 2)^2}\) auf (\(R\) in Ohm, \(P\) in Watt).', teile=[
  t(r'Bei welchem \(R\) ist die Leistung am grössten (auf eine Dezimale), und wie gross ist sie dann?', r'Bei \(R = 2.0\,\text{Ohm}\), Leistung \(18\,\text{W}\)', TAB + r' Der Rechner nimmt \(x\) statt \(R\).<br>Start \(1\), Step \(1\):\[ P(1) = 16 \]\[ P(2) = 18 \]\[ P(3) = 17.28 \]Das Maximum liegt zwischen \(1\) und \(3\). Start \(1\), Step \(0.1\):\[ P(1.9) \approx 17.988 \]\[ P(2.0) = 18 \]\[ P(2.1) \approx 17.989 \]', '(hoch(lambda R: 144*R/(R + 2)**2, 0, 50, True), hoch(lambda R: 144*R/(R + 2)**2, 0, 50))', werte=dict(P='lambda R: 144*R/(R + 2)**2', R='2')),
  t(r'Für welche \(R\) beträgt die Leistung mindestens \(16\,\text{W}\)? Löse mit einer Rechnung.', r'Von \(1\,\text{Ohm}\) bis \(4\,\text{Ohm}\)', r'\[ \frac{144R}{(R + 2)^2} \geq 16 \]Der Nenner ist positiv, darum darf man mit ihm multiplizieren:\[ 144R \geq 16(R + 2)^2 \]\[ 9R \geq R^2 + 4R + 4 \]\[ R^2 - 5R + 4 \leq 0 \]\[ (R - 1)(R - 4) \leq 0 \]Das gilt zwischen den Nullstellen \(1\) und \(4\).', '(nullstellen(lambda R: 144*R/(R + 2)**2 - 16, 0.1, 2)[0], nullstellen(lambda R: 144*R/(R + 2)**2 - 16, 2, 40)[0])', werte=dict(R='2')),
 ]),

 dict(id='a6', kompetenz='3.1-3, 3.1-4', stufe='anwendung', niveau='anspruchsvoll', titel='Infotafel', rechner=True, lernen='p12', lang=True, terme=False, bild=infotafel(),
  auftrag=r'Auf einer rechteckigen Tafel soll ein Feld von \(600\,\text{cm}^2\) bedruckt werden. Oben und unten bleibt ein Rand von \(4\,\text{cm}\), links und rechts von \(2.5\,\text{cm}\) (Bild nicht massstäblich). Die Tafel soll möglichst wenig Material brauchen.', teile=[
  t(r'Stelle die Fläche \(F(x)\) der ganzen Tafel in \(\text{cm}^2\) als Funktion der Breite \(x\) des bedruckten Feldes auf.', r'\(F(x) = 8x + \frac{3000}{x} + 640\) mit \(x \gt 0\)', r'Nebenbedingung: \(x \cdot y = 600\), also \(y = \frac{600}{x}\). Die Tafel ist \(x + 5\) breit und \(y + 8\) hoch.\[ F(x) = (x + 5)\left(\frac{600}{x} + 8\right) \]\[ = 600 + 8x + \frac{3000}{x} + 40 \]\[ = 8x + \frac{3000}{x} + 640 \]', '(x + 2*2.5)*(600/x + 2*4)', werte=dict(F='lambda x: (x + 5)*(600/x + 8)', y='600/x'), platz=30),
  t(r'Für welches \(x\) braucht die Tafel am wenigsten Material (auf eine Dezimale), und wie gross ist sie dann (auf ganze \(\text{cm}^2\))?', r'\(x \approx 19.4\,\text{cm}\), Fläche \(950\,\text{cm}^2\)', r'Die Zielfunktion ist nicht quadratisch. ' + TAB + r'<br>Start \(10\), Step \(1\): Der kleinste Wert steht bei \(19\).\[ F(18) \approx 950.67 \]\[ F(19) \approx 949.89 \]\[ F(20) = 950 \]Start \(18\), Step \(0.1\):\[ F(19.3) \approx 949.840 \]\[ F(19.4) \approx 949.839 \]\[ F(19.5) \approx 949.846 \]'
    r'Am kleinsten ist der Wert bei \(19.4\). Mit den Rändern ist die Tafel dann \(19.4 + 5 = 24.4\) cm breit.', '(tief(lambda x: (x + 5)*(600/x + 8), 1, 100, True), tief(lambda x: (x + 5)*(600/x + 8), 1, 100))', werte=dict(F='lambda x: (x + 5)*(600/x + 8)', x='19.4'), platz=40),
  t(r'Die Tafel darf höchstens \(1000\,\text{cm}^2\) gross sein. Zwischen welchen Breiten \(x\) des Feldes kann man wählen? Gib die Grenzen auf eine Dezimale so an, dass die Bedingung sicher erfüllt ist.', r'Von \(11.1\,\text{cm}\) bis \(33.9\,\text{cm}\)', r'\[ 8x + \frac{3000}{x} + 640 \leq 1000 \]Mit \(x \gt 0\) multiplizieren und ordnen:\[ 8x^2 - 360x + 3000 \leq 0 \]\[ x^2 - 45x + 375 \leq 0 \]Die Nullstellen sind:\[ x = \frac{45 \pm \sqrt{45^2 - 4 \cdot 375}}{2} = \frac{45 \pm \sqrt{525}}{2} \][[(45-√(525))÷2|11.04356076]]<br>[[(45+√(525))÷2|33.95643924]]<br>'
    r'Dazwischen ist die Bedingung erfüllt. Die untere Grenze wird auf-, die obere abgerundet, sonst wäre die Tafel zu gross. Kontrolle: \(F(11.1) \approx 999.1\) und \(F(33.9) \approx 999.7\)', '(min(k/10 for k in range(10, 800) if (k/10 + 5)*(6000/k + 8) <= 1000), max(k/10 for k in range(10, 800) if (k/10 + 5)*(6000/k + 8) <= 1000))', werte=dict(F='lambda x: (x + 5)*(600/x + 8)', x=['(45 + sqrt(525))/2', '20']), platz=40),
 ]),
]

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
