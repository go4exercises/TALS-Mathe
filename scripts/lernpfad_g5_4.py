r"""Lernpfad 5.4 Einheitskreis (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 5.4 wiederholen.
Abgrenzung: Grad und Radiant umrechnen gehört zu 5.1, Berechnungen am Dreieck zu 5.3, Gleichungen mit allen Lösungen zu 5.5 (hier nur der Winkel zu
einem Wert, wenn der Quadrant bekannt ist, und das Zeichnen am Kreis), Graphen von Sinus und Cosinus zum Schwerpunktfach 3.5.
"""
import math
import re
from math import acos, asin, atan, atan2, cos, degrees, pi, radians, sin, sqrt, tan

from lernpfad_bild import BLAU, GITTER, GRAU, GRUEN, ORANGE, SCHWARZ, bogen, figur, kreis, name, schrift, strecke, vieleck

SEITE = dict(datei='lernpfade/einheitskreis.html', nr='5.4', titel='Einheitskreis', matrix='g5', nav='g5-4',
             lead='35 Aufgaben mit 113 Teilaufgaben, vom Punkt auf dem Kreis über exakte Werte und Symmetrien bis zu Termen mit Sinus, Cosinus und Tangens. '
                  'Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Sinus, Cosinus und Tangens im rechtwinkligen Dreieck und das Bogenmass, zum Beispiel \(60^\circ = \frac{\pi}{3}\).',
             vorlink=[('Themenseite 5.3 Trigonometrische Berechnungen', 'grundlagen/g5-3-trigonometrische-berechnungen.html'), ('Themenseite 5.1 Grundlagen', 'grundlagen/g5-1-grundlagen.html')],
             kurz=['Definition und Umkehrung', 'Funktionswerte', 'Beziehungen'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Zeichne zuerst den Kreis mit dem Winkel, dann rechne.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[40, 60, 70], vertiefung=[14, 10, 20], zusatz=[0, 12, 8], anwendung=55)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '5.4-1'): 22, ('kern', '5.4-2'): 28, ('kern', '5.4-3'): 32,
          ('vertiefung', '5.4-1'): 5, ('vertiefung', '5.4-2'): 2, ('vertiefung', '5.4-3'): 6,
          ('zusatz', '5.4-2'): 2, ('zusatz', '5.4-3'): 2, ('anwendung', ''): 14}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/einheitskreis.html#thema={n}') for n in range(1, 9)}


def t(text, resultat, loesung, pruefung, **mehr):
    """Teilaufgabe. Der Winkel heisst im Formelsatz φ, in pruefung x (Bogenmass); darum ist varphi ohne andere Angabe gleich x."""
    if 'varphi' in text + resultat + loesung and re.search(r'\bx\b', pruefung):
        mehr['werte'] = {'varphi': 'x', **mehr.get('werte', {})}
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Hilfen für den Selbsttest: Sie rechnen mit den Angaben aus dem Auftrag ─────────────────────────────────────────────────────
KREISPUNKTE = dict(A=25, B=degrees(2.3), C=155, D=230, E=310, F=265)


def punkt_zu(bedingung):
    """Der einzige Punkt im Bild, dessen Winkel (in Grad) die Bedingung erfüllt."""
    passt = [n for n, w in KREISPUNKTE.items() if bedingung(w)]
    assert len(passt) == 1, passt
    return 'Punkt ' + passt[0]


def quadranten(bedingung):
    """In welchen Quadranten gilt die Bedingung (für alle Winkel darin)? bedingung(s, c) mit Sinus und Cosinus."""
    ja = [n for i, n in enumerate(('I', 'II', 'III', 'IV')) if all(bedingung(sin(radians(w)), cos(radians(w))) for w in range(90 * i + 1, 90 * i + 90))]
    nein = [n for i, n in enumerate(('I', 'II', 'III', 'IV')) if not any(bedingung(sin(radians(w)), cos(radians(w))) for w in range(90 * i + 1, 90 * i + 90))]
    assert len(ja) + len(nein) == 4
    return ' und '.join(ja)


def vorzeichen(f, x):
    if f is tan and abs(cos(x)) < 1e-9:
        return 'nicht definiert'
    return 'null' if abs(f(x)) < 1e-9 else 'positiv' if f(x) > 0 else 'negativ'


def strahl(a, b):
    """Sinus, Cosinus und Tangens des Winkels, dessen Strahl durch (a | b) geht."""
    r = math.hypot(a, b)
    return b / r, a / r, b / a


def winkel(bedingung):
    """Alle ganzen Grad von 0 bis 359, für die die Bedingung gilt."""
    aus = []
    for w in range(360):
        try:
            if bedingung(w):
                aus.append(w)
        except (ZeroDivisionError, ValueError):
            pass
    return tuple(aus)


nah = lambda a, b: abs(a - b) < 1e-9
HILFEN = dict(punkt_zu=punkt_zu, quadranten=quadranten, vorzeichen=vorzeichen, strahl=strahl, winkel=winkel, nah=nah, atan2=atan2, hypot=math.hypot)


# ── Bilder: alle aus gerechneten Koordinaten, m = Pixel je Einheit ────────────────────────────────────────────────────────────
class Kreisbild:
    """Einheitskreis mit Achsen. rechts, oben, unten, links: Platz neben dem Kreis in Pixeln."""
    def __init__(self, m=84, links=30, rechts=38, oben=36, unten=26):
        self.m, self.u = m, (links + m, oben + m)
        self.breit, self.hoch = links + 2 * m + rechts, oben + 2 * m + unten
        self.l, self.r, self.o, self.n = links, rechts, oben, unten

    def p(self, x, y):
        return self.u[0] + self.m * x, self.u[1] - self.m * y

    def k(self, grad, laenge=1.0):
        return self.p(laenge * cos(radians(grad)), laenge * sin(radians(grad)))

    def grund(self, eins=True):
        x0, y0 = self.u
        m = self.m
        t_ = [strecke(x0 - m - self.l + 8, y0, x0 + m + self.r - 12, y0, SCHWARZ, 1.2, pfeil=True), strecke(x0, y0 + m + self.n - 6, x0, y0 - m - self.o + 10, SCHWARZ, 1.2, pfeil=True),
              kreis(x0, y0, m, BLAU, 2), name(x0 + m + self.r - 8, y0 + 16, 'x'), name(x0 - 12, y0 - m - self.o + 19, 'y')]
        if eins:
            t_ += [schrift(x0 + m + 8, y0 + 16, '1'), schrift(x0 + 9, y0 - m - 6, '1')]
        return ''.join(t_)

    def punkt(self, grad, text='', abstand=15, farbe=ORANGE, dx=0, dy=0, gerade=False):
        x, y = self.k(grad)
        a, b = self.k(grad, 1 + abstand / self.m)
        return kreis(x, y, 3.8, farbe, 1.5, farbe) + ((schrift if gerade else name)(a + dx, b + 5 + dy, text, farbe, 14 if gerade else 16) if text else '')

    def radius(self, grad, farbe=ORANGE, dicke=2, art=''):
        return strecke(*self.u, *self.k(grad), farbe, dicke, art)

    def bild(self, alt, *teile):
        return figur(alt, self.breit, self.hoch, *teile)


def b_punkte():
    k = Kreisbild(96)
    return k.bild('Einheitskreis mit sechs Punkten: A rechts oben, B oben und etwas links, C links oben, D links unten, E rechts unten, F fast ganz unten.', k.grund(),
                  *[k.punkt(w, n) for n, w in KREISPUNKTE.items()])


def b_ablesen(loesung=False):
    """Kreis mit Gitter 0.1, Punkte zu 65 und 207 Grad, Tangente x = 1."""
    m, l, o = 130, 38, 34
    x0, y0 = l + m, o + m
    P = lambda x, y: (x0 + m * x, y0 - m * y)
    ek = lambda g: P(cos(radians(g)), sin(radians(g)))
    fein = ''.join(f'M{x0 + m * i / 10:.1f} {y0 - m}V{y0 + m}M{x0 - m} {y0 + m * i / 10:.1f}H{x0 + m}' for i in range(-10, 11))
    t_ = [f'<path d="{fein}" stroke="{GITTER}" stroke-width="0.8" fill="none"/>',
          f'<path d="M{x0 - m / 2} {y0 - m}V{y0 + m}M{x0 + m / 2} {y0 - m}V{y0 + m}M{x0 - m} {y0 - m / 2}H{x0 + m}M{x0 - m} {y0 + m / 2}H{x0 + m}" stroke="#aaa294" stroke-width="1.1" fill="none"/>',
          strecke(x0 - m - 18, y0, x0 + m + 34, y0, SCHWARZ, 1.3, pfeil=True), strecke(x0, y0 + m + 12, x0, y0 - m - 24, SCHWARZ, 1.3, pfeil=True),
          strecke(x0 + m, y0 - m - 8, x0 + m, y0 + m + 8, GRUEN, 1.8), kreis(x0, y0, m, BLAU, 2.2)]
    if loesung:
        a, b = ek(207), P(1, tan(radians(207)))
        t_ += [strecke(*a, *b, ORANGE, 1.8, '6 4'), kreis(*b, 4, GRUEN, 1.5, GRUEN), name(b[0] + 14, b[1] + 1, 'S', GRUEN, 16)]
    for g, dx, dy in ((65, 13, -7), (207, -20, 15)):
        t_ += [strecke(x0, y0, *ek(g), ORANGE, 1.8), kreis(*ek(g), 4, ORANGE, 1.5, ORANGE), schrift(ek(g)[0] + dx, ek(g)[1] + dy, f'{g}°', ORANGE, 14)]
    t_ += [schrift(x0 + m / 2, y0 + 16, '0.5'), schrift(x0 - m / 2, y0 + 16, '−0.5'), schrift(x0 + m + 9, y0 + 16, '1'), schrift(x0 - m - 10, y0 + 16, '−1'),
           schrift(x0 - 5, y0 - m / 2 + 5, '0.5', anker='end'), schrift(x0 + 6, y0 + m / 2 + 5, '−0.5', anker='start'), schrift(x0 + 8, y0 - m - 5, '1'),
           name(x0 + m + 30, y0 + 17, 'x'), name(x0 - 13, y0 - m - 16, 'y')]
    return figur('Einheitskreis auf einem Gitter mit der Weite 0.1, mit den Punkten zu 65 und 207 Grad und der Tangente x = 1' + (', dazu die Gerade durch den Punkt zu 207 Grad bis zur Tangente' if loesung else ''),
                 x0 + m + 44, y0 + m + 20, *t_)


def b_zwei(w1, w2, linie, dx=(0, 0), dy=(0, 0)):
    """Zwei Punkte mit demselben Funktionswert; linie = 'y', 'x' oder 'g' (gemeinsame Höhe, gemeinsames x, gemeinsame Gerade durch den Ursprung)."""
    k = Kreisbild(62, 34, 38, 34, 26)
    a, b = k.k(w1), k.k(w2)
    if linie == 'g':
        hilfe = strecke(*k.k(w1, 1.15), *k.k(w2, 1.15), GRAU, 1.4, '5 4')
    elif linie == 'y':
        hilfe = strecke(k.u[0] - k.m - 8, a[1], k.u[0] + k.m + 8, a[1], GRAU, 1.4, '5 4')
    else:
        hilfe = strecke(a[0], k.u[1] - k.m - 8, a[0], k.u[1] + k.m + 8, GRAU, 1.4, '5 4')
    return k.bild(f'Einheitskreis mit den Punkten zu {w1} und {w2} Grad', k.grund(), hilfe, k.radius(w1), k.radius(w2),
                  *[k.punkt(w, f'{w}°', 20, dx=x, dy=y, gerade=True) for w, x, y in zip((w1, w2), dx, dy)])


def b_tangente():
    """Punkt P im III. Quadranten, die Gerade durch O und P bis S(1 | 9/40)."""
    k = Kreisbild(92, 30, 44, 34, 26)
    g = degrees(atan(9 / 40)) + 180
    a, s = k.k(g, 1.12), k.p(1, 9 / 40)
    x0, y0 = k.u
    return k.bild('Einheitskreis mit der Tangente x = 1. Die Gerade durch P (III. Quadrant) und den Ursprung trifft sie im Punkt S über der x-Achse.', k.grund(),
                  strecke(x0 + k.m, y0 - k.m, x0 + k.m, y0 + k.m, GRUEN, 1.8), strecke(*a, *s, GRAU, 1.6, '5 4'), k.radius(g), k.punkt(g, 'P', 13, dy=12), kreis(*s, 3.8, GRUEN, 1.5, GRUEN),
                  name(s[0] + 13, s[1] - 2, 'S', GRUEN, 16), name(x0 + 10, y0 + 17, 'O'))


