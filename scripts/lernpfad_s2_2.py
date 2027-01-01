r"""Lernpfad 2.2 Gleichungen und Ungleichungen (Schwerpunktfach): jeder Gleichungstyp für sich, dazu Ungleichungen.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Typ erkennen, Umformungen beurteilen, Formeln umstellen und gemischte Gleichungen gehören zu 2.1. Trigonometrische Gleichungen
gehören zu 3.5, Betragsfunktionen und ihre Graphen zu 3.6, Wachstumsmodelle zu 3.4.

HILFEN    los('links', 'rechts', a=…) sucht die Lösungen einer Gleichung auf einem Raster und durch Halbieren, ohne sie umzuformen. w('Bedingung', x)
          setzt eine Zahl in eine Ungleichung ein, d('Term', x) sagt, ob der Term dort definiert ist. So ist die pruefung unabhängig vom Lösungsweg.
"""
import functools
import math

from lernpfad_bild import BLAU, GRUEN, MINUS, ORANGE, SCHWARZ, figur, graph, graph_frei, kreis, schiebe, schrift, strecke, vztabelle

SEITE = dict(datei='lernpfade/gleichungen.html', nr='2.2', titel='Gleichungstypen', matrix='s2', nav='s2-2a',
             lead='56 Aufgaben mit 182 Teilaufgaben, von der einfachen Ungleichung bis zu Anwendungen. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Quadratische Gleichungen lösen und faktorisieren, zum Beispiel \(x^2 + 7x - 18 = (x + 9)(x - 2)\), dazu die Potenz- und '
                       'die Logarithmengesetze. Für die Polynomgleichungen auch die Polynomdivision.',
             vorlink=[('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html'),
                      ('Lernpfad 1.2 Potenzen', 'lernpfade/potenzen.html'), ('Lernpfad 1.3 Logarithmen', 'lernpfade/logarithmen.html'),
                      ('Themenseite Polynomfunktionen mit der Polynomdivision', 'schwerpunkt/s3-3-polynomfunktionen.html#darstellungen')],
             kurz=['Ungleichungen', 'Potenzgleichungen', 'Wurzel- und Bruchgleichungen', 'Exponential- und Logarithmusgleichungen', 'Betragsgleichungen',
                   'Polynomgleichungen'],
             anwendung='Hier sind die Kompetenzen gemischt. Stell die Gleichung oder Ungleichung auf, löse sie und prüfe, ob das Ergebnis zur Sache passt.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[82, 18, 110, 105, 30, 45], vertiefung=[18, 9, 28, 28, 12, 12], zusatz=[0, 0, 12, 16, 0, 0], anwendung=65)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '2.2-1'): 33, ('kern', '2.2-2'): 9, ('kern', '2.2-3'): 30, ('kern', '2.2-4'): 37, ('kern', '2.2-5'): 12, ('kern', '2.2-6'): 16,
          ('vertiefung', '2.2-1'): 4, ('vertiefung', '2.2-2'): 3, ('vertiefung', '2.2-3'): 5, ('vertiefung', '2.2-4'): 7, ('vertiefung', '2.2-5'): 3,
          ('vertiefung', '2.2-6'): 3, ('zusatz', '2.2-3'): 2, ('zusatz', '2.2-4'): 3, ('anwendung', ''): 15}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/gleichungstypen.html#thema={n}') for n in range(1, 15)}


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
_RAUM = dict(log=lambda b, x: math.log(x) / math.log(b), lg=math.log10, ln=math.log, sqrt=math.sqrt, e=math.e, pi=math.pi, abs=abs,
             wurzel=lambda n, x: x ** (1 / n))


@functools.lru_cache(None)
def _code(text):
    return compile(text, text, 'eval')


def _wert(text, **namen):
    """Wert eines Terms oder einer Bedingung; None, wo etwas nicht definiert ist."""
    try:
        v = eval(_code(text), {**_RAUM, **namen})
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None if isinstance(v, complex) else v


@functools.lru_cache(None)
def los(links, rechts='0', von=-60, bis=60, fein=24, **buchstaben):
    """Alle Lösungen von links = rechts im Intervall, aufsteigend; nur Einsetzen und Halbieren, keine Umformung. fein: Rasterpunkte je Einheit."""
    text = f'({links}) - ({rechts})'
    f = lambda x: _wert(text, **buchstaben, x=x)
    seite = lambda x: abs(_wert(links, **buchstaben, x=x))
    null = lambda x, y: y == 0 or abs(y) < 1e-12 and (rechts == '0' or abs(y) < 1e-9 * seite(x))     # 2^-60 und 3^-60 sind beide winzig, aber nicht gleich
    n = round(fein * (bis - von))
    xs = [von + i / fein for i in range(n + 1)]
    ys, treffer = [f(x) for x in xs], []
    for i in range(n + 1):
        y = ys[i]
        if y is None:
            continue
        if null(xs[i], y):
            treffer.append(xs[i])
        elif i < n and ys[i + 1] is not None and not null(xs[i + 1], ys[i + 1]) and (y < 0) != (ys[i + 1] < 0):
            a, b, ya = xs[i], xs[i + 1], y
            for _ in range(90):
                m = (a + b) / 2
                ym = f(m)
                if ym is None:
                    break
                a, ya, b = (m, ym, b) if (ya < 0) == (ym < 0) else (a, ya, m)
            ym = f((a + b) / 2)
            if ym is not None and abs(ym) < 1e-6 * (1 + abs(y) + abs(ys[i + 1])):   # Polstelle: der Wert wird riesig statt null
                treffer.append((a + b) / 2)
    aus = []
    for x in treffer:
        r = round(x, 6)
        x = r if (y := f(r)) is not None and abs(y) < 1e-12 else x
        if not aus or x - aus[-1] > 1e-6:
            aus.append(x)
    return tuple(aus)


@functools.lru_cache(None)
def immer(bedingung, **namen):
    """Die Bedingung gilt für jedes x auf einem Raster."""
    return all(_wert(bedingung, x=i / 4, **namen) for i in range(-120, 121))


@functools.lru_cache(None)
def w(bedingung, x):
    return bool(_wert(bedingung, x=x))


@functools.lru_cache(None)
def d(term, x):
    return _wert(term, x=x) is not None


HILFEN = dict(next=next, los=los, immer=immer, w=w, d=d)


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


def L(links, rechts='0', D=None, **mehr):
    """pruefung einer Gleichung: Lösungsmenge, davor auf Wunsch die Definitionsmenge des Terms D."""
    m = f"menge(*los('{links}', '{rechts}'{''.join(f', {k}={v}' for k, v in mehr.items())}))"
    return f"""(bereich("d('{D}', x)"), {m})""" if D else m


def U(bedingung):
    """pruefung einer Ungleichung: Lösungsbereich durch Einsetzen."""
    return f"""bereich("w('{bedingung}', x)")"""


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def klammer(x, y, richtung, farbe=GRUEN, h=8):
    """Intervallgrenze wie in der Schreibweise: '[' oder ']' an der Stelle x."""
    s = 5 if richtung == '[' else -5
    return f'<path d="M{x + s:.1f} {y - h - 2}H{x:.1f}V{y + h - 4}H{x + s:.1f}" stroke="{farbe}" stroke-width="2.4" fill="none"/>'


def band(y, stuecke, X0, x0, x1):
    """Lösungsmenge auf einer Achse: (a, Grenze links, b, Grenze rechts); None heisst: läuft weiter."""
    aus, grenzen = '', [b for _, _, b, _ in stuecke]
    for a, l, b, r in stuecke:
        X = lambda x, X_=X0: X_(x) + (8 if x == a and a in grenzen else -8 if x == b and b in [g[0] for g in stuecke] else 0)   # Lücke bei einer einzelnen Stelle
        aus += strecke(X(x0 if a is None else a), y, X(x1 if b is None else b), y, GRUEN, 4)
        aus += (klammer(X(a), y, l) if a is not None else '') + (klammer(X(b), y, r) if b is not None else '')
    return aus


def skizze(alt, f, fenster, stuecke, stellen, einheit=(21, 15)):
    """Grober Graph (y-Werte gestaucht) mit der Lösungsmenge auf der x-Achse. stellen: (x, Text, dx), nur die Nullstellen, neben dem Graphen."""
    x0, x1, y0, y1 = fenster
    X, achse = (lambda x: 14 + (x - x0) * einheit[0]), 14 + y1 * einheit[1]
    return graph(alt, fenster, [dict(f=f, farbe=BLAU)], schritt=(1, 50), einheit=einheit, zahlen=False,
                 extra=band(achse, stuecke, X, x0, x1) + ''.join(schrift(X(x) + dx, achse + 20, text, SCHWARZ, 14) for x, text, dx in stellen))


def parabel_gerade():
    return schiebe(graph_frei('Graphen von f und g: eine nach unten geöffnete Parabel f und eine steigende Gerade g.', (-4, 6, -4, 6),
                 [dict(f=lambda x: -x * x / 2 + x + 4, name='f', bei=4.6, dx=14, dy=0), dict(f=lambda x: x / 2 + 1, name='g', bei=5.4, dx=2, dy=-10)],
                 einheit=(28, 28)),
                 ('−2', -12, -20, 0), ('4', 9, 0, 0), ('4', 0, -8, 1), ('1', 0, -8, 1))


def betraege():
    ex, ey, x0, x1, y1 = 23, 23, -5, 5, 6
    X = lambda x: 14 + (x - x0) * ex
    return schiebe(graph_frei('Ein nach oben geöffnetes V mit der Spitze (1 | 0) und ein nach unten geöffnetes V mit der Spitze (−2 | 5). Sie schneiden sich bei −3 und bei 2.',
                 (x0, x1, -2, y1), [dict(f=lambda x: abs(x - 1), farbe=BLAU), dict(f=lambda x: 5 - abs(x + 2), farbe=ORANGE)], [(-3, 4), (2, 1)],
                 einheit=(ex, ey), extra=band(14 + y1 * ey, [(-3, '[', 2, ']')], X, x0, x1)), ('3', 4, -4, 0), ('3', 3, -5, 1), ('1', 3, -5, 1))


def wurzel_gerade():
    ex, ey, x0, x1, y1 = 25, 25, -4, 5, 4
    X = lambda x: 14 + (x - x0) * ex
    return schiebe(graph_frei('Wurzelkurve, die bei −3 auf der x-Achse beginnt, und eine steigende Gerade. Sie schneiden sich bei 1.', (x0, x1, -3, y1),
                 [dict(f=lambda x: math.sqrt(x + 3), von=-3, farbe=BLAU), dict(f=lambda x: x + 1, farbe=ORANGE)], [(1, 2)],
                 einheit=(ex, ey), extra=band(14 + y1 * ey, [(-3, '[', 1, '[')], X, x0, x1)), ('−1', -9, -2, 0), ('1', 0, -7, 1))


def zahlengerade():
    X = lambda x: 26 + (x + 5) * 22
    y = 34
    return figur('Zahlengerade von −5 bis 9. Die Zahlen −3 und 7 sind markiert.', 360, 62, strecke(12, y, 348, y, SCHWARZ, 1.4, pfeil=True),
                 *[strecke(X(k), y - 5, X(k), y + 5, SCHWARZ, 1.2) for k in range(-5, 10)],
                 *[schrift(X(k), y + 22, str(k).replace('-', MINUS), SCHWARZ, 13) for k in range(-5, 10)],
                 *[kreis(X(k), y, 5.5, ORANGE, 1.8, ORANGE) for k in (-3, 7)])


