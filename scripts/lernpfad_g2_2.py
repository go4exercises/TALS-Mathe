r"""Lernpfad 2.2 Lineare und quadratische Gleichungen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 2.2 wiederholen.
Abgrenzung: Ansatz ohne Lösen, Äquivalenz, Gleichungstypen und Formeln umstellen gehören zu 2.1, Gleichungssysteme zu 2.3, Parabeln und
Extremwerte zu 3.3. Biquadratische Gleichungen, Substitution, Bruchungleichungen, Wurzeln und Beträge gehören ins Schwerpunktfach.
"""
import functools
import math
from fractions import Fraction

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, figur, graph_frei, kreis, name, schiebe, schrift, strecke, vieleck, vztabelle

LIN, QUA = 'grundlagen/g2-2a-lineare-gleichungen.html', 'grundlagen/g2-2b-quadratische-gleichungen.html'
TEXT = 'grundlagen/g2-modellieren.html'
SEITE = dict(datei='lernpfade/lineare-quadratische-gleichungen.html', nr='2.2', titel='Lineare und quadratische Gleichungen', matrix='g2', nav='g2-2a',
             lead='§A Aufgaben mit §T Teilaufgaben, von der linearen Gleichung bis zu Parametern und Textaufgaben. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Terme ausmultiplizieren und faktorisieren, zum Beispiel \(x^2 - x - 6 = (x - 3)(x + 2)\), und mit Brüchen rechnen.',
             vorlink=[('Themenseite 1.3 Algebraische Terme', 'grundlagen/g1-3-algebraische-terme.html'), ('Themenseite 2.1 Grundlagen', 'grundlagen/g2-1-grundlagen.html')],
             einstieg=[('der Themenseite 2.2a Lineare Gleichungen', LIN), ('der Themenseite 2.2b Quadratische Gleichungen', QUA)],
             themen=[('Lineare Gleichungen lösen', LIN + '#verfahren'),
                     ('Keine, eine oder unendlich viele Lösungen', LIN + '#spezialfaelle'),
                     ('Lineare Gleichungen mit Parameter', LIN + '#parameter'),
                     ('Lineare Ungleichungen', LIN + '#ungleichungen'),
                     ('Quadratische Gleichungen lösen', QUA + '#verfahren'),
                     ('Faktorisieren und Satz von Vieta', QUA + '#vieta'),
                     ('Diskriminante und Parameter', QUA + '#parameter'),
                     ('Bruchgleichungen', QUA + '#bruchgleichungen'),
                     ('Quadratische Ungleichungen', QUA + '#ungleichungen'),
                     ('Textaufgaben: vom Text zur Gleichung', TEXT + '#definition'),
                     ('Zahlenrätsel', TEXT + '#zahlen'),
                     ('Mischen und Verdünnen', TEXT + '#mischen'),
                     ('Zeit, Weg und Leistung', QUA + '#einstieg')],
             kurz=['Lineare Gleichungen', 'Quadratische Gleichungen'],
             anwendung='Hier sind die beiden Kompetenzen gemischt. Entscheide selbst, welche Gleichung entsteht, und prüfe, welche Lösungen zur Sache passen.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[100, 165], vertiefung=[16, 38], zusatz=[12, 12], anwendung=60)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '2.2-1'): 50, ('kern', '2.2-2'): 69,
          ('vertiefung', '2.2-1'): 5, ('vertiefung', '2.2-2'): 12,
          ('zusatz', '2.2-1'): 2, ('zusatz', '2.2-2'): 2, ('anwendung', ''): 15}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Hilfen für den Selbsttest: Sie rechnen mit den Termen aus dem Auftrag, ohne sie umzuformen ────────────────────────────────
_RAUM = dict(sqrt=math.sqrt, pi=math.pi, abs=abs)


@functools.lru_cache(None)
def _code(text):
    return compile(text, text, 'eval')


def _wert(text, **namen):
    """Wert eines Terms oder einer Bedingung; None, wo etwas nicht definiert ist."""
    try:
        return eval(_code(text), {**_RAUM, **namen})
    except (ValueError, ZeroDivisionError):
        return None


@functools.lru_cache(None)
def los(links, rechts='0', von=-60, bis=60, fein=24, **buchstaben):
    """Alle Lösungen von links = rechts im Intervall, aufsteigend, nur durch Einsetzen und Halbieren. fein: Rasterpunkte je Einheit."""
    f = lambda x: _wert(f'({links}) - ({rechts})', x=x, **buchstaben)
    n = round(fein * (bis - von))
    xs = [von + i / fein for i in range(n + 1)]
    ys, treffer = [f(x) for x in xs], []
    null = lambda y: y is not None and abs(y) < 1e-10
    for i, y in enumerate(ys):
        if null(y):
            treffer.append(xs[i])
        elif i < n and y is not None and ys[i + 1] is not None and not null(ys[i + 1]) and (y < 0) != (ys[i + 1] < 0):
            a, b = xs[i], xs[i + 1]
            for _ in range(90):
                m = (a + b) / 2
                ym = f(m)
                if ym is None:
                    break
                a, b = (m, b) if (ym < 0) == (y < 0) else (a, m)
            ym = f((a + b) / 2)
            if ym is not None and abs(ym) < 1e-6 * (1 + abs(y) + abs(ys[i + 1])):    # an einer Polstelle wird der Wert riesig statt null
                treffer.append((a + b) / 2)
    aus = []
    for x in treffer:
        r = round(x, 7)
        x = r if null(f(r)) else x
        if not aus or x - aus[-1] > 1e-6:
            aus.append(x)
    return tuple(aus)


def d(term, x):
    """Ist der Term für x definiert?"""
    return _wert(term, x=x) is not None


def w(bedingung, x, **namen):
    return bool(_wert(bedingung, x=x, **namen))


def immer(bedingung, **namen):
    """Die Bedingung gilt für jedes x auf einem Raster."""
    return all(_wert(bedingung, x=i / 4, **namen) for i in range(-120, 121))


def koeff(links, rechts='0', **namen):
    """(a, b, c) von links - rechts = ax^2 + bx + c, aus drei Funktionswerten."""
    f = lambda x: _wert(f'({links}) - ({rechts})', x=Fraction(x), **namen)
    c = f(0)
    return (f(1) + f(-1)) / 2 - c, (f(1) - f(-1)) / 2, c


def anzahl(links, rechts='0', **namen):
    """Anzahl Lösungen in Worten, für lineare und quadratische Gleichungen."""
    a, b, c = koeff(links, rechts, **namen)
    if a:
        q = b * b - 4 * a * c
        return 'zwei' if q > 0 else 'eine' if q == 0 else 'keine'
    return 'genau eine' if b else 'keine' if c else 'unendlich viele'


def wann(links, rechts, wort, von=-12, bis=12, **namen):
    """Alle Werte des Parameters p (Vielfache von 1/12 oder 1/5), für die anzahl() dieses Wort gibt."""
    zahlen = sorted({Fraction(k, n) for n in (12, 5) for k in range(n * von, n * bis + 1)})
    return [z for z in zahlen if anzahl(links, rechts, p=z, **namen) == wort]


def aus_loesungen(u, v):
    """Grundform mit kleinsten ganzen Zahlen zu den Lösungen u und v, als Text."""
    s, p = Fraction(u + v).limit_denominator(1000), Fraction(u * v).limit_denominator(1000)
    a = math.lcm(s.denominator, p.denominator)
    vor = lambda k, x: '' if k == 0 else f" {'-' if k < 0 else '+'} {'' if abs(k) == 1 and x else abs(k)}{x}"
    return rf"\({'' if a == 1 else a}x^2{vor(int(-s * a), 'x')}{vor(int(p * a), '')} = 0\)"


HILFEN = dict(los=los, d=d, w=w, immer=immer, koeff=koeff, anzahl=anzahl, wann=wann, aus_loesungen=aus_loesungen, next=next)


def L(links, rechts='0', D=None, **mehr):
    """pruefung einer Gleichung: Lösungsmenge, davor auf Wunsch die Definitionsmenge des Terms D."""
    m = f"menge(*los('{links}', '{rechts}'{''.join(f', {k}={v}' for k, v in mehr.items())}))"
    return f"""(bereich("d('{D}', x)"), {m})""" if D else m


