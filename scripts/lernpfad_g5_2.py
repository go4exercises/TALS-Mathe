r"""Lernpfad 5.2 Planimetrie (Grundlagenfach): Winkel, Dreiecke, Vierecke, Kreis und Kreisteile, Ähnlichkeit in der Ebene.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem übrigen Material zu 5.2 wiederholt.

Abgrenzung: Skizzen, Schätzen und Bogenmass gehören zu 5.1, alles mit Sinus, Cosinus und Tangens zu 5.3, Körper zu 4.2 im Schwerpunktfach.
Alle Aufgaben sind ohne Trigonometrie lösbar. Nur die Zeichnungen und der Selbsttest rechnen damit.

BILDER    Zeichnung rechnet mit Koordinaten in der Ebene (y nach oben) und macht daraus Pixel: Längen und Winkel stimmen mit den Zahlen überein.
HILFEN    bestimmen Namen und Anzahlen für den Selbsttest aus Koordinaten und Seiten, unabhängig vom Resultat.
"""
import math
import re

from kompetenzen_bild import _strich
from lernpfad_bild import BLAU, GRAU, GRUEN, LILA, ORANGE, ROT, SCHWARZ, figur, graph_frei, kreis, name, rechterwinkel, schrift, strecke, tafel, vieleck

PP = 'praesentationen/planimetrie.html#thema='
SEITE = dict(datei='lernpfade/planimetrie.html', nr='5.2', titel='Planimetrie', matrix='g5', nav='g5-2a',
             lead='§A Aufgaben mit §T Teilaufgaben, von Winkeln an Geraden bis zu Kreisteilen und Ähnlichkeit. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Der Satz des Pythagoras, zum Beispiel \(\sqrt{5^2 + 12^2} = 13\), Rechnen mit Wurzeln wie \(\sqrt{12} = 2\sqrt{3}\) und einfache Gleichungen.',
             vorlink=[('Themenseite 5.1 Grundlagen', 'grundlagen/g5-1-grundlagen.html'),
                      ('Themenseite 1.4 Zehnerpotenzen und Quadratwurzeln', 'grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html'),
                      ('Themenseite 5.2a, Satzgruppe Pythagoras', 'grundlagen/g5-2a-dreiecke.html#pythagoras')],
             # Eigene Teilkapitel statt der 14 Themen der Präsentation: So hat jedes mehrere Aufgaben, und die Satzgruppe Pythagoras,
             # die in der Präsentation kein Thema hat, bekommt einen Platz. pN bei «lernen» ist der N-te Eintrag.
             themen=[('Winkel an Geraden und im Dreieck', PP + '1'), ('Winkel am Kreis', PP + '3'),
                     ('Linien im Dreieck und Kongruenz', PP + '4'), ('Satzgruppe Pythagoras', 'grundlagen/g5-2a-dreiecke.html#pythagoras'),
                     ('Vierecke', 'grundlagen/g5-2b-vierecke.html#typen'), ('Regelmässige Vielecke', PP + '7'),
                     ('Kreis und Geraden', 'grundlagen/g5-2c-kreis-und-kreisteile.html#darstellungen'), ('Kreis und Kreisteile', PP + '10'),
                     ('Streckung und Ähnlichkeit', PP + '11'), ('Strahlensätze und Teilen von Strecken', PP + '12')],
             einstieg=[('der Präsentation', 'praesentationen/planimetrie.html'),
                       ('dem Abschnitt über Pythagoras auf der Themenseite 5.2a', 'grundlagen/g5-2a-dreiecke.html#pythagoras')],
             kurz=['Figuren und ihre Linien beschreiben', 'Winkel, Längen und Flächen berechnen', 'Ähnlichkeit nutzen'],
             anwendung='Hier sind die Kompetenzen gemischt. Eine Skizze mit allen Angaben ist oft der halbe Lösungsweg.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[45, 145, 60], vertiefung=[10, 30, 14], zusatz=[12, 12, 0], anwendung=50)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '5.2-1'): 31, ('kern', '5.2-2'): 52, ('kern', '5.2-3'): 25,
          ('vertiefung', '5.2-1'): 2, ('vertiefung', '5.2-2'): 6, ('vertiefung', '5.2-3'): 4,
          ('zusatz', '5.2-1'): 2, ('zusatz', '5.2-2'): 2, ('anwendung', ''): 10}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

PI, W3 = math.pi, math.sqrt(3)


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **({'werte': werte} if werte else {}), **mehr)


# ── Hilfen für den Selbsttest ─────────────────────────────────────────────────────────────────────
def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def winkel_bei(s, a, b):
    """Winkel ASB in Grad."""
    x = math.degrees(math.atan2(a[1] - s[1], a[0] - s[0]) - math.atan2(b[1] - s[1], b[0] - s[0])) % 360
    return min(x, 360 - x)


def dreiecke(a=None, b=None, c=None, alpha=None, beta=None, gamma=None):
    """Wie viele nicht kongruente Dreiecke gibt es? Für drei Seiten, drei Winkel oder zwei Seiten mit dem Winkel gegenüber einer davon."""
    if a and b and c:
        return 'genau eines' if 2 * max(a, b, c) < a + b + c else 'keines'
    if alpha and beta and gamma:
        return 'unendlich viele' if abs(alpha + beta + gamma - 180) < 1e-9 else 'keines'
    andere = b or c                                              # gegeben a, alpha und eine weitere Seite: Cosinussatz als quadratische Gleichung
    p, q = -2 * andere * math.cos(math.radians(alpha)), andere ** 2 - a ** 2
    d = p * p - 4 * q
    n = sum((-p + v * math.sqrt(d)) / 2 > 1e-9 for v in (1, -1)) if d > 1e-9 else 0
    return ['keines', 'genau eines', 'zwei'][n]


def viereck_kreise(*ecken):
    """Hat das Viereck einen Umkreis, einen Inkreis, beides oder nichts davon?"""
    w = [winkel_bei(ecken[i], ecken[i - 1], ecken[(i + 1) % 4]) for i in range(4)]
    s = [dist(ecken[i], ecken[(i + 1) % 4]) for i in range(4)]
    um, inn = abs(w[0] + w[2] - 180) < 1e-9, abs(s[0] + s[2] - s[1] - s[3]) < 1e-9
    return 'beides' if um and inn else 'nur einen Umkreis' if um else 'nur einen Inkreis' if inn else 'keines von beiden'


def trapez(a, c, s):
    """Gleichschenkliges Trapez mit den Parallelen a und c und dem Schenkel s."""
    x = (a - c) / 2
    h = math.sqrt(s * s - x * x)
    return (0, 0), (a, 0), (a - x, h), (x, h)


def schief(a, b, w):
    """Parallelogramm mit den Seiten a, b und dem Winkel w."""
    p = b * math.cos(math.radians(w)), b * math.sin(math.radians(w))
    return (0, 0), (a, 0), (a + p[0], p[1]), p


def winkelpaar(i, j):
    """Winkel 1 bis 4 an der oberen, 5 bis 8 an der unteren Kreuzung, je im Gegenuhrzeigersinn ab rechts oben; 3, 4, 5, 6 liegen innen."""
    oben, lage = (i <= 4) == (j <= 4), lambda n: (n - 1) % 4
    if oben:
        return 'Scheitelwinkel' if (i - j) % 2 == 0 else 'Nebenwinkel'
    if lage(i) == lage(j):
        return 'Stufenwinkel'
    innen = {i, j} <= {3, 4, 5, 6}
    return 'Wechselwinkel' if innen and (lage(i) - lage(j)) % 4 == 2 else 'keines davon'


LINIEN_KREIS = {1: ((-1.45, -0.42), (0.95, -1.38), True), 2: ((-0.6, 0.8), (0.8, 0.6), False), 3: ((1, -1.05), (1, 1.5), True), 4: ((-1.75, 0.35), (0.35, 1.75), True)}


def linie_am_kreis(n):
    """Name der Linie n im Einheitskreis aus dem Abstand vom Mittelpunkt; das dritte Feld sagt, ob es eine Gerade ist."""
    (a, b), (c, d), gerade = LINIEN_KREIS[n]
    ab = abs(a * d - b * c) / math.hypot(c - a, d - b)
    if not gerade:
        return 'Durchmesser' if ab < 1e-9 else 'Sehne' if abs(math.hypot(a, b) - 1) < 1e-9 and abs(math.hypot(c, d) - 1) < 1e-9 else 'Radius'
    return 'Tangente' if abs(ab - 1) < 1e-9 else 'Sekante' if ab < 1 else 'Passante'


LINIEN_D = dict(A=(0, 0), B=(7, 0), C=(2, 4.4))


def dreieckslinie(p, q):
    """Name der Linie von p nach q im Dreieck LINIEN_D, auf die Seite AB bezogen."""
    A, B, C = LINIEN_D.values()
    mitte, senk = abs(q[0] - 3.5) < 1e-9, abs(p[0] - q[0]) < 1e-9
    if p != C:
        return 'Mittelsenkrechte' if mitte and senk else '?'
    if abs(winkel_bei(C, A, q) - winkel_bei(C, B, q)) < 1e-6:
        return 'Winkelhalbierende'
    return 'Höhe' if senk else 'Seitenhalbierende' if mitte else '?'


def halbierende(A, B, C):
    """Punkt auf AB, in dem die Winkelhalbierende von C endet."""
    k = dist(C, A) / (dist(C, A) + dist(C, B))
    return A[0] + k * (B[0] - A[0]), A[1] + k * (B[1] - A[1])


HILFEN = dict(dist=dist, winkel_bei=winkel_bei, dreiecke=dreiecke, viereck_kreise=viereck_kreise, trapez=trapez, schief=schief, winkelpaar=winkelpaar,
              linie_am_kreis=linie_am_kreis, dreieckslinie=dreieckslinie, halbierende=halbierende, LINIEN_D=LINIEN_D, set=set, next=next)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
HELL, WARM = '#e8eff8', '#f6e0cd'


class Zeichnung:
    """Figur in Koordinaten der Ebene; m Pixel je Einheit, fenster (xmin, xmax, ymin, ymax) samt Platz für die Beschriftung."""
    RAND = 6                                                                          # Pixel rundherum, damit keine Beschriftung abgeschnitten wird

    def __init__(self, m, *fenster):
        self.m, (self.x0, self.x1, self.y0, self.y1) = m, fenster
        self.t = []

    def p(self, P):
        return (P[0] - self.x0) * self.m + self.RAND, (self.y1 - P[1]) * self.m + self.RAND

    def plus(self, *teile):
        self.t += teile
        return self

    def linie(self, A, B, farbe=BLAU, dicke=2, art=''):
        return self.plus(strecke(*self.p(A), *self.p(B), farbe, dicke, art))

    def eck(self, *ecken, farbe=BLAU, dicke=2, fuellung='none'):
        return self.plus(vieleck([self.p(P) for P in ecken], farbe, dicke, fuellung))

    def kreis(self, M, r, farbe=BLAU, dicke=2, fuellung='none', art=''):
        return self.plus(kreis(*self.p(M), r * self.m, farbe, dicke, fuellung, art))

    def weg(self, *stuecke, farbe=BLAU, dicke=2, fuellung='none', art='', zu=True, regel=''):
        """Umriss aus Strecken und Kreisbogen: Punkt oder (Punkt, Radius, 'links' oder 'rechts' herum[, 'gross']); None beginnt ein neues Stück."""
        d, neu = '', True
        for s in stuecke:
            if s is None:
                d, neu = d + 'Z', True
                continue
            if isinstance(s[0], tuple):
                x, y = self.p(s[0])
                d += f'A{s[1] * self.m:.2f} {s[1] * self.m:.2f} 0 {int("gross" in s)} {0 if s[2] == "links" else 1} {x:.2f} {y:.2f}'
            else:
                x, y = self.p(s)
                d += f'{"M" if neu else "L"}{x:.2f} {y:.2f}'
            neu = False
        return self.plus(f'<path d="{d}{"Z" if zu else ""}" {_strich(farbe, dicke, art, fuellung)} {regel} stroke-linejoin="round"/>')

    def bogen(self, M, r, von, bis, farbe=BLAU, dicke=2, art=''):
        f = lambda w: (M[0] + r * math.cos(math.radians(w)), M[1] + r * math.sin(math.radians(w)))
        return self.weg(f(von), (f(bis), r, 'links', *(['gross'] if bis - von > 180 else [])), farbe=farbe, dicke=dicke, art=art, zu=False)

    def punkt(self, P, text='', richtung=90, farbe=SCHWARZ, abstand=13, r=2.6):
        x, y = self.p(P)
        w = math.radians(richtung)
        if r:
            self.plus(kreis(x, y, r, farbe, 1, farbe))
        return self.plus(name(x + abstand * math.cos(w), y - abstand * math.sin(w) + 5, text, farbe, 15)) if text else self

    def text(self, P, text, dx=0, dy=5, farbe=SCHWARZ, anker='middle', gross=14):
        x, y = self.p(P)
        return self.plus(wort(x + dx, y + dy, text, farbe, gross, anker))

    def winkel(self, S, A, B, text='', r=20, farbe=ORANGE, weit=None, doppelt=False, voll=False):
        """Winkelbogen von SA im Gegenuhrzeigersinn bis SB, der Text steht auf der Winkelhalbierenden im Abstand weit vom Scheitel."""
        x, y = self.p(S)
        a = math.degrees(math.atan2(A[1] - S[1], A[0] - S[0]))
        b = math.degrees(math.atan2(B[1] - S[1], B[0] - S[0]))
        b = a + (b - a) % 360
        for q in (r, r - 3.5) if doppelt else (r,):
            self.bogen(S, q / self.m, a, b, farbe, 1.6)
        if text:
            w = math.radians((a + b) / 2)
            q = weit or r + 13
            self.plus(wort(x + q * math.cos(w), y - q * math.sin(w) + 5, text, farbe, 14))
        return self

    def recht(self, S, A, B, laenge=9, farbe=GRAU):
        (x, y), a, b = self.p(S), self.p(A), self.p(B)
        return self.plus(rechterwinkel(x, y, (a[0] - x, a[1] - y), (b[0] - x, b[1] - y), laenge, farbe))

    def laenge(self, A, B, text, seite=1, abstand=13, farbe=SCHWARZ, bei=0.5):
        """Beschriftung neben der Strecke AB: seite 1 links von der Richtung A nach B, -1 rechts."""
        a, b = self.p(A), self.p(B)
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = seite * (b[1] - a[1]) / l, -seite * (b[0] - a[0]) / l
        anker = 'middle' if abs(nx) < 0.5 else 'start' if nx > 0 else 'end'
        weit = abstand if anker == 'middle' else abstand * 0.7
        return self.plus(wort(a[0] + bei * (b[0] - a[0]) + nx * weit, a[1] + bei * (b[1] - a[1]) + ny * weit + 5, text, farbe, 14, anker))

    def mass(self, A, B, text, ab=0, farbe=SCHWARZ, abstand=13, seite=-1):
        """Masslinie mit Endstrichen, um ab Pixel nach seite verschoben (1 links, -1 rechts der Richtung A nach B)."""
        a, b = self.p(A), self.p(B)
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        u, v = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        nx, ny = seite * v * ab, -seite * u * ab
        a, b = (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)
        self.plus(strecke(*a, *b, GRAU, 1.2), *[strecke(x - 5 * v, y + 5 * u, x + 5 * v, y - 5 * u, GRAU, 1.2) for x, y in (a, b)])
        q = lambda P: (self.x0 + (P[0] - self.RAND) / self.m, self.y1 - (P[1] - self.RAND) / self.m)
        return self.laenge(q(a), q(b), text, seite, abstand, farbe)

    def gleich(self, *strecken, striche=1, farbe=BLAU, bei=0.5):
        """Gleich lange Strecken mit kurzen Querstrichen kennzeichnen."""
        for A, B in strecken:
            a, b = self.p(A), self.p(B)
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            u, v = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            for i in range(striche):
                s = bei * l + (i - (striche - 1) / 2) * 5
                x, y = a[0] + s * u, a[1] + s * v
                self.plus(strecke(x - 5 * v, y + 5 * u, x + 5 * v, y - 5 * u, farbe, 1.6))
        return self

    def bild(self, alt):
        return figur(alt, (self.x1 - self.x0) * self.m + 2 * self.RAND, (self.y1 - self.y0) * self.m + 2 * self.RAND, *self.t)


def wort(x, y, text, farbe=SCHWARZ, groesse=14, anker='middle'):
    """Zahlen und Einheiten aufrecht, Buchstaben für Grössen kursiv («2r», «x», «α», «5 cm», «35°»)."""
    if re.fullmatch(r'[\d.]*[a-zA-Zα-ωρ]', text) and text != 'I':
        zahl = re.match(r'[\d.]*', text)[0]
        vor = f'<tspan font-style="normal" font-weight="400" font-family="inherit">{zahl}</tspan>' if zahl else ''
        return name(x, y, vor + text[len(zahl):], farbe, groesse + 2, anker)
    return schrift(x, y, text, farbe, groesse, anker)


def polar(r, w, M=(0, 0)):
    return M[0] + r * math.cos(math.radians(w)), M[1] + r * math.sin(math.radians(w))


# Bilder zu 5.2-1
def b_kreislinien():
    z = Zeichnung(55, -1.95, 1.75, -1.75, 1.95).kreis((0, 0), 1, SCHWARZ, 1.8).punkt((0, 0), 'M', 215)
    wo = {1: (-1.45, -0.42, -11, 5), 2: (0.1, 0.7, -3, 19), 3: (1, 1.5, 13, 8), 4: (0.35, 1.75, 13, 5)}
    for n, (a, b, _) in LINIEN_KREIS.items():
        z.linie(a, b, [BLAU, ORANGE, GRUEN, LILA][n - 1], 2.4)
        x, y, dx, dy = wo[n]
        z.plus(schrift(*(p + q for p, q in zip(z.p((x, y)), (dx, dy))), str(n), [BLAU, ORANGE, GRUEN, LILA][n - 1], 16, stil='font-weight="700"'))
    return z.bild('Kreis mit Mittelpunkt M und vier Linien. Linie 1 ist eine Gerade, die den Kreis unten zweimal trifft. Linie 2 ist eine Strecke zwischen zwei Punkten auf dem Kreis. '
                  'Linie 3 ist eine Gerade, die den Kreis rechts in einem Punkt trifft. Linie 4 ist eine Gerade, die ganz ausserhalb verläuft.')


def b_kreuzungen():
    c = 1 / math.tan(math.radians(62))
    O, U = (c, 1), (-c, -1)
    z = Zeichnung(35, -3.1, 3.3, -2.1, 2.1)
    z.linie((-2.9, 1), (2.8, 1)).linie((-2.9, -1), (2.8, -1)).linie((-2 * c, -2), (2 * c, 2), ORANGE).text((2.8, 1), 'g', 12).text((2.8, -1), 'h', 12)
    for n, P in ((1, O), (5, U)):
        for i, w in enumerate((31, 121, 211, 301)):
            x, y = z.p(P)
            r = 24 if i % 2 == 0 else 19
            z.plus(schrift(x + r * math.cos(math.radians(w)), y - r * math.sin(math.radians(w)) + 5, str(n + i), SCHWARZ, 14))
    return z.bild('Zwei parallele Geraden g oben und h unten werden von einer dritten Geraden geschnitten. An der oberen Kreuzung liegen die Winkel 1 rechts oben, 2 links oben, 3 links unten und 4 rechts unten, '
                  'an der unteren Kreuzung ebenso 5, 6, 7 und 8.')


ENDEN_D = {'Bild A': (LINIEN_D['C'], halbierende(*LINIEN_D.values())), 'Bild B': ((3.5, 4.4), (3.5, 0)), 'Bild C': (LINIEN_D['C'], (2, 0)), 'Bild D': (LINIEN_D['C'], (3.5, 0))}


def b_dreieckslinien():
    A, B, C = LINIEN_D.values()

    def eines(n):
        p, q = ENDEN_D[n]
        z = Zeichnung(17.5, -1, 8.2, -1.1, 5.4).eck(A, B, C, fuellung=HELL)
        z.linie(p, q if n != 'Bild B' else (3.5, -0.8), ORANGE, 2.4)
        if n == 'Bild A':
            z.winkel(C, A, q, r=17).winkel(C, q, B, r=21)
        if n in ('Bild B', 'Bild C'):
            z.recht(q, B, p, 8)
        if n in ('Bild B', 'Bild D'):
            z.gleich((A, (3.5, 0)), ((3.5, 0), B))
        for P, m, w in ((A, 'A', 215), (B, 'B', 325), (C, 'C', 100)):
            z.punkt(P, m, w, abstand=11, r=0)
        return z
    was = {'Bild A': 'Von C aus geht eine Linie zur Seite AB, sie teilt den Winkel bei C in zwei gleiche Teile.',
           'Bild B': 'Eine Linie steht in der Mitte der Seite AB senkrecht auf ihr.', 'Bild C': 'Von C aus geht eine Linie zur Seite AB und trifft sie rechtwinklig.',
           'Bild D': 'Von C aus geht eine Linie zur Mitte der Seite AB.'}
    return tafel([(n, eines(n).bild('Dreieck ABC. ' + was[n])) for n in ENDEN_D], 4, 140)


def b_drei_punkte():
    f = lambda x: -(x + 2) / 2 + 1
    return graph_frei('Koordinatennetz mit den Punkten A(−2 | 1), B(2 | −1) und C(4 | 3), verbunden sind A mit B und B mit C.', (-4, 6, -2, 6),
                      [dict(f=f, von=-2, bis=2, farbe=BLAU), dict(f=lambda x: 2 * (x - 2) - 1, von=2, bis=4, farbe=BLAU)],
                      [dict(x=-2, y=1, name='A', dx=-12, dy=-8), dict(x=2, y=-1, name='B', dx=12, dy=12), dict(x=4, y=3, name='C', dx=12, dy=4)], einheit=(24, 24))


