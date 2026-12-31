r"""Lernpfad 3.5 Trigonometrische Funktionen (Schwerpunktfach): Verlauf, Periode und Symmetrie von Sinus, Cosinus und Tangens, die allgemeine
Sinusfunktion, vom Graphen zur Gleichung, Schwingungen, Gleichungen am Graphen.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Dreiecke, Einheitskreis und Grundgleichungen in Grad gehören ins Grundlagenfach (5.3 bis 5.5), Transformationen beliebiger
Funktionen zu 3.1. Additionstheoreme und Formeln für doppelte oder halbe Winkel führt dieses Lehrmittel nicht ein.

HILFEN    alle(f, a, b) alle Nullstellen in [a; b], auch Berührstellen, ohne Pole; extrem(f, a, b, art) Hoch- oder Tiefpunkte; periode(f) kleinste
          Periode; wm(f) Wertemenge als Bedingung; aus_ht(H, T, n) Welle aus Hoch- und Tiefpunkt, die n halbe Perioden auseinanderliegen;
          kleinste(f) kleinste positive Verschiebung s mit f(s, x) = 0 für alle x; trifft_zu(test) bei welchen der drei Funktionen gilt es;
          anzahl(f) Anzahl Lösungen als Wort; graph_zu(f) liest die Zuordnung aus den gezeichneten Funktionen ab.
"""
import math
import re
from math import asin, atan, cos, pi, sin, sqrt, tan

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, figur, graph, graph_frei, kreis, name, schrift, strecke, tafel

