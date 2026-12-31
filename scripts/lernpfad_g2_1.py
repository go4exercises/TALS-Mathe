r"""Lernpfad 2.1 Grundlagen der Gleichungen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 2.1 wiederholen.
Abgrenzung: Hier geht es um den Ansatz (Gleichung, Ungleichung, System, oft ohne zu lösen), um Äquivalenz, Typ, Definitionsmenge und Probe und
um das Umstellen von Formeln. Lösungsverfahren, Parameter mit Fallunterscheidung und gelöste Textaufgaben gehören zu 2.2 und 2.3,
Gleichungen mit Potenzen, Logarithmen und Beträgen ins Schwerpunktfach, trigonometrische Gleichungen zu 5.5.

HILFEN    los('links', 'rechts') sucht alle Lösungen auf einem Raster und durch Halbieren, ohne umzuformen; ansatz(…) baut damit pruefung und
          werte einer Teilaufgabe, deren Resultat eine Gleichung mit der Unbekannten x ist.
"""
import functools
import math
import re

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, figur, kreis, name, schrift, strecke, tafel, vieleck, zahl

TS, TM = 'grundlagen/g2-1-grundlagen.html', 'grundlagen/g2-modellieren.html'
SEITE = dict(datei='lernpfade/gleichungen-grundlagen.html', nr='2.1', titel='Grundlagen', matrix='g2', nav='g2-1',
             lead='35 Aufgaben mit 111 Teilaufgaben, vom Satz zur Gleichung bis zum Umstellen von Formeln. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Terme vereinfachen, zum Beispiel \(3(x - 2) + x = 4x - 6\), mit Brüchen rechnen und einfache Terme faktorisieren wie '
                       r'\(x^2 - 5x = x(x - 5)\). Für die Figuren: Satz des Pythagoras, ähnliche Dreiecke, Winkelsumme im Viereck.',
             vorlink=[('Themenseite 1.3 Algebraische Terme', 'grundlagen/g1-3-algebraische-terme.html')],
             einstieg=[('der Themenseite 2.1', TS), ('der Themenseite 2.M Textaufgaben modellieren', TM)],
             themen=[('Gleichung, Lösung, Zahlenmengen', TS + '#definition'),
                     ('Vom Text zur Gleichung', TS + '#formulieren'),
                     ('Vom Text zur Ungleichung', TS + '#ungleichungen-formulieren'),
                     ('Zahlenrätsel, Mischen, Verteilen, Zins', TM + '#typen'),
                     ('Technische Sachverhalte', TM + '#technik'),
                     ('Äquivalenz', TS + '#aequivalenz'),
                     ('Formeln umstellen', 'grundlagen/g2-2a-lineare-gleichungen.html#parameter'),
                     ('Gleichungstypen', TS + '#typen'),
                     ('Definitionsmenge, Lösen, Probe', TS + '#loesen-probe')],
             kurz=['Vom Sachverhalt zum Ansatz', 'Äquivalenz und Umformungen', 'Typ, Lösung, Probe'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, welcher Ansatz passt, und prüfe dein Resultat am Text.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[72, 38, 48], vertiefung=[20, 20, 12], zusatz=[0, 8, 0], anwendung=50)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '2.1-1'): 34, ('kern', '2.1-2'): 18, ('kern', '2.1-3'): 31,
          ('vertiefung', '2.1-1'): 5, ('vertiefung', '2.1-2'): 5, ('vertiefung', '2.1-3'): 3,
          ('zusatz', '2.1-2'): 2, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Hilfen für den Selbsttest ─────────────────────────────────────────────────────────────────────
def _wert(term, **namen):
    """Wert eines Terms oder None, wo er nicht definiert ist."""
    try:
        return eval(term, dict(sqrt=math.sqrt, **namen))
    except (ValueError, ZeroDivisionError):
        return None


@functools.lru_cache(None)
def los(links, rechts='0', von=-250, bis=250, **buchstaben):
    """Alle Lösungen von links = rechts im Intervall, aufsteigend; nur Einsetzen und Halbieren. Eine Berührung findet es, wenn sie auf dem
    Raster (Zwölftel) liegt."""
    term = f'({links}) - ({rechts})'
    f = lambda x: _wert(term, x=x, **buchstaben)
    xs = [k / 12 for k in range(12 * von, 12 * bis + 1)]
    ys, aus = [f(x) for x in xs], []
    for i, (x, y) in enumerate(zip(xs, ys)):
        if y is None:
            continue
        if abs(y) < 1e-10:
            aus.append(x)
        elif i + 1 < len(xs) and ys[i + 1] is not None and abs(ys[i + 1]) >= 1e-10 and y * ys[i + 1] < 0:
            a, b, ya = x, xs[i + 1], y
            for _ in range(80):
                m = (a + b) / 2
                ym = f(m)
                if ym is None:
                    break
                a, ya, b = (m, ym, b) if ya * ym > 0 else (a, ya, m)
            if (ym := f((a + b) / 2)) is not None and abs(ym) < 1e-6:        # an einer Polstelle wird der Wert riesig statt null
                aus.append(round((a + b) / 2, 11))
    return tuple(aus)


def typ(term):
    """Typ einer Gleichung aus der Stelle von x (alles auf einer Seite); der Grad kommt aus Differenzen, also nach dem Vereinfachen."""
    if re.search(r'sqrt\([^()]*x', term):
        return 'Wurzelgleichung'
    if re.search(r'/(?:\([^()]*x|x)', term):
        return 'Bruchgleichung'
    y, grad = [_wert(term, x=k) for k in range(12)], 0
    while max(map(abs, y)) > 1e-8:
        y, grad = [b - a for a, b in zip(y, y[1:])], grad + 1
    return {2: 'linear', 3: 'quadratisch'}.get(grad, 'anderer Typ')


KEINE = r'keine, \(\mathbb{L} = \{\,\}\)'


def anzahl(links, rechts):
    """Wie viele Lösungen? Die Wortlaute sind die Einträge der Auswahl."""
    n = len(los(links, rechts))
    return 'unendlich viele' if n > 100 else [KEINE, 'genau eine', 'genau zwei', 'genau drei'][n]


def art(text):
    """Aussage, Aussageform oder nur ein Term."""
    if not re.search('[<>=]', text):
        return 'weder noch'
    return 'Aussageform' if re.search('[xn]', text) else 'wahre Aussage' if eval(text) else 'falsche Aussage'


def passende(loesung):
    """Eintrag aus GLEICHUNGEN, der für die Lösung der Situation stimmt; es muss genau einer sein."""
    treffer = [tex for tex, py in GLEICHUNGEN.items() if abs(_wert(py, x=loesung)) < 1e-9]
    return treffer[0] if len(treffer) == 1 else f'{len(treffer)} Einträge passen'


def schritt(zeilen, bedingung):
    """Nummer des ersten Schritts, nach dem sich die Bedingung für die Lösungsmenge l ändert."""
    wahr = [bool(bedingung(los(*z))) for z in zeilen]
    return next(i for i in range(1, len(wahr)) if wahr[i] != wahr[i - 1])


HILFEN = dict(los=los, typ=typ, anzahl=anzahl, art=art, passende=passende, schritt=schritt, wert_bei=_wert,
              definiert=lambda term, x: _wert(term, x=x) is not None,
              erfuellt=lambda bedingung, *zahlen: tuple(z for z in zahlen if _wert(bedingung, x=z)))


