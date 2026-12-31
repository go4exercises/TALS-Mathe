r"""Lernpfad 4.2 Stereometrie (Schwerpunktfach): Körper beschreiben, ihre Elemente, Volumen und Oberflächen berechnen, Ähnlichkeit im Raum.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Schrägbilder, Lagebeziehungen und Winkel ohne Körperberechnung gehören zu 4.1, Extremwerte an ebenen Figuren zu 3.1,
Vektoren zu 4.3. Extremwerte an Körpern ohne Ableitung: mit der Tabellenfunktion.

HILFEN    tief und hoch suchen Stelle und Wert des Extremums auf einem Raster, unabhängig vom Lösungsweg.
BILDER    Ansicht ist ein Raum in senkrechter Projektion: Kreise werden zu Ellipsen, deren Achsen zum Blickwinkel passen, die Kugel bleibt
          ein Kreis. koerper zeichnet jedes konvexe Vieleck samt verdeckten Kanten, mantel Zylinder, Kegel und Stumpf mit echten
          Tangenten, kugel, halbkugel und kappe Kugelteile, sektor Kreissektoren, pfad3 Wege auf Zylinder und Kegel.
"""
import itertools
import math

from kompetenzen_bild import _strich, bogen
from lernpfad_bild import (BLAU, GITTER, GRAU, GRUEN, LILA, ORANGE, Raum, SCHWARZ, bogen, ellipse, figur, halbellipse, kreis, name, rechterwinkel, schrift, strecke, tafel, vieleck)

SEITE = dict(datei='lernpfade/stereometrie.html', nr='4.2', titel='Stereometrie', matrix='s4a', nav='s4-2a',
             lead='§A Aufgaben mit §T Teilaufgaben, vom Steckbrief der Körper bis zu Körpern in Körpern. Zu jeder Aufgabe gibt es das Resultat '
                  'und den ganzen Lösungsweg.',
             vorwissen=r'Der Satz des Pythagoras, zum Beispiel \(\sqrt{5^2 + 12^2} = 13\), Sinus, Cosinus und Tangens im rechtwinkligen Dreieck '
                       r'und die Fläche des gleichseitigen Dreiecks, \(A = \frac{a^2\sqrt{3}}{4}\).',
             vorlink=[('Themenseite Trigonometrische Berechnungen', 'grundlagen/g5-3-trigonometrische-berechnungen.html'),
                      ('Themenseite Zentrische Streckung und Ähnlichkeit', 'grundlagen/g5-2d-zentrische-streckung-aehnlichkeit.html')],
             kurz=['Körper beschreiben', 'Elemente, Volumen und Oberfläche', 'Ähnlichkeit im Raum'],
             anwendung='Hier geht es um Körper aus Technik und Alltag. Entscheide selbst, welche Teile du brauchst und welche Flächen zählen.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[11, 260, 45], vertiefung=[8, 55, 14], zusatz=[0, 16, 26], anwendung=80)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.2-1'): 9, ('vertiefung', '4.2-1'): 2, ('kern', '4.2-2'): 65, ('vertiefung', '4.2-2'): 9, ('zusatz',
          '4.2-2'): 2, ('kern', '4.2-3'): 14, ('vertiefung', '4.2-3'): 2, ('zusatz', '4.2-3'): 4, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/stereometrie.html#thema={n}') for n in range(1, 14)}
TAB = 'Tabellenfunktion: Taste <b>table</b>, den Term bei f(x)= eintippen.'


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    """Teilaufgabe. Gesucht sind Grössen und nicht umgeformte Terme, darum ohne Termvergleich (terme=False)."""
    mehr.setdefault('terme', False)
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=werte) if werte else {}), **mehr)


def tief(f, von, bis, stelle=False, n=600):
    """Kleinster Wert auf einem Raster, das um die beste Stelle herum feiner wird (stelle=True: diese Stelle)."""
    a, b = von, bis
    for _ in range(4):
        x = min((a + (b - a) * i / n for i in range(n + 1)), key=f)
        a, b = max(von, x - 2 * (b - a) / n), min(bis, x + 2 * (b - a) / n)
    return round(x, 3) if stelle else f(x)


def hoch(f, von, bis, stelle=False):
    x = tief(lambda z: -f(z), von, bis, stelle)
    return x if stelle else -x


HILFEN = dict(tief=tief, hoch=hoch)


# ── Bausteine ─────────────────────────────────────────────────────────────────────────────────────
# ── Bausteine für Körper ──────────────────────────────────────────────────────────────────────────
class Ansicht(Raum):
    """Raum mit senkrechter Projektion statt Schrägbild: Blick um neigung Grad von oben, Körper um drehung Grad gedreht. Kugeln bleiben
    rund, liegende Kreise werden Ellipsen. Gebraucht für alles Runde; kanten(), flaeche(), punkt() kommen von Raum."""
    def __init__(self, ursprung, massstab, drehung=0, neigung=15):
        self.u, self.m = ursprung, massstab
        a, e = math.radians(drehung), math.radians(neigung)
        self.q, self.c = math.sin(e), math.cos(e)
        self.rechts, self.oben = (-math.sin(a), math.cos(a), 0), (-math.cos(a) * self.q, -math.sin(a) * self.q, self.c)
        self.blick = (math.cos(a) * self.c, math.sin(a) * self.c, self.q)

    def p(self, x, y, z):
        s = lambda v: x * v[0] + y * v[1] + z * v[2]
        return self.u[0] + self.m * s(self.rechts), self.u[1] - self.m * s(self.oben)

    def e(self, x, z):
        """Bildpunkt in der Achsenebene: x nach rechts, z nach oben."""
        return self.u[0] + self.m * x, self.u[1] - self.m * self.c * z


def koerper(R, ecken, flaechen, farbe=BLAU, fuellung=0.09, dicke=2, verdeckt=True):
    """Konvexer Körper aus ebenen Flächen (Listen von Eckennummern) in Raum oder Ansicht: Kanten zwischen zwei abgewandten Flächen strichliert."""
    blick = getattr(R, 'blick', None) or (1, R.sx, R.sy)
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    mitte = [sum(e[i] for e in ecken) / len(ecken) for i in range(3)]
    kanten, farbig = {}, ''
    for f in flaechen:
        a, b, c = (ecken[i] for i in f[:3])
        u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if dot(n, [p - q for p, q in zip(a, mitte)]) < 0:
            n = [-k for k in n]
        vorn = dot(n, blick) > 1e-9
        farbig += R.flaeche(*(ecken[i] for i in f), farbe=farbe, deckkraft=fuellung) if vorn and fuellung else ''
        for i, j in zip(f, [*f[1:], f[0]]):
            k = (min(i, j), max(i, j))
            kanten[k] = kanten.get(k, False) or vorn
    paare = lambda an: [(ecken[i], ecken[j]) for (i, j), da in kanten.items() if da == an]
    return farbig + (R.kanten(*paare(False), farbe=farbe, verdeckt=True) if verdeckt else '') + R.kanten(*paare(True), farbe=farbe, dicke=dicke)


def stumpfkoerper(grund, spitze, k=0.0):
    """(Ecken, Flächen) einer Pyramide über dem Vieleck grund; k > 0: Stumpf, die Deckfläche ist die k-fach verkleinerte Grundfläche."""
    n, hin = len(grund), lambda e: tuple(s + (x - s) * k for x, s in zip(e, spitze))
    if not k:
        return [*grund, spitze], [list(range(n)), *([i, (i + 1) % n, n] for i in range(n))]
    return [*grund, *(hin(e) for e in grund)], [list(range(n)), list(range(n, 2 * n)), *([i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n))]


def quaderkoerper(a, b, c, o=(0, 0, 0)):
    """(Ecken, Flächen) eines Quaders, o ist die Mitte der Grundfläche."""
    g = [(o[0] + i * a / 2, o[1] + j * b / 2, o[2]) for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    return ([*g, *((x, y, z + c) for x, y, z in g)],
            [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def ell(x, y, rx, ry, s, vorn, farbe=BLAU, dicke=2, art=None, m=True):
    """Bogen der Ellipse zwischen den beiden Punkten auf der Höhe y + s·ry: vorn der untere, sonst der obere (strichliert)."""
    c = math.sqrt(max(0, 1 - s * s))
    gross = int((s < 0) == vorn)
    d = f'A{rx:.1f} {ry:.1f} 0 {gross} {0 if vorn else 1} {x + rx * c:.1f} {y + s * ry:.1f}'
    if not m:
        return d
    art = ('' if vorn else '5 4') if art is None else art
    return f'<path d="M{x - rx * c:.1f} {y + s * ry:.1f}{d}" {_strich(farbe, dicke if vorn else 1.4, art)}/>'


def mantel(A, z1, r1, z2, r2, farbe=BLAU, dicke=2, fuellung=0.09, unten=True, oben='voll', art=''):
    """Zylinder, Kegel oder Kegelstumpf mit senkrechter Achse in einer Ansicht: Umrisslinien als Tangenten an beide Ellipsen.
    unten False lässt die untere Ellipse weg, oben 'voll', 'vorn' (Rückseite strichliert) oder ''."""
    (x, y1), (_, y2), q, m = A.e(0, z1), A.e(0, z2), A.q, A.m
    s = -q * m * (r1 - r2) / (y1 - y2)
    if s <= -1:                                                  # flacher Kegel, steil von oben gesehen: der ganze Mantel ist sichtbar, kein Umriss
        return (ellipse(x, y1, m * r1, q * m * r1, farbe, dicke, farbe + '%02x' % round(255 * fuellung)) + (ellipse(x, y2, m * r2, q * m * r2, farbe, dicke) if r2 and oben else ''))
    c = math.sqrt(1 - s * s)
    P = lambda y, r, v: (x + v * m * r * c, y + s * q * m * r)
    (al, bl), (ar, br), (cl, dl), (cr, dr) = P(y1, r1, -1), P(y1, r1, 1), P(y2, r2, -1), P(y2, r2, 1)
    t = ''
    if fuellung:
        u = ell(x, y1, m * r1, q * m * r1, s, True, m=False) if r1 else ''
        o = f'A{m * r2:.1f} {q * m * r2:.1f} 0 {int(s > 0)} 0 {cl:.1f} {dl:.1f}' if r2 else ''
        t += f'<path d="M{al:.1f} {bl:.1f}{u}L{cr:.1f} {dr:.1f}{o}Z" fill="{farbe}" fill-opacity="{fuellung}"/>'
    if r1 and unten:
        t += ell(x, y1, m * r1, q * m * r1, s, False, farbe) + ell(x, y1, m * r1, q * m * r1, s, True, farbe, dicke, art=art)
    if r2 and oben:
        t += ellipse(x, y2, m * r2, q * m * r2, farbe, dicke, art=art) if oben == 'voll' else ell(x, y2, m * r2, q * m * r2, s, False, farbe) + ell(x, y2, m * r2, q * m * r2, s, True, farbe, dicke, art=art)
    return t + strecke(al, bl, cl, dl, farbe, dicke, art) + strecke(ar, br, cr, dr, farbe, dicke, art)


def kugelkreis(A, zm, r, z, farbe=BLAU, dicke=1.6, hinten=True):
    """Schnittkreis einer Kugel (Mitte auf der Achse in der Höhe zm) in der Höhe z über der Mitte: Rückseite strichliert."""
    rs = math.sqrt(r * r - z * z)
    x, y = A.e(0, zm + z)
    s = -z * A.q / A.c / rs
    if s <= -1:
        return ellipse(x, y, A.m * rs, A.m * A.q * rs, farbe, dicke)
    return (ell(x, y, A.m * rs, A.m * A.q * rs, s, False, farbe) if hinten else '') + (ell(x, y, A.m * rs, A.m * A.q * rs, s, True, farbe, dicke) if s < 1 else '')


def kugel(A, zm, r, farbe=BLAU, dicke=2, fuellung=0.09, aequator=True):
    x, y = A.e(0, zm)
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{A.m * r:.1f}" fill="{farbe}" fill-opacity="{fuellung}"/>' + kreis(x, y, A.m * r, farbe, dicke)
            + (kugelkreis(A, zm, r, 0, farbe, 1.3) if aequator else ''))


def halbkugel(A, z, r, oben=True, farbe=BLAU, dicke=2, fuellung=0.09, rand='voll'):
    """Halbkugel über (oben) oder unter dem Kreis in der Höhe z; rand 'voll' (offener Kreis von oben gesehen), 'vorn' oder ''."""
    x, y = A.e(0, z)
    k, q = A.m * r, A.m * r * A.q
    weg = f'M{x - k:.1f} {y:.1f}A{k:.1f} {k:.1f} 0 0 {1 if oben else 0} {x + k:.1f} {y:.1f}'
    zu = f'A{k:.1f} {q:.1f} 0 0 {1 if oben else 0} {x - k:.1f} {y:.1f}Z'
    r_ = '' if not rand else ellipse(x, y, k, q, farbe, dicke) if rand == 'voll' else halbellipse(x, y, k, q, False, farbe, 1.4) + halbellipse(x, y, k, q, True, farbe, dicke)
    return f'<path d="{weg}{zu}" fill="{farbe}" fill-opacity="{fuellung}"/><path d="{weg}" {_strich(farbe, dicke, "")}/>' + r_


def kappe(A, z, rs, h, farbe=BLAU, dicke=2, fuellung=0.09, rand=True):
    """Kugelkappe der Höhe h über dem Schnittkreis mit Radius rs in der Höhe z (h kleiner als der Kugelradius)."""
    r = (rs * rs + h * h) / (2 * h)
    x, y = A.e(0, z)
    m, q = A.m * rs, A.m * rs * A.q
    s = -(r - h) * A.q / A.c / rs
    kx, ky = m * math.sqrt(1 - s * s), y + s * q
    bogen_ = f'M{x - kx:.1f} {ky:.1f}A{A.m * r:.1f} {A.m * r:.1f} 0 0 1 {x + kx:.1f} {ky:.1f}'
    return (f'<path d="{bogen_}A{m:.1f} {q:.1f} 0 1 1 {x - kx:.1f} {ky:.1f}Z" fill="{farbe}" fill-opacity="{fuellung}"/><path d="{bogen_}" {_strich(farbe, dicke, "")}/>'
            + (ell(x, y, m, q, s, False, farbe) + ell(x, y, m, q, s, True, farbe, dicke) if rand else ''))


def sektor(x, y, r, mitte, winkel, innen=0, farbe=BLAU, dicke=2, fuellung=0.09):
    """Kreissektor oder Kreisringsektor um (x, y); mitte ist die Richtung der Winkelhalbierenden in Grad, mathematisch positiv."""
    P = lambda k, w: (x + k * math.cos(math.radians(w)), y - k * math.sin(math.radians(w)))
    a, b, g = mitte - winkel / 2, mitte + winkel / 2, int(winkel > 180)
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(r, a), P(r, b), P(innen, b), P(innen, a)
    zu = f'L{x3:.1f} {y3:.1f}A{innen} {innen} 0 {g} 1 {x4:.1f} {y4:.1f}Z' if innen else f'L{x:.1f} {y:.1f}Z'
    return f'<path d="M{x1:.1f} {y1:.1f}A{r:.1f} {r:.1f} 0 {g} 0 {x2:.1f} {y2:.1f}{zu}" fill="{farbe}" fill-opacity="{fuellung}" stroke="{farbe}" stroke-width="{dicke}" stroke-linejoin="round"/>'


def flach(punkte, farbe=BLAU, deckkraft=0.09, dicke=2):
    """Vieleck in Pixeln mit heller Füllung."""
    d = 'L'.join(f'{x:.1f} {y:.1f}' for x, y in punkte)
    return f'<path d="M{d}Z" fill="{farbe}" fill-opacity="{deckkraft}" stroke="{farbe}" stroke-width="{dicke}" stroke-linejoin="round"/>'


def mass(x1, y1, x2, y2, text='', dx=0, dy=0, farbe=GRAU, kursiv=False, anker='middle'):
    """Masslinie mit Querstrichen an beiden Enden; der Text steht um (dx, dy) neben der Mitte. kursiv für Grössen wie h."""
    l = math.hypot(x2 - x1, y2 - y1)
    u, v = -(y2 - y1) / l * 4, (x2 - x1) / l * 4
    t = strecke(x1, y1, x2, y2, farbe, 1.1) + strecke(x1 - u, y1 - v, x1 + u, y1 + v, farbe, 1.1) + strecke(x2 - u, y2 - v, x2 + u, y2 + v, farbe, 1.1)
    f = name if kursiv else schrift
    return t + (f((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, SCHWARZ, anker=anker) if text else '')


def achse(x1, y1, x2, y2, farbe=SCHWARZ):
    """Drehachse oder Symmetrieachse: strichpunktiert."""
    return strecke(x1, y1, x2, y2, farbe, 1.2, '9 3 2 3')


def b_quader():
    R = Raum((76, 146), 26)
    a, b, c = 4, 7, 4.4
    e = lambda x, y, z: R.p(x, y, z)
    t = [R.quader(a, b, c), R.kanten(((a, 0, 0), (0, b, c)), farbe=ORANGE, dicke=2.4)]
    (x1, y1), (x2, y2) = e(a, 0, 0), e(a, b, 0)
    t += [name((x1 + x2) / 2, y1 + 17, 'b'), name(e(a / 2, b, 0)[0] + 11, e(a / 2, b, 0)[1] + 10, 'a'), name(e(0, b, c / 2)[0] + 12, e(0, b, c / 2)[1] + 5, 'c')]
    x, y = e(a / 2, b / 2, c / 2)
    return figur('Quader mit den Kanten a nach hinten, b nach rechts und c nach oben. Die Raumdiagonale d führt von der vorderen unteren linken Ecke zur hinteren oberen rechten Ecke.',
                 290, 222, *t, name(x - 8, y - 9, 'd', ORANGE))


def b_grund():
    m, u = 9.2, 78
    tr = [(12, u), (12 + 14 * m, u), (12 + 10 * m, u - 3 * m), (12 + 4 * m, u - 3 * m)]
    A = figur('Gleichschenkliges Trapez, parallele Seiten 14 cm und 6 cm, Schenkel 5 cm.', 152, 106, flach(tr), schrift(12 + 7 * m, u + 17, '14 cm'), schrift(12 + 7 * m, u - 3 * m - 7, '6 cm'),
              schrift(12 + 1.5 * m, u - 1.9 * m - 8, '5 cm'), schrift(12 + 12.7 * m, u - 1.9 * m - 8, '5 cm'))
    m = 11
    s = [(76 + 4 * m * math.cos(math.radians(60 * i)), 53 + 4 * m * math.sin(math.radians(60 * i))) for i in range(6)]
    B = figur('Regelmässiges Sechseck mit der Seite 4 cm.', 152, 106, flach(s), schrift(76, 53 - 4 * m * 0.866 + 17, '4 cm'))
    m, x, y = 10, 46, 84
    w = math.radians(110)
    P = (x + 6 * m * math.cos(w), y - 6 * m * math.sin(w))
    C = figur('Dreieck mit den Seiten 6 cm und 9 cm, dazwischen liegt der Winkel 110°.', 152, 106, flach([(x, y), (x + 9 * m, y), P]), bogen(x, y, 15, 0, 110, ORANGE, 1.6),
              schrift(x + 18, y - 5, '110°', ORANGE, 12, 'start'), schrift(x + 4.5 * m, y + 16, '9 cm'), schrift((x + P[0]) / 2 - 6, (y + P[1]) / 2 + 2, '6 cm', anker='end'))
    return tafel([('Figur A', A), ('Figur B', B), ('Figur C', C)], 3, 140)


def b_pyramide():
    R = Raum((140, 178), 30, winkel=38, kurz=0.62)
    a, h = 5, 5.4
    g = [(a / 2, -a / 2, 0), (a / 2, a / 2, 0), (-a / 2, a / 2, 0), (-a / 2, -a / 2, 0)]
    S, M, F, E = (0, 0, h), (0, 0, 0), (a / 2, 0, 0), (a / 2, a / 2, 0)
    P = R.p
    t = [R.flaeche(M, F, S, farbe=ORANGE, deckkraft=0.13), koerper(R, *stumpfkoerper(g, S), fuellung=0.05),
         R.kanten((M, F), farbe=GRAU, verdeckt=True), R.kanten((M, S), farbe=GRUEN), R.kanten((F, S), farbe=ORANGE), R.kanten((E, S), farbe=LILA, dicke=2.4),
         rechterwinkel(*P(*M), (-1, 1), (0, -1), 9)]
    mi = lambda p, q: tuple((x + y) / 2 for x, y in zip(P(*p), P(*q)))
    t += [name(mi(M, S)[0] + 9, mi(M, S)[1] + 34, 'h', GRUEN), name(P(*F)[0] * 0.62 + P(*S)[0] * 0.38 + 14, P(*F)[1] * 0.62 + P(*S)[1] * 0.38 + 2, 'h', ORANGE, index='s'), name(mi(E, S)[0] + 12, mi(E, S)[1] + 4, 's', LILA),
          name(mi(g[0], g[1])[0], mi(g[0], g[1])[1] + 17, 'a', BLAU)]
    return figur('Gerade quadratische Pyramide mit Grundkante a, Seitenkante s bis zur Ecke, Körperhöhe h und Seitenhöhe h_s bis zur Mitte einer Grundkante.', 262, 232, *t)


def b_kegel():
    A = Ansicht((78, 168), 21, neigung=16)
    r, h = 3, 6.2
    m = math.hypot(r, h)
    P, S, M = A.e(r, 0), A.e(0, h), A.e(0, 0)
    t = [mantel(A, 0, r, h, 0), strecke(*M, *S, GRUEN, 1.8, '5 4'), strecke(*M, *P, ORANGE, 1.8, '5 4'), rechterwinkel(*M, (1, 0), (0, -1), 8),
         name(M[0] - 9, (M[1] + S[1]) / 2 + 12, 'h', GRUEN), name((M[0] + P[0]) / 2, M[1] - 5 + 1, 'r', ORANGE), name((P[0] + S[0]) / 2 + 14, (P[1] + S[1]) / 2 - 2, 'm', LILA)]
    w = math.degrees(math.atan2(r, h))
    t += [bogen(*S, 24, 270 - w, 270 + w, SCHWARZ, 1.3), name(S[0], S[1] - 6, 'w')]
    x, y, k = 258, 96, 74
    al = 360 * r / m
    t += [sektor(x, y, k, 90, al), bogen(x, y, 18, 90 - al / 2, 90 + al / 2, SCHWARZ, 1.3), name(x, y - 23, 'α')]
    e = (x + k * math.cos(math.radians(90 - al / 2)), y - k * math.sin(math.radians(90 - al / 2)))
    t += [name((x + e[0]) / 2 + 4, (y + e[1]) / 2 + 17, 'm', LILA), schrift(x, 146, 'abgewickelter Mantel', GRAU)]
    return figur('Links ein Kegel mit Radius r, Höhe h, Mantellinie m und Öffnungswinkel w an der Spitze. Rechts sein abgewickelter Mantel, ein Kreissektor mit Radius m und Zentriwinkel Alpha.', 344, 206, *t)


def b_stuempfe():
    R = Raum((82, 150), 15.5, kurz=0.5)
    a1, a2, h = 7, 3.6, 5.2
    g = [(a1 / 2, -a1 / 2, 0), (a1 / 2, a1 / 2, 0), (-a1 / 2, a1 / 2, 0), (-a1 / 2, -a1 / 2, 0)]
    k = a2 / a1
    V, F = stumpfkoerper(g, (0, 0, h / (1 - k)), k)
    P = R.p
    mi = lambda p, q: tuple((x + y) / 2 for x, y in zip(P(*p), P(*q)))
    t = [koerper(R, V, F), R.kanten((V[1], V[5]), farbe=LILA, dicke=2.4), R.kanten(((0, 0, 0), (0, 0, h)), farbe=GRUEN, verdeckt=True), name(P(0, 0, 0)[0] + 10, P(0, 0, h / 2)[1] + 5, 'h', GRUEN),
         name(mi(V[0], V[1])[0], mi(V[0], V[1])[1] + 17, 'a', index='1'), name(mi(V[6], V[7])[0], mi(V[6], V[7])[1] - 7, 'a', index='2'), name(mi(V[1], V[5])[0] + 11, mi(V[1], V[5])[1] - 3, 's', LILA)]
    A = Ansicht((252, 160), 15.5, neigung=16)
    R1, r, hk = 4.6, 2.2, 6
    t += [mantel(A, 0, R1, hk, r), strecke(*A.e(0, 0), *A.e(0, hk), GRUEN, 1.8, '5 4'), strecke(*A.e(0, 0), *A.e(R1, 0), ORANGE, 1.8, '5 4'), strecke(*A.e(0, hk), *A.e(r, hk), ORANGE, 1.8),
          name(A.e(0, 0)[0] - 10, A.e(0, hk / 2)[1] + 5, 'h', GRUEN), name(A.e(R1 / 2, 0)[0], A.e(0, 0)[1] - 4, 'R', ORANGE), name(A.e(r / 2, hk)[0], A.e(0, hk)[1] - 13, 'r', ORANGE),
          name(A.e((R1 + r) / 2, hk / 2)[0] + 14, A.e(0, hk / 2)[1], 'm', LILA)]
    return figur('Links ein Pyramidenstumpf mit den Grundkanten a_1 unten und a_2 oben, der Seitenkante s und der Höhe h. Rechts ein Kegelstumpf mit den Radien R unten und r oben, der Mantellinie m und der Höhe h.', 340, 206, *t)


def b_kugelteil():
    A = Ansicht((112, 122), 1, neigung=14)
    r, z = 96, 66
    rs = math.sqrt(r * r - z * z)
    M, Z, P, O = A.e(0, 0), A.e(0, z), A.e(rs, z), A.e(0, r)
    t = [kreis(112, 122, r, BLAU, 2), kugelkreis(A, 0, r, 0, BLAU, 1.2), kappe(A, z, rs, r - z, ORANGE, 2, 0.2),
         strecke(*M, *Z, GRAU, 1.4, '5 4'), strecke(*M, *P, BLAU, 2), strecke(*Z, *P, ORANGE, 1.8), strecke(*Z, *O, GRUEN, 2.2), rechterwinkel(*Z, (1, 0), (0, 1), 8),
         kreis(*M, 3, SCHWARZ, 1, SCHWARZ), name(M[0] - 13, M[1] + 5, 'M'), name(M[0] + 54, M[1] - 28, 'r', BLAU), name((Z[0] + P[0]) / 2 + 4, Z[1] - 8, 'r', ORANGE, index='s'), name(Z[0] - 10, (Z[1] + O[1]) / 2 + 3, 'h', GRUEN)]
    return figur('Kugel mit Mittelpunkt M und Radius r. Eine horizontale Ebene schneidet oben ein Kugelsegment ab, seine Höhe ist h, der Schnittkreis hat den Radius r_s.', 224, 230, *t)


def b_wuerfelkuppel():
    """Würfel mit aufgesetzter Halbkugel: Die Kuppel verdeckt ein Stück der hinteren Deckkanten, dieses Stück ist strichliert."""
    A = Ansicht((78, 140), 11.6, 28, 20)
    x, y, O, H = A.p(3, -3, 0), A.p(3, 3, 0), A.e(0, 6), A.p(-3, -3, 6)
    frei = lambda q: min(sum((p + s * b - m) ** 2 for p, b, m in zip(q, A.blick, (0, 0, 6))) for s in (i / 20 for i in range(161))) >= 9 - 1e-6
    kanten = ''
    for a, b in (((-3, -3, 6), (-3, 3, 6)), ((-3, -3, 6), (3, -3, 6))):
        P = [tuple(p + (q - p) * i / 200 for p, q in zip(a, b)) for i in range(201)]
        zu = [i for i, q in enumerate(P) if not frei(q)]
        if zu:
            kanten += A.kanten((P[zu[0]], P[zu[-1]]), verdeckt=True)
    k = A.m * 3
    deckweiss = f'<path d="M{O[0] - k:.1f} {O[1]:.1f}A{k:.1f} {k:.1f} 0 0 1 {O[0] + k:.1f} {O[1]:.1f}A{k:.1f} {k * A.q:.1f} 0 0 1 {O[0] - k:.1f} {O[1]:.1f}Z" fill="#fff"/>'
    return figur('Würfel mit der Kante 6 cm, darauf eine Halbkugel mit Radius 3 cm.', 160, 182, koerper(A, *quaderkoerper(6, 6, 6)), deckweiss, kanten, strecke(*H, H[0], O[1] + k * A.q * math.sqrt(1 - ((H[0] - O[0]) / k) ** 2), BLAU, 1.4, '5 4'),
                 halbkugel(A, 6, 3, rand='vorn', farbe=ORANGE, fuellung=0.16), strecke(*O, *A.e(3, 6), ORANGE, 1.6), schrift((x[0] + y[0]) / 2 - 6, (x[1] + y[1]) / 2 + 17, '6 cm'),
                 strecke(A.e(1.9, 0)[0], O[1] - 2, 121, O[1] - 27, GRAU, 1), schrift(123, O[1] - 29, '3 cm', ORANGE, anker='start'))


def b_zusammen():
    A = Ansicht((58, 128), 8.4, neigung=15)
    M, S = A.e(0, 0), A.e(0, 12)
    a = figur('Unten eine Halbkugel mit Radius 5 cm, darauf ein Kegel mit demselben Radius und der Höhe 12 cm.', 160, 182, halbkugel(A, 0, 5, False, rand=''), mantel(A, 0, 5, 12, 0),
              strecke(*M, *S, GRAU, 1.3, '5 4'), strecke(*M, *A.e(5, 0), ORANGE, 1.8), mass(*A.e(6.2, 0), *A.e(6.2, 12), '12 cm', 5, 5, anker='start'), schrift(M[0], M[1] + 28, '5 cm', ORANGE))
    A = Ansicht((80, 158), 11.8, neigung=15)
    b = figur('Zylinder mit Radius 3 cm und Höhe 10 cm. Von oben ist ein 4 cm tiefer Kegel ausgebohrt, der oben so breit ist wie der Zylinder.', 160, 182, mantel(A, 0, 3, 10, 3),
              mantel(A, 6, 0, 10, 3, ORANGE, 1.6, 0.16, unten=False, oben='', art='5 4'), strecke(*A.e(0, 10), *A.e(3, 10), ORANGE, 1.8), schrift(A.e(1.4, 0)[0], A.e(0, 10)[1] - 14, '3 cm', ORANGE),
              mass(*A.e(3.6, 0), *A.e(3.6, 10), '10 cm', 3, 5, anker='start'), mass(*A.e(-3.7, 6), *A.e(-3.7, 10), '4 cm', -4, 5, anker='end'))
    return tafel([('Körper A', a), ('Körper B', b), ('Körper C', b_wuerfelkuppel())], 3, 140)


TRAPEZ_A, TRAPEZ_B, DREIECK_C = [(0, 0), (11, 0), (5, 8), (0, 8)], [(0, 0), (8, 0), (8, 5), (0, 11)], [(0, 0), (6, 4), (0, 13)]


def b_drehen():
    f = lambda u, v, m, pts: [(u + m * x, v - m * z) for x, z in pts]
    u, v, m = 34, 130, 9.6
    P = f(u, v, m, TRAPEZ_A)
    a = figur('Trapez mit zwei rechten Winkeln links. Unten 11 cm, oben 5 cm, linke Seite 8 cm. Die Drehachse läuft durch die linke Seite.', 160, 158, flach(P), achse(u, 12, u, 150), schrift(u + 5.5 * m, v + 17, '11 cm'),
              schrift(u + 2.6 * m, v - 8 * m - 7, '5 cm'), schrift(u + 8, v - 4 * m + 4, '8 cm', anker='start'), rechterwinkel(*P[0], (1, 0), (0, -1), 8), rechterwinkel(*P[3], (1, 0), (0, 1), 8))
    m = 10
    P = f(u, v, m, TRAPEZ_B)
    b = figur('Trapez mit zwei rechten Winkeln unten. Linke Seite 11 cm, rechte Seite 5 cm, unten 8 cm. Die Drehachse läuft durch die linke Seite.', 160, 158, flach(P), achse(u, 4, u, 150), schrift(u + 4 * m, v + 17, '8 cm'),
              schrift(u + 8 * m + 6, v - 2.5 * m + 5, '5 cm', anker='start'), schrift(u + 8, v - 4.5 * m, '11 cm', anker='start'), rechterwinkel(*P[0], (1, 0), (0, -1), 8), rechterwinkel(*P[1], (-1, 0), (0, -1), 8))
    m = 10
    u, v = 60, 144
    P = f(u, v, m, DREIECK_C)
    c = figur('Rechtwinkliges Dreieck. Die Drehachse läuft durch die Hypotenuse links. Die Höhe auf die Hypotenuse misst 6 cm, sie teilt unten ein Stück von 4 cm ab.', 160, 158, flach(P), achse(u, 4, u, 156), rechterwinkel(*P[1], (-6, 4), (-6, -9), 8), strecke(u, v - 4 * m, *P[1], GRUEN, 1.6, '5 4'),
              rechterwinkel(u, v - 4 * m, (1, 0), (0, -1), 7), schrift(u + 3 * m, v - 4 * m - 5, '6 cm', GRUEN), mass(u - 14, v, u - 14, v - 4 * m, '4 cm', -5, 5, anker='end'))
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c)], 3, 140)


