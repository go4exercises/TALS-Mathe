r"""Lernpfad 5.1 Grundlagen der Geometrie (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 5.1 wiederholen.
Abgrenzung: Skizze, Massstab, Schätzen, Schranken, Grad und Radiant, Winkelarten und Winkelpaare mit beiden Massen. Winkel in Dreiecken und am
Kreis, Flächen und Ähnlichkeit gehören zu 5.2, Sinus, Cosinus und Tangens zu 5.3, der Einheitskreis zu 5.4. Vorausgesetzt ist nur der Satz des Pythagoras.
"""
from math import atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, bogen, figur, kreis, name, rechterwinkel, schrift, strecke, tafel, vieleck

TS, PEK = 'grundlagen/g5-1-grundlagen.html', 'praesentationen/einheitskreis.html'
SEITE = dict(datei='lernpfade/geometrie-grundlagen.html', nr='5.1', titel='Grundlagen', matrix='g5', nav='g5-1',
             lead='25 Aufgaben mit 80 Teilaufgaben, von der Skizze über Grad und Radiant bis zur Kontrolle eines Resultats. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Den Satz des Pythagoras, den Kreisumfang \(U = 2\pi r\), die Kreisfläche \(A = \pi r^2\) und Brüche kürzen, zum Beispiel \(\frac{24}{180} = \frac{2}{15}\).',
             vorlink=[('Satz des Pythagoras auf der Themenseite 5.2a', 'grundlagen/g5-2a-dreiecke.html#theorie')],
             einstieg=[('der Themenseite 5.1', TS)],
             themen=[('Winkel im Bogenmass', PEK + '#thema=1'),
                     ('Grad und Radiant umrechnen', TS + '#umrechnen'),
                     ('Bogenlänge', TS + '#bogenlaenge'),
                     ('Winkelarten', TS + '#typen'),
                     ('Winkelpaare', TS + '#winkelpaare'),
                     ('Skizzen lesen und prüfen', TS + '#skizzen-vergleich'),
                     ('Vom Text zur Skizze', TS + '#theorie'),
                     ('Plausibilität und Schranken', TS + '#strategien')],
             kurz=['Skizze und Plausibilität', 'Grad und Radiant'],
             anwendung='Hier sind die beiden Kompetenzen gemischt. Beginne jedes Mal mit einer Skizze, wenn keine Figur dasteht.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[45, 55], vertiefung=[15, 15], zusatz=[0, 12], anwendung=35)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '5.1-1'): 21, ('kern', '5.1-2'): 35, ('vertiefung', '5.1-1'): 5, ('vertiefung', '5.1-2'): 5,
          ('zusatz', '5.1-2'): 3, ('anwendung', ''): 11}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Figuren: alle aus gerechneten Koordinaten (y nach oben), e = Pixel je Einheit ─────────────────────────────────────────────
def bildpunkte(ursprung, e, *punkte):
    return [(ursprung[0] + e * x, ursprung[1] - e * y) for x, y in punkte]


def richtung(grad, laenge=1.0):
    return laenge * cos(radians(grad)), laenge * sin(radians(grad))


def punktname(p, text, dx, dy, farbe=SCHWARZ):
    return name(p[0] + dx, p[1] + dy, text, farbe, 15)


def dreieckskizze(schraeg, hor, vert):
    """Rechtwinkliges Dreieck in wahrer Form; genau eine der drei Längen ist None und heisst x. 11 px je Meter."""
    e = 11
    h = hor or sqrt(schraeg ** 2 - vert ** 2)
    v = vert or sqrt(schraeg ** 2 - hor ** 2)
    wert = lambda x, y, w, anker: name(x, y, 'x', ORANGE, 17, anker) if w is None else schrift(x, y, f'{w} m', SCHWARZ, 14, anker)
    a, b, c = bildpunkte((14, 14 + v * e), e, (0, 0), (h, 0), (h, v))
    return figur(f'Rechtwinkliges Dreieck: schräge Seite {f"{schraeg} m" if schraeg else "x"}, horizontale Seite {f"{hor} m" if hor else "x"}, '
                 f'vertikale Seite {f"{vert} m" if vert else "x"}', 152, 38 + v * e,
                 vieleck([a, b, c]), rechterwinkel(*b, (-1, 0), (0, -1)),
                 wert((a[0] + c[0]) / 2 - 7, (a[1] + c[1]) / 2 - 5, schraeg, 'end'), wert((a[0] + b[0]) / 2, a[1] + 17, hor, 'middle'), wert(b[0] + 6, (b[1] + c[1]) / 2 + 5, vert, 'start'))


SKIZZEN = [('A', (None, 9, 4)), ('B', (9, 4, None)), ('C', (9, None, 4)), ('D', (None, 4, 9))]


def skizze_zu(**laengen):
    """Welches Bild hat die Längen aus dem Text an der richtigen Stelle?"""
    soll = tuple(laengen.get(k) for k in ('schraeg', 'hor', 'vert'))
    return next(f'Bild {n}' for n, w in SKIZZEN if w == soll)


def zwei_kreise(d, R=3.5, r=2):
    e = 11
    b = (R + 6.5 + r) * e + 12                                     # für alle Bilder gleich breit, sonst wären die Kreise verschieden gross
    x, y = (b - (R + max(R, d + r)) * e) / 2 + R * e, R * e + 6      # mittig, damit benachbarte Bilder Abstand haben
    return figur('Zwei Kreise, der eine etwas grösser als der andere, mit markierten Mittelpunkten', b, 2 * R * e + 12,
                 kreis(x, y, R * e), kreis(x + d * e, y, r * e, ORANGE), kreis(x, y, 2.5, BLAU, 1, BLAU), kreis(x + d * e, y, 2.5, ORANGE, 1, ORANGE))


KREISE = [('A', 4), ('B', 6.5), ('C', 1.5), ('D', 0.6), ('E', 5.5)]


def lage(R, r, d):
    """Bild zur Lage zweier Kreise, aus Radien und Abstand der Mittelpunkte entschieden."""
    art = lambda d: ('getrennt' if d > R + r else 'aussen' if d == R + r else 'innen' if d == R - r else 'schneiden' if d > R - r else 'drin')
    return next(f'Bild {n}' for n, w in KREISE if art(w) == art(d))


def parallelogramm(ab, bc, alpha):
    e = 24
    A, B, C, D = bildpunkte((22, 118), e, (0, 0), (ab, 0), (ab + bc * cos(radians(alpha)), bc * sin(radians(alpha))), richtung(alpha, bc))
    return figur(f'Parallelogramm ABCD mit AB {ab} cm, BC {bc} cm und dem Winkel {alpha} Grad bei A. Die Diagonale von A nach C heisst e und ist gesucht.', 260, 144,
                 vieleck([A, B, C, D]), strecke(*A, *C, ORANGE, 2, '6 4'), bogen(*A, 24, 0, alpha, GRAU),
                 schrift((A[0] + B[0]) / 2, A[1] + 18, f'{ab} cm'), schrift((B[0] + C[0]) / 2 + 9, (B[1] + C[1]) / 2 + 5, f'{bc} cm', anker='start'),
                 schrift(A[0] + 34, A[1] - 29, f'{alpha}°', GRAU), name((A[0] + C[0]) / 2 + 2, (A[1] + C[1]) / 2 - 9, 'e', ORANGE, 17),
                 punktname(A, 'A', -10, 6), punktname(B, 'B', 9, 13), punktname(C, 'C', 10, 0), punktname(D, 'D', -8, -5))


def viereck(ac, bac, cad, ad):
    """Diagonale AC, Winkel BAC und CAD, rechter Winkel bei B, Seite AD. AB liegt horizontal."""
    e = 24
    c = richtung(bac, ac)
    A, B, C, D = bildpunkte((26, 142), e, (0, 0), (c[0], 0), c, richtung(bac + cad, ad))
    return figur(f'Viereck ABCD mit der Diagonale AC {ac} cm, dem rechten Winkel bei B, AD {ad} cm und den Winkeln {bac} Grad zwischen AB und AC und {cad} Grad '
                 'zwischen AC und AD. Die Seite CD heisst c und ist gesucht.', 258, 168,
                 vieleck([A, B, C, D]), strecke(*C, *D, ORANGE, 2.6), strecke(*A, *C, BLAU, 1.6), rechterwinkel(*B, (-1, 0), (0, -1)),
                 bogen(*A, 44, 0, bac, GRAU), bogen(*A, 28, bac, bac + cad, GRAU),
                 schrift(A[0] + 61, A[1] - 9, f'{bac}°', GRAU), schrift(A[0] + 29, A[1] - 34, f'{cad}°', GRAU),
                 schrift((A[0] + C[0]) / 2 + 2, (A[1] + C[1]) / 2 - 17, f'{ac} cm'),
                 schrift((A[0] + D[0]) / 2 - 5, (A[1] + D[1]) / 2 - 4, f'{ad} cm', anker='end'),
                 name((C[0] + D[0]) / 2 + 3, (C[1] + D[1]) / 2 - 7, 'c', ORANGE, 17),
                 punktname(A, 'A', -9, 12), punktname(B, 'B', 10, 12), punktname(C, 'C', 11, 2), punktname(D, 'D', -4, -8))


