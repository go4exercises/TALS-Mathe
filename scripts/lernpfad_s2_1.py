r"""Lernpfad 2.1 Grundlagen der Gleichungen (Schwerpunktfach): Typ erkennen, Definitionsmenge, Umformungen beurteilen, Strategie, Probe.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Hier ist die Entscheidung geübt (welcher Typ, welcher Weg, stimmt die Lösungsmenge?), darum sind die Gleichungen
gemischt und je Typ einfach. Das ausführliche Üben jedes einzelnen Typs und die Ungleichungen gehören zu 2.2.

HILFEN    los('links', 'rechts', a=…) sucht die Lösungen einer Gleichung auf einem Raster und durch Halbieren, ohne sie umzuformen:
          So ist die pruefung unabhängig vom Lösungsweg. typ('Term') liest den Typ aus der Stelle von x. definiert('Term', x).
"""
import functools
import math
import re

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, figur, graph, kreis, name, schiebe, schrift, strecke

SEITE = dict(datei='lernpfade/gleichungen-strategie.html', nr='2.1', titel='Grundlagen', matrix='s2', nav='s2-1',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Erkennen des Typs bis zu Anwendungen. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Lineare und quadratische Gleichungen lösen, zum Beispiel \(x^2 - 2x - 8 = 0\), Potenzen und Logarithmen '
                       r'wie \(2^5 = 32\) und \(\lg(100) = 2\).',
             vorlink=[('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html'),
                      ('Lernpfad 1.3 Logarithmen', 'lernpfade/logarithmen.html')],
             kurz=['Typ bestimmen', 'Lösen und überprüfen'],
             anwendung='Hier sind die Gleichungstypen gemischt. Entscheide selbst, welcher Weg passt, und prüfe, ob die Lösung zur Sache passt.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[50, 110], vertiefung=[12, 35], zusatz=[8, 12], anwendung=50)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '2.1-1'): 41, ('kern', '2.1-2'): 55, ('vertiefung', '2.1-1'): 3, ('vertiefung', '2.1-2'): 9,
          ('zusatz', '2.1-1'): 2, ('zusatz', '2.1-2'): 2, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/gleichungen-strategie.html#thema={n}') for n in range(1, 10)}


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
_RAUM = dict(log=lambda b, x: math.log(x) / math.log(b), lg=math.log10, ln=math.log, sqrt=math.sqrt, sin=math.sin, e=math.e, pi=math.pi, abs=abs)


def _wert(code, namen):
    """Wert eines Terms oder None, wo er nicht definiert ist."""
    try:
        v = eval(code, {**_RAUM, **namen})
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None if isinstance(v, complex) else v


@functools.lru_cache(None)
def los(links, rechts='0', von=-60, bis=60, **buchstaben):
    """Alle Lösungen von links = rechts im Intervall, aufsteigend; nur Rechnen und Halbieren, keine Umformung."""
    code = compile(f'({links}) - ({rechts})', links, 'eval')
    f = lambda x: _wert(code, {**buchstaben, 'x': x})
    n = 24 * (bis - von)
    xs = [von + i / 24 for i in range(n + 1)]
    ys, treffer = [f(x) for x in xs], []
    for i in range(n + 1):
        y = ys[i]
        if y is None:
            continue
        if abs(y) < 1e-12:
            treffer.append(xs[i])
        elif i < n and ys[i + 1] is not None and abs(ys[i + 1]) >= 1e-12 and y * ys[i + 1] < 0:
            a, b, ya = xs[i], xs[i + 1], y
            for _ in range(90):
                m = (a + b) / 2
                ym = f(m)
                if ym is None:
                    break
                a, ya, b = (m, ym, b) if ya * ym > 0 else (a, ya, m)
            ym = f((a + b) / 2)
            if ym is not None and abs(ym) < 1e-6 * (1 + abs(y) + abs(ys[i + 1])):   # Polstelle: der Wert wird riesig statt null
                treffer.append((a + b) / 2)
        elif 0 < i < n and None not in (ys[i - 1], ys[i + 1]) and abs(y) <= abs(ys[i - 1]) and abs(y) <= abs(ys[i + 1]) and ys[i - 1] * ys[i + 1] > 0:
            a, b = xs[i - 1], xs[i + 1]                          # berührt der Graph die Achse nur, wechselt das Vorzeichen nicht
            for _ in range(200):
                p, q = a + (b - a) / 3, b - (b - a) / 3
                a, b = (a, q) if abs(f(p) or 0) < abs(f(q) or 0) else (p, b)
            if abs(f((a + b) / 2) or 0) < 1e-13:
                treffer.append((a + b) / 2)
    aus = []
    for x in treffer:
        r = round(x, 6)
        x = r if (y := f(r)) is not None and abs(y) < 1e-12 else x
        if not aus or x - aus[-1] > 1e-6:
            aus.append(x)
    return tuple(aus)


def typ(term):
    """Typ der Gleichung aus der Stelle von x im Term (alles auf einer Seite)."""
    for muster, wort in ((r'(?:log|lg|ln)\([^()]*x', 'logarithmische Gleichung'), (r'abs\([^()]*x', 'Betragsgleichung'), (r'sqrt\([^()]*x', 'Wurzelgleichung'),
                         (r'\*\*(?:\([^()]*x|x)', 'Exponentialgleichung'), (r'/(?:\([^()]*x|x)', 'rationale Gleichung')):
        if re.search(muster, term):
            return wort
    y, grad = [eval(term, {**_RAUM, 'x': k}) for k in range(12)], 0
    while max(map(abs, y)) > 1e-6:                               # Differenzen: nach dem Grad n sind alle null
        y, grad = [b - a for a, b in zip(y, y[1:])], grad + 1
    return {2: 'linear', 3: 'quadratisch'}.get(grad, 'Potenzgleichung')


def definiert(term, x):
    return _wert(term, {'x': x}) is not None


def d_menge(term, bedingung):
    """Der Term ist genau für die Zahlen definiert, welche die Bedingung erfüllen."""
    return all(definiert(term, k / 12) == bool(eval(bedingung, {'x': k / 12})) for k in range(-360, 361))


def gleich_null(term, loesungen, anzahl):
    """Alle Lösungen der gegebenen Gleichung sind Nullstellen des Terms."""
    return len(loesungen) == anzahl and all(abs(_wert(term, {'x': z})) < 1e-6 for z in loesungen)


HILFEN = dict(los=los, typ=typ, definiert=definiert, d_menge=d_menge, gleich_null=gleich_null, erfuellt=lambda bedingung, *zahlen: tuple(
    z for z in zahlen if (w := _wert(bedingung, {'x': z})) is not None and w))


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def zwei_graphen():
    svg = graph('Koordinatensystem mit zwei Graphen: eine nach oben geöffnete Parabel f mit dem Scheitel (1 | −4) und eine steigende Gerade g.',
                 (-4, 6, -6, 7), [dict(f=lambda x: x * x - 2 * x - 3, name='f', bei=-2, dx=-14, dy=4), dict(f=lambda x: x + 1, name='g', bei=5.2, dx=-4, dy=-10)],
                 einheit=(26, 26), text=(1, 1))
    return schiebe(svg, ('−1', -14, -20, 0), ('3', 6, 0, 0), ('−1', 23, 0, 1), ('−2', 23, 0, 1), ('1', 0, -8, 1))   # frei von beiden Graphen


def kubisch():
    """f(x) = x³ − 3x + 1 mit Hochpunkt (−1 | 3) und Tiefpunkt (1 | −1)."""
    svg = graph('Graph von f: Er steigt bis zum Hochpunkt H(−1 | 3), fällt bis zum Tiefpunkt T(1 | −1) und steigt dann ohne Ende.', (-4, 4, -5, 7),
                 [dict(f=lambda x: x ** 3 - 3 * x + 1, name='f', bei=2.2, dx=12, dy=4)],
                 [dict(x=-1, y=3, name='H', dx=-13, dy=-7), dict(x=1, y=-1, name='T', dx=12, dy=15)], einheit=(34, 24))
    return schiebe(svg, ('−2', -12, 0, 0), ('2', -14, 0, 1))


def hoch(basis, exponent):
    return f'{basis}<tspan dy="-6" font-size="11">{exponent}</tspan>'


def drei_schnittpunkte():
    return graph('Exponentialkurve und Parabel schneiden sich dreimal: links der y-Achse, bei 2 und bei 4.', (-3, 5, -2, 18),
                 [dict(f=lambda x: 2 ** x, farbe=BLAU, name=hoch('2', 'x'), bei=-2.4, dx=-4, dy=-8),
                  dict(f=lambda x: x * x, farbe=ORANGE, name=hoch('x', '2'), bei=-2.5, dx=18, dy=4)],
                 [(los('2**x', 'x**2', -3, 0)[0], los('2**x', 'x**2', -3, 0)[0] ** 2), (2, 4), (4, 16)], schritt=(1, 2), einheit=(34, 11), text=(1, 2))


def leitung():
    X = lambda m: 34 + 2.9 * m
    oben, unten = 34, 150
    mass = lambda a, b, y: (strecke(X(a), y, X(b), y, GRAU, 1.2), strecke(X(a), y - 5, X(a), y + 5, GRAU, 1.2), strecke(X(b), y - 5, X(b), y + 5, GRAU, 1.2))
    return figur('Ein Haus H liegt 40 m vertikal über dem Punkt F an einer geraden Strasse. Der Anschluss S liegt 100 m von F entfernt an der '
                 'Strasse. Dazwischen liegt der Punkt P im Abstand x von F. Die Leitung führt gerade von H nach P und dann der Strasse entlang nach S.', 360, 226,
                 strecke(X(-6), unten + 1, X(106), unten + 1, GRAU, 9), strecke(X(0), oben, X(0), unten, SCHWARZ, 1.3, '5 4'),
                 f'<path d="M{X(0) + 11:.0f} {unten - 4}v-11h-11" stroke="{GRAU}" stroke-width="1.2" fill="none"/>',
                 strecke(X(0), oben, X(47), unten, ORANGE, 3), strecke(X(47), unten, X(100), unten, ORANGE, 3),
                 *[kreis(x, y, 4, SCHWARZ, 1, SCHWARZ) for x, y in ((X(0), oben), (X(0), unten), (X(47), unten), (X(100), unten))],
                 name(X(0) + 2, oben - 12, 'H'), name(X(0) - 14, unten - 8, 'F'), name(X(47) + 6, unten - 12, 'P'), name(X(100) + 2, unten - 12, 'S'),
                 schrift(X(0) - 6, 92, '40', SCHWARZ, 14, 'end'), *mass(0, 47, unten + 18), name(X(23.5), unten + 35, 'x'),
                 *mass(0, 100, unten + 48), schrift(X(50), unten + 65, '100', SCHWARZ, 14))


def kugeltank():
    mx, my, r = 130, 118, 96
    h = 1.24 * r                                                 # Füllhöhe nur als Beispiel, nicht der gesuchte Wert
    y = my + r - h
    b = math.sqrt(r * r - (y - my) ** 2)
    return figur('Querschnitt eines Kugeltanks mit dem Radius 1.5 m, bis zur Höhe h mit Wasser gefüllt.', 330, 232,
                 f'<path d="M{mx - b:.1f} {y:.1f}A{r} {r} 0 1 0 {mx + b:.1f} {y:.1f}Z" fill="{BLAU}" fill-opacity="0.16"/>', kreis(mx, my, r, SCHWARZ, 2),
                 strecke(mx - b, y, mx + b, y, BLAU, 2), kreis(mx, my, 3, SCHWARZ, 1, SCHWARZ),
                 strecke(mx, my, mx - r * math.cos(0.6), my + r * math.sin(0.6), SCHWARZ, 1.4), schrift(mx - 30, my + 42, '1.5 m', SCHWARZ, 14, 'start').replace('#fff', '#dae3ec'),
                 strecke(mx, my + r, 270, my + r, GRAU, 1.2, '4 3'), strecke(mx + b, y, 270, y, GRAU, 1.2, '4 3'),
                 strecke(258, my + r, 258, y, ORANGE, 1.8), strecke(253, my + r, 263, my + r, ORANGE, 1.8), strecke(253, y, 263, y, ORANGE, 1.8),
                 name(276, (my + r + y) / 2 + 5, 'h', ORANGE, 17))


AUFGABEN = [

 # ══ 2.1-1 Typ bestimmen: Kern ═════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='2.1-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(4\) ist eine Lösung der Gleichung \(x^2 - 3x = 4\).', 'Richtig',
    r'Für \(x\) die Zahl \(4\) einsetzen: links \(4^2 - 3 \cdot 4 = 16 - 12 = 4\), rechts \(4\). Beide Seiten sind gleich.', 'gleich(4**2 - 3*4, 4)', schein=[4]),
  t(r'\(\mathbb{L} = \{\,\}\) heisst: Die einzige Lösung ist \(0\).', 'Falsch',
    r'\(\{\,\}\) ist die leere Menge: Es gibt keine Lösung. Ist \(0\) die einzige Lösung, schreibt man \(\mathbb{L} = \{0\}\).', 'len(menge()) == 1'),
  t(r'Eine Zahl, die nicht zur Definitionsmenge gehört, kann trotzdem eine Lösung sein.', 'Falsch',
    r'Für eine solche Zahl hat mindestens eine Seite keinen Wert, zum Beispiel \(\frac{1}{x - 6}\) für \(x = 6\). Dann kann die Gleichung auch nicht stimmen.', "definiert('1/(x-6)', 6)", schein=[6]),
  t(r'\(4x = 10\) hat in der Grundmenge \(\mathbb{Z}\) keine Lösung, in \(\mathbb{Q}\) aber schon.', 'Richtig', r'\(x = \frac{10}{4} = 2.5\) ist keine ganze Zahl, aber ein Bruch zweier ganzer Zahlen.', "los('4*x', '10') == (2.5,)", schein=[2.5]),
  t(r'\(x + 5 = 9\) und \(x^2 = 16\) sind äquivalent, denn \(4\) löst beide Gleichungen.', 'Falsch',
    r'Äquivalent heisst: Die ganzen Lösungsmengen sind gleich. \(x + 5 = 9\) hat nur die Lösung \(4\), \(x^2 = 16\) hat auch die Lösung \(-4\).', "los('x+5', '9') == los('x**2', '16')", schein=[4, -4]),
 ]),

 dict(id='k2', kompetenz='2.1-1', stufe='kern', titel='Zahlen einsetzen', rechner=False, lernen='p1',
  auftrag=r'Welche der Zahlen \(-3\), \(-1\), \(0\), \(2\) und \(5\) machen die Aussage wahr? Setze ein, ohne umzuformen.', teile=[
  t(r'\(\sqrt{x + 4} = x - 2\)', r'\(5\)', r'\(\sqrt{5 + 4} = 3\) und \(5 - 2 = 3\).<br>Bei den anderen Zahlen ist die rechte Seite null oder negativ, die Wurzel links aber positiv.',
    "erfuellt('sqrt(x + 4) == x - 2', -3, -1, 0, 2, 5)", terme=False, schein=[5]),
  t(r'\(\frac{6}{x} = x + 1\)', r'\(-3\) und \(2\)', r'\(\frac{6}{-3} = -2\) und \(-3 + 1 = -2\).<br>\(\frac{6}{2} = 3\) und \(2 + 1 = 3\).<br>\(0\) darf man nicht einsetzen, denn durch null teilt man nicht. Bei \(-1\) steht links \(-6\) und rechts \(0\), bei \(5\) links \(1.2\) und rechts \(6\).',
    "erfuellt('6/x == x + 1', -3, -1, 0, 2, 5)", terme=False, schein=[-3, 2]),
  t(r'\(x^2 \lt 5\)', r'\(-1\), \(0\) und \(2\)', r'Die Quadrate sind der Reihe nach \(9\), \(1\), \(0\), \(4\) und \(25\). Kleiner als \(5\) sind \(1\), \(0\) und \(4\).',
    "erfuellt('x**2 < 5', -3, -1, 0, 2, 5)", terme=False, schein=[-1, 0, 2]),
 ]),

 dict(id='k3', kompetenz='2.1-1', stufe='kern', titel='Zuordnen: Welcher Typ?', rechner=False, lernen='p5',
  auftrag='Bestimme den Typ, ohne die Gleichung zu lösen. Jeder Typ kommt einmal vor.',
  auswahl=['linear', 'quadratisch', 'Potenzgleichung', 'Wurzelgleichung', 'rationale Gleichung', 'Exponentialgleichung', 'logarithmische Gleichung', 'Betragsgleichung'], teile=[
  t(r'\(6^x = 40\)', 'Exponentialgleichung', r'\(x\) steht im Exponenten.', "typ('6**x - 40') == 'Exponentialgleichung'", schein=[math.log(40, 6)]),
  t(r'\(\frac{x}{6} + 6 = 40\)', 'linear', r'\(x\) steht nur in der ersten Potenz. Im Nenner steht eine Zahl, darum ist es keine rationale Gleichung.', "typ('x/6 + 6 - 40') == 'linear'", schein=[204]),
  t(r'\(\sqrt{40 - x} = 6\)', 'Wurzelgleichung', r'\(x\) steht unter der Wurzel.', "typ('sqrt(40 - x) - 6') == 'Wurzelgleichung'", schein=[4]),
  t(r'\(x^6 = 40\)', 'Potenzgleichung', r'\(x\) steht in der Basis, der Exponent ist eine Zahl.', "typ('x**6 - 40') == 'Potenzgleichung'", schein=[40 ** (1 / 6)]),
  t(r'\(\sqrt{6} \cdot x^2 - x = 40\)', 'quadratisch', r'Die höchste Potenz von \(x\) ist \(x^2\). Unter der Wurzel steht nur die Zahl \(6\).', "typ('sqrt(6)*x**2 - x - 40') == 'quadratisch'", schein=[(1 + math.sqrt(1 + 160 * math.sqrt(6))) / 2 / math.sqrt(6)]),
  t(r'\(\log_6(x + 40) = 2\)', 'logarithmische Gleichung', r'\(x\) steht im Logarithmus. Man sagt auch Logarithmusgleichung.', "typ('log(6, x + 40) - 2') == 'logarithmische Gleichung'", schein=[-4]),
  t(r'\(|6x - 40| = 6\)', 'Betragsgleichung', r'\(x\) steht zwischen Betragsstrichen.', "typ('abs(6*x - 40) - 6') == 'Betragsgleichung'", schein=[46 / 6]),
  t(r'\(\frac{40}{x - 6} = x\)', 'rationale Gleichung', r'\(x\) steht im Nenner. Man sagt auch Bruchgleichung.', "typ('40/(x - 6) - x') == 'rationale Gleichung'", schein=[10]),
 ]),

 dict(id='k4', kompetenz='2.1-1', stufe='kern', titel='Auf den zweiten Blick', rechner=False, lernen='p5',
  auftrag='Vereinfache zuerst. Nenne dann den Typ und die Lösungsmenge.', teile=[
  t(r'\(x(x - 4) = x^2 + 8\)', r'linear, \(\mathbb{L} = \{-2\}\)', r'Ausmultiplizieren:\[ x^2 - 4x = x^2 + 8 \]\(x^2\) fällt auf beiden Seiten weg, die Gleichung ist linear:\[ -4x = 8 \]\[ x = -2 \]',
    "(typ('x*(x-4) - x**2 - 8') == 'linear', menge(*los('x*(x-4)', 'x**2+8')))"),
  t(r'\(\frac{x + 2}{5} = \frac{x}{3}\)', r'linear, \(\mathbb{L} = \{3\}\)', r'In den Nennern steht kein \(x\). Beide Seiten mit \(15\) multiplizieren:\[ 3(x + 2) = 5x \]\[ 3x + 6 = 5x \]\[ x = 3 \]',
    "(typ('(x+2)/5 - x/3') == 'linear', menge(*los('(x+2)/5', 'x/3')))"),
  t(r'\((x + 1)(x - 1) = 2x^2 + x - 13\)', r'quadratisch, \(\mathbb{L} = \{-4; 3\}\)', r'Links steht die dritte binomische Formel:\[ x^2 - 1 = 2x^2 + x - 13 \]\[ x^2 + x - 12 = 0 \]\[ (x - 3)(x + 4) = 0 \]\[ x = 3 \text{ oder } x = -4 \]',
    "(typ('(x+1)*(x-1) - 2*x**2 - x + 13') == 'quadratisch', menge(*los('(x+1)*(x-1)', '2*x**2+x-13')))"),
  t(r'\(3^x \cdot 3^x = \frac{1}{9}\)', r'Exponentialgleichung, \(\mathbb{L} = \{-1\}\)', r'Gleiche Basis, also die Exponenten addieren:\[ 3^{2x} = 3^{-2} \]Die Exponenten sind gleich:\[ 2x = -2 \]\[ x = -1 \]',
    "(typ('3**x*3**x - 1/9') == 'Exponentialgleichung', menge(*los('3**x*3**x', '1/9')))"),
 ]),

 dict(id='k5', kompetenz='2.1-1', stufe='kern', titel='Zuordnen: Womit beginnst du?', rechner=False, lernen='p6',
  auftrag='Welcher Anfang führt zum Ziel? Lösen musst du nicht. Ein Anfang darf mehrmals vorkommen.',
  auswahl=['isolieren und umkehren', 'auf null bringen und ausklammern', r'einen Term durch \(u\) ersetzen', 'mit Graph oder Tabelle annähern'], teile=[
  t(r'\(3(x - 5)^4 = 48\)', 'isolieren und umkehren', r'\(x\) kommt nur einmal vor. Von aussen nach innen: durch \(3\) teilen, vierte Wurzel ziehen (zwei Fälle, \(x - 5 = 2\) oder \(x - 5 = -2\)), \(5\) addieren.', "los('3*(x-5)**4', '48') == (3, 7)", schein=[3, 7]),
  t(r'\(x^3 = 11x\)', 'auf null bringen und ausklammern', r'\[ x^3 - 11x = 0 \]\[ x(x^2 - 11) = 0 \]Dividieren durch \(x\) würde die Lösung \(0\) verlieren.', "0 in los('x**3', '11*x')", schein=[0]),
  t(r'\(9^x - 6 \cdot 3^x = 27\)', r'einen Term durch \(u\) ersetzen', r'\(9^x = (3^x)^2\). Mit \(u = 3^x\) wird die Gleichung quadratisch: \(u^2 - 6u = 27\).', "typ('x**2 - 6*x - 27') == 'quadratisch' and gleich(9**1.7, (3**1.7)**2)", schein=[2], werte=dict(u='9')),
  t(r'\(8 - 2\sqrt{x + 1} = 2\)', 'isolieren und umkehren', r'\(x\) kommt nur einmal vor. Zuerst die Wurzel allein stellen, \(\sqrt{x + 1} = 3\), dann quadrieren.', "los('8 - 2*sqrt(x+1)', '2') == (8,)", schein=[8]),
  t(r'\(2^x = 9 - x\)', 'mit Graph oder Tabelle annähern', r'\(x\) steht im Exponenten und ausserhalb. Es lässt sich weder isolieren noch ausklammern, und kein Term kommt mehrfach vor. '
    r'Die Graphen zeigen eine Lösung: \(2^x\) steigt, \(9 - x\) fällt. Bei \(2\) steht links \(4\) und rechts \(7\), bei \(3\) links \(8\) und rechts \(6\). Die Lösung liegt also zwischen \(2\) und \(3\).',
    "len(los('2**x', '9-x', -20, 20)) == 1 and 2 < los('2**x', '9-x', -20, 20)[0] < 3", schein=[los('2**x', '9-x', -20, 20)[0]]),
 ]),

 dict(id='k6', kompetenz='2.1-1', stufe='kern', titel='Eine Formel, vier Gleichungen', rechner=False, lernen='p5',
  auftrag=r'Es gilt \(y = a \cdot x^n + c\) mit \(x \gt 0\). Drei der vier Grössen rechts sind gegeben, dazu \(y = 200\). Welcher Gleichungstyp entsteht für die gesuchte Grösse? Berechne sie.', teile=[
  t(r'\(x = 3\), \(n = 4\), \(c = 38\); gesucht \(a\)', r'linear, \(a = 2\)', r'\(a\) ist nur mit einer Zahl multipliziert.\[ 200 = a \cdot 3^4 + 38 \]\[ 162 = 81a \]\[ a = 2 \]', '(200 - 38)/3**4'),
  t(r'\(a = 2\), \(n = 3\), \(c = -50\); gesucht \(x\)', r'Potenzgleichung, \(x = 5\)', r'\(x\) steht in der Basis.\[ 200 = 2x^3 - 50 \]\[ x^3 = 125 \]\[ x = \sqrt[3]{125} = 5 \]', "los('2*x**3 - 50', '200')[0]"),
  t(r'\(a = 3\), \(x = 2\), \(c = 8\); gesucht \(n\)', r'Exponentialgleichung, \(n = 6\)', r'\(n\) steht im Exponenten.\[ 200 = 3 \cdot 2^n + 8 \]\[ 192 = 3 \cdot 2^n \]\[ 2^n = 64 = 2^6 \]\[ n = 6 \]', "los('3*2**x + 8', '200')[0]"),
  t(r'\(a = 5\), \(x = 6\), \(n = 2\); gesucht \(c\)', r'linear, \(c = 20\)', r'\(c\) ist ein Summand. Die Potenz enthält nur Zahlen.\[ 200 = 5 \cdot 6^2 + c \]\[ c = 200 - 180 = 20 \]', '200 - 5*6**2'),
 ]),

 dict(id='k7', kompetenz='2.1-1', stufe='kern', titel='Was darf man einsetzen?', rechner=False, lernen='p1',
  auftrag=r'Gib die Definitionsmenge als Bedingung für \(x\) oder als Intervall an. Lösen musst du nicht.', teile=[
  t(r'\(\frac{5}{2x - 7} = 3\)', r'\(x \neq \frac{7}{2}\)', r'Ein Nenner darf nicht null sein: \(2x - 7 \neq 0\), also \(x \neq \frac{7}{2}\).<br>Als Menge: \(\mathbb{D} = \mathbb{R} \setminus \{\frac{7}{2}\}\).', '''bereich("definiert('5/(2*x-7)', x)")''', schein=[13 / 3]),
  t(r'\(\sqrt{9 - 2x} = x\)', r'\(x \leq \frac{9}{2}\)', r'Unter der Wurzel darf keine negative Zahl stehen:\[ 9 - 2x \geq 0 \]\[ 9 \geq 2x \]\[ x \leq \frac{9}{2} \]', '''bereich("definiert('sqrt(9-2*x)', x)")''', schein=[math.sqrt(10) - 1]),
  t(r'\(\lg(3x + 12) = 1\)', r'\(x \gt -4\)', r'Einen Logarithmus gibt es nur von positiven Zahlen, null ist nicht erlaubt:\[ 3x + 12 \gt 0 \]\[ x \gt -4 \]', '''bereich("definiert('lg(3*x+12)', x)")''', schein=[-2 / 3]),
  t(r'\(\sqrt{\frac{4}{x} - 1} = 2\)', r'\(\mathbb{D} = \left]0; 4\right]\)', r'\(x \neq 0\), und der Radikand darf nicht negativ sein:\[ \frac{4}{x} - 1 = \frac{4 - x}{x} \geq 0 \]Für \(x \lt 0\) ist der Bruch negativ. Für \(x \gt 0\) entscheidet der Zähler: \(4 - x \geq 0\), also \(x \leq 4\).', '''bereich("definiert('sqrt(4/x-1)', x)")''', schein=[0.8, -1]),
  t(r'\(\sqrt{\frac{5}{x} - \frac{2}{x - 6}} = 2\)', r'\(\mathbb{D} = \left]0; 6\right[ \cup \left[10; +\infty\right[\)', r'\(x \neq 0\) und \(x \neq 6\). Der Radikand darf nicht negativ sein. Auf einen Bruch bringen:\[ \frac{5(x - 6) - 2x}{x(x - 6)} = \frac{3(x - 10)}{x(x - 6)} \geq 0 \]Das Vorzeichen kann nur bei \(0\), \(6\) und \(10\) wechseln. In jedem Abschnitt eine Zahl einsetzen:<br>\(-1\) gibt \(\frac{-33}{7}\), negativ. \(1\) gibt \(\frac{-27}{-5}\), positiv.<br>\(7\) gibt \(\frac{-9}{7}\), negativ. \(11\) gibt \(\frac{3}{55}\), positiv.<br>\(10\) gehört dazu, denn dort ist der Bruch null.', '''bereich("definiert('sqrt(5/x-2/(x-6))', x)")''', schein=[(27 + math.sqrt(249)) / 8]),
 ]),

 dict(id='k8', kompetenz='2.1-1', stufe='kern', titel='Zuordnen: Welche Definitionsmenge?', rechner=False, lernen='p1',
  auftrag='Welche Definitionsmenge hat die Gleichung? Jede Menge kommt einmal vor.',
  auswahl=[r'\(\mathbb{R}\)', r'\(\mathbb{R} \setminus \{1; 6\}\)', r'\(\left]1; 6\right[\)', r'\(\left[1; 6\right]\)', r'\(\left]6; +\infty\right[\)', r'\(\left]-\infty; 1\right] \cup \left[6; +\infty\right[\)', r'\(\{\,\}\)'], teile=[
  t(r'\(\frac{4}{x - 1} = \frac{9}{x - 6}\)', r'\(\mathbb{R} \setminus \{1; 6\}\)', r'Kein Nenner darf null sein: \(x \neq 1\) und \(x \neq 6\).', "d_menge('4/(x-1) - 9/(x-6)', 'x not in (1, 6)')", schein=[-3]),
  t(r'\(\log_2(x - 1) + \log_2(6 - x) = 2\)', r'\(\left]1; 6\right[\)', r'Einen Logarithmus gibt es nur von positiven Zahlen: \(x \gt 1\) und \(x \lt 6\). Die Randzahlen gehören nicht dazu.', "d_menge('log(2, x-1) + log(2, 6-x)', '1 < x < 6')", schein=[2]),
  t(r'\(\sqrt{x - 1} \cdot \sqrt{6 - x} = 2\)', r'\(\left[1; 6\right]\)', r'Unter einer Wurzel darf keine negative Zahl stehen: \(x \geq 1\) und \(x \leq 6\). Die Randzahlen gehören dazu, denn \(\sqrt{0} = 0\).', "d_menge('sqrt(x-1)*sqrt(6-x)', '1 <= x <= 6')", schein=[2]),
  t(r'\(|x - 1| = 6x\)', r'\(\mathbb{R}\)', r'Einen Betrag kann man von jeder Zahl bilden. Es gibt keinen Nenner, keine Wurzel und keinen Logarithmus.', "d_menge('abs(x-1) - 6*x', 'True')", schein=[1 / 7]),
  t(r'\(\log_2(x - 1) - \log_2(x - 6) = 1\)', r'\(\left]6; +\infty\right[\)', r'\(x \gt 1\) und \(x \gt 6\) müssen beide gelten. Das ist für \(x \gt 6\) der Fall.', "d_menge('log(2, x-1) - log(2, x-6)', 'x > 6')", schein=[11]),
  t(r'\(\sqrt{x^2 - 7x + 6} = 6\)', r'\(\left]-\infty; 1\right] \cup \left[6; +\infty\right[\)', r'\(x^2 - 7x + 6 = (x - 1)(x - 6)\). Unter der Wurzel darf keine negative Zahl stehen: \((x - 1)(x - 6) \geq 0\). Zwischen \(1\) und \(6\) haben die Faktoren verschiedene Vorzeichen, dort ist das Produkt negativ. Zum Beispiel gibt \(2\) das Produkt \(1 \cdot (-4) = -4\).', "d_menge('sqrt(x**2-7*x+6)', 'x <= 1 or x >= 6')", schein=[10]),
  t(r'\(\sqrt{1 - x} = \lg(x - 6)\)', r'\(\{\,\}\)', r'Die Wurzel verlangt \(x \leq 1\), der Logarithmus \(x \gt 6\). Beides zugleich ist nicht möglich.', "d_menge('sqrt(1-x) - lg(x-6)', 'False')", schein=[0, 7]),
 ]),

 # ══ 2.1-1 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='2.1-1', stufe='vertiefung', titel='Zwei Typen ineinander', rechner=False, lernen='p5',
  auftrag='Nenne die Typen, die ineinander stecken, von aussen nach innen. Bestimme die Lösungsmenge.', teile=[
  t(r'\(\log_3\!\left(\sqrt{x + 2}\right) = 1\)', r'Logarithmus, darin eine Wurzel; \(\mathbb{L} = \{7\}\)', r'Zuerst den Logarithmus umkehren:\[ \sqrt{x + 2} = 3^1 \]Dann die Wurzel:\[ x + 2 = 9 \]\[ x = 7 \]Probe: \(\log_3\!\left(\sqrt{9}\right) = \log_3(3) = 1\)', "menge(*los('log(3, sqrt(x+2))', '1'))"),
  t(r'\(2^{|x - 1|} = 8\)', r'Exponentialgleichung, darin ein Betrag; \(\mathbb{L} = \{-2; 4\}\)', r'\(8 = 2^3\), also sind die Exponenten gleich:\[ |x - 1| = 3 \]\[ x - 1 = 3 \text{ oder } x - 1 = -3 \]\[ x = 4 \text{ oder } x = -2 \]', "menge(*los('2**abs(x-1)', '8'))"),
  t(r'\(\sqrt{x^2 + 6x + 9} = 2\)', r'Wurzel, darin ein quadratischer Term; \(\mathbb{L} = \{-5; -1\}\)', r'Unter der Wurzel steht ein Quadrat: \(\sqrt{(x + 3)^2} = |x + 3|\).\[ |x + 3| = 2 \]\[ x + 3 = 2 \text{ oder } x + 3 = -2 \]\[ x = -1 \text{ oder } x = -5 \]Wer aus der Wurzel \(x + 3\) statt \(|x + 3|\) macht, verliert die Lösung \(-5\). Auch Quadrieren führt zum Ziel.', "menge(*los('sqrt(x**2+6*x+9)', '2'))"),
 ]),

 dict(id='z1', kompetenz='2.1-1', stufe='zusatz', titel='Oben und unten', rechner=False, lernen='p5',
  auftrag=r'\(x\) steht in der Basis und im Exponenten. Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^{x - 4} = x^2\) mit \(x \gt 0\)', r'\(\mathbb{L} = \{1; 6\}\)', r'Links und rechts steht dieselbe Basis \(x\). Sind die Exponenten gleich, so sind auch die Potenzen gleich: \(x - 4 = 2\) gibt \(x = 6\).<br>'
    r'Das ist nicht alles. Zur Basis \(1\) ist jede Potenz \(1\), der Exponent spielt keine Rolle. Auch \(1\) ist eine Lösung: \(1^{-3} = 1\) und \(1^2 = 1\).<br>'
    r'Bei jeder anderen positiven Basis geben verschiedene Exponenten verschiedene Werte. Mehr Lösungen gibt es nicht.', "menge(*los('x**(x-4)', 'x**2', 0, 12))", schein=[1, 6]),
  t(r'\((x - 2)^{x^2 - 9} = 1\)', r'\(\mathbb{L} = \{-3; 1; 3\}\)', r'Bei negativer Basis ist die Potenz nur für ganzzahlige Exponenten definiert. Eine Potenz ist in drei Fällen \(1\):<br>1. Der Exponent ist null und die Basis nicht: \(x^2 - 9 = 0\) gibt \(x = 3\) und \(x = -3\). Die Basis ist dann \(1\) und \(-5\).<br>2. Die Basis ist \(1\): \(x - 2 = 1\) gibt nochmals \(x = 3\).<br>3. Die Basis ist \(-1\) und der Exponent gerade: \(x - 2 = -1\) gibt \(x = 1\), und \((-1)^{-8} = 1\).',
    'menge(*[z for z in range(-10, 11) if z != 2 and gleich((z - 2.0)**(z*z - 9), 1)])'),
 ]),

 # ══ 2.1-2 Lösen und überprüfen: Kern ══════════════════════════════════════════════════════════════
 dict(id='k9', kompetenz='2.1-2', stufe='kern', titel='Zuordnen: Was macht der Schritt?', rechner=False, lernen='p2',
  auftrag='Aus der ersten Gleichung wird die zweite. Wie verändert sich dabei die Lösungsmenge?',
  auswahl=['sie bleibt gleich', 'sie wird grösser', 'sie wird kleiner'], teile=[
  t(r'\(4x - 9 = x\) \(\;\to\;\) \(3x = 9\)', 'sie bleibt gleich', r'Beidseitig \(x\) subtrahiert und \(9\) addiert. Das sind Äquivalenzumformungen, beide Gleichungen haben die Lösung \(3\).', "los('4*x-9', 'x') == los('3*x', '9')", schein=[3]),
  t(r'\(x^2 = 14x\) \(\;\to\;\) \(x = 14\)', 'sie wird kleiner', r'Beidseitig durch \(x\) dividiert. \(x\) kann null sein: Die Lösung \(0\) ging verloren.', "len(los('x**2', '14*x')) > len(los('x', '14'))", schein=[14]),
  t(r'\(\sqrt{2x + 8} = x\) \(\;\to\;\) \(2x + 8 = x^2\)', 'sie wird grösser', r'Beidseitig quadriert. Die zweite Gleichung hat die Lösungen \(-2\) und \(4\). Bei \(-2\) steht links \(\sqrt{4} = 2\), rechts aber \(-2\): eine Scheinlösung.', "len(los('sqrt(2*x+8)', 'x')) < len(los('2*x+8', 'x**2'))", schein=[4]),
  t(r'\(\frac{x^2}{x - 9} = \frac{81}{x - 9}\) \(\;\to\;\) \(x^2 = 81\)', 'sie wird grösser', r'Beidseitig mit \(x - 9\) multipliziert. Die Zahl \(9\) löst die zweite Gleichung, gehört aber nicht zur Definitionsmenge der ersten.', "len(los('x**2/(x-9)', '81/(x-9)')) < len(los('x**2', '81'))", schein=[-9]),
  t(r'\(\lg(x^2) = 6\) \(\;\to\;\) \(2\lg(x) = 6\)', 'sie wird kleiner', r'Links darf \(x\) negativ sein: \(-1000\) und \(1000\) sind Lösungen. \(\lg(x)\) gibt es nur für \(x \gt 0\), darum bleibt nur \(1000\).', "len(los('lg(x**2)', '6', -1010, 1010)) > len(los('2*lg(x)', '6', -1010, 1010))", schein=[1000]),
 ]),

 dict(id='k10', kompetenz='2.1-2', stufe='kern', titel='Quer durch die Typen', rechner=False, lernen='p7',
  auftrag='Bestimme die Lösungsmenge und mach die Probe.', teile=[
  t(r'\(5(x - 2) = 3 - (x + 1)\)', r'\(\mathbb{L} = \{2\}\)', r'Das Minus gilt für die ganze Klammer:\[ 5x - 10 = 2 - x \]\[ 6x = 12 \]\[ x = 2 \]Probe: links \(5 \cdot 0 = 0\), rechts \(3 - 3 = 0\)', "menge(*los('5*(x-2)', '3-(x+1)'))"),
  t(r'\(2 \cdot 5^x - 3 = 247\)', r'\(\mathbb{L} = \{3\}\)', r'Zuerst die Potenz allein stellen:\[ 2 \cdot 5^x = 250 \]\[ 5^x = 125 = 5^3 \]\[ x = 3 \]Probe: \(2 \cdot 125 - 3 = 247\)', "menge(*los('2*5**x-3', '247', -20, 20))"),
  t(r'\(|2x + 5| = 13\)', r'\(\mathbb{L} = \{-9; 4\}\)', r'Zwei Fälle:\[ 2x + 5 = 13 \text{ oder } 2x + 5 = -13 \]\[ x = 4 \text{ oder } x = -9 \]Probe: \(|8 + 5| = 13\) und \(|-18 + 5| = 13\)', "menge(*los('abs(2*x+5)', '13'))"),
  t(r'\(\frac{4}{x - 3} = x\)', r'\(\mathbb{L} = \{-1; 4\}\)', r'Definiert für \(x \neq 3\). Mit \(x - 3\) multiplizieren:\[ 4 = x^2 - 3x \]\[ x^2 - 3x - 4 = 0 \]\[ (x - 4)(x + 1) = 0 \]Probe: \(\frac{4}{1} = 4\) und \(\frac{4}{-4} = -1\)', "menge(*los('4/(x-3)', 'x'))"),
  t(r'\(4 - \lg(x + 1) = 2\)', r'\(\mathbb{L} = \{99\}\)', r'Definiert für \(x \gt -1\). Den Logarithmus allein stellen und als Potenz schreiben:\[ \lg(x + 1) = 2 \]\[ x + 1 = 10^2 \]\[ x = 99 \]Probe: \(4 - \lg(100) = 4 - 2 = 2\)', "menge(*los('4-lg(x+1)', '2', -10, 200))"),
  t(r'\(\sqrt{x + 12} = x\)', r'\(\mathbb{L} = \{4\}\)', r'Quadrieren, das kann Scheinlösungen bringen:\[ x + 12 = x^2 \]\[ x^2 - x - 12 = 0 \]\[ (x - 4)(x + 3) = 0 \]Probe mit \(4\): \(\sqrt{16} = 4\). Probe mit \(-3\): links \(\sqrt{9} = 3\), rechts \(-3\), das ist eine Scheinlösung.', "menge(*los('sqrt(x+12)', 'x'))", schein=[-3]),
 ]),

 dict(id='k11', kompetenz='2.1-2', stufe='kern', titel='Links und rechts dasselbe', rechner=False, lernen='p4',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\((x + 2)(x - 5) = 3(x + 2)\)', r'\(\mathbb{L} = \{-2; 8\}\)', r'\(x + 2\) ist ein gemeinsamer Faktor. Alles auf eine Seite, dann ausklammern:\[ (x + 2)(x - 5) - 3(x + 2) = 0 \]\[ (x + 2)(x - 8) = 0 \]\[ x = -2 \text{ oder } x = 8 \]', "menge(*los('(x+2)*(x-5)', '3*(x+2)'))"),
  t(r'\(x \cdot 2^x = 8x\)', r'\(\mathbb{L} = \{0; 3\}\)', r'Teilen durch \(x\) würde die Lösung \(0\) verlieren. Alles auf eine Seite, dann ausklammern:\[ x \cdot 2^x - 8x = 0 \]\[ x(2^x - 8) = 0 \]\[ x = 0 \text{ oder } 2^x = 8 \]\(2^x = 2^3\) gibt \(x = 3\).', "menge(*los('x*2**x', '8*x', -20, 20))"),
  t(r'\((x + 2) \cdot \sqrt{x - 1} = 0\)', r'\(\mathbb{L} = \{1\}\)', r'Definiert für \(x \geq 1\). Das Produkt ist null für \(x + 2 = 0\) oder \(\sqrt{x - 1} = 0\), also für \(x = -2\) oder \(x = 1\).<br>\(-2\) gehört nicht zur Definitionsmenge und fällt weg.', "menge(*los('(x+2)*sqrt(x-1)'))", schein=[-2]),
 ]),

 dict(id='k12', kompetenz='2.1-2', stufe='kern', titel='Fehler finden', rechner=False, lernen='p4',
  auftrag='In jeder Rechnung steckt ein Fehler. Erkläre ihn und gib die richtige Lösungsmenge an.', teile=[
  t(r'\((x - 1)(x + 4) = 14\), also \(x - 1 = 14\) oder \(x + 4 = 14\)', r'Rechts steht nicht null; \(\mathbb{L} = \{-6; 3\}\)', r'Nur wenn ein Produkt null ist, muss ein Faktor null sein. Zuerst ausmultiplizieren:\[ x^2 + 3x - 4 = 14 \]\[ x^2 + 3x - 18 = 0 \]\[ (x - 3)(x + 6) = 0 \]Probe: \(2 \cdot 7 = 14\) und \((-7) \cdot (-2) = 14\)', "menge(*los('(x-1)*(x+4)', '14'))", schein=[15, 10]),
  t(r'\(2 \cdot 3^x = 54\), also \(6^x = 54\)', r'Der Exponent gehört nur zur \(3\); \(\mathbb{L} = \{3\}\)', r'Zuerst durch \(2\) teilen:\[ 3^x = 27 = 3^3 \]\[ x = 3 \]', "(None, menge(*los('2*3**x', '54', -20, 20)))", schein=[math.log(54, 6)]),
  t(r'\(\sqrt{2x + 13} = x - 1\), also \(2x + 13 = x^2 + 1\)', r'Die rechte Seite ist falsch quadriert; \(\mathbb{L} = \{6\}\)', r'Rechts steht das Quadrat einer Differenz: \((x - 1)^2 = x^2 - 2x + 1\).\[ 2x + 13 = x^2 - 2x + 1 \]\[ x^2 - 4x - 12 = 0 \]\[ (x - 6)(x + 2) = 0 \]Probe mit \(6\): \(\sqrt{25} = 5 = 6 - 1\). Probe mit \(-2\): links \(\sqrt{9} = 3\), rechts \(-3\), also eine Scheinlösung.', "menge(*los('sqrt(2*x+13)', 'x-1'))", schein=[-2, 1 + math.sqrt(13)]),
 ]),

 dict(id='k13', kompetenz='2.1-2', stufe='kern', titel='Stimmt die Lösungsmenge?', rechner=False, lernen='p3',
  auftrag='Richtig oder falsch? Überprüfe durch Einsetzen und achte auf fehlende Lösungen.', teile=[
  t(r'\(x^3 = 36x\) hat die Lösungsmenge \(\mathbb{L} = \{-6; 6\}\).', 'Falsch', r'\(-6\) und \(6\) bestehen die Probe, aber auch \(0^3 = 36 \cdot 0\) stimmt. Richtig ist \(\mathbb{L} = \{-6; 0; 6\}\). Eine fehlende Lösung zeigt die Probe nicht an.', "los('x**3', '36*x') == (-6, 6)"),
  t(r'\(\frac{12}{x - 1} = x + 3\) hat die Lösungsmenge \(\mathbb{L} = \{-5; 3\}\).', 'Richtig', r'Probe mit \(-5\): \(\frac{12}{-6} = -2\) und \(-5 + 3 = -2\). Probe mit \(3\): \(\frac{12}{2} = 6\) und \(3 + 3 = 6\).<br>Mehr Lösungen gibt es nicht: Mal \(x - 1\) wird die Gleichung quadratisch, und eine quadratische Gleichung hat höchstens zwei Lösungen.', "los('12/(x-1)', 'x+3') == (-5, 3)"),
  t(r'\(\sqrt{x + 9} = -4\) hat die Lösungsmenge \(\mathbb{L} = \{7\}\).', 'Falsch', r'Probe mit \(7\): links \(\sqrt{16} = 4\), rechts \(-4\). Eine Wurzel ist nie negativ, darum gibt es keine Lösung. Richtig ist \(\mathbb{L} = \{\,\}\).', "los('sqrt(x+9)', '-4') == (7,)"),
 ]),

 dict(id='k14', kompetenz='2.1-2', stufe='kern', titel='Zuordnen: Wie viele Lösungen?', rechner=False, lernen='p8', karo=60,
  auftrag=r'Wie viele Lösungen hat die Gleichung in \(\mathbb{R}\)? Skizziere beide Seiten als Graphen und zähle die Schnittpunkte. Wo die Skizze nicht reicht, setze Zahlen ein.',
  auswahl=[r'keine, \(\mathbb{L} = \{\,\}\)', 'genau eine', 'genau zwei', 'genau drei', 'unendlich viele'], teile=[
  t(r'\(x^3 = -11\)', 'genau eine', r'Der Graph von \(x^3\) steigt überall und erreicht jede Höhe genau einmal.', "len(los('x**3', '-11')) == 1", schein=[-11 ** (1 / 3)]),
  t(r'\(|x| = 6 - x^2\)', 'genau zwei', r'Links ein V mit der Spitze im Ursprung, rechts eine nach unten geöffnete Parabel mit dem Scheitel \((0 \mid 6)\). Beide sind symmetrisch zur \(y\)-Achse und schneiden sich bei \(-2\) und bei \(2\).', "len(los('abs(x)', '6-x**2')) == 2", schein=[2]),
  t(r'\(|x - 2| = x - 3\)', r'keine, \(\mathbb{L} = \{\,\}\)', r'Rechts von \(2\) ist die linke Seite \(x - 2\). Die Gerade \(x - 3\) verläuft parallel dazu eine Einheit tiefer. Links von \(2\) ist die Gerade unter der \(x\)-Achse, das V nie.', "menge(*los('abs(x-2)', 'x-3'))"),
  t(r'\(2(x + 11) = 2x + 22\)', 'unendlich viele', r'Beide Seiten haben denselben Graphen. Jede Zahl ist eine Lösung, \(\mathbb{L}\) ist die ganze Menge \(\mathbb{R}\).', "all(gleich(2*(z + 11), 2*z + 22) for z in (-7.3, 0, 4.1))", schein=[1]),
  t(r'\(\sin(x) = 0.3\)', 'unendlich viele', r'Die Sinuskurve schwankt ohne Ende zwischen \(-1\) und \(1\). Die horizontale Gerade auf der Höhe \(0.3\) schneidet sie in jeder Periode zweimal.', "len(los('sin(x)', '0.3')) > 30", schein=[math.asin(0.3)]),
  t(r'\(2^x = x^2\)', 'genau drei', r'Durch Einsetzen findest du \(2\) und \(4\): \(2^2 = 2^2\) und \(2^4 = 4^2\). Links der \(y\)-Achse fällt die Parabel von oben bis null, die Exponentialkurve liegt dort zwischen null und eins. Dort liegt der dritte Schnittpunkt. Rechts von \(4\) wächst die Exponentialkurve schneller als die Parabel, weitere Schnittpunkte gibt es nicht.' + drei_schnittpunkte(), "len(los('2**x', 'x**2', -20, 20)) == 3", schein=[2]),
 ]),

 dict(id='k15', kompetenz='2.1-2', stufe='kern', titel='Definitions- und Lösungsmenge', rechner=False, lernen='p3',
  auftrag=r'Bestimme die Definitionsmenge \(\mathbb{D}\) und die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\ln(x + 1) = \ln(2x + 5)\)', r'\(\mathbb{D} = \left]-1; +\infty\right[\), \(\mathbb{L} = \{\,\}\)', r'\(x + 1 \gt 0\) gibt \(x \gt -1\), \(2x + 5 \gt 0\) gibt \(x \gt -2.5\). Beides gilt für \(x \gt -1\).<br>Gleiche Logarithmen, also gleiche Klammern:\[ x + 1 = 2x + 5 \]\[ x = -4 \]\(-4\) gehört nicht zu \(\mathbb{D}\), es gibt keine Lösung.', '''(bereich("definiert('ln(x+1) - ln(2*x+5)', x)"), menge(*los('ln(x+1)', 'ln(2*x+5)')))''', schein=[-4]),
  t(r'\(\sqrt{2x + 11} - x = 4\)', r'\(\mathbb{D} = \left[-5.5; +\infty\right[\), \(\mathbb{L} = \{-1\}\)', r'\(2x + 11 \geq 0\) gibt \(x \geq -5.5\).<br>Die Wurzel allein stellen, dann quadrieren:\[ \sqrt{2x + 11} = x + 4 \]\[ 2x + 11 = x^2 + 8x + 16 \]\[ x^2 + 6x + 5 = 0 \]\[ (x + 1)(x + 5) = 0 \]Probe mit \(-1\): \(\sqrt{9} + 1 = 4\). Probe mit \(-5\): \(\sqrt{1} + 5 = 6\), also eine Scheinlösung.', '''(bereich("definiert('sqrt(2*x+11)', x)"), menge(*los('sqrt(2*x+11)-x', '4')))''', schein=[-5]),
  t(r'\(\lg(x) + \lg(x - 48) = 2\)', r'\(\mathbb{D} = \left]48; +\infty\right[\), \(\mathbb{L} = \{50\}\)', r'\(x \gt 0\) und \(x \gt 48\) müssen beide gelten, also \(x \gt 48\). Zu einem Logarithmus zusammenfassen:\[ \lg\!\left(x(x - 48)\right) = 2 \]\[ x^2 - 48x = 100 \]\[ x^2 - 48x - 100 = 0 \]\[ (x - 50)(x + 2) = 0 \]\(-2\) gehört nicht zu \(\mathbb{D}\).<br>Probe mit \(50\): \(\lg(50) + \lg(2) = \lg(100) = 2\)', '''(all(definiert('lg(x)+lg(x-48)', z/4) == (z/4 > 48) for z in range(-300, 300)), bereich('x > 48'), menge(*los('lg(x)+lg(x-48)', '2')))''', schein=[-2]),
  t(r'\(\frac{x^2 - 4x}{x - 4} = x^2 - 12\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{4\}\), \(\mathbb{L} = \{-3\}\)', r'Der Nenner darf nicht null sein, also \(x \neq 4\).<br>Links ausklammern und kürzen:\[ \frac{x(x - 4)}{x - 4} = x \]\[ x = x^2 - 12 \]\[ x^2 - x - 12 = 0 \]\[ (x - 4)(x + 3) = 0 \]Nach dem Kürzen sieht man die Lücke nicht mehr, trotzdem fällt \(4\) weg.<br>Probe mit \(-3\): links \(\frac{21}{-7} = -3\), rechts \(9 - 12 = -3\)', '''(None, d_menge('(x**2-4*x)/(x-4)', 'x != 4'), menge(*los('(x**2-4*x)/(x-4)', 'x**2-12')))''', schein=[4]),
 ]),

 dict(id='k16', kompetenz='2.1-2', stufe='kern', titel='Vorher und nachher', rechner=False, lernen='p3',
  auftrag=r'Gegeben ist die Gleichung \(\log_3(x - 1) + \log_3(x + 7) = 2\).', teile=[
  t(r'Bestimme die Definitionsmenge.', r'\(\mathbb{D} = \left]1; +\infty\right[\)', r'Es braucht \(x - 1 \gt 0\) und \(x + 7 \gt 0\), also \(x \gt 1\) und \(x \gt -7\). Beides gilt für \(x \gt 1\).', '''bereich("definiert('log(3, x-1) + log(3, x+7)', x)")'''),
  t(r'Fasse die linke Seite zu einem einzigen Logarithmus zusammen. Welche Definitionsmenge hat die neue Gleichung?', r'\(\mathbb{D} = \left]-\infty; -7\right[ \cup \left]1; +\infty\right[\) für \(\log_3\!\left((x - 1)(x + 7)\right) = 2\)', r'Jetzt muss nur noch das Produkt positiv sein: \((x - 1)(x + 7) \gt 0\). Das gilt auch, wenn beide Klammern negativ sind, also für \(x \lt -7\).<br>Die neue Definitionsmenge ist grösser.', '''bereich("definiert('log(3, (x-1)*(x+7))', x)")''', schein=[2, -8]),
  t(r'Löse die Gleichung. Woher kommt die Scheinlösung?', r'\(\mathbb{L} = \{2\}\), die Scheinlösung \(-8\) kommt vom Zusammenfassen.', r'\[ (x - 1)(x + 7) = 3^2 \]\[ x^2 + 6x - 16 = 0 \]\[ (x - 2)(x + 8) = 0 \]\(-8\) gehört zur grösseren Definitionsmenge der zusammengefassten Gleichung, aber nicht zu jener der gegebenen.<br>Probe mit \(2\): \(\log_3(1) + \log_3(9) = 0 + 2 = 2\)', "menge(*los('log(3, x-1) + log(3, x+7)', '2'))", schein=[-8]),
 ]),

 dict(id='k17', kompetenz='2.1-2', stufe='kern', titel='Verwandte Terme', rechner=False, lernen='p6',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^4 - 26x^2 + 25 = 0\)', r'\(\mathbb{L} = \{-5; -1; 1; 5\}\)', r'\(x^4 = (x^2)^2\). Mit \(u = x^2\):\[ u^2 - 26u + 25 = 0 \]\[ (u - 1)(u - 25) = 0 \]Zurück zu \(x\):\[ x^2 = 1 \text{ oder } x^2 = 25 \]Beide Gleichungen haben zwei Lösungen.', "menge(*los('x**4-26*x**2+25'))", werte=dict(u=['1', '25'])),
  t(r'\(25^x - 30 \cdot 5^x + 125 = 0\)', r'\(\mathbb{L} = \{1; 2\}\)', r'\(25^x = (5^x)^2\). Mit \(u = 5^x\):\[ u^2 - 30u + 125 = 0 \]\[ (u - 5)(u - 25) = 0 \]Zurück zu \(x\): \(5^x = 5\) gibt \(x = 1\), \(5^x = 25\) gibt \(x = 2\).', "menge(*los('25**x-30*5**x+125', '0', -10, 10))", werte=dict(u=['5', '25'])),
 ]),

 dict(id='k18', kompetenz='2.1-2', stufe='kern', titel='Nur bis zur Grundform', rechner=False, lernen='p6',
  auftrag=r'Forme um, bis eine quadratische Gleichung in der Grundform dasteht: rechts null, links möglichst kleine ganze Zahlen, vor dem Quadrat eine positive Zahl. Lösen musst du sie nicht.', teile=[
  t(r'\(\frac{x + 2}{x - 1} = \frac{3x}{x + 4}\)', r'\(2x^2 - 9x - 8 = 0\)', r'Mit beiden Nennern multiplizieren:\[ (x + 2)(x + 4) = 3x(x - 1) \]\[ x^2 + 6x + 8 = 3x^2 - 3x \]Alles auf eine Seite:\[ 2x^2 - 9x - 8 = 0 \]', "gleich_null('2*x**2 - 9*x - 8', los('(x+2)/(x-1)', '3*x/(x+4)'), 2)", schein=[(9 + math.sqrt(145)) / 4]),
  t(r'\(3 \cdot 2^{2x + 1} - 2^{x + 2} = 10\), mit \(z = 2^x\)', r'\(3z^2 - 2z - 5 = 0\)', r'Die Exponenten zerlegen: \(2^{2x + 1} = 2 \cdot (2^x)^2 = 2z^2\) und \(2^{x + 2} = 4 \cdot 2^x = 4z\).\[ 6z^2 - 4z = 10 \]\[ 6z^2 - 4z - 10 = 0 \]Durch \(2\) teilen.', "gleich_null('3*x**2 - 2*x - 5', [2**k for k in los('3*2**(2*x+1) - 2**(x+2)', '10', -10, 10)], 1)", schein=[math.log2(5 / 3)], werte=dict(z='5/3')),
  t(r'\(\sqrt{5x - 1} - \sqrt{x + 2} = 1\)', r'\(4x^2 - 9x + 2 = 0\)', r'Eine Wurzel auf die andere Seite bringen, dann zum ersten Mal quadrieren:\[ \sqrt{5x - 1} = 1 + \sqrt{x + 2} \]\[ 5x - 1 = 1 + 2\sqrt{x + 2} + x + 2 \]Die übrige Wurzel allein stellen und durch \(2\) teilen:\[ 2x - 2 = \sqrt{x + 2} \]Zum zweiten Mal quadrieren:\[ 4x^2 - 8x + 4 = x + 2 \]\[ 4x^2 - 9x + 2 = 0 \]', "gleich_null('4*x**2 - 9*x + 2', los('sqrt(5*x-1) - sqrt(x+2)', '1'), 1)", schein=[2]),
 ]),

 dict(id='k19', kompetenz='2.1-2', stufe='kern', titel='Formeln auflösen', rechner=False, lernen='p6',
  auftrag='Löse nach der gesuchten Grösse auf. Alle Grössen sind positiv.', teile=[
  t(r'\(I = I_0 \cdot e^{-kx}\), gesucht \(x\)', r'\(x = -\frac{1}{k} \cdot \ln\left(\frac{I}{I_0}\right)\)', r'Die Potenz allein stellen, dann logarithmieren:\[ \frac{I}{I_0} = e^{-kx} \]\[ \ln\left(\frac{I}{I_0}\right) = -kx \]Durch \(-k\) teilen.', 'x', werte=dict(I='I_0*e**(-k*x)', x='x')),
  t(r'\(L = 20 \cdot \lg\!\left(\frac{U}{U_0}\right)\), gesucht \(U\)', r'\(U = U_0 \cdot 10^{\frac{L}{20}}\)', r'Den Logarithmus allein stellen:\[ \frac{L}{20} = \lg\!\left(\frac{U}{U_0}\right) \]Als Potenz schreiben:\[ 10^{\frac{L}{20}} = \frac{U}{U_0} \]\[ U = U_0 \cdot 10^{\frac{L}{20}} \]', 'U', werte=dict(L='20*lg(U/U_0)', U='U')),
  t(r'\(y = \frac{x + a}{x - b}\), gesucht \(x\), \(x \gt b\)', r'\(x = \frac{a + b y}{y - 1}\)', r'Mit dem Nenner multiplizieren, dann alle Summanden mit \(x\) auf eine Seite:\[ y(x - b) = x + a \]\[ x y - x = a + b y \]\(x\) ausklammern:\[ x(y - 1) = a + b y \]\[ x = \frac{a + b y}{y - 1} \]', 'x', werte=dict(y='(x+a)/(x-b)', x='x'), bedingung='x > b + 0.5'),
 ]),

 dict(id='k20', kompetenz='2.1-2', stufe='kern', titel='Buchstaben in der Gleichung', rechner=False, lernen='p9',
  auftrag=r'Löse nach \(x\) auf. \(a\) ist eine positive Zahl.', teile=[
  t(r'\(ax + 4 = 2x + a^2\), \(a \neq 2\)', r'\(x = a + 2\)', r'Alle Summanden mit \(x\) auf eine Seite, dann ausklammern:\[ ax - 2x = a^2 - 4 \]\[ x(a - 2) = (a + 2)(a - 2) \]Weil \(a \neq 2\) ist, darf man durch \(a - 2\) teilen:\[ x = a + 2 \]', "los('a*x+4', '2*x+a**2', a=a)[0]", werte=dict(x="los('a*x+4', '2*x+a**2', a=a)[0]"), bedingung='abs(a-2) > 0.2'),
  t(r'\(x^2 - 2ax = 3a^2\)', r'\(\mathbb{L} = \{-a; 3a\}\)', r'\[ x^2 - 2ax - 3a^2 = 0 \]Zwei Zahlen mit dem Produkt \(-3a^2\) und der Summe \(-2a\) sind \(a\) und \(-3a\):\[ (x + a)(x - 3a) = 0 \]\[ x = -a \text{ oder } x = 3a \]', "menge(*los('x**2-2*a*x', '3*a**2', a=a))", werte=dict(x=['-a', '3*a']), terme=False),
  t(r'\(\sqrt{x + a^2} = x - a\)', r'\(x = 2a + 1\)', r'Quadrieren:\[ x + a^2 = x^2 - 2ax + a^2 \]\[ x^2 - 2ax - x = 0 \]\[ x(x - 2a - 1) = 0 \]Kandidaten sind \(0\) und \(2a + 1\). Probe mit \(0\): links \(\sqrt{a^2} = a\), rechts \(-a\), also eine Scheinlösung.<br>Probe mit \(2a + 1\): links \(\sqrt{a^2 + 2a + 1} = a + 1\), rechts \(2a + 1 - a = a + 1\)', "los('sqrt(x+a**2)', 'x-a', a=a)[0]", werte=dict(x="los('sqrt(x+a**2)', 'x-a', a=a)[0]")),
 ]),

 dict(id='k21', kompetenz='2.1-2', stufe='kern', titel='Eine Zahl ist noch offen', rechner=False, lernen='p9',
  auftrag='Bestimme die gesuchte Zahl.', bereich=(-12, 12), teile=[
  t(r'\(2x^2 + px - 12 = 0\) hat die Lösung \(4\). Gesucht sind \(p\) und die zweite Lösung.', r'\(p = -5\), zweite Lösung \(-\frac{3}{2}\)', r'\(4\) einsetzen:\[ 2 \cdot 16 + 4p - 12 = 0 \]\[ 4p = -20 \]\[ p = -5 \]Jetzt \(2x^2 - 5x - 12 = 0\) lösen:\[ (x - 4)(2x + 3) = 0 \]Die zweite Lösung ist \(-\frac{3}{2}\).', "((12 - 2*4**2)/4, los('2*x**2 + p*x - 12', p=(12 - 2*4**2)/4)[0])", schein=[4, -1.5]),
  t(r'Für welche Zahlen \(k\) hat \(x^2 - kx + 16 = 0\) genau eine Lösung?', r'\(k = -8\) oder \(k = 8\)', r'Genau eine Lösung heisst: Die Diskriminante ist null.\[ k^2 - 4 \cdot 16 = 0 \]\[ k^2 = 64 \]\[ k = -8 \text{ oder } k = 8 \]Kontrolle: \(x^2 - 8x + 16 = (x - 4)^2\)', "(*los('x**2 - 4*16'), len(los('x**2 - 8*x + 16')) == 1)", schein=[4], terme=False),
  t(r'Für welche Zahl \(m\) ist \((m - 3)x^2 + 5x = 7\) eine lineare Gleichung?', r'\(m = 3\)', r'\(x^2\) muss wegfallen, also muss der Faktor davor null sein: \(m - 3 = 0\). Dann bleibt \(5x = 7\).', "(3, typ('(3 - 3)*x**2 + 5*x - 7') == 'linear')", schein=[1.4], terme=False),
 ]),

 dict(id='k22', kompetenz='2.1-2', stufe='kern', titel='Am Graphen ablesen', rechner=False, lernen='p8', bild=zwei_graphen(), bereich=(-9, 9),
  auftrag='Das Bild zeigt die Graphen von \\(f\\) und \\(g\\). Lies die Antworten ab.', werte=dict(f='lambda x: x**2 - 2*x - 3', g='lambda x: x + 1'), teile=[
  t(r'Löse \(f(x) = g(x)\).', r'\(\mathbb{L} = \{-1; 4\}\)', r'Gesucht sind die Stellen \(x\), an denen sich die Graphen schneiden: \((-1 \mid 0)\) und \((4 \mid 5)\). Zur Lösungsmenge gehören nur die \(x\)-Werte.', "menge(*los('x**2-2*x-3', 'x+1'))", terme=False),
  t(r'Löse \(f(x) = 0\).', r'\(\mathbb{L} = \{-1; 3\}\)', r'Das sind die Nullstellen von \(f\): Dort schneidet die Parabel die \(x\)-Achse.', "menge(*los('x**2-2*x-3'))", terme=False),
  t(r'Löse \(f(x) = -3\).', r'\(\mathbb{L} = \{0; 2\}\)', r'Rechts steht eine Zahl, dazu gehört die horizontale Gerade auf der Höhe \(-3\). Sie schneidet die Parabel bei \(0\) und bei \(2\).', "menge(*los('x**2-2*x-3', '-3'))", terme=False),
 ]),

 dict(id='k23', kompetenz='2.1-2', stufe='kern', titel='Auf welcher Höhe?', rechner=False, lernen='p9', bild=kubisch(), bereich=(-9, 9),
  auftrag=r'Das Bild zeigt den Graphen von \(f\) mit den Punkten \(H\) und \(T\). Er setzt sich links und rechts wie gezeichnet fort. Wie viele Lösungen die Gleichung \(f(x) = a\) hat, hängt von der Zahl \(a\) ab.', teile=[
  t(r'Für welche \(a\) gibt es genau drei Lösungen?', r'\(-1 \lt a \lt 3\)', r'Eine horizontale Gerade auf der Höhe \(a\) schneidet den Graphen dreimal, wenn sie zwischen \(T(1 \mid -1)\) und \(H(-1 \mid 3)\) verläuft.', '''bereich("len(los('x**3-3*x+1', 'a', -5, 5, a=a)) == 3", 'a')''', bedingung='-1 < a < 3', werte=dict(T='(1, -1)', H='(-1, 3)')),
  t(r'Für welche \(a\) gibt es genau zwei Lösungen?', r'\(a = -1\) oder \(a = 3\)', r'Die Gerade berührt den Graphen in \(T\) oder in \(H\) und schneidet ihn an einer zweiten Stelle.', '''(-1, 3, [z/4 for z in range(-30, 30) if len(los('x**3-3*x+1', 'a', -5, 5, a=z/4)) == 2] == [-1, 3])''', terme=False),
  t(r'Gibt es eine Zahl \(a\), für die es keine Lösung gibt? Begründe.', 'Nein, es gibt immer mindestens eine Lösung.', r'Der Graph kommt von beliebig weit unten und geht beliebig weit nach oben. Jede horizontale Gerade trifft ihn mindestens einmal.', '''all(len(los('x**3-3*x+1', 'a', -5, 5, a=z/2)) >= 1 for z in range(-60, 61))'''),
 ]),

 dict(id='k24', kompetenz='2.1-2', stufe='kern', titel='Kein Rechenweg in Sicht', rechner=True, lernen='p8',
  auftrag=r'Bestimme alle Lösungen mit der Wertetabelle des Rechners auf zwei Dezimalen.', teile=[
  t(r'\(x^3 + x = 40\)', r'\(x \approx 3.32\)', r'Mit \(x\) wächst auch die linke Seite, es gibt also nur eine Lösung. Tabelle für \(f(x) = x^3 + x - 40\), gesucht ist die Stelle, an der das Vorzeichen wechselt:<br>\(f(3) = -10\) und \(f(4) = 28\), die Lösung liegt zwischen \(3\) und \(4\).<br>Schrittweite \(0.1\): \(f(3.3) \approx -0.76\) und \(f(3.4) \approx 2.70\).<br>Schrittweite \(0.01\): \(f(3.32) \approx -0.09\) und \(f(3.33) \approx 0.26\).<br>Zum Runden die Mitte prüfen: \(f(3.325) \approx 0.08\) ist positiv, die Lösung liegt also unter \(3.325\).', "los('x**3 + x', '40')[0]", werte=dict(f='lambda x: x**3 + x - 40')),
  t(r'Die dritte Potenz einer Zahl \(x\) ist um \(1\) grösser als das Vierfache der Zahl. Welche Zahlen sind das?', r'\(x \approx -1.86\), \(x \approx -0.25\) und \(x \approx 2.11\)', r'Gleichung: \(x^3 = 4x + 1\). Tabelle für \(f(x) = x^3 - 4x - 1\):<br>\(f(-2) = -1\), \(f(-1) = 2\), \(f(0) = -1\), \(f(1) = -4\), \(f(2) = -1\), \(f(3) = 14\).<br>Das Vorzeichen wechselt dreimal. Mehr als drei Lösungen hat eine Gleichung dritten Grades nicht.<br>In jedem Abschnitt mit kleinerer Schrittweite weitersuchen, am Schluss die Mitte prüfen:<br>\(f(-1.865) \approx -0.03\) und \(f(-1.855) \approx 0.04\)<br>\(f(-0.255) \approx 0.003\) und \(f(-0.245) \approx -0.03\)<br>\(f(2.105) \approx -0.09\) und \(f(2.115) \approx 0.0009\)', "los('x**3', '4*x + 1')", werte=dict(f='lambda x: x**3 - 4*x - 1', x=["los('x**3', '4*x+1')[0]", "los('x**3', '4*x+1')[1]", "los('x**3', '4*x+1')[2]"]), terme=False),
 ]),

 # ══ 2.1-2 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v2', kompetenz='2.1-2', stufe='vertiefung', titel='Mehrfach dasselbe', rechner=False, lernen='p6',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(\left(\frac{x + 6}{x}\right)^2 - \frac{x + 6}{x} = 6\)', r'\(\mathbb{L} = \{-2; 3\}\)', r'Definiert für \(x \neq 0\). Mit \(u = \frac{x + 6}{x}\):\[ u^2 - u - 6 = 0 \]\[ (u - 3)(u + 2) = 0 \]Zurück zu \(x\), jeweils mit \(x\) multiplizieren:<br>\(x + 6 = 3x\) gibt \(x = 3\), \(x + 6 = -2x\) gibt \(x = -2\).', "menge(*los('((x+6)/x)**2-(x+6)/x', '6'))", werte=dict(u=['3', '-2'])),
  t(r'\(x^2 - \sqrt{x^2 - 5} = 7\)', r'\(\mathbb{L} = \{-3; 3\}\)', r'Mit \(u = \sqrt{x^2 - 5}\) ist \(x^2 = u^2 + 5\):\[ u^2 + 5 - u = 7 \]\[ u^2 - u - 2 = 0 \]\[ (u - 2)(u + 1) = 0 \]Eine Wurzel ist nie negativ, darum fällt \(-1\) weg. Aus \(\sqrt{x^2 - 5} = 2\) folgt \(x^2 = 9\).<br>Probe für beide Zahlen: \(9 - \sqrt{4} = 7\)', "menge(*los('x**2-sqrt(x**2-5)', '7'))", werte=dict(u=['2', '-1'])),
 ]),

 dict(id='v3', kompetenz='2.1-2', stufe='vertiefung', titel='Für jeden Wert von k', rechner=False, lernen='p9',
  auftrag=r'Bestimme die Lösungen in Abhängigkeit von \(k\). Unterscheide alle Fälle, die für \(k \in \mathbb{R}\) möglich sind.', teile=[
  t(r'\(kx + 20 = 5x + 4k\)', r'\(k \neq 5\): \(x = 4\); \(k = 5\): jede Zahl ist Lösung', r'Alle Summanden mit \(x\) auf eine Seite, dann ausklammern:\[ kx - 5x = 4k - 20 \]\[ (k - 5)x = 4(k - 5) \]Durch \(k - 5\) darf man nur teilen, wenn \(k \neq 5\) ist: \(x = 4\).<br>Für \(k = 5\) steht da \(0 \cdot x = 0\). Das ist für jede Zahl wahr.', "(None, los('k*x+20', '5*x+4*k', k=k)[0], None)", werte=dict(x='4'), bedingung='abs(k-5) > 0.2'),
  t(r'\(k^2 x - k = 4x + 2\)', r'\(k \neq \pm 2\): \(x = \frac{1}{k - 2}\); \(k = -2\): jede Zahl ist Lösung; \(k = 2\): keine Lösung', r'Ordnen und ausklammern:\[ (k^2 - 4)x = k + 2 \]\[ (k + 2)(k - 2)x = k + 2 \]Für \(k \neq 2\) und \(k \neq -2\) darf man teilen und kürzen:\[ x = \frac{1}{k - 2} \]Für \(k = -2\) steht da \(0 \cdot x = 0\), jede Zahl ist Lösung.<br>Für \(k = 2\) steht links \(0 \cdot x\), also null, und rechts \(4\). Das ist für keine Zahl wahr.', "(None, los('k**2*x-k', '4*x+2', k=k)[0], None, None)", werte=dict(x='1/(k-2)'), bedingung='k > 2.5'),
  t(r'\(x^2 + 6x + k = 0\)', r'\(k \lt 9\): \(x = -3 - \sqrt{9 - k}\) oder \(x = -3 + \sqrt{9 - k}\); \(k = 9\): nur \(-3\); sonst keine Lösung', r'Quadratisch ergänzen:\[ x^2 + 6x + 9 = 9 - k \]\[ (x + 3)^2 = 9 - k \]Die rechte Seite entscheidet: positiv gibt zwei Lösungen, null gibt eine, negativ gibt keine.<br>Für \(k \lt 9\) ist \(x + 3 = \pm\sqrt{9 - k}\).', "(None, *los('x**2+6*x+k', k=k), None, None)", werte=dict(x=['-3-sqrt(9-k)', '-3+sqrt(9-k)']), bedingung='k < 8.8'),
  t(r'Für welche \(k\) hat \(9^x - 8 \cdot 3^x = k\) mindestens eine Lösung?', r'\(k \geq -16\)', r'Mit \(u = 3^x\), also \(u \gt 0\):\[ u^2 - 8u = k \]\[ (u - 4)^2 = k + 16 \]Ein Quadrat ist nie negativ, darum gibt es für kleineres \(k\) als \(-16\) keine Lösung.<br>Für \(k \geq -16\) ist \(u = 4 + \sqrt{k + 16}\) positiv, und dazu gehört immer ein \(x\).', "(bereich('k >= -16', 'k'), all((len(los('9**x-8*3**x', 'k', -12, 12, k=z)) > 0) == (z >= -16) for z in (-20, -16.5, -16, -8, -1, 0, 5)))", werte=dict(u='4+sqrt(k+16)', x='log(3, 4+sqrt(k+16))'), bedingung='k > 0', terme=False),
 ]),

 dict(id='v4', kompetenz='2.1-2', stufe='vertiefung', titel='Begründen statt rechnen', rechner=False, lernen='p7',
  auftrag='Begründe ohne Umformen, warum die Gleichung keine Lösung hat.', teile=[
  t(r'\(x^4 + 2^x = 0\)', r'\(\mathbb{L} = \{\,\}\): Die linke Seite ist immer positiv.', r'\(x^4\) ist nie negativ und \(2^x\) ist immer positiv. Die Summe ist also grösser als null.', "menge(*los('x**4+2**x'))", terme=False),
  t(r'\(\sqrt{x - 5} + \sqrt{3 - x} = 1\)', r'\(\mathbb{L} = \{\,\}\): Die Definitionsmenge ist leer.', r'Die erste Wurzel verlangt \(x \geq 5\), die zweite \(x \leq 3\). Beides zugleich geht nicht, man kann keine Zahl einsetzen.', "menge(*los('sqrt(x-5)+sqrt(3-x)', '1'))"),
  t(r'\(\sqrt{x + 4} + \sqrt{x + 9} = 2\)', r'\(\mathbb{L} = \{\,\}\): Die linke Seite ist immer grösser als \(2\).', r'Definiert für \(x \geq -4\). Dann ist \(x + 9 \geq 5\), also ist schon die zweite Wurzel mindestens \(\sqrt{5}\), und \(\sqrt{5} \gt 2\). Die erste Wurzel ist nie negativ.', "menge(*los('sqrt(x+4)+sqrt(x+9)', '2'))"),
 ]),

 dict(id='z2', kompetenz='2.1-2', stufe='zusatz', titel='Anzahl nach Mass', rechner=False, lernen='p9', bereich=(-3, 3),
  auftrag=r'Gegeben ist die Gleichung \(\sqrt{x + c} = x\) mit einer Zahl \(c\).', teile=[
  t(r'Für welche \(c\) hat sie zwei Lösungen?', r'\(-\frac{1}{4} \lt c \leq 0\)', r'Eine Wurzel ist nie negativ, darum muss \(x \geq 0\) sein. Für diese Zahlen bringt Quadrieren keine Scheinlösung:\[ x^2 - x - c = 0 \]\[ x = \frac{1 \pm \sqrt{1 + 4c}}{2} \]Zwei verschiedene Zahlen gibt es für \(1 + 4c \gt 0\), also \(c \gt -\frac{1}{4}\). Beide dürfen nicht negativ sein. Die kleinere ist nicht negativ, wenn \(\sqrt{1 + 4c} \leq 1\) ist, also für \(c \leq 0\).',
    "(bereich('-1/4 < c <= 0', 'c'), all((len(los('sqrt(x+c)', 'x', -5, 10, c=z)) == 2) == (-1/4 < z <= 0) for z in (-0.4, -0.3, -0.24, -0.15, 0, 0.1, 2)))", bedingung='-0.25 < c < 0', werte=dict(x=['(1+sqrt(1+4*c))/2', '(1-sqrt(1+4*c))/2'])),
  t(r'Für welche \(c\) hat sie keine Lösung?', r'\(c \lt -\frac{1}{4}\)', r'Für \(1 + 4c \lt 0\) hat schon die quadrierte Gleichung keine Lösung: \(c \lt -\frac{1}{4}\).<br>In allen anderen Fällen ist \(\frac{1 + \sqrt{1 + 4c}}{2}\) positiv und damit eine Lösung.',
    "(bereich('c < -1/4', 'c'), all((len(los('sqrt(x+c)', 'x', -5, 10, c=z)) == 0) == (z < -1/4) for z in (-2, -0.4, -0.3, -0.24, -0.15, 0, 0.1, 2)))", bedingung='c < -0.25', werte=dict(x='1')),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='einfach', titel='Kleinserie aus dem 3D-Drucker', rechner=False, lernen='p5',
  auftrag=r'Das Einrichten des Druckers kostet \(180\) CHF, das Material für jedes Gehäuse \(4.50\) CHF. Bei \(n\) Gehäusen kostet ein Stück \(k = \frac{180}{n} + 4.5\) (in CHF).', teile=[
  t(r'Bei welcher Stückzahl kostet ein Gehäuse \(7.50\) CHF? Nenne auch den Typ der Gleichung.', r'\(n = 60\), rationale Gleichung', r'\(n\) steht im Nenner.\[ \frac{180}{n} + 4.5 = 7.5 \]\[ \frac{180}{n} = 3 \]\[ n = \frac{180}{3} = 60 \]Probe: \(\frac{180}{60} + 4.5 = 3 + 4.5 = 7.5\)', "los('180/x + 4.5', '7.5', 1, 200)[0]", werte=dict(k='7.5')),
  t(r'Ein Kunde möchte \(4.20\) CHF pro Stück zahlen. Löse die Gleichung und beurteile das Ergebnis.', r'\(n = -600\), das ist nicht möglich', r'\[ \frac{180}{n} + 4.5 = 4.2 \]\[ \frac{180}{n} = -0.3 \]\[ n = \frac{180}{-0.3} = -600 \]Eine negative Stückzahl gibt es nicht. Auch ohne Rechnung klar: Schon das Material kostet \(4.50\) CHF.', "los('180/x + 4.5', '4.2', -900, 900)[0]", werte=dict(k='4.2')),
 ]),

 dict(id='a2', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='einfach', titel='Warmwasserspeicher', rechner=True, lernen='p7',
  auftrag=r'Ein alter, schlecht gedämmter Speicher ist abgeschaltet und kühlt ab. Nach \(t\) Stunden hat das Wasser die Temperatur \(T = 18 + 47 \cdot 0.96^t\) (in °C).', unbekannte='t', teile=[
  t(r'Nach wie vielen Stunden sind es noch \(40\,°\text{C}\)? Runde auf eine Dezimale.', r'\(t \approx 18.6\) Stunden', r'\(t\) steht im Exponenten. Zuerst die Potenz allein stellen:\[ 40 = 18 + 47 \cdot 0.96^t \]\[ 0.96^t = \frac{22}{47} \]\[ t = \frac{\lg\left(\frac{22}{47}\right)}{\lg(0.96)} \approx 18.6 \][[log(22÷47)÷log(0.96)|18.59549386]]', "los('18 + 47*0.96**x', '40')[0]", werte=dict(t="los('18 + 47*0.96**x', '40')[0]")),
  t(r'Wann sinkt die Temperatur auf \(15\,°\text{C}\)? Begründe mit der Gleichung.', r'Nie, \(\mathbb{L} = \{\,\}\)', r'\[ 15 = 18 + 47 \cdot 0.96^t \]\[ 0.96^t = -\frac{3}{47} \]Eine Potenz mit positiver Basis ist nie negativ. Die Temperatur nähert sich \(18\,°\text{C}\), das ist die Temperatur des Raums.', "menge(*los('18 + 47*0.96**x', '15'))"),
 ]),

 dict(id='a3', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='mittel', titel='Leitung zum Haus', rechner=False, lernen='p3', bild=leitung(),
  auftrag=r'Eine Leitung führt vom Haus \(H\) gerade zum Punkt \(P\) an der Strasse und dann der Strasse entlang zum Anschluss \(S\) (Masse in m, Bild nicht massstäblich). Sie soll genau \(120\) m lang werden. Gesucht ist die Strecke \(x\) von \(F\) nach \(P\).', teile=[
  t(r'Stelle die Gleichung für \(x\) auf und nenne ihren Typ.', r'Vereinfacht \(\sqrt{x^2 + 1600} - x = 20\), Wurzelgleichung', r'Das Stück von \(H\) nach \(P\) ist die Hypotenuse eines rechtwinkligen Dreiecks: \(\sqrt{x^2 + 40^2}\). Von \(P\) nach \(S\) bleiben \(100 - x\). Zusammen sind es \(120\) m:\[ \sqrt{x^2 + 40^2} + 100 - x = 120 \]Beidseitig \(100\) subtrahieren.<br>\(x\) steht unter der Wurzel, es ist eine Wurzelgleichung.', "gleich(sqrt(30**2 + 40**2) + 100 - 30, 120)", schein=[30]),
  t(r'Löse die Gleichung und überprüfe das Ergebnis.', r'\(x = 30\) m', r'Die Wurzel allein stellen, dann quadrieren:\[ \sqrt{x^2 + 1600} = x + 20 \]\[ x^2 + 1600 = x^2 + 40x + 400 \]\[ 40x = 1200 \]\[ x = 30 \]Probe: \(\sqrt{2500} + 70 = 50 + 70 = 120\). \(P\) liegt zwischen \(F\) und \(S\), das passt.', "los('sqrt(x**2 + 40**2) + 100 - x', '120')[0]"),
 ]),

 dict(id='a4', kompetenz='2.1-2', stufe='anwendung', niveau='mittel', titel='Boot für eine Gruppe', rechner=False, lernen='p7',
  auftrag=r'Eine Gruppe mietet für einen Tag ein Boot. Es kostet \(240\) CHF, alle zahlen gleich viel. Zwei Personen fallen aus, darum zahlt jede übrige Person \(10\) CHF mehr. \(x\) ist die ursprüngliche Anzahl Personen.', teile=[
  t(r'Stelle eine Gleichung für \(x\) auf und bestimme alle Lösungen.', r'\(\frac{240}{x - 2} = \frac{240}{x} + 10\), \(\mathbb{L} = \{-6; 8\}\)', r'Geplant waren \(\frac{240}{x}\) CHF pro Person. Mit zwei Personen weniger sind es \(\frac{240}{x - 2}\) CHF, das sind \(10\) CHF mehr:\[ \frac{240}{x - 2} = \frac{240}{x} + 10 \]Definiert für \(x \neq 0\) und \(x \neq 2\). Mit \(x(x - 2)\) multiplizieren:\[ 240x = 240(x - 2) + 10x(x - 2) \]\[ 0 = 10x^2 - 20x - 480 \]Durch \(10\) teilen:\[ x^2 - 2x - 48 = 0 \]\[ (x - 8)(x + 6) = 0 \]', "(None, menge(*los('240/(x-2)', '240/x + 10')))"),
  t(r'Wie viele Personen fahren mit, und was zahlt jede?', r'\(6\) Personen, je \(40\) CHF', r'Eine Anzahl ist nicht negativ, \(-6\) passt nicht zur Sache. Geplant waren \(8\) Personen, es fahren \(8 - 2 = 6\) mit.<br>Kontrolle: \(\frac{240}{8} = 30\) und \(\frac{240}{6} = 40\), das sind \(10\) CHF mehr.', "(los('240/(x-2)', '240/x + 10')[1] - 2, 240/(los('240/(x-2)', '240/x + 10')[1] - 2))"),
 ]),

 dict(id='a5', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='mittel', titel='Zwei Bakterienstämme', rechner=True, lernen='p6', unbekannte='t',
  auftrag=r'In einer Probe wächst der resistente Stamm nach \(A(t) = 600 \cdot 2^{\frac{t}{3}}\), der empfindliche nimmt unter dem Antibiotikum nach \(B(t) = 4800 \cdot 2^{-\frac{t}{6}}\) ab (Anzahl Zellen, \(t\) in Stunden).', teile=[
  t(r'Wann haben beide Stämme gleich viele Zellen? Wie viele sind es dann je?', r'\(t = 6\) Stunden, je \(2400\) Zellen', r'\[ 600 \cdot 2^{\frac{t}{3}} = 4800 \cdot 2^{-\frac{t}{6}} \]Durch \(600\) teilen und mit \(2^{\frac{t}{6}}\) multiplizieren:\[ 2^{\frac{t}{3} + \frac{t}{6}} = 8 \]\[ 2^{\frac{t}{2}} = 2^3 \]\[ t = 6 \]\(600 \cdot 2^2 = 2400\) und \(4800 \cdot 2^{-1} = 2400\)', "(los('600*2**(x/3)', '4800*2**(-x/6)')[0], 600*2**(los('600*2**(x/3)', '4800*2**(-x/6)')[0]/3))"),
  t(r'Wann hat der resistente Stamm zehnmal so viele Zellen wie der empfindliche? Runde auf eine Dezimale.', r'\(t \approx 12.6\) Stunden', r'\[ 600 \cdot 2^{\frac{t}{3}} = 10 \cdot 4800 \cdot 2^{-\frac{t}{6}} \]\[ 2^{\frac{t}{2}} = 80 \]Logarithmieren:\[ \frac{t}{2} = \frac{\lg(80)}{\lg(2)} \][[2×log(80)÷log(2)|12.64385619]]', "los('600*2**(x/3)', '10*4800*2**(-x/6)')[0]", werte=dict(t="los('600*2**(x/3)', '10*4800*2**(-x/6)')[0]")),
 ]),

 dict(id='a6', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='anspruchsvoll', titel='Kugeltank', rechner=True, lernen='p8', bild=kugeltank(), unbekannte='h',
  auftrag=r'Ein Kugeltank hat den Radius \(1.5\) m. Bis zur Höhe \(h\) gefüllt (in m) enthält er das Volumen \(V = \frac{\pi h^2 (4.5 - h)}{3}\) (in \(\text{m}^3\)). Es sind \(10\,\text{m}^3\) Wasser im Tank.', teile=[
  t(r'Welcher Typ von Gleichung entsteht für \(h\)? Warum kannst du sie nicht durch Isolieren und Umkehren lösen?', r'Polynomgleichung dritten Grades: \(h\) kommt in zwei verschiedenen Potenzen vor.', r'\[ \pi h^2(4.5 - h) = 30 \]\[ 4.5h^2 - h^3 = \frac{30}{\pi} \]\(h^2\) und \(h^3\) lassen sich nicht zusammenfassen. Ausklammern hilft auch nicht, weil rechts nicht null steht.', "len(los('pi*x**2*(4.5-x)/3', '10', 0, 3)) == 1", schein=[1.9261781305689387]),
  t(r'Bestimme \(h\) mit der Wertetabelle auf zwei Dezimalen.', r'\(h \approx 1.93\) m', r'Tabelle für \(V(h)\), gesucht ist der Wert \(10\). Nur Höhen zwischen \(0\) und \(3\) sind möglich.<br>\(V(1) \approx 3.67\), \(V(2) \approx 10.47\): dazwischen.<br>\(V(1.9) \approx 9.83\) und \(V(2) \approx 10.47\)<br>\(V(1.92) \approx 9.96\) und \(V(1.93) \approx 10.02\)<br>Mitte: \(V(1.925) \approx 9.99\) ist noch zu klein, also liegt \(h\) über \(1.925\).', "los('pi*x**2*(4.5-x)/3', '10', 0, 3)[0]", werte=dict(V='lambda h: pi*h**2*(4.5-h)/3')),
  t(r'Die Gleichung hat noch die Lösungen \(-1.28\) und \(3.86\) (gerundet). Warum zählen sie nicht?', r'Die Füllhöhe liegt zwischen \(0\) und \(3\) m.', r'Eine Höhe ist nicht negativ, und der Tank ist nur \(2 \cdot 1.5 = 3\) m hoch. Die Formel gilt nur für \(0 \leq h \leq 3\).<br>Kontrolle: Der volle Tank fasst \(\frac{4}{3}\pi \cdot 1.5^3 \approx 14.1\,\text{m}^3\). Mit \(10\,\text{m}^3\) ist er mehr als halb voll, \(h\) muss also grösser als \(1.5\) sein.', "(0, 3, [round(z, 2) for z in los('pi*x**2*(4.5-x)/3', '10')] == [-1.28, 1.93, 3.86])", schein=[1.9261781305689387]),
 ]),

]

for _a, _b in (('§A', len(AUFGABEN)), ('§T', sum(len(a['teile']) for a in AUFGABEN))):
    SEITE['lead'] = SEITE['lead'].replace(_a, str(_b))