def b_gedreht(n):
    if n == 'a':
        A = Ansicht((120, 112), 9, neigung=15)
        P = [A.e(*p) for p in TRAPEZ_A]
        return figur('Kegelstumpf mit den Radien 11 cm und 5 cm und der Höhe 8 cm, die gedrehte Figur ist eingezeichnet.', 250, 148, mantel(A, 0, 11, 8, 5), flach(P, ORANGE, 0.18, 1.4), achse(120, 12, 120, 128),
                     schrift(P[1][0] - 58, P[1][1] - 6, '11 cm'), schrift(P[2][0] - 22, P[3][1] - 17, '5 cm'), schrift(114, 74, '8 cm', anker='end'), name((P[1][0] + P[2][0]) / 2 + 14, (P[1][1] + P[2][1]) / 2 - 2, 'm'))
    if n == 'b':
        A = Ansicht((110, 142), 9.6, neigung=15)
        P = [A.e(*p) for p in TRAPEZ_B]
        return figur('Zylinder mit Radius 8 cm und Höhe 5 cm, darauf ein Kegel mit der Höhe 6 cm.', 250, 178, mantel(A, 0, 8, 5, 8, oben=''), mantel(A, 5, 8, 11, 0), flach(P, ORANGE, 0.18, 1.4), achse(110, 14, 110, 164),
                     schrift(152, 137, '8 cm'), mass(204, P[1][1], 204, P[2][1], '5 cm', 7, 5, anker='start'), mass(204, P[2][1], 204, P[3][1], '6 cm', 7, 5, anker='start'))
    A = Ansicht((96, 166), 11.4, neigung=15)
    P = [A.e(*p) for p in DREIECK_C]
    F = A.e(0, 4)
    return figur('Doppelkegel: zwei Kegel mit dem gemeinsamen Radius 6 cm, die Spitzen liegen oben und unten. Der untere ist 4 cm hoch, der obere q.', 230, 182, mantel(A, 0, 0, 4, 6, oben=''), mantel(A, 4, 6, 13, 0), flach(P, ORANGE, 0.18, 1.4), achse(96, 6, 96, 178), strecke(*F, *P[1], GRUEN, 2),
                 schrift(F[0] + 32, F[1] - 5, '6 cm', GRUEN), mass(182, P[0][1], 182, F[1], '4 cm', 7, 5, anker='start'), mass(182, F[1], 182, P[2][1], 'q', 12, 5, kursiv=True))


def b_einbeschrieben():
    B, H = 170, 176
    A = Ansicht((85, 150), 9.3, neigung=15)
    a = figur('In einem Kegel mit Radius 5 cm und Höhe 15 cm steht ein Zylinder. Sein oberer Rand berührt den Kegelmantel.', B, H, mantel(A, 0, 5, 15, 0), mantel(A, 0, 3, 6, 3, ORANGE, 1.7, 0.16, oben='vorn'))
    A = Ansicht((85, 146), 5.1, neigung=15)
    b = figur('In einem Kegel mit Radius 15 cm und Höhe 20 cm steht eine Halbkugel mit ihrem Schnittkreis auf dem Boden. Sie berührt den Kegelmantel ringsum.', B, H, mantel(A, 0, 15, 20, 0), halbkugel(A, 0, 12, rand='vorn', farbe=ORANGE, dicke=1.7, fuellung=0.16))
    s = math.sqrt(6) / 3
    A = Ansicht((85, 134), 74, 24, 17)
    c = figur('In einer Halbkugel steht ein Würfel auf der Kreisfläche. Seine vier oberen Ecken berühren die Kugelfläche.', B, H, halbkugel(A, 0, 1, rand='vorn'), koerper(A, *quaderkoerper(s, s, s), farbe=ORANGE, dicke=1.7, fuellung=0.14))
    A = Ansicht((85, 90), 7.6, neigung=15)
    d = figur('In einer Kugel steckt ein Zylinder. Seine beiden Ränder liegen auf der Kugelfläche.', B, H, kugel(A, 0, 10, aequator=False), mantel(A, -6, 8, 6, 8, ORANGE, 1.7, 0.14, oben='voll'))
    return tafel([('Bild A', a), ('Bild B', b), ('Bild C', c), ('Bild D', d)], 4, 140)


def schnitt(n):
    """Schnittbilder zu den einbeschriebenen Körpern, alle durch die Achse."""
    if n == 'zylinder':
        m, x, y = 11, 128, 178
        P = lambda a, b: (x + m * a, y - m * b)
        return figur('Schnitt durch die Achse: gleichschenkliges Dreieck, darin ein Quadrat. Oben bleibt ein ähnliches kleines Dreieck.', 280, 202, flach([P(-5, 0), P(5, 0), P(0, 15)]), flach([P(-3, 0), P(3, 0), P(3, 6), P(-3, 6)], ORANGE, 0.16, 1.8),
                     achse(x, 6, x, y + 6), schrift(x + 2.5 * m, y + 17, '5 cm'), name(x + 1.5 * m, y - 6 * m + 16, 'x', ORANGE), mass(x + 7.2 * m, y, x + 7.2 * m, y - 15 * m, '15 cm', 7, 5, anker='start'), mass(x - 7 * m, y, x - 7 * m, y - 6 * m, '2x', -7, 5, kursiv=True, anker='end'))
    if n == 'kuppel':
        m, x, y = 7.4, 130, 164
        P = lambda a, b: (x + m * a, y - m * b)
        T = P(9.6, 7.2)
        return figur('Schnitt durch die Achse: gleichschenkliges Dreieck, darin ein Halbkreis. Der Radius steht senkrecht auf dem Schenkel.', 300, 188, flach([P(-15, 0), P(15, 0), P(0, 20)]), f'<path d="M{x - 12 * m:.1f} {y}A{12 * m:.1f} {12 * m:.1f} 0 0 1 {x + 12 * m:.1f} {y}Z" fill="{ORANGE}" fill-opacity="0.16" stroke="{ORANGE}" stroke-width="1.8"/>',
                     achse(x, 6, x, y + 6), strecke(x, y, *T, ORANGE, 2), rechterwinkel(*T, (x - T[0], y - T[1]), (x - T[0], y - 20 * m - T[1]), 8), kreis(*T, 2.5, SCHWARZ, 1, SCHWARZ), kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ), name(x + 4.8 * m - 7, y - 3.6 * m - 7, 'ρ', ORANGE), schrift(x + 7.5 * m, y + 17, '15 cm'), name(x - 7.5 * m - 11, y - 10 * m - 4, 'm'),
                     mass(x + 16.8 * m, y, x + 16.8 * m, y - 20 * m, '20 cm', 7, 5, anker='start'))
    if n == 'halbkugel':
        m, x, y = 104, 118, 122
        s = math.sqrt(6) / 3
        d = s / math.sqrt(2)
        P = (x + m * d, y - m * s)
        return figur('Schnitt durch zwei gegenüberliegende Würfelecken: Halbkreis, darin ein Rechteck. Der Radius führt zur oberen Ecke.', 236, 146, f'<path d="M{x - m} {y}A{m} {m} 0 0 1 {x + m} {y}Z" fill="{BLAU}" fill-opacity="0.09" stroke="{BLAU}" stroke-width="2"/>',
                     flach([(x - m * d, y), (x + m * d, y), P, (x - m * d, y - m * s)], ORANGE, 0.16, 1.8), strecke(x, y, *P, BLAU, 2), rechterwinkel(x + m * d, y, (-1, 0), (0, -1), 9), name(x + 20, y - 44, 'r', BLAU), name(P[0] + 10, y - 36, 's', ORANGE), kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ))
    m, x, y = 10.4, 112, 112
    return figur('Schnitt durch die Achse: Kreis mit Radius 10 cm, darin ein Rechteck der Höhe 12 cm. Der Radius führt vom Mittelpunkt zur Ecke.', 224, 224, f'<circle cx="{x}" cy="{y}" r="{10 * m}" fill="{BLAU}" fill-opacity="0.09" stroke="{BLAU}" stroke-width="2"/>',
                 flach([(x - 8 * m, y - 6 * m), (x + 8 * m, y - 6 * m), (x + 8 * m, y + 6 * m), (x - 8 * m, y + 6 * m)], ORANGE, 0.16, 1.8), strecke(x, y, x + 8 * m, y - 6 * m, BLAU, 2), strecke(x, y, x + 8 * m, y, GRUEN, 1.6, '5 4'), rechterwinkel(x + 8 * m, y, (-1, 0), (0, -1), 8),
                 kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ), schrift(x + 24, y - 34, '10 cm', BLAU), schrift(x + 8 * m - 5, y - 16, '6 cm', ORANGE, 13, 'end'), name(x + 32, y + 15, 'r', GRUEN))


SCHRAEG = dict(winkel=30, kurz=0.6)


def lochquader(R, a):
    """Würfel mit Kante a, durch die Flächenmitten gehen quadratische Durchbrüche der Breite a/3; gezeichnet ist, was man von aussen sieht."""
    d, e = a / 3, 2 * a / 3
    loch = lambda ecken: f'<path d="M{"L".join("{:.1f} {:.1f}".format(*R.p(*q)) for q in ecken)}Z" fill="#fff" stroke="{BLAU}" stroke-width="2" stroke-linejoin="round"/>' + R.flaeche(*ecken, farbe=ORANGE, deckkraft=0.2)
    return (koerper(R, *quaderkoerper(a, a, a, (a / 2, a / 2, 0)), verdeckt=False) + loch([(a, d, d), (a, e, d), (a, e, e), (a, d, e)])
            + loch([(e, a, d), (d, a, d), (d, a, e), (e, a, e)]) + loch([(e, d, a), (e, e, a), (d, e, a), (d, d, a)]) + lochkanten(R, a))


def lochkanten(R, a):
    """Innere Kanten des dreifach durchbohrten Würfels, soweit man sie durch die Öffnungen sieht: Sehstrahl gegen die 20 kleinen Würfel."""
    voll = {z for z in itertools.product(range(3), repeat=3) if sum(k == 1 for k in z) < 2}
    drin = lambda q: tuple(math.floor(k) for k in q) in voll
    blick, aus = (1, R.sx, R.sy), ''
    for achse_ in range(3):
        u, v = [k for k in range(3) if k != achse_]
        for n, i, j in itertools.product(range(3), range(4), range(4)):
            ecke = lambda s, du=0, dv=0: tuple({achse_: n + s, u: i + du, v: j + dv}[k] for k in range(3))
            um = [drin(ecke(0.5, du, dv)) for du, dv in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
            if sum(um) in (0, 4) or (sum(um) == 2 and um[0] != um[2]) or 3 in (i, j):
                continue                                         # keine Kante des Körpers, oder sie liegt schon auf einer sichtbaren Aussenfläche
            frei = lambda q: not any(drin([k + s * b + 1e-4 * b for k, b in zip(q, blick)]) for s in (m / 60 for m in range(1, 240)))
            da = [frei(ecke((m + 0.5) / 60)) for m in range(60)]
            if any(da):
                von, bis = da.index(True) / 60, (60 - da[::-1].index(True)) / 60
                aus += R.kanten(*[tuple(tuple(k * a / 3 for k in ecke(s)) for s in (von, bis))], farbe=BLAU, dicke=1.4)
    return aus


def b_rest():
    B, H = 172, 162
    a = 1
    R = Raum((54, 100), 92, **SCHRAEG)
    V, _ = quaderkoerper(a, a, a, (a / 2, a / 2, 0))
    i = V.index((a, a, a))
    ohne = [V.index(p) for p in V if p != (a, a, a)]
    alle = quaderkoerper(a, a, a)[1]
    F = [[j for j in f if j != i] for f in alle] + [[V.index((a, a, 0)), V.index((a, 0, a)), V.index((0, a, a))]]
    A = figur('Würfel, eine Ecke ist durch einen Schnitt durch die drei benachbarten Ecken weggeschnitten.', B, H, koerper(R, V, F), R.flaeche(*(V[j] for j in F[-1]), farbe=ORANGE, deckkraft=0.22),
              R.kanten((V[i], (a, a, 0)), (V[i], (a, 0, a)), (V[i], (0, a, a)), farbe=GRAU, verdeckt=True), name(R.p(a, 0.5, 0)[0], R.p(a, 0.5, 0)[1] + 17, 'a'))
    vl, vr, hr, hl, u = (a, 0, a), (a, a, a), (0, a, a), (0, 0, a), (a / 2, a / 2, 0)
    P = R.p
    k = (P(*vl)[1] - P(*hl)[1]) / (P(*u)[1] - P(*hl)[1])         # bis zur vorderen Kante sieht man durch die offene Deckfläche in die Vertiefung
    c = tuple(p + (q - p) * k for p, q in zip(hl, u))
    C = figur('Würfel, aus dem von oben eine Pyramide ausgehoben ist. Ihre Grundfläche ist die offene Deckfläche, ihre Spitze die Mitte des Bodens.', B, H, koerper(R, V, [[V.index(q) for q in f] for f in ((vl, vr, (a, a, 0), (a, 0, 0)), (vr, hr, (0, a, 0), (a, a, 0)), (hr, hl, (0, 0, 0), (0, a, 0)), (hl, vl, (a, 0, 0), (0, 0, 0)), ((a, 0, 0), (a, a, 0), (0, a, 0), (0, 0, 0)))]),
              R.kanten((vl, hl), (hl, hr), farbe=BLAU, dicke=2), R.flaeche(vl, hl, c, farbe=ORANGE, deckkraft=0.36), R.flaeche(hl, hr, vr, c, farbe=ORANGE, deckkraft=0.18), R.kanten((c, u), (vl, u), (vr, u), (hr, u), farbe=ORANGE, verdeckt=True), R.kanten((hl, c), farbe=ORANGE, dicke=1.8), R.kanten((vl, vr), (vr, hr), farbe=BLAU, dicke=2),
              kreis(*P(*u), 2.4, ORANGE, 1, ORANGE), name(P(a, 0.5, 0)[0], P(a, 0.5, 0)[1] + 17, 'a'))
    S = (0, a / 2, a)
    R = Raum((47, 104), 92, 45, 0.5)                             # anderer Winkel: Sonst fällt eine Pyramidenkante auf eine Würfelkante
    P = R.p
    D = figur('Würfel, darin eine Pyramide über dem Würfelboden. Ihre Spitze ist die Mitte der hinteren Kante der Deckfläche.', B, H, koerper(R, V, alle, farbe=GRAU, fuellung=0, dicke=1.2),
              koerper(R, *stumpfkoerper([(a, 0, 0), (a, a, 0), (0, a, 0), (0, 0, 0)], S), farbe=ORANGE, fuellung=0.14), kreis(*P(*S), 2.8, ORANGE, 1, ORANGE), name(P(a, 0.5, 0)[0], P(a, 0.5, 0)[1] + 17, 'a'))
    return tafel([('Körper A', A), ('Körper B', C), ('Körper C', D)], 3, 140)


def fluessigkeit(A, z0, r0, z1, r1, spiegel='voll'):
    """Wasser in einem Drehkörper zwischen den Höhen z0 und z1, dazu der Wasserspiegel."""
    W = '#2f7fc4'
    x, y = A.e(0, z1)
    return mantel(A, z0, r0, z1, r1, W, 0, 0.22, unten=False, oben='') + (ellipse(x, y, A.m * r1, A.m * A.q * r1, W, 1.4, W + '22') if spiegel else '')


def b_eintauchen():
    A = Ansicht((116, 146), 8.4, 24, 17)
    W = quaderkoerper(10, 10, 6)
    G = quaderkoerper(10, 10, 11)
    K = Ansicht((214, 146), 8.4, neigung=17)
    x, y, z = A.p(5, -5, 0), A.p(5, 5, 0), A.p(5, -5, 6)
    spiegel = [A.p(*p) for p in W[0][4:]]
    a = figur('Gefäss mit quadratischem Boden, Seite 10 cm. Das Wasser steht 6 cm hoch. Daneben ein Rundstab mit Radius 3 cm, länger als das Gefäss hoch ist.', 260, 182, koerper(A, *W, farbe='#2f7fc4', fuellung=0.18, dicke=0, verdeckt=False),
              vieleck(spiegel, '#2f7fc4', 1.4, '#2f7fc422'), koerper(A, *G, fuellung=0), mantel(K, 0, 3, 14, 3, ORANGE), strecke(*K.e(0, 14), *K.e(3, 14), ORANGE, 1.6), schrift(K.e(0, 14)[0], K.e(0, 14)[1] - 12, '3 cm', ORANGE),
              schrift((x[0] + y[0]) / 2 - 8, (x[1] + y[1]) / 2 + 18, '10 cm'), mass(x[0] - 12, x[1], z[0] - 12, z[1], '6 cm', -6, 5, anker='end'))
    A = Ansicht((110, 160), 8.6, neigung=15)
    b = figur('Zylindergefäss mit Radius 8 cm. Am Boden liegt eine Kugel mit Radius 6 cm, das Wasser reicht genau bis zu ihrem höchsten Punkt.', 220, 182, fluessigkeit(A, 0, 8, 12, 8), kugel(A, 6, 6, ORANGE), mantel(A, 0, 8, 15, 8, fuellung=0),
              strecke(*A.e(0, 15), *A.e(8, 15), BLAU, 1.6), schrift(A.e(4, 0)[0], A.e(0, 15)[1] - 20, '8 cm', BLAU), strecke(*A.e(0, 6), *A.e(6, 6), ORANGE, 1.6), kreis(*A.e(0, 6), 2, ORANGE, 1, ORANGE), schrift(A.e(3, 0)[0], A.e(0, 6)[1] - 16, '6 cm', ORANGE))
    return tafel([('Bild A', a), ('Bild B', b)], 2, 180)


def dreieck_kreis(n):
    """Achsenschnitte mit Inkreis oder Umkreis."""
    if n in ('kegel', 'pyramide'):
        g, h, r, m = (5, 12, 10 / 3, 13) if n == 'kegel' else (12, 9, 4, 9)
        x, y = 130, 12 * 13 + 14 if n == 'kegel' else 9 * 9 + 14
        l = math.hypot(g, h)
        B = (x + m * (g - g * g / l), y - m * h * g / l)          # Berührpunkt auf dem rechten Schenkel, Abstand g vom unteren Eckpunkt
        M = (x, y - m * r)
        return figur('Schnitt durch die Achse: gleichschenkliges Dreieck mit einbeschriebenem Kreis. Der Radius steht senkrecht auf dem Schenkel.', x + g * m + 62, y + 26, flach([(x - g * m, y), (x + g * m, y), (x, y - h * m)]),
                     kreis(*M, r * m, ORANGE, 2, ORANGE + '1f'), strecke(*M, *B, ORANGE, 1.8), strecke(*M, x, y, ORANGE, 1.8), strecke(*M, x, y - h * m, GRUEN, 1.6, '5 4'),
                     rechterwinkel(*B, (M[0] - B[0], M[1] - B[1]), (x - B[0], y - h * m - B[1]), 8), rechterwinkel(x, y, (1, 0), (0, -1), 8), kreis(*M, 2.5, SCHWARZ, 1, SCHWARZ),
                     name(M[0] - 9, M[1] + r * m / 2 + 4, 'ρ', ORANGE), name((M[0] + B[0]) / 2 + 2, (M[1] + B[1]) / 2 + 15, 'ρ', ORANGE), name(M[0] - 13, M[1] + 2, 'M'), schrift(x + g * m / 2, y + 17, f'{g} cm'),
                     schrift(x - g * m / 2 - 8, y - h * m / 2 - 4, f'{l:g} cm', anker='end'), mass(x + g * m + 14, y, x + g * m + 14, y - h * m, f'{h} cm', 6, 5, anker='start'))
    m, x, y = 7.4, 110, 110
    F, E, S = (x, y + 5 * m), (x + 12 * m, y + 5 * m), (x, y - 13 * m)
    return figur('Schnitt durch die Achse: gleichschenkliges Dreieck im Umkreis. Die Mitte M liegt auf der Höhe, der Radius führt zur Spitze und zum Grundkreis.', 260, 222, kreis(x, y, 13 * m, BLAU, 2), flach([(x - 12 * m, F[1]), E, S], ORANGE, 0.14, 1.8),
                 strecke(*F, x, y, GRUEN, 1.8), strecke(x, y, *S, BLAU, 1.8), strecke(x, y, *E, BLAU, 1.8), rechterwinkel(*F, (1, 0), (0, -1), 8), kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ), name(x - 13, y + 4, 'M'), name(x + 9, y - 42, 'R', BLAU), name(x + 52, y + 12, 'R', BLAU),
                 schrift(x - 6, y + 24, '18 − <tspan font-style="italic" font-weight="600" font-family="\'Source Serif 4\', Georgia, serif">R</tspan>', GRUEN, anker='end'), schrift(x + 44, F[1] + 16, '12 cm', ORANGE))


