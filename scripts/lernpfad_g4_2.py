r"""Lernpfad 4.2 Diagramme (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 4.2 wiederholen.
Alle Daten sind erfunden. Jedes Diagramm wird unten aus den Daten gerechnet und gezeichnet, die pruefung rechnet mit denselben Daten.
Regeln wie auf der Themenseite: Klassen [a; b[, die letzte beidseitig geschlossen; Quartile als Mediane der Hälften, bei ungeradem n ohne
den Median; Ausreisser mehr als 1.5 · QD ausserhalb der Box; «Balkendiagramm» und «Kuchendiagramm».
Abgrenzung: Grundbegriffe, Auszählen von Merkmalen und Tabellenkalkulation gehören zu 4.1, Mittelwert und Standardabweichung zu 4.3. Median
und Quartile nur so weit, wie der Boxplot sie braucht.
"""
import math
import random
import re

from lernpfad_bild import BLAU, FARBEN, GITTER, GRAU, ORANGE, SCHWARZ, figur, kreis, schrift, strecke, tafel, vieleck, zahl

TS = 'grundlagen/g4-2-diagramme.html'
SEITE = dict(datei='lernpfade/diagramme.html', nr='4.2', titel='Diagramme', matrix='g4', nav='g4-2',
             lead='33 Aufgaben mit 103 Teilaufgaben, vom Balkendiagramm bis zur Frage, was ein Diagramm verschweigt. Zu jeder Aufgabe gibt es '
                  'das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Anteile in Prozent angeben, zum Beispiel \(\frac{9}{30} = 0.3 = 30\,\%\), und Intervalle lesen: Zu \(\left[5; 8\right[\) gehört \(5\), aber nicht \(8\).',
             vorlink=[('Themenseite 1.2 Zahlen und zugehörige Grundoperationen', 'grundlagen/g1-2-zahlen-grundoperationen.html'),
                      ('Themenseite 4.1 Grundlagen', 'grundlagen/g4-1-grundlagen.html')],
             einstieg=[('der Themenseite 4.2', TS)],
             themen=[('Balken- und Kuchendiagramm', TS + '#darstellungen'), ('Klassen bilden', TS + '#definition'),
                     ('Histogramm', TS + '#clip-g4-2-histogramm'), ('Boxplot zeichnen', TS + '#clip-g4-2-boxplot-erstellen'),
                     ('Boxplot lesen', TS + '#clip-g4-2-boxplot-lesen'), ('Form einer Verteilung', TS + '#typen'),
                     ('Irreführende Diagramme', TS + '#manipulation'), ('Streudiagramm', TS + '#theorie'),
                     ('Das passende Diagramm', TS + '#diagrammwahl')],
             kurz=['Daten ordnen, klassieren, darstellen', 'Diagramme deuten', 'Zwei Merkmale', 'Diagramm wählen'],
             anwendung='Hier sind die vier Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[95, 45, 25, 15], vertiefung=[10, 12, 8, 6], zusatz=[14, 0, 0, 0], anwendung=60)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.2-1'): 33, ('kern', '4.2-2'): 23, ('kern', '4.2-3'): 10, ('kern', '4.2-4'): 8,
          ('vertiefung', '4.2-1'): 3, ('vertiefung', '4.2-2'): 3, ('vertiefung', '4.2-3'): 3, ('vertiefung', '4.2-4'): 4,
          ('zusatz', '4.2-1'): 3, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Rechnen mit den Daten ─────────────────────────────────────────────────────────────────────────────────────────────────────