def b_halb():
    """Kreispunkt P zu 45 Grad und die Gerade durch A(-1 | 0) und P."""
    k = Kreisbild(92, 40, 44, 34, 22)
    x0, y0 = k.u
    a, q = k.p(-1, 0), k.k(45)
    f = lambda c: (a[0] + c * (q[0] - a[0]), a[1] + c * (q[1] - a[1]))
    return k.bild('Einheitskreis mit den Punkten A links auf der x-Achse und P zu 45 Grad. Das Dreieck AOP hat zwei Seiten der Länge 1.', k.grund(),
                  strecke(*f(-0.14), *f(1.2), GRUEN, 1.8), k.radius(45), strecke(*a, x0, y0, ORANGE, 2), bogen(x0, y0, 20, 0, 45, GRAU), k.punkt(45, 'P', 13, dx=-5, dy=-6),
                  kreis(*a, 3.8, ORANGE, 1.5, ORANGE), name(a[0] - 10, a[1] + 18, 'A', ORANGE, 16), name(x0 + 10, y0 + 17, 'O'), schrift(x0 + 24, y0 - 7, '45°', GRAU, 13, 'start'))


def b_strecken():
    """Zu 125 Grad: Strecken für Sinus, Cosinus und Tangens."""
    k = Kreisbild(72, 40, 52, 34, 52)
    P, S, x0, y0 = k.k(125), k.p(1, tan(radians(125))), *k.u
    return k.bild('Einheitskreis mit dem Punkt P zu 125 Grad. Der Sinus ist die vertikale Strecke von der x-Achse zu P, der Cosinus die Strecke auf der x-Achse, der Tangens die Strecke auf der Tangente x = 1 nach unten bis S.', k.grund(eins=False),
                  strecke(x0 + k.m, y0 - k.m, x0 + k.m, S[1] + 8, GRAU, 1.3), strecke(*P, *S, GRAU, 1.4, '5 4'), k.radius(125), strecke(P[0], y0, *P, GRUEN, 3), strecke(x0, y0, P[0], y0, ORANGE, 3.4), strecke(x0 + k.m, y0, *S, BLAU, 3),
                  k.punkt(125, 'P', 14), kreis(*S, 3.8, BLAU, 1.5, BLAU), name(S[0] + 14, S[1] + 4, 'S', BLAU, 16),
                  schrift(P[0] + 13, y0 - 7, 'sin', GRUEN, 13), schrift((x0 + P[0]) / 2, y0 + 17, 'cos', ORANGE, 13), schrift(x0 + k.m + 16, y0 + 50, 'tan', BLAU, 13))


def b_dreieck():
    k = Kreisbild(86, 40, 44, 36, 30)
    A, B, C = k.k(45), k.k(135), k.k(270)
    return k.bild('Einheitskreis mit dem Dreieck ABC. A liegt rechts oben, B links oben, C ganz unten.', vieleck([A, B, C], ORANGE), k.grund(),
                  k.punkt(45, 'A', 13), k.punkt(135, 'B', 13), k.punkt(270, 'C', 14, dx=13, dy=-2))


def b_loecher():
    m, x0, y0 = 78, 124, 116
    t_ = [kreis(x0, y0, m + 26, BLAU, 2), f'<circle cx="{x0}" cy="{y0}" r="{m}" stroke="{GRAU}" stroke-width="1.3" stroke-dasharray="6 4" fill="none"/>',
          strecke(x0 - 7, y0, x0 + 7, y0, SCHWARZ, 1.3), strecke(x0, y0 - 7, x0, y0 + 7, SCHWARZ, 1.3), name(x0 + 14, y0 + 17, 'M')]
    for i in range(5):
        w = radians(90 + 72 * i)
        t_ += [kreis(x0 + m * cos(w), y0 - m * sin(w), 8, ORANGE, 2, '#fff'), schrift(x0 + (m - 21) * cos(w), y0 - (m - 21) * sin(w) + 5, str(i + 1), ORANGE, 15)]
    return figur('Runde Platte mit fünf Löchern in gleichen Abständen auf einem Kreis um M. Loch 1 liegt oben, die Nummern laufen im Gegenuhrzeigersinn.', 248, 232, *t_)


def b_rad():
    """Rad auf dem Boden, Ventil V nach dem Drehwinkel α (hier 130 Grad) aus der tiefsten Lage. 2.6 px je cm."""
    e, x0, y0 = 2.6, 118, 104
    r, v = 34 * e, 30 * e
    w = radians(-90 - 130)                                         # das Rad rollt nach rechts, es dreht im Uhrzeigersinn
    V = x0 + v * cos(w), y0 - v * sin(w)
    B = [(x0 + 25 * cos(radians(-90 - g)), y0 - 25 * sin(radians(-90 - g))) for g in range(0, 131, 5)]
    return figur('Rad auf horizontalem Boden. Vom Mittelpunkt M geht eine Strecke von 30 cm zum Ventil V, die Höhe h von V über dem Boden ist eingezeichnet, dazu der Drehwinkel α ab der Vertikalen nach unten.',
                 250, 212, strecke(8, y0 + r, 242, y0 + r, SCHWARZ, 2), kreis(x0, y0, r, BLAU, 2.6), strecke(x0, y0, x0, y0 + r, GRAU, 1.4, '5 4'), strecke(x0, y0, *V, ORANGE, 2.2),
                 f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in B)}" stroke="{GRUEN}" stroke-width="1.8" fill="none"/>',
                 strecke(V[0], V[1], V[0], y0 + r, GRUEN, 1.8, '2 3'), kreis(*V, 4.5, ORANGE, 2, ORANGE), kreis(x0, y0, 3, SCHWARZ, 1, SCHWARZ),
                 name(x0 + 13, y0 - 5, 'M'), name(V[0] - 20, V[1] - 10, 'V', ORANGE), name(x0 - 33, y0 + 22, 'α', GRUEN), name(V[0] + 11, (V[1] + y0 + r) / 2 + 26, 'h', GRUEN),
                 schrift(x0 + 8, y0 + 0.62 * r, '34 cm', GRAU, 13, 'start'), schrift((x0 + V[0]) / 2 + 8, (y0 + V[1]) / 2 - 10, '30 cm', ORANGE, 13, 'start'))


def b_karussell():
    """Karussell von oben: Sitz S bei 50 Grad auf dem Kreis mit Radius 4 m, Zuschauerin Z im Abstand 10 m. 19 px je m."""
    e, x0, y0 = 19, 96, 98
    a = radians(50)
    q, z = (x0 + 4 * e * cos(a), y0 - 4 * e * sin(a)), x0 + 10 * e
    return figur('Kreis um O mit dem Sitz S auf dem Kreis und dem Punkt Z auf der x-Achse rechts ausserhalb. Die Strecke von S nach Z heisst d.', 340, 196,
                 strecke(10, y0, 330, y0, SCHWARZ, 1.3, pfeil=True), strecke(x0, 188, x0, 8, SCHWARZ, 1.3, pfeil=True), kreis(x0, y0, 4 * e, BLAU, 2),
                 bogen(x0, y0, 22, 0, 50, GRUEN), strecke(x0, y0, *q, ORANGE, 2.2), strecke(*q, z, y0, GRAU, 2.2), kreis(*q, 4.5, ORANGE, 2, ORANGE), kreis(z, y0, 4.5, SCHWARZ, 1, SCHWARZ),
                 name(q[0] + 9, q[1] - 9, 'S', ORANGE), name(z, y0 + 22, 'Z'), name(x0 - 12, y0 + 17, 'O'), name(x0 + 31, y0 - 9, 'φ', GRUEN),
                 name((q[0] + z) / 2 + 6, (q[1] + y0) / 2 - 8, 'd', GRAU), name(326, y0 + 20, 'x'), name(x0 + 13, 17, 'y'))


K1, K2, K3 = '5.4-1', '5.4-2', '5.4-3'

