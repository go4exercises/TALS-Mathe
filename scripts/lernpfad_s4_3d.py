r"""Lernpfad 4.3d Ebenen (Schwerpunktfach, Ergänzung TALS): Parametergleichung, Punktprobe, Durchstosspunkt, gegenseitige Lage, Flächen modellieren.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Vektoren, Skalarprodukt, Geraden und Abstände ohne Ebene gehören zu 4.3, Winkel an Körpern ohne Vektoren zu 4.1. Koordinatengleichung und
Vektorprodukt kommen nicht vor: Ein Vektor senkrecht zu zwei anderen entsteht aus zwei Skalarprodukten gleich null.

Schreibweise  \v{3; -1; 2} in den Texten dieser Datei wird zum Spaltenvektor. EB und GE enthalten die Ebenen und Geraden der Aufträge: Aus denselben
              Zahlen entstehen der Auftrag (eb, ge) und die Nachrechnung in HILFEN.
Szene         Schrägbild mit Ebenen (x nach vorn, y nach rechts, z nach oben): Was hinter einer Fläche liegt, wird gestrichelt, das ist gerechnet.
"""
import re

import numpy as np

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, ROT, SCHWARZ
from lernpfad_raum import FEIN, Koerperbild, QUADER, VOLL, pyramide_ecken

THEMENSEITE = 'schwerpunkt/s4-3d-ebenen.html'
SEITE = dict(datei='lernpfade/ebenen.html', nr='4.3d', titel='Ebenen', matrix='s4b', nav='s4-3d',
             lead='§A Aufgaben mit §T Teilaufgaben, von der ersten Parametergleichung über Punktprobe und Durchstosspunkt bis zu Dächern, Bohrungen und '
                  'Gesteinsschichten. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Vektoren im Raum, Geradengleichungen, Skalarprodukt und lineare Gleichungssysteme, für K8 und K16 auch Winkel im Raum. Zwei Vektoren stehen zum Beispiel senkrecht '
                       r'aufeinander, wenn ihr Skalarprodukt \(0\) ist.',
             vorlink=[('Präsentation Geraden im Raum', 'praesentationen/vektorgeometrie.html#thema=12'), ('Themenseite Geraden', 'schwerpunkt/s4-3c-geraden.html'),
                      ('Themenseite Lineare Gleichungssysteme', 'grundlagen/g2-3-lineare-gleichungssysteme.html'),
                      ('Themenseite Winkel im Raum', 'schwerpunkt/s4-1-grundlagen.html#typen')],
             kurz=['Parametergleichung', 'Punktprobe', 'Durchstosspunkt', 'Gegenseitige Lage', 'Flächen modellieren'],
             anwendung='Beginne jede Aufgabe mit der Gleichung der Fläche. Überlege dann, welche Punkte oder Geraden du damit untersuchst.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[42, 12, 25, 44, 12], vertiefung=[18, 0, 16, 16, 8], zusatz=[0, 0, 0, 12, 0], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.3d-1'): 17, ('kern', '4.3d-2'): 4, ('kern', '4.3d-3'): 6, ('kern', '4.3d-4'): 13, ('kern', '4.3d-5'): 3,
          ('vertiefung', '4.3d-1'): 4, ('vertiefung', '4.3d-3'): 2, ('vertiefung', '4.3d-4'): 2, ('vertiefung', '4.3d-5'): 2,
          ('zusatz', '4.3d-4'): 2, ('anwendung', ''): 8}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

# Nachlesen: Von Ebenen handeln in der Präsentation nur die Themen 18 und 19. Was dort fehlt (zwei Ebenen, Flächen modellieren), steht auf der
# Themenseite. Die Zahl im Kürzel ist immer das Thema, bei dem die Aufgabe in der Ordnung nach Teilkapitel steht.
LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/vektorgeometrie.html#thema={n}') for n in (9, 18, 19)}
LERNEN.update(e19=('Themenseite, Lage zweier Ebenen', THEMENSEITE + '#darstellungen'), u19=('Themenseite, Überblick', THEMENSEITE + '#typen'),
              m18=('Themenseite, Praxis', THEMENSEITE + '#theorie'))


# ── Texte ─────────────────────────────────────────────────────────────────────────────────────────
def satz(s):
    r"""\v{3; -1; 2} → Spaltenvektor."""
    return re.sub(r'\\v\{((?:[^{}]|\{[^{}]*\})*)\}', lambda m: r'\begin{pmatrix} ' + r' \\ '.join(x.strip() for x in m[1].split(';')) + r' \end{pmatrix}', s)


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    return dict(text=satz(text), resultat=satz(resultat), loesung=satz(loesung), pruefung=pruefung, **(dict(werte=werte) if werte else {}), **mehr)


def sp(a):
    return r'\v{' + '; '.join(f'{x:g}' for x in a) + '}'


def eb(n, p='s', q='t'):
    """Parametergleichung der Ebene n; ein Stützpunkt im Ursprung fällt weg."""
    a, u, w = EB[n]
    return satz(r'\vec{r} = ' + (sp(a) + ' + ' if any(a) else '') + f'{p}{sp(u)} + {q}{sp(w)}')


def vr(n, p='s', q='t'):
    """Dieselbe Gleichung als Python-Ausdruck für werte (vec_r)."""
    v_ = lambda a: 'v(' + ', '.join(map(str, a)) + ')'
    return f'{v_(EB[n][0])} + {p}*{v_(EB[n][1])} + {q}*{v_(EB[n][2])}' if n in EB else f'{v_(GE[n][0])} + r*{v_(GE[n][1])}'


def ge(n, p='r'):
    a, u = GE[n]
    return satz(r'\vec{r} = ' + f'{sp(a)} + {p}{sp(u)}')


def pkt(**punkte):
    """werte: alle Punkte, Ortsvektoren und Verbindungsvektoren zu den genannten Punkten."""
    w, z = {}, lambda p: ', '.join(map(str, p))
    for n, p in punkte.items():
        w[n], w['vec_r_' + n] = f'punkt({z(p)})', f'v({z(p)})'
        for m, q in punkte.items():
            if m != n:
                w[f'vec_{n}{m}'] = f'v({z(q)}) - v({z(p)})'
    return w


# ── Ebenen (Stützpunkt, Spannvektoren) und Geraden (Stützpunkt, Richtung) der Aufträge ────────────
EB = dict(gitter=((1, 2, 1), (1, 2, 0), (-1, 0, 2)),
          boden=((0, 0, 0), (1, 0, 0), (0, 1, 0)), z1=((5, -2, 4), (1, 0, 3), (2, 0, -1)), z2=((0, 0, 0), (2, 0, 1), (0, 4, 0)), z3=((3, 0, -1), (2, 0, 1), (-1, 0, 4)), z4=((4, 1, 0), (1, 0, -2), (0, 3, 0)),
          parallel=((4, 4, 1), (2, 0, -5), (1, -3, 1)),
          probe=((2, 1, -1), (1, -1, 2), (3, 1, 0)),
          d1=((2, -1, 0), (1, 3, 1), (0, 1, 2)), d2=((1, -2, 0), (2, 1, 1), (1, -1, 2)),
          achsen=((1, 4, -2), (2, -1, 0), (3, 0, -2)),
          lage=((1, 0, 2), (1, -1, 0), (0, 3, 1)),
          e=((1, -1, 2), (1, 2, 0), (2, 0, -1)), f1=((4, 1, 1), (5, 2, -2), (-1, 2, 1)), f2=((2, -1, 1), (2, 4, 0), (4, 4, -1)), f3=((2, 0, 3), (1, -2, 0), (1, 1, 1)),
          lot=((0, 0, 1), (1, 2, 0), (3, 0, -1)),
          gleich=((4, 0, -1), (1, 2, 3), (0, 1, -2)),
          kante=((2, 0, 1), (3, 1, 0), (1, 0, 2)), fuss=((3, 0, 1), (1, 1, 0), (0, 1, 2)),
          s1=((1, 0, 2), (1, 1, 0), (0, 1, 1)), s2=((3, 2, 0), (1, 1, 2), (0, 1, -1)),
          dach=((6, 0, 4), (0, 9, 0), (-4, 0, 2)), platte=((1, 0, 5), (6, 0, -3), (0, 8, -2)),
          schicht=((0, 0, -12), (40, 0, -6), (0, 50, 3)), keil=((60, 0, 20), (0, 80, 0), (-60, 0, 30)),
          schall=((0, 0, 0), (1, 0, 0), (0, 0.6, 0.8)), glas=((4, 0, 2), (0, 5, 0), (-4, 0, 3)))
GE = dict(a5=((2, -3, 1), (1, 4, 0)), h5=((0, 7, 7), (5, -1, 3)),
          d1=((1, 1, 3), (1, 1, -1)), d2=((5, 1, -3), (3, 1, -2)),
          l1=((2, 0, 0), (1, 2, 1)), l2=((0, 5, 1), (1, 1, 1)), l3=((3, 1, 3), (2, 1, 1)),
          v2=((1, 2, 0), (2, -1, 1)), v2a=((4, 0, 1), (-4, 2, -2)), v2b=((3, 3, 0), (1, 0, 2)), v2c=((3, 0, -1), (0, 1, 2)),
          kanal=((40, 30, 0), (-2, 1, 4)), nadel=((-2, 6, 0), (1.5, -1.5, 2)))


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
NULL = 1e-9


def _p(x):
    return tuple(round(float(z), 11) + 0.0 for z in x)


def _e(n):
    return [np.array(x, float) for x in (EB if n in EB else GE)[n]]


def _g(n):
    return [np.array(x, float) for x in (GE[n] if isinstance(n, str) else n)]


def faktoren(c, *basis):
    m = np.array(basis, float).T
    x, *_ = np.linalg.lstsq(m, c, rcond=None)
    if np.linalg.norm(m @ x - c) > NULL:
        raise ValueError('nicht kombinierbar')
    return tuple(round(float(z), 11) for z in x)


def zerlegbar(c, *basis):
    try:
        faktoren(c, *basis)
        return True
    except ValueError:
        return False


def kollinear(a, b):
    return bool(np.linalg.norm(np.cross(a, b)) < NULL)


def par(n, p):
    """Parameter s, t des Punkts p in der Ebene n (Fehler, wenn er nicht darin liegt)."""
    a, u, w = _e(n)
    return faktoren(p - a, u, w)


def inn(n, p):
    a, u, w = _e(n)
    return zerlegbar(p - a, u, w)


def ort(n, s, t_):
    a, u, w = _e(n)
    return _p(a + s * u + t_ * w)


def rst(n, g):
    """Parameter r (Gerade), s, t (Ebene) des Durchstosspunkts."""
    (a, u, w), (b, d) = _e(n), _g(g)
    return tuple(round(float(x), 11) for x in np.linalg.solve(np.array([d, -u, -w]).T, a - b))


def durch(n, g):
    b, d = _g(g)
    return _p(b + rst(n, g)[0] * d)


LAGE_G = [r'\(g\) schneidet \(E\)', r'\(g\) ist echt parallel zu \(E\)', r'\(g\) liegt in \(E\)']
LAGE_E = [r'\(E\) und \(F\) schneiden sich', r'\(E\) und \(F\) sind echt parallel', r'\(E\) und \(F\) sind identisch']


def lage_ge(n, g):
    (a, u, w), (b, d) = _e(n), _g(g)
    return LAGE_G[0] if not zerlegbar(d, u, w) else LAGE_G[2] if zerlegbar(b - a, u, w) else LAGE_G[1]


def lage_ee(n, m):
    (a, u, w), (b, x, y) = _e(n), _e(m)
    return LAGE_E[0] if not (zerlegbar(x, u, w) and zerlegbar(y, u, w)) else LAGE_E[2] if zerlegbar(b - a, u, w) else LAGE_E[1]


def gemeinsam(n, m, b, d):
    """Liegen zwei Punkte der Geraden b + r·d in beiden Ebenen?"""
    return all(inn(e, b + r * d) for e in (n, m) for r in (0, 1))


BESONDERS = [r'ist die \(xz\)-Ebene', r'ist echt parallel zur \(xz\)-Ebene', r'ist echt parallel zur \(xy\)-Ebene', r'enthält die \(y\)-Achse', r'ist echt parallel zur \(y\)-Achse']


def besonders(n):
    a, u, w = _e(n)
    x, y, z = np.eye(3)
    drin, liegt = (lambda *r: all(zerlegbar(k, u, w) for k in r)), zerlegbar(a, u, w)
    ja = [drin(x, z) and liegt, drin(x, z) and not liegt, drin(x, y) and not liegt, drin(y) and liegt, drin(y) and not liegt]
    assert sum(ja) == 1, 'mehrdeutig'
    return BESONDERS[ja.index(True)]


def lage_gg(g, h):
    (a, u), (b, w) = _g(g), _g(h)
    if kollinear(u, w):
        return 'identisch' if kollinear(b - a, u) else 'echt parallel'
    return 'schneidend' if zerlegbar(b - a, u, w) else 'windschief'


def senkrecht(n, fest):
    """Vektor senkrecht zu beiden Spannvektoren mit vorgeschriebener erster Komponente."""
    _, u, w = _e(n)
    k = np.linalg.solve(np.array([u[1:], w[1:]]), -fest * np.array([u[0], w[0]]))
    return np.array([fest, *k])


def winkel(a, b):
    return float(np.degrees(np.arccos(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b))))


def lotfuss(p, n):
    a, u, w = _e(n)
    return _p(a + np.array([u, w]).T @ np.linalg.lstsq(np.array([u, w]).T, p - a, rcond=None)[0])


def spitzen(a, b, c, h):
    """Die beiden Punkte senkrecht über und unter a in der Entfernung h von der Ebene abc, das kleinere x zuletzt."""
    n = np.linalg.svd(np.array([b - a, c - a]))[2][-1]
    n = n if n[0] > 0 else -n
    return _p(a + h * n), _p(a - h * n)


def dreieck(a, b, c):
    u, w = b - a, c - a
    return float(np.sqrt(u @ u * (w @ w) - (u @ w) ** 2)) / 2


