r"""Lernpfad 5.3 Trigonometrische Berechnungen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 5.3 wiederholen.
Abgrenzung: Winkelsätze, Pythagoras, Flächen und Kreisteile ohne Trigonometrie gehören zu 5.2, das Bogenmass zu 5.1, Winkel über 180° und
Beziehungen am Einheitskreis zu 5.4. Winkel im Raum und Körper gehören ins Schwerpunktfach (4.1, 4.2).

HILFEN    rechnen aus Koordinaten oder durch Abzählen nach, unabhängig vom Lösungsweg.
BILDER    Skizze zeichnet Punkte aus gerechneten Koordinaten massstäblich und setzt Seiten- und Winkelnamen daneben.
"""
import math
from math import acos, asin, atan, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

from kompetenzen_bild import _strich
from lernpfad_bild import (BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, Raum, bogen, figur, graph_frei, kreis, name, rechterwinkel, schrift, strecke, tafel, vieleck)

RD, SC, TS = ('praesentationen/rechtwinkliges-dreieck.html', 'praesentationen/sinussatz-cosinussatz.html', 'grundlagen/g5-3-trigonometrische-berechnungen.html')
SEITE = dict(datei='lernpfade/trigonometrische-berechnungen.html', nr='5.3', titel='Trigonometrische Berechnungen', matrix='g5', nav='g5-3',
             lead='§A Aufgaben mit §T Teilaufgaben, vom rechtwinkligen Dreieck bis zu Figuren aus mehreren Dreiecken. Zu jeder Aufgabe gibt es '
                  'das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Die Winkelsumme im Dreieck und der Satz des Pythagoras, zum Beispiel \(\sqrt{8^2 + 6^2} = 10\). Der Rechner rechnet hier '
                       r'überall in Grad: Stelle den Winkelmodus auf DEG. Zur Kontrolle muss \(\sin(30^\circ)\) den Wert \(0.5\) geben.',
             vorlink=[('Themenseite Dreiecke', 'grundlagen/g5-2a-dreiecke.html'), ('Themenseite Kreis und Kreisteile', 'grundlagen/g5-2c-kreis-und-kreisteile.html')],
             einstieg=[('der Präsentation Rechtwinkliges Dreieck', RD + '#thema=13'), ('der Präsentation Sinussatz und Cosinussatz', SC + '#thema=2')],
             themen=[('Sinus, Cosinus und Tangens', RD + '#thema=14'), ('Winkel aus zwei Seiten', TS + '#arcus'), ('Besondere Winkel', TS + '#spezialwinkel'),
                     ('Höhen, Distanzen, Steigungen', TS + '#hoehenwinkel'), ('Sinussatz', SC + '#thema=3'), ('Zwei Seiten und ein Gegenwinkel', TS + '#anim-ssw'),
                     ('Cosinussatz', SC + '#thema=4'), ('Fläche aus zwei Seiten und Winkel', TS + '#dreiecksflaeche'),
                     ('Satz wählen, Figuren zerlegen', SC + '#thema=5')],
             kurz=['Berechnungen in Dreiecken'],
             anwendung='Hier steckt das Dreieck in einer Sachsituation. Zeichne zuerst eine Skizze und trage ein, was du weisst.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[210], vertiefung=[35], zusatz=[20], anwendung=60)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '5.3-1'): 80, ('vertiefung', '5.3-1'): 8, ('zusatz', '5.3-1'): 4, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

K = '5.3-1'
RUND = 'Runde Längen auf zwei Dezimalen und Winkel auf eine Dezimale.'


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    """Teilaufgabe. Gesucht sind Grössen und nicht umgeformte Terme, darum ohne Termvergleich (terme=False)."""
    mehr.setdefault('terme', False)
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=werte) if werte else {}), **mehr)


def grad(**winkel):
    """Winkel in Grad für das Feld werte, das im Bogenmass rechnet."""
    return {k: f'grad({w})' for k, w in winkel.items()}


# ── Hilfen für pruefung: aus Koordinaten oder durch Abzählen, nicht aus dem Lösungsweg ────────────
def polar(r, grad, o=(0, 0)):
    return o[0] + r * cos(radians(grad)), o[1] + r * sin(radians(grad))


def weit(p, q):
    return hypot(p[0] - q[0], p[1] - q[1])


def winkel_bei(s, p, q):
    """Winkel PSQ in Grad aus den Koordinaten."""
    d = degrees(atan2(p[1] - s[1], p[0] - s[0]) - atan2(q[1] - s[1], q[0] - s[0])) % 360
    return min(d, 360 - d)


def inhalt(*ecken):
    """Fläche eines Vielecks aus den Koordinaten seiner Ecken."""
    return abs(sum(a * d - c * b for (a, b), (c, d) in zip(ecken, [*ecken[1:], ecken[0]]))) / 2


def treffer(winkel, c, a, bis=80):
    """Alle Seiten b eines Dreiecks mit dem Winkel alpha, der Seite c und der Gegenseite a: Schnitte des Kreises um B mit dem Strahl aus A,
    durch Halbieren gesucht. Eine Berührung zählt als eine Lösung."""
    B = (c, 0)
    f = lambda r: weit(polar(r, winkel), B) - a
    n, aus = 40000, []
    rs = [bis * (i + 0.37) / n for i in range(n)]
    for r, s in zip(rs, rs[1:]):
        if f(r) * f(s) < 0:
            for _ in range(60):
                m = (r + s) / 2
                r, s = (r, m) if f(r) * f(m) <= 0 else (m, s)
            aus.append(r)
    if not aus:
        r = min(rs, key=lambda x: abs(f(x)))
        aus = [r] if abs(f(r)) < 1e-5 else []
    return aus


ANZAHL = ['kein Dreieck', 'genau ein Dreieck', 'genau zwei Dreiecke']


def anzahl(winkel, c, a):
    return ANZAHL[len(treffer(winkel, c, a))]


def hoehe_aus(gleichung, von, bis):
    """Nullstelle durch Halbieren."""
    for _ in range(80):
        m = (von + bis) / 2
        von, bis = (von, m) if gleichung(von) * gleichung(m) <= 0 else (m, bis)
    return von


# ── Zeichnen ──────────────────────────────────────────────────────────────────────────────────────
def beschrifte(x, y, text, farbe=SCHWARZ, groesse=14, anker='middle'):
    """Ein Buchstabe, auch mit Index (h_c), steht kursiv, alles andere aufrecht."""
    kopf, _, index = text.partition('_')
    if len(kopf) == 1 and kopf.isalpha():
        return name(x, y + 5, kopf, farbe, groesse + 2, anker, index=index)
    return schrift(x, y + 5, text, farbe, groesse, anker)


class Skizze:
    """Rechnet Punkte in Bildpunkte um: punkte {Name: (x, y)} füllen die Breite breit, rundherum bleibt rand."""
    def __init__(self, punkte, breit=250, rand=26, hoch=None, links=0, rechts=0, oben=0, unten=0):
        self.p = punkte
        xs, ys = [x for x, _ in punkte.values()], [y for _, y in punkte.values()]
        self.m = breit / (max(xs) - min(xs))
        if hoch:
            self.m = min(self.m, hoch / (max(ys) - min(ys)))
        self.x0, self.y0 = rand + links - self.m * min(xs), rand + oben + self.m * max(ys)
        self.b, self.h = 2 * rand + links + rechts + self.m * (max(xs) - min(xs)), 2 * rand + oben + unten + self.m * (max(ys) - min(ys))
        self.mitte = (sum(xs) / len(xs), sum(ys) / len(ys))
        self.t = []

    def P(self, a):
        x, y = self.p[a] if isinstance(a, str) else a
        return self.x0 + self.m * x, self.y0 - self.m * y

    def dazu(self, *teile):
        self.t += teile
        return self

    def flaeche(self, *ecken, farbe=BLAU, deckkraft='14'):
        return self.dazu(vieleck([self.P(e) for e in ecken], 'none', 0, farbe + deckkraft))

    def linien(self, *paare, farbe=BLAU, dicke=2, art=''):
        return self.dazu(*(strecke(*self.P(a), *self.P(b), farbe, dicke, art) for a, b in paare))

    def seite(self, a, b, text, weg=13, bei=0.5, farbe=SCHWARZ, groesse=14):
        """Text neben der Strecke ab, auf der Seite, die vom Schwerpunkt weg zeigt; weg negativ: auf der anderen Seite."""
        (x1, y1), (x2, y2), (mx, my) = self.P(a), self.P(b), self.P(self.mitte)
        l = hypot(x2 - x1, y2 - y1)
        nx, ny = (y2 - y1) / l, (x1 - x2) / l
        x, y = x1 + bei * (x2 - x1), y1 + bei * (y2 - y1)
        if (x - mx) * nx + (y - my) * ny < 0:
            nx, ny = -nx, -ny
        halb = 0.29 * groesse * (1 if '_' in text else len(text))
        s = 1 if weg > 0 else -1
        x, y = x + nx * (weg + s * halb * abs(nx)), y + ny * weg
        return self.dazu(beschrifte(x, y, text, farbe, groesse))

    def ecke(self, a, text=None, dx=None, dy=None, weg=13):
        x, y = self.P(a)
        mx, my = self.P(self.mitte)
        l = hypot(x - mx, y - my) or 1
        dx, dy = (x - mx) / l * weg if dx is None else dx, (y - my) / l * weg if dy is None else dy
        return self.dazu(name(x + dx, y + dy + 5, text or a, SCHWARZ, 15))

    def ecken(self, *namen):
        for n in namen:
            self.ecke(n)
        return self

    def punkte(self, *namen, r=2.6, farbe=SCHWARZ):
        return self.dazu(*(kreis(*self.P(n), r, farbe, 1, farbe) for n in namen))

    def winkel(self, s, a, b, text='', r=22, farbe=ORANGE, weg=None, groesse=13):
        """Bogen im Winkel ASB, der Text auf der Winkelhalbierenden so weit aussen, dass er zwischen die Schenkel passt."""
        (x, y), (x1, y1), (x2, y2) = self.P(s), self.P(a), self.P(b)
        u, v = degrees(atan2(y - y1, x1 - x)) % 360, degrees(atan2(y - y2, x2 - x)) % 360
        if (v - u) % 360 > 180:
            u, v = v, u
        w = (v - u) % 360
        self.dazu(bogen(x, y, r, u, u + w, farbe, 1.7))
        if text:
            halb = 0.29 * groesse * len(text)
            h = radians(u + w / 2)
            if weg is None:                                      # frei von beiden Schenkeln: Abstand der Textecken von den Geraden
                weg = r + 6 + halb * abs(cos(h)) + 5 * abs(sin(h))
                frei = lambda d: min(abs(d * sin(radians(w / 2))) - abs(halb * sin(radians(z))) - 6 * abs(cos(radians(z))) for z in (u, v)) if w < 178 else 9
                while frei(weg) < 1.5 and weg < 150:
                    weg += 1
            self.dazu(beschrifte(x + weg * cos(h), y - weg * sin(h), text, farbe, groesse))
        return self

    def recht(self, s, a, b, laenge=10):
        (x, y), (x1, y1), (x2, y2) = self.P(s), self.P(a), self.P(b)
        return self.dazu(rechterwinkel(x, y, (x1 - x, y1 - y), (x2 - x, y2 - y), laenge))

    def bild(self, alt):
        return figur(alt, self.b, self.h, *self.t)


def dreieck(alt, A, B, C, breit=190, hoch=140, seiten=(), winkel=(), recht='', ecken='', rand=24, **mehr):
    """Ein einzelnes Dreieck. seiten [('AB', Text)], winkel [('A', Text)], recht: Ecke mit rechtem Winkel."""
    s = Skizze(dict(A=A, B=B, C=C), breit, rand, hoch, **mehr).flaeche('A', 'B', 'C').linien('AB', 'BC', 'CA')
    andere = lambda e: [x for x in 'ABC' if x != e]
    for e in recht:
        s.recht(e, *andere(e))
    for e, text, *r in winkel:
        s.winkel(e, *andere(e), text, *r)
    for (a, b), text in seiten:
        s.seite(a, b, text)
    return s.ecken(*ecken).bild(alt)


def streifen(breite, y0, n=20000):
    """Fläche durch Aufsummieren schmaler horizontaler Streifen von -y0 bis y0."""
    return sum(breite(-y0 + 2 * y0 * (i + 0.5) / n) for i in range(n)) * 2 * y0 / n


# ── Bilder: rechtwinkliges Dreieck ────────────────────────────────────────────────────────────────
def b_hoehendreieck():
    """Rechtwinkliges Dreieck mit u = 4, v = 3 und der Höhe auf die Hypotenuse, leicht gedreht."""
    A, B = (0, 0), (5, 0)
    C = polar(4, degrees(atan(3 / 4)))
    s = Skizze(dict(A=A, B=B, C=C), 280, 24, unten=6).flaeche('A', 'B', 'C').linien('AB', 'BC', 'CA')
    s.p['F'] = (C[0], 0)
    s.linien('CF', farbe=GRUEN).recht('F', 'C', 'A').recht('C', 'A', 'B')
    s.winkel('A', 'B', 'C', 'α', 30, SCHWARZ, 44).winkel('B', 'A', 'C', 'β', 26, SCHWARZ, 38)
    s.seite('A', 'C', 'u').seite('B', 'C', 'v').seite('A', 'F', 'p', -13).seite('F', 'B', 'q', -13, 0.4)
    x, y = s.P((C[0], C[1] * 0.45))
    s.dazu(beschrifte(x - 12, y, 'h'))
    return s.bild('Rechtwinkliges Dreieck mit den Winkeln Alpha links und Beta rechts unten. Die linke Kathete heisst u, die rechte v. Die Höhe h '
                  'zerlegt die Hypotenuse in die Abschnitte p links und q rechts.')


def b_vier():
    """Vier rechtwinklige Dreiecke in verschiedener Lage, alle massstäblich."""
    a = dreieck('Rechtwinkliges Dreieck, rechter Winkel links unten: Hypotenuse 8.6 cm, Winkel 57° rechts unten, die Seite gegenüber dem Winkel heisst x.',
                (0, 0), (8.6 * cos(radians(57)), 0), (0, 8.6 * sin(radians(57))), 130, 130, [('BC', '8.6 cm'), ('CA', 'x')], [('B', '57°')], 'A', rechts=20)
    w = 34
    B = polar(6.3 / tan(radians(w)), 20)
    C = polar(6.3, 110, B)
    b = dreieck('Rechtwinkliges Dreieck in gedrehter Lage: Die Seite gegenüber dem Winkel von 34° misst 6.3 cm, die Hypotenuse heisst y.',
                (0, 0), B, C, 150, 130, [('BC', '6.3 cm'), ('CA', 'y')], [('A', '34°')], 'B', rechts=22)
    h = 4.7 * tan(radians(66))
    c = dreieck('Rechtwinkliges Dreieck, rechter Winkel oben rechts: Am Winkel von 66° liegt die Kathete mit 4.7 cm, die andere Kathete heisst z.',
                (0, 4.7), (h, 4.7), (0, 0), 145, 130, [('AB', 'z'), ('CA', '4.7 cm')], [('C', '66°')], 'A', links=44)
    return tafel([('Dreieck A', a), ('Dreieck B', b), ('Dreieck C', c)], 3, 150)


def b_kreisfiguren():
    a = Skizze(dict(A=(0, 0), B=(3, 0), C=(3, 1), D=(0, 1)), 150, 22, unten=4).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA').linien('AC', farbe=GRUEN)
    a.winkel('A', 'B', 'C', 'x', 42, ORANGE, 56).seite('B', 'C', 'u')
    x, y = a.P((1.5, 0))
    a = a.dazu(name(x, y + 19, '3u', SCHWARZ, 16)).bild('Rechteck mit der Länge 3u und der Breite u. Der Winkel x liegt zwischen der Diagonale und der langen Seite.')
    r, d = 2.0, 1.2
    k = sqrt(r * r - d * d)
    b = Skizze(dict(M=(0, 0), P=(-k, d), Q=(k, d), F=(0, d), u=(0, -r), o=(0, r), l=(-r, 0), e=(r, 0)), 128, 14)
    x, y = b.P('M')
    b.dazu(kreis(x, y, b.m * r, BLAU, 2, BLAU + '14')).linien('MP', 'MQ', 'PQ').linien('MF', farbe=GRUEN).recht('F', 'o', 'P', 8)
    b.winkel('M', 'P', 'Q', '', 12).punkte('M').dazu(name(x, y + 19, 'M'), beschrifte(x + 9, y - b.m * d * 0.68, 'd'), beschrifte((x + b.P('Q')[0]) / 2 + 9, (y + b.P('Q')[1]) / 2 + 8, 'r'),
                                                      beschrifte(x - 9, y - 21, 'x', ORANGE))
    b = b.bild('Kreis mit Mittelpunkt M und Radius r. Eine Sehne hat vom Mittelpunkt den Abstand d. Der Winkel x liegt bei M zwischen den Radien zu den beiden Enden der Sehne.')
    z, r = 3.4, 1.3
    w = asin(r / z)
    T1, T2 = (z - z * cos(w) ** 2, z * cos(w) * sin(w)), (z - z * cos(w) ** 2, -z * cos(w) * sin(w))
    c = Skizze(dict(M=(0, 0), P=(z, 0), S=T1, T=T2, l=(-r, 0), o=(0, r), u=(0, -r)), 170, 18)
    x, y = c.P('M')
    c.dazu(kreis(x, y, c.m * r, BLAU, 2, BLAU + '14')).linien('PS', 'PT').linien('MP', farbe=GRAU, dicke=1.4, art='5 4').linien('MS', farbe=GRUEN)
    c.recht('S', 'M', 'P', 8).winkel('P', 'S', 'T', '', 34, ORANGE).punkte('M', 'P').dazu(name(x - 9, y + 13, 'M'), name(c.P('P')[0] + 9, y + 5, 'P'))
    c.dazu(beschrifte((x + c.P('S')[0]) / 2 - 9, (y + c.P('S')[1]) / 2, 'r'), beschrifte((x + c.P('P')[0]) / 2 + 2, y + 12, 'z'), beschrifte(c.P('P')[0] - 43, y - 9, 'x', ORANGE))
    c = c.bild('Kreis mit Mittelpunkt M und Radius r. Vom Punkt P gehen zwei Tangenten an den Kreis. Die Strecke MP heisst z, der Winkel x liegt bei P zwischen den Tangenten.')
    return tafel([('Bild A', a), ('Bild B', b), ('Bild C', c)], 3, 160)


