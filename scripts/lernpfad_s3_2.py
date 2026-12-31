r"""Lernpfad 3.2 Potenz- und Wurzelfunktionen (Schwerpunktfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 3.2 wiederholen.
Abgrenzung: Transformationen beliebiger Funktionen und Extremwertaufgaben gehören zu 3.1, Polynomfunktionen zu 3.3, die Umkehrung von
Exponential- und Logarithmusfunktionen zu 3.4, Wurzelgleichungen rechnerisch zu 2.2.

Dritte und fünfte Wurzeln: Die Themenseite 3.2b vereinbart Radikanden ab null. Wo eine Aufgabe davon abweicht, steht es im Auftrag.
Bilder und Selbsttest benutzen dieselben Funktionen (A2, A4, …): Die pruefung einer Bildaufgabe rechnet mit dem gezeichneten Graphen.
"""
import math
import re
from math import sqrt

from kompetenzen_bild import strecke
from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, achse, figur, graph_frei, name, schrift, tafel, zug

SEITE = dict(datei='lernpfade/potenz-wurzelfunktionen.html', nr='3.2', titel='Potenz- und Wurzelfunktionen', matrix='s3', nav='s3-2a',
             lead='39 Aufgaben mit 121 Teilaufgaben, von den Graphen der Potenzfunktionen über das Umkehren bis zu verschobenen Wurzelkurven. Zu jeder '
                  'Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Mit Potenzen und Wurzeln rechnen, zum Beispiel \(2^{-3} = \frac{1}{8}\) und \(\sqrt[4]{81} = 3\), Gleichungen nach einer Variablen '
                       r'auflösen und Graphen verschieben.',
             vorlink=[('Präsentation Potenzen und Wurzeln', 'praesentationen/potenzen.html'), ('Themenseite Potenzen', 'schwerpunkt/s1-2-potenzen.html')],
             kurz=['Potenzfunktionen, Umkehrfunktionen, Wurzelfunktionen'],
             anwendung='Hier beschreiben die Funktionen etwas aus Technik, Natur oder Alltag. Oft ist die umgekehrte Frage die interessante.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[185], vertiefung=[45], zusatz=[10], anwendung=55)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.2-1'): 90, ('vertiefung', '3.2-1'): 13, ('zusatz', '3.2-1'): 2, ('anwendung', ''): 16}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/potenz-wurzelfunktionen.html#thema={n}') for n in range(1, 13)}
K = '3.2-1'
INF = 1e12


# ── Hilfen für den Selbsttest ─────────────────────────────────────────────────────────────────────
def inv(f, a, b, y):
    """Umkehrfunktion einer auf [a; b] steigenden oder fallenden Funktion an der Stelle y, durch Halbieren (ohne die gesuchte Gleichung)."""
    steigt = f(b) > f(a)
    for _ in range(300):
        m = (a + b) / 2
        if m in (a, b):
            break
        a, b = (m, b) if (f(m) < y) == steigt else (a, m)
    return (a + b) / 2


def trifft(f, a, b, y):
    """Kommt y als Wert der monotonen Funktion f auf [a; b] vor? Für offene Grenzen a oder b knapp daneben wählen."""
    u, o = sorted((f(a), f(b)))
    return u - 1e-9 <= y <= o + 1e-9


def kommt_vor(f, stuecke, y):
    """Kommt y als Wert von f vor? stuecke (a, b): offene Intervalle, auf denen f nur steigt oder nur fällt; die Grenzwerte an ihren Enden zählen nicht."""
    return any(min(f(a), f(b)) < y < max(f(a), f(b)) for a, b in stuecke)


def definiert(f, x):
    try:
        return not isinstance(f(x), complex)
    except (ValueError, ZeroDivisionError):
        return False


def null(f, a=-40, b=40, n=9973):
    """Nullstellen mit Vorzeichenwechsel; Polstellen zählen nicht."""
    xs, aus = [a + (b - a) * i / n for i in range(n + 1)], []
    for u, o in zip(xs, xs[1:]):
        if not (definiert(f, u) and definiert(f, o)):
            continue
        if f(u) * f(o) <= 0:
            try:
                z = round(inv(f, u, o, 0), 9)
                if abs(f(z)) < 1e-6:
                    aus.append(z)
            except ZeroDivisionError:                                         # genau auf der Polstelle
                pass
    return aus


def einmal(f, d, von=-10, bis=10):
    """Umkehrbar auf D? Kein Funktionswert darf zu zwei Stellen gehören (Raster mit allen Vierteln, d ist die Bedingung für x)."""
    w = [round(f(k / 4), 9) for k in range(4 * von, 4 * bis + 1) if d(k / 4)]
    return len(w) == len(set(w))


def monoton(f, d, von=-10, bis=10):
    """Steigt oder fällt der Graph auf ganz D? Für stetige Funktionen heisst das umkehrbar."""
    w = [f(k / 20) for k in range(20 * von, 20 * bis + 1) if d(k / 20)]
    return all(a < b for a, b in zip(w, w[1:])) or all(a > b for a, b in zip(w, w[1:]))


def ist_potenz(f):
    """Potenzfunktion a · x^n: Der Faktor beim Verdoppeln von x hängt nicht von x ab."""
    q = [f(2 * x) / f(x) for x in (1, 1.5, 3)]
    return max(q) - min(q) < 1e-9


def symmetrie(f):
    p = [(f(x), f(-x)) for x in (0.3, 0.7, 1.9, 2.4)]
    return 'gerade' if all(abs(a - b) < 1e-9 for a, b in p) else 'ungerade' if all(abs(a + b) < 1e-9 for a, b in p) else 'weder gerade noch ungerade'


def an(p, q):
    """a und n von f(x) = a · x^n aus zwei Punkten, n ganz: alle Exponenten durchprobieren."""
    treffer = [(p[1] / p[0] ** n, n) for n in range(-9, 10) if n and abs(p[1] / p[0] ** n * q[0] ** n - q[1]) < 1e-9]
    assert len(treffer) == 1
    return treffer[0]


def wurzelfunktion(p, q, x):
    """f(x) = a · n-te Wurzel aus x durch zwei Punkte, n von 2 bis 9."""
    n = [n for n in range(2, 10) if abs(p[1] / p[0] ** (1 / n) * q[0] ** (1 / n) - q[1]) < 1e-9]
    assert len(n) == 1
    return p[1] / p[0] ** (1 / n[0]) * x ** (1 / n[0])


def welches(f, a, b):
    """In welchem Bild ist der Graph die Umkehrung von f auf [a; b]?"""
    xs = [a + (b - a) * i / 7 for i in range(8)]
    passt = [k for k, (g, von, bis) in A14.items() if all(von <= f(x) <= bis and abs(g(f(x)) - x) < 1e-6 for x in xs if f(x) <= 5)]
    assert len(passt) == 1
    return 'Bild ' + passt[0]


def graphart(k):
    """Aus den gezeichneten Punkten: gleiche x mit verschiedenen y, gleiche y mit verschiedenen x?"""
    def doppelt(i, j):
        for u in (z / 10 + 0.013 for z in range(-29, 30)):                    # Linie parallel zu einer Achse: zählt die Schnitte
            n = sum(1 for s in A16[k][1] for p, q in zip(s, s[1:]) if (p[i] - u) * (q[i] - u) < 0)
            if n > 1:
                return True
        return any(sum(1 for p, q in zip(s, s[1:]) if abs(p[i] - q[i]) < 1e-9) > 3 for s in A16[k][1])
    return 'kein Graph einer Funktion' if doppelt(0, 1) else 'Funktion, aber nicht umkehrbar' if doppelt(1, 0) else 'umkehrbare Funktion'


def kub(x):
    """Dritte Wurzel, auch aus negativen Zahlen."""
    return math.copysign(abs(x) ** (1 / 3), x)


def um(term, a, b, **mehr):
    """werte für eine Umkehraufgabe: f aus dem Auftrag, f^{-1} durch Halbieren, y als Funktionswert."""
    return dict(f=f'lambda x: {term}', f_inv=f'lambda y: inv(lambda x: {term}, {a}, {b}, y)', y=term, **mehr)


def pr(term, a, b, d='', w=''):
    """pruefung dazu; mit d und w auch Definitions- und Wertemenge der Umkehrfunktion: d Grenzen der Wertesuche, w Bedingung für x aus D."""
    p = f'inv(lambda x: {term}, {a}, {b}, x)'
    return f"""({p}, bereich('trifft(lambda t: {term.replace('x', 't')}, {d}, x)'), bereich('{w}'))""" if d else p


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def graph_fein(*a, weg='', neben='', ueber='', **k):
    """graph_frei; dazu Achsenzahlen von Hand, zum Beispiel 'x-4 y2': weg lässt sie fort, neben setzt eine Zahl der y-Achse rechts über den
    Punkt, ueber eine Zahl der x-Achse über die Achse. Für Stellen, an denen Kurve oder Punkt beide gewohnten Plätze verdeckt."""
    def setze(m):
        x, y, anker = float(m[1]), float(m[2]), m[3]
        n = ('x' if anker == 'middle' else 'y') + m[5].replace('−', '-')
        if n in weg.split():
            return ''
        if n in neben.split():
            x, y, anker = x + (10 if anker == 'end' else 0), y - 10, 'start'
        elif n in ueber.split():
            y -= 20
        return f'<text x="{x:g}" y="{y:g}" font-size="12" text-anchor="{anker}"{m[4]}>{m[5]}</text>'
    return re.sub(r'<text x="([\d.]+)" y="([\d.]+)" font-size="12" text-anchor="(middle|end|start)"([^>]*)>(−?[\d.]+)</text>', setze, graph_frei(*a, **k))


A2 = dict(A=lambda x: x ** 4 / 4, B=lambda x: -x ** 3 / 2, C=lambda x: 2 * x ** 3)
A4 = dict(A=lambda x: 2 / x, B=lambda x: -3 / x ** 2, C=lambda x: 4 / x ** 2, D=lambda x: -2 / x ** 3)
A8 = dict(A=lambda x: -(x + 1) ** 3 / 2 + 2, B=lambda x: 4 / (x - 2) ** 2 - 1, C=lambda x: (x + 2) ** 4 / 4 - 3)
A14 = dict(A=(lambda x: 2 / x ** 2, 1e-6, 5), B=(lambda x: sqrt(2 * x), 0, 5), C=(lambda x: 2 / sqrt(x), 1e-6, 5), D=(lambda x: -x ** 2 / 2, 0, 5),
           E=(lambda x: -sqrt(2 * x), 0, 5), F=(lambda x: kub(4 * x), -4, 4))
A17 = dict(A=lambda x: sqrt(x), B=lambda x: x ** (1 / 3), C=lambda x: 2 * x ** (1 / 3))
A24 = dict(A=lambda x: sqrt(x + 5) - 2, B=lambda x: 3 - sqrt(x + 1), C=lambda x: 3 - 1 / (x - 2) ** 2, D=lambda x: -(x + 3) ** 3 - 1)
A25 = lambda x: 3 * sqrt(x + 2) - 4


def lauf(x, y, a, b, n=120):
    return [(x(a + (b - a) * i / n), y(a + (b - a) * i / n)) for i in range(n + 1)]


A16 = dict(A=('Zu manchen x gibt es zwei Punkte des Graphen', [lauf(lambda s: 0.7 * s * s - 2.2, lambda s: s, -2.6, 2.6)]),
           B=('Der Graph fällt überall', [lauf(lambda s: s, lambda s: -0.18 * s ** 3 - 0.25 * s, -2.4, 2.4)]),
           C=('Der Graph steigt und verläuft dann waagrecht', [lauf(lambda s: s, lambda s: 1.3 - 0.35 * (s - 0.6) ** 2 if s < 0.6 else 1.3, -2.6, 2.6)]))


def bild2():
    f = [dict(f=g, name=k, bei=b, dx=dx, dy=dy, farbe=c) for (k, g), b, dx, dy, c in zip(A2.items(), (1.8, 1.7, 1.2), (15, 16, 12), (6, -2, 0), (BLAU, ORANGE, GRUEN))]
    return graph_fein('Drei Graphen durch den Ursprung. A ist symmetrisch zur y-Achse und geht durch (2 | 4). B fällt überall und geht durch (2 | -4). C steigt überall und geht durch (1 | 2).',
                 (-3, 3, -5, 5), f, einheit=(42, 24), punkte=[dict(x=x, y=y, farbe=c) for x, y, c in ((2, 4, BLAU), (-2, 4, BLAU), (2, -4, ORANGE), (1, 2, GRUEN), (-1, -2, GRUEN))], weg='x1')


def bild4():
    def paar(k1, b1, d1, k2, b2, d2, alt, pk):
        g = graph_frei(alt, (-4, 4, -4, 4), [dict(f=A4[k1], name=k1, bei=b1, dx=d1[0], dy=d1[1], farbe=BLAU), dict(f=A4[k2], name=k2, bei=b2, dx=d2[0], dy=d2[1], farbe=ORANGE)],
                              einheit=(24, 24), text=(2, 2), punkte=[dict(x=x, y=y, farbe=c) for x, y, c in pk])
        return '', achse(g, 'y', -22) if k1 == 'A' else g
    return tafel([paar('A', 3.4, (0, -8), 'B', 2, (12, 15), 'Zwei Hyperbeln. A geht durch (1 | 2) und (2 | 1). Beide Äste von B liegen unter der x-Achse, B geht durch (1 | -3).', [(1, 2, BLAU), (2, 1, BLAU), (1, -3, ORANGE), (-1, -3, ORANGE)]),
                  paar('C', 3, (4, -8), 'D', 2, (6, 17), 'Zwei Hyperbeln. Beide Äste von C liegen über der x-Achse, C geht durch (2 | 1). D geht durch (1 | -2) und (-1 | 2).', [(2, 1, BLAU), (-2, 1, BLAU), (1, -2, ORANGE), (-1, 2, ORANGE)])], 2, 220)


def bild8():
    g = lambda k, alt, f, pk, **m: (f'Bild {k}', graph_fein(alt, f, [dict(f=A8[k], von=-4.2, bis=0.2) if k == 'C' else A8[k]], einheit=(20, 20), text=(2, 2), punkte=pk, **m) if k != 'B' else achse(graph_fein(alt, f, [A8[k]], einheit=(20, 20), text=(2, 2), punkte=pk, **m), 'x', 0, -27))
    return tafel([g('A', 'Fallender Graph mit einer flachen Stelle in (-1 | 2), er geht durch (1 | -2).', (-5, 3, -4, 5), [(-1, 2), (1, -2)]),
                  g('B', 'Zwei Äste oberhalb der Asymptote y = -1, dazwischen die Asymptote x = 2, ein Ast geht durch (4 | 0).', (-2, 6, -3, 6), [(4, 0), (1, 3)], waag=[-1], senk=[2]),
                  g('C', 'Nach oben geöffneter Graph mit dem tiefsten Punkt (-2 | -3), er geht durch (0 | 1).', (-6, 2, -4, 5), [(-2, -3), (0, 1)], weg='x-4')], 3, 180)


