"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 5 Geometrie. Regeln: scripts/kompetenzen_daten.py."""
from math import cos, radians, sin, sqrt, tan

from kompetenzen_bild import ACHSE, KURVE, PUNKT, bild, bogen, figur, kreis, schrift, strecke, vieleck

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
G = 'grundlagen/g5-'
T1, T3 = G + '1-grundlagen.html', G + '3-trigonometrische-berechnungen.html'
T2A, T2B, T2C = G + '2a-dreiecke.html', G + '2b-vierecke.html', G + '2c-kreis-und-kreisteile.html'
T2D = G + '2d-zentrische-streckung-aehnlichkeit.html'
T4, T5 = G + '4-einheitskreis.html', G + '5-trigonometrische-gleichungen.html'
LP = 'leitprogramme/'
L1, L3 = LP + 'geometrie-grundlagen.html', LP + 'trigonometrische-berechnungen.html'
LD, LV, LK, LA = LP + 'dreiecke.html', LP + 'vierecke.html', LP + 'kreis-kreisteile.html', LP + 'aehnlichkeit.html'
L4, L5 = LP + 'einheitskreis.html', LP + 'trigonometrische-gleichungen.html'
PLANI = 'praesentationen/planimetrie.html#thema='
PEK = 'praesentationen/einheitskreis.html'
EKT = WZ + 'einheitskreistrainer.html#teil='
S35 = 'schwerpunkt/s3-5-trigonometrische-funktionen.html'
HELL = '#dce7f5'


def rechter_winkel(x, y, u, v, n=9):
    """Quadrat fuer den rechten Winkel in (x, y); u und v sind die Richtungen der Schenkel (Einheitsvektoren)."""
    a, b, c = (x + n * u[0], y + n * u[1]), (x + n * (u[0] + v[0]), y + n * (u[1] + v[1])), (x + n * v[0], y + n * v[1])
    return strecke(*a, *b, farbe=ACHSE, dicke=1.2) + strecke(*b, *c, farbe=ACHSE, dicke=1.2)


def einheitskreis(alt, *zusatz, r=80, rand=34, breit=None):
    """Einheitskreis mit Achsen; zusatz: Funktionen (X, Y, r) -> SVG, X und Y rechnen Koordinaten in Pixel um."""
    b = breit or 2 * (r + rand)
    m = r + rand

    def X(x):
        return m + r * x

    def Y(y):
        return m - r * y
    return figur(alt, b, 2 * m,
                 strecke(m - r - 18, m, m + r + 24, m, farbe=ACHSE, dicke=1.2, pfeil=True),
                 strecke(m, m + r + 18, m, m - r - 24, farbe=ACHSE, dicke=1.2, pfeil=True),
                 schrift(m + r + 26, m + 14, 'x', stil='font-style="italic"'),
                 schrift(m + 12, m - r - 18, 'y', stil='font-style="italic"'),
                 kreis(m, m, r), *[f(X, Y, r) for f in zusatz])


def radius(grad, name='', dx=0, dy=0, winkel=True):
    """Radius zum Winkel grad mit Punkt, Beschriftung und Winkelbogen."""
    def f(X, Y, r):
        x, y = cos(radians(grad)), sin(radians(grad))
        t = bogen(X(0), Y(0), 20, 0, grad) if winkel else ''
        t += strecke(X(0), Y(0), X(x), Y(y), farbe=PUNKT) + kreis(X(x), Y(y), 3.5, farbe=PUNKT, fuellung=PUNKT)
        return t + (schrift(X(x) + dx, Y(y) + dy, name, farbe=PUNKT) if name else '')
    return f


def _punkte(m, e, liste):
    """Koordinaten (y nach oben) in Pixel; m = Ursprung, e = Pixel je Einheit."""
    return [(m[0] + e * x, m[1] - e * y) for x, y in liste]


# ── Figuren ────────────────────────────────────────────────────
def _emil():
    a, b, c = (44, 135), (254, 135), (44, 15)                      # 6 px je Meter: 35 m und 20 m
    return figur('Emils Skizze: rechtwinkliges Dreieck mit den Katheten 20 m und 35 m, die Hypotenuse ist mit s beschriftet', 270, 165,
                 vieleck([a, b, c]), rechter_winkel(44, 135, (1, 0), (0, -1)),
                 schrift(38, 79, '20 m', anker='end'), schrift(149, 153, '35 m'), schrift(160, 66, 's', farbe=PUNKT))


def _emil_richtig():
    e, u = 6, 140
    x0, x1 = 42, 42 + 35 * e
    return figur('Haus 20 m und Mast 8 m hoch, Abstand 35 m; das Hilfsdreieck hat die Katheten 35 m und 12 m', 300, 165,
                 strecke(12, u, 292, u, farbe=ACHSE, dicke=1.4),
                 strecke(x0, u, x0, u - 20 * e, dicke=3), strecke(x1, u, x1, u - 8 * e, dicke=3),
                 strecke(x0, u - 8 * e, x1, u - 8 * e, farbe=ACHSE, dicke=1.4, art='5 4'),
                 strecke(x0, u - 20 * e, x1, u - 8 * e, farbe=PUNKT), rechter_winkel(x0, u - 8 * e, (1, 0), (0, -1)),
                 schrift(x0 - 5, u - 14 * e + 4, '12 m', anker='end'), schrift(x0 - 5, u - 4 * e + 4, '8 m', anker='end'),
                 schrift(147, u - 8 * e + 16, '35 m'), schrift(x1 + 6, u - 4 * e + 4, '8 m', anker='start'), schrift(158, 38, 's', farbe=PUNKT))


def _schaukel():
    e, u, m = 50, 170, 90                                          # 50 px je Meter
    o = u - 3 * e
    x, y = m + e, o + 2.4 * e
    return figur('Aufhängung 3 m über dem Boden, Kette 2.6 m, Sitz 1 m neben der Mitte; das Hilfsdreieck hat die vertikale Kathete a', 230, 190,
                 strecke(20, u, 210, u, farbe=ACHSE, dicke=1.4), strecke(m, o, m, u, farbe=ACHSE, dicke=1.4, art='5 4'),
                 strecke(m, o, x, y, dicke=2.4), strecke(m, y, x, y, farbe=PUNKT), rechter_winkel(m, y, (1, 0), (0, -1)),
                 strecke(x, y, x, u, farbe=PUNKT, art='3 3'), kreis(x, y, 4, fuellung=KURVE),
                 schrift(m - 8, o + 62, 'a', anker='end'), schrift(m + 42, o + 52, '2.6 m', anker='start'),
                 schrift(m + 25, y - 5, '1 m', farbe=PUNKT), schrift(x + 7, (y + u) / 2 + 5, 'h', farbe=PUNKT, anker='start'))


def _schrank():
    e, u, px = 66, 185, 95                                         # 66 px je Meter
    w = 0.6 / 2.3
    n = sqrt(1 + w * w)
    c, s = 1 / n, w / n                                            # Diagonale vertikal gestellt
    p = _punkte((px, u), e, [(0, 0), (0.6 * c, 0.6 * s), (0.6 * c - 2.3 * s, 0.6 * s + 2.3 * c), (-2.3 * s, 2.3 * c)])
    return figur('Schrank von der Seite, auf die Kante gekippt: Die Diagonale d des Rechtecks 2.30 m mal 0.60 m steht vertikal', 240, 205,
                 strecke(15, u, 225, u, farbe=ACHSE, dicke=1.4), vieleck(p, fuellung=HELL), strecke(*p[0], *p[2], farbe=PUNKT, art='5 4'),
                 schrift(p[0][0] + 8, 105, 'd', farbe=PUNKT, anker='start'), schrift(48, 98, '2.30 m', anker='end'),
                 schrift(p[1][0] - 18, u + 16, '0.60 m'))


def _radiant():
    x, y, r = 110, 118, 95
    p = _punkte((x, y), r, [(1, 0), (cos(radians(60)), sin(radians(60)))])
    return figur('Kreis mit gleichseitigem Dreieck zum Winkel 60 Grad: Die Sehne ist so lang wie der Radius, der Bogen ist länger', 230, 140,
                 bogen(x, y, r, 0, 180, farbe=ACHSE, dicke=1.2), bogen(x, y, r, 0, 60, farbe=PUNKT, dicke=3),
                 vieleck([(x, y), *p], fuellung=HELL), bogen(x, y, 22, 0, 60),
                 schrift(x + 34, y - 14, '60°', farbe=PUNKT), schrift(x + 50, y + 16, 'r'), schrift(x + 12, y - 50, 'r'), schrift(x + 62, y - 36, 'r'))


def _zwei_kreise():
    r, a = 62, 38                                                  # Mittelpunkte 76 px auseinander
    h = sqrt(r * r - a * a)
    x, y = 125, 80
    pt = [(x - a, y, 'A', -11, 4), (x + a, y, 'B', 11, 4), (x, y - h, 'C', 0, -9), (x, y + h, 'D', 0, 17)]
    return figur('Zwei gleich grosse Kreise um A und B schneiden sich in C und D', 250, 160,
                 kreis(x - a, y, r), kreis(x + a, y, r),
                 *[kreis(p, q, 3, farbe=PUNKT, fuellung=PUNKT) + schrift(p + dx, q + dy, n, farbe=PUNKT) for p, q, n, dx, dy in pt])


def _trapez():
    A, B, C, D = _punkte((40, 140), 20, [(0, 0), (10, 0), (6, 6), (2, 6)])
    M, N = _punkte((40, 140), 20, [(1, 3), (8, 3)])
    return figur('Trapez mit den Parallelen 10 cm und 4 cm, der Höhe 6 cm und der Mittellinie m', 280, 162,
                 vieleck([A, B, C, D]), strecke(*M, *N, farbe=PUNKT), strecke(D[0], D[1], D[0], A[1], farbe=ACHSE, dicke=1.3, art='5 4'),
                 rechter_winkel(D[0], A[1], (1, 0), (0, -1)),
                 schrift(140, 157, '10 cm'), schrift(120, 14, '4 cm'), schrift(D[0] + 6, 116, '6 cm', anker='start'), schrift(150, 74, 'm', farbe=PUNKT))