# Bilder zu 5.2-2
def b_winkelfiguren():
    P, Q = (1.6 / math.tan(math.radians(35)), 1.6), (2.4 / math.tan(math.radians(52)), -2.4)
    K = (0, 0)
    z = Zeichnung(33, -0.75, 4.2, -2.95, 2.15).linie((-0.5, 1.6), (3.5, 1.6)).linie((-0.5, -2.4), (3.5, -2.4)).linie(P, K, ORANGE).linie(K, Q, ORANGE)
    z.text((3.5, 1.6), 'g', 12).text((3.5, -2.4), 'h', 12).winkel(K, Q, P, 'x', 18).winkel(P, (0, 1.6), K, '35°', 26, weit=44).winkel(Q, K, (0, -2.4), '52°', 20, weit=33)
    a = z.bild('Zwei parallele Geraden g und h. Ein geknickter Streckenzug führt von g zu einem Knickpunkt dazwischen und weiter zu h. Er bildet mit g den Winkel 35° und mit h den Winkel 52°, beide öffnen sich nach links. '
               'Am Knick ist der Winkel x nach rechts offen.')
    f = lambda w: math.sin(math.radians(w))
    A, B = (0, 0), (8, 0)
    C, D = polar(8 * f(70) / f(62), 48), polar(8 * f(35) / f(97), 48)
    z = Zeichnung(18, -0.9, 9, -1.1, 7.5).eck(A, B, C, fuellung=HELL).linie(B, D, ORANGE)
    for P, n, w in ((A, 'A', 215), (B, 'B', 325), (C, 'C', 90), (D, 'D', 150)):
        z.punkt(P, n, w, r=0 if n != 'D' else 2.4)
    z.winkel(A, B, C, '48°', 18, weit=32).winkel(D, B, C, '83°', 14, weit=28).winkel(B, C, D, r=22).winkel(B, D, A, r=26).winkel(C, A, B, 'x', 17)
    b = z.bild('Dreieck ABC mit dem Winkel 48° bei A. Von B aus teilt eine Linie den Winkel bei B in zwei gleiche Teile und trifft AC in D. Der Winkel BDC ist 83°, gesucht ist der Winkel x bei C.')
    g = 2 * 7 * f(22)
    B, C, A = (-g / 2, 0), (g / 2, 0), (0, 7 * math.cos(math.radians(22)))
    D = polar(g, 44, B)
    z = Zeichnung(21, -3.7, 3.7, -0.95, 7.4).eck(A, B, C, fuellung=HELL).linie(B, D, ORANGE).gleich((A, B), bei=0.58).gleich((A, C), bei=0.58).gleich((B, C), striche=2, farbe=ORANGE).gleich((B, D), striche=2, farbe=ORANGE, bei=0.65)
    for P, n, w in ((A, 'A', 90), (B, 'B', 215), (C, 'C', 325), (D, 'D', 20)):
        z.punkt(P, n, w, r=0 if n != 'D' else 2.4)
    z.winkel(A, B, C, '44°', 26, weit=40).winkel(B, D, A, 'x', 34, weit=46)
    c = z.bild('Dreieck ABC mit gleich langen Seiten AB und AC und dem Winkel 44° bei A. D liegt auf AC so, dass BD gleich lang ist wie BC. Gesucht ist der Winkel x zwischen BA und BD.')
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c)], 3, 150)


def b_drei_von_c():
    w = math.radians(28)
    A, B, C = (0, 0), (10, 0), (10 * math.cos(w) ** 2, 10 * math.cos(w) * math.sin(w))
    fuss = {'s': (5, 0), 'w': halbierende(A, B, C), 'h': (C[0], 0)}
    z = Zeichnung(27, -0.6, 10.6, -0.9, 4.85).eck(A, B, C, fuellung=HELL)
    for n, farbe, i in (('s', GRUEN, 'c'), ('w', ORANGE, 'γ'), ('h', LILA, 'c')):
        z.linie(C, fuss[n], farbe)
        x, y = z.p(fuss[n])
        z.plus(name(x - 1, y + 17, n, farbe, 16, index=i))
    z.recht(C, A, B, 10).recht(fuss['h'], B, C, 8).winkel(A, B, C, '28°', 34, weit=50).gleich((A, (5, 0)), ((5, 0), B), bei=0.35)
    z.punkt(A, 'A', 200, r=0).punkt(B, 'B', 340, r=0).punkt(C, 'C', 90, r=0)
    return z.bild('Dreieck ABC mit rechtem Winkel bei C und dem Winkel 28° bei A. Von C aus gehen drei Linien zur Seite AB, von links nach rechts: die Seitenhalbierende s_c, die Winkelhalbierende w_gamma und die Höhe h_c.')


def b_am_kreis():
    fenster = (-1.32, 1.4, -1.2, 1.3)
    A, Q, B, M = polar(1, 128), polar(1, 90), polar(1, 24), (0, 0)
    z = Zeichnung(80, *fenster).kreis(M, 1, SCHWARZ, 1.6).eck(M, A, Q, B).winkel(A, M, Q, '71°', 13, weit=25).winkel(B, Q, M, '57°', 14, weit=28).winkel(M, B, A, 'x', 14)
    for P, n, w in ((M, 'M', 270), (A, 'A', 128), (Q, 'Q', 90), (B, 'B', 24)):
        z.punkt(P, n, w)
    a = z.bild('Kreis mit Mittelpunkt M. A, Q und B liegen auf dem Kreis, eingezeichnet ist das Viereck MAQB. Der Winkel bei A ist 71°, der Winkel bei B 57°, gesucht ist der Winkel x bei M.')
    A, B, C = (-1, 0), (1, 0), polar(1, 114)
    z = Zeichnung(80, *fenster).kreis(M, 1, SCHWARZ, 1.6).eck(A, B, C).linie((-1, -0.9), (-1, 1.25), GRUEN).winkel(B, C, A, '33°', 30, weit=45).winkel(A, C, (-1, 1), 'x', 28, weit=68)
    for P, n, w in ((M, 'M', 270), (A, 'A', 200), (B, 'B', 340), (C, 'C', 70)):
        z.punkt(P, n, w)
    z.text((-1, 1.1), 't', 9, 0, GRUEN)
    b = z.bild('Kreis mit Mittelpunkt M und Durchmesser AB. C liegt auf dem Kreis, der Winkel ABC ist 33°. Die Gerade t berührt den Kreis in A. Gesucht ist der Winkel x zwischen t und AC.')
    C, D = polar(1, 56), polar(1, 112)
    z = Zeichnung(80, *fenster).kreis(M, 1, SCHWARZ, 1.6).eck(A, B, C, D).linie(B, D).winkel(C, D, B, '124°', 10, weit=22).winkel(B, D, A, 'x', 32)
    for P, n, w in ((M, 'M', 270), (A, 'A', 200), (B, 'B', 340), (C, 'C', 56), (D, 'D', 112)):
        z.punkt(P, n, w)
    c = z.bild('Kreis mit Mittelpunkt M und Durchmesser AB. Das Viereck ABCD hat alle Ecken auf dem Kreis, eingezeichnet ist auch die Diagonale BD. Der Winkel BCD ist 124°, gesucht ist der Winkel x zwischen BA und BD.')
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c)], 3, 150)


def b_achteck():
    z = Zeichnung(80, -1.12, 1.35, -1.12, 1.12)
    P = [polar(1, 45 * i) for i in range(8)]
    z.kreis((0, 0), 1, GRAU, 1.2).eck((0, 0), P[0], P[1], fuellung=WARM, farbe=ORANGE, dicke=1.8).eck(*P).punkt((0, 0), 'M', 200)
    z.laenge((0, 0), P[0], 'r', -1, 11, ORANGE).laenge((0, 0), P[1], 'r', 1, 12, ORANGE).laenge(P[0], P[1], 's', 1, 12, BLAU)
    return z.bild('Regelmässiges Achteck mit Umkreis, Mittelpunkt M. Eines der acht Dreiecke um M ist getönt, es hat zwei Seiten r und die Achteckseite s.')


def b_trapez_recht():
    A, B, C, D = (0, 0), (15, 0), (12, 6), (0, 6)
    z = Zeichnung(15.5, -3, 16.2, -1.5, 7.5).eck(A, B, C, D, fuellung=HELL).linie(A, C, ORANGE).recht(A, B, D).recht(D, A, C)
    for P, n, w in ((A, 'A', 215), (B, 'B', 325), (C, 'C', 45), (D, 'D', 135)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, B, '15 cm', -1, 12).laenge(C, D, '12 cm', -1, 11).laenge(D, A, '6 cm', -1, 12)
    return z.bild('Trapez ABCD mit rechten Winkeln bei A und D. AB ist 15 cm lang, CD 12 cm, AD 6 cm. Die Diagonale AC ist eingezeichnet.')


def b_segment():
    A, B = polar(1, 35), polar(1, 145)
    z = Zeichnung(68, -1.15, 1.15, -1.1, 1.12).weg(A, (B, 1, 'links'), fuellung=WARM, farbe='none').kreis((0, 0), 1, SCHWARZ, 1.6).linie((0, 0), A).linie((0, 0), B).linie(A, B, ORANGE, 2.4)
    z.punkt((0, 0), 'M', 270).winkel((0, 0), A, B, 'φ', 18).laenge((0, 0), A, 'r', -1, 11)
    return z.bild('Kreis mit Mittelpunkt M und Radius r. Zwei Radien schliessen den Winkel Phi ein, ihre Endpunkte sind durch eine Sehne verbunden. Die Fläche zwischen Sehne und Bogen ist getönt.')


def b_ringstueck():
    a, b = 50, 130
    z = Zeichnung(13, -7, 7, -1.3, 9.6)
    z.weg(polar(6, a), polar(9, a), (polar(9, b), 9, 'links'), polar(6, b), (polar(6, a), 6, 'rechts'), fuellung=WARM, farbe=ORANGE)
    z.linie((0, 0), polar(6, a), GRAU, 1.3, '5 4').linie((0, 0), polar(6, b), GRAU, 1.3, '5 4').punkt((0, 0), 'M', 270).winkel((0, 0), polar(1, a), polar(1, b), 'φ', 26)
    w = [polar(6, 78), polar(9, 102)]
    z.linie((0, 0), w[0], BLAU, 1.5).linie((0, 0), w[1], BLAU, 1.5).laenge((0, 0), w[0], 'r', -1, 11, BLAU, 0.7).laenge((0, 0), w[1], 'R', 1, 12, BLAU, 0.85)
    return z.bild('Ringstück: Fläche zwischen zwei Bogen um M mit den Radien r innen und R aussen, seitlich begrenzt durch zwei Radien mit dem Zentriwinkel Phi.')


def b_umlegen(hilfslinien=False):
    fenster = (-0.2, 1.2, -0.25, 1.6)
    h = 0.5
    a = Zeichnung(85, *fenster).weg((0, 0), ((1, 0), h, 'rechts'), (1, 1), ((0, 1), h, 'links'), fuellung=WARM, farbe=ORANGE).linie((0, 0), (1, 0), GRAU, 1.4, '5 4').linie((0, 1), (1, 1), GRAU, 1.4, '5 4')
    a.laenge((1, 0), (1, 1), 'a', -1, 12).laenge((0, 0), (1, 0), 'a', -1, 13)
    A, B, C, D = (0, 0), (1, 0), (1, 1), (0, 1)
    b = Zeichnung(85, *fenster).weg(A, (B, h, 'rechts'), None, B, (C, h, 'rechts'), fuellung=WARM, farbe=ORANGE, regel='fill-rule="evenodd"').eck(A, B, C, D)
    b.laenge(A, B, 'a', -1, 13).laenge(B, C, 'a', -1, 12)
    if hilfslinien:
        Z = (0.5, 0.5)
        b = Zeichnung(120, -0.05, 1.05, -0.05, 1.05).eck(A, B, C, D, farbe='none', fuellung='#fff')
        b.weg(A, (B, h, 'rechts'), None, B, (C, h, 'rechts'), fuellung=WARM, farbe=ORANGE, regel='fill-rule="evenodd"')
        b.weg(A, (Z, h, 'rechts'), fuellung='#bfd8c6', farbe=GRUEN).weg(Z, (C, h, 'rechts'), fuellung='#bfd8c6', farbe=GRUEN).eck(A, B, C, D).linie(Z, B, GRUEN)
        return b.bild('Figur B mit der Diagonale von links unten nach rechts oben und der Strecke von der Mitte zur Ecke rechts unten. Die beiden Kreissegmente über der Diagonalen sind grün getönt.')
    return tafel([('Figur A', a.bild('Ein Quadrat mit der Seite a ist strichliert. Oben ist ein Halbkreis über der Quadratseite angesetzt, unten ist ein gleicher Halbkreis über der Quadratseite herausgeschnitten.')),
                  ('Figur B', b.bild('Quadrat mit der Seite a. Über der unteren und über der rechten Seite ist je ein Halbkreis nach innen gezeichnet. Getönt ist, was zu genau einem der beiden Halbkreise gehört. '
                                     'Das gemeinsame Blatt beider Halbkreise ist weiss.'))], 3, 150)


def b_bogenquadrat():
    A, B, C, D, S = (0, 0), (1, 0), (1, 1), (0, 1), (0.5, W3 / 2)
    z = Zeichnung(155, -0.12, 1.12, -0.13, 1.12).weg(A, B, (S, 1, 'links'), (A, 1, 'links'), farbe='none', fuellung=WARM)
    z.weg(A, (S, 1, 'rechts'), (D, 1, 'links'), farbe='none', fuellung=HELL).weg(B, (S, 1, 'links'), (C, 1, 'rechts'), farbe='none', fuellung=HELL)
    z.bogen(A, 1, 0, 90, ORANGE).bogen(B, 1, 90, 180, ORANGE).eck(A, B, C, D)
    for P, n, w in ((A, 'A', 215), (B, 'B', 325), (C, 'C', 45), (D, 'D', 135)):
        z.punkt(P, n, w, r=0)
    z.text((0.5, 0.38), 'M').text((0.09, 0.62), 'S').text((0.91, 0.62), 'S').text((0.5, 0.94), 'T').laenge(A, B, 'a', -1, 12)
    return z.bild('Quadrat ABCD mit der Seite a. Der Viertelkreis um A geht von B nach D, der Viertelkreis um B von A nach C. Sie teilen das Quadrat in vier Flächen: M unten in der Mitte, S links und S rechts, T oben.')


def b_kreisfiguren():
    a = Zeichnung(94, -0.25, 1.3, -0.36, 1.62).weg((0.5, 0), (1, 0), (1, 1), ((0, 1), 0.5, 'links'), (0, 0.5), ((0.5, 0), 0.5, 'rechts'), fuellung=WARM, farbe=ORANGE)
    a.linie((0, 1), (1, 1), GRAU, 1.3, '5 4').linie((0, 0), (0.5, 0), GRAU, 1.3, '5 4').linie((0, 0), (0, 0.5), GRAU, 1.3, '5 4').punkt((0, 0), r=2.6).punkt((0.5, 1), r=2.6)
    a.mass((1, 0), (1, 1), 'a', 10, abstand=13).mass((0, 0), (1, 0), 'a', 10, abstand=12)
    A, B, C = (0, 0), (1, 0), (0.5, W3 / 2)
    p, q = (0.25, W3 / 4), (0.75, W3 / 4)
    b = Zeichnung(130, -0.1, 1.1, -0.16, 0.98).weg(p, C, q, (p, 0.5, 'links'), farbe='none', fuellung=WARM)
    b.bogen((0.5, 0), 0.5, 0, 180, ORANGE).eck(A, B, C).punkt((0.5, 0), r=2.6).laenge(A, B, 'a', -1, 13).laenge(A, C, 'a', 1, 13, bei=0.7).laenge(B, C, 'a', -1, 13, bei=0.7)
    return a, b


def b_beruehren():
    M, Z = (0, 0), (0, 2 / 3)
    a = Zeichnung(150, -0.62, 0.62, -0.14, 1.06).weg(M, polar(1, 60), (polar(1, 120), 1, 'links')).kreis(Z, 1 / 3, ORANGE, 2, WARM).punkt(Z, r=2.6, farbe=ORANGE).linie(Z, polar(1 / 3, 20, Z), ORANGE, 1.8)
    a.laenge(Z, polar(1 / 3, 20, Z), 'x', 1, 10, ORANGE).laenge(M, polar(1, 60), 'r', -1, 14, BLAU, 0.4).winkel(M, polar(1, 60), polar(1, 120), '60°', 17, weit=31, farbe=SCHWARZ)
    P, Q = (0, 9), (12, 4)
    b = Zeichnung(6.6, -10, 17, -4.6, 18.6).linie((-9.6, 0), (16.6, 0), SCHWARZ, 1.6).kreis(P, 9, fuellung=HELL).kreis(Q, 4, fuellung=HELL)
    b.punkt(P).punkt(Q).linie(P, (0, 0), GRAU, 1.3, '5 4').linie(Q, (12, 0), GRAU, 1.3, '5 4').linie(P, polar(9, 120, P), BLAU, 1.6).linie(Q, polar(4, 0, Q), BLAU, 1.6)
    b.laenge(P, polar(9, 120, P), '9 cm', -1, 8, bei=0.55).text((13.2, 9.2), '4 cm', 0, 5).mass((0, 0), (12, 0), 'd', 12, ORANGE)
    h = 1 + W3
    c = Zeichnung(35, -1.25, 4, -0.35, 4).linie((-1.1, 0), (3.1, 0), SCHWARZ, 1.6)
    for K in ((0, 1), (2, 1), (1, h)):
        c.kreis(K, 1, fuellung=HELL).punkt(K)
    c.linie((1, h), polar(1, 0, (1, h)), BLAU, 1.6).text((1.5, h), 'r', 0, -4, BLAU).mass((3.25, 0), (3.25, h + 1), 'H', 0, ORANGE).linie((1, h + 1), (3.4, h + 1), GRAU, 1, '4 4')
    return tafel([('Figur A', a.bild('Kreissektor mit Radius r und Zentriwinkel 60°. Darin liegt ein Kreis mit Radius x, der beide Radien und den Bogen berührt.')),
                  ('Figur B', b.bild('Zwei Kreise mit den Radien 9 cm und 4 cm stehen auf einer Geraden und berühren einander. d ist der Abstand ihrer Berührpunkte auf der Geraden.')),
                  ('Figur C', c.bild('Zwei gleich grosse Kreise mit Radius r stehen nebeneinander auf einer Geraden und berühren einander. Ein dritter gleich grosser Kreis liegt oben dazwischen. H ist die ganze Höhe.'))], 3, 150)


def b_inkreis():
    A, B, C = (0, 0), (40, 0), (20, 21)
    q = 60 / 7
    z = Zeichnung(6.8, -2.5, 42.5, -3.4, 23.6).eck(A, B, C, fuellung=HELL).kreis((20, q), q, ORANGE, 2, WARM).punkt((20, q), farbe=ORANGE).linie((20, q), polar(q, 0, (20, q)), ORANGE, 1.6).text((24.3, q), 'ρ', 0, -7, ORANGE)
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 90)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, B, '40 cm', -1, 13).laenge(A, C, '29 cm', 1, 12).laenge(C, B, '29 cm', 1, 12)
    return z.bild('Gleichschenkliges Dreieck ABC mit der Basis AB von 40 cm und zwei Schenkeln von 29 cm. Eingezeichnet ist der Inkreis mit Radius Rho.')


def b_halbkreise():
    A, B, C = (4, 0), (0, 10), (0, 0)
    r = math.sqrt(116) / 2
    z = Zeichnung(12.5, -5.4, 7.9, -2.5, 10.8).weg(C, (B, 5, 'rechts'), fuellung=HELL).weg(C, (A, 2, 'links'), fuellung=HELL).weg(A, (B, r, 'links'), fuellung=WARM, farbe=ORANGE).eck(A, B, C, farbe=SCHWARZ, fuellung='#fff')
    z.recht(C, A, B).laenge(B, C, 'a', -1, 12).laenge(C, A, 'b', -1, 13).laenge(A, B, 'c', -1, 12)
    return z.bild('Rechtwinkliges Dreieck mit den Katheten a und b und der Hypotenuse c. Über jeder Seite ist nach aussen ein Halbkreis gezeichnet.')