def U(bedingung):
    """pruefung einer Ungleichung: Lösungsbereich durch Einsetzen."""
    return f"""bereich("w('{bedingung}', x)")"""


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def mass(x0, y0, x1, y1, text, dx=0, dy=0, art='schrift'):
    """Masslinie mit Endstrichen und Beschriftung in der Mitte."""
    waag = abs(y1 - y0) < 0.1
    ende = lambda x, y: strecke(x, y - 5, x, y + 5, GRAU, 1.2) if waag else strecke(x - 5, y, x + 5, y, GRAU, 1.2)
    x, y = (x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy
    return strecke(x0, y0, x1, y1, GRAU, 1.2) + ende(x0, y0) + ende(x1, y1) + (name(x, y, text, ORANGE, 17) if art == 'name' else schrift(x, y, text, SCHWARZ, 14))


def rechteck(x, y, b, h, farbe=BLAU, dicke=2, fuellung='none'):
    return vieleck([(x, y), (x + b, y), (x + b, y + h), (x, y + h)], farbe, dicke, fuellung)


HELL = '#e8eff8'


def tischplatte():
    x0, y0, r, lang = 24, 18, 52, 290
    mitte = y0 + r
    rand = (f'<path d="M{x0 + r} {y0}H{x0 + lang - r}A{r} {r} 0 0 1 {x0 + lang - r} {y0 + 2 * r}H{x0 + r}A{r} {r} 0 0 1 {x0 + r} {y0}Z" '
            f'fill="{HELL}" stroke="{BLAU}" stroke-width="2.2"/>')
    return figur('Tischplatte von oben: ein Rechteck, links und rechts je ein angesetzter Halbkreis mit dem Radius r. Die ganze Platte ist 2.4 m lang.', 344, 162, rand,
                 strecke(x0 + r, y0, x0 + r, y0 + 2 * r, GRAU, 1.3, '5 4'), strecke(x0 + lang - r, y0, x0 + lang - r, y0 + 2 * r, GRAU, 1.3, '5 4'),
                 strecke(x0 + r, mitte, x0 + r - r * 0.8, mitte - r * 0.6, ORANGE, 2), kreis(x0 + r, mitte, 3, ORANGE, 1, ORANGE), name(x0 + r - 16, mitte - 21, 'r', ORANGE, 17),
                 mass(x0, y0 + 2 * r + 16, x0 + lang, y0 + 2 * r + 16, '2.4 m', 0, 18))


def wegkreuz():
    m, x0, y0, x = 20, 14, 14, 2
    sx, sy = 7, 4
    beet = lambda a, b, c, e: rechteck(x0 + a * m, y0 + b * m, c * m, e * m, GRUEN, 1.6, '#e4f0e8')
    return figur('Rechteckiger Garten, 12 m breit und 9 m hoch. Ein vertikaler und ein horizontaler Weg der Breite x kreuzen sich, übrig bleiben vier Beete.', 324, 232,
                 rechteck(x0, y0, 12 * m, 9 * m, SCHWARZ, 1.8, '#f0ebe0'),
                 beet(0, 0, sx, sy), beet(sx + x, 0, 12 - sx - x, sy), beet(0, sy + x, sx, 9 - sy - x), beet(sx + x, sy + x, 12 - sx - x, 9 - sy - x),
                 name(x0 + (sx + 1) * m, y0 + 1.6 * m, 'x', ORANGE, 18), strecke(x0 + sx * m + 1, y0 + 2.1 * m, x0 + (sx + 2) * m - 1, y0 + 2.1 * m, ORANGE, 1.8),
                 name(x0 + 2 * m + 13, y0 + 5 * m + 5, 'x', ORANGE, 18), strecke(x0 + 2 * m, y0 + sy * m + 1, x0 + 2 * m, y0 + (sy + 2) * m - 1, ORANGE, 1.8),
                 mass(x0, y0 + 9 * m + 14, x0 + 12 * m, y0 + 9 * m + 14, '12 m', 0, 18), mass(x0 + 12 * m + 14, y0, x0 + 12 * m + 14, y0 + 9 * m, '9 m', 24, 5))


def becken():
    m, x0, y0, x = 25, 14, 14, 1.4
    return figur('Rechteckiges Becken, 8 m lang und 4 m breit, ringsum ein Streifen aus Platten mit der Breite x.', 304, 200,
                 rechteck(x0, y0, (8 + 2 * x) * m, (4 + 2 * x) * m, SCHWARZ, 1.8, '#f0ebe0'), rechteck(x0 + x * m, y0 + x * m, 8 * m, 4 * m, BLAU, 2, HELL),
                 schrift(x0 + (x + 4) * m, y0 + (x + 4) * m - 9, '8 m', SCHWARZ, 14), schrift(x0 + (x + 8) * m - 20, y0 + (x + 2) * m + 5, '4 m', SCHWARZ, 14),
                 strecke(x0 + 1, y0 + (x + 2) * m, x0 + x * m - 1, y0 + (x + 2) * m, ORANGE, 1.8), name(x0 + x * m / 2, y0 + (x + 2) * m - 8, 'x', ORANGE, 18),
                 strecke(x0 + (x + 4) * m, y0 + 1, x0 + (x + 4) * m, y0 + x * m - 1, ORANGE, 1.8), name(x0 + (x + 4) * m + 12, y0 + x * m / 2 + 5, 'x', ORANGE, 18))


def karton():
    m, x0, y0, x = 8, 34, 32, 4.5
    ecke = lambda a, b: rechteck(x0 + a * m, y0 + b * m, x * m, x * m, GRAU, 1.4, '#eeeae1')
    return figur('Karton, 30 cm lang und 20 cm breit. In jeder Ecke ist ein Quadrat mit der Seite x abgetrennt, strichliert sind die Faltlinien.', 346, 236,
                 rechteck(x0, y0, 30 * m, 20 * m, SCHWARZ, 2, '#fff'), ecke(0, 0), ecke(30 - x, 0), ecke(0, 20 - x), ecke(30 - x, 20 - x),
                 *[strecke(x0 + a * m, y0 + b * m, x0 + c * m, y0 + e * m, BLAU, 1.8, '6 4') for a, b, c, e in ((x, x, 30 - x, x), (x, 20 - x, 30 - x, 20 - x), (x, x, x, 20 - x), (30 - x, x, 30 - x, 20 - x))],
                 schrift(x0 + 15 * m, y0 + 10 * m + 5, 'Boden', BLAU, 15),
                 strecke(x0, y0 - 7, x0 + x * m, y0 - 7, ORANGE, 1.8), name(x0 + x * m / 2, y0 - 13, 'x', ORANGE, 18), strecke(x0 - 7, y0, x0 - 7, y0 + x * m, ORANGE, 1.8), name(x0 - 18, y0 + x * m / 2 + 5, 'x', ORANGE, 18),
                 mass(x0, y0 + 20 * m + 14, x0 + 30 * m, y0 + 20 * m + 14, '30 cm', 0, 18), mass(x0 + 30 * m + 14, y0, x0 + 30 * m + 14, y0 + 20 * m, '20 cm', 28, 5))


def parabel_gerade():
    return schiebe(graph_frei('Nach oben geöffnete Parabel mit dem tiefsten Punkt (0 | −2) und steigende Gerade durch (0 | 1). Sie schneiden sich bei −2 und bei 3.', (-4, 4, -3, 7),
                      [dict(f=lambda x: x * x / 2 - 2, farbe=BLAU), dict(f=lambda x: x / 2 + 1, farbe=ORANGE)], [dict(x=-2, y=0, name='S', index='1', dx=-14, dy=27), dict(x=3, y=2.5, name='S', index='2', dx=12, dy=8)],
                      einheit=(30, 25)),
                   ('−2', -10, 0, 0), ('2', -9, 0, 0), ('−2', 0, 9, 1))


AUFGABEN = [

 # ══ 2.2-1 Lineare Gleichungen: Kern (15 Aufgaben, 50 Teile) ═══════════════════════════════════════════
 dict(id='k1', kompetenz='2.2-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p2',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Die Gleichung \(4x = 0\) hat keine Lösung.', 'Falsch', r'Teilen durch \(4\) gibt \(x = 0\). Die Zahl \(0\) ist eine Lösung: \(\mathbb{L} = \{0\}\). «Keine Lösung» heisst dagegen \(\mathbb{L} = \{\,\}\).',
    "len(los('4*x')) == 0", werte=dict(x='0')),
  t(r'Eine Gleichung kann linear sein, auch wenn am Anfang \(x^2\) darin vorkommt.', 'Richtig', r'Zum Beispiel \(x^2 + 3x = x^2 - 6\). Auf beiden Seiten \(x^2\) subtrahieren: \(3x = -6\). Das ist eine lineare Gleichung mit der Lösung \(-2\).',
    "koeff('x**2 + 3*x', 'x**2 - 6')[0] == 0 and koeff('x**2 + 3*x', 'x**2 - 6')[1] != 0", werte=dict(x='-2')),
  t(r'Bleibt beim Umformen \(0 = 0\) übrig, so ist \(0\) die einzige Lösung.', 'Falsch', r'\(0 = 0\) ist wahr, egal was man für \(x\) einsetzt. Darum ist jede Zahl eine Lösung: \(\mathbb{L} = \mathbb{R}\). Beispiel: \(2(x + 1) = 2x + 2\). '
    r'Bleibt dagegen eine falsche Aussage übrig, etwa dass \(0\) gleich \(5\) sei, so gibt es keine Lösung.', "anzahl('2*(x+1)', '2*x+2') == 'genau eine'"),
  t(r'Aus \(-5x \geq 20\) folgt \(x \leq -4\).', 'Richtig', r'Beide Seiten durch \(-5\) teilen. Bei einer negativen Zahl dreht sich das Ungleichheitszeichen um: \(x \leq -4\). Probe mit \(-6\): \(-5 \cdot (-6) = 30\), und \(30 \geq 20\) stimmt.',
    "gleichwertig('-5*x >= 20', 'x <= -4')", werte=dict(x='-6')),
  t(r'Die Gleichung \(\frac{3}{x} = 0\) hat die Lösung \(0\).', 'Falsch', r'Für \(0\) ist der Bruch nicht definiert. Ein Bruch ist nur dann null, wenn sein Zähler null ist, und der Zähler ist hier immer \(3\). Es gibt keine Lösung.',
    "len(los('3/x')) > 0"),
 ]),

 dict(id='k2', kompetenz='2.2-1', stufe='kern', titel='Klammern', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(7 - (3 - x) = 2x\)', r'\(\mathbb{L} = \{4\}\)', r'Das Minus vor der Klammer kehrt beide Vorzeichen um:\[ 7 - 3 + x = 2x \]\[ 4 + x = 2x \]\[ x = 4 \]Probe: \(7 - (3 - 4) = 8\) und \(2 \cdot 4 = 8\)', L('7 - (3 - x)', '2*x')),
  t(r'\(3(2x - 5) - 4(x - 7) = 5\)', r'\(\mathbb{L} = \{-4\}\)', r'Ausmultiplizieren, dabei auf \(-4 \cdot (-7) = 28\) achten:\[ 6x - 15 - 4x + 28 = 5 \]\[ 2x + 13 = 5 \]\[ 2x = -8 \]\[ x = -4 \]Probe: \(3 \cdot (-13) - 4 \cdot (-11) = -39 + 44 = 5\)',
    L('3*(2*x - 5) - 4*(x - 7)', '5')),
  t(r'\(x(x + 6) = (x + 4)(x - 1)\)', r'\(\mathbb{L} = \left\{-\frac{4}{3}\right\}\)', r'\[ x^2 + 6x = x^2 + 3x - 4 \]\(x^2\) steht auf beiden Seiten und fällt weg:\[ 3x = -4 \]\[ x = -\frac{4}{3} \]', L('x*(x + 6)', '(x + 4)*(x - 1)')),
  t(r'\((x - 3)^2 - (x + 5)^2 = 8\)', r'\(\mathbb{L} = \left\{-\frac{3}{2}\right\}\)', r'Binomische Formeln anwenden. Das zweite Ergebnis bleibt in einer Klammer, weil ein Minus davor steht:\[ x^2 - 6x + 9 - (x^2 + 10x + 25) = 8 \]\[ -16x - 16 = 8 \]\[ -16x = 24 \]\[ x = -\frac{3}{2} \]',
    L('(x - 3)**2 - (x + 5)**2', '8')),
 ]),

 dict(id='k3', kompetenz='2.2-1', stufe='kern', titel='Brüche und Dezimalzahlen', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(\displaystyle \frac{x}{4} - \frac{x}{6} = 2\)', r'\(\mathbb{L} = \{24\}\)', r'Der Hauptnenner ist \(12\). Jeden Summanden damit multiplizieren, auch die \(2\):\[ 3x - 2x = 24 \]\[ x = 24 \]Probe: \(\frac{24}{4} - \frac{24}{6} = 6 - 4 = 2\)', L('x/4 - x/6', '2')),
  t(r'\(\displaystyle \frac{5x + 1}{6} = \frac{3x - 2}{4}\)', r'\(\mathbb{L} = \{-8\}\)', r'Mit \(12\) multiplizieren. Der ganze Zähler kommt in eine Klammer:\[ 2(5x + 1) = 3(3x - 2) \]\[ 10x + 2 = 9x - 6 \]\[ x = -8 \]Probe: \(\frac{-39}{6} = -6.5\) und \(\frac{-26}{4} = -6.5\)',
    L('(5*x + 1)/6', '(3*x - 2)/4')),
  t(r'\(\displaystyle \frac{2x - 1}{5} - \frac{x - 4}{2} = 3\)', r'\(\mathbb{L} = \{-12\}\)', r'Mit \(10\) multiplizieren. Das Minus gilt für den ganzen zweiten Zähler:\[ 2(2x - 1) - 5(x - 4) = 30 \]\[ 4x - 2 - 5x + 20 = 30 \]\[ -x + 18 = 30 \]\[ x = -12 \]Probe: \(\frac{-25}{5} - \frac{-16}{2} = -5 + 8 = 3\)',
    L('(2*x - 1)/5 - (x - 4)/2', '3')),
  t(r'\(\displaystyle 0.3(x - 2) + \frac{x}{2} = 1.8\)', r'\(\mathbb{L} = \{3\}\)', r'Mit \(10\) multiplizieren, dann stehen nur noch ganze Zahlen da:\[ 3(x - 2) + 5x = 18 \]\[ 8x - 6 = 18 \]\[ 8x = 24 \]\[ x = 3 \]Probe: \(0.3 \cdot 1 + 1.5 = 1.8\)', L('0.3*(x - 2) + x/2', '1.8')),
 ]),

 dict(id='k4', kompetenz='2.2-1', stufe='kern', titel='Zuordnen: keine, eine oder jede Zahl?', rechner=False, lernen='p2',
  auftrag=r'Wie viele Lösungen hat die Gleichung in \(\mathbb{R}\)? Eine Antwort darf mehrmals vorkommen.', auswahl=['genau eine', 'keine', 'unendlich viele'], teile=[
  t(r'\(5(x - 2) + 3 = 5x - 7\)', 'unendlich viele', r'Links steht \(5x - 10 + 3 = 5x - 7\), also dasselbe wie rechts. Die Gleichung stimmt für jede Zahl: \(\mathbb{L} = \mathbb{R}\).', "anzahl('5*(x-2)+3', '5*x-7')"),
  t(r'\(6x - 4 = 2(3x + 2)\)', 'keine', r'Rechts steht \(6x + 4\). Auf beiden Seiten \(6x\) subtrahieren: Links bleibt \(-4\), rechts \(4\). Das ist falsch, egal was man für \(x\) einsetzt: \(\mathbb{L} = \{\,\}\).', "anzahl('6*x-4', '2*(3*x+2)')", terme=False,
    werte=dict(x='1e14')),
  t(r'\(9x = 4x\)', 'genau eine', r'Auf beiden Seiten \(4x\) subtrahieren: \(5x = 0\), also \(x = 0\). Wer durch \(x\) teilt, verliert diese Lösung.', "anzahl('9*x', '4*x')", werte=dict(x='0')),
 ]),

 dict(id='k5', kompetenz='2.2-1', stufe='kern', titel='Drei Werte für p', rechner=False, lernen='p3',
  auftrag=r'Gegeben ist die Gleichung \(p^2 x + 3p = 9(x + 1)\) mit der Lösungsvariablen \(x\). Setze für \(p\) die Zahl ein und bestimme die Lösungsmenge.', teile=[
  t(r'\(p = 0\)', r'\(\mathbb{L} = \{-1\}\)', r'Links bleibt null:\[ 0 = 9(x + 1) \]\[ 0 = x + 1 \]\[ x = -1 \]', L('p**2*x + 3*p', '9*(x + 1)', p=0), werte=dict(p='0')),
  t(r'\(p = 3\)', r'\(\mathbb{L} = \mathbb{R}\)', r'\[ 9x + 9 = 9(x + 1) \]\[ 9x + 9 = 9x + 9 \]Beide Seiten sind gleich, jede Zahl ist eine Lösung.', "(bereich('True'), anzahl('p**2*x + 3*p', '9*(x + 1)', p=3) == 'unendlich viele')", werte=dict(p='3')),
  t(r'\(p = -3\)', r'\(\mathbb{L} = \{\,\}\)', r'\(p^2 = (-3)^2 = 9\) und \(3p = -9\):\[ 9x - 9 = 9x + 9 \]\(9x\) fällt weg. Links bleibt \(-9\), rechts \(9\). Das ist falsch, es gibt keine Lösung.',
    "(menge(), anzahl('p**2*x + 3*p', '9*(x + 1)', p=-3) == 'keine')", werte=dict(p='-3')),
 ]),

 dict(id='k6', kompetenz='2.2-1', stufe='kern', titel='Buchstaben statt Zahlen', rechner=False, lernen='p3',
  auftrag=r'Löse nach \(x\) auf. Vereinfache so weit wie möglich.', teile=[
  t(r'\(2(x - c) = 7c - x\)', r'\(x = 3c\)', r'\(c\) behandelst du wie eine Zahl:\[ 2x - 2c = 7c - x \]\[ 3x = 9c \]\[ x = 3c \]', "los('2*(x-c)', '7*c-x', c=c)[0]", werte=dict(x="los('2*(x-c)', '7*c-x', c=c)[0]")),
  t(r'\(r(x - r) = s(x - s)\) mit \(r \neq s\)', r'\(x = r + s\)', r'Alle Summanden mit \(x\) auf eine Seite, dann \(x\) ausklammern:\[ rx - r^2 = sx - s^2 \]\[ rx - sx = r^2 - s^2 \]\[ x(r - s) = (r + s)(r - s) \]Wegen \(r \neq s\) darf man durch \(r - s\) teilen:\[ x = r + s \]',
    "los('r*(x-r)', 's*(x-s)', r=r, s=s)[0]", werte=dict(x="los('r*(x-r)', 's*(x-s)', r=r, s=s)[0]"), bedingung='abs(r - s) > 0.5'),
  t(r'\(\displaystyle \frac{2}{x} + \frac{1}{a} = 1\) mit \(a \neq 0\) und \(a \neq 1\)', r'\(x = \frac{2a}{a - 1}\)', r'Den Bruch mit \(x\) allein stellen und rechts gleichnamig machen:\[ \frac{2}{x} = 1 - \frac{1}{a} \]\[ \frac{2}{x} = \frac{a - 1}{a} \]Beide Seiten umkehren, dann mit \(2\) multiplizieren:\[ \frac{x}{2} = \frac{a}{a - 1} \]\[ x = \frac{2a}{a - 1} \]',
    "los('2/x + 1/a', '1', a=a)[0]", werte=dict(x="los('2/x + 1/a', '1', a=a)[0]"), bedingung='a > 1.3'),
  t(r'\(\displaystyle \frac{x + t}{x - t} = 4\) mit \(t \neq 0\)', r'\(x = \frac{5t}{3}\)', r'Mit \(x - t\) multiplizieren:\[ x + t = 4(x - t) \]\[ x + t = 4x - 4t \]\[ 5t = 3x \]\[ x = \frac{5t}{3} \]Das ist nicht \(t\), der Nenner ist also nicht null.', "los('(x+t)/(x-t)', '4', t=t)[0]", werte=dict(x="los('(x+t)/(x-t)', '4', t=t)[0]")),
 ]),

 dict(id='k7', kompetenz='2.2-1', stufe='kern', titel='Für jeden Wert des Parameters', rechner=False, lernen='p3', lang=True,
  auftrag=r'Bestimme die Lösungen für jeden reellen Wert des Parameters \(t\) oder \(b\). Unterscheide die Fälle.', teile=[
  t(r'\(tx = 4t + x\)', r'\(t \neq 1\): \(x = \frac{4t}{t - 1}\); \(t = 1\): keine Lösung', r'Alle Summanden mit \(x\) auf eine Seite, dann ausklammern:\[ tx - x = 4t \]\[ (t - 1)x = 4t \]Durch \(t - 1\) darf man nur teilen, wenn \(t \neq 1\) ist:\[ x = \frac{4t}{t - 1} \]'
    r'Für \(t = 1\) steht links \(0 \cdot x\), also null, und rechts \(4\). Das ist für keine Zahl wahr.', "(wann('p*x', '4*p+x', 'keine')[0], los('t*x', '4*t+x', t=t)[0], None, anzahl('t*x', '4*t+x', t=1) == 'keine')", bedingung='t > 1.3', werte=dict(x='4*t/(t-1)')),
  t(r'\(\displaystyle \frac{bx}{3} + 2 = x + \frac{2b}{3}\)', r'\(b \neq 3\): \(x = 2\); \(b = 3\): jede Zahl ist Lösung', r'Mit \(3\) multiplizieren und ordnen:\[ bx + 6 = 3x + 2b \]\[ bx - 3x = 2b - 6 \]\[ (b - 3)x = 2(b - 3) \]Für \(b \neq 3\) durch \(b - 3\) teilen: \(x = 2\).<br>'
    r'Für \(b = 3\) steht da \(0 \cdot x = 0\). Das ist für jede Zahl wahr: \(\mathbb{L} = \mathbb{R}\).', "(wann('p*x/3+2', 'x+2*p/3', 'unendlich viele')[0], los('b*x/3+2', 'x+2*b/3', b=b)[0], None, anzahl('p*x/3+2', 'x+2*p/3', p=3) == 'unendlich viele')", bedingung='abs(b - 3) > 0.3', werte=dict(x='2')),
  t(r'\(b^2 x - 2b = 5bx - 10\)', r'\(b \neq 0\) und \(b \neq 5\): \(x = \frac{2}{b}\); \(b = 5\): jede Zahl ist Lösung; \(b = 0\): keine Lösung',
    r'Ordnen und auf beiden Seiten faktorisieren:\[ b^2 x - 5bx = 2b - 10 \]\[ b(b - 5)x = 2(b - 5) \]Links steht vor \(x\) der Faktor \(b(b - 5)\). Er ist null für \(b = 0\) und für \(b = 5\). In allen anderen Fällen darf man teilen:\[ x = \frac{2(b - 5)}{b(b - 5)} = \frac{2}{b} \]'
    r'Für \(b = 5\) steht da \(0 \cdot x = 0\), jede Zahl ist Lösung.<br>Für \(b = 0\) steht links null und rechts \(-10\), es gibt keine Lösung.',
    "(wann('p**2*x-2*p', '5*p*x-10', 'keine')[0], wann('p**2*x-2*p', '5*p*x-10', 'unendlich viele')[0], los('b**2*x-2*b', '5*b*x-10', b=b)[0], None, None, anzahl('p**2*x-2*p', '5*p*x-10', p=5) == 'unendlich viele', anzahl('p**2*x-2*p', '5*p*x-10', p=0) == 'keine')", bedingung='abs(b - 5) > 0.3', werte=dict(x='2/b')),
 ]),

 dict(id='k8', kompetenz='2.2-1', stufe='kern', titel='Keine Lösung oder alle Zahlen', rechner=False, lernen='p3', lang=True,
  auftrag=r'Bestimme die gesuchten Zahlen \(a\). Die Lösungsvariable ist \(x\).', teile=[
  t(r'Für welche Zahl \(a\) hat \(\displaystyle \frac{x}{2} - \frac{ax + 3}{4} = 1\) keine Lösung?', r'\(a = 2\)', r'Mit \(4\) multiplizieren und nach \(x\) ordnen:\[ 2x - (ax + 3) = 4 \]\[ 2x - ax = 7 \]\[ (2 - a)x = 7 \]Keine Lösung gibt es, wenn der Faktor vor \(x\) null ist und rechts nicht null steht. '
    r'Rechts steht \(7\), also genügt \(2 - a = 0\). Das gibt \(a = 2\).', "wann('x/2 - (p*x+3)/4', '1', 'keine')[0]", werte=dict(a=['1', '2'], x='7')),
  t(r'Für welche Zahl \(a\) hat \(a(ax - 2) = 49x + 14\) keine Lösung, für welche unendlich viele?', r'keine Lösung für \(a = 7\), unendlich viele für \(a = -7\)',
    r'Nach \(x\) ordnen und faktorisieren:\[ a^2 x - 49x = 2a + 14 \]\[ (a + 7)(a - 7)x = 2(a + 7) \]Der Faktor vor \(x\) ist null für \(a = 7\) und für \(a = -7\).<br>Für \(a = 7\) steht rechts \(28\), links null: keine Lösung.<br>Für \(a = -7\) steht auf beiden Seiten null: Jede Zahl ist Lösung.',
    "(wann('p*(p*x-2)', '49*x+14', 'keine')[0], wann('p*(p*x-2)', '49*x+14', 'unendlich viele')[0])", werte=dict(a=['7', '-7', '8'], x='2')),
 ]),

 dict(id='k9', kompetenz='2.2-1', stufe='kern', titel='Kleiner oder grösser', rechner=False, lernen='p4',
  auftrag='Löse die Ungleichung. Gib die Lösungsmenge als Intervall an.', teile=[
  t(r'\(4x - 9 \lt 7x + 3\)', r'\(\mathbb{L} = \left]-4; +\infty\right[\)', r'\[ -3x \lt 12 \]Durch \(-3\) teilen. Das Zeichen dreht sich um:\[ x \gt -4 \]\(-4\) selbst gehört nicht dazu, die Klammer zeigt nach aussen.', U('4*x - 9 < 7*x + 3')),
  t(r'\(\displaystyle \frac{x}{2} + 5 \geq \frac{2x + 1}{3}\)', r'\(\mathbb{L} = \left]-\infty; 28\right]\)', r'Mit \(6\) multiplizieren. Die Zahl ist positiv, das Zeichen bleibt:\[ 3x + 30 \geq 2(2x + 1) \]\[ 3x + 30 \geq 4x + 2 \]\[ 28 \geq x \]Von rechts gelesen: \(x \leq 28\). Beim Vertauschen der Seiten dreht sich das Zeichen mit.',
    U('3*x + 30 >= 4*x + 2')),
  t(r'\(2(1 - 3x) \leq 5 - (x + 8)\)', r'\(\mathbb{L} = \left[1; +\infty\right[\)', r'\[ 2 - 6x \leq -3 - x \]\[ -5x \leq -5 \]Durch \(-5\) teilen, das Zeichen dreht sich um:\[ x \geq 1 \]Probe mit \(2\): links \(2 \cdot (-5) = -10\), rechts \(5 - 10 = -5\), und \(-10 \leq -5\) stimmt.', U('2*(1 - 3*x) <= 5 - (x + 8)')),
 ]),

 dict(id='k10', kompetenz='2.2-1', stufe='kern', titel='Ganze Zahlen gesucht', rechner=False, lernen='p4', lang=True,
  auftrag=r'Bestimme die Lösungsmenge in \(\mathbb{R}\). Nenne dann die kleinste und die grösste ganze Zahl, die dazugehört, falls es sie gibt.', teile=[
  t(r'\(6 - 5x \gt 2x - 15\)', r'\(\mathbb{L} = \left]-\infty; 3\right[\), grösste ganze Zahl \(2\), eine kleinste gibt es nicht', r'\[ -7x \gt -21 \]\[ x \lt 3 \]Die Zahl \(3\) gehört nicht dazu, die nächste ganze Zahl darunter ist \(2\). Nach unten gibt es keine Grenze.',
    "(bereich(\"w('6-5*x > 2*x-15', x)\"), max(z for z in range(-50, 50) if w('6-5*x > 2*x-15', z)))"),
  t(r'\(\displaystyle 1 \lt \frac{x + 4}{3} \leq 5\)', r'\(\mathbb{L} = \left]-1; 11\right]\), kleinste ganze Zahl \(0\), grösste \(11\)', r'Alle drei Teile gleich umformen. Zuerst mit \(3\) multiplizieren:\[ 3 \lt x + 4 \leq 15 \]Dann \(4\) subtrahieren:\[ -1 \lt x \leq 11 \]\(-1\) gehört nicht dazu, \(11\) schon.',
    "(bereich(\"w('1 < (x+4)/3 <= 5', x)\"), min(z for z in range(-50, 50) if w('1 < (x+4)/3 <= 5', z)), max(z for z in range(-50, 50) if w('1 < (x+4)/3 <= 5', z)))"),
  t(r'\(x + 3(x - 2) \geq 4x + 1\)', r'\(\mathbb{L} = \{\,\}\), es gibt keine solche Zahl', r'Links steht \(4x - 6\). Auf beiden Seiten \(4x\) subtrahieren: Es bleibt die Behauptung, \(-6\) sei mindestens so gross wie \(1\). Das ist falsch, egal welche Zahl man einsetzt.',
    "(menge(), immer('not (x + 3*(x-2) >= 4*x + 1)'))"),
 ]),

 dict(id='k11', kompetenz='2.2-1', stufe='kern', titel='Unbekannte im Nenner', rechner=False, lernen='p8',
  auftrag=r'Bestimme zuerst die Definitionsmenge \(\mathbb{D}\), dann die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\displaystyle \frac{6}{x} = \frac{9}{x + 2}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-2; 0\}\), \(\mathbb{L} = \{4\}\)', r'Die Nenner sind null für \(0\) und für \(-2\). Mit \(x(x + 2)\) multiplizieren:\[ 6(x + 2) = 9x \]\[ 12 = 3x \]\[ x = 4 \]\(4\) liegt in \(\mathbb{D}\). Probe: \(\frac{6}{4} = 1.5\) und \(\frac{9}{6} = 1.5\)', L('6/x', '9/(x + 2)', '6/x + 9/(x+2)')),
  t(r'\(\displaystyle \frac{2x + 1}{x - 5} = 3\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{5\}\), \(\mathbb{L} = \{16\}\)', r'Mit \(x - 5\) multiplizieren. Rechts braucht es eine Klammer:\[ 2x + 1 = 3(x - 5) \]\[ 2x + 1 = 3x - 15 \]\[ x = 16 \]Probe: \(\frac{33}{11} = 3\)', L('(2*x + 1)/(x - 5)', '3', '1/(x - 5)')),
  t(r'\(\displaystyle \frac{4}{3x} - \frac{1}{x} = \frac{1}{6}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{0\}\), \(\mathbb{L} = \{2\}\)', r'Der Hauptnenner von \(3x\), \(x\) und \(6\) ist \(6x\):\[ 8 - 6 = x \]\[ x = 2 \]Probe: \(\frac{4}{6} - \frac{1}{2} = \frac{4}{6} - \frac{3}{6} = \frac{1}{6}\)', L('4/(3*x) - 1/x', '1/6', '1/x')),
  t(r'\(\displaystyle \frac{x}{x + 4} = 2 - \frac{4}{x + 4}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-4\}\), \(\mathbb{L} = \{\,\}\)', r'Mit \(x + 4\) multiplizieren, auch die \(2\):\[ x = 2(x + 4) - 4 \]\[ x = 2x + 4 \]\[ x = -4 \]\(-4\) liegt nicht in \(\mathbb{D}\), der Nenner wäre null. Diese Scheinlösung fällt weg, weitere Kandidaten gibt es nicht.',
    L('x/(x + 4)', '2 - 4/(x + 4)', '1/(x + 4)'), schein=[-4]),
 ]),

 dict(id='k12', kompetenz='2.2-1', stufe='kern', titel='Verwandte Nenner', rechner=False, lernen='p8',
  auftrag=r'Bestimme die Definitionsmenge \(\mathbb{D}\) und die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\displaystyle \frac{3}{2x - 8} + \frac{x}{4 - x} = 1\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{4\}\), \(\mathbb{L} = \left\{\frac{11}{4}\right\}\)', r'Die Nenner sind \(2(x - 4)\) und \(-(x - 4)\). Das Minus kommt vor den Bruch, der Hauptnenner ist \(2(x - 4)\):\[ \frac{3}{2(x - 4)} - \frac{x}{x - 4} = 1 \]\[ 3 - 2x = 2(x - 4) \]\[ 11 = 4x \]\[ x = \frac{11}{4} \]',
    L('3/(2*x - 8) + x/(4 - x)', '1', '1/(x - 4)')),
  t(r'\(\displaystyle \frac{x + 1}{x^2 - 2x} - \frac{1}{x - 2} = \frac{1}{5x}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{0; 2\}\), \(\mathbb{L} = \{7\}\)', r'Der erste Nenner ist \(x(x - 2)\), der Hauptnenner \(5x(x - 2)\):\[ 5(x + 1) - 5x = x - 2 \]\[ 5 = x - 2 \]\[ x = 7 \]Probe: \(\frac{8}{35} - \frac{1}{5} = \frac{8}{35} - \frac{7}{35} = \frac{1}{35}\)',
    L('(x + 1)/(x**2 - 2*x) - 1/(x - 2)', '1/(5*x)', '1/x + 1/(x - 2)')),
  t(r'\(\displaystyle \frac{5}{x - 3} - \frac{2}{x + 3} = \frac{30}{x^2 - 9}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-3; 3\}\), \(\mathbb{L} = \{\,\}\)', r'Der dritte Nenner ist \((x - 3)(x + 3)\), das ist auch der Hauptnenner:\[ 5(x + 3) - 2(x - 3) = 30 \]\[ 3x + 21 = 30 \]\[ x = 3 \]\(3\) liegt nicht in \(\mathbb{D}\). Die Scheinlösung fällt weg, es bleibt nichts übrig.',
    L('5/(x - 3) - 2/(x + 3)', '30/(x**2 - 9)', '1/(x**2 - 9)'), schein=[3]),
  t(r'\(\displaystyle \frac{x}{x - 6} = 1 + \frac{6}{x - 6}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{6\}\), \(\mathbb{L} = \mathbb{R} \setminus \{6\}\)', r'Mit \(x - 6\) multiplizieren:\[ x = x - 6 + 6 \]\[ x = x \]Das stimmt für jede Zahl, die man einsetzen darf. Die Lösungsmenge ist darum gleich \(\mathbb{D}\) und nicht \(\mathbb{R}\).',
    """(bereich("d('1/(x-6)', x)"), bereich("w('d(x) and abs(x/(x-6) - 1 - 6/(x-6)) < 1e-9', x, d=lambda x: x != 6)"))"""),
 ]),

 dict(id='k13', kompetenz='2.2-1', stufe='kern', titel='Zahlen gesucht', rechner=False, lernen='p11', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie. Beantworte dann die Frage.', terme=False, teile=[
  t(r'Eine Mutter ist \(26\) Jahre älter als ihre Tochter. In \(5\) Jahren ist sie dreimal so alt wie die Tochter. Wie alt sind die beiden heute?', r'Tochter \(8\) Jahre, Mutter \(34\) Jahre', r'Heute ist die Tochter \(x\) Jahre alt, die Mutter \(x + 26\). In \(5\) Jahren sind beide \(5\) Jahre älter:\[ x + 26 + 5 = 3(x + 5) \]\[ x + 31 = 3x + 15 \]\[ x = 8 \]Probe: In \(5\) Jahren sind sie \(13\) und \(39\), und \(3 \cdot 13 = 39\).',
    "next((z, z + 26) for z in range(100) if z + 26 + 5 == 3*(z + 5))", werte=dict(x='8')),
  t(r'Eine natürliche Zahl endet mit der Ziffer \(7\). Streicht man diese Ziffer, so wird die Zahl um \(241\) kleiner. Wie heisst die Zahl?', r'\(267\)', r'\(x\) ist die Zahl, die nach dem Streichen übrig bleibt. Die ganze Zahl ist dann \(10x + 7\):\[ 10x + 7 - x = 241 \]\[ 9x = 234 \]\[ x = 26 \]Die Zahl heisst \(267\). Probe: \(267 - 26 = 241\)',
    "next(z for z in range(7, 9999, 10) if z - z//10 == 241)", werte=dict(x='26')),
 ]),

 dict(id='k14', kompetenz='2.2-1', stufe='kern', titel='Unterwegs', rechner=False, lernen='p13', lang=True,
  auftrag=r'Die Orte \(A\) und \(B\) liegen an derselben Strasse, \(75\text{ km}\) auseinander. Um 9:00 Uhr fährt Nora mit dem E-Bike in \(A\) los, mit \(24\text{ km/h}\) Richtung \(B\). Um 9:30 Uhr fährt Beat mit dem Velo in \(B\) los, mit \(18\text{ km/h}\) Richtung \(A\).', terme=False, teile=[
  t(r'Wann begegnen sie sich, und wie weit von \(A\) entfernt?', r'Nach \(2\) Stunden, um 11:00 Uhr, \(48\text{ km}\) von \(A\)', r'\(t\) ist die Fahrzeit von Nora in Stunden. Beat fährt eine halbe Stunde weniger. Zusammen legen sie die ganze Strecke zurück:\[ 24t + 18(t - 0.5) = 75 \]\[ 42t - 9 = 75 \]\[ 42t = 84 \]\[ t = 2 \]'
    r'Zwei Stunden nach 9:00 Uhr ist 11:00 Uhr. Nora ist dann \(24 \cdot 2 = 48\) Kilometer gefahren. Probe: Beat fährt \(1.5\) Stunden, das sind \(18 \cdot 1.5 = 27\) Kilometer, und \(48 + 27 = 75\).', "(los('24*x + 18*(x-0.5)', '75')[0], 24*los('24*x + 18*(x-0.5)', '75')[0])", werte=dict(t='2')),
  t(r'Wann sind sie zum ersten Mal nur noch \(21\text{ km}\) voneinander entfernt?', r'Nach \(1.5\) Stunden, um 10:30 Uhr', r'Vor der Begegnung fehlen noch \(21\) Kilometer. Zusammen haben sie also \(75 - 21 = 54\) Kilometer zurückgelegt:\[ 24t + 18(t - 0.5) = 54 \]\[ 42t = 63 \]\[ t = 1.5 \]Das ist um 10:30 Uhr.',
    "los('75 - 24*x - 18*(x-0.5)', '21')[0]", werte=dict(t='1.5')),
  t(r'Um 10:15 Uhr startet in \(A\) eine Rollerfahrerin, mit \(60\text{ km/h}\) Richtung \(B\). Wann und wo überholt sie Nora?', r'Um 11:05 Uhr, \(50\text{ km}\) von \(A\)', r'Beim Überholen sind beide gleich weit von \(A\) entfernt. Der Roller ist \(1.25\) Stunden weniger lang unterwegs:\[ 24t = 60(t - 1.25) \]\[ 75 = 36t \]\[ t = \frac{75}{36} = \frac{25}{12} \]'
    r'Das sind \(2\) Stunden und \(5\) Minuten nach 9:00 Uhr, also 11:05 Uhr. Der Ort liegt \(24 \cdot \frac{25}{12} = 50\) Kilometer von \(A\) entfernt.', "(24*los('24*x', '60*(x-1.25)')[0], None, gleich(los('24*x', '60*(x-1.25)')[0]*60, 125))", werte=dict(t='25/12')),
  t(r'Eine andere Situation: Zwei Läuferinnen starten gleichzeitig auf einer Rundbahn von \(400\text{ m}\) Länge in die gleiche Richtung, die eine mit \(5\text{ m/s}\), die andere mit \(4.2\text{ m/s}\). Nach welcher Zeit wird die langsamere zum ersten Mal überrundet?', r'Nach \(500\) Sekunden, also \(8\) Minuten und \(20\) Sekunden',
    r'Beim Überrunden ist die schnellere Läuferin genau eine Runde mehr gelaufen. Mit der Zeit \(t\) in Sekunden:\[ 5t = 4.2t + 400 \]\[ 0.8t = 400 \]\[ t = 500 \]\(500\) Sekunden sind \(8 \cdot 60 + 20\) Sekunden, also \(8\) Minuten und \(20\) Sekunden.', "(los('5*x', '4.2*x + 400', 0, 900, fein=2)[0], 500//60, 500 % 60)", werte=dict(t='500')),
 ]),

 dict(id='k15', kompetenz='2.2-1', stufe='kern', titel='Mischen und verdünnen', rechner=False, lernen='p12', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie.', terme=False, teile=[
  t(r'Zu \(12\) kg Nüssen, das Kilogramm zu CHF \(18\), kommen Rosinen, das Kilogramm zu CHF \(8\). Ein Kilogramm der Mischung soll CHF \(14\) kosten. Wie viele Kilogramm Rosinen braucht es?', r'\(8\) kg', r'\(x\) ist die Masse der Rosinen in Kilogramm. Der Wert der Zutaten ist gleich dem Wert der Mischung, und die Mischung wiegt \(12 + x\) Kilogramm:\[ 12 \cdot 18 + 8x = 14(12 + x) \]\[ 216 + 8x = 168 + 14x \]\[ 48 = 6x \]\[ x = 8 \]'
    r'Probe: \(216 + 64 = 280\) und \(14 \cdot 20 = 280\)', "los('(12*18 + 8*x)/(12 + x)', '14', 0, 100)[0]", werte=dict(x='8')),
  t(r'\(1.5\) Liter Essig mit \(10\,\%\) Säure sollen mit Wasser auf \(4\,\%\) Säure verdünnt werden. Wie viele Liter Wasser braucht es?', r'\(2.25\) Liter', r'\(x\) ist die Wassermenge in Litern. Die Menge der Säure bleibt gleich, sie verteilt sich auf \(1.5 + x\) Liter:\[ 0.1 \cdot 1.5 = 0.04(1.5 + x) \]\[ 0.15 = 0.06 + 0.04x \]\[ 0.09 = 0.04x \]\[ x = 2.25 \]Probe: \(0.04 \cdot 3.75 = 0.15\)',
    "los('0.1*1.5/(1.5 + x)', '0.04', 0, 100)[0]", werte=dict(x='2.25')),
 ]),

 # ══ 2.2-2 Quadratische Gleichungen: Kern (21 Aufgaben, 69 Teile) ══════════════════════════════════════
 dict(id='k16', kompetenz='2.2-2', stufe='kern', titel='Stimmt das?', rechner=False, lernen='p5',
  auftrag=r'Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel. In b) und d) ist \(ax^2 + bx + c = 0\) mit \(a \neq 0\).', teile=[
  t(r'\(x^2 = 7x\) und \(x = 7\) haben dieselbe Lösungsmenge.', 'Falsch', r'Auch \(0\) erfüllt die erste Gleichung, denn \(0^2 = 7 \cdot 0\). Beim Teilen durch \(x\) geht diese Lösung verloren. Richtig ist ausklammern: \(x(x - 7) = 0\), also \(\mathbb{L} = \{0; 7\}\).',
    "los('x**2', '7*x') == los('x', '7')", werte=dict(x=['0', '7'])),
  t(r'Ist \(c = 0\), so ist \(0\) eine Lösung der Gleichung.', 'Richtig', r'Einsetzen von \(0\) in \(ax^2 + bx\) gibt \(a \cdot 0^2 + b \cdot 0 = 0\). Man sieht es auch nach dem Ausklammern: \(x(ax + b) = 0\).', 'gleich(a*0**2 + b*0, 0)', werte=dict(x='0', c='0')),
  t(r'Eine quadratische Gleichung ohne lineares Glied hat immer zwei Lösungen.', 'Falsch', r'Gegenbeispiel: Setzt man \(x^2 + 9\) gleich null, so gibt es keine Lösung. Ein Quadrat ist nie negativ, darum gilt für jede Zahl \(x^2 + 9 \geq 9\).', "anzahl('x**2 + 9') == 'zwei'"),
  t(r'Haben \(a\) und \(c\) verschiedene Vorzeichen, so hat die Gleichung zwei Lösungen.', 'Richtig', r'Dann ist \(a \cdot c\) negativ, also \(-4ac\) positiv. Weil \(b^2\) nie negativ ist, ist die Diskriminante \(D = b^2 - 4ac\) positiv.', "b**2 - 4*a*(-c) > 0 and b**2 - 4*(-a)*c > 0", werte=dict(D='b**2-4*a*c')),
 ]),

 dict(id='k17', kompetenz='2.2-2', stufe='kern', titel='Kurze Gleichungen', rechner=False, lernen='p5',
  auftrag='Bestimme die Lösungsmenge. Gib Wurzeln exakt an.', teile=[
  t(r'\(4x^2 - 25 = 0\)', r'\(\mathbb{L} = \left\{-\frac{5}{2}; \frac{5}{2}\right\}\)', r'\[ x^2 = \frac{25}{4} \]\[ x = \pm\frac{5}{2} \]Auch die negative Zahl ist eine Lösung, denn ihr Quadrat ist gleich gross.', L('4*x**2 - 25')),
  t(r'\(6x^2 = 15x\)', r'\(\mathbb{L} = \left\{0; \frac{5}{2}\right\}\)', r'Nicht durch \(x\) teilen, sondern auf null bringen und ausklammern:\[ 6x^2 - 15x = 0 \]\[ 3x(2x - 5) = 0 \]Ein Produkt ist null, wenn ein Faktor null ist: \(x = 0\) oder \(2x - 5 = 0\).', L('6*x**2', '15*x')),
  t(r'\(4(x - 1)^2 = 36\)', r'\(\mathbb{L} = \{-2; 4\}\)', r'Durch \(4\) teilen, dann die Wurzel ziehen. Ausmultiplizieren ist nicht nötig:\[ (x - 1)^2 = 9 \]\[ x - 1 = \pm 3 \]\[ x = 1 \pm 3 \]', L('4*(x - 1)**2', '36')),
  t(r'\(\displaystyle 6 - \frac{x^2}{3} = 2\)', r'\(\mathbb{L} = \{-2\sqrt{3}; 2\sqrt{3}\}\)', r'\[ \frac{x^2}{3} = 4 \]\[ x^2 = 12 \]\[ x = \pm\sqrt{12} = \pm 2\sqrt{3} \]', L('6 - x**2/3', '2')),
 ]),

 dict(id='k18', kompetenz='2.2-2', stufe='kern', titel='Ganze Zahlen als Lösungen', rechner=False, lernen='p6',
  auftrag='Bestimme die Lösungsmenge ohne Lösungsformel.', teile=[
  t(r'\(x^2 - 11x + 24 = 0\)', r'\(\mathbb{L} = \{3; 8\}\)', r'Gesucht sind zwei Zahlen mit dem Produkt \(24\) und der Summe \(-11\): \(-3\) und \(-8\).\[ (x - 3)(x - 8) = 0 \]', L('x**2 - 11*x + 24')),
  t(r'\(x^2 + 5x = 36\)', r'\(\mathbb{L} = \{-9; 4\}\)', r'Zuerst auf null bringen:\[ x^2 + 5x - 36 = 0 \]Zwei Zahlen mit dem Produkt \(-36\) und der Summe \(5\): \(9\) und \(-4\).\[ (x + 9)(x - 4) = 0 \]', L('x**2 + 5*x', '36')),
 ]),

 dict(id='k19', kompetenz='2.2-2', stufe='kern', titel='Zu einem Quadrat ergänzen', rechner=False, lernen='p5',
  auftrag=r'Ergänze in a) die Lücke. Löse b) und c) mit derselben Idee, ohne Lösungsformel. Gib die Lösungen exakt an.', teile=[
  t(r'\(x^2 - 12x + \square = (x - 6)^2\)', r'\(36\)', r'Die Hälfte von \(12\) ist \(6\), und \(6^2 = 36\). Kontrolle: \((x - 6)^2 = x^2 - 12x + 36\)', '(0 - 6)**2', terme=False),
  t(r'\(x^2 - 6x + 2 = 0\)', r'\(\mathbb{L} = \{3 - \sqrt{7}; 3 + \sqrt{7}\}\)', r'Die Zahl auf die andere Seite bringen. Die Hälfte von \(6\) ist \(3\), also auf beiden Seiten \(3^2 = 9\) addieren:\[ x^2 - 6x = -2 \]\[ x^2 - 6x + 9 = 7 \]\[ (x - 3)^2 = 7 \]\[ x - 3 = \pm\sqrt{7} \]\[ x = 3 \pm \sqrt{7} \]', L('x**2 - 6*x + 2')),
  t(r'\(x^2 + 5x + 2 = 0\)', r'\(\mathbb{L} = \left\{\frac{-5 - \sqrt{17}}{2}; \frac{-5 + \sqrt{17}}{2}\right\}\)', r'Die Hälfte von \(5\) ist \(\frac{5}{2}\), das Quadrat davon \(\frac{25}{4}\):\[ x^2 + 5x + \frac{25}{4} = -2 + \frac{25}{4} \]\[ \left(x + \frac{5}{2}\right)^2 = \frac{17}{4} \]\[ x + \frac{5}{2} = \pm\frac{\sqrt{17}}{2} \]\[ x = \frac{-5 \pm \sqrt{17}}{2} \]', L('x**2 + 5*x + 2')),
 ]),

 dict(id='k20', kompetenz='2.2-2', stufe='kern', titel='Keine Zerlegung in Sicht', rechner=False, lernen='p5',
  auftrag='Bestimme die Lösungsmenge. Gib die Lösungen exakt und vereinfacht an.', teile=[
  t(r'\(6x^2 + 7x = 3\)', r'\(\mathbb{L} = \left\{-\frac{3}{2}; \frac{1}{3}\right\}\)', r'In die Grundform bringen: \(6x^2 + 7x - 3 = 0\) mit \(a = 6\), \(b = 7\), \(c = -3\).\[ D = 7^2 - 4 \cdot 6 \cdot (-3) = 49 + 72 = 121 \]\[ x = \frac{-7 \pm 11}{12} \]Das gibt \(\frac{4}{12} = \frac{1}{3}\) und \(\frac{-18}{12} = -\frac{3}{2}\).', L('6*x**2 + 7*x', '3'),
    werte=dict(D='121')),
  t(r'\(5x^2 + 2 = 4x\)', r'\(\mathbb{L} = \{\,\}\)', r'Grundform: \(5x^2 - 4x + 2 = 0\).\[ D = (-4)^2 - 4 \cdot 5 \cdot 2 = 16 - 40 = -24 \]Die Diskriminante ist negativ, es gibt keine reelle Lösung.', L('5*x**2 + 2', '4*x'), werte=dict(D='-24')),
  t(r'\(3x^2 = 6x + 2\)', r'\(\mathbb{L} = \left\{1 - \frac{\sqrt{15}}{3}; 1 + \frac{\sqrt{15}}{3}\right\}\)', r'Grundform: \(3x^2 - 6x - 2 = 0\).\[ D = (-6)^2 - 4 \cdot 3 \cdot (-2) = 36 + 24 = 60 \]\[ x = \frac{6 \pm \sqrt{60}}{6} \]Mit \(\sqrt{60} = \sqrt{4 \cdot 15} = 2\sqrt{15}\):\[ x = \frac{6 \pm 2\sqrt{15}}{6} = 1 \pm \frac{\sqrt{15}}{3} \]', L('3*x**2', '6*x + 2'),
    werte=dict(D='60')),
  t(r'\(x^2 + 2\sqrt{5}\,x - 4 = 0\)', r'\(\mathbb{L} = \{-\sqrt{5} - 3; -\sqrt{5} + 3\}\)', r'Hier ist \(b = 2\sqrt{5}\), also \(b^2 = 4 \cdot 5 = 20\).\[ D = 20 - 4 \cdot 1 \cdot (-4) = 36 \]\[ x = \frac{-2\sqrt{5} \pm 6}{2} = -\sqrt{5} \pm 3 \]', L('x**2 + 2*sqrt(5)*x - 4'), werte=dict(D='36', b='2*sqrt(5)')),
 ]),

 dict(id='k21', kompetenz='2.2-2', stufe='kern', titel='Selbst entscheiden', rechner=False, lernen='p5',
  auftrag='Bestimme die Lösungsmenge. Gib Wurzeln exakt an.', teile=[
  t(r'\((2x - 3)^2 = (x + 1)(x - 7) + 13\)', r'\(\mathbb{L} = \{1\}\)', r'Beide Seiten ausmultiplizieren und auf null bringen:\[ 4x^2 - 12x + 9 = x^2 - 6x + 6 \]\[ 3x^2 - 6x + 3 = 0 \]\[ x^2 - 2x + 1 = 0 \]\[ (x - 1)^2 = 0 \]Es gibt nur eine Lösung.', L('(2*x - 3)**2', '(x + 1)*(x - 7) + 13')),
  t(r'\(\displaystyle \frac{x^2 - 4}{3} - \frac{x}{2} = \frac{x + 4}{6}\)', r'\(\mathbb{L} = \{1 - \sqrt{7}; 1 + \sqrt{7}\}\)', r'Mit \(6\) multiplizieren:\[ 2(x^2 - 4) - 3x = x + 4 \]\[ 2x^2 - 4x - 12 = 0 \]\[ x^2 - 2x - 6 = 0 \]\[ x = \frac{2 \pm \sqrt{4 + 24}}{2} \]Mit \(\sqrt{28} = 2\sqrt{7}\):\[ x = 1 \pm \sqrt{7} \]', L('(x**2 - 4)/3 - x/2', '(x + 4)/6')),
  t(r'\(\displaystyle (x^2 - 3x)\left(\frac{5}{x} + 1\right) = 0\)', r'\(\mathbb{L} = \{-5; 3\}\)', r'Ein Produkt ist null, wenn ein Faktor null ist.<br>Erster Faktor: \(x(x - 3) = 0\) gibt \(0\) und \(3\). Die \(0\) fällt weg, denn im zweiten Faktor steht \(x\) im Nenner.<br>Zweiter Faktor: \(\frac{5}{x} = -1\), also \(x = -5\).', L('(x**2 - 3*x)*(5/x + 1)'), schein=[0]),
  t(r'\(x^3 + 12x = 8x^2\)', r'\(\mathbb{L} = \{0; 2; 6\}\)', r'Auf null bringen und \(x\) ausklammern. Übrig bleibt ein quadratischer Faktor:\[ x^3 - 8x^2 + 12x = 0 \]\[ x(x^2 - 8x + 12) = 0 \]\[ x(x - 2)(x - 6) = 0 \]', L('x**3 + 12*x', '8*x**2')),
 ]),

 dict(id='k22', kompetenz='2.2-2', stufe='kern', titel='Zuordnen: zwei, eine oder keine?', rechner=False, lernen='p7',
  auftrag='Wie viele reelle Lösungen hat die Gleichung? Ausrechnen musst du sie nicht. Eine Antwort darf mehrmals vorkommen.', auswahl=['zwei', 'eine', r'keine, \(\mathbb{L} = \{\,\}\)'], teile=[
  t(r'\(2x^2 - 5x + 4 = 0\)', r'keine, \(\mathbb{L} = \{\,\}\)', r'\[ D = (-5)^2 - 4 \cdot 2 \cdot 4 \]\[ D = 25 - 32 = -7 \]Die Diskriminante ist negativ.', "(menge(*los('2*x**2 - 5*x + 4')), anzahl('2*x**2 - 5*x + 4') == 'keine')", werte=dict(D='-7')),
  t(r'\(9x^2 + 12x + 4 = 0\)', 'eine', r'\[ D = 12^2 - 4 \cdot 9 \cdot 4 \]\[ D = 144 - 144 = 0 \]Links steht das Quadrat \((3x + 2)^2\).', "anzahl('9*x**2 + 12*x + 4')", werte=dict(D='0', x='-2/3'), terme=False),
  t(r'\(-x^2 + 3x + 1 = 0\)', 'zwei', r'\[ D = 3^2 - 4 \cdot (-1) \cdot 1 \]\[ D = 9 + 4 = 13 \]Die Diskriminante ist positiv.', "anzahl('-x**2 + 3*x + 1')", werte=dict(D='13', x='(3+sqrt(13))/2'), terme=False),
 ]),

 dict(id='k23', kompetenz='2.2-2', stufe='kern', titel='Von der Lösung zur Gleichung', rechner=False, lernen='p6', lang=True,
  auftrag=r'Bestimme die gesuchten Zahlen. In c) und d) soll die Gleichung in der Grundform stehen, mit möglichst kleinen ganzen Zahlen und einer positiven Zahl vor \(x^2\).', teile=[
  t(r'\(x^2 + px - 24 = 0\) hat die Lösung \(3\). Bestimme \(p\) und die zweite Lösung.', r'\(p = 5\), zweite Lösung \(-8\)', r'\(3\) einsetzen:\[ 9 + 3p - 24 = 0 \]\[ 3p = 15 \]\[ p = 5 \]Das Produkt der Lösungen ist \(-24\) (Satz von Vieta). Die zweite Lösung ist also \(\frac{-24}{3} = -8\). Kontrolle mit der Summe: \(3 + (-8) = -5\), das ist \(-p\).',
    "(next(z for z in range(-30, 30) if 3**2 + z*3 - 24 == 0), los('x**2 + 5*x - 24')[0], len(los('x**2 + 5*x - 24')) == 2)", werte=dict(x='3')),
  t(r'\(4x^2 - 9x + c = 0\) hat die Lösung \(2\). Bestimme \(c\) und die zweite Lösung.', r'\(c = 2\), zweite Lösung \(\frac{1}{4}\)', r'\(2\) einsetzen:\[ 16 - 18 + c = 0 \]\[ c = 2 \]Vor \(x^2\) steht \(4\). Darum ist das Produkt der Lösungen \(\frac{c}{4} = \frac{1}{2}\), und die zweite Lösung ist \(\frac{1}{2} : 2 = \frac{1}{4}\).',
    "(next(z for z in range(-30, 30) if 4*2**2 - 9*2 + z == 0), los('4*x**2 - 9*x + 2')[0], len(los('4*x**2 - 9*x + 2')) == 2)", werte=dict(x='2')),
  t(r'Die Gleichung hat die Lösungen \(-3\) und \(\frac{1}{2}\). Wie lautet sie?', r'\(2x^2 + 5x - 3 = 0\)', r'Als Produkt schreiben. Für \(\frac{1}{2}\) passt der Faktor \(2x - 1\), dann gibt es keine Brüche:\[ (x + 3)(2x - 1) = 0 \]\[ 2x^2 - x + 6x - 3 = 0 \]\[ 2x^2 + 5x - 3 = 0 \]', 'aus_loesungen(-3, 1/2)', werte=dict(x=['-3', '1/2'])),
  t(r'Die Gleichung hat die Lösungen \(3 + \sqrt{2}\) und \(3 - \sqrt{2}\). Wie lautet sie?', r'\(x^2 - 6x + 7 = 0\)', r'Mit dem Satz von Vieta braucht es nur die Summe und das Produkt. Summe: \(3 + \sqrt{2} + 3 - \sqrt{2} = 6\). Das Produkt ist nach der dritten binomischen Formel \(3^2 - 2 = 7\). Vor \(x\) steht die Summe mit umgekehrtem Vorzeichen.',
    'aus_loesungen(3 + sqrt(2), 3 - sqrt(2))', werte=dict(x=['3+sqrt(2)', '3-sqrt(2)']), terme=False),
 ]),

 dict(id='k24', kompetenz='2.2-2', stufe='kern', titel='Anzahl vorgeschrieben', rechner=False, lernen='p7', lang=True, bereich=(-9, 9),
  auftrag='Für welche Werte des Parameters stimmt die Aussage?', teile=[
  t(r'\(5x^2 - 6x + r = 0\) hat genau eine Lösung.', r'\(r = \frac{9}{5}\)', r'Genau eine Lösung gibt es, wenn die Diskriminante null ist.\[ D = (-6)^2 - 4 \cdot 5 \cdot r = 36 - 20r \]\[ 36 - 20r = 0 \]\[ r = \frac{36}{20} = \frac{9}{5} \]', "wann('5*x**2 - 6*x + p', '0', 'eine')[0]", werte=dict(r='9/5', D='0', x='3/5')),
  t(r'\(2(x - 3)^2 = 8 - u\) hat zwei Lösungen.', r'\(u \lt 8\)', r'Ausmultiplizieren ist nicht nötig: Ein Quadrat kann jeden Wert ab null annehmen. Ist die rechte Seite positiv, so gibt es zwei Lösungen.\[ 8 - u \gt 0 \]\[ u \lt 8 \]Für \(u = 8\) gibt es genau eine Lösung, für \(u \gt 8\) keine.',
    "(bereich('u < 8', 'u'), max(wann('2*(x-3)**2', '8-p', 'zwei')) < 8, wann('2*(x-3)**2', '8-p', 'eine') == [8])", bedingung='u < 7.8', werte=dict(x='3+sqrt((8-u)/2)', u=['u', '8', '9'])),
  t(r'\(3x^2 + 8x - 2s = 0\) hat keine Lösung.', r'\(s \lt -\frac{8}{3}\)', r'Keine Lösung gibt es, wenn die Diskriminante negativ ist. Hier ist \(c = -2s\):\[ D = 8^2 - 4 \cdot 3 \cdot (-2s) = 64 + 24s \]\[ 64 + 24s \lt 0 \]\[ 24s \lt -64 \]\[ s \lt -\frac{8}{3} \]',
    "(bereich('s < -8/3', 's'), max(wann('3*x**2 + 8*x - 2*p', '0', 'keine')) < -8/3, gleich(wann('3*x**2 + 8*x - 2*p', '0', 'eine')[0], -8/3))", bedingung='s > -2.6', werte=dict(c='-2*s', D='64+24*s', x='(-8+sqrt(64+24*s))/6', s=['s', '-3'])),
  t(r'\(x^2 + kx + k + 3 = 0\) hat genau eine Lösung.', r'\(k = -2\) oder \(k = 6\)', r'Das konstante Glied ist \(k + 3\):\[ D = k^2 - 4(k + 3) = k^2 - 4k - 12 \]\(D = 0\) ist selbst eine quadratische Gleichung für \(k\):\[ (k + 2)(k - 6) = 0 \]Kontrolle: \(k = -2\) gibt \(x^2 - 2x + 1 = (x - 1)^2\), und \(k = 6\) gibt \(x^2 + 6x + 9 = (x + 3)^2\).',
    "tuple(wann('x**2 + p*x + p + 3', '0', 'eine'))", werte=dict(D='0', x=['1', '-3'])),
 ]),

 dict(id='k25', kompetenz='2.2-2', stufe='kern', titel='Der Parameter vor dem Quadrat', rechner=False, lernen='p7', lang=True,
  auftrag=r'Gegeben ist die Gleichung \((k + 1)x^2 + 8x + 2 = 0\) mit \(k \in \mathbb{R}\).', teile=[
  t(r'Für welches \(k\) ist die Gleichung linear? Wie heisst dann die Lösungsmenge?', r'\(k = -1\), \(\mathbb{L} = \left\{-\frac{1}{4}\right\}\)', r'Das quadratische Glied fällt weg, wenn \(k + 1 = 0\) ist, also für \(k = -1\). Es bleibt:\[ 8x + 2 = 0 \]\[ x = -\frac{1}{4} \]',
    "(next(z for z in range(-20, 20) if koeff('(p+1)*x**2+8*x+2', p=z)[0] == 0), menge(*los('(p+1)*x**2+8*x+2', p=-1)))", terme=False),
  t(r'Für welche \(k\) hat sie genau eine Lösung?', r'\(k = -1\) oder \(k = 7\)', r'Der erste Fall ist \(k = -1\), dort ist die Gleichung linear.<br>Für \(k \neq -1\) entscheidet die Diskriminante:\[ D = 8^2 - 4(k + 1) \cdot 2 \]\[ D = 56 - 8k \]\(D = 0\) gibt \(k = 7\). Dann steht \(8x^2 + 8x + 2 = 0\) da, also \(2(2x + 1)^2 = 0\) mit der einzigen Lösung \(-\frac{1}{2}\).',
    "tuple(sorted(wann('(p+1)*x**2+8*x+2', '0', 'eine') + wann('(p+1)*x**2+8*x+2', '0', 'genau eine')))", werte=dict(D=['0', '64'], x=['-1/2', '-1/4'])),
  t(r'Für welche \(k\) hat sie keine Lösung?', r'\(k \gt 7\)', r'Die Diskriminante muss negativ sein:\[ 56 - 8k \lt 0 \]\[ 56 \lt 8k \]\[ k \gt 7 \]', "(bereich('k > 7', 'k'), min(wann('(p+1)*x**2+8*x+2', '0', 'keine')) > 7, 7 not in wann('(p+1)*x**2+8*x+2', '0', 'keine'), len(wann('(p+1)*x**2+8*x+2', '0', 'keine')) > 60)",
    bedingung='k > 7.1'),
  t(r'Für alle übrigen \(k\) hat sie zwei Lösungen. Gib sie in Abhängigkeit von \(k\) an.', r'\(x = \frac{-4 \pm \sqrt{14 - 2k}}{k + 1}\) für \(k \lt 7\) und \(k \neq -1\)', r'Lösungsformel mit \(a = k + 1\), \(b = 8\), \(c = 2\):\[ x = \frac{-8 \pm \sqrt{56 - 8k}}{2(k + 1)} \]Unter der Wurzel \(4\) ausklammern: \(\sqrt{4(14 - 2k)} = 2\sqrt{14 - 2k}\). Dann mit \(2\) kürzen:\[ x = \frac{-4 \pm \sqrt{14 - 2k}}{k + 1} \]',
    "all(len(los('(k+1)*x**2+8*x+2', k=z)) == 2 for z in (-5, -2, 0, 3, 6.5))", bedingung='k < 6.8', werte=dict(x=["los('(k+1)*x**2+8*x+2', k=k, von=-200, bis=200)[0]", "los('(k+1)*x**2+8*x+2', k=k, von=-200, bis=200)[1]"], a='k+1')),
 ]),

 dict(id='k26', kompetenz='2.2-2', stufe='kern', titel='Drei Aussagen, eine Gleichung', rechner=False, lernen='p7',
  auftrag=r'Gegeben ist die Gleichung \(3x^2 - 6x + c = 0\) mit \(c \in \mathbb{R}\). Welche Aussagen sind richtig, welche falsch?', teile=[
  t(r'Für \(c = 3\) hat sie genau eine Lösung.', 'Richtig', r'\[ D = (-6)^2 - 4 \cdot 3 \cdot 3 \]\[ D = 36 - 36 = 0 \]Die Lösung ist \(1\), denn \(3x^2 - 6x + 3 = 3(x - 1)^2\).', "anzahl('3*x**2 - 6*x + 3') == 'eine'", werte=dict(D='0', c='3')),
  t(r'Für \(c = -9\) ist \(\mathbb{L} = \{-1; 3\}\).', 'Richtig', r'Durch \(3\) teilen: \(x^2 - 2x - 3 = 0\). Zerlegt heisst das \((x + 1)(x - 3) = 0\).', "los('3*x**2 - 6*x - 9') == (-1, 3)", werte=dict(x=['-1', '3'], c='-9')),
  t(r'Es gibt nur eine einzige Zahl \(c\), für die sie keine Lösung hat.', 'Falsch', r'\(D = 36 - 12c\) ist negativ für jede Zahl \(c \gt 3\). Es gibt also unendlich viele solche Zahlen, zum Beispiel \(4\) und \(10\).', "len(wann('3*x**2 - 6*x + p', '0', 'keine')) == 1", werte=dict(D='36-12*c'), bedingung='c > 3.1'),
 ]),

 dict(id='k27', kompetenz='2.2-2', stufe='kern', titel='Lösungen mit Buchstaben', rechner=False, lernen='p7',
  auftrag=r'Löse nach \(x\) auf. Die Buchstaben \(a\), \(m\) und \(t\) stehen für gegebene Zahlen, \(t \neq 0\).', teile=[
  t(r'\(x^2 - 5ax + 6a^2 = 0\)', r'\(\mathbb{L} = \{2a; 3a\}\)', r'Zwei Terme mit dem Produkt \(6a^2\) und der Summe \(-5a\): \(-2a\) und \(-3a\).\[ (x - 2a)(x - 3a) = 0 \]Für \(a = 0\) ist \(0\) die einzige Lösung.', L('x**2 - 5*a*x + 6*a**2', a='a'), werte=dict(x=['2*a', '3*a'])),
  t(r'\(x^2 - 4x = m^2 - 4\)', r'\(\mathbb{L} = \{2 - m; 2 + m\}\)', r'\(4\) auf die linke Seite bringen, dann steht dort ein Quadrat:\[ x^2 - 4x + 4 = m^2 \]\[ (x - 2)^2 = m^2 \]\[ x - 2 = \pm m \]\[ x = 2 \pm m \]Für \(m = 0\) ist \(2\) die einzige Lösung.', L('x**2 - 4*x', 'm**2 - 4', m='m'), werte=dict(x=['2-m', '2+m'])),
  t(r'\(tx^2 - (t + 3)x + 3 = 0\)', r'\(\mathbb{L} = \left\{1; \frac{3}{t}\right\}\)', r'Lösungsformel mit \(a = t\), \(b = -(t + 3)\), \(c = 3\):\[ D = (t + 3)^2 - 12t = t^2 - 6t + 9 = (t - 3)^2 \]\[ x = \frac{t + 3 \pm (t - 3)}{2t} \]Mit Plus: \(\frac{2t}{2t} = 1\). Mit Minus: \(\frac{6}{2t} = \frac{3}{t}\).<br>Für \(t = 3\) ist \(1\) die einzige Lösung.', L('t*x**2 - (t+3)*x + 3', t='t'),
    bedingung='abs(t - 3) > 0.3', werte=dict(a='t', b='-(t+3)', c='3', D='(t-3)**2')),
 ]),

 dict(id='k28', kompetenz='2.2-2', stufe='kern', titel='Brüche und ein Quadrat', rechner=False, lernen='p8',
  auftrag=r'Bestimme die Definitionsmenge \(\mathbb{D}\) und die Lösungsmenge \(\mathbb{L}\).', teile=[
  t(r'\(\displaystyle \frac{12}{x} - \frac{12}{x + 1} = 1\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-1; 0\}\), \(\mathbb{L} = \{-4; 3\}\)', r'Mit \(x(x + 1)\) multiplizieren:\[ 12(x + 1) - 12x = x(x + 1) \]\[ 12 = x^2 + x \]\[ x^2 + x - 12 = 0 \]\[ (x + 4)(x - 3) = 0 \]Probe mit \(3\): \(\frac{12}{3} - \frac{12}{4} = 1\). Probe mit \(-4\): \(\frac{12}{-4} - \frac{12}{-3} = -3 + 4 = 1\)', L('12/x - 12/(x + 1)', '1', '1/x + 1/(x+1)')),
  t(r'\(\displaystyle \frac{x}{x - 3} - \frac{4}{x + 1} = \frac{12}{x^2 - 2x - 3}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-1; 3\}\), \(\mathbb{L} = \{0\}\)', r'Der dritte Nenner ist \((x - 3)(x + 1)\), das ist der Hauptnenner:\[ x(x + 1) - 4(x - 3) = 12 \]\[ x^2 - 3x + 12 = 12 \]\[ x(x - 3) = 0 \]\(3\) liegt nicht in \(\mathbb{D}\) und fällt weg. Probe mit \(0\): \(0 - 4 = -4\) und \(\frac{12}{-3} = -4\)',
    L('x/(x - 3) - 4/(x + 1)', '12/(x**2 - 2*x - 3)', '1/(x - 3) + 1/(x + 1)'), schein=[3]),
  t(r'\(\displaystyle \frac{2x + 3}{x - 1} = \frac{x + 9}{x + 1}\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{-1; 1\}\), \(\mathbb{L} = \{\,\}\)', r'Mit \((x - 1)(x + 1)\) multiplizieren:\[ (2x + 3)(x + 1) = (x + 9)(x - 1) \]\[ 2x^2 + 5x + 3 = x^2 + 8x - 9 \]\[ x^2 - 3x + 12 = 0 \]\[ D = 9 - 48 = -39 \]Die Diskriminante ist negativ, es gibt keine Lösung.', L('(2*x + 3)/(x - 1)', '(x + 9)/(x + 1)', '1/(x - 1) + 1/(x + 1)'),
    werte=dict(D='-39')),
 ]),

 dict(id='k29', kompetenz='2.2-2', stufe='kern', titel='Quadrat und Ungleichheitszeichen', rechner=False, lernen='p9',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\(x^2 \geq 6x\)', r'\(\mathbb{L} = \left]-\infty; 0\right] \cup \left[6; +\infty\right[\)', r'Nicht durch \(x\) teilen, denn \(x\) kann negativ sein. Auf null bringen und ausklammern:\[ x(x - 6) \geq 0 \]Ein Produkt ist positiv, wenn beide Faktoren das gleiche Vorzeichen haben. Links von \(0\) sind beide Faktoren negativ, rechts von \(6\) beide positiv. Die Nullstellen \(0\) und \(6\) gehören dazu.', U('x**2 >= 6*x')),
  t(r'\(15 - 2x \gt x^2\)', r'\(\mathbb{L} = \left]-5; 3\right[\)', r'Alles auf die rechte Seite bringen, dann ist \(x^2\) positiv:\[ 0 \gt x^2 + 2x - 15 \]\[ (x + 5)(x - 3) \lt 0 \]Das Produkt ist zwischen den Nullstellen \(-5\) und \(3\) negativ.', U('15 - 2*x > x**2')),
  t(r'\(x^2 + 6 \lt 2x\)', r'\(\mathbb{L} = \{\,\}\)', r'Auf null bringen:\[ x^2 - 2x + 6 \lt 0 \]\[ D = 4 - 24 = -20 \]Es gibt keine Nullstellen. Die Parabel \(y = x^2 - 2x + 6\) ist nach oben geöffnet und liegt ganz über der \(x\)-Achse. Die linke Seite ist nie negativ.', "(menge(), immer('not (x**2 + 6 < 2*x)'))", werte=dict(D='-20', y='x**2 - 2*x + 6')),
  t(r'\(4x^2 + 9 \gt 12x\)', r'\(\mathbb{L} = \mathbb{R} \setminus \left\{\frac{3}{2}\right\}\)', r'Auf null bringen und als Quadrat schreiben:\[ 4x^2 - 12x + 9 \gt 0 \]\[ (2x - 3)^2 \gt 0 \]Ein Quadrat ist nie negativ. Null wird es nur für \(x = \frac{3}{2}\), alle anderen Zahlen sind Lösungen.', U('4*x**2 + 9 > 12*x'), schein=[1.5]),
  t(r'\(\displaystyle \frac{x^2}{6} - \frac{x + 1}{4} \leq \frac{3x + 1}{6}\)', r'\(\mathbb{L} = \left[-\frac{1}{2}; 5\right]\)', r'Mit \(12\) multiplizieren. Die Zahl ist positiv, das Zeichen bleibt:\[ 2x^2 - 3(x + 1) \leq 2(3x + 1) \]\[ 2x^2 - 9x - 5 \leq 0 \]Die Lösungsformel gibt die Nullstellen \(-\frac{1}{2}\) und \(5\). Damit lässt sich der Term zerlegen:\[ (2x + 1)(x - 5) \leq 0 \]'
    + vztabelle([('2x + 1', lambda x: 2 * x + 1), ('x − 5', lambda x: x - 5)], [(-0.5, '−0.5'), (5, '5')], '-') + r'Die linke Seite ist zwischen den Nullstellen negativ. Die Nullstellen selbst gehören dazu.', U('2*x**2 - 3*x - 3 <= 6*x + 2')),
 ]),

 dict(id='k30', kompetenz='2.2-2', stufe='kern', titel='Zeichnen und ablesen', rechner=False, lernen='p9', karo=70, lang=True, bereich=(-9, 9),
  auftrag=r'Die Graphen gehören zu \(y = \frac{1}{2}x^2 - 2\) und \(y = \frac{1}{2}x + 1\).', teile=[
  t(r'Zeichne beide Graphen für \(-4 \leq x \leq 4\) in dasselbe Koordinatensystem. Wo schneiden sie sich?', r'\(S_1(-2 \mid 0)\) und \(S_2(3 \mid 2.5)\)' + parabel_gerade(), r'Die Parabel geht durch \((0 \mid -2)\), \((2 \mid 0)\) und \((4 \mid 6)\) und ist symmetrisch zur \(y\)-Achse. Für die Gerade genügen zwei Punkte, zum Beispiel \((0 \mid 1)\) und \((4 \mid 3)\).<br>'
    r'Gleichsetzen bestätigt die Schnittstellen:\[ \frac{1}{2}x^2 - 2 = \frac{1}{2}x + 1 \]\[ x^2 - x - 6 = 0 \]\[ (x + 2)(x - 3) = 0 \]', "tuple(punkt(z, z/2 + 1) for z in los('x**2/2 - 2', 'x/2 + 1'))", werte=dict(x=['-2', '3']), platz=0, bedingung='-4 < x < 4'),
  t(r'Lies die Lösungsmenge von \(\frac{1}{2}x^2 - 2 \leq \frac{1}{2}x + 1\) ab.', r'\(\mathbb{L} = \left[-2; 3\right]\)', r'Gesucht sind die Stellen, an denen die Parabel nicht über der Geraden liegt. Das ist zwischen den Schnittstellen \(-2\) und \(3\) der Fall. An den Schnittstellen sind beide Seiten gleich gross, sie gehören dazu.', U('x**2/2 - 2 <= x/2 + 1')),
  t(r'Lies die Lösungsmenge von \(\frac{1}{2}x^2 - 2 \gt 0\) ab.', r'\(\mathbb{L} = \left]-\infty; -2\right[ \cup \left]2; +\infty\right[\)', r'Gesucht sind die Stellen, an denen die Parabel über der \(x\)-Achse liegt. Sie schneidet die Achse bei \(-2\) und bei \(2\) und liegt ausserhalb davon darüber. Die Nullstellen gehören nicht dazu.', U('x**2/2 - 2 > 0')),
 ]),

 dict(id='k31', kompetenz='2.2-2', stufe='kern', titel='Rätsel mit Zahlen', rechner=False, lernen='p11', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie. Gib alle Möglichkeiten an, die zum Text passen.', terme=False, teile=[
  t(r'Das Produkt zweier aufeinanderfolgender ganzer Zahlen ist um \(55\) grösser als ihre Summe. Wie heissen die Zahlen?', r'\(8\) und \(9\) oder \(-7\) und \(-6\)', r'Die Zahlen heissen \(n\) und \(n + 1\), ihre Summe ist \(2n + 1\):\[ n(n + 1) = 2n + 1 + 55 \]\[ n^2 - n - 56 = 0 \]\[ (n - 8)(n + 7) = 0 \]Beide Lösungen sind ganze Zahlen und passen.<br>Probe: \(8 \cdot 9 = 72\) und \(17 + 55 = 72\), ebenso \((-7) \cdot (-6) = 42\) und \(-13 + 55 = 42\)',
    "(8, 9, -7, -6, [z for z in range(-99, 99) if z*(z+1) == 2*z + 1 + 55] == [-7, 8])", werte=dict(n=['8', '-7'])),
  t(r'Eine Zahl und ihr Kehrwert geben zusammen \(2.9\). Welche Zahl kann es sein?', r'\(\frac{5}{2}\) oder \(\frac{2}{5}\)', r'Mit \(10x\) multiplizieren, dann verschwinden der Bruch und die Dezimalzahl:\[ x + \frac{1}{x} = 2.9 \]\[ 10x^2 + 10 = 29x \]\[ 10x^2 - 29x + 10 = 0 \]\[ D = 841 - 400 = 441 = 21^2 \]\[ x = \frac{29 \pm 21}{20} \]Das gibt \(\frac{50}{20} = \frac{5}{2}\) und \(\frac{8}{20} = \frac{2}{5}\). Die beiden sind Kehrwerte voneinander.',
    "(los('x + 1/x', '2.9')[1], los('x + 1/x', '2.9')[0])", werte=dict(x=['5/2', '2/5'], D='441')),
  t(r'Zwei Geschwister sind heute \(4\) und \(9\) Jahre alt. In wie vielen Jahren ist das Produkt ihrer Alter \(150\)?', r'in \(6\) Jahren', r'In \(n\) Jahren sind sie \(4 + n\) und \(9 + n\) Jahre alt:\[ (4 + n)(9 + n) = 150 \]\[ n^2 + 13n + 36 = 150 \]\[ n^2 + 13n - 114 = 0 \]\[ (n - 6)(n + 19) = 0 \]\(-19\) fällt weg, denn gefragt ist nach der Zukunft (und niemand hat ein negatives Alter). Probe: \(10 \cdot 15 = 150\)',
    "next(z for z in range(100) if (4 + z)*(9 + z) == 150)", werte=dict(n=['6', '-19'])),
 ]),

 dict(id='k32', kompetenz='2.2-2', stufe='kern', titel='Gemeinsam ist es günstiger', rechner=False, lernen='p10', lang=True,
  auftrag=r'Einige Nachbarn kaufen zusammen einen Häcksler für CHF \(960\) und teilen den Preis gleichmässig auf. Später kommen zwei weitere dazu. Hätten sie von Anfang an mitgemacht, so hätte jede Person CHF \(16\) weniger bezahlt.', teile=[
  t(r'\(x\) ist die Anzahl Personen am Anfang. Stelle eine Gleichung für \(x\) auf.', r'\(\frac{960}{x} - \frac{960}{x + 2} = 16\)', r'Am Anfang zahlt jede Person \(\frac{960}{x}\), mit zwei Personen mehr \(\frac{960}{x + 2}\). Der zweite Betrag ist um \(16\) kleiner.', "(16, los('960/x - 960/(x+2)', '16') == (-12, 10))", werte=dict(x=['10', '-12']), terme=False),
  t(r'Wie viele Personen waren es am Anfang, und wie viel hat jede bezahlt?', r'\(10\) Personen, je CHF \(96\)', r'Mit \(x(x + 2)\) multiplizieren:\[ 960(x + 2) - 960x = 16x(x + 2) \]\[ 1920 = 16x(x + 2) \]\[ 120 = x^2 + 2x \]\[ x^2 + 2x - 120 = 0 \]\[ (x - 10)(x + 12) = 0 \]Eine negative Anzahl gibt es nicht, also \(10\) Personen mit je \(\frac{960}{10} = 96\) Franken. Probe: \(\frac{960}{12} = 80\), das sind \(16\) Franken weniger.',
    "(los('960/x - 960/(x+2)', '16')[1], 960/los('960/x - 960/(x+2)', '16')[1])", werte=dict(x=['10', '-12'])),
 ]),

 dict(id='k33', kompetenz='2.2-2', stufe='kern', titel='Tischplatte', rechner=True, lernen='p10', lang=True, bild=tischplatte(),
  auftrag=r'Eine Tischplatte besteht aus einem Rechteck und zwei Halbkreisen mit dem Radius \(r\) (Bild nicht massstäblich). Sie ist insgesamt \(2.4\text{ m}\) lang und hat die Fläche \(2.5\text{ m}^2\).', teile=[
  t(r'Stelle eine Gleichung für \(r\) auf (in Metern).', r'\(\pi r^2 + 2r(2.4 - 2r) = 2.5\)', r'Die beiden Halbkreise geben zusammen einen Kreis mit der Fläche \(\pi r^2\). Das Rechteck ist \(2r\) breit und \(2.4 - 2r\) lang, denn links und rechts geht je ein Radius weg.', "(2.5, len(los('pi*x**2 + 2*x*(2.4-2*x)', '2.5')) == 2)", werte=dict(r="los('pi*x**2 + 2*x*(2.4-2*x)', '2.5')[0]"), terme=False),
  t(r'Berechne \(r\) auf zwei Dezimalen. Warum passt nur eine der beiden Lösungen?', r'\(r \approx 0.58\text{ m}\). Die andere Lösung ist zu gross für die Länge der Platte.', r'In die Grundform bringen:\[ (\pi - 4)r^2 + 4.8r - 2.5 = 0 \]\[ r = \frac{-4.8 \pm \sqrt{4.8^2 + 10(\pi - 4)}}{2(\pi - 4)} \]'
    r'[[(-4.8+√(4.8²+10×(π-4)))÷(2×(π-4))|0.5812537514]]<br>[[(-4.8-√(4.8²+10×(π-4)))÷(2×(π-4))|5.010497088]]<br>Der Durchmesser \(2r\) kann nicht grösser sein als die ganze Länge \(2.4\). Darum muss \(r \leq 1.2\) sein, und \(5.01\) fällt weg.', "los('pi*x**2 + 2*x*(2.4-2*x)', '2.5')[0]", werte=dict(r="los('pi*x**2 + 2*x*(2.4-2*x)', '2.5')[0]")),
 ]),

 dict(id='k34', kompetenz='2.2-2', stufe='kern', titel='Seiten gesucht', rechner=False, lernen='p10', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie. Streiche Lösungen, die nicht zur Figur passen.', terme=False, teile=[
  t(r'Eine Terrasse ist \(8\text{ m}\) lang und \(5\text{ m}\) breit. Länge und Breite werden um die gleiche Strecke vergrössert, dabei wächst die Fläche um \(75\,\%\). Um wie viel werden die Seiten verlängert?', r'um \(2\text{ m}\)', r'Die neue Fläche ist \(1.75 \cdot 40 = 70\). Mit der Verlängerung \(x\) in Metern:\[ (8 + x)(5 + x) = 70 \]\[ x^2 + 13x - 30 = 0 \]\[ (x - 2)(x + 15) = 0 \]\(-15\) fällt weg, die Seiten werden länger. Probe: \(10 \cdot 7 = 70\)',
    "los('(8+x)*(5+x)', '1.75*8*5')[1]", werte=dict(x=['2', '-15']), platz=28),
  t(r'Ein rechtwinkliges Dreieck hat den Umfang \(56\text{ cm}\), seine Hypotenuse misst \(25\text{ cm}\). Wie lang sind die Katheten?', r'\(24\text{ cm}\) und \(7\text{ cm}\)', r'Die Katheten sind zusammen \(56 - 25 = 31\) Zentimeter lang. Sie heissen \(x\) und \(31 - x\). Mit dem Satz von Pythagoras:\[ x^2 + (31 - x)^2 = 25^2 \]\[ 2x^2 - 62x + 961 = 625 \]\[ x^2 - 31x + 168 = 0 \]\[ (x - 7)(x - 24) = 0 \]'
    r'Beide Lösungen beschreiben dasselbe Dreieck: Ist eine Kathete \(7\) lang, so misst die andere \(31 - 7 = 24\).', "(los('x**2 + (56-25-x)**2', '625')[1], los('x**2 + (56-25-x)**2', '625')[0])", werte=dict(x=['7', '24']), platz=28),
 ]),

 dict(id='k35', kompetenz='2.2-2', stufe='kern', titel='Mias Lösungsweg', rechner=False, lernen='p10', bild=wegkreuz(),
  auftrag=r'Durch einen Garten von \(12\text{ m}\) mal \(9\text{ m}\) führen zwei gleich breite Wege (Bild). Für die vier Beete bleiben \(70\text{ m}^2\). Wie breit sind die Wege? Mia schreibt:<br>\((12 - x)(9 - x) = 70\)<br>\(x^2 - 21x + 38 = 0\)<br>\(x = 2\) oder \(x = 19\)<br>Welche Aussagen sind richtig, welche falsch?', teile=[
  t(r'Die Gleichung \(12x + 9x = 108 - 70\) beschreibt dieselbe Situation.', 'Falsch', r'Links ist das Quadrat in der Mitte doppelt gezählt, es gehört zu beiden Wegen. Richtig wäre \(12x + 9x - x^2 = 38\).', "los('12*x + 9*x', '108 - 70') == los('(12-x)*(9-x)', '70')", werte=dict(x=['2', '19', '38/21'])),
  t('Verschiebt man den vertikalen Weg nach links, so bleibt die Fläche der Beete zusammen gleich gross.', 'Richtig', r'Schiebt man die Beete zusammen, so entsteht immer dasselbe Rechteck mit den Seiten \(12 - x\) und \(9 - x\).', "gleich(s*u + (12-x-s)*u + s*(9-x-u) + (12-x-s)*(9-x-u), (12-x)*(9-x))"),
  t(r'Auch \(19\) erfüllt Mias Gleichung.', 'Richtig', r'Die Klammern haben die Werte \(12 - 19 = -7\) und \(9 - 19 = -10\), und \((-7) \cdot (-10) = 70\) stimmt. Zum Garten passt \(19\) trotzdem nicht: Beide Seiten wären negativ. Die Wege sind \(2\) Meter breit.', "19 in los('(12-x)*(9-x)', '70')"),
  t('Wären die Wege doppelt so breit, so bliebe für die Beete halb so viel Fläche.', 'Falsch', r'Mit \(x = 4\) bleiben \(8 \cdot 5 = 40\) Quadratmeter. Die Hälfte von \(70\) wäre \(35\).', "gleich((12-4)*(9-4), 70/2)", werte=dict(x='4')),
 ]),

 dict(id='k36', kompetenz='2.2-2', stufe='kern', titel='Plätze im Hörsaal', rechner=True, lernen='p10', lang=True,
  auftrag=r'In einem Hörsaal hat die vorderste Reihe \(14\) Plätze, jede weitere Reihe hat zwei Plätze mehr als die Reihe davor. Mit \(n\) Reihen gibt es insgesamt \(N = n^2 + 13n\) Plätze.', terme=False, teile=[
  t(r'Wie viele Reihen braucht es für \(300\) Plätze?', r'\(12\) Reihen', r'\[ n^2 + 13n = 300 \]\[ n^2 + 13n - 300 = 0 \]\[ D = 13^2 + 1200 = 1369 = 37^2 \]\[ n = \frac{-13 \pm 37}{2} \]Das gibt \(12\) und \(-25\). Eine negative Anzahl Reihen gibt es nicht. Probe: \(144 + 156 = 300\)', "next(z for z in range(1, 99) if sum(14 + 2*i for i in range(z)) == 300)", werte=dict(n=['12', '-25'], D='1369')),
  t(r'Löse \(N = n^2 + 13n\) nach \(n\) auf (für \(n \gt 0\)).', r'\(n = \frac{-13 + \sqrt{169 + 4N}}{2}\)', r'Nach \(n\) geordnet ist das eine quadratische Gleichung mit \(a = 1\), \(b = 13\) und \(c = -N\):\[ n^2 + 13n - N = 0 \]\[ n = \frac{-13 \pm \sqrt{13^2 + 4N}}{2} \]Nur das Plus gibt eine positive Zahl.', "n", werte=dict(N='n**2 + 13*n', n='n', a='1', b='13', c='-(n**2+13*n)')),
  t(r'Sind mit vollständigen Reihen genau \(500\) Plätze möglich?', r'Nein, \(n \approx 16.8\) ist keine ganze Zahl.', r'Mit \(N = 500\) in der Formel aus b):\[ n = \frac{-13 + \sqrt{169 + 2000}}{2} \approx 16.8 \][[(-13+√(169+2000))÷2|16.78626204]]<br>Mit \(16\) Reihen sind es \(16^2 + 13 \cdot 16 = 464\) Plätze, mit \(17\) Reihen \(17^2 + 13 \cdot 17 = 510\).', "(los('x**2 + 13*x', '500')[1], all(sum(14 + 2*i for i in range(z)) != 500 for z in range(1, 99)))", werte=dict(n="los('x**2 + 13*x', '500')[1]", N='500')),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='2.2-1', stufe='vertiefung', titel='Jeder Fall zählt', rechner=False, lernen='p3', lang=True,
  auftrag=r'Bestimme die Lösungen in Abhängigkeit der Parameter \(a\), \(b\) und \(c\). Unterscheide alle Fälle.', teile=[
  t(r'\(a(x + b) = b(x + a) + a - b\)', r'\(a \neq b\): \(x = 1\); \(a = b\): jede Zahl ist Lösung', r'\[ ax + ab = bx + ab + a - b \]\(ab\) fällt weg. Nach \(x\) ordnen:\[ ax - bx = a - b \]\[ (a - b)x = a - b \]Für \(a \neq b\) durch \(a - b\) teilen: \(x = 1\).<br>Sind \(a\) und \(b\) gleich gross, so steht da \(0 \cdot x = 0\). Das ist für jede Zahl wahr.',
    "(None, los('a*(x+b)', 'b*(x+a)+a-b', a=a, b=b)[0], None, immer('abs(a*(x+a) - a*(x+a) - a + a) < 1e-9', a=a))", bedingung='abs(a - b) > 0.4', werte=dict(x='1', a=['a', 'b'])),
  t(r'\(\displaystyle \frac{x + c}{x - 4} = c\)', r'\(c \neq 1\) und \(c \neq -4\): \(x = \frac{5c}{c - 1}\); \(c = 1\) oder \(c = -4\): keine Lösung', r'\(4\) darf man nicht einsetzen. Mit \(x - 4\) multiplizieren:\[ x + c = cx - 4c \]\[ 5c = (c - 1)x \]Für \(c = 1\) steht links \(5\) und rechts null, es gibt keine Lösung.<br>Für \(c \neq 1\) durch \(c - 1\) teilen:\[ x = \frac{5c}{c - 1} \]'
    r'Das ist nur eine Lösung, wenn nicht \(4\) herauskommt. Prüfe es: \(5c = 4(c - 1)\) gilt für \(c = -4\). Dann ist \(4\) eine Scheinlösung, und es gibt keine Lösung.', "(1, -4, los('(x+c)/(x-4)', 'c', c=c, von=-200, bis=200)[0], None, None, los('(x+1)/(x-4)', '1') == (), los('(x-4)/(x-4)', '-4') == ())", bedingung='abs(c - 1) > 0.3', werte=dict(x=['5*c/(c-1)'], c=['c', '1', '-4'])),
 ]),

 dict(id='v2', kompetenz='2.2-2', stufe='vertiefung', titel='Lösungen mit einer Bedingung', rechner=False, lernen='p6', lang=True,
  auftrag='Bestimme den Parameter so, dass die Bedingung erfüllt ist, und gib die Lösungen an.', teile=[
  t(r'Die Lösungen von \(4x^2 - 20x + u = 0\) unterscheiden sich um \(3\).', r'\(u = 16\), \(\mathbb{L} = \{1; 4\}\)', r'Nach dem Satz von Vieta ist die Summe der Lösungen \(\frac{20}{4} = 5\). Heisst die kleinere \(x\), so ist die grössere \(x + 3\):\[ x + (x + 3) = 5 \]\[ x = 1 \]Die Lösungen sind \(1\) und \(4\). Ihr Produkt ist \(\frac{u}{4} = 4\), also \(u = 16\).',
    "next((z, menge(*los('4*x**2-20*x+u', u=z))) for z in range(-60, 25) if len(los('4*x**2-20*x+u', u=z)) == 2 and gleich(los('4*x**2-20*x+u', u=z)[1] - los('4*x**2-20*x+u', u=z)[0], 3))"),
  t(r'Bei \(x^2 + mx + 27 = 0\) ist eine Lösung dreimal so gross wie die andere.', r'\(m = -12\), \(\mathbb{L} = \{3; 9\}\) oder \(m = 12\), \(\mathbb{L} = \{-9; -3\}\)', r'Die Lösungen heissen \(x\) und \(3x\). Ihr Produkt ist \(27\):\[ x \cdot 3x = 27 \]\[ x^2 = 9 \]\[ x = \pm 3 \]Die Summe der Lösungen ist \(-m\). Bei \(3\) und \(9\) ist sie \(12\), also \(m = -12\). Bei \(-3\) und \(-9\) ist sie \(-12\), also \(m = 12\).',
    "(-12, menge(*los('x**2-12*x+27')), 12, menge(*los('x**2+12*x+27')))", werte=dict(x=['3', '-3'], m=['12', '-12'])),
  t(r'Die Lösungen von \(3x^2 + (k - 5)x - 21 = 0\) unterscheiden sich nur im Vorzeichen.', r'\(k = 5\), \(\mathbb{L} = \{-\sqrt{7}; \sqrt{7}\}\)', r'Dann ist die Summe der Lösungen null, und das lineare Glied muss wegfallen: \(k - 5 = 0\), also \(k = 5\).\[ 3x^2 = 21 \]\[ x^2 = 7 \]\[ x = \pm\sqrt{7} \]', "next((z, menge(*los('3*x**2+(k-5)*x-21', k=z))) for z in range(-30, 30) if abs(sum(los('3*x**2+(k-5)*x-21', k=z))) < 1e-6)"),
 ]),

 dict(id='v3', kompetenz='2.2-1', stufe='vertiefung', titel='Ungewohnte Formen', rechner=False, lernen='p1',
  auftrag='Bestimme die Lösungsmenge.', teile=[
  t(r'\((x + 2)^3 - x^3 = 6x(x + 5)\)', r'\(\mathbb{L} = \left\{\frac{4}{9}\right\}\)', r'Zuerst quadrieren: \((x + 2)^2 = x^2 + 4x + 4\). Das nochmals mit \(x + 2\) multiplizieren: \(x^3 + 6x^2 + 12x + 8\). Davon wird \(x^3\) subtrahiert:\[ 6x^2 + 12x + 8 = 6x^2 + 30x \]Auch \(6x^2\) fällt weg:\[ 8 = 18x \]\[ x = \frac{4}{9} \]', L('(x + 2)**3 - x**3', '6*x*(x + 5)')),
  t(r'\(\displaystyle \frac{x + \frac{1}{2}}{x - \frac{1}{3}} = 3\)', r'\(\mathbb{L} = \left\{\frac{3}{4}\right\}\)', r'\(\frac{1}{3}\) darf man nicht einsetzen. Mit dem Nenner multiplizieren:\[ x + \frac{1}{2} = 3\left(x - \frac{1}{3}\right) \]\[ x + \frac{1}{2} = 3x - 1 \]\[ \frac{3}{2} = 2x \]\[ x = \frac{3}{4} \]', L('(x + 1/2)/(x - 1/3)', '3')),
  t(r'\(\frac{1}{x - 5} - \frac{1}{x - 2} = \frac{1}{x + 1} - \frac{1}{x + 4}\)', r'\(\mathbb{L} = \left\{\frac{1}{2}\right\}\)', r'Nicht erlaubt sind \(5\), \(2\), \(-1\) und \(-4\). Zuerst jede Seite für sich zusammenfassen:\[ \frac{1}{x - 5} - \frac{1}{x - 2} = \frac{3}{(x - 5)(x - 2)} \]\[ \frac{1}{x + 1} - \frac{1}{x + 4} = \frac{3}{(x + 1)(x + 4)} \]Die beiden Brüche rechts sind gleich, und beide haben den Zähler \(3\). Also müssen auch die Nenner gleich sein:\[ x^2 - 7x + 10 = x^2 + 5x + 4 \]\[ 6 = 12x \]\[ x = \frac{1}{2} \]',
    L('1/(x - 5) - 1/(x - 2)', '1/(x + 1) - 1/(x + 4)')),
 ]),

 dict(id='v4', kompetenz='2.2-2', stufe='vertiefung', titel='Nenner genau ansehen', rechner=False, lernen='p8',
  auftrag=r'Bestimme die Lösungsmenge. In b) ist \(a\) eine gegebene Zahl, \(a \neq 0\).', teile=[
  t(r'\(\displaystyle \frac{x}{x - 4} + \frac{2}{x + 3} = \frac{28}{x^2 - x - 12}\)', r'\(\mathbb{L} = \{-9\}\)', r'Der dritte Nenner ist \((x - 4)(x + 3)\). Nicht erlaubt sind \(4\) und \(-3\). Mit dem Hauptnenner multiplizieren:\[ x(x + 3) + 2(x - 4) = 28 \]\[ x^2 + 5x - 36 = 0 \]\[ (x + 9)(x - 4) = 0 \]\(4\) ist eine Scheinlösung. Probe mit \(-9\): \(\frac{-9}{-13} + \frac{2}{-6} = \frac{27}{39} - \frac{13}{39} = \frac{14}{39}\) und \(\frac{28}{78} = \frac{14}{39}\)',
    L('x/(x - 4) + 2/(x + 3)', '28/(x**2 - x - 12)'), schein=[4]),
  t(r'\(\displaystyle \frac{x}{a} + \frac{a}{x} = \frac{5}{2}\)', r'\(\mathbb{L} = \left\{\frac{a}{2}; 2a\right\}\)', r'\(0\) darf man nicht einsetzen. Mit \(2ax\) multiplizieren:\[ 2x^2 + 2a^2 = 5ax \]\[ 2x^2 - 5ax + 2a^2 = 0 \]\[ D = (5a)^2 - 4 \cdot 2 \cdot 2a^2 = 9a^2 \]\[ x = \frac{5a \pm 3a}{4} \]Das gibt \(\frac{8a}{4} = 2a\) und \(\frac{2a}{4} = \frac{a}{2}\).', L('x/a + a/x', '5/2', a='a'), werte=dict(D='9*a**2', x=['a/2', '2*a'])),
 ]),

 dict(id='v5', kompetenz='2.2-2', stufe='vertiefung', titel='Vorzeichen entscheiden', rechner=False, lernen='p9', lang=True,
  auftrag='Gib die Lösungsmenge in a) mit Intervallen an, die Werte in b) mit Ungleichungen.', teile=[
  t(r'Löse \((x + 2)(x - 1)(x - 6) \geq 0\).', r'\(\mathbb{L} = \left[-2; 1\right] \cup \left[6; +\infty\right[\)', r'Die Nullstellen \(-2\), \(1\) und \(6\) teilen die Zahlengerade in vier Bereiche. In jedem Bereich die negativen Faktoren zählen: Bei einer geraden Anzahl ist das Produkt positiv.'
    + vztabelle([('x + 2', lambda x: x + 2), ('x − 1', lambda x: x - 1), ('x − 6', lambda x: x - 6)], [(-2, '−2'), (1, '1'), (6, '6')], '+') + r'Die Nullstellen gehören dazu.', U('(x + 2)*(x - 1)*(x - 6) >= 0')),
  t(r'Für welche \(k\) hat \(x^2 + (k + 1)x + 4 = 0\) zwei Lösungen?', r'\(k \lt -5\) oder \(k \gt 3\)', r'Die Diskriminante muss positiv sein:\[ D = (k + 1)^2 - 16 \]\[ (k + 1)^2 - 4^2 \gt 0 \]Mit der dritten binomischen Formel zerlegen:\[ (k + 5)(k - 3) \gt 0 \]Die Nullstellen sind \(-5\) und \(3\). Ausserhalb davon ist das Produkt positiv.',
    "(sorted(wann('x**2+(p+1)*x+4', '0', 'eine')) == [-5, 3], all((anzahl('x**2+(p+1)*x+4', p=z) == 'zwei') == (z < -5 or z > 3) for z in range(-20, 21)))", bedingung='k > 3.1', werte=dict(D='(k+1)**2-16', x=["los('x**2+(k+1)*x+4', k=k)[0]"], k=['k', '-6'])),
 ]),

 dict(id='v6', kompetenz='2.2-2', stufe='vertiefung', titel='Zwei kurze Texte', rechner=False, lernen='p10', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie.', terme=False, teile=[
  t(r'Die Kehrwerte von zwei aufeinanderfolgenden geraden natürlichen Zahlen ergeben zusammen \(\frac{7}{24}\). Wie heissen die Zahlen?', r'\(6\) und \(8\)', r'Die kleinere Zahl heisst \(n\), die grössere \(n + 2\):\[ \frac{1}{n} + \frac{1}{n + 2} = \frac{7}{24} \]Mit dem Hauptnenner \(24n(n + 2)\) multiplizieren:\[ 24(n + 2) + 24n = 7n(n + 2) \]\[ 7n^2 - 34n - 48 = 0 \]\[ D = 34^2 + 4 \cdot 7 \cdot 48 = 2500 \]\[ n = \frac{34 \pm 50}{14} \]'
    r'Das gibt \(6\) und \(-\frac{8}{7}\). Nur \(6\) ist eine natürliche Zahl. Probe: \(\frac{1}{6} + \frac{1}{8} = \frac{4}{24} + \frac{3}{24} = \frac{7}{24}\)', "next((z, z + 2) for z in range(2, 500, 2) if gleich(1/z + 1/(z+2), 7/24))", werte=dict(n=['6', '-8/7'], D='2500')),
  t(r'Von der Spitze einer vertikalen Fahnenstange hängt ein Seil. Es ist \(0.5\text{ m}\) länger als die Stange. Zieht man es straff, so berührt sein Ende den Boden \(2.5\text{ m}\) neben der Stange. Wie hoch ist die Stange?', r'\(6\text{ m}\)', r'Stange, Boden und Seil bilden ein rechtwinkliges Dreieck, das Seil ist die Hypotenuse. Mit der Höhe \(h\) in Metern:\[ h^2 + 2.5^2 = (h + 0.5)^2 \]\[ h^2 + 6.25 = h^2 + h + 0.25 \]\(h^2\) fällt weg, die Gleichung ist linear:\[ h = 6 \]Probe: \(36 + 6.25 = 42.25\) und \(6.5^2 = 42.25\)',
    "los('x**2 + 2.5**2', '(x + 0.5)**2')[0]", werte=dict(h='6')),
 ]),

 dict(id='v7', kompetenz='2.2-2', stufe='vertiefung', titel='Zeit und Leistung', rechner=False, lernen='p13', lang=True,
  auftrag='Stelle eine Gleichung auf und löse sie. Prüfe, welche Lösung zum Text passt.', terme=False, teile=[
  t(r'Ein Kanu fährt auf einem Fluss \(6\text{ km}\) gegen die Strömung und dieselbe Strecke zurück. Das dauert zusammen \(4\) Stunden. Der Fluss fliesst mit \(2\text{ km/h}\). Wie schnell fährt das Kanu in ruhendem Wasser?', r'\(4\text{ km/h}\)', r'In ruhendem Wasser fährt es mit \(v\) (in km/h), gegen die Strömung mit \(v - 2\), mit der Strömung mit \(v + 2\). Zeit ist Weg durch Geschwindigkeit:\[ \frac{6}{v - 2} + \frac{6}{v + 2} = 4 \]\[ 6(v + 2) + 6(v - 2) = 4(v^2 - 4) \]\[ 12v = 4v^2 - 16 \]\[ v^2 - 3v - 4 = 0 \]\[ (v - 4)(v + 1) = 0 \]'
    r'\(-1\) fällt weg: Eine Geschwindigkeit ist nicht negativ, und gegen die Strömung kommt das Kanu nur mit \(v \gt 2\) voran. Probe: \(\frac{6}{2} + \frac{6}{6} = 3 + 1 = 4\)', "los('6/(x-2) + 6/(x+2)', '4', 2.5, 60)[0]", werte=dict(v=['4', '-1'])),
  t(r'Ein Zug fährt eine Strecke von \(120\text{ km}\). Wäre er im Durchschnitt \(20\text{ km/h}\) schneller, so wäre er \(18\) Minuten früher am Ziel. Wie schnell fährt er?', r'\(80\text{ km/h}\)', r'\(18\) Minuten sind \(\frac{18}{60} = 0.3\) Stunden. Mit der Geschwindigkeit \(v\) in km/h:\[ \frac{120}{v} - \frac{120}{v + 20} = 0.3 \]\[ 120(v + 20) - 120v = 0.3v(v + 20) \]\[ 2400 = 0.3v(v + 20) \]\[ 8000 = v^2 + 20v \]\[ (v - 80)(v + 100) = 0 \]'
    r'\(-100\) fällt weg. Probe: \(\frac{120}{80} = 1.5\) und \(\frac{120}{100} = 1.2\), der Unterschied ist \(0.3\).', "los('120/x - 120/(x+20)', '0.3', 1, 300, fein=4)[0]", werte=dict(v=['80', '-100'])),
  t(r'Pumpe \(A\) leert eine Baugrube allein in \(6\) Stunden, Pumpe \(B\) allein in \(9\) Stunden. Zuerst läuft eine Stunde lang nur \(A\), dann laufen beide. Wie lange dauert es insgesamt?', r'\(4\) Stunden', r'Pro Stunde schafft \(A\) den Anteil \(\frac{1}{6}\), \(B\) den Anteil \(\frac{1}{9}\) der Grube. \(t\) ist die Zeit in Stunden, in der beide laufen. \(A\) läuft eine Stunde länger:\[ \frac{t + 1}{6} + \frac{t}{9} = 1 \]\[ 3(t + 1) + 2t = 18 \]\[ 5t = 15 \]\[ t = 3 \]Dazu kommt die erste Stunde, zusammen \(3 + 1 = 4\) Stunden.',
    "1 + los('(x+1)/6 + x/9', '1')[0]", werte=dict(t='3')),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='2.2-2', stufe='zusatz', titel='Summe und Produkt der Lösungen', rechner=False, lernen='p6', lang=True,
  auftrag='Rechne mit den Lösungen, ohne sie als Zahlen zu kennen.', teile=[
  t(r'\(x_1\) und \(x_2\) sind die beiden Lösungen von \(ax^2 + bx + c = 0\). Zeige mit der Lösungsformel, dass ihr Produkt \(\frac{c}{a}\) ist.', r'\(x_1 \cdot x_2 = \frac{c}{a}\)', r'Mit \(w = \sqrt{b^2 - 4ac}\) ist \(x_1 = \frac{-b + w}{2a}\) und \(x_2 = \frac{-b - w}{2a}\).\[ x_1 \cdot x_2 = \frac{(-b + w)(-b - w)}{4a^2} \]Im Zähler steht die dritte binomische Formel, und \(w^2 = b^2 - 4ac\):\[ x_1 \cdot x_2 = \frac{b^2 - w^2}{4a^2} = \frac{4ac}{4a^2} = \frac{c}{a} \]',
    "(-b + sqrt(b**2 - 4*a*c))/(2*a) * (-b - sqrt(b**2 - 4*a*c))/(2*a)", bedingung='b**2 - 4*a*c > 0.5', werte=dict(w='sqrt(b**2-4*a*c)', x='(-b+sqrt(b**2-4*a*c))/(2*a)', x_1='(-b+sqrt(b**2-4*a*c))/(2*a)', x_2='(-b-sqrt(b**2-4*a*c))/(2*a)'), terme=False),
  t(r'\(x_1\) und \(x_2\) sind die Lösungen von \(x^2 - 6x + 2 = 0\). Berechne \(x_1^2 + x_2^2\), ohne die Lösungen auszurechnen.', r'\(32\)', r'Nach dem Satz von Vieta ist \(x_1 + x_2 = 6\) und \(x_1 \cdot x_2 = 2\). Das Quadrat der Summe enthält die gesuchten Quadrate:\[ (x_1 + x_2)^2 = x_1^2 + 2x_1 x_2 + x_2^2 \]\[ x_1^2 + x_2^2 = 6^2 - 2 \cdot 2 = 32 \]',
    "sum(z**2 for z in los('x**2 - 6*x + 2'))", werte=dict(x='3+sqrt(7)', x_1='3+sqrt(7)', x_2='3-sqrt(7)'), terme=False),
 ]),

 dict(id='z2', kompetenz='2.2-1', stufe='zusatz', titel='Zwei Kerzen', rechner=False, lernen='p10', lang=True,
  auftrag=r'Zwei Kerzen sind gleich lang und werden gleichzeitig angezündet. Die dicke brennt in \(4\) Stunden ganz nieder, die dünne in \(3\) Stunden. Beide werden gleichmässig kürzer.', teile=[
  t('Nach welcher Zeit ist die dicke Kerze doppelt so lang wie die dünne?', r'Nach \(2.4\) Stunden, also \(2\) Stunden und \(24\) Minuten', r'Mit der Anfangslänge \(1\) sind die Kerzen nach \(t\) Stunden noch \(1 - \frac{t}{4}\) und \(1 - \frac{t}{3}\) lang:\[ 1 - \frac{t}{4} = 2\left(1 - \frac{t}{3}\right) \]\[ 12 - 3t = 24 - 8t \]\[ 5t = 12 \]\[ t = 2.4 \]Probe: \(1 - 0.6 = 0.4\) und \(1 - 0.8 = 0.2\)',
    "(los('1 - x/4', '2*(1 - x/3)')[0], round(los('1 - x/4', '2*(1 - x/3)')[0]*60)//60, round(los('1 - x/4', '2*(1 - x/3)')[0]*60) % 60)", werte=dict(t='2.4')),
  t(r'Nach welcher Zeit ist sie \(n\)-mal so lang (\(n \gt 1\))?', r'\(t = \frac{12(n - 1)}{4n - 3}\) (in Stunden)', r'\[ 1 - \frac{t}{4} = n\left(1 - \frac{t}{3}\right) \]\[ 12 - 3t = 12n - 4nt \]\[ (4n - 3)t = 12(n - 1) \]\[ t = \frac{12(n - 1)}{4n - 3} \]Für \(n \gt 1\) ist \(4n - 3\) nicht null. Mit \(n = 2\) ergibt sich wieder \(\frac{12}{5} = 2.4\).',
    "los('1 - x/4', 'n*(1 - x/3)', 0, 3, n=n)[0]", bedingung='n > 1.1', werte=dict(n=['n', '2'], t='12*(n-1)/(4*n-3)'), terme=False),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='2.2-1', stufe='anwendung', niveau='einfach', titel='Kaffee im Büro', rechner=False, lernen='p4',
  auftrag=r'Ein Büro vergleicht zwei Geräte. Der Vollautomat kostet CHF \(480\), dazu CHF \(0.35\) pro Tasse. Die Kapselmaschine kostet CHF \(120\), dazu CHF \(0.80\) pro Tasse.', teile=[
  t('Ab welcher Anzahl Tassen ist der Vollautomat günstiger?', r'ab \(801\) Tassen', r'Bei \(n\) Tassen soll der Vollautomat weniger kosten:\[ 480 + 0.35n \lt 120 + 0.8n \]\[ 360 \lt 0.45n \]\[ 800 \lt n \]Bei genau \(800\) Tassen kosten beide gleich viel, je CHF \(760\). Ab \(801\) Tassen ist der Vollautomat günstiger.', "next(z for z in range(3000) if round(480 + 0.35*z, 2) < round(120 + 0.8*z, 2))", werte=dict(n='801')),
  t(r'Im Büro werden pro Arbeitstag \(16\) Tassen getrunken. Nach wie vielen Arbeitstagen sind die Kosten gleich hoch?', r'nach \(50\) Arbeitstagen', r'Gleich hoch sind sie bei \(800\) Tassen. Mit \(x\) Arbeitstagen:\[ 16x = 800 \]\[ x = 50 \]', "los('480 + 0.35*16*x', '120 + 0.8*16*x', 0, 100)[0]", werte=dict(x='50')),
 ]),

 dict(id='a2', kompetenz='2.2-1', stufe='anwendung', niveau='einfach', titel='Lohn mit Überstunden', rechner=True, lernen='p10',
  auftrag=r'Eine Monteurin arbeitet normal \(42\) Stunden pro Woche. Jede weitere Stunde wird mit einem Zuschlag von \(25\,\%\) bezahlt.', teile=[
  t(r'In einer Woche arbeitet sie \(46\) Stunden und verdient CHF \(1598\). Wie hoch ist ihr normaler Stundenlohn?', r'CHF \(34\)', r'Der normale Stundenlohn heisst \(x\) (in CHF), eine Überstunde kostet \(1.25x\). Es sind \(46 - 42 = 4\) Überstunden:\[ 42x + 4 \cdot 1.25x = 1598 \]\[ 47x = 1598 \]\[ x = 34 \][[1598÷47|34]]', "los('42*x + 4*1.25*x', '1598')[0]", werte=dict(x='34')),
  t(r'In der nächsten Woche verdient sie CHF \(1768\). Wie viele Stunden hat sie gearbeitet?', r'\(50\) Stunden', r'Für \(42\) Stunden gibt es \(42 \cdot 34 = 1428\) Franken, für jede Überstunde \(1.25 \cdot 34 = 42.5\) Franken. Mit \(n\) Überstunden:\[ 1428 + 42.5n = 1768 \]\[ 42.5n = 340 \]\[ n = 8 \]Zusammen sind es \(42 + 8 = 50\) Stunden.', "42 + los('42*34 + 1.25*34*x', '1768')[0]", werte=dict(n='8')),
 ]),

 dict(id='a3', kompetenz='2.2-2', stufe='anwendung', niveau='mittel', titel='Zwei Widerstände parallel', rechner=False, lernen='p8',
  auftrag=r'Zwei parallel geschaltete Widerstände \(R_1\) und \(R_2\) wirken zusammen wie ein einziger Widerstand \(R\). Es gilt \(\frac{1}{R} = \frac{1}{R_1} + \frac{1}{R_2}\). Der Widerstand \(R_2\) ist um \(30\text{ Ohm}\) grösser als \(R_1\), und \(R\) beträgt \(20\text{ Ohm}\).', teile=[
  t(r'Setze \(R_1 = x\) (in Ohm) und bringe die Gleichung in die Grundform mit \(1\) vor \(x^2\).', r'\(x^2 - 10x - 600 = 0\)', r'\[ \frac{1}{20} = \frac{1}{x} + \frac{1}{x + 30} \]Mit \(20x(x + 30)\) multiplizieren:\[ x(x + 30) = 20(x + 30) + 20x \]\[ x^2 + 30x = 40x + 600 \]\[ x^2 - 10x - 600 = 0 \]', "aus_loesungen(*los('1/x + 1/(x+30)', '1/20'))", werte=dict(x=['30', '-20'], R_1=['30', '-20'])),
  t('Wie gross sind die beiden Widerstände?', r'\(R_1 = 30\text{ Ohm}\) und \(R_2 = 60\text{ Ohm}\)', r'\[ (x - 30)(x + 20) = 0 \]Ein Widerstand ist nicht negativ, also ist \(R_1 = 30\) und \(R_2 = 30 + 30 = 60\) (in Ohm). Probe: \(\frac{1}{30} + \frac{1}{60} = \frac{3}{60} = \frac{1}{20}\)', "(los('1/x + 1/(x+30)', '1/20')[1], 30 + los('1/x + 1/(x+30)', '1/20')[1])", werte=dict(x=['30', '-20'], R_1='30', R_2='60')),
 ]),

 dict(id='a4', kompetenz='2.2-2', stufe='anwendung', niveau='mittel', titel='Platten rund ums Becken', rechner=False, lernen='p9', bild=becken(),
  auftrag=r'Um ein Becken von \(8\text{ m}\) mal \(4\text{ m}\) kommt ein überall gleich breiter Streifen aus Platten (Bild). \(x\) ist die Breite des Streifens in Metern.', teile=[
  t(r'Der Streifen hat \(28\text{ m}^2\) Fläche. Wie breit ist er?', r'\(1\text{ m}\)', r'Becken und Streifen zusammen sind \(8 + 2x\) lang und \(4 + 2x\) breit. Davon das Becken abziehen:\[ (8 + 2x)(4 + 2x) - 32 = 28 \]\[ 4x^2 + 24x = 28 \]\[ x^2 + 6x - 7 = 0 \]\[ (x - 1)(x + 7) = 0 \]Eine negative Breite gibt es nicht. Probe: \(10 \cdot 6 - 32 = 28\)', "los('(8+2*x)*(4+2*x) - 32', '28')[1]", werte=dict(x=['1', '-7'])),
  t(r'Die Platten sind quadratisch mit der Seite \(50\text{ cm}\) und werden nicht zerschnitten. Es sind \(200\) Platten da. Wie breit kann der Streifen höchstens werden, und wie viele Platten bleiben übrig?', r'\(1.5\text{ m}\), \(20\) Platten bleiben übrig', r'Eine Platte deckt \(0.5 \cdot 0.5 = 0.25\) Quadratmeter. Alle Platten zusammen decken \(200 \cdot 0.25 = 50\):\[ 4x^2 + 24x \leq 50 \]\[ x^2 + 6x \leq 12.5 \]Auf beiden Seiten \(9\) addieren:\[ (x + 3)^2 \leq 21.5 \]'
    r'\(x\) ist ein Vielfaches von \(0.5\). Für \(x = 1.5\) steht links \(4.5^2 = 20.25\), das passt. Für \(x = 2\) steht links \(5^2 = 25\), das ist zu viel.<br>Der Streifen hat \(4 \cdot 1.5^2 + 24 \cdot 1.5 = 45\) Quadratmeter. Das sind \(45 : 0.25 = 180\) Platten, übrig bleiben \(200 - 180 = 20\).',
    "next((z/2, 200 - ((16 + 2*z)*(8 + 2*z) - 16*8)) for z in range(20, 0, -1) if (16 + 2*z)*(8 + 2*z) - 16*8 <= 200)", werte=dict(x=['1.5', '2'])),
 ]),

 dict(id='a5', kompetenz='2.2-2', stufe='anwendung', niveau='mittel', titel='Schachtel aus Karton', rechner=True, lernen='p10', bild=karton(),
  auftrag=r'Aus einem Karton von \(30\text{ cm}\) mal \(20\text{ cm}\) wird eine offene Schachtel gefaltet. Dazu schneidet man in jeder Ecke ein Quadrat mit der Seite \(x\) weg (Bild) und biegt die Ränder hoch.', teile=[
  t(r'Der Boden soll \(336\text{ cm}^2\) gross sein. Wie gross ist \(x\), und welches Volumen hat die Schachtel?', r'\(x = 3\text{ cm}\), Volumen \(1008\text{ cm}^3\)', r'Der Boden ist \(30 - 2x\) lang und \(20 - 2x\) breit:\[ (30 - 2x)(20 - 2x) = 336 \]\[ 4x^2 - 100x + 264 = 0 \]\[ x^2 - 25x + 66 = 0 \]\[ (x - 3)(x - 22) = 0 \]\(22\) fällt weg: Der Karton ist nur \(20\) breit, \(x\) muss kleiner als \(10\) sein.<br>Die Höhe ist \(x\), das Volumen also \(336 \cdot 3 = 1008\).',
    "(los('(30-2*x)*(20-2*x)', '336')[0], 336*los('(30-2*x)*(20-2*x)', '336')[0])", werte=dict(x=['3', '22'])),
  t(r'Bei einer anderen Schachtel beträgt die Fläche des Bodens \(40\,\%\) der Fläche des ganzen Kartons. Berechne \(x\) auf zwei Dezimalen.', r'\(x \approx 4.36\text{ cm}\)', r'Der Karton hat \(600\) Quadratzentimeter, \(40\,\%\) davon sind \(240\):\[ (30 - 2x)(20 - 2x) = 240 \]\[ 4x^2 - 100x + 360 = 0 \]\[ x^2 - 25x + 90 = 0 \]\[ x = \frac{25 \pm \sqrt{625 - 360}}{2} \][[(25-√(265))÷2|4.360589702]]<br>Mit Plus ergibt sich etwa \(20.64\), das ist zu gross.', "los('(30-2*x)*(20-2*x)', '0.4*600')[0]", werte=dict(x=["los('(30-2*x)*(20-2*x)', '0.4*600')[0]", "los('(30-2*x)*(20-2*x)', '0.4*600')[1]"])),
 ]),

 dict(id='a6', kompetenz='2.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Eintrittspreis der Kletterhalle', rechner=False, lernen='p9',
  auftrag=r'Eine Kletterhalle verlangt CHF \(12\) Eintritt und hat \(300\) Gäste pro Woche. Sie nimmt an: Mit jedem Franken, um den der Preis steigt, kommen \(20\) Gäste weniger, mit jedem Franken, um den er sinkt, \(20\) mehr. \(x\) ist die Preisänderung in CHF. Bei einer Senkung ist \(x\) negativ.', teile=[
  t(r'Bei welchen Eintrittspreisen nimmt sie pro Woche genau CHF \(3400\) ein?', r'CHF \(10\) oder CHF \(17\)', r'Der Preis ist \(12 + x\), die Anzahl Gäste \(300 - 20x\):\[ (12 + x)(300 - 20x) = 3400 \]\[ 3600 + 60x - 20x^2 = 3400 \]\[ x^2 - 3x - 10 = 0 \]\[ (x + 2)(x - 5) = 0 \]Die Preise sind \(12 - 2 = 10\) und \(12 + 5 = 17\). Probe: \(10 \cdot 340 = 3400\) und \(17 \cdot 200 = 3400\)',
    "tuple(12 + z for z in los('(12+x)*(300-20*x)', '3400'))", werte=dict(x=['-2', '5'])),
  t(r'Bei welchen Preisen sind die Einnahmen mindestens so hoch wie heute?', r'von CHF \(12\) bis CHF \(15\)', r'Heute sind es \(12 \cdot 300 = 3600\) Franken:\[ 3600 + 60x - 20x^2 \geq 3600 \]\[ 60x - 20x^2 \geq 0 \]\[ 20x(3 - x) \geq 0 \]Das Produkt ist zwischen den Nullstellen \(0\) und \(3\) positiv, also gilt \(0 \leq x \leq 3\). Der Preis liegt zwischen \(12\) und \(15\) Franken.', "(12 + los('(12+x)*(300-20*x)', '3600')[0], 12 + los('(12+x)*(300-20*x)', '3600')[1], w('(12+x)*(300-20*x) > 3600', 1))", werte=dict(x=['0', '3', '1'])),
  t(r'Kann die Halle in diesem Modell CHF \(3700\) pro Woche einnehmen? Begründe mit der Diskriminante.', r'Nein, \(\mathbb{L} = \{\,\}\), denn \(D = -11\) ist negativ.', r'\[ 3600 + 60x - 20x^2 = 3700 \]\[ 20x^2 - 60x + 100 = 0 \]\[ x^2 - 3x + 5 = 0 \]\[ D = 9 - 20 = -11 \]Die Diskriminante ist negativ. Es gibt keinen Preis mit diesen Einnahmen.', "(menge(*los('(12+x)*(300-20*x)', '3700')), (-3)**2 - 4*1*5)", werte=dict(D='-11')),
 ]),

 dict(id='a7', kompetenz='2.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Zweimal verdünnen', rechner=False, lernen='p12',
  auftrag=r'In einem Gefäss sind \(200\text{ ml}\) Salzlösung mit \(6\,\%\) Salz. Eine Laborantin entnimmt \(x\) Milliliter, ersetzt sie durch Wasser und mischt gut. Dann macht sie dasselbe noch einmal mit der gleichen Menge \(x\).', teile=[
  t(r'Wie viel Prozent Salz enthält die Lösung nach dem ersten Mal? Gib einen Term in \(x\) an.', r'\(6\left(1 - \frac{x}{200}\right)\) Prozent', r'Entnommen wird der Anteil \(\frac{x}{200}\) der Lösung und damit auch des Salzes. Es bleibt der Anteil \(1 - \frac{x}{200}\). Das Volumen ist nach dem Auffüllen wieder gleich, also sinkt der Salzgehalt mit demselben Faktor.', "(200 - x)*6/200", terme=False),
  t(r'Am Schluss enthält die Lösung noch \(3.84\,\%\) Salz. Wie gross war \(x\)?', r'\(x = 40\) (in Millilitern)', r'Beim zweiten Mal kommt derselbe Faktor nochmals dazu:\[ 6\left(1 - \frac{x}{200}\right)^2 = 3.84 \]\[ \left(1 - \frac{x}{200}\right)^2 = 0.64 \]\[ 1 - \frac{x}{200} = \pm 0.8 \]Mit Plus: \(\frac{x}{200} = 0.2\), also \(x = 40\). Mit Minus ergäbe sich \(x = 360\). So viel ist gar nicht im Gefäss.',
    "los('6*(1 - x/200)**2', '3.84', 0, 200, fein=4)[0]", werte=dict(x=['40', '360'])),
 ]),
]

for _a, _b in (('§A', len(AUFGABEN)), ('§T', sum(len(a['teile']) for a in AUFGABEN))):
    SEITE['lead'] = SEITE['lead'].replace(_a, str(_b))
