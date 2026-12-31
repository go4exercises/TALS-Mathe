r"""Lernpfad 3.4 Exponential- und Logarithmusfunktionen (Schwerpunktfach): Graphen, Wachstum, Zerfall und Sättigung, e-Funktion, Umkehrfunktion.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Logarithmengesetze an Termen gehören zu 1.3, Exponential- und Logarithmusgleichungen ohne Funktion zu 2.2, Transformationen
beliebiger Funktionen zu 3.1, die Umkehrung von Potenz- und Wurzelfunktionen zu 3.2. Extremstellen ohne Ableitung: mit der Tabellenfunktion.

HILFEN    nst(f, a, b) Nullstelle durch Halbieren; inv(f, a, b, y) Umkehrfunktion einer monotonen Funktion ohne die gesuchte Gleichung;
          modell(Punkte) lineare oder exponentielle Funktion durch alle Punkte; hoch(f, a, b) höchster Punkt auf einem Raster;
          graph_zu(Bilder, f) und zeichen(f) lesen die Zuordnungen aus den gezeichneten Funktionen ab.
"""
import math
from math import e, exp, log

from lernpfad_bild import BLAU, GITTER, GRAU, GRUEN, ORANGE, SCHWARZ, figur, graph_frei, kreis, name, ruecke, schrift, strecke, tabelle, tafel

SEITE = dict(datei='lernpfade/exponential-logarithmusfunktionen.html', nr='3.4', titel='Exponential- und Logarithmusfunktionen', matrix='s3', nav='s3-4a',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Graphen der Exponentialfunktion über Wachstum, Zerfall und Sättigung bis zur '
                  'Logarithmusfunktion. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Mit Potenzen und Logarithmen rechnen, zum Beispiel \(8^{\frac{2}{3}} = 4\) und \(\log_3\left(\frac{1}{9}\right) = -2\), und Graphen '
                       r'verschieben und strecken.',
             vorlink=[('Präsentation Logarithmen', 'praesentationen/logarithmen.html'),
                      ('Themenseite Funktionen und Transformationen', 'schwerpunkt/s3-1-grundlagen.html')],
             kurz=['Graphen der Exponentialfunktionen', 'Wachstum, Zerfall und Sättigung', 'e-Funktion und Basiswechsel', 'Logarithmusfunktion'],
             anwendung='Hier sind die vier Kompetenzen gemischt. Entscheide selbst, welches Modell passt und welche Grösse gesucht ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[57, 88, 32, 46], vertiefung=[9, 14, 14, 22], zusatz=[0, 8, 0, 10], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.4-1'): 28, ('kern', '3.4-2'): 34, ('kern', '3.4-3'): 12, ('kern', '3.4-4'): 19,
          ('vertiefung', '3.4-1'): 2, ('vertiefung', '3.4-2'): 4, ('vertiefung', '3.4-3'): 3, ('vertiefung', '3.4-4'): 6,
          ('zusatz', '3.4-2'): 2, ('zusatz', '3.4-4'): 2, ('anwendung', ''): 11}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/exponential-logarithmusfunktionen.html#thema={n}') for n in range(1, 14)}
TAB = 'Tabellenfunktion: Taste <b>table</b>, den Term bei f(x)= eintippen.'