def ansatz(text, resultat, loesung, links, rechts, vor=0, alle=False, auch=(), **mehr):
    """Teilaufgabe mit einer Gleichung in x als Resultat: rechte Seite an der Lösung, und die ganze Gleichung muss für die Lösung stimmen.
    vor = Anzahl Formeln vor der Gleichung (Erklärung von x), auch = weitere Grössen für den Lösungsweg."""
    x = f'los({links!r}, {rechts!r})'
    return t(text, resultat, loesung, '(' + 'None, ' * vor + f'wert_bei({rechts!r}, x={x}[0]), len({x}) == {2 if alle else 1})', 
             werte=dict(auch, x=f'{x}[0]'), terme=False, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def mass(x1, y1, x2, y2, text, dx=0, dy=0):
    """Masslinie mit Querstrichen und Beschriftung neben der Mitte."""
    l = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / l * 4, (x2 - x1) / l * 4
    return (strecke(x1, y1, x2, y2, GRAU, 1.1) + strecke(x1 - nx, y1 - ny, x1 + nx, y1 + ny, GRAU, 1.1) + strecke(x2 - nx, y2 - ny, x2 + nx, y2 + ny, GRAU, 1.1)
            + schrift((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, SCHWARZ, 15))


X_ = '<tspan font-family="\'Source Serif 4\', Georgia, serif" font-style="italic" font-size="115%">x</tspan>'


def figuren():
    """Vier Figuren zum Aufstellen einer Gleichung; gezeichnet mit der Lösung (A: 8, B: 6, C: 6, D: 25)."""
    e = 7                                                        # A: Rechteck (x + 4) mal 6 und rechtwinkliges Dreieck mit den Katheten 2x und 9
    xa, ya, unten = 26, 0, 84
    a = figur('Ein Rechteck mit den Seiten x + 4 und 6 und ein rechtwinkliges Dreieck mit den Katheten 2x und 9.', 270, 112,
              vieleck([(xa, unten), (xa + 12 * e, unten), (xa + 12 * e, unten - 6 * e), (xa, unten - 6 * e)], BLAU, 2, '#eef3fa'),
              schrift(xa + 6 * e, unten + 19, X_ + ' + 4', SCHWARZ, 15), schrift(xa - 12, unten - 3 * e + 5, '6', SCHWARZ, 15),
              vieleck([(150, unten), (150 + 16 * e, unten), (150, unten - 9 * e)], BLAU, 2, '#eef3fa'),
              f'<path d="M160 {unten}v-10h-10" stroke="{GRAU}" stroke-width="1.2" fill="none"/>',
              schrift(150 + 8 * e, unten + 19, '2' + X_, SCHWARZ, 15), schrift(138, unten - 4.5 * e + 5, '9', SCHWARZ, 15))
    e, u, x0 = 10, 104, 22                                       # B: Dreieck mit Seiten 10, 17, 21 und Höhe
    P = lambda x, y: (x0 + e * x, u - e * y)
    b = figur('Ein Dreieck mit den Seiten 10, 17 und 21. Die Höhe auf die Seite 21 ist strichliert, sie trennt links den Abschnitt x ab.', 256, 178,
              vieleck([P(0, 0), P(21, 0), P(6, 8)], BLAU, 2, '#eef3fa'), strecke(*P(6, 0), *P(6, 8), GRAU, 1.4, '5 4'),
              f'<path d="M{P(6, 0)[0] + 9} {u}v-9h-9" stroke="{GRAU}" stroke-width="1.2" fill="none"/>',
              schrift(P(3, 4)[0] - 14, P(3, 4)[1], '10', SCHWARZ, 15), schrift(P(13.5, 4)[0] + 13, P(13.5, 4)[1] - 5, '17', SCHWARZ, 15),
              mass(*P(0, -1.3), *P(6, -1.3), X_, 0, 18), mass(*P(0, -4.6), *P(21, -4.6), '21', 0, 19))
    e, cx, cy = 7.4, 58, 66                                      # C: zwei Geraden durch S, zwei parallele Strecken 4 und 10
    P = lambda x, y: (cx + e * x, cy - e * y)
    p, q, p2, q2 = (-3.6, 4.8), (0.4, 4.8), (9, -12), (-1, -12)
    d = lambda k, w: (k[0] + 0.8 * w, k[1] + 0.6 * w)
    c = figur('Zwei Geraden schneiden sich. Oben und unten verbindet je eine parallele Strecke die beiden Geraden, oben mit der Länge 4, unten mit der '
              'Länge 10. Auf der einen Geraden misst der Abschnitt vom oberen Ende bis zum Schnittpunkt x, die ganze Strecke 21.', 190, 184,
              strecke(*P(*p), *P(*p2), BLAU, 2), strecke(*P(*q), *P(*q2), BLAU, 2), strecke(*P(*p), *P(*q), ORANGE, 2.6), strecke(*P(*p2), *P(*q2), ORANGE, 2.6),
              kreis(*P(0, 0), 3, SCHWARZ, 1, SCHWARZ), schrift(P(-1.6, 0)[0], P(0, 5.6)[1], '4', SCHWARZ, 15), schrift(P(4, 0)[0], P(0, -12)[1] + 18, '10', SCHWARZ, 15),
              schrift(P(-1.8, 2.4)[0] - 11, P(-1.8, 2.4)[1] + 8, X_, SCHWARZ, 15), mass(*P(*d(p, 4.4)), *P(*d(p2, 4.4)), '21', 16, -4))
    rad, e = math.radians, 30                                    # D: Viereck mit den Winkeln 75, 125, 110 und 50 Grad
    A, B = (0, 0), (2.6, 0)
    C = (B[0] + 2.0 * math.cos(rad(55)), 2.0 * math.sin(rad(55)))
    # D liegt auf dem Strahl von A mit 75 Grad und auf dem Strahl von C mit 125 Grad
    r = (C[0] * math.sin(rad(125)) - C[1] * math.cos(rad(125))) / (math.cos(rad(75)) * math.sin(rad(125)) - math.sin(rad(75)) * math.cos(rad(125)))
    D = (r * math.cos(rad(75)), r * math.sin(rad(75)))
    P = lambda k: (16 + 34 * k[0], 14 + 34 * D[1] - 34 * k[1])
    ecken = [P(k) for k in (A, B, C, D)]
    m = [sum(k[i] for k in ecken) / 4 for i in (0, 1)]

    def winkel(i, text, weit):
        x, y = ecken[i]
        n = math.hypot(m[0] - x, m[1] - y)
        return schrift(x + (m[0] - x) / n * weit, y + (m[1] - y) / n * weit + 5, text, SCHWARZ, 15)
    v = figur('Ein Viereck mit den Innenwinkeln 3x, 5x, 4x + 10 und 2x, der Reihe nach angeschrieben.', 172, P(A)[1] + 14,
              vieleck(ecken, BLAU, 2, '#eef3fa'), winkel(0, '3' + X_, 25), winkel(1, '5' + X_, 21), winkel(2, '4' + X_ + ' + 10', 40), winkel(3, '2' + X_, 32))
    return tafel([('Figur A', a), ('Figur B', b), ('Figur C', c), ('Figur D', v)], spalten=2, breit=250)


def gerade(alt, von, bis, grenze, rechts, dabei, einheit=25):
    """Zahlengerade mit einem Strahl ab der Grenze; die Klammer steht wie in der Intervallschreibweise."""
    X = lambda v: 18 + (v - von) * einheit
    teile = [strecke(X(von) - 10, 20, X(bis) + 14, 20, SCHWARZ, 1.3, pfeil=True)]
    for v in range(von, bis + 1):
        teile += [strecke(X(v), 14, X(v), 26, SCHWARZ, 1.2), schrift(X(v) - (3 if v < 0 else 0), 43, zahl(v), SCHWARZ, 13)]
    ende = X(bis) + 4 if rechts else X(von) - 10
    h = 6 if rechts == dabei else -6
    teile += [strecke(X(grenze), 20, ende, 20, BLAU, 4.5), f'<path d="M{X(grenze) + h:.1f} 9H{X(grenze):.1f}V31H{X(grenze) + h:.1f}" stroke="{ORANGE}" stroke-width="2.6" fill="none"/>']
    return figur(alt, X(bis) + 20, 50, *teile)


GLEICHUNGEN = {r'\(5x + 10 = 85\)': '5*x + 10 - 85', r'\(10x + 5 = 85\)': '10*x + 5 - 85', r'\(5(x + 10) = 85\)': '5*(x + 10) - 85',
               r'\(10(x + 5) = 85\)': '10*(x + 5) - 85', r'\(5x - 10 = 85\)': '5*x - 10 - 85', r'\(5(x - 10) = 85\)': '5*(x - 10) - 85'}
KETTE = [('x', '3'), ('x**2', '3*x'), ('x**2 - 9', '3*x - 9'), ('(x-3)*(x+3)', '3*(x-3)'), ('x + 3', '3'), ('x', '0')]
HILFEN.update(KETTE=KETTE)

AUFGABEN = [

 # ══ 2.1-1 Vom Sachverhalt zum Ansatz: Kern (10 Aufgaben, 34 Teile) ════════════════════════════════
 dict(id='k1', kompetenz='2.1-1', stufe='kern', titel='Vom Satz zur Gleichung', rechner=False, lernen='p2', lang=True,
  auftrag=r'Schreib den Satz als Gleichung für die Zahl \(x\). Lösen musst du sie nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  ansatz(r'Das Siebenfache von \(x\) ist um \(4\) grösser als \(31\).', r'\(7x = 31 + 4\)', r'«Um \(4\) grösser als \(31\)» heisst \(31 + 4\). So gross ist das Siebenfache \(7x\).<br>Ebenso richtig ist \(7x - 4 = 31\).<br>Kontrolle mit \(5\): \(7 \cdot 5 = 35\) und \(31 + 4 = 35\)', '7*x', '31+4'),
  ansatz(r'Ein Drittel von \(x\) ist um \(8\) kleiner als \(x\).', r'\(\frac{x}{3} = x - 8\)', r'Kleiner ist das Drittel, also steht das Drittel allein, und von \(x\) wird \(8\) weggenommen.<br>Kontrolle mit einer Zahl: Für \(x = 12\) ist das Drittel \(4\), und \(12 - 8 = 4\).', 'x/3', 'x-8'),
  ansatz(r'Das Quadrat von \(x\) ist um \(15\) grösser als das Doppelte von \(x\).', r'\(x^2 = 2x + 15\)', r'Grösser ist das Quadrat. Zum Doppelten \(2x\) kommt also \(15\) dazu, dann sind beide Seiten gleich.<br>Kontrolle mit \(5\): \(5^2 = 25\) und \(2 \cdot 5 + 15 = 25\)', 'x**2', '2*x+15', alle=True),
 ]),

 dict(id='k2', kompetenz='2.1-1', stufe='kern', titel='Zuordnen: Welche Gleichung passt?', rechner=False, lernen='p2',
  auftrag='Welche Gleichung beschreibt die Situation? Drei Gleichungen bleiben übrig.', auswahl=list(GLEICHUNGEN), teile=[
  t(r'\(x\) Personen mieten zusammen einen Grillplatz. Er kostet CHF \(10\) und dazu CHF \(5\) pro Person, total CHF \(85\).', r'\(5x + 10 = 85\)', r'Die CHF \(5\) zählen für jede der \(x\) Personen, die CHF \(10\) nur einmal.', 'passende((85 - 10)/5)', schein=[15]),
  t(r'\(5\) Personen bezahlen je CHF \(10\) Eintritt und dazu je CHF \(x\) für einen Helm, zusammen CHF \(85\).', r'\(5(x + 10) = 85\)', r'Eine Person bezahlt \(x + 10\). Das wird mit \(5\) multipliziert, darum die Klammer.', 'passende(85/5 - 10)', schein=[7]),
  t(r'\(5\) gleiche Bücher kosten nach Abzug eines Gutscheins von CHF \(10\) noch CHF \(85\). Ein Buch kostet CHF \(x\).', r'\(5x - 10 = 85\)', r'Alle Bücher zusammen kosten \(5x\). Der Gutschein wird einmal abgezogen, nicht bei jedem Buch.', 'passende((85 + 10)/5)', schein=[19]),
 ]),

 dict(id='k3', kompetenz='2.1-1', stufe='kern', titel='Platz auf der Speicherkarte', rechner=False, lernen='p3',
  auftrag=r'Auf einer Speicherkarte mit \(64\) GB sind \(10\) GB belegt. Es kommen \(x\) Videos zu je \(1.5\) GB dazu. Mindestens \(6\) GB sollen frei bleiben. Beschreibt die Ungleichung diese Bedingung? Antworte mit richtig oder falsch und begründe.', teile=[
  t(r'\(64 - 10 - 1.5x \geq 6\)', 'Richtig', r'Links steht der freie Platz: alles minus das Belegte minus die Videos. «Mindestens \(6\)» heisst \(\geq 6\).', "gleichwertig('64 - 10 - 1.5*x >= 6', '10 + 1.5*x <= 64 - 6', 0, 60)"),
  t(r'\(64 - 1.5x \geq 6\)', 'Falsch', r'Die \(10\) GB, die schon belegt sind, fehlen. Diese Ungleichung würde zu viele Videos erlauben.', "gleichwertig('64 - 1.5*x >= 6', '10 + 1.5*x <= 64 - 6', 0, 60)"),
  t(r'\(1.5x \leq 48\)', 'Richtig', r'Für die Videos bleiben \(64 - 10 - 6 = 48\) GB. Mehr dürfen sie nicht brauchen.', "gleichwertig('1.5*x <= 48', '10 + 1.5*x <= 64 - 6', 0, 60)"),
  t(r'\(10 + 1.5x + 6 \lt 64\)', 'Falsch', r'Das Zeichen ist zu streng. Mit \(32\) Videos ist die linke Seite \(10 + 48 + 6 = 64\). Dann bleiben genau \(6\) GB frei, und das ist erlaubt. Es braucht «kleiner oder gleich».', "gleichwertig('10 + 1.5*x + 6 < 64', '10 + 1.5*x <= 64 - 6', 0, 60)"),
 ]),

 dict(id='k4', kompetenz='2.1-1', stufe='kern', titel='Gleichung zur Figur', rechner=False, lernen='p2', bild=figuren(), lang=True,
  auftrag=r'Stelle zu jeder Figur eine Gleichung auf, in der nur \(x\) vorkommt. Lösen musst du sie nicht. Alle Längen sind in Zentimetern, die Winkel in Grad. Verschiedene Formen sind richtig.', teile=[
  ansatz('Figur A: Das Rechteck und das rechtwinklige Dreieck haben den gleichen Flächeninhalt.', r'\(6(x + 4) = \frac{1}{2} \cdot 2x \cdot 9\)', r'Rechteck: Länge mal Breite, \(6(x + 4)\). Dreieck: halbe Grundseite mal Höhe, \(\frac{1}{2} \cdot 2x \cdot 9 = 9x\).<br>Kürzer geschrieben: \(6(x + 4) = 9x\)<br>Kontrolle: Für \(x = 8\) sind beide Seiten \(72\).', '6*(x+4)', '2*x*9/2'),
  ansatz('Figur B: Die strichlierte Höhe teilt das Dreieck in zwei rechtwinklige Dreiecke.', r'\(10^2 - x^2 = 17^2 - (21 - x)^2\)', r'Die Höhe gehört zu beiden rechtwinkligen Dreiecken. Der Satz des Pythagoras gibt ihr Quadrat zweimal.<br>Links sind die Hypotenuse \(10\) und die Kathete \(x\): \(10^2 - x^2\)<br>Rechts sind die Hypotenuse \(17\) und die Kathete \(21 - x\): \(17^2 - (21 - x)^2\)<br>Beide Terme beschreiben dasselbe Quadrat, also sind sie gleich.<br>Kontrolle: Für \(x = 6\) sind beide Seiten \(64\).', '10**2-x**2', '17**2-(21-x)**2'),
  ansatz(r'Figur C: Die Strecken mit den Längen \(4\) und \(10\) sind parallel. Die ganze schräge Strecke misst \(21\).', r'\(\frac{x}{21 - x} = \frac{4}{10}\)', r'Das obere und das untere Dreieck sind ähnlich, denn ihre Winkel sind gleich. Entsprechende Seiten haben das gleiche Verhältnis.<br>Der untere Abschnitt der schrägen Strecke misst \(21 - x\). Er gehört zur Strecke \(10\), der obere Abschnitt \(x\) zur Strecke \(4\).<br>Kontrolle mit \(6\): \(\frac{6}{15} = \frac{4}{10}\)', 'x/(21-x)', '4/10'),
  ansatz('Figur D: Angeschrieben sind die vier Innenwinkel des Vierecks.', r'\(3x + 5x + 4x + 10 + 2x = 360\)', r'Die Winkelsumme in einem Viereck ist \(360\) Grad.<br>Kürzer geschrieben: \(14x + 10 = 360\)<br>Kontrolle mit \(25\): \(14 \cdot 25 + 10 = 360\)', '3*x+5*x+4*x+10+2*x', '360'),
 ]),

 dict(id='k5', kompetenz='2.1-1', stufe='kern', titel='Zuerst benennen, dann ansetzen', rechner=False, lernen='p2', lang=True,
  auftrag=r'Leg fest, wofür \(x\) steht, und schreib die Einheit dazu. Stelle eine Gleichung auf, löse sie aber nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  ansatz(r'Eine Wanderin geht mit \(4\text{ km/h}\) los. Eine halbe Stunde später startet am gleichen Ort ein Läufer mit \(10\text{ km/h}\) auf demselben Weg. Wie lange braucht er, bis er sie einholt?',
    r'\(x\): Laufzeit des Läufers in Stunden; \(4(x + 0.5) = 10x\)', r'Beim Einholen haben beide denselben Weg zurückgelegt. Weg ist Geschwindigkeit mal Zeit.<br>Die Wanderin ist eine halbe Stunde länger unterwegs, also \(x + 0.5\) Stunden: \(4(x + 0.5)\)<br>Der Läufer schafft in \(x\) Stunden \(10x\).<br>Rechnest du mit der Zeit \(t\) der Wanderin, lautet die Gleichung \(4t = 10(t - 0.5)\). Auch das ist richtig.<br>Kontrolle: Für \(x = \frac{1}{3}\), also \(20\) Minuten, sind beide Seiten \(\frac{10}{3}\).', '4*(x+0.5)', '10*x', vor=1, auch=dict(t='5/6')),
  ansatz(r'Eine Drohne fliegt \(14\text{ m/s}\), wenn es windstill ist. Gegen den Wind braucht sie für eine Strecke \(90\) Sekunden, mit dem Wind zurück \(50\) Sekunden. Wie schnell ist der Wind?',
    r'\(x\): Windgeschwindigkeit in m/s; \(90(14 - x) = 50(14 + x)\)', r'Gegen den Wind ist die Drohne um \(x\) langsamer, mit dem Wind um \(x\) schneller.<br>Hin- und Rückweg sind gleich lang: \(90(14 - x)\) und \(50(14 + x)\), beides in Metern.<br>Kontrolle mit \(4\text{ m/s}\): \(90 \cdot 10 = 900\) und \(50 \cdot 18 = 900\)', '90*(14-x)', '50*(14+x)', vor=1),
  ansatz(r'Eine Ferienwohnung kostet für die ersten \(3\) Nächte je CHF \(140\), für jede weitere Nacht CHF \(110\). Die Rechnung beträgt CHF \(1080\). Wie viele Nächte waren es?',
    r'\(x\): Anzahl Nächte insgesamt; \(3 \cdot 140 + 110(x - 3) = 1080\)', r'Die ersten drei Nächte kosten zusammen \(3 \cdot 140\). Zum tieferen Preis bleiben \(x - 3\) Nächte, nicht \(x\).<br>Zählst du mit \(n\) nur die weiteren Nächte, lautet die Gleichung \(420 + 110n = 1080\). Am Schluss kommen dann \(3\) Nächte dazu.<br>Kontrolle mit \(9\) Nächten: \(420 + 110 \cdot 6 = 1080\)', '3*140+110*(x-3)', '1080', vor=1, auch=dict(n='6')),
 ]),

 dict(id='k6', kompetenz='2.1-1', stufe='kern', titel='Grenzen und Bedingungen', rechner=False, lernen='p3', lang=True,
  auftrag=r'Schreib die Bedingung als Ungleichung für \(x\). Lösen musst du sie nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  t(r'Drei Noten sind bekannt: \(4.2\), \(4.0\) und \(4.7\). Mit der vierten Note \(x\) soll der Durchschnitt mindestens \(4.5\) sein.', r'\(\frac{12.9 + x}{4} \geq 4.5\)', r'Die Summe der drei Noten ist \(4.2 + 4.0 + 4.7 = 12.9\). Der Durchschnitt ist die Summe aller vier Noten, geteilt durch \(4\).<br>«Mindestens» schliesst \(4.5\) ein, darum «grösser oder gleich». Gleichwertig ist \(12.9 + x \geq 18\).<br>Kontrolle an der Grenze: \(\frac{12.9 + 5.1}{4} = 4.5\)', "bereich('(4.2 + 4.0 + 4.7 + x)/4 >= 4.5')"),
  t(r'In einem Kühlraum sind es \(4\,^\circ\text{C}\). Die Temperatur sinkt pro Stunde um \(1.5\) Grad. Nach \(x\) Stunden soll sie unter \(-5\,^\circ\text{C}\) liegen.', r'\(4 - 1.5x \lt -5\)', r'In \(x\) Stunden sinkt die Temperatur um \(1.5x\) Grad. «Unter» schliesst die Grenze aus, darum das Zeichen ohne Gleichheitsstrich.<br>Kontrolle: Nach \(6\) Stunden sind es \(4 - 1.5 \cdot 6 = -5\) Grad, das genügt noch nicht.', "bereich('4 - 1.5*x < -5')", terme=False),
  t(r'Abo A kostet CHF \(39\) im Monat. Abo B kostet CHF \(15\) und dazu CHF \(1.60\) pro Stunde. Bei \(x\) Stunden im Monat ist Abo A günstiger.', r'\(39 \lt 15 + 1.6x\)', r'Günstiger heisst: Der Preis von A ist kleiner als der Preis von B. Bei gleichem Preis wäre A nicht günstiger, darum das Zeichen ohne Gleichheitsstrich.<br>Kontrolle: Bei \(15\) Stunden kosten beide gleich viel, \(15 + 1.6 \cdot 15 = 39\).', "bereich('39 < 15 + 1.6*x')", werte=dict(x='20'), terme=False),
 ]),

 dict(id='k7', kompetenz='2.1-1', stufe='kern', titel='Zahlen und Ziffern', rechner=False, lernen='p4', lang=True,
  auftrag='Stelle eine Gleichung auf, bei b) zwei. Lösen musst du nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  ansatz(r'Die Summe von vier aufeinanderfolgenden geraden Zahlen ist \(68\). Die kleinste heisst \(x\).', r'\(x + (x + 2) + (x + 4) + (x + 6) = 68\)', r'Von einer geraden Zahl zur nächsten sind es \(2\), nicht \(1\).<br>Kürzer geschrieben: \(4x + 12 = 68\)<br>Kontrolle: \(14 + 16 + 18 + 20 = 68\)', '4*x+12', '68'),
  t(r'Eine zweistellige Zahl hat die Zehnerziffer \(z\) und die Einerziffer \(e\). Die Zehnerziffer ist dreimal so gross wie die Einerziffer. Vergrössert man die Zahl um \(4\), so erhält man das Elffache der Zehnerziffer.', r'\(z = 3e\) und \(10z + e + 4 = 11z\)',
    r'Grösser ist die Zehnerziffer, also wird die Einerziffer mit \(3\) multipliziert: \(z = 3e\)<br>Die Zahl selbst ist \(10z + e\), denn die Zehnerziffer zählt zehnfach. Sie wird um \(4\) vergrössert.<br>Zur Kontrolle: Die Zahl \(62\) erfüllt beides, \(6 = 3 \cdot 2\) und \(62 + 4 = 11 \cdot 6\).', '(3*2, 11*6, [(z, e) for z in range(1, 10) for e in range(10) if z == 3*e and 10*z + e + 4 == 11*z] == [(6, 2)])', werte=dict(z='6', e='2')),
  ansatz(r'Der Nenner eines Bruchs ist doppelt so gross wie der Zähler \(x\). Verkleinert man den Zähler um \(1\) und vergrössert den Nenner um \(3\), so hat der Bruch den Wert \(\frac{1}{3}\).', r'\(\frac{x - 1}{2x + 3} = \frac{1}{3}\)', r'Der Bruch heisst zuerst \(\frac{x}{2x}\). Danach ist der Zähler \(x - 1\) und der Nenner \(2x + 3\).<br>Kontrolle: Aus \(\frac{6}{12}\) wird \(\frac{5}{15} = \frac{1}{3}\).', '(x-1)/(2*x+3)', '1/3'),
  ansatz(r'Teilt man \(95\) durch die natürliche Zahl \(x\), so erhält man \(7\) Rest \(4\).', r'\(7x + 4 = 95\)', r'\(x\) hat siebenmal Platz in \(95\), dazu bleiben \(4\) übrig. Wer nur \(\frac{95}{x}\) gleich \(7\) setzt, vergisst den Rest.<br>Kontrolle: \(7 \cdot 13 + 4 = 95\)', '7*x+4', '95'),
 ]),

 dict(id='k8', kompetenz='2.1-1', stufe='kern', titel='Zwei Unbekannte', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Stelle ein Gleichungssystem für \(x\) und \(y\) auf. Lösen musst du es nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  t(r'Für einen Ausflug stehen \(9\) Busse bereit: \(x\) kleine mit je \(16\) Plätzen und \(y\) grosse mit je \(48\) Plätzen. Zusammen haben sie \(272\) Plätze.', r'\(x + y = 9\) und \(16x + 48y = 272\)', r'Die erste Gleichung zählt die Busse, die zweite die Plätze.<br>Zur Kontrolle: \(5\) kleine und \(4\) grosse Busse, \(16 \cdot 5 + 48 \cdot 4 = 272\)', '(9, 272, 16*5 + 48*4 == 272)', werte=dict(x='5', y='4')),
  t(r'Zwei Bagger heben eine Grube aus. Bagger A schafft \(x\text{ m}^3\) pro Stunde, Bagger B \(y\text{ m}^3\). A schafft pro Stunde \(10\text{ m}^3\) mehr als B. Arbeitet A \(2\) Stunden und B \(3\) Stunden, sind es zusammen \(130\text{ m}^3\).', r'\(x = y + 10\) und \(2x + 3y = 130\)', r'Grösser ist \(x\), also kommen die \(10\) zu \(y\) dazu. Die zweite Gleichung zählt den ganzen Aushub: Leistung mal Zeit, für jeden Bagger einzeln.<br>Zur Kontrolle: \(32\) und \(22\), \(2 \cdot 32 + 3 \cdot 22 = 130\)', '(22 + 10, 130, 32 == 22 + 10 and 2*32 + 3*22 == 130)', werte=dict(x='32', y='22')),
  t(r'Im Labor werden \(x\) Liter Säure mit \(10\,\%\) und \(y\) Liter mit \(35\,\%\) gemischt. Es entstehen \(5\) Liter mit \(20\,\%\).', r'\(x + y = 5\) und \(0.1x + 0.35y = 1\)', r'Die erste Gleichung zählt die ganze Flüssigkeit, die zweite nur die reine Säure. In der Mischung sind das \(0.2 \cdot 5 = 1\) Liter.<br>Zur Kontrolle: \(3\) Liter und \(2\) Liter, \(0.1 \cdot 3 + 0.35 \cdot 2 = 1\)', '(5, 0.2*5, gleich(0.1*3 + 0.35*2, 1))', werte=dict(x='3', y='2')),
  t(r'Auf Konto A liegen CHF \(x\) zu \(0.8\,\%\) Jahreszins, auf Konto B CHF \(y\) zu \(1.2\,\%\). Auf A liegen CHF \(3000\) mehr als auf B. Trotzdem bringen beide nach einem Jahr gleich viel Zins.', r'\(x = y + 3000\) und \(0.008x = 0.012y\)',
    r'Die erste Gleichung vergleicht das Kapital, die zweite den Zins. \(0.8\,\%\) sind \(0.008\), nicht \(0.08\).<br>Zur Kontrolle: CHF \(9000\) und CHF \(6000\), \(0.008 \cdot 9000 = 72\) und \(0.012 \cdot 6000 = 72\)', '(6000 + 3000, 0.012*6000, gleich(0.008*9000, 0.012*6000))', werte=dict(x='9000', y='6000')),
 ]),

 dict(id='k9', kompetenz='2.1-1', stufe='kern', titel='Aus der Technik', rechner=False, lernen='p5', lang=True, terme=False,
  auftrag='Stelle eine Gleichung, eine Ungleichung oder ein Gleichungssystem auf. Entscheide selbst, was passt. Lösen musst du nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  ansatz(r'Auf einer Wippe sitzt links ein Kind mit \(32\) kg, \(1.5\) m vom Drehpunkt entfernt. Rechts sitzt ein Kind mit \(20\) kg im Abstand \(x\) (in m), dazu liegt \(2\) m vom Drehpunkt entfernt ein Rucksack mit \(8\) kg. Im Gleichgewicht ist links und rechts die Summe aus Masse mal Abstand gleich gross.',
    r'\(32 \cdot 1.5 = 20x + 8 \cdot 2\)', r'Links steht ein Produkt, rechts sind es zwei: eines für das Kind, eines für den Rucksack.<br>Kürzer geschrieben: \(48 = 20x + 16\)<br>Kontrolle mit \(1.6\) m: \(20 \cdot 1.6 + 16 = 48\)', '32*1.5', '20*x+8*2'),
  t(r'An einer Leitung mit \(230\) V hängen Geräte mit zusammen \(1400\) W und \(x\) Lampen zu je \(60\) W. Der Strom darf höchstens \(13\) A betragen. Die Leistung (in W) ist Spannung (in V) mal Strom (in A).', r'\(1400 + 60x \leq 230 \cdot 13\)', r'Links steht die Leistung aller Geräte, rechts die grösste erlaubte Leistung, \(230 \cdot 13 = 2990\) Watt. «Höchstens» schliesst die Grenze ein.<br>Kontrolle: Mit \(26\) Lampen sind es \(1400 + 60 \cdot 26 = 2960\) Watt, mit einer mehr schon \(3020\).', "bereich('1400 + 60*x <= 230*13')"),
  t(r'Ein Elektroauto braucht in der Stadt \(14\) kWh auf \(100\) km, auf der Autobahn \(21\) kWh. Auf einer Fahrt von \(180\) km, davon \(x\) km Stadt und \(y\) km Autobahn, verbraucht es \(32.2\) kWh.', r'\(x + y = 180\) und \(0.14x + 0.21y = 32.2\)',
    r'Die erste Gleichung zählt Kilometer, die zweite die Energie. Pro Kilometer sind es \(14 : 100 = 0.14\) und \(21 : 100 = 0.21\) Kilowattstunden.<br>Zur Kontrolle: \(80\) km und \(100\) km, \(0.14 \cdot 80 + 0.21 \cdot 100 = 32.2\)', '(180, 32.2, gleich(0.14*80 + 0.21*100, 32.2))', werte=dict(x='80', y='100')),
 ]),

 dict(id='k10', kompetenz='2.1-1', stufe='kern', titel='Falsch übersetzt', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag='Der Ansatz passt nicht zum Text. Erkläre den Fehler und berichtige die Gleichung.', teile=[
  t(r'In einem Lager gibt es \(6\)-mal so viele Kinder (\(y\)) wie Leitende (\(x\)). Ansatz: \(x = 6y\)', r'Der Faktor steht auf der falschen Seite: \(y = 6x\)', r'Eine Kontrolle mit Zahlen hilft: Bei \(2\) Leitenden sind es \(12\) Kinder. Im Ansatz stünde links \(2\), rechts aber \(6 \cdot 12 = 72\). Der Faktor gehört zur kleineren Anzahl.', '(6*x,)', werte=dict(x=['2', '72'], y='12')),
  t(r'Eine Bohrmaschine kostet nach \(15\,\%\) Rabatt noch CHF \(136\). \(x\) ist der Preis ohne Rabatt in CHF. Ansatz: \(x = 136 + 0.15 \cdot 136\)', r'Der Rabatt bezieht sich auf den alten Preis: \(x - 0.15x = 136\)', r'Abgezogen werden \(15\,\%\) von \(x\), nicht \(15\,\%\) von \(136\). Der alte Preis ist höher, also ist auch der Rabatt höher.<br>Kontrolle: Von CHF \(160\) sind \(15\,\%\) CHF \(24\), und \(160 - 24 = 136\). Der falsche Ansatz gäbe CHF \(156.40\).', "(136, los('x - 0.15*x', '136') == (160,))", werte=dict(x=['160', '156.4'])),
  t(r'Ein Bus fährt \(45\) Minuten mit \(x\) km/h und danach \(2\) Stunden mit \(80\) km/h, zusammen \(205\) km. Ansatz: \(45x + 2 \cdot 80 = 205\)', r'Die Minuten müssen in Stunden stehen: \(0.75x + 2 \cdot 80 = 205\)', r'Die Geschwindigkeit ist in km pro Stunde angegeben. \(45\) Minuten sind \(45 : 60 = 0.75\) Stunden.', "(205, los('45/60*x + 2*80', '205') == (60,))", werte=dict(x=['60', '1'])),
 ]),

 # ══ 2.1-1 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='2.1-1', stufe='vertiefung', titel='Drei Unbekannte', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Stelle ein Gleichungssystem für \(x\), \(y\) und \(z\) auf. Lösen musst du es nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  t(r'Drei Kreise berühren sich paarweise von aussen. Die Abstände ihrer Mittelpunkte sind \(9\), \(11\) und \(14\) cm. \(x\), \(y\) und \(z\) sind die Radien in cm: \(x\) und \(y\) gehören zum Abstand \(9\), \(y\) und \(z\) zum Abstand \(11\).', r'\(x + y = 9\), \(y + z = 11\) und \(x + z = 14\)',
    r'Berühren sich zwei Kreise von aussen, so liegt der Berührungspunkt auf der Strecke zwischen den Mittelpunkten. Der Abstand ist darum die Summe der beiden Radien.<br>Zur Kontrolle: \(6\), \(3\) und \(8\) cm, \(6 + 3 = 9\), \(3 + 8 = 11\), \(6 + 8 = 14\)', '(9, 11, 14, 6 + 3 == 9 and 3 + 8 == 11 and 6 + 8 == 14)', werte=dict(x='6', y='3', z='8')),
  t(r'Ein Umbau kostet CHF \(8800\). Darin stecken Material (\(x\)), Löhne (\(y\)) und eine Reserve (\(z\)), alles in CHF. Die Löhne sind dreimal so hoch wie das Material. Die Reserve beträgt \(10\,\%\) von Material und Löhnen zusammen.', r'\(x + y + z = 8800\), \(y = 3x\) und \(z = 0.1(x + y)\)',
    r'Jede Aussage gibt eine Gleichung. Bei den Löhnen steht der Faktor beim Material, denn das ist der kleinere Betrag. Die \(10\,\%\) beziehen sich auf die Summe \(x + y\), nicht auf den ganzen Betrag.<br>Zur Kontrolle: CHF \(2000\), CHF \(6000\) und CHF \(800\)', '(8800, 6000, 800, 2000 + 6000 + 800 == 8800 and 6000 == 3*2000)', werte=dict(x='2000', y='6000', z='800')),
 ]),

 dict(id='v2', kompetenz='2.1-1', stufe='vertiefung', titel='Nur eine Unbekannte', rechner=False, lernen='p2', lang=True,
  auftrag=r'Stelle eine Gleichung für \(x\) auf. Lösen musst du sie nicht. Andere Formen können auch richtig sein. Kontrolliere mit den Zahlen im Lösungsweg.', teile=[
  ansatz(r'Eine Leiter von \(6.5\) m Länge lehnt an einer vertikalen Wand. Das obere Ende liegt um \(3.5\) m höher, als der Fuss von der Wand entfernt ist. Der Fuss ist \(x\) m von der Wand entfernt.', r'\(x^2 + (x + 3.5)^2 = 6.5^2\)', r'Wand, Boden und Leiter bilden ein rechtwinkliges Dreieck. Die Katheten sind \(x\) und \(x + 3.5\), die Leiter ist die Hypotenuse. Der Satz des Pythagoras gibt die Gleichung.<br>Kontrolle mit \(2.5\) m und \(6\) m: \(6.25 + 36 = 42.25\)', 'x**2+(x+3.5)**2', '6.5**2', alle=True),
  ansatz(r'\(100\) kg Ahornsaft enthalten \(2.5\,\%\) Zucker. Beim Kochen verdampfen \(x\) kg Wasser. Übrig bleibt Sirup mit \(62.5\,\%\) Zucker.', r'\(0.025 \cdot 100 = 0.625(100 - x)\)', r'Der Zucker bleibt im Topf, seine Masse ändert sich nicht. Vorher sind es \(0.025 \cdot 100\) kg.<br>Nachher wiegt der Sirup noch \(100 - x\), davon sind \(62.5\,\%\) Zucker.<br>Kontrolle mit \(96\) kg: \(0.625 \cdot 4 = 2.5\)', '0.025*100', '0.625*(100-x)'),
  ansatz(r'Eine Schneefräse räumt einen Parkplatz allein in \(6\) Stunden, eine zweite allein in \(x\) Stunden. Zusammen brauchen sie \(4\) Stunden.', r'\(\frac{1}{6} + \frac{1}{x} = \frac{1}{4}\)', r'Rechne mit dem Anteil pro Stunde. Die erste Fräse schafft in einer Stunde \(\frac{1}{6}\) des Platzes, die zweite \(\frac{1}{x}\). Zusammen schaffen sie \(\frac{1}{4}\).<br>Die Zeiten selbst darf man nicht addieren: Zu zweit geht es schneller, nicht langsamer.<br>Für die ganzen \(4\) Stunden: \(\frac{4}{6} + \frac{4}{x} = 1\). Auch das ist richtig.<br>Kontrolle mit \(12\) Stunden: \(\frac{1}{6} + \frac{1}{12} = \frac{1}{4}\)', '1/6+1/x', '1/4'),
 ]),

 # ══ 2.1-2 Äquivalenz und Umformungen: Kern (5 Aufgaben, 18 Teile) ═════════════════════════════════
 dict(id='k11', kompetenz='2.1-2', stufe='kern', titel='Äquivalent oder nicht?', rechner=False, lernen='p6',
  auftrag=r'Die beiden Gleichungen sind äquivalent. Richtig oder falsch? Begründe. Die Grundmenge ist \(\mathbb{R}\).', teile=[
  t(r'\(5x - 1 = 14\) und \(15x - 3 = 42\)', 'Richtig', r'Beide Seiten wurden mit \(3\) multipliziert. Beide Gleichungen haben die Lösungsmenge \(\{3\}\).', "los('5*x-1', '14') == los('15*x-3', '42')"),
  t(r'\(x(x + 4) = 6(x + 4)\) und \(x = 6\)', 'Falsch', r'Beide Seiten wurden durch \(x + 4\) geteilt. Für \(x = -4\) ist das null. Die erste Gleichung hat auch die Lösung \(-4\): Links und rechts steht dann \(0\).', "los('x*(x+4)', '6*(x+4)') == los('x', '6')", schein=[-4]),
  t(r'\(\frac{x + 9}{2x} = 2\) und \(x + 9 = 4x\)', 'Richtig', r'Beide Seiten wurden mit \(2x\) multipliziert. Dabei kann die Lösung \(0\) dazukommen. Hier geschieht das nicht: Mit \(0\) steht in der zweiten Gleichung links \(9\) und rechts \(0\). Beide Gleichungen haben die Lösungsmenge \(\{3\}\).', "los('(x+9)/(2*x)', '2') == los('x+9', '4*x')", schein=[0]),
  t(r'\(\frac{x^2}{x - 4} = \frac{4x}{x - 4}\) und \(x^2 = 4x\)', 'Falsch', r'Die zweite Gleichung hat die Lösungen \(0\) und \(4\). In der ersten darf man \(4\) nicht einsetzen, denn der Nenner wäre null. Sie hat nur die Lösung \(0\).', "los('x**2/(x-4)', '4*x/(x-4)') == los('x**2', '4*x')"),
 ]),

 dict(id='k12', kompetenz='2.1-2', stufe='kern', titel='Fehler finden', rechner=False, lernen='p6', lang=True,
  auftrag='Beim Umformen ist ein Fehler passiert. Erkläre ihn und gib die richtige Lösungsmenge an.', teile=[
  t(r'\(8 - 2x = 14\), also \(2x = 6\)', r'Das Minuszeichen ging verloren; \(\mathbb{L} = \{-3\}\)', r'Auf beiden Seiten \(8\) subtrahieren:\[ -2x = 6 \]Durch \(-2\) teilen:\[ x = -3 \]Probe: \(8 - 2 \cdot (-3) = 14\)', "menge(*los('8-2*x', '14'))", schein=[3]),
  t(r'\(\frac{x}{3} + 4 = 9\), also \(x + 4 = 27\)', r'Der Summand ohne Bruch wurde nicht multipliziert; \(\mathbb{L} = \{15\}\)', r'«Mal \(3\)» gilt für jeden Summanden:\[ x + 12 = 27 \]\[ x = 15 \]Einfacher ist es, zuerst \(4\) zu subtrahieren: \(\frac{x}{3} = 5\)', "menge(*los('x/3+4', '9'))", schein=[23]),
  t(r'\(-3x \lt 21\), also \(x \lt -7\)', r'Beim Teilen durch eine negative Zahl dreht sich das Zeichen um; \(\mathbb{L} = \left]-7; +\infty\right[\)', r'Auf beiden Seiten durch \(-3\) teilen und das Zeichen umkehren:\[ x \gt -7 \]Kontrolle mit \(0\): \(-3 \cdot 0 \lt 21\) stimmt, also gehört \(0\) zur Lösungsmenge.', "bereich('-3*x < 21')", schein=[-8]),
  t(r'\(x(x - 7) = 2x\), also \(x - 7 = 2\)', r'Beim Teilen durch \(x\) ging eine Lösung verloren; \(\mathbb{L} = \{0; 9\}\)', r'Teilen durch \(x\) ist nur für \(x \neq 0\) erlaubt. Der Fall \(x = 0\) geht dabei verloren. Darum alles auf eine Seite bringen und ausklammern:\[ x(x - 7) - 2x = 0 \]\[ x(x - 9) = 0 \]\[ x = 0 \text{ oder } x = 9 \]', "(None, menge(*los('x*(x-7)', '2*x')))"),
 ]),

 dict(id='k13', kompetenz='2.1-2', stufe='kern', titel='Schritt für Schritt', rechner=False, lernen='p6', lang=True,
  auftrag=r'Bestimme die Lösungsmenge. Notiere bei jedem Schritt, was du auf beiden Seiten machst.', teile=[
  t(r'\(9 - 4x = 2x - 15\)', r'\(\mathbb{L} = \{4\}\)', r'\[ 9 - 4x = 2x - 15 \quad \mid +4x \]\[ 9 = 6x - 15 \quad \mid +15 \]\[ 24 = 6x \quad \mid {:}6 \]\[ x = 4 \]Probe: links \(9 - 16 = -7\), rechts \(8 - 15 = -7\)', "menge(*los('9-4*x', '2*x-15'))"),
  t(r'\(5(x - 2) + 3x = 18\). Welcher Schritt verändert nur eine Seite? Warum ist er erlaubt?', r'\(\mathbb{L} = \{3.5\}\); nur die linke Seite verändert das Ausmultiplizieren und Zusammenfassen.', r'Links ausmultiplizieren und zusammenfassen: \(5x - 10 + 3x = 8x - 10\). Das ist eine Termumformung. Der Wert der linken Seite bleibt für jedes \(x\) gleich, darum bleibt rechts alles stehen.<br>Erst danach geschieht auf beiden Seiten dasselbe:\[ 8x - 10 = 18 \quad \mid +10 \]\[ 8x = 28 \quad \mid {:}8 \]\[ x = 3.5 \]Probe: \(5 \cdot 1.5 + 10.5 = 18\)', "menge(*los('5*(x-2)+3*x', '18'))"),
  t(r'\(4 - \frac{x}{3} \geq 6\)', r'\(\mathbb{L} = \left]-\infty; -6\right]\)', r'\[ 4 - \frac{x}{3} \geq 6 \quad \mid -4 \]\[ -\frac{x}{3} \geq 2 \quad \mid \cdot (-3) \]Mal eine negative Zahl: Das Zeichen dreht sich um.\[ x \leq -6 \]' + gerade('Zahlengerade von −8 bis 0, markiert von links bis −6. Die Klammer bei −6 öffnet sich nach links.', -8, 0, -6, False, True), "bereich('4 - x/3 >= 6')"),
 ]),

 dict(id='k14', kompetenz='2.1-2', stufe='kern', titel='Formeln umstellen', rechner=False, lernen='p7',
  auftrag='Löse die Formel nach der angegebenen Grösse auf. Alle Grössen sind positiv.', teile=[
  t(r'Geschwindigkeit: \(v = \frac{s}{t}\), nach \(t\)', r'\(t = \frac{s}{v}\)', r'\(t\) steht im Nenner. Zuerst mit \(t\) multiplizieren, dann durch \(v\) teilen:\[ v \cdot t = s \]\[ t = \frac{s}{v} \]', 's/v', werte=dict(t='s/v'), terme=False),
  t(r'Fläche eines Trapezes: \(A = \frac{a + c}{2} \cdot h\), nach \(c\)', r'\(c = \frac{2A}{h} - a\)', r'Von aussen nach innen auflösen. Mit \(2\) multiplizieren und durch \(h\) teilen:\[ \frac{2A}{h} = a + c \]Dann \(a\) subtrahieren:\[ c = \frac{2A}{h} - a \]', '2*A/h - a', werte=dict(c='2*A/h - a'), terme=False),
  t(r'Bestrahlungsstärke im Abstand \(r\) von einer Lampe: \(E = \frac{P}{4 \pi r^2}\), nach \(r\)', r'\(r = \sqrt{\frac{P}{4 \pi E}}\)', r'Zuerst mit \(r^2\) multiplizieren, damit es nicht mehr im Nenner steht. Dann \(r^2\) allein stellen:\[ E \cdot r^2 = \frac{P}{4 \pi} \]\[ r^2 = \frac{P}{4 \pi E} \]Ein Abstand ist positiv, also zählt nur die positive Wurzel:\[ r = \sqrt{\frac{P}{4 \pi E}} \]', 'sqrt(P/(4*pi*E))', werte=dict(r='sqrt(P/(4*pi*E))'), terme=False),
  t(r'U-Wert einer Wand: \(U = \frac{1}{R + D}\), nach \(D\) (mit \(\frac{1}{U} \gt R\)). \(R\) und \(D\) sind die Wärmewiderstände von Mauer und Dämmung.', r'\(D = \frac{1}{U} - R\)', r'\(D\) steht im Nenner. Auf beiden Seiten den Kehrwert nehmen:\[ \frac{1}{U} = R + D \]Dann \(R\) subtrahieren:\[ D = \frac{1}{U} - R \]Den Kehrwert nimmt man von der ganzen Seite. Wer rechts \(\frac{1}{R} + \frac{1}{D}\) schreibt, macht einen Fehler.', '1/U - R', werte=dict(D='1/U - R'), bedingung='1/U > R + 0.1', bereich=(0.05, 2), terme=False),
 ]),

 dict(id='k15', kompetenz='2.1-2', stufe='kern', titel='Buchstaben statt Zahlen', rechner=False, lernen='p7', lang=True,
  auftrag=r'Löse nach \(x\) auf. Gib an, welche Bedingung die Buchstaben erfüllen müssen, damit du durch den Faktor vor \(x\) teilen darfst.', teile=[
  t(r'\(ax + b = c - dx\)', r'\(x = \frac{c - b}{a + d}\) für \(a \neq -d\)', r'Alle Glieder mit \(x\) auf eine Seite, dann \(x\) ausklammern:\[ ax + dx = c - b \]\[ x(a + d) = c - b \]Teilen darf man nur, wenn \(a + d \neq 0\) ist:\[ x = \frac{c - b}{a + d} \]', '(c - b)/(a + d)', werte=dict(x='(c - b)/(a + d)'), terme=False),
  t(r'\(\frac{m}{2x} + n = k\) mit \(m \neq 0\)', r'\(x = \frac{m}{2(k - n)}\) für \(k \neq n\)', r'Den Bruch allein stellen, dann mit \(2x\) multiplizieren:\[ \frac{m}{2x} = k - n \]\[ m = 2x(k - n) \]Durch \(2(k - n)\) teilen, das darf nicht null sein:\[ x = \frac{m}{2(k - n)} \]', 'm/(2*(k - n))', werte=dict(x='m/(2*(k - n))'), terme=False),
  t(r'\(h^2 + 2kx = (h + k)^2\)', r'\(x = h + \frac{k}{2}\) für \(k \neq 0\)', r'Rechts die binomische Formel anwenden:\[ h^2 + 2kx = h^2 + 2hk + k^2 \]\(h^2\) fällt auf beiden Seiten weg. Durch \(2k\) teilen:\[ 2kx = 2hk + k^2 \]\[ x = h + \frac{k}{2} \]Für \(k = 0\) steht \(h^2 = h^2\) da, dann löst jede Zahl die Gleichung. Dem gekürzten Resultat sieht man diese Bedingung nicht mehr an.', "(h + k/2, bereich('2*k != 0', 'k'))", werte=dict(x='h + k/2'), terme=False),
 ]),

 # ══ 2.1-2 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v3', kompetenz='2.1-2', stufe='vertiefung', titel='Zweimal dieselbe Grösse', rechner=False, lernen='p7', lang=True,
  auftrag='Löse die Formel nach der angegebenen Grösse auf. Alle Grössen sind positiv.', teile=[
  t(r'Lage- und Bewegungsenergie eines Balls: \(E = mgh + \frac{1}{2}mv^2\), nach \(m\)', r'\(m = \frac{2E}{2gh + v^2}\)', r'\(m\) kommt zweimal vor. Zuerst mit \(2\) multiplizieren, dann \(m\) ausklammern:\[ 2E = 2mgh + mv^2 \]\[ 2E = m(2gh + v^2) \]Durch die Klammer teilen:\[ m = \frac{2E}{2gh + v^2} \]', '2*E/(2*g*h + v**2)', werte=dict(m='2*E/(2*g*h + v**2)'), terme=False),
  t(r'Parallele Widerstände: \(R = \frac{u \cdot w}{u + w}\), nach \(u\) (mit \(w \gt R\))', r'\(u = \frac{R \cdot w}{w - R}\)', r'Mit dem Nenner multiplizieren und ausmultiplizieren:\[ R(u + w) = u \cdot w \]\[ Ru + Rw = uw \]Alle Glieder mit \(u\) auf eine Seite, dann ausklammern:\[ Rw = uw - Ru \]\[ Rw = u(w - R) \]\[ u = \frac{R \cdot w}{w - R} \]', 'R*w/(w - R)', werte=dict(u='R*w/(w - R)'), bedingung='w > R + 0.5', terme=False),
 ]),

 dict(id='v4', kompetenz='2.1-2', stufe='vertiefung', titel='Gleiche Lösungsmenge gesucht', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r'Bestimme die gesuchte Zahl. Die Grundmenge ist \(\mathbb{R}\).', teile=[
  t(r'Für welche Zahl \(k\) sind \(\frac{x}{3} + 2 = 4\) und \(4x - k = 2x + 1\) äquivalent?', r'\(k = 11\)', r'Zuerst die Gleichung ohne \(k\) lösen: \(\frac{x}{3} = 2\) gibt \(x = 6\).<br>Diese Zahl muss auch die andere Gleichung erfüllen:\[ 24 - k = 13 \]\[ k = 11 \]Die zweite Gleichung ist linear und hat dann nur diese Lösung.', "4*los('x/3+2', '4')[0] - (2*los('x/3+2', '4')[0] + 1)", werte=dict(x='6', k='11')),
  t(r'Beide Seiten von \(x - 1 = 4\) werden mit \(x + c\) multipliziert. Für welche Zahl \(c\) ändert sich die Lösungsmenge dabei nicht?', r'\(c = -5\)', r'\(x - 1 = 4\) hat die Lösung \(5\). Die neue Gleichung ist\[ (x - 1)(x + c) = 4(x + c) \]Alles auf eine Seite und \(x + c\) ausklammern:\[ (x - 5)(x + c) = 0 \]Die Lösungen sind \(5\) und \(-c\). Es kommt nur dann keine dazu, wenn \(-c\) auch \(5\) ist.', "(next(c for c in range(-9, 10) if los('(x-1)*(x+c)', '4*(x+c)', c=c) == (5,)),)", werte=dict(x='5', c='-5')),
  t(r'Für welche Zahl \(b\) sind \(x = b\) und \(x^2 = b^2\) äquivalent?', r'\(b = 0\)', r'\(x^2 = b^2\) hat die Lösungen \(b\) und \(-b\). Beim Quadrieren kommt also für jedes \(b \neq 0\) die Gegenzahl dazu. Nur wenn \(b\) und \(-b\) dieselbe Zahl sind, bleibt es bei einer Lösung. Das ist bei \(b = 0\) der Fall.', "(next(b for b in range(-9, 10) if los('x**2', 'b**2', b=b) == (b,)),)", werte=dict(x='0', b=['0', '2'])),
 ]),

 dict(id='z1', kompetenz='2.1-2', stufe='zusatz', titel='Aus 3 wird 0', rechner=False, lernen='p6', lang=True, terme=False,
  auftrag=r'Fünf Umformungen machen aus \(x = 3\) die Gleichung \(x = 0\):<br>Start: \(x = 3\)<br>Schritt 1: \(x^2 = 3x\)<br>Schritt 2: \(x^2 - 9 = 3x - 9\)<br>Schritt 3: \((x - 3)(x + 3) = 3(x - 3)\)<br>Schritt 4: \(x + 3 = 3\)<br>Schritt 5: \(x = 0\)', teile=[
  t(r'Bei welchem Schritt kommt die Lösung \(0\) dazu? Was wurde gemacht?', r'Bei Schritt \(1\), beide Seiten wurden mit \(x\) multipliziert.', r'Setze \(0\) in jede Zeile ein. In der ersten Zeile stünde null gleich drei, das ist falsch. In der zweiten steht \(0^2 = 3 \cdot 0\), das stimmt.<br>Mal \(x\) kann die Lösung \(0\) hinzufügen, und hier geschieht es. Darum ist es im Allgemeinen keine Äquivalenzumformung.', 'schritt(KETTE, lambda l: 0 in l)'),
  t(r'Bei welchem Schritt geht die Lösung \(3\) verloren? Was wurde gemacht?', r'Bei Schritt \(4\), beide Seiten wurden durch \(x - 3\) geteilt.', r'Bis zu Schritt 3 stimmt jede Zeile für \(3\), dort steht \(0 \cdot 6 = 3 \cdot 0\). In Schritt 4 stünde sechs gleich drei.<br>Für \(x = 3\) ist \(x - 3 = 0\), geteilt wurde also durch null. Solche Lösungen findet keine Probe wieder: Man muss ausklammern statt teilen.', '(schritt(KETTE, lambda l: 3 in l), 0)', werte=dict(x='3')),
 ]),

 # ══ 2.1-3 Typ, Lösung, Probe: Kern (9 Aufgaben, 31 Teile) ═════════════════════════════════════════
 dict(id='k16', kompetenz='2.1-3', stufe='kern', titel='Zuordnen: Aussage oder Aussageform?', rechner=False, lernen='p1',
  auftrag='Eine Aussage ist wahr oder falsch. Eine Aussageform wird es erst, wenn man für die Variable etwas einsetzt. Was liegt vor?',
  auswahl=['wahre Aussage', 'falsche Aussage', 'Aussageform', 'weder noch'], terme=False, teile=[
  t(r'\(6 \cdot 7 = 50 - 8\)', 'wahre Aussage', r'Links und rechts steht \(42\).', "art('6*7 == 50-8')"),
  t(r'\(2x + 1 \gt 9\)', 'Aussageform', r'Ob das stimmt, hängt von \(x\) ab: Für \(5\) ist es wahr, für \(1\) falsch.', "art('2*x+1 > 9')", schein=[5]),
  t(r'\(5x - 2\)', 'weder noch', r'Das ist ein Term. Es fehlt ein Gleichheits- oder Ungleichheitszeichen, darum kann er nicht wahr oder falsch sein.', "art('5*x - 2')"),
  t(r'\(\frac{1}{3}\) ist kleiner als \(0.3\).', 'falsche Aussage', r'\(\frac{1}{3} = 0.\overline{3}\) ist ein wenig grösser als \(0.3\). Auch ein falscher Satz ist eine Aussage.', "art('1/3 < 0.3')"),
 ]),

 dict(id='k17', kompetenz='2.1-3', stufe='kern', titel='Vier Zahlen, drei Bedingungen', rechner=False, lernen='p1', terme=False,
  auftrag=r'Welche der Zahlen \(-3\), \(-1\), \(0.5\) und \(2\) erfüllen die Gleichung oder Ungleichung? Setze ein.', teile=[
  t(r'\(2x^2 = 5x - 2\)', r'\(0.5\) und \(2\)', r'Mit \(0.5\): links \(2 \cdot 0.25 = 0.5\), rechts \(2.5 - 2 = 0.5\).<br>Mit \(2\): links \(2 \cdot 4 = 8\), rechts \(10 - 2 = 8\).<br>Bei \(-3\) und \(-1\) ist die linke Seite positiv und die rechte negativ.', "erfuellt('2*x**2 == 5*x - 2', -3, -1, 0.5, 2)", schein=[0.5, 2]),
  t(r'\(3 - 2x \gt 2\)', r'\(-3\) und \(-1\)', r'Der Reihe nach gibt die linke Seite \(9\), \(5\), \(2\) und \(-1\). Grösser als \(2\) sind nur \(9\) und \(5\). Bei \(0.5\) sind beide Seiten gleich, das genügt nicht.', "erfuellt('3 - 2*x > 2', -3, -1, 0.5, 2)", schein=[-3, -1]),
  t(r'\(\frac{6}{x + 3} = 3\)', r'\(-1\)', r'\(\frac{6}{-1 + 3} = \frac{6}{2} = 3\)<br>\(-3\) darf man nicht einsetzen, der Nenner wäre null. Bei \(0.5\) ist der Nenner \(3.5\), bei \(2\) ist er \(5\). Beides gibt nicht \(3\).', "erfuellt('x != -3 and 6/(x + 3) == 3', -3, -1, 0.5, 2)", schein=[-1]),
 ]),

 dict(id='k18', kompetenz='2.1-3', stufe='kern', titel='Auf die Grundmenge achten', rechner=False, lernen='p1', terme=False, lang=True,
  auftrag=r'Bestimme die Lösungsmenge \(\mathbb{L}\) für die angegebene Grundmenge.', teile=[
  t(r'\(3x + 14 = 2\), zuerst in \(\mathbb{N}\), dann in \(\mathbb{Z}\)', r'In \(\mathbb{N}\): \(\mathbb{L} = \{\,\}\); in \(\mathbb{Z}\): \(\mathbb{L} = \{-4\}\)', r'\[ 3x = -12 \]\[ x = -4 \]\(-4\) ist eine ganze Zahl, aber keine natürliche. In \(\mathbb{N}\) gibt es darum keine Lösung.', "(None, menge(*[x for x in range(0, 99) if 3*x + 14 == 2]), None, menge(*[x for x in range(-99, 99) if 3*x + 14 == 2]))", werte=dict(x='-4')),
  t(r'\(2x + 3 \leq 10\) in \(\mathbb{N}\)', r'\(\mathbb{L} = \{0; 1; 2; 3\}\)', r'\[ 2x \leq 7 \]\[ x \leq 3.5 \]Natürliche Zahlen bis \(3.5\) sind \(0\), \(1\), \(2\) und \(3\). In \(\mathbb{N}\) lässt sich die Lösungsmenge aufzählen, in \(\mathbb{R}\) nicht: Dort ist sie ein Intervall.', "menge(*[x for x in range(0, 99) if 2*x + 3 <= 10])"),
  t(r'\(x\) ist ein Teiler von \(18\), und \(2x - 1\) ist grösser als \(6\). Grundmenge \(\mathbb{N}\)', r'\(\mathbb{L} = \{6; 9; 18\}\)', r'Teiler von \(18\) sind \(1\), \(2\), \(3\), \(6\), \(9\) und \(18\). Setze sie der Reihe nach in \(2x - 1\) ein: Das gibt \(1\), \(3\), \(5\), \(11\), \(17\) und \(35\). Grösser als \(6\) sind nur die letzten drei.<br>Auch eine Bedingung in Worten ist eine Aussageform.', "menge(*[x for x in range(1, 99) if 18 % x == 0 and 2*x - 1 > 6])"),
  t(r'\(x^2 = 5\), zuerst in \(\mathbb{Q}\), dann in \(\mathbb{R}\)', r'In \(\mathbb{Q}\): \(\mathbb{L} = \{\,\}\); in \(\mathbb{R}\): \(\mathbb{L} = \{-\sqrt{5}; \sqrt{5}\}\)', r'Zwei reelle Zahlen haben das Quadrat \(5\), nämlich \(\sqrt{5}\) und \(-\sqrt{5}\).<br>\(5\) ist keine Quadratzahl, darum ist \(\sqrt{5}\) irrational. In \(\mathbb{Q}\) gibt es keine Lösung.', '(None, menge(), None, menge(-sqrt(5), sqrt(5)))'),
 ]),

 dict(id='k19', kompetenz='2.1-3', stufe='kern', titel='Zuordnen: Welcher Typ?', rechner=False, lernen='p8',
  auftrag=r'Bestimme den Typ, ohne die Gleichung zu lösen. Vereinfache, wo es nötig ist. Ein Typ kommt mehrmals vor, einer gar nicht.', auswahl=['linear', 'quadratisch', 'Bruchgleichung', 'Wurzelgleichung'], teile=[
  t(r'\(\frac{x}{7} - 2 = 3x\)', 'linear', r'\(x\) kommt nur in der ersten Potenz vor. Im Nenner steht eine Zahl, darum ist es keine Bruchgleichung.', "typ('x/7 - 2 - 3*x')", schein=[-0.7]),
  t(r'\(x(3 - x) = 7x - 5\)', 'quadratisch', r'Ausmultipliziert steht links \(3x - x^2\). Rechts gibt es kein Quadrat, das wegfallen könnte.', "typ('x*(3-x) - 7*x + 5')", schein=[1]),
  t(r'\(\frac{x + 4}{x} = 5\)', 'Bruchgleichung', r'\(x\) steht im Nenner. Die Null muss man ausschliessen.', "typ('(x+4)/x - 5')", schein=[1]),
  t(r'\(\sqrt{7} \cdot x - 1 = 3x\)', 'linear', r'Unter der Wurzel steht nur die Zahl \(7\), nicht \(x\). \(\sqrt{7}\) ist ein gewöhnlicher Faktor.', "typ('sqrt(7)*x - 1 - 3*x')", schein=[1/(math.sqrt(7) - 3)]),
  t(r'\((x + 1)^2 = x^2 - 9\)', 'linear', r'Links ausmultiplizieren: \(x^2 + 2x + 1 = x^2 - 9\). Auf beiden Seiten steht \(x^2\), es fällt weg. Übrig bleibt \(2x + 1 = -9\).', "typ('(x+1)**2 - x**2 + 9')", schein=[-5]),
 ]),

 dict(id='k20', kompetenz='2.1-3', stufe='kern', titel='Zuordnen: Wie viele Lösungen?', rechner=False, lernen='p8',
  auftrag=r'Wie viele Lösungen hat die Gleichung in \(\mathbb{R}\)? Überlege, ohne sie ganz zu lösen. Eine Antwort darf mehrmals vorkommen.', auswahl=[KEINE, 'genau eine', 'genau zwei', 'genau drei', 'unendlich viele'], teile=[
  t(r'\(5x - 8 = 5(x - 1)\)', KEINE, r'Links steht \(5x - 8\), rechts \(5x - 5\). Die linke Seite ist für jede Zahl um \(3\) kleiner, also sind die Seiten nie gleich.', "(anzahl('5*x-8', '5*(x-1)'), menge(*los('5*x-8', '5*(x-1)')))"),
  t(r'\(4 + x^2 = 1\)', KEINE, r'Ein Quadrat ist nie negativ. Die linke Seite ist mindestens \(4\).', "(anzahl('4+x**2', '1'), menge(*los('4+x**2', '1')))"),
  t(r'\(x(2x - 5)(x + 8) = 0\)', 'genau drei', r'Ein Produkt ist null, wenn ein Faktor null ist. Jeder der drei Faktoren wird bei einer anderen Zahl null: bei \(0\), \(2.5\) und \(-8\).', "anzahl('x*(2*x-5)*(x+8)', '0')", schein=[0, 2.5, -8]),
  t(r'\(6(x + 2) = 4 + 2(3x + 4)\)', 'unendlich viele', r'Links steht \(6x + 12\), rechts \(4 + 6x + 8 = 6x + 12\). Beide Seiten sind für jede Zahl gleich, die Gleichung ist eine Identität.', "anzahl('6*(x+2)', '4+2*(3*x+4)')", schein=[1]),
  t(r'\((x - 4)^2 = 7\)', 'genau zwei', r'Zwei Zahlen haben das Quadrat \(7\), nämlich \(\sqrt{7}\) und \(-\sqrt{7}\). Für jede davon gibt es ein passendes \(x\).', "anzahl('(x-4)**2', '7')", schein=[4 + math.sqrt(7)]),
  t(r'\(x^2 + 81 = 18x\)', 'genau eine', r'Alles auf eine Seite gibt eine binomische Formel:\[ x^2 - 18x + 81 = 0 \]\[ (x - 9)^2 = 0 \]Nur \(9\) macht die Klammer null.', "anzahl('x**2+81', '18*x')", schein=[9]),
 ]),

 dict(id='k21', kompetenz='2.1-3', stufe='kern', titel='Nachweis ohne Lösen', rechner=False, lernen='p9', lang=True, terme=False,
  auftrag='Zeige durch Einsetzen, dass die Zahl eine Lösung ist. Rechne genau, ohne zu runden.', teile=[
  t(r'\(x = \sqrt{5}\) löst \(x^2 = \sqrt{20} \cdot x - 5\).', r'Auf beiden Seiten steht \(5\).', r'Links: \(\left(\sqrt{5}\right)^2 = 5\)<br>Rechts: \(\sqrt{20} \cdot \sqrt{5} - 5 = \sqrt{100} - 5 = 10 - 5 = 5\)<br>Beide Seiten sind gleich, also ist \(\sqrt{5}\) eine Lösung.', '(sqrt(5)**2, gleich(sqrt(20)*sqrt(5) - 5, sqrt(5)**2))', werte=dict(x='sqrt(5)')),
  t(r'\(x = 1 + \sqrt{2}\) löst \(x^2 = 2x + 1\).', r'Auf beiden Seiten steht \(3 + 2\sqrt{2}\).', r'Links mit der binomischen Formel:\[ \left(1 + \sqrt{2}\right)^2 = 1 + 2\sqrt{2} + 2 \]\[ = 3 + 2\sqrt{2} \]Rechts:\[ 2\left(1 + \sqrt{2}\right) + 1 = 2 + 2\sqrt{2} + 1 \]\[ = 3 + 2\sqrt{2} \]Beide Seiten sind gleich.', '((1 + sqrt(2))**2, gleich((1 + sqrt(2))**2, 2*(1 + sqrt(2)) + 1))', werte=dict(x='1 + sqrt(2)')),
 ]),

 dict(id='k22', kompetenz='2.1-3', stufe='kern', titel='Erlaubt und trotzdem falsch?', rechner=False, lernen='p9', lang=True,
  auftrag=r'Bestimme die Definitionsmenge \(\mathbb{D}\) und die Lösungsmenge \(\mathbb{L}\). Mach die Probe. Die Grundmenge ist \(\mathbb{R}\).', teile=[
  t(r'\(\frac{9}{2x - 5} = 3\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{\frac{5}{2}\}\), \(\mathbb{L} = \{4\}\)', r'Der Nenner darf nicht null sein: \(2x - 5 \neq 0\), also \(x \neq \frac{5}{2}\).<br>Mit dem Nenner multiplizieren:\[ 9 = 3(2x - 5) \]\[ 3 = 2x - 5 \]\[ x = 4 \]\(4\) gehört zu \(\mathbb{D}\). Probe: \(\frac{9}{8 - 5} = 3\)', '''(bereich("definiert('9/(2*x-5)', x)"), menge(*los('9/(2*x-5)', '3')))'''),
  t(r'\(\frac{4x - 8}{x - 2} = 3\)', r'\(\mathbb{D} = \mathbb{R} \setminus \{2\}\), \(\mathbb{L} = \{\,\}\)', r'Der Nenner darf nicht null sein, also \(x \neq 2\).<br>Mit \(x - 2\) multiplizieren:\[ 4x - 8 = 3(x - 2) \]\[ 4x - 8 = 3x - 6 \]\[ x = 2 \]\(2\) gehört nicht zu \(\mathbb{D}\), es ist eine Scheinlösung. Die Gleichung hat keine Lösung.', '''(bereich("definiert('(4*x-8)/(x-2)', x)"), menge(*los('(4*x-8)/(x-2)', '3')))''', schein=[2, 7]),
  t(r'\(\sqrt{3x + 10} = x\)', r'\(\mathbb{D} = \left[-\frac{10}{3}; +\infty\right[\), \(\mathbb{L} = \{5\}\)', r'Unter der Wurzel darf nichts Negatives stehen: \(3x + 10 \geq 0\), also \(x \geq -\frac{10}{3}\).<br>Beide Seiten quadrieren, das kann Scheinlösungen bringen:\[ 3x + 10 = x^2 \]\[ x^2 - 3x - 10 = 0 \]\[ (x - 5)(x + 2) = 0 \]Kandidaten sind \(5\) und \(-2\). Beide gehören zu \(\mathbb{D}\), also entscheidet die Probe.<br>Mit \(5\): \(\sqrt{25} = 5\), das stimmt.<br>Mit \(-2\): Links steht \(\sqrt{4} = 2\), rechts \(-2\). Das ist eine Scheinlösung.', '''(bereich("definiert('sqrt(3*x+10)', x)"), menge(*los('sqrt(3*x+10)', 'x')))''', schein=[-2]),
 ]),

 dict(id='k23', kompetenz='2.1-3', stufe='kern', titel='Lösungsweg beurteilen', rechner=False, lernen='p9',
  auftrag=r'Aufgabe: Ein rechteckiges Display ist \(7\) cm länger als breit und hat die Fläche \(60\text{ cm}^2\). Wie breit ist es?<br>Lösungsweg: \(x\) ist die Breite in cm.<br>\(x(x + 7) = 60\)<br>\(x^2 + 7x - 60 = 0\)<br>\((x - 5)(x + 12) = 0\)<br>\(x = 5\) oder \(x = -12\)<br>Richtig oder falsch?', teile=[
  t(r'\(-12\) ist eine Lösung der Gleichung \(x(x + 7) = 60\).', 'Richtig', r'Einsetzen: Die Klammer ist \(-12 + 7 = -5\), und \(-12 \cdot (-5) = 60\). Als Zahl erfüllt \(-12\) die Gleichung.', "-12 in los('x*(x+7)', '60')", schein=[-12]),
  t('Weil die Gleichung zwei Lösungen hat, gibt es zwei verschiedene Displays, die zum Text passen.', 'Falsch', r'\(x\) ist eine Länge, darum fällt \(-12\) weg. Das Display ist \(5\) cm breit und \(5 + 7 = 12\) cm lang.', "len([x for x in los('x*(x+7)', '60') if x > 0]) == 2"),
  t(r'Steht \(x\) für die Länge statt für die Breite, so lautet die Gleichung \(x(x - 7) = 60\), und ihre Lösungen sind \(-5\) und \(12\).', 'Richtig', r'Die Breite ist dann \(x - 7\). Probe: \(12 \cdot 5 = 60\) und \(-5 \cdot (-12) = 60\). Zum Text passt wieder nur die positive Lösung, und es ist dasselbe Display.', "los('x*(x-7)', '60') == (-5, 12)"),
 ]),

 dict(id='k24', kompetenz='2.1-3', stufe='kern', titel='Wann ist die Gleichung linear?', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Für welche Zahl \(a\) ist die Gleichung in \(x\) linear? Wie lautet sie dann?', teile=[
  t(r'\((ax + 1)(x - 2) = 3x^2\)', r'\(a = 3\); es bleibt \(-5x - 2 = 0\)', r'Links ausmultiplizieren:\[ ax^2 - 2ax + x - 2 = 3x^2 \]Das Glied mit \(x^2\) fällt weg, wenn links und rechts gleich viele davon stehen, also für \(a = 3\).<br>Dann bleibt \(-6x + x - 2 = 0\), also \(-5x - 2 = 0\).', "(next(a for a in range(-20, 21) if typ(f'({a}*x + 1)*(x - 2) - 3*x**2') == 'linear'), 0)", werte=dict(a='3', x='-2/5')),
 ]),

 # ══ 2.1-3 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v5', kompetenz='2.1-3', stufe='vertiefung', titel='Von der Lösungsmenge zur Gleichung', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag='Finde die passende Gleichung oder die passende Zahl.', teile=[
  t(r'Für welche Zahl \(a\) hat \(\frac{ax + 1}{x - 1} = 5\) die Lösung \(3\)? Gibt es mit diesem \(a\) noch eine zweite Lösung?', r'\(a = 3\); nein', r'\(3\) einsetzen:\[ \frac{3a + 1}{2} = 5 \]\[ 3a + 1 = 10 \]\[ a = 3 \]Mit diesem \(a\) lösen, für \(x \neq 1\):\[ 3x + 1 = 5(x - 1) \]\[ 6 = 2x \]Das gibt nur \(x = 3\).', "(next(a for a in range(-20, 21) if 3 in los('(a*x+1)/(x-1)', '5', a=a)), len(los('(3*x+1)/(x-1)', '5')) == 1)", werte=dict(a='3', x='3')),
  t(r'Für welche Zahl \(a\) hat \(\frac{x + a}{x - 3} = 2\) keine Lösung?', r'\(a = -3\)', r'Definiert für \(x \neq 3\). Mit \(x - 3\) multiplizieren:\[ x + a = 2x - 6 \]\[ x = a + 6 \]Es gibt keine Lösung, wenn dieser Wert nicht erlaubt ist, also bei \(a + 6 = 3\). Das gibt \(a = -3\).<br>Kontrolle: \(\frac{x - 3}{x - 3}\) ist für jedes erlaubte \(x\) gleich \(1\) und nie \(2\).', "(next(a for a in range(-20, 21) if los('(x+a)/(x-3)', '2', a=a) == ()),)", werte=dict(a=['1', '-3'], x=['7', '3'])),
  t(r'Gib eine Bruchgleichung an mit der Definitionsmenge \(\mathbb{D} = \mathbb{R} \setminus \{4\}\) und der Lösungsmenge \(\mathbb{L} = \{1\}\).', r'zum Beispiel \(\frac{3}{x - 4} = -1\)', r'Der Nenner muss bei \(4\) null werden, zum Beispiel \(x - 4\). Setze die Lösung ein: Der Nenner ist \(1 - 4 = -3\). Mit dem Zähler \(3\) hat der Bruch den Wert \(-1\), das ist die rechte Seite.<br>Kontrolle: \(3 = -(x - 4)\) hat nur die Lösung \(1\). Andere Zähler gehen auch, dann ändert sich die rechte Seite.', "(-1, los('3/(x-4)', '-1') == (1,), not definiert('3/(x-4)', 4))", werte=dict(x='1')),
 ]),

 # ══ Anwendungen (5 Aufgaben, 13 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='2.1-1, 2.1-3', stufe='anwendung', niveau='einfach', titel='Preis für ein Fotobuch', rechner=True, lernen='p2',
  auftrag=r'Ein Fotobuch mit \(24\) Seiten kostet CHF \(12\). Jede weitere Seite kostet CHF \(0.45\). Das Buch hat \(x\) Seiten, mindestens \(24\).', teile=[
  t(r'Ein Buch kostet CHF \(25.50\). Wie viele Seiten hat es? Stelle eine Gleichung auf und löse sie.', r'\(54\) Seiten', r'Bezahlt werden nur die Seiten über \(24\) hinaus, also \(x - 24\):\[ 12 + 0.45(x - 24) = 25.5 \]\[ 0.45(x - 24) = 13.5 \][[13.5÷0.45|30]]\[ x - 24 = 30 \]\[ x = 54 \]Probe am Text: \(12 + 30 \cdot 0.45 = 25.5\)', "los('12+0.45*(x-24)', '25.5')[0]", werte=dict(x='54')),
  t(r'Das Buch soll höchstens CHF \(40\) kosten. Wie viele Seiten hat es höchstens?', r'höchstens \(86\) Seiten', r'«Höchstens» heisst kleiner oder gleich:\[ 12 + 0.45(x - 24) \leq 40 \]\[ 0.45(x - 24) \leq 28 \][[28÷0.45|62.22222222]]Es gibt nur ganze Seiten, also sind höchstens \(62\) weitere möglich: \(24 + 62 = 86\)<br>Kontrolle: \(12 + 0.45 \cdot 62 = 39.9\), mit einer Seite mehr wären es CHF \(40.35\).', 'max(n for n in range(24, 200) if 12 + 0.45*(n - 24) <= 40)', werte=dict(x='86')),
 ]),

 dict(id='a2', kompetenz='2.1-1, 2.1-3', stufe='anwendung', niveau='mittel', titel='Hin und zurück mit dem Velo', rechner=False, lernen='p2',
  auftrag=r'Eine Velokurierin fährt mit \(24\text{ km/h}\) zu einer Kundin und auf demselben Weg mit \(16\text{ km/h}\) zurück. Unterwegs ist sie insgesamt \(50\) Minuten.', teile=[
  t('Wie weit ist die Kundin entfernt?', r'\(8\text{ km}\)', r'\(x\): Entfernung in km. Zeit ist Weg durch Geschwindigkeit. \(50\) Minuten sind \(\frac{5}{6}\) Stunden:\[ \frac{x}{24} + \frac{x}{16} = \frac{5}{6} \]Mit dem Hauptnenner \(48\) multiplizieren:\[ 2x + 3x = 40 \]\[ x = 8 \]Probe am Text: Hin \(\frac{8}{24}\) Stunden, das sind \(20\) Minuten. Zurück \(\frac{8}{16}\) Stunden, das sind \(30\) Minuten.', "los('x/24+x/16', '50/60')[0]", werte=dict(x='8')),
  t('Wie gross ist die Durchschnittsgeschwindigkeit auf der ganzen Fahrt?', r'\(19.2\text{ km/h}\)', r'Der ganze Weg durch die ganze Zeit. Hin und zurück sind es \(16\text{ km}\):\[ 16 : \frac{5}{6} = 16 \cdot \frac{6}{5} = 19.2 \]Der Mittelwert der beiden Geschwindigkeiten wäre \(20\). Er stimmt nicht, weil sie auf dem langsamen Weg länger unterwegs ist.', '2*8/(50/60)'),
  t('Warum beschreibt diese Rechnung eine echte Fahrt nur ungefähr?', 'Niemand fährt den ganzen Weg gleich schnell.', 'Die Rechnung nimmt für jeden Weg eine feste Geschwindigkeit an. In Wirklichkeit bremst die Kurierin vor Kreuzungen, wartet an Ampeln und fährt bergauf langsamer. Gemeint sind Durchschnittswerte. Auch die Zeit bei der Kundin fehlt.', 'True'),
 ]),

 dict(id='a3', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='mittel', titel='Eine Rampe planen', rechner=False, lernen='p3',
  auftrag=r'Eine Rampe soll höchstens \(6\,\%\) steigen. Das heisst: Höhe geteilt durch horizontale Länge ist höchstens \(0.06\).', teile=[
  t(r'Die Rampe überwindet \(42\text{ cm}\) Höhe. Wie lang muss sie horizontal mindestens sein?', r'mindestens \(700\text{ cm}\)', r'\(x\): horizontale Länge in cm.\[ \frac{42}{x} \leq 0.06 \]\(x\) ist eine Länge und damit positiv. Beim Multiplizieren bleibt das Zeichen stehen:\[ 42 \leq 0.06x \]\[ 700 \leq x \]Die Rampe ist mindestens \(700\text{ cm}\) lang, also \(7\) Meter.', '42/0.06', werte=dict(x='800')),
  t(r'Es sind nur \(550\text{ cm}\) Platz. Um wie viel muss der Vorplatz mindestens angehoben werden, damit die Rampe reicht?', r'mindestens \(9\text{ cm}\)', r'\(h\): Höhe in cm, die auf diese Länge möglich ist.\[ \frac{h}{550} \leq 0.06 \]\[ h \leq 33 \]Von den \(42\text{ cm}\) bleiben \(42 - 33 = 9\) übrig. So hoch muss der Vorplatz mindestens angehoben werden.', '42 - 0.06*550', werte=dict(h='30')),
 ]),

 dict(id='a4', kompetenz='2.1-2', stufe='anwendung', niveau='anspruchsvoll', titel='Puls beim Training', rechner=False, lernen='p7',
  auftrag=r'Eine Faustformel für den Trainingspuls lautet \(T = R + p(M - R)\). Dabei ist \(R\) der Ruhepuls, \(M\) der Maximalpuls (alles in Schlägen pro Minute) und \(p\) die Belastung zwischen \(0\) und \(1\).', teile=[
  t(r'Berechne \(T\) für \(R = 60\), \(M = 190\) und \(p = 0.7\).', r'\(T = 151\)', r'\[ T = 60 + 0.7 \cdot (190 - 60) \]\[ T = 60 + 91 = 151 \]Das sind \(151\) Schläge pro Minute.', '60 + 0.7*(190 - 60)', werte=dict(T='151', R='60', M='190', p='0.7'), terme=False),
  t(r'Löse die Formel nach \(p\) auf. Wie gross ist die Belastung bei \(R = 60\), \(M = 190\) und \(T = 138\)?', r'\(p = \frac{T - R}{M - R} = 0.6\)', r'\(R\) subtrahieren, dann durch die Klammer teilen. Sie ist nicht null, weil der Maximalpuls grösser ist als der Ruhepuls:\[ T - R = p(M - R) \]\[ p = \frac{T - R}{M - R} \]\[ p = \frac{138 - 60}{190 - 60} = \frac{78}{130} = 0.6 \]', '(138 - 60)/(190 - 60)', werte=dict(T='138', R='60', M='190', p='0.6'), terme=False),
  t(r'Löse die Formel nach \(R\) auf (für \(p \neq 1\)). Welcher Ruhepuls gehört zu \(T = 145\), \(M = 195\) und \(p = 0.6\)?', r'\(R = \frac{T - pM}{1 - p} = 70\)', r'\(R\) kommt zweimal vor. Zuerst ausmultiplizieren, dann \(R\) ausklammern:\[ T = R + pM - pR \]\[ T - pM = R(1 - p) \]\[ R = \frac{T - pM}{1 - p} \]Einsetzen: \(0.6 \cdot 195 = 117\)\[ R = \frac{145 - 117}{0.4} = 70 \]', '(145 - 0.6*195)/(1 - 0.6)', werte=dict(T='145', R='70', M='195', p='0.6'), terme=False),
 ]),

 dict(id='a5', kompetenz='2.1-1, 2.1-2', stufe='anwendung', niveau='anspruchsvoll', titel='Solarmodule in einer Reihe', rechner=False, lernen='p5',
  auftrag=r'Auf ein \(970\text{ cm}\) breites Dach kommen Solarmodule nebeneinander in eine Reihe. Zwischen zwei Modulen bleiben \(2\text{ cm}\) frei.', teile=[
  t(r'Ein Modul ist \(110\text{ cm}\) breit. Wie viele Module haben höchstens Platz?', r'höchstens \(8\) Module', r'\(n\): Anzahl Module. Zwischen ihnen liegen \(n - 1\) Lücken, eine weniger als Module:\[ 110n + 2(n - 1) \leq 970 \]\[ 112n - 2 \leq 970 \]\[ 112n \leq 972 \]\(8 \cdot 112 = 896\) ist klein genug, \(9 \cdot 112 = 1008\) ist zu viel. Es haben also höchstens \(8\) Module Platz.', 'max(n for n in range(1, 50) if 110*n + 2*(n - 1) <= 970)', werte=dict(n='8')),
  t(r'Neun gleich breite Module sollen die ganze Breite füllen. Wie breit ist ein Modul?', r'\(106\text{ cm}\)', r'\(x\): Breite eines Moduls in cm. Bei \(9\) Modulen sind es \(8\) Lücken:\[ 9x + 8 \cdot 2 = 970 \]\[ 9x = 954 \]\[ x = 106 \]Probe am Text: \(9 \cdot 106 + 16 = 970\)', "los('9*x+8*2', '970')[0]", werte=dict(x='106')),
  t(r'Allgemein füllen \(n\) Module der Breite \(x\) mit Lücken der Breite \(s\) die Dachbreite \(B = nx + (n - 1)s\). Löse nach \(n\) auf. Alle Grössen sind positiv.', r'\(n = \frac{B + s}{x + s}\)', r'\(n\) kommt zweimal vor. Zuerst ausmultiplizieren, dann \(n\) ausklammern:\[ B = nx + ns - s \]\[ B + s = n(x + s) \]\[ n = \frac{B + s}{x + s} \]Kontrolle mit b): \(\frac{970 + 2}{106 + 2} = \frac{972}{108} = 9\)', '(B + s)/(x + s)', werte=dict(n='(B + s)/(x + s)')),
 ]),
]