def kran(laenge, winkel, sockel):
    e = 14
    F, S = bildpunkte((34, 166 - sockel * e), e, (0, 0), richtung(winkel, laenge))
    u = 166
    return figur(f'Ausleger von {laenge} m Länge unter {winkel} Grad zur Horizontalen, unteres Ende {sockel} m über dem Boden. Die Höhe H der Spitze über dem Boden ist gesucht.', 208, 184,
                 strecke(8, u, 200, u, SCHWARZ, 1.6), strecke(F[0], u, *F, GRAU, 5), strecke(*F, *S, BLAU, 3),
                 strecke(*F, S[0], F[1], GRAU, 1.4, '5 4'), strecke(*S, S[0], u, ORANGE, 2), rechterwinkel(S[0], F[1], (-1, 0), (0, -1)), rechterwinkel(S[0], u, (-1, 0), (0, -1)),
                 bogen(*F, 26, 0, winkel, GRAU), schrift(F[0] + 41, F[1] - 11, f'{winkel}°', GRAU),
                 schrift((F[0] + S[0]) / 2 - 8, (F[1] + S[1]) / 2 - 6, f'{laenge} m', anker='end'), schrift(F[0] - 7, (F[1] + u) / 2 + 5, f'{sockel} m', anker='end'),
                 name(S[0] + 7, (S[1] + u) / 2, 'H', ORANGE, 17, 'start'))


def bauplatz(ab, ad, bc, massstab):
    """Viereck mit rechten Winkeln bei A und B im Massstab 1 : massstab; Längen in Metern, 26 px je Zentimeter der Zeichnung."""
    e, z = 26, 100 / massstab
    A, B, C, D = bildpunkte((24, 176), e, (0, 0), (ab * z, 0), (ab * z, bc * z), (0, ad * z))
    return figur(f'Viereck ABCD auf Karopapier: AB {ab * z:g} cm, BC {bc * z:g} cm, AD {ad * z:g} cm, rechte Winkel bei A und B', 250, 200,
                 f'<path d="{"".join(f"M{A[0] + i * e / 2:.1f} {A[1]:.1f}V{A[1] - 6 * e:.1f}" for i in range(13))}{"".join(f"M{A[0]:.1f} {A[1] - i * e / 2:.1f}H{A[0] + 6 * e:.1f}" for i in range(13))}" stroke="#d9d4c8" stroke-width="1" fill="none"/>',
                 vieleck([A, B, C, D]), rechterwinkel(*A, (1, 0), (0, -1)), rechterwinkel(*B, (-1, 0), (0, -1)),
                 schrift((A[0] + B[0]) / 2, A[1] + 18, f'{ab * z:g} cm'), schrift(B[0] + 7, (B[1] + C[1]) / 2, f'{bc * z:g} cm', anker='start'),
                 schrift(A[0] + 6, A[1] - 17, f'{ad * z:g} cm', anker='start'),
                 punktname(A, 'A', -10, 10), punktname(B, 'B', 10, 12), punktname(C, 'C', 10, 0), punktname(D, 'D', -10, -3))


def rechteck_p():
    e = 14
    A, B, C, D, P = bildpunkte((22, 140), e, (0, 0), (15, 0), (15, 8), (0, 8), (9, 8))
    return figur('Rechteck ABCD, 15 cm breit und 8 cm hoch. P liegt auf der oberen Seite CD, die Strecke von A nach P heisst x.', 284, 166,
                 vieleck([A, B, C, D]), strecke(*A, *P, ORANGE, 2.2), kreis(*P, 4, ORANGE, 1, ORANGE),
                 schrift((A[0] + B[0]) / 2, A[1] + 18, '15 cm'), schrift(B[0] + 7, (B[1] + C[1]) / 2 + 5, '8 cm', anker='start'),
                 name((A[0] + P[0]) / 2 + 12, (A[1] + P[1]) / 2 + 12, 'x', ORANGE, 17),
                 punktname(A, 'A', -10, 12), punktname(B, 'B', 10, 12), punktname(C, 'C', 10, -2), punktname(D, 'D', -10, -2), punktname(P, 'P', 0, -9, ORANGE))


def sektor(grad=74):
    x, y, r = 24, 124, 118
    a = richtung(grad, r)
    return figur('Kreissektor mit dem Radius r, dem Winkel Phi am Mittelpunkt M und dem Bogen b', 178, 146,
                 strecke(x, y, x + r, y), strecke(x, y, x + a[0], y - a[1]), bogen(x, y, r, 0, grad, ORANGE, 3), bogen(x, y, 30, 0, grad, GRAU),
                 name(x + r / 2, y + 17, 'r', BLAU, 17), name(x + a[0] / 2 - 11, y - a[1] / 2 + 2, 'r', BLAU, 17), name(x + r * 0.8 + 12, y - r * 0.6 - 7, 'b', ORANGE, 17),
                 name(x + 45 * cos(radians(grad / 2)), y - 45 * sin(radians(grad / 2)) + 5, 'φ', GRAU, 17), punktname((x, y), 'M', -9, 13))


WINKEL = [('A', 110, 20), ('B', 320, 0), ('C', degrees(0.6), 75), ('D', 240, 0), ('E', degrees(2.7), -10)]       # (Bild, Grad, Lage des ersten Schenkels)


def winkelbild(grad, start):
    m, r = 62, 54
    a, b = richtung(start, r), richtung(start + grad, r)
    return figur('Ein Winkel zwischen zwei Schenkeln, mit einem Bogen markiert', 124, 124,
                 bogen(m, m, 20, start, start + grad, ORANGE, 2.4), strecke(m, m, m + a[0], m - a[1]), strecke(m, m, m + b[0], m - b[1]), kreis(m, m, 2.8, BLAU, 1, BLAU))


def bild_zu(rad):
    """Bild, dessen Winkel bis auf ein Grad stimmt."""
    return next(f'Bild {n}' for n, g, _ in WINKEL if abs(g - degrees(rad)) < 1)


def strahlen():
    x, y, r = 154, 118, 126
    P = {n: (x + richtung(g, l)[0], y - richtung(g, l)[1]) for n, g, l in (('A', 0, r), ('B', 24, r), ('C', 114, 112), ('D', 180, r))}
    return figur('Vier Strahlen vom Punkt S aus. A, S und D liegen auf einer Geraden. Der Winkel zwischen SA und SB misst 2 Pi Fünfzehntel, zwischen SB und SC ist ein rechter Winkel markiert.', 308, 146,
                 *[strecke(x, y, *p) for p in P.values()], *[kreis(*p, 3, BLAU, 1, BLAU) for p in P.values()], kreis(x, y, 3, SCHWARZ, 1, SCHWARZ),
                 bogen(x, y, 52, 0, 24), schrift(x + 60, y - 8, '2π/15', ORANGE, 14, 'start'), rechterwinkel(x, y, (cos(radians(24)), -sin(radians(24))), (cos(radians(114)), -sin(radians(114))), 13),
                 punktname(P['A'], 'A', 11, 5), punktname(P['B'], 'B', 10, 2), punktname(P['C'], 'C', -11, 2), punktname(P['D'], 'D', -11, 5), punktname((x, y), 'S', 0, 18))


def winkelart(rad):
    return ('spitz' if rad < pi / 2 - 1e-9 else 'recht' if rad < pi / 2 + 1e-9 else 'stumpf' if rad < pi - 1e-9 else 'gestreckt' if rad < pi + 1e-9 else 'überstumpf')


def drei_geraden():
    x, y, r = 150, 120, 118
    w = [0, 27, 108]
    linien = [strecke(x - richtung(g, r)[0], y + richtung(g, r)[1], x + richtung(g, r)[0], y - richtung(g, r)[1], SCHWARZ, 1.8) for g in w]
    name_bei = lambda g, l, text, farbe: name(x + richtung(g, l)[0], y - richtung(g, l)[1] + 5, text, farbe, 17)
    return figur('Drei Geraden durch einen Punkt. Über der horizontalen Geraden liegen nebeneinander die Winkel Alpha, Beta und Gamma. Delta liegt Alpha gegenüber. '
                 'Epsilon reicht vom linken oberen Schenkel von Gamma über die Horizontale bis zum unteren Schenkel von Delta.', 300, 240, *linien,
                 bogen(x, y, 44, 0, 27, BLAU, 2), bogen(x, y, 36, 27, 108, ORANGE, 2), bogen(x, y, 44, 108, 180, BLAU, 2), bogen(x, y, 36, 180, 207, ORANGE, 2), bogen(x, y, 80, 108, 207, GRAU, 2.4),
                 name_bei(13, 58, 'α', BLAU), name_bei(66, 51, 'β', ORANGE), name_bei(144, 57, 'γ', BLAU), name_bei(193.5, 51, 'δ', ORANGE), name_bei(150, 96, 'ε', GRAU))


def parallelen(grad=48):
    s = lambda y: 60 + (166 - y) / sin(radians(grad)) * cos(radians(grad))
    yg, yh = 48, 126
    G, H = (s(yg), yg), (s(yh), yh)
    k = richtung(grad)
    u, o = (H[0] - 48 * k[0], H[1] + 48 * k[1]), (G[0] + 42 * k[0], G[1] - 42 * k[1])
    return figur('Zwei parallele Geraden g und h, von einer Geraden s geschnitten. Bei g ist der Winkel rechts über g zwischen g und s markiert, bei h der Winkel Phi links über h zwischen h und s.', 302, 180,
                 strecke(14, yg, 276, yg), strecke(14, yh, 276, yh), strecke(*u, *o, SCHWARZ, 1.8),
                 bogen(*G, 26, 0, grad), bogen(*H, 22, grad, 180, GRAU, 2),
                 schrift(G[0] + 54, G[1] - 11, '4π/15', ORANGE, 15), name(H[0] - 17, H[1] - 25, 'φ', GRAU, 17),
                 name(287, yg + 5, 'g', BLAU, 16), name(287, yh + 5, 'h', BLAU, 16), name(u[0] - 9, u[1] + 5, 's', SCHWARZ, 16))