def b_walm(zerlegt=False):
    A = Ansicht((138, 70), 13.6, 24, 24)
    V = [(4, -7, 0), (4, 7, 0), (-4, 7, 0), (-4, -7, 0), (0, -3, 3), (0, 3, 3)]
    P = A.p
    mi = lambda p, q: tuple((x + y) / 2 for x, y in zip(P(*p), P(*q)))
    if not zerlegt:
        a, b, c = mi(V[0], V[1]), mi(V[1], V[2]), mi(V[4], V[5])
        return figur('Körper mit einem Rechteck 14 m mal 8 m als Grundfläche. Oben liegt eine 6 m lange Kante parallel zur langen Seite, 3 m über der Grundfläche. Zwei Seitenflächen sind Trapeze, zwei sind Dreiecke.', 285, 128,
                     koerper(A, V, [[0, 1, 2, 3], [0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]]), schrift(a[0] - 6, a[1] + 18, '14 m'), schrift(b[0] + 9, b[1] + 12, '8 m', anker='start'), schrift(c[0], c[1] - 8, '6 m'),
                     strecke(*P(0, 0, 0), *P(0, 0, 3), GRUEN, 1.6, '5 4'), kreis(*P(0, 0, 0), 2, GRUEN, 1, GRUEN), schrift(P(0, 0, 0)[0] + 7, P(0, 0, 0)[1] + 4, '3 m', GRUEN, anker='start'))
    keil = lambda y0, y1, g: koerper(A, [(4, y0, 0), (-4, y0, 0), (-4, y1, 0), (4, y1, 0), (0, g, 3)], [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], ORANGE, 0.14, 1.6)
    prisma = koerper(A, [(4, -3, 0), (-4, -3, 0), (0, -3, 3), (4, 3, 0), (-4, 3, 0), (0, 3, 3)], [[0, 1, 2], [3, 4, 5], [0, 3, 5, 2], [1, 4, 5, 2], [0, 1, 4, 3]], BLAU, 0.14, 1.6)
    u = lambda y, t, f: schrift(P(4, y, 0)[0] - 6, P(4, y, 0)[1] + 18, t, f)
    return figur('Der Körper ist durch zwei vertikale Schnitte zerlegt: in der Mitte ein liegendes Dreiecksprisma, aussen zwei halbe Pyramiden.', 285, 128, keil(-7, -3, -3), prisma, keil(3, 7, 3), u(-5, '4 m', ORANGE), u(0, '6 m', BLAU), u(5, '4 m', ORANGE))


def b_schnittpyramide():
    R = Raum((140, 176), 25, kurz=0.5)
    a, h, k = 5, 6.6, 0.6
    g = [(a / 2, -a / 2, 0), (a / 2, a / 2, 0), (-a / 2, a / 2, 0), (-a / 2, -a / 2, 0)]
    S = (0, 0, h)
    V = stumpfkoerper(g, S, k)[0][4:]
    y = lambda z: R.p(0, 0, z)[1]
    links = R.p(*g[0])[0]
    return figur('Pyramide, parallel zur Grundfläche geschnitten. x ist der Abstand von der Spitze bis zur Schnittfläche, h die ganze Höhe.', 250, 210, koerper(R, *stumpfkoerper(g, S)), R.flaeche(*V, farbe=ORANGE, deckkraft=0.28),
                 R.kanten((V[1], V[2]), (V[0], V[1]), farbe=ORANGE), R.kanten((V[2], V[3]), (V[3], V[0]), farbe=ORANGE, verdeckt=True), R.kanten(((0, 0, 0), S), farbe=GRAU, verdeckt=True), kreis(*R.p(0, 0, 0), 2, GRAU, 1, GRAU), kreis(*R.p(0, 0, h * (1 - k)), 2, GRAU, 1, GRAU),
                 mass(links - 30, y(h), links - 30, y(0), 'h', -11, 5, kursiv=True), mass(links - 2, y(h), links - 2, y(h * (1 - k)), 'x', -11, 5, kursiv=True),
                 strecke(links - 34, y(h), R.p(*S)[0] - 4, y(h), GITTER, 1), strecke(links + 3, y(h * (1 - k)), R.p(0, 0, 0)[0] - 4, y(h * (1 - k)), GITTER, 1), strecke(links - 26, y(0), R.p(0, 0, 0)[0] - 4, y(0), GITTER, 1))


def b_gefaess(kopf=False):
    A = Ansicht((66, 176 if not kopf else 160), 7.4, neigung=15)
    r, h = 7, 20
    if not kopf:
        k = 0.4 ** (1 / 3)
        return figur('Kegelförmiges Gefäss mit der Spitze nach unten, 20 cm hoch, teilweise mit Wasser gefüllt.', 200, 190, fluessigkeit(A, 0, 0, h * k, r * k), mantel(A, 0, 0, h, r, fuellung=0), schrift(66, A.e(0, h * k)[1] + 27, '300 ml', '#1f5f99', 12), mass(*A.e(8.8, 0), *A.e(8.8, h), '20 cm', 7, 5, anker='start'))
    k = 0.6 ** (1 / 3)
    return figur('Dasselbe Gefäss steht auf dem Kreis, die Spitze zeigt nach oben. Unten steht das Wasser, darüber liegt ein kegelförmiger leerer Raum.', 200, 182, fluessigkeit(A, 0, r, h * (1 - k), r * k), ell(*A.e(0, 0), A.m * r, A.m * A.q * r, -A.q * r / A.c / h, True, '#2f7fc4', 1), mantel(A, 0, r, h, 0, fuellung=0),
                 mass(*A.e(8.8, h * (1 - k)), *A.e(8.8, h), 'leer', 7, 5, anker='start'), mass(*A.e(8.8, 0), *A.e(8.8, h * (1 - k)), 'Wasser', 7, 5, anker='start'))


def b_trichterkugel(loesung=False):
    r, h = 2, 2 + 2 * math.sqrt(2)
    zm = h - r
    if loesung:
        m, x, y = 25, 135, 146
        P = lambda a, b: (x + m * a, y - m * b)
        S, M, T, H = P(0, 0), P(0, zm), P(zm / 2, zm / 2), 5.3
        return figur('Schnitt durch die Achse. Der Kreis berührt den rechten Schenkel in T. Spitze, T und Mittelpunkt M bilden ein rechtwinkliges Dreieck mit dem Winkel 45° an der Spitze.', 270, 168, flach([P(-h, h), P(h, h), S], '#2f7fc4', 0.16, 0), strecke(*P(-H, H), *S, BLAU, 2), strecke(*P(H, H), *S, BLAU, 2),
                     strecke(*P(-h, h), *P(h, h), '#2f7fc4', 1.4), kreis(*M, r * m, ORANGE, 2, ORANGE + '26'), vieleck([S, T, M], GRUEN, 1.8, GRUEN + '22'), rechterwinkel(*T, (M[0] - T[0], M[1] - T[1]), (S[0] - T[0], S[1] - T[1]), 8), kreis(*M, 2.5, SCHWARZ, 1, SCHWARZ), kreis(*T, 2.5, SCHWARZ, 1, SCHWARZ),
                     name(M[0] - 12, M[1] + 5, 'M'), name(T[0] + 12, T[1] + 10, 'T'), schrift((M[0] + T[0]) / 2 + 8, (M[1] + T[1]) / 2 - 5, '2 cm', ORANGE, anker='start'), bogen(*S, 22, 45, 90, SCHWARZ, 1.3), schrift(x + 26, y - 5, '45°', anker='start'))
    A = Ansicht((130, 146), 19, neigung=15)
    H = 5.9
    return figur('Trichter mit der Spitze nach unten und dem Öffnungswinkel 90°. Die Kugel berührt den Trichter ringsum, das Wasser reicht genau bis zu ihrem höchsten Punkt.', 262, 172, fluessigkeit(A, 0, 0, h, h), kugel(A, zm, r, ORANGE, fuellung=0.2), mantel(A, 0, 0, H, H, fuellung=0),
                 strecke(*A.e(0, zm), *A.e(r, zm), ORANGE, 1.6), kreis(*A.e(0, zm), 2, ORANGE, 1, ORANGE), schrift(A.e(r / 2, 0)[0], A.e(0, zm)[1] - 13, '2 cm', ORANGE), bogen(130, 146, 12, 46, 134, SCHWARZ, 1.3), schrift(130, 164, '90°'))


def b_faden():
    B, H = 200, 186
    A = Ansicht((90, 150), 11.2, neigung=16)
    r, m = 3, 12
    hk = math.sqrt(m * m - r * r)
    W = []
    for k in range(0, 91):
        s = m * math.cos(math.radians(45)) / math.cos(math.radians(k - 45))       # Abstand von der Spitze auf der geraden Strecke in der Abwicklung
        t = math.radians(4 * k)
        W.append((s / m * r * math.cos(t), s / m * r * math.sin(t), hk * (1 - s / m)))
    return figur('Kegel mit Radius 3 cm und Mantellinie 12 cm. Ein Faden läuft vom Punkt A am Grundkreis einmal um den Kegel herum zurück zu A.', B, H, mantel(A, 0, r, hk, 0), pfad3(A, W, r / hk), A.punkt(W[0], 'A', 0, 17, ORANGE),
              strecke(*A.e(0, 0), *A.e(r, 0), GRAU, 1.3, '5 4'), schrift(A.e(r, 0)[0] + 7, A.e(0, 0)[1] + 6, '3 cm', SCHWARZ, 12, 'start'), schrift(A.e(1.5, 0)[0] + 10, A.e(0, hk / 2)[1] - 8, '12 cm', SCHWARZ, 12, 'start'))


def pfad3(A, punkte, steigung=0.0, farbe=ORANGE):
    """Weg auf einem Zylinder (steigung 0) oder Kegel (steigung r/h) mit der z-Achse als Achse: auf der Rückseite strichliert."""
    def vorn(p):
        l = math.hypot(p[0], p[1]) or 1
        return sum(a * b for a, b in zip((p[0] / l, p[1] / l, steigung), A.blick)) > 0
    t, lauf = '', [punkte[0]]
    for p, q in zip(punkte, punkte[1:]):
        lauf.append(q)
        if q is punkte[-1] or vorn(q) != vorn(p):
            d = 'L'.join('{:.1f} {:.1f}'.format(*A.p(*e)) for e in lauf)
            t += f'<path d="M{d}" {_strich(farbe, 2.2 if vorn(lauf[len(lauf) // 2]) else 1.3, "" if vorn(lauf[len(lauf) // 2]) else "4 3")} stroke-linejoin="round"/>'
            lauf = [q]
    return t


def b_abwicklung(lot=False):
    m, x, y = 11, 120, 14
    k = m * 12
    a, b = (x - k / math.sqrt(2), y + k / math.sqrt(2)), (x + k / math.sqrt(2), y + k / math.sqrt(2))
    return figur('Abgewickelter Kegelmantel: Kreissektor mit Radius 12 cm und Zentriwinkel 90°. Die Sehne verbindet die beiden Enden des Bogens.', 240, 164, sektor(x, y, k, 270, 90), strecke(*a, *b, ORANGE, 2.2), *([strecke(x, y, x, a[1], GRUEN, 2), rechterwinkel(x, a[1], (1, 0), (0, -1), 8), name(x + 12, y + 62, 'd', GRUEN)] if lot else [rechterwinkel(x, y, (-1, 1), (1, 1), 11)]), schrift(x - 56, y + 40, '12 cm', anker='end'), schrift(x + 56, y + 40, '12 cm', anker='start'),
                 name(a[0] - 11, a[1] + 6, 'A', ORANGE), name(b[0] + 11, b[1] + 6, 'A', ORANGE))


def b_kugelschnitte():
    B, H = 172, 172
    A = Ansicht((84, 84), 3, neigung=13)
    r1, r2 = 24, 20
    x, y = A.e(0, 0)
    s1, s2 = -7 * A.q / A.c / r1, -15 * A.q / A.c / r2
    p1, p2 = A.e(0, 7), A.e(0, 15)
    k = lambda p, r, s: (A.m * r * math.sqrt(1 - s * s), p[1] + s * A.m * A.q * r)
    (a, b), (c, d) = k(p1, r1, s1), k(p2, r2, s2)
    zone = f'M{x - a:.1f} {b:.1f}A{A.m * r1:.1f} {A.m * A.q * r1:.1f} 0 1 0 {x + a:.1f} {b:.1f}A75 75 0 0 0 {x + c:.1f} {d:.1f}A{A.m * r2:.1f} {A.m * A.q * r2:.1f} 0 0 0 {x - c:.1f} {d:.1f}A75 75 0 0 0 {x - a:.1f} {b:.1f}Z'
    a_ = figur('Kugel mit Mittelpunkt M. Zwei parallele Ebenen oberhalb von M schneiden eine Scheibe heraus, sie ist farbig.', B, H, kreis(x, y, 75, GRAU, 1.4), kugelkreis(A, 0, 25, 0, GRAU, 1.1), f'<path d="{zone}" fill="{ORANGE}" fill-opacity="0.2"/>', kugelkreis(A, 0, 25, 7, ORANGE, 2), ellipse(*p2, A.m * r2, A.m * A.q * r2, ORANGE, 2),
               f'<path d="M{x + a:.1f} {b:.1f}A75 75 0 0 0 {x + c:.1f} {d:.1f}M{x - a:.1f} {b:.1f}A75 75 0 0 1 {x - c:.1f} {d:.1f}" {_strich(ORANGE, 2, "")}/>', kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ), name(x - 13, y + 13, 'M'))
    m, x, y, w = 3.35, 86, 78, math.radians(11)                   # Achse der beiden Kugeln um w aus der Bildebene gedreht: der Schnittkreis wird eine schmale Ellipse
    r, d = 15 * m, 9 * m * math.cos(w)
    o = math.sqrt(r * r - d * d)
    e = 12 * m * math.sin(w)
    b_ = figur('Zwei gleich grosse Kugeln durchdringen sich, der ganze Körper ist farbig. Radius 15 cm, die Mittelpunkte sind 18 cm voneinander entfernt.', B, H, f'<path d="M{x} {y - o:.1f}A{r:.1f} {r:.1f} 0 1 0 {x} {y + o:.1f}A{r:.1f} {r:.1f} 0 1 0 {x} {y - o:.1f}Z" fill="{ORANGE}" fill-opacity="0.2" stroke="{ORANGE}" stroke-width="2" stroke-linejoin="round"/>',
               f'<path d="M{x} {y - o:.1f}A{e:.1f} {o:.1f} 0 0 1 {x} {y + o:.1f}" {_strich(ORANGE, 1.8, "")}/><path d="M{x} {y - o:.1f}A{e:.1f} {o:.1f} 0 0 0 {x} {y + o:.1f}" {_strich(ORANGE, 1.3, "5 4")}/>', kreis(x - d, y, 2.5, SCHWARZ, 1, SCHWARZ), kreis(x + d, y, 2.5, SCHWARZ, 1, SCHWARZ),
               strecke(x - d, y, x - d - r * 0.71, y - r * 0.71, BLAU, 1.6), schrift(x - d - 5, y - 23, '15 cm', BLAU, 12, 'start'), strecke(x - d, y + 4, x - d, 146, GRAU, 1, '2 3'), strecke(x + d, y + 4, x + d, 146, GRAU, 1, '2 3'), mass(x - d, 146, x + d, 146, '18 cm', 0, 17))
    m, x, y = 8.6, 86, 80
    q, u = m * 17, m * 8
    c_ = figur('Schnitt durch eine Linse: zwei gleiche flache Kreisbögen, die sich in zwei Punkten treffen. Der Durchmesser ist 16 cm.', B, H, f'<path d="M{x - u:.1f} {y}A{q:.1f} {q:.1f} 0 0 1 {x + u:.1f} {y}A{q:.1f} {q:.1f} 0 0 1 {x - u:.1f} {y}Z" fill="{ORANGE}" fill-opacity="0.2" stroke="{ORANGE}" stroke-width="2" stroke-linejoin="round"/>', achse(x, 44, x, 116),
               mass(x - u, 134, x + u, 134, '16 cm', 0, 17))
    return tafel([('Bild A', a_), ('Bild B', b_), ('Bild C', c_)], 3, 160)


def b_loecher():
    B, H = 200, 184
    R = Raum((62, 112), 104, **SCHRAEG)
    f = lambda alt, inhalt: figur(alt, B, H, inhalt, name(R.p(1, 0.5, 0)[0], R.p(1, 0.5, 0)[1] + 17, 'a'))
    a = f('Würfel, durch die Mitte jeder Fläche führt ein quadratischer Durchbruch bis zur Gegenfläche. Jedes Loch ist ein Drittel der Kante breit.', lochquader(R, 1))
    W = quaderkoerper(1, 1, 1, (0.5, 0.5, 0))
    O = [(1, .5, .5), (0, .5, .5), (.5, 1, .5), (.5, 0, .5), (.5, .5, 1), (.5, .5, 0)]
    o = f('Würfel, darin ein Körper aus acht Dreiecken. Seine sechs Ecken sind die Mittelpunkte der Würfelflächen.', koerper(R, *W, farbe=GRAU, fuellung=0, dicke=1.2) + koerper(R, O, [[i, j, k] for i in (0, 1) for j in (2, 3) for k in (4, 5)], farbe=ORANGE, fuellung=0.16)
          + ''.join(kreis(*R.p(*p), 2.2, ORANGE, 1, ORANGE) for p in O))
    return tafel([('Körper A', a), ('Körper B', o)], 2, 160)


def b_stumpfkugel(schnitt_=False):
    if not schnitt_:
        A = Ansicht((120, 150), 10, neigung=15)
        return figur('In einem Kegelstumpf mit den Radien 9 cm unten und 4 cm oben liegt eine Kugel. Sie berührt den Boden, den Deckel und ringsum den Mantel.', 250, 182, mantel(A, 0, 9, 12, 4), kugel(A, 6, 6, ORANGE, 1.8, 0.16), strecke(*A.e(0, 0), *A.e(9, 0), BLAU, 1.6), strecke(*A.e(0, 12), *A.e(4, 12), BLAU, 1.6),
                     schrift(A.e(6.8, 0)[0], A.e(0, 0)[1] - 5, '9 cm', BLAU), schrift(A.e(2.2, 0)[0], A.e(0, 12)[1] - 14, '4 cm', BLAU))
    m, x, y = 11, 125, 156
    P = lambda a, b: (x + m * a, y - m * b)
    t = (9 - 9 * 5 / 13, 9 * 12 / 13)
    return figur('Schnitt durch die Achse: gleichschenkliges Trapez mit einbeschriebenem Kreis. Die Berührpunkte teilen den Schenkel in 9 cm und 4 cm.', 260, 184, flach([P(-9, 0), P(9, 0), P(4, 12), P(-4, 12)]), kreis(*P(0, 6), 6 * m, ORANGE, 2, ORANGE + '1f'), strecke(*P(0, 6), *P(*t), ORANGE, 1.6), strecke(*P(4, 0), *P(4, 12), GRUEN, 1.6, '5 4'), rechterwinkel(*P(4, 0), (1, 0), (0, -1), 8), kreis(*P(0, 6), 2.5, SCHWARZ, 1, SCHWARZ), kreis(*P(*t), 3, ORANGE, 1, ORANGE), schrift(P(6.6, 0)[0], y + 17, '5 cm', GRUEN), schrift(P(2, 0)[0], y + 17, '4 cm'), schrift(P(2, 12)[0], P(0, 12)[1] - 7, '4 cm'),
                 schrift((P(9, 0)[0] + P(*t)[0]) / 2 + 8, (P(9, 0)[1] + P(*t)[1]) / 2, '9 cm', anker='start'), schrift((P(4, 12)[0] + P(*t)[0]) / 2 + 8, (P(4, 12)[1] + P(*t)[1]) / 2, '4 cm', anker='start'), name(P(4, 3)[0] - 14, P(4, 2.4)[1], '2ρ', GRUEN))


def b_dreischichten():
    A = Ansicht((100, 176), 17, neigung=15)
    r, h = 4.4, 9
    t = [mantel(A, 3 * i, r * (1 - i / 3), 3 * i + 3, r * (1 - (i + 1) / 3), f, 2, 0.2, oben='') for i, f in ((0, BLAU), (1, GRUEN), (2, ORANGE))]
    return figur('Kegel, durch zwei Schnitte parallel zur Grundfläche in drei gleich hohe Teile zerlegt.', 240, 206, *t, *(mass(*A.e(5.2, 3 * i), *A.e(5.2, 3 * i + 3)) for i in range(3)), *(schrift(A.e(5.2, 0)[0] + 8, A.e(0, 3 * i + 1.5)[1] + 5, n, f, anker='start') for i, n, f in ((0, 'Teil 3', BLAU), (1, 'Teil 2', GRUEN), (2, 'Teil 1', ORANGE))))


def b_zweikugeln():
    m, x, y = 34, 120, 196
    r = 3 / math.sqrt(3)
    H = 3 * math.sqrt(3)
    P = lambda a, b: (x + m * a, y - m * b)
    M, N = P(0, r), P(0, 2 * r + r / 3)
    # Berührpunkte auf dem rechten Schenkel: Richtung senkrecht zum Schenkel, 30° über der Horizontalen
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    B, C = (M[0] + m * r * c, M[1] - m * r * s), (N[0] + m * r / 3 * c, N[1] - m * r / 3 * s)
    return figur('Schnitt durch die Achse eines Kegels: gleichseitiges Dreieck. Der grosse Kreis berührt alle drei Seiten, der kleine liegt darüber und berührt den grossen Kreis und beide Schenkel.', 240, 206, flach([P(-3, 0), P(3, 0), P(0, H)]),
                 kreis(*M, m * r, ORANGE, 2, ORANGE + '1f'), kreis(*N, m * r / 3, GRUEN, 2, GRUEN + '1f'), strecke(*M, *B, ORANGE, 1.6), strecke(*N, *C, GRUEN, 1.6), kreis(*M, 2.3, SCHWARZ, 1, SCHWARZ), kreis(*N, 2, SCHWARZ, 1, SCHWARZ), name((M[0] + B[0]) / 2 + 1, (M[1] + B[1]) / 2 - 7, 'R', ORANGE), name(C[0] + 10, C[1] + 2, 'r', GRUEN))


def b_mulde():
    R = Raum((112, 104), 62, winkel=35, kurz=0.55)
    o, u, t, h = 3.4, 2.0, 1.6, 1.2
    d = (o - u) / 2
    V = [(t, d, 0), (t, d + u, 0), (t, o, h), (t, 0, h), (0, d, 0), (0, d + u, 0), (0, o, h), (0, 0, h)]
    P = lambda i: R.p(*V[i])
    mitte = lambda i, j: tuple((p + q) / 2 for p, q in zip(P(i), P(j)))
    zeige = lambda *ij: R.kanten(*((V[i], V[j]) for i, j in ij), farbe=BLAU, dicke=2)
    innen = R.flaeche(V[4], V[5], V[6], V[7], farbe=BLAU, deckkraft=0.05) + R.flaeche(V[0], V[3], V[7], V[4], farbe=BLAU, deckkraft=0.16)
    k = (P(3)[1] - P(7)[1]) / (P(4)[1] - P(7)[1])                 # über der Vorderkante sieht man in die Mulde hinein: dort ist die hintere Kante voll
    auge = tuple(p + (q - p) * k for p, q in zip(V[7], V[4]))
    return figur('Oben offene Mulde. Vorn ein gleichschenkliges Trapez, oben 3.4 m und unten 2.0 m breit, 1.2 m hoch. Die Mulde ist 1.6 m lang.', 345, 160, innen, R.flaeche(V[1], V[2], V[6], V[5], farbe=BLAU, deckkraft=0.2), R.flaeche(*V[:4], farbe=BLAU, deckkraft=0.12),
                 R.kanten((V[4], V[5]), (V[4], auge), (V[0], V[4]), farbe=BLAU, verdeckt=True), R.kanten((V[7], auge), farbe=BLAU, dicke=2), zeige((0, 1), (1, 2), (2, 3), (3, 0), (1, 5), (5, 6), (6, 7), (2, 6), (3, 7)),
                 schrift(mitte(0, 1)[0], P(0)[1] + 17, '2.0 m'), schrift(mitte(6, 7)[0], P(7)[1] - 7, '3.4 m'), schrift(mitte(3, 7)[0] - 7, mitte(3, 7)[1] - 3, '1.6 m', anker='end'),
                 mass(P(3)[0] - 14, P(0)[1], P(3)[0] - 14, P(3)[1], '1.2 m', -6, 5, anker='end'), strecke(P(3)[0] - 10, P(0)[1], P(0)[0] - 4, P(0)[1], GRAU, 1, '2 3'))