# Bilder zu 5.2-3
def b_strahlen():
    k = 7.5 / 5
    S = (0, 0)
    A, B, C, D = polar(5, 8), polar(5 * k, 8), polar(8, 48), polar(8 * k, 48)
    z = Zeichnung(17.5, -1, 9.6, -1.1, 10.2).linie(S, polar(8.4, 8)).linie(S, polar(13, 48)).linie(A, C, ORANGE).linie(B, D, ORANGE)
    z.punkt(S, 'S', 200, r=0).laenge(S, A, '5 cm', -1, 12).laenge(A, B, '2.5 cm', -1, 12).laenge(S, C, '8 cm', 1, 11).laenge(C, D, 'x', 1, 13)
    a = z.bild('Zwei Strahlen von S aus, geschnitten von zwei Parallelen. Auf dem unteren Strahl sind die Abschnitte 5 cm und 2.5 cm, auf dem oberen 8 cm und x.')
    x = math.sqrt(12 ** 2 - 10 ** 2)                                                  # die lange Strecke misst 4.8 + 7.2 = 12, die Figur ist 10 hoch
    A, B, D, C = (0, 0), (6, 0), (x - 9, 10), (x, 10)
    S = (0.4 * x, 4)
    z = Zeichnung(17, -3.2, 8.4, -1.4, 11.4).linie(A, B, ORANGE).linie(D, C, ORANGE).linie(A, C).linie(B, D).punkt(S, 'S', 0, abstand=16)
    z.laenge(A, B, '6 cm', -1, 12).laenge(D, C, '9 cm', 1, 11).laenge(A, S, '4.8 cm', 1, 11).laenge(S, C, 'y', -1, 12)
    b = z.bild('Zwei Strecken kreuzen sich in S. Ihre Enden sind unten durch eine Strecke von 6 cm und oben durch eine parallele Strecke von 9 cm verbunden. Der Abschnitt von S nach links unten ist 4.8 cm lang, der nach rechts oben heisst y.')
    S = (0, 0)
    A, B, C, D = polar(6, 4), polar(10, 4), polar(4.5, 58), polar(7.5, 58)
    z = Zeichnung(16, -2, 11.4, -1.1, 7.6).linie(S, polar(10.9, 4)).linie(S, polar(8.4, 58)).linie(A, C, ORANGE).linie(B, D, ORANGE)
    z.punkt(S, 'S', 200, r=0).laenge(S, A, '6 cm', -1, 12).laenge(A, B, '4 cm', -1, 12).laenge(S, C, '4.5 cm', 1, 11).laenge(C, D, '3 cm', 1, 11).text(polar(0.5, 0, ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)), 'g', 6, 0).text(polar(0.5, 0, ((B[0] + D[0]) / 2, (B[1] + D[1]) / 2)), 'h', 6, 0)
    c = z.bild('Zwei Strahlen von S aus, geschnitten von den Geraden g und h. Auf dem unteren Strahl sind die Abschnitte 6 cm und 4 cm, auf dem oberen 4.5 cm und 3 cm.')
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c)], 3, 150)


STRECKDREIECK = ((2, 1), (5, 2), (3, 4))


def b_strecken(loesung=False):
    m = 22
    z = Zeichnung(m, -1, 11.2, -1, 7.6)
    z.plus(*[strecke(*z.p((x, -0.6)), *z.p((x, 7)), '#d7d2c8', 1) for x in range(0, 12)], *[strecke(*z.p((-0.6, y)), *z.p((11, y)), '#d7d2c8', 1) for y in range(0, 8)])
    A, B, C = STRECKDREIECK
    if loesung:
        P = [(1.5 * x, 1.5 * y) for x, y in STRECKDREIECK]
        for Q in P:
            z.linie((0, 0), Q, GRAU, 1.2, '4 4')
        z.eck(*P, farbe=ORANGE).punkt(P[0], 'A′', 300, ORANGE).punkt(P[1], 'B′', 330, ORANGE).punkt(P[2], 'C′', 90, ORANGE)
    z.eck(A, B, C, fuellung=HELL if not loesung else 'none').punkt((0, 0), 'Z', 225).punkt(A, 'A', 135 if loesung else 215).punkt(B, 'B', 300).punkt(C, 'C', 120)
    return z.bild('Häuschenpapier mit dem Zentrum Z und dem Dreieck ABC. Von Z aus liegt A zwei Häuschen nach rechts und eines nach oben, B fünf nach rechts und zwei nach oben, C drei nach rechts und vier nach oben.'
                  + (' Dazu das gestreckte Dreieck A′B′C′, dessen Ecken auf den Strahlen von Z durch A, B und C liegen.' if loesung else ''))


def b_quadrat_hypo():
    A, B = (0, 0), (19, 0)
    # Hypotenuse 19 mit Abschnitten 4, 6, 9: Der Höhenfuss q folgt aus den ähnlichen Dreiecken 4 : 6 = q : h und 9 : 6 = p : h
    h = 19 / (4 / 6 + 9 / 6)
    C = (h * 4 / 6, h)
    z = Zeichnung(13.5, -1.4, 20.4, -2.6, 10.2).eck(A, B, C, fuellung=HELL).eck((4, 0), (10, 0), (10, 6), (4, 6), farbe=ORANGE, fuellung=WARM).recht(C, A, B)
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 90)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, (4, 0), '4 cm', -1, 13).laenge((10, 0), B, '9 cm', -1, 13).laenge((4, 0), (10, 0), 'x', -1, 13, ORANGE)
    return z.bild('Rechtwinkliges Dreieck ABC mit dem rechten Winkel oben bei C. Ein Quadrat steht auf der Hypotenuse AB, seine oberen Ecken liegen auf den Katheten. Links vom Quadrat bleiben auf AB 4 cm, rechts 9 cm. Die Quadratseite heisst x.')


def b_trapez_diag():
    A, B, C, D = (0, 0), (15, 0), (12.5, 12), (2.5, 12)
    S = (7.5, 7.2)
    z = Zeichnung(11, -1.5, 21.5, -1.9, 13.4).eck(A, B, C, D, fuellung=HELL).linie(A, C, ORANGE).linie(B, D, ORANGE).punkt(S, 'S', 0, abstand=16)
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 60), (D, 'D', 120)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, B, '15 cm', -1, 13).laenge(D, C, '10 cm', 1, 11).mass((18, 0), (18, 12), '12 cm', 0, abstand=8)
    return z.bild('Trapez ABCD mit den Parallelen AB von 15 cm und CD von 10 cm und der Höhe 12 cm. Die Diagonalen schneiden sich in S.')


def b_schichten():
    A, B, C = (0, 0), (12, 0), (4, 9)
    f = lambda P, k: (C[0] + k * (P[0] - C[0]), C[1] + k * (P[1] - C[1]))
    z = Zeichnung(15, -1.1, 13.2, -0.65, 10.2).eck(A, B, C, fuellung=HELL)
    for k in (1 / 3, 2 / 3):
        z.linie(f(A, k), f(B, k), ORANGE)
    z.gleich((A, f(A, 2 / 3)), (f(A, 2 / 3), f(A, 1 / 3)), (f(A, 1 / 3), C)).punkt(C, 'C', 90, r=0).punkt(A, 'A', 200, r=0).punkt(B, 'B', 340, r=0)
    for k, n in ((1 / 6, 'I'), (1 / 2, 'II'), (5 / 6, 'III')):
        P, Q = f(A, k if n != 'I' else 0.24), f(B, k if n != 'I' else 0.24)
        z.text(((P[0] + Q[0]) / 2, P[1]), n)
    return z.bild('Dreieck ABC, durch zwei Parallelen zu AB in drei Teile zerlegt: oben das kleine Dreieck I, darunter die Trapeze II und III. Die drei Abschnitte auf der Seite AC sind gleich lang.')


def b_teilen():
    A, B = (0, 0), (9, 0)
    w = 32
    P = [polar(1.15 * i, w) for i in range(6)]
    z = Zeichnung(27, -0.7, 9.8, -1, 3.9).linie(A, B).linie(A, polar(6.6, w), GRAU, 1.6).linie(P[5], B, ORANGE)
    T = (9 * 3 / 5, 0)
    z.linie(P[3], T, ORANGE).gleich(*[(P[i], P[i + 1]) for i in range(5)], farbe=GRAU).punkt(A, 'A', 200).punkt(B, 'B', 340).punkt(T, 'T', 270).punkt(P[3], 'P', 120).punkt(P[5], 'Q', 120)
    return z.bild('Strecke AB und ein Strahl von A schräg nach oben. Auf dem Strahl sind fünf gleich lange Strecken abgetragen, die dritte endet in P, die fünfte in Q. Q ist mit B verbunden, die Parallele dazu durch P trifft AB in T.')


def b_seitenmitten():
    q = [(0, 0), (8, 0), (8, 8), (0, 8)]
    z = Zeichnung(17, -0.5, 10, -0.9, 8.3)
    for i in range(5):
        z.eck(*q, farbe=ORANGE if i % 2 else BLAU, fuellung=WARM if i % 2 else HELL)
        q = [((q[j][0] + q[(j + 1) % 4][0]) / 2, (q[j][1] + q[(j + 1) % 4][1]) / 2) for j in range(4)]
    z.laenge((8, 0), (8, 8), '8 cm', -1, 12)
    return z.bild('Quadrat mit der Seite 8 cm. Seine vier Seitenmitten sind die Ecken eines kleineren, gedrehten Quadrats, dessen Seitenmitten die Ecken des nächsten und so weiter. Gezeichnet sind fünf Quadrate.')


def b_hoehensatz():
    A, B, C = (0, 0), (10, 0), (8, 4)
    F = (8, 0)
    z = Zeichnung(23, -0.7, 10.7, -1.6, 4.9).eck(A, B, C, fuellung=HELL).linie(C, F, ORANGE).recht(C, A, B).recht(F, A, C, 8)
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 90)):
        z.punkt(P, n, w, r=0)
    z.laenge(C, B, 'a', 1, 11).laenge(A, C, 'b', 1, 13).laenge(F, C, 'h', 1, 10, ORANGE).mass(A, F, 'q', 12).mass(F, B, 'p', 12)
    return z.bild('Rechtwinkliges Dreieck ABC mit dem rechten Winkel oben bei C. Die Höhe h teilt die Hypotenuse in q links unter der Kathete b und p rechts unter der Kathete a.')


# Bilder zu Vertiefung, Zusatz und Anwendung
def b_thales(loesung=False):
    A, B, M, C, P = (-1, 0), (1, 0), (0, 0), polar(1, 62), (0.22, 0.52)
    fenster = (-1.25, 1.25, -0.25, 1.28)
    b = Zeichnung(84, *fenster).bogen(M, 1, 0, 180, SCHWARZ, 1.6).eck(A, B, P)
    if loesung:
        u = dist(A, P)
        d = ((P[0] + 1) / u, P[1] / u)
        Q = (-1 + 2 * d[0] ** 2, 2 * d[0] * d[1])
        b.linie(P, Q, ORANGE).linie(Q, B, ORANGE).recht(Q, P, B, 9).punkt(Q, 'Q', 45)
    for S, n, w in ((A, 'A', 230), (B, 'B', 310), (P, 'P', 100)):
        b.punkt(S, n, w)
    if loesung:
        return b.bild('Halbkreis über AB mit dem Punkt P im Innern. Die Strecke AP ist bis zum Punkt Q auf dem Halbkreis verlängert, Q ist mit B verbunden, bei Q liegt ein rechter Winkel.')
    b.winkel(P, A, B, 'φ', 14)
    a = Zeichnung(84, *fenster).bogen(M, 1, 0, 180, SCHWARZ, 1.6).eck(A, B, C).linie(M, C, ORANGE).winkel(A, B, C, 'α', 22).winkel(B, C, A, 'β', 18)
    for S, n, w in ((A, 'A', 230), (B, 'B', 310), (C, 'C', 62), (M, 'M', 270)):
        a.punkt(S, n, w)
    return tafel([('Figur A', a.bild('Halbkreis über dem Durchmesser AB mit Mittelpunkt M. C liegt auf dem Halbkreis und ist mit A, B und M verbunden. Die Winkel bei A und B heissen Alpha und Beta.')),
                  ('Figur B', b.bild('Halbkreis über dem Durchmesser AB. P liegt im Innern des Halbkreises und ist mit A und B verbunden. Der Winkel APB heisst Phi.'))], 3, 150)


def b_dreiwinkel():
    w = 21
    P, M, B = (-2 * math.cos(math.radians(w)), 0), (0, 0), (1, 0)
    C, D = (P[0] / 2, math.sin(math.radians(w))), polar(4 * math.cos(math.radians(w)) ** 2 - 1, w, P)
    z = Zeichnung(74, -2.12, 1.32, -1.12, 1.22).kreis(M, 1, SCHWARZ, 1.6).linie(P, B).linie(P, D).linie(M, C, ORANGE).linie(M, D, ORANGE).gleich((P, C), bei=0.75).gleich((C, M), farbe=ORANGE)
    z.winkel(P, B, D, 'α', 40, weit=57).winkel(M, B, D, 'β', 20)
    for S, n, r in ((P, 'P', 200), (M, 'M', 270), (B, 'B', 330), (C, 'C', 105), (D, 'D', 70)):
        z.punkt(S, n, r)
    return z.bild('Kreis mit Mittelpunkt M. Von einem Punkt P links ausserhalb geht eine Gerade durch M bis zum Kreispunkt B und eine zweite Gerade unter dem Winkel Alpha, die den Kreis zuerst in C und dann in D trifft. '
                  'PC ist gleich lang wie der Radius MC. Gesucht ist der Winkel Beta zwischen MB und MD.')


def b_kreuzviereck():
    A, B, C, D, S = (-3, 0), (0, -2.4), (4.2, 0), (0, 3.2), (0, 0)
    z = Zeichnung(26, -3.7, 4.9, -3.15, 3.9).eck(A, B, C, D, fuellung=HELL).linie(A, C, ORANGE).linie(B, D, ORANGE).recht(S, C, D, 10)
    for P, n, w in ((A, 'A', 180), (B, 'B', 270), (C, 'C', 0), (D, 'D', 90)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, B, 'a', -1, 13).laenge(B, C, 'b', -1, 13).laenge(C, D, 'c', -1, 13).laenge(D, A, 'd', -1, 13)
    z.laenge(A, S, 'p', 1, 11, ORANGE).laenge(B, S, 'q', 1, 11, ORANGE).laenge(S, C, 'r', -1, 13, ORANGE).laenge(S, D, 's', 1, 11, ORANGE)
    return z.bild('Viereck ABCD mit den Seiten a, b, c und d. Die Diagonalen schneiden sich rechtwinklig. Ihre Abschnitte vom Schnittpunkt aus heissen p nach A, q nach B, r nach C und s nach D.')


def b_eingepasst():
    A, B, C, D = (0, 0), (1, 0), (1, 1), (0, 1)
    r, q = 3 - 2 * math.sqrt(2), 1 / 16
    a = Zeichnung(150, -0.1, 1.12, -0.13, 1.1).eck(A, B, C, D).bogen(A, 1, 0, 90, BLAU).kreis((1 - r, 1 - r), r, ORANGE, 2, WARM).punkt((1 - r, 1 - r), farbe=ORANGE, r=2)
    a.laenge(A, B, 'a', -1, 12).punkt(A, 'A', 215)
    b = Zeichnung(150, -0.1, 1.12, -0.13, 1.1).eck(A, B, C, D).bogen(A, 1, 0, 90, BLAU).bogen(B, 1, 90, 180, BLAU).kreis((0.5, 1 - q), q, ORANGE, 2, WARM)
    b.laenge(A, B, 'a', -1, 12).punkt(A, 'A', 215).punkt(B, 'B', 325)
    return tafel([('Figur A', a.bild('Quadrat mit der Seite a und dem Viertelkreis um die Ecke A mit Radius a. In der gegenüberliegenden Ecke liegt ein kleiner Kreis, der zwei Quadratseiten und den Viertelkreis berührt.')),
                  ('Figur B', b.bild('Quadrat mit der Seite a und den Viertelkreisen um A und um B, beide mit Radius a. Oben in der Mitte liegt ein kleiner Kreis, der die obere Quadratseite und beide Viertelkreise berührt.'))], 3, 170)


def b_goldrechteck():
    f = (1 + math.sqrt(5)) / 2
    z = Zeichnung(108, -0.18, f + 0.12, -0.24, 1.16).eck((0, 0), (f, 0), (f, 1), (0, 1), fuellung=HELL).eck((1, 0), (f, 0), (f, 1), (1, 1), farbe=ORANGE, fuellung=WARM)
    z.mass((0, 0), (f, 0), 'a', 10, abstand=11).laenge((0, 0), (0, 1), 'b', 1, 13).text((0.5, 0.5), 'Quadrat').text(((1 + f) / 2, 0.5), 'Rest')
    return z.bild('Rechteck mit der Länge a und der Breite b. Links ist ein Quadrat mit der Seite b abgetrennt, rechts bleibt ein kleineres, stehendes Rechteck als Rest.')


def b_trapezparallele():
    A, B, C, D = (0, 0), (14, 0), (11, 9), (3, 9)
    z = Zeichnung(14.5, -1.4, 19.3, -1.6, 10.4).eck(A, B, C, D, fuellung=HELL).linie((1, 3), (13, 3), ORANGE, 2.4)
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 60), (D, 'D', 120)):
        z.punkt(P, n, w, r=0)
    z.laenge(A, B, '14 cm', -1, 13).laenge(D, C, '8 cm', 1, 11).text((7, 3), 'x', 0, -4, ORANGE).mass((16.2, 0), (16.2, 9), '9 cm', 0).mass((5, 0), (5, 3), '3 cm', 0, seite=1)
    return z.bild('Trapez ABCD mit den Parallelen AB von 14 cm und CD von 8 cm und der Höhe 9 cm. 3 cm über AB verläuft eine Parallele zu AB von einem Schenkel zum anderen, sie heisst x.')


def b_zwischenkreis():
    P, Q, x = (0, 9), (12, 4), 1.44
    R = (2 * math.sqrt(9 * x), x)
    z = Zeichnung(10, -9.8, 17, -1.2, 18.6).linie((-9.6, 0), (16.6, 0), SCHWARZ, 1.6).kreis(P, 9, fuellung=HELL).kreis(Q, 4, fuellung=HELL).kreis(R, x, ORANGE, 2, WARM).punkt(P).punkt(Q).punkt(R, farbe=ORANGE, r=2)
    z.linie(P, polar(9, 120, P), BLAU, 1.6).linie(Q, polar(4, 0, Q), BLAU, 1.6).laenge(P, polar(9, 120, P), '9 cm', -1, 10).text((14, 4), '4 cm', 0, -5)
    return z.bild('Zwei Kreise mit den Radien 9 cm und 4 cm stehen auf einer Geraden und berühren einander. In der Lücke zwischen ihnen und der Geraden liegt ein kleiner Kreis, der beide Kreise und die Gerade berührt.')


def b_sechs():
    A, B, C = (0, 0), (9, 0), (2.4, 6.6)
    m = lambda P, Q: ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
    S = (3.8, 2.2)
    z = Zeichnung(24, -0.7, 9.7, -0.9, 7.3).eck(A, B, C, fuellung=HELL).linie(A, m(B, C), ORANGE).linie(B, m(C, A), ORANGE).linie(C, m(A, B), ORANGE).punkt(S)
    x, y = z.p(S)
    z.plus(name(x + 9, y - 9, 'S', SCHWARZ, 15))
    r = [A, m(A, B), B, m(B, C), C, m(C, A)]
    for i in range(6):
        P, Q = r[i], r[(i + 1) % 6]
        z.text(((P[0] + Q[0] + S[0]) / 3, (P[1] + Q[1] + S[1]) / 3), f'F{"₁₂₃₄₅₆"[i]}')
    for P, n, w in ((A, 'A', 200), (B, 'B', 340), (C, 'C', 90)):
        z.punkt(P, n, w, r=0)
    z.punkt(m(A, B), 'D', 270)
    return z.bild('Dreieck ABC mit seinen drei Seitenhalbierenden, sie schneiden sich in S. Es entstehen sechs Teildreiecke, bei A unten beginnend im Gegenuhrzeigersinn F1 bis F6. D ist die Mitte von AB, F1 und F2 liegen links und rechts von SD.')


def b_haus(loesung=0):
    O = (0, 0)
    haus = ((0, 0), (6, 0), (6, 4), (0, 4))
    if loesung == 1:
        z = Zeichnung(14, -10.6, 11, -10.6, 10.9).weg((10, 0), ((6, 4), 4, 'links'), (6, 0), O, (0, 4), (6, 4), ((0, 10), 6, 'links'), ((-10, 0), 10, 'links'), ((0, -10), 10, 'links'), ((10, 0), 10, 'links'), farbe='none', fuellung='#dff0e4')
        z.bogen(O, 10, 90, 360, GRUEN).bogen((6, 0), 4, 0, 90, GRUEN).bogen((0, 4), 6, 0, 90, GRUEN)
        z.linie(O, polar(10, 225), GRUEN, 1.4).laenge(O, polar(10, 225), '10 m', 1, 11).linie((6, 0), polar(4, 40, (6, 0)), GRUEN, 1.4).laenge((6, 0), polar(4, 40, (6, 0)), '4 m', -1, 5, bei=0.42).linie((0, 4), polar(6, 60, (0, 4)), GRUEN, 1.4).laenge((0, 4), polar(6, 60, (0, 4)), '6 m', -1, 8)
    else:
        z = Zeichnung(19, -2.2, 8.4, -1.4, 5)
    z.eck(*haus, farbe=SCHWARZ, fuellung='#e9e5dc').text((3, 2), 'Haus').punkt(O, 'S', 215, ROT, r=4)
    if not loesung:
        z.laenge((0, 0), (6, 0), '6 m', -1, 13).laenge((6, 0), (6, 4), '4 m', -1, 12)
        return z.bild('Haus von oben, ein Rechteck von 6 m auf 4 m. Die Steckdose S ist an der Ecke links unten.')
    return z.bild('Erreichbare Fläche: drei Viertel eines Kreises mit Radius 10 m um S, dazu ein Viertelkreis mit Radius 4 m um die Ecke rechts unten und ein Viertelkreis mit Radius 6 m um die Ecke links oben.')


def b_unterfuehrung():
    r = 5.44
    m = (0, 8 - r)
    w = math.degrees(math.asin(m[1] / r))
    z = Zeichnung(15.5, -6.2, 8.4, -2.2, 8.7).weg((4.8, 0), ((-4.8, 0), r, 'links', 'gross'), fuellung=HELL, farbe=SCHWARZ)
    z.linie((-6, 0), (6, 0), GRAU, 1.6).mass((-4.8, 0), (4.8, 0), '9.6 m', 14).linie((0, 0), (0, 8), GRAU, 1.3, '5 4').laenge((0, 0), (0, 8), '8 m', 1, 9)
    return z.bild('Querschnitt einer Unterführung: Kreisbogen über einer horizontalen Fahrbahn. Die Fahrbahn ist zwischen den Wänden 9.6 m breit, der höchste Punkt des Bogens liegt 8 m darüber.')


