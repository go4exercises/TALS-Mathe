r"""Raumbilder für die Lernpfade der Geometrie (4.1 bis 4.3), Ergänzung zu lernpfad_bild.py.

  Koerperbild(massstab, winkel, kurz)   Schrägbild aus Eckpunkten: rechnet selbst, welche Kanten verdeckt sind; dazu Drehkörper, Würfelbauten, rechte
                                        Winkel, Winkelbögen und Beschriftungen, die sich eine freie Stelle suchen
  Blatt                                 dasselbe für ebene Zeichnungen; netz(...) Netze, flach(...) Dreiecke und Schnitte in wahrer Grösse
  quader_ecken, pyramide_ecken, prisma_ecken   Eckpunkte mit Namen

Regeln wie in lernpfad_bild.py: jedes Bild gross ansehen. Vorbilder für den Gebrauch: lernpfad_s4_1.py.
"""
import math

import numpy as np

from lernpfad_bild import BLAU, GITTER, GRAU, ORANGE, ROT, SCHWARZ, Raum, figur, kreis, name, schrift, strecke


VOLL, FEIN = 2, 1.4                                              # Strichdicken: Körperkanten, Hilfslinien


class Blatt:
    """Zeichenfläche in Längeneinheiten (x nach rechts, y nach oben, massstab Pixel je Einheit). Die Grösse ergibt sich aus dem Gezeichneten,
    und Beschriftungen suchen sich am Schluss selbst den freien Platz neben ihrem Punkt oder ihrer Strecke."""
    def __init__(self, massstab=20):
        self.m, self.teile, self.spur, self.marken, self.ecken = massstab, [], [], [], {}

    def bild(self, P):
        return self.m * P[0], -self.m * P[1]

    def punkt_von(self, P):
        return np.array(self.ecken[P] if isinstance(P, str) else P, float)

    def p(self, P):
        return self.bild(self.punkt_von(P))

    def _spur(self, a, b):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2))
        self.spur += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]

    def zug(self, punkte, farbe=BLAU, dicke=VOLL, art='', zu=False, fuellung=0.0, linie=True):
        """Streckenzug durch Punkte; zu schliesst ihn, fuellung tönt ihn (Deckkraft)."""
        q = [self.p(P) for P in punkte]
        d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + ('Z' if zu else '')
        if fuellung:
            self.teile.append(f'<path d="{d}" fill="{farbe}" fill-opacity="{fuellung}"/>')
        if linie:
            strich = f' stroke-dasharray="{art}"' if art else ''
            self.teile.append(f'<path d="{d}" fill="none" stroke="{farbe}" stroke-width="{dicke}" stroke-linejoin="round" stroke-linecap="round"{strich}/>')
        for a, b in zip(q, q[1:] + q[:1] * zu):
            if linie:
                self._spur(a, b)
            else:
                self.ausdehnung = getattr(self, 'ausdehnung', []) + [a, b]

    def strecke(self, paar, farbe=BLAU, dicke=VOLL, art=''):
        """paar: 'AG' oder zwei Punkte."""
        self.zug(list(paar), farbe, dicke, art)

    def verdeckt(self, paar, farbe=BLAU):
        self.strecke(paar, farbe, FEIN, '5 4')

    def pfeil(self, a, b, farbe=GRAU, dicke=1.3):
        (x, y), (u, v) = self.p(a), self.p(b)
        self.teile.append(strecke(x, y, u, v, farbe, dicke, pfeil=True))
        self._spur((x, y), (u, v))

    def _richtungen(self, P, A, B):
        P, A, B = map(self.punkt_von, (P, A, B))
        return P, (A - P) / np.linalg.norm(A - P), (B - P) / np.linalg.norm(B - P)

    def recht(self, P, A, B, laenge=0.6, farbe=ROT):
        """Zeichen für den rechten Winkel bei P zwischen PA und PB, im Raum richtig verzerrt."""
        P, u, v = self._richtungen(P, A, B)
        self.zug([P + laenge * u, P + laenge * (u + v), P + laenge * v], farbe, 1.5)

    def winkel(self, P, A, B, text='', radius=1.2, farbe=ORANGE, abstand=11, index=''):
        """Winkelbogen bei P von PA nach PB (im Raum als Kreisbogen in der Ebene PAB); text steht aussen am Bogen."""
        P, u, v = self._richtungen(P, A, B)
        w = v - np.dot(u, v) * u
        w, bis = w / np.linalg.norm(w), math.acos(np.clip(np.dot(u, v), -1, 1))
        n = [P + radius * (math.cos(bis * i / 24) * u + math.sin(bis * i / 24) * w) for i in range(25)]
        self.zug([P, *n], farbe, 0, zu=True, fuellung=0.12, linie=False)
        self.zug(n, farbe, 1.8)
        if text:
            (x, y), (a, b) = self.p(n[12]), self.p(P)
            l = math.hypot(x - a, y - b)
            self.marken.append(dict(x=x, y=y, text=text, farbe=farbe, art='name', index=index, d=[abstand, abstand + 4], weg=((x - a) / l, (y - b) / l), eng=True))

    def punkt(self, P, name_='', farbe=SCHWARZ, r=3, **mehr):
        x, y = self.p(P)
        self.teile.append(kreis(x, y, r, farbe, 1, farbe))
        self._spur((x - 1, y), (x + 1, y))
        if name_:
            self.name(P, name_, farbe, **mehr)

    def name(self, P, text, farbe=SCHWARZ, index='', weg=None, d=(12, 15, 18)):
        x, y = self.p(P)
        self.marken.append(dict(x=x, y=y, text=text, farbe=farbe, art='name', index=index, d=d, weg=weg))

    def namen(self, folge, farbe=SCHWARZ, ohne=''):
        """Eckpunkte mit ihrem Buchstaben beschriften."""
        for c in folge:
            if c not in ohne:
                self.name(c, c, farbe)

    def mass(self, paar, text, farbe=SCHWARZ, art='zahl', index='', seite=None, bei=(0.5, 0.42, 0.58, 0.34, 0.66)):
        """Länge an eine Strecke schreiben: art='zahl' aufrecht (5 cm), art='name' kursiv (a). seite: +1/−1 erzwingt eine Seite."""
        (x, y), (u, v) = map(self.p, paar)
        l = math.hypot(u - x, v - y)
        self.marken.append(dict(strecke=(x, y, u, v), normale=(-(v - y) / l, (u - x) / l), text=text, farbe=farbe, art=art, index=index, seite=seite, bei=bei))

    def text(self, P, text, farbe=SCHWARZ, groesse=13, anker='middle', stil=''):
        """Fester Text ohne Platzsuche."""
        x, y = self.p(P)
        self.teile.append(schrift(x, y + 4.5, text, farbe, groesse, anker, stil))
        b = len(text) * groesse * 0.29
        links = {'middle': x - b, 'start': x, 'end': x - 2 * b}[anker]
        self.spur += [(links + 2 * b * i / 8, y + j) for i in range(9) for j in (-6, 0, 6)]

    def karo(self, x0, x1, y0, y1, schritt=0.5):
        """Karopapier hinter die Zeichnung legen."""
        n = lambda a, b: [a + i * schritt for i in range(round((b - a) / schritt) + 1)]
        d = ''.join('M{:.1f} {:.1f}V{:.1f}'.format(*self.bild((x, y0)), self.bild((x, y1))[1]) for x in n(x0, x1))
        d += ''.join('M{:.1f} {:.1f}H{:.1f}'.format(*self.bild((x0, y)), self.bild((x1, y))[0]) for y in n(y0, y1))
        self.teile.insert(0, f'<path d="{d}" stroke="{GITTER}" stroke-width="0.8" fill="none"/>')
        self.ausdehnung = getattr(self, 'ausdehnung', []) + [self.bild((x0, y0)), self.bild((x1, y1))]

    def _setze(self):
        spur = np.array(self.spur or [(0, 0)])
        mitte = spur.mean(axis=0)
        kaesten, aus = [], []
        # feste Buchstaben zuerst, Längen danach: Längen haben mehr Ausweichstellen
        for k in sorted(self.marken, key=lambda k: ('strecke' in k, not k.get('eng'))):
            gross = 15 if k['art'] == 'name' else 13
            hb = (0.31 if k['art'] == 'name' else 0.285) * gross * (len(k['text']) + 0.6 * len(k.get('index', '')))
            hh = gross * 0.38
            orte = []
            if 'strecke' in k:
                x, y, u, v = k['strecke']
                nx, ny = k['normale']
                for rang, t_ in enumerate(k['bei']):
                    for s in (1, -1) if k['seite'] is None else (k['seite'],):
                        innen = (nx * s * (mitte[0] - (x + u) / 2) + ny * s * (mitte[1] - (y + v) / 2)) > 0
                        for d in (0, 3, 6):
                            r = abs(nx) * hb + abs(ny) * hh + 5 + d
                            orte.append((x + (u - x) * t_ + s * nx * r, y + (v - y) * t_ + s * ny * r, rang * 1.5 + d * 0.5 + 4 * innen))
            else:
                w = k['weg'] or (k['x'] - mitte[0], k['y'] - mitte[1])
                l = math.hypot(*w) or 1
                for i in range(24):
                    a = (math.cos(math.pi * i / 12), math.sin(math.pi * i / 12))
                    schief = 1 - (a[0] * w[0] + a[1] * w[1]) / l
                    for d in k['d']:
                        r = d + abs(a[0]) * max(0, hb - 5)
                        orte.append((k['x'] + a[0] * r, k['y'] + a[1] * r, schief * (8 if k.get('eng') or k['weg'] else 1.2) + (d - k['d'][0]) * 0.4))
            def kosten(o):
                x, y, preis = o
                nah = np.sum((abs(spur[:, 0] - x) < hb + 2.5) & (abs(spur[:, 1] - y) < hh + 2.5))
                fast = np.sum((abs(spur[:, 0] - x) < hb + 5) & (abs(spur[:, 1] - y) < hh + 5))
                stoss = sum(abs(x - a) < hb + c + 3 and abs(y - b) < hh + e + 3 for a, b, c, e in kaesten)
                return preis + 3 * nah + 0.35 * fast + 60 * stoss
            x, y, _ = min(orte, key=kosten)
            kaesten.append((x, y, hb, hh))
            aus.append(name(x, y + gross * 0.33, k['text'], k['farbe'], 15, index=k.get('index', '')) if k['art'] == 'name'
                       else schrift(x, y + 4.5, k['text'], k['farbe'], 13))
        return aus, kaesten

    def fertig(self, alt, rand=7, breite=None):
        """SVG; breite legt die Breite der viewBox fest (gleich grosse Kacheln in einer Tafel)."""
        aus, kaesten = self._setze()
        orte = self.spur + getattr(self, 'ausdehnung', []) + [(a + s * c, b + s * d) for a, b, c, d in kaesten for s in (-1, 1)]
        x0, x1, y0, y1 = min(x for x, _ in orte), max(x for x, _ in orte), min(y for _, y in orte), max(y for _, y in orte)
        b, h = x1 - x0 + 2 * rand, y1 - y0 + 2 * rand
        dx = (max(breite, b) - b) / 2 if breite else 0
        return figur(alt, max(b, breite or 0), h, f'<g transform="translate({rand - x0 + dx:.1f} {rand - y0:.1f})">', *self.teile, *aus, '</g>')