def bild14():
    alt = dict(A='Kurve durch (1 | 2), fällt rasch gegen die x-Achse.', B='Wurzelkurve ab dem Ursprung nach rechts oben durch (2 | 2).', C='Kurve durch (1 | 2) und (4 | 1), fällt langsam.',
               D='Halbe Parabel ab dem Ursprung nach rechts unten durch (2 | -2), wird immer steiler.', E='Kurve ab dem Ursprung nach rechts unten durch (2 | -2), wird immer flacher.', F='Kurve durch (-2 | -2), den Ursprung und (2 | 2).')
    return tafel([(f'Bild {k}', (lambda s: achse(s, 'y', -22) if k in 'AC' else s)(graph_frei(alt[k], (-1, 5, -3, 5) if k in 'ABC' else (-1, 5, -5, 3) if k in 'DE' else (-4, 4, -4, 4), [dict(f=g, von=von, bis=bis)],
                                           einheit=(20, 18) if k != 'F' else (15, 18), text=(2, 2)))) for k, (g, von, bis) in A14.items()], 3, 130)


def bild16():
    def eins(k):
        x0, y0, s = 74, 71, 21
        pfad = ''.join('M' + 'L'.join(f'{x0 + s * x:.1f} {y0 - s * y:.1f}' for x, y in z) for z in A16[k][1])
        return f'Bild {k}', figur(A16[k][0], 150, 140, strecke(8, y0, 142, y0, SCHWARZ, 1.2, pfeil=True), strecke(x0, 131, x0, 11, SCHWARZ, 1.2, pfeil=True), name(138, y0 + 16, 'x', groesse=14), name(x0 + 11, 18, 'y', groesse=14),
                                  f'<path d="{pfad}" fill="none" stroke="{BLAU}" stroke-width="2.4" stroke-linejoin="round"/>')
    return tafel([eins(k) for k in A16], 3, 130)


def bild17():
    f = [dict(f=g, von=0, name=k, bei=b, dx=0, dy=dy, farbe=c) for (k, g), b, dy, c in zip(A17.items(), (6.3, 6.3, 6.3), (-9, 19, -9), (BLAU, ORANGE, GRUEN))]
    return graph_frei('Drei Kurven, die im Ursprung beginnen und immer flacher ansteigen. A geht durch (4 | 2) und (9 | 3). B geht durch (1 | 1) und (8 | 2). C geht durch (1 | 2) und (8 | 4).', (0, 9, 0, 5), f, einheit=(34, 34),
                      punkte=[dict(x=x, y=y, farbe=c) for x, y, c in ((4, 2, BLAU), (9, 3, BLAU), (1, 1, ORANGE), (8, 2, ORANGE), (1, 2, GRUEN), (8, 4, GRUEN))])


def gerade_x(*k):
    return dict(f=lambda x: x, farbe=GRAU, art='6 4')


F12 = lambda x: 4 - (x + 1) ** 2 / 4


def bild12():
    return tafel([('Bild A', graph_frei('Fallender Graph von f ab dem Punkt (-1 | 4) über (1 | 3) und (3 | 0) bis zum Punkt (5 | -5), beide Endpunkte gehören dazu.', (-3, 6, -6, 5),
                                        [dict(f=F12, von=-1, bis=5, name='f', bei=4, dx=12, dy=0)], einheit=(25, 20), punkte=[(-1, 4), (5, -5)])), ('Bild B', bild13())], 2, 230)


E13 = [(-3, 5), (-1, 2), (2, 1), (5, -2)]


def bild13(loesung=False):
    k = [dict(f=zug(*E13), von=-3, bis=5, name='g', bei=-2, dx=-14, dy=4)]
    p = [dict(x=x, y=y, farbe=BLAU) for x, y in E13]
    if loesung:
        q = sorted((y, x) for x, y in E13)
        k += [dict(f=zug(*q), von=-2, bis=5, farbe=ORANGE, name='g', hoch='\u2009−1', bei=3.5, dx=-12, dy=20), gerade_x()]
        p += [dict(x=x, y=y) for x, y in q]
    return graph_fein('Streckenzug g mit den Ecken (-3 | 5), (-1 | 2), (2 | 1) und (5 | -2)' + (', dazu sein Spiegelbild an der Geraden y = x mit den Ecken (-2 | 5), (1 | 2), (2 | -1) und (5 | -3)' if loesung else '') + '.',
                 (-4, 6, -4, 6), k, einheit=(23, 23), weg='y3' if loesung else '', punkte=p)


def bild9(k):
    if k == 'a':
        return graph_fein('Nach unten geöffneter Graph mit dem höchsten Punkt (0 | 4) und den Nullstellen -2 und 2.', (-4, 4, -5, 6), [lambda x: 4 - x ** 4 / 4], einheit=(24, 18), punkte=[(0, 4), (2, 0), (-2, 0)], weg='x-2 x2', neben='y4')
    return graph_fein('Hyperbel mit den Asymptoten x = -1 und y = -2. Der rechte Ast geht durch (0 | 0) und (1 | -1), der linke durch (-2 | -4) und (-3 | -3).', (-6, 4, -7, 3), [lambda x: 2 / (x + 1) - 2],
                 einheit=(21, 18), waag=[-2], senk=[-1], punkte=[(0, 0), (1, -1), (-2, -4), (-3, -3)], weg='x-1', ueber='x1')


def bild22():
    return graph_frei('Die Wurzelkurve f ab der x-Achse durch (-1 | 1), (2 | 4) und (6 | 6), gespiegelt an der Geraden y = x die halbe Parabel durch (1 | -1), (4 | 2) und (6 | 6).', (-3, 9, -3, 9),
                      [dict(f=lambda x: sqrt(5 * x + 6), von=-1.2, name='f', bei=3.2, dx=-8, dy=-10), dict(f=lambda x: (x * x - 6) / 5, von=0, name='f', hoch='\u2009−1', bei=5, dx=20, dy=6), gerade_x()], einheit=(24, 24), text=(2, 2),
                      punkte=[(-1, 1), (2, 4), (6, 6), (1, -1), (4, 2)])


def bild24():
    def paar(alt, k1, von1, b1, d1, k2, von2, b2, d2, pk, ohne):
        return '', graph_fein(alt, (-6, 6, -4, 5), [dict(f=A24[k1], von=von1, name=k1, bei=b1, dx=d1[0], dy=d1[1], farbe=BLAU), dict(f=A24[k2], von=von2, name=k2, bei=b2, dx=d2[0], dy=d2[1], farbe=ORANGE)], einheit=(24, 20),
                              punkte=[dict(x=x, y=y, farbe=c) for x, y, c in pk], weg=ohne)
    return tafel([paar('A beginnt in (-5 | -2), steigt immer langsamer und geht durch (-1 | 0). B beginnt in (-1 | 3), fällt immer langsamer und geht durch (3 | 1).', 'A', -5, -2.4, (4, 19), 'B', -1, 0.6, (8, -8),
                       [(-5, -2, BLAU), (-1, 0, BLAU), (-1, 3, ORANGE), (3, 1, ORANGE)], 'y2'),
                  paar('C hat zwei Äste, die zwischen (1 | 2) und (3 | 2) nach unten verschwinden. D fällt überall, ist bei (-3 | -1) flach und geht durch (-4 | 0) und (-2 | -2).', 'C', -6, 5, (0, 17), 'D', -6, -5, (-13, 6),
                       [(1, 2, BLAU), (3, 2, BLAU), (-3, -1, ORANGE), (-2, -2, ORANGE), (-4, 0, ORANGE)], 'x-4')], 2, 260)


def bild25():
    return graph_frei('Kurve ab (-2 | -4), steigt immer langsamer, geht durch (-1 | -1) und (2 | 2).', (-4, 7, -5, 6), [dict(f=A25, von=-2)], einheit=(22, 20), text=(2, 2), punkte=[(-2, -4), (2, 2)])


F26 = lambda x: sqrt(x + 5)
G26 = dict(a=(lambda x: x / 2 + 1, 'g'), b=(lambda x: x / 4 + 2, 'h'), c=(lambda x: -x / 2 - 4, 'k'))


def bild26(k=''):
    kurven = [dict(f=F26, von=-5, name='f', bei=6, dx=0, dy=-9 if k in ('', 'c') else 20)]
    punkte = []
    if k:
        g, n = G26[k]
        kurven.append(dict(f=g, name=n, bei=dict(a=-5, b=6, c=-2)[k], dx=dict(a=10, b=0, c=8)[k], dy=dict(a=18, b=-9, c=-8)[k]))
        punkte = [(x, F26(x)) for x in dict(a=(4,), b=(-4, 4), c=())[k]]
    return graph_fein('Wurzelkurve f ab (-5 | 0) durch (-4 | 1), (-1 | 2) und (4 | 3)' + dict(a=', dazu die Gerade g, sie schneidet f in (4 | 3)', b=', dazu die Gerade h, sie schneidet f in (-4 | 1) und (4 | 3)',
                 c=', dazu die fallende Gerade k, sie verläuft unterhalb von f').get(k, '') + '.', (-7, 7, -5, 5), kurven, einheit=(22, 20), text=(2, 2), punkte=punkte, weg='y2 y-4' if k == 'c' else 'y2')


V2 = lambda x: (x * x - 4) ** 2 / 4


def bildv2():
    return graph_fein('Graph von f, symmetrisch zur y-Achse, mit den tiefsten Punkten (-2 | 0) und (2 | 0) und dem Hochpunkt (0 | 4) dazwischen. Ganz links und ganz rechts steigt er steil an.', (-4, 4, -1, 7), [V2],
                 einheit=(32, 24), punkte=[(-2, 0), (0, 4), (2, 0)], neben='y4')


V3 = lambda x: 5 - sqrt(4 * x + 12)


def bildv3():
    return graph_fein('Kurve ab (-3 | 5), fällt immer langsamer, geht durch (-2 | 3), (1 | 1), (6 | -1) und (13 | -3).', (-4, 14, -4, 6), [dict(f=V3, von=-3, bis=13)], einheit=(17, 17), text=(2, 2),
                 punkte=[(-3, 5), (-2, 3), (1, 1), (6, -1), (13, -3)], ueber='x6')


def kanal():
    """Querschnitt y = 0.1 x^4 für -2 ≤ x ≤ 2 mit Wasser bis zur Höhe h; Masse in Metern, 62 Pixel je Meter."""
    s, x0, y0, h = 62, 170, 146, 0.75
    X, Y = lambda x: x0 + s * x, lambda y: y0 - s * y
    f = lambda x: 0.1 * x ** 4
    w = (10 * h) ** 0.25
    kurve = lambda a, b: 'L'.join(f'{X(a + (b - a) * i / 80):.1f} {Y(f(a + (b - a) * i / 80)):.1f}' for i in range(81))
    return figur('Querschnitt eines Kanals. Der Boden ist unten flach und wird nach aussen immer steiler. Oben ist der Kanal 4 m breit, er ist 1.6 m tief. Das Wasser steht bis zur Höhe h, '
                 'der Wasserspiegel hat die Breite b. Der Ursprung liegt an der tiefsten Stelle.', 352, 190,
                 f'<path d="M{kurve(-w, w)}Z" fill="{BLAU}" fill-opacity="0.16"/>', f'<path d="M{X(-2.4):.1f} {Y(1.6):.1f}L{kurve(-2, 2)}L{X(2.4):.1f} {Y(1.6):.1f}" fill="none" stroke="{SCHWARZ}" stroke-width="2.6" stroke-linejoin="round"/>',
                 strecke(X(-2.5), y0, X(2.6), y0, GRAU, 1.2, pfeil=True), strecke(x0, y0 + 8, x0, Y(2.15), GRAU, 1.2, pfeil=True), name(X(2.6) + 6, y0 + 16, 'x', GRAU), name(x0 + 12, Y(2.15) + 6, 'y', GRAU),
                 strecke(X(-w), Y(h), X(w), Y(h), BLAU, 2), name(X(-0.8), Y(h) - 7, 'b', BLAU, 16),
                 strecke(X(0.75), y0, X(0.75), Y(h), ORANGE, 1.8, pfeil=True), name(X(0.75) + 11, Y(h / 2) + 5, 'h', ORANGE, 16),
                 strecke(X(-2), Y(1.6), X(2), Y(1.6), GRAU, 1.2, '4 3'), schrift(X(1.05), Y(1.6) - 7, '4 m'), strecke(X(2.32), y0, X(2.32), Y(1.6) + 3, GRAU, 1.2, pfeil=True), schrift(X(2.32) - 6, Y(0.55), '1.6 m', anker='end'))


HILFEN = dict(inv=inv, trifft=trifft, definiert=definiert, null=null, einmal=einmal, monoton=monoton, potenz=ist_potenz, symmetrie=symmetrie, an=an, welches=welches, wurzelfunktion=wurzelfunktion, E13=E13, graphart=graphart, kub=kub, inf=INF, F12=F12, F26=F26, V2=V2, V3=V3,
              A25=A25, kommt_vor=kommt_vor, **{f'A{n}{k}': f for n, d in ((2, A2), (4, A4), (8, A8), (17, A17), (24, A24)) for k, f in d.items()}, **{f'G26{k}': g for k, (g, _) in G26.items()})