def b_nut():
    """V-Nut mit Öffnungswinkel 70°, Rundstab mit Radius 1."""
    w, r = 70, 1.0
    z = r / sin(radians(w / 2))
    H, o = z + r, 2.05
    e = o * tan(radians(w / 2))
    s = Skizze(dict(S=(0, 0), L=(-e, o), R=(e, o), l=(-e - 0.7, o), r=(e + 0.7, o), M=(0, z), T=(0, H), u=(0, -0.5)), 210, 16, rechts=26, oben=4)
    s.dazu(vieleck([s.P(q) for q in ((-e - 0.7, o), (-e, o), (0, 0), (e, o), (e + 0.7, o), (e + 0.7, -0.5), (-e - 0.7, -0.5))], 'none', 0, GRAU + '30'))
    s.linien('lL', 'LS', 'SR', 'Rr', farbe=SCHWARZ)
    x, y = s.P('M')
    B = polar(z * cos(radians(w / 2)), 90 - w / 2)
    s.dazu(kreis(x, y, s.m * r, BLAU, 2, BLAU + '18')).linien('SM', farbe=GRAU, dicke=1.3, art='5 4').linien(('M', B), farbe=GRUEN)
    s.recht(B, 'M', 'S', 8).winkel('S', 'L', 'R', '', 26).punkte('M')
    s.dazu(name(x - 11, y + 2, 'M'), beschrifte((x + s.P(B)[0]) / 2 + 3, (y + s.P(B)[1]) / 2 - 11, 'r'), beschrifte(x - 7, s.P('S')[1] - 36, 'α', ORANGE))
    X, y1, y2 = s.P('r')[0] + 12, s.P('S')[1], s.P('T')[1]
    s.dazu(strecke(X, y1, X, y2, GRAU, 1.3), strecke(X - 5, y1, X + 5, y1, GRAU, 1.3), strecke(X - 5, y2, X + 5, y2, GRAU, 1.3), beschrifte(X + 13, (y1 + y2) / 2, 'H'),
           strecke(x + 4, y2, X - 8, y2, GRAU, 1, '3 4'), strecke(x + 4, y1, X - 8, y1, GRAU, 1, '3 4'))
    return s.bild('Querschnitt: Ein Rundstab mit Radius r und Mittelpunkt M liegt in einer keilförmigen Nut mit dem Öffnungswinkel Alpha und berührt beide Wände. '
                  'H ist die Höhe vom Grund der Nut bis zum höchsten Punkt des Stabs.')


def b_wand():
    """Auge 1.7 m über Boden, 15 m vor der Wand, Blickwinkel 12° und 27° nach oben."""
    a, d = 1.7, 15
    u, o = a + d * tan(radians(12)), a + d * tan(radians(27))
    s = Skizze(dict(O=(0, 0), A=(0, a), F=(d, 0), U=(d, u), T=(d, o), W=(d, 10.4), H=(d, a)), 265, 20, rechts=34, links=8, unten=6)
    s.linien('OF', 'FW', farbe=SCHWARZ).linien('AU', 'AT', farbe=BLAU, dicke=1.7).linien('AH', farbe=GRAU, dicke=1.2, art='5 4').linien('OA', farbe=GRAU, dicke=1.6)
    s.linien('UT', farbe=ORANGE, dicke=6).punkte('A')
    s.winkel('A', 'H', 'U', '12°', 58, SCHWARZ, 77).winkel('A', 'H', 'T', '', 102)
    x, y = s.P('A')
    s.dazu(schrift(x + 122 * cos(radians(19.5)), y - 122 * sin(radians(19.5)) + 5, '27°', ORANGE, 13), schrift(x - 7, y - 7, 'Auge', SCHWARZ, 12), schrift(s.P('W')[0] + 6, (s.P('U')[1] + s.P('T')[1]) / 2 + 4, 'Banner', ORANGE, 13, 'start'))
    m = s.P('F')[1]
    s.dazu(schrift((x + s.P('F')[0]) / 2, m + 17, '15 m', SCHWARZ, 13), schrift(x + 7, (y + m) / 2 + 6, '1.7 m', SCHWARZ, 12, 'start'))
    return s.bild('Seitenansicht: Das Auge ist 1.7 m über dem Boden und 15 m von einer Wand entfernt. Zur Unterkante eines Banners an der Wand geht der Blick 12° '
                  'über die Horizontale, zur Oberkante 27°.')


def b_ballon():
    g, h = 400, 400 / (1 / tan(radians(38)) + 1 / tan(radians(51)))
    s = Skizze(dict(P=(0, 0), Q=(g, 0), B=(h / tan(radians(38)), h), F=(h / tan(radians(38)), 0)), 270, 26, oben=6)
    s.linien('PQ', farbe=SCHWARZ).linien('PB', 'QB').linien('BF', farbe=GRUEN, art='5 4').recht('F', 'B', 'Q').winkel('P', 'Q', 'B', '38°').winkel('Q', 'P', 'B', '51°')
    x, y = s.P('B')
    s.dazu(kreis(x, y - 9, 9, ORANGE, 1.6, ORANGE + '40'), beschrifte(x - 11, (y + s.P('F')[1]) / 2 + 8, 'h', GRUEN)).ecke('P', dx=-12, dy=6).ecke('Q', dx=12, dy=6)
    s.dazu(schrift((s.P('P')[0] + s.P('Q')[0]) / 2, s.P('P')[1] + 18, '400 m', SCHWARZ, 13))
    return s.bild('Zwei Punkte P und Q am Boden sind 400 m voneinander entfernt. Über der Strecke PQ steht ein Ballon in der Höhe h. Von P aus erscheint er unter 38°, von Q aus unter 51°.')


# ── Bilder: allgemeines Dreieck ───────────────────────────────────────────────────────────────────
def b_kreis(loesung=False):
    """Kreis mit Durchmesser BD = 13 cm, A und C auf verschiedenen Seiten."""
    B, D = (0, 0), (13, 0)
    A, C = polar(13 * cos(radians(36)), 36), polar(13 * cos(radians(21)), -21)
    s = Skizze(dict(A=A, B=B, C=C, D=D, o=(6.5, 6.5), u=(6.5, -6.5)), 220, 24)
    x, y = s.P((6.5, 0))
    s.dazu(kreis(x, y, 6.5 * s.m, GRAU, 1.6)).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA').linien('BD', farbe=GRUEN).linien('AC', farbe=ORANGE, art='' if loesung else '6 4')
    s.winkel('B', 'D', 'A', '36°', 28, SCHWARZ).winkel('B', 'D', 'C', '21°', 36, SCHWARZ).punkte((6.5, 0))
    s.dazu(name(x - 4, y + 18, 'M'))
    if loesung:
        s.recht('A', 'B', 'D')
    for n, (dx, dy) in dict(A=(2, -14), B=(-14, 0), C=(6, 14), D=(14, 0)).items():
        s.ecke(n, dx=dx, dy=dy)
    return s.bild('Kreis mit Mittelpunkt M. Die Ecken A, B, C und D des Vierecks liegen auf dem Kreis, die Diagonale BD geht durch M. Bei B liegen die Winkel 36° '
                  'zwischen BD und BA und 21° zwischen BD und BC. Die Diagonale AC ist eingezeichnet.' + (' Bei A liegt ein rechter Winkel.' if loesung else ''))


def b_schiene(stuetze=None):
    """Schiene unter 48° über dem Boden, Punkt B 90 cm vom Fuss A."""
    p = dict(A=(0, 0), B=(90, 0), S=polar(112, 48), e=(104, 0))
    s = Skizze(p, 220, 22, unten=6)
    if stuetze:
        for b, farbe in zip(treffer(48, 90, stuetze, 200), (ORANGE, GRUEN)):
            s.linien(('B', polar(b, 48)), farbe=farbe).punkte(polar(b, 48))
            x, y = s.P(tuple((u + v) / 2 for u, v in zip((90, 0), polar(b, 48))))
            s.dazu(schrift(x + (8 if b > 50 else -4), y - (0 if b > 50 else 9), f'{stuetze} cm', farbe, 13, 'start' if b > 50 else 'middle'))
    s.linien('Ae', farbe=SCHWARZ).linien('AS', dicke=4).punkte('A', 'B').winkel('A', 'B', 'S', '48°', 26)
    s.dazu(name(s.P('A')[0] - 10, s.P('A')[1] + 12, 'A'), name(s.P('B')[0], s.P('B')[1] + 18, 'B'), schrift((s.P('A')[0] + s.P('B')[0]) / 2, s.P('A')[1] + 18, '90 cm', SCHWARZ, 13))
    if not stuetze:
        s.dazu(schrift(*(lambda q: (q[0] - 34, q[1]))(s.P(polar(66, 48))), 'Schiene', BLAU, 13))
    return s.bild('Eine Schiene steigt vom Punkt A aus unter 48° an. Der Punkt B liegt 90 cm von A entfernt am Boden.' + (
        f' Zwei Stützen von je {stuetze} cm führen von B zu zwei verschiedenen Stellen der Schiene.' if stuetze else ''))


def b_zweimal():
    """Die beiden Dreiecke zu b = 8, c = 10.4, beta = 40°; im Text sind nur das Verhältnis 1.3 und der Winkel gegeben."""
    aus = []
    for n, a in enumerate(treffer(40, 10.4, 8, 30)[::-1], 1):
        C, B, A = polar(a, 0), (0, 0), polar(10.4, 40)
        s = Skizze(dict(A=A, B=B, C=C, r=(12.6, 0)), 165, 26, unten=4)
        s.mitte = tuple(sum(q[i] for q in (A, B, C)) / 3 for i in (0, 1))
        s.flaeche('A', 'B', 'C').linien('AB', 'BC', 'CA')
        x, y = s.P('B')
        s.winkel('B', 'C', 'A', '', 18).dazu(schrift(x + (36 if n == 1 else 22), y - 7 if n == 1 else y + 18, '40°', ORANGE, 13))
        s.winkel('C', 'A', 'B', '', 11, GRUEN).ecken('A', 'B').ecke('C', dx=11, dy=9).seite('A', 'B', 'c').seite('A', 'C', 'b', 11)
        aus.append((f'Dreieck {n}', s.bild(f'Dreieck {n} mit dem {"spitzen" if n == 1 else "stumpfen"} Winkel Gamma bei C.')))
    return tafel(aus, 2, 190)


FORMEN = {'Figur A': lambda s, x: inhalt((0, 0), (s, 0), polar(s, degrees(x))),
          'Figur B': lambda s, x: inhalt((0, 0), (s, 0), (s + s * cos(x), s * sin(x)), (s * cos(x), s * sin(x))),
          'Figur C': lambda s, x: inhalt((0, 0), (2 * s * cos(x), 0), (s * cos(x), s * sin(x))),
          'Figur D': lambda s, x: inhalt((0, 0), (s, 0), (s, s * tan(x)))}


def b_formen():
    g = lambda w: polar(1, w)
    a = dreieck('Figur A: Dreieck, zwei Seiten s schliessen den Winkel x ein.', (0, 0), (1, 0), g(38), 120, 90, [('AB', 's'), ('CA', 's')], [('A', 'x', 20)], rand=25)
    s = Skizze(dict(A=(0, 0), B=(1, 0), C=(1 + g(52)[0], g(52)[1]), D=g(52)), 145, 25, 100).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA')
    b = s.winkel('A', 'B', 'D', 'x', 18).seite('A', 'B', 's').seite('B', 'C', 's').seite('C', 'D', 's').seite('D', 'A', 's').bild('Figur B: Rhombus mit der Seite s und dem Winkel x.')
    c = dreieck('Figur C: gleichschenkliges Dreieck mit den Schenkeln s und den beiden Basiswinkeln x.', (0, 0), (2 * cos(radians(38)), 0), g(38), 140, 90,
                [('CA', 's'), ('BC', 's')], [('A', 'x', 20), ('B', 'x', 20)], rand=25)
    d = dreieck('Figur D: rechtwinkliges Dreieck, die Kathete am Winkel x heisst s.', (0, 0), (1, 0), (1, tan(radians(38))), 120, 90, [('AB', 's')], [('A', 'x', 20)], 'B', rand=25)
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c), ('Figur D', d)], 4, 140)


# Vier Dreiecke, je mit der Grösse x aus den Koordinaten; dazu Gleichungen als Text und als Funktion (rechts minus links)
ANSATZ = {r'\(x = 9 \cdot \sin(35^\circ)\)': lambda x: x - 9 * sin(radians(35)),
          r'\(x = 9 \cdot \cos(35^\circ)\)': lambda x: x - 9 * cos(radians(35)),
          r'\(\frac{x}{\sin(50^\circ)} = \frac{8}{\sin(58^\circ)}\)': lambda x: x / sin(radians(50)) - 8 / sin(radians(58)),
          r'\(\frac{x}{\sin(72^\circ)} = \frac{8}{\sin(58^\circ)}\)': lambda x: x / sin(radians(72)) - 8 / sin(radians(58)),
          r'\(x^2 = 6^2 + 7^2 - 2 \cdot 6 \cdot 7 \cdot \cos(112^\circ)\)': lambda x: x * x - 85 + 84 * cos(radians(112)),
          r'\(x^2 = 6^2 + 7^2\)': lambda x: x * x - 85,
          r'\(\cos(x) = \frac{5^2 + 10^2 - 7^2}{2 \cdot 5 \cdot 10}\)': lambda x: cos(radians(x)) - (25 + 100 - 49) / 100,
          r'\(\cos(x) = \frac{5^2 + 7^2 - 10^2}{2 \cdot 5 \cdot 7}\)': lambda x: cos(radians(x)) - (25 + 49 - 100) / 70}


def drei(n):
    """(A, B, C, gesuchte Grösse) der Dreiecke 1 bis 4."""
    if n == 1:                                                   # rechter Winkel bei C, Hypotenuse 9, Winkel 35° bei A
        A, B, C = (0, 0), (9 * cos(radians(35)), 9 * sin(radians(35))), (9 * cos(radians(35)), 0)
        return A, B, C, weit(B, C)
    if n == 2:                                                   # AB = 8, Winkel 50° bei A und 72° bei B, gesucht BC
        r = 8 * sin(radians(72)) / sin(radians(58))
        A, B, C = (0, 0), (8, 0), polar(r, 50)
        return A, B, C, weit(B, C)
    if n == 3:
        A, B, C = (0, 0), (7, 0), polar(6, 112)
        return A, B, C, weit(B, C)
    c = (25 + 100 - 49) / 100                                    # Seiten 5 (AC), 10 (AB), 7 (BC), gesucht der Winkel bei C
    A, B, C = (0, 0), (10, 0), (5 * c, 5 * sqrt(1 - c * c))
    return A, B, C, winkel_bei(C, A, B)


def ansatz(n):
    """Die einzige Gleichung, die von der gemessenen Grösse erfüllt wird."""
    passt = [g for g, f in ANSATZ.items() if abs(f(drei(n)[3])) < 1e-9]
    assert len(passt) == 1, (n, passt)
    return passt[0]


def b_ansatz():
    w = [dreieck('Dreieck 1: rechtwinklig, Hypotenuse 9 cm, Winkel 35°, gesucht ist die Seite x gegenüber diesem Winkel.', *drei(1)[:3], 115, 100, [('AB', '9 cm'), ('BC', 'x')], [('A', '35°')], 'C', links=10),
         dreieck('Dreieck 2: Seite 8 cm mit den anliegenden Winkeln 50° und 72°, gesucht ist die Seite x gegenüber dem Winkel 50°.', *drei(2)[:3], 130, 110, [('AB', '8 cm'), ('BC', 'x')], [('A', '50°'), ('B', '72°')]),
         dreieck('Dreieck 3: Zwei Seiten 6 cm und 7 cm schliessen den Winkel 112° ein, gesucht ist die Seite x gegenüber.', *drei(3)[:3], 130, 100, [('AB', '7 cm'), ('CA', '6 cm'), ('BC', 'x')], [('A', '112°', 13, ORANGE, 27)], links=14),
         dreieck('Dreieck 4: Seiten 5 cm, 7 cm und 10 cm, gesucht ist der Winkel x gegenüber der Seite von 10 cm.', *drei(4)[:3], 120, 100, [('AB', '10 cm'), ('CA', '5 cm'), ('BC', '7 cm')], [('C', 'x', 14)], links=10, rechts=10)]
    return tafel([(f'Dreieck {i}', b) for i, b in enumerate(w, 1)], 4, 150)


def viereckpunkte():
    B, D = (0, 0), (12, 0)
    return polar(7.8, 42), B, (12 - 6.9 * cos(radians(31)), -6.9 * sin(radians(31))), D


def b_viereck():
    A, B, C, D = viereckpunkte()
    s = Skizze(dict(A=A, B=B, C=C, D=D), 270, 28).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA').linien('BD', farbe=GRUEN)
    s.seite('A', 'B', '7.8 cm', 25).seite('C', 'D', '6.9 cm', 25).winkel('B', 'A', 'D', '42°', 30).winkel('D', 'B', 'C', '31°', 34)
    x, y = s.P((6.6, 0))
    s.dazu(schrift(x, y - 6, '12 cm', GRUEN, 14)).ecken('A', 'B', 'C', 'D')
    return s.bild('Viereck ABCD mit der Diagonale BD von 12 cm. AB misst 7.8 cm, CD 6.9 cm. Zwischen AB und BD liegt bei B der Winkel 42°, zwischen BD und CD bei D der Winkel 31°.')


def trapezpunkte():
    return (0, 0), (11, 0), polar(9, 32), polar(9 * sin(radians(32)) / sin(radians(118)), 62)


def ohnepunkte():
    """Viereck mit AB = 7, AD = 5, 96° bei A, BC = CD und 50° bei C."""
    A, B, D = (0, 0), (7, 0), polar(5, 96)
    m, d = ((B[0] + D[0]) / 2, (B[1] + D[1]) / 2), weit(B, D)
    h = d / 2 / tan(radians(25))
    return A, B, (m[0] + h * (B[1] - D[1]) / d * -1, m[1] + h * (B[0] - D[0]) / d), D


