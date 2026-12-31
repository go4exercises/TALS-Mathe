r"""Bilder für die Lernpfade als SVG, gemeinsam für alle Datendateien (Ergänzung zu kompetenzen_bild.py).

  graph(...)      Koordinatensystem mit mehreren benannten Kurven, Asymptoten, Punkten und Flächen
  graph_frei(...) wie graph(), aber Achsenzahlen weichen Kurven und Punkten aus (für neue Bilder die bessere Wahl)
  tafel(...)      mehrere kleine Bilder mit Namen (Zuordnen); zug(...) Streckenzug als Funktion; tabelle(...) Wertetabelle;
                  vztabelle(...) Vorzeichentabelle zu Faktoren
  figur(...)      freie Figur in Pixeln (y nach unten) aus strecke, vieleck, kreis, bogen, ellipse, schrift, name, vektorname
  lernpfad_raum.py: Koerperbild und Blatt für Körper, Netze und Stützdreiecke (verdeckte Kanten gerechnet)
  Raum(...)       Schrägbild: rechnet Raumpunkte in Bildpunkte um; kanten(), rechteck(), kreisbild(), pfeil() zeichnen damit

Regeln: Die Breite (viewBox) bleibt bei höchstens 360, Schrift mindestens 13, sonst ist das Bild am Handy nicht lesbar. Im
Bild steht nur das Gegebene. alt beschreibt, was man sieht, ohne die Lösung zu verraten. Jedes Bild gross ansehen.
"""
import html
import math
import re

from kompetenzen_bild import _strich, bogen, kreis, strecke, vieleck, zahl

BLAU, ORANGE, GRUEN, LILA, ROT, SCHWARZ, GRAU, GITTER = '#1a4f8a', '#b85c00', '#1f6b3a', '#5b3a8c', '#a32020', '#1c1a17', '#6b665c', '#d9d4c8'
FARBEN = [BLAU, ORANGE, GRUEN, LILA, ROT]
MINUS = '−'
HALO = 'paint-order="stroke" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"'


def figur(alt, breite, hoehe, *teile):
    return (f'<svg class="lpf-bild" viewBox="0 0 {breite:g} {hoehe:g}" style="max-width:{breite * 1.25:g}px" role="img" '
            f'aria-label="{html.escape(alt)}">' + ''.join(teile) + '</svg>')


def schrift(x, y, text, farbe=SCHWARZ, groesse=13, anker='middle', stil=''):
    """Gewöhnlicher Text und Zahlen (aufrecht)."""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{groesse}" text-anchor="{anker}" fill="{farbe}" {stil} {HALO}>{text}</text>'


def kursiv(term):
    """Term als Text im Bild: die Variablen x, y, z kursiv wie im Formelsatz."""
    return re.sub('[xyz]', lambda m: f'<tspan font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-size="115%">{m[0]}</tspan>', term)


def name(x, y, text, farbe=SCHWARZ, groesse=15, anker='middle', index='', hoch=''):
    """Grösse oder Punkt: kursiv wie im Formelsatz, index tiefgestellt, hoch hochgestellt (f mit hoch='−1'). Punkte sind auch kursiv."""
    i = f'<tspan font-size="{groesse * 0.7:.0f}" dy="{groesse * 0.25:.0f}">{index}</tspan>' if index != '' else ''
    if hoch:
        i += f'<tspan font-size="{groesse * 0.7:.0f}" dy="-{groesse * 0.4:.0f}">{hoch}</tspan>'
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{groesse}" text-anchor="{anker}" fill="{farbe}" font-family="\'Source Serif 4\', Georgia, serif" '
            f'font-style="italic" font-weight="600" {HALO}>{text}{i}</text>')


def vektorname(x, y, text, farbe=BLAU, groesse=16):
    """Buchstabe mit Pfeil darüber, (x, y) ist die Mitte der Grundlinie."""
    b = groesse * 0.32 * max(1, len(text) * 1.1)
    h = y - groesse * (0.95 if any(c.isupper() or c in 'bdfhklt' for c in text) else 0.72)
    return (name(x, y, text, farbe, groesse) + f'<path d="M{x - b:.1f} {h:.1f}H{x + b:.1f}m-3.5 -2.4l3.5 2.4l-3.5 2.4" stroke="{farbe}" stroke-width="1.3" fill="none"/>')