AUFGABEN = [

 # ══ 5.4-1 Definition und Umkehrung: Kern ══════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K1, stufe='kern', titel='Zuordnen: Welcher Punkt?', rechner=False, lernen='p2', bild=b_punkte(),
  auftrag=r'Zu jedem Winkel \(\varphi\) gehört ein Punkt auf dem Einheitskreis. Welcher Punkt passt? Zwei Punkte bleiben übrig.', auswahl=[f'Punkt {n}' for n in KREISPUNKTE], teile=[
  t(r'\(\varphi = -50^\circ\)', 'Punkt E', r'Ein negativer Winkel dreht im Uhrzeigersinn. Von der positiven \(x\)-Achse aus \(50^\circ\) nach unten liegt der Punkt rechts unten.', 'punkt_zu(lambda w: (w + 50) % 360 == 0)', werte=dict(varphi='grad(-50)')),
  t(r'\(\varphi = 2.3\), im Bogenmass', 'Punkt B', r'Ein rechter Winkel misst \(\frac{\pi}{2} \approx 1.57\), ein gestreckter \(\pi \approx 3.14\). \(2.3\) liegt ungefähr in der Mitte dazwischen, der Punkt also links oben, etwa \(45^\circ\) über der \(x\)-Achse. \(C\) liegt zu tief.', 'punkt_zu(lambda w: abs(w - 2.3*180/pi) < 1)', werte=dict(varphi='2.3')),
  t(r'\(\sin\varphi \approx 0.42\) und \(\cos\varphi \lt 0\)', 'Punkt C', r'Der Sinus ist die Höhe. Auf der Höhe \(0.42\) liegen zwei Punkte, \(A\) und \(C\). Der Cosinus ist die \(x\)-Koordinate. Er ist nur links der \(y\)-Achse negativ.',
    'punkt_zu(lambda w: abs(sind(w) - 0.42) < 0.02 and cosd(w) < 0)', werte=dict(varphi='grad(155)')),
  t(r'\(\tan\varphi = \tan(50^\circ)\)', 'Punkt D', r'Der Tangens ist gleich, wenn die Punkte auf derselben Geraden durch den Ursprung liegen. Bei \(50^\circ\) ist kein Punkt eingezeichnet, \(A\) liegt zu tief. Gegenüber, bei \(50^\circ + 180^\circ = 230^\circ\), liegt \(D\).', 'punkt_zu(lambda w: nah(tand(w), tand(50)))', werte=dict(varphi='grad(230)')),
 ]),

 dict(id='k2', kompetenz=K1, stufe='kern', titel='Ein Punkt ausserhalb des Kreises', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag=r'Der Winkel \(\varphi\) beginnt bei der positiven \(x\)-Achse. Sein freier Schenkel geht vom Ursprung durch den angegebenen Punkt. Bestimme \(\sin\varphi\), \(\cos\varphi\) und \(\tan\varphi\) exakt.', teile=[
  t(r'\(A(-12 \mid 35)\)', r'\(\sin\varphi = \frac{35}{37}\), \(\cos\varphi = -\frac{12}{37}\), \(\tan\varphi = -\frac{35}{12}\)',
    r'Der Abstand vom Ursprung ist\[ \sqrt{(-12)^2 + 35^2} = \sqrt{1369} = 37 \]Der Einheitskreis hat den Radius \(1\). Man teilt also beide Koordinaten durch \(37\) und erhält den Punkt \(P\left(-\frac{12}{37} \mid \frac{35}{37}\right)\) auf dem Kreis. Seine \(y\)-Koordinate ist der Sinus, seine \(x\)-Koordinate der Cosinus. Der Tangens ist ihr Quotient:\[ \tan\varphi = \frac{35}{37} : \left(-\frac{12}{37}\right) = -\frac{35}{12} \]',
    'strahl(-12, 35)', werte=dict(varphi='atan2(35, -12)', A='punkt(-12, 35)', P='punkt(-12/37, 35/37)'), platz=30),
  t(r'\(B(0 \mid -6)\)', r'\(\sin\varphi = -1\), \(\cos\varphi = 0\), der Tangens ist nicht definiert',
    r'Der Schenkel zeigt nach unten und trifft den Einheitskreis in \(P(0 \mid -1)\). Der Tangens wäre \(\sin\varphi : \cos\varphi\), aber durch \(0\) kann man nicht teilen. Am Bild: Die Gerade durch den Ursprung und \(P\) ist parallel zur Tangente \(x = 1\).',
    '(-6/6, 0/6, nah(cosd(270), 0))', werte=dict(varphi='grad(270)', B='punkt(0, -6)', P='punkt(0, -1)', x='1'), platz=18),
  t(r'\(C\left(-3 \mid -3\sqrt{3}\right)\); gib auch \(\varphi\) zwischen \(0^\circ\) und \(360^\circ\) an.', r'\(\sin\varphi = -\frac{\sqrt{3}}{2}\), \(\cos\varphi = -\frac{1}{2}\), \(\tan\varphi = \sqrt{3}\), \(\varphi = 240^\circ\)',
    r'Abstand vom Ursprung:\[ \sqrt{(-3)^2 + \left(-3\sqrt{3}\right)^2} = \sqrt{9 + 27} = 6 \]Beide Koordinaten durch \(6\) teilen: \(\cos\varphi = -\frac{1}{2}\) und \(\sin\varphi = -\frac{\sqrt{3}}{2}\). Der Quotient ist \(\tan\varphi = \sqrt{3}\).<br>Diese Beträge gehören zu \(60^\circ\). Der Punkt liegt im III. Quadranten, also ist \(\varphi = 180^\circ + 60^\circ = 240^\circ\).',
    '(*strahl(-3, -3*sqrt(3)), atan2(-3*sqrt(3), -3) + 2*pi)', werte=dict(varphi='grad(240)', C='punkt(-3, -3*sqrt(3))'), platz=30),
 ]),

 dict(id='k3', kompetenz=K1, stufe='kern', titel='Zuordnen: In welchem Quadranten?', rechner=False, lernen='p4', lang=True,
  auftrag=r'Der Punkt zu \(\varphi\) liegt nicht auf einer Achse. In welchen Quadranten kann er liegen? Zwei Einträge bleiben übrig.', auswahl=['I', 'III', 'IV', 'I und II', 'I und IV', 'II und IV'], teile=[
  t(r'\(\sin\varphi \lt 0\) und \(\tan\varphi \lt 0\)', 'IV', r'\(\sin\varphi \lt 0\) heisst unter der \(x\)-Achse, also III oder IV. Im III. Quadranten sind Sinus und Cosinus negativ, der Tangens ist dort positiv. Es bleibt IV.', 'quadranten(lambda s, c: s < 0 and s/c < 0)', werte=dict(varphi='grad(300)')),
  t(r'\(\cos\varphi \lt 0\) und \(\tan\varphi \gt 0\)', 'III', r'\(\cos\varphi \lt 0\) heisst links der \(y\)-Achse, also II oder III. Damit der Quotient \(\tan\varphi = \frac{\sin\varphi}{\cos\varphi}\) positiv ist, muss auch der Sinus negativ sein.', 'quadranten(lambda s, c: c < 0 and s/c > 0)', werte=dict(varphi='grad(200)')),
  t(r'\(\sin\varphi \cdot \cos\varphi \lt 0\)', 'II und IV', 'Ein Produkt ist negativ, wenn die Faktoren verschiedene Vorzeichen haben. Links oben ist nur der Cosinus negativ, rechts unten nur der Sinus.', 'quadranten(lambda s, c: s*c < 0)', werte=dict(varphi='grad(300)')),
  t(r'\(\sin\varphi\) und \(\tan\varphi\) haben dasselbe Vorzeichen.', 'I und IV', r'\(\tan\varphi\) ist \(\sin\varphi\) geteilt durch \(\cos\varphi\). Das Vorzeichen bleibt gleich, wenn der Cosinus positiv ist. Das ist rechts der \(y\)-Achse der Fall.', 'quadranten(lambda s, c: s*(s/c) > 0)'),
 ]),

 dict(id='k4', kompetenz=K1, stufe='kern', titel='Welche Werte sind möglich?', rechner=False, lernen='p4', lang=True,
  auftrag='Richtig oder falsch? Begründe am Einheitskreis.', teile=[
  t(r'Es gibt einen Winkel mit \(\sin\varphi = 1 - \sqrt{5}\).', 'Falsch', r'\(1 - \sqrt{5} \approx -1.24\). Der Sinus ist die Höhe eines Punktes auf dem Einheitskreis, und kein Punkt liegt tiefer als \(-1\).', 'abs(1 - sqrt(5)) <= 1'),
  t(r'Für jeden Winkel zwischen \(0^\circ\) und \(90^\circ\) ist \(\tan\varphi\) grösser als \(\sin\varphi\).', 'Richtig', r'Der Strahl vom Ursprung durch den Kreispunkt \(P\) trifft die Tangente \(x = 1\) im Punkt \(S\). Der Tangens ist die Höhe von \(S\), der Sinus die Höhe von \(P\). Der Strahl steigt, und \(S\) liegt weiter rechts, also höher. Mit der Formel: \(\sin\varphi\) wird durch eine Zahl zwischen \(0\) und \(1\) geteilt und dadurch grösser.', 'all(tand(w) > sind(w) for w in range(1, 90))', werte=dict(x='1')),
  t(r'\(\sin\varphi + \cos\varphi\) ist nie grösser als \(1\).', 'Falsch', r'Ein Gegenbeispiel genügt. Bei \(45^\circ\) sind beide Koordinaten gleich \(\frac{\sqrt{2}}{2}\), zusammen \(\sqrt{2} \approx 1.41\).', 'all(sind(w) + cosd(w) <= 1 for w in range(360))'),
  t(r'Wächst \(\varphi\) von \(0^\circ\) auf \(180^\circ\), so wird \(\cos\varphi\) immer kleiner.', 'Richtig', r'Der Punkt läuft auf der oberen Kreishälfte von rechts nach links. Seine \(x\)-Koordinate sinkt dabei ohne Unterbruch von \(1\) auf \(-1\).', 'all(cosd(w + 1) < cosd(w) for w in range(180))'),
 ]),

 dict(id='k5', kompetenz=K1, stufe='kern', titel='Zurück zum Winkel', rechner=False, lernen='p6',
  auftrag='Gib den Winkel exakt an, in a und b in Grad, in c und d im Bogenmass.', teile=[
  t(r'\(\arcsin\left(-\frac{\sqrt{3}}{2}\right)\)', r'\(-60^\circ\)', r'Gesucht ist der Winkel von \(-90^\circ\) bis \(90^\circ\), dessen Sinus \(-\frac{\sqrt{3}}{2}\) ist. Zum Betrag \(\frac{\sqrt{3}}{2}\) gehören \(60^\circ\). Der Punkt liegt rechts unten, der Winkel ist negativ.', 'asin(-sqrt(3)/2)', platz=14),
  t(r'\(\arccos\left(-\frac{\sqrt{2}}{2}\right)\)', r'\(135^\circ\)', r'Der Arkuscosinus antwortet mit einem Winkel von \(0^\circ\) bis \(180^\circ\), also auf der oberen Kreishälfte. Zum Betrag \(\frac{\sqrt{2}}{2}\) gehören \(45^\circ\). Der Punkt liegt links:\[ 180^\circ - 45^\circ = 135^\circ \]', 'acos(-sqrt(2)/2)', platz=14),
  t(r'\(\arctan\left(-\frac{\sqrt{3}}{3}\right)\)', r'\(-\frac{\pi}{6}\)', r'Der Arkustangens liegt zwischen \(-\frac{\pi}{2}\) und \(\frac{\pi}{2}\). Es ist \(\tan\left(\frac{\pi}{6}\right) = \frac{\sqrt{3}}{3}\). Für den negativen Wert spiegelt man an der \(x\)-Achse, das ergibt \(-\frac{\pi}{6}\).', 'atan(-sqrt(3)/3)', platz=14),
  t(r'\(\arccos(-1)\)', r'\(\pi\)', r'Gesucht ist der Winkel von \(0\) bis \(\pi\), dessen Punkt die \(x\)-Koordinate \(-1\) hat. Das ist der Punkt \((-1 \mid 0)\) ganz links, nach einer halben Umdrehung.', 'acos(-1)', platz=22),
 ]),

 dict(id='k6', kompetenz=K1, stufe='kern', titel='Wert und Lage', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag=r'\(P\) ist der Punkt zu \(\varphi\) auf dem Einheitskreis. Bestimme \(\varphi\) zwischen \(0^\circ\) und \(360^\circ\) auf eine Dezimale. Der Rechner steht auf DEG.', teile=[
  t(r'\(\sin\varphi = 0.59\), \(P\) liegt im II. Quadranten.', r'\(\varphi \approx 143.8^\circ\)', r'[[sin⁻¹(0.59)|36.1570082]]<br>Das ist der Winkel im I. Quadranten. Gleich hoch liegt links der Punkt, der an der \(y\)-Achse gespiegelt ist:\[ \varphi \approx 180^\circ - 36.2^\circ = 143.8^\circ \]', '180 - asind(0.59)', werte=dict(varphi='grad(180 - asind(0.59))'), platz=18),
  t(r'\(\tan\varphi = -2.3\), \(P\) liegt im II. Quadranten.', r'\(\varphi \approx 113.5^\circ\)', r'[[tan⁻¹(-2.3)|-66.50143432]]<br>Dieser Punkt liegt rechts unten. Denselben Tangens hat der Punkt gegenüber, eine halbe Umdrehung weiter:\[ \varphi \approx -66.5^\circ + 180^\circ = 113.5^\circ \]', 'atand(-2.3) + 180', werte=dict(varphi='grad(180 + atand(-2.3))'), platz=18),
  t(r'\(\sin\varphi = -0.47\), \(P\) liegt links der \(y\)-Achse.', r'\(\varphi \approx 208.0^\circ\)', r'[[sin⁻¹(-0.47)|-28.03429653]]<br>Der Rechner nennt den Punkt rechts unten. Spiegeln an der \(y\)-Achse:\[ \varphi \approx 180^\circ - (-28.0^\circ) = 208.0^\circ \]Kontrolle: Der Punkt liegt links unten, dort ist der Sinus negativ.', '180 - asind(-0.47)', werte=dict(varphi='grad(180 - asind(-0.47))'), platz=18),
 ]),


 # ══ 5.4-2 Funktionswerte bestimmen: Kern ══════════════════════════════════════════════════════════
 dict(id='k7', kompetenz=K2, stufe='kern', titel='Unterwegs auf dem Kreis', rechner=False, lernen='p1', terme=False,
  auftrag=r'Ein Punkt startet in \((1 \mid 0)\) und legt auf dem Einheitskreis den angegebenen Weg zurück. In welchem Punkt \(P\) hält er an? Gib die Koordinaten exakt an.', teile=[
  t(r'Weg \(\frac{7\pi}{2}\), im Gegenuhrzeigersinn', r'\(P(0 \mid -1)\)', r'Der Umfang ist \(2\pi\), also \(\frac{4\pi}{2}\). Nach einer Umdrehung bleiben \(\frac{3\pi}{2}\), das sind drei Viertel des Kreises. Der Punkt ist ganz unten.', 'punkt(cos(7*pi/2), sin(7*pi/2))', platz=10),
  t(r'Weg \(\frac{3\pi}{2}\), im Uhrzeigersinn', r'\(P(0 \mid 1)\)', r'Drei Viertel des Kreises rückwärts führen an dieselbe Stelle wie ein Viertel vorwärts. Der Punkt ist ganz oben.', 'punkt(cos(-3*pi/2), sin(-3*pi/2))', platz=10),
  t(r'Weg \(\frac{13\pi}{6}\), im Uhrzeigersinn', r'\(P\left(\frac{\sqrt{3}}{2} \mid -\frac{1}{2}\right)\)', r'\(\frac{13\pi}{6} = 2\pi + \frac{\pi}{6}\). Nach einer ganzen Umdrehung läuft der Punkt noch \(\frac{\pi}{6}\) weiter. Er liegt dann \(30^\circ\) unter der positiven \(x\)-Achse. Der Cosinus bleibt positiv, der Sinus ist negativ.', 'punkt(cos(-13*pi/6), sin(-13*pi/6))', platz=14),
 ]),

 dict(id='k8', kompetenz=K2, stufe='kern', titel='Zuordnen: Winkel ohne Gradzeichen', rechner=False, lernen='p4',
  auftrag='Die Winkel sind im Bogenmass angegeben. Welche Aussage passt zum Funktionswert?', auswahl=['positiv', 'negativ', 'null', 'nicht definiert'], teile=[
  t(r'\(\cos(6)\)', 'positiv', r'Eine ganze Umdrehung ist \(2\pi \approx 6.28\). Bei \(6\) fehlt nur wenig, der Punkt liegt knapp unter der positiven \(x\)-Achse. Seine \(x\)-Koordinate ist positiv.', 'vorzeichen(cos, 6)'),
  t(r'\(\sin(4)\)', 'negativ', r'\(4\) liegt zwischen \(\pi \approx 3.14\) und \(\frac{3\pi}{2} \approx 4.71\), also im III. Quadranten. Der Punkt liegt unter der \(x\)-Achse.', 'vorzeichen(sin, 4)'),
  t(r'\(\sin(13\pi)\)', 'null', r'\(13\pi\) sind sechs ganze Umdrehungen und eine halbe. Der Punkt ist \((-1 \mid 0)\), seine Höhe ist \(0\).', 'vorzeichen(sin, 13*pi)'),
  t(r'\(\tan\left(-\frac{7\pi}{2}\right)\)', 'nicht definiert', r'\(-\frac{7\pi}{2} + 4\pi = \frac{\pi}{2}\). Der Punkt liegt ganz oben, dort ist der Cosinus \(0\). Durch \(0\) kann man nicht teilen.', 'vorzeichen(tan, -7*pi/2)'),
 ]),

 dict(id='k9', kompetenz=K2, stufe='kern', titel='Werte ablesen', rechner=False, lernen='p3', bild=b_ablesen(),
  auftrag='Die Gitterlinien haben den Abstand 0.1. Die vertikale Gerade rechts ist die Tangente an den Kreis. Lies den Wert auf eine Dezimale ab.', teile=[
  t(r'\(\sin(65^\circ)\)', r'\(\approx 0.9\)', r'Der Sinus ist die Höhe des Punktes zu \(65^\circ\).', 'sind(65)', platz=5),
  t(r'\(\cos(207^\circ)\)', r'\(\approx -0.9\)', r'Der Cosinus ist die \(x\)-Koordinate des Punktes zu \(207^\circ\). Der Punkt liegt links, der Wert ist negativ.', 'cosd(207)', platz=5),
  t(r'\(\tan(207^\circ)\)', r'\(\approx 0.5\)', r'Zeichne die Gerade durch den Punkt zu \(207^\circ\) und den Ursprung. Sie trifft die Tangente rechts am Kreis im Punkt \(S\). Seine Höhe ist der Tangens. \(S\) liegt über der \(x\)-Achse, der Wert ist positiv.' + b_ablesen(True), 'tand(207)', platz=5),
  t(r'\(\cos(-65^\circ)\)', r'\(\approx 0.4\)', r'Der Punkt zu \(-65^\circ\) liegt gleich weit unter der \(x\)-Achse wie der Punkt zu \(65^\circ\) darüber. Die \(x\)-Koordinate ist dieselbe, man liest sie beim Punkt zu \(65^\circ\) ab.', 'cosd(-65)', platz=5),
 ]),

 dict(id='k10', kompetenz=K2, stufe='kern', titel='Drei Strecken zu einem Winkel', rechner=False, lernen='p3', karo=125, lang=True, terme=False,
  auftrag=r'Zeichne einen Einheitskreis mit dem Radius \(4\text{ cm}\), den Punkt \(P\) zu \(\varphi = 125^\circ\) und die Tangente \(x = 1\).', teile=[
  t(r'Zeichne für Sinus, Cosinus und Tangens je eine Strecke ein, deren Länge der Betrag des Werts ist. Miss die Strecken und gib die drei Werte mit Vorzeichen auf eine Dezimale an.', r'\(\sin\varphi \approx 0.8\), \(\cos\varphi \approx -0.6\), \(\tan\varphi \approx -1.4\)' + b_strecken(),
    r'Die Strecken sind rund \(3.3\text{ cm}\), \(2.3\text{ cm}\) und \(5.7\text{ cm}\) lang. Eine Einheit misst \(4\text{ cm}\), also teilst du durch \(4\). \(P\) liegt über der \(x\)-Achse: Der Sinus ist positiv. \(P\) liegt links der \(y\)-Achse: Der Cosinus ist negativ. Für den Tangens verlängerst du die Gerade durch \(P\) und den Ursprung bis zur Tangente. Der Schnittpunkt \(S\) liegt unter der \(x\)-Achse: Der Tangens ist negativ.', '(sind(125), cosd(125), tand(125))', werte=dict(varphi='grad(125)', x='1'), platz=0),
  t(r'Begründe an deiner Figur, dass \(\sin^2\varphi + \cos^2\varphi = 1\) ist. Warum gilt das auch, wenn ein Wert negativ ist?', r'Pythagoras im rechtwinkligen Dreieck mit der Hypotenuse \(1\); beim Quadrieren fällt das Vorzeichen weg.',
    r'\(P\), der Ursprung und der Punkt auf der \(x\)-Achse unter \(P\) bilden ein rechtwinkliges Dreieck. Die Katheten sind so lang wie die Beträge von Sinus und Cosinus, die Hypotenuse ist der Radius \(1\). Nach Pythagoras ist die Summe der Kathetenquadrate \(1\). Beim Quadrieren fällt das Vorzeichen weg.', 'sind(125)**2 + cosd(125)**2', werte=dict(varphi='grad(125)'), platz=20),
 ]),

 dict(id='k11', kompetenz=K2, stufe='kern', titel='Exakte Werte in Grad', rechner=False, lernen='p7',
  auftrag='Bestimme den exakten Wert. Skizziere dazu den Einheitskreis.', teile=[
  t(r'\(\cos(300^\circ)\)', r'\(\frac{1}{2}\)', r'IV. Quadrant, bis zur \(x\)-Achse fehlen \(360^\circ - 300^\circ = 60^\circ\). Der Cosinus ist rechts der \(y\)-Achse positiv:\[ \cos(60^\circ) = \frac{1}{2} \]', 'cosd(300)', platz=28),
  t(r'\(\sin(315^\circ)\)', r'\(-\frac{\sqrt{2}}{2}\)', r'IV. Quadrant, \(360^\circ - 315^\circ = 45^\circ\) unter der \(x\)-Achse. Der Sinus ist negativ:\[ -\sin(45^\circ) = -\frac{\sqrt{2}}{2} \]', 'sind(315)', platz=28),
  t(r'\(\tan(240^\circ)\)', r'\(\sqrt{3}\)', r'III. Quadrant, \(240^\circ - 180^\circ = 60^\circ\). Sinus und Cosinus sind negativ, der Quotient ist positiv:\[ \tan(60^\circ) = \sqrt{3} \]', 'tand(240)', platz=28),
  t(r'\(\cos(-210^\circ)\)', r'\(-\frac{\sqrt{3}}{2}\)', r'Eine Umdrehung dazuzählen ändert den Punkt nicht: \(-210^\circ + 360^\circ = 150^\circ\). Das ist der II. Quadrant, \(30^\circ\) von der \(x\)-Achse entfernt. Der Cosinus ist negativ:\[ -\cos(30^\circ) = -\frac{\sqrt{3}}{2} \]', 'cosd(-210)', platz=28),
 ]),

 dict(id='k12', kompetenz=K2, stufe='kern', titel='Exakte Werte im Bogenmass', rechner=False, lernen='p7',
  auftrag='Bestimme den exakten Wert.', teile=[
  t(r'\(\cos\left(\frac{7\pi}{6}\right)\)', r'\(-\frac{\sqrt{3}}{2}\)', r'\(\frac{7\pi}{6} = \pi + \frac{\pi}{6}\), das ist der III. Quadrant. Der Cosinus ist negativ:\[ -\cos\left(\frac{\pi}{6}\right) = -\frac{\sqrt{3}}{2} \]', 'cos(7*pi/6)', platz=20),
  t(r'\(\tan\left(\frac{5\pi}{6}\right)\)', r'\(-\frac{\sqrt{3}}{3}\)', r'\(\frac{5\pi}{6} = \pi - \frac{\pi}{6}\), das ist der II. Quadrant. Der Tangens ist negativ:\[ -\tan\left(\frac{\pi}{6}\right) = -\frac{\sqrt{3}}{3} \]', 'tan(5*pi/6)', platz=20),
  t(r'\(\cos\left(\frac{11\pi}{4}\right)\)', r'\(-\frac{\sqrt{2}}{2}\)', r'Eine Umdrehung abziehen: \(\frac{11\pi}{4} - \frac{8\pi}{4} = \frac{3\pi}{4}\). Das ist der II. Quadrant, \(\frac{\pi}{4}\) von der \(x\)-Achse entfernt:\[ -\cos\left(\frac{\pi}{4}\right) = -\frac{\sqrt{2}}{2} \]', 'cos(11*pi/4)', platz=20),

 ]),

 dict(id='k13', kompetenz=K2, stufe='kern', titel='Mit exakten Werten rechnen', rechner=False, lernen='p7',
  auftrag='Gib den Wert exakt an, nicht als Dezimalzahl.', teile=[
  t(r'\(3\tan(210^\circ) - 2\cos(240^\circ)\)', r'\(\sqrt{3} + 1\)', r'Beide Winkel liegen im III. Quadranten. Dort ist der Tangens positiv, der Cosinus negativ: \(\tan(210^\circ) = \tan(30^\circ) = \frac{\sqrt{3}}{3}\) und \(\cos(240^\circ) = -\cos(60^\circ) = -\frac{1}{2}\)\[ 3 \cdot \frac{\sqrt{3}}{3} - 2 \cdot \left(-\frac{1}{2}\right) = \sqrt{3} + 1 \]', '3*tand(210) - 2*cosd(240)', platz=22),
  t(r'\(\cos(150^\circ) \cdot \tan(330^\circ)\)', r'\(\frac{1}{2}\)', r'Beide Winkel liegen \(30^\circ\) von der \(x\)-Achse entfernt, und beide Werte sind negativ. Das Produkt ist positiv:\[ \left(-\frac{\sqrt{3}}{2}\right) \cdot \left(-\frac{\sqrt{3}}{3}\right) = \frac{3}{6} = \frac{1}{2} \]', 'cosd(150)*tand(330)', platz=22),
  t(r'\(\sin\left(\frac{5\pi}{3}\right) : \tan\left(\frac{7\pi}{6}\right)\)', r'\(-\frac{3}{2}\)', r'\(\frac{5\pi}{3}\) liegt im IV. Quadranten, \(\frac{\pi}{3}\) vor der ganzen Umdrehung: Der Sinus ist \(-\frac{\sqrt{3}}{2}\). \(\frac{7\pi}{6}\) liegt im III. Quadranten, \(\frac{\pi}{6}\) nach der halben Umdrehung: Der Tangens ist \(\frac{\sqrt{3}}{3}\).\[ -\frac{\sqrt{3}}{2} : \frac{\sqrt{3}}{3} = -\frac{\sqrt{3}}{2} \cdot \frac{3}{\sqrt{3}} = -\frac{3}{2} \]', 'sin(5*pi/3)/tan(7*pi/6)', platz=22),
  t(r'\(\sin^2\left(\frac{4\pi}{3}\right) - \cos^2\left(\frac{3\pi}{4}\right)\)', r'\(\frac{1}{4}\)', r'\(\sin^2\) heisst: zuerst den Sinus, dann das Quadrat. Das Quadrat macht die Vorzeichen überflüssig, es zählen nur die Beträge.\[ \left(-\frac{\sqrt{3}}{2}\right)^2 - \left(-\frac{\sqrt{2}}{2}\right)^2 \]\[ = \frac{3}{4} - \frac{2}{4} = \frac{1}{4} \]', 'sin(4*pi/3)**2 - cos(3*pi/4)**2', platz=22),
 ]),

 dict(id='k14', kompetenz=K2, stufe='kern', titel='Alle Punkte zum Wert', rechner=False, lernen='p6', karo=110,
  auftrag=r'Zeichne für jede Teilaufgabe einen Einheitskreis mit dem Radius \(2\text{ cm}\) und darin alle Winkel mit diesem Wert. Gib sie zwischen \(0^\circ\) und \(360^\circ\) exakt an.', teile=[
  t(r'\(\cos\varphi = \frac{\sqrt{2}}{2}\)', r'\(\varphi_1 = 45^\circ\), \(\varphi_2 = 315^\circ\)' + b_zwei(45, 315, 'x', (11, 11), (-2, 4)), r'Alle Punkte mit dieser \(x\)-Koordinate liegen auf einer vertikalen Geraden rechts der \(y\)-Achse. Sie trifft den Kreis zweimal, je \(45^\circ\) von der positiven \(x\)-Achse entfernt: \(45^\circ\) und \(360^\circ - 45^\circ = 315^\circ\).', 'winkel(lambda w: nah(cosd(w), sqrt(2)/2))', werte=dict(varphi='grad(45)', varphi_1='grad(45)', varphi_2='grad(315)'), platz=0),
  t(r'\(\sin\varphi = -\frac{1}{2}\)', r'\(\varphi_1 = 210^\circ\), \(\varphi_2 = 330^\circ\)' + b_zwei(210, 330, 'y', (-8, 8), (3, 3)), r'Die horizontale Gerade auf der Höhe \(-\frac{1}{2}\) trifft den Kreis links und rechts, je \(30^\circ\) unter der \(x\)-Achse: \(180^\circ + 30^\circ = 210^\circ\) und \(360^\circ - 30^\circ = 330^\circ\).', 'winkel(lambda w: nah(sind(w), -1/2))', werte=dict(varphi='grad(210)', varphi_1='grad(210)', varphi_2='grad(330)'), platz=0),
  t(r'\(\tan\varphi = \frac{\sqrt{3}}{3}\)', r'\(\varphi_1 = 30^\circ\), \(\varphi_2 = 210^\circ\)' + b_zwei(30, 210, 'g', (8, -8), (-3, 5)), r'Auf der Tangente \(x = 1\) liegt der Punkt \(S\) auf der Höhe \(\frac{\sqrt{3}}{3}\). Die Gerade durch \(S\) und den Ursprung steigt und bildet mit der \(x\)-Achse \(30^\circ\). Sie trifft den Kreis rechts oben und links unten: \(30^\circ\) und \(180^\circ + 30^\circ = 210^\circ\).', 'winkel(lambda w: nah(tand(w), sqrt(3)/3))', werte=dict(varphi='grad(30)', varphi_1='grad(30)', varphi_2='grad(210)', x='1'), platz=0),
  t(r'\(\cos(180^\circ - \varphi) = \frac{1}{2}\)', r'\(\varphi_1 = 120^\circ\), \(\varphi_2 = 240^\circ\)' + b_zwei(120, 240, 'x', (-10, -10), (-3, 3)), r'Der Punkt zu \(180^\circ - \varphi\) ist an der \(y\)-Achse gespiegelt, der Cosinus wechselt das Vorzeichen: \(\cos(180^\circ - \varphi) = -\cos\varphi\). Gesucht ist also \(\cos\varphi = -\frac{1}{2}\). Diese Punkte liegen je \(60^\circ\) von der negativen \(x\)-Achse entfernt: \(180^\circ - 60^\circ = 120^\circ\) und \(180^\circ + 60^\circ = 240^\circ\).', 'winkel(lambda w: nah(cosd(180 - w), 1/2))', werte=dict(varphi='grad(120)', varphi_1='grad(120)', varphi_2='grad(240)'), platz=0),
 ]),


 # ══ 5.4-3 Beziehungen: Kern ═══════════════════════════════════════════════════════════════════════
 dict(id='k15', kompetenz=K3, stufe='kern', titel='Verwandte von 152°', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Es ist \(\alpha = 152^\circ\). Gesucht ist ein anderer Winkel \(\beta\) zwischen \(0^\circ\) und \(360^\circ\), ohne Funktionswerte auszurechnen.', werte=dict(alpha='grad(152)'), teile=[
  t(r'\(\cos\beta = \cos\alpha\)', r'\(\beta = 208^\circ\)', r'Gleiche \(x\)-Koordinate: Man spiegelt den Punkt an der \(x\)-Achse.\[ \beta = 360^\circ - 152^\circ = 208^\circ \]', '[w for w in winkel(lambda w: nah(cosd(w), cosd(152))) if w != 152][0]', werte=dict(beta='grad(208)'), platz=11),
  t(r'\(\tan\beta = \tan\alpha\)', r'\(\beta = 332^\circ\)', r'Der Punkt gegenüber liegt auf derselben Geraden durch den Ursprung. Diese Gerade trifft die Tangente nur einmal.\[ \beta = 152^\circ + 180^\circ = 332^\circ \]', '[w for w in winkel(lambda w: nah(tand(w), tand(152))) if w != 152][0]', werte=dict(beta='grad(332)'), platz=11),
  t(r'\(\sin\beta = \sin\alpha\) und \(\cos\beta = -\cos\alpha\)', r'\(\beta = 28^\circ\)', r'Gleiche Höhe, aber auf der anderen Seite der \(y\)-Achse:\[ \beta = 180^\circ - 152^\circ = 28^\circ \]', 'winkel(lambda w: nah(sind(w), sind(152)) and nah(cosd(w), -cosd(152)))[0]', werte=dict(beta='grad(28)'), platz=11),
  t(r'\(\sin\beta = \cos\alpha\), der Punkt zu \(\beta\) liegt im III. Quadranten.', r'\(\beta = 242^\circ\)', r'Der Punkt zu \(152^\circ\) hat die \(x\)-Koordinate \(\cos(152^\circ) = -\cos(28^\circ)\). So tief soll der neue Punkt liegen, und \(\cos(28^\circ) = \sin(62^\circ)\). Gesucht ist also der Punkt, der im III. Quadranten \(62^\circ\) von der \(x\)-Achse entfernt ist:\[ \beta = 180^\circ + 62^\circ = 242^\circ \]',
    'winkel(lambda w: 180 < w < 270 and nah(sind(w), cosd(152)))[0]', werte=dict(beta='grad(242)'), platz=20),
 ]),

 dict(id='k16', kompetenz=K3, stufe='kern', titel='Vergleichen ohne auszurechnen', rechner=False, lernen='p5', lang=True,
  auftrag='Richtig oder falsch? Begründe mit einer Skizze am Einheitskreis. Winkel ohne Gradzeichen sind im Bogenmass angegeben.', teile=[
  t(r'\(\cos\left(\frac{\pi}{9}\right) \lt \sin\left(\frac{4\pi}{9}\right)\)', 'Richtig', r'\(\frac{\pi}{2} - \frac{4\pi}{9} = \frac{\pi}{18}\), also ist \(\sin\left(\frac{4\pi}{9}\right) = \cos\left(\frac{\pi}{18}\right)\). Der Punkt zu \(\frac{\pi}{18}\) liegt weiter rechts als der Punkt zu \(\frac{\pi}{9}\), sein Cosinus ist grösser.', 'cos(pi/9) < sin(4*pi/9)'),
  t(r'\(\sin(2) \lt \sin(1)\)', 'Falsch', r'Am höchsten liegt der Punkt bei \(\frac{\pi}{2} \approx 1.57\). Von dort ist \(2\) nur etwa \(0.43\) entfernt, \(1\) aber etwa \(0.57\). Der Punkt zu \(2\) liegt höher.', 'sin(2) < sin(1)'),
  t(r'\(\tan(155^\circ) \gt \cos(155^\circ)\)', 'Richtig', r'Beide Werte sind negativ. Der Winkel ist \(25^\circ\) von der \(x\)-Achse entfernt. Der Betrag des Tangens ist kleiner als \(\tan(30^\circ) \approx 0.58\), der Betrag des Cosinus grösser als \(\cos(30^\circ) \approx 0.87\). Also liegt \(\tan(155^\circ)\) näher bei \(0\).', 'tand(155) > cosd(155)'),
  t(r'\(\cos(100^\circ) = -\cos(260^\circ)\)', 'Falsch', r'\(260^\circ = 360^\circ - 100^\circ\). Die Punkte liegen spiegelbildlich zur \(x\)-Achse und haben dieselbe \(x\)-Koordinate. Richtig ist \(\cos(100^\circ) = \cos(260^\circ)\), beide sind negativ.', 'gleich(cosd(100), -cosd(260))'),
 ]),

 dict(id='k17', kompetenz=K3, stufe='kern', titel='Zwei Zahlen genügen', rechner=False, lernen='p5', werte=dict(a='sind(17)', b='cosd(17)'),
  auftrag=r'Es sei \(a = \sin(17^\circ)\) und \(b = \cos(17^\circ)\). Drück den Wert mit \(a\) und \(b\) aus.', teile=[
  t(r'\(\cos(197^\circ)\)', r'\(-b\)', r'\(197^\circ = 180^\circ + 17^\circ\) ist der Punkt gegenüber. Beide Koordinaten wechseln das Vorzeichen.', 'cosd(197)', platz=12),
  t(r'\(\tan(343^\circ)\)', r'\(-\frac{a}{b}\)', r'\(343^\circ = 360^\circ - 17^\circ\). An der \(x\)-Achse gespiegelt ist der Sinus \(-a\), der Cosinus bleibt \(b\). Der Tangens ist ihr Quotient.', 'tand(343)', platz=12),
  t(r'\(\cos(287^\circ)\)', r'\(a\)', r'Zuerst an der \(x\)-Achse spiegeln: \(360^\circ - 287^\circ = 73^\circ\), der Cosinus bleibt gleich. Weiter ist \(73^\circ = 90^\circ - 17^\circ\), also\[ \cos(73^\circ) = \sin(17^\circ) = a \]', 'cosd(287)', platz=16),
 ]),

 dict(id='k18', kompetenz=K3, stufe='kern', titel='Zuordnen: einfacher geschrieben', rechner=False, lernen='p5',
  auftrag=r'Welcher Term ist für alle \(x\), für die beide Seiten definiert sind, gleich? Zwei Einträge bleiben übrig.', auswahl=[r'\(\sin x\)', r'\(-\sin x\)', r'\(\cos x\)', r'\(-\cos x\)', r'\(\tan x\)', r'\(-\tan x\)'], teile=[
  t(r'\(\cos(360^\circ - x)\)', r'\(\cos x\)', r'\(360^\circ - x\) ist derselbe Punkt wie \(-x\), an der \(x\)-Achse gespiegelt. Die \(x\)-Koordinate bleibt gleich.', 'cos(2*pi - x)'),
  t(r'\(\sin(x - 180^\circ)\)', r'\(-\sin x\)', 'Eine halbe Umdrehung zurück führt zum Punkt gegenüber. Seine Höhe hat das andere Vorzeichen.', 'sin(x - pi)'),
  t(r'\(\sin(270^\circ + x)\)', r'\(-\cos x\)', r'Drei Viertel vorwärts sind gleich viel wie ein Viertel zurück. Der Punkt \((\cos x \mid \sin x)\) kommt dabei nach \((\sin x \mid -\cos x)\), seine Höhe ist also \(-\cos x\). Kontrolle mit \(x = 0^\circ\): \(\sin(270^\circ) = -1\), und \(-\cos(0^\circ) = -1\).', 'sin(3*pi/2 + x)', werte=dict(x=['x', '0'])),
  t(r'\(\tan(x - 180^\circ)\)', r'\(\tan x\)', r'Der Punkt gegenüber liegt auf derselben Geraden durch den Ursprung. Sinus und Cosinus wechseln beide das Vorzeichen, der Quotient bleibt.', 'tan(x - pi)'),
 ]),

 dict(id='k19', kompetenz=K3, stufe='kern', titel='Zusammenfassen', rechner=False, lernen='p5', lang=True,
  auftrag=r'Vereinfache so weit wie möglich. \(\varphi\) und \(x\) sind immer so gewählt, dass alle Ausdrücke definiert sind.', teile=[
  t(r'\(\cos(180^\circ + \varphi) \cdot \cos(-\varphi) + 1\)', r'\(\sin^2\varphi\)', r'Der Punkt zu \(180^\circ + \varphi\) liegt gegenüber: \(\cos(180^\circ + \varphi) = -\cos\varphi\). Der Punkt zu \(-\varphi\) ist an der \(x\)-Achse gespiegelt: \(\cos(-\varphi) = \cos\varphi\).\[ -\cos\varphi \cdot \cos\varphi + 1 = 1 - \cos^2\varphi = \sin^2\varphi \]', 'cos(pi + x)*cos(-x) + 1', platz=20),
  t(r'\(\dfrac{\sin(\pi - x) - 3\sin(-x)}{\cos(-x)}\)', r'\(4\tan x\)', r'\(\sin(\pi - x) = \sin x\), \(\sin(-x) = -\sin x\) und \(\cos(-x) = \cos x\). Achtung beim doppelten Minus:\[ \frac{\sin x + 3\sin x}{\cos x} = \frac{4\sin x}{\cos x} = 4\tan x \]Das gilt überall, wo \(\cos x \neq 0\) ist.', '(sin(pi - x) - 3*sin(-x))/cos(-x)', platz=24),
  t(r'\(\sin(180^\circ - \varphi) \cdot \cos(90^\circ - \varphi) + \cos^2\varphi\)', r'\(1\)', r'Beide Faktoren sind gleich \(\sin\varphi\): Der erste, weil gespiegelte Punkte gleich hoch liegen, der zweite, weil \(90^\circ - \varphi\) Sinus und Cosinus vertauscht.\[ \sin\varphi \cdot \sin\varphi + \cos^2\varphi = \sin^2\varphi + \cos^2\varphi = 1 \]', 'sin(pi - x)*cos(pi/2 - x) + cos(x)**2', platz=20),
  t(r'\(\tan(180^\circ - \varphi) \cdot \cos(180^\circ + \varphi)\)', r'\(\sin\varphi\)', r'Beide Faktoren wechseln das Vorzeichen, das Produkt ist wieder positiv. Dann den Tangens als Quotient schreiben:\[ (-\tan\varphi) \cdot (-\cos\varphi) = \frac{\sin\varphi}{\cos\varphi} \cdot \cos\varphi = \sin\varphi \]Das gilt überall, wo \(\cos\varphi \neq 0\) ist.', 'tan(pi - x)*cos(pi + x)', platz=20),
 ]),

 dict(id='k20', kompetenz=K3, stufe='kern', titel='Ein Wert ist bekannt', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'\(P\) ist der Punkt zu \(\varphi\) auf dem Einheitskreis. Bestimme die beiden anderen Funktionswerte exakt.', teile=[
  t(r'\(\cos\varphi = \frac{63}{65}\), \(P\) liegt im IV. Quadranten.', r'\(\sin\varphi = -\frac{16}{65}\), \(\tan\varphi = -\frac{16}{63}\)', r'\(\sin^2\varphi + \cos^2\varphi = 1\) nach dem Sinus auflösen:\[ \sin^2\varphi = 1 - \frac{63^2}{65^2} = \frac{4225 - 3969}{4225} = \frac{256}{4225} \]Die Wurzel ist \(\frac{16}{65}\). Im IV. Quadranten ist der Sinus negativ. Der Tangens ist der Quotient:\[ \tan\varphi = -\frac{16}{65} : \frac{63}{65} = -\frac{16}{63} \]',
    '(-sqrt(1 - (63/65)**2), -sqrt(1 - (63/65)**2)/(63/65))', werte=dict(varphi='-acos(63/65)'), platz=30),
  t(r'\(\sin\varphi = -\frac{1}{3}\), \(P\) liegt im III. Quadranten.', r'\(\cos\varphi = -\frac{2\sqrt{2}}{3}\), \(\tan\varphi = \frac{\sqrt{2}}{4}\)', r'\[ \cos^2\varphi = 1 - \frac{1}{9} = \frac{8}{9} \]Im III. Quadranten ist der Cosinus negativ: \(\cos\varphi = -\frac{\sqrt{8}}{3} = -\frac{2\sqrt{2}}{3}\). Im Quotienten heben sich die beiden Minuszeichen auf:\[ \tan\varphi = \frac{1}{3} : \frac{2\sqrt{2}}{3} = \frac{1}{2\sqrt{2}} = \frac{\sqrt{2}}{4} \]',
    '(-sqrt(1 - 1/9), (-1/3)/(-sqrt(1 - 1/9)))', werte=dict(varphi='pi + asin(1/3)'), platz=30),
  t(r'\(\tan\varphi = -\frac{1}{2}\), \(P\) liegt im II. Quadranten.', r'\(\cos\varphi = -\frac{2\sqrt{5}}{5}\), \(\sin\varphi = \frac{\sqrt{5}}{5}\)', r'Aus \(\frac{\sin\varphi}{\cos\varphi} = -\frac{1}{2}\) folgt \(\cos\varphi = -2\sin\varphi\). In \(\sin^2\varphi + \cos^2\varphi = 1\) einsetzen:\[ \sin^2\varphi + 4\sin^2\varphi = 1 \]\[ \sin^2\varphi = \frac{1}{5} \]Im II. Quadranten ist der Sinus positiv: \(\sin\varphi = \frac{1}{\sqrt{5}} = \frac{\sqrt{5}}{5}\). Der Cosinus ist das \((-2)\)-Fache davon.',
    '(-2/sqrt(5), 1/sqrt(5))', werte=dict(varphi='pi - atan(1/2)'), platz=34),
 ]),

 dict(id='k21', kompetenz=K3, stufe='kern', titel='Terme vereinfachen', rechner=False, lernen='p8', lang=True,
  auftrag=r'Vereinfache so weit wie möglich. \(\varphi\) ist immer so gewählt, dass alle Ausdrücke definiert sind.', teile=[
  t(r'\(\left(\sin(4\varphi) + \cos(4\varphi)\right)^2 + \left(\sin(4\varphi) - \cos(4\varphi)\right)^2\)', r'\(2\)', r'Schreib kurz \(s = \sin(4\varphi)\) und \(c = \cos(4\varphi)\). Mit den binomischen Formeln heben sich die gemischten Glieder auf:\[ s^2 + 2sc + c^2 + s^2 - 2sc + c^2 = 2(s^2 + c^2) \]In \(s^2 + c^2 = 1\) steht zweimal derselbe Winkel \(4\varphi\), darum gilt die Beziehung auch hier. Das Resultat ist \(2 \cdot 1 = 2\).',
    '(sin(4*x) + cos(4*x))**2 + (sin(4*x) - cos(4*x))**2', werte=dict(s='sin(4*x)', c='cos(4*x)'), platz=26),
  t(r'\(\dfrac{\cos^2\varphi}{1 - \sin\varphi}\)', r'\(1 + \sin\varphi\)', r'\(\cos^2\varphi = 1 - \sin^2\varphi\) ist eine Differenz von Quadraten und lässt sich zerlegen:\[ \frac{1 - \sin^2\varphi}{1 - \sin\varphi} = \frac{(1 - \sin\varphi)(1 + \sin\varphi)}{1 - \sin\varphi} = 1 + \sin\varphi \]', 'cos(x)**2/(1 - sin(x))', platz=26),
  t(r'\(\tan\varphi \cdot \left(\dfrac{1}{\sin\varphi} - \sin\varphi\right)\)', r'\(\cos\varphi\)', r'Die Klammer auf einen Nenner bringen:\[ \frac{1 - \sin^2\varphi}{\sin\varphi} = \frac{\cos^2\varphi}{\sin\varphi} \]Mit \(\tan\varphi = \frac{\sin\varphi}{\cos\varphi}\) multiplizieren und kürzen:\[ \frac{\sin\varphi}{\cos\varphi} \cdot \frac{\cos^2\varphi}{\sin\varphi} = \cos\varphi \]', 'tan(x)*(1/sin(x) - sin(x))', platz=30, terme=False),
  t(r'\(\sqrt{\dfrac{1}{\cos^2\varphi} - 1}\) für \(90^\circ \lt \varphi \leq 180^\circ\)', r'\(-\tan\varphi\)', r'Unter der Wurzel:\[ \frac{1 - \cos^2\varphi}{\cos^2\varphi} = \frac{\sin^2\varphi}{\cos^2\varphi} = \tan^2\varphi \]Eine Wurzel ist nie negativ, \(\tan\varphi\) ist aber im II. Quadranten negativ und bei \(180^\circ\) null. Darum ist \(\sqrt{\tan^2\varphi} = -\tan\varphi\).', 'sqrt(1/cos(pi - x)**2 - 1)', werte=dict(varphi='pi - x'), bedingung='x < 1.5', platz=26, terme=False),
 ]),

 dict(id='k22', kompetenz=K3, stufe='kern', titel='Denselben Term erkennen', rechner=False, lernen='p8', lang=True,
  auftrag=r'Es sei \(T = \dfrac{1}{\cos\varphi} - \cos\varphi\) mit \(\cos\varphi \neq 0\). Richtig oder falsch? Begründe. Auch mehrere Aussagen können stimmen.', teile=[
  t(r'\(T = \tan\varphi \cdot \sin\varphi\)', 'Richtig', r'Auf einen Nenner bringen: \(\frac{1 - \cos^2\varphi}{\cos\varphi} = \frac{\sin^2\varphi}{\cos\varphi}\). Das ist \(\frac{\sin\varphi}{\cos\varphi} \cdot \sin\varphi = \tan\varphi \cdot \sin\varphi\).', 'gleich(1/cos(x) - cos(x), tan(x)*sin(x))'),
  t(r'\(T = \dfrac{1 - \cos\varphi}{\cos\varphi}\)', 'Falsch', r'Beim Erweitern von \(\cos\varphi\) mit dem Nenner entsteht \(\cos^2\varphi\), nicht \(\cos\varphi\). Gegenbeispiel \(60^\circ\): \(T = 2 - \frac{1}{2} = \frac{3}{2}\), der Bruch ist aber \(\frac{1}{2} : \frac{1}{2} = 1\).', 'gleich(1/cosd(60) - cosd(60), (1 - cosd(60))/cosd(60))', werte=dict(T='1/cosd(60) - cosd(60)')),
  t(r'Zwischen \(0^\circ\) und \(90^\circ\) ist \(T\) positiv.', 'Richtig', r'Dort liegt \(\cos\varphi\) zwischen \(0\) und \(1\). Der Kehrwert \(\frac{1}{\cos\varphi}\) ist grösser als \(1\), also grösser als \(\cos\varphi\).', 'all(1/cosd(w) - cosd(w) > 0 for w in range(1, 90))', werte=dict(varphi='grad(40)')),
  t(r'Ersetzt man \(\varphi\) durch \(180^\circ - \varphi\), so ändert sich \(T\) nicht.', 'Falsch', r'\(\cos(180^\circ - \varphi) = -\cos\varphi\). Beide Summanden wechseln das Vorzeichen, aus \(T\) wird \(-T\).', 'gleich(1/cos(pi - x) - cos(pi - x), 1/cos(x) - cos(x))', werte=dict(T='1/cos(x) - cos(x)')),
 ]),

 dict(id='k23', kompetenz=K3, stufe='kern', titel='Zeige die Gleichheit', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Zeige, dass die Gleichung für alle Winkel gilt, für die beide Seiten definiert sind.', teile=[
  t(r'\(\tan\varphi + \dfrac{1}{\tan\varphi} = \dfrac{1}{\sin\varphi \cdot \cos\varphi}\)', r'Beide Seiten sind gleich \(\frac{\sin^2\varphi + \cos^2\varphi}{\sin\varphi \cdot \cos\varphi}\).', r'Den Tangens links als Quotient schreiben und auf den gemeinsamen Nenner bringen:\[ \frac{\sin\varphi}{\cos\varphi} + \frac{\cos\varphi}{\sin\varphi} = \frac{\sin^2\varphi + \cos^2\varphi}{\sin\varphi \cdot \cos\varphi} \]Der Zähler ist \(1\). Damit steht links dasselbe wie rechts.', 'tan(x) + 1/tan(x)', platz=30),
  t(r'\(\dfrac{\sin\varphi}{1 - \cos\varphi} - \dfrac{1}{\tan\varphi} = \dfrac{1}{\sin\varphi}\)', r'Der erste Bruch ist gleich \(\frac{1 + \cos\varphi}{\sin\varphi}\), damit bleibt links \(\frac{1}{\sin\varphi}\).', r'Den ersten Bruch mit \(1 + \cos\varphi\) erweitern. Das ist erlaubt: Null wird dieser Faktor nur beim Punkt \((-1 \mid 0)\). Dort ist auch der Sinus null, und die rechte Seite wäre nicht definiert. Im Nenner entsteht \(1 - \cos^2\varphi = \sin^2\varphi\):\[ \frac{\sin\varphi \cdot (1 + \cos\varphi)}{\sin^2\varphi} = \frac{1 + \cos\varphi}{\sin\varphi} \]Davon \(\frac{1}{\tan\varphi} = \frac{\cos\varphi}{\sin\varphi}\) abziehen:\[ \frac{1 + \cos\varphi}{\sin\varphi} - \frac{\cos\varphi}{\sin\varphi} = \frac{1}{\sin\varphi} \]',
    '(sin(x)/(1 - cos(x)), sin(x)/(1 - cos(x)) - 1/tan(x))', platz=38),
 ]),


 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K1, stufe='vertiefung', titel='Von der Tangente zurück zum Kreis', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Die Gerade durch den Ursprung \(O\) und den Kreispunkt \(P\) schneidet die Tangente \(x = 1\) im Punkt \(S\).', werte=dict(x='1'), teile=[
  t(r'Es ist \(S\left(1 \mid \frac{9}{40}\right)\), und \(P\) liegt im III. Quadranten. Bestimme die Koordinaten von \(P\).', r'\(P\left(-\frac{40}{41} \mid -\frac{9}{41}\right)\)',
    b_tangente() + r'Der Abstand vom Ursprung zu \(S\) ist\[ \sqrt{1^2 + \left(\frac{9}{40}\right)^2} = \sqrt{\frac{1681}{1600}} = \frac{41}{40} \]Der Punkt auf dem Kreis in Richtung \(S\) hat den Abstand \(1\). Beide Koordinaten von \(S\) durch \(\frac{41}{40}\) teilen: \(\frac{40}{41}\) und \(\frac{9}{41}\). \(P\) liegt gegenüber, darum sind beide Koordinaten negativ.',
    'punkt(cos(pi + atan(9/40)), sin(pi + atan(9/40)))', werte=dict(S='punkt(1, 9/40)'), platz=40),
  t(r'Drück die Länge \(\overline{OS}\) allgemein mit \(\cos\varphi\) aus, für jeden Winkel \(\varphi\), bei dem es den Punkt \(S\) gibt.', r'\(\overline{OS} = \frac{1}{|\cos\varphi|}\)',
    r'Die Katheten sind \(1\) und \(|\tan\varphi|\) lang:\[ \overline{OS}^2 = 1 + \tan^2\varphi = \frac{\cos^2\varphi + \sin^2\varphi}{\cos^2\varphi} = \frac{1}{\cos^2\varphi} \]Eine Länge ist positiv, der Cosinus kann negativ sein. Darum braucht es den Betrag. Kontrolle mit der ersten Teilaufgabe: \(1 : \frac{40}{41} = \frac{41}{40}\)',
    'norm(v(1, tan(a)))', werte=dict(varphi='a', str_OS='norm(v(1, tan(a)))'), platz=36),
 ]),

 dict(id='v2', kompetenz=K1, stufe='vertiefung', titel='Hin und zurück', rechner=False, lernen='p6', lang=True,
  auftrag='Bestimme den exakten Wert, in a in Grad und in b im Bogenmass.', teile=[
  t(r'\(\arccos\left(\cos(310^\circ)\right)\)', r'\(50^\circ\)', r'Der Arkuscosinus antwortet mit einem Winkel von \(0^\circ\) bis \(180^\circ\), also auf der oberen Kreishälfte. Dieselbe \(x\)-Koordinate wie der Punkt zu \(310^\circ\) hat dort sein Spiegelbild an der \(x\)-Achse:\[ 360^\circ - 310^\circ = 50^\circ \]', 'acos(cosd(310))', platz=20),
  t(r'\(\arcsin\left(\sin\left(\frac{7\pi}{9}\right)\right)\)', r'\(\frac{2\pi}{9}\)', r'Der Arkussinus antwortet mit einem Winkel von \(-\frac{\pi}{2}\) bis \(\frac{\pi}{2}\), also auf der rechten Kreishälfte. Der Winkel \(\frac{7\pi}{9}\) liegt links oben. Gleich hoch liegt rechts\[ \pi - \frac{7\pi}{9} = \frac{2\pi}{9} \]', 'asin(sin(7*pi/9))', platz=20),
  t(r'\(\sin\left(\arccos\left(-\frac{5}{7}\right)\right)\)', r'\(\frac{2\sqrt{6}}{7}\)', r'Der Winkel hat den Cosinus \(-\frac{5}{7}\) und liegt auf der oberen Kreishälfte. Sein Sinus ist also positiv:\[ \sqrt{1 - \frac{25}{49}} = \sqrt{\frac{24}{49}} = \frac{2\sqrt{6}}{7} \]Den Winkel selbst braucht man nicht.', 'sin(acos(-5/7))', platz=24),
 ]),

 dict(id='v3', kompetenz=K2, stufe='vertiefung', titel='Dreieck auf dem Kreis', rechner=False, lernen='p7', bild=b_dreieck(), lang=True, terme=False,
  auftrag=r'Die Ecken des Dreiecks \(ABC\) liegen auf dem Einheitskreis, bei den Winkeln \(\frac{\pi}{4}\) für \(A\), \(\frac{3\pi}{4}\) für \(B\) und \(\frac{3\pi}{2}\) für \(C\). Berechne exakt.', teile=[
  t('Fläche des Dreiecks', r'\(\frac{\sqrt{2} + 1}{2}\)', r'Die Koordinaten sind \(A\left(\frac{\sqrt{2}}{2} \mid \frac{\sqrt{2}}{2}\right)\), \(B\left(-\frac{\sqrt{2}}{2} \mid \frac{\sqrt{2}}{2}\right)\) und \(C(0 \mid -1)\). Die Seite \(AB\) ist horizontal und misst \(\sqrt{2}\), die Höhe dazu ist \(\frac{\sqrt{2}}{2} + 1\).\[ \frac{1}{2} \cdot \sqrt{2} \cdot \left(\frac{\sqrt{2}}{2} + 1\right) = \frac{1}{2} + \frac{\sqrt{2}}{2} = \frac{\sqrt{2} + 1}{2} \]',
    'abs((cos(3*pi/4) - cos(pi/4))*(sin(3*pi/2) - sin(pi/4)) - (sin(3*pi/4) - sin(pi/4))*(cos(3*pi/2) - cos(pi/4)))/2', werte=dict(A='punkt(cos(pi/4), sin(pi/4))', B='punkt(cos(3*pi/4), sin(3*pi/4))', C='punkt(0, -1)'), platz=36),
  t(r'Länge der Seite \(AC\)', r'\(\sqrt{2 + \sqrt{2}}\)', r'Von \(C\) nach \(A\) sind es \(\frac{\sqrt{2}}{2}\) nach rechts und \(\frac{\sqrt{2}}{2} + 1\) nach oben. Pythagoras:\[ \left(\frac{\sqrt{2}}{2}\right)^2 + \left(\frac{\sqrt{2}}{2} + 1\right)^2 = \frac{1}{2} + \frac{1}{2} + \sqrt{2} + 1 = 2 + \sqrt{2} \]Die Seite ist die Wurzel daraus, rund \(1.85\). Das ist weniger als der Durchmesser \(2\).',
    'norm(v(cos(pi/4) - cos(3*pi/2), sin(pi/4) - sin(3*pi/2)))', platz=32),
 ]),

 dict(id='v4', kompetenz=K3, stufe='vertiefung', titel='Längere Terme', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Vereinfache so weit wie möglich. \(\varphi\) ist immer so gewählt, dass alle Ausdrücke definiert sind.', teile=[
  t(r'\(\dfrac{\sin\varphi}{1 + \cos\varphi} + \dfrac{1 + \cos\varphi}{\sin\varphi}\)', r'\(\frac{2}{\sin\varphi}\)', r'Der gemeinsame Nenner ist \(\sin\varphi \cdot (1 + \cos\varphi)\). Im Zähler steht\[ \sin^2\varphi + (1 + \cos\varphi)^2 \]\[ = \sin^2\varphi + 1 + 2\cos\varphi + \cos^2\varphi \]\[ = 2 + 2\cos\varphi \]Ausklammern und kürzen:\[ \frac{2(1 + \cos\varphi)}{\sin\varphi \cdot (1 + \cos\varphi)} = \frac{2}{\sin\varphi} \]', 'sin(x)/(1 + cos(x)) + (1 + cos(x))/sin(x)', platz=40),
  t(r'\(\dfrac{\cos^4\varphi - \sin^4\varphi}{\cos\varphi - \sin\varphi}\)', r'\(\cos\varphi + \sin\varphi\)', r'Der Zähler ist eine Differenz von Quadraten, sogar zweimal:\[ \cos^4\varphi - \sin^4\varphi \]\[ = (\cos^2\varphi + \sin^2\varphi)(\cos^2\varphi - \sin^2\varphi) \]Die erste Klammer ist \(1\). Die zweite zerlegen und kürzen:\[ \frac{(\cos\varphi + \sin\varphi)(\cos\varphi - \sin\varphi)}{\cos\varphi - \sin\varphi} = \cos\varphi + \sin\varphi \]', '(cos(x)**4 - sin(x)**4)/(cos(x) - sin(x))', platz=36),
  t(r'\(\dfrac{1 + \tan^2(180^\circ + \varphi)}{1 + \tan^2(90^\circ - \varphi)}\)', r'\(\tan^2\varphi\)', r'\(\tan(180^\circ + \varphi) = \tan\varphi\) und \(\tan(90^\circ - \varphi) = \frac{1}{\tan\varphi}\). Mit \(u = \tan^2\varphi\) wird der Bruch zu\[ \frac{1 + u}{1 + \frac{1}{u}} = \frac{1 + u}{\frac{u + 1}{u}} = u \]', '(1 + tan(pi + x)**2)/(1 + tan(pi/2 - x)**2)', werte=dict(u='tan(x)**2'), platz=32),
 ]),

 dict(id='v5', kompetenz=K3, stufe='vertiefung', titel='Nur die Summe ist bekannt', rechner=False, lernen='p8', lang=True, terme=False, werte=dict(varphi='pi/4 + acos(1/(2*sqrt(2)))'),
  auftrag=r'Von einem Winkel \(\varphi\) im II. Quadranten weiss man nur: \(\sin\varphi + \cos\varphi = \frac{1}{2}\). Berechne exakt, ohne den Winkel zu bestimmen.', teile=[
  t(r'\(\sin\varphi \cdot \cos\varphi\)', r'\(-\frac{3}{8}\)', r'Die Gleichung quadrieren:\[ \sin^2\varphi + 2\sin\varphi \cdot \cos\varphi + \cos^2\varphi = \frac{1}{4} \]Die beiden Quadrate geben zusammen \(1\).\[ 2\sin\varphi \cdot \cos\varphi = \frac{1}{4} - 1 = -\frac{3}{4} \]Durch \(2\) teilen gibt \(-\frac{3}{8}\). Das Vorzeichen passt zum II. Quadranten.', '((1/2)**2 - 1)/2', platz=30),
  t(r'\(\dfrac{1}{\sin\varphi} + \dfrac{1}{\cos\varphi}\)', r'\(-\frac{4}{3}\)', r'Auf den gemeinsamen Nenner bringen. Im Zähler steht die Summe, im Nenner das Produkt aus der ersten Teilaufgabe:\[ \frac{\cos\varphi + \sin\varphi}{\sin\varphi \cdot \cos\varphi} = \frac{1}{2} : \left(-\frac{3}{8}\right) = -\frac{4}{3} \]', '(lambda w: 1/sin(w) + 1/cos(w))(pi/4 + acos(1/(2*sqrt(2))))', platz=24),
  t(r'\(\sin\varphi - \cos\varphi\)', r'\(\frac{\sqrt{7}}{2}\)', r'Auch die Differenz quadrieren und das Produkt einsetzen:\[ (\sin\varphi - \cos\varphi)^2 = 1 - 2 \cdot \left(-\frac{3}{8}\right) = 1 + \frac{3}{4} = \frac{7}{4} \]Im II. Quadranten ist der Sinus positiv und der Cosinus negativ. Die Differenz ist also positiv: \(\sqrt{\frac{7}{4}} = \frac{\sqrt{7}}{2}\)', '(lambda w: sin(w) - cos(w))(pi/4 + acos(1/(2*sqrt(2))))', platz=30),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K2, stufe='zusatz', titel='Der halbe Winkel', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'\(P\) ist der Punkt des Einheitskreises zu \(45^\circ\). Die Gerade \(g\) geht durch \(P\) und durch \(A(-1 \mid 0)\).', werte=dict(A='punkt(-1, 0)'), teile=[
  t(r'Welchen spitzen Winkel bildet \(g\) mit der \(x\)-Achse? Begründe.', r'\(22.5^\circ\)', b_halb() + r'Die Strecken \(OA\) und \(OP\) sind beide Radien, also \(1\) lang. Das Dreieck \(AOP\) ist gleichschenklig, die Winkel bei \(A\) und \(P\) sind gleich gross. Bei \(O\) liegt der Winkel \(180^\circ - 45^\circ = 135^\circ\). Für die beiden anderen bleiben zusammen \(45^\circ\), für jeden\[ 45^\circ : 2 = 22.5^\circ \]',
    'atan2(sind(45), cosd(45) + 1)*180/pi', platz=36),
  t(r'Bestimme damit \(\tan(22.5^\circ)\) exakt.', r'\(\sqrt{2} - 1\)', r'Von \(A\) nach \(P\) geht es \(1 + \frac{\sqrt{2}}{2}\) nach rechts und \(\frac{\sqrt{2}}{2}\) nach oben. Der Tangens ist der Quotient, mit \(2\) erweitert:\[ \frac{\frac{\sqrt{2}}{2}}{1 + \frac{\sqrt{2}}{2}} = \frac{\sqrt{2}}{2 + \sqrt{2}} \]Mit \(2 - \sqrt{2}\) erweitern:\[ \frac{\sqrt{2}(2 - \sqrt{2})}{4 - 2} = \frac{2\sqrt{2} - 2}{2} = \sqrt{2} - 1 \]Das ist rund \(0.414\).', 'tand(22.5)', platz=40),
 ]),

 dict(id='z2', kompetenz=K3, stufe='zusatz', titel='Neunundachtzig Werte', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Die Winkel gehen von \(1^\circ\) bis \(89^\circ\), immer um \(1^\circ\) weiter.', teile=[
  t(r'Wie gross ist die Summe \(\sin^2(1^\circ) + \ldots + \sin^2(89^\circ)\)?', r'\(44.5\)', r'Bilde Paare, die zusammen \(90^\circ\) ergeben. Es ist \(\sin(89^\circ) = \cos(1^\circ)\), also\[ \sin^2(1^\circ) + \sin^2(89^\circ) \]\[ = \sin^2(1^\circ) + \cos^2(1^\circ) = 1 \]So entstehen \(44\) Paare mit der Summe \(1\). Allein bleibt \(\sin^2(45^\circ) = \frac{1}{2}\).', 'sum(sind(w)**2 for w in range(1, 90))', platz=34),
  t(r'Wie gross ist das Produkt \(\tan(1^\circ) \cdot \ldots \cdot \tan(89^\circ)\)?', r'\(1\)', r'In denselben Paaren ist \(\tan(89^\circ) = \frac{1}{\tan(1^\circ)}\), das Produkt eines Paares ist also \(1\). Allein bleibt \(\tan(45^\circ) = 1\).', 'e**sum(ln(tand(w)) for w in range(1, 90))', platz=26),
 ]),

 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K1, stufe='anwendung', niveau='einfach', titel='Röntgenquelle im Tomografen', rechner=True, lernen='p2', lang=True, terme=False,
  auftrag=r'In einem Computertomografen kreist die Röntgenquelle \(Q\) mit dem Radius \(57\text{ cm}\) um die Drehachse im Ursprung. Der Winkel \(\varphi\) wird ab der positiven \(x\)-Achse im Gegenuhrzeigersinn gemessen, in dieser Richtung dreht die Quelle auch. Runde die Koordinaten in Zentimetern auf eine Dezimale. Der Rechner steht auf DEG.', teile=[
  t(r'Wo steht die Quelle bei \(\varphi = 130^\circ\)?', r'\(Q(-36.6 \mid 43.7)\)', r'Auf dem Einheitskreis wäre es der Punkt \((\cos\varphi \mid \sin\varphi)\). Der Radius ist \(57\)-mal so gross.<br>[[57×cos(130)|-36.63889375]]<br>[[57×sin(130)|43.66453326]]', 'punkt(57*cosd(130), 57*sind(130))', werte=dict(varphi='grad(130)'), platz=24),
  t(r'Die Mitte \(D\) des Detektors liegt der Quelle genau gegenüber, \(50\text{ cm}\) von der Drehachse entfernt. Wo ist sie dann?', r'\(D(32.1 \mid -38.3)\)', r'Gegenüber heisst \(130^\circ + 180^\circ\). Beide Koordinaten wechseln das Vorzeichen, der Radius ist \(50\).<br>[[-50×cos(130)|32.13938048]]<br>[[-50×sin(130)|-38.30222216]]', 'punkt(50*cosd(310), 50*sind(310))', platz=24),
  t(r'Um welchen Winkel dreht die Quelle ab \(\varphi = 130^\circ\) weiter, bis ihre \(x\)-Koordinate zum ersten Mal wieder gleich ist?', r'\(100^\circ\)', r'Gleiche \(x\)-Koordinate heisst gleicher Cosinus. Der Punkt ist an der \(x\)-Achse gespiegelt, er gehört zu \(360^\circ - 130^\circ = 230^\circ\). Bis dorthin dreht die Quelle um\[ 230^\circ - 130^\circ = 100^\circ \]', '[w for w in winkel(lambda w: nah(cosd(w), cosd(130))) if w != 130][0] - 130', werte=dict(varphi='grad(130)'), platz=14),
 ]),

 dict(id='a2', kompetenz=K3, stufe='anwendung', niveau='einfach', titel='Fünf Löcher bohren', rechner=True, lernen='p5', bild=b_loecher(), lang=True, terme=False,
  auftrag=r'Eine Bohrmaschine braucht Koordinaten in Millimetern. Fünf Löcher liegen in gleichen Abständen auf einem Kreis mit dem Radius \(60\text{ mm}\) um \(M(80 \mid 50)\). Loch \(1\) liegt genau über \(M\), die weiteren folgen im Gegenuhrzeigersinn. Runde auf zwei Dezimalen. Der Rechner steht auf DEG.', teile=[
  t(r'Berechne die Koordinaten von Loch \(2\).', r'\(L_2(22.94 \mid 68.54)\)', r'Zwischen zwei Löchern liegen \(360^\circ : 5 = 72^\circ\). Loch \(1\) gehört zu \(90^\circ\), Loch \(2\) zu \(162^\circ\). Zu den Koordinaten von \(M\) kommt das \(60\)-Fache von Cosinus und Sinus.<br>[[80+60×cos(162)|22.93660902]]<br>[[50+60×sin(162)|68.54101966]]', 'punkt(80 + 60*cosd(162), 50 + 60*sind(162))', platz=30),
  t(r'Gib die Koordinaten von Loch \(5\) an, ohne nochmals mit Sinus oder Cosinus zu rechnen.', r'\(L_5(137.06 \mid 68.54)\)', r'Loch \(5\) gehört zu \(90^\circ - 72^\circ = 18^\circ\). Auch \(180^\circ - 162^\circ\) ist \(18^\circ\). Loch \(5\) liegt also gleich hoch wie Loch \(2\) und gleich weit rechts von \(M\) wie Loch \(2\) links davon. Das sind \(80 - 22.94 = 57.06\), also \(80 + 57.06 = 137.06\).', 'punkt(80 + 60*cosd(18), 50 + 60*sind(18))', platz=20),
 ]),

 dict(id='a3', kompetenz=K3, stufe='anwendung', niveau='mittel', titel='Wind auf der Piste', rechner=True, lernen='p5', lang=True, terme=False,
  auftrag=r'Zwischen der Startrichtung eines Flugzeugs und der Richtung, aus der der Wind kommt, liegt der Winkel \(\delta\) mit \(0^\circ \leq \delta \leq 180^\circ\). Der Wind bläst mit \(18\) Knoten. Dann ist \(g = 18\cos\delta\) der Gegenwind und \(s = 18\sin\delta\) der Seitenwind, beide in Knoten. Runde auf eine Dezimale. Der Rechner steht auf DEG.', teile=[
  t(r'Berechne \(g\) und \(s\) für \(\delta = 35^\circ\).', r'\(g \approx 14.7\), \(s \approx 10.3\)', r'[[18×cos(35)|14.7447368]]<br>[[18×sin(35)|10.32437585]]', '(18*cosd(35), 18*sind(35))', werte=dict(delta='grad(35)'), platz=14),
  t(r'Gib \(g\) und \(s\) für \(\delta = 145^\circ\) an, ohne neu zu rechnen. Was bedeutet das Vorzeichen von \(g\)?', r'\(g \approx -14.7\), \(s \approx 10.3\); der Wind kommt schräg von hinten.', r'\(145^\circ = 180^\circ - 35^\circ\). Der Punkt auf dem Einheitskreis ist an der \(y\)-Achse gespiegelt: Der Sinus bleibt, der Cosinus wechselt das Vorzeichen. Ein negativer Gegenwind schiebt das Flugzeug an, es ist Rückenwind.', '(18*cosd(145), 18*sind(145))', werte=dict(delta='grad(145)'), platz=20),
  t(r'Das Flugzeug soll nicht mit Rückenwind starten, und der Seitenwind darf höchstens \(12\) Knoten betragen. Welche Winkel \(\delta\) sind erlaubt?', r'\(0^\circ \leq \delta \leq 41.8^\circ\)', r'Kein Rückenwind heisst \(g \geq 0\), also \(\delta \leq 90^\circ\). In diesem Bereich wächst der Sinus mit dem Winkel. Grenzfall: \(18\sin\delta = 12\), also \(\sin\delta = \frac{2}{3}\).<br>[[sin⁻¹(2÷3)|41.8103149]]<br>Der andere Winkel mit demselben Sinus, \(180^\circ - 41.8^\circ = 138.2^\circ\), fällt weg: Dort käme der Wind von hinten.', 'asind(12/18)', werte=dict(delta=['asin(2/3)', 'grad(20)'], g='1'), platz=36),
 ]),

 dict(id='a4', kompetenz=K1, stufe='anwendung', niveau='mittel', titel='Das Ventil am Velorad', rechner=True, winkel='rad', lernen='p1', bild=b_rad(), lang=True, terme=False,
  auftrag=r'Ein Velorad hat den Radius \(34\text{ cm}\), das Ventil \(V\) ist \(30\text{ cm}\) von der Achse entfernt. Zu Beginn ist es zuunterst. Dann rollt das Rad, ohne zu rutschen. \(\alpha\) ist der Drehwinkel im Bogenmass, \(h\) die Höhe des Ventils über dem Boden in Zentimetern. Der Rechner steht auf RAD. Runde auf eine Dezimale.', teile=[
  t(r'Drück \(h\) mit \(\alpha\) aus.', r'\(h = 34 - 30\cos\alpha\)', r'Die Achse ist \(34\text{ cm}\) über dem Boden. Der Winkel \(\alpha\) beginnt bei der Richtung nach unten. Dreht man den Einheitskreis so, dass seine \(x\)-Achse nach unten zeigt, dann ist \(\cos\alpha\) die Koordinate nach unten: Das Ventil liegt \(30\cos\alpha\) tiefer als die Achse. Ist der Cosinus negativ, so liegt es höher. Kontrolle: Zu Beginn ist die Höhe \(34 - 30 = 4\), nach einer halben Umdrehung \(34 + 30 = 64\).', '34 + 30*sin(a - pi/2)', werte=dict(alpha='a', h='34 + 30*sin(a - pi/2)'), platz=24),
  t(r'Wie hoch ist das Ventil, wenn das Rad \(80\text{ cm}\) weit gerollt ist?', r'\(h \approx 55.1\)', r'Der Weg auf dem Boden ist gleich lang wie der Bogen am Rad: \(\alpha = \frac{80}{34}\). In die Formel einsetzen:<br>[[34-30×cos(80÷34)|55.14407809]]', '34 - 30*cos(80/34)', werte=dict(alpha='80/34'), platz=24),
  t(r'Nach welchem Weg ist das Ventil zum ersten Mal \(50\text{ cm}\) hoch?', r'rund \(72.5\text{ cm}\)', r'\[ 34 - 30\cos\alpha = 50 \]\[ \cos\alpha = -\frac{16}{30} \]Der Arkuscosinus liefert den kleinsten positiven Winkel, das ist hier der gesuchte.<br>[[cos⁻¹(-16÷30)|2.133332571]]<br>Der Weg ist der Radius mal dieser Winkel:<br>[[34×cos⁻¹(-16÷30)|72.53330743]]', '34*acos(-16/30)', werte=dict(alpha='acos(-16/30)'), platz=30),
 ]),

 dict(id='a5', kompetenz=K3, stufe='anwendung', niveau='anspruchsvoll', titel='Abstand zum Karussell', rechner=True, lernen='p5', bild=b_karussell(), lang=True, terme=False,
  auftrag=r'Ein Karussell dreht um \(O\), von oben gesehen im Gegenuhrzeigersinn. Der Sitz \(S\) ist \(4\text{ m}\) von \(O\) entfernt und gehört zum Winkel \(\varphi\), gemessen ab der positiven \(x\)-Achse. Eine Zuschauerin steht im Punkt \(Z(10 \mid 0)\), Angaben in Metern. \(d\) ist ihr Abstand zum Sitz.', teile=[
  t(r'Zeige mit den Koordinaten von \(S\): \(d = \sqrt{116 - 80\cos\varphi}\)', r'\(d^2 = (10 - 4\cos\varphi)^2 + (4\sin\varphi)^2\); ausmultiplizieren und zusammenfassen', r'Der Sitz ist im Punkt \((4\cos\varphi \mid 4\sin\varphi)\). Pythagoras mit den Unterschieden der Koordinaten:\[ d^2 = (10 - 4\cos\varphi)^2 + (4\sin\varphi)^2 \]\[ = 100 - 80\cos\varphi + 16\cos^2\varphi + 16\sin^2\varphi \]Die letzten beiden Summanden geben zusammen \(16\):\[ d^2 = 116 - 80\cos\varphi \]Die Wurzel daraus ist der Abstand. Das ist der Cosinussatz im Dreieck \(OZS\); hier gilt er für jeden Drehwinkel.',
    'norm(v(10 - 4*cos(a), 4*sin(a)))**2', werte=dict(varphi='a', d='norm(v(10 - 4*cos(a), 4*sin(a)))', Z='punkt(10, 0)'), platz=40),
  t(r'Berechne den kleinsten und den grössten Abstand mit der Formel. Wo ist der Sitz dann?', r'\(6\text{ m}\) bei \(\varphi = 0^\circ\), \(14\text{ m}\) bei \(\varphi = 180^\circ\)', r'Der Cosinus liegt zwischen \(-1\) und \(1\). Der Abstand ist am kleinsten, wenn der Cosinus \(1\) ist:\[ \sqrt{116 - 80} = 6 \]Am grössten ist er beim Cosinus \(-1\):\[ \sqrt{116 + 80} = 14 \]Kontrolle: \(10 - 4 = 6\) und \(10 + 4 = 14\)',
    '(min(hypot(10 - 4*cosd(w), 4*sind(w)) for w in range(360)), 0, max(hypot(10 - 4*cosd(w), 4*sind(w)) for w in range(360)), 180)', werte=dict(varphi=['0', 'pi']), platz=26),
  t(r'Bei \(\varphi = 110^\circ\) ist der Sitz rund \(12\text{ m}\) entfernt. Bei welchem anderen Winkel zwischen \(0^\circ\) und \(360^\circ\) ist der Abstand genau gleich? Begründe mit der Formel.', r'\(\varphi = 250^\circ\)', r'In der Formel kommt nur der Cosinus vor. Denselben Cosinus hat der Winkel, dessen Punkt an der \(x\)-Achse gespiegelt ist:\[ 360^\circ - 110^\circ = 250^\circ \]', '[w for w in winkel(lambda w: nah(hypot(10 - 4*cosd(w), 4*sind(w)), hypot(10 - 4*cosd(110), 4*sind(110)))) if w != 110][0]', werte=dict(varphi=['grad(110)', 'grad(250)']), platz=22),
 ]),

]