def t(text, resultat, loesung, pruefung, werte=None, f=None, g=None, y=None, x=None, **mehr):
    """Teilaufgabe; f, g und y sind Terme in x, x die Zahlen, die im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g)) if s})
    if y:
        w['y'] = y
    if x is not None:
        w['x'] = [str(z) for z in x] + ['x']
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def nst(f, a, b):
    """Nullstelle einer stetigen Funktion mit Vorzeichenwechsel auf [a; b], durch Halbieren."""
    assert f(a) * f(b) <= 0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
    return round(b, 12)


def inv(f, a, b, y):
    """Umkehrfunktion der monotonen Funktion f auf [a; b] an der Stelle y."""
    steigt = f(b) > f(a)
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if (f(m) < y) == steigt else (a, m)
    return (a + b) / 2


def modell(*p):
    """Funktion durch alle Punkte: linear oder k · a^x, was von beidem passt."""
    (x0, y0), (x1, y1) = p[:2]
    lin = lambda x: y0 + (y1 - y0) / (x1 - x0) * (x - x0)
    ex = lambda x: y0 * (y1 / y0) ** ((x - x0) / (x1 - x0))
    passt = [f for f in (lin, ex) if all(abs(f(x) - y) < 1e-9 for x, y in p)]
    assert len(passt) == 1
    return passt[0]


def hoch(f, a, b, schritt=0.1):
    """Stelle und Wert des grössten Tabellenwerts."""
    n = round((b - a) / schritt)
    x = max((round(a + schritt * i, 6) for i in range(n + 1)), key=f)
    return x, f(x)


def graph_zu(bilder, f, xs=(-1.7, -0.9, -0.4, 0.3, 0.6, 1.6)):
    """Welcher gezeichnete Graph gehört zu f? Er muss an allen Stellen übereinstimmen und an denselben Stellen fehlen."""
    def w(g, x):
        try:
            return round(g(x), 9)
        except ValueError:
            return None
    passt = [k for k, g in bilder.items() if all(w(g, x) == w(f, x) for x in xs)]
    assert len(passt) == 1
    return 'Graph ' + passt[0]


def zeichen(f):
    """Vorzeichen von a, b und c in y = a · e^(bx) + c, aus dem Verlauf der gezeichneten Funktion."""
    links = abs(f(-30) - f(-31)) < 1e-6                                       # links flach: der Exponent wächst nach rechts
    c = f(-60) if links else f(60)
    z = lambda x: r'\gt' if x > 0 else r'\lt'
    return rf'\(a {z(f(0) - c)} 0\), \(b {z(1 if links else -1)} 0\), \(c {z(c)} 0\)'


HILFEN = dict(nst=nst, inv=inv, modell=modell, hoch=hoch, graph_zu=graph_zu, zeichen=zeichen)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
A3 = dict(A=lambda x: 2.5 ** x, B=lambda x: 2 ** (x / 2), C=lambda x: (5 / 7) ** x, D=lambda x: 4 ** -x, E=lambda x: -4 ** x)
BILD3 = graph_frei('Fünf Exponentialkurven durch die y-Achse: A steigt steil, B steigt flach, C fällt flach, D fällt steil, alle vier schneiden sie bei 1. '
                   'E liegt unter der x-Achse, schneidet die y-Achse bei −1 und fällt steil.', (-4, 4, -4, 5), [
                       dict(f=A3['A'], name='A', bei=1.45, dx=-14, dy=6), dict(f=A3['B'], name='B', bei=3.2, dx=0, dy=-9),
                       dict(f=A3['C'], name='C', bei=-3.2, dx=0, dy=-9), dict(f=A3['D'], name='D', bei=-1, dx=-13, dy=6),
                       dict(f=A3['E'], name='E', bei=0.8, dx=14, dy=4)], einheit=(34, 24), text=(2, 2))
BILD6 = tafel([
    ('Graph A', graph_frei('Fallende Kurve durch (−1 | 6) und (0 | 2), sie nähert sich rechts der x-Achse.', (-3, 3, -1, 7), [lambda x: 2 * 3 ** -x],
                           [(-1, 6), (0, 2)], einheit=(26, 20))),
    ('Graph B', graph_frei('Fallende Kurve durch (0 | 2) und (1 | −1), links nähert sie sich der gestrichelten Geraden auf der Höhe 5.', (-3, 3, -3, 6),
                           [lambda x: 5 - 3 * 2 ** x], [(0, 2), (1, -1)], waag=[5], einheit=(26, 18))),
    ('Graph C', graph_frei('Fallende Kurve durch (1 | 1), rechts nähert sie sich der gestrichelten Geraden auf der Höhe −3.', (-1, 5, -4, 5),
                           [lambda x: 0.5 ** (x - 3) - 3], [(1, 1)], waag=[-3], einheit=(26, 18)))], spalten=3, breit=170)
BILD8A = ruecke(graph_frei('Fallende Kurve durch P(0 | 4) und Q(2 | 1), sie nähert sich rechts der x-Achse.', (-2, 5, -1, 8), [lambda x: 4 * 0.5 ** x],
                    [dict(x=0, y=4, name='P', dx=16, dy=3), dict(x=2, y=1, name='Q')], einheit=(30, 20)), y4=None)
BILD8B = ruecke(graph_frei('Steigende Kurve durch (−2 | 0) und (0 | 3), links nähert sie sich der gestrichelten Geraden auf der Höhe −1.', (-5, 2, -2, 8),
                    [lambda x: 2 ** (x + 2) - 1, dict(f=lambda x: -1, farbe=GRAU, art='6 4', name='y = −1', bei=-3.5, dx=0, dy=17)], [dict(x=0, y=3, name='S', index='y', dx=15, dy=10), dict(x=-2, y=0, name='S', index='x', dx=-10, dy=-9)], einheit=(30, 20)), y3=None)
LERN = lambda x: 60 - 40 * 0.5 ** (x / 5)
BILD_LERN = graph_frei('Steigende, immer flachere Kurve durch (0 | 20), (5 | 40) und (10 | 50), sie nähert sich der gestrichelten Geraden auf der Höhe 60.',
                       (0, 25, 0, 70), [dict(f=LERN, von=0)], [(0, 20), (5, 40), (10, 50)], schritt=(5, 10), einheit=(11, 2.6), waag=[60], achsen=('t', 'f'))
A27 = dict(A=lambda x: 4 - 3 * exp(-0.7 * x), B=lambda x: 4 * exp(-0.8 * x) - 2, C=lambda x: 3 - exp(0.6 * x))
BILD27 = tafel([(f'Graph {k}', graph_frei(alt, (-3, 4, -3, 5), [A27[k]], waag=[w], einheit=(22, 18), zahlen=False)) for k, alt, w in (
    ('A', 'Steigende Kurve, die sich rechts von unten einer Geraden über der x-Achse nähert.', 4),
    ('B', 'Fallende Kurve, die sich rechts von oben einer Geraden unter der x-Achse nähert.', -2),
    ('C', 'Fallende Kurve, die sich links von unten einer Geraden über der x-Achse nähert.', 3))], spalten=3, breit=170)
BILD30 = graph_frei('Fallende Kurve f durch (0 | 3), (1 | 2) und (2 | 0) unter der Geraden y = 4. An der Geraden y = x gespiegelt der Graph der Umkehrfunktion durch '
                    '(3 | 0), (2 | 1) und (0 | 2), links von der Geraden x = 4.', (-4, 6, -4, 6), [
                        dict(f=lambda x: 4 - 2 ** x, name='f', bei=2.6, dx=-14, dy=6), dict(f=lambda x: math.log2(4 - x), name='f', hoch='−1', bei=-3, dx=0, dy=20, farbe=GRUEN),
                        dict(f=lambda x: x, farbe=GRAU, art='3 4', name='y = x', bei=-3, dx=30, dy=6)], [(0, 3), (1, 2), (2, 0), dict(x=3, y=0, farbe=GRUEN), dict(x=2, y=1, farbe=GRUEN), dict(x=0, y=2, farbe=GRUEN)],
                    waag=[(4, 'y = 4')], senk=[(4, 'x = 4')], einheit=(25, 25))
BILD_E1 = ruecke(graph_frei('Steigende Kurve über der x-Achse durch P(−2 | 0.37), Q(0 | 1) und R(2 | 2.72).', (-5, 4, -1, 6), [lambda x: exp(x / 2)],
                     [dict(x=-2, y=exp(-1), name='P'), dict(x=0, y=1, name='Q', dx=-16), dict(x=2, y=e, name='R', dx=-16)], einheit=(28, 28)), y1=None)
BILD_E2 = ruecke(graph_frei('Steigende, immer flachere Kurve durch (−1.1 | 0) und (0 | 2), rechts nähert sie sich der gestrichelten Geraden auf der Höhe 3.', (-3, 5, -3, 4),
                     [lambda x: 3 - exp(-x)], [dict(x=0, y=2, name='S', index='y', dx=16, dy=12), dict(x=-log(3), y=0, name='S', index='x', dx=-14, dy=-8)], waag=[(3, 'y = 3')], einheit=(28, 28)), xm1=(11, 0), y2=None)
A31 = dict(A=lambda x: log(x) + 2, B=lambda x: log(-x), C=lambda x: log(x + 2), D=lambda x: -log(x), E=lambda x: -log(-x))
BILD31 = tafel([(f'Graph {k}', graph_frei(alt, (-4, 4, -3, 4), [dict(f=A31[k], von=von, bis=bis)], einheit=(19, 19), text=(2, 2))) for k, von, bis, alt in (
    ('A', exp(-5), 4, 'Steigende Kurve rechts der y-Achse, sie geht durch (1 | 2).'), ('B', -4, -exp(-3), 'Fallende Kurve links der y-Achse, sie geht durch (−1 | 0).'),
    ('C', exp(-3) - 2, 4, 'Steigende Kurve ab x = −2, sie geht durch (−1 | 0).'), ('D', exp(-4), 4, 'Fallende Kurve rechts der y-Achse, sie geht durch (1 | 0).'),
    ('E', -4, -exp(-4), 'Steigende Kurve links der y-Achse, sie geht durch (−1 | 0).'))], spalten=3, breit=170)
BILD_Z2 = graph_frei('Bogen zwischen der y-Achse und der gestrichelten Geraden x = 8, höchster Punkt (4 | 4), an beiden Rändern fällt er steil ab.', (-1, 9, -4, 5),
                     [dict(f=lambda x: math.log2(8 * x - x * x), von=0.001, bis=7.999)], [dict(x=4, y=4, name='H', dx=0, dy=-10)], senk=[8], einheit=(30, 22))
LUFT = lambda x: 1000 * 10 ** (-x / 4)


def halblog():
    """Hochachse logarithmisch geteilt: 1 bis 1000, horizontal 0 bis 12 Stunden."""
    X, Y = (lambda x: 48 + 24 * x), (lambda y: 24 + 62 * (3 - math.log10(y)))
    s = [strecke(X(0), Y(n * 10 ** d), X(12), Y(n * 10 ** d), '#b9b4a8' if n == 1 else GITTER, 1.2 if n == 1 else 0.8) for d in range(3) for n in range(1, 10)]
    s += [strecke(X(0), Y(1000), X(12), Y(1000), '#b9b4a8', 1.2)] + [strecke(X(x), Y(1000), X(x), Y(1), GITTER, 1) for x in range(0, 13, 2)]
    s += [strecke(X(0), Y(1), X(0), 8, SCHWARZ, 1.3, pfeil=True), strecke(X(0), Y(1), X(12) + 14, Y(1), SCHWARZ, 1.3, pfeil=True)]
    s += [schrift(X(0) - 6, Y(10 ** d) + 4, 10 ** d, groesse=13, anker='end') for d in range(4)] + [schrift(X(x), Y(1) + 17, x, groesse=13) for x in range(0, 13, 2)]
    s += [strecke(X(0), Y(LUFT(0)), X(12), Y(LUFT(12)), BLAU, 2.4)] + [kreis(X(x), Y(LUFT(x)), 4, ORANGE, 1, ORANGE) for x in (4, 8)]
    return figur('Achsenkreuz mit logarithmisch geteilter Hochachse von 1 bis 1000. Eine Gerade fällt von 1000 bei t = 0 durch die Punkte (4 | 100) und (8 | 10) auf 1 bei t = 12.',
                 360, 240, *s, name(X(12) + 12, Y(1) + 18, 't'), name(X(0) + 14, 16, 'L'))


AUFGABEN = [

 # ══ 3.4-1 Graphen der Exponentialfunktionen: Kern ═════════════════════════════════════════════════
 dict(id='k1', kompetenz='3.4-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p2', lang=True,
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Der Graph von \(y = 7^x\) liegt überall über der \(x\)-Achse, auch weit links.', 'Richtig',
    r'Eine Potenz mit positiver Basis ist immer positiv. Links werden die Werte nur sehr klein, zum Beispiel \(7^{-2} = \frac{1}{49}\).', 'all(7**k > 0 for k in range(-90, 9))'),
  t(r'Der Graph von \(y = 4^x\) liegt überall über dem Graphen von \(y = 2^x\).', 'Falsch',
    r'Das stimmt nur für \(x \gt 0\). Bei \(x = -1\) ist es umgekehrt: \(4^{-1} = \frac{1}{4}\) ist kleiner als \(2^{-1} = \frac{1}{2}\). Bei \(x = 0\) haben beide den Wert \(1\).',
    'all(4**k > 2**k for k in range(-9, 9))'),
  t(r'Die Graphen von \(y = 1.25^x\) und \(y = 0.8^x\) sind Spiegelbilder an der \(y\)-Achse.', 'Richtig',
    r'Die Basen sind Kehrwerte: \(\frac{1}{1.25} = \frac{100}{125} = 0.8\). Darum ist \(0.8^x = 1.25^{-x}\).', 'gleich(0.8**x, 1.25**(-x))'),
  t(r'Verdoppelt man \(x\), so verdoppelt sich auch der Funktionswert von \(y = 5^x\).', 'Falsch',
    r'Der Funktionswert wird quadriert: \(5^{2x} = \left(5^x\right)^2\). Beispiel: \(5^1 = 5\), aber \(5^2 = 25\) und nicht \(10\).', 'gleich(5**(2*x), 2*5**x)'),
 ]),

 dict(id='k2', kompetenz='3.4-1', stufe='kern', titel='Startwert und Basis', rechner=False, lernen='p2',
  auftrag=r'Schreib in der Form \(y = k \cdot a^x\).', teile=[
  t(r'\(y = 5^{2 - x}\)', r'\(y = 25 \cdot \left(\frac{1}{5}\right)^x\)', r'Eine Differenz im Exponenten gehört zu einem Quotienten:\[ 5^{2 - x} = \frac{5^2}{5^x} = 25 \cdot \frac{1}{5^x} \]'
    r'\(\frac{1}{5^x}\) ist \(\left(\frac{1}{5}\right)^x\). Der Startwert ist \(25\), die Basis \(\frac{1}{5}\).', '5**(2 - x)', y='5**(2 - x)'),
  t(r'\(y = \frac{4^{x + 1}}{8 \cdot 8^x}\)', r'\(y = \frac{1}{2} \cdot \left(\frac{1}{2}\right)^x\)', r'Zuerst den Zähler zerlegen, dann die Zahlen und die Potenzen getrennt kürzen:\[ \frac{4 \cdot 4^x}{8 \cdot 8^x} = \frac{4}{8} \cdot \left(\frac{4}{8}\right)^x \]'
    r'\[ \frac{1}{2} \cdot \left(\frac{1}{2}\right)^x \]Auch \(\left(\frac{1}{2}\right)^{x + 1}\) ist richtig, aber nicht in der verlangten Form.', '4**(x + 1)/(8*8**x)', y='4**(x + 1)/(8*8**x)'),
 ]),

 dict(id='k3', kompetenz='3.4-1', stufe='kern', titel='Zuordnen: Welcher Graph?', rechner=False, lernen='p2', bild=BILD3,
  auftrag='Welcher Graph gehört zur Gleichung? Ein Graph bleibt übrig.', auswahl=[f'Graph {k}' for k in A3], teile=[
  t(r'\(y = 2.5^x\)', 'Graph A', r'Die Basis ist grösser als \(1\), der Graph steigt. Bei \(x = 1\) hat er den Wert \(2.5\).', 'graph_zu(A3, lambda x: 2.5**x)', werte=dict(y='2.5**x')),
  t(r'\(y = \left(\frac{5}{7}\right)^x\)', 'Graph C', r'Die Basis liegt zwischen \(0\) und \(1\), der Graph fällt. Er fällt langsam, denn \(\frac{5}{7} \approx 0.71\) liegt näher bei \(1\) als \(\frac{1}{4}\).', 'graph_zu(A3, lambda x: (5/7)**x)', werte=dict(y='(5/7)**x')),
  t(r'\(y = 2^{\frac{x}{2}}\)', 'Graph B', r'\(2^{\frac{x}{2}} = \left(\sqrt{2}\right)^x\), die Basis ist \(\sqrt{2} \approx 1.41\). Der Graph steigt, aber weniger steil als \(2.5^x\). Kontrolle: Bei \(x = 2\) ist der Wert \(2\).', 'graph_zu(A3, lambda x: 2**(x/2))', werte=dict(y='2**(x/2)')),
  t(r'\(y = 4^{-x}\)', 'Graph D', r'Das Minus steht im Exponenten: \(4^{-x} = \left(\frac{1}{4}\right)^x\). Der Graph fällt und bleibt über der \(x\)-Achse. Graph E gehört zu \(-4^x\), dort steht das Minus vor der Potenz.', 'graph_zu(A3, lambda x: 4**(-x))', werte=dict(y='4**(-x)')),
 ]),

 dict(id='k4', kompetenz='3.4-1', stufe='kern', titel='Basis gesucht', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag=r'Von der Funktion \(f(x) = a^x\) ist eine Eigenschaft bekannt. Bestimme die Basis \(a\) exakt.', teile=[
  t(r'Der Graph geht durch \(P(3 \mid 0.027)\).', r'\(a = 0.3\)', r'Den Punkt einsetzen:\[ a^3 = 0.027 \]\[ a = \sqrt[3]{0.027} = 0.3 \]', 'wurzel(3, 0.027)', werte=dict(P='punkt(3, 0.027)')),
  t(r'Immer wenn \(x\) um \(6\) zunimmt, wird der Funktionswert \(27\)-mal so gross.', r'\(a = \sqrt{3}\)', r'Sechs Schritte um \(1\) multiplizieren den Wert sechsmal mit \(a\):\[ a^6 = 27 = 3^3 \]\[ a = 3^{\frac{3}{6}} = \sqrt{3} \]Die Basis ist positiv, darum fällt \(-\sqrt{3}\) weg.', 'wurzel(6, 27)'),
 ]),

 dict(id='k5', kompetenz='3.4-1', stufe='kern', titel='Zuordnen: Beschreibung und Term', rechner=False, lernen='p7', lang=True,
  auftrag='Welcher Funktionsterm passt zur Beschreibung? Zwei Terme bleiben übrig.',
  auswahl=[r'\(4 \cdot 1.5^x\)', r'\(1.5^{x - 4}\)', r'\(1.5^x + 4\)', r'\(4 \cdot 0.85^x\)', r'\(4 \cdot 0.15^x\)', r'\(1.5^{4x}\)'], teile=[
  t(r'Der Graph entsteht aus dem Graphen von \(1.5^x\) durch Verschieben um \(4\) nach rechts.', r'\(1.5^{x - 4}\)', r'Nach rechts verschieben heisst: \(x\) durch \(x - 4\) ersetzen. Kontrolle: Der Punkt \((0 \mid 1)\) wandert nach \((4 \mid 1)\), und \(1.5^{4 - 4} = 1\).', '1.5**(x - 4)', terme=False),
  t(r'Bei jedem Schritt um \(1\) nach rechts wird der Wert um \(15\,\%\) kleiner.', r'\(4 \cdot 0.85^x\)', r'Es bleiben \(85\,\%\), der Faktor ist \(1 - 0.15 = 0.85\). Mit dem Faktor \(0.15\) blieben nur \(15\,\%\) übrig.', '4*(1 - 0.15)**x', terme=False),
  t(r'Der Wert ist zuerst \(4\) (bei \(x = 0\)) und wächst bei jedem Schritt um \(1\) auf das Anderthalbfache.', r'\(4 \cdot 1.5^x\)', r'Startwert \(4\), Faktor \(1.5\) je Schritt.', '4*1.5**x', terme=False),
  t(r'Der Graph nähert sich weit links der Höhe \(4\).', r'\(1.5^x + 4\)', r'\(1.5^x\) nähert sich links der \(0\), also nähert sich \(1.5^x + 4\) der Höhe \(4\). Bei allen anderen Termen ist die \(x\)-Achse Asymptote.', '1.5**x + 4', terme=False),
 ]),

 dict(id='k6', kompetenz='3.4-1', stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p7', lang=True, terme=False, bild=BILD6,
  auftrag='Bestimme die Gleichung in der angegebenen Form. Die markierten Punkte und die gestrichelten Geraden haben ganzzahlige Koordinaten.', teile=[
  t(r'Graph A: \(y = k \cdot a^x\)', r'\(y = 2 \cdot \left(\frac{1}{3}\right)^x\)', r'Bei \(x = 0\) steht der Startwert: \(k = 2\). Von \((-1 \mid 6)\) zu \((0 \mid 2)\) geht es einen Schritt nach rechts, der Wert wird mit \(\frac{2}{6} = \frac{1}{3}\) multipliziert. Also \(a = \frac{1}{3}\).',
    'modell((-1, 6), (0, 2), (1, 2/3))(x)', werte=dict(k='2', a='1/3'), y='2*3**(-x)'),
  t(r'Graph B: \(y = k \cdot 2^x + v\)', r'\(y = -3 \cdot 2^x + 5\)', r'Die Asymptote liegt auf der Höhe \(5\), also \(v = 5\). Den Punkt \((0 \mid 2)\) einsetzen:\[ 2 = k \cdot 2^0 + 5 \]\[ k = -3 \]Kontrolle bei \(x = 1\): \(-3 \cdot 2 + 5 = -1\)',
    '(2 - 5)/2**0*2**x + 5', werte=dict(k='-3', v='5'), y='5 - 3*2**x'),
  t(r'Graph C: \(y = \left(\frac{1}{2}\right)^{x - u} + v\)', r'\(y = \left(\frac{1}{2}\right)^{x - 3} - 3\)', r'Die Asymptote liegt auf der Höhe \(-3\), also \(v = -3\). Den Punkt \((1 \mid 1)\) einsetzen:\[ 1 = \left(\frac{1}{2}\right)^{1 - u} - 3 \]\[ \left(\frac{1}{2}\right)^{1 - u} = 4 = \left(\frac{1}{2}\right)^{-2} \]\[ 1 - u = -2 \]\[ u = 3 \]',
    '0.5**(x - nst(lambda u: 0.5**(1 - u) - 3 - 1, -9, 9)) - 3', werte=dict(u='3', v='-3'), y='0.5**(x - 3) - 3'),
 ]),

 dict(id='k7', kompetenz='3.4-1', stufe='kern', titel='Achsen, Asymptote und Wertemenge', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Berechne die Schnittpunkte \(S_y\) mit der \(y\)-Achse und \(S_x\) mit der \(x\)-Achse, sofern es sie gibt. Gib auch die Asymptote und die Wertemenge an.', teile=[
  t(r'\(f(x) = 2 \cdot 3^x - 18\)', r'\(S_y(0 \mid -16)\), \(S_x(2 \mid 0)\), Asymptote \(y = -18\), Wertemenge \(\left]-18; +\infty\right[\)', r'\(f(0) = 2 \cdot 1 - 18 = -16\)<br>\(f(x) = 0\) nach der Potenz auflösen:\[ 2 \cdot 3^x = 18 \]\[ 3^x = 9 \]\[ x = 2 \]Links nähert sich \(2 \cdot 3^x\) der \(0\). Der Graph nähert sich also der Geraden \(y = -18\) und liegt ganz über ihr.',
    '(punkt(0, 2*3**0 - 18), punkt(nst(lambda x: 2*3**x - 18, 0, 5), 0), 2*3**-99 - 18, bereich("x > -18"))', f='2*3**x - 18', x=[2]),
  t(r'\(f(x) = 8 - \left(\frac{1}{2}\right)^x\)', r'\(S_y(0 \mid 7)\), \(S_x(-3 \mid 0)\), Asymptote \(y = 8\), Wertemenge \(\left]-\infty; 8\right[\)', r'\(f(0) = 8 - 1 = 7\)<br>\(f(x) = 0\):\[ \left(\frac{1}{2}\right)^x = 8 \]\[ 2^{-x} = 2^3 \]\[ x = -3 \]Rechts nähert sich \(\left(\frac{1}{2}\right)^x\) der \(0\), der Graph also der Geraden \(y = 8\). Er liegt ganz unter ihr.',
    '(punkt(0, 8 - 0.5**0), punkt(nst(lambda x: 8 - 0.5**x, -9, 9), 0), 8 - 0.5**99, bereich("x < 8"))', f='8 - 0.5**x', x=[-3]),
  t(r'\(f(x) = 5 \cdot 2^{-x} + 1\)', r'\(S_y(0 \mid 6)\), Asymptote \(y = 1\), Wertemenge \(\left]1; +\infty\right[\), kein Schnittpunkt mit der \(x\)-Achse', r'\(f(0) = 5 \cdot 1 + 1 = 6\)<br>Für einen Schnittpunkt mit der \(x\)-Achse müsste \(2^{-x}\) den Wert \(-\frac{1}{5}\) haben. Eine Potenz mit positiver Basis ist aber nie negativ. Der ganze Graph liegt über seiner Asymptote \(y = 1\).',
    '(punkt(0, 5*2**0 + 1), 5*2**-99 + 1, bereich("x > 1"), all(5*2**(-k) + 1 > 0 for k in range(-99, 99)))', f='5*2**(-x) + 1'),
 ]),

 dict(id='k8', kompetenz='3.4-1', stufe='kern', titel='Skizzieren', rechner=False, lernen='p7', karo=75, lang=True, terme=False,
  auftrag='Skizziere den Graphen. Beschrifte die Achsen und berechne die verlangten Punkte.', teile=[
  t(r'\(f(x) = 4 \cdot \left(\frac{1}{2}\right)^x\) mit den Punkten \(P\) bei \(x = 0\) und \(Q\) bei \(x = 2\)', r'\(P(0 \mid 4)\) und \(Q(2 \mid 1)\)' + BILD8A,
    r'\(f(0) = 4\) und \(f(2) = 4 \cdot \frac{1}{4} = 1\). Dazu passen \(f(1) = 2\) und \(f(-1) = 8\): Bei jedem Schritt nach rechts halbiert sich der Wert. Die \(x\)-Achse ist Asymptote, der Graph erreicht sie nicht.',
    '(punkt(0, 4*0.5**0), punkt(2, 4*0.5**2))', f='4*0.5**x', x=[0, 2], platz=0),
  t(r'\(f(x) = 2^{x + 2} - 1\) mit Asymptote und den Schnittpunkten \(S_y\) und \(S_x\) mit den Achsen', r'\(S_y(0 \mid 3)\), \(S_x(-2 \mid 0)\), Asymptote \(y = -1\)' + BILD8B,
    r'\(f(0) = 2^2 - 1 = 3\)<br>\(f(x) = 0\): \(2^{x + 2} = 1 = 2^0\), also \(x = -2\). Zuerst die Asymptote auf der Höhe \(-1\) zeichnen, dann die Kurve: Links schmiegt sie sich an, rechts steigt sie immer steiler. Ein weiterer Punkt ist \((1 \mid 7)\).',
    '(punkt(0, 2**2 - 1), punkt(nst(lambda x: 2**(x + 2) - 1, -5, 5), 0), 2**-99 - 1)', f='2**(x + 2) - 1', x=[-2], platz=20),
 ]),

 dict(id='k9', kompetenz='3.4-1', stufe='kern', titel='Lücken füllen', rechner=False, lernen='p7', terme=False,
  auftrag=r'Links und rechts steht dieselbe Funktion. Welche Zahl gehört in die Lücke \(\square\)?', teile=[
  t(r'\(2^{x + \square} = 32 \cdot 2^x\)', r'\(5\)', r'Eine Summe im Exponenten gehört zu einem Produkt:\[ 32 \cdot 2^x = 2^5 \cdot 2^x = 2^{x + 5} \]In \(y\)-Richtung mit dem Faktor \(32\) strecken ist hier dasselbe, wie um \(5\) nach links verschieben.', 'log(2, 32)'),
  t(r'\(32^{\square \cdot x} = 8^x\)', r'\(\frac{3}{5}\)', r'Beide Seiten als Potenz von \(2\):\[ 8^x = 2^{3x} = 2^{5 \cdot \frac{3}{5}x} = 32^{\frac{3}{5}x} \]Der Faktor im Exponenten wechselt nur die Basis.', 'log(32, 8)'),
 ]),

 dict(id='k10', kompetenz='3.4-1', stufe='kern', titel='Zwei Punkte', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag=r'Der Graph geht durch \(P\) und \(Q\). Bestimme die Gleichung.', teile=[
  t(r'\(y = k \cdot a^x\) mit \(P(1 \mid 18)\) und \(Q\left(4 \mid \frac{2}{3}\right)\)', r'\(y = 54 \cdot \left(\frac{1}{3}\right)^x\)', r'Beide Punkte einsetzen:\[ k \cdot a = 18 \]\[ k \cdot a^4 = \frac{2}{3} \]Die zweite Gleichung durch die erste teilen, \(k\) fällt weg:\[ a^3 = \frac{2}{3} : 18 = \frac{1}{27} \]\[ a = \frac{1}{3} \]\[ k = 18 : \frac{1}{3} = 54 \]',
    '18*((2/3)/18)**((x - 1)/3)', werte=dict(k='54', a='1/3'), y='54*3**(-x)'),
  t(r'\(y = k \cdot 2^{b \cdot x}\) mit \(P(1 \mid 20)\) und \(Q(4 \mid 2.5)\)', r'\(y = 40 \cdot 2^{-x}\)', r'Beide Punkte einsetzen und die Gleichungen teilen:\[ \frac{k \cdot 2^{4b}}{k \cdot 2^b} = \frac{2.5}{20} \]\[ 2^{3b} = \frac{1}{8} = 2^{-3} \]\[ b = -1 \]Mit dem Punkt \(P\) folgt:\[ k \cdot 2^{-1} = 20 \]\[ k = 40 \]',
    '20*(2.5/20)**((x - 1)/3)', werte=dict(k='40', b='-1'), y='40*2**(-x)'),
 ]),

 # ══ 3.4-2 Wachstum, Zerfall und Sättigung: Kern ═══════════════════════════════════════════════════
 dict(id='k11', kompetenz='3.4-2', stufe='kern', titel='Was steckt hinter der Tabelle?', rechner=False, lernen='p1', lang=True, terme=False,
  auftrag='Zu jeder Tabelle gehört eine lineare oder eine exponentielle Funktion. Entscheide und gib die Gleichung an.', teile=[
  t(tabelle(['0', '1', '2', '3'], ['20', '26', '32', '38']), r'Linear: \(y = 20 + 6x\)', r'In jedem Schritt kommt derselbe Summand \(6\) dazu. Die Quotienten sind verschieden: \(\frac{26}{20} = 1.3\), aber \(\frac{32}{26} \approx 1.23\).', 'modell((0, 20), (1, 26), (2, 32), (3, 38))(x)', y='20 + 6*x'),
  t(tabelle(['0', '1', '2', '3'], ['64', '48', '36', '27']), r'Exponentiell: \(y = 64 \cdot 0.75^x\)', r'Die Differenzen sind verschieden: \(-16\), \(-12\), \(-9\). Der Quotient ist immer gleich:\[ \frac{48}{64} = \frac{36}{48} = \frac{27}{36} = 0.75 \]', 'modell((0, 64), (1, 48), (2, 36), (3, 27))(x)', y='64*0.75**x'),
  t(tabelle(['0', '2', '6'], ['5', '20', '320']), r'Exponentiell: \(y = 5 \cdot 2^x\)', r'Achtung, die Schritte sind verschieden lang. Von \(0\) bis \(2\) ist der Faktor \(4\), also gehört zu einem Schritt der Faktor \(\sqrt{4} = 2\). Kontrolle von \(2\) bis \(6\), das sind vier Schritte:\[ 20 \cdot 2^4 = 320 \]Linear passt nicht: Bei gleichem Zuwachs von \(7.5\) je Schritt wären es bei \(x = 6\) nur \(50\).', 'modell((0, 5), (2, 20), (6, 320))(x)', x=[6], y='5*2**x'),
 ]),

 dict(id='k12', kompetenz='3.4-2', stufe='kern', titel='Abklingen im Spital', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Technetium-99m wird für Aufnahmen von Knochen verwendet. Seine Halbwertszeit beträgt \(6\) Stunden. Am Morgen um \(6\) Uhr hat eine Probe die Aktivität \(320\,\text{MBq}\) (Megabecquerel).', teile=[
  t(r'Gib die Aktivität \(A(t)\) an, \(t\) in Stunden ab \(6\) Uhr.', r'\(A(t) = 320 \cdot \left(\frac{1}{2}\right)^{\frac{t}{6}}\)', r'Startwert mal \(\frac{1}{2}\) hoch Anzahl Halbwertszeiten. In \(t\) Stunden sind es \(\frac{t}{6}\) Halbwertszeiten.', '320*0.5**(t/6)', werte=dict(A='lambda t: 320*0.5**(t/6)')),
  t(r'Wie gross ist die Aktivität um Mitternacht?', r'\(40\,\text{MBq}\)', r'Bis Mitternacht vergehen \(18\) Stunden, das sind drei Halbwertszeiten:\[ 320 \cdot \left(\frac{1}{2}\right)^3 = \frac{320}{8} = 40 \]', '320*0.5**(18/6)'),
  t(r'Nach wie vielen Stunden sind es noch \(5\,\text{MBq}\)?', r'\(36\) Stunden', r'\[ 320 \cdot \left(\frac{1}{2}\right)^{\frac{t}{6}} = 5 \]\[ \left(\frac{1}{2}\right)^{\frac{t}{6}} = \frac{1}{64} = \left(\frac{1}{2}\right)^6 \]\[ \frac{t}{6} = 6 \]\[ t = 36 \]', 'nst(lambda t: 320*0.5**(t/6) - 5, 0, 99)', werte=dict(t='36')),
 ]),

 dict(id='k13', kompetenz='3.4-2', stufe='kern', titel='Der Velopneu verliert Luft', rechner=True, lernen='p4', lang=True, terme=False,
  auftrag=r'Ein Rennvelopneu wird auf den Überdruck \(7.0\,\text{bar}\) gepumpt. Drei Tage später misst man \(6.1\,\text{bar}\). Der Überdruck nimmt exponentiell ab. Rechne in b) und c) mit dem genauen Wert von \(a\) weiter.', teile=[
  t(r'Bestimme \(p(t) = 7 \cdot a^t\) (\(t\) in Tagen, \(a\) auf drei Dezimalen). Wie viel Prozent gehen pro Tag verloren? Runde auf eine Dezimale.', r'\(a \approx 0.955\), pro Tag gehen \(4.5\,\%\) verloren', r'\[ 7 \cdot a^3 = 6.1 \]\[ a = \sqrt[3]{\frac{6.1}{7}} \approx 0.955 \][[(6.1÷7)^(1÷3)|0.9551625031]]<br>Es bleiben rund \(95.5\,\%\), also gehen \(4.5\,\%\) verloren.',
    '((6.1/7)**(1/3), 1 - (6.1/7)**(1/3))', werte=dict(p='lambda t: 7*(6.1/7)**(t/3)')),
  t(r'Nach wie vielen Tagen ist nur noch der halbe Überdruck da? Runde auf eine Dezimale.', r'\(15.1\) Tage', r'Der Startwert fällt weg:\[ a^t = 0.5 \]\[ t = \frac{\ln(0.5)}{\ln(a)} \approx 15.1 \][[ln(0.5)÷ln((6.1÷7)^(1÷3))|15.109873]]',
    'nst(lambda t: (6.1/7)**(t/3) - 0.5, 0, 99)', werte=dict(a='(6.1/7)**(1/3)', t='nst(lambda t: (6.1/7)**(t/3) - 0.5, 0, 99)')),
  t(r'Wie viel Prozent gehen pro Woche verloren? Runde auf eine Dezimale.', r'\(27.5\,\%\)', r'Eine Woche hat sieben Tage, der Faktor ist \(a^7\):<br>[[(6.1÷7)^(7÷3)|0.725338709]]<br>Es bleiben \(72.5\,\%\), verloren gehen \(27.5\,\%\). Siebenmal \(4.5\,\%\) wäre falsch, denn der Druck wird jeden Tag kleiner.', '1 - (6.1/7)**(7/3)'),
 ]),

 dict(id='k14', kompetenz='3.4-2', stufe='kern', titel='Geld auf dem Konto', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag='Der Zins wird am Ende jedes Jahres gutgeschrieben und im nächsten Jahr mitverzinst.', teile=[
  t(r'Lena will in \(6\) Jahren \(12\,600\) Franken haben. Welchen Betrag muss sie heute zu \(1.25\,\%\) anlegen? Runde auf ganze Franken.', r'\(11\,695\) Franken', r'\[ K \cdot 1.0125^6 = 12\,600 \]\[ K = \frac{12\,600}{1.0125^6} \approx 11\,695 \][[12600÷1.0125^6|11695.00344]]', '12600/(1 + 1.25/100)**6', werte=dict(K='12600/1.0125**6')),
  t(r'Bei einer anderen Bank wächst ein Betrag in \(9\) Jahren um insgesamt \(15\,\%\). Wie hoch ist der Zinssatz? Runde auf zwei Dezimalen.', r'\(1.57\,\%\)', r'Neun gleiche Jahresfaktoren \(q\) geben zusammen \(1.15\):\[ q^9 = 1.15 \]\[ q = \sqrt[9]{1.15} \approx 1.0157 \][[1.15^(1÷9)|1.015650308]]<br>Der Zinssatz ist \(1.57\,\%\), etwas weniger als \(\frac{15}{9}\,\%\).', '1.15**(1/9) - 1', werte=dict(q='1.15**(1/9)')),
  t(r'Noah zahlt dreimal \(2000\) Franken ein, immer am 1. Januar. Gleich nach der dritten Einzahlung hat er \(6200\) Franken. Wie hoch ist der Zinssatz? Runde auf eine Dezimale.', r'\(3.3\,\%\)', r'Die erste Einzahlung wird zweimal verzinst, die zweite einmal, die dritte noch nicht:\[ 2000q^2 + 2000q + 2000 = 6200 \]\[ q^2 + q - 2.1 = 0 \]\[ q = \frac{-1 + \sqrt{1 + 8.4}}{2} \approx 1.033 \][[(-1+√(9.4))÷2|1.032970972]]<br>Die zweite Lösung ist negativ und fällt weg.',
    'nst(lambda q: 2000*q**2 + 2000*q + 2000 - 6200, 1, 2) - 1', werte=dict(q='(sqrt(9.4) - 1)/2')),
 ]),

 dict(id='k15', kompetenz='3.4-2', stufe='kern', titel='Rechnen mit Faktoren', rechner=False, lernen='p3', lang=True,
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Ein Preis steigt um \(25\,\%\) und sinkt danach um \(20\,\%\). Dann ist er wieder gleich hoch wie am Anfang.', 'Richtig', r'Jede Änderung ist ein Faktor, und die Faktoren werden multipliziert: \(1.25 \cdot 0.8 = 1\). Die \(20\,\%\) beziehen sich auf den höheren Preis. Darum genügen sie.', 'gleich(1.25*(1 - 0.2), 1)'),
  t(r'Die Anzahl Aufrufe eines Videos verdoppelt sich alle \(3\) Tage. Nach \(9\) Tagen sind es sechsmal so viele wie am Anfang.', 'Falsch', r'In \(9\) Tagen verdoppelt sich die Anzahl dreimal: \(2^3 = 8\). Es sind achtmal so viele.', 'gleich(2**(9/3), 6)'),
  t(r'Was sich alle \(3\) Tage verdoppelt, nimmt pro Tag um rund \(33\,\%\) zu.', 'Falsch', r'Mit \(33\,\%\) pro Tag wäre der Faktor in drei Tagen \(1.33^3 \approx 2.35\) und nicht \(2\). Richtig ist der Tagesfaktor \(\sqrt[3]{2} \approx 1.26\), also rund \(26\,\%\).', 'abs(2**(1/3) - 1.33) < 0.005'),
 ]),

 dict(id='k16', kompetenz='3.4-2', stufe='kern', titel='Zuordnen: Frage und Ansatz', rechner=False, lernen='p3', lang=True,
  auftrag=r'Ein Schwungrad läuft nach dem Ausschalten aus. Seine Drehzahl ist \(D(t) = 2600 \cdot 0.94^t\) (in Umdrehungen pro Minute, \(t\) in Sekunden). Mit welchem Ansatz findest du die Antwort? Ausrechnen musst du nichts, zwei Ansätze bleiben übrig.',
  auswahl=[r'\(2600 \cdot 0.94^t = 600\)', r'\(0.94^t = 0.5\)', r'\(x = 2600 \cdot 0.94^{60}\)', r'\(x = 1 - 0.94^{60}\)', r'\(2600 \cdot 0.5^t = 0.94\)', r'\(2600 - 0.94t = 600\)'], teile=[
  t('Wie schnell dreht das Rad eine Minute nach dem Ausschalten?', r'\(x = 2600 \cdot 0.94^{60}\)', r'Die Zeit ist bekannt, gesucht ist der Funktionswert. \(t\) zählt in Sekunden, eine Minute sind \(60\).', r"r'\(x = 2600 \cdot 0.94^{60}\)'", werte=dict(x='2600*0.94**60')),
  t(r'Nach welcher Zeit macht es noch \(600\) Umdrehungen pro Minute?', r'\(2600 \cdot 0.94^t = 600\)', r'Der Funktionswert \(600\) ist bekannt, gesucht ist \(t\).', r"r'\(2600 \cdot 0.94^t = 600\)'", werte=dict(t='nst(lambda t: 2600*0.94**t - 600, 0, 999)')),
  t('Nach welcher Zeit dreht es halb so schnell wie am Anfang?', r'\(0.94^t = 0.5\)', r'\(2600 \cdot 0.94^t = 1300\), durch \(2600\) geteilt bleibt nur der Faktor \(0.5\). Die Halbwertszeit hängt nicht vom Startwert ab.', r"r'\(0.94^t = 0.5\)'", werte=dict(t='nst(lambda t: 0.94**t - 0.5, 0, 999)')),
  t('Welchen Anteil seiner Drehzahl verliert es in einer Minute?', r'\(x = 1 - 0.94^{60}\)', r'Nach \(60\) Sekunden bleibt der Anteil \(0.94^{60}\). Verloren ist der Rest bis zum Ganzen.', r"r'\(x = 1 - 0.94^{60}\)'", werte=dict(x='1 - 0.94**60')),
 ]),

 dict(id='k17', kompetenz='3.4-2', stufe='kern', titel='Übung macht schneller', rechner=False, lernen='p8', lang=True, terme=False, bild=BILD_LERN,
  auftrag=r'Eine neue Mitarbeiterin baut Stecker zusammen. Der Graph zeigt ihre Leistung \(f(t)\) in Stück pro Stunde nach \(t\) Arbeitstagen.', teile=[
  t('Lies die Leistung am Anfang und den Sättigungswert ab.', r'Am Anfang \(20\), Sättigungswert \(60\) Stück pro Stunde', r'Bei \(t = 0\) steht \(20\). Für grosse \(t\) nähert sich der Graph der Geraden auf der Höhe \(60\).', '(60 - 40*0.5**0, 60 - 40*0.5**99)', werte=dict(t='0')),
  t(r'Der Abstand zum Sättigungswert nimmt exponentiell ab. Gib eine Gleichung für \(f(t)\) an.', r'\(f(t) = 60 - 40 \cdot \left(\frac{1}{2}\right)^{\frac{t}{5}}\)', r'Der Abstand zum Sättigungswert ist zuerst \(60 - 20 = 40\). Nach \(5\) Tagen ist er \(60 - 40 = 20\), nach \(10\) Tagen \(60 - 50 = 10\). Er halbiert sich alle \(5\) Tage:\[ 40 \cdot \left(\frac{1}{2}\right)^{\frac{t}{5}} \]Die Leistung ist \(60\) minus dieser Abstand. Auch \(60 - 40 \cdot e^{-\frac{\ln(2)}{5} \cdot t}\) ist richtig.', '60 - (60 - 20)*((60 - 40)/(60 - 20))**(t/5)', werte=dict(f='lambda t: 60 - 40*0.5**(t/5)')),
 ]),

 dict(id='k18', kompetenz='3.4-2', stufe='kern', titel='Wein kalt stellen', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Eine Flasche Wein mit \(24\,°\text{C}\) kommt in den Kühlschrank, in dem es immer \(5\,°\text{C}\) ist. Nach einer Stunde hat sie \(17\,°\text{C}\). Der Unterschied zur Temperatur im Kühlschrank nimmt exponentiell ab.', teile=[
  t(r'Bestimme \(T(t) = c + d \cdot e^{-kt}\) (\(t\) in Stunden, \(k\) auf vier Dezimalen).', r'\(c = 5\), \(d = 19\), \(k \approx 0.4595\)', r'\(c\) ist die Temperatur im Kühlschrank, \(d\) der Unterschied am Anfang: \(d = 24 - 5 = 19\). Den Messwert einsetzen:\[ 5 + 19 \cdot e^{-k} = 17 \]\[ e^{-k} = \frac{12}{19} \]\[ k = -\ln\left(\frac{12}{19}\right) \approx 0.4595 \][[-ln(12÷19)|0.4595323294]]',
    '(5, 24 - 5, nst(lambda k: 5 + 19*e**(-k) - 17, 0, 9))', werte=dict(T='lambda t: 5 + 19*(12/19)**t', c='5', d='19', k='-ln(12/19)')),
  t('Wie warm ist der Wein nach zwei Stunden? Runde auf eine Dezimale.', r'\(12.6\,°\text{C}\)', r'In einer Stunde bleibt vom Unterschied der Anteil \(\frac{12}{19}\), in zwei Stunden also zweimal dieser Faktor:\[ T(2) = 5 + 19 \cdot \left(\frac{12}{19}\right)^2 \approx 12.6 \][[5+19×(12÷19)^2|12.57894737]]', '5 + 19*(12/19)**2', werte=dict(T='lambda t: 5 + 19*(12/19)**t')),
  t(r'Nach welcher Zeit hat er \(8\,°\text{C}\)? Runde auf eine Dezimale.', r'\(4.0\) Stunden', r'\[ 5 + 19 \cdot e^{-kt} = 8 \]\[ e^{-kt} = \frac{3}{19} \]\[ t = \frac{\ln\left(\frac{3}{19}\right)}{-k} \approx 4.0 \][[ln(3÷19)÷ln(12÷19)|4.016750449]]', 'nst(lambda t: 5 + 19*(12/19)**t - 8, 0, 99)', werte=dict(k='-ln(12/19)', t='nst(lambda t: 5 + 19*(12/19)**t - 8, 0, 99)')),
 ]),

 dict(id='k19', kompetenz='3.4-2', stufe='kern', titel='Bretter trocknen', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag=r'Frisch gesägte Bretter lagern unter einem Dach. Beim Einlagern beträgt die Holzfeuchte \(62\,\%\), nach \(4\) Wochen \(38\,\%\) und nach \(8\) Wochen \(26\,\%\). Das Modell ist \(u(t) = c + d \cdot b^{\frac{t}{4}}\) (\(u\) in Prozent, \(t\) in Wochen).', teile=[
  t(r'Bestimme \(b\), \(c\) und \(d\). Welche Feuchte erreichen die Bretter auf lange Sicht?', r'\(b = \frac{1}{2}\), \(c = 14\), \(d = 48\); auf lange Sicht \(14\,\%\)', r'Einsetzen für \(t = 0\), \(4\) und \(8\):\[ c + d = 62 \]\[ c + db = 38 \]\[ c + db^2 = 26 \]Je zwei Zeilen subtrahieren, \(c\) fällt weg:\[ d(1 - b) = 24 \]\[ db(1 - b) = 12 \]Die zweite Zeile durch die erste teilen: \(b = \frac{1}{2}\). Dann ist \(d = 48\) und \(c = 62 - 48 = 14\). Für grosse \(t\) geht \(48 \cdot \left(\frac{1}{2}\right)^{\frac{t}{4}}\) gegen null, es bleiben \(14\,\%\).',
    '((38 - 26)/(62 - 38), 62 - (62 - 38)/(1 - (38 - 26)/(62 - 38)), (62 - 38)/(1 - (38 - 26)/(62 - 38)), 0.14)', werte=dict(b='0.5', c='14', d='48', u='lambda t: 14 + 48*0.5**(t/4)', t='0')),
  t(r'Nach wie vielen Wochen sind es noch \(15.5\,\%\)?', r'\(20\) Wochen', r'\[ 14 + 48 \cdot \left(\frac{1}{2}\right)^{\frac{t}{4}} = 15.5 \]\[ \left(\frac{1}{2}\right)^{\frac{t}{4}} = \frac{1.5}{48} = \frac{1}{32} = \left(\frac{1}{2}\right)^5 \]\[ \frac{t}{4} = 5 \]\[ t = 20 \]', 'nst(lambda t: 14 + 48*0.5**(t/4) - 15.5, 0, 99)', werte=dict(t='20')),
 ]),

 dict(id='k20', kompetenz='3.4-2', stufe='kern', titel='Chlor im Schwimmbecken', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'In einem privaten Schwimmbecken im Garten nimmt der Chlorgehalt pro Tag um \(15\,\%\) ab. Am Montagmorgen sind es \(1.2\,\text{mg/l}\). Am Freitagmorgen, also nach \(4\) Tagen, gibt der Besitzer Chlor dazu. Runde auf zwei Dezimalen.', teile=[
  t(r'Er erhöht den Gehalt am Freitag um \(0.6\,\text{mg/l}\). Wie hoch ist der Gehalt am Montagmorgen danach?', r'\(0.75\,\text{mg/l}\)', r'Freitag vor der Zugabe: \(1.2 \cdot 0.85^4 \approx 0.626\). Danach kommen \(0.6\) dazu, und die Summe nimmt noch \(3\) Tage lang ab:\[ \left(1.2 \cdot 0.85^4 + 0.6\right) \cdot 0.85^3 \approx 0.75 \][[(1.2×0.85^4+0.6)×0.85^3|0.7531675059]]', '(1.2*0.85**4 + 0.6)*0.85**3'),
  t(r'Um wie viel muss er den Gehalt am Freitag erhöhen, damit es am Montagmorgen danach \(0.9\,\text{mg/l}\) sind?', r'\(0.84\,\text{mg/l}\)', r'Gesucht ist die Zugabe \(z\):\[ \left(1.2 \cdot 0.85^4 + z\right) \cdot 0.85^3 = 0.9 \]\[ z = \frac{0.9}{0.85^3} - 1.2 \cdot 0.85^4 \approx 0.84 \][[0.9÷0.85^3-1.2×0.85^4|0.8390921947]]', 'nst(lambda z: (1.2*0.85**4 + z)*0.85**3 - 0.9, 0, 9)', werte=dict(z='nst(lambda z: (1.2*0.85**4 + z)*0.85**3 - 0.9, 0, 9)')),
 ]),

 dict(id='k21', kompetenz='3.4-2', stufe='kern', titel='Zwei Lampen im Vergleich', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Lampen verlieren mit der Zeit an Helligkeit. Lampe A leuchtet neu mit \(3000\,\text{Lumen}\) und verliert je \(1000\) Betriebsstunden \(2\,\%\). Lampe B leuchtet neu mit \(2600\,\text{Lumen}\) und verliert je \(1000\) Betriebsstunden nur \(0.5\,\%\). Runde auf ganze Hundert Betriebsstunden.', teile=[
  t(r'Eine Lampe wird ersetzt, wenn sie nur noch \(70\,\%\) ihrer Anfangshelligkeit hat. Wann ist das bei Lampe A?', r'Nach \(17\,700\) Stunden', r'Mit \(t\) in Tausend Stunden bleibt bei A der Anteil \(0.98^t\):\[ 0.98^t = 0.7 \]\[ t = \frac{\ln(0.7)}{\ln(0.98)} \approx 17.65 \][[ln(0.7)÷ln(0.98)|17.65480925]]<br>Das sind rund \(17\,700\) Stunden. Die Zahl \(3000\) braucht es dafür nicht.', 'round(10*nst(lambda t: (1 - 2/100)**t - 0.7, 0, 99))*100', werte=dict(t='ln(0.7)/ln(0.98)')),
  t('Stell für beide Lampen eine Funktion auf. Nach wie vielen Betriebsstunden sind sie gleich hell?', r'\(A(t) = 3000 \cdot 0.98^t\) und \(B(t) = 2600 \cdot 0.995^t\) (\(t\) in \(1000\) Stunden); nach \(9400\) Stunden', r'Die Faktoren sind \(1 - 0.02 = 0.98\) und \(1 - 0.005 = 0.995\). Gleichsetzen:\[ 3000 \cdot 0.98^t = 2600 \cdot 0.995^t \]Die Potenzen auf eine Seite bringen:\[ \left(\frac{0.98}{0.995}\right)^t = \frac{2600}{3000} \]\[ t = \frac{\ln\left(\frac{2600}{3000}\right)}{\ln\left(\frac{0.98}{0.995}\right)} \approx 9.42 \][[ln(2600÷3000)÷ln(0.98÷0.995)|9.420624397]]<br>Das sind rund \(9400\) Stunden.',
    '(3000*(1 - 2/100)**t, 2600*(1 - 0.5/100)**t, None, 1000, round(10*nst(lambda t: 3000*0.98**t - 2600*0.995**t, 0, 99))*100)', werte=dict(A='lambda t: 3000*0.98**t', B='lambda t: 2600*0.995**t', t=['t', 'nst(lambda t: 3000*0.98**t - 2600*0.995**t, 0, 99)'])),
 ]),

 dict(id='k22', kompetenz='3.4-2', stufe='kern', titel='Farbstoff im zweiten Becken', rechner=True, lernen='p4', lang=True, terme=False,
  auftrag=r'Wasser mit Farbstoff fliesst von einem Becken in ein zweites und von dort weiter. Im zweiten Becken beträgt der Gehalt \(M(t) = 15 \cdot \left(0.88^t - 0.62^t\right)\) (in \(\text{mg/l}\), \(t\) in Stunden). Benutze die Tabellenfunktion des Rechners.', teile=[
  t('Wann ist der Gehalt am höchsten, und wie hoch ist er dann? Runde beides auf eine Dezimale.', r'\(t \approx 3.8\) Stunden, Gehalt \(6.8\,\text{mg/l}\)', TAB + r'<br>Step \(1\): Der grösste Wert ist \(M(4) \approx 6.78\). Daneben sind \(M(3) \approx 6.65\) und \(M(5) \approx 6.54\) kleiner.<br>Step \(0.1\), ab \(3\): \(M(3.7) \approx 6.7889\), \(M(3.8) \approx 6.7896\) und \(M(3.9) \approx 6.7862\). Am grössten ist der Wert bei \(3.8\).',
    '(hoch(lambda t: 15*(0.88**t - 0.62**t), 0, 20)[0], hoch(lambda t: 15*(0.88**t - 0.62**t), 0, 20)[1])', werte=dict(M='lambda t: 15*(0.88**t - 0.62**t)', t='3.8')),
  t(r'Wie lange liegt der Gehalt über \(5\,\text{mg/l}\)? Runde auf eine Dezimale.', r'\(6.7\) Stunden', TAB + r'<br>Step \(1\): Der Wert \(5\) wird zweimal erreicht, zwischen \(1\) und \(2\) und zwischen \(8\) und \(9\).<br>Step \(0.01\), ab \(1.4\): \(M(1.46) \approx 4.98\) und \(M(1.47) \approx 5.002\).<br>Step \(0.01\), ab \(8.1\): \(M(8.12) \approx 5.003\) und \(M(8.13) \approx 4.998\).\[ 8.13 - 1.46 = 6.67 \]Das sind rund \(6.7\) Stunden.',
    'nst(lambda t: 15*(0.88**t - 0.62**t) - 5, 4, 20) - nst(lambda t: 15*(0.88**t - 0.62**t) - 5, 0, 3)', werte=dict(M='lambda t: 15*(0.88**t - 0.62**t)')),
 ]),

 dict(id='k23', kompetenz='3.4-2', stufe='kern', titel='Formeln auflösen', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='Löse nach der angegebenen Grösse auf. Alle Grössen sind positiv.', teile=[
  t(r'\(N = N_0 \cdot 2^{\frac{t}{d}}\) nach der Verdopplungszeit \(d\), mit \(N \gt N_0\)', r'\(d = \frac{t \cdot \ln(2)}{\ln\left(\frac{N}{N_0}\right)}\)', r'Zuerst die Potenz allein stellen, dann logarithmieren:\[ 2^{\frac{t}{d}} = \frac{N}{N_0} \]\[ \frac{t}{d} \cdot \ln(2) = \ln\left(\frac{N}{N_0}\right) \]\[ d = \frac{t \cdot \ln(2)}{\ln\left(\frac{N}{N_0}\right)} \]Mit \(\lg\) statt \(\ln\) ist es auch richtig.',
    't/log(2, N/N_0)', bedingung='N > 1.2*N_0', werte=dict(d='t*ln(2)/ln(N/N_0)')),
  t(r'\(v = w \cdot \left(1 - e^{-\frac{t}{s}}\right)\) nach der Zeit \(t\), mit \(v \lt w\)', r'\(t = -s \cdot \ln\left(1 - \frac{v}{w}\right)\)', r'Durch \(w\) teilen und die Potenz allein stellen:\[ \frac{v}{w} = 1 - e^{-\frac{t}{s}} \]\[ e^{-\frac{t}{s}} = 1 - \frac{v}{w} \]\[ -\frac{t}{s} = \ln\left(1 - \frac{v}{w}\right) \]\[ t = -s \cdot \ln\left(1 - \frac{v}{w}\right) \]Wegen \(v \lt w\) ist die Klammer positiv.',
    'nst(lambda z: w*(1 - e**(-z/s)) - v, 0, 400)', bedingung='v < 0.95*w', werte=dict(t='-s*ln(1 - v/w)')),
 ]),

 # ══ 3.4-3 e-Funktion und Basiswechsel: Kern ═══════════════════════════════════════════════════════
 dict(id='k24', kompetenz='3.4-3', stufe='kern', titel='In immer kleineren Schritten', rechner=True, lernen='p5', lang=True, terme=False,
  auftrag=r'Ein Wert wächst in einem Jahr in \(n\) gleichen Schritten, bei jedem Schritt um den Faktor \(1 + \frac{0.6}{n}\).', teile=[
  t(r'Berechne den Faktor für das ganze Jahr bei \(4\) und bei \(365\) Schritten. Runde auf vier Dezimalen.', r'\(1.7490\) und \(1.8212\)', r'Die Schrittfaktoren werden multipliziert, das gibt \(\left(1 + \frac{0.6}{n}\right)^n\).<br>[[(1+0.6÷4)^4|1.74900625]]<br>[[(1+0.6÷365)^365|1.821221426]]', '((1 + 0.6/4)**4, (1 + 0.6/365)**365)'),
  t(r'Welcher Zahl nähert sich der Jahresfaktor, wenn \(n\) immer grösser wird? Gib sie als Potenz und auf vier Dezimalen an.', r'\(e^{0.6} \approx 1.8221\)', r'\(\left(1 + \frac{1}{n}\right)^n\) nähert sich \(e\). Ebenso nähert sich \(\left(1 + \frac{0.6}{n}\right)^n\) der Zahl \(e^{0.6}\).<br>[[e^(0.6)|1.8221188]]<br>Bei \(365\) Schritten stimmen schon drei Ziffern. Unbegrenzt gross wird der Faktor also nicht.', 'e**0.6'),
 ]),

 dict(id='k25', kompetenz='3.4-3', stufe='kern', titel='Die Basis wechseln', rechner=False, lernen='p6',
  auftrag='Schreib mit der angegebenen Basis.', teile=[
  t(r'\(y = 6^x\), Basis \(e\)', r'\(y = e^{\ln(6) \cdot x}\)', r'\(6 = e^{\ln(6)}\), denn \(\ln(6)\) ist der Exponent, der aus \(e\) die Zahl \(6\) macht:\[ 6^x = \left(e^{\ln(6)}\right)^x = e^{\ln(6) \cdot x} \]', '6**x', y='6**x'),
  t(r'\(y = e^{-x \cdot \ln(3)}\), Basis \(\frac{1}{3}\)', r'\(y = \left(\frac{1}{3}\right)^x\)', r'\[ e^{-x \cdot \ln(3)} = \left(e^{\ln(3)}\right)^{-x} = 3^{-x} \]\[ 3^{-x} = \left(\frac{1}{3}\right)^x \]', 'e**(-x*ln(3))', y='3**(-x)'),
 ]),

 dict(id='k26', kompetenz='3.4-3', stufe='kern', titel='Zwischen zwei Schreibweisen', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag='Rechne um.', teile=[
  t(r'Schreib \(f(t) = 90 \cdot 0.72^t\) in der Form \(f(t) = 90 \cdot e^{kt}\). Runde \(k\) auf drei Dezimalen.', r'\(k \approx -0.329\)', r'\[ e^k = 0.72 \]\[ k = \ln(0.72) \approx -0.329 \][[ln(0.72)|-0.328504067]]<br>Bei einer Abnahme ist \(k\) negativ.', 'nst(lambda k: e**k - 0.72, -5, 5)', werte=dict(k='ln(0.72)', f='lambda t: 90*0.72**t')),
  t(r'Ein Bestand wächst nach \(g(t) = 35 \cdot e^{0.045t}\) (\(t\) in Jahren). Um wie viel Prozent nimmt er pro Jahr zu? Runde auf eine Dezimale.', r'Um \(4.6\,\%\)', r'Der Faktor pro Jahr ist \(e^{0.045}\):<br>[[e^(0.045)|1.04602786]]<br>Das ist eine Zunahme um \(4.6\,\%\). Die \(0.045\) im Exponenten sind nicht der Prozentsatz.', '35*e**(0.045*1)/(35*e**0) - 1', werte=dict(g='lambda t: 35*e**(0.045*t)')),
  t(r'Ein Stoff hat die Halbwertszeit \(12\) Stunden. Sein Zerfall soll als \(m(t) = m_0 \cdot e^{-\frac{t}{s}}\) geschrieben werden (\(t\) in Stunden). Bestimme \(s\) auf eine Dezimale.', r'\(s \approx 17.3\)', r'Nach \(12\) Stunden ist noch die Hälfte da:\[ e^{-\frac{12}{s}} = \frac{1}{2} \]\[ -\frac{12}{s} = \ln\left(\frac{1}{2}\right) = -\ln(2) \]\[ s = \frac{12}{\ln(2)} \approx 17.3 \][[12÷ln(2)|17.31234049]]', 'nst(lambda s: e**(-12/s) - 0.5, 1, 99)', werte=dict(s='12/ln(2)', m='lambda t: m_0*0.5**(t/12)')),
 ]),

 dict(id='k27', kompetenz='3.4-3', stufe='kern', titel='Zuordnen: Welche Vorzeichen?', rechner=False, lernen='p6', bild=BILD27,
  auftrag=r'Die Graphen haben die Gleichung \(y = a \cdot e^{b \cdot x} + c\). Die gestrichelte Gerade ist die Asymptote. Welche Vorzeichen haben \(a\), \(b\) und \(c\)? Zwei Einträge bleiben übrig.',
  auswahl=[r'\(a \gt 0\), \(b \gt 0\), \(c \gt 0\)', r'\(a \gt 0\), \(b \lt 0\), \(c \lt 0\)', r'\(a \lt 0\), \(b \lt 0\), \(c \gt 0\)', r'\(a \lt 0\), \(b \gt 0\), \(c \gt 0\)', r'\(a \gt 0\), \(b \gt 0\), \(c \lt 0\)'], teile=[
  t('Graph A', r'\(a \lt 0\), \(b \lt 0\), \(c \gt 0\)', r'Die Asymptote liegt über der \(x\)-Achse: \(c \gt 0\). Der Graph nähert sich ihr rechts, dort geht \(e^{b \cdot x}\) gegen null: \(b \lt 0\). Er liegt unter der Asymptote: \(a \lt 0\). So sieht eine Sättigung aus.', "zeichen(A27['A'])", werte=dict(a='-3', b='-0.7', c='4')),
  t('Graph B', r'\(a \gt 0\), \(b \lt 0\), \(c \lt 0\)', r'Die Asymptote liegt unter der \(x\)-Achse: \(c \lt 0\). Der Graph nähert sich ihr rechts: \(b \lt 0\). Er liegt über der Asymptote: \(a \gt 0\).', "zeichen(A27['B'])", werte=dict(a='4', b='-0.8', c='-2')),
  t('Graph C', r'\(a \lt 0\), \(b \gt 0\), \(c \gt 0\)', r'Die Asymptote liegt über der \(x\)-Achse: \(c \gt 0\). Der Graph nähert sich ihr links: \(b \gt 0\). Er liegt unter der Asymptote: \(a \lt 0\).', "zeichen(A27['C'])", werte=dict(a='-1', b='0.6', c='3')),
 ]),

 dict(id='k28', kompetenz='3.4-3', stufe='kern', titel='Skizzieren', rechner=False, lernen='p6', karo=75, lang=True, terme=False,
  auftrag=r'Skizziere den Graphen und berechne die verlangten Punkte exakt. Zum Zeichnen genügen \(e \approx 2.7\) und \(\ln(3) \approx 1.1\).', teile=[
  t(r'\(f(x) = e^{\frac{x}{2}}\) mit den Punkten \(P\) bei \(x = -2\), \(Q\) bei \(x = 0\) und \(R\) bei \(x = 2\)', r'\(P\left(-2 \mid \frac{1}{e}\right)\), \(Q(0 \mid 1)\), \(R(2 \mid e)\)' + BILD_E1,
    r'\(f(-2) = e^{-1} = \frac{1}{e} \approx 0.37\)<br>\(f(0) = e^0 = 1\)<br>\(f(2) = e^1 = e \approx 2.7\)<br>Bei jedem Schritt um \(2\) nach rechts wird der Wert mit \(e\) multipliziert. Links nähert sich der Graph der \(x\)-Achse.',
    '(punkt(-2, sqrt(e)**-2), punkt(0, 1), punkt(2, sqrt(e)**2))', f='e**(x/2)', platz=0),
  t(r'\(f(x) = 3 - e^{-x}\) mit Asymptote und den Schnittpunkten \(S_y\) und \(S_x\) mit den Achsen', r'\(S_y(0 \mid 2)\), \(S_x(-\ln(3) \mid 0)\), Asymptote \(y = 3\)' + BILD_E2,
    r'\(f(0) = 3 - 1 = 2\)<br>\(f(x) = 0\):\[ e^{-x} = 3 \]\[ -x = \ln(3) \]\[ x = -\ln(3) \approx -1.1 \]Rechts geht \(e^{-x}\) gegen null. Der Graph nähert sich dort von unten der Geraden \(y = 3\).',
    '(punkt(0, 3 - e**0), punkt(nst(lambda x: 3 - e**(-x), -9, 9), 0), 3 - e**-99)', f='3 - e**(-x)', x=['-ln(3)'], platz=20),
 ]),

 # ══ 3.4-4 Logarithmusfunktion: Kern ═══════════════════════════════════════════════════════════════
 dict(id='k29', kompetenz='3.4-4', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p11', lang=True,
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Zwischen \(0\) und \(1\) ist die Funktion \(y = \log_7(x)\) nicht definiert.', 'Falsch', r'Sie ist für alle \(x \gt 0\) definiert. Zwischen \(0\) und \(1\) sind nur ihre Werte negativ, zum Beispiel \(\log_7\left(\frac{1}{7}\right) = -1\).', "undefiniert('log(7, 0.5)')"),
  t(r'Der Graph von \(y = \log_3(x)\) wird immer flacher. Die Höhe \(50\) erreicht er nie.', 'Falsch', r'Er wird flacher, steigt aber über jede Höhe. Die Höhe \(50\) erreicht er bei \(x = 3^{50}\), denn \(\log_3(3^{50}) = 50\).', 'not gleich(log(3, 3**50), 50)', werte=dict(x='3**50')),
  t(r'Die Graphen von \(y = \ln(x)\) und \(y = \lg(x)\) haben genau einen gemeinsamen Punkt.', 'Richtig', r'Beide gehen durch \((1 \mid 0)\). Sonst gilt \(\lg(x) = \frac{\ln(x)}{\ln(10)}\). Für \(x \neq 1\) ist \(\lg(x)\) also immer ein anderer Wert als \(\ln(x)\).', 'gleich(ln(1), lg(1)) and not gleich(ln(x), lg(x))'),
  t(r'Wird \(x\) hundertmal so gross, so nimmt \(\lg(x)\) um \(2\) zu.', 'Richtig', r'Aus dem Faktor in der Klammer wird ein Summand:\[ \lg(100x) = \lg(100) + \lg(x) \]\(\lg(100) = 2\), also kommt \(2\) dazu.', 'gleich(lg(100*x) - lg(x), 2)'),
 ]),

 dict(id='k30', kompetenz='3.4-4', stufe='kern', titel='Gleichung aus Punkten', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Der Graph geht durch die angegebenen Punkte. Bestimme die Gleichung.', teile=[
  t(r'\(y = \log_a(x)\) mit \(P(27 \mid 1.5)\)', r'\(y = \log_9(x)\)', r'Den Punkt einsetzen und als Potenz schreiben:\[ \log_a(27) = 1.5 \]\[ a^{1.5} = 27 \]\[ a = 27^{\frac{2}{3}} = 9 \]', 'log(nst(lambda a: log(a, 27) - 1.5, 1.1, 99), x)', werte=dict(a='9'), y='log(9, x)'),
  t(r'\(y = k \cdot \log_3(x) + v\) mit \(P(1 \mid 4)\) und \(Q(9 \mid 0)\)', r'\(y = -2 \cdot \log_3(x) + 4\)', r'Mit \(P\) beginnen, denn \(\log_3(1) = 0\):\[ 4 = k \cdot 0 + v \]\[ v = 4 \]Nun \(Q\) einsetzen, \(\log_3(9) = 2\):\[ 0 = k \cdot 2 + 4 \]\[ k = -2 \]', '4 + (0 - 4)/(log(3, 9) - log(3, 1))*log(3, x)', werte=dict(k='-2', v='4'), y='4 - 2*log(3, x)'),
 ]),

 dict(id='k31', kompetenz='3.4-4', stufe='kern', titel='Rückwärts gelesen', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Bestimme die Gleichung der Umkehrfunktion \(f^{-1}\).', teile=[
  t(r'\(f(x) = 5 \cdot 2^x\)', r'\(f^{-1}(x) = \log_2\left(\frac{x}{5}\right)\)', r'Nach \(x\) auflösen:\[ y = 5 \cdot 2^x \]\[ 2^x = \frac{y}{5} \]\[ x = \log_2\left(\frac{y}{5}\right) \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = \log_2\left(\frac{x}{5}\right)\).', 'inv(lambda x: 5*2**x, -40, 40, x)', f='5*2**x', werte=dict(y='5*2**x', f_inv='lambda z: log(2, z/5)')),
  t(r'\(f(x) = \frac{1}{4} \cdot \log_2(x)\)', r'\(f^{-1}(x) = 16^x\)', r'\[ y = \frac{1}{4} \cdot \log_2(x) \]\[ 4y = \log_2(x) \]\[ x = 2^{4y} = 16^y \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = 16^x\). Auch \(2^{4x}\) ist richtig.', 'inv(lambda x: 0.25*log(2, x), 1e-9, 1e15, x)', f='0.25*log(2, x)', werte=dict(y='0.25*log(2, x)', f_inv='lambda z: 16**z'), bedingung='x < 5'),
  t(r'\(f(x) = \ln(x - 4) - 2\)', r'\(f^{-1}(x) = e^{x + 2} + 4\)', r'\[ y = \ln(x - 4) - 2 \]\[ y + 2 = \ln(x - 4) \]\[ x = e^{y + 2} + 4 \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = e^{x + 2} + 4\).', 'inv(lambda x: ln(x - 4) - 2, 4 + 1e-9, 1e6, x)', f='ln(x - 4) - 2', werte=dict(y='ln(x - 4) - 2', f_inv='lambda z: e**(z + 2) + 4'), bedingung='4.2 < x < 9'),
  t(r'\(f(x) = 8 - 2^{\frac{x}{3}}\). Gib auch die Definitionsmenge von \(f^{-1}\) an.', r'\(f^{-1}(x) = 3 \cdot \log_2(8 - x)\), definiert für \(x \lt 8\)', r'\[ y = 8 - 2^{\frac{x}{3}} \]\[ 2^{\frac{x}{3}} = 8 - y \]\[ \frac{x}{3} = \log_2(8 - y) \]\[ x = 3 \cdot \log_2(8 - y) \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = 3 \cdot \log_2(8 - x)\). Die Klammer muss positiv sein, also \(x \lt 8\). Das ist die Wertemenge von \(f\).',
    "(inv(lambda x: 8 - 2**(x/3), -90, 90, x), bereich('x < 8'))", f='8 - 2**(x/3)', werte=dict(y='8 - 2**(x/3)', f_inv='lambda z: 3*log(2, 8 - z)', x='x'), bedingung='x < 7.5'),
 ]),

 dict(id='k32', kompetenz='3.4-4', stufe='kern', titel='Funktion und Umkehrfunktion im selben Bild', rechner=False, lernen='p10', karo=80, lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = 4 - 2^x\).', teile=[
  t(r'Bestimme \(f^{-1}\) und ihre Definitionsmenge.', r'\(f^{-1}(x) = \log_2(4 - x)\), definiert für \(x \lt 4\)', r'\[ y = 4 - 2^x \]\[ 2^x = 4 - y \]\[ x = \log_2(4 - y) \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = \log_2(4 - x)\). Die Klammer muss positiv sein, also \(x \lt 4\).', '(inv(lambda x: 4 - 2**x, -40, 40, x), bereich("x < 4"))', f='4 - 2**x', werte=dict(y='4 - 2**x', f_inv='lambda z: log(2, 4 - z)', x='x'), bedingung='x < 3.8', platz=25),
  t(r'Berechne die Schnittpunkte \(S_y\) und \(S_x\) des Graphen von \(f\) mit den Achsen. Skizziere die Graphen von \(f\) und \(f^{-1}\) mit ihren Asymptoten.', r'\(S_y(0 \mid 3)\), \(S_x(2 \mid 0)\), Asymptote \(y = 4\), bei der Umkehrfunktion \(x = 4\)' + BILD30, r'\(f(0) = 4 - 1 = 3\)<br>\(f(x) = 0\) heisst \(2^x = 4\), also \(x = 2\).<br>Links geht \(2^x\) gegen null, der Graph von \(f\) nähert sich also der Geraden \(y = 4\).<br>Für \(f^{-1}\) genügt es, bei jedem Punkt von \(f\) die Koordinaten zu tauschen: Aus \((0 \mid 3)\), \((1 \mid 2)\), \((2 \mid 0)\) wird \((3 \mid 0)\), \((2 \mid 1)\), \((0 \mid 2)\). Aus der Asymptote \(y = 4\) wird \(x = 4\).', '(punkt(0, 4 - 2**0), punkt(nst(lambda x: 4 - 2**x, -5, 5), 0), 4 - 2**-99, 4 - 2**-99)', f='4 - 2**x', x=[2, 4], y='4', platz=20),
 ]),

 dict(id='k33', kompetenz='3.4-4', stufe='kern', titel='Zuordnen: Verwandelte Kurven', rechner=False, lernen='p12', bild=BILD31,
  auftrag=r'Alle fünf Graphen sind aus dem Graphen von \(y = \ln(x)\) entstanden. Welcher gehört zur Gleichung? Zwei bleiben übrig.', auswahl=[f'Graph {k}' for k in A31], teile=[
  t(r'\(y = \ln(x + 2)\)', 'Graph C', r'\(x + 2\) statt \(x\): um \(2\) nach links verschoben. Die Asymptote liegt bei \(x = -2\), die Nullstelle bei \(x = -1\). Graph A gehört zu \(\ln(x) + 2\), dort ist nach oben verschoben.', "graph_zu(A31, lambda x: ln(x + 2))", werte=dict(y='ln(x + 2)', x=['x', '-1', '-2']), bedingung='x > 0'),
  t(r'\(y = -\ln(x)\)', 'Graph D', r'Das Minus steht vor dem Logarithmus: Der Graph ist an der \(x\)-Achse gespiegelt. Definiert bleibt die Funktion für \(x \gt 0\).', "graph_zu(A31, lambda x: -ln(x))", werte=dict(y='-ln(x)')),
  t(r'\(y = \ln(-x)\)', 'Graph B', r'Das Minus steht in der Klammer: Der Graph ist an der \(y\)-Achse gespiegelt. Definiert ist die Funktion für \(x \lt 0\), die Nullstelle ist \(-1\), denn \(\ln(1) = 0\).', "graph_zu(A31, lambda x: ln(-x))", werte=dict(y='ln(3)', x='-3'), bedingung='x > 0'),
 ]),

 dict(id='k34', kompetenz='3.4-4', stufe='kern', titel='Definitionsmenge und Nullstelle', rechner=False, lernen='p12', lang=True, terme=False,
  auftrag=r'Für welche \(x\) ist die Funktion definiert? Berechne auch die Nullstelle.', teile=[
  t(r'\(f(x) = \log_3(x + 9) - 2\)', r'definiert für \(x \gt -9\), Nullstelle \(0\)', r'Die Klammer muss positiv sein: \(x + 9 \gt 0\), also \(x \gt -9\).\[ \log_3(x + 9) = 2 \]\[ x + 9 = 3^2 = 9 \]\[ x = 0 \]Bei \(x = -9\) liegt die vertikale Asymptote.', "(bereich('x + 9 > 0'), nst(lambda x: log(3, x + 9) - 2, -8, 90))", f='log(3, x + 9) - 2', x=[0, -9]),
  t(r'\(f(x) = \ln(6 - 2x)\)', r'definiert für \(x \lt 3\), Nullstelle \(2.5\)', r'\(6 - 2x \gt 0\) heisst \(2x \lt 6\), also \(x \lt 3\).\[ \ln(6 - 2x) = 0 \]\[ 6 - 2x = e^0 = 1 \]\[ x = 2.5 \]Der Wert \(2.5\) liegt in der Definitionsmenge.', "(bereich('6 - 2*x > 0'), nst(lambda x: ln(6 - 2*x), -9, 2.9))", f='ln(6 - 2*x)', x=[2.5]),
 ]),

 dict(id='k35', kompetenz='3.4-4', stufe='kern', titel='Lücken füllen', rechner=False, lernen='p12', terme=False,
  auftrag=r'Links und rechts steht für \(x \gt 0\) dieselbe Funktion. Welche Zahl gehört in die Lücke \(\square\)?', teile=[
  t(r'\(\log_8(x) = \square \cdot \log_2(x)\)', r'\(\frac{1}{3}\)', r'Basiswechsel auf die Basis \(2\):\[ \log_8(x) = \frac{\log_2(x)}{\log_2(8)} = \frac{1}{3} \cdot \log_2(x) \]Eine andere Basis bedeutet nur eine Streckung in \(y\)-Richtung.', 'log(8, 2)'),
  t(r'\(\log_5\left(\frac{x}{25}\right) = \log_5(x) - \square\)', r'\(2\)', r'Aus dem Quotienten wird eine Differenz:\[ \log_5(x) - \log_5(25) = \log_5(x) - 2 \]In \(x\)-Richtung mit dem Faktor \(25\) strecken ist hier dasselbe, wie um \(2\) nach unten verschieben.', 'log(5, 25)'),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.4-1', stufe='vertiefung', titel='Gemeinsamer Punkt', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Berechne den Schnittpunkt \(S\) der beiden Graphen.', teile=[
  t(r'\(f(x) = 12 \cdot \left(\frac{1}{2}\right)^x\) und \(g(x) = \frac{3}{4} \cdot 2^x\)', r'\(S(2 \mid 3)\)', r'Gleichsetzen und mit \(2^x\) multiplizieren. Dabei ist \(\left(\frac{1}{2}\right)^x \cdot 2^x = 1\):\[ 12 \cdot \left(\frac{1}{2}\right)^x = \frac{3}{4} \cdot 2^x \]\[ 12 = \frac{3}{4} \cdot 2^{2x} \]\[ 2^{2x} = 16 = 2^4 \]\[ x = 2 \]Die Höhe ist \(f(2) = 12 \cdot \frac{1}{4} = 3\).', '(lambda s: punkt(s, 12*0.5**s))(nst(lambda x: 12*0.5**x - 0.75*2**x, -9, 9))', f='12*0.5**x', g='0.75*2**x', x=[2]),
  t(r'\(f(x) = 4^x\) und \(g(x) = 3 \cdot 2^x + 4\)', r'\(S(2 \mid 16)\)', r'Es ist \(4^x = \left(2^x\right)^2\). Mit \(z = 2^x\) wird aus \(f(x) = g(x)\) eine quadratische Gleichung:\[ z^2 = 3z + 4 \]\[ (z - 4)(z + 1) = 0 \]\(z = -1\) ist nicht möglich, denn \(2^x\) ist positiv. Aus \(2^x = 4\) folgt \(x = 2\). Die Höhe ist \(f(2) = 4^2 = 16\).', '(lambda s: punkt(s, 4**s))(nst(lambda x: 4**x - 3*2**x - 4, -9, 9))', f='4**x', g='3*2**x + 4', x=[2], werte=dict(z=['4', '-1'])),
 ]),

 dict(id='v2', kompetenz='3.4-2', stufe='vertiefung', titel='Der Ausbau verlangsamt sich', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'In einem Dorf mit \(800\) Wohnungen wird Glasfaser verlegt. Nach \(t\) Jahren sind \(f(t) = 800 - 800 \cdot 0.9^t\) Wohnungen angeschlossen.', teile=[
  t('Wie viele Wohnungen kommen im fünften Jahr dazu? Runde auf ganze Wohnungen.', r'\(52\) Wohnungen', r'Das fünfte Jahr dauert von \(t = 4\) bis \(t = 5\):\[ f(5) - f(4) = 800 \cdot 0.9^4 - 800 \cdot 0.9^5 \]\[ = 800 \cdot 0.9^4 \cdot 0.1 \approx 52 \][[80×0.9^4|52.488]]', '(800 - 800*0.9**5) - (800 - 800*0.9**4)', werte=dict(f='lambda t: 800 - 800*0.9**t')),
  t(r'In welchem Jahr kommen zum ersten Mal weniger als \(20\) Wohnungen dazu?', r'Im \(15\). Jahr', r'Im \(n\)-ten Jahr kommen wie oben \(80 \cdot 0.9^{n - 1}\) Wohnungen dazu:\[ 80 \cdot 0.9^{n - 1} \lt 20 \]\[ 0.9^{n - 1} \lt 0.25 \]Logarithmieren. \(\ln(0.9)\) ist negativ, darum dreht sich das Zeichen beim Teilen:\[ n - 1 \gt \frac{\ln(0.25)}{\ln(0.9)} \approx 13.2 \][[ln(0.25)÷ln(0.9)|13.15762696]]<br>\(n\) ist ganz, also ist es das Jahr \(n = 15\).', 'next(n for n in range(1, 99) if 800*0.9**(n - 1) - 800*0.9**n < 20)', werte=dict(n='15')),
 ]),

 dict(id='v3', kompetenz='3.4-2', stufe='vertiefung', titel='Wie warm ist die Werkhalle?', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Ein Bauteil kommt mit \(90\,°\text{C}\) aus der Waschanlage. Der Unterschied zur Temperatur in der Halle wird pro Minute um \(8\,\%\) kleiner.', teile=[
  t(r'An einem Wintertag hat es in der Halle \(12\,°\text{C}\). Wie warm ist das Bauteil nach \(10\) Minuten? Runde auf ganze Grad.', r'\(46\,°\text{C}\)', r'Der Unterschied ist zuerst \(90 - 12 = 78\) und wird pro Minute mit \(0.92\) multipliziert:\[ 12 + 78 \cdot 0.92^{10} \approx 46 \][[12+78×0.92^10|45.88229943]]', '12 + (90 - 12)*(1 - 8/100)**10'),
  t(r'An einem anderen Tag hat das Bauteil nach \(10\) Minuten \(50\,°\text{C}\). Wie warm ist es in der Halle? Runde auf ganze Grad.', r'\(19\,°\text{C}\)', r'\(H\) ist die Temperatur in der Halle. Am Anfang ist der Unterschied \(90 - H\), nach \(10\) Minuten noch \(50 - H\):\[ (90 - H) \cdot 0.92^{10} = 50 - H \]Ausmultiplizieren und nach \(H\) ordnen:\[ H - H \cdot 0.92^{10} = 50 - 90 \cdot 0.92^{10} \]\[ H = \frac{50 - 90 \cdot 0.92^{10}}{1 - 0.92^{10}} \approx 19 \][[(50-90×0.92^10)÷(1-0.92^10)|19.28008578]]', 'nst(lambda H: (90 - H)*0.92**10 - (50 - H), -50, 49)', werte=dict(H='nst(lambda H: (90 - H)*0.92**10 - (50 - H), -50, 49)')),
 ]),

 dict(id='v4', kompetenz='3.4-3', stufe='vertiefung', titel='Gleiche Funktion, andere Form', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Rechne exakt.', teile=[
  t(r'Schreib \(y = 5^x\) mit der Basis \(2\).', r'\(y = 2^{\log_2(5) \cdot x}\)', r'\(\log_2(5)\) ist der Exponent, der aus \(2\) die Zahl \(5\) macht:\[ 5^x = \left(2^{\log_2(5)}\right)^x = 2^{\log_2(5) \cdot x} \]So geht es mit jeder positiven Basis ausser \(1\).', '5**x', y='5**x'),
  t(r'Der Graph von \(y = e^x\) soll nur verschoben werden, sodass der Graph von \(y = 6 \cdot e^x\) entsteht. Wohin und um wie viel?', r'Um \(\ln(6)\) nach links', r'Den Faktor \(6\) als Potenz von \(e\) schreiben:\[ 6 \cdot e^x = e^{\ln(6)} \cdot e^x = e^{x + \ln(6)} \]\(x + \ln(6)\) statt \(x\) heisst: um \(\ln(6)\) nach links verschieben.', '-nst(lambda u: e**(1 - u) - 6*e**1, -9, 9)', y=['e**x', '6*e**x']),
  t(r'Der Graph von \(y = k \cdot e^{b \cdot x}\) geht durch \((2 \mid 5)\) und \((6 \mid 40)\). Bestimme \(b\) und \(k\).', r'\(b = \frac{\ln(8)}{4}\) und \(k = \frac{5}{\sqrt{8}}\)', r'Beide Punkte einsetzen und die Gleichungen teilen, \(k\) fällt weg:\[ \frac{k \cdot e^{6b}}{k \cdot e^{2b}} = \frac{40}{5} \]\[ e^{4b} = 8 \]\[ b = \frac{\ln(8)}{4} \]Aus \(e^{4b} = 8\) folgt \(e^{2b} = \sqrt{8}\). In die erste Gleichung einsetzen:\[ k \cdot \sqrt{8} = 5 \]\[ k = \frac{5}{\sqrt{8}} \]', '(nst(lambda b: e**(4*b) - 40/5, 0, 5), 5/(40/5)**(2/4))', werte=dict(b='ln(8)/4', k='5/sqrt(8)'), y='5/sqrt(8)*8**(x/4)'),
 ]),

 dict(id='v5', kompetenz='3.4-4', stufe='vertiefung', titel='Eine ungewohnte Achse', rechner=True, lernen='p13', lang=True, terme=False, bild=halblog(),
  auftrag=r'Nach dem Lackieren wird eine Werkstatt gelüftet. Das Bild zeigt, wie viel Lösungsmittel nach \(t\) Stunden noch in der Luft ist: \(L(t)\) in \(\text{mg/m}^3\). Die Hochachse ist logarithmisch geteilt: Jede Verzehnfachung ist gleich lang.', teile=[
  t(r'Bestimme \(L(t) = k \cdot 10^{b \cdot t}\).', r'\(L(t) = 1000 \cdot 10^{-\frac{t}{4}}\)', r'Bei \(t = 0\) steht \(k = 1000\). Alle \(4\) Stunden sinkt der Wert auf ein Zehntel, von \(1000\) auf \(100\) und dann auf \(10\):\[ 10^{4b} = \frac{1}{10} = 10^{-1} \]\[ b = -\frac{1}{4} \]Auf dieser Achse wird aus jeder Exponentialfunktion eine Gerade, denn \(\lg(L)\) nimmt gleichmässig ab.', '1000*(100/1000)**(t/4)', werte=dict(L='lambda t: 1000*10**(-t/4)', k='1000', b='-1/4')),
  t('Nach welcher Zeit ist noch halb so viel Lösungsmittel in der Luft wie am Anfang? Runde auf ganze Minuten.', r'\(72\) Minuten', r'\[ 10^{-\frac{t}{4}} = \frac{1}{2} \]\[ -\frac{t}{4} = \lg\left(\frac{1}{2}\right) = -\lg(2) \]\[ t = 4 \cdot \lg(2) \approx 1.204 \]In Minuten:<br>[[60×4×log(2)|72.24719896]]', '60*nst(lambda t: 10**(-t/4) - 0.5, 0, 12)', werte=dict(t='4*lg(2)')),
 ]),

 dict(id='v6', kompetenz='3.4-4', stufe='vertiefung', titel='Aus einer Eigenschaft', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Bestimme die unbekannte Zahl.', teile=[
  t(r'Teilt man \(x\) durch \(8\), so nimmt \(\log_a(x)\) um \(1.5\) ab.', r'\(a = 4\)', r'Ein Quotient in der Klammer wird zu einer Differenz:\[ \log_a\left(\frac{x}{8}\right) = \log_a(x) - \log_a(8) \]Also ist \(\log_a(8) = 1.5\):\[ a^{1.5} = 8 \]\[ a = 8^{\frac{2}{3}} = 4 \]', 'nst(lambda a: log(a, 8) - 1.5, 1.1, 99)', werte=dict(a='4')),
  t(r'Wird \(x\) viermal so gross, so nimmt \(k \cdot \log_2(x)\) um \(3\) ab.', r'\(k = -\frac{3}{2}\)', r'\[ k \cdot \log_2(4x) = k \cdot \left(\log_2(4) + \log_2(x)\right) \]Die Änderung ist \(k \cdot \log_2(4) = 2k\), und sie beträgt \(-3\):\[ 2k = -3 \]\[ k = -\frac{3}{2} \]', '-3/log(2, 4)', werte=dict(k='-1.5')),
 ]),

 dict(id='v7', kompetenz='3.4-4', stufe='vertiefung', titel='Auf der Spiegelachse', rechner=True, lernen='p10', lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = 4^x - 3\).', teile=[
  t(r'Bestimme \(f^{-1}\) und die Asymptote ihres Graphen.', r'\(f^{-1}(x) = \log_4(x + 3)\), Asymptote \(x = -3\)', r'\[ y = 4^x - 3 \]\[ 4^x = y + 3 \]\[ x = \log_4(y + 3) \]\(x\) und \(y\) tauschen gibt \(f^{-1}(x) = \log_4(x + 3)\). Die Klammer muss positiv sein. Bei \(x = -3\) liegt darum die vertikale Asymptote.', '(inv(lambda x: 4**x - 3, -40, 40, x), 4**-99 - 3)', f='4**x - 3', werte=dict(y='4**x - 3', f_inv='lambda z: log(4, z + 3)', x=['x', '-3'])),
  t(r'Die Graphen von \(f\) und \(f^{-1}\) schneiden sich in zwei Punkten, beide auf der Geraden \(y = x\). Bestimme die \(x\)-Werte mit der Tabellenfunktion. Runde auf zwei Dezimalen, wo es nötig ist.', r'bei \(x \approx -2.98\) und bei \(x = 1\)', r'Gesucht sind die Stellen mit \(f(x) = x\).<br>' + TAB + r'<br>Bei \(1\) steht \(f(1) = 4 - 3 = 1\), das passt genau. Links liegt der Graph knapp über der Höhe \(-3\), darum die Tabelle mit Step \(0.01\) ab \(-3\):\[ f(-2.99) \approx -2.98416 \]\[ f(-2.98) \approx -2.98394 \]Bei \(-2.99\) liegt der Funktionswert über der Geraden, bei \(-2.98\) darunter. Die Stelle liegt dazwischen, bei rund \(-2.984\).',
    '(nst(lambda x: 4**x - 3 - x, -5, 0), nst(lambda x: 4**x - 3 - x, 0, 5))', f='4**x - 3', y=['1', 'nst(lambda x: 4**x - 3 - x, -5, 0)'], werte=dict(x=['1', 'nst(lambda x: 4**x - 3 - x, -5, 0)'])),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.4-2', stufe='zusatz', titel='Zuerst langsam, dann schnell, dann langsam', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'In einem Quartier heizt ein Anteil \(P(t)\) der Häuser mit einer Wärmepumpe (in Prozent, \(t\) in Jahren). Als Modell dient \(P(t) = \frac{90}{1 + 17 \cdot e^{-kt}}\) mit \(k \gt 0\).', teile=[
  t(r'Wie gross ist der Anteil am Anfang, und welchem Wert nähert er sich auf lange Sicht?', r'Am Anfang \(5\,\%\), auf lange Sicht \(90\,\%\)', r'\(P(0) = \frac{90}{1 + 17} = 5\)<br>Für grosse \(t\) geht \(e^{-kt}\) gegen null. Der Nenner nähert sich \(1\), der Bruch also \(90\).', '(90/(1 + 17*e**0)/100, 90/(1 + 17*e**-99)/100)', werte=dict(P='lambda t: 90/(1 + 17*e**(-0.3*t))')),
  t(r'Nach \(5\) Jahren sind es \(15\,\%\). Bestimme \(k\) auf drei Dezimalen. Nach wie vielen Jahren sind es \(45\,\%\)? Runde auf ganze Jahre.', r'\(k \approx 0.245\); nach \(12\) Jahren', r'\[ \frac{90}{1 + 17 \cdot e^{-5k}} = 15 \]\[ 1 + 17 \cdot e^{-5k} = 6 \]\[ e^{-5k} = \frac{5}{17} \]\[ k = -\frac{1}{5} \cdot \ln\left(\frac{5}{17}\right) \approx 0.245 \][[-ln(5÷17)÷5|0.2447550863]]<br>Bei \(45\,\%\) ist der Nenner \(2\):\[ 17 \cdot e^{-kt} = 1 \]\[ t = \frac{\ln(17)}{k} \approx 11.6 \][[5×ln(17)÷ln(17÷5)|11.57570773]]', '(nst(lambda k: 90/(1 + 17*e**(-5*k)) - 15, 0, 2), nst(lambda t: 90/(1 + 17*(5/17)**(t/5)) - 45, 0, 99))', werte=dict(k='ln(17/5)/5', t='5*ln(17)/ln(17/5)')),
 ]),

 dict(id='z2', kompetenz='3.4-4', stufe='zusatz', titel='Ein Logarithmus mit zwei Rändern', rechner=False, lernen='p12', karo=60, lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = \log_2(8x - x^2)\).', teile=[
  t(r'Für welche \(x\) ist die Funktion definiert? Berechne den höchsten Punkt \(H\) und skizziere den Graphen.', r'definiert für \(0 \lt x \lt 8\), höchster Punkt \(H(4 \mid 4)\)' + BILD_Z2, r'Die Klammer muss positiv sein: \(x(8 - x) \gt 0\). Beide Faktoren sind positiv für \(0 \lt x \lt 8\).<br>\(\log_2\) steigt überall. Darum ist \(f\) dort am grössten, wo die Klammer am grössten ist. Quadratisch ergänzen:\[ 8x - x^2 = 16 - (x - 4)^2 \]Am grössten ist die Klammer bei \(x = 4\) mit dem Wert \(16\), und \(\log_2(16) = 4\). An beiden Rändern geht die Klammer gegen null, der Graph fällt dort steil ab. Beide Ränder sind vertikale Asymptoten.',
    "(bereich('8*x - x**2 > 0'), punkt(*[round(z, 6) for z in hoch(lambda x: log(2, 8*x - x**2), 0.1, 7.9)]))", f='log(2, 8*x - x**2)', x=[4], bedingung='x < 7.9'),
  t(r'Berechne die Nullstellen exakt.', r'\(x_1 = 4 - \sqrt{15}\) und \(x_2 = 4 + \sqrt{15}\)', r'\[ \log_2(8x - x^2) = 0 \]\[ 8x - x^2 = 2^0 = 1 \]\[ x^2 - 8x + 1 = 0 \]\[ x = \frac{8 \pm \sqrt{64 - 4}}{2} = 4 \pm \sqrt{15} \]Wegen \(\sqrt{15} \approx 3.9\) liegen beide zwischen \(0\) und \(8\).', '(nst(lambda x: log(2, 8*x - x**2), 0.01, 4), nst(lambda x: log(2, 8*x - x**2), 4, 7.99))', f='log(2, 8*x - x**2)', werte=dict(x_1='4 - sqrt(15)', x_2='4 + sqrt(15)', x=['4 - sqrt(15)', '4 + sqrt(15)']), bedingung='x < 7.9'),
 ]),

 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.4-2', stufe='anwendung', niveau='einfach', titel='Ein Gletscher schrumpft', rechner=True, lernen='p3', lang=True,
  auftrag=r'Ein Gletscher hatte im Jahr 2010 ein Volumen von \(85\) Millionen Kubikmetern, im Jahr 2025 noch \(52\) Millionen. Nimm an, dass er jedes Jahr um denselben Prozentsatz schrumpft.', teile=[
  t('Um wie viel Prozent schrumpft er pro Jahr? Runde auf eine Dezimale.', r'Um \(3.2\,\%\)', r'In \(15\) Jahren wird \(15\)-mal mit dem Faktor \(a\) multipliziert:\[ 85 \cdot a^{15} = 52 \]\[ a = \sqrt[15]{\frac{52}{85}} \approx 0.968 \][[(52÷85)^(1÷15)|0.9677703104]]<br>Es bleiben \(96.8\,\%\), er schrumpft um \(3.2\,\%\).', '1 - (52/85)**(1/15)', werte=dict(a='(52/85)**(1/15)')),
  t('Wie gross war das Volumen nach diesem Modell im Jahr 2000? Runde auf ganze Millionen Kubikmeter.', r'\(118\) Millionen Kubikmeter', r'Zurück rechnen heisst: durch den Faktor teilen, hier zehnmal.\[ V \cdot a^{10} = 85 \]\[ V = \frac{85}{a^{10}} \approx 118 \]Mit dem genauen Wert von \(a\):<br>[[85×(85÷52)^(10÷15)|117.9494664]]', '85*(52/85)**(-10/15)', werte=dict(a='(52/85)**(1/15)', V='85*(85/52)**(10/15)')),
 ]),

 dict(id='a2', kompetenz='3.4-4', stufe='anwendung', niveau='einfach', titel='Tasten auf dem Bildschirm', rechner=False, lernen='p11', lang=True,
  auftrag=r'Wie lange braucht ein Finger, um auf einem Touchscreen eine Taste zu treffen? Als Modell dient \(T = 0.2 + 0.1 \cdot \log_2\left(\frac{D}{B} + 1\right)\) (\(T\) in Sekunden). Dabei ist \(D\) der Abstand zur Taste und \(B\) ihre Breite.', teile=[
  t(r'Berechne die Zeit für eine \(1\,\text{cm}\) breite Taste im Abstand \(15\,\text{cm}\).', r'\(0.6\) Sekunden', r'\[ T = 0.2 + 0.1 \cdot \log_2(15 + 1) \]\(\log_2(16) = 4\), also:\[ T = 0.2 + 0.4 = 0.6 \]', '0.2 + 0.1*log(2, 15/1 + 1)', werte=dict(T='0.6')),
  t(r'Eine Taste im Abstand \(21\,\text{cm}\) soll in \(0.5\) Sekunden zu treffen sein. Wie breit muss sie sein?', r'\(3\,\text{cm}\)', r'\[ 0.2 + 0.1 \cdot \log_2\left(\frac{21}{B} + 1\right) = 0.5 \]\[ \log_2\left(\frac{21}{B} + 1\right) = 3 \]\[ \frac{21}{B} + 1 = 2^3 = 8 \]\[ \frac{21}{B} = 7 \]\[ B = 3 \]', 'nst(lambda B: 0.2 + 0.1*log(2, 21/B + 1) - 0.5, 0.1, 99)', werte=dict(B='3')),
 ]),

 dict(id='a3', kompetenz='3.4-3', stufe='anwendung', niveau='mittel', titel='Ein Seil hält ein Schiff', rechner=True, lernen='p6', lang=True, winkel='rad',
  auftrag=r'Ein Seil ist mehrmals um einen Poller am Ufer gewickelt. Zieht das Schiff mit der Kraft \(F\), so genügt am anderen Ende die kleine Kraft \(H\). Es gilt \(F = H \cdot e^{\mu \cdot \alpha}\) mit der Reibungszahl \(\mu = 0.3\) und dem Winkel \(\alpha\) im Bogenmass. Eine ganze Windung ist \(\alpha = 2\pi\).', teile=[
  t(r'Das Seil hat zwei ganze Windungen, jemand hält mit \(200\,\text{N}\). Welche Zugkraft ist dann möglich? Runde auf ganze Newton.', r'\(8675\,\text{N}\)', r'Zwei Windungen sind \(\alpha = 4\pi\):\[ F = 200 \cdot e^{0.3 \cdot 4\pi} \approx 8675 \][[200×e^(0.3×4×π)|8675.242435]]', '200*e**(0.3*2*2*pi)', werte=dict(F='200*e**(0.3*4*pi)', alpha='4*pi', mu='0.3')),
  t(r'Das Schiff zieht mit \(50\,000\,\text{N}\), gehalten wird mit \(150\,\text{N}\). Löse die Formel nach \(\alpha\) auf. Wie viele ganze Windungen braucht es mindestens?', r'\(\alpha = \frac{1}{\mu} \cdot \ln\left(\frac{F}{H}\right)\); \(4\) Windungen', r'\[ e^{\mu \cdot \alpha} = \frac{F}{H} \]\[ \mu \cdot \alpha = \ln\left(\frac{F}{H}\right) \]\[ \alpha = \frac{1}{\mu} \cdot \ln\left(\frac{F}{H}\right) \]Einsetzen und durch \(2\pi\) teilen:<br>[[ln(50000÷150)÷(0.3×2×π)|3.081846073]]<br>Drei Windungen reichen knapp nicht, es braucht \(4\).', '(ln(50000/150)/0.3, ceil(ln(50000/150)/0.3/(2*pi)))', werte=dict(alpha='ln(50000/150)/0.3', mu='0.3', F='50000', H='150')),
 ]),

 dict(id='a4', kompetenz='3.4-4', stufe='anwendung', niveau='mittel', titel='Wind in der Höhe', rechner=True, lernen='p11', lang=True,
  auftrag=r'Über einem Feld nimmt die Windgeschwindigkeit mit der Höhe zu. An einem bestimmten Tag gilt \(v(h) = 1.2 \cdot \ln\left(\frac{h}{0.05}\right)\) (\(v\) in \(\text{m/s}\), \(h\) in Metern über dem Boden, \(h \gt 0.05\)).', teile=[
  t(r'Wie stark weht der Wind an der Nabe eines Windrads in \(80\,\text{m}\) Höhe? Runde auf eine Dezimale.', r'\(8.9\,\text{m/s}\)', r'\[ v(80) = 1.2 \cdot \ln\left(\frac{80}{0.05}\right) \approx 8.9 \][[1.2×ln(80÷0.05)|8.85331069]]', '1.2*ln(80/0.05)', werte=dict(v='lambda h: 1.2*ln(h/0.05)')),
  t(r'In welcher Höhe weht er mit \(8\,\text{m/s}\)? Runde auf ganze Meter.', r'\(39\,\text{m}\)', r'\[ 1.2 \cdot \ln\left(\frac{h}{0.05}\right) = 8 \]\[ \frac{h}{0.05} = e^{\frac{8}{1.2}} \]\[ h = 0.05 \cdot e^{\frac{8}{1.2}} \approx 39 \][[0.05×e^(8÷1.2)|39.28859971]]', 'nst(lambda h: 1.2*ln(h/0.05) - 8, 0.1, 999)', werte=dict(h='0.05*e**(8/1.2)')),
  t(r'Um wie viel nimmt die Geschwindigkeit zu, wenn man die Höhe verdoppelt? Spielt es eine Rolle, von welcher Höhe man ausgeht? Runde auf eine Dezimale.', r'Um \(0.8\,\text{m/s}\), von jeder Höhe aus gleich viel', r'Aus dem Faktor \(2\) in der Klammer wird ein Summand:\[ v(2h) = 1.2 \cdot \ln\left(\frac{h}{0.05}\right) + 1.2 \cdot \ln(2) \]Der Zuwachs \(1.2 \cdot \ln(2)\) enthält \(h\) nicht mehr.<br>[[1.2×ln(2)|0.8317766167]]', '1.2*ln(2*h/0.05) - 1.2*ln(h/0.05)', werte=dict(v='lambda h: 1.2*ln(h/0.05)')),
 ]),

 dict(id='a5', kompetenz='3.4-2, 3.4-3', stufe='anwendung', niveau='anspruchsvoll', titel='Im Backofen', rechner=True, lernen='p8', lang=True,
  auftrag=r'Beim Aufheizen nähert sich die Temperatur in einem Backofen dem Wert \(260\,°\text{C}\), und der Unterschied zu diesem Wert nimmt exponentiell ab. In der Küche hat es \(20\,°\text{C}\), so warm ist auch der Ofen beim Einschalten. Nach \(6\) Minuten sind es \(180\,°\text{C}\).', teile=[
  t(r'Stell eine Funktion \(T(t)\) auf (\(t\) in Minuten). Wann sind \(220\,°\text{C}\) erreicht? Runde auf eine Dezimale.', r'\(T(t) = 260 - 240 \cdot \left(\frac{1}{3}\right)^{\frac{t}{6}}\); nach \(9.8\) Minuten', r'Der Unterschied ist zuerst \(260 - 20 = 240\), nach \(6\) Minuten \(260 - 180 = 80\). Er sinkt in \(6\) Minuten auf ein Drittel. Mit Basis \(e\) heisst die Funktion \(260 - 240 \cdot e^{-\frac{\ln(3)}{6} \cdot t}\).<br>Bei \(220\,°\text{C}\) ist der Unterschied \(40\):\[ 240 \cdot \left(\frac{1}{3}\right)^{\frac{t}{6}} = 40 \]\[ \left(\frac{1}{3}\right)^{\frac{t}{6}} = \frac{1}{6} \]\[ t = 6 \cdot \frac{\ln(6)}{\ln(3)} \approx 9.8 \][[6×ln(6)÷ln(3)|9.785578521]]',
    '(260 - 240*((260 - 180)/(260 - 20))**(t/6), nst(lambda t: 260 - 240*(80/240)**(t/6) - 220, 0, 99))', werte=dict(T='lambda t: 260 - 240*3**(-t/6)', t=['t', '6*ln(6)/ln(3)'])),
  t(r'Bei \(220\,°\text{C}\) wird der Ofen ausgeschaltet. Nun nimmt der Unterschied zur Küche exponentiell ab, nach \(30\) Minuten sind es noch \(120\,°\text{C}\). Wie lange nach dem Ausschalten hat er \(50\,°\text{C}\)? Runde auf ganze Minuten.', r'\(82\) Minuten', r'Der Unterschied zur Küche ist zuerst \(220 - 20 = 200\), nach \(30\) Minuten \(120 - 20 = 100\). Er halbiert sich also alle \(30\) Minuten. Bei \(50\,°\text{C}\) beträgt er \(30\):\[ 200 \cdot \left(\frac{1}{2}\right)^{\frac{t}{30}} = 30 \]\[ \left(\frac{1}{2}\right)^{\frac{t}{30}} = 0.15 \]\[ t = 30 \cdot \frac{\ln(0.15)}{\ln(0.5)} \approx 82 \][[30×ln(0.15)÷ln(0.5)|82.10896782]]', 'nst(lambda t: 20 + 200*(100/200)**(t/30) - 50, 0, 999)', werte=dict(t='30*ln(0.15)/ln(0.5)'), platz=35),
 ]),
]

_teile = sum(len(a['teile']) for a in AUFGABEN)
SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(_teile))
HILFEN.update(A3=A3, A27=A27, A31=A31)