class Koerperbild(Blatt):
    """Schrägbild mit denselben Achsen wie Raum: x nach vorn, y nach rechts, z nach oben. Was verdeckt ist, wird aus der Blickrichtung
    gerechnet. winkel=45, kurz=0.5 ist das übliche Schrägbild; winkel=90 blickt genau von vorn, etwas von oben (für Drehkörper)."""
    def __init__(self, massstab=20, winkel=45, kurz=0.5):
        super().__init__(massstab)
        self.raum = Raum((0, 0), massstab, winkel, kurz)
        self.blick = np.array([1, self.raum.sx, self.raum.sy])

    def bild(self, P):
        return self.raum.p(*P)

    def polyeder(self, ecken, flaechen, farbe=BLAU, ton=True, dicke=VOLL, hinten=True):
        """Konvexer Körper: ecken {Name: Punkt}, flaechen ['ABCD', …]. Kanten ohne sichtbare Fläche werden gestrichelt."""
        self.ecken.update({k: np.array(v, float) for k, v in ecken.items()})
        mitte = np.mean([self.ecken[k] for k in ecken], axis=0)
        kanten, sicht = {}, []
        for f in flaechen:
            q = [self.ecken[c] for c in f]
            n = np.cross(q[1] - q[0], q[2] - q[1])
            n = n if np.dot(n, q[0] - mitte) > 0 else -n
            vorn = np.dot(n, self.blick) > 1e-9
            if vorn:
                sicht.append((f, n / np.linalg.norm(n)))
            for a, b in zip(f, f[1:] + f[0]):
                k = ''.join(sorted(a + b))
                kanten[k] = kanten.get(k, False) or vorn
        for f, n in sicht if ton else ():                        # Licht von links oben: rechte Seite dunkler
            self.zug(f, farbe, 0, zu=True, fuellung=round(0.07 + 0.07 * max(0, n[1]) - 0.03 * max(0, n[2]), 3), linie=False)
        for k, vorn in sorted(kanten.items(), key=lambda kv: kv[1]):
            if vorn:
                self.strecke(k, farbe, dicke)
            elif hinten:
                self.verdeckt(k, farbe)
        return self

    def drehkoerper(self, unten, r1, r2, h, farbe=BLAU, ton=True):
        """Zylinder (r1 = r2), Kegel (r2 = 0) oder Kegelstumpf mit senkrechter Achse; unten = Mittelpunkt der Grundfläche."""
        M = np.array(unten, float)
        kreis_ = lambda r, z, von, bis: [M + (r * math.cos(t_), r * math.sin(t_), z) for t_ in np.linspace(von, bis, 73)]
        # sichtbar, wo h(cos t + sx sin t) + (r1 − r2) sy > 0
        amp, phase = h * math.hypot(1, self.blick[1]), math.atan2(self.blick[1], 1)
        halb = math.acos(np.clip(-(r1 - r2) * self.blick[2] / amp, -1, 1))
        von, bis = phase - halb, phase + halb
        if ton:
            self.zug(kreis_(r1, 0, von, bis) + kreis_(r2, h, bis, von), farbe, 0, zu=True, fuellung=0.09, linie=False)
        if r1:
            self.zug(kreis_(r1, 0, bis, von + 2 * math.pi), farbe, FEIN, '5 4')
            self.zug(kreis_(r1, 0, von, bis), farbe)
        if r2:
            self.zug(kreis_(r2, h, 0, 2 * math.pi), farbe, zu=True, fuellung=0.05 if ton else 0)
        for t_ in (von, bis):
            self.strecke((kreis_(r1, 0, t_, t_)[0], kreis_(r2, h, t_, t_)[0]), farbe)
        return self

    def wuerfelbau(self, zellen, farbe=BLAU):
        """Undurchsichtiger Körper aus Einheitswürfeln; zellen = Menge von (x, y, z) mit der hinteren linken unteren Ecke."""
        zellen, seiten = set(zellen), []
        for x, y, z in zellen:
            for n, q in (((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((0, 1, 0), [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)]),
                         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)])):
                if (x + n[0], y + n[1], z + n[2]) not in zellen:
                    ecken = [np.array((x + a, y + b, z + c), float) for a, b, c in q]
                    seiten.append((np.dot(np.mean(ecken, axis=0), self.blick), n, ecken))
        for _, n, ecken in sorted(seiten, key=lambda s: s[0]):
            d = 'M' + 'L'.join('{:.1f} {:.1f}'.format(*self.bild(q)) for q in ecken) + 'Z'
            deck = {(1, 0, 0): 0.13, (0, 1, 0): 0.30, (0, 0, 1): 0.04}[n]
            self.teile.append(f'<path d="{d}" fill="#fff"/><path d="{d}" fill="{farbe}" fill-opacity="{deck}" stroke="{farbe}" stroke-width="1.5" stroke-linejoin="round"/>')
            for a, b in zip(ecken, ecken[1:] + ecken[:1]):
                self._spur(self.bild(a), self.bild(b))
        return self


