r"""Lernpfad 4.3 Vektorgeometrie (Schwerpunktfach): Vektoren und Operationen, Polarform, Linearkombinationen, Skalarprodukt, Geraden,
Längen, Winkel und Abstände. Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen.

Abgrenzung: Ebenen gehören zu 4.3d, Körper ohne Vektoren zu 4.1 und 4.2. Das Vektorprodukt wird nie vorausgesetzt.

Schreibweise  \v{3; -1; 2} in den Texten dieser Datei wird zum Spaltenvektor (pmatrix), siehe satz().
HILFEN        winkel(a, b) in Grad; fuss, abstand (Punkt und Gerade); schnitt (Koordinaten als Tupel), lage, windschief (zwei Geraden); auf(P, A, u) Punktprobe;
              faktoren(c, a, b) Zahlen der Linearkombination; anteile(c, a, b) die beiden Teilvektoren; polar(a); besonders(A, u) Lage im
              Koordinatensystem; beziehung(a, b); oft(f) stimmt eine Aussage immer oder nie; art(f) Zahl, Vektor oder nicht definiert;
              viereck(P, Q, R, S); dreieck(A, B, C); ecke(v) Endpunkt am Quader. Alle rechnen aus den Angaben, unabhängig vom Lösungsweg.
pkt(A=(…), …) liefert für werte alle Punkte, Ortsvektoren, Verbindungsvektoren und Strecken zu den genannten Punkten.
"""
import math
import re

import numpy as np

from lernpfad_bild import (BLAU, GITTER, GRAU, GRUEN, HALO, LILA, ORANGE, SCHWARZ, Raum, bogen, figur, graph_frei, kreis, kursiv, name, rechterwinkel, schrift,
                           strecke, tafel, vektorname, vieleck, zug)

SEITE = dict(datei='lernpfade/vektorgeometrie.html', nr='4.3', titel='Zwei- und dreidimensionale Vektorgeometrie', matrix='s4b', nav='s4-3a',
             lead='§A Aufgaben mit §T Teilaufgaben, vom ersten Pfeil über Polarform, Linearkombination und Skalarprodukt bis zu Geraden, Winkeln und '
                  'Abständen im Raum. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Satz des Pythagoras, Sinus und Cosinus mit exakten Werten, zum Beispiel \(\cos 60^\circ = \frac{1}{2}\), '
                       'und lineare Gleichungssysteme mit zwei Unbekannten.',
             vorlink=[('Themenseite Einheitskreis', 'grundlagen/g5-4-einheitskreis.html'),
                      ('Themenseite Lineare Gleichungssysteme', 'grundlagen/g2-3-lineare-gleichungssysteme.html')],
             kurz=['Vektoren und Operationen', 'Polarkoordinaten', 'Zerlegen, Linearkombinationen', 'Begriffe und Raumpunkte', 'Komponenten, Skalarprodukt',
                   'Geraden', 'Längen, Winkel, Abstände'],
             anwendung='Hier sind die Kompetenzen gemischt. Zeichne zuerst eine Skizze und überlege, welche Vektoren du brauchst.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[30, 25, 38, 29, 38, 62, 95], vertiefung=[8, 10, 14, 0, 20, 14, 22], zusatz=[0, 0, 6, 0, 7, 0, 12], anwendung=65)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.3-1'): 11, ('kern', '4.3-2'): 7, ('kern', '4.3-3'): 13, ('kern', '4.3-4'): 13, ('kern', '4.3-5'): 14, ('kern', '4.3-6'): 20,
          ('kern', '4.3-7'): 22, ('vertiefung', '4.3-1'): 3, ('vertiefung', '4.3-2'): 2, ('vertiefung', '4.3-3'): 2, ('vertiefung', '4.3-5'): 4,
          ('vertiefung', '4.3-6'): 2, ('vertiefung', '4.3-7'): 3, ('zusatz', '4.3-3'): 1, ('zusatz', '4.3-5'): 1, ('zusatz', '4.3-7'): 1, ('anwendung', ''): 11}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/vektorgeometrie.html#thema={n}') for n in range(1, 18)}


def satz(s):
    r"""\v{3; -1; 2} → Spaltenvektor."""
    return re.sub(r'\\v\{((?:[^{}]|\{[^{}]*\})*)\}', lambda m: r'\begin{pmatrix} ' + r' \\ '.join(x.strip() for x in m[1].split(';')) + r' \end{pmatrix}', s)


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    return dict(text=satz(text), resultat=satz(resultat), loesung=satz(loesung), pruefung=pruefung, **(dict(werte=werte) if werte else {}), **mehr)


def pkt(**punkte):
    w = {}
    liste = lambda p: ', '.join(map(str, p))
    for n, p in punkte.items():
        w[n], w['vec_r_' + n] = f'punkt({liste(p)})', f'v({liste(p)})'
        for m, q in punkte.items():
            if m != n:
                w[f'vec_{n}{m}'] = f'v({liste(q)}) - v({liste(p)})'
                w[f'str_{n}{m}'] = f'norm(v({liste(q)}) - v({liste(p)}))'
    return w


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
NULL = 1e-9
norm = lambda a: float(np.linalg.norm(a))


def kollinear(a, b):
    return abs(abs(float(np.dot(a, b))) - norm(a) * norm(b)) < NULL * max(1, norm(a) * norm(b))


def winkel(a, b):
    return math.degrees(math.acos(float(np.dot(a, b)) / norm(a) / norm(b)))


def fuss(p, a, u):
    return tuple(a + float(np.dot(p - a, u)) / float(np.dot(u, u)) * u)


def abstand(p, a, u):
    return norm(p - np.array(fuss(p, a, u)))


def auf(p, a, u):
    return abstand(p, a, u) < NULL


def _naechste(a, u, b, w):
    """Parameter t, s der beiden Punkte, die sich am nächsten kommen (Richtungen nicht kollinear)."""
    return np.linalg.solve(np.array([[u @ u, -(u @ w)], [u @ w, -(w @ w)]]), np.array([(b - a) @ u, (b - a) @ w]))


def windschief(a, u, b, w):
    t_, s_ = _naechste(a, u, b, w)
    return norm(b + s_ * w - a - t_ * u)


def schnitt(a, u, b, w):
    t_, s_ = _naechste(a, u, b, w)
    if norm(b + s_ * w - a - t_ * u) > NULL:
        raise ValueError('kein Schnittpunkt')
    return tuple(a + t_ * u)


def lage(a, u, b, w):
    if kollinear(u, w):
        return 'identisch' if auf(b, a, u) else 'echt parallel'
    return 'windschief' if windschief(a, u, b, w) > NULL else 'schneidend'


def faktoren(c, *basis):
    m = np.array(basis, float).T
    x, *_ = np.linalg.lstsq(m, c, rcond=None)
    if norm(m @ x - c) > NULL:
        raise ValueError('keine Linearkombination')
    return tuple(float(z) for z in x)


def anteile(c, a, b):
    r, s = faktoren(c, a, b)
    return r * a, s * b


def zerlegbar(c, *basis):
    try:
        faktoren(c, *basis)
        return True
    except ValueError:
        return False


def polar(a):
    return norm(a), math.degrees(math.atan2(a[1], a[0])) % 360


BESONDERS = [r'geht durch den Ursprung', r'liegt in der \(xz\)-Ebene', r'ist parallel zur \(z\)-Achse', r'ist parallel zur \(xy\)-Ebene', 'nichts davon']


def besonders(a, u):
    ja = [auf(0 * a, a, u), a[1] == u[1] == 0, u[0] == u[1] == 0 and not auf(0 * a, a, u), u[2] == 0 and a[2] != 0]
    assert sum(ja) <= 1, 'mehrdeutig'
    return BESONDERS[ja.index(True) if any(ja) else 4]


BEZIEHUNG = ['gleich', 'Gegenvektoren', 'kollinear, aber verschieden lang', 'gleich lang, aber nicht kollinear']


def beziehung(a, b):
    lang = abs(norm(a) - norm(b)) < NULL
    if kollinear(a, b):
        return BEZIEHUNG[2] if not lang else BEZIEHUNG[0] if norm(a - b) < NULL else BEZIEHUNG[1]
    return BEZIEHUNG[3] if lang else ''


OFT = ['stimmt immer', 'stimmt nie', 'kommt auf die Vektoren an']


def oft(f):
    """Prüft eine Aussage an vielen Paaren, auch an gleich gerichteten, entgegengesetzten und senkrechten."""
    a = np.array([3., 1.])
    paare = [(a, r * np.array([math.cos(w), math.sin(w)])) for r in (0.7, math.sqrt(10), 5) for w in np.arange(24) * math.pi / 12 + math.atan2(1, 3)]
    ja = [abs(f(x, y)) < NULL for x, y in paare]
    return OFT[0 if all(ja) else 2 if any(ja) else 1]


class _Vektor:
    """Vektor, der nur erlaubt, was für Vektoren definiert ist."""
    def __add__(self, z):
        if not isinstance(z, _Vektor):
            raise TypeError
        return self
    __radd__ = __sub__ = __rsub__ = __add__

    def __mul__(self, z):
        return 1.0 if isinstance(z, _Vektor) else self
    __rmul__ = __mul__

    def __truediv__(self, z):
        if isinstance(z, _Vektor):
            raise TypeError
        return self

    def __abs__(self):
        return 1.0


ART = ['Zahl', 'Vektor', 'nicht definiert']


def art(f):
    try:
        return ART[isinstance(f(_Vektor(), _Vektor(), _Vektor()), _Vektor)]
    except TypeError:
        return ART[2]


def viereck(p, q, r, s):
    a, b = q - p, s - p
    if norm(r - q - b) > NULL:
        return 'kein Parallelogramm'
    recht, gleich = abs(float(a @ b)) < NULL, abs(norm(a) - norm(b)) < NULL
    return 'Quadrat' if recht and gleich else 'Rechteck' if recht else 'Rhombus' if gleich else 'Parallelogramm'


QUADER = dict(A=(0, 0, 0), B=(5, 0, 0), C=(5, 3, 0), D=(0, 3, 0), E=(0, 0, 2), F=(5, 0, 2), G=(5, 3, 2), H=(0, 3, 2))


def ecke(von, weg):
    """Ecke des Quaders, die man vom Punkt von aus mit dem Vektor weg erreicht."""
    ziel = np.array(QUADER[von], float) + weg
    return next(rf'\({n}\)' for n, p in QUADER.items() if norm(ziel - np.array(p)) < NULL)


DREIECK = ['gleichschenklig, aber nicht rechtwinklig', 'rechtwinklig, aber nicht gleichschenklig', 'beides: gleichschenklig und rechtwinklig', 'weder gleichschenklig noch rechtwinklig']


def dreieck(a, b, c):
    ecken = [(b - a, c - a), (a - b, c - b), (a - c, b - c)]
    gleich, recht = any(abs(norm(u) - norm(w)) < NULL for u, w in ecken), any(abs(float(u @ w)) < NULL for u, w in ecken)
    return DREIECK[2 if gleich and recht else 0 if gleich else 1 if recht else 3]


def lot(*vektoren):
    """Ein Vektor senkrecht zu zwei Vektoren im Raum, normiert."""
    n = np.linalg.svd(np.array(vektoren, float))[2][-1]
    return n * (1 if n[0] > 0 else -1)


HILFEN = dict(winkel=winkel, fuss=fuss, abstand=abstand, auf=auf, schnitt=schnitt, lage=lage, faktoren=faktoren,
              anteile=anteile, zerlegbar=zerlegbar, polar=polar, besonders=besonders, beziehung=beziehung, oft=oft, art=art, viereck=viereck, ecke=ecke, lot=lot, dreieck=dreieck,
              windschief=windschief, kollinear=kollinear)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def ausdruck(x, y, text, farbe=BLAU, groesse=16):
    """Term aus Vektoren, Mitte der Grundlinie bei (x, y): Buchstaben tragen einen Pfeil, der Rest ist gewöhnliche Schrift."""
    text = text.replace('-', '−')
    breite = [groesse * (0.62 if c.isalpha() else 0.3 if c in ' .' else 0.6) for c in text]
    links, teile = x - sum(breite) / 2, []
    for c, b in zip(text, breite):
        if c != ' ':
            teile.append(vektorname(links + b / 2, y, c, farbe, groesse) if c.isalpha() else schrift(links + b / 2, y, c, farbe, groesse - 1))
        links += b
    return ''.join(teile)


def ebene(alt, fenster, pfeile=(), linien=(), punkte=(), e=24, achsen=True, text=(1, 1), zusatz=lambda X, Y: ''):
    """Gitter mit Vektoren. pfeile (x1, y1, x2, y2, Name, Farbe, dx, dy[, Strichelung]), dx/dy ab Pfeilmitte in Pixeln;
    linien (x1, y1, x2, y2, Farbe[, Strichelung]); punkte (x, y, Name, dx, dy, Farbe). achsen=False: nur Häuschen."""
    x0, x1, y0, y1 = fenster
    links, oben = (30 if x0 > -1 else 14, 14) if achsen else (6, 6)
    X, Y = (lambda x: links + (x - x0) * e), (lambda y: oben + (y1 - y) * e)
    s = ''.join(strecke(X(a), Y(b), X(c), Y(d), f, 1.8, *(r or ['5 4'])) for a, b, c, d, f, *r in linien)
    s += zusatz(X, Y)
    s += ''.join(strecke(X(a), Y(b), X(c), Y(d), f, 2.4, *r, pfeil=True) for a, b, c, d, _, f, _, _, *r in pfeile)
    s += ''.join(kreis(X(x), Y(y), 3.6, f, 1, f) for x, y, _, _, _, f in punkte)
    s += ''.join(ausdruck(X((a + c) / 2) + dx, Y((b + d) / 2) + dy, n, f) for a, b, c, d, n, f, dx, dy, *_ in pfeile if n)
    s += ''.join(name(X(x) + dx, Y(y) + dy, n, f) for x, y, n, dx, dy, f in punkte if n)
    if achsen:
        still = [(a, b, c, d, f) for a, b, c, d, _, f, *_ in pfeile] + [(a, b, c, d, f) for a, b, c, d, f, *r in linien if r == ['']]   # damit keine Achsenzahl auf einer Linie steht
        still = [dict(f=zug(*sorted([(a, b), (c, d)])), von=min(a, c), bis=max(a, c), farbe=f) for a, b, c, d, f in still if a != c]
        return graph_frei(alt, fenster, still, einheit=(e, e), text=text, extra=s)
    g = ''.join(f'M{X(x)} {Y(y0)}V{Y(y1)}' for x in range(x0, x1 + 1)) + ''.join(f'M{X(x0)} {Y(y)}H{X(x1)}' for y in range(y0, y1 + 1))
    return figur(alt, X(x1) + 6, Y(y0) + 6, f'<path d="{g}" stroke="{GITTER}" stroke-width="1" fill="none"/>', s)


def karo_pfeile():
    return ebene('Drei Pfeile auf Häuschenpapier: a geht zwei Häuschen nach rechts und drei nach oben, b vier nach rechts und eins nach unten, '
                 'c zwei nach links und zwei nach oben.', (0, 14, 0, 5), [(1, 1, 3, 4, 'a', BLAU, -13, 0), (5, 3, 9, 2, 'b', ORANGE, 2, -10), (13, 1, 11, 3, 'c', GRUEN, 14, -3)], achsen=False)


def summenbild():
    return ebene('Pfeilkette: b hängt an der Spitze von a. Der Pfeil a + b führt vom Anfang von a zur Spitze von b.', (0, 9, 0, 5),
                 [(1, 1, 3, 4, 'a', BLAU, -13, 0), (3, 4, 7, 3, 'b', ORANGE, 4, -10), (1, 1, 7, 3, 'a+b', LILA, 22, 20)], achsen=False)


def differenzbild():
    return ebene('Pfeilkette: Der Gegenvektor von b hängt an der Spitze von a. Der Pfeil a minus b führt vom Anfang von a zu dessen Spitze.', (0, 7, 0, 6),
                 [(4, 1, 6, 4, 'a', BLAU, 16, 8), (6, 4, 2, 5, '-b', ORANGE, 6, -9), (4, 1, 2, 5, 'a-b', LILA, -28, 4)], achsen=False)


def vielfachbild():
    return ebene('Pfeilkette: An der Spitze von b hängt ein Pfeil mit der Länge von eineinhalb c in der Gegenrichtung. Der Summenpfeil führt vom Anfang von b zur Spitze.', (0, 10, 0, 6),
                 [(1, 5, 5, 4, 'b', ORANGE, 4, -10), (5, 4, 8, 1, '-1.5c', GRUEN, 37, -2), (1, 5, 8, 1, 'b-1.5c', LILA, -30, 20)], achsen=False)


def polarbild():
    r, m = 34, (168, 158)
    P = lambda l, w: (m[0] + l * r * math.cos(math.radians(w)), m[1] - l * r * math.sin(math.radians(w)))
    s = [kreis(*m, r * i, GITTER, 1.1) for i in range(1, 5)]
    s += [strecke(*m, *P(4, w), GITTER, 1.1) for w in range(0, 360, 30)]
    s.append(strecke(*m, m[0] + 4 * r + 14, m[1], SCHWARZ, 1.3, pfeil=True))
    s += [schrift(m[0] + i * r + (0 if i < 4 else -1), m[1] + 15, str(i), SCHWARZ, 12) for i in range(1, 5)]
    for w in range(30, 360, 30):
        x, y = P(4.42, w)
        s.append(schrift(x, y + 4, f'{w}°', GRAU, 12))
    for n, l, w, f, dx, dy in (('a', 3, 60, BLAU, 14, 4), ('b', 2, 270, ORANGE, 14, 4)):
        x, y = P(l, w)
        s += [strecke(*m, x, y, f, 2.6, pfeil=True), vektorname((m[0] + x) / 2 + dx, (m[1] + y) / 2 + dy, n, f)]
    return figur('Polarkoordinatennetz mit Kreisen in den Abständen 1 bis 4 und Strahlen alle 30 Grad. Zwei Pfeile a und b beginnen im Ursprung und '
                 'enden auf Kreuzungen des Netzes.', 344, 318, *s)


def schiefes_gitter():
    a, b, e = (3, -1), (1, 2), 21
    X, Y = (lambda x: 92 + x * e), (lambda y: 122 - y * e)
    P = lambda i, j: (X(i * a[0] + j * b[0]), Y(i * a[1] + j * b[1]))
    s = [strecke(*P(i, -1), *P(i, 2), GITTER, 1.2) for i in range(-1, 4)] + [strecke(*P(-1, j), *P(3, j), GITTER, 1.2) for j in range(-1, 3)]
    halb = [strecke(*P(i + 0.5, -1), *P(i + 0.5, 2), '#ece8de', 1) for i in range(-1, 3)] + [strecke(*P(-1, j + 0.5), *P(3, j + 0.5), '#ece8de', 1) for j in range(-1, 2)]
    for n, i, j, f, dx, dy in (('c', 2, 1, GRUEN, 34, -9), ('d', 1.5, -1, LILA, -14, 12)):
        x, y = P(i, j)
        s += [strecke(*P(0, 0), x, y, f, 2.4, pfeil=True), vektorname((P(0, 0)[0] + x) / 2 + dx, (P(0, 0)[1] + y) / 2 + dy, n, f)]
    s += [strecke(*P(0, 0), *P(1, 0), BLAU, 3, pfeil=True), strecke(*P(0, 0), *P(0, 1), ORANGE, 3, pfeil=True),
          vektorname(P(1, 0)[0] + 13, P(1, 0)[1] + 12, 'a', BLAU), vektorname(P(0, 1)[0] + 13, P(0, 1)[1] + 6, 'b', ORANGE)]
    return figur('Schiefes Gitter aus Parallelen zu den Vektoren a und b, mit feinen Linien bei den halben Schritten. Die Pfeile c und d beginnen am selben Punkt wie a und b '
                 'und enden auf Kreuzungen des Gitters.', 344, 238, *halb, *s)


def zerlegbild(c, g, h, fenster, start, geloest=False, namen=((0, 0), (0, 0)), pq=((0, 0), (0, 0)), cpos=(0, 0)):
    """Vektor c mit den Richtungen g und h durch seinen Anfangspunkt; geloest: dazu das Parallelogramm aus p und q."""
    x, y = start
    p, q = anteile(np.array(c, float), np.array(g, float), np.array(h, float))
    x0, x1, y0, y1 = fenster

    def gerade(px, py, u):                                       # auf das Fenster gekürzt
        ts = sorted(v for v in [((x0 if u[0] > 0 else x1) - px) / u[0], ((x1 if u[0] > 0 else x0) - px) / u[0], ((y0 if u[1] > 0 else y1) - py) / u[1], ((y1 if u[1] > 0 else y0) - py) / u[1]])
        return px + ts[1] * u[0], py + ts[1] * u[1], px + ts[2] * u[0], py + ts[2] * u[1]
    linien = [(*gerade(x, y, u), GRAU, '') for u in (g, h)]
    pfeile = [(x, y, x + c[0], y + c[1], 'c', SCHWARZ, *cpos)]
    if geloest:
        linien += [(x + c[0], y + c[1], x + v[0], y + v[1], GRAU) for v in (p, q)]
        pfeile += [(x, y, x + p[0], y + p[1], 'p', BLAU, *pq[0]), (x, y, x + q[0], y + q[1], 'q', ORANGE, *pq[1])]
    zusatz = lambda X, Y: ''.join(name(X(a) + 0, Y(b), n, GRAU) for n, (a, b) in zip('gh', namen))
    return ebene('Ein Pfeil c auf Häuschenpapier. Durch seinen Anfangspunkt gehen zwei Geraden g und h.' + (' Die Parallelen durch die Spitze von c ergeben ein Parallelogramm mit den Seiten p und q.' if geloest else ''),
                 fenster, pfeile, linien, achsen=False, zusatz=zusatz, e=20)


