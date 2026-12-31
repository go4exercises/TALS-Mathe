r"""Lernpfad 3.3 Quadratische Funktionen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 3.3 wiederholen.
Abgrenzung: Parabeln, ihre drei Formen, Gleichung aufstellen, Schnitt mit Geraden und Parabeln, Berühren, Extremwertaufgaben über den Scheitel.
Funktionsbegriff und Gleichungen am Graphen gehören zu 3.1, Geraden zu 3.2, quadratische Gleichungen und Ungleichungen als Rechentraining
zu 2.2. Extremwerte ohne Ableitung: Scheitel oder Tabellenfunktion.

HILFEN    sp(f) rechnet den Scheitel aus drei Funktionswerten, durch(P, Q, R) die Parabel durch drei Punkte, schluss(f) die Nullstellen.
          bild_zu(f) nennt das Bild mit demselben Graphen, term_zu(Bedingung) den einzigen Eintrag der Liste, der sie erfüllt.
          tief und hoch suchen das Extremum auf einem Raster, unabhängig vom Lösungsweg.
"""
import math
import re

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, figur, name, schrift, strecke, tafel, vieleck
from lernpfad_bild import graph_frei as graph

T3 = 'grundlagen/g3-3-quadratische-funktionen.html'
SEITE = dict(datei='lernpfade/quadratische-funktionen.html', nr='3.3', titel='Quadratische Funktionen', matrix='g3', nav='g3-3',
             lead='42 Aufgaben mit 121 Teilaufgaben, von den drei Formen der Gleichung bis zu Extremwertaufgaben. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Quadratische Gleichungen lösen, zum Beispiel \(x^2 - 3x - 10 = 0\), und Klammern ausmultiplizieren, zum Beispiel '
                       r'\((x - 3)^2 = x^2 - 6x + 9\).',
             vorlink=[('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html'), ('Themenseite Lineare Funktionen', 'grundlagen/g3-2-lineare-funktionen.html')],
             einstieg=[('der Themenseite 3.3', T3)],
             themen=[('Quadratische Funktionen erkennen', T3 + '#definition'),
                     ('Scheitel, Öffnung, Graph', T3 + '#darstellungen'),
                     ('Verschieben, strecken, spiegeln', T3 + '#verschieben'),
                     ('Zwischen den Formen wechseln', T3 + '#umwandeln'),
                     ('Nullstellen und Diskriminante', T3 + '#diskriminante'),
                     ('Gleichung aufstellen', T3 + '#aufstellen'),
                     ('Schnittpunkte und Tangenten', T3 + '#parabel-gerade'),
                     ('Extremwertaufgaben', T3 + '#extremwert'),
                     ('Bögen, Bahnen und andere Modelle', T3 + '#einstieg')],
             kurz=['Formen und Umwandeln', 'Lage der Parabel', 'Gleichung aufstellen', 'Extremwertaufgaben'],
             anwendung='Hier sind die vier Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[45, 70, 52, 55], vertiefung=[10, 28, 12, 28], zusatz=[0, 20, 0, 0], anwendung=70)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.3-1'): 26, ('kern', '3.3-2'): 32, ('kern', '3.3-3'): 16, ('kern', '3.3-4'): 15,
          ('vertiefung', '3.3-1'): 3, ('vertiefung', '3.3-2'): 5, ('vertiefung', '3.3-3'): 2, ('vertiefung', '3.3-4'): 4,
          ('zusatz', '3.3-2'): 4, ('anwendung', ''): 14}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, werte=None, y=None, f=None, g=None, d=None, A=None, x=None, **mehr):
    """Teilaufgabe; y, f, g, d, A sind Terme in x und x die Zahlen, die im Lösungsweg für x stehen (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g), ('d', d), ('A', A)) if s})
    if y:
        w['y'] = y
    if x is not None:
        w['x'] = ['x'] + [str(z) for z in x]
    for k, v in [(k, v) for k, v in w.items() if len(k) == 1 and k != 'x' and isinstance(v, str) and re.fullmatch(r'-?[\d./]+', v)]:
        setze = lambda s: s if s.startswith(f'lambda {k}:') else re.sub(rf'\b{k}\b', f'({v})', s)       # feste Zahlen in die übrigen Terme
        w = {n: ([setze(z) for z in u] if isinstance(u, list) else setze(u)) for n, u in w.items()}
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def abc(f):
    c = f(0)
    return (f(1) + f(-1)) / 2 - c, (f(1) - f(-1)) / 2, c


def sp(f):
    """Scheitel aus drei Funktionswerten."""
    a, b, _ = abc(f)
    return -b / (2 * a), f(-b / (2 * a))


def durch(P, Q, R):
    """Parabel durch drei Punkte (Lagrange) als Funktion."""
    pt = (P, Q, R)
    return lambda x: sum(y * math.prod((x - u) / (v - u) for u, _ in pt if u != v) for v, y in pt)


def schluss(f):
    """Nullstellen, aufsteigend."""
    a, b, c = abc(f)
    D = b * b - 4 * a * c
    return [] if D < -1e-12 else sorted({(-b - math.sqrt(max(D, 0))) / (2 * a), (-b + math.sqrt(max(D, 0))) / (2 * a)})


def art(f):
    """quadratisch, linear oder keines von beiden, aus Differenzen von Funktionswerten bei 1, 2, 3, …"""
    w = [f(k) for k in range(1, 7)]
    d1 = [q - p for p, q in zip(w, w[1:])]
    d2 = [q - p for p, q in zip(d1, d1[1:])]
    gleich_ = lambda z: max(z) - min(z) < 1e-9
    return 'linear' if gleich_(d1) else 'quadratisch' if gleich_(d2) else 'keines von beiden'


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


# k3: Liste von Gleichungen, alle mit a = −1
P0 = lambda x: -(x - 1) * (x - 5)
LISTE = {r'\(y = -x^2 + 6x - 5\)': lambda x: -x * x + 6 * x - 5, r'\(y = -(x - 4)^2 - 1\)': lambda x: -(x - 4) ** 2 - 1, r'\(y = -x(x - 4)\)': lambda x: -x * (x - 4),
         r'\(y = -(x + 2)^2 + 9\)': lambda x: 9 - (x + 2) ** 2, r'\(y = -(x + 2)(x - 2)\)': lambda x: -(x + 2) * (x - 2), r'\(y = -x^2 - 6x - 5\)': lambda x: -x * x - 6 * x - 5}
BILDER = {'Bild A': lambda x: (x - 1) ** 2 - 4, 'Bild B': lambda x: -(x + 2) ** 2 + 2, 'Bild C': lambda x: x * (x - 4) / 2, 'Bild D': lambda x: (x + 1) ** 2 - 4,
          'Bild E': lambda x: -(x - 2) ** 2 + 2, 'Bild F': lambda x: 4 - 2 * x * x}
gleich_f = lambda f, g: all(abs(f(k / 3) - g(k / 3)) < 1e-9 for k in range(-20, 21))


def einzig(treffer):
    return treffer[0] if len(treffer) == 1 else f'{len(treffer)} passen'


term_zu = lambda ja: einzig([n for n, f in LISTE.items() if ja(f)])
bild_zu = lambda f: einzig([n for n, g in BILDER.items() if gleich_f(f, g)])
HILFEN = dict(abc=abc, sp=sp, durch=durch, schluss=schluss, art=art, tief=tief, hoch=hoch, P0=P0, term_zu=term_zu, bild_zu=bild_zu, gleich_f=gleich_f,
              a_ok=lambda f: art(f) == 'quadratisch', dreieck=lambda P, Q, R: abs((Q[0] - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (Q[1] - P[1])) / 2)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def klein(alt, f, fenster=(-5, 5, -5, 5), einheit=(14, 14), text=(2, 2), punkte=()):
    return re.sub(r'max-width:[\d.]+px', 'max-width:230px', graph(alt, fenster, [dict(f=f, farbe=BLAU)], punkte, einheit=einheit, text=text))


def skizze(alt, fenster, *f, punkte=(), einheit=(20, 20), text=(1, 1), **rest):
    return '<br>' + graph(alt, fenster, list(f), punkte, einheit=einheit, text=text, **rest)


def ort(fenster, einheit, schritt=(1, 1)):
    """Dieselbe Umrechnung wie in graph(): Koordinaten in Pixel."""
    links = 30 if fenster[0] > -schritt[0] else 14
    return lambda x, y: (links + (x - fenster[0]) * einheit[0], 14 + (fenster[3] - y) * einheit[1])


def sache(alt, fenster, kurven, achsen, schritt=(1, 1), einheit=(24, 24), text=(1, 1), punkte=(), links=0, extra=''):
    """Graph einer Sachsituation; achsen = ('x', 'in m', 'y', 'in m')."""
    a, b, c, d = achsen
    kursiv = lambda s: f'<tspan font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-weight="600" font-size="112%">{s}</tspan>'
    P = ort(fenster, einheit, schritt)
    ex, uy = P(fenster[1], max(0, fenster[2]))
    ax = P(max(0, fenster[0]), 0)[0]
    schilder = schrift(ex + 10, uy + 31, f'{kursiv(a)} {b}', SCHWARZ, 13, 'end') + schrift(max(ax - 26, 4 - links), -4, f'{kursiv(c)} {d}', SCHWARZ, 13, 'start')
    svg = graph(alt, fenster, kurven, punkte, schritt=schritt, einheit=einheit, text=text, achsen=('', ''), extra=schilder + extra)
    return re.sub(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lambda m: f'viewBox="{-links:g} -23 {float(m[1]) + links:g} {float(m[2]) + 39:g}"', svg, count=1)


def mass(x1, y1, x2, y2, text, dx=0, dy=0, anker='middle'):
    """Masspfeil mit zwei Spitzen und Beschriftung in der Mitte."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return strecke(mx, my, x1, y1, SCHWARZ, 1.1, pfeil=True) + strecke(mx, my, x2, y2, SCHWARZ, 1.1, pfeil=True) + schrift(mx + dx, my + dy, text, SCHWARZ, 14, anker)


BILD_TAFEL = tafel([
    ('Bild A', klein('Nach oben geöffnete Parabel mit tiefstem Punkt (1 | −4).', BILDER['Bild A'])),
    ('Bild B', klein('Nach unten geöffnete Parabel mit höchstem Punkt (−2 | 2).', BILDER['Bild B'])),
    ('Bild C', klein('Nach oben geöffnete, breite Parabel mit tiefstem Punkt (2 | −2) durch den Ursprung und (4 | 0).', BILDER['Bild C'])),
    ('Bild D', klein('Nach oben geöffnete Parabel mit tiefstem Punkt (−1 | −4).', BILDER['Bild D'])),
    ('Bild E', klein('Nach unten geöffnete Parabel mit höchstem Punkt (2 | 2).', BILDER['Bild E'])),
    ('Bild F', klein('Nach unten geöffnete, schmale Parabel mit höchstem Punkt (0 | 4).', BILDER['Bild F']))], 3)

BILD_ABLESEN = tafel([
    ('Graph A', graph('Nach unten geöffnete Parabel mit den markierten Punkten (−1 | 3) und (1 | 1).', (-6, 4, -5, 4), [lambda x: 3 - (x + 1) ** 2 / 2], [(-1, 3), (1, 1)], einheit=(19, 19), text=(2, 2))),
    ('Graph B', graph('Nach oben geöffnete Parabel mit den markierten Punkten (−4 | 0), (2 | 0) und (−1 | −3).', (-7, 5, -4, 6), [lambda x: (x + 4) * (x - 2) / 3], [(-4, 0), (2, 0), (-1, -3)], einheit=(17, 17), text=(2, 2))),
    ('Graph C', graph('Schmale, nach oben geöffnete Parabel mit den markierten Punkten (2 | −4) und (3 | −1).', (-3, 6, -5, 5), [lambda x: 3 * (x - 2) ** 2 - 4], [(2, -4), (3, -1)], einheit=(19, 19), text=(2, 2)))], 3, 200)

# k18: Dreieck mit der Grundseite auf der x-Achse, C bei t = −3 (keine Lösung der Aufgabe)
_F1, _E1 = (-9, 6, -18, 12), (20, 6)
_P1 = ort(_F1, _E1)
_p1 = lambda x: x * x + 4 * x - 12
BILD_DREIECK = graph('Nach oben geöffnete Parabel p, sie schneidet die x-Achse links in A und rechts in B. C liegt auf der Parabel unter der x-Achse, das Dreieck ABC ist gefärbt.', _F1,
                     [dict(f=_p1, farbe=BLAU, name='p', bei=3.4, dx=12, dy=4)],
                     [dict(x=-6, y=0, name='A', dx=-12, dy=-8), dict(x=2, y=0, name='B', dx=13, dy=-8), dict(x=-3, y=_p1(-3), name='C', dx=-4, dy=18)],
                     schritt=(1, 3), einheit=_E1, text=(20, 20), extra=vieleck([_P1(-6, 0), _P1(2, 0), _P1(-3, _p1(-3))], ORANGE, 1.8, 'rgba(184,92,0,0.14)'))


def tunnel():
    """Parabelbogen 5 m breit, 2.5 m hoch, 44 Pixel je Meter."""
    m, x0, y0 = 44, 160, 140
    pt = [(x0 + m * k / 20, y0 - m * (2.5 - 0.4 * (k / 20) ** 2)) for k in range(-50, 51)]
    return figur('Querschnitt: Parabelbogen über dem Boden, am Boden 5 m breit, in der Mitte 2.5 m hoch.', 320, 186,
                 f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pt)}" stroke="{BLAU}" stroke-width="2.6" fill="{BLAU}" fill-opacity="0.08"/>',
                 strecke(16, y0, 304, y0, SCHWARZ, 1.6), mass(x0, y0 - 2, x0, y0 - 2.5 * m + 3, '2.5 m', 8, 5, 'start'), mass(x0 - 2.5 * m, y0 + 16, x0 + 2.5 * m, y0 + 16, '5 m', 0, 19))


def abteile():
    """Drei Abteile an einer Mauer, von oben."""
    x0, y0, b, h = 46, 34, 76, 62
    teile = [f'<rect x="{x0 - 26}" y="{y0 - 14}" width="{3 * b + 52}" height="14" fill="{GRAU}" fill-opacity="0.45"/>', schrift(x0 + 1.5 * b, y0 - 19, 'Mauer', SCHWARZ, 14)]
    teile += [strecke(x0 + k * b, y0, x0 + k * b, y0 + h, BLAU, 4) for k in range(4)]
    teile += [strecke(x0, y0 + h, x0 + 3 * b, y0 + h, ORANGE, 3, '7 4'), mass(x0, y0 + h + 16, x0 + 3 * b, y0 + h + 16, '', 0, 0), name(x0 + 1.5 * b, y0 + h + 35, 'L', SCHWARZ, 17)]
    teile += [name(x0 + k * b + 11, y0 + h / 2 + 5, 'x', BLAU, 17) for k in range(3)] + [name(x0 + 3 * b + 13, y0 + h / 2 + 5, 'x', BLAU, 17)]
    return figur('Drei gleiche Abteile nebeneinander an einer Mauer, von oben gesehen. Vier Wände der Länge x stehen rechtwinklig zur Mauer, davor verläuft ein Gitterzaun der Länge L.', 320, 136, *teile)


BILD_ABSTAND = '<br>' + graph('Nach oben geöffnete Parabel f und steigende Gerade g mit den gemeinsamen Punkten (−2 | 6) und (8 | 16).', (-4, 10, -4, 20),
                     [dict(f=lambda x: x * x / 2 - 2 * x, farbe=BLAU, name='f', bei=6.2, dx=13, dy=6), dict(f=lambda x: x + 8, farbe=ORANGE, name='g', bei=3, dx=-6, dy=-8)],
                     [dict(x=-2, y=6, farbe=SCHWARZ), dict(x=8, y=16, farbe=SCHWARZ)], schritt=(1, 2), einheit=(21, 9), text=(2, 2))