def ellipse(x, y, rx, ry, farbe=BLAU, dicke=2, fuellung='none', art=''):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" {_strich(farbe, dicke, art, fuellung)}/>'


def halbellipse(x, y, rx, ry, vorn=True, farbe=BLAU, dicke=2, art=None):
    """Vordere (untere, sichtbare) oder hintere (obere, strichlierte) Hälfte eines liegenden Kreises."""
    art = ('' if vorn else '5 4') if art is None else art
    return f'<path d="M{x - rx:.1f} {y:.1f}A{rx:.1f} {ry:.1f} 0 0 {0 if vorn else 1} {x + rx:.1f} {y:.1f}" {_strich(farbe, dicke, art)}/>'


def rechterwinkel(x, y, r1, r2, laenge=10, farbe=GRAU):
    """Zeichen für den rechten Winkel bei (x, y) zwischen den Richtungen r1 und r2 (Bildvektoren)."""
    e = [(a / math.hypot(a, b) * laenge, b / math.hypot(a, b) * laenge) for a, b in (r1, r2)]
    (a, b), (c, d) = e
    return f'<path d="M{x + a:.1f} {y + b:.1f}L{x + a + c:.1f} {y + b + d:.1f}L{x + c:.1f} {y + d:.1f}" {_strich(farbe, 1.2, "")}/>'


