r"""Lernpfad 3.6 Betragsfunktionen (Schwerpunktfach, TALS-Ergänzung): Graph von |x|, a·|x − u| + v, Umklappen, abschnittsweise Schreibweise,
Gleichungen und Ungleichungen am Graphen. Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus
dem eigenen Material wiederholt.

Abgrenzung: Betragsgleichungen und -ungleichungen ohne Graphen gehören zu 2.2, Transformationen beliebiger Funktionen zu 3.1.

HILFEN    linie(f, a, b) Gerade durch zwei Punkte des Graphen; knick(f) Schnittpunkt der beiden äusseren Äste; steig(f, x) Steigung;
          null(f) alle Nullstellen, auch blosse Berührstellen; stuecke(f, x, …) prüft, dass die Bedingungen die Zahlengerade zerlegen, und liefert je
          Bedingung den Term, der aus drei Werten von f entsteht; gemeinsam(a, u, v, m, q) zählt die gemeinsamen Punkte von V und Gerade.
"""
import math
import re

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, graph_frei, tafel, zug

SEITE = dict(datei='lernpfade/betragsfunktionen.html', nr='3.6', titel='Betragsfunktionen', matrix='s3', nav='s3-6',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Graphen von |x| über das Umklappen und die abschnittsweise Schreibweise bis zu Gleichungen und '
                  'Ungleichungen am Graphen. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Geraden und Parabeln zeichnen, lineare und quadratische Gleichungen lösen, Intervalle wie \(\left]-2; 3\right]\) lesen.',
             vorlink=[('Präsentation Polynomfunktionen', 'praesentationen/polynomfunktionen.html'),
                      ('Themenseite Funktionen und Transformationen', 'schwerpunkt/s3-1-grundlagen.html')],
             kurz=['Die Funktion |x|', 'Verschieben und strecken', 'Betrag einer Funktion', 'Abschnittsweise schreiben', 'Gleichungen und Ungleichungen'],
             anwendung='Hier sind die fünf Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[20, 45, 30, 30, 45], vertiefung=[0, 14, 16, 12, 14], zusatz=[0, 12, 0, 6, 0], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.6-1'): 12, ('kern', '3.6-2'): 14, ('kern', '3.6-3'): 9, ('kern', '3.6-4'): 10, ('kern', '3.6-5'): 11,
          ('vertiefung', '3.6-2'): 3, ('vertiefung', '3.6-3'): 3, ('vertiefung', '3.6-4'): 2, ('vertiefung', '3.6-5'): 2,
          ('zusatz', '3.6-2'): 2, ('zusatz', '3.6-4'): 1, ('anwendung', ''): 10}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/betragsfunktionen.html#thema={n}') for n in range(1, 12)}