OHNE = ohnepunkte()


def b_ohne():
    s = Skizze(dict(zip('ABCD', OHNE)), 175, 28, links=10).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA').linien('BD', farbe=GRUEN)
    s.seite('A', 'B', '7 cm', 16).seite('D', 'A', '5 cm', 13).winkel('A', 'B', 'D', '96°', 16).winkel('C', 'D', 'B', '50°', 22)
    return s.ecken('A', 'B', 'C', 'D').bild('Viereck ABCD mit der Diagonale BD. Sie trennt das Dreieck ABD mit dem Winkel 96° bei A vom gleichschenkligen Dreieck BCD mit dem Winkel 50° bei C.')


def b_trapez():
    A, B, C, D = trapezpunkte()
    s = Skizze(dict(A=A, B=B, C=C, D=D), 260, 28).flaeche('A', 'B', 'C', 'D').linien('AB', 'BC', 'CD', 'DA').linien('AC', farbe=GRUEN)
    s.seite('A', 'B', '11 cm').winkel('A', 'B', 'C', '32°', 36).winkel('D', 'A', 'C', '118°', 14)
    x, y = s.P(polar(5.6, 32))
    s.dazu(schrift(x + 16, y + 14, '9 cm', GRUEN, 14)).ecken('A', 'B', 'C', 'D')
    return s.bild('Trapez ABCD, die Seiten AB und CD sind parallel. AB misst 11 cm, die Diagonale AC 9 cm. Zwischen AB und AC liegt der Winkel 32°, bei D der Winkel 118°.')


def b_geraden(dritte=False):
    k = [dict(f=lambda x: 0.5 * x + 0.5, name='g', bei=5.3, dx=2, dy=18, farbe=BLAU), dict(f=lambda x: 3 * x - 2, name='h', bei=1.75, dx=-14, dy=0, farbe=ORANGE)]
    if dritte:
        m = tan(atan(0.5) + radians(20))
        k.append(dict(f=lambda x: 1 + m * (x - 1), name='k', bei=4.6, dx=-14, dy=0, farbe=GRUEN, art='6 4'))
    return graph_frei('Zwei Geraden im Koordinatensystem: g steigt flach, h steil. Sie schneiden sich im Punkt P(1|1).' + (' Dazwischen verläuft eine dritte Gerade k durch P.' if dritte else ''),
                      (-2, 6, -2, 5), k, [dict(x=1, y=1, name='P', dx=8, dy=17, farbe=SCHWARZ)], einheit=(30, 30))


def b_linien():
    A, C, B = (0, 0), polar(8, 70), (11, 0)
    w = 2 * 8 * 11 * cos(radians(35)) / 19                       # nur für das Bild
    s = Skizze(dict(A=A, B=B, C=C, M=(5.5, 0), W=polar(w, 35)), 240, 26, unten=22).flaeche('A', 'B', 'C').linien('AB', 'BC', 'CA').linien('CM', farbe=GRUEN).linien('AW', farbe=ORANGE)
    s.seite('A', 'C', '8 cm').winkel('A', 'W', 'C', '', 24).winkel('A', 'B', 'W', '', 28).punkte('M').ecken('A', 'B', 'C')
    x, y = s.P('M')
    a, b = s.P('A')[0], s.P('B')[0]
    s.dazu(strecke(a, y + 27, b, y + 27, GRAU, 1.3), strecke(a, y + 22, a, y + 32, GRAU, 1.3), strecke(b, y + 22, b, y + 32, GRAU, 1.3), schrift(x, y + 43, '11 cm', SCHWARZ, 13))
    s.dazu(name(x, y + 19, 'M'), beschrifte(s.P((4.75, 0))[0], s.P((0, 5.0))[1], 's_c', GRUEN), beschrifte(s.P((6.6, 0))[0], s.P((0, 3.6))[1], 'w_α', ORANGE))
    return s.bild('Dreieck ABC mit AB = 11 cm und AC = 8 cm. Eingezeichnet sind die Seitenhalbierende von C zur Mitte M der Seite AB und die Winkelhalbierende des Winkels bei A bis zur Seite BC.')


# ── Bilder: Vertiefung, Zusatz, Anwendungen ───────────────────────────────────────────────────────
def b_hoehe():
    """Die beiden Dreiecke zu b = 9, a = 7.5, h_c = 6: Fusspunkt innen und aussen."""
    f, g, aus = sqrt(81 - 36), sqrt(7.5 ** 2 - 36), []
    for n, c in ((1, f + g), (2, f - g)):
        s = Skizze(dict(A=(0, 0), B=(c, 0), C=(f, 6), F=(f, 0), r=(11.4, 0)), 175, 26, unten=6)
        s.mitte = ((c + f) / 3, 2)
        s.flaeche('A', 'B', 'C').linien('AB', 'BC', 'CA').linien('CF', farbe=GRUEN).recht('F', 'C', 'A', 8)
        if n == 2:
            s.linien('BF', farbe=GRAU, dicke=1.3, art='5 4')
        s.seite('A', 'C', 'b').seite('B', 'C', 'a').winkel('B', 'A', 'C', 'β' if n == 1 else '', 16 if n == 1 else 12)
        x, y = s.P((f, 2.6))
        s.dazu(beschrifte(x + (14 if n == 2 else -13), y, 'h_c', GRUEN), name(*(lambda q: (q[0] - 12, q[1] + 8))(s.P('A')), 'A'), name(s.P('C')[0], s.P('C')[1] - 9, 'C'),
               name(s.P('B')[0] + (11 if n == 1 else 7), s.P('B')[1] + (8 if n == 1 else 18), 'B'))
        if n == 2:
            s.dazu(name(s.P('B')[0] - 13, s.P('B')[1] + 18, 'β', ORANGE))
        aus.append((f'Fusspunkt {"innen" if n == 1 else "aussen"}', s.bild(f'Dreieck ABC mit der Höhe von C. Der Fusspunkt liegt {"auf" if n == 1 else "ausserhalb von"} der Seite c.')))
    return tafel(aus, 2, 180)


def b_mast():
    """Mast mit Fuss F, P südlich (nach vorn), Q östlich (nach rechts)."""
    h = 150 / sqrt(1 / tan(radians(32)) ** 2 + 1 / tan(radians(25)) ** 2)
    p, q = h / tan(radians(32)), h / tan(radians(25))
    R = Raum((104, 112), 1.45, 40, 0.62)
    F, P, Q, S = (0, 0, 0), (p, 0, 0), (0, q, 0), (0, 0, h)
    pt = lambda a: R.p(*a)
    boden = f'<path d="M{"L".join("%.1f %.1f" % pt(a) for a in (F, P, Q))}Z" fill="{GRAU}" fill-opacity="0.13"/>'
    w = lambda e, z1, z2, r: (lambda x, y, a, b: bogen(x, y, r, min(a, b), max(a, b), ORANGE, 1.7))(*pt(e), *(degrees(atan2(pt(e)[1] - pt(z)[1], pt(z)[0] - pt(e)[0])) for z in (z1, z2)))
    m = lambda a, b, t=0.5: tuple(u + t * (v - u) for u, v in zip(pt(a), pt(b)))
    return figur('Schrägbild: Ein vertikaler Mast steht mit dem Fuss F auf einer horizontalen Ebene. P und Q liegen in der Ebene, bei F bilden die Strecken zu P und Q einen rechten Winkel. '
                 'Die Spitze S erscheint von P aus unter 32°, von Q aus unter 25°. P und Q sind 150 m voneinander entfernt.', 335, 186,
                 boden, R.kanten((F, P), (F, Q), farbe=GRAU, dicke=1.5), R.kanten((P, Q), farbe=SCHWARZ), R.kanten((P, S), (Q, S), farbe=BLAU, dicke=1.7), R.kanten((F, S), farbe=GRUEN, dicke=4),
                 w(P, F, S, 34), w(Q, F, S, 44),
                 f'<path d="M{pt((12, 0, 0))[0]:.1f} {pt((12, 0, 0))[1]:.1f}L{pt((12, 12, 0))[0]:.1f} {pt((12, 12, 0))[1]:.1f}L{pt((0, 12, 0))[0]:.1f} {pt((0, 12, 0))[1]:.1f}" {_strich(GRAU, 1.2, "")}/>',
                 schrift(pt(P)[0] + 40, pt(P)[1] - 46, '32°', ORANGE, 13), schrift(pt(Q)[0] - 60, pt(Q)[1] - 9, '25°', ORANGE, 13),
                 schrift(m(P, Q)[0] + 14, m(P, Q)[1] + 16, '150 m', SCHWARZ, 13, 'start'), name(pt(S)[0], pt(S)[1] - 8, 'S'), name(pt(F)[0] + 13, pt(F)[1] - 7, 'F'), name(pt(P)[0] - 8, pt(P)[1] + 16, 'P'),
                 name(pt(Q)[0] + 13, pt(Q)[1] + 6, 'Q'))


def b_sprenger(loesung=False):
    """Kreise mit den Radien 5 und 8, Mittelpunkte 10 voneinander entfernt; S und T bei x = 3.05."""
    y0 = sqrt(25 - 3.05 ** 2)
    M, N, S, T = (0, 0), (10, 0), (3.05, y0), (3.05, -y0)
    s = Skizze(dict(l=(-5, 0), e=(18, 0), o=(10, 8), u=(10, -8), S=S, T=T), 270, 14)
    (x1, y1), (x2, y2), a, b = s.P(M), s.P(N), s.P(S), s.P(T)
    s.dazu(kreis(x1, y1, 5 * s.m, BLAU, 2), kreis(x2, y2, 8 * s.m, BLAU, 2),
           f'<path d="M{a[0]:.1f} {a[1]:.1f}A{5 * s.m:.1f} {5 * s.m:.1f} 0 0 1 {b[0]:.1f} {b[1]:.1f}A{8 * s.m:.1f} {8 * s.m:.1f} 0 0 1 {a[0]:.1f} {a[1]:.1f}Z" fill="{BLAU}" fill-opacity="0.25"/>')
    s.linien((M, N), farbe=SCHWARZ, dicke=1.4).punkte(M, N).punkte('S', 'T')
    s.dazu(name(a[0] + 1, a[1] - 9, 'S'), name(b[0] + 1, b[1] + 19, 'T'))
    if loesung:
        s.linien((M, 'S'), (M, 'T'), (N, 'S'), (N, 'T'), farbe=GRUEN, dicke=1.7).linien('ST', farbe=ORANGE).winkel(M, 'S', 'T', '', 16).winkel(N, 'S', 'T', '', 30)
        s.dazu(beschrifte(x1 - 16, y1, 'φ_1', ORANGE), beschrifte(x2 + 15, y2, 'φ_2', ORANGE))
    else:
        p, q = polar(5, 215), polar(8, -40, N)
        s.linien((M, p), (N, q), farbe=GRAU, dicke=1.4)
        s.dazu(schrift(x1 + 6.9 * s.m, y1 + 17, '10 m', SCHWARZ, 13), schrift(s.P(p)[0] + 34, s.P(p)[1] + 3, '5 m', SCHWARZ, 13), schrift((x2 + s.P(q)[0]) / 2 + 17, (y2 + s.P(q)[1]) / 2 - 6, '8 m', SCHWARZ, 13))
    return s.bild('Zwei Kreise mit den Radien 5 m und 8 m, die Mittelpunkte sind 10 m voneinander entfernt. Sie schneiden sich in S und T, die gemeinsame Fläche ist getönt.'
                  + (' Von beiden Mittelpunkten führen Radien zu S und T, die Winkel dazwischen heissen Phi 1 und Phi 2.' if loesung else ''))


def b_module():
    a, h, u = 1.7 * cos(radians(20)), 1.7 * sin(radians(20)), 1.7 * sin(radians(20)) / tan(radians(19))
    s = Skizze(dict(A=(0, 0), F=(a, 0), T=(a, h), E=(a + u, 0), G=(a + u + a, 0), U=(a + u + a, h), l=(-0.15, 0), r=(a + u + a + 0.2, 0)), 350, 14, oben=34, unten=8)
    k = 0.62
    s.linien('lr', farbe=SCHWARZ).linien('AT', 'EU', dicke=5).linien('FT', 'GU', farbe=GRAU, dicke=1.6)
    s.linien(('E', (a - u * k * 0.55, h + (h * k * 0.55))), farbe=ORANGE, dicke=1.5, art='6 4')
    s.winkel('A', 'F', 'T', '20°', 34, SCHWARZ, 47).winkel('E', 'F', 'T', '19°', 38, ORANGE, 53)
    s.dazu(schrift(s.P((a / 2, h / 2))[0] - 14, s.P((a / 2, h / 2))[1] - 9, '1.7 m', SCHWARZ, 13), schrift(s.P((a - 0.42, 0))[0], s.P((0, h + 0.36))[1], 'Sonne', ORANGE, 13, 'end'))
    return s.bild('Seitenansicht: Zwei gleiche Solarmodule von 1.7 m Länge stehen hintereinander auf einem Flachdach, um 20° geneigt. Ein Sonnenstrahl unter 19° zur Horizontalen streift '
                  'die Oberkante des vorderen Moduls und trifft das Dach genau an der Unterkante des hinteren.')


def b_kamera():
    s = Skizze(dict(K=(0, 4.2), F=(0, 0), A=(2, 0), B=(12, 0), e=(12.8, 0), w=(0, 4.9)), 290, 16, links=22, unten=18)
    s.flaeche('K', 'A', 'B', farbe=ORANGE).linien('Fw', 'Fe', farbe=SCHWARZ).linien('KA', 'KB', farbe=ORANGE).winkel('K', 'A', 'B', 'x', 34, ORANGE, 46).punkte('K', r=4)
    x, y = s.P('F')
    s.dazu(schrift(x - 6, (y + s.P('K')[1]) / 2 + 4, '4.2 m', SCHWARZ, 13, 'end'), schrift((x + s.P('A')[0]) / 2, y + 17, '2 m', SCHWARZ, 13), strecke(x, y + 24, s.P('B')[0], y + 24, GRAU, 1.3),
           strecke(x, y + 19, x, y + 29, GRAU, 1.3), strecke(s.P('B')[0], y + 19, s.P('B')[0], y + 29, GRAU, 1.3), schrift(s.P((7.5, 0))[0], y + 20, '12 m', SCHWARZ, 13))
    return s.bild('Seitenansicht: Eine Kamera hängt 4.2 m über dem Boden an einer Wand. Ihr Sichtfeld mit dem Öffnungswinkel x erfasst den Boden von 2 m bis 12 m Abstand von der Wand.')


def b_drohne():
    A, B = (0, 0), (420, 0)
    C = polar(310, -65, B)
    s = Skizze(dict(A=A, B=B, C=C, v=(540, 0)), 270, 26, oben=4).flaeche('A', 'B', 'C').linien('AB', 'BC').linien('CA', farbe=GRUEN, art='6 4').linien('Bv', farbe=GRAU, dicke=1.3, art='4 4')
    s.winkel('B', 'v', 'C', '65°', 24).seite('A', 'B', '420 m').ecke('A', dx=-13, dy=0).ecke('B', dx=0, dy=-13).ecke('C', dx=12, dy=8)
    x, y = s.P(polar(170, -65, B))
    s.dazu(schrift(x + 9, y + 4, '310 m', SCHWARZ, 14, 'start'))
    return s.bild('Flug von oben gesehen: 420 m geradeaus von A nach B, dort eine Drehung um 65° nach rechts, dann 310 m bis C. Der direkte Rückweg von C nach A ist strichliert.')


def b_bojen():
    p, q = 60 * sin(radians(48)) / sin(radians(68)), 60 * sin(radians(75)) / sin(radians(41))
    s = Skizze(dict(A=(0, 0), B=(60, 0), P=polar(p, 64), Q=polar(q, 64), l=(-14, 0), r=(76, 0)), 220, 24, 210)
    s.linien('lr', farbe=SCHWARZ).linien('AQ').linien('BP', 'BQ', farbe=BLAU, dicke=1.6).punkte('A', 'B').punkte('P', 'Q', r=4.5, farbe=ORANGE)
    s.winkel('A', 'B', 'Q', '64°', 24, SCHWARZ).winkel('B', 'A', 'P', '48°', 24, SCHWARZ, 42).winkel('B', 'A', 'Q', '', 58)
    x, y = s.P('B')
    s.dazu(beschrifte(x - 74 * cos(radians(14)), y - 74 * sin(radians(14)), '75°', ORANGE, 13))
    for n, dx, dy in (('A', 0, 13), ('B', 0, 13), ('P', -14, -2), ('Q', -14, -2)):
        s.ecke(n, dx=dx, dy=dy)
    s.dazu(schrift((s.P('A')[0] + x) / 2, y + 18, '60 m', SCHWARZ, 13))
    return s.bild('Zwei Punkte A und B am Ufer, 60 m voneinander entfernt. Die Bojen P und Q liegen von A aus genau hintereinander unter 64° zum Ufer. Von B aus misst man zum Ufer 48° zur näheren Boje P und 75° zur Boje Q.')


def b_luke():
    C, L = polar(84, 38), polar(100, 38)
    s = Skizze(dict(A=(0, 0), B=(60, 0), C=C, L=L, e=(110, 0)), 250, 22, unten=6)
    s.linien('Ae', farbe=SCHWARZ, dicke=5).linien('AL', dicke=5).linien('BC', farbe=ORANGE, dicke=3).punkte('A', 'B', 'C', r=3.4).winkel('A', 'B', 'C', 'α', 28, SCHWARZ)
    x, y = s.P('A')
    s.dazu(name(x - 11, y + 5, 'A'), name(s.P('B')[0], y + 20, 'B'), name(s.P('C')[0] - 7, s.P('C')[1] - 10, 'C'), schrift((s.P('B')[0] + s.P('C')[0]) / 2 + 12, (s.P('B')[1] + s.P('C')[1]) / 2 + 5, 'Stange', ORANGE, 13, 'start'),
           schrift(s.P(polar(48, 38))[0] - 12, s.P(polar(48, 38))[1] - 8, 'Luke', BLAU, 13, 'end'), schrift(s.P((92, 0))[0], y + 20, 'Rahmen', SCHWARZ, 13))
    return s.bild('Seitenansicht einer offenen Luke: Der Rahmen und die Luke treffen sich in A und bilden den Winkel Alpha. Eine Stange verbindet den Punkt B am Rahmen mit dem Punkt C an der Luke.')