AUFGABEN = [

 # ══ Kern: Potenzfunktionen ══════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag=r'Richtig oder falsch? \(n\) ist eine ganze Zahl und nicht \(0\). Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Der Graph von \(y = x^n\) geht für jedes \(n\) durch den Punkt \((1 \mid 1)\).', 'Richtig', r'\(1^n = 1\) gilt für jeden Exponenten, auch für negative: \(1^{-5} = \frac{1}{1^5} = 1\).', 'all(1**k == 1 for k in range(-9, 10))'),
  t(r'\(f(x) = 5 \cdot 3^x\) ist eine Potenzfunktion.', 'Falsch', r'Bei einer Potenzfunktion steht \(x\) in der Basis und der Exponent ist eine feste Zahl. Hier ist es umgekehrt: \(f\) ist eine Exponentialfunktion.', 'potenz(lambda x: 5*3**x)'),
  t(r'Ist \(n\) gerade, so ist \(x^n\) nie negativ.', 'Richtig', r'Bei geradem Exponenten fällt das Vorzeichen weg: \((-2)^4 = 16\), \((-2)^{-4} = \frac{1}{16}\).', 'all(x**n >= 0 for x in (-2, -0.5, 0.5, 3) for n in (-6, -4, -2, 2, 4, 6))'),
  t(r'Ist \(n\) ungerade, so kommt jede reelle Zahl als Wert von \(x^n\) vor.', 'Falsch', r'Das gilt nur für positive ungerade \(n\). Gegenbeispiel mit \(n = -1\): \(x^{-1} = \frac{1}{x}\) ist nie \(0\).', "len(null(lambda x: 1/x)) > 0"),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Zuordnen: Welche Gleichung passt?', rechner=False, lernen='p1', bild=bild2(), bereich=(-3, 3),
  auftrag='Welcher Term gehört zum Graphen? Drei Terme bleiben übrig.',
  auswahl=[r'\(x^2\)', r'\(\frac{1}{4}x^4\)', r'\(-\frac{1}{2}x^4\)', r'\(\frac{1}{2}x^3\)', r'\(-\frac{1}{2}x^3\)', r'\(2x^3\)'], teile=[
  t('Graph A', r'\(\frac{1}{4}x^4\)', r'Symmetrisch zur \(y\)-Achse und nach oben geöffnet: gerader Exponent, positiver Faktor. Durch \((2 \mid 4)\) gehen beide Kandidaten: \(2^2 = 4\) und \(\frac{1}{4} \cdot 2^4 = 4\). Bei \(x = 1\) liegt der Graph aber weit unter \(1\), das passt nur zu \(\frac{1}{4}x^4\).', 'A2A(x)'),
  t('Graph B', r'\(-\frac{1}{2}x^3\)', r'Punktsymmetrisch zum Ursprung, also ungerader Exponent. Der Graph fällt, der Faktor ist negativ. Kontrolle mit \((2 \mid -4)\): \(-\frac{1}{2} \cdot 2^3 = -4\)', 'A2B(x)'),
  t('Graph C', r'\(2x^3\)', r'Ungerader Exponent, der Graph steigt. Der Faktor steht als Wert bei \(x = 1\): Der Graph geht durch \((1 \mid 2)\).', 'A2C(x)'),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Der Grösse nach', rechner=False, lernen='p2',
  auftrag='Ordne die Zahlen aufsteigend, ohne sie auszurechnen.', teile=[
  t(r'\(0.6^2\); \(0.6^3\); \(0.6^5\)', r'\(0.6^5\); \(0.6^3\); \(0.6^2\)', r'Die Basis liegt zwischen \(0\) und \(1\). Jede weitere Multiplikation mit \(0.6\) macht das Resultat kleiner:\[ 0.6^5 \lt 0.6^3 \lt 0.6^2 \]', 'tuple(sorted([0.6**2, 0.6**3, 0.6**5]))'),
  t(r'\(1.4^{-1}\); \(1.4^2\); \(1.4^{-3}\)', r'\(1.4^{-3}\); \(1.4^{-1}\); \(1.4^2\)', r'Die Basis ist grösser als \(1\): Mit dem Exponenten wächst auch die Potenz. Von den Exponenten ist \(-3\) der kleinste:\[ 1.4^{-3} \lt 1.4^{-1} \lt 1.4^2 \]', 'tuple(sorted([1.4**-1, 1.4**2, 1.4**-3]))'),
  t(r'\((-0.7)^2\); \((-0.7)^3\); \((-0.7)^4\); \((-0.7)^5\)', r'\((-0.7)^3\); \((-0.7)^5\); \((-0.7)^4\); \((-0.7)^2\)', r'Ungerade Exponenten geben negative Werte, gerade positive. Beim Betrag gilt: höherer Exponent, kleinerer Betrag, denn \(0.7 \lt 1\). Von den beiden negativen Zahlen ist jene mit dem grösseren Betrag kleiner:\[ (-0.7)^3 \lt (-0.7)^5 \lt 0 \]\[ 0 \lt (-0.7)^4 \lt (-0.7)^2 \]', 'tuple(sorted([0.7**2, -0.7**3, 0.7**4, -0.7**5]))', terme=False),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Zuordnen: Graphen mit zwei Ästen', rechner=False, lernen='p3', bild=bild4(),
  auftrag='Welcher Term gehört zum Graphen? Zwei Terme bleiben übrig.',
  auswahl=[r'\(2x^{-1}\)', r'\(2x^{-3}\)', r'\(-3x^{-1}\)', r'\(-3x^{-2}\)', r'\(\frac{4}{x^2}\)', r'\(-\frac{2}{x^3}\)'], teile=[
  t('Graph A', r'\(2x^{-1}\)', r'Die Äste liegen sich diagonal gegenüber, der Exponent ist ungerade. Bei \(x = 1\) passen \(2x^{-1}\) und \(2x^{-3}\). Der Punkt \((2 \mid 1)\) entscheidet: \(2 \cdot 2^{-1} = 1\), aber \(2 \cdot 2^{-3} = \frac{1}{4}\).', 'A4A(x)'),
  t('Graph B', r'\(-3x^{-2}\)', r'Beide Äste liegen unter der \(x\)-Achse: gerader Exponent, negativer Faktor. Der Graph geht durch \((1 \mid -3)\).', 'A4B(x)'),
  t('Graph C', r'\(\frac{4}{x^2}\)', r'Beide Äste liegen über der \(x\)-Achse: gerader Exponent, positiver Faktor. Kontrolle mit \((2 \mid 1)\): \(\frac{4}{2^2} = 1\)', 'A4C(x)'),
  t('Graph D', r'\(-\frac{2}{x^3}\)', r'Diagonale Äste, also ungerader Exponent. Links oben und rechts unten: Der Faktor ist negativ. Der Graph geht durch \((1 \mid -2)\), das passt nicht zu \(-3x^{-1}\).', 'A4D(x)'),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Zuordnen: Gerade oder ungerade?', rechner=False, lernen='p4', auftrag=r'Berechne \(f(-x)\) und entscheide, ob die Funktion gerade oder ungerade ist.',
  auswahl=['gerade', 'ungerade', 'weder gerade noch ungerade'], teile=[
  t(r'\(f(x) = x^5 - 4x\)', 'ungerade', r'\[ f(-x) = (-x)^5 - 4 \cdot (-x) \]\[ = -x^5 + 4x = -f(x) \]Der Graph ist punktsymmetrisch zum Ursprung.', 'symmetrie(lambda x: x**5-4*x)', werte=dict(f='lambda x: x**5-4*x')),
  t(r'\(f(x) = \frac{x^4}{3} - \frac{2}{x^2}\)', 'gerade', r'\[ f(-x) = \frac{(-x)^4}{3} - \frac{2}{(-x)^2} \]\[ = \frac{x^4}{3} - \frac{2}{x^2} = f(x) \]Der Graph ist symmetrisch zur \(y\)-Achse.', 'symmetrie(lambda x: x**4/3-2/x**2)', werte=dict(f='lambda x: x**4/3-2/x**2')),
  t(r'\(f(x) = x^3 + 2\)', 'weder gerade noch ungerade', r'\[ f(-x) = (-x)^3 + 2 = -x^3 + 2 \]Das ist nicht \(f(x)\). Es ist auch nicht \(-f(x) = -x^3 - 2\).<br>Der Exponent \(3\) allein genügt nicht: Durch die Verschiebung um \(2\) nach oben geht die Symmetrie zum Ursprung verloren.', 'symmetrie(lambda x: x**3+2)', werte=dict(f='lambda x: x**3+2')),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Schnittpunkte mit den Achsen', rechner=False, lernen='p5', bereich=(-6, 9),
  auftrag=r'Bestimme die Lösungsmenge \(\mathbb{L}\) der Gleichung \(f(x) = 0\) und den Wert \(f(0)\).', teile=[
  t(r'\(f(x) = (x + 2)^3 - 27\)', r'\(\mathbb{L} = \{1\}\), \(f(0) = -19\)', r'Zuerst die Potenz allein stellen, dann die Wurzel ziehen:\[ (x + 2)^3 = 27 \]\[ x + 2 = 3 \]\[ x = 1 \]Der Exponent ist ungerade, darum gibt es nur eine Lösung.<br>\(f(0) = 2^3 - 27 = -19\)', '(menge(*null(lambda x: (x+2)**3-27)), (0+2)**3-27)', werte=dict(f='lambda x: (x+2)**3-27')),
  t(r'\(f(x) = 2(x - 1)^4 - 32\)', r'\(\mathbb{L} = \{-1; 3\}\), \(f(0) = -30\)', r'\[ 2(x - 1)^4 = 32 \]\[ (x - 1)^4 = 16 \]Gerader Exponent, also zwei Fälle:\[ x - 1 = \pm 2 \]Das gibt \(-1\) und \(3\).<br>\(f(0) = 2 \cdot (-1)^4 - 32 = -30\)', '(menge(*null(lambda x: 2*(x-1)**4-32)), 2*(0-1)**4-32)', werte=dict(f='lambda x: 2*(x-1)**4-32')),
  t(r'\(f(x) = (x - 2)^6 + 5\)', r'\(\mathbb{L} = \{\,\}\), \(f(0) = 69\)', r'\((x - 2)^6 = -5\) ist nicht möglich, denn eine Potenz mit geradem Exponenten ist nie negativ. Der Graph liegt ganz über der \(x\)-Achse.<br>\(f(0) = (-2)^6 + 5 = 64 + 5 = 69\)', '(menge(*null(lambda x: (x-2)**6+5)), (0-2)**6+5)', werte=dict(f='lambda x: (x-2)**6+5')),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Welche Werte kommen vor?', rechner=False, lernen='p3', unbekannte='z', lang=True, auftrag=r'Bestimme die Definitionsmenge \(D\) und die Wertemenge \(W\).', teile=[
  t(r'\(f(x) = 5 - x^6\)', r'\(D = \mathbb{R}\), \(W = \left]-\infty; 5\right]\)', r'\(x^6\) lässt sich für jede Zahl berechnen und ist nie negativ. Von \(5\) wird also nie etwas Negatives subtrahiert: Der grösste Wert ist \(5\), er gehört zu \(x = 0\). Nach unten gibt es keine Grenze.',
    "(bereich('definiert(lambda t: 5-t**6, x)'), bereich('trifft(lambda t: 5-t**6, 0, 1e4, x)'))", werte=dict(f='lambda x: 5-x**6', x='0')),
  t(r'\(f(x) = 3x^{-4}\)', r'\(D = \mathbb{R} \setminus \{0\}\), \(W = \left]0; \infty\right[\)', r'\(3x^{-4} = \frac{3}{x^4}\): Der Nenner darf nicht null sein, also \(x \neq 0\).<br>Der Exponent ist gerade, darum sind alle Werte positiv. Nahe bei \(0\) werden sie beliebig gross, weit aussen beliebig klein. Der Wert \(0\) wird nie erreicht.',
    "(bereich('definiert(lambda t: 3*t**-4, x)'), bereich('kommt_vor(lambda t: 3*t**-4, [(1e-9, 1e9)], x)'))", werte=dict(f='lambda x: 3*x**-4')),
  t(r'\(f(x) = (x - 2)^{-3} + 1\)', r'\(D = \mathbb{R} \setminus \{2\}\), \(W = \mathbb{R} \setminus \{1\}\)', r'\((x - 2)^{-3} = \frac{1}{(x - 2)^3}\): Der Nenner darf nicht null sein, also \(x \neq 2\).<br>Rechts von \(2\) nimmt der Bruch alle positiven Werte an, links davon alle negativen. Nur \(0\) kommt nicht vor. Mit der Addition von \(1\) fehlt in \(W\) die Zahl \(1\).',
    "(bereich('definiert(lambda t: (t-2)**-3, x)'), bereich('kommt_vor(lambda t: (t-2)**-3+1, [(-1e9, 2-1e-9), (2+1e-9, 1e9)], x)'))", werte=dict(f='lambda x: (x-2)**-3+1')),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Wohin der Graph strebt', rechner=False, lernen='p5', lang=True,
  auftrag='Bestimme die senkrechte (vertikale) Asymptote, die waagrechte (horizontale) Asymptote und alle Nullstellen.', teile=[
  t(r'\(f(x) = \frac{3}{x + 4} - 1\)', r'\(x = -4\) und \(y = -1\), Nullstelle \(-1\)', r'Der Nenner ist null für \(x = -4\). Weit aussen strebt \(\frac{3}{x + 4}\) gegen \(0\), es bleibt \(y = -1\).<br>Nullstelle:\[ \frac{3}{x + 4} = 1 \]\[ x + 4 = 3 \]\[ x = -1 \]',
    '(-4, -1, *null(lambda x: 3/(x+4)-1), undefiniert("3/(-4+4)"))', werte=dict(f='lambda x: 3/(x+4)-1', x=['-1', '-4'], y='-1')),
  t(r'\(f(x) = 2 - \frac{18}{(x - 5)^2}\)', r'\(x = 5\) und \(y = 2\), Nullstellen \(2\) und \(8\)', r'Der Nenner ist null für \(x = 5\). Weit aussen strebt der Bruch gegen \(0\), es bleibt \(y = 2\).<br>Nullstellen:\[ \frac{18}{(x - 5)^2} = 2 \]\[ (x - 5)^2 = 9 \]\[ x - 5 = \pm 3 \]Also \(x = 2\) oder \(x = 8\).',
    '(5, 2, *null(lambda x: 2-18/(x-5)**2))', werte=dict(f='lambda x: 2-18/(x-5)**2', x=['2', '8', '5'], y='2')),
  t(r'\(f(x) = \frac{6}{\sqrt{x}} - 2\)', r'\(x = 0\) und \(y = -2\), Nullstelle \(9\)', r'\(f\) ist nur für \(x \gt 0\) definiert. Nahe bei \(0\) wächst der Bruch über alle Grenzen: Die Asymptote ist \(x = 0\). Weit rechts strebt der Bruch gegen \(0\), es bleibt \(y = -2\).<br>Nullstelle:\[ \frac{6}{\sqrt{x}} = 2 \]\[ \sqrt{x} = 3 \]\[ x = 9 \]',
    '(0, -2, *null(lambda x: 6/sqrt(x)-2), undefiniert("6/sqrt(0)"))', werte=dict(f='lambda x: 6/sqrt(x)-2', x=['9', '0'], y='-2')),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Vom Bild zur Gleichung', rechner=False, lernen='p5', bild=bild8(), lang=True,
  auftrag=r'Der Graph gehört zu einer Funktion \(f(x) = a(x - u)^n + v\), wobei \(n\) eine der Zahlen \(-2\), \(-1\), \(3\) und \(4\) ist. Bestimme die Gleichung.', teile=[
  t('Bild A', r'\(f(x) = -\frac{1}{2}(x + 1)^3 + 2\)', r'Der Graph hat keine Lücke, fällt überall und hat eine flache Stelle: \(n = 3\). Die flache Stelle liegt bei \((-1 \mid 2)\), also \(u = -1\) und \(v = 2\).<br>Der Punkt \((1 \mid -2)\) liefert \(a\):\[ a(1 + 1)^3 + 2 = -2 \]\[ 8a = -4 \]\[ a = -\frac{1}{2} \]', 'A8A(x)', werte=dict(f='lambda x: -(x+1)**3/2+2', a='-1/2', u='-1', v='2', n='3')),
  t('Bild B', r'\(f(x) = \frac{4}{(x - 2)^2} - 1\)', r'Zwei Äste, beide über der waagrechten Asymptote: \(n = -2\). Die Asymptoten \(x = 2\) und \(y = -1\) geben \(u = 2\) und \(v = -1\).<br>Der Punkt \((4 \mid 0)\) liefert \(a\):\[ \frac{a}{(4 - 2)^2} - 1 = 0 \]\[ a = 4 \]', 'A8B(x)', werte=dict(f='lambda x: 4/(x-2)**2-1', a='4', u='2', v='-1', n='-2', x=['x', '2'], y='-1')),
  t('Bild C', r'\(f(x) = \frac{1}{4}(x + 2)^4 - 3\)', r'Symmetrisch zu einer senkrechten Geraden, ohne Lücke: \(n = 4\). Der tiefste Punkt \((-2 \mid -3)\) gibt \(u = -2\) und \(v = -3\).<br>Der Punkt \((0 \mid 1)\) liefert \(a\):\[ a(0 + 2)^4 - 3 = 1 \]\[ 16a = 4 \]\[ a = \frac{1}{4} \]', 'A8C(x)', werte=dict(f='lambda x: (x+2)**4/4-3', a='1/4', u='-2', v='-3', n='4')),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='Selber zeichnen', rechner=False, lernen='p5', karo=70, lang=True,
  auftrag='Berechne die verlangten Werte und skizziere den Graphen. Zeichne Asymptoten ein, wo es sie gibt.', teile=[
  t(r'\(f(x) = 4 - \frac{1}{4}x^4\), Werte \(f(0)\), \(f(2)\) und \(f(-2)\)', r'\(f(0) = 4\), \(f(2) = 0\), \(f(-2) = 0\)' + bild9('a'), r'\(f(2) = 4 - \frac{1}{4} \cdot 16 = 0\). Der Exponent ist gerade, darum ist auch \(f(-2) = 0\).<br>Der Faktor vor der Potenz ist negativ: Der Graph ist nach unten geöffnet, der höchste Punkt ist \((0 \mid 4)\). Zwischen \(-1\) und \(1\) verläuft er flacher als eine Parabel.', '(4 - 0**4/4, 4 - 2**4/4, 4 - (-2)**4/4)', werte=dict(f='lambda x: 4-x**4/4'), platz=6),
  t(r'\(f(x) = \frac{2}{x + 1} - 2\), Werte \(f(0)\), \(f(1)\), \(f(-2)\) und \(f(-3)\)', r'\(f(0) = 0\), \(f(1) = -1\), \(f(-2) = -4\), \(f(-3) = -3\)' + bild9('b'), r'Asymptoten: \(x = -1\) (dort ist der Nenner null) und \(y = -2\).<br>Rechter Ast: \(f(0) = 2 - 2 = 0\) und \(f(1) = 1 - 2 = -1\)<br>Linker Ast: \(f(-2) = -2 - 2 = -4\) und \(f(-3) = -1 - 2 = -3\)<br>Der Exponent ist ungerade, darum liegen sich die Äste diagonal gegenüber.', '(2/(0+1)-2, 2/(1+1)-2, 2/(-2+1)-2, 2/(-3+1)-2)', werte=dict(f='lambda x: 2/(x+1)-2', x=['x', '-1'], y='-2'), platz=6),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Zwei Punkte genügen', rechner=False, lernen='p6', auftrag=r'Der Exponent \(n\) ist eine ganze Zahl. Bestimme \(n\) und \(a\).', teile=[
  t(r'Der Graph von \(y = a \cdot x^n\) geht durch \((2 \mid 18)\) und \((6 \mid 2)\).', r'\(n = -2\), \(a = 72\)', r'\(x\) wird mit \(3\) multipliziert, \(y\) mit \(\frac{2}{18} = \frac{1}{9}\):\[ 3^n = \frac{1}{9} \]\[ n = -2 \]Einsetzen des ersten Punkts:\[ a \cdot 2^{-2} = 18 \]\[ a = 18 \cdot 4 = 72 \]Kontrolle mit dem zweiten Punkt: \(72 \cdot 6^{-2} = \frac{72}{36} = 2\)', 'tuple(reversed(an((2, 18), (6, 2))))', terme=False, werte=dict(x='2', y='18')),
  t(r'Der Graph von \(y = a \cdot x^n\) geht durch \((-1 \mid 4)\) und \((\frac{1}{2} \mid -\frac{1}{8})\).', r'\(n = 5\), \(a = -4\)', r'Links und rechts vom Ursprung sind die Vorzeichen verschieden, also ist \(n\) ungerade. Darum ist \((-1)^n = -1\):\[ a \cdot (-1) = 4 \]\[ a = -4 \]Einsetzen des zweiten Punkts:\[ -4 \cdot \left(\frac{1}{2}\right)^n = -\frac{1}{8} \]\[ \left(\frac{1}{2}\right)^n = \frac{1}{32} \]\[ n = 5 \]', 'tuple(reversed(an((-1, 4), (1/2, -1/8))))', terme=False, werte=dict(x='-1', y='4')),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Mal wie viel?', rechner=False, lernen='p6', auftrag=r'\(y\) ist proportional zu einer Potenz von \(x\), das heisst \(y = c \cdot x^n\). Bestimme die gesuchte Zahl.', teile=[
  t(r'Es ist \(n = 4\), und \(x\) wird dreimal so gross. Mit welchem Faktor wächst \(y\)?', r'\(81\)', r'\[ c \cdot (3x)^4 = 3^4 \cdot c \cdot x^4 \]\[ = 81 \cdot c \cdot x^4 \]Der Faktor hängt weder von \(c\) noch von \(x\) ab.', '(3*2.3)**4/2.3**4', terme=False),
  t(r'Wird \(x\) verdoppelt, so sinkt \(y\) auf den \(32\). Teil. Wie gross ist \(n\)?', r'\(-5\)', r'\[ 2^n = \frac{1}{32} = 2^{-5} \]Der Exponent ist negativ, weil \(y\) kleiner wird, wenn \(x\) wächst.', 'an((1, 1), (2, 1/32))[1]', terme=False, werte=dict(n='-5')),
  t(r'Es ist \(n = -3\), und \(y\) soll \(27\)-mal so gross werden. Mit welchem Faktor muss man \(x\) multiplizieren?', r'\(\frac{1}{3}\)', r'Gesucht ist der Faktor \(k\):\[ k^{-3} = 27 \]\[ k^3 = \frac{1}{27} \]\[ k = \frac{1}{3} \]', '27**(-1/3)', terme=False, werte=dict(k='27**(-1/3)', n='-3')),
 ]),

 # ══ Kern: Umkehrfunktion ════════════════════════════════════════════════════════════
 dict(id='k13', kompetenz=K, stufe='kern', titel='Umkehrfunktion am Bild', rechner=False, lernen='p7', karo=60, lang=True, bild=bild12(),
  auftrag=r'Bild A zeigt den Graphen von \(f\). Er geht durch mehrere Gitterpunkte. Beantworte a) bis c), ohne den Graphen von \(f^{-1}\) zu zeichnen.', unbekannte='z', teile=[
  t(r'Bestimme \(f^{-1}(3)\) und \(f^{-1}(0)\).', r'\(f^{-1}(3) = 1\), \(f^{-1}(0) = 3\)', r'\(f^{-1}(3)\) ist die Stelle, an der \(f\) den Wert \(3\) hat. Der Graph geht durch \((1 \mid 3)\) und durch \((3 \mid 0)\). Also:<br>\(f(1) = 3\), darum \(f^{-1}(3) = 1\)<br>\(f(3) = 0\), darum \(f^{-1}(0) = 3\)', '(inv(F12, -1, 5, 3), inv(F12, -1, 5, 0))', terme=False, werte=dict(f='lambda x: F12(x)', f_inv='lambda y: inv(F12, -1, 5, y)'), platz=5),
  t(r'Für welches \(x\) ist \(f^{-1}(x) = 5\)?', r'\(x = -5\)', r'\(f^{-1}(x) = 5\) bedeutet \(x = f(5)\). Am Graphen: \(f(5) = -5\)', 'F12(5)', terme=False, werte=dict(f='lambda x: F12(x)', f_inv='lambda y: inv(F12, -1, 5, y)'), platz=5),
  t(r'Bestimme die Definitionsmenge \(D\) und die Wertemenge \(W\) von \(f^{-1}\).', r'\(D = \left[-5; 4\right]\), \(W = \left[-1; 5\right]\)', r'\(f\) hat die Definitionsmenge \(\left[-1; 5\right]\) und die Wertemenge \(\left[-5; 4\right]\). Beim Umkehren tauschen die beiden ihre Rollen.', "(bereich('trifft(F12, -1, 5, x)'), bereich('-1 <= x <= 5'))", terme=False, platz=5),
  t(r'Der Graph von \(g\) in Bild B besteht aus drei Strecken. Zeichne ihn und den Graphen von \(g^{-1}\) in dasselbe Koordinatensystem. Gib die Punkte an, in denen die Strecken von \(g^{-1}\) beginnen und enden.', r"\(A(5 \mid -3)\), \(B(2 \mid -1)\), \(C(1 \mid 2)\), \(E(-2 \mid 5)\)" + bild13(True), r'Bei jedem Punkt die Koordinaten tauschen:<br>\((-3 \mid 5)\) wird \((5 \mid -3)\)<br>\((-1 \mid 2)\) wird \((2 \mid -1)\)<br>\((2 \mid 1)\) wird \((1 \mid 2)\)<br>\((5 \mid -2)\) wird \((-2 \mid 5)\)<br>Die Punkte wieder durch Strecken verbinden. Der neue Graph ist das Spiegelbild des alten an der Geraden \(y = x\).', '(punkt(5, -3), punkt(2, -1), punkt(1, 2), punkt(-2, 5))', platz=0, werte=dict(A='(5, -3)', B='(2, -1)', C='(1, 2)', E='(-2, 5)', y='x')),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Zuordnen: Welches Bild zeigt die Umkehrfunktion?', rechner=False, lernen='p7', bild=bild14(), bereich=(-4, 4),
  auftrag=r'In welchem Bild ist der Graph von \(f^{-1}\) gezeichnet? Achte auf die Definitionsmenge von \(f\). Zwei Bilder bleiben übrig.', auswahl=[f'Bild {k}' for k in 'ABCDEF'], teile=[
  t(r'\(f(x) = \frac{1}{2}x^2\) mit \(x \geq 0\)', 'Bild B', r'Auf \(f\) liegt \((2 \mid 2)\), er bleibt beim Spiegeln an \(y = x\) liegen. Der rechte Ast wird zur Kurve \(\sqrt{2x}\), die immer flacher ansteigt.', 'welches(lambda x: x**2/2, 0, 3)', bedingung='x > 0', werte=dict(f='lambda x: x**2/2', y='x')),
  t(r'\(f(x) = \frac{1}{2}x^2\) mit \(x \leq 0\)', 'Bild E', r'Zum linken Ast gehören die Punkte \((0 \mid 0)\) und \((-2 \mid 2)\). Gespiegelt liegt \((2 \mid -2)\) auf \(f^{-1}\). Bild D geht auch durch diesen Punkt, wird aber immer steiler: Dort ist \(f\) an der \(x\)-Achse gespiegelt.', 'welches(lambda x: x**2/2, -3, 0)', bedingung='x <= 0', werte=dict(f='lambda x: x**2/2')),
  t(r'\(f(x) = \frac{1}{4}x^3\) mit \(x \in \mathbb{R}\)', 'Bild F', r'\(f\) nimmt auch negative Werte an, darum läuft \(f^{-1}\) nach links weiter. Die Punkte \((2 \mid 2)\) und \((-2 \mid -2)\) bleiben beim Spiegeln liegen.', 'welches(lambda x: x**3/4, -2.5, 2.5)', werte=dict(f='lambda x: x**3/4')),
  t(r'\(f(x) = \frac{4}{x^2}\) mit \(x \gt 0\)', 'Bild C', r'Auf \(f\) liegen \((1 \mid 4)\) und \((2 \mid 1)\), auf \(f^{-1}\) also \((4 \mid 1)\) und \((1 \mid 2)\). Bild A geht auch durch \((1 \mid 2)\), ist bei \(x = 4\) aber fast null.', 'welches(lambda x: 4/x**2, 0.9, 5)', bedingung='x > 0.2', werte=dict(f='lambda x: 4/x**2')),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Lässt sich das rückgängig machen?', rechner=False, lernen='p8', auftrag=r'Richtig oder falsch: Die Funktion \(f\) mit der Definitionsmenge \(D\) ist umkehrbar.', teile=[
  t(r'\(f(x) = x^{-3}\), \(D = \mathbb{R} \setminus \{0\}\)', 'Richtig', r'Rechts sind alle Werte positiv, links alle negativ, und auf jedem Ast kommt jeder Wert nur einmal vor. Jede Waagrechte trifft den Graphen höchstens einmal.', 'einmal(lambda x: x**-3, lambda x: x != 0)'),
  t(r'\(f(x) = x^4\), \(D = \left]-\infty; -1\right]\)', 'Richtig', r'\(D\) liegt ganz links von \(0\). Dort fällt der Graph überall, jeder Wert kommt höchstens einmal vor.', 'einmal(lambda x: x**4, lambda x: x <= -1)'),
  t(r'\(f(x) = (x - 1)^2\), \(D = \left[0; 5\right]\)', 'Falsch', r'Der Scheitel liegt bei \(x = 1\), also mitten in \(D\). Darum gibt es doppelte Werte: \(f(0) = 1\) und \(f(2) = 1\).', 'einmal(lambda x: (x-1)**2, lambda x: 0 <= x <= 5)', werte=dict(f='lambda x: (x-1)**2', x='1')),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Zuordnen: Graph, Funktion, umkehrbar?', rechner=False, lernen='p8', bild=bild16(),
  auftrag='Was zeigt das Bild? Eine Antwort darf mehrmals vorkommen.', auswahl=['kein Graph einer Funktion', 'Funktion, aber nicht umkehrbar', 'umkehrbare Funktion'], teile=[
  t('Bild A', 'kein Graph einer Funktion', r'Senkrechte Geraden treffen die Kurve zweimal: Zu einem \(x\) gehören zwei Werte.', "graphart('A')"),
  t('Bild B', 'umkehrbare Funktion', r'Jede Senkrechte und jede Waagrechte trifft die Kurve höchstens einmal.', "graphart('B')"),
  t('Bild C', 'Funktion, aber nicht umkehrbar', r'Im waagrechten Teil haben alle Stellen denselben Wert. Aus diesem Wert lässt sich \(x\) nicht mehr bestimmen.', "graphart('C')"),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Aussagen über Wurzelfunktionen', rechner=False, lernen='p9', auftrag=r'Richtig oder falsch? Begründe. Es gilt \(x \geq 0\).', teile=[
  t(r'\(\sqrt[5]{0.2}\) ist grösser als \(\sqrt[3]{0.2}\).', 'Richtig', r'Zwischen \(0\) und \(1\) liegt die Kurve mit dem grösseren Wurzelexponenten höher:\[ 0.2^{\frac{1}{5}} \gt 0.2^{\frac{1}{3}} \]Bei einer Basis unter \(1\) gibt der kleinere Exponent die grössere Potenz.', 'wurzel(5, 0.2) > wurzel(3, 0.2)'),
  t(r'Die Werte von \(\sqrt[3]{x}\) kommen einer festen Zahl immer näher und überschreiten sie nie.', 'Falsch', r'Der Graph steigt immer langsamer, aber ohne Grenze. Der Wert \(1000\) wird bei \(x = 1000^3 = 10^9\) erreicht, danach geht es weiter.', 'wurzel(3, 1e15) - wurzel(3, 1e9) < 1', werte=dict(x='10**9')),
  t(r'Der Graph von \(\sqrt[4]{16x}\) entsteht aus dem Graphen von \(\sqrt[4]{x}\) durch Strecken in \(y\)-Richtung mit dem Faktor \(2\).', 'Richtig', r'Die Wurzel aus einem Produkt darf man zerlegen:\[ \sqrt[4]{16x} = \sqrt[4]{16} \cdot \sqrt[4]{x} = 2 \cdot \sqrt[4]{x} \]', 'gleich(wurzel(4, 16*x), 2*wurzel(4, x))'),
  t(r'Der Graph von \(\sqrt{x}\) liegt überall unter der Geraden \(y = x\), ausser im Ursprung.', 'Falsch', r'Zwischen \(0\) und \(1\) liegt er darüber, zum Beispiel ist \(\sqrt{\frac{1}{4}} = \frac{1}{2}\). Bei \(x = 1\) schneiden sich die beiden, erst danach liegt der Graph unter der Geraden.', 'all(sqrt(k/8) < k/8 for k in range(1, 40))', werte=dict(y='x')),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Zuordnen: Drei Wurzelkurven', rechner=False, lernen='p9', bild=bild17(), bereich=(0.2, 9),
  auftrag='Welcher Term gehört zum Graphen? Zwei Terme bleiben übrig.', auswahl=[r'\(\sqrt[3]{x}\)', r'\(\sqrt[5]{x}\)', r'\(\sqrt{x}\)', r'\(2 \cdot \sqrt{x}\)', r'\(2 \cdot \sqrt[3]{x}\)'], teile=[
  t('Graph A', r'\(\sqrt{x}\)', r'Der Graph geht durch \((4 \mid 2)\) und \((9 \mid 3)\). Quadriert man die \(y\)-Werte, so entstehen die \(x\)-Werte: \(2^2 = 4\) und \(3^2 = 9\).', 'A17A(x)'),
  t('Graph B', r'\(\sqrt[3]{x}\)', r'Durch \((1 \mid 1)\) gehen \(\sqrt{x}\), \(\sqrt[3]{x}\) und \(\sqrt[5]{x}\). Der Punkt \((8 \mid 2)\) entscheidet: \(\sqrt[3]{8} = 2\), denn \(2^3 = 8\).', 'A17B(x)'),
  t('Graph C', r'\(2 \cdot \sqrt[3]{x}\)', r'Der Wert bei \(x = 1\) ist \(2\), also steht der Faktor \(2\) vor der Wurzel. Der Punkt \((8 \mid 4)\) entscheidet über den Wurzelexponenten: \(2 \cdot \sqrt[3]{8} = 2 \cdot 2 = 4\).<br>Jeder Punkt liegt doppelt so hoch wie bei Graph B.', 'A17C(x)'),
 ]),

 dict(id='k19', kompetenz=K, stufe='kern', titel='Zurück zum Eingabewert', rechner=False, lernen='p10', bereich=(0.3, 20), auftrag=r'Bestimme die Gleichung der Umkehrfunktion \(f^{-1}\).', teile=[
  t(r'\(f(x) = 4 - \frac{2}{3}x\)', r'\(f^{-1}(x) = 6 - \frac{3}{2}x\)', r'Nach \(x\) auflösen:\[ y = 4 - \frac{2}{3}x \]\[ \frac{2}{3}x = 4 - y \]\[ x = 6 - \frac{3}{2}y \]Dann \(x\) und \(y\) tauschen.', pr('4-2*x/3', -1e6, 1e6), werte=um('4-2*x/3', -1e6, 1e6)),
  t(r'\(f(x) = 2x^3 + 10\) mit \(x \geq 0\)', r'\(f^{-1}(x) = \sqrt[3]{\frac{x - 10}{2}}\)', r'Nach \(x\) auflösen:\[ y = 2x^3 + 10 \]\[ x^3 = \frac{y - 10}{2} \]\[ x = \sqrt[3]{\frac{y - 10}{2}} \]Dann \(x\) und \(y\) tauschen.', pr('2*x**3+10', 0, 1e4), bedingung='x > 10.1', werte=um('2*x**3+10', 0, 1e4)),
  t(r'\(f(x) = \frac{8}{x^3}\) mit \(x \gt 0\)', r'\(f^{-1}(x) = \frac{2}{\sqrt[3]{x}}\)', r'Nach \(x\) auflösen:\[ x^3 = \frac{8}{y} \]\[ x = \sqrt[3]{\frac{8}{y}} = \frac{2}{\sqrt[3]{y}} \]Dann \(x\) und \(y\) tauschen.', pr('8/x**3', 1e-6, 1e4), werte=um('8/x**3', 1e-6, 1e4)),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Mit Definitions- und Wertemenge', rechner=False, lernen='p10', unbekannte='z', lang=True,
  auftrag=r'Bestimme die Definitionsmenge \(D\) und die Wertemenge \(W\) der Umkehrfunktion \(f^{-1}\), in a) bis c) auch ihre Gleichung.', teile=[
  t(r'\(f(x) = \sqrt{x - 3} + 1\)', r'\(f^{-1}(x) = (x - 1)^2 + 3\), \(D = \left[1; \infty\right[\), \(W = \left[3; \infty\right[\)', r'\(f\) ist für \(x \geq 3\) definiert und hat Werte ab \(1\). Beim Umkehren tauschen die beiden Mengen.<br>Nach \(x\) auflösen:\[ y - 1 = \sqrt{x - 3} \]\[ (y - 1)^2 = x - 3 \]\[ x = (y - 1)^2 + 3 \]Dann \(x\) und \(y\) tauschen. Ohne die Angabe von \(D\) wäre das eine ganze Parabel statt nur ihr rechter Ast.', pr('sqrt(x-3)+1', 3, INF, '3, inf', 'x >= 3'), bedingung='x > 3.1', werte=um('sqrt(x-3)+1', 3, 1e8)),
  t(r'\(f(x) = 3 - \sqrt[4]{2x}\)', r'\(f^{-1}(x) = \frac{1}{2}(3 - x)^4\), \(D = \left]-\infty; 3\right]\), \(W = \left[0; \infty\right[\)', r'\(f\) ist für \(x \geq 0\) definiert. Der grösste Wert ist \(3\), von dort fällt der Graph.<br>Nach \(x\) auflösen:\[ \sqrt[4]{2x} = 3 - y \]\[ 2x = (3 - y)^4 \]\[ x = \frac{1}{2}(3 - y)^4 \]Dann \(x\) und \(y\) tauschen.', pr('3-wurzel(4, 2*x)', 0, INF, '0, inf', 'x >= 0'), bedingung='x < 2.9', werte=um('3-wurzel(4, 2*x)', 0, 1e6)),
  t(r'\(f(x) = \frac{1}{3}x^3 + 1\) mit \(0 \leq x \leq 3\)', r'\(f^{-1}(x) = \sqrt[3]{3x - 3}\), \(D = \left[1; 10\right]\), \(W = \left[0; 3\right]\)', r'\(f\) steigt von \(f(0) = 1\) bis \(f(3) = 10\). Das ist die Definitionsmenge von \(f^{-1}\).<br>Nach \(x\) auflösen:\[ x^3 = 3(y - 1) \]\[ x = \sqrt[3]{3y - 3} \]Dann \(x\) und \(y\) tauschen.', pr('x**3/3+1', 0, 3, '0, 3', '0 <= x <= 3'), bedingung='1.1 < x < 3', werte=um('x**3/3+1', 0, 4)),
  t(r'\(f(x) = -\sqrt[4]{3x + 12} - 1\)', r'\(D = \left]-\infty; -1\right]\), \(W = \left[-4; \infty\right[\)', r'Der Radikand darf nicht negativ sein: \(3x + 12 \geq 0\), also \(x \geq -4\). Das ist die Wertemenge von \(f^{-1}\).<br>Eine vierte Wurzel ist nie negativ. Mit dem Minus davor ist sie höchstens \(0\), die Werte von \(f\) sind also höchstens \(-1\). Das ist die Definitionsmenge von \(f^{-1}\).', "(bereich('trifft(lambda t: -wurzel(4, 3*t+12)-1, -4, inf, x)'), bereich('definiert(lambda t: wurzel(4, 3*t+12), x)'))", werte=dict(f='lambda x: -wurzel(4, 3*x+12)-1')),
 ]),

 dict(id='k21', kompetenz=K, stufe='kern', titel='Die Variable steht mehrmals da', rechner=False, lernen='p10', unbekannte='z', lang=True, auftrag=r'Bestimme die Gleichung der Umkehrfunktion \(f^{-1}\), in b) auch ihre Definitionsmenge \(D\) und ihre Wertemenge \(W\).', teile=[
  t(r'\(f(x) = \frac{4x}{x - 3}\)', r'\(f^{-1}(x) = \frac{3x}{x - 4}\)', r'Hier steht \(x\) zweimal. Ziel ist, dass \(x\) nur noch einmal vorkommt. Zuerst mit dem Nenner multiplizieren, dann alles mit \(x\) auf eine Seite bringen:\[ y(x - 3) = 4x \]\[ xy - 4x = 3y \]\(x\) ausklammern und teilen:\[ x(y - 4) = 3y \]\[ x = \frac{3y}{y - 4} \]Dann \(x\) und \(y\) tauschen.', pr('4*x/(x-3)', 3 + 1e-9, 1e7), bedingung='x > 4.2', werte=um('4*x/(x-3)', 3 + 1e-9, 1e7)),
  t(r'\(f(x) = \frac{4x + 1}{2 - x}\)', r'\(f^{-1}(x) = \frac{2x - 1}{x + 4}\), \(D = \mathbb{R} \setminus \{-4\}\), \(W = \mathbb{R} \setminus \{2\}\)', r'Mit dem Nenner multiplizieren:\[ y(2 - x) = 4x + 1 \]\[ 2y - xy = 4x + 1 \]Alles mit \(x\) auf eine Seite, ausklammern:\[ 2y - 1 = x(4 + y) \]\[ x = \frac{2y - 1}{y + 4} \]Dann \(x\) und \(y\) tauschen.<br>Der Nenner von \(f^{-1}\) ist null für \(x = -4\), diese Zahl fehlt in \(D\). \(W\) ist die Definitionsmenge von \(f\), dort fehlt \(2\).', f"({pr('(4*x+1)/(2-x)', -1e7, 2 - 1e-9)}, bereich('kommt_vor(lambda t: (4*t+1)/(2-t), [(-1e9, 2-1e-9), (2+1e-9, 1e9)], x)'), bereich('definiert(lambda t: (4*t+1)/(2-t), x)'))", bedingung='abs(x - 2) > 0.2', werte=um('(4*x+1)/(2-x)', -1e7, 2 - 1e-9)),
  t(r'\(f(x) = \frac{1}{x^2 + 1}\) mit \(x \geq 0\)', r'\(f^{-1}(x) = \sqrt{\frac{1}{x} - 1}\)', r'Den Kehrwert auf beiden Seiten nehmen:\[ x^2 + 1 = \frac{1}{y} \]\[ x^2 = \frac{1}{y} - 1 \]Wegen \(x \geq 0\) steht kein Minus vor der Wurzel:\[ x = \sqrt{\frac{1}{y} - 1} \]Dann \(x\) und \(y\) tauschen.', pr('1/(x**2+1)', 0, 1e4), bedingung='x < 0.95', werte=um('1/(x**2+1)', 0, 1e4)),
 ]),

 dict(id='k22', kompetenz=K, stufe='kern', titel='Nur ein Ast', rechner=False, lernen='p10', unbekannte='z', lang=True, auftrag=r'Bestimme \(f^{-1}\) und ihre Definitionsmenge \(D\). In c) und d) ist \(f\) noch nicht umkehrbar. Gib dort zuerst die grösstmögliche Definitionsmenge \(D_f\) an, auf der \(f\) umkehrbar ist und zu der die genannte Zahl gehört.', teile=[
  t(r'\(f(x) = x^2 + 10x + 25\) mit \(x \geq -5\)', r'\(f^{-1}(x) = \sqrt{x} - 5\), \(D = \left[0; \infty\right[\)', r'Der Term ist ein vollständiges Quadrat:\[ y = (x + 5)^2 \]Wegen \(x \geq -5\) ist \(x + 5\) nicht negativ, darum steht kein Minus vor der Wurzel:\[ x + 5 = \sqrt{y} \]\[ x = \sqrt{y} - 5 \]Dann \(x\) und \(y\) tauschen. Die Werte von \(f\) beginnen bei \(0\).', "(inv(lambda x: x**2+10*x+25, -5, 1e4, x), bereich('trifft(lambda t: t**2+10*t+25, -5, inf, x)'))", werte=um('x**2+10*x+25', -5, 1e4)),
  t(r'\(f(x) = x^2 - 12x + 30\) mit \(x \leq 6\)', r'\(f^{-1}(x) = 6 - \sqrt{x + 6}\), \(D = \left[-6; \infty\right[\)', r'Stehen \(x^2\) und \(x\) da, hilft das quadratische Ergänzen: Danach kommt \(x\) nur noch einmal vor. Hier ist \(x^2 - 12x + 36 = (x - 6)^2\):\[ y = (x - 6)^2 - 6 \]\[ (x - 6)^2 = y + 6 \]Wegen \(x \leq 6\) ist \(x - 6\) nicht positiv. Eine Wurzel ist nie negativ, darum steht ein Minus davor:\[ x - 6 = -\sqrt{y + 6} \]\[ x = 6 - \sqrt{y + 6} \]Dann \(x\) und \(y\) tauschen. Der kleinste Wert von \(f\) ist \(-6\).', "(inv(lambda x: x**2-12*x+30, -1e4, 6, x), bereich('trifft(lambda t: t**2-12*t+30, -inf, 6, x)'))", bedingung='x < 6', werte=um('x**2-12*x+30', -1e4, 6)),
  t(r'\(f(x) = -2(x + 1)^2 + 8\), die Zahl \(0\) gehört zu \(D_f\)', r'\(D_f = \left[-1; \infty\right[\), \(f^{-1}(x) = \sqrt{\frac{8 - x}{2}} - 1\), \(D = \left]-\infty; 8\right]\)', r'Der Scheitel liegt bei \(x = -1\). Die Zahl \(0\) liegt rechts davon, also zählt der rechte Ast: \(x \geq -1\).\[ 2(x + 1)^2 = 8 - y \]\[ (x + 1)^2 = \frac{8 - y}{2} \]Rechts vom Scheitel ist \(x + 1\) nicht negativ, darum steht kein Minus vor der Wurzel:\[ x = \sqrt{\frac{8 - y}{2}} - 1 \]Dann \(x\) und \(y\) tauschen. Der grösste Wert von \(f\) ist \(8\).', "(bereich('x >= -1'), inv(lambda x: -2*(x+1)**2+8, -1, 1e4, x), bereich('trifft(lambda t: -2*(t+1)**2+8, -1, inf, x)'), einmal(lambda x: -2*(x+1)**2+8, lambda x: x >= -1) and not einmal(lambda x: -2*(x+1)**2+8, lambda x: x >= -1.5))", bedingung='x < 7.9', werte=um('-2*(x+1)**2+8', -1, 1e4)),
  t(r'\(f(x) = \frac{1}{2}x^2 - 4x + 6\), die Zahl \(1\) gehört zu \(D_f\)', r'\(D_f = \left]-\infty; 4\right]\), \(f^{-1}(x) = 4 - \sqrt{2x + 4}\), \(D = \left[-2; \infty\right[\)', r'Scheitelform durch Ausklammern und Ergänzen:\[ f(x) = \frac{1}{2}(x^2 - 8x + 16) - 8 + 6 \]\[ = \frac{1}{2}(x - 4)^2 - 2 \]Die Zahl \(1\) liegt links vom Scheitel, also \(x \leq 4\).\[ (x - 4)^2 = 2y + 4 \]Links vom Scheitel ist \(x - 4\) nicht positiv, darum steht ein Minus vor der Wurzel:\[ x = 4 - \sqrt{2y + 4} \]Dann \(x\) und \(y\) tauschen. Der kleinste Wert von \(f\) ist \(-2\).', "(bereich('x <= 4'), inv(lambda x: x**2/2-4*x+6, -1e4, 4, x), bereich('trifft(lambda t: t**2/2-4*t+6, -inf, 4, x)'), einmal(lambda x: x**2/2-4*x+6, lambda x: x <= 4) and not einmal(lambda x: x**2/2-4*x+6, lambda x: x <= 4.5))", bedingung='x < 4', werte=um('x**2/2-4*x+6', -1e4, 4)),
 ]),

 dict(id='k23', kompetenz=K, stufe='kern', titel='Zwei Graphen, ein Schnittpunkt', rechner=False, lernen='p10', karo=80, lang=True, unbekannte='z', auftrag=r'Gegeben ist \(f(x) = \sqrt{5x + 6}\).', teile=[
  t(r'Bestimme die Umkehrfunktion mit Definitions- und Wertemenge.', r'\(f^{-1}(x) = \frac{1}{5}(x^2 - 6)\), \(D = \left[0; \infty\right[\), \(W = \left[-\frac{6}{5}; \infty\right[\)', r'Der Radikand darf nicht negativ sein: \(5x + 6 \geq 0\), also \(x \geq -\frac{6}{5}\). Die Werte von \(f\) sind nie negativ. Beim Umkehren tauschen die beiden Mengen.<br>Nach \(x\) auflösen:\[ y^2 = 5x + 6 \]\[ 5x = y^2 - 6 \]\[ x = \frac{1}{5}(y^2 - 6) \]Dann \(x\) und \(y\) tauschen.', pr('sqrt(5*x+6)', -1.2, INF, '-1.2, inf', '5*x+6 >= 0'), werte=um('sqrt(5*x+6)', -1.2, 1e8)),
  t(r'Skizziere beide Graphen in dasselbe Koordinatensystem. Berechne dazu \(f(-1)\), \(f(2)\) und \(f(6)\).', r'\(f(-1) = 1\), \(f(2) = 4\), \(f(6) = 6\)' + bild22(), r'Auf \(f\) liegen \((-1 \mid 1)\), \((2 \mid 4)\) und \((6 \mid 6)\). Mit getauschten Koordinaten liegen \((1 \mid -1)\), \((4 \mid 2)\) und \((6 \mid 6)\) auf \(f^{-1}\). Von der Parabel gehört nur der rechte Ast dazu, er beginnt auf der \(y\)-Achse.', '(sqrt(5*(-1)+6), sqrt(5*2+6), sqrt(5*6+6))', terme=False, platz=6, werte=dict(f='lambda x: sqrt(5*x+6)')),
  t(r'Berechne den Schnittpunkt \(S\) der beiden Graphen.', r'\(S(6 \mid 6)\)', r'\(f\) steigt überall. Darum schneiden sich \(f\) und \(f^{-1}\) nur auf der Spiegelachse \(y = x\):\[ \sqrt{5x + 6} = x \]\[ 5x + 6 = x^2 \]\[ x^2 - 5x - 6 = 0 \]\[ (x - 6)(x + 1) = 0 \]\(-1\) ist eine Scheinlösung, denn \(\sqrt{1} = 1\) und nicht \(-1\). Es bleibt \(x = 6\).', '(punkt(*2*null(lambda x: sqrt(5*x+6)-x, -1.2, 20)), len(null(lambda x: sqrt(5*x+6)-x, -1.2, 20)) == 1)', schein=[-1], werte=dict(S='(6, 6)', x='6', y='6')),
 ]),

 dict(id='k24', kompetenz=K, stufe='kern', titel='Ein Fehler im Heft', rechner=False, lernen='p10', lang=True, unbekannte='z', auftrag=r'In jedem Heft steht ein falscher Term für die Umkehrfunktion. Erkläre den Fehler und gib \(f^{-1}\) an.', teile=[
  t(r'\(f(x) = x^3 + 8\) mit \(x \geq 0\)<br>Im Heft: \(\frac{1}{x^3 + 8}\)', r'Das ist der Kehrwert von \(f(x)\). Richtig: \(f^{-1}(x) = \sqrt[3]{x - 8}\)', r'Das «hoch minus eins» in \(f^{-1}\) ist kein Exponent. Gesucht ist die Funktion, die \(f\) rückgängig macht:\[ x^3 = y - 8 \]\[ x = \sqrt[3]{y - 8} \]Kontrolle: \(f(1) = 9\) und \(f^{-1}(9) = \sqrt[3]{1} = 1\). Der Term im Heft gibt \(\frac{1}{737}\).', f"(None, {pr('x**3+8', 0, 1e4)}, gleich(1/(9**3+8), 1/737))", bedingung='x > 8.1', terme=False, werte=um('x**3+8', 0, 1e4)),
  t(r'\(f(x) = \sqrt{x} + 3\)<br>Im Heft: \(x^2 - 3\)', r'Die Schritte sind in der falschen Reihenfolge rückgängig gemacht. Richtig: \(f^{-1}(x) = (x - 3)^2\) mit \(x \geq 3\)', r'\(f\) zieht zuerst die Wurzel und addiert dann \(3\). Rückwärts kommt der letzte Schritt zuerst: \(3\) subtrahieren, dann quadrieren.\[ \sqrt{x} = y - 3 \]\[ x = (y - 3)^2 \]Kontrolle: \(f(4) = 5\) und \(f^{-1}(5) = 2^2 = 4\)', f"({pr('sqrt(x)+3', 0, 1e6)}, bereich('trifft(lambda t: sqrt(t)+3, 0, inf, x)'))", bedingung='x > 3.1', terme=False, werte=um('sqrt(x)+3', 0, 1e6)),
 ]),

 # ══ Kern: Wurzelfunktionen ═══════════════════════════════════════════════════════════
 dict(id='k25', kompetenz=K, stufe='kern', titel='Wo beginnt die Kurve?', rechner=False, lernen='p11', unbekannte='z', lang=True,
  auftrag=r'Bestimme die Definitionsmenge \(D\), die Wertemenge \(W\) und die Nullstelle von \(f\), falls es eine gibt.', teile=[
  t(r'\(f(x) = 6 - 2\sqrt{x - 1}\)', r'\(D = \left[1; \infty\right[\), \(W = \left]-\infty; 6\right]\), Nullstelle \(10\)', r'\(x - 1 \geq 0\), also \(x \geq 1\). Von \(6\) wird immer etwas subtrahiert, der grösste Wert ist \(6\).<br>Nullstelle:\[ 2\sqrt{x - 1} = 6 \]\[ \sqrt{x - 1} = 3 \]\[ x = 10 \]', "(bereich('definiert(lambda t: 6-2*sqrt(t-1), x)'), bereich('trifft(lambda t: 6-2*sqrt(t-1), 1, inf, x)'), *null(lambda x: 6-2*sqrt(x-1), 1, 40))", werte=dict(f='lambda x: 6-2*sqrt(x-1)', x='10')),
  t(r'\(f(x) = 3 - \sqrt{5 - x}\)', r'\(D = \left]-\infty; 5\right]\), \(W = \left]-\infty; 3\right]\), Nullstelle \(-4\)', r'\(5 - x \geq 0\), also \(x \leq 5\). Die Kurve endet rechts in \((5 \mid 3)\) und läuft nach links unten.<br>Nullstelle:\[ \sqrt{5 - x} = 3 \]\[ 5 - x = 9 \]\[ x = -4 \]', "(bereich('definiert(lambda t: 3-sqrt(5-t), x)'), bereich('trifft(lambda t: 3-sqrt(5-t), -inf, 5, x)'), *null(lambda x: 3-sqrt(5-x), -40, 5))", werte=dict(f='lambda x: 3-sqrt(5-x)', x='-4')),
  t(r'\(f(x) = \sqrt[4]{8 - 2x} + 1\)', r'\(D = \left]-\infty; 4\right]\), \(W = \left[1; \infty\right[\), keine Nullstelle', r'\(8 - 2x \geq 0\), also \(x \leq 4\). Eine vierte Wurzel ist nie negativ, darum ist der kleinste Wert \(1\). Die \(x\)-Achse wird nicht erreicht.', "(bereich('definiert(lambda t: wurzel(4, 8-2*t), x)'), bereich('trifft(lambda t: wurzel(4, 8-2*t)+1, -inf, 4, x)'), null(lambda x: wurzel(4, 8-2*x)+1, -40, 4) == [])", werte=dict(f='lambda x: wurzel(4, 8-2*x)+1'), bedingung='x < 4'),
 ]),

 dict(id='k26', kompetenz=K, stufe='kern', titel='Zuordnen: Verschobene Kurven', rechner=False, lernen='p11', bild=bild24(), bereich=(5.2, 9),
  auftrag='Welcher Term gehört zum Graphen? Vier Terme bleiben übrig.', auswahl=[r'\(\sqrt{x + 5} - 2\)', r'\(\sqrt{x - 5} - 2\)', r'\(3 - \sqrt{x + 1}\)', r'\(3 + \sqrt{x + 1}\)', r'\(3 - (x - 2)^{-2}\)', r'\(3 - (x + 2)^{-2}\)', r'\(-(x + 3)^3 - 1\)', r'\((x - 3)^3 - 1\)'], teile=[
  t('Graph A', r'\(\sqrt{x + 5} - 2\)', r'Eine Wurzelkurve mit dem Startpunkt \((-5 \mid -2)\). Der Radikand muss dort null sein, das ist \(x + 5\).', 'A24A(x)'),
  t('Graph B', r'\(3 - \sqrt{x + 1}\)', r'Der Startpunkt ist \((-1 \mid 3)\), und die Kurve fällt: Vor der Wurzel steht ein Minus.', 'A24B(x)'),
  t('Graph C', r'\(3 - (x - 2)^{-2}\)', r'Zwei Äste links und rechts der Asymptote \(x = 2\), beide unterhalb der Asymptote \(y = 3\): gerader negativer Exponent, negativer Faktor.', 'A24C(x)', werte=dict(x=['x', '2'], y='3'), terme=False),
  t('Graph D', r'\(-(x + 3)^3 - 1\)', r'Eine Kurve ohne Lücke, die überall fällt, mit der flachen Stelle in \((-3 \mid -1)\): ungerader positiver Exponent, negativer Faktor.', 'A24D(x)'),
 ]),

 dict(id='k27', kompetenz=K, stufe='kern', titel='Gleichung gesucht', rechner=False, lernen='p11', lang=True, bild=bild25(), auftrag=r'Bestimme \(f(x)\). In a) ist \(f(x) = a\sqrt{x - u} + v\).', teile=[
  t('Der Graph ist im Bild gezeichnet, die markierten Punkte liegen auf Gitterpunkten.', r'\(f(x) = 3\sqrt{x + 2} - 4\)', r'Der Startpunkt \((-2 \mid -4)\) gibt \(u = -2\) und \(v = -4\).<br>Der Punkt \((2 \mid 2)\) liefert \(a\):\[ a\sqrt{2 + 2} - 4 = 2 \]\[ 2a = 6 \]\[ a = 3 \]', 'A25(x)', werte=dict(f='lambda x: 3*sqrt(x+2)-4', a='3', u='-2', v='-4')),
  t(r'\(f(x) = a \cdot \sqrt[n]{x}\) geht durch \((16 \mid 6)\) und \((81 \mid 9)\).', r'\(f(x) = 3 \cdot \sqrt[4]{x}\)', r'Beide Punkte einsetzen: \(a \cdot \sqrt[n]{16} = 6\) und \(a \cdot \sqrt[n]{81} = 9\). Die zweite Gleichung durch die erste teilen, dann fällt \(a\) weg:\[ \sqrt[n]{\frac{81}{16}} = \frac{9}{6} = \frac{3}{2} \]\[ \left(\frac{3}{2}\right)^n = \frac{81}{16} \]\[ n = 4 \]Einsetzen: \(a \cdot \sqrt[4]{16} = 2a = 6\), also \(a = 3\).', 'wurzelfunktion((16, 6), (81, 9), x)', terme=False, werte=dict(f='lambda x: 3*x**0.25', a='3', n='4')),
  t(r'\(f(x) = a \cdot \sqrt[3]{x + b}\) hat die Nullstelle \(-5\) und geht durch \((3 \mid -4)\).', r'\(f(x) = -2 \cdot \sqrt[3]{x + 5}\)', r'Die Wurzel ist null, wenn der Radikand null ist: \(-5 + b = 0\), also \(b = 5\).<br>Der zweite Punkt liefert \(a\):\[ a \cdot \sqrt[3]{3 + 5} = -4 \]\[ 2a = -4 \]\[ a = -2 \]', '-4/kub(3 + 5)*kub(x + 5)', terme=False, werte=dict(f='lambda x: -2*kub(x+5)', a='-2', b='5')),
 ]),

 dict(id='k28', kompetenz=K, stufe='kern', titel='Mit dem Graphen lösen', rechner=False, lernen='p12', lang=True, bild=bild26(), auftrag=r'Das Bild zeigt den Graphen von \(f(x) = \sqrt{x + 5}\). Zeichne in a) bis c) die passende Gerade dazu, lies die Lösungsmenge ab und mach die Probe. Verwende in d) das Bild aus b).', bereich=(-4.5, 9), teile=[
  t(r'\(\sqrt{x + 5} = \frac{1}{2}x + 1\)', r'\(\mathbb{L} = \{4\}\)' + bild26('a'), r'Die Gerade \(g(x) = \frac{1}{2}x + 1\) schneidet die Kurve in \((4 \mid 3)\). Probe: \(\sqrt{4 + 5} = 3\) und \(\frac{1}{2} \cdot 4 + 1 = 3\)<br>Wer quadriert, findet zusätzlich \(-4\). Das ist eine Scheinlösung: Dort hat die Gerade den Wert \(-1\), die Kurve den Wert \(1\).', 'menge(*null(lambda x: F26(x)-(x/2+1), -5, 9))', schein=[-4], werte=dict(g='lambda x: x/2+1'), platz=10),
  t(r'\(\sqrt{x + 5} = \frac{1}{4}x + 2\)', r'\(\mathbb{L} = \{-4; 4\}\)' + bild26('b'), r'Die Gerade \(h(x) = \frac{1}{4}x + 2\) schneidet die Kurve in \((-4 \mid 1)\) und \((4 \mid 3)\).<br>Probe: \(\sqrt{-4 + 5} = 1\) und \(\frac{1}{4} \cdot (-4) + 2 = 1\)<br>Probe: \(\sqrt{4 + 5} = 3\) und \(\frac{1}{4} \cdot 4 + 2 = 3\)', 'menge(*null(lambda x: F26(x)-(x/4+2), -5, 9))', werte=dict(h='lambda x: x/4+2'), platz=10),
  t(r'\(\sqrt{x + 5} = -\frac{1}{2}x - 4\)', r'\(\mathbb{L} = \{\,\}\)' + bild26('c'), r'Die Gerade liegt für alle \(x \geq -5\) unter der \(x\)-Achse, die Kurve nie. Es gibt keinen Schnittpunkt.', 'menge(*null(lambda x: F26(x)-(-x/2-4), -5, 40))', platz=10),
  t(r'\(\sqrt{x + 5} \geq \frac{1}{4}x + 2\)', r'\(\mathbb{L} = \left[-4; 4\right]\)', r'Gesucht sind die Stellen, an denen die Kurve über der Geraden liegt oder sie schneidet. Das ist zwischen den beiden Schnittpunkten der Fall. Kontrolle bei \(x = -1\): \(\sqrt{-1 + 5} = 2\), die Gerade hat dort nur den Wert \(1.75\). Ausserhalb liegt die Gerade höher.', "bereich('definiert(F26, x) and F26(x) >= x/4+2-1e-9')", platz=10, werte=dict(x='-1')),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Umkehren mit mehr Schritten', rechner=False, lernen='p10', unbekannte='z', lang=True, bereich=(-9, 9),
  auftrag=r'Bestimme die Umkehrfunktion \(f^{-1}\) und ihre Definitionsmenge \(D\). Unter einer Wurzel soll nie eine negative Zahl stehen.', teile=[
  t(r'\(f(x) = 2\sqrt{9 - 3x} - 5\)', r'\(f^{-1}(x) = 3 - \frac{1}{12}(x + 5)^2\), \(D = \left[-5; \infty\right[\)', r'\(f\) ist für \(x \leq 3\) definiert, die Werte beginnen bei \(-5\).\[ \frac{y + 5}{2} = \sqrt{9 - 3x} \]\[ \frac{(y + 5)^2}{4} = 9 - 3x \]\[ 3x = 9 - \frac{(y + 5)^2}{4} \]\[ x = 3 - \frac{1}{12}(y + 5)^2 \]Dann \(x\) und \(y\) tauschen.', "(inv(lambda x: 2*sqrt(9-3*x)-5, -1e8, 3, x), bereich('trifft(lambda t: 2*sqrt(9-3*t)-5, -inf, 3, x)'))", bedingung='-4.9 < x < 2.9', werte=um('2*sqrt(9-3*x)-5', -1e8, 3)),
  t(r'\(f(x) = \frac{6}{\sqrt{x + 1}} + 2\)', r'\(f^{-1}(x) = \frac{36}{(x - 2)^2} - 1\), \(D = \left]2; \infty\right[\)', r'\(f\) ist für \(x \gt -1\) definiert. Der Bruch ist immer positiv, die Werte liegen also über \(2\).\[ y - 2 = \frac{6}{\sqrt{x + 1}} \]\[ \sqrt{x + 1} = \frac{6}{y - 2} \]\[ x + 1 = \frac{36}{(y - 2)^2} \]\[ x = \frac{36}{(y - 2)^2} - 1 \]Dann \(x\) und \(y\) tauschen.', "(inv(lambda x: 6/sqrt(x+1)+2, -1+1e-12, 1e9, x), bereich('x > 2'), all(trifft(lambda t: 6/sqrt(t+1)+2, -1+1e-12, inf, k/4) == (k/4 > 2) for k in range(-20, 200)))", bedingung='x > 2.3', werte=um('6/sqrt(x+1)+2', -1 + 1e-12, 1e9)),
  t(r'\(f(x) = (x - 1)^3\) mit \(x \leq 1\)', r'\(f^{-1}(x) = 1 - \sqrt[3]{-x}\), \(D = \left]-\infty; 0\right]\)', r'Für \(x \leq 1\) sind die Werte von \(f\) nicht positiv. Darum das Vorzeichen zuerst umdrehen:\[ -y = (1 - x)^3 \]Jetzt sind beide Seiten nicht negativ:\[ \sqrt[3]{-y} = 1 - x \]\[ x = 1 - \sqrt[3]{-y} \]Dann \(x\) und \(y\) tauschen.', "(inv(lambda x: (x-1)**3, -1e4, 1, x), bereich('trifft(lambda t: (t-1)**3, -inf, 1, x)'))", bedingung='x < -0.1', werte=um('(x-1)**3', -1e4, 1)),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Vier Stücke', rechner=False, lernen='p8', unbekannte='z', lang=True, bild=bildv2(), auftrag=r'Das Bild zeigt den Graphen von \(f(x) = \frac{1}{4}(x^2 - 4)^2\).', teile=[
  t(r'Auf welchen vier Intervallen ist \(f\) umkehrbar? Wähle jedes so gross wie möglich.', r'\(\left]-\infty; -2\right]\), \(\left[-2; 0\right]\), \(\left[0; 2\right]\), \(\left[2; \infty\right[\)', r'Umkehrbar ist \(f\) dort, wo der Graph nur steigt oder nur fällt. Er wechselt bei \(-2\), \(0\) und \(2\) die Richtung.', "(bereich('x <= -2'), bereich('-2 <= x <= 0'), bereich('0 <= x <= 2'), bereich('x >= 2'), all(monoton(V2, d) for d in (lambda x: x <= -2, lambda x: -2 <= x <= 0, lambda x: 0 <= x <= 2, lambda x: x >= 2)), not any(monoton(V2, d) for d in (lambda x: x <= -1, lambda x: -2 <= x <= 1, lambda x: -1 <= x <= 2, lambda x: x >= 1)))"),
  t(r'Bestimme \(f^{-1}\) und ihre Definitionsmenge \(D\), wenn \(f\) auf \(x \geq 2\) eingeschränkt ist.', r'\(f^{-1}(x) = \sqrt{4 + 2\sqrt{x}}\), \(D = \left[0; \infty\right[\)', r'\[ (x^2 - 4)^2 = 4y \]Für \(x \geq 2\) ist \(x^2 - 4\) nicht negativ:\[ x^2 - 4 = 2\sqrt{y} \]\[ x = \sqrt{4 + 2\sqrt{y}} \]Dann \(x\) und \(y\) tauschen. Die Werte von \(f\) beginnen bei \(0\).', "(inv(V2, 2, 1e4, x), bereich('trifft(V2, 2, 1e6, x)'))", bedingung='x > 2.1', terme=False, werte=dict(f='lambda x: V2(x)', f_inv='lambda y: inv(V2, 2, 1e4, y)', y='V2(x)')),
  t(r'Bestimme \(f^{-1}\) und \(D\), wenn \(f\) auf \(0 \leq x \leq 2\) eingeschränkt ist.', r'\(f^{-1}(x) = \sqrt{4 - 2\sqrt{x}}\), \(D = \left[0; 4\right]\)', r'Zwischen \(0\) und \(2\) ist \(x^2 - 4\) nicht positiv, darum steht ein Minus vor der Wurzel:\[ x^2 - 4 = -2\sqrt{y} \]\[ x = \sqrt{4 - 2\sqrt{y}} \]Dann \(x\) und \(y\) tauschen. Die Werte von \(f\) liegen hier zwischen \(f(2) = 0\) und \(f(0) = 4\).', "(inv(V2, 0, 2, x), bereich('trifft(V2, 0, 2, x)'))", bedingung='x < 1.9', terme=False, werte=dict(f='lambda x: V2(x)', f_inv='lambda y: inv(V2, 0, 2, y)', y='V2(x)')),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Eine Funktion genau untersucht', rechner=False, lernen='p11', unbekannte='z', lang=True, karo=60, auftrag=r'Gegeben ist \(f(x) = 5 - \sqrt{4x + 12}\).', teile=[
  t(r'Schreib \(f(x)\) in der Form \(a\sqrt{x - u} + v\). Mit welchen Abbildungen entsteht der Graph aus jenem von \(\sqrt{x}\)?', r'\(f(x) = -2\sqrt{x + 3} + 5\); in \(y\)-Richtung mit Faktor \(2\) strecken, an der \(x\)-Achse spiegeln, \(3\) nach links und \(5\) nach oben verschieben', r'Unter der Wurzel \(4\) ausklammern:\[ \sqrt{4x + 12} = \sqrt{4(x + 3)} = 2\sqrt{x + 3} \]Das Strecken und Spiegeln kommt vor dem Verschieben.', '(5 - sqrt(4*x + 12), None, 2, None, 3, 5)', terme=False, werte=dict(f='lambda x: 5-sqrt(4*x+12)')),
  t('Bestimme Definitionsmenge, Wertemenge und Nullstelle.', r'\(D = \left[-3; \infty\right[\), \(W = \left]-\infty; 5\right]\), Nullstelle \(\frac{13}{4}\)', r'Der Startpunkt ist \((-3 \mid 5)\), von dort fällt die Kurve.\[ \sqrt{4x + 12} = 5 \]\[ 4x + 12 = 25 \]\[ x = \frac{13}{4} \]', "(bereich('definiert(V3, x)'), bereich('trifft(V3, -3, inf, x)'), *null(V3, -3, 40))", werte=dict(x='13/4')),
  t(r'Bestimme die Umkehrfunktion \(f^{-1}\) und ihre Definitionsmenge \(D\).', r'\(f^{-1}(x) = \frac{1}{4}(5 - x)^2 - 3\), \(D = \left]-\infty; 5\right]\)', r'\[ \sqrt{4x + 12} = 5 - y \]\[ 4x + 12 = (5 - y)^2 \]\[ x = \frac{1}{4}(5 - y)^2 - 3 \]Dann \(x\) und \(y\) tauschen. \(D\) ist die Wertemenge von \(f\).', "(inv(V3, -3, 1e8, x), bereich('trifft(V3, -3, inf, x)'))", bedingung='x < 4.9', terme=False, werte=dict(f='lambda x: V3(x)', f_inv='lambda y: inv(V3, -3, 1e8, y)', y='V3(x)')),
  t(r'Zeichne den Graphen für \(-3 \leq x \leq 13\) genau. Bestimme dazu alle Punkte mit ganzzahligen Koordinaten.', r'\(A(-3 \mid 5)\), \(B(-2 \mid 3)\), \(C(1 \mid 1)\), \(E(6 \mid -1)\), \(F(13 \mid -3)\)' + bildv3(), r'Ist \(x\) ganz, so ist \(2\sqrt{x + 3}\) nur dann ganz, wenn \(x + 3\) eine Quadratzahl ist. Für \(-3 \leq x \leq 13\) sind das \(0\), \(1\), \(4\), \(9\) und \(16\). Dazu gehören:<br>\(f(-3) = 5 - 2 \cdot 0 = 5\)<br>\(f(-2) = 5 - 2 \cdot 1 = 3\)<br>\(f(1) = 5 - 2 \cdot 2 = 1\)<br>\(f(6) = 5 - 2 \cdot 3 = -1\)<br>\(f(13) = 5 - 2 \cdot 4 = -3\)', "tuple(punkt(i, round(V3(i), 9)) for i in range(-3, 14) if abs(V3(i) - round(V3(i))) < 1e-9)", bedingung='x < 13', platz=0, werte=dict(f='lambda x: V3(x)', A='(-3, 5)', B='(-2, 3)', C='(1, 1)', E='(6, -1)', F='(13, -3)')),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Fehlende Zahlen', rechner=False, lernen='p5', unbekannte='u', lang=True, auftrag='Bestimme die unbekannten Zahlen.', teile=[
  t(r'Der Graph von \(f(x) = \frac{a}{(x + b)^2} + c\) hat die Asymptoten \(x = 3\) und \(y = -2\) und geht durch \((1 \mid 1)\).', r'\(a = 12\), \(b = -3\), \(c = -2\)', r'An der senkrechten Asymptote ist der Nenner null: \(3 + b = 0\), also \(b = -3\). Die waagrechte Asymptote gibt \(c = -2\).<br>Der Punkt liefert \(a\):\[ \frac{a}{(1 - 3)^2} - 2 = 1 \]\[ \frac{a}{4} = 3 \]\[ a = 12 \]', '((1 + 2)*(1 - 3)**2, -3, -2)', terme=False, werte=dict(f='lambda x: 12/(x-3)**2-2', x=['1', '3'], y='-2')),
  t(r'Der Graph von \(f(x) = a\sqrt{x + b}\) geht durch \((1 \mid 6)\) und \((13 \mid 12)\).', r'\(a = 3\), \(b = 3\)', r'Einsetzen:\[ a\sqrt{1 + b} = 6 \]\[ a\sqrt{13 + b} = 12 \]Die zweite Gleichung durch die erste teilen, dann fällt \(a\) weg:\[ \frac{\sqrt{13 + b}}{\sqrt{1 + b}} = 2 \]\[ 13 + b = 4(1 + b) \]\[ 3b = 9 \]\[ b = 3 \]Aus der ersten Gleichung: \(2a = 6\), also \(a = 3\).', '(6/sqrt(1 + null(lambda x: 6*sqrt(13+x)-12*sqrt(1+x), 0, 40)[0]), null(lambda x: 6*sqrt(13+x)-12*sqrt(1+x), 0, 40)[0])', terme=False, werte=dict(f='lambda x: 3*sqrt(x+3)')),
  t(r'Der Graph von \(f(x) = (x - u)^4\) geht durch \((1 \mid 81)\). Gib alle Möglichkeiten für \(u\) an.', r'\(\mathbb{L} = \{-2; 4\}\)', r'\[ (1 - u)^4 = 81 \]Gerader Exponent, also zwei Fälle:\[ 1 - u = \pm 3 \]\(1 - u = 3\) gibt \(u = -2\), und \(1 - u = -3\) gibt \(u = 4\). Der Punkt liegt einmal auf dem rechten und einmal auf dem linken Ast.', 'menge(*null(lambda x: (1-x)**4-81))', terme=False, werte=dict(f='lambda x: (x+2)**4', x='1')),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Funktionen, die sich selbst umkehren', rechner=False, lernen='p7', unbekannte='z', lang=True, auftrag=r'Es gibt Funktionen mit \(f^{-1} = f\).', teile=[
  t(r'Für welche Zahl \(a\) ist \(f(x) = \frac{ax + 6}{x - 4}\) ihre eigene Umkehrfunktion?', r'\(a = 4\)', r'Die Umkehrfunktion bestimmen:\[ y(x - 4) = ax + 6 \]\[ xy - ax = 4y + 6 \]\[ x = \frac{4y + 6}{y - a} \]Nach dem Tausch von \(x\) und \(y\) steht \(\frac{4x + 6}{x - a}\) da. Der Vergleich mit \(\frac{ax + 6}{x - 4}\) gibt \(a = 4\).', '[k for k in range(-12, 13) if all(abs(((k*s+6)/(s-4)*k+6)/((k*s+6)/(s-4)-4) - s) < 1e-9 for s in (1, 2.3, 7.1))][0]', terme=False, bedingung='abs(x - 4) > 0.3', werte=dict(f='lambda x: (4*x+6)/(x-4)', y='(4*x+6)/(x-4)')),
  t(r'Bestimme die Umkehrfunktion von \(f(x) = \sqrt{16 - x^2}\) mit \(0 \leq x \leq 4\) und ihre Definitionsmenge \(D\). Was bedeutet das Ergebnis für den Graphen?', r'\(f^{-1}(x) = \sqrt{16 - x^2}\), \(D = \left[0; 4\right]\). Der Graph ist symmetrisch zur Geraden \(y = x\).', r'\[ y^2 = 16 - x^2 \]\[ x^2 = 16 - y^2 \]Wegen \(x \geq 0\) steht kein Minus vor der Wurzel:\[ x = \sqrt{16 - y^2} \]Dann \(x\) und \(y\) tauschen: Es entsteht wieder \(f\). Beim Spiegeln an \(y = x\) geht der Graph in sich selbst über. Er ist ein Viertelkreis mit dem Radius \(4\) um den Ursprung.', "(inv(lambda x: sqrt(16-x**2), 0, 4, x), bereich('trifft(lambda t: sqrt(16-t**2), 0, 4, x)'))", bedingung='x < 3.9', werte=dict(f='lambda x: sqrt(16-x**2)', f_inv='lambda y: inv(lambda x: sqrt(16-x**2), 0, 4, y)', y=['sqrt(16-x**2)', 'x'])),
 ]),

 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Lässt sich zurückrechnen?', rechner=False, lernen='p8', auftrag='Eine Zuordnung ist umkehrbar, wenn man vom zweiten Wert eindeutig auf den ersten schliessen kann. Richtig oder falsch: Die Zuordnung ist umkehrbar.', teile=[
  t(r'Geburtsdatum \(\to\) heutiges Alter in ganzen Jahren', 'Falsch', r'Wer heute \(17\) Jahre alt ist, kann an irgendeinem Tag eines ganzen Jahres geboren sein. Aus dem Alter allein folgt das Datum nicht.', 'einmal(lambda x: floor(x), lambda x: x > 0)'),
  t(r'Kantenlänge \(a\) eines Würfels \(\to\) Oberfläche des Würfels', 'Richtig', r'\(S = 6a^2\) ist auf ganz \(\mathbb{R}\) nicht umkehrbar, aber eine Kantenlänge ist immer positiv. Zu jeder Oberfläche gehört genau eine Kantenlänge: \(a = \sqrt{\frac{S}{6}}\).', 'einmal(lambda x: 6*x**2, lambda x: x > 0)', werte=dict(S='6*a**2')),
  t(r'Länge \(x\) einer Seite eines Rechtecks mit \(20\) cm Umfang \(\to\) Fläche des Rechtecks', 'Falsch', r'Zwei benachbarte Seiten sind zusammen \(10\) cm lang. Mit \(x = 3\) cm ist die Fläche \(3 \cdot 7 = 21\,\text{cm}^2\), mit \(x = 7\) cm ist sie \(7 \cdot 3 = 21\,\text{cm}^2\).', 'einmal(lambda x: x*(10-x), lambda x: 0 < x < 10)', werte=dict(x=['3', '7'])),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Welches Seil hält?', rechner=True, lernen='p10', auftrag=r'Für eine Sorte Stahlseile gilt ungefähr \(F = 0.5 \cdot d^2\). Dabei ist \(d\) der Durchmesser in mm und \(F\) die Kraft in kN, bei der das Seil reisst.', teile=[
  t(r'Bestimme \(d\) als Funktion von \(F\). Welche Frage beantwortet diese Funktion?', r'\(d = \sqrt{2F}\); sie sagt, wie dick ein Seil ist, das bei der Kraft \(F\) reisst.', r'\[ d^2 = 2F \]\[ d = \sqrt{2F} \]Ein Durchmesser ist positiv, darum steht kein Minus vor der Wurzel. Die Buchstaben werden nicht getauscht, weil sie für bestimmte Grössen stehen.', 'inv(lambda x: 0.5*x**2, 0, 1e4, F)', terme=False, werte=dict(d='sqrt(2*F)')),
  t(r'Ein Seil soll erst bei \(180\) kN reissen. Es gibt Seile mit \(16\), \(18\), \(20\) und \(22\) mm Durchmesser. Welches ist das dünnste, das genügt?', r'\(20\) mm', r'\[ d = \sqrt{2 \cdot 180} = \sqrt{360} \approx 19.0 \]Der Durchmesser muss mindestens \(19.0\) mm sein, das nächste dickere Seil hat \(20\) mm.<br>[[√(2×180)|18.97366596]]', 'min(s for s in (16, 18, 20, 22) if 0.5*s**2 >= 180)', terme=False, werte=dict(d='sqrt(360)')),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Dicker oder dünner Draht?', rechner=True, lernen='p6', lang=True, auftrag=r'Ein \(10\) m langer Kupferdraht mit dem Durchmesser \(d\) (in mm) hat ungefähr den Widerstand \(R = 0.22 \cdot d^{-2}\) (in Ohm).', teile=[
  t(r'Bestimme \(d\) als Funktion von \(R\).', r'\(d = \sqrt{\frac{0.22}{R}}\)', r'\[ R = \frac{0.22}{d^2} \]\[ d^2 = \frac{0.22}{R} \]\[ d = \sqrt{\frac{0.22}{R}} \]Ein Durchmesser ist positiv, darum steht kein Minus vor der Wurzel.', 'inv(lambda x: 0.22*x**-2, 1e-4, 1e4, R)', terme=False, werte=dict(d='sqrt(0.22/R)')),
  t(r'Der Widerstand darf höchstens \(0.05\) Ohm sein. Wie dick muss der Draht mindestens sein? Runde auf Zehntelmillimeter auf.', r'\(2.1\) mm', r'\[ d = \sqrt{\frac{0.22}{0.05}} = \sqrt{4.4} \approx 2.098 \]Ein dickerer Draht hat einen kleineren Widerstand, darum wird aufgerundet: \(2.1\) mm<br>[[√(0.22÷0.05)|2.097617696]]', 'ceil(10*inv(lambda x: 0.22*x**-2, 1e-4, 1e4, 0.05))/10', terme=False, werte=dict(d='sqrt(4.4)')),
  t(r'Ein anderer Draht ist gleich lang, aber nur halb so dick. Wie viel mal so gross ist sein Widerstand?', r'\(4\)-mal so gross', r'\(R\) ist proportional zu \(d^{-2}\). Der Faktor \(\frac{1}{2}\) beim Durchmesser gibt beim Widerstand den Faktor\[ \left(\frac{1}{2}\right)^{-2} = 2^2 = 4 \]', '(0.22*(1.3/2)**-2)/(0.22*1.3**-2)', terme=False),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Sprinkleranlage', rechner=False, lernen='p10', unbekannte='z', auftrag=r'Aus einer Sprinklerdüse fliessen \(Q = 80\sqrt{p}\) Liter Wasser pro Minute, wenn der Druck \(p\) (in bar) beträgt. Die Düse arbeitet bei \(1 \leq p \leq 4\).', lang=True, teile=[
  t(r'Bestimme den Druck als Funktion von \(Q\) und gib an, für welche \(Q\) sie gilt.', r'\(p = \frac{Q^2}{6400}\) für Werte von \(Q\) von \(80\) bis \(160\)', r'\[ \sqrt{p} = \frac{Q}{80} \]\[ p = \frac{Q^2}{6400} \]Bei \(1\) bar fliessen \(80\) Liter pro Minute, bei \(4\) bar sind es \(80 \cdot 2 = 160\). Das ist die Wertemenge der gegebenen Funktion und damit die Definitionsmenge der Umkehrfunktion.', "(inv(lambda x: 80*sqrt(x), 0, 9, Q), None, 80*sqrt(1), 80*sqrt(4))", terme=False, werte=dict(p='Q**2/6400')),
  t(r'Welcher Druck ist nötig, damit \(100\) Liter pro Minute fliessen? Gib das Resultat als Bruch an.', r'\(\frac{25}{16}\) bar', r'\[ p = \frac{100^2}{80^2} = \left(\frac{5}{4}\right)^2 = \frac{25}{16} \]Das sind knapp \(1.6\) bar.', 'inv(lambda x: 80*sqrt(x), 1, 4, 100)', terme=False, werte=dict(p='25/16')),
  t(r'Der Durchfluss soll um die Hälfte grösser werden. Mit welchem Faktor muss der Druck steigen?', r'\(\frac{9}{4}\)', r'\(p\) ist proportional zu \(Q^2\). Um die Hälfte grösser heisst mal \(\frac{3}{2}\):\[ \left(\frac{3}{2}\right)^2 = \frac{9}{4} \]Der Druck muss auf mehr als das Doppelte steigen.', 'inv(lambda x: 80*sqrt(x), 1, 4, 150)/inv(lambda x: 80*sqrt(x), 1, 4, 100)', terme=False),
 ]),

 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Wasser im Kanal', rechner=False, lernen='p10', bild=kanal(), lang=True, auftrag=r'Der Querschnitt eines Kanals hat die Form der Kurve \(y = a \cdot x^4\) (Masse in m). Der Kanal ist oben \(4\) m breit und \(1.6\) m tief. Das Wasser steht bis zur Höhe \(h\).', teile=[
  t(r'Bestimme \(a\).', r'\(a = \frac{1}{10}\)', r'Der rechte Rand liegt \(2\) m neben der Mitte und \(1.6\) m hoch:\[ a \cdot 2^4 = 1.6 \]\[ a = \frac{1.6}{16} = \frac{1}{10} \]', '1.6/2**4', terme=False),
  t(r'Bestimme die Breite \(b\) des Wasserspiegels als Funktion von \(h\).', r'\(b = 2 \cdot \sqrt[4]{10h}\)', r'Am rechten Rand des Wasserspiegels ist \(y = h\). Nach \(x\) auflösen:\[ \frac{1}{10}x^4 = h \]\[ x = \sqrt[4]{10h} \]Wegen der Symmetrie ist die Breite doppelt so gross: \(b = 2x\). Die Formel gilt für \(0 \leq h \leq 1.6\).', '2*inv(lambda x: 1.6/2**4*x**4, 0, 2, h)', terme=False, bedingung='h < 1.6', werte=dict(x='wurzel(4, 10*h)', y='h', b='2*wurzel(4, 10*h)')),
  t(r'Das Wasser sinkt auf einen Sechzehntel der Höhe. Wie ändert sich die Breite des Wasserspiegels?', r'Sie wird mit \(\frac{1}{2}\) multipliziert, also halbiert.', r'\[ 2 \cdot \sqrt[4]{10 \cdot \frac{h}{16}} = \frac{1}{\sqrt[4]{16}} \cdot 2 \cdot \sqrt[4]{10h} \]\[ = \frac{1}{2} \cdot 2 \cdot \sqrt[4]{10h} \]Der Boden ist flach: Auch wenn nur noch wenig Wasser da ist, bleibt der Wasserspiegel breit.', 'inv(lambda x: 0.1*x**4, 0, 2, 0.05)/inv(lambda x: 0.1*x**4, 0, 2, 0.8)', terme=False),
 ]),

 dict(id='a6', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Wie viel Energie braucht ein Tier?', rechner=True, lernen='p10', lang=True, auftrag=r'Ein Säugetier mit der Masse \(m\) (in kg) braucht in Ruhe ungefähr die Leistung \(P = 3.4 \cdot m^{\frac{3}{4}}\) (in W).', teile=[
  t(r'Bestimme \(m\) als Funktion von \(P\) und schätze damit, welche Masse ein Tier hat, das in Ruhe \(400\) W braucht. Runde auf Zehner.', r'\(m = \left(\frac{P}{3.4}\right)^{\frac{4}{3}}\), rund \(580\) kg', r'\[ m^{\frac{3}{4}} = \frac{P}{3.4} \]Beide Seiten hoch \(\frac{4}{3}\), denn \(\frac{3}{4} \cdot \frac{4}{3} = 1\):\[ m = \left(\frac{P}{3.4}\right)^{\frac{4}{3}} \]\[ \left(\frac{400}{3.4}\right)^{\frac{4}{3}} \approx 576 \]Das ist etwa die Masse eines Pferds.<br>[[(400÷3.4)^(4÷3)|576.4674177]]', '(inv(lambda x: 3.4*x**0.75, 0, 1e6, P), round(inv(lambda x: 3.4*x**0.75, 0, 1e6, 400), -1))', terme=False, werte=dict(m='(P/3.4)**(4/3)')),
  t(r'Zu welcher Potenz von \(m\) ist die Leistung pro Kilogramm proportional? Was heisst das für kleine Tiere?', r'Zu \(m^{-\frac{1}{4}}\). Je kleiner das Tier, desto mehr Leistung braucht es pro Kilogramm.', r'\[ \frac{P}{m} = 3.4 \cdot \frac{m^{\frac{3}{4}}}{m} = 3.4 \cdot m^{-\frac{1}{4}} \]Der Exponent ist negativ: Wird \(m\) kleiner, so wird der Wert grösser.', '3.4*m**0.75/m/3.4', terme=False, werte=dict(P='3.4*m**0.75')),
 ]),
]