def wurzelstrecke(unten, hoch, hyp, text):
    """Rechtwinkliges Dreieck auf 5-mm-Karos, 32 px je Zentimeter; text beschriftet die gesuchte Strecke, bekannt sind die beiden anderen."""
    e = 32
    A, B, C = bildpunkte((20, 20 + ceil(hoch) * e), e, (0, 0), (unten, 0), (unten, hoch))
    nx, ny = round(unten * 2), round(hoch * 2 + 0.49)
    gitter = ''.join(f'M{A[0] + i * e / 2:.1f} {A[1]:.1f}V{A[1] - ny * e / 2:.1f}' for i in range(nx + 1)) + ''.join(f'M{A[0]:.1f} {A[1] - i * e / 2:.1f}H{A[0] + nx * e / 2:.1f}' for i in range(ny + 1))
    ist_hyp = hyp is None
    return figur('Rechtwinkliges Dreieck auf Karopapier, die Strecke mit der verlangten Länge ist hervorgehoben', 20 + unten * e + 62, A[1] + 26,
                 f'<path d="{gitter}" stroke="#d9d4c8" stroke-width="1" fill="none"/>', vieleck([A, B, C]), rechterwinkel(*B, (-1, 0), (0, -1)),
                 strecke(*(A if ist_hyp else B), *C, ORANGE, 3.4),
                 '' if ist_hyp else bogen(*A, hyp * e, 27, 56, GRAU, 1.3),
                 schrift((A[0] + B[0]) / 2, A[1] + 18, f'{unten} cm'),
                 schrift((A[0] + C[0]) / 2 - 8, (A[1] + C[1]) / 2 - 6, text if ist_hyp else f'{hyp} cm', ORANGE if ist_hyp else SCHWARZ, 14, 'end'),
                 schrift(B[0] + 7, (B[1] + C[1]) / 2 + (5 if ist_hyp else 22), f'{hoch} cm' if ist_hyp else text, SCHWARZ if ist_hyp else ORANGE, 14, 'start'))


def ring():
    x, y, e = 92, 92, 42
    return figur('Zwei Kreise mit demselben Mittelpunkt, Radien R (aussen) und r (innen). Der Ring dazwischen ist gefärbt.', 184, 184,
                 kreis(x, y, 2 * e, BLAU, 2, '#dce7f5'), kreis(x, y, e, BLAU, 2, '#fff'), kreis(x, y, 2.5, BLAU, 1, BLAU),
                 strecke(x, y, x + e, y, ORANGE), strecke(x, y, x - 2 * e * cos(radians(55)), y - 2 * e * sin(radians(55)), ORANGE),
                 name(x + e / 2 + 2, y + 16, 'r', ORANGE, 17), name(x - 1.45 * e * cos(radians(55)) + 13, y - 1.45 * e * sin(radians(55)) + 3, 'R', ORANGE, 17))


RINGFORMELN = {'Formel (1)': lambda R, r: pi * (R * R - r * r), 'Formel (2)': lambda R, r: pi * (R - r) ** 2, 'Formel (3)': lambda R, r: pi * R * R - r * r}


def ausgeschieden():
    """Formeln, die für r = 0 oder r = R nicht das Richtige geben."""
    weg = [n for n, f in RINGFORMELN.items() if abs(f(3, 0) - 9 * pi) > 1e-9 or abs(f(3, 3)) > 1e-9]
    return ', '.join(weg)


def fassade():
    """Haus mit Flachdach, 14 m breit und 8 m hoch; Tür 2 m. 20 px je Meter."""
    e, x0, u = 20, 26, 190
    kasten = lambda x, y, b, h, farbe, fuell: vieleck([(x0 + x * e, u - y * e), (x0 + (x + b) * e, u - y * e), (x0 + (x + b) * e, u - (y + h) * e), (x0 + x * e, u - (y + h) * e)], farbe, 1.6, fuell)
    fenster = [kasten(x, y, 1.6, 1.3, GRAU, '#fff') for y in (3.6, 6.1) for x in (1.2, 4.6, 8, 11.2)] + [kasten(x, 0.9, 1.6, 1.3, GRAU, '#fff') for x in (1.2, 8, 11.2)]
    tx = x0 + 4.7 * e
    return figur('Vorderseite eines Hauses mit Flachdach, drei Reihen Fenster. Unten ist die 2 m hohe Haustür mit ihrer Höhe beschriftet.', 332, 204,
                 strecke(4, u, 328, u, SCHWARZ, 1.6), kasten(0, 0, 14, 8, BLAU, '#eef3fa'), *fenster, kasten(4.7, 0, 1, 2, ORANGE, '#f6e0cd'),
                 strecke(tx + 27, u - 20, tx + 27, u, SCHWARZ, 1.2, pfeil=True), strecke(tx + 27, u - 20, tx + 27, u - 2 * e, SCHWARZ, 1.2, pfeil=True), schrift(tx + 32, u - 14, '2 m', groesse=15, anker='start'))


def bohrungen(hor, vert, d1, d2):
    """Zwei Löcher in einer Platte, 2.6 px je Millimeter."""
    e = 2.6
    M, N, F = bildpunkte((58, 124), e, (0, 0), (hor, vert), (hor, 0))
    d = hypot(hor, vert)
    ux, uy = hor / d, vert / d
    P, Q = bildpunkte((58, 124), e, (ux * d1 / 2, uy * d1 / 2), (hor - ux * d2 / 2, vert - uy * d2 / 2))
    return figur(f'Zwei Bohrungen mit den Durchmessern {d1} mm und {d2} mm. Die Mittelpunkte liegen {hor} mm horizontal und {vert} mm vertikal auseinander. Der Steg w liegt auf der Verbindung der Mittelpunkte.', 262, 190,
                 kreis(*M, d1 / 2 * e, BLAU, 2, '#eef3fa'), kreis(*N, d2 / 2 * e, BLAU, 2, '#eef3fa'), strecke(*M, *N, GRAU, 1.4, '5 4'), strecke(*P, *Q, ORANGE, 3.4),
                 strecke(*M, *F, GRAU, 1.4), strecke(*F, *N, GRAU, 1.4), rechterwinkel(*F, (-1, 0), (0, -1)),
                 *[kreis(*p, 2.8, SCHWARZ, 1, SCHWARZ) for p in (M, N)], punktname(M, 'M', -11, 5), punktname(N, 'N', 10, -5),
                 schrift((M[0] + F[0]) / 2 + 12, M[1] + 18, f'{hor} mm'), schrift(F[0] + 7, (F[1] + N[1]) / 2 + 14, f'{vert} mm', anker='start'),
                 name((P[0] + Q[0]) / 2 - 7, (P[1] + Q[1]) / 2 - 7, 'w', ORANGE, 17), schrift(M[0], M[1] + d1 / 2 * e + 17, f'ø {d1} mm'), schrift(N[0] - d2 / 2 * e - 4, N[1] - 22, f'ø {d2} mm', anker='end'))


HILFEN = dict(skizze_zu=skizze_zu, lage=lage, parallelogramm=parallelogramm, viereck=viereck, kran=kran, bauplatz=bauplatz, bild_zu=bild_zu, winkelart=winkelart,
              wurzelstrecke=wurzelstrecke, bohrungen=bohrungen, ausgeschieden=ausgeschieden, degrees=degrees, radians=radians, hypot=hypot, atan2=atan2,
              ringformel=lambda n, R, r: RINGFORMELN[f'Formel ({n})'](R, r))