AUFGABEN = [

 # ══ 2.2-1 Ungleichungen: Kern ═════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='2.2-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p11',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Zieht man auf beiden Seiten einer Ungleichung \(8\) ab, so dreht sich das Zeichen.', 'Falsch',
    r'Beide Seiten rücken auf dem Zahlenstrahl gleich weit nach links, die Reihenfolge bleibt. Beispiel: Aus \(3 \lt 5\) wird \(-5 \lt -3\). '
    r'Anders ist es, wenn man beide Seiten mit einer negativen Zahl multipliziert oder durch sie dividiert: Dann dreht sich das Zeichen.', '3 - 8 > 5 - 8'),
  t(r'Aus \(-6x \leq 30\) folgt \(x \geq -5\).', 'Richtig', r'Beide Seiten durch \(-6\) teilen und das Zeichen drehen: \(x \geq \frac{30}{-6} = -5\).',
    "gleichwertig('-6*x <= 30', 'x >= -5')", schein=[-5]),
  t(r'\(x^2 \gt 36\) und \(x \gt 6\) haben dieselbe Lösungsmenge.', 'Falsch', r'Auch negative Zahlen haben ein Quadrat über \(36\): \((-7)^2 = 49 \gt 36\), '
    r'aber \(-7\) ist nicht grösser als \(6\). Die Ungleichung \(x^2 \gt 36\) gilt für \(x \lt -6\) und für \(x \gt 6\).', "gleichwertig('x**2 > 36', 'x > 6')", schein=[-7, 7]),
  t('Ist ein Produkt aus zwei Faktoren negativ, so ist genau einer der beiden Faktoren negativ.', 'Richtig',
    'Zwei positive Faktoren geben ein positives Produkt, zwei negative auch. Negativ wird es nur mit verschiedenen Vorzeichen.',
    'all((p*q < 0) == ((p < 0) != (q < 0)) for p in (-2, 3) for q in (-5, 4))', schein=[1]),
 ]),

 dict(id='k2', kompetenz='2.2-1', stufe='kern', titel='Umformen und lösen', rechner=False, lernen='p11',
  auftrag='Löse die Ungleichung. Gib die Lösungsmenge als Intervall an.', teile=[
  t(r'\(5x + 8 \gt 3x - 4\)', r'\(\mathbb{L} = \left]-6; +\infty\right[\)', r'\(3x\) und \(8\) auf beiden Seiten abziehen, dann durch \(2\) teilen:\[ 2x \gt -12 \]\[ x \gt -6 \]',
    U('5*x + 8 > 3*x - 4')),
  t(r'\(7 - 3x \geq 19\)', r'\(\mathbb{L} = \left]-\infty; -4\right]\)', r'\(7\) abziehen:\[ -3x \geq 12 \]Durch \(-3\) teilen, das Zeichen dreht sich:\[ x \leq -4 \]', U('7 - 3*x >= 19')),
  t(r'\(\frac{x}{4} - \frac{x - 1}{3} \leq 1\)', r'\(\mathbb{L} = \left[-8; +\infty\right[\)',
    r'Mit dem Hauptnenner \(12\) multiplizieren. Er ist positiv, das Zeichen bleibt:\[ 3x - 4(x - 1) \leq 12 \]\[ -x + 4 \leq 12 \]\[ -x \leq 8 \]'
    r'Mit \(-1\) multiplizieren, das Zeichen dreht sich:\[ x \geq -8 \]', U('x/4 - (x - 1)/3 <= 1')),
  t(r'\(-5 \lt 2x + 1 \leq 9\)', r'\(\mathbb{L} = \left]-3; 4\right]\)', r'Das sind zwei Ungleichungen zugleich. Jeden Schritt an allen drei Stellen machen. \(1\) abziehen:'
    r'\[ -6 \lt 2x \leq 8 \]Durch \(2\) teilen:\[ -3 \lt x \leq 4 \]', U('-5 < 2*x + 1 <= 9')),
 ]),

 dict(id='k3', kompetenz='2.2-1', stufe='kern', titel='Zuordnen: Welche Zahlen passen?', rechner=False, lernen='p12',
  auftrag='Ordne jeder Ungleichung ihre Lösungsmenge zu. Jede Menge kommt einmal vor.',
  auswahl=[r'\(\mathbb{R}\)', r'\(\left]-8; 8\right[\)', r'\(\{8\}\)', r'\(\{\,\}\)', r'\(\left]-\infty; -8\right] \cup \left[8; +\infty\right[\)', r'\(\mathbb{R} \setminus \{-8\}\)'], teile=[
  t(r'\(x^2 \lt 64\)', r'\(\left]-8; 8\right[\)', r'Das Quadrat ist kleiner als \(64\), wenn \(x\) zwischen \(-8\) und \(8\) liegt.', "r'\\(\\left]-8; 8\\right[\\)' if gleichwertig('x**2 < 64', '-8 < x < 8') else ''"),
  t(r'\(x^2 \geq 64\)', r'\(\left]-\infty; -8\right] \cup \left[8; +\infty\right[\)', r'Das sind alle Zahlen ausserhalb von \(\left]-8; 8\right[\). Die Grenzen gehören dazu, denn \(8^2 = 64\).',
    "r'\\(\\left]-\\infty; -8\\right] \\cup \\left[8; +\\infty\\right[\\)' if gleichwertig('x**2 >= 64', 'x <= -8 or x >= 8') else ''", schein=[-8, 9]),
  t(r'\((x - 8)^2 \leq 0\)', r'\(\{8\}\)', r'Ein Quadrat ist nie negativ. Null ist es nur, wenn die Klammer null ist, also für \(x = 8\).',
    "r'\\(\\{8\\}\\)' if gleichwertig('(x - 8)**2 <= 0', 'x == 8') else ''", schein=[8]),
  t(r'\(x^2 + 64 \gt 0\)', r'\(\mathbb{R}\)', r'\(x^2\) ist mindestens \(0\), die linke Seite also mindestens \(64\). Jede Zahl ist Lösung.',
    "r'\\(\\mathbb{R}\\)' if gleichwertig('x**2 + 64 > 0', 'True') else ''"),
  t(r'\((x + 8)^2 \gt 0\)', r'\(\mathbb{R} \setminus \{-8\}\)', r'Ein Quadrat ist positiv, ausser es ist null. Das ist nur für \(x = -8\) der Fall. Alle anderen Zahlen sind Lösungen.',
    "r'\\(\\mathbb{R} \\setminus \\{-8\\}\\)' if gleichwertig('(x + 8)**2 > 0', 'x != -8') else ''", schein=[1, -8]),
  t(r'\(x^2 \lt -64\)', r'\(\{\,\}\)', r'\(x^2\) ist nie negativ, also nie kleiner als \(-64\). Es gibt keine Lösung.',
    "r'\\(\\{\\,\\}\\)' if gleichwertig('x**2 < -64', 'False') else ''"),
 ]),

 dict(id='k4', kompetenz='2.2-1', stufe='kern', titel='Mit einem Quadrat', rechner=False, lernen='p12',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^2 - 5x - 14 \lt 0\)', r'\(\mathbb{L} = \left]-2; 7\right[\)', r'Die linke Seite faktorisieren:\[ (x - 7)(x + 2) \lt 0 \]Die Nullstellen sind \(-2\) und \(7\). Die Parabel ist nach oben geöffnet '
    r'und liegt zwischen den Nullstellen unter der \(x\)-Achse.', U('x**2 - 5*x - 14 < 0'), schein=[-2, 7]),
  t(r'\(4x^2 \gt 20x\)', r'\(\mathbb{L} = \left]-\infty; 0\right[ \cup \left]5; +\infty\right[\)', r'Nicht durch \(x\) teilen, denn \(x\) kann negativ sein. Alles auf eine Seite bringen und ausklammern:'
    r'\[ 4x(x - 5) \gt 0 \]Die Nullstellen sind \(0\) und \(5\). Die Parabel ist nach oben geöffnet und liegt ausserhalb der Nullstellen über der \(x\)-Achse.', U('4*x**2 > 20*x')),
  t(r'\(x^2 + 4x + 9 \gt 0\)', r'\(\mathbb{L} = \left]-\infty; +\infty\right[\), also ganz \(\mathbb{R}\)', r'Diskriminante: \(4^2 - 4 \cdot 1 \cdot 9 = -20 \lt 0\). Es gibt keine Nullstelle. Die Parabel ist nach oben geöffnet und liegt '
    r'darum ganz über der \(x\)-Achse. Jede Zahl ist Lösung.', U('x**2 + 4*x + 9 > 0')),
 ]),

 dict(id='k5', kompetenz='2.2-1', stufe='kern', titel='Vom Bild zur Lösungsmenge', rechner=False, lernen='p12', bild=parabel_gerade(),
  auftrag=r'Das Bild zeigt die Graphen von \(f\) und \(g\). Lies die Lösungsmenge ab.', werte=dict(f='lambda x: -x**2/2 + x + 4', g='lambda x: x/2 + 1'), teile=[
  t(r'\(f(x) \gt g(x)\)', r'\(\mathbb{L} = \left]-2; 3\right[\)', r'Die Graphen schneiden sich bei \(x = -2\) und bei \(x = 3\). Dazwischen liegt die Parabel über der Geraden. '
    'Die Schnittstellen selbst gehören nicht dazu, dort sind beide Werte gleich.', U('-x**2/2 + x + 4 > x/2 + 1'), schein=[-2, 3]),
  t(r'\(f(x) \leq 0\)', r'\(\mathbb{L} = \left]-\infty; -2\right] \cup \left[4; +\infty\right[\)', r'Gesucht sind die Stellen, an denen die Parabel auf oder unter der \(x\)-Achse liegt. '
    r'Die Nullstellen sind \(-2\) und \(4\), aussen liegt die Parabel darunter.', U('-x**2/2 + x + 4 <= 0')),
  t(r'\(f(x) \geq 4\)', r'\(\mathbb{L} = [0; 2]\)', r'Auf der Höhe \(4\) liegt die Parabel bei \(x = 0\) und bei \(x = 2\). Dazwischen liegt sie höher.', U('-x**2/2 + x + 4 >= 4')),
 ]),

 dict(id='k6', kompetenz='2.2-1', stufe='kern', titel='Skizze und Lösungsmenge', rechner=False, lernen='p13', karo=60,
  auftrag='Skizziere grob den Graphen der linken Seite: Nullstellen und Vorzeichen genügen. Gib dann die Lösungsmenge in Intervallschreibweise an.', teile=[
  t(r'\((x + 5)(x - 1)(x - 4) \geq 0\)', r'\(\mathbb{L} = [-5; 1] \cup \left[4; +\infty\right[\)', r'Nullstellen: \(-5\), \(1\) und \(4\), alle einfach. In jedem Abschnitt die Vorzeichen der drei Faktoren bestimmen und multiplizieren:'
    + vztabelle([('x + 5', lambda x: x + 5), ('x − 1', lambda x: x - 1), ('x − 4', lambda x: x - 4)], [(-5, '−5'), (1, '1'), (4, '4')], '+')
    + skizze('Graph, der bei −5, 1 und 4 die x-Achse schneidet', lambda x: 0.07 * (x + 5) * (x - 1) * (x - 4), (-6, 5.5, -4, 5), [(-5, '[', 1, ']'), (4, '[', None, '')], [(-5, '−5', 12), (1, '1', -6), (4, '4', 11)])
    + r'Gesucht ist positiv oder null. Die Nullstellen gehören dazu.', U('(x + 5)*(x - 1)*(x - 4) >= 0'), platz=12),
  t(r'\((3 - x)(x + 4)^2 \gt 0\)', r'\(\mathbb{L} = \left]-\infty; -4\right[ \cup \left]-4; 3\right[\)', r'Bei der doppelten Nullstelle \(-4\) wechselt das Vorzeichen nicht: Das Quadrat ist nie negativ, der Graph berührt die Achse nur. '
    r'Es entscheidet \(3 - x\):' + vztabelle([('3 − x', lambda x: 3 - x), ('(x + 4)²', lambda x: (x + 4) ** 2)], [(-4, '−4'), (3, '3')], '+', streng=True)
    + skizze('Graph, der die x-Achse bei −4 berührt und bei 3 schneidet', lambda x: 0.07 * (3 - x) * (x + 4) ** 2, (-6, 5.5, -4, 5), [(None, '', -4, '['), (-4, ']', 3, '[')], [(-4, '−4', 0), (3, '3', -9)])
    + r'Bei \(-4\) ist das Produkt null. Diese Zahl erfüllt die Ungleichung nicht und wird ausgenommen.', U('(3 - x)*(x + 4)**2 > 0'), platz=12),
  t(r'\(-(2x - 5)(x + 1)^3 \geq 0\)', r'\(\mathbb{L} = [-1; 2.5]\)', r'Bei der dreifachen Nullstelle \(-1\) wechselt das Vorzeichen, denn \((x + 1)^3\) hat dasselbe Vorzeichen wie \(x + 1\). Das Minus davor zählt als Faktor:'
    + vztabelle([('−(2x − 5)', lambda x: 5 - 2 * x), ('(x + 1)³', lambda x: (x + 1) ** 3)], [(-1, '−1'), (2.5, '2.5')], '+')
    + skizze('Graph, der die x-Achse bei −1 flach und bei 2.5 steil schneidet und dazwischen darüber liegt', lambda x: -0.12 * (2 * x - 5) * (x + 1) ** 3, (-4, 5, -4, 5), [(-1, '[', 2.5, ']')], [(-1, '−1', 6), (2.5, '2.5', -14)])
    + 'Positiv oder null ist die linke Seite zwischen den Nullstellen.', U('-(2*x - 5)*(x + 1)**3 >= 0'), platz=12),
 ]),

 dict(id='k7', kompetenz='2.2-1', stufe='kern', titel='Höhere Potenzen', rechner=False, lernen='p13',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^3 \geq 7x^2\)', r'\(\mathbb{L} = \{0\} \cup \left[7; +\infty\right[\), also \(x = 0 \text{ oder } x \geq 7\)', r'\[ x^2(x - 7) \geq 0 \]\(x^2\) ist nie negativ. Für \(x \neq 0\) muss darum \(x - 7 \geq 0\) sein, also \(x \geq 7\). '
    r'Für \(x = 0\) ist die linke Seite null, das ist erlaubt.', '(None, ' + U('x**3 >= 7*x**2') + ')'),
  t(r'\(x^4 - 11x^2 + 18 \lt 0\)', r'\(\mathbb{L} = \left]-3; -\sqrt{2}\right[ \cup \left]\sqrt{2}; 3\right[\)', r'Die linke Seite ist quadratisch in \(x^2\):\[ (x^2 - 2)(x^2 - 9) \lt 0 \]Das Produkt ist negativ, wenn \(x^2\) zwischen \(2\) und \(9\) liegt:'
    r'\[ 2 \lt x^2 \lt 9 \]Der Betrag von \(x\) liegt also zwischen \(\sqrt{2}\) und \(3\). Das gibt ein Intervall rechts und eines links von null.', U('x**4 - 11*x**2 + 18 < 0')),
 ]),

 dict(id='k8', kompetenz='2.2-1', stufe='kern', titel='Mit einem Bruch', rechner=False, lernen='p14',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(\displaystyle \frac{x + 4}{x - 3} \lt 0\)', r'\(\mathbb{L} = \left]-4; 3\right[\)', r'Ein Bruch ist negativ, wenn Zähler und Nenner verschiedene Vorzeichen haben:'
    + vztabelle([('x + 4', lambda x: x + 4), ('x − 3', lambda x: x - 3)], [(-4, '−4'), (3, '3')], '-', (3,), streng=True) + r'Der Doppelstrich zeigt: Bei \(3\) ist der Bruch nicht definiert.', U('(x + 4)/(x - 3) < 0')),
  t(r'\(\displaystyle \frac{8}{x - 1} \geq 2\)', r'\(\mathbb{L} = \left]1; 5\right]\)', r'Nicht mit \(x - 1\) multiplizieren, das Vorzeichen ist unbekannt. Stattdessen alles auf eine Seite bringen und auf einen Bruch schreiben:'
    r'\[ \frac{8 - 2(x - 1)}{x - 1} \geq 0 \]\[ \frac{10 - 2x}{x - 1} \geq 0 \]' + vztabelle([('10 − 2x', lambda x: 10 - 2 * x), ('x − 1', lambda x: x - 1)], [(1, '1'), (5, '5')], '+', (1,))
    + r'Die Stelle \(5\) gehört dazu, dort ist der Bruch null. Die Stelle \(1\) gehört nicht dazu, dort ist der Nenner null.', U('8/(x - 1) >= 2')),
  t(r'\(\displaystyle \frac{10}{x + 3} \lt x\)', r'\(\mathbb{L} = \left]-5; -3\right[ \cup \left]2; +\infty\right[\)', r'Alles auf eine Seite, dann ein Bruch:\[ \frac{10 - x(x + 3)}{x + 3} \lt 0 \]\[ \frac{-(x^2 + 3x - 10)}{x + 3} \lt 0 \]'
    r'Mit \(-1\) multiplizieren, das Zeichen dreht sich. Dann faktorisieren:\[ \frac{(x + 5)(x - 2)}{x + 3} \gt 0 \]'
    + vztabelle([('x + 5', lambda x: x + 5), ('x − 2', lambda x: x - 2), ('x + 3', lambda x: x + 3)], [(-5, '−5'), (-3, '−3'), (2, '2')], '+', (-3,), streng=True)
    + r'Gesucht ist positiv. Die Stellen \(-5\) und \(2\) gehören nicht dazu, dort ist der Bruch null. Bei \(-3\) ist er nicht definiert.', U('10/(x + 3) < x')),
 ]),

 dict(id='k9', kompetenz='2.2-1', stufe='kern', titel='Ungleichungen mit Betrag', rechner=False, lernen='p9',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(|x - 6| \lt 2.5\)', r'\(\mathbb{L} = \left]3.5; 8.5\right[\)', r'\(|x - 6|\) ist der Abstand der Zahl \(x\) von \(6\). Er ist kleiner als \(2.5\):\[ 6 - 2.5 \lt x \lt 6 + 2.5 \]\[ 3.5 \lt x \lt 8.5 \]', U('abs(x - 6) < 2.5')),
  t(r'\(7 - |x + 1| \gt 3\)', r'\(\mathbb{L} = \left]-5; 3\right[\)', r'Zuerst den Betrag allein stellen:\[ -|x + 1| \gt -4 \]Mit \(-1\) multiplizieren, das Zeichen dreht sich:\[ |x + 1| \lt 4 \]'
    r'\(x\) ist weniger als \(4\) von \(-1\) entfernt:\[ -5 \lt x \lt 3 \]', U('7 - abs(x + 1) > 3')),
  t(r'\(|2x + 3| \geq 11\)', r'\(\mathbb{L} = \left]-\infty; -7\right] \cup \left[4; +\infty\right[\)', r'Der Term im Betrag ist mindestens \(11\) oder höchstens \(-11\).<br>Fall 1: \(2x + 3 \geq 11\), also \(x \geq 4\).<br>'
    r'Fall 2: \(2x + 3 \leq -11\), also \(2x \leq -14\) und \(x \leq -7\).', U('abs(2*x + 3) >= 11')),
 ]),

 dict(id='k10', kompetenz='2.2-1', stufe='kern', titel='Zeichnen und vergleichen', rechner=False, lernen='p12', karo=70,
  auftrag='Zeichne beide Seiten der Ungleichung als Graphen und lies die Lösungsmenge ab. Bestätige die Schnittstellen durch Einsetzen. Gleichungen mit Wurzel oder Betrag übst du bei 2.2-3 und 2.2-5.', teile=[
  t(r'\(|x - 1| \leq 5 - |x + 2|\)', r'\(\mathbb{L} = [-3; 2]\)', r'Links ein V mit der Spitze \((1 \mid 0)\), rechts ein umgekehrtes V mit der Spitze \((-2 \mid 5)\):' + betraege()
    + r'Das blaue V liegt zwischen den Schnittstellen \(-3\) und \(2\) unter dem orangen.<br>Einsetzen von \(-3\): \(|-3 - 1| = 4\) und \(5 - \left|-3 + 2\right| = 4\)<br>'
    r'Einsetzen von \(2\): \(|2 - 1| = 1\) und \(5 - |2 + 2| = 1\)', U('abs(x - 1) <= 5 - abs(x + 2)'), platz=8),
  t(r'\(\sqrt{x + 3} \gt x + 1\)', r'\(\mathbb{L} = \left[-3; 1\right[\)', r'Die Wurzelkurve beginnt bei \((-3 \mid 0)\), denn die Wurzel ist nur für \(x \geq -3\) definiert:' + wurzel_gerade()
    + r'Schnittstelle bei \(x = 1\): \(\sqrt{1 + 3} = 2\) und \(1 + 1 = 2\). Links davon liegt die Wurzelkurve über der Geraden, aber erst ab \(-3\).<br>'
    r'Rechnet man die Schnittstelle durch Quadrieren aus, so entsteht \(x^2 + x - 2 = 0\) mit den Kandidaten \(1\) und \(-2\). Der zweite ist eine Scheinlösung: Links steht \(1\), rechts \(-1\).',
    U('sqrt(x + 3) > x + 1'), platz=8, schein=[1]),
 ]),

 # ══ 2.2-2 Potenzgleichungen: Kern ═════════════════════════════════════════════════════════════════
 dict(id='k11', kompetenz='2.2-2', stufe='kern', titel='Gerade und ungerade Exponenten', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^3 + 125 = 0\)', r'\(\mathbb{L} = \{-5\}\)', r'\[ x^3 = -125 \]Der Exponent ist ungerade, es gibt genau eine Lösung, und sie ist negativ: \((-5)^3 = -125\).', L('x**3 + 125')),
  t(r'\(5 - 2x^6 = 7\)', r'\(\mathbb{L} = \{\,\}\)', r'\[ -2x^6 = 2 \]\[ x^6 = -1 \]Eine Potenz mit geradem Exponenten ist nie negativ. Es gibt keine Lösung.', L('5 - 2*x**6', '7')),
  t(r'\(\frac{1}{2}x^4 - 7 = 11\)', r'\(\mathbb{L} = \{-\sqrt{6}; \sqrt{6}\}\)', r'Die Potenz allein stellen:\[ \frac{1}{2}x^4 = 18 \]\[ x^4 = 36 \]Der Exponent ist gerade, darum gibt es zwei Lösungen:\[ x = \pm\sqrt[4]{36} \]'
    r'Vereinfachen: \(\sqrt[4]{36} = \sqrt{\sqrt{36}} = \sqrt{6}\)', L('x**4/2 - 7', '11')),
 ]),

 dict(id='k12', kompetenz='2.2-2', stufe='kern', titel='Eine Klammer mit Exponent', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge, ohne die Klammer auszumultiplizieren.', teile=[
  t(r'\((x - 4)^3 = 27\)', r'\(\mathbb{L} = \{7\}\)', r'Die dritte Wurzel ziehen, der Exponent ist ungerade:\[ x - 4 = 3 \]\[ x = 7 \]', L('(x - 4)**3', '27')),
  t(r'\((2x + 1)^4 = 81\)', r'\(\mathbb{L} = \{-2; 1\}\)', r'Der Exponent ist gerade. Die Klammer kann \(3\) oder \(-3\) sein:<br>\(2x + 1 = 3\) gibt \(x = 1\).<br>\(2x + 1 = -3\) gibt \(x = -2\).', L('(2*x + 1)**4', '81')),
  t(r'\((x^2 - 10)^2 = 36\)', r'\(\mathbb{L} = \{-4; -2; 2; 4\}\)', r'Die Klammer ist \(6\) oder \(-6\):<br>\(x^2 - 10 = 6\) gibt \(x^2 = 16\), also \(x = \pm 4\).<br>\(x^2 - 10 = -6\) gibt \(x^2 = 4\), also \(x = \pm 2\).',
    L('(x**2 - 10)**2', '36')),
 ]),

 dict(id='k13', kompetenz='2.2-2', stufe='kern', titel='Ungewohnte Exponenten', rechner=False, lernen='p1',
  auftrag=r'Bestimme \(x\). Es gilt \(x \gt 0\).', teile=[
  t(r'\(x^{-3} = \frac{1}{64}\)', r'\(x = 4\)', r'Ein negativer Exponent bedeutet den Kehrwert:\[ \frac{1}{x^3} = \frac{1}{64} \]\[ x^3 = 64 \]\[ x = 4 \]', "los('x**-3', '1/64', 0)[0]"),
  t(r'\(x^{\frac{3}{2}} = 27\)', r'\(x = 9\)', r'Beide Seiten mit \(\frac{2}{3}\) potenzieren, dann bleibt links \(x^1\):\[ x = 27^{\frac{2}{3}} = \left(\sqrt[3]{27}\right)^2 = 9 \]', "los('x**1.5', '27', 0)[0]"),
  t(r'\(5x^{-\frac{2}{3}} = 20\)', r'\(x = \frac{1}{8}\)', r'Zuerst durch \(5\) teilen:\[ x^{-\frac{2}{3}} = 4 \]Mit dem Kehrwert \(-\frac{3}{2}\) potenzieren:\[ x = 4^{-\frac{3}{2}} = \frac{1}{\left(\sqrt{4}\right)^3} = \frac{1}{8} \]',
    "los('5*x**(-2/3)', '20', 0, 9)[0]"),
 ]),

 # ══ 2.2-3 Wurzel- und Bruchgleichungen: Kern ══════════════════════════════════════════════════════
 dict(id='k14', kompetenz='2.2-3', stufe='kern', titel='Zuordnen: Welche Lösungsmenge?', rechner=False, lernen='p2',
  auftrag='Ordne jeder Gleichung ihre Lösungsmenge zu. Eine Menge bleibt übrig.',
  auswahl=[r'\(\{36\}\)', r'\(\{-36\}\)', r'\(\{6\}\)', r'\(\{-6; 6\}\)', r'\(\{0; 36\}\)', r'\(\{\,\}\)'], teile=[
  t(r'\(3 - \sqrt{x} = -3\)', r'\(\{36\}\)', r'Die Wurzel allein stellen: \(\sqrt{x} = 6\). Quadrieren gibt \(x = 36\). Probe: \(3 - \sqrt{36} = -3\)', "r'\\(\\{36\\}\\)' if los('3 - sqrt(x)', '-3') == (36,) else ''", schein=[36]),
  t(r'\(\sqrt{x} + 6 = 0\)', r'\(\{\,\}\)', r'Umgeformt heisst die Gleichung \(\sqrt{x} = -6\). Eine Wurzel ist nie negativ, es gibt keine Lösung.', "r'\\(\\{\\,\\}\\)' if los('sqrt(x) + 6', '0') == () else ''", schein=[36]),
  t(r'\(\sqrt{-4x} = 12\)', r'\(\{-36\}\)', r'Quadrieren gibt \(-4x = 144\), also \(x = -36\). Der Radikand ist dann \(-4 \cdot (-36) = 144\), das ist erlaubt.', "r'\\(\\{-36\\}\\)' if los('sqrt(-4*x)', '12') == (-36,) else ''", schein=[-36]),
  t(r'\(\sqrt{x^2} = 6\)', r'\(\{-6; 6\}\)', r'\(x^2 = 36\) hat die Lösungen \(6\) und \(-6\). Beide erfüllen die Gleichung, denn \(\sqrt{(-6)^2} = 6\).', "r'\\(\\{-6; 6\\}\\)' if los('sqrt(x**2)', '6') == (-6, 6) else ''", schein=[6, -6]),
  t(r'\(6\sqrt{x} = x\)', r'\(\{0; 36\}\)', r'Quadrieren:\[ 36x = x^2 \]\[ x(x - 36) = 0 \]Probe: \(6\sqrt{0} = 0\) und \(6\sqrt{36} = 36\). Teilt man durch \(\sqrt{x}\), so geht die Lösung \(0\) verloren.',
    "r'\\(\\{0; 36\\}\\)' if los('6*sqrt(x)', 'x') == (0, 36) else ''", schein=[0, 36]),
 ]),

 dict(id='k15', kompetenz='2.2-3', stufe='kern', titel='Eine Wurzel', rechner=False, lernen='p2',
  auftrag=r'Bestimme zuerst die Definitionsmenge \(\mathbb{D}\), dann die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\sqrt{3x - 5} = 4\)', r'\(\mathbb{D} = \left[\frac{5}{3}; +\infty\right[\), \(\mathbb{L} = \{7\}\)', r'\(3x - 5 \geq 0\) gibt \(x \geq \frac{5}{3}\). Quadrieren:\[ 3x - 5 = 16 \]\[ x = 7 \]Probe: \(\sqrt{16} = 4\)',
    L('sqrt(3*x - 5)', '4', 'sqrt(3*x - 5)')),
  t(r'\(\sqrt{2x + 9} + 6 = 3\)', r'\(\mathbb{D} = \left[-4.5; +\infty\right[\), \(\mathbb{L} = \{\,\}\)', r'\(2x + 9 \geq 0\) gibt \(x \geq -4.5\). Die Wurzel allein stellen:\[ \sqrt{2x + 9} = -3 \]Eine Wurzel ist nie negativ, es gibt keine Lösung. '
    r'Wer trotzdem quadriert, erhält \(x = 0\), und die Probe zeigt \(3 + 6 \neq 3\).', L('sqrt(2*x + 9) + 6', '3', 'sqrt(2*x + 9)'), schein=[0]),
  t(r'\(5\sqrt{x - 2} - 4 = 2\sqrt{x - 2} + 5\)', r'\(\mathbb{D} = \left[2; +\infty\right[\), \(\mathbb{L} = \{11\}\)', r'\(x - 2 \geq 0\) gibt \(x \geq 2\). Beide Seiten enthalten dieselbe Wurzel, also zusammenfassen:'
    r'\[ 3\sqrt{x - 2} = 9 \]\[ \sqrt{x - 2} = 3 \]\[ x - 2 = 9 \]\[ x = 11 \]Probe: \(5 \cdot 3 - 4 = 11\) und \(2 \cdot 3 + 5 = 11\)', L('5*sqrt(x - 2) - 4', '2*sqrt(x - 2) + 5', 'sqrt(x - 2)')),
  t(r'\(\sqrt{x^2 - 36} = 8\)', r'\(\mathbb{D} = \left]-\infty; -6\right] \cup \left[6; +\infty\right[\), \(\mathbb{L} = \{-10; 10\}\)', r'\(x^2 \geq 36\) gilt ausserhalb von \(-6\) und \(6\), die Grenzen eingeschlossen. Quadrieren:\[ x^2 - 36 = 64 \]\[ x^2 = 100 \]\[ x = \pm 10 \]'
    r'Beide Zahlen gehören zu \(\mathbb{D}\). Probe: \(\sqrt{100 - 36} = 8\)', L('sqrt(x**2 - 36)', '8', 'sqrt(x**2 - 36)')),
 ]),

 dict(id='k16', kompetenz='2.2-3', stufe='kern', titel='Rechts steht auch x', rechner=False, lernen='p2',
  auftrag='Bestimme die Lösungsmenge und mach mit jedem Kandidaten die Probe.', teile=[
  t(r'\(\sqrt{2x + 15} = x\)', r'\(\mathbb{L} = \{5\}\)', r'Quadrieren und ordnen:\[ x^2 - 2x - 15 = 0 \]\[ (x - 5)(x + 3) = 0 \]Probe mit \(5\): \(\sqrt{25} = 5\), stimmt.<br>Probe mit \(-3\): \(\sqrt{9} = 3 \neq -3\), Scheinlösung.', L('sqrt(2*x + 15)', 'x'), schein=[-3]),
  t(r'\(x - \sqrt{3x - 2} = 4\)', r'\(\mathbb{L} = \{9\}\)', r'Die Wurzel allein stellen, dann quadrieren:\[ x - 4 = \sqrt{3x - 2} \]\[ x^2 - 8x + 16 = 3x - 2 \]\[ x^2 - 11x + 18 = 0 \]\[ (x - 2)(x - 9) = 0 \]'
    r'Probe mit \(9\): \(9 - \sqrt{25} = 4\), stimmt.<br>Probe mit \(2\): \(2 - \sqrt{4} = 0 \neq 4\), Scheinlösung.', L('x - sqrt(3*x - 2)', '4'), schein=[2]),
  t(r'\(\sqrt{7x - 13} = x - 1\)', r'\(\mathbb{L} = \{2; 7\}\)', r'Quadrieren:\[ 7x - 13 = x^2 - 2x + 1 \]\[ x^2 - 9x + 14 = 0 \]\[ (x - 2)(x - 7) = 0 \]Probe mit \(2\): \(\sqrt{1} = 1\) und \(2 - 1 = 1\), stimmt.<br>'
    r'Probe mit \(7\): \(\sqrt{36} = 6\) und \(7 - 1 = 6\), stimmt.', L('sqrt(7*x - 13)', 'x - 1')),
  t(r'\(x + \sqrt{4x - 7} = 1\)', r'\(\mathbb{L} = \{\,\}\)', r'Die Wurzel allein stellen, dann quadrieren:\[ \sqrt{4x - 7} = 1 - x \]\[ 4x - 7 = 1 - 2x + x^2 \]\[ x^2 - 6x + 8 = 0 \]\[ (x - 2)(x - 4) = 0 \]Probe mit \(2\): \(2 + \sqrt{1} = 3 \neq 1\)<br>Probe mit \(4\): \(4 + \sqrt{9} = 7 \neq 1\)<br>'
    'Beide Kandidaten sind Scheinlösungen.', L('x + sqrt(4*x - 7)', '1'), schein=[2, 4]),
 ]),

 dict(id='k17', kompetenz='2.2-3', stufe='kern', titel='Zwei Wurzeln', rechner=False, lernen='p2',
  auftrag='Bestimme die Lösungsmenge und mach die Probe.', teile=[
  t(r'\(\sqrt{5x - 2} = \sqrt{2x + 7}\)', r'\(\mathbb{L} = \{3\}\)', r'Quadrieren entfernt beide Wurzeln auf einmal:\[ 5x - 2 = 2x + 7 \]\[ 3x = 9 \]\[ x = 3 \]Probe: \(\sqrt{13} = \sqrt{13}\)', L('sqrt(5*x - 2)', 'sqrt(2*x + 7)')),
  t(r'\(\sqrt{x + 2} \cdot \sqrt{x - 3} = 6\)', r'\(\mathbb{L} = \{7\}\)', r'Beide Wurzeln sind definiert für \(x \geq 3\). Quadrieren:\[ (x + 2)(x - 3) = 36 \]\[ x^2 - x - 42 = 0 \]\[ (x - 7)(x + 6) = 0 \]'
    r'\(-6\) gehört nicht zur Definitionsmenge. Probe mit \(7\): \(\sqrt{9} \cdot \sqrt{4} = 6\)', L('sqrt(x + 2)*sqrt(x - 3)', '6'), schein=[-6]),
  t(r'\(\sqrt{x + 11} - \sqrt{x + 4} = 1\)', r'\(\mathbb{L} = \{5\}\)', r'Auf jede Seite eine Wurzel, dann quadrieren (rechts mit der binomischen Formel):\[ \sqrt{x + 11} = 1 + \sqrt{x + 4} \]\[ x + 11 = 1 + 2\sqrt{x + 4} + x + 4 \]'
    r'Die übrige Wurzel allein stellen und nochmals quadrieren:\[ 2\sqrt{x + 4} = 6 \]\[ x + 4 = 9 \]\[ x = 5 \]Probe: \(\sqrt{16} - \sqrt{9} = 1\)', L('sqrt(x + 11) - sqrt(x + 4)', '1')),
  t(r'\(\sqrt{3x - 5} - \sqrt{x + 7} = 2\)', r'\(\mathbb{L} = \{18\}\)', r'Auf jede Seite eine Wurzel, dann quadrieren:\[ \sqrt{3x - 5} = 2 + \sqrt{x + 7} \]\[ 3x - 5 = 4 + 4\sqrt{x + 7} + x + 7 \]Die übrige Wurzel allein stellen und durch \(2\) teilen:\[ 2x - 16 = 4\sqrt{x + 7} \]\[ x - 8 = 2\sqrt{x + 7} \]Zum zweiten Mal quadrieren:'
    r'\[ x^2 - 16x + 64 = 4x + 28 \]\[ x^2 - 20x + 36 = 0 \]\[ (x - 2)(x - 18) = 0 \]Probe mit \(18\): \(\sqrt{49} - \sqrt{25} = 2\), stimmt.<br>Probe mit \(2\): \(\sqrt{1} - \sqrt{9} = -2 \neq 2\), Scheinlösung.', L('sqrt(3*x - 5) - sqrt(x + 7)', '2'), schein=[2]),
 ]),

 dict(id='k18', kompetenz='2.2-3', stufe='kern', titel='Noch mehr Wurzeln', rechner=False, lang=True, lernen='p2',
  auftrag='Bestimme die Lösungsmenge und mach die Probe.', teile=[
  t(r'\(\sqrt{2x - 7 - \sqrt{5x + 1}} = 1\)', r'\(\mathbb{L} = \{7\}\)', r'Quadrieren entfernt die äussere Wurzel. Dann die innere allein stellen und wieder quadrieren:\[ 2x - 7 - \sqrt{5x + 1} = 1 \]\[ 2x - 8 = \sqrt{5x + 1} \]\[ 4x^2 - 32x + 64 = 5x + 1 \]\[ 4x^2 - 37x + 63 = 0 \]'
    r'\[ x = \frac{37 \pm \sqrt{361}}{8} = \frac{37 \pm 19}{8} \]Kandidaten: \(7\) und \(\frac{9}{4}\).<br>Probe mit \(7\): \(\sqrt{14 - 7 - \sqrt{36}} = \sqrt{1} = 1\), stimmt.<br>'
    r'Für \(\frac{9}{4}\) ist \(2x - 8\) negativ, das kann keine Wurzel sein: Scheinlösung.', L('sqrt(2*x - 7 - sqrt(5*x + 1))', '1'), schein=[2.25]),
  t(r'\(\sqrt{2x + \sqrt{x + 5}} = \sqrt{x + 1}\)', r'\(\mathbb{L} = \{-1\}\)', r'Quadrieren entfernt die äusseren Wurzeln:\[ 2x + \sqrt{x + 5} = x + 1 \]Die übrige Wurzel allein stellen und nochmals quadrieren:\[ \sqrt{x + 5} = 1 - x \]\[ x + 5 = 1 - 2x + x^2 \]\[ x^2 - 3x - 4 = 0 \]\[ (x - 4)(x + 1) = 0 \]'
    r'Probe mit \(-1\): links \(\sqrt{-2 + \sqrt{4}} = 0\), rechts \(\sqrt{0} = 0\), stimmt.<br>Probe mit \(4\): links \(\sqrt{8 + \sqrt{9}} = \sqrt{11}\), rechts \(\sqrt{5}\), Scheinlösung.',
    L('sqrt(2*x + sqrt(x + 5))', 'sqrt(x + 1)'), schein=[4]),
  t(r'\(\sqrt{x - 2} + \sqrt{x + 3} = \sqrt{3x + 7}\)', r'\(\mathbb{L} = \{6\}\)', r'Alle Wurzeln sind definiert für \(x \geq 2\). Quadrieren, links mit der binomischen Formel:\[ x - 2 + 2\sqrt{(x - 2)(x + 3)} + x + 3 = 3x + 7 \]\[ 2\sqrt{x^2 + x - 6} = x + 6 \]'
    r'\[ 4(x^2 + x - 6) = x^2 + 12x + 36 \]\[ 3x^2 - 8x - 60 = 0 \]\[ x = \frac{8 \pm \sqrt{784}}{6} = \frac{8 \pm 28}{6} \]\(x = 6\) oder \(x = -\frac{10}{3}\). Die negative Zahl gehört nicht zur Definitionsmenge.<br>'
    r'Probe mit \(6\): \(\sqrt{4} + \sqrt{9} = 5\) und \(\sqrt{25} = 5\)', L('sqrt(x - 2) + sqrt(x + 3)', 'sqrt(3*x + 7)'), schein=[-10 / 3]),
 ]),

 dict(id='k19', kompetenz='2.2-3', stufe='kern', titel='Mehrmals dieselbe Wurzel', rechner=False, lernen='p2',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x - 3\sqrt{x} = 10\)', r'\(\mathbb{L} = \{25\}\)', r'Mit \(u = \sqrt{x}\) ist \(x = u^2\):\[ u^2 - 3u - 10 = 0 \]\[ (u - 5)(u + 2) = 0 \]\(u = -2\) fällt weg, denn eine Wurzel ist nie negativ. Aus \(\sqrt{x} = 5\) folgt \(x = 25\). Probe: \(25 - 3 \cdot 5 = 10\)',
    L('x - 3*sqrt(x)', '10'), werte=dict(u=['5', '-2'])),
  t(r'\(\displaystyle \frac{18}{\sqrt{x}} = \sqrt{x} + 3\)', r'\(\mathbb{L} = \{9\}\)', r'Definiert für \(x \gt 0\). Mit \(u = \sqrt{x}\) und mal \(u\):\[ 18 = u^2 + 3u \]\[ u^2 + 3u - 18 = 0 \]\[ (u - 3)(u + 6) = 0 \]\(u = -6\) fällt weg. Aus \(\sqrt{x} = 3\) folgt \(x = 9\). '
    r'Probe: \(\frac{18}{3} = 6\) und \(3 + 3 = 6\)', L('18/sqrt(x)', 'sqrt(x) + 3'), werte=dict(u=['3', '-6'])),
  t(r'\(\displaystyle \sqrt{x^2 - 9} + \frac{20}{\sqrt{x^2 - 9}} = 9\)', r'\(\mathbb{L} = \{-\sqrt{34}; -5; 5; \sqrt{34}\}\)', r'Definiert für \(x \lt -3\) und für \(x \gt 3\), denn die Wurzel steht im Nenner. Mit \(u = \sqrt{x^2 - 9}\) und mal \(u\):\[ u^2 + 20 = 9u \]\[ u^2 - 9u + 20 = 0 \]\[ (u - 4)(u - 5) = 0 \]Beide Werte sind positiv und damit möglich.<br>'
    r'\(\sqrt{x^2 - 9} = 4\) gibt \(x^2 = 25\), also \(x = \pm 5\).<br>\(\sqrt{x^2 - 9} = 5\) gibt \(x^2 = 34\), also \(x = \pm\sqrt{34}\).<br>Probe: \(4 + \frac{20}{4} = 9\) und \(5 + \frac{20}{5} = 9\)', L('sqrt(x**2 - 9) + 20/sqrt(x**2 - 9)', '9'), werte=dict(u=['4', '5'])),
 ]),

 dict(id='k20', kompetenz='2.2-3', stufe='kern', titel='Unbekannte im Nenner', rechner=False, lernen='p3',
  auftrag='Notiere, welche Zahlen nicht erlaubt sind. Bestimme dann die Lösungsmenge.', teile=[
  t(r'\(\displaystyle \frac{7}{x + 2} = \frac{3}{x - 2}\)', r'\(\mathbb{L} = \{5\}\)', r'Nicht erlaubt sind \(-2\) und \(2\). Mit \((x + 2)(x - 2)\) multiplizieren:\[ 7(x - 2) = 3(x + 2) \]\[ 4x = 20 \]\[ x = 5 \]Probe: \(\frac{7}{7} = 1\) und \(\frac{3}{3} = 1\)', L('7/(x + 2)', '3/(x - 2)')),
  t(r'\(\displaystyle \frac{5}{3x} - \frac{1}{2x} = \frac{7}{12}\)', r'\(\mathbb{L} = \{2\}\)', r'Nicht erlaubt ist \(0\). Der Hauptnenner ist \(12x\):\[ 20 - 6 = 7x \]\[ x = 2 \]Probe: \(\frac{5}{6} - \frac{1}{4} = \frac{10 - 3}{12} = \frac{7}{12}\)', L('5/(3*x) - 1/(2*x)', '7/12')),
  t(r'\(\displaystyle \frac{2x}{x - 3} + 1 = \frac{6}{x - 3}\)', r'\(\mathbb{L} = \{\,\}\)', r'Nicht erlaubt ist \(3\). Mit \(x - 3\) multiplizieren, auch die \(1\):\[ 2x + x - 3 = 6 \]\[ 3x = 9 \]\[ x = 3 \]'
    r'Für \(3\) ist der Nenner null. Der einzige Kandidat ist eine Scheinlösung.', L('2*x/(x - 3) + 1', '6/(x - 3)'), schein=[3]),
  t(r'\(\displaystyle \frac{x - 1}{x + 4} = \frac{x + 2}{x + 10}\)', r'\(\mathbb{L} = \{6\}\)', r'Nicht erlaubt sind \(-4\) und \(-10\). Mit beiden Nennern multiplizieren:\[ (x - 1)(x + 10) = (x + 2)(x + 4) \]\[ x^2 + 9x - 10 = x^2 + 6x + 8 \]Das Quadrat fällt weg:'
    r'\[ 3x = 18 \]\[ x = 6 \]Probe: \(\frac{5}{10} = \frac{8}{16}\)', L('(x - 1)/(x + 4)', '(x + 2)/(x + 10)')),
 ]),

 dict(id='k21', kompetenz='2.2-3', stufe='kern', titel='Brüche und ein Quadrat', rechner=False, lernen='p4',
  auftrag='Notiere, welche Zahlen nicht erlaubt sind. Bestimme dann die Lösungsmenge.', teile=[
  t(r'\(\displaystyle \frac{6}{x + 1} + \frac{2}{x - 2} = 1\)', r'\(\mathbb{L} = \{1; 8\}\)', r'Nicht erlaubt sind \(-1\) und \(2\). Mit \((x + 1)(x - 2)\) multiplizieren:\[ 6(x - 2) + 2(x + 1) = (x + 1)(x - 2) \]\[ 8x - 10 = x^2 - x - 2 \]\[ x^2 - 9x + 8 = 0 \]\[ (x - 1)(x - 8) = 0 \]'
    r'Beide Zahlen sind erlaubt.<br>Probe: \(\frac{6}{2} + \frac{2}{-1} = 1\) und \(\frac{6}{9} + \frac{2}{6} = 1\)', L('6/(x + 1) + 2/(x - 2)', '1')),
  t(r'\(\displaystyle \frac{2x}{x - 3} - \frac{x + 2}{x} = \frac{18}{x^2 - 3x}\)', r'\(\mathbb{L} = \{-4\}\)', r'Der letzte Nenner ist \(x(x - 3)\), das ist auch der Hauptnenner. Nicht erlaubt sind \(0\) und \(3\).\[ 2x^2 - (x + 2)(x - 3) = 18 \]\[ 2x^2 - x^2 + x + 6 = 18 \]\[ x^2 + x - 12 = 0 \]\[ (x - 3)(x + 4) = 0 \]'
    r'\(3\) ist nicht erlaubt und fällt weg. Probe mit \(-4\): \(\frac{-8}{-7} - \frac{-2}{-4} = \frac{8}{7} - \frac{1}{2} = \frac{9}{14}\) und \(\frac{18}{28} = \frac{9}{14}\)', L('2*x/(x - 3) - (x + 2)/x', '18/(x**2 - 3*x)'), schein=[3]),
  t(r'\(\displaystyle \frac{x}{2x - 6} + \frac{1}{x} = \frac{1}{x^2 - 3x}\)', r'\(\mathbb{L} = \{-4; 2\}\)', r'Die Nenner zerlegen: \(2(x - 3)\), \(x\) und \(x(x - 3)\). Nicht erlaubt sind \(0\) und \(3\). Der Hauptnenner ist \(2x(x - 3)\):'
    r'\[ x^2 + 2(x - 3) = 2 \]\[ x^2 + 2x - 8 = 0 \]\[ (x + 4)(x - 2) = 0 \]Beide Zahlen sind erlaubt.<br>Probe mit \(2\): \(\frac{2}{-2} + \frac{1}{2} = -\frac{1}{2}\) und \(\frac{1}{4 - 6} = -\frac{1}{2}\)<br>Probe mit \(-4\): \(\frac{-4}{-14} - \frac{1}{4} = \frac{1}{28}\) und \(\frac{1}{16 + 12} = \frac{1}{28}\)', L('x/(2*x - 6) + 1/x', '1/(x**2 - 3*x)')),
 ]),

 # ══ 2.2-4 Exponential- und Logarithmusgleichungen: Kern ═══════════════════════════════════════════
 dict(id='k22', kompetenz='2.2-4', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p5',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Aus \(2^x + 2^3 = 2^{10}\) folgt \(x + 3 = 10\).', 'Falsch', r'Exponenten vergleichen darf man nur, wenn auf jeder Seite eine einzige Potenz steht. Hier steht links eine Summe. Einsetzen von \(7\): \(2^7 + 2^3 = 136\), aber \(2^{10} = 1024\).',
    "len(los('2**x + 2**3', '2**10')) == 1 and gleich(los('2**x + 2**3', '2**10')[0] + 3, 10)"),
  t(r'Die Lösung von \(5^x = 0.04\) ist negativ.', 'Richtig', r'Für \(x \geq 0\) ist \(5^x \geq 1\). Kleine Werte gibt es nur mit negativem Exponenten: \(0.04 = \frac{1}{25} = 5^{-2}\).', "los('5**x', '0.04')[0] < 0", schein=[0]),
  t(r'\(\log_2(x) = -3\) hat keine Lösung.', 'Falsch', r'Negativ darf der Wert des Logarithmus sein, nur das Argument nicht: \(x = 2^{-3} = \frac{1}{8}\).', "len(los('log(2, x)', '-3')) == 0", schein=[0.125]),
  t(r'\(4^x = -16\) hat die Lösung \(-2\).', 'Falsch', r'Einsetzen von \(-2\): \(4^{-2} = \frac{1}{16}\). Ein negativer Exponent gibt den Kehrwert, kein negatives Vorzeichen. Eine Potenz mit positiver Basis ist immer positiv, darum gibt es keine Lösung.',
    "los('4**x', '-16') == (-2,)", terme=False),
 ]),

 dict(id='k23', kompetenz='2.2-4', stufe='kern', titel='Exponent gesucht', rechner=False, lernen='p5',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(6^{2x - 7} = 1\)', r'\(\mathbb{L} = \{3.5\}\)', r'\(1 = 6^0\), also ist der Exponent null:\[ 2x - 7 = 0 \]\[ x = 3.5 \]', L('6**(2*x - 7)', '1')),
  t(r'\(9^x = 27\)', r'\(\mathbb{L} = \left\{\frac{3}{2}\right\}\)', r'\(9\) und \(27\) sind Potenzen von \(3\):\[ 3^{2x} = 3^3 \]\[ 2x = 3 \]\[ x = \frac{3}{2} \]', L('9**x', '27')),
  t(r'\(2 \cdot \left(\frac{1}{5}\right)^x = 250\)', r'\(\mathbb{L} = \{-3\}\)', r'Zuerst durch \(2\) teilen, dann die Basis \(5\) verwenden:\[ \left(\frac{1}{5}\right)^x = 125 \]\[ 5^{-x} = 5^3 \]\[ x = -3 \]', L('2*(1/5)**x', '250')),
 ]),

 dict(id='k24', kompetenz='2.2-4', stufe='kern', titel='Versteckte Verwandtschaft', rechner=False, lernen='p5',
  auftrag=r'Bestimme die Lösungsmenge. In e) ist \(x\) eine natürliche Zahl ab \(2\).', teile=[
  t(r'\(16^{x - 1} = 8^{x + 2}\)', r'\(\mathbb{L} = \{10\}\)', r'Beide Seiten zur Basis \(2\):\[ 2^{4(x - 1)} = 2^{3(x + 2)} \]\[ 4x - 4 = 3x + 6 \]\[ x = 10 \]', L('16**(x - 1)', '8**(x + 2)')),
  t(r'\(\sqrt[3]{7^x} \cdot 7^{2x} = \frac{1}{49}\)', r'\(\mathbb{L} = \left\{-\frac{6}{7}\right\}\)', r'Die Wurzel als Bruch im Exponenten schreiben, dann die Exponenten addieren:\[ 7^{\frac{x}{3} + 2x} = 7^{-2} \]\[ \frac{7x}{3} = -2 \]\[ x = -\frac{6}{7} \]',
    L('wurzel(3, 7**x)*7**(2*x)', '1/49')),
  t(r'\(2^{x - 3} \cdot 5^{x - 3} = 0.01^x\)', r'\(\mathbb{L} = \{1\}\)', r'Links sind die Exponenten gleich, darum darf man die Basen multiplizieren. Rechts ist \(0.01 = 10^{-2}\):\[ 10^{x - 3} = 10^{-2x} \]\[ x - 3 = -2x \]\[ x = 1 \]', L('2**(x - 3)*5**(x - 3)', '0.01**x')),
  t(r'\(2^{x^2} = 4^{x + 4}\)', r'\(\mathbb{L} = \{-2; 4\}\)', r'\[ 2^{x^2} = 2^{2(x + 4)} \]\[ x^2 = 2x + 8 \]\[ x^2 - 2x - 8 = 0 \]\[ (x - 4)(x + 2) = 0 \]', L('2**(x**2)', '4**(x + 4)', von=-20, bis=20)),
  t(r'\(\sqrt[x]{64} = 2 \cdot \sqrt[x + 1]{16}\)', r'\(\mathbb{L} = \{3\}\)', r'Beide Wurzeln als Potenzen von \(2\) schreiben:\[ 2^{\frac{6}{x}} = 2^{1 + \frac{4}{x + 1}} \]Im Exponenten steht eine Bruchgleichung. Mit \(x(x + 1)\) multiplizieren:\[ 6(x + 1) = x(x + 1) + 4x \]'
    r'\[ x^2 - x - 6 = 0 \]\[ (x - 3)(x + 2) = 0 \]\(-2\) ist keine natürliche Zahl. Probe: \(\sqrt[3]{64} = 4\) und \(2 \cdot \sqrt[4]{16} = 4\)', "menge(*[n for n in range(2, 60) if gleich(wurzel(n, 64), 2*wurzel(n + 1, 16))])", schein=[-2]),
 ]),

 dict(id='k25', kompetenz='2.2-4', stufe='kern', titel='Summen von Potenzen', rechner=False, lernen='p5',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(5^{x + 1} + 5^x = 150\)', r'\(\mathbb{L} = \{2\}\)', r'\(5^{x + 1} = 5 \cdot 5^x\). Den gemeinsamen Faktor \(5^x\) ausklammern:\[ 5^x(5 + 1) = 150 \]\[ 5^x = 25 \]\[ x = 2 \]', L('5**(x + 1) + 5**x', '150')),
  t(r'\(9^{x + 1} + 9^x = 10 \cdot 27^{x - 1}\)', r'\(\mathbb{L} = \{3\}\)', r'Links \(9^x\) ausklammern:\[ 9^x(9 + 1) = 10 \cdot 27^{x - 1} \]\[ 9^x = 27^{x - 1} \]Beide Seiten zur Basis \(3\):\[ 3^{2x} = 3^{3(x - 1)} \]\[ 2x = 3x - 3 \]\[ x = 3 \]', L('9**(x + 1) + 9**x', '10*27**(x - 1)')),
 ]),

 dict(id='k26', kompetenz='2.2-4', stufe='kern', titel='Zwei Potenzen, eine Gleichung', rechner=False, lernen='p7',
  auftrag='Bestimme die Lösungsmenge. Gib nicht ganzzahlige Lösungen exakt an.', teile=[
  t(r'\(4^x - 20 \cdot 2^x + 64 = 0\)', r'\(\mathbb{L} = \{2; 4\}\)', r'\(4^x = (2^x)^2\). Mit \(u = 2^x\):\[ u^2 - 20u + 64 = 0 \]\[ (u - 4)(u - 16) = 0 \]\(2^x = 4\) gibt \(x = 2\), und \(2^x = 16\) gibt \(x = 4\).', L('4**x - 20*2**x + 64'), werte=dict(u=['4', '16'])),
  t(r'\(2^x + 8 \cdot 2^{-x} = 6\)', r'\(\mathbb{L} = \{1; 2\}\)', r'\(2^{-x} = \frac{1}{2^x}\). Mit \(u = 2^x\) und mal \(u\):\[ u + \frac{8}{u} = 6 \]\[ u^2 - 6u + 8 = 0 \]\[ (u - 2)(u - 4) = 0 \]\(2^x = 2\) gibt \(x = 1\), und \(2^x = 4\) gibt \(x = 2\).',
    L('2**x + 8*2**-x', '6'), werte=dict(u=['2', '4'])),
  t(r'\(e^{2x} - 2e^x = 15\)', r'\(\mathbb{L} = \{\ln(5)\}\)', r'Mit \(u = e^x\):\[ u^2 - 2u - 15 = 0 \]\[ (u - 5)(u + 3) = 0 \]\(e^x = 5\) gibt \(x = \ln(5)\). Der Wert \(u = -3\) fällt weg, denn \(e^x\) ist immer positiv.', L('e**(2*x) - 2*e**x', '15', von=-20, bis=20), werte=dict(u=['5', '-3'])),
 ]),

 dict(id='k27', kompetenz='2.2-4', stufe='kern', titel='Kein glatter Exponent', rechner=True, lernen='p6',
  auftrag=r'Bestimme \(x\) exakt mit Logarithmen und auf zwei Dezimalen gerundet.', teile=[
  t(r'\(12 \cdot 1.08^x = 30\)', r'\(x = \frac{\ln(2.5)}{\ln(1.08)} \approx 11.91\)', r'Zuerst die Potenz allein stellen, dann logarithmieren:\[ 1.08^x = 2.5 \]\[ x \cdot \ln(1.08) = \ln(2.5) \]\[ x = \frac{\ln(2.5)}{\ln(1.08)} \approx 11.91 \][[ln(2.5)÷ln(1.08)|11.90590354]]', "los('12*1.08**x', '30')[0]"),
  t(r'\(5^{2x - 1} = 80\)', r'\(x = \frac{1}{2}\left(\frac{\ln(80)}{\ln(5)} + 1\right) \approx 1.86\)', r'Beide Seiten logarithmieren, der Exponent wird zum Faktor:\[ (2x - 1) \cdot \ln(5) = \ln(80) \]\[ 2x - 1 = \frac{\ln(80)}{\ln(5)} \]\[ x = \frac{1}{2}\left(\frac{\ln(80)}{\ln(5)} + 1\right) \approx 1.86 \][[(ln(80)÷ln(5)+1)÷2|1.861353116]]', "los('5**(2*x - 1)', '80')[0]"),
  t(r'\(e^{-0.25x} = 0.6\)', r'\(x = -4\ln(0.6) \approx 2.04\)', r'Zur Basis \(e\) passt der natürliche Logarithmus, denn \(\ln(e) = 1\):\[ -0.25x = \ln(0.6) \]\[ x = -4\ln(0.6) \approx 2.04 \][[-4×ln(0.6)|2.043302495]]', "los('e**(-0.25*x)', '0.6')[0]"),
  t(r'\(3^{x + 2} = 7^x\)', r'\(x = \frac{2\ln(3)}{\ln(7) - \ln(3)} \approx 2.59\)', r'Die Basen \(3\) und \(7\) sind nicht verwandt. Beide Seiten logarithmieren, dann \(x\) ausklammern:\[ (x + 2) \cdot \ln(3) = x \cdot \ln(7) \]\[ 2\ln(3) = x \cdot (\ln(7) - \ln(3)) \]'
    r'\[ x = \frac{2\ln(3)}{\ln(7) - \ln(3)} \approx 2.59 \][[2×ln(3)÷(ln(7)-ln(3))|2.593213886]]', "los('3**(x + 2)', '7**x')[0]"),
 ]),

 dict(id='k28', kompetenz='2.2-4', stufe='kern', titel='Kurz gelöst', rechner=False, lernen='p8',
  auftrag=r'Bestimme \(x\).', teile=[
  t(r'\(\ln(2x) = 1\)', r'\(x = \frac{e}{2}\)', r'\(\ln\) hat die Basis \(e\): \(2x = e^1\), also \(x = \frac{e}{2}\)', "los('ln(2*x)', '1')[0]"),
  t(r'\(0.25^x = 8\)', r'\(x = -\frac{3}{2}\)', r'Beide Seiten zur Basis \(2\), denn \(0.25 = 2^{-2}\) und \(8 = 2^3\):\[ 2^{-2x} = 2^3 \]\[ -2x = 3 \]\[ x = -\frac{3}{2} \]', "los('0.25**x', '8')[0]"),
  t(r'\(6x^{\frac{2}{3}} = 54\) mit \(x \gt 0\)', r'\(x = 27\)', r'Durch \(6\) teilen, dann mit \(\frac{3}{2}\) potenzieren:\[ x^{\frac{2}{3}} = 9 \]\[ x = 9^{\frac{3}{2}} = \left(\sqrt{9}\right)^3 = 27 \]', "los('6*x**(2/3)', '54', 0)[0]"),
  t(r'\(\log_4(x) + 3 = 1\)', r'\(x = \frac{1}{16}\)', r'Den Logarithmus allein stellen, dann als Potenz schreiben:\[ \log_4(x) = -2 \]\[ x = 4^{-2} = \frac{1}{16} \]', "los('log(4, x) + 3', '1', 0, 1, 2000)[0]"),
 ]),

 dict(id='k29', kompetenz='2.2-4', stufe='kern', titel='Mehrere Logarithmen', rechner=False, lernen='p8',
  auftrag=r'Bestimme zuerst die Definitionsmenge \(\mathbb{D}\), dann die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\log_3(x + 5) + \log_3(x - 3) = 2\)', r'\(\mathbb{D} = \left]3; +\infty\right[\), \(\mathbb{L} = \{4\}\)', r'Beide Argumente müssen positiv sein: \(x \gt -5\) und \(x \gt 3\), zusammen \(x \gt 3\).\[ \log_3\left((x + 5)(x - 3)\right) = 2 \]\[ x^2 + 2x - 15 = 3^2 \]\[ x^2 + 2x - 24 = 0 \]\[ (x - 4)(x + 6) = 0 \]'
    r'\(-6\) gehört nicht zu \(\mathbb{D}\). Probe: \(\log_3(9) + \log_3(1) = 2 + 0 = 2\)', L('log(3, x + 5) + log(3, x - 3)', '2', 'log(3, x + 5) + log(3, x - 3)')),
  t(r'\(2\log_3(x) - 1 = \log_3(x + 6)\)', r'\(\mathbb{D} = \left]0; +\infty\right[\), \(\mathbb{L} = \{6\}\)', r'\(x \gt 0\) und \(x \gt -6\) geben zusammen \(x \gt 0\). Die \(1\) als \(\log_3(3)\) schreiben und alles zusammenfassen:\[ \log_3\left(\frac{x^2}{3}\right) = \log_3(x + 6) \]\[ x^2 = 3x + 18 \]\[ x^2 - 3x - 18 = 0 \]'
    r'\[ (x - 6)(x + 3) = 0 \]\(-3\) gehört nicht zu \(\mathbb{D}\). Probe: \(\log_3\left(\frac{36}{3}\right) = \log_3(12)\) und \(\log_3(6 + 6) = \log_3(12)\)', L('2*log(3, x) - 1', 'log(3, x + 6)', 'log(3, x) - log(3, x + 6)')),
  t(r'\(\log_2(x + 3) + \log_2(x) = 2 + \log_2(x + 5)\)', r'\(\mathbb{D} = \left]0; +\infty\right[\), \(\mathbb{L} = \{5\}\)', r'Alle drei Argumente sind positiv für \(x \gt 0\). Die \(2\) als \(\log_2(4)\) schreiben:\[ \log_2(x(x + 3)) = \log_2(4(x + 5)) \]\[ x^2 + 3x = 4x + 20 \]\[ x^2 - x - 20 = 0 \]\[ (x - 5)(x + 4) = 0 \]'
    r'\(-4\) gehört nicht zu \(\mathbb{D}\). Probe: \(\log_2(8 \cdot 5) = \log_2(40)\) und \(\log_2(4 \cdot 10) = \log_2(40)\)', L('log(2, x + 3) + log(2, x)', '2 + log(2, x + 5)', 'log(2, x) + log(2, x + 3) + log(2, x + 5)')),
  t(r'\(\ln(x - 5) - \ln(x - 2) = \ln(2)\)', r'\(\mathbb{D} = \left]5; +\infty\right[\), \(\mathbb{L} = \{\,\}\)', r'Es braucht \(x \gt 5\) und \(x \gt 2\), zusammen \(x \gt 5\).\[ \ln\left(\frac{x - 5}{x - 2}\right) = \ln(2) \]\[ x - 5 = 2(x - 2) \]\[ x = -1 \]\(-1\) gehört nicht zu \(\mathbb{D}\), es gibt keine Lösung.',
    L('ln(x - 5) - ln(x - 2)', 'ln(2)', 'ln(x - 5) - ln(x - 2)'), schein=[-1]),
  t(r'\(\frac{1}{2}\lg(x) + \lg\left(\sqrt{x + 21}\right) = 1\)', r'\(\mathbb{D} = \left]0; +\infty\right[\), \(\mathbb{L} = \{4\}\)', r'Es braucht \(x \gt 0\) und \(x \gt -21\), zusammen \(x \gt 0\). Es gilt \(\lg\left(\sqrt{x + 21}\right) = \frac{1}{2}\lg(x + 21)\). Mit \(2\) multiplizieren und zusammenfassen:'
    r'\[ \lg(x) + \lg(x + 21) = 2 \]\[ x(x + 21) = 10^2 \]\[ x^2 + 21x - 100 = 0 \]\[ (x - 4)(x + 25) = 0 \]\(-25\) gehört nicht zu \(\mathbb{D}\). Probe: \(\frac{1}{2}\lg(4) + \lg(\sqrt{25}) = \lg(2) + \lg(5) = \lg(10) = 1\)', L('lg(x)/2 + lg(sqrt(x + 21))', '1', 'lg(x) + lg(x + 21)')),
 ]),

 dict(id='k30', kompetenz='2.2-4', stufe='kern', titel='Noch zwei mit Logarithmen', rechner=False, lang=True, lernen='p8',
  auftrag='Bestimme die Lösungsmenge. Achte auf die Definitionsmenge.', teile=[
  t(r'\(\log_2(x^2 - 16) - \log_2(x + 4) = 5\)', r'\(\mathbb{L} = \{36\}\)', r'\(x + 4 \gt 0\) gibt \(x \gt -4\). Dann ist \(x^2 - 16 = (x + 4)(x - 4)\) nur für \(x \gt 4\) positiv, also ist die Gleichung definiert für \(x \gt 4\).<br>Die Differenz ist der Logarithmus des Quotienten. Mit \(x + 4\) kürzen:\[ \log_2\left(\frac{(x + 4)(x - 4)}{x + 4}\right) = 5 \]\[ x - 4 = 2^5 \]\[ x = 36 \]', L('log(2, x**2 - 16) - log(2, x + 4)', '5')),
  t(r'\(\lg(3x) + \lg\left(\frac{20}{x^2}\right) = 1\)', r'\(\mathbb{L} = \{6\}\)', r'Definiert für \(x \gt 0\). Die Argumente multiplizieren und kürzen:\[ \lg\left(\frac{60x}{x^2}\right) = 1 \]\[ \frac{60}{x} = 10 \]\[ x = 6 \]', L('lg(3*x) + lg(20/x**2)', '1')),
 ]),

 dict(id='k31', kompetenz='2.2-4', stufe='kern', titel='Verschachtelt und verknüpft', rechner=False, lernen='p8',
  auftrag=r'Bestimme die Lösungsmenge. In e) sind zwei Zahlen \(x\) und \(y\) gesucht, die beide Gleichungen erfüllen.', teile=[
  t(r'\(\log_3(\lg(x) + 1) = 1\)', r'\(\mathbb{L} = \{100\}\)', r'Von aussen nach innen auflösen:\[ \lg(x) + 1 = 3^1 \]\[ \lg(x) = 2 \]\[ x = 10^2 = 100 \]Probe: \(\log_3(2 + 1) = 1\)', "menge(*los('log(3, lg(x) + 1)', '1', 0, 200))"),
  t(r'\((\ln(x))^2 = 3\ln(x)\)', r'\(\mathbb{L} = \{1; e^3\}\)', r'Definiert für \(x \gt 0\). Nicht durch \(\ln(x)\) teilen, sonst geht eine Lösung verloren. Mit \(u = \ln(x)\):\[ u^2 - 3u = 0 \]\[ u(u - 3) = 0 \]\(\ln(x) = 0\) gibt \(x = 1\), und \(\ln(x) = 3\) gibt \(x = e^3\).', L('ln(x)**2', '3*ln(x)'), werte=dict(u=['0', '3'])),
  t(r'\(x^{\log_2(x) - 3} = 16\)', r'\(\mathbb{L} = \left\{\frac{1}{2}; 16\right\}\)', r'\(x\) steht in der Basis und im Exponenten. Beide Seiten mit \(\log_2\) logarithmieren, das geht für \(x \gt 0\):\[ (\log_2(x) - 3) \cdot \log_2(x) = 4 \]Mit \(u = \log_2(x)\):\[ u^2 - 3u - 4 = 0 \]\[ (u - 4)(u + 1) = 0 \]'
    r'\(\log_2(x) = 4\) gibt \(x = 16\), und \(\log_2(x) = -1\) gibt \(x = \frac{1}{2}\).', L('x**(log(2, x) - 3)', '16'), werte=dict(u=['4', '-1'])),
  t(r'\(\log_2(4^x) + \log_2\left(2^{x^2}\right) = 15\)', r'\(\mathbb{L} = \{-5; 3\}\)', r'Die Argumente sind Potenzen und immer positiv, darum sind alle Zahlen erlaubt. \(\log_2\) hebt die Potenz zur Basis \(2\) auf, und \(4^x = 2^{2x}\):\[ 2x + x^2 = 15 \]\[ x^2 + 2x - 15 = 0 \]\[ (x + 5)(x - 3) = 0 \]',
    L('log(2, 4**x) + log(2, 2**(x**2))', '15', von=-20, bis=20)),
  t(r'\(2\log_2(x) + \log_2(y) = 8\)<br>\(\log_2\left(\frac{x}{y}\right) = 1\)', r'\(x = 8\), \(y = 4\)', r'Die zweite Gleichung heisst \(\log_2(x) - \log_2(y) = 1\). Mit \(u = \log_2(x)\) und \(v = \log_2(y)\) entsteht ein lineares System:\[ 2u + v = 8 \]\[ u - v = 1 \]Addieren:\[ 3u = 9 \]\[ u = 3 \]\[ v = 2 \]'
    r'\(x = 2^3 = 8\) und \(y = 2^2 = 4\)', "(los('2*log(2, x) + log(2, x/2)', '8')[0], los('2*log(2, x) + log(2, x/2)', '8')[0]/2)", werte=dict(u='3', v='2')),
 ]),

 # ══ 2.2-5 Betragsgleichungen: Kern ════════════════════════════════════════════════════════════════
 dict(id='k32', kompetenz='2.2-5', stufe='kern', titel='Betrag und Zahl', rechner=False, lernen='p9',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(|5 - 2x| = 9\)', r'\(\mathbb{L} = \{-2; 7\}\)', r'Der Term im Betrag ist \(9\) oder \(-9\).<br>\(5 - 2x = 9\) gibt \(-2x = 4\), also \(x = -2\).<br>\(5 - 2x = -9\) gibt \(-2x = -14\), also \(x = 7\).', L('abs(5 - 2*x)', '9')),
  t(r'\(4|x - 1| + 3 = 3\)', r'\(\mathbb{L} = \{1\}\)', r'Den Betrag allein stellen:\[ |x - 1| = 0 \]Der Betrag ist nur null, wenn der Term darin null ist: \(x = 1\)', "menge(1) if gleich(4*abs(1 - 1) + 3, 3) else 0"),
  t(r'\(|3x + 2| + 8 = 5\)', r'\(\mathbb{L} = \{\,\}\)', r'\[ |3x + 2| = -3 \]Ein Betrag ist nie negativ, es gibt keine Lösung.', L('abs(3*x + 2) + 8', '5')),
 ]),

 dict(id='k33', kompetenz='2.2-5', stufe='kern', titel='Von der Lösung zur Aufgabe', rechner=False, lernen='p9', bild=zahlengerade(),
  auftrag=r'Gib eine Gleichung oder Ungleichung der Form \(|x - m| = r\), \(|x - m| \leq r\) oder \(|x - m| \gt r\) an, die genau diese Lösungen hat. '
          r'\(m\) ist die Mitte, \(r\) der Abstand.', bereich=(2, 6), teile=[
  t('die beiden markierten Zahlen im Bild', r'\(|x - 2| = 5\)', r'Markiert sind \(-3\) und \(7\).<br>Mitte: \(\frac{-3 + 7}{2} = 2\)<br>Abstand zur Mitte: \(7 - 2 = 5\)', "bereich('x == -3 or x == 7')", schein=[7]),
  t(r'das Intervall \([1; 9]\)', r'\(|x - 5| \leq 4\)', r'Mitte: \(\frac{1 + 9}{2} = 5\)<br>Abstand: \(9 - 5 = 4\)<br>Gesucht sind alle Zahlen, die höchstens \(4\) von \(5\) entfernt sind.', "bereich('1 <= x <= 9')"),
  t(r'\(\left]-\infty; -4\right[ \cup \left]2; +\infty\right[\)', r'\(|x + 1| \gt 3\)', r'Mitte zwischen den Grenzen: \(\frac{-4 + 2}{2} = -1\)<br>Abstand: \(2 - (-1) = 3\)<br>Gesucht sind die Zahlen, die mehr als \(3\) von \(-1\) entfernt sind: \(|x - (-1)| = |x + 1|\)', "bereich('x < -4 or x > 2')"),
 ]),

 dict(id='k34', kompetenz='2.2-5', stufe='kern', titel='Betrag und Term', rechner=False, lernen='p9',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(|2x - 6| = x\)', r'\(\mathbb{L} = \{2; 6\}\)', r'Fall 1, \(x \geq 3\): \(2x - 6 = x\) gibt \(x = 6\), das passt zum Fall.<br>Fall 2, \(x \lt 3\): \(-(2x - 6) = x\) gibt \(6 = 3x\), also \(x = 2\), das passt auch.', L('abs(2*x - 6)', 'x')),
  t(r'\(|x - 9| = 2x + 3\)', r'\(\mathbb{L} = \{2\}\)', r'Fall 1, \(x \geq 9\): \(x - 9 = 2x + 3\) gibt \(x = -12\). Das passt nicht zu \(x \geq 9\).<br>Fall 2, \(x \lt 9\): \(-x + 9 = 2x + 3\) gibt \(6 = 3x\), also \(x = 2\), das passt.<br>'
    r'Probe: \(|2 - 9| = 7\) und \(2 \cdot 2 + 3 = 7\)', L('abs(x - 9)', '2*x + 3'), schein=[-12, 10]),
  t(r'\(|x^2 - 5x| = 6\)', r'\(\mathbb{L} = \{-1; 2; 3; 6\}\)', r'Der Term im Betrag ist \(6\) oder \(-6\).<br>\(x^2 - 5x - 6 = 0\), also \((x - 6)(x + 1) = 0\) mit den Lösungen \(6\) und \(-1\).<br>\(x^2 - 5x + 6 = 0\), also \((x - 2)(x - 3) = 0\) mit den Lösungen \(2\) und \(3\).', L('abs(x**2 - 5*x)', '6'), schein=[-1, 2, 3, 6]),
  t(r'\(|x + 8| = x^2 + 6x + 2\)', r'\(\mathbb{L} = \{-6; 1\}\)', r'Fall 1, \(x \geq -8\):\[ x + 8 = x^2 + 6x + 2 \]\[ x^2 + 5x - 6 = 0 \]\[ (x + 6)(x - 1) = 0 \]\(-6\) und \(1\) passen beide zum Fall.<br>Fall 2, \(x \lt -8\):\[ -x - 8 = x^2 + 6x + 2 \]\[ x^2 + 7x + 10 = 0 \]\[ (x + 2)(x + 5) = 0 \]'
    r'\(-2\) und \(-5\) sind nicht kleiner als \(-8\) und fallen weg.', L('abs(x + 8)', 'x**2 + 6*x + 2'), schein=[-2, -5, -9, -6, 1]),
 ]),

 dict(id='k35', kompetenz='2.2-5', stufe='kern', titel='Zwei Beträge', rechner=False, lernen='p9',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(|x + 2| = |3x - 4|\)', r'\(\mathbb{L} = \left\{\frac{1}{2}; 3\right\}\)', r'Zwei Beträge sind gleich, wenn die Terme gleich oder entgegengesetzt sind.<br>\(x + 2 = 3x - 4\) gibt \(6 = 2x\), also \(x = 3\).<br>\(x + 2 = -(3x - 4)\) gibt \(4x = 2\), also \(x = \frac{1}{2}\).', L('abs(x + 2)', 'abs(3*x - 4)')),
  t(r'\(|x - 2| + |x + 4| = x + 8\)', r'\(\mathbb{L} = \{-2; 6\}\)', r'Die Terme in den Beträgen wechseln das Vorzeichen bei \(2\) und bei \(-4\). Das gibt drei Fälle.<br>\(x \geq 2\): \(2x + 2 = x + 8\) gibt \(x = 6\), passt.<br>\(-4 \leq x \lt 2\): \(-x + 2 + x + 4 = x + 8\), also \(6 = x + 8\) und \(x = -2\), passt.<br>'
    r'\(x \lt -4\): \(-2x - 2 = x + 8\) gibt \(x = -\frac{10}{3}\). Das ist nicht kleiner als \(-4\) und fällt weg.', L('abs(x - 2) + abs(x + 4)', 'x + 8'), schein=[-10 / 3, -5]),
 ]),

 # ══ 2.2-6 Polynomgleichungen: Kern ════════════════════════════════════════════════════════════════
 dict(id='k36', kompetenz='2.2-6', stufe='kern', titel='Ein Produkt ist null', rechner=False, lernen='p10',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\((x - 9)(3x + 2)(x + 6) = 0\)', r'\(\mathbb{L} = \left\{-6; -\frac{2}{3}; 9\right\}\)', r'Ein Produkt ist null, wenn einer der Faktoren null ist:<br>\(x - 9 = 0\) gibt \(x = 9\).<br>\(3x + 2 = 0\) gibt \(x = -\frac{2}{3}\).<br>\(x + 6 = 0\) gibt \(x = -6\).', L('(x - 9)*(3*x + 2)*(x + 6)')),
  t(r'\((x^2 - x - 12)(x^2 + 3) = 0\)', r'\(\mathbb{L} = \{-3; 4\}\)', r'Erster Faktor: \(x^2 - x - 12 = (x - 4)(x + 3)\) ist null für \(4\) und \(-3\).<br>Zweiter Faktor: \(x^2 + 3\) ist immer mindestens \(3\), also nie null.', L('(x**2 - x - 12)*(x**2 + 3)')),
  t(r'\((x^2 - 2x - 4)(5 - x) = 0\)', r'\(\mathbb{L} = \{1 - \sqrt{5}; 1 + \sqrt{5}; 5\}\)', r'\(5 - x = 0\) gibt \(x = 5\). Für \(x^2 - 2x - 4 = 0\) braucht es die Lösungsformel:\[ x = \frac{2 \pm \sqrt{4 + 16}}{2} = \frac{2 \pm 2\sqrt{5}}{2} = 1 \pm \sqrt{5} \]', L('(x**2 - 2*x - 4)*(5 - x)')),
 ]),

 dict(id='k37', kompetenz='2.2-6', stufe='kern', titel='Noch kein Produkt', rechner=False, lernen='p10',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^3 - x^2 - 20x = 0\)', r'\(\mathbb{L} = \{-4; 0; 5\}\)', r'\(x\) ausklammern und die Klammer zerlegen:\[ x(x^2 - x - 20) = 0 \]\[ x(x - 5)(x + 4) = 0 \]', L('x**3 - x**2 - 20*x')),
  t(r'\((x - 3)(x^2 + 2) = 6(x - 3)\)', r'\(\mathbb{L} = \{-2; 2; 3\}\)', r'Auf beiden Seiten steht der Faktor \(x - 3\). Nicht kürzen, sondern ausklammern:\[ (x - 3)(x^2 + 2 - 6) = 0 \]\[ (x - 3)(x^2 - 4) = 0 \]\(x - 3 = 0\) gibt \(3\), und \(x^2 = 4\) gibt \(\pm 2\).', L('(x - 3)*(x**2 + 2)', '6*(x - 3)')),
  t(r'\(x^3 + 4x^2 - 9x - 36 = 0\)', r'\(\mathbb{L} = \{-4; -3; 3\}\)', r'Je zwei Summanden zusammennehmen und ausklammern:\[ x^2(x + 4) - 9(x + 4) = 0 \]\[ (x + 4)(x^2 - 9) = 0 \]\(x = -4\) oder \(x = \pm 3\)', L('x**3 + 4*x**2 - 9*x - 36')),
 ]),

 dict(id='k38', kompetenz='2.2-6', stufe='kern', titel='Nur bestimmte Potenzen', rechner=False, lernen='p10',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^4 + 3x^2 - 28 = 0\)', r'\(\mathbb{L} = \{-2; 2\}\)', r'Mit \(u = x^2\):\[ u^2 + 3u - 28 = 0 \]\[ (u - 4)(u + 7) = 0 \]\(x^2 = 4\) gibt \(x = \pm 2\). Der Wert \(u = -7\) fällt weg, denn ein Quadrat ist nie negativ.', L('x**4 + 3*x**2 - 28'), werte=dict(u=['4', '-7'])),
  t(r'\(x^6 - 26x^3 - 27 = 0\)', r'\(\mathbb{L} = \{-1; 3\}\)', r'\(x^6 = (x^3)^2\). Mit \(u = x^3\):\[ u^2 - 26u - 27 = 0 \]\[ (u - 27)(u + 1) = 0 \]\(x^3 = 27\) gibt \(x = 3\), und \(x^3 = -1\) gibt \(x = -1\).', L('x**6 - 26*x**3 - 27'), werte=dict(u=['27', '-1'])),
  t(r'\(\displaystyle x^2 + \frac{100}{x^2} = 29\)', r'\(\mathbb{L} = \{-5; -2; 2; 5\}\)', r'Mit \(x^2\) multiplizieren, \(x \neq 0\):\[ x^4 - 29x^2 + 100 = 0 \]\[ (x^2 - 4)(x^2 - 25) = 0 \]\(x = \pm 2\) oder \(x = \pm 5\)', L('x**2 + 100/x**2', '29')),
  t(r'\(\displaystyle \frac{x^5 - 20x^3 + 64x}{x + 4} = 0\)', r'\(\mathbb{L} = \{-2; 0; 2; 4\}\)', r'Nicht erlaubt ist \(-4\). Der Bruch ist null, wenn der Zähler null ist:\[ x(x^4 - 20x^2 + 64) = 0 \]\[ x(x^2 - 4)(x^2 - 16) = 0 \]Kandidaten sind \(0\), \(\pm 2\) und \(\pm 4\). Bei \(-4\) ist auch der Nenner null, diese Zahl fällt weg.',
    L('(x**5 - 20*x**3 + 64*x)/(x + 4)'), schein=[-4]),
 ]),

 dict(id='k39', kompetenz='2.2-6', stufe='kern', titel='Eine Lösung ist bekannt', rechner=False, lernen='p10',
  auftrag='Bestimme alle Lösungen der Gleichung.', teile=[
  t(r'\(x^3 - 2x^2 - 11x + 12 = 0\), eine Lösung ist \(4\).', r'\(\mathbb{L} = \{-3; 1; 4\}\)', r'Zur Lösung \(4\) gehört der Faktor \(x - 4\). Den zweiten Faktor liefert die Polynomdivision oder ein Ansatz:\[ (x - 4)(x^2 + px + q) \]Ausmultipliziert muss \(x^3 - 2x^2 - 11x + 12\) entstehen.<br>Zahl ohne \(x\): \(-4q = 12\), also \(q = -3\).<br>'
    r'Vor \(x^2\): \(p - 4 = -2\), also \(p = 2\).<br>Kontrolle vor \(x\): \(q - 4p = -3 - 8 = -11\).\[ (x - 4)(x^2 + 2x - 3) = 0 \]\[ (x - 4)(x + 3)(x - 1) = 0 \]', L('x**3 - 2*x**2 - 11*x + 12'), werte=dict(p='2', q='-3')),
  t(r'\(x^3 + x^2 - 7x - 3 = 0\), eine Lösung ist \(-3\).', r'\(\mathbb{L} = \{-3; 1 - \sqrt{2}; 1 + \sqrt{2}\}\)', r'Durch \(x + 3\) dividieren:\[ (x + 3)(x^2 - 2x - 1) = 0 \]Zweiter Faktor mit der Lösungsformel:\[ x = \frac{2 \pm \sqrt{4 + 4}}{2} = 1 \pm \sqrt{2} \]', L('x**3 + x**2 - 7*x - 3')),
  t(r'\(x^3 + kx^2 - 4x - 12 = 0\) hat die Lösung \(2\). Bestimme zuerst \(k\).', r'\(k = 3\), \(\mathbb{L} = \{-3; -2; 2\}\)', r'\(2\) einsetzen:\[ 8 + 4k - 8 - 12 = 0 \]\[ k = 3 \]Die Gleichung heisst \(x^3 + 3x^2 - 4x - 12 = 0\). Durch \(x - 2\) dividieren:\[ (x - 2)(x^2 + 5x + 6) = 0 \]\[ (x - 2)(x + 2)(x + 3) = 0 \]',
    "((12 + 4*2 - 2**3)/2**2, menge(*los('x**3 + (12 + 4*2 - 2**3)/2**2*x**2 - 4*x - 12')))", werte=dict(k='3')),
 ]),

 dict(id='k40', kompetenz='2.2-6', stufe='kern', titel='Gemischte Faktoren', rechner=False, lernen='p10',
  auftrag='Bestimme die Lösungsmenge. Achte darauf, wo jeder Faktor definiert ist.', teile=[
  t(r'\((x^2 - 3x - 10) \cdot (\lg(x) - 1) = 0\)', r'\(\mathbb{L} = \{5; 10\}\)', r'Der Logarithmus verlangt \(x \gt 0\).<br>Erster Faktor: \(x^2 - 3x - 10 = (x - 5)(x + 2)\) ist null für \(5\) und \(-2\). Die negative Zahl ist nicht erlaubt.<br>Zweiter Faktor: \(\lg(x) = 1\) gibt \(x = 10\).', L('(x**2 - 3*x - 10)*(lg(x) - 1)')),
  t(r'\((3^x - 9) \cdot \sqrt{x - 4} = 0\)', r'\(\mathbb{L} = \{4\}\)', r'Die Wurzel verlangt \(x \geq 4\).<br>\(\sqrt{x - 4} = 0\) gibt \(x = 4\).<br>\(3^x = 9\) gibt \(x = 2\), aber dort ist die Wurzel nicht definiert. Die Zahl \(2\) ist eine Scheinlösung.', L('(3**x - 9)*sqrt(x - 4)', von=-20, bis=30), schein=[2]),
  t(r'\(x^2 \cdot e^x = 7e^x\)', r'\(\mathbb{L} = \{-\sqrt{7}; \sqrt{7}\}\)', r'\(e^x\) ausklammern:\[ e^x(x^2 - 7) = 0 \]\(e^x\) ist nie null, darum liefert nur die Klammer Lösungen: \(x^2 = 7\), also \(x = \pm\sqrt{7}\).', L('x**2*e**x', '7*e**x', von=-9, bis=9)),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='2.2-1', stufe='vertiefung', titel='Ungleichungen quer durch', rechner=False, lernen='p14',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(\displaystyle \frac{x}{x - 2} \leq \frac{3}{x + 2}\)', r'\(\mathbb{L} = \left]-2; 2\right[\)', r'Alles auf eine Seite und auf einen Bruch:\[ \frac{x(x + 2) - 3(x - 2)}{(x - 2)(x + 2)} \leq 0 \]\[ \frac{x^2 - x + 6}{(x - 2)(x + 2)} \leq 0 \]Der Zähler hat die Diskriminante \(1 - 24 = -23\), also keine Nullstelle. Er ist immer positiv.<br>'
    r'Darum entscheidet der Nenner. \((x - 2)(x + 2)\) ist negativ zwischen \(-2\) und \(2\).', U('x/(x - 2) <= 3/(x + 2)')),
  t(r'\(\left(\frac{1}{2}\right)^{x - 1} \lt 8\)', r'\(\mathbb{L} = \left]-2; +\infty\right[\)', r'Beide Seiten zur Basis \(2\):\[ 2^{-(x - 1)} \lt 2^3 \]Bei der Basis \(2\) gehört zum kleineren Wert der kleinere Exponent:\[ -x + 1 \lt 3 \]\[ -x \lt 2 \]\[ x \gt -2 \]'
    r'Kontrolle mit \(0\): \(\left(\frac{1}{2}\right)^{-1} = 2 \lt 8\), stimmt.', U('(1/2)**(x - 1) < 8')),
  t(r'\(\log_2(x) + \log_2(x - 4) \leq 5\)', r'\(\mathbb{L} = \left]4; 8\right]\)', r'Definiert für \(x \gt 4\). Zusammenfassen:\[ \log_2(x(x - 4)) \leq \log_2(32) \]Die Basis ist grösser als \(1\). Darum gehört zum kleineren Logarithmus das kleinere Argument:'
    r'\[ x^2 - 4x - 32 \leq 0 \]\[ (x - 8)(x + 4) \leq 0 \]Das gilt für \(-4 \leq x \leq 8\). Mit der Definitionsmenge bleibt \(4 \lt x \leq 8\).', U('log(2, x) + log(2, x - 4) <= 5')),
  t(r'Für welche Zahlen \(k\) gilt \(x^2 + kx + 25 \gt 0\) für jede reelle Zahl \(x\)?', r'\(-10 \lt k \lt 10\)', r'Die nach oben geöffnete Parabel liegt ganz über der \(x\)-Achse, wenn sie keine Nullstelle hat. Die Diskriminante muss negativ sein:\[ k^2 - 100 \lt 0 \]\[ -10 \lt k \lt 10 \]',
    "bereich(\"immer('x**2 + k*x + 25 > 0', k=k)\", 'k')", schein=[1], werte=dict(k='2')),
 ]),

 dict(id='v2', kompetenz='2.2-2', stufe='vertiefung', titel='Potenzen auf beiden Seiten', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^7 = 64x\)', r'\(\mathbb{L} = \{-2; 0; 2\}\)', r'Nicht durch \(x\) teilen, sondern ausklammern:\[ x(x^6 - 64) = 0 \]\(x = 0\) oder \(x^6 = 64\). Der Exponent \(6\) ist gerade, also \(x = \pm 2\).', L('x**7', '64*x')),
  t(r'\((x - 1)^4 = (2x + 3)^4\)', r'\(\mathbb{L} = \left\{-4; -\frac{2}{3}\right\}\)', r'Gleiche vierte Potenzen haben zwei Zahlen, die gleich oder entgegengesetzt sind:<br>\(x - 1 = 2x + 3\) gibt \(x = -4\).<br>\(x - 1 = -(2x + 3)\) gibt \(3x = -2\), also \(x = -\frac{2}{3}\).', L('(x - 1)**4', '(2*x + 3)**4')),
  t(r'\(x^{\frac{4}{3}} - 5x^{\frac{2}{3}} + 4 = 0\) mit \(x \gt 0\)', r'\(\mathbb{L} = \{1; 8\}\)', r'\(x^{\frac{4}{3}} = \left(x^{\frac{2}{3}}\right)^2\). Mit \(u = x^{\frac{2}{3}}\):\[ u^2 - 5u + 4 = 0 \]\[ (u - 1)(u - 4) = 0 \]\(x^{\frac{2}{3}} = 1\) gibt \(x = 1\).<br>\(x^{\frac{2}{3}} = 4\) gibt \(x = 4^{\frac{3}{2}} = 8\).',
    "menge(*los('x**(4/3) - 5*x**(2/3) + 4', '0', 0, 60))", werte=dict(u=['1', '4'])),
 ]),

 dict(id='v3', kompetenz='2.2-3', stufe='vertiefung', titel='Wurzeln oben und unten', rechner=False, lernen='p2',
  auftrag='Bestimme die Lösungsmenge. Notiere zuerst, welche Zahlen man einsetzen darf.', teile=[
  t(r'\(\displaystyle \sqrt{x + 5} - \sqrt{x - 2} = \frac{4}{\sqrt{x + 5}}\)', r'\(\mathbb{L} = \{11\}\)', r'Definiert für \(x \geq 2\). Mit \(\sqrt{x + 5}\) multiplizieren:\[ x + 5 - \sqrt{(x - 2)(x + 5)} = 4 \]\[ x + 1 = \sqrt{x^2 + 3x - 10} \]\[ x^2 + 2x + 1 = x^2 + 3x - 10 \]\[ x = 11 \]Probe: \(\sqrt{16} - \sqrt{9} = 1\) und \(\frac{4}{\sqrt{16}} = 1\)',
    L('sqrt(x + 5) - sqrt(x - 2)', '4/sqrt(x + 5)')),
  t(r'\(\sqrt{x + 13} + \sqrt{x - 3} = \sqrt{x + 6} + \sqrt{x - 2}\)', r'\(\mathbb{L} = \{3\}\)', r'Definiert für \(x \geq 3\). Beide Seiten quadrieren, \(2x\) fällt weg:\[ 10 + 2\sqrt{x^2 + 10x - 39} \]\[ = 4 + 2\sqrt{x^2 + 4x - 12} \]Auf beiden Seiten \(4\) abziehen und durch \(2\) teilen:\[ 3 + \sqrt{x^2 + 10x - 39} \]\[ = \sqrt{x^2 + 4x - 12} \]Nochmals quadrieren:'
    r'\[ 6\sqrt{x^2 + 10x - 39} + x^2 + 10x - 30 \]\[ = x^2 + 4x - 12 \]Zusammenfassen:\[ 6\sqrt{x^2 + 10x - 39} = 18 - 6x \]\[ \sqrt{x^2 + 10x - 39} = 3 - x \]Für \(x \gt 3\) ist die rechte Seite negativ, dort gibt es keine Lösung. Es bleibt \(x = 3\). Probe: \(\sqrt{16} + \sqrt{0} = 4\) und \(\sqrt{9} + \sqrt{1} = 4\)', L('sqrt(x + 13) + sqrt(x - 3)', 'sqrt(x + 6) + sqrt(x - 2)'), schein=[4]),
 ]),

 dict(id='v4', kompetenz='2.2-3', stufe='vertiefung', titel='Anspruchsvolle Nenner', rechner=False, lernen='p4',
  auftrag=r'Bestimme die Lösungsmenge. In c) ist \(a\) eine positive Zahl, gesucht ist \(x\).', teile=[
  t(r'\(\displaystyle \frac{x}{x^2 - x - 2} + \frac{2}{x^2 + 4x + 3} = \frac{5}{x^2 + x - 6}\)', r'\(\mathbb{L} = \{3\}\)', r'Die Nenner sind \((x - 2)(x + 1)\), \((x + 1)(x + 3)\) und \((x - 2)(x + 3)\). Nicht erlaubt sind \(-3\), \(-1\) und \(2\). Mit dem Hauptnenner \((x - 2)(x + 1)(x + 3)\) multiplizieren:'
    r'\[ x(x + 3) + 2(x - 2) = 5(x + 1) \]\[ x^2 + 5x - 4 = 5x + 5 \]\[ x^2 = 9 \]\(x = 3\) ist erlaubt, \(x = -3\) nicht. Probe: \(\frac{3}{4} + \frac{2}{24} = \frac{5}{6}\) und \(\frac{5}{9 + 3 - 6} = \frac{5}{6}\)', L('x/(x**2 - x - 2) + 2/(x**2 + 4*x + 3)', '5/(x**2 + x - 6)'), schein=[-3]),
  t(r'\(\displaystyle \frac{1 + \frac{6}{x^2}}{1 - \frac{1}{x}} = 5\)', r'\(\mathbb{L} = \left\{-\frac{3}{4}; 2\right\}\)', r'Den Doppelbruch mit \(x^2\) erweitern. Nicht erlaubt sind \(0\) und \(1\):\[ \frac{x^2 + 6}{x^2 - x} = 5 \]\[ x^2 + 6 = 5x^2 - 5x \]\[ 4x^2 - 5x - 6 = 0 \]\[ x = \frac{5 \pm \sqrt{121}}{8} = \frac{5 \pm 11}{8} \]', L('(1 + 6/x**2)/(1 - 1/x)', '5')),
  t(r'\(\displaystyle \frac{x}{a} = \frac{6a}{x + a}\)', r'\(\mathbb{L} = \{-3a; 2a\}\)', r'Nicht erlaubt ist \(-a\). Mit \(a(x + a)\) multiplizieren:\[ x(x + a) = 6a^2 \]\[ x^2 + ax - 6a^2 = 0 \]\[ (x + 3a)(x - 2a) = 0 \]Beide Zahlen sind erlaubt, denn \(a \neq 0\).', "menge(*[r for r in (-6*a, -3*a, -2*a, -a/2, a, 2*a, 3*a, 6*a) if gleich(r/a, 6*a/(r + a))])", werte=dict(x=['2*a', '-3*a'])),
 ]),

 dict(id='v5', kompetenz='2.2-4', stufe='vertiefung', titel='Verschiedene Basen', rechner=True, lernen='p6',
  auftrag=r'Bestimme alle Lösungen. Gib nicht ganzzahlige Lösungen exakt und auf zwei Dezimalen gerundet an.', teile=[
  t(r'\(18^{x - 2} = 2^{2x - 6} \cdot 3^x\)', r'\(x = 4\)', r'Links \(18 = 2 \cdot 3^2\) zerlegen:\[ 2^{x - 2} \cdot 3^{2x - 4} = 2^{2x - 6} \cdot 3^x \]Alle Potenzen von \(3\) nach links, alle Potenzen von \(2\) nach rechts:\[ 3^{x - 4} = 2^{x - 4} \]\[ \left(\frac{3}{2}\right)^{x - 4} = 1 \]Der Exponent ist null, also \(x = 4\). Probe: \(18^2 = 324\) und \(2^2 \cdot 3^4 = 324\)',
    "los('18**(x - 2)', '2**(2*x - 6)*3**x', -20, 30)[0]"),
  t(r'\(2^{x + 3} - 3^x = 3^{x + 1}\)', r'\(x = \frac{\ln(2)}{\ln(1.5)} \approx 1.71\)', r'Nach Basen ordnen und ausklammern:\[ 2^{x + 3} = 3^{x + 1} + 3^x \]\[ 8 \cdot 2^x = 4 \cdot 3^x \]Durch \(4 \cdot 2^x\) teilen. Gleiche Exponenten, also dürfen die Basen geteilt werden:\[ 2 = \left(\frac{3}{2}\right)^x \]\[ x = \frac{\ln(2)}{\ln(1.5)} \approx 1.71 \][[ln(2)÷ln(1.5)|1.709511291]]', "los('2**(x + 3) - 3**x', '3**(x + 1)', -9, 20)[0]"),
  t(r'\(3^{x^2 - 1} = 5^{x + 1}\)', r'\(x = -1\) oder \(x = 1 + \frac{\ln(5)}{\ln(3)} \approx 2.46\)', r'Logarithmieren:\[ (x^2 - 1) \cdot \ln(3) = (x + 1) \cdot \ln(5) \]\(x^2 - 1 = (x + 1)(x - 1)\). Alles auf eine Seite und ausklammern:\[ (x + 1) \cdot \left((x - 1) \cdot \ln(3) - \ln(5)\right) = 0 \]Erster Faktor: \(x = -1\)<br>Zweiter Faktor: \(x = 1 + \frac{\ln(5)}{\ln(3)} \approx 2.46\)<br>[[1+ln(5)÷ln(3)|2.464973521]]',
    "los('3**(x**2 - 1)', '5**(x + 1)', -9, 9)"),
 ]),

 dict(id='v6', kompetenz='2.2-4', stufe='vertiefung', titel='Logarithmen, die nicht zusammenpassen', rechner=False, lernen='p8',
  auftrag=r'Bestimme die Lösungsmenge. In d) sind \(a \gt 0\) und \(b\) gegebene Zahlen, gesucht ist \(x\).', teile=[
  t(r'\(\log_3(x) + \log_9(x) = 6\)', r'\(\mathbb{L} = \{81\}\)', r'Auf die Basis \(3\) umrechnen: \(\log_9(x) = \frac{\log_3(x)}{\log_3(9)} = \frac{\log_3(x)}{2}\)\[ \frac{3}{2}\log_3(x) = 6 \]\[ \log_3(x) = 4 \]\[ x = 3^4 = 81 \]Probe: \(4 + 2 = 6\)', "menge(*los('log(3, x) + log(9, x)', '6', 0, 200))"),
  t(r'\(\log_x(2) + \log_2(x) = 2.5\)', r'\(\mathbb{L} = \{\sqrt{2}; 4\}\)', r'Definiert für \(x \gt 0\) und \(x \neq 1\), denn \(x\) ist auch Basis. Es gilt \(\log_x(2) = \frac{1}{\log_2(x)}\). Mit \(u = \log_2(x)\):\[ \frac{1}{u} + u = 2.5 \]\[ u^2 - 2.5u + 1 = 0 \]\[ (u - 2)(u - 0.5) = 0 \]\(\log_2(x) = 2\) gibt \(x = 4\), und \(\log_2(x) = 0.5\) gibt \(x = 2^{0.5} = \sqrt{2}\).', L('log(x, 2) + log(2, x)', '2.5'), werte=dict(u=['2', '0.5'])),
  t(r'\(\displaystyle \frac{\lg(x + 8)}{\lg(x - 4)} = 2\)', r'\(\mathbb{L} = \{8\}\)', r'Definiert für \(x \gt 4\) und \(x \neq 5\), denn \(\lg(1) = 0\) darf nicht im Nenner stehen.\[ \lg(x + 8) = 2\lg(x - 4) \]\[ x + 8 = (x - 4)^2 \]\[ x^2 - 9x + 8 = 0 \]\[ (x - 1)(x - 8) = 0 \]\(1\) ist nicht erlaubt. Probe: \(\lg(16) = 2\lg(4)\)', L('lg(x + 8)/lg(x - 4)', '2')),
  t(r'\(2\ln(x) = b + \ln(a)\)', r'\(x = \sqrt{a \cdot e^b}\)', r'Definiert für \(x \gt 0\). Mit \(b = \ln(e^b)\) wird rechts ein einziger Logarithmus daraus:\[ \ln(x^2) = \ln(a \cdot e^b) \]\[ x^2 = a \cdot e^b \]\[ x = \sqrt{a \cdot e^b} \]Die negative Wurzel fällt weg.', 'e**((b + ln(a))/2)', werte=dict(x='sqrt(a*e**b)')),
 ]),

 dict(id='v7', kompetenz='2.2-5', stufe='vertiefung', titel='Beträge genauer betrachtet', rechner=False, lernen='p9',
  auftrag='Bestimme, was gesucht ist.', teile=[
  t(r'Löse \(||x - 3| - 4| = 1\).', r'\(\mathbb{L} = \{-2; 0; 6; 8\}\)', r'Von aussen nach innen: \(|x - 3| - 4 = 1\) oder \(|x - 3| - 4 = -1\)<br>\(|x - 3| = 5\) gibt \(x = 8\) oder \(x = -2\).<br>\(|x - 3| = 3\) gibt \(x = 6\) oder \(x = 0\).', L('abs(abs(x - 3) - 4)', '1')),
  t(r'Löse \(|x^2 - 4| = |x + 2|\).', r'\(\mathbb{L} = \{-2; 1; 3\}\)', r'\(|x^2 - 4| = |x + 2| \cdot |x - 2|\). Alles auf eine Seite und ausklammern:\[ |x + 2| \cdot (|x - 2| - 1) = 0 \]\(|x + 2| = 0\) gibt \(x = -2\).<br>\(|x - 2| = 1\) gibt \(x = 1\) oder \(x = 3\).', L('abs(x**2 - 4)', 'abs(x + 2)')),
  t(r'Für welche Zahlen \(k\) hat \(|x - 3| + |x + 1| = k\) genau zwei Lösungen?', r'\(k \gt 4\)', r'Links steht die Summe der Abstände von \(x\) zu \(3\) und zu \(-1\). Zwischen \(-1\) und \(3\) ist sie immer \(4\), ausserhalb wird sie auf beiden Seiten grösser.<br>\(k \gt 4\): je eine Lösung links und rechts, also genau zwei.<br>'
    r'\(k = 4\): alle Zahlen von \(-1\) bis \(3\).<br>\(k \lt 4\): keine Lösung.', "bereich('k > min(abs(i - 3) + abs(i + 1) for i in range(-9, 9))', 'k')", werte=dict(k=['4', '5', '3'], x='3')),
 ]),

 dict(id='v8', kompetenz='2.2-6', stufe='vertiefung', titel='Den Anfang selber finden', rechner=False, lernen='p10',
  auftrag='Bestimme, was gesucht ist.', teile=[
  t(r'Löse \((x^2 - 3x)^2 - 2(x^2 - 3x) - 8 = 0\).', r'\(\mathbb{L} = \{-1; 1; 2; 4\}\)', r'Nicht ausmultiplizieren. Mit \(u = x^2 - 3x\):\[ u^2 - 2u - 8 = 0 \]\[ (u - 4)(u + 2) = 0 \]\(x^2 - 3x = 4\), also \((x - 4)(x + 1) = 0\) mit \(4\) und \(-1\).<br>\(x^2 - 3x = -2\), also \((x - 1)(x - 2) = 0\) mit \(1\) und \(2\).',
    L('(x**2 - 3*x)**2 - 2*(x**2 - 3*x) - 8'), schein=[-1, 1, 2, 4], werte=dict(u=['4', '-2'])),
  t(r'Löse \(2x^3 - 3x^2 - 11x + 6 = 0\). Mindestens eine Lösung ist ganzzahlig.', r'\(\mathbb{L} = \left\{-2; \frac{1}{2}; 3\right\}\)', r'Durch Einsetzen kleiner ganzer Zahlen findet man \(3\): \(2 \cdot 27 - 3 \cdot 9 - 11 \cdot 3 + 6 = 0\). Durch \(x - 3\) dividieren:\[ (x - 3)(2x^2 + 3x - 2) = 0 \]Zweiter Faktor:\[ x = \frac{-3 \pm \sqrt{25}}{4} = \frac{-3 \pm 5}{4} \]\(x = \frac{1}{2}\) oder \(x = -2\)', L('2*x**3 - 3*x**2 - 11*x + 6')),
  t(r'Für welche Zahlen \(c\) hat \((x + 3)(x^2 - c) = 0\) genau zwei Lösungen?', r'\(c = 0\) oder \(c = 9\)', r'Eine Lösung ist immer \(-3\). Der zweite Faktor muss genau eine neue Zahl liefern.<br>\(c = 0\): \(x^2 = 0\) gibt nur \(0\). Zusammen sind es \(-3\) und \(0\).<br>\(c = 9\): \(x^2 = 9\) gibt \(3\) und \(-3\), aber \(-3\) gibt es schon. Zusammen sind es \(-3\) und \(3\).<br>'
    r'Für \(c \lt 0\) gibt es nur die Lösung \(-3\), für jedes andere \(c \gt 0\) sind es drei.', 'tuple(n for n in range(-30, 31) if len({-3} | {r for r in (sqrt(max(n, 0)), -sqrt(max(n, 0))) if gleich(r*r, n)}) == 2)', schein=[0, 3, -3], werte=dict(c=['0', '9', '-1'])),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='2.2-3', stufe='zusatz', titel='Eine Zahl bleibt offen', rechner=False, lernen='p4',
  auftrag='Bestimme, was gesucht ist.', teile=[
  t(r'Löse \(\sqrt{x + 8a} - \sqrt{x} = 2\sqrt{a}\) nach \(x\) auf. \(a\) ist positiv.', r'\(x = a\)', r'Auf jede Seite eine Wurzel mit \(x\), dann quadrieren:\[ \sqrt{x + 8a} = 2\sqrt{a} + \sqrt{x} \]\[ x + 8a = 4a + 4\sqrt{ax} + x \]\[ 4a = 4\sqrt{ax} \]\[ a^2 = ax \]Durch \(a\) teilen, das geht wegen \(a \gt 0\): \(x = a\).<br>Probe: \(\sqrt{9a} - \sqrt{a} = 3\sqrt{a} - \sqrt{a} = 2\sqrt{a}\)',
    '[r for r in (a/4, a/2, a, 2*a, 4*a, 8*a) if gleich(sqrt(r + 8*a) - sqrt(r), 2*sqrt(a))][0]', werte=dict(x='a')),
  t(r'Für welche Zahl \(k\) hat \(\frac{x + k}{x - 2} = 3\) keine Lösung?', r'\(k = -2\)', r'Nicht erlaubt ist \(2\). Mit \(x - 2\) multiplizieren:\[ x + k = 3x - 6 \]\[ x = \frac{k + 6}{2} \]Keine Lösung gibt es, wenn dieser Kandidat gerade die verbotene Zahl \(2\) ist:\[ \frac{k + 6}{2} = 2 \]\[ k = -2 \]'
    r'Dann steht links \(\frac{x - 2}{x - 2} = 1\), und \(1\) ist nie \(3\).', "[n for n in range(-9, 10) if los(f'(x + {n})/(x - 2)', '3') == ()][0]", werte=dict(k=['4', '-2'], x=['5', '2'])),
 ]),

 dict(id='z2', kompetenz='2.2-4', stufe='zusatz', titel='Exponent im Exponenten', rechner=True, lernen='p6',
  auftrag='Bestimme alle Lösungen. Gib nicht ganzzahlige Lösungen exakt und auf zwei Dezimalen gerundet an.', teile=[
  t(r'\(2^{3^x} = 100\)', r'\(x = \frac{\ln\left(\log_2(100)\right)}{\ln(3)} \approx 1.72\)', r'Zweimal logarithmieren, von unten nach oben. \(3^x\) ist der Exponent zur Basis \(2\):\[ 3^x = \log_2(100) = \frac{\ln(100)}{\ln(2)} \]\[ x = \frac{\ln\left(\log_2(100)\right)}{\ln(3)} \approx 1.72 \][[ln(ln(100)÷ln(2))÷ln(3)|1.723713239]]', "los('2**(3**x)', '100', -9, 5)[0]"),
  t(r'\(x^{\sqrt{x}} = \sqrt{x^x}\)', r'\(\mathbb{L} = \{1; 4\}\)', r'Definiert für \(x \gt 0\). Logarithmieren:\[ \sqrt{x} \cdot \ln(x) = \frac{x}{2} \cdot \ln(x) \]\[ \ln(x) \cdot \left(\sqrt{x} - \frac{x}{2}\right) = 0 \]\(\ln(x) = 0\) gibt \(x = 1\).<br>\(\sqrt{x} = \frac{x}{2}\) gibt \(x = \frac{x^2}{4}\), also \(x = 4\), denn \(0\) ist nicht erlaubt.<br>'
    r'Probe: \(4^{\sqrt{4}} = 16\) und \(\sqrt{4^4} = 16\)', "menge(*los('x**sqrt(x)', 'sqrt(x**x)', 0.5, 20))"),
  t(r'\(2^{(\log_2(x))^2} + x^{\log_2(x)} = 32\)', r'\(\mathbb{L} = \left\{\frac{1}{4}; 4\right\}\)', r'Die beiden Summanden sind gleich: \(x = 2^{\log_2(x)}\), also ist \(x^{\log_2(x)} = 2^{\log_2(x) \cdot \log_2(x)}\).\[ 2 \cdot 2^{(\log_2(x))^2} = 32 \]\[ 2^{(\log_2(x))^2} = 16 \]\[ (\log_2(x))^2 = 4 \]'
    r'\(\log_2(x) = 2\) gibt \(x = 4\), und \(\log_2(x) = -2\) gibt \(x = \frac{1}{4}\).', "menge(*los('2**(log(2, x)**2) + x**log(2, x)', '32'))"),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='2.2-1, 2.2-5', stufe='anwendung', niveau='einfach', titel='Bedruckte Shirts', rechner=False, lernen='p11', unbekannte='n',
  auftrag=r'Ein Verein lässt Shirts bedrucken. Druckerei A verlangt \(90\) CHF für die Einrichtung und \(15\) CHF pro Shirt. Druckerei B verlangt \(24\) CHF pro Shirt und nichts für die Einrichtung.', teile=[
  t(r'Ab wie vielen Shirts \(n\) ist Druckerei A günstiger? Löse mit einer Ungleichung.', r'\(n \gt 10\), also ab \(11\) Shirts', r'Der Preis bei A muss kleiner sein als bei B:\[ 90 + 15n \lt 24n \]\[ 90 \lt 9n \]\[ n \gt 10 \]Bei \(10\) Shirts kosten beide gleich viel, nämlich \(240\) CHF.', "(bereich('90 + 15*n < 24*n', 'n'), next(i for i in range(99) if 90 + 15*i < 24*i))", werte=dict(n='11')),
  t(r'Für welche Stückzahlen unterscheiden sich die beiden Preise um höchstens \(27\) CHF?', r'\(7 \leq n \leq 13\)', r'Der Unterschied ist der Betrag der Differenz:\[ |90 + 15n - 24n| \leq 27 \]\[ |90 - 9n| \leq 27 \]Durch \(9\) teilen:\[ |10 - n| \leq 3 \]\(n\) ist höchstens \(3\) von \(10\) entfernt, also \(7\) bis \(13\) Shirts.',
    "bereich('abs(90 + 15*n - 24*n) <= 27', 'n')", werte=dict(n='8')),
 ]),

 dict(id='a2', kompetenz='2.2-2', stufe='anwendung', niveau='einfach', titel='Antriebswelle', rechner=True, lernen='p1',
  auftrag=r'Eine Antriebswelle aus Stahl verdreht sich unter Last ein wenig. Bei einem bestimmten Drehmoment beträgt der Verdrehwinkel \(w = \frac{800}{d^4}\) (in Grad, mit dem Durchmesser \(d\) in cm).', bereich=(1, 9), teile=[
  t(r'Die Welle darf sich höchstens um \(1.28\) Grad verdrehen. Wie gross muss der Durchmesser mindestens sein?', r'\(d = 5\) cm', r'Je dicker die Welle, desto kleiner der Winkel. Gesucht ist der Durchmesser, bei dem es genau \(1.28\) Grad sind:\[ \frac{800}{d^4} = 1.28 \]\[ d^4 = \frac{800}{1.28} = 625 \]\[ d = \sqrt[4]{625} = 5 \]Die negative Lösung hat keine Bedeutung, denn \(d\) ist eine Länge.', '(800/1.28)**0.25', werte=dict(w='1.28')),
  t(r'Der Winkel soll nur noch halb so gross sein. Mit welchem Faktor \(k\) muss man den Durchmesser multiplizieren? Runde auf zwei Dezimalen.', r'\(k \approx 1.19\)', r'Aus \(d\) wird \(k \cdot d\), der Winkel wird durch \(k^4\) geteilt:\[ \frac{800}{(k \cdot d)^4} = \frac{1}{k^4} \cdot \frac{800}{d^4} \]\[ \frac{1}{k^4} = \frac{1}{2} \]\[ k^4 = 2 \]\[ k = \sqrt[4]{2} \approx 1.19 \]'
    r'[[2^(1÷4)|1.189207115]]<br>Ein um \(19\,\%\) grösserer Durchmesser halbiert den Winkel, unabhängig von \(d\).', 'wurzel(4, 2)', werte=dict(k='2**0.25')),
 ]),

 dict(id='a3', kompetenz='2.2-1, 2.2-3', stufe='anwendung', niveau='mittel', titel='Leim bestellen', rechner=False, lernen='p14', bereich=(2, 60),
  auftrag=r'Eine Schreinerei braucht jedes Jahr gleich viel Leim. Bestellt sie jedes Mal \(x\) Kanister, so kosten Lieferungen und Lagerplatz zusammen \(K(x) = 5x + \frac{2000}{x}\) (in CHF pro Jahr, mit \(x \gt 0\)).', werte=dict(K='lambda x: 5*x + 2000/x'), teile=[
  t(r'Bei welchen Bestellmengen betragen die Kosten genau \(250\) CHF?', r'\(\mathbb{L} = \{10; 40\}\)', r'\[ 5x + \frac{2000}{x} = 250 \]Mit \(x\) multiplizieren, durch \(5\) teilen und ordnen:\[ x^2 - 50x + 400 = 0 \]\[ (x - 10)(x - 40) = 0 \]Bei \(10\) und bei \(40\) Kanistern.<br>'
    r'Probe: \(50 + 200 = 250\) und \(200 + 50 = 250\)', L('5*x + 2000/x', '250')),
  t(r'Bei welchen Bestellmengen sind es höchstens \(250\) CHF?', r'\(10 \leq x \leq 40\)', r'\[ 5x + \frac{2000}{x} \leq 250 \]\(x\) ist positiv, darum bleibt das Zeichen beim Multiplizieren mit \(x\):\[ 5x^2 - 250x + 2000 \leq 0 \]\[ (x - 10)(x - 40) \leq 0 \]\[ 10 \leq x \leq 40 \]',
    "(bereich('x > 0 and w(\"5*x + 2000/x <= 250\", x)'), w('5*x + 2000/x <= 250', 40), not w('5*x + 2000/x <= 250', 40.01))", werte=dict(x='20')),
  t(r'Kann die Schreinerei die Kosten auf \(180\) CHF senken, indem sie nur die Bestellmenge ändert?', r'Nein, \(\mathbb{L} = \{\,\}\)', r'\[ 5x + \frac{2000}{x} = 180 \]\[ x^2 - 36x + 400 = 0 \]Diskriminante:\[ 36^2 - 4 \cdot 400 = -304 \]Sie ist negativ, es gibt keine Lösung. '
    r'Auch weniger als \(180\) CHF sind nicht möglich: \(x^2 - 36x + 400\) ist immer positiv.', L('5*x + 2000/x', '180')),
 ]),

 dict(id='a4', kompetenz='2.2-1, 2.2-2', stufe='anwendung', niveau='mittel', titel='Der Löschwassertank wird geleert', rechner=False, lernen='p1', unbekannte='t',
  auftrag=r'Beim Entleeren eines Löschwassertanks sinkt der Wasserstand nach \(h = (1.5 - 0.05t)^2\) (in m, mit der Zeit \(t\) in Minuten). Die Formel gilt vom Öffnen des Ventils, bis der Tank leer ist.', teile=[
  t('Wie hoch steht das Wasser am Anfang, und wann ist der Tank leer?', r'\(2.25\) m, leer nach \(30\) Minuten', r'Am Anfang ist die Zeit null: \(1.5^2 = 2.25\)<br>Leer heisst \(h = 0\). Ein Quadrat ist null, wenn die Klammer null ist:\[ 1.5 - 0.05t = 0 \]\[ t = \frac{1.5}{0.05} = 30 \]', "(1.5**2, los('1.5 - 0.05*x', '0')[0])", werte=dict(t='30', h='0')),
  t(r'Wann steht das Wasser noch \(64\) cm hoch?', r'\(t = 14\) Minuten', r'\(64\) cm sind \(0.64\) m:\[ (1.5 - 0.05t)^2 = 0.64 \]Der Exponent ist gerade, es gibt zwei Fälle:<br>\(1.5 - 0.05t = 0.8\) gibt \(t = 14\).<br>\(1.5 - 0.05t = -0.8\) gibt \(t = 46\).<br>Nach \(30\) Minuten ist der Tank schon leer, darum gilt nur \(t = 14\).',
    "[z for z in los('(1.5 - 0.05*x)**2', '0.64') if z <= 30][0]", schein=[14, 46]),
  t(r'Der Füllstandsmelder zeigt Grün, solange das Wasser mindestens \(1\) m hoch steht. Wie lange ist das der Fall?', r'\(0 \leq t \leq 10\), also \(10\) Minuten lang', r'\[ (1.5 - 0.05t)^2 \geq 1 \]Bis der Tank leer ist, ist die Klammer nicht negativ. Darum muss sie mindestens \(1\) sein:\[ 1.5 - 0.05t \geq 1 \]\[ 0.5 \geq 0.05t \]\[ t \leq 10 \]',
    "(bereich('0 <= t <= 30 and (1.5 - 0.05*t)**2 >= 1 - 1e-12', 't'), los('(1.5 - 0.05*x)**2', '1', 0, 30)[0])", werte=dict(t='4')),
 ]),

 dict(id='a5', kompetenz='2.2-1, 2.2-2, 2.2-4', stufe='anwendung', niveau='mittel', titel='Folien am Bürofenster', rechner=True, lernen='p6',
  auftrag=r'Gegen die Sommerhitze werden mehrere Schichten Folie auf ein Fenster geklebt. Eine Schicht der Sorte A lässt \(78\,\%\) des Lichts durch, die nächste wieder \(78\,\%\) davon, und so weiter.', teile=[
  t(r'Es soll weniger als \(35\,\%\) des Lichts durchkommen. Stell eine Ungleichung für die Anzahl Schichten \(n\) auf und löse sie.', r'\(n \gt 4.2\), es braucht \(5\) Schichten', r'\[ 0.78^n \lt 0.35 \]Logarithmieren:\[ n \cdot \ln(0.78) \lt \ln(0.35) \]Der Wert \(\ln(0.78)\) ist negativ, darum dreht sich das Zeichen beim Teilen:\[ n \gt \frac{\ln(0.35)}{\ln(0.78)} \approx 4.2 \][[ln(0.35)÷ln(0.78)|4.225293331]]<br>'
    r'Kontrolle: \(0.78^4 \approx 0.370\) und \(0.78^5 \approx 0.289\)', "(None, next(i for i in range(99) if 0.78**i < 0.35))", werte=dict(n='5')),
  t(r'Eine andere Sorte B soll mit \(3\) Schichten genau \(35\,\%\) durchlassen. Wie viel Prozent lässt eine Schicht davon durch? Runde auf ganze Prozent.', r'\(70\,\%\)', r'Hier steht die Unbekannte in der Basis:\[ p^3 = 0.35 \]\[ p = \sqrt[3]{0.35} \approx 0.70 \][[0.35^(1÷3)|0.7047298732]]', 'wurzel(3, 0.35)', werte=dict(p='wurzel(3, 0.35)')),
 ]),

 dict(id='a6', kompetenz='2.2-3, 2.2-6', stufe='anwendung', niveau='anspruchsvoll', titel='Zwei Dosen aus gleich viel Blech', rechner=True, lernen='p10', unbekannte='r',
  auftrag=r'Eine zylinderförmige Konservendose hat das Volumen \(90\pi\,\text{cm}^3\) (rund \(283\) ml) und die Oberfläche \(78\pi\,\text{cm}^2\). \(r\) ist der Radius und \(h\) die Höhe in cm. '
          r'Es gilt \(V = \pi r^2 h\) und \(S = 2\pi r^2 + 2\pi r h\).', bereich=(2, 8), teile=[
  t(r'Drücke \(h\) durch \(r\) aus und zeige: Für den Radius gilt \(r^3 - 39r + 90 = 0\).', r'\(h = \frac{90}{r^2}\)', r'Volumen: \(\pi r^2 h = 90\pi\) gibt \(h = \frac{90}{r^2}\). In die Oberfläche einsetzen:\[ 2\pi r^2 + 2\pi r \cdot \frac{90}{r^2} = 78\pi \]Durch \(2\pi\) teilen:\[ r^2 + \frac{90}{r} = 39 \]Mit \(r\) multiplizieren und ordnen:\[ r^3 - 39r + 90 = 0 \]',
    '90*pi/(pi*r**2)', werte=dict(r=['3', '-1.5 + sqrt(129)/2'], h=['10', '90/(-1.5 + sqrt(129)/2)**2']), terme=False),
  t(r'Eine Lösung ist \(r = 3\). Bestimme den zweiten möglichen Radius auf zwei Dezimalen.', r'\(r \approx 4.18\)', r'Durch \(r - 3\) dividieren:\[ (r - 3)(r^2 + 3r - 30) = 0 \]\[ r = \frac{-3 \pm \sqrt{129}}{2} \]Nur die positive Lösung ist ein Radius: \(r \approx 4.18\)<br>[[(-3+√(129))÷2|4.178908346]]',
    "los('x**3 - 39*x + 90', '0', 3.5, 9)[0]", schein=[3], werte=dict(r=['3', '-1.5 + sqrt(129)/2'])),
  t('Wie hoch sind die beiden Dosen? Runde auf eine Dezimale.', r'\(10\) cm und \(5.2\) cm', r'Für \(r = 3\): \(h = \frac{90}{3^2} = 10\)<br>Für den zweiten Radius: \(h = \frac{90}{4.1789^2} \approx 5.2\)<br>[[90÷4.1789^2|5.153693089]]<br>Die schlanke und die breite Dose brauchen gleich viel Blech und fassen gleich viel.',
    "(90/3**2, 90/los('x**3 - 39*x + 90', '0', 3.5, 9)[0]**2)", werte=dict(r='3', h=['10', '90/4.1789**2'])),
 ]),
]