def quader_ecken(b, t_, h, o=(0, 0, 0)):
    """Ecken ABCDEFGH: b nach rechts (AB), t_ nach hinten (BC), h nach oben (AE); A vorn links unten, E über A."""
    x, y, z = o
    boden = [(x + t_, y, z), (x + t_, y + b, z), (x, y + b, z), (x, y, z)]
    return dict(zip('ABCDEFGH', boden + [(p, q, z + h) for p, q, _ in boden]))


QUADER = ['ABCD', 'EFGH', 'ABFE', 'BCGF', 'CDHG', 'DAEH']


def pyramide_ecken(boden, spitze, namen='ABCDEF', oben='S'):
    """Ecken und Flächen einer Pyramide über einem Vieleck (Punkte im Boden als (vorn, rechts))."""
    n = namen[:len(boden)]
    e = {k: (*q, 0) for k, q in zip(n, boden)}
    return {**e, oben: spitze}, [n] + [a + b + oben for a, b in zip(n, n[1:] + n[0])]


def prisma_ecken(boden, h, namen='ABCDEFGHIJKL', schub=(0, 0)):
    """Gerades Prisma (schub verschiebt die Deckfläche: schiefes Prisma) über einem Vieleck im Boden."""
    k = len(boden)
    u, o = namen[:k], namen[k:2 * k]
    e = {**{c: (*q, 0) for c, q in zip(u, boden)}, **{c: (q[0] + schub[0], q[1] + schub[1], h) for c, q in zip(o, boden)}}
    return e, [u, o] + [u[i] + u[(i + 1) % k] + o[(i + 1) % k] + o[i] for i in range(k)]