def graph(alt, fenster, kurven=(), punkte=(), schritt=(1, 1), einheit=(24, 24), achsen=('x', 'y'), text=(1, 1), waag=(), senk=(), flaechen=(), zahlen=True, extra=''):
    """fenster (xmin, xmax, ymin, ymax); schritt Gitterweite; einheit Pixel je Einheit; text jede n-te Gitterlinie beschriften.
    kurven    Funktion oder dict(f, von, bis, farbe, art='6 4', name, bei=x, dx, dy): name steht bei der Stelle x, um (dx, dy) verschoben;
              eine Stelle ohne Wert (ValueError, ZeroDivisionError) und jeder Sprung aus dem Fenster unterbrechen die Kurve
    punkte    (x, y) oder dict(x, y, name, dx, dy, farbe, offen=True)
    waag/senk Asymptoten und Hilfslinien als Zahl oder (Zahl, Name); strichliert
    flaechen  (f, g, von, bis): Fläche zwischen zwei Graphen, hell getönt"""
    x0, x1, y0, y1 = fenster
    ex, ey = einheit
    r, unten = 14, 8
    links = 30 if zahlen and x0 > -schritt[0] else r            # Platz für die Zahlen links der y-Achse
    b, h = (x1 - x0) * ex + links + r, (y1 - y0) * ey + 2 * r + unten
    X, Y = (lambda x: links + (x - x0) * ex), (lambda y: r + (y1 - y) * ey)
    reihe = lambda a, e, s: [round(i * s, 10) for i in range(math.ceil(a / s - 1e-9), math.floor(e / s + 1e-9) + 1)]
    xs, ys = reihe(x0, x1, schritt[0]), reihe(y0, y1, schritt[1])
    ax, ay = min(max(0, x0), x1), min(max(0, y0), y1)
    t = [f'<path d="{"".join(f"M{X(x):.1f} {Y(y0):.1f}V{Y(y1):.1f}" for x in xs)}{"".join(f"M{X(x0):.1f} {Y(y):.1f}H{X(x1):.1f}" for y in ys)}" '
         f'stroke="{GITTER}" stroke-width="1" fill="none"/>']
    for f, g, von, bis in flaechen:
        n = [von + (bis - von) * i / 60 for i in range(61)]
        t.append(f'<path d="M{"L".join(f"{X(x):.1f} {Y(f(x)):.1f}" for x in n)}L{"L".join(f"{X(x):.1f} {Y(g(x)):.1f}" for x in reversed(n))}Z" fill="{BLAU}" fill-opacity="0.14"/>')
    t.append(f'<path d="M{X(x0) - 6:.1f} {Y(ay):.1f}H{X(x1) + 9:.1f}m-6 -3.5l6 3.5l-6 3.5M{X(ax):.1f} {Y(y0) + 6:.1f}V{Y(y1) - 9:.1f}m-3.5 6l3.5 -6l3.5 6" '
             f'stroke="{SCHWARZ}" stroke-width="1.3" fill="none"/>')
    schilder = []
    for liste, senkrecht in ((waag, False), (senk, True)):
        for w in liste:
            w, n = w if isinstance(w, tuple) else (w, '')
            t.append(f'<path d="{f"M{X(w):.1f} {Y(y0):.1f}V{Y(y1):.1f}" if senkrecht else f"M{X(x0):.1f} {Y(w):.1f}H{X(x1):.1f}"}" {_strich(GRAU, 1.5, "6 4")}/>')
            if n:
                schilder.append(schrift(X(w) + 5, Y(y1) + 10, kursiv(n), GRAU, anker='start') if senkrecht else schrift(X(x1) - 2, Y(w) - 8, kursiv(n), GRAU, anker='end'))
    rand = 0.004 * (y1 - y0)
    for i, k in enumerate(kurven):
        k = k if isinstance(k, dict) else dict(f=k)
        f, von, bis, farbe = k['f'], k.get('von', x0), k.get('bis', x1), k.get('farbe', FARBEN[i % 5])

        def y_bei(x):
            try:
                y = f(x)
                return None if isinstance(y, complex) or math.isnan(y) else y
            except (ValueError, ZeroDivisionError, OverflowError):
                return None
        d, vor, n = '', None, 900
        for j in range(n + 1):
            x = von + (bis - von) * j / n
            y = y_bei(x)
            drin = y is not None and y0 - rand <= y <= y1 + rand
            if drin:
                if vor and not vor[2] and vor[1] is not None and abs(y - vor[1]) < 0.4 * (y1 - y0):     # am Rand sauber einsetzen
                    g = y1 if vor[1] > y1 else y0
                    d += f'M{X(vor[0] + (x - vor[0]) * (g - vor[1]) / (y - vor[1])):.1f} {Y(g):.1f}'
                    d += f'L{X(x):.1f} {Y(y):.1f}'
                else:
                    d += f'{"L" if vor and vor[2] and abs(y - vor[1]) < 0.4 * (y1 - y0) else "M"}{X(x):.1f} {Y(y):.1f}'
            elif vor and vor[2] and y is not None and abs(y - vor[1]) < 0.4 * (y1 - y0):
                g = y1 if y > y1 else y0
                d += f'L{X(vor[0] + (x - vor[0]) * (g - vor[1]) / (y - vor[1])):.1f} {Y(g):.1f}'
            vor = (x, y, drin)
        t.append(f'<path d="{d}" {_strich(farbe, 2.4, k.get("art", ""))} stroke-linejoin="round" stroke-linecap="round"/>')
        if k.get('name'):
            bei = k.get('bei', (von + bis) / 2)
            schilder.append(name(X(bei) + k.get('dx', 8), Y(min(max(f(bei), y0), y1)) + k.get('dy', -6), k['name'], farbe, 16, index=k.get('index', ''), hoch=k.get('hoch', '')))
    if zahlen:
        for x in xs:
            if abs(x - ax) > 1e-9 and round(x / schritt[0]) % text[0] == 0 and x < x1 - 1e-9:
                t.append(schrift(X(x), Y(ay) + 14, zahl(x), SCHWARZ, 12))
        for y in ys:
            if abs(y - ay) > 1e-9 and round(y / schritt[1]) % text[1] == 0 and y < y1 - 1e-9:
                t.append(schrift(X(ax) - 5, Y(y) + 4, zahl(y), SCHWARZ, 12, 'end'))
    t += [name(X(x1) + 2, Y(ay) + 17, achsen[0]), name(X(ax) + 11, Y(y1) + 2, achsen[1])] + schilder
    for p in punkte:
        p = p if isinstance(p, dict) else dict(x=p[0], y=p[1])
        farbe = p.get('farbe', ORANGE)
        t.append(kreis(X(p['x']), Y(p['y']), 4, farbe, 1.8, '#fff' if p.get('offen') else farbe))
        if p.get('name'):
            t.append(name(X(p['x']) + p.get('dx', 9), Y(p['y']) + p.get('dy', -8), p['name'], farbe, 15, index=p.get('index', '')))
    return figur(alt, b, h, *t, extra)


