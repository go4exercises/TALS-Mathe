r"""Lernpfad 3.2 Lineare Funktionen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 3.2 wiederholen.
Abgrenzung: Geraden, Steigung, Achsenabschnitt, Gleichung aufstellen, parallel und senkrecht, abschnittsweise linear, Tarife. Funktionsbegriff,
Definitions- und Wertemenge und Schnittpunkte beliebiger Graphen gehören zu 3.1, Systeme und ihre Sonderfälle zu 2.3, Schnitt mit
Parabeln zu 3.3, Beträge ins Schwerpunktfach.
"""
import re
from fractions import Fraction as F

from lernpfad_bild import BLAU, GRUEN, LILA, ORANGE, SCHWARZ, graph, graph_frei, rechterwinkel, ruecke, schrift, strecke, tabelle, tafel, zug

T2, T1 = 'grundlagen/g3-2-lineare-funktionen.html', 'grundlagen/g3-1-grundlagen.html'
SEITE = dict(datei='lernpfade/lineare-funktionen.html', nr='3.2', titel='Lineare Funktionen', matrix='g3', nav='g3-2',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Zeichnen einer Geraden bis zu Tarifen, Dreiecken und abschnittsweisen Funktionen. Zu jeder Aufgabe '
                  'gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Lineare Gleichungen lösen, zum Beispiel \(\frac{1}{2}x + 3 = 5\), und Punkte wie \(P(-2 \mid 4)\) im Koordinatensystem eintragen.',
             vorlink=[('Themenseite 3.1 Grundlagen', T1), ('Themenseite Lineare Gleichungen', 'grundlagen/g2-2a-lineare-gleichungen.html')],
             einstieg=[('der Themenseite 3.2', T2)],
             themen=[('Lineare Funktionen erkennen', T2 + '#definition'),
                     ('Gleichung, Tabelle, Graph', T2 + '#darstellungen'),
                     ('Steigung, Achsenabschnitt, Nullstelle', T2 + '#steigung'),
                     ('Gleichung aufstellen', T2 + '#gleichung-aufstellen'),
                     ('Parallel und senkrecht', T2 + '#parallel-senkrecht'),
                     ('Schnittpunkte von Geraden', T1 + '#schnittpunkte'),
                     ('Modelle mit Geraden', T2 + '#einstieg'),
                     ('Abschnittsweise linear', T2 + '#abschnittsweise')],
             kurz=['Graph', 'Steigung und Achsenabschnitt', 'Gleichung aufstellen'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[45, 40, 100], vertiefung=[0, 12, 30], zusatz=[0, 0, 22], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.2-1'): 22, ('kern', '3.2-2'): 25, ('kern', '3.2-3'): 38,
          ('vertiefung', '3.2-2'): 5, ('vertiefung', '3.2-3'): 8,
          ('zusatz', '3.2-3'): 4, ('anwendung', ''): 12}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, g=None, x=(), werte=None, **mehr):
    """Teilaufgabe; g ist der Term der Geraden in x (daraus m, b, y und f für den Selbsttest), x die Zahlen, die im Lösungsweg für x stehen."""
    w = dict(werte or {})
    if g:
        w = {'y': g, 'f': f'lambda x: {g}', 'm': f'(lambda x: {g})(1) - (lambda x: {g})(0)', 'b': f'(lambda x: {g})(0)', 'x': ['x'] + [str(z) for z in x], **w}
    elif x and 'x' not in w:
        w['x'] = [str(z) for z in x]
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Zeichenhilfen ─────────────────────────────────────────────────────────────────────────────────
def ort(fenster, einheit, schritt=(1, 1)):
    """Dieselbe Umrechnung wie in graph(): Koordinaten in Pixel."""
    links = 30 if fenster[0] > -schritt[0] else 14
    return lambda x, y: (links + (x - fenster[0]) * einheit[0], 14 + (fenster[3] - y) * einheit[1])


def klammer(p, zeichen, farbe=ORANGE):
    """Ende eines Graphen als Klammer, gleich wie in der Intervallschreibweise."""
    x, y = p
    d = 6 if zeichen == '[' else -6
    return f'<path d="M{x + d:.1f} {y - 9:.1f}H{x:.1f}V{y + 9:.1f}H{x + d:.1f}" stroke="{farbe}" stroke-width="2.6" fill="none"/>'


def sache(alt, fenster, kurven, achsen, schritt=(1, 1), einheit=(24, 24), text=(1, 1), punkte=(), links=0, extra=''):
    """Graph einer Sachsituation; achsen = ('t', 'in min', 's', 'in km')."""
    a, b, c, d = achsen
    kursiv = lambda s: f'<tspan font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-weight="600" font-size="112%">{s}</tspan>'
    ex, uy = ort(fenster, einheit, schritt)(fenster[1], fenster[2])
    schilder = schrift(ex + 10, uy + 31, f'{kursiv(a)} {b}', SCHWARZ, 13, 'end') + schrift(4 - links, -4, f'{kursiv(c)} {d}', SCHWARZ, 13, 'start')
    svg = graph_frei(alt, fenster, kurven, punkte, schritt=schritt, einheit=einheit, text=text, achsen=('', ''), extra=schilder + extra)
    return re.sub(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lambda m: f'viewBox="{-links:g} -21 {float(m[1]) + links:g} {float(m[2]) + 37:g}"', svg, count=1)


def kante(P, *ecken, farbe=BLAU, dicke=2.4, art='', zu=False):
    """Streckenzug durch Punkte im Koordinatensystem."""
    teile = [strecke(*P(*a), *P(*b), farbe, dicke, art) for a, b in zip(ecken, [*ecken[1:], ecken[0]] if zu else ecken[1:])]
    return ''.join(teile)


def faelle(name_, *zeilen):
    """Abschnittsweise Schreibweise wie mit cases, aber jede Formel für sich: So rechnet der Selbsttest Terme und Bedingungen nach."""
    zelle = ''.join(rf'<span>\({term}\)</span><span>für \({bedingung}\)</span>' for term, bedingung in zeilen)
    klammer_ = r'\(\left\{\vphantom{\begin{matrix}' + r'\\'.join('A' * len(zeilen)) + r'\end{matrix}}\right.\)'
    return (f'<span style="display:inline-flex;align-items:center;white-space:nowrap;font-size:0.93em">\\({name_}\\)<span style="margin:0 clamp(0.12em, 0.6vw, 0.3em)">=</span>{klammer_}'
            f'<span style="display:inline-grid;grid-template-columns:auto auto;gap:3px clamp(5px, 1.4vw, 12px);align-items:baseline">{zelle}</span></span>')


def gerade(m, b):
    return lambda x: m * x + b


# ── Hilfen für den Selbsttest: Sie rechnen das Resultat aus dem Auftrag und geben es als Text zurück ──────────────────────────
def linear(f, stellen=(1, 2, 3, 5, 8)):
    """Gleich viel Zuwachs pro Schritt an allen Stellen?"""
    s = [(f(b) - f(a)) / (b - a) for a, b in zip(stellen, stellen[1:])]
    return max(s) - min(s) < 1e-9


def art(f):
    if not linear(f):
        return 'nicht linear'
    return 'linear und proportional' if abs(2 * f(1) - f(2)) < 1e-9 else 'linear, aber nicht proportional'


def gibt(bedingung, ja='Ja', nein='Nein'):
    return ja if bedingung else nein


def steigung(p, q):
    return 'Es gibt keine Steigung.' if p[0] == q[0] else (q[1] - p[1]) / (q[0] - p[0])


VZ = {'Bild A': (-1.1, 1.3), 'Bild B': (0.9, 0), 'Bild C': (0.8, -1.7), 'Bild D': (0, 1.5), 'Bild E': (0.6, 1.4), 'Bild F': (-0.9, -1.2)}


def passt(bedingung):
    da = [n for n, (m, b) in VZ.items() if bedingung(m, b)]
    return da[0] if len(da) == 1 else f'{len(da)} Bilder passen'


def lage(g, h):
    """Zwei Geraden als (A, B, C) zu Ax + By = C."""
    (a, b, c), (d, e, f) = g, h
    if abs(a * e - b * d) < 1e-9:
        return 'identisch' if abs(a * f - c * d) < 1e-9 and abs(b * f - c * e) < 1e-9 else 'parallel'
    return 'senkrecht' if abs(a * d + b * e) < 1e-9 else 'weder parallel noch senkrecht'


STUECKE = [(-5, 3), (-2, -3), (2, -3), (6, -1)]
stuecke = zug(*STUECKE)
DACH = [(0, 0), (2, 4), (6, 7), (10, 4), (12, 0)]
dach = zug(*DACH)
naht = zug((0, 0), (2, 6), (5, 0))


def mit_d(term, a, b):
    '''Gleichung mit Definitionsmenge als ganzes Resultat: bereich() reicht nur bis 30.'''
    return rf'\(y = {term}\), \(D = \left[{a}; {b}\right]\)'


HILFEN = dict(linear=linear, art=art, gibt=gibt, steigung=steigung, passt=passt, lage=lage, stuecke=stuecke, dach=dach, naht=naht, mit_d=mit_d)

# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def skizze(alt, m, b, punkte, fenster=(-3, 6, -5, 4), einheit=(22, 22), text=(1, 1)):
    return graph_frei(alt, fenster, [dict(f=gerade(m, b), farbe=BLAU)], punkte, einheit=einheit, text=text)


def klein(svg, breite=190):
    return re.sub(r'max-width:[\d.]+px', f'max-width:{breite}px', svg)


VZ_ALT = {'Bild A': 'Fallende Gerade, die die y-Achse oberhalb des Ursprungs schneidet.', 'Bild B': 'Steigende Gerade durch den Ursprung.',
          'Bild C': 'Steigende Gerade, die die y-Achse unterhalb des Ursprungs schneidet.', 'Bild D': 'Horizontale Gerade oberhalb der x-Achse.',
          'Bild E': 'Steigende Gerade, die die y-Achse oberhalb des Ursprungs schneidet.', 'Bild F': 'Fallende Gerade, die die y-Achse unterhalb des Ursprungs schneidet.'}
BILD_VZ = tafel([(n, klein(graph(VZ_ALT[n], (-3, 3, -3, 3), [dict(f=gerade(*VZ[n]), farbe=BLAU)], einheit=(18, 18), zahlen=False))) for n in VZ], 3, 100)

BILD_LESEN = tafel([
    ('Bild 1', graph_frei('Gerade g fällt durch die markierten Punkte (0 | 4) und (2 | −1). Gerade h steigt durch die markierten Punkte (−4 | −3) und (4 | 3).', (-5, 5, -5, 5),
                          [dict(f=gerade(-2.5, 4), farbe=BLAU, name='g', bei=2.7, dx=13, dy=6), dict(f=gerade(0.75, 0), farbe=ORANGE, name='h', bei=-4.6, dx=2, dy=-9)],
                          [dict(x=0, y=4, farbe=BLAU), dict(x=2, y=-1, farbe=BLAU), (-4, -3), (4, 3)], einheit=(22, 22))),
    ('Bild 2', ruecke(graph_frei('Gerade k steigt durch die markierten Punkte (−3 | −1) und (5 | 3). Gerade l ist horizontal auf der Höhe −2. Gerade n ist vertikal durch (−4 | 0).', (-5, 6, -5, 5),
                          [dict(f=gerade(0.5, 0.5), farbe=GRUEN, name='k', bei=2.5, dx=-4, dy=-10), dict(f=gerade(0, -2), farbe=LILA, name='l', bei=4.5, dx=0, dy=-8)],
                          [dict(x=-3, y=-1, farbe=GRUEN), dict(x=5, y=3, farbe=GRUEN)], einheit=(21, 22),
                          extra=(lambda P: strecke(*P(-4, -5), *P(-4, 5), ORANGE, 2.4) + f'<text x="{P(-4, 4.2)[0] + 11:.1f}" y="{P(-4, 4.2)[1]:.1f}" font-size="16" text-anchor="middle" fill="{ORANGE}" '
                                 f'font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-weight="600">n</text>')(ort((-5, 6, -5, 5), (21, 22)))), xm4=(-9, 0), xm5=None, ym2=(0, 14)))], 2, 250)

_F, _E = (-3, 7, -2, 4), (24, 24)
_P = ort(_F, _E)
BILD_D1 = ruecke(graph_frei('Strecke von (−2 | 3) nach (6 | −1). Der linke Endpunkt gehört nicht dazu, der rechte gehört dazu.', _F, [dict(f=gerade(-0.5, 2), von=-2, bis=6, farbe=BLAU)], einheit=_E,
                     extra=klammer(_P(-2, 3), ']') + klammer(_P(6, -1), ']')), y2=(2, -9), x6=(10, 0))
_F2 = (-6, 5, -4, 4)
_P2 = ort(_F2, _E)
BILD_D2 = ruecke(graph_frei('Zwei Strecken: von (−5 | 0) nach (−2 | 3), wobei (−2 | 3) nicht dazugehört, und von (−2 | 0) nach (4 | −3) mit beiden Endpunkten.', _F2,
                     [dict(f=gerade(1, 5), von=-5, bis=-2, farbe=BLAU), dict(f=gerade(-0.5, -1), von=-2, bis=4, farbe=BLAU)], einheit=_E,
                     extra=klammer(_P2(-5, 0), '[') + klammer(_P2(-2, 3), '[') + klammer(_P2(-2, 0), '[') + klammer(_P2(4, -3), ']')), xm6=None, xm5=(-11, 0), xm3=None, xm2=(-11, 0), ym1=(2, -9))