def netz(alt, flaechen, massstab=16, masse=(), fuellung=0.09, breite=None, karo=None, zahlen=()):
    """Netz aus Vielecken [(x, y), …]: Falzkanten (in zwei Vielecken) fein gestrichelt, Ränder ausgezogen. masse: ((P, Q), Text[, Seite, Stellen]), zahlen: (Punkt, Text)."""
    bl, kanten = Blatt(massstab), {}
    schluessel = lambda P: (round(P[0], 6), round(P[1], 6))
    if karo:
        bl.karo(*karo)
    for f in flaechen:
        bl.zug(f, BLAU, 0, zu=True, fuellung=fuellung, linie=False)
        for a, b in zip(f, f[1:] + f[:1]):
            k = frozenset((schluessel(a), schluessel(b)))
            kanten[k] = kanten.get(k, 0) + 1
    for k, n in kanten.items():
        bl.strecke(tuple(k), BLAU, VOLL if n == 1 else 1.3, '' if n == 1 else '4 3')
    for paar, text, *rest in masse:
        bl.mass(paar, text, **dict(zip(('seite', 'bei'), rest)))
    for P, text in zahlen:
        bl.text(P, text, stil='font-weight="700"')
    return bl.fertig(alt, breite=breite)


def rechteck(x, y, b, h):
    return [(x, y), (x + b, y), (x + b, y + h), (x, y + h)]