ZERLEGE = [dict(c=(4, 4), g=(3, 1), h=(-1, 1), fenster=(0, 9, 0, 7), start=(3, 1), namen=((8.3, 1.9), (0.75, 4)), pq=((4, 18), (-14, 12)), cpos=(20, 6)),
           dict(c=(5, -1), g=(1, -2), h=(1, 1), fenster=(0, 9, 0, 7), start=(2, 4), namen=((1.45, 6.2), (0.4, 3.1)), pq=((-13, 8), (-6, -10)), cpos=(12, -9))]


def schiefe_pyramide():
    A, B, D, S = np.array([30., 200.]), np.array([210., 200.]), np.array([110., 138.]), np.array([134., 28.])
    C = B + D - A
    M = (S + C) / 2
    s = [strecke(*x, *y, SCHWARZ, 1.8) for x, y in ((B, C), (B, S), (C, S))]
    s += [strecke(*x, *y, GRAU, 1.4, '5 4') for x, y in ((D, C), (D, S))]
    s += [strecke(*A, *B, BLAU, 2.6, pfeil=True), strecke(*A, *D, ORANGE, 2.2, '6 3', pfeil=True), strecke(*A, *S, GRUEN, 2.6, pfeil=True)]
    s += [vektorname(118, 219, 'a', BLAU), vektorname(84, 190, 'b', ORANGE), vektorname(68, 108, 'c', GRUEN)]
    s.append(kreis(*M, 3.4, SCHWARZ, 1, SCHWARZ))
    for p, n, dx, dy in ((A, 'A', -11, 8), (B, 'B', 8, 14), (C, 'C', 13, 4), (D, 'D', 14, -5), (S, 'S', 0, -9), (M, 'M', 14, -3)):
        s.append(name(p[0] + dx, p[1] + dy, n))
    return figur('Schiefe Pyramide mit dem Parallelogramm ABCD als Grundfläche und der Spitze S. Von A gehen die Vektoren a nach B, b nach D und c nach S aus. '
                 'M ist die Mitte der Kante SC.', 320, 230, *s)


def quader_ecken():
    r = Raum((96, 128), 1)
    a, b, c = 110, 190, 88
    s = [r.quader(a, b, c, farbe=SCHWARZ)]
    orte = dict(A=(a, 0, 0, -10, 12), B=(a, b, 0, 5, 16), C=(0, b, 0, 12, 6), D=(0, 0, 0, 12, -6), E=(a, 0, c, -11, 2), F=(a, b, c, -12, 17), G=(0, b, c, 10, -4), H=(0, 0, c, -4, -8))
    s += [name(r.p(x, y, z)[0] + dx, r.p(x, y, z)[1] + dy, n) for n, (x, y, z, dx, dy) in orte.items()]
    return figur('Quader mit der Grundfläche ABCD und der Deckfläche EFGH. E liegt über A, F über B, G über C und H über D.', 312, 190, *s)


def parallelogramm():
    A, a, b = np.array([24., 158.]), np.array([200., 0.]), np.array([66., -120.])
    B, D, C, E = A + a, A + b, A + a + b, A + a + 2 / 3 * b
    T = A + 0.6 * (E - A)
    s = [vieleck([A, B, C, D], SCHWARZ, 1.6), strecke(*A, *E, LILA, 2), strecke(*B, *D, GRUEN, 2), strecke(*A, *B, BLAU, 2.6, pfeil=True), strecke(*A, *D, ORANGE, 2.6, pfeil=True),
         vektorname(116, 180, 'a', BLAU), vektorname(44, 96, 'b', ORANGE)]
    s += [kreis(*p, 3.6, SCHWARZ, 1, SCHWARZ) for p in (E, T)]
    s += [name(p[0] + dx, p[1] + dy, n) for p, n, dx, dy in ((A, 'A', -10, 12), (B, 'B', 8, 14), (C, 'C', 10, -3), (D, 'D', -8, -5), (E, 'E', 14, 6), (T, 'T', 2, -11))]
    return figur('Parallelogramm ABCD mit den Vektoren a von A nach B und b von A nach D. Der Punkt E liegt auf der Seite BC. Die Strecke AE schneidet die Diagonale BD im Punkt T.', 312, 188, *s)


def drei_dreiecke():
    s_, h = 104, 104 * math.sqrt(3) / 2
    P = dict(A=(24, 24 + h), M=(24 + s_, 24 + h), B=(24 + 2 * s_, 24 + h), D=(24 + s_ / 2, 24), C=(24 + 1.5 * s_, 24))
    s = [strecke(*P[x], *P[y], BLAU, 2) for x, y in ('AB', 'BC', 'CD', 'DA', 'MD', 'MC')]
    s += [kreis(*p, 3.2, SCHWARZ, 1, SCHWARZ) for p in P.values()]
    s += [name(P[n][0] + dx, P[n][1] + dy, n) for n, dx, dy in (('A', -8, 15), ('M', 0, 17), ('B', 8, 15), ('C', 8, -7), ('D', -8, -7))]
    return figur('Drei gleich grosse gleichseitige Dreiecke AMD, MCD und MBC bilden das Trapez ABCD. M ist die Mitte der Seite AB.', 256, 140, *s)


TRAPEZ = dict(A=(0, 0), M=(2, 0), B=(4, 0), D=(1, 1.7320508075688772), C=(3, 1.7320508075688772))


def achsen_aussen(r, von, bis, hinten=()):
    """Achsen erst ab dem Körper: Innen liegen sie auf verdeckten Kanten, und nur diese sind gezeichnet. hinten: Stück der z-Achse, das der Körper verdeckt."""
    ende = [tuple(bis[i] if i == j else 0 for j in range(3)) for i in range(3)]
    s = [strecke(*r.p(*(von[i] if i == j else 0 for j in range(3))), *r.p(*ende[i]), GRAU, 1.3, pfeil=True) for i in range(3)]
    if hinten:
        s.append(strecke(*r.p(0, 0, hinten[0]), *r.p(0, 0, hinten[1]), GRAU, 1.3, '5 4'))
    s += [name(r.p(*e)[0] + dx, r.p(*e)[1] + dy, n, GRAU) for e, n, dx, dy in zip(ende, 'xyz', (-9, 9, 10), (5, 5, 4))]
    return ''.join(s)


def quader_achsen():
    r = Raum((92, 128), 34)
    s = [achsen_aussen(r, (3, 6, 2), (4.3, 7.1, 3.1)), r.quader(3, 6, 2)]
    for q, n, dx, dy in (((3, 0, 0), 'A', -12, 0), ((3, 6, 0), 'B', 7, 15), ((0, 6, 0), 'C', 9, 17), ((0, 0, 0), 'D', 12, -6), ((3, 0, 2), 'E', -11, 0), ((3, 6, 2), 'F', -12, 17), ((0, 6, 2), 'G', 10, -4), ((0, 0, 2), 'H', -12, -4)):
        x, y = r.p(*q)
        s.append(name(x + dx, y + dy, n))
    for q, text, dx, dy in (((3, 0, 0), '3', -1, 17), ((0, 6, 0), '6', -9, -6), ((0, 0, 2), '2', 11, -4)):
        x, y = r.p(*q)
        s.append(schrift(x + dx, y + dy, text, GRAU, 13))
    s.append(r.punkt((1.5, 3, 2), 'M', 15, 5, ORANGE))
    return figur('Quader im räumlichen Koordinatensystem mit der Ecke D im Ursprung. A liegt auf der x-Achse bei 3, C auf der y-Achse bei 6, H auf der z-Achse bei 2. M ist die Mitte der Deckfläche.', 348, 196, *s)


def raumpunkt():
    r = Raum((112, 160), 32)
    s = [r.achsen(5, 6, 4.2)]
    k = lambda a, b: r.kanten((a, b), farbe=GRAU, verdeckt=True)
    s += [k((2, 0, 0), (2, 4, 0)), k((0, 4, 0), (2, 4, 0)), k((2, 4, 0), (2, 4, 3)), k((2, 0, 0), (2, 0, 3)), k((0, 4, 0), (0, 4, 3)),
          k((0, 0, 3), (2, 0, 3)), k((0, 0, 3), (0, 4, 3)), k((2, 0, 3), (2, 4, 3)), k((0, 4, 3), (2, 4, 3))]
    for e, n in ((0, 3), (1, 5), (2, 3)):
        for i in range(1, n + 1):
            q = [0, 0, 0]
            q[e] = i
            x, y = r.p(*q)
            s.append(strecke(x - 3, y, x + 3, y, GRAU, 1.2) if e != 1 else strecke(x, y - 3, x, y + 3, GRAU, 1.2))
            s.append(schrift(x + (-20, 3, -9)[e], y + (4, 17, 4)[e], str(i), SCHWARZ, 12))
    s.append(r.punkt((2, 4, 3), 'P', -11, 17, ORANGE))
    return figur('Räumliches Koordinatensystem mit dem Punkt P. Gestrichelte Hilfslinien parallel zu den Achsen bilden einen Quader. Eine Ecke liegt im Ursprung, die gegenüberliegende ist P.', 330, 236, *s)


def projektionsbild():
    return ebene('Vektor b und Vektor a im Koordinatensystem. Das Lot von der Spitze von a trifft die Gerade in Richtung b bei (4, 6).', (-1, 6, -1, 9),
                 [(0, 0, 4, 6, 'p', GRUEN, 16, 4), (0, 0, 2, 3, 'b', ORANGE, 14, 12), (0, 0, 1, 8, 'a', BLAU, 14, 0)], [(1, 8, 4, 6, GRAU), (0, 0, 5.9, 8.85, GRAU, '2 4')], e=25,
                 zusatz=lambda X, Y: rechterwinkel(X(4), Y(6), (-2, 3), (-3, -2), 9))


def haus():
    r = Raum((80, 200), 30)
    s = [achsen_aussen(r, (4, 8, 4.29), (5.6, 8.8, 6), (3, 4.29))]
    P = dict(A=(4, 0, 0), B=(4, 8, 0), C=(0, 8, 0), D=(0, 0, 0), E=(4, 0, 3), F=(4, 8, 3), G=(0, 8, 3), H=(0, 0, 3), I=(2, 0, 5), J=(2, 8, 5))
    s.append(r.kanten(*[(P[x], P[y]) for x, y in ('AD', 'DC', 'DH', 'HI', 'HG')], verdeckt=True))
    s.append(r.kanten(*[(P[x], P[y]) for x, y in ('AB', 'BF', 'FE', 'EA', 'EI', 'IJ', 'JF', 'BC', 'CG', 'GJ')]))
    for a, b, f in ((P['F'], P['J'], ORANGE), (P['A'], (2, 4, 5), GRUEN)):
        a, b = np.array(a, float), np.array(b, float)
        s.append(strecke(*r.p(*(a - 0.45 * (b - a) if f == ORANGE else a)), *r.p(*(b + (0.45 if f == ORANGE else 0.12) * (b - a))), f, 2.4))
    s.append(r.punkt((2, 4, 5), 'M', -9, -8))
    orte = dict(A=(-12, 1), B=(6, 15), C=(8, 16), D=(12, 17), E=(-11, 4), F=(-12, 18), G=(12, 5), H=(-12, 14), I=(-6, -8), J=(-13, 17))
    s += [name(r.p(*P[n])[0] + dx, r.p(*P[n])[1] + dy, n) for n, (dx, dy) in orte.items()]
    x, y = r.p(1, 8, 6)
    s += [name(x + 9, y + 8, 'g', ORANGE), name(r.p(1.76, 4.48, 5.6)[0] + 9, r.p(1.76, 4.48, 5.6)[1] + 8, 'h', GRUEN)]
    return figur('Haus mit Satteldach im räumlichen Koordinatensystem. Die Ecke D liegt im Ursprung, A auf der x-Achse, C auf der y-Achse. Der First IJ verläuft parallel zur y-Achse, M ist seine Mitte. '
                 'Die Gerade g geht durch F und J, die Gerade h durch A und M.', 360, 272, *s)


def zwei_geraden():
    pt = [(-3, 2, '', 0, 0, BLAU), (1, 0, '', 0, 0, BLAU), (1, -3, '', 0, 0, ORANGE), (5, 3, '', 0, 0, ORANGE)]
    svg = ebene('Zwei Geraden im Koordinatensystem. Auf jeder sind zwei Gitterpunkte markiert: auf g die Punkte (−3, 2) und (1, 0), auf h die Punkte (1, −3) und (5, 3).', (-4, 6, -4, 4), (),
                 [(-4, 2.5, 6, -2.5, BLAU, ''), (1 / 3, -4, 17 / 3, 4, ORANGE, '')], pt, zusatz=lambda X, Y: name(X(-3.4), Y(2.6), 'g', BLAU) + name(X(4.75), Y(3.4), 'h', ORANGE), e=25)
    return svg.replace('<text x="189.0" y="108"', '<text x="183.0" y="107"')   # die Zahl 3 auf der x-Achse neben die Gerade h rücken


def lotbild(spiegel=False, stuetz=False):
    A, u = np.array([20., 128.]), np.array([240., -56.])
    F = A + 0.55 * u
    n = np.array([u[1], -u[0]]) / norm(u) * 66
    P = F + n
    if P[1] > F[1]:
        P = F - n
    Q = 2 * F - P
    s = [strecke(*A, *(A + u), BLAU, 2.2), strecke(*P, *F, GRAU, 1.8, '5 4'), rechterwinkel(*F, u, P - F)]
    if spiegel:
        s.append(strecke(*F, *Q, GRAU, 1.8, '5 4'))
    s += [kreis(*p, 3.8, f, 1, f) for p, f in [(P, ORANGE), (F, GRUEN)] + ([(Q, ORANGE)] if spiegel else [])]
    s += [name(*(A + u + [6, -6]), 'g', BLAU), name(P[0] + 11, P[1] - 4, 'P', ORANGE), name(F[0] - (16 if spiegel else 10), F[1] + (-5 if spiegel else 18), 'F', GRUEN)]
    if stuetz:
        S = A + 0.1 * u
        s = [strecke(*S, *P, GRAU, 1.8), *s, kreis(*S, 3.8, BLAU, 1, BLAU), name(S[0] - 6, S[1] - 9, 'A', BLAU)]
    if spiegel:
        s.append(name(Q[0] + 13, Q[1] + 6, 'Q', ORANGE))
    return figur('Schema, nicht massstäblich: Gerade g mit dem Punkt P. Das Lot von P trifft g im Punkt F.' + (' Auf der Verlängerung liegt Q gleich weit von F entfernt.' if spiegel else ' Auf g liegt auch der Stützpunkt A, mit P und F bildet er ein rechtwinkliges Dreieck.' if stuetz else ''), 290, 182 if spiegel else 140, *s)


def pyramide():
    r = Raum((98, 184), 29)
    s = [achsen_aussen(r, (6, 6, 1.04), (7.4, 7.6, 5.8), (0, 1.04))]
    P = dict(A=(6, 0, 0), B=(6, 6, 0), C=(0, 6, 0), D=(0, 0, 0), S=(3, 3, 5))
    s += [r.kanten(*[(P[x], P[y]) for x, y in ('AD', 'DC', 'DS')], verdeckt=True), r.kanten(*[(P[x], P[y]) for x, y in ('AB', 'BC', 'AS', 'BS', 'CS')])]
    s += [name(r.p(*P[n])[0] + dx, r.p(*P[n])[1] + dy, n) for n, dx, dy in (('A', -11, 0), ('B', 7, 15), ('C', 8, 16), ('D', 12, 17), ('S', 0, -9))]
    s.append(r.punkt((1.5, 4.5, 2.5), 'M', 12, -4, ORANGE))
    return figur('Gerade Pyramide mit quadratischer Grundfläche ABCD im räumlichen Koordinatensystem. D liegt im Ursprung, A auf der x-Achse, C auf der y-Achse. Die Spitze S steht über der Mitte der Grundfläche, M ist die Mitte der Kante SC.', 344, 272, *s)


def mast():
    m, k = (146, 112), 0.42
    P = lambda l, w: (m[0] + l * k * math.cos(math.radians(w)), m[1] - l * k * math.sin(math.radians(w)))
    s = [strecke(m[0] - 20, m[1], 300, m[1], GRAU, 1.2, '5 4', pfeil=True), schrift(280, m[1] + 18, 'Osten', GRAU, 13)]
    for l, w, f, text, dx, dy in ((240, 20, BLAU, '240 N', -6, -17), (310, 140, ORANGE, '310 N', -30, 12)):
        x, y = P(l, w)
        s += [strecke(*m, x, y, f, 2.6, pfeil=True), schrift((m[0] + x) / 2 + dx + (10 if w == 20 else 0), (m[1] + y) / 2 + dy, text, f, 14, stil='font-weight="700"')]
    s += [bogen(*m, 56, 0, 20, BLAU), bogen(*m, 30, 0, 140, ORANGE), schrift(m[0] + 72, m[1] - 8, '20°', BLAU, 13), schrift(m[0] + 8, m[1] - 37, '140°', ORANGE, 13), kreis(*m, 6, SCHWARZ, 1, SCHWARZ)]
    s.append(schrift(m[0], m[1] + 24, 'Mast', SCHWARZ, 13))
    return figur('Mast von oben gesehen. Zwei Kräfte greifen an: 240 Newton unter 20 Grad und 310 Newton unter 140 Grad, gemessen von Osten im Gegenuhrzeigersinn.', 320, 146, *s)


def echolot():
    s = [strecke(8, 34, 332, 34, BLAU, 2), strecke(8, 142, 332, 142, '#7a5a2b', 2.4), strecke(60, 34, 160, 142, ORANGE, 2.4, pfeil=True), strecke(160, 142, 260, 34, ORANGE, 2.4, '6 4', pfeil=True),
         strecke(160, 52, 160, 142, GRAU, 1.2, '4 4')]
    s += [kreis(60, 34, 4, SCHWARZ, 1, SCHWARZ), kreis(160, 142, 4, SCHWARZ, 1, SCHWARZ), kreis(260, 34, 4, SCHWARZ, 1, SCHWARZ), name(60, 23, 'S'), name(160, 162, 'B'), name(260, 23, 'E')]
    s += [schrift(332, 24, kursiv('z = 0'), BLAU, 13, 'end'), schrift(332, 162, kursiv('z = −36'), '#7a5a2b', 13, 'end')]
    return figur('Schema von der Seite, nicht massstäblich: Ein Schallstrahl läuft vom Punkt S an der Wasseroberfläche schräg zum Seegrund, wird im Punkt B gespiegelt und erreicht die Oberfläche im Punkt E.', 340, 170, *s)


VIELE = r' Es gibt viele richtige Gleichungen: Der Stützpunkt darf ein anderer Punkt der Geraden sein, der Richtungsvektor ein Vielfaches.'