def rechteck():
    """Rechteck 16 auf 10 mit dem Dreieck APQ, gezeichnet für x = 4."""
    m, x0, y0, x = 16, 30, 190, 4
    P = lambda a, b: (x0 + m * a, y0 - m * b)
    A, B, C, D, Pp, Q = P(0, 0), P(16, 0), P(16, 10), P(0, 10), P(16, x), P(16 - x, 10)
    return figur('Rechteck ABCD, A unten links, B unten rechts. P liegt auf BC im Abstand x von B, Q auf CD im Abstand x von C. Das Dreieck APQ ist gefärbt.', 320, 218,
                 vieleck([A, B, C, D], BLAU, 2.2, 'none'), vieleck([A, Pp, Q], ORANGE, 2.2, 'rgba(184,92,0,0.14)'),
                 *(name(p[0] + dx, p[1] + dy, n, f, 16) for p, dx, dy, n, f in ((A, -10, 17, 'A', BLAU), (B, 10, 17, 'B', BLAU), (C, 11, -5, 'C', BLAU), (D, -10, -5, 'D', BLAU), (Pp, 13, 4, 'P', ORANGE), (Q, 0, -9, 'Q', ORANGE))),
                 name(B[0] + 11, (B[1] + Pp[1]) / 2 + 5, 'x', SCHWARZ, 16), name((C[0] + Q[0]) / 2, C[1] - 8, 'x', SCHWARZ, 16))


def strecke_ab():
    """Strecke AB mit Quadrat über AT und Rechteck über TB, gezeichnet für x = 8 (keine Lösung)."""
    m, x0, y0, x = 13, 40, 172, 8
    a, t_, b = x0, x0 + m * x, x0 + 12 * m
    return figur('Strecke AB mit dem Punkt T. Über AT steht ein Quadrat, über TB ein Rechteck, das dreimal so hoch wie breit ist.', 240, 204,
                 vieleck([(a, y0), (t_, y0), (t_, y0 - m * x), (a, y0 - m * x)], BLAU, 2.2, 'rgba(26,79,138,0.10)'),
                 vieleck([(t_, y0), (b, y0), (b, y0 - 3 * m * (12 - x)), (t_, y0 - 3 * m * (12 - x))], ORANGE, 2.2, 'rgba(184,92,0,0.14)'),
                 name(a - 10, y0 + 17, 'A', SCHWARZ, 16), name(t_, y0 + 19, 'T', SCHWARZ, 16), name(b + 10, y0 + 17, 'B', SCHWARZ, 16), name((a + t_) / 2, y0 + 19, 'x', SCHWARZ, 16))


def kette():
    """Zwei Masten, Lichterkette als Parabel, 7 Pixel je Meter."""
    m, x0, y0 = 7, 180, 118
    pt = [(x0 + m * k, y0 - m * (0.0125 * k * k + 7)) for k in range(-20, 21)]
    return figur('Lichterkette zwischen zwei Masten im Abstand von 40 m. Befestigt ist sie in 12 m Höhe, in der Mitte hängt sie 7 m über dem Boden.', 360, 160,
                 strecke(8, y0, 352, y0, SCHWARZ, 1.6), strecke(x0 - 20 * m, y0, x0 - 20 * m, y0 - 13 * m, GRAU, 4), strecke(x0 + 20 * m, y0, x0 + 20 * m, y0 - 13 * m, GRAU, 4),
                 f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pt)}" stroke="{BLAU}" stroke-width="2.4" fill="none"/>',
                 mass(x0, y0 - 1, x0, y0 - 7 * m + 2, '7 m', 8, 5, 'start'), mass(x0 - 20 * m + 14, y0 - 1, x0 - 20 * m + 14, y0 - 12 * m + 6, '12 m', 7, 14, 'start'), mass(x0 - 20 * m, y0 + 15, x0 + 20 * m, y0 + 15, '40 m', 0, 19))


def kanal():
    """Querschnitt: Rechteck der Breite b und Höhe h mit Trennwand in der Mitte."""
    l, r, o, u = 40, 200, 26, 126
    w = (l + r) / 2
    return figur('Querschnitt des Kanals: Rechteck mit der Breite b und der Höhe h, in der Mitte eine vertikale Trennwand der Höhe h.', 240, 154,
                 vieleck([(l, u), (r, u), (r, o), (l, o)], BLAU, 3.4, 'none'), strecke(w, u, w, o, BLAU, 3.4),
                 *(name(w, y, 'b', SCHWARZ, 17) for y in (o - 8, u + 20)), *(name(x + dx, (o + u) / 2 + 6, 'h', SCHWARZ, 17) for x, dx in ((l, -13), (w, 12), (r, 13))))


BILD_TUNNEL, BILD_ABTEILE, BILD_RECHTECK, BILD_KETTE, BILD_KANAL, BILD_STRECKE = tunnel(), abteile(), rechteck(), kette(), kanal(), strecke_ab()
BILD_MULDE = sache('Boden als nach oben geöffnete Parabel von A(0 | 15) nach B(60 | 27), darüber das gerade Seil von A nach B.', (0, 65, 0, 30), [dict(f=lambda x: 0.02 * x * x - x + 15, bis=60, farbe=GRUEN, name='g', bei=48, dx=14, dy=8), dict(f=lambda x: 0.2 * x + 15, bis=60, farbe=BLAU, name='s', bei=30, dx=0, dy=-8)],
                   ('x', 'in m', 'y', 'in m'), schritt=(5, 5), einheit=(4.6, 4.6), text=(2, 2), punkte=[dict(x=0, y=15, name='A', farbe=SCHWARZ, dx=11, dy=-9), dict(x=60, y=27, name='B', farbe=SCHWARZ, dx=11, dy=-6)])