def gaubepunkte():
    """A Fuss und B Oberkante der Vorderwand (1.6 m), C Schnittpunkt des Dachs unter 42° durch A mit dem Dach unter 12° durch B."""
    x = 1.6 / (tan(radians(42)) - tan(radians(12)))
    return (0, 0), (0, 1.6), (x, x * tan(radians(42)))


GAUBE = gaubepunkte()


def b_gaube():
    A, B, C = GAUBE
    s = Skizze(dict(A=A, B=B, C=C, u=polar(-1.5, 42), o=polar(3.9, 42), h=(-0.1, 0), H=(1.15, 1.6)), 250, 20, links=34, rechts=4)
    s.mitte = (0.8, 1.2)
    s.flaeche('A', 'B', 'C').linien('uo', farbe=SCHWARZ, dicke=3).linien('AB', 'BC', dicke=3)
    k = polar(-1.5, 42)
    s.linien((k, (k[0] + 1.3, k[1])), farbe=GRAU, dicke=1.3, art='5 4').linien(('B', (1.7, 1.6)), farbe=GRAU, dicke=1.3, art='5 4')
    s.winkel(k, (k[0] + 1, k[1]), 'A', '42°', 30).winkel('B', (1, 1.6), 'C', '', 62)
    x, y = s.P('B')
    s.dazu(schrift(x + 80, y - 4, '12°', ORANGE, 12), schrift(x - 7, (y + s.P('A')[1]) / 2 + 4, '1.6 m', SCHWARZ, 13, 'end'), name(x - 9, y - 5, 'B'), name(s.P('A')[0] + 7, s.P('A')[1] + 18, 'A'), name(s.P('C')[0] + 1, s.P('C')[1] - 10, 'C'))
    return s.bild('Seitenansicht: Das grosse Dach steigt unter 42°. Vom Punkt A auf dem Dach geht die 1.6 m hohe Vorderwand vertikal bis B. Von B steigt das Dach der Gaube unter 12° bis zum Punkt C auf dem grossen Dach.')


