r"""Lernpfad 3.1 Grundlagen (Grundlagenfach, Funktionen): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 3.1 wiederholen.
Abgrenzung: Funktionsbegriff, Definitions- und Wertemenge, Schreibweisen, Darstellungen, Verlauf, Achsenschnittpunkte, Gleichungen am
Graphen, Schnittpunkte. Steigung und Geradengleichung gehören zu 3.2, Scheitelpunkt und Formen der Parabel zu 3.3; Verschieben, Strecken
und Spiegeln, Asymptoten und die Umkehrfunktion ins Schwerpunktfach.

HILFEN rechnen das Resultat aus den Angaben oder aus den gezeichneten Daten und geben es teils als Text zurück (Zuordnen, Mengen).
"""
import math
import re

from lernpfad_bild import BLAU, GRUEN, ORANGE, SCHWARZ, ellipse, figur, kreis, name, ruecke, schrift, strecke, tabelle, tafel, vieleck, zug
from lernpfad_bild import graph_frei as graph

TS = 'grundlagen/g3-1-grundlagen.html'
SEITE = dict(datei='lernpfade/funktionen-grundlagen.html', nr='3.1', titel='Grundlagen', matrix='g3', nav='g3-1',
             lead='§A Aufgaben mit §T Teilaufgaben, von der Zuordnung bis zu den Schnittpunkten zweier Graphen. Zu jeder Aufgabe gibt es '
                  'das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Zahlen in Terme einsetzen, lineare und quadratische Gleichungen lösen, zum Beispiel \(x^2 - 9x + 18 = 0\), und '
                       r'Intervalle schreiben, zum Beispiel \(\left]-2; 3\right]\).',
             vorlink=[('Themenseite 1.2 Zahlen und Intervalle', 'grundlagen/g1-2-zahlen-grundoperationen.html'),
                      ('Themenseite 2.2b Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html')],
             einstieg=[('der Themenseite 3.1', TS)],
             themen=[('Zuordnung und Eindeutigkeit', TS + '#definition'),
                     ('Funktionswerte und Argumente', TS + '#funktionswerte'),
                     ('Text, Tabelle, Gleichung und Graph', TS + '#darstellungen'),
                     ('Änderungen und Verlauf', TS + '#darstellung-wahl'),
                     ('Schreibweisen', TS + '#notationen'),
                     ('Definitionsmenge und Wertemenge', TS + '#bereiche'),
                     ('Funktion oder keine Funktion?', TS + '#funktion-nicht'),
                     ('Schnittpunkte mit den Achsen', TS + '#achsen-methode'),
                     ('Gleichungen am Graphen', TS + '#schnittpunkte'),
                     ('Schnittpunkte zweier Graphen', TS + '#schnittpunkte')],
             kurz=['Zuordnung, Definitions- und Wertemenge', 'Änderungen und Verlauf', 'Verschiedene Darstellungen', 'Funktionen im Sachzusammenhang',
                   'Schreibweisen', 'Gleichungen am Graphen', 'Schnittpunkte'],
             anwendung='Hier sind die sieben Kompetenzen gemischt. Entscheide selbst, welche Darstellung hilft, und prüfe dein Resultat am Text.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[26, 24, 44, 30, 10, 20, 22], vertiefung=[8, 14, 0, 0, 6, 18, 10], zusatz=[8, 0, 0, 0, 10, 0, 0], anwendung=55)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '3.1-1'): 18, ('kern', '3.1-2'): 14, ('kern', '3.1-3'): 24, ('kern', '3.1-4'): 14, ('kern', '3.1-5'): 6,
          ('kern', '3.1-6'): 12, ('kern', '3.1-7'): 6, ('vertiefung', '3.1-1'): 2, ('vertiefung', '3.1-2'): 4, ('vertiefung', '3.1-5'): 2,
          ('vertiefung', '3.1-6'): 5, ('vertiefung', '3.1-7'): 2, ('zusatz', '3.1-1'): 2, ('zusatz', '3.1-5'): 2, ('anwendung', ''): 14}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, werte=None, y=None, f=None, g=None, x=None, **mehr):
    """Teilaufgabe; y, f, g sind Terme in x und x die Zahlen, die im Lösungsweg für x eingesetzt werden (für den Selbsttest)."""
    w = dict(werte or {})
    w.update({k: f'lambda x: {s}' for k, s in (('f', f), ('g', g)) if s})
    if y:
        w['y'] = [y] + [re.sub(r'\bx\b', f'({z})', y) for z in x or ()]
    if x is not None:
        w['x'] = ['x'] + [str(z) for z in x]
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Zeichenhilfen ─────────────────────────────────────────────────────────────────────────────────
def ort(fenster, einheit, schritt=(1, 1)):
    """Dieselbe Umrechnung wie in graph(): Koordinaten in Pixel."""
    links = 30 if fenster[0] > -schritt[0] else 14
    return lambda x, y: (links + (x - fenster[0]) * einheit[0], 14 + (fenster[3] - y) * einheit[1])


def klammer(p, zeichen, farbe=ORANGE):
    """Ende eines Graphen als Klammer, gleich wie in der Intervallschreibweise."""
    x, y = p
    d = 6 if zeichen == '[' else -6
    return f'<path d="M{x + d:.1f} {y - 9:.1f}H{x:.1f}V{y + 9:.1f}H{x + d:.1f}" stroke="{farbe}" stroke-width="2.6" fill="none"/>'