_F3 = (-6, 7, -4, 4)
_P3 = ort(_F3, _E)
BILD_ZUG = ruecke(graph_frei('Graph von f: Streckenzug von (−5 | 3) über (−2 | −3) und (2 | −3) nach (6 | −1). Beide Enden gehören dazu.', _F3,
                      [dict(f=stuecke, von=-5, bis=6, farbe=BLAU, name='f', bei=-4.2, dx=13, dy=0)], einheit=_E, extra=klammer(_P3(-5, 3), '[') + klammer(_P3(6, -1), ']')), x6=(10, 0), ym3=(0, 13), ym4=None)

eck = lambda x, y, n, dx, dy, farbe=BLAU: dict(x=x, y=y, name=n, dx=dx, dy=dy, farbe=farbe)
_F4, _E4 = (-3, 7, -2, 5), (26, 26)
_P4 = ort(_F4, _E4)
BILD_ECKE = ruecke(graph_frei('Dreieck A(−2 | −1), B(6 | 3), C(3 | 4) mit der Höhe von C nach F(4 | 2) und der Schwerlinie von C nach M(2 | 1).', _F4, [],
                       [eck(-2, -1, 'A', -4, 17), eck(6, 3, 'B', 11, 8), eck(3, 4, 'C', 3, -10), eck(4, 2, 'F', 9, 16, ORANGE), eck(2, 1, 'M', 8, 17, GRUEN)], einheit=_E4,
                       extra=kante(_P4, (-2, -1), (6, 3), (3, 4), zu=True) + kante(_P4, (3, 4), (4, 2), farbe=ORANGE) + kante(_P4, (3, 4), (2, 1), farbe=GRUEN) + rechterwinkel(*_P4(4, 2), (-1, -2), (-2, 1), 9)), xm1=None, y1=(-9, -4))

BILD_FLAECHE = ruecke(graph_frei('Gerade g durch (0 | 7) und (7 | 0), Gerade h durch (0 | 1) und (4 | 3). Eine strichlierte Linie bei x = 4 teilt das Viereck in ein Trapez und ein Dreieck.', (-1, 9, -1, 8),
                          [dict(f=gerade(-1, 7), farbe=BLAU, name='g', bei=1.8, dx=11, dy=-5), dict(f=gerade(0.5, 1), farbe=ORANGE, name='h', bei=7.5, dx=-6, dy=-10)], einheit=(26, 24),
                          extra=(lambda P: strecke(*P(4, 0), *P(4, 3), SCHWARZ, 1.8, '6 4'))(ort((-1, 9, -1, 8), (26, 24)))), y7=(4, -7), x7=(6, 0), y1=None)

BILD_DACH = sache('Querschnitt eines Dachs: Streckenzug durch die Gitterpunkte (0 | 0), (2 | 4), (6 | 7), (10 | 4) und (12 | 0).', (0, 13, 0, 8), [dict(f=zug(*DACH), bis=12, farbe=BLAU)], ('x', 'in m', 'y', 'in m'),
                  schritt=(1, 1), einheit=(22, 22), text=(1, 1), punkte=[dict(x=a, y=b, farbe=BLAU) for a, b in DACH])

BILD_KARTE = sache('Drei Graphen: Einzeln steigt durch den Ursprung, Karte steigt flacher ab 40, Abo ist horizontal bei 360. Einzeln und Karte schneiden sich bei (5 | 120), Karte und Abo bei (20 | 360).', (0, 24, 0, 480),
                   [dict(f=gerade(24, 0), bis=20, farbe=BLAU), dict(f=gerade(16, 40), farbe=ORANGE), dict(f=gerade(0, 360), farbe=GRUEN)],
                   ('n', '', 'K', 'in CHF'), schritt=(2, 40), einheit=(12, 0.42), text=(2, 2), punkte=[dict(x=5, y=120, farbe=SCHWARZ), dict(x=20, y=360, farbe=SCHWARZ)],
                   extra=(lambda P: schrift(P(11.6, 330)[0], P(11.6, 330)[1], 'einzeln', BLAU, 13, 'end') + schrift(P(15, 235)[0], P(15, 235)[1], 'Karte', ORANGE, 13, 'start') + schrift(P(2, 372)[0], P(2, 372)[1], 'Abo', GRUEN, 13, 'start'))(ort((0, 24, 0, 480), (12, 0.42), (2, 40))))

_F6, _E6 = (-4, 9, -1, 14), (19, 19)
_P6 = ort(_F6, _E6)
BILD_ACHSE = ruecke(graph_frei('Achse a durch (0 | 2) und (4 | 10). Die strichlierten Strecken von P(−3 | 6) nach P′(5 | 2) und von Q(8 | 8) nach Q′(0 | 12) stehen senkrecht darauf.', _F6, [dict(f=gerade(2, 2), farbe=BLAU, name='a', bei=2.4, dx=12, dy=6)],
                       [eck(-3, 6, 'P', -6, -9, ORANGE), eck(5, 2, 'P′', 13, 5, ORANGE), eck(8, 8, 'Q', 5, 18, GRUEN), eck(0, 12, 'Q′', 14, -7, GRUEN)], einheit=_E6, text=(2, 2),
                       extra=kante(_P6, (-3, 6), (5, 2), farbe=ORANGE, dicke=1.8, art='6 4') + kante(_P6, (8, 8), (0, 12), farbe=GRUEN, dicke=1.8, art='6 4')
                       + rechterwinkel(*_P6(1, 4), (1, -2), (2, 1), 8) + rechterwinkel(*_P6(4, 10), (-1, 2), (2, 1), 8)))

_F7, _E7 = (-6, 10, -8, 8), (17, 17)
_P7 = ort(_F7, _E7)
BILD_KREIS = graph_frei('Kreis um M(2 | 0) durch P(1 | 7) und Q(7 | 5). M ist der Schnittpunkt der gegebenen Geraden mit der strichlierten Mittelsenkrechten von PQ.', _F7, [dict(f=gerade(0.5, -1), farbe=BLAU)],
                        [eck(1, 7, 'P', 12, -8), eck(7, 5, 'Q', 12, -4), eck(2, 0, 'M', 14, 13, ORANGE)], einheit=_E7, text=(2, 2),
                        extra=f'<circle cx="{_P7(2, 0)[0]:.1f}" cy="{_P7(2, 0)[1]:.1f}" r="{50**0.5 * 17:.1f}" fill="none" stroke="{ORANGE}" stroke-width="1.6"/>'
                        + kante(_P7, (1, 7), (7, 5)) + kante(_P7, (2, 0), (4, 6), farbe=ORANGE, dicke=1.6, art='6 4') + rechterwinkel(*_P7(4, 6), (-1, 3), (3, 1), 8))

_F8, _E8 = (-1, 9, -5, 5), (25, 22)
_P8 = ort(_F8, _E8)
BILD_SPIEGEL = graph_frei('Punkte A(1 | 4) und B(7 | 2) über der x-Achse. Der Spiegel liegt auf der x-Achse.', (-1, 9, -1, 5), [], [eck(1, 4, 'A', -3, -10), eck(7, 2, 'B', 11, -6)], einheit=(25, 24),
                          extra=(lambda P: strecke(*P(0, 0), *P(8.6, 0), ORANGE, 4) + schrift(P(4.3, 0)[0], P(4.3, 0)[1] - 9, 'Spiegel', ORANGE, 14))(ort((-1, 9, -1, 5), (25, 24))))
BILD_SPIEGEL2 = ruecke(graph_frei('Weg von A(1 | 4) über R(5 | 0) nach B(7 | 2), dazu der gespiegelte Punkt A′(1 | −4) mit der Geraden durch A′, R und B.', _F8, [],
                           [eck(1, 4, 'A', -3, -10), eck(7, 2, 'B', 11, -6), eck(5, 0, 'R', 0, -10, ORANGE), eck(1, -4, 'A′', 14, 10)], einheit=_E8,
                           extra=kante(_P8, (1, 4), (5, 0), (7, 2), farbe=ORANGE) + kante(_P8, (1, -4), (5, 0), farbe=BLAU, dicke=1.8, art='6 4')), x5=(10, 0))

BILD_HALB = graph_frei('Dreieck mit den Ecken O(0 | 0), A(6 | 0) und B(2 | 6).', (-1, 7, -1, 7), [], [eck(0, 0, 'O', -10, -7), eck(6, 0, 'A', 9, -8), eck(2, 6, 'B', 12, -3)], einheit=(28, 28),
                       extra=kante(ort((-1, 7, -1, 7), (28, 28)), (0, 0), (6, 0), (2, 6), zu=True))

BILD_ROHR = sache('Zwei Leitungen: von (0 | −80) nach (20 | −120) und von (20 | −160) nach (40 | −220). Strichliert die gerade Leitung von (0 | −80) nach (40 | −220).', (0, 44, -240, 0),
                  [dict(f=gerade(-2, -80), bis=20, farbe=BLAU), dict(f=gerade(-3, -100), von=20, bis=40, farbe=ORANGE), dict(f=gerade(-3.5, -80), bis=40, farbe=GRUEN, art='6 4')], ('x', 'in m', 'y', 'in cm'),
                  schritt=(4, 40), einheit=(6.5, 0.8), text=(2, 1), links=10)

ka_ = lambda x: 90 if x <= 30 else 3.5 * x - 15
BILD_WASSER = sache('Tarif A ist bis 30 Kubikmeter horizontal bei 90 und steigt danach. Tarif B steigt ab 42. Die Graphen schneiden sich bei (24 | 90) und (38 | 118).', (0, 50, 0, 160),
                    [dict(f=ka_, farbe=BLAU, name='A', bei=8, dx=0, dy=-8), dict(f=gerade(2, 42), farbe=ORANGE, name='B', bei=8, dx=4, dy=18)], ('x', 'in m³', 'y', 'in CHF'), schritt=(5, 20), einheit=(5.8, 1.15), text=(2, 1),
                    punkte=[dict(x=24, y=90, farbe=SCHWARZ), dict(x=38, y=118, farbe=SCHWARZ)], links=4)