def _platte():
    x, y, r = 105, 105, 90
    a, b = _punkte((x, y), r, [(cos(radians(45)), sin(radians(45))), (cos(radians(135)), sin(radians(135)))])
    return figur('Runde Platte mit Radius 40 cm; zum Schnitt gehört am Mittelpunkt der Winkel 90 Grad, das abgesägte Stück liegt oben', 210, 210,
                 f'<path d="M{a[0]:.1f} {a[1]:.1f}A{r} {r} 0 0 0 {b[0]:.1f} {b[1]:.1f}Z" fill="#f6e0cd"/>',
                 kreis(x, y, r), strecke(*a, *b, farbe=PUNKT), strecke(x, y, *a), strecke(x, y, *b), kreis(x, y, 2.5, fuellung=KURVE),
                 bogen(x, y, 22, 45, 135), schrift(x, y - 27, '90°', farbe=PUNKT), schrift(x, y + 17, 'M'),
                 schrift(x + 42, y - 22, '40 cm', anker='start'))


def _scherbe():
    e, x, y = 8, 125, 82
    a, b = (x - 12 * e, y), (x + 12 * e, y)
    r = 15 * e
    zacken = [(196, 100), (170, 91), (140, 112), (104, 96), (70, 106), (44, 90)]
    d = f'M{a[0]} {a[1]}A{r} {r} 0 0 1 {b[0]} {b[1]}L' + 'L'.join(f'{p} {q}' for p, q in zacken) + 'Z'
    return figur('Tellerscherbe: Sehne AB von 24 cm am Tellerrand, der Rand liegt in der Mitte 6 cm über der Sehne', 250, 122,
                 f'<path d="{d}" fill="{HELL}" stroke="{KURVE}" stroke-width="2" stroke-linejoin="round"/>',
                 strecke(*a, *b, farbe=PUNKT), strecke(x, y, x, y - 6 * e, farbe=PUNKT, art='4 3'), rechter_winkel(x, y, (-1, 0), (0, -1)),
                 schrift(a[0] - 12, y + 4, 'A'), schrift(b[0] + 12, y + 4, 'B'), schrift(x + 6, y - 20, '6 cm', farbe=PUNKT, anker='start'),
                 schrift(x - 48, y - 6, '24 cm', farbe=PUNKT))


def _parallele():
    k = 2 / 3
    cx = sqrt(9 ** 2 - 7.5 ** 2)
    A, B, C = (0, 0), (12, 0), (cx, 7.5)
    D, E = [(cx + k * (p[0] - cx), 7.5 + k * (p[1] - 7.5)) for p in (A, B)]
    P = _punkte((22, 172), 20, [A, B, C, D, E])
    return figur('Dreieck ABC mit D auf AC und E auf BC, DE parallel zu AB; CD 6 cm, DA 3 cm, DE 8 cm', 285, 192,
                 vieleck([P[3], P[4], P[2]], fuellung=HELL, dicke=1), vieleck(P[:3]), strecke(*P[3], *P[4], farbe=PUNKT),
                 schrift(P[0][0] - 10, P[0][1] + 6, 'A'), schrift(P[1][0] + 10, P[1][1] + 6, 'B'), schrift(P[2][0], P[2][1] - 6, 'C'),
                 schrift(P[3][0] - 10, P[3][1] + 2, 'D'), schrift(P[4][0] + 11, P[4][1] + 2, 'E'),
                 schrift(78, 66, '6 cm', anker='end'), schrift(32, 143, '3 cm', anker='end'),
                 schrift((P[3][0] + P[4][0]) / 2, P[3][1] - 6, '8 cm', farbe=PUNKT))


def _giebel():
    A, B, C = _punkte((12, 100), 20, [(0, 0), (12, 0), (6, 4)])
    q = _punkte((12, 100), 20, [(4.5, 0), (7.5, 0), (7.5, 3), (4.5, 3)])
    return figur('Giebel als gleichschenkliges Dreieck, 12 m breit und 4 m hoch, mit einem quadratischen Fenster der Kantenlänge x', 300, 128,
                 vieleck([A, B, C]), vieleck(q, farbe=PUNKT, fuellung='#f6e0cd'),
                 strecke(*C, 270, C[1], farbe=ACHSE, dicke=1.2, art='4 3'), strecke(264, C[1], 264, A[1], farbe=ACHSE, dicke=1.2),
                 strecke(B[0], B[1], 270, B[1], farbe=ACHSE, dicke=1.2, art='4 3'),
                 schrift(132, 120, '12 m'), schrift(270, 64, '4 m', anker='start'), schrift(q[0][0] - 9, 74, 'x', farbe=PUNKT))


def _noel():
    A, B, C = _punkte((24, 145), 20, [(0, 0), (9, 0), (9 * sin(radians(75)) / sin(radians(65)) * cos(radians(40)),
                                                      9 * sin(radians(75)) / sin(radians(65)) * sin(radians(40)))])
    return figur('Dreieck ABC mit Alpha 40 Grad bei A, Beta 75 Grad bei B, Seite c 9 cm und gesuchter Seite a', 235, 170,
                 vieleck([A, B, C]), bogen(*A, 34, 0, 40), bogen(*B, 24, 105, 180),
                 schrift(A[0] + 48, A[1] - 10, '40°', farbe=PUNKT), schrift(B[0] - 32, B[1] - 14, '75°', farbe=PUNKT, anker='end'),
                 schrift(114, 163, 'c = 9 cm'), schrift(199, 86, 'a', anker='start'),
                 schrift(A[0] - 11, A[1] + 5, 'A'), schrift(B[0] + 11, B[1] + 5, 'B'), schrift(C[0], C[1] - 7, 'C'))


def _hang():
    e, x, y = 7, 140, 172
    c, s = cos(radians(12)), sin(radians(12))
    p, q = (x - 15 * e * c, y + 15 * e * s), (x + 15 * e * c, y - 15 * e * s)
    o = (x, y - 20 * e)
    l, m = (x - 128 * c, y + 128 * s), (x + 128 * c, y - 128 * s)
    return figur('Vertikaler Mast von 20 m auf einem Hang mit 12 Grad Steigung, Seile zu den Punkten P und Q je 15 m vom Mastfuss entfernt', 285, 218,
                 strecke(*l, *m, farbe=ACHSE), strecke(x, y, x + 128, y, farbe=ACHSE, dicke=1.2, art='4 3'),
                 bogen(x, y, 84, 0, 12), schrift(x + 101, y - 5, '12°', farbe=PUNKT),
                 strecke(x, y, *o, dicke=3), strecke(*p, *o, farbe=PUNKT), strecke(*q, *o, farbe=PUNKT),
                 kreis(*p, 3, fuellung=KURVE), kreis(*q, 3, fuellung=KURVE), kreis(x, y, 3, fuellung=KURVE), kreis(*o, 3, fuellung=KURVE),
                 schrift(x + 5, 116, '20 m', anker='start'), schrift(x, o[1] - 8, 'S'), schrift(x + 3, y + 17, 'F'),
                 schrift(p[0] - 4, p[1] - 9, 'P', anker='end'), schrift(q[0] + 4, q[1] - 8, 'Q', anker='start'),
                 schrift(x - 46, y + 28, '15 m'), schrift(x + 52, y - 19, '15 m'))


def _abc(X, Y, r):
    x, y, t = cos(radians(140)), sin(radians(140)), tan(radians(140))
    return (strecke(X(x), Y(y), X(1), Y(t), farbe=ACHSE, dicke=1.2, art='5 4') + strecke(X(1), Y(1.15), X(1), Y(-1.15), farbe=ACHSE, dicke=1.2)
            + strecke(X(x), Y(0), X(x), Y(y), farbe='#1f6b3a', dicke=3) + strecke(X(0), Y(0), X(x), Y(0), farbe='#1f6b3a', dicke=3)
            + strecke(X(1), Y(0), X(1), Y(t), farbe='#1f6b3a', dicke=3)
            + schrift(X(x) + 9, Y(y / 2) + 4, 'a', farbe='#1f6b3a') + schrift(X(x / 2), Y(0) + 16, 'b', farbe='#1f6b3a')
            + schrift(X(1) + 11, Y(t / 2) + 4, 'c', farbe='#1f6b3a') + schrift(X(1) + 5, Y(1.04), 'x = 1', groesse=11, anker='start'))


def _hoehe(c, name):
    """Horizontale y = c mit Beschriftung."""
    def f(X, Y, r):
        return strecke(X(-1.2), Y(c), X(1.2), Y(c), farbe='#1f6b3a', dicke=1.6, art='6 4') + schrift(X(1.24), Y(c) + 4, name, farbe='#1f6b3a', anker='start')
    return f


def _senkrechte(c, name):
    def f(X, Y, r):
        return strecke(X(c), Y(1.2), X(c), Y(-1.2), farbe='#1f6b3a', dicke=1.6, art='6 4') + schrift(X(c), Y(-1.2) + 13, name, farbe='#1f6b3a')
    return f


def _name(x, y, text):
    return lambda X, Y, r: schrift(X(x), Y(y), text, farbe=PUNKT)


def _windrad():
    e, x, y, r = 1.4, 120, 85, 63                                  # 1.4 px je Meter
    ecken = [(x + r * cos(radians(w)), y - r * sin(radians(w))) for w in (25, 145, 265)]
    u = y + 90 * e
    return figur('Windrad mit Nabe 90 m über dem Boden und 45 m langen Rotorblättern; der Winkel Phi wird ab der Horizontalen gemessen', 250, 228,
                 strecke(20, u, 230, u, farbe=ACHSE, dicke=1.4), strecke(x, y, x, u, farbe=ACHSE, dicke=3),
                 kreis(x, y, r, dicke=1.2, art='4 4'), strecke(x, y, x + r + 14, y, farbe=ACHSE, dicke=1.2, art='4 3'),
                 *[strecke(x, y, *p, dicke=3) for p in ecken], kreis(x, y, 4, fuellung=KURVE), bogen(x, y, 34, 0, 25),
                 schrift(x + 44, y - 5, 'φ', farbe=PUNKT), schrift(x + 24, y - 24, '45 m'), schrift(x + 8, u - 36, '90 m', anker='start'))