AUFGABEN = [

 # ══ 5.1-1 Skizze und Plausibilität: Kern (6 Aufgaben, 21 Teile) ═══════════════════════════════════
 dict(id='k1', kompetenz='5.1-1', stufe='kern', titel='Zuordnen: Welche Skizze passt?', rechner=False, lernen='p6',
  bild=tafel([(n, dreieckskizze(*w)) for n, w in SKIZZEN], 4, 130),
  auftrag=r'Gesucht ist immer \(x\). Welche Skizze gehört zum Text? Rechnen musst du nicht.',
  auswahl=['Bild A', 'Bild B', 'Bild C', 'Bild D'], teile=[
  t(r'Ein gerader Schrägaufzug ist \(9\text{ m}\) lang und überwindet \(4\text{ m}\) Höhe. Wie weit ist sein oberes Ende horizontal vom unteren entfernt?', 'Bild C',
    r'Die Länge des Aufzugs gehört an die schräge Seite, die Höhe an die vertikale. Gesucht ist die horizontale Seite.', 'skizze_zu(schraeg=9, vert=4)'),
  t(r'Eine Amsel fliegt von der Spitze eines \(9\text{ m}\) hohen Baums geradeaus zu einem Wurm, der \(4\text{ m}\) vom Stamm entfernt im Gras liegt. Wie lang ist ihr Weg?', 'Bild D',
    r'Der Baum ist die vertikale Seite, der Abstand am Boden die horizontale. Der Flug ist die schräge Seite.', 'skizze_zu(vert=9, hor=4)'),
  t(r'Ein Kind hält am Boden eine straffe, \(9\text{ m}\) lange Drachenschnur. Der Drachen steht genau über einem Punkt am Boden, der \(4\text{ m}\) vom Kind entfernt ist. Wie hoch fliegt der Drachen?', 'Bild B',
    r'Die Schnur ist die schräge Seite, \(4\text{ m}\) liegen horizontal am Boden. Gesucht ist die Höhe, also die vertikale Seite.', 'skizze_zu(schraeg=9, hor=4)'),
  t(r'Eine Böschung steigt gleichmässig an: auf \(9\text{ m}\) horizontaler Strecke um \(4\text{ m}\). Wie lang ist der Hang vom Fuss bis zur oberen Kante?', 'Bild A',
    r'\(9\text{ m}\) sind horizontal gemessen und nicht entlang des Hangs. Der Hang selbst ist die schräge Seite und gesucht.', 'skizze_zu(hor=9, vert=4)'),
 ]),

 dict(id='k2', kompetenz='5.1-1', stufe='kern', titel='Zuordnen: Zwei Kreise', rechner=False, lernen='p6',
  bild=tafel([(n, zwei_kreise(d)) for n, d in KREISE], 5, 120),
  auftrag=r'Zwei Kreise haben die Radien \(3.5\text{ cm}\) und \(2\text{ cm}\). Gegeben ist der Abstand \(d\) der Mittelpunkte. Welches Bild zeigt die Lage? Ein Bild bleibt übrig.',
  auswahl=['Bild A', 'Bild B', 'Bild C', 'Bild D', 'Bild E'], teile=[
  t(r'\(d = 5.5\text{ cm}\)', 'Bild E', r'\(3.5 + 2 = 5.5\): Der Abstand ist so gross wie beide Radien zusammen. Die Kreise berühren sich von aussen.', 'lage(3.5, 2, 5.5)'),
  t(r'\(d = 6.5\text{ cm}\)', 'Bild B', r'Beide Radien zusammen messen \(5.5\text{ cm}\). Der Abstand ist grösser, dazwischen bleibt eine Lücke von \(1\text{ cm}\).', 'lage(3.5, 2, 6.5)'),
  t(r'\(d = 1.5\text{ cm}\)', 'Bild C', r'\(1.5 + 2 = 3.5\): Vom Mittelpunkt des grossen Kreises über den Mittelpunkt des kleinen bis zu dessen Rand sind es genau \(3.5\text{ cm}\). Der kleine Kreis berührt den grossen von innen.', 'lage(3.5, 2, 1.5)'),
  t(r'\(d = 4\text{ cm}\)', 'Bild A', r'\(4\) liegt zwischen \(3.5 - 2 = 1.5\) und \(3.5 + 2 = 5.5\). Die Kreise schneiden sich in zwei Punkten.', 'lage(3.5, 2, 4)'),
 ]),

 dict(id='k3', kompetenz='5.1-1', stufe='kern', titel='Skizziere und beschrifte', rechner=False, lernen='p7', lang=True,
  auftrag='Zeichne eine Skizze. Schreib jede Angabe an ihre Stelle und bezeichne die gesuchte Grösse. Rechnen musst du nicht.', teile=[
  t(r'Im Parallelogramm \(ABCD\) ist \(\overline{AB} = 7\text{ cm}\) und \(\overline{BC} = 4\text{ cm}\). Bei \(A\) misst der Winkel \(65^\circ\). Gesucht ist die Diagonale \(e\) von \(A\) nach \(C\).', parallelogramm(7, 4, 65),
    r'Deine Skizze muss nicht massstäblich sein. Stimmen müssen die Reihenfolge der Ecken, der rechte Winkel und die Stelle jeder Angabe.<br>Die Ecken heissen der Reihe nach \(A\), \(B\), \(C\), \(D\), im Gegenuhrzeigersinn. \(65^\circ\) ist spitz, also neigt sich \(AD\) nach rechts. \(C\) liegt \(A\) gegenüber, \(e\) ist hier die längere Diagonale.', 'parallelogramm(7, 4, 65)', platz=45, werte=dict(str_AB='7', str_BC='4')),
  t(r'Im Viereck \(ABCD\) misst die Diagonale \(9\text{ cm}\), die von \(A\) nach \(C\) führt. Sie bildet mit der Seite \(AB\) einen Winkel von \(25^\circ\) und mit der Seite \(AD\) einen Winkel von \(50^\circ\). Bei \(B\) ist ein rechter Winkel, und \(AD\) misst \(5\text{ cm}\). Gesucht ist die Seite \(CD\), also \(c\).', viereck(9, 25, 50, 5),
    r'Mit der Diagonalen beginnen: Sie teilt das Viereck in zwei Dreiecke. Auf der einen Seite liegen \(B\) und \(25^\circ\), auf der anderen \(D\) und \(50^\circ\). Der ganze Winkel bei \(A\) misst \(25^\circ + 50^\circ = 75^\circ\).', 'viereck(9, 25, 50, 5)', platz=50),
  t(r'Der gerade Ausleger eines Krans ist \(12\text{ m}\) lang und steht im Winkel von \(55^\circ\) zur Horizontalen. Sein unteres Ende ist \(2\text{ m}\) über dem Boden befestigt. Gesucht ist die Höhe \(H\) der Spitze über dem Boden.', kran(12, 55, 2),
    r'Die Hilfslinie ist die Horizontale durch das untere Ende des Auslegers. An ihr liegt der Winkel von \(55^\circ\), und über ihr entsteht ein rechtwinkliges Dreieck. \(H\) reicht bis zum Boden, also \(2\text{ m}\) weiter als dieses Dreieck.', 'kran(12, 55, 2)', platz=50),
 ]),

 dict(id='k4', kompetenz='5.1-1', stufe='kern', titel='Ein Bauplatz im Massstab', rechner=True, lernen='p7', karo=75, lang=True,
  auftrag=r'Ein viereckiger Bauplatz \(ABCD\) hat rechte Winkel bei \(A\) und \(B\). Gemessen sind \(\overline{AB} = 30\text{ m}\), \(\overline{BC} = 30\text{ m}\) und \(\overline{AD} = 7.5\text{ m}\).',
  werte=dict(str_AB='30', str_BC='30', str_AD='7.5', str_CD='37.5'), teile=[
  t(r'Zeichne den Platz im Massstab \(1 : 500\).', bauplatz(30, 7.5, 30, 500),
    r'\(1\text{ cm}\) auf dem Papier sind \(500\text{ cm}\), also \(5\text{ m}\) in Wirklichkeit. Durch \(5\) teilen: \(30 : 5 = 6\) und \(7.5 : 5 = 1.5\). Die Seiten messen \(6\text{ cm}\), \(6\text{ cm}\) und \(1.5\text{ cm}\).', 'bauplatz(30, 7.5, 30, 500)', platz=0, terme=False),
  t(r'Miss die Seite \(CD\) in der Zeichnung und berechne, wie lang sie in Wirklichkeit ist. Kontrolliere mit Pythagoras.', r'\(\overline{CD} = 37.5\text{ m}\)',
    r'Gemessen sind rund \(7.5\text{ cm}\), das entspricht \(7.5 \cdot 5 = 37.5\) Metern. Bis zwei Millimeter Abweichung sind normal, das gibt zwischen \(36.5\) und \(38.5\) Meter.<br>Kontrolle: Die Horizontale durch \(D\) macht ein rechtwinkliges Dreieck mit den Katheten \(30\text{ m}\) und \(30 - 7.5 = 22.5\) Meter.\[ \overline{CD} = \sqrt{30^2 + 22.5^2} \]\[ \overline{CD} = \sqrt{1406.25} = 37.5 \]',
    'sqrt(30**2 + (30 - 7.5)**2)', platz=22, terme=False),
  t(r'Miss den Winkel \(\gamma\) bei \(C\) auf ganze Grad. Berechne daraus den Winkel \(\delta\) bei \(D\), in Grad und auf zwei Dezimalen in Radiant.', r'\(\gamma \approx 53^\circ\), \(\delta \approx 127^\circ \approx 2.22\text{ rad}\)',
    r'Im Viereck messen die vier Innenwinkel zusammen \(360^\circ\). Zwei davon sind rechte Winkel, für \(\gamma\) und \(\delta\) bleiben \(180^\circ\).\[ \delta \approx 180^\circ - 53^\circ = 127^\circ \]\[ 127 \cdot \frac{\pi}{180} \approx 2.22 \]Das passt zur Zeichnung: \(\gamma\) ist spitz, \(\delta\) ist stumpf. Ein Grad Messfehler ist in Ordnung: Für \(\delta\) gibt das \(126^\circ\) bis \(128^\circ\), in Radiant \(2.20\) bis \(2.23\).',
    '(atan2(6, 4.5), radians(127))', platz=18, werte=dict(gamma='atan2(6, 4.5)', delta='radians(127)')),
 ]),

 dict(id='k5', kompetenz='5.1-1', stufe='kern', titel='Kann das stimmen?', rechner=False, lernen='p8',
  auftrag='Richtig oder falsch? Entscheide mit einer Skizze oder einem Überschlag.', teile=[
  t(r'In einem rechtwinkligen Dreieck misst die Hypotenuse \(9\text{ cm}\) und eine Kathete \(5\text{ cm}\). Die andere Kathete misst rund \(10.3\text{ cm}\).', 'Falsch',
    r'Die Hypotenuse ist die längste Seite. Eine Kathete kann also nicht länger als \(9\text{ cm}\) sein. Hier wurde wohl \(\sqrt{9^2 + 5^2} \approx 10.3\) gerechnet. Richtig ist \(\sqrt{9^2 - 5^2} \approx 7.5\).', 'gleich(round(sqrt(9**2 - 5**2), 1), 10.3)'),
  t('Jedes Dreieck hat mindestens zwei spitze Winkel.', 'Richtig',
    r'Wäre höchstens einer spitz, so würden zwei Winkel je mindestens \(90^\circ\) messen. Zusammen wären das schon \(180^\circ\), und für den dritten bliebe nichts.', 'all(sum(w < 90 for w in (a, b, 180 - a - b)) >= 2 for a in range(1, 179) for b in range(1, 180 - a))'),
  t(r'Ein quadratisches Zimmer hat \(25\text{ m}^2\) Bodenfläche. Von einer Ecke zur gegenüberliegenden sind es weniger als \(10\text{ m}\).', 'Richtig',
    r'Eine Seite misst \(5\text{ m}\). Der Weg den Wänden entlang ist \(5 + 5 = 10\) Meter lang, die Diagonale ist kürzer als dieser Umweg.', 'sqrt(25)*sqrt(2) < 10'),
  t(r'Eine Tischplatte ist \(1.8\text{ m}\) lang und \(0.8\text{ m}\) breit. Ihre Fläche misst \(1440\text{ cm}^2\).', 'Falsch',
    r'Überschlag in Zentimetern: \(200 \cdot 80 = 16\,000\). Das ist rund das Zehnfache. Genau sind es \(180 \cdot 80 = 14\,400\) Quadratzentimeter, es fehlt eine Null.', '180*80 == 1440'),
 ]),

 dict(id='k6', kompetenz='5.1-1', stufe='kern', titel='Mindestens und höchstens', rechner=False, lernen='p8', lang=True,
  auftrag='Zwischen welchen Werten liegt die Länge? Schreib das Resultat als Ungleichung in Zentimetern.', teile=[
  t(r'Zwei Seiten eines Dreiecks messen \(11\text{ cm}\) und \(4\text{ cm}\). Gesucht ist die dritte Seite \(x\).', r'\(7 \lt x \lt 15\)',
    r'Klappt man die beiden Seiten auseinander, bis sie auf einer Geraden liegen, sind ihre Enden \(11 + 4 = 15\) auseinander. Klappt man sie zusammen, sind es \(11 - 4 = 7\). In beiden Grenzfällen ist es kein Dreieck mehr, darum gehören \(7\) und \(15\) nicht dazu.', "bereich('11 - 4 < x < 11 + 4')", platz=13),
  t(r'Der Punkt \(P\) liegt irgendwo auf der Seite \(CD\) des Rechtecks. Gesucht ist die Länge \(x\) der Strecke \(AP\).' + rechteck_p(), r'\(8 \leq x \leq 17\)',
    r'Am kürzesten ist \(x\), wenn \(P\) in \(D\) liegt: Dann ist \(x\) die Seite \(AD\). Je weiter \(P\) nach rechts rückt, desto länger wird \(x\). In \(C\) ist \(x\) die Diagonale:\[ \sqrt{15^2 + 8^2} = \sqrt{289} = 17 \]', "bereich('8 <= x <= sqrt(15**2 + 8**2)')", platz=13),
  t(r'Zwei verschiedene Punkte liegen auf einem Kreis mit dem Radius \(7\text{ cm}\). Gesucht ist ihr Abstand \(x\).', r'\(0 \lt x \leq 14\)',
    r'Der grösste Abstand ist der Durchmesser \(2 \cdot 7 = 14\), denn der Weg von einem Punkt über den Mittelpunkt zum anderen ist immer so lang, und die gerade Verbindung ist höchstens gleich lang. Nach unten gibt es keine andere Grenze als \(0\): Die Punkte können beliebig nahe beieinander liegen.', "bereich('0 < x <= 2*7')", platz=13),
 ]),

 # ══ 5.1-2 Grad und Radiant: Kern (10 Aufgaben, 35 Teile) ══════════════════════════════════════════
 dict(id='k7', kompetenz='5.1-2', stufe='kern', titel='Zuordnen: Winkel ohne Messen', rechner=False, lernen='p1',
  bild=tafel([(n, winkelbild(g, s)) for n, g, s in WINKEL], 5, 96),
  auftrag='In welchem Bild ist der Winkel so gross? Schätze, ohne zu messen. Ein Bild bleibt übrig.',
  auswahl=['Bild A', 'Bild B', 'Bild C', 'Bild D', 'Bild E'], teile=[
  t(r'\(0.6\text{ rad}\)', 'Bild C', r'\(1\text{ rad}\) sind rund \(57^\circ\). Der gesuchte Winkel ist etwas mehr als die Hälfte davon, also klein und spitz.', 'bild_zu(0.6)'),
  t(r'\(2.7\text{ rad}\)', 'Bild E', r'Der gestreckte Winkel misst \(\pi \approx 3.14\), der rechte \(\frac{\pi}{2} \approx 1.57\). Der gesuchte Winkel liegt dazwischen, näher beim gestreckten.', 'bild_zu(2.7)'),
  t(r'\(\displaystyle \frac{4\pi}{3}\)', 'Bild D', r'\(\frac{4}{3}\) ist mehr als \(1\), also ist der Winkel grösser als der gestreckte Winkel \(\pi\). Dazu kommt noch ein Drittel davon: \(180^\circ + 60^\circ = 240^\circ\)', 'bild_zu(4*pi/3)'),
  t(r'\(\displaystyle \frac{11\pi}{18}\)', 'Bild A', r'Der rechte Winkel ist \(\frac{\pi}{2} = \frac{9\pi}{18}\). Der gesuchte Winkel ist nur wenig grösser, also knapp stumpf.', 'bild_zu(11*pi/18)'),
 ]),

 dict(id='k8', kompetenz='5.1-2', stufe='kern', titel='Von Grad zu Radiant', rechner=False, lernen='p2',
  auftrag=r'Schreib in Radiant, als gekürztes Vielfaches von \(\pi\).', teile=[
  t(r'\(12^\circ\)', r'\(\frac{\pi}{15}\)', r'\(180^\circ\) sind \(\pi\). Der Anteil ist \(\frac{12}{180} = \frac{1}{15}\), also\[ \frac{12}{180} \cdot \pi = \frac{\pi}{15} \]', 'radians(12)', platz=5),
  t(r'\(100^\circ\)', r'\(\frac{5\pi}{9}\)', r'Mit \(20\) kürzen:\[ \frac{100}{180} \cdot \pi = \frac{5\pi}{9} \]', 'radians(100)', platz=5),
  t(r'\(330^\circ\)', r'\(\frac{11\pi}{6}\)', r'Mit \(30\) kürzen:\[ \frac{330}{180} \cdot \pi = \frac{11\pi}{6} \]Kontrolle: Der Winkel ist kleiner als die volle Drehung, und \(\frac{11}{6}\) ist kleiner als \(2\).', 'radians(330)', platz=5),
  t(r'\(22.5^\circ\)', r'\(\frac{\pi}{8}\)', r'Zuerst mit \(2\) erweitern, damit keine Dezimalzahl im Bruch steht:\[ \frac{22.5}{180} \cdot \pi = \frac{45}{360} \cdot \pi = \frac{\pi}{8} \]', 'radians(22.5)', platz=5),
 ]),

 dict(id='k9', kompetenz='5.1-2', stufe='kern', titel='Von Radiant zu Grad', rechner=False, lernen='p2',
  auftrag='Schreib in Grad.', teile=[
  t(r'\(\displaystyle \frac{\pi}{20}\)', r'\(9^\circ\)', r'\(\pi\) durch \(180^\circ\) ersetzen:\[ \frac{180^\circ}{20} = 9^\circ \]', 'pi/20', platz=5),
  t(r'\(\displaystyle \frac{5\pi}{3}\)', r'\(300^\circ\)', r'Zuerst teilen, dann malnehmen:\[ \frac{5 \cdot 180^\circ}{3} = 5 \cdot 60^\circ = 300^\circ \]', '5*pi/3', platz=5),
  t(r'\(1.7\pi\)', r'\(306^\circ\)', r'Auch neben einer Dezimalzahl steht \(\pi\) für \(180^\circ\):\[ 1.7 \cdot 180^\circ = 306^\circ \]', '1.7*pi', platz=5),
 ]),

 dict(id='k10', kompetenz='5.1-2', stufe='kern', titel='Mit dem Rechner umrechnen', rechner=True, lernen='p2',
  auftrag='Rechne in das andere Mass um. Runde Radiant auf drei Dezimalen und Grad auf eine Dezimale. Ohne Gradzeichen ist immer Radiant gemeint.', teile=[
  t(r'\(17.3^\circ\)', r'\(0.302\text{ rad}\)', r'Zu Radiant gehört der Faktor \(\frac{\pi}{180}\).<br>[[17.3×π÷180|0.3019419606]]<br>Kontrolle: Ein spitzer Winkel hat in Radiant höchstens rund \(1.57\).', 'radians(17.3)', platz=7),
  t(r'\(5.5\)', r'\(315.1^\circ\)', r'Zu Grad gehört der Faktor \(\frac{180}{\pi}\).<br>[[5.5×180÷π|315.1267873]]<br>Kontrolle: \(5.5\) ist etwas kleiner als \(2\pi \approx 6.28\), der Winkel also etwas kleiner als die volle Drehung.', '5.5', platz=7),
  t(r'\(0.04\)', r'\(2.3^\circ\)', r'Es steht kein Gradzeichen da, also ist es Radiant.<br>[[0.04×180÷π|2.291831181]]<br>Vier Hundertstel Grad wären ein ganz anderer, viel kleinerer Winkel.', '0.04', platz=7),
 ]),

 dict(id='k11', kompetenz='5.1-2', stufe='kern', titel='Bogen, Radius, Winkel', rechner=True, lernen='p3', bild=sektor(), terme=False,
  auftrag=r'Zum Winkel \(\varphi\) am Mittelpunkt \(M\) gehört der Bogen \(b\) auf dem Kreis mit dem Radius \(r\). Das Bild zeigt nur die Bezeichnungen.', teile=[
  t(r'\(r = 5\text{ cm}\), \(\varphi = 0.8\text{ rad}\). Berechne \(b\).', r'\(b = 4\text{ cm}\)',
    r'Ein Winkel von \(1\text{ rad}\) schneidet einen Bogen heraus, der so lang ist wie der Radius. Hier ist der Bogen \(0.8\)-mal so lang:\[ b = r \cdot \varphi = 5 \cdot 0.8 = 4 \]', '5*0.8', werte=dict(r='5', varphi='0.8'), platz=8),
  t(r'\(r = 16\text{ cm}\), \(b = 36\text{ cm}\). Berechne \(\varphi\) in Radiant und auf eine Dezimale in Grad.', r'\(\varphi = 2.25\text{ rad} \approx 128.9^\circ\)',
    r'Radiant sagt, wie oft der Radius im Bogen Platz hat:\[ \varphi = \frac{b}{r} = \frac{36}{16} = 2.25 \]In Grad:<br>[[2.25×180÷π|128.9155039]]', '36/16', werte=dict(r='16', b='36', varphi='36/16'), platz=8),
  t(r'\(b = 21\text{ cm}\), \(\varphi = 1.4\text{ rad}\). Berechne \(r\).', r'\(r = 15\text{ cm}\)', r'Aus \(b = r \cdot \varphi\) folgt\[ r = \frac{b}{\varphi} = \frac{21}{1.4} = 15 \]', '21/1.4', werte=dict(b='21', varphi='1.4', r='15'), platz=8),
  t(r'\(r = 3\text{ m}\), \(b = 2\pi\text{ m}\). Berechne \(\varphi\) in Grad.', r'\(\varphi = 120^\circ\)',
    r'Zuerst in Radiant, dann umrechnen:\[ \varphi = \frac{b}{r} = \frac{2\pi}{3} \]\[ \frac{2 \cdot 180^\circ}{3} = 120^\circ \]', '2*pi/3', werte=dict(r='3', b='2*pi', varphi='2*pi/3'), platz=8),
 ]),

 dict(id='k12', kompetenz='5.1-2', stufe='kern', titel='Vier Strahlen', rechner=False, lernen='p4', bild=strahlen(), terme=False,
  auftrag=r'\(\angle ASC\) heisst: Der Scheitel ist \(S\), die Schenkel gehen durch \(A\) und durch \(C\). Bestimme die Grösse in Radiant, als Vielfaches von \(\pi\), und die Winkelart. \(A\), \(S\) und \(D\) liegen auf einer Geraden.', teile=[
  t(r'\(\angle ASC\)', r'\(\frac{19\pi}{30}\), stumpf', r'Zum Winkel \(\angle ASB\) kommt ein rechter Winkel dazu:\[ \frac{2\pi}{15} + \frac{\pi}{2} = \frac{4\pi}{30} + \frac{15\pi}{30} = \frac{19\pi}{30} \]Das liegt zwischen \(\frac{\pi}{2}\) und \(\pi\).', '2*pi/15 + pi/2', platz=8),
  t(r'\(\angle CSD\)', r'\(\frac{11\pi}{30}\), spitz', r'\(\angle ASD\) ist gestreckt, misst also \(\pi\). Davon bleibt übrig:\[ \pi - \frac{19\pi}{30} = \frac{11\pi}{30} \]', 'pi - 2*pi/15 - pi/2', platz=8),
  t(r'Der grössere der beiden Winkel zwischen \(SB\) und \(SD\)', r'\(\frac{17\pi}{15}\), überstumpf', r'Der kleinere ist der Nebenwinkel von \(\angle ASB\):\[ \pi - \frac{2\pi}{15} = \frac{13\pi}{15} \]Beide zusammen sind eine volle Drehung:\[ 2\pi - \frac{13\pi}{15} = \frac{17\pi}{15} \]', '2*pi - (pi - 2*pi/15)', platz=8),
 ]),

 dict(id='k13', kompetenz='5.1-2', stufe='kern', titel='Zuordnen: Winkelart', rechner=False, lernen='p4',
  auftrag='Welche Art von Winkel ist es? Entscheide, ohne in Grad umzurechnen. Ein Begriff bleibt übrig.', auswahl=['spitz', 'recht', 'stumpf', 'gestreckt', 'überstumpf'], teile=[
  t(r'\(\displaystyle \frac{7\pi}{15}\)', 'spitz', r'Der rechte Winkel ist die Hälfte von \(\pi\). Der Bruch \(\frac{7}{15}\) ist kleiner als \(\frac{1}{2}\), denn \(2 \cdot 7 = 14 \lt 15\).', 'winkelart(7*pi/15)'),
  t(r'\(1.6\text{ rad}\)', 'stumpf', r'Der rechte Winkel misst \(\frac{\pi}{2} \approx 1.571\). Mit \(1.6\) ist der Winkel knapp grösser.', 'winkelart(1.6)'),
  t(r'\(\displaystyle \frac{3\pi}{6}\)', 'recht', r'Gekürzt ist \(\frac{3\pi}{6} = \frac{\pi}{2}\).', 'winkelart(3*pi/6)'),
  t(r'\(3.2\text{ rad}\)', 'überstumpf', r'Der gestreckte Winkel misst \(\pi \approx 3.142\). Mit \(3.2\) ist der Winkel knapp grösser.', 'winkelart(3.2)'),
 ]),

 dict(id='k14', kompetenz='5.1-2', stufe='kern', titel='Behauptungen zum Bogenmass', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Ein Viertel einer vollen Drehung misst \(\frac{\pi}{4}\).', 'Falsch', r'Die volle Drehung ist \(2\pi\) und nicht \(\pi\). Ein Viertel davon ist \(\frac{2\pi}{4} = \frac{\pi}{2}\).', '2*pi/4 == pi/4'),
  t(r'Ein Winkel von \(3\text{ rad}\) ist stumpf.', 'Richtig', r'\(3\) liegt zwischen \(\frac{\pi}{2} \approx 1.57\) und \(\pi \approx 3.14\).', 'pi/2 < 3 < pi'),
  t('Auf einem Kreis mit doppeltem Radius misst der gleiche Mittelpunktswinkel doppelt so viele Radiant.', 'Falsch', r'Der Bogen wird doppelt so lang, der Radius aber auch. Das Verhältnis \(\frac{b}{r}\) bleibt gleich, und nur dieses zählt.', '(2*1.3)/2 == 2*1.3', werte=dict(b='1.3', r='1')),
  t(r'\(\frac{2\pi}{9}\) und \(\frac{5\pi}{18}\) ergänzen sich zu einem rechten Winkel.', 'Richtig', r'Auf den Nenner \(18\) bringen:\[ \frac{4\pi}{18} + \frac{5\pi}{18} = \frac{9\pi}{18} = \frac{\pi}{2} \]', 'gleich(2*pi/9 + 5*pi/18, pi/2)'),
 ]),

 dict(id='k15', kompetenz='5.1-2', stufe='kern', titel='Drei Geraden durch einen Punkt', rechner=False, lernen='p5', bild=drei_geraden(), terme=False,
  auftrag=r'Drei Geraden schneiden sich in einem Punkt. Es ist \(\alpha = \frac{3\pi}{20}\) und \(\beta = 81^\circ\).',
  werte=dict(alpha='3*pi/20', beta='radians(81)', gamma='radians(72)', delta='radians(27)', varepsilon='radians(99)'), teile=[
  t(r'\(\gamma\) in Grad', r'\(\gamma = 72^\circ\)', r'Zuerst alles in dasselbe Mass bringen: \(\alpha = \frac{3 \cdot 180^\circ}{20} = 27^\circ\). Die drei Winkel über der Geraden ergeben zusammen einen gestreckten Winkel:\[ \gamma = 180^\circ - 27^\circ - 81^\circ = 72^\circ \]', 'pi - 3*pi/20 - radians(81)', platz=8),
  t(r'\(\delta\) in Grad', r'\(\delta = 27^\circ\)', r'\(\delta\) liegt \(\alpha\) gegenüber. Scheitelwinkel sind gleich gross, also \(\delta = \alpha = 27^\circ\).', '3*pi/20', platz=8),
  t(r'\(\varepsilon\) in Radiant, als Vielfaches von \(\pi\)', r'\(\varepsilon = \frac{11\pi}{20}\)', r'Der grosse Bogen umfasst \(\gamma\) und \(\delta\):\[ \varepsilon = 72^\circ + 27^\circ = 99^\circ \]\[ \frac{99}{180} \cdot \pi = \frac{11\pi}{20} \]Kontrolle: \(\varepsilon\) und \(\beta\) sind Nebenwinkel, und \(99^\circ + 81^\circ = 180^\circ\).', 'pi - radians(81)', platz=8),
 ]),

 dict(id='k16', kompetenz='5.1-2', stufe='kern', titel='Winkel an Parallelen', rechner=False, lernen='p5', bild=parallelen(), terme=False, lang=True,
  auftrag=r'Die Gerade \(s\) schneidet zwei Geraden \(g\) und \(h\). Das Bild gehört zu a).', teile=[
  t(r'\(g\) und \(h\) sind parallel. Wie gross ist \(\varphi\) in Grad?', r'\(\varphi = 132^\circ\)',
    r'Umrechnen: \(\frac{4 \cdot 180^\circ}{15} = 48^\circ\). An \(h\) liegt rechts neben \(\varphi\) der Stufenwinkel, er misst ebenfalls \(48^\circ\). Sein Nebenwinkel ist \(\varphi\):\[ \varphi = 180^\circ - 48^\circ = 132^\circ \]', 'pi - 4*pi/15', werte=dict(varphi='radians(132)'), platz=10),
  t(r'Zwei Stufenwinkel messen \(\frac{13\pi}{30}\) und \(78^\circ\). Sind \(g\) und \(h\) parallel?', r'Ja, denn \(\frac{13\pi}{30} = 78^\circ\)',
    r'Im gleichen Mass vergleichen:\[ \frac{13 \cdot 180^\circ}{30} = 13 \cdot 6^\circ = 78^\circ \]Die beiden Stufenwinkel sind gleich gross. Daraus folgt umgekehrt, dass die Geraden parallel sind.', '(radians(78), gleich(13*pi/30, radians(78)))', platz=10),
  t(r'\(g\) und \(h\) sind parallel. Zwei Wechselwinkel messen \(4x\) und \(x + \frac{\pi}{4}\). Wie gross ist \(x\) in Radiant?', r'\(x = \frac{\pi}{12}\)',
    r'Wechselwinkel an Parallelen sind gleich gross:\[ 4x = x + \frac{\pi}{4} \]\[ 3x = \frac{\pi}{4} \]\[ x = \frac{\pi}{12} \]Probe: Beide Winkel messen \(4 \cdot \frac{\pi}{12} = \frac{\pi}{3}\).', '(pi/4)/3', platz=10),
 ]),

 # ══ Vertiefung (4 Aufgaben, 10 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='5.1-1', stufe='vertiefung', titel='Genau so lang wie die Wurzel', rechner=False, lernen='p7', karo=75, lang=True,
  auftrag='Zeichne mit Karopapier, Lineal und Zirkel eine Strecke, die genau so lang ist. Abmessen einer gerundeten Dezimalzahl zählt nicht.', teile=[
  t(r'\(\sqrt{13}\text{ cm}\)', wurzelstrecke(3, 2, None, '√13 cm'),
    r'Eine Summe von zwei Quadratzahlen suchen: \(13 = 3^2 + 2^2\). Nach Pythagoras hat das rechtwinklige Dreieck mit den Katheten \(3\text{ cm}\) und \(2\text{ cm}\) die Hypotenuse \(\sqrt{13}\text{ cm}\).', "gleich(hypot(3, 2)**2, 13) and wurzelstrecke(3, 2, None, '√13 cm')", platz=0, terme=False),
  t(r'\(\sqrt{7}\text{ cm}\)', wurzelstrecke(3, sqrt(7), 4, '√7 cm'),
    r'\(7\) ist keine Summe von zwei Quadratzahlen, aber eine Differenz: \(7 = 4^2 - 3^2\). Die Strecke wird also eine Kathete.<br>Vorgehen: \(3\text{ cm}\) abtragen, am einen Ende den rechten Winkel zeichnen. Um das andere Ende mit dem Zirkel einen Bogen mit dem Radius \(4\text{ cm}\) ziehen, bis er den vertikalen Schenkel trifft.', "gleich(4**2 - 3**2, 7) and wurzelstrecke(3, sqrt(7), 4, '√7 cm')", platz=0, terme=False),
 ]),

 dict(id='v2', kompetenz='5.1-1', stufe='vertiefung', titel='Formeln auf die Probe stellen', rechner=False, lernen='p8', bild=ring(), lang=True, terme=False,
  auftrag=r'Für die Fläche \(A\) des Rings zwischen zwei Kreisen mit den Radien \(R\) und \(r\) schlägt jemand drei Formeln vor:<br>(1) \(A = \pi R^2 - \pi r^2\) &emsp; (2) \(A = \pi (R - r)^2\) &emsp; (3) \(A = \pi R^2 - r^2\)', teile=[
  t(r'Welche Fläche muss eine richtige Formel für \(r = 0\) geben, und welche für \(r = R\)?', r'\(\pi R^2\) für \(r = 0\) und \(0\) für \(r = R\)',
    r'Für \(r = 0\) gibt es kein Loch, der Ring ist der ganze Kreis. Für \(r = R\) ist das Loch so gross wie der Kreis, vom Ring bleibt nichts.', '(pi*R**2, None, 0)', platz=14, werte=dict(r=['0', 'R'])),
  t('Welche Formel scheidet damit aus?', 'Formel (3)',
    r'Für \(r = 0\) geben alle drei \(\pi R^2\). Für \(r = R\) geben (1) und (2) den Wert \(0\). Formel (3) gibt \(\pi R^2 - R^2\), und das ist nicht \(0\).', 'ausgeschieden()', platz=14, werte=dict(r=['0', 'R'])),
  t(r'Rechne mit \(R = 2\) und \(r = 1\) und entscheide, welche der beiden anderen Formeln falsch ist.', r'Formel (2). Sie gibt \(\pi\), richtig ist \(3\pi\).',
    r'Formel (1) gibt \(4\pi - \pi = 3\pi\), Formel (2) gibt \(\pi \cdot 1^2 = \pi\). Der innere Kreis hat die Fläche \(\pi\), der ganze Kreis \(4\pi\). Für den Ring bleibt \(4\pi - \pi = 3\pi\).<br>Formel (2) hat beide Sonderfälle bestanden und ist trotzdem falsch. Eine Formel, die dort versagt, ist sicher falsch. Eine Formel, die besteht, ist noch nicht bewiesen.', '(ringformel(2, 2, 1), ringformel(1, 2, 1))', platz=20, werte=dict(R='2', r='1')),
 ]),

 dict(id='v3', kompetenz='5.1-2', stufe='vertiefung', titel='Einmal rundherum', rechner=False, lernen='p3', bild=sektor(), terme=False,
  auftrag=r'Der Umfang \(U\) eines Kreissektors besteht aus zwei Radien und dem Bogen. Der Winkel \(\varphi\) ist in Radiant angegeben. Das Bild zeigt nur die Bezeichnungen.', teile=[
  t(r'\(r = 8\text{ cm}\), \(\varphi = 1.5\). Berechne \(U\).', r'\(U = 28\text{ cm}\)', r'Der Bogen ist \(b = r \cdot \varphi = 8 \cdot 1.5 = 12\), also\[ U = 2 \cdot 8 + 12 = 28 \]', '2*8 + 8*1.5', werte=dict(r='8', varphi='1.5', b='12'), platz=12),
  t(r'\(U = 45\text{ cm}\), \(\varphi = 2.5\). Berechne \(r\).', r'\(r = 10\text{ cm}\)', r'Der Bogen ist \(2.5r\):\[ 2r + 2.5r = 45 \]\[ 4.5r = 45 \]\[ r = 10 \]', '45/(2 + 2.5)', werte=dict(U='45', varphi='2.5', r='10'), platz=12),
  t(r'\(U = 19.2\text{ cm}\), \(r = 6\text{ cm}\). Berechne \(\varphi\) in Radiant.', r'\(\varphi = 1.2\text{ rad}\)', r'Für den Bogen bleibt \(b = 19.2 - 2 \cdot 6 = 7.2\).\[ \varphi = \frac{b}{r} = \frac{7.2}{6} = 1.2 \]', '(19.2 - 12)/6', werte=dict(U='19.2', r='6', varphi='1.2', b='7.2'), platz=12),
 ]),

 dict(id='v4', kompetenz='5.1-2', stufe='vertiefung', titel='Ganz in Radiant', rechner=False, lernen='p2', terme=False, lang=True,
  auftrag=r'Rechne ohne Umweg über Grad. Winkel sind gekürzte Vielfache von \(\pi\).', teile=[
  t(r'In einem Dreieck ist \(\beta\) doppelt so gross wie \(\alpha\), und \(\gamma\) ist um \(\frac{\pi}{6}\) grösser als \(\beta\). Bestimme alle drei Winkel.', r'\(\alpha = \frac{\pi}{6}\), \(\beta = \frac{\pi}{3}\), \(\gamma = \frac{\pi}{2}\)',
    r'Die Winkelsumme im Dreieck ist \(\pi\). Mit \(\beta = 2\alpha\) und \(\gamma = 2\alpha + \frac{\pi}{6}\):\[ \alpha + 2\alpha + 2\alpha + \frac{\pi}{6} = \pi \]\[ 5\alpha = \frac{5\pi}{6} \]\[ \alpha = \frac{\pi}{6} \]Daraus \(\beta = 2 \cdot \frac{\pi}{6} = \frac{\pi}{3}\) und \(\gamma = \frac{\pi}{3} + \frac{\pi}{6} = \frac{\pi}{2}\). Das Dreieck ist rechtwinklig.', '((pi - pi/6)/5, 2*(pi - pi/6)/5, 2*(pi - pi/6)/5 + pi/6)', werte=dict(alpha='pi/6', beta='pi/3', gamma='pi/2'), platz=34),
  t(r'Zwei Nebenwinkel unterscheiden sich um \(\frac{2\pi}{5}\). Wie gross sind sie?', r'\(\frac{3\pi}{10}\) und \(\frac{7\pi}{10}\)',
    r'Der kleinere Winkel heisst \(x\), der grössere ist \(x + \frac{2\pi}{5}\). Nebenwinkel ergeben zusammen \(\pi\):\[ 2x + \frac{2\pi}{5} = \pi \]\[ 2x = \frac{3\pi}{5} \]\[ x = \frac{3\pi}{10} \]Der grössere Winkel misst \(\pi - \frac{3\pi}{10} = \frac{7\pi}{10}\).', '((pi - 2*pi/5)/2, (pi + 2*pi/5)/2)', werte=dict(x='3*pi/10'), platz=34),
 ]),

 # ══ Zusatz (1 Aufgabe, 3 Teile) ═══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='5.1-2', stufe='zusatz', titel='Nebeneinander durch die Kurve', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Kim und Lou fahren mit dem Velo nebeneinander durch eine Kurve. Beide Spuren sind Kreisbogen mit demselben Mittelpunkt und demselben Winkel \(\varphi\). Lou fährt innen auf dem Radius \(r\), Kim aussen, überall im Abstand \(s\) von Lous Spur.', teile=[
  t(r'Es ist \(r = 20\text{ m}\), \(s = 0.8\text{ m}\) und \(\varphi = 1.25\text{ rad}\). Wie viel weiter als Lou fährt Kim?', r'\(1\text{ m}\)',
    r'Kims Radius ist \(20 + 0.8 = 20.8\) Meter.\[ 20.8 \cdot 1.25 = 26 \]\[ 20 \cdot 1.25 = 25 \]Kim fährt \(26 - 25 = 1\) Meter weiter.', '(20 + 0.8)*1.25 - 20*1.25', werte=dict(r='20', s='0.8', varphi='1.25'), platz=20),
  t(r'Stelle eine Formel für den Unterschied \(d\) der beiden Wege auf und vereinfache sie. Welche der Grössen \(r\), \(s\) und \(\varphi\) spielt keine Rolle?', r'\(d = s \cdot \varphi\), der Radius \(r\) spielt keine Rolle',
    r'Aussen ist der Radius \(r + s\):\[ d = (r + s) \cdot \varphi - r \cdot \varphi \]Ausmultipliziert fällt \(r \cdot \varphi\) weg:\[ d = r \cdot \varphi + s \cdot \varphi - r \cdot \varphi = s \cdot \varphi \]In einer engen und in einer weiten Kurve ist der Unterschied bei gleichem Winkel also gleich gross.', '((20 + 0.8)*1.25 - 20*1.25, None)', werte=dict(r='20', s='0.8', varphi='1.25', d='1'), platz=24),
  t(r'In einer anderen Kurve ist der Abstand \(s = 0.75\text{ m}\), und Kim fährt \(1.8\text{ m}\) weiter als Lou. Wie gross ist \(\varphi\), in Radiant und auf eine Dezimale in Grad?', r'\(\varphi = 2.4\text{ rad} \approx 137.5^\circ\)',
    r'Aus \(d = s \cdot \varphi\) folgt\[ \varphi = \frac{d}{s} = \frac{1.8}{0.75} = 2.4 \]In Grad:<br>[[2.4×180÷π|137.5098708]]<br>Den Radius braucht man nicht.', '1.8/0.75', werte=dict(d='1.8', s='0.75', varphi='2.4'), platz=20),
 ]),

 # ══ Anwendungen (4 Aufgaben, 11 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='5.1-1', stufe='anwendung', niveau='einfach', titel='Offerte für die Fassade', rechner=False, lernen='p8', bild=fassade(),
  auftrag=r'Eine Malerin schätzt die Vorderseite eines Hauses nach einem Foto. Die Haustür ist \(2\text{ m}\) hoch.', teile=[
  t('Schätze die Höhe und die Breite der Fassade auf ganze Meter.', r'\(h \approx 8\text{ m}\), \(b \approx 14\text{ m}\)',
    r'Die Tür ist der Massstab. Sie hat in der Höhe rund \(4\)-mal Platz und in der Breite rund \(7\)-mal:\[ h \approx 4 \cdot 2 = 8 \]\[ b \approx 7 \cdot 2 = 14 \]Ein Meter mehr oder weniger ist bei einer Schätzung in Ordnung.', '(4*2, 7*2)', werte=dict(h='8', b='14')),
  t(r'In der Offerte stehen \(340\text{ m}^2\) für diese Fassade, Fenster und Tür mitgezählt. Beurteile die Zahl.', r'Nicht plausibel, es sind rund \(110\text{ m}^2\), sicher weniger als \(140\text{ m}^2\)',
    r'\[ A \approx 8 \cdot 14 = 112 \]Die Offerte nennt rund das Dreifache. Selbst mit \(9\) und \(15\) Metern wären es nur \(9 \cdot 15 = 135\) Quadratmeter. Die Ungenauigkeit der Schätzung erklärt den Unterschied nicht.', '(round(8*14, -1), round(9*15, -1), 340 > 2*9*15)', werte=dict(A='112')),
 ]),

 dict(id='a2', kompetenz='5.1-1', stufe='anwendung', niveau='mittel', titel='Steg zwischen zwei Bohrungen', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'In eine Metallplatte werden zwei Löcher gebohrt, mit den Durchmessern \(30\text{ mm}\) und \(24\text{ mm}\). Die Mittelpunkte liegen horizontal \(45\text{ mm}\) und vertikal \(28\text{ mm}\) auseinander. Zwischen den Löchern bleibt ein Steg stehen, an der schmalsten Stelle ist er \(w\) breit.', teile=[
  t('Zeichne eine beschriftete Skizze mit den Mittelpunkten und dem Steg.', bohrungen(45, 28, 30, 24),
    r'Die schmalste Stelle liegt auf der Verbindung der Mittelpunkte. Diese Strecke ist die Hypotenuse eines rechtwinkligen Dreiecks mit den Katheten \(45\text{ mm}\) und \(28\text{ mm}\).', 'bohrungen(45, 28, 30, 24)', platz=50),
  t(r'Berechne \(w\).', r'\(w = 26\text{ mm}\)',
    r'Der Abstand der Mittelpunkte ist\[ d = \sqrt{45^2 + 28^2} = \sqrt{2809} = 53 \]Davon liegen zwei Radien in den Löchern. Vorsicht, gegeben sind die Durchmesser:\[ w = 53 - 15 - 12 = 26 \]Plausibel: Der Abstand \(53\) ist etwas grösser als \(45\), und der Steg ist kürzer als dieser Abstand.', 'hypot(45, 28) - 30/2 - 24/2', werte=dict(d='53', w='26')),
  t(r'Das kleinere Loch wird vergrössert, die Mittelpunkte bleiben. Der Steg muss mindestens \(18\text{ mm}\) breit sein. Wie gross darf der Durchmesser \(D\) höchstens werden?', r'\(D = 40\text{ mm}\)',
    r'Vom Abstand bleiben für den Radius des zweiten Lochs\[ 53 - 15 - 18 = 20 \]Der Durchmesser ist doppelt so gross: \(D = 2 \cdot 20 = 40\).', '2*(hypot(45, 28) - 15 - 18)', werte=dict(D='40')),
 ]),

 dict(id='a3', kompetenz='5.1-2', stufe='anwendung', niveau='mittel', titel='Schrittmotor im 3D-Drucker', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Ein Schrittmotor dreht sich in \(200\) gleich grossen Schritten einmal rundherum. Auf der Achse sitzt eine Scheibe mit dem Radius \(9\text{ mm}\). Sie zieht einen Riemen, der nicht rutscht.', teile=[
  t(r'Wie gross ist ein Schritt, in Grad und in Radiant als Vielfaches von \(\pi\)?', r'\(1.8^\circ\), in Radiant \(\frac{\pi}{100}\)', r'Die volle Drehung durch \(200\) teilen:\[ \frac{360^\circ}{200} = 1.8^\circ \]\[ \frac{2\pi}{200} = \frac{\pi}{100} \]', '(radians(360/200), 2*pi/200)', platz=13),
  t('Wie weit rückt der Riemen bei einem Schritt vor? Runde auf zwei Dezimalen.', r'\(0.28\text{ mm}\)', r'Der Riemen rückt um die Bogenlänge vor. Mit dem Winkel in Radiant ist das Radius mal Winkel:\[ b = 9 \cdot \frac{\pi}{100} \approx 0.28 \][[9×π÷100|0.2827433388]]', '9*2*pi/200', werte=dict(b='9*pi/100'), platz=13),
  t(r'Der Druckkopf soll um \(120\text{ mm}\) vorrücken. Wie viele Schritte sind das ungefähr? Rechne mit dem ungerundeten Wert aus b) und runde auf ganze.', r'\(424\) Schritte', r'Weg durch Weg pro Schritt, mit dem ungerundeten Wert:<br>[[120÷(9×π÷100)|424.4131816]]<br>Kontrolle: Bei einer vollen Drehung rückt der Riemen um \(2\pi \cdot 9 \approx 57\) Millimeter vor. Für \(120\text{ mm}\) braucht es etwas mehr als zwei Drehungen, also etwas mehr als \(400\) Schritte.', '120/(9*2*pi/200)', platz=13),
 ]),

 dict(id='a4', kompetenz='5.1-2', stufe='anwendung', niveau='anspruchsvoll', titel='Wie fein sieht das Auge?', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Ein gutes Auge trennt zwei Striche noch, wenn die Blickrichtungen zu ihnen einen Winkel von mindestens einer Bogenminute bilden. Eine Bogenminute ist \(\frac{1}{60}\) Grad. Der Winkel ist so klein, dass du den Abstand der Striche als Kreisbogen um das Auge rechnen darfst.', teile=[
  t(r'Wie viel ist eine Bogenminute in Radiant, als Vielfaches von \(\pi\)?', r'\(\frac{\pi}{10\,800}\)', r'\[ \frac{1}{60} \cdot \frac{\pi}{180} = \frac{\pi}{10\,800} \]', 'radians(1/60)', platz=13),
  t(r'Wie weit auseinander müssen zwei Striche auf einer Tafel sein, damit man sie aus \(6\text{ m}\) Entfernung trennt? Runde auf Hundertstelmillimeter.', r'\(1.75\text{ mm}\)',
    r'Skizze: Das Auge ist der Mittelpunkt, die Entfernung der Radius, der Abstand der Striche der Bogen. In Millimetern ist \(r = 6000\).\[ b = 6000 \cdot \frac{\pi}{10\,800} \approx 1.75 \][[6000×π÷10800|1.745329252]]', '6000*radians(1/60)', werte=dict(r='6000', b='6000*pi/10800'), platz=13),
  t(r'Auf einem Messzylinder liegen die Striche \(0.8\text{ mm}\) auseinander. Bis zu welcher Entfernung kann man sie trennen? Runde auf Zentimeter.', r'\(2.75\text{ m}\)',
    r'Jetzt ist der Bogen bekannt und der Radius gesucht:\[ r = \frac{b}{\varphi} = 0.8 : \frac{\pi}{10\,800} \approx 2750 \][[0.8÷(π÷10800)|2750.197417]]<br>Das sind \(2750\text{ mm}\), also \(2.75\text{ m}\). Plausibel: Die Striche liegen etwa halb so weit auseinander wie in b), und die Entfernung ist etwa halb so gross.', '0.8/radians(1/60)/1000', werte=dict(b='0.8', varphi='pi/10800', r='0.8/(pi/10800)'), platz=13),
 ]),
]