def graph_frei(*args, **rest):
    """graph(); eine Achsenzahl, die auf einer Kurve läge, rückt auf die andere Seite der Achse."""
    svg = graph(*args, **rest)
    ecken = [[(float(a), float(b)) for a, b in re.findall(r'(-?[\d.]+) (-?[\d.]+)', d)] for d in re.findall(r'<path d="(M[^"]*)"[^>]*stroke-linejoin', svg)]
    kurve = [(a + (c - a) * i / 20, b + (d - b) * i / 20) for zug_ in ecken for (a, b), (c, d) in zip(zug_, zug_[1:]) if abs(c - a) < 60 for i in range(21)]
    kurve += [(float(a), float(b)) for a, b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg) for _ in range(9)]

    def versetzt(m):
        x, y, ende = float(m['x']), float(m['y']), 'text-anchor="end"' in m[0]
        lang = 6.5 * len(m['zahl'])
        stoss = lambda links, unten: sum(links - 1.5 < a < links + lang + 1.5 and unten - 10 < b < unten + 1 for a, b in kurve)
        if ende:
            hier, dort = stoss(x - lang, y), stoss(x + 10, y)
            return m[0].replace(f'x="{m["x"]}"', f'x="{x + 10:g}"').replace('text-anchor="end"', 'text-anchor="start"') if dort < hier else m[0]
        hier, dort = stoss(x - lang / 2, y), stoss(x - lang / 2, y - 20)
        return m[0].replace(f'y="{m["y"]}"', f'y="{y - 20:g}"') if dort < hier else m[0]
    return re.sub(r'<text x="(?P<x>[\d.]+)" y="(?P<y>[\d.]+)"[^>]*>(?P<zahl>−?[\d.]+)</text>', versetzt, svg)