def t(text, resultat, loesung, pruefung, werte=None, f=None, g=None, x=None, **mehr):
    """Teilaufgabe; f und g sind Terme in x, x die Zahlen, die im Text und im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g)) if s})
    if x is not None:
        w['x'] = [str(z) for z in x] + ['x']
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


def faelle(name, *zeilen):
    """Abschnittsweise Schreibweise wie mit cases, aber jede Formel für sich: So rechnet der Selbsttest Terme und Bedingungen nach."""
    zelle = ''.join(rf'<span>\({term}\)</span><span>für \({bedingung}\)</span>' for term, bedingung in zeilen)
    klammer = r'\(\left\{\vphantom{\begin{matrix}' + r'\\'.join('A' * len(zeilen)) + r'\end{matrix}}\right.\)'
    return (f'<span style="display:inline-flex;align-items:center;white-space:nowrap;font-size:0.93em">\\({name}\\)<span style=\"margin:0 clamp(0.12em, 0.6vw, 0.3em)\">=</span>{klammer}'
            f'<span style="display:inline-grid;grid-template-columns:auto auto;gap:3px clamp(5px, 1.4vw, 12px);align-items:baseline">{zelle}</span></span>')


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def linie(f, a, b):
    return lambda x: f(a) + (f(b) - f(a)) / (b - a) * (x - a)


def steig(f, x):
    return f(x + 1) - f(x)


def knick(f, weit=40):
    """Knickpunkt einer Funktion mit genau zwei geraden Ästen: Schnittpunkt der äusseren Geraden."""
    a, b = steig(f, -weit), steig(f, weit)
    x = (f(-weit) - f(weit) + a * weit + b * weit) / (b - a)
    assert abs(f(x) - (f(weit) + b * (x - weit))) < 1e-9
    return round(x, 9), round(f(x), 9)


def null(f, von=-30, bis=30, n=60):
    """Alle Nullstellen einer stetigen Funktion: Vorzeichenwechsel durch Halbieren, Berührstellen auf dem Raster der Sechzigstel."""
    aus, xs = [], [von + i / n for i in range((bis - von) * n + 1)]
    for a, b in zip(xs, xs[1:]):
        if abs(f(a)) < 1e-9:
            aus.append(round(a, 9))
        elif abs(f(b)) >= 1e-9 and f(a) * f(b) < 0:
            for _ in range(80):
                m = (a + b) / 2
                a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
            aus.append(a)
    return aus


def scheitel(f):
    """Scheitel einer quadratischen Funktion aus drei Werten."""
    a, b = (f(1) + f(-1)) / 2 - f(0), (f(1) - f(-1)) / 2
    return round(-b / 2 / a, 9), round(f(-b / 2 / a), 9)


def stuecke(f, x, *bereiche, von=-12, bis=12):
    """Zu faelle(): None für Name und Klammer, dann je Bedingung (bereich(…)) der Term an der Stelle x und der Bereich."""
    aus = [None, None]
    stellen = [von + i / 12 for i in range(12 * (bis - von) + 1)]
    assert all(sum(b.gilt(z) for b in bereiche) == 1 for z in stellen), 'Bedingungen zerlegen die Zahlengerade nicht'
    for b in bereiche:
        z = [s for s in stellen if b.gilt(s)]
        p, q, r = z[0], z[len(z) // 2], z[-1]
        poly = lambda s, p=p, q=q, r=r: (f(p) * (s - q) * (s - r) / (p - q) / (p - r) + f(q) * (s - p) * (s - r) / (q - p) / (q - r)
                                         + f(r) * (s - p) * (s - q) / (r - p) / (r - q))
        assert all(abs(poly(s) - f(s)) < 1e-7 for s in z), f'{b.text}: kein einheitlicher Term'
        aus += [poly(x), b]
    return tuple(aus)


def gemeinsam(a, u, v, m, q):
    """Anzahl gemeinsamer Punkte von y = a·|x − u| + v und y = mx + q."""
    n = 0
    for s in (1, -1):                                            # Ast rechts (mit Knick) und links (ohne Knick)
        d, c = s * a - m, m * u + q - v                          # (s·a − m)·h = c mit h = x − u
        if abs(d) < 1e-9:
            if abs(c) < 1e-9:
                return math.inf
            continue
        h = c / d
        n += h >= -1e-9 if s == 1 else h < -1e-9
    return n


def welches(bilder, f):
    """Name des Bildes, dessen gezeichnete Funktion mit f übereinstimmt."""
    passt = [n for n, g in bilder.items() if all(abs(g(k / 7) - f(k / 7)) < 1e-9 for k in range(-28, 29))]
    assert len(passt) == 1
    return passt[0]


def rhombus(p, r):
    """Flächeninhalt von p·|x − u| + r·|y| ≤ c mit c = 1: Summe schmaler Streifen."""
    n = 20000
    return lambda c: round(sum(2 * max(0, c - p * abs((i + 0.5) / n * 4 * c - 2 * c)) / r for i in range(n)) * 4 * c / n, 5)


HILFEN = dict(tief=lambda q: min((k / 4) ** 2 - 2 * k + q for k in range(33)), linie=linie, steig=steig, knick=knick, null=null, scheitel=scheitel, stuecke=stuecke, gemeinsam=gemeinsam, zug=zug, rhombus=rhombus,
              vform=lambda u, v, px, py: (lambda x: v + (py - v) / abs(px - u) * abs(x - u)))


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def bild(alt, fenster, *kurven, punkte=(), einheit=(22, 22), text=(1, 1), **rest):
    return graph_frei(alt, fenster, kurven, punkte, einheit=einheit, text=text, **rest)


def P(x, y, name='', dx=9, dy=-8, **rest):
    return dict(x=x, y=y, name=name, dx=dx, dy=dy, **rest)


def ruecke(svg, **zahlen):
    """Achsenzahlen versetzen, die in einem Knick stehen: Name x1 für 1 und xm3 für −3 auf der x-Achse, y2 auf der y-Achse; Wert (dx, dy) in Pixeln oder None für weglassen."""
    for name, wohin in zahlen.items():
        zahl = name[1:].replace('m', '−')
        anker = 'middle' if name[0] == 'x' else '(?:start|end)'
        m = [z for z in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*text-anchor="' + anker + '"[^>]*>' + zahl + '</text>', svg)]
        assert len(m) == 1, (name, len(m))
        neu = '' if wohin is None else m[0][0].replace(f'x="{m[0][1]}"', f'x="{float(m[0][1]) + wohin[0]:g}"').replace(f'y="{m[0][2]}"', f'y="{float(m[0][2]) + wohin[1]:g}"')
        svg = svg.replace(m[0][0], neu)
    return svg


def grau(f, von, bis):
    """Weggeklapptes Stück von f: strichliert."""
    return dict(f=f, von=von, bis=bis, farbe=GRAU, art='5 5')


V6 = {'Graph A': lambda x: -abs(x - 2) + 3, 'Graph B': lambda x: 0.5 * abs(x) - 2, 'Graph C': lambda x: -2 * abs(x + 1) + 2}
BILD6 = tafel([(n, bild(alt, (-7, 8, -4, 5), V6[n], punkte=[p], einheit=(12, 12), text=(2, 2))) for n, alt, p in (
    ('Graph A', 'Nach unten geöffneter Graph mit zwei geraden Ästen, Spitze (2 | 3), er geht durch (−1 | 0) und (5 | 0).', (2, 3)),
    ('Graph B', 'Nach oben geöffneter, flacher Graph mit zwei geraden Ästen, Spitze (0 | −2), er geht durch (−4 | 0) und (4 | 0).', (0, -2)),
    ('Graph C', 'Nach unten geöffneter, steiler Graph mit zwei geraden Ästen, Spitze (−1 | 2), er geht durch (−2 | 0) und (0 | 0).', (-1, 2)))], 3, 150)
BILD10 = tafel([
    ('Graph A', bild('Nach oben geöffneter Graph mit zwei geraden Ästen, Spitze (−2 | −3), er geht durch (2 | 3).', (-6, 4, -4, 5), lambda x: 1.5 * abs(x + 2) - 3, punkte=[(-2, -3), (2, 3)], einheit=(20, 20))),
    ('Graph B', bild('Nach unten geöffneter Graph mit zwei geraden Ästen, Spitze (1 | 4), er geht durch (4 | 2).', (-4, 6, -2, 6), lambda x: -2 / 3 * abs(x - 1) + 4, punkte=[(1, 4), (4, 2)], einheit=(20, 20)))], 2, 220)
F13 = lambda x: 0.5 * (x + 1) * (x - 3)
V13 = {'Bild A': lambda x: -F13(x), 'Bild B': lambda x: abs(F13(x)) - 2, 'Bild C': lambda x: abs(F13(x) - 2), 'Bild D': lambda x: abs(F13(x)), 'Bild E': lambda x: -abs(F13(x))}
BILD13 = (bild('Graph von f: nach oben geöffnete Parabel durch (−1 | 0) und (3 | 0) mit dem Scheitel (1 | −2).', (-4, 6, -4, 5), dict(f=F13, farbe=ORANGE, name='f', bei=4.2, dx=10, dy=4),
               punkte=[(-1, 0), (1, -2), (3, 0)], einheit=(17, 17), text=(2, 1))
          + tafel([(n, bild(alt, (-4, 6, -5, 5), V13[n], einheit=(13, 13), text=(2, 2))) for n, alt in (
              ('Bild A', 'Nach unten geöffnete Parabel durch (−1 | 0) und (3 | 0) mit dem Scheitel (1 | 2).'),
              ('Bild B', 'W-förmiger Graph mit Knicken bei (−1 | −2) und (3 | −2), dazwischen ein Bogen bis (1 | 0).'),
              ('Bild C', 'W-förmiger Graph mit zwei Knicken auf der x-Achse knapp vor −1.8 und 3.8, dazwischen ein Bogen bis (1 | 4).'),
              ('Bild D', 'W-förmiger Graph mit Knicken bei (−1 | 0) und (3 | 0), dazwischen ein Bogen bis (1 | 2).'),
              ('Bild E', 'M-förmiger Graph mit Knicken bei (−1 | 0) und (3 | 0), dazwischen ein Bogen bis (1 | −2) nach unten.'))], 3, 150))
HILFEN['b13'] = lambda f: welches(V13, f)
HILFEN['f13'] = F13
G15 = [(lambda x: 2 * x + 7, -5, -2), (lambda x: 1 - x, -2, 3), (lambda x: 0.5 * x - 2, 3, 6)]
HILFEN['g15'] = lambda x: 2 * x + 7 if x < -2 else 1 - x if x <= 3 else x / 2 - 2
BILD15 = bild('Graph aus drei geraden Stücken: von (−5 | −3) nach (−2 | 3), weiter nach (3 | −2) und nach einem Sprung von (3 | −0.5) nach (6 | 1).', (-6, 7, -4, 4),
              *[dict(f=f, von=a, bis=b, farbe=BLAU) for f, a, b in G15], punkte=[P(3, -2, farbe=BLAU), P(3, -0.5, farbe=BLAU, offen=True)])
BILD18 = bild('Graph von f mit zwei geraden Ästen und der Spitze (−1 | −3), dazu eine steigende Gerade g durch (−1 | 0).', (-6, 5, -4, 6),
              dict(f=lambda x: 2 * abs(x + 1) - 3, name='f', bei=-4.4, dx=-14, dy=2), dict(f=lambda x: x + 1, name='g', bei=3.9, dx=4, dy=20), einheit=(26, 24))
BILD20 = ruecke(bild('W-förmiger Graph mit Knicken bei (−5 | 0) und (0 | 0), dazwischen ein Bogen, der bei −2.5 am höchsten ist.', (-8, 3, -1, 10), lambda x: abs(x * x + 5 * x), punkte=[(-5, 0), (0, 0)], einheit=(26, 20)), y1=None, y2=None)
ZWEI = lambda alt, fenster, f, g, punkte, **rest: bild(alt, fenster, dict(f=f), dict(f=g), punkte=punkte, **rest)
KENN = zug((-3, 3), (1, 3), (4, -3), (8, -3))
BILDZ2 = bild('Waagrecht auf der Höhe 3 bis (1 | 3), dann gerade hinunter bis (4 | −3), danach waagrecht auf der Höhe −3.', (-3, 8, -5, 5), dict(f=KENN, von=-3, bis=8), punkte=[(1, 3), (4, -3)], einheit=(24, 20))
BILDA2 = bild('Querschnitt des Grabens: Boden waagrecht bis (0 | 0), dann gerade hinunter bis (1.2 | −0.9) und gerade hinauf bis (2.4 | 0), danach waagrecht.', (-0.4, 2.8, -1.2, 0.6),
              dict(f=zug((-0.4, 0), (0, 0), (1.2, -0.9), (2.4, 0), (2.8, 0)), von=-0.4, bis=2.8), schritt=(0.4, 0.3), einheit=(95, 95))
BILDA3 = bild('Ein Lichtstrahl startet bei (0 | 30), trifft die x-Achse bei (40 | 0), steigt danach wieder und endet an einer senkrechten Wand bei 100.', (0, 110, 0, 60),
              dict(f=zug((0, 30), (40, 0), (100, 45)), von=0, bis=100, farbe=ORANGE), punkte=[P(0, 30), P(40, 0)], schritt=(10, 10), einheit=(2.7, 2.7), text=(2, 2), senk=[(100, '')],
              achsen=('x', 'y'))
BILDA4 = bild('Temperatur T über der Zeit t: gerade von (0 | 20) nach (5 | 970), waagrecht bis (7 | 970), gerade hinunter bis (12 | 470).', (0, 13, 0, 1100),
              dict(f=zug((0, 20), (5, 970), (7, 970), (12, 470)), von=0, bis=12), punkte=[(0, 20), (5, 970), (7, 970), (12, 470)], schritt=(1, 100), einheit=(22, 0.18), text=(1, 2), achsen=('t', 'T'))

RAUTE = lambda alt, u, a, b, fenster: bild(alt, fenster, *[dict(f=lambda x, s=s: s * b * (1 - abs(x - u) / a), von=u - a, bis=u + a, farbe=BLAU) for s in (1, -1)],
                                           punkte=[(u - a, 0), (u + a, 0), (u, b), (u, -b)])

AUFGABEN = [

 # ══ 3.6-1 Die Funktion |x|: Kern (5 Aufgaben, 12 Teile) ═══════════════════════════════════════════
 dict(id='k1', kompetenz='3.6-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p3',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(-|x|\) ist für keine Zahl \(x\) positiv.', 'Richtig', r'\(|x|\) ist nie negativ. Das Minus davor macht aus jedem positiven Wert einen negativen. Für \(x = 0\) ist der Wert \(0\), und \(0\) ist nicht positiv.',
    'all(-abs(z) <= 0 for z in (-7, -0.2, 0, 0.3, 9))'),
  t(r'Für jede Zahl \(x\) gilt \(|-4x| = -4 \cdot |x|\).', 'Falsch', r'Gegenbeispiel mit \(x = 1\): Links steht \(|-4| = 4\), rechts \(-4 \cdot |1| = -4\).<br>Richtig ist \(|-4x| = 4 \cdot |x|\). Vor den Betrag kommt der Betrag des Faktors.',
    'all(gleich(abs(-4*z), -4*abs(z)) for z in (-2, 1, 5))'),
  t(r'An der Stelle \(0\) hat der Graph von \(y = |x|\) die Steigung \(0\), weil dort sein tiefster Punkt liegt.', 'Falsch',
    r'Das gilt für den Scheitel der Parabel \(y = x^2\). Der Graph von \(y = |x|\) hat bei \(0\) einen Knick: Links davon ist die Steigung \(-1\), rechts \(1\). Im Knick selbst gibt es keine Steigung.', 'steig(abs, -1) == 0 or steig(abs, 0) == 0', werte=dict(y=['x**2', 'abs(x)'])),
  t(r'Jede waagrechte Gerade \(y = c\) mit \(c \neq 0\) schneidet den Graphen von \(y = |x|\) in genau zwei Punkten.', 'Falsch',
    r'Das gilt nur für \(c \gt 0\). Gegenbeispiel: Die Gerade \(y = -1\) verläuft unter der \(x\)-Achse und trifft den Graphen nie.', 'all(len(null(lambda z: abs(z) - c)) == 2 for c in (-1, 2, 5))', werte=dict(c=['-1', '1'], y='-1')),
 ]),

 dict(id='k2', kompetenz='3.6-1', stufe='kern', titel='Werte berechnen', rechner=False, lernen='p1',
  auftrag='Berechne. Gib das Resultat exakt und ohne Betragsstriche an.', teile=[
  t(r'\(-\left|-3.5\right| \cdot |2 - 6|\)', r'\(-14\)', r'Zuerst die Beträge: \(\left|-3.5\right| = 3.5\) und \(|2 - 6| = \left|-4\right| = 4\). Das Minus vor dem ersten Betrag bleibt:\[ -3.5 \cdot 4 = -14 \]', '-abs(-3.5)*abs(2 - 6)'),
  t(r'\(\left|\sqrt{7} - 3\right|\)', r'\(3 - \sqrt{7}\)', r'Entscheidend ist das Vorzeichen des Terms im Betrag. Wegen \(7 \lt 9\) ist \(\sqrt{7} \lt 3\), der Term ist also negativ. Darum dreht der Betrag das Vorzeichen des ganzen Terms:\[ -(\sqrt{7} - 3) = 3 - \sqrt{7} \]', 'abs(sqrt(7) - 3)'),
 ]),

 dict(id='k3', kompetenz='3.6-1', stufe='kern', titel='Schreiben und zeichnen', rechner=False, lernen='p3', karo=60, lang=True, terme=False,
  auftrag=r'Schreib die Funktion ohne Betragsstriche, mit einer Zeile für \(x \geq 0\) und einer Zeile für \(x \lt 0\). Zeichne dann den Graphen für \(-4 \leq x \leq 4\).', teile=[
  t(r'\(f(x) = |x|\)', faelle('f(x)', ('x', r'x \geq 0'), ('-x', r'x \lt 0')) + '<br>' + bild('Zwei gerade Äste von (−4 | 4) nach (0 | 0) und weiter nach (4 | 4).', (-5, 5, -1, 5), dict(f=abs, von=-4, bis=4), punkte=[(-4, 4), (0, 0), (4, 4)]),
    r'Eine Zahl \(x \geq 0\) bleibt, wie sie ist. Bei \(x \lt 0\) dreht der Betrag das Vorzeichen, zum Beispiel \(f(-4) = -(-4) = 4\).<br>Rechts liegt die Gerade \(y = x\) mit der Steigung \(1\), links die Gerade \(y = -x\) mit der Steigung \(-1\). Sie treffen sich im Knickpunkt \(K(0 \mid 0)\).',
    "stuecke(abs, x, bereich('x >= 0'), bereich('x < 0'))", f='abs(x)', x=[2, -4], werte=dict(K='punkt(0, 0)', y=['x', '-x']), platz=18),
  t(r'\(f(x) = \frac{3}{2}|x| - \frac{1}{2}x\)', faelle('f(x)', ('x', r'x \geq 0'), ('-2x', r'x \lt 0')) + '<br>' + bild('Zwei gerade Äste: steil von (−4 | 8) nach (0 | 0), flacher weiter nach (4 | 4).', (-5, 5, -1, 9), dict(f=lambda x: 1.5 * abs(x) - 0.5 * x, von=-4, bis=4), punkte=[(-4, 8), (0, 0), (4, 4)], einheit=(22, 20)),
    r'Für \(x \geq 0\) ist \(|x| = x\):\[ f(x) = \frac{3}{2}x - \frac{1}{2}x = x \]Für \(x \lt 0\) ist \(|x| = -x\):\[ f(x) = \frac{3}{2} \cdot (-x) - \frac{1}{2}x = -2x \]Die Äste haben die Steigungen \(-2\) und \(1\). Der Graph ist nicht mehr symmetrisch zur \(y\)-Achse.',
    "stuecke(lambda z: 1.5*abs(z) - 0.5*z, x, bereich('x >= 0'), bereich('x < 0'))", f='1.5*abs(x) - 0.5*x', x=[2, -4], platz=22),
 ]),

 dict(id='k4', kompetenz='3.6-1', stufe='kern', titel='Stellen gesucht', rechner=False, lernen='p3', terme=False,
  auftrag=r'Gegeben ist \(f(x) = |x|\). Für welche Zahlen \(x\) gilt die Gleichung? Denk an den Graphen.', teile=[
  t(r'\(f(x) + x = 10\)', r'\(\mathbb{L} = \{5\}\)', r'Rechts von null ist \(f(x) = x\):\[ x + x = 10 \]\[ x = 5 \]Links von null ist \(f(x) = -x\), und \(-x + x = 0\) ist nie \(10\).', 'menge(*null(lambda z: abs(z) + z - 10))', f='abs(x)', x=[5, -2]),
  t(r'\(f(x) = -x\)', r'\(\mathbb{L} = \left]-\infty; 0\right]\)', r'Die Gerade \(y = -x\) fällt mit dem linken Ast zusammen. Für jede negative Zahl stimmt die Gleichung also, und auch für \(0\), denn \(-0 = 0\). Rechts von null ist \(f(x)\) positiv, \(-x\) aber negativ.',
    "bereich('abs(abs(x) + x) < 1e-9')", f='abs(x)', x=[-3], werte=dict(y='3')),
 ]),

 dict(id='k5', kompetenz='3.6-1', stufe='kern', titel='Abstände', rechner=False, lernen='p2', terme=False, lang=True,
  auftrag='Löse mit dem Abstand auf der Zahlengeraden.', teile=[
  t(r'Schreib den Abstand der Zahl \(x\) von der Zahl \(-4\) mit einem Betrag. Für welche Zahlen \(x\) ist er \(9\)?', r'\(|x + 4|\); \(\mathbb{L} = \{-13; 5\}\)',
    r'Der Abstand zweier Zahlen ist der Betrag ihrer Differenz:\[ |x - (-4)| = |x + 4| \]Von \(-4\) aus geht man \(9\) nach links und \(9\) nach rechts: \(-4 - 9 = -13\) und \(-4 + 9 = 5\).', '(abs(x - (-4)), menge(*null(lambda z: abs(z - (-4)) - 9)))'),
  t(r'An welcher Stelle schneiden sich die Graphen von \(y = |x + 3|\) und \(y = |x - 8|\)?', r'\(x = \frac{5}{2}\)',
    r'\(|x + 3|\) ist der Abstand von \(x\) zu \(-3\), \(|x - 8|\) der Abstand zu \(8\). Gleich gross sind sie in der Mitte:\[ x = \frac{-3 + 8}{2} = \frac{5}{2} \]Beide Funktionen haben dort den Wert \(\frac{11}{2}\).', 'null(lambda z: abs(z + 3) - abs(z - 8))[0]', werte=dict(y='11/2')),
 ]),

 # ══ 3.6-2 Verschieben und strecken: Kern (5 Aufgaben, 14 Teile) ═══════════════════════════════════
 dict(id='k6', kompetenz='3.6-2', stufe='kern', titel='Zuordnen: Welcher Term passt?', rechner=False, lernen='p4', bild=BILD6,
  auftrag='Welcher Term gehört zum Graphen? Vier Terme bleiben übrig.',
  auswahl=[r'\(|x + 3| + 1\)', r'\(|x - 3| + 1\)', r'\(-|x - 2| + 3\)', r'\(-|x + 2| + 3\)', r'\(\frac{1}{2}|x| - 2\)', r'\(2|x| - 2\)', r'\(-2|x + 1| + 2\)'], teile=[
  t('Graph A', r'\(-|x - 2| + 3\)', r'Der Knickpunkt \(K(2 \mid 3)\) liefert \(u = 2\) und \(v = 3\), im Betrag steht also \(x - 2\). Der Graph ist nach unten geöffnet, der Faktor ist negativ. Pro Schritt nach rechts geht es um \(1\) hinunter: Der Faktor ist \(-1\).', 'A6(x)', werte=dict(K='punkt(2, 3)', u='2', v='3')),
  t('Graph B', r'\(\frac{1}{2}|x| - 2\)', r'Der Knickpunkt \(K(0 \mid -2)\) liegt auf der \(y\)-Achse: \(u = 0\) und \(v = -2\). Vom Knick aus \(4\) nach rechts geht es um \(2\) hinauf, die Steigung ist \(\frac{2}{4} = \frac{1}{2}\).', 'B6(x)', werte=dict(K='punkt(0, -2)', u='0', v='-2')),
  t('Graph C', r'\(-2|x + 1| + 2\)', r'Der Knickpunkt ist \(K(-1 \mid 2)\), der Graph ist nach unten geöffnet. Ein Schritt nach rechts führt um \(2\) hinunter bis zum Ursprung: Der Faktor ist \(-2\).', 'C6(x)', werte=dict(K='punkt(-1, 2)')),
 ]),

 dict(id='k7', kompetenz='3.6-2', stufe='kern', titel='Graphen beschreiben', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Bestimme den Knickpunkt \(K\), die Steigungen des linken und des rechten Astes und die Wertemenge \(W\).', teile=[
  t(r'\(f(x) = 1 - \frac{2}{3}|x - 5|\)', r'\(K(5 \mid 1)\), links \(\frac{2}{3}\), rechts \(-\frac{2}{3}\), \(W = \left]-\infty; 1\right]\)',
    r'Umgestellt: \(f(x) = -\frac{2}{3}|x - 5| + 1\), also \(a = -\frac{2}{3}\), \(u = 5\) und \(v = 1\).<br>Der Faktor \(a\) ist die Steigung des rechten Astes, der linke hat die Steigung \(-a = \frac{2}{3}\).<br>Wegen \(a \lt 0\) ist der Graph nach unten geöffnet, der Knickpunkt ist der höchste Punkt. Alle Werte bis \(1\) kommen vor.',
    "(punkt(*knick(lambda z: 1 - 2/3*abs(z - 5))), steig(lambda z: 1 - 2/3*abs(z - 5), 0), steig(lambda z: 1 - 2/3*abs(z - 5), 8), bereich('x <= 1'))", f='1 - 2/3*abs(x - 5)', werte=dict(a='-2/3', u='5', v='1')),
  t(r'\(f(x) = |6 - 3x| + 2\)', r'\(K(2 \mid 2)\), links \(-3\), rechts \(3\), \(W = \left[2; \infty\right[\)',
    r'Der Knick liegt dort, wo der Term im Betrag null ist:\[ 6 - 3x = 0 \]\[ x = 2 \]\(f(2) = 0 + 2 = 2\), also \(K(2 \mid 2)\).<br>Den Faktor \(-3\) ausklammern:\[ \left|-3(x - 2)\right| = 3|x - 2| \] Die Steigungen sind \(-3\) und \(3\).<br>Der Betrag ist mindestens \(0\), darum ist \(f(x) \geq 2\).',
    "(punkt(*knick(lambda z: abs(6 - 3*z) + 2)), steig(lambda z: abs(6 - 3*z) + 2, 0), steig(lambda z: abs(6 - 3*z) + 2, 8), bereich('x >= 2'))", f='abs(6 - 3*x) + 2', x=[2]),
 ]),

 dict(id='k8', kompetenz='3.6-2', stufe='kern', titel='Zwei Graphen zeichnen', rechner=False, lernen='p4', karo=60, lang=True, terme=False,
  auftrag=r'Zeichne den Graphen ohne Wertetabelle und gib den Knickpunkt \(K\) an.', teile=[
  t(r'\(f(x) = 5 - 2|x - 3|\)', r'\(K(3 \mid 5)\)' + bild('Nach unten geöffneter Graph mit dem Knickpunkt K(3 | 5) durch (0 | −1) und (5 | 1).', (-1, 8, -4, 6), lambda x: 5 - 2 * abs(x - 3), punkte=[P(3, 5, 'K', 12, 2), (2, 3), (4, 3), (0, -1)]),
    r'\(u = 3\), \(v = 5\) und \(a = -2\): Der Graph ist nach unten geöffnet. Von \(K(3 \mid 5)\) aus \(1\) zur Seite und \(2\) hinunter liefert die Punkte \(A(2 \mid 3)\) und \(B(4 \mid 3)\).<br>Kontrolle: \(f(0) = 5 - 2 \cdot 3 = -1\)', 'punkt(*knick(lambda z: 5 - 2*abs(z - 3)))', f='5 - 2*abs(x - 3)', werte=dict(u='3', v='5', a='-2', A='punkt(2, 5 - 2*abs(2 - 3))', B='punkt(4, 5 - 2*abs(4 - 3))'), platz=0),
  t(r'\(f(x) = \left|2 - \frac{1}{2}x\right| - 1\)', r'\(K(4 \mid -1)\)' + bild('Nach oben geöffneter, flacher Graph mit dem Knickpunkt K(4 | −1) durch (0 | 1), (2 | 0) und (6 | 0).', (-3, 10, -2, 4), lambda x: abs(2 - x / 2) - 1, punkte=[P(4, -1, 'K', 10, 14), (0, 1), (2, 0), (6, 0)]),
    r'Der Term im Betrag ist null für \(x = 4\), und \(f(4) = -1\).<br>Mit \(\left|2 - \frac{1}{2}x\right| = \frac{1}{2}|x - 4|\) sind die Steigungen \(-\frac{1}{2}\) und \(\frac{1}{2}\). Auf \(2\) Schritte zur Seite geht es um \(1\) hinauf. Der Graph geht durch \((2 \mid 0)\) und \((6 \mid 0)\).', 'punkt(*knick(lambda z: abs(2 - z/2) - 1))', f='abs(2 - x/2) - 1', x=[4], platz=0),
 ]),

 dict(id='k9', kompetenz='3.6-2', stufe='kern', titel='Graph und Achsen', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='Rechne. Eine Skizze hilft.', teile=[
  t(r'Der Graph von \(f(x) = 6 - |4x - 2|\) und die \(x\)-Achse begrenzen ein Dreieck. Bestimme seine Ecken und seinen Flächeninhalt \(F\).', r'\(A(-1 \mid 0)\), \(B(2 \mid 0)\), \(C(\frac{1}{2} \mid 6)\); \(F = 9\)',
    r'Zwei Ecken sind die Schnittpunkte mit der \(x\)-Achse, also die Nullstellen:\[ |4x - 2| = 6 \]\(4x - 2 = 6\) gibt \(x = 2\).<br>\(4x - 2 = -6\) gibt \(x = -1\).<br>Die dritte Ecke ist der Knickpunkt. Dort ist \(4x - 2 = 0\), also \(x = \frac{1}{2}\) und \(f(\frac{1}{2}) = 6\).<br>Die Grundseite ist \(2 - (-1) = 3\) lang, die Höhe ist \(6\):\[ F = \frac{3 \cdot 6}{2} = 9 \]',
    '(*[punkt(z, 0) for z in null(lambda z: 6 - abs(4*z - 2))], punkt(*knick(lambda z: 6 - abs(4*z - 2))), sum(max(0, 6 - abs(4*(k + 0.5)/1000 - 2))/1000 for k in range(-2000, 3000)))', f='6 - abs(4*x - 2)', x=[2, -1, '1/2'], platz=30),
  t(r'In welchen Punkten schneidet der Graph von \(f(x) = \frac{1}{4}|x + 2| + 1\) die Achsen?', r'nur in \(P(0 \mid \frac{3}{2})\)', r'\(y\)-Achse: \(f(0) = \frac{1}{4} \cdot 2 + 1 = \frac{3}{2}\)<br>\(x\)-Achse: Der Knickpunkt \(K(-2 \mid 1)\) liegt darüber, und der Graph ist nach oben geöffnet. Er erreicht die \(x\)-Achse nie.<br>Rechnerisch: Für eine Nullstelle müsste der Betrag \(-4\) sein. Das ist unmöglich.',
    '(punkt(0, abs(0 + 2)/4 + 1), len(null(lambda z: abs(z + 2)/4 + 1)) == 0)', f='abs(x + 2)/4 + 1', werte=dict(K='punkt(-2, 1)')),
  t(r'Der Graph von \(f(x) = a|x + 3| + v\) schneidet die \(y\)-Achse bei \(2\) und die \(x\)-Achse bei \(6\). Bestimme \(a\) und \(v\).', r'\(a = -\frac{1}{3}\), \(v = 3\)', r'Beide Punkte einsetzen:\[ f(0) = 3a + v = 2 \]\[ f(6) = 9a + v = 0 \]Subtrahieren: \(6a = -2\), also \(a = -\frac{1}{3}\).<br>Einsetzen: \(v = 2 - 3a = 3\)', '((0 - 2)/(abs(6 + 3) - abs(0 + 3)), 2 - 3*(0 - 2)/(abs(6 + 3) - abs(0 + 3)))', werte=dict(a='-1/3', v='3', f='lambda x: 3 - abs(x + 3)/3')),
 ]),

 dict(id='k10', kompetenz='3.6-2', stufe='kern', titel='Gleichung gesucht', rechner=False, lernen='p4', bild=BILD10, lang=True, terme=False,
  auftrag=r'Bestimme die Funktionsgleichung in der Form \(f(x) = a|x - u| + v\).', teile=[
  t('Graph A', r'\(f(x) = \frac{3}{2}|x + 2| - 3\)', r'Der Knickpunkt \(K(-2 \mid -3)\) liefert \(u = -2\) und \(v = -3\).<br>Vom Knick zum Punkt \(P(2 \mid 3)\) geht es \(4\) nach rechts und \(6\) hinauf:\[ a = \frac{6}{4} = \frac{3}{2} \]', 'vform(-2, -3, 2, 3)(x)', f='vform(-2, -3, 2, 3)(x)', werte=dict(K='punkt(-2, -3)', P='punkt(2, 3)', a='3/2', u='-2', v='-3')),
  t('Graph B', r'\(f(x) = -\frac{2}{3}|x - 1| + 4\)', r'Der Knickpunkt \(K(1 \mid 4)\) liefert \(u = 1\) und \(v = 4\).<br>Den Punkt \(P(4 \mid 2)\) einsetzen:\[ 2 = a \cdot |4 - 1| + 4 \]\[ 3a = -2 \]\[ a = -\frac{2}{3} \]Der Faktor ist negativ, passend zur Öffnung nach unten.', 'vform(1, 4, 4, 2)(x)', f='vform(1, 4, 4, 2)(x)', werte=dict(K='punkt(1, 4)', P='punkt(4, 2)', a='-2/3', u='1', v='4')),
  t(r'Der Graph hat die Nullstellen \(-1\) und \(7\), der rechte Ast hat die Steigung \(\frac{1}{2}\).', r'\(f(x) = \frac{1}{2}|x - 3| - 2\)', r'Der Graph ist symmetrisch, der Knick liegt in der Mitte der Nullstellen:\[ u = \frac{-1 + 7}{2} = 3 \]Die Steigung des rechten Astes ist \(a = \frac{1}{2}\).<br>Vom Knick bis zur Nullstelle \(7\) sind es \(4\) Schritte. Dabei steigt der Graph um \(4 \cdot \frac{1}{2} = 2\) und endet auf der Höhe \(0\). Der Knick liegt also auf der Höhe \(v = -2\).',
    'vform((-1 + 7)/2, -(7 - (-1 + 7)/2)/2, 7, 0)(x)', f='abs(x - 3)/2 - 2', werte=dict(a='1/2', u='3', v='-2')),
  t(r'Die Geraden \(y = \frac{3}{4}x - 2\) und \(y = -\frac{3}{4}x + 4\) haben beide unendlich viele gemeinsame Punkte mit dem Graphen. Gib alle Möglichkeiten an.', r'\(f(x) = \frac{3}{4}|x - 4| + 1\) oder \(f(x) = -\frac{3}{4}|x - 4| + 1\)',
    r'Auf jeder der beiden Geraden liegt ein ganzer Ast. Der Knick gehört zu beiden Ästen, er ist also ihr Schnittpunkt:\[ \frac{3}{4}x - 2 = -\frac{3}{4}x + 4 \]\[ \frac{3}{2}x = 6 \]\[ x = 4 \]Die Höhe ist \(\frac{3}{4} \cdot 4 - 2 = 1\), also \(K(4 \mid 1)\).<br>Der Faktor \(a\) ist die Steigung des rechten Astes. Das kann die steigende Gerade sein, dann ist \(a = \frac{3}{4}\), oder die fallende, dann ist \(a = -\frac{3}{4}\).',
    '(max(0.75*x - 2, 4 - 0.75*x), min(0.75*x - 2, 4 - 0.75*x))', werte=dict(f=['lambda x: max(0.75*x - 2, 4 - 0.75*x)', 'lambda x: min(0.75*x - 2, 4 - 0.75*x)'], y=['0.75*x - 2', '4 - 0.75*x'], K='punkt(4, 1)', a=['3/4', '-3/4'], x=['4', 'x']), platz=25),
 ]),

 # ══ 3.6-3 Betrag einer Funktion: Kern (3 Aufgaben, 9 Teile) ═══════════════════════════════════════
 dict(id='k11', kompetenz='3.6-3', stufe='kern', titel='Ein neuer Graph entsteht', rechner=False, lernen='p6', karo=80, lang=True, terme=False,
  auftrag=r'Zeichne den Graphen von \(y = |f(x)|\) im angegebenen Bereich. Gib alle Knickpunkte an, bei b) und c) auch den höchsten Punkt \(S\) des Bogens dazwischen.', teile=[
  t(r'\(f(x) = 3 - \frac{3}{2}x\) für \(-1 \leq x \leq 5\)', r'\(K(2 \mid 0)\)' + ruecke(bild('Gerade von (−1 | 4.5) nach (2 | 0), dort ein Knick, dann steigend bis (5 | 4.5). Strichliert die Fortsetzung der Geraden nach unten.', (-2, 6, -5, 6), dict(f=lambda x: abs(3 - 1.5 * x), von=-1, bis=5), grau(lambda x: 3 - 1.5 * x, 2, 5), punkte=[P(2, 0, 'K', 0, -16)]), x2=None),
    r'Die Gerade hat ihre Nullstelle bei \(x = 2\). Links davon liegt sie über der \(x\)-Achse und bleibt. Rechts davon liegt sie unter der \(x\)-Achse und wird nach oben gespiegelt.<br>Am Rand: \(f(5) = -\frac{9}{2}\), also \(|f(5)| = \frac{9}{2}\).', '(*[punkt(z, 0) for z in null(lambda z: 3 - 1.5*z)],)', f='3 - 1.5*x', x=[2, 3], platz=10),
  t(r'\(f(x) = x^2 - 5x + 4\) für \(0 \leq x \leq 5\)', r'\(K_1(1 \mid 0)\), \(K_2(4 \mid 0)\), \(S(2.5 \mid 2.25)\)' + bild('Kurve von (0 | 4) fallend nach (1 | 0), dann ein Bogen bis (2.5 | 2.25) und zurück nach (4 | 0), danach steigend bis (5 | 4). Strichliert der Parabelbogen unter der x-Achse.', (-1, 6, -3, 5), dict(f=lambda x: abs(x * x - 5 * x + 4), von=0, bis=5), grau(lambda x: x * x - 5 * x + 4, 1, 4), punkte=[(1, 0), (4, 0), P(2.5, 2.25, 'S')], einheit=(28, 24)),
    r'Nullstellen: \((x - 1)(x - 4) = 0\), also \(1\) und \(4\). Der Scheitel von \(f\) liegt in der Mitte bei \(2.5\):\[ f(2.5) = 6.25 - 12.5 + 4 = -2.25 \]Die Parabel ist nach oben geöffnet. Unter der \(x\)-Achse liegt nur der Bogen zwischen den Nullstellen. Er wird nach oben gespiegelt, sein tiefster Punkt kommt auf die Höhe \(2.25\).',
    '(*[punkt(z, 0) for z in null(lambda z: z*z - 5*z + 4)], punkt(scheitel(lambda z: z*z - 5*z + 4)[0], abs(scheitel(lambda z: z*z - 5*z + 4)[1])))', f='x**2 - 5*x + 4', x=[1, 4, 3], platz=10),
  t(r'\(f(x) = 4 - (x + 1)^2\) für \(-4 \leq x \leq 2\)', r'\(K_1(-3 \mid 0)\), \(K_2(1 \mid 0)\), \(S(-1 \mid 4)\)' + ruecke(bild('Kurve von (−4 | 5) fallend nach (−3 | 0), dann ein Bogen bis (−1 | 4) und zurück nach (1 | 0), danach steigend bis (2 | 5). Strichliert die beiden Parabelstücke unter der x-Achse.', (-5, 3, -6, 6), dict(f=lambda x: abs(4 - (x + 1) ** 2), von=-4, bis=2), grau(lambda x: 4 - (x + 1) ** 2, -4, -3), grau(lambda x: 4 - (x + 1) ** 2, 1, 2), punkte=[(-3, 0), (1, 0), P(-1, 4, 'S')], einheit=(28, 18)), xm3=(11, 20), x1=(-8, 20)),
    r'Nullstellen: \((x + 1)^2 = 4\), also \(x + 1 = \pm 2\). Das gibt \(-3\) und \(1\).<br>Die Parabel ist nach unten geöffnet. Der Bogen zwischen den Nullstellen liegt oben und bleibt, mit ihm der Scheitel \(S(-1 \mid 4)\). Die äusseren Teile liegen unter der \(x\)-Achse und werden nach oben gespiegelt.<br>Am Rand: \(f(-4) = f(2) = -5\), die Höhe ist dort also \(5\).',
    '(*[punkt(z, 0) for z in null(lambda z: 4 - (z + 1)**2)], punkt(*scheitel(lambda z: 4 - (z + 1)**2)))', f='4 - (x + 1)**2', x=[-3, 1, 0], platz=10),
 ]),

 dict(id='k12', kompetenz='3.6-3', stufe='kern', titel='Knicke zählen', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r"Beim Übergang von \(y = f(x)\) zu \(y = |f(x)|\) geht der Scheitel der Parabel in den Punkt \(S'\) über. Bestimme \(S'\) und alle Knickpunkte des neuen Graphen.", teile=[
  t(r'\(f(x) = x^2 + 6x\)', r"\(S'(-3 \mid 9)\), Knicke \(K_1(-6 \mid 0)\) und \(K_2(0 \mid 0)\)", r'Faktorisieren: \(f(x) = x(x + 6)\) hat die Nullstellen \(-6\) und \(0\). Dort wechselt \(f\) das Vorzeichen, es entstehen zwei Knicke.<br>Scheitel in der Mitte: \(f(-3) = 9 - 18 = -9\). Gespiegelt liegt er auf der Höhe \(9\).',
    '(punkt(scheitel(lambda z: z*z + 6*z)[0], abs(scheitel(lambda z: z*z + 6*z)[1])), *[punkt(z, 0) for z in null(lambda z: z*z + 6*z)])', f='x**2 + 6*x'),
  t(r'\(f(x) = \frac{1}{2}(x - 7)^2\)', r"\(S'(7 \mid 0)\), kein Knick", r'Ein Quadrat ist nie negativ, darum ist \(f(x) \geq 0\) und \(|f(x)| = f(x)\). Der Graph ändert sich nicht.<br>\(f\) hat zwar die Nullstelle \(7\), aber der Graph berührt die \(x\)-Achse dort nur. Ohne Vorzeichenwechsel gibt es keinen Knick.',
    '(punkt(*scheitel(lambda z: (z - 7)**2/2)), all((z/10 - 7)**2/2 >= 0 for z in range(-99, 200)))', f='(x - 7)**2/2'),
  t(r'\(f(x) = -x^2 + 2x - 5\)', r"\(S'(1 \mid 4)\), kein Knick", r'Quadratisch ergänzen:\[ f(x) = -(x - 1)^2 - 4 \]Der Scheitel ist \(S(1 \mid -4)\), die Parabel ist nach unten geöffnet. Sie liegt ganz unter der \(x\)-Achse und wird als Ganzes gespiegelt. Weil \(f\) keine Nullstelle hat, entsteht kein Knick.',
    '(punkt(scheitel(lambda z: -z*z + 2*z - 5)[0], abs(scheitel(lambda z: -z*z + 2*z - 5)[1])), len(null(lambda z: -z*z + 2*z - 5)) == 0)', f='-x**2 + 2*x - 5', werte=dict(S='punkt(1, -4)')),
 ]),

 dict(id='k13', kompetenz='3.6-3', stufe='kern', titel='Zuordnen: Was wurde aus f?', rechner=False, lernen='p6', bild=BILD13, terme=False,
  auftrag=r'Das erste Bild zeigt den Graphen von \(f\). Welches der Bilder A bis E gehört zur neuen Funktion? Zwei Bilder bleiben übrig.', auswahl=['Bild A', 'Bild B', 'Bild C', 'Bild D', 'Bild E'], teile=[
  t(r'\(y = |f(x)|\)', 'Bild D', r'Der Bogen zwischen den Nullstellen liegt unter der \(x\)-Achse und wird nach oben gespiegelt. Alles andere bleibt. In Bild A ist dagegen die ganze Parabel gespiegelt, das ist \(y = -f(x)\).', 'b13(lambda z: abs(f13(z)))', f='0.5*(x + 1)*(x - 3)', x=[1], werte=dict(y=['2', '-2'])),
  t(r'\(y = -|f(x)|\)', 'Bild E', r'Zuerst der Betrag: Der Graph liegt nirgends unter der \(x\)-Achse. Das Minus davor spiegelt alles nach unten. Der neue Graph liegt also nirgends über der \(x\)-Achse.', 'b13(lambda z: -abs(f13(z)))', f='0.5*(x + 1)*(x - 3)', x=[1], werte=dict(y='-2')),
  t(r'\(y = |f(x)| - 2\)', 'Bild B', r'Zuerst der Betrag, dann alles um \(2\) nach unten schieben: Die Knicke liegen auf der Höhe \(-2\), der Bogen reicht bis \((1 \mid 0)\).<br>Bild C gehört zu \(y = |f(x) - 2|\): Dort wird zuerst verschoben und danach gespiegelt.', 'b13(lambda z: abs(f13(z)) - 2)', f='0.5*(x + 1)*(x - 3)', x=[1], werte=dict(y=['0', '4'])),
 ]),

 # ══ 3.6-4 Abschnittsweise schreiben: Kern (4 Aufgaben, 10 Teile) ══════════════════════════════════
 dict(id='k14', kompetenz='3.6-4', stufe='kern', titel='Ohne Betragsstriche', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Schreib die Funktion abschnittsweise, ohne Betragsstriche.', teile=[
  t(r'\(f(x) = |5x - 20|\)', faelle('f(x)', ('5x - 20', r'x \geq 4'), ('-5x + 20', r'x \lt 4')), r'Die Grenze ist die Nullstelle des Terms im Betrag: \(5x - 20 = 0\) gibt \(x = 4\).<br>Rechts davon ist \(5x - 20\) positiv, die Betragsstriche fallen weg. Links davon ist der Term negativ, das Vorzeichen des ganzen Terms dreht: \(-(5x - 20) = -5x + 20\)<br>Kontrolle: \(f(0) = \left|-20\right| = 20\), und die zweite Zeile gibt auch \(20\).',
    "stuecke(lambda z: abs(5*z - 20), x, bereich('x >= 4'), bereich('x < 4'))", f='abs(5*x - 20)', x=[4, 1]),
  t(r'\(f(x) = |7 - 2x|\)', faelle('f(x)', ('7 - 2x', r'x \leq 3.5'), ('2x - 7', r'x \gt 3.5')), r'Grenze: \(7 - 2x = 0\) gibt \(x = 3.5\).<br>Vor dem \(x\) steht ein Minus, darum ist der Term links der Grenze positiv. Zum Beispiel hat er für \(x = 0\) den Wert \(7\).<br>Rechts der Grenze ist er negativ und dreht das Vorzeichen: \(-(7 - 2x) = 2x - 7\)',
    "stuecke(lambda z: abs(7 - 2*z), x, bereich('x <= 3.5'), bereich('x > 3.5'))", f='abs(7 - 2*x)', x=[3.5, 0, 5]),
  t(r'\(f(x) = |2x - 1| + x\)', faelle('f(x)', ('3x - 1', r'x \geq \frac{1}{2}'), ('-x + 1', r'x \lt \frac{1}{2}')), r'Grenze: \(2x - 1 = 0\) gibt \(x = \frac{1}{2}\). Das \(x\) hinter dem Betrag bleibt in beiden Fällen unverändert.<br>\(x \geq \frac{1}{2}\):\[ f(x) = 2x - 1 + x = 3x - 1 \]\(x \lt \frac{1}{2}\):\[ f(x) = -(2x - 1) + x = -x + 1 \]',
    "stuecke(lambda z: abs(2*z - 1) + z, x, bereich('x >= 1/2'), bereich('x < 1/2'))", f='abs(2*x - 1) + x', x=['1/2', 3, -2]),
 ]),

 dict(id='k15', kompetenz='3.6-4', stufe='kern', titel='Drei Zeilen, eine Funktion', rechner=False, lernen='p5', lang=True, terme=False, karo=60,
  auftrag=r'Die Funktion \(g\) ist abschnittsweise definiert:\[ g(x) = \begin{cases} 2x + 7 & \text{für } x \lt -2 \\ 1 - x & \text{für } -2 \leq x \leq 3 \\ \frac{1}{2}x - 2 & \text{für } x \gt 3 \end{cases} \]', teile=[
  t(r'Berechne \(g(-4)\), \(g(-2)\) und \(g(5)\).', r'\(g(-4) = -1\), \(g(-2) = 3\), \(g(5) = \frac{1}{2}\)', r'Zuerst entscheiden, zu welcher Zeile die Stelle gehört.<br>\(-4 \lt -2\), erste Zeile: \(g(-4) = -8 + 7 = -1\)<br>\(-2\) gehört zur zweiten Zeile: \(g(-2) = 1 - (-2) = 3\)<br>\(5 \gt 3\), dritte Zeile: \(g(5) = \frac{5}{2} - 2 = \frac{1}{2}\)',
    '(g15(-4), g15(-2), g15(5))', werte=dict(g='lambda x: 2*x + 7 if x < -2 else 1 - x if x <= 3 else x/2 - 2')),
  t(r'Bestimme alle Nullstellen von \(g\).', r'\(\mathbb{L} = \{-3.5; 1; 4\}\)', r'Jede Zeile gleich null setzen und prüfen, ob die Stelle zum Abschnitt gehört.<br>\(2x + 7 = 0\) gibt \(x = -3.5\), das passt zu \(x \lt -2\).<br>\(1 - x = 0\) gibt \(x = 1\), das liegt zwischen \(-2\) und \(3\).<br>\(\frac{1}{2}x - 2 = 0\) gibt \(x = 4\), das passt zu \(x \gt 3\).', 'menge(*[z for z in null(g15) if abs(g15(z)) < 1e-6])', werte=dict(g='lambda x: 2*x + 7 if x < -2 else 1 - x if x <= 3 else x/2 - 2')),
  t(r'Zeichne den Graphen für \(-5 \leq x \leq 6\). An welcher Stelle hat er einen Sprung?', r'Sprung bei \(x = 3\)' + BILD15, r'An jeder Grenze die Werte der beiden Zeilen vergleichen.<br>An der Grenze \(-2\) geben sie \(2 \cdot (-2) + 7 = 3\) und \(1 - (-2) = 3\). Die Stücke treffen sich, es gibt nur einen Knick.<br>An der Grenze \(3\) geben sie \(1 - 3 = -2\) und \(\frac{3}{2} - 2 = -\frac{1}{2}\). Hier springt der Graph.<br>Der Punkt \(A(3 \mid -2)\) gehört dazu (ausgefüllt), \(B(3 \mid -\frac{1}{2})\) nicht (leerer Kreis).',
    '(3, abs(g15(3 + 1e-9) - g15(3)) > 1, abs(g15(-2 - 1e-9) - g15(-2)) < 1e-6)', x=[3, 0], werte=dict(A='punkt(3, 1 - 3)', B='punkt(3, 3/2 - 2)'), platz=5),
 ]),

 dict(id='k16', kompetenz='3.6-4', stufe='kern', titel='Zurück in eine Zeile', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Schreib die Funktion mit Betragsstrichen in der Form \(f(x) = a|x - u| + v\).', teile=[
  t(faelle('f(x)', ('2x + 5', r'x \geq -1'), ('-2x + 1', r'x \lt -1')), r'\(f(x) = 2|x + 1| + 3\)', r'Der Knick liegt bei der Grenze \(u = -1\). Seine Höhe liefert die erste Zeile: \(2 \cdot (-1) + 5 = 3\), also \(v = 3\).<br>Der rechte Ast hat die Steigung \(2\), der linke \(-2\). Der Faktor ist die Steigung rechts: \(a = 2\).<br>Kontrolle: \(x = 0\) gibt \(2 \cdot 1 + 3 = 5\), und die erste Zeile gibt auch \(5\).',
    'max(2*x + 5, -2*x + 1)', f='max(2*x + 5, -2*x + 1)', x=[0, -3], werte=dict(a='2', u='-1', v='3')),
  t(faelle('f(x)', ('6 - x', r'x \geq 2'), ('x + 2', r'x \lt 2')), r'\(f(x) = -|x - 2| + 4\)', r'Der Knick liegt bei \(u = 2\) auf der Höhe \(v = 6 - 2 = 4\).<br>Der rechte Ast hat die Steigung \(-1\), also ist \(a = -1\). Der Graph ist nach unten geöffnet.<br>Kontrolle: \(x = 0\) gibt \(-2 + 4 = 2\), und die zweite Zeile gibt auch \(2\).', 'min(6 - x, x + 2)', f='min(6 - x, x + 2)', x=[0, 3], werte=dict(a='-1', u='2', v='4')),
 ]),

 dict(id='k17', kompetenz='3.6-4', stufe='kern', titel='Zwei Beträge in einer Summe', rechner=False, lernen='p11', lang=True, terme=False, karo=60,
  auftrag=r'Gegeben ist \(f(x) = |x| + |x - 3|\).', teile=[
  t(r'Schreib \(f(x)\) abschnittsweise, ohne Betragsstriche.', faelle('f(x)', ('-2x + 3', r'x \lt 0'), ('3', r'0 \leq x \leq 3'), ('2x - 3', r'x \gt 3')), r'\(x\) wechselt das Vorzeichen bei \(0\), \(x - 3\) bei \(3\). Das gibt drei Abschnitte.<br>\(x \lt 0\), beide Terme sind negativ:\[ -x - (x - 3) = -2x + 3 \]\(0 \leq x \leq 3\), nur der zweite Term ist negativ (oder null):\[ x - (x - 3) = 3 \]\(x \gt 3\), beide Terme sind positiv:\[ x + x - 3 = 2x - 3 \]',
    "stuecke(lambda z: abs(z) + abs(z - 3), x, bereich('x < 0'), bereich('0 <= x <= 3'), bereich('x > 3'))", f='abs(x) + abs(x - 3)', x=[-2, 1, 5]),
  t(r'Zeichne den Graphen. Welches ist der kleinste Funktionswert, und für welche \(x\) wird er angenommen?', r'\(3\), für \(0 \leq x \leq 3\)' + bild('Graph mit fallendem Ast bis (0 | 3), waagrechtem Stück bis (3 | 3) und steigendem Ast.', (-3, 6, -1, 8), lambda x: abs(x) + abs(x - 3), punkte=[(0, 3), (3, 3)]),
    r'Im mittleren Abschnitt ist der Wert überall \(3\). Links davon fällt der Graph mit der Steigung \(-2\), rechts steigt er mit \(2\). Kleiner als \(3\) wird \(f(x)\) also nirgends.<br>Anschaulich: \(f(x)\) ist die Summe der Abstände von \(x\) zu \(0\) und zu \(3\). Zwischen den beiden Stellen ist diese Summe immer \(3\).',
    "(min(abs(z/8) + abs(z/8 - 3) for z in range(-80, 80)), bereich('abs(x) + abs(x - 3) < 3 + 1e-9'))", x=[1], platz=8),
 ]),

 # ══ 3.6-5 Gleichungen und Ungleichungen am Graphen: Kern (4 Aufgaben, 11 Teile) ═══════════════════
 dict(id='k18', kompetenz='3.6-5', stufe='kern', titel='Am Bild ablesen', rechner=False, lernen='p7', bild=BILD18, terme=False,
  auftrag=r'Das Bild zeigt die Graphen von \(f\) und \(g\). Lies die Lösungsmenge ab.', teile=[
  t(r'\(f(x) = g(x)\)', r'\(\mathbb{L} = \{-2; 2\}\)', r'Gesucht sind die Stellen, an denen sich die Graphen schneiden. Die Schnittpunkte sind \(A(-2 \mid -1)\) und \(B(2 \mid 3)\). Lösungen sind nur die \(x\)-Werte.', 'menge(*null(lambda z: 2*abs(z + 1) - 3 - (z + 1)))', f='2*abs(x + 1) - 3', g='x + 1', werte=dict(A='punkt(-2, -1)', B='punkt(2, 3)')),
  t(r'\(f(x) \lt g(x)\)', r'\(\mathbb{L} = \left]-2; 2\right[\)', r'Zwischen den Schnittpunkten verläuft der Graph von \(f\) unter der Geraden. An den Schnittstellen sind die Werte gleich, darum gehören die Grenzen nicht dazu.', "bereich('2*abs(x + 1) - 3 < x + 1 - 1e-9')", f='2*abs(x + 1) - 3', g='x + 1'),
  t(r'\(f(x) \geq 3\)', r'\(\mathbb{L} = \left]-\infty; -4\right] \cup \left[2; \infty\right[\)', r'Denk dir die Waagrechte auf der Höhe \(3\). Sie schneidet den Graphen von \(f\) bei \(-4\) und bei \(2\). Aussen liegt der Graph darüber. An den Grenzen ist der Wert genau \(3\), auch sie gehören dazu.', "bereich('2*abs(x + 1) - 3 >= 3 - 1e-9')", f='2*abs(x + 1) - 3'),
 ]),

 dict(id='k19', kompetenz='3.6-5', stufe='kern', titel='Zeichnen, lösen, vergleichen', rechner=False, lernen='p7', karo=120, lang=True, terme=False,
  auftrag='Zeichne beide Seiten der Gleichung als Graphen und lies die Lösungen ab. Kontrolliere sie mit einer Rechnung.', teile=[
  t(r'\(|x - 2| = \frac{1}{2}x + 2\)', r'\(\mathbb{L} = \{0; 8\}\)' + ZWEI('Graph mit Knick (2 | 0) und Gerade durch (0 | 2) und (8 | 6), gemeinsame Punkte bei 0 und 8.', (-3, 10, -1, 8), lambda x: abs(x - 2), lambda x: x / 2 + 2, [(0, 2), (8, 6)]),
    r'Blau ist die linke Seite der Gleichung, orange die rechte. Links steht ein V mit dem Knick bei \(2\), rechts eine Gerade. Sie schneiden sich bei \(0\) und bei \(8\).<br>Rechnung:<br>Fall 1, \(x \geq 2\): \(x - 2 = \frac{1}{2}x + 2\) gibt \(\frac{1}{2}x = 4\), also \(x = 8\).<br>Fall 2, \(x \lt 2\): \(-x + 2 = \frac{1}{2}x + 2\) gibt \(x = 0\).<br>Beide Zahlen liegen in ihrem Fall.', 'menge(*null(lambda z: abs(z - 2) - z/2 - 2))', platz=12),
  t(r'\(|x - 4| = 1 - \frac{1}{3}x\)', r'\(\mathbb{L} = \{\,\}\)' + ruecke(ZWEI('Graph mit Knick (4 | 0) und fallende Gerade durch (0 | 1) und (3 | 0), ohne gemeinsamen Punkt.', (-3, 9, -2, 6), lambda x: abs(x - 4), lambda x: 1 - x / 3, []), x4=(0, 25)),
    r'Beim Knick \(K(4 \mid 0)\) liegt die Gerade tiefer, auf der Höhe \(-\frac{1}{3}\). Nach links steigt das V steiler an als die Gerade. Nach rechts steigt es, während die Gerade fällt. Die Graphen haben keinen gemeinsamen Punkt.<br>Rechnung:<br>Fall 1, \(x \geq 4\): \(x - 4 = 1 - \frac{1}{3}x\) gibt \(x = \frac{15}{4}\). Das ist kleiner als \(4\) und fällt weg.<br>Fall 2, \(x \lt 4\): \(-x + 4 = 1 - \frac{1}{3}x\) gibt \(x = \frac{9}{2}\). Das ist grösser als \(4\) und fällt weg.<br>Wer die Fälle nicht prüft, meldet zwei falsche Lösungen.', 'menge(*null(lambda z: abs(z - 4) - 1 + z/3))', schein=[15 / 4, 9 / 2], werte=dict(K='punkt(4, 0)'), platz=12),
  t(r'\(|x - 1| = -x^2 + 2x + 5\)', r'\(\mathbb{L} = \{-1; 3\}\)' + ZWEI('Graph mit Knick (1 | 0) und nach unten geöffnete Parabel mit Scheitel (1 | 6), gemeinsame Punkte (−1 | 2) und (3 | 2).', (-4, 6, -2, 7), lambda x: abs(x - 1), lambda x: -x * x + 2 * x + 5, [(-1, 2), (3, 2)]),
    r'Rechts steht eine nach unten geöffnete Parabel. Quadratisch ergänzt: \(-(x - 1)^2 + 6\), der Scheitel ist \(S(1 \mid 6)\).<br>Rechnung:<br>Fall 1, \(x \geq 1\):\[ x - 1 = -x^2 + 2x + 5 \]\[ x^2 - x - 6 = 0 \]Das gibt \(3\) und \(-2\). Nur \(3\) passt zum Fall.<br>Fall 2, \(x \lt 1\):\[ -x + 1 = -x^2 + 2x + 5 \]\[ x^2 - 3x - 4 = 0 \]Das gibt \(-1\) und \(4\). Nur \(-1\) passt zum Fall.', 'menge(*null(lambda z: abs(z - 1) + z*z - 2*z - 5))', schein=[-2, 4], werte=dict(S='punkt(1, 6)'), platz=20),
 ]),

 dict(id='k20', kompetenz='3.6-5', stufe='kern', titel='Zählen und rechnen', rechner=False, lernen='p8', bild=BILD20, lang=True, terme=False,
  auftrag=r'Das Bild zeigt den Graphen von \(y = |x^2 + 5x|\). Gegeben ist die Gleichung \(|x^2 + 5x| = c\) mit einer Zahl \(c\).', teile=[
  t(r'Für welche \(c\) hat die Gleichung genau drei Lösungen? Gib \(c\) exakt an.', r'\(c = 6.25\)', r'Die Lösungen sind die Schnittstellen mit der Waagrechten \(y = c\). Drei sind es nur, wenn sie den Bogen in seinem höchsten Punkt berührt und dazu die beiden äusseren Äste schneidet.<br>Der höchste Punkt liegt in der Mitte zwischen den Knicken \(-5\) und \(0\), also bei \(x = -2.5\):\[ |6.25 - 12.5| = 6.25 \]',
    '[c/8 for c in range(-9, 99) if len(null(lambda z: abs(z*z + 5*z) - c/8)) == 3][0]', werte=dict(y='6.25', c='6.25'), x=['-2.5']),
  t(r'Für welche \(c\) hat sie genau zwei Lösungen?', r'\(c = 0\) oder \(c \gt 6.25\)', r'\(c = 0\): Die Waagrechte liegt auf der \(x\)-Achse und trifft nur die beiden Knicke.<br>\(c \gt 6.25\): Sie verläuft über dem Bogen und schneidet nur die äusseren Äste.<br>Dazwischen, für \(0 \lt c \lt 6.25\), sind es vier Lösungen, für \(c \lt 0\) keine.', "(0, bereich('c > 6.25', 'c'), len(null(lambda z: abs(z*z + 5*z))) == 2, all(len(null(lambda z: abs(z*z + 5*z) - k)) == (2 if k > 6.25 else 4) for k in (0.5, 2, 3.5, 5, 6.2, 6.3, 8, 11)))",
    werte=dict(c=['0', '7', '2', '-1'])),
  t(r'Löse die Gleichung für \(c = 4\) rechnerisch und exakt.', r'\(\mathbb{L} = \left\{\frac{-5 - \sqrt{41}}{2}; -4; -1; \frac{-5 + \sqrt{41}}{2}\right\}\)', r'Der Term im Betrag ist \(4\) oder \(-4\).<br>Fall 1:\[ x^2 + 5x = 4 \]\[ x^2 + 5x - 4 = 0 \]\[ x = \frac{-5 \pm \sqrt{41}}{2} \]Fall 2:\[ x^2 + 5x = -4 \]\[ x^2 + 5x + 4 = 0 \]\[ (x + 1)(x + 4) = 0 \]Es sind vier Lösungen, wie das Bild für \(0 \lt c \lt 6.25\) erwarten lässt.', 'menge(*null(lambda z: abs(z*z + 5*z) - 4))', werte=dict(c='4'), x=[-1, '(-5 + sqrt(41))/2', '(-5 - sqrt(41))/2']),
 ]),

 dict(id='k21', kompetenz='3.6-5', stufe='kern', titel='Welcher Graph liegt höher?', rechner=False, lernen='p9', karo=120, lang=True, terme=False,
  auftrag='Zeichne beide Seiten der Ungleichung als Graphen und lies die Lösungsmenge ab. Bestätige die Grenzen durch Einsetzen.', teile=[
  t(r'\(|x - 4| \lt |x + 2|\)', r'\(\mathbb{L} = \left]1; \infty\right[\)' + ZWEI('Zwei gleich steile Graphen mit den Knicken (4 | 0) und (−2 | 0), gemeinsamer Punkt (1 | 3).', (-6, 7, -1, 7), lambda x: abs(x - 4), lambda x: abs(x + 2), [(1, 3)]),
    r'Blau ist die linke Seite der Ungleichung, orange die rechte. Beide Graphen sind gleich steil, die Knicke liegen bei \(4\) und bei \(-2\). Sie schneiden sich in der Mitte bei \(1\): \(|1 - 4| = |1 + 2| = 3\)<br>Rechts davon liegt der Graph von \(|x - 4|\) tiefer. Das sind die Zahlen, die näher bei \(4\) als bei \(-2\) liegen.', "bereich('abs(x - 4) < abs(x + 2) - 1e-9')", platz=10),
  t(r'\(2|x + 3| \lt 9 - |x|\)<br>Die beiden Graphen schliessen ein Viereck ein. Gib auch seine Ecken an.', r'\(\mathbb{L} = \left]-5; 1\right[\), Ecken \(A(-3 \mid 0)\), \(B(1 \mid 8)\), \(C(0 \mid 9)\), \(D(-5 \mid 4)\)' + ZWEI('Nach oben geöffneter Graph mit Knick (−3 | 0) und nach unten geöffneter Graph mit Knick (0 | 9), gemeinsame Punkte (−5 | 4) und (1 | 8).', (-7, 5, -1, 10), lambda x: 2 * abs(x + 3), lambda x: 9 - abs(x), [(-5, 4), (1, 8), (-3, 0), (0, 9)], einheit=(24, 20)),
    r'Links steht ein V mit dem Knick \(K_1(-3 \mid 0)\) und den Steigungen \(-2\) und \(2\), rechts ein nach unten geöffneter Graph mit dem Knick \(K_2(0 \mid 9)\) und den Steigungen \(1\) und \(-1\).<br>Die Graphen schneiden sich bei \(-5\) und bei \(1\). Einsetzen:<br>\(2 \cdot \left|-5 + 3\right| = 4\) und \(9 - \left|-5\right| = 4\)<br>\(2 \cdot |1 + 3| = 8\) und \(9 - |1| = 8\)<br>Dazwischen liegt das V tiefer. Gleiche Werte sind nicht erlaubt, die Grenzen gehören also nicht dazu.<br>Ecken des Vierecks sind die beiden Knicke und die beiden Schnittpunkte.', "(bereich('2*abs(x + 3) < 9 - abs(x) - 1e-9'), punkt(*knick(lambda z: 2*abs(z + 3))), *[punkt(z, 9 - abs(z)) for z in null(lambda z: 2*abs(z + 3) - 9 + abs(z))][::-1][:1], punkt(*knick(lambda z: 9 - abs(z))), punkt(null(lambda z: 2*abs(z + 3) - 9 + abs(z))[0], 2*abs(null(lambda z: 2*abs(z + 3) - 9 + abs(z))[0] + 3)))", werte=dict(K_1='punkt(-3, 0)', K_2='punkt(0, 9)'), platz=20),
 ]),

 # ══ Vertiefung (4 Aufgaben, 10 Teile) ══════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.6-2', stufe='vertiefung', titel='Wie viele gemeinsame Punkte?', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Gegeben ist \(f(x) = 2|x - 4| + 2\). Eine Skizze hilft.', teile=[
  t(r'Für welche \(q\) hat die Gerade \(y = x + q\) mit dem Graphen genau zwei gemeinsame Punkte?', r'\(q \gt -2\)', r'Der Knickpunkt ist \(K(4 \mid 2)\), die Äste haben die Steigungen \(-2\) und \(2\). Die Gerade ist mit der Steigung \(1\) flacher als beide Äste. Geht sie durch den Knick, trifft sie den Graphen nur dort:\[ 2 = 4 + q \]\[ q = -2 \]Liegt sie höher, schneidet sie beide Äste. Liegt sie tiefer, trifft sie keinen.',
    "bereich('gemeinsam(2, 4, 2, 1, q) == 2', 'q')", werte=dict(K='punkt(4, 2)', q=['-2', '0'], y='-2'), x=[0]),
  t(r'Für welche \(q\) hat die Gerade \(y = 2x + q\) mit dem Graphen unendlich viele gemeinsame Punkte?', r'\(q = -6\)', r'Die Gerade ist parallel zum rechten Ast. Unendlich viele gemeinsame Punkte gibt es, wenn sie auf ihm liegt. Für \(x \geq 4\) ist\[ f(x) = 2(x - 4) + 2 = 2x - 6 \]Der Vergleich gibt \(q = -6\).', '[q for q in range(-20, 20) if gemeinsam(2, 4, 2, 2, q) > 9][0]', f='2*abs(x - 4) + 2', x=[4, 7], werte=dict(y='2*x - 6')),
  t(r'Für welche \(m\) hat die Gerade \(y = mx\) mit dem Graphen genau zwei gemeinsame Punkte?', r'\(\frac{1}{2} \lt m \lt 2\)', r'Alle diese Geraden gehen durch den Ursprung. Durch den Knick \(K(4 \mid 2)\) geht jene mit der Steigung \(m = \frac{2}{4} = \frac{1}{2}\).<br>Dreht man die Gerade steiler, schneidet sie beide Äste. Den linken Ast trifft sie für jedes \(m \gt \frac{1}{2}\), den rechten nur, solange sie flacher als dieser ist: \(m \lt 2\).<br>Für \(0 \leq m \lt \frac{1}{2}\) verläuft die Gerade unter dem Graphen. Für \(m \lt 0\) trifft sie höchstens den linken Ast.',
    "bereich('gemeinsam(2, 4, 2, m, 0) == 2', 'm')", werte=dict(K='punkt(4, 2)', y='1', m=['1', '1/2', '-1', '1/4']), x=[1]),
 ]),

 dict(id='v2', kompetenz='3.6-3', stufe='vertiefung', titel='Knicke mit und ohne', rechner=False, lernen='p6', lang=True, terme=False, karo=50,
  auftrag='Löse die Aufgaben mit dem Graphen der Funktion im Betrag.', teile=[
  t(r'Für welche \(q\) hat der Graph von \(y = |x^2 - 8x + q|\) keinen Knick?', r'\(q \geq 16\)', r'Knicke entstehen dort, wo \(x^2 - 8x + q\) das Vorzeichen wechselt. Die Parabel ist nach oben geöffnet. Ohne Vorzeichenwechsel darf ihr Scheitel nicht unter der \(x\)-Achse liegen.<br>Quadratisch ergänzen:\[ x^2 - 8x + q = (x - 4)^2 + q - 16 \]Der Scheitel hat die Höhe \(q - 16\). Also muss \(q - 16 \geq 0\) sein. Bei \(q = 16\) berührt die Parabel die \(x\)-Achse nur, auch dann entsteht kein Knick.',
    "bereich('tief(q) >= -1e-9', 'q')", werte=dict(q=['17', '16'], y='abs(x**2 - 8*x + 17)')),
  t(r'Zeichne den Graphen von \(y = ||x - 1| - 3|\) und gib alle Knickpunkte an.', r'\(K_1(-2 \mid 0)\), \(K_2(1 \mid 3)\), \(K_3(4 \mid 0)\)' + ruecke(bild('Zickzackförmiger Graph: fallend nach (−2 | 0), steigend nach (1 | 3), fallend nach (4 | 0), dann steigend. Strichliert das V unter der x-Achse mit der Spitze (1 | −3).', (-6, 8, -4, 5), dict(f=lambda x: abs(abs(x - 1) - 3)), grau(lambda x: abs(x - 1) - 3, -2, 4), punkte=[(-2, 0), (1, 3), (4, 0)], text=(2, 1)), xm2=(-9, 20), x4=(9, 20)),
    r'Zuerst \(|x - 1| - 3\) zeichnen: ein V mit dem Knick \(S(1 \mid -3)\) und den Nullstellen \(-2\) und \(4\).<br>Der äussere Betrag spiegelt den Teil unter der \(x\)-Achse nach oben. An den Nullstellen entstehen neue Knicke, der alte Knick kommt von \(-3\) auf die Höhe \(3\).',
    '(punkt(null(lambda z: abs(z - 1) - 3)[0], 0), punkt(1, abs(knick(lambda z: abs(z - 1) - 3)[1])), punkt(null(lambda z: abs(z - 1) - 3)[1], 0))', werte=dict(S='punkt(1, -3)', y='abs(abs(x - 1) - 3)'), platz=5),
  t(r'\(f\) ist eine quadratische Funktion. Der Graph von \(y = |f(x)|\) hat die Knickpunkte \((-2 \mid 0)\) und \((6 \mid 0)\) und geht durch \(P(0 \mid 3)\). Gib alle möglichen Funktionsgleichungen von \(f\) an.', r'\(f(x) = \frac{1}{4}(x + 2)(x - 6)\) oder \(f(x) = -\frac{1}{4}(x + 2)(x - 6)\)' + ruecke(bild('W-förmiger Graph mit Knicken bei (−2 | 0) und (6 | 0) und Bogen durch (0 | 3) bis (2 | 4). Strichliert die nach unten gespiegelten Stücke.', (-5, 9, -5, 6), dict(f=lambda x: abs((x + 2) * (x - 6)) / 4), *[grau(lambda x, v=v: v * (x + 2) * (x - 6) / 4, a, b) for v, a, b in ((-1, -5, -2), (1, -2, 6), (-1, 6, 9))], punkte=[(-2, 0), (6, 0), P(0, 3, 'P', -16, -6)], text=(2, 1)), xm2=None, x6=None),
    r'Die Knicke sind die Nullstellen von \(f\), also \(f(x) = a(x + 2)(x - 6)\). Der Punkt \(P\) sagt nur, dass der Betrag von \(f(0)\) gleich \(3\) ist:\[ f(0) = a \cdot 2 \cdot (-6) = -12a \]\[ -12a = 3 \text{ oder } -12a = -3 \]\[ a = -\frac{1}{4} \text{ oder } a = \frac{1}{4} \]Beide Parabeln sind Spiegelbilder an der \(x\)-Achse. Der Betrag macht aus ihnen denselben Graphen.',
    '(3/12*(x + 2)*(x - 6), -3/12*(x + 2)*(x - 6))', werte=dict(f=['lambda x: (x + 2)*(x - 6)/4', 'lambda x: -(x + 2)*(x - 6)/4'], y='abs((x + 2)*(x - 6)/4)', P='punkt(0, 3)', a=['1/4', '-1/4']), platz=30),
 ]),

 dict(id='v3', kompetenz='3.6-4', stufe='vertiefung', titel='Abschnitt für Abschnitt', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Schreib die Funktion abschnittsweise, ohne Betragsstriche, und beantworte die Zusatzfrage.', teile=[
  t(r'\(f(x) = x \cdot |x - 4|\). Welche Form haben die beiden Stücke des Graphen?', faelle('f(x)', ('x^2 - 4x', r'x \geq 4'), ('-x^2 + 4x', r'x \lt 4')) + '<br>beide sind Stücke von Parabeln', r'Die Grenze liegt bei \(x = 4\). Der Betrag betrifft nur den zweiten Faktor.<br>\(x \geq 4\):\[ f(x) = x(x - 4) = x^2 - 4x \]\(x \lt 4\):\[ f(x) = x(-x + 4) = -x^2 + 4x \]Rechts der Grenze ist die Parabel nach oben geöffnet, links nach unten. Beide Stücke treffen sich in \((4 \mid 0)\).',
    "stuecke(lambda z: z*abs(z - 4), x, bereich('x >= 4'), bereich('x < 4'))", f='x*abs(x - 4)', x=[4, 6, 1]),
  t(r'\(f(x) = |x + 4| - |2x - 2|\). Welches ist der grösste Funktionswert?', faelle('f(x)', ('x - 6', r'x \lt -4'), ('3x + 2', r'-4 \leq x \leq 1'), ('-x + 6', r'x \gt 1')) + r'<br>grösster Wert \(5\)', r'Die Terme wechseln das Vorzeichen bei \(-4\) und bei \(1\).<br>\(x \lt -4\), beide sind negativ:\[ -(x + 4) + (2x - 2) = x - 6 \]\(-4 \leq x \leq 1\), nur der zweite ist negativ (oder null):\[ x + 4 + (2x - 2) = 3x + 2 \]\(x \gt 1\), beide sind positiv:\[ x + 4 - (2x - 2) = -x + 6 \]Der Graph steigt bis zur Stelle \(1\) und fällt danach. Der grösste Wert ist \(f(1) = 5 - 0 = 5\).',
    "(*stuecke(lambda z: abs(z + 4) - abs(2*z - 2), x, bereich('x < -4'), bereich('-4 <= x <= 1'), bereich('x > 1')), max(abs(z/8 + 4) - abs(z/4 - 2) for z in range(-90, 90)))", f='abs(x + 4) - abs(2*x - 2)', x=[-6, 0, 3]),
 ]),

 dict(id='v4', kompetenz='3.6-5', stufe='vertiefung', titel='Bild und Rechnung zusammen', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag='Bestimme die Lösungsmenge exakt. Eine Skizze zeigt, wie viele Grenzen es gibt.', teile=[
  t(r'\(2|x + 1| = |x - 2| + 3\)', r'\(\mathbb{L} = \{-7; 1\}\)' + ZWEI('Steiler Graph mit Knick (−1 | 0) und Graph mit Knick (2 | 3), gemeinsame Punkte (−7 | 12) und (1 | 4).', (-9, 5, -1, 14), lambda x: 2 * abs(x + 1), lambda x: abs(x - 2) + 3, [(-7, 12), (1, 4)], einheit=(22, 14), text=(1, 2)),
    r'Blau ist die linke Seite der Gleichung, orange die rechte. Links steht ein V mit dem Knick \(K_1(-1 \mid 0)\) und den Steigungen \(-2\) und \(2\), rechts eines mit dem Knick \(K_2(2 \mid 3)\) und den Steigungen \(-1\) und \(1\). Das linke V beginnt tiefer und ist steiler, es gibt zwei Schnittpunkte.<br>\(x \lt -1\): \(-2x - 2 = -x + 2 + 3\) gibt \(x = -7\), das passt.<br>\(-1 \leq x \lt 2\): \(2x + 2 = -x + 2 + 3\) gibt \(3x = 3\), also \(x = 1\), das passt.<br>\(x \geq 2\): \(2x + 2 = x - 2 + 3\) gibt \(x = -1\). Das liegt nicht im Abschnitt.', 'menge(*null(lambda z: 2*abs(z + 1) - abs(z - 2) - 3))', werte=dict(K_1='punkt(-1, 0)', K_2='punkt(2, 3)'), schein=[-1, 3]),
  t(r'\(|x^2 + 2x - 5| \leq 3\)', r'\(\mathbb{L} = \left[-4; -1 - \sqrt{3}\right] \cup \left[-1 + \sqrt{3}; 2\right]\)' + bild('W-förmiger Graph mit Knicken nahe bei −3.4 und 1.4 und Bogen bis (−1 | 6), dazu die Waagrechte auf der Höhe 3 mit vier gemeinsamen Punkten.', (-6, 4, -1, 8), lambda x: abs(x * x + 2 * x - 5), lambda x: 3, punkte=[(-4, 3), (-1 - 3 ** 0.5, 3), (-1 + 3 ** 0.5, 3), (2, 3)], einheit=(26, 22)),
    r'Quadratisch ergänzt: \(x^2 + 2x - 5 = (x + 1)^2 - 6\). Der Scheitel liegt bei \(-1\) auf der Höhe \(-6\). Der Bogen von \(|x^2 + 2x - 5|\) ist also \(6\) hoch, die Waagrechte auf der Höhe \(3\) schneidet viermal.<br>Grenzen aussen:\[ x^2 + 2x - 5 = 3 \]\[ (x + 4)(x - 2) = 0 \]\(x = -4\) oder \(x = 2\).<br>Grenzen innen:\[ x^2 + 2x - 5 = -3 \]\[ x^2 + 2x - 2 = 0 \]\[ x = \frac{-2 \pm \sqrt{12}}{2} = -1 \pm \sqrt{3} \]Unter der Waagrechten liegt der Graph zwischen \(-4\) und \(-1 - \sqrt{3}\) und nochmals zwischen \(-1 + \sqrt{3}\) und \(2\).', "bereich('abs(x**2 + 2*x - 5) <= 3 + 1e-9')", x=[-4, 2, '-1 - sqrt(3)', '-1 + sqrt(3)'], schein=[-4, 2]),
 ]),

 # ══ Zusatz (2 Aufgaben, 3 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.6-2', stufe='zusatz', titel='Beträge auf beiden Achsen', rechner=False, lernen='p4', lang=True, terme=False, karo=60,
  auftrag=r'Alle Punkte \(P(x \mid y)\), welche die Gleichung erfüllen, bilden eine geschlossene Figur. Zeichne sie und berechne ihren Flächeninhalt \(F\).', teile=[
  t(r'\(|x| + |y| = 3\)', r'\(F = 18\)' + RAUTE('Auf der Spitze stehendes Quadrat mit den Ecken (−3 | 0), (0 | 3), (3 | 0) und (0 | −3).', 0, 3, 3, (-5, 5, -4, 4)), r'Nach \(|y|\) auflösen: \(|y| = 3 - |x|\). Oberhalb der \(x\)-Achse ist \(y = 3 - |x|\), ein nach unten geöffneter Graph mit dem Knick \((0 \mid 3)\). Unterhalb ist \(y = -(3 - |x|)\), sein Spiegelbild.<br>Zusammen entsteht ein Quadrat, dessen Diagonalen auf den Achsen liegen. Sie sind \(6\) lang:\[ F = \frac{6 \cdot 6}{2} = 18 \]',
    'rhombus(1, 1)(3)', x=[1], werte=dict(y=['2', '-2']), platz=8),
  t(r'\(|x - 1| + 2|y| = 4\)', r'\(F = 16\)' + RAUTE('Raute mit den Ecken (−3 | 0), (1 | 2), (5 | 0) und (1 | −2).', 1, 4, 2, (-4, 6, -3, 3)), r'Nach \(|y|\) auflösen:\[ |y| = 2 - \frac{1}{2}|x - 1| \]Oben liegt ein nach unten geöffneter Graph mit dem Knick \((1 \mid 2)\) und den Nullstellen \(-3\) und \(5\), unten sein Spiegelbild. Das ist eine Raute mit den Diagonalen \(8\) und \(4\):\[ F = \frac{8 \cdot 4}{2} = 16 \]',
    'rhombus(1, 2)(4)', x=[3], werte=dict(y=['1', '-1']), platz=8),
 ]),

 dict(id='z2', kompetenz='3.6-4', stufe='zusatz', titel='Eine Gleichung für den Zickzack', rechner=False, lernen='p11', bild=BILDZ2, lang=True, terme=False,
  auftrag=r'Das Bild zeigt den Graphen von \(f\). Links und rechts geht er waagrecht weiter.', teile=[
  t(r'Bestimme \(a\) und \(b\) so, dass \(f(x) = |x - a| - |x - b|\) gilt. Weise nach, dass die Gleichung in allen drei Abschnitten stimmt.', r'\(a = 4\), \(b = 1\)', r'Knicke entstehen nur, wo ein Betrag null wird, also bei \(1\) und bei \(4\). Ganz links sind beide Terme negativ:\[ -(x - a) + (x - b) = a - b \]Dort ist der Wert \(3\), also \(a = 4\) und \(b = 1\).<br>Nachweis für \(|x - 4| - |x - 1|\):<br>\(x \lt 1\):\[ -(x - 4) + (x - 1) = 3 \]\(1 \leq x \leq 4\):\[ -(x - 4) - (x - 1) = -2x + 5 \]Das ist die Gerade durch \(A(1 \mid 3)\) und \(B(4 \mid -3)\).<br>\(x \gt 4\):\[ x - 4 - (x - 1) = -3 \]',
    '(4, 1, all(abs(abs(z/8 - 4) - abs(z/8 - 1) - zug((-9, 3), (1, 3), (4, -3), (12, -3))(z/8)) < 1e-9 for z in range(-70, 90)))', f='abs(x - 4) - abs(x - 1)', x=[-2, 2, 6], werte=dict(A='punkt(1, 3)', B='punkt(4, -3)')),
 ]),

 # ══ Anwendung (5 Aufgaben, 10 Teile) ══════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.6-5', stufe='anwendung', niveau='einfach', titel='Salat ohne Erde', rechner=False, lernen='p10', lang=True,
  auftrag=r'In einem Gewächshaus wächst Salat in einer Nährlösung. Ihr pH-Wert \(x\) soll \(5.75\) sein und darf davon um höchstens \(0.25\) abweichen.', teile=[
  t('Schreib die Bedingung als Betragsungleichung und als Intervall.', r'\(|x - 5.75| \leq 0.25\), \(x\) liegt in \(\left[5.5; 6\right]\)', r'Die Abweichung ist der Abstand von \(x\) zum Sollwert, also \(|x - 5.75|\). Sie darf höchstens \(0.25\) sein.<br>Grenzen: \(5.75 - 0.25 = 5.5\) und \(5.75 + 0.25 = 6\)', "(bereich('5.5 <= x <= 6'), None, bereich('5.5 <= x <= 6'))"),
  t(r'Das Messgerät zeigt den pH-Wert um bis zu \(0.1\) zu hoch oder zu tief an. In welchem Intervall muss die Anzeige liegen, damit die Bedingung sicher erfüllt ist?', r'\(\left[5.6; 5.9\right]\)', r'Im schlimmsten Fall kommt der Messfehler \(0.1\) zur angezeigten Abweichung dazu. Für die Anzeige bleiben noch \(0.25 - 0.1 = 0.15\):\[ |x - 5.75| \leq 0.15 \]Das ist das Intervall von \(5.75 - 0.15 = 5.6\) bis \(5.75 + 0.15 = 5.9\).', "bereich('x + 0.1 <= 6 and x - 0.1 >= 5.5')"),
 ]),

 dict(id='a2', kompetenz='3.6-2', stufe='anwendung', niveau='mittel', titel='Entwässerungsgraben', rechner=False, lernen='p4', bild=BILDA2, lang=True,
  auftrag=r'Neben einem Feldweg liegt ein V-förmiger Graben. Oben ist er \(2.4\,\text{m}\) breit, in der Mitte \(0.9\,\text{m}\) tief. Der Ursprung liegt an der linken Oberkante, eine Einheit ist \(1\,\text{m}\).', teile=[
  t(r'Beschreibe die beiden Wände mit einer Gleichung \(y = a|x - u| + v\).', r'\(y = 0.75|x - 1.2| - 0.9\) für \(0 \leq x \leq 2.4\)', r'Der tiefste Punkt liegt in der Mitte: \(K(1.2 \mid -0.9)\), also \(u = 1.2\) und \(v = -0.9\).<br>Der Graben beginnt im Ursprung. Einsetzen:\[ 0 = a \cdot |0 - 1.2| - 0.9 \]\[ 1.2a = 0.9 \]\[ a = 0.75 \]Die Gleichung gilt nur im Graben, also für \(0 \leq x \leq 2.4\).', "(vform(1.2, -0.9, 0, 0)(x), bereich('0 <= x <= 2.4'))", werte=dict(y=['vform(1.2, -0.9, 0, 0)(x)', '0'], K='punkt(1.2, -0.9)', a='0.75', u='1.2', v='-0.9')),
  t(r'Nach einem Gewitter steht das Wasser an der tiefsten Stelle \(0.6\,\text{m}\) hoch. Wie breit ist die Wasseroberfläche?', r'\(1.6\,\text{m}\)', r'Der Wasserspiegel liegt auf der Höhe \(-0.9 + 0.6 = -0.3\).\[ 0.75|x - 1.2| - 0.9 = -0.3 \]\[ 0.75|x - 1.2| = 0.6 \]\[ |x - 1.2| = 0.8 \]Die Ränder liegen bei \(x = 0.4\) und \(x = 2\). Die Breite ist \(2 - 0.4 = 1.6\), also \(1.6\,\text{m}\).', '2.4*0.6/0.9', x=['0.4', '2']),
 ]),

 dict(id='a3', kompetenz='3.6-3', stufe='anwendung', niveau='mittel', titel='Laser und Spiegel', rechner=False, lernen='p6', bild=BILDA3, lang=True,
  auftrag=r'Ein Laser steht \(30\,\text{cm}\) über einem waagrechten Spiegel. Sein Strahl trifft den Spiegel \(40\,\text{cm}\) weiter rechts und wird unter demselben Winkel zurückgeworfen. Eine Wand steht \(100\,\text{cm}\) rechts vom Laser. Im Bild liegt der Spiegel auf der \(x\)-Achse, eine Einheit ist \(1\,\text{cm}\).', teile=[
  t(r'Beschreibe den ganzen Strahl für \(0 \leq x \leq 100\) mit einer einzigen Gleichung. Auf welcher Höhe trifft er die Wand?', r'\(y = \left|30 - \frac{3}{4}x\right|\), Höhe \(45\,\text{cm}\)', r'Bis zum Spiegel folgt der Strahl der Geraden durch \(A(0 \mid 30)\) und \(B(40 \mid 0)\):\[ y = 30 - \frac{3}{4}x \]Ohne Spiegel ginge es unter der \(x\)-Achse geradeaus weiter. Der Spiegel klappt diesen Teil nach oben, das beschreibt der Betrag.<br>An der Wand ist \(x = 100\):\[ |30 - 75| = 45 \]',
    '(abs(linie(lambda z: 30 if z == 0 else 0, 0, 40)(x)), 45 if gleich((100 - 40)/40*30, 45) else 0)', werte=dict(A='punkt(0, 30)', B='punkt(40, 0)', y='30 - 0.75*x'), bedingung='0 < x < 40', x=['100']),
  t(r'An welchen Stellen verläuft der Strahl \(12\,\text{cm}\) über dem Spiegel? Gib an, wie weit rechts vom Laser sie liegen.', r'\(24\,\text{cm}\) und \(56\,\text{cm}\)', r'\[ \left|30 - \frac{3}{4}x\right| = 12 \]\(30 - \frac{3}{4}x = 12\) gibt \(\frac{3}{4}x = 18\), also \(x = 24\).<br>\(30 - \frac{3}{4}x = -12\) gibt \(\frac{3}{4}x = 42\), also \(x = 56\).<br>Die Stellen liegen symmetrisch zum Auftreffpunkt bei \(40\).', '(40 - 12*40/30, 40 + 12*40/30)', x=[24, 56]),
 ]),

 dict(id='a4', kompetenz='3.6-4', stufe='anwendung', niveau='mittel', titel='Ton brennen', rechner=False, lernen='p5', bild=BILDA4, lang=True, unbekannte='t',
  auftrag=r'Ein Töpferofen heizt in \(5\) Stunden gleichmässig von \(20\,°\text{C}\) auf \(970\,°\text{C}\). Diese Temperatur hält er \(2\) Stunden lang. Danach kühlt er um \(100\,°\text{C}\) pro Stunde ab. \(T(t)\) ist die Temperatur in \(°\text{C}\), \(t\) die Zeit in Stunden.', teile=[
  t(r'Schreib \(T(t)\) abschnittsweise für die ersten \(12\) Stunden.', faelle('T(t)', ('190t + 20', r'0 \leq t \leq 5'), ('970', r'5 \lt t \leq 7'), ('1670 - 100t', r'7 \lt t \leq 12')), r'Heizen: Die Temperatur steigt in \(5\) Stunden um \(950\,°\text{C}\), pro Stunde also um \(\frac{950}{5} = 190\). Der Startwert ist \(20\).<br>Halten: \(970\,°\text{C}\) von \(t = 5\) bis \(t = 7\).<br>Abkühlen ab \(t = 7\) mit der Steigung \(-100\):\[ 970 - 100(t - 7) = 1670 - 100t \]Kontrolle bei \(t = 7\): \(1670 - 700 = 970\)',
    "stuecke(zug((0, 20), (5, 970), (7, 970), (12, 470)), t, bereich('0 <= t <= 5', 't'), bereich('5 < t <= 7', 't'), bereich('7 < t <= 12', 't'), von=0)", werte=dict(t=['5', '7', '6', '12', '3']), bedingung='0 < t < 12'),
  t(r'Wie lange ist der Ofen heisser als \(590\,°\text{C}\)?', r'\(7.8\) Stunden', r'Beim Heizen:\[ 190t + 20 = 590 \]\[ t = 3 \]Beim Abkühlen:\[ 1670 - 100t = 590 \]\[ t = 10.8 \]Dazwischen ist der Ofen heisser: \(10.8 - 3 = 7.8\) Stunden, das sind \(7\) Stunden und \(48\) Minuten.', '7 + (970 - 590)/100 - (590 - 20)/((970 - 20)/5)', werte=dict(t=['3', '10.8'])),
 ]),

 dict(id='a5', kompetenz='3.6-4', stufe='anwendung', niveau='anspruchsvoll', titel='Drei Kameras', rechner=False, lernen='p11', lang=True,
  auftrag=r'An der Wand einer Tiefgarage hängen drei Kameras, \(4\,\text{m}\), \(10\,\text{m}\) und \(22\,\text{m}\) von der Einfahrt entfernt. Von einem Verteiler an derselben Wand führt zu jeder Kamera ein eigenes Kabel. Der Verteiler ist \(x\) Meter von der Einfahrt entfernt.', teile=[
  t(r'Gib die gesamte Kabellänge \(L\) mit Beträgen an. Vereinfache den Term dann für einen Verteiler zwischen der zweiten und der dritten Kamera (\(10 \leq x \leq 22\)).', r'\(L = |x - 4| + |x - 10| + |x - 22|\)<br>vereinfacht \(x + 8\)', r'Jede Kabellänge ist der Abstand des Verteilers zur Kamera, also der Betrag der Differenz.<br>Für \(10 \leq x \leq 22\) sind \(x - 4\) und \(x - 10\) nicht negativ, \(x - 22\) ist nicht positiv:\[ (x - 4) + (x - 10) - (x - 22) = x + 8 \]',
    '(abs(x - 4) + abs(x - 10) + abs(x - 22), linie(lambda z: abs(z - 4) + abs(z - 10) + abs(z - 22), 11, 21)(x))', werte=dict(L=['23'], x=['15'])),
  t('Wo soll der Verteiler hängen, damit am wenigsten Kabel nötig ist? Wie viele Meter sind es dann?', r'Bei der zweiten Kamera, \(x = 10\); \(18\,\text{m}\)', r'Zwischen der zweiten und der dritten Kamera ist \(L = x + 8\). Je weiter links der Verteiler hängt, desto kürzer: am besten bei \(10\).<br>Zwischen der ersten und der zweiten, \(4 \leq x \leq 10\):\[ (x - 4) - (x - 10) - (x - 22) = 28 - x \]Hier wird es nach rechts kürzer, wieder bis \(10\).<br>Ausserhalb der Kameras wachsen alle drei Abstände, das ist nie günstiger.<br>Bei \(x = 10\) ist \(L = 6 + 0 + 12 = 18\).',
    '(min(range(0, 31), key=lambda z: abs(z - 4) + abs(z - 10) + abs(z - 22)), min(abs(z/8 - 4) + abs(z/8 - 10) + abs(z/8 - 22) for z in range(0, 240)))', werte=dict(L=['18', '23'], x=['15', '10', '6'])),
 ]),
]
HILFEN.update(A6=V6['Graph A'], B6=V6['Graph B'], C6=V6['Graph C'])
for _a in AUFGABEN:
    _a.setdefault('bereich', (-9, 9))
SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(_a['teile']) for _a in AUFGABEN)))