def flach(alt, ecken, recht, massstab=20, masse=(), winkel=(), breite=None, zusatz=()):
    """Dreieck (oder Vieleck) in wahrer Form: ecken {Name: (x, y)}, recht = Ecke des rechten Winkels, masse ('AB', Text[, art]), winkel ('A', Text)."""
    bl = Blatt(massstab)
    bl.ecken.update(ecken)
    n = list(ecken)
    bl.zug(n, BLAU, VOLL, zu=True, fuellung=0.07)
    kurz = 11 / massstab
    for c in recht:
        i = n.index(c)
        bl.recht(c, n[i - 1], n[(i + 1) % len(n)], kurz)
    for c, text in winkel:
        i = n.index(c)
        bl.winkel(c, n[i - 1], n[(i + 1) % len(n)], text, 26 / massstab)
    for paar, *rest in zusatz:
        bl.strecke(paar, *rest)
    for paar, text, *art in masse:
        bl.mass(paar, text, art=art[0] if art else 'zahl')
    bl.namen([c for c in n if len(c) == 1])
    return bl.fertig(alt, breite=breite)


def nebeneinander(*bilder, breit=200):
    """Zwei oder drei Bilder nebeneinander, am Handy untereinander."""
    return (f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax({breit}px,1fr));gap:6px 18px;align-items:end;max-width:620px">'
            + ''.join(f'<div>{b}</div>' for b in bilder) + '</div>')