AUFGABEN = [

 # ══ 4.3-1 Vektoren und Operationen: Kern ═══════════════════════════════════════════════
 dict(id='k1', kompetenz='4.3-1', stufe='kern', titel='Aussagen über Pfeile', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Für «90 km/h auf der Autobahn» genügt ein Skalar. «90 km/h in Richtung Nordwesten» ist ein Vektor.', 'Richtig',
    r'Die erste Angabe ist nur eine Zahl mit Einheit. Die zweite nennt Betrag und Richtung, und genau das macht einen Vektor aus.', 'True'),
  t(r'Verschiebt man einen Pfeil parallel, so stellt er danach einen anderen Vektor dar.', 'Falsch',
    r'Länge und Richtung bleiben gleich, nur der Anfangspunkt ist neu. Der Pfeil ist ein anderer Repräsentant desselben Vektors.', 'False'),
  t(r'\(M\) ist die Mitte der Strecke \(AB\). Dann ist \(\vec{MA} + \vec{MB}\) der Nullvektor.', 'Richtig',
    r'\(\vec{MA}\) und \(\vec{MB}\) sind gleich lang und zeigen in entgegengesetzte Richtungen. Sie sind Gegenvektoren, ihre Summe ist der Nullvektor.',
    'norm((v(2, 5, 1) - v(4, 4, 4)) + (v(6, 3, 7) - v(4, 4, 4))) == 0'),
 ]),

 dict(id='k2', kompetenz='4.3-1', stufe='kern', titel='Pfeile zusammensetzen', rechner=False, lernen='p3', karo=55, bild=karo_pfeile(), lang=True,
  werte=dict(vec_a='v(2, 3)', vec_b='v(4, -1)', vec_c='v(-2, 2)'),
  auftrag='Übertrage die drei Vektoren auf Häuschenpapier (ein Häuschen ist eine Einheit). Zeichne den gesuchten Vektor, indem du Pfeile aneinanderhängst, und gib seine Komponenten an.', teile=[
  t(r'\(\vec{a} + \vec{b}\)', r'\(\vec{a} + \vec{b} = \v{6; 2}\)' + summenbild(),
    r'Der Pfeil \(\vec{b}\) kommt an die Spitze von \(\vec{a}\). Die Summe führt vom Anfang von \(\vec{a}\) zur Spitze von \(\vec{b}\):\[ \v{2; 3} + \v{4; -1} = \v{6; 2} \]', 'v(2, 3) + v(4, -1)', platz=0),
  t(r'\(\vec{a} - \vec{b}\)', r'\(\vec{a} - \vec{b} = \v{-2; 4}\)' + differenzbild(),
    r'Subtrahieren heisst den Gegenvektor addieren. \(-\vec{b}\) ist gleich lang wie \(\vec{b}\) und zeigt in die Gegenrichtung:\[ \v{2; 3} + \v{-4; 1} = \v{-2; 4} \]', 'v(2, 3) - v(4, -1)', platz=0),
  t(r'\(\vec{b} - 1.5\,\vec{c}\)', r'\(\vec{b} - 1.5\,\vec{c} = \v{7; -4}\)' + vielfachbild(),
    r'Der Faktor \(-1.5\) macht den Pfeil eineinhalbmal so lang und kehrt die Richtung um: \(-1.5\,\vec{c} = \v{3; -3}\).\[ \v{4; -1} + \v{3; -3} = \v{7; -4} \]', 'v(4, -1) - 1.5*v(-2, 2)', platz=0),
 ]),

 dict(id='k3', kompetenz='4.3-1', stufe='kern', titel='Rechnen ohne Koordinaten', rechner=False, lernen='p5', lang=True,
  werte=dict(vec_a='v(1.3, 0.4, 2)', vec_b='v(-0.7, 2.1, 1)'),
  auftrag=r'Vereinfache in a). Löse in b) nach \(\vec{x}\) auf.', teile=[
  t(r'\(5(\vec{a} - 2\vec{b}) - 3(\vec{a} - 4\vec{b})\)', r'\(2\vec{a} + 2\vec{b}\)',
    r'Ausmultiplizieren wie bei Zahlen, dann gleiche Vektoren zusammenfassen:\[ 5\vec{a} - 10\vec{b} - 3\vec{a} + 12\vec{b} \]\[ = 2\vec{a} + 2\vec{b} \]',
    '5*(v(1.3, 0.4, 2) - 2*v(-0.7, 2.1, 1)) - 3*(v(1.3, 0.4, 2) - 4*v(-0.7, 2.1, 1))'),
  t(r'\(\frac{1}{3}(\vec{x} - 2\vec{a}) = \vec{b} - \frac{1}{2}\vec{x}\)', r'\(\vec{x} = \frac{4}{5}\vec{a} + \frac{6}{5}\vec{b}\)',
    r'Beide Seiten mit \(6\) multiplizieren, dann stehen keine Brüche mehr da:\[ 2\vec{x} - 4\vec{a} = 6\vec{b} - 3\vec{x} \]\[ 5\vec{x} = 4\vec{a} + 6\vec{b} \]\[ \vec{x} = \frac{4}{5}\vec{a} + \frac{6}{5}\vec{b} \]',
    '(v(-0.7, 2.1, 1) + 2/3*v(1.3, 0.4, 2))/(1/3 + 1/2)', werte=dict(vec_x='0.8*v(1.3, 0.4, 2) + 1.2*v(-0.7, 2.1, 1)'), terme=False),
 ]),

 dict(id='k4', kompetenz='4.3-1', stufe='kern', titel='Richtung und Länge vorgegeben', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Bestimme den Vektor \(\vec{b}\).', teile=[
  t(r'\(\vec{b}\) ist der Einheitsvektor in Richtung \(\vec{a} = \v{5; -12}\).', r'\(\vec{b} = \v{\frac{5}{13}; -\frac{12}{13}}\)',
    r'Normieren heisst durch den Betrag teilen:\[ |\vec{a}| = \sqrt{25 + 144} = 13 \]\[ \vec{b} = \frac{1}{13}\v{5; -12} = \v{\frac{5}{13}; -\frac{12}{13}} \]', 'v(5, -12)/norm(v(5, -12))',
    werte=dict(vec_a='v(5, -12)', vec_b='v(5, -12)/13')),
  t(r'\(\vec{b}\) hat die Richtung von \(\vec{a} = \v{-6; 2; 9}\) und die Länge \(22\).', r'\(\vec{b} = \v{-12; 4; 18}\)',
    r'\[ |\vec{a}| = \sqrt{36 + 4 + 81} = 11 \]Der gesuchte Vektor ist doppelt so lang, also \(\vec{b} = 2\vec{a}\):\[ \vec{b} = \v{-12; 4; 18} \]', '22*v(-6, 2, 9)/norm(v(-6, 2, 9))',
    werte=dict(vec_a='v(-6, 2, 9)', vec_b='2*v(-6, 2, 9)')),
  t(r'\(\vec{b}\) zeigt gegen die Richtung von \(\vec{a} = \v{2; -3; -6}\) und hat die Länge \(3\).', r'\(\vec{b} = \v{-\frac{6}{7}; \frac{9}{7}; \frac{18}{7}}\)',
    r'\[ |\vec{a}| = \sqrt{4 + 9 + 36} = 7 \]Zuerst auf die Länge \(1\) bringen, dann mal \(3\). Das Minuszeichen kehrt die Richtung um:\[ \vec{b} = -\frac{3}{7}\v{2; -3; -6} = \v{-\frac{6}{7}; \frac{9}{7}; \frac{18}{7}} \]',
    '-3*v(2, -3, -6)/norm(v(2, -3, -6))', werte=dict(vec_a='v(2, -3, -6)', vec_b='-3/7*v(2, -3, -6)')),
 ]),

 # ══ 4.3-1 Vertiefung ════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.3-1', stufe='vertiefung', titel='Zuordnen: Immer, nie oder je nachdem?', rechner=False, lernen='p3', auswahl=OFT,
  auftrag=r'\(\vec{a}\) und \(\vec{b}\) sind zwei Vektoren, keiner ist der Nullvektor. Wann stimmt die Aussage?', teile=[
  t(r'\(|\vec{a} - \vec{b}|\) und \(|\vec{b} - \vec{a}|\) sind gleich gross.', OFT[0], r'\(\vec{a} - \vec{b}\) und \(\vec{b} - \vec{a}\) sind Gegenvektoren, also gleich lang.', "oft(lambda a, b: norm(a - b) - norm(b - a))"),
  t(r'\(|\vec{a} + \vec{b}|\) und \(|\vec{a}| + |\vec{b}|\) sind gleich gross.', OFT[2], r'Das trifft nur zu, wenn beide Vektoren in dieselbe Richtung zeigen. Sonst ist der direkte Weg kürzer als der Umweg über die Spitze von \(\vec{a}\).',
    "oft(lambda a, b: norm(a + b) - norm(a) - norm(b))"),
  t(r'\(|-2\vec{a}|\) und \(-2 \cdot |\vec{a}|\) sind gleich gross.', OFT[1], r'Der erste Term ist eine Länge und damit positiv, der zweite ist negativ. Richtig ist \(|-2\vec{a}| = 2 \cdot |\vec{a}|\).',
    "oft(lambda a, b: norm(-2*a) + 2*norm(a))", werte=dict(vec_a='v(3, 1)')),
 ]),

 # ══ 4.3-2 Polarkoordinaten: Kern ═══════════════════════════════════════════════════════
 dict(id='k5', kompetenz='4.3-2', stufe='kern', titel='Am Netz ablesen', rechner=False, lernen='p7', bild=polarbild(), terme=False,
  auftrag=r'Lies die Polarform \((r;\ \varphi)\) ab. Der Winkel \(\varphi\) wird von der positiven \(x\)-Achse aus im Gegenuhrzeigersinn gemessen.', teile=[
  t(r'\(\vec{a}\)', r'\(r = 3\), \(\varphi = 60^\circ\)', r'Die Spitze liegt auf dem dritten Kreis und auf dem Strahl zu \(60^\circ\).', '(3, 60)', werte=dict(varphi='pi/3')),
  t(r'\(\vec{b}\)', r'\(r = 2\), \(\varphi = 270^\circ\)', r'Der Pfeil zeigt gerade nach unten. Statt \(270^\circ\) darf man auch \(-90^\circ\) schreiben, das ist dieselbe Richtung.', '(2, 270)',
    werte=dict(varphi='3*pi/2')),
 ]),

 dict(id='k6', kompetenz='4.3-2', stufe='kern', titel='Umrechnen ohne Rechner', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag=r'Rechne exakt in die andere Darstellung um, mit \(0^\circ \leq \varphi \lt 360^\circ\).', teile=[
  t(r'\(\vec{a}\) mit der Polarform \((10;\ 150^\circ)\)', r'\(\vec{a} = \v{-5\sqrt{3}; 5}\)', r'\[ a_1 = 10 \cdot \cos 150^\circ \]\[ a_1 = 10 \cdot \left(-\frac{\sqrt{3}}{2}\right) = -5\sqrt{3} \]\[ a_2 = 10 \cdot \sin 150^\circ = 5 \]',
    'v(10*cosd(150), 10*sind(150))', werte=dict(a_1='-5*sqrt(3)', a_2='5', vec_a='v(-5*sqrt(3), 5)')),
  t(r'\(\vec{b}\) mit der Polarform \((6\sqrt{2};\ 315^\circ)\)', r'\(\vec{b} = \v{6; -6}\)', r'\[ b_1 = 6\sqrt{2} \cdot \cos 315^\circ \]\[ b_1 = 6\sqrt{2} \cdot \frac{\sqrt{2}}{2} = 6 \]\[ b_2 = 6\sqrt{2} \cdot \sin 315^\circ = -6 \]Im vierten Quadranten ist nur die zweite Komponente negativ.',
    'v(6*sqrt(2)*cosd(315), 6*sqrt(2)*sind(315))', werte=dict(b_1='6', b_2='-6', vec_b='v(6, -6)')),
  t(r'\(\vec{c} = \v{-2\sqrt{3}; -2}\)', r'\(r = 4\), \(\varphi = 210^\circ\)',
    r'\[ r = \sqrt{12 + 4} = 4 \]\[ \tan\varphi = \frac{-2}{-2\sqrt{3}} = \frac{1}{\sqrt{3}} \]Zu diesem Wert gehört im ersten Quadranten \(30^\circ\). Beide Komponenten sind negativ, der Vektor liegt im dritten Quadranten:\[ \varphi = 30^\circ + 180^\circ = 210^\circ \]',
    'polar(v(-2*sqrt(3), -2))', werte=dict(varphi='7*pi/6', vec_c='v(-2*sqrt(3), -2)', r='4')),
  t(r'Der Raumvektor \(\v{-4; -4; 9}\) beginnt im Ursprung. Gib seinen Schatten auf der \(xy\)-Ebene in Polarform an, wenn das Licht senkrecht von oben kommt.', r'\(r = 4\sqrt{2}\), \(\varphi = 225^\circ\)',
    r'Der Schatten hat dieselben ersten beiden Komponenten: \(\v{-4; -4}\).\[ r = \sqrt{16 + 16} = 4\sqrt{2} \]\[ \tan\varphi = \frac{-4}{-4} = 1 \]Beide Komponenten sind negativ, also dritter Quadrant:\[ \varphi = 45^\circ + 180^\circ = 225^\circ \]',
    'polar(v(-4, -4))', werte=dict(varphi='5*pi/4', r='4*sqrt(2)')),
 ]),

 dict(id='k7', kompetenz='4.3-2', stufe='kern', titel='In die Polarform mit dem Rechner', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Gib den Vektor in Polarform an, mit \(0^\circ \leq \varphi \lt 360^\circ\). Runde auf zwei Dezimalen.', teile=[
  t(r'\(\vec{a} = \v{-9; 4}\)', r'\(r \approx 9.85\), \(\varphi \approx 156.04^\circ\)',
    r'\[ r = \sqrt{81 + 16} \approx 9.85 \][[tan⁻¹(4÷(-9))|-23.96248897]]<br>Der Rechner kennt den Quadranten nicht. Der Vektor zeigt nach links oben, darum kommen \(180^\circ\) dazu:\[ \varphi \approx -23.96^\circ + 180^\circ = 156.04^\circ \]',
    'polar(v(-9, 4))', werte=dict(vec_a='v(-9, 4)', r='sqrt(97)', varphi='pi - atan(4/9)')),
 ]),

 # ══ 4.3-2 Vertiefung ════════════════════════════════════════════════════════════════════
 dict(id='v2', kompetenz='4.3-2', stufe='vertiefung', titel='Zwei Polarformen', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Runde auf zwei Dezimalen.', teile=[
  t(r'\(\vec{a}\) hat die Polarform \((6;\ 40^\circ)\), \(\vec{b}\) die Polarform \((4;\ 110^\circ)\). Gib \(\vec{a} + \vec{b}\) in Polarform an.', r'\(r \approx 8.27\), \(\varphi \approx 67.03^\circ\)',
    r'Polarformen lassen sich nicht direkt addieren, der Weg führt über die Komponenten:\[ \vec{a} + \vec{b} \approx \v{4.596; 3.857} + \v{-1.368; 3.759} \]\[ \vec{a} + \vec{b} \approx \v{3.228; 7.615} \]\[ r \approx \sqrt{3.228^2 + 7.615^2} \approx 8.27 \]\[ \tan\varphi \approx \frac{7.615}{3.228} \]Der Vektor liegt im ersten Quadranten, der Rechnerwert \(\varphi \approx 67.03^\circ\) stimmt.',
    'polar(v(6*cosd(40) + 4*cosd(110), 6*sind(40) + 4*sind(110)))',
    werte=dict(vec_a='v(6*cosd(40), 6*sind(40))', vec_b='v(4*cosd(110), 4*sind(110))', r='8.271454943', varphi='atan(7.615496141/3.228186085)')),
  t(r'Der Punkt \(P\) hat die Polarkoordinaten \((5;\ 75^\circ)\), der Punkt \(Q\) hat \((8;\ 345^\circ)\). Wie weit sind sie voneinander entfernt?', r'\(|\vec{PQ}| \approx 9.43\)',
    r'\(345^\circ\) ist dieselbe Richtung wie \(-15^\circ\). Zwischen den Richtungen liegen \(75^\circ + 15^\circ = 90^\circ\). Zusammen mit dem Ursprung bilden \(P\) und \(Q\) also ein rechtwinkliges Dreieck mit den Katheten \(5\) und \(8\):\[ |\vec{PQ}| = \sqrt{25 + 64} \approx 9.43 \]',
    'norm(v(5*cosd(75), 5*sind(75)) - v(8*cosd(345), 8*sind(345)))', werte=dict(vec_PQ='v(5, 8)')),
 ]),

 # ══ 4.3-3 Zerlegen, Linearkombinationen: Kern ══════════════════════════════════════════
 dict(id='k8', kompetenz='4.3-3', stufe='kern', titel='Im schiefen Gitter', rechner=False, lernen='p6', bild=schiefes_gitter(), terme=False,
  werte=dict(vec_a='v(3, -1)', vec_b='v(1, 2)', vec_c='v(7, 0)', vec_d='v(3.5, -3.5)'),
  auftrag=r'Schreib den Vektor als Linearkombination von \(\vec{a}\) und \(\vec{b}\). Lies die Faktoren am Gitter ab. Die feinen Linien liegen in der Mitte.', teile=[
  t(r'\(\vec{c}\)', r'\(\vec{c} = 2\vec{a} + \vec{b}\)', r'Zwei Schritte in Richtung \(\vec{a}\), dann einen Schritt in Richtung \(\vec{b}\).', 'v(7, 0)'),
  t(r'\(\vec{d}\)', r'\(\vec{d} = \frac{3}{2}\vec{a} - \vec{b}\)', r'Eineinhalb Schritte in Richtung \(\vec{a}\), dann einen Schritt gegen die Richtung von \(\vec{b}\).', 'v(3.5, -3.5)'),
 ]),

 dict(id='k9', kompetenz='4.3-3', stufe='kern', titel='Zwei Richtungen vorgegeben', rechner=False, lernen='p6', karo=60, terme=False,
  bild=tafel([('a)', zerlegbild(**ZERLEGE[0])), ('b)', zerlegbild(**ZERLEGE[1]))], 2, 150),
  auftrag=r'Zerlege den Vektor \(\vec{c}\) zeichnerisch in zwei Vektoren \(\vec{p}\) und \(\vec{q}\), sodass \(\vec{c} = \vec{p} + \vec{q}\) ist, \(\vec{p}\) auf der Geraden \(g\) liegt und \(\vec{q}\) auf der Geraden \(h\). Lies die Komponenten ab (ein Häuschen ist eine Einheit).', teile=[
  t(r'Bild a)', r'\(\vec{p} = \v{6; 2}\), \(\vec{q} = \v{-2; 2}\)' + zerlegbild(**ZERLEGE[0], geloest=True),
    r'Zeichne durch die Spitze von \(\vec{c}\) die Parallelen zu \(g\) und zu \(h\). Sie schneiden auf den beiden Geraden die Spitzen von \(\vec{p}\) und \(\vec{q}\) ab. Kontrolle:\[ \v{6; 2} + \v{-2; 2} = \v{4; 4} \]',
    'anteile(v(4, 4), v(3, 1), v(-1, 1))', werte=dict(vec_p='v(6, 2)', vec_q='v(-2, 2)'), platz=0),
  t(r'Bild b)', r'\(\vec{p} = \v{2; -4}\), \(\vec{q} = \v{3; 3}\)' + zerlegbild(**ZERLEGE[1], geloest=True),
    r'Gleiches Vorgehen: Parallelen durch die Spitze von \(\vec{c}\), dann ablesen. Kontrolle:\[ \v{2; -4} + \v{3; 3} = \v{5; -1} \]',
    'anteile(v(5, -1), v(1, -2), v(1, 1))', werte=dict(vec_p='v(2, -4)', vec_q='v(3, 3)'), platz=0),
 ]),

 dict(id='k10', kompetenz='4.3-3', stufe='kern', titel='Faktoren gesucht', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r'Bestimme \(s\) und \(t\) so, dass \(\vec{c} = s \cdot \vec{a} + t \cdot \vec{b}\) ist. Schreib «nicht möglich», wenn es keine solchen Zahlen gibt.', teile=[
  t(r'\(\vec{a} = \v{6; 2}\), \(\vec{b} = \v{-4; 3}\), \(\vec{c} = \v{1; 9}\)', r'\(s = \frac{3}{2}\), \(t = 2\)',
    r'Jede Komponente gibt eine Gleichung:\[ 6s - 4t = 1 \]\[ 2s + 3t = 9 \]Die zweite Gleichung mal \(3\) gibt \(6s + 9t = 27\). Davon die erste subtrahieren:\[ 13t = 26 \]\[ t = 2 \]\[ 2s = 9 - 6 = 3 \]\[ s = \frac{3}{2} \]',
    'faktoren(v(1, 9), v(6, 2), v(-4, 3))', werte=dict(vec_a='v(6, 2)', vec_b='v(-4, 3)', vec_c='v(1, 9)')),
  t(r'\(\vec{a} = \v{6; -9}\), \(\vec{b} = \v{-4; 6}\), \(\vec{c} = \v{5; -8}\)', r'nicht möglich',
    r'\(\vec{a}\) und \(\vec{b}\) sind kollinear, denn \(\vec{a} = -\frac{3}{2}\vec{b}\). Jede Linearkombination liegt darum auf derselben Geraden. \(\vec{c}\) liegt nicht darauf: \(\frac{5}{6} \neq \frac{-8}{-9}\).',
    "'möglich' if zerlegbar(v(5, -8), v(6, -9), v(-4, 6)) else 'nicht möglich'", werte=dict(vec_a='v(6, -9)', vec_b='v(-4, 6)', vec_c='v(5, -8)')),
 ]),

 dict(id='k11', kompetenz='4.3-3', stufe='kern', titel='Wege im Quader', rechner=False, lernen='p3', bild=quader_ecken(), terme=False, werte=pkt(**QUADER),
  auftrag='Fasse in a) und b) zu einem einzigen Vektor zwischen zwei Ecken des Quaders zusammen. In c) fehlt eine Ecke.', teile=[
  t(r'\(\vec{AF} + \vec{FH} - \vec{CH}\)', r'\(\vec{AC}\) (oder \(\vec{EG}\))', r'\(-\vec{CH} = \vec{HC}\). Die Pfeile hängen aneinander, von \(A\) über \(F\) und \(H\) nach \(C\):\[ \vec{AF} + \vec{FH} + \vec{HC} = \vec{AC} \]Der Vektor von \(E\) nach \(G\) ist derselbe.', '(v(5, 0, 2) + v(-5, 3, 0) - v(-5, 0, 2), v(5, 3, 2) - v(0, 0, 2))'),
  t(r'\(\vec{HG} - \vec{HE} - \vec{BF}\)', r'\(\vec{EC}\)', r'Die Differenz verbindet die Spitzen: \(\vec{HG} - \vec{HE} = \vec{EG}\). Der Vektor \(-\vec{BF}\) führt senkrecht nach unten, gleich wie \(\vec{GC}\):\[ \vec{EG} + \vec{GC} = \vec{EC} \]', 'v(5, 0, 0) - v(0, -3, 0) - v(0, 0, 2)'),
  t(r'\(\vec{BG} - \vec{D\square}\) ergibt \(\vec{BC}\). Welche Ecke gehört ins Kästchen?', r'\(H\)', r'Der abgezogene Vektor ist \(\vec{BG} - \vec{BC} = \vec{CG}\). Er zeigt senkrecht nach oben. Von \(D\) aus führt er zu \(H\): \(\vec{CG} = \vec{DH}\).', "ecke('D', v(0, 3, 2) - v(0, 3, 0))"),
 ]),

 dict(id='k12', kompetenz='4.3-3', stufe='kern', titel='Vektoren in der Pyramide', rechner=False, lernen='p6', bild=schiefe_pyramide(), terme=False, lang=True,
  werte={**pkt(A=(0, 0, 0), B=(4, 0.5, 0), C=(5, 3.5, 0.2), D=(1, 3, 0.2), S=(1.5, 1, 5), M=(3.25, 2.25, 2.6)), 'vec_a': 'v(4, 0.5, 0)', 'vec_b': 'v(1, 3, 0.2)', 'vec_c': 'v(1.5, 1, 5)'},
  auftrag=r'Die Grundfläche \(ABCD\) ist ein Parallelogramm. \(M\) ist die Mitte der Kante \(SC\). Drücke den Vektor durch \(\vec{a}\), \(\vec{b}\) und \(\vec{c}\) aus.', teile=[
  t(r'\(\vec{CS}\)', r'\(\vec{CS} = -\vec{a} - \vec{b} + \vec{c}\)', r'Weg von \(C\) über \(D\) und \(A\) nach \(S\). Von \(C\) nach \(D\) geht es gegen \(\vec{a}\), von \(D\) nach \(A\) gegen \(\vec{b}\):\[ \vec{CS} = -\vec{a} - \vec{b} + \vec{c} \]', 'v(1.5, 1, 5) - v(5, 3.5, 0.2)'),
  t(r'\(\vec{BM}\)', r'\(\vec{BM} = -\frac{1}{2}\vec{a} + \frac{1}{2}\vec{b} + \frac{1}{2}\vec{c}\)',
    r'Weg von \(B\) über \(C\) zur Kantenmitte. Das letzte Stück ist die Hälfte von \(\vec{CS}\) aus a):\[ \vec{BM} = \vec{b} + \frac{1}{2}(-\vec{a} - \vec{b} + \vec{c}) \]\[ \vec{BM} = -\frac{1}{2}\vec{a} + \frac{1}{2}\vec{b} + \frac{1}{2}\vec{c} \]',
    '(v(1.5, 1, 5) + v(5, 3.5, 0.2))/2 - v(4, 0.5, 0)'),
 ]),

 dict(id='k13', kompetenz='4.3-3', stufe='kern', titel='Schnittpunkt im Parallelogramm', rechner=False, lernen='p6', bild=parallelogramm(), terme=False, lang=True,
  werte={**pkt(A=(0, 0), B=(5, 1), C=(6, 4), D=(1, 3), E=(5 + 2/3, 3), T=(3.4, 1.8)), 'vec_a': 'v(5, 1)', 'vec_b': 'v(1, 3)', 's': '3/5', 't': '2/5'},
  auftrag=r'Der Punkt \(E\) teilt die Seite \(BC\) so, dass \(\vec{BE} = \frac{2}{3}\vec{BC}\) ist.', teile=[
  t(r'Drücke \(\vec{AE}\) und \(\vec{BD}\) durch \(\vec{a}\) und \(\vec{b}\) aus.', r'\(\vec{AE} = \vec{a} + \frac{2}{3}\vec{b}\), \(\vec{BD} = \vec{b} - \vec{a}\)',
    r'Von \(A\) über \(B\) nach \(E\), dabei ist \(\vec{BC} = \vec{b}\):\[ \vec{AE} = \vec{a} + \frac{2}{3}\vec{b} \]Von \(B\) zurück nach \(A\), dann nach \(D\):\[ \vec{BD} = -\vec{a} + \vec{b} \]', '(v(17/3, 3), v(1, 3) - v(5, 1))'),
  t(r'Bestimme \(s\) und \(t\) mit \(\vec{AT} = s \cdot \vec{AE}\) und \(\vec{BT} = t \cdot \vec{BD}\). In welchem Verhältnis teilt \(T\) die Diagonale \(BD\)?', r'\(s = \frac{3}{5}\), \(t = \frac{2}{5}\), also \(\frac{|\vec{BT}|}{|\vec{TD}|} = \frac{2}{3}\)',
    r'Zwei Wege von \(A\) nach \(T\), direkt oder über \(B\):\[ s\left(\vec{a} + \frac{2}{3}\vec{b}\right) = \vec{a} + t(\vec{b} - \vec{a}) \]\(\vec{a}\) und \(\vec{b}\) sind nicht kollinear. Darum müssen links und rechts die Faktoren von \(\vec{a}\) gleich sein und ebenso die Faktoren von \(\vec{b}\):\[ s = 1 - t \]\[ \frac{2}{3}s = t \]Einsetzen gibt \(s = 1 - \frac{2}{3}s\), also\[ s = \frac{3}{5}, \quad t = \frac{2}{5} \]\(BT\) macht zwei Fünftel der Diagonale aus, \(TD\) drei Fünftel. Das Verhältnis \(BT\) zu \(TD\) ist zwei zu drei.',
    '(*faktoren(v(5, 1), v(17/3, 3), v(4, -2)), 2/3)'),
 ]),

 # ══ 4.3-3 Vertiefung und Zusatz ═════════════════════════════════════════════════════════
 dict(id='v3', kompetenz='4.3-3', stufe='vertiefung', titel='Linearkombination im Raum', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag='Bestimme die gesuchten Zahlen.', teile=[
  t(r'\(\v{8; 0; 5} = r\v{1; 0; 2} + s\v{0; 3; -1} + t\v{2; 1; 0}\)', r'\(r = 2\), \(s = -1\), \(t = 3\)',
    r'Drei Komponenten, drei Gleichungen:\[ r + 2t = 8 \]\[ 3s + t = 0 \]\[ 2r - s = 5 \]Aus der zweiten folgt \(t = -3s\), aus der dritten \(s = 2r - 5\). Also ist \(t = -6r + 15\). In die erste einsetzen:\[ r - 12r + 30 = 8 \]\[ -11r = -22 \]\[ r = 2, \quad s = -1, \quad t = 3 \]',
    'faktoren(v(8, 0, 5), v(1, 0, 2), v(0, 3, -1), v(2, 1, 0))', werte=dict(r='2', s='-1', t='3')),
  t(r'Für welchen Wert von \(k\) ist \(\vec{c} = \v{k; 8; -6}\) eine Linearkombination von \(\vec{a} = \v{1; 2; -1}\) und \(\vec{b} = \v{3; 0; 2}\)?', r'\(k = 1\)',
    r'Ansatz \(\vec{c} = s \cdot \vec{a} + t \cdot \vec{b}\). Die zweite und die dritte Komponente legen \(s\) und \(t\) fest:\[ 2s = 8 \]\[ -s + 2t = -6 \]\[ s = 4, \quad t = -1 \]Die erste Komponente liefert \(k\):\[ k = 4 \cdot 1 - 1 \cdot 3 = 1 \]Die drei Vektoren liegen dann in einer gemeinsamen Ebene.',
    '1*faktoren(v(8, -6), v(2, -1), v(0, 2))[0] + 3*faktoren(v(8, -6), v(2, -1), v(0, 2))[1]', werte=dict(s='4', t='-1', vec_a='v(1, 2, -1)', vec_b='v(3, 0, 2)', vec_c='v(1, 8, -6)')),
 ]),

 dict(id='z1', kompetenz='4.3-3', stufe='zusatz', titel='Parallele im Dreieck', rechner=False, lernen='p6', lang=True, terme=False,
  werte=dict(vec_CM='k*v(4, 1)', vec_CN='k*v(2, 5)', vec_CA='v(4, 1)', vec_CB='v(2, 5)', vec_MN='k*v(2, 5) - k*v(4, 1)', vec_AB='v(2, 5) - v(4, 1)', vec_MC='-k*v(4, 1)', vec_AC='-1*v(4, 1)'),
  auftrag=r'Im Dreieck \(ABC\) liegt \(M\) auf der Seite \(CA\) und \(N\) auf der Seite \(CB\). Es gilt \(\vec{CM} = k \cdot \vec{CA}\) und \(\vec{CN} = k \cdot \vec{CB}\) mit \(0 \lt k \lt 1\).', teile=[
  t(r'Drücke \(\vec{MN}\) durch \(\vec{AB}\) aus. Was folgt daraus für die Strecke \(MN\), wenn \(M\) und \(N\) die Seitenmitten sind?',
    r'\(\vec{MN} = k \cdot \vec{AB}\). Verbindet \(MN\) die Seitenmitten, so ist sie parallel zu \(AB\) und halb so lang.',
    r'Weg von \(M\) über \(C\) nach \(N\):\[ \vec{MN} = -\vec{CM} + \vec{CN} \]\[ \vec{MN} = -k \cdot \vec{CA} + k \cdot \vec{CB} \]\(k\) ausklammern:\[ \vec{MN} = k\left(\vec{CB} - \vec{CA}\right) = k \cdot \vec{AB} \]\(\vec{MN}\) ist ein Vielfaches von \(\vec{AB}\), also sind die Strecken parallel. Bei den Seitenmitten ist \(k = \frac{1}{2}\): \(MN\) ist halb so lang wie \(AB\).',
    'k*v(2, 5) - k*v(4, 1)'),
 ]),

 # ══ 4.3-4 Begriffe und Raumpunkte: Kern ════════════════════════════════════════════════
 dict(id='k14', kompetenz='4.3-4', stufe='kern', titel='Zuordnen: Zwei Vektoren vergleichen', rechner=False, lernen='p1', bild=drei_dreiecke(), auswahl=BEZIEHUNG,
  werte=pkt(**TRAPEZ), auftrag='Die Figur besteht aus drei gleich grossen gleichseitigen Dreiecken. Welche Beschreibung passt zu den beiden Vektoren?', teile=[
  t(r'\(\vec{AM}\) und \(\vec{DC}\)', BEZIEHUNG[0], r'Beide Strecken sind Seiten eines der gleich grossen Dreiecke, sie sind parallel, und beide Pfeile zeigen nach rechts.', 'beziehung(v(2, 0), v(2, 0))'),
  t(r'\(\vec{AB}\) und \(\vec{CD}\)', BEZIEHUNG[2], r'Die Strecken sind parallel, \(AB\) ist aber doppelt so lang: \(\vec{AB} = -2\,\vec{CD}\).', 'beziehung(v(4, 0), v(-2, 0))'),
  t(r'\(\vec{MD}\) und \(\vec{CB}\)', BEZIEHUNG[1], r'Die Strecken sind parallel und gleich lang. \(\vec{MD}\) zeigt nach links oben, \(\vec{CB}\) nach rechts unten: \(\vec{MD} = -\vec{CB}\).', 'beziehung(v(-1, sqrt(3)), v(1, -sqrt(3)))'),
  t(r'\(\vec{AC}\) und \(\vec{BD}\)', BEZIEHUNG[3], r'Das sind die beiden Diagonalen. Die Figur ist symmetrisch, also sind sie gleich lang. Sie zeigen aber in verschiedene Richtungen.', 'beziehung(v(3, sqrt(3)), v(-3, sqrt(3)))'),
 ]),

 dict(id='k15', kompetenz='4.3-4', stufe='kern', titel='Von Punkt zu Punkt', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='Rechne mit Orts- und Verbindungsvektoren.', teile=[
  t(r'Die Verschiebung \(\vec{a} = \v{-4; 6}\) führt den Punkt \(P\) nach \(Q(1 \mid -2)\). Wo liegt \(P\)?', r'\(P(5 \mid -8)\)',
    r'Vom Ziel aus geht es rückwärts, also mit dem Gegenvektor:\[ \vec{r}_P = \vec{r}_Q - \vec{a} \]\[ \vec{r}_P = \v{1; -2} - \v{-4; 6} = \v{5; -8} \]', 'punkt(1 + 4, -2 - 6)', werte={**pkt(P=(5, -8), Q=(1, -2)), 'vec_a': 'v(-4, 6)'}),
  t(r'Wie weit sind die Punkte \(A(4 \mid -1 \mid 6)\) und \(B(-2 \mid 2 \mid 4)\) voneinander entfernt?', r'\(|\vec{AB}| = 7\)', r'\[ \vec{AB} = \v{-2 - 4; 2 - (-1); 4 - 6} = \v{-6; 3; -2} \]\[ |\vec{AB}| = \sqrt{36 + 9 + 4} = \sqrt{49} = 7 \]', 'norm(v(-2, 2, 4) - v(4, -1, 6))', werte=pkt(A=(4, -1, 6), B=(-2, 2, 4))),
 ]),

 dict(id='k16', kompetenz='4.3-4', stufe='kern', titel='Quader im Koordinatensystem', rechner=False, lernen='p8', bild=quader_achsen(), lang=True, terme=False,
  werte=pkt(A=(3, 0, 0), B=(3, 6, 0), C=(0, 6, 0), D=(0, 0, 0), E=(3, 0, 2), F=(3, 6, 2), G=(0, 6, 2), H=(0, 0, 2), M=(1.5, 3, 2)),
  auftrag=r'Die Kanten des Quaders sind parallel zu den Achsen. \(M\) ist die Mitte der Deckfläche.', teile=[
  t(r'Bestimme die Koordinaten von \(M\) und den Vektor \(\vec{AM}\).', r'\(M(1.5 \mid 3 \mid 2)\), \(\vec{AM} = \v{-1.5; 3; 2}\)', r'\(M\) ist die Mitte der Diagonale \(EG\), also der Mittelwert der Ortsvektoren von \(E\) und \(G\):\[ \vec{r}_M = \frac{1}{2}\left(\v{3; 0; 2} + \v{0; 6; 2}\right) = \v{1.5; 3; 2} \]\[ \vec{AM} = \v{1.5 - 3; 3 - 0; 2 - 0} = \v{-1.5; 3; 2} \]',
    '(punkt(3/2, 6/2, 2), v(3/2, 6/2, 2) - v(3, 0, 0))'),
 ]),

 dict(id='k17', kompetenz='4.3-4', stufe='kern', titel='Ablesen und spiegeln', rechner=False, lernen='p8', bild=raumpunkt(), lang=True, terme=False, werte=dict(P='punkt(2, 4, 3)'),
  auftrag=r'Die gestrichelten Hilfslinien sind parallel zu den Achsen. Sie bilden einen Quader mit \(P\) als Ecke.', teile=[
  t(r'Lies die Koordinaten von \(P\) ab.', r'\(P(2 \mid 4 \mid 3)\)', r'Der Quader endet auf der \(x\)-Achse bei \(2\), auf der \(y\)-Achse bei \(4\) und auf der \(z\)-Achse bei \(3\). Miss nicht von \(P\) waagrecht zur \(z\)-Achse hinüber: Im Schrägbild liegt \(P\) tiefer, weil es weiter vorne ist.', 'punkt(2, 4, 3)'),
  t(r'Spiegle \(P\) an der \(yz\)-Ebene und gib den Bildpunkt \(Q\) an.', r'\(Q(-2 \mid 4 \mid 3)\)', r'Die \(yz\)-Ebene ist die Ebene, in der \(x = 0\) ist. Beim Spiegeln wechselt nur die \(x\)-Koordinate das Vorzeichen.', 'punkt(-2, 4, 3)', werte=dict(Q='punkt(-2, 4, 3)', x='0')),
  t(r'Spiegle \(P\) an der \(z\)-Achse und gib den Bildpunkt \(R\) an.', r'\(R(-2 \mid -4 \mid 3)\)', r'Von \(P\) geht es senkrecht zur Achse zum Punkt \((0 \mid 0 \mid 3)\) und gleich weit darüber hinaus. Die Höhe bleibt, \(x\) und \(y\) wechseln das Vorzeichen.', 'punkt(-2, -4, 3)', werte=dict(R='punkt(-2, -4, 3)')),
 ]),

 dict(id='k18', kompetenz='4.3-4', stufe='kern', titel='Zuordnen: Welches Dreieck?', rechner=False, lernen='p2', auswahl=DREIECK, terme=False,
  auftrag=r'Rechne mit den Seitenlängen. Was trifft auf das Dreieck \(ABC\) zu? Eine Beschreibung bleibt übrig.', teile=[
  t(r'\(A(1 \mid 2 \mid 3)\), \(B(3 \mid 3 \mid 5)\), \(C(2 \mid 4 \mid 1)\)', DREIECK[2], r'Es genügen die Quadrate der Seitenlängen:\[ |\vec{AB}|^2 = 4 + 1 + 4 = 9 \]\[ |\vec{AC}|^2 = 1 + 4 + 4 = 9 \]\[ |\vec{BC}|^2 = 1 + 1 + 16 = 18 \]Zwei Seiten sind gleich lang, und \(9 + 9 = 18\) passt zum Satz des Pythagoras.',
    'dreieck(v(1, 2, 3), v(3, 3, 5), v(2, 4, 1))', werte=pkt(A=(1, 2, 3), B=(3, 3, 5), C=(2, 4, 1))),
  t(r'\(A(0 \mid 1 \mid -2)\), \(B(2 \mid 3 \mid -1)\), \(C(2 \mid 2 \mid 0)\)', DREIECK[0], r'\[ |\vec{AB}|^2 = 4 + 4 + 1 = 9 \]\[ |\vec{AC}|^2 = 4 + 1 + 4 = 9 \]\[ |\vec{BC}|^2 = 0 + 1 + 1 = 2 \]Zwei Seiten sind gleich lang. Der längsten Seite liegt kein rechter Winkel gegenüber, denn \(9 + 2 \neq 9\).',
    'dreieck(v(0, 1, -2), v(2, 3, -1), v(2, 2, 0))', werte=pkt(A=(0, 1, -2), B=(2, 3, -1), C=(2, 2, 0))),
  t(r'\(A(-1 \mid 2 \mid 4)\), \(B(1 \mid 3 \mid 6)\), \(C(1 \mid -2 \mid 4)\)', DREIECK[1], r'\[ |\vec{AB}|^2 = 4 + 1 + 4 = 9 \]\[ |\vec{AC}|^2 = 4 + 16 + 0 = 20 \]\[ |\vec{BC}|^2 = 0 + 25 + 4 = 29 \]Alle Seiten sind verschieden lang. Wegen \(9 + 20 = 29\) liegt bei \(A\) ein rechter Winkel.',
    'dreieck(v(-1, 2, 4), v(1, 3, 6), v(1, -2, 4))', werte=pkt(A=(-1, 2, 4), B=(1, 3, 6), C=(1, -2, 4))),
 ]),

 # ══ 4.3-5 Komponenten und Skalarprodukt: Kern ══════════════════════════════════════════
 dict(id='k19', kompetenz='4.3-5', stufe='kern', titel='Komponentenweise rechnen', rechner=False, lernen='p5', lang=True, terme=False,
  werte=dict(vec_a='v(-2, 5, 1)', vec_b='v(4, 0, -3)', vec_c='v(1, -6, 2)'),
  auftrag=r'Gegeben sind \(\vec{a} = \v{-2; 5; 1}\), \(\vec{b} = \v{4; 0; -3}\) und \(\vec{c} = \v{1; -6; 2}\).', teile=[
  t(r'Berechne \(3\vec{a} - 2\vec{b} + \vec{c}\).', r'\(3\vec{a} - 2\vec{b} + \vec{c} = \v{-13; 9; 11}\)', r'Zuerst die Vielfachen, dann Zeile für Zeile zusammenzählen:\[ \v{-6; 15; 3} - \v{8; 0; -6} + \v{1; -6; 2} \]\[ = \v{-13; 9; 11} \]', '3*v(-2, 5, 1) - 2*v(4, 0, -3) + v(1, -6, 2)'),
 ]),

 dict(id='k20', kompetenz='4.3-5', stufe='kern', titel='Fehlende Komponenten', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Bestimme alle Werte der unbekannten Zahlen.', teile=[
  t(r'\(\vec{a} = \v{6; p; -9}\) und \(\vec{b} = \v{-4; 10; q}\) sind kollinear.', r'\(p = -15\), \(q = 6\)', r'Kollinear heisst \(\vec{a} = k \cdot \vec{b}\). Die erste Zeile legt \(k\) fest:\[ 6 = -4k \]\[ k = -\frac{3}{2} \]Die beiden anderen Zeilen:\[ p = 10k = -15 \]\[ -9 = -\frac{3}{2}q \]\[ q = 6 \]',
    '(10*6/(-4), -9*(-4)/6)', werte=dict(p='-15', q='6', k='-3/2', vec_a='v(6, -15, -9)', vec_b='v(-4, 10, 6)')),
  t(r'Der Vektor \(\v{6; x; -6}\) hat den Betrag \(11\).', r'\(x = 7\) oder \(x = -7\)', r'\[ \sqrt{36 + x^2 + 36} = 11 \]Quadrieren:\[ 72 + x^2 = 121 \]\[ x^2 = 49 \]\[ x = 7 \quad \text{oder} \quad x = -7 \]', 'tuple(reversed(nullstellen(lambda x: 36 + x**2 + 36 - 121, -20, 20)))', werte=dict(x=['7', '-7'])),
 ]),

 dict(id='k21', kompetenz='4.3-5', stufe='kern', titel='Skalarprodukt und Winkel', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag=r'Bestimme in a) die Vektoren, in b) und c) das Skalarprodukt.', teile=[
  t(r'Gib zwei Vektoren an, die senkrecht auf \(\v{3; -2; 5}\) stehen und nicht kollinear sind.', r'zum Beispiel \(\v{2; 3; 0}\) und \(\v{5; 0; -3}\)', r'Senkrecht heisst: Das Skalarprodukt ist null. Am schnellsten geht es, wenn eine Komponente null ist. Die beiden anderen vertauschst du und wechselst bei einer das Vorzeichen:\[ 3 \cdot 2 + (-2) \cdot 3 + 5 \cdot 0 = 0 \]\[ 3 \cdot 5 + (-2) \cdot 0 + 5 \cdot (-3) = 0 \]Viele Antworten sind richtig. Die Kontrolle ist immer das Skalarprodukt mit \(\v{3; -2; 5}\).',
    '(v(2, 3, 0), v(5, 0, -3)) if gleich(skalar(v(3, -2, 5), v(2, 3, 0)), 0) and gleich(skalar(v(3, -2, 5), v(5, 0, -3)), 0) and not kollinear(v(2, 3, 0), v(5, 0, -3)) else None'),
  t(r'\(\vec{a} \cdot \vec{b}\) mit \(|\vec{a}| = 6\), \(|\vec{b}| = 7\) und dem Zwischenwinkel \(120^\circ\)', r'\(\vec{a} \cdot \vec{b} = -21\)', r'\[ \vec{a} \cdot \vec{b} = 6 \cdot 7 \cdot \cos 120^\circ \]\[ \vec{a} \cdot \vec{b} = 42 \cdot \left(-\frac{1}{2}\right) = -21 \]Ein stumpfer Winkel gibt ein negatives Skalarprodukt.', '6*7*cosd(120)', werte=dict(vec_a='v(6, 0)', vec_b='v(-3.5, 3.5*sqrt(3))')),
  t(r'\(\vec{AB} \cdot \vec{BC}\) im gleichseitigen Dreieck \(ABC\) mit der Seitenlänge \(8\)', r'\(\vec{AB} \cdot \vec{BC} = -32\)', r'Der Zwischenwinkel gilt für zwei Pfeile mit demselben Anfangspunkt. Verschiebt man \(\vec{AB}\) nach \(B\), so zeigt er über \(B\) hinaus. Der Winkel zu \(\vec{BC}\) ist darum nicht \(60^\circ\), sondern \(180^\circ - 60^\circ = 120^\circ\):\[ \vec{AB} \cdot \vec{BC} = 8 \cdot 8 \cdot \cos 120^\circ = -32 \]',
    'skalar(v(8, 0), v(4, 4*sqrt(3)) - v(8, 0))', werte=dict(vec_AB='v(8, 0)', vec_BC='v(-4, 4*sqrt(3))')),
 ]),

 dict(id='k22', kompetenz='4.3-5', stufe='kern', titel='Zuordnen: Zahl oder Vektor?', rechner=False, lernen='p9', auswahl=ART, terme=False,
  werte=dict(vec_a='v(2, -5, 4)', vec_b='v(6, 1, -3)', vec_c='v(1, 1, 2)'),
  auftrag=r'\(\vec{a}\), \(\vec{b}\) und \(\vec{c}\) sind Vektoren im Raum, keiner ist der Nullvektor. Was ergibt der Ausdruck?', teile=[
  t(r'\(\vec{a} \cdot \vec{b} + |\vec{c}|\)', ART[0], r'Das Skalarprodukt ist eine Zahl, der Betrag auch. Zwei Zahlen darf man addieren.', 'art(lambda a, b, c: a*b + abs(c))'),
  t(r'\((\vec{a} \cdot \vec{b}) \cdot \vec{c}\)', ART[1], r'In der Klammer steht eine Zahl. Zahl mal Vektor gibt ein Vielfaches von \(\vec{c}\).', 'art(lambda a, b, c: (a*b)*c)'),
  t(r'\(\vec{a} + \vec{b} \cdot \vec{c}\)', ART[2], r'Punkt vor Strich: \(\vec{b} \cdot \vec{c}\) ist eine Zahl. Eine Zahl kann man nicht zu einem Vektor addieren.', 'art(lambda a, b, c: a + b*c)'),
 ]),

 dict(id='k23', kompetenz='4.3-5', stufe='kern', titel='Rechte Winkel', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Bestimme alle Lösungen.', teile=[
  t(r'Für welche Werte von \(k\) steht \(\v{k; -1; 2}\) senkrecht auf \(\v{k; k; -3}\)?', r'\(k = 3\) oder \(k = -2\)', r'Senkrecht heisst: Das Skalarprodukt ist null.\[ k^2 - k - 6 = 0 \]\[ (k - 3)(k + 2) = 0 \]\[ k = 3 \quad \text{oder} \quad k = -2 \]', 'tuple(reversed(nullstellen(lambda k: skalar(v(k, -1, 2), v(k, k, -3)), -20, 20)))', werte=dict(k=['3', '-2'])),
  t(r'\(A(1 \mid 2)\) und \(B(5 \mid 5)\) sind benachbarte Ecken eines Quadrats \(ABCD\). Bestimme \(C\) und \(D\).', r'\(C_1(2 \mid 9)\), \(D_1(-2 \mid 6)\) oder \(C_2(8 \mid 1)\), \(D_2(4 \mid -2)\)',
    r'Die Seite \(BC\) steht senkrecht auf \(AB\) und ist gleich lang. In der Ebene genügt es, die Komponenten zu vertauschen und bei einer das Vorzeichen zu wechseln:\[ \vec{AB} = \v{4; 3}, \quad \vec{BC} = \v{-3; 4} \]Von \(B\) und von \(A\) aus führt dieser Vektor zu \(C\) und \(D\). Auch der Gegenvektor \(\v{3; -4}\) passt, das Quadrat liegt dann auf der anderen Seite von \(AB\).',
    'tuple(punkt(*(x + z*v(-3, 4))) for z in (1, -1) for x in (v(5, 5), v(1, 2))) if gleich(skalar(v(4, 3), v(-3, 4)), 0) and gleich(norm(v(4, 3)), norm(v(-3, 4))) else None', werte=pkt(A=(1, 2), B=(5, 5), C=(2, 9), D=(-2, 6))),
  t(r'\(\vec{a} = \v{2; -3; 6}\) und \(\vec{b} = \v{1; 2; -2}\). Für welche Werte von \(k\) stehen \(\vec{a} + k\vec{b}\) und \(\vec{a} - k\vec{b}\) senkrecht aufeinander?', r'\(k = \frac{7}{3}\) oder \(k = -\frac{7}{3}\)',
    r'Ausmultiplizieren, die gemischten Produkte heben sich auf:\[ (\vec{a} + k\vec{b}) \cdot (\vec{a} - k\vec{b}) = |\vec{a}|^2 - k^2|\vec{b}|^2 \]Mit \(|\vec{a}| = 7\) und \(|\vec{b}| = 3\):\[ 49 - 9k^2 = 0 \]\[ k^2 = \frac{49}{9} \]\[ k = \frac{7}{3} \quad \text{oder} \quad k = -\frac{7}{3} \]',
    'tuple(reversed(nullstellen(lambda k: skalar(v(2, -3, 6) + k*v(1, 2, -2), v(2, -3, 6) - k*v(1, 2, -2)), -20, 20)))', werte=dict(k=['7/3', '-7/3'], vec_a='v(2, -3, 6)', vec_b='v(1, 2, -2)')),
 ]),

 dict(id='k24', kompetenz='4.3-5', stufe='kern', titel='Anteil in einer Richtung', rechner=False, lernen='p11', lang=True, terme=False,
  auftrag='Bestimme die gesuchten Vektoren.', teile=[
  t(r'\(\vec{p}\) ist die Normalprojektion von \(\vec{a} = \v{1; 8}\) auf \(\vec{b} = \v{2; 3}\).', r'\(\vec{p} = \v{4; 6}\)' + projektionsbild(),
    r'\[ \vec{p} = \frac{\vec{a} \cdot \vec{b}}{|\vec{b}|^2} \cdot \vec{b} \]\[ \vec{p} = \frac{2 + 24}{4 + 9} \cdot \v{2; 3} = 2 \cdot \v{2; 3} = \v{4; 6} \]', 'v(*fuss(v(1, 8), v(0, 0), v(2, 3)))', werte=dict(vec_a='v(1, 8)', vec_b='v(2, 3)', vec_p='v(4, 6)')),
  t(r'Zerlege \(\vec{a} = \v{1; 6; -8}\) in \(\vec{a} = \vec{p} + \vec{q}\), sodass \(\vec{p}\) parallel zu \(\vec{b} = \v{3; 0; -4}\) ist und \(\vec{q}\) senkrecht dazu.', r'\(\vec{p} = \v{4.2; 0; -5.6}\), \(\vec{q} = \v{-3.2; 6; -2.4}\)',
    r'\(\vec{p}\) ist die Normalprojektion auf \(\vec{b}\):\[ \vec{p} = \frac{3 + 0 + 32}{9 + 0 + 16} \cdot \v{3; 0; -4} = \frac{7}{5} \cdot \v{3; 0; -4} \]\[ \vec{p} = \v{4.2; 0; -5.6} \]Der Rest ist \(\vec{q}\):\[ \vec{q} = \vec{a} - \vec{p} = \v{-3.2; 6; -2.4} \]Kontrolle: \(\vec{q} \cdot \vec{b} = -9.6 + 9.6 = 0\).',
    '(v(*fuss(v(1, 6, -8), v(0, 0, 0), v(3, 0, -4))), v(1, 6, -8) - v(*fuss(v(1, 6, -8), v(0, 0, 0), v(3, 0, -4))))', werte=dict(vec_a='v(1, 6, -8)', vec_b='v(3, 0, -4)', vec_p='v(4.2, 0, -5.6)', vec_q='v(-3.2, 6, -2.4)')),
 ]),

 # ══ 4.3-5 Vertiefung und Zusatz ═════════════════════════════════════════════════════════
 dict(id='v4', kompetenz='4.3-5', stufe='vertiefung', titel='Skalarprodukt ohne Komponenten', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag='Von den Vektoren sind nur Beträge, Winkel oder Skalarprodukte bekannt.', teile=[
  t(r'\(|\vec{a}| = 3\), \(|\vec{b}| = 5\) und \(\vec{a} \cdot \vec{b} = -6\). Berechne \((2\vec{a} - \vec{b}) \cdot (\vec{a} + 3\vec{b})\).', r'\(-87\)',
    r'Ausmultiplizieren und \(\vec{a} \cdot \vec{a} = |\vec{a}|^2\) verwenden:\[ 2|\vec{a}|^2 + 6\,\vec{a} \cdot \vec{b} - \vec{a} \cdot \vec{b} - 3|\vec{b}|^2 \]\[ = 2 \cdot 9 + 5 \cdot (-6) - 3 \cdot 25 = -87 \]', 'skalar(2*v(3, 0) - v(-2, sqrt(21)), v(3, 0) + 3*v(-2, sqrt(21)))', werte=dict(vec_a='v(3, 0)', vec_b='v(-2, sqrt(21))')),
  t(r'\(|\vec{a}| = 5\), \(|\vec{b}| = 3\), der Zwischenwinkel beträgt \(60^\circ\). Berechne \(|\vec{a} + \vec{b}|\).', r'\(|\vec{a} + \vec{b}| = 7\)',
    r'Das Quadrat des Betrags ist das Skalarprodukt mit sich selbst:\[ |\vec{a} + \vec{b}|^2 = |\vec{a}|^2 + 2\,\vec{a} \cdot \vec{b} + |\vec{b}|^2 \]\[ |\vec{a} + \vec{b}|^2 = 25 + 2 \cdot 5 \cdot 3 \cdot \frac{1}{2} + 9 = 49 \]\[ |\vec{a} + \vec{b}| = 7 \]', 'norm(v(5, 0) + v(3*cosd(60), 3*sind(60)))', werte=dict(vec_a='v(5, 0)', vec_b='v(1.5, 1.5*sqrt(3))')),
  t(r'\(|\vec{a}| = 2\), \(|\vec{b}| = 3\) und \(|\vec{a} - \vec{b}| = \sqrt{19}\). Wie gross ist der Winkel \(\varphi\) zwischen \(\vec{a}\) und \(\vec{b}\)?', r'\(\varphi = 120^\circ\)',
    r'Das Quadrat des Betrags ausmultiplizieren:\[ |\vec{a} - \vec{b}|^2 = |\vec{a}|^2 - 2\,\vec{a} \cdot \vec{b} + |\vec{b}|^2 \]\[ 19 = 4 - 2\,\vec{a} \cdot \vec{b} + 9 \]\[ \vec{a} \cdot \vec{b} = -3 \]Daraus der Winkel:\[ \cos\varphi = \frac{-3}{2 \cdot 3} = -\frac{1}{2} \]\[ \varphi = 120^\circ \]', 'acosd((4 + 9 - 19)/2/(2*3))', werte=dict(varphi='2*pi/3', vec_a='v(2, 0)', vec_b='v(-1.5, 1.5*sqrt(3))')),
 ]),

 dict(id='v5', kompetenz='4.3-5', stufe='vertiefung', titel='Dritte Kante gesucht', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Von einer Ecke eines Würfels gehen die Kanten \(\vec{a} = \v{1; 4; 8}\) und \(\vec{b} = \v{8; -4; 1}\) aus.', teile=[
  t(r'Bestimme alle Möglichkeiten für die dritte Kante \(\vec{c}\), die von dieser Ecke ausgeht.', r'\(\vec{c} = \v{4; 7; -4}\) oder \(\vec{c} = \v{-4; -7; 4}\)',
    r'\(\vec{c} = \v{x; y; z}\) steht senkrecht auf beiden Kanten:\[ x + 4y + 8z = 0 \]\[ 8x - 4y + z = 0 \]Zusammengezählt gibt das \(9x + 9z = 0\), also \(z = -x\). In die erste Gleichung:\[ 4y = 7x \]Eine Zahl ist frei wählbar. Mit \(x = 4\) gibt es keine Brüche, dann ist \(y = 7\) und \(z = -4\). Dieser Vektor hat den Betrag\[ \sqrt{16 + 49 + 16} = 9 \]Die Kanten \(\vec{a}\) und \(\vec{b}\) haben ebenfalls die Länge \(9\). Der Vektor passt also genau, und sein Gegenvektor auch.',
    '(norm(v(1, 4, 8))*lot(v(1, 4, 8), v(8, -4, 1)), -norm(v(8, -4, 1))*lot(v(1, 4, 8), v(8, -4, 1)))', werte=dict(vec_a='v(1, 4, 8)', vec_b='v(8, -4, 1)', vec_c=['v(4, 7, -4)', 'v(-4, -7, 4)', 'v(x, y, z)'], x='4', y='7', z='-4')),
 ]),

 dict(id='z2', kompetenz='4.3-5', stufe='zusatz', titel='Gleich lange Diagonalen', rechner=False, lernen='p9', lang=True, terme=False,
  werte=dict(vec_a='v(5, 0)', vec_b='v(0, 3)'),
  auftrag=r'Die Vektoren \(\vec{a}\) und \(\vec{b}\) spannen ein Parallelogramm auf. Seine Diagonalen sind gleich lang.', teile=[
  t(r'Drücke die Diagonalen durch \(\vec{a}\) und \(\vec{b}\) aus. Zeige mit dem Skalarprodukt, dass das Parallelogramm ein Rechteck ist.', r'Die Diagonalen sind \(\vec{a} + \vec{b}\) und \(\vec{a} - \vec{b}\). Aus gleicher Länge folgt \(\vec{a} \cdot \vec{b} = 0\), also stehen die Seiten senkrecht aufeinander.',
    r'Auch die Quadrate der Beträge sind gleich:\[ |\vec{a} + \vec{b}|^2 = |\vec{a} - \vec{b}|^2 \]Beide Seiten ausmultiplizieren. \(|\vec{a}|^2\) und \(|\vec{b}|^2\) stehen links und rechts und fallen weg:\[ 2\,\vec{a} \cdot \vec{b} = -2\,\vec{a} \cdot \vec{b} \]\[ 4\,\vec{a} \cdot \vec{b} = 0 \]\[ \vec{a} \cdot \vec{b} = 0 \]Keine Seite ist der Nullvektor, also ist der Winkel dazwischen ein rechter. Ein Parallelogramm mit einem rechten Winkel ist ein Rechteck.',
    '(v(5, 0) + v(0, 3), v(5, 0) - v(0, 3), 0) if gleich(norm(v(5, 0) + v(0, 3)), norm(v(5, 0) - v(0, 3))) and not gleich(norm(v(5, 1) + v(0, 3)), norm(v(5, 1) - v(0, 3))) else None'),
 ]),

 # ══ 4.3-6 Geraden: Kern ════════════════════════════════════════════════════════════════
 dict(id='k25', kompetenz='4.3-6', stufe='kern', titel='Geradengleichungen aufstellen', rechner=False, lernen='p12', lang=True, terme=False,
  auftrag=r'Gib in a) bis c) eine Parametergleichung der Geraden an, in d) die Gleichung \(y = mx + q\).' + VIELE, teile=[
  t(r'Gerade durch \(A(5 \mid -2 \mid 0)\) und \(B(1 \mid 4 \mid -3)\)', r'\(\vec{r} = \v{5; -2; 0} + t\v{-4; 6; -3}\)', r'Der Richtungsvektor führt von einem Punkt zum andern:\[ \vec{AB} = \v{1 - 5; 4 + 2; -3 - 0} = \v{-4; 6; -3} \]Als Stützpunkt dient \(A\).',
    'v(5, -2, 0) + t*(v(1, 4, -3) - v(5, -2, 0))', werte={**pkt(A=(5, -2, 0), B=(1, 4, -3)), 'vec_r': 'v(5, -2, 0) + t*v(-4, 6, -3)'}),
  t(r'Gerade durch \(P(0 \mid 7 \mid -1)\), parallel zu \(\vec{r} = \v{3; 3; 8} + s\v{1; 0; -6}\)', r'\(\vec{r} = \v{0; 7; -1} + t\v{1; 0; -6}\)', r'Parallele Geraden haben kollineare Richtungsvektoren. Der Richtungsvektor wird übernommen, neuer Stützpunkt ist \(P\).',
    'v(0, 7, -1) + t*v(1, 0, -6)', werte=dict(P='punkt(0, 7, -1)', vec_r=['v(0, 7, -1) + t*v(1, 0, -6)', 'v(3, 3, 8) + s*v(1, 0, -6)'])),
  t(r'Gerade durch \(P(4 \mid 1)\), senkrecht zur Geraden \(y = 2x - 1\)', r'\(\vec{r} = \v{4; 1} + t\v{-2; 1}\)', r'Die Steigung \(2\) heisst: \(1\) nach rechts, \(2\) nach oben. Die gegebene Gerade hat also die Richtung \(\v{1; 2}\). Senkrecht dazu steht \(\v{-2; 1}\), denn\[ 1 \cdot (-2) + 2 \cdot 1 = 0 \]', 'v(4, 1) + t*v(-2, 1) if gleich(skalar(v(1, 3 - 1), v(-2, 1)), 0) else None', werte=dict(vec_r='v(4, 1) + t*v(-2, 1)', P='punkt(4, 1)', x='1.7', y='2*1.7 - 1')),
  t(r'\(\vec{r} = \v{-6; 1} + t\v{2; 5}\)', r'\(y = \frac{5}{2}x + 16\)', r'Die Steigung ist zweite durch erste Komponente des Richtungsvektors: \(m = \frac{5}{2}\). Den Punkt \((-6 \mid 1)\) einsetzen:\[ 1 = \frac{5}{2} \cdot (-6) + q \]\[ q = 16 \]', '1 + 5/2*(x + 6)', werte=dict(vec_r='v(-6, 1) + t*v(2, 5)', m='5/2', q='16', y='5/2*x + 16')),
 ]),

 dict(id='k26', kompetenz='4.3-6', stufe='kern', titel='Vom Bild zum Schnittpunkt', rechner=False, lernen='p15', bild=zwei_geraden(), lang=True, terme=False,
  auftrag='Auf jeder Geraden sind zwei Gitterpunkte markiert.' + VIELE, teile=[
  t(r'Gib für \(g\) und \(h\) je eine Parametergleichung an.', r'\(g\): \(\vec{r} = \v{-3; 2} + t\v{2; -1}\), \(h\): \(\vec{r} = \v{1; -3} + s\v{2; 3}\)', r'Von \((-3 \mid 2)\) nach \((1 \mid 0)\) geht es \(4\) nach rechts und \(2\) nach unten, halbiert \(\v{2; -1}\). Von \((1 \mid -3)\) nach \((5 \mid 3)\) geht es \(4\) nach rechts und \(6\) nach oben, halbiert \(\v{2; 3}\).',
    '(None, v(-3, 2) + t*(v(1, 0) - v(-3, 2))/2, None, v(1, -3) + s*(v(5, 3) - v(1, -3))/2)', werte=dict(vec_r=['v(-3, 2) + t*v(2, -1)', 'v(1, -3) + s*v(2, 3)'])),
  t(r'Berechne den Schnittpunkt \(S\) genau.', r'\(S(2.5 \mid -0.75)\)', r'Gleichsetzen, Zeile für Zeile:\[ -3 + 2t = 1 + 2s \]\[ 2 - t = -3 + 3s \]Aus der ersten folgt \(s = t - 2\). In die zweite einsetzen:\[ 2 - t = -3 + 3t - 6 \]\[ 4t = 11 \]\[ t = \frac{11}{4}, \quad s = \frac{3}{4} \]Mit \(t\) in die Gleichung von \(g\):\[ \vec{r}_S = \v{-3; 2} + \frac{11}{4}\v{2; -1} = \v{2.5; -0.75} \]',
    'punkt(*schnitt(v(-3, 2), v(2, -1), v(1, -3), v(2, 3)))', werte=dict(t='11/4', s='3/4', **pkt(S=(2.5, -0.75)))),
 ]),

 dict(id='k27', kompetenz='4.3-6', stufe='kern', titel='Geraden am Haus', rechner=False, lernen='p12', bild=haus(), lang=True, terme=False,
  auftrag=r'Das Haus ist \(4\) m breit, \(8\) m lang und an der Wand \(3\) m hoch. Der First \(IJ\) liegt \(5\) m über dem Boden, genau über der Mitte des Hauses. \(M\) ist die Mitte des Firsts. Eine Einheit entspricht \(1\) m. Gib eine Parametergleichung an.' + VIELE, teile=[
  t(r'Gerade \(g\) durch \(F\) und \(J\)', r'\(\vec{r} = \v{4; 8; 3} + t\v{-1; 0; 1}\)', r'Aus dem Bild: \(F(4 \mid 8 \mid 3)\) und \(J(2 \mid 8 \mid 5)\).\[ \vec{FJ} = \v{2 - 4; 8 - 8; 5 - 3} = \v{-2; 0; 2} \]Als Richtungsvektor genügt \(\v{-1; 0; 1}\).', 'v(4, 8, 3) + t*(v(2, 8, 5) - v(4, 8, 3))/2', werte={**pkt(F=(4, 8, 3), J=(2, 8, 5)), 'vec_r': 'v(4, 8, 3) + t*v(-1, 0, 1)'}),
  t(r'Gerade \(h\) durch \(A\) und \(M\)', r'\(\vec{r} = \v{4; 0; 0} + t\v{-2; 4; 5}\)', r'Aus dem Bild: \(A(4 \mid 0 \mid 0)\) und \(M(2 \mid 4 \mid 5)\).\[ \vec{AM} = \v{2 - 4; 4 - 0; 5 - 0} = \v{-2; 4; 5} \]', 'v(4, 0, 0) + t*(v(2, 4, 5) - v(4, 0, 0))', werte={**pkt(A=(4, 0, 0), M=(2, 4, 5)), 'vec_r': 'v(4, 0, 0) + t*v(-2, 4, 5)'}),
 ]),

 dict(id='k28', kompetenz='4.3-6', stufe='kern', titel='Zuordnen: Lage im Koordinatensystem', rechner=False, lernen='p12', auswahl=BESONDERS, terme=False,
  auftrag='Was trifft auf die Gerade zu?', teile=[
  t(r'\(\vec{r} = \v{3; 0; -2} + t\v{5; 0; 1}\)', BESONDERS[1], r'Die \(y\)-Koordinate ist für jedes \(t\) null. Alle Punkte liegen in der \(xz\)-Ebene.', 'besonders(v(3, 0, -2), v(5, 0, 1))', werte=dict(vec_r='v(3, 0, -2) + t*v(5, 0, 1)')),
  t(r'\(\vec{r} = \v{1; 4; 0} + t\v{0; 0; -3}\)', BESONDERS[2], r'Nur die \(z\)-Koordinate ändert sich, die Gerade steht senkrecht auf der \(xy\)-Ebene.', 'besonders(v(1, 4, 0), v(0, 0, -3))', werte=dict(vec_r='v(1, 4, 0) + t*v(0, 0, -3)')),
  t(r'\(\vec{r} = \v{-2; 6; 4} + t\v{1; -3; -2}\)', BESONDERS[0], r'Aus \(-2 + t = 0\) folgt \(t = 2\). Damit werden auch die beiden anderen Koordinaten null.', 'besonders(v(-2, 6, 4), v(1, -3, -2))', werte=dict(vec_r='v(-2, 6, 4) + t*v(1, -3, -2)', t=['2', 't'])),
  t(r'\(\vec{r} = \v{2; -1; 5} + t\v{3; 7; 0}\)', BESONDERS[3], r'Die \(z\)-Koordinate ist für jedes \(t\) gleich \(5\). Die Gerade verläuft waagrecht in der Höhe \(5\).', 'besonders(v(2, -1, 5), v(3, 7, 0))', werte=dict(vec_r='v(2, -1, 5) + t*v(3, 7, 0)', z='5')),
 ]),

 dict(id='k29', kompetenz='4.3-6', stufe='kern', titel='Punkte auf einer Geraden', rechner=False, lernen='p13', lang=True, terme=False,
  auftrag=r'Gegeben ist die Gerade \(g\): \(\vec{r} = \v{-3; 7; 2} + t\v{3; -2; 4}\).', teile=[
  t(r'Liegen \(P(6 \mid 1 \mid 14)\) und \(Q(-9 \mid 11 \mid -4)\) auf \(g\)?', r'\(P\) ja, \(Q\) nein', r'Für \(P\) liefert jede Zeile denselben Parameter:\[ -3 + 3t = 6 \]\[ 7 - 2t = 1 \]\[ 2 + 4t = 14 \]Überall ist \(t = 3\), also liegt \(P\) auf \(g\). Für \(Q\):\[ -3 + 3t = -9 \]\[ 7 - 2t = 11 \]Beide Zeilen geben \(t = -2\). Die dritte Zeile gibt aber \(2 + 4 \cdot (-2) = -6\) statt \(-4\), also liegt \(Q\) nicht auf \(g\).',
    r"r'\(P\) ja, \(Q\) nein' if auf(v(6, 1, 14), v(-3, 7, 2), v(3, -2, 4)) and not auf(v(-9, 11, -4), v(-3, 7, 2), v(3, -2, 4)) else ''", werte=dict(t=['3', '-2'], P='punkt(6, 1, 14)', Q='punkt(-9, 11, -4)')),
  t(r'Welcher Punkt \(R\) von \(g\) hat gleiche \(x\)- und \(y\)-Koordinaten?', r'\(R(3 \mid 3 \mid 10)\)', r'Die ersten beiden Zeilen müssen denselben Wert geben:\[ -3 + 3t = 7 - 2t \]\[ 5t = 10 \]\[ t = 2 \]\[ \vec{r}_R = \v{-3; 7; 2} + 2\v{3; -2; 4} = \v{3; 3; 10} \]', 'punkt(*(v(-3, 7, 2) + 10/5*v(3, -2, 4)))', werte=dict(t='2', **pkt(R=(3, 3, 10)))),
 ]),

 dict(id='k30', kompetenz='4.3-6', stufe='kern', titel='Lage zweier Geraden', rechner=False, lernen='p14', lang=True, terme=False,
  auftrag=r'Wie liegt die Gerade \(h\) zur Geraden \(g\): \(\vec{r} = \v{2; 1; -1} + t\v{1; -2; 3}\)? Antworte mit «identisch», «echt parallel», «schneidend» oder «windschief» und gib einen allfälligen Schnittpunkt an.', teile=[
  t(r'\(h\): \(\vec{r} = \v{4; -3; 6} + s\v{-2; 4; -6}\)', 'echt parallel', r'Die Richtungsvektoren sind kollinear: \(\v{-2; 4; -6} = -2\v{1; -2; 3}\). Liegt der Stützpunkt von \(h\) auf \(g\)? Aus \(2 + t = 4\) folgt \(t = 2\). Die zweite Zeile stimmt, denn \(1 - 2 \cdot 2 = -3\). Die dritte gibt \(-1 + 3 \cdot 2 = 5\) statt \(6\). Der Punkt liegt nicht auf \(g\).',
    'lage(v(2, 1, -1), v(1, -2, 3), v(4, -3, 6), v(-2, 4, -6))', werte=dict(vec_r='v(4, -3, 6) + s*v(-2, 4, -6)', t='2')),
  t(r'\(h\): \(\vec{r} = \v{1; 3; -4} + s\v{4; -8; 12}\)', 'identisch', r'Die Richtungsvektoren sind kollinear: \(\v{4; -8; 12} = 4\v{1; -2; 3}\). Der Stützpunkt von \(h\) liegt auf \(g\), denn mit \(t = -1\) stimmen alle drei Zeilen:\[ \v{2; 1; -1} - \v{1; -2; 3} = \v{1; 3; -4} \]',
    'lage(v(2, 1, -1), v(1, -2, 3), v(1, 3, -4), v(4, -8, 12))', werte=dict(vec_r='v(1, 3, -4) + s*v(4, -8, 12)', t='-1')),
  t(r'\(h\): \(\vec{r} = \v{7; -2; 3} + s\v{3; 1; -2}\)', r'schneidend, \(S(4 \mid -3 \mid 5)\)', r'Die Richtungsvektoren sind nicht kollinear. Gleichsetzen:\[ 2 + t = 7 + 3s \]\[ 1 - 2t = -2 + s \]\[ -1 + 3t = 3 - 2s \]Aus der ersten Zeile folgt \(t = 5 + 3s\). In die zweite:\[ 1 - 10 - 6s = -2 + s \]\[ s = -1, \quad t = 2 \]Kontrolle in der dritten Zeile: links \(-1 + 6 = 5\), rechts \(3 + 2 = 5\). Die Geraden schneiden sich. \(t = 2\) in \(g\) gibt \(S(4 \mid -3 \mid 5)\).',
    'punkt(*schnitt(v(2, 1, -1), v(1, -2, 3), v(7, -2, 3), v(3, 1, -2)))', werte=dict(vec_r='v(7, -2, 3) + s*v(3, 1, -2)', t=['2', 't'], s=['-1', 's'], S='punkt(4, -3, 5)')),
  t(r'\(h\): \(\vec{r} = \v{0; 2; 4} + s\v{1; 1; 2}\)', 'windschief', r'Die Richtungsvektoren sind nicht kollinear. Die ersten beiden Zeilen gleichsetzen:\[ 2 + t = s \]\[ 1 - 2t = 2 + s \]Die erste Zeile in die zweite einsetzen:\[ 1 - 2t = 4 + t \]\[ t = -1, \quad s = 1 \]Kontrolle in der dritten Zeile: \(g\) gibt \(-1 - 3 = -4\), \(h\) gibt \(4 + 2 = 6\). Das ist ein Widerspruch, es gibt keinen Schnittpunkt.',
    'lage(v(2, 1, -1), v(1, -2, 3), v(0, 2, 4), v(1, 1, 2))', werte=dict(vec_r='v(0, 2, 4) + s*v(1, 1, 2)', t='-1', s=['1', 's'])),
 ]),

 dict(id='k31', kompetenz='4.3-6', stufe='kern', titel='Zwei Geraden, ein Punkt', rechner=False, lernen='p15', lang=True, terme=False,
  auftrag='In a) fehlt eine Zahl, in b) steckt ein Fehler.', teile=[
  t(r'Die Geraden \(g\): \(\vec{r} = \v{4; -1; 2} + t\v{1; 3; -2}\) und \(h\): \(\vec{r} = \v{-3; 0; 2} + s\v{3; k; 1}\) schneiden sich im Punkt \(S\). Bestimme \(k\) und \(S\).', r'\(k = -2\), \(S(3 \mid -4 \mid 4)\)',
    r'\(k\) steht nur in der zweiten Zeile. Die erste und die dritte legen \(t\) und \(s\) fest:\[ 4 + t = -3 + 3s \]\[ 2 - 2t = 2 + s \]Aus der dritten Zeile folgt \(s = -2t\). In die erste:\[ 4 + t = -3 - 6t \]\[ t = -1, \quad s = 2 \]Zweite Zeile:\[ -1 + 3 \cdot (-1) = 0 + 2k \]\[ k = -2 \]\(t = -1\) in \(g\) gibt \(S(3 \mid -4 \mid 4)\).',
    '[(k, punkt(*schnitt(v(4, -1, 2), v(1, 3, -2), v(-3, 0, 2), v(3, k, 1)))) for k in range(-30, 31) if windschief(v(4, -1, 2), v(1, 3, -2), v(-3, 0, 2), v(3, k, 1)) < 1e-9][0]', werte=dict(k='-2', t=['-1', 't'], s=['2', 's'], S='punkt(3, -4, 4)', vec_r=['v(4, -1, 2) + t*v(1, 3, -2)', 'v(-3, 0, 2) + s*v(3, -2, 1)'])),
  t(r'Luca sucht den Schnittpunkt von \(g\): \(\vec{r} = \v{1; 4; 0} + t\v{2; -1; 1}\) und \(h\): \(\vec{r} = \v{5; 5; -3} + t\v{1; -2; 3}\). Er setzt gleich. Aus der ersten Zeile \(1 + 2t = 5 + t\) erhält er \(t = 4\), aus der zweiten \(4 - t = 5 - 2t\) erhält er \(t = 1\). '
    r'«Das ist ein Widerspruch, also schneiden sich die Geraden nicht.» Was macht Luca falsch, und wie liegen die Geraden wirklich?', r'Er verwendet für beide Geraden denselben Parameter. Die Geraden schneiden sich in \(S(7 \mid 1 \mid 3)\).',
    r'Der Punkt \(S\) liegt auf beiden Geraden, aber nicht unbedingt zum gleichen Parameterwert. Mit demselben \(t\) fragt Luca nur, ob zwei Körper zur gleichen Zeit am selben Ort sind. Für \(h\) braucht es einen eigenen Parameter \(s\):\[ 1 + 2t = 5 + s \]\[ 4 - t = 5 - 2s \]\[ t = -3 + 3s \]'
    r'Aus der ersten Zeile folgt \(s = 2t - 4\). In die zweite:\[ 4 - t = 13 - 4t \]\[ t = 3, \quad s = 2 \]Kontrolle in der dritten Zeile: \(-3 + 3 \cdot 2 = 3\). \(t = 3\) in \(g\) gibt \(S(7 \mid 1 \mid 3)\).',
    'punkt(*schnitt(v(1, 4, 0), v(2, -1, 1), v(5, 5, -3), v(1, -2, 3)))', werte=dict(t=['3', '4', '1', 't'], s=['2', 's'], S='punkt(7, 1, 3)', vec_r=['v(1, 4, 0) + t*v(2, -1, 1)', 'v(5, 5, -3) + t*v(1, -2, 3)'])),
 ]),

 # ══ 4.3-6 Vertiefung ════════════════════════════════════════════════════════════════════
 dict(id='v6', kompetenz='4.3-6', stufe='vertiefung', titel='Gerade mit zwei Bedingungen', rechner=False, lernen='p14', lang=True, terme=False,
  auftrag=r'Gegeben sind die Gerade \(g\): \(\vec{r} = \v{-1; 3; 2} + t\v{1; -1; 2}\) und der Punkt \(Q(5 \mid 1 \mid 4)\). Gesucht ist eine Gerade \(h\) durch \(Q\), die \(g\) schneidet. Gib eine Parametergleichung an.' + VIELE, teile=[
  t(r'\(h\) steht senkrecht auf \(g\).', r'\(\vec{r} = \v{5; 1; 4} + s\v{2; 0; -1}\)', r'Der Schnittpunkt \(F\) liegt auf \(g\): \(F(-1 + t \mid 3 - t \mid 2 + 2t)\).\[ \vec{QF} = \v{t - 6; 2 - t; 2t - 2} \]\(\vec{QF}\) steht senkrecht auf dem Richtungsvektor von \(g\):\[ (t - 6) - (2 - t) + 2(2t - 2) = 0 \]\[ 6t - 12 = 0 \]\[ t = 2 \]Also ist \(F(1 \mid 1 \mid 6)\) und \(\vec{QF} = \v{-4; 0; 2}\). Als Richtungsvektor dient \(\v{2; 0; -1}\).',
    'v(5, 1, 4) - s/2*(v(*fuss(v(5, 1, 4), v(-1, 3, 2), v(1, -1, 2))) - v(5, 1, 4))', werte=dict(vec_r='v(5, 1, 4) + s*v(2, 0, -1)', t='2', F='punkt(1, 1, 6)', vec_QF='v(-4, 0, 2)')),
  t(r'\(h\) ist parallel zur \(xy\)-Ebene.', r'\(\vec{r} = \v{5; 1; 4} + s\v{5; -1; 0}\)', r'Parallel zur \(xy\)-Ebene heisst: Alle Punkte von \(h\) haben dieselbe Höhe wie \(Q\), nämlich \(z = 4\). Der Punkt von \(g\) in dieser Höhe:\[ 2 + 2t = 4 \]\[ t = 1 \]Das ist \(S(0 \mid 2 \mid 4)\). Der Richtungsvektor führt von \(S\) nach \(Q\):\[ \vec{SQ} = \v{5 - 0; 1 - 2; 4 - 4} = \v{5; -1; 0} \]',
    'v(5, 1, 4) + s*(v(5, 1, 4) - (v(-1, 3, 2) + v(1, -1, 2)))', werte=dict(vec_r='v(5, 1, 4) + s*v(5, -1, 0)', t='1', z='4', **pkt(S=(0, 2, 4), Q=(5, 1, 4)))),
 ]),

 # ══ 4.3-7 Längen, Winkel, Abstände: Kern ═══════════════════════════════════════════════
 dict(id='k32', kompetenz='4.3-7', stufe='kern', titel='Dreieck im Raum', rechner=True, lernen='p10', terme=False, lang=True, werte={**pkt(A=(1, -2, 4), B=(7, -4, 7), C=(2, 2, -4)), 'alpha': 'acos(-26/63)', 'h': '9*sqrt(1 - (26/63)**2)', 'S': '0.5*7*9*sqrt(1 - (26/63)**2)'},
  auftrag=r'Ein Dreieck hat die Ecken \(A(1 \mid -2 \mid 4)\), \(B(7 \mid -4 \mid 7)\) und \(C(2 \mid 2 \mid -4)\). Runde auf zwei Dezimalen.', teile=[
  t(r'Welcher Winkel des Dreiecks ist der grösste, und wie gross ist er?', r'der Winkel bei \(A\), \(\alpha \approx 114.37^\circ\)', r'Der grösste Winkel liegt der längsten Seite gegenüber.\[ \vec{AB} = \v{6; -2; 3}, \quad |\vec{AB}| = 7 \]\[ \vec{AC} = \v{1; 4; -8}, \quad |\vec{AC}| = 9 \]\[ |\vec{BC}| = \sqrt{25 + 36 + 121} \approx 13.49 \]\(BC\) ist am längsten, gesucht ist also der Winkel bei \(A\):\[ \vec{AB} \cdot \vec{AC} = 6 - 8 - 24 = -26 \]\[ \cos\alpha = \frac{-26}{7 \cdot 9} \][[cos⁻¹(-26÷63)|114.374458]]',
    '(None, max(winkel(v(6, -2, 3), v(1, 4, -8)), winkel(v(-6, 2, -3), v(-5, 6, -11)), winkel(v(-1, -4, 8), v(5, -6, 11))))'),
  t(r'Wie lang ist die Höhe \(h\) von \(C\) auf die Gerade \(AB\), und wie gross ist der Flächeninhalt \(S\)?', r'\(h \approx 8.20\), \(S \approx 28.69\)', r'Die Höhe ist die Gegenkathete zu \(\alpha\), die Seite \(AC\) die Hypotenuse. Beim stumpfen Winkel liegt der Fusspunkt auf der Verlängerung von \(AB\), der Sinus ist derselbe:\[ h = |\vec{AC}| \cdot \sin\alpha \][[9×sin(114.374458)|8.197809561]]<br>Damit die Fläche:\[ S = \frac{1}{2} \cdot |\vec{AB}| \cdot h \]\[ S \approx \frac{1}{2} \cdot 7 \cdot 8.198 \approx 28.69 \]',
    '(abstand(v(2, 2, -4), v(1, -2, 4), v(6, -2, 3)), 0.5*7*abstand(v(2, 2, -4), v(1, -2, 4), v(6, -2, 3)))'),
 ]),

 dict(id='k33', kompetenz='4.3-7', stufe='kern', titel='Figuren ergänzen', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag='Bestimme den gesuchten Punkt, in c) die Art des Vierecks.', teile=[
  t(r'Das Viereck \(ABCD\) mit \(A(3 \mid -1 \mid 2)\), \(B(6 \mid 0 \mid -4)\) und \(C(1 \mid 5 \mid -1)\) ist ein Parallelogramm. Gesucht ist \(D\).', r'\(D(-2 \mid 4 \mid 5)\)', r'Im Parallelogramm ist \(\vec{AD} = \vec{BC}\):\[ \vec{BC} = \v{1 - 6; 5 - 0; -1 + 4} = \v{-5; 5; 3} \]\[ \vec{r}_D = \vec{r}_A + \vec{BC} \]\[ \vec{r}_D = \v{3; -1; 2} + \v{-5; 5; 3} = \v{-2; 4; 5} \]', 'punkt(3 + 1 - 6, -1 + 5 - 0, 2 - 1 + 4)', werte=pkt(A=(3, -1, 2), B=(6, 0, -4), C=(1, 5, -1), D=(-2, 4, 5))),
  t(r'Im Dreieck \(ABC\) ist \(A(4 \mid 1 \mid -3)\) eine Ecke und \(M(1 \mid 4 \mid 3)\) die Mitte der Seite \(BC\). Gesucht ist der Schwerpunkt \(S\).', r'\(S(2 \mid 3 \mid 1)\)', r'\(AM\) ist eine Schwerlinie. Der Schwerpunkt teilt sie im Verhältnis \(2:1\), von der Ecke aus gemessen:\[ \vec{r}_S = \vec{r}_A + \frac{2}{3}\vec{AM} \]\[ \vec{r}_S = \v{4; 1; -3} + \frac{2}{3}\v{-3; 3; 6} \]\[ \vec{r}_S = \v{2; 3; 1} \]', 'punkt((4 + 2*1)/3, (1 + 2*4)/3, (-3 + 2*3)/3)', werte=pkt(S=(2, 3, 1), A=(4, 1, -3), M=(1, 4, 3))),
  t(r'\(P(2 \mid 1 \mid 0)\), \(Q(4 \mid 4 \mid 6)\), \(R(10 \mid 6 \mid 3)\) und \(S(8 \mid 3 \mid -3)\) sind in dieser Reihenfolge die Ecken eines Vierecks. Welches besondere Viereck ist es? Begründe.', 'Quadrat', r'\[ \vec{PQ} = \v{2; 3; 6}, \quad \vec{SR} = \v{2; 3; 6} \]Zwei Gegenseiten sind gleich lang und parallel, es ist ein Parallelogramm.\[ \vec{PS} = \v{6; 2; -3} \]\[ \vec{PQ} \cdot \vec{PS} = 12 + 6 - 18 = 0 \]Der Winkel bei \(P\) ist ein rechter. Beide Seiten haben die Länge \(7\).', 'viereck(v(2, 1, 0), v(4, 4, 6), v(10, 6, 3), v(8, 3, -3))', werte=pkt(P=(2, 1, 0), Q=(4, 4, 6), R=(10, 6, 3), S=(8, 3, -3))),
  t(r'Im Viereck \(ABCD\) mit \(A(1 \mid 0 \mid -3)\), \(B(1 \mid 3 \mid 0)\), \(C(4 \mid 3 \mid 3)\) und \(D(7 \mid 0 \mid 3)\) schneiden sich die Diagonalen in \(S\). Bestimme \(S\). Wievielmal so lang wie \(SC\) ist \(AS\)?', r'\(S(3 \mid 2 \mid 1)\), \(|\vec{AS}| = 2 \cdot |\vec{SC}|\)', r'Beide Diagonalen als Geraden schreiben, \(\vec{r}_A + t \cdot \vec{AC}\) und \(\vec{r}_B + s \cdot \vec{BD}\):\[ \vec{AC} = \v{3; 3; 6}, \quad \vec{BD} = \v{6; -3; 3} \]Zeile für Zeile gleichsetzen:\[ 1 + 3t = 1 + 6s \]\[ 3t = 3 - 3s \]\[ -3 + 6t = 3s \]Aus der ersten folgt \(t = 2s\). Einsetzen in die zweite gibt \(9s = 3\), also\[ s = \frac{1}{3}, \quad t = \frac{2}{3} \]Die dritte Zeile stimmt: Beide Seiten geben \(1\). \(S\) liegt nach zwei Dritteln von \(AC\), übrig bleibt ein Drittel.',
    '(punkt(*schnitt(v(1, 0, -3), v(3, 3, 6), v(1, 3, 0), v(6, -3, 3))), 2*norm(v(4, 3, 3) - v(*schnitt(v(1, 0, -3), v(3, 3, 6), v(1, 3, 0), v(6, -3, 3)))))', werte={**pkt(A=(1, 0, -3), B=(1, 3, 0), C=(4, 3, 3), D=(7, 0, 3), S=(3, 2, 1)), 't': '2/3', 's': '1/3'}),
 ]),

 dict(id='k34', kompetenz='4.3-7', stufe='kern', titel='Ein Punkt gesucht', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Bestimme den gesuchten Punkt, in d) den Radius und die Lage des Ursprungs.', teile=[
  t(r'\(P\) liegt auf der \(y\)-Achse. Das Dreieck \(ABP\) mit \(A(2 \mid 1 \mid -3)\) und \(B(4 \mid 5 \mid -1)\) hat bei \(A\) einen rechten Winkel.', r'\(P(0 \mid \frac{1}{2} \mid 0)\)', r'Auf der \(y\)-Achse ist \(P(0 \mid y \mid 0)\). Vom rechten Winkel gehen diese beiden Seiten aus:\[ \vec{AB} = \v{2; 4; 2}, \quad \vec{AP} = \v{-2; y - 1; 3} \]Ihr Skalarprodukt ist null:\[ -4 + 4(y - 1) + 6 = 0 \]\[ 4y = 2 \]\[ y = \frac{1}{2} \]',
    'punkt(0, *nullstellen(lambda y: skalar(v(2, 4, 2), v(-2, y - 1, 3)), -30, 30), 0)', werte=pkt(A=(2, 1, -3), B=(4, 5, -1), P=(0, 0.5, 0)) | dict(y='1/2')),
  t(r'\(P\) liegt auf der \(z\)-Achse. Der Schwerpunkt des Dreiecks \(ABP\) mit \(A(4 \mid -1 \mid 5)\) und \(B(2 \mid 7 \mid 2)\) liegt in der \(xy\)-Ebene.', r'\(P(0 \mid 0 \mid -7)\)', r'Der Schwerpunkt ist der Mittelwert der drei Ecken. In der \(xy\)-Ebene ist seine \(z\)-Koordinate null, mit \(P(0 \mid 0 \mid z)\) also\[ \frac{5 + 2 + z}{3} = 0 \]\[ z = -7 \]', 'punkt(0, 0, -5 - 2)', werte=dict(z='-7', P='punkt(0, 0, -7)', A='punkt(4, -1, 5)', B='punkt(2, 7, 2)')),
  t(r'Der Ortsvektor von \(P\) hat die Länge \(6\sqrt{3}\) und bildet mit allen drei Achsen denselben spitzen Winkel.', r'\(P(6 \mid 6 \mid 6)\)', r'Der Cosinus des Winkels zu einer Achse ist Komponente durch Länge. Gleiche Winkel heisst darum gleiche Komponenten, und bei spitzen Winkeln sind sie positiv. Mit \(P(a \mid a \mid a)\):\[ \sqrt{3a^2} = 6\sqrt{3} \]\[ 3a^2 = 108 \]\[ a^2 = 36 \]\[ a = 6 \]', 'punkt(*[6*sqrt(3)/norm(v(1, 1, 1))]*3)', werte=dict(a='6', P='punkt(6, 6, 6)')),
  t(r'Der Mittelpunkt \(M\) einer Kugel liegt auf der \(x\)-Achse. Die Kugel geht durch \(A(1 \mid 4 \mid 4)\) und \(B(2 \mid -6 \mid 3)\). Wie gross ist der Radius \(r\)? Liegt der Ursprung innerhalb der Kugel?', r'\(r = 9\), der Ursprung liegt innerhalb.', r'\(M(x \mid 0 \mid 0)\) ist von \(A\) und \(B\) gleich weit entfernt. Die Quadrate der Abstände:\[ (x - 1)^2 + 16 + 16 = (x - 2)^2 + 36 + 9 \]\[ -2x + 33 = -4x + 49 \]\[ x = 8 \]Der Radius ist der Abstand von \(M(8 \mid 0 \mid 0)\) zu \(A\):\[ r = \sqrt{49 + 16 + 16} = 9 \]Der Ursprung ist von \(M\) nur \(8\) entfernt.',
    "(norm(v(nullstellen(lambda x: norm(v(x - 1, 4, 4)) - norm(v(x - 2, 6, 3)), -30, 30)[0], 0, 0) - v(1, 4, 4)),)", werte=dict(x='8', r='9', M='punkt(8, 0, 0)', A='punkt(1, 4, 4)', B='punkt(2, -6, 3)')),
 ]),

 dict(id='k35', kompetenz='4.3-7', stufe='kern', titel='Schnittwinkel', rechner=True, lernen='p15', lang=True, terme=False,
  auftrag='Runde auf eine Dezimale.', teile=[
  t(r'Die Geraden mit den Richtungsvektoren \(\vec{u} = \v{2; -1; 3}\) und \(\vec{w} = \v{-4; 1; 1}\) schneiden sich. Wie gross ist der Schnittwinkel \(\varphi\)?', r'\(\varphi \approx 67.8^\circ\)', r'Der Schnittwinkel ist der spitze Winkel, darum steht im Zähler der Betrag:\[ \cos\varphi = \frac{|\vec{u} \cdot \vec{w}|}{|\vec{u}| \cdot |\vec{w}|} \]\[ \vec{u} \cdot \vec{w} = -8 - 1 + 3 = -6 \]\[ \cos\varphi = \frac{6}{\sqrt{14} \cdot \sqrt{18}} \][[cos⁻¹(6÷√(252))|67.7923457]]', '180 - winkel(v(2, -1, 3), v(-4, 1, 1))', werte=dict(varphi='acos(6/sqrt(252))', vec_u='v(2, -1, 3)', vec_w='v(-4, 1, 1)')),
 ]),

 dict(id='k36', kompetenz='4.3-7', stufe='kern', titel='Abstand von einer Geraden', rechner=False, lernen='p16', lang=True, terme=False,
  auftrag=r'In a) und b) geht es um den Punkt \(P(7 \mid -1 \mid 3)\) und die Gerade \(g\): \(\vec{r} = \v{1; -4; 3} + t\v{2; 2; -1}\).', teile=[
  t(r'Welcher Punkt \(F\) der Geraden liegt am nächsten bei \(P\), und wie gross ist der Abstand?', r'\(F(5 \mid 0 \mid 1)\), \(|\vec{PF}| = 3\)', r'Die kürzeste Verbindung steht senkrecht auf \(g\).' + lotbild() + r'Der laufende Punkt auf \(g\) ist \(F(1 + 2t \mid -4 + 2t \mid 3 - t)\).\[ \vec{PF} = \v{2t - 6; 2t - 3; -t} \]Das Skalarprodukt mit dem Richtungsvektor ist null:\[ 2(2t - 6) + 2(2t - 3) + t = 0 \]\[ 9t - 18 = 0 \]\[ t = 2 \]Das gibt \(F(5 \mid 0 \mid 1)\).\[ \vec{PF} = \v{-2; 1; -2}, \quad |\vec{PF}| = 3 \]',
    '(punkt(*fuss(v(7, -1, 3), v(1, -4, 3), v(2, 2, -1))), abstand(v(7, -1, 3), v(1, -4, 3), v(2, 2, -1)))', werte={**pkt(P=(7, -1, 3), F=(5, 0, 1)), 't': '2'}),
  t(r'\(P\) wird an \(g\) gespiegelt. Bestimme den Bildpunkt \(Q\).', r'\(Q(3 \mid 1 \mid -1)\)', r'\(F\) aus a) ist die Mitte zwischen \(P\) und \(Q\).' + lotbild(True) + r'Von \(F\) aus geht es nochmals gleich weit:\[ \vec{r}_Q = \vec{r}_F + \vec{PF} \]\[ \vec{r}_Q = \v{5; 0; 1} + \v{-2; 1; -2} = \v{3; 1; -1} \]', 'punkt(*(2*v(*fuss(v(7, -1, 3), v(1, -4, 3), v(2, 2, -1))) - v(7, -1, 3)))', werte=pkt(P=(7, -1, 3), F=(5, 0, 1), Q=(3, 1, -1))),
  t(r'In der Ebene ist die Gerade \(k\) mit \(y = \frac{5}{12}x + 3\) parallel zu \(h\): \(\vec{r} = \v{3; 1} + s\v{-24; -10}\). Schreib \(k\) in Parameterform und berechne den Abstand der beiden Geraden.', r'\(\vec{r} = \v{0; 3} + t\v{12; 5}\), Abstand \(3\)', r'Der Achsenabschnitt gibt den Punkt \((0 \mid 3)\). Die Steigung \(\frac{5}{12}\) heisst: \(12\) nach rechts, \(5\) nach oben. Das ist der Richtungsvektor \(\v{12; 5}\). Senkrecht dazu steht \(\v{5; -12}\) mit dem Betrag \(13\). Der Vektor vom Stützpunkt von \(k\) zum Stützpunkt von \(h\) ist\[ \v{3 - 0; 1 - 3} = \v{3; -2} \]Sein Anteil in der senkrechten Richtung ist der Abstand:\[ \frac{3 \cdot 5 + (-2) \cdot (-12)}{13} = \frac{39}{13} = 3 \]',
    '(v(0, 3) + t*v(12, 5), abstand(v(3, 1), v(0, 3), v(12, 5)))', werte=dict(x='1.7', y='5/12*1.7 + 3', vec_r=['v(0, 3) + t*v(12, 5)', 'v(3, 1) + s*v(-24, -10)'])),
 ]),

 dict(id='k37', kompetenz='4.3-7', stufe='kern', titel='Ein Punkt wandert auf der Geraden', rechner=False, lernen='p12', lang=True, terme=False,
  auftrag=r'Der Punkt \(C\) liegt auf der Geraden \(g\): \(\vec{r} = \v{0; -2; 1} + t\v{1; 2; 2}\). Bestimme alle Möglichkeiten für \(C\).', teile=[
  t(r'\(C\) ist vom Punkt \(A(0 \mid -2 \mid 1)\) genau \(12\) entfernt.', r'\(C_1(4 \mid 6 \mid 9)\) oder \(C_2(-4 \mid -10 \mid -7)\)', r'\(A\) ist der Stützpunkt von \(g\). Der Richtungsvektor hat den Betrag \(\sqrt{1 + 4 + 4} = 3\). Für die Strecke \(12\) braucht es ihn viermal, in die eine oder die andere Richtung:\[ t = 4 \quad \text{oder} \quad t = -4 \]Einsetzen gibt die beiden Punkte.', '(punkt(*(v(0, -2, 1) + 12*v(1, 2, 2)/norm(v(1, 2, 2)))), punkt(*(v(0, -2, 1) - 12*v(1, 2, 2)/norm(v(1, 2, 2)))))', werte=dict(t=['4', '-4'], A='punkt(0, -2, 1)', C=['punkt(4, 6, 9)', 'punkt(-4, -10, -7)'])),
  t(r'Das Dreieck \(ABC\) mit \(A(4 \mid 0 \mid 2)\) und \(B(1 \mid 4 \mid 3)\) hat bei \(C\) einen rechten Winkel.', r'\(C_1(1 \mid 0 \mid 3)\) oder \(C_2(2 \mid 2 \mid 5)\)', r'Mit \(C(t \mid -2 + 2t \mid 1 + 2t)\):\[ \vec{CA} = \v{4 - t; 2 - 2t; 1 - 2t} \]\[ \vec{CB} = \v{1 - t; 6 - 2t; 2 - 2t} \]Das Skalarprodukt ist null. Seine drei Summanden sind\[ (4 - t)(1 - t) = 4 - 5t + t^2 \]\[ (2 - 2t)(6 - 2t) = 12 - 16t + 4t^2 \]\[ (1 - 2t)(2 - 2t) = 2 - 6t + 4t^2 \]Zusammengezählt:\[ 9t^2 - 27t + 18 = 0 \]\[ t^2 - 3t + 2 = 0 \]\[ t = 1 \quad \text{oder} \quad t = 2 \]',
    'tuple(punkt(t, -2 + 2*t, 1 + 2*t) for t in nullstellen(lambda t: skalar(v(4 - t, 2 - 2*t, 1 - 2*t), v(1 - t, 6 - 2*t, 2 - 2*t)), -20, 20))', werte=dict(t=['1', '2'], A='punkt(4, 0, 2)', B='punkt(1, 4, 3)', C=['punkt(1, 0, 3)', 'punkt(2, 2, 5)'], vec_CA=['v(3, 0, -1)', 'v(2, -2, -3)'], vec_CB=['v(0, 4, 0)', 'v(-1, 2, -2)'])),
 ]),

 dict(id='k38', kompetenz='4.3-7', stufe='kern', titel='Fehlende Koordinate', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Bestimme alle passenden Werte von \(x\).', teile=[
  t(r'Der Winkel zwischen \(\v{2; x; -1}\) und \(\v{x; 3; 5}\) ist stumpf.', r'\(x \lt 1\)', r'Stumpf heisst: Das Skalarprodukt ist negativ.\[ 2x + 3x - 5 \lt 0 \]\[ 5x \lt 5 \]\[ x \lt 1 \]Bei einem gestreckten Winkel wäre das Skalarprodukt auch negativ. Dafür müssten die Vektoren kollinear sein. Wegen der dritten Zeile wäre der Faktor \(-5\), und \(x\) wäre \(2 \cdot (-5) = -10\). Die zweite Zeile passt dann nicht, denn \(-5 \cdot (-10) = 50 \neq 3\).', "bereich('x < 1')"),
  t(r'Die Punkte \(A(1 \mid x \mid 2)\), \(B(3 \mid 5 \mid -1)\) und \(C(7 \mid 9 \mid -7)\) liegen auf einer Geraden.', r'\(x = 3\)', r'\(\vec{AB}\) und \(\vec{BC}\) müssen kollinear sein:\[ \vec{AB} = \v{2; 5 - x; -3}, \quad \vec{BC} = \v{4; 4; -6} \]Die erste und die dritte Zeile zeigen \(\vec{BC} = 2 \cdot \vec{AB}\). Die zweite Zeile:\[ 4 = 2(5 - x) \]\[ x = 3 \]', 'nullstellen(lambda x: 4 - 2*(5 - x), -30, 30)[0]', werte={**pkt(A=(1, 3, 2), B=(3, 5, -1), C=(7, 9, -7)), 'x': '3'}),
  t(r'Zwei Geraden mit den Richtungsvektoren \(\vec{u} = \v{1; 2; -2}\) und \(\vec{w} = \v{1; x; 0}\) schneiden sich unter dem Winkel \(45^\circ\).', r'\(x = 7\) oder \(x = 1\)', r'\[ \frac{|\vec{u} \cdot \vec{w}|}{|\vec{u}| \cdot |\vec{w}|} = \cos 45^\circ \]\[ \frac{|1 + 2x|}{3 \cdot \sqrt{1 + x^2}} = \frac{\sqrt{2}}{2} \]Quadrieren, dann mit dem Nenner multiplizieren:\[ \frac{(1 + 2x)^2}{9(1 + x^2)} = \frac{1}{2} \]\[ 2(1 + 4x + 4x^2) = 9 + 9x^2 \]\[ x^2 - 8x + 7 = 0 \]\[ (x - 7)(x - 1) = 0 \]\[ x = 7 \quad \text{oder} \quad x = 1 \]Beide Werte gelten: Beim Schnittwinkel steht im Zähler der Betrag, durch das Quadrieren kommt darum nichts Falsches dazu.',
    'tuple(reversed(nullstellen(lambda x: abs(cosd(winkel(v(1, 2, -2), v(1, x, 0)))) - cosd(45), -40, 40)))', werte=dict(x=['7', '1'], vec_u='v(1, 2, -2)', vec_w=['v(1, 7, 0)', 'v(1, 1, 0)'])),
 ]),

 dict(id='k39', kompetenz='4.3-7', stufe='kern', titel='Zwei Körper in Bewegung', rechner=False, lernen='p17', lang=True, terme=False,
  auftrag=r'Zwei Körper starten gleichzeitig und bewegen sich geradlinig. Zur Zeit \(t\) in Sekunden ist der erste am Ort \(\vec{r}(t) = \v{10; -4; 2} + t\v{2; 6; 3}\), der zweite am Ort \(\vec{s}(t) = \v{36; 8; 8} + t\v{-3; 2; 1}\). Längen in Metern, die \(z\)-Achse zeigt nach oben.', teile=[
  t('Wo ist der erste Körper nach fünf Sekunden, und wie schnell ist er?', r'in \(A(20 \mid 26 \mid 17)\), Tempo \(7\) m/s', r'\(t = 5\) einsetzen:\[ \v{10; -4; 2} + 5\v{2; 6; 3} = \v{20; 26; 17} \]Der Vektor bei \(t\) ist der Weg pro Sekunde. Sein Betrag ist das Tempo in m/s:\[ \sqrt{4 + 36 + 9} = 7 \]', '(punkt(10 + 5*2, -4 + 5*6, 2 + 5*3), norm(v(2, 6, 3)))', werte=dict(t='5')),
  t('Wann sind die beiden Körper gleich hoch, und wie weit sind sie dann voneinander entfernt?', r'nach \(3\) s, Abstand \(11\) m', r'Die Höhe steht in der dritten Zeile:\[ 2 + 3t = 8 + t \]\[ t = 3 \]Die Orte zu dieser Zeit sind\[ \v{10; -4; 2} + 3\v{2; 6; 3} = \v{16; 14; 11} \]\[ \v{36; 8; 8} + 3\v{-3; 2; 1} = \v{27; 14; 11} \]Sie unterscheiden sich nur in \(x\)-Richtung, um \(27 - 16 = 11\).', '((8 - 2)/(3 - 1), norm(v(36, 8, 8) + 3*v(-3, 2, 1) - v(10, -4, 2) - 3*v(2, 6, 3)))', werte=dict(t='3')),
  t(r'Die beiden Bahnen schneiden sich im Punkt \(S(18 \mid 20 \mid 14)\). Um wie viele Sekunden müsste der zweite Körper früher starten, damit die beiden dort zusammenstossen?', r'\(2\) s früher', r'Wann ist jeder Körper in \(S\)? Die \(x\)-Koordinate genügt, die beiden anderen Zeilen geben dieselbe Zeit. Erster Körper:\[ 10 + 2t = 18 \]\[ t = 4 \]Zweiter Körper:\[ 36 - 3t = 18 \]\[ t = 6 \]Der zweite kommt \(2\) s zu spät. Ein gemeinsamer Punkt der Bahnen heisst also noch nicht, dass es einen Zusammenstoss gibt.', 'faktoren(v(18, 20, 14) - v(36, 8, 8), v(-3, 2, 1))[0] - faktoren(v(18, 20, 14) - v(10, -4, 2), v(2, 6, 3))[0]', werte=dict(t=['4', '6'], S='punkt(18, 20, 14)')),
 ]),

 # ══ 4.3-7 Vertiefung und Zusatz ═════════════════════════════════════════════════════════
 dict(id='v7', kompetenz='4.3-7', stufe='vertiefung', titel='Winkel in der Pyramide', rechner=True, lernen='p10', bild=pyramide(), lang=True, terme=False,
  werte={**pkt(A=(6, 0, 0), B=(6, 6, 0), C=(0, 6, 0), S=(3, 3, 5), M=(1.5, 4.5, 2.5)), 'varphi': 'acos(12.5/sqrt(43*46.75))'},
  auftrag=r'Die Grundfläche ist ein Quadrat mit \(A(6 \mid 0 \mid 0)\) und \(C(0 \mid 6 \mid 0)\). Die Spitze ist \(S(3 \mid 3 \mid 5)\), \(M\) ist die Mitte der Kante \(SC\). Runde auf eine Dezimale.', teile=[
  t(r'Welchen Winkel \(\varphi\) schliessen die Richtungen der Strecken \(AM\) und \(BS\) ein? Gib den spitzen Winkel an.', r'\(\varphi \approx 73.8^\circ\)', r'\(M\) ist der Mittelwert von \(S\) und \(C\): \(M(1.5 \mid 4.5 \mid 2.5)\). Mit \(B(6 \mid 6 \mid 0)\):\[ \vec{AM} = \v{-4.5; 4.5; 2.5}, \quad \vec{BS} = \v{-3; -3; 5} \]\[ \vec{AM} \cdot \vec{BS} = 13.5 - 13.5 + 12.5 = 12.5 \]\[ \cos\varphi = \frac{12.5}{\sqrt{46.75} \cdot \sqrt{43}} \][[cos⁻¹(12.5÷√(46.75×43))|73.81170041]]<br>Die beiden Strecken schneiden sich nicht. Der Winkel zwischen ihren Richtungen ist trotzdem festgelegt.',
    'winkel(v(-4.5, 4.5, 2.5), v(-3, -3, 5))'),
 ]),

 dict(id='v8', kompetenz='4.3-7', stufe='vertiefung', titel='Rhombus ergänzen', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Vom Rhombus \(ABCD\) kennt man \(A(1 \mid 0 \mid -2)\) und \(B(7 \mid -6 \mid 1)\). Die Seite \(AD\) ist parallel zu \(\v{2; 8; 16}\).', teile=[
  t(r'Bestimme alle Möglichkeiten für \(C\).', r'\(C_1(8 \mid -2 \mid 9)\) oder \(C_2(6 \mid -10 \mid -7)\)', r'Im Rhombus sind alle Seiten gleich lang:\[ \vec{AB} = \v{6; -6; 3}, \quad |\vec{AB}| = 9 \]Der Vektor \(\v{2; 8; 16}\) hat die Länge \(\sqrt{4 + 64 + 256} = 18\), er ist doppelt so lang wie nötig. Also\[ \vec{AD} = \pm\v{1; 4; 8} \]\(\vec{BC}\) ist gleich \(\vec{AD}\). Von \(B\) aus führt der Vektor zu \(C\):\[ \v{7; -6; 1} + \v{1; 4; 8} = \v{8; -2; 9} \]\[ \v{7; -6; 1} - \v{1; 4; 8} = \v{6; -10; -7} \]Übrigens: Die Diagonale \(AC\) halbiert im Rhombus den Winkel bei \(A\). So findet man eine Winkelhalbierende, wenn man zwei Richtungen zuerst auf gleiche Länge bringt.',
    'tuple(punkt(*(v(7, -6, 1) + z*norm(v(6, -6, 3))/norm(v(2, 8, 16))*v(2, 8, 16))) for z in (1, -1))', werte={**pkt(A=(1, 0, -2), B=(7, -6, 1)), 'vec_AD': ['v(1, 4, 8)', 'v(-1, -4, -8)']}),
 ]),

 dict(id='v9', kompetenz='4.3-7', stufe='vertiefung', titel='Zylinder um eine Gerade', rechner=False, lernen='p16', lang=True, terme=False,
  auftrag=r'Die Gerade \(g\): \(\vec{r} = \v{-1; 2; -3} + t\v{2; 1; -2}\) ist die Achse eines unbegrenzt langen Zylinders mit dem Radius \(5\).', teile=[
  t(r'In welchen Punkten \(P\) durchstösst die \(z\)-Achse den Zylinder?', r'\(P_1(0 \mid 0 \mid 3)\) und \(P_2(0 \mid 0 \mid -9)\)', r'Gesucht sind die Punkte \(P(0 \mid 0 \mid z)\), deren Abstand von \(g\) gleich \(5\) ist. Mit dem Stützpunkt \(A(-1 \mid 2 \mid -3)\):\[ \vec{AP} = \v{1; -2; z + 3} \]' + lotbild(stuetz=True) + r'Im rechtwinkligen Dreieck \(AFP\) ist \(AP\) die Hypotenuse und der Abstand \(5\) von \(P\) zu \(F\) eine Kathete. Die andere Kathete \(AF\) ist die Projektion von \(\vec{AP}\) auf \(g\): Skalarprodukt mit dem Richtungsvektor, geteilt durch dessen Betrag \(3\). Bis auf das Vorzeichen ist das\[ \frac{2 - 2 - 2(z + 3)}{3} = -\frac{2}{3}(z + 3) \]Satz des Pythagoras:\[ 1 + 4 + (z + 3)^2 = 25 + \frac{4}{9}(z + 3)^2 \]\[ \frac{5}{9}(z + 3)^2 = 20 \]\[ (z + 3)^2 = 36 \]\[ z = 3 \quad \text{oder} \quad z = -9 \]',
    'tuple(punkt(0, 0, z) for z in reversed(nullstellen(lambda z: abstand(v(0, 0, z), v(-1, 2, -3), v(2, 1, -2)) - 5, -40, 40)))', werte=dict(z=['3', '-9'], A='punkt(-1, 2, -3)', P=['punkt(0, 0, 3)', 'punkt(0, 0, -9)'], vec_AP=['v(1, -2, 6)', 'v(1, -2, -6)'])),
 ]),

 dict(id='z3', kompetenz='4.3-7', stufe='zusatz', titel='Kürzeste Verbindung', rechner=False, lernen='p16', lang=True, terme=False,
  auftrag=r'Die Geraden \(g\): \(\vec{r} = \v{1; 1; 2} + t\v{1; 0; 1}\) und \(h\): \(\vec{r} = \v{4; 4; 2} + s\v{0; 1; 1}\) sind windschief.', teile=[
  t(r'Bestimme den Punkt \(P\) auf \(g\) und den Punkt \(Q\) auf \(h\), die einander am nächsten sind, und den Abstand der beiden Geraden.', r'\(P(2 \mid 1 \mid 3)\), \(Q(4 \mid 3 \mid 1)\), \(|\vec{PQ}| = 2\sqrt{3}\)', r'Beide Punkte laufen: \(P(1 + t \mid 1 \mid 2 + t)\) und \(Q(4 \mid 4 + s \mid 2 + s)\).\[ \vec{PQ} = \v{3 - t; 3 + s; s - t} \]Die kürzeste Verbindung steht auf beiden Geraden senkrecht:\[ (3 - t) + (s - t) = 0 \]\[ (3 + s) + (s - t) = 0 \]Aus der ersten Gleichung folgt \(s = 2t - 3\). In die zweite:\[ 3 + 2(2t - 3) - t = 0 \]\[ t = 1, \quad s = -1 \]\[ \vec{PQ} = \v{2; 2; -2} \]\[ |\vec{PQ}| = \sqrt{12} = 2\sqrt{3} \]',
    '(punkt(1 + 1, 1, 2 + 1), punkt(4, 4 - 1, 2 - 1), windschief(v(1, 1, 2), v(1, 0, 1), v(4, 4, 2), v(0, 1, 1)))', werte={**pkt(P=(2, 1, 3), Q=(4, 3, 1)), 't': '1', 's': '-1'}),
 ]),

 # ══ Anwendungen ════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.3-5', stufe='anwendung', niveau='einfach', titel='Müesli', rechner=False, lernen='p9', terme=False, lang=True,
  auftrag=r'Der Vektor \(\vec{m} = \v{60; 200; 120}\) enthält die Mengen von Haferflocken, Milch und Banane in einem Müesli, in Gramm. Der Vektor \(\vec{e} = \v{15.5; 2.7; 4}\) enthält in derselben Reihenfolge den Energiegehalt in kJ pro Gramm.', teile=[
  t(r'Berechne \(\vec{m} \cdot \vec{e}\). Was bedeutet das Resultat, und welche Einheit hat es?', r'\(1950\) kJ, das ist die Energie des Müeslis.', r'\[ 60 \cdot 15.5 + 200 \cdot 2.7 + 120 \cdot 4 \]\[ = 930 + 540 + 480 = 1950 \]Jeder Summand ist Gramm mal kJ pro Gramm, also Energie in kJ. Das Skalarprodukt addiert die Beiträge der drei Zutaten.', 'skalar(v(60, 200, 120), v(15.5, 2.7, 4))', werte=dict(vec_m='v(60, 200, 120)', vec_e='v(15.5, 2.7, 4)')),
 ]),

 dict(id='a2', kompetenz='4.3-5, 4.3-7', stufe='anwendung', niveau='einfach', titel='Solarmodul', rechner=True, lernen='p10', terme=False, lang=True,
  auftrag=r'Der Vektor \(\vec{n} = \v{2; -1; 2}\) steht senkrecht auf einem Solarmodul, \(\vec{s} = \v{2; -6; 9}\) zeigt vom Modul zur Sonne. Die \(z\)-Achse zeigt senkrecht nach oben. Fällt das Licht senkrecht auf das Modul, so liefert es <span class="lpf-nb">\(400\) W</span>. Sonst liefert es davon den Anteil \(\cos\varphi\), wobei \(\varphi\) der Winkel zwischen \(\vec{n}\) und \(\vec{s}\) ist. Runde auf eine Dezimale.',
  werte=dict(vec_n='v(2, -1, 2)', vec_s='v(2, -6, 9)'), teile=[
  t(r'Wie gross ist \(\varphi\), und welche Leistung liefert das Modul?', r'\(\varphi \approx 32.0^\circ\), \(\approx 339.4\) W', r'\[ \vec{n} \cdot \vec{s} = 4 + 6 + 18 = 28 \]\[ |\vec{n}| = \sqrt{4 + 1 + 4} = 3 \]\[ |\vec{s}| = \sqrt{4 + 36 + 81} = 11 \]\[ \cos\varphi = \frac{28}{3 \cdot 11} = \frac{28}{33} \][[cos⁻¹(28÷33)|31.9527464]]<br>Für die Leistung braucht es nur den Cosinus:\[ 400 \cdot \frac{28}{33} \approx 339.4 \]', '(winkel(v(2, -1, 2), v(2, -6, 9)), 400*cosd(winkel(v(2, -1, 2), v(2, -6, 9))))', werte=dict(varphi='acos(28/33)')),
  t('Welche Leistung liefert ein gleiches Modul zur selben Zeit, wenn es flach auf dem Boden liegt?', r'\(\approx 327.3\) W', r'Senkrecht auf dem flachen Modul steht \(\v{0; 0; 1}\):\[ \cos\varphi = \frac{0 + 0 + 9}{1 \cdot 11} = \frac{9}{11} \]\[ 400 \cdot \frac{9}{11} \approx 327.3 \]', '400*cosd(winkel(v(0, 0, 1), v(2, -6, 9)))', werte=dict(varphi='acos(9/11)')),
 ]),

 dict(id='a3', kompetenz='4.3-2, 4.3-1', stufe='anwendung', niveau='mittel', titel='Kräfte am Mast', rechner=True, lernen='p7', terme=False, lang=True, bild=mast(),
  werte=dict(vec_a='v(240*cosd(20), 240*sind(20))', vec_b='v(310*cosd(140), 310*sind(140))', r='norm(v(240*cosd(20) + 310*cosd(140), 240*sind(20) + 310*sind(140)))', varphi='pi - atan(281.3489934/11.94754838)'),
  auftrag=r'An einem Mast ziehen zwei waagrechte Seile. Das Bild zeigt den Mast von oben, die Winkel sind von Osten aus im Gegenuhrzeigersinn gemessen. Runde auf eine Dezimale.', teile=[
  t('Bestimme die resultierende Kraft in Polarform.', r'\(r \approx 281.6\) N, \(\varphi \approx 92.4^\circ\)', r'Beide Kräfte in Komponenten umrechnen und addieren:\[ \v{240 \cdot \cos 20^\circ; 240 \cdot \sin 20^\circ} \approx \v{225.53; 82.08} \]\[ \v{310 \cdot \cos 140^\circ; 310 \cdot \sin 140^\circ} \approx \v{-237.47; 199.26} \]Die Summe ist ungefähr \(\v{-11.95; 281.35}\).\[ r \approx \sqrt{11.95^2 + 281.35^2} \approx 281.6 \][[tan⁻¹(281.35÷(-11.95))|-87.56789308]]<br>Der Vektor zeigt nach links oben, in den zweiten Quadranten:\[ \varphi \approx -87.6^\circ + 180^\circ = 92.4^\circ \]',
    'polar(v(240*cosd(20) + 310*cosd(140), 240*sind(20) + 310*sind(140)))'),
  t('Ein drittes Seil soll den Mast im Gleichgewicht halten. Mit welcher Kraft und in welche Richtung muss es ziehen?', r'\(281.6\) N in Richtung \(272.4^\circ\)', r'Im Gleichgewicht ist die Summe aller drei Kräfte der Nullvektor. Die dritte Kraft ist der Gegenvektor der Resultierenden: gleich gross, um \(180^\circ\) gedreht.\[ 92.4^\circ + 180^\circ = 272.4^\circ \]',
    'polar(-1*v(240*cosd(20) + 310*cosd(140), 240*sind(20) + 310*sind(140)))'),
 ]),

 dict(id='a4', kompetenz='4.3-6, 4.3-7', stufe='anwendung', niveau='mittel', titel='Stollen und Bohrung', rechner=True, lernen='p16', terme=False, lang=True,
  auftrag=r'Ein gerader Stollen führt von \(A(5 \mid 2 \mid -2)\) nach \(B(41 \mid 14 \mid -11)\). Eine Bohrung endet im Punkt \(P(31 \mid 7 \mid -4)\). Die Koordinaten sind in Metern, die \(z\)-Achse zeigt senkrecht nach oben.', teile=[
  t('Wie lang ist der Stollen, und um welchen Winkel ist er gegen die Waagrechte geneigt? Runde den Winkel auf eine Dezimale.', r'\(39\) m, \(\approx 13.3^\circ\)', r'\[ \vec{AB} = \v{36; 12; -9} = 3\v{12; 4; -3} \]\[ |\vec{AB}| = 3 \cdot \sqrt{144 + 16 + 9} = 3 \cdot 13 = 39 \]Der Stollen fällt um \(9\) m. Im rechtwinkligen Dreieck ist das die Gegenkathete des Neigungswinkels, der Stollen ist die Hypotenuse:[[sin⁻¹(9÷39)|13.3423638]]', '(norm(v(36, 12, -9)), asind(9/39))', werte=pkt(A=(5, 2, -2), B=(41, 14, -11))),
  t(r'Zwischen Stollen und Bohrung sind mindestens \(5\) m Abstand vorgeschrieben. Ist das eingehalten? Runde den Abstand auf zwei Dezimalen.', r'Ja, der Abstand beträgt \(\approx 5.39\) m.', r'Laufender Punkt auf der Stollenachse: \(F(5 + 12t \mid 2 + 4t \mid -2 - 3t)\).\[ \vec{PF} = \v{12t - 26; 4t - 5; 2 - 3t} \]\(\vec{PF}\) steht senkrecht auf der Richtung des Stollens:\[ 12(12t - 26) + 4(4t - 5) - 3(2 - 3t) = 0 \]\[ 169t - 338 = 0 \]\[ t = 2 \]Der Wert liegt zwischen \(0\) (Punkt \(A\)) und \(3\) (Punkt \(B\)), der Lotfusspunkt \(F(29 \mid 10 \mid -8)\) gehört also zum Stollen.\[ \vec{PF} = \v{-2; 3; -4}, \quad |\vec{PF}| = \sqrt{29} \approx 5.39 \]', 'abstand(v(31, 7, -4), v(5, 2, -2), v(12, 4, -3))', werte={**pkt(A=(5, 2, -2), B=(41, 14, -11), P=(31, 7, -4), F=(29, 10, -8)), 't': '2'}),
 ]),

 dict(id='a5', kompetenz='4.3-6, 4.3-7', stufe='anwendung', niveau='anspruchsvoll', titel='Echolot', rechner=True, lernen='p15', terme=False, lang=True, bild=echolot(),
  auftrag=r'Ein Schiff sendet vom Punkt \(S(20 \mid -5 \mid 0)\) an der Wasseroberfläche einen Schallstrahl in Richtung \(\v{2; 3; -6}\) aus. Der Seegrund ist waagrecht und liegt in der Tiefe \(z = -36\). Er spiegelt den Strahl: Einfallender und reflektierter Strahl bilden mit der Senkrechten gleiche Winkel. Die Koordinaten sind in Metern.', teile=[
  t(r'In welchem Punkt \(B\) trifft der Strahl den Grund, und in welchem Punkt \(E\) kommt er wieder an die Oberfläche?', r'\(B(32 \mid 13 \mid -36)\), \(E(44 \mid 31 \mid 0)\)', r'Der Grund ist dort erreicht, wo \(z = -36\) ist:\[ -6t = -36 \]\[ t = 6 \]\[ \vec{r}_B = \v{20; -5; 0} + 6\v{2; 3; -6} = \v{32; 13; -36} \]Beim Spiegeln an einer waagrechten Fläche wechselt nur die dritte Komponente der Richtung das Vorzeichen. Der Strahl steigt gleich steil, wie er gefallen ist, und braucht wieder sechs Schritte:\[ \vec{r}_E = \v{32; 13; -36} + 6\v{2; 3; 6} = \v{44; 31; 0} \]', '(punkt(20 + 6*2, -5 + 6*3, -36), punkt(20 + 12*2, -5 + 12*3, 0))', werte={**pkt(S=(20, -5, 0), B=(32, 13, -36), E=(44, 31, 0)), 't': '6', 'z': '-36'}),
  t(r'Unter welchem Winkel \(\varphi\) zur Senkrechten trifft der Strahl auf den Grund? Wie viele Millisekunden ist der Schall von \(S\) bis \(E\) unterwegs, wenn er sich im Wasser mit \(1480\) m/s ausbreitet? Runde auf eine Dezimale.', r'\(\varphi \approx 31.0^\circ\), \(\approx 56.8\) ms', r'Die Senkrechte hat die Richtung \(\v{0; 0; -1}\):\[ \cos\varphi = \frac{6}{\sqrt{4 + 9 + 36} \cdot 1} = \frac{6}{7} \][[cos⁻¹(6÷7)|31.00271913]]<br>Der Weg besteht aus zweimal sechs Schritten der Länge \(7\) m, das sind \(84\) m.\[ \frac{84}{1480} \approx 0.0568 \]Das sind \(56.8\) ms.', '(winkel(v(2, 3, -6), v(0, 0, -1)), 84/1480*1000)', werte=dict(varphi='acos(6/7)')),
 ]),

 dict(id='a6', kompetenz='4.3-7', stufe='anwendung', niveau='anspruchsvoll', titel='Greifer im Lager', rechner=True, lernen='p17', terme=False, lang=True,
  auftrag=r'In einem automatischen Lager fahren zwei Greifer geradlinig. Zur Zeit \(t\) in Sekunden ist der erste am Ort \(\v{2; 8; 1} + t\v{1; 0; 0}\), der zweite am Ort \(\v{18; 2; 3} + t\v{-1; 1; 0}\). Die Koordinaten sind in Metern.', teile=[
  t('Wie weit sind die Greifer am Anfang voneinander entfernt, und wie schnell fährt jeder? Runde auf zwei Dezimalen.', r'\(\approx 17.20\) m, der erste mit <span class="lpf-nb">\(1\) m/s</span>, der zweite mit <span class="lpf-nb">\(\approx 1.41\) m/s</span>', r'Für \(t = 0\) führt dieser Vektor vom ersten zum zweiten Greifer:\[ \v{18 - 2; 2 - 8; 3 - 1} = \v{16; -6; 2} \]\[ \sqrt{256 + 36 + 4} \approx 17.20 \]Das Tempo ist der Betrag des Vektors bei \(t\), beim ersten \(1\), beim zweiten\[ \sqrt{1 + 1} \approx 1.41 \]', '(norm(v(18, 2, 3) - v(2, 8, 1)), norm(v(1, 0, 0)), norm(v(-1, 1, 0)))', werte=dict(t='0')),
  t(r'Beide halten automatisch an, sobald ihr Abstand auf \(3\) m gesunken ist. Nach wie vielen Sekunden ist das, und wo stehen sie dann?', r'nach \(7\) s, bei \(A(9 \mid 8 \mid 1)\) und \(B(11 \mid 9 \mid 3)\)', r'Der Vektor vom ersten zum zweiten Greifer zur Zeit \(t\):\[ \vec{d} = \v{16 - 2t; -6 + t; 2} \]Sein Betrag soll \(3\) sein:\[ (16 - 2t)^2 + (-6 + t)^2 + 4 = 9 \]\[ 5t^2 - 76t + 287 = 0 \]\[ t = \frac{76 \pm \sqrt{36}}{10} \]Das gibt \(t = 7\) und \(t = 8.2\). Die Greifer halten beim ersten Mal an, also nach \(7\) s. In die beiden Ortsformeln eingesetzt:\[ \v{2; 8; 1} + 7\v{1; 0; 0} = \v{9; 8; 1} \]\[ \v{18; 2; 3} + 7\v{-1; 1; 0} = \v{11; 9; 3} \]',
    '(nullstellen(lambda t: norm(v(16 - 2*t, -6 + t, 2)) - 3, 0, 30)[0], punkt(2 + 7, 8, 1), punkt(18 - 7, 2 + 7, 3))', werte=dict(t=['7', '8.2'], vec_d=['v(2, 1, 2)', 'v(-0.4, 2.2, 2)'])),
 ]),
]
# Platz zum Lösen auf dem Aufgabenblatt in mm je Aufgabe: rund eine Viertelseite genügt, sonst steht auf fast jeder Seite nur eine Aufgabe.
# k18 braucht als Zuordnungsaufgabe mehr als die Linie für die Antwort, dort wird gerechnet.
PLATZ = dict(k4=51, k6=64, k10=60, k13=70, k15=36, k18=60, k20=60, k21=60, k23=69, k24=66, k25=60, k26=54, k29=60, k30=68, k32=70, k33=68, k34=68, k36=69, k37=70, k38=69,
             k39=69, v2=70, v3=90, v4=90, v6=70, a2=70, a3=70, a4=70, a5=70, a6=70)
for _a in AUFGABEN:
    _a['auftrag'] = satz(_a['auftrag'])
    if _a['id'] in PLATZ:
        for _t in _a['teile']:
            _t['platz'] = PLATZ[_a['id']] / len(_a['teile'])
_teile = sum(len(_a['teile']) for _a in AUFGABEN)
SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(_teile))