HILFEN = dict(LAGE_G0=LAGE_G[0], LAGE_G1=LAGE_G[1], faktoren=faktoren, zerlegbar=zerlegbar, kollinear=kollinear, par=par, inn=inn, ort=ort, rst=rst, durch=durch, lage_ge=lage_ge, lage_ee=lage_ee,
              gemeinsam=gemeinsam, besonders=besonders, lage_gg=lage_gg, senkrecht=senkrecht, winkel=winkel, lotfuss=lotfuss, spitzen=spitzen, dreieck=dreieck,
              ebene=lambda a, b, c, s, t_: a + s * (b - a) + t_ * (c - a), xyz=lambda p: np.array(p, float))


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
class Szene(Koerperbild):
    """Flächen zuerst anlegen (flaeche, ebene), dann Linien: linie() strichelt, was hinter einer Fläche liegt."""
    def __init__(self, massstab=24, winkel=45, kurz=0.5):
        super().__init__(massstab, winkel, kurz)
        self.vorhang = []

    def flaeche(self, punkte, farbe=BLAU, deck=0.16):
        q = [np.array(self.punkt_von(P), float) for P in punkte]
        self.vorhang.append(q)
        self.zug(q, farbe, 0, zu=True, fuellung=deck, linie=False)
        return q

    def verborgen(self, P):
        """Liegt P hinter einer Fläche? Strahl von P zum Betrachter."""
        for q in self.vorhang:
            n = np.cross(q[1] - q[0], q[2] - q[0])
            nenner = float(n @ self.blick)
            if abs(nenner) < 1e-9 or float(n @ (q[0] - P)) / nenner < 1e-6:
                continue
            S = P + float(n @ (q[0] - P)) / nenner * self.blick
            seiten = [float(np.cross(b - a, S - a) @ n) for a, b in zip(q, q[1:] + q[:1])]
            if min(seiten) > 1e-9 or max(seiten) < -1e-9:
                return True
        return False

    def linie(self, a, b, farbe=SCHWARZ, dicke=VOLL, n=480):
        a, b = np.array(self.punkt_von(a), float), np.array(self.punkt_von(b), float)
        P = lambda i: a + (b - a) * i / n
        zu = [self.verborgen(P(i + 0.5)) for i in range(n)]
        i = 0
        while i < n:
            j = i
            while j < n and zu[j] == zu[i]:
                j += 1
            self.strecke((P(i), P(j)), farbe, FEIN + 0.2 if zu[i] else dicke, '5 4' if zu[i] else '')
            i = j

    def rand(self, punkte, farbe=BLAU, dicke=1.6):
        for a, b in zip(punkte, punkte[1:] + punkte[:1]):
            self.linie(a, b, farbe, dicke)

    def ebene(self, a, u, w, s=(0, 1), t_=(0, 1), farbe=BLAU, deck=0.16):
        """Parallelogramm als Ausschnitt der Ebene; gibt die Ecken zurück, den Rand zeichnet rand()."""
        a, u, w = (np.array(x, float) for x in (a, u, w))
        return self.flaeche([a + i * u + j * w for i, j in ((s[0], t_[0]), (s[1], t_[0]), (s[1], t_[1]), (s[0], t_[1]))], farbe, deck)

    def achsen(self, x, y, z, unten=(0, 0, 0)):
        O = np.zeros(3)
        for i, (l, n) in enumerate(zip((x, y, z), 'xyz')):
            e = np.eye(3)[i]
            self.linie(O - unten[i] * e, l * e, GRAU, 1.3)
            self.pfeil(l * e - 0.02 * e, l * e)
            k = {0: (-1, 0.4), 1: (1, 0.1), 2: (0.4, -1)}[i]
            self.name(l * e, n, GRAU, weg=k)

    def wert(self, P, text, weg, farbe=SCHWARZ, d=(11, 14)):
        """Zahl neben einen Punkt schreiben."""
        x, y = self.p(P)
        self.marken.append(dict(x=x, y=y, text=text, farbe=farbe, art='zahl', d=d, weg=weg))

    def vektor(self, a, b, text='', farbe=ORANGE, seite=None, bei=(0.5, 0.42, 0.58)):
        """Vektorpfeil; der Name mit Pfeil darüber steht neben der Mitte."""
        self.pfeil(a, b, farbe, 2.6)
        if text:
            self.pfeilnamen = getattr(self, 'pfeilnamen', []) + [text]
            self.mass((a, b), text, farbe, 'name', seite=seite, bei=bei)

    def _setze(self):
        aus, kaesten = super()._setze()
        for i, s in enumerate(aus):                              # Buchstabe eines Vektors: Pfeil darüber
            m = re.match(r'<text x="([-\d.]+)" y="([-\d.]+)" font-size="15"[^>]*fill="([^"]+)"[^>]*>([a-z])</text>', s)
            if m and m[4] in getattr(self, 'pfeilnamen', []):
                x, y = float(m[1]), float(m[2])
                aus[i] += f'<path d="M{x - 5:.1f} {y - 11:.1f}h10m-3.5 -2.4l3.5 2.4l-3.5 2.4" stroke="{m[3]}" stroke-width="1.3" fill="none"/>'
        return aus, kaesten


def _n(*x):
    return np.array(x, float)


def bild_gitter():
    b = Szene(33, 38, 0.55)
    a, u, w = _e('gitter')
    P = lambda s, t_: a + s * u + t_ * w
    q = b.ebene(a, u, w, (-1.35, 2.35), (-0.35, 2.35), deck=0.13)
    for i in range(-1, 3):
        b.strecke((P(i, -0.35), P(i, 2.35)), BLAU, 0.9)
    for j in range(0, 3):
        b.strecke((P(-1.35, j), P(2.35, j)), BLAU, 0.9)
    b.vektor(a, a + u, 'u', ORANGE)
    b.vektor(a, a + w, 'v', GRUEN)
    b.punkt(a, 'A', weg=(-1, 1))
    b.punkt(P(2, 1), 'P', ROT, 3.6)
    b.punkt(P(-1, 2), 'Q', ROT, 3.6)
    b.name(q[1], 'E', BLAU, weg=(-1, -1.4), d=(17, 20))
    return b.fertig('Ausschnitt einer Ebene E mit einem Gitter aus Parallelen zu den Spannvektoren u und v. Beide Pfeile beginnen im Stützpunkt A. Die Punkte P und Q liegen auf Kreuzungen des Gitters.')


PYR = pyramide_ecken([(6, 0), (6, 8), (0, 8), (0, 0)], (3, 4, 7))


def bild_pyramide():
    b = Szene(24)
    b.polyeder(*PYR)
    for f in ('ABS', 'BCS'):
        b.vorhang.append([b.ecken[c] for c in f])
    b.linie(_n(6, 0, 0), _n(8.6, 0, 0), GRAU, 1.3)
    b.linie(_n(0, 8, 0), _n(0, 9.8, 0), GRAU, 1.3)
    b.linie(_n(0, 0, 0), _n(0, 0, 8.4), GRAU, 1.3)
    for e, n, weg in ((_n(8.6, 0, 0), 'x', (-1, 0.3)), (_n(0, 9.8, 0), 'y', (1, 0)), (_n(0, 0, 8.4), 'z', (0.6, -1))):
        b.pfeil(e * 0.98, e)
        b.name(e, n, GRAU, weg=weg)
    b.namen('ABCDS')
    return b.fertig('Pyramide ABCDS im Koordinatensystem. D liegt im Ursprung, A auf der x-Achse, C auf der y-Achse. Die Spitze S liegt über der Mitte des Rechtecks ABCD.')


def bild_spurpunkt():
    b = Szene(23)
    P, Q, S, F = _n(4, 1, 6), _n(5, 3, 4), _n(7, 7, 0), _n(4, 1, 0)
    b.flaeche([_n(9, 0, 0), _n(9, 9, 0), _n(0, 9, 0), _n(0, 0, 0)], BLAU, 0.10)
    b.achsen(10, 10, 6)
    b.linie(P - 0.35 * (Q - P), S, ORANGE, 2.4)
    b.linie(S, S + 0.27 * (Q - P), ORANGE, 2.4)
    b.strecke((P, F), GRAU, 1.3, '4 3')
    b.strecke((F, S), GRUEN, 2)
    b.recht(F, P, S, 0.55)
    b.winkel(S, F, P, 'φ', 1.7, ROT, abstand=9)
    b.punkt(P, 'P')
    b.punkt(Q, 'Q')
    b.punkt(S, 'S', ORANGE, 3.6, weg=(1, 0.5))
    b.name(P - 0.35 * (Q - P), 'g', ORANGE)
    return b.fertig('Die Gerade g durch P und Q trifft die getönte xy-Ebene in S. Ihre Projektion auf die xy-Ebene ist die grüne Strecke, der Winkel φ liegt bei S zwischen Projektion und Gerade.')


def bild_durchstoss():
    b = Szene(30)
    a, u, w = _e('d1')
    P, d = _g('d1')
    b.ebene(a, u, w, (-0.25, 2.6), (-1.75, 1.15))
    q = b.vorhang[0]
    b.rand(q)
    b.achsen(5.4, 7.6, 4.4)
    b.linie(P - 0.8 * d, P + 4.6 * d, ORANGE, 2.4)
    for X, n, weg in ((a, 'A', (-1, 0.4)), (a + u, 'B', (1, -0.4)), (a + w, 'C', (-1, -0.4))):
        b.punkt(X, n, BLAU, weg=weg)
    b.punkt(P, 'P', weg=(0.4, -1))
    b.punkt(P + d, 'Q', weg=(0.4, -1))
    b.punkt(P + 3 * d, 'D', ROT, 4, weg=(0.6, -1))
    b.name(P + 4.6 * d, 'g', ORANGE)
    b.name(q[2], 'E', BLAU, weg=(0.8, 0.8), d=(14, 17))
    return b.fertig('Die Ebene E durch A, B und C ist getönt. Die Gerade g durch P und Q durchstösst sie im Punkt D. Hinter der Ebene ist sie gestrichelt.')


def bild_spurdreieck():
    b = Szene(30)
    X, Y, Z = _n(6, 0, 0), _n(0, 3, 0), _n(0, 0, 4)
    b.flaeche([X, Y, Z])
    b.achsen(7.6, 4.6, 5.2)
    b.linie(X, Z, BLAU)
    b.linie(Y, Z, BLAU)
    b.linie(X, Y, ORANGE, 2.6)
    b.linie(Y, Y + 0.35 * (Y - X), ORANGE, 1.6)
    b.linie(X, X + 0.12 * (X - Y), ORANGE, 1.6)
    for P, z, weg in ((X, '6', (-1, -0.2)), (Y, '3', (0.3, 1)), (Z, '4', (-1, 0))):
        b.punkt(P)
        b.wert(P, z, weg)
    b.name(X + 0.45 * (Y - X), 'g', ORANGE, weg=(0.3, 1))
    return b.fertig('Die Ebene schneidet die x-Achse bei 6, die y-Achse bei 3 und die z-Achse bei 4. Die Gerade g durch die ersten beiden Punkte liegt in der xy-Ebene.')


def bild_spitze():
    b = Szene(30)
    b.polyeder(dict(A=(5, 4, 1), B=(7, 2, 2), C=(6, 6, 3), S=(1, 2, 5)), ['ABC', 'ABS', 'BCS', 'CAS'])
    b.namen('ABCS')
    return b.fertig('Pyramide mit der dreieckigen Grundfläche ABC und der Spitze S')


HAUS = dict(A=(6, 0, 0), B=(6, 9, 0), C=(0, 9, 0), D=(0, 0, 0), E=(6, 0, 4), F=(6, 9, 4), G=(0, 9, 4), H=(0, 0, 4), I=(2, 0, 6), J=(2, 9, 6))


def bild_haus():
    b = Szene(22)
    b.polyeder(HAUS, ['ABCD', 'ABFE', 'EFJI', 'IJGH', 'BCGJF', 'ADHIE', 'DCGH'])
    b.vorhang += [[_n(*HAUS[c]) for c in f] for f in ('ABFE', 'EFJI', 'BCGJF')]
    for a, e, n, weg in ((_n(6, 0, 0), _n(8.4, 0, 0), 'x', (-1, 0.3)), (_n(0, 9, 0), _n(0, 11, 0), 'y', (1, 0)), (_n(0, 0, 4), _n(0, 0, 8.2), 'z', (0.6, -1))):
        b.linie(a, e, GRAU, 1.3)
        b.pfeil(a + 0.98 * (e - a), e)
        b.name(e, n, GRAU, weg=weg)
    b.punkt('E', 'E', weg=(-1, 0))
    b.punkt('F', 'F', weg=(-0.5, 1))
    b.punkt('I', 'I', weg=(-1, -1))
    b.punkt('J', 'J', weg=(0.5, -1))
    b.punkt('G', 'G', weg=(1, 0))
    return b.fertig('Haus mit einem Dach aus zwei verschieden steilen Flächen im Koordinatensystem. Eine Ecke liegt im Ursprung, die Länge des Hauses verläuft in y-Richtung. EF ist die vordere Dachkante, IJ der First, G die hintere Ecke rechts.')


def bild_giebel():
    """Giebelwand in wahrer Form, vom Betrachter rechts des Hauses aus gesehen (x nach links)."""
    b = Szene(30, 90, 0)
    z = lambda x, h: _n(0, -x, h)                                # Blatt im Raum: Bildebene
    F, J, G = z(6, 4), z(2, 6), z(0, 4)
    b.zug([z(6, 2.6), F, J, G, z(0, 2.6)], BLAU, 1.6, fuellung=0.08)
    b.vektor(J, F, 'a', ORANGE)
    b.vektor(J, G, 'b', GRUEN)
    b.winkel(J, F, G, 'φ', 0.9, ROT, abstand=8)
    for P, n, weg in ((F, 'F', (-1, -0.4)), (J, 'J', (0, -1)), (G, 'G', (1, -0.4))):
        b.name(P, n, weg=weg)
    return b.fertig('Giebel des Hauses in wahrer Form: Vom Firstpunkt J gehen die Vektoren a nach F und b nach G aus, dazwischen liegt der Winkel φ')


def bild_zwei():
    b = Szene(28, 40, 0.5)
    m, d = _n(4, 3, 2), _n(1, 2, 1)
    quer = lambda u: u - (u @ d) / (d @ d) * d
    p, k = quer(_n(1, 1, 0)), quer(_n(0, 1, -1))
    p, k = p / np.linalg.norm(p), k / np.linalg.norm(k)
    g = [m - 0.9 * d, m + 1.1 * d]
    for v_, f in ((p, BLAU), (k, GRUEN)):
        for z in (-1.7, 1.7):                                    # je zwei Hälften, damit die Schnittgerade sichtbar bleibt
            b.flaeche([g[0], g[1], g[1] + z * v_, g[0] + z * v_], f, 0.15)
    for v_, f in ((p, BLAU), (k, GRUEN)):
        q = [g[0] - 1.7 * v_, g[1] - 1.7 * v_, g[1] + 1.7 * v_, g[0] + 1.7 * v_]
        b.rand(q, f, 1.8)
        b.name(q[1] if f == BLAU else q[2], 'E' if f == BLAU else 'F', f)
    b.linie(m - 1.3 * d, m + 1.5 * d, ORANGE, 2.8)
    b.name(m + 1.5 * d, 'g', ORANGE)
    return b.fertig('Zwei Ebenen E und F durchdringen sich in der Geraden g')