AUFGABEN = [
 # ══ Rechtwinkliges Dreieck: Kern ══════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Drei Dreiecke in einem', rechner=False, lernen='p1', bild=b_hoehendreieck(),
  werte=dict(u='4', v='3', h='2.4', p='3.2', q='1.8', alpha='atan(3/4)', beta='atan(4/3)'),
  auftrag='Die Höhe \\(h\\) zerlegt das grosse Dreieck in zwei kleine. Alle drei sind rechtwinklig. Welche Seite gehört in die Lücke?', teile=[
  t(r'\(\sin(\alpha) = \frac{\square}{u}\)', r'\(h\)', r'Im linken kleinen Dreieck ist \(u\) die Hypotenuse. Gegenüber von \(\alpha\) liegt \(h\).', '4*sin(atan(3/4))'),
  t(r'\(\cos(\beta) = \frac{\square}{v}\)', r'\(q\)', r'Im rechten kleinen Dreieck ist \(v\) die Hypotenuse. Die Ankathete von \(\beta\) ist \(q\).', '3*cos(atan(4/3))'),
  t(r'\(\tan(\beta) = \frac{h}{\square}\)', r'\(q\)', r'Tangens ist Gegenkathete durch Ankathete. Im rechten kleinen Dreieck liegt \(h\) gegenüber von \(\beta\), und \(q\) liegt an.', '2.4/tan(atan(4/3))'),
  t(r'\(\tan(\alpha) = \frac{\square}{u}\)', r'\(v\)', r'\(u\) und \(v\) sind die Katheten des grossen Dreiecks. Gegenüber von \(\alpha\) liegt \(v\).<br>Im linken kleinen Dreieck wäre es \(\frac{h}{p}\), das ist derselbe Wert.', '4*tan(atan(3/4))'),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag=r'Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel. \(\alpha\) und \(\beta\) sind die spitzen Winkel eines rechtwinkligen Dreiecks.', teile=[
  t(r'Werden alle Seiten dreimal so lang, dann wird auch \(\sin(\alpha)\) dreimal so gross.', 'Falsch',
    r'Gegenkathete und Hypotenuse wachsen um denselben Faktor, der Quotient bleibt gleich. Der Sinus hängt nur vom Winkel ab.', 'gleich((3*5)/(3*13), 3*5/13)'),
  t(r'\(\tan(\alpha)\) kann grösser als \(100\) sein.', 'Richtig',
    r'Ist die Gegenkathete mehr als hundertmal so lang wie die Ankathete, dann ist der Quotient grösser als \(100\). Das ist bei Winkeln knapp unter \(90^\circ\) so.', 'tand(89.9) > 100'),
  t(r'\(\sin(\alpha)\) und \(\cos(\beta)\) sind gleich gross.', 'Richtig',
    r'Die Gegenkathete von \(\alpha\) ist die Ankathete von \(\beta\). Beide Brüche haben denselben Zähler und die Hypotenuse als Nenner.', 'gleich(sind(23), cosd(90 - 23))'),
  t(r'Zum doppelten Winkel gehört der doppelte Sinus.', 'Falsch', r'Gegenbeispiel: \(\sin(30^\circ) = \frac{1}{2}\), aber \(\sin(60^\circ) = \frac{\sqrt{3}}{2}\) und nicht \(1\).', 'gleich(sind(60), 2*sind(30))'),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Eine Seite fehlt', rechner=True, lernen='p1', bild=b_vier(),
  auftrag='Berechne die gesuchte Seite auf zwei Dezimalen.', teile=[
  t(r'Dreieck A: \(x\)', r'\(x \approx 7.21\text{ cm}\)', r'\(x\) liegt dem Winkel gegenüber, gegeben ist die Hypotenuse. Gegenkathete und Hypotenuse gehören zum Sinus.\[ \sin(57^\circ) = \frac{x}{8.6} \]\[ x = 8.6 \cdot \sin(57^\circ) \][[8.6×sin(57)|7.212566884]]', '8.6*sind(57)'),
  t(r'Dreieck B: \(y\)', r'\(y \approx 11.27\text{ cm}\)', r'\(y\) ist die Hypotenuse, gegeben ist die Gegenkathete.\[ \sin(34^\circ) = \frac{6.3}{y} \]Die Unbekannte steht im Nenner. Mit \(y\) multiplizieren, dann durch \(\sin(34^\circ)\) teilen:\[ y = \frac{6.3}{\sin(34^\circ)} \][[6.3÷sin(34)|11.26623739]]<br>Kontrolle: Die Hypotenuse ist länger als die Kathete.', '6.3/sind(34)'),
  t(r'Dreieck C: \(z\)', r'\(z \approx 10.56\text{ cm}\)', r'Die Hypotenuse kommt nicht vor, also Tangens. \(z\) liegt gegenüber, \(4.7\text{ cm}\) liegt an.\[ \tan(66^\circ) = \frac{z}{4.7} \]\[ z = 4.7 \cdot \tan(66^\circ) \][[4.7×tan(66)|10.55637284]]', '4.7*tand(66)'),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Winkel gesucht', rechner=True, lernen='p2', lang=True,
  auftrag=r'Berechne den spitzen Winkel auf eine Dezimale. Gibt es keinen, dann begründe es.', teile=[
  t(r'Dreieck mit \(\gamma = 90^\circ\), \(a = 3.6\text{ cm}\) und \(c = 8.5\text{ cm}\). Gesucht ist \(\beta\).', r'\(\beta \approx 64.9^\circ\)', r'\(c\) ist die Hypotenuse. Von \(\beta\) aus ist \(a\) die Ankathete.\[ \cos(\beta) = \frac{3.6}{8.5} \][[cos⁻¹(3.6÷8.5)|64.94238458]]', 'acosd(3.6/8.5)', dict(beta='acos(3.6/8.5)', gamma='grad(90)')),
  t(r'Die Katheten verhalten sich wie \(4 : 7\). Gesucht ist der kleinere Winkel \(\alpha\).', r'\(\alpha \approx 29.7^\circ\)', r'Der kleinere Winkel liegt der kürzeren Kathete gegenüber. Die Längen selbst braucht es nicht, das Verhältnis genügt.\[ \tan(\alpha) = \frac{4}{7} \][[tan⁻¹(4÷7)|29.7448813]]', 'atand(4/7)', dict(alpha='atan(4/7)')),
  t(r'\(\cos(2\alpha) = 0.3\)', r'\(\alpha \approx 36.3^\circ\)', r'Der Rechner liefert zuerst \(2\alpha\).<br>[[cos⁻¹(0.3)|72.54239688]]\[ 2\alpha \approx 72.5^\circ \]Ungerundet halbieren:<br>[[cos⁻¹(0.3)÷2|36.27119844]]', 'acosd(0.3)/2', dict(alpha='acos(0.3)/2')),
  t(r'Der Sinus des Winkels ist \(1.08\).', 'Es gibt keinen solchen Winkel.', r'Die Gegenkathete müsste länger sein als die Hypotenuse. Die Hypotenuse ist aber die längste Seite, darum ist der Sinus nie grösser als \(1\). Der Rechner meldet einen Fehler.', "undefiniert('asin(1.08)')"),
  t(r'Lea tippt \(\tan(45)\) und liest \(1.619775191\) ab. Was stimmt nicht?', 'Der Rechner ist nicht auf Grad eingestellt.', r'Bei \(45^\circ\) sind beide Katheten gleich lang, der Tangens ist \(1\). Der Rechner steht auf Bogenmass (RAD). Im Menü <b>mode</b> auf DEG umstellen.', 'abs(tan(45) - 1.619775191) < 1e-9 and gleich(tand(45), 1)'),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Mit Wurzeln', rechner=False, lernen='p3', lang=True,
  auftrag='Gib die Länge exakt an.', teile=[
  t(r'Dreieck mit \(\gamma = 90^\circ\), \(\alpha = 60^\circ\) und \(b = 4\text{ cm}\). Gesucht ist \(a\).', r'\(a = 4\sqrt{3}\text{ cm}\)', r'\(a\) liegt gegenüber von \(\alpha\), \(b\) liegt an.\[ \tan(60^\circ) = \frac{a}{4} \]\[ a = 4 \cdot \tan(60^\circ) = 4\sqrt{3} \]', '4*tand(60)', grad(alpha=60, gamma=90)),
  t(r'In einem Rhombus misst ein Winkel \(60^\circ\), und die längere Diagonale ist \(9\text{ cm}\) lang. Gesucht ist die Seite \(s\).', r'\(s = 3\sqrt{3}\text{ cm}\)', r'Die Diagonalen halbieren sich und stehen senkrecht aufeinander. Die längere halbiert den Winkel von \(60^\circ\). In einem der vier kleinen Dreiecke ist \(s\) die Hypotenuse, und die halbe Diagonale \(4.5\) liegt am Winkel \(30^\circ\) an.\[ \cos(30^\circ) = \frac{4.5}{s} \]\[ s = \frac{4.5}{\cos(30^\circ)} = 4.5 \cdot \frac{2}{\sqrt{3}} \]\[ s = \frac{9}{\sqrt{3}} = \frac{9\sqrt{3}}{3} = 3\sqrt{3} \]', 'hoehe_aus(lambda s: weit((0, 0), (s + s*cosd(60), s*sind(60))) - 9, 0, 9)', dict(s='9/sqrt(3)')),
  t(r'Dreieck mit \(\gamma = 90^\circ\) und \(\alpha = 60^\circ\). Die Winkelhalbierende von \(\alpha\) ist bis zur Seite \(a\) genau \(6\text{ cm}\) lang. Gesucht ist \(a\).', r'\(a = 9\text{ cm}\)', r'Die Winkelhalbierende bildet mit \(b\) den Winkel \(30^\circ\) und ist die Hypotenuse eines kleinen rechtwinkligen Dreiecks.\[ b = 6 \cdot \cos(30^\circ) = 6 \cdot \frac{\sqrt{3}}{2} = 3\sqrt{3} \]Im ganzen Dreieck:\[ a = b \cdot \tan(60^\circ) = 3\sqrt{3} \cdot \sqrt{3} = 9 \]', '6*cosd(30)*tand(60)', dict(b='6*cosd(30)', **grad(alpha=60, gamma=90))),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Ohne Umweg über den Winkel', rechner=False, lernen='p3',
  auftrag=r'Berechne exakt. \(\alpha\) ist ein spitzer Winkel.', teile=[
  t(r'\(\tan(\alpha) = \frac{8}{15}\). Wie gross ist \(\sin(\alpha)\)?', r'\(\sin(\alpha) = \frac{8}{17}\)', r'Denk dir ein rechtwinkliges Dreieck mit der Gegenkathete \(8\) und der Ankathete \(15\). Hypotenuse:\[ \sqrt{8^2 + 15^2} = \sqrt{289} = 17 \]Der Sinus ist Gegenkathete durch Hypotenuse.', 'sin(atan(8/15))', dict(alpha='atan(8/15)')),
  t(r'\(\cos(\alpha) = \frac{2}{3}\). Wie gross ist \(\tan(\alpha)\)?', r'\(\tan(\alpha) = \frac{\sqrt{5}}{2}\)', r'Dreieck mit der Ankathete \(2\) und der Hypotenuse \(3\). Gegenkathete:\[ \sqrt{3^2 - 2^2} = \sqrt{5} \]Der Tangens ist Gegenkathete durch Ankathete.', 'tan(acos(2/3))', dict(alpha='acos(2/3)')),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Winkel als Ausdruck', rechner=False, lernen='p2', bild=b_kreisfiguren(),
  auftrag=r'Gib den Winkel \(x\) als Ausdruck mit \(\arcsin\), \(\arccos\) oder \(\arctan\) an.', teile=[
  t('Bild A', r'\(x = \arctan\left(\frac{1}{3}\right)\)', r'Gegenkathete \(u\), Ankathete \(3u\):\[ \tan(x) = \frac{u}{3u} = \frac{1}{3} \]', 'atan(u/(3*u))', dict(x='atan(1/3)')),
  t('Bild B', r'\(x = 2 \cdot \arccos\left(\frac{d}{r}\right)\)', r'Der Abstand halbiert den Winkel \(x\). Im rechtwinkligen Dreieck ist \(r\) die Hypotenuse und \(d\) die Ankathete von \(\frac{x}{2}\).\[ \cos\left(\frac{x}{2}\right) = \frac{d}{r} \]\[ \frac{x}{2} = \arccos\left(\frac{d}{r}\right) \]', '2*acos(d/r)', dict(x='2*acos(d/r)'), bedingung='d < r'),
  t('Bild C', r'\(x = 2 \cdot \arcsin\left(\frac{r}{z}\right)\)', r'Der Radius steht senkrecht auf der Tangente, und \(z\) ist die Hypotenuse. Die Strecke \(\overline{MP}\) halbiert den Winkel \(x\).\[ \sin\left(\frac{x}{2}\right) = \frac{r}{z} \]\[ \frac{x}{2} = \arcsin\left(\frac{r}{z}\right) \]', '2*asin(r/z)', dict(x='2*asin(r/z)'), bedingung='r < z'),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Rundstab in der Nut', rechner=False, lernen='p3', bild=b_nut(), lang=True,
  auftrag=r'Ein Rundstab mit Radius \(r\) liegt in einer keilförmigen Nut mit dem Öffnungswinkel \(\alpha\) und berührt beide Wände.', teile=[
  t(r'Drücke die Höhe \(H\) durch \(r\) und \(\alpha\) aus.', r'\(H = r + \frac{r}{\sin\left(\frac{\alpha}{2}\right)}\)', r'Der Radius steht senkrecht auf der Wand. Im rechtwinkligen Dreieck ist er die Gegenkathete von \(\frac{\alpha}{2}\), und die Strecke \(z\) vom Grund der Nut bis \(M\) ist die Hypotenuse.\[ \sin\left(\frac{\alpha}{2}\right) = \frac{r}{z} \]\[ z = \frac{r}{\sin\left(\frac{\alpha}{2}\right)} \]Von \(M\) bis zum höchsten Punkt kommt nochmals \(r\) dazu.', 'hoehe_aus(lambda H: (H - r)*sin(w) - r, 0, 1000)', dict(alpha='2*w', H='r + r/sin(w)', z='r/sin(w)'), bedingung='0.1 < w and w < 1.5'),
  t(r'Eine andere Nut hat den Öffnungswinkel \(60^\circ\). Statt eines Stabs mit Radius \(5\text{ mm}\) legt man einen mit Radius \(8\text{ mm}\) hinein. Um wie viel höher liegt der höchste Punkt?', r'\(9\text{ mm}\)', r'Mit \(\sin(30^\circ) = \frac{1}{2}\) ist die Höhe immer das Dreifache des Radius:\[ H = r + 2r = 3r \]\[ 3 \cdot 8 - 3 \cdot 5 = 9 \]', '(8 + 8/sind(30)) - (5 + 5/sind(30))', dict(H='3*r')),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Prozent und Grad', rechner=True, lernen='p4', lang=True,
  auftrag='Rechne mit ungerundeten Zwischenwerten.', teile=[
  t(r'Eine Standseilbahn steigt auf dem steilsten Stück mit \(110\,\%\). Timo sagt: «Mehr als \(100\,\%\) geht nicht, das wäre vertikal.» Wie gross ist der Steigungswinkel \(\alpha\) wirklich, auf eine Dezimale?', r'\(\alpha \approx 47.7^\circ\)', r'\(100\,\%\) heisst gleich viel Höhe wie horizontale Strecke. Das sind \(45^\circ\), nicht \(90^\circ\). Die Steigung ist der Tangens des Winkels:\[ \tan(\alpha) = 1.1 \][[tan⁻¹(1.1)|47.72631099]]', 'atand(1.1)', dict(alpha='atan(1.1)')),
  t(r'Weg A steigt unter \(6^\circ\), Weg B mit \(11\,\%\). Welcher ist steiler?', 'Weg B', r'Rechne \(6^\circ\) in Prozent um.<br>[[tan(6)×100|10.51042353]]<br>Weg A steigt mit rund \(10.5\,\%\), Weg B mit \(11\,\%\).', "'Weg B' if 0.11 > tand(6) else 'Weg A'"),
  t(r'Der Kilometerzähler eines Velos zeigt nach einer geraden Steigung von \(12\,\%\) genau \(500\text{ m}\) mehr an. Wie viele Höhenmeter sind das, auf eine Dezimale?', r'\(59.6\text{ m}\)', r'Die gefahrene Strecke ist die Hypotenuse, nicht die horizontale Strecke. \(60\text{ m}\) wäre darum falsch. Zuerst der Steigungswinkel:\[ \alpha = \arctan(0.12) \]\[ h = 500 \cdot \sin(\alpha) \][[500×sin(tan⁻¹(0.12))|59.57261031]]', '500*0.12/sqrt(1 + 0.12**2)', dict(alpha='atan(0.12)', h='500*0.12/sqrt(1 + 0.12**2)')),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='Banner an der Wand', rechner=True, lernen='p4', bild=b_wand(), lang=True,
  auftrag=r'Livia steht \(15\text{ m}\) vor einer Hauswand. Ihre Augen sind \(1.7\text{ m}\) über dem Boden. Die Unterkante eines Banners sieht sie unter dem Höhenwinkel \(12^\circ\), die Oberkante unter \(27^\circ\).', teile=[
  t('Wie hoch ist das Banner, auf zwei Dezimalen?', r'\(4.45\text{ m}\)', r'Beide Winkel sind von der Horizontalen aus gemessen, die Ankathete ist beide Male \(15\text{ m}\). Die Banner-Höhe ist die Differenz der beiden Gegenkatheten, nicht die Gegenkathete von \(15^\circ\).\[ 15 \cdot \tan(27^\circ) - 15 \cdot \tan(12^\circ) \approx 4.45 \][[15×tan(27)-15×tan(12)|4.454533317]]', '15*tand(27) - 15*tand(12)'),
  t('Wie hoch über dem Boden hängt die Unterkante, auf zwei Dezimalen?', r'\(4.89\text{ m}\)', r'Der Höhenwinkel beginnt beim Auge. Die Augenhöhe kommt dazu.\[ 1.7 + 15 \cdot \tan(12^\circ) \approx 4.89 \][[1.7+15×tan(12)|4.888348425]]', '1.7 + 15*tand(12)'),
  t('Unter welchem Tiefenwinkel sieht sie den Fuss der Wand, auf eine Dezimale?', r'\(6.5^\circ\)', r'Der Tiefenwinkel \(\delta\) liegt zwischen der Horizontalen durch das Auge und dem Blick nach unten.\[ \tan(\delta) = \frac{1.7}{15} \][[tan⁻¹(1.7÷15)|6.465932099]]', 'atand(1.7/15)', dict(delta='atan(1.7/15)')),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Ballon zwischen zwei Punkten', rechner=True, lernen='p4', bild=b_ballon(), lang=True,
  auftrag=r'Ein Ballon steht in der Höhe \(h\) (in m) über der Strecke \(\overline{PQ}\).', teile=[
  t(r'Stelle eine Gleichung auf, in der nur \(h\) unbekannt ist.', r'\(\frac{h}{\tan(38^\circ)} + \frac{h}{\tan(51^\circ)} = 400\)', r'Die Höhe zerlegt die \(400\text{ m}\) in zwei Strecken. In beiden rechtwinkligen Dreiecken ist \(h\) die Gegenkathete und die Strecke am Boden die Ankathete. Links:\[ \tan(38^\circ) = \frac{h}{x} \]\[ x = \frac{h}{\tan(38^\circ)} \]Rechts ist die Strecke ebenso \(\frac{h}{\tan(51^\circ)}\). Zusammen sind es \(400\text{ m}\).', '(400,)', dict(h='400*sind(38)*sind(51)/sind(91)', x='400*sind(51)*cosd(38)/sind(91)')),
  t('Wie hoch steht der Ballon, auf eine Dezimale?', r'\(h \approx 191.4\text{ m}\)', r'\(h\) ausklammern:\[ h \cdot \left(\frac{1}{\tan(38^\circ)} + \frac{1}{\tan(51^\circ)}\right) = 400 \]\[ h = \frac{400}{\frac{1}{\tan(38^\circ)} + \frac{1}{\tan(51^\circ)}} \][[400÷(1÷tan(38)+1÷tan(51))|191.4126847]]', '400*sind(38)*sind(51)/sind(91)'),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Hilfsdreieck finden', rechner=True, lernen='p1', lang=True,
  auftrag=RUND + ' Zeichne zuerst eine Skizze.', teile=[
  t(r'Ein gleichschenkliges Dreieck hat die Basis \(7\text{ cm}\) und an der Spitze den Winkel \(40^\circ\). Wie lang ist die Höhe \(h\) auf die Basis?', r'\(h \approx 9.62\text{ cm}\)', r'Die Höhe halbiert die Basis und den Winkel an der Spitze: \(3.5\text{ cm}\) und \(20^\circ\).\[ \tan(20^\circ) = \frac{3.5}{h} \]\[ h = \frac{3.5}{\tan(20^\circ)} \][[3.5÷tan(20)|9.616170968]]', '3.5/tand(20)'),
  t(r'Ein regelmässiges Neuneck hat den Umkreisradius \(10\text{ cm}\). Wie gross ist sein Umfang \(U\)?', r'\(U \approx 61.56\text{ cm}\)', r'Vom Mittelpunkt aus sind es neun gleichschenklige Dreiecke mit dem Winkel \(360^\circ : 9 = 40^\circ\). Eine halbe Seite liegt \(20^\circ\) gegenüber:\[ \frac{s}{2} = 10 \cdot \sin(20^\circ) \]\[ U = 9 \cdot 2 \cdot 10 \cdot \sin(20^\circ) \][[180×sin(20)|61.5636258]]', '9*weit(polar(10, 0), polar(10, 40))', dict(s='20*sind(20)')),
 ]),

 # ══ Allgemeines Dreieck: Kern ═════════════════════════════════════════════════════════════════════
 dict(id='k13', kompetenz=K, stufe='kern', titel='Seiten und Gegenwinkel', rechner=True, lernen='p5', lang=True,
  auftrag=RUND, teile=[
  t(r'Im Dreieck \(ABC\) ist \(\alpha = 64^\circ\), \(\gamma = 37^\circ\) und \(b = 12.5\text{ cm}\). Berechne \(a\).', r'\(a \approx 11.45\text{ cm}\)', r'Der Gegenwinkel der bekannten Seite fehlt noch:\[ \beta = 180^\circ - 64^\circ - 37^\circ = 79^\circ \]Sinussatz:\[ \frac{a}{\sin(64^\circ)} = \frac{12.5}{\sin(79^\circ)} \]\[ a = \frac{12.5 \cdot \sin(64^\circ)}{\sin(79^\circ)} \][[12.5×sin(64)÷sin(79)|11.44520625]]',
    '12.5*sind(64)/sind(180 - 64 - 37)', grad(alpha=64, beta=79, gamma=37)),
  t(r'Ein Dreieck mit der Seite \(c = 8.4\text{ cm}\) hat einen Umkreis mit dem Radius \(7\text{ cm}\). Wie gross kann der Winkel \(\gamma\) sein?', r'\(\gamma_1 \approx 36.9^\circ\) oder \(\gamma_2 \approx 143.1^\circ\)', r'Seite durch Sinus des Gegenwinkels ist der Durchmesser des Umkreises:\[ \frac{8.4}{\sin(\gamma)} = 14 \]\[ \sin(\gamma) = \frac{8.4}{14} = 0.6 \][[sin⁻¹(0.6)|36.86989765]]<br>Auch \(180^\circ - \gamma_1\) hat diesen Sinus. Beide Winkel sind möglich: Die Ecke \(C\) kann auf dem langen oder auf dem kurzen Kreisbogen über \(c\) liegen.',
    '(winkel_bei((0, 7), (-4.2, -sqrt(49 - 4.2**2)), (4.2, -sqrt(49 - 4.2**2))), winkel_bei((0, -7), (-4.2, -sqrt(49 - 4.2**2)), (4.2, -sqrt(49 - 4.2**2))))', dict(gamma='asin(0.6)', gamma_1='asin(0.6)', gamma_2='pi - asin(0.6)')),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Viereck im Kreis', rechner=True, lernen='p5', bild=b_kreis(), lang=True,
  auftrag=r'Die Ecken des Vierecks liegen auf einem Kreis mit Mittelpunkt \(M\). Die Diagonale \(\overline{BD}\) geht durch \(M\) und ist \(13\text{ cm}\) lang. Runde auf zwei Dezimalen.', teile=[
  t(r'Wie lang ist die Seite \(\overline{AB}\)?', r'\(\overline{AB} \approx 10.52\text{ cm}\)', r'\(A\) liegt auf dem Kreis über dem Durchmesser \(\overline{BD}\), also hat das Dreieck \(ABD\) bei \(A\) einen rechten Winkel (Thales).' + b_kreis(True) + r'\[ \overline{AB} = 13 \cdot \cos(36^\circ) \][[13×cos(36)|10.51722093]]', 'weit(polar(6.5, 180), polar(6.5, 72))', dict(str_AB='13*cosd(36)')),
  t(r'Wie lang ist die andere Diagonale \(\overline{AC}\)?', r'\(\overline{AC} \approx 10.90\text{ cm}\)', r'Im Dreieck \(ABC\) misst der Winkel bei \(B\)\[ 36^\circ + 21^\circ = 57^\circ \]Der Umkreis des Dreiecks \(ABC\) ist der gezeichnete Kreis mit dem Durchmesser \(13\text{ cm}\). Sinussatz:\[ \frac{\overline{AC}}{\sin(57^\circ)} = 13 \]\[ \overline{AC} = 13 \cdot \sin(57^\circ) \][[13×sin(57)|10.90271738]]', 'weit(polar(6.5, 72), polar(6.5, -42))', dict(str_AC='13*sind(57)')),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Was der Sinus zulässt', rechner=True, lernen='p6', auswahl=ANZAHL,
  auftrag=r'Von einem Dreieck kennt man \(\alpha\) und die Seiten \(a\) und \(c\). Der Sinussatz ergibt damit den Wert von \(\sin(\gamma)\). Wie viele Dreiecke passen?', teile=[
  t(r'\(\alpha = 35^\circ\), Sinus von \(\gamma\): \(0.9\)', 'genau zwei Dreiecke', r'[[sin⁻¹(0.9)|64.15806724]]<br>\(\gamma\) kann rund \(64.2^\circ\) oder \(180^\circ - 64.2^\circ = 115.8^\circ\) sein. Auch mit dem stumpfen Winkel bleibt etwas übrig für \(\beta\): \(35^\circ + 115.8^\circ = 150.8^\circ\).', 'anzahl(35, 0.9/sind(35), 1)', grad(alpha=35)),
  t(r'\(\alpha = 50^\circ\), Sinus von \(\gamma\): \(0.75\)', 'genau ein Dreieck', r'[[sin⁻¹(0.75)|48.59037789]]<br>\(\gamma\) kann rund \(48.6^\circ\) sein. Der stumpfe Winkel wäre \(131.4^\circ\), und \(50^\circ + 131.4^\circ = 181.4^\circ\) ist zu viel.', 'anzahl(50, 0.75/sind(50), 1)', grad(alpha=50)),
  t(r'\(\alpha = 42^\circ\), Sinus von \(\gamma\): \(1.2\)', 'kein Dreieck', r'Ein Sinus ist nie grösser als \(1\). Die Seite \(a\) ist zu kurz und erreicht den anderen Schenkel nicht.', 'anzahl(42, 1.2/sind(42), 1)', grad(alpha=42)),
  t(r'\(\alpha = 42^\circ\), Sinus von \(\gamma\): \(1\)', 'genau ein Dreieck', r'Nur \(\gamma = 90^\circ\) hat den Sinus \(1\). Die Seite \(a\) ist genau so lang wie der Abstand der Ecke \(B\) vom anderen Schenkel.', 'anzahl(42, 1/sind(42), 1)', grad(alpha=42, gamma=90)),
  t(r'\(\alpha = 112^\circ\), Sinus von \(\gamma\): \(0.95\)', 'kein Dreieck', r'[[sin⁻¹(0.95)|71.80512766]]<br>Schon der spitze Winkel ist zu gross: \(112^\circ + 71.8^\circ = 183.8^\circ\). Neben dem stumpfen Winkel \(\alpha\) müsste \(a\) die längste Seite sein, hier ist aber \(c\) länger.', 'anzahl(112, 0.95/sind(112), 1)', grad(alpha=112)),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Stütze für die Schiene', rechner=True, lernen='p6', bild=b_schiene(), lang=True,
  auftrag=r'Eine gerade Schiene beginnt bei \(A\) und steigt unter \(48^\circ\) an. Von \(B\) aus führt eine gerade Stütze der Länge \(s\) zu einer Stelle der Schiene. Die Schiene ist lang genug. Runde Längen auf eine Dezimale.', teile=[
  t('Wie lang ist die kürzeste mögliche Stütze?', r'\(66.9\text{ cm}\)', r'Am kürzesten ist die Strecke, die senkrecht auf der Schiene steht. Dann ist \(\overline{AB}\) die Hypotenuse.\[ s = 90 \cdot \sin(48^\circ) \][[90×sin(48)|66.88303429]]', '90*sind(48)', dict(s='90*sind(48)')),
  t(r'Für welche Längen \(s\) gibt es zwei verschiedene Stellen, an denen man die Stütze befestigen kann?', r'Für Längen zwischen \(66.9\text{ cm}\) und \(90\text{ cm}\), beide Grenzen ausgeschlossen', r'Der Kreis um \(B\) mit Radius \(s\) muss die Schiene zweimal treffen.<br>Bei \(s \approx 66.9\) berührt er sie nur. Bei \(s = 90\) geht er durch \(A\), dann läge eine der beiden Stützen flach am Boden. Dazwischen sind es zwei Stellen.', '(90*sind(48), 90, len(treffer(48, 90, 66.95, 200)) == 2, len(treffer(48, 90, 89.9, 200)) == 2, len(treffer(48, 90, 90.1, 200)) == 1)', dict(s=['90*sind(48)', '90'])),
  t(r'Die Stütze ist \(75\text{ cm}\) lang. Wie weit von \(A\) entfernt kann man sie an der Schiene befestigen?', r'\(94.2\text{ cm}\) oder \(26.3\text{ cm}\)', r'Der Winkel \(\varphi\) zwischen Stütze und Schiene liegt der Strecke \(\overline{AB}\) gegenüber.\[ \sin(\varphi) = \frac{90 \cdot \sin(48^\circ)}{75} \][[sin⁻¹(90×sin(48)÷75)|63.09699387]]<br>Auch der stumpfe Winkel \(180^\circ - \varphi_1\) hat diesen Sinus.\[ \varphi_1 \approx 63.10^\circ \]\[ \varphi_2 \approx 116.90^\circ \]Winkel bei \(B\): \(180^\circ - 48^\circ - \varphi\), also \(68.90^\circ\) oder \(15.10^\circ\). Dann nochmals der Sinussatz, mit ungerundeten Winkeln:\[ \frac{75 \cdot \sin(68.90^\circ)}{\sin(48^\circ)} \approx 94.2 \]\[ \frac{75 \cdot \sin(15.10^\circ)}{\sin(48^\circ)} \approx 26.3 \]' + b_schiene(75),
    '(max(treffer(48, 90, 75, 200)), min(treffer(48, 90, 75, 200)))', dict(varphi=['asin(90*sind(48)/75)', 'pi - asin(90*sind(48)/75)'], varphi_1='asin(90*sind(48)/75)', varphi_2='pi - asin(90*sind(48)/75)')),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Welcher Winkel passt?', rechner=True, lernen='p6', lang=True,
  auftrag='Gib alle Lösungen an. Runde Winkel auf eine Dezimale.', teile=[
  t(r'Im Dreieck \(ABC\) ist \(a = 8.4\text{ cm}\), \(c = 6.1\text{ cm}\) und \(\alpha = 71^\circ\). Berechne \(\gamma\).', r'\(\gamma \approx 43.4^\circ\)', r'\[ \sin(\gamma) = \frac{6.1 \cdot \sin(71^\circ)}{8.4} \][[sin⁻¹(6.1×sin(71)÷8.4)|43.36366346]]<br>Den gleichen Sinus hat der stumpfe Winkel \(136.6^\circ\). Er ist hier nicht möglich, denn mit \(71^\circ\) zusammen wären es mehr als \(180^\circ\).', '(asind(6.1*sind(71)/8.4), len(treffer(71, 6.1, 8.4)) == 1)', dict(gamma='asin(6.1*sind(71)/8.4)', **grad(alpha=71))),
  t(r'In einem Dreieck ist eine Seite \(1.3\)-mal so lang wie eine andere. Der Winkel gegenüber der kürzeren dieser beiden Seiten misst \(40^\circ\). Wie gross sind die beiden anderen Winkel?', r'\(56.7^\circ\) und \(83.3^\circ\) oder \(123.3^\circ\) und \(16.7^\circ\)', r'Nenne die kürzere Seite \(b\) und die längere \(c = 1.3b\). Dann ist \(\beta = 40^\circ\).\[ \sin(\gamma) = \frac{1.3b \cdot \sin(40^\circ)}{b} = 1.3 \cdot \sin(40^\circ) \]Die Länge \(b\) kürzt sich.<br>[[sin⁻¹(1.3×sin(40))|56.68085815]]\[ \gamma_1 \approx 56.7^\circ \]\[ \gamma_2 = 180^\circ - \gamma_1 \approx 123.3^\circ \]Beide passen, denn \(40^\circ + 123.3^\circ \lt 180^\circ\). Der dritte Winkel ergänzt auf \(180^\circ\).' + b_zweimal(),
    '(*[x for a in sorted(treffer(40, 1.3, 1, 5), reverse=True) for x in (winkel_bei((a, 0), (0, 0), polar(1.3, 40)), winkel_bei(polar(1.3, 40), (0, 0), (a, 0)))],)', dict(c='1.3*b', gamma='asin(1.3*sind(40))', gamma_1='asin(1.3*sind(40))', gamma_2='pi - asin(1.3*sind(40))', **grad(beta=40))),
  t(r'Die kürzere der beiden Seiten in b) misst \(8\text{ cm}\). Um wie viel unterscheiden sich die dritten Seiten der beiden Dreiecke, auf zwei Dezimalen?', r'\(8.79\text{ cm}\)', r'Die dritte Seite \(a\) liegt dem dritten Winkel \(\alpha\) gegenüber. Mit ungerundeten Winkeln:\[ \alpha_1 = 180^\circ - 40^\circ - \gamma_1 \approx 83.3^\circ \]\[ a_1 = \frac{8 \cdot \sin(\alpha_1)}{\sin(40^\circ)} \approx 12.361 \]\[ \alpha_2 = 180^\circ - 40^\circ - \gamma_2 \approx 16.7^\circ \]\[ a_2 = \frac{8 \cdot \sin(\alpha_2)}{\sin(40^\circ)} \approx 3.572 \]\[ a_1 - a_2 \approx 8.79 \]',
    'max(treffer(40, 10.4, 8)) - min(treffer(40, 10.4, 8))',
    dict(gamma_1='asin(1.3*sind(40))', gamma_2='pi - asin(1.3*sind(40))', alpha_1='grad(140) - asin(1.3*sind(40))', alpha_2='grad(140) - pi + asin(1.3*sind(40))', a_1='max(treffer(40, 10.4, 8))', a_2='min(treffer(40, 10.4, 8))')),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Seiten und Diagonalen', rechner=True, lernen='p7', lang=True,
  auftrag=RUND, teile=[
  t(r'Im Dreieck \(ABC\) ist \(a = 5.2\text{ cm}\), \(b = 8.9\text{ cm}\) und \(\gamma = 34^\circ\). Berechne \(c\).', r'\(c \approx 5.43\text{ cm}\)', r'\(\gamma\) liegt zwischen den beiden bekannten Seiten. Cosinussatz:\[ c^2 = 5.2^2 + 8.9^2 - 2 \cdot 5.2 \cdot 8.9 \cdot \cos(34^\circ) \][[√(5.2²+8.9²-2×5.2×8.9×cos(34))|5.432704877]]', 'weit((5.2, 0), polar(8.9, 34))', grad(gamma=34)),
  t(r'Hat das Dreieck mit den Seiten \(6\text{ cm}\), \(7\text{ cm}\) und \(9\text{ cm}\) einen stumpfen Winkel? Berechne dazu den grössten Winkel \(\varphi\).', r'Nein, \(\varphi \approx 87.3^\circ\)', r'Der grösste Winkel liegt der längsten Seite gegenüber.\[ 9^2 = 6^2 + 7^2 - 2 \cdot 6 \cdot 7 \cdot \cos(\varphi) \]\[ \cos(\varphi) = \frac{36 + 49 - 81}{84} = \frac{4}{84} \][[cos⁻¹(4÷84)|87.27059736]]<br>Der Cosinus ist positiv, also ist der Winkel spitz. Alle drei Winkel sind kleiner als \(90^\circ\).', 'hoehe_aus(lambda w: weit((6, 0), polar(7, w)) - 9, 0, 180)', dict(varphi='acos(4/84)')),
  t(r'Das Dreieck \(ABC\) hat die Ecken \(A(-1 \mid 2)\), \(B(5 \mid 1)\) und \(C(3 \mid 6)\). Wie gross ist sein grösster Winkel?', r'\(\gamma \approx 66.8^\circ\)', r'Quadrate der Seiten aus den Koordinaten:\[ a^2 = (3 - 5)^2 + (6 - 1)^2 = 29 \]\[ b^2 = (3 + 1)^2 + (6 - 2)^2 = 32 \]\[ c^2 = (5 + 1)^2 + (1 - 2)^2 = 37 \]Die längste Seite ist \(c\), ihr liegt \(\gamma\) gegenüber.\[ \cos(\gamma) = \frac{29 + 32 - 37}{2 \cdot \sqrt{29} \cdot \sqrt{32}} \][[cos⁻¹(24÷(2×√(29)×√(32)))|66.80140949]]', 'max(winkel_bei((3, 6), (-1, 2), (5, 1)), winkel_bei((-1, 2), (3, 6), (5, 1)), winkel_bei((5, 1), (-1, 2), (3, 6)))', dict(a='sqrt(29)', b='sqrt(32)', c='sqrt(37)', gamma='acos(24/2/sqrt(29*32))', A=['punkt(-1, 2)'], B=['punkt(5, 1)'], C=['punkt(3, 6)'])),
  t(r'Die Diagonalen eines Parallelogramms sind \(14\text{ cm}\) und \(10\text{ cm}\) lang und schneiden sich unter \(56^\circ\). Wie lang ist die kürzere Seite?', r'\(5.90\text{ cm}\)', r'Die Diagonalen halbieren sich. Die kürzere Seite liegt dem Winkel \(56^\circ\) gegenüber, im Dreieck mit den Seiten \(7\text{ cm}\) und \(5\text{ cm}\).\[ s^2 = 7^2 + 5^2 - 2 \cdot 7 \cdot 5 \cdot \cos(56^\circ) \][[√(7²+5²-2×7×5×cos(56))|5.903939088]]', 'min(weit(polar(7, 0), polar(5, 56)), weit(polar(7, 0), polar(5, 124)))', dict(s='weit(polar(7, 0), polar(5, 56))')),
 ]),

 dict(id='k19', kompetenz=K, stufe='kern', titel='Exakt ohne Rechner', rechner=False, lernen='p7', lang=True,
  auftrag='Rechne exakt, Wurzeln bleiben stehen.', teile=[
  t(r'Dreieck mit \(a = 13\text{ cm}\), \(b = 7\text{ cm}\) und \(\alpha = 60^\circ\): Berechne \(c\) und die Fläche \(A\).', r'\(c = 15\text{ cm}\), \(A = \frac{105\sqrt{3}}{4}\text{ cm}^2\)', r'Cosinussatz mit der unbekannten Seite \(c\):\[ 13^2 = 7^2 + c^2 - 2 \cdot 7 \cdot c \cdot \frac{1}{2} \]\[ c^2 - 7c - 120 = 0 \]\[ (c - 15)(c + 8) = 0 \]Eine Länge ist positiv, also gilt \(c = 15\).\[ A = \frac{7 \cdot 15}{2} \cdot \sin(60^\circ) = \frac{105}{2} \cdot \frac{\sqrt{3}}{2} = \frac{105\sqrt{3}}{4} \]', '(treffer(60, 7, 13)[0], inhalt((0, 0), (7, 0), polar(15, 60)))', dict(c='15', **grad(alpha=60))),
  t(r'Ein gleichschenkliges Dreieck hat Schenkel von \(6\text{ cm}\) und an der Spitze den Winkel \(45^\circ\). Berechne die Basis \(c\).', r'\(c = 6\sqrt{2 - \sqrt{2}}\text{ cm}\)', r'\[ c^2 = 6^2 + 6^2 - 2 \cdot 6 \cdot 6 \cdot \frac{\sqrt{2}}{2} \]\[ c^2 = 72 - 36\sqrt{2} = 36 \cdot \left(2 - \sqrt{2}\right) \]Die Wurzel aus \(36\) kann man ziehen, der Rest bleibt unter der Wurzel.', 'weit((6, 0), polar(6, 45))', dict(c='12*sind(22.5)')),
  t(r'Ein Dreieck hat die Seiten \(8\text{ cm}\), \(13\text{ cm}\) und \(15\text{ cm}\). Wie gross ist der Winkel \(\varphi\) gegenüber der Seite mit \(13\text{ cm}\)?', r'\(\varphi = 60^\circ\)', r'\[ 13^2 = 8^2 + 15^2 - 2 \cdot 8 \cdot 15 \cdot \cos(\varphi) \]\[ 169 = 289 - 240 \cdot \cos(\varphi) \]\[ \cos(\varphi) = \frac{120}{240} = \frac{1}{2} \]', 'hoehe_aus(lambda w: weit((8, 0), polar(15, w)) - 13, 0, 180)', grad(varphi=60)),
  t(r'Im Dreieck \(ABC\) ist \(\alpha = 45^\circ\) und \(b = 12\text{ cm}\). Der Aussenwinkel bei \(B\) misst \(120^\circ\). Berechne \(a\).', r'\(a = 4\sqrt{6}\text{ cm}\)', r'Aussenwinkel und Innenwinkel ergeben zusammen \(180^\circ\), also ist \(\beta = 60^\circ\). Sinussatz:\[ a = \frac{12 \cdot \sin(45^\circ)}{\sin(60^\circ)} = 12 \cdot \frac{\sqrt{2}}{2} \cdot \frac{2}{\sqrt{3}} \]\[ a = \frac{12\sqrt{2}}{\sqrt{3}} = \frac{12\sqrt{6}}{3} = 4\sqrt{6} \]', '12*sind(45)/sind(180 - 120)', grad(alpha=45, beta=60)),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Fläche hin und zurück', rechner=True, lernen='p8', lang=True,
  auftrag='Runde Flächen auf zwei Dezimalen und Winkel auf eine Dezimale.', teile=[
  t(r'Zwei Seiten eines Dreiecks sind \(9.5\text{ cm}\) und \(6.4\text{ cm}\) lang und schliessen \(52^\circ\) ein. Wie gross ist die Fläche?', r'\(23.96\text{ cm}^2\)', r'\[ A = \frac{9.5 \cdot 6.4}{2} \cdot \sin(52^\circ) \][[9.5×6.4÷2×sin(52)|23.95552691]]', 'inhalt((0, 0), (9.5, 0), polar(6.4, 52))', dict(A='30.4*sind(52)')),
  t(r'Zwei Seiten eines Dreiecks sind \(9\text{ cm}\) und \(7\text{ cm}\) lang. Wie gross kann die Fläche höchstens sein? Bei welchen Winkeln \(\varphi\) zwischen den beiden Seiten ist sie genau halb so gross?', r'Höchstens \(31.5\text{ cm}^2\); halb so gross bei \(\varphi_1 = 30^\circ\) oder \(\varphi_2 = 150^\circ\)', r'\[ A = \frac{9 \cdot 7}{2} \cdot \sin(\varphi) = 31.5 \cdot \sin(\varphi) \]Der Sinus ist höchstens \(1\), nämlich bei \(90^\circ\). Halb so gross ist die Fläche für\[ \sin(\varphi) = 0.5 \][[sin⁻¹(0.5)|30]]<br>Der stumpfe Winkel mit demselben Sinus passt auch: \(180^\circ - 30^\circ = 150^\circ\).', '(max(inhalt((0, 0), (9, 0), polar(7, w)) for w in range(1, 180)), hoehe_aus(lambda w: inhalt((0, 0), (9, 0), polar(7, w)) - 15.75, 0, 90), hoehe_aus(lambda w: inhalt((0, 0), (9, 0), polar(7, w)) - 15.75, 90, 180))', dict(varphi='asin(0.5)', A='31.5*sin(asin(0.5))', varphi_1='asin(0.5)', varphi_2='pi - asin(0.5)')),
 ]),

 dict(id='k21', kompetenz=K, stufe='kern', titel='Flächen als Terme', rechner=False, lernen='p8', bild=b_formen(), bedingung='x < 1.4',
  auswahl=[r'\(\frac{1}{2}s^2 \cdot \sin(x)\)', r'\(s^2 \cdot \sin(x)\)', r'\(s^2 \cdot \cos(x)\)', r'\(s^2 \cdot \sin(x) \cdot \cos(x)\)', r'\(\frac{1}{2}s^2 \cdot \tan(x)\)', r'\(s^2 \cdot \tan(x)\)'],
  auftrag=r'Welcher Term gibt den Flächeninhalt an? Alle Figuren sind durch \(s\) und \(x\) festgelegt.', teile=[
  t('Figur A', r'\(\frac{1}{2}s^2 \cdot \sin(x)\)', r'Zwei Seiten \(s\) schliessen den Winkel \(x\) ein. Die Flächenformel gibt \(\frac{s \cdot s}{2} \cdot \sin(x)\).', "FORMEN['Figur A'](s, x)"),
  t('Figur B', r'\(s^2 \cdot \sin(x)\)', r'Die Diagonale teilt den Rhombus in zwei Dreiecke wie Figur A: \(2 \cdot \frac{1}{2}s^2 \cdot \sin(x)\).<br>Oder Grundseite \(s\) mal Höhe \(s \cdot \sin(x)\).', "FORMEN['Figur B'](s, x)"),
  t('Figur C', r'\(s^2 \cdot \sin(x) \cdot \cos(x)\)', r'Hier ist \(x\) der Basiswinkel, nicht der Winkel zwischen den Schenkeln. Die Höhe ist \(s \cdot \sin(x)\), die halbe Basis \(s \cdot \cos(x)\). Halbe Basis mal Höhe ist die Fläche.', "FORMEN['Figur C'](s, x)"),
  t('Figur D', r'\(\frac{1}{2}s^2 \cdot \tan(x)\)', r'\(s\) ist die Ankathete. Die andere Kathete ist \(s \cdot \tan(x)\), und die Fläche ist das halbe Produkt der Katheten.', "FORMEN['Figur D'](s, x)"),
 ]),

 dict(id='k22', kompetenz=K, stufe='kern', titel='Welche Gleichung passt?', rechner=False, lernen='p9', bild=b_ansatz(), auswahl=list(ANSATZ),
  auftrag=r'Welche Gleichung gilt für die gesuchte Grösse \(x\)? Rechnen musst du nicht.', teile=[
  t('Dreieck 1', r'\(x = 9 \cdot \sin(35^\circ)\)', r'Rechter Winkel, also braucht es keinen der beiden Sätze. \(x\) liegt dem Winkel gegenüber, \(9\text{ cm}\) ist die Hypotenuse: Sinus.', 'ansatz(1)', dict(x='9*sind(35)')),
  t('Dreieck 2', r'\(\frac{x}{\sin(50^\circ)} = \frac{8}{\sin(58^\circ)}\)', r'Zwei Winkel und eine Seite: Sinussatz. Der Seite mit \(8\text{ cm}\) liegt der dritte Winkel gegenüber, \(180^\circ - 50^\circ - 72^\circ = 58^\circ\). Zu \(x\) gehört \(50^\circ\).', 'ansatz(2)', dict(x='8*sind(50)/sind(58)')),
  t('Dreieck 3', r'\(x^2 = 6^2 + 7^2 - 2 \cdot 6 \cdot 7 \cdot \cos(112^\circ)\)', r'Zwei Seiten und der Winkel dazwischen: Cosinussatz. Ohne das letzte Glied wäre es der Satz des Pythagoras, und der gilt nur beim rechten Winkel.', 'ansatz(3)', dict(x='sqrt(85 - 84*cosd(112))')),
  t('Dreieck 4', r'\(\cos(x) = \frac{5^2 + 7^2 - 10^2}{2 \cdot 5 \cdot 7}\)', r'Drei Seiten: Cosinussatz, nach dem Cosinus aufgelöst. Subtrahiert wird das Quadrat der Seite gegenüber von \(x\), das ist \(10\text{ cm}\).', 'ansatz(4)', dict(x='acos(-26/70)')),
 ]),

 dict(id='k23', kompetenz=K, stufe='kern', titel='Viereck mit Diagonale', rechner=True, lernen='p9', bild=b_viereck(), lang=True,
  auftrag='Rechne mit ungerundeten Zwischenwerten. ' + RUND, teile=[
  t(r'Wie lang ist die Seite \(\overline{AD}\)?', r'\(\overline{AD} \approx 8.11\text{ cm}\)', r'Im Dreieck \(ABD\) sind zwei Seiten und der Winkel dazwischen bekannt.\[ \overline{AD}^2 = 7.8^2 + 12^2 - 2 \cdot 7.8 \cdot 12 \cdot \cos(42^\circ) \][[7.8²+12²-2×7.8×12×cos(42)|65.72328867]]<br>[[√(65.72328867)|8.106990112]]', 'weit(polar(7.8, 42), (12, 0))', dict(str_AD='weit(polar(7.8, 42), (12, 0))')),
  t(r'Wie gross ist der Winkel \(\alpha\) des Vierecks bei \(A\)?', r'\(\alpha \approx 97.9^\circ\)', r'\(\alpha\) liegt der längsten Seite \(\overline{BD}\) des Dreiecks gegenüber. Mit dem Cosinussatz ist das Resultat eindeutig:\[ \cos(\alpha) = \frac{7.8^2 + \overline{AD}^2 - 12^2}{2 \cdot 7.8 \cdot \overline{AD}} \][[cos⁻¹((7.8²+65.72328867-12²)÷(2×7.8×√(65.72328867)))|97.92480495]]<br>Vorsicht mit dem Sinussatz: Er führt am Rechner zu \(82.1^\circ\). Richtig ist der stumpfe Winkel, \(180^\circ - 82.1^\circ = 97.9^\circ\).', 'winkel_bei(polar(7.8, 42), (0, 0), (12, 0))', dict(alpha='grad(winkel_bei(polar(7.8, 42), (0, 0), (12, 0)))', str_AD='weit(polar(7.8, 42), (12, 0))')),
  t(r'Wie gross ist die Fläche des Vierecks, auf eine Dezimale?', r'\(52.6\text{ cm}^2\)', r'Die Diagonale zerlegt das Viereck in zwei Dreiecke. In beiden sind zwei Seiten und der Winkel dazwischen gegeben.\[ A = \frac{7.8 \cdot 12}{2} \cdot \sin(42^\circ) + \frac{6.9 \cdot 12}{2} \cdot \sin(31^\circ) \][[7.8×12÷2×sin(42)+6.9×12÷2×sin(31)|52.63788868]]', 'inhalt(polar(7.8, 42), (0, 0), (12 - 6.9*cosd(31), -6.9*sind(31)), (12, 0))', dict(A='46.8*sind(42) + 41.4*sind(31)')),
 ]),

 dict(id='k24', kompetenz=K, stufe='kern', titel='Trapez mit Diagonale', rechner=True, lernen='p9', bild=b_trapez(), lang=True,
  auftrag=r'Die Seiten \(\overline{AB}\) und \(\overline{CD}\) sind parallel. Runde auf zwei Dezimalen.', teile=[
  t(r'Wie lang ist \(\overline{BC}\)?', r'\(\overline{BC} \approx 5.84\text{ cm}\)', r'Cosinussatz im Dreieck \(ABC\):\[ \overline{BC}^2 = 11^2 + 9^2 - 2 \cdot 11 \cdot 9 \cdot \cos(32^\circ) \][[√(11²+9²-2×11×9×cos(32))|5.838362524]]', 'weit((11, 0), polar(9, 32))', dict(str_BC='weit((11, 0), polar(9, 32))')),
  t(r'Wie lang ist \(\overline{AD}\)?', r'\(\overline{AD} \approx 5.40\text{ cm}\)', r'Der Winkel zwischen \(\overline{AC}\) und \(\overline{CD}\) ist ebenfalls \(32^\circ\), ein Wechselwinkel an Parallelen. Er liegt im Dreieck \(ACD\) der Seite \(\overline{AD}\) gegenüber. Sinussatz:\[ \frac{\overline{AD}}{\sin(32^\circ)} = \frac{9}{\sin(118^\circ)} \][[9×sin(32)÷sin(118)|5.401536192]]', '9*sind(32)/sind(62)', dict(str_AD='9*sind(32)/sind(62)')),
 ]),

 dict(id='k25', kompetenz=K, stufe='kern', titel='Viereck ohne Bild', rechner=True, lernen='p9', lang=True,
  auftrag=r'Im Viereck \(ABCD\) ist \(\overline{AB} = 7\text{ cm}\) und \(\overline{AD} = 5\text{ cm}\). Die Seiten \(\overline{BC}\) und \(\overline{CD}\) sind gleich lang. Bei \(A\) misst der Winkel \(96^\circ\), bei \(C\) misst er \(50^\circ\). Zeichne zuerst eine Skizze.', teile=[
  t(r'Wie lang ist die Seite \(\overline{BC}\), auf zwei Dezimalen?', r'\(\overline{BC} \approx 10.67\text{ cm}\)', r'Zeichne die Diagonale \(\overline{BD}\) ein. Sie lässt die beiden bekannten Winkel ganz, \(\overline{AC}\) würde beide zerschneiden.' + b_ohne() + r'Dreieck \(ABD\):\[ \overline{BD}^2 = 7^2 + 5^2 - 2 \cdot 7 \cdot 5 \cdot \cos(96^\circ) \][[√(7²+5²-2×7×5×cos(96))|9.017593494]]<br>Das Dreieck \(BCD\) ist gleichschenklig. Seine Höhe von \(C\) halbiert \(\overline{BD}\) und den Winkel \(50^\circ\).\[ \sin(25^\circ) = \frac{\overline{BD}}{2 \cdot \overline{BC}} \]\[ \overline{BC} = \frac{\overline{BD}}{2 \cdot \sin(25^\circ)} \][[√(7²+5²-2×7×5×cos(96))÷(2×sin(25))|10.668722]]',
    'weit(*OHNE[1:3])', dict(str_BD='weit(OHNE[1], OHNE[3])', str_BC='weit(*OHNE[1:3])')),
  t(r'Wie gross ist die Fläche des Vierecks, auf eine Dezimale?', r'\(61.0\text{ cm}^2\)', r'Zwei Dreiecke, bei beiden sind zwei Seiten und der Winkel dazwischen bekannt. \(\overline{BC}\) ungerundet einsetzen:\[ A_1 = \frac{7 \cdot 5}{2} \cdot \sin(96^\circ) \approx 17.40 \]\[ A_2 = \frac{\overline{BC}^2}{2} \cdot \sin(50^\circ) \approx 43.60 \]\[ A_1 + A_2 \approx 61.0 \]', 'inhalt(*OHNE)', dict(str_BC='weit(*OHNE[1:3])', A_1='17.5*sind(96)', A_2='weit(*OHNE[1:3])**2/2*sind(50)')),
 ]),

 dict(id='k26', kompetenz=K, stufe='kern', titel='Geraden durch einen Punkt', rechner=True, lernen='p4', bild=b_geraden(), lang=True,
  auftrag=r'Die Geraden \(g\colon y = 0.5x + 0.5\) und \(h\colon y = 3x - 2\) schneiden sich im Punkt \(P(1 \mid 1)\).', teile=[
  t(r'Wie gross ist der spitze Winkel zwischen \(g\) und \(h\)?', r'\(45^\circ\)', r'Die Steigung einer Geraden ist der Tangens ihres Winkels mit der \(x\)-Achse. Der Winkel zwischen den Geraden ist die Differenz.<br>[[tan⁻¹(3)|71.56505118]]<br>[[tan⁻¹(0.5)|26.56505118]]<br>[[tan⁻¹(3)-tan⁻¹(0.5)|45]]', 'winkel_bei((1, 1), (2, 4), (3, 2))'),
  t(r'Eine dritte Gerade \(k\) geht durch \(P\) und verläuft um \(20^\circ\) steiler als \(g\). Gib ihre Gleichung an, Steigung und Achsenabschnitt auf zwei Dezimalen.', r'\(y \approx 1.06x - 0.06\)', r'Winkel von \(k\) mit der \(x\)-Achse: \(\arctan(0.5) + 20^\circ \approx 46.57^\circ\). Der Tangens davon ist die Steigung:<br>[[tan(tan⁻¹(0.5)+20)|1.056179114]]<br>Achsenabschnitt mit \(P(1 \mid 1)\):\[ 1 = m \cdot 1 + q \]\[ q = 1 - m \approx 1 - 1.0562 \]\[ q \approx -0.06 \]' + b_geraden(True), "(None, abs(tan(atan(0.5) + pi/9) - 1.06) < 0.005, abs(1 - tan(atan(0.5) + pi/9) + 0.06) < 0.005)", dict(y='1.06*x - 0.06', q='1 - tan(atan(0.5) + pi/9)', m='tan(atan(0.5) + pi/9)', P=['punkt(1, 1)'])),
 ]),

 dict(id='k27', kompetenz=K, stufe='kern', titel='Linien im Dreieck', rechner=True, lernen='p9', bild=b_linien(), lang=True,
  auftrag=r'Im Dreieck \(ABC\) ist \(b = 8\text{ cm}\), \(c = 11\text{ cm}\) und \(\alpha = 70^\circ\). Runde auf zwei Dezimalen.', teile=[
  t(r'Wie lang ist die Seitenhalbierende \(s_c\) von \(C\) zur Mitte \(M\) der Seite \(c\)?', r'\(s_c \approx 8.01\text{ cm}\)', r'Im Dreieck \(AMC\) sind zwei Seiten bekannt, \(8\text{ cm}\) und \(5.5\text{ cm}\), und der Winkel dazwischen.\[ s_c^2 = 8^2 + 5.5^2 - 2 \cdot 8 \cdot 5.5 \cdot \cos(70^\circ) \][[√(8²+5.5²-2×8×5.5×cos(70))|8.009508561]]', 'weit((5.5, 0), polar(8, 70))', dict(s_c='weit((5.5, 0), polar(8, 70))')),
  t(r'Wie lang ist die Winkelhalbierende \(w_\alpha\) von \(A\) bis zur Seite \(a\)?', r'\(w_\alpha \approx 7.59\text{ cm}\)', r'Sie zerlegt das Dreieck in zwei Dreiecke, beide mit dem Winkel \(35^\circ\) bei \(A\). Die beiden Flächen ergeben zusammen die ganze:\[ \frac{8 \cdot w_\alpha}{2} \cdot \sin(35^\circ) + \frac{11 \cdot w_\alpha}{2} \cdot \sin(35^\circ) = \frac{8 \cdot 11}{2} \cdot \sin(70^\circ) \]\[ w_\alpha = \frac{8 \cdot 11 \cdot \sin(70^\circ)}{(8 + 11) \cdot \sin(35^\circ)} \][[8×11×sin(70)÷(19×sin(35))|7.587934726]]<br>Auch mit Cosinussatz und Sinussatz kommst du zum Ziel: zuerst \(a\), dann \(\beta\), dann das Teildreieck mit \(\beta\) und \(35^\circ\).',
    'hoehe_aus(lambda r: (r*cosd(35) - 11)*8*sind(70) - (8*cosd(70) - 11)*r*sind(35), 0, 11)', dict(w_alpha='2*88*cosd(35)/19')),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Zwei Seiten und eine Höhe', rechner=True, lernen='p6', lang=True,
  auftrag=r'In einem Dreieck \(ABC\) ist \(a = 7.5\text{ cm}\), \(b = 9\text{ cm}\) und die Höhe \(h_c = 6\text{ cm}\). ' + RUND, teile=[
  t(r'Zeichne beide möglichen Dreiecke und berechne je die Seite \(c\).', r'\(c_1 \approx 11.21\text{ cm}\), \(c_2 \approx 2.21\text{ cm}\)', r'Die Höhe liefert zwei rechtwinklige Dreiecke mit den Hypotenusen \(9\) und \(7.5\). Die Abschnitte auf der Geraden \(AB\):\[ \sqrt{9^2 - 6^2} = \sqrt{45} \]\[ \sqrt{7.5^2 - 6^2} = 4.5 \]Der Fusspunkt der Höhe kann auf der Seite \(c\) liegen oder ausserhalb. Ausserhalb liegt er auf der Seite von \(B\), denn \(a\) ist kürzer als \(b\).' + b_hoehe() + r'Innen werden die Abschnitte addiert, aussen subtrahiert.\[ c_1 = \sqrt{45} + 4.5 \approx 11.21 \]\[ c_2 = \sqrt{45} - 4.5 \approx 2.21 \]',
    '(hoehe_aus(lambda c: weit((c, 0), polar(9, asind(6/9))) - 7.5, 6.8, 20), hoehe_aus(lambda c: weit((c, 0), polar(9, asind(6/9))) - 7.5, 0, 6))', dict(c_1='sqrt(45) + 4.5', c_2='sqrt(45) - 4.5')),
  t(r'Wie gross ist \(\beta\) in den beiden Dreiecken?', r'\(\beta_1 \approx 53.1^\circ\), \(\beta_2 \approx 126.9^\circ\)', r'Liegt der Fusspunkt auf \(c\), dann ist \(h_c\) die Gegenkathete von \(\beta\):\[ \sin(\beta) = \frac{6}{7.5} \][[sin⁻¹(6÷7.5)|53.13010235]]<br>Liegt er ausserhalb, dann ist dieser Winkel der Aussenwinkel bei \(B\):\[ \beta_2 = 180^\circ - \beta_1 \approx 126.9^\circ \]',
    '(winkel_bei((sqrt(45) + 4.5, 0), (0, 0), (sqrt(45), 6)), winkel_bei((sqrt(45) - 4.5, 0), (0, 0), (sqrt(45), 6)))', dict(beta='asin(0.8)', beta_1='asin(0.8)', beta_2='pi - asin(0.8)')),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Nur die Form bekannt', rechner=True, lernen='p5', lang=True,
  auftrag=r'Die Winkel eines Dreiecks verhalten sich wie \(2 : 3 : 4\). Runde auf zwei Dezimalen.', teile=[
  t(r'Die längste Seite ist \(5\text{ cm}\) länger als die kürzeste. Wie lang ist die längste Seite?', r'\(14.40\text{ cm}\)', r'Neun gleiche Teile ergeben \(180^\circ\), ein Teil ist \(20^\circ\). Die Winkel sind \(40^\circ\), \(60^\circ\) und \(80^\circ\).<br>Nach dem Sinussatz ist jede Seite \(k\)-mal so gross wie der Sinus ihres Gegenwinkels, mit demselben \(k\).\[ k \cdot \sin(80^\circ) - k \cdot \sin(40^\circ) = 5 \][[5÷(sin(80)-sin(40))|14.619022]]<br>Die längste Seite liegt dem grössten Winkel gegenüber.\[ k \cdot \sin(80^\circ) \approx 14.40 \][[5×sin(80)÷(sin(80)-sin(40))|14.39692621]]',
    'hoehe_aus(lambda s: s - s*sind(40)/sind(80) - 5, 0, 99)', dict(k='5/(sind(80) - sind(40))')),
  t(r'Ein anderes Dreieck mit diesen Winkeln hat die Fläche \(50\text{ cm}^2\). Wie lang ist hier die längste Seite?', r'\(13.30\text{ cm}\)', r'Die beiden kürzeren Seiten sind \(k \cdot \sin(40^\circ)\) und \(k \cdot \sin(60^\circ)\). Zwischen ihnen liegt der Winkel \(80^\circ\).\[ \frac{k^2 \cdot \sin(40^\circ) \cdot \sin(60^\circ)}{2} \cdot \sin(80^\circ) = 50 \]\[ k = \sqrt{\frac{100}{\sin(40^\circ) \cdot \sin(60^\circ) \cdot \sin(80^\circ)}} \][[√(100÷(sin(40)×sin(60)×sin(80)))|13.50595214]]<br>Die längste Seite ist \(k \cdot \sin(80^\circ)\):<br>[[sin(80)×√(100÷(sin(40)×sin(60)×sin(80)))|13.30076638]]',
    'hoehe_aus(lambda s: s*s*sind(40)*sind(60)/sind(80)/2 - 50, 0, 40)', dict(k='sqrt(100/(sind(40)*sind(60)*sind(80)))')),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Mast von zwei Seiten', rechner=True, lernen='p4', bild=b_mast(), lang=True,
  auftrag=r'Ein Mast steht vertikal auf einer horizontalen Ebene. Der Punkt \(P\) liegt südlich, der Punkt \(Q\) östlich vom Mastfuss \(F\). Die Mastspitze \(S\) sieht man von \(P\) aus unter dem Höhenwinkel \(32^\circ\), von \(Q\) aus unter \(25^\circ\). \(P\) und \(Q\) sind \(150\text{ m}\) voneinander entfernt.', teile=[
  t('Wie hoch ist der Mast, auf eine Dezimale?', r'\(h \approx 56.1\text{ m}\)', r'In den vertikalen Dreiecken \(PFS\) und \(QFS\) ist die Höhe \(h\) die Gegenkathete:\[ \overline{PF} = \frac{h}{\tan(32^\circ)} \]\[ \overline{QF} = \frac{h}{\tan(25^\circ)} \]Süden und Osten bilden einen rechten Winkel, also gilt am Boden Pythagoras:\[ \frac{h^2}{\tan^2(32^\circ)} + \frac{h^2}{\tan^2(25^\circ)} = 150^2 \]\(h^2\) ausklammern und auflösen:\[ h = \frac{150}{\sqrt{\frac{1}{\tan^2(32^\circ)} + \frac{1}{\tan^2(25^\circ)}}} \][[150÷√(1÷tan(32)²+1÷tan(25)²)|56.05770815]]',
    'hoehe_aus(lambda h: weit((h/tand(32), 0), (0, h/tand(25))) - 150, 0, 400)', dict(str_PF='150/sqrt(1/tand(32)**2 + 1/tand(25)**2)/tand(32)', str_QF='150/sqrt(1/tand(32)**2 + 1/tand(25)**2)/tand(25)')),
  t(r'Unter welchem Winkel \(\varphi\) sieht man die Strecke \(\overline{PQ}\) von der Mastspitze aus, auf eine Dezimale?', r'\(\varphi \approx 77.1^\circ\)', r'Gesucht ist der Winkel bei \(S\) im Dreieck \(PQS\). Seine Schenkel, mit ungerundetem \(h\):\[ \overline{PS} = \frac{h}{\sin(32^\circ)} \approx 105.785 \]\[ \overline{QS} = \frac{h}{\sin(25^\circ)} \approx 132.644 \]Cosinussatz:\[ \cos(\varphi) = \frac{\overline{PS}^2 + \overline{QS}^2 - 150^2}{2 \cdot \overline{PS} \cdot \overline{QS}} \][[cos⁻¹((105.785²+132.644²-150²)÷(2×105.785×132.644))|77.05869424]]',
    'acosd(150**2/(1/tand(32)**2 + 1/tand(25)**2)*1/(150**2/(1/tand(32)**2 + 1/tand(25)**2)/(sind(32)*sind(25))))', dict(h='150/sqrt(1/tand(32)**2 + 1/tand(25)**2)', str_PS='150/sqrt(1/tand(32)**2 + 1/tand(25)**2)/sind(32)', str_QS='150/sqrt(1/tand(32)**2 + 1/tand(25)**2)/sind(25)', varphi='acos(sind(32)*sind(25))')),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Zwei Rasensprenger', rechner=True, lernen='p9', bild=b_sprenger(), lang=True,
  auftrag=r'Zwei Rasensprenger stehen \(10\text{ m}\) voneinander entfernt. Der eine erreicht alles bis \(5\text{ m}\), der andere alles bis \(8\text{ m}\) Abstand. Die beiden Kreise schneiden sich in \(S\) und \(T\).', teile=[
  t(r'Unter welchem Winkel sieht man die Strecke \(\overline{ST}\) vom kleinen und vom grossen Kreismittelpunkt aus, auf eine Dezimale?', r'\(\varphi_1 \approx 104.8^\circ\) vom kleinen, \(\varphi_2 \approx 59.4^\circ\) vom grossen aus', r'Die beiden Sprenger und \(S\) bilden ein Dreieck mit den Seiten \(5\), \(8\) und \(10\). Die Verbindung der Mittelpunkte halbiert beide gesuchten Winkel.' + b_sprenger(True) + r'\[ \cos\left(\frac{\varphi_1}{2}\right) = \frac{5^2 + 10^2 - 8^2}{2 \cdot 5 \cdot 10} = 0.61 \][[2×cos⁻¹(0.61)|104.8209941]]\[ \cos\left(\frac{\varphi_2}{2}\right) = \frac{8^2 + 10^2 - 5^2}{2 \cdot 8 \cdot 10} = 0.86875 \][[2×cos⁻¹(0.86875)|59.37259046]]',
    '(winkel_bei((0, 0), (3.05, sqrt(25 - 3.05**2)), (3.05, -sqrt(25 - 3.05**2))), winkel_bei((10, 0), (3.05, sqrt(25 - 3.05**2)), (3.05, -sqrt(25 - 3.05**2))))', dict(varphi_1='2*acos(0.61)', varphi_2='2*acos(0.86875)')),
  t('Wie gross ist die Fläche, die beide bewässern, auf eine Dezimale?', r'\(16.4\text{ m}^2\)', r'Die Sehne \(\overline{ST}\) zerlegt die Fläche in zwei Kreissegmente. Jedes ist ein Sektor minus ein Dreieck. Mit ungerundeten Winkeln:\[ A_1 = 5^2 \cdot \pi \cdot \frac{\varphi_1}{360^\circ} - \frac{5^2}{2} \cdot \sin(\varphi_1) \approx 10.78 \]\[ A_2 = 8^2 \cdot \pi \cdot \frac{\varphi_2}{360^\circ} - \frac{8^2}{2} \cdot \sin(\varphi_2) \approx 5.62 \]\[ A_1 + A_2 \approx 16.4 \]', 'streifen(lambda y: sqrt(max(0, 25 - y*y)) - 10 + sqrt(64 - y*y), sqrt(25 - 3.05**2))', dict(varphi_1='2*acos(0.61)', varphi_2='2*acos(0.86875)', A_1='25*acos(0.61) - 12.5*sin(2*acos(0.61))', A_2='64*acos(0.86875) - 32*sin(2*acos(0.86875))')),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Ein neuer exakter Wert', rechner=False, lernen='p3', lang=True,
  auftrag=r'Im Dreieck \(ABC\) ist \(\alpha = 45^\circ\), \(\beta = 60^\circ\) und \(a = 2\text{ cm}\).', teile=[
  t(r'Berechne \(b\) und \(c\) exakt.', r'\(b = \sqrt{6}\text{ cm}\), \(c = 1 + \sqrt{3}\text{ cm}\)', r'Die Höhe von \(C\) auf \(c\) zerlegt das Dreieck in ein halbes gleichseitiges Dreieck rechts und ein halbes Quadrat links.\[ h_c = 2 \cdot \sin(60^\circ) = \sqrt{3} \]Rechter Abschnitt von \(c\): \(2 \cdot \cos(60^\circ) = 1\)<br>Linker Abschnitt, wegen \(45^\circ\) so lang wie die Höhe: \(\sqrt{3}\)\[ c = 1 + \sqrt{3} \]\[ b = \sqrt{3} \cdot \sqrt{2} = \sqrt{6} \]', '(2*sind(60)/sind(45), 2*cosd(60) + 2*sind(60)/tand(45))', dict(h_c='2*sind(60)', **grad(alpha=45, beta=60)) | dict(a='2')),
  t(r'Bestimme damit \(\sin(75^\circ)\) exakt.', r'\(\frac{\sqrt{6} + \sqrt{2}}{4}\)', r'Der dritte Winkel ist \(\gamma = 75^\circ\). Er liegt \(c\) gegenüber. Sinussatz mit dem Paar \(a\), \(\alpha\):\[ \sin(75^\circ) = \frac{c \cdot \sin(45^\circ)}{a} \]\[ \sin(75^\circ) = \frac{1 + \sqrt{3}}{2} \cdot \frac{\sqrt{2}}{2} = \frac{\sqrt{2} + \sqrt{6}}{4} \]', 'sind(75)', dict(a='2', c='1 + sqrt(3)', **grad(gamma=75))),
 ]),

 dict(id='z2', kompetenz=K, stufe='zusatz', titel='Fläche ohne Winkel', rechner=False, lernen='p8', lang=True,
  auftrag=r'\(r\) ist der Umkreisradius eines Dreiecks mit den Seiten \(a\), \(b\), \(c\) und der Fläche \(A\).', teile=[
  t(r'Drücke \(A\) nur durch \(a\), \(b\), \(c\) und \(r\) aus.', r'\(A = \frac{a \cdot b \cdot c}{4r}\)', r'Flächenformel mit dem Winkel \(\gamma\) zwischen \(a\) und \(b\):\[ A = \frac{a \cdot b}{2} \cdot \sin(\gamma) \]Aus dem Sinussatz \(\frac{c}{\sin(\gamma)} = 2r\) folgt \(\sin(\gamma) = \frac{c}{2r}\). Einsetzen:\[ A = \frac{a \cdot b}{2} \cdot \frac{c}{2r} \]', 'a*b*sin(w)/2', dict(gamma='w', c='2*r*sin(w)', A='a*b*sin(w)/2'), bedingung='w < 3'),
  t(r'Ein Dreieck hat die Seiten \(5\text{ cm}\), \(7\text{ cm}\) und \(8\text{ cm}\). Berechne \(r\) exakt.', r'\(r = \frac{7\sqrt{3}}{3}\text{ cm}\)', r'Der Winkel \(\varphi\) gegenüber der Seite mit \(7\text{ cm}\):\[ \cos(\varphi) = \frac{5^2 + 8^2 - 7^2}{2 \cdot 5 \cdot 8} = \frac{40}{80} = \frac{1}{2} \]Also ist \(\varphi = 60^\circ\). Sinussatz:\[ 2r = \frac{7}{\sin(60^\circ)} = \frac{14}{\sqrt{3}} \]\[ r = \frac{7}{\sqrt{3}} = \frac{7\sqrt{3}}{3} \]', '5*7*8/(4*inhalt((0, 0), (8, 0), polar(5, 60)))', dict(r='7/sqrt(3)', **grad(varphi=60))),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Solarmodule auf dem Flachdach', rechner=True, lernen='p4', bild=b_module(), lang=True,
  auftrag=r'Solarmodule sind \(1.7\text{ m}\) lang, um \(20^\circ\) geneigt und schauen genau nach Süden. Am kürzesten Tag steht die Sonne am Mittag \(19^\circ\) über dem Horizont. Auch am Mittag dieses Tages soll die vordere Reihe die hintere nicht beschatten. Runde auf zwei Dezimalen.', teile=[
  t('Wie hoch über dem Dach liegt die Oberkante eines Moduls?', r'\(0.58\text{ m}\)', r'Das Modul ist die Hypotenuse, die Höhe liegt dem Winkel \(20^\circ\) gegenüber.\[ h = 1.7 \cdot \sin(20^\circ) \][[1.7×sin(20)|0.5814342437]]', '1.7*sind(20)', dict(h='1.7*sind(20)')),
  t('Wie gross muss der Abstand zwischen der Oberkante der vorderen und der Unterkante der hinteren Reihe mindestens sein, horizontal gemessen?', r'\(1.69\text{ m}\)', r'Der Schatten ist die Ankathete zum Winkel \(19^\circ\), die Höhe \(h\) die Gegenkathete.\[ \frac{h}{\tan(19^\circ)} \approx 1.69 \][[1.7×sin(20)÷tan(19)|1.688607655]]<br>Aufgerundet auf Zentimeter ist \(1.69\text{ m}\) gerade genug.', '1.7*sind(20)/tand(19)', dict(h='1.7*sind(20)')),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Kamera an der Halle', rechner=True, lernen='p2', bild=b_kamera(), lang=True,
  auftrag=r'Eine Kamera hängt \(4.2\text{ m}\) über dem Boden an einer Wand. Sie soll den Boden von \(2\text{ m}\) bis \(12\text{ m}\) Abstand zur Wand erfassen. Runde auf ganze Grad.', teile=[
  t(r'Welchen Öffnungswinkel \(x\) muss ihr Objektiv haben?', r'\(45^\circ\)', r'Miss beide Sichtlinien von der Wand aus. Für beide ist \(4.2\text{ m}\) die Ankathete.\[ \arctan\left(\frac{12}{4.2}\right) - \arctan\left(\frac{2}{4.2}\right) \][[tan⁻¹(12÷4.2)-tan⁻¹(2÷4.2)|45.24660872]]', 'winkel_bei((0, 4.2), (2, 0), (12, 0))'),
  t('Die Kamera zielt genau in die Mitte des Öffnungswinkels. Unter welchem Winkel zur Wand ist sie ausgerichtet?', r'\(48^\circ\)', r'Der halbe Öffnungswinkel kommt zum kleineren Winkel dazu. Das ist der Mittelwert der beiden Winkel.<br>[[(tan⁻¹(12÷4.2)+tan⁻¹(2÷4.2))÷2|48.08664942]]<br>Die Kamera zielt also nicht auf den Punkt in \(7\text{ m}\) Abstand, dorthin wären es \(59^\circ\).', '(atand(12/4.2) + atand(2/4.2))/2'),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Kontrollflug einer Drohne', rechner=True, lernen='p7', bild=b_drohne(), lang=True,
  auftrag=r'Eine Drohne fliegt horizontal \(420\text{ m}\) geradeaus von \(A\) nach \(B\), dreht dort um \(65^\circ\) nach rechts und fliegt \(310\text{ m}\) weiter bis \(C\).', teile=[
  t(r'Wie weit ist sie jetzt von \(A\) entfernt, auf ganze Meter?', r'\(619\text{ m}\)', r'Die Drehung ist der Aussenwinkel bei \(B\). Der Winkel im Dreieck ist \(180^\circ - 65^\circ = 115^\circ\). Cosinussatz:\[ \overline{AC}^2 = 420^2 + 310^2 - 2 \cdot 420 \cdot 310 \cdot \cos(115^\circ) \][[√(420²+310²-2×420×310×cos(115))|618.5060997]]', 'weit((0, 0), polar(310, -65, (420, 0)))', dict(str_AC='weit((0, 0), polar(310, -65, (420, 0)))')),
  t(r'Um welchen Winkel muss sie bei \(C\) nach rechts drehen, damit sie direkt nach \(A\) zurückfliegt? Runde auf ganze Grad.', r'\(142^\circ\)', r'Winkel \(\gamma\) bei \(C\) mit dem Sinussatz, \(\overline{AC}\) ungerundet:\[ \sin(\gamma) = \frac{420 \cdot \sin(115^\circ)}{\overline{AC}} \][[sin⁻¹(420×sin(115)÷√(420²+310²-2×420×310×cos(115)))|37.9834138]]<br>\(\gamma\) ist spitz, weil bei \(B\) schon ein stumpfer Winkel liegt. Gedreht wird um den Aussenwinkel:\[ 180^\circ - \gamma \approx 142^\circ \]', '180 - winkel_bei(polar(310, -65, (420, 0)), (420, 0), (0, 0))', dict(gamma='grad(winkel_bei(polar(310, -65, (420, 0)), (420, 0), (0, 0)))', str_AC='weit((0, 0), polar(310, -65, (420, 0)))')),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Zwei Bojen in einer Linie', rechner=True, lernen='p5', bild=b_bojen(), lang=True,
  auftrag=r'Von \(A\) aus liegen die Bojen \(P\) und \(Q\) genau hintereinander. Alle Winkel sind vom geraden Ufer aus gemessen. Runde auf eine Dezimale.', teile=[
  t(r'Wie weit ist \(P\) von \(A\) entfernt?', r'\(\overline{AP} \approx 48.1\text{ m}\)', r'Im Dreieck \(ABP\) misst der Winkel bei \(P\)\[ 180^\circ - 64^\circ - 48^\circ = 68^\circ \]Die Strecke \(\overline{AP}\) liegt dem Winkel bei \(B\) gegenüber.\[ \overline{AP} = \frac{60 \cdot \sin(48^\circ)}{\sin(68^\circ)} \][[60×sin(48)÷sin(68)|48.09045079]]', 'hoehe_aus(lambda r: winkel_bei((60, 0), (0, 0), polar(r, 64)) - 48, 1, 500)', dict(str_AP='60*sind(48)/sind(68)')),
  t('Wie weit liegen die beiden Bojen auseinander?', r'\(\overline{PQ} \approx 40.2\text{ m}\)', r'Im Dreieck \(ABQ\) misst der Winkel bei \(Q\) nur \(180^\circ - 64^\circ - 75^\circ = 41^\circ\).\[ \overline{AQ} = \frac{60 \cdot \sin(75^\circ)}{\sin(41^\circ)} \][[60×sin(75)÷sin(41)|88.33892533]]<br>\(P\) liegt auf der Strecke \(\overline{AQ}\). Mit ungerundeten Werten:\[ \overline{PQ} = \overline{AQ} - \overline{AP} \approx 40.2 \]', 'hoehe_aus(lambda r: winkel_bei((60, 0), (0, 0), polar(r, 64)) - 75, 1, 900) - hoehe_aus(lambda r: winkel_bei((60, 0), (0, 0), polar(r, 64)) - 48, 1, 500)', dict(str_AP='60*sind(48)/sind(68)', str_AQ='60*sind(75)/sind(41)', str_PQ='60*sind(75)/sind(41) - 60*sind(48)/sind(68)')),
 ]),

 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Offene Dachluke', rechner=True, lernen='p7', bild=b_luke(), lang=True,
  auftrag=r'Die Luke eines Gewächshauses ist bei \(A\) drehbar befestigt. Eine ausziehbare Stange verbindet den Punkt \(B\) am Rahmen mit dem Punkt \(C\) an der Luke und hält sie offen. Es ist \(\overline{AB} = 60\text{ cm}\) und \(\overline{AC} = 84\text{ cm}\). Zwischen Rahmen und Luke liegt der Winkel \(\alpha\).', teile=[
  t(r'Wie lang muss die Stange beim Winkel \(\alpha = 30^\circ\) sein, auf eine Dezimale?', r'\(43.9\text{ cm}\)', r'Zwei Seiten und der Winkel dazwischen: Cosinussatz.\[ \overline{BC}^2 = 60^2 + 84^2 - 2 \cdot 60 \cdot 84 \cdot \cos(30^\circ) \][[√(60²+84²-2×60×84×cos(30))|43.8915018]]', 'weit((60, 0), polar(84, 30))', dict(str_AB='60', str_AC='84', str_BC='weit((60, 0), polar(84, 30))', **grad(alpha=30))),
  t(r'Ausgezogen ist die Stange höchstens \(60\text{ cm}\) lang. Wie weit kann man die Luke öffnen, auf eine Dezimale?', r'\(\alpha \approx 45.6^\circ\)', r'Jetzt sind alle drei Seiten bekannt.\[ \cos(\alpha) = \frac{60^2 + 84^2 - 60^2}{2 \cdot 60 \cdot 84} = 0.7 \][[cos⁻¹(0.7)|45.572996]]', 'hoehe_aus(lambda w: weit((60, 0), polar(84, w)) - 60, 1, 179)', dict(alpha='acos(0.7)', str_AB='60', str_AC='84')),
 ]),

 dict(id='a6', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Gaube auf dem Dach', rechner=True, lernen='p9', bild=b_gaube(), lang=True,
  auftrag=r'Ein Dach ist um \(42^\circ\) geneigt. Darauf sitzt eine Gaube: Ihre Vorderwand \(\overline{AB}\) ist vertikal und \(1.6\text{ m}\) hoch. Ihr eigenes Dach \(\overline{BC}\) steigt nur um \(12^\circ\) und trifft bei \(C\) auf das grosse Dach. Das Bild zeigt die Seitenansicht. Runde auf zwei Dezimalen.', teile=[
  t(r'Wie gross sind die Winkel \(\alpha\), \(\beta\) und \(\gamma\) im Dreieck \(ABC\)?', r'\(\alpha = 48^\circ\), \(\beta = 102^\circ\), \(\gamma = 30^\circ\)', r'Miss von der Vertikalen \(\overline{AB}\) aus. Zwischen der Vertikalen und dem grossen Dach liegen\[ \alpha = 90^\circ - 42^\circ = 48^\circ \]Bei \(B\) kommen zum rechten Winkel zwischen Vertikaler und Horizontaler noch \(12^\circ\) dazu:\[ \beta = 90^\circ + 12^\circ = 102^\circ \]Der Rest auf \(180^\circ\):\[ \gamma = 180^\circ - 48^\circ - 102^\circ = 30^\circ \]', '(winkel_bei(*[GAUBE[i] for i in (0, 1, 2)]), winkel_bei(*[GAUBE[i] for i in (1, 0, 2)]), winkel_bei(*[GAUBE[i] for i in (2, 0, 1)]))', grad(alpha=48, beta=102, gamma=30)),
  t(r'Wie lang ist das Dach \(\overline{BC}\) der Gaube?', r'\(\overline{BC} \approx 2.38\text{ m}\)', r'Sinussatz. \(\overline{BC}\) liegt dem Winkel bei \(A\) gegenüber, die Vorderwand dem Winkel bei \(C\).\[ \overline{BC} = \frac{1.6 \cdot \sin(48^\circ)}{\sin(30^\circ)} \][[1.6×sin(48)÷sin(30)|2.378063442]]', 'weit(GAUBE[1], GAUBE[2])', dict(str_BC='weit(GAUBE[1], GAUBE[2])')),
  t('Die beiden dreieckigen Seitenwände der Gaube werden mit Kupfer verkleidet. Wie viele Quadratmeter sind das zusammen?', r'\(3.72\text{ m}^2\)', r'Zwei gleiche Dreiecke, darum fällt der Faktor \(\frac{1}{2}\) weg. Der Winkel zwischen \(\overline{AB}\) und \(\overline{BC}\) misst \(102^\circ\). Mit ungerundetem \(\overline{BC}\):\[ 2 \cdot \frac{1.6 \cdot \overline{BC}}{2} \cdot \sin(102^\circ) \approx 3.72 \][[1.6×1.6×sin(48)÷sin(30)×sin(102)|3.72175528]]', '2*inhalt(*GAUBE)', dict(str_BC='weit(GAUBE[1], GAUBE[2])')),
 ]),
]

# Mit dem Rechner genügen auf Papier Skizze, Ansatz und Resultat: weniger Platz auf dem Aufgabenblatt, als der Lösungsweg lang ist
for _a in AUFGABEN:
    if 'auswahl' not in _a:
        for _t in _a['teile']:
            if _t['resultat'] not in ('Richtig', 'Falsch'):
                _t['platz'] = min(26, 10 + 3 * _t['loesung'].count(r'\['))

HILFEN = dict(polar=polar, weit=weit, winkel_bei=winkel_bei, inhalt=inhalt, treffer=treffer, anzahl=anzahl, hoehe_aus=hoehe_aus, ansatz=ansatz, ANZAHL=ANZAHL, FORMEN=FORMEN, streifen=streifen, OHNE=OHNE, GAUBE=GAUBE)
SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