def mitte(liste):
    s, n = sorted(liste), len(liste)
    return (s[(n - 1) // 2] + s[n // 2]) / 2


def fuenf(liste):
    """Minimum, Q1, Median, Q3, Maximum; bei ungeradem n gehört der Median zu keiner Hälfte."""
    s, h = sorted(liste), len(liste) // 2
    return tuple(round(x, 9) for x in (s[0], mitte(s[:h]), mitte(s), mitte(s[-h:]), s[-1]))


def grenzen(liste):
    _, q1, _, q3, _ = fuenf(liste)
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


def zaehle(liste, *g):
    """Häufigkeiten in den Klassen mit den Grenzen g, nur die letzte Klasse ist auch rechts geschlossen."""
    h = [sum(a <= x < b or (b == g[-1] and x == b) for x in liste) for a, b in zip(g, g[1:])]
    assert sum(h) == len(liste)
    return h


def intervall(a, b, letzte=False):
    return rf'\(\left[{a:g}; {b:g}\right{"]" if letzte else "["}\)'


def klasse(x, *g):
    return next(intervall(a, b, b == g[-1]) for a, b in zip(g, g[1:]) if a <= x < b or x == b == g[-1])


def winkel(h, *alle):
    return h / sum(alle) * 360


def form(h):
    """Fachwörter zu den Säulenhöhen: Gipfel zählen, dann Spiegelbild oder Seite des Schwanzes (drittes Moment)."""
    r = [0] + [x for i, x in enumerate(h) if i == 0 or x != h[i - 1]] + [0]
    gipfel = sum(a < b > c for a, b, c in zip(r, r[1:], r[2:]))
    m = sum(i * x for i, x in enumerate(h)) / sum(h)
    s = sum(x * (i - m) ** 3 for i, x in enumerate(h))
    return f"{'symmetrisch' if list(h) == list(h)[::-1] else 'rechtsschief' if s > 0 else 'linksschief'} und {['', 'unimodal', 'bimodal'][gipfel]}"


def reihe(liste):
    """Jede Zahl als eigene Formel, damit die Liste am Handy umbrechen kann."""
    return '; '.join(rf'\({x}\)' for x in liste)


def gemischt(liste, start):
    liste = list(liste)
    random.Random(start).shuffle(liste)
    return liste


# ── Zeichnen: Alle Diagramme entstehen aus den Daten ──────────────────────────────────────────────────────────────────────────
HELL = ['#cfdef0', '#f3dcc3', '#dcebdd', '#ece4f2', '#f5d9d9']


def knapp(bild):
    """Etwas kleiner als figur() vorsieht, damit auf dem Aufgabenblatt möglichst zwei Aufgaben auf einer Seite Platz haben."""
    return re.sub(r'max-width:([\d.]+)px', lambda m: f'max-width:{float(m[1]) * 0.85:.0f}px', bild, count=1)


class Feld:
    """Zeichenfläche mit Achsen: X(), Y() rechnen Werte in Pixel um, teile sammelt das SVG."""

    def __init__(self, x0, x1, y0, y1, b=340, h=180, links=38, unten=42, oben=26, rechts=14):
        self.x0, self.x1, self.y0, self.y1, self.b, self.h = x0, x1, y0, y1, b, h
        self.l, self.u, self.o, self.r, self.teile = links, h - unten, oben, b - rechts, []

    def X(self, x):
        return self.l + (x - self.x0) / (self.x1 - self.x0) * (self.r - self.l)

    def Y(self, y):
        return self.u - (y - self.y0) / (self.y1 - self.y0) * (self.u - self.o)

    def gitter(self, ys=(), ytext=None, xs=(), xtext=(), senkrecht=False, xform=zahl):
        self.teile += [strecke(self.l, self.Y(y), self.r, self.Y(y), GITTER, 1) for y in ys]
        self.teile += [strecke(self.X(x), self.u, self.X(x), self.o, GITTER, 1) for x in (xs if senkrecht else ())]
        self.teile += [schrift(self.l - 5, self.Y(y) + 4, zahl(y), groesse=12, anker='end') for y in (ys if ytext is None else ytext)]
        self.teile += [strecke(self.X(x), self.u, self.X(x), self.u + 4, SCHWARZ, 1) for x in xs]
        self.teile += [schrift(self.X(x), self.u + 16, xform(x), groesse=12) for x in xtext]

    def saeule(self, a, b, hoehe, fuellung=HELL[0], rand=BLAU):
        if hoehe > self.y0:
            self.teile.append(vieleck([(self.X(a), self.u), (self.X(a), self.Y(hoehe)), (self.X(b), self.Y(hoehe)), (self.X(b), self.u)], rand, 1.5, fuellung))

    def punkte(self, liste, farbe=BLAU, r=3.8):
        self.teile += [kreis(self.X(x), self.Y(y), r, farbe, 1, farbe) for x, y in liste]

    def fertig(self, alt, xtitel='', ytitel=''):
        self.teile += [strecke(self.l, self.u, self.r, self.u, SCHWARZ, 1.4), strecke(self.l, self.u, self.l, self.o - 4, SCHWARZ, 1.4)]
        if xtitel:
            self.teile.append(schrift((self.l + self.r) / 2, self.h - 6, xtitel))
        if ytitel:
            self.teile.append(schrift(4, 13, ytitel, anker='start'))
        return knapp(figur(alt, self.b, self.h, *self.teile))


def leiter(a, b, s):
    return [round(a + s * i, 9) for i in range(round((b - a) / s) + 1)]


def balken(alt, daten, xtitel, ytitel, oben, schritt, start=0, text=None, werte=False, breit=0.32, farben=None, **mass):
    """daten: (Name, Häufigkeit); eine Lücke zwischen den Balken."""
    f = Feld(0, len(daten), start, oben, **mass)
    ys = leiter(start, oben, schritt)
    f.gitter(ys, ys[::text or 1])
    for i, (n, h) in enumerate(daten):
        f.saeule(i + 0.5 - breit, i + 0.5 + breit, h, *([HELL[farben[i]], FARBEN[farben[i]]] if farben else []))
        f.teile.append(schrift(f.X(i + 0.5), f.u + 16, n, groesse=12))
        if werte:
            f.teile.append(schrift(f.X(i + 0.5), f.Y(h) - 4, zahl(h), BLAU, 12))
    return f.fertig(alt, xtitel, ytitel)


def histogramm(alt, g, hoehen, xtitel, ytitel, oben, schritt, text=1, xtext=1, werte=False, xform=zahl, **mass):
    """g: Klassengrenzen, hoehen; Säulen ohne Lücke."""
    f = Feld(g[0], g[-1], 0, oben, **mass)
    ys = leiter(0, oben, schritt)
    f.gitter(ys, ys[::text], g, g[::xtext] if xtext else (), xform=xform)
    for a, b, y in zip(g, g[1:], hoehen):
        f.saeule(a, b, y)
        if werte and y:
            f.teile.append(schrift((f.X(a) + f.X(b)) / 2, f.Y(y) - 4, zahl(y), BLAU, 12))
    return f.fertig(alt, xtitel, ytitel)


def boxplots(alt, reihen, von, bis, schritt, titel, text=1, b=340, aussen=()):
    """reihen: (Name, Minimum, Q1, Median, Q3, Maximum); aussen: Ausreisser je Reihe als Punkte."""
    links = 14 if not reihen[0][0] else 20 + 7.4 * max(len(r[0]) for r in reihen)
    f = Feld(von, bis, 0, 1, b=b, h=8 + 34 * len(reihen) + 44, links=links, oben=6)
    xs = leiter(von, bis, schritt)
    f.gitter((), None, xs, xs[::text], True)
    for i, (n, *kz) in enumerate(reihen):
        y, (a, q1, m, q3, e) = 23 + 34 * i, map(f.X, kz)
        f.teile += [strecke(a, y, q1, y), strecke(q3, y, e, y), strecke(a, y - 6, a, y + 6), strecke(e, y - 6, e, y + 6),
                    vieleck([(q1, y - 11), (q3, y - 11), (q3, y + 11), (q1, y + 11)], BLAU, 2, HELL[0]), strecke(m, y - 11, m, y + 11, ORANGE, 3.2)]
        f.teile += [kreis(f.X(w), y, 3.4, BLAU, 1.6, '#fff') for w in (aussen[i] if aussen else ())]
        if n:
            f.teile.append(schrift(4, y + 5, n, anker='start'))
    f.teile += [strecke(f.l, f.u, f.r, f.u, SCHWARZ, 1.4), schrift((f.l + f.r) / 2, f.h - 6, titel)]
    return knapp(figur(alt, f.b, f.h, *f.teile))


def kuchen(alt, sektoren, drehen=0, r=88, hoch=0):
    """sektoren: (Winkel, Zeilen der Beschriftung, Nummer der Farbe), im Uhrzeigersinn ab 12 Uhr plus drehen."""
    m, w0, teile = r + 6, drehen, []
    for w, zeilen, farbe in sektoren:
        p, q, h = math.radians(w0), math.radians(w0 + w), math.radians(w0 + w / 2)
        teile.append(f'<path d="M{m} {m}L{m + r * math.sin(p):.1f} {m - r * math.cos(p):.1f}A{r} {r} 0 {int(w > 180)} 1 {m + r * math.sin(q):.1f} {m - r * math.cos(q):.1f}Z" '
                     f'fill="{HELL[farbe]}" stroke="{SCHWARZ}" stroke-width="1.3"/>')
        ab = r * (0.62 if w > 50 else 0.7)
        for i, z in enumerate(zeilen):
            teile.append(schrift(m + ab * math.sin(h), m - ab * math.cos(h) + 4 + 14 * (i - (len(zeilen) - 1) / 2), z, groesse=12.5))
        w0 += w
    return knapp(figur(alt, 2 * m, 2 * m, *teile))


def tabelle(zeilen, kopf_links=False, breit=0):
    """breit: Mindestbreite der Zellen in em, damit Formeln am Handy nicht schrumpfen; die Tabelle lässt sich dann schieben."""
    z = f'min-width:{breit}em;' * (breit > 0) + f'padding:2px {4 if breit else 8}px;border:1px solid var(--linie);text-align:center'
    tag = lambda i, j: 'th' if i == 0 or (kopf_links and j == 0) else 'td'
    return ('<div style="overflow-x:auto"><table style="border-collapse:collapse;margin:8px 0;width:auto">'
            + ''.join('<tr>' + ''.join(f'<{tag(i, j)} style="{z}">{w}</{tag(i, j)}>' for j, w in enumerate(r)) + '</tr>' for i, r in enumerate(zeilen)) + '</table></div>')


# ── Daten und Bilder der Aufgaben ─────────────────────────────────────────────────────────────────────────────────────────────
DINGE = [('Zelt', 8), ('Beamer', 4), ('Leiter', 6), ('Bohrer', 14), ('Grill', 8)]
BAEUME = [('Buche', 36), ('Fichte', 27), ('Ahorn', 18), ('Eiche', 9)]
REKLAMATION = [('Farbe', 162), ('Termin', 99), ('Papier', 63), ('Versand', 36)]

PAARE = dict(A=(14, 7, 7), B=(12, 9, 3), C=(4, 3, 5))                          # Balken; die Anteile der Kuchen in Zwölfteln und Achteln
KUCHEN = {1: ((12, 9, 3), 40), 2: ((4, 3, 5), 200), 3: ((3, 2, 1), 90), 4: ((2, 1, 1), 300)}


def passender_kuchen(h):
    return next(f'Kuchen {k}' for k, (a, _) in KUCHEN.items() if all(abs(x / sum(h) - y / sum(a)) < 1e-9 for x, y in zip(h, a)))


def paarbilder():
    eins = [(f'Balken {n}', balken(f'Balkendiagramm {n} mit den Anzahlen p {h[0]}, q {h[1]} und r {h[2]}', list(zip('pqr', h)), '', 'Anzahl', o, s, text=tx, farben=(0, 1, 2), b=160, h=150, links=28, unten=24, rechts=6))
            for (n, h), (o, s, tx) in zip(PAARE.items(), ((16, 1, 4), (12, 1, 3), (6, 1, 2)))]
    zwei = [(f'Kuchen {k}', kuchen(f'Kuchendiagramm {k} mit den drei Sektoren p, q und r, ohne Zahlen', [(winkel(x, *a), [b], i) for i, (x, b) in enumerate(zip(a, 'pqr'))], d, 62)) for k, (a, d) in KUCHEN.items()]
    return tafel(eins, 3, 140) + tafel(zwei, 4, 110)


KARTOFFELN = gemischt([64, 71, 78, 80, 83, 87, 91, 96, 99, 100, 102, 104, 105, 109, 111, 113, 116, 118, 120, 123, 127, 131, 138, 145, 160], 5)
KG = (60, 80, 100, 120, 140, 160)
IGEL, IG = (3, 7, 12, 10, 6, 2), (200, 400, 600, 800, 1000, 1200, 1400)
BAD, BG = (14, 22, 24, 12, 8), (0, 10, 20, 40, 60, 80)
LIFT = (2, 4, 7, 9, 6, 5, 3, 2)                                                # Klassenbreite 5 ab 0


def zusammengefasst(h, k):
    return tuple(sum(h[i:i + k]) for i in range(0, len(h), k))


def liftbilder():
    """A: Klassenbreite 5, die Säulen Nr. 2 und 5 fehlen; B: dieselben Werte mit der Klassenbreite 10."""
    f = Feld(0, 40, 0, 10, b=250, h=186, links=30, rechts=10)
    f.gitter(leiter(0, 10, 1), leiter(0, 10, 2), leiter(0, 40, 5), leiter(0, 40, 5))
    for i, h in enumerate(LIFT):
        if i in (1, 4):
            f.teile.append(schrift(f.X(5 * i + 2.5), f.Y(0) - 8, '?', ORANGE, 15))
        else:
            f.saeule(5 * i, 5 * i + 5, h)
            f.teile.append(schrift(f.X(5 * i + 2.5), f.Y(h) - 4, str(h), BLAU, 12))
    a = f.fertig('Histogramm A mit der Klassenbreite 5 Minuten und den Anzahlen 2, Fragezeichen, 7, 9, Fragezeichen, 5, 3, 2', 'Wartezeit [min]', 'Anzahl Personen')
    b = histogramm('Histogramm B mit der Klassenbreite 10 Minuten und den Anzahlen 6, 16, 11, 5', leiter(0, 40, 10), zusammengefasst(LIFT, 2), 'Wartezeit [min]', 'Anzahl Personen', 20, 2, 2, werte=True, b=250, h=186, links=30, rechts=10)
    return tafel([('Histogramm A', a), ('Histogramm B', b)], 2, 220)


FLIEGER = gemischt([1.6, 1.9, 2.1, 2.2, 2.4, 2.5, 2.7, 2.8, 2.8, 3.0, 3.1, 3.3, 3.4, 3.6, 3.7, 3.9, 4.0, 4.2, 4.4, 4.7, 5.0, 5.6], 8)
EIER = {2: 1, 6: 3, 7: 6, 8: 8, 9: 7, 10: 4, 11: 1}
NESTER = [w for w, h in EIER.items() for _ in range(h)]

VIER = [('A', 4, 12, 20, 26, 36), ('B', 4, 10, 20, 28, 36), ('C', 10, 22, 26, 30, 34), ('D', 2, 8, 12, 20, 38)]


def einziger(bedingung):
    """Der einzige Boxplot aus VIER, der die Bedingung erfüllt."""
    treffer = [n for n, *kz in VIER if bedingung(*kz)]
    assert len(treffer) == 1, treffer
    return 'Boxplot ' + treffer[0]


NORD, SUED = (2, 4, 6, 9, 16), (5, 8, 11, 14, 17)
BLUETEN = (3, 5, 9, 12, 18)
FORMEN = dict(A=(1, 1, 2, 4, 7, 10, 8), B=(3, 8, 4, 1, 4, 8, 3), C=(9, 10, 6, 4, 2, 1, 1), D=(1, 4, 8, 11, 8, 4, 1))
GRUPPEN = {1: [1, 2, 3, 4, 4, 6, 6, 7, 8, 13, 27, 32, 33, 34, 35, 36, 36, 37, 38, 39], 2: [1, 2, 2, 3, 4, 4, 6, 6, 7, 7, 9, 9, 11, 12, 13, 16, 19, 22, 24, 29],
           3: [4, 9, 12, 14, 16, 16, 17, 18, 19, 19, 21, 21, 22, 23, 24, 24, 26, 28, 31, 36], 4: [10, 13, 16, 21, 24, 27, 28, 29, 31, 31, 33, 33, 34, 34, 36, 36, 37, 38, 38, 39]}
BOX_ZU = dict(A=3, B=1, C=4, D=2)                                              # Boxplot D gehört zu Histogramm 2 …; C bleibt übrig


def gruppenbilder():
    g = leiter(0, 40, 5)
    h = [(f'Histogramm {k}', histogramm(f'Histogramm {k} mit acht Klassen der Breite 5 und den Anzahlen {", ".join(map(str, zaehle(d, *g)))}', g, zaehle(d, *g), 'Merkmal', 'Anzahl', 10, 2, 1, 2, b=168, h=160, links=26, rechts=10))
         for k, d in GRUPPEN.items() if k != 4]
    return tafel(h, 3, 150) + boxplots('Vier Boxplots A bis D über derselben Achse von 0 bis 40', [(n, *fuenf(GRUPPEN[k])) for n, k in BOX_ZU.items()], 0, 40, 5, 'Merkmal', 2)


KURIER = [('Mai', 84), ('Juni', 96)]
GIESSEN = [(20, 6), (40, 10), (60, 14), (80, 18), (100, 20), (120, 16), (140, 12), (160, 8)]


def streu(alt, punkte, x, y, xtitel, ytitel, xt=1, yt=1, extra=None, **mass):
    """x, y: (von, bis, Gitterweite); xt, yt: jede wievielte Gitterlinie eine Zahl trägt."""
    f = Feld(x[0], x[1], y[0], y[1], **mass)
    xs, ys = leiter(*x), leiter(*y)
    f.gitter(ys, ys[::yt], xs, xs[::xt], True)
    if extra:
        extra(f)
    f.punkte(punkte)
    return f.fertig(alt, xtitel, ytitel)


def wolken():
    w = random.Random(21)
    x = [6 + 88 * (i + w.random()) / 24 for i in range(24)]
    ohne = random.Random(127).sample([10 + 80 * i / 23 for i in range(24)], 24)
    art = dict(A=lambda a: 88 - 0.78 * a + w.uniform(-7, 7), B=lambda a: 14 + 0.032 * (a - 52) ** 2 + w.uniform(-5, 5),
               C=lambda a: ohne[x.index(a)] + w.uniform(-3, 3), D=lambda a: 10 + 0.8 * a + w.uniform(-7, 7))
    worte = dict(A='fällt von links oben nach rechts unten', B='fällt zuerst und steigt dann wieder, wie ein U', C='hat keine Richtung', D='steigt von links unten nach rechts oben')
    bilder = []
    for n, f in art.items():
        feld = Feld(0, 100, 0, 100, b=150, h=132, links=18, unten=20, oben=18, rechts=8)
        feld.punkte([(a, min(97, max(3, f(a)))) for a in x], r=2.8)
        bilder.append((f'Bild {n}', feld.fertig(f'Streudiagramm {n}: Die Punktwolke {worte[n]}', '1. Merkmal', '2. Merkmal')))
    return tafel(bilder, 4, 130)


ZIMMER = {1: 6, 2: 15, 3: 21, 4: 12, 5: 6}
CHOR = (1, 5, 6, 2, 2, 6, 5, 1)                                                # Klassenbreite 5 ab 20
MONTAGE = [(12, 9), (14, 14), (15, 11), (16, 17), (18, 13), (20, 15), (22, 19), (24, 18), (25, 21), (28, 20)]
SAMEN = dict(eins=(400, 300, 165), zwei=(400, 120, 84))
DACH = [('Thymian', 9), ('Nelke', 6), ('Fetthenne', 12), ('Natternkopf', 3)]
M1, M2, MG = (1, 4, 6, 6, 1, 2), (2, 8, 14, 17, 6, 3), (11.94, 11.96, 11.98, 12.00, 12.02, 12.04, 12.06)
AKKU = [(1, 98), (1.5, 95), (2, 96), (3, 91), (3.5, 93), (4, 89), (5, 88), (6, 84), (6.5, 86), (7, 81), (8, 81), (9, 77)]
BETON1, BETON2 = [36, 31, 41, 28, 38, 34, 47, 33, 39, 35, 37], [36, 34, 38, 33, 36, 40, 35, 34, 37, 32, 38]
MUSEUM = [50, 52, 55, 53, 56, 58, 60]


def strichliste():
    teile = []
    for i, (n, h) in enumerate(DACH):
        y = 24 + 30 * i
        teile.append(schrift(6, y + 5, n, anker='start'))
        for k in range(h):
            x = 104 + 40 * (k // 5) + 7 * (k % 5)
            teile.append(strecke(x - 34, y + 7, x + 1, y - 7, SCHWARZ, 1.8) if k % 5 == 4 else strecke(x, y - 9, x, y + 9, SCHWARZ, 1.8))
    return figur('Strichliste: ' + ', '.join(f'{n} {h}' for n, h in DACH), 230, 132, *teile)


def museumsbilder():
    def linie(alt, y, yt, b, h):
        f = Feld(1, 7, y[0], y[1], b=b, h=h, links=34)
        ys = leiter(*y)
        f.gitter(ys, ys[::yt], range(1, 8), range(1, 8), True)
        f.teile += [strecke(f.X(i + 1), f.Y(p), f.X(i + 2), f.Y(q), BLAU, 2.2) for i, (p, q) in enumerate(zip(MUSEUM, MUSEUM[1:]))]
        f.punkte([(i + 1, w) for i, w in enumerate(MUSEUM)])
        return f.fertig(alt, 'Jahr', 'Besuche [Tausend]')
    return tafel([('Bild A', linie('Liniendiagramm mit sieben Jahren, Achse von 50 bis 60, die Linie steigt steil', (50, 60, 1), 2, 220, 250)),
                  ('Bild B', linie('Liniendiagramm mit denselben sieben Jahren, Achse von 0 bis 100, die Linie steigt kaum', (0, 100, 20), 1, 300, 170))], 2, 200)


def samenbild():
    f = Feld(0, 2, 0, 100, b=340, h=230, rechts=108)
    f.gitter(leiter(0, 100, 10), leiter(0, 100, 20))
    for i, (n, (alle, keim, blueht)) in enumerate(zip(('Sorte 1', 'Sorte 2'), SAMEN.values())):
        unten = 0
        for k, teil in enumerate((blueht, keim - blueht, alle - keim)):
            p = teil / alle * 100
            f.teile += [vieleck([(f.X(i + 0.18), f.Y(unten)), (f.X(i + 0.18), f.Y(unten + p)), (f.X(i + 0.82), f.Y(unten + p)), (f.X(i + 0.82), f.Y(unten))], FARBEN[k], 1.4, HELL[k]),
                        schrift(f.X(i + 0.5), f.Y(unten + p / 2) + 4, zahl(p) + ' %', groesse=12)]
            unten += p
        f.teile.append(schrift(f.X(i + 0.5), f.u + 16, n, groesse=12))
    for k, n in ((2, 'nicht gekeimt'), (1, 'nur gekeimt'), (0, 'geblüht')):
        y = 44 + 24 * (2 - k)
        f.teile += [vieleck([(f.r + 6, y - 10), (f.r + 6, y + 2), (f.r + 18, y + 2), (f.r + 18, y - 10)], FARBEN[k], 1.4, HELL[k]), schrift(f.r + 23, y + 1, n, groesse=12, anker='start')]
    return f.fertig('Gestapelte Balken in Prozent der gesäten Samen. Sorte 1: 41.25 geblüht, 33.75 nur gekeimt, 25 nicht gekeimt. Sorte 2: 21, 9 und 70', '', 'Anteil der gesäten Samen [%]')


HILFEN = dict(fuenf=fuenf, grenzen=grenzen, zaehle=zaehle, klasse=klasse, winkel=winkel, form=form, mitte=mitte, einziger=einziger, passender_kuchen=passender_kuchen, zusammengefasst=zusammengefasst,
              DINGE=dict(DINGE), BAEUME=dict(BAEUME), REKLAMATION=dict(REKLAMATION), PAARE=PAARE, KARTOFFELN=KARTOFFELN, KG=KG, IGEL=IGEL, IG=IG, BAD=BAD, BG=BG, LIFT=LIFT, FLIEGER=FLIEGER,
              NESTER=NESTER, NORD=NORD, SUED=SUED, BLUETEN=BLUETEN, FORMEN=FORMEN, GRUPPEN=GRUPPEN, BOX_ZU=BOX_ZU, KURIER=dict(KURIER), GIESSEN=GIESSEN, ZIMMER=ZIMMER,
              CHOR=CHOR, MONTAGE=MONTAGE, SAMEN=SAMEN, DACH=dict(DACH), M1=M1, M2=M2, AKKU=AKKU, BETON1=BETON1, BETON2=BETON2, MUSEUM=MUSEUM, next=next, set=set, isqrt=math.isqrt, round=round, tuple=tuple, zip=zip, abs=abs, enumerate=enumerate)

BOXEN = [f'Boxplot {x}' for x in 'ABCD']
AUFGABEN = [
 # ══ Kern 4.2-1: ordnen, klassieren, darstellen (11 Aufgaben, 33 Teile) ════════════════════════════
 dict(id='k1', kompetenz='4.2-1', stufe='kern', titel='Leihladen', rechner=False, lernen='p1',
  auftrag='In einem Leihladen kann man Gegenstände ausleihen. Das Balkendiagramm zeigt alle Ausleihen eines Samstags.',
  bild=balken('Balkendiagramm: Zelt 8, Beamer 4, Leiter 6, Bohrer 14, Grill 8', DINGE, 'Gegenstand', 'Anzahl Ausleihen', 16, 2), teile=[
  t('Wie viele Ausleihen waren es insgesamt?', r'\(40\)', r'Alle Balkenhöhen zusammenzählen: \(8 + 4 + 6 + 14 + 8 = 40\).', 'sum(DINGE.values())'),
  t('Welchen Anteil in Prozent hat der Bohrer?', r'\(35\,\%\)', r'Relative Häufigkeit ist Anzahl durch Gesamtzahl:\[ \frac{14}{40} = 0.35 = 35\,\% \]', "DINGE['Bohrer']/sum(DINGE.values())"),
  t('Dieselben Daten kommen in ein Kuchendiagramm. Wie gross ist der Winkel für die Leiter?', r'\(54^\circ\)', r'Der ganze Kreis hat \(360^\circ\), die Leiter bekommt ihren Anteil davon:\[ \frac{6}{40} \cdot 360^\circ = 54^\circ \]', "winkel(DINGE['Leiter'], *DINGE.values())"),
 ]),

 dict(id='k2', kompetenz='4.2-1', stufe='kern', titel='Bäume im Waldstück', rechner=False, lernen='p1', karo=65,
  auftrag=r'In einem Waldstück stehen \(90\) Bäume: \(36\) Buchen, \(27\) Fichten, \(18\) Ahorne und \(9\) Eichen.', teile=[
  t('Berechne die vier Winkel für das Kuchendiagramm.', r'Buche \(144^\circ\), Fichte \(108^\circ\), Ahorn \(72^\circ\), Eiche \(36^\circ\)',
    r'Ein Baum entspricht \(360^\circ : 90 = 4^\circ\). Die Winkel sind \(36 \cdot 4^\circ = 144^\circ\), \(27 \cdot 4^\circ = 108^\circ\), \(18 \cdot 4^\circ = 72^\circ\) und \(9 \cdot 4^\circ = 36^\circ\).<br>Kontrolle: \(144^\circ + 36^\circ = 180^\circ\) und \(108^\circ + 72^\circ = 180^\circ\), zusammen \(360^\circ\).',
    "(winkel(36, *BAEUME.values()), winkel(27, *BAEUME.values()), winkel(18, *BAEUME.values()), winkel(9, *BAEUME.values()))"),
  t(r'Zeichne das Kuchendiagramm mit dem Radius \(3\text{ cm}\) und beschrifte es.', kuchen('Kuchendiagramm mit den Sektoren Buche 144 Grad, Fichte 108 Grad, Ahorn 72 Grad und Eiche 36 Grad', [(4 * h, [n, f'{4 * h}°'], i) for i, (n, h) in enumerate(BAEUME)]),
    'Kreis und einen ersten Radius zeichnen. Dann die Winkel mit dem Geodreieck der Reihe nach abtragen, jeder beginnt am Schenkel des vorherigen. Jeden Sektor beschriften. Die Reihenfolge und der Startradius sind frei.', 'sum(BAEUME.values()) == 90', platz=0),
 ]),

 dict(id='k3', kompetenz='4.2-1', stufe='kern', titel='Reklamationen', rechner=False, lernen='p1',
  auftrag='Eine Druckerei hat ihre Reklamationen nach dem Grund geordnet. Im Kuchendiagramm stehen die Winkel. Jede Reklamation hat genau einen Grund.',
  bild=kuchen('Kuchendiagramm mit den Sektoren Farbe 162 Grad, Termin 99 Grad, Papier 63 Grad und Versand 36 Grad', [(w, [n, f'{w}°'], i) for i, (n, w) in enumerate(REKLAMATION)], 0, 86), teile=[
  t('Wie viel Prozent der Reklamationen betreffen die Farbe, wie viel den Termin?', r'\(45\,\%\) die Farbe, \(27.5\,\%\) den Termin', r'Der Anteil ist der Winkel geteilt durch den ganzen Kreis:\[ \frac{162^\circ}{360^\circ} = 0.45 = 45\,\% \]\[ \frac{99^\circ}{360^\circ} = 0.275 = 27.5\,\% \]', "(REKLAMATION['Farbe']/360, REKLAMATION['Termin']/360)"),
  t(r'Das Papier betreffen \(6\) Reklamationen mehr als den Versand. Wie viele sind es insgesamt?', r'\(80\)', r'Der Sektor Papier ist um \(63^\circ - 36^\circ = 27^\circ\) grösser als der Sektor Versand. Diese \(27^\circ\) stehen für \(6\) Reklamationen, der ganze Kreis für\[ \frac{360^\circ}{27^\circ} \cdot 6 = 80 \]', "6*360/(REKLAMATION['Papier'] - REKLAMATION['Versand'])", terme=False),
  t(r'Später kommen \(60\) dazu, keine davon betrifft das Papier. Welchen Winkel hat das Papier nun?', r'\(36^\circ\)', r'Wegen des Papiers sind es \(\frac{63^\circ}{360^\circ} \cdot 80 = 14\) Reklamationen, und dabei bleibt es. Das Ganze wächst auf \(80 + 60 = 140\):\[ \frac{14}{140} \cdot 360^\circ = 36^\circ \]', "REKLAMATION['Papier']/360*80/(80 + 60)*360", terme=False),
 ]),

 dict(id='k4', kompetenz='4.2-1', stufe='kern', titel='Zuordnen: Balken und Kuchen', rechner=False, lernen='p1', bild=paarbilder(),
  auftrag='Welches Kuchendiagramm zeigt dieselbe Verteilung wie das Balkendiagramm? Ein Kuchendiagramm bleibt übrig.', auswahl=[f'Kuchen {k}' for k in KUCHEN], teile=[
  t('Balken A', 'Kuchen 4', r'Insgesamt sind es \(14 + 7 + 7 = 28\). Der Balken p ist die Hälfte davon, also ein Halbkreis. Die Balken q und r sind gleich hoch, das sind zwei Viertelkreise.', "passender_kuchen(PAARE['A'])"),
  t('Balken B', 'Kuchen 1', r'Insgesamt sind es \(12 + 9 + 3 = 24\), p ist wieder die Hälfte. Der Balken q ist dreimal so hoch wie r, also muss auch der Sektor q dreimal so gross sein: \(\frac{9}{24} \cdot 360^\circ = 135^\circ\) und \(\frac{3}{24} \cdot 360^\circ = 45^\circ\). In Kuchen 3 ist q nur doppelt so gross wie r.', "passender_kuchen(PAARE['B'])"),
  t('Balken C', 'Kuchen 2', r'Insgesamt sind es \(4 + 3 + 5 = 12\). Der grösste Balken ist r, mit \(\frac{5}{12}\) ist er kleiner als die Hälfte. q ist mit \(\frac{3}{12}\) genau ein Viertel. Nur in Kuchen 2 gibt es keinen Halbkreis.', "passender_kuchen(PAARE['C'])"),
 ]),

 dict(id='k5', kompetenz='4.2-1', stufe='kern', titel='Kartoffeln wägen', rechner=False, lernen='p3', karo=55, terme=False,
  auftrag=r'Ein Hofladen hat \(25\) Kartoffeln gewogen, die Massen stehen in Gramm da:<br>' + reihe(KARTOFFELN) + r'<br>Verwende fünf Klassen der Breite \(20\text{ g}\), beginnend bei \(60\text{ g}\). Die letzte Klasse ist auch rechts geschlossen.', teile=[
  t(r'In welche Klasse gehört der Wert \(100\), in welche \(160\)?', r'\(100\) in \(\left[100; 120\right[\), \(160\) in \(\left[140; 160\right]\)', r'Die linke Grenze gehört zur Klasse, die rechte nicht. Darum liegt \(100\) in der Klasse, die bei \(100\) beginnt. Nur die letzte Klasse nimmt auch ihre rechte Grenze auf.',
    "'\\\\(100\\\\) in ' + klasse(100, *KG) + ', \\\\(160\\\\) in ' + klasse(160, *KG)"),
  t('Zähle aus: Wie viele Kartoffeln liegen in jeder Klasse?', r'Der Reihe nach \(3\), \(6\), \(9\), \(5\) und \(2\)', r'Am sichersten geht es mit einer Strichliste: die Werte der Reihe nach durchgehen und bei der passenden Klasse einen Strich machen. Kontrolle: \(3 + 6 + 9 + 5 + 2 = 25\).', 'tuple(zaehle(KARTOFFELN, *KG))'),
  t('Zeichne das Histogramm und beschrifte beide Achsen.', histogramm('Histogramm mit den Klassengrenzen 60, 80, 100, 120, 140, 160 und den Anzahlen 3, 6, 9, 5, 2', KG, zaehle(KARTOFFELN, *KG), 'Masse [g]', 'Anzahl Kartoffeln', 10, 1, 2),
    'Auf der horizontalen Achse stehen die Klassengrenzen im gleichen Abstand, auf der vertikalen die Anzahl. Die Säulen berühren sich, weil die Masse stetig ist: Zwischen zwei Klassen gibt es keine Lücke.', 'len(KARTOFFELN) == 25', platz=0),
 ]),

 dict(id='k6', kompetenz='4.2-1', stufe='kern', titel='Wie viele Klassen, wie breit?', rechner=True, lernen='p2', lang=True, terme=False,
  auftrag=r'Für ein Histogramm sollen gleich breite Klassen entstehen. Nimm die Faustregel \(k \approx \sqrt{n}\) und runde \(k\) auf eine ganze Zahl.', teile=[
  t(r'Es sind \(120\) Werte von \(3.4\) bis \(18.2\). Bestimme \(k\) und die Klassenbreite. Runde die Breite auf die nächste halbe Einheit auf.', r'\(k \approx 11\), Breite \(1.5\)', r'\(\sqrt{120} \approx 10.95\), also \(11\) Klassen. Die Spannweite geteilt durch \(11\):\[ \frac{18.2 - 3.4}{11} = \frac{14.8}{11} \approx 1.35 \]Aufgerundet \(1.5\). Abrunden wäre falsch, dann hätten nicht alle Werte Platz.', '(round(sqrt(120)), ceil((18.2 - 3.4)/round(sqrt(120))*2)/2)', werte=dict(k='11')),
  t(r'Es sind \(49\) Werte von \(212\) bis \(268\). Die erste Klasse beginnt bei \(212\). Bestimme die Klassenbreite und gib die letzte Klasse an.', r'Breite \(8\), letzte Klasse \(\left[260; 268\right]\)', r'\(\sqrt{49} = 7\) Klassen. Breite:\[ \frac{268 - 212}{7} = 8 \]Die letzte Klasse beginnt bei \(268 - 8 = 260\). Sie ist auch rechts geschlossen, sonst fiele der grösste Wert \(268\) in keine Klasse.', r"'Breite \\(%g\\), letzte Klasse ' % ((268 - 212)/49**0.5) + klasse(268, *range(212, 269, 8))"),
  t(r'Von \(90\) Werten gibt es drei Histogramme mit \(3\), \(10\) und \(45\) Klassen. Welches zeigt die Form am besten? Was ist der Mangel der anderen?', r'das mit \(10\) Klassen; \(3\) sind zu grob, \(45\) zu fein', r'\(\sqrt{90} \approx 9.5\), also sind \(10\) Klassen ein guter Startwert. Bei \(3\) Klassen verschwindet die Form in wenigen breiten Säulen. Bei \(45\) Klassen liegen im Durchschnitt nur \(90 : 45 = 2\) Werte in jeder: Das Bild besteht aus zufälligen Zacken und Lücken.', '(min((3, 10, 45), key=lambda k_: abs(k_ - 90**0.5)), 3, 45)'),
 ]),

 dict(id='k7', kompetenz='4.2-1', stufe='kern', titel='Igel im Herbst', rechner=False, lernen='p3', terme=False,
  auftrag='Eine Igelstation hat im Herbst alle Igel gewogen, die abgegeben wurden.',
  bild=histogramm('Histogramm mit sechs Klassen der Breite 200 von 200 bis 1400 Gramm und den Anzahlen 3, 7, 12, 10, 6 und 2', IG, IGEL, 'Masse [g]', 'Anzahl Igel', 13, 1, 2, h=165), teile=[
  t(r'Welcher Anteil der Igel wiegt weniger als \(600\text{ g}\)?', r'\(25\,\%\)', r'Zuerst alle zählen: \(3 + 7 + 12 + 10 + 6 + 2 = 40\) Igel. Unter \(600\text{ g}\) liegen die ersten zwei Klassen, \(3 + 7 = 10\) Igel.\[ \frac{10}{40} = 25\,\% \]', 'sum(IGEL[:2])/sum(IGEL)'),
  t('In welcher Klasse liegt der Median?', r'\(\left[600; 800\right[\)', r'Bei \(40\) Werten liegt der Median zwischen dem \(20.\) und dem \(21.\) Wert der Rangliste. Die ersten zwei Klassen enthalten \(10\) Werte, die ersten drei \(10 + 12 = 22\). Beide Werte liegen also in der dritten Klasse.',
    'klasse(next(a for i, a in enumerate(IG) if sum(IGEL[:i + 1]) >= 21), *IG)'),
  t(r'Wie viele Igel wiegen mindestens \(500\text{ g}\)? Gib die kleinste und die grösste mögliche Anzahl an.', r'mindestens \(30\), höchstens \(37\)', r'Ab \(600\text{ g}\) sind es sicher \(12 + 10 + 6 + 2 = 30\) Igel. Der Wert \(500\) liegt mitten in der Klasse \(\left[400; 600\right[\). Wo die \(7\) Igel dieser Klasse genau liegen, zeigt das Histogramm nicht: Vielleicht wiegt keiner \(500\text{ g}\) oder mehr, vielleicht alle. Höchstens sind es \(30 + 7 = 37\).', '(sum(IGEL[2:]), sum(IGEL[1:]))'),
 ]),

 dict(id='k8', kompetenz='4.2-1', stufe='kern', titel='Alter im Hallenbad', rechner=False, lernen='p3', karo=45, lang=True, terme=False,
  auftrag=r'An einem Mittwoch wurde das Alter von \(80\) Badegästen in Jahren erfasst.', bild=tabelle([['Alter'] + [intervall(a, b, b == 80) for a, b in zip(BG, BG[1:])], ['Anzahl'] + [str(h) for h in BAD]], True, 4.3), teile=[
  t(r'Welcher Anteil der Badegäste ist jünger als \(20\) Jahre?', r'\(45\,\%\)', r'Das sind die ersten zwei Klassen:\[ \frac{14 + 22}{80} = \frac{36}{80} = 45\,\% \]', 'sum(BAD[:2])/sum(BAD)'),
  t('Jan zeichnet jede Säule so hoch wie die Anzahl. Seine höchste Säule steht über \\(\\left[20; 40\\right[\\). In welcher Klasse sind es im Durchschnitt am meisten Gäste pro Altersjahr, und wie viele?', r'\(\left[10; 20\right[\), dort sind es \(2.2\) pro Altersjahr',
    r'Die Klassen sind verschieden breit, darum täuscht die Höhe. Pro Altersjahr gerechnet:\[ \frac{22}{10} = 2.2 \]\[ \frac{24}{20} = 1.2 \]In den übrigen Klassen sind es \(\frac{14}{10} = 1.4\), \(\frac{12}{20} = 0.6\) und \(\frac{8}{20} = 0.4\).', "(bereich('10 <= x < 20'), max(h/(b - a) for h, a, b in zip(BAD, BG, BG[1:])), BAD[1]/10 == max(h/(b - a) for h, a, b in zip(BAD, BG, BG[1:])))"),
  t(r'Fasse so zusammen, dass alle Klassen \(20\) Jahre breit sind, und zeichne das Histogramm mit den absoluten Häufigkeiten.', histogramm('Histogramm mit vier Klassen der Breite 20 von 0 bis 80 Jahren und den Anzahlen 36, 24, 12 und 8', (0, 20, 40, 60, 80), (36, 24, 12, 8), 'Alter [Jahre]', 'Anzahl Badegäste', 40, 4, 2),
    r'Die ersten zwei Klassen kommen zusammen: \(14 + 22 = 36\). Die übrigen sind schon \(20\) Jahre breit. Die Höhen sind \(36\), \(24\), \(12\) und \(8\). Jetzt darf man die Säulen vergleichen.', 'BAD[0] + BAD[1] == 36 and sum((36, 24, 12, 8)) == sum(BAD)', platz=0),
 ]),

 dict(id='k9', kompetenz='4.2-1', stufe='kern', titel='Dieselben Wartezeiten', rechner=False, lernen='p2', lang=True,
  auftrag=r'Bei \(38\) Personen wurde die Wartezeit an einem Skilift gemessen. Beide Histogramme zeigen dieselben Messwerte. In Histogramm A fehlen zwei Säulen, dort steht ein Fragezeichen.', bild=liftbilder(), teile=[
  t('Wie hoch sind die beiden fehlenden Säulen, von links nach rechts?', r'\(4\) und \(6\)', r'Je zwei Klassen von A ergeben eine Klasse von B. Unter \(10\) Minuten sind es \(6\) Personen, also fehlen \(6 - 2 = 4\). Zwischen \(20\) und \(30\) Minuten sind es \(11\), also fehlen \(11 - 5 = 6\).<br>Kontrolle: \(2 + 4 + 7 + 9 = 22\), \(6 + 5 + 3 + 2 = 16\) und \(22 + 16 = 38\).', '(LIFT[1], LIFT[4], sum(LIFT) == 38)'),
  t(r'Wie viele Personen warteten mindestens \(15\) Minuten?', r'\(25\)', r'Das geht nur mit Histogramm A, denn in B liegt \(15\) mitten in einer Klasse. Ab \(15\) Minuten sind es \(9 + 6 + 5 + 3 + 2 = 25\) Personen.', 'sum(LIFT[3:])', terme=False),
  t(r'Ein drittes Histogramm hat nur die Klassen \(\left[0; 20\right[\) und \(\left[20; 40\right]\) mit den Anzahlen \(22\) und \(16\). Passt es zu denselben Messwerten? Was sieht man darin nicht mehr?', 'Ja, es passt. Den Gipfel und die Form der Verteilung sieht man nicht mehr.', r'Aus B: \(6 + 16 = 22\) und \(11 + 5 = 16\). Das dritte Histogramm ist also richtig, aber zu grob. Dass die meisten Wartezeiten zwischen \(10\) und \(20\) Minuten liegen und dass die Anzahlen nach beiden Seiten abnehmen, ist nicht mehr zu erkennen.', 'zusammengefasst(LIFT, 4) == (22, 16)'),
 ]),

 dict(id='k10', kompetenz='4.2-1', stufe='kern', titel='Papierflieger', rechner=False, lernen='p4', karo=30, terme=False,
  auftrag=r'Eine Gruppe hat \(22\) Papierflieger geworfen und die Flugzeiten in Sekunden notiert:<br>' + reihe(FLIEGER), teile=[
  t('Bestimme den Median.', r'\(3.2\text{ s}\)', r'Zuerst ordnen:<br>' + reihe(sorted(FLIEGER)) + r'<br>Bei \(22\) Werten liegt der Median in der Mitte zwischen dem \(11.\) und dem \(12.\) Wert:\[ \frac{3.1 + 3.3}{2} = 3.2 \]', 'mitte(FLIEGER)'),
  t(r'Bestimme die Quartile \(Q_1\) und \(Q_3\).', r'\(Q_1 = 2.5\text{ s}\) und \(Q_3 = 4\text{ s}\)', r'Jede Hälfte hat \(11\) Werte, ihre Mitte ist der \(6.\) Wert der Hälfte. In der unteren Hälfte ist das \(2.5\). In der oberen Hälfte ist es, von ganz vorn gezählt, der Wert mit der Nummer \(11 + 6 = 17\), also \(4.0\).', '(fuenf(FLIEGER)[1], fuenf(FLIEGER)[3])', werte=dict(Q_1='fuenf(FLIEGER)[1]', Q_3='fuenf(FLIEGER)[3]')),
  t('Zeichne den Boxplot.', boxplots('Boxplot mit den Kennzahlen 1.6, 2.5, 3.2, 4.0 und 5.6 Sekunden', [('', *fuenf(FLIEGER))], 1, 6, 0.2, 'Flugzeit [s]', 5),
    r'Der kleinste Wert ist \(1.6\), der grösste \(5.6\). Eine Achse mit gleichmässiger Skala zeichnen, dann die Box von \(2.5\) bis \(4\) mit dem Strich beim Median \(3.2\) und die Antennen bis \(1.6\) und \(5.6\).<br>Ausreisser gibt es keine. Als Ausreisser gelten Werte, die mehr als \(1.5\) Boxlängen neben der Box liegen. Die Box ist \(4 - 2.5 = 1.5\) lang, die Grenzen sind \(2.5 - 1.5 \cdot 1.5 = 0.25\) und \(4 + 1.5 \cdot 1.5 = 6.25\).', 'grenzen(FLIEGER)[0] <= min(FLIEGER) and max(FLIEGER) <= grenzen(FLIEGER)[1]', platz=0),
 ]),

 dict(id='k11', kompetenz='4.2-1', stufe='kern', titel='Eier in den Nistkästen', rechner=False, lernen='p4', karo=30, terme=False,
  auftrag='In einem Obstgarten hängen Nistkästen für Meisen. Das Balkendiagramm zeigt, in wie vielen Nestern wie viele Eier lagen.',
  bild=balken('Balkendiagramm: 2 Eier in einem Nest, 6 Eier in 3, 7 in 6, 8 in 8, 9 in 7, 10 in 4 Nestern und 11 Eier in einem Nest', [(str(i), EIER.get(i, 0)) for i in range(1, 13)], 'Eier im Nest', 'Anzahl Nester', 9, 1), teile=[
  t('Wie viele Nester sind es, und wie gross ist der Median der Anzahl Eier?', r'\(30\) Nester, Median \(8\)', r'Balkenhöhen zusammenzählen: \(1 + 3 + 6 + 8 = 18\) und \(18 + 7 + 4 + 1 = 30\). Der Median liegt zwischen dem \(15.\) und dem \(16.\) Wert. Bis und mit \(7\) Eier sind es \(1 + 3 + 6 = 10\) Nester, bis und mit \(8\) Eier \(10 + 8 = 18\). Beide Werte sind \(8\).', '(len(NESTER), mitte(NESTER))'),
  t(r'Bestimme \(Q_1\) und \(Q_3\).', r'\(Q_1 = 7\) und \(Q_3 = 9\)', r'Jede Hälfte hat \(15\) Werte, ihre Mitte ist der \(8.\) Wert. Der \(8.\) Wert der Rangliste ist \(7\), denn \(1 + 3 = 4\) Nester haben weniger als \(7\) Eier und \(10\) höchstens \(7\). \(Q_3\) hat die Nummer \(15 + 8 = 23\): Bis und mit \(8\) Eier sind es \(18\) Nester, bis und mit \(9\) Eier \(25\). Er ist also \(9\).', '(fuenf(NESTER)[1], fuenf(NESTER)[3])', werte=dict(Q_1='fuenf(NESTER)[1]', Q_3='fuenf(NESTER)[3]')),
  t(r'Ein Wert gilt als Ausreisser, wenn er mehr als \(1.5 \cdot \text{QD}\) unter \(Q_1\) oder über \(Q_3\) liegt. Welche Ausreisser gibt es?', r'nur den Wert \(2\)', r'Quartilsdifferenz: \(9 - 7 = 2\). Die Grenzen:\[ 7 - 1.5 \cdot 2 = 4 \]\[ 9 + 1.5 \cdot 2 = 12 \]Unter \(4\) liegt nur der Wert \(2\), über \(12\) liegt keiner.', '(*[x for x in NESTER if x < grenzen(NESTER)[0] or x > grenzen(NESTER)[1]],)'),
  t('Zeichne den Boxplot. Ausreisser sollen als einzelne Punkte erscheinen.', boxplots('Boxplot mit Antennen bei 6 und 11, Box von 7 bis 9, Median 8 und einem einzelnen Punkt bei 2', [('', 6, 7, 8, 9, 11)], 0, 12, 1, 'Eier im Nest', aussen=[[2]]),
    r'Box von \(7\) bis \(9\), Strich bei \(8\). Der Wert \(2\) wird ein einzelner Punkt. Die linke Antenne endet beim kleinsten Wert, der kein Ausreisser ist, das ist \(6\). Die rechte endet beim grössten Wert \(11\).', 'min(x for x in NESTER if x >= grenzen(NESTER)[0]) == 6 and max(NESTER) == 11', platz=0),
 ]),

 # ══ Kern 4.2-2: Diagramme deuten (7 Aufgaben, 23 Teile) ═══════════════════════════════════════════
 dict(id='k12', kompetenz='4.2-2', stufe='kern', titel='Zuordnen: Vier Boxplots', rechner=False, lernen='p5', bild=boxplots('Vier Boxplots über einer Achse von 0 bis 40. ' + ' '.join(f'{n}: {a}, {q}, {m}, {r}, {e}.' for n, a, q, m, r, e in VIER), VIER, 0, 40, 2, 'Wert', 5),
  auftrag='Von welchem Boxplot ist die Rede? Die Angabe muss sicher aus dem Boxplot folgen. Es passt jedes Mal genau einer.', auswahl=BOXEN, teile=[
  t(r'Er stellt \(14\) Werte dar. In der Rangliste steht auf Rang \(4\) der Wert \(10\), auf Rang \(7\) der Wert \(18\) und auf Rang \(8\) der Wert \(22\).', 'Boxplot B', r'Bei \(14\) Werten liegt der Median zwischen Rang \(7\) und Rang \(8\): \(\frac{18 + 22}{2} = 20\). Das passt zu A und zu B. Die untere Hälfte hat \(7\) Werte, ihre Mitte steht auf Rang \(4\). Also ist \(Q_1 = 10\), und das gilt nur bei B.', 'einziger(lambda a, q, m, r, z: q == 10 and m == mitte([18, 22]))', werte=dict(Q_1='10')),
  t(r'Etwa ein Viertel der Werte liegt zwischen \(8\) und \(12\).', 'Boxplot D', r'Zwischen zwei benachbarten Kennzahlen liegt etwa ein Viertel der Werte. Bei D ist \(Q_1 = 8\) und der Median \(12\).', 'einziger(lambda *kz: (8, 12) in list(zip(kz, kz[1:])))', werte=dict(Q_1='8')),
  t(r'Mindestens drei Viertel der Werte sind grösser als \(20\).', 'Boxplot C', r'Mindestens drei Viertel der Werte sind gleich gross wie \(Q_1\) oder grösser. Also muss \(Q_1\) grösser als \(20\) sein. Das gilt nur bei C mit \(Q_1 = 22\). Bei A und B ist erst der Median \(20\).', 'einziger(lambda a, q, m, r, z: q > 20)', werte=dict(Q_1='22')),
 ]),

 dict(id='k13', kompetenz='4.2-2', stufe='kern', titel='Warten auf Ersatzteile', rechner=False, lernen='p5', lang=True,
  auftrag='Eine Werkstatt hat bei zwei Lieferanten notiert, wie viele Tage es von der Bestellung bis zur Lieferung dauert. Richtig oder falsch? Begründe.',
  bild=boxplots('Zwei Boxplots über einer Achse von 0 bis 18 Tagen. Nord: 2, 4, 6, 9, 16. Süd: 5, 8, 11, 14, 17', [('Nord', *NORD), ('Süd', *SUED)], 0, 18, 1, 'Lieferzeit [Tage]', 2), teile=[
  t(r'Bei Süd dauerte ungefähr die Hälfte der Lieferungen zwischen \(8\) und \(14\) Tagen.', 'Richtig', r'Die Box reicht bei Süd von \(8\) bis \(14\). Sie enthält die mittlere Hälfte der Werte.', '(SUED[1], SUED[3]) == (8, 14)'),
  t('Nord hat öfter geliefert als Süd, denn der Boxplot von Nord ist länger.', 'Falsch', 'Ein Boxplot zeigt nicht, wie viele Werte dahinterstehen. Seine Länge zeigt nur, wie weit die Werte auseinanderliegen.', 'False'),
  t('Bei Nord dauerten mindestens drei Viertel der Lieferungen weniger lang als der Median von Süd.', 'Richtig', r'Bei Nord ist \(Q_3 = 9\): Mindestens drei Viertel der Lieferungen dauerten höchstens \(9\) Tage. Der Median von Süd ist \(11\) Tage.', 'NORD[3] < SUED[2]', werte=dict(Q_3='NORD[3]')),
  t('Bei Nord ist die mittlere Lieferzeit (der Mittelwert) vermutlich kleiner als der Median.', 'Falsch', r'Die Verteilung ist rechtsschief: Die rechte Antenne reicht von \(9\) bis \(16\), die linke nur von \(4\) bis \(2\). Die wenigen langen Wartezeiten ziehen den Mittelwert nach oben. Er ist vermutlich grösser als der Median \(6\).', 'NORD[4] - NORD[2] < NORD[2] - NORD[0]'),
 ]),

 dict(id='k14', kompetenz='4.2-2', stufe='kern', titel='Vom Boxplot zurück zu den Werten', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag=r'Bei elf Tomatenstauden wurden die Blüten gezählt. Alle Werte sind ganze Zahlen. In der Rangliste hat der kleinste Wert Rang \(1\).',
  bild=boxplots('Boxplot über einer Achse von 0 bis 20 mit den Kennzahlen 3, 5, 9, 12 und 18', [('', *BLUETEN)], 0, 20, 1, 'Anzahl Blüten', 2), teile=[
  t(r'Fünf Werte der Rangliste stehen damit fest. Welche Ränge und welche Werte sind es?', r'Rang \(1\), \(3\), \(6\), \(9\), \(11\) mit den Werten \(3\), \(5\), \(9\), \(12\), \(18\)', r'Bei elf Werten ist der Median der \(6.\) Wert. Er gehört zu keiner Hälfte. Jede Hälfte hat fünf Werte, ihre Mitte ist der dritte: Rang \(3\) und Rang \(6 + 3 = 9\). Dazu kommen der kleinste Wert mit Rang \(1\) und der grösste mit Rang \(11\).',
    '(*[next(r for r in range(1, 12) if fuenf([10*(i >= r) for i in range(1, 12)])[k] == 10 and fuenf([10*(i > r) for i in range(1, 12)])[k] == 0) for k in range(5)], *BLUETEN)'),
  t(r'Welche Werte sind auf Rang \(7\) möglich?', r'\(9\), \(10\), \(11\) oder \(12\)', r'Rang \(7\) liegt zwischen dem Median auf Rang \(6\) und \(Q_3\) auf Rang \(9\). Der Wert ist also mindestens \(9\) und höchstens \(12\).', 'tuple(w for w in range(3, 19) if fuenf(sorted([3, 5, 5, 5, 9, 9, w, 12, 12, 12, 18])) == BLUETEN and BLUETEN[2] <= w <= BLUETEN[3])', werte=dict(Q_3='12')),
  t(r'Eine zwölfte Staude hat \(20\) Blüten. Wie gross ist der Median jetzt mindestens, wie gross höchstens?', r'mindestens \(9\), höchstens \(10.5\)', r'Bei zwölf Werten liegt der Median in der Mitte zwischen Rang \(6\) und Rang \(7\). Der neue Wert steht auf Rang \(12\), die anderen Ränge bleiben. Auf Rang \(6\) steht \(9\), auf Rang \(7\) mindestens \(9\) und höchstens \(12\):\[ \frac{9 + 9}{2} = 9 \]\[ \frac{9 + 12}{2} = 10.5 \]', '(mitte([3, 5, 5, 5, 9, 9, 9, 12, 12, 12, 18, 20]), mitte([3, 5, 5, 5, 9, 9, 12, 12, 12, 12, 18, 20]))'),
 ]),

 dict(id='k15', kompetenz='4.2-2', stufe='kern', titel='Zuordnen: Die Form benennen', rechner=False, lernen='p6',
  auftrag='Welche Fachwörter beschreiben die Form des Histogramms? Eine Beschreibung bleibt übrig.',
  bild=tafel([(f'Histogramm {n}', histogramm(f'Histogramm {n} mit den Säulenhöhen {", ".join(map(str, h))}', leiter(0, 7, 1), h, 'Merkmal', 'Anzahl', 12, 2, 2, 0, b=160, h=146, links=26, unten=24, rechts=6)) for n, h in FORMEN.items()], 4, 140),
  auswahl=['symmetrisch und unimodal', 'symmetrisch und bimodal', 'linksschief und unimodal', 'rechtsschief und unimodal', 'rechtsschief und bimodal'], teile=[
  t('Histogramm A', 'linksschief und unimodal', 'Es gibt einen Gipfel, er liegt rechts. Der Schwanz läuft nach links aus. Die Schiefe heisst nach der Seite des Schwanzes, nicht nach der Seite des Gipfels.', "form(FORMEN['A'])"),
  t('Histogramm B', 'symmetrisch und bimodal', 'Die linke und die rechte Hälfte sind spiegelbildlich. Es gibt zwei gleich hohe Gipfel mit einem Tal dazwischen.', "form(FORMEN['B'])"),
  t('Histogramm C', 'rechtsschief und unimodal', 'Der einzige Gipfel liegt links, der Schwanz läuft nach rechts aus.', "form(FORMEN['C'])"),
  t('Histogramm D', 'symmetrisch und unimodal', 'Ein Gipfel in der Mitte, auf beiden Seiten fallen die Säulen gleich ab.', "form(FORMEN['D'])"),
 ]),

 dict(id='k16', kompetenz='4.2-2', stufe='kern', titel='Zuordnen: Histogramm und Boxplot', rechner=False, lernen='p6', bild=gruppenbilder(),
  auftrag=r'Hinter jedem Diagramm stehen \(20\) Werte. Welcher Boxplot zeigt dieselben Daten wie das Histogramm? Ein Boxplot bleibt übrig.', auswahl=BOXEN, teile=[
  t('Histogramm 1', 'Boxplot B', r'Fast alle Werte liegen ganz links oder ganz rechts, in der Mitte ist fast nichts. Darum ist die Box sehr lang und die Antennen sind kurz: Je ein Viertel der Werte drängt sich am Rand.', "'Boxplot ' + next(b for b in BOX_ZU if BOX_ZU[b] == 1)"),
  t('Histogramm 2', 'Boxplot D', r'Rechtsschief: Die meisten Werte sind klein. Box und Median liegen links, die rechte Antenne ist lang.', "'Boxplot ' + next(b for b in BOX_ZU if BOX_ZU[b] == 2)"),
  t('Histogramm 3', 'Boxplot A', r'Die Werte häufen sich in der Mitte, nach aussen werden sie auf beiden Seiten seltener. Die Box ist kurz und liegt in der Mitte, die Antennen sind lang. Übrig bleibt C: Er gehört zu einer linksschiefen Verteilung.', "'Boxplot ' + next(b for b in BOX_ZU if BOX_ZU[b] == 3)"),
 ]),

 dict(id='k17', kompetenz='4.2-2', stufe='kern', titel='Zuordnen: Was fragst du nach?', rechner=False, lernen='p7', lang=True,
  auftrag='Zu jeder Meldung gehört ein Diagramm. Welche Frage zeigt am besten, ob es täuscht? Eine Frage bleibt übrig.',
  auswahl=['Durfte man mehrere Antworten geben?', 'Bei welcher Zahl beginnt die Achse?', 'Welche Einheit steht an der Achse?', 'Ist das Bild höher und auch breiter?', 'Wie sah es in den Jahren davor aus?'], teile=[
  t(r'«Unsere Lampe hält viel länger!» Der Balken der Firma ist dreimal so lang wie jener der Konkurrenz. Angeschrieben sind \(1000\) und \(980\) Stunden.', 'Bei welcher Zahl beginnt die Achse?', r'\(1000\) Stunden sind nur \(20\) Stunden mehr als \(980\). Dreimal so lang ist der Balken nur, wenn die Achse erst bei \(970\) beginnt: \(1000 - 970 = 30\) und \(980 - 970 = 10\).', "'Bei welcher Zahl beginnt die Achse?'"),
  t(r'«Unser Stromverbrauch sinkt.» Das Liniendiagramm beginnt bei null und zeigt die letzten zwei Jahre mit \(84\) und \(81\,\text{MWh}\).', 'Wie sah es in den Jahren davor aus?', r'Aus zwei Jahren folgt kein Trend. Lag der Verbrauch vorher zum Beispiel bei \(60\,\text{MWh}\), so ist er insgesamt stark gestiegen. Der Ausschnitt kann mit Absicht so gewählt sein.', "'Wie sah es in den Jahren davor aus?'"),
  t('«Doppelt so viele Äpfel wie auf dem Nachbarhof.» Für den Nachbarhof ist ein kleiner Korb gezeichnet, für den eigenen Hof derselbe Korb vergrössert.', 'Ist das Bild höher und auch breiter?', r'Ist der Korb doppelt so hoch und doppelt so breit, so ist seine Fläche \(2 \cdot 2 = 4\)-mal so gross. Das Auge vergleicht die Flächen, und der Unterschied wirkt zu gross. Besser sind zwei gleich grosse Körbe neben einem.', "'Ist das Bild höher und auch breiter?'"),
  t(r'«So kommen wir zur Arbeit.» Im Kuchendiagramm stehen Velo \(40\,\%\), Zug \(45\,\%\) und Auto \(35\,\%\).', 'Durfte man mehrere Antworten geben?', r'\(40 + 45 + 35 = 120\), also \(120\,\%\). Wer mit Velo und Zug kommt, wurde wohl zweimal gezählt. Ein Kuchen zeigt immer die Teile eines Ganzen. Hier passt ein Balkendiagramm.', "'Durfte man mehrere Antworten geben?'"),
 ]),

 dict(id='k18', kompetenz='4.2-2', stufe='kern', titel='Kurierfahrten', rechner=True, lernen='p7',
  auftrag='Ein Velokurier wirbt mit diesem Balkendiagramm für sein Wachstum.', bild=balken('Balkendiagramm mit zwei Balken, Mai 84 und Juni 96, die Achse reicht von 80 bis 100', KURIER, 'Monat', 'Anzahl Fahrten', 100, 2, 80, 2, b=280, breit=0.24), teile=[
  t(r'Im Bild ist der Balken im Juni \(4\)-mal so hoch wie jener im Mai. Um wie viel Prozent sind die Fahrten in Wirklichkeit gestiegen? Runde auf eine Dezimale.', r'um \(14.3\,\%\)', r'Zunahme im Verhältnis zum Mai:\[ \frac{96 - 84}{84} \approx 0.143 = 14.3\,\% \]', "(KURIER['Juni'] - KURIER['Mai'])/KURIER['Mai']", terme=False),
  t('Bei welcher Zahl müsste die Achse beginnen, damit der Balken im Juni genau dreimal so hoch erscheint?', r'bei \(78\)', r'Gezeichnet ist nur, was über dem Anfang der Achse liegt. Jetzt beginnt sie bei \(80\), darum stehen \(96 - 80 = 16\) gegen \(84 - 80 = 4\). Neu soll sie bei \(s\) beginnen:\[ 96 - s = 3 \cdot (84 - s) \]\[ 96 - s = 252 - 3s \]\[ 2s = 156 \]\[ s = 78 \]Kontrolle: \(96 - 78 = 18\) und \(84 - 78 = 6\).', "(3*KURIER['Mai'] - KURIER['Juni'])/2", werte=dict(s='78')),
 ]),

 # ══ Kern 4.2-3: zwei Merkmale (3 Aufgaben, 10 Teile) ══════════════════════════════════════════════
 dict(id='k19', kompetenz='4.2-3', stufe='kern', titel='Zuordnen: Punktwolken', rechner=False, lernen='p8', bild=wolken(),
  auftrag='Welche Punktwolke erwartest du? Das zuerst genannte Merkmal gehört auf die horizontale Achse.', auswahl=[f'Bild {x}' for x in 'ABCD'], teile=[
  t('Seitenzahl und Masse von Taschenbüchern', 'Bild D', 'Mehr Seiten bedeuten mehr Papier, die Masse nimmt zu. Die Wolke steigt: ein positiver Zusammenhang.', "'Bild D'"),
  t('Hausnummer und Schuhgrösse von Erwachsenen', 'Bild C', 'Die beiden Merkmale haben nichts miteinander zu tun. Die Wolke hat keine Richtung: kein Zusammenhang.', "'Bild C'"),
  t('Gefahrene Strecke seit dem letzten Laden und Ladestand von gleichen Elektroautos', 'Bild A', 'Je weiter ein Auto gefahren ist, desto weniger Ladung bleibt. Die Wolke fällt: ein negativer Zusammenhang.', "'Bild A'"),
  t('Mittlere Aussentemperatur am Tag und Stromverbrauch einer Anlage, die im Winter heizt und im Sommer kühlt', 'Bild B', 'An kalten und an heissen Tagen braucht die Anlage viel Strom, dazwischen wenig. Es gibt einen Zusammenhang, aber keinen linearen: Die Wolke ist U-förmig.', "'Bild B'"),
 ]),

 dict(id='k20', kompetenz='4.2-3', stufe='kern', titel='Basilikum giessen', rechner=False, lernen='p8', karo=60, lang=True,
  auftrag='Acht gleiche Töpfe mit Basilikum bekamen jeden Tag verschieden viel Wasser. Nach vier Wochen wurde gemessen, wie hoch die Pflanzen sind.', bild=tabelle([['Wasser pro Tag [ml]'] + [str(x) for x, _ in GIESSEN], ['Höhe [cm]'] + [str(y) for _, y in GIESSEN]], True), teile=[
  t('Zeichne das Streudiagramm mit der Wassermenge auf der horizontalen Achse.', streu('Streudiagramm mit acht Punkten: Die Wolke steigt bis (100 | 20) und fällt danach', GIESSEN, (0, 180, 20), (0, 22, 2), 'Wasser pro Tag [ml]', 'Höhe [cm]', 1, 2),
    'Jeder Topf ist ein Punkt: Die erste Koordinate ist die Wassermenge, die zweite die Höhe der Pflanze.', 'len(GIESSEN) == 8', platz=0),
  t('Beschreibe den Zusammenhang. Ist er positiv oder negativ?', r'Weder noch: Bis etwa \(100\text{ ml}\) steigt die Wolke, danach fällt sie. Der Zusammenhang ist nichtlinear.', r'Bis \(100\text{ ml}\) gehört zu mehr Wasser eine höhere Pflanze, darüber eine kleinere. Ein Zusammenhang ist deutlich da, aber er hat nicht überall dieselbe Richtung.', 'next(x for (x, p), (_, q) in zip(GIESSEN, GIESSEN[1:]) if q < p)', terme=False),
  t(r'Lea hat nur die ersten vier Töpfe gemessen und folgert: «Je mehr Wasser, desto höher wird Basilikum.» Welche Höhe würde sie für \(120\text{ ml}\) erwarten, wenn es so weiterginge? Was ist an ihrem Schluss falsch?', r'\(26\text{ cm}\). Sie schliesst über den gemessenen Bereich hinaus.', r'In den ersten vier Töpfen kommen je \(20\text{ ml}\) mehr \(4\text{ cm}\) dazu. Von \(80\) auf \(120\text{ ml}\) wären es \(18 + 2 \cdot 4 = 26\text{ cm}\). Gemessen sind aber nur \(16\text{ cm}\). Leas Messungen sagen nur etwas über Mengen zwischen \(20\) und \(80\text{ ml}\) aus.', '18 + 2*(18 - 14)', terme=False),
 ]),

 dict(id='k21', kompetenz='4.2-3', stufe='kern', titel='Zuordnen: Was steckt dahinter?', rechner=False, lernen='p8',
  auftrag='In allen drei Fällen zeigt das Streudiagramm einen positiven Zusammenhang, aber das eine verursacht das andere nicht. Welche dritte Grösse erklärt ihn am besten?', auswahl=['Aussentemperatur', 'gefahrene Strecke', 'Uhrzeit', 'Einkommen'], teile=[
  t('Haushalte mit mehr Badezimmern geben mehr Geld für Ferien aus.', 'Einkommen', 'Wer mehr verdient, wohnt eher in einer grossen Wohnung mit mehreren Badezimmern und kann sich teurere Ferien leisten. Ein zusätzliches Badezimmer macht die Ferien nicht teurer.', "'Einkommen'"),
  t('An Tagen, an denen mehr Punsch verkauft wird, hat die Pannenhilfe mehr leere Autobatterien.', 'Aussentemperatur', 'Bei Kälte trinken die Leute mehr Punsch, und Batterien geben weniger Strom ab. Beides hängt von der Temperatur ab.', "'Aussentemperatur'"),
  t('Occasionsautos mit mehr Steinschlägen in der Frontscheibe haben stärker abgenutzte Bremsen.', 'gefahrene Strecke', 'Wer weit fährt, fängt mehr Steinschläge ein und bremst öfter. Die Steinschläge selber nutzen die Bremsen nicht ab.', "'gefahrene Strecke'"),
 ]),

 # ══ Kern 4.2-4: Diagramm wählen (2 Aufgaben, 8 Teile) ═════════════════════════════════════════════
 dict(id='k22', kompetenz='4.2-4', stufe='kern', titel='Zuordnen: Fragen im Tierpark', rechner=False, lernen='p9', lang=True,
  auftrag='Ein Tierpark wertet Daten aus. Welches Diagramm passt am besten zur Frage? Eine Art kann mehrmals vorkommen.', auswahl=['Balkendiagramm', 'Kuchendiagramm', 'Histogramm', 'Boxplots', 'Streudiagramm'], teile=[
  t(r'Wie sind die Flügelspannweiten von \(150\) gemessenen Störchen verteilt?', 'Histogramm', 'Eine Länge ist ein stetiges Merkmal, und gefragt ist die Form der Verteilung. Die Werte kommen in Klassen.', "'Histogramm'"),
  t('Fressen schwerere Pinguine mehr Fisch pro Tag?', 'Streudiagramm', 'Zu jedem Pinguin gehören zwei Zahlen, Körpermasse und Fischmenge. Die Daten sind bivariat, gefragt ist ihr Zusammenhang.', "'Streudiagramm'"),
  t('Bei welcher von drei Affenarten schwankt die Schlafdauer am meisten?', 'Boxplots', 'Drei Gruppen werden verglichen, gefragt ist die Streuung. In drei Boxplots über derselben Achse sieht man sie auf einen Blick: Spannweite und Länge der Box.', "'Boxplots'"),
  t('Welche Tiere haben die Gäste gesehen? Man durfte mehrere ankreuzen.', 'Balkendiagramm', r'Die Tiere sind Kategorien. Weil mehrere Antworten erlaubt sind, ergeben die Anteile zusammen mehr als \(100\,\%\). Ein Kuchendiagramm geht darum nicht.', "'Balkendiagramm'"),
 ]),

 dict(id='k23', kompetenz='4.2-4', stufe='kern', titel='Wohnungen einer Überbauung', rechner=False, lernen='p9', lang=True,
  auftrag=r'Von den \(60\) Wohnungen einer Überbauung ist die Anzahl Zimmer bekannt. Richtig oder falsch? Es können mehrere Aussagen richtig sein.', bild=tabelle([['Zimmer'] + [str(k) for k in ZIMMER], ['Anzahl Wohnungen'] + [str(h) for h in ZIMMER.values()]], True), teile=[
  t('Aus dieser Tabelle lässt sich ein Boxplot zeichnen.', 'Richtig', r'Die Anzahl Zimmer ist eine Zahl, und jeder einzelne Wert ist bekannt: \(6\)-mal ein Zimmer, \(15\)-mal zwei Zimmer und so weiter. Damit lassen sich Median und Quartile bestimmen.', 'sum(ZIMMER.values()) == 60'),
  t('Zeigt das Balkendiagramm relative statt absolute Häufigkeiten, so ändern sich die Grössenverhältnisse der Balken.', 'Falsch', r'Jede Anzahl wird durch dieselbe Zahl \(60\) geteilt. Der Balken für 2 Zimmer ist vorher und nachher \(2.5\)-mal so hoch wie der für 1 Zimmer: \(\frac{15}{6} = 2.5\) und \(\frac{25\,\%}{10\,\%} = 2.5\). Nur die Skala ändert sich.', 'not gleich((ZIMMER[2]/60)/(ZIMMER[1]/60), ZIMMER[2]/ZIMMER[1])'),
  t('Zu dieser Tabelle passt ein Streudiagramm, denn sie hat zwei Zeilen mit Zahlen.', 'Falsch', 'Von jeder Wohnung ist nur ein Merkmal bekannt, die Anzahl Zimmer. Die zweite Zeile zählt bloss, wie oft jeder Wert vorkommt. Für ein Streudiagramm braucht es zwei Merkmale je Wohnung, zum Beispiel Zimmer und Miete.', 'False'),
  t('Werden 4 und 5 Zimmer zu «4 und mehr» zusammengefasst, so lässt sich der Median immer noch bestimmen.', 'Richtig', r'Der Median liegt zwischen dem \(30.\) und dem \(31.\) Wert. Mit höchstens 2 Zimmern sind es \(6 + 15 = 21\) Wohnungen, mit höchstens 3 Zimmern \(21 + 21 = 42\). Der Median ist also \(3\), die grösseren Wohnungen braucht es dafür nicht einzeln. Den Boxplot kann man aber nicht mehr zeichnen: \(Q_3\) liegt zwischen dem \(45.\) und dem \(46.\) Wert, also bei den zusammengefassten Wohnungen, und auch das Maximum ist nicht mehr bekannt.', 'ZIMMER[1] + ZIMMER[2] < 30 and ZIMMER[1] + ZIMMER[2] + ZIMMER[3] >= 31'),
 ]),

 # ══ Vertiefung (4 Aufgaben, 13 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.2-1', stufe='vertiefung', titel='Zwei Kuchen, zwei Radien', rechner=True, lernen='p1', lang=True, terme=False,
  auftrag=r'Ein Betrieb hat an zwei Standorten gefragt, wie die Leute zu Mittag essen. In Zug haben \(200\) Personen geantwortet, ihr Kuchendiagramm hat den Radius \(6\text{ cm}\). Die Kreisflächen aller Standorte sollen im gleichen Verhältnis stehen wie die Anzahl Personen.', teile=[
  t(r'In Olten haben \(128\) Personen geantwortet. Wie gross muss der Radius dort sein?', r'\(4.8\text{ cm}\)', r'Die Fläche wächst mit dem Quadrat des Radius. Darum steht das Verhältnis der Personen unter der Wurzel:\[ \frac{r^2}{6^2} = \frac{128}{200} = 0.64 \]\[ r = 6 \cdot \sqrt{0.64} = 4.8 \]', '6*sqrt(128/200)', werte=dict(r='4.8')),
  t(r'Ein dritter Standort bekommt den Radius \(3\text{ cm}\). Wie viele Personen haben dort geantwortet?', r'\(50\)', r'Der Radius ist halb so gross wie in Zug, die Fläche also ein Viertel:\[ \left(\frac{3}{6}\right)^2 \cdot 200 = 50 \]', '(3/6)**2 * 200'),
  t(r'Jemand rechnet für Olten \(6\text{ cm} \cdot \frac{128}{200} = 3.84\text{ cm}\). Wie viel Prozent der Fläche von Zug hätte dieser Kreis, und wie viel Prozent müssten es sein? Runde auf ganze Prozent.', r'\(41\,\%\) statt \(64\,\%\)', r'Mit diesem Radius ist das Verhältnis der Flächen\[ \left(\frac{3.84}{6}\right)^2 = 0.64^2 \approx 0.41 \]Richtig wären \(\frac{128}{200} = 64\,\%\). Olten sähe viel zu klein aus.', '((6*128/200/6)**2, 128/200)'),
 ]),

 dict(id='v2', kompetenz='4.2-2', stufe='vertiefung', titel='Ein Chor, zwei Bilder', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r'Das Histogramm zeigt das Alter der \(28\) Mitglieder eines Chors, die Klassen sind \(5\) Jahre breit. Jetzt sollen die Klassen \(10\) Jahre breit werden.',
  bild=histogramm('Histogramm mit acht Klassen der Breite 5 von 20 bis 60 Jahren und den Anzahlen 1, 5, 6, 2, 2, 6, 5, 1', leiter(20, 60, 5), CHOR, 'Alter [Jahre]', 'Anzahl Mitglieder', 7, 1, werte=True), teile=[
  t(r'Die erste Klasse ist \(\left[20; 30\right[\). Gib die vier Anzahlen an.', r'\(6\), \(8\), \(8\), \(6\)', r'Je zwei benachbarte Säulen zusammenzählen: \(1 + 5 = 6\), \(6 + 2 = 8\), \(2 + 6 = 8\), \(5 + 1 = 6\).', 'zusammengefasst(CHOR, 2)'),
  t(r'Die erste Klasse ist \(\left[15; 25\right[\). Gib die fünf Anzahlen an.', r'\(1\), \(11\), \(4\), \(11\), \(1\)', r'Jetzt kommen andere Säulen zusammen. Unter \(20\) ist niemand: \(0 + 1 = 1\), \(5 + 6 = 11\), \(2 + 2 = 4\), \(6 + 5 = 11\), \(1 + 0 = 1\).', 'zusammengefasst((0, *CHOR, 0), 2)'),
  t('Vergleiche die Form der beiden neuen Histogramme. Welches gibt die Altersstruktur besser wieder?', 'Das erste ist unimodal, das zweite bimodal. Das zweite gibt die Altersstruktur besser wieder.',
    'Beide sind symmetrisch.' + tafel([(f'Klassen ab {a}', histogramm(f'Histogramm ab {a} Jahren mit den Anzahlen {", ".join(map(str, h))}', leiter(a, a + 10 * len(h), 10), h, 'Alter [Jahre]', 'Anzahl', 12, 2, 2, werte=True, b=200, h=170, links=28, rechts=12)) for a, h in ((20, (6, 8, 8, 6)), (15, (1, 11, 4, 11, 1)))], 2, 170)
    + 'Im feinen Histogramm sieht man zwei Gipfel: Es gibt eine jüngere und eine ältere Gruppe, dazwischen sind wenige. Das erste neue Histogramm legt je einen hohen und einen tiefen Teil in dieselbe Klasse und verwischt das Tal. Schon ein anderer Anfang der Klassen kann die Form verändern.',
    "form(zusammengefasst(CHOR, 2)) == 'symmetrisch und unimodal' and form(zusammengefasst((0, *CHOR, 0), 2)) == form(CHOR) == 'symmetrisch und bimodal'"),
 ]),

 dict(id='v3', kompetenz='4.2-3', stufe='vertiefung', titel='Vor und nach der Schulung', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Zehn Personen haben dasselbe Gerät zusammengebaut, einmal vor und einmal nach einer Schulung. Jeder Punkt ist eine Person. Auf der strichlierten Geraden \(y = x\) sind beide Zeiten gleich.',
  bild=streu('Streudiagramm mit zehn Punkten ' + ', '.join(f'({x} | {y})' for x, y in MONTAGE) + ' und der strichlierten Geraden y gleich x', MONTAGE, (8, 30, 1), (8, 30, 1), 'Zeit vorher [min]', 'Zeit nachher [min]', 2, 2, lambda f: f.teile.append(strecke(f.X(8), f.Y(8), f.X(30), f.Y(30), GRAU, 1.6, '6 4')), h=330), teile=[
  t('Wie viele Personen waren nachher schneller?', r'\(8\)', r'Schneller heisst \(y \lt x\). Diese Punkte liegen unter der Geraden, das sind \(8\). Ein Punkt liegt auf der Geraden (gleich schnell), einer darüber (langsamer).', '(sum(y < x for x, y in MONTAGE), sum(y == x for x, y in MONTAGE) == 1)', bedingung='y < x'),
  t('Wer hat am meisten Zeit gewonnen? Gib den Punkt und den Gewinn in Minuten an.', r'Es ist \(P(28 \mid 20)\), der Gewinn beträgt \(8\) Minuten.', r'Der Gewinn ist der vertikale Abstand des Punkts zur Geraden. Am grössten ist er beim Punkt ganz rechts: \(28 - 20 = 8\).', '(punkt(*max(MONTAGE, key=lambda p: p[0] - p[1])), max(x - y for x, y in MONTAGE))', werte=dict(P='[28, 20]')),
  t('Jemand sagt: «Der Zusammenhang ist positiv, also hat die Schulung die Zeiten verlängert.» Stimmt das? Begründe.', 'Nein. Positiv heisst hier nur: Wer vorher länger brauchte, brauchte eher auch nachher länger.',
    'Das Vorzeichen des Zusammenhangs sagt, in welche Richtung die Wolke verläuft. Ob die Zeiten kürzer wurden, zeigt der Vergleich mit der Geraden: Die meisten Punkte liegen darunter, die meisten Zeiten wurden also kürzer.', 'sum((x - a)*(y - b) for x, y in MONTAGE for a, b in MONTAGE) > 0 and sum(y < x for x, y in MONTAGE) > 5'),
 ]),

 dict(id='v4', kompetenz='4.2-4', stufe='vertiefung', titel='Zuordnen: Was lässt sich ablesen?', rechner=False, lernen='p9', lang=True,
  auftrag='Von denselben Messwerten gibt es ein Histogramm mit absoluten Häufigkeiten und einen Boxplot. Die Urliste ist verloren. Woraus lässt sich die Angabe ablesen? Eine Antwort darf mehrmals vorkommen.', auswahl=['nur aus dem Histogramm', 'nur aus dem Boxplot', 'aus beiden', 'aus keinem'], teile=[
  t('die Anzahl der Messwerte', 'nur aus dem Histogramm', 'Im Histogramm ergeben die Säulenhöhen zusammen die Anzahl. Der Boxplot sieht bei zehn und bei tausend Werten gleich aus.', "'nur aus dem Histogramm'"),
  t('die genaue Quartilsdifferenz', 'nur aus dem Boxplot', 'Sie ist die Länge der Box. Im Histogramm sieht man nur, in welcher Klasse ein Quartil liegt, nicht seinen genauen Wert.', "'nur aus dem Boxplot'"),
  t('ob es zwei Gipfel gibt', 'nur aus dem Histogramm', 'Gipfel sind hohe Säulen. Der Boxplot fasst je ein Viertel der Werte zusammen und verrät nicht, ob dazwischen eine Lücke ist.', "'nur aus dem Histogramm'"),
  t('der genaue Mittelwert', 'aus keinem', 'Dafür müsste man alle Werte zusammenzählen. Im Histogramm sind sie in Klassen verschwunden, im Boxplot sieht man nur fünf Kennzahlen. Der Strich in der Box ist der Median.', "'aus keinem'"),
 ]),

 # ══ Zusatz (1 Aufgabe, 3 Teile) ═══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='4.2-1', stufe='zusatz', titel='Wovon ist es ein Anteil?', rechner=True, lernen='p1', karo=50, lang=True, terme=False,
  auftrag=r'Eine Gärtnerei hat von zwei Blumensorten je \(400\) Samen gesät. Von Sorte 1 sind \(300\) gekeimt, \(165\) davon haben geblüht. Von Sorte 2 sind \(120\) gekeimt, \(84\) davon haben geblüht.', teile=[
  t('Wie viel Prozent der gekeimten Pflanzen haben geblüht? Und wie viel Prozent der gesäten Samen? Rechne für beide Sorten.', r'von den gekeimten: \(55\,\%\) und \(70\,\%\); von den gesäten: \(41.25\,\%\) und \(21\,\%\)', r'Die Anzahl blühender Pflanzen bleibt gleich, das Ganze ändert sich. Sorte 1: \(\frac{165}{300} = 55\,\%\) und \(\frac{165}{400} = 41.25\,\%\). Sorte 2: \(\frac{84}{120} = 70\,\%\) und \(\frac{84}{400} = 21\,\%\).',
    "(SAMEN['eins'][2]/SAMEN['eins'][1], SAMEN['zwei'][2]/SAMEN['zwei'][1], SAMEN['eins'][2]/SAMEN['eins'][0], SAMEN['zwei'][2]/SAMEN['zwei'][0])"),
  t(r'Zeichne für jede Sorte einen Balken, der \(100\,\%\) der gesäten Samen darstellt. Unterteile ihn in «geblüht», «nur gekeimt» und «nicht gekeimt».', samenbild(), r'Sorte 1: \(41.25\,\%\) geblüht, \(\frac{300 - 165}{400} = 33.75\,\%\) nur gekeimt, \(\frac{400 - 300}{400} = 25\,\%\) nicht gekeimt.<br>Sorte 2: \(21\,\%\) geblüht, \(\frac{120 - 84}{400} = 9\,\%\) nur gekeimt, \(\frac{400 - 120}{400} = 70\,\%\) nicht gekeimt.<br>Beide Balken sind gleich hoch, weil beide \(100\,\%\) zeigen.', "SAMEN['eins'][0] == SAMEN['zwei'][0] == 400", platz=0),
  t(r'Der Katalog wirbt für Sorte 2: «\(70\,\%\) blühen!» Schreib den Satz so um, dass er nicht täuscht. Bei welcher Sorte bekommst du aus gleich vielen Samen mehr Blüten?', r'«\(70\,\%\) der gekeimten Pflanzen blühen.» Mehr Blüten gibt Sorte 1.', r'Beim Anteil muss stehen, was das Ganze ist. Wer Samen kauft, fragt nach dem Anteil der gesäten Samen: \(41.25\,\%\) bei Sorte 1 und \(21\,\%\) bei Sorte 2. Sorte 2 blüht zwar öfter, wenn sie einmal gekeimt ist, keimt aber selten.', "(SAMEN['zwei'][2]/SAMEN['zwei'][1], SAMEN['eins'][2] > SAMEN['zwei'][2])"),
 ]),

 # ══ Anwendungen (5 Aufgaben, 13 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.2-1, 4.2-4', stufe='anwendung', niveau='einfach', titel='Blumen auf dem Flachdach', rechner=False, lernen='p1', karo=55, lang=True,
  auftrag='Auf einem begrünten Flachdach wurden die Pflanzen auf einer kleinen Fläche ausgezählt.', bild=strichliste(), teile=[
  t('Zeichne ein Balkendiagramm mit den absoluten Häufigkeiten.', balken('Balkendiagramm: Thymian 9, Nelke 6, Fetthenne 12, Natternkopf 3', DACH, 'Pflanzenart', 'Anzahl', 13, 1, text=2),
    r'Ein Fünferbündel zählt \(5\). Es sind \(9\), \(6\), \(12\) und \(3\) Pflanzen. Die Achse beginnt bei null, die Balken sind gleich breit und haben Lücken, denn die Arten sind Kategorien.', "DACH['Thymian'] == 9 and DACH['Fetthenne'] == 12", platz=0),
  t(r'Zwei Jahre später stehen auf derselben Fläche \(50\) Pflanzen, darunter \(15\) Nelken. Um wie viele Prozentpunkte ist der Anteil der Nelken gestiegen?', r'um \(10\) Prozentpunkte', r'Zuerst waren es \(9 + 6 + 12 + 3 = 30\) Pflanzen. Der Anteil der Nelken war \(\frac{6}{30} = 20\,\%\), jetzt ist er \(\frac{15}{50} = 30\,\%\). Der Unterschied ist \(30 - 20 = 10\). Den Unterschied zweier Prozentzahlen gibt man in Prozentpunkten an. Bezogen auf die \(20\,\%\) am Anfang wäre es eine Zunahme um \(\frac{10}{20} = 50\,\%\).', "15/50*100 - DACH['Nelke']/sum(DACH.values())*100"),
 ]),

 dict(id='a2', kompetenz='4.2-3', stufe='anwendung', niveau='mittel', titel='Wie altern die Akkus?', rechner=False, lernen='p8', lang=True,
  auftrag='Eine Werkstatt hat bei zwölf Transportern desselben Typs das Alter des Akkus und die verbliebene Kapazität gemessen. Durch die Punktwolke ist eine Gerade gelegt.',
  bild=streu('Streudiagramm mit zwölf Punkten, die leicht um eine fallende Gerade streuen. Die Gerade geht durch (0 | 100) und (10 | 75)', AKKU, (0, 10, 1), (70, 100, 5), 'Alter [Jahre]', 'Kapazität [%]', 1, 1, lambda f: f.teile.append(strecke(f.X(0), f.Y(100), f.X(10), f.Y(75), ORANGE, 2)), h=250), teile=[
  t('Wie viele Prozentpunkte Kapazität gehen nach der Geraden pro Jahr verloren?', r'\(2.5\) Prozentpunkte', r'Die Gerade geht durch \((0 \mid 100)\) und \((10 \mid 75)\). In \(10\) Jahren sinkt sie um \(100 - 75 = 25\) Prozentpunkte, pro Jahr um \(\frac{25}{10} = 2.5\).', '(100 - 75)/10', werte=dict(P=['[0, 100]', '[10, 75]'])),
  t(r'Unter \(80\,\%\) wird der Akku ersetzt. Nach wie vielen Jahren ist das nach der Geraden der Fall?', r'nach \(8\) Jahren', r'Bis \(80\,\%\) fehlen \(100 - 80 = 20\) Prozentpunkte. Pro Jahr sind es \(2.5\), also \(20 : 2.5 = 8\) Jahre. Im Diagramm liest du dasselbe ab: Bei \(8\) Jahren schneidet die Gerade die Linie bei \(80\,\%\).', '(100 - 80)/2.5'),
  t(r'Ein dreizehnter Transporter hat einen \(4\) Jahre alten Akku mit \(76\,\%\) Kapazität. Wie weit liegt er unter der Geraden? Gehört er zur Punktwolke?', r'\(14\) Prozentpunkte. Er ist ein Ausreisser.', r'Nach der Geraden wären es \(100 - 4 \cdot 2.5 = 90\), also \(90\,\%\). Der Unterschied ist \(90 - 76 = 14\). Die zwölf anderen Punkte liegen alle nahe bei der Geraden, keiner auch nur \(3\) Prozentpunkte daneben. Diesen Akku sollte man genauer ansehen.', '(100 - 4*2.5 - 76, max(abs(k - (100 - 2.5*x)) for x, k in AKKU) < 3)'),
 ]),

 dict(id='a3', kompetenz='4.2-2', stufe='anwendung', niveau='mittel', titel='Ein Museum, zwei Kurven', rechner=False, lernen='p7', lang=True,
  auftrag='Ein Museum zeigt die Besuche der letzten sieben Jahre. Bild A steht im Jahresbericht, Bild B in einem kritischen Leserbrief.', bild=museumsbilder(), teile=[
  t(r'Lies in Bild A ab: Um wie viel Prozent sind die Besuche von Jahr \(1\) bis Jahr \(7\) gestiegen?', r'um \(20\,\%\)', r'Es waren \(50\) Tausend und zuletzt \(60\) Tausend:\[ \frac{60 - 50}{50} = 0.2 = 20\,\% \]', '(MUSEUM[-1] - MUSEUM[0])/MUSEUM[0]'),
  t('Beide Bilder zeigen dieselben Zahlen. Nenne zwei Unterschiede in der Darstellung, und sag, wie sie wirken.', 'andere Skala und anderes Seitenverhältnis: A lässt den Anstieg gross wirken, B klein',
    r'<strong>Skala:</strong> In A reicht die vertikale Achse nur von \(50\) bis \(60\), der Anstieg füllt das ganze Bild. In B reicht sie von \(0\) bis \(100\), die Linie wird flach.<br><strong>Seitenverhältnis:</strong> A ist schmal und hoch, B breit und niedrig. Das macht die Linie in A zusätzlich steiler.<br>Keines der Bilder ist falsch gezeichnet. Entscheidend ist, die Achse zu lesen.', 'MUSEUM[0] == 50 and MUSEUM[-1] == 60'),
  t('Jemand will mit denselben Daten behaupten: «Die Besuche gehen zurück.» Welche zwei aufeinanderfolgenden Jahre würde er zeigen? Was ist daran unredlich?', r'Jahr \(3\) und Jahr \(4\). Der Ausschnitt ist so gewählt, dass er dem ganzen Verlauf widerspricht.', r'Von Jahr \(3\) auf Jahr \(4\) sinken die Besuche von \(55\) auf \(53\) Tausend. Es ist der einzige Rückgang in sieben Jahren. Wer nur dieses Stück zeigt, verschweigt den Anstieg davor und danach.', '(*[(i + 1, i + 2) for i in range(6) if MUSEUM[i + 1] < MUSEUM[i]][0], sum(MUSEUM[i + 1] < MUSEUM[i] for i in range(6)) == 1)'),
 ]),

 dict(id='a4', kompetenz='4.2-1, 4.2-2', stufe='anwendung', niveau='mittel', titel='Zwei Drehbänke', rechner=True, lernen='p3', karo=55, lang=True,
  auftrag=r'Zwei Drehbänke fertigen Bolzen. Gemessen wurden \(20\) Bolzen von Bank 1 und \(50\) von Bank 2. Brauchbar sind Durchmesser von \(11.96\text{ mm}\) bis unter \(12.04\text{ mm}\), alle anderen Bolzen sind Ausschuss.',
  bild=tabelle([['Durchmesser [mm]', 'Bank 1', 'Bank 2']] + [[rf'\(\left[{a:.2f}; {b:.2f}\right{"]" if b == 12.06 else "["}\)', str(p), str(q)] for a, b, p, q in zip(MG, MG[1:], M1, M2)]), teile=[
  t('Lars sagt: «Bank 2 ist schlechter, sie hat mehr Ausschuss.» Berechne für beide Bänke den Anteil Ausschuss und nimm Stellung.', r'\(15\,\%\) bei Bank 1, \(10\,\%\) bei Bank 2. Lars hat nicht recht.', r'Ausserhalb des brauchbaren Bereichs liegen genau die erste und die letzte Klasse. Bank 1: \(1 + 2 = 3\) von \(20\), das sind \(\frac{3}{20} = 15\,\%\). Bank 2: \(2 + 3 = 5\) von \(50\), das sind \(\frac{5}{50} = 10\,\%\). Bei verschieden grossen Stichproben zählen die Anteile, nicht die Anzahlen.', '((M1[0] + M1[-1])/sum(M1), (M2[0] + M2[-1])/sum(M2))'),
  t('Damit man die Bänke vergleichen kann, sollen die Histogramme relative Häufigkeiten zeigen. Zeichne das Histogramm für Bank 1.', histogramm('Histogramm mit sechs Klassen der Breite 0.02 Millimeter und den Höhen 5, 20, 30, 30, 5 und 10 Prozent', MG, tuple(5 * h for h in M1), 'Durchmesser [mm]', 'Anteil [%]', 35, 5, xform='{:.2f}'.format, rechts=22),
    r'Jeder Bolzen von Bank 1 zählt \(\frac{1}{20} = 5\,\%\). Die Höhen sind \(5\,\%\), \(20\,\%\), \(30\,\%\), \(30\,\%\), \(5\,\%\) und \(10\,\%\). Zusammen sind es \(100\,\%\). Bei Bank 2 zählt jeder Bolzen \(\frac{1}{50} = 2\,\%\). In beiden Histogrammen ergeben die Höhen zusammen \(100\,\%\), darum lassen sie sich vergleichen.', 'sum(M1) == 20', platz=0),
 ]),

 dict(id='a5', kompetenz='4.2-1, 4.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Zwei Betonmischungen', rechner=False, lernen='p4', karo=40, lang=True,
  auftrag=r'Von zwei Betonmischungen wurden je elf Würfel gepresst. Gemessen wurde die Druckfestigkeit in \(\frac{\text{N}}{\text{mm}^2}\).<br>Mischung 1: ' + reihe(BETON1) + '<br>Mischung 2: ' + reihe(BETON2), teile=[
  t('Bestimme für beide Mischungen Minimum, unteres Quartil, Median, oberes Quartil und Maximum.', r'Mischung 1: \(28\), \(33\), \(36\), \(39\), \(47\)<br>Mischung 2: \(32\), \(34\), \(36\), \(38\), \(40\)',
    r'Ranglisten:<br>' + reihe(sorted(BETON1)) + '<br>' + reihe(sorted(BETON2)) + r'<br>Bei elf Werten ist der Median der \(6.\) Wert. Er gehört zu keiner Hälfte. Jede Hälfte hat fünf Werte, das untere Quartil ist der \(3.\), das obere der \(9.\) Wert.', '(*fuenf(BETON1), *fuenf(BETON2))'),
  t('Zeichne beide Boxplots über derselben Achse. Prüfe zuerst, ob es Ausreisser gibt (mehr als \\(1.5 \\cdot \\text{QD}\\) unter dem unteren oder über dem oberen Quartil).', boxplots('Zwei Boxplots über einer Achse von 26 bis 48. Mischung 1: 28, 33, 36, 39, 47. Mischung 2: 32, 34, 36, 38, 40', [('Mischung 1', *fuenf(BETON1)), ('Mischung 2', *fuenf(BETON2))], 26, 48, 1, 'Druckfestigkeit [N/mm²]', 4),
    r'Mischung 1: Die Box ist \(39 - 33 = 6\) lang, die Grenzen sind \(33 - 1.5 \cdot 6 = 24\) und \(39 + 1.5 \cdot 6 = 48\). Mischung 2: \(38 - 34 = 4\), Grenzen \(34 - 1.5 \cdot 4 = 28\) und \(38 + 1.5 \cdot 4 = 44\). Alle Werte liegen innerhalb, es gibt keine Ausreisser.', 'all(grenzen(b)[0] <= min(b) and max(b) <= grenzen(b)[1] for b in (BETON1, BETON2))', platz=0),
  t(r'Für eine Stütze muss jeder Würfel mindestens \(30\,\frac{\text{N}}{\text{mm}^2}\) aushalten. Welche Mischung wählst du? Begründe mit den Boxplots.', r'Mischung 2: Alle Werte liegen über \(30\), und sie streuen weniger.', r'Die Mediane sind gleich, beide \(36\). Den Unterschied macht die Streuung: Bei Mischung 1 liegt der kleinste Wert bei \(28\), also unter \(30\). Bei Mischung 2 ist der kleinste Wert \(32\), und Box und Antennen sind kürzer. Sie ist zuverlässiger. Dass Mischung 1 den höchsten Einzelwert hat, hilft hier nicht.', '(30, min(BETON2) >= 30 > min(BETON1))'),
 ]),
]

# Platz auf dem Aufgabenblatt: Hier wird viel abgelesen und wenig umgeformt, die Schätzung des Erzeugers wäre zu gross.
# Zuordnen: Die Antwort steht auf der Linie. Richtig/Falsch: eine Zeile Begründung. Mit Karofeld: Gerechnet wird dort.
# Sonst eine Zeile und etwas mehr, wenn abgesetzt gerechnet wird.
for _a in AUFGABEN:
    for _t in _a['teile']:
        _t.setdefault('platz', 0 if 'auswahl' in _a else 4 if _t['resultat'] in ('Richtig', 'Falsch') else 4 if 'karo' in _a else 7 + 2 * ('\\[' in _t['loesung']))