def b_wand():
    z = Zeichnung(16.5, -1.6, 9.2, -1.95, 9.4).linie((-1.2, 0), (7.4, 0), SCHWARZ, 1.6).eck((6, 0), (6.5, 0), (6.5, 4.4), (6, 4.4), farbe=SCHWARZ, fuellung='#e9e5dc', dicke=1.4)
    z.linie((0, 0), (0, 2), '#7a5230', 5).eck((-1.3, 1.6), (1.3, 1.6), (0, 9), farbe=GRUEN, fuellung='#dff0e4', dicke=1.6).linie((0, 0), (6, 0), GRAU, 4).linie((6, 0), (6, 1.5), GRAU, 4)
    z.linie((0, 9), (6, 1.5), ORANGE, 1.6, '6 4').mass((0, 0), (6, 0), '6 m', 12).mass((6.9, 0), (6.9, 1.5), '1.5 m', 0)
    return z.bild('Eine Tanne steht 6 m vor einer Hauswand. Der Sonnenstrahl über ihre Spitze trifft die Wand 1.5 m über dem Boden. Der Schatten liegt auf den 6 m Boden und auf den untersten 1.5 m der Wand.')


def b_rohre():
    P = [polar(4, 60 * i) for i in range(6)]
    z = Zeichnung(16.5, -6.5, 6.5, -6, 6)
    stuecke = [polar(2, -30, P[0])]
    for i in range(6):
        stuecke += [(polar(2, 60 * i + 30, P[i]), 2, 'links'), polar(2, 60 * i + 30, P[(i + 1) % 6])]
    z.weg(*stuecke, farbe='none', fuellung='#fdf6ee')
    for M in [(0, 0)] + P:
        z.kreis(M, 2, BLAU, 1.6, HELL).punkt(M, r=1.8)
    z.weg(*stuecke, farbe=ORANGE, dicke=4)
    z.linie((0, 0), polar(2, 90), BLAU, 1.4).text((0, 1), '2 cm', 5, 5, SCHWARZ, 'start')
    return z.bild('Querschnitt durch sieben gleich dicke Rohre, eines in der Mitte und sechs rundherum, jedes berührt seine Nachbarn. Ein Band liegt straff um das ganze Bündel. Der Rohrradius ist 2 cm.')