AUFGABEN = [

 # ══ 3.2-1 Graph: Kern ═════════════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='3.2-1', stufe='kern', titel='Welche Funktion ist linear?', rechner=False, lernen='p1',
  auftrag=r'Forme um, wenn nötig. Ist die Funktion linear? Wenn ja, gib \(m\) und \(b\) an.', teile=[
  t(r'\(f(x) = \frac{7 - 2x}{4}\)', r'Linear, \(m = -\frac{1}{2}\) und \(b = \frac{7}{4}\)', r'Den Bruch aufteilen:\[ f(x) = \frac{7}{4} - \frac{2x}{4} = -\frac{1}{2}x + \frac{7}{4} \]Das hat die Form \(m \cdot x + b\).',
    '(-2/4, 7/4, linear(lambda x: (7 - 2*x)/4))', g='(7 - 2*x)/4', terme=False),
  t(r'\(f(x) = x(x + 5) - x^2 - 2\)', r'Linear, \(m = 5\) und \(b = -2\)', r'Ausmultiplizieren, die Quadrate fallen weg:\[ f(x) = x^2 + 5x - x^2 - 2 = 5x - 2 \]', '(5, -2, linear(lambda x: x*(x + 5) - x**2 - 2))', g='x*(x + 5) - x**2 - 2', terme=False),
  t(r'\(f(x) = \frac{6}{x} + 1\)', 'Nicht linear', r'\(x\) steht im Nenner. Zur Kontrolle: \(f(1) = 7\), \(f(2) = 4\), \(f(3) = 3\). Die Werte nehmen zuerst um \(3\) ab, dann nur noch um \(1\). Bei einer linearen Funktion wäre die Abnahme pro Schritt gleich.',
    "gibt(linear(lambda x: 6/x + 1), 'Linear', 'Nicht linear')", werte=dict(f='lambda x: 6/x + 1')),
  t(r'\(A(h) = \frac{a + c}{2} \cdot h\), dabei sind \(a\) und \(c\) feste positive Zahlen', r'Linear, \(m = \frac{a + c}{2}\) und \(b = 0\)', r'Die Variable ist \(h\), sie kommt nur in der ersten Potenz vor. Vor \(h\) steht eine feste Zahl, das ist die Steigung. Ein Summand ohne \(h\) fehlt.',
    '((a + c)/2, 0)', werte=dict(A='lambda h: (a + c)/2*h', m='(a + c)/2', b='0'), bedingung='True', terme=False),
 ]),

 dict(id='k2', kompetenz='3.2-1', stufe='kern', titel='Zuordnen: Wie hängen die Grössen zusammen?', rechner=False, lernen='p1',
  auftrag=r'Jedem \(x\) wird ein \(y\) zugeordnet. Welche Beschreibung passt? Eine davon kommt zweimal vor.', auswahl=['linear und proportional', 'linear, aber nicht proportional', 'nicht linear'], teile=[
  t(r'Ein Eimer wiegt leer \(0.8\text{ kg}\). \(x\) ist das eingefüllte Wasser in Litern, \(y\) die Masse des Eimers mit dem Wasser in kg.', 'linear, aber nicht proportional', r'Jeder Liter Wasser wiegt etwa \(1\text{ kg}\), dazu kommt der Eimer: \(y = x + 0.8\). Bei \(x = 0\) ist \(y\) nicht \(0\), darum ist die Zuordnung nicht proportional.',
    'art(lambda x: x + 0.8)', werte=dict(y='x + 0.8')),
  t(r'Aus einem \(3\text{ mm}\) dicken Blech wird ein Stück geschnitten. \(x\) ist seine Fläche, \(y\) seine Masse.', 'linear und proportional', r'Doppelte Fläche heisst doppelte Masse, und eine Fläche von \(0\) hat die Masse \(0\). Es gilt \(y = m \cdot x\).', 'art(lambda x: 23.55*x)', werte=dict(y='23.55*x', m='23.55')),
  t(r'Ein rechteckiges Grundstück ist \(600\text{ m}^2\) gross. \(x\) ist die Länge, \(y\) die Breite in Metern.', 'nicht linear', r'Länge mal Breite gibt \(600\), also \(y = \frac{600}{x}\). \(x\) steht im Nenner: Doppelte Länge heisst halbe Breite.', 'art(lambda x: 600/x)', werte=dict(y='600/x')),
  t(r'\(x\) und \(y\) sind die beiden spitzen Winkel eines rechtwinkligen Dreiecks, in Grad.', 'linear, aber nicht proportional', r'Zusammen sind es \(90\) Grad, also \(y = 90 - x\). Das ist eine lineare Funktion mit \(m = -1\) und \(b = 90\).', 'art(lambda x: 90 - x)', g='90 - x'),
 ]),

 dict(id='k3', kompetenz='3.2-1', stufe='kern', titel='Geraden zeichnen', rechner=False, lernen='p2', karo=110, lang=True,
  auftrag=r'Zeichne die Gerade. Gib den Schnittpunkt \(A\) mit der \(y\)-Achse und einen zweiten Punkt \(B\) mit ganzzahligen Koordinaten an.', teile=[
  t(r'\(y = \frac{3}{2}x - 4\)', r'\(A(0 \mid -4)\), zum Beispiel \(B(2 \mid -1)\)' + skizze('Steigende Gerade durch (0 | −4), (2 | −1) und (4 | 2).', 1.5, -4, [eck(0, -4, 'A', 12, 5), eck(2, -1, 'B', 12, 9)]),
    r'Der Achsenabschnitt ist \(-4\). Von \(A\) aus \(2\) nach rechts und \(3\) nach oben. Kontrolle: \(\frac{3}{2} \cdot 2 - 4 = -1\)', '(punkt(0, -4), punkt(2, 1.5*2 - 4))', g='1.5*x - 4', platz=0),
  t(r'\(4x - 3y = 9\)', r'\(A(0 \mid -3)\), zum Beispiel \(B(3 \mid 1)\)' + ruecke(skizze('Steigende Gerade durch (0 | −3) und (3 | 1).', 4 / 3, -3, [eck(0, -3, 'A', 12, 5), eck(3, 1, 'B', 12, 9)]), x2=(-6, 0)),
    r'Zuerst nach \(y\) auflösen:\[ -3y = -4x + 9 \]\[ y = \frac{4}{3}x - 3 \]Von \(A\) aus \(3\) nach rechts und \(4\) nach oben. Probe mit \(B\): \(4 \cdot 3 - 3 \cdot 1 = 9\)', '(punkt(0, (4*0 - 9)/3), punkt(3, (4*3 - 9)/3))', g='(4*x - 9)/3', platz=0),
  t(r'\(\frac{x}{5} + \frac{y}{2} = 1\)', r'\(A(0 \mid 2)\), zum Beispiel \(B(5 \mid 0)\)' + ruecke(skizze('Fallende Gerade durch (0 | 2) und (5 | 0).', -0.4, 2, [eck(0, 2, 'A', 9, -9), eck(5, 0, 'B', 6, -9)]), y2=(2, 13)),
    r'Setz \(x = 0\) ein: \(\frac{y}{2} = 1\), also \(y = 2\). Setz \(y = 0\) ein: \(\frac{x}{5} = 1\), also \(x = 5\). Zwei Punkte genügen für die Gerade. Nach \(y\) aufgelöst heisst sie \(y = -\frac{2}{5}x + 2\).',
    '(punkt(0, 2), punkt(5, 2*(1 - 5/5)))', g='2*(1 - x/5)', x=[0, 5], werte=dict(y=['2*(1 - x/5)', '2', '0']), platz=0),
 ]),

 dict(id='k4', kompetenz='3.2-1', stufe='kern', titel='Tabellen einer linearen Funktion', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag='Zu jeder Tabelle gehört eine lineare Funktion.', teile=[
  t(r'Bestimme die Gleichung und den fehlenden Wert \(p\).' + tabelle(['−4', '2', '6', '10'], ['−11', '4', '14', '<i>p</i>']), r'\(y = \frac{5}{2}x - 1\) und \(p = 24\)',
    r'Von \(x = -4\) bis \(x = 2\) wächst \(x\) um \(6\) und \(y\) um \(15\):\[ m = \frac{15}{6} = \frac{5}{2} \]Mit dem Paar \(x = 2\), \(y = 4\):\[ 4 = \frac{5}{2} \cdot 2 + b \]\[ b = -1 \]Kontrolle bei \(x = 6\): \(\frac{5}{2} \cdot 6 - 1 = 14\). Fehlender Wert: \(p = \frac{5}{2} \cdot 10 - 1 = 24\)',
    '((4 + 11)/6*(x - 2) + 4, (4 + 11)/6*(10 - 2) + 4)', g='2.5*x - 1', x=[-4, 2, 6], werte=dict(y=['2.5*x - 1', '4'], p='24')),
  t(r'Ein \(y\)-Wert ist falsch. Welcher, und wie heisst er richtig?' + tabelle(['−1', '1', '4', '6'], ['7', '3', '−3', '−8']), r'Bei \(x = 6\) gehört \(y = -7\)',
    r'Vergleiche die Zunahme pro Schritt: \(\frac{3 - 7}{1 - (-1)} = -2\) und \(\frac{-3 - 3}{4 - 1} = -2\), aber \(\frac{-8 - (-3)}{6 - 4} = -2.5\). Der letzte Wert passt nicht. Mit der Steigung \(-2\) und dem Paar \(x = 1\), \(y = 3\):\[ 3 = -2 \cdot 1 + b \]\[ b = 5 \]Bei \(x = 6\) gibt das \(-2 \cdot 6 + 5 = -7\).',
    '(6, (3 - 7)/2*(6 - 1) + 3)', werte=dict(y=['3', '-7'], x=['1', '6'], b='5')),
 ]),

 dict(id='k5', kompetenz='3.2-1', stufe='kern', titel='Punkte auf einer Geraden', rechner=False, lernen='p2',
  auftrag=r'Gegeben ist die Gerade \(g\) mit der Gleichung \(y = -\frac{3}{4}x + 5\). Rechne, ohne zu zeichnen.', teile=[
  t(r'Liegt \(A(8 \mid -1)\) auf \(g\)?', 'Ja', r'\(x = 8\) einsetzen:\[ -\frac{3}{4} \cdot 8 + 5 = -1 \]Das ist die \(y\)-Koordinate von \(A\).', 'gibt(gleich(-3/4*8 + 5, -1))', x=[8]),
  t(r'Liegt \(C(-2 \mid 6)\) auf \(g\)?', 'Nein', r'\(x = -2\) einsetzen:\[ -\frac{3}{4} \cdot (-2) + 5 = 6.5 \]Der Punkt \(C\) hat aber die \(y\)-Koordinate \(6\), er liegt um \(0.5\) unter der Geraden.', 'gibt(gleich(-3/4*(-2) + 5, 6))', x=[-2]),
  t(r'\(D(10 \mid y)\) liegt auf \(g\). Bestimme \(y\).', r'\(y = -2.5\)', r'\(x = 10\) einsetzen:\[ y = -\frac{3}{4} \cdot 10 + 5 = -2.5 \]', '-3/4*10 + 5', x=[10], terme=False),
  t(r'\(E(x \mid -7)\) liegt auf \(g\). Bestimme \(x\).', r'\(x = 16\)', r'\(y = -7\) einsetzen und nach \(x\) auflösen:\[ -7 = -\frac{3}{4}x + 5 \]\[ \frac{3}{4}x = 12 \]\[ x = 16 \]', '(-7 - 5)/(-3/4)', werte=dict(y='-7'), terme=False),
 ]),

 dict(id='k6', kompetenz='3.2-1', stufe='kern', titel='Nicht überall definiert', rechner=False, lernen='p8', karo=80, lang=True,
  auftrag='Zeichne den Graphen. Achte darauf, welche Randpunkte dazugehören.', teile=[
  t(r'\(f(x) = -\frac{1}{2}x + 2\) mit \(D = \left]-2; 6\right]\). Gib auch die Wertemenge \(W\) an.', r'\(W = \left[-1; 3\right[\)' + BILD_D1,
    r'Ränder berechnen: \(f(-2) = 3\) und \(f(6) = -1\). Die Gerade fällt, darum liegt der grösste Wert am linken Rand. Dieser Rand gehört nicht zu \(D\), also wird \(3\) nicht erreicht. Der Wert \(-1\) am rechten Rand wird erreicht.', "bereich('-1 <= y < 3', 'y')", g='-x/2 + 2', platz=0),
  t(faelle('f(x)', ('x + 5', r'-5 \leq x \lt -2'), (r'-\frac{1}{2}x - 1', r'-2 \leq x \leq 4')) + r'<br>Wie gross ist \(f(-2)\)?', r'\(f(-2) = 0\)' + BILD_D2,
    r'Linkes Stück: Am linken Rand ist \(-5 + 5 = 0\), am rechten Rand \(-2 + 5 = 3\), dieser Punkt gehört nicht dazu. Rechtes Stück: Bei \(-2\) ist der Wert \(-\frac{1}{2} \cdot (-2) - 1 = 0\), bei \(4\) ist er \(-\frac{1}{2} \cdot 4 - 1 = -3\). '
    r'Die Stelle \(-2\) gehört zur unteren Zeile, also gilt \(f(-2) = 0\). An dieser Stelle springt der Graph.', '-0.5*(-2) - 1', werte=dict(f='lambda x: x + 5 if x < -2 else -0.5*x - 1', x=['-5', '-2', '4', '-3']), terme=False, platz=0),
 ]),

 dict(id='k7', kompetenz='3.2-1', stufe='kern', titel='Vom Streckenzug zur Gleichung', rechner=False, lernen='p8', bild=BILD_ZUG, terme=False,
  auftrag=r'Der Graph von \(f\) besteht aus drei Strecken. Die Eckpunkte liegen auf Gitterpunkten.', teile=[
  t('Welche Gleichung hat das linke Stück, und für welche \\(x\\) gilt sie?', r'\(y = -2x - 7\), \(D = \left[-5; -2\right]\)', r'Von \(-5\) bis \(-2\) sind es \(3\) nach rechts und \(6\) nach unten: \(m = \frac{-6}{3} = -2\). Das Stück endet bei \(x = -2\) auf der Höhe \(-3\):\[ -3 = -2 \cdot (-2) + b \]\[ b = -7 \]',
    "((stuecke(-2) - stuecke(-5))/3*(x + 5) + stuecke(-5), bereich('-5 <= x <= -2'))", g='-2*x - 7', x=[-2]),
  t('Welche Gleichung hat das rechte Stück, und für welche \\(x\\) gilt sie?', r'\(y = \frac{1}{2}x - 4\), \(D = \left[2; 6\right]\)', r'Von \(2\) bis \(6\) sind es \(4\) nach rechts und \(2\) nach oben: \(m = \frac{2}{4} = \frac{1}{2}\). Das Stück beginnt bei \(x = 2\) auf der Höhe \(-3\):\[ -3 = \frac{1}{2} \cdot 2 + b \]\[ b = -4 \]',
    "((stuecke(6) - stuecke(2))/4*(x - 2) + stuecke(2), bereich('2 <= x <= 6'))", g='x/2 - 4', x=[2]),
  t(r'Löse \(f(x) = -2\).', r'\(\mathbb{L} = \{-2.5; 4\}\)', r'Die Höhe \(-2\) kommt links und rechts vor, im mittleren Stück nicht. Links:\[ -2x - 7 = -2 \]\[ x = -2.5 \]Rechts:\[ \frac{1}{2}x - 4 = -2 \]\[ x = 4 \]Beide Zahlen liegen im Bereich ihres Stücks.',
    'menge(*nullstellen(lambda x: stuecke(x) + 2, -4.99, 5.99))', werte=dict(f='stuecke')),
 ]),

 # ══ 3.2-2 Steigung und Achsenabschnitt: Kern ══════════════════════════════════════════════════════
 dict(id='k8', kompetenz='3.2-2', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p3',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Die Gerade \(y = 5 - 2x\) hat die Steigung \(5\).', 'Falsch', r'Die Steigung ist die Zahl vor \(x\), auch wenn die Summanden vertauscht sind: \(y = -2x + 5\) hat die Steigung \(-2\). Die \(5\) ist der Achsenabschnitt.', 'gleich((5 - 2*3) - (5 - 2*2), 5)', g='5 - 2*x'),
  t(r'Geht man auf \(y = -\frac{2}{7}x + 1\) um \(7\) nach rechts, so geht es \(2\) nach unten.', 'Richtig', r'Die Änderung in \(y\)-Richtung ist Steigung mal Schritt nach rechts: \(-\frac{2}{7} \cdot 7 = -2\).', 'gleich((-2/7*7 + 1) - 1, -2)', g='-2*x/7 + 1'),
  t(r'Jede Gerade im Koordinatensystem ist der Graph einer linearen Funktion.', 'Falsch', r'Vertikale Geraden sind keine Graphen von Funktionen. Gegenbeispiel ist die Gerade \(x = 3\): Zur Stelle \(3\) gehören unendlich viele \(y\)-Werte, und eine Steigung gibt es nicht.', 'False'),
  t(r'Bei \(y = mx + b\) mit \(m \neq 0\) und \(b \neq 0\) wird nur \(b\) verdoppelt. Dann liegt die Nullstelle doppelt so weit vom Ursprung entfernt.', 'Richtig', r'Aus \(0 = mx + b\) folgt \(x = -\frac{b}{m}\). Mit \(2b\) statt \(b\) wird die Nullstelle \(-\frac{2b}{m} = 2 \cdot \left(-\frac{b}{m}\right)\). Der Abstand vom Ursprung verdoppelt sich.',
    'gleich(-2*b/m, 2*(-b/m))', werte=dict(x='-b/m', y=['0', 'm*x + b'])),
 ]),

 dict(id='k9', kompetenz='3.2-2', stufe='kern', titel='Zuordnen: Welche Gerade passt?', rechner=False, lernen='p3', bild=BILD_VZ, auswahl=list(VZ),
  auftrag=r'Die Bilder zeigen Geraden \(y = mx + b\). Welches Bild passt zur Beschreibung? Zwei Bilder bleiben übrig.', teile=[
  t(r'\(m \gt 0\) und \(b \lt 0\)', 'Bild C', r'\(m \gt 0\): Die Gerade steigt. \(b \lt 0\): Sie schneidet die \(y\)-Achse unterhalb des Ursprungs.', 'passt(lambda m, b: m > 0 and b < 0)', werte=dict(m='0.8', b='-1.7')),
  t(r'\(m\) und \(b\) sind beide negativ.', 'Bild F', r'Die Gerade fällt und schneidet die \(y\)-Achse unterhalb des Ursprungs.', 'passt(lambda m, b: m < 0 and b < 0)'),
  t(r'\(m = 0\) und \(b \gt 0\)', 'Bild D', r'Steigung \(0\) heisst horizontal, \(b \gt 0\) heisst oberhalb der \(x\)-Achse.', 'passt(lambda m, b: m == 0 and b > 0)', werte=dict(m='0', b='1.5')),
  t(r'\(m \lt 0\), und die Nullstelle ist positiv.', 'Bild A', r'Zwei Geraden fallen: Bild A und Bild F. Bild F schneidet die \(x\)-Achse links vom Ursprung, Bild A rechts davon.', 'passt(lambda m, b: m < 0 and -b/m > 0)', werte=dict(m='-1.1', b='1.3')),
 ]),

 dict(id='k10', kompetenz='3.2-2', stufe='kern', titel='Schnittpunkte mit den Achsen', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Gib die Steigung \(m\), den Schnittpunkt \(P\) mit der \(y\)-Achse und den Schnittpunkt \(N\) mit der \(x\)-Achse an.', teile=[
  t(r'\(y = -6x + 9\)', r'\(m = -6\), \(P(0 \mid 9)\), \(N(1.5 \mid 0)\)', r'\(m\) und \(b\) stehen in der Gleichung. Für \(N\) ist \(y = 0\):\[ 0 = -6x + 9 \]\[ x = 1.5 \]', '(-6, punkt(0, 9), punkt(9/6, 0))', g='-6*x + 9', x=['1.5'], werte=dict(y=['-6*x + 9', '0'])),
  t(r'\(3(x - y) = 6 + y\)', r'\(m = \frac{3}{4}\), \(P(0 \mid -1.5)\), \(N(2 \mid 0)\)', r'Nach \(y\) auflösen:\[ 3x - 3y = 6 + y \]\[ 4y = 3x - 6 \]\[ y = \frac{3}{4}x - \frac{3}{2} \]Nullstelle:\[ \frac{3}{4}x = \frac{3}{2} \]\[ x = 2 \]',
    '(3/4, punkt(0, -6/4), punkt(6/3, 0))', g='(3*x - 6)/4', x=[2]),
 ]),

 dict(id='k11', kompetenz='3.2-2', stufe='kern', titel='Gleichungen ablesen', rechner=False, lernen='p3', bild=BILD_LESEN, terme=False,
  auftrag=r'Bestimme die Gleichung der Geraden. Die markierten Punkte liegen auf Gitterpunkten, \(l\) und \(n\) verlaufen auf Gitterlinien.', teile=[
  t(r'Gerade \(g\)', r'\(y = -\frac{5}{2}x + 4\)', r'Der Achsenabschnitt ist \(4\). Vom einen markierten Punkt zum andern sind es \(2\) nach rechts und \(5\) nach unten: \(m = \frac{-5}{2} = -\frac{5}{2}\)', '(-1 - 4)/(2 - 0)*x + 4', g='-2.5*x + 4', platz=8),
  t(r'Gerade \(h\)', r'\(y = \frac{3}{4}x\)', r'Die Gerade geht durch den Ursprung, also ist \(b = 0\). Vom Ursprung aus \(4\) nach rechts und \(3\) nach oben: \(m = \frac{3}{4}\)', '(3 + 3)/(4 + 4)*x', g='0.75*x', platz=8),
  t(r'Gerade \(k\)', r'\(y = \frac{1}{2}x + \frac{1}{2}\)', r'Von \((-3 \mid -1)\) nach \((5 \mid 3)\) sind es \(8\) nach rechts und \(4\) nach oben: \(m = \frac{4}{8} = \frac{1}{2}\). Der Achsenabschnitt liegt nicht auf einem Gitterpunkt, darum einen Punkt einsetzen:\[ 3 = \frac{1}{2} \cdot 5 + b \]\[ b = \frac{1}{2} \]',
    '(3 + 1)/(5 + 3)*(x - 5) + 3', g='x/2 + 0.5', platz=15),
  t(r'Gerade \(l\)', r'\(y = -2\)', r'Die Gerade ist horizontal, jeder Punkt hat die \(y\)-Koordinate \(-2\). Die Steigung ist \(0\).', '-2', platz=5),
  t(r'Gerade \(n\)', r'\(x = -4\)', r'Die Gerade ist vertikal, jeder Punkt hat die \(x\)-Koordinate \(-4\). Sie hat keine Steigung und lässt sich nicht als \(y = mx + b\) schreiben.', '-4', werte=dict(y='-4*m + b'), platz=5),
 ]),

 dict(id='k12', kompetenz='3.2-2', stufe='kern', titel='Steigung berechnen', rechner=False, lernen='p3', terme=False,
  auftrag='Berechne.', teile=[
  t(r'Welche Steigung hat die Gerade durch \(A(-7 \mid 2)\) und \(B(5 \mid -6)\)?', r'\(m = -\frac{2}{3}\)', r'In Zähler und Nenner in derselben Reihenfolge abziehen:\[ m = \frac{-6 - 2}{5 - (-7)} = \frac{-8}{12} = -\frac{2}{3} \]', 'steigung((-7, 2), (5, -6))'),
  t(r'Eine Strasse steigt mit \(12\,\%\). Wie viele Meter Höhe gewinnt man auf einer horizontalen Distanz von \(250\text{ m}\)?', r'\(30\text{ m}\)', r'\(12\,\%\) Steigung heisst \(m = 0.12\): pro \(100\text{ m}\) horizontal \(12\text{ m}\) Höhe. Also \(0.12 \cdot 250 = 30\).', '0.12*250', werte=dict(m='0.12')),
  t(r'Die Punkte \(A(-2 \mid 11)\), \(B(4 \mid 2)\) und \(C(p \mid -7)\) liegen auf einer Geraden. Bestimme \(p\).', r'\(p = 10\)', r'Steigung von \(A\) nach \(B\):\[ m = \frac{2 - 11}{4 - (-2)} = \frac{-9}{6} = -1.5 \]Von \(B\) nach \(C\) muss sie gleich gross sein:\[ \frac{-7 - 2}{p - 4} = -1.5 \]\[ -9 = -1.5 \cdot (p - 4) \]\[ p - 4 = 6 \]\[ p = 10 \]',
    '4 + (-7 - 2)/steigung((-2, 11), (4, 2))', werte=dict(m='-1.5')),
 ]),

 dict(id='k13', kompetenz='3.2-2', stufe='kern', titel='Zuordnen: Wie liegen die Geraden zueinander?', rechner=False, lernen='p5',
  auftrag='Wie liegen die beiden Geraden zueinander? Eine Antwort kann mehrmals oder gar nicht vorkommen.', auswahl=['parallel', 'senkrecht', 'identisch', 'weder parallel noch senkrecht'], teile=[
  t(r'\(y = 0.4x - 1\) und \(2x - 5y = 15\)', 'parallel', r'Die zweite Gleichung nach \(y\) auflösen: \(y = 0.4x - 3\). Beide Geraden haben die Steigung \(0.4\), die Achsenabschnitte sind verschieden.', 'lage((0.4, -1, 1), (2, -5, 15))', werte=dict(y=['0.4*x - 1', '0.4*x - 3'])),
  t(r'\(y = -\frac{4}{7}x\) und \(y = 1.75x + 2\)', 'senkrecht', r'\(1.75 = \frac{7}{4}\), und \(-\frac{4}{7} \cdot \frac{7}{4} = -1\). Das Produkt der Steigungen ist \(-1\).', 'lage((4/7, 1, 0), (1.75, -1, -2))', werte=dict(y=['-4*x/7', '1.75*x + 2'])),
  t(r'\(y = 5x + 1\) und \(y = \frac{1}{5}x + 1\)', 'weder parallel noch senkrecht', r'Die Steigungen sind verschieden, und ihr Produkt ist \(5 \cdot \frac{1}{5} = 1\), nicht \(-1\). Für eine senkrechte Gerade fehlt das Minuszeichen. Gemeinsam haben sie nur den Achsenabschnitt.', 'lage((5, -1, -1), (1/5, -1, -1))', werte=dict(y=['5*x + 1', 'x/5 + 1'])),
  t(r'\(y = -5\) und \(x = 3\)', 'senkrecht', r'Die erste Gerade ist horizontal, die zweite vertikal. Die Regel mit dem Produkt \(-1\) hilft hier nicht, denn die vertikale Gerade hat keine Steigung.', 'lage((0, 1, -5), (1, 0, 3))'),
 ]),

 dict(id='k14', kompetenz='3.2-2', stufe='kern', titel='Bremsbelag', rechner=False, lernen='p7', terme=False,
  auftrag=r'Ein Bremsbelag wird mit jedem Kilometer dünner. Es gilt \(d(x) = 12 - 0.15x\). Dabei ist \(d\) die Dicke in Millimetern und \(x\) die gefahrene Strecke in \(1000\text{ km}\).', teile=[
  t(r'Was bedeuten \(12\) und \(-0.15\)? Nenne auch die Einheiten.', r'Neu ist der Belag \(12\text{ mm}\) dick. Pro \(1000\text{ km}\) wird er um \(0.15\text{ mm}\) dünner.', r'\(12\) ist der Achsenabschnitt, also die Dicke bei \(x = 0\). Die Zahl \(-0.15\) ist die Steigung: Wird \(x\) um \(1\) grösser, also um \(1000\text{ km}\), so ändert sich \(d\) um \(-0.15\text{ mm}\).',
    '(12 - 0.15*0, 1000, (12 - 0.15*0) - (12 - 0.15*1))', x=[0], platz=15),
  t(r'Bei \(3\text{ mm}\) muss der Belag gewechselt werden. Nach wie vielen Kilometern ist das der Fall?', r'Nach \(60\,000\text{ km}\)', r'\[ 12 - 0.15x = 3 \]\[ 0.15x = 9 \]\[ x = 60 \]\(x\) zählt in \(1000\text{ km}\), das sind \(60 \cdot 1000 = 60\,000\) Kilometer.', '1000*(12 - 3)/0.15', x=[60]),
  t(r'Berechne die Nullstelle von \(d\). Warum kommt sie in der Praxis nicht vor?', r'\(x = 80\). Dann wäre der Belag ganz abgenutzt, er wird aber vorher gewechselt.', r'\[ 12 - 0.15x = 0 \]\[ x = \frac{12}{0.15} = 80 \]Nach \(80\,000\text{ km}\) wäre die Dicke \(0\). Sinnvoll ist das Modell nur für \(x\)-Werte von \(0\) bis \(60\).', '12/0.15'),
 ]),

 # ══ 3.2-3 Gleichung aufstellen: Kern ══════════════════════════════════════════════════════════════
 dict(id='k15', kompetenz='3.2-3', stufe='kern', titel='Drei Geraden durch einen Punkt', rechner=False, lernen='p4', terme=False,
  auftrag=r'Gegeben ist der Punkt \(P(-6 \mid 9)\). Gib die Gleichung der Geraden an.', teile=[
  t(r'horizontal durch \(P\)', r'\(y = 9\)', r'Alle Punkte der Geraden haben dieselbe \(y\)-Koordinate wie \(P\).', '9'),
  t(r'vertikal durch \(P\)', r'\(x = -6\)', r'Alle Punkte der Geraden haben dieselbe \(x\)-Koordinate wie \(P\). Diese Gerade ist kein Graph einer Funktion.', '-6'),
  t(r'durch \(P\) und den Ursprung', r'\(y = -\frac{3}{2}x\)', r'Bei einer Geraden durch den Ursprung ist \(b = 0\), der Ansatz ist \(y = mx\). \(P\) einsetzen:\[ 9 = m \cdot (-6) \]\[ m = -\frac{3}{2} \]', '9/(-6)*x', g='-1.5*x'),
 ]),

 dict(id='k16', kompetenz='3.2-3', stufe='kern', titel='Gleichung gesucht', rechner=False, lernen='p4', terme=False,
  auftrag='Bestimme die Gleichung der Geraden.', teile=[
  t(r'Steigung \(-5\), durch \(P(2 \mid -3)\)', r'\(y = -5x + 7\)', r'Ansatz \(y = -5x + b\), dann \(P\) einsetzen:\[ -3 = -5 \cdot 2 + b \]\[ b = 7 \]', '-5*(x - 2) - 3', g='-5*x + 7'),
  t(r'Steigung \(40\,\%\), durch \(P(-5 \mid 1)\)', r'\(y = \frac{2}{5}x + 3\)', r'\(40\,\%\) heisst \(m = \frac{40}{100} = \frac{2}{5}\). \(P\) einsetzen:\[ 1 = \frac{2}{5} \cdot (-5) + b \]\[ b = 3 \]', '0.4*(x + 5) + 1', g='0.4*x + 3'),
  t(r'Nullstelle \(6\), Achsenabschnitt \(-4\)', r'\(y = \frac{2}{3}x - 4\)', r'Der Achsenabschnitt ist \(b = -4\). Die Nullstelle bedeutet: Bei \(x = 6\) ist \(y = 0\).\[ 0 = m \cdot 6 - 4 \]\[ m = \frac{4}{6} = \frac{2}{3} \]', '4/6*x - 4', g='2*x/3 - 4', x=[6], werte=dict(y=['2*x/3 - 4', '0'])),
  t(r'durch \(A(-4 \mid 9)\) und \(B(2 \mid -6)\)', r'\(y = -\frac{5}{2}x - 1\)', r'Zuerst die Steigung:\[ m = \frac{-6 - 9}{2 - (-4)} = \frac{-15}{6} = -\frac{5}{2} \]\(B\) einsetzen:\[ -6 = -\frac{5}{2} \cdot 2 + b \]\[ b = -1 \]Probe mit \(A\): \(-\frac{5}{2} \cdot (-4) - 1 = 9\)', '(-6 - 9)/(2 + 4)*(x - 2) - 6', g='-2.5*x - 1'),
 ]),

 dict(id='k17', kompetenz='3.2-3', stufe='kern', titel='Passend zu einer anderen Geraden', rechner=False, lernen='p5', terme=False,
  auftrag=r'Gegeben ist die Gerade \(g\) mit der Gleichung \(y = \frac{5}{2}x - 3\). Bestimme die Gleichung der gesuchten Geraden.', teile=[
  t(r'parallel zu \(g\), Nullstelle \(4\)', r'\(y = \frac{5}{2}x - 10\)', r'Parallel heisst gleiche Steigung: \(m = \frac{5}{2}\). Bei \(x = 4\) ist \(y = 0\):\[ 0 = \frac{5}{2} \cdot 4 + b \]\[ b = -10 \]', '2.5*(x - 4)', g='2.5*x - 10', x=[4], werte=dict(y=['2.5*x - 10', '0'])),
  t(r'senkrecht zu \(g\), durch \(P(5 \mid 1)\)', r'\(y = -\frac{2}{5}x + 3\)', r'Senkrecht heisst: Das Produkt der Steigungen ist \(-1\). Kehrwert und Vorzeichen wechseln: \(m = -\frac{2}{5}\), denn \(\frac{5}{2} \cdot \left(-\frac{2}{5}\right) = -1\). \(P\) einsetzen:\[ 1 = -\frac{2}{5} \cdot 5 + b \]\[ b = 3 \]', '-1/2.5*(x - 5) + 1', g='-0.4*x + 3'),
  t(r'Ein Kreis hat den Mittelpunkt \(M(2 \mid -1)\) und geht durch \(Q(6 \mid 1)\). Gesucht ist seine Tangente in \(Q\). Sie hat mit \(g\) nichts zu tun.', r'\(y = -2x + 13\)', r'Die Tangente steht senkrecht auf dem Radius \(MQ\). Steigung des Radius:\[ \frac{1 - (-1)}{6 - 2} = \frac{2}{4} = \frac{1}{2} \]Die Tangente hat die Steigung \(m = -2\). \(Q\) einsetzen:\[ 1 = -2 \cdot 6 + b \]\[ b = 13 \]',
    '-1/((1 + 1)/(6 - 2))*(x - 6) + 1', g='-2*x + 13'),
 ]),

 dict(id='k18', kompetenz='3.2-3', stufe='kern', titel='Gleich weit von zwei Punkten', rechner=False, lernen='p5', terme=False,
  auftrag=r'Gegeben sind die Punkte \(A(-4 \mid 7)\) und \(B(2 \mid -5)\).', teile=[
  t(r'Bestimme den Mittelpunkt \(M\) der Strecke \(AB\) und die Steigung der Geraden durch \(A\) und \(B\).', r'\(M(-1 \mid 1)\), Steigung \(-2\)', r'Mittelpunkt: Mittelwert der \(x\)-Koordinaten und Mittelwert der \(y\)-Koordinaten.\[ \frac{-4 + 2}{2} = -1 \]\[ \frac{7 + (-5)}{2} = 1 \]Steigung:\[ \frac{-5 - 7}{2 - (-4)} = \frac{-12}{6} = -2 \]',
    '(punkt((-4 + 2)/2, (7 - 5)/2), steigung((-4, 7), (2, -5)))'),
  t(r'Bestimme die Gleichung der Mittelsenkrechten von \(AB\).', r'\(y = \frac{1}{2}x + \frac{3}{2}\)', r'Sie geht durch \(M(-1 \mid 1)\) und steht senkrecht auf \(AB\). Ihre Steigung ist \(m = \frac{1}{2}\), denn \(-2 \cdot \frac{1}{2} = -1\). \(M\) einsetzen:\[ 1 = \frac{1}{2} \cdot (-1) + b \]\[ b = \frac{3}{2} \]',
    '-1/steigung((-4, 7), (2, -5))*(x + 1) + 1', g='x/2 + 1.5', werte=dict(M='punkt(-1, 1)')),
  t(r'Ein gleichschenkliges Dreieck hat die Basis \(AB\) und die Spitze \(C(9 \mid y)\). Bestimme \(y\) und den Flächeninhalt des Dreiecks.', r'\(y = 6\), Flächeninhalt \(75\)',
    r'\(C\) ist von \(A\) und \(B\) gleich weit entfernt, liegt also auf der Mittelsenkrechten:\[ y = \frac{1}{2} \cdot 9 + \frac{3}{2} = 6 \]Die Basis und die Höhe \(MC\) mit dem Satz des Pythagoras:'
    r'\[ \overline{AB} = \sqrt{6^2 + 12^2} = \sqrt{180} = 6\sqrt{5} \]\[ \overline{MC} = \sqrt{10^2 + 5^2} = \sqrt{125} = 5\sqrt{5} \]Fläche:\[ \frac{6\sqrt{5} \cdot 5\sqrt{5}}{2} = 75 \]',
    '(-1/steigung((-4, 7), (2, -5))*(9 + 1) + 1, sqrt((2 + 4)**2 + (-5 - 7)**2)*sqrt((9 + 1)**2 + (6 - 1)**2)/2)', werte=dict(str_AB='sqrt(180)', str_MC='sqrt(125)', y='6')),
 ]),

 dict(id='k19', kompetenz='3.2-3', stufe='kern', titel='Die dritte Ecke fehlt', rechner=False, lernen='p5', terme=False,
  auftrag=r'Von einem Dreieck kennt man die Ecken \(A(-2 \mid -1)\) und \(B(6 \mid 3)\). Die Höhe durch \(C\) trifft die Gerade \(AB\) im Punkt \(F(4 \mid 2)\).', teile=[
  t(r'Zeige mit Steigungen, dass \(F\) wirklich auf der Geraden \(AB\) liegt.', r'\(AF\) und \(FB\) haben beide die Steigung \(\frac{1}{2}\).', r'\(AF\): \(\frac{2 - (-1)}{4 - (-2)} = \frac{3}{6} = \frac{1}{2}\)<br>\(FB\): \(\frac{3 - 2}{6 - 4} = \frac{1}{2}\)<br>Beide Strecken sind gleich steil und haben den Punkt \(F\) gemeinsam. Also liegen \(A\), \(F\) und \(B\) auf einer Geraden.',
    '(None, None, steigung((-2, -1), (4, 2)), gleich(steigung((-2, -1), (4, 2)), steigung((4, 2), (6, 3))))'),
  t(r'Bestimme die Gleichung der Höhe durch \(C\).', r'\(y = -2x + 10\)', r'Die Höhe steht senkrecht auf \(AB\), ihre Steigung ist also \(m = -2\). \(F\) einsetzen:\[ 2 = -2 \cdot 4 + b \]\[ b = 10 \]', '-1/steigung((-2, -1), (6, 3))*(x - 4) + 2', g='-2*x + 10'),
  t(r'\(C\) liegt auch auf der Geraden mit der Gleichung \(y = x + 1\). Bestimme \(C\).', r'\(C(3 \mid 4)\)', r'\(C\) liegt auf beiden Geraden, also gleichsetzen:\[ -2x + 10 = x + 1 \]\[ -3x = -9 \]\[ x = 3 \]Einsetzen: \(y = 3 + 1 = 4\)', 'punkt((10 - 1)/(1 + 2), (10 - 1)/(1 + 2) + 1)', werte=dict(y=['x + 1', '4'], x=['x', '3'])),
  t(r'Bestimme die Gleichung der Schwerlinie durch \(C\).', r'\(y = 3x - 5\)' + BILD_ECKE, r'Die Schwerlinie führt von \(C\) zum Mittelpunkt \(M\) der Seite \(AB\). Mittelwerte: \(\frac{-2 + 6}{2} = 2\) und \(\frac{-1 + 3}{2} = 1\), also \(M(2 \mid 1)\).\[ m = \frac{4 - 1}{3 - 2} = 3 \]\(M\) einsetzen:\[ 1 = 3 \cdot 2 + b \]\[ b = -5 \]',
    'steigung(((-2 + 6)/2, (-1 + 3)/2), (3, 4))*(x - 3) + 4', g='3*x - 5', werte=dict(M='punkt(2, 1)')),
 ]),

 dict(id='k20', kompetenz='3.2-3', stufe='kern', titel='Flächen zwischen Geraden', rechner=False, lernen='p6', terme=False,
  auftrag=r'Eine Einheit ist \(1\text{ cm}\) lang.', teile=[
  t(r'Welche Fläche schliesst die Gerade \(y = -\frac{4}{5}x + 8\) mit den beiden Achsen ein?', r'\(40\text{ cm}^2\)', r'Achsenabschnitt \(8\), Nullstelle: \(\frac{4}{5}x = 8\), also \(x = 10\). Das Dreieck ist rechtwinklig mit den Katheten \(10\) und \(8\):\[ \frac{10 \cdot 8}{2} = 40 \]', '(8/(4/5))*8/2', werte=dict(y='-0.8*x + 8', x=['x', '10'])),
  t(r'Die Geraden \(g\) mit \(y = -x + 7\) und \(h\) mit \(y = \frac{1}{2}x + 1\) begrenzen im ersten Quadranten zusammen mit den beiden Achsen ein Viereck. Berechne seine Fläche.', r'\(12.5\text{ cm}^2\)',
    r'Schnittpunkt von \(g\) und \(h\):\[ -x + 7 = \frac{1}{2}x + 1 \]\[ 6 = \frac{3}{2}x \]\[ x = 4 \]Einsetzen: \(y = -4 + 7 = 3\)' + BILD_FLAECHE + r'Bei \(x = 4\) zerlegen. Links liegt ein Trapez mit den parallelen Seiten \(1\) und \(3\) und der Höhe \(4\):\[ \frac{1 + 3}{2} \cdot 4 = 8 \]'
    r'Rechts liegt ein Dreieck, das bis zur Nullstelle \(7\) von \(g\) reicht:\[ \frac{(7 - 4) \cdot 3}{2} = 4.5 \]Zusammen sind es \(8 + 4.5 = 12.5\).',
    '(1 + (7 - (7 - 1)/1.5))/2*((7 - 1)/1.5) + (7 - (7 - 1)/1.5)**2/2', werte=dict(y=['-x + 7', 'x/2 + 1', '3'], x=['x', '4'])),
  t(r'Statt \(h\) nimmt man jetzt \(y = mx\). Für welche \(m\) hat das Dreieck aus \(g\), dieser Geraden und der \(x\)-Achse die Fläche \(21\text{ cm}^2\)?', r'\(m = 6\) oder \(m = -\frac{6}{13}\)', r'Die Grundseite liegt auf der \(x\)-Achse von \(0\) bis zur Nullstelle \(7\) von \(g\). Für die Höhe \(z\) des Dreiecks gilt:\[ \frac{7 \cdot z}{2} = 21 \]\[ z = 6 \]'
    r'Der Schnittpunkt hat also die \(y\)-Koordinate \(6\) oder \(-6\).<br>\(y = 6\): Aus \(6 = -x + 7\) folgt \(x = 1\), also \(m = \frac{6}{1} = 6\).<br>\(y = -6\): Aus \(-6 = -x + 7\) folgt \(x = 13\), also \(m = \frac{-6}{13} = -\frac{6}{13}\).<br>Die zweite Gerade schneidet \(g\) unterhalb der \(x\)-Achse.',
    '(6/(7 - 6), -6/(7 + 6))', werte=dict(z='6', x=['1', '13'], y=['6', '-6', 'm*x'])),
 ]),

 dict(id='k21', kompetenz='3.2-3', stufe='kern', titel='Drei Ecken eines Rechtecks', rechner=False, lernen='p5', terme=False,
  auftrag=r'Gegeben sind die Punkte \(A(-3 \mid 1)\), \(B(1 \mid -1)\) und \(C(4 \mid 5)\).', teile=[
  t(r'Zeige mit Steigungen, dass \(AB\) und \(BC\) senkrecht aufeinander stehen.', r'Das Produkt der Steigungen ist \(-\frac{1}{2} \cdot 2 = -1\).', r'\(AB\): \(\frac{-1 - 1}{1 - (-3)} = -\frac{1}{2}\)<br>\(BC\): \(\frac{5 - (-1)}{4 - 1} = 2\)<br>Produkt: \(-\frac{1}{2} \cdot 2 = -1\). Darum ist bei \(B\) ein rechter Winkel.',
    'steigung((-3, 1), (1, -1))*steigung((1, -1), (4, 5))'),
  t(r'Die Punkte sind Ecken des Rechtecks \(ABCD\). Bestimme die Gleichungen der Geraden \(CD\) und \(AD\) und daraus den Punkt \(D\).', r'\(CD\): \(y = -\frac{1}{2}x + 7\), \(AD\): \(y = 2x + 7\), \(D(0 \mid 7)\)',
    r'\(CD\) ist parallel zu \(AB\) und geht durch \(C\):\[ 5 = -\frac{1}{2} \cdot 4 + b \]\[ b = 7 \]\(AD\) ist parallel zu \(BC\) und geht durch \(A\):\[ 1 = 2 \cdot (-3) + b \]\[ b = 7 \]Beide Geraden haben den Achsenabschnitt \(7\), sie schneiden sich also auf der \(y\)-Achse in \(D(0 \mid 7)\).',
    '(None, steigung((-3, 1), (1, -1))*(x - 4) + 5, None, steigung((1, -1), (4, 5))*(x + 3) + 1, punkt(-3 + 4 - 1, 1 + 5 + 1))', werte=dict(y=['-x/2 + 7', '2*x + 7'], b='7', D='punkt(0, 7)')),
  t(r'Eine Gerade durch den Ursprung teilt das Rechteck in zwei gleich grosse Teile. Bestimme ihre Gleichung.', r'\(y = 6x\)', r'Ein Rechteck ist punktsymmetrisch zu seiner Mitte. Die Gerade muss durch diese Mitte gehen. Es ist die Mitte von \(AC\): \(\frac{-3 + 4}{2} = \frac{1}{2}\) und \(\frac{1 + 5}{2} = 3\). Steigung:\[ m = \frac{3}{0.5} = 6 \]',
    '((1 + 5)/2)/((-3 + 4)/2)*x', g='6*x'),
 ]),

 dict(id='k22', kompetenz='3.2-3', stufe='kern', titel='Zickzacknaht', rechner=False, lernen='p8', terme=False, lang=True,
  auftrag=r'Eine Nähmaschine näht im Zickzack zwischen zwei horizontalen Linien, die \(6\text{ mm}\) auseinanderliegen. Die Naht beginnt im Ursprung auf der unteren Linie, steigt mit der Steigung \(3\) bis zur oberen Linie und fällt dann mit der Steigung \(-2\) bis zur unteren. Danach wiederholt sich alles. \(x\) und \(y\) sind in Millimetern.', teile=[
  t('Wie breit ist eine Zacke?', r'\(5\text{ mm}\)', r'Von der unteren zur oberen Linie sind es \(6\text{ mm}\). Mit der Steigung \(3\) braucht es dafür \(\frac{6}{3} = 2\) Millimeter nach rechts, beim Fallen mit der Steigung \(-2\) sind es \(\frac{6}{2} = 3\). Zusammen: \(2 + 3 = 5\)', '6/3 + 6/2'),
  t(r'Beschreibe die erste Zacke abschnittsweise mit einer Funktion \(f(x)\).', faelle('f(x)', ('3x', r'0 \leq x \leq 2'), ('-2x + 10', r'2 \lt x \leq 5')), r'Das erste Stück beginnt im Ursprung, also \(y = 3x\). Das zweite Stück endet bei \(x = 5\) auf der unteren Linie:\[ 0 = -2 \cdot 5 + b \]\[ b = 10 \]Kontrolle: Bei \(x = 2\) geben beide Zeilen \(6\).',
    "(None, None, 3*x, bereich('0 <= x <= 6/3'), -2*(x - 5), bereich('6/3 < x <= 6/3 + 6/2'))", werte=dict(f='naht', y='3*x', b='10', x=['x', '5', '2'])),
  t(r'Auf welcher Höhe ist die Naht bei \(x = 43\)?', r'\(4\text{ mm}\)', r'Nach \(40\text{ mm}\) sind acht ganze Zacken genäht. Es bleiben \(3\text{ mm}\) von der neunten Zacke:\[ f(3) = -2 \cdot 3 + 10 = 4 \]', 'naht(43 % 5)', werte=dict(f='naht')),
  t(r'Wie oft ist die Naht zwischen \(x = 0\) und \(x = 50\) genau \(3\text{ mm}\) hoch?', r'\(20\)-mal', r'In jeder Zacke kommt die Höhe \(3\) zweimal vor, einmal beim Steigen und einmal beim Fallen:\[ 3x = 3 \]\[ x = 1 \]und\[ -2x + 10 = 3 \]\[ x = 3.5 \]Von \(0\) bis \(50\) sind es \(\frac{50}{5} = 10\) Zacken, also \(10 \cdot 2 = 20\) Stellen.',
    'sum(len(nullstellen(lambda x: naht(x) - 3, 0.01, 4.99)) for _ in range(50//5))', werte=dict(x=['1', '3.5', '0', '50'])),
 ]),

 dict(id='k23', kompetenz='3.2-3', stufe='kern', titel='Gestapelte Stühle', rechner=False, lernen='p7', terme=False,
  auftrag=r'Gleiche Stühle werden ineinander gestapelt. Ein Stapel aus \(3\) Stühlen ist \(96\text{ cm}\) hoch, ein Stapel aus \(8\) Stühlen \(131\text{ cm}\).', teile=[
  t(r'Bestimme die Funktion \(h(n)\) für die Höhe in cm eines Stapels aus \(n\) Stühlen.', r'\(h(n) = 7n + 75\)', r'Zwei Wertepaare geben die Steigung:\[ m = \frac{131 - 96}{8 - 3} = \frac{35}{5} = 7 \]Das erste Paar einsetzen:\[ 96 = 7 \cdot 3 + b \]\[ b = 75 \]', '(131 - 96)/(8 - 3)*(n - 3) + 96', werte=dict(h='lambda n: 7*n + 75', m='7', b='75')),
  t(r'Jemand sagt: «Ein einzelner Stuhl ist \(75\text{ cm}\) hoch.» Stimmt das? Begründe.', r'Nein, er ist \(82\text{ cm}\) hoch.', r'\(h(1) = 7 \cdot 1 + 75 = 82\). Die \(75\) gehört zu \(n = 0\), und einen Stapel ohne Stuhl gibt es nicht. Mit jedem weiteren Stuhl wird der Stapel \(7\text{ cm}\) höher.', '96 - 2*(131 - 96)/(8 - 3)', werte=dict(h='lambda n: 7*n + 75', n='0')),
  t(r'Der Stapel soll aufrecht durch eine \(2\text{ m}\) hohe Tür passen. Wie viele Stühle sind höchstens möglich?', r'\(17\) Stühle', r'\(2\text{ m}\) sind \(200\text{ cm}\).\[ 7n + 75 \leq 200 \]\[ n \leq \frac{125}{7} \approx 17.9 \]\(17\) Stühle sind \(7 \cdot 17 + 75 = 194\) Zentimeter hoch, bei \(18\) Stühlen wären es \(201\).', 'max(n for n in range(1, 60) if 96 + (131 - 96)/(8 - 3)*(n - 3) <= 200)', werte=dict(n=['17', '10']), unbekannte='n'),
 ]),

 dict(id='k24', kompetenz='3.2-3', stufe='kern', titel='Stoffbeutel bedrucken', rechner=False, lernen='p7', terme=False,
  auftrag=r'Die Kosten für bedruckte Stoffbeutel bestehen aus einem festen Betrag und einem Preis pro Beutel. Bei \(40\) Stück kostet ein Beutel im Durchschnitt CHF \(17\), bei \(100\) Stück CHF \(11\). Der feste Betrag ist dabei eingerechnet.', teile=[
  t(r'Bestimme die Funktion \(K(n)\) für die gesamten Kosten in CHF bei \(n\) Beuteln.', r'\(K(n) = 7n + 400\)', r'Zuerst die gesamten Kosten: \(K(40) = 40 \cdot 17 = 680\) und \(K(100) = 100 \cdot 11 = 1100\).\[ m = \frac{1100 - 680}{100 - 40} = \frac{420}{60} = 7 \]Einsetzen:\[ 680 = 7 \cdot 40 + b \]\[ b = 400 \]', '(100*11 - 40*17)/(100 - 40)*(n - 40) + 40*17', werte=dict(K='lambda n: 7*n + 400', m='7', b='400')),
  t(r'Ab wie vielen Beuteln kostet einer im Durchschnitt weniger als CHF \(8\)?', r'Ab \(401\) Beuteln', r'\(n\) Beutel müssen zusammen weniger als \(8n\) kosten:\[ 7n + 400 \lt 8n \]\[ 400 \lt n \]Bei genau \(400\) Beuteln sind es CHF \(8\), das ist noch nicht weniger.', 'min(n for n in range(1, 2000) if 680 + 7*(n - 40) < 8*n)', werte=dict(n=['401', '500'])),
 ]),

 dict(id='k25', kompetenz='3.2-3', stufe='kern', titel='Eine neue Karte für den Proberaum', rechner=False, lernen='p7', karo=75, terme=False,
  auftrag=r'Ein Proberaum für Bands kostet CHF \(24\) pro Abend. Ein Halbjahresabo für CHF \(360\) gilt für beliebig viele Abende. Neu soll es eine Karte geben: Man bezahlt einmal eine Grundgebühr und danach für jeden Abend weniger als bisher. \(n\) ist die Anzahl Abende im Halbjahr.', teile=[
  t('Ab wie vielen Abenden ist das Abo günstiger als einzeln bezahlte Abende?', r'Ab \(16\) Abenden', r'\[ 24n = 360 \]\[ n = 15 \]Bei \(15\) Abenden kostet beides gleich viel, ab \(16\) ist das Abo günstiger.', 'min(n for n in range(1, 99) if 24*n > 360)', werte=dict(n='15')),
  t(r'Die Karte soll bei \(5\) Abenden gleich viel kosten wie einzeln bezahlte Abende und bei \(20\) Abenden gleich viel wie das Abo. Zeichne die drei Graphen. Bestimme die Grundgebühr und den Preis pro Abend.', r'Grundgebühr CHF \(40\), dazu CHF \(16\) pro Abend' + BILD_KARTE,
    r'Bei \(5\) Abenden sind es \(5 \cdot 24 = 120\), bei \(20\) Abenden \(360\). Die Gerade der Karte geht also durch \((5 \mid 120)\) und \((20 \mid 360)\):\[ m = \frac{360 - 120}{20 - 5} = 16 \]\[ 120 = 16 \cdot 5 + b \]\[ b = 40 \]Für die Anzahl Abende sind nur ganze Zahlen sinnvoll. Die Linien zeigen, wie die Kosten wachsen.', '(5*24 - 5*(360 - 5*24)/(20 - 5), (360 - 5*24)/(20 - 5))', werte=dict(m='16', b='40')),
  t('Bei welchen Anzahlen Abende ist die Karte günstiger als die beiden anderen Lösungen?', r'Bei \(6\) bis \(19\) Abenden', r'Unter \(5\) Abenden sind einzelne Abende am günstigsten, über \(20\) das Abo. Bei \(5\) und bei \(20\) Abenden kostet die Karte gleich viel wie eine andere Lösung, darum zählen diese Anzahlen nicht.',
    '(min(n for n in range(1, 99) if 40 + 16*n < min(24*n, 360)), max(n for n in range(1, 99) if 40 + 16*n < min(24*n, 360)))'),
 ]),

 dict(id='k26', kompetenz='3.2-3', stufe='kern', titel='Querschnitt eines Dachs', rechner=False, lernen='p8', bild=BILD_DACH, terme=False, lang=True,
  auftrag=r'Das Bild zeigt den Querschnitt eines Mansardendachs. Er ist symmetrisch, die Ecken liegen auf Gitterpunkten.', teile=[
  t(r'Gib die Höhe \(f(x)\) der linken Dachhälfte abschnittsweise an.', faelle('f(x)', ('2x', r'0 \leq x \leq 2'), (r'\frac{3}{4}x + \frac{5}{2}', r'2 \lt x \leq 6')), r'Das steile Stück geht durch den Ursprung und durch \((2 \mid 4)\), seine Steigung ist \(\frac{4}{2} = 2\). Das flache Stück geht von \((2 \mid 4)\) nach \((6 \mid 7)\):\[ m = \frac{7 - 4}{6 - 2} = \frac{3}{4} \]\[ 4 = \frac{3}{4} \cdot 2 + b \]\[ b = \frac{5}{2} \]',
    "(None, None, 4/2*x, bereich('0 <= x <= 2'), steigung((2, 4), (6, 7))*(x - 2) + 4, bereich('2 < x <= 6'))", werte=dict(f='dach', m='3/4', b='5/2', x=['x', '4', '1'])),
  t(r'Bestimme die Gleichung des flachen Stücks auf der rechten Seite. Für welche \(x\) gilt sie?', r'\(y = -\frac{3}{4}x + \frac{23}{2}\), \(D = \left[6; 10\right]\)', r'Wegen der Symmetrie ist die Steigung \(-\frac{3}{4}\). Der höchste Punkt ist \((6 \mid 7)\):\[ 7 = -\frac{3}{4} \cdot 6 + b \]\[ b = 7 + \frac{9}{2} = \frac{23}{2} \]Das flache Stück links ist \(4\text{ m}\) breit, das rechte also auch: von \(6\) bis \(10\).',
    "(-steigung((2, 4), (6, 7))*(x - 6) + 7, bereich('6 <= x <= 12 - 2'))", g='-3*x/4 + 11.5'),
  t(r'Wie breit ist der Dachraum in \(5.5\text{ m}\) Höhe?', r'\(4\text{ m}\)', r'Die Höhe \(5.5\) liegt auf dem flachen Stück:\[ \frac{3}{4}x + \frac{5}{2} = 5.5 \]\[ \frac{3}{4}x = 3 \]\[ x = 4 \]Bis zur Symmetrieachse bei \(x = 6\) sind es \(2\text{ m}\), auf der anderen Seite gleich viel. Der Dachraum ist dort \(2 \cdot 2 = 4\) Meter breit.', '2*(6 - (2 + (5.5 - 4)/steigung((2, 4), (6, 7))))', werte=dict(x=['4', '6'])),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.2-2', stufe='vertiefung', titel='Eine Gerade bewegen', rechner=False, lernen='p3', terme=False,
  auftrag=r'Gegeben ist die Gerade \(g\) mit der Gleichung \(y = 4x - 7\). Welche Gleichung hat die neue Gerade?', teile=[
  t(r'\(g\) wird um \(2\) nach rechts verschoben.', r'\(y = 4x - 15\)', r'Die Steigung bleibt \(4\). Der Punkt \((0 \mid -7)\) wandert nach \((2 \mid -7)\):\[ -7 = 4 \cdot 2 + b \]\[ b = -15 \]Die Gerade liegt jetzt um \(8\) tiefer, denn sie steigt pro Schritt nach rechts um \(4\).', '4*(x - 2) - 7', g='4*x - 15'),
  t(r'\(g\) wird an der \(x\)-Achse gespiegelt.', r'\(y = -4x + 7\)', r'Jeder \(y\)-Wert wechselt das Vorzeichen: \(y = -(4x - 7) = -4x + 7\). Die Nullstelle bleibt am selben Ort.', '-(4*x - 7)', g='-4*x + 7'),
  t(r'\(g\) wird an der \(y\)-Achse gespiegelt.', r'\(y = -4x - 7\)', r'Der Schnittpunkt mit der \(y\)-Achse bleibt, also ist \(b = -7\). Aus Steigen wird Fallen: \(m = -4\).', '4*(-x) - 7', g='-4*x - 7'),
 ]),

 dict(id='v2', kompetenz='3.2-2', stufe='vertiefung', titel='Ein Parameter in der Steigung', rechner=False, lernen='p5', terme=False,
  auftrag=r'\(p\) ist eine reelle Zahl.', teile=[
  t(r'Gegeben ist \(y = (6 - 2p)x + p\). Für welche \(p\) fällt die Gerade? Für welches \(p\) ist sie parallel zu \(y = -4x\)?', r'Sie fällt für \(p \gt 3\) und ist parallel für \(p = 5\).', r'Die Steigung ist \(6 - 2p\). Fallend:\[ 6 - 2p \lt 0 \]\[ p \gt 3 \]Parallel:\[ 6 - 2p = -4 \]\[ p = 5 \]Für \(p = 5\) heisst die Gerade \(y = -4x + 5\). Der Achsenabschnitt ist nicht \(0\), sie ist also wirklich parallel und nicht identisch.',
    "(bereich('6 - 2*p < 0', 'p'), (6 + 4)/2)", werte=dict(y=['(6 - 2*p)*x + p', '-4*x', '-4*x + 5'], p=['p', '5', '4'], x='x'), unbekannte='p'),
  t(r'Für welches \(p\) stehen \(y = px + 3\) und \(y = (p - 2)x - 1\) senkrecht aufeinander?', r'\(p = 1\)', r'Das Produkt der Steigungen muss \(-1\) sein:\[ p(p - 2) = -1 \]\[ p^2 - 2p + 1 = 0 \]\[ (p - 1)^2 = 0 \]\[ p = 1 \]Probe: Die Steigungen sind dann \(1\) und \(-1\).', '2/2 if gleich(1*(1 - 2), -1) else 0', werte=dict(y=['p*x + 3', '(p - 2)*x - 1'], p=['p', '1'])),
 ]),

 dict(id='v3', kompetenz='3.2-3', stufe='vertiefung', titel='Rund um eine Spiegelachse', rechner=False, lernen='p5', terme=False,
  auftrag=r"An einer Geraden \(a\) wird gespiegelt. Aus dem Punkt \(P(-3 \mid 6)\) wird dabei der Punkt \(P'(5 \mid 2)\).", teile=[
  t(r'Bestimme die Gleichung von \(a\).', r'\(y = 2x + 2\)', r"\(a\) ist die Mittelsenkrechte der Strecke \(PP'\). Mittelwerte: \(\frac{-3 + 5}{2} = 1\) und \(\frac{6 + 2}{2} = 4\), also liegt \(M(1 \mid 4)\) auf \(a\). Die Strecke hat die Steigung \(\frac{2 - 6}{5 - (-3)} = -\frac{1}{2}\), die Achse also \(m = 2\).\[ 4 = 2 \cdot 1 + b \]\[ b = 2 \]",
    '-1/steigung((-3, 6), (5, 2))*(x - 1) + 4', g='2*x + 2', werte=dict(M='punkt(1, 4)')),
  t(r'Welchen Bildpunkt hat \(Q(8 \mid 8)\)?', r"\(Q'(0 \mid 12)\)" + BILD_ACHSE, r'Die Senkrechte zu \(a\) durch \(Q\) hat die Steigung \(-\frac{1}{2}\):\[ 8 = -\frac{1}{2} \cdot 8 + b \]\[ b = 12 \]Schnitt mit \(a\):\[ -\frac{1}{2}x + 12 = 2x + 2 \]\[ 10 = \frac{5}{2}x \]\[ x = 4 \]Einsetzen: \(y = 2 \cdot 4 + 2 = 10\). Von \(Q\) nach \((4 \mid 10)\) sind es \(4\) nach links und \(2\) nach oben. Nochmals gleich weit: \(4 - 4 = 0\) und \(10 + 2 = 12\).',
    'punkt(2*4 - 8, 2*10 - 8) if gleich(2*4 + 2, 10) and gleich(-(4 - 8)/2 + 8, 10) else punkt(9, 9)', werte=dict(b='12', x=['x', '4'], y='10')),
  t(r'Wie weit ist \(a\) von der parallelen Geraden mit der Gleichung \(y = 2x - 8\) entfernt? Gib die Länge exakt an.', r'\(2\sqrt{5}\)', r'Den Abstand misst man senkrecht. Die Senkrechte durch \((0 \mid 2)\) auf \(a\) ist \(y = -\frac{1}{2}x + 2\). Schnitt mit der Parallelen:\[ -\frac{1}{2}x + 2 = 2x - 8 \]\[ 10 = \frac{5}{2}x \]\[ x = 4 \]Einsetzen: \(y = 2 \cdot 4 - 8 = 0\). Abstand von \((0 \mid 2)\) zu \((4 \mid 0)\):\[ \sqrt{4^2 + 2^2} = \sqrt{20} = 2\sqrt{5} \]',
    '(2 + 8)/sqrt(1 + 2**2)', werte=dict(y=['2*x - 8', '-x/2 + 2', '0'], x=['x', '4'])),
 ]),

 dict(id='v4', kompetenz='3.2-3', stufe='vertiefung', titel='Zwei gesuchte Punkte', rechner=False, lernen='p6', terme=False,
  auftrag='Mach zuerst eine Skizze. Berechne dann den gesuchten Punkt.', teile=[
  t(r'Ein Kreis geht durch \(P(1 \mid 7)\) und \(Q(7 \mid 5)\). Sein Mittelpunkt \(M\) liegt auf der Geraden \(y = \frac{1}{2}x - 1\). Bestimme \(M\) und den Radius (exakt).', r'\(M(2 \mid 0)\), Radius \(5\sqrt{2}\)' + BILD_KREIS, r'\(M\) ist von \(P\) und \(Q\) gleich weit entfernt, liegt also auch auf der Mittelsenkrechten von \(PQ\). Sie geht durch \((4 \mid 6)\). \(PQ\) hat die Steigung \(\frac{5 - 7}{7 - 1} = -\frac{1}{3}\), die Mittelsenkrechte also \(3\):\[ 6 = 3 \cdot 4 + b \]\[ b = -6 \]Schneiden:'
    r'\[ 3x - 6 = \frac{1}{2}x - 1 \]\[ \frac{5}{2}x = 5 \]\[ x = 2 \]Einsetzen: \(y = 3 \cdot 2 - 6 = 0\). Radius:\[ \overline{MP} = \sqrt{(1 - 2)^2 + 7^2} = \sqrt{50} = 5\sqrt{2} \]Kontrolle: \(\overline{MQ} = \sqrt{5^2 + 5^2} = \sqrt{50}\)',
    '(punkt((6 - 1)/(3 - 0.5), (6 - 1)/(3 - 0.5)/2 - 1), sqrt((1 - 2)**2 + 7**2), gleich(sqrt((7 - 2)**2 + 5**2), sqrt((1 - 2)**2 + 7**2)))', werte=dict(y=['x/2 - 1', '0'], x=['x', '2'], b='-6', str_MP='sqrt(50)', str_MQ='sqrt(50)')),
  t(r'Von einem Dreieck kennt man \(A(-2 \mid 1)\), \(B(4 \mid -1)\) und den Schnittpunkt der Höhen \(H(1 \mid 2)\). Bestimme \(C\).', r'\(C(2 \mid 5)\)', r'Die Höhe durch \(C\) steht senkrecht auf \(AB\) und geht durch \(H\). \(AB\) hat die Steigung \(\frac{-1 - 1}{4 - (-2)} = -\frac{1}{3}\), die Höhe also \(3\):\[ 2 = 3 \cdot 1 + b \]\[ b = -1 \]'
    r'Die Höhe durch \(B\) geht auch durch \(H\), ihre Steigung ist \(\frac{2 - (-1)}{1 - 4} = -1\). Die Seite \(AC\) steht senkrecht darauf und hat die Steigung \(1\):\[ 1 = -2 + b \]\[ b = 3 \]\(C\) liegt auf beiden Geraden:\[ 3x - 1 = x + 3 \]\[ x = 2 \]Einsetzen: \(y = 2 + 3 = 5\)',
    '(punkt((3 + 1)/(3 - 1), (3 + 1)/(3 - 1) + 3), gleich(steigung((-2, 1), (1, 2))*steigung((4, -1), (2, 5)), -1))', werte=dict(b=['-1', '3'], x='2', y='5')),
 ]),

 dict(id='v5', kompetenz='3.2-3', stufe='vertiefung', titel='Länge oder Fläche ist bekannt', rechner=False, lernen='p6', terme=False,
  auftrag='Längen und Flächen sind ohne Einheit angegeben.', teile=[
  t(r'Eine Gerade hat die Steigung \(-\frac{3}{4}\). Das Stück zwischen den beiden Achsen ist \(15\) lang. Bestimme alle möglichen Gleichungen.', r'\(y = -\frac{3}{4}x + 9\) oder \(y = -\frac{3}{4}x - 9\)',
    r'Ansatz \(y = -\frac{3}{4}x + b\). Die Nullstelle ist \(x = \frac{4}{3}b\). Das Stück ist die Hypotenuse eines rechtwinkligen Dreiecks mit den Katheten \(|b|\) und \(\frac{4}{3}|b|\):\[ b^2 + \frac{16}{9}b^2 = 15^2 \]\[ \frac{25}{9}b^2 = 225 \]\[ b^2 = 81 \]\[ b = \pm 9 \]'
    r'Die Gerade kann oberhalb oder unterhalb des Ursprungs vorbeigehen.', '(-3/4*x + 15/sqrt(1 + (4/3)**2), -3/4*x - 15/sqrt(1 + (4/3)**2))', werte=dict(y=['-3*x/4 + 9', '-3*x/4 - 9', '-3*x/4 + b'], b=['9', '-9'], x=['x', '12', '-12'])),
  t(r'Es ist \(p \gt 0\). Die Geraden \(y = x + p\) und \(y = -\frac{1}{2}x + p\) bilden mit der \(x\)-Achse ein Dreieck. Drücke seine Fläche \(A\) durch \(p\) aus.', r'\(A = \frac{3}{2}p^2\)', r'Beide Geraden haben den Achsenabschnitt \(p\), sie schneiden sich in \((0 \mid p)\). Die Nullstellen sind \(-p\) und \(2p\), die Grundseite ist \(2p - (-p) = 3p\) lang:\[ A = \frac{3p \cdot p}{2} = \frac{3}{2}p^2 \]',
    '(2*p - (-p))*p/2', werte=dict(A='1.5*p**2', y=['x + p', '-x/2 + p'])),
  t(r'Für welches \(p\) hat das Dreieck aus b) die Fläche \(54\)?', r'\(p = 6\)', r'\[ \frac{3}{2}p^2 = 54 \]\[ p^2 = 36 \]\[ p = 6 \]Die Lösung \(-6\) fällt weg, denn \(p\) ist positiv.', 'sqrt(54*2/3)'),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.2-3', stufe='zusatz', titel='Lichtstrahl am Spiegel', rechner=False, lernen='p4', bild=BILD_SPIEGEL, terme=False,
  auftrag=r'Ein Lichtstrahl geht von \(A(1 \mid 4)\) zum Spiegel auf der \(x\)-Achse, wird im Punkt \(R\) reflektiert und trifft \(B(7 \mid 2)\). Vor und nach \(R\) bildet er mit dem Spiegel gleich grosse Winkel.', teile=[
  t(r'Bestimme \(R\).', r'\(R(5 \mid 0)\)' + BILD_SPIEGEL2, r"Spiegle \(A\) an der \(x\)-Achse: \(A'(1 \mid -4)\). Weil die Winkel gleich gross sind, liegen \(A'\), \(R\) und \(B\) auf einer Geraden. Ihre Steigung ist \(\frac{2 - (-4)}{7 - 1} = 1\).\[ 2 = 7 + b \]\[ b = -5 \]Nullstelle von \(y = x - 5\): \(x = 5\)<br>Kontrolle: Von \(A\) nach \(R\) ist die Steigung \(\frac{0 - 4}{5 - 1} = -1\), von \(R\) nach \(B\) ist sie \(1\).",
    "(punkt(5, 0), gleich(steigung((1, 4), (5, 0)), -steigung((5, 0), (7, 2))))", werte=dict(A_strich='punkt(1, -4)', b='-5', y='x - 5', x=['x', '5'])),
  t(r'Wie lang ist der Weg von \(A\) über \(R\) nach \(B\)? Gib die Länge exakt an.', r'\(6\sqrt{2}\)', r"Die Strecke von \(A\) nach \(R\) ist gleich lang wie jene von \(A'\) nach \(R\). Der ganze Weg ist also so lang wie die Strecke \(A'B\):\[ \sqrt{(7 - 1)^2 + (2 + 4)^2} = \sqrt{72} = 6\sqrt{2} \]", 'sqrt((5 - 1)**2 + 4**2) + sqrt((7 - 5)**2 + 2**2)'),
 ]),

 dict(id='z2', kompetenz='3.2-3', stufe='zusatz', titel='Eine Gerade halbiert das Dreieck', rechner=False, lernen='p6', bild=BILD_HALB, terme=False,
  auftrag=r'Das Dreieck \(OAB\) hat die Ecken \(O(0 \mid 0)\), \(A(6 \mid 0)\) und \(B(2 \mid 6)\). Eine Gerade soll seine Fläche halbieren.', teile=[
  t(r'Die Gerade geht durch \(O\). Bestimme ihre Gleichung.', r'\(y = \frac{3}{4}x\)', r'Sie muss durch die Mitte \(M\) von \(AB\) gehen: Dann haben beide Teildreiecke gleich lange Grundseiten auf \(AB\) und dieselbe Höhe. \(M(4 \mid 3)\) gibt \(m = \frac{3}{4}\).', '((0 + 6)/2)/((6 + 2)/2)*x', g='0.75*x', werte=dict(M='punkt(4, 3)')),
  t(r'Die Gerade ist horizontal. Bestimme ihre Gleichung exakt.', r'\(y = 6 - 3\sqrt{2}\)', r'Die ganze Fläche ist \(\frac{6 \cdot 6}{2} = 18\). Eine Horizontale auf der Höhe \(c\) schneidet oben ein Dreieck ab, das dem ganzen ähnlich ist. Seine Höhe ist \(6 - c\). Im ganzen Dreieck sind Grundseite und Höhe gleich lang, also ist auch seine Grundseite \(6 - c\):\[ \frac{(6 - c)^2}{2} = 9 \]\[ 6 - c = \sqrt{18} = 3\sqrt{2} \]\[ c = 6 - 3\sqrt{2} \]Die Gerade heisst \(y = 6 - 3\sqrt{2}\), es ist \(y \approx 1.76\).',
    '6 - sqrt(2*9)', werte=dict(c='6 - 3*sqrt(2)', y=['6 - 3*sqrt(2)', '1.757'])),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.2-2, 3.2-3', stufe='anwendung', niveau='einfach', titel='Druck beim Tauchen', rechner=False, lernen='p7',
  auftrag=r'An der Wasseroberfläche ist der Druck \(1\) bar. Beim Tauchen nimmt er pro \(10\text{ m}\) Tiefe um \(1\) bar zu.', teile=[
  t(r'Bestimme die Funktion \(p(h)\) für den Druck in bar in der Tiefe \(h\) in Metern.', r'\(p(h) = 0.1h + 1\)', r'An der Oberfläche ist \(h = 0\) und der Druck \(1\), also \(b = 1\). Pro Meter sind es \(\frac{1}{10} = 0.1\) bar mehr, also \(m = 0.1\).', '1/10*h + 1', werte=dict(p='lambda h: 0.1*h + 1', m='0.1', b='1')),
  t(r'Wie gross ist der Druck in \(23\text{ m}\) Tiefe?', r'\(3.3\) bar', r'\(0.1 \cdot 23 + 1 = 3.3\)', '1 + 23/10'),
  t(r'Eine Kamera hält höchstens \(6\) bar aus. Wie tief darf man mit ihr tauchen?', r'Höchstens \(50\text{ m}\)', r'\[ 0.1h + 1 = 6 \]\[ h = 50 \]Der Druck wird mit der Tiefe grösser, darum ist \(50\text{ m}\) die grösste erlaubte Tiefe.', '(6 - 1)*10', werte=dict(h='50')),
 ]),

 dict(id='a2', kompetenz='3.2-2, 3.2-3', stufe='anwendung', niveau='einfach', titel='Abwasserleitung', rechner=False, lernen='p3',
  auftrag=r'Eine Abwasserleitung beginnt beim Haus \(80\text{ cm}\) unter dem ebenen Boden und fällt mit \(2\,\%\). Nach \(20\text{ m}\), horizontal gemessen, kommt ein Schacht. Dort beginnt \(40\text{ cm}\) tiefer eine zweite Leitung. Sie fällt mit \(3\,\%\) und endet \(40\text{ m}\) vom Haus entfernt. \(x\) ist die Entfernung vom Haus in Metern, \(y\) die Höhe in Zentimetern. Auf der Höhe des Bodens ist \(y = 0\).', teile=[
  t('Gib die Gleichung der ersten Leitung an. Wie tief unter dem Boden liegt ihr Ende?', r'\(y = -2x - 80\), \(120\text{ cm}\) unter dem Boden', r'\(2\,\%\) Gefälle sind \(2\text{ cm}\) pro Meter, also ist \(m = -2\). Beim Haus ist \(y = -80\), das ist der Achsenabschnitt. Am Ende ist \(x = 20\):\[ y = -2 \cdot 20 - 80 = -120 \]', '(-0.02*100*x - 80, 80 + 0.02*20*100)', g='-2*x - 80', x=[20], werte=dict(y=['-2*x - 80', '-80', '-120', '0'])),
  t('Gib die Gleichung der zweiten Leitung und ihre Definitionsmenge an.', r'\(y = -3x - 100\), \(D = \left[20; 40\right]\)', r'Die zweite Leitung beginnt \(40\text{ cm}\) unter dem Ende der ersten, also im Punkt \((20 \mid -160)\). Ihre Steigung ist \(-3\):\[ -160 = -3 \cdot 20 + b \]\[ b = -100 \]', "mit_d('-3x - 100', 20, 40) if all(gleich(-3*x - 100, -120 - 40 - 0.03*100*(x - 20)) for x in (20, 30, 40)) else ''", g='-3*x - 100'),
  t('Statt mit einem Schacht verlegt man eine einzige gerade Leitung vom selben Anfang zum selben Ende. Wie viel Prozent Gefälle hat sie?', r'\(3.5\,\%\)' + BILD_ROHR, r'Das Ende liegt bei \(y = -3 \cdot 40 - 100 = -220\). Steigung:\[ m = \frac{-220 - (-80)}{40 - 0} = -3.5 \]Das sind \(3.5\text{ cm}\) pro Meter.', '(120 + 40 + 0.03*20*100 - 80)/(40*100)', werte=dict(m='-3.5', y='-220')),
 ]),

 dict(id='a3', kompetenz='3.2-1, 3.2-3', stufe='anwendung', niveau='mittel', titel='Wasserrechnung', rechner=False, lernen='p8', lang=True,
  auftrag=r'Eine Gemeinde bietet zwei Wassertarife an. Tarif A kostet CHF \(90\) im Quartal, \(30\text{ m}^3\) Wasser sind inbegriffen. Jeder weitere Kubikmeter kostet CHF \(3.50\). Tarif B kostet CHF \(42\) im Quartal, dazu CHF \(2\) für jeden Kubikmeter. \(x\) ist der Verbrauch in \(\text{m}^3\).', teile=[
  t(r'Gib die Kosten bei Tarif A als Funktion \(A(x)\) an.', faelle('A(x)', ('90', r'0 \leq x \leq 30'), ('3.5x - 15', r'x \gt 30')), r'Bis \(30\text{ m}^3\) sind es immer CHF \(90\). Danach kommen CHF \(3.50\) für jeden Kubikmeter über \(30\) dazu:\[ 90 + 3.5(x - 30) \]\[ = 90 + 3.5x - 105 \]\[ = 3.5x - 15 \]Bei \(x = 30\) geben beide Zeilen \(90\).',
    "(None, None, 90, bereich('0 <= x <= 30'), 90 + 3.5*(x - 30))", werte=dict(A='lambda x: 90 if x <= 30 else 3.5*x - 15', x=['x', '30', '40'])),
  t(r'Bei welchem Verbrauch kosten beide Tarife gleich viel?', r'Bei \(24\text{ m}^3\) und bei \(38\text{ m}^3\)', r'Beide Abschnitte von A prüfen.<br>Bis \(30\text{ m}^3\):\[ 2x + 42 = 90 \]\[ x = 24 \]Über \(30\text{ m}^3\):\[ 2x + 42 = 3.5x - 15 \]\[ 57 = 1.5x \]\[ x = 38 \]Beide Werte liegen im Bereich, für den gerechnet wurde.' + BILD_WASSER, '((90 - 42)/2, (42 + 15)/(3.5 - 2))', werte=dict(x=['24', '38'])),
  t(r'Ein Haushalt braucht im Quartal zwischen \(28\) und \(36\) Kubikmeter. Welchen Tarif soll er wählen?', 'Tarif A', r'Zwischen \(24\) und \(38\) Kubikmetern liegt der Graph von A unter jenem von B. Beispiel mit \(32\): A kostet \(3.5 \cdot 32 - 15 = 97\), B kostet \(2 \cdot 32 + 42 = 106\).', "gibt(all((90 if x <= 30 else 90 + 3.5*(x - 30)) < 42 + 2*x for x in range(28, 37)), 'Tarif A', 'Tarif B')"),
 ]),

 dict(id='a4', kompetenz='3.2-2, 3.2-3', stufe='anwendung', niveau='anspruchsvoll', titel='Messsignal eines Wassertanks', rechner=True, lernen='p4',
  auftrag=r'Ein Sensor misst, wie hoch das Wasser in einem Tank steht, und gibt einen elektrischen Strom aus. Beim leeren Tank sind es \(4\text{ mA}\), bei \(250\text{ cm}\) Wasser \(20\text{ mA}\). Dazwischen hängt der Strom \(I\) linear von der Höhe \(h\) ab.', teile=[
  t(r'Bestimme \(I(h)\) mit \(h\) in cm und \(I\) in mA.', r'\(I(h) = 0.064h + 4\)', r'Achsenabschnitt: \(I(0) = 4\). Steigung:\[ m = \frac{20 - 4}{250 - 0} = \frac{16}{250} = 0.064 \]', '(20 - 4)/250*h + 4', werte=dict(I='lambda h: 0.064*h + 4', m='0.064')),
  t(r'Der Sensor gibt \(13.6\text{ mA}\) aus. Wie hoch steht das Wasser?', r'\(150\text{ cm}\)', r'\[ 0.064h + 4 = 13.6 \]\[ h = \frac{9.6}{0.064} = 150 \][[(13.6-4)÷0.064|150]]', '250*(13.6 - 4)/(20 - 4)', werte=dict(h='150')),
  t(r'Die Anzeige rundet den Strom auf eine Dezimale. Sie zeigt \(12.0\text{ mA}\). Zwischen welchen Höhen kann das Wasser stehen? Runde auf eine Dezimale (in cm).', r'Zwischen \(124.2\text{ cm}\) und \(125.8\text{ cm}\)', r'Der Strom liegt zwischen \(11.95\) und \(12.05\), denn nur diese Werte werden auf \(12.0\) gerundet. Beide Grenzen einsetzen:\[ h = \frac{11.95 - 4}{0.064} \approx 124.2 \][[(11.95-4)÷0.064|124.21875]]\[ h = \frac{12.05 - 4}{0.064} \approx 125.8 \][[(12.05-4)÷0.064|125.78125]]',
    '(250*(12 - 0.05 - 4)/16, 250*(12 + 0.05 - 4)/16)', werte=dict(h=['124.21875', '125.78125'])),
 ]),
]

# Platz auf dem gedruckten Blatt in mm, wo die Schätzung aus der Länge des Lösungswegs zu gross ausfällt
PLATZ = dict(k1=(12, 12, 10, 8), k5=(12, 12, 12, 20), k7=(18, 18, 18), k10=(15, 25), k12=(15, 12, 28), k16=(15, 15, 15, 25), k17=(15, 20, 25),
             k18=(20, 20, 25), k19=(15, 18, 18, 22), k20=(15, 35, 30), k21=(15, 30, 18), k22=(10, 22, 12, 18), k23=(20, 12, 18), k24=(28, 18),
             k26=(28, 18, 20), v1=(15, 12, 12), a2=(15, 18, 18))
for _a in AUFGABEN:
    for _t, _p in zip(_a['teile'], PLATZ.get(_a['id'], ())):
        _t['platz'] = _p

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