TEIL = [
 dict(nr='5.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 5.1-1 Skizze und Plausibilität ───────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 3', L1 + '#k3'), ('Kapitel 4', L1 + '#k4')],
    clips=[('Von der Aufgabe zur Skizze', CL + 'g5-1-anim-skizze'),
           ('Hypotenuse: immer zwischen zwei Schranken', CL + 'g5-1-anim-pythagoras')],
    themenseite=[('Skizzieren als Arbeitsablauf', T1 + '#theorie'), ('Plausibilität abschätzen', T1 + '#plausi-widget')]),
   lernpfad=[('Lernpfad', 'lernpfade/geometrie-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/geometrie-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 3b bis 3e im Leitprogramm', L1 + '#k3'), ('Aufgaben 4a bis 4e im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L1 + '#k3'), ('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Baumhöhe messen', T3 + '#anim-baumhoehe'),
                ('Skizzieren im Raum: das Schrägbild', 'schwerpunkt/s4-1-grundlagen.html#anim-schraegbild')],
   verbindet=[('g5.2-2', 'Längen mit Pythagoras berechnen')],
   stufen=[
    (r'Ich kann prüfen, ob eine Skizze zur Aufgabe passt, und ein Resultat mit Schranken beurteilen.',
     r'Ein Seil ist straff vom Dachrand eines 20 m hohen Hauses zur Spitze eines 8 m hohen Mastes gespannt. Haus und Mast stehen 35 m auseinander auf ebenem Boden. Emil zeichnet diese Skizze und erhält \(s \approx 40.3\;\text{m}\). Was ist an der Skizze falsch? Zeichne sie richtig und berechne die Seillänge. Hätte eine Abschätzung den Fehler gezeigt?'
     + _emil(),
     r'<p>In Emils Skizze endet das Seil am Boden. In Wirklichkeit endet es an der Mastspitze, also 8 m höher. Die vertikale Kathete ist nur der Höhenunterschied \(20\;\text{m} - 8\;\text{m} = 12\;\text{m}\).</p>'
     + _emil_richtig()
     + r'\[ s = \sqrt{35^2 + 12^2} \]\[ s = \sqrt{1369} = 37 \]<p>Das Seil ist 37 m lang.</p><p>Abschätzung an der richtigen Skizze: Die Hypotenuse ist länger als 35 m und kürzer als \(35 + 12 = 47\;\text{m}\). Auch 40.3 m liegt dazwischen. Die Abschätzung findet grobe Fehler, aber nicht jeden. Darum muss auch die Skizze stimmen.</p>'),
    (r'Ich kann aus einem Text eine Skizze zeichnen, damit rechnen und das Resultat abschätzen.',
     r'Eine Schaukel hängt an 2.6 m langen Ketten, die Aufhängung ist 3 m über dem Boden. Am Umkehrpunkt ist der Sitz horizontal gemessen 1 m von der Mitte entfernt. Zeichne eine Skizze und berechne, wie hoch der Sitz dort über dem Boden ist. Prüfe mit der Skizze, ob das Resultat plausibel ist.',
     r'<p><strong>Ansatz:</strong> Kette, Vertikale durch die Aufhängung und horizontaler Abstand bilden ein rechtwinkliges Dreieck. Die Kette ist die Hypotenuse.</p>'
     + _schaukel()
     + r'\[ a = \sqrt{2.6^2 - 1^2} \]\[ a = \sqrt{5.76} = 2.4 \]\[ h = 3 - 2.4 = 0.6 \]<p>Der Sitz ist 0.6 m über dem Boden.</p><p>Plausibel: Ganz unten ist der Sitz \(3 - 2.6 = 0.4\;\text{m}\) über dem Boden, am Umkehrpunkt muss er höher sein. Weil er nur wenig zur Seite schwingt, ist er nur wenig höher.</p>'),
    (r'Ich kann in einer neuen Situation die entscheidende Skizze selbst finden und das Resultat damit beurteilen.',
     r'Ein Schrank ist 2.30 m hoch und 0.60 m tief. Er liegt auf der Rückseite und soll in einem 2.35 m hohen Zimmer aufgestellt werden, indem man ihn über die untere Kante kippt. Skizziere den heikelsten Moment von der Seite. Geht es? Wie hoch darf ein 0.60 m tiefer Schrank höchstens sein? Beurteile beide Resultate mit deiner Skizze.',
     r'<p>Von der Seite ist der Schrank ein Rechteck. Beim Kippen ist er am höchsten, wenn die Diagonale vertikal steht.</p>'
     + _schrank()
     + r'<p><strong>Ansatz:</strong> Die Diagonale \(d\) mit der Zimmerhöhe vergleichen.</p>\[ d = \sqrt{2.30^2 + 0.60^2} \]\[ d = \sqrt{5.65} \approx 2.377 \]<p>Es geht nicht: Die Diagonale ist knapp 3 cm länger als die Zimmerhöhe von 2.35 m.</p><p>Für die grösste Höhe \(x\) ist die Diagonale genau 2.35 m:</p>\[ x = \sqrt{2.35^2 - 0.60^2} \]\[ x = \sqrt{5.1625} \approx 2.272 \]<p>Der Schrank darf höchstens etwa 2.27 m hoch sein.</p><p>Beides ist plausibel: Die Diagonale muss länger als 2.30 m und kürzer als \(2.30 + 0.60 = 2.90\;\text{m}\) sein. Der erlaubte Schrank muss niedriger sein als das Zimmer, aber nur wenig, weil er schmal ist.</p>'),
   ]),

  # ── 5.1-2 Grad und Radiant ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Grad und Bogenmass', PEK)],
    leitprogramm=[('Kapitel 2', L1 + '#k2')],
    clips=[('Grad und Radiant: zwei Skalen', CL + 'g5-1-anim-visualisierer'),
           ('Umrechnen und kürzen', CL + 'g5-1-anim-zufallswinkel')],
    themenseite=[('Grad und Radiant am Kreis', T1 + '#darstellungen'), ('Definition Radiant', T1 + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/geometrie-grundlagen.html#k2'), ('Anwendungen', 'lernpfade/geometrie-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L1 + '#k2')],
   automatisieren=[('Einheitskreistrainer: Umrechnen', EKT + 'umrechnen'), ('Umrechnungstrainer der Themenseite', T1 + '#trainer')],
   verknuepfen=[('Kreissektor', T2C + '#anim-kreissektor'),
                ('Sinusfunktion am Einheitskreis', S35 + '#anim-einheitskreis')],
   verbindet=[('g5.2-2', 'Kreisbogen berechnen')],
   stufen=[
    (r'Ich kann erklären, was ein Winkel von 1 rad bedeutet.',
     r'Erkläre mit einer Skizze, was ein Winkel von \(1\;\text{rad}\) ist. Begründe damit ohne Umrechnung, warum er etwas kleiner als \(60°\) ist. Warum spielt der Radius keine Rolle?',
     r'<p>Bei \(1\;\text{rad}\) ist der Kreisbogen genau so lang wie der Radius.</p><p>Bei \(60°\) bilden zwei Radien und die Sehne ein gleichseitiges Dreieck, die Sehne ist also so lang wie der Radius.</p>'
     + _radiant()
     + r'<p>Der Bogen ist länger als die gerade Sehne. Bei \(60°\) ist er also schon etwas länger als der Radius. Damit er genau so lang ist, muss der Winkel etwas kleiner sein.</p><p>Bei einem doppelt so grossen Radius ist auch der Bogen doppelt so lang. Das Verhältnis von Bogen zu Radius bleibt gleich.</p>'),
    (r'Ich kann in Grad und in Radiant rechnen und umrechnen.',
     r'In einem Dreieck ist \(\alpha = 50°\) und \(\beta = \dfrac{7\pi}{18}\). Berechne \(\gamma\) zweimal: einmal ganz in Grad und einmal ganz in Radiant, als Bruchteil von \(\pi\). Zeige, dass beide Resultate denselben Winkel angeben.',
     r'<p><strong>Ansatz:</strong> Die Winkelsumme ist \(180°\) oder \(\pi\).</p><p>In Grad:</p>\[ \beta = \frac{7 \cdot 180°}{18} = 70° \]\[ \gamma = 180° - 50° - 70° = 60° \]<p>In Radiant:</p>\[ \alpha = 50° \cdot \frac{\pi}{180°} = \frac{5\pi}{18} \]\[ \gamma = \pi - \frac{5\pi}{18} - \frac{7\pi}{18} = \frac{6\pi}{18} = \frac{\pi}{3} \]<p>Vergleich: \(\dfrac{\pi}{3} = \dfrac{180°}{3} = 60°\) ✓</p>'),
    (r'Ich kann das passende Winkelmass wählen und in einer Anwendung damit rechnen.',
     r'Ein Velorad mit dem Radius 35 cm rollt 2.10 m weit, ohne zu rutschen. Um welchen Winkel dreht es sich? Gib ihn in Radiant und in Grad an. Wie weit rollt das Rad, wenn es sich um \(150°\) dreht? Welches Winkelmass macht die Rechnung einfacher, und warum?',
     r'<p><strong>Ansatz:</strong> Der abgerollte Weg ist so lang wie der Kreisbogen. In Radiant ist der Winkel Bogen durch Radius.</p>\[ \varphi = \frac{210\;\text{cm}}{35\;\text{cm}} = 6\;\text{rad} \]\[ \varphi = 6 \cdot \frac{180°}{\pi} \approx 343.8° \]<p>Das ist fast eine ganze Umdrehung.</p><p>Für \(150°\) zuerst in Radiant umrechnen, dann mal den Radius:</p>\[ 150° = \frac{5\pi}{6} \approx 2.618\;\text{rad} \]\[ b = 35\;\text{cm} \cdot \frac{5\pi}{6} \approx 91.6\;\text{cm} \]<p>Radiant ist hier einfacher: Der Bogen ist direkt Radius mal Winkel. In Grad braucht es zusätzlich den Anteil am ganzen Umfang.</p>'),
   ]),
 ]),

 dict(nr='5.2', titel='Planimetrie', seite=T2A, kompetenzen=[

  # ── 5.2-1 Objekte beschreiben ────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Besondere Linien im Dreieck', PLANI + '4'), ('Flächen der Vierecke', PLANI + '6')],
    leitprogramm=[('Dreiecke, Kapitel 2', LD + '#k2'), ('Vierecke, Kapitel 1', LV + '#k1'), ('Kreis, Kapitel 1', LK + '#k1')],
    clips=[('Die Familie der Vierecke', CL + 'g5-2b-lp-familie'),
           ('Spezielle Dreiecke', CL + 'g5-2a-anim-spezielle-dreiecke')],
    themenseite=[('Spezielle Dreiecke', T2A + '#typen'), ('Hierarchie der Vierecke', T2B + '#typen'),
                 ('Kreis und Geraden', T2C + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/planimetrie.html#k1'), ('Anwendungen', 'lernpfade/planimetrie.html#anwendungen')],
   uebergang=[('Vierecke: Aufgaben 1a bis 1f', LV + '#k1'), ('Kreis: Aufgaben 1a bis 1g', LK + '#k1')],
   automatisieren=[('Winkeltrainer: Vielecke', WZ + 'winkeltrainer.html#thema=vieleck'),
                   ('Kongruenztrainer', WZ + 'kongruenztrainer.html#thema=eindeutig')],
   verknuepfen=[('Vierecksfamilie erkunden', T2B + '#anim-familie'),
                ('Sehnen- und Tangentenviereck', T2B + '#anim-sehnen-tangenten')],
   verbindet=[('g5.2-2', 'Längen berechnen')],
   stufen=[
    (r'Ich kann Vierecksarten an ihren Eigenschaften unterscheiden.',
     r'Du hast vier Stäbe, zwei zu 6 cm und zwei zu 9 cm. Sie werden an den Enden beweglich zu einem Viereck ohne einspringende Ecke verbunden. Welche Art Viereck entsteht, wenn die gleich langen Stäbe einander gegenüber liegen, welche, wenn sie nebeneinander liegen? Nenne zu jeder Art zwei Eigenschaften, die beim Verformen erhalten bleiben. Warum entsteht nie ein Rhombus?',
     r'<p><strong>Gegenüber:</strong> Es entsteht ein Parallelogramm. Gegenüberliegende Seiten bleiben parallel, gegenüberliegende Winkel gleich gross, und die Diagonalen halbieren einander. Mit einem rechten Winkel ist es ein Rechteck.</p><p><strong>Nebeneinander:</strong> Es entsteht ein Drachen. Eine Diagonale bleibt Symmetrieachse, und die Diagonalen stehen senkrecht aufeinander.</p><p>Je zwei Eigenschaften genügen. Beim Verformen ändern sich dagegen die Winkel und der Flächeninhalt.</p><p>Ein Rhombus hat vier gleich lange Seiten. Hier sind die Seiten verschieden lang, also ist keiner möglich.</p>'),
    (r'Ich kann eine gegebene Figur vollständig beschreiben und richtig benennen.',
     r'Beschreibe das Viereck \(ABCD\): Wie lang sind die Seiten? Welche sind parallel? Wie liegen die Diagonalen zueinander? Welche Symmetrien gibt es? Wie heisst das Viereck, und warum ist es kein Quadrat?'
     + bild('Viereck mit den Ecken A(1 | 1), B(6 | 1), C(9 | 5) und D(4 | 5)', (0, 10, 0, 6),
            [(lambda x: 1, 1, 6), (lambda x: 5, 4, 9), (lambda x: 4 / 3 * (x - 1) + 1, 1, 4), (lambda x: 4 / 3 * (x - 6) + 1, 6, 9)],
            [(1, 1, 'A', -10, 14), (6, 1, 'B', 4, 14), (9, 5, 'C', 6, -5), (4, 5, 'D', -12, -5)], einheit=(24, 24)),
     r'<p>\(AB\) und \(DC\) sind 5 Einheiten lang. \(AD\) und \(BC\) gehen je drei nach rechts und vier hinauf:</p>\[ \sqrt{3^2 + 4^2} = 5 \]<p>Alle vier Seiten sind gleich lang, gegenüberliegende sind parallel. Das Viereck ist ein <strong>Rhombus</strong>.</p><p>Die Diagonalen halbieren einander im Punkt \((5 \mid 3)\) und stehen senkrecht aufeinander. Beide sind Symmetrieachsen, und \((5 \mid 3)\) ist Symmetriezentrum.</p><p>Ein Quadrat ist es nicht: \(AB\) ist horizontal, \(AD\) aber nicht senkrecht dazu. Auch die Diagonalen sind verschieden lang: \(\overline{AC} = \sqrt{8^2 + 4^2} \approx 8.94\) und \(\overline{BD} = \sqrt{2^2 + 4^2} \approx 4.47\).</p>'),
    (r'Ich kann Figuren aus ihrer Entstehung erkennen und die Bedingung für Spezialfälle nennen.',
     r'Zwei Kreise mit demselben Radius \(r\) und den Mittelpunkten \(A\) und \(B\) schneiden sich in \(C\) und \(D\). Was für ein Viereck ist \(ADBC\), und welche besondere Linie zur Strecke \(AB\) ist die Gerade \(CD\)? Begründe. Was für ein Dreieck ist \(ABC\), wenn \(\overline{AB} = r\) ist? Wie lang muss \(AB\) sein, damit das Viereck ein Quadrat ist?'
     + _zwei_kreise(),
     r'<p>Die vier Seiten \(AC\), \(CB\), \(BD\) und \(DA\) sind alle Radien, also gleich lang. Das Viereck ist ein <strong>Rhombus</strong>.</p><p>\(C\) und \(D\) sind je gleich weit von \(A\) und \(B\) entfernt. Darum ist \(CD\) die <strong>Mittelsenkrechte</strong> von \(AB\).</p><p>Für \(\overline{AB} = r\) sind im Dreieck \(ABC\) alle drei Seiten gleich \(r\): Es ist gleichseitig.</p><p>Ein Quadrat ist es, wenn bei \(C\) ein rechter Winkel liegt. Dann ist \(AB\) die Hypotenuse mit den Katheten \(r\):</p>\[ \overline{AB} = \sqrt{r^2 + r^2} = \sqrt{2} \cdot r \]'),
   ]),

  # ── 5.2-2 Elemente berechnen ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Kreisteile', PLANI + '10'), ('Besondere Linien im Dreieck', PLANI + '4')],
    leitprogramm=[('Dreiecke, Kapitel 2 bis 4', LD + '#k2'), ('Vierecke, Kapitel 2 bis 4', LV + '#k2'),
                  ('Kreis, Kapitel 2 bis 4', LK + '#k2')],
    clips=[('Höhen, Mittelsenkrechten und mehr', CL + 'g5-2a-lp-elemente'),
           ('Kreissegment und Kreisring', CL + 'g5-2c-lp-segment')],
    themenseite=[('Elemente des Dreiecks', T2A + '#anim-dreieckselemente'), ('Flächen der Vierecke', T2B + '#theorie'),
                 ('Kreis und Kreisteile', T2C + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/planimetrie.html#k2'), ('Anwendungen', 'lernpfade/planimetrie.html#anwendungen')],
   uebergang=[('Dreiecke: Aufgaben 2a bis 2e', LD + '#k2'), ('Vierecke: Aufgaben 3a bis 3e', LV + '#k3'),
              ('Kreis: Aufgaben 4a bis 4e', LK + '#k4')],
   automatisieren=[('Winkeltrainer: Dreieck', WZ + 'winkeltrainer.html#thema=dreieck'),
                   ('Winkeltrainer: Kreis', WZ + 'winkeltrainer.html#thema=kreis'),
                   ('Kreis: Zufallsübungen zu Kapitel 3', LK + '#k3')],
   verknuepfen=[('Gleichung der Mittelsenkrechten', 'grundlagen/g3-2-lineare-funktionen.html#gleichung-aufstellen'),
                ('Zylinder mit Netz', 'schwerpunkt/s4-2a-prismen-zylinder.html#anim-zylinder')],
   stufen=[
    (r'Ich kann begründen, was eine besondere Linie in einer Figur teilt und was nicht.',
     r'Die Mittellinie \(m\) teilt das Trapez in zwei Teile mit gleicher Höhe. Mia sagt: «Dann sind auch die beiden Flächen gleich gross.» Begründe zuerst ohne Rechnung, warum das nicht stimmt. Berechne dann \(m\) und die beiden Flächen und kontrolliere mit der Fläche des ganzen Trapezes.'
     + _trapez(),
     r'<p>Beide Teile sind gleich hoch, aber der untere ist überall breiter als der obere. Darum ist die untere Fläche grösser.</p>\[ m = \frac{10 + 4}{2} = 7 \]<p>Jeder Teil ist selbst ein Trapez mit der Höhe 3 cm:</p>\[ A_\text{unten} = \frac{10 + 7}{2} \cdot 3 = 25.5 \]\[ A_\text{oben} = \frac{7 + 4}{2} \cdot 3 = 16.5 \]<p>Die Mittellinie ist 7 cm lang, die Flächen messen \(25.5\;\text{cm}^2\) und \(16.5\;\text{cm}^2\).</p><p>Kontrolle: \(25.5 + 16.5 = 42\) und \(m \cdot h = 7 \cdot 6 = 42\) ✓</p>'),
    (r'Ich kann Sehne, Abstand, Sektor und Segment berechnen.',
     r'Von einer runden Tischplatte mit dem Radius 40 cm wird mit einem geraden Schnitt ein Stück abgesägt, damit der Tisch an die Wand passt. Zum Schnitt gehört der Zentriwinkel \(90°\). Berechne die Länge des Schnitts, seinen Abstand vom Mittelpunkt \(M\) und den Flächeninhalt des abgesägten Stücks.'
     + _platte(),
     r'<p><strong>Ansatz:</strong> Die zwei Radien und die Sehne \(s\) bilden ein halbes Quadrat. Das abgesägte Stück ist ein Segment: Sektor minus Dreieck.</p>\[ s = \sqrt{40^2 + 40^2} \approx 56.57 \]<p>Der Abstand ist die Höhe dieses gleichschenklig-rechtwinkligen Dreiecks, also halb so lang wie die Sehne:</p>\[ a = \frac{s}{2} \approx 28.28 \]\[ A_\text{Sektor} = \frac{1}{4} \cdot \pi \cdot 40^2 \approx 1256.64 \]\[ A_\text{Dreieck} = \frac{40 \cdot 40}{2} = 800 \]\[ A = 1256.64 - 800 = 456.64 \]<p>Der Schnitt ist etwa 56.6 cm lang und 28.3 cm vom Mittelpunkt entfernt. Das abgesägte Stück misst etwa \(457\;\text{cm}^2\).</p>'),
    (r'Ich kann aus wenigen Angaben rückwärts auf den Kreis schliessen.',
     r'Von einem runden Teller ist nur eine Scherbe erhalten. Zwei Punkte \(A\) und \(B\) auf dem Rand sind 24 cm voneinander entfernt. In der Mitte der Sehne \(AB\) liegt der Rand 6 cm über der Sehne. Auf welcher Linie liegt der Mittelpunkt des Tellers, und warum? Berechne den Durchmesser des Tellers.'
     + _scherbe(),
     r'<p>Der Mittelpunkt \(M\) ist von \(A\) und \(B\) gleich weit entfernt. Er liegt also auf der Mittelsenkrechten von \(AB\).</p><p><strong>Ansatz:</strong> Die halbe Sehne (12 cm), der Abstand der Sehne von \(M\) und der Radius nach \(A\) bilden ein rechtwinkliges Dreieck. Der Abstand ist \(r - 6\).</p>\[ r^2 = 12^2 + (r - 6)^2 \]\[ r^2 = 144 + r^2 - 12r + 36 \]\[ 12r = 180 \]\[ r = 15 \]<p>Der Teller hatte einen Durchmesser von 30 cm. Kontrolle: \(12^2 + 9^2 = 225 = 15^2\) ✓</p>'),
   ]),

  # ── 5.2-3 Ähnlichkeit in der Ebene ───────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Streckung und Ähnlichkeit', PLANI + '11'), ('Strahlensätze', PLANI + '12')],
    leitprogramm=[('Ähnlichkeit, Kapitel 1', LA + '#k1'), ('Ähnlichkeit, Kapitel 2', LA + '#k2'),
                  ('Ähnlichkeit, Kapitel 3', LA + '#k3'), ('Ähnlichkeit, Kapitel 4', LA + '#k4')],
    clips=[('Die Strahlensätze', CL + 'g5-2d-lp-strahlensaetze'),
           ('Ähnliche Figuren', CL + 'g5-2d-lp-figuren')],
    themenseite=[('Strahlensätze', T2D + '#strahlensaetze'), ('Ähnliche Figuren', T2D + '#aehnlichkeit'),
                 ('Ähnlichkeitssätze', T2D + '#aehnlichkeitssaetze')]),
   lernpfad=[('Lernpfad', 'lernpfade/planimetrie.html#k3'), ('Anwendungen', 'lernpfade/planimetrie.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2f im Leitprogramm', LA + '#k2'), ('Aufgaben 3a bis 3e im Leitprogramm', LA + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', LA + '#k2'), ('Zufallsübungen zu Kapitel 3', LA + '#k3')],
   verknuepfen=[('Warum sin, cos und tan nur vom Winkel abhängen', T3 + '#anim-aehnlichkeit'),
                ('Ähnlichkeit im Raum', 'schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html#anim-aehnlichkeit')],
   stufen=[
    (r'Ich kann entscheiden, ob zwei Figuren ähnlich sind, und das begründen.',
     r'Ein Foto ist 10 cm breit und 15 cm hoch. Es wird so auf einen Karton geklebt, dass rundum ein Rand von 2 cm sichtbar bleibt. Sina sagt: «Rand überall gleich, also ist der Karton ähnlich zum Foto.» Stimmt das? Wie hoch müsste der Karton bei gleicher Breite sein, damit er ähnlich ist, und wie breit wäre dann der Rand oben und unten?',
     r'<p>Der Karton ist \(10 + 4 = 14\;\text{cm}\) breit und \(15 + 4 = 19\;\text{cm}\) hoch. Bei ähnlichen Rechtecken wären beide Seiten mit demselben Faktor gestreckt:</p>\[ \frac{14}{10} = 1.4 \]\[ \frac{19}{15} \approx 1.27 \]<p>Die Faktoren sind verschieden, also stimmt die Aussage nicht. Gleich viel <em>addieren</em> ist nicht dasselbe wie gleich stark <em>strecken</em>.</p><p>Ähnlich ist der Karton mit dem Faktor 1.4 in beiden Richtungen:</p>\[ 15\;\text{cm} \cdot 1.4 = 21\;\text{cm} \]<p>Er müsste 21 cm hoch sein. Oben und unten wäre der Rand dann \((21 - 15) : 2 = 3\;\text{cm}\) breit.</p>'),
    (r'Ich kann mit Ähnlichkeit Längen und Flächen berechnen.',
     r'Im Dreieck \(ABC\) ist \(DE\) parallel zu \(AB\). Es ist \(\overline{CD} = 6\;\text{cm}\), \(\overline{DA} = 3\;\text{cm}\) und \(\overline{DE} = 8\;\text{cm}\). Das Dreieck \(DEC\) hat den Flächeninhalt \(20\;\text{cm}^2\). Berechne \(\overline{AB}\) und den Flächeninhalt des Trapezes \(ABED\).'
     + _parallele(),
     r'<p><strong>Ansatz:</strong> Die Dreiecke \(DEC\) und \(ABC\) sind ähnlich. Der Streckfaktor vergleicht ganze Seiten ab \(C\), also \(\overline{CA}\) mit \(\overline{CD}\).</p>\[ k = \frac{6 + 3}{6} = 1.5 \]\[ \overline{AB} = 1.5 \cdot 8 = 12 \]<p>Flächen wachsen mit \(k^2\):</p>\[ A_{ABC} = 1.5^2 \cdot 20 = 45 \]\[ A_{ABED} = 45 - 20 = 25 \]<p>\(AB\) ist 12 cm lang, das Trapez misst \(25\;\text{cm}^2\).</p><p>Kontrolle: Das Dreieck \(DEC\) ist \(2 \cdot 20 : 8 = 5\;\text{cm}\) hoch, das Trapez halb so hoch. \(\frac{12 + 8}{2} \cdot 2.5 = 25\) ✓</p>'),
    (r'Ich kann ähnliche Dreiecke in einer Figur selbst finden und damit eine Gleichung aufstellen.',
     r'Eine Giebelwand ist ein gleichschenkliges Dreieck, 12 m breit und 4 m hoch. In der Mitte ist ein quadratisches Fenster geplant, das auf der Grundlinie steht und mit den oberen Ecken die Dachkanten berührt. Berechne die Kantenlänge \(x\). Welcher Anteil der Giebelwand ist Fenster?'
     + _giebel(),
     r'<p><strong>Ansatz:</strong> Das kleine Dreieck über dem Fenster ist ähnlich zum ganzen Giebel, weil seine Grundseite parallel ist. Es ist \(x\) breit und \(4 - x\) hoch.</p>\[ \frac{x}{12} = \frac{4 - x}{4} \]\[ 4x = 12 \cdot (4 - x) \]\[ 16x = 48 \]\[ x = 3 \]<p>Das Fenster ist 3 m breit und hoch. Kontrolle: Das Dreieck darüber ist 3 m breit und 1 m hoch, der Giebel 12 m und 4 m, beides im Verhältnis \(3 : 1\) ✓</p>\[ A_\text{Giebel} = \frac{12 \cdot 4}{2} = 24 \]\[ \frac{3^2}{24} = 0.375 \]<p>Das Fenster nimmt 37.5 % der Giebelwand ein.</p>'),
   ]),
 ]),

 dict(nr='5.3', titel='Trigonometrische Berechnungen', seite=T3, kompetenzen=[

  # ── 5.3-1 Berechnungen in Dreiecken ──────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Rechtwinkliges Dreieck', 'praesentationen/rechtwinkliges-dreieck.html'),
                   ('Sinussatz und Cosinussatz', 'praesentationen/sinussatz-cosinussatz.html')],
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2'), ('Kapitel 3', L3 + '#k3'),
                  ('Kapitel 4', L3 + '#k4'), ('Kapitel 5', L3 + '#k5')],
    clips=[('Welche Winkelfunktion passt?', CL + 'g5-3-welche-winkelfunktion'),
           ('Welcher Satz passt?', CL + 'g5-3-welcher-satz')],
    themenseite=[('Rechtwinkliges Dreieck', T3 + '#recht-dreieck'), ('Allgemeines Dreieck', T3 + '#schief-dreieck'),
                 ('Welcher Weg?', T3 + '#strategie')]),
   lernpfad=[('Lernpfad', 'lernpfade/trigonometrische-berechnungen.html#k1'), ('Anwendungen', 'lernpfade/trigonometrische-berechnungen.html#anwendungen')],
   uebergang=[('Rechtwinklig: Aufgaben 1a bis 1e', L3 + '#k1'), ('Sinussatz: Aufgaben 4a bis 4e', L3 + '#k4'),
              ('Cosinussatz: Aufgaben 5a bis 5e', L3 + '#k5')],
   automatisieren=[('Trainer: Sinussatz oder Cosinussatz?', WZ + 'kongruenztrainer.html#thema=satz'),
                   ('Zufallsübungen zu Kapitel 2', L3 + '#k2')],
   verknuepfen=[('Zwei Dreiecke aus denselben Angaben', T3 + '#anim-ssw'),
                ('Winkel im Raum', 'schwerpunkt/s4-1-grundlagen.html#anim-raumwinkel')],
   stufen=[
    (r'Ich kann begründen, welche Beziehung in welchem Dreieck gilt.',
     r'Noel berechnet die Seite \(a\) mit \(a = 9 \cdot \sin(40°) \approx 5.79\;\text{cm}\). Warum darf er hier nicht so rechnen? Berechne \(a\) richtig. Wie gross müsste \(\beta\) bei gleichem \(\alpha\) und \(c\) sein, damit Noels Rechnung stimmt?'
     + _noel(),
     r'<p>«Gegenkathete durch Hypotenuse» gilt nur im rechtwinkligen Dreieck. Hier ist \(\gamma = 180° - 40° - 75° = 65°\). Es gibt keinen rechten Winkel, und \(c\) ist keine Hypotenuse.</p><p><strong>Ansatz:</strong> Ein Paar aus Seite und Gegenwinkel ist bekannt (\(c\) und \(\gamma\)), also Sinussatz.</p>\[ \frac{a}{\sin(40°)} = \frac{9}{\sin(65°)} \]\[ a = \frac{9 \cdot \sin(40°)}{\sin(65°)} \approx 6.38 \]<p>Die Seite \(a\) misst etwa 6.38 cm.</p><p>Noels Rechnung stimmt, wenn \(\gamma = 90°\) ist, also für \(\beta = 180° - 40° - 90° = 50°\). Dann ist \(\sin(\gamma) = 1\), und aus dem Sinussatz wird genau seine Formel.</p>'),
    (r'Ich kann fehlende Seiten und Winkel im rechtwinkligen und im allgemeinen Dreieck berechnen.',
     r'(1) Ein gerades Förderband ist 14 m lang und steigt unter \(18°\) an. Welche Höhe überwindet es, und wie lang ist es horizontal gemessen?<br>(2) In einem Dreieck sind \(b = 11\;\text{cm}\), \(c = 7\;\text{cm}\) und \(\alpha = 64°\). Berechne \(a\) und \(\beta\).',
     r'<p><strong>(1) Ansatz:</strong> Rechtwinkliges Dreieck, das Band ist die Hypotenuse.</p>\[ h = 14 \cdot \sin(18°) \approx 4.33 \]\[ w = 14 \cdot \cos(18°) \approx 13.31 \]<p>Das Band überwindet 4.33 m und ist horizontal gemessen 13.31 m lang.</p><p><strong>(2) Ansatz:</strong> Zwei Seiten und der eingeschlossene Winkel, also Cosinussatz.</p>\[ a^2 = 11^2 + 7^2 - 2 \cdot 11 \cdot 7 \cdot \cos(64°) \]\[ a^2 \approx 102.49 \]\[ a \approx 10.12 \]<p>\(\beta\) ebenfalls mit dem Cosinussatz, das Resultat ist dann eindeutig:</p>\[ \cos(\beta) = \frac{a^2 + c^2 - b^2}{2ac} \approx 0.2151 \]\[ \beta \approx 77.6° \]<p>\(a\) misst 10.12 cm, \(\beta\) etwa \(77.6°\). Plausibel: Die längste Seite \(b\) liegt dem grössten Winkel gegenüber, denn \(\gamma \approx 38.4°\).</p>'),
    (r'Ich kann in einer Sachsituation das passende Dreieck finden, auch wenn der entscheidende Winkel nicht gegeben ist.',
     r'Auf einem Hang mit \(12°\) Steigung steht ein vertikaler Mast von 20 m Höhe. Von der Spitze \(S\) gehen zwei Seile zum Boden: eines zum Punkt \(P\), 15 m hangabwärts, und eines zum Punkt \(Q\), 15 m hangaufwärts, beides entlang des Hangs ab dem Mastfuss \(F\) gemessen. Berechne beide Seillängen. Vergleiche mit einem Mast auf ebenem Boden.'
     + _hang(),
     r'<p><strong>Ansatz:</strong> Zuerst die Winkel zwischen Mast und Hang, dann Cosinussatz. Mit der Horizontalen bildet der Mast \(90°\). Hangabwärts kommen \(12°\) dazu, hangaufwärts gehen \(12°\) weg.</p><p>Zu \(P\) mit \(90° + 12° = 102°\):</p>\[ p^2 = 20^2 + 15^2 - 2 \cdot 20 \cdot 15 \cdot \cos(102°) \]\[ p^2 \approx 749.75 \]\[ p \approx 27.4 \]<p>Zu \(Q\) mit \(90° - 12° = 78°\):</p>\[ q^2 = 20^2 + 15^2 - 2 \cdot 20 \cdot 15 \cdot \cos(78°) \]\[ q^2 \approx 500.25 \]\[ q \approx 22.4 \]<p>Die Seile sind 27.4 m und 22.4 m lang. Auf ebenem Boden wären beide \(\sqrt{20^2 + 15^2} = 25\;\text{m}\) lang. Hangabwärts braucht es mehr Seil, hangaufwärts weniger, das passt.</p>'),
   ]),
 ]),

 dict(nr='5.4', titel='Einheitskreis', seite=T4, kompetenzen=[

  # ── 5.4-1 Definition und Umkehrung erläutern ─────────────────
  dict(
   lernen=dict(
    praesentation=[('Einheitskreis', PEK)],
    leitprogramm=[('Kapitel 1', L4 + '#k1'), ('Kapitel 3', L4 + '#k3'), ('Kapitel 5', L4 + '#k5')],
    clips=[('Sinus und Cosinus am Einheitskreis', CL + 'g5-4-lp-sinus-cosinus'),
           ('Hauptwerte der Umkehrfunktionen', CL + 'g5-4-anim-hauptwerte')],
    themenseite=[('Definition am Einheitskreis', T4 + '#definition'), ('Tangens', T4 + '#tangens'), ('Umkehroperationen', T4 + '#umkehr')]),
   lernpfad=[('Lernpfad', 'lernpfade/einheitskreis.html#k1'), ('Anwendungen', 'lernpfade/einheitskreis.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', L4 + '#k1'), ('Aufgaben 5a bis 5d im Leitprogramm', L4 + '#k5')],
   automatisieren=[('Einheitskreistrainer: Umkehrung', EKT + 'umkehr'), ('Zufallsübungen zu Kapitel 5', L4 + '#k5')],
   verknuepfen=[('Kurs und Position eines Schiffs', T4 + '#anim-schiff'),
                ('Vom Einheitskreis zur Sinuskurve', S35 + '#anim-einheitskreis')],
   stufen=[
    (r'Ich kann Sinus, Cosinus und Tangens am Einheitskreis zeigen und ihr Vorzeichen erklären.',
     r'Zum Winkel \(\varphi = 140°\) gehört der Punkt \(P\) auf dem Einheitskreis. Die gestrichelte Gerade geht durch \(P\) und den Mittelpunkt. Welche der Strecken \(a\), \(b\) und \(c\) gehört zu \(\sin(\varphi)\), welche zu \(\cos(\varphi)\) und welche zu \(\tan(\varphi)\)? Erkläre an der Figur, welches Vorzeichen jeder Wert hat.'
     + einheitskreis('Einheitskreis mit dem Punkt P bei 140 Grad: Strecke a von der x-Achse zu P, Strecke b auf der x-Achse, Strecke c auf der Vertikalen x = 1',
                     _abc, radius(140, 'P', -10, -6), breit=250),
     r'<p>\(\sin(\varphi)\) ist die \(y\)-Koordinate von \(P\). Ihr Betrag ist die Strecke \(a\). \(P\) liegt über der \(x\)-Achse, also ist \(\sin(140°)\) positiv.</p><p>\(\cos(\varphi)\) ist die \(x\)-Koordinate von \(P\). Ihr Betrag ist die Strecke \(b\). \(P\) liegt links der \(y\)-Achse, also ist \(\cos(140°)\) negativ.</p><p>\(\tan(\varphi)\) liest man auf der Tangente \(x = 1\) ab, dort wo die Gerade durch \(P\) und den Mittelpunkt sie schneidet. Der Betrag ist die Strecke \(c\). Der Schnittpunkt liegt unter der \(x\)-Achse, also ist \(\tan(140°)\) negativ.</p><p>Das passt zu \(\tan(\varphi) = \dfrac{\sin(\varphi)}{\cos(\varphi)}\): positiv durch negativ gibt negativ.</p>'),
    (r'Ich kann die Umkehroperationen am Einheitskreis erläutern.',
     r'Der Rechner liefert \(\sin^{-1}(0.55) \approx 33.4°\) und \(\cos^{-1}(-0.35) \approx 110.5°\). Erläutere am Einheitskreis, was die beiden Eingaben suchen. Welcher zweite Winkel zwischen \(0°\) und \(360°\) hat jeweils denselben Sinus beziehungsweise Cosinus? Warum zeigt der Rechner nur einen Winkel an?',
     r'<p>\(\sin^{-1}(0.55)\) sucht einen Winkel, dessen Punkt auf dem Einheitskreis die Höhe \(y = 0.55\) hat. Auf dieser Höhe liegen zwei Punkte, spiegelbildlich zur \(y\)-Achse:</p>\[ 180° - 33.4° = 146.6° \]<p>\(\cos^{-1}(-0.35)\) sucht einen Winkel, dessen Punkt die \(x\)-Koordinate \(-0.35\) hat. Hier liegen die zwei Punkte spiegelbildlich zur \(x\)-Achse:</p>\[ 360° - 110.5° = 249.5° \]'
     + einheitskreis('Links und rechts je zwei Punkte: auf der Höhe 0.55 bei 33.4 und 146.6 Grad, auf der Vertikalen x = −0.35 bei 110.5 und 249.5 Grad',
                     _hoehe(0.55, 'y = 0.55'), _senkrechte(-0.35, 'x = −0.35'), radius(33.37, winkel=False), radius(146.63, winkel=False),
                     radius(110.49, winkel=False), radius(249.51, winkel=False), breit=278)
     + r'<p>Der Rechner kann nur ein Resultat anzeigen. Darum ist ein Bereich festgelegt, in dem jeder Wert genau einmal vorkommt: bei \(\sin^{-1}\) von \(-90°\) bis \(90°\), bei \(\cos^{-1}\) von \(0°\) bis \(180°\).</p>'),
    (r'Ich kann erklären, wann Umkehren wieder zum Ausgangswinkel führt.',
     r'Ada rechnet \(\sin(160°)\) und wendet auf das Resultat \(\sin^{-1}\) an. Der Rechner zeigt \(20°\) statt \(160°\). Erkläre am Einheitskreis, warum das kein Fehler ist. Was zeigt der Rechner ohne weitere Hilfe bei \(\cos^{-1}(\cos(250°))\), was bei \(\tan^{-1}(\tan(250°))\)? Für welche Winkel von \(0°\) bis \(360°\) liefert \(\cos^{-1}(\cos(\varphi))\) wieder \(\varphi\)?',
     r'<p>Die Punkte zu \(160°\) und \(20°\) liegen gleich hoch, denn \(180° - 160° = 20°\). Beide Winkel haben denselben Sinus. \(\sin^{-1}\) antwortet immer mit dem Winkel von \(-90°\) bis \(90°\), das ist \(20°\).</p><p>Beim Cosinus zählt die \(x\)-Koordinate. Der Punkt zu \(250°\) liegt vertikal unter dem Punkt zu \(360° - 250° = 110°\). \(\cos^{-1}\) antwortet mit einem Winkel von \(0°\) bis \(180°\):</p>\[ \cos^{-1}(\cos(250°)) = 110° \]<p>Beim Tangens zählt die Gerade durch den Punkt und den Mittelpunkt. Auf derselben Geraden liegt gegenüber der Punkt zu \(250° - 180° = 70°\). \(\tan^{-1}\) antwortet mit einem Winkel zwischen \(-90°\) und \(90°\):</p>\[ \tan^{-1}(\tan(250°)) = 70° \]<p>Beim Cosinus kommt für alle Winkel von \(0°\) bis \(180°\) wieder \(\varphi\) heraus. Für Winkel darüber kommt \(360° - \varphi\) heraus.</p>'),
   ]),

  # ── 5.4-2 Funktionswerte bestimmen und visualisieren ─────────
  dict(
   lernen=dict(
    praesentation=[('Einheitskreis', PEK)],
    leitprogramm=[('Kapitel 1', L4 + '#k1'), ('Kapitel 2', L4 + '#k2'), ('Kapitel 3', L4 + '#k3')],
    clips=[('Besondere Winkel', CL + 'g5-4-lp-besondere-winkel'),
           ('Spezialwinkel am Einheitskreis', CL + 'g5-4-spezialwinkel')],
    themenseite=[('Werte besonderer Winkel', T4 + '#spezielle-winkel'), ('Vorzeichen in den Quadranten', T4 + '#quadranten')]),
   lernpfad=[('Lernpfad', 'lernpfade/einheitskreis.html#k2'), ('Anwendungen', 'lernpfade/einheitskreis.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L4 + '#k2')],
   automatisieren=[('Einheitskreistrainer: Werte', EKT + 'werte'), ('Zufallsübungen zu Kapitel 2', L4 + '#k2')],
   verknuepfen=[('Sinus und Cosinus als Schatten', T4 + '#anim-sincos'),
                ('Riesenrad: Höhe als Funktion', S35 + '#anim-riesenrad')],
   stufen=[
    (r'Ich kann Funktionswerte am Einheitskreis vergleichen, ohne sie auszurechnen.',
     r'Ordne ohne Rechner von klein nach gross: \(\sin(50°)\), \(\sin(100°)\), \(\sin(160°)\), \(\sin(190°)\), \(\sin(270°)\). Zeichne dazu die fünf Punkte auf einem Einheitskreis ein und begründe die Reihenfolge.',
     r'<p>Der Sinus ist die Höhe des Punktes über oder unter der \(x\)-Achse.</p>'
     + einheitskreis('Einheitskreis mit den Punkten zu 50, 100, 160, 190 und 270 Grad',
                     radius(50, '50°', 16, -4, False), radius(100, '100°', -16, -7, False), radius(160, '160°', -18, -4, False),
                     radius(190, '190°', -18, 12, False), radius(270, '270°', 18, 15, False), breit=236)
     + r'<p>\(270°\) liegt ganz unten, dort ist der Sinus \(-1\). \(190°\) liegt knapp unter der Achse, der Sinus ist negativ. Die drei anderen liegen darüber.</p><p>Spiegeln an der \(y\)-Achse ändert die Höhe nicht: \(160°\) liegt so hoch wie \(20°\), und \(100°\) so hoch wie \(80°\). Bis \(90°\) nimmt die Höhe zu, also kommt \(20°\) vor \(50°\) und \(50°\) vor \(80°\).</p>\[ \sin(270°) \lt \sin(190°) \lt \sin(160°) \]\[ \sin(160°) \lt \sin(50°) \lt \sin(100°) \]'),
    (r'Ich kann für besondere Winkel die exakten Werte bestimmen und am Einheitskreis zeigen.',
     r'Zeichne die Winkel \(120°\) und \(\dfrac{5\pi}{4}\) in einen Einheitskreis ein. Bestimme für beide ohne Rechner die exakten Werte von Sinus, Cosinus und Tangens.',
     r'<p>\(\dfrac{5\pi}{4}\) sind \(225°\).</p>'
     + einheitskreis('Einheitskreis mit den Punkten zu 120 und 225 Grad', radius(120, '120°', -14, -7, False), radius(225, '225°', -18, 14, False))
     + r'<p>\(120°\) liegt links oben, \(60°\) von der \(x\)-Achse entfernt. Die Beträge sind die Werte von \(60°\), der Cosinus ist negativ:</p>\[ \sin(120°) = \frac{\sqrt{3}}{2} \]\[ \cos(120°) = -\frac{1}{2} \]\[ \tan(120°) = -\sqrt{3} \]<p>\(225°\) liegt links unten, \(45°\) von der \(x\)-Achse entfernt. Sinus und Cosinus sind negativ:</p>\[ \sin(225°) = -\frac{\sqrt{2}}{2} \]\[ \cos(225°) = -\frac{\sqrt{2}}{2} \]\[ \tan(225°) = 1 \]'),
    (r'Ich kann den Einheitskreis auf eine Situation mit anderem Radius übertragen.',
     r'Der Minutenzeiger einer Wanduhr ist 12 cm lang. Der Ursprung eines Koordinatensystems liegt in der Drehachse, die \(x\)-Achse zeigt zur 3, die \(y\)-Achse zur 12. Bestimme ohne Rechner die exakten Koordinaten der Zeigerspitze um 20 Minuten nach der vollen Stunde. Bei welcher anderen Minute ist die Spitze gleich hoch?',
     r'<p><strong>Ansatz:</strong> Den Zeigerwinkel in den Winkel des Einheitskreises übersetzen und die Koordinaten mit 12 multiplizieren.</p><p>Pro Minute dreht der Zeiger um \(6°\), in 20 Minuten um \(120°\). Er startet bei \(90°\) und dreht im Uhrzeigersinn:</p>\[ \varphi = 90° - 120° = -30° \]\[ x = 12 \cdot \cos(-30°) = 12 \cdot \frac{\sqrt{3}}{2} = 6\sqrt{3} \]\[ y = 12 \cdot \sin(-30°) = 12 \cdot \left(-\frac{1}{2}\right) = -6 \]'
     + figur('Zifferblatt mit dem Zeiger bei 20 Minuten und dem gleich hohen Punkt bei 40 Minuten', 230, 210,
             kreis(115, 105, 84), strecke(20, 105, 212, 105, farbe=ACHSE, dicke=1.2, pfeil=True), strecke(115, 200, 115, 8, farbe=ACHSE, dicke=1.2, pfeil=True),
             schrift(219, 109, 'x', stil='font-style="italic"'), schrift(126, 14, 'y', stil='font-style="italic"'),
             strecke(115 - 84 * cos(radians(30)), 147, 115 + 84 * cos(radians(30)), 147, farbe='#1f6b3a', dicke=1.6, art='6 4'),
             strecke(115, 105, 115 + 84 * cos(radians(30)), 147, farbe=PUNKT, dicke=3),
             kreis(115 + 84 * cos(radians(30)), 147, 3.5, farbe=PUNKT, fuellung=PUNKT), kreis(115 - 84 * cos(radians(30)), 147, 3.5, farbe='#1f6b3a', fuellung='#1f6b3a'),
             schrift(196, 164, '20', farbe=PUNKT), schrift(34, 164, '40', farbe='#1f6b3a'), schrift(134, 142, 'y = −6', farbe='#1f6b3a'))
     + r'<p>Die Spitze liegt bei \((6\sqrt{3} \mid -6)\), in Zentimetern.</p><p>Gleich hoch ist der Punkt, der an der \(y\)-Achse gespiegelt ist. Dort steht der Zeiger in der Minute \(60 - 20 = 40\).</p>'),
   ]),

  # ── 5.4-3 Trigonometrische Beziehungen (ohne Hilfsmittel) ────
  dict(
   lernen=dict(
    praesentation=[('Einheitskreis', PEK)],
    leitprogramm=[('Kapitel 3', L4 + '#k3'), ('Kapitel 4', L4 + '#k4'), ('Kapitel 5', L4 + '#k5')],
    clips=[('Symmetrien am Einheitskreis', CL + 'g5-4-lp-symmetrien'),
           ('Der trigonometrische Pythagoras', CL + 'g5-4-trig-pythagoras')],
    themenseite=[('Grundbeziehungen', T4 + '#beziehungen'), ('Symmetrien', T4 + '#symmetrie')]),
   lernpfad=[('Lernpfad', 'lernpfade/einheitskreis.html#k3'), ('Anwendungen', 'lernpfade/einheitskreis.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L4 + '#k4')],
   automatisieren=[('Einheitskreistrainer: Beziehungen', EKT + 'symmetrie,terme'), ('Zufallsübungen zu Kapitel 4', L4 + '#k4')],
   verknuepfen=[('Pythagoras und Tangens in einer Figur', T4 + '#anim-beziehungen'),
                ('Lösungen paarweise finden', T5 + '#anim-kopplung')],
   stufen=[
    (r'Ich kann Beziehungen am Einheitskreis begründen und falsche erkennen.',
     r'Welche Aussagen gelten für alle Winkel, für die beide Seiten definiert sind? Begründe am Einheitskreis und berichtige die falschen.<br>(1) \(\sin(\varphi + 360°) = \sin(\varphi)\)<br>(2) \(\cos(-\varphi) = -\cos(\varphi)\)<br>(3) \(\sin^2(\varphi) + \cos^2(\varphi) = 1\)<br>(4) \(\sin(\varphi + 180°) = \sin(\varphi)\)<br>(5) \(\tan(\varphi + 180°) = \tan(\varphi)\)',
     r'<p>(1) Stimmt. Nach einer ganzen Runde ist man wieder beim selben Punkt.</p><p>(2) Falsch. \(-\varphi\) ist die Spiegelung an der \(x\)-Achse, die \(x\)-Koordinate bleibt gleich. Richtig: \(\cos(-\varphi) = \cos(\varphi)\).</p><p>(3) Stimmt. Die Beträge der Koordinaten sind die Katheten, der Radius 1 ist die Hypotenuse. Das Quadrat macht jedes Vorzeichen positiv.</p><p>(4) Falsch. Nach einer halben Runde liegt der Punkt gegenüber, beide Koordinaten wechseln das Vorzeichen. Richtig: \(\sin(\varphi + 180°) = -\sin(\varphi)\).</p><p>(5) Stimmt. Beide Punkte liegen auf derselben Geraden durch den Mittelpunkt, und diese trifft die Tangente \(x = 1\) an einer einzigen Stelle.</p>'),
    (r'Ich kann aus einem Funktionswert die anderen exakt bestimmen.',
     r'Für einen Winkel zwischen \(90°\) und \(180°\) ist \(\sin(\varphi) = \dfrac{2}{3}\). Bestimme ohne Rechner exakt: \(\cos(\varphi)\), \(\tan(\varphi)\), \(\sin(\varphi + 180°)\), \(\cos(-\varphi)\) und \(\sin(90° - \varphi)\).',
     r'<p><strong>Ansatz:</strong> Zuerst den Cosinus mit \(\sin^2(\varphi) + \cos^2(\varphi) = 1\).</p>\[ \cos^2(\varphi) = 1 - \frac{4}{9} = \frac{5}{9} \]<p>Zwischen \(90°\) und \(180°\) ist der Cosinus negativ:</p>\[ \cos(\varphi) = -\frac{\sqrt{5}}{3} \]\[ \tan(\varphi) = \frac{2}{3} : \left(-\frac{\sqrt{5}}{3}\right) = -\frac{2}{\sqrt{5}} \]<p>Mit den Symmetrien:</p>\[ \sin(\varphi + 180°) = -\sin(\varphi) = -\frac{2}{3} \]\[ \cos(-\varphi) = \cos(\varphi) = -\frac{\sqrt{5}}{3} \]\[ \sin(90° - \varphi) = \cos(\varphi) = -\frac{\sqrt{5}}{3} \]'),
    (r'Ich kann die Beziehungen nutzen, um eine Aussage über Dreiecke zu begründen.',
     r'Begründe ohne Rechner:<br>(1) In jedem Dreieck ist \(\sin(\alpha + \beta) = \sin(\gamma)\).<br>(2) In jedem rechtwinkligen Dreieck mit \(\gamma = 90°\) ist \(\sin^2(\alpha) + \sin^2(\beta) = 1\).<br>Wie lautet die Aussage (1), wenn man überall Cosinus statt Sinus nimmt?',
     r'<p>(1) Die Winkelsumme ist \(180°\), also \(\alpha + \beta = 180° - \gamma\).</p>\[ \sin(\alpha + \beta) = \sin(180° - \gamma) = \sin(\gamma) \]<p>Die Punkte zu \(\gamma\) und \(180° - \gamma\) liegen spiegelbildlich zur \(y\)-Achse und damit gleich hoch.</p><p>(2) Hier ist \(\beta = 90° - \alpha\).</p>\[ \sin(\beta) = \sin(90° - \alpha) = \cos(\alpha) \]\[ \sin^2(\alpha) + \cos^2(\alpha) = 1 \]<p>Mit Cosinus: Bei der Spiegelung an der \(y\)-Achse wechselt die \(x\)-Koordinate das Vorzeichen. Es gilt also</p>\[ \cos(\alpha + \beta) = -\cos(\gamma) \]'),
   ]),
 ]),

 dict(nr='5.5', titel='Trigonometrische Gleichungen', seite=T5, kompetenzen=[

  # ── 5.5-1 Gleichungen visualisieren und lösen ────────────────
  dict(
   lernen=dict(
    praesentation=[('Gleichungen am Einheitskreis', PEK)],
    leitprogramm=[('Kapitel 1', L5 + '#k1'), ('Kapitel 2', L5 + '#k2'), ('Kapitel 3', L5 + '#k3'), ('Kapitel 4', L5 + '#k4')],
    clips=[('Gleichungen am Einheitskreis sehen', CL + 'g5-5-lp-einheitskreis'),
           ('Mit der Arkusfunktion lösen', CL + 'g5-5-lp-arkus')],
    themenseite=[('Visualisierung am Einheitskreis', T5 + '#visualisierung'), ('Lösungsschemata', T5 + '#schemata'),
                 ('Zuerst umformen', T5 + '#umformen')]),
   lernpfad=[('Lernpfad', 'lernpfade/trigonometrische-gleichungen.html#k1'), ('Anwendungen', 'lernpfade/trigonometrische-gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', L5 + '#k1'), ('Aufgaben 2a bis 2e im Leitprogramm', L5 + '#k2')],
   automatisieren=[('Einheitskreistrainer: Gleichungen', EKT + 'gleichung'), ('Zufallsübungen zu Kapitel 2', L5 + '#k2')],
   verknuepfen=[('Riesenrad: wann auf halber Höhe?', T5 + '#anim-riesenrad'),
                ('Zwei Lösungen im Dreieck', T3 + '#anim-ssw')],
   stufen=[
    (r'Ich kann am Einheitskreis zeigen, wie viele Lösungen eine Gleichung hat.',
     r'Wie viele Lösungen hat jede Gleichung im Intervall \([0°;\, 360°[\), und in welchen Quadranten oder auf welcher Achse liegen sie? Antworte ohne Rechner und begründe am Einheitskreis.<br>(1) \(\sin(\varphi) = -0.55\)<br>(2) \(\cos(\varphi) = 1\)<br>(3) \(\sin(\varphi) = 1.3\)<br>(4) \(\tan(\varphi) = -5\)',
     r'<p>(1) Zwei Lösungen. Die Horizontale \(y = -0.55\) schneidet den Kreis unterhalb der \(x\)-Achse in zwei Punkten, im III. und im IV. Quadranten.</p><p>(2) Eine Lösung. Die Vertikale \(x = 1\) berührt den Kreis nur im Punkt \((1 \mid 0)\) auf der \(x\)-Achse, also bei \(0°\).</p><p>(3) Keine Lösung. Kein Punkt des Einheitskreises liegt höher als 1.</p><p>(4) Zwei Lösungen. Der Tangens kann jeden Wert annehmen. Die Gerade durch den Mittelpunkt und den Punkt \((1 \mid -5)\) schneidet den Kreis zweimal, im II. und im IV. Quadranten.</p>'),
    (r'Ich kann eine Gleichung am Einheitskreis darstellen und mit der Arkusfunktion alle Lösungen berechnen.',
     r'Zeichne zu jeder Gleichung die passende Hilfslinie in einen Einheitskreis und berechne alle Lösungen im Intervall \([0°;\, 360°[\) auf eine Dezimale.<br>(1) \(\sin(\varphi) = -0.62\)<br>(2) \(\cos(\varphi) = 0.37\)',
     r'<p><strong>(1)</strong> Hilfslinie ist die Horizontale \(y = -0.62\).</p>'
     + einheitskreis('Horizontale y = −0.62 mit zwei Schnittpunkten im dritten und vierten Quadranten', _hoehe(-0.62, 'y = −0.62'),
                     radius(218.32, winkel=False), radius(321.68, winkel=False), _name(-0.98, -0.92, '218.3°'), _name(1.05, -0.42, '321.7°'), breit=278)
     + r'\[ \arcsin(-0.62) \approx -38.3° \]<p>Dieser Winkel liegt nicht im Intervall. Eine Runde dazu, und der gespiegelte Punkt:</p>\[ \varphi_1 = -38.3° + 360° = 321.7° \]\[ \varphi_2 = 180° - (-38.3°) = 218.3° \]\[ \mathbb{L} = \{218.3°;\, 321.7°\} \]<p><strong>(2)</strong> Hilfslinie ist die Vertikale \(x = 0.37\).</p>'
     + einheitskreis('Vertikale x = 0.37 mit zwei Schnittpunkten im ersten und vierten Quadranten', _senkrechte(0.37, 'x = 0.37'),
                     radius(68.28, '68.3°', 26, -2, False), radius(291.72, '291.7°', 30, 4, False))
     + r'\[ \varphi_1 = \arccos(0.37) \approx 68.3° \]\[ \varphi_2 = 360° - 68.3° = 291.7° \]\[ \mathbb{L} = \{68.3°;\, 291.7°\} \]<p>Kontrolle: Alle vier Winkel liegen in den Quadranten der Schnittpunkte ✓</p>'),
    (r'Ich kann eine Situation in eine trigonometrische Gleichung übersetzen und beide Lösungen deuten.',
     r'Die Nabe eines Windrads ist 90 m über dem Boden, die Rotorblätter sind 45 m lang. Der Winkel \(\varphi\) eines Blatts wird wie am Einheitskreis ab der Horizontalen gemessen, eine Umdrehung dauert 5 Sekunden. Bei welchen Winkeln ist die Blattspitze genau 120 m hoch? Wie lange ist sie bei jeder Umdrehung höher als 120 m?'
     + _windrad(),
     r'<p><strong>Ansatz:</strong> Die Spitze ist \(45 \cdot \sin(\varphi)\) höher oder tiefer als die Nabe.</p>\[ 90 + 45 \cdot \sin(\varphi) = 120 \]\[ \sin(\varphi) = \frac{30}{45} = \frac{2}{3} \]\[ \varphi_1 = \arcsin\left(\tfrac{2}{3}\right) \approx 41.8° \]\[ \varphi_2 = 180° - 41.8° = 138.2° \]<p>Bei \(41.8°\) und bei \(138.2°\) ist die Spitze 120 m hoch. Zwischen den beiden Winkeln ist sie höher:</p>\[ 138.2° - 41.8° = 96.4° \]\[ \frac{96.4°}{360°} \cdot 5\;\text{s} \approx 1.34\;\text{s} \]<p>Bei jeder Umdrehung ist die Spitze etwa 1.3 Sekunden höher als 120 m. Plausibel: Ein Viertel der Umdrehung wären 1.25 Sekunden.</p>'),
   ]),
 ]),
]