def tafel(bilder, spalten=4, breit=112):
    """Mehrere kleine Graphen, darüber ihr Name: am Bildschirm spalten nebeneinander, am Handy so viele, wie breit (Pixel) zulässt."""
    kacheln = ''.join(f'<div><strong>{n}</strong>{svg}</div>' for n, svg in bilder)
    return f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(max({breit}px,{100 // spalten - 3}%),1fr));gap:10px 14px;margin:10px 0 14px">{kacheln}</div>'


def tabelle(xs, ys):
    zelle = 'padding:3px 10px;border:1px solid var(--linie);text-align:center'
    reihe = lambda kopf, werte: f'<tr><th style="{zelle};font-style:italic">{kopf}</th>' + ''.join(f'<td style="{zelle}">{w}</td>' for w in werte) + '</tr>'
    return f'<table style="border-collapse:collapse;margin:4px 0">{reihe("x", xs)}{reihe("y", ys)}</table>'


def zug(*ecken):
    """Streckenzug durch die Ecken als Funktion für graph(); ausserhalb nicht definiert."""
    def f(x):
        for (a, b), (c, d) in zip(ecken, ecken[1:]):
            if a <= x <= c:
                return b + (d - b) * (x - a) / (c - a)
        raise ValueError('nicht definiert')
    f.von, f.bis = ecken[0][0], ecken[-1][0]
    return f


def schiebe(svg, *zuege):
    """Achsenzahlen verschieben, damit kein Graph sie berührt: (Zahl, dx, dy, stelle); stelle zählt gleiche Zahlen, zuerst die der x-Achse."""
    for zahl, dx, dy, stelle in zuege:
        m = list(re.finditer(rf'<text x="([-\d.]+)" y="([-\d.]+)"(?=[^>]*>{zahl}</text>)', svg))[stelle]
        svg = f'{svg[:m.start()]}<text x="{float(m[1]) + dx:.1f}" y="{float(m[2]) + dy:.1f}"{svg[m.end():]}'
    return svg


def ruecke(svg, **zahlen):
    """Achsenzahlen versetzen oder weglassen, die auf einem Graphen lägen: x1 für 1 und xm3 für −3 auf der x-Achse, y2 auf der y-Achse;
    Wert (dx, dy) in Pixeln oder None für weglassen."""
    for name_, wohin in zahlen.items():
        zahl_, anker = name_[1:].replace('m', '−'), 'middle' if name_[0] == 'x' else '(?:start|end)'
        m = re.findall(r'(<text x="([\d.]+)" y="([\d.]+)"[^>]*text-anchor="' + anker + '"[^>]*>' + zahl_ + '</text>)', svg)
        assert len(m) == 1, (name_, len(m))
        ganz, x, y = m[0]
        svg = svg.replace(ganz, '' if wohin is None else ganz.replace(f'x="{x}" y="{y}"', f'x="{float(x) + wohin[0]:g}" y="{float(y) + wohin[1]:g}"'))
    return svg


def achse(svg, buchstabe, dx, dy=0):
    """Den Namen einer Achse verschieben, wo sonst der Graph durch ihn liefe."""
    neu, n = re.subn(rf'<text x="([\d.]+)" y="([\d.]+)"([^>]*font-size="15"[^>]*>{buchstabe}</text>)', lambda m: f'<text x="{float(m[1]) + dx:g}" y="{float(m[2]) + dy:g}"{m[3]}', svg)
    assert n == 1, (buchstabe, n)
    return neu


def vztabelle(faktoren, stellen, zeichen, luecken=(), streng=False):
    """Vorzeichentabelle: faktoren [(Text, Funktion)], stellen aufsteigend [(Zahl, Text)]; zeichen = gesuchtes Vorzeichen, luecken = nicht definiert.
    streng: Die Nullstellen gehören nicht zur Lösung (< oder >). Die Tönung lässt bei jeder ausgeschlossenen Stelle einen weissen Spalt."""
    n, zh, oben = len(stellen), 28, 26
    links = max(80, 14 + 7.6 * max(len(txt) for txt, _ in faktoren))
    rechts = min(352, links + 58 * (n + 1))
    breite = (rechts - links) / (n + 1)
    X = lambda i: links + breite * (i + 1)                       # Trennlinie bei der i-ten Stelle
    z = [s for s, _ in stellen]
    mitten = [z[0] - 1, *[(a + b) / 2 for a, b in zip(z, z[1:])], z[-1] + 1]
    t_, zeilen = [], [*faktoren, ('linke Seite', None)]
    unten = oben + zh * len(zeilen)
    ganz = [math.prod(f(m) for _, f in faktoren) for m in mitten]
    for i, g in enumerate(ganz):
        if (g > 0) == (zeichen == '+'):
            von = links + breite * i + (4 if i and (streng or z[i - 1] in luecken) else 0)
            bis = links + breite * (i + 1) - (4 if i < n and (streng or z[i] in luecken) else 0)
            t_.append(f'<rect x="{von:.1f}" y="{unten - zh}" width="{bis - von:.1f}" height="{zh}" fill="{GRUEN}" fill-opacity="0.16"/>')
    for i, (_, txt) in enumerate(stellen):
        t_ += [strecke(X(i), oben, X(i), unten, GRAU, 1), schrift(X(i), 17, txt, SCHWARZ, 14)]
    t_.append(schrift(6, 17, 'Stelle', GRAU, 13, 'start'))
    for k, (txt, f) in enumerate(zeilen):
        y = oben + zh * k
        t_ += [strecke(4, y, rechts, y, SCHWARZ if f is None else GRAU, 1.6 if f is None or k == 0 else 0.7), schrift(6, y + 19, kursiv(txt) if f else txt, SCHWARZ, 14 if f else 13, 'start')]
        for i, m in enumerate(mitten):
            plus = (f(m) if f else ganz[i]) > 0
            t_.append(schrift(links + breite * (i + 0.5), y + 20, '+' if plus else MINUS, BLAU if plus else ORANGE, 18, stil='font-weight="700"'))
        for i, s in enumerate(z):
            if f is None and s in luecken:
                t_ += [strecke(X(i) - 2.5, y + 4, X(i) - 2.5, y + zh - 4, ORANGE, 1.8), strecke(X(i) + 2.5, y + 4, X(i) + 2.5, y + zh - 4, ORANGE, 1.8)]
            elif f is None or abs(f(s)) < 1e-9:
                t_.append(schrift(X(i), y + 19, '0', SCHWARZ, 14))
    t_.append(strecke(4, unten, rechts, unten, GRAU, 0.7))
    return figur('Vorzeichentabelle zu den Faktoren und zur linken Seite', rechts + 4, unten + 4, *t_)


class Raum:
    """Schrägbild: Die y-Achse zeigt nach rechts, z nach oben, x schräg nach vorn links (Winkel und Verkürzung wählbar)."""
    def __init__(self, ursprung, massstab, winkel=45, kurz=0.5):
        self.u, self.m = ursprung, massstab
        self.sx, self.sy = kurz * math.cos(math.radians(winkel)), kurz * math.sin(math.radians(winkel))

    def p(self, x, y, z):
        return self.u[0] + self.m * (y - x * self.sx), self.u[1] - self.m * (z - x * self.sy)

    def kanten(self, *paare, farbe=BLAU, dicke=2, verdeckt=False):
        """paare: ((x, y, z), (x, y, z)); verdeckte Kanten strichliert."""
        return ''.join(strecke(*self.p(*a), *self.p(*b), farbe, 1.4 if verdeckt else dicke, '5 4' if verdeckt else '') for a, b in paare)

    def flaeche(self, *ecken, farbe=BLAU, deckkraft=0.14):
        return f'<path d="M{"L".join("{:.1f} {:.1f}".format(*self.p(*e)) for e in ecken)}Z" fill="{farbe}" fill-opacity="{deckkraft}"/>'

    def quader(self, a, b, c, o=(0, 0, 0), farbe=BLAU):
        """Quader mit Ecke o, a entlang x (nach vorn), b entlang y (nach rechts), c nach oben; drei verdeckte Kanten hinten links unten."""
        e = lambda i, j, k: (o[0] + i * a, o[1] + j * b, o[2] + k * c)
        hinten = e(0, 0, 0)
        unsichtbar = [(hinten, e(1, 0, 0)), (hinten, e(0, 1, 0)), (hinten, e(0, 0, 1))]
        sichtbar = [(e(1, 0, 0), e(1, 1, 0)), (e(1, 1, 0), e(0, 1, 0)), (e(1, 0, 0), e(1, 0, 1)), (e(1, 1, 0), e(1, 1, 1)), (e(0, 1, 0), e(0, 1, 1)),
                    (e(0, 0, 1), e(1, 0, 1)), (e(1, 0, 1), e(1, 1, 1)), (e(1, 1, 1), e(0, 1, 1)), (e(0, 1, 1), e(0, 0, 1))]
        return self.kanten(*unsichtbar, farbe=farbe, verdeckt=True) + self.kanten(*sichtbar, farbe=farbe)

    def achsen(self, x, y, z, farbe=GRAU):
        o = (0, 0, 0)
        teile = [strecke(*self.p(*o), *self.p(*e), farbe, 1.3, pfeil=True) for e in ((x, 0, 0), (0, y, 0), (0, 0, z))]
        a, b, c = self.p(x, 0, 0), self.p(0, y, 0), self.p(0, 0, z)
        return ''.join(teile) + name(a[0] - 9, a[1] + 5, 'x', farbe) + name(b[0] + 9, b[1] + 5, 'y', farbe) + name(c[0] + 10, c[1] + 4, 'z', farbe)

    def pfeil(self, a, b, farbe=ORANGE, dicke=2.4):
        return strecke(*self.p(*a), *self.p(*b), farbe, dicke, pfeil=True)

    def punkt(self, a, text='', dx=9, dy=-7, farbe=SCHWARZ):
        x, y = self.p(*a)
        return kreis(x, y, 3, farbe, 1, farbe) + (name(x + dx, y + dy, text, farbe) if text else '')