SEITE = dict(datei='lernpfade/trigonometrische-funktionen.html', nr='3.5', titel='Trigonometrische Funktionen', matrix='s3', nav='s3-5',
             lead='§A Aufgaben mit §T Teilaufgaben, von den drei Grundkurven über Amplitude, Periode und Verschiebung bis zu Schwingungen und '
                  'Gleichungen am Graphen. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Bogenmass und exakte Werte am Einheitskreis, zum Beispiel \(60^\circ = \frac{\pi}{3}\) und \(\cos\left(\frac{\pi}{3}\right) = \frac{1}{2}\), '
                       r'und Graphen verschieben und strecken.',
             vorlink=[('Präsentation Einheitskreis', 'praesentationen/einheitskreis.html'), ('Themenseite Einheitskreis', 'grundlagen/g5-4-einheitskreis.html')],
             kurz=['Verlauf, Periode, Symmetrie'],
             anwendung='Zeichne zuerst eine Skizze mit Mittellinie und Periode. Der Rechner steht im Bogenmass.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[180], vertiefung=[42], zusatz=[6], anwendung=42)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
K = '3.5-1'
UMFANG = {('kern', K): 78, ('vertiefung', K): 15, ('zusatz', K): 1, ('anwendung', ''): 11}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/trigonometrische-funktionen.html#thema={n}') for n in range(1, 14)}
RAD = 'Rechner im Bogenmass (RAD).'


def t(text, resultat, loesung, pruefung, werte=None, y=None, x=None, **mehr):
    """Teilaufgabe; y ist ein Term in x, x die Zahlen, die im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    if y:
        w['y'] = y
    if x is not None:
        w['x'] = [str(z) for z in x] + ['x']
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def _halb(f, a, b):
    for _ in range(100):
        m = (a + b) / 2
        a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
    return (a + b) / 2


def _steigung(f, h=1e-3):
    return lambda x: (f(x + h) - f(x - h)) / (2 * h)


def alle(f, a, b, n=6000):
    """Alle Nullstellen in [a; b]: Vorzeichenwechsel (ohne Pole) und Berührstellen."""
    rand = (b - a) / n * 0.37
    xs = [a - rand + (b - a + 2 * rand) * i / n for i in range(n + 1)]
    aus = []
    for g in (f, _steigung(f)):
        ys = [g(x) for x in xs]
        for p, q, u, v in zip(xs, xs[1:], ys, ys[1:]):
            if u == 0 or u * v < 0:
                z = p if u == 0 else _halb(g, p, q)
                if abs(f(z)) < 1e-9 and a - 1e-9 <= z <= b + 1e-9 and not any(abs(z - w) < 1e-6 for w in aus):
                    aus.append(z)
    return [z if abs(z) > 1e-9 else 0.0 for z in sorted(aus)]


def extrem(f, a, b, art):
    """Hochpunkte ('H') oder Tiefpunkte ('T') mit a <= x <= b, der Reihe nach."""
    g, n = _steigung(f), 6000
    rand = (b - a) / n * 0.37
    xs, aus = [a - rand + (b - a + 2 * rand) * i / n for i in range(n + 1)], []
    for p, q in zip(xs, xs[1:]):
        if g(p) * g(q) < 0 and (g(p) > 0) == (art == 'H'):
            z = _halb(g, p, q)
            if a - 1e-9 <= z <= b + 1e-9:
                aus.append((round(z, 11) + 0.0, round(f(z), 9) + 0.0))
    return aus


def periode(f):
    """Kleinste Periode, gesucht unter den Vielfachen von π/60 und von 1/20."""
    stellen = [0.137 + 0.713 * i for i in range(25)]
    for p in sorted([pi * i / 60 for i in range(1, 1500)] + [i / 20 for i in range(1, 1500)]):
        if all(abs(f(x + p) - f(x)) < 1e-6 * max(1, abs(f(x))) for x in stellen):
            return p


def wm(f):
    w = [f(i * pi / 720) for i in range(-9000, 9000)]
    return f'{round(min(w), 6)} <= x <= {round(max(w), 6)}'


def aus_ht(h, t_, n=1):
    """Welle durch den Hochpunkt h und den Tiefpunkt t_, dazwischen liegen n halbe Perioden (n ungerade)."""
    mitte, amp = (h[1] + t_[1]) / 2, (h[1] - t_[1]) / 2
    return lambda x: mitte + amp * cos(n * pi * (x - h[0]) / (t_[0] - h[0]))


def kleinste(f):
    for i in range(1, 721):
        if all(abs(f(i * pi / 180, x)) < 1e-9 for x in (0.31, 0.92, 1.7, 2.6, 4.4)):
            return i * pi / 180


def trifft_zu(test):
    ja = [n for n, f in (('Sinus', sin), ('Cosinus', cos), ('Tangens', tan)) if test(f)]
    return {1: 'nur ' + ja[0], 2: ' und '.join(ja), 3: 'alle drei'}[len(ja)]


def anzahl(f, von=-100, bis=100):
    n = len(alle(f, von, bis, 40000))
    return ['keine', 'eine', 'zwei', 'drei'][n] if n < 4 else 'unendlich viele' if n > 40 else str(n)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def pi_text(v):
    """Vielfaches von π als Text für die Achse, sonst None."""
    n = round(v / pi * 12)
    if not n or abs(v - n * pi / 12) > 2e-4 * abs(v):
        return None
    g = math.gcd(n, 12)
    z, m = abs(n) // g, 12 // g
    return ('−' if n < 0 else '') + ('' if z == 1 else str(z)) + 'π' + ('' if m == 1 else f'/{m}')


def trig(alt, fenster, kurven, punkte=(), je=2, text=(1, 1), einheit=(33, 26), **rest):
    """graph() mit einer x-Achse in Vielfachen von π: Gitter alle π/je, jede text[0]-te Linie beschriftet. Rechts bleibt Platz für den Achsennamen.
    Eine Zahl steht unter oder über der Achse und höchstens 0.2 Gitterweiten neben ihrer Linie. Trifft dort auch nur eine Zahl die Kurve, einen Punkt
    oder einen Namen, stehen alle Zahlen der x-Achse genau unter ihrer Linie am unteren Bildrand."""
    x0, x1, y0, y1 = fenster
    letzte = math.floor(x1 / (pi / je * text[0]) + 1e-9) * pi / je * text[0]
    x1 = max(x1, letzte + (3.5 * len(pi_text(letzte) or '') + 13) / einheit[0])
    svg = graph(alt, (x0, x1, y0, y1), kurven, punkte, schritt=(pi / je, 1), einheit=einheit, text=text, **rest)
    svg = re.sub(r'>(−?)([\d.]+)</text>', lambda m: f'>{pi_text(float(m[2]) * (-1 if m[1] else 1)) or m[1] + m[2]}</text>', svg)
    ecken = [[(float(a), float(b)) for a, b in re.findall(r'(-?[\d.]+) (-?[\d.]+)', d)] for d in re.findall(r'<path d="(M[^"]*)"[^>]*stroke-linejoin', svg)]
    voll = [(a + (c - a) * i / 8, b + (d - b) * i / 8) for z in ecken for (a, b), (c, d) in zip(z, z[1:]) if abs(c - a) < 20 for i in range(9)]
    voll += [(float(a) + 4 * cos(w), float(b) + 4 * sin(w)) for a, b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg) for w in range(12)]
    for a, b, n in re.findall(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*italic[^>]*>([^<]*)', svg):
        voll += [(float(a) + dx, float(b) - dy) for dx in range(-4 * len(n), 4 * len(n) + 1, 3) for dy in (0, 5, 10)]
    weite, rand = 0.2 * pi / je * einheit[0], 14 + (y1 - y0) * einheit[1]

    def platz(m, unten=False):
        x, y, ende, lang = float(m['x']), float(m['y']), 'text-anchor="end"' in m[0], 6.4 * len(m['zahl'])
        stoss = lambda links, grund, luft, tief=1: any(links - luft < a < links + lang + luft and grund - 10 < b < grund + tief for a, b in voll)
        if ende:
            orte = [(x, y, 'end', stoss(x - lang, y, 1)), (x - 4, y - 1, 'end', stoss(x - 4 - lang, y - 1, 1)), (x + 1, y - 4, 'end', stoss(x + 1 - lang, y - 4, 1)), (x + 10, y, 'start', stoss(x + 10, y, 1))]
        elif unten:
            orte = [(x, rand + 14, 'middle', False)]
        else:
            orte = [(x + d, y - h, 'middle', stoss(x + d - lang / 2, y - h, 2, 4)) for d in (0, -weite / 2, weite / 2, -weite, weite) for h in (0, 19)]
        frei = [o for o in orte if not o[3]]
        if not frei:
            if not ende:
                raise ValueError('kein Platz')
            return ''
        u, v, anker, _ = frei[0]
        return re.sub('text-anchor="[a-z]+"', f'text-anchor="{anker}"', m[0].replace(f'x="{m["x"]}" y="{m["y"]}"', f'x="{u:g}" y="{v:g}"'))
    muster = r'<text x="(?P<x>[\d.]+)" y="(?P<y>[\d.]+)"[^>]*>(?P<zahl>−?\d*(π(/\d+)?|\d))</text>'
    try:
        return re.sub(muster, platz, svg)
    except ValueError:
        return re.sub(muster, lambda m: platz(m, True), svg)


def einheitskreis(px, py):
    """Einheitskreis mit dem Punkt P(px | py), dem Winkel x₀ und den beiden Koordinaten als Strecken."""
    mx, my, m = 122, 128, 88
    x, y, w = mx + m * px, my - m * py, math.atan2(py, px) % (2 * pi)
    return figur(f'Einheitskreis im Koordinatensystem. Der Punkt P liegt im zweiten Quadranten, der Winkel x₀ geht von der positiven x-Achse bis zum Strahl durch P.', 266, 238,
                 strecke(mx - m - 24, my, mx + m + 34, my, SCHWARZ, 1.3, pfeil=True), strecke(mx, my + m + 18, mx, my - m - 34, SCHWARZ, 1.3, pfeil=True),
                 kreis(mx, my, m, GRAU, 1.6), strecke(x, y, x, my, GRAU, 1.4, '5 4'), strecke(x, y, mx, y, GRAU, 1.4, '5 4'), strecke(mx, my, x, y, BLAU, 2.4),
                 f'<path d="M{mx + 26} {my}A26 26 0 {int(w > pi)} 0 {mx + 26 * cos(w):.1f} {my - 26 * sin(w):.1f}" stroke="{ORANGE}" stroke-width="2" fill="none"/>',
                 name(mx + 36, my - 18, 'x', ORANGE, 16, index='0'), kreis(x, y, 4, ORANGE, 1.8, ORANGE),
                 name(x - 8, y - 9, 'P', ORANGE, 16),
                 schrift(mx + m + 8, my + 15, '1', SCHWARZ, 13), schrift(mx + 9, my - m - 4, '1', SCHWARZ, 13), name(mx + m + 32, my + 17, 'x'), name(mx + 13, my - m - 24, 'y'))


A8 = dict(A=lambda x: 2 * sin(x), B=lambda x: 2 * cos(x), C=lambda x: -2 * sin(x), D=lambda x: 2 * sin(x / 2), E=lambda x: 1 - cos(x), F=lambda x: 2 * sin(2 * x))
BILD5 = einheitskreis(-20 / 29, 21 / 29)
BILD8 = tafel([(f'Graph {k}', trig(alt, (-pi, 2 * pi + 0.3, -3, 3), [dict(f=A8[k], bis=2 * pi)], einheit=(20, 17), text=(2, 1))) for k, alt in (
    ('A', 'Welle zwischen −2 und 2, steigt im Ursprung, nächste Nullstelle π.'), ('B', 'Welle zwischen −2 und 2, Hochpunkt auf der y-Achse, Nullstelle π/2.'),
    ('C', 'Welle zwischen −2 und 2, fällt im Ursprung, nächste Nullstelle π.'), ('D', 'Welle zwischen −2 und 2, steigt im Ursprung, Hochpunkt bei π, nächste Nullstelle 2π.'),
    ('E', 'Welle zwischen 0 und 2, berührt die x-Achse im Ursprung und bei 2π, Hochpunkt bei π.'), ('F', 'Welle zwischen −2 und 2, steigt im Ursprung, nächste Nullstelle π/2.'))],
    spalten=3, breit=170)


def graph_zu(f, xs=(-2.9, -1.3, 0.4, 0.9, 2.2, 5.1)):
    passt = [k for k, g in A8.items() if all(abs(g(x) - f(x)) < 1e-9 for x in xs)]
    assert len(passt) == 1
    return 'Graph ' + passt[0]


SK_A = trig('Welle zwischen −3 und 1, Hochpunkte bei 0 und 2π, Tiefpunkte bei −π und π, gestrichelte Mittellinie y = −1.', (-pi, 2 * pi + 0.35, -4, 2),
            [dict(f=lambda x: 2 * cos(x) - 1, bis=2 * pi)], [(-pi, -3), (0, 1), (pi, -3), (2 * pi, 1)], waag=[-1], einheit=(25, 26))
SK_B = trig('Welle zwischen −1.5 und 1.5, fällt im Ursprung, Nullstellen alle π/2.', (-pi, pi + 0.35, -2, 2), [dict(f=lambda x: -1.5 * sin(2 * x), bis=pi)],
            [(k * pi / 2, 0) for k in range(-2, 3)], je=4, text=(2, 1), einheit=(38, 34))
SK_C = trig('Blau 2 sin x, orange 1 + cos(2x) von 0 bis 2π. Die Kurven schneiden sich zweimal, links und rechts von π/2.', (0, 2 * pi + 0.35, -3, 3),
            [dict(f=lambda x: 2 * sin(x), bis=2 * pi, name='f', bei=4.2, dx=-10, dy=17), dict(f=lambda x: 1 + cos(2 * x), bis=2 * pi, name='g', bei=3.75, dx=14, dy=-4)],
            [dict(x=z, y=2 * sin(z), farbe=GRUEN) for z in (asin((sqrt(5) - 1) / 2), pi - asin((sqrt(5) - 1) / 2))], einheit=(38, 26))
BILD13 = tafel([
    ('Graph A', trig('Welle mit Hochpunkt (π | 4) und Tiefpunkt (3π | −2).', (-pi, 4 * pi + 0.4, -3, 5), [dict(f=lambda x: 3 * sin(x / 2) + 1, bis=4 * pi)],
                     [(pi, 4), (3 * pi, -2)], je=1, einheit=(17, 21))),
    ('Graph B', trig('Welle mit Hochpunkt (0 | −0.5) und Tiefpunkt (π/3 | −3.5).', (-pi / 3, pi + 0.15, -4, 1), [dict(f=lambda x: 1.5 * cos(3 * x) - 2, bis=pi)],
                     [dict(x=0, y=-0.5, name='(0 | −0.5)', dx=44, dy=1), dict(x=pi / 3, y=-3.5, name='(π/3 | −3.5)', dx=48, dy=8)], je=3, einheit=(62, 32))),
    ('Graph C', trig('Welle mit Tiefpunkt (π/6 | −3) und Hochpunkt (7π/6 | 1).', (-pi / 2, 2 * pi + 0.25, -4, 2), [dict(f=lambda x: 2 * sin(x - 2 * pi / 3) - 1, bis=2 * pi)],
                     [(pi / 6, -3), (7 * pi / 6, 1)], je=6, text=(3, 1), einheit=(33, 28))),
    ('Graph D', graph_frei('Welle mit Hochpunkt (1 | 4) und Tiefpunkt (4 | −4).', (-2, 9, -5, 5), [lambda x: 4 * cos(pi / 3 * (x - 1))], [(1, 4), (4, -4)], einheit=(24, 17), text=(1, 2)))],
    spalten=2, breit=240)
SK_TAN = trig('Zwei steigende Äste zwischen gestrichelten Polgeraden bei −π/2, π/2 und 3π/2, Nullstellen π/4 und 5π/4.', (-pi / 2, 3 * pi / 2 + 0.2, -5, 4),
              [dict(f=lambda x: tan(x) - 1, von=-pi / 2 + 1e-3, bis=pi / 2 - 1e-3, farbe='#1a4f8a'), dict(f=lambda x: tan(x) - 1, von=pi / 2 + 1e-3, bis=3 * pi / 2 - 1e-3, farbe='#1a4f8a')],
              [(pi / 4, 0), (5 * pi / 4, 0), (0, -1), (pi, -1)], je=4, text=(2, 1), senk=[-pi / 2, pi / 2, 3 * pi / 2], einheit=(39, 22))
BILD16 = tafel([
    ('Graph A', trig('Steigende Äste zwischen Polgeraden bei −π/2, π/2 und 3π/2, Punkte (0 | 1) und (π/4 | 3).', (-pi / 2, 3 * pi / 2 + 0.2, -4, 6),
                     [dict(f=lambda x: 2 * tan(x) + 1, von=-pi / 2 + 1e-3, bis=pi / 2 - 1e-3, farbe='#1a4f8a'), dict(f=lambda x: 2 * tan(x) + 1, von=pi / 2 + 1e-3, bis=3 * pi / 2 - 1e-3, farbe='#1a4f8a')],
                     [(0, 1), (pi / 4, 3)], je=4, text=(2, 1), senk=[-pi / 2, pi / 2, 3 * pi / 2], einheit=(38, 18))),
    ('Graph B', trig('Fallender Ast durch den Ursprung zwischen Polgeraden bei −π und π, Punkt (π/2 | −2).', (-pi, pi + 0.3, -5, 5),
                     [dict(f=lambda x: -2 * tan(x / 2), von=-pi + 1e-3, bis=pi - 1e-3)], [(0, 0), (pi / 2, -2)], senk=[-pi, pi], einheit=(38, 18)))], spalten=2, breit=240)
TURM = lambda x: 6 * sin(pi / 4 * (x - 1))
BILD_TURM = graph_frei('Welle ab t = 0 unter der t-Achse, steigt bei t = 1 durch null, Hochpunkt (3 | 6), fällt bei t = 5 durch null, Tiefpunkt (7 | −6), nächster Hochpunkt (11 | 6).',
                      (0, 13, -8, 8), [dict(f=TURM)], schritt=(1, 2), text=(2, 1), einheit=(20, 11), achsen=('t', 's'))
RAD_H = lambda x: 2.1 - 2.6 * cos(pi / 9 * x)
BILD_RAD = graph_frei('Welle zwischen −0.5 und 4.7 mit der Periode 18 Sekunden. Um t = 0 und t = 18 liegt sie kurz unter der t-Achse.', (0, 24, -1, 5),
                      [dict(f=RAD_H)], [(1.8064, 0), (16.1936, 0), (19.8064, 0)], schritt=(2, 1), text=(3, 1), einheit=(10.5, 26), achsen=('t', 'h'))
L25A = trig('Cosinuskurve und nach oben offene Normalparabel. Sie schneiden sich zweimal, gleich weit links und rechts der y-Achse.', (-pi, pi + 0.3, -2, 3),
            [dict(f=cos, bis=pi), dict(f=lambda x: x * x)], [dict(x=z, y=z * z, farbe=GRUEN) for z in (-0.824132, 0.824132)], einheit=(36, 24))
L25B = trig('Sinuskurve und Gerade y = x/4. Sie schneiden sich im Ursprung und je einmal links und rechts davon.', (-3 * pi / 2 - 0.35, 3 * pi / 2, -2, 2),
            [dict(f=sin, von=-3 * pi / 2, bis=3 * pi / 2), dict(f=lambda x: x / 4, von=-3 * pi / 2, bis=3 * pi / 2)], [dict(x=z, y=z / 4, farbe=GRUEN) for z in (-2.4746, 0, 2.4746)], einheit=(24, 28))
AST = [(-pi / 2, pi / 2), (pi / 2, 3 * pi / 2), (3 * pi / 2, 2 * pi)]
L25D = trig('Drei Äste der Tangenskurve mit Polgeraden und die fallende Gerade y = 3 − x. Sie schneidet jeden Ast einmal.', (-pi / 2, 2 * pi, -4, 5),
            [*[dict(f=tan, von=a + 1e-3, bis=b - 1e-3, farbe=BLAU) for a, b in AST], dict(f=lambda x: 3 - x, bis=2 * pi, farbe=ORANGE)],
            [dict(x=z, y=3 - z, farbe=GRUEN) for a, b in AST for z in [_halb(lambda x: tan(x) - 3 + x, a + 1e-6, b - 1e-6)]], senk=[-pi / 2, pi / 2, 3 * pi / 2], einheit=(29, 18))
BILD_V4 = trig('Welle mit Hochpunkt (π/3 | 3) und Tiefpunkt (5π/6 | −1).', (-pi / 2, 3 * pi / 2 + 0.2, -2, 4), [dict(f=lambda x: 2 * cos(2 * (x - pi / 3)) + 1, bis=3 * pi / 2)],
               [dict(x=pi / 3, y=3, name='(π/3 | 3)', dx=0, dy=-10), dict(x=5 * pi / 6, y=-1, name='(5π/6 | −1)', dx=0, dy=20)], je=6, text=(3, 1), einheit=(41, 28))
BILD_Z3 = trig('Sinuskurve und Gerade y = x/10 von −4π bis 4π. Sieben gemeinsame Punkte: der Ursprung und je drei auf jeder Seite.', (-4 * pi, 4 * pi, -2, 2),
               [dict(f=sin, bis=4 * pi), dict(f=lambda x: x / 10, bis=4 * pi)],
               [dict(x=z, y=z / 10, farbe=GRUEN) for z in (-8.4232, -7.0682, -2.8523, 0, 2.8523, 7.0682, 8.4232)], je=1, text=(2, 1), einheit=(10.2, 32))


AUFGABEN = [

 # ══ Kern: die drei Grundkurven ════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1', lang=True,
  auftrag=r'Richtig oder falsch? Begründe. Winkel ohne Gradzeichen sind im Bogenmass angegeben.', teile=[
  t(r'Zwischen \(x = 2\) und \(x = 4\) fällt der Graph der Sinusfunktion.', 'Richtig',
    r'Der Hochpunkt liegt bei \(\frac{\pi}{2} \approx 1.57\), der nächste Tiefpunkt bei \(\frac{3\pi}{2} \approx 4.71\). Dazwischen fällt der Graph, und \(2\) und \(4\) liegen beide in diesem Bereich.',
    'all(sin(2 + k/500) > sin(2 + (k + 1)/500) for k in range(1000))'),
  t(r'\(\sin 1\) und \(\sin 1^\circ\) haben denselben Wert.', 'Falsch',
    r'Der Winkel \(1\) im Bogenmass misst \(\frac{180^{\circ}}{\pi} \approx 57^\circ\). Darum ist \(\sin 1 \approx 0.84\), aber \(\sin 1^\circ \approx 0.02\).', 'gleich(sin(1), sind(1))'),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Werte ohne Rechner', rechner=False, lernen='p5',
  auftrag='Bestimme den exakten Wert.', teile=[
  t(r'\(\sin 330^\circ\)', r'\(-\frac{1}{2}\)', r'Bis zum vollen Umlauf fehlen \(30^\circ\). Der Punkt liegt gleich weit unter der \(x\)-Achse wie der zu \(30^\circ\) darüber:\[ \sin 330^\circ = -\sin 30^\circ = -\frac{1}{2} \]', 'sind(330)'),
  t(r'\(\tan 210^\circ\)', r'\(\frac{\sqrt{3}}{3}\)', r'Der Tangens wiederholt sich nach \(180^\circ\):\[ \tan 210^\circ = \tan 30^\circ = \frac{1}{\sqrt{3}} = \frac{\sqrt{3}}{3} \]', 'tand(210)'),
  t(r'\(\cos\left(\frac{5\pi}{4}\right)\)', r'\(-\frac{\sqrt{2}}{2}\)', r'\(\frac{5\pi}{4} = \pi + \frac{\pi}{4}\). Eine halbe Umdrehung kehrt das Vorzeichen um:\[ \cos\left(\pi + \frac{\pi}{4}\right) = -\cos\left(\frac{\pi}{4}\right) = -\frac{\sqrt{2}}{2} \]', 'cos(5*pi/4)'),
  t(r'\(\cos\left(-\frac{11\pi}{6}\right)\)', r'\(\frac{\sqrt{3}}{2}\)', r'Eine volle Umdrehung \(2\pi\) dazuzählen ändert den Wert nicht:\[ \cos\left(-\frac{11\pi}{6} + 2\pi\right) = \cos\left(\frac{\pi}{6}\right) = \frac{\sqrt{3}}{2} \]', 'cos(-11*pi/6)'),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Zuordnen: Welche Funktion?', rechner=False, lernen='p4', lang=True,
  auftrag=r'Auf welche der drei Funktionen \(y = \sin x\), \(y = \cos x\), \(y = \tan x\) trifft die Eigenschaft zu?',
  auswahl=['nur Sinus', 'nur Cosinus', 'nur Tangens', 'Sinus und Cosinus', 'Sinus und Tangens', 'alle drei'], teile=[
  t(r'Der Graph ist achsensymmetrisch zur \(y\)-Achse.', 'nur Cosinus', r'\(\cos(-x) = \cos x\). Sinus und Tangens wechseln bei \(-x\) das Vorzeichen, ihre Graphen sind punktsymmetrisch zum Ursprung.', 'trifft_zu(lambda f: all(abs(f(-z) - f(z)) < 1e-9 for z in (0.3, 1.1, 2.5)))'),
  t('Der Graph geht durch den Ursprung.', 'Sinus und Tangens', r'\(\sin 0 = 0\) und \(\tan 0 = 0\), aber \(\cos 0 = 1\).', 'trifft_zu(lambda f: abs(f(0)) < 1e-9)'),
  t('Jede reelle Zahl kommt als Funktionswert vor.', 'nur Tangens', r'Sinus und Cosinus bleiben zwischen \(-1\) und \(1\). Der Tangens wächst vor jedem Pol über alle Grenzen und kommt danach von unten zurück.', 'trifft_zu(lambda f: max(f(z/1000) for z in range(1570)) > 500)'),
  t('Der Graph hat senkrechte Symmetrieachsen.', 'Sinus und Cosinus', r'Achsen sind die Senkrechten durch die Hoch- und Tiefpunkte. Der Tangens hat keine solchen Punkte, er steigt auf jedem Ast. Sein Graph ist nur punktsymmetrisch.', 'trifft_zu(lambda f: any(all(abs(f(k*pi/12 + z) - f(k*pi/12 - z)) < 1e-9 for z in (0.31, 0.72, 1.13)) for k in range(24)))'),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Besondere Stellen', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='Gib exakt an, was gesucht ist.', teile=[
  t(r'Alle Tiefpunkte des Graphen von \(y = \cos x\) mit \(-3\pi \leq x \leq 2\pi\).', r'\(T_1(-3\pi \mid -1)\), \(T_2(-\pi \mid -1)\), \(T_3(\pi \mid -1)\)', r'Der Cosinus hat bei \(x = \pi\) einen Tiefpunkt. Die anderen liegen im Abstand \(2\pi\): \(\pi - 2\pi = -\pi\) und \(\pi - 4\pi = -3\pi\). Der nächste nach rechts wäre bei \(3\pi\), ausserhalb des Bereichs.',
    'tuple(punkt(*p) for p in extrem(cos, -3*pi, 2*pi, "T"))', y='cos(x)', x=['pi']),
  t(r'Alle Symmetrieachsen des Graphen von \(y = \sin x\) und alle Symmetriezentren des Graphen von \(y = \tan x\), allgemein mit \(k \in \mathbb{Z}\).', r'Achsen \(x = \frac{\pi}{2} + k\pi\), Zentren \(S\left(k \cdot \frac{\pi}{2} \mid 0\right)\)',
    r'Beim Sinus gehen die Achsen durch die Hoch- und Tiefpunkte: \(\frac{\pi}{2}\) und dann alle \(\pi\).<br>Der Tangens ist punktsymmetrisch zu seinen Nullstellen (Abstand \(\pi\)), aber auch zu den Punkten auf der \(x\)-Achse, durch die seine Polgeraden gehen. Zusammen liegt alle \(\frac{\pi}{2}\) ein Zentrum.',
    '(pi/2 + k*pi, punkt(k*pi/2, 0), all(gleich(sin(pi/2 + n*pi + 0.4), sin(pi/2 + n*pi - 0.4)) and gleich(tan(n*pi/2 + 0.4), -tan(n*pi/2 - 0.4)) for n in range(-5, 6)))', werte=dict(x=['pi/2 + k*pi', 'x'], y=['sin(x)', 'tan(x)'])),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Ein Punkt verrät viel', rechner=False, lernen='p1', lang=True, bild=BILD5,
  auftrag=r'Der Punkt \(P\left(-\frac{20}{29} \mid \frac{21}{29}\right)\) auf dem Einheitskreis gehört zum Winkel \(x_0\).', teile=[
  t(r'Gib \(\sin x_0\), \(\cos x_0\) und \(\tan x_0\) an.', r'\(\frac{21}{29}\), \(-\frac{20}{29}\) und \(-\frac{21}{20}\)', r'Der Sinus ist die Höhe von \(P\), der Cosinus die waagrechte Koordinate. Der Tangens ist ihr Quotient:\[ \tan x_0 = \frac{21}{29} : \left(-\frac{20}{29}\right) = -\frac{21}{20} \]', '(21/29, -20/29, -21/20)', terme=False, werte=dict(x_0='pi - asin(21/29)', P='punkt(-20/29, 21/29)')),
  t(r'Bestimme \(\cos(x_0 + 7\pi)\) und \(\sin\left(x_0 + \frac{\pi}{2}\right)\).', r'\(\frac{20}{29}\) und \(-\frac{20}{29}\)', r'\(7\pi\) sind drei volle Umdrehungen und eine halbe. Die halbe führt auf den gegenüberliegenden Punkt:\[ \cos(x_0 + 7\pi) = -\cos x_0 = \frac{20}{29} \]Die um \(\frac{\pi}{2}\) nach links verschobene Sinuskurve ist die Cosinuskurve:\[ \sin\left(x_0 + \frac{\pi}{2}\right) = \cos x_0 = -\frac{20}{29} \]', '(cos(pi - asin(21/29) + 7*pi), sin(pi - asin(21/29) + pi/2))', werte=dict(x_0='pi - asin(21/29)')),
  t(r'Steigt oder fällt die Sinuskurve an der Stelle \(x_0\)?', 'Sie fällt', r'Wächst der Winkel, so dreht \(P\) nach links weiter und sinkt. Die Höhe von \(P\) ist der Funktionswert, also fällt die Kurve.', '"Sie fällt" if sin(pi - asin(21/29) + 0.01) < 21/29 else "Sie steigt"', werte=dict(x_0='pi - asin(21/29)')),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Zuordnen: gleichwertige Terme', rechner=False, lernen='p2',
  auftrag=r'Welcher Term ist für alle erlaubten \(x\) gleich? Zwei Terme bleiben übrig.', auswahl=[r'\(\sin x\)', r'\(-\sin x\)', r'\(\cos x\)', r'\(-\cos x\)', r'\(\tan x\)', r'\(-\tan x\)'], teile=[
  t(r'\(\sin(90^\circ - x)\)', r'\(\cos x\)', r'Zu \(90^\circ - x\) gehört der Punkt, der an der Winkelhalbierenden gespiegelt ist. Dabei tauschen Höhe und waagrechte Koordinate. Kontrolle mit \(x = 0^\circ\): Beide Werte sind \(1\).', 'sin(pi/2 - x)', x=[0]),
  t(r'\(\cos(x - 450^\circ)\)', r'\(\sin x\)', r'\(450^\circ\) sind eine volle Umdrehung und \(90^\circ\), es bleibt \(\cos(x - 90^\circ)\). Die Cosinuskurve, um \(90^\circ\) nach rechts verschoben, ist die Sinuskurve. Kontrolle mit \(x = 90^\circ\): \(\cos 0^\circ = 1 = \sin 90^\circ\).', 'cos(x - 5*pi/2)', x=['pi/2']),
  t(r'\(\cos(x - 180^\circ)\)', r'\(-\cos x\)', r'Eine halbe Umdrehung zurück führt auf den gegenüberliegenden Punkt. Beide Koordinaten wechseln das Vorzeichen.', 'cos(x - pi)'),
  t(r'\(\tan(540^\circ - x)\)', r'\(-\tan x\)', r'\(540^\circ\) sind drei Perioden des Tangens und fallen weg. Es bleibt \(\tan(-x) = -\tan x\).', 'tan(3*pi - x)'),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Zusammenfassen', rechner=False, lernen='p6',
  auftrag='Vereinfache so weit wie möglich.', teile=[
  t(r'\(\sin(x + 2\pi) - \sin(x - \pi)\)', r'\(2\sin x\)', r'\(\sin(x + 2\pi) = \sin x\) und \(\sin(x - \pi) = -\sin x\). Achtung beim doppelten Minus:\[ \sin x - (-\sin x) = 2\sin x \]', 'sin(x + 2*pi) - sin(x - pi)'),
  t(r'\(\displaystyle\frac{\sin(\pi - x)}{\sin\left(x + \frac{\pi}{2}\right)}\)', r'\(\tan x\)', r'Oben steht \(\sin(\pi - x) = \sin x\), unten \(\sin\left(x + \frac{\pi}{2}\right) = \cos x\).<br>Zusammen: \(\dfrac{\sin x}{\cos x} = \tan x\)<br>Das gilt überall, wo \(\cos x \neq 0\) ist.', 'sin(pi - x)/sin(x + pi/2)'),
 ]),

 # ══ Kern: Amplitude, Periode, Verschiebung ════════════════════════════════════════════════════════
 dict(id='k8', kompetenz=K, stufe='kern', titel='Zuordnen: Welcher Graph?', rechner=False, lernen='p9', bild=BILD8,
  auftrag='Welcher Graph gehört zur Gleichung? Zwei Graphen bleiben übrig.', auswahl=[f'Graph {k}' for k in A8], teile=[
  t(r'\(y = 1 - \cos x\)', 'Graph E', r'Bei \(x = 0\) ist \(y = 1 - 1 = 0\), bei \(x = \pi\) ist \(y = 1 + 1 = 2\). Der Graph liegt nie unter der \(x\)-Achse.', 'graph_zu(lambda x: 1 - cos(x))', y=['1 - cos(x)', '0', '2'], x=[0, 'pi']),
  t(r'\(y = 2\sin\left(\frac{x}{2}\right)\)', 'Graph D', r'Der Faktor \(\frac{1}{2}\) im Argument macht die Periode doppelt so lang, sie ist \(4\pi\). Der Hochpunkt liegt erst bei \(x = \pi\).', 'graph_zu(lambda x: 2*sin(x/2))', y='2*sin(x/2)', x=['pi']),
  t(r'\(y = 2\sin\left(x + \frac{\pi}{2}\right)\)', 'Graph B', r'Der Graph von \(2\sin x\) ist um \(\frac{\pi}{2}\) nach links verschoben. Das ist \(2\cos x\). Kontrolle bei \(x = 0\): \(2\sin\left(\frac{\pi}{2}\right) = 2\)', 'graph_zu(lambda x: 2*sin(x + pi/2))', y='2*cos(x)', x=[0]),
  t(r'\(y = 2\cos\left(x + \frac{\pi}{2}\right)\)', 'Graph C', r'Der Graph von \(2\cos x\) ist um \(\frac{\pi}{2}\) nach links verschoben. Der Hochpunkt liegt jetzt bei \(-\frac{\pi}{2}\), im Ursprung fällt der Graph. Graph A hat den Hochpunkt bei \(+\frac{\pi}{2}\), er gehört zu \(2\cos\left(x - \frac{\pi}{2}\right)\).', 'graph_zu(lambda x: 2*cos(x + pi/2))', y='2*cos(x + pi/2)'),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='An der Gleichung ablesen', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Gib Amplitude, Periode und die dritte verlangte Angabe an.', teile=[
  t(r'\(y = 5\cos(3x) + 2\), Wertemenge \(W\)', r'Amplitude \(5\), Periode \(\frac{2\pi}{3}\), \(W = [-3; 7]\)', r'Der Faktor vor dem Cosinus ist die Amplitude. Periode: \(\frac{2\pi}{b}\) mit \(b = 3\). Der Graph schwingt um die Mittellinie \(y = 2\), also von \(2 - 5 = -3\) bis \(2 + 5 = 7\).', '(5, periode(lambda x: 5*cos(3*x) + 2), bereich(wm(lambda x: 5*cos(3*x) + 2)))', werte=dict(b='3', y=['5*cos(3*x) + 2', '2']), x=[]),
  t(r'\(y = 6 - 2\sin\left(\frac{x}{4}\right)\), Wertemenge \(W\)', r'Amplitude \(2\), Periode \(8\pi\), \(W = [4; 8]\)', r'Die Amplitude ist nie negativ: \(|-2| = 2\). Periode: \(b = \frac{1}{4}\), also\[ p = \frac{2\pi}{\frac{1}{4}} = 8\pi \]Mittellinie ist \(y = 6\), der Graph geht von \(6 - 2 = 4\) bis \(6 + 2 = 8\).', '(2, periode(lambda x: 6 - 2*sin(x/4)), bereich(wm(lambda x: 6 - 2*sin(x/4))))', werte=dict(b='1/4', y=['6 - 2*sin(x/4)', '6'], p='8*pi'), x=[]),
  t(r'\(y = 4\sin\left(\pi x + \frac{\pi}{6}\right)\), Startpunkt \(x_0\) (die Stelle, an der die Welle zu \(\sin 0\) gehört)', r'Amplitude \(4\), Periode \(2\), \(x_0 = -\frac{1}{6}\)', r'Periode mit \(b = \pi\): \(p = \frac{2\pi}{\pi} = 2\).<br>Startpunkt: Das Argument ist null.\[ \pi x_0 + \frac{\pi}{6} = 0 \]\[ x_0 = -\frac{1}{6} \]Die Welle ist um \(\frac{1}{6}\) nach links verschoben, nicht um \(\frac{\pi}{6}\).', '(4, periode(lambda x: 4*sin(pi*x + pi/6)), max(z for z in alle(lambda x: 4*sin(pi*x + pi/6), -2, 0)))', werte=dict(b='pi', p='2', x_0='-1/6', y='4*sin(pi*x + pi/6)'), x=[]),
  t(r'\(y = 8\sin\left(\frac{x}{2} - \frac{\pi}{3}\right)\), Schnittpunkt \(S_y\) mit der \(y\)-Achse', r'Amplitude \(8\), Periode \(4\pi\), \(S_y(0 \mid -4\sqrt{3})\)', r'Periode mit \(b = \frac{1}{2}\): \(p = \frac{2\pi}{\frac{1}{2}} = 4\pi\).<br>\(x = 0\) einsetzen:\[ 8\sin\left(-\frac{\pi}{3}\right) = -8 \cdot \frac{\sqrt{3}}{2} = -4\sqrt{3} \]', '(8, periode(lambda x: 8*sin(x/2 - pi/3)), punkt(0, 8*sin(-pi/3)))', werte=dict(b='1/2', p='4*pi'), y='8*sin(x/2 - pi/3)', x=[0]),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='Eins nach dem andern', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Der Graph von \(y = \sin x\) wird in der angegebenen Reihenfolge verändert. Gib die Gleichung des neuen Graphen an.', teile=[
  t(r'Zuerst an der \(x\)-Achse spiegeln, dann in \(y\)-Richtung mit dem Faktor \(4\) strecken, dann um \(3\) nach unten schieben.', r'\(y = -4\sin x - 3\)', r'Spiegeln: \(-\sin x\). Strecken: jeden Wert mal \(4\), das gibt \(-4\sin x\). Schieben: \(-4\sin x - 3\).', '4*(-sin(x)) - 3', y='-4*sin(x) - 3'),
  t(r'Zuerst in \(x\)-Richtung mit dem Faktor \(\frac{1}{3}\) stauchen, dann um \(\frac{\pi}{6}\) nach rechts schieben.', r'\(y = \sin\left(3x - \frac{\pi}{2}\right)\)', r'Stauchen: \(x\) wird durch \(3x\) ersetzt, das gibt \(\sin(3x)\).<br>Nach rechts schieben: \(x\) wird durch \(x - \frac{\pi}{6}\) ersetzt.\[ \sin\left(3\left(x - \frac{\pi}{6}\right)\right) = \sin\left(3x - \frac{\pi}{2}\right) \]Gleichwertig ist \(y = -\cos(3x)\).', '(lambda g: g(x - pi/6))(lambda z: sin(3*z))', y='sin(3*x - pi/2)'),
  t(r'Zuerst um \(\frac{\pi}{6}\) nach rechts schieben, dann in \(x\)-Richtung mit dem Faktor \(\frac{1}{3}\) stauchen.', r'\(y = \sin\left(3x - \frac{\pi}{6}\right)\)', r'Schieben: \(\sin\left(x - \frac{\pi}{6}\right)\).<br>Stauchen: Nur \(x\) wird durch \(3x\) ersetzt.\[ \sin\left(3x - \frac{\pi}{6}\right) \]Das ist nicht derselbe Graph wie in b). Beim Stauchen schrumpft auch die Verschiebung, sie beträgt nur noch \(\frac{\pi}{18}\).', '(lambda g: g(3*x))(lambda z: sin(z - pi/6))', y='sin(3*x - pi/6)'),
  t(r'Zuerst in \(x\)-Richtung mit dem Faktor \(\frac{1}{2}\) stauchen, dann so wenig wie möglich nach links schieben, bis ein Hochpunkt auf der \(y\)-Achse liegt. Gib auch die Verschiebung an.', r'\(y = \cos(2x)\), um \(\frac{\pi}{4}\) nach links', r'Stauchen gibt \(\sin(2x)\). Die Periode ist \(\pi\), der erste Hochpunkt rechts der \(y\)-Achse liegt nach einer Viertelperiode, also bei \(\frac{\pi}{4}\). So weit wird geschoben:\[ \sin\left(2\left(x + \frac{\pi}{4}\right)\right) = \sin\left(2x + \frac{\pi}{2}\right) = \cos(2x) \]', '(sin(2*(x + extrem(lambda z: sin(2*z), 0, pi, "H")[0][0])), kleinste(lambda s, x: sin(2*(x + s)) - cos(2*x)))', y='cos(2*x)'),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Von der Grundkurve zum Graphen', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Beschreibe, wie der Graph aus \(y = \sin x\) oder \(y = \cos x\) entsteht. An welcher Stelle \(x \gt 0\) ist der Funktionswert zum ersten Mal am grössten, an welcher zum ersten Mal am kleinsten?', teile=[
  t(r'\(y = 3\sin\left(\frac{x}{2} - \frac{\pi}{4}\right)\)', r'In \(x\)-Richtung mit Faktor \(2\) und in \(y\)-Richtung mit Faktor \(3\) strecken, dann um \(\frac{\pi}{2}\) nach rechts. Am grössten bei \(x = \frac{3\pi}{2}\), am kleinsten bei \(x = \frac{7\pi}{2}\)',
    r'Zuerst den Faktor bei \(x\) ausklammern:\[ y = 3\sin\left(\frac{1}{2}\left(x - \frac{\pi}{2}\right)\right) \]Jetzt liest du die Schritte ab: Faktor \(1 : \frac{1}{2} = 2\) in \(x\)-Richtung, Faktor \(3\) in \(y\)-Richtung, Verschiebung \(\frac{\pi}{2}\).<br>Auch richtig: zuerst um \(\frac{\pi}{4}\) nach rechts, dann in \(x\)-Richtung mit Faktor \(2\) strecken.<br>Der Sinus ist am grössten, wenn sein Argument \(\frac{\pi}{2}\) ist:\[ \frac{x}{2} - \frac{\pi}{4} = \frac{\pi}{2} \]\[ x = \frac{3\pi}{2} \]Der kleinste Wert folgt eine halbe Periode später, die Periode ist \(4\pi\): \(\frac{3\pi}{2} + 2\pi = \frac{7\pi}{2}\).',
    '(None, 1/(1/2), None, 3, (pi/4)/(1/2), extrem(lambda x: 3*sin(x/2 - pi/4), 0, 4*pi, "H")[0][0], extrem(lambda x: 3*sin(x/2 - pi/4), 0, 4*pi, "T")[0][0])', y='3*sin(x/2 - pi/4)', x=['3*pi/2', '7*pi/2']),
  t(r'\(y = \cos\left(2x + \frac{\pi}{3}\right) - 2\)', r'In \(x\)-Richtung mit Faktor \(\frac{1}{2}\) stauchen, dann um \(\frac{\pi}{6}\) nach links und um \(2\) nach unten. Am grössten bei \(x = \frac{5\pi}{6}\), am kleinsten bei \(x = \frac{\pi}{3}\)',
    r'Ausklammern:\[ y = \cos\left(2\left(x + \frac{\pi}{6}\right)\right) - 2 \]Auch richtig: zuerst um \(\frac{\pi}{3}\) nach links, dann in \(x\)-Richtung mit Faktor \(\frac{1}{2}\) stauchen.<br>Der Cosinus ist am grössten beim Argument \(0\), \(2\pi\), … Zum Argument \(0\) gehört \(x = -\frac{\pi}{6}\), das ist nicht positiv. Also das nächste:\[ 2x + \frac{\pi}{3} = 2\pi \]\[ x = \frac{5\pi}{6} \]Am kleinsten ist der Cosinus beim Argument \(\pi\):\[ 2x + \frac{\pi}{3} = \pi \]\[ x = \frac{\pi}{3} \]',
    '(None, 1/2, (pi/3)/2, 2, extrem(lambda x: cos(2*x + pi/3) - 2, 0, 2*pi, "H")[0][0], extrem(lambda x: cos(2*x + pi/3) - 2, 0, 2*pi, "T")[0][0])', y='cos(2*x + pi/3) - 2', x=['-pi/6', '5*pi/6', 'pi/3']),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Skizzieren', rechner=False, lernen='p10', lang=True, terme=False, karo=75,
  auftrag=r'Skizziere von Hand und beschrifte die \(x\)-Achse mit Vielfachen von \(\pi\).', teile=[
  t(r'\(y = 2\cos x - 1\) für \(-\pi \leq x \leq 2\pi\). Gib alle Hoch- und Tiefpunkte an.', r'Hochpunkte \(H_1(0 \mid 1)\), \(H_2(2\pi \mid 1)\), Tiefpunkte \(T_1(-\pi \mid -3)\), \(T_2(\pi \mid -3)\)' + SK_A,
    r'Zuerst die Mittellinie \(y = -1\) zeichnen. Die Amplitude ist \(2\), der Graph geht also von \(-1 - 2 = -3\) bis \(-1 + 2 = 1\). Er beginnt wie der Cosinus bei \(x = 0\) oben, die Periode bleibt \(2\pi\).',
    '(*[punkt(*p) for p in extrem(lambda x: 2*cos(x) - 1, -pi, 2*pi, "H")], *[punkt(*p) for p in extrem(lambda x: 2*cos(x) - 1, -pi, 2*pi, "T")])', werte=dict(y=['2*cos(x) - 1', '-1'], x=['0', 'x']), platz=0),
  t(r'\(y = -1.5\sin(2x)\) für \(-\pi \leq x \leq \pi\). Gib alle Nullstellen an.', r'\(-\pi\), \(-\frac{\pi}{2}\), \(0\), \(\frac{\pi}{2}\), \(\pi\)' + SK_B,
    r'Die Periode ist \(\frac{2\pi}{2} = \pi\). In jeder Periode gibt es zwei Nullstellen, ihr Abstand ist \(\frac{\pi}{2}\). Das Minus spiegelt an der \(x\)-Achse: Im Ursprung fällt der Graph. Die Hochpunkte liegen auf der Höhe \(1.5\), zum Beispiel bei \(-\frac{\pi}{4}\).', 'tuple(alle(lambda x: -1.5*sin(2*x), -pi, pi))', y='-1.5*sin(2*x)', x=[1], platz=0),
  t(r'\(f(x) = 2\sin x\) und \(g(x) = 1 + \cos(2x)\) für \(0 \leq x \leq 2\pi\) im selben Koordinatensystem. Wie viele Schnittpunkte haben die Graphen?', r'\(2\) Schnittpunkte' + SK_C,
    r'\(f\) hat die Amplitude \(2\) und die Periode \(2\pi\). Der Graph von \(g\) hat die Amplitude \(1\), die Mittellinie \(y = 1\) und die Periode \(\pi\), er liegt also zwischen \(0\) und \(2\).<br>Rechts von \(\pi\) ist \(f\) negativ und \(g\) nicht, dort gibt es keinen Schnittpunkt. Links davon ist \(f(0) = 0\) kleiner als \(g(0) = 2\), \(f\left(\frac{\pi}{2}\right) = 2\) grösser als \(g\left(\frac{\pi}{2}\right) = 0\) und \(f(\pi) = 0\) wieder kleiner als \(g(\pi) = 2\). Zwischen \(0\) und \(\frac{\pi}{2}\) steigt \(f\) und \(g\) fällt, zwischen \(\frac{\pi}{2}\) und \(\pi\) ist es umgekehrt. In jedem dieser Abschnitte kreuzen sich die Graphen darum genau einmal.' + SK_C,
    'len(alle(lambda x: 2*sin(x) - 1 - cos(2*x), 0, 2*pi))', werte=dict(f='lambda x: 2*sin(x)', g='lambda x: 1 + cos(2*x)', y='1', x='1'), platz=0),
 ]),

 dict(id='k13', kompetenz=K, stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p11', lang=True, terme=False, bild=BILD13,
  auftrag=r'Bestimme die Gleichung in der angegebenen Form mit \(a \gt 0\) und \(b \gt 0\). Markiert sind Hoch- und Tiefpunkte auf dem Gitter oder mit ihren Koordinaten.', teile=[
  t(r'Graph A: \(y = a\sin(bx) + v\)', r'\(y = 3\sin\left(\frac{x}{2}\right) + 1\)', r'Hochpunkt \(H(\pi \mid 4)\), Tiefpunkt \(T(3\pi \mid -2)\).<br>Mittellinie: \(v = \frac{4 + (-2)}{2} = 1\). Amplitude: \(a = 4 - 1 = 3\).<br>Von \(H\) bis \(T\) ist es eine halbe Periode, \(3\pi - \pi = 2\pi\). Also \(p = 4\pi\) und \(b = \frac{2\pi}{4\pi} = \frac{1}{2}\).', 'aus_ht((pi, 4), (3*pi, -2))(x)', y='3*sin(x/2) + 1', werte=dict(v='1', a='3', b='1/2', p='4*pi', H='punkt(pi, 4)', T='punkt(3*pi, -2)')),
  t(r'Graph B: \(y = a\cos(bx) + v\)', r'\(y = 1.5\cos(3x) - 2\)', r'Mittellinie: \(v = \frac{-0.5 + (-3.5)}{2} = -2\). Amplitude: \(a = -0.5 - (-2) = 1.5\).<br>Die halbe Periode ist \(\frac{\pi}{3}\), also \(p = \frac{2\pi}{3}\) und \(b = 3\).', 'aus_ht((0, -0.5), (pi/3, -3.5))(x)', y='1.5*cos(3*x) - 2', werte=dict(v='-2', a='1.5', b='3', p='2*pi/3')),
  t(r'Graph C: \(y = a\sin(x - u) + v\) mit möglichst kleinem \(u \gt 0\)', r'\(y = 2\sin\left(x - \frac{2\pi}{3}\right) - 1\)', r'Das Gitter hat die Weite \(\frac{\pi}{6}\). Abgelesen: Tiefpunkt \(T\left(\frac{\pi}{6} \mid -3\right)\), Hochpunkt \(H\left(\frac{7\pi}{6} \mid 1\right)\).<br>\(v = \frac{1 + (-3)}{2} = -1\) und \(a = 1 - (-1) = 2\).<br>\(u\) ist die Stelle, an der der Graph steigend durch die Mittellinie geht. Sie liegt in der Mitte zwischen \(T\) und \(H\):\[ u = \frac{1}{2}\left(\frac{\pi}{6} + \frac{7\pi}{6}\right) = \frac{2\pi}{3} \]',
    'aus_ht((7*pi/6, 1), (pi/6, -3))(x)', y='2*sin(x - 2*pi/3) - 1', werte=dict(v='-1', a='2', u='2*pi/3', H='punkt(7*pi/6, 1)', T='punkt(pi/6, -3)')),
  t(r'Graph D: \(y = a\cos(b(x - u))\) mit möglichst kleinem \(u \gt 0\)', r'\(y = 4\cos\left(\frac{\pi}{3}(x - 1)\right)\)', r'Diese Achse ist nicht in Vielfachen von \(\pi\) geteilt. Die halbe Periode reicht von \(1\) bis \(4\), also \(p = 6\) und \(b = \frac{2\pi}{6} = \frac{\pi}{3}\). Die Amplitude ist \(4\), der Graph schwingt um die \(x\)-Achse. Der erste Hochpunkt rechts der \(y\)-Achse liegt bei \(u = 1\).', 'aus_ht((1, 4), (4, -4))(x)', y='4*cos(pi/3*(x - 1))', werte=dict(p='6', b='pi/3', u='1', a='4')),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Aus zwei Punkten', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Bestimme alle Parameter der Funktion exakt.', teile=[
  t(r'\(f(x) = a\sin(bx + c)\) mit \(a \gt 0\), \(b \gt 0\), \(0 \leq c \lt 2\pi\). \(H(1 \mid 2.4)\) ist ein Hochpunkt, \(x = 3\) die nächste Nullstelle rechts davon.', r'\(a = 2.4\), \(b = \frac{\pi}{4}\), \(c = \frac{\pi}{4}\)',
    r'Der Graph schwingt um die \(x\)-Achse, also ist \(a = 2.4\).<br>Vom Hochpunkt bis zur nächsten Nullstelle ist es eine Viertelperiode: \(p = 4 \cdot (3 - 1) = 8\) und \(b = \frac{2\pi}{8} = \frac{\pi}{4}\).<br>Beim Hochpunkt ist das Argument \(\frac{\pi}{2}\):\[ \frac{\pi}{4} \cdot 1 + c = \frac{\pi}{2} \]\[ c = \frac{\pi}{4} \]Kontrolle: \(\frac{\pi}{4} \cdot 3 + \frac{\pi}{4} = \pi\), und \(\sin(\pi) = 0\).',
    '(2.4, 2*pi/(4*(3 - 1)), pi/2 - 2*pi/(4*(3 - 1))*1, gleich(sin(pi/4*3 + pi/4) + 1, 1))', werte=dict(p='8', H='punkt(1, 2.4)', x='3', f='lambda x: 2.4*sin(pi/4*x + pi/4)')),
  t(r'\(f(x) = a\cos(bx + c) + d\) mit \(a \gt 0\), \(b \gt 0\), \(0 \leq c \lt 2\pi\). \(T\left(\frac{\pi}{6} \mid -3\right)\) ist ein Tiefpunkt, \(H\left(\frac{17\pi}{12} \mid 2\right)\) ein Hochpunkt. Dazwischen liegen genau zwei weitere Hochpunkte und zwei weitere Tiefpunkte.', r'\(a = 2.5\), \(b = 4\), \(c = \frac{\pi}{3}\), \(d = -0.5\)',
    r'Höhen: \(d = \frac{2 + (-3)}{2} = -0.5\) und \(a = 2 - (-0.5) = 2.5\).<br>Von \(T\) bis \(H\) wechseln sich Hoch- und Tiefpunkte ab, mit den vier Punkten dazwischen sind es fünf halbe Perioden:\[ \frac{5}{2}p = \frac{17\pi}{12} - \frac{\pi}{6} = \frac{5\pi}{4} \]\[ p = \frac{\pi}{2} \]\[ b = \frac{2\pi}{p} = 4 \]Beim Tiefpunkt ist das Argument des Cosinus \(\pi\):\[ 4 \cdot \frac{\pi}{6} + c = \pi \]\[ c = \frac{\pi}{3} \]',
    '((2 - -3)/2, 2*pi/((17*pi/12 - pi/6)/2.5), pi - 2*pi/((17*pi/12 - pi/6)/2.5)*pi/6, (2 - 3)/2, all(gleich(2.5*cos(4*z + pi/3) - 0.5, aus_ht((17*pi/12, 2), (pi/6, -3), 5)(z), 1e-7) for z in (0.4, 1.3, 2.9)))', werte=dict(p='pi/2', T='punkt(pi/6, -3)', H='punkt(17*pi/12, 2)', f='lambda x: 2.5*cos(4*x + pi/3) - 0.5')),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Kurven mit Lücken', rechner=False, lernen='p3', lang=True, terme=False, karo=60,
  auftrag='Alle Angaben exakt.', teile=[
  t(r'Gib Periode, Pole und Nullstellen von \(y = \tan(2x)\) an, allgemein mit \(k \in \mathbb{Z}\).', r'Periode \(\frac{\pi}{2}\), Pole \(x = \frac{\pi}{4} + k \cdot \frac{\pi}{2}\), Nullstellen \(x = k \cdot \frac{\pi}{2}\)',
    r'Der Tangens hat die Periode \(\pi\), nicht \(2\pi\). Mit dem Faktor \(2\) im Argument ist sie halb so lang: \(\frac{\pi}{2}\).<br>Pol beim Argument \(\frac{\pi}{2}\), also bei \(\frac{\pi}{2} : 2 = \frac{\pi}{4}\). Nullstelle beim Argument \(0\), also bei \(x = 0\). Alle weiteren folgen im Abstand einer Periode.',
    '(periode(lambda x: tan(2*x)), pi/4 + k*pi/2, k*pi/2, all(abs(cos(2*(pi/4 + n*pi/2))) < 1e-9 and abs(tan(n*pi)) < 1e-9 for n in range(-4, 5)))', werte=dict(x=['pi/4 + k*pi/2', 'k*pi/2', '0', 'x'], y='tan(2*x)'), platz=22),
  t(r'Skizziere \(y = \tan x - 1\) für \(-\frac{\pi}{2} \lt x \lt \frac{3\pi}{2}\) mit den Polgeraden. Gib die Nullstellen an.', r'\(\frac{\pi}{4}\) und \(\frac{5\pi}{4}\)' + SK_TAN,
    r'Der Graph von \(\tan x\) ist um \(1\) nach unten verschoben, die Pole bleiben bei \(-\frac{\pi}{2}\), \(\frac{\pi}{2}\) und \(\frac{3\pi}{2}\). Nullstellen:\[ \tan x = 1 \]\[ x = \frac{\pi}{4} \]und eine Periode weiter \(\frac{\pi}{4} + \pi = \frac{5\pi}{4}\). Über einen Pol hinweg wird die Kurve nie verbunden.', 'tuple(alle(lambda x: tan(x) - 1, -pi/2 + 0.01, 3*pi/2 - 0.01))', y='tan(x) - 1', x=['pi/4'], platz=0),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Zwei Kurven lesen', rechner=False, lernen='p3', lang=True, terme=False, bild=BILD16,
  auftrag='Bestimme die Gleichung in der angegebenen Form. Die gestrichelten Geraden sind Polgeraden, die markierten Punkte liegen auf dem Gitter.', teile=[
  t(r'Graph A: \(y = a\tan x + v\)', r'\(y = 2\tan x + 1\)', r'Bei \(x = 0\) ist der Tangens null, dort steht \(v = 1\). Der zweite Punkt ist \(\left(\frac{\pi}{4} \mid 3\right)\):\[ a \cdot \tan\left(\frac{\pi}{4}\right) + 1 = 3 \]\[ a = 2 \]', '(3 - 1)/tan(pi/4)*tan(x) + 1', y='2*tan(x) + 1', werte=dict(v='1', a='2')),
  t(r'Graph B: \(y = a\tan(bx)\) mit \(b \gt 0\)', r'\(y = -2\tan\left(\frac{x}{2}\right)\)', r'Die Pole liegen bei \(-\pi\) und \(\pi\), ihr Abstand ist die Periode: \(\frac{\pi}{b} = 2\pi\), also \(b = \frac{1}{2}\). Den Punkt \(\left(\frac{\pi}{2} \mid -2\right)\) einsetzen:\[ a \cdot \tan\left(\frac{1}{2} \cdot \frac{\pi}{2}\right) = -2 \]\[ a = -2 \]Dazu passt, dass der Graph fällt.', '-2/tan(pi/(2*pi)*pi/2)*tan(pi/(2*pi)*x)', y='-2*tan(x/2)', werte=dict(a='-2', b='1/2')),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Schnittpunkte mit den Achsen', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Berechne exakt den Schnittpunkt \(S_y\) mit der \(y\)-Achse und alle Nullstellen im Intervall \([0; 2\pi]\).', teile=[
  t(r'\(y = 2\sin x - \sqrt{3}\)', r'\(S_y(0 \mid -\sqrt{3})\), Nullstellen \(\frac{\pi}{3}\) und \(\frac{2\pi}{3}\)', r'\(\sin 0 = 0\), also \(S_y(0 \mid -\sqrt{3})\).\[ 2\sin x = \sqrt{3} \]\[ \sin x = \frac{\sqrt{3}}{2} \]Erste Stelle \(\frac{\pi}{3}\), die zweite liegt symmetrisch zu \(\frac{\pi}{2}\): \(\pi - \frac{\pi}{3} = \frac{2\pi}{3}\).', '(punkt(0, 2*sin(0) - sqrt(3)), *alle(lambda x: 2*sin(x) - sqrt(3), 0, 2*pi))', y='2*sin(x) - sqrt(3)', x=['pi/3', '2*pi/3']),
  t(r'\(y = 4\cos\left(\frac{x}{4} + \frac{\pi}{3}\right)\)', r'\(S_y(0 \mid 2)\), Nullstelle \(\frac{2\pi}{3}\)', r'\(x = 0\) einsetzen: \(4\cos\left(\frac{\pi}{3}\right) = 4 \cdot \frac{1}{2} = 2\).<br>Der Cosinus ist beim Argument \(\frac{\pi}{2}\) null:\[ \frac{x}{4} + \frac{\pi}{3} = \frac{\pi}{2} \]\[ \frac{x}{4} = \frac{\pi}{6} \]\[ x = \frac{2\pi}{3} \]Die Periode ist \(8\pi\). Die nächste Nullstelle folgt erst nach \(4\pi\) und liegt ausserhalb.', '(punkt(0, 4*cos(pi/3)), *alle(lambda x: 4*cos(x/4 + pi/3), 0, 2*pi))', y='4*cos(x/4 + pi/3)', x=['2*pi/3', 0]),
  t(r'\(y = 1 + \cos(\pi x)\)', r'\(S_y(0 \mid 2)\), Nullstellen \(1\), \(3\) und \(5\)', r'\(1 + \cos 0 = 2\).<br>Nullstellen:\[ \cos(\pi x) = -1 \]Den Wert \(-1\) hat der Cosinus nur beim Argument \(\pi\), \(3\pi\), \(5\pi\), … Also ist \(x\) eine ungerade ganze Zahl. Bis \(2\pi \approx 6.28\) sind das \(1\), \(3\) und \(5\). Der Graph berührt dort die \(x\)-Achse, darum gibt es nur eine Nullstelle pro Periode.', '(punkt(0, 1 + cos(0)), *alle(lambda x: 1 + cos(pi*x), 0, 2*pi))', y='1 + cos(pi*x)', x=[1, 3, 5]),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Was ändert sich?', rechner=False, lernen='p8', lang=True,
  auftrag=r'Richtig oder falsch für jede Funktion \(y = a\sin(b(x - u)) + v\) mit \(a \gt 0\) und \(b \gt 0\)? Begründe.', teile=[
  t(r'Verdreifacht man \(b\), so rücken benachbarte Hochpunkte auf einen Drittel des Abstands zusammen.', 'Richtig', r'Der Abstand ist die Periode \(\frac{2\pi}{b}\). Aus ihr wird \(\frac{2\pi}{3b}\).', 'gleich(2*pi/(3*b), 2*pi/b/3)'),
  t('Verschiebt man den Graphen um eine halbe Periode nach rechts, so liegt an jeder Hochstelle neu ein Tiefpunkt.', 'Richtig', 'Hoch- und Tiefpunkte folgen im Abstand einer halben Periode aufeinander. Jeder Tiefpunkt rückt darum an die Stelle des nächsten Hochpunkts.', 'all(gleich(sin(2*(z - pi/2 - 0.3)), -sin(2*(z - 0.3))) for z in (0.4, 1.7, 2.9))'),
  t(r'Verdoppelt man \(a\), so verdoppelt sich auch der grösste Funktionswert.', 'Falsch', r'Der grösste Wert ist \(v + a\) und wird zu \(v + 2a\). Gegenbeispiel: \(\sin x + 3\) hat den grössten Wert \(4\), \(2\sin x + 3\) erst den Wert \(5\).', 'gleich(v + 2*a, 2*(v + a))'),
 ]),

 # ══ Kern: Schwingungen ════════════════════════════════════════════════════════════════════════════
 dict(id='k19', kompetenz=K, stufe='kern', titel='Takt und Zeit', rechner=False, lernen='p12', lang=True, terme=False,
  auftrag=r'Die Zeit \(t\) ist in Sekunden angegeben.', teile=[
  t(r'Eine Schwingung hat die Gleichung \(y = 12\sin(8\pi t - \pi)\). Bestimme Periodendauer \(T\), Frequenz \(f\) und Phasenverschiebung \(t_0\).', r'\(T = 0.25\,\text{s}\), \(f = 4\,\text{Hz}\), \(t_0 = 0.125\,\text{s}\)', r'Die Kreisfrequenz ist \(\omega = 8\pi\):\[ T = \frac{2\pi}{\omega} = \frac{2\pi}{8\pi} = 0.25 \]\[ f = \frac{1}{T} = 4 \]Bei \(t_0\) ist das Argument null:\[ 8\pi t_0 - \pi = 0 \]\[ t_0 = \frac{\pi}{8\pi} = 0.125 \]', '(periode(lambda t: 12*sin(8*pi*t - pi)), 1/periode(lambda t: 12*sin(8*pi*t - pi)), pi/(8*pi))', werte=dict(omega='8*pi', T='0.25', t=['t', 't_0'], t_0='0.125', y='12*sin(8*pi*t - pi)')),
  t(r'Ein Herz schlägt \(75\)-mal pro Minute. Bestimme die Frequenz \(f\), die Periodendauer \(T\) und die Kreisfrequenz \(\omega\).', r'\(f = 1.25\,\text{Hz}\), \(T = 0.8\,\text{s}\), \(\omega = 2.5\pi\,\text{s}^{-1}\)', r'Die Frequenz zählt die Schläge pro Sekunde:\[ f = \frac{75}{60} = 1.25 \]\[ T = \frac{1}{f} = 0.8 \]\[ \omega = 2\pi f = 2.5\pi \]', '(75/60, 60/75, 2*pi*75/60)', werte=dict(f='1.25', omega='2.5*pi')),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Membran in Bewegung', rechner=False, lernen='p12', lang=True, terme=False,
  auftrag=r'Die Membran eines Lautsprechers schwingt harmonisch mit der Amplitude \(0.6\,\text{mm}\) und der Frequenz \(100\,\text{Hz}\). Gib ihre Auslenkung in der Form \(y = A\sin(\omega t + \varphi)\) mit \(0 \leq \varphi \lt 2\pi\) an (\(y\) in Millimetern, \(t\) in Sekunden).', teile=[
  t(r'Bei \(t = 0\) geht die Membran durch die Ruhelage und bewegt sich in positiver Richtung.', r'\(y = 0.6\sin(200\pi t)\)', r'\(\omega = 2\pi f = 2\pi \cdot 100 = 200\pi\). Die Bewegung beginnt wie der Sinus bei null und steigt, also ist \(\varphi = 0\).', '0.6*sin(2*pi*100*t)', werte=dict(y='0.6*sin(200*pi*t)', omega='200*pi', f='100', phi='0', varphi='0')),
  t(r'Bei \(t = 0\) beträgt die Auslenkung \(0.3\,\text{mm}\) und nimmt ab.', r'\(y = 0.6\sin\left(200\pi t + \frac{5\pi}{6}\right)\)', r'Einsetzen von \(t = 0\):\[ 0.6\sin\varphi = 0.3 \]\[ \sin\varphi = 0.5 \]Das gibt \(\varphi = \frac{\pi}{6}\) oder \(\varphi = \frac{5\pi}{6}\). Beim ersten Winkel steigt der Sinus, beim zweiten fällt er. Die Auslenkung nimmt ab, also gilt \(\varphi = \frac{5\pi}{6}\).', '0.6*sin(200*pi*t + max(alle(lambda w: 0.6*sin(w) - 0.3, 0, pi)))', werte=dict(y='0.6*sin(200*pi*t + 5*pi/6)', varphi=['5*pi/6', 'pi/6'], t=['t', '0'])),
 ]),

 dict(id='k21', kompetenz=K, stufe='kern', titel='Turm im Wind', rechner=True, lernen='p12', lang=True, terme=False, winkel='rad', bild=BILD_TURM,
  auftrag=r'Die Spitze eines hohen Turms schwankt im Wind. Das Bild zeigt ihre Auslenkung \(s\) in Zentimetern, \(t\) ist in Sekunden angegeben. Nullstellen, Hoch- und Tiefpunkte liegen auf dem Gitter.', teile=[
  t(r'Gib die Gleichung in der Form \(s(t) = A\sin(b(t - t_0))\) mit \(A \gt 0\), \(b \gt 0\) und möglichst kleinem \(t_0 \gt 0\) an.', r'\(s(t) = 6\sin\left(\frac{\pi}{4}(t - 1)\right)\)', r'Amplitude \(A = 6\). Von Hochpunkt zu Hochpunkt sind es \(11 - 3 = 8\) Sekunden, also \(b = \frac{2\pi}{8} = \frac{\pi}{4}\). Der erste steigende Durchgang liegt bei \(t_0 = 1\).', 'aus_ht((3, 6), (7, -6))(t)', werte=dict(s='lambda t: 6*sin(pi/4*(t - 1))', A='6', b='pi/4', t_0='1')),
  t(r'Wann beträgt die Auslenkung zum ersten Mal \(4\,\text{cm}\)? Runde auf zwei Dezimalen.', r'Nach \(1.93\,\text{s}\)', r'\[ 6\sin\left(\frac{\pi}{4}(t - 1)\right) = 4 \]\[ \frac{\pi}{4}(t - 1) = \arcsin\left(\frac{2}{3}\right) \]\[ t = 1 + \frac{4}{\pi} \cdot \arcsin\left(\frac{2}{3}\right) \approx 1.93 \]' + RAD + r'<br>[[1+4÷π×sin⁻¹(2÷3)|1.929118109]]', 'alle(lambda t: aus_ht((3, 6), (7, -6))(t) - 4, 0, 12)[0]', werte=dict(t='1 + 4/pi*asin(2/3)')),
  t(r'Wann beträgt sie zum vierten Mal \(4\,\text{cm}\)? Runde auf zwei Dezimalen.', r'Nach \(12.07\,\text{s}\)', r'In jeder Periode wird die Höhe \(4\) zweimal erreicht, beim Steigen und beim Fallen. Der Graph ist symmetrisch zur Senkrechten durch den Hochpunkt bei \(t = 3\). Das erste Mal liegt \(3 - 1.929 = 1.071\) Sekunden vor ihm, das zweite Mal gleich lang danach:\[ 3 + 1.071 = 4.071 \]Das vierte Mal ist eine Periode später:\[ 4.071 + 8 \approx 12.07 \]',
    'alle(lambda t: 6*sin(pi/4*(t - 1)) - 4, 0, 20)[3]'),
 ]),

 # ══ Kern: Gleichungen am Graphen ══════════════════════════════════════════════════════════════════
 dict(id='k22', kompetenz=K, stufe='kern', titel='Exakt lösen', rechner=False, lernen='p13', lang=True,
  auftrag=r'Bestimme alle Lösungen exakt, in a) und b) im Intervall \([0; 2\pi]\).', teile=[
  t(r'\(\cos x = -\frac{\sqrt{3}}{2}\)', r'\(\mathbb{L} = \left\{\frac{5\pi}{6}; \frac{7\pi}{6}\right\}\)', r'\(\cos\left(\frac{\pi}{6}\right) = \frac{\sqrt{3}}{2}\). Den negativen Wert hat der Cosinus gleich weit links und rechts von seinem Tiefpunkt bei \(\pi\):\[ x_1 = \pi - \frac{\pi}{6} = \frac{5\pi}{6} \]\[ x_2 = \pi + \frac{\pi}{6} = \frac{7\pi}{6} \]', 'menge(*alle(lambda x: cos(x) + sqrt(3)/2, 0, 2*pi))', werte=dict(x_1='5*pi/6', x_2='7*pi/6')),
  t(r'\(\tan x = -\frac{\sqrt{3}}{3}\) und zugleich \(\sin x \gt 0\)', r'\(\mathbb{L} = \left\{\frac{5\pi}{6}\right\}\)', r'\(\tan\left(\frac{\pi}{6}\right) = \frac{\sqrt{3}}{3}\), also ist \(x = -\frac{\pi}{6}\) eine Lösung, aber ausserhalb des Intervalls. Mit der Periode \(\pi\) kommt man auf \(\frac{5\pi}{6}\) und \(\frac{11\pi}{6}\). Nur bei \(\frac{5\pi}{6}\) ist der Sinus positiv.', 'menge(*[z for z in alle(lambda x: tan(x) + sqrt(3)/3, 0, 2*pi) if sin(z) > 0])', schein=[-pi / 6]),
  t(r'\(\cos x = -\frac{1}{2}\), alle Lösungen \(x \in \mathbb{R}\), allgemein mit \(k \in \mathbb{Z}\)', r'\(x = \frac{2\pi}{3} + 2k\pi\) oder \(x = \frac{4\pi}{3} + 2k\pi\)', r'Es ist \(\cos\left(\frac{\pi}{3}\right) = \frac{1}{2}\). In einer Periode liegen die beiden Lösungen gleich weit links und rechts von \(\pi\):\[ x_1 = \pi - \frac{\pi}{3} = \frac{2\pi}{3} \]\[ x_2 = \pi + \frac{\pi}{3} = \frac{4\pi}{3} \]Alle weiteren folgen von beiden aus im Abstand \(2\pi\).', '(2*pi/3 + 2*k*pi, 4*pi/3 + 2*k*pi, len(alle(lambda x: cos(x) + 0.5, 0, 6*pi)) == 6)', werte=dict(k=['2', 'k'], x=['2*pi/3 + 4*pi', '4*pi/3 + 4*pi'], x_1='2*pi/3', x_2='4*pi/3')),
 ]),

 dict(id='k23', kompetenz=K, stufe='kern', titel='Der Rechner zeigt nur eine Lösung', rechner=True, lernen='p13', winkel='rad', lang=True,
  auftrag=r'Bestimme in a) bis c) alle Lösungen im Intervall \([0; 2\pi]\) (Bogenmass), in d) alle Winkel mit \(0^\circ \leq x \leq 360^\circ\). Runde auf zwei Dezimalen.', teile=[
  t(r'\(\sin x = 0.85\)', r'\(\mathbb{L} = \{1.02; 2.13\}\)', RAD + r'<br>[[sin⁻¹(0.85)|1.015985294]]<br>Die zweite Stelle liegt symmetrisch zum Hochpunkt bei \(\frac{\pi}{2}\):\[ x_2 = \pi - x_1 \approx 2.13 \]', 'menge(*alle(lambda x: sin(x) - 0.85, 0, 2*pi))', werte=dict(x_1='asin(0.85)', x_2='pi - asin(0.85)')),
  t(r'\(\cos x = -0.4\)', r'\(\mathbb{L} = \{1.98; 4.30\}\)', RAD + r'<br>[[cos⁻¹(-0.4)|1.982313173]]<br>Die zweite Stelle liegt symmetrisch zum Tiefpunkt bei \(\pi\):\[ x_2 = 2\pi - x_1 \approx 4.30 \]', 'menge(*alle(lambda x: cos(x) + 0.4, 0, 2*pi))', werte=dict(x_1='acos(-0.4)', x_2='2*pi - acos(-0.4)')),
  t(r'\(5\sin x + 3 = 0\)', r'\(\mathbb{L} = \{3.79; 5.64\}\)', r'Auflösen: \(\sin x = -0.6\). ' + RAD + r'<br>[[sin⁻¹(-0.6)|-0.6435011088]]<br>Dieser Wert ist negativ und liegt ausserhalb des Intervalls. Eine Periode weiter ist die erste Lösung:\[ x_1 = -0.6435 + 2\pi \approx 5.64 \]Die andere:\[ x_2 = \pi - (-0.6435) \approx 3.79 \]', 'menge(*alle(lambda x: 5*sin(x) + 3, 0, 2*pi))', werte=dict(x_1='2*pi - 0.6435', x_2='pi + 0.6435')),
  t(r'\(5\tan x = 12\) (in Grad)', r'\(\mathbb{L} = \{67.38^\circ; 247.38^\circ\}\)', r'Auflösen: \(\tan x = 2.4\). Rechner im Gradmass (DEG):\[ x_1 = \arctan(2.4) \approx 67.38^\circ \]Der Tangens wiederholt sich schon nach \(180^\circ\):\[ x_2 = x_1 + 180^\circ \approx 247.38^\circ \]', 'menge(*alle(lambda x: 5*tan(x) - 12, 0, 2*pi))', werte=dict(x_1='atan(2.4)', x_2='atan(2.4) + pi')),
 ]),

 dict(id='k24', kompetenz=K, stufe='kern', titel='Wie viele Lösungen?', rechner=False, lernen='p13', lang=True, karo=50,
  auftrag=r'Wie viele Lösungen hat die Gleichung für \(x \in \mathbb{R}\)? Skizziere beide Seiten als Graphen, ausrechnen musst du nichts.', auswahl=['keine', 'eine', 'zwei', 'drei', 'unendlich viele'], teile=[
  t(r'\(\cos x = x^2\)', 'zwei', r'Die Parabel \(y = x^2\) beginnt im Ursprung, der Cosinus bei \(1\). Zwischen \(0\) und \(1\) steigt die Parabel und der Cosinus fällt, bei \(x = 1\) ist die Parabel schon höher. Sie kreuzen sich dort also genau einmal. Danach bleibt die Parabel über \(1\). Links gibt es wegen der Symmetrie zur \(y\)-Achse einen zweiten Schnittpunkt.' + L25A, 'anzahl(lambda x: cos(x) - x*x)', y='x**2', x=[1, 0.8241323123025224]),
  t(r'\(\sin x = \frac{x}{4}\)', 'drei', r'Die Gerade \(y = \frac{x}{4}\) erreicht die Höhe \(1\) bei \(x = 4\), der Hochpunkt der Sinuskurve liegt bei \(\frac{\pi}{2}\). Im Ursprung ist der Sinus steiler. Bis \(\pi\) gibt es darum genau einen weiteren Schnittpunkt, danach ist der Sinus zuerst negativ und die Gerade später über \(1\). Links ist es wegen der Punktsymmetrie gleich.' + L25B, 'anzahl(lambda x: sin(x) - x/4)', y='x/4', x=[0, 4]),
  t(r'\(\cos x = 1 + |x|\)', 'eine', r'Der Cosinus wird nie grösser als \(1\), die rechte Seite nie kleiner als \(1\). Gleich sind sie nur, wo beide \(1\) sind: Für \(x = 0\) stimmt das. Bei den anderen Hochpunkten \(2\pi\), \(4\pi\), … ist die rechte Seite schon grösser.', 'anzahl(lambda x: cos(x) - 1 - abs(x))', x=[0]),
  t(r'\(\tan x = 3 - x\)', 'unendlich viele', r'Der Tangens hat unendlich viele Äste, und jeder steigt von beliebig tief unten bis beliebig hoch hinauf. Die Gerade \(y = 3 - x\) fällt und geht durch jeden Streifen zwischen zwei Polgeraden. Sie schneidet darum jeden Ast genau einmal.' + L25D, 'anzahl(lambda x: tan(x) - 3 + x)', x=['alle(lambda x: tan(x) - 3 + x, 0, 1.5)[0]'], y='3 - x'),
 ]),

 dict(id='k25', kompetenz=K, stufe='kern', titel='Zurück zum Winkel', rechner=False, lernen='p4', lang=True,
  auftrag=r'Eine Funktion \(f: A \to B\) heisst umkehrbar, wenn zu jedem \(y\) aus \(B\) genau ein \(x\) aus \(A\) gehört. Richtig oder falsch: Die Funktion ist umkehrbar. Mehr dazu im Lernpfad <a href="potenz-wurzelfunktionen.html">Potenz- und Wurzelfunktionen</a>.', teile=[
  t(r'\(f: \left[\frac{\pi}{2}; \frac{3\pi}{2}\right] \to [-1; 1]\) mit \(f(x) = \sin x\)', 'Richtig', r'Vom Hochpunkt bei \(\frac{\pi}{2}\) bis zum Tiefpunkt bei \(\frac{3\pi}{2}\) fällt der Graph ständig, von \(1\) bis \(-1\). Jeder Wert kommt genau einmal vor.', 'all(len(alle(lambda x: sin(x) - w/10, pi/2, 3*pi/2)) == 1 for w in range(-9, 10))', werte=dict(f='lambda x: sin(x)')),
  t(r'\(f: \left[0; \frac{\pi}{2}\right] \to [0; 2]\) mit \(f(x) = \sin x\)', 'Falsch', r'Der Graph steigt zwar ständig, aber nur bis \(1\). Zu \(y = 1.5\) gehört kein \(x\). Mit \([0; 1]\) als zweitem Intervall wäre die Funktion umkehrbar.', 'all(len(alle(lambda x: sin(x) - w/10, 0, pi/2)) == 1 for w in range(1, 20))', werte=dict(f='lambda x: sin(x)')),
 ]),

 dict(id='k26', kompetenz=K, stufe='kern', titel='Schaufeln am Wasserrad', rechner=True, lernen='p13', lang=True, terme=False, winkel='rad',
  auftrag=r'Ein Wasserrad mit dem Radius \(2.6\,\text{m}\) dreht sich gleichmässig, eine Umdrehung dauert \(18\) Sekunden. Seine Achse liegt \(2.1\,\text{m}\) über dem Wasserspiegel. Bei \(t = 0\) ist die Schaufel A ganz unten. Runde auf zwei Dezimalen, wo nötig.', teile=[
  t(r'Gib die Höhe von A über dem Wasserspiegel in der Form \(h(t) = v - a\cos(bt)\) an (\(h\) in Metern, \(t\) in Sekunden).', r'\(h(t) = 2.1 - 2.6\cos\left(\frac{\pi}{9}t\right)\)', r'Die Schaufel schwingt um die Höhe der Achse, \(v = 2.1\). Die Amplitude ist der Radius, \(a = 2.6\). Aus der Umlaufzeit folgt \(b = \frac{2\pi}{18} = \frac{\pi}{9}\). Das Minus passt zum Start ganz unten.', '2.1 - 2.6*cos(2*pi/18*t)', werte=dict(h='lambda t: 2.1 - 2.6*cos(pi/9*t)', v='2.1', a='2.6', b='pi/9')),
  t('Wie tief unter Wasser ist A im tiefsten Punkt?', r'\(0.5\,\text{m}\)', r'\(h(0) = 2.1 - 2.6 = -0.5\). Das Minus bedeutet: unter dem Wasserspiegel.', '2.6 - 2.1', werte=dict(h='lambda t: 2.1 - 2.6*cos(pi/9*t)')),
  t('Wie lange ist A bei jeder Umdrehung unter Wasser?', r'\(3.61\,\text{s}\)', r'A taucht auf, wenn \(h(t) = 0\) ist:\[ \cos\left(\frac{\pi}{9}t\right) = \frac{2.1}{2.6} \]\[ t = \frac{9}{\pi} \cdot \arccos\left(\frac{2.1}{2.6}\right) \approx 1.806 \]' + RAD + r'<br>[[9÷π×cos⁻¹(2.1÷2.6)|1.806446374]]<br>Wegen der Symmetrie ist A vor dem tiefsten Punkt gleich lang unter Wasser: \(2 \cdot 1.8064 \approx 3.61\).' + BILD_RAD,
    '(lambda z: 18 - (z[1] - z[0]))(alle(lambda t: 2.1 - 2.6*cos(pi/9*t), 0, 18))', werte=dict(h='lambda t: 2.1 - 2.6*cos(pi/9*t)', t=['9/pi*acos(2.1/2.6)', '0'])),
  t('Die Schaufel B folgt eine Viertelumdrehung hinter A. Wie hoch über dem Wasserspiegel ist B in dem Moment, in dem A zum ersten Mal auftaucht?', r'\(0.57\,\text{m}\)', r'B macht dieselbe Bewegung, aber \(\frac{18}{4} = 4.5\) Sekunden später. Ihre Höhe ist\[ k(t) = 2.1 - 2.6\cos\left(\frac{\pi}{9}(t - 4.5)\right) \]Einsetzen von \(t \approx 1.806\), dabei ist \(1.806 - 4.5 = -2.694\):<br>[[2.1-2.6cos(π÷9×(-2.694))|0.5673562559]]<br>B ist noch auf dem Weg nach unten und hat das Wasser noch nicht erreicht.', '2.1 - 2.6*cos(pi/9*(9/pi*acos(2.1/2.6) - 4.5))', werte=dict(k='lambda t: 2.1 - 2.6*cos(pi/9*(t - 4.5))', t=['t', '9/pi*acos(2.1/2.6)'])),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Alles über eine Welle', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = -2\sin\left(3x + \frac{\pi}{4}\right)\). Bestimme exakt.', teile=[
  t(r'Den Schnittpunkt \(S_y\) mit der \(y\)-Achse.', r'\(S_y(0 \mid -\sqrt{2})\)', r'\[ f(0) = -2\sin\left(\frac{\pi}{4}\right) = -2 \cdot \frac{\sqrt{2}}{2} = -\sqrt{2} \]', 'punkt(0, -2*sin(pi/4))', werte=dict(f='lambda x: -2*sin(3*x + pi/4)')),
  t(r'Den ersten Hochpunkt rechts der \(y\)-Achse.', r'\(H\left(\frac{5\pi}{12} \mid 2\right)\)', r'Wegen des Faktors \(-2\) ist \(f\) am grössten, wenn der Sinus am kleinsten ist, also \(-1\). Das ist beim Argument \(\frac{3\pi}{2}\):\[ 3x + \frac{\pi}{4} = \frac{3\pi}{2} \]\[ 3x = \frac{5\pi}{4} \]\[ x = \frac{5\pi}{12} \]Der Wert ist \(-2 \cdot (-1) = 2\).', 'punkt(*extrem(lambda x: -2*sin(3*x + pi/4), 0, 2*pi/3, "H")[0])', x=['5*pi/12']),
  t(r'Alle Nullstellen im Intervall \([0; \pi]\).', r'\(\frac{\pi}{4}\), \(\frac{7\pi}{12}\) und \(\frac{11\pi}{12}\)', r'Für \(0 \leq x \leq \pi\) läuft das Argument von \(\frac{\pi}{4}\) bis \(3\pi + \frac{\pi}{4}\). Dort ist der Sinus bei \(\pi\), \(2\pi\) und \(3\pi\) null:\[ 3x + \frac{\pi}{4} = \pi \]\[ x = \frac{\pi}{4} \]Die nächsten folgen im Abstand einer halben Periode, das ist \(\frac{\pi}{3}\):\[ \frac{\pi}{4} + \frac{\pi}{3} = \frac{7\pi}{12} \]\[ \frac{7\pi}{12} + \frac{\pi}{3} = \frac{11\pi}{12} \]', 'tuple(alle(lambda x: -2*sin(3*x + pi/4), 0, pi))', x=['pi/4']),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Das Argument ist verändert', rechner=False, lernen='p13', lang=True,
  auftrag='Bestimme alle Lösungen im angegebenen Intervall exakt.', teile=[
  t(r'\(2\cos\left(x + \frac{\pi}{6}\right) = 1\) für \(0 \leq x \leq 2\pi\)', r'\(\mathbb{L} = \left\{\frac{\pi}{6}; \frac{3\pi}{2}\right\}\)', r'Setze \(z = x + \frac{\pi}{6}\). Läuft \(x\) von \(0\) bis \(2\pi\), so läuft \(z\) von \(\frac{\pi}{6}\) bis \(\frac{13\pi}{6}\). Aus \(\cos z = \frac{1}{2}\) folgt \(z = \frac{\pi}{3}\) oder \(z = 2\pi - \frac{\pi}{3} = \frac{5\pi}{3}\). Das nächste wäre \(\frac{7\pi}{3}\), das liegt ausserhalb. Zurück mit \(x = z - \frac{\pi}{6}\):\[ x_1 = \frac{\pi}{3} - \frac{\pi}{6} = \frac{\pi}{6} \]\[ x_2 = \frac{5\pi}{3} - \frac{\pi}{6} = \frac{3\pi}{2} \]', 'menge(*alle(lambda x: 2*cos(x + pi/6) - 1, 0, 2*pi))', werte=dict(z=['pi/3', '5*pi/3'], x_1='pi/6', x_2='3*pi/2')),
  t(r'\(\sin(2x) = -\frac{\sqrt{3}}{2}\) für \(0 \leq x \leq 2\pi\)', r'\(\mathbb{L} = \left\{\frac{2\pi}{3}; \frac{5\pi}{6}; \frac{5\pi}{3}; \frac{11\pi}{6}\right\}\)', r'Setze \(z = 2x\). Läuft \(x\) von \(0\) bis \(2\pi\), so läuft \(z\) von \(0\) bis \(4\pi\), das sind zwei Umläufe. Im ersten ist \(z = \frac{4\pi}{3}\) oder \(z = \frac{5\pi}{3}\), im zweiten kommt je \(2\pi\) dazu: \(z = \frac{10\pi}{3}\) oder \(z = \frac{11\pi}{3}\).<br>Halbieren gibt die vier Lösungen. Wer den zweiten Umlauf vergisst, verliert zwei davon.', 'menge(*alle(lambda x: sin(2*x) + sqrt(3)/2, 0, 2*pi))', werte=dict(z=['4*pi/3', '5*pi/3', '10*pi/3', '11*pi/3'])),
  t(r'\(\cos\left(\frac{x}{2}\right) = -\frac{\sqrt{2}}{2}\) für \(0 \leq x \leq 4\pi\)', r'\(\mathbb{L} = \left\{\frac{3\pi}{2}; \frac{5\pi}{2}\right\}\)', r'Setze \(z = \frac{x}{2}\), dann läuft \(z\) von \(0\) bis \(2\pi\). Den Wert \(-\frac{\sqrt{2}}{2}\) hat der Cosinus bei \(z = \frac{3\pi}{4}\) und \(z = \frac{5\pi}{4}\). Verdoppeln: \(x = \frac{3\pi}{2}\) oder \(x = \frac{5\pi}{2}\).', 'menge(*alle(lambda x: cos(x/2) + sqrt(2)/2, 0, 4*pi))', werte=dict(z=['3*pi/4', '5*pi/4'])),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Zwei Kurven treffen sich', rechner=False, lernen='p13', lang=True,
  auftrag=r'Berechne alle Schnittpunkte der beiden Graphen für \(0 \leq x \leq 2\pi\) exakt.', teile=[
  t(r'\(y = \sin x\) und \(y = \sqrt{3} \cdot \cos x\)', r'\(S_1\left(\frac{\pi}{3} \mid \frac{\sqrt{3}}{2}\right)\), \(S_2\left(\frac{4\pi}{3} \mid -\frac{\sqrt{3}}{2}\right)\)', r'Gleichsetzen:\[ \sin x = \sqrt{3} \cdot \cos x \]Durch \(\cos x\) teilen. Das ist erlaubt: Wäre \(\cos x = 0\), so müsste auch \(\sin x = 0\) sein, und beides zugleich kommt nicht vor.\[ \tan x = \sqrt{3} \]\[ x = \frac{\pi}{3} \]Eine Periode des Tangens weiter liegt \(\frac{4\pi}{3}\). Die Höhen sind \(\sin\left(\frac{\pi}{3}\right) = \frac{\sqrt{3}}{2}\) und \(\sin\left(\frac{4\pi}{3}\right) = -\frac{\sqrt{3}}{2}\).', 'tuple(punkt(z, round(sin(z), 11)) for z in alle(lambda x: sin(x) - sqrt(3)*cos(x), 0, 2*pi))', x=['pi/3', 'pi/2', 0], y=['sin(x)', 'sqrt(3)*cos(x)']),
  t(r'\(y = \sin x \cdot \cos x\) und \(y = \frac{1}{2}\cos x\)', r'\(S_1\left(\frac{\pi}{6} \mid \frac{\sqrt{3}}{4}\right)\), \(S_2\left(\frac{\pi}{2} \mid 0\right)\), \(S_3\left(\frac{5\pi}{6} \mid -\frac{\sqrt{3}}{4}\right)\), \(S_4\left(\frac{3\pi}{2} \mid 0\right)\)', r'\[ \sin x \cdot \cos x = \frac{1}{2}\cos x \]Nicht durch \(\cos x\) teilen, sonst gehen Lösungen verloren. Alles auf eine Seite bringen und ausklammern:\[ \cos x \cdot \left(\sin x - \frac{1}{2}\right) = 0 \]Ein Faktor ist null. Aus \(\cos x = 0\) folgt \(\frac{\pi}{2}\) und \(\frac{3\pi}{2}\), aus \(\sin x = \frac{1}{2}\) folgt \(\frac{\pi}{6}\) und \(\frac{5\pi}{6}\). Die Höhen liefert \(\frac{1}{2}\cos x\).',
    'tuple(punkt(z, round(cos(z)/2, 11) + 0.0) for z in alle(lambda x: sin(x)*cos(x) - cos(x)/2, 0, 2*pi))', x=['pi/2', 'pi/6'], y=['sin(x)*cos(x)', 'cos(x)/2']),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Ein Graph, mehrere Gleichungen', rechner=False, lernen='p11', lang=True, terme=False, bild=BILD_V4,
  auftrag=r'Beschreibe den Graphen in der verlangten Form, immer mit \(b \gt 0\) und möglichst kleinem \(u \gt 0\).', teile=[
  t(r'\(y = a\cos(b(x - u)) + v\) mit \(a \gt 0\)', r'\(y = 2\cos\left(2\left(x - \frac{\pi}{3}\right)\right) + 1\)', r'Mittellinie: \(v = \frac{3 + (-1)}{2} = 1\). Amplitude: \(a = 3 - 1 = 2\).<br>Halbe Periode: \(\frac{5\pi}{6} - \frac{\pi}{3} = \frac{\pi}{2}\), also \(p = \pi\) und \(b = 2\).<br>Der Cosinus beginnt mit einem Hochpunkt, der erste liegt bei \(u = \frac{\pi}{3}\).', 'aus_ht((pi/3, 3), (5*pi/6, -1))(x)', y='2*cos(2*(x - pi/3)) + 1', werte=dict(v='1', a='2', b='2', p='pi', u='pi/3')),
  t(r'\(y = a\sin(b(x - u)) + v\) mit \(a \gt 0\)', r'\(y = 2\sin\left(2\left(x - \frac{\pi}{12}\right)\right) + 1\)', r'\(a\), \(b\) und \(v\) bleiben. Der Sinus beginnt steigend auf der Mittellinie. Das ist eine Viertelperiode vor dem Hochpunkt:\[ u = \frac{\pi}{3} - \frac{\pi}{4} = \frac{\pi}{12} \]', 'aus_ht((pi/3, 3), (5*pi/6, -1))(x)', y='2*sin(2*(x - pi/12)) + 1', werte=dict(u='pi/12', a='2', b='2', v='1')),
  t(r'\(y = a\sin(b(x - u)) + v\) mit \(a \lt 0\)', r'\(y = -2\sin\left(2\left(x - \frac{7\pi}{12}\right)\right) + 1\)', r'Mit negativem \(a\) beginnt der Sinus fallend auf der Mittellinie. Das ist eine Viertelperiode nach dem Hochpunkt:\[ u = \frac{\pi}{3} + \frac{\pi}{4} = \frac{7\pi}{12} \]', 'aus_ht((pi/3, 3), (5*pi/6, -1))(x)', y='-2*sin(2*(x - 7*pi/12)) + 1', werte=dict(u='7*pi/12', a='-2', b='2', v='1')),
 ]),

 dict(id='v5', kompetenz=K, stufe='vertiefung', titel='Zusammengesetzte Funktionen', rechner=False, lernen='p6', lang=True,
  auftrag='Richtig oder falsch? Begründe mit einer Rechnung.', teile=[
  t(r'Der Graph von \(y = x \cdot \sin x\) ist achsensymmetrisch zur \(y\)-Achse.', 'Richtig', r'Für \(-x\) wechseln beide Faktoren das Vorzeichen, das Produkt bleibt:\[ (-x) \cdot \sin(-x) = (-x) \cdot (-\sin x) = x \cdot \sin x \]', 'gleich(-x*sin(-x), x*sin(x))'),
  t(r'Die kleinste Periode von \(y = (\sin x)^2\) ist \(2\pi\).', 'Falsch', r'\(\sin(x + \pi) = -\sin x\). Beim Quadrieren fällt das Minus weg:\[ (\sin(x + \pi))^2 = (-\sin x)^2 = (\sin x)^2 \]Die Werte wiederholen sich schon nach \(\pi\).', 'gleich(periode(lambda z: sin(z)**2), 2*pi)'),
 ]),

 dict(id='v6', kompetenz=K, stufe='vertiefung', titel='Quadrate im Spiel', rechner=False, lernen='p13', lang=True,
  auftrag=r'Bestimme alle Lösungen im Intervall \([0; 2\pi]\) exakt. Für jeden Winkel gilt \(\sin^2 x + \cos^2 x = 1\).', teile=[
  t(r'\(2\sin^2 x = 1 + \sin x\)', r'\(\mathbb{L} = \left\{\frac{\pi}{2}; \frac{7\pi}{6}; \frac{11\pi}{6}\right\}\)', r'Setze \(s = \sin x\):\[ 2s^2 - s - 1 = 0 \]\[ (2s + 1)(s - 1) = 0 \]Aus \(s = 1\) folgt \(x = \frac{\pi}{2}\). Aus \(s = -\frac{1}{2}\) folgt \(x = \pi + \frac{\pi}{6} = \frac{7\pi}{6}\) und \(x = 2\pi - \frac{\pi}{6} = \frac{11\pi}{6}\).', 'menge(*alle(lambda x: 2*sin(x)**2 - 1 - sin(x), 0, 2*pi))', werte=dict(s=['1', '-1/2'])),
  t(r'\(2\cos^2 x = 3\sin x\)', r'\(\mathbb{L} = \left\{\frac{\pi}{6}; \frac{5\pi}{6}\right\}\)', r'Den Cosinus ersetzen: \(\cos^2 x = 1 - \sin^2 x\). Mit \(s = \sin x\):\[ 2(1 - s^2) = 3s \]\[ 2s^2 + 3s - 2 = 0 \]\[ (2s - 1)(s + 2) = 0 \]\(s = -2\) ist nicht möglich, denn der Sinus liegt zwischen \(-1\) und \(1\). Aus \(s = \frac{1}{2}\) folgt \(\frac{\pi}{6}\) und \(\pi - \frac{\pi}{6} = \frac{5\pi}{6}\).', 'menge(*alle(lambda x: 2*cos(x)**2 - 3*sin(x), 0, 2*pi))', werte=dict(s=['1/2', '-2'])),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Genau zählen', rechner=False, lernen='p13', lang=True, terme=False,
  auftrag='Zeichne beide Seiten der Gleichung als Graphen und begründe die Anzahl.', karo=50, teile=[
  t(r'Wie viele Lösungen hat \(\sin x = \frac{x}{10}\)?', r'\(7\) Lösungen' + BILD_Z3, r'Die Gerade \(y = \frac{x}{10}\) liegt nur für \(-10 \leq x \leq 10\) zwischen \(-1\) und \(1\).<br>Rechts der \(y\)-Achse ist der Sinus dort von \(0\) bis \(\pi\) und von \(2\pi \approx 6.28\) bis \(3\pi \approx 9.42\) positiv. Der erste Bogen beginnt steiler als die Gerade und gibt einen Schnittpunkt. Beim zweiten Bogen hat der Hochpunkt bei \(\frac{5\pi}{2} \approx 7.85\) die Höhe \(1\), die Gerade erst \(0.785\). Sie schneidet den Bogen also zweimal. Der nächste Bogen beginnt erst bei \(4\pi\), dort liegt die Gerade schon über \(1\).<br>Rechts sind es \(3\), links wegen der Punktsymmetrie auch \(3\), dazu der Ursprung: \(3 + 3 + 1 = 7\).' + BILD_Z3,
    'len(alle(lambda x: sin(x) - x/10, -11, 11))', y='x/10', x=[0], platz=15),
 ]),

 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Ruhig atmen', rechner=True, lernen='p12', lang=True, winkel='rad',
  auftrag=r'In Ruhe schwankt die Luftmenge \(V\) in der Lunge sinusförmig zwischen \(2.4\) und \(2.9\) Litern. Eine Person atmet \(15\)-mal pro Minute. Bei \(t = 0\) ist der mittlere Wert erreicht, und sie atmet ein.', teile=[
  t(r'Gib \(V(t)\) an (\(V\) in Litern, \(t\) in Sekunden).', r'\(V(t) = 2.65 + 0.25\sin\left(\frac{\pi}{2}t\right)\)', r'Mittellinie: \(\frac{2.4 + 2.9}{2} = 2.65\). Amplitude: \(2.9 - 2.65 = 0.25\).<br>Ein Atemzug dauert \(\frac{60}{15} = 4\) Sekunden, also \(b = \frac{2\pi}{4} = \frac{\pi}{2}\). Am Anfang steigt der Wert ab der Mittellinie, das passt zum Sinus ohne Verschiebung.', '(2.4 + 2.9)/2 + (2.9 - 2.4)/2*sin(2*pi/(60/15)*t)', werte=dict(V='lambda t: 2.65 + 0.25*sin(pi/2*t)', b='pi/2')),
  t(r'Wie viel Luft ist nach \(2.5\) Sekunden in der Lunge? Runde auf zwei Dezimalen. Atmet die Person gerade ein oder aus?', r'\(2.47\) Liter, sie atmet aus', RAD + r'<br>[[2.65+0.25sin(1.25π)|2.473223305]]<br>Ausgeatmet wird zwischen dem Hochpunkt nach \(1\,\text{s}\) und dem Tiefpunkt nach \(3\,\text{s}\). Dazwischen liegt \(t = 2.5\).', '(2.65 + 0.25*sin(pi/2*2.5), sin(pi/2*2.6) < sin(pi/2*2.5))'),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Gewellte Dachplatten', rechner=True, lernen='p11', lang=True, winkel='rad',
  auftrag=r'Der Querschnitt einer gewellten Dachplatte ist eine Sinuskurve. Zwei benachbarte Wellenberge sind \(177\,\text{mm}\) voneinander entfernt, vom tiefsten bis zum höchsten Punkt misst man \(51\,\text{mm}\). Der Ursprung liegt im tiefsten Punkt eines Wellentals.', teile=[
  t(r'Beschreibe den Querschnitt mit \(y = v - a\cos(bx)\) (\(x\) und \(y\) in Millimetern).', r'\(y = 25.5 - 25.5\cos\left(\frac{2\pi}{177}x\right)\)', r'Mittellinie und Amplitude sind beide die halbe Höhe: \(\frac{51}{2} = 25.5\). Die Periode ist \(177\), also \(b = \frac{2\pi}{177}\). Das Minus passt zum Start im tiefsten Punkt: \(25.5 - 25.5\cos 0 = 0\).', '51/2 - 51/2*cos(2*pi/177*x)', werte=dict(y='25.5 - 25.5*cos(2*pi/177*x)', b='2*pi/177', a='25.5', v='25.5')),
  t(r'Wie breit ist das Wellental \(20\,\text{mm}\) über seinem tiefsten Punkt? Runde auf ganze Millimeter.', r'\(76\,\text{mm}\)', r'\[ 25.5 - 25.5\cos\left(\frac{2\pi}{177}x\right) = 20 \]\[ \cos\left(\frac{2\pi}{177}x\right) = \frac{5.5}{25.5} \]\[ x = \frac{177}{2\pi} \cdot \arccos\left(\frac{5.5}{25.5}\right) \approx 38.13 \]' + RAD + r'<br>[[177÷(2π)×cos⁻¹(5.5÷25.5)|38.12590196]]<br>Das ist der Abstand von der Mitte des Tals nach einer Seite. Die Breite ist doppelt so gross: \(2 \cdot 38.13 \approx 76\).', '2*alle(lambda x: 25.5 - 25.5*cos(2*pi/177*x) - 20, 0, 88)[0]', werte=dict(x='177/(2*pi)*acos(5.5/25.5)')),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Körpertemperatur im Tageslauf', rechner=True, lernen='p11', lang=True, winkel='rad',
  auftrag=r'Die Körpertemperatur eines gesunden Menschen schwankt im Lauf von \(24\) Stunden ungefähr sinusförmig. Bei einer Person ist sie um \(17\) Uhr am höchsten (\(37.3\,°\text{C}\)) und um \(5\) Uhr am tiefsten (\(36.3\,°\text{C}\)).', teile=[
  t(r'Gib die Temperatur \(T(t)\) mit einer Cosinusfunktion an (\(t\) in Stunden seit Mitternacht).', r'\(T(t) = 36.8 + 0.5\cos\left(\frac{\pi}{12}(t - 17)\right)\)', r'Mittelwert: \(\frac{37.3 + 36.3}{2} = 36.8\). Amplitude: \(37.3 - 36.8 = 0.5\). Mit der Periode \(24\) ist \(b = \frac{2\pi}{24} = \frac{\pi}{12}\).<br>Der Cosinus beginnt mit dem Hochpunkt, dieser liegt bei \(t = 17\). Also wird \(t\) durch \(t - 17\) ersetzt.', 'aus_ht((17, 37.3), (5, 36.3))(t)', werte=dict(T='lambda t: 36.8 + 0.5*cos(pi/12*(t - 17))', b='pi/12')),
  t(r'In welchem Zeitraum liegt die Temperatur über \(37.0\,°\text{C}\)? Gib die Grenzen auf zwei Dezimalen und als Uhrzeit auf ganze Minuten an.', r'Von \(t \approx 12.57\) bis \(t \approx 21.43\), also von 12:34 bis 21:26 Uhr', r'Grenzfall:\[ 36.8 + 0.5\cos\left(\frac{\pi}{12}(t - 17)\right) = 37 \]\[ \cos\left(\frac{\pi}{12}(t - 17)\right) = 0.4 \]\[ t - 17 = \pm\frac{12}{\pi} \cdot \arccos(0.4) \approx \pm 4.43 \]' + RAD + r'<br>[[12÷π×cos⁻¹(0.4)|4.428121435]]<br>Der Graph ist symmetrisch zum Hochpunkt um 17 Uhr:\[ t_1 \approx 17 - 4.43 = 12.57 \]\[ t_2 \approx 17 + 4.43 = 21.43 \]Die Dezimalen sind Teile einer Stunde: \(0.572 \cdot 60 \approx 34\) und \(0.428 \cdot 60 \approx 26\) Minuten.', 'tuple(alle(lambda t: aus_ht((17, 37.3), (5, 36.3))(t) - 37, 0, 24))', werte=dict(t=['17 + 12/pi*acos(0.4)', '17 - 12/pi*acos(0.4)'], t_1='17 - 12/pi*acos(0.4)', t_2='17 + 12/pi*acos(0.4)')),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Leitungen im Boden', rechner=True, lernen='p11', lang=True, winkel='rad',
  auftrag=r'Für das Verlegen einer Wasserleitung interessiert die Temperatur im Boden. An der Oberfläche beträgt sie im Monatsmittel \(f(t) = 10 + 9\cos\left(\frac{\pi}{6}(t - 7)\right)\) (in \(°\text{C}\), \(t = 1\) für Januar bis \(t = 12\) für Dezember). In zwei Metern Tiefe ist der Mittelwert gleich. Die Amplitude ist dort nur noch ein Drittel so gross wie an der Oberfläche, und alles geschieht zwei Monate später.', teile=[
  t(r'Gib die Temperatur \(g(t)\) in zwei Metern Tiefe an.', r'\(g(t) = 10 + 3\cos\left(\frac{\pi}{6}(t - 9)\right)\)', r'Die Mittellinie bleibt bei \(10\), die Amplitude ist \(\frac{9}{3} = 3\), die Periode bleibt zwölf Monate. Zwei Monate später heisst: um \(2\) nach rechts verschoben. Der Hochpunkt wandert von \(7\) nach \(9\), vom Juli in den September.', '10 + 9/3*cos(pi/6*(t - 2 - 7))', werte=dict(g='lambda t: 10 + 3*cos(pi/6*(t - 9))')),
  t('Um wie viele Grad ist es im Januar in zwei Metern Tiefe wärmer als an der Oberfläche?', r'Um \(7.5\,°\text{C}\)', r'\[ f(1) = 10 + 9\cos(-\pi) = 10 - 9 = 1 \]\[ g(1) = 10 + 3\cos\left(-\frac{4\pi}{3}\right) = 10 - 1.5 = 8.5 \]Der Unterschied beträgt \(8.5 - 1 = 7.5\). Der Boden dämpft die Schwankung, darum gefrieren tief verlegte Leitungen nicht.', '10 + 3*cos(pi/6*(1 - 9)) - (10 + 9*cos(pi/6*(1 - 7)))', werte=dict(f='lambda t: 10 + 9*cos(pi/6*(t - 7))', g='lambda t: 10 + 3*cos(pi/6*(t - 9))')),
  t(r'Während wie vieler Monate pro Jahr liegt die Temperatur in zwei Metern Tiefe unter \(9\,°\text{C}\)? Runde auf eine Dezimale.', r'\(4.7\) Monate', r'Grenzfall \(g(t) = 9\):\[ \cos\left(\frac{\pi}{6}(t - 9)\right) = -\frac{1}{3} \]\[ t - 9 = \pm\frac{6}{\pi} \cdot \arccos\left(-\frac{1}{3}\right) \approx \pm 3.65 \]' + RAD + r'<br>[[6÷π×cos⁻¹(-1÷3)|3.649040688]]<br>Rund um den Hochpunkt ist es während \(2 \cdot 3.649 \approx 7.30\) Monaten wärmer als \(9\,°\text{C}\). Es bleiben \(12 - 7.3 = 4.7\) Monate.', '12 - (lambda z: z[1] - z[0])(alle(lambda t: 10 + 3*cos(pi/6*(t - 9)) - 9, 3, 15))', werte=dict(g='lambda t: 10 + 3*cos(pi/6*(t - 9))', t=['9 + 6/pi*acos(-1/3)', '9 - 6/pi*acos(-1/3)'])),
 ]),

 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Lichtfleck auf der Mauer', rechner=True, lernen='p3', lang=True, winkel='rad',
  auftrag=r'Eine Warnleuchte steht \(6\,\text{m}\) vor einer langen, geraden Mauer und dreht sich gleichmässig, eine Umdrehung dauert \(8\) Sekunden. Bei \(t = 0\) trifft der Lichtstrahl die Mauer senkrecht im Punkt \(A\).', teile=[
  t(r'Wie weit ist der Lichtfleck nach \(t\) Sekunden von \(A\) entfernt? Gib \(s(t)\) in Metern an. Bis zu welchem Zeitpunkt gilt die Formel?', r'\(s(t) = 6\tan\left(\frac{\pi}{4}t\right)\), für \(0 \leq t \lt 2\)', r'In \(t\) Sekunden dreht sich der Strahl um den Winkel \(\alpha = \frac{2\pi}{8}t = \frac{\pi}{4}t\). Leuchte, \(A\) und Lichtfleck bilden ein rechtwinkliges Dreieck mit der Ankathete \(6\):\[ \tan\alpha = \frac{s}{6} \]\[ s = 6\tan\alpha \]Bei \(t = 2\) ist \(\alpha = \frac{\pi}{2}\). Der Strahl ist parallel zur Mauer, dort hat der Tangens einen Pol.', '(6*tan(2*pi/8*t), bereich("0 <= t < 2", "t"))', werte=dict(s=['6*tan(pi/4*t)', 'lambda t: 6*tan(pi/4*t)'], alpha=['pi/4*t', 'pi/2']), bedingung='t < 1.9'),
  t(r'Nach welcher Zeit ist der Lichtfleck \(10\,\text{m}\) von \(A\) entfernt? Wie weit kommt er in den \(0.4\) Sekunden danach? Rechne mit dem ungerundeten Wert weiter und runde erst am Schluss, die Zeit auf zwei, die Strecke auf eine Dezimale.', r'Nach \(1.31\,\text{s}\), dann noch \(16.1\,\text{m}\) weiter', r'\[ 6\tan\left(\frac{\pi}{4}t\right) = 10 \]\[ t = \frac{4}{\pi} \cdot \arctan\left(\frac{5}{3}\right) \approx 1.31 \]' + RAD + r'<br>[[4÷π×tan⁻¹(5÷3)|1.311916522]]<br>\(0.4\,\text{s}\) später ist \(t \approx 1.712\):<br>[[6tan(π÷4×1.711916522)|26.06406501]]<br>Der Zuwachs ist \(26.1 - 10 = 16.1\). Je näher der Winkel bei \(90^\circ\) liegt, desto schneller läuft der Fleck davon.', '(alle(lambda t: 6*tan(pi/4*t) - 10, 0, 1.9)[0], 6*tan(pi/4*(4/pi*atan(5/3) + 0.4)) - 10)', werte=dict(t=['4/pi*atan(5/3)', '4/pi*atan(5/3) + 0.4'])),
 ]),
]

_teile = sum(len(a['teile']) for a in AUFGABEN)
SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(_teile))
HILFEN = dict(alle=alle, extrem=extrem, periode=periode, wm=wm, aus_ht=aus_ht, kleinste=kleinste, trifft_zu=trifft_zu, anzahl=anzahl, graph_zu=graph_zu)