AUFGABEN = [

 # ══ 3.3-1 Formen und Umwandeln: Kern (7 Aufgaben, 26 Teile) ═══════════════════════════════════════
 dict(id='k1', kompetenz='3.3-1', stufe='kern', titel='Quadratisch oder nicht?', rechner=False, lernen='p1', terme=False, bereich=(0.3, 9),
  auftrag=r'Ist \(f\) eine quadratische Funktion? Wenn ja, gib \(a\), \(b\) und \(c\) der Grundform an. Wenn nein, begründe.', teile=[
  t(r'\(f(x) = 7 - \frac{x^2}{4}\)', r'Ja: \(a = -\frac{1}{4}\), \(b = 0\), \(c = 7\)', r'Nur umordnen: \(f(x) = -\frac{1}{4}x^2 + 0 \cdot x + 7\). Das lineare Glied darf fehlen, \(a\) darf nicht null sein.', '(*abc(lambda x: 7 - x**2/4), a_ok(lambda x: 7 - x**2/4))', f='7 - x**2/4'),
  t(r'\(f(x) = (x - 5)(3 - x)\)', r'Ja: \(a = -1\), \(b = 8\), \(c = -15\)', r'Ausmultiplizieren:\[ f(x) = 3x - x^2 - 15 + 5x \]\[ f(x) = -x^2 + 8x - 15 \]', '(*abc(lambda x: (x - 5)*(3 - x)), a_ok(lambda x: (x - 5)*(3 - x)))', f='(x - 5)*(3 - x)'),
  t(r'\(f(x) = (2x + 1)^2 - 4x^2\)', r'Nein, \(f\) ist linear.', r'Ausmultiplizieren:\[ f(x) = 4x^2 + 4x + 1 - 4x^2 \]\[ f(x) = 4x + 1 \]Das quadratische Glied fällt weg, der Graph ist eine Gerade.', "art(lambda x: (2*x + 1)**2 - 4*x**2) == 'linear'", f='(2*x + 1)**2 - 4*x**2'),
  t(r'\(f(x) = \frac{x^2 + 6}{x}\)', r'Nein, \(x\) steht im Nenner.', r'Dividieren gibt \(f(x) = x + \frac{6}{x}\). Wegen \(\frac{6}{x}\) lässt sich \(f\) nicht als \(ax^2 + bx + c\) schreiben. Zudem ist \(f\) bei \(0\) nicht definiert.', "art(lambda x: (x**2 + 6)/x) == 'keines von beiden'", f='(x**2 + 6)/x', werte=dict(a='1/x', b='0', c='6/x')),
 ]),

 dict(id='k2', kompetenz='3.3-1', stufe='kern', titel='Zuordnen: Formeln als Funktionen', rechner=False, lernen='p1', terme=False,
  auftrag=r'Eine Grösse verändert sich, alle anderen Buchstaben stehen für feste positive Zahlen. Ist die Funktion quadratisch, linear oder keines von beiden?',
  auswahl=['quadratisch', 'linear', 'keines von beiden'], teile=[
  t(r'Bewegungsenergie \(E = \frac{1}{2}mv^2\), abhängig von der Geschwindigkeit \(v\)', 'quadratisch', r'Der Vorfaktor \(\frac{1}{2}m\) ist eine feste Zahl. Es bleibt \(E = av^2\) mit \(a = \frac{1}{2}m\).', 'art(lambda v: 0.5*7*v**2)', werte=dict(E='m*v**2/2', a='m/2')),
  t(r'Oberfläche \(O = 2s^2 + 4sh\) eines Quaders mit quadratischem Boden, abhängig von der Höhe \(h\)', 'linear', r'\(s\) ist fest. Dann ist \(4s\) die Steigung und \(2s^2\) der Achsenabschnitt. Das Quadrat steht nicht bei \(h\). Abhängig von \(s\) wäre die Funktion quadratisch.', 'art(lambda h: 2*3**2 + 4*3*h)', werte=dict(O='2*s**2 + 4*s*h')),
  t(r'Elektrische Leistung \(P = \frac{U^2}{R}\), abhängig vom Widerstand \(R\)', 'keines von beiden', r'\(R\) steht im Nenner. Das ist weder eine quadratische noch eine lineare Funktion. Abhängig von der Spannung \(U\) wäre \(P\) quadratisch.', 'art(lambda R: 12**2/R)', werte=dict(P='U**2/R')),
 ]),

 dict(id='k3', kompetenz='3.3-1', stufe='kern', titel='Zuordnen: Welche Gleichung passt?', rechner=False, lernen='p4',
  auftrag=r'Gegeben ist die Parabel \(p\) mit der Gleichung \(y = -(x - 1)(x - 5)\). Wähle zu jeder Beschreibung die Gleichung, die passt. Eine bleibt übrig.', auswahl=list(LISTE), terme=False, teile=[
  t(r'Sie beschreibt dieselbe Parabel \(p\).', r'\(y = -x^2 + 6x - 5\)', r'Ausmultiplizieren:\[ -(x - 1)(x - 5) = -(x^2 - 6x + 5) = -x^2 + 6x - 5 \]Das Minus vor der Klammer kehrt alle drei Vorzeichen um.', 'term_zu(lambda f: gleich_f(f, P0))', y='-x**2 + 6*x - 5'),
  t('Ihre Parabel hat keine Nullstelle.', r'\(y = -(x - 4)^2 - 1\)', r'Der Scheitel \(S(4 \mid -1)\) liegt unter der \(x\)-Achse, und die Parabel ist nach unten geöffnet. Bei allen anderen Gleichungen gibt es zwei Nullstellen.', 'term_zu(lambda f: not schluss(f))', y='-(x - 4)**2 - 1', werte=dict(S='punkt(4, -1)')),
  t('Ihre Parabel geht durch den Ursprung.', r'\(y = -x(x - 4)\)', r'\(x = 0\) einsetzen: \(-0 \cdot (0 - 4) = 0\). Bei den anderen Gleichungen kommt nicht \(0\) heraus.', 'term_zu(lambda f: f(0) == 0)', y='-x*(x - 4)', x=[0]),
  t(r'Der grösste \(y\)-Wert ihrer Parabel ist \(9\).', r'\(y = -(x + 2)^2 + 9\)', r'Die Scheitelform zeigt \(S(-2 \mid 9)\). Wegen \(a = -1 \lt 0\) ist der Scheitel der höchste Punkt.', 'term_zu(lambda f: gleich(sp(f)[1], 9))', y='-(x + 2)**2 + 9', werte=dict(S='punkt(-2, 9)', a='-1')),
  t(r'Ihre Parabel entsteht, wenn man \(p\) an der \(y\)-Achse spiegelt.', r'\(y = -x^2 - 6x - 5\)', r'Aus den Nullstellen \(1\) und \(5\) von \(p\) werden \(-1\) und \(-5\). Der Faktor \(-1\) bleibt:\[ -(x + 1)(x + 5) = -(x^2 + 6x + 5) = -x^2 - 6x - 5 \]', 'term_zu(lambda f: gleich_f(f, lambda x: P0(-x)))', y='-x**2 - 6*x - 5'),
 ]),

 dict(id='k4', kompetenz='3.3-1', stufe='kern', titel='In die Grundform', rechner=False, lernen='p4',
  auftrag=r'Schreib die Gleichung in der Grundform \(y = ax^2 + bx + c\).', teile=[
  t(r'\(y = (x + 7)^2 - 40\)', r'\(y = x^2 + 14x + 9\)', r'Zuerst das Binom, das mittlere Glied ist \(2 \cdot 7 \cdot x = 14x\):\[ y = x^2 + 14x + 49 - 40 \]\[ y = x^2 + 14x + 9 \]', '(x + 7)**2 - 40', y='(x + 7)**2 - 40'),
  t(r'\(y = 5(x + 1)(x - 3)\)', r'\(y = 5x^2 - 10x - 15\)', r'Zuerst die beiden Klammern ausmultiplizieren, dann den Faktor \(5\):\[ y = 5(x^2 - 2x - 3) \]\[ y = 5x^2 - 10x - 15 \]', '5*(x + 1)*(x - 3)', y='5*(x + 1)*(x - 3)'),
  t(r'\(y = -2(x - 4)^2 + 30\)', r'\(y = -2x^2 + 16x - 2\)', r'Quadrieren kommt vor Multiplizieren. Der Faktor \(-2\) gilt nur für die Klammer, nicht für die \(30\):\[ y = -2(x^2 - 8x + 16) + 30 \]\[ y = -2x^2 + 16x - 32 + 30 \]\[ y = -2x^2 + 16x - 2 \]', '-2*(x - 4)**2 + 30', y='-2*(x - 4)**2 + 30'),
 ]),

 dict(id='k5', kompetenz='3.3-1', stufe='kern', titel='In die Scheitelform', rechner=False, lernen='p4', lang=True,
  auftrag=r'Schreib die Gleichung in der Scheitelform \(y = a(x - u)^2 + v\) und gib den Scheitel \(S\) an.', teile=[
  t(r'\(y = x^2 - 10x + 19\)', r'\(y = (x - 5)^2 - 6\), \(S(5 \mid -6)\)', r'Quadratisch ergänzen: Die Hälfte von \(10\) ist \(5\). Das Quadrat \(5^2 = 25\) wird addiert und gleich wieder subtrahiert.\[ y = x^2 - 10x + 25 - 25 + 19 \]\[ y = (x - 5)^2 - 6 \]', '(x**2 - 10*x + 19, punkt(*sp(lambda x: x**2 - 10*x + 19)))', y='x**2 - 10*x + 19'),
  t(r'\(y = -x^2 + 8x - 10\)', r'\(y = -(x - 4)^2 + 6\), \(S(4 \mid 6)\)', r'Zuerst \(-1\) aus den Gliedern mit \(x\) ausklammern:\[ y = -(x^2 - 8x) - 10 \]\[ y = -(x^2 - 8x + 16 - 16) - 10 \]Die \(-16\) kommt aus der Klammer und wird zu \(+16\):\[ y = -(x - 4)^2 + 16 - 10 \]\[ y = -(x - 4)^2 + 6 \]', '(-x**2 + 8*x - 10, punkt(*sp(lambda x: -x**2 + 8*x - 10)))', y='-x**2 + 8*x - 10'),
  t(r'\(y = 3x^2 - 30x + 80\)', r'\(y = 3(x - 5)^2 + 5\), \(S(5 \mid 5)\)', r'\(3\) aus den Gliedern mit \(x\) ausklammern und in der Klammer ergänzen:\[ y = 3(x^2 - 10x + 25 - 25) + 80 \]\[ y = 3(x - 5)^2 - 75 + 80 \]\[ y = 3(x - 5)^2 + 5 \]Kontrolle mit der Formel: \(u = -\frac{b}{2a} = \frac{30}{6} = 5\)', '(3*x**2 - 30*x + 80, punkt(*sp(lambda x: 3*x**2 - 30*x + 80)))', y='3*x**2 - 30*x + 80', werte=dict(u='5', a='3', b='-30')),
  t(r'\(y = x^2 + 3x + 1\)', r'\(y = \left(x + \frac{3}{2}\right)^2 - \frac{5}{4}\), \(S\left(-\frac{3}{2} \mid -\frac{5}{4}\right)\)', r'Die Hälfte von \(3\) ist \(\frac{3}{2}\), das Quadrat davon \(\frac{9}{4}\):\[ y = x^2 + 3x + \frac{9}{4} - \frac{9}{4} + 1 \]\[ y = \left(x + \frac{3}{2}\right)^2 - \frac{9}{4} + \frac{4}{4} \]\[ y = \left(x + \frac{3}{2}\right)^2 - \frac{5}{4} \]', '(x**2 + 3*x + 1, punkt(*sp(lambda x: x**2 + 3*x + 1)))', y='x**2 + 3*x + 1'),
 ]),

 dict(id='k6', kompetenz='3.3-1', stufe='kern', titel='In die Produktform', rechner=False, lernen='p4', terme=False,
  auftrag=r'Schreib die Gleichung in der Produktform \(y = a(x - x_1)(x - x_2)\). Begründe, wenn das nicht geht.', teile=[
  t(r'\(y = x^2 - 3x - 28\)', r'\(y = (x + 4)(x - 7)\)', r'Zwei Zahlen mit dem Produkt \(-28\) und der Summe \(-3\): \(4\) und \(-7\).', 'x**2 - 3*x - 28', y='x**2 - 3*x - 28'),
  t(r'\(y = 2x^2 + 14x + 20\)', r'\(y = 2(x + 2)(x + 5)\)', r'Zuerst \(2\) ausklammern, dann Produkt \(10\) und Summe \(7\) suchen:\[ y = 2(x^2 + 7x + 10) \]\[ y = 2(x + 2)(x + 5) \]', '2*x**2 + 14*x + 20', y='2*x**2 + 14*x + 20'),
  t(r'\(y = -3x^2 + 12x\)', r'\(y = -3x(x - 4)\)', r'Beide Glieder enthalten \(-3x\). Ausklammern genügt, die Nullstellen sind \(0\) und \(4\). Der Faktor \(x\) steht für \(x - 0\).', '-3*x**2 + 12*x', y='-3*x**2 + 12*x'),
  t(r'\(y = x^2 + 4x + 9\)', r'Geht nicht: Es gibt keine Nullstellen, \(\mathbb{L} = \{\,\}\).', r'Diskriminante:\[ D = 4^2 - 4 \cdot 1 \cdot 9 = -20 \]\(D \lt 0\), also gibt es keine Nullstellen und damit keine Produktform.', 'menge(*schluss(lambda x: x**2 + 4*x + 9))', y='x**2 + 4*x + 9', werte=dict(D='16 - 36')),
 ]),

 dict(id='k7', kompetenz='3.3-1', stufe='kern', titel='Wo steckt der Fehler?', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='In jeder Überlegung steckt ein Fehler. Beschreib ihn und korrigiere das Ergebnis.', teile=[
  t(r'Mia schreibt \(y = -2x^2 + 12x - 7\) um zu \(y = -2(x - 3)^2 - 16\). Sie sagt: «In der Klammer ergänze ich \(9\), also ziehe ich am Schluss \(9\) ab.»', r'Die Scheitelform ist \(y = -2(x - 3)^2 + 11\).',
    r'Die \(9\) steht in der Klammer und wird mit \(-2\) multipliziert. Damit hat Mia in Wirklichkeit \(18\) subtrahiert. Zum Ausgleich muss sie \(18\) addieren:\[ y = -2(x^2 - 6x + 9) + 18 - 7 \]\[ y = -2(x - 3)^2 + 11 \]', '-2*x**2 + 12*x - 7', y=['-2*x**2 + 12*x - 7', '-2*(x - 3)**2 - 16']),
  t(r'Ben will die Nullstellen von \(y = (x - 4)^2 - 9\) und sagt: «Der Scheitel ist \(S(4 \mid -9)\), also sind die Nullstellen \(4\) und \(-9\).»', r'Die Nullstellen sind \(1\) und \(7\).',
    r'Ben liest die Koordinaten des Scheitels ab. Eine Nullstelle ist aber ein \(x\)-Wert mit \(y = 0\):\[ (x - 4)^2 = 9 \]\[ x - 4 = \pm 3 \]\[ x = 1 \text{ oder } x = 7 \]Die Mitte von \(1\) und \(7\) ist \(4\), wie es sein muss.', '(*schluss(lambda x: (x - 4)**2 - 9),)', y='0', x=[1, 7], werte=dict(S='punkt(4, -9)')),
  t(r'Lea dividiert \(y = 2x^2 - 4x - 16\) durch \(2\) und sagt: «Der Scheitel ist derselbe wie bei \(y = x^2 - 2x - 8\), denn die Nullstellen sind gleich.»', r'Der Scheitel ist \(S(1 \mid -18)\).',
    r'Dividieren darf man eine Gleichung wie \(2x^2 - 4x - 16 = 0\), nicht aber den Funktionsterm. Die Nullstellen \(-2\) und \(4\) und die Symmetrieachse sind bei beiden Parabeln gleich, die \(y\)-Werte sind bei Leas Funktion doppelt so gross:\[ 2 \cdot 1^2 - 4 \cdot 1 - 16 = -18 \]\[ 1^2 - 2 \cdot 1 - 8 = -9 \]',
    '(punkt(*sp(lambda x: 2*x**2 - 4*x - 16)), sp(lambda x: x**2 - 2*x - 8) == (1, -9))', y=['2*x**2 - 4*x - 16', 'x**2 - 2*x - 8'], x=[-2, 4]),
 ]),

 # ══ 3.3-2 Lage der Parabel: Kern (11 Aufgaben, 32 Teile) ══════════════════════════════════════════
 dict(id='k8', kompetenz='3.3-2', stufe='kern', titel='Scheitel, Werte, Verlauf', unbekannte='z', rechner=False, lernen='p2', lang=True,
  auftrag=r'Gib den Scheitel \(S\), die Wertemenge \(W\) und den Bereich an, in dem der Graph steigt.', terme=False, teile=[
  t(r'\(y = 4(x + 3)^2 - 1\)', r'\(S(-3 \mid -1)\), \(W = \left[-1; +\infty\right[\), steigend auf \(\left[-3; +\infty\right[\)',
    r'Die Scheitelform zeigt \(S(-3 \mid -1)\): In der Klammer steht \(x - u\), also \(u = -3\). Wegen \(a = 4 \gt 0\) ist die Parabel nach oben geöffnet. \(S\) ist der tiefste Punkt, kleiner als \(-1\) wird \(y\) nie. Rechts von \(S\) steigt der Graph.',
    "(punkt(*sp(lambda x: 4*(x + 3)**2 - 1)), bereich('x >= tief(lambda z: 4*(z + 3)**2 - 1, -20, 20)'), bereich('4*(x + 3.01)**2 >= 4*(x + 3)**2 or gleich(x, -3)'))", y='4*(x + 3)**2 - 1', werte=dict(u='-3', a='4')),
  t(r'\(y = -\frac{1}{2}(x - 6)^2 + 10\)', r'\(S(6 \mid 10)\), \(W = \left]-\infty; 10\right]\), steigend auf \(\left]-\infty; 6\right]\)',
    r'\(a = -\frac{1}{2} \lt 0\): Die Parabel ist nach unten geöffnet, \(S(6 \mid 10)\) ist der höchste Punkt. Links von \(S\) steigt der Graph, rechts fällt er.',
    "(punkt(*sp(lambda x: -(x - 6)**2/2 + 10)), bereich('x <= hoch(lambda z: -(z - 6)**2/2 + 10, -20, 20)'), bereich('x <= 6'))", y='-(x - 6)**2/2 + 10', werte=dict(a='-1/2')),
  t(r'\(y = (x + 2)(x - 8)\)', r'\(S(3 \mid -25)\), \(W = \left[-25; +\infty\right[\), steigend auf \(\left[3; +\infty\right[\)',
    r'Die Nullstellen sind \(-2\) und \(8\). Die Parabel ist symmetrisch, der Scheitel liegt in der Mitte:\[ u = \frac{-2 + 8}{2} = 3 \]\[ v = (3 + 2)(3 - 8) = -25 \]Die Parabel ist nach oben geöffnet, denn \(a = 1\).',
    "(punkt(*sp(lambda x: (x + 2)*(x - 8))), bereich('x >= sp(lambda z: (z + 2)*(z - 8))[1]'), bereich('x >= sp(lambda z: (z + 2)*(z - 8))[0]'))", y='(x + 2)*(x - 8)', werte=dict(u='3', v='-25', a='1')),
 ]),

 dict(id='k9', kompetenz='3.3-2', stufe='kern', titel='Parabeln zeichnen', rechner=False, lernen='p2', karo=100, lang=True, terme=False,
  auftrag=r'Zeichne die Parabel in ein Koordinatensystem. Gib den Scheitel \(S\) und zwei weitere Punkte \(P\) und \(Q\) an, die du brauchst.', teile=[
  t(r'\(y = (x + 2)^2 - 3\)', r'\(S(-2 \mid -3)\), zum Beispiel \(P(0 \mid 1)\) und \(Q(-4 \mid 1)\)' + skizze('Nach oben geöffnete Parabel mit tiefstem Punkt (−2 | −3) durch (−4 | 1) und (0 | 1).', (-6, 3, -4, 5), lambda x: (x + 2) ** 2 - 3, punkte=[dict(x=-2, y=-3, name='S', dx=-13, dy=6), dict(x=0, y=1, name='P', dx=14, dy=10), dict(x=-4, y=1, name='Q', dx=-13, dy=8)], text=(1, 2)),
    r'Vom Scheitel aus wie bei der Normalparabel: \(1\) nach rechts und \(1\) nach oben, \(2\) nach rechts und \(4\) nach oben. Links gleich, die Parabel ist symmetrisch.\[ (0 + 2)^2 - 3 = 1 \]',
    '(punkt(*sp(lambda x: (x + 2)**2 - 3)), punkt(0, (0 + 2)**2 - 3), punkt(-4, (-4 + 2)**2 - 3), (0 + 2)**2 - 3 == 1, (-4 + 2)**2 - 3 == 1)', y='(x + 2)**2 - 3', platz=0),
  t(r'\(y = 2x^2 - 7\)', r'\(S(0 \mid -7)\), zum Beispiel \(P(1 \mid -5)\) und \(Q(2 \mid 1)\)' + skizze('Schmale, nach oben geöffnete Parabel mit tiefstem Punkt (0 | −7) durch (1 | −5) und (2 | 1).', (-4, 4, -8, 3), lambda x: 2 * x * x - 7, punkte=[dict(x=0, y=-7, name='S', dx=13, dy=10), dict(x=1, y=-5, name='P', dx=13, dy=8), dict(x=2, y=1, name='Q', dx=13, dy=5)], text=(1, 2)),
    r'Ohne lineares Glied liegt der Scheitel auf der \(y\)-Achse. Der Faktor \(2\) verdoppelt die Schritte nach oben: \(1\) nach rechts und \(2\) nach oben, \(2\) nach rechts und \(2 \cdot 4 = 8\) nach oben.',
    '(punkt(*sp(lambda x: 2*x**2 - 7)), punkt(1, 2*1 - 7), punkt(2, 2*4 - 7), 2*1 - 7 == -5, 2*4 - 7 == 1)', y='2*x**2 - 7', platz=0),
  t(r'\(y = -\frac{1}{2}(x - 3)^2 + 2\)', r'\(S(3 \mid 2)\), zum Beispiel \(P(5 \mid 0)\) und \(Q(-1 \mid -6)\)' + skizze('Breite, nach unten geöffnete Parabel mit höchstem Punkt (3 | 2) durch (1 | 0), (5 | 0) und (−1 | −6).', (-2, 8, -7, 4), lambda x: 2 - (x - 3) ** 2 / 2, punkte=[dict(x=3, y=2, name='S', dx=0, dy=-10), dict(x=5, y=0, name='P', dx=13, dy=-7), dict(x=-1, y=-6, name='Q', dx=-12, dy=-3)], text=(1, 2)),
    r'Der Faktor \(-\frac{1}{2}\) kehrt die Richtung um und halbiert die Schritte: \(2\) nach rechts und \(\frac{1}{2} \cdot 4 = 2\) nach unten, \(4\) nach links und \(\frac{1}{2} \cdot 16 = 8\) nach unten.',
    '(punkt(*sp(lambda x: 2 - (x - 3)**2/2)), punkt(5, 2 - (5 - 3)**2/2), punkt(-1, 2 - (-1 - 3)**2/2), 2 - (5 - 3)**2/2 == 0, 2 - (-1 - 3)**2/2 == -6)', y='2 - (x - 3)**2/2', platz=0),
 ]),

 dict(id='k10', kompetenz='3.3-2', stufe='kern', titel='Zuordnen: Bild und Gleichung', rechner=False, lernen='p2', bild=BILD_TAFEL, terme=False,
  auftrag='Welches Bild gehört zur Gleichung? Zwei Bilder bleiben übrig.', auswahl=list(BILDER), teile=[
  t(r'\(y = (x + 1)^2 - 4\)', 'Bild D', r'Scheitel \(S(-1 \mid -4)\), nach oben geöffnet. Bild A hat den Scheitel bei \(x = 1\): Das wäre \((x - 1)^2 - 4\).', 'bild_zu(lambda x: (x + 1)**2 - 4)', werte=dict(S='punkt(-1, -4)', y='(x + 1)**2 - 4', x=['x', '1'])),
  t(r'\(y = -x^2 + 4x - 2\)', 'Bild E', r'\(a = -1\): nach unten geöffnet. Scheitel: \(u = -\frac{4}{2 \cdot (-1)} = 2\) und \(-2^2 + 4 \cdot 2 - 2 = 2\).', 'bild_zu(lambda x: -x**2 + 4*x - 2)', werte=dict(a='-1', u='2', y='-x**2 + 4*x - 2')),
  t(r'\(y = \frac{1}{2}x(x - 4)\)', 'Bild C', r'Die Produktform zeigt die Nullstellen \(0\) und \(4\). Wegen \(a = \frac{1}{2}\) ist die Parabel nach oben geöffnet und breiter als die Normalparabel.', 'bild_zu(lambda x: x*(x - 4)/2)', werte=dict(a='1/2', y='x*(x - 4)/2')),
  t(r'\(y = -2x^2 + 4\)', 'Bild F', r'Es gibt kein lineares Glied, also liegt der Scheitel \((0 \mid 4)\) auf der \(y\)-Achse. \(a = -2\): nach unten geöffnet und schmaler als die Normalparabel.', 'bild_zu(lambda x: -2*x**2 + 4)', werte=dict(a='-2', y='-2*x**2 + 4')),
 ]),

 dict(id='k11', kompetenz='3.3-2', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p2',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Liegt der Scheitel unter der \(x\)-Achse, so gibt es zwei Nullstellen.', 'Falsch', r'Das gilt nur, wenn die Parabel nach oben geöffnet ist. Gegenbeispiel: \(y = -x^2 - 3\) hat den Scheitel \((0 \mid -3)\) und keine Nullstelle.', 'len(schluss(lambda x: -x**2 - 3)) == 2', y='-x**2 - 3'),
  t(r'Haben zwei Punkte einer Parabel die gleiche Höhe, so liegt der Scheitel auf der vertikalen Geraden in der Mitte zwischen ihnen.', 'Richtig', r'Die Parabel ist symmetrisch zur vertikalen Geraden durch den Scheitel. Punkte auf gleicher Höhe sind Spiegelbilder und darum gleich weit von ihr entfernt.', 'gleich(sp(durch((2, 7), (10, 7), (3, 1)))[0], 6)'),
  t(r'Zwei verschiedene Parabeln mit den Nullstellen \(-1\) und \(3\) haben denselben Scheitel.', 'Falsch', r'Gleich ist nur \(u = 1\). Die Höhe hängt von \(a\) ab: \(y = a(x + 1)(x - 3)\) hat bei \(x = 1\) den Wert \(-4a\).', 'gleich(sp(lambda x: (x + 1)*(x - 3))[1], sp(lambda x: 5*(x + 1)*(x - 3))[1])', werte=dict(u='1', x='1', y='-4*a')),
 ]),

 dict(id='k12', kompetenz='3.3-2', stufe='kern', titel='Aus der Normalparabel', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Wie entsteht die Parabel aus der Normalparabel \(y = x^2\)? Beschreib die Schritte in einer Reihenfolge, die stimmt: zuerst strecken und spiegeln, dann verschieben.', teile=[
  t(r'\(y = -\frac{1}{3}(x - 1)^2\)', r'An der \(x\)-Achse spiegeln, von der \(x\)-Achse aus mit dem Faktor \(\frac{1}{3}\) strecken (stauchen), um \(1\) nach rechts verschieben.', r'Das Minus spiegelt, der Betrag \(\frac{1}{3}\) macht alle Höhen dreimal kleiner. Die Parabel wird breiter. Der Scheitel liegt bei \((1 \mid 0)\).', '(None, None, 1/3, sp(lambda x: -(x - 1)**2/3)[0], sp(lambda x: -(x - 1)**2/3)[1] == 0, abc(lambda x: -(x - 1)**2/3)[0] < 0)', y='-(x - 1)**2/3', werte=dict(x='x')),
  t(r'\(y = 3x^2 - 12x + 5\)', r'Von der \(x\)-Achse aus mit dem Faktor \(3\) strecken, um \(2\) nach rechts und um \(7\) nach unten verschieben.', r'Zuerst in die Scheitelform bringen:\[ y = 3(x^2 - 4x + 4 - 4) + 5 \]\[ y = 3(x - 2)^2 - 12 + 5 \]\[ y = 3(x - 2)^2 - 7 \]Der Scheitel ist \((2 \mid -7)\).', '(None, abc(lambda x: 3*x**2 - 12*x + 5)[0], sp(lambda x: 3*x**2 - 12*x + 5)[0], -sp(lambda x: 3*x**2 - 12*x + 5)[1])', y='3*x**2 - 12*x + 5'),
 ]),

 dict(id='k13', kompetenz='3.3-2', stufe='kern', titel='Die Parabel bewegt sich', rechner=False, lernen='p3', terme=False, werte=dict(S='punkt(-2, -5)'),
  auftrag=r'Gegeben ist die Parabel \(y = 4(x + 2)^2 - 5\) mit dem Scheitel \(S\). Gib die Gleichung der neuen Parabel in der Scheitelform an. Jede Teilaufgabe beginnt wieder mit der gegebenen Parabel.', teile=[
  t(r'Verschieben um \(3\) nach rechts und um \(7\) nach oben', r'\(y = 4(x - 1)^2 + 2\)', r'Der Scheitel \(S(-2 \mid -5)\) wandert nach \((1 \mid 2)\). Die Form bleibt gleich, also auch \(a = 4\).', '4*((x - 3) + 2)**2 - 5 + 7', y='4*((x - 3) + 2)**2 - 5 + 7', werte=dict(a='4')),
  t(r'Spiegeln an der \(x\)-Achse', r'\(y = -4(x + 2)^2 + 5\)', r'Jede Höhe wechselt das Vorzeichen: Der Scheitel kommt nach \((-2 \mid 5)\), und die Parabel ist nach unten geöffnet, \(a = -4\).', '-(4*(x + 2)**2 - 5)', y='-(4*(x + 2)**2 - 5)', werte=dict(a='-4')),
  t(r'Spiegeln an der \(y\)-Achse', r'\(y = 4(x - 2)^2 - 5\)', r'Links und rechts werden vertauscht: Der Scheitel kommt nach \((2 \mid -5)\). Oben bleibt oben, darum bleibt \(a = 4\).', '4*(-x + 2)**2 - 5', y='4*(-x + 2)**2 - 5', werte=dict(a='4')),
  t(r'Spiegeln an der horizontalen Geraden durch \(S\)', r'\(y = -4(x + 2)^2 - 5\)', r'\(S(-2 \mid -5)\) liegt auf der Spiegelachse und bleibt. Nur die Öffnung kehrt sich um, aus \(4\) wird \(-4\).', '2*(-5) - (4*(x + 2)**2 - 5)', y='2*(-5) - (4*(x + 2)**2 - 5)'),
  t(r'Spiegeln am Ursprung', r'\(y = -4(x - 2)^2 + 5\)', r'Bei der Punktspiegelung am Ursprung wechseln beide Koordinaten das Vorzeichen: Aus \(S(-2 \mid -5)\) wird \((2 \mid 5)\). Die Öffnung kehrt sich um.', '-(4*(-x + 2)**2 - 5)', y='-(4*(-x + 2)**2 - 5)'),
 ]),

 dict(id='k14', kompetenz='3.3-2', stufe='kern', titel='Alles auf einmal', rechner=False, lernen='p5', karo=100, lang=True, terme=False,
  auftrag=r'Bestimme die Nullstellen, den Schnittpunkt \(P\) mit der \(y\)-Achse und den Scheitel \(S\). Skizziere damit die Parabel.', teile=[
  t(r'\(y = \frac{1}{2}x^2 - 3x + \frac{5}{2}\)', r'Nullstellen \(1\) und \(5\), \(P\left(0 \mid \frac{5}{2}\right)\), \(S(3 \mid -2)\)' + skizze('Nach oben geöffnete Parabel durch (1 | 0), (5 | 0) und (0 | 2.5) mit tiefstem Punkt (3 | −2).', (-2, 8, -3, 5), lambda x: x * x / 2 - 3 * x + 2.5, punkte=[(1, 0), (5, 0), dict(x=0, y=2.5, name='P', dx=13, dy=-2), dict(x=3, y=-2, name='S', dx=0, dy=17)], text=(1, 2)),
    r'Nullstellen: \(y = 0\) setzen und mit \(2\) multiplizieren.\[ x^2 - 6x + 5 = 0 \]\[ (x - 1)(x - 5) = 0 \]Der Scheitel liegt in der Mitte bei \(u = 3\):\[ v = \frac{9}{2} - 9 + \frac{5}{2} = -2 \]Mit der \(y\)-Achse: \(x = 0\) einsetzen, es bleibt \(\frac{5}{2}\).',
    '(*schluss(lambda x: x**2/2 - 3*x + 2.5), punkt(0, 2.5), punkt(*sp(lambda x: x**2/2 - 3*x + 2.5)))', werte=dict(u='3', v='-2', x=['x', '1', '5', '0'], y=['x**2/2 - 3*x + 2.5', '0']), platz=22),
  t(r'\(y = -x^2 - 4x\)', r'Nullstellen \(-4\) und \(0\), \(P(0 \mid 0)\), \(S(-2 \mid 4)\)' + skizze('Nach unten geöffnete Parabel durch (−4 | 0) und den Ursprung mit höchstem Punkt (−2 | 4).', (-6, 2, -5, 5), lambda x: -x * x - 4 * x, punkte=[(-4, 0), dict(x=0, y=0, name='P', dx=13, dy=-7), dict(x=-2, y=4, name='S', dx=0, dy=-9)], text=(1, 2)),
    r'Ausklammern genügt: \(-x(x + 4) = 0\), also \(x = 0\) oder \(x = -4\). Der Scheitel liegt in der Mitte bei \(-2\):\[ -(-2)^2 - 4 \cdot (-2) = -4 + 8 = 4 \]Ohne konstantes Glied geht die Parabel durch den Ursprung.',
    '(*schluss(lambda x: -x**2 - 4*x), punkt(0, 0), punkt(*sp(lambda x: -x**2 - 4*x)))', y='-x**2 - 4*x', x=[0, -4], platz=22),
  t(r'\(y = x^2 + 2x + 4\)', r'Keine Nullstellen, \(P(0 \mid 4)\), \(S(-1 \mid 3)\)' + skizze('Nach oben geöffnete Parabel durch (0 | 4) mit tiefstem Punkt (−1 | 3), sie liegt ganz über der x-Achse.', (-5, 3, -1, 8), lambda x: x * x + 2 * x + 4, punkte=[dict(x=0, y=4, name='P', dx=13, dy=8), dict(x=-1, y=3, name='S', dx=0, dy=17)], text=(1, 2)),
    r'Diskriminante:\[ D = 2^2 - 4 \cdot 1 \cdot 4 = -12 \]\(D \lt 0\), also gibt es keine Nullstellen. Scheitel mit der Formel:\[ u = -\frac{b}{2a} = -\frac{2}{2} = -1 \]\[ v = (-1)^2 + 2 \cdot (-1) + 4 = 3 \]\(P\) und sein Spiegelbild \((-2 \mid 4)\) helfen beim Skizzieren.',
    '(punkt(0, 4), punkt(*sp(lambda x: x**2 + 2*x + 4)), schluss(lambda x: x**2 + 2*x + 4) == [])', y='x**2 + 2*x + 4', werte=dict(D='4 - 16', a='1', b='2', u='-1', v='3'), platz=22),
 ]),

 dict(id='k15', kompetenz='3.3-2', stufe='kern', titel='Parameter und Nullstellen', rechner=False, lernen='p5', terme=False,
  auftrag='Bestimme alle Werte des Parameters, für die die Bedingung erfüllt ist.', teile=[
  t(r'\(y = kx^2 - 8x + 2\) mit \(k \neq 0\) berührt die \(x\)-Achse.', r'\(k = 8\)', r'\[ D = (-8)^2 - 4 \cdot k \cdot 2 \]\[ 64 - 8k = 0 \]\[ k = 8 \]', '64/8', y='8*x**2 - 8*x + 2', werte=dict(D='0')),
  t(r'\(y = -x^2 - 10x + c\) hat keine Nullstelle.', r'\(c \lt -25\)', r'\[ D = (-10)^2 - 4 \cdot (-1) \cdot c = 100 + 4c \]Keine Nullstelle heisst \(D \lt 0\):\[ 100 + 4c \lt 0 \]\[ c \lt -25 \]Im Bild: Die nach unten geöffnete Parabel muss ganz unter der \(x\)-Achse liegen.', "bereich('(-10)**2 - 4*(-1)*c < 0', 'c')", werte=dict(c='-26', D='-4', y='-x**2 - 10*x - 26')),
 ]),

 dict(id='k16', kompetenz='3.3-2', stufe='kern', titel='Gemeinsame Punkte', rechner=False, lernen='p7', terme=False, lang=True,
  auftrag='Berechne.', teile=[
  t(r'Schnittpunkte der Parabel \(y = x^2 + 3x - 4\) mit der Geraden \(y = 2x + 2\)', r'\(S_1(-3 \mid -4)\) und \(S_2(2 \mid 6)\)', r'Gleichsetzen und ordnen:\[ x^2 + 3x - 4 = 2x + 2 \]\[ x^2 + x - 6 = 0 \]\[ (x + 3)(x - 2) = 0 \]In die Geradengleichung einsetzen: \(2 \cdot (-3) + 2 = -4\) und \(2 \cdot 2 + 2 = 6\).', '(*(punkt(z, 2*z + 2) for z in schluss(lambda x: x**2 + 3*x - 4 - (2*x + 2))),)', x=[-3, 2], werte=dict(y=['x**2 + 3*x - 4', '2*x + 2'])),
  t(r'Schnittpunkte der beiden Parabeln \(y = x^2 - 2x + 5\) und \(y = -x^2 + 4x + 5\)', r'\(S_1(0 \mid 5)\) und \(S_2(3 \mid 8)\)', r'\[ x^2 - 2x + 5 = -x^2 + 4x + 5 \]\[ 2x^2 - 6x = 0 \]\[ 2x(x - 3) = 0 \]Also \(x = 0\) oder \(x = 3\). Nicht durch \(x\) dividieren, sonst geht die Lösung \(0\) verloren. Einsetzen: \(3^2 - 2 \cdot 3 + 5 = 8\)', '(*(punkt(z, -z**2 + 4*z + 5) for z in schluss(lambda x: x**2 - 2*x + 5 - (-x**2 + 4*x + 5))),)', x=[0, 3], werte=dict(y=['x**2 - 2*x + 5', '-x**2 + 4*x + 5'])),
 ]),

 dict(id='k17', kompetenz='3.3-2', stufe='kern', titel='Genau ein gemeinsamer Punkt', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Die Gerade soll die Parabel berühren. Bestimme den Parameter und den Berührpunkt \(B\).', teile=[
  t(r'Parabel \(y = -x^2 + 2x + 4\), Gerade \(y = -4x + q\)', r'\(q = 13\), \(B(3 \mid 1)\)', r'Gleichsetzen und ordnen:\[ -x^2 + 2x + 4 = -4x + q \]\[ x^2 - 6x + q - 4 = 0 \]Berühren heisst, dass es genau eine Lösung gibt, also \(D = 0\):\[ D = 36 - 4(q - 4) = 52 - 4q \]\[ 52 - 4q = 0 \]\[ q = 13 \]Dann ist \(x = \frac{6}{2} = 3\) und \(y = -12 + 13 = 1\).', '(4 + 36/4, punkt(3, -3**2 + 2*3 + 4), schluss(lambda x: -x**2 + 2*x + 4 - (-4*x + 13)) == [3])', x=[3], werte=dict(y=['-x**2 + 2*x + 4', '-4*x + 13', '1'], D='0')),
  t(r'Parabel \(y = ax^2 - 4x + 3\) mit \(a \neq 0\), Gerade \(y = 2x\)', r'\(a = 3\), \(B(1 \mid 2)\)', r'\[ ax^2 - 4x + 3 = 2x \]\[ ax^2 - 6x + 3 = 0 \]\[ D = 36 - 12a \]\[ 36 - 12a = 0 \]\[ a = 3 \]Aus \(3x^2 - 6x + 3 = 0\) wird \(3(x - 1)^2 = 0\), also \(x = 1\) und \(y = 2 \cdot 1 = 2\).', '(36/12, punkt(1, 2), schluss(lambda x: 3*x**2 - 4*x + 3 - 2*x) == [1])', x=[1], werte=dict(y=['3*x**2 - 4*x + 3', '2*x', '2'], D='0')),
  t(r'Parabel \(y = x^2 + bx + 18\), Gerade \(y = x + 2\). Es gibt zwei Lösungen.', r'\(b = 9\), \(B(-4 \mid -2)\) und \(b = -7\), \(B(4 \mid 6)\)', r'\[ x^2 + bx + 18 = x + 2 \]\[ x^2 + (b - 1)x + 16 = 0 \]\[ D = (b - 1)^2 - 64 \]\[ (b - 1)^2 = 64 \]\[ b - 1 = \pm 8 \]\[ b = 9 \text{ oder } b = -7 \]Für \(b = 9\) heisst die Gleichung \((x + 4)^2 = 0\), also \(x = -4\) und \(y = -4 + 2 = -2\).<br>Für \(b = -7\) heisst sie \((x - 4)^2 = 0\), also \(x = 4\) und \(y = 4 + 2 = 6\).', '(1 + sqrt(4*16), punkt(-4, 16 - 36 + 18), 1 - sqrt(4*16), punkt(4, 16 - 28 + 18), schluss(lambda x: x**2 + 9*x + 18 - (x + 2)) == [-4], schluss(lambda x: x**2 - 7*x + 18 - (x + 2)) == [4])', x=[-4, 4], werte=dict(b=['9', '-7'], y=['x**2 + 9*x + 18', 'x**2 - 7*x + 18', 'x + 2', '-2', '6'], D='0')),
 ]),

 dict(id='k18', kompetenz='3.3-2', stufe='kern', titel='Dreieck an der Parabel', rechner=False, lernen='p5', lang=True, terme=False, bild=BILD_DREIECK, werte=dict(A='punkt(-6, 0)', B='punkt(2, 0)'), bedingung='t > 2.1',
  auftrag=r'Die Parabel \(p(x) = x^2 + 4x - 12\) schneidet die \(x\)-Achse in \(A\) und \(B\). Der Punkt \(C(t \mid p(t))\) wandert auf der Parabel. Eine Einheit ist \(1\text{ cm}\). Das Bild zeigt eine mögliche Lage.', teile=[
  t(r'Wie gross ist der Flächeninhalt des Dreiecks \(ABC\) für \(t = 3\)?', r'\(36\text{ cm}^2\)', r'Nullstellen: \((x + 6)(x - 2) = 0\), also \(A(-6 \mid 0)\) und \(B(2 \mid 0)\). Die Grundseite ist \(2 - (-6) = 8\) lang.<br>Höhe: \(p(3) = 9 + 12 - 12 = 9\)\[ \frac{8 \cdot 9}{2} = 36 \]', '8*(3**2 + 4*3 - 12)/2', x=[-6, 2], werte=dict(p='lambda x: x**2 + 4*x - 12', t='3')),
  t(r'Für welche \(t\) beträgt der Flächeninhalt \(48\text{ cm}^2\)? Gib alle Lösungen exakt an.', r'\(t = -4\), \(t = 0\), \(t = -2 - 2\sqrt{7}\), \(t = -2 + 2\sqrt{7}\)',
    r'Die Höhe muss \(48 : 4 = 12\) sein. \(C\) kann über oder unter der \(x\)-Achse liegen, darum gibt es zwei Gleichungen.<br>Unter der Achse:\[ t^2 + 4t - 12 = -12 \]\[ t(t + 4) = 0 \]\[ t = -4 \text{ oder } t = 0 \]Über der Achse:\[ t^2 + 4t - 12 = 12 \]\[ t^2 + 4t - 24 = 0 \]\[ t = \frac{-4 \pm \sqrt{16 + 96}}{2} \]\[ t = \frac{-4 \pm 4\sqrt{7}}{2} = -2 \pm 2\sqrt{7} \]',
    '(*schluss(lambda t: t**2 + 4*t - 12 + 12), *schluss(lambda t: t**2 + 4*t - 12 - 12))', werte=dict(p='lambda x: x**2 + 4*x - 12')),
 ]),

 # ══ 3.3-3 Gleichung aufstellen: Kern (6 Aufgaben, 16 Teile) ═══════════════════════════════════════
 dict(id='k19', kompetenz='3.3-3', stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p6', bild=BILD_ABLESEN, lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Parabel. Wähle selbst eine passende Form. Die markierten Punkte liegen genau auf Gitterpunkten.', teile=[
  t('Graph A', r'\(y = -\frac{1}{2}(x + 1)^2 + 3\)', r'Abzulesen ist der Scheitel \((-1 \mid 3)\), also \(y = a(x + 1)^2 + 3\). Den Punkt \((1 \mid 1)\) einsetzen:\[ 1 = a \cdot 2^2 + 3 \]\[ 4a = -2 \]\[ a = -\frac{1}{2} \]Kürzer am Bild: \(2\) nach rechts geht es um \(2\) nach unten, bei der Normalparabel wären es \(4\).', 'durch((-1, 3), (1, 1), (-3, 1))(x)', werte=dict(a='-1/2', y='a*(x + 1)**2 + 3', x=['x', '1'])),
  t('Graph B', r'\(y = \frac{1}{3}(x + 4)(x - 2)\)', r'Abzulesen sind die Nullstellen \(-4\) und \(2\), also \(y = a(x + 4)(x - 2)\). Der dritte Punkt \((-1 \mid -3)\):\[ -3 = a \cdot 3 \cdot (-3) \]\[ a = \frac{1}{3} \]', 'durch((-4, 0), (2, 0), (-1, -3))(x)', werte=dict(a='1/3', y='a*(x + 4)*(x - 2)', x=['x', '-1'])),
  t('Graph C', r'\(y = 3(x - 2)^2 - 4\)', r'Scheitel \((2 \mid -4)\), also \(y = a(x - 2)^2 - 4\). Vom Scheitel geht es \(1\) nach rechts und \(3\) nach oben zum Punkt \((3 \mid -1)\):\[ -1 = a \cdot 1^2 - 4 \]\[ a = 3 \]', 'durch((2, -4), (3, -1), (1, -1))(x)', werte=dict(a='3', y='a*(x - 2)**2 - 4', x=['x', '3'])),
 ]),

 dict(id='k20', kompetenz='3.3-3', stufe='kern', titel='Höchster oder tiefster Punkt bekannt', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Parabel in der Grundform.', teile=[
  t(r'Scheitel \(S(-4 \mid 1)\), Punkt \(P(-2 \mid 13)\)', r'\(y = 3x^2 + 24x + 49\)', r'Ansatz mit der Scheitelform, dann \(P\) einsetzen:\[ y = a(x + 4)^2 + 1 \]\[ 13 = a \cdot (-2 + 4)^2 + 1 \]\[ 12 = 4a \]\[ a = 3 \]Ausmultiplizieren:\[ y = 3(x^2 + 8x + 16) + 1 \]\[ y = 3x^2 + 24x + 49 \]', 'durch((-4, 1), (-2, 13), (-6, 13))(x)', werte=dict(a='3', y='a*(x + 4)**2 + 1', x=['x', '-2'], S='punkt(-4, 1)', P='punkt(-2, 13)')),
  t(r'Die Funktion \(f\) hat den grössten Wert \(12\), und zwar an der Stelle \(-3\). Zudem ist \(f(1) = 4\).', r'\(f(x) = -\frac{1}{2}x^2 - 3x + \frac{15}{2}\)', r'Der grösste Wert steht im Scheitel \((-3 \mid 12)\):\[ f(x) = a(x + 3)^2 + 12 \]\[ 4 = a \cdot 4^2 + 12 \]\[ a = -\frac{8}{16} = -\frac{1}{2} \]\(a\) ist negativ, es ist wirklich ein grösster Wert. Ausmultiplizieren:\[ f(x) = -\frac{1}{2}(x^2 + 6x + 9) + 12 \]\[ f(x) = -\frac{1}{2}x^2 - 3x + \frac{15}{2} \]', 'durch((-3, 12), (1, 4), (-7, 4))(x)', f='-(x + 3)**2/2 + 12', werte=dict(a='-1/2')),
 ]),

 dict(id='k21', kompetenz='3.3-3', stufe='kern', titel='Nullstellen bekannt', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Parabel in der Produktform und in der Grundform.', teile=[
  t(r'Nullstellen \(-6\) und \(4\), Punkt \(P(0 \mid -8)\)', r'\(y = \frac{1}{3}(x + 6)(x - 4) = \frac{1}{3}x^2 + \frac{2}{3}x - 8\)', r'\[ y = a(x + 6)(x - 4) \]\(P\) einsetzen:\[ -8 = a \cdot 6 \cdot (-4) \]\[ a = \frac{1}{3} \]\[ y = \frac{1}{3}(x^2 + 2x - 24) \]\[ y = \frac{1}{3}x^2 + \frac{2}{3}x - 8 \]', 'durch((-6, 0), (4, 0), (0, -8))(x)', werte=dict(a='1/3', y='a*(x + 6)*(x - 4)', x=['x', '0'], P='punkt(0, -8)')),
  t(r'Nullstellen \(2\) und \(10\), der grösste \(y\)-Wert ist \(8\).', r'\(y = -\frac{1}{2}(x - 2)(x - 10) = -\frac{1}{2}x^2 + 6x - 10\)', r'Der grösste Wert steht im Scheitel, und der liegt in der Mitte der Nullstellen: \(u = \frac{2 + 10}{2} = 6\). Also geht die Parabel durch \((6 \mid 8)\):\[ 8 = a(6 - 2)(6 - 10) \]\[ 8 = -16a \]\[ a = -\frac{1}{2} \]\[ y = -\frac{1}{2}(x^2 - 12x + 20) \]\[ y = -\frac{1}{2}x^2 + 6x - 10 \]', 'durch((2, 0), (10, 0), ((2 + 10)/2, 8))(x)', werte=dict(a='-1/2', u='6', y='a*(x - 2)*(x - 10)')),
  t(r'Symmetrieachse \(x = 3\), eine Nullstelle ist \(-1\), der \(y\)-Achsenabschnitt ist \(14\).', r'\(y = -2(x + 1)(x - 7) = -2x^2 + 12x + 14\)', r'Die Nullstelle \(-1\) liegt um \(4\) links der Achse, die andere um \(4\) rechts davon, bei \(7\). Mit \((0 \mid 14)\):\[ 14 = a \cdot 1 \cdot (-7) \]\[ a = -2 \]\[ y = -2(x^2 - 6x - 7) \]', 'durch((-1, 0), (3 + 4, 0), (0, 14))(x)', werte=dict(a='-2', y='a*(x + 1)*(x - 7)', x=['x', '3', '0'])),
 ]),

 dict(id='k22', kompetenz='3.3-3', stufe='kern', titel='Beliebige Punkte', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Parabel in der Grundform.', teile=[
  t(r'Die Gleichung heisst \(y = x^2 + bx + c\). Die Parabel geht durch \((2 \mid -3)\) und \((5 \mid 9)\).', r'\(y = x^2 - 3x - 1\)', r'Beide Punkte einsetzen:\[ 4 + 2b + c = -3 \]\[ 25 + 5b + c = 9 \]Die erste Gleichung von der zweiten subtrahieren:\[ 21 + 3b = 12 \]\[ b = -3 \]\[ c = -3 - 4 + 6 = -1 \]', '(x**2 - 3*x - 1, 4 - 6 - 1 == -3, 25 - 15 - 1 == 9)', werte=dict(b='-3', c='-1', y='x**2 + b*x + c')),
  t(r'Die Parabel geht durch \((-2 \mid -9)\), \((1 \mid 6)\) und \((3 \mid -4)\).', r'\(y = -2x^2 + 3x + 5\)', r'In \(y = ax^2 + bx + c\) einsetzen:\[ 4a - 2b + c = -9 \]\[ a + b + c = 6 \]\[ 9a + 3b + c = -4 \]\(c\) fällt weg, wenn du die zweite Gleichung von den beiden anderen subtrahierst:\[ 3a - 3b = -15 \]\[ 8a + 2b = -10 \]Durch \(3\) und durch \(2\) dividieren:\[ a - b = -5 \]\[ 4a + b = -5 \]Addieren: \(5a = -10\), also \(a = -2\), \(b = 3\) und \(c = 6 + 2 - 3 = 5\).', 'durch((-2, -9), (1, 6), (3, -4))(x)', werte=dict(a='-2', b='3', c='5', y='a*x**2 + b*x + c')),
 ]),

 dict(id='k23', kompetenz='3.3-3', stufe='kern', titel='Versteckte Angaben', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die Gleichung der Parabel in der Scheitelform.', teile=[
  t(r'Die Nullstellen sind \(1\) und \(7\). Der Scheitel liegt auf der Geraden \(y = x - 10\).', r'\(y = \frac{2}{3}(x - 4)^2 - 6\)', r'Der Scheitel liegt in der Mitte der Nullstellen: \(u = 4\). Auf der Geraden gehört dazu \(v = 4 - 10 = -6\).\[ y = a(x - 4)^2 - 6 \]Nullstelle \(1\) einsetzen:\[ 0 = 9a - 6 \]\[ a = \frac{2}{3} \]', 'durch((1, 0), (7, 0), ((1 + 7)/2, (1 + 7)/2 - 10))(x)', werte=dict(a='2/3', u='4', v='-6', y=['a*(x - 4)**2 - 6', 'x - 10'])),
  t(r'Die Parabel berührt die \(x\)-Achse und geht durch \((-3 \mid 8)\) und \((5 \mid 8)\).', r'\(y = \frac{1}{2}(x - 1)^2\)', r'Die beiden Punkte haben die gleiche Höhe, also liegt der Scheitel in der Mitte: \(u = \frac{-3 + 5}{2} = 1\). Berühren heisst \(v = 0\).\[ y = a(x - 1)^2 \]\[ 8 = a \cdot 4^2 \]\[ a = \frac{1}{2} \]', 'durch((-3, 8), (5, 8), (1, 0))(x)', werte=dict(a='1/2', u='1', v='0', y='a*(x - 1)**2')),
  t(r'Es gilt \(f(2) = f(8) = -3\), und der \(y\)-Achsenabschnitt ist \(5\).', r'\(f(x) = \frac{1}{2}(x - 5)^2 - \frac{15}{2}\)', r'Gleiche Werte bei \(2\) und \(8\): Der Scheitel liegt bei \(u = 5\).\[ f(x) = a(x - 5)^2 + v \]Einsetzen von \(f(0) = 5\) und \(f(2) = -3\):\[ 25a + v = 5 \]\[ 9a + v = -3 \]Subtrahieren: \(16a = 8\), also \(a = \frac{1}{2}\) und \(v = 5 - \frac{25}{2} = -\frac{15}{2}\).', 'durch((2, -3), (8, -3), (0, 5))(x)', f='(x - 5)**2/2 - 7.5', werte=dict(a='1/2', u='5', v='-15/2')),
 ]),

 dict(id='k24', kompetenz='3.3-3', stufe='kern', titel='Folientunnel im Gemüsebau', rechner=True, lernen='p9', lang=True, terme=False, bild=BILD_TUNNEL,
  auftrag=r'Der Querschnitt eines Folientunnels ist eine Parabel, am Boden \(5\text{ m}\) breit und in der Mitte \(2.5\text{ m}\) hoch. Eine Einheit ist \(1\text{ m}\), die \(x\)-Achse liegt am Boden.', teile=[
  t('Bestimme die Gleichung, wenn der Ursprung in der Mitte des Bodens liegt.', r'\(y = -0.4x^2 + 2.5\)', r'Der Scheitel ist \((0 \mid 2.5)\), rechts endet der Bogen bei \((2.5 \mid 0)\):\[ y = ax^2 + 2.5 \]\[ 0 = 6.25a + 2.5 \]\[ a = -\frac{2.5}{6.25} = -0.4 \]', 'durch((0, 2.5), (2.5, 0), (-2.5, 0))(x)', werte=dict(a='-0.4', y='a*x**2 + 2.5', x=['x', '2.5'])),
  t('Bestimme die Gleichung, wenn der Ursprung am linken Rand des Tunnels liegt.', r'\(y = -0.4x(x - 5)\)', r'Jetzt sind die Nullstellen \(0\) und \(5\) bekannt. Der Scheitel ist \((2.5 \mid 2.5)\):\[ y = ax(x - 5) \]\[ 2.5 = a \cdot 2.5 \cdot (-2.5) \]\[ a = -0.4 \]Das ist die gleiche Parabel wie vorher, um \(2.5\) nach rechts verschoben. Darum ist auch \(a\) gleich.', 'durch((0, 0), (5, 0), (2.5, 2.5))(x)', werte=dict(a='-0.4', y='a*x*(x - 5)', x=['x', '2.5'])),
  t(r'Ein Erntewagen ist \(1.6\text{ m}\) hoch. Wie breit darf er höchstens sein, wenn er genau in der Mitte des Tunnels fährt?', r'\(3\text{ m}\)', r'Mit dem Ursprung in der Mitte ist gesucht, wo der Tunnel genau \(1.6\text{ m}\) hoch ist:\[ -0.4x^2 + 2.5 = 1.6 \]\[ 0.4x^2 = 0.9 \]\[ x^2 = 2.25 \]\[ x = \pm 1.5 \]Der Wagen darf auf jeder Seite \(1.5\text{ m}\) weit reichen. Seine oberen Ecken berühren dann gerade die Folie.', '2*schluss(lambda x: durch((0, 2.5), (2.5, 0), (-2.5, 0))(x) - 1.6)[1]', x=[1.5, -1.5]),
 ]),

 # ══ 3.3-4 Extremwertaufgaben: Kern (5 Aufgaben, 15 Teile) ═════════════════════════════════════════
 dict(id='k25', kompetenz='3.3-4', stufe='kern', titel='Am kleinsten, am grössten', rechner=False, lernen='p8', terme=False,
  auftrag='Bestimme den gesuchten Wert und die Stelle, an der er angenommen wird.', teile=[
  t(r'Kleinster Wert von \(f(x) = 3x^2 - 24x + 50\)', r'Kleinster Wert \(2\) an der Stelle \(4\)', r'Die Parabel ist nach oben geöffnet, der kleinste Wert steht im Scheitel:\[ u = -\frac{-24}{2 \cdot 3} = 4 \]\[ f(4) = 48 - 96 + 50 = 2 \]', '(tief(lambda x: 3*x**2 - 24*x + 50, -20, 20), tief(lambda x: 3*x**2 - 24*x + 50, -20, 20, True))', f='3*x**2 - 24*x + 50', werte=dict(u='4')),
  t(r'Grösster Wert von \(f(x) = -x^2 + 10x - 7\), wenn nur \(0 \leq x \leq 3\) erlaubt ist', r'Grösster Wert \(14\) an der Stelle \(3\)', r'Der Scheitel liegt bei \(x = 5\) und damit ausserhalb des erlaubten Bereichs. Links vom Scheitel steigt die Parabel, also steht der grösste Wert am rechten Rand:\[ f(3) = -9 + 30 - 7 = 14 \]', '(hoch(lambda x: -x**2 + 10*x - 7, 0, 3), hoch(lambda x: -x**2 + 10*x - 7, 0, 3, True))', f='-x**2 + 10*x - 7', werte=dict(x=['5', '3'])),
  t(r'Kleinster Wert von \(f(n) = 2n^2 - 11n + 20\), wenn \(n\) eine natürliche Zahl ist', r'Kleinster Wert \(5\) an der Stelle \(3\)', r'Der Scheitel liegt bei \(\frac{11}{4} = 2.75\). Das ist keine natürliche Zahl, also die beiden Nachbarn prüfen:\[ f(2) = 8 - 22 + 20 = 6 \]\[ f(3) = 18 - 33 + 20 = 5 \]\(3\) liegt näher beim Scheitel, darum ist der Wert dort kleiner.', '(min(2*n*n - 11*n + 20 for n in range(50)), min(range(50), key=lambda n: 2*n*n - 11*n + 20))', f='2*x**2 - 11*x + 20'),
 ]),

 dict(id='k26', kompetenz='3.3-4', stufe='kern', titel='Drei Abteile in der Baumschule', unbekannte='z', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_ABTEILE, werte=dict(A=['600', '450', 'lambda x: x*(120 - 6*x)']),
  auftrag=r'Eine Baumschule legt an einer bestehenden Mauer drei gleich grosse Abteile an (Bild von oben). Die vier Windschutzwände der Länge \(x\) kosten CHF \(75\) pro Meter, der Gitterzaun an der Front mit der Länge \(L\) kostet CHF \(50\) pro Meter. Das Budget von CHF \(6000\) wird ganz gebraucht. Alle Längen sind in Metern.', teile=[
  t(r'Schreib die gesamte Fläche \(A\) als Funktion von \(x\). Gib auch die Definitionsmenge \(D\) an.', r'\(A(x) = x(120 - 6x)\), \(D = \left]0; 20\right[\)', r'Nebenbedingung sind die Kosten:\[ 4x \cdot 75 + 50L = 6000 \]\[ 50L = 6000 - 300x \]\[ L = 120 - 6x \]In \(x \cdot L\) einsetzen:\[ A(x) = x(120 - 6x) \]Beide Längen sind positiv, also \(x \gt 0\) und \(120 - 6x \gt 0\).', "(x*(6000 - 4*75*x)/50, bereich('z > 0 and 6000 - 300*z > 0', 'z'))", werte=dict(A=['x*(120 - 6*x)', 'lambda x: x*(120 - 6*x)'], L='120 - 6*x'), bedingung='x < 19'),
  t('Bei welchen Massen ist die gesamte Fläche am grössten? Wie gross ist sie dann?', r'\(x = 10\text{ m}\), \(L = 60\text{ m}\), \(A = 600\text{ m}^2\)', r'Die Nullstellen von \(A\) sind \(0\) und \(20\), der Scheitel liegt in der Mitte bei \(10\). Vor \(x^2\) steht \(-6\), also ist es ein Maximum.\[ L = 120 - 6 \cdot 10 = 60 \]\[ A = 10 \cdot 60 = 600 \]', '(hoch(lambda x: x*(6000 - 300*x)/50, 0, 20, True), (6000 - 300*10)/50, hoch(lambda x: x*(6000 - 300*x)/50, 0, 20))'),
  t(r'Gebraucht werden mindestens \(450\text{ m}^2\). Welche Längen \(x\) sind möglich?', r'\(5 \leq x \leq 15\)', r'Zuerst die Längen mit genau \(450\text{ m}^2\):\[ x(120 - 6x) = 450 \]\[ -6x^2 + 120x - 450 = 0 \]\[ x^2 - 20x + 75 = 0 \]\[ (x - 5)(x - 15) = 0 \]Bei \(5\) und bei \(15\) sind es genau \(450\text{ m}^2\). Dazwischen liegt der Scheitel, dort ist die Fläche grösser.', "bereich('0 < x < 20 and x*(6000 - 300*x)/50 >= 450')", x=[5, 15]),
 ]),

 dict(id='k27', kompetenz='3.3-4', stufe='kern', titel='Vertikaler Abstand', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Gegeben sind die Parabel \(f(x) = \frac{1}{2}x^2 - 2x\) und die Gerade \(g(x) = x + 8\). Der vertikale Abstand zweier Graphen an der Stelle \(x\) ist der Unterschied ihrer Höhen.', teile=[
  t(r'Berechne die Schnittpunkte von \(f\) und \(g\).', r'\(S_1(-2 \mid 6)\) und \(S_2(8 \mid 16)\)' + BILD_ABSTAND, r'\[ \frac{1}{2}x^2 - 2x = x + 8 \]\[ x^2 - 6x - 16 = 0 \]\[ (x + 2)(x - 8) = 0 \]Einsetzen: \(g(-2) = 6\) und \(g(8) = 16\)', '(*(punkt(z, z + 8) for z in schluss(lambda x: x**2/2 - 2*x - (x + 8))),)', f='x**2/2 - 2*x', g='x + 8', x=[-2, 8]),
  t(r'Wo ist der vertikale Abstand zwischen den beiden Schnittpunkten am grössten, und wie gross ist er dort?', r'An der Stelle \(3\) ist der Abstand \(12.5\).', r'Zwischen den Schnittpunkten liegt die Gerade oben. Differenz der Höhen:\[ d(x) = x + 8 - \left(\frac{1}{2}x^2 - 2x\right) \]\[ d(x) = -\frac{1}{2}x^2 + 3x + 8 \]Die Nullstellen von \(d\) sind die Schnittstellen \(-2\) und \(8\). Der Scheitel liegt in der Mitte bei \(3\):\[ d(3) = -4.5 + 9 + 8 = 12.5 \]', '(hoch(lambda x: x + 8 - (x**2/2 - 2*x), -2, 8, True), hoch(lambda x: x + 8 - (x**2/2 - 2*x), -2, 8))', d='x + 8 - (x**2/2 - 2*x)'),
  t(r'Die Parabel \(p(x) = x^2 - 2x + 9\) und die Gerade \(h(x) = 2x + 1\) schneiden sich nicht. Wo ist ihr vertikaler Abstand am kleinsten, und wie gross ist er dort?', r'An der Stelle \(2\) ist der Abstand \(4\).', r'Die Parabel liegt überall oben:\[ d(x) = x^2 - 2x + 9 - (2x + 1) \]\[ d(x) = x^2 - 4x + 8 \]\[ d(x) = (x - 2)^2 + 4 \]Der Scheitel \((2 \mid 4)\) ist der tiefste Punkt von \(d\).', '(tief(lambda x: x**2 - 2*x + 9 - (2*x + 1), -20, 20, True), tief(lambda x: x**2 - 2*x + 9 - (2*x + 1), -20, 20))', d='x**2 - 4*x + 8', werte=dict(p='lambda x: x**2 - 2*x + 9', h='lambda x: 2*x + 1')),
 ]),

 dict(id='k28', kompetenz='3.3-4', stufe='kern', titel='Miete für ein Lagerabteil', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'In einem Lagerhaus gibt es \(120\) gleiche Abteile zu mieten. Bei einer Monatsmiete von CHF \(40\) sind alle vermietet. Die Verwaltung nimmt an: Mit jeder Erhöhung der Miete um CHF \(5\) werden \(6\) Abteile weniger vermietet. \(n\) ist die Anzahl solcher Erhöhungen.', teile=[
  t(r'Schreib die monatlichen Einnahmen \(E\) in CHF als Funktion von \(n\). Wie gross darf \(n\) höchstens sein?', r'\(E(n) = (40 + 5n)(120 - 6n)\), höchstens \(n = 20\)', r'Nach \(n\) Erhöhungen beträgt die Miete \(40 + 5n\), vermietet sind noch \(120 - 6n\) Abteile. Einnahmen sind Miete mal Anzahl:\[ E(n) = (40 + 5n)(120 - 6n) \]\[ E(n) = -30n^2 + 360n + 4800 \]Die Anzahl \(120 - 6n\) darf nicht negativ werden, also ist \(n\) höchstens \(20\).', '((40 + 5*n)*(120 - 6*n), 120/6)', werte=dict(E='lambda n: (40 + 5*n)*(120 - 6*n)')),
  t('Bei welcher Miete sind die Einnahmen am grössten? Wie gross sind sie, und wie viele Abteile sind dann vermietet?', r'Miete CHF \(70\), Einnahmen CHF \(5880\) mit \(84\) Abteilen', r'Die Nullstellen von \(E\) sind \(-8\) und \(20\), der Scheitel liegt in der Mitte bei \(n = 6\). Das liegt im erlaubten Bereich.<br>Miete: \(40 + 5 \cdot 6 = 70\). Abteile: \(120 - 6 \cdot 6 = 84\).\[ E(6) = 70 \cdot 84 = 5880 \]', '(40 + 5*hoch(lambda n: (40 + 5*n)*(120 - 6*n), 0, 20, True), hoch(lambda n: (40 + 5*n)*(120 - 6*n), 0, 20), 120 - 6*6)', werte=dict(E='lambda n: (40 + 5*n)*(120 - 6*n)', n='6')),
  t(r'Jedes vermietete Abteil verursacht im Monat CHF \(10\) Kosten für Reinigung und Aufsicht. Bei welcher Miete ist der Betrag, der nach Abzug dieser Kosten bleibt, am grössten?', r'CHF \(75\)', r'Pro vermietetem Abteil bleiben \(40 + 5n - 10 = 30 + 5n\) Franken:\[ G(n) = (30 + 5n)(120 - 6n) \]Nullstellen \(-6\) und \(20\), Scheitel bei \(n = 7\). Miete: \(40 + 5 \cdot 7 = 75\).<br>Die Miete ist höher als vorher, weil weniger vermietete Abteile auch weniger kosten.', '40 + 5*hoch(lambda n: (40 + 5*n - 10)*(120 - 6*n), 0, 20, True)', werte=dict(G='lambda n: (30 + 5*n)*(120 - 6*n)', n='7')),
 ]),

 dict(id='k29', kompetenz='3.3-4', stufe='kern', titel='Dreieck im Rechteck', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_RECHTECK,
  auftrag=r'Das Rechteck \(ABCD\) ist \(16\text{ cm}\) lang und \(10\text{ cm}\) breit. \(P\) liegt auf \(BC\), \(Q\) auf \(CD\), und es gilt \(\overline{BP} = \overline{CQ} = x\) (in cm).', teile=[
  t(r'Schreib den Flächeninhalt \(F(x)\) des Dreiecks \(APQ\) in \(\text{cm}^2\) als Funktion von \(x\) und gib die Definitionsmenge \(D\) an.', r'\(F(x) = \frac{1}{2}x^2 - 8x + 80\), \(D = \left[0; 10\right]\)',
    r'Vom Rechteck die drei rechtwinkligen Dreiecke in den Ecken \(B\), \(C\) und \(D\) subtrahieren. Bei \(C\) sind die Katheten \(x\) und \(10 - x\), bei \(D\) sind es \(10\) und \(16 - x\).\[ 160 - \frac{16x}{2} - \frac{x(10 - x)}{2} - 5(16 - x) \]\[ 160 - 8x - 5x + \frac{1}{2}x^2 - 80 + 5x \]\[ F(x) = \frac{1}{2}x^2 - 8x + 80 \]\(P\) liegt auf \(BC\), also ist \(x\) höchstens \(10\).',
    "(dreieck((0, 0), (16, x), (16 - x, 10)), bereich('0 <= x <= 10'))", werte=dict(F='lambda x: x**2/2 - 8*x + 80'), bedingung='x < 10'),
  t('Für welches \\(x\\) ist das Dreieck am kleinsten? Wie gross ist es dann?', r'\(x = 8\), Flächeninhalt \(48\text{ cm}^2\)', r'Nach oben geöffnete Parabel, der Scheitel ist der tiefste Punkt:\[ x = -\frac{-8}{2 \cdot \frac{1}{2}} = 8 \]\[ F(8) = 32 - 64 + 80 = 48 \]\(8\) liegt in der Definitionsmenge.', '(tief(lambda x: dreieck((0, 0), (16, x), (16 - x, 10)), 0, 10, True), tief(lambda x: dreieck((0, 0), (16, x), (16 - x, 10)), 0, 10))', werte=dict(F='lambda x: x**2/2 - 8*x + 80')),
  t('Für welches \\(x\\) ist das Dreieck am grössten? Wie gross ist es dann?', r'\(x = 0\), Flächeninhalt \(80\text{ cm}^2\)', r'Bei einer nach oben geöffneten Parabel steht der grösste Wert an einem Rand der Definitionsmenge:\[ F(0) = 80 \]\[ F(10) = 50 - 80 + 80 = 50 \]Bei \(x = 0\) ist \(P = B\) und \(Q = C\). Das Dreieck ist dann das halbe Rechteck.', '(hoch(lambda x: dreieck((0, 0), (16, x), (16 - x, 10)), 0, 10, True), hoch(lambda x: dreieck((0, 0), (16, x), (16 - x, 10)), 0, 10))', werte=dict(F='lambda x: x**2/2 - 8*x + 80', P='1', B='1', Q='2', C='2')),
 ]),

 # ══ Vertiefung (6 Aufgaben, 14 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.3-1', stufe='vertiefung', titel='Zwei Schreibweisen, fehlende Zahlen', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Beide Terme beschreiben dieselbe Funktion. Bestimme die fehlenden Zahlen \(p\), \(q\), \(u\), \(c\) und \(v\).', teile=[
  t(r'\(x^2 + px + 20\) und \((x - 4)(x - q)\)', r'\(p = -9\), \(q = 5\)', r'Das konstante Glied der Produktform ist \(4q\):\[ 4q = 20 \]\[ q = 5 \]Ausmultiplizieren:\[ (x - 4)(x - 5) = x^2 - 9x + 20 \]Also ist \(p = -9\).', '(-(4 + 20/4), 20/4)'),
  t(r'\(3x^2 + 18x + c\) und \(3(x - u)^2 - 12\)', r'\(u = -3\), \(c = 15\)', r'Ausmultiplizieren:\[ 3(x^2 - 2ux + u^2) - 12 \]\[ 3x^2 - 6ux + 3u^2 - 12 \]Vor \(x\) muss auf beiden Seiten das Gleiche stehen: \(-6u = 18\), also \(u = -3\). Für das konstante Glied gilt dann \(c = 3 \cdot 9 - 12 = 15\).', '(18/-6, 3*(18/6)**2 - 12)'),
  t(r'\(x^2 - 2kx + 7\) und \((x - u)^2 + v\). Hier hängen \(u\) und \(v\) vom Parameter \(k\) ab.', r'\(u = k\), \(v = 7 - k^2\)', r'Quadratisch ergänzen wie mit einer Zahl. Die Hälfte von \(2k\) ist \(k\):\[ x^2 - 2kx + k^2 - k^2 + 7 \]\[ (x - k)^2 + 7 - k^2 \]', '(k, 7 - k**2, gleich((x - k)**2 + 7 - k**2, x**2 - 2*k*x + 7))', werte=dict(u='k', v='7 - k**2')),
 ]),

 dict(id='v2', kompetenz='3.3-2', stufe='vertiefung', titel='Zwei Bewegungen nacheinander', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Gegeben ist die Parabel \(y = 2x^2 - 4x + 5\).', teile=[
  t(r'Sie wird an der \(y\)-Achse gespiegelt und danach um \(4\) nach rechts verschoben. Gib die neue Gleichung in der Grundform an. Kommt dasselbe heraus, wenn man zuerst verschiebt und dann spiegelt?', r'\(y = 2x^2 - 12x + 21\), in der anderen Reihenfolge kommt eine andere Parabel heraus.', r'Verfolge den Scheitel. Zuerst die Scheitelform:\[ y = 2(x - 1)^2 + 3 \]Spiegeln bringt \((1 \mid 3)\) nach \((-1 \mid 3)\), Verschieben dann nach \((3 \mid 3)\). Die Öffnung ändert sich nicht:\[ y = 2(x - 3)^2 + 3 \]\[ y = 2x^2 - 12x + 21 \]In der anderen Reihenfolge wandert der Scheitel zuerst nach \((5 \mid 3)\) und dann nach \((-5 \mid 3)\).', '(lambda f: (f(-(x - 4)), not gleich(sp(lambda z: f(-(z - 4)))[0], sp(lambda z: f(-z - 4))[0])))(lambda z: 2*z**2 - 4*z + 5)', y=['2*x**2 - 4*x + 5', '2*(x - 3)**2 + 3']),
  t(r'Spiegelt man sie an einem Punkt \(P\), so entsteht die Parabel \(y = -2x^2 + 20x - 49\). Bestimme \(P\).', r'\(P(3 \mid 2)\)', r'Scheitelform der neuen Parabel:\[ y = -2(x^2 - 10x + 25) + 50 - 49 \]\[ y = -2(x - 5)^2 + 1 \]\(P\) liegt in der Mitte zwischen dem Scheitel \((1 \mid 3)\) und seinem Bild \((5 \mid 1)\):\[ \frac{1 + 5}{2} = 3 \]\[ \frac{3 + 1}{2} = 2 \]', '(punkt((sp(lambda x: 2*x**2 - 4*x + 5)[0] + sp(lambda x: -2*x**2 + 20*x - 49)[0])/2, (sp(lambda x: 2*x**2 - 4*x + 5)[1] + sp(lambda x: -2*x**2 + 20*x - 49)[1])/2), gleich_f(lambda x: 2*2 - (2*(6 - x)**2 - 4*(6 - x) + 5), lambda x: -2*x**2 + 20*x - 49))', y='-2*x**2 + 20*x - 49', werte=dict(P='punkt(3, 2)')),
  t(r'Mit welcher Verschiebung kommt sie auf die Parabel \(y = 2x^2 + 12x + 7\)?', r'Um \(4\) nach links und um \(14\) nach unten.', r'Scheitelform der zweiten Parabel:\[ y = 2(x^2 + 6x + 9) - 18 + 7 \]\[ y = 2(x + 3)^2 - 11 \]Der Scheitel wandert von \((1 \mid 3)\) nach \((-3 \mid -11)\). Horizontal ist das \(-3 - 1 = -4\), vertikal \(-11 - 3 = -14\).', '(sp(lambda x: 2*x**2 - 4*x + 5)[0] - sp(lambda x: 2*x**2 + 12*x + 7)[0], sp(lambda x: 2*x**2 - 4*x + 5)[1] - sp(lambda x: 2*x**2 + 12*x + 7)[1])', y='2*x**2 + 12*x + 7'),
 ]),

 dict(id='v3', kompetenz='3.3-2', stufe='vertiefung', titel='Berühren oder vorbeigehen', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Eine Tangente ist eine Gerade, die die Parabel berührt.', teile=[
  t(r'Welche Tangente an die Parabel \(y = x^2 - 5x + 11\) steht senkrecht auf der Geraden \(y = -\frac{1}{3}x + 2\)? Gib auch den Berührpunkt \(B\) an.', r'\(y = 3x - 5\), \(B(4 \mid 7)\)', r'Stehen zwei Geraden senkrecht aufeinander, so ist das Produkt ihrer Steigungen \(-1\). Die Tangente hat also die Steigung \(3\):\[ x^2 - 5x + 11 = 3x + q \]\[ x^2 - 8x + 11 - q = 0 \]\[ D = 64 - 4(11 - q) = 20 + 4q \]\[ 20 + 4q = 0 \]\[ q = -5 \]Berührpunkt: \(x = \frac{8}{2} = 4\) und \(y = 3 \cdot 4 - 5 = 7\).', '(3*x - 5, punkt(4, 4**2 - 5*4 + 11), schluss(lambda x: x**2 - 5*x + 11 - (3*x - 5)) == [4], gleich(3*(-1/3), -1))', werte=dict(q='-5', D='0', x=['x', '4'], y=['3*x - 5', 'x**2 - 5*x + 11', '-x/3 + 2', '7'])),
  t(r'Für welche \(m\) haben die Gerade \(y = mx\) und die Parabel \(y = x^2 - 6x + 16\) keinen gemeinsamen Punkt?', r'\(-14 \lt m \lt 2\)', r'\[ x^2 - 6x + 16 = mx \]\[ x^2 - (6 + m)x + 16 = 0 \]\[ D = (6 + m)^2 - 64 \]Keinen gemeinsamen Punkt gibt es für \(D \lt 0\):\[ (6 + m)^2 \lt 64 \]\[ -8 \lt 6 + m \lt 8 \]\[ -14 \lt m \lt 2 \]Für \(m = -14\) und \(m = 2\) ist die Gerade eine Tangente. Dazwischen geht sie an der Parabel vorbei.', "bereich('(6 + m)**2 - 4*16 < 0', 'm')", werte=dict(m=['0', '-14', '2'], D='-28', x=['4', 'x'], y=['2*x', '0*x', 'x**2 - 6*x + 16'])),
 ]),

 dict(id='v4', kompetenz='3.3-3', stufe='vertiefung', titel='Zwei Parabeln passen', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Zu den Angaben gibt es zwei Parabeln. Bestimme beide Gleichungen.', teile=[
  t(r'\(a = \frac{1}{4}\), der \(y\)-Achsenabschnitt ist \(4\), und die Parabel berührt die \(x\)-Achse.', r'\(y = \frac{1}{4}(x - 4)^2\) und \(y = \frac{1}{4}(x + 4)^2\)', r'Berühren heisst, dass der Scheitel auf der \(x\)-Achse liegt: \(y = \frac{1}{4}(x - u)^2\). Mit \((0 \mid 4)\):\[ 4 = \frac{1}{4}u^2 \]\[ u^2 = 16 \]\[ u = \pm 4 \]', '((x - sqrt(4/0.25))**2/4, (x + sqrt(4/0.25))**2/4)', werte=dict(u=['4', '-4'], y=['(x - 4)**2/4', '(x + 4)**2/4'])),
  t(r'Die Nullstellen sind \(0\) und \(4\), und die Parabel berührt die Gerade \(y = 2x - 9\).', r'\(y = x(x - 4)\) und \(y = \frac{1}{4}x(x - 4)\)', r'Ansatz \(y = ax(x - 4)\), gleichsetzen und ordnen:\[ ax^2 - 4ax = 2x - 9 \]\[ ax^2 - (4a + 2)x + 9 = 0 \]Berühren heisst \(D = 0\):\[ (4a + 2)^2 - 36a = 0 \]\[ 16a^2 + 16a + 4 - 36a = 0 \]\[ 16a^2 - 20a + 4 = 0 \]\[ 4a^2 - 5a + 1 = 0 \]\[ a = \frac{5 \pm \sqrt{25 - 16}}{8} = \frac{5 \pm 3}{8} \]Also \(a = 1\) oder \(a = \frac{1}{4}\). Die Berührpunkte liegen bei \(x = 3\) und \(x = 6\).', '(x*(x - 4), x*(x - 4)/4, schluss(lambda x: x*(x - 4) - (2*x - 9)) == [3], schluss(lambda x: x*(x - 4)/4 - (2*x - 9)) == [6])', werte=dict(a=['1', '1/4'], D='0', x=['x', '3', '6'], y=['x*(x - 4)', 'x*(x - 4)/4', '2*x - 9'])),
 ]),

 dict(id='v5', kompetenz='3.3-4', stufe='vertiefung', titel='Quadrat und Rechteck auf einer Strecke', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_STRECKE,
  auftrag=r'Auf einer \(12\text{ cm}\) langen Strecke \(AB\) liegt der Punkt \(T\). Über \(AT\) steht ein Quadrat, über \(TB\) ein Rechteck, das dreimal so hoch wie breit ist. \(x\) ist die Länge von \(AT\) in cm.', teile=[
  t(r'Für welches \(x\) sind beide Flächen zusammen am kleinsten? Wie gross sind sie dann zusammen?', r'\(x = 9\), beide Flächen zusammen \(108\text{ cm}^2\)', r'Das Rechteck ist \(12 - x\) breit und \(3(12 - x)\) hoch:\[ A(x) = x^2 + 3(12 - x)^2 \]\[ A(x) = 4x^2 - 72x + 432 \]Der Scheitel liegt bei \(\frac{72}{2 \cdot 4} = 9\). Die Parabel ist nach oben geöffnet, und \(9\) liegt zwischen \(0\) und \(12\).\[ A(9) = 81 + 27 = 108 \]', '(tief(lambda x: x*x + (12 - x)*3*(12 - x), 0, 12, True), tief(lambda x: x*x + (12 - x)*3*(12 - x), 0, 12))', A='x**2 + 3*(12 - x)**2'),
  t(r'Das Rechteck darf höchstens \(6\text{ cm}\) hoch sein. Welches \(x\) gibt jetzt die kleinste Gesamtfläche, und wie gross ist sie?', r'\(x = 10\), beide Flächen zusammen \(112\text{ cm}^2\)', r'Die Höhe begrenzt \(x\):\[ 3(12 - x) \leq 6 \]\[ 12 - x \leq 2 \]\[ x \geq 10 \]Der Scheitel bei \(9\) ist nicht mehr erlaubt. Rechts davon steigt die Parabel, also ist \(x\) so klein wie möglich:\[ A(10) = 100 + 3 \cdot 4 = 112 \]', '(tief(lambda x: x*x + 3*(12 - x)**2, 10, 12, True), tief(lambda x: x*x + 3*(12 - x)**2, 10, 12), 3*(12 - 10) == 6)', A='x**2 + 3*(12 - x)**2', werte=dict(x=['10', '10.5'])),
 ]),

 dict(id='v6', kompetenz='3.3-4', stufe='vertiefung', titel='Kleinster Abstand, grösstes Dreieck', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Der Ursprung heisst \(O\). Der Punkt \(P(x \mid y)\) wandert auf dem Graphen.', teile=[
  t(r'\(P\) liegt auf der Geraden \(y = 3x - 10\). Für welchen Punkt \(P\) ist der Abstand \(d = \overline{OP}\) am kleinsten? Wie gross ist er, auf zwei Dezimalen?', r'\(P(3 \mid -1)\), \(d \approx 3.16\)', r'Mit Pythagoras:\[ d^2 = x^2 + (3x - 10)^2 \]\[ d^2 = 10x^2 - 60x + 100 \]Der Abstand ist am kleinsten, wenn sein Quadrat am kleinsten ist. Das ist eine Parabel mit dem Scheitel bei \(x = \frac{60}{20} = 3\).\[ y = 3 \cdot 3 - 10 = -1 \]\[ d = \sqrt{3^2 + (-1)^2} = \sqrt{10} \approx 3.16 \]', '(punkt(tief(lambda x: x**2 + (3*x - 10)**2, -9, 9, True), 3*3 - 10), sqrt(tief(lambda x: x**2 + (3*x - 10)**2, -9, 9)))', werte=dict(d='sqrt(10)', x='3', y='-1', str_OP='sqrt(10)')),
  t(r'\(P\) liegt auf der Parabel \(y = 27 - x^2\) mit \(0 \lt x \lt \sqrt{27}\), und \(F(x \mid 0)\) liegt vertikal unter \(P\). Für welches \(x\) ist der Flächeninhalt des Dreiecks \(OFP\) am grössten, auf eine Dezimale? Wie gross ist er?', r'\(x = 3.0\), Flächeninhalt \(27\)', r'Katheten sind \(x\) und \(27 - x^2\):\[ A(x) = \frac{1}{2}x(27 - x^2) \]Das ist keine quadratische Funktion, es gibt keine Scheitelformel. Suche den grössten Wert mit der Tabellenfunktion, zuerst mit Schrittweite \(1\), dann mit \(0.1\):\[ A(2.9) \approx 26.96 \]\[ A(3) = 27 \]\[ A(3.1) \approx 26.95 \]', '(round(hoch(lambda x: x*(27 - x**2)/2, 0, sqrt(27), True), 1), hoch(lambda x: x*(27 - x**2)/2, 0, sqrt(27)))', A='x*(27 - x**2)/2', x=[3], y='27 - x**2', werte=dict(F='punkt(x, 0)'), bedingung='x < 5.1'),
 ]),

 # ══ Zusatz (2 Aufgaben, 4 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.3-2', stufe='zusatz', titel='Der Scheitel wandert', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Zu jeder reellen Zahl \(k\) gehört die Parabel \(y = x^2 - 2kx + k\).', teile=[
  t(r'Gib den Scheitel in Abhängigkeit von \(k\) an. Auf welcher Kurve liegen alle diese Scheitel?', r'\(S(k \mid k - k^2)\), alle Scheitel liegen auf der Parabel \(y = -x^2 + x\).', r'Quadratisch ergänzen:\[ x^2 - 2kx + k^2 - k^2 + k = (x - k)^2 + k - k^2 \]Beim Scheitel ist \(x = k\) und \(y = k - k^2\). Setzt man \(x\) für \(k\) ein, so entsteht \(y = x - x^2\).', '(punkt(*sp(lambda x: x**2 - 2*k*x + k)), -x**2 + x)', werte=dict(y=['x - x**2', 'k - k**2'], x=['x', 'k'])),
  t(r'Für welches \(k\) liegt der Scheitel am höchsten? Wie viele Nullstellen hat diese Parabel?', r'\(k = \frac{1}{2}\), sie hat keine Nullstelle.', r'Die Höhe \(k - k^2 = k(1 - k)\) ist als Funktion von \(k\) eine nach unten geöffnete Parabel mit den Nullstellen \(0\) und \(1\). Am höchsten ist sie bei \(k = \frac{1}{2}\) mit dem Wert \(\frac{1}{4}\). Der Scheitel liegt also über der \(x\)-Achse, und die Parabel \(y = x^2 - x + \frac{1}{2}\) ist nach oben geöffnet.', '(hoch(lambda k: k - k**2, -5, 5, True), schluss(lambda x: x**2 - x + 0.5) == [])', y='x**2 - x + 0.5'),
 ]),

 dict(id='z2', kompetenz='3.3-2', stufe='zusatz', titel='Parabel gleich Gerade plus Rest', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Die Funktion \(f(x) = 3x^2 - 5x + 2\) ist die Summe von \(3x^2\) und der linearen Funktion \(g(x) = -5x + 2\).', teile=[
  t(r'Begründe damit: Die Gerade \(g\) berührt die Parabel \(f\). In welchem Punkt?', r'Sie berührt im Punkt \(B(0 \mid 2)\), dem Schnittpunkt der Parabel mit der \(y\)-Achse.', r'\[ f(x) - g(x) = 3x^2 \]Dieser Unterschied ist nur bei \(x = 0\) null und sonst positiv. Die Graphen haben also genau einen gemeinsamen Punkt, und überall sonst liegt die Parabel über der Geraden.', '(punkt(schluss(lambda x: 3*x**2 - 5*x + 2 - (-5*x + 2))[0], 2), len(schluss(lambda x: 3*x**2 - 5*x + 2 - (-5*x + 2))) == 1)', f='3*x**2 - 5*x + 2', g='-5*x + 2', x=[0]),
  t(r'Bestimme so die Tangente an die Parabel \(f\) im Punkt mit \(x = 2\). Setze dazu \(x = 2 + h\) ein.', r'\(y = 7x - 10\)', r'\[ 3(2 + h)^2 - 5(2 + h) + 2 \]\[ 12 + 12h + 3h^2 - 10 - 5h + 2 \]\[ 3h^2 + 7h + 4 \]Der Rest \(3h^2\) ist nur bei \(h = 0\) null. Die Tangente ist also \(y = 7h + 4\). Mit \(h = x - 2\):\[ y = 7(x - 2) + 4 = 7x - 10 \]', '(7*x - 10, schluss(lambda x: 3*x**2 - 5*x + 2 - (7*x - 10)) == [2])', werte=dict(h=['x - 2', '0'], x=['x', '2', '2 + h'], y='7*x - 10')),
 ]),

 # ══ Anwendungen (5 Aufgaben, 14 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.3-2', stufe='anwendung', niveau='einfach', titel='Löschen aus Distanz', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Der Wasserstrahl aus einem Löschrohr folgt ungefähr der Parabel \(h(x) = -0.02x^2 + 0.8x + 1.5\). Dabei ist \(x\) die horizontale Entfernung vom Rohr und \(h\) die Höhe über dem Boden, beides in Metern.', teile=[
  t('In welcher Höhe verlässt das Wasser das Rohr, und wie hoch steigt der Strahl?', r'Austritt in \(1.5\text{ m}\) Höhe, höchster Punkt in \(9.5\text{ m}\) Höhe', r'Am Rohr ist \(x = 0\), also \(h(0) = 1.5\). Der höchste Punkt ist der Scheitel:\[ u = -\frac{0.8}{2 \cdot (-0.02)} = 20 \]\[ h(20) = -8 + 16 + 1.5 = 9.5 \]', '(1.5, hoch(lambda x: -0.02*x**2 + 0.8*x + 1.5, 0, 50))', werte=dict(h='lambda x: -0.02*x**2 + 0.8*x + 1.5', u='20', x='0')),
  t(r'Über welchem Bereich ist der Strahl mindestens \(7.5\text{ m}\) hoch?', r'\(10 \leq x \leq 30\)', r'Mit der Scheitelform \(h(x) = -0.02(x - 20)^2 + 9.5\):\[ -0.02(x - 20)^2 + 9.5 \geq 7.5 \]\[ (x - 20)^2 \leq 100 \]Höchstens \(10\text{ m}\) vom Scheitel entfernt, das heisst von \(10\text{ m}\) bis \(30\text{ m}\).', "bereich('x >= 0 and -0.02*x**2 + 0.8*x + 1.5 >= 7.5 - 1e-9')", werte=dict(h='lambda x: -0.02*x**2 + 0.8*x + 1.5', x=['x', '15'])),
  t('Wie weit vom Rohr trifft das Wasser auf den ebenen Boden? Runde auf eine Dezimale.', r'\(41.8\text{ m}\)', r'Am Boden ist \(h(x) = 0\):\[ -0.02x^2 + 0.8x + 1.5 = 0 \]\[ x = \frac{-0.8 \pm \sqrt{0.64 + 0.12}}{-0.04} \]Das gibt \(x \approx -1.8\) oder \(x \approx 41.8\). Die negative Lösung liegt hinter dem Rohr und zählt nicht.[[(-0.8-√(0.76))÷(-0.04)|41.79449472]]', 'schluss(lambda x: -0.02*x**2 + 0.8*x + 1.5)[1]', werte=dict(h='lambda x: -0.02*x**2 + 0.8*x + 1.5', x=['schluss(lambda x: -0.02*x**2 + 0.8*x + 1.5)[0]', 'schluss(lambda x: -0.02*x**2 + 0.8*x + 1.5)[1]'])),
 ]),

 dict(id='a2', kompetenz='3.3-3', stufe='anwendung', niveau='mittel', titel='Lichterkette über dem Platz', rechner=True, lernen='p9', lang=True, terme=False, bild=BILD_KETTE,
  auftrag=r'Eine Lichterkette hängt zwischen zwei Masten, die \(40\text{ m}\) voneinander entfernt sind. Befestigt ist sie auf beiden Seiten in \(12\text{ m}\) Höhe, in der Mitte hängt sie noch \(7\text{ m}\) über dem Boden. Als Modell dient eine Parabel.', teile=[
  t('Wähle ein Koordinatensystem mit dem Ursprung am Boden in der Mitte zwischen den Masten und stelle die Gleichung auf (Einheit Meter).', r'\(y = 0.0125x^2 + 7\)', r'Der Scheitel ist \((0 \mid 7)\), die Lichterkette endet rechts bei \((20 \mid 12)\):\[ y = ax^2 + 7 \]\[ 12 = 400a + 7 \]\[ a = \frac{5}{400} = 0.0125 \]', 'durch((-20, 12), (0, 7), (20, 12))(x)', werte=dict(a='0.0125', y='a*x**2 + 7', x=['x', '20'])),
  t(r'Zur Kontrolle wird gemessen: \(10\text{ m}\) neben der Mitte hängt die Lichterkette in \(8.27\text{ m}\) Höhe, \(16\text{ m}\) neben der Mitte in \(10.15\text{ m}\) Höhe. Stimmt das Modell an diesen Stellen auf \(10\text{ cm}\) genau?', r'Ja. Das Modell gibt \(8.25\text{ m}\) und \(10.2\text{ m}\), die Unterschiede sind \(2\text{ cm}\) und \(5\text{ cm}\).', r'\[ 0.0125 \cdot 10^2 + 7 = 8.25 \]\[ 0.0125 \cdot 16^2 + 7 = 10.2 \]Die Unterschiede sind \(8.27 - 8.25 = 0.02\) und \(10.2 - 10.15 = 0.05\), in Metern. Beide sind kleiner als \(0.1\).', '(0.0125*100 + 7, 0.0125*256 + 7, 100*(8.27 - 0.0125*100 - 7), 100*(0.0125*256 + 7 - 10.15))'),
  t(r'Auf einem Streifen in der Mitte hängt die Lichterkette weniger als \(8\text{ m}\) hoch. Wie breit ist er, auf eine Dezimale?', r'\(17.9\text{ m}\)', r'\[ 0.0125x^2 + 7 = 8 \]\[ x^2 = \frac{1}{0.0125} = 80 \]\[ x = \pm\sqrt{80} \approx \pm 8.94 \]Der Streifen reicht von \(-8.94\) bis \(8.94\):\[ 2 \cdot \sqrt{80} \approx 17.9 \][[2√(80)|17.88854382]]', '2*sqrt((8 - 7)/0.0125)', werte=dict(x=['sqrt(80)', '-sqrt(80)'])),
 ]),

 dict(id='a3', kompetenz='3.3-4', stufe='anwendung', niveau='mittel', titel='Kabelkanal mit Trennwand', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_KANAL,
  auftrag=r'Ein geschlossener Kabelkanal mit rechteckigem Querschnitt hat Boden, Deckel, zwei Seitenwände und in der Mitte eine Trennwand (Bild). Diese fünf Teile werden aus Blech geschnitten. Im Querschnitt sind sie zusammen \(48\text{ cm}\) lang, die Blechdicke zählt nicht.', teile=[
  t(r'Wie hoch und wie breit ist der Kanal mit dem grössten Querschnitt? Wie gross ist dieser?', r'\(8\text{ cm}\) hoch, \(12\text{ cm}\) breit, \(96\text{ cm}^2\)', r'Mit der Höhe \(h\) und der Breite \(b\):\[ 3h + 2b = 48 \]\[ b = 24 - 1.5h \]\[ A(h) = h(24 - 1.5h) \]Die Höhe liegt zwischen \(0\) und \(16\), das sind die Nullstellen von \(A\). Der Scheitel ist in der Mitte bei \(h = 8\). Dann ist \(b = 24 - 12 = 12\) und \(A(8) = 8 \cdot 12 = 96\).', '(hoch(lambda h: h*(48 - 3*h)/2, 0, 16, True), (48 - 3*8)/2, hoch(lambda h: h*(48 - 3*h)/2, 0, 16))', werte=dict(b=['24 - 1.5*h', '12'], h=['h', '8'], A='lambda h: h*(24 - 1.5*h)')),
  t(r'Unter dem Doppelboden darf der Kanal höchstens \(6\text{ cm}\) hoch sein. Welche Masse sind jetzt am besten, und um wie viele Prozent ist der Querschnitt kleiner als vorher?', r'\(6\text{ cm}\) hoch, \(15\text{ cm}\) breit, der Querschnitt ist \(6.25\,\%\) kleiner', r'Der Scheitel bei \(8\) ist nicht mehr erlaubt. Links davon steigt die Parabel, also ist die grösste erlaubte Höhe die beste, \(h = 6\):\[ b = 24 - 9 = 15 \]\[ A(6) = 6 \cdot 15 = 90 \]Es fehlen \(6\) von \(96\):\[ \frac{6}{96} = 0.0625 = 6.25\,\% \]', '(hoch(lambda h: h*(48 - 3*h)/2, 0, 6, True), (48 - 3*6)/2, 1 - hoch(lambda h: h*(48 - 3*h)/2, 0, 6)/hoch(lambda h: h*(48 - 3*h)/2, 0, 16))', werte=dict(b='15', h='6', A='lambda h: h*(24 - 1.5*h)')),
 ]),

 dict(id='a4', kompetenz='3.3-4', stufe='anwendung', niveau='anspruchsvoll', titel='Materialseilbahn über eine Mulde', rechner=True, lernen='p8', lang=True, terme=False, bild=BILD_MULDE,
  auftrag=r'Das Tragseil einer Materialseilbahn ist straff von \(A(0 \mid 15)\) nach \(B(60 \mid 27)\) gespannt und gilt als gerade. Der Boden darunter folgt der Parabel \(g(x) = 0.02x^2 - x + 15\) für \(0 \leq x \leq 60\). Alle Angaben sind in Metern.', teile=[
  t(r'Bestimme die Gleichung \(s(x)\) des Seils und zeige, dass \(A\) und \(B\) am Boden liegen.', r'\(s(x) = 0.2x + 15\), \(g(0) = 15\) und \(g(60) = 27\)', r'Die Steigung des Seils ist \(\frac{27 - 15}{60} = 0.2\), der Achsenabschnitt ist \(15\).<br>Boden an den Enden:\[ g(0) = 15 \]\[ g(60) = 72 - 60 + 15 = 27 \]', '(15 + (27 - 15)/60*x, 0.02*0**2 - 0 + 15, 0.02*60**2 - 60 + 15)', werte=dict(s='lambda x: 0.2*x + 15', g='lambda x: 0.02*x**2 - x + 15')),
  t('Wo hängt das Seil am höchsten über dem Boden, und wie hoch? Ist das über dem tiefsten Punkt des Bodens?', r'Bei \(x = 30\) ist es \(18\text{ m}\) hoch. Nein, der tiefste Punkt des Bodens liegt bei \(x = 25\).', r'Differenz der Höhen:\[ d(x) = 0.2x + 15 - (0.02x^2 - x + 15) \]\[ d(x) = -0.02x^2 + 1.2x \]Die Nullstellen sind \(0\) und \(60\), der Scheitel liegt in der Mitte bei \(30\):\[ d(30) = -18 + 36 = 18 \]Scheitel des Bodens: \(\frac{1}{2 \cdot 0.02} = 25\)', '(hoch(lambda x: 0.2*x + 15 - (0.02*x**2 - x + 15), 0, 60, True), hoch(lambda x: 0.2*x + 15 - (0.02*x**2 - x + 15), 0, 60), tief(lambda x: 0.02*x**2 - x + 15, 0, 60, True))', d='-0.02*x**2 + 1.2*x', x=[30, 25]),
  t(r'Eine Kiste reicht bis \(5\text{ m}\) unter das Seil. Unter ihr sollen mindestens \(5\text{ m}\) frei sein. Auf welchem Abschnitt ist das so?', r'\(10 \leq x \leq 50\)', r'Das Seil muss mindestens \(5 + 5 = 10\) Meter über dem Boden hängen:\[ -0.02x^2 + 1.2x \geq 10 \]Mit \(-50\) multiplizieren, das Zeichen kehrt sich um:\[ x^2 - 60x + 500 \leq 0 \]\[ (x - 10)(x - 50) \leq 0 \]Die Parabel \(y = x^2 - 60x + 500\) ist nach oben geöffnet. Zwischen den Nullstellen \(10\) und \(50\) liegt sie unter der \(x\)-Achse.', "bereich('0 <= x <= 60 and -0.02*x**2 + 1.2*x >= 10 - 1e-9')", werte=dict(x=['x', '20'], y='x**2 - 60*x + 500')),
 ]),

 dict(id='a5', kompetenz='3.3-2, 3.3-3', stufe='anwendung', niveau='anspruchsvoll', titel='Durchfahrt in einer Bogenhalle', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Der Querschnitt einer Halle ist eine symmetrische Parabel. Der Boden ist verstellt, darum wird weiter oben gemessen: In \(2\text{ m}\) Höhe ist die Halle innen \(10\text{ m}\) breit, in \(3.6\text{ m}\) Höhe noch \(6\text{ m}\).', teile=[
  t(r'Bestimme die Gleichung der Parabel. Lege den Ursprung am Boden unter den höchsten Punkt (Einheit Meter).', r'\(y = -0.1x^2 + 4.5\)', r'Wegen der Symmetrie ist \(y = ax^2 + c\). Von der Mitte aus ist die Halle halb so breit nach jeder Seite. Bekannt sind also die Punkte \((5 \mid 2)\) und \((3 \mid 3.6)\):\[ 25a + c = 2 \]\[ 9a + c = 3.6 \]Subtrahieren:\[ 16a = -1.6 \]\[ a = -0.1 \]\[ c = 2 + 2.5 = 4.5 \]', 'durch((-5, 2), (5, 2), (3, 3.6))(x)', werte=dict(a='-0.1', c='4.5', y='a*x**2 + c')),
  t('Wie breit ist die Halle am Boden, auf eine Dezimale?', r'\(13.4\text{ m}\)', r'\[ -0.1x^2 + 4.5 = 0 \]\[ x^2 = 45 \]\[ x = \pm\sqrt{45} \]Die Halle reicht von \(-\sqrt{45}\) bis \(\sqrt{45}\):\[ 2 \cdot \sqrt{45} \approx 13.4 \][[2√(45)|13.41640786]]', '(lambda s: s[1] - s[0])(schluss(durch((-5, 2), (5, 2), (3, 3.6))))', werte=dict(x=['sqrt(45)', '-sqrt(45)'])),
  t(r'Durch die Halle führen zwei Fahrspuren nebeneinander, jede \(3.5\text{ m}\) breit. Die Trennlinie liegt genau in der Mitte. Über jeder Stelle der Fahrspuren müssen zwischen Fahrzeug und Hallendach \(20\text{ cm}\) frei bleiben. Welche Fahrzeughöhe ist höchstens erlaubt? Runde auf ganze Zentimeter ab.', r'\(3.07\text{ m}\)', r'Am niedrigsten ist die Halle am äusseren Rand der Fahrspur, bei \(x = 3.5\):\[ -0.1 \cdot 3.5^2 + 4.5 = 3.275 \]Davon gehen \(0.2\text{ m}\) weg: \(3.275 - 0.2 = 3.075\). Abgerundet, nicht aufgerundet, damit der Platz reicht.', 'floor(100*(durch((-5, 2), (5, 2), (3, 3.6))(3.5) - 0.2) + 1e-9)/100', werte=dict(x='3.5')),
 ]),
]