def bild_platte():
    b = Szene(24)
    A, B, C = _n(1, 0, 5), _n(7, 0, 2), _n(1, 8, 3)
    q = b.flaeche([A, B, C], deck=0.2)
    b.achsen(8.4, 9, 6)
    b.rand(q, BLAU, 2)
    for x, y, z, f in ((3, 4, 3, GRUEN), (4, 5, 2.25, ORANGE)):
        b.linie(_n(x, y, 0), _n(x, y, 5.4), f, 2.2)
        b.punkt(_n(x, y, 0), farbe=f)
    b.punkt(_n(3, 4, 3), 'T', GRUEN, 3.8)
    for P, n, weg in ((A, 'A', (-1, -0.6)), (B, 'B', (-1, 0)), (C, 'C', (1, 0))):
        b.punkt(P, n, weg=weg)
    return b.fertig('Die dreieckige Platte ABC im Raum. Eine senkrechte Stange durchstösst sie im Punkt T, die zweite verläuft neben der Platte.')


def bild_wuerfel(geloest=False):
    k = 6
    b = Szene(28, 32, 0.5)
    e = dict(A=(k, 0, 0), B=(k, k, 0), C=(0, k, 0), D=(0, 0, 0), E=(k, 0, k), F=(k, k, k), G=(0, k, k), H=(0, 0, k))
    b.polyeder(e, QUADER, farbe=GRAU, ton=False, dicke=1.5)
    b.zug('BEG', BLAU, 2, zu=True, fuellung=0.17)
    b.zug('AFH', GRUEN, 0, zu=True, fuellung=0.17, linie=False)
    b.zug('AFH', GRUEN, 2)
    b.verdeckt('AH', GRUEN)                                      # liegt auf der hinteren linken Würfelfläche
    if geloest:
        M, N = _n(6, 3, 3), _n(3, 3, 6)
        b.strecke((M, N), ORANGE, 3)
        b.punkt(M, 'M', ORANGE, weg=(-1, 0.4))
        b.punkt(N, 'N', ORANGE, weg=(0, -1))
    b.namen('ABCDEFGH')
    return b.fertig('Würfel ABCDEFGH mit den Dreiecken BEG und AFH' + (' und der Strecke MN, in der sie sich schneiden' if geloest else ''))


def bild_schicht():
    """Lagen im Boden, Höhen gestreckt gezeichnet."""
    b = Szene(2.8)
    f = lambda x, y, z: _n(x, y, 2.6 * z)
    boden = [f(0, 0, 0), f(66, 0, 0), f(66, 70, 0), f(0, 70, 0)]
    a, u, w = _e('schicht')
    S = lambda x, y: f(x, y, -12 - 0.15 * x + 0.06 * y)
    b.flaeche([S(0, 0), S(66, 0), S(66, 70), S(0, 70)], ORANGE, 0.24)
    q = b.vorhang[-1]
    b.rand(q, ORANGE, 1.8)
    b.vorhang.clear()
    b.zug(boden, GRUEN, 1.6, zu=True, fuellung=0.1)
    for n, x, y, tief in (('A', 0, 0, '12'), ('B', 40, 0, '18'), ('C', 0, 50, '9'), ('D', 60, 25, '?')):
        b.strecke((f(x, y, 0), S(x, y)), SCHWARZ, 1.8, '' if n != 'D' else '4 3')
        b.punkt(f(x, y, 0), n, weg={'A': (-0.6, -1), 'B': (-0.6, -1), 'C': (0.3, -1), 'D': (1, 0)}[n])
        b.punkt(S(x, y), farbe=ORANGE)
        b.mass((f(x, y, 0), S(x, y)), tief + (' m' if tief != '?' else ''), seite=-1 if n in 'AD' else 1, bei=(0.5, 0.6, 0.7) if n != 'A' else (0.36, 0.3))
    for e, n, weg in ((f(80, 0, 0), 'x', (-1, 0.3)), (f(0, 82, 0), 'y', (1, 0))):
        b.pfeil(0.83 * e, e)
        b.name(e, n, GRAU, weg=weg)
    return b.fertig('Ebene Geländeoberfläche mit den Bohrstellen A im Ursprung, B auf der x-Achse, C auf der y-Achse und D. Darunter liegt schräg die Tonschicht. Sie beginnt bei A 12 m, bei B 18 m und bei C 9 m unter der Oberfläche.')


def bild_keil():
    b = Szene(2.75)
    e = dict(A=(60, 0, 0), B=(60, 80, 0), C=(0, 80, 0), D=(0, 0, 0), E=(60, 0, 20), F=(60, 80, 20), G=(0, 80, 50), H=(0, 0, 50))
    b.polyeder(e, ['ABCD', 'ABFE', 'EFGH', 'BCGF', 'ADHE', 'DCGH'])
    for a, z, n, weg in ((_n(60, 0, 0), _n(84, 0, 0), 'x', (-1, 0.3)), (_n(0, 80, 0), _n(0, 98, 0), 'y', (1, 0)), (_n(0, 0, 50), _n(0, 0, 66), 'z', (0.6, -1))):
        b.pfeil(a, z)
        b.name(z, n, GRAU, weg=weg)
    Q, T = _n(40, 30, 0), _n(20, 40, 40)
    b.strecke((Q, T), ORANGE, 2.4, '6 4')
    b.linie(T, T + 0.3 * (T - Q), ORANGE, 2.4)
    b.punkt(Q, 'Q', ORANGE, weg=(1, 0.5))
    b.punkt(T, 'T', ORANGE, 3.8, weg=(1, 0.6))
    b.mass('AB', '80', seite=1)
    b.mass('AE', '20')
    b.mass('CG', '50')
    b.mass('BC', '60', seite=1)
    return b.fertig('Werkstück mit rechteckiger Grundfläche 60 mm mal 80 mm. Die Deckfläche steigt von 20 mm vorn auf 50 mm hinten an. Eine Bohrung beginnt unten in Q und tritt in der Deckfläche bei T aus.')


def bild_schall():
    """Tiefe z nach unten: gezeichnet wird (y nach vorn, x nach rechts, z nach unten)."""
    b = Szene(25.5)
    f = lambda x, y, z: _n(y, x, -z)
    haut = [f(-4.6, -1.5, 0), f(4.6, -1.5, 0), f(4.6, 7.4, 0), f(-4.6, 7.4, 0)]
    b.zug(haut, GRAU, 1.2, zu=True, fuellung=0.09)
    u = lambda s, t_: f(s, 0.6 * t_, 0.8 * t_)
    q = b.flaeche([u(-3, 0), u(3, 0), u(3, 8), u(-3, 8)], BLAU, 0.2)
    b.rand(q, BLAU, 1.8)
    for n, e, weg in (('x', f(5.6, 0, 0), (1, 0)), ('y', f(0, 9, 0), (-1, 0.3)), ('z', f(0, 0, 3.6), (0.3, 1))):
        b.linie(_n(0, 0, 0), e, GRAU, 1.3)
        b.pfeil(0.98 * e, e)
        b.name(e, n, GRAU, weg=weg)
    N, d = _n(-2, 6, 0), _n(1.5, -1.5, 2)
    b.linie(f(*(N - 0.8 * d)), f(*(N + 2.7 * d)), ORANGE, 2.6)
    b.punkt(f(*N), 'N', ORANGE, weg=(-1, 0.2))
    b.punkt(f(*(N + 2 * d)), 'D', ROT, 3.8, weg=(1, -0.2))
    b.punkt(_n(0, 0, 0), 'O', weg=(-0.6, -1))
    return b.fertig('Hautoberfläche von schräg oben, im Punkt O setzt der Schallkopf auf. Von dort geht die rechteckige Bildebene schräg in die Tiefe. Die Nadel tritt bei N in die Haut ein und trifft die Bildebene in D. Die z-Achse zeigt nach unten.')


def bild_glas():
    b = Szene(38)
    e = dict(A=(4, 0, 0), B=(4, 5, 0), C=(0, 5, 0), D=(0, 0, 0), E=(4, 0, 2), F=(4, 5, 2), G=(0, 5, 5), H=(0, 0, 5))
    b.polyeder(e, ['ABCD', 'ABFE', 'EFGH', 'BCGF', 'ADHE', 'DCGH'])
    b.zug('DCGH', GRAU, 0, zu=True, fuellung=0.12, linie=False)
    W, T = _n(0, 2, 2.5), _n(1.2, 2, 4.1)
    b.strecke((W, T), ORANGE, 3)
    b.punkt(W, 'W', ORANGE, weg=(1, 0.5))
    b.punkt(T, 'T', ORANGE, 3.8, weg=(-0.4, -1))
    for a, z, n, weg in ((_n(4, 0, 0), _n(5.4, 0, 0), 'x', (-1, 0.3)), (_n(0, 5, 0), _n(0, 6, 0), 'y', (1, 0)), (_n(0, 0, 5), _n(0, 0, 6), 'z', (0.6, -1))):
        b.pfeil(a, z)
        b.name(z, n, GRAU, weg=weg)
    b.mass('AB', '5 m', seite=1)
    b.mass('AE', '2 m')
    b.mass('BC', '4 m', seite=1)
    b.mass('CG', '5 m')
    return b.fertig('Wintergarten vor einer Hauswand. Die Wand ist getönt und 5 m hoch, die Front 2 m hoch, der Grundriss 5 m lang und 4 m tief. Eine Strebe führt vom Punkt W der Wand schräg nach oben zum Punkt T der Glasfläche.')


PROBE = (r'<br><b>Sieht deine Gleichung anders aus?</b> Mach mit den drei Punkten, die in dieser Lösung zu \(s = 0\), \(t = 0\), zu \(s = 1\), \(t = 0\) und zu \(s = 0\), \(t = 1\) gehören, die Punktprobe '
         r'in deiner Ebene. Liegen alle drei darin und sind deine Spannvektoren nicht kollinear, ist deine Gleichung auch richtig.')
ANDERE = ' Andere Gleichungen sind möglich, Kontrolle wie in K3 a).'
GERADE = ' Deine Gleichung sieht anders aus? Sie ist auch richtig, wenn dein Richtungsvektor ein Vielfaches von diesem ist und dein Stützpunkt die Punktprobe in dieser Geradengleichung besteht.'
VIELE = ' Es gibt viele richtige Gleichungen. Wie du deine kontrollierst, steht im Lösungsweg.'