AUFGABEN = [

 # ══ 5.2-1 Figuren und ihre Linien beschreiben: Kern (8 Aufgaben, 31 Teile) ═══════════════════════════════
 dict(id='k1', kompetenz='5.2-1', stufe='kern', titel='Aussagen über Figuren', rechner=False, lernen='p5',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t('Jedes gleichseitige Dreieck ist auch gleichschenklig.', 'Richtig', 'Gleichschenklig heisst: Mindestens zwei Seiten sind gleich lang. Im gleichseitigen Dreieck sind es sogar drei.',
    "len({1, 1, 1}) <= 2"),
  t('In jedem Parallelogramm halbieren sich die Diagonalen, auch wenn sie verschieden lang sind.', 'Richtig',
    'Die Diagonalen bilden mit zwei gegenüberliegenden Seiten zwei Dreiecke. Diese Seiten sind gleich lang, und die Winkel an ihnen sind als Wechselwinkel an Parallelen gleich gross. Die Dreiecke sind also kongruent (wsw), darum sind ihre übrigen Seiten je gleich lang.',
    "all(gleich(schief(7, 4, 65)[0][i] + schief(7, 4, 65)[2][i], schief(7, 4, 65)[1][i] + schief(7, 4, 65)[3][i]) for i in (0, 1))"),
  t('Stehen in einem Viereck die Diagonalen senkrecht aufeinander, so ist es ein Rhombus.', 'Falsch',
    'Gegenbeispiel: ein Drachenviereck mit zwei kurzen und zwei langen Seiten. Seine Diagonalen stehen senkrecht aufeinander, aber die Seiten sind nicht alle gleich lang. Ein Rhombus entsteht erst, wenn sich die Diagonalen dazu noch halbieren.',
    "gleich(dist((0, 2), (3, 0)), dist((3, 0), (0, -5)))"),
  t('Ein Trapez kann zwei rechte Winkel haben, ohne ein Rechteck zu sein.', 'Richtig',
    r'Steht ein Schenkel senkrecht auf der einen Parallelen, dann auch auf der anderen. So entstehen zwei rechte Winkel. Der andere Schenkel darf schief sein.',
    "gleich(winkel_bei((0, 0), (5, 0), (0, 3)), 90) and gleich(winkel_bei((0, 3), (0, 0), (2, 3)), 90) and not gleich(winkel_bei((5, 0), (0, 0), (2, 3)), 90)"),
 ]),

 dict(id='k2', kompetenz='5.2-1', stufe='kern', titel='Linien am Kreis', rechner=False, lernen='p7', bild=b_kreislinien(),
  auftrag='Im Bild sind vier Linien eingezeichnet. Ordne jeder ihren Namen zu. Linie 2 ist eine Strecke, die anderen sind Geraden und gehen in beiden Richtungen weiter. Zwei Namen bleiben übrig.',
  auswahl=['Durchmesser', 'Passante', 'Radius', 'Sehne', 'Sekante', 'Tangente'], teile=[
  t('Linie 1', 'Sekante', 'Die Gerade hat zwei gemeinsame Punkte mit dem Kreis. Sie ist eine Sekante.', 'linie_am_kreis(1)'),
  t('Linie 2', 'Sehne', 'Die Strecke verbindet zwei Punkte auf dem Kreis. Sie ist eine Sehne. Ein Durchmesser ist sie nicht, weil sie nicht durch \\(M\\) geht.', 'linie_am_kreis(2)'),
  t('Linie 3', 'Tangente', 'Die Gerade berührt den Kreis in genau einem Punkt. Sie ist eine Tangente und steht senkrecht auf dem Radius zum Berührpunkt.', 'linie_am_kreis(3)'),
  t('Linie 4', 'Passante', 'Die Gerade hat keinen gemeinsamen Punkt mit dem Kreis. Sie ist eine Passante.', 'linie_am_kreis(4)'),
 ]),

 dict(id='k3', kompetenz='5.2-1', stufe='kern', titel='Winkelpaare benennen', rechner=False, lernen='p1', bild=b_kreuzungen(),
  auftrag=r'Die Geraden \(g\) und \(h\) sind parallel. Wie heissen die beiden Winkel zueinander?',
  auswahl=['Scheitelwinkel', 'Nebenwinkel', 'Stufenwinkel', 'Wechselwinkel', 'keines davon'], teile=[
  t('Winkel 2 und Winkel 6', 'Stufenwinkel', r'Beide liegen links oben an ihrer Kreuzung, also an der gleichen Stelle. Es sind Stufenwinkel. Weil \(g\) und \(h\) parallel sind, sind sie gleich gross.', 'winkelpaar(2, 6)'),
  t('Winkel 1 und Winkel 3', 'Scheitelwinkel', 'Sie liegen an derselben Kreuzung einander gegenüber. Es sind Scheitelwinkel, und sie sind gleich gross.', 'winkelpaar(1, 3)'),
  t('Winkel 3 und Winkel 5', 'Wechselwinkel', r'Beide liegen zwischen \(g\) und \(h\), aber auf verschiedenen Seiten der schneidenden Geraden. Es sind Wechselwinkel. Weil \(g\) und \(h\) parallel sind, sind sie gleich gross.', 'winkelpaar(3, 5)'),
  t('Winkel 4 und Winkel 5', 'keines davon', r'Beide liegen zwischen \(g\) und \(h\) auf derselben Seite der schneidenden Geraden. Sie sind im Allgemeinen nicht gleich gross, sondern ergeben zusammen \(180^\circ\): Winkel 4 ist der Nebenwinkel von Winkel 3, und Winkel 3 ist so gross wie Winkel 5.', 'winkelpaar(4, 5)'),
 ]),

 dict(id='k4', kompetenz='5.2-1', stufe='kern', titel='Vier Linien im Dreieck', rechner=False, lernen='p3', bild=b_dreieckslinien(),
  auftrag='Was für eine Linie ist die orange gezeichnete? Gleich lange Strecken, gleich grosse und rechte Winkel sind gekennzeichnet.',
  auswahl=['Höhe', 'Mittelsenkrechte', 'Seitenhalbierende', 'Winkelhalbierende'], teile=[
  t('Bild A', 'Winkelhalbierende', r'Die Linie teilt den Winkel bei \(C\) in zwei gleich grosse Winkel.', "dreieckslinie(LINIEN_D['C'], halbierende(LINIEN_D['A'], LINIEN_D['B'], LINIEN_D['C']))"),
  t('Bild B', 'Mittelsenkrechte', r'Die Linie geht durch die Mitte von \(AB\) und steht senkrecht auf \(AB\). Durch die Ecke \(C\) geht sie hier nicht.', "dreieckslinie((3.5, 4.4), (3.5, 0))"),
  t('Bild C', 'Höhe', r'Die Linie ist das Lot von der Ecke \(C\) auf die Seite \(AB\).', "dreieckslinie(LINIEN_D['C'], (2, 0))"),
  t('Bild D', 'Seitenhalbierende', r'Die Linie verbindet die Ecke \(C\) mit der Mitte der Seite \(AB\). Senkrecht auf \(AB\) steht sie hier nicht.', "dreieckslinie(LINIEN_D['C'], (3.5, 0))"),
 ]),

 dict(id='k5', kompetenz='5.2-1', stufe='kern', titel='Welcher Punkt ist es?', rechner=False, lernen='p3',
  auftrag='Welcher besondere Punkt des Dreiecks ist gesucht?',
  auswahl=['Höhenschnittpunkt', 'Inkreismittelpunkt', 'Schwerpunkt', 'Umkreismittelpunkt'], teile=[
  t('Eine dreieckige Scheibe aus Karton soll horizontal auf einer Nadelspitze liegen bleiben.', 'Schwerpunkt',
    'Eine gleichmässig dicke Scheibe bleibt im Gleichgewicht, wenn man sie im Schwerpunkt stützt. Dort schneiden sich die drei Seitenhalbierenden.', "'Schwerpunkt'"),
  t('Ein Brunnen soll in einem dreieckigen Park stehen und von allen drei geraden Rändern gleich weit entfernt sein.', 'Inkreismittelpunkt',
    'Gleich weit von zwei Seiten entfernt sind die Punkte auf der Winkelhalbierenden. Der Schnittpunkt der drei Winkelhalbierenden ist der Inkreismittelpunkt.', "'Inkreismittelpunkt'"),
  t('Eine Sirene soll von drei Dörfern, die nicht auf einer Geraden liegen, gleich weit entfernt sein.', 'Umkreismittelpunkt',
    'Gleich weit von zwei Punkten entfernt sind die Punkte auf ihrer Mittelsenkrechten. Der Schnittpunkt der drei Mittelsenkrechten ist der Umkreismittelpunkt.', "'Umkreismittelpunkt'"),
  t('Im rechtwinkligen Dreieck fällt dieser Punkt mit der Ecke zusammen, bei der der rechte Winkel liegt.', 'Höhenschnittpunkt',
    'Die beiden Katheten sind selbst Höhen, denn sie stehen senkrecht aufeinander. Sie schneiden sich in der Ecke mit dem rechten Winkel. Also liegt dort der Höhenschnittpunkt.', "'Höhenschnittpunkt'"),
 ]),

 dict(id='k6', kompetenz='5.2-1', stufe='kern', titel='Wie viele Dreiecke?', rechner=False, lernen='p3',
  auftrag=r'Wie viele verschiedene Dreiecke \(ABC\) passen zu den Angaben? Kongruente Dreiecke zählen als eines. Die Seite \(a\) liegt der Ecke \(A\) gegenüber und so weiter.',
  auswahl=['keines', 'genau eines', 'zwei', 'unendlich viele'], teile=[
  t(r'\(a = 7\text{ cm}\), \(b = 9\text{ cm}\), \(c = 17\text{ cm}\)', 'keines', r'Die zwei kürzeren Seiten sind zusammen \(7 + 9 = 16\) Zentimeter lang, also kürzer als \(c\). Sie erreichen einander nicht.', 'dreiecke(a=7, b=9, c=17)'),
  t(r'\(a = 10\text{ cm}\), \(b = 6\text{ cm}\), \(\alpha = 70^\circ\)', 'genau eines', r'Der Winkel \(\alpha\) liegt der Seite \(a\) gegenüber, und das ist die längere der beiden Seiten. Dann ist das Dreieck eindeutig (Ssw).', 'dreiecke(a=10, b=6, alpha=70)', dict(alpha='70*pi/180')),
  t(r'\(\alpha = 45^\circ\), \(\beta = 62^\circ\), \(\gamma = 73^\circ\)', 'unendlich viele', r'Die Winkelsumme stimmt: \(45^\circ + 62^\circ + 73^\circ = 180^\circ\). Die Winkel legen aber nur die Form fest, nicht die Grösse. Alle passenden Dreiecke sind ähnlich zueinander.', 'dreiecke(alpha=45, beta=62, gamma=73)', dict(alpha='45*pi/180', beta='62*pi/180', gamma='73*pi/180')),
  t(r'\(a = 6\text{ cm}\), \(c = 9\text{ cm}\), \(\alpha = 30^\circ\)', 'zwei', r'Der Winkel liegt der kürzeren Seite gegenüber, es kommt also auf die Längen an. Das Lot von \(B\) auf den anderen Schenkel von \(\alpha\) ist halb so lang wie \(c\) (halbes gleichseitiges Dreieck), also \(4.5\text{ cm}\). Die Seite \(a\) ist länger als das Lot und kürzer als \(c\). Darum trifft der Kreis um \(B\) mit Radius \(6\text{ cm}\) den Schenkel zweimal.', 'dreiecke(a=6, c=9, alpha=30)', dict(alpha='30*pi/180')),
 ]),

 dict(id='k7', kompetenz='5.2-1', stufe='kern', titel='Kreise am Viereck', rechner=False, lernen='p5',
  auftrag='Hat das Viereck einen Umkreis (durch alle vier Ecken) oder einen Inkreis (berührt alle vier Seiten)?',
  auswahl=['nur einen Umkreis', 'nur einen Inkreis', 'beides', 'keines von beiden'], teile=[
  t(r'Rhombus mit der Seite \(5\text{ cm}\) und einem Winkel von \(70^\circ\)', 'nur einen Inkreis', r'Alle Seiten sind gleich lang, also ist \(a + c = b + d\): Es gibt einen Inkreis. Gegenüberliegende Winkel sind gleich gross, zusammen \(2 \cdot 70^\circ = 140^\circ\) statt \(180^\circ\). Es gibt keinen Umkreis.', 'viereck_kreise(*schief(5, 5, 70))', dict(a='5', b='5', c='5', d='5')),
  t(r'Gleichschenkliges Trapez mit den Parallelen \(9\text{ cm}\) und \(3\text{ cm}\) und Schenkeln von \(5\text{ cm}\)', 'nur einen Umkreis', r'Winkel am gleichen Schenkel ergeben zusammen \(180^\circ\). Weil das Trapez symmetrisch ist, gilt das auch für gegenüberliegende Winkel: Es gibt einen Umkreis. Die Seitensummen sind verschieden, \(9 + 3 = 12\) und \(5 + 5 = 10\). Es gibt keinen Inkreis.', 'viereck_kreise(*trapez(9, 3, 5))'),
  t(r'Gleichschenkliges Trapez mit den Parallelen \(9\text{ cm}\) und \(3\text{ cm}\) und Schenkeln von \(6\text{ cm}\)', 'beides', r'Einen Umkreis hat jedes gleichschenklige Trapez. Hier stimmen auch die Seitensummen überein: \(9 + 3 = 6 + 6\). Darum gibt es auch einen Inkreis.', 'viereck_kreise(*trapez(9, 3, 6))'),
  t(r'Parallelogramm mit den Seiten \(7\text{ cm}\) und \(4\text{ cm}\) und einem Winkel von \(50^\circ\)', 'keines von beiden', r'Gegenüberliegende Winkel ergeben \(2 \cdot 50^\circ = 100^\circ\), nicht \(180^\circ\). Die Seitensummen sind \(7 + 7 = 14\) und \(4 + 4 = 8\). Es gibt weder Umkreis noch Inkreis.', 'viereck_kreise(*schief(7, 4, 50))'),
 ]),

 dict(id='k8', kompetenz='5.2-1', stufe='kern', titel='Die vierte Ecke', rechner=False, lernen='p5', bild=b_drei_punkte(),
  auftrag=r'Gegeben sind die Ecken \(A(-2 \mid 1)\), \(B(2 \mid -1)\) und \(C(4 \mid 3)\) eines Vierecks \(ABCD\).', teile=[
  t(r'Bestimme die Ecke \(D\) so, dass \(ABCD\) ein Parallelogramm ist.', r'\(D(0 \mid 5)\)', r'Im Parallelogramm ist \(AD\) parallel zu \(BC\) und gleich lang. Von \(B\) nach \(C\) geht es zwei nach rechts und vier nach oben. Derselbe Weg führt von \(A\) nach \(D(0 \mid 5)\).', 'punkt(-2 + 4 - 2, 1 + 3 + 1)', dict(D='(0, 5)')),
  t('Welches besondere Parallelogramm ist entstanden? Begründe mit Längen.', 'Ein Quadrat', r'Seiten und Diagonale mit Pythagoras:\[ \overline{AB}^2 = 4^2 + 2^2 = 20 \]\[ \overline{BC}^2 = 2^2 + 4^2 = 20 \]\[ \overline{AC}^2 = 6^2 + 2^2 = 40 \]Benachbarte Seiten sind gleich lang. Wegen \(20 + 20 = 40\) gilt im Dreieck \(ABC\) der Satz des Pythagoras, also ist der Winkel bei \(B\) ein rechter. Ein Parallelogramm mit gleich langen Seiten und einem rechten Winkel ist ein Quadrat.',
    'gleich(dist((-2, 1), (2, -1)), dist((2, -1), (4, 3))) and gleich(winkel_bei((2, -1), (-2, 1), (4, 3)), 90)', dict(str_AB='sqrt(20)', str_BC='sqrt(20)', str_AC='sqrt(40)')),
  t(r'Bestimme Mittelpunkt \(M\) und Radius \(r\) des Umkreises.', r'\(M(1 \mid 2)\), \(r = \sqrt{10}\)', r'Der Mittelpunkt des Umkreises ist die Mitte der Diagonalen \(AC\):\[ \frac{-2 + 4}{2} = 1 \]\[ \frac{1 + 3}{2} = 2 \]Also \(M(1 \mid 2)\). Von \(M\) nach \(C\) geht es drei nach rechts und eins nach oben:\[ r = \sqrt{3^2 + 1^2} = \sqrt{10} \]', '(punkt((-2 + 4)/2, (1 + 3)/2), dist((1, 2), (4, 3)))', dict(M='(1, 2)', r='sqrt(10)')),
 ]),

 # ══ 5.2-2 Winkel, Längen und Flächen berechnen: Kern (19 Aufgaben, 52 Teile) ═════════════════════════════════
 dict(id='k9', kompetenz='5.2-2', stufe='kern', titel='Gesuchte Winkel', rechner=False, lernen='p1', bild=b_winkelfiguren(),
  auftrag=r'Berechne den Winkel \(x\). In Figur A sind \(g\) und \(h\) parallel. Gleich grosse Winkel und gleich lange Strecken sind gekennzeichnet.', terme=False, teile=[
  t('Figur A', r'\(x = 87^\circ\)', r'Zeichne durch den Knick eine Parallele zu \(g\) und \(h\). Sie teilt \(x\) in zwei Winkel. Der obere ist Wechselwinkel zu \(35^\circ\), der untere Wechselwinkel zu \(52^\circ\):\[ x = 35^\circ + 52^\circ = 87^\circ \]', '35 + 52', dict(x='grad(87)')),
  t('Figur B', r'\(x = 62^\circ\)', r'Der Winkel \(83^\circ\) ist Aussenwinkel des Dreiecks \(ABD\), also so gross wie die beiden Innenwinkel bei \(A\) und \(B\) zusammen. Der halbe Winkel bei \(B\) misst\[ 83^\circ - 48^\circ = 35^\circ \]Der ganze Winkel bei \(B\) misst \(2 \cdot 35^\circ = 70^\circ\). Mit der Winkelsumme im Dreieck \(ABC\):\[ x = 180^\circ - 48^\circ - 70^\circ = 62^\circ \]', '180 - 48 - 2*(83 - 48)', dict(x='grad(62)')),
  t('Figur C', r'\(x = 24^\circ\)', r'Das Dreieck \(ABC\) ist gleichschenklig. Seine Basiswinkel bei \(B\) und \(C\) messen\[ \frac{180^\circ - 44^\circ}{2} = 68^\circ \]Auch das Dreieck \(BCD\) ist gleichschenklig, mit der Spitze \(B\). Seine Basiswinkel bei \(C\) und \(D\) sind gleich gross, also beide \(68^\circ\). Der Winkel \(CBD\) misst \(180^\circ - 2 \cdot 68^\circ = 44^\circ\).\[ x = 68^\circ - 44^\circ = 24^\circ \]',
    '(180 - 44)/2 - (180 - 2*(180 - 44)/2)', dict(x='grad(24)')),
 ]),

 dict(id='k10', kompetenz='5.2-2', stufe='kern', titel='Drei Linien aus einer Ecke', rechner=False, lernen='p1', bild=b_drei_von_c(),
  auftrag=r'Im Dreieck \(ABC\) liegt bei \(C\) der rechte Winkel, und es ist \(\alpha = 28^\circ\). Von \(C\) aus sind die Seitenhalbierende \(s_c\), die Winkelhalbierende \(w_\gamma\) und die Höhe \(h_c\) gezeichnet. Wie gross ist der Winkel …', teile=[
  t(r'… zwischen der Seite \(AC\) und \(h_c\)?', r'\(62^\circ\)', r'Der Fusspunkt der Höhe, \(A\) und \(C\) bilden ein rechtwinkliges Dreieck. Seine spitzen Winkel ergeben zusammen \(90^\circ\):\[ 90^\circ - 28^\circ = 62^\circ \]', '90 - 28', terme=False),
  t(r'… zwischen \(w_\gamma\) und \(h_c\)?', r'\(17^\circ\)', r'Die Winkelhalbierende bildet mit der Seite \(AC\) den Winkel \(\frac{90^\circ}{2} = 45^\circ\), die Höhe den Winkel \(62^\circ\).\[ 62^\circ - 45^\circ = 17^\circ \]', '90 - 28 - 45', terme=False),
  t(r'… zwischen \(s_c\) und \(w_\gamma\)? Beachte, dass der Umkreismittelpunkt hier auf \(AB\) liegt.', r'\(17^\circ\)', r'Wegen des rechten Winkels bei \(C\) ist \(AB\) ein Durchmesser des Umkreises (Satz des Thales). Die Mitte \(M\) von \(AB\) ist sein Mittelpunkt, also ist \(\overline{MA} = \overline{MC}\). Im gleichschenkligen Dreieck \(AMC\) ist der Winkel bei \(C\) gleich gross wie der bei \(A\), nämlich \(28^\circ\).\[ 45^\circ - 28^\circ = 17^\circ \]Die Winkelhalbierende halbiert hier also auch den Winkel zwischen \(s_c\) und \(h_c\).', '45 - 28', dict(str_MA='5', str_MC='5'), terme=False),
 ]),

 dict(id='k11', kompetenz='5.2-2', stufe='kern', titel='Winkel im und am Kreis', rechner=False, lernen='p2', bild=b_am_kreis(),
  auftrag=r'\(M\) ist der Mittelpunkt des Kreises, \(t\) eine Tangente. Berechne den Winkel \(x\).', terme=False, teile=[
  t('Figur A', r'\(x = 104^\circ\)', r'Zeichne den Radius \(MQ\). Er teilt das Viereck in zwei gleichschenklige Dreiecke, denn \(MA\), \(MQ\) und \(MB\) sind Radien. Bei \(Q\) liegen darum nochmals \(71^\circ\) und \(57^\circ\), zusammen \(128^\circ\). Die Winkelsumme im Viereck ist \(360^\circ\):\[ x = 360^\circ - 71^\circ - 57^\circ - 128^\circ = 104^\circ \]', '(180 - 2*71) + (180 - 2*57)', dict(x='grad(104)')),
  t('Figur B', r'\(x = 33^\circ\)', r'\(AB\) ist ein Durchmesser, also liegt bei \(C\) ein rechter Winkel (Satz des Thales). Der Winkel \(CAB\) misst \(90^\circ - 33^\circ = 57^\circ\). Die Tangente steht senkrecht auf dem Radius \(MA\):\[ x = 90^\circ - 57^\circ = 33^\circ \]', '90 - (90 - 33)', dict(x='grad(33)')),
  t('Figur C', r'\(x = 34^\circ\)', r'Im Sehnenviereck ergeben gegenüberliegende Winkel zusammen \(180^\circ\). Der Winkel \(DAB\) misst also \(180^\circ - 124^\circ = 56^\circ\). \(AB\) ist ein Durchmesser, darum ist der Winkel \(ADB\) ein rechter (Satz des Thales).\[ x = 180^\circ - 90^\circ - 56^\circ = 34^\circ \]', '90 - (180 - 124)', dict(x='grad(34)')),
 ]),

 dict(id='k12', kompetenz='5.2-2', stufe='kern', titel='Regelmässige Vielecke', rechner=False, lernen='p6',
  auftrag='Berechne.', terme=False, teile=[
  t('Zentriwinkel und Innenwinkel des regelmässigen Neunecks', r'Zentriwinkel \(40^\circ\), Innenwinkel \(140^\circ\)', r'Der Vollwinkel wird in neun gleiche Teile geteilt: \(\frac{360^\circ}{9} = 40^\circ\). Der Innenwinkel besteht aus zwei Basiswinkeln eines Teildreiecks, zusammen \(180^\circ - 40^\circ = 140^\circ\).', '(360/9, (9 - 2)*180/9)'),
  t(r'Die Winkelsumme eines Vielecks ist \(2340^\circ\). Wie viele Ecken hat es?', r'\(n = 15\)', r'\[ (n - 2) \cdot 180^\circ = 2340^\circ \]\[ n - 2 = 13 \]\[ n = 15 \]', '2340/180 + 2'),
  t(r'Um einen Punkt herum liegen ohne Lücke ein Quadrat, ein regelmässiges Fünfeck und ein regelmässiges \(n\)-Eck. Bestimme \(n\).', r'\(n = 20\)', r'Innenwinkel des Fünfecks: \(\frac{(5 - 2) \cdot 180^\circ}{5} = 108^\circ\). Für das \(n\)-Eck bleibt\[ 360^\circ - 90^\circ - 108^\circ = 162^\circ \]Sein Zentriwinkel ist \(180^\circ - 162^\circ = 18^\circ\).\[ n = \frac{360^\circ}{18^\circ} = 20 \]', 'next(k for k in range(3, 100) if gleich((k - 2)*180/k + 90 + 108, 360))'),
 ], lang=True),


 dict(id='k13', kompetenz='5.2-2', stufe='kern', titel='Exakte Längen', rechner=False, lernen='p4',
  auftrag='Gib die Resultate exakt an, also mit Wurzeln.', terme=False, teile=[
  t(r'Ein gleichseitiges Dreieck ist \(6\text{ cm}\) hoch. Berechne Seite \(s\) und Flächeninhalt \(A\).', r'\(s = 4\sqrt{3}\text{ cm}\), \(A = 12\sqrt{3}\text{ cm}^2\)', r'Die Höhe halbiert die Grundseite. Pythagoras im halben Dreieck:\[ s^2 = 6^2 + \left(\frac{s}{2}\right)^2 \]\[ \frac{3}{4}s^2 = 36 \]\[ s^2 = 48 \]\[ s = \sqrt{48} = 4\sqrt{3} \]\[ A = \frac{1}{2} \cdot 4\sqrt{3} \cdot 6 = 12\sqrt{3} \]', '(6*2/sqrt(3), 6*2/sqrt(3)*6/2)'),
  t(r'Ein rechtwinkliges Dreieck hat einen Winkel von \(30^\circ\). Die längere Kathete misst \(15\text{ cm}\). Berechne die kürzere Kathete \(a\) und die Hypotenuse \(c\).', r'\(a = 5\sqrt{3}\text{ cm}\), \(c = 10\sqrt{3}\text{ cm}\)', r'Es ist ein halbes gleichseitiges Dreieck, darum ist \(c = 2a\). Mit Pythagoras:\[ a^2 + 15^2 = (2a)^2 \]\[ 3a^2 = 225 \]\[ a = \sqrt{75} = 5\sqrt{3} \]\[ c = 2 \cdot 5\sqrt{3} = 10\sqrt{3} \]', '(15*tand(30), 15/cosd(30))'),
  t(r'Ein gleichschenklig-rechtwinkliges Dreieck hat eine Hypotenuse von \(14\text{ cm}\). Berechne die Kathete \(a\) und den Flächeninhalt \(A\).', r'\(a = 7\sqrt{2}\text{ cm}\), \(A = 49\text{ cm}^2\)', r'Beide Katheten sind gleich lang:\[ a^2 + a^2 = 14^2 \]\[ a = \sqrt{98} = 7\sqrt{2} \]\[ A = \frac{1}{2} \cdot a^2 = \frac{1}{2} \cdot 98 = 49 \]', '(14*sind(45), (14*sind(45))**2/2)'),
 ], lang=True),

 dict(id='k14', kompetenz='5.2-2', stufe='kern', titel='Das regelmässige Achteck', rechner=False, lernen='p6', bild=b_achteck(),
  auftrag=r'Ein regelmässiges Achteck hat den Umkreisradius \(r\). Drücke exakt durch \(r\) aus. Zeichne dazu im getönten Dreieck die Höhe auf einen der beiden Radien ein.', terme=False, teile=[
  t(r'Den Flächeninhalt \(A\) des Achtecks', r'\(A = 2r^2\sqrt{2}\)', r'Der Winkel des getönten Dreiecks bei \(M\) misst \(\frac{360^\circ}{8} = 45^\circ\). Die Höhe \(h\) auf den einen Radius bildet mit dem anderen Radius ein gleichschenklig-rechtwinkliges Dreieck mit der Hypotenuse \(r\):\[ h^2 + h^2 = r^2 \]\[ h = \frac{r}{\sqrt{2}} = \frac{r\sqrt{2}}{2} \]\[ A = 8 \cdot \frac{1}{2} \cdot r \cdot \frac{r\sqrt{2}}{2} = 2r^2\sqrt{2} \]', '8*r**2*sind(45)/2', dict(h='r/sqrt(2)', A='2*r**2*sqrt(2)')),
  t(r'Die Seite \(s\) des Achtecks', r'\(s = r\sqrt{2 - \sqrt{2}}\)', r'Der Fusspunkt der Höhe teilt den Radius in zwei Teile. Der Teil bei \(M\) ist gleich lang wie die Höhe, \(\frac{r\sqrt{2}}{2}\). Es bleibt der Rest \(r - \frac{r\sqrt{2}}{2}\). Pythagoras im anderen Teildreieck:\[ s^2 = \left(\frac{r\sqrt{2}}{2}\right)^2 + \left(r - \frac{r\sqrt{2}}{2}\right)^2 \]\[ s^2 = \frac{r^2}{2} + r^2 - r^2\sqrt{2} + \frac{r^2}{2} \]\[ s^2 = 2r^2 - r^2\sqrt{2} \]\[ s = r\sqrt{2 - \sqrt{2}} \]', '2*r*sind(22.5)', dict(s='r*sqrt(2 - sqrt(2))')),
 ]),

 dict(id='k15', kompetenz='5.2-2', stufe='kern', titel='Rechtwinkliges Trapez', rechner=False, lernen='p4', bild=b_trapez_recht(),
  auftrag=r'Das Trapez \(ABCD\) hat bei \(A\) und \(D\) rechte Winkel.', teile=[
  t(r'Berechne die Diagonale \(\overline{AC}\) exakt.', r'\(6\sqrt{5}\text{ cm}\)', r'Im rechtwinkligen Dreieck \(ACD\) ist \(AC\) die Hypotenuse:\[ \overline{AC} = \sqrt{12^2 + 6^2} = \sqrt{180} = 6\sqrt{5} \]', 'dist((0, 0), (12, 6))', dict(str_AC='sqrt(180)'), terme=False),
  t(r'Berechne den Schenkel \(\overline{BC}\) exakt.', r'\(3\sqrt{5}\text{ cm}\)', r'Das Lot von \(C\) auf \(AB\) ist \(6\text{ cm}\) lang. Sein Fusspunkt ist \(15 - 12 = 3\) Zentimeter von \(B\) entfernt.\[ \overline{BC} = \sqrt{3^2 + 6^2} = \sqrt{45} = 3\sqrt{5} \]', 'dist((15, 0), (12, 6))', dict(str_BC='sqrt(45)'), terme=False),
  t(r'Zeige, dass \(AC\) und \(BC\) senkrecht aufeinander stehen.', r'\(180 + 45 = 15^2\)', r'Im Dreieck \(ABC\) ist \(AB\) die längste Seite. Der Vergleich gibt\[ \overline{AC}^2 + \overline{BC}^2 = 180 + 45 = 225 \]\[ 15^2 = 225 \]Beide Zahlen sind gleich. Nach der Umkehrung des Satzes von Pythagoras liegt der Seite \(AB\) ein rechter Winkel gegenüber, also bei \(C\).', '(dist((0, 0), (15, 0))**2, gleich(winkel_bei((12, 6), (0, 0), (15, 0)), 90))', dict(str_AC='sqrt(180)', str_BC='sqrt(45)'), terme=False),
 ]),

 dict(id='k16', kompetenz='5.2-2', stufe='kern', titel='Vierecke rückwärts', rechner=True, lernen='p5',
  auftrag='Berechne die gesuchten Grössen.', terme=False, teile=[
  t(r'Ein Parallelogramm hat den Umfang \(40\text{ cm}\). Seine Höhen sind \(h_a = 6\text{ cm}\) und \(h_b = 9\text{ cm}\). Gesucht sind die Seiten \(a\) und \(b\).', r'\(a = 12\text{ cm}\), \(b = 8\text{ cm}\)', r'Beide Höhen führen auf dieselbe Fläche, und die beiden Seiten sind zusammen halb so lang wie der Umfang:\[ 6a = 9b \]\[ a + b = 20 \]Aus der ersten Gleichung folgt \(a = 1.5b\). Eingesetzt:\[ 2.5b = 20 \]\[ b = 8 \]\[ a = 1.5 \cdot 8 = 12 \]', '(20*9/(6 + 9), 20*6/(6 + 9))', dict(h_a='6', h_b='9')),
  t(r'Ein gleichschenkliges Trapez hat die Parallele \(a = 15\text{ cm}\), an ihr zwei Winkel von \(60^\circ\) und Schenkel von \(6\text{ cm}\). Gesucht sind die andere Parallele \(c\) und der Flächeninhalt \(A\), beide exakt.', r'\(c = 9\text{ cm}\), \(A = 36\sqrt{3}\text{ cm}^2\)', r'Die Lote von den oberen Ecken auf \(a\) schneiden links und rechts ein halbes gleichseitiges Dreieck mit der Seite \(6\text{ cm}\) ab. Seine Katheten sind \(3\text{ cm}\) und \(3\sqrt{3}\text{ cm}\) lang.\[ c = 15 - 2 \cdot 3 = 9 \]\[ h = 3\sqrt{3} \]\[ A = \frac{15 + 9}{2} \cdot 3\sqrt{3} = 36\sqrt{3} \]', '(15 - 2*6*cosd(60), (15 + 15 - 2*6*cosd(60))/2*6*sind(60))', dict(a='15', h='6*sind(60)')),
  t(r'Ein Rhombus hat die Seite \(6.5\text{ cm}\) und die Diagonale \(e = 6.6\text{ cm}\). Gesucht sind die andere Diagonale \(f\) und der Flächeninhalt \(A\).', r'\(f = 11.2\text{ cm}\), \(A = 36.96\text{ cm}^2\)', r'Die Diagonalen stehen senkrecht aufeinander und halbieren sich. Halbe Diagonalen und Seite bilden ein rechtwinkliges Dreieck:\[ \frac{f}{2} = \sqrt{6.5^2 - 3.3^2} \][[√(6.5²−3.3²)|5.6]]\[ f = 2 \cdot 5.6 = 11.2 \]\[ A = \frac{6.6 \cdot 11.2}{2} = 36.96 \]', '(2*sqrt(6.5**2 - 3.3**2), 6.6*sqrt(6.5**2 - 3.3**2))', dict(e='6.6')),
 ], lang=True),

 dict(id='k17', kompetenz='5.2-2', stufe='kern', titel='Bogen und Sektor', rechner=False, lernen='p8',
  auftrag=r'Gib die Resultate exakt an. \(r\) ist der Radius, \(\varphi\) der Zentriwinkel, \(b\) die Bogenlänge, \(A\) die Sektorfläche.', terme=False, teile=[
  t(r'\(r = 9\text{ cm}\), \(\varphi = 80^\circ\). Gesucht: \(b\) und \(A\)', r'\(b = 4\pi\text{ cm}\), \(A = 18\pi\text{ cm}^2\)', r'Der Sektor ist der Anteil \(\frac{80^\circ}{360^\circ} = \frac{2}{9}\) des Kreises.\[ b = \frac{2}{9} \cdot 2\pi \cdot 9 = 4\pi \]\[ A = \frac{2}{9} \cdot \pi \cdot 9^2 = 18\pi \]', '(grad(80)*9, grad(80)*81/2)', dict(varphi='grad(80)', r='9')),
  t(r'\(A = 30\pi\text{ cm}^2\), \(r = 12\text{ cm}\). Gesucht: \(\varphi\)', r'\(\varphi = 75^\circ\)', r'Der ganze Kreis hat die Fläche \(\pi \cdot 12^2 = 144\pi\). Der Sektor ist davon der Anteil\[ \frac{30\pi}{144\pi} = \frac{5}{24} \]\[ \varphi = \frac{5}{24} \cdot 360^\circ = 75^\circ \]', '30/144*360', dict(varphi='grad(75)', r='12', A='30*pi')),
  t(r'\(b = 6\pi\text{ cm}\), \(\varphi = 135^\circ\). Gesucht: \(r\)', r'\(r = 8\text{ cm}\)', r'Der Bogen ist der Anteil \(\frac{135^\circ}{360^\circ} = \frac{3}{8}\) des Kreisumfangs.\[ \frac{3}{8} \cdot 2\pi r = 6\pi \]\[ \frac{3}{4}r = 6 \]\[ r = 8 \]', '6*pi/grad(135)', dict(varphi='grad(135)', b='6*pi', r='8')),
 ]),


 dict(id='k18', kompetenz='5.2-2', stufe='kern', titel='Kreissegmente', rechner=False, lernen='p8', bild=b_segment(),
  auftrag=r'Eine Sehne schneidet von einem Kreis mit dem Radius \(r\) ein Segment ab. Dazu gehört der Zentriwinkel \(\varphi\). Rechne exakt. Zeichne jeweils eine eigene Skizze, das Bild zeigt nur die Bezeichnungen.', teile=[
  t(r'\(r = 4\text{ cm}\), \(\varphi = 90^\circ\): Flächeninhalt \(A\) und Umfang \(U\) des Segments', r'\(A = (4\pi - 8)\text{ cm}^2\), \(U = (2\pi + 4\sqrt{2})\text{ cm}\)', r'Segment gleich Sektor minus Dreieck. Der Sektor ist ein Viertelkreis, das Dreieck rechtwinklig mit zwei Katheten von \(4\text{ cm}\).\[ A = \frac{1}{4} \cdot \pi \cdot 4^2 - \frac{1}{2} \cdot 4 \cdot 4 = 4\pi - 8 \]Zum Umfang gehören Bogen und Sehne:\[ U = \frac{1}{4} \cdot 2\pi \cdot 4 + \sqrt{4^2 + 4^2} = 2\pi + 4\sqrt{2} \]', '(4**2/2*(grad(90) - sind(90)), 4*grad(90) + 2*4*sind(45))', dict(varphi='grad(90)', r='4')),
  t(r'\(r = 3\text{ cm}\), \(\varphi = 120^\circ\): Flächeninhalt \(A\) des Segments', r'\(A = \left(3\pi - \frac{9\sqrt{3}}{4}\right)\text{ cm}^2\)', r'Die Höhe von \(M\) auf die Sehne teilt das Dreieck in zwei halbe gleichseitige Dreiecke mit der Hypotenuse \(3\text{ cm}\). Die Höhe ist \(h = \frac{3}{2}\), die halbe Sehne \(\frac{3\sqrt{3}}{2}\).\[ A_{\text{Dreieck}} = \frac{3\sqrt{3}}{2} \cdot \frac{3}{2} = \frac{9\sqrt{3}}{4} \]\[ A_{\text{Sektor}} = \frac{1}{3} \cdot \pi \cdot 3^2 = 3\pi \]\[ A = 3\pi - \frac{9\sqrt{3}}{4} \]', '3**2/2*(grad(120) - sind(120))', dict(varphi='grad(120)', r='3', h='1.5', A_Dreieck='9*sqrt(3)/4', A_Sektor='3*pi')),
  t(r'\(r = 4\text{ cm}\), \(\varphi = 270^\circ\): Flächeninhalt \(A\) des Segments', r'\(A = (12\pi + 8)\text{ cm}^2\)', r'Der Zentriwinkel ist grösser als \(180^\circ\). Darum kommt das Dreieck zum Sektor dazu:\[ A = \frac{3}{4} \cdot \pi \cdot 4^2 + \frac{1}{2} \cdot 4 \cdot 4 = 12\pi + 8 \]', '4**2/2*(grad(270) - sind(270))', dict(varphi='grad(270)', r='4')),
 ], lang=True),

 dict(id='k19', kompetenz='5.2-2', stufe='kern', titel='Kreis, Ring und Sechseck', rechner=False, lernen='p8', bild=b_ringstueck(),
  auftrag='Rechne exakt. Das Bild zeigt die Bezeichnungen zu c), der Winkel ist dort nicht massstäblich.', terme=False, teile=[
  t(r'Ein Kreis hat den gleichen Flächeninhalt wie ein Ring mit den Radien \(7\text{ cm}\) und \(25\text{ cm}\). Wie gross ist sein Radius \(x\)?', r'\(x = 24\text{ cm}\)', r'\[ \pi x^2 = \pi \cdot 25^2 - \pi \cdot 7^2 \]\[ x^2 = 625 - 49 = 576 \]\[ x = 24 \]', 'sqrt(25**2 - 7**2)', dict(x='24')),
  t('Der Inkreis eines regelmässigen Sechsecks berührt alle sechs Seiten. Welchen Anteil der Sechseckfläche bedeckt er?', r'\(\frac{\pi\sqrt{3}}{6}\)', r'Das Sechseck mit der Seite \(s\) besteht aus sechs gleichseitigen Dreiecken. Der Radius des Inkreises ist die Höhe eines solchen Dreiecks:\[ \rho = \frac{s\sqrt{3}}{2} \]\[ A_{\text{Kreis}} = \pi\rho^2 = \frac{3\pi s^2}{4} \]\[ A_{\text{Sechseck}} = 6 \cdot \frac{s^2\sqrt{3}}{4} = \frac{3\sqrt{3}\,s^2}{2} \]\[ \frac{A_{\text{Kreis}}}{A_{\text{Sechseck}}} = \frac{\pi}{2\sqrt{3}} = \frac{\pi\sqrt{3}}{6} \]Das sind etwa \(91\,\%\).', 'pi*cosd(30)**2/(6*sind(60)/2)', dict(rho='s*sqrt(3)/2', A_Kreis='3*pi*s**2/4', A_Sechseck='3*sqrt(3)*s**2/2')),
  t(r'Ein Ringstück hat die Radien \(r = 6\text{ cm}\) und \(R = 9\text{ cm}\) und den Flächeninhalt \(15\pi\text{ cm}^2\). Wie gross ist der Zentriwinkel \(\varphi\)?', r'\(\varphi = 120^\circ\)', r'Der ganze Ring hat die Fläche\[ \pi \cdot 9^2 - \pi \cdot 6^2 = 45\pi \]Das Ringstück ist \(\frac{15\pi}{45\pi} = \frac{1}{3}\) davon.\[ \varphi = \frac{1}{3} \cdot 360^\circ = 120^\circ \]', '15/(81 - 36)*360', dict(varphi='grad(120)', r='6', R='9')),
 ], lang=True),

 dict(id='k20', kompetenz='5.2-2', stufe='kern', titel='Flächen ohne Rechnung', rechner=False, lernen='p8', bild=b_umlegen(),
  auftrag=r'Alle Bogen sind Halbkreise mit dem Durchmesser \(a\), die geraden Linien gehören zu einem Quadrat mit der Seite \(a\). Bestimme den Flächeninhalt der getönten Figur durch Umlegen von Teilen, ohne die Formel für die Kreisfläche.', teile=[
  t('Figur A', r'\(a^2\)', r'Der Halbkreis, der oben angesetzt ist, passt genau in die Lücke unten. So entsteht das ganze Quadrat mit der Fläche \(a^2\).', 'a**2 + pi*(a/2)**2/2 - pi*(a/2)**2/2'),
  t('Figur B', r'\(\frac{a^2}{2}\)', 'Beide Halbkreise gehen durch die Mitte des Quadrats. Zeichne die Diagonale von links unten nach rechts oben und die Strecke von der Mitte zur Ecke rechts unten ein.' + b_umlegen(True) + r'Das weisse Blatt besteht aus zwei gleichen Kreissegmenten. Zwei ebenso grosse Segmente liegen über der Diagonalen, im Bild grün. Legt man sie in das weisse Blatt, so ist genau das Dreieck unter der Diagonalen gefüllt, das halbe Quadrat:\[ \frac{a^2}{2} \]', '2*pi*(a/2)**2/2 - 2*2*(pi*(a/2)**2/4 - (a/2)**2/2)'),
 ]),

 dict(id='k21', kompetenz='5.2-2', stufe='kern', titel='Vier Teilflächen', rechner=False, lernen='p8', bild=b_bogenquadrat(),
  auftrag=r'Im Quadrat \(ABCD\) mit der Seite \(a\) ist um \(A\) und um \(B\) je ein Viertelkreis mit dem Radius \(a\) gezeichnet. Die Buchstaben \(M\), \(S\) und \(T\) stehen für die Flächeninhalte der Teile, \(Q\) für das Quadrat und \(V\) für einen Viertelkreis. Richtig oder falsch? Begründe.', werte=dict(a='1', Q='1', V='pi/4', M='pi/3 - sqrt(3)/4', S='pi/4 - pi/3 + sqrt(3)/4', T='1 - pi/2 + pi/3 - sqrt(3)/4'), teile=[
  t(r'\(Q = V + S + T\)', 'Richtig', r'Das Quadrat besteht aus \(M\), zweimal \(S\) und \(T\). Ein Viertelkreis besteht aus \(M\) und einem \(S\). Es bleiben noch ein \(S\) und \(T\).', 'gleich(1, pi/4 + (pi/4 - pi/3 + sqrt(3)/4) + (1 - pi/2 + pi/3 - sqrt(3)/4))'),
  t(r'\(T = Q - 2V\)', 'Falsch', r'Zwei Viertelkreise enthalten die Fläche \(M\) doppelt. Zieht man \(2V\) vom Quadrat ab, so ist \(M\) einmal zu viel weg. Richtig ist \(T = Q - 2V + M\).', 'gleich(1 - pi/2 + pi/3 - sqrt(3)/4, 1 - 2*pi/4)'),
  t(r'Der Schnittpunkt der beiden Bogen hat von \(AB\) den Abstand \(\frac{a\sqrt{3}}{2}\).', 'Richtig', r'Der Schnittpunkt ist von \(A\) und von \(B\) gleich weit entfernt, nämlich \(a\). Mit \(A\) und \(B\) bildet er ein gleichseitiges Dreieck mit der Seite \(a\), und dessen Höhe ist \(\frac{a\sqrt{3}}{2}\).', 'gleich(sqrt(1 - 0.25), sqrt(3)/2)'),
 ]),

 dict(id='k22', kompetenz='5.2-2', stufe='kern', titel='Quadrat, Dreieck und Kreisbogen', rechner=False, lernen='p8',
  bild=tafel([('Figur A', b_kreisfiguren()[0].bild('Quadrat mit der Seite a. Oben ist ein Halbkreis mit Durchmesser a angesetzt. Unten links fehlt ein Viertelkreis um die Ecke mit Radius a halbe.')),
              ('Figur B', b_kreisfiguren()[1].bild('Gleichseitiges Dreieck mit der Seite a. Über der Grundseite steht ein Halbkreis mit Durchmesser a. Getönt ist der Teil des Dreiecks ausserhalb des Halbkreises.'))], 3, 150),
  auftrag=r'Berechne exakt in Abhängigkeit von \(a\). Figur A: An einem Quadrat mit der Seite \(a\) ist oben ein Halbkreis angesetzt, unten links fehlt ein Viertelkreis mit dem Radius \(\frac{a}{2}\). Figur B: Das Dreieck ist gleichseitig, die Grundseite ist Durchmesser des Halbkreises.', teile=[
  t(r'Den Flächeninhalt von Figur A', r'\(a^2\left(1 + \frac{\pi}{16}\right)\)', r'Quadrat plus Halbkreis minus Viertelkreis, beide mit dem Radius \(\frac{a}{2}\):\[ a^2 + \frac{1}{2}\pi\left(\frac{a}{2}\right)^2 - \frac{1}{4}\pi\left(\frac{a}{2}\right)^2 \]\[ = a^2 + \frac{\pi a^2}{16} \]\[ = a^2\left(1 + \frac{\pi}{16}\right) \]', 'a**2 + pi*a**2/8 - pi*a**2/16', terme=False),
  t(r'Den Umfang von Figur A', r'\(a\left(2 + \frac{3\pi}{4}\right)\)', r'Gerade Stücke: rechts \(a\), unten und links je \(\frac{a}{2}\), zusammen \(2a\). Dazu kommen der Halbkreisbogen und der Viertelkreisbogen:\[ 2a + \frac{1}{2} \cdot \pi a + \frac{1}{4} \cdot \pi a \]\[ = a\left(2 + \frac{3\pi}{4}\right) \]', '2*a + pi*a/2 + pi*a/4', terme=False),
  t(r'Den Inhalt der getönten Fläche in Figur B', r'\(\frac{a^2}{24}\left(3\sqrt{3} - \pi\right)\)', r'Der Mittelpunkt des Halbkreises ist die Mitte der Grundseite. Verbinde ihn mit den Punkten, in denen der Bogen die beiden Seiten schneidet. Weil die Winkel an der Grundseite \(60^\circ\) messen, entstehen links und rechts zwei gleichseitige Dreiecke mit der Seite \(\frac{a}{2}\). Dazwischen liegt ein Sektor mit \(60^\circ\). Diese drei Teile sind weiss:\[ \frac{a^2\sqrt{3}}{4} - 2 \cdot \frac{\sqrt{3}}{4}\left(\frac{a}{2}\right)^2 - \frac{1}{6}\pi\left(\frac{a}{2}\right)^2 \]\[ = \frac{a^2\sqrt{3}}{8} - \frac{\pi a^2}{24} \]\[ = \frac{a^2}{24}\left(3\sqrt{3} - \pi\right) \]', 'a**2*(sqrt(3)/4 - 2*sqrt(3)/16 - pi/24)', terme=False),
 ], lang=True),

 dict(id='k23', kompetenz='5.2-2', stufe='kern', titel='Von der Fläche zur Länge', rechner=True, lernen='p8',
  auftrag='Berechne die gesuchte Länge.', terme=False, teile=[
  t(r'Ein Kreissegment mit dem Zentriwinkel \(90^\circ\) hat den Flächeninhalt \(50\text{ cm}^2\). Wie gross ist der Radius \(r\)? Runde auf eine Dezimale.', r'\(r \approx 13.2\text{ cm}\)', r'Viertelkreis minus rechtwinkliges Dreieck:\[ \frac{\pi r^2}{4} - \frac{r^2}{2} = 50 \]\[ r^2 \cdot \left(\frac{\pi}{4} - \frac{1}{2}\right) = 50 \][[√(50÷(π÷4−1÷2))|13.23608097]]Der Radius ist rund \(13.2\text{ cm}\).', 'sqrt(50*2/(grad(90) - 1))'),
  t(r'Ein Kreisring ist \(2\text{ cm}\) breit und hat den Flächeninhalt \(28\pi\text{ cm}^2\). Wie gross sind die beiden Radien \(R\) und \(r\)?', r'\(R = 8\text{ cm}\), \(r = 6\text{ cm}\)', r'Mit \(R = r + 2\):\[ \pi(r + 2)^2 - \pi r^2 = 28\pi \]\[ r^2 + 4r + 4 - r^2 = 28 \]\[ 4r = 24 \]\[ r = 6 \]\[ R = 6 + 2 = 8 \]', '((28/2 + 2)/2, (28/2 - 2)/2)'),
 ], lang=True),

 dict(id='k24', kompetenz='5.2-2', stufe='kern', titel='Kreise, die einander berühren', rechner=False, lernen='p4', bild=b_beruehren(),
  auftrag='Wo Kreise einander oder eine Linie berühren, ist im Bild kein Abstand dazwischen. Gib exakte Werte an.', terme=False, teile=[
  t(r'Figur A: Drücke \(x\) durch \(r\) aus.', r'\(x = \frac{r}{3}\)', r'Der Radius \(x\) zum Berührpunkt auf der Seite steht senkrecht auf dieser Seite. Mit der Spitze des Sektors entsteht ein rechtwinkliges Dreieck mit dem Winkel \(30^\circ\), ein halbes gleichseitiges Dreieck. Der Mittelpunkt des kleinen Kreises ist darum \(2x\) von der Spitze entfernt. Von dort bis zum Bogen fehlt noch \(x\):\[ 2x + x = r \]\[ x = \frac{r}{3} \]', 'r*sind(30)/(1 + sind(30))', dict(x='r/3')),
  t(r'Figur B: Berechne den Abstand \(d\).', r'\(d = 12\text{ cm}\)', r'Die Mittelpunkte sind \(9 + 4 = 13\) Zentimeter voneinander entfernt. Der eine liegt um \(9 - 4 = 5\) Zentimeter höher. Der horizontale Abstand ist die andere Kathete:\[ d = \sqrt{13^2 - 5^2} = \sqrt{144} = 12 \]', 'sqrt((9 + 4)**2 - (9 - 4)**2)'),
  t(r'Figur C: Drücke die Höhe \(H\) durch \(r\) aus.', r'\(H = r(2 + \sqrt{3})\)', r'Die drei Mittelpunkte bilden ein gleichseitiges Dreieck mit der Seite \(2r\). Seine Höhe ist\[ \sqrt{(2r)^2 - r^2} = r\sqrt{3} \]Unten und oben kommt je ein Radius dazu:\[ H = r + r\sqrt{3} + r = r(2 + \sqrt{3}) \]', '2*r + 2*r*sind(60)', dict(H='r*(2 + sqrt(3))')),
 ], lang=True),

 dict(id='k25', kompetenz='5.2-2', stufe='kern', titel='Inkreis und Schwerpunkt', rechner=True, lernen='p3', bild=b_inkreis(),
  auftrag=r'Das gleichschenklige Dreieck \(ABC\) hat die Basis \(\overline{AB} = 40\text{ cm}\) und Schenkel von \(29\text{ cm}\).', terme=False, teile=[
  t(r'Berechne die Höhe \(h\) auf \(AB\) und den Flächeninhalt \(A\).', r'\(h = 21\text{ cm}\), \(A = 420\text{ cm}^2\)', r'Die Höhe halbiert die Basis:\[ h = \sqrt{29^2 - 20^2} = \sqrt{441} = 21 \]\[ A = \frac{1}{2} \cdot 40 \cdot 21 = 420 \]', '(sqrt(29**2 - 20**2), 20*sqrt(29**2 - 20**2))', dict(str_AB='40')),
  t(r'Berechne den Inkreisradius \(\rho\) auf zwei Dezimalen.', r'\(\rho \approx 8.57\text{ cm}\)', r'Verbinde den Inkreismittelpunkt mit den drei Ecken. Es entstehen drei Teildreiecke über den drei Seiten, alle mit der Höhe \(\rho\). Zusammen haben sie die Fläche \(A = \frac{1}{2} \cdot U \cdot \rho\).\[ U = 40 + 29 + 29 = 98 \]\[ \rho = \frac{2A}{U} = \frac{840}{98} \approx 8.57 \]', '2*420/98', dict(A='420', U='98', rho='2*420/98')),
  t(r'Wie weit ist der Schwerpunkt von \(AB\) entfernt?', r'\(7\text{ cm}\)', r'Der Schwerpunkt teilt jede Seitenhalbierende von der Ecke aus im Verhältnis \(2 : 1\). Hier ist die Höhe zugleich Seitenhalbierende. Bis zur Basis bleibt ein Drittel davon:\[ \frac{1}{3} \cdot 21 = 7 \]', '(0 + 0 + 21)/3', terme=False),
 ]),

 dict(id='k26', kompetenz='5.2-2', stufe='kern', titel='Kreis und Berührung', rechner=False, lernen='p7',
  auftrag='Berechne die gesuchten Grössen.', terme=False, teile=[
  t(r'Ein Punkt \(P\) ist \(4\text{ cm}\) von einem Kreis entfernt, gemessen auf dem kürzesten Weg. Die Strecke von \(P\) zum Berührpunkt einer Tangente ist \(8\text{ cm}\) lang. Wie gross ist der Radius \(r\)?', r'\(r = 6\text{ cm}\)', r'Der Radius zum Berührpunkt steht senkrecht auf der Tangente. Vom Mittelpunkt bis \(P\) sind es \(r + 4\):\[ r^2 + 8^2 = (r + 4)^2 \]\[ r^2 + 64 = r^2 + 8r + 16 \]\[ 8r = 48 \]\[ r = 6 \]', '(8**2 - 4**2)/(2*4)'),
  t(r'Ein Viereck \(ABCD\) mit Inkreis hat den Umfang \(34\text{ cm}\) und die Seiten \(a = 9\text{ cm}\) und \(b = 7\text{ cm}\). Wie lang sind \(c\) und \(d\)?', r'\(c = 8\text{ cm}\), \(d = 10\text{ cm}\)', r'Im Tangentenviereck sind die Summen gegenüberliegender Seiten gleich gross, also je halb so gross wie der Umfang:\[ a + c = b + d = \frac{34}{2} = 17 \]\[ c = 17 - 9 = 8 \]\[ d = 17 - 7 = 10 \]', '(34/2 - 9, 34/2 - 7)', dict(a='9', b='7')),
 ], lang=True),

 dict(id='k27', kompetenz='5.2-2', stufe='kern', titel='Drei Halbkreise', rechner=False, lernen='p8', bild=b_halbkreise(),
  auftrag='Über den drei Seiten eines rechtwinkligen Dreiecks sind Halbkreise gezeichnet.', teile=[
  t(r'Berechne die drei Halbkreisflächen exakt für die Katheten \(a = 10\text{ cm}\) und \(b = 4\text{ cm}\). Vergleiche sie.', r'\(12.5\pi\text{ cm}^2\), \(2\pi\text{ cm}^2\) und \(14.5\pi\text{ cm}^2\)', r'Die Radien sind die halben Seiten:\[ \frac{1}{2}\pi \cdot 5^2 = 12.5\pi \]\[ \frac{1}{2}\pi \cdot 2^2 = 2\pi \]Für die Hypotenuse ist \(c^2 = 10^2 + 4^2 = 116\):\[ \frac{1}{2}\pi\left(\frac{c}{2}\right)^2 = \frac{\pi c^2}{8} = \frac{116\pi}{8} = 14.5\pi \]Die beiden kleineren Halbkreise sind zusammen so gross wie der grösste: \(12.5 + 2 = 14.5\).', '(pi*10**2/8, pi*4**2/8, pi*(10**2 + 4**2)/8)', dict(a='10', b='4', c='sqrt(116)'), terme=False),
  t('Zeige, dass dieser Zusammenhang für jedes rechtwinklige Dreieck gilt.', r'\(\frac{\pi a^2}{8} + \frac{\pi b^2}{8} = \frac{\pi c^2}{8}\)', r'Ein Halbkreis mit dem Durchmesser \(a\) hat die Fläche \(\frac{1}{2}\pi\left(\frac{a}{2}\right)^2 = \frac{\pi a^2}{8}\). Für die beiden Katheten zusammen gilt\[ \frac{\pi a^2}{8} + \frac{\pi b^2}{8} = \frac{\pi}{8}(a^2 + b^2) \]Nach Pythagoras ist \(a^2 + b^2 = c^2\). Das gibt \(\frac{\pi c^2}{8}\), also den Halbkreis über der Hypotenuse.', 'pi/2*(sqrt(a**2 + b**2)/2)**2', dict(c='sqrt(a**2 + b**2)')),
 ], lang=True),

 # ══ 5.2-3 Ähnlichkeit nutzen: Kern (10 Aufgaben, 25 Teile) ══════════════════════════════════════════════
 dict(id='k28', kompetenz='5.2-3', stufe='kern', titel='Längen an Parallelen', rechner=False, lernen='p10', bild=b_strahlen(),
  auftrag=r'In den Figuren A und B sind die orangen Strecken parallel. Begründe in Figur C mit einer Rechnung.', terme=False, teile=[
  t(r'Figur A: Berechne \(x\).', r'\(x = 4\text{ cm}\)', r'Die Abschnitte auf den beiden Strahlen verhalten sich gleich (1. Strahlensatz):\[ \frac{x}{8} = \frac{2.5}{5} \]\[ x = 8 \cdot 0.5 = 4 \]', '8*(5 + 2.5)/5 - 8'),
  t(r'Figur B: Berechne \(y\).', r'\(y = 7.2\text{ cm}\)', r'Die beiden Dreiecke mit der Ecke \(S\) sind ähnlich. Die parallelen Strecken verhalten sich wie die Abschnitte von \(S\) aus (2. Strahlensatz):\[ \frac{y}{4.8} = \frac{9}{6} \]\[ y = 1.5 \cdot 4.8 = 7.2 \]', '4.8*9/6'),
  t(r'Figur C: Sind \(g\) und \(h\) parallel?', r'Ja, beide Verhältnisse sind \(\frac{2}{3}\).', r'Vergleiche die Verhältnisse der Abschnitte auf den beiden Strahlen:\[ \frac{4}{6} = \frac{2}{3} \]\[ \frac{3}{4.5} = \frac{2}{3} \]Sie sind gleich. Nach der Umkehrung des 1. Strahlensatzes sind \(g\) und \(h\) parallel.', '4/6 if gleich(4/6, 3/4.5) else 0'),
 ]),

 dict(id='k29', kompetenz='5.2-3', stufe='kern', titel='Ein Dreieck strecken', rechner=False, lernen='p9', bild=b_strecken(), karo=70,
  auftrag=r'Das Dreieck \(ABC\) wird vom Zentrum \(Z\) aus mit dem Faktor \(k = 1.5\) gestreckt. Die Koordinaten zählen in Häuschen, \(Z\) ist der Punkt \((0 \mid 0)\).', werte=dict(k='1.5'), terme=False, teile=[
  t(r"Zeichne das Bild \(A'B'C'\). Welche Koordinaten haben seine Ecken?", r"\(A'(3 \mid 1.5)\), \(B'(7.5 \mid 3)\), \(C'(4.5 \mid 6)\)", r"Miss von \(Z\) aus. Jede Bildecke liegt auf demselben Strahl wie die Ecke selbst, aber \(1.5\) Mal so weit von \(Z\) entfernt. So wird aus zwei nach rechts und eins nach oben für \(A'\) drei nach rechts und \(1.5\) nach oben." + b_strecken(True), '(punkt(3, 1.5), punkt(7.5, 3), punkt(4.5, 6))'),
  t('Wie viele Häuschen misst die Fläche des Dreiecks, wie viele die seines Bildes?', r'\(4\) und \(9\)', r'Zeichne um das Dreieck \(ABC\) ein Rechteck, drei breit und drei hoch. Es steht um drei rechtwinklige Dreiecke vor:\[ 3 \cdot 3 - \frac{3 \cdot 1}{2} - \frac{2 \cdot 2}{2} - \frac{1 \cdot 3}{2} = 4 \]Beim Strecken wächst die Fläche mit \(k^2\):\[ 1.5^2 \cdot 4 = 2.25 \cdot 4 = 9 \]', '(abs((5 - 2)*(4 - 1) - (3 - 2)*(2 - 1))/2, abs((7.5 - 3)*(6 - 1.5) - (4.5 - 3)*(3 - 1.5))/2)'),
  t(r'Das Dreieck \(ABC\) wird stattdessen mit \(k = -1.2\) gestreckt. Welche Koordinaten haben die Bildecken \(A_1\), \(B_1\) und \(C_1\)?', r'\(A_1(-2.4 \mid -1.2)\), \(B_1(-6 \mid -2.4)\), \(C_1(-3.6 \mid -4.8)\)', r'Bei negativem \(k\) liegt das Bild auf der anderen Seite von \(Z\), hier \(1.2\) Mal so weit entfernt. Weil \(Z\) der Nullpunkt ist, werden alle Koordinaten mit \(-1.2\) multipliziert. Das Bild ist um \(180^\circ\) gedreht, und alle Seiten sind \(1.2\) Mal so lang.', '(punkt(-1.2*2, -1.2*1), punkt(-1.2*5, -1.2*2), punkt(-1.2*3, -1.2*4))', dict(k='-1.2')),
 ]),

 dict(id='k30', kompetenz='5.2-3', stufe='kern', titel='Quadrat auf der Hypotenuse', rechner=False, lernen='p9', bild=b_quadrat_hypo(),
  auftrag=r'Das Dreieck \(ABC\) hat bei \(C\) einen rechten Winkel. Das Quadrat mit der Seite \(x\) steht auf der Hypotenuse und berührt mit seinen oberen Ecken die Katheten. Links und rechts davon liegen zwei kleine Dreiecke.', terme=False, teile=[
  t(r'Berechne \(x\).', r'\(x = 6\text{ cm}\)', r'Die beiden kleinen Dreiecke sind rechtwinklig. Das linke hat den Winkel \(\alpha\), das rechte den Winkel \(\beta = 90^\circ - \alpha\). Der dritte Winkel im rechten Dreieck ist also wieder \(\alpha\). Die Dreiecke stimmen in den Winkeln überein, sie sind ähnlich. Die Kathete neben \(\alpha\) verhält sich zur Kathete gegenüber von \(\alpha\) links wie \(4\) zu \(x\), rechts wie \(x\) zu \(9\):\[ \frac{4}{x} = \frac{x}{9} \]\[ x^2 = 36 \]\[ x = 6 \]', 'sqrt(4*9)', dict(alpha='atan(6/4)', beta='atan(6/9)')),
  t('Wie verhalten sich die Flächeninhalte der beiden kleinen Dreiecke (links zu rechts)?', r'\(\frac{4}{9}\)', r'Entsprechende Seiten sind \(4\) und \(6\) Zentimeter lang, der Faktor von rechts nach links ist \(\frac{4}{6} = \frac{2}{3}\). Flächen verhalten sich wie das Quadrat davon:\[ \left(\frac{2}{3}\right)^2 = \frac{4}{9} \]Kontrolle mit den Flächen:\[ \frac{4 \cdot 6}{2} = 12 \]\[ \frac{6 \cdot 9}{2} = 27 \]Auch \(12 : 27\) ist \(4 : 9\).', '(4*6/2)/(6*9/2)'),
 ]),

 dict(id='k31', kompetenz='5.2-3', stufe='kern', titel='Die Diagonalen im Trapez', rechner=False, lernen='p9', bild=b_trapez_diag(),
  auftrag=r'Im Trapez \(ABCD\) ist \(AB\) parallel zu \(CD\). Die Diagonalen schneiden sich in \(S\).', terme=False, teile=[
  t(r'Wie weit ist \(S\) von \(AB\) entfernt?', r'\(7.2\text{ cm}\)', r'Die Dreiecke \(ABS\) und \(CDS\) sind ähnlich: Bei \(S\) liegen Scheitelwinkel, an den Parallelen Wechselwinkel. Ihre Höhen verhalten sich wie die Parallelen, also wie \(15 : 10 = 3 : 2\). Zusammen sind sie \(12\text{ cm}\) lang.\[ \frac{3}{5} \cdot 12 = 7.2 \]', '12*15/(15 + 10)'),
  t(r'Berechne die Flächeninhalte der Dreiecke \(ABS\) und \(CDS\).', r'\(54\text{ cm}^2\) und \(24\text{ cm}^2\)', r'\[ \frac{1}{2} \cdot 15 \cdot 7.2 = 54 \]Die Höhe des Dreiecks \(CDS\) ist \(12 - 7.2 = 4.8\).\[ \frac{1}{2} \cdot 10 \cdot 4.8 = 24 \]', '(15*7.2/2, 54*(10/15)**2)'),
  t(r'Zeige, dass die Dreiecke \(ADS\) und \(BCS\) gleich grosse Flächen haben, und berechne sie.', r'Beide messen \(36\text{ cm}^2\).', r'Die Dreiecke \(ABD\) und \(ABC\) haben die gleiche Grundseite \(AB\) und die gleiche Höhe, also auch die gleiche Fläche:\[ \frac{1}{2} \cdot 15 \cdot 12 = 90 \]Zu beiden gehört das Dreieck \(ABS\). Zieht man es ab, bleiben die Dreiecke \(ADS\) und \(BCS\), beide mit\[ 90 - 54 = 36 \]', '((15 + 10)/2*12 - 54 - 24)/2'),
 ]),

 dict(id='k32', kompetenz='5.2-3', stufe='kern', titel='Parallelen im Dreieck', rechner=True, lernen='p9', bild=b_schichten(),
  auftrag=r'In einem Dreieck \(ABC\) werden Parallelen zur Seite \(AB\) gezogen. Das Bild gehört zu a).', terme=False, teile=[
  t(r'Zwei Parallelen teilen die Seite \(AC\) in drei gleich lange Stücke. Wie viele Prozent der ganzen Dreiecksfläche sind die Teile I, II und III? Runde auf eine Dezimale.', r'I \(11.1\,\%\), II \(33.3\,\%\), III \(55.6\,\%\)', r'Von \(C\) aus gemessen sind die Dreiecke mit den Seiten auf den Parallelen Verkleinerungen des ganzen Dreiecks mit den Faktoren \(\frac{1}{3}\) und \(\frac{2}{3}\). Ihre Flächen sind \(\frac{1}{9}\) und \(\frac{4}{9}\) der ganzen Fläche. Das kleine Dreieck ist Teil I. Für die anderen beiden Teile zieht man ab:\[ \frac{4}{9} - \frac{1}{9} = \frac{3}{9} \]\[ 1 - \frac{4}{9} = \frac{5}{9} \]Die Teile verhalten sich wie \(1 : 3 : 5\), das sind rund \(11.1\,\%\), \(33.3\,\%\) und \(55.6\,\%\).', '(1/9, 4/9 - 1/9, 1 - 4/9)'),
  t(r'Das Dreieck ist von \(C\) aus \(12\text{ cm}\) hoch. Eine einzige Parallele soll seine Fläche halbieren. In welchem Abstand \(d\) von \(C\) liegt sie? Runde auf zwei Dezimalen.', r'\(d \approx 8.49\text{ cm}\)', r'Das abgeschnittene Dreieck ist eine Verkleinerung mit dem Faktor \(k\) und soll halb so gross sein:\[ k^2 = \frac{1}{2} \]\[ d = 12 \cdot \sqrt{\frac{1}{2}} \approx 8.49 \]Die Parallele liegt also unterhalb der halben Höhe.', '12/sqrt(2)', dict(k='sqrt(1/2)', d='12/sqrt(2)')),
 ], lang=True),

 dict(id='k33', kompetenz='5.2-3', stufe='kern', titel='Längen und Flächen ähnlicher Figuren', rechner=True, lernen='p9',
  auftrag='Die beiden Figuren sind jeweils ähnlich zueinander.', terme=False, teile=[
  t(r'Ein dreieckiges Segel wird bei gleicher Form neu geschnitten. Alle Seiten sind um \(30\,\%\) kürzer als vorher. Um wie viele Prozent ist seine Fläche kleiner?', r'Um \(51\,\%\)', r'Von den Längen bleiben \(70\,\%\), der Faktor ist \(k = 0.7\). Die Fläche wird mit \(k^2\) multipliziert:\[ k^2 = 0.7^2 = 0.49 \]Von der Fläche bleiben \(49\,\%\), sie ist also um \(51\,\%\) kleiner.', '1 - 0.7**2', dict(k='0.7')),
  t(r'Zwei ähnliche Dreiecke haben zusammen den Flächeninhalt \(130\text{ cm}^2\). Entsprechende Seiten verhalten sich wie \(2 : 3\). Berechne beide Flächeninhalte.', r'\(40\text{ cm}^2\) und \(90\text{ cm}^2\)', r'Die Flächen verhalten sich wie die Quadrate der Seiten, also wie \(4 : 9\). Zusammen sind das \(13\) gleiche Teile:\[ \frac{130}{13} = 10 \]\[ 4 \cdot 10 = 40 \]\[ 9 \cdot 10 = 90 \]', '(130*2**2/(2**2 + 3**2), 130*3**2/(2**2 + 3**2))'),
 ], lang=True),

 dict(id='k34', kompetenz='5.2-3', stufe='kern', titel='Höhe und Hypotenusenabschnitte', rechner=False, lernen='p4', bild=b_hoehensatz(),
  auftrag=r'Die Höhe \(h\) teilt die Hypotenuse eines rechtwinkligen Dreiecks in die Abschnitte \(p\) (unter \(a\)) und \(q\) (unter \(b\)). Gib exakte Werte an.', terme=False, teile=[
  t(r'\(p = 2\text{ cm}\), \(h = 4\text{ cm}\). Berechne \(q\), \(a\) und \(b\).', r'\(q = 8\text{ cm}\), \(a = 2\sqrt{5}\text{ cm}\), \(b = 4\sqrt{5}\text{ cm}\)', r'Mit dem Höhensatz \(h^2 = p \cdot q\):\[ 4^2 = 2q \]\[ q = 8 \]Die beiden Teildreiecke sind rechtwinklig. Mit Pythagoras:\[ a = \sqrt{2^2 + 4^2} = \sqrt{20} = 2\sqrt{5} \]\[ b = \sqrt{8^2 + 4^2} = \sqrt{80} = 4\sqrt{5} \]Der Kathetensatz gibt dasselbe: \(a^2 = 2 \cdot 10 = 20\).', '(4**2/2, dist((8, 4), (10, 0)), dist((8, 4), (0, 0)))', dict(p='2', h='4', q='8', a='sqrt(20)', b='sqrt(80)')),
  t(r'\(q\) ist dreimal so lang wie \(p\). Drücke \(h\) und \(b\) durch \(p\) aus.', r'\(h = p\sqrt{3}\), \(b = 2p\sqrt{3}\)', r'\[ h^2 = p \cdot 3p = 3p^2 \]\[ h = p\sqrt{3} \]Die Hypotenuse ist \(p + 3p = 4p\) lang. Mit dem Kathetensatz:\[ b^2 = 3p \cdot 4p = 12p^2 \]\[ b = 2p\sqrt{3} \]', '(sqrt(3)*p, sqrt((3*p)**2 + 3*p**2))', dict(h='p*sqrt(3)', b='2*p*sqrt(3)', q='3*p')),
 ], lang=True),

 dict(id='k35', kompetenz='5.2-3', stufe='kern', titel='Ähnlich oder nicht?', rechner=False, lernen='p9',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Zwei gleichschenklige Dreiecke, die beide einen Winkel von \(40^\circ\) haben, sind sicher ähnlich.', 'Falsch', r'Der Winkel kann an der Spitze oder an der Basis liegen. Das eine Dreieck hat dann die Winkel \(40^\circ\), \(70^\circ\), \(70^\circ\), das andere \(40^\circ\), \(40^\circ\), \(100^\circ\).', 'sorted((40, 70, 70)) == sorted((40, 40, 100))'),
  t(r'Zwei gleichschenklige Dreiecke, die beide einen Winkel von \(100^\circ\) haben, sind sicher ähnlich.', 'Richtig', r'Zwei Winkel von \(100^\circ\) haben in einem Dreieck nicht Platz. Der Winkel liegt also bei beiden an der Spitze, und die Basiswinkel messen je \(\frac{180^\circ - 100^\circ}{2} = 40^\circ\). Alle Winkel stimmen überein.', '2*100 >= 180'),
  t('Zwei Rhomben sind immer ähnlich, weil alle Seiten im gleichen Verhältnis stehen.', 'Falsch', r'Bei Vierecken genügt das Verhältnis der Seiten nicht, auch die Winkel müssen übereinstimmen. Ein Quadrat und ein Rhombus mit \(60^\circ\) haben verschiedene Formen.', 'gleich(90, 60)'),
 ]),

 dict(id='k36', kompetenz='5.2-3', stufe='kern', titel='Eine Strecke teilen', rechner=False, lernen='p10', bild=b_teilen(),
  auftrag=r'Auf dem Strahl von \(A\) aus sind fünf gleich lange Strecken abgetragen. Die Gerade durch \(P\) und \(T\) ist parallel zur Geraden durch \(Q\) und \(B\). Die Strecke \(AB\) ist \(9\text{ cm}\) lang.', terme=False, teile=[
  t(r'In welchem Verhältnis \(\overline{AT} : \overline{TB}\) teilt \(T\) die Strecke \(AB\)?', r'\(\frac{3}{2}\), also \(3 : 2\)', r'Nach dem 1. Strahlensatz teilt \(T\) die Strecke \(AB\) im gleichen Verhältnis wie \(P\) die Strecke \(AQ\). Bis \(P\) sind es drei gleiche Stücke, danach noch zwei.', '(3/2, None)'),
  t(r'Wie lang ist \(\overline{AT}\)?', r'\(5.4\text{ cm}\)', r'\(AT\) besteht aus drei von fünf gleichen Teilen:\[ \frac{3}{5} \cdot 9 = 5.4 \]', '9*3/(3 + 2)'),
  t(r'Ein zweiter Punkt \(U\) liegt auf der Verlängerung von \(AB\) über \(B\) hinaus, und es ist \(\overline{AU} : \overline{UB} = 4 : 1\). Wie lang ist \(\overline{AU}\)?', r'\(12\text{ cm}\)', r'\(AU\) hat vier gleiche Teile, \(UB\) einen davon. \(AB\) ist die Differenz, also drei Teile:\[ \frac{9}{3} = 3 \]\[ \overline{AU} = 4 \cdot 3 = 12 \]', 'nullstellen(lambda u: u - 4*(u - 9), 9, 30)[0]', dict(str_AU='12', str_UB='3')),
 ]),


 dict(id='k37', kompetenz='5.2-3', stufe='kern', titel='Quadrate in Quadraten', rechner=True, lernen='p9', bild=b_seitenmitten(),
  auftrag=r'Das äusserste Quadrat hat die Seite \(8\text{ cm}\). Die Seitenmitten eines Quadrats sind immer die Ecken des nächsten.', terme=False, teile=[
  t('Mit welchem Faktor werden die Seiten von einem Quadrat zum nächsten verkleinert? Gib ihn exakt an.', r'\(\frac{\sqrt{2}}{2}\)', r'An jeder Ecke bleibt ein gleichschenklig-rechtwinkliges Dreieck. Beim ersten Quadrat haben seine Katheten die Länge \(4\text{ cm}\), die neue Seite ist die Hypotenuse:\[ \sqrt{4^2 + 4^2} = 4\sqrt{2} \]\[ \frac{4\sqrt{2}}{8} = \frac{\sqrt{2}}{2} \]Weil alle Quadrate ähnlich sind, ist der Faktor immer derselbe.', 'dist((4, 0), (8, 4))/8'),
  t('Wie gross ist der Flächeninhalt des fünften Quadrats?', r'\(4\text{ cm}^2\)', r'Die Flächen werden bei jedem Schritt mit \(\left(\frac{\sqrt{2}}{2}\right)^2 = \frac{1}{2}\) multipliziert. Vom ersten bis zum fünften Quadrat sind es vier Schritte:\[ 8^2 \cdot \left(\frac{1}{2}\right)^4 = \frac{64}{16} = 4 \]', '64/2/2/2/2'),
 ]),


 # ══ Vertiefung (6 Aufgaben, 12 Teile) ═══════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='5.2-1', stufe='vertiefung', titel='Auf dem Halbkreis und darin', rechner=False, lernen='p2', bild=b_thales(), terme=False,
  auftrag=r'\(AB\) ist der Durchmesser eines Halbkreises mit dem Mittelpunkt \(M\).', teile=[
  t(r'Figur A: \(C\) liegt auf dem Halbkreis. Begründe mit den Winkeln \(\alpha\) und \(\beta\), dass der Winkel \(\gamma\) bei \(C\) immer gleich gross ist.', r'\(\gamma = \alpha + \beta = 90^\circ\)', r'\(MA\), \(MB\) und \(MC\) sind Radien. Die Dreiecke \(AMC\) und \(MBC\) sind also gleichschenklig, und bei \(C\) liegen nochmals \(\alpha\) und \(\beta\) nebeneinander. Darum ist \(\gamma = \alpha + \beta\). Mit der Winkelsumme im Dreieck \(ABC\):\[ \alpha + \beta + (\alpha + \beta) = 180^\circ \]\[ \alpha + \beta = 90^\circ \]', 'winkel_bei((cosd(62), sind(62)), (-1, 0), (1, 0))', dict(alpha='grad(31)', beta='grad(59)', gamma='grad(90)')),
  t(r'Figur B: \(P\) liegt im Innern. Ist der Winkel \(\varphi\) bei \(P\) kleiner, gleich oder grösser als \(90^\circ\)? Begründe.', r'\(\varphi \gt 90^\circ\)', r'Verlängere \(AP\) bis zum Punkt \(Q\) auf dem Halbkreis.' + b_thales(True) + r'Nach dem Satz des Thales liegt bei \(Q\) ein rechter Winkel. \(\varphi\) ist Aussenwinkel des Dreiecks \(PBQ\), also gleich der Summe aus dem rechten Winkel bei \(Q\) und dem Winkel bei \(B\). Darum ist \(\varphi\) grösser als \(90^\circ\).', 'winkel_bei((0.22, 0.52), (-1, 0), (1, 0)) > 90', dict(varphi='grad(125)')),
 ]),

 dict(id='v2', kompetenz='5.2-2', stufe='vertiefung', titel='Ein Winkel von aussen', rechner=False, lernen='p2', bild=b_dreiwinkel(), terme=False,
  auftrag=r'Die Gerade \(PB\) geht durch den Mittelpunkt \(M\), die Gerade \(PD\) schneidet den Kreis in \(C\) und \(D\). \(\overline{PC}\) ist gleich lang wie der Radius.', teile=[
  t(r'Drücke \(\beta\) durch \(\alpha\) aus.', r'\(\beta = 3\alpha\)', r'Das Dreieck \(PMC\) ist gleichschenklig mit der Spitze \(C\). Bei \(M\) liegt also auch \(\alpha\). Der Winkel \(MCD\) ist Aussenwinkel dieses Dreiecks und misst \(\alpha + \alpha = 2\alpha\). Weil \(MC\) und \(MD\) Radien sind, liegt auch bei \(D\) der Winkel \(2\alpha\). Nun ist \(\beta\) Aussenwinkel des Dreiecks \(PMD\):\[ \beta = \alpha + 2\alpha = 3\alpha \]', 'grad(winkel_bei((0, 0), (1, 0), (-2*cosd(20) + (4*cosd(20)**2 - 1)*cosd(20), (4*cosd(20)**2 - 1)*sind(20))))', dict(alpha='grad(20)', beta='grad(60)')),
  t(r'Für welchen Winkel \(\alpha\) steht \(MD\) senkrecht auf \(PB\)?', r'\(\alpha = 30^\circ\)', r'Dann ist \(\beta = 90^\circ\):\[ 3\alpha = 90^\circ \]\[ \alpha = 30^\circ \]', '90/3', dict(alpha='grad(30)', beta='grad(90)')),
 ]),


 dict(id='v3', kompetenz='5.2-2', stufe='vertiefung', titel='Diagonalen im rechten Winkel', rechner=False, lernen='p4', bild=b_kreuzviereck(), terme=False,
  auftrag=r'In einem Viereck \(ABCD\) stehen die Diagonalen senkrecht aufeinander. Sie zerlegen einander in die Abschnitte \(p\), \(q\), \(r\) und \(s\).', teile=[
  t(r'Zeige, dass für die Seiten \(a^2 + c^2 = b^2 + d^2\) gilt.', r'Beide Seiten sind \(p^2 + q^2 + r^2 + s^2\).', r'Jede Seite des Vierecks ist Hypotenuse eines der vier rechtwinkligen Dreiecke:\[ a^2 = p^2 + q^2 \]\[ c^2 = r^2 + s^2 \]\[ b^2 = q^2 + r^2 \]\[ d^2 = s^2 + p^2 \]Die Summen \(a^2 + c^2\) und \(b^2 + d^2\) enthalten beide genau die vier Quadrate \(p^2\), \(q^2\), \(r^2\) und \(s^2\). Sie sind also gleich gross.', 'dist((-p, 0), (0, -q))**2 + dist((r, 0), (0, s))**2', dict(a='sqrt(p**2 + q**2)', b='sqrt(q**2 + r**2)', c='sqrt(r**2 + s**2)', d='sqrt(s**2 + p**2)')),
  t(r'Berechne \(d\) für \(a = 9\text{ cm}\), \(b = 11\text{ cm}\) und \(c = 7\text{ cm}\).', r'\(d = 3\text{ cm}\)', r'\[ d^2 = a^2 + c^2 - b^2 \]\[ d^2 = 81 + 49 - 121 = 9 \]\[ d = 3 \]', 'sqrt(9**2 + 7**2 - 11**2)', dict(a='9', b='11', c='7')),
 ]),


 dict(id='v4', kompetenz='5.2-2', stufe='vertiefung', titel='Eingepasste Kreise', rechner=False, lernen='p4', bild=b_eingepasst(), terme=False,
  auftrag=r'Beide Quadrate haben die Seite \(a\), alle Viertelkreise den Radius \(a\). Der kleine Kreis berührt die Linien rundherum. Drücke seinen Radius \(x\) exakt durch \(a\) aus.', teile=[
  t('Figur A', r'\(x = a\left(3 - 2\sqrt{2}\right)\)', r'Alle wichtigen Punkte liegen auf der Diagonalen von \(A\) aus. Bis zum Berührpunkt der beiden Kreise sind es \(a\), dann \(x\) bis zum Mittelpunkt des kleinen Kreises. Von dort bis zur Ecke ist es die Diagonale eines Quadrats mit der Seite \(x\), also \(x\sqrt{2}\):\[ a + x + x\sqrt{2} = a\sqrt{2} \]\[ x\left(1 + \sqrt{2}\right) = a\left(\sqrt{2} - 1\right) \]\[ x = \frac{a\left(\sqrt{2} - 1\right)}{\sqrt{2} + 1} \]Mit \(\sqrt{2} - 1\) erweitert, wird der Nenner \(2 - 1 = 1\):\[ x = a\left(\sqrt{2} - 1\right)^2 = a\left(3 - 2\sqrt{2}\right) \]', 'a*(sqrt(2) - 1)/(sqrt(2) + 1)', dict(x='a*(3 - 2*sqrt(2))')),
  t('Figur B', r'\(x = \frac{a}{16}\)', r'Der Mittelpunkt des kleinen Kreises liegt auf der Symmetrieachse, also \(\frac{a}{2}\) neben \(A\). Seine Höhe über \(AB\) ist \(a - x\). Von \(A\) ist er \(a + x\) entfernt, weil sich die Kreise von aussen berühren. Mit Pythagoras:\[ \left(\frac{a}{2}\right)^2 + (a - x)^2 = (a + x)^2 \]\[ \frac{a^2}{4} + a^2 - 2ax + x^2 = a^2 + 2ax + x^2 \]\[ \frac{a^2}{4} = 4ax \]\[ x = \frac{a}{16} \]', 'a*nullstellen(lambda x: 0.25 + (1 - x)**2 - (1 + x)**2, 0, 1)[0]', dict(x='a/16')),
 ], lang=True),

 dict(id='v5', kompetenz='5.2-3', stufe='vertiefung', titel='Ein Rechteck, das sich wiederholt', rechner=False, lernen='p9', bild=b_goldrechteck(), terme=False,
  auftrag=r'Von einem Rechteck mit den Seiten \(a\) und \(b\) wird ein Quadrat mit der Seite \(b\) abgeschnitten. Der Rest ist ein Rechteck, das zum ganzen Rechteck ähnlich ist.', teile=[
  t(r'Berechne das Verhältnis \(\frac{a}{b}\) exakt.', r'\(\frac{1 + \sqrt{5}}{2}\)', r'Der Rest hat die lange Seite \(b\) und die kurze Seite \(a - b\):\[ \frac{a}{b} = \frac{b}{a - b} \]\[ a^2 - ab = b^2 \]\[ a^2 - ab - b^2 = 0 \]Als quadratische Gleichung für \(a\):\[ a = \frac{b \pm \sqrt{b^2 + 4b^2}}{2} = \frac{b\left(1 \pm \sqrt{5}\right)}{2} \]Nur das Pluszeichen gibt eine positive Länge. Das Verhältnis heisst goldene Zahl, etwa \(1.618\): Die Strecke \(a\) ist im goldenen Schnitt geteilt, wenn sie sich zum längeren Teil \(b\) verhält wie \(b\) zum Rest.', 'nullstellen(lambda x: x - 1 - 1/x, 1, 3)[0]', dict(a='b*(1 + sqrt(5))/2')),
  t('Welcher Bruchteil der ganzen Fläche ist der Rest? Vereinfache so weit wie möglich.', r'\(\frac{3 - \sqrt{5}}{2}\)', r'Der Rest entsteht aus dem Ganzen durch Verkleinern mit dem Faktor \(k = \frac{b}{a}\):\[ k = \frac{2}{1 + \sqrt{5}} = \frac{2(\sqrt{5} - 1)}{5 - 1} = \frac{\sqrt{5} - 1}{2} \]\[ k^2 = \frac{(\sqrt{5} - 1)^2}{4} = \frac{6 - 2\sqrt{5}}{4} = \frac{3 - \sqrt{5}}{2} \]Das sind etwa \(38\,\%\).', '1 - 1/nullstellen(lambda x: x - 1 - 1/x, 1, 3)[0]', dict(a='(1 + sqrt(5))/2', b='1', k='2/(1 + sqrt(5))')),
 ]),

 dict(id='v6', kompetenz='5.2-3', stufe='vertiefung', titel='Parallelen im Trapez', rechner=False, lernen='p10', bild=b_trapezparallele(), terme=False,
  auftrag='Im Trapez wird eine Parallele zur Grundseite gezogen.', teile=[
  t(r'Berechne die Länge \(x\) der eingezeichneten Parallelen.', r'\(x = 12\text{ cm}\)', r'Zeichne durch \(D\) eine Parallele zum Schenkel \(BC\). Sie schneidet von jeder horizontalen Strecke rechts \(8\text{ cm}\) ab. Links bleibt ein Dreieck mit der Grundseite \(14 - 8 = 6\) und der Höhe \(9\). Die eingezeichnete Parallele liegt \(9 - 3 = 6\) Zentimeter unter seiner Spitze \(D\). Ihr Stück \(y\) im Dreieck folgt aus dem Strahlensatz:\[ \frac{y}{6} = \frac{6}{9} \]\[ y = 4 \]\[ x = 4 + 8 = 12 \]', '14 + (8 - 14)*3/9', dict(y='4')),
  t(r'Ein Trapez hat die Parallelen \(a\) und \(c\). Wie lang ist die Parallele \(x\) dazu, die durch den Schnittpunkt der Diagonalen geht?', r'\(x = \frac{2ac}{a + c}\)', r'Die Diagonalen schneiden sich in \(S\). Weil die Dreiecke \(ABS\) und \(CDS\) ähnlich sind, teilt \(S\) die Diagonale \(BD\) im Verhältnis \(a : c\). Von \(D\) aus gemessen liegt \(S\) also beim Anteil \(\frac{c}{a + c}\) der Diagonale. Im Dreieck \(ABD\) mit der Spitze \(D\) ist das linke Stück der Parallelen darum\[ \frac{c}{a + c} \cdot a = \frac{ac}{a + c} \]Im Dreieck \(ABC\) mit der Spitze \(C\) ist das rechte Stück genauso lang. Zusammen:\[ x = \frac{2ac}{a + c} \]', 'a + (c - a)*a/(a + c)', dict(x='2*a*c/(a + c)')),
 ], lang=True),


 # ══ Zusatz (2 Aufgaben, 4 Teile) ════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='5.2-1', stufe='zusatz', titel='Sechs Teildreiecke', rechner=False, lernen='p3', bild=b_sechs(), terme=False,
  auftrag=r'Die drei Seitenhalbierenden zerlegen das Dreieck \(ABC\) in sechs Teildreiecke mit den Flächen \(F_1\) bis \(F_6\). \(D\) ist die Mitte von \(AB\).', werte=dict(F_1='1', F_2='1', F_3='1', F_4='1', F_5='1', F_6='1'), teile=[
  t('Zeige, dass alle sechs Teildreiecke gleich grosse Flächen haben.', r'\(F_1 = F_2 = F_3 = F_4 = F_5 = F_6\)', r'\(F_1\) und \(F_2\) haben gleich lange Grundseiten \(AD\) und \(DB\) und dieselbe Höhe von \(S\) aus:\[ F_1 = F_2 \]Genauso ist \(F_3 = F_4\) und \(F_5 = F_6\). Die Seitenhalbierende \(CD\) halbiert das ganze Dreieck:\[ F_1 + F_6 + F_5 = F_2 + F_3 + F_4 \]Links und rechts \(F_1\) und \(F_2\) weglassen, dann bleibt \(2F_5 = 2F_4\), also \(F_5 = F_4\). Mit der Seitenhalbierenden durch \(A\) folgt auf die gleiche Art \(F_1 = F_6\). Damit sind alle sechs gleich gross.', 'gleich(9/2*2.2/2, 9*6.6/2/6) and gleich(3.8, (0 + 9 + 2.4)/3)'),
  t(r'Leite daraus her, in welchem Verhältnis \(S\) die Seitenhalbierende \(CD\) teilt, von \(C\) aus gemessen.', r'\(\frac{2}{1}\), also \(2 : 1\)', r'Das Dreieck \(ASC\) besteht aus \(F_5\) und \(F_6\), das Dreieck \(ADS\) ist \(F_1\). Die Grundseiten \(CS\) und \(SD\) liegen auf derselben Geraden, die Höhe von \(A\) aus ist dieselbe. Darum verhalten sich \(\overline{CS}\) und \(\overline{SD}\) wie die Flächen:\[ \frac{F_5 + F_6}{F_1} = 2 \]', '(dist((2.4, 6.6), (3.8, 2.2))/dist((3.8, 2.2), (4.5, 0)), None)'),
 ], lang=True),

 dict(id='z2', kompetenz='5.2-2', stufe='zusatz', titel='Der Kreis in der Lücke', rechner=False, lernen='p4', bild=b_zwischenkreis(), terme=False,
  auftrag='Zwei Kreise berühren einander und stehen auf derselben Geraden. Ein dritter Kreis berührt beide und die Gerade.', teile=[
  t(r'Berechne den Radius \(x\) des kleinen Kreises, wenn die beiden anderen Radien \(9\text{ cm}\) und \(4\text{ cm}\) messen.', r'\(x = 1.44\text{ cm}\)', r'Zwei Kreise mit den Radien \(R\) und \(r\), die einander berühren und auf derselben Geraden stehen, haben dort Berührpunkte im Abstand\[ \sqrt{(R + r)^2 - (R - r)^2} = \sqrt{4Rr} = 2\sqrt{Rr} \]Der Abstand für \(9\) und \(4\) ist \(2\sqrt{36} = 12\). Der kleine Kreis teilt ihn in zwei Stücke:\[ 2\sqrt{9x} + 2\sqrt{4x} = 12 \]\[ 6\sqrt{x} + 4\sqrt{x} = 12 \]\[ \sqrt{x} = 1.2 \]\[ x = 1.44 \]', 'nullstellen(lambda x: sqrt((9 + x)**2 - (9 - x)**2) + sqrt((4 + x)**2 - (4 - x)**2) - 12, 0.01, 4)[0]'),
  t(r'Bestimme \(x\) allgemein für die Radien \(a\) und \(b\).', r'\(x = \frac{ab}{\left(\sqrt{a} + \sqrt{b}\right)^2}\)', r'\[ 2\sqrt{ax} + 2\sqrt{bx} = 2\sqrt{ab} \]\[ \sqrt{x}\left(\sqrt{a} + \sqrt{b}\right) = \sqrt{ab} \]\[ \sqrt{x} = \frac{\sqrt{ab}}{\sqrt{a} + \sqrt{b}} \]Quadrieren gibt das Resultat. Kontrolle mit \(9\) und \(4\):\[ \frac{36}{(3 + 2)^2} = 1.44 \]', '1/(1/sqrt(a) + 1/sqrt(b))**2', dict(x='a*b/(sqrt(a) + sqrt(b))**2')),
 ]),


 # ══ Anwendungen (5 Aufgaben, 10 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='5.2-3', stufe='anwendung', niveau='einfach', titel='Lochkamera', rechner=False, lernen='p10',
  auftrag=r'Eine Lochkamera ist ein dunkler Kasten mit einem winzigen Loch in der Vorderwand. Licht fällt durch das Loch und zeichnet auf der Rückwand ein Bild, das auf dem Kopf steht. Der Kasten ist \(20\text{ cm}\) tief.', teile=[
  t(r'Ein \(9\text{ m}\) hoher Baum steht \(15\text{ m}\) vor dem Loch. Wie hoch ist sein Bild?', r'\(12\text{ cm}\)', r'Die Lichtstrahlen von der Spitze und vom Fuss des Baumes kreuzen sich im Loch. Baum und Bild sind parallel, es entstehen zwei ähnliche Dreiecke. Für die Bildhöhe \(x\) in Zentimetern:\[ \frac{x}{20} = \frac{9}{15} \]\[ x = 0.6 \cdot 20 = 12 \]', '9/15*20', dict(x='12')),
  t(r'Wie weit vor dem Loch muss derselbe Baum stehen, damit sein Bild \(8\text{ cm}\) hoch ist?', r'\(22.5\text{ m}\)', r'Die Bildhöhe verhält sich zur Tiefe des Kastens wie \(8 : 20 = 0.4\). Gleich verhält sich die Höhe des Baumes zu seiner Entfernung \(d\) in Metern:\[ \frac{9}{d} = 0.4 \]\[ d = \frac{9}{0.4} = 22.5 \]', '9*20/8', dict(d='22.5')),
 ]),


 dict(id='a2', kompetenz='5.2-2', stufe='anwendung', niveau='mittel', titel='Rasenmäher am Kabel', rechner=True, lernen='p8', bild=b_haus(),
  auftrag=r'Ein elektrischer Rasenmäher hängt an einem \(10\text{ m}\) langen Kabel. Die Steckdose \(S\) ist aussen an einer Ecke des Hauses, rundherum ist nur Rasen. Runde auf ganze Quadratmeter.', teile=[
  t('Wie gross ist die Rasenfläche, die der Mäher erreicht?', r'\(276\text{ m}^2\)', r'Um \(S\) herum erreicht der Mäher drei Viertel eines Kreises mit dem Radius \(10\text{ m}\). Danach legt sich das Kabel um eine Hausecke. Entlang der langen Seite bleiben \(10 - 6 = 4\) Meter Kabel, entlang der kurzen \(10 - 4 = 6\) Meter. Das gibt je einen Viertelkreis:' + b_haus(1) + r'\[ \frac{3}{4}\pi \cdot 10^2 + \frac{1}{4}\pi \cdot 4^2 + \frac{1}{4}\pi \cdot 6^2 \]\[ = 75\pi + 4\pi + 9\pi = 88\pi \approx 276 \]Die beiden Viertelkreise treffen sich an der gegenüberliegenden Hausecke, überdecken sich aber nicht.', 'pi/4*(3*10**2 + 4**2 + 6**2)'),
  t(r'Ist die Fläche grösser, wenn die Steckdose in der Mitte einer \(6\text{ m}\) langen Seite liegt? Berechne sie.', r'Nein, nur \(248\text{ m}^2\).', r'Vor der Hausseite liegt ein Halbkreis mit dem Radius \(10\text{ m}\). Bis zu den beiden Ecken sind es je \(3\text{ m}\), dort bleiben \(7\text{ m}\) Kabel für je einen Viertelkreis. Nach weiteren \(4\text{ m}\) Hauswand folgt auf der Rückseite links und rechts je ein Viertelkreis mit dem Radius \(3\text{ m}\). Diese beiden berühren sich gerade in der Mitte der Rückseite.\[ \frac{1}{2}\pi \cdot 10^2 + 2 \cdot \frac{1}{4}\pi \cdot 7^2 + 2 \cdot \frac{1}{4}\pi \cdot 3^2 \]\[ = 50\pi + 24.5\pi + 4.5\pi = 79\pi \approx 248 \]', 'pi/2*(10**2 + 7**2 + 3**2)'),
 ], lang=True),

 dict(id='a3', kompetenz='5.2-2', stufe='anwendung', niveau='mittel', titel='Unterführung', rechner=True, lernen='p7', bild=b_unterfuehrung(),
  auftrag=r'Eine Unterführung hat als Querschnitt einen Teil eines Kreises. Die Fahrbahn ist \(9.6\text{ m}\) breit, der höchste Punkt liegt \(8\text{ m}\) darüber.', teile=[
  t(r'Berechne den Radius \(r\) des Kreises.', r'\(r = 5.44\text{ m}\)', r'Der Mittelpunkt liegt auf der Mittelsenkrechten der Fahrbahn, \(8 - r\) über ihr. Von dort zum Rand der Fahrbahn ist es wieder \(r\). Die halbe Fahrbahn misst \(4.8\text{ m}\):\[ (8 - r)^2 + 4.8^2 = r^2 \]\[ 64 - 16r + r^2 + 23.04 = r^2 \]\[ 16r = 87.04 \]\[ r = 5.44 \]', '(8**2 + 4.8**2)/(2*8)', dict(r='5.44')),
  t(r'Wie breit ist die Unterführung \(6\text{ m}\) über der Fahrbahn? Runde auf Zentimeter.', r'\(8.43\text{ m}\)', r'Der Mittelpunkt liegt \(8 - 5.44 = 2.56\) Meter über der Fahrbahn. In \(6\text{ m}\) Höhe ist man \(6 - 2.56 = 3.44\) Meter darüber. Die halbe Breite ist eine Kathete, der Radius die Hypotenuse:\[ 2 \cdot \sqrt{5.44^2 - 3.44^2} \][[2×√(5.44²−3.44²)|8.428523002]]', '2*sqrt(5.44**2 - (6 - (8 - 5.44))**2)', dict(r='5.44')),
 ]),

 dict(id='a4', kompetenz='5.2-3', stufe='anwendung', niveau='mittel', titel='Der Schatten an der Wand', rechner=False, lernen='p10', bild=b_wand(),
  auftrag=r'Eine Tanne steht \(6\text{ m}\) vor einer vertikalen Hauswand. Ihr Schatten liegt auf dem horizontalen Boden und reicht noch \(1.5\text{ m}\) die Wand hinauf. Ein vertikaler Stab von \(1\text{ m}\) Länge wirft zur gleichen Zeit auf dem Boden einen Schatten von \(80\text{ cm}\).', teile=[
  t('Wie hoch ist die Tanne?', r'\(9\text{ m}\)', r'Lege in \(1.5\text{ m}\) Höhe eine horizontale Linie von der Wand zur Tanne. Darüber entsteht ein rechtwinkliges Dreieck mit der horizontalen Kathete \(6\text{ m}\). Weil die Sonnenstrahlen parallel sind, ist es ähnlich zum Dreieck aus Stab und Schatten. Für die vertikale Kathete \(y\) in Metern:\[ \frac{y}{6} = \frac{1}{0.8} \]\[ y = 7.5 \]\[ 1.5 + 7.5 = 9 \]', '1.5 + 6/0.8', dict(y='7.5')),
  t('Wie lang wäre der Schatten ohne die Wand?', r'\(7.2\text{ m}\)', r'Jeder Meter Höhe gibt \(0.8\text{ m}\) Schatten:\[ 9 \cdot 0.8 = 7.2 \]', '6 + 1.5*0.8'),
 ]),

 dict(id='a5', kompetenz='5.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Sieben Rohre im Bündel', rechner=True, lernen='p8', bild=b_rohre(),
  auftrag=r'Sieben gleiche Rohre mit dem Aussendurchmesser \(4\text{ cm}\) werden mit einem straffen Band zusammengehalten, wie der Querschnitt zeigt. Die Mittelpunkte der sechs äusseren Rohre bilden ein regelmässiges Sechseck.', teile=[
  t('Wie lang ist das Band? Runde auf eine Dezimale.', r'\(36.6\text{ cm}\)', r'Zwischen zwei Nachbarn läuft das Band gerade, und zwar so weit, wie ihre Mittelpunkte entfernt sind, also \(4\text{ cm}\). An jedem Rohr liegt es auf einem Bogen an. Einmal rundherum dreht sich das Band um \(360^\circ\). Die sechs Bogen ergeben zusammen also genau einen Kreis mit dem Radius \(2\text{ cm}\):\[ 6 \cdot 4 + 2\pi \cdot 2 = 24 + 4\pi \approx 36.6 \]', '6*4 + 6*grad(60)*2'),
  t('Wie viele Prozent der vom Band umschlossenen Fläche liegen zwischen den Rohren? Der Hohlraum in den Rohren zählt nicht dazu. Runde auf eine Dezimale.', r'\(13.9\,\%\)', r'Zerlege die umschlossene Fläche in das Sechseck der Mittelpunkte, sechs Rechtecke von \(4\text{ cm}\) auf \(2\text{ cm}\) und sechs Sektoren, die zusammen einen Kreis ergeben. Das Sechseck besteht aus sechs gleichseitigen Dreiecken mit der Seite \(4\text{ cm}\), jedes mit der Fläche \(\frac{4^2 \cdot \sqrt{3}}{4} = 4\sqrt{3}\).\[ A = 24\sqrt{3} + 6 \cdot 4 \cdot 2 + \pi \cdot 2^2 \]\[ A = 24\sqrt{3} + 48 + 4\pi \approx 102.14 \]Die sieben Rohre bedecken \(7 \cdot 4\pi = 28\pi\).<br>[[1−28π÷(24√(3)+48+4π)|0.1387468922]]Das sind rund \(13.9\,\%\).', '1 - 7*pi*4/(6*16*sqrt(3)/4 + 6*8 + 4*pi)', dict(A='24*sqrt(3) + 48 + 4*pi')),
 ], lang=True),
]

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
# Platz auf dem Aufgabenblatt in Millimetern: Vieles schreibt man direkt in die Figur, darum bekommen Aufgaben mit Bild zusammen höchstens
# 16 mm. So passen meistens zwei auf eine Seite; die Schätzung aus der Textlänge gäbe fast für jede Aufgabe eine eigene Seite.
# Zuordnen bekommt fast nichts dazu: Die Linie zum Hinschreiben steht schon bei jeder Teilaufgabe.
for _a in AUFGABEN:
    if 'auswahl' in _a:
        for _t in _a['teile']:
            _t.setdefault('platz', 1)
        continue
    _p = [8 + 4 * _t['loesung'].count('\\[') for _t in _a['teile']]
    _k = min(1, (16 if 'bild' in _a else 48) / sum(_p))
    for _t, _n in zip(_a['teile'], _p):
        _t.setdefault('platz', round(_n * _k))