def rand(svg, oben=0, unten=0, links=0):
    """Platz um das Bild für die Beschriftung der Achsen."""
    return re.sub(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', lambda m: f'viewBox="{-links:g} {-oben:g} {float(m[1]) + links:g} {float(m[2]) + oben + unten:g}"', svg, count=1)


def sache(alt, fenster, kurven, achsen, schritt=(1, 1), einheit=(24, 24), text=(1, 1), punkte=(), extra=''):
    """Graph einer Sachsituation im ersten Quadranten; achsen = ('t', 'in min', 's', 'in km')."""
    a, b, c, d = achsen
    P = ort(fenster, einheit, schritt)
    kursiv = lambda s: f'<tspan font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-weight="600" font-size="112%">{s}</tspan>'
    unten = P(fenster[1], fenster[2])
    schilder = schrift(unten[0] + 10, unten[1] + 31, f'{kursiv(a)} {b}', SCHWARZ, 13, 'end') + schrift(4, -4, f'{kursiv(c)} {d}', SCHWARZ, 13, 'start')
    return rand(graph(alt, fenster, kurven, punkte, schritt=schritt, einheit=einheit, text=text, achsen=('', ''), extra=schilder + extra), 20, 15, 9 if fenster[3] > 1000 else 0)


def wertetabelle(xs, ys, leer=False):
    """tabelle() mit schmaleren Spalten, damit sieben Spalten auf dem Handy Platz haben; leer = Platz zum Eintragen."""
    s = tabelle(xs, ys).replace('padding:3px 10px', 'padding:3px 6px;min-width:20px')
    return s.replace('min-width:20px', 'height:24px;min-width:clamp(14px,4.5vw,40px)') if leer else s


def klein(svg, breite=230):
    return re.sub(r'max-width:[\d.]+px', f'max-width:{breite}px', svg)


# ── Daten, aus denen Bilder und Resultate gerechnet werden ────────────────────────────────────────
JA, NEIN = 'Funktion', 'keine Funktion'


def urteil(*paare):
    """Beispielpaare (x, y) einer Zuordnung: Kommt ein x mit zwei verschiedenen y vor?"""
    return JA if all(len({y for a, y in paare if a == x}) == 1 for x, _ in paare) else NEIN


PFEILE = {'P': ([1, 2, 3, 4], [0, 3, 5, 8], [(1, 5), (2, 0), (3, 5), (4, 3)]),
          'Q': ([2, 4, 6, 8], [1, 2, 3, 4], [(2, 1), (4, 2), (6, 3), (6, 4), (8, 4)]),
          'R': ([1, 3, 5, 7], [-2, 0, 2, 6], [(1, 0), (3, 6), (7, -2)])}


def pfeilurteil(n):
    links, _, paare = PFEILE[n]
    viele = [x for x in links if sum(a == x for a, _ in paare) > 1]
    ohne = [x for x in links if all(a != x for a, _ in paare)]
    if viele:
        return rf'Keine Funktion: Von \({viele[0]}\) gehen zwei Pfeile weg.'
    if ohne:
        return rf'Keine Funktion: Von \({ohne[0]}\) geht kein Pfeil weg.'
    m = lambda z: r'\{' + '; '.join(map(str, sorted(set(z)))) + r'\}'
    return rf'Funktion mit der Definitionsmenge \({m(links)}\) und der Wertemenge \({m(y for _, y in paare)}\)'


def pfeilbild(n):
    links, rechts, paare = PFEILE[n]
    y = lambda i: 34 + 24 * i
    z = [ellipse(26, 70, 20, 62, BLAU, 1.6), ellipse(118, 70, 20, 62, GRUEN, 1.6)]
    for i, v in enumerate(links):
        z.append(schrift(23, y(i) + 5, v, SCHWARZ, 15))
    for i, v in enumerate(rechts):
        z.append(schrift(122, y(i) + 5, str(v).replace('-', '−'), SCHWARZ, 15))
    for a, b in paare:
        z.append(strecke(34, y(links.index(a)), 107, y(rechts.index(b)), ORANGE, 1.6, pfeil=True))
    worte = ', '.join(f'von {a} nach {str(b).replace("-", "−")}' for a, b in paare)
    return klein(figur(f'Links die Zahlen {", ".join(map(str, links))}, rechts die Zahlen {", ".join(str(v).replace("-", "−") for v in rechts)}. Pfeile {worte}.', 144, 140, *z), 200)


BILD_PFEILE = tafel([(n, pfeilbild(n)) for n in 'PQR'], 3, 104)

# Kurven als Streckenzüge: (Punkte, Klammern an den Enden oder None); jede Klammer sagt, ob der Endpunkt dazugehört
LINIEN = {'A': [([(4, 3), (-2, 0), (4, -3)], None)],
          'B': [([(-3, -2), (1, -2)], '[]'), ([(1, 2), (4, 2)], ']]')],
          'C': [([(-3, -1), (2, -1)], '[]'), ([(0, 2), (4, 2)], '[]')]}


def treffer(n, x):
    """Höhen, auf denen die Vertikale bei x die Kurve trifft."""
    aus = set()
    for zug_, kl in LINIEN[n]:
        for (a, b), (c, d) in zip(zug_, zug_[1:]):
            if min(a, c) <= x <= max(a, c) and a != c:
                if kl and ((x == zug_[0][0] and kl[0] == ']') or (x == zug_[-1][0] and kl[1] == '[')):
                    continue
                aus.add(round(b + (d - b) * (x - a) / (c - a), 6))
    return aus


def kurvenurteil(n):
    return JA if all(len(treffer(n, k / 8)) <= 1 for k in range(-32, 33)) else NEIN


def linienbild(n, alt):
    fenster, einheit = (-4, 5, -4, 4), (15, 15)
    P = ort(fenster, einheit)
    teile = ''
    for zug_, kl in LINIEN[n]:
        teile += f'<path d="M{"L".join("{:.1f} {:.1f}".format(*P(*p)) for p in zug_)}" stroke="{BLAU}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>'
        if kl:
            teile += klammer(P(*zug_[0]), kl[0]) + klammer(P(*zug_[-1]), kl[1])
    return klein(graph(alt, fenster, einheit=einheit, text=(2, 2), extra=teile))


BILD_LINIEN = tafel([
    ('Kurve A', linienbild('A', 'Zwei Strecken, die links in (−2 | 0) zusammentreffen: Die eine führt nach (4 | 3), die andere nach (4 | −3).')),
    ('Kurve B', ruecke(linienbild('B', 'Zwei horizontale Strecken: auf der Höhe −2 von −3 bis und mit 1, auf der Höhe 2 von 1 (ohne 1) bis und mit 4.'), ym2=(0, 13))),
    ('Kurve C', ruecke(linienbild('C', 'Zwei horizontale Strecken: auf der Höhe −1 von −3 bis 2, auf der Höhe 2 von 0 bis 4, die Enden gehören dazu.'), x2=(0, -19), xm2=(0, -19)))], 3)

# Graphen mit Enden: (Funktion, von, bis, Klammern, Fenster)
ENDEN = {'A': (lambda x: 2.5 - x / 2, -3, 5, ']]', (-4, 6, -2, 6)), 'B': (lambda x: (x - 1) ** 2 / 2 - 2, -1, 5, '[[', (-3, 6, -3, 7)),
         'C': (lambda x: 3 - math.sqrt(x + 4), -4, 6, '[', (-6, 6, -2, 5))}


def grenzen(n):
    """Kleinster und grösster Funktionswert mit der Angabe, ob er angenommen wird; C geht nach rechts unbegrenzt weiter."""
    f, a, b, kl, _ = ENDEN[n]
    xs = [a + (b - a) * k / 1200 for k in range(1201)]
    ganz = {0: kl[0] == '[', 1200: kl[-1] == ']'}
    ys = [(f(x), ganz.get(k, True)) for k, x in enumerate(xs)]
    lo, hi = min(y for y, _ in ys), max(y for y, _ in ys)
    dabei = lambda v: any(g for y, g in ys if abs(y - v) < 1e-9)
    return (round(lo, 9), dabei(lo), round(hi, 9), dabei(hi))


def mengen(n):
    """D und W als Text aus den gezeichneten Daten."""
    _, a, b, kl, _ = ENDEN[n]
    lo, l_da, hi, h_da = grenzen(n)
    if n == 'C':
        return rf'\(D = \left[{a}; +\infty\right[\), \(W = \left]-\infty; {hi:g}\right]\)'
    return rf"\(D = \left{kl[0]}{a}; {b}\right{kl[1]}\), \(W = \left{'[' if l_da else ']'}{lo:g}; {hi:g}\right{']' if h_da else '['}\)"


def endenbild(n, alt):
    f, a, b, kl, fenster = ENDEN[n]
    einheit = (15, 15)
    P = ort(fenster, einheit)
    return klein(graph(alt, fenster, [dict(f=f, von=a, bis=b, farbe=BLAU)], einheit=einheit, text=(2, 2),
                       extra=klammer(P(a, f(a)), kl[0]) + (klammer(P(b, f(b)), kl[1]) if len(kl) > 1 else '')), 260)


BILD_ENDEN = tafel([
    ('Graph A', endenbild('A', 'Fallende Strecke von (−3 | 4) bis (5 | 0). Das linke Ende gehört nicht dazu, das rechte gehört dazu.')),
    ('Graph B', endenbild('B', 'Kurve ab (−1 | 0), tiefster Punkt (1 | −2), dann steigend bis (5 | 6). Das linke Ende gehört dazu, das rechte nicht.')),
    ('Graph C', endenbild('C', 'Fallende Kurve ab (−4 | 3) durch (−3 | 2) und (0 | 1). Der Anfang gehört dazu, rechts geht die Kurve über den Bildrand hinaus.'))], 3, 150)


def mini(alt, f, hoch_, rechts='t', bis=1.0):
    """Kleines Diagramm ohne Zahlen: f auf [0; 1] mit Werten in [0; 1]."""
    x0, y0, b, h = 20, 104, 104, 84
    pfad = 'L'.join(f'{x0 + b * bis * k / 200:.1f} {y0 - h * f(bis * k / 200):.1f}' for k in range(201))
    return klein(figur(alt, 148, 126, strecke(x0, y0, x0 + b + 14, y0, SCHWARZ, 1.3, pfeil=True), strecke(x0, y0, x0, y0 - h - 16, SCHWARZ, 1.3, pfeil=True),
                       f'<path d="M{pfad}" stroke="{BLAU}" stroke-width="2.6" fill="none" stroke-linejoin="round"/>',
                       name(x0 + b + 8, y0 + 16, rechts, SCHWARZ, 15), name(x0 - 10, y0 - h - 4, hoch_, SCHWARZ, 15) if hoch_ else ''), 210)


# Schilder: halbe Breite in der relativen Höhe z; die gestrichene Fläche bis zur Höhe z ist die aufsummierte Breite darunter
SCHILD = {'1': lambda z: 0.6, '2': lambda z: 0.9 if z < 0.5 else 0.35, '3': lambda z: 0.95 * z, '4': lambda z: 0.95 * (1 - z)}
UNTEN_SCHMAL = lambda z: 0.35 if z < 0.5 else 0.9


def streichkurve(breite, n=400):
    """Gestrichene Fläche als Funktion der Höhe, beide auf 1 normiert."""
    s = [0.0]
    for k in range(n):
        s.append(s[-1] + breite((k + 0.5) / n))
    return zug(*((k / n, v / s[-1]) for k, v in enumerate(s)))


FARBE = {'Graph A': streichkurve(UNTEN_SCHMAL), 'Graph B': streichkurve(SCHILD['4']), 'Graph C': streichkurve(SCHILD['1']), 'Graph D': streichkurve(SCHILD['3']),
         'Graph E': streichkurve(SCHILD['2'])}


def passender(tafel_, f):
    """Name des Graphen, der überall mit f übereinstimmt."""
    da = [n for n, g in tafel_.items() if all(abs(g(k / 50) - f(k / 50)) < 1e-6 for k in range(51))]
    return da[0] if len(da) == 1 else f'{len(da)} Graphen passen'


def schildbild(n, alt):
    """Schild von vorne, bis zu zwei Fünfteln der Höhe gestrichen; der Pfeil zeigt die Höhe x."""
    r, m, u, o, b = SCHILD[n], 66, 112, 14, 42
    umriss = lambda bis: [(b * r(z), u - (u - o) * z) for z in ([0, 0.5 - 1e-9, 0.5 + 1e-9, 1] if n == '2' and bis == 1 else [0, bis])]
    form = lambda bis: [(m - x, y) for x, y in umriss(bis)] + [(m + x, y) for x, y in reversed(umriss(bis))]
    return klein(figur(alt, 124, 122, vieleck(form(0.4), 'none', 0, '#c9dbf0'), vieleck(form(1), SCHWARZ, 2.2),
                       strecke(18, u, 18, u - (u - o) * 0.4, ORANGE, 2, pfeil=True), name(5, u - 14, 'x', ORANGE, 15)), 170)


BILD_SCHILDER = (tafel([('Schild 1', schildbild('1', 'Rechteck.')), ('Schild 2', schildbild('2', 'Untere Hälfte breit, obere Hälfte schmal, dazwischen ein Absatz.')),
                        ('Schild 3', schildbild('3', 'Dreieck mit der Spitze unten, oben am breitesten.')), ('Schild 4', schildbild('4', 'Dreieck mit der Spitze oben, unten am breitesten.'))], 4, 100)
                 + tafel([('Graph A', mini('Zwei gerade Stücke mit einem Knick: zuerst flach, dann steil.', FARBE['Graph A'], 'A', 'x')),
                          ('Graph B', mini('Kurve ohne Knick, zuerst steil, dann immer flacher.', FARBE['Graph B'], 'A', 'x')),
                          ('Graph C', mini('Gerade durch den Ursprung.', FARBE['Graph C'], 'A', 'x')),
                          ('Graph D', mini('Kurve ohne Knick, zuerst flach, dann immer steiler.', FARBE['Graph D'], 'A', 'x')),
                          ('Graph E', mini('Zwei gerade Stücke mit einem Knick: zuerst steil, dann flach.', FARBE['Graph E'], 'A', 'x'))], 5, 118))

# Lift: Geschwindigkeit steigt gleichmässig, bleibt gleich, sinkt gleichmässig; die Höhe ist die aufsummierte Geschwindigkeit
TEMPO = zug((0, 0), (0.25, 0.8), (0.75, 0.8), (1, 0))


def summiert(f, n=1000):
    s = [0.0]
    for k in range(n):
        s.append(s[-1] + f((k + 0.5) / n))
    return zug(*((k / n, v / s[-1]) for k, v in enumerate(s)))


HOEHE = summiert(TEMPO)
LIFT = {'Graph A': lambda x: 0.5, 'Graph B': lambda x: 1 - HOEHE(x), 'Graph C': lambda x: 0.95 * x * x, 'Graph D': HOEHE, 'Graph E': TEMPO}
BILD_LIFT = tafel([('Graph A', mini('Horizontale Strecke.', LIFT['Graph A'], '')), ('Graph B', mini('Kurve, die oben beginnt, zuerst langsam, dann gleichmässig fällt und unten flach ausläuft.', LIFT['Graph B'], '')),
                   ('Graph C', mini('Kurve ab null, die immer steiler wird.', LIFT['Graph C'], '')),
                   ('Graph D', mini('Kurve ab null, die zuerst flach beginnt, dann gleichmässig steigt und oben flach ausläuft.', LIFT['Graph D'], '')),
                   ('Graph E', mini('Streckenzug ab null: Er steigt, bleibt eine Zeit lang gleich hoch und fällt wieder auf null.', LIFT['Graph E'], ''))], 5, 118)

WEG = [(0, 0), (8, 2), (14, 0), (16, 0), (34, 6)]
weg = zug(*WEG)
BILD_WEG = sache('Abstand s von zu Hause in Kilometern über der Zeit t in Minuten: Streckenzug von (0 | 0) über (8 | 2), (14 | 0) und (16 | 0) nach (34 | 6).',
                 (0, 36, 0, 7), [dict(f=weg, bis=34, farbe=BLAU)], ('t', 'in min', 's', 'in km'), schritt=(2, 1), einheit=(8.4, 26), text=(2, 1))

LESE = [(-6, -1), (-2, 3), (0, 3), (4, -1), (5, -1)]
lese = zug(*LESE)
P_LESE = ort((-7, 7, -3, 5), (23, 23))
BILD_LESE = ruecke(graph('Graph von f: Streckenzug von (−6 | −1) über (−2 | 3), (0 | 3) und (4 | −1) nach (5 | −1). Beide Enden gehören dazu.', (-7, 7, -3, 5),
                         [dict(f=lese, von=-6, bis=5, farbe=BLAU, name='f', bei=1, dx=12, dy=-6)], einheit=(23, 23), text=(1, 1),
                         extra=klammer(P_LESE(-6, -1), '[') + klammer(P_LESE(5, -1), ']')), xm5=(-9, 0), y3=(2, -7), xm7=None, xm6=(-8, 0), x5=(9, 0), x6=None)

# Text, Gleichung und Graph: vier Situationen, sechs Gleichungen, fünf Graphen mit verschiedenen Skalen
GLEICHUNGEN = {1: lambda x: 20 * x + 2, 2: lambda x: 2 * x + 20, 3: lambda x: 100 - 20 * x, 4: lambda x: 100 - 2 * x, 5: lambda x: 2 * x * x, 6: lambda x: (2 * x) ** 2}
SITUATION = {'A': (lambda x: 100 - 20 * x, (0, 6, 0, 120), (1, 20)), 'B': (lambda x: 2 * x * x, (0, 6, 0, 60), (1, 10)), 'C': (lambda x: 2 * x + 20, (0, 48, 0, 120), (8, 20)),
             'D': (lambda x: 4 * x * x, (0, 6, 0, 120), (1, 20)), 'E': (lambda x: 20 * x + 2, (0, 6, 0, 120), (1, 20))}


def paar(f):
    """Nummer der Gleichung und Name des Graphen zur Funktion aus dem Text."""
    nr = [n for n, g in GLEICHUNGEN.items() if all(abs(g(x) - f(x)) < 1e-9 for x in (0, 1, 2.5, 4))]
    bild = [n for n, (g, *_) in SITUATION.items() if all(abs(g(x) - f(x)) < 1e-9 for x in (0, 1, 2.5, 4))]
    return f'Gleichung ({nr[0]}) und Graph {bild[0]}' if len(nr) == len(bild) == 1 else f'{nr} {bild}'


def situationsbild(n, alt):
    f, (a, b, c, d), schritt = SITUATION[n]
    return klein(graph(alt, (a, b, c, d), [dict(f=f, bis={'A': 5, 'C': 40, 'D': 5}.get(n, 5), farbe=BLAU)], schritt=schritt, einheit=(120 / (b - a), 114 / (d - c)), text=(2, 2)), 175)


BILD_SITUATION = tafel([('Graph A', situationsbild('A', 'Fallende Gerade von (0 | 100) bis (5 | 0).')), ('Graph B', situationsbild('B', 'Kurve ab (0 | 0), immer steiler, durch (5 | 50).')),
                        ('Graph C', situationsbild('C', 'Steigende Gerade von (0 | 20) bis (40 | 100).')), ('Graph D', situationsbild('D', 'Kurve ab (0 | 0), immer steiler, durch (5 | 100).')),
                        ('Graph E', situationsbild('E', 'Steigende Gerade, die knapp über null beginnt und durch (5 | 102) geht.'))], 3, 115)

TABELLENTERME = {1: lambda x: 5 - x, 2: lambda x: 5 - x * x, 3: lambda x: 14 - x, 4: lambda x: 24 / x if x else math.nan}


def zur_tabelle(xs, ys, y_ohne_x=None):
    """Nummer der Gleichung zur Tabelle; dazu die Spalten, die auch zu (1) passen, oder das x zu einem gegebenen y."""
    nr = [n for n, f in TABELLENTERME.items() if all(abs(f(x) - y) < 1e-9 for x, y in zip(xs, ys))]
    if len(nr) != 1:
        return f'{len(nr)} Gleichungen passen'
    if y_ohne_x is None:
        auch = [x for x, y in zip(xs, ys) if TABELLENTERME[1](x) == y]
        return rf'Gleichung ({nr[0]}). In den Spalten ' + ' und '.join(rf'\({x}\)' for x in auch) + ' passt auch (1).'
    return rf'Gleichung ({nr[0]}). Es fehlt \({next(k / 2 for k in range(1, 100) if abs(TABELLENTERME[nr[0]](k / 2) - y_ohne_x) < 1e-9):g}\).'


def passend(f):
    """Welche der Punkte A(0 | 4), B(1 | 3), C(2 | 0) auf dem Graphen von f liegen."""
    da = [n for n, x, y in (('A', 0, 4), ('B', 1, 3), ('C', 2, 0)) if abs(f(x) - y) < 1e-9]
    return {3: 'alle drei', 0: 'keiner'}.get(len(da), 'nur ' + ' und '.join(da))


STEIGT = lambda x: (x ** 3 - 12 * x) / 8
FAELLT = lambda x: 1 - (x ** 3 - 12 * x) / 8
BILD_STEIGT = graph('Graph von f: Er steigt von links unten durch (−4 | −2) bis (−2 | 2), fällt durch (0 | 0) bis (2 | −2) und steigt dann durch (4 | 2) weiter.', (-5, 5, -4, 5),
                    [dict(f=STEIGT, farbe=BLAU, name='f', bei=-2.6, dx=-10, dy=-6)], [(-4, -2), (-2, 2), (2, -2), (4, 2)], einheit=(28, 24), text=(1, 1))
BILD_FAELLT = ruecke(graph('Graph von f: Er fällt von links oben durch (−4 | 3) bis (−2 | −1), steigt durch (0 | 1) bis (2 | 3) und fällt dann durch (4 | −1) weiter.', (-5, 5, -3, 6),
                    [dict(f=FAELLT, farbe=BLAU, name='f', bei=1.2, dx=-9, dy=-8)], [(-2, -1), (0, 1), (2, 3)], einheit=(28, 24), text=(1, 1)), xm3=(9, 0), y1=(-5, -3))

BILD_ZWEI = ruecke(graph('Nach unten geöffnete Parabel f durch (0 | 0), (1 | 3), (3 | 3) und (4 | 0) und steigende Gerade g durch den Ursprung. Gemeinsame Punkte bei 0 und 3.', (-2, 7, -3, 6),
                         [dict(f=lambda x: 4 * x - x * x, farbe=BLAU, name='f', bei=1.1, dx=-13, dy=-2), dict(f=lambda x: x, farbe=GRUEN, name='g', bei=5.2, dx=-12, dy=-2)], [(0, 0), (3, 3)], einheit=(30, 24), text=(1, 1)), x4=(9, -2))

# Skizzen zu den Resultaten und Bilder der Anwendungen
SKIZZE_BOGEN = ruecke(graph('Nach unten geöffnete Parabel durch (−1 | −0.5), (0 | 2), (1 | 3.5), (2 | 4), (3 | 3.5), (4 | 2) und (5 | −0.5).', (-3, 7, -3, 6), [dict(f=lambda x: 2 + 2 * x - x * x / 2, farbe=GRUEN)],
                            [(x, 2 + 2 * x - x * x / 2) for x in range(-1, 6)], einheit=(26, 24), text=(1, 1)), y2=(-6, -4), xm1=(-12, -2), x5=(10, -2))
SKIZZE_HYPERBEL = graph('Fallende Kurve durch (1 | 6), (2 | 3), (3 | 2) und (6 | 1). Sie kommt beiden Achsen nahe, berührt sie aber nicht.', (0, 9, 0, 8), [dict(f=lambda x: 6 / x, von=0.7, farbe=GRUEN)],
                        [(1, 6), (1.5, 4), (2, 3), (3, 2), (4, 1.5), (6, 1)], einheit=(26, 24), text=(1, 1))

def anzeige(z):
    return math.floor(z)


P_ANZEIGE = ort((0, 6, 0, 6), (44, 28))
SKIZZE_ANZEIGE = ruecke(sache('Angezeigte Minuten a über der Zeit t: fünf horizontale Strecken der Länge 1 auf den Höhen 0, 1, 2, 3 und 4. Das linke Ende gehört jeweils dazu, das rechte nicht.',
                              (0, 6, 0, 6), [dict(f=lambda x, k=k: k, von=k, bis=k + 1, farbe=GRUEN) for k in range(5)], ('t', 'in min', 'a', 'in min'), einheit=(44, 28),
                              extra=''.join(klammer(P_ANZEIGE(k, anzeige(k)), '[') + klammer(P_ANZEIGE(k + 1, k), '[') for k in range(5))), x1=(12, 0))


def anzeigemengen():
    werte = sorted({anzeige(k / 10) for k in range(50)})
    return rf"Definitionsmenge \(\left[0; 5\right[\), Wertemenge \(\{{{'; '.join(map(str, werte))}\}}\)"


SKIZZE_SCHNEE = sache('Fallende Strecke von (0 | 36) bis (8 | 0), markiert ist der Punkt (4 | 18).', (0, 9, 0, 45), [dict(f=lambda x: 36 - 4.5 * x, bis=8, farbe=GRUEN)], ('t', 'in Tagen', 'S', 'in cm'),
                      schritt=(1, 9), einheit=(34, 4.4), punkte=[(4, 18)])
SKIZZE_SCHNITT = ruecke(graph('Nach unten geöffnete Parabel f mit dem höchsten Punkt (0 | 4) und steigende Gerade g. Schnittpunkte (−6 | −5) und (4 | 0).', (-7, 6, -6, 6),
                       [dict(f=lambda x: 4 - x * x / 4, farbe=BLAU, name='f', bei=-2.6, dx=-9, dy=-6), dict(f=lambda x: x / 2 - 2, farbe=GRUEN, name='g', bei=5.2, dx=4, dy=-9)],
                       [(-6, -5), (4, 0)], einheit=(24, 20), text=(1, 1)), y4=(0, -9), xm4=(-9, 0), x4=(9, -3), ym2=(26, 7))

RECHTECK = figur('Rechteck ABCD, unten links A, unten rechts B, oben rechts C, oben links D. Die Seite AB ist 6 cm lang, die Seite BC 4 cm. Der Punkt P liegt auf der Seite AB, das Dreieck APD ist getönt.',
                 250, 172, vieleck([(40, 138), (118, 138), (40, 26)], ORANGE, 2, '#f6e3d0'), vieleck([(40, 138), (208, 138), (208, 26), (40, 26)], BLAU, 2.2),
                 kreis(118, 138, 4, ORANGE, 1, ORANGE), name(118, 128, 'P', ORANGE, 16), name(28, 146, 'A'), name(220, 146, 'B'), name(220, 28, 'C'), name(28, 28, 'D'),
                 name(79, 155, 'x', ORANGE, 16), schrift(168, 156, '6 cm', SCHWARZ, 14), schrift(214, 87, '4 cm', SCHWARZ, 14, 'start'))
flaeche = zug((0, 0), (6, 12), (10, 12), (16, 0))


def dreieck(x):
    """Fläche des Dreiecks APD aus den Koordinaten von P, unabhängig von der Rechnung im Lösungsweg."""
    px, py = (x, 0) if x <= 6 else (6, x - 6) if x <= 10 else (16 - x, 4)
    return abs(px * 4 - 0 * py) / 2


SKIZZE_FLAECHE = sache('Streckenzug von (0 | 0) über (6 | 12) und (10 | 12) nach (16 | 0).', (0, 18, 0, 15), [dict(f=flaeche, bis=16, farbe=GRUEN)], ('x', 'in cm', 'F', 'in cm²'), schritt=(2, 3), einheit=(17, 11))

LUFT = [(0, 500), (40, 1500), (50, 500), (90, 1500)]
luft = zug(*LUFT)
BILD_LUFT = sache('CO₂-Gehalt c in ppm über der Zeit t in Minuten: Streckenzug von (0 | 500) über (40 | 1500) und (50 | 500) nach (90 | 1500).', (0, 95, 0, 1750),
                  [dict(f=luft, bis=90, farbe=BLAU)], ('t', 'in min', 'c', 'in ppm'), schritt=(5, 250), einheit=(3.2, 0.1), text=(2, 2))
TRAMWERTE = [(0, 0), (10, 2), (20, 8), (30, 18), (40, 32), (50, 50)]                   # Weg der Läuferin und des Trams nach 0, 2, …, 10 s


def wegtabelle(zeige):
    """Drei Zeilen: t, s₁, s₂; zeige = None lässt die Wege leer."""
    zelle = 'padding:3px 5px;border:1px solid var(--linie);text-align:center;height:24px;min-width:clamp(18px,4.5vw,40px)'
    reihe = lambda kopf, werte: f'<tr><th style="{zelle}">{kopf}</th>' + ''.join(f'<td style="{zelle}">{w}</td>' for w in werte) + '</tr>'
    wege = lambda i: [zeige(w[i]) if zeige else '' for w in TRAMWERTE]
    return ('<table style="border-collapse:collapse;margin:4px 0">' + reihe(r'\(t\)', range(0, 11, 2)) + reihe(r'\(s_1\)', wege(0)) + reihe(r'\(s_2\)', wege(1)) + '</table>')


SKIZZE_TRAM = sache('Weg s über der Zeit t: Strecke s_1 von (0 | 0) nach (10 | 50) und darunter eine immer steilere Kurve s_2 vom gleichen Anfang zum gleichen Ende.', (0, 12, 0, 60),
                    [dict(f=lambda x: 5 * x, bis=10.8, farbe=BLAU, name='s', index='1', bei=4.6, dx=-10, dy=-7), dict(f=lambda x: x * x / 2, bis=10.8, farbe=GRUEN, name='s', index='2', bei=6.4, dx=15, dy=6)],
                    ('t', 'in s', 's', 'in m'), schritt=(1, 10), einheit=(26, 3.6), text=(2, 1), punkte=[(0, 0), (10, 50)])

# ── Weitere Hilfen für den Selbsttest ─────────────────────────────────────────────────────────────
def spanne(f, a, b, n=1200):
    """Kleinster und grösster Funktionswert auf [a; b], auf einem Raster gerechnet."""
    ys = [f(a + (b - a) * k / n) for k in range(n + 1)]
    return round(min(ys), 6), round(max(ys), 6)


def lage(f, x, y):
    return 'auf dem Graphen' if abs(f(x) - y) < 1e-9 else 'oberhalb des Graphen' if y > f(x) else 'unterhalb des Graphen'


def absicht(x=None, y=None):
    """Bekannt ist die Stelle x: Wert berechnen. Bekannt ist der Wert y: Gleichung lösen."""
    return rf'\(f({x})\) berechnen' if y is None else rf'\(f(x) = {y}\) lösen' if x is None else rf'\(f({x}) = {y}\) prüfen'


def treppe(x):
    """Gegenbeispiel zur Aufgabe «Nur eine Regel»: gleicher Zuwachs pro ganzen Schritt, dazwischen konstant."""
    return 3 * math.floor(x) + 2


def flug(z):
    return 4 * z + 6 if z <= 15 else 96 - 2 * z


def schmelzen(anfang, pro_tag):
    return rf'\(D = \left[0; {anfang / pro_tag:g}\right]\), \(W = \left[0; {anfang:g}\right]\)'


def vollform(name_, var, term, f, a, b):
    lo, hi = spanne(f, a, b)
    return rf'\({name_}{{:}}\ \left[{a}; {b}\right] \longrightarrow \left[{lo:g}; {hi:g}\right],\ {var} \longmapsto {term}\)'


def loesungen(f, c, a=-10, b=10, n=4001):
    """Anzahl Stellen, an denen f(x) - c das Vorzeichen wechselt."""
    ys = [f(a + (b - a) * k / n) - c for k in range(n + 1)]
    return sum(p * q < 0 for p, q in zip(ys, ys[1:]))


def stelle(f, a, b):
    """Nullstelle durch Halbieren."""
    for _ in range(80):
        m = (a + b) / 2
        a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
    return (a + b) / 2


HILFEN = dict(urteil=urteil, pfeilurteil=pfeilurteil, kurvenurteil=kurvenurteil, mengen=mengen, streichen=lambda n: passender(FARBE, streichkurve(SCHILD[n])),
              lift=lambda f: passender(LIFT, f), TEMPO=TEMPO, HOEHE=HOEHE, weg=weg, lese=lese, paar=paar, zur_tabelle=zur_tabelle, passend=passend, STEIGT=STEIGT, FAELLT=FAELLT, anzeige=anzeige, anzeigemengen=anzeigemengen,
              dreieck=dreieck, luft=luft, spanne=spanne, lage=lage, absicht=absicht, treppe=treppe, TRAMWERTE=TRAMWERTE, flug=flug, schmelzen=schmelzen, vollform=vollform, loesungen=loesungen, stelle=stelle,
              W_B=spanne(lambda x: 2 * x * x - 5, -1, 3), W_C=spanne(lambda x: math.sqrt(max(0, 9 - x * x)), -3, 3))

AUFGABEN = [

 # ══ 3.1-1 Zuordnung, Definitions- und Wertemenge: Kern (6 Aufgaben, 18 Teile) ═════════════════════
 dict(id='k1', kompetenz='3.1-1', stufe='kern', titel='Zuordnen: Genau ein Wert?', rechner=False, lernen='p7', auswahl=[JA, NEIN],
  auftrag='Ist die Zuordnung eine Funktion? Links vom Pfeil steht, was eingesetzt wird.', teile=[
  t(r'Buch einer Bibliothek \(\longmapsto\) Anzahl seiner Seiten', JA, 'Jedes Buch hat genau eine Seitenzahl. Zwei Bücher dürfen gleich viele Seiten haben, das stört nicht.',
    "urteil(('Buch 1', 310), ('Buch 2', 310), ('Buch 3', 96))"),
  t(r'Anzahl Seiten \(\longmapsto\) Buch dieser Bibliothek mit so vielen Seiten', NEIN, 'Zu einer Seitenzahl kann es mehrere Bücher geben. Die Zuordnung ist nicht eindeutig.', "urteil((310, 'Buch 1'), (310, 'Buch 2'), (96, 'Buch 3'))"),
  t(r'positive Zahl \(a\) \(\longmapsto\) Zahl, deren Quadrat \(a\) ist', NEIN, r'Zu \(a = 49\) gehören zwei Zahlen, denn \(7^2 = 49\) und \((-7)^2 = 49\).', 'urteil(*[(z*z, z) for z in (-7, -2, 2, 7)])'),
 ]),

 dict(id='k2', kompetenz='3.1-1', stufe='kern', titel='Pfeile lesen', rechner=False, lernen='p1', bild=BILD_PFEILE, lang=True,
  auftrag=r'Jeder Pfeil führt von einer Zahl \(x\) links zu einer Zahl \(y\) rechts. Gehört das Bild zu einer Funktion, deren Definitionsmenge aus allen Zahlen links besteht? Wenn ja, gib \(D\) und die Wertemenge \(W\) an. Wenn nein, begründe.', teile=[
  t('Bild P', pfeilurteil('P'), r'Von jeder Zahl links geht genau ein Pfeil weg. Dass zwei Pfeile bei \(5\) enden, ist erlaubt.<br>Zu \(W\) gehören nur die Zahlen, bei denen ein Pfeil ankommt. Die \(8\) gehört nicht dazu.', "pfeilurteil('P')"),
  t('Bild Q', pfeilurteil('Q'), r'Zur \(6\) gehören die beiden Werte \(3\) und \(4\). Eine Funktion ordnet aber jedem \(x\) genau ein \(y\) zu.', "pfeilurteil('Q')"),
  t('Bild R', pfeilurteil('R'), r'Zur \(5\) gehört kein Wert. Erst wenn man die \(5\) aus der Menge links entfernt, ist es eine Funktion. Dass rechts bei der \(2\) kein Pfeil ankommt, stört dagegen nicht.', "pfeilurteil('R')"),
 ]),

 dict(id='k3', kompetenz='3.1-1', stufe='kern', titel='Zuordnen: Welche Kurven gehören dazu?', rechner=False, lernen='p7', bild=BILD_LINIEN, auswahl=[JA, NEIN],
  auftrag=r'Gehört die Kurve zu einer Funktion \(x \longmapsto y\)? Eine Klammer am Ende bedeutet dasselbe wie beim Intervall: Öffnet sie sich zur Strecke hin, gehört der Endpunkt dazu, sonst nicht.', teile=[
  t('Kurve A', NEIN, r'Rechts von \(x = -2\) trifft jede Vertikale beide Strecken. Zu \(x = 0\) gehören zum Beispiel \(1\) und \(-1\).', "kurvenurteil('A')"),
  t('Kurve B', JA, r'Kritisch ist nur \(x = 1\). Dort gehört der Endpunkt unten dazu, der Endpunkt oben nicht. Also gibt es auch bei \(x = 1\) genau einen Wert, nämlich \(-2\).', "kurvenurteil('B')"),
  t('Kurve C', NEIN, r'Zwischen \(0\) und \(2\) liegen die beiden Strecken übereinander. Zu \(x = 1\) gehören \(-1\) und \(2\).', "kurvenurteil('C')"),
 ]),

 dict(id='k4', kompetenz='3.1-1', stufe='kern', titel='Was darf man einsetzen?', rechner=False, lernen='p6', terme=False,
  auftrag=r'Bestimme die grösstmögliche Definitionsmenge \(D\) in den reellen Zahlen.', teile=[
  t(r'\(f(x) = \frac{7}{2x + 9}\)', r'\(D = \mathbb{R} \setminus \{-4.5\}\)', r'Der Nenner darf nicht null sein. Verboten ist die Lösung von \(2x + 9 = 0\):\[ 2x = -9 \]\[ x = -4.5 \]', "bereich('2*x + 9 != 0')", f='7/(2*x + 9)', x=['-4.5']),
  t(r'\(f(x) = \sqrt{12 - 4x}\)', r'\(D = \left]-\infty; 3\right]\)', r'Unter der Wurzel darf nichts Negatives stehen:\[ 12 - 4x \geq 0 \]\[ -4x \geq -12 \]\[ x \leq 3 \]Beim Dividieren durch \(-4\) dreht sich das Zeichen um.', "bereich('12 - 4*x >= 0')", f='sqrt(12 - 4*x)', x=['1'], bedingung='x < 3'),
  t(r'\(f(x) = \frac{x + 1}{x^2 - 5x}\)', r'\(D = \mathbb{R} \setminus \{0; 5\}\)', r'Nenner null setzen und faktorisieren:\[ x^2 - 5x = 0 \]\[ x(x - 5) = 0 \]Verboten sind \(x = 0\) und \(x = 5\). Der Zähler darf null sein, darum ist \(-1\) erlaubt.', "bereich('x**2 - 5*x != 0')", f='(x + 1)/(x**2 - 5*x)', x=['0', '5']),
  t(r'\(f(x) = \frac{x - 2}{x^2 + 4}\)', r'\(D = \mathbb{R}\)', r'\(x^2\) ist nie negativ, also ist \(x^2 + 4 \geq 4\). Der Nenner wird nie null, nichts ist verboten.', "bereich('x**2 + 4 != 0')", f='(x - 2)/(x**2 + 4)'),
 ]),

 dict(id='k5', kompetenz='3.1-1', stufe='kern', titel='Was kommt heraus?', rechner=False, lernen='p6', terme=False,
  auftrag=r'Bestimme die Wertemenge \(W\).', teile=[
  t(r'\(f(x) = x^2 - 6\) mit \(D = \mathbb{R}\)', r'\(W = \left[-6; +\infty\right[\)', r'\(x^2\) nimmt alle Werte ab \(0\) an. Davon wird \(6\) subtrahiert, also kommen alle Werte ab \(-6\) vor. Der kleinste ist \(f(0) = -6\).', "bereich('x >= min((k/100)**2 - 6 for k in range(-300, 301))')", f='x**2 - 6'),
  t(r'\(f(x) = 2x^2 - 5\) mit \(D = \left[-1; 3\right]\)', r'\(W = \left[-5; 13\right]\)', r'Ränder: \(f(-1) = 2 - 5 = -3\) und \(f(3) = 18 - 5 = 13\).<br>Der kleinste Wert liegt aber nicht am Rand. Bei \(x = 0\) ist \(x^2\) am kleinsten, und \(0\) gehört zu \(D\): \(f(0) = -5\). Also reicht \(W\) von \(-5\) bis \(13\).', "bereich('W_B[0] <= x <= W_B[1]')", f='2*x**2 - 5', x=['0']),
 ]),

 dict(id='k6', kompetenz='3.1-1', stufe='kern', titel='Mengen am Graphen ablesen', rechner=False, lernen='p6', bild=BILD_ENDEN, lang=True,
  auftrag=r'Lies die Definitionsmenge \(D\) und die Wertemenge \(W\) ab. Die Klammern an den Enden bedeuten dasselbe wie beim Intervall. Graph C geht rechts über den Bildrand hinaus und fällt dort unbegrenzt weiter.', teile=[
  t('Graph A', mengen('A'), r'Von links nach rechts reicht die Strecke von \(-3\) (gehört nicht dazu) bis \(5\) (gehört dazu).<br>Die Höhen liegen zwischen \(0\) und \(4\). Die Höhe \(0\) gehört zum rechten Ende und kommt vor. Die Höhe \(4\) gehört zum linken Ende und kommt nicht vor.', "mengen('A')"),
  t('Graph B', mengen('B'), r'\(D\) reicht von \(-1\) bis \(5\), ohne \(5\).<br>Der tiefste Punkt ist \((1 \mid -2)\), nicht ein Rand. Die Höhe \(6\) gehört zum rechten Ende und wird nicht erreicht.', "mengen('B')", werte=dict(P='punkt(1, -2)')),
  t('Graph C', mengen('C'), r'Links beginnt der Graph bei \(-4\), rechts hört er nicht auf. Der höchste Punkt ist der Anfang \((-4 \mid 3)\), nach unten gibt es keine Grenze.', "mengen('C')"),
 ]),

 # ══ 3.1-2 Änderungen und Verlauf: Kern (4 Aufgaben, 14 Teile) ═════════════════════════════════════
 dict(id='k7', kompetenz='3.1-2', stufe='kern', titel='Zuordnen: Schilder streichen', rechner=False, lernen='p4', bild=BILD_SCHILDER, auswahl=list(FARBE),
  auftrag=r'Die Schilder werden von unten nach oben gestrichen. Bis zur Höhe \(x\) ist die Fläche \(A(x)\) bemalt. Welcher Graph gehört zu welchem Schild? Der grösste Wert ist jedes Mal gleich hoch gezeichnet. Ein Graph bleibt übrig.', teile=[
  t('Schild 1', 'Graph C', 'Das Schild ist überall gleich breit. Pro Zentimeter Höhe kommt immer gleich viel Fläche dazu, der Graph ist gerade.', "streichen('1')"),
  t('Schild 2', 'Graph E', 'Unten ist es breit: Die Fläche wächst schnell und gleichmässig. Beim Absatz wird es plötzlich schmal, von da an wächst sie langsamer und wieder gleichmässig. Der Graph hat einen Knick.', "streichen('2')"),
  t('Schild 3', 'Graph D', 'Unten ist das Schild schmal, es kommt zuerst wenig Fläche dazu. Nach oben wird es gleichmässig breiter, der Zuwachs wird immer grösser. Der Graph wird ohne Knick immer steiler.', "streichen('3')"),
  t('Schild 4', 'Graph B', 'Unten ist das Schild am breitesten, dort kommt am meisten Fläche dazu. Gegen die Spitze hin wird der Zuwachs immer kleiner. Der Graph wird immer flacher, fällt aber nie.', "streichen('4')"),
 ]),

 dict(id='k8', kompetenz='3.1-2', stufe='kern', titel='Badge vergessen', rechner=False, lernen='p4', bild=BILD_WEG, terme=False,
  auftrag=r'Selin fährt mit dem Velo zur Arbeit. Unterwegs merkt sie, dass der Badge zu Hause liegt. \(s(t)\) ist ihre Entfernung von zu Hause, auf der Strasse gemessen.', teile=[
  t('Nach wie vielen Minuten kehrt sie um, und wie weit ist sie dann von zu Hause weg?', r'Nach \(8\) Minuten, \(2\text{ km}\)', r'Bis zum Punkt \((8 \mid 2)\) wächst die Entfernung, danach nimmt sie ab. Bei \(t = 14\) ist sie wieder zu Hause, denn \(s(14) = 0\).',
    '(next(k/2 for k in range(1, 60) if weg((k + 1)/2) < weg(k/2)), weg(8))', werte=dict(s='lambda x: weg(x)', P='punkt(8, 2)')),
  t('Wie schnell fährt sie auf dem ersten und auf dem letzten Abschnitt? Gib beides in km/h an.', r'\(15\text{ km/h}\) und \(20\text{ km/h}\)',
    r'Erster Abschnitt: \(2\text{ km}\) in \(8\) Minuten.\[ 2 : \frac{8}{60} = 2 \cdot \frac{60}{8} = 15 \]Letzter Abschnitt: \(6\text{ km}\) in \(34 - 16 = 18\) Minuten.\[ 6 : \frac{18}{60} = 6 \cdot \frac{60}{18} = 20 \]Der letzte Abschnitt ist im Bild auch steiler.', '(weg(8)/8*60, (weg(34) - weg(16))/18*60)'),
  t('Wie viele Kilometer ist sie insgesamt gefahren?', r'\(10\text{ km}\)', r'Hin, zurück und nochmals hin: \(2 + 2 + 6 = 10\). Zwischen \(14\) und \(16\) Minuten bleibt sie zu Hause, da kommt nichts dazu.', 'sum(abs(weg(k + 1) - weg(k)) for k in range(34))'),
 ]),

 dict(id='k9', kompetenz='3.1-2', stufe='kern', titel='Doppelter Einsatz', rechner=False, lernen='p4', terme=False, lang=True,
  auftrag='Das Argument wird verdoppelt. Mit welchem Faktor muss man den Funktionswert multiplizieren?', teile=[
  t(r'Kreisfläche: \(A(r) = \pi r^2\)', r'Faktor \(4\)', r'Für \(r\) wird \(2r\) eingesetzt. Das Quadrat trifft auch die \(2\):\[ A(2r) = \pi (2r)^2 = 4\pi r^2 = 4 \cdot A(r) \]', 'pi*(2*3)**2/(pi*3**2)', werte=dict(A='lambda z: pi*z**2')),
  t(r'Fahrzeit für \(90\text{ km}\): \(t(v) = \frac{90}{v}\)', r'Faktor \(\frac{1}{2}\)', r'Doppelte Geschwindigkeit, halbe Zeit:\[ t(2v) = \frac{90}{2v} = \frac{1}{2} \cdot \frac{90}{v} = \frac{1}{2} \cdot t(v) \]', '(90/(2*5))/(90/5)', werte=dict(t='lambda z: 90/z')),
  t(r'Kosten für \(n\) Stück: \(K(n) = 20 + 3n\), von \(n = 10\) auf \(n = 20\)', r'Faktor \(1.6\)', r'\(K(10) = 20 + 30 = 50\) und \(K(20) = 20 + 60 = 80\).\[ \frac{80}{50} = 1.6 \]Wegen der festen Kosten von \(20\) verdoppeln sich die Kosten nicht.', '(20 + 3*20)/(20 + 3*10)', werte=dict(K='lambda z: 20 + 3*z', n=['10', '20'])),
 ]),

 dict(id='k10', kompetenz='3.1-2', stufe='kern', titel='Zuordnen: Eine Fahrt im Lift', rechner=False, lernen='p4', bild=BILD_LIFT, auswahl=list(LIFT),
  auftrag=r'Ein Lift fährt ohne Halt vom Erdgeschoss in den obersten Stock. Zuerst wird er gleichmässig schneller, dann fährt er mit gleicher Geschwindigkeit, am Schluss bremst er gleichmässig ab. Welcher Graph zeigt die Grösse über der Zeit \(t\)? Ein Graph bleibt übrig.', teile=[
  t('Höhe über dem Erdgeschoss', 'Graph D', 'Der Lift beginnt unten bei null und ist am Schluss oben. Beim Anfahren und beim Bremsen ändert sich die Höhe langsam, der Graph ist dort flach. In der Mitte steigt sie gleichmässig.', 'lift(HOEHE)'),
  t('Geschwindigkeit', 'Graph E', 'Die Geschwindigkeit steigt von null an, bleibt eine Zeit lang gleich und sinkt wieder auf null. Der Graph beschreibt nicht den Weg des Lifts.', 'lift(TEMPO)'),
  t('Abstand zum obersten Stock', 'Graph B', 'Am Anfang ist der Abstand am grössten, am Schluss null. Um so viel, wie die Höhe zunimmt, nimmt der Abstand ab.', 'lift(lambda z: 1 - HOEHE(z))'),
  t('Anzahl Personen im Lift', 'Graph A', 'Unterwegs steigt niemand ein oder aus. Der Wert bleibt gleich, der Graph ist horizontal.', 'lift(lambda z: 0.5)'),
 ]),

 # ══ 3.1-3 Text, Tabelle, Gleichung, Graph: Kern (8 Aufgaben, 24 Teile) ════════════════════════════
 dict(id='k11', kompetenz='3.1-3', stufe='kern', titel='Wert gesucht, Stelle gesucht', rechner=False, lernen='p2', terme=False,
  auftrag=r'Gegeben sind \(f(x) = \frac{2}{5}x - 3\) und \(g(x) = -2x^2 + 3x + 4\). Berechne ohne Rechner.', teile=[
  t(r'\(g(-3)\)', r'\(-23\)', r'Negative Zahlen in Klammern einsetzen, zuerst quadrieren:\[ -2 \cdot (-3)^2 + 3 \cdot (-3) + 4 = -18 - 9 + 4 = -23 \]', '-2*(-3)**2 + 3*(-3) + 4', g='-2*x**2 + 3*x + 4'),
  t(r'\(g\!\left(\frac{1}{2}\right)\)', r'\(5\)', r'\[ -2 \cdot \left(\frac{1}{2}\right)^2 + 3 \cdot \frac{1}{2} + 4 = -\frac{1}{2} + \frac{3}{2} + 4 = 5 \]', '-2*(1/2)**2 + 3/2 + 4', g='-2*x**2 + 3*x + 4'),
  t(r'alle \(x\) mit \(f(x) = 7\)', r'\(\mathbb{L} = \{25\}\)', r'Der Funktionswert ist gegeben, gesucht ist die Stelle.\[ \frac{2}{5}x - 3 = 7 \]\[ \frac{2}{5}x = 10 \]\[ x = 10 \cdot \frac{5}{2} = 25 \]', 'menge((7 + 3)/(2/5))', f='2/5*x - 3'),
  t(r'alle \(x\) mit \(g(x) = 4\)', r'\(\mathbb{L} = \left\{0; \frac{3}{2}\right\}\)', r'\[ -2x^2 + 3x + 4 = 4 \]\[ -2x^2 + 3x = 0 \]\[ x(-2x + 3) = 0 \]Ein Produkt ist null, wenn ein Faktor null ist: \(x = 0\) oder \(x = \frac{3}{2}\).', 'menge(0, 3/2)', g='-2*x**2 + 3*x + 4'),
 ]),

 dict(id='k12', kompetenz='3.1-3', stufe='kern', titel='Hin und zurück am Graphen', rechner=False, lernen='p2', bild=BILD_LESE,
  auftrag=r'Lies am Graphen von \(f\) ab. Beide Enden gehören dazu.', teile=[
  t(r'alle \(x\) mit \(f(x) = 1\)', r'\(\mathbb{L} = \{-4; 2\}\)', r'Bei \(1\) auf der \(y\)-Achse beginnen und horizontal zum Graphen gehen. Die Horizontale trifft ihn zweimal. Vertikal darunter liest man \(-4\) und \(2\) ab.', 'menge(*[k/4 for k in range(-24, 21) if abs(lese(k/4) - 1) < 1e-9])', werte=dict(f='lambda x: lese(x)')),
  t(r'alle \(x\) mit \(f(x) = 3\)', r'\(-2 \leq x \leq 0\)', r'Auf der Höhe \(3\) verläuft der Graph horizontal. Jede Stelle von \(-2\) bis und mit \(0\) hat den Wert \(3\), nicht nur die beiden Ecken.', "bereich('-6 <= x <= 5 and abs(lese(max(-6, min(5, x))) - 3) < 1e-9')", werte=dict(f='lambda x: lese(max(-6, min(5, x)))')),
  t(r'\(f(6)\)', 'Gibt es nicht.', r'Der Graph endet bei \(x = 5\). Die Zahl \(6\) gehört nicht zur Definitionsmenge \(D = \left[-6; 5\right]\).', "'Gibt es nicht.' if not -6 <= 6 <= 5 else 'Gibt es.'"),
 ]),

 dict(id='k13', kompetenz='3.1-3', stufe='kern', titel='Zuordnen: Wo liegt der Punkt?', rechner=False, lernen='p2', auswahl=['auf dem Graphen', 'oberhalb des Graphen', 'unterhalb des Graphen'],
  auftrag=r'Gegeben ist die Funktion \(f(x) = \frac{1}{2}x^2 - 3x + 1\). Wo liegt der Punkt? Entscheide mit einer Rechnung. Eine Antwort kann mehrmals oder gar nicht vorkommen.', teile=[
  t(r'\(A(4 \mid -3)\)', 'auf dem Graphen', r'Die erste Koordinate einsetzen: \(f(4) = 8 - 12 + 1 = -3\). Das ist genau die zweite Koordinate.', 'lage(lambda x: x*x/2 - 3*x + 1, 4, -3)', f='x**2/2 - 3*x + 1'),
  t(r'\(B(-2 \mid 10)\)', 'oberhalb des Graphen', r'\(f(-2) = 2 + 6 + 1 = 9\). An dieser Stelle liegt der Graph auf der Höhe \(9\), der Punkt auf der Höhe \(10\).', 'lage(lambda x: x*x/2 - 3*x + 1, -2, 10)', f='x**2/2 - 3*x + 1'),
  t(r'\(C(6 \mid 1)\)', 'auf dem Graphen', r'\(f(6) = 18 - 18 + 1 = 1\). Auch dieser Punkt liegt auf dem Graphen.', 'lage(lambda x: x*x/2 - 3*x + 1, 6, 1)', f='x**2/2 - 3*x + 1'),
 ]),

 dict(id='k14', kompetenz='3.1-3', stufe='kern', titel='Tabelle und Gleichung', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag=r'Zu jeder Tabelle gehört genau eine dieser Gleichungen:<br><span style="white-space:nowrap">(1)&nbsp;\(y = 5 - x\)</span> &emsp; <span style="white-space:nowrap">(2)&nbsp;\(y = 5 - x^2\)</span> &emsp; <span style="white-space:nowrap">(3)&nbsp;\(y = 14 - x\)</span> &emsp; <span style="white-space:nowrap">(4)&nbsp;\(y = \frac{24}{x}\)</span>', teile=[
  t('Welche Gleichung passt? Bei welchen Spalten passt auch Gleichung (1)?' + wertetabelle([0, 1, 2, 4], [5, 4, 1, '−11']), r'Gleichung (2). In den Spalten \(0\) und \(1\) passt auch (1).',
    r'Einsetzen in (1) gibt \(5\), \(4\), \(3\), \(1\). Einsetzen in (2) gibt \(5\), \(4\), \(1\), \(-11\).<br>Ab \(x = 2\) passt nur noch (2). Zwei passende Spalten genügen also nicht, man muss alle prüfen.', "zur_tabelle([0, 1, 2, 4], [5, 4, 1, -11])", werte=dict(x='2')),
  t('Welche Gleichung passt? Welche Zahl fehlt?' + wertetabelle([2, 3, 8, '?'], [12, 8, 3, 1.5]), r'Gleichung (4). Es fehlt \(16\).',
    r'In den ersten drei Spalten ist \(x \cdot y\) gleich \(24\), das passt zu (4). Zu (3) passt nur die erste Spalte, denn \(14 - 3 = 11\).<br>Aus \(\frac{24}{x} = 1.5\) folgt \(x = \frac{24}{1.5} = 16\).', "zur_tabelle([2, 3, 8], [12, 8, 3], 1.5)", werte=dict(x='16')),
  t(r'Bei welchen \(x\) hat Gleichung (2) den Wert \(-4\)?', r'\(\mathbb{L} = \{-3; 3\}\)', r'\[ 5 - x^2 = -4 \]\[ x^2 = 9 \]Zwei Zahlen haben das Quadrat \(9\), nämlich \(3\) und \(-3\).', 'menge(*nullstellen(lambda z: 5 - z*z + 4, -20, 20.1))'),
 ]),

 dict(id='k15', kompetenz='3.1-3', stufe='kern', titel='Zuordnen: Welche Punkte passen?', rechner=False, lernen='p3', auswahl=['nur A und B', 'nur A und C', 'nur B und C', 'alle drei', 'keiner'],
  auftrag=r'Auf dem Graphen einer Funktion liegen \(A(0 \mid 4)\), \(B(1 \mid 3)\) und \(C(2 \mid 0)\). Welche dieser Punkte erfüllen die Gleichung? Eine Antwort bleibt übrig.', teile=[
  t(r'\(y = 4 - x\)', 'nur A und B', r'Bei \(0\), \(1\) und \(2\) sind die Werte \(4\), \(3\) und \(2\). Der Punkt \(C\) müsste die Höhe \(2\) haben.', 'passend(lambda x: 4 - x)', y='4 - x'),
  t(r'\(y = 4 - 2x\)', 'nur A und C', r'Die Werte sind \(4\), \(2\) und \(0\). Der Punkt \(B\) liegt höher.', 'passend(lambda x: 4 - 2*x)', y='4 - 2*x'),
  t(r'\(y = 6 - 3x\)', 'nur B und C', r'Die Werte sind \(6\), \(3\) und \(0\). Schon die erste Probe mit \(A\) scheitert.', 'passend(lambda x: 6 - 3*x)', y='6 - 3*x'),
  t(r'\(y = 4 - x^2\)', 'alle drei', r'Die Werte sind \(4\), \(3\) und \(0\). Von den vier Gleichungen kann nur diese zum Graphen gehören. Zwei passende Punkte genügen nicht.', 'passend(lambda x: 4 - x*x)', y='4 - x**2'),
 ]),

 dict(id='k16', kompetenz='3.1-3', stufe='kern', titel='Zusammenhang als Gleichung', rechner=False, lernen='p3', lang=True, terme=False,
  auftrag='Schreib die abhängige Grösse als Funktion der anderen. Verwende die angegebenen Buchstaben.', teile=[
  t(r'Ein Rechteck ist doppelt so lang wie breit. Der Umfang \(U\) hängt von der Breite \(b\) ab.', r'\(U(b) = 6b\)', r'Das Argument ist \(b\). Die Länge ist \(2b\).\[ U(b) = 2 \cdot (2b + b) = 6b \]', '2*(2*b + b)', werte=dict(U='lambda z: 6*z')),
  t(r'Der Flächeninhalt \(A\) eines Quadrats hängt von der Länge \(d\) der Diagonale ab.', r'\(A(d) = \frac{1}{2}d^2\)', r'Das Argument ist \(d\). Die Seite sei \(s\). Mit dem Satz des Pythagoras ist \(s^2 + s^2 = d^2\), also \(2s^2 = d^2\). Die Fläche ist \(s^2\), und das ist die Hälfte von \(d^2\).', '(d/sqrt(2))**2', werte=dict(A='lambda z: z*z/2', s='d/sqrt(2)')),
  t(r'Ein Förderband braucht für \(45\text{ m}\) die Zeit \(t\) (in Sekunden). Sie hängt von der Geschwindigkeit \(v\) ab (in Metern pro Sekunde).', r'\(t(v) = \frac{45}{v}\)', r'Das Argument ist \(v\). Weg ist Geschwindigkeit mal Zeit: \(45 = v \cdot t\). Auflösen nach \(t\) gibt \(t = \frac{45}{v}\). Sinnvoll ist das nur für \(v \gt 0\).', '45/v', werte=dict(t=['45/v', 'lambda z: 45/z'])),
 ]),

 dict(id='k17', kompetenz='3.1-3', stufe='kern', titel='Tabelle ausfüllen und zeichnen', rechner=False, lernen='p3', lang=True, karo=90, terme=False,
  auftrag='Fülle die Wertetabelle aus und zeichne den Graphen.', teile=[
  t(r'\(f(x) = -\frac{1}{2}x^2 + 2x + 2\)' + wertetabelle(['−1', 0, 1, 2, 3, 4, 5], [' '] * 7, True), wertetabelle(['−1', 0, 1, 2, 3, 4, 5], [rf'\({v}\)' for v in (-0.5, 2, 3.5, 4, 3.5, 2, -0.5)]) + SKIZZE_BOGEN,
    r'Zum Beispiel bei \(x = -1\):\[ -\frac{1}{2} \cdot (-1)^2 + 2 \cdot (-1) + 2 \]\[ = -0.5 - 2 + 2 = -0.5 \]Zuerst quadrieren, dann mit \(-\frac{1}{2}\) multiplizieren.<br>Die Punkte mit einer glatten Kurve verbinden, nicht mit dem Lineal.', '(' + ', '.join(f'-({x})**2/2 + 2*({x}) + 2' for x in range(-1, 6)) + ')', f='-x**2/2 + 2*x + 2', x=['-1'], platz=0),
  t(r'\(g(x) = \frac{6}{x}\) für \(x \gt 0\)' + wertetabelle([1, 1.5, 2, 3, 4, 6], [' '] * 6, True), wertetabelle([1, 1.5, 2, 3, 4, 6], [rf'\({v}\)' for v in (6, 4, 3, 2, 1.5, 1)]) + SKIZZE_HYPERBEL,
    r'Zum Beispiel \(g(1.5) = \frac{6}{1.5} = 4\). Der Graph kommt beiden Achsen immer näher, berührt sie aber nicht: \(x = 0\) ist verboten, und \(\frac{6}{x}\) wird nie null.', '(' + ', '.join(f'6/{x}' for x in (1, 1.5, 2, 3, 4, 6)) + ')', g='6/x', platz=0),
 ]),

 dict(id='k18', kompetenz='3.1-3', stufe='kern', titel='Passend machen', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag='Bestimme die fehlende Zahl.', teile=[
  t(r'Der Graph von \(f(x) = ax^2 - 3\) geht durch \(P(-2 \mid 5)\).', r'\(a = 2\)', r'Die Koordinaten von \(P\) erfüllen die Gleichung, also ist \(f(-2) = 5\).\[ a \cdot (-2)^2 - 3 = 5 \]\[ 4a = 8 \]\[ a = 2 \]', '(5 + 3)/(-2)**2', f='2*x**2 - 3', werte=dict(P='punkt(-2, 5)')),
  t(r'Der Graph von \(g(x) = \frac{k}{x} + 1\) geht durch \(Q(4 \mid -2)\).', r'\(k = -12\)', r'\[ \frac{k}{4} + 1 = -2 \]\[ \frac{k}{4} = -3 \]\[ k = -12 \]', '(-2 - 1)*4', g='-12/x + 1', werte=dict(Q='punkt(4, -2)')),
 ]),

 # ══ 3.1-4 Funktionen im Sachzusammenhang: Kern (4 Aufgaben, 14 Teile) ═════════════════════════════
 dict(id='k19', kompetenz='3.1-4', stufe='kern', titel='Text, Gleichung und Graph', rechner=False, lernen='p3', bild=BILD_SITUATION, lang=True, terme=False,
  auftrag=r'Welche Gleichung und welcher Graph gehören zum Text? Achte auf die Zahlen an den Achsen. Zwei Gleichungen und ein Graph bleiben übrig.<br><span style="white-space:nowrap">(1)&nbsp;\(y = 20x + 2\)</span> &emsp; <span style="white-space:nowrap">(2)&nbsp;\(y = 2x + 20\)</span> &emsp; <span style="white-space:nowrap">(3)&nbsp;\(y = 100 - 20x\)</span> &emsp; <span style="white-space:nowrap">(4)&nbsp;\(y = 100 - 2x\)</span> &emsp; <span style="white-space:nowrap">(5)&nbsp;\(y = 2x^2\)</span> &emsp; <span style="white-space:nowrap">(6)&nbsp;\(y = (2x)^2\)</span>', teile=[
  t(r'Der Akku eines E-Bikes ist zu \(20\,\%\) geladen. An der Ladestation kommen pro Minute \(2\) Prozentpunkte dazu. \(x\): Ladezeit in Minuten, \(y\): Ladestand in Prozent', 'Gleichung (2) und Graph C',
    r'Der Anfangswert \(20\) steht allein, die Zunahme \(2\) steht bei \(x\). Auf \(100\) ist der Akku nach \(40\) Minuten, das passt zu C.', 'paar(lambda x: 20 + 2*x)', y='20 + 2*x'),
  t(r'Ein voller Akku verliert beim Fahren pro Stunde \(20\) Prozentpunkte. \(x\): Fahrzeit in Stunden, \(y\): Ladestand in Prozent', 'Gleichung (3) und Graph A',
    r'Am Anfang steht \(100\), pro Stunde kommt \(20\) weg. Nach \(5\) Stunden ist der Akku leer, der Graph endet bei \((5 \mid 0)\).', 'paar(lambda x: 100 - 20*x)', y='100 - 20*x', werte=dict(P='punkt(5, 0)')),
  t(r'Auf einer \(2\text{ mm}\) dicken Matte liegt ein Stapel aus Brettern, jedes \(20\text{ mm}\) dick. \(x\): Anzahl Bretter, \(y\): gesamte Höhe in Millimetern', 'Gleichung (1) und Graph E',
    r'Pro Brett kommen \(20\) dazu, die Matte zählt einmal. Der Graph beginnt knapp über null und steigt mit jedem Schritt um \(20\). Eigentlich gehören nur die Punkte bei ganzen Zahlen dazu, die Linie verbindet sie.', 'paar(lambda x: 20*x + 2)', y='20*x + 2'),
  t(r'Zwei gleich grosse quadratische Platten haben die Seite \(x\) (in dm). \(y\): Fläche beider Platten zusammen (in \(\text{dm}^2\))', 'Gleichung (5) und Graph B',
    r'Eine Platte hat die Fläche \(x^2\), zwei haben \(2x^2\). Bei \(x = 5\) sind das \(50\), das zeigt nur B. Gleichung (6) wäre eine einzige Platte mit doppelter Seite.', 'paar(lambda x: 2*x*x)', y='2*x**2'),
 ]),

 dict(id='k20', kompetenz='3.1-4', stufe='kern', titel='Die Anzeige an der Haltestelle', unbekannte='t', rechner=False, lernen='p6', lang=True, karo=60, terme=False,
  auftrag=r'Eine Anzeige zeigt, in wie vielen Minuten der Bus kommt, auf ganze Minuten abgerundet. Kommt er in \(t\) Minuten, so zeigt sie die Zahl \(a(t)\), zum Beispiel \(a(3.7) = 3\). Betrachtet werden die Zeiten \(0 \leq t \lt 5\).', teile=[
  t(r'Die Anzeige zeigt \(2\). Für welche \(t\) ist das so?', r'\(2 \leq t \lt 3\)', r'Von \(2\) Minuten an wird auf \(2\) abgerundet. Bei genau \(3\) Minuten steht schon \(3\) da. Also gehört \(2\) dazu und \(3\) nicht.', "bereich('0 <= t < 5 and anzeige(t) == 2', 't')", platz=30),
  t(r'Gib die Definitionsmenge \(D\) und die Wertemenge \(W\) an.', anzeigemengen(), r'Die Zeiten stehen im Text. Angezeigt werden nur ganze Zahlen, darum ist \(W\) eine Aufzählung und kein Intervall. Die Zahl \(5\) kommt nicht vor, weil \(t = 5\) nicht zu \(D\) gehört.', 'anzeigemengen()', werte=dict(t='5'), platz=30),
  t('Zeichne den Graphen. Zeige bei jedem Ende mit einer Klammer, ob der Punkt dazugehört.', SKIZZE_ANZEIGE, r'Fünf horizontale Strecken, jede ist \(1\) breit. Ihr linkes Ende gehört jeweils dazu, ihr rechtes nicht. So hat jedes \(t\) genau einen Wert, auch die ganzen Zahlen.', '[anzeige(z) for z in (0, 0.9, 1, 3.7, 4, 4.99)] == [0, 0, 1, 3, 4, 4]', platz=0),
 ]),

 dict(id='k21', kompetenz='3.1-4', stufe='kern', titel='Drohne über dem Dach', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag=r'Eine Drohne startet auf einem Flachdach, steigt und landet danach auf dem Boden. Für ihre Höhe \(h(t)\) über dem Boden (in m, \(t\) in s) gilt bis zur Landung:\[ h(t) = 4t + 6 \quad \text{für } 0 \leq t \leq 15 \]\[ h(t) = 96 - 2t \quad \text{für } t \gt 15 \]', teile=[
  t(r'Berechne \(h(5)\) und \(h(30)\).', r'\(h(5) = 26\) und \(h(30) = 36\)', r'Zuerst schauen, welche Zeile gilt. Die Zeit \(5\) liegt zwischen \(0\) und \(15\), die Zeit \(30\) danach.\[ h(5) = 4 \cdot 5 + 6 = 26 \]\[ h(30) = 96 - 2 \cdot 30 = 36 \]', '(flug(5), flug(30))', werte=dict(h='flug')),
  t(r'Wann ist die Drohne \(46\text{ m}\) hoch?', r'Nach \(10\) s und nach \(25\) s', r'In beiden Zeilen nachsehen.\[ 4t + 6 = 46 \]\[ t = 10 \]Das liegt zwischen \(0\) und \(15\), ist also gültig.\[ 96 - 2t = 46 \]\[ t = 25 \]Auch das ist gültig, denn \(25 \gt 15\).', '((46 - 6)/4, (96 - 46)/2)', werte=dict(t=['10', '25'])),
  t('Wie hoch ist das Dach, und wann landet die Drohne auf dem Boden?', r'\(6\text{ m}\), nach \(48\) s', r'Am Anfang ist \(t = 0\): \(h(0) = 6\).<br>Bei der Landung ist die Höhe null. Das kommt in der zweiten Zeile vor:\[ 96 - 2t = 0 \]\[ t = 48 \]', '(flug(0), 96/2)', werte=dict(h='flug', t=['0', '48'])),
 ]),

 dict(id='k22', kompetenz='3.1-4', stufe='kern', titel='Der Schnee schmilzt', rechner=False, lernen='p6', lang=True, karo=60, terme=False,
  auftrag=r'Auf einer Terrasse liegen \(36\text{ cm}\) Schnee. Er schmilzt gleichmässig, pro Tag um \(4.5\text{ cm}\). \(S(t)\) ist die Schneehöhe in cm nach \(t\) Tagen.', teile=[
  t(r'Schreib die Funktionsgleichung auf.', r'\(S(t) = 36 - 4.5t\)', r'Am Anfang sind es \(36\), pro Tag kommen \(4.5\) weg. Nach \(t\) Tagen sind \(4.5t\) weggeschmolzen.', '36 - 4.5*t', werte=dict(S='lambda z: 36 - 4.5*z'), platz=30),
  t(r'Welche Definitionsmenge \(D\) und welche Wertemenge \(W\) sind sinnvoll, bis der Schnee weg ist?', r'\(D = \left[0; 8\right]\), \(W = \left[0; 36\right]\)', r'Der Schnee ist weg, wenn \(S(t) = 0\) ist:\[ 36 - 4.5t = 0 \]\[ t = 8 \]Die Zeit läuft von \(0\) bis \(8\), die Höhe geht von \(36\) auf \(0\) zurück. Danach gibt die Gleichung negative Höhen, die es nicht gibt.',
    'schmelzen(36, 4.5)', werte=dict(S='lambda z: 36 - 4.5*z', t='8'), platz=50),
  t('Zeichne den Graphen und lies ab, nach wie vielen Tagen noch halb so viel Schnee liegt.', r'Nach \(4\) Tagen' + SKIZZE_SCHNEE, r'Die Enden \((0 \mid 36)\) und \((8 \mid 0)\) mit einer Strecke verbinden. Die halbe Höhe ist \(18\text{ cm}\). Die Horizontale bei \(18\) trifft den Graphen bei \(t = 4\).', '(36 - 36/2)/4.5', platz=0),
  t(r'Was bedeutet \(S(6) = 9\) in Worten?', r'Nach \(6\) Tagen liegen noch \(9\text{ cm}\) Schnee.', r'In der Klammer steht die Zeit in Tagen, rechts die Schneehöhe in Zentimetern.<br>Kontrolle: \(36 - 4.5 \cdot 6 = 36 - 27 = 9\)', '(6, 36 - 4.5*6)', werte=dict(S='lambda z: 36 - 4.5*z'), platz=15),
 ]),

 # ══ 3.1-5 Schreibweisen: Kern (2 Aufgaben, 6 Teile) ═══════════════════════════════════════════════
 dict(id='k23', kompetenz='3.1-5', stufe='kern', titel='Richtig gelesen?', rechner=False, lernen='p5', terme=False,
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(u \longmapsto 5u + 1\) und \(y = 5x + 1\) beschreiben mit \(D = \mathbb{R}\) dieselbe Funktion.', 'Richtig', r'Der Name des Arguments spielt keine Rolle. Beide Male wird mit \(5\) multipliziert und \(1\) addiert.', '[(lambda u: 5*u + 1)(k) for k in range(-5, 6)] == [5*x + 1 for x in range(-5, 6)]'),
  t(r'Für \(f(x) = x^2\) ist \(f(2x) = 2 \cdot f(x)\).', 'Falsch', r'\(f(2x) = (2x)^2 = 4x^2\), aber \(2 \cdot f(x) = 2x^2\). Mit \(x = 3\) sind das \(36\) und \(18\). Nur für \(x = 0\) stimmen sie überein.', 'all((2*k)**2 == 2*k**2 for k in (1, 2, 3))', f='x**2'),
  t(r'Ist \(f(x) = 7\) für alle \(x\), so ist \(f(-3) = 7\).', 'Richtig', r'Im Funktionsterm kommt \(x\) nicht vor. Der Wert ist an jeder Stelle \(7\), nicht \(-21\) und nicht \(-3\).', '(lambda x: 7)(-3) == 7', f='7'),
 ]),

 dict(id='k24', kompetenz='3.1-5', stufe='kern', titel='Übersetzen', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Schreib in der verlangten Form.', teile=[
  t(r'Als Zuordnungsvorschrift \(x \longmapsto \ldots\): «Von der Zahl wird das Quadrat gebildet, davon wird \(9\) subtrahiert, das Ergebnis wird halbiert.»', r'\(x \longmapsto \frac{x^2 - 9}{2}\)', r'Der Reihe nach: \(x^2\), dann \(x^2 - 9\), dann alles durch \(2\). Der Bruchstrich fasst \(x^2 - 9\) zusammen.', "r'\\(x \\longmapsto \\frac{x^2 - 9}{2}\\)' if gleich(((5)**2 - 9)/2, 8) else ''"),
  t(r'In der Vollform \(f{:}\ D \longrightarrow W,\ x \longmapsto f(x)\): Die Funktion heisst \(h\) mit \(h(t) = \frac{12}{t}\), eingesetzt werden alle Zahlen von \(2\) bis und mit \(6\).', r'\(h{:}\ \left[2; 6\right] \longrightarrow \left[2; 6\right],\ t \longmapsto \frac{12}{t}\)', r'\(D = \left[2; 6\right]\) steht im Text. Die Werte fallen von \(h(2) = 6\) auf \(h(6) = 2\), also ist auch \(W = \left[2; 6\right]\). Dass \(D\) und \(W\) gleich sind, ist Zufall.',
    "vollform('h', 't', r'\\frac{12}{t}', lambda z: 12/z, 2, 6)", werte=dict(h='lambda z: 12/z')),
  t(r'Als Gleichung mit \(x\) und \(y\), dazu die Wertemenge \(W\): \(g{:}\ \left[1; 9\right] \longrightarrow W,\ t \longmapsto \sqrt{t}\)', r'\(y = \sqrt{x}\) mit \(W = \left[1; 3\right]\)', r'Statt \(t\) steht \(x\), statt \(g(t)\) steht \(y\). Die Wurzel wächst von \(\sqrt{1} = 1\) bis \(\sqrt{9} = 3\).', r"rf'\(y = \sqrt{{x}}\) mit \(W = \left[{sqrt(1):g}; {sqrt(9):g}\right]\)'", werte=dict(y='sqrt(x)', g='lambda z: sqrt(z)')),
 ]),

 # ══ 3.1-6 Gleichungen am Graphen: Kern (4 Aufgaben, 12 Teile) ═════════════════════════════════════
 dict(id='k25', kompetenz='3.1-6', stufe='kern', titel='Treffpunkte mit den Achsen', rechner=False, lernen='p8', terme=False,
  auftrag=r'Berechne alle Schnittpunkte des Graphen mit der \(y\)-Achse und mit der \(x\)-Achse.', teile=[
  t(r'\(f(x) = \frac{2}{3}x + 4\)', r'\(S_y(0 \mid 4)\), \(N(-6 \mid 0)\)', r'\(y\)-Achse: \(f(0) = 4\).<br>\(x\)-Achse:\[ \frac{2}{3}x + 4 = 0 \]\[ \frac{2}{3}x = -4 \]\[ x = -4 \cdot \frac{3}{2} = -6 \]', '(punkt(0, 4), punkt(-4*3/2, 0))', f='2/3*x + 4', x=['-6']),
  t(r'\(f(x) = x^2 + 2x - 15\)', r'\(S_y(0 \mid -15)\), \(N_1(-5 \mid 0)\), \(N_2(3 \mid 0)\)', r'\(y\)-Achse: \(f(0) = -15\).<br>\(x\)-Achse:\[ x^2 + 2x - 15 = 0 \]\[ (x + 5)(x - 3) = 0 \]Also ist \(x = -5\) oder \(x = 3\).', '(punkt(0, -15), punkt(-1 - sqrt(16), 0), punkt(-1 + sqrt(16), 0))', f='x**2 + 2*x - 15', x=['-5', '3']),
  t(r'\(f(x) = 2x^2 + 3\)', r'\(S_y(0 \mid 3)\), kein Schnittpunkt mit der \(x\)-Achse', r'\(y\)-Achse: \(f(0) = 3\).<br>\(x\)-Achse: Ein Quadrat ist nie negativ, also gilt für jedes \(x\):\[ 2x^2 + 3 \geq 3 \]Der Funktionswert ist nie null. Der Graph liegt ganz über der \(x\)-Achse.', "r'\\(S_y(0 \\mid 3)\\), kein Schnittpunkt mit der \\(x\\)-Achse' if min(2*(k/50)**2 + 3 for k in range(-500, 501)) > 0 else ''", f='2*x**2 + 3'),
 ]),

 dict(id='k26', kompetenz='3.1-6', stufe='kern', titel='Auf einer Höhe', rechner=False, lernen='p9', bild=BILD_STEIGT,
  auftrag=r'Löse mit dem Graphen von \(f\). Die markierten Punkte liegen genau auf Gitterpunkten. Rechts vom Bild geht der Graph weiter nach oben, links weiter nach unten.', teile=[
  t(r'\(f(x) = 2\)', r'\(\mathbb{L} = \{-2; 4\}\)', r'Die Horizontale bei \(2\) berührt den Graphen im Hochpunkt \((-2 \mid 2)\) und schneidet ihn in \((4 \mid 2)\).', 'menge(*[k/2 for k in range(-10, 11) if abs(STEIGT(k/2) - 2) < 1e-9])', werte=dict(f='lambda x: STEIGT(x)', P=['punkt(-2, 2)', 'punkt(4, 2)'])),
  t(r'Wie viele Lösungen hat \(f(x) = 1\)?', r'\(3\)', r'Die Horizontale bei \(1\) liegt zwischen dem Tiefpunkt und dem Hochpunkt. Sie trifft den Graphen dreimal: im Anstieg links, im fallenden Stück und im Anstieg rechts.', 'loesungen(STEIGT, 1)', werte=dict(f='lambda x: STEIGT(x)', x='stelle(lambda z: STEIGT(z) - 1, -4, -2)')),
 ]),

 dict(id='k27', kompetenz='3.1-6', stufe='kern', titel='Lösungen sehen', rechner=False, lernen='p9', bild=BILD_ZWEI,
  auftrag=r'Das Bild zeigt \(f(x) = 4x - x^2\) und \(g(x) = x\). Ausserhalb des Bildes laufen beide Graphen in der gleichen Weise weiter. Lies die Lösungsmenge ab. Zeichne wenn nötig eine Linie dazu.', teile=[
  t(r'\(4x - x^2 = x\)', r'\(\mathbb{L} = \{0; 3\}\)', r'Links steht \(f(x)\), rechts \(g(x)\). Die Lösungen sind die \(x\)-Werte der Schnittpunkte.<br>Kontrolle bei \(3\): \(4 \cdot 3 - 3^2 = 3\)', 'menge(*[k/2 for k in range(-10, 21) if abs(4*(k/2) - (k/2)**2 - k/2) < 1e-9])', f='4*x - x**2', g='x', x=['0', '3']),
  t(r'\(4x - x^2 \lt x\)', r'\(\mathbb{L} = \left]-\infty; 0\right[ \cup \left]3; +\infty\right[\)', r'Gesucht sind die Stellen, an denen die Parabel unter der Geraden liegt. Das ist links von \(0\) und rechts von \(3\) der Fall. An den Schnittpunkten selbst sind die Werte gleich, darum gehören sie nicht dazu.', "bereich('4*x - x**2 < x')", f='4*x - x**2', g='x', x=['5']),
  t(r'\(4x - x^2 = 4\)', r'\(\mathbb{L} = \{2\}\)', r'Rechts steht eine feste Zahl. Man zeichnet die Horizontale \(y = 4\). Sie berührt die Parabel im höchsten Punkt \((2 \mid 4)\), es gibt nur eine Lösung. Die Gerade \(g\) braucht man hier nicht.', 'menge(*[k/2 for k in range(-10, 21) if abs(4*(k/2) - (k/2)**2 - 4) < 1e-9])', f='4*x - x**2', y='4', werte=dict(P='punkt(2, 4)'), x=['2']),
 ]),

 dict(id='k28', kompetenz='3.1-6', stufe='kern', titel='Zuordnen: Was ist zu tun?', rechner=False, lernen='p8', auswahl=[r'\(f(0)\) berechnen', r'\(f(2)\) berechnen', r'\(f(2) = 0\) prüfen', r'\(f(x) = 0\) lösen', r'\(f(x) = 2\) lösen'],
  auftrag=r'Von einer Funktion \(f\) kennt man die Gleichung. Welche Rechnung beantwortet die Frage? Eine Rechnung bleibt übrig.', teile=[
  t(r'Wo schneidet der Graph die \(y\)-Achse?', r'\(f(0)\) berechnen', r'Auf der \(y\)-Achse ist \(x = 0\). Diese Stelle ist bekannt, also einsetzen.', 'absicht(x=0)', terme=False),
  t(r'An welchen Stellen liegt der Graph auf der Höhe \(2\)?', r'\(f(x) = 2\) lösen', r'Die Höhe ist der Funktionswert. Er ist bekannt, die Stelle ist gesucht.', 'absicht(y=2)', terme=False, f='2'),
  t(r'Wie hoch liegt der Graph an der Stelle \(2\)?', r'\(f(2)\) berechnen', r'Jetzt ist die Stelle bekannt und der Funktionswert gesucht, also einsetzen.', 'absicht(x=2)', terme=False),
  t(r'Wo schneidet der Graph die \(x\)-Achse?', r'\(f(x) = 0\) lösen', r'Auf der \(x\)-Achse ist der Funktionswert \(0\). Gesucht sind die Stellen, also eine Gleichung lösen.', 'absicht(y=0)', terme=False, f='0'),
 ]),

 # ══ 3.1-7 Schnittpunkte zweier Graphen: Kern (3 Aufgaben, 6 Teile) ════════════════════════════════
 dict(id='k29', kompetenz='3.1-7', stufe='kern', titel='Gemeinsame Punkte berechnen', rechner=False, lernen='p10', terme=False,
  auftrag=r'Berechne alle Schnittpunkte der Graphen von \(f\) und \(g\).', teile=[
  t(r'\(f(x) = x^2 - 4x - 1\) und \(g(x) = 2x - 6\)', r'\(S_1(1 \mid -4)\), \(S_2(5 \mid 4)\)', r'Gleichsetzen und alles auf eine Seite nehmen:\[ x^2 - 4x - 1 = 2x - 6 \]\[ x^2 - 6x + 5 = 0 \]\[ (x - 1)(x - 5) = 0 \]In eine der Gleichungen einsetzen: \(g(1) = 2 - 6 = -4\) und \(g(5) = 10 - 6 = 4\)', '(punkt(3 - sqrt(9 - 5), 2*1 - 6), punkt(3 + sqrt(9 - 5), 2*5 - 6))', f='x**2 - 4*x - 1', g='2*x - 6', x=['1', '5']),
  t(r'\(f(x) = 2x^2 - 3x - 1\) und \(g(x) = -2x^2 - x + 5\)', r'\(S_1(-1 \mid 4)\), \(S_2\left(\frac{3}{2} \mid -1\right)\)', r'\[ 2x^2 - 3x - 1 = -2x^2 - x + 5 \]\[ 4x^2 - 2x - 6 = 0 \]\[ 2x^2 - x - 3 = 0 \]\[ x = \frac{1 \pm \sqrt{1 + 24}}{4} = \frac{1 \pm 5}{4} \]Also ist \(x = -1\) oder \(x = \frac{3}{2}\).<br>\(f(-1) = 2 + 3 - 1 = 4\) und \(f\!\left(\frac{3}{2}\right) = 4.5 - 4.5 - 1 = -1\)',
    '(punkt((1 - 5)/4, 2 + 3 - 1), punkt((1 + 5)/4, 2*1.5**2 - 3*1.5 - 1))', f='2*x**2 - 3*x - 1', g='-2*x**2 - x + 5', werte=dict(x=['-1', '3/2'])),
  t(r'\(f(x) = x^2 + x + 4\) und \(g(x) = -x + 1\)', r'Es gibt keinen Schnittpunkt, \(\mathbb{L} = \{\,\}\).', r'\[ x^2 + x + 4 = -x + 1 \]\[ x^2 + 2x + 3 = 0 \]Die Diskriminante ist \(2^2 - 4 \cdot 1 \cdot 3 = -8\), also negativ. Die Gleichung hat keine reelle Lösung.', 'menge(*nullstellen(lambda z: z*z + z + 4 - (1 - z), -20, 20))', f='x**2 + x + 4', g='-x + 1'),
 ]),

 dict(id='k30', kompetenz='3.1-7', stufe='kern', titel='Zeichnen und nachrechnen', rechner=False, lernen='p10', lang=True, karo=80, terme=False,
  auftrag=r'Gegeben sind \(f(x) = 4 - \frac{1}{4}x^2\) und \(g(x) = \frac{1}{2}x - 2\).', teile=[
  t(r'Zeichne beide Graphen für \(-6 \leq x \leq 6\) in dasselbe Koordinatensystem und lies die Schnittpunkte ab. Prüfe sie durch Einsetzen.', r'\(S_1(-6 \mid -5)\), \(S_2(4 \mid 0)\)' + SKIZZE_SCHNITT,
    r'Kontrolle für \(x = -6\):\[ f(-6) = 4 - \frac{36}{4} = -5 \]\[ g(-6) = -3 - 2 = -5 \]Kontrolle für \(x = 4\):\[ f(4) = 4 - \frac{16}{4} = 0 \]\[ g(4) = 2 - 2 = 0 \]', '(punkt(-1 - sqrt(1 + 24), 4 - (-6)**2/4), punkt(-1 + sqrt(1 + 24), 4 - 4**2/4))', f='4 - x**2/4', g='x/2 - 2', platz=0, x=['4', '-6']),
  t(r'Für welche \(x\) ist \(f(x) \gt g(x)\)?', r'\(-6 \lt x \lt 4\)', r'Dort liegt die Parabel über der Geraden, also zwischen den Schnittpunkten. Probe bei \(x = 0\): \(f(0) = 4\) und \(g(0) = -2\)', "bereich('4 - x**2/4 > x/2 - 2')", f='4 - x**2/4', g='x/2 - 2', x=['0'], platz=30),
 ]),

 dict(id='k31', kompetenz='3.1-7', stufe='kern', titel='Hier stimmt etwas nicht', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Jemand hat die Schnittpunkte zweier Graphen gesucht. Finde den Fehler und gib das richtige Ergebnis an.', teile=[
  t(r'\(y = x^2 - x\) und \(y = 3x\): «Aus \(x^2 - x = 3x\) wird nach Division durch \(x\) die Gleichung \(x - 1 = 3\). Also gibt es nur den Schnittpunkt \((4 \mid 12)\).»', r'Es fehlt \(S_1(0 \mid 0)\). Der andere Schnittpunkt \(S_2(4 \mid 12)\) stimmt.',
    r'Durch \(x\) darf man nur dividieren, wenn \(x \neq 0\) ist. So geht die Lösung \(0\) verloren. Besser alles auf eine Seite nehmen:\[ x^2 - 4x = 0 \]\[ x(x - 4) = 0 \]Also ist \(x = 0\) oder \(x = 4\).', '(punkt(0, 3*0), punkt(1 + 3, 3*4))', werte=dict(x=['0', '4'], y=['0', '12'])),
 ]),

 # ══ Vertiefung (6 Aufgaben, 15 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='3.1-1', stufe='vertiefung', titel='Zwei Bedingungen', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag='Bestimme die verlangte Menge in den reellen Zahlen.', teile=[
  t(r'Die grösstmögliche Definitionsmenge \(D\) von \(f(x) = \frac{\sqrt{x + 4}}{x - 2}\)', r'\(D = \left[-4; 2\right[ \cup \left]2; +\infty\right[\)', r'Unter der Wurzel: \(x + 4 \geq 0\), also \(x \geq -4\).<br>Im Nenner: \(x - 2 \neq 0\), also \(x \neq 2\).<br>Beides muss gelten: alle Zahlen ab \(-4\), nur die \(2\) fehlt.', "bereich('x + 4 >= 0 and x - 2 != 0')", x=['5'], f='sqrt(x + 4)/(x - 2)'),
  t(r'Die grösstmögliche Definitionsmenge \(D\) und die Wertemenge \(W\) von \(g(x) = \sqrt{9 - x^2}\)', r'\(D = \left[-3; 3\right]\), \(W = \left[0; 3\right]\)', r'\(9 - x^2 \geq 0\) gilt, wenn \(x^2 \leq 9\) ist, also für \(-3 \leq x \leq 3\).<br>Der Radikand \(9 - x^2\) liegt dann zwischen \(0\) (bei \(x = \pm 3\)) und \(9\) (bei \(x = 0\)). Die Wurzel daraus liegt zwischen \(0\) und \(3\).',
    "(bereich('9 - x**2 >= 0'), bereich('W_C[0] <= x <= W_C[1]'))", x=['3', '-3', '0', '1'], g='sqrt(9 - x**2)', bedingung='x < 3'),
 ]),

 dict(id='v2', kompetenz='3.1-2', stufe='vertiefung', titel='Ein Punkt wandert', rechner=False, lernen='p4', lang=True, terme=False, karo=60, bild=RECHTECK, bereich=(0.1, 16),
  auftrag=r'Der Punkt \(P\) wandert auf dem Rand des Rechtecks von \(A\) über \(B\) und \(C\) nach \(D\). \(x\) ist die Länge des Weges von \(A\) bis \(P\) in cm, \(F(x)\) der Flächeninhalt des Dreiecks \(APD\) in \(\text{cm}^2\). Das Bild zeigt \(P\) auf der ersten Seite.', teile=[
  t(r'Gib \(F(x)\) an, solange \(P\) zwischen \(A\) und \(B\) ist.', r'\(F(x) = 2x\)', r'Die Grundseite \(AD\) ist immer \(4\text{ cm}\) lang. Die Höhe ist der Abstand von \(P\) zu \(AD\), hier also \(x\).\[ F(x) = \frac{4 \cdot x}{2} = 2x \]', 'dreieck(x)', werte=dict(F='lambda z: 2*z'), bedingung='x < 6', platz=30),
  t(r'Gib \(F(x)\) an, solange \(P\) zwischen \(B\) und \(C\) ist.', r'\(F(x) = 12\)', r'Auf der Seite \(BC\) hat \(P\) überall den Abstand \(6\) von \(AD\).\[ F(x) = \frac{4 \cdot 6}{2} = 12 \]Die Fläche ändert sich nicht.', 'dreieck(x)', werte=dict(F='lambda z: 12'), bedingung='6 < x < 10', platz=30),
  t(r'Gib \(F(x)\) an, solange \(P\) zwischen \(C\) und \(D\) ist.', r'\(F(x) = 32 - 2x\)', r'Der ganze Weg von \(A\) bis \(D\) ist \(6 + 4 + 6 = 16\) lang. Bis \(D\) fehlt noch \(16 - x\), das ist der Abstand zu \(AD\).\[ F(x) = \frac{4 \cdot (16 - x)}{2} = 32 - 2x \]', 'dreieck(x)', werte=dict(F='lambda z: 32 - 2*z'), bedingung='10 < x < 16', platz=40),
  t(r'Zeichne den Graphen von \(F\). Für welche \(x\) ist die Fläche \(8\text{ cm}^2\)?', r'\(\mathbb{L} = \{4; 12\}\)' + SKIZZE_FLAECHE, r'Steigendes Stück: \(2x = 8\) gibt \(x = 4\).<br>Fallendes Stück: \(32 - 2x = 8\) gibt \(x = 12\).', 'menge(*[k/4 for k in range(0, 65) if abs(dreieck(k/4) - 8) < 1e-9])', platz=0),
 ]),

 dict(id='v3', kompetenz='3.1-5', stufe='vertiefung', titel='Terme einsetzen', rechner=False, lernen='p2', lang=True,
  auftrag=r'Gegeben ist \(g(x) = 3x^2 - x\). Schreib als Term ohne Klammern und fasse zusammen.', teile=[
  t(r'\(g(-2a)\)', r'\(12a^2 + 2a\)', r'Überall, wo \(x\) steht, kommt \((-2a)\) hin:\[ 3 \cdot (-2a)^2 - (-2a) = 3 \cdot 4a^2 + 2a = 12a^2 + 2a \]', '3*(-2*a)**2 - (-2*a)', g='3*x**2 - x'),
  t(r'\(g(a + 1)\)', r'\(3a^2 + 5a + 2\)', r'\[ 3(a + 1)^2 - (a + 1) \]\[ = 3(a^2 + 2a + 1) - a - 1 \]\[ = 3a^2 + 6a + 3 - a - 1 \]\[ = 3a^2 + 5a + 2 \]Häufiger Fehler: \(3a^2 - a + 1\). Dort wurde nur am Schluss \(1\) addiert.', '3*(a + 1)**2 - (a + 1)', g='3*x**2 - x'),
 ]),

 dict(id='v4', kompetenz='3.1-6', stufe='vertiefung', titel='Wie viele Lösungen?', unbekannte='c', rechner=False, lernen='p9', bild=BILD_FAELLT, terme=False,
  auftrag=r'Das Bild zeigt den Graphen von \(f\). Die markierten Punkte liegen genau auf Gitterpunkten. Links vom Bild geht der Graph weiter nach oben, rechts weiter nach unten. Für welche Zahlen \(c\) hat die Gleichung \(f(x) = c\) die genannte Anzahl Lösungen?', teile=[
  t('genau zwei Lösungen', r'\(\mathbb{L} = \{-1; 3\}\)', r'Man verschiebt in Gedanken die Horizontale \(y = c\). Zwei gemeinsame Punkte gibt es nur, wenn sie den Graphen berührt: im Tiefpunkt \((-2 \mid -1)\) oder im Hochpunkt \((2 \mid 3)\).', 'menge(*[k/4 for k in range(-20, 30) if abs(4*12**3 - 27*(8*(1 - k/4))**2) < 1e-6])', werte=dict(P=['punkt(-2, -1)', 'punkt(2, 3)'], y=['-1', '3'])),
  t('genau eine Lösung', r'\(c \lt -1 \text{ oder } c \gt 3\)', r'Unter dem Tiefpunkt und über dem Hochpunkt trifft die Horizontale den Graphen nur noch einmal.', "bereich('4*12**3 < 27*(8*(1 - c))**2', 'c')"),
  t('drei Lösungen, von denen genau eine positiv ist', r'\(-1 \lt c \leq 1\)', r'Drei Lösungen gibt es für \(-1 \lt c \lt 3\). Die Höhe an der \(y\)-Achse entscheidet: \(f(0) = 1\).<br>Liegt \(c\) über \(1\), so sind zwei Lösungen positiv.<br>Liegt \(c\) unter \(1\), so ist nur eine positiv.<br>Für \(c = 1\) ist eine Lösung negativ, eine null und eine positiv. Darum gehört \(1\) dazu.',
    "bereich('4*12**3 > 27*(8*(1 - c))**2 and 8*(1 - c) >= 0', 'c')", werte=dict(f='lambda x: FAELLT(x)')),
 ]),

 dict(id='v5', kompetenz='3.1-7', stufe='vertiefung', titel='Rückwärts gedacht', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Bekannt sind die Stellen, an denen sich die beiden Graphen schneiden. Bestimme die fehlenden Zahlen.', teile=[
  t(r'\(y = x^2 + bx\) und \(y = 3x + c\) schneiden sich bei \(x = -2\) und bei \(x = 6\).', r'\(b = -1\), \(c = 12\)', r'An beiden Stellen sind die Werte gleich:\[ 4 - 2b = -6 + c \]\[ 36 + 6b = 18 + c \]Die erste von der zweiten Gleichung subtrahieren:\[ 32 + 8b = 24 \]\[ b = -1 \]Einsetzen in die erste: \(4 + 2 = -6 + c\), also \(c = 12\).', '(3 - (-2 + 6), -(-2)*6)', werte=dict(b='-1', c='12', x=['-2', '6'], y=['6', '30'])),
  t(r'\(y = \frac{a}{x}\) und \(y = x + b\) schneiden sich bei \(x = 3\) und bei \(x = -8\).', r'\(a = 24\), \(b = 5\)', r'\[ \frac{a}{3} = 3 + b \]\[ \frac{a}{-8} = -8 + b \]Die Brüche beseitigen:\[ a = 9 + 3b \]\[ a = 64 - 8b \]Gleichsetzen:\[ 9 + 3b = 64 - 8b \]\[ 11b = 55 \]\[ b = 5 \]Damit ist \(a = 9 + 15 = 24\).', '(-3*(-8), -(3 + (-8)))', werte=dict(a='24', b='5', x=['3', '-8'], y=['8', '-3'])),
 ]),

 dict(id='v6', kompetenz='3.1-6', stufe='vertiefung', titel='Wo die Umformung versagt', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag='Diese Gleichung löst du mit der Tabellenfunktion des Rechners. Bestimme die Lösung auf zwei Dezimalen.', teile=[
  t(r'\(0.2x^3 = 9 - x\)<br>Es gibt genau eine Lösung.', r'\(x \approx 3.09\)', r'Beide Seiten als Funktionen in die <a href="../grundlagen/g3-1-grundlagen.html#clip-g3-1-ti30x-wertetabelle">Tabellenfunktion</a> eintippen (Taste <b>table</b>): \(f(x) = 0.2x^3\) und \(g(x) = 9 - x\). Gesucht ist die Stelle, an der sich ändert, welche Spalte grösser ist.<br>Schrittweite \(1\):\[ f(3) = 5.4 \lt g(3) = 6 \]\[ f(4) = 12.8 \gt g(4) = 5 \]' +
    r'Schrittweite \(0.1\) ab \(3\):\[ f(3.1) \approx 5.958 \gt g(3.1) = 5.9 \]Schrittweite \(0.01\) ab \(3\):\[ f(3.09) \approx 5.901 \lt g(3.09) = 5.91 \]Die Lösung liegt zwischen \(3.09\) und \(3.10\). Schrittweite \(0.001\) ab \(3.09\):\[ f(3.091) \approx 5.906 \lt g(3.091) = 5.909 \]\[ f(3.092) \approx 5.912 \gt g(3.092) = 5.908 \]Gerundet ist das \(3.09\).',
    'round(stelle(lambda x: 0.2*x**3 - 9 + x, 0, 9), 2)', f='0.2*x**3', g='9 - x', werte=dict(x='stelle(lambda z: 0.2*z**3 - 9 + z, 0, 9)')),
  t(r'\(\sqrt{x + 5} = \frac{8}{x}\)<br>Es gibt genau eine Lösung, sie ist positiv.', r'\(x \approx 2.85\)', r'Tabelle mit \(f(x) = \sqrt{x + 5}\) und \(g(x) = \frac{8}{x}\). Schrittweite \(1\):\[ f(2) \approx 2.646 \lt g(2) = 4 \]\[ f(3) \approx 2.828 \gt g(3) \approx 2.667 \]Schrittweite \(0.1\) ab \(2\): Der Wechsel liegt zwischen \(2.8\) und \(2.9\). Schrittweite \(0.01\) ab \(2.8\): Er liegt zwischen \(2.85\) und \(2.86\).<br>' +
    r'Schrittweite \(0.001\) ab \(2.85\):\[ f(2.854) \approx 2.8025 \lt g(2.854) \approx 2.8031 \]\[ f(2.855) \approx 2.8027 \gt g(2.855) \approx 2.8021 \]Zwischen \(2.854\) und \(2.855\) wird auf \(2.85\) gerundet.', 'round(stelle(lambda x: sqrt(x + 5) - 8/x, 1, 9), 2)', f='sqrt(x + 5)', g='8/x', werte=dict(x='stelle(lambda z: sqrt(z + 5) - 8/z, 1, 9)')),
 ]),

 # ══ Zusatz (2 Aufgaben, 4 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='3.1-1', stufe='zusatz', titel='Funktionen zählen', rechner=False, lernen='p1', lang=True, terme=False,
  auftrag=r'Es geht um Funktionen mit der Definitionsmenge \(D = \{1; 2; 3\}\), deren Werte nur \(0\) oder \(1\) sein können. Zwei Funktionen sind verschieden, wenn sie sich an mindestens einer Stelle unterscheiden.', teile=[
  t('Wie viele solche Funktionen gibt es?', r'\(8\)', r'An jeder der drei Stellen wählt man \(0\) oder \(1\), unabhängig von den anderen Stellen:\[ 2 \cdot 2 \cdot 2 = 8 \]', 'len({(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)})'),
  t(r'Bei wie vielen davon ist die Wertemenge genau \(\{0; 1\}\)?', r'\(6\)', r'Beide Werte müssen vorkommen. Von den \(8\) Funktionen fallen zwei weg: die mit lauter Nullen und die mit lauter Einsen.\[ 8 - 2 = 6 \]', 'len([1 for a in (0, 1) for b in (0, 1) for c in (0, 1) if {a, b, c} == {0, 1}])'),
 ]),

 dict(id='z2', kompetenz='3.1-5', stufe='zusatz', titel='Nur eine Regel', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag=r'Von einer Funktion \(f\) mit \(D = \mathbb{R}\) weiss man nur: \(f(0) = 2\), und für jede reelle Zahl \(x\) gilt \(f(x + 1) = f(x) + 3\).', teile=[
  t(r'Bestimme \(f(5)\) und \(f(-4)\).', r'\(f(5) = 17\) und \(f(-4) = -10\)', r'Ein Schritt um \(1\) nach rechts erhöht den Wert um \(3\). Fünf Schritte ab \(0\):\[ f(5) = 2 + 5 \cdot 3 = 17 \]Vier Schritte nach links senken den Wert viermal um \(3\):\[ f(-4) = 2 - 4 \cdot 3 = -10 \]', '(treppe(5), treppe(-4))', werte=dict(f='treppe')),
  t(r'Muss \(f(x) = 3x + 2\) sein?', 'Nein.', r'An den ganzen Zahlen stimmen die Werte mit \(3x + 2\) überein. Dazwischen sagt die Regel nur etwas über Stellen, die um \(1\) auseinanderliegen.<br>Gegenbeispiel: Zwischen zwei ganzen Zahlen behält die Funktion den Wert der linken bei. Dann ist \(f(0.5) = 2\) und \(f(1.5) = 5\). Die Regel gilt, aber \(3 \cdot 0.5 + 2 = 3.5\) ist nicht \(2\).',
    "'Nein.' if all(abs(treppe(k/4 + 1) - treppe(k/4) - 3) < 1e-9 for k in range(-20, 20)) and treppe(0) == 2 and treppe(0.5) != 3*0.5 + 2 else 'Ja.'", werte=dict(f='treppe', x='1')),
 ]),

 # ══ Anwendungen (5 Aufgaben, 14 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='3.1-3, 3.1-4', stufe='anwendung', niveau='einfach', titel='Schuhe nach Mass', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag=r'Für die europäische Schuhgrösse \(G\) gilt ungefähr \(G(L) = 1.5 \cdot (L + 1.5)\). Dabei ist \(L\) die Fusslänge in cm.', teile=[
  t(r'Dein Fuss ist \(26\text{ cm}\) lang. Welche Grösse gibt die Formel, gerundet auf eine ganze Zahl?', r'Grösse \(41\)', r'\[ G(26) = 1.5 \cdot 27.5 = 41.25 \]Gerundet ist das \(41\).', 'round(1.5*(26 + 1.5))', werte=dict(G='lambda z: 1.5*(z + 1.5)')),
  t(r'Schreib \(L\) als Funktion von \(G\). Welche Fusslänge gehört genau zu Grösse \(39\)?', r'\(L(G) = \frac{2}{3}G - 1.5\), Fusslänge \(24.5\text{ cm}\)', r'\[ G = 1.5 \cdot (L + 1.5) \]\[ \frac{2}{3}G = L + 1.5 \]\[ L = \frac{2}{3}G - 1.5 \]Durch \(1.5\) dividieren ist dasselbe wie mit \(\frac{2}{3}\) multiplizieren.\[ L(39) = 26 - 1.5 = 24.5 \]', '(G/1.5 - 1.5, 39/1.5 - 1.5)', werte=dict(L=['G/1.5 - 1.5', 'lambda z: z/1.5 - 1.5'])),
 ]),

 dict(id='a2', kompetenz='3.1-2, 3.1-6', stufe='anwendung', niveau='einfach', titel='Luft im Schulzimmer', rechner=False, lernen='p4', bild=BILD_LUFT, terme=False,
  auftrag=r'In einem Schulzimmer wird während einer Doppellektion der \(\text{CO}_2\)-Gehalt der Luft gemessen, in ppm (Teile pro Million). In der Pause sind die Fenster offen.', teile=[
  t('Wie hoch ist der höchste Gehalt, und wann wird er erreicht?', r'\(1500\) ppm, nach \(40\) und nach \(90\) Minuten', r'Der Graph hat zwei höchste Punkte, bei \((40 \mid 1500)\) und \((90 \mid 1500)\).', '(max(luft(k) for k in range(91)), *[k for k in range(91) if luft(k) == max(luft(j) for j in range(91))])', werte=dict(P=['punkt(40, 1500)', 'punkt(90, 1500)'])),
  t(r'Wie viele Minuten lang liegt der Gehalt insgesamt über \(1000\) ppm?', r'\(45\) Minuten', r'Die Horizontale bei \(1000\) schneidet den Graphen bei \(20\), \(45\) und \(70\) Minuten. Darüber liegt er von \(20\) bis \(45\) und von \(70\) bis \(90\).\[ 25 + 20 = 45 \]', 'sum(1 for k in range(9000) if luft((k + 0.5)/100) > 1000)/100'),
  t('Wie viel mal so schnell sinkt der Gehalt beim Lüften, wie er vorher gestiegen ist?', r'\(4\)-mal so schnell', r'Vorher steigt er in \(40\) Minuten um \(1000\) ppm, das sind \(25\) ppm pro Minute. Beim Lüften sinkt er in \(10\) Minuten um \(1000\) ppm, das sind \(100\) ppm pro Minute.\[ \frac{100}{25} = 4 \]', '((luft(40) - luft(50))/10)/((luft(40) - luft(0))/40)'),
 ]),

 dict(id='a3', kompetenz='3.1-2, 3.1-4', stufe='anwendung', niveau='mittel', titel='Ein Gang kleiner', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Bei einem Velo hängt die Strecke pro Kurbelumdrehung vom Zahnkranz am Hinterrad ab: \(s(z) = \frac{84}{z}\). Dabei ist \(z\) die Anzahl Zähne und \(s(z)\) die Strecke in Metern. Der kleinste Zahnkranz hat \(14\) Zähne, der grösste \(28\).', teile=[
  t('Wie weit kommt man pro Umdrehung höchstens, wie weit mindestens?', r'Höchstens \(6\text{ m}\), mindestens \(3\text{ m}\)', r'Je mehr Zähne, desto kürzer die Strecke.\[ s(14) = \frac{84}{14} = 6 \]\[ s(28) = \frac{84}{28} = 3 \]', '(max(84/k for k in range(14, 29)), min(84/k for k in range(14, 29)))', werte=dict(s='lambda q: 84/q')),
  t(r'Bei welchem Zahnkranz sind es \(5.25\text{ m}\)?', r'\(16\) Zähne', r'\[ \frac{84}{z} = 5.25 \]\[ z = \frac{84}{5.25} = 16 \]', '84/5.25', werte=dict(z='16')),
  t(r'Man wechselt auf einen Zahnkranz mit einem Zahn mehr, einmal von \(14\) auf \(15\), einmal von \(20\) auf \(21\). Wird die Strecke beide Male um gleich viel kürzer?', r'Nein, zuerst um \(0.4\text{ m}\), dann um \(0.2\text{ m}\)', r'\[ s(14) - s(15) = 6 - 5.6 = 0.4 \]\[ s(20) - s(21) = 4.2 - 4 = 0.2 \]Der Graph fällt zuerst steiler, dann flacher. Sinnvoll sind nur ganze Zahlen \(z\), er besteht darum aus einzelnen Punkten.', '(84/14 - 84/15, 84/20 - 84/21)', werte=dict(s='lambda q: 84/q')),
 ]),

 dict(id='a4', kompetenz='3.1-3, 3.1-7', stufe='anwendung', niveau='mittel', titel='Das Tram holt auf', rechner=False, lernen='p10', lang=True, terme=False, karo=75,
  auftrag=r'Eine Läuferin läuft mit konstant \(5\text{ m/s}\) an einem stehenden Tram vorbei. Im selben Moment fährt das Tram in die gleiche Richtung los. Nach \(t\) Sekunden ist die Läuferin \(s_1(t) = 5t\) Meter weit, das Tram \(s_2(t) = \frac{1}{2}t^2\) Meter.', teile=[
  t('Fülle die Wertetabelle aus und zeichne beide Graphen in dasselbe Koordinatensystem.' + wegtabelle(None), wegtabelle(lambda z: f'{z:g}') + SKIZZE_TRAM, r'Zum Beispiel \(s_1(6) = 5 \cdot 6 = 30\) und \(s_2(6) = \frac{1}{2} \cdot 6^2 = 18\). Der Weg der Läuferin gibt eine Strecke, der Weg des Trams eine Kurve, die immer steiler wird.', '[(5*k, k*k/2) for k in range(0, 11, 2)] == TRAMWERTE', werte=dict(s_1='lambda z: 5*z', s_2='lambda z: z*z/2'), platz=0),
  t('Berechne, wann und nach wie vielen Metern das Tram die Läuferin einholt.', r'Nach \(10\text{ s}\), \(50\text{ m}\)', r'\[ \frac{1}{2}t^2 = 5t \]\[ t^2 - 10t = 0 \]\[ t(t - 10) = 0 \]\(t = 0\) ist der Start. Also ist \(t = 10\), und der Weg ist \(s_1(10) = 50\).', '(5/(1/2), 5*5/(1/2))', werte=dict(t=['0', '10'], s_1='lambda z: 5*z', s_2='lambda z: z*z/2'), platz=30),
  t(r'Zu welchen Zeiten hat die Läuferin genau \(8\text{ m}\) Vorsprung?', r'Nach \(2\text{ s}\) und nach \(8\text{ s}\)', r'\[ 5t - \frac{1}{2}t^2 = 8 \]\[ t^2 - 10t + 16 = 0 \]\[ (t - 2)(t - 8) = 0 \]Kontrolle mit der Tabelle: \(10 - 2 = 8\) und \(40 - 32 = 8\)', 'tuple(nullstellen(lambda z: 5*z - z*z/2 - 8, 0, 10.03))', werte=dict(t=['2', '8']), platz=30),
 ]),

 dict(id='a5', kompetenz='3.1-3, 3.1-6', stufe='anwendung', niveau='anspruchsvoll', titel='Wirkstoff im Blut', rechner=True, lernen='p9', lang=True, terme=False,
  auftrag=r'Nach dem Einnehmen einer Tablette beschreibt \(c(t) = \frac{20t}{t^2 + 4}\) die Konzentration des Wirkstoffs im Blut, in mg pro Liter. Dabei ist \(t \geq 0\) die Zeit in Stunden.', teile=[
  t(r'Berechne \(c(0)\), \(c(2)\) und \(c(6)\).', r'\(c(0) = 0\), \(c(2) = 5\), \(c(6) = 3\)', r'\[ c(2) = \frac{40}{4 + 4} = 5 \]\[ c(6) = \frac{120}{36 + 4} = 3 \]Bei \(t = 0\) ist noch nichts im Blut.', '(0, 20*2/(2**2 + 4), 20*6/(6**2 + 4))', werte=dict(c='lambda z: 20*z/(z*z + 4)')),
  t(r'Der Wirkstoff wirkt, solange die Konzentration mindestens \(4\text{ mg}\) pro Liter beträgt. Von wann bis wann ist das der Fall?', r'Von \(1\) h bis \(4\) h nach dem Einnehmen', r'Grenzen bestimmen. Der Nenner ist nie null, man darf mit ihm multiplizieren:\[ \frac{20t}{t^2 + 4} = 4 \]\[ 20t = 4t^2 + 16 \]\[ t^2 - 5t + 4 = 0 \]\[ (t - 1)(t - 4) = 0 \]Dazwischen liegt \(c(2) = 5\), also über \(4\). Bei \(6\) Stunden ist \(c(6) = 3\), also darunter.', '((5 - sqrt(25 - 16))/2, (5 + sqrt(25 - 16))/2)', werte=dict(c='lambda z: 20*z/(z*z + 4)', t=['1', '4'])),
  t('Bei doppelter Dosis verdoppelt sich die Konzentration zu jedem Zeitpunkt. Wie viele Stunden lang wirkt die Tablette dann? Runde auf eine Dezimale. Verdoppelt sich die Dauer?', r'Rund \(9.2\) h. Nein, sie wird etwa dreimal so lang.', r'\[ \frac{40t}{t^2 + 4} = 4 \]\[ t^2 - 10t + 4 = 0 \]\[ t = \frac{10 \pm \sqrt{100 - 16}}{2} \]Die Lösungen sind \(t_1 \approx 0.42\) und \(t_2 \approx 9.58\). Die Dauer ist \(\sqrt{84} \approx 9.17\) Stunden. Vorher waren es \(4 - 1 = 3\) Stunden. Die Wirkung dauert etwa dreimal so lang.<br>[[√(84)|9.16515139]]',
    'round(sqrt(10**2 - 4*4), 1)', werte=dict(t=['5 + sqrt(21)', '5 - sqrt(21)'], t_1='5 - sqrt(21)', t_2='5 + sqrt(21)')),
 ]),
]

# Platz zum Lösen auf dem Aufgabenblatt in Millimetern je Teilaufgabe, wo die Schätzung aus dem Lösungsweg zu gross wäre (viel Erklärung, wenig Rechnung)
PLATZ = dict(k2=14, k6=14, k8=15, k9=20, k12=12, k14=16, k16=22, k18=18, k19=5, k21=30, k24=15, k25=30, k26=10, k29=40,
             k31=25, v3=25, v4=14, v5=45, v6=22, z1=15, z2=25, a1=25, a2=18, a3=22, a5=35)
for a in AUFGABEN:
    for teil in a['teile']:
        if a['id'] in PLATZ:
            teil.setdefault('platz', PLATZ[a['id']])

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