def b_fundament():
    A = Ansicht((150, 86), 13, neigung=20)
    (x, yo), (_, yu), k = A.e(0, 2.4), A.e(0, 0), A.m * A.q
    lot = lambda a, y1, y2, f: strecke(a, y1, a, y2, f, 1, '2 3')
    o, u = yo - 3 * k - 12, yu + 9 * k + 14
    return figur('Drehkörper: unten eine flache Scheibe mit Radius 9 m, 0.8 m hoch, darauf ein Kegelstumpf mit dem oberen Radius 3 m und der Höhe 1.6 m.', 326, 164, mantel(A, 0, 9, 0.8, 9, oben=''), mantel(A, 0.8, 9, 2.4, 3, ORANGE, fuellung=0.16), kreis(x, yo, 2, ORANGE, 1, ORANGE),
                 lot(x, yo, o, GRAU), lot(x + 3 * A.m, yo, o, GRAU), mass(x, o, x + 3 * A.m, o, '3 m', 0, -7), lot(x, yo, u, GRAU), lot(x + 9 * A.m, yu, u, GRAU), mass(x, u, x + 9 * A.m, u, '9 m', 0, 17),
                 mass(*A.e(9.8, 0), *A.e(9.8, 0.8), '0.8 m', 7, 9, anker='start'), mass(*A.e(9.8, 0.8), *A.e(9.8, 2.4), '1.6 m', 7, 2, anker='start'))


def b_fermenter():
    A = Ansicht((150, 118), 8.6, neigung=9)
    W = '#7a6a3a'
    oben = A.e(0, 6 + 4.5 - 18.25)[1] - A.m * 18.25               # Scheitel der Kuppel: höchster Punkt des Umrisses
    return figur('Zylindrischer Behälter mit Radius 12 m und 6 m hoher Wand. Darüber wölbt sich eine Kugelkappe, 4.5 m hoch. Die Flüssigkeit steht 5 m hoch.', 326, 146, mantel(A, 0, 12, 5, 12, W, 0, 0.2, unten=False, oben=''), ellipse(*A.e(0, 5), A.m * 12, A.m * A.q * 12, W, 1.2, W + '22'),
                 mantel(A, 0, 12, 6, 12, fuellung=0.05, oben=''), kappe(A, 6, 12, 4.5, ORANGE, 2, 0.14), strecke(*A.e(0, 0), *A.e(12, 0), BLAU, 1.4, '5 4'), schrift(A.e(2.6, 0)[0], A.e(0, 0)[1] - 3, '12 m', BLAU), mass(*A.e(13.2, 0), *A.e(13.2, 6), '6 m', 6, 5, anker='start'), mass(*A.e(13.2, 6), A.e(13.2, 0)[0], oben, '4.5 m', 6, 5, anker='start'), strecke(156, oben, A.e(13.2, 0)[0] - 6, oben, GRAU, 1, '2 3'),
                 mass(*A.e(-13.2, 0), *A.e(-13.2, 5), '5 m', -6, 5, anker='end'))


def b_kerze():
    m, r, h = 5, 5, 30
    a, b = Ansicht((62, 168), m, neigung=14), Ansicht((196, 168), m, neigung=14)
    z = 14
    f = b.e(0, z)
    flamme = lambda x, y: f'<path d="M{x:.1f} {y:.1f}v-6" stroke="{SCHWARZ}" stroke-width="1.6"/><path d="M{x:.1f} {y - 4:.1f}c-6 -5 -3 -11 0 -17c3 6 6 12 0 17Z" fill="{ORANGE}" fill-opacity="0.75"/>'
    return figur('Links die ganze Kerze: ein Kegel, 30 cm hoch. Rechts ist die Spitze weggebrannt, übrig ist ein Kegelstumpf.', 280, 186, mantel(a, 0, r, h, 0), flamme(*a.e(0, h)), mass(*a.e(6.6, 0), *a.e(6.6, h), '30 cm', 6, 5, anker='start'),
                 strecke(*b.e(-r * (1 - z / h), z), *b.e(0, h), GRAU, 1.3, '5 4'), strecke(*b.e(r * (1 - z / h), z), *b.e(0, h), GRAU, 1.3, '5 4'), mantel(b, 0, r, z, r * (1 - z / h)), flamme(*f))


def b_becher():
    x, y, k = 82, 88, 74
    w = 250                                                      # nicht der grösste Becher: Mantellinie k, Radius k · w/360
    r2 = k * w / 360
    h2 = math.sqrt(k * k - r2 * r2)
    A = Ansicht((252, 134), 1, neigung=22)
    return figur('Links eine Kreisscheibe mit Radius 10 cm, unten ist ein Sektor weggeschnitten, übrig bleibt ein Sektor mit dem Zentriwinkel Alpha. Rechts der daraus gerollte Kegel, Spitze unten, mit dem Radius r und der Höhe h.', 330, 176, kreis(x, y, k, GRAU, 1.2, art='5 4'), sektor(x, y, k, 90, w, fuellung=0.12), bogen(x, y, 16, 90 - w / 2, 90 + w / 2, SCHWARZ, 1.3), name(x, y - 21, 'α'),
                 strecke(x, y, x + k * math.cos(math.radians(20)), y - k * math.sin(math.radians(20)), ORANGE, 1.6), schrift(x + 34, y - 22, '10 cm', ORANGE),
                 mantel(A, 0, 0, h2, r2), strecke(*A.e(0, 0), *A.e(0, h2), GRUEN, 1.6, '5 4'), strecke(*A.e(0, h2), *A.e(r2, h2), ORANGE, 1.6), name(A.e(27, 0)[0], A.e(0, h2)[1] - 4, 'r', ORANGE), name(A.e(0, 0)[0] - 9, A.e(0, h2 / 2)[1] + 8, 'h', GRUEN), schrift(A.e(34, 0)[0], A.e(0, h2 / 2)[1] + 12, '10 cm', anker='start'))


def b_sicht():
    """Schnitt mit den Tangenten von A aus, massstäblich: r = 10, Kappe 6 hoch, Abstand 25."""
    m, x, y = 6.6, 78, 88
    r, c = 10 * m, 4 * m
    s = math.sqrt(r * r - c * c)
    A, T, U, F = (x + 25 * m, y), (x + c, y - s), (x + c, y + s), (x + c, y)
    return figur('Schnitt durch die Kugel mit Mittelpunkt M. Von A aus berühren zwei Tangenten den Kreis, eine davon in T. Das Lot von T trifft die Achse im Abstand c von M.', 266, 164, kreis(x, y, r, BLAU, 2, BLAU + '17'), strecke(*A, *T, GRAU, 1.5), strecke(*A, *U, GRAU, 1.5),
                 f'<path d="M{T[0]:.1f} {T[1]:.1f}A{r} {r} 0 0 1 {U[0]:.1f} {U[1]:.1f}" {_strich(ORANGE, 4, "")}/>', strecke(x, y, *A, SCHWARZ, 1.2, '5 4'), strecke(x, y, *T, BLAU, 1.8), strecke(*T, *F, GRUEN, 1.6), rechterwinkel(*T, (x - T[0], y - T[1]), (A[0] - T[0], A[1] - T[1]), 9), rechterwinkel(*F, (-1, 0), (0, -1), 7),
                 kreis(x, y, 2.5, SCHWARZ, 1, SCHWARZ), kreis(*A, 3, SCHWARZ, 1, SCHWARZ), name(x - 12, y + 5, 'M'), name(A[0] + 12, A[1] + 5, 'A'), name(T[0] + 3, T[1] - 7, 'T'), schrift(x + 6, y - 34, '10 cm', BLAU, anker='end'), name(x + c / 2, y + 15, 'c'))


def b_dreizonen():
    A = Ansicht((108, 100), 1, neigung=13)
    r, z = 84, 46                                                # Lage der Ebenen frei gewählt, nicht die Lösung
    rs = math.sqrt(r * r - z * z)
    x, y = A.e(0, 0)
    yo, yu = A.e(0, z)[1], A.e(0, -z)[1]
    s = z * A.q / A.c / rs                                       # untere Ebene: Berührpunkte der Ellipse mit dem Umriss
    kx, ky = rs * math.sqrt(1 - s * s), yu + s * rs * A.q
    unten = f'M{x - kx:.1f} {ky:.1f}{ell(x, yu, rs, A.q * rs, s, True, m=False)}A{r} {r} 0 0 1 {x - kx:.1f} {ky:.1f}Z'
    return figur('Kugel mit Mittelpunkt M und Radius r. Zwei parallele Ebenen im Abstand d über und unter M schneiden die Kugel in zwei Kappen und eine Zone dazwischen.', 226, 200, kreis(x, y, r, BLAU, 2, BLAU + '14'), kappe(A, z, rs, r - z, ORANGE, 2, 0.22), f'<path d="{unten}" fill="{ORANGE}" fill-opacity="0.22"/>',
                 f'<path d="M{x + kx:.1f} {ky:.1f}A{r} {r} 0 0 1 {x - kx:.1f} {ky:.1f}" {_strich(ORANGE, 2, "")}/>', kugelkreis(A, 0, r, -z, ORANGE, 2), strecke(x, y, x, yo, GRUEN, 1.8), strecke(x, y, x, yu, GRUEN, 1.8), strecke(x, y, x + r, y, BLAU, 1.6), kreis(x, y, 3, SCHWARZ, 1, SCHWARZ), kreis(x, yo, 2, GRUEN, 1, GRUEN), kreis(x, yu, 2, GRUEN, 1, GRUEN),
                 name(x - 14, y + 5, 'M'), name(x + 10, (y + yo) / 2 + 8, 'd', GRUEN), name(x + 10, (y + yu) / 2 + 2, 'd', GRUEN), name(x + r / 2 + 10, y - 5, 'r', BLAU))


def b_ringstueck():
    """Abgewickelter Mantel des Kegelstumpfs mit den Radien 10 und 3 und der Mantellinie 25, massstäblich."""
    m, x, y, w = 4.4, 146, 14, 100.8
    a, i = m * 10 * 360 / w, m * 3 * 360 / w
    P = lambda k, g: (x + k * math.cos(math.radians(g)), y - k * math.sin(math.radians(g)))
    g1, g2 = 270 - w / 2, 270 + w / 2
    r_ = P((a + i) / 2, g2)
    return figur('Stück eines Kreisrings mit dem Zentriwinkel Alpha. Der äussere Bogen ist 2π mal 10 cm lang, der innere 2π mal 3 cm, der Unterschied der Radien ist 25 cm.', 292, 196, sektor(x, y, round(a, 1), 270, w, round(i, 1)), strecke(x, y, *P(i, g1), GRAU, 1.2, '4 3'), strecke(x, y, *P(i, g2), GRAU, 1.2, '4 3'), bogen(x, y, 17, g1, g2, SCHWARZ, 1.3), name(x, y + 32, 'α'),
                 schrift(r_[0] + 10, r_[1] - 6, '25 cm', anker='start'), schrift(x, y + i + 17, '2π · 3 cm', GRUEN), schrift(x, y + a + 17, '2π · 10 cm', ORANGE))


def b_huelle(schnitt_=False):
    r, h = 5, 16.5                                               # eine mögliche Schachtel, nicht die kleinste
    g = r * math.sqrt(h / (h - 2 * r))
    if not schnitt_:
        A = Ansicht((92, 158), 8.8, neigung=15)
        return figur('In einem Kegel liegt eine Kugel mit Radius 5 cm. Sie berührt den Boden und ringsum den Mantel. Die Höhe des Kegels ist h.', 210, 184, mantel(A, 0, g, h, 0), kugel(A, r, r, ORANGE, 1.8, 0.16), strecke(*A.e(0, r), *A.e(r, r), ORANGE, 1.6), kreis(*A.e(0, r), 2, ORANGE, 1, ORANGE), schrift(A.e(r / 2, 0)[0], A.e(0, r)[1] - 14, '5 cm', ORANGE),
                     mass(*A.e(g + 1.6, 0), *A.e(g + 1.6, h), 'h', 11, 5, kursiv=True))
    m, x, y = 9.4, 116, 168
    l = math.hypot(g, h)
    M, S, T = (x, y - m * r), (x, y - m * h), (x + m * r * h / l, y - m * r - m * r * g / l)
    return figur('Schnitt durch die Achse: gleichschenkliges Dreieck mit einbeschriebenem Kreis. Der Radius 5 cm steht senkrecht auf dem Schenkel, von der Mitte bis zur Spitze sind es h minus 5.', 240, 192, flach([(x - m * g, y), (x + m * g, y), S]), kreis(*M, m * r, ORANGE, 2, ORANGE + '1f'), vieleck([S, M, T], GRUEN, 1.4, GRUEN + '26'), strecke(*M, *T, ORANGE, 2),
                 rechterwinkel(*T, (M[0] - T[0], M[1] - T[1]), (S[0] - T[0], S[1] - T[1]), 8), strecke(*M, x, y, GRAU, 1.3, '5 4'), rechterwinkel(x, y, (1, 0), (0, -1), 7), kreis(*M, 2.5, SCHWARZ, 1, SCHWARZ), schrift((M[0] + T[0]) / 2 - 2, (M[1] + T[1]) / 2 + 17, '5 cm', ORANGE), name(x + m * g / 2 + 12, y + 16, 'R'),
                 schrift(x - 7, (M[1] + S[1]) / 2 + 36, '<tspan font-style="italic" font-weight="600" font-family="Source Serif 4, Georgia, serif">h</tspan> − 5', GRUEN, 12, 'end'), mass(x + m * g + 16, y, x + m * g + 16, S[1], 'h', 11, 5, kursiv=True))


# ── Aufgaben ───────────────────────────────────────────────────────────────────────────────────────
KOERPER = ['gerades Prisma', 'Pyramide', 'Pyramidenstumpf', 'Kreiszylinder', 'Kreiskegel', 'Kreiskegelstumpf', 'Kugel']