AUFGABEN = [

 # ══ 4.3d-1 Parametergleichung: Kern ═══════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='4.3d-1', stufe='kern', titel='Aussagen über Ebenengleichungen', rechner=False, lernen='p18',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Die Gleichung \(\vec{r} = \v{2; 0; 1} + s\v{4; -6; 2} + t\v{-6; 9; -3}\) beschreibt eine Ebene.', 'Falsch',
    r'\(\v{-6; 9; -3} = -\frac{3}{2} \cdot \v{4; -6; 2}\)<br>Die beiden Vektoren sind kollinear. Mit \(s\) und mit \(t\) bewegst du dich auf derselben Geraden, eine Fläche entsteht nicht.', 'not kollinear(v(4, -6, 2), v(-6, 9, -3))'),
  t(r'Zwei Ebenengleichungen mit verschiedenen Stützpunkten beschreiben immer verschiedene Ebenen.', 'Falsch',
    r'Jeder Punkt der Ebene eignet sich als Stützpunkt. Zu derselben Ebene gibt es darum unendlich viele Gleichungen.', "not inn('d2', v(1, -2, 0) + v(2, 1, 1))"),
  t(r'Ersetzt man in einer Ebenengleichung den Spannvektor \(\vec{u}\) durch \(\vec{u} + \vec{v}\) und behält \(\vec{v}\), so bleibt es dieselbe Ebene.', 'Richtig',
    r'\(\vec{u} + \vec{v}\) führt vom Stützpunkt aus zu einem Punkt der Ebene, liegt also in ihr. Mit \(\vec{v}\) ist der neue Vektor nicht kollinear, denn \(\vec{u}\) ist es nicht. Zwei solche Vektoren spannen wieder die ganze Ebene auf.',
    'zerlegbar(v(2, 1, 1), v(3, 0, 3), v(1, -1, 2)) and not kollinear(v(3, 0, 3), v(1, -1, 2))'),
 ]),

 dict(id='k2', kompetenz='4.3d-1', stufe='kern', titel='Punkte im Gitter der Ebene', rechner=False, lernen='p18', bild=bild_gitter(), lang=True, terme=False,
  auftrag=rf'Gegeben ist die Ebene \[ E:\ {eb("gitter")} \] Lies \(s\) und \(t\) am Gitter ab und berechne die Koordinaten des Punkts.', teile=[
  t(r'\(P\)', r'\(s = 2\), \(t = 1\), \(P(2 \mid 6 \mid 3)\)',
    r'Von \(A\) aus zwei Schritte in Richtung \(\vec{u}\), dann einen in Richtung \(\vec{v}\). Einsetzen:\[ \vec{r}_P = \v{1; 2; 1} + 2 \cdot \v{1; 2; 0} + \v{-1; 0; 2} \]\[ \vec{r}_P = \v{2; 6; 3} \]',
    "(2, 1, punkt(*ort('gitter', 2, 1)))", werte=pkt(P=(2, 6, 3))),
  t(r'\(Q\)', r'\(s = -1\), \(t = 2\), \(Q(-2 \mid 0 \mid 5)\)',
    r'Von \(A\) aus zwei Schritte in Richtung \(\vec{v}\), dann einen gegen die Richtung von \(\vec{u}\). Darum ist \(s\) negativ.\[ \vec{r}_Q = \v{1; 2; 1} - \v{1; 2; 0} + 2 \cdot \v{-1; 0; 2} \]\[ \vec{r}_Q = \v{-2; 0; 5} \]',
    "(-1, 2, punkt(*ort('gitter', -1, 2)))", werte=pkt(Q=(-2, 0, 5))),
 ]),

 dict(id='k3', kompetenz='4.3d-1', stufe='kern', titel='Drei Punkte', rechner=False, lernen='p18', lang=True, terme=False,
  auftrag=r'Zu a) gibt es viele richtige Gleichungen. Wie du deine kontrollierst, steht im Lösungsweg.', teile=[
  t(r'Gib eine Gleichung der Ebene durch \(A(3 \mid -1 \mid 2)\), \(B(5 \mid 2 \mid 1)\) und \(C(2 \mid 0 \mid 6)\) an. Prüfe, dass die Spannvektoren nicht kollinear sind.', r'\(\vec{r} = \v{3; -1; 2} + s\v{2; 3; -1} + t\v{-1; 1; 4}\)',
    r'Stützpunkt \(A\), Spannvektoren von \(A\) zu den beiden anderen Punkten (Spitze minus Fuss):\[ \vec{AB} = \v{5 - 3; 2 - (-1); 1 - 2} = \v{2; 3; -1} \]\[ \vec{AC} = \v{2 - 3; 0 - (-1); 6 - 2} = \v{-1; 1; 4} \]'
    r'Kein Vektor ist ein Vielfaches des anderen, sie sind also nicht kollinear:\[ \vec{r} = \v{3; -1; 2} + s\v{2; 3; -1} + t\v{-1; 1; 4} \]Kontrolle: \(s = 1\), \(t = 0\) gibt \(B\), \(s = 0\), \(t = 1\) gibt \(C\).' + PROBE,
    'ebene(v(3, -1, 2), v(5, 2, 1), v(2, 0, 6), s, t)', werte={**pkt(A=(3, -1, 2), B=(5, 2, 1), C=(2, 0, 6)), 'vec_r': 'v(3, -1, 2) + s*v(2, 3, -1) + t*v(-1, 1, 4)'}),
  t(r'Lea findet zu a) die Gleichung \(\vec{r} = \v{5; 2; 1} + s\v{-2; -3; 1} + t\v{-3; -2; 5}\). Beschreibt sie dieselbe Ebene? Begründe.', r'Ja, denn \(\vec{BA} = \v{-2; -3; 1}\) und \(\vec{BC} = \v{-3; -2; 5}\).',
    r'Leas Stützpunkt \((5 \mid 2 \mid 1)\) ist \(B\). Von \(B\) aus gerechnet:\[ \vec{BA} = \v{3 - 5; -1 - 2; 2 - 1} = \v{-2; -3; 1} \]\[ \vec{BC} = \v{2 - 5; 0 - 2; 6 - 1} = \v{-3; -2; 5} \]Das sind ihre Spannvektoren, und sie sind nicht kollinear. '
    r'Auch Leas Ebene geht also durch \(A\), \(B\) und \(C\), und durch drei Punkte, die nicht auf einer Geraden liegen, geht nur eine Ebene.',
    '(v(3, -1, 2) - v(5, 2, 1), v(2, 0, 6) - v(5, 2, 1), not kollinear(v(-2, -3, 1), v(-3, -2, 5)))', werte={**pkt(A=(3, -1, 2), B=(5, 2, 1), C=(2, 0, 6)), 'vec_r': 'v(5, 2, 1) + s*v(-2, -3, 1) + t*v(-3, -2, 5)'}),
  t(r'Für welchen Wert von \(k\) legen \(P(1 \mid 2 \mid k)\), \(Q(3 \mid -1 \mid 5)\) und \(R(7 \mid -7 \mid 11)\) keine eindeutige Ebene fest?', r'\(k = 2\)',
    r'Das ist der Fall, wenn die drei Punkte auf einer Geraden liegen. Dann sind die Verbindungsvektoren kollinear.\[ \vec{PQ} = \v{2; -3; 5 - k}, \quad \vec{QR} = \v{4; -6; 6} \]'
    r'Die ersten beiden Komponenten zeigen: \(\vec{QR}\) ist das Doppelte von \(\vec{PQ}\). Das muss auch in der dritten Zeile gelten:\[ 2 \cdot (5 - k) = 6 \]\[ 5 - k = 3 \]\[ k = 2 \]Durch die Gerade gehen dann unendlich viele Ebenen.',
    '(2, kollinear(v(2, -3, 5 - 2), v(4, -6, 6)), not kollinear(v(2, -3, 4), v(4, -6, 6)))', werte={**pkt(P=(1, 2, 2), Q=(3, -1, 5), R=(7, -7, 11)), 'k': '2'}),
 ]),

 dict(id='k4', kompetenz='4.3d-1', stufe='kern', titel='Zuordnen: Ebenen im Koordinatensystem', rechner=False, lernen='p18', auswahl=BESONDERS,
  auftrag=r'Wie liegt die Ebene im Koordinatensystem? Eine Beschreibung bleibt übrig.', teile=[
  t(rf'\({eb("z1")}\)', BESONDERS[1], r'Beide Spannvektoren haben die \(y\)-Komponente \(0\). Für jeden Punkt ist darum \(y = -2\). Das ist eine Parallele zur \(xz\)-Ebene, in der \(y = 0\) gilt.', "besonders('z1')", werte=dict(y=['-2', '0'], vec_r=vr('z1'))),
  t(rf'\({eb("z2")}\)', BESONDERS[3], r'Vor den Spannvektoren steht kein Punkt, der Stützpunkt ist also der Ursprung. Der zweite Spannvektor hat die Richtung der \(y\)-Achse. Mit \(s = 0\) erreichst du alle Punkte dieser Achse.', "besonders('z2')", werte=dict(s=['0', 's'], vec_r=vr('z2'))),
  t(rf'\({eb("z3")}\)', BESONDERS[0], r'Alle drei Vektoren haben die \(y\)-Komponente \(0\). Für jeden Punkt ist \(y = 0\), und \(x\) und \(z\) nehmen alle Werte an.', "besonders('z3')", werte=dict(y='0', vec_r=vr('z3'))),
  t(rf'\({eb("z4")}\)', BESONDERS[4],
    r'Der zweite Spannvektor zeigt in Richtung der \(y\)-Achse. Die Ebene ist also parallel zur \(y\)-Achse oder enthält sie. Probe mit dem Ursprung: Aus \(4 + s = 0\) folgt \(s = -4\), die dritte Zeile gibt dann \(-2 \cdot (-4) = 8 \neq 0\). Der Ursprung liegt nicht in der Ebene, sie ist echt parallel.',
    "besonders('z4')", werte=dict(s=['-4', 's'], vec_r=vr('z4'))),
 ]),

 dict(id='k5', kompetenz='4.3d-1', stufe='kern', titel='Andere Angaben', rechner=False, lernen='p18', lang=True, terme=False,
  auftrag=r'Gib eine Gleichung der Ebene \(E\) an.' + VIELE, teile=[
  t(rf'\(E\) enthält den Punkt \(P(5 \mid 0 \mid -2)\) und die Gerade \(g\) mit \({ge("a5")}\).', r'\(\vec{r} = \v{2; -3; 1} + s\v{1; 4; 0} + t\v{3; 3; -3}\)',
    r'Der Stützpunkt \(A(2 \mid -3 \mid 1)\) und der Richtungsvektor von \(g\) gehören zur Ebene. Der zweite Spannvektor führt von \(A\) zu \(P\):\[ \vec{AP} = \v{5 - 2; 0 - (-3); -2 - 1} = \v{3; 3; -3} \]'
    r'Er ist kein Vielfaches des Richtungsvektors, \(P\) liegt also nicht auf \(g\).\[ \vec{r} = \v{2; -3; 1} + s\v{1; 4; 0} + t\v{3; 3; -3} \]' + ANDERE.strip(),
    'v(2, -3, 1) + s*v(1, 4, 0) + t*(v(5, 0, -2) - v(2, -3, 1))', werte={**pkt(A=(2, -3, 1), P=(5, 0, -2)), 'vec_r': ['v(2, -3, 1) + s*v(1, 4, 0) + t*v(3, 3, -3)', 'v(2, -3, 1) + r*v(1, 4, 0)']}),
  t(rf'\(E\) geht durch \(P(-1 \mid 6 \mid 3)\) und ist parallel zur Ebene \(F\) mit \({eb("parallel")}\).', r'\(\vec{r} = \v{-1; 6; 3} + s\v{2; 0; -5} + t\v{1; -3; 1}\)',
    r'Parallele Ebenen haben dieselben Richtungen. Die Spannvektoren von \(F\) darfst du übernehmen, nur der Stützpunkt ist neu.' + ANDERE,
    'v(-1, 6, 3) + s*v(2, 0, -5) + t*v(1, -3, 1)', werte={**pkt(P=(-1, 6, 3)), 'vec_r': ['v(-1, 6, 3) + s*v(2, 0, -5) + t*v(1, -3, 1)', 'v(4, 4, 1) + s*v(2, 0, -5) + t*v(1, -3, 1)']}),
  t(rf'\(E\) geht durch \(P(4 \mid 1 \mid -2)\) und \(Q(1 \mid 3 \mid 0)\) und ist parallel zur Geraden \(h\) mit \({ge("h5")}\).', r'\(\vec{r} = \v{4; 1; -2} + s\v{-3; 2; 2} + t\v{5; -1; 3}\)',
    r'Ein Spannvektor ist \(\vec{PQ} = \v{-3; 2; 2}\). Weil \(E\) parallel zu \(h\) ist, gehört auch der Richtungsvektor von \(h\) zu den Richtungen der Ebene. Die beiden Vektoren sind nicht kollinear. Der Stützpunkt von \(h\) spielt keine Rolle, denn \(h\) muss nicht in \(E\) liegen.' + ANDERE,
    'v(4, 1, -2) + s*(v(1, 3, 0) - v(4, 1, -2)) + t*v(5, -1, 3)', werte={**pkt(P=(4, 1, -2), Q=(1, 3, 0)), 'vec_r': ['v(4, 1, -2) + s*v(-3, 2, 2) + t*v(5, -1, 3)', 'v(0, 7, 7) + r*v(5, -1, 3)']}),
 ]),

 dict(id='k6', kompetenz='4.3d-1', stufe='kern', titel='Ebenen an der Pyramide', rechner=False, lernen='p18', bild=bild_pyramide(), lang=True, terme=False,
  auftrag=r'Eine Pyramide hat die Ecken \(A(6 \mid 0 \mid 0)\), \(B(6 \mid 8 \mid 0)\), \(C(0 \mid 8 \mid 0)\), \(D(0 \mid 0 \mid 0)\) und die Spitze \(S(3 \mid 4 \mid 7)\). Gib eine Gleichung der Ebene an.' + VIELE, teile=[
  t(r'Ebene, in der die Seitenfläche \(BCS\) liegt', r'\(\vec{r} = \v{6; 8; 0} + s\v{-6; 0; 0} + t\v{-3; -4; 7}\)',
    r'Stützpunkt \(B\), Spannvektoren zu \(C\) und \(S\):\[ \vec{BC} = \v{-6; 0; 0}, \quad \vec{BS} = \v{-3; -4; 7} \]\[ \vec{r} = \v{6; 8; 0} + s\v{-6; 0; 0} + t\v{-3; -4; 7} \]' + ANDERE.strip(),
    'ebene(v(6, 8, 0), v(0, 8, 0), v(3, 4, 7), s, t)', werte={**pkt(B=(6, 8, 0), C=(0, 8, 0), S=(3, 4, 7)), 'vec_r': 'v(6, 8, 0) + s*v(-6, 0, 0) + t*v(-3, -4, 7)'}),
  t(r'Ebene durch \(D\), die parallel zur Seitenfläche \(ABS\) verläuft', r'\(\vec{r} = s\v{0; 8; 0} + t\v{-3; 4; 7}\)',
    r'Die Richtungen kommen von der Seitenfläche \(ABS\):\[ \vec{AB} = \v{0; 8; 0}, \quad \vec{AS} = \v{-3; 4; 7} \]Der Stützpunkt \(D\) ist der Ursprung, sein Ortsvektor ist der Nullvektor und fällt weg:\[ \vec{r} = s\v{0; 8; 0} + t\v{-3; 4; 7} \]' + ANDERE.strip(),
    's*(v(6, 8, 0) - v(6, 0, 0)) + t*(v(3, 4, 7) - v(6, 0, 0))', werte={**pkt(A=(6, 0, 0), B=(6, 8, 0), S=(3, 4, 7)), 'vec_r': 's*v(0, 8, 0) + t*v(-3, 4, 7)'}),
 ]),

 # ══ 4.3d-2 Punktprobe: Kern ═══════════════════════════════════════════════════════════════════════
 dict(id='k7', kompetenz='4.3d-2', stufe='kern', titel='Liegt der Punkt in der Ebene?', rechner=False, lernen='p18', lang=True, terme=False,
  auftrag=rf'Gegeben ist die Ebene \[ E:\ {eb("probe")} \] ', teile=[
  t(r'Liegt \(P(1 \mid -2 \mid 3)\) in \(E\)? Wenn ja, gib \(s\) und \(t\) an.', r'Ja, mit \(s = 2\) und \(t = -1\)',
    r'Einsetzen gibt drei Gleichungen. Die dritte enthält nur \(s\):\[ -1 + 2s = 3 \]\[ s = 2 \]Zweite Gleichung:\[ 1 - s + t = -2 \]\[ t = -1 \]Test in der ersten Gleichung \(2 + s + 3t = 1\):\[ 2 + 2 + 3 \cdot (-1) = 1 \]Sie ist erfüllt, \(P\) liegt in \(E\).',
    "par('probe', v(1, -2, 3))", werte=dict(P='punkt(1, -2, 3)', s='2', t='-1')),
  t(r'Noah prüft den Punkt \(Q(7 \mid 5 \mid -3)\). Aus der ersten und der dritten Zeile findet er \(s = -1\) und \(t = 2\). Er sagt: «Es gibt Werte für \(s\) und \(t\), also liegt \(Q\) in \(E\).» Stimmt das? Begründe.', r'Nein, die zweite Zeile ist nicht erfüllt.',
    r'Noahs Werte stimmen:\[ -1 + 2 \cdot (-1) = -3 \]\[ 2 - 1 + 3 \cdot 2 = 7 \]Zwei Zeilen genügen aber nicht, denn aus zwei Gleichungen mit zwei Unbekannten findet man fast immer Werte. Erst die dritte Gleichung ist der Test. Hier ist es die zweite Zeile, dort müsste \(5\) herauskommen:\[ 1 - (-1) + 2 = 4 \neq 5 \]\(Q\) liegt nicht in \(E\).',
    "not inn('probe', v(7, 5, -3))", werte=dict(Q='punkt(7, 5, -3)', s='-1', t='2')),
  t(r'Für welchen Wert von \(k\) liegt \(R(k \mid 0 \mid 5)\) in \(E\)?', r'\(k = 11\)',
    r'Zwei Gleichungen legen \(s\) und \(t\) fest, die dritte liefert \(k\).\[ -1 + 2s = 5 \]\[ s = 3 \]\[ 1 - s + t = 0 \]\[ t = 2 \]Erste Gleichung:\[ k = 2 + s + 3t \]\[ k = 2 + 3 + 6 = 11 \]',
    "(11, inn('probe', v(11, 0, 5)))", werte=dict(R='punkt(11, 0, 5)', s='3', t='2', k='11')),
  t(r'Eine andere Ebene geht durch \(A(1 \mid 0 \mid 2)\), \(B(3 \mid 1 \mid 1)\) und \(C(0 \mid 4 \mid 3)\). Liegt auch \(D(4 \mid 6 \mid 1)\) in dieser Ebene?', r'Ja, denn \(\vec{AD} = 2\vec{AB} + \vec{AC}\).',
    r'\(D\) liegt in der Ebene, wenn sich \(\vec{AD}\) aus \(\vec{AB}\) und \(\vec{AC}\) kombinieren lässt:\[ \vec{AB} = \v{2; 1; -1}, \quad \vec{AC} = \v{-1; 4; 1} \]\[ \vec{AD} = \v{3; 6; -1} \]Ansatz \(\vec{AD} = s \cdot \vec{AB} + t \cdot \vec{AC}\):\[ 2s - t = 3 \]\[ s + 4t = 6 \]\[ -s + t = -1 \]'
    r'Die erste und die dritte Gleichung addiert geben \(s = 2\), dann ist \(t = 1\). Test in der zweiten: \(2 + 4 = 6\). Alle vier Punkte liegen in einer Ebene.',
    'v(4, 6, 1) - v(1, 0, 2)', werte={**pkt(A=(1, 0, 2), B=(3, 1, 1), C=(0, 4, 3), D=(4, 6, 1)), 's': '2', 't': '1'}),
 ]),

 # ══ 4.3d-3 Durchstosspunkt: Kern ══════════════════════════════════════════════════════════════════
 dict(id='k8', kompetenz='4.3d-3', stufe='kern', titel='Gerade und Koordinatenebene', rechner=True, lernen='p19', lang=True, terme=False,
  auftrag=r'Die Gerade \(g\) geht durch \(P(4 \mid 1 \mid 6)\) und \(Q(5 \mid 3 \mid 4)\).', teile=[
  t(r'In welchem Punkt \(S\) durchstösst \(g\) die \(xy\)-Ebene?', r'\(S(7 \mid 7 \mid 0)\)',
    r'Gleichung der Geraden mit \(\vec{PQ}\) als Richtungsvektor:\[ \vec{r} = \v{4; 1; 6} + r\v{1; 2; -2} \]In der \(xy\)-Ebene ist \(z = 0\):\[ 6 - 2r = 0 \]\[ r = 3 \]Einsetzen in die Geradengleichung gibt \(S(4 + 3 \mid 1 + 6 \mid 6 - 6)\), also \(S(7 \mid 7 \mid 0)\).',
    "punkt(*durch('boden', ((4, 1, 6), (1, 2, -2))))",
    werte={**pkt(P=(4, 1, 6), Q=(5, 3, 4), S=(7, 7, 0)), 'r': '3', 'z': '0', 'vec_r': 'v(7, 7, 0)'}),
  t(r'Unter welchem spitzen Winkel \(\varphi\) trifft \(g\) die \(xy\)-Ebene? Runde auf eine Dezimale.', r'\(\varphi \approx 41.8^\circ\)',
    r'Der Winkel zwischen einer Geraden und einer Ebene liegt zwischen der Geraden und ihrer senkrechten Projektion auf die Ebene, also ihrem Schatten bei senkrechtem Licht.<br>Schritt 1, Projektion: In der \(xy\)-Ebene ist \(z = 0\). Aus der Richtung \(\v{1; 2; -2}\) wird darum \(\v{1; 2; 0}\).' + bild_spurpunkt()
    + r'Schritt 2, rechtwinkliges Dreieck: Ein Schritt \(\v{1; 2; -2}\) auf \(g\) bringt dich in der Ebene um \(\sqrt{1^2 + 2^2} = \sqrt{5}\) weiter und um \(2\) nach unten. Das sind die beiden Katheten.<br>Schritt 3, Winkel: Die Höhe liegt \(\varphi\) gegenüber.\[ \tan\varphi = \frac{2}{\sqrt{5}} \][[tan⁻¹(2÷√(5))|41.8103149]]\[ \varphi \approx 41.8^\circ \]Dasselbe gibt die Winkelformel mit dem Skalarprodukt für \(\v{1; 2; -2}\) und \(\v{1; 2; 0}\).',
    'winkel(v(1, 2, -2), v(1, 2, 0))', werte=dict(varphi='atan(2 / sqrt(5))')),
 ]),

 dict(id='k9', kompetenz='4.3d-3', stufe='kern', titel='Treffpunkt gesucht', rechner=False, lernen='p19', lang=True, terme=False,
  auftrag=r'Berechne den Punkt \(D\), in dem die Gerade \(g\) die Ebene \(E\) durchstösst. Kontrolliere ihn mit der Ebenengleichung.', teile=[
  t(rf'\(E\): \({eb("d2")}\)<br><span style="display:inline-block;margin-top:0.7em">\(g\): \({ge("d2")}\)</span>', r'\(D(2 \mid 0 \mid -1)\)',
    r'Gleichsetzen:\[ 1 + 2s + t = 5 + 3r \]\[ -2 + s - t = 1 + r \]\[ s + 2t = -3 - 2r \]Die ersten beiden Zeilen addieren, damit \(t\) wegfällt:\[ -1 + 3s = 6 + 4r \]Das Doppelte der zweiten Zeile zur dritten addieren:\[ -4 + 3s = -1 \]\[ s = 1 \]Damit ist \(-1 + 3 = 6 + 4r\), also \(r = -1\). Die zweite Zeile gibt \(t = -1\).<br>'
    r'\(r = -1\) in \(g\) einsetzen: \(D(5 - 3 \mid 1 - 1 \mid -3 + 2)\), also \(D(2 \mid 0 \mid -1)\).<br>Kontrolle in \(E\):\[ \v{1; -2; 0} + \v{2; 1; 1} - \v{1; -1; 2} = \v{2; 0; -1} \]',
    "punkt(*durch('d2', 'd2'))", werte=dict(r='-1', s='1', t='-1', D='punkt(2, 0, -1)', vec_r='v(2, 0, -1)')),
  t(r'\(E\) geht durch \(A(2 \mid -1 \mid 0)\), \(B(3 \mid 2 \mid 1)\) und \(C(2 \mid 0 \mid 2)\), \(g\) durch \(P(1 \mid 1 \mid 3)\) und \(Q(2 \mid 2 \mid 2)\).', r'\(D(4 \mid 4 \mid 0)\)',
    r'Zuerst brauchst du beide Gleichungen. Für \(E\) mit \(\vec{AB}\) und \(\vec{AC}\), für \(g\) mit \(\vec{PQ}\):\[ \vec{r} = \v{2; -1; 0} + s\v{1; 3; 1} + t\v{0; 1; 2} \]\[ \vec{r} = \v{1; 1; 3} + r\v{1; 1; -1} \]Gleichsetzen:\[ 2 + s = 1 + r \]\[ -1 + 3s + t = 1 + r \]\[ s + 2t = 3 - r \]'
    r'Aus der ersten Zeile folgt \(s = r - 1\). In die dritte eingesetzt:\[ r - 1 + 2t = 3 - r \]\[ t = 2 - r \]Beides in die zweite einsetzen:\[ -1 + 3(r - 1) + 2 - r = 1 + r \]\[ 2r - 2 = 1 + r \]\[ r = 3 \]In die Geradengleichung einsetzen: \(D(1 + 3 \mid 1 + 3 \mid 3 - 3)\), also \(D(4 \mid 4 \mid 0)\).<br>'
    r'Kontrolle in \(E\) mit \(s = 2\) und \(t = -1\):\[ \v{2; -1; 0} + 2 \cdot \v{1; 3; 1} - \v{0; 1; 2} = \v{4; 4; 0} \]' + bild_durchstoss(),
    "punkt(*durch('d1', 'd1'))", werte={**pkt(A=(2, -1, 0), B=(3, 2, 1), C=(2, 0, 2), P=(1, 1, 3), Q=(2, 2, 2)), 'r': '3', 's': '2', 't': '-1', 'D': 'punkt(4, 4, 0)', 'vec_r': 'v(4, 4, 0)'}),
 ]),

 dict(id='k10', kompetenz='4.3d-3', stufe='kern', titel='Ebene und Achsen', rechner=False, lernen='p19', lang=True, terme=False,
  auftrag=rf'Gegeben ist die Ebene \[ E:\ {eb("achsen")} \]', teile=[
  t(r'In welchem Punkt \(X\) schneidet \(E\) die \(x\)-Achse?', r'\(X(6 \mid 0 \mid 0)\)',
    r'Auf der \(x\)-Achse ist \(y = 0\) und \(z = 0\):\[ 4 - s = 0 \]\[ s = 4 \]\[ -2 - 2t = 0 \]\[ t = -1 \]In die erste Zeile einsetzen:\[ x = 1 + 2 \cdot 4 + 3 \cdot (-1) = 6 \]',
    "punkt(*ort('achsen', 4, -1))", werte=dict(X='punkt(6, 0, 0)', s='4', t='-1', x='6', y='0', z='0')),
  t(r'\(E\) schneidet die \(xy\)-Ebene in einer Geraden \(g\). Gib eine Gleichung von \(g\) an.', r'\(\vec{r} = \v{-2; 4; 0} + s\v{2; -1; 0}\)',
    r'In der \(xy\)-Ebene ist \(z = 0\):\[ -2 - 2t = 0 \]\[ t = -1 \]\(s\) bleibt frei. Mit \(t = -1\) wird aus der Ebenengleichung eine Geradengleichung:\[ \vec{r} = \v{1; 4; -2} + s\v{2; -1; 0} - \v{3; 0; -2} \]\[ \vec{r} = \v{-2; 4; 0} + s\v{2; -1; 0} \]'
    + bild_spurdreieck() + r'Die Gerade geht durch \(X\) aus a), dort ist \(s = 4\). Die Schnittpunkte mit der \(y\)-Achse bei \(3\) und mit der \(z\)-Achse bei \(4\) findest du wie in a).' + GERADE,
    "(v(-2, 4, 0) + s*v(2, -1, 0), inn('achsen', v(-2, 4, 0)), inn('achsen', v(0, 3, 0)))", werte=dict(t='-1', z='0', s=['s', '4'], vec_r='v(-2, 4, 0) + s*v(2, -1, 0)')),
 ]),

 # ══ 4.3d-4 Gegenseitige Lage: Kern ════════════════════════════════════════════════════════════════
 dict(id='k11', kompetenz='4.3d-4', stufe='kern', titel='Aussagen über Lagen', rechner=False, lernen='u19',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Haben eine Gerade und eine Ebene zwei Punkte gemeinsam, so liegt die Gerade in der Ebene.', 'Richtig',
    r'\(P\) und \(Q\) sind die beiden gemeinsamen Punkte. Der Vektor \(\vec{PQ}\) verbindet zwei Punkte der Ebene, er lässt sich also aus den Spannvektoren kombinieren. Von \(P\) aus erreichst du mit Vielfachen davon jeden Punkt der Geraden und verlässt die Ebene nie.', 'True'),
  t(r'Ist der Richtungsvektor von \(g\) weder ein Vielfaches von \(\vec{u}\) noch von \(\vec{v}\), so schneidet \(g\) die Ebene mit den Spannvektoren \(\vec{u}\) und \(\vec{v}\).', 'Falsch',
    r'Der Richtungsvektor kann auch eine Summe sein, zum Beispiel \(\vec{u} + \vec{v}\). Dann ist \(g\) parallel zur Ebene oder liegt in ihr. Entscheidend ist, ob er sich aus \(\vec{u}\) und \(\vec{v}\) kombinieren lässt.',
    "lage_ge('d2', ((9, 9, 9), (3, 0, 3))) == LAGE_G0"),
 ]),

 dict(id='k12', kompetenz='4.3d-4', stufe='kern', titel='Zuordnen: Gerade und Ebene', rechner=False, lernen='p19', auswahl=LAGE_G,
  auftrag=rf'Wie liegt die Gerade \(g\) zur Ebene \(E\)? Jede Antwort kann mehrmals vorkommen. \[ E:\ {eb("lage")} \]', teile=[
  t(r'\(g\) geht durch \(P(2 \mid 0 \mid 0)\) und \(Q(3 \mid 2 \mid 1)\).', LAGE_G[1],
    r'Richtungsvektor ist \(\vec{PQ} = \v{1; 2; 1}\). Er lässt sich kombinieren:\[ \v{1; 2; 1} = \v{1; -1; 0} + \v{0; 3; 1} \]Die Gerade ist also parallel zu \(E\) oder liegt darin. Punktprobe mit \(P\): Die erste Zeile gibt \(s = 1\), die dritte \(t = -2\). Test in der zweiten: \(-1 + 3 \cdot (-2) = -7 \neq 0\). \(P\) liegt nicht in \(E\).<br>'
    r'Gleichsetzen führt zum selben Ergebnis: Es bleibt ein Widerspruch, also gibt es keine Lösung.',
    "lage_ge('lage', 'l1')", werte={**pkt(P=(2, 0, 0), Q=(3, 2, 1)), 's': '1', 't': '-2'}),
  t(rf'\(g\): \({ge("l2")}\)', LAGE_G[0],
    r'Lässt sich \(\v{1; 1; 1}\) aus den Spannvektoren kombinieren? Die erste Zeile verlangt \(s = 1\), die dritte \(t = 1\). In der zweiten entsteht \(-1 + 3 = 2 \neq 1\). Die Richtung kommt in der Ebene nicht vor, also schneidet \(g\) die Ebene in einem Punkt. Gleichsetzen gäbe genau eine Lösung.',
    "lage_ge('lage', 'l2')", werte=dict(vec_r=vr('l2'), s='1', t='1')),
  t(r'\(g\) geht durch \(P(3 \mid 1 \mid 3)\) und \(Q(5 \mid 2 \mid 4)\).', LAGE_G[2],
    r'Punktprobe mit \(P\): Die erste Zeile \(1 + s = 3\) gibt \(s = 2\), die dritte \(2 + t = 3\) gibt \(t = 1\). Test in der zweiten: \(-2 + 3 = 1\). \(P\) liegt in \(E\).<br>Punktprobe mit \(Q\): Aus \(1 + s = 5\) folgt \(s = 4\), aus \(2 + t = 4\) folgt \(t = 2\). Test: \(-4 + 6 = 2\). Auch \(Q\) liegt in \(E\).<br>'
    r'Mit zwei Punkten liegt die ganze Gerade in \(E\). Gleichsetzen gäbe unendlich viele Lösungen.',
    "lage_ge('lage', 'l3')", werte={**pkt(P=(3, 1, 3), Q=(5, 2, 4)), 's': ['2', '4'], 't': ['1', '2']}),
 ]),

 dict(id='k13', kompetenz='4.3d-4', stufe='kern', titel='Zuordnen: Zwei Ebenen', rechner=False, lernen='e19', auswahl=LAGE_E,
  auftrag=rf'Wie liegt die Ebene \(F\) zur Ebene \(E\)? Jede Antwort kann mehrmals vorkommen. \[ E:\ {eb("e")} \]', teile=[
  t(r'\(F\) geht durch \(P(4 \mid 1 \mid 1)\), \(Q(9 \mid 3 \mid -1)\) und \(R(3 \mid 3 \mid 2)\).', LAGE_E[2],
    r'Mach mit allen drei Punkten die Punktprobe in \(E\). Die zweite Zeile \(-1 + 2s\) liefert \(s\), die dritte \(2 - t\) liefert \(t\), die erste \(1 + s + 2t\) ist der Test.<br>\(P\): \(s = 1\), \(t = 1\), Test \(1 + 1 + 2 = 4\)<br>\(Q\): \(s = 2\), \(t = 3\), Test \(1 + 2 + 6 = 9\)<br>\(R\): \(s = 2\), \(t = 0\), Test \(1 + 2 + 0 = 3\)<br>'
    r'Alle drei Punkte liegen in \(E\). Sie liegen nicht auf einer Geraden, denn \(\vec{PQ} = \v{5; 2; -2}\) und \(\vec{PR} = \v{-1; 2; 1}\) sind nicht kollinear. Drei solche Punkte legen eine einzige Ebene fest.',
    "lage_ee('e', 'f1')", werte={**pkt(P=(4, 1, 1), Q=(9, 3, -1), R=(3, 3, 2)), 's': ['1', '2'], 't': ['1', '3', '0']}),
  t(rf'\(F\): \({eb("f2", "p", "q")}\)', LAGE_E[1],
    r'\[ \v{2; 4; 0} = 2 \cdot \v{1; 2; 0} \]\[ \v{4; 4; -1} = 2 \cdot \v{1; 2; 0} + \v{2; 0; -1} \]Beide Spannvektoren von \(F\) lassen sich aus denen von \(E\) kombinieren, die Ebenen sind parallel oder identisch. Punktprobe mit \((2 \mid -1 \mid 1)\): Aus \(-1 + 2s = -1\) folgt \(s = 0\), aus \(2 - t = 1\) folgt \(t = 1\). '
    r'Test in der ersten Zeile: \(1 + 0 + 2 = 3 \neq 2\). Der Punkt liegt nicht in \(E\).',
    "lage_ee('e', 'f2')", werte=dict(vec_r=vr('f2', 'p', 'q'), s='0', t='1')),
  t(rf'\(F\): \({eb("f3", "p", "q")}\)', LAGE_E[0],
    r'Lässt sich der erste Spannvektor \(\v{1; -2; 0}\) aus denen von \(E\) kombinieren? Die dritte Zeile verlangt \(t = 0\), die zweite \(s = -1\). In der ersten entsteht dann \(-1 + 2 \cdot 0 = -1 \neq 1\). Er lässt sich nicht kombinieren. Damit ist \(F\) nicht parallel zu \(E\), den zweiten Spannvektor brauchst du nicht mehr zu prüfen.',
    "lage_ee('e', 'f3')", werte=dict(vec_r=vr('f3', 'p', 'q'), s='-1', t='0')),
 ]),

 dict(id='k14', kompetenz='4.3d-4', stufe='kern', titel='Senkrecht zur Ebene', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag=rf'Eine Gerade steht senkrecht auf einer Ebene, wenn ihr Richtungsvektor senkrecht zu beiden Spannvektoren ist. Die Gerade \(g\) geht durch \(P(3 \mid 1 \mid 7)\) und steht senkrecht auf \[ E:\ {eb("lot")} \]', teile=[
  t(r'Der Vektor \(\vec{n} = \v{2; a; b}\) ist ein Richtungsvektor von \(g\). Bestimme \(a\) und \(b\).', r'\(a = -1\), \(b = 6\)',
    r'Beide Skalarprodukte müssen \(0\) sein. Mit dem ersten Spannvektor:\[ 2 \cdot 1 + a \cdot 2 + b \cdot 0 = 0 \]\[ a = -1 \]Mit dem zweiten:\[ 2 \cdot 3 + a \cdot 0 + b \cdot (-1) = 0 \]\[ b = 6 \]',
    "(senkrecht('lot', 2)[1], senkrecht('lot', 2)[2])", werte=dict(a='-1', b='6', vec_n='v(2, -1, 6)')),
  t(r'In welchem Punkt \(F\) durchstösst \(g\) die Ebene \(E\)?', r'\(F(1 \mid 2 \mid 1)\)',
    r'Gleichung der Geraden:\[ \vec{r} = \v{3; 1; 7} + r\v{2; -1; 6} \]Gleichsetzen mit \(E\):\[ s + 3t = 3 + 2r \]\[ 2s = 1 - r \]\[ 1 - t = 7 + 6r \]Aus der zweiten Zeile folgt \(r = 1 - 2s\), aus der dritten \(t = -6 - 6r = 12s - 12\). In die erste einsetzen:\[ s + 36s - 36 = 3 + 2 - 4s \]\[ 41s = 41 \]\[ s = 1 \]'
    r'Also \(r = -1\) und \(t = 0\). Einsetzen in die Geradengleichung: \(F(3 - 2 \mid 1 + 1 \mid 7 - 6)\), also \(F(1 \mid 2 \mid 1)\).',
    "punkt(*lotfuss(v(3, 1, 7), 'lot'))", werte=dict(r='-1', s='1', t='0', F='punkt(1, 2, 1)', vec_r='v(1, 2, 1)')),
  t(r'Eine Pyramide hat die Grundfläche \(ABC\) mit \(A(4 \mid 1 \mid -2)\), \(B(6 \mid 0 \mid -2)\) und \(C(4 \mid 4 \mid -5)\). Die Spitze \(S\) liegt senkrecht über oder unter \(A\), die Höhe ist \(9\). Bestimme alle möglichen Punkte \(S\).', r'\(S_1(7 \mid 7 \mid 4)\) und \(S_2(1 \mid -5 \mid -8)\)',
    r'Schritt 1, Richtung der Höhe: \(\vec{n} = \v{1; b; c}\) muss senkrecht zu zwei Kanten der Grundfläche sein. Die Länge ist noch frei, darum darf die erste Komponente \(1\) sein.\[ \vec{AB} = \v{2; -1; 0}, \quad \vec{AC} = \v{0; 3; -3} \]\[ 2 - b = 0 \]\[ b = 2 \]\[ 3b - 3c = 0 \]\[ c = 2 \]Schritt 2, Länge:\[ |\vec{n}| = \sqrt{1 + 4 + 4} = 3 \]Für die Höhe \(9\) brauchst du das Dreifache:\[ 3 \cdot \v{1; 2; 2} = \v{3; 6; 6} \]'
    r'Schritt 3, von \(A\) aus in beide Richtungen: \(S_1(4 + 3 \mid 1 + 6 \mid -2 + 6)\) und \(S_2(4 - 3 \mid 1 - 6 \mid -2 - 6)\).',
    '(punkt(*spitzen(v(4, 1, -2), v(6, 0, -2), v(4, 4, -5), 9)[0]), punkt(*spitzen(v(4, 1, -2), v(6, 0, -2), v(4, 4, -5), 9)[1]))',
    werte={**pkt(A=(4, 1, -2), B=(6, 0, -2), C=(4, 4, -5)), 'b': '2', 'c': '2', 'vec_n': 'v(1, 2, 2)', 'S_1': 'punkt(7, 7, 4)', 'S_2': 'punkt(1, -5, -8)'}),
 ]),

 dict(id='k15', kompetenz='4.3d-4', stufe='kern', titel='Pyramide über einem Dreieck', rechner=False, lernen='p9', bild=bild_spitze(), lang=True, terme=False,
  auftrag=r'Eine Pyramide hat die Grundfläche \(ABC\) mit \(A(5 \mid 4 \mid 1)\), \(B(7 \mid 2 \mid 2)\) und \(C(6 \mid 6 \mid 3)\). Die Spitze ist \(S(1 \mid 2 \mid 5)\). Eine Einheit ist 1 cm.', teile=[
  t(r'Weise nach, dass die Kante \(AS\) senkrecht auf der Grundfläche steht.', r'\(\vec{AS} \cdot \vec{AB} = 0\) und \(\vec{AS} \cdot \vec{AC} = 0\)',
    r'\[ \vec{AB} = \v{2; -2; 1}, \quad \vec{AC} = \v{1; 2; 2} \]\[ \vec{AS} = \v{-4; -2; 4} \]\[ \vec{AS} \cdot \vec{AB} = -8 + 4 + 4 = 0 \]\[ \vec{AS} \cdot \vec{AC} = -4 - 4 + 8 = 0 \]\(\vec{AS}\) ist senkrecht zu zwei nicht kollinearen Richtungen der Grundfläche, also senkrecht zur ganzen Ebene. Ein einziges Skalarprodukt würde nicht genügen.',
    '(0, 0, skalar(v(1, 2, 5) - v(5, 4, 1), v(2, -2, 1)) == 0, skalar(v(1, 2, 5) - v(5, 4, 1), v(1, 2, 2)) == 0)', werte=pkt(A=(5, 4, 1), B=(7, 2, 2), C=(6, 6, 3), S=(1, 2, 5))),
  t(r'Berechne das Volumen der Pyramide.', r'\(9\,\text{cm}^3\)',
    r'Die Kante \(AS\) ist die Höhe:\[ |\vec{AS}| = \sqrt{16 + 4 + 16} = 6 \]Grundfläche: \(\vec{AB} \cdot \vec{AC} = 2 - 4 + 2 = 0\), das Dreieck hat bei \(A\) einen rechten Winkel. Die Katheten sind gleich lang:\[ |\vec{AB}| = |\vec{AC}| = 3 \]\[ V = \frac{1}{3} \cdot \frac{3 \cdot 3}{2} \cdot 6 = 9 \]',
    'dreieck(v(5, 4, 1), v(7, 2, 2), v(6, 6, 3)) * norm(v(-4, -2, 4)) / 3', werte={**pkt(A=(5, 4, 1), B=(7, 2, 2), C=(6, 6, 3), S=(1, 2, 5)), 'V': '9'}),
 ]),

 # ══ 4.3d-5 Flächen modellieren: Kern ══════════════════════════════════════════════════════════════
 dict(id='k16', kompetenz='4.3d-5', stufe='kern', titel='Dach mit zwei Neigungen', rechner=True, lernen='m18', bild=bild_haus(), lang=True, terme=False,
  auftrag=r'Das Haus ist in Metern vermessen: \(E(6 \mid 0 \mid 4)\), \(F(6 \mid 9 \mid 4)\), \(I(2 \mid 0 \mid 6)\), \(J(2 \mid 9 \mid 6)\) und \(G(0 \mid 9 \mid 4)\). Die \(z\)-Achse zeigt nach oben.', teile=[
  t(r'Beschreibe die rechteckige Dachfläche \(EFJI\) mit dem Stützpunkt \(E\) und zwei Dachkanten als Spannvektoren. Gib auch an, welche Werte \(s\) und \(t\) annehmen.', r'\(\vec{r} = \v{6; 0; 4} + s\v{0; 9; 0} + t\v{-4; 0; 2}\) mit \(0 \leq s \leq 1\) und \(0 \leq t \leq 1\)',
    r'Von \(E\) führt eine Kante waagrecht zu \(F\), die andere die Schräge hinauf zu \(I\):\[ \vec{EF} = \v{0; 9; 0}, \quad \vec{EI} = \v{-4; 0; 2} \]\[ \vec{r} = \v{6; 0; 4} + s\v{0; 9; 0} + t\v{-4; 0; 2} \]Das Dach endet bei \(F\) und bei \(I\). Darum laufen beide Parameter nur von \(0\) bis \(1\). Hast du \(s\) und \(t\) vertauscht, ist das auch richtig.',
    '(ebene(v(6, 0, 4), v(6, 9, 4), v(2, 0, 6), s, t), None, None)', bedingung='s <= 1 and t <= 1',
    werte={**pkt(E=(6, 0, 4), F=(6, 9, 4), I=(2, 0, 6)), 'vec_r': 'v(6, 0, 4) + s*v(0, 9, 0) + t*v(-4, 0, 2)'}, platz=15),
  t(r'Wie hoch liegt das Dach über dem Grundrisspunkt \((3 \mid 5)\)?', r'\(5.5\,\text{m}\)',
    r'Mit \(x = 3\) liegt der Punkt zwischen First (\(x = 2\)) und Dachkante (\(x = 6\)), also unter der Fläche \(EFJI\). Erste Zeile:\[ 6 - 4t = 3 \]\[ t = 0.75 \]Dritte Zeile:\[ z = 4 + 2 \cdot 0.75 = 5.5 \]Die zweite Zeile gibt \(s = \frac{5}{9}\). Auf die Höhe hat das keinen Einfluss.',
    'rst("dach", ((3, 5, 0), (0, 0, 1)))[0]', werte=dict(x=['3', '2', '6'], t='0.75', z='5.5', s='5/9'), platz=14),
  t(r'Welchen Winkel \(\varphi\) schliessen die beiden Dachflächen am First im Innern des Hauses ein? Gib zwei geeignete Vektoren an und runde auf eine Dezimale.', r'\(\vec{a} = \v{4; 0; -2}\), \(\vec{b} = \v{-2; 0; -2}\), \(\varphi \approx 108.4^\circ\)',
    r'Schritt 1, Schnittgerade: Die beiden Dachflächen treffen sich im First \(IJ\).<br>Schritt 2, Schenkel: Den Winkel zwischen zwei Ebenen misst du senkrecht zur Schnittgeraden. In jeder Fläche brauchst du also einen Vektor senkrecht zum First. \(\vec{IJ} = \v{0; 9; 0}\) hat nur eine \(y\)-Komponente, die Giebelkanten von \(J\) aus haben keine. Sie sind darum senkrecht zum First:' + bild_giebel()
    + r'\[ \vec{a} = \vec{JF} = \v{4; 0; -2} \]\[ \vec{b} = \vec{JG} = \v{-2; 0; -2} \]Schritt 3, Winkelformel mit dem Skalarprodukt:\[ \cos\varphi = \frac{\vec{a} \cdot \vec{b}}{|\vec{a}| \cdot |\vec{b}|} = \frac{-8 + 4}{\sqrt{20} \cdot \sqrt{8}} \][[cos⁻¹(-4÷(√(20)×√(8)))|108.4349488]]\[ \varphi \approx 108.4^\circ \]Der Winkel ist stumpf, weil du ihn im Haus misst. Positive Vielfache der beiden Vektoren sind auch richtig.',
    '(v(6, 9, 4) - v(2, 9, 6), v(0, 9, 4) - v(2, 9, 6), winkel(v(4, 0, -2), v(-2, 0, -2)))', werte={**pkt(I=(2, 0, 6), J=(2, 9, 6), F=(6, 9, 4), G=(0, 9, 4)), 'vec_a': 'v(4, 0, -2)', 'vec_b': 'v(-2, 0, -2)', 'varphi': 'acos(-4 / sqrt(160))'}, platz=28),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.3d-1', stufe='vertiefung', titel='Dieselbe Ebene, andere Gleichung', rechner=False, lernen='p18', lang=True, terme=False,
  auftrag=rf'Gegeben ist die Ebene \[ E:\ {eb("gleich")} \]', teile=[
  t(r'Bestimme \(c\) und \(k\) so, dass \(\vec{r} = \v{c; 3; 0} + p\v{3; k; 5} + q\v{0; 1; -2}\) dieselbe Ebene beschreibt.', r'\(c = 5\), \(k = 8\)',
    r'Der neue Stützpunkt muss in \(E\) liegen. Zweite und dritte Zeile der Punktprobe:\[ 2s + t = 3 \]\[ -1 + 3s - 2t = 0 \]Das Doppelte der ersten zur zweiten addiert gibt \(7s - 1 = 6\), also \(s = 1\) und \(t = 1\). Erste Zeile:\[ c = 4 + s = 5 \]'
    r'Der neue Spannvektor muss sich aus den alten kombinieren lassen, mit den Faktoren \(m\) und \(n\). Die erste Zeile gibt \(m = 3\), die dritte:\[ 3m - 2n = 5 \]\[ n = 2 \]Zweite Zeile:\[ k = 2m + n = 8 \]',
    "(5, 8, inn('gleich', v(5, 3, 0)), zerlegbar(v(3, 8, 5), v(1, 2, 3), v(0, 1, -2)))", werte=dict(s='1', t='1', m='3', n='2', c='5', k='8', vec_r='v(5, 3, 0) + p*v(3, 8, 5) + q*v(0, 1, -2)')),
 ]),

 dict(id='v2', kompetenz='4.3d-1', stufe='vertiefung', titel='Zwei Geraden, eine Ebene?', rechner=False, lernen='p18', lang=True, terme=False,
  auftrag=rf'Gibt es eine Ebene, in der beide Geraden liegen? Wenn ja, gib eine Gleichung an. \[ g:\ {ge("v2")} \]', teile=[
  t(rf'\(h\): \({ge("v2c", "q")}\)', r'Ja, zum Beispiel \(\vec{r} = \v{1; 2; 0} + s\v{2; -1; 1} + t\v{0; 1; 2}\)',
    r'Die Richtungsvektoren sind nicht kollinear. Gleichsetzen: Aus \(1 + 2r = 3\) folgt \(r = 1\), aus \(2 - r = q\) folgt \(q = 1\). Test in der dritten Zeile, links \(g\), rechts \(h\):\[ 1 = -1 + 2 \cdot 1 \]Die Geraden schneiden sich in \((3 \mid 1 \mid 1)\). Beide Richtungsvektoren gehören zur Ebene und sind gleich die Spannvektoren:'
    r'\[ \vec{r} = \v{1; 2; 0} + s\v{2; -1; 1} + t\v{0; 1; 2} \]' + ANDERE.strip(),
    "(v(1, 2, 0) + s*v(2, -1, 1) + t*v(0, 1, 2), lage_gg('v2', 'v2c') == 'schneidend')",
    werte={'r': '1', 'q': ['1', 'q'], 'vec_r': ['v(1, 2, 0) + s*v(2, -1, 1) + t*v(0, 1, 2)', 'v(3, 0, -1) + q*v(0, 1, 2)']}),
  t(rf'\(h\): \({ge("v2a", "q")}\)', r'Ja, zum Beispiel \(\vec{r} = \v{1; 2; 0} + s\v{2; -1; 1} + t\v{3; -2; 1}\)',
    r'\(\v{-4; 2; -2} = -2 \cdot \v{2; -1; 1}\), die Geraden sind parallel oder identisch. Der Vektor vom Stützpunkt \(A(1 \mid 2 \mid 0)\) von \(g\) zum Stützpunkt \(B(4 \mid 0 \mid 1)\) von \(h\) ist\[ \vec{AB} = \v{3; -2; 1} \]Er ist kein Vielfaches der Richtung, also sind die Geraden echt parallel. Sie legen genau eine Ebene fest.'
    r' Die beiden Richtungsvektoren taugen nicht als Spannvektoren, denn sie sind kollinear. Nimm einen davon und \(\vec{AB}\):\[ \vec{r} = \v{1; 2; 0} + s\v{2; -1; 1} + t\v{3; -2; 1} \]' + ANDERE.strip(),
    "(v(1, 2, 0) + s*v(2, -1, 1) + t*(v(4, 0, 1) - v(1, 2, 0)), lage_gg('v2', 'v2a') == 'echt parallel')",
    werte={**pkt(A=(1, 2, 0), B=(4, 0, 1)), 'vec_r': ['v(1, 2, 0) + s*v(2, -1, 1) + t*v(3, -2, 1)', 'v(4, 0, 1) + q*v(-4, 2, -2)']}),
  t(rf'\(h\): \({ge("v2b", "q")}\)', r'Nein, die Geraden sind windschief.',
    r'Die Richtungsvektoren sind nicht kollinear. Eine gemeinsame Ebene gibt es dann nur, wenn sich die Geraden schneiden. Gleichsetzen, zuerst die zweite Zeile, dann die erste:\[ 2 - r = 3 \]\[ r = -1 \]\[ 1 + 2r = 3 + q \]\[ q = -4 \]Test in der dritten Zeile, links \(g\), rechts \(h\):\[ -1 \neq 2 \cdot (-4) \]Es gibt keinen Schnittpunkt, die Geraden sind windschief.',
    "lage_gg('v2', 'v2b') == 'windschief'", werte=dict(r='-1', q=['-4', 'q'], vec_r='v(3, 3, 0) + q*v(1, 0, 2)')),
 ]),

 dict(id='v3', kompetenz='4.3d-4', stufe='vertiefung', titel='Schnitt zweier Ebenen', rechner=False, lernen='e19', lang=True, terme=False,
  auftrag=rf'Gegeben ist die Ebene \[ E:\ {eb("s1")} \]', teile=[
  t(rf'Bestimme eine Gleichung der Schnittgeraden \(g\) von \(E\) mit der Ebene \(F\): \({eb("s2", "p", "q")}\). Setze dazu die beiden Gleichungen gleich und suche eine Beziehung zwischen \(p\) und \(q\).', r'\(\vec{r} = \v{4; 3; 2} + q\v{1; 2; 1}\)',
    r'Schritt 1, gleichsetzen: Ein gemeinsamer Punkt erfüllt beide Gleichungen. Das gibt drei Zeilen mit vier Unbekannten:\[ 1 + s = 3 + p \]\[ s + t = 2 + p + q \]\[ 2 + t = 2p - q \]Hier bleibt eine Unbekannte frei, darum ist die Lösung eine Gerade.<br>Schritt 2, \(s\) und \(t\) loswerden: Die erste Zeile gibt \(s = 2 + p\), die dritte \(t = 2p - q - 2\). In die zweite einsetzen:'
    r'\[ 2 + p + 2p - q - 2 = 2 + p + q \]\[ 2p = 2 + 2q \]\[ p = 1 + q \]Nur die Punkte von \(F\) mit \(p = 1 + q\) liegen auch in \(E\).<br>Schritt 3, in \(F\) einsetzen:\[ \vec{r} = \v{3; 2; 0} + (1 + q)\v{1; 1; 2} + q\v{0; 1; -1} \]Den festen Teil und den Teil mit \(q\) je zusammenfassen:\[ \v{3; 2; 0} + \v{1; 1; 2} = \v{4; 3; 2} \]\[ \v{1; 1; 2} + \v{0; 1; -1} = \v{1; 2; 1} \]'
    r'\[ \vec{r} = \v{4; 3; 2} + q\v{1; 2; 1} \]' + bild_zwei() + GERADE.strip(),
    "(v(4, 3, 2) + q*v(1, 2, 1), gemeinsam('s1', 's2', v(4, 3, 2), v(1, 2, 1)))", werte=dict(p='1 + q', s='3 + q', t='q', vec_r='v(4, 3, 2) + q*v(1, 2, 1)')),
  t(r'Eine Ebene \(H\) hat die Gleichung \(\vec{r} = \v{0; 0; 5} + p\v{1; 3; 2} + q\v{2; k; -1}\). Für welches \(k\) hat \(H\) keinen Punkt mit \(E\) gemeinsam?', r'\(k = 1\)',
    r'Beide Spannvektoren von \(H\) müssen sich aus denen von \(E\) kombinieren lassen. Beim ersten stimmt es: \(\v{1; 3; 2} = \v{1; 1; 0} + 2 \cdot \v{0; 1; 1}\). Beim zweiten gibt die erste Zeile den Faktor \(2\), die dritte den Faktor \(-1\):\[ k = 2 \cdot 1 - 1 = 1 \]'
    r'Noch offen ist, ob die Ebenen echt parallel sind. Punktprobe mit \((0 \mid 0 \mid 5)\) in \(E\): Die erste Zeile gibt \(s = -1\), die dritte \(t = 3\). Test in der zweiten: \(-1 + 3 = 2 \neq 0\). Es gibt keinen gemeinsamen Punkt.',
    "(1, zerlegbar(v(2, 1, -1), v(1, 1, 0), v(0, 1, 1)), zerlegbar(v(1, 3, 2), v(1, 1, 0), v(0, 1, 1)), not inn('s1', v(0, 0, 5)))", werte=dict(s='-1', t='3', k='1', vec_r='v(0, 0, 5) + p*v(1, 3, 2) + q*v(2, 1, -1)')),
 ]),

 dict(id='v4', kompetenz='4.3d-3', stufe='vertiefung', titel='Kein Treffpunkt und kürzester Weg', rechner=False, lernen='p19', lang=True, terme=False,
  auftrag=r'Die beiden Teilaufgaben gehören nicht zusammen, jede hat ihre eigene Ebene.', teile=[
  t(rf'Gegeben ist \(E\) mit \({eb("kante")}\). Für welches \(k\) hat die Gerade durch \(P(0 \mid 5 \mid 0)\) und \(Q(4 \mid 6 \mid k)\) keinen Punkt mit \(E\) gemeinsam?', r'\(k = 2\)',
    r'Die Richtung \(\vec{PQ} = \v{4; 1; k}\) muss sich aus den Spannvektoren kombinieren lassen, mit den Faktoren \(m\) und \(n\):\[ 3m + n = 4 \]\[ m = 1 \]\[ 2n = k \]Also ist \(n = 1\) und \(k = 2\). Punktprobe mit \(P\): Aus der zweiten Zeile \(s = 5\), aus der dritten \(1 + 2t = 0\), also \(t = -\frac{1}{2}\). Test in der ersten: \(2 + 15 - \frac{1}{2} = 16.5 \neq 0\). '
    r'\(P\) liegt nicht in \(E\), die Gerade ist echt parallel.',
    "(2, lage_ge('kante', ((0, 5, 0), (4, 1, 2))) == LAGE_G1)", werte={**pkt(P=(0, 5, 0), Q=(4, 6, 2)), 'm': '1', 'n': '1', 'k': '2', 's': '5', 't': '-1/2', 'vec_r': 'v(2, 0, 1) + 5*v(3, 1, 0) - 0.5*v(1, 0, 2)'}),
  t(rf'Gegeben ist \(E\) mit \({eb("fuss")}\). Das Lot vom Punkt \(P(8 \mid -2 \mid 5)\) auf \(E\) trifft die Ebene in \(F\). Bestimme \(F\) und die Länge des Lots.', r'\(F(4 \mid 2 \mid 3)\), \(|\vec{PF}| = 6\)',
    r'Die Lotrichtung findest du wie in K14 a). Der Vektor \(\vec{n} = \v{a; b; c}\) ist senkrecht zu beiden Spannvektoren:\[ a + b = 0 \]\[ b + 2c = 0 \]Die Länge von \(\vec{n}\) darfst du wählen. Mit \(c = 1\) wird \(b = -2\) und \(a = 2\). Die Gerade durch \(P\) in dieser Richtung mit \(E\) gleichsetzen:\[ 3 + s = 8 + 2r \]\[ s + t = -2 - 2r \]\[ 1 + 2t = 5 + r \]'
    r'Aus der ersten Zeile folgt \(s = 5 + 2r\), aus der zweiten \(t = -7 - 4r\). In die dritte einsetzen:\[ 1 - 14 - 8r = 5 + r \]\[ r = -2 \]Einsetzen in die Geradengleichung: \(F(8 - 4 \mid -2 + 4 \mid 5 - 2)\), also \(F(4 \mid 2 \mid 3)\).\[ |\vec{PF}| = \sqrt{16 + 16 + 4} = 6 \]',
    "(punkt(*lotfuss(v(8, -2, 5), 'fuss')), norm(xyz(lotfuss(v(8, -2, 5), 'fuss')) - v(8, -2, 5)))",
    werte={**pkt(P=(8, -2, 5), F=(4, 2, 3)), 'a': '2', 'b': '-2', 'c': '1', 'vec_n': 'v(2, -2, 1)', 'r': '-2', 's': '1', 't': '1', 'vec_r': 'v(4, 2, 3)'}),
 ]),

 dict(id='v5', kompetenz='4.3d-5', stufe='vertiefung', titel='Stange und dreieckige Platte', rechner=False, lernen='m18', lang=True, terme=False,
  auftrag=r'Eine dünne dreieckige Platte hat die Ecken \(A(1 \mid 0 \mid 5)\), \(B(7 \mid 0 \mid 2)\) und \(C(1 \mid 8 \mid 3)\). Eine senkrechte Stange steht über dem angegebenen Punkt der \(xy\)-Ebene. Durchstösst sie die Platte? Wenn ja, auf welcher Höhe?', teile=[
  t(r'Stange über \((3 \mid 4)\)', r'Ja, auf der Höhe \(3\)',
    r'Ebene der Platte:\[ \vec{r} = \v{1; 0; 5} + s\v{6; 0; -3} + t\v{0; 8; -2} \]Die ersten beiden Zeilen legen die Parameter fest:\[ 1 + 6s = 3 \]\[ s = \frac{1}{3} \]\[ 8t = 4 \]\[ t = \frac{1}{2} \]Mit \(0 \leq s \leq 1\) und \(0 \leq t \leq 1\) wäre die Platte ein Parallelogramm. Beim Dreieck \(ABC\) kommt eine Bedingung dazu: Auf der Seite \(BC\) ist \(s + t = 1\), im Dreieck gilt \(s + t \leq 1\). '
    r'Hier ist \(\frac{1}{3} + \frac{1}{2} = \frac{5}{6} \leq 1\), die Stange trifft die Platte. Höhe:\[ z = 5 - 3 \cdot \frac{1}{3} - 2 \cdot \frac{1}{2} = 3 \]',
    "(rst('platte', ((3, 4, 0), (0, 0, 1)))[0], sum(rst('platte', ((3, 4, 0), (0, 0, 1)))[1:]) <= 1)",
    werte={'s': ['1/3', '1/4', 's'], 't': ['1/2', '3/4', 't'], 'z': '3', 'vec_r': 'v(1, 0, 5) + s*v(6, 0, -3) + t*v(0, 8, -2)'}),
  t(r'Stange über \((4 \mid 5)\)', r'Nein, sie verläuft neben der Platte.',
    r'\[ 1 + 6s = 4 \]\[ s = \frac{1}{2} \]\[ 8t = 5 \]\[ t = \frac{5}{8} \]Beide Werte liegen zwischen \(0\) und \(1\), aber ihre Summe ist zu gross: \(\frac{1}{2} + \frac{5}{8} = \frac{9}{8} \gt 1\). Die Stange durchstösst die Ebene ausserhalb des Dreiecks, jenseits der Seite \(BC\).' + bild_platte() + r'Grün ist die Stange aus a), sie trifft die Platte in \(T\). Orange ist die Stange aus b), sie geht vor der Platte vorbei.',
    "sum(rst('platte', ((4, 5, 0), (0, 0, 1)))[1:]) > 1", werte=dict(s='1/2', t='5/8')),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='4.3d-4', stufe='zusatz', titel='Zwei Schnitte durch den Würfel', rechner=True, lernen='e19', bild=bild_wuerfel(), lang=True, terme=False,
  auftrag=r'Ein Würfel hat die Kantenlänge 6 cm. \(D\) liegt im Ursprung, \(A\) auf der \(x\)-Achse, \(C\) auf der \(y\)-Achse und \(H\) auf der \(z\)-Achse. Eine Ebene geht durch \(B\), \(E\) und \(G\), eine zweite durch \(A\), \(F\) und \(H\).', teile=[
  t(r'Bestimme eine Gleichung der Schnittgeraden der beiden Ebenen.', r'\(\vec{r} = \v{6; 3; 3} + r\v{-3; 0; 3}\)',
    r'Zwei gemeinsame Punkte genügen. In der Würfelfläche \(ABFE\) schneiden sich die Diagonalen \(BE\) und \(AF\) in der Mitte \(M(6 \mid 3 \mid 3)\). \(BE\) liegt in der ersten Ebene, \(AF\) in der zweiten, also liegt \(M\) in beiden. Ebenso schneiden sich \(EG\) und \(FH\) in der Mitte \(N(3 \mid 3 \mid 6)\) der Deckfläche.' + bild_wuerfel(True)
    + r'\[ \vec{MN} = \v{-3; 0; 3} \]\[ \vec{r} = \v{6; 3; 3} + r\v{-3; 0; 3} \]Wer beide Ebenengleichungen gleichsetzt, findet dieselbe Gerade.' + GERADE,
    "(v(6, 3, 3) + r*v(-3, 0, 3), all(zerlegbar(v(6, 3, 3) + k*v(-3, 0, 3) - v(*a), v(*b) - v(*a), v(*c) - v(*a)) for k in (0, 1) for a, b, c in (((6, 6, 0), (6, 0, 6), (0, 6, 6)), ((6, 0, 0), (6, 6, 6), (0, 0, 6)))))",
    werte={**pkt(M=(6, 3, 3), N=(3, 3, 6)), 'vec_r': 'v(6, 3, 3) + r*v(-3, 0, 3)'}),
  t(r'Wie lang ist das Stück dieser Geraden, das im Würfel liegt? Runde auf eine Dezimale.', r'\(\approx 4.2\,\text{cm}\)',
    r'Alle Koordinaten eines Punkts im Würfel liegen zwischen \(0\) und \(6\). Die Koordinaten der Geraden sind\[ x = 6 - 3r, \quad y = 3, \quad z = 3 + 3r \]Aus \(6 - 3r \leq 6\) folgt \(r \geq 0\), aus \(3 + 3r \leq 6\) folgt \(r \leq 1\). Die Gerade tritt also bei \(M\) ein und bei \(N\) aus:\[ |\vec{MN}| = \sqrt{9 + 0 + 9} = \sqrt{18} \approx 4.2 \]',
    'norm(v(-3, 0, 3))', werte={**pkt(M=(6, 3, 3), N=(3, 3, 6)), 'r': ['0', '1'], 'x': ['6', '3'], 'y': '3', 'z': ['3', '6']}),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.3d-1, 4.3d-5', stufe='anwendung', niveau='einfach', titel='Tonschicht im Untergrund', rechner=True, lernen='m18', bild=bild_schicht(), lang=True, terme=False,
  auftrag=r'Eine Baugrunduntersuchung sucht die Oberkante einer Tonschicht. Sie wird als eben angenommen, das Gelände ist waagrecht. Drei Bohrungen treffen sie: bei \(A(0 \mid 0)\) in 12 m Tiefe, bei \(B(40 \mid 0)\) in 18 m und bei \(C(0 \mid 50)\) in 9 m. Koordinaten in Metern, \(z\) zeigt nach oben, das Gelände liegt bei \(z = 0\). Im Bild ist die Tiefe vergrössert.', teile=[
  t(r'In welcher Tiefe erwartest du die Schicht bei \(D(60 \mid 25)\)?', r'\(19.5\,\text{m}\)',
    r'Tiefen sind negative Höhen. Ebene durch die drei Bohrpunkte:\[ \vec{r} = \v{0; 0; -12} + s\v{40; 0; -6} + t\v{0; 50; 3} \]Bei \(D\) ist\[ 40s = 60 \]\[ s = 1.5 \]\[ 50t = 25 \]\[ t = 0.5 \]\[ z = -12 - 6 \cdot 1.5 + 3 \cdot 0.5 = -19.5 \]Die Schicht liegt \(19.5\,\text{m}\) unter dem Gelände. \(s\) darf grösser als \(1\) sein, weil die Schicht über die Bohrstellen hinausreicht.',
    "-rst('schicht', ((60, 25, 0), (0, 0, 1)))[0]", werte=dict(s=['1.5', '1', 's'], t=['0.5', 't'], z='-19.5', vec_r='v(0, 0, -12) + s*v(40, 0, -6) + t*v(0, 50, 3)')),
  t(r'Wo erreicht die Schicht auf der \(y\)-Achse die Geländeoberfläche, wenn sie so weiterläuft?', r'Bei \(y = 200\,\text{m}\)',
    r'Auf der \(y\)-Achse ist \(x = 0\), also \(s = 0\). An der Oberfläche ist \(z = 0\):\[ -12 + 3t = 0 \]\[ t = 4 \]\[ y = 50 \cdot 4 = 200 \]Kontrolle: Auf \(50\,\text{m}\) steigt die Schicht um \(3\,\text{m}\), für \(12\,\text{m}\) braucht es viermal so viel.',
    '(200, inn("schicht", v(0, 200, 0)))', werte=dict(x='0', s='0', t='4', y='200', z='0')),
 ]),

 dict(id='a2', kompetenz='4.3d-3, 4.3d-5', stufe='anwendung', niveau='mittel', titel='Schräge Bohrung im Werkstück', rechner=True, lernen='p19', bild=bild_keil(), lang=True, terme=False,
  auftrag=rf'Ein Werkstück aus Aluminium hat eine ebene, schräge Deckfläche (Masse in Millimetern, eine untere Ecke liegt im Ursprung). Eine Fräsmaschine bohrt vom Punkt \(Q(40 \mid 30 \mid 0)\) der Unterseite aus in Richtung \(\v{{-2; 1; 4}}\) durch das Werkstück.'.replace(r'\v{-2; 1; 4}', satz(r'\v{-2; 1; 4}')), teile=[
  t(r'In welchem Punkt \(T\) tritt der Bohrer aus der Deckfläche aus?', r'\(T(20 \mid 40 \mid 40)\)',
    r'Deckfläche mit der vorderen linken Ecke \((60 \mid 0 \mid 20)\) als Stützpunkt. Nach hinten nimmt \(x\) um \(60\) ab und die Höhe um \(30\) zu:\[ \vec{r} = \v{60; 0; 20} + s\v{0; 80; 0} + t\v{-60; 0; 30} \]Mit der Bohrgeraden gleichsetzen:\[ 60 - 60t = 40 - 2r \]\[ 80s = 30 + r \]\[ 20 + 30t = 4r \]'
    r'Die erste Zeile nach \(30t\) auflösen und in die dritte einsetzen:\[ 30t = 10 + r \]\[ 20 + 10 + r = 4r \]\[ r = 10 \]Einsetzen in die Bohrgerade: \(T(40 - 20 \mid 30 + 10 \mid 40)\), also \(T(20 \mid 40 \mid 40)\). Mit \(t = \frac{2}{3}\) und \(s = \frac{1}{2}\) liegt \(T\) auf der Deckfläche.',
    "punkt(*durch('keil', 'kanal'))", werte=dict(T='punkt(20, 40, 40)', r='10', s=['1/2', 's'], t=['2/3', 't'], x='20', vec_r='v(60, 0, 20) + s*v(0, 80, 0) + t*v(-60, 0, 30)')),
  t(r'Wie lang ist die Bohrung? Runde auf eine Dezimale.', r'\(\approx 45.8\,\text{mm}\)',
    r'\[ \vec{QT} = 10 \cdot \v{-2; 1; 4} = \v{-20; 10; 40} \]\[ |\vec{QT}| = \sqrt{400 + 100 + 1600} \]\[ |\vec{QT}| = \sqrt{2100} \approx 45.8 \]Plausibel: Bei \(T\) ist das Werkstück \(40\,\text{mm}\) hoch, die schräge Bohrung ist etwas länger.',
    "norm(xyz(durch('keil', 'kanal')) - v(40, 30, 0))", werte=pkt(Q=(40, 30, 0), T=(20, 40, 40))),
 ]),

 dict(id='a3', kompetenz='4.3d-3, 4.3d-5', stufe='anwendung', niveau='mittel', titel='Nadel im Ultraschallbild', rechner=True, lernen='p19', bild=bild_schall(), lang=True, terme=False,
  auftrag=rf'Ein Ultraschallgerät zeigt einen ebenen Schnitt durch das Gewebe. Der Schallkopf sitzt im Ursprung \(O\) auf der Haut, die in der \(xy\)-Ebene liegt. Koordinaten in Zentimetern, \(z\) ist die Tiefe und zeigt nach unten. Die Bildebene ist \[ {eb("schall")} \] Die Nadel tritt bei \(N(-2 \mid 6 \mid 0)\) in die Haut ein und hat die Richtung \(§\).'.replace('§', satz(sp(GE['nadel'][1]))), teile=[
  t(r'In welchem Punkt \(D\) trifft die Nadel die Bildebene?', r'\(D(1 \mid 3 \mid 4)\)',
    r'Gleichsetzen:\[ s = -2 + 1.5r \]\[ 0.6t = 6 - 1.5r \]\[ 0.8t = 2r \]Die dritte Zeile gibt \(t = 2.5r\). In die zweite einsetzen:\[ 1.5r = 6 - 1.5r \]\[ r = 2 \]Einsetzen in die Geradengleichung der Nadel: \(D(-2 + 3 \mid 6 - 3 \mid 4)\), also \(D(1 \mid 3 \mid 4)\).',
    "punkt(*durch('schall', 'nadel'))", werte=dict(D='punkt(1, 3, 4)', r='2', s='1', t='5', vec_r='v(1, 3, 4)'), platz=52),
  t(r'Das Bild zeigt den Punkt so weit neben der Mittellinie und so weit vom Schallkopf entfernt, wie \(s\) und \(t\) angeben. Berechne \(s\) und \(t\) für \(D\). Warum sind das direkt Zentimeter?', r'\(s = 1\), \(t = 5\), weil beide Spannvektoren \(1\,\text{cm}\) lang sind und senkrecht aufeinander stehen',
    r'Mit \(r = 2\) aus a):\[ s = -2 + 1.5 \cdot 2 = 1 \]\[ t = 2.5 \cdot 2 = 5 \]Die Spannvektoren haben die Länge \(\sqrt{1^2} = 1\) und \(\sqrt{0.6^2 + 0.8^2} = 1\), und ihr Skalarprodukt ist \(0\). Sie bilden in der Bildebene ein gewöhnliches Koordinatensystem mit der Einheit \(1\,\text{cm}\). Der Punkt erscheint \(1\,\text{cm}\) neben der Mittellinie, \(5\,\text{cm}\) vom Schallkopf entfernt.',
    "(*par('schall', v(1, 3, 4)), None, norm(v(0, 0.6, 0.8)) == 1)", werte=dict(r='2', s='1', t='5'), platz=28),
 ]),

 dict(id='a4', kompetenz='4.3d-3, 4.3d-4, 4.3d-5', stufe='anwendung', niveau='anspruchsvoll', titel='Strebe im Wintergarten', rechner=False, lernen='p19', bild=bild_glas(), lang=True, terme=False,
  auftrag=r'Das Glasdach eines Wintergartens fällt von 5 m Höhe an der Hauswand auf 2 m Höhe an der Front. Der Raum ist 4 m tief und 5 m lang. Vom Punkt \(W(0 \mid 2 \mid 2.5)\) der Hauswand (Meter, \(z\) nach oben) stützt eine gerade Strebe das Glasdach. Sie soll senkrecht auf der Glasfläche stehen.', teile=[
  t(r'In welchem Punkt \(T\) trifft die Strebe das Glas?', r'\(T(1.2 \mid 2 \mid 4.1)\)',
    r'Glasfläche ab der vorderen linken Ecke \((4 \mid 0 \mid 2)\):\[ \vec{r} = \v{4; 0; 2} + s\v{0; 5; 0} + t\v{-4; 0; 3} \]Die Richtung der Strebe findest du wie in K14 a). \(\v{a; b; c}\) ist senkrecht zu beiden Spannvektoren:\[ 5b = 0 \]\[ -4a + 3c = 0 \]Mit \(a = 3\) wird \(c = 4\), und \(b = 0\). Die Strebe verläuft auf der Geraden\[ \vec{r} = \v{0; 2; 2.5} + r\v{3; 0; 4} \]'
    r'Gleichsetzen:\[ 4 - 4t = 3r \]\[ 5s = 2 \]\[ 2 + 3t = 2.5 + 4r \]Die erste Zeile gibt \(t = 1 - 0.75r\). In die dritte einsetzen:\[ 5 - 2.25r = 2.5 + 4r \]\[ r = 0.4 \]Einsetzen in die Geradengleichung: \(T(1.2 \mid 2 \mid 2.5 + 1.6)\), also \(T(1.2 \mid 2 \mid 4.1)\). Mit \(s = 0.4\) und \(t = 0.7\) liegt \(T\) auf der Glasfläche.',
    "punkt(*lotfuss(v(0, 2, 2.5), 'glas'))", werte=dict(T='punkt(1.2, 2, 4.1)', W='punkt(0, 2, 2.5)', a='3', b='0', c='4', r='0.4', s='0.4', t='0.7', vec_r='v(1.2, 2, 4.1)'), platz=52),
  t(r'Wie lang ist die Strebe?', r'\(2\,\text{m}\)',
    r'\[ \vec{WT} = 0.4 \cdot \v{3; 0; 4} = \v{1.2; 0; 1.6} \]\[ |\vec{WT}| = \sqrt{1.44 + 2.56} = 2 \]Weil die Strebe senkrecht auf dem Glas steht, ist das zugleich die kürzeste Verbindung von \(W\) zur Glasfläche.',
    "norm(xyz(lotfuss(v(0, 2, 2.5), 'glas')) - v(0, 2, 2.5))", werte=pkt(W=(0, 2, 2.5), T=(1.2, 2, 4.1)), platz=22),
 ]),
]

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