AUFGABEN = [
 # ══ 4.2-1 Körper beschreiben: Kern ════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='4.2-1', stufe='kern', titel='Steckbriefe', rechner=False, lernen='p4', auswahl=KOERPER,
  auftrag='Welcher Körper aus der Auswahl passt zur Beschreibung? Es passt immer genau einer.', teile=[
  t('Er hat genau eine ebene Fläche, und diese ist ein Kreis.', 'Kreiskegel', 'Grundfläche ist ein Kreis. Der Mantel ist gewölbt und läuft in einer Spitze zusammen, dort gibt es keine zweite ebene Fläche. Der Zylinder und der Kegelstumpf haben zwei Kreise, die Kugel hat keine ebene Fläche.', "'Kreiskegel'"),
  t('Jeder Schnitt parallel zur Grundfläche ist gleich gross wie die Grundfläche, und alle Seitenflächen sind Rechtecke.', 'gerades Prisma', 'Gleich grosse Querschnitte haben nur Prisma und Zylinder. Der Zylinder hat keine ebenen Seitenflächen. Rechtecke als Seitenflächen heisst: Die Kanten stehen senkrecht auf der Grundfläche, das Prisma ist gerade.', "'gerades Prisma'"),
  t('Er hat zwei parallele Vielecke mit gleicher Form, aber verschiedener Grösse. Seine Seitenflächen sind Trapeze.', 'Pyramidenstumpf', 'Von einer Pyramide ist die Spitze parallel zur Grundfläche abgeschnitten. Aus jedem Seitendreieck wird dadurch ein Trapez.', "'Pyramidenstumpf'"),
  t('Er entsteht, wenn sich ein Rechteck um eine seiner Seiten dreht.', 'Kreiszylinder', 'Die Seite gegenüber der Drehachse beschreibt den gewölbten Mantel, die beiden anderen Seiten beschreiben zwei gleich grosse Kreise.', "'Kreiszylinder'"),
  t('Ein Schnitt durch seine Achse ist ein gleichschenkliges Trapez.', 'Kreiskegelstumpf', 'Der Schnitt zeigt unten den Durchmesser des grossen Kreises, oben den des kleinen und seitlich zwei gleich lange Mantellinien.', "'Kreiskegelstumpf'"),
  t('Alle Punkte seiner Oberfläche sind von einem festen Punkt gleich weit entfernt.', 'Kugel', 'Der feste Punkt ist der Mittelpunkt, der Abstand ist der Radius. Die Kugel hat weder Ecken noch Kanten.', "'Kugel'"),
 ]),

 dict(id='k3', kompetenz='4.2-1', stufe='kern', titel='Ecken, Kanten, Flächen', rechner=False, lernen='p2', lang=True,
  auftrag='Wie viele Ecken, Kanten und Flächen hat der Körper? Gib sie in dieser Reihenfolge an.', teile=[
  t('Prisma mit einem Fünfeck als Grundfläche', r'\(10\) Ecken, \(15\) Kanten, \(7\) Flächen', r'Ecken: fünf unten, fünf oben, also \(2 \cdot 5 = 10\).<br>Kanten: fünf unten, fünf oben und fünf dazwischen, also \(3 \cdot 5 = 15\).<br>Flächen: fünf Seitenflächen, dazu Grundfläche und Deckfläche, also \(5 + 2 = 7\).', '(2*5, 3*5, 5 + 2)'),
  t('Pyramidenstumpf mit einem Sechseck als Grundfläche', r'\(12\) Ecken, \(18\) Kanten, \(8\) Flächen', r'Die Deckfläche ist wieder ein Sechseck, darum zählt man wie beim Prisma: \(2 \cdot 6 = 12\) Ecken, \(3 \cdot 6 = 18\) Kanten und \(6 + 2 = 8\) Flächen.', '(2*6, 3*6, 6 + 2)'),
  t('Würfel, von dem an einer einzigen Ecke ein kleines Stück eben abgeschnitten ist', r'\(10\) Ecken, \(15\) Kanten, \(7\) Flächen', r'Der Würfel hat \(8\) Ecken, \(12\) Kanten und \(6\) Flächen. Der Schnitt trifft drei Kanten.<br>Ecken: eine fällt weg, drei kommen dazu, also \(8 - 1 + 3 = 10\).<br>Kanten: Das neue Dreieck bringt drei dazu, die alten sind nur kürzer, also \(12 + 3 = 15\).<br>Flächen: Das Dreieck kommt dazu, also \(6 + 1 = 7\).', '(8 - 1 + 3, 12 + 3, 6 + 1)'),
 ]),

 # ══ 4.2-1 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.2-1', stufe='vertiefung', titel='Nur die Summe', rechner=False, lernen='p4', lang=True,
  auftrag='Jemand zählt bei einem Körper Ecken, Kanten und Flächen und addiert die drei Zahlen. Die Summe ist fünfzig.', teile=[
  t('Der Körper ist eine Pyramide. Wie viele Ecken hat die Grundfläche?', r'\(12\) Ecken', r'Die Grundfläche hat \(n\) Ecken. Die Pyramide hat \(n + 1\) Ecken, \(2n\) Kanten und \(n + 1\) Flächen.\[ (n + 1) + 2n + (n + 1) = 50 \]\[ 4n + 2 = 50 \]\[ n = 12 \]', '(50 - 2)/4', dict(n='12')),
  t('Der Körper ist ein Prisma. Wie viele Ecken hat die Grundfläche?', r'\(8\) Ecken', r'Das Prisma hat \(2n\) Ecken, \(3n\) Kanten und \(n + 2\) Flächen.\[ 2n + 3n + (n + 2) = 50 \]\[ 6n + 2 = 50 \]\[ n = 8 \]', '(50 - 2)/6', dict(n='8')),
 ]),

 # ══ 4.2-2 Berechnen: Kern ═════════════════════════════════════════════════════════════════════════
 dict(id='k4', kompetenz='4.2-2', stufe='kern', titel='Aussagen über Volumen und Flächen', rechner=False, lernen='p4',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t('Verschiebt man die Spitze einer Pyramide parallel zur Grundfläche, so bleibt das Volumen gleich.', 'Richtig', r'Die Grundfläche und die Höhe ändern sich nicht. In \(V = \frac{1}{3} G h\) kommt nichts anderes vor. Nach dem Satz von Cavalieri sind auch die Querschnitte auf jeder Höhe gleich gross.', 'gleich(1/3*G*h, G*h/3)', dict(V='G*h/3')),
  t('Ein schiefes und ein gerades Prisma mit gleicher Grundfläche und gleicher Höhe haben immer die gleiche Mantelfläche.', 'Falsch', 'Nur das Volumen ist gleich. Schiebt man die Deckfläche zur Seite, so stehen Seitenflächen schräg. Ihre Grundkante ändert sich nicht, aber der Weg von der Grundkante schräg hinauf zur Deckfläche ist länger als die Höhe. Der Mantel des schiefen Prismas ist darum grösser.', 'False'),
  t('Ein Kegel ist gleich hoch wie ein Zylinder, sein Radius ist aber doppelt so gross. Dann hat der Kegel mehr Volumen als der Zylinder.', 'Richtig', r'Der Zylinder hat \(\pi r^2 h\). Der doppelte Radius gibt die vierfache Grundfläche. Beim Kegel multipliziert man danach mit \(\frac{1}{3}\):\[ \frac{1}{3} \pi (2r)^2 h = \frac{4}{3} \pi r^2 h \]Das sind \(\frac{4}{3}\) des Zylinders, also mehr.', '1/3*pi*(2*r)**2*h > pi*r**2*h'),
  t('Eine massive Halbkugel hat halb so viel Oberfläche wie die ganze Kugel mit demselben Radius.', 'Falsch', r'Zur gewölbten Hälfte \(2\pi r^2\) kommt der Schnittkreis \(\pi r^2\) dazu:\[ 2\pi r^2 + \pi r^2 = 3\pi r^2 \]Die ganze Kugel hat \(4\pi r^2\). Die Halbkugel hat also drei Viertel davon.', 'gleich(3*pi*r**2, 4*pi*r**2/2)'),
 ]),

 dict(id='k5', kompetenz='4.2-2', stufe='kern', titel='Kanten und Raumdiagonale', rechner=False, lernen='p1', bild=b_quader(),
  auftrag='Das Bild zeigt die Bezeichnungen am Quader. Rechne exakt.', teile=[
  t(r'\(a = 2\,\text{cm}\), \(b = 6\,\text{cm}\), \(c = 9\,\text{cm}\). Wie lang ist die Raumdiagonale \(d\)?', r'\(d = 11\,\text{cm}\)', r'Zweimal Pythagoras, zuerst am Boden, dann aufrecht im Körper:\[ d = \sqrt{a^2 + b^2 + c^2} \]\[ d = \sqrt{4 + 36 + 81} = \sqrt{121} = 11 \]', 'sqrt(2**2 + 6**2 + 9**2)', dict(a='2', b='6', c='9')),
  t(r'\(a = 4\,\text{cm}\), \(b = 8\,\text{cm}\), und die Raumdiagonale ist \(2\,\text{cm}\) länger als die Kante \(c\). Wie gross ist das Volumen?', r'\(V = 608\,\text{cm}^3\)', r'Die Raumdiagonale ist \(d = c + 2\):\[ 4^2 + 8^2 + c^2 = (c + 2)^2 \]\[ 80 + c^2 = c^2 + 4c + 4 \]\[ 4c = 76 \]\[ c = 19 \]\[ V = 4 \cdot 8 \cdot 19 = 608 \]Probe:\[ \sqrt{16 + 64 + 361} = 21 \]', '4*8*nullstellen(lambda c: sqrt(80 + c*c) - c - 2, 0.1, 100)[0]', dict(a='4', b='8', c='19', d='21')),
 ]),

 dict(id='k6', kompetenz='4.2-2', stufe='kern', titel='Verschiedene Grundflächen', rechner=True, lernen='p2', lang=True, bild=b_grund(),
  auftrag='Die Figuren sind Grundflächen von Prismen. Berechne auf eine Dezimale, wo es nicht aufgeht. Figur A ist ein gleichschenkliges Trapez, Figur B ein regelmässiges Sechseck.', teile=[
  t(r'Gerades Prisma über Figur A, Höhe \(12\,\text{cm}\): Volumen und Oberfläche', r'\(V = 360\,\text{cm}^3\), \(O = 420\,\text{cm}^2\)', r'Zuerst die Höhe des Trapezes. Auf jeder Seite steht die lange Seite um \(\frac{14 - 6}{2} = 4\,\text{cm}\) vor:\[ h_T = \sqrt{5^2 - 4^2} = 3 \]\[ G = \frac{14 + 6}{2} \cdot 3 = 30 \]\[ V = G \cdot h = 30 \cdot 12 = 360 \]Umfang mal Höhe gibt den Mantel:\[ U = 14 + 5 + 6 + 5 = 30 \]\[ O = 2G + U \cdot h = 60 + 30 \cdot 12 = 420 \]', '((14 + 6)/2*sqrt(25 - 16)*12, 2*(14 + 6)/2*sqrt(25 - 16) + (14 + 6 + 5 + 5)*12)', dict(h_T='3', G='30', h='12', U='30')),
  t(r'Gerades Prisma über Figur B, Höhe \(10\,\text{cm}\): Volumen und Oberfläche', r'\(V \approx 415.7\,\text{cm}^3\), \(O \approx 323.1\,\text{cm}^2\)', r'Das Sechseck besteht aus sechs gleichseitigen Dreiecken mit der Seite \(4\,\text{cm}\):\[ G = 6 \cdot \frac{4^2}{4}\sqrt{3} = 24\sqrt{3} \approx 41.57 \]\[ V = 24\sqrt{3} \cdot 10 \approx 415.7 \][[24√(3)×10|415.6921938]]<br>\[ O = 2 \cdot 24\sqrt{3} + 6 \cdot 4 \cdot 10 \approx 323.1 \][[48√(3)+240|323.1384388]]', '(6*1/2*4*4*sind(60)*10, 2*6*1/2*4*4*sind(60) + 24*10)', dict(G='24*sqrt(3)')),
  t(r'Gerades Prisma über Figur C, Höhe \(7\,\text{cm}\): Volumen und Oberfläche', r'\(V \approx 177.6\,\text{cm}^3\), \(O \approx 242.6\,\text{cm}^2\)', r'Zwei Seiten und der Winkel dazwischen geben die Fläche:\[ G = \frac{1}{2} \cdot 6 \cdot 9 \cdot \sin(110^\circ) \approx 25.37 \]\[ V = G \cdot 7 \approx 177.6 \][[27×sin(110)×7|177.6019053]]<br>Für den Mantel fehlt die dritte Seite, dafür braucht es den Cosinussatz:\[ c = \sqrt{6^2 + 9^2 - 2 \cdot 6 \cdot 9 \cdot \cos(110^\circ)} \]\[ c \approx 12.407 \][[√(117-108×cos(110))|12.40718242]]<br>\[ O = 2G + (6 + 9 + c) \cdot 7 \approx 242.6 \]', '(1/2*6*9*sind(110)*7, 6*9*sind(110) + (15 + sqrt(36 + 81 - 108*cosd(110)))*7)', dict(G='27*sind(110)', c='sqrt(117 - 108*cosd(110))')),
 ]),

 dict(id='k7', kompetenz='4.2-2', stufe='kern', titel='Rund um den Zylinder', rechner=False, lernen='p3', lang=True,
  auftrag=r'Gib die Resultate exakt an, wo nötig mit \(\pi\).', teile=[
  t(r'Radius \(5\,\text{cm}\), Höhe \(12\,\text{cm}\): Volumen und Oberfläche', r'\(V = 300\pi\,\text{cm}^3\), \(O = 170\pi\,\text{cm}^2\)', r'\[ V = \pi r^2 h = \pi \cdot 5^2 \cdot 12 = 300\pi \]Oberfläche: zwei Kreise und der Mantel \(2\pi r h\).\[ O = 2\pi \cdot 5^2 + 2\pi \cdot 5 \cdot 12 \]\[ O = 50\pi + 120\pi = 170\pi \]', '(pi*25*12, 2*pi*25 + 2*pi*5*12)', dict(r='5', h='12')),
  t(r'Ein Rechteck ist \(8\pi\,\text{cm}\) lang und \(7\,\text{cm}\) breit. Man rollt es so auf, dass die lange Seite zum Kreis wird. Volumen des Zylinders', r'\(V = 112\pi\,\text{cm}^3\)', r'Die lange Seite ist der Umfang des Grundkreises:\[ 2\pi r = 8\pi \]\[ r = 4 \]Die breite Seite ist die Höhe:\[ V = \pi \cdot 4^2 \cdot 7 = 112\pi \]', 'pi*(8*pi/(2*pi))**2*7', dict(r='4', V='112*pi')),
  t(r'Oberfläche \(96\pi\,\text{cm}^2\), Radius \(4\,\text{cm}\): Höhe', r'\(h = 8\,\text{cm}\)', r'\[ O = 2\pi r^2 + 2\pi r h \]\[ 96\pi = 32\pi + 8\pi h \]Durch \(\pi\) teilen und auflösen:\[ 8h = 96 - 32 = 64 \]\[ h = 8 \]', '(96*pi - 2*pi*16)/(2*pi*4)', dict(r='4', O='96*pi')),
 ]),

 dict(id='k8', kompetenz='4.2-2', stufe='kern', titel='Drei Strecken in der Pyramide', rechner=False, lernen='p5', lang=True, bild=b_pyramide(),
  auftrag=r'Eine gerade Pyramide hat ein Quadrat als Grundfläche. Das Bild zeigt die Kante \(a\), die Körperhöhe \(h\), die Seitenhöhe \(h_s\) und die Seitenkante \(s\). Rechne exakt.', teile=[
  t(r'\(a = 10\,\text{cm}\), \(h = 12\,\text{cm}\): Seitenhöhe und Oberfläche', r'\(h_s = 13\,\text{cm}\), \(O = 360\,\text{cm}^2\)', r'Stützdreieck aus \(h\) und der halben Kante:\[ h_s = \sqrt{h^2 + \left(\frac{a}{2}\right)^2} = \sqrt{144 + 25} = 13 \]Vier Dreiecke mit der Grundlinie \(a\) und der Höhe \(h_s\):\[ M = 4 \cdot \frac{a \cdot h_s}{2} = 2 \cdot 10 \cdot 13 = 260 \]\[ O = a^2 + M = 100 + 260 = 360 \]', '(sqrt(12**2 + 5**2), 10**2 + 4*10*sqrt(12**2 + 5**2)/2)', dict(a='10', h='12', h_s='13', M='260')),
  t(r'\(a = 14\,\text{cm}\), \(h_s = 25\,\text{cm}\): Volumen', r'\(V = 1568\,\text{cm}^3\)', r'Zuerst die Körperhöhe aus demselben Stützdreieck:\[ h = \sqrt{h_s^2 - \left(\frac{a}{2}\right)^2} = \sqrt{625 - 49} = 24 \]\[ V = \frac{1}{3} a^2 h = \frac{1}{3} \cdot 196 \cdot 24 = 1568 \]', '1/3*14**2*sqrt(25**2 - 7**2)', dict(a='14', h='24', h_s='25')),
  t(r'\(a = 8\,\text{cm}\), \(s = 9\,\text{cm}\): Volumen', r'\(V = \frac{448}{3}\,\text{cm}^3\)', r'Die Seitenkante endet in der Ecke. Zum Stützdreieck gehört die halbe Diagonale des Quadrats:\[ \frac{a\sqrt{2}}{2} = 4\sqrt{2} \]\[ h = \sqrt{9^2 - \left(4\sqrt{2}\right)^2} = \sqrt{81 - 32} = 7 \]\[ V = \frac{1}{3} \cdot 64 \cdot 7 = \frac{448}{3} \]', '1/3*8**2*sqrt(9**2 - 2*4**2)', dict(a='8', h='7', s='9')),
 ]),

 dict(id='k9', kompetenz='4.2-2', stufe='kern', titel='Öffnungswinkel', rechner=True, lernen='p6', lang=True,
  auftrag='Berechne auf eine Dezimale. Der Öffnungswinkel eines Kegels liegt an der Spitze, zwischen zwei gegenüberliegenden Mantellinien.', teile=[
  t(r'Kegel mit Radius \(4\,\text{cm}\) und Mantellinie \(11\,\text{cm}\): Öffnungswinkel \(w\)', r'\(w \approx 42.6^\circ\)', r'Die Höhe halbiert den Öffnungswinkel. Im Stützdreieck ist die Mantellinie die Hypotenuse und der Radius die Gegenkathete:\[ \sin\left(\frac{w}{2}\right) = \frac{4}{11} \]\[ w = 2 \cdot \arcsin\left(\frac{4}{11}\right) \approx 42.6^\circ \][[2×sin⁻¹(4÷11)|42.64737253]]', '2*asind(4/11)', dict(w='2*asin(4/11)')),
  t(r'Kegel mit Öffnungswinkel \(70^\circ\) und Höhe \(10\,\text{cm}\): Volumen', r'\(V \approx 513.4\,\text{cm}^3\)', r'Im Stützdreieck liegt der halbe Öffnungswinkel an der Spitze:\[ r = 10 \cdot \tan(35^\circ) \approx 7.002 \]\[ V = \frac{1}{3}\pi r^2 \cdot 10 \approx 513.4 \][[π÷3×(10×tan(35))²×10|513.4311121]]', '1/3*pi*(10*tand(35))**2*10', dict(r='10*tand(35)')),
 ]),

 dict(id='k10', kompetenz='4.2-2', stufe='kern', titel='Nur mit einer Kante', rechner=False, lernen='p5', lang=True,
  auftrag=r'Alle Pyramiden sind gerade, und die Grundkante ist \(a\). Bestimme die Höhe \(h\) und das Volumen \(V\) in Abhängigkeit von \(a\). Lass Wurzeln stehen.', teile=[
  t('Die Grundfläche ist ein Quadrat, und der Mantel ist dreimal so gross wie die Grundfläche.', r'\(h = a\sqrt{2}\), \(\displaystyle V = \frac{a^3\sqrt{2}}{3}\)', r'Mantel und Grundfläche vergleichen:\[ 2 a h_s = 3a^2 \]\[ h_s = \frac{3a}{2} \]Stützdreieck mit der halben Kante:\[ h = \sqrt{\frac{9a^2}{4} - \frac{a^2}{4}} = \sqrt{2a^2} = a\sqrt{2} \]\[ V = \frac{1}{3} \cdot a^2 \cdot a\sqrt{2} = \frac{a^3\sqrt{2}}{3} \]', '(sqrt((3*a**2/(2*a))**2 - a**2/4), a**2/3*sqrt((3*a**2/(2*a))**2 - a**2/4))', dict(h_s='3*a/2', h='a*sqrt(2)', V='a**3*sqrt(2)/3')),
  t(r'Die Grundfläche ist ein regelmässiges Sechseck, die Seitenkanten sind \(2a\) lang.', r'\(h = a\sqrt{3}\), \(\displaystyle V = \frac{3a^3}{2}\)', r'Im regelmässigen Sechseck sind die Ecken um \(a\) von der Mitte entfernt:\[ h = \sqrt{(2a)^2 - a^2} = a\sqrt{3} \]Die Grundfläche besteht aus sechs gleichseitigen Dreiecken:\[ G = 6 \cdot \frac{a^2\sqrt{3}}{4} = \frac{3a^2\sqrt{3}}{2} \]\[ V = \frac{1}{3} \cdot \frac{3a^2\sqrt{3}}{2} \cdot a\sqrt{3} = \frac{3a^3}{2} \]', '(sqrt(4*a**2 - a**2), 1/3*6*1/2*a*a*sind(60)*sqrt(3*a**2))', dict(G='3*a**2*sqrt(3)/2', h='a*sqrt(3)', V='3*a**3/2')),
  t(r'Die Grundfläche ist ein gleichseitiges Dreieck, und jede Seitenkante ist um \(60^\circ\) gegen die Grundfläche geneigt.', r'\(h = a\), \(\displaystyle V = \frac{a^3\sqrt{3}}{12}\)', r'Die Spitze liegt über dem Schwerpunkt. Von einer Ecke bis dorthin sind es zwei Drittel der Dreieckshöhe:\[ \frac{2}{3} \cdot \frac{a\sqrt{3}}{2} = \frac{a\sqrt{3}}{3} \]Das ist im Stützdreieck die Ankathete zum Winkel \(60^\circ\):\[ h = \frac{a\sqrt{3}}{3} \cdot \tan(60^\circ) \]\[ h = \frac{a\sqrt{3}}{3} \cdot \sqrt{3} = a \]\[ V = \frac{1}{3} \cdot \frac{a^2\sqrt{3}}{4} \cdot a = \frac{a^3\sqrt{3}}{12} \]', '(a/sqrt(3)*tand(60), 1/3*1/2*a*a*sind(60)*a/sqrt(3)*tand(60))', dict(h='a', V='a**3*sqrt(3)/12')),
 ]),

 dict(id='k11', kompetenz='4.2-2', stufe='kern', titel='Kegel und Abwicklung', rechner=False, lernen='p6', lang=True, bild=b_kegel(),
  auftrag=r'Das Bild zeigt die Bezeichnungen. Rechne exakt.', teile=[
  t(r'\(r = 8\,\text{cm}\), \(h = 15\,\text{cm}\): Volumen und Oberfläche', r'\(V = 320\pi\,\text{cm}^3\), \(O = 200\pi\,\text{cm}^2\)', r'\[ V = \frac{1}{3}\pi r^2 h = \frac{1}{3}\pi \cdot 64 \cdot 15 = 320\pi \]Für den Mantel braucht es die Mantellinie:\[ m = \sqrt{8^2 + 15^2} = \sqrt{289} = 17 \]\[ O = \pi r^2 + \pi r m = 64\pi + 136\pi = 200\pi \]', '(1/3*pi*64*15, pi*64 + pi*8*sqrt(64 + 225))', dict(r='8', h='15', m='17')),
  t(r'Der abgewickelte Mantel hat den Radius \(15\,\text{cm}\) und den Zentriwinkel \(288^\circ\). Volumen des Kegels', r'\(V = 432\pi\,\text{cm}^3\)', r'Der Radius des Sektors ist die Mantellinie, \(m = 15\,\text{cm}\). Der Bogen wird zum Umfang des Grundkreises:\[ 2\pi r = 2\pi \cdot 15 \cdot \frac{288}{360} \]\[ r = 15 \cdot \frac{4}{5} = 12 \]\[ h = \sqrt{15^2 - 12^2} = 9 \]\[ V = \frac{1}{3}\pi \cdot 144 \cdot 9 = 432\pi \]', '1/3*pi*(15*288/360)**2*sqrt(15**2 - (15*288/360)**2)', dict(r='12', h='9', m='15')),
  t(r'\(O = 90\pi\,\text{cm}^2\), \(r = 5\,\text{cm}\): Volumen', r'\(V = 100\pi\,\text{cm}^3\)', r'\[ \pi \cdot 5^2 + \pi \cdot 5 \cdot m = 90\pi \]\[ 25 + 5m = 90 \]\[ m = 13 \]\[ h = \sqrt{13^2 - 5^2} = 12 \]\[ V = \frac{1}{3}\pi \cdot 25 \cdot 12 = 100\pi \]', '1/3*pi*25*sqrt(((90 - 25)/5)**2 - 25)', dict(O='90*pi', r='5', h='12', m='13')),
 ]),

 dict(id='k12', kompetenz='4.2-2', stufe='kern', titel='Ohne Spitze', rechner=False, lernen='p8', lang=True, bild=b_stuempfe(),
  auftrag='Das Bild zeigt die Bezeichnungen. Beim Pyramidenstumpf sind Grundfläche und Deckfläche Quadrate. Rechne exakt.', teile=[
  t(r'Pyramidenstumpf mit \(a_1 = 10\,\text{cm}\), \(a_2 = 4\,\text{cm}\), \(h = 4\,\text{cm}\): Volumen und Oberfläche', r'\(V = 208\,\text{cm}^3\), \(O = 256\,\text{cm}^2\)', r'Die beiden Flächen sind \(G_1 = 100\,\text{cm}^2\) und \(G_2 = 16\,\text{cm}^2\).\[ V = \frac{h}{3}\left(G_1 + \sqrt{G_1 G_2} + G_2\right) \]\[ V = \frac{4}{3}(100 + 40 + 16) = 208 \]Der Mantel besteht aus vier Trapezen. Ihre Höhe folgt aus dem Stützdreieck mit \(h\) und der halben Differenz der Kanten, \(\frac{10 - 4}{2} = 3\,\text{cm}\):\[ h_s = \sqrt{4^2 + 3^2} = 5 \]\[ M = 4 \cdot \frac{10 + 4}{2} \cdot 5 = 140 \]\[ O = 100 + 16 + 140 = 256 \]', '(4/3*(10**2 + 10*4 + 4**2), 10**2 + 4**2 + 4*(10 + 4)/2*sqrt(4**2 + 3**2))', dict(G_1='100', G_2='16', h='4', h_s='5', a_1='10', a_2='4', M='140')),
  t(r'Kegelstumpf mit \(R = 10\,\text{cm}\), \(r = 4\,\text{cm}\), \(h = 8\,\text{cm}\): Volumen und Oberfläche', r'\(V = 416\pi\,\text{cm}^3\), \(O = 256\pi\,\text{cm}^2\)', r'\[ V = \frac{\pi h}{3}\left(R^2 + Rr + r^2\right) \]\[ V = \frac{8\pi}{3}(100 + 40 + 16) = 416\pi \]Mantellinie aus dem Stützdreieck mit \(h\) und \(R - r\):\[ m = \sqrt{8^2 + 6^2} = 10 \]\[ M = \pi(R + r)m = \pi \cdot 14 \cdot 10 = 140\pi \]\[ O = 100\pi + 16\pi + 140\pi = 256\pi \]', '(8*pi/3*(100 + 40 + 16), pi*100 + pi*16 + pi*14*sqrt(64 + 36))', dict(R='10', r='4', h='8', m='10', M='140*pi')),
  t(r'Pyramidenstumpf mit \(a_1 = 11\,\text{cm}\), \(a_2 = 5\,\text{cm}\) und der Seitenkante \(s = 9\,\text{cm}\): Höhe und Volumen', r'\(h = 3\sqrt{7}\,\text{cm}\), \(V = 201\sqrt{7}\,\text{cm}^3\)', r'Die Seitenkante verbindet zwei Ecken. Im Stützdreieck liegt darum die halbe Differenz der Diagonalen:\[ \frac{11\sqrt{2} - 5\sqrt{2}}{2} = 3\sqrt{2} \]\[ h = \sqrt{9^2 - \left(3\sqrt{2}\right)^2} = \sqrt{63} = 3\sqrt{7} \]\[ V = \frac{3\sqrt{7}}{3}(121 + 55 + 25) = 201\sqrt{7} \]', '(sqrt(9**2 - 2*3**2), sqrt(9**2 - 2*3**2)/3*(11**2 + 11*5 + 5**2))', dict(a_1='11', a_2='5', s='9')),
  t(r'Kegelstumpf mit \(R = 10\,\text{cm}\), \(r = 3\,\text{cm}\), \(h = 24\,\text{cm}\): Zentriwinkel \(\alpha\) des abgewickelten Mantels', r'\(\alpha = 100.8^\circ\)', r'\[ m = \sqrt{24^2 + (10 - 3)^2} = 25 \]Der abgewickelte Mantel ist ein Stück eines Kreisrings:' + b_ringstueck() + r'Seine Bogen sind so lang wie die Umfänge der beiden Kreise. Ihre Radien unterscheiden sich um \(m\), darum gilt für den Unterschied der Bogen:\[ 2\pi \cdot 10 - 2\pi \cdot 3 = 2\pi \cdot 25 \cdot \frac{\alpha}{360^\circ} \]\[ \alpha = \frac{7}{25} \cdot 360^\circ = 100.8^\circ \]', '360*(10 - 3)/sqrt(24**2 + 7**2)', dict(m='25', alpha='7/25*2*pi')),
 ]),

 dict(id='k13', kompetenz='4.2-2', stufe='kern', titel='Vom Rand zum Inhalt', rechner=False, lernen='p10', lang=True,
  auftrag=r'Rechne exakt mit \(\pi\).', teile=[
  t(r'Eine Kugel hat die Oberfläche \(256\pi\,\text{cm}^2\). Volumen', r'\(V = \frac{2048\pi}{3}\,\text{cm}^3\)', r'\[ 4\pi r^2 = 256\pi \]\[ r^2 = 64 \]\[ r = 8 \]\[ V = \frac{4}{3}\pi r^3 = \frac{4}{3}\pi \cdot 512 = \frac{2048\pi}{3} \]', '4/3*pi*sqrt(256/4)**3', dict(r='8')),
  t(r'Eine massive Halbkugel hat samt ihrem Schnittkreis die Oberfläche \(75\pi\,\text{cm}^2\). Volumen', r'\(V = \frac{250\pi}{3}\,\text{cm}^3\)', r'Halbe Kugelfläche und Kreis zusammen:\[ 2\pi r^2 + \pi r^2 = 75\pi \]\[ 3r^2 = 75 \]\[ r = 5 \]\[ V = \frac{2}{3}\pi \cdot 125 = \frac{250\pi}{3} \]', '1/2*4/3*pi*sqrt(75/3)**3', dict(r='5')),
  t(r'Eine Hohlkugel hat aussen den Radius \(7\,\text{cm}\). Sie besteht aus \(372\pi\,\text{cm}^3\) Metall. Dicke der Wand', r'\(d = 3\,\text{cm}\)', r'Das Metall ist aussen minus innen. Der innere Radius ist \(r\):\[ \frac{4}{3}\pi\left(7^3 - r^3\right) = 372\pi \]Mit \(\frac{3}{4\pi}\) multiplizieren:\[ 343 - r^3 = 279 \]\[ r^3 = 64 \]\[ r = 4 \]\[ d = 7 - 4 = 3 \]', '7 - (7**3 - 372*3/4)**(1/3)', dict(r='4')),
 ]),

 dict(id='k14', kompetenz='4.2-2', stufe='kern', titel='Abgeschnitten', rechner=False, lernen='p12', lang=True, bild=b_kugelteil(),
  auftrag=r'Eine Ebene schneidet eine Kugel mit Mittelpunkt \(M\). Das Bild zeigt die Bezeichnungen, \(h\) ist die Höhe des kleineren Teils. Rechne exakt mit \(\pi\).', teile=[
  t(r'\(r = 9\,\text{cm}\), \(h = 3\,\text{cm}\): Volumen des Segments, Fläche der Kappe, Volumen des Sektors', r'Segment \(72\pi\,\text{cm}^3\), Kappe \(54\pi\,\text{cm}^2\), Sektor \(162\pi\,\text{cm}^3\)', r'Segment:\[ \frac{\pi h^2}{3}(3r - h) = \frac{9\pi}{3}(27 - 3) = 72\pi \]Kappe:\[ 2\pi r h = 2\pi \cdot 9 \cdot 3 = 54\pi \]Sektor (Segment und Kegel bis zum Mittelpunkt):\[ \frac{2\pi r^2 h}{3} = \frac{2\pi \cdot 81 \cdot 3}{3} = 162\pi \]', '(pi*9/3*(27 - 3), 2*pi*9*3, pi*9/3*24 + 1/3*pi*(81 - 36)*6)', dict(r='9', h='3')),
  t(r'\(r = 13\,\text{cm}\), die Ebene ist \(5\,\text{cm}\) von \(M\) entfernt: Radius \(r_s\) des Schnittkreises und Volumen des Segments', r'\(r_s = 12\,\text{cm}\), \(V = \frac{1984\pi}{3}\,\text{cm}^3\)', r'Stützdreieck aus dem Abstand der Ebene und dem Radius:\[ r_s = \sqrt{13^2 - 5^2} = 12 \]Die Höhe zählt vom höchsten Punkt der Kugel bis zur Ebene, sie ist nicht der Abstand von \(M\):\[ h = 13 - 5 = 8 \]\[ V = \frac{\pi \cdot 8^2}{3}(3 \cdot 13 - 8) \]\[ V = \frac{64\pi}{3} \cdot 31 = \frac{1984\pi}{3} \]', '(sqrt(13**2 - 5**2), pi*(13 - 5)**2/3*(3*13 - 8))', dict(r='13', h='8', r_s='12')),
  t(r'\(r = 10\,\text{cm}\). Von einem Punkt \(A\) ausserhalb sieht man von der Kugel gerade eine Kappe mit der Fläche \(120\pi\,\text{cm}^2\). Abstand \(d\) der Punkte \(A\) und \(M\)', r'\(d = 25\,\text{cm}\)', r'Zuerst die Höhe der Kappe:\[ 2\pi \cdot 10 \cdot h = 120\pi \]\[ h = 6 \]Der Rand der Kappe ist also um \(c = 10 - 6 = 4\,\text{cm}\) von \(M\) entfernt, auf der Achse gemessen. Die Sehstrahlen von \(A\) aus sind Tangenten, sie stehen im Berührpunkt \(T\) senkrecht auf dem Radius:' + b_sicht() + r'Die beiden rechtwinkligen Dreiecke mit dem Winkel bei \(M\) sind ähnlich:\[ \frac{d}{10} = \frac{10}{4} \]\[ d = 25 \]', '10**2/(10 - 120/20)', dict(r='10', h='6', c='4', d='25')),
 ]),

 dict(id='k15', kompetenz='4.2-2', stufe='kern', titel='Zusammengesetzt', rechner=False, lernen='p13', bild=b_zusammen(), lang=True,
  auftrag=r'Bestimme das Volumen und die ganze Oberfläche. Rechne exakt mit \(\pi\).', teile=[
  t('Körper A: Halbkugel und Kegel', r'\(V = \frac{550\pi}{3}\,\text{cm}^3\), \(O = 115\pi\,\text{cm}^2\)', r'Volumen addieren:\[ V = \frac{2}{3}\pi \cdot 5^3 + \frac{1}{3}\pi \cdot 5^2 \cdot 12 \]\[ V = \frac{250\pi}{3} + 100\pi = \frac{550\pi}{3} \]Der Kreis zwischen den Teilen liegt innen und zählt nicht zur Oberfläche. Mantellinie des Kegels:\[ m = \sqrt{5^2 + 12^2} = 13 \]\[ O = 2\pi \cdot 5^2 + \pi \cdot 5 \cdot 13 \]\[ O = 50\pi + 65\pi = 115\pi \]', '(2/3*pi*125 + 1/3*pi*25*12, 2*pi*25 + pi*5*sqrt(25 + 144))', dict(m='13')),
  t('Körper B: Zylinder, oben ist ein Kegel ausgebohrt', r'\(V = 78\pi\,\text{cm}^3\), \(O = 84\pi\,\text{cm}^2\)', r'Vom Zylinder wird der Kegel subtrahiert:\[ V = \pi \cdot 3^2 \cdot 10 - \frac{1}{3}\pi \cdot 3^2 \cdot 4 \]\[ V = 90\pi - 12\pi = 78\pi \]Statt des Deckkreises gehört jetzt der Kegelmantel zur Oberfläche. Mantellinie:\[ m = \sqrt{3^2 + 4^2} = 5 \]Boden, Zylindermantel und Kegelmantel:\[ O = 9\pi + 2\pi \cdot 3 \cdot 10 + \pi \cdot 3 \cdot 5 \]\[ O = 84\pi \]', '(pi*90 - 1/3*pi*9*4, pi*9 + 2*pi*3*10 + pi*3*5)', dict(m='5')),
  t('Körper C: Würfel mit aufgesetzter Halbkugel', r'\(V = (216 + 18\pi)\,\text{cm}^3\), \(O = (216 + 9\pi)\,\text{cm}^2\)', r'\[ V = 6^3 + \frac{2}{3}\pi \cdot 3^3 = 216 + 18\pi \]Von der oberen Würfelfläche verdeckt die Halbkugel einen Kreis, dafür kommt ihre gewölbte Fläche dazu:\[ O = 6 \cdot 6^2 - \pi \cdot 3^2 + 2\pi \cdot 3^2 \]\[ O = 216 + 9\pi \]', '(216 + 1/2*4/3*pi*27, 6*36 - pi*9 + 1/2*4*pi*9)'),
 ]),

 dict(id='k16', kompetenz='4.2-2', stufe='kern', titel='Drehkörper', rechner=False, lernen='p13', bild=b_drehen(), lang=True,
  auftrag='Die Figur dreht sich einmal um die strichpunktierte Achse. Bestimme Volumen und Oberfläche des Körpers, der dabei entsteht. Rechne exakt.', teile=[
  t('Figur A', r'\(V = 536\pi\,\text{cm}^3\), \(O = 306\pi\,\text{cm}^2\)', r'Es entsteht ein Kegelstumpf mit \(R = 11\,\text{cm}\), \(r = 5\,\text{cm}\) und \(h = 8\,\text{cm}\):' + b_gedreht('a') + r'\[ V = \frac{8\pi}{3}(121 + 55 + 25) \]\[ V = \frac{8\pi}{3} \cdot 201 = 536\pi \]\[ m = \sqrt{8^2 + (11 - 5)^2} = 10 \]\[ O = 121\pi + 25\pi + \pi(11 + 5) \cdot 10 \]\[ O = 306\pi \]', '(8*pi/3*(11**2 + 55 + 25), pi*(121 + 25 + 16*sqrt(64 + 36)))', dict(R='11', r='5', h='8', m='10')),
  t('Figur B', r'\(V = 448\pi\,\text{cm}^3\), \(O = 224\pi\,\text{cm}^2\)', r'Es entsteht ein Zylinder mit aufgesetztem Kegel. Beide haben den Radius \(8\,\text{cm}\), der Kegel ist \(11 - 5 = 6\,\text{cm}\) hoch:' + b_gedreht('b') + r'\[ V = \pi \cdot 64 \cdot 5 + \frac{1}{3}\pi \cdot 64 \cdot 6 \]\[ V = 320\pi + 128\pi = 448\pi \]Mantellinie des Kegels:\[ m = \sqrt{8^2 + 6^2} = 10 \]Boden, Zylindermantel, Kegelmantel:\[ O = 64\pi + 2\pi \cdot 8 \cdot 5 + \pi \cdot 8 \cdot 10 \]\[ O = 224\pi \]', '(pi*64*5 + 1/3*pi*64*(11 - 5), pi*64 + 2*pi*8*5 + pi*8*sqrt(64 + 36))', dict(m='10')),
  t('Figur C', r'\(V = 156\pi\,\text{cm}^3\), \(O = 30\sqrt{13}\,\pi\,\text{cm}^2\)', r'Es entsteht ein Doppelkegel mit dem Radius \(6\,\text{cm}\):' + b_gedreht('c') + r'Das Lot vom rechten Winkel auf die Achse teilt das Dreieck in zwei ähnliche Dreiecke. Mit \(q\) für die Höhe des oberen Kegels:\[ \frac{q}{6} = \frac{6}{4} \]\[ q = 9 \]Beide Kegel zusammen sind \(4 + 9 = 13\,\text{cm}\) hoch:\[ V = \frac{1}{3}\pi \cdot 6^2 \cdot 13 = 156\pi \]Die Oberfläche besteht aus zwei Kegelmänteln. Mantellinien:\[ \sqrt{6^2 + 4^2} = \sqrt{52} = 2\sqrt{13} \]\[ \sqrt{6^2 + 9^2} = \sqrt{117} = 3\sqrt{13} \]\[ O = \pi \cdot 6 \cdot 2\sqrt{13} + \pi \cdot 6 \cdot 3\sqrt{13} \]\[ O = 30\sqrt{13}\,\pi \]', '(1/3*pi*36*4 + 1/3*pi*36*(36/4), pi*6*sqrt(36 + 16) + pi*6*sqrt(36 + (36/4)**2))', dict(q='9')),
 ]),

 dict(id='k17', kompetenz='4.2-2', stufe='kern', titel='Körper im Körper', rechner=False, lernen='p13', bild=b_einbeschrieben(), lang=True,
  auftrag='Der innere Körper ist so gross, wie es das Bild zeigt: Er berührt den äusseren. Rechne exakt.', teile=[
  t(r'Bild A: Der Kegel hat den Radius \(5\,\text{cm}\) und die Höhe \(15\,\text{cm}\). Der Zylinder ist so hoch wie sein Durchmesser. Volumen des Zylinders', r'\(V = 54\pi\,\text{cm}^3\)', r'Schnitt durch die Achse. Der Zylinder hat den Radius \(x\) und die Höhe \(2x\):' + schnitt('zylinder') + r'Das kleine Dreieck über dem Zylinder ist dem ganzen ähnlich:\[ \frac{x}{5} = \frac{15 - 2x}{15} \]\[ 15x = 75 - 10x \]\[ x = 3 \]\[ V = \pi \cdot 3^2 \cdot 6 = 54\pi \]', 'pi*(75/25)**2*2*(75/25)', dict(x='3')),
  t(r'Bild B: Der Kegel hat den Radius \(15\,\text{cm}\) und die Höhe \(20\,\text{cm}\). Die Halbkugel steht mit ihrem Schnittkreis auf dem Boden. Radius \(\rho\) und Volumen der Halbkugel', r'\(\rho = 12\,\text{cm}\), \(V = 1152\pi\,\text{cm}^3\)', r'Im Schnitt durch die Achse ist \(\rho\) das Lot von der Mitte des Bodens auf die Mantellinie:' + schnitt('kuppel') + r'\[ m = \sqrt{15^2 + 20^2} = 25 \]Die Fläche des halben Achsenschnitts, zweimal gerechnet:\[ \frac{15 \cdot 20}{2} = \frac{25 \cdot \rho}{2} \]\[ \rho = 12 \]\[ V = \frac{2}{3}\pi \cdot 12^3 = 1152\pi \]', '(20*sin(atan(15/20)), 2/3*pi*(20*sin(atan(15/20)))**3)', dict(rho='12', m='25')),
  t(r'Bild C: Die Halbkugel hat den Radius \(r\). Kante \(s\) und Volumen \(V\) des Würfels in Abhängigkeit von \(r\)', r'\(\displaystyle s = \frac{r\sqrt{6}}{3}\), \(\displaystyle V = \frac{2r^3\sqrt{6}}{9}\)', r'Die oberen Ecken berühren die Kugelfläche. Der Schnitt muss durch zwei gegenüberliegende Ecken gehen, er zeigt die Diagonale \(s\sqrt{2}\) und nicht die Kante:' + schnitt('halbkugel') + r'Der Radius zu einer oberen Ecke ist die Hypotenuse über der halben Diagonale und der Kante:\[ r^2 = \left(\frac{s\sqrt{2}}{2}\right)^2 + s^2 = \frac{3s^2}{2} \]\[ s = r\sqrt{\frac{2}{3}} = \frac{r\sqrt{6}}{3} \]\[ V = s^3 = \frac{r^3 \cdot 6\sqrt{6}}{27} = \frac{2r^3\sqrt{6}}{9} \]', '(sqrt(r**2/1.5), sqrt(r**2/1.5)**3)', dict(s='r*sqrt(6)/3', V='2*r**3*sqrt(6)/9')),
  t(r'Bild D: Die Kugel hat den Radius \(10\,\text{cm}\), der Zylinder die Höhe \(12\,\text{cm}\). Volumen des Zylinders und sein Anteil am Kugelvolumen in Prozent', r'\(V = 768\pi\,\text{cm}^3\), Anteil \(57.6\,\%\)', r'Die Mitte des Zylinders ist der Mittelpunkt der Kugel, bis zum Deckel sind es \(6\,\text{cm}\):' + schnitt('kugel') + r'\[ r = \sqrt{10^2 - 6^2} = 8 \]\[ V = \pi \cdot 8^2 \cdot 12 = 768\pi \]Kugel:\[ \frac{4}{3}\pi \cdot 10^3 = \frac{4000\pi}{3} \]\[ \frac{768\pi \cdot 3}{4000\pi} = \frac{2304}{4000} = 0.576 = 57.6\,\% \]', '(pi*(100 - 36)*12, pi*(100 - 36)*12/(4/3*pi*1000))', dict(r='8')),
 ]),

 dict(id='k18', kompetenz='4.2-2', stufe='kern', titel='Zwei Körper im Vergleich', rechner=False, lernen='p11', lang=True,
  auftrag='Rechne allgemein und exakt. Kürze so weit wie möglich.', teile=[
  t(r'Ein Zylinder mit Radius \(r\) ist so hoch wie sein Durchmesser. Er hat die gleiche Oberfläche wie eine Kugel mit Radius \(R\). Verhältnis \(r : R\)', r'\(r : R = \sqrt{6} : 3\)', r'Oberfläche des Zylinders mit \(h = 2r\):\[ 2\pi r^2 + 2\pi r \cdot 2r = 6\pi r^2 \]Gleichsetzen mit der Kugel:\[ 6\pi r^2 = 4\pi R^2 \]\[ \frac{r^2}{R^2} = \frac{4}{6} = \frac{2}{3} \]\[ \frac{r}{R} = \sqrt{\frac{2}{3}} = \frac{\sqrt{6}}{3} \]', 'sqrt(4/(2 + 4))', dict(r='R*sqrt(2/3)', h='2*R*sqrt(2/3)')),
  t(r'Ein Kegel und ein Zylinder haben beide den Radius \(r\) und die Höhe \(h\). Auch ihre Mantelflächen sind gleich gross. Höhe \(h\) in Abhängigkeit von \(r\)', r'\(h = \frac{r\sqrt{3}}{3}\)', r'\[ 2\pi r h = \pi r \sqrt{r^2 + h^2} \]Durch \(\pi r\) teilen, dann quadrieren (beide Seiten sind positiv):\[ 2h = \sqrt{r^2 + h^2} \]\[ 4h^2 = r^2 + h^2 \]\[ h^2 = \frac{r^2}{3} \]\[ h = \frac{r}{\sqrt{3}} = \frac{r\sqrt{3}}{3} \]', 'sqrt(r**2/(4 - 1))', dict(h='r*sqrt(3)/3')),
  t(r'Ein Würfel und eine gerade quadratische Pyramide haben die gleiche Kante \(a\) am Boden und die gleiche Oberfläche. Höhe \(h\) der Pyramide in Abhängigkeit von \(a\) und Verhältnis der Volumen, Pyramide zu Würfel', r'\(h = a\sqrt{6}\), Verhältnis \(\sqrt{6} : 3\)', r'\[ a^2 + 2 a h_s = 6a^2 \]\[ h_s = \frac{5a}{2} \]Stützdreieck mit der halben Kante:\[ h = \sqrt{\frac{25a^2}{4} - \frac{a^2}{4}} = \sqrt{6a^2} = a\sqrt{6} \]Verhältnis der Volumen:\[ \frac{1}{3}a^2 \cdot a\sqrt{6} : a^3 = \frac{\sqrt{6}}{3} \]', '(sqrt((5*a**2/(2*a))**2 - a**2/4), 1/3*a**2*sqrt((5*a**2/(2*a))**2 - a**2/4)/a**3)', dict(h_s='5*a/2', h='a*sqrt(6)')),
 ]),

 dict(id='k23', kompetenz='4.2-2', stufe='kern', titel='Gleich viel Platz', rechner=False, lernen='p10', lang=True,
  auftrag='Die beiden Körper haben das gleiche Volumen. Rechne allgemein und exakt.', teile=[
  t(r'Ein Kegel ist so hoch wie der Radius \(R\) einer Kugel. Radius \(r\) des Kegels in Abhängigkeit von \(R\) und Verhältnis der Oberflächen, Kugel zu Kegel', r'\(r = 2R\), Verhältnis \(2 : \left(2 + \sqrt{5}\right)\)', r'\[ \frac{1}{3}\pi r^2 R = \frac{4}{3}\pi R^3 \]\[ r^2 = 4R^2 \]\[ r = 2R \]Mantellinie des Kegels:\[ m = \sqrt{(2R)^2 + R^2} = R\sqrt{5} \]Oberfläche des Kegels:\[ \pi(2R)^2 + \pi \cdot 2R \cdot R\sqrt{5} = (4 + 2\sqrt{5})\pi R^2 \]Die Kugel hat \(4\pi R^2\):\[ 4 : \left(4 + 2\sqrt{5}\right) = 2 : \left(2 + \sqrt{5}\right) \]Der Kegel hat mehr als doppelt so viel Oberfläche.', '(sqrt(4/3*R**3/(1/3*R)), 4*pi*R**2/(pi*4*R**2 + pi*2*R*sqrt(4*R**2 + R**2)))', dict(r='2*R', m='R*sqrt(5)')),
  t(r'Eine gerade quadratische Pyramide ist gleich hoch wie ein Würfel mit der Kante \(a\). Grundkante \(b\) und Oberfläche \(O\) der Pyramide in Abhängigkeit von \(a\)', r'\(b = a\sqrt{3}\), \(O = \left(3 + \sqrt{21}\right)a^2\)', r'\[ \frac{1}{3}b^2 \cdot a = a^3 \]\[ b^2 = 3a^2 \]\[ b = a\sqrt{3} \]Stützdreieck mit der halben Grundkante:\[ h_s = \sqrt{a^2 + \frac{3a^2}{4}} = \frac{a\sqrt{7}}{2} \]\[ O = b^2 + 2 b h_s \]\[ O = 3a^2 + 2 \cdot a\sqrt{3} \cdot \frac{a\sqrt{7}}{2} \]\[ O = \left(3 + \sqrt{21}\right)a^2 \]Das sind rund \(7.58a^2\), der Würfel hat nur \(6a^2\).', '(sqrt(3*a**3/a), 3*a**2 + 4*sqrt(3)*a*sqrt(a**2 + 3*a**2/4)/2)', dict(b='a*sqrt(3)', h_s='a*sqrt(7)/2', O='(3 + sqrt(21))*a**2')),
 ]),

 dict(id='k19', kompetenz='4.2-2', stufe='kern', titel='Was vom Würfel bleibt', rechner=False, lernen='p13', bild=b_rest(), lang=True,
  auftrag=r'Der Würfel hat die Kante \(a\). Bestimme Volumen und Oberfläche des farbigen Körpers in Abhängigkeit von \(a\). Lass Wurzeln stehen.', teile=[
  t('Körper A: Ein ebener Schnitt durch drei Ecken trennt eine Würfelecke ab.', r'\(\displaystyle V = \frac{5a^3}{6}\), \(\displaystyle O = \frac{(9 + \sqrt{3})a^2}{2}\)', r'Der abgeschnittene Teil ist eine Pyramide. Ihre Grundfläche ist ein halbes Quadrat, ihre Höhe eine Würfelkante:\[ \frac{1}{3} \cdot \frac{a^2}{2} \cdot a = \frac{a^3}{6} \]\[ V = a^3 - \frac{a^3}{6} = \frac{5a^3}{6} \]Von sechs Quadraten bleiben drei ganz und drei halb. Dazu kommt ein gleichseitiges Dreieck, seine Seite ist die Diagonale \(a\sqrt{2}\):\[ \frac{(a\sqrt{2})^2\sqrt{3}}{4} = \frac{a^2\sqrt{3}}{2} \]\[ O = 3a^2 + 3 \cdot \frac{a^2}{2} + \frac{a^2\sqrt{3}}{2} \]\[ O = \frac{(9 + \sqrt{3})a^2}{2} \]', '(a**3 - 1/3*a**2/2*a, 3*a**2 + 3*a**2/2 + 1/2*2*a**2*sind(60))', dict(V='5*a**3/6', O='(9 + sqrt(3))*a**2/2')),
  t('Körper B: Aus dem Würfel ist eine Pyramide ausgehoben. Ihre Grundfläche ist die ganze Deckfläche, ihre Spitze ist die Mitte des Bodens.', r'\(\displaystyle V = \frac{2a^3}{3}\), \(O = (5 + \sqrt{5})a^2\)', r'Weg fällt eine Pyramide mit der Grundfläche \(a^2\) und der Höhe \(a\):\[ V = a^3 - \frac{1}{3}a^2 \cdot a = \frac{2a^3}{3} \]Aussen bleiben der Boden und vier Seitenflächen, die Deckfläche fehlt. Innen kommen die vier Dreiecke der Pyramide dazu. Ihre Höhe ist\[ h_s = \sqrt{a^2 + \left(\frac{a}{2}\right)^2} = \frac{a\sqrt{5}}{2} \]\[ O = 5a^2 + 4 \cdot \frac{1}{2} \cdot a \cdot \frac{a\sqrt{5}}{2} \]\[ O = (5 + \sqrt{5})a^2 \]', '(a**3 - 1/3*a**2*a, 5*a**2 + 4*1/2*a*sqrt(a**2 + a**2/4))', dict(h_s='a*sqrt(5)/2', V='2*a**3/3', O='(5 + sqrt(5))*a**2')),
  t('Körper C: Eine Pyramide hat den Würfelboden als Grundfläche. Ihre Spitze ist die Mitte einer Kante der Deckfläche.', r'\(\displaystyle V = \frac{a^3}{3}\), \(\displaystyle O = \frac{(3 + \sqrt{2} + \sqrt{5})a^2}{2}\)', r'Die Spitze liegt in der Höhe \(a\) über dem Boden:\[ V = \frac{1}{3}a^2 \cdot a = \frac{a^3}{3} \]Alle vier Dreiecke haben die Grundlinie \(a\), aber verschiedene Höhen. Hinten steht das Dreieck senkrecht, seine Höhe ist \(a\). Vorn ist sie die Diagonale einer Würfelfläche:\[ \sqrt{a^2 + a^2} = a\sqrt{2} \]Links und rechts liegt die Spitze horizontal um \(\frac{a}{2}\) neben der Grundlinie:\[ \sqrt{a^2 + \left(\frac{a}{2}\right)^2} = \frac{a\sqrt{5}}{2} \]Boden, hinten, vorn, zwei Seiten:\[ O = a^2 + \frac{a^2}{2} + \frac{a^2\sqrt{2}}{2} + 2 \cdot \frac{a^2\sqrt{5}}{4} \]\[ O = \frac{(3 + \sqrt{2} + \sqrt{5})a^2}{2} \]', '(1/3*a**2*a, a**2 + a*a/2 + a*sqrt(2*a**2)/2 + 2*a*sqrt(a**2 + a**2/4)/2)', dict(V='a**3/3', O='(3 + sqrt(2) + sqrt(5))*a**2/2')),
 ]),

 dict(id='k20', kompetenz='4.2-2', stufe='kern', titel='Wände mit Dicke', rechner=True, lernen='p3', lang=True,
  auftrag='Berechne auf eine Dezimale.', teile=[
  t(r'Ein Stahlrohr ist \(2.5\,\text{m}\) lang. Sein äusserer Durchmesser ist \(60\,\text{mm}\), die Wand ist \(4\,\text{mm}\) dick. Stahl hat die Dichte \(7.85\,\frac{\text{g}}{\text{cm}^3}\). Masse in Kilogramm', r'\(m \approx 13.8\,\text{kg}\)', r'Alles in Zentimeter: aussen \(R = 3\), innen \(r = 3 - 0.4 = 2.6\), Länge \(250\). Zylinder minus Zylinder:\[ V = \pi\left(R^2 - r^2\right) \cdot 250 \]\[ V = \pi(9 - 6.76) \cdot 250 = 560\pi \approx 1759.3 \]Masse gleich Dichte mal Volumen, durch \(1000\) in Kilogramm:\[ m = \frac{7.85 \cdot 560\pi}{1000} \approx 13.8 \][[7.85×560π÷1000|13.81044131]]', '7.85*pi*(3**2 - 2.6**2)*250/1000', dict(R='3', r='2.6', V='560*pi')),
  t(r'Ein Kupferrohr hat innen den Durchmesser \(20\,\text{mm}\) und wiegt pro Meter \(1.0\,\text{kg}\). Kupfer hat die Dichte \(8.96\,\frac{\text{g}}{\text{cm}^3}\). Dicke der Wand in Millimeter', r'\(1.6\,\text{mm}\)', r'Zuerst das Material auf einem Meter, dann durch die Länge \(100\,\text{cm}\) die Fläche des Kreisrings:\[ V = \frac{1000}{8.96} \approx 111.61 \]\[ A = \frac{V}{100} \approx 1.116 \]Innen ist der Radius \(1\,\text{cm}\), aussen \(R\):\[ \pi R^2 - \pi \cdot 1^2 = A \]\[ R = \sqrt{1 + \frac{A}{\pi}} \approx 1.164 \][[√(1+1000÷8.96÷100÷π)|1.164154873]]<br>Die Wand ist rund \(0.164\,\text{cm}\) dick, das sind \(1.6\,\text{mm}\).', '10*(sqrt(1 + 1000/8.96/100/pi) - 1)', dict(V='1000/8.96', A='1000/896', R='sqrt(1 + 1000/896/pi)')),
 ]),

 dict(id='k21', kompetenz='4.2-2', stufe='kern', titel='Wasser und feste Körper', rechner=True, lernen='p13', bild=b_eintauchen(), lang=True,
  auftrag='Berechne auf zwei Dezimalen. Es läuft kein Wasser über.', teile=[
  t('Bild A: Das Gefäss hat einen quadratischen Boden. Man stellt den Stab aufrecht hinein, er ragt oben aus dem Wasser. Wie hoch steht das Wasser jetzt?', r'\(8.37\,\text{cm}\)', r'Die Wassermenge bleibt gleich:\[ 10^2 \cdot 6 = 600 \]Neben dem Stab bleibt für das Wasser nur noch die Fläche \(100 - 9\pi\). Die neue Höhe ist \(x\):\[ (100 - \pi \cdot 3^2) \cdot x = 600 \]\[ x = \frac{600}{100 - 9\pi} \approx 8.37 \][[600÷(100-9π)|8.365206383]]', '100*6/(100 - pi*9)', dict(x='600/(100 - 9*pi)')),
  t('Bild B: Die Kugel liegt am Boden. Das Wasser reicht genau bis zu ihrem höchsten Punkt. Wie viele Liter Wasser sind im Gefäss?', r'\(1.51\,\text{l}\)', r'Das Wasser steht \(12\,\text{cm}\) hoch. Vom Zylinder bis zu dieser Höhe zieht man die Kugel ab:\[ \pi \cdot 8^2 \cdot 12 - \frac{4}{3}\pi \cdot 6^3 = 768\pi - 288\pi \]\[ 768\pi - 288\pi = 480\pi \approx 1507.96 \][[480π|1507.964474]]<br>\(1507.96\,\text{cm}^3\) sind rund \(1.51\,\text{l}\).', '(pi*64*12 - 4/3*pi*216)/1000', dict(x='1')),
 ]),

 dict(id='k22', kompetenz='4.2-2', stufe='kern', titel='Berührende Kugeln', rechner=False, lernen='p13', lang=True,
  auftrag='Die Inkugel berührt alle Flächen von innen. Die Umkugel geht durch die Spitze und durch den ganzen Grundkreis. Rechne exakt.', teile=[
  t(r'Kegel mit Radius \(5\,\text{cm}\) und Höhe \(12\,\text{cm}\): Radius der Inkugel', r'\(\frac{10}{3}\,\text{cm}\)', r'Schnitt durch die Achse. Die Mantellinie ist \(\sqrt{5^2 + 12^2} = 13\,\text{cm}\) lang:' + dreieck_kreis('kegel') + r'Der Radius \(\rho\) steht senkrecht auf dem Schenkel. Das kleine rechtwinklige Dreieck an der Spitze hat dort denselben Winkel wie das grosse, die beiden sind ähnlich. Gegenkathete durch Hypotenuse:\[ \frac{\rho}{12 - \rho} = \frac{5}{13} \]\[ 13\rho = 60 - 5\rho \]\[ \rho = \frac{60}{18} = \frac{10}{3} \]', '1/2*10*12/((10 + 13 + 13)/2)', dict(rho='10/3')),
  t(r'Gerade quadratische Pyramide mit Grundkante \(24\,\text{cm}\) und Höhe \(9\,\text{cm}\): Radius der Inkugel', r'\(4\,\text{cm}\)', r'Die Kugel berührt die Seitenflächen auf den Seitenhöhen. Der Schnitt geht darum durch die Mitten zweier gegenüberliegender Grundkanten, \(h_s = \sqrt{9^2 + 12^2} = 15\,\text{cm}\):' + dreieck_kreis('pyramide') + r'\[ \frac{\rho}{9 - \rho} = \frac{12}{15} \]\[ 15\rho = 108 - 12\rho \]\[ \rho = 4 \]Kontrolle: Verbindet man den Mittelpunkt der Kugel mit allen Ecken, zerfällt der Körper in Pyramiden mit der Höhe \(\rho\), also ist \(V = \frac{1}{3} O \rho\). Mit \(V = 1728\,\text{cm}^3\) und \(O = 576 + 720 = 1296\,\text{cm}^2\) stimmt es:\[ \frac{1}{3} \cdot 1296 \cdot 4 = 1728 \]', '3*(1/3*576*9)/(576 + 2*24*sqrt(81 + 144))', dict(rho='4', h_s='15', V='1728', O='1296')),
  t(r'Kegel mit Radius \(12\,\text{cm}\) und Höhe \(18\,\text{cm}\): Radius der Umkugel', r'\(13\,\text{cm}\)', r'Der Mittelpunkt liegt auf der Höhe, von der Spitze um \(R\) entfernt. Bis zum Grundkreis bleiben \(18 - R\):' + dreieck_kreis('um') + r'\[ R^2 = (18 - R)^2 + 12^2 \]\[ R^2 = 324 - 36R + R^2 + 144 \]\[ 36R = 468 \]\[ R = 13 \]', '(12**2 + 18**2)/(2*18)', dict(R='13')),
 ]),

 dict(id='k31', kompetenz='4.2-2', stufe='kern', titel='Knapp verpackt', rechner=True, bereich=(11, 30), lernen='p13', bild=b_huelle(), lang=True,
  auftrag=r'Eine Kugel mit dem Radius \(5\,\text{cm}\) kommt in eine kegelförmige Schachtel. Sie berührt den Boden und ringsum den Mantel. Die Schachtel kann schlank und hoch sein oder breit und niedrig, ihre Höhe ist \(h\).', teile=[
  t(r'Bestimme das Volumen \(V(h)\) der Schachtel und den Bereich, in dem \(h\) liegen kann.', r'\(\displaystyle V(h) = \frac{25\pi h^2}{3(h - 10)}\) für \(h \gt 10\)', r'Im Schnitt durch die Achse ist \(R\) der Radius des Grundkreises:' + b_huelle(True) + r'Das kleine rechtwinklige Dreieck an der Spitze ist dem grossen ähnlich. Gegenkathete durch Hypotenuse:\[ \frac{5}{h - 5} = \frac{R}{\sqrt{R^2 + h^2}} \]Quadrieren und mit beiden Nennern multiplizieren:\[ 25(R^2 + h^2) = R^2(h - 5)^2 \]\[ 25h^2 = R^2(h^2 - 10h) \]\[ R^2 = \frac{25h}{h - 10} \]\[ V(h) = \frac{1}{3}\pi R^2 h \]\[ V(h) = \frac{25\pi h^2}{3(h - 10)} \]Die Schachtel muss höher sein als die Kugel, darum ist \(h \gt 10\).', "(1/3*pi*(h*tan(asin(5/(h - 5))))**2*h, bereich('h > 2*5', 'h'))", dict(R='sqrt(25*h/(h - 10))', V='lambda h: 25*pi*h**2/(3*(h - 10))')),
  t(r'Für welche Höhe ist das Volumen der Schachtel am kleinsten, und wie gross ist es dann? Gib beides auf eine Dezimale an.', r'\(h = 20.0\,\text{cm}\), \(V \approx 1047.2\,\text{cm}^3\)', TAB + r' Hier ist \(x\) die Höhe:\[ f(x) = \frac{25\pi x^2}{3(x - 10)} \]Step \(1\), der kleinste Wert steht bei \(20\):\[ f(19) \approx 1050.11 \]\[ f(20) \approx 1047.20 \]\[ f(21) \approx 1049.58 \]Start \(19.8\), Step \(0.1\):\[ f(19.9) \approx 1047.22 \]\[ f(20.0) \approx 1047.20 \]\[ f(20.1) \approx 1047.22 \]Links und rechts von \(20\) sind die Werte grösser. Die Kugel füllt dann genau die Hälfte der Schachtel, denn sie hat \(\frac{500\pi}{3} \approx 523.6\,\text{cm}^3\).', '(tief(lambda h: 1/3*pi*(h*tan(asin(5/(h - 5))))**2*h, 10.5, 60, True), tief(lambda h: 1/3*pi*(h*tan(asin(5/(h - 5))))**2*h, 10.5, 60))', dict(f='lambda x: 25*pi*x**2/(3*(x - 10))')),
 ]),

 dict(id='k24', kompetenz='4.2-2', stufe='kern', titel='Ein Liter mit wenig Blech', rechner=True, lernen='p3', lang=True,
  auftrag=r'Ein zylindrisches Gefäss ohne Deckel soll genau einen Liter fassen. \(r\) ist sein Radius in Zentimeter. Die Dicke des Blechs spielt keine Rolle.', teile=[
  t(r'Bestimme den Blechbedarf \(A(r)\) in Quadratzentimeter als Funktion von \(r\).', r'\(A(r) = \pi r^2 + \frac{2000}{r}\)', r'Ein Liter sind \(1000\,\text{cm}^3\). Damit wird die Höhe durch \(r\) ausgedrückt:\[ \pi r^2 h = 1000 \]\[ h = \frac{1000}{\pi r^2} \]Boden und Mantel, kein Deckel:\[ A(r) = \pi r^2 + 2\pi r \cdot \frac{1000}{\pi r^2} \]\[ A(r) = \pi r^2 + \frac{2000}{r} \]', 'pi*r**2 + 2*pi*r*(1000/(pi*r**2))', dict(h='1000/(pi*r**2)', A='lambda r: pi*r**2 + 2000/r')),
  t('Für welchen Radius braucht es am wenigsten Blech, und wie viel ist es? Gib beides auf eine Dezimale an.', r'\(r \approx 6.8\,\text{cm}\), \(A \approx 439.4\,\text{cm}^2\)', TAB + r' Hier ist \(x\) der Radius:\[ f(x) = \pi x^2 + \frac{2000}{x} \]Step \(1\): Der kleinste Wert steht bei \(7\).\[ f(6) \approx 446.43 \]\[ f(7) \approx 439.65 \]\[ f(8) \approx 451.06 \]Start \(6.5\), Step \(0.1\): Der kleinste Wert steht bei \(6.8\).\[ f(6.7) \approx 439.53 \]\[ f(6.8) \approx 439.38 \]\[ f(6.9) \approx 439.43 \]Mit Step \(0.01\) steht der kleinste Wert bei \(6.83\), gerundet bleibt es bei \(6.8\). Rund um den besten Radius ändert sich der Blechbedarf kaum.', '(tief(lambda r: pi*r**2 + 2000/r, 1, 20, True), tief(lambda r: pi*r**2 + 2000/r, 1, 20))', dict(f='lambda x: pi*x**2 + 2000/x')),
  t(r'Es stehen höchstens \(500\,\text{cm}^2\) Blech zur Verfügung. Zwischen welchen Grenzen muss der Radius liegen? Gib sie auf eine Dezimale so an, dass das Blech sicher reicht.', r'\(4.7\,\text{cm}\) bis \(9.6\,\text{cm}\)', r'Gesucht ist, wo \(f(x)\) den Wert \(500\) erreicht. Links von \(6.8\) fallen die Werte, rechts davon steigen sie, also gibt es zwei Stellen.\[ f(4) \approx 550.27 \]\[ f(5) \approx 478.54 \]\[ f(9) \approx 476.69 \]\[ f(10) \approx 514.16 \]Genauer mit Step \(0.05\):\[ f(4.60) \approx 501.26 \]\[ f(4.65) \approx 498.04 \]\[ f(9.65) \approx 499.81 \]\[ f(9.70) \approx 501.78 \]Zwischen diesen Stellen reicht das Blech. Die untere Grenze wird aufgerundet, die obere abgerundet, sonst wäre der Bedarf zu gross:\[ f(4.7) \approx 494.93 \]\[ f(9.6) \approx 497.86 \]', '(min(k/10 for k in range(10, 200) if pi*k*k/100 + 20000/k <= 500), max(k/10 for k in range(10, 200) if pi*k*k/100 + 20000/k <= 500))', dict(f='lambda x: pi*x**2 + 2000/x')),
 ]),

 dict(id='k25', kompetenz='4.2-2', stufe='kern', titel='Rechteck unten, Kante oben', rechner=False, lernen='p13', bild=b_walm(), lang=True,
  auftrag='Die Grundfläche ist ein Rechteck, die obere Kante liegt parallel dazu genau über der Mitte. Rechne exakt.', teile=[
  t('Volumen des Körpers', r'\(V = 136\,\text{m}^3\)', r'Zwei vertikale Schnitte durch die Enden der oberen Kante zerlegen den Körper:' + b_walm(True) + r'In der Mitte liegt ein Prisma. Seine Grundfläche ist ein Dreieck mit \(8\,\text{m}\) und \(3\,\text{m}\), seine Länge \(6\,\text{m}\):\[ \frac{8 \cdot 3}{2} \cdot 6 = 72 \]Die beiden äusseren Teile geben zusammen eine Pyramide. Ihre Grundfläche ist \(8\,\text{m}\) breit und \(14 - 6 = 8\,\text{m}\) lang:\[ \frac{1}{3} \cdot 8 \cdot 8 \cdot 3 = 64 \]\[ V = 72 + 64 = 136 \]', '1/2*8*3*6 + 1/3*8*(14 - 6)*3', dict(V='136')),
  t('Gesamte Fläche der vier geneigten Flächen', r'\(M = 140\,\text{m}^2\)', r'Trapeze: Stützdreieck aus der Höhe \(3\,\text{m}\) und der halben Breite \(4\,\text{m}\).\[ \sqrt{3^2 + 4^2} = 5 \]\[ 2 \cdot \frac{14 + 6}{2} \cdot 5 = 100 \]Dreiecke: Die obere Kante ist an jedem Ende um \(\frac{14 - 6}{2} = 4\,\text{m}\) zurückversetzt, auch hier ist die Seitenhöhe \(5\,\text{m}\).\[ 2 \cdot \frac{8 \cdot 5}{2} = 40 \]\[ M = 100 + 40 = 140 \]', '(14 + 6)*sqrt(9 + 16) + 8*sqrt(9 + 16)', dict(M='140')),
 ]),
 # ══ 4.2-2 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v2', kompetenz='4.2-2', stufe='vertiefung', titel='Straff um den Kegel', rechner=True, lernen='p6', bild=b_faden(), lang=True,
  auftrag=r'Ein Kegel hat den Radius \(3\,\text{cm}\) und die Mantellinie \(12\,\text{cm}\). Ein Faden läuft vom Punkt \(A\) am Grundkreis einmal um den Mantel und zurück zu \(A\). Er ist straff gespannt. Berechne auf zwei Dezimalen.', teile=[
  t('Wie lang ist der Faden?', r'\(16.97\,\text{cm}\)', r'Straff heisst: Auf dem abgewickelten Mantel ist der Weg eine gerade Strecke. Der Mantel ist ein Kreissektor mit dem Radius \(12\,\text{cm}\). Sein Zentriwinkel:\[ \alpha = \frac{3}{12} \cdot 360^\circ = 90^\circ \]' + b_abwicklung() + r'Der Faden ist die Sehne, hier die Hypotenuse eines rechtwinkligen Dreiecks:\[ \sqrt{12^2 + 12^2} = 12\sqrt{2} \approx 16.97 \]Rund um den Grundkreis wären es \(6\pi \approx 18.85\,\text{cm}\).', '2*12*sind(3/12*360/2)', dict(alpha='pi/2')),
  t('Wie nahe kommt der Faden der Spitze, auf dem Mantel gemessen?', r'\(8.49\,\text{cm}\)', r'Der kürzeste Abstand ist das Lot von der Spitze auf die Sehne:' + b_abwicklung(True) + r'Es halbiert den rechten Winkel:\[ d = 12 \cdot \cos(45^\circ) \approx 8.49 \]', '12*cosd(3/12*360/2)', dict(d='12/sqrt(2)')),
 ]),

 dict(id='v3', kompetenz='4.2-2', stufe='vertiefung', titel='Aus Kugeln geschnitten', rechner=False, lernen='p12', bild=b_kugelschnitte(), lang=True,
  auftrag=r'Bestimme das Volumen des farbigen Körpers. Rechne exakt mit \(\pi\).', teile=[
  t(r'Bild A: Die Kugel hat den Radius \(25\,\text{cm}\). Die beiden Ebenen liegen \(7\,\text{cm}\) und \(15\,\text{cm}\) über dem Mittelpunkt \(M\).', r'\(V = \frac{11\,968\pi}{3}\,\text{cm}^3\)', r'Die Scheibe ist die Differenz zweier Segmente. Ihre Höhen sind \(25 - 7 = 18\) und \(25 - 15 = 10\):\[ V_1 = \frac{\pi \cdot 18^2}{3}(75 - 18) \]\[ V_1 = 108\pi \cdot 57 = 6156\pi \]\[ V_2 = \frac{\pi \cdot 10^2}{3}(75 - 10) = \frac{6500\pi}{3} \]\[ V = 6156\pi - \frac{6500\pi}{3} \]\[ V = \frac{18\,468\pi - 6500\pi}{3} = \frac{11\,968\pi}{3} \]', 'pi*(625*(15 - 7) - (15**3 - 7**3)/3)', dict(V_1='6156*pi', V_2='6500*pi/3')),
  t(r'Bild B: Zwei Kugeln mit dem Radius \(15\,\text{cm}\) durchdringen sich, ihre Mittelpunkte sind \(18\,\text{cm}\) voneinander entfernt. Volumen des ganzen Körpers', r'\(V = 8064\pi\,\text{cm}^3\)', r'Der Schnittkreis liegt in der Mitte, \(9\,\text{cm}\) von jedem Mittelpunkt entfernt. Jeder Kugel fehlt dort ein Segment mit der Höhe \(15 - 9 = 6\,\text{cm}\):\[ \frac{\pi \cdot 6^2}{3}(45 - 6) = 468\pi \]Ganze Kugel:\[ \frac{4}{3}\pi \cdot 15^3 = 4500\pi \]\[ V = 2 \cdot (4500\pi - 468\pi) = 8064\pi \]', '2*pi*(15**2*(15 + 9) - (15**3 + 9**3)/3)'),
  t(r'Bild C: Eine Linse ist aussen \(16\,\text{cm}\) breit. Ihre beiden Seiten gehören zu Kugeln mit dem Radius \(17\,\text{cm}\).', r'\(V = \frac{392\pi}{3}\,\text{cm}^3\)', r'Die Linse besteht aus zwei gleichen Segmenten mit \(r_s = 8\,\text{cm}\). Abstand der Schnittebene vom Mittelpunkt der Kugel:\[ \sqrt{17^2 - 8^2} = 15 \]\[ h = 17 - 15 = 2 \]\[ V = 2 \cdot \frac{\pi \cdot 2^2}{3}(51 - 2) = \frac{392\pi}{3} \]', '2*pi*(17 - sqrt(289 - 64))**2/3*(51 - (17 - sqrt(289 - 64)))', dict(r_s='8', h='2')),
 ]),

 dict(id='v4', kompetenz='4.2-2', stufe='vertiefung', titel='Im Würfel', rechner=False, lernen='p13', bild=b_loecher(), lang=True,
  auftrag=r'Der Würfel hat die Kante \(a\). Rechne in Abhängigkeit von \(a\) und lass Wurzeln stehen.', teile=[
  t(r'Körper A: Drei quadratische Löcher mit der Seite \(\frac{a}{3}\) führen durch die Mitten gegenüberliegender Flächen und kreuzen sich in der Mitte. Volumen und ganze Oberfläche', r'\(\displaystyle V = \frac{20a^3}{27}\), \(O = 8a^2\)', r'Man denkt sich den Würfel aus \(27\) kleinen Würfeln mit der Kante \(\frac{a}{3}\). Es fehlen sechs in den Flächenmitten und der eine in der Mitte:\[ V = (27 - 7) \cdot \frac{a^3}{27} = \frac{20a^3}{27} \]Aussen bleiben von jeder der sechs Flächen acht kleine Quadrate. Innen hat jeder der sechs fehlenden Würfel vier Wände, zur Mitte hin ist er offen:\[ (6 \cdot 8 + 6 \cdot 4) \cdot \frac{a^2}{9} = 72 \cdot \frac{a^2}{9} \]\[ O = 8a^2 \]', '(a**3 - 3*(a/3)**2*a + 2*(a/3)**3, 6*(a**2 - (a/3)**2) + 6*4*(a/3)**2)', dict(V='20*a**3/27', O='8*a**2')),
  t('Körper B: Die Ecken sind die Mittelpunkte der sechs Würfelflächen. Volumen, Oberfläche und Radius \\(\\rho\\) der Inkugel', r'\(\displaystyle V = \frac{a^3}{6}\), \(O = a^2\sqrt{3}\), \(\displaystyle \rho = \frac{a\sqrt{3}}{6}\)', r'Der Körper besteht aus zwei Pyramiden mit gemeinsamer Grundfläche. Diese ist ein Quadrat mit der Diagonale \(a\), also mit dem Inhalt \(\frac{a^2}{2}\). Jede Pyramide ist \(\frac{a}{2}\) hoch:\[ V = 2 \cdot \frac{1}{3} \cdot \frac{a^2}{2} \cdot \frac{a}{2} = \frac{a^3}{6} \]Die Oberfläche besteht aus acht gleichseitigen Dreiecken mit der Seite \(\frac{a\sqrt{2}}{2}\):\[ O = 8 \cdot \frac{a^2}{2} \cdot \frac{\sqrt{3}}{4} = a^2\sqrt{3} \]Vom Mittelpunkt aus zerfällt der Körper in acht Pyramiden mit der Höhe \(\rho\), darum gilt \(V = \frac{1}{3} O \rho\):\[ \rho = \frac{3V}{O} = \frac{a^3}{2} : \left(a^2\sqrt{3}\right) = \frac{a}{2\sqrt{3}} = \frac{a\sqrt{3}}{6} \]', '((a/sqrt(2))**3*sqrt(2)/3, 8*1/2*(a/sqrt(2))**2*sind(60), (a/2)/sqrt(3))', dict(V='a**3/6', O='a**2*sqrt(3)', rho='a/(2*sqrt(3))')),
 ]),

 dict(id='v5', kompetenz='4.2-2', stufe='vertiefung', titel='Eingeklemmt', rechner=False, lernen='p8', bild=b_stumpfkugel(), lang=True,
  auftrag='Eine Kugel berührt den Boden, den Deckel und ringsum den Mantel eines Kegelstumpfs. Rechne exakt.', teile=[
  t(r'Das Bild zeigt den Fall \(R = 9\,\text{cm}\) und \(r = 4\,\text{cm}\). Radius \(\rho\) der Kugel', r'\(\rho = 6\,\text{cm}\)', r'Im Schnitt durch die Achse sind die Strecken von einer Ecke zu ihren beiden Berührpunkten gleich lang. Unten sind es \(9\,\text{cm}\), oben \(4\,\text{cm}\):' + b_stumpfkugel(True) + r'\[ m = 9 + 4 = 13 \]Stützdreieck mit der Differenz der Radien:\[ h = \sqrt{13^2 - 5^2} = 12 \]Die Kugel ist so hoch wie der Kegelstumpf, also \(\rho = \frac{12}{2} = 6\).', 'sqrt((9 + 4)**2 - (9 - 4)**2)/2', dict(R='9', r='4', m='13', h='12', rho='6')),
  t(r'Bestimme \(\rho\) allgemein in Abhängigkeit von \(R\) und \(r\).', r'\(\rho = \sqrt{Rr}\)', r'Wie vorher ist \(m = R + r\). Die Höhe ist \(2\rho\):\[ (2\rho)^2 = (R + r)^2 - (R - r)^2 \]\[ 4\rho^2 = R^2 + 2Rr + r^2 - R^2 + 2Rr - r^2 \]\[ 4\rho^2 = 4Rr \]\[ \rho = \sqrt{Rr} \]Kontrolle mit den Zahlen von vorher: \(\sqrt{9 \cdot 4} = 6\).', 'sqrt((R + r)**2 - (R - r)**2)/2', dict(rho='sqrt(R*r)', m='R + r')),
 ]),

 dict(id='z1', kompetenz='4.2-2', stufe='zusatz', titel='Drei gleiche Flächen', rechner=False, lernen='p12', bild=b_dreizonen(), lang=True,
  auftrag=r'Zwei parallele Ebenen schneiden eine Kugel mit dem Radius \(r\). Sie liegen auf verschiedenen Seiten des Mittelpunkts \(M\), beide im Abstand \(d\). Rechne exakt.', teile=[
  t(r'Die Ebenen zerlegen die gewölbte Fläche in drei gleich grosse Teile. Abstand \(d\) in Abhängigkeit von \(r\)', r'\(\displaystyle d = \frac{r}{3}\)', r'Jede Kappe ist ein Drittel der Kugelfläche. Ihre Höhe ist \(h\):\[ 2\pi r h = \frac{4\pi r^2}{3} \]\[ h = \frac{2r}{3} \]\[ d = r - h = \frac{r}{3} \]Der Durchmesser \(2r\) wird also in drei gleich lange Stücke geteilt.', 'r - 4*pi*r**2/3/(2*pi*r)', dict(h='2*r/3', d='r/3')),
  t('In welchem Verhältnis stehen dann die drei Volumen, von oben nach unten?', r'\(7 : 13 : 7\)', r'Volumen eines Segments mit \(h = \frac{2r}{3}\):\[ \frac{\pi}{3}\left(\frac{2r}{3}\right)^2\left(3r - \frac{2r}{3}\right) = \frac{28\pi r^3}{81} \]Ganze Kugel:\[ \frac{4\pi r^3}{3} = \frac{108\pi r^3}{81} \]Für die Scheibe in der Mitte bleiben \(108 - 2 \cdot 28 = 52\) Teile. Das Verhältnis \(28 : 52 : 28\) kürzt man mit \(4\).', "'7 : 13 : 7' and (lambda s, k: (s/k)/((108 - 2*s)/k)/(s/k))(81/3*(2/3)**2*(3 - 2/3), 4)", dict(h='2*r/3')),
 ]),

 # ══ 4.2-3 Ähnlichkeit: Kern ═══════════════════════════════════════════════════════════════════════
 dict(id='k26', kompetenz='4.2-3', stufe='kern', titel='Gleiche Form, andere Grösse', rechner=False, lernen='p9', lang=True,
  auftrag='Die beiden Körper sind jeweils ähnlich. Rechne exakt.', teile=[
  t('Die Höhen verhalten sich wie \\(3 : 5\\). Verhältnis der Oberflächen, Verhältnis der Volumen', r'Oberflächen \(9 : 25\), Volumen \(27 : 125\)', r'Flächen wachsen mit dem Quadrat, Volumen mit der dritten Potenz des Streckfaktors:\[ 3^2 : 5^2 = 9 : 25 \]\[ 3^3 : 5^3 = 27 : 125 \]', '((3/5)**2, (3/5)**3)'),
  t('Die Volumen verhalten sich wie \\(64 : 343\\). Verhältnis der Oberflächen', r'\(16 : 49\)', r'Zuerst zurück zu den Längen, mit der dritten Wurzel:\[ \sqrt[3]{64} : \sqrt[3]{343} = 4 : 7 \]Dann quadrieren:\[ 4^2 : 7^2 = 16 : 49 \]', '(64/343)**(2/3)'),
  t(r'Die Oberfläche des grösseren Körpers ist um \(21\,\%\) grösser. Um wie viele Prozent ist sein Volumen grösser?', r'\(33.1\,\%\)', r'\[ k^2 = 1.21 \]\[ k = 1.1 \]\[ k^3 = 1.1^3 = 1.331 \]Das Volumen ist um \(33.1\,\%\) grösser.', '1.21**1.5 - 1', dict(k='1.1')),
  t(r'Die Oberfläche des grossen Körpers ist \(2.25\)-mal so gross wie die des kleinen. Sein Volumen ist um \(95\,\text{cm}^3\) grösser. Beide Volumen', r'\(40\,\text{cm}^3\) und \(135\,\text{cm}^3\)', r'\[ k = \sqrt{2.25} = 1.5 \]\[ k^3 = 3.375 \]Ist \(V\) das kleine Volumen, so hat der grosse Körper \(3.375V\). Der Unterschied ist \(2.375V\):\[ 2.375 \cdot V = 95 \]\[ V = 40 \]\[ 40 + 95 = 135 \]', '(95/(2.25**1.5 - 1), 95/(2.25**1.5 - 1) + 95)', dict(k='1.5', V='40')),
 ]),

 dict(id='k27', kompetenz='4.2-3', stufe='kern', titel='Vergrössert?', rechner=False, lernen='p9',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t('Verdoppelt man beim Zylinder den Radius und die Höhe, so verdoppelt sich das Volumen.', 'Falsch', r'Alle Längen verdoppeln sich, der neue Zylinder ist dem alten ähnlich mit \(k = 2\). Das Volumen wird mit \(2^3 = 8\) multipliziert.', 'gleich(pi*(2*r)**2*(2*h), 2*pi*r**2*h)', dict(k='2')),
  t('Verdoppelt man beim Kegel nur den Radius, so vervierfacht sich das Volumen.', 'Richtig', r'Der neue Kegel ist dem alten nicht ähnlich, darum hilft \(k^3\) nicht. In der Formel wird nur der Radius quadriert:\[ \frac{1}{3}\pi(2r)^2 h = 4 \cdot \frac{1}{3}\pi r^2 h \]', 'gleich(1/3*pi*(2*r)**2*h, 4/3*pi*r**2*h)'),
  t(r'Ein Quader mit den Kanten \(2\), \(3\) und \(4\) ist ähnlich zu einem Quader mit den Kanten \(4\), \(5\) und \(6\).', 'Falsch', r'Bei ähnlichen Körpern haben alle entsprechenden Längen dasselbe Verhältnis. Hier sind es \(\frac{4}{2} = 2\), aber \(\frac{5}{3}\) und \(\frac{6}{4} = \frac{3}{2}\). Überall gleich viel addieren ist keine Streckung.', '4/2 == 5/3 == 6/4'),
  t(r'Ein massives Modell im Massstab \(1 : 5\) aus demselben Material wiegt weniger als ein Hundertstel des Originals.', 'Richtig', r'Bei gleichem Material verhält sich die Masse wie das Volumen:\[ k^3 = \left(\frac{1}{5}\right)^3 = \frac{1}{125} \]Das ist weniger als \(\frac{1}{100}\).', '(1/5)**3 < 1/100', dict(k='1/5')),
 ]),

 dict(id='k28', kompetenz='4.2-3', stufe='kern', titel='Parallel geschnitten', rechner=False, lernen='p9', bild=b_schnittpyramide(), lang=True,
  auftrag=r'Eine Pyramide mit der Höhe \(h\) wird parallel zur Grundfläche geschnitten. Die Schnittfläche hat den Abstand \(x\) von der Spitze. Rechne exakt.', teile=[
  t(r'Die Grundfläche misst \(108\,\text{cm}^2\), die Schnittfläche \(48\,\text{cm}^2\), und der Stumpf ist \(5\,\text{cm}\) hoch. Höhe \(h\) der ganzen Pyramide und Volumen \(V\) des Stumpfs', r'\(h = 15\,\text{cm}\), \(V = 380\,\text{cm}^3\)', r'Ähnlich sind die Spitze und die ganze Pyramide:\[ k^2 = \frac{48}{108} = \frac{4}{9} \]\[ k = \frac{2}{3} \]Die Spitze nimmt zwei Drittel der Höhe ein, der Stumpf das letzte Drittel:\[ \frac{h}{3} = 5 \]\[ h = 15 \]Ganze Pyramide minus Spitze, diese ist \(10\,\text{cm}\) hoch:\[ V = \frac{1}{3} \cdot 108 \cdot 15 - \frac{1}{3} \cdot 48 \cdot 10 \]\[ V = 540 - 160 = 380 \]', '(5/(1 - sqrt(48/108)), 5/3*(108 + sqrt(108*48) + 48))', dict(k='2/3', h='15', V='380')),
  t(r'Die Schnittfläche ist halb so gross wie die Grundfläche. Abstand \(x\) in Abhängigkeit von \(h\) und Anteil der Spitze am ganzen Volumen', r'\(\displaystyle x = \frac{h\sqrt{2}}{2}\), Anteil \(\frac{\sqrt{2}}{4}\)', r'\[ k^2 = \frac{1}{2} \]\[ k = \frac{1}{\sqrt{2}} = \frac{\sqrt{2}}{2} \]\[ x = k \cdot h = \frac{h\sqrt{2}}{2} \]Volumenanteil:\[ k^3 = \left(\frac{\sqrt{2}}{2}\right)^3 = \frac{2\sqrt{2}}{8} = \frac{\sqrt{2}}{4} \]Die Spitze hat also nur etwa \(35\,\%\) des Volumens.', '(h*sqrt(1/2), (1/2)**(3/2))', dict(k='sqrt(1/2)', x='h*sqrt(1/2)')),
  t(r'Die Spitze hat das Volumen \(54\,\text{cm}^3\), der Stumpf \(74\,\text{cm}^3\), und die Grundfläche misst \(32\,\text{cm}^2\). Höhe \(h\) der ganzen Pyramide und Abstand \(x\)', r'\(h = 12\,\text{cm}\), \(x = 9\,\text{cm}\)', r'Die ganze Pyramide hat \(54 + 74 = 128\,\text{cm}^3\):\[ \frac{1}{3} \cdot 32 \cdot h = 128 \]\[ h = 12 \]Ähnlich sind die Spitze und die ganze Pyramide, nicht Spitze und Stumpf:\[ k^3 = \frac{54}{128} = \frac{27}{64} \]\[ k = \frac{3}{4} \]\[ x = \frac{3}{4} \cdot 12 = 9 \]', '(3*(54 + 74)/32, 3*(54 + 74)/32*(54/(54 + 74))**(1/3))', dict(h='12', x='9', k='3/4')),
 ]),

 dict(id='k29', kompetenz='4.2-3', stufe='kern', titel='Auf der Spitze', rechner=True, lernen='p9', bild=b_gefaess(), lang=True,
  auftrag=r'Ein kegelförmiges Gefäss ist \(20\,\text{cm}\) hoch und fasst randvoll \(750\,\text{ml}\). Es steht auf der Spitze und enthält \(300\,\text{ml}\) Wasser. Den Radius kennt man nicht. Berechne auf zwei Dezimalen.', teile=[
  t('Wie viele Prozent der Innenwand sind nass?', r'\(54.29\,\%\)', r'Wasser und Gefäss sind ähnliche Kegel:\[ k^3 = \frac{300}{750} = 0.4 \]\[ k = \sqrt[3]{0.4} \approx 0.7368 \]Die Innenwand ist ein Kegelmantel. Flächen verhalten sich wie \(k^2\):\[ k^2 \approx 0.5429 \][[0.4^(2÷3)|0.5428835233]]', '(300/750)**(2/3)', dict(k='0.4**(1/3)')),
  t('Man verschliesst das Gefäss und stellt es auf den Kreis, die Spitze nach oben. Wie hoch steht das Wasser jetzt?', r'\(3.13\,\text{cm}\)', r'Jetzt ist der leere Raum oben ein Kegel, der dem ganzen ähnlich ist. Er fasst \(750 - 300 = 450\,\text{ml}\):' + b_gefaess(True) + r'\[ k = \sqrt[3]{\frac{450}{750}} = \sqrt[3]{0.6} \]Ganze Höhe minus Höhe des leeren Raums:\[ 20 - 20 \cdot \sqrt[3]{0.6} \approx 3.13 \][[20-20×0.6^(1÷3)|3.131346694]]', '20 - 20*(1 - 300/750)**(1/3)', dict(k='0.6**(1/3)')),
 ]),

 dict(id='k30', kompetenz='4.2-3', stufe='kern', titel='Kugel im Trichter', rechner=True, lernen='p9', bild=b_trichterkugel(), lang=True,
  auftrag=r'Ein kegelförmiger Trichter mit dem Öffnungswinkel \(90^\circ\) ist unten verschlossen und enthält Wasser. Eine Kugel mit dem Radius \(2\,\text{cm}\) wird hineingelegt und berührt den Trichter ringsum. Danach reicht das Wasser wie im Bild genau bis zu ihrem höchsten Punkt.', teile=[
  t('Wie hoch stand das Wasser vorher? Runde auf zwei Dezimalen.', r'\(4.32\,\text{cm}\)', r'Der halbe Öffnungswinkel ist \(45^\circ\), darum ist der Radius der Wasserfläche immer gleich der Höhe. Bis zur Höhe \(x\) fasst der Trichter\[ \frac{1}{3}\pi x^2 \cdot x = \frac{\pi x^3}{3} \]Jetzt die Lage der Kugel. Ihr Radius steht senkrecht auf der Mantellinie. Im rechtwinkligen Dreieck aus Spitze, Berührpunkt und Mittelpunkt ist der Winkel an der Spitze \(45^\circ\):' + b_trichterkugel(True) + r'Der Mittelpunkt liegt also um\[ \frac{2}{\sin(45^\circ)} = 2\sqrt{2} \]über der Spitze. Der höchste Punkt der Kugel liegt in der Höhe \(2\sqrt{2} + 2 \approx 4.828\).<br>Vom Kegel bis zu dieser Höhe zieht man die Kugel ab. Es bleibt das Wasser, das vorher bis zur Höhe \(x\) stand:\[ \frac{\pi x^3}{3} = \frac{\pi(2\sqrt{2} + 2)^3}{3} - \frac{32\pi}{3} \]\[ x = \sqrt[3]{(2\sqrt{2} + 2)^3 - 32} \]\[ x \approx 4.32 \][[((2√(2)+2)^3-32)^(1÷3)|4.319052692]]', '((2/sind(45) + 2)**3 - 32)**(1/3)', dict(x='((2*sqrt(2) + 2)**3 - 32)**(1/3)')),
 ]),

 # ══ 4.2-3 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v6', kompetenz='4.2-3', stufe='vertiefung', titel='In drei Teile', rechner=True, lernen='p9', bild=b_dreischichten(), lang=True,
  auftrag='Ein Kegel wird durch zwei Schnitte parallel zur Grundfläche in drei Teile zerlegt, von der Spitze her gezählt.', teile=[
  t('Die drei Teile sind gleich hoch, wie im Bild. Verhältnis der drei Volumen und Verhältnis der drei Mantelflächen, je Teil 1 zu Teil 2 zu Teil 3', r'Volumen \(1 : 7 : 19\), Mantelflächen \(1 : 3 : 5\)', r'Von der Spitze aus gibt es drei ähnliche Kegel. Ihre Höhen verhalten sich wie \(1 : 2 : 3\).<br>Ihre Volumen wie \(1 : 8 : 27\). Die Teile sind Differenzen davon:\[ 1 : (8 - 1) : (27 - 8) = 1 : 7 : 19 \]Ihre Mantelflächen verhalten sich wie \(1 : 4 : 9\):\[ 1 : (4 - 1) : (9 - 4) = 1 : 3 : 5 \]', "('1 : 7 : 19' and 1/(2**3 - 1)/(3**3 - 2**3), 1/(2**2 - 1)/(3**2 - 2**2))"),
  t(r'Jetzt sollen die drei Teile gleich viel Volumen haben. In welchen Abständen von der Spitze liegen die Schnitte? Gib sie im Verhältnis zur Höhe \(h\) an, auf drei Dezimalen.', r'\(\frac{x_1}{h} \approx 0.693\), \(\frac{x_2}{h} \approx 0.874\)', r'Bis zum ersten Schnitt ist es ein Drittel des Volumens, bis zum zweiten sind es zwei Drittel:\[ \left(\frac{x_1}{h}\right)^3 = \frac{1}{3} \]\[ \frac{x_1}{h} = \sqrt[3]{\frac{1}{3}} \approx 0.693 \][[(1÷3)^(1÷3)|0.6933612744]]<br>\[ \left(\frac{x_2}{h}\right)^3 = \frac{2}{3} \]\[ \frac{x_2}{h} = \sqrt[3]{\frac{2}{3}} \approx 0.874 \][[(2÷3)^(1÷3)|0.8735804647]]', '((1/3)**(1/3), (2/3)**(1/3))', dict(x_1='h*(1/3)**(1/3)', x_2='h*(2/3)**(1/3)')),
 ]),

 dict(id='z2', kompetenz='4.2-3', stufe='zusatz', titel='Woher die Stumpfformeln kommen', rechner=False, lernen='p8', lang=True,
  auftrag=r'Ein Kegelstumpf hat die Radien \(R\) unten und \(r\) oben, die Höhe \(h\) und die Mantellinie \(m\). Er entsteht, wenn man von einem ganzen Kegel die Spitze abschneidet. Verwende nur die Formeln für den Kegel und die Ähnlichkeit.', teile=[
  t(r'Leite die Formel für das Volumen \(V\) her.', r'\(V = \frac{\pi h}{3}\left(R^2 + Rr + r^2\right)\)', r'Die abgeschnittene Spitze hat die Höhe \(x\). Sie ist dem ganzen Kegel ähnlich:\[ \frac{x}{r} = \frac{x + h}{R} \]\[ Rx = rx + rh \]\[ x = \frac{rh}{R - r} \]Der ganze Kegel hat die Höhe\[ x + h = \frac{rh + Rh - rh}{R - r} = \frac{Rh}{R - r} \]Ganzer Kegel minus Spitze:\[ V = \frac{\pi}{3}\left(R^2 \cdot \frac{Rh}{R - r} - r^2 \cdot \frac{rh}{R - r}\right) \]\[ V = \frac{\pi h}{3} \cdot \frac{R^3 - r^3}{R - r} \]Mit \(R^3 - r^3 = (R - r)(R^2 + Rr + r^2)\) kürzt sich \(R - r\) weg.', 'pi/3*(R**2*(r*h/(R - r) + h) - r**2*r*h/(R - r))', dict(x='r*h/(R - r)', V='pi*h/3*(R**2 + R*r + r**2)')),
  t(r'Leite die Formel für die Mantelfläche \(M\) her.', r'\(M = \pi(R + r)m\)', r'Die Mantellinie der Spitze ist \(y\), die des ganzen Kegels \(y + m\). Wie vorher folgt aus der Ähnlichkeit:\[ y = \frac{rm}{R - r} \]\[ y + m = \frac{Rm}{R - r} \]Ganzer Mantel minus Mantel der Spitze:\[ M = \pi R \cdot \frac{Rm}{R - r} - \pi r \cdot \frac{rm}{R - r} \]\[ M = \pi m \cdot \frac{R^2 - r^2}{R - r} \]Mit \(R^2 - r^2 = (R - r)(R + r)\) bleibt \(M = \pi(R + r)m\).', 'pi*R*(r*m/(R - r) + m) - pi*r*r*m/(R - r)', dict(y='r*m/(R - r)', M='pi*(R + r)*m')),
 ]),

 dict(id='z3', kompetenz='4.2-3', stufe='zusatz', titel='Kugel auf Kugel', rechner=False, lernen='p13', bild=b_zweikugeln(), lang=True,
  auftrag=r'Der Achsenschnitt eines Kegels ist ein gleichseitiges Dreieck. Im Kegel liegt eine Kugel mit Radius \(R\), die den Boden und den Mantel berührt. Darüber liegt eine kleinere mit Radius \(r\), sie berührt die erste Kugel und den Mantel. Rechne exakt.', teile=[
  t('Verhältnis \\(R : r\\)', r'\(R : r = 3 : 1\)', r'Im gleichseitigen Dreieck teilt der Mittelpunkt des Inkreises die Höhe im Verhältnis \(2 : 1\). Der Kegel ist also \(3R\) hoch, und die grosse Kugel reicht bis zur Höhe \(2R\).<br>Darüber bleibt ein kleiner Kegel mit der Höhe \(R\). Er ist dem ganzen ähnlich mit dem Faktor \(\frac{R}{3R} = \frac{1}{3}\). Die kleine Kugel liegt in ihm gleich wie die grosse im ganzen Kegel, darum gilt derselbe Faktor auch für die Radien.', '(1 + sind(30))/(1 - sind(30))', dict(R='3*r')),
  t('Welchen Anteil des Kegelvolumens füllt die grosse Kugel, welchen füllen beide zusammen?', r'Grosse Kugel \(\frac{4}{9}\), beide zusammen \(\frac{112}{243}\)', r'Der Kegel hat die Höhe \(3R\). Im gleichseitigen Dreieck mit der Seite \(s\) ist die Höhe \(\frac{s\sqrt{3}}{2}\), also\[ s = \frac{2 \cdot 3R}{\sqrt{3}} = 2R\sqrt{3} \]Der Grundkreis hat den Radius \(\frac{s}{2} = R\sqrt{3}\).\[ V = \frac{1}{3}\pi \cdot \left(R\sqrt{3}\right)^2 \cdot 3R = 3\pi R^3 \]Anteil der grossen Kugel:\[ \frac{4\pi R^3}{3} : \left(3\pi R^3\right) = \frac{4}{9} \]Die kleine Kugel hat \(\left(\frac{1}{3}\right)^3 = \frac{1}{27}\) des Volumens der grossen:\[ \frac{4}{9} \cdot \left(1 + \frac{1}{27}\right) = \frac{4}{9} \cdot \frac{28}{27} = \frac{112}{243} \]', '(4/3*pi/(1/3*pi*(3*tand(30))**2*3), 4/3*pi*(1 + 1/27)/(1/3*pi*(3*tand(30))**2*3))', dict(s='2*R*sqrt(3)', V='3*pi*R**3')),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.2-2', stufe='anwendung', niveau='einfach', titel='Mulde für Bauschutt', rechner=True, lernen='p2', bild=b_mulde(), lang=True,
  auftrag='Eine Mulde aus Stahlblech ist oben offen. Vorn und hinten ist sie ein gleichschenkliges Trapez, links und rechts steht das Blech schräg.', teile=[
  t(r'Wie viele Kubikmeter fasst die Mulde, wenn sie bis zum Rand gefüllt ist (auf zwei Dezimalen)? Wie viele Tonnen Bauschutt sind das (auf eine Dezimale)? Ein Kubikmeter wiegt \(1.5\,\text{t}\).', r'\(5.18\,\text{m}^3\), \(7.8\,\text{t}\)', r'Die Mulde ist ein liegendes Prisma. Seine Grundfläche ist das Trapez vorn:\[ G = \frac{3.4 + 2.0}{2} \cdot 1.2 = 3.24 \]\[ V = 3.24 \cdot 1.6 = 5.184 \]Masse:\[ 5.184 \cdot 1.5 \approx 7.8 \]', '((3.4 + 2)/2*1.2*1.6, (3.4 + 2)/2*1.2*1.6*1.5)', dict(G='3.24', V='5.184')),
  t('Wie viele Quadratmeter Blech braucht es? Runde auf eine Dezimale.', r'\(14.1\,\text{m}^2\)', r'Die schräge Kante \(s\) ist die Hypotenuse über der Tiefe \(1.2\,\text{m}\) und dem halben Unterschied der Parallelen:\[ \frac{3.4 - 2.0}{2} = 0.7 \]\[ s = \sqrt{1.2^2 + 0.7^2} \approx 1.389 \]Zwei Trapeze, der Boden und zwei schräge Rechtecke, kein Deckel:\[ 2 \cdot 3.24 + 2.0 \cdot 1.6 = 9.68 \]\[ 9.68 + 2 \cdot 1.6 \cdot s \approx 14.1 \][[9.68+3.2×√(1.2²+0.7²)|14.12558208]]', '2*(3.4 + 2)/2*1.2 + 2*1.6 + 2*1.6*sqrt(1.2**2 + 0.7**2)', dict(s='sqrt(1.93)')),
 ]),

 dict(id='a2', kompetenz='4.2-2, 4.2-3', stufe='anwendung', niveau='mittel', titel='Öl in Tröpfchen', rechner=False, lernen='p9', lang=True,
  auftrag=r'In einer Salatsauce sind \(5\,\text{ml}\) Öl in lauter gleiche Tröpfchen verteilt. Beim Rühren von Hand haben sie einen Durchmesser von \(2\,\text{mm}\), mit dem Mixer sind es \(0.02\,\text{mm}\). Je grösser die gesamte Oberfläche der Tröpfchen ist, desto cremiger wird die Sauce.', teile=[
  t('Beim Mixen werden aus den groben Tröpfchen feine. Um welchen Faktor nimmt dabei ihre Anzahl zu, um welchen ihre gesamte Oberfläche?', r'Anzahl \(10^6\), Oberfläche \(100\)', r'Der Durchmesser wird durch \(\frac{2}{0.02} = 100\) geteilt.<br>Ein Tröpfchen hat dann den \(100^3\)-ten Teil des Volumens. Bei gleicher Ölmenge gibt es\[ 100^3 = 10^6 \]mal so viele. Jedes hat den \(100^2\)-ten Teil der Oberfläche. Zusammen:\[ \frac{100^3}{100^2} = 100 \]', '((2/0.02)**3, (2/0.02)**3/(2/0.02)**2)'),
  t(r'Wie viele Quadratmeter misst die gesamte Oberfläche der feinen Tröpfchen?', r'\(1.5\,\text{m}^2\)', r'Für jede Kugel gilt\[ \frac{O}{V} = \frac{4\pi r^2}{\frac{4}{3}\pi r^3} = \frac{3}{r} \]Das Verhältnis ist für alle Tröpfchen gleich, also auch für ihre Summe. Der Radius ist \(r = 0.01\,\text{mm}\), und \(5\,\text{ml}\) sind \(5000\,\text{mm}^3\):\[ O = \frac{3}{0.01} \cdot 5000 = 1\,500\,000 \]Ein Quadratmeter sind \(10^6\,\text{mm}^2\), das ergibt \(1.5\,\text{m}^2\).', '5000/(4/3*pi*0.01**3)*4*pi*0.01**2/10**6', dict(O=['4*pi*r**2', '1.5*10**6'], V='4/3*pi*r**3', r=['r', '0.01'])),
 ]),

 dict(id='a3', kompetenz='4.2-2', stufe='anwendung', niveau='mittel', titel='Fundament einer Windturbine', rechner=True, lernen='p8', bild=b_fundament(), lang=True,
  auftrag='Das Fundament aus Beton besteht aus einem flachen Zylinder und einem Kegelstumpf. Das Bild zeigt die Abmessungen.', teile=[
  t(r'Wie viele Kubikmeter Beton braucht es (auf eine Dezimale), und wie viele Tonnen wiegt das Fundament (auf ganze Tonnen)? Ein Kubikmeter wiegt \(2.5\,\text{t}\).', r'\(399.6\,\text{m}^3\), \(999\,\text{t}\)', r'Zylinder:\[ \pi \cdot 9^2 \cdot 0.8 = 64.8\pi \]Kegelstumpf:\[ \frac{\pi \cdot 1.6}{3}(9^2 + 9 \cdot 3 + 3^2) = \frac{1.6\pi}{3} \cdot 117 \]\[ \frac{1.6\pi}{3} \cdot 117 = 62.4\pi \]\[ V = 64.8\pi + 62.4\pi \]\[ V = 127.2\pi \approx 399.6 \][[127.2π|399.6105855]]<br>\[ 2.5 \cdot 127.2\pi \approx 999 \]', '(pi*81*0.8 + 1.6*pi/3*(81 + 27 + 9), 2.5*(pi*81*0.8 + 1.6*pi/3*(81 + 27 + 9)))', dict(V='127.2*pi')),
  t('Die schräge Fläche wird mit einer Dichtung bestrichen. Wie viele Quadratmeter sind es? Runde auf eine Dezimale.', r'\(234.1\,\text{m}^2\)', r'Mantellinie aus der Höhe und der Differenz der Radien:\[ m = \sqrt{1.6^2 + 6^2} \approx 6.210 \]\[ M = \pi(R + r)m \]\[ M = \pi \cdot 12 \cdot \sqrt{1.6^2 + 6^2} \approx 234.1 \][[12×π×√(1.6²+6²)|234.0990393]]', 'pi*(9 + 3)*sqrt(1.6**2 + (9 - 3)**2)', dict(R='9', r='3', m='sqrt(1.6**2 + 36)', M='12*pi*sqrt(1.6**2 + 36)')),
 ]),

 dict(id='a4', kompetenz='4.2-2', stufe='anwendung', niveau='mittel', titel='Biogasanlage', rechner=True, lernen='p12', bild=b_fermenter(), lang=True,
  auftrag=r'In einem zylindrischen Behälter vergärt Gülle zu Gas. Oben schliesst eine Folie den Behälter ab, sie hat die Form einer Kugelkappe. Die Gülle steht \(5\,\text{m}\) hoch.', teile=[
  t('Wie viele Quadratmeter Folie braucht es? Runde auf ganze Quadratmeter.', r'\(516\,\text{m}^2\)', r'Zuerst der Radius \(r\) der Kugel. Der Schnittkreis hat den Radius \(12\,\text{m}\), die Kappe ist \(4.5\,\text{m}\) hoch:\[ r^2 = 12^2 + (r - 4.5)^2 \]\[ 0 = 144 - 9r + 20.25 \]\[ r = \frac{164.25}{9} = 18.25 \]Kappe:\[ 2\pi r h = 2\pi \cdot 18.25 \cdot 4.5 \approx 516 \][[2π×18.25×4.5|516.0065934]]', 'pi*(12**2 + 4.5**2)', dict(r='18.25', h='4.5')),
  t('Wie viele Kubikmeter Gas haben über der Gülle Platz? Runde auf ganze Kubikmeter.', r'\(1518\,\text{m}^3\)', r'Über der Gülle liegen \(1\,\text{m}\) Zylinder und das Kugelsegment:\[ \pi \cdot 12^2 \cdot 1 = 144\pi \]\[ \frac{\pi \cdot 4.5^2}{3}(3 \cdot 18.25 - 4.5) = 339.1875\pi \]\[ 144\pi + 339.1875\pi = 483.1875\pi \]\[ 483.1875\pi \approx 1518 \][[483.1875π|1517.9783]]', 'pi*144*(6 - 5) + pi*4.5/6*(3*144 + 4.5**2)'),
 ]),

 dict(id='a5', kompetenz='4.2-3', stufe='anwendung', niveau='anspruchsvoll', titel='Kerze als Kegel', rechner=True, lernen='p9', bild=b_kerze(), lang=True,
  auftrag=r'Eine kegelförmige Kerze ist \(30\,\text{cm}\) hoch und brennt insgesamt \(54\) Stunden. Sie brennt von der Spitze her horizontal ab und verbraucht in jeder Stunde gleich viel Wachs.', teile=[
  t('Wie hoch ist die Kerze nach zwei Stunden noch?', r'\(20\,\text{cm}\)', r'Weg ist die Spitze. Sie ist ein Kegel, der dem ganzen ähnlich ist, und ihr Anteil am Volumen ist gleich dem Anteil an der Brenndauer:\[ k^3 = \frac{2}{54} = \frac{1}{27} \]\[ k = \frac{1}{3} \]Von der Höhe fehlt ein Drittel, also \(10\,\text{cm}\):\[ 30 - 10 = 20 \]', '30 - 30*(2/54)**(1/3)', dict(k='1/3')),
  t('Wie viele Stunden brennen die untersten sechs Zentimeter? Runde auf eine Dezimale.', r'\(26.4\,\text{h}\)', r'Bis dahin ist die Spitze mit der Höhe \(30 - 6 = 24\,\text{cm}\) weggebrannt:\[ k = \frac{24}{30} = 0.8 \]\[ k^3 = 0.512 \]Das dauert\[ 54 \cdot 0.512 = 27.648 \]Stunden. Für den Rest bleiben\[ 54 - 27.648 \approx 26.4 \]Ein Fünftel der Höhe brennt also fast die halbe Zeit.', '54 - 54*((30 - 6)/30)**3', dict(k='0.8')),
 ]),

 dict(id='a6', kompetenz='4.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Papierbecher', rechner=True, lernen='p6', bild=b_becher(), lang=True,
  auftrag=r'Aus einer Kreisscheibe mit dem Radius \(10\,\text{cm}\) schneidet man einen Sektor weg und rollt den Rest zu einem spitzen Becher. Der Radius \(r\) des Bechers hängt davon ab, wie viel man wegschneidet.', teile=[
  t(r'Bestimme das Volumen \(V(r)\) des Bechers als Funktion von \(r\).', r'\(V(r) = \frac{\pi}{3}r^2\sqrt{100 - r^2}\)', r'Der Radius der Scheibe wird zur Mantellinie des Kegels, also \(m = 10\,\text{cm}\):\[ h = \sqrt{10^2 - r^2} = \sqrt{100 - r^2} \]\[ V(r) = \frac{1}{3}\pi r^2 h = \frac{\pi}{3}r^2\sqrt{100 - r^2} \]Dabei liegt \(r\) zwischen \(0\) und \(10\).', '1/3*pi*r**2*10*cosd(asind(r/10))', dict(h='sqrt(100 - r**2)', m='10', V='lambda r: pi/3*r**2*sqrt(100 - r**2)'), bedingung='r < 9.9'),
  t(r'Für welchen Radius fasst der Becher am meisten? Gib den Radius auf eine Dezimale und das Volumen auf ganze Kubikzentimeter an.', r'\(r \approx 8.2\,\text{cm}\), \(V \approx 403\,\text{cm}^3\)', TAB + r' Hier ist \(x\) der Radius:\[ f(x) = \frac{\pi}{3}x^2\sqrt{100 - x^2} \]Step \(1\), der grösste Wert steht bei \(8\):\[ f(7) \approx 366.45 \]\[ f(8) \approx 402.12 \]\[ f(9) \approx 369.73 \]Start \(7.5\), Step \(0.1\), der grösste Wert steht bei \(8.2\):\[ f(8.1) \approx 402.92 \]\[ f(8.2) \approx 403.02 \]\[ f(8.3) \approx 402.38 \]', '(hoch(lambda r: pi/3*r**2*sqrt(100 - r**2), 0, 10, True), hoch(lambda r: pi/3*r**2*sqrt(100 - r**2), 0, 10))', dict(f='lambda x: pi/3*x**2*sqrt(100 - x**2)')),
  t(r'Wie gross ist der Zentriwinkel \(\alpha\) des Papiers beim grössten Becher? Rechne mit dem gerundeten Radius aus b) und runde auf ganze Grad.', r'\(\alpha \approx 295^\circ\)', r'Der Bogen des Papiers ist der Umfang des Bechers:\[ \alpha = \frac{r}{m} \cdot 360^\circ = \frac{8.2}{10} \cdot 360^\circ = 295.2^\circ \]Weggeschnitten wird ein Sektor von rund \(65^\circ\).', '8.2/10*360', dict(r='8.2', m='10', alpha='295.2*pi/180')),
 ]),
]

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
