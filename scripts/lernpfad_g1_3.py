r"""Lernpfad 1.3 Grundoperationen mit algebraischen Termen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und
verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 1.3 wiederholen.
Abgrenzung: Aufbau eines Terms, Einsetzen und Klammern setzen gehören zu 1.1, Brüche nur mit Zahlen zu 1.2, Potenzgesetze, Variablen
im Exponenten und Wurzeln zu 1.4, Gleichungen lösen zu 2.x. Ohne Polynomdivision und ohne Pascalsches Dreieck.
"""
import random
from math import gcd

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, figur, name, schrift, strecke, vieleck

SEITE = dict(datei='lernpfade/algebraische-terme.html', nr='1.3', titel='Grundoperationen mit algebraischen Termen', matrix='g1', nav='g1-3',
             lead='45 Aufgaben mit 155 Teilaufgaben, vom Zusammenfassen bis zu Doppelbrüchen und Formeln aus Alltag und Technik. Zu jeder '
                  'Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Mit negativen Zahlen und mit Brüchen rechnen, Potenzen als Produkt lesen, zum Beispiel \((-4) \cdot (-3) = 12\), '
                       r'\(\frac{3}{4} - \frac{1}{6} = \frac{7}{12}\) und \(x^2 \cdot x = x^3\).',
             vorlink=[('Themenseite Zahlen und Grundoperationen', 'grundlagen/g1-2-zahlen-grundoperationen.html'),
                      ('Themenseite Grundlagen', 'grundlagen/g1-1-grundlagen.html')],
             kurz=['Terme umformen', 'Faktorisieren'],
             anwendung='Hier stecken die Terme in Preisen, Plänen und Formeln. Die einfachere Form zeigt oft etwas, das man vorher nicht sieht.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[160, 55], vertiefung=[25, 20], zusatz=[20, 0], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '1.3-1'): 87, ('kern', '1.3-2'): 35, ('vertiefung', '1.3-1'): 8, ('vertiefung', '1.3-2'): 6,
          ('zusatz', '1.3-1'): 6, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/terme-strukturen.html#thema={n}') for n in range(3, 11)}
U, F = '1.3-1', '1.3-2'
DOPPEL = 'p10'               # Thema der Aufgaben mit Doppelbrüchen
G = '(p/2 - 2/p)/(1 + 2/p)'  # der gegebene Term der Aufgabe «Verschiedene Gesichter»


# ── Hilfen für pruefung: Sie rechnen mit den Termen der Aufgabe, nicht mit dem Resultat ──────────
def gleichwert(a, b):
    """Haben zwei Terme an zufälligen Stellen denselben Wert?"""
    zufall = random.Random(5)
    for _ in range(30):
        env = {n: zufall.uniform(0.3, 9) for n in 'abpx'}
        x, y = eval(a, {}, env), eval(b, {}, env)
        if abs(x - y) > 1e-9 * max(1, abs(x), abs(y)):
            return False
    return True


def gw(a, b):
    return 'gleichwertig' if gleichwert(a, b) else 'nicht gleichwertig'


def zeile(*terme):
    """Die erste Zeile, deren Term nicht mehr denselben Wert hat wie die Zeile davor."""
    return next((f'Zeile {n}' for n, (a, b) in enumerate(zip(terme, terme[1:]), 1) if not gleichwert(a, b)), 'kein Fehler')


WEGE = ['Ausklammern', 'erste binomische Formel', 'dritte binomische Formel', 'Zweiklammersatz', 'lässt sich nicht zerlegen']


def weg(a, b, c):
    """Der erste Schritt beim Zerlegen von ax² + bx + c mit ganzen Zahlen."""
    d = b * b - 4 * a * c
    return WEGE[0 if gcd(a, b, c) > 1 else 4 if d < 0 else 2 if b == 0 else 1 if d == 0 else 3]


HILFEN = dict(gw=gw, zeile=zeile, weg=weg)


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def rechteck(x, y, b, h, fuellung, farbe=BLAU, dicke=2):
    return vieleck([(x, y), (x + b, y), (x + b, y + h), (x, y + h)], farbe, dicke, fuellung)


def felder():
    """Rechteck aus vier Feldern: Seiten 3x + 2 und 2x + 5, gezeichnet für x = 2 im Massstab 20. Bekannt sind 3x und drei Felder."""
    m, x, x0, y0 = 20, 2, 60, 16
    b1, b2, h1, h2 = 2 * x * m, 5 * m, 3 * x * m, 2 * m
    return figur('Ein Rechteck ist durch eine vertikale und eine horizontale Linie in vier Felder geteilt. Die obere Zeile ist 3x hoch. Die Flächeninhalte: '
                 'oben links 6x hoch 2, oben rechts 15x, unten links 4x, unten rechts steht ein Fragezeichen.', 260, 202,
                 rechteck(x0, y0, b1, h1, '#dce8f5'), rechteck(x0 + b1, y0, b2, h1, '#eef4fa'), rechteck(x0, y0 + h1, b1, h2, '#eef4fa'),
                 rechteck(x0 + b1, y0 + h1, b2, h2, '#fff'),
                 name(x0 - 22, y0 + h1 / 2 + 5, '3x', ORANGE, 18), name(x0 + b1 / 2, y0 + h1 / 2 + 6, '6x', SCHWARZ, 18, hoch='2'),
                 name(x0 + b1 + b2 / 2, y0 + h1 / 2 + 6, '15x', SCHWARZ, 18), name(x0 + b1 / 2, y0 + h1 + h2 / 2 + 6, '4x', SCHWARZ, 18),
                 schrift(x0 + b1 + b2 / 2, y0 + h1 + h2 / 2 + 6, '?', SCHWARZ, 18), schrift(x0 + (b1 + b2) / 2, 193, 'Inhalte der Felder', GRAU, 13))


def umbau():
    """Quadratischer Raum mit der Seite a (gezeichnet a = 8), neu 3 m länger und 2 m schmaler, Massstab 19."""
    m, a, x0, y0 = 19, 8, 44, 34
    s, lang, schmal = a * m, (a + 3) * m, (a - 2) * m
    mass = lambda x1, y1, x2, y2: strecke(x1, y1, x2, y2, SCHWARZ, 1.2)
    return figur('Grundriss: Der alte Raum ist ein Quadrat mit der Seite a, gestrichelt gezeichnet. Der neue Raum ist ein Rechteck. Es reicht rechts 3 Meter über das '
                 'Quadrat hinaus und endet unten 2 Meter vor dem Rand des Quadrats.', 300, 226,
                 rechteck(x0, y0, lang, schmal, '#dce8f5'),
                 *[strecke(p, q, r, u, ORANGE, 2, '7 5') for p, q, r, u in ((x0, y0 + schmal, x0, y0 + s), (x0, y0 + s, x0 + s, y0 + s), (x0 + s, y0 + s, x0 + s, y0))],
                 mass(x0, y0 - 10, x0 + s, y0 - 10), mass(x0 + s, y0 - 10, x0 + lang, y0 - 10),
                 *[mass(x, y0 - 14, x, y0 - 6) for x in (x0, x0 + s, x0 + lang)],
                 mass(x0 - 10, y0, x0 - 10, y0 + s), *[mass(x0 - 14, y, x0 - 6, y) for y in (y0, y0 + s)],
                 mass(x0 + s + 10, y0 + schmal, x0 + s + 10, y0 + s), *[mass(x0 + s + 6, y, x0 + s + 14, y) for y in (y0 + schmal, y0 + s)],
                 name(x0 + s / 2, y0 - 15, 'a', SCHWARZ, 17), schrift(x0 + s + 1.5 * m, y0 - 16, '3 m', SCHWARZ, 14),
                 name(x0 - 24, y0 + s / 2 + 5, 'a', SCHWARZ, 17), schrift(x0 + s + 18, y0 + schmal + m + 5, '2 m', SCHWARZ, 14, 'start'),
                 schrift(x0 + 3.6 * m, y0 + 3 * m + 5, 'neu', BLAU, 15), schrift(x0 + 3.6 * m, y0 + s + 18, 'gestrichelt: alt', ORANGE, 13))


AUFGABEN = [

 # ══ 1.3-1 Terme umformen: Kern (23 Aufgaben, 87 Teile) ════════════════════════════════════════════
 dict(id='k1', kompetenz=U, stufe='kern', titel='Kürzer schreiben', rechner=False, lernen='p3',
  auftrag='Fasse so weit wie möglich zusammen.', teile=[
  t(r'\(7u - 4v - 9u + 6v\)', r'\(-2u + 2v\)', r'Gleichartig sind Glieder mit demselben Variablenteil. Nur ihre Koeffizienten werden verrechnet:\[ (7 - 9)u + (-4 + 6)v = -2u + 2v \]', '7*u - 4*v - 9*u + 6*v'),
  t(r'\(4k^2 + 3k + k^3 - 6k^2 - 8k\)', r'\(k^3 - 2k^2 - 5k\)', r'\(k\), \(k^2\) und \(k^3\) sind nicht gleichartig. Ordnen und je für sich verrechnen:\[ k^3 + (4 - 6)k^2 + (3 - 8)k \]\[ = k^3 - 2k^2 - 5k \]', '4*k**2 + 3*k + k**3 - 6*k**2 - 8*k'),
  t(r'\(3rs^2 - 5r^2s + 2s^2r + r^2s\)', r'\(5rs^2 - 4r^2s\)', r'Bei einem Produkt ist die Reihenfolge der Faktoren egal: \(s^2r = rs^2\). Dagegen sind \(rs^2\) und \(r^2s\) verschieden.\[ (3 + 2)rs^2 + (-5 + 1)r^2s \]\[ = 5rs^2 - 4r^2s \]', '3*r*s**2 - 5*r**2*s + 2*s**2*r + r**2*s'),
  t(r'\(\frac{2}{3}p - \frac{3}{4}q - \frac{1}{6}p + \frac{1}{2}q\)', r'\(\frac{1}{2}p - \frac{1}{4}q\)', r'Die Koeffizienten je auf den gleichen Nenner bringen:\[ \left(\frac{4}{6} - \frac{1}{6}\right)p + \left(-\frac{3}{4} + \frac{2}{4}\right)q \]\[ = \frac{1}{2}p - \frac{1}{4}q \]', '2/3*p - 3/4*q - 1/6*p + 1/2*q'),
 ]),

 dict(id='k2', kompetenz=U, stufe='kern', titel='Klammern in Klammern', rechner=False, lernen='p4', lang=True,
  auftrag='Schreib ohne Klammern und fasse so weit wie möglich zusammen.', teile=[
  t(r'\(8c - (3c - (d - 6c))\)', r'\(d - c\)', r'Von innen nach aussen:\[ 8c - (3c - d + 6c) \]\[ = 8c - (9c - d) \]\[ = 8c - 9c + d = d - c \]', '8*c - (3*c - (d - 6*c))'),
  t(r'\(5(2r - s) - (3r - 2(s - 4r) - (s + 1))\)', r'\(-r - 2s + 1\)', r'Zuerst die grosse Klammer für sich:\[ 3r - 2s + 8r - s - 1 = 11r - 3s - 1 \]Dann alles zusammen:\[ 10r - 5s - (11r - 3s - 1) \]\[ = 10r - 5s - 11r + 3s + 1 \]\[ = -r - 2s + 1 \]',
    '5*(2*r - s) - (3*r - 2*(s - 4*r) - (s + 1))'),
  t(r'\(y(y + 5) - 2(3 - y(4 - y))\)', r'\(-y^2 + 13y - 6\)', r'Innere Klammer auflösen, dabei wird aus \(-y \cdot (-y)\) das Glied \(+y^2\):\[ y^2 + 5y - 2(3 - 4y + y^2) \]Der Faktor \(-2\) gilt für alle drei Glieder:\[ y^2 + 5y - 6 + 8y - 2y^2 \]\[ = -y^2 + 13y - 6 \]', 'y*(y + 5) - 2*(3 - y*(4 - y))'),
 ]),

 dict(id='k3', kompetenz=U, stufe='kern', titel='Aus Produkten werden Summen', rechner=False, lernen='p4', lang=True,
  auftrag='Multipliziere aus und fasse zusammen.', teile=[
  t(r'\(-uv(3u - v^2 + 2)\)', r'\(-3u^2v + uv^3 - 2uv\)', r'\(-uv\) mit jedem der drei Glieder multiplizieren. Minus mal minus gibt plus:\[ -3u^2v + uv^3 - 2uv \]', '-u*v*(3*u - v**2 + 2)'),
  t(r'\(5n(n - 3) - 2(n^2 - 7n + 4)\)', r'\(3n^2 - n - 8\)', r'\[ 5n^2 - 15n - 2n^2 + 14n - 8 \]\[ = 3n^2 - n - 8 \]Achte auf \(-2 \cdot (-7n) = +14n\).', '5*n*(n - 3) - 2*(n**2 - 7*n + 4)'),
  t(r'\((x + 9)(x - 7)\)', r'\(x^2 + 2x - 63\)', r'Jedes Glied der ersten Klammer mit jedem der zweiten:\[ x^2 - 7x + 9x - 63 = x^2 + 2x - 63 \]', '(x + 9)*(x - 7)'),
  t(r'\((4a - 3)(2 - 5a)\)', r'\(-20a^2 + 23a - 6\)', r'Vier Produkte, je mit Vorzeichen:\[ 8a - 20a^2 - 6 + 15a \]\[ = -20a^2 + 23a - 6 \]', '(4*a - 3)*(2 - 5*a)'),
  t(r'\((3m + n)(m - 2n + 4)\)', r'\(3m^2 - 5mn - 2n^2 + 12m + 4n\)', r'Zwei mal drei Glieder geben sechs Produkte:\[ 3m^2 - 6mn + 12m + mn - 2n^2 + 4n \]Gleichartig sind nur \(-6mn\) und \(mn\):\[ 3m^2 - 5mn - 2n^2 + 12m + 4n \]', '(3*m + n)*(m - 2*n + 4)'),
 ]),

 dict(id='k4', kompetenz=U, stufe='kern', titel='Vorzeichen im Blick', rechner=False, lernen='p4', lang=True,
  auftrag='Multipliziere aus und fasse zusammen.', teile=[
  t(r'\((y - 4)(y + 7) - (y + 2)(y - 1)\)', r'\(2y - 26\)', r'Das zweite Produkt zuerst in einer Klammer lassen, das Minus gilt für das ganze Produkt:\[ y^2 + 3y - 28 - (y^2 + y - 2) \]\[ = y^2 + 3y - 28 - y^2 - y + 2 \]\[ = 2y - 26 \]', '(y - 4)*(y + 7) - (y + 2)*(y - 1)'),
  t(r'\(10 - 3(k - 2)(2k + 1)\)', r'\(-6k^2 + 9k + 16\)', r'Punkt vor Strich: Zuerst das Produkt der Klammern, dann mal \(-3\), zuletzt die \(10\).\[ 10 - 3(2k^2 - 3k - 2) \]\[ = 10 - 6k^2 + 9k + 6 \]\[ = -6k^2 + 9k + 16 \]', '10 - 3*(k - 2)*(2*k + 1)'),
  t(r'\(-2x(x + 3)(x - 6)\)', r'\(-2x^3 + 6x^2 + 36x\)', r'Bei drei Faktoren zuerst zwei multiplizieren, zum Beispiel die Klammern:\[ -2x(x^2 - 3x - 18) \]\[ = -2x^3 + 6x^2 + 36x \]Falsch wäre es, \(-2x\) in beide Klammern hineinzumultiplizieren.', '-2*x*(x + 3)*(x - 6)'),
  t(r'\(3a(b - 2)(a + 4)\)', r'\(3a^2b - 6a^2 + 12ab - 24a\)', r'Zuerst die beiden Klammern, dann den Faktor \(3a\):\[ 3a(ab + 4b - 2a - 8) \]\[ = 3a^2b + 12ab - 6a^2 - 24a \]Kein Glied ist zu einem anderen gleichartig.', '3*a*(b - 2)*(a + 4)'),
 ]),

 dict(id='k5', kompetenz=U, stufe='kern', titel='Vier Felder', rechner=False, lernen='p4', bild=felder(),
  auftrag='Ein Rechteck ist in vier Felder geteilt. In drei Feldern steht der Flächeninhalt, die obere Zeile ist \\(3x\\) hoch.', teile=[
  t('Wie lang sind die beiden Seiten des ganzen Rechtecks?', r'\(3x + 2\) und \(2x + 5\)',
    r'Das Feld oben links hat den Inhalt \(6x^2\) und die Höhe \(3x\). Seine Breite ist \(\frac{6x^2}{3x} = 2x\).<br>Oben rechts: \(\frac{15x}{3x} = 5\).<br>Unten links ist die Breite auch \(2x\), die Höhe ist \(\frac{4x}{2x} = 2\).<br>'
    r'Das ganze Rechteck ist \(3x + 2\) hoch und \(2x + 5\) breit.', '(3*x + 4*x/(6*x**2/(3*x)), 6*x**2/(3*x) + 15*x/(3*x))'),
  t('Gib den Inhalt des ganzen Rechtecks als möglichst einfache Summe an.', r'\(6x^2 + 19x + 10\)',
    r'Das Feld mit dem Fragezeichen ist \(2\) hoch und \(5\) breit, sein Inhalt ist \(10\). Alle vier Felder zusammen:\[ 6x^2 + 15x + 4x + 10 = 6x^2 + 19x + 10 \]Das ist zugleich das Produkt der Seiten:\[ (3x + 2)(2x + 5) = 6x^2 + 19x + 10 \]',
    '(3*x + 4*x/(6*x**2/(3*x)))*(6*x**2/(3*x) + 15*x/(3*x))'),
 ]),

 dict(id='k6', kompetenz=U, stufe='kern', titel='Auf kurzem Weg', rechner=False, lernen='p5',
  auftrag='Schreib ohne Klammern.', teile=[
  t(r'\((y + 11)^2\)', r'\(y^2 + 22y + 121\)', r'Erste binomische Formel, das doppelte Produkt ist \(2 \cdot y \cdot 11 = 22y\):\[ y^2 + 22y + 121 \]', '(y + 11)**2'),
  t(r'\((3a - 7b)^2\)', r'\(9a^2 - 42ab + 49b^2\)', r'Zweite binomische Formel. Quadriert wird der ganze Term \(3a\), also \((3a)^2 = 9a^2\). Das doppelte Produkt ist \(2 \cdot 3a \cdot 7b = 42ab\).\[ 9a^2 - 42ab + 49b^2 \]', '(3*a - 7*b)**2'),
  t(r'\((5 + t^2)(t^2 - 5)\)', r'\(t^4 - 25\)', r'Mit vertauschten Summanden steht die dritte binomische Formel da:\[ (t^2 + 5)(t^2 - 5) = (t^2)^2 - 5^2 = t^4 - 25 \]', '(5 + t**2)*(t**2 - 5)'),
  t(r'\((-4m - n)^2\)', r'\(16m^2 + 8mn + n^2\)', r'Das Minus ausklammern: \(-4m - n = -(4m + n)\). Beim Quadrieren fällt es weg:\[ (4m + n)^2 = 16m^2 + 8mn + n^2 \]', '(-4*m - n)**2'),
  t(r'\(\left(\frac{x}{2} - \frac{3}{x}\right)^2\) für \(x \neq 0\)', r'\(\frac{x^2}{4} - 3 + \frac{9}{x^2}\)', r'Im doppelten Produkt kürzt sich \(x\) weg: \(2 \cdot \frac{x}{2} \cdot \frac{3}{x} = 3\). Die Quadrate sind \(\left(\frac{x}{2}\right)^2 = \frac{x^2}{4}\) und \(\left(\frac{3}{x}\right)^2 = \frac{9}{x^2}\).\[ \frac{x^2}{4} - 3 + \frac{9}{x^2} \]', '(x/2 - 3/x)**2'),
 ]),

 dict(id='k7', kompetenz=U, stufe='kern', titel='Was gehört in die Lücke?', rechner=False, lernen='p5', lang=True,
  auftrag=r'Ergänze einen möglichst einfachen Term, damit die Gleichung für alle Werte der Variablen stimmt.', teile=[
  t(r'\((4a + \square)^2 = 16a^2 + 40ab + 25b^2\)', r'\(5b\)', r'Das letzte Glied ist das Quadrat der Lücke: \(25b^2 = (5b)^2\). Kontrolle mit dem doppelten Produkt: \(2 \cdot 4a \cdot 5b = 40ab\)', '(40*a*b)/(2*4*a)'),
  t(r'\((\square - 4)^2 = 9c^2 - 24c + 16\)', r'\(3c\)', r'Das erste Glied ist das Quadrat der Lücke: \(9c^2 = (3c)^2\). Kontrolle mit dem doppelten Produkt: \(2 \cdot 3c \cdot 4 = 24c\)', '24*c/(2*4)'),
  t(r'\((7 - y)(\square) = 49 - y^2\)', r'\(7 + y\)', r'Rechts steht eine Differenz von zwei Quadraten, \(7^2 - y^2\). Sie entsteht aus Differenz mal Summe:\[ (7 - y)(7 + y) = 49 - y^2 \]', '(49 - y**2)/(7 - y)'),
 ]),

 dict(id='k8', kompetenz=U, stufe='kern', titel='Quadrate und mehr', rechner=False, lernen='p5', lang=True,
  auftrag='Multipliziere aus und fasse zusammen.', teile=[
  t(r'\((x + 6)^2 - (x - 1)^2\)', r'\(14x + 35\)', r'Das zweite Quadrat in eine Klammer setzen, das Minus gilt für alle drei Glieder:\[ x^2 + 12x + 36 - (x^2 - 2x + 1) \]\[ = x^2 + 12x + 36 - x^2 + 2x - 1 \]\[ = 14x + 35 \]', '(x + 6)**2 - (x - 1)**2'),
  t(r'\(-x(2x + 3)^2\)', r'\(-4x^3 - 12x^2 - 9x\)', r'Die Potenz kommt vor dem Produkt, also zuerst quadrieren:\[ -x(4x^2 + 12x + 9) \]\[ = -4x^3 - 12x^2 - 9x \]', '-x*(2*x + 3)**2'),
  t(r'\((2p - q)^2 - (p + 3q)(p - 3q)\)', r'\(3p^2 - 4pq + 10q^2\)', r'Zweite und dritte binomische Formel:\[ 4p^2 - 4pq + q^2 - (p^2 - 9q^2) \]\[ = 4p^2 - 4pq + q^2 - p^2 + 9q^2 \]\[ = 3p^2 - 4pq + 10q^2 \]', '(2*p - q)**2 - (p + 3*q)*(p - 3*q)'),
 ]),

 dict(id='k9', kompetenz=U, stufe='kern', titel='Erlaubt oder nicht?', rechner=False, lernen='p7',
  auftrag='Richtig oder falsch? Gemeint ist: für alle positiven Werte der Variablen. Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\displaystyle \frac{6a}{6a + b} = \frac{1}{1 + b}\)', 'Falsch', r'Im Nenner ist \(6a\) ein Summand, kein Faktor. Kürzen geht hier nicht.<br>Gegenbeispiel: Mit \(a = 1\) und \(b = 6\) steht links \(\frac{6}{12} = \frac{1}{2}\), rechts \(\frac{1}{7}\).', 'gleich(6*a/(6*a + b), 1/(1 + b))'),
  t(r'\(\displaystyle \frac{6a + b}{6a} = 1 + \frac{b}{6a}\)', 'Richtig', r'Eine Summe im Zähler darf man auf zwei Brüche verteilen:\[ \frac{6a}{6a} + \frac{b}{6a} = 1 + \frac{b}{6a} \]', 'gleich((6*a + b)/(6*a), 1 + b/(6*a))'),
  t(r'\(\displaystyle \frac{x}{3} + \frac{x}{5} = \frac{2x}{8}\)', 'Falsch', r'Nenner addiert man nicht. Der Hauptnenner ist \(15\):\[ \frac{5x}{15} + \frac{3x}{15} = \frac{8x}{15} \]Mit \(x = 15\) gibt das \(8\), der Term rechts dagegen \(3.75\).', 'gleich(x/3 + x/5, 2*x/8)'),
  t(r'\(\displaystyle \left(\frac{x}{4}\right)^2 = \frac{x^2}{4}\)', 'Falsch', r'Das Quadrat gilt für Zähler und Nenner:\[ \frac{x}{4} \cdot \frac{x}{4} = \frac{x^2}{16} \]Mit \(x = 4\) steht links \(1\), rechts \(4\).', 'gleich((x/4)**2, x**2/4)'),
  t(r'\(\displaystyle -\frac{a - 3}{b} = \frac{3 - a}{b}\)', 'Richtig', r'Der Bruchstrich wirkt wie eine Klammer, das Minus gilt für den ganzen Zähler:\[ \frac{-(a - 3)}{b} = \frac{-a + 3}{b} = \frac{3 - a}{b} \]', 'gleich(-(a - 3)/b, (3 - a)/b)'),
 ]),

 dict(id='k10', kompetenz=U, stufe='kern', titel='Zeile für Zeile', rechner=False, lernen='p8',
  auftrag='Jemand vereinfacht den Term. In welcher Zeile steckt zum ersten Mal ein Fehler? Alle Nenner sind ungleich null.',
  auswahl=['Zeile 1', 'Zeile 2', 'Zeile 3', 'kein Fehler'], teile=[
  t(r'Term: \((x - 3)^2 - (x + 2)(x - 2)\)<br>Zeile 1: \(x^2 - 6x + 9 - (x^2 - 4)\)<br>Zeile 2: \(x^2 - 6x + 9 - x^2 - 4\)<br>Zeile 3: \(-6x + 5\)', 'Zeile 2',
    r'Das Minus vor der Klammer gilt auch für \(-4\). Richtig ist:\[ x^2 - 6x + 9 - x^2 + 4 = -6x + 13 \]', "zeile('(x - 3)**2 - (x + 2)*(x - 2)', 'x**2 - 6*x + 9 - (x**2 - 4)', 'x**2 - 6*x + 9 - x**2 - 4', '-6*x + 5')"),
  t(r'Term: \(3(a - 2)^2\)<br>Zeile 1: \((3a - 6)^2\)<br>Zeile 2: \(9a^2 - 36a + 36\)', 'Zeile 1',
    r'Der Faktor \(3\) steht nicht im Quadrat. Zuerst quadrieren, dann mit \(3\) multiplizieren:\[ 3(a^2 - 4a + 4) = 3a^2 - 12a + 12 \]', "zeile('3*(a - 2)**2', '(3*a - 6)**2', '9*a**2 - 36*a + 36')"),
  t(r'Term: \(\frac{4}{x} - \frac{x - 1}{2x}\)<br>Zeile 1: \(\frac{8}{2x} - \frac{x - 1}{2x}\)<br>Zeile 2: \(\frac{8 - x + 1}{2x}\)<br>Zeile 3: \(\frac{9 - x}{2x}\)', 'kein Fehler',
    r'Der erste Bruch ist mit \(2\) erweitert. Beim Zusammenschreiben gilt das Minus für den ganzen Zähler:\[ 8 - (x - 1) = 8 - x + 1 = 9 - x \]', "zeile('4/x - (x - 1)/(2*x)', '8/(2*x) - (x - 1)/(2*x)', '(8 - x + 1)/(2*x)', '(9 - x)/(2*x)')"),
  t(r'Term: \(\frac{x^2 - 4x}{x^2 - 16}\)<br>Zeile 1: \(\frac{x(x - 4)}{(x + 4)(x - 4)}\)<br>Zeile 2: \(\frac{x}{x + 4}\)<br>Zeile 3: \(\frac{1}{4}\)', 'Zeile 3',
    r'Bis Zeile 2 stimmt alles. Dort ist \(x\) im Nenner ein Summand und lässt sich nicht kürzen. Der Term \(\frac{x}{x + 4}\) ist fertig.', "zeile('(x**2 - 4*x)/(x**2 - 16)', 'x*(x - 4)/((x + 4)*(x - 4))', 'x/(x + 4)', '1/4 + 0*x')"),
 ]),

 dict(id='k11', kompetenz=U, stufe='kern', titel='Gleich oder fast gleich?', rechner=False, lernen='p7',
  auftrag=r'Gegeben ist der Bruchterm \(\displaystyle T(x) = \frac{x^2 - 16}{2x - 8}\).', werte=dict(T='lambda x: (x**2 - 16)/(2*x - 8)'), teile=[
  t(r'Berechne \(T(6)\) und \(T(-4)\). Warum gibt es \(T(4)\) nicht?', r'\(T(6) = 5\) und \(T(-4) = 0\). \(T(4)\) gibt es nicht, weil der Nenner dort null wäre.',
    r'\[ T(6) = \frac{36 - 16}{12 - 8} = \frac{20}{4} = 5 \]\[ T(-4) = \frac{16 - 16}{-8 - 8} = \frac{0}{-16} = 0 \]Null im Zähler ist erlaubt. Für \(4\) ist der Nenner \(2 \cdot 4 - 8 = 0\), und durch null kann man nicht teilen.',
    "((6**2 - 16)/(2*6 - 8), ((-4)**2 - 16)/(2*(-4) - 8), None, undefiniert('(4**2 - 16)/(2*4 - 8)'))", terme=False),
  t(r'Kürze \(T(x)\) so weit wie möglich.', r'\(\displaystyle \frac{x + 4}{2}\)', r'Zähler und Nenner faktorisieren, dann den Faktor \(x - 4\) kürzen:\[ \frac{(x + 4)(x - 4)}{2(x - 4)} = \frac{x + 4}{2} \]', '(x**2 - 16)/(2*x - 8)'),
  t(r'Für welche Zahl kann man den gekürzten Term berechnen, \(T(x)\) aber nicht? Welchen Wert hat der gekürzte Term dort?', r'Für \(4\), der gekürzte Term hat dort den Wert \(4\).',
    r'\(T(x)\) ist nur für \(4\) nicht definiert. Der gekürzte Term hat dort den Wert \(\frac{4 + 4}{2} = 4\).<br>Für alle anderen Zahlen sind beide Terme gleich. Darum bestimmt man die Definitionsmenge vor dem Kürzen: \(D = \mathbb{R} \setminus \{4\}\).',
    "(8/2, (8/2 + 4)/2, undefiniert('1/(2*4 - 8)'))", terme=False),
 ]),

 dict(id='k12', kompetenz=U, stufe='kern', titel='Einfacher schreiben', rechner=False, lernen='p7',
  auftrag='Kürze so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{18a^2b}{24ab^3}\)', r'\(\frac{3a}{4b^2}\)', r'Zähler und Nenner sind Produkte. Kürzen mit \(6ab\):\[ \frac{6ab \cdot 3a}{6ab \cdot 4b^2} = \frac{3a}{4b^2} \]', '18*a**2*b/(24*a*b**3)'),
  t(r'\(\displaystyle \frac{6x - 15}{9}\)', r'\(\frac{2x - 5}{3}\)', r'Zuerst im Zähler den Faktor \(3\) ausklammern:\[ \frac{3(2x - 5)}{9} = \frac{2x - 5}{3} \]', '(6*x - 15)/9'),
  t(r'\(\displaystyle \frac{4k^2 + 10k}{2k}\)', r'\(2k + 5\)', r'\[ \frac{2k(2k + 5)}{2k} = 2k + 5 \]Der Nenner teilt beide Glieder, nicht nur das erste.', '(4*k**2 + 10*k)/(2*k)'),
  t(r'\(\displaystyle \frac{ab - 3a}{5b - 15}\)', r'\(\frac{a}{5}\)', r'Oben \(a\) ausklammern, unten \(5\). In beiden steckt dieselbe Klammer:\[ \frac{a(b - 3)}{5(b - 3)} = \frac{a}{5} \]', '(a*b - 3*a)/(5*b - 15)'),
 ]),

 dict(id='k13', kompetenz=U, stufe='kern', titel='Mit Definitionsmenge', rechner=False, lernen='p7', lang=True,
  auftrag=r'Kürze so weit wie möglich und gib die Definitionsmenge \(D\) des ursprünglichen Terms an.', teile=[
  t(r'\(\displaystyle \frac{x^2 - 36}{3x + 18}\)', r'\(\displaystyle \frac{x - 6}{3}\), \(D = \mathbb{R} \setminus \{-6\}\)', r'Oben die dritte binomische Formel, unten \(3\) ausklammern:\[ \frac{(x + 6)(x - 6)}{3(x + 6)} \]\[ = \frac{x - 6}{3} \]Der ursprüngliche Nenner \(3(x + 6)\) ist null für \(-6\).', "((x**2 - 36)/(3*x + 18), bereich('3*x + 18 != 0'))"),
  t(r'\(\displaystyle \frac{x^2 - 10x + 25}{x^2 - 5x}\)', r'\(\displaystyle \frac{x - 5}{x}\), \(D = \mathbb{R} \setminus \{0; 5\}\)', r'Oben die zweite binomische Formel, unten \(x\) ausklammern:\[ \frac{(x - 5)^2}{x(x - 5)} \]\[ = \frac{x - 5}{x} \]Der ursprüngliche Nenner \(x(x - 5)\) ist null, wenn einer der Faktoren null ist: für \(0\) und \(5\).', "((x**2 - 10*x + 25)/(x**2 - 5*x), bereich('x**2 - 5*x != 0'))"),
  t(r'\(\displaystyle \frac{x^2 + 2x - 24}{x^2 - x - 12}\)', r'\(\displaystyle \frac{x + 6}{x + 3}\), \(D = \mathbb{R} \setminus \{-3; 4\}\)',
    r'Zweimal der Zweiklammersatz. Oben: Produkt \(-24\) und Summe \(2\), das sind \(6\) und \(-4\). Unten: Produkt \(-12\) und Summe \(-1\), das sind \(3\) und \(-4\).\[ \frac{(x + 6)(x - 4)}{(x + 3)(x - 4)} \]\[ = \frac{x + 6}{x + 3} \]Der ursprüngliche Nenner ist null für \(-3\) und \(4\).',
    "((x**2 + 2*x - 24)/(x**2 - x - 12), bereich('x**2 - x - 12 != 0'))"),
  t(r'\(\displaystyle \frac{2x - 14}{49 - x^2}\)', r'\(\displaystyle -\frac{2}{x + 7}\), \(D = \mathbb{R} \setminus \{-7; 7\}\)', r'Faktorisieren:\[ \frac{2(x - 7)}{(7 + x)(7 - x)} \]\(x - 7\) und \(7 - x\) sind Gegenzahlen, \(x - 7 = -(7 - x)\):\[ \frac{-2(7 - x)}{(7 + x)(7 - x)} \]\[ = -\frac{2}{x + 7} \]Der ursprüngliche Nenner ist null für \(-7\) und \(7\).', "((2*x - 14)/(49 - x**2), bereich('49 - x**2 != 0'))"),
 ]),

 dict(id='k14', kompetenz=U, stufe='kern', titel='Zwei Variablen im Bruch', rechner=False, lernen='p7',
  auftrag='Kürze so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{5r - 5s}{s - r}\)', r'\(-5\)', r'\(s - r\) ist die Gegenzahl von \(r - s\):\[ \frac{5(r - s)}{-(r - s)} = -5 \]', '(5*r - 5*s)/(s - r)'),
  t(r'\(\displaystyle \frac{a^2 - 4b^2}{a^2 + 4ab + 4b^2}\)', r'\(\frac{a - 2b}{a + 2b}\)', r'Oben die dritte, unten die erste binomische Formel:\[ \frac{(a + 2b)(a - 2b)}{(a + 2b)^2} = \frac{a - 2b}{a + 2b} \]Hier ist Schluss: \(a\) und \(2b\) sind Summanden.', '(a**2 - 4*b**2)/(a**2 + 4*a*b + 4*b**2)'),
  t(r'\(\displaystyle \frac{uv + 3u - 2v - 6}{u^2 - 4}\)', r'\(\frac{v + 3}{u + 2}\)', r'Im Zähler je zwei Glieder zusammennehmen:\[ u(v + 3) - 2(v + 3) = (v + 3)(u - 2) \]Dann kürzen:\[ \frac{(v + 3)(u - 2)}{(u + 2)(u - 2)} = \frac{v + 3}{u + 2} \]', '(u*v + 3*u - 2*v - 6)/(u**2 - 4)', terme=False),
 ]),

 dict(id='k15', kompetenz=U, stufe='kern', titel='Punktrechnung mit Brüchen', rechner=False, lernen='p7',
  auftrag='Vereinfache so weit wie möglich. Alle Nenner und Divisoren sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{6a^2}{5b} \cdot \frac{15b^3}{4a}\)', r'\(\frac{9ab^2}{2}\)', r'Zähler mal Zähler, Nenner mal Nenner, dann mit \(10ab\) kürzen:\[ \frac{90a^2b^3}{20ab} = \frac{9ab^2}{2} \]', '6*a**2/(5*b)*15*b**3/(4*a)'),
  t(r'\(\displaystyle \frac{8c^2}{c - 3} : (4c)\)', r'\(\frac{2c}{c - 3}\)', r'Teilen durch \(4c\) heisst mal \(\frac{1}{4c}\):\[ \frac{8c^2}{(c - 3) \cdot 4c} = \frac{2c}{c - 3} \]', '8*c**2/(c - 3)/(4*c)'),
  t(r'\(\displaystyle \frac{x^2 + 6x}{x^2 - 9} \cdot \frac{x - 3}{2x}\)', r'\(\frac{x + 6}{2(x + 3)}\)', r'Zuerst faktorisieren, nicht ausmultiplizieren:\[ \frac{x(x + 6)(x - 3)}{(x + 3)(x - 3) \cdot 2x} \]Kürzen mit \(x\) und mit \(x - 3\):\[ \frac{x + 6}{2(x + 3)} \]', '(x**2 + 6*x)/(x**2 - 9)*(x - 3)/(2*x)'),
  t(r'\(\displaystyle \frac{y^2 - 5y - 14}{3y + 12} : \frac{y^2 - 4}{y + 4}\)', r'\(\frac{y - 7}{3(y - 2)}\)', r'Mit dem Kehrwert multiplizieren und alles faktorisieren:\[ \frac{(y - 7)(y + 2)}{3(y + 4)} \cdot \frac{y + 4}{(y + 2)(y - 2)} \]Kürzen mit \(y + 2\) und mit \(y + 4\):\[ \frac{y - 7}{3(y - 2)} \]', '(y**2 - 5*y - 14)/(3*y + 12) / ((y**2 - 4)/(y + 4))'),
 ]),

 dict(id='k16', kompetenz=U, stufe='kern', titel='Passende Nenner', rechner=False, lernen='p9', lang=True,
  auftrag='In a) und b): Welcher Term gehört in die Lücke? In c) und d): Bestimme den Hauptnenner, also den einfachsten gemeinsamen Nenner. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{x + 1}{x - 5} = \frac{\square}{(x - 5)(x + 3)}\)', r'\(x^2 + 4x + 3\)', r'Der Nenner wurde mit \(x + 3\) erweitert, also auch der Zähler:\[ (x + 1)(x + 3) = x^2 + 4x + 3 \]Auch \((x + 1)(x + 3)\) ist richtig.', '(x + 1)/(x - 5)*(x - 5)*(x + 3)'),
  t(r'\(\displaystyle \frac{a}{2 - a} = \frac{\square}{a^2 - 4}\)', r'\(-a^2 - 2a\)', r'Der neue Nenner ist \((a + 2)(a - 2)\), der alte \(2 - a = -(a - 2)\). Erweitert wurde mit \(-(a + 2)\):\[ a \cdot (-(a + 2)) = -a^2 - 2a \]Auch \(-a(a + 2)\) ist richtig.', 'a/(2 - a)*(a**2 - 4)'),
  t(r'\(\displaystyle \frac{5}{6x^2}\) und \(\displaystyle \frac{1}{4xy}\)', r'\(12x^2y\)', r'Die kleinste Zahl, die \(6\) und \(4\) als Teiler hat, ist \(12\). Bei den Variablen zählt die höchste Potenz: \(x^2\) und \(y\).\[ 12x^2y \]', '12*x**2*y', terme=False),
  t(r'\(\displaystyle \frac{x}{x^2 - 25}\) und \(\displaystyle \frac{3}{2x + 10}\)', r'\(2(x + 5)(x - 5)\)', r'Zuerst beide Nenner faktorisieren: \(x^2 - 25 = (x + 5)(x - 5)\) und \(2x + 10 = 2(x + 5)\).<br>Jeder Faktor kommt so oft vor wie höchstens in einem der Nenner:\[ 2(x + 5)(x - 5) \]', '(x**2 - 25)*(2*x + 10)/(x + 5)', terme=False),
 ]),

 dict(id='k17', kompetenz=U, stufe='kern', titel='Brüche plus und minus', rechner=False, lernen='p9',
  auftrag='Schreib als einen einzigen Bruch und vereinfache. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{3}{10r} + \frac{2}{15rs}\)', r'\(\frac{9s + 4}{30rs}\)', r'Der Hauptnenner ist \(30rs\). Erweitern mit \(3s\) und mit \(2\):\[ \frac{9s}{30rs} + \frac{4}{30rs} = \frac{9s + 4}{30rs} \]', '3/(10*r) + 2/(15*r*s)'),
  t(r'\(\displaystyle \frac{x + 4}{6} - \frac{x - 2}{4}\)', r'\(\frac{14 - x}{12}\)', r'Hauptnenner \(12\), den zweiten Zähler in eine Klammer setzen:\[ \frac{2(x + 4) - 3(x - 2)}{12} \]\[ = \frac{2x + 8 - 3x + 6}{12} \]\[ = \frac{14 - x}{12} \]', '(x + 4)/6 - (x - 2)/4'),
  t(r'\(\displaystyle 3 - \frac{2a}{a + 5}\)', r'\(\frac{a + 15}{a + 5}\)', r'Die \(3\) als Bruch mit dem Nenner \(a + 5\) schreiben:\[ \frac{3(a + 5) - 2a}{a + 5} \]\[ = \frac{3a + 15 - 2a}{a + 5} \]\[ = \frac{a + 15}{a + 5} \]', '3 - 2*a/(a + 5)'),
  t(r'\(\displaystyle \frac{m - 1}{m^2} - \frac{4}{5m}\)', r'\(\frac{m - 5}{5m^2}\)', r'Der Hauptnenner ist \(5m^2\):\[ \frac{5(m - 1) - 4m}{5m^2} \]\[ = \frac{m - 5}{5m^2} \]', '(m - 1)/m**2 - 4/(5*m)'),
 ]),

 dict(id='k18', kompetenz=U, stufe='kern', titel='Summen im Nenner', rechner=False, lernen='p9',
  auftrag='Schreib als einen einzigen Bruch oder als Zahl und vereinfache. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{4}{x + 3} - \frac{1}{x - 2}\)', r'\(\frac{3x - 11}{(x + 3)(x - 2)}\)', r'Die Nenner haben keinen gemeinsamen Faktor, der Hauptnenner ist ihr Produkt:\[ \frac{4(x - 2) - (x + 3)}{(x + 3)(x - 2)} \]\[ = \frac{4x - 8 - x - 3}{(x + 3)(x - 2)} \]\[ = \frac{3x - 11}{(x + 3)(x - 2)} \]', '4/(x + 3) - 1/(x - 2)'),
  t(r'\(\displaystyle \frac{x}{x - 7} + \frac{7}{7 - x}\)', r'\(1\)', r'Der zweite Nenner ist die Gegenzahl des ersten, \(7 - x = -(x - 7)\). Das Minus vor den Bruch nehmen:\[ \frac{x}{x - 7} - \frac{7}{x - 7} \]\[ = \frac{x - 7}{x - 7} = 1 \]', 'x/(x - 7) + 7/(7 - x)'),
  t(r'\(\displaystyle \frac{5}{2x - 6} + \frac{x}{3 - x}\)', r'\(\frac{5 - 2x}{2(x - 3)}\)', r'\(2x - 6 = 2(x - 3)\) und \(3 - x = -(x - 3)\):\[ \frac{5}{2(x - 3)} - \frac{x}{x - 3} \]\[ = \frac{5 - 2x}{2(x - 3)} \]', '5/(2*x - 6) + x/(3 - x)'),
  t(r'\(\displaystyle \frac{a}{a + b} + \frac{b}{a - b}\)', r'\(\frac{a^2 + b^2}{a^2 - b^2}\)', r'Der Hauptnenner ist \((a + b)(a - b) = a^2 - b^2\):\[ \frac{a(a - b) + b(a + b)}{a^2 - b^2} \]\[ = \frac{a^2 - ab + ab + b^2}{a^2 - b^2} \]\[ = \frac{a^2 + b^2}{a^2 - b^2} \]\(a^2 + b^2\) lässt sich mit reellen Zahlen nicht zerlegen, es gibt nichts zu kürzen.', 'a/(a + b) + b/(a - b)'),
 ]),

 dict(id='k19', kompetenz=U, stufe='kern', titel='Lange Rechnung, kurzes Resultat', rechner=False, lernen='p9', lang=True,
  auftrag='Vereinfache so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{5x + 35}{x^2 + 4x - 21} - \frac{15}{x^2 - 3x}\)', r'\(\frac{5}{x}\)', r'Der erste Bruch lässt sich für sich kürzen, das macht den Hauptnenner kleiner:\[ \frac{5(x + 7)}{(x - 3)(x + 7)} = \frac{5}{x - 3} \]Der zweite Nenner ist \(x(x - 3)\), und das ist jetzt der Hauptnenner:\[ \frac{5}{x - 3} - \frac{15}{x(x - 3)} \]\[ = \frac{5x - 15}{x(x - 3)} \]Den neuen Zähler faktorisieren und kürzen:\[ \frac{5(x - 3)}{x(x - 3)} = \frac{5}{x} \]', '(5*x + 35)/(x**2 + 4*x - 21) - 15/(x**2 - 3*x)'),
  t(r'\(\displaystyle \frac{a}{ab - b^2} - \frac{b}{a^2 - ab}\)', r'\(\frac{a + b}{ab}\)', r'Die Nenner sind \(b(a - b)\) und \(a(a - b)\), der Hauptnenner ist \(ab(a - b)\):\[ \frac{a^2 - b^2}{ab(a - b)} \]\[ = \frac{(a + b)(a - b)}{ab(a - b)} \]\[ = \frac{a + b}{ab} \]', 'a/(a*b - b**2) - b/(a**2 - a*b)'),
  t(r'\(\displaystyle \frac{k}{k^2 - 5k + 4} - \frac{8}{k^2 - 2k - 8}\)', r'\(\frac{k - 2}{(k - 1)(k + 2)}\)', r'Beide Nenner mit dem Zweiklammersatz zerlegen:\[ \frac{k}{(k - 4)(k - 1)} - \frac{8}{(k - 4)(k + 2)} \]Der Hauptnenner hat drei Faktoren:\[ \frac{k(k + 2) - 8(k - 1)}{(k - 4)(k - 1)(k + 2)} \]\[ = \frac{k^2 - 6k + 8}{(k - 4)(k - 1)(k + 2)} \]Den neuen Zähler zerlegen und kürzen:\[ \frac{(k - 4)(k - 2)}{(k - 4)(k - 1)(k + 2)} \]\[ = \frac{k - 2}{(k - 1)(k + 2)} \]', 'k/(k**2 - 5*k + 4) - 8/(k**2 - 2*k - 8)'),
  t(r'\(\displaystyle \frac{x}{x + 4} + \frac{2}{1 - x} + \frac{5x + 5}{x^2 + 3x - 4}\)', r'\(\frac{x + 3}{x + 4}\)', r'Der dritte Nenner ist \((x + 4)(x - 1)\), und \(1 - x = -(x - 1)\). Das Minus vor den zweiten Bruch nehmen:\[ \frac{x(x - 1) - 2(x + 4) + 5x + 5}{(x + 4)(x - 1)} \]\[ = \frac{x^2 - x - 2x - 8 + 5x + 5}{(x + 4)(x - 1)} \]\[ = \frac{x^2 + 2x - 3}{(x + 4)(x - 1)} \]Den Zähler zerlegen und kürzen:\[ \frac{(x + 3)(x - 1)}{(x + 4)(x - 1)} = \frac{x + 3}{x + 4} \]', 'x/(x + 4) + 2/(1 - x) + (5*x + 5)/(x**2 + 3*x - 4)'),
 ]),

 dict(id='k20', kompetenz=U, stufe='kern', titel='Klammer mal Bruch', rechner=False, lernen='p9',
  auftrag='Vereinfache so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \left(1 + \frac{5}{x - 2}\right) \cdot \frac{x^2 - 4}{x + 3}\)', r'\(x + 2\)', r'Zuerst die Klammer auf einen Bruchstrich bringen:\[ \frac{x - 2 + 5}{x - 2} = \frac{x + 3}{x - 2} \]Dann multiplizieren, faktorisieren und kürzen:\[ \frac{x + 3}{x - 2} \cdot \frac{(x + 2)(x - 2)}{x + 3} = x + 2 \]', '(1 + 5/(x - 2))*(x**2 - 4)/(x + 3)'),
  t(r'\(\displaystyle \frac{ab}{a - b} \cdot \left(\frac{a}{b} - \frac{b}{a}\right)\)', r'\(a + b\)', r'Die Klammer hat den Hauptnenner \(ab\):\[ \frac{a}{b} - \frac{b}{a} = \frac{a^2 - b^2}{ab} \]Einsetzen, den Faktor \(ab\) kürzen und zerlegen:\[ \frac{a^2 - b^2}{a - b} = \frac{(a + b)(a - b)}{a - b} = a + b \]', 'a*b/(a - b)*(a/b - b/a)'),
 ]),

 dict(id='k21', kompetenz=U, stufe='kern', titel='Bruch durch Bruch', rechner=False, lernen=DOPPEL,
  auftrag='Schreib ohne Doppelbruch und so einfach wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{\dfrac{3a}{b}}{\dfrac{9a^2}{2b}}\)', r'\(\frac{2}{3a}\)', r'Der grosse Bruchstrich bedeutet geteilt. Durch einen Bruch teilt man, indem man mit dem Kehrwert multipliziert:\[ \frac{3a}{b} \cdot \frac{2b}{9a^2} = \frac{6ab}{9a^2b} \]\[ = \frac{2}{3a} \]', '(3*a/b)/(9*a**2/(2*b))'),
  t(r'\(\displaystyle \frac{\dfrac{1}{m} - \dfrac{1}{n}}{\dfrac{1}{mn}}\)', r'\(n - m\)', r'Den Zähler auf einen Bruchstrich bringen:\[ \frac{1}{m} - \frac{1}{n} = \frac{n - m}{mn} \]Mit dem Kehrwert des Nenners multiplizieren:\[ \frac{n - m}{mn} \cdot mn = n - m \]', '(1/m - 1/n)/(1/(m*n))'),
  t(r'\(\displaystyle \frac{2 + \dfrac{1}{k}}{\dfrac{4k + 2}{3}}\)', r'\(\frac{3}{2k}\)', r'Zähler: \(2 + \frac{1}{k} = \frac{2k + 1}{k}\)<br>Mit dem Kehrwert multiplizieren und \(4k + 2 = 2(2k + 1)\) faktorisieren:\[ \frac{2k + 1}{k} \cdot \frac{3}{2(2k + 1)} = \frac{3}{2k} \]', '(2 + 1/k)/((4*k + 2)/3)'),
  t(r'\(\displaystyle \frac{\dfrac{x}{5} - \dfrac{5}{x}}{\dfrac{1}{5} + \dfrac{1}{x}}\)', r'\(x - 5\)', r'Zähler und Nenner je auf einen Bruchstrich:\[ \frac{x}{5} - \frac{5}{x} = \frac{x^2 - 25}{5x} \]\[ \frac{1}{5} + \frac{1}{x} = \frac{x + 5}{5x} \]Mit dem Kehrwert multiplizieren, \(5x\) fällt weg:\[ \frac{x^2 - 25}{x + 5} = \frac{(x + 5)(x - 5)}{x + 5} = x - 5 \]', '(x/5 - 5/x)/(1/5 + 1/x)'),
 ]),

 dict(id='k22', kompetenz=U, stufe='kern', titel='Doppelbrüche', rechner=False, lernen=DOPPEL,
  auftrag='Vereinfache so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{\dfrac{x^2 - 2x}{x + 5}}{\dfrac{x^2 - 4}{2x + 10}}\)', r'\(\frac{2x}{x + 2}\)', r'Mit dem Kehrwert multiplizieren und alles faktorisieren:\[ \frac{x(x - 2)}{x + 5} \cdot \frac{2(x + 5)}{(x + 2)(x - 2)} \]\[ = \frac{2x}{x + 2} \]', '((x**2 - 2*x)/(x + 5))/((x**2 - 4)/(2*x + 10))'),
  t(r'\(\displaystyle \frac{\dfrac{3}{x - 1} - \dfrac{2}{x + 1}}{\dfrac{x^2 - 25}{x + 1}}\)', r'\(\frac{1}{(x - 1)(x - 5)}\)', r'Den Zähler auf einen Bruchstrich bringen:\[ \frac{3(x + 1) - 2(x - 1)}{(x - 1)(x + 1)} = \frac{x + 5}{(x - 1)(x + 1)} \]Mit dem Kehrwert multiplizieren und kürzen:\[ \frac{x + 5}{(x - 1)(x + 1)} \cdot \frac{x + 1}{(x + 5)(x - 5)} \]\[ = \frac{1}{(x - 1)(x - 5)} \]', '(3/(x - 1) - 2/(x + 1))/((x**2 - 25)/(x + 1))'),
  t(r'\(\displaystyle \frac{\dfrac{a + b}{a - b} - 1}{1 - \dfrac{a - b}{a + b}}\)', r'\(\frac{a + b}{a - b}\)', r'Zähler, das Minus gilt für die ganze Klammer:\[ \frac{a + b - (a - b)}{a - b} = \frac{2b}{a - b} \]Nenner:\[ \frac{a + b - (a - b)}{a + b} = \frac{2b}{a + b} \]Mit dem Kehrwert multiplizieren und \(2b\) kürzen:\[ \frac{2b}{a - b} \cdot \frac{a + b}{2b} = \frac{a + b}{a - b} \]', '((a + b)/(a - b) - 1)/(1 - (a - b)/(a + b))'),
  t(r'\(\displaystyle 1 + \frac{\dfrac{3}{y} - 1}{\dfrac{1}{y} + 1}\)', r'\(\frac{4}{y + 1}\)', r'Zuerst nur der Doppelbruch. Zähler und Nenner je auf einen Bruchstrich:\[ \frac{3}{y} - 1 = \frac{3 - y}{y} \]\[ \frac{1}{y} + 1 = \frac{1 + y}{y} \]Mit dem Kehrwert multiplizieren, \(y\) fällt weg:\[ \frac{3 - y}{y} \cdot \frac{y}{1 + y} = \frac{3 - y}{1 + y} \]Jetzt die \(1\) dazu, als Bruch mit dem Nenner \(1 + y\):\[ \frac{1 + y + 3 - y}{1 + y} = \frac{4}{y + 1} \]', '1 + (3/y - 1)/(1/y + 1)'),
 ]),

 dict(id='k23', kompetenz=U, stufe='kern', titel='Verschiedene Gesichter', rechner=False, lernen=DOPPEL,
  auftrag=r'Welche Terme sind gleichwertig zu \(\displaystyle \frac{\dfrac{p}{2} - \dfrac{2}{p}}{1 + \dfrac{2}{p}}\)? Es können mehrere sein. Es gilt \(p \gt 0\).', auswahl=['gleichwertig', 'nicht gleichwertig'], teile=[
  t(r'\(\displaystyle \frac{p^2 - 4}{p + 2}\)', 'nicht gleichwertig', r'Hier wurde der Zähler mit \(2p\) multipliziert, der Nenner aber nur mit \(p\). Beim Erweitern muss es derselbe Faktor sein. Probe mit \(p = 4\): Der gegebene Term ist \(\frac{1.5}{1.5} = 1\), dieser hier \(\frac{12}{6} = 2\).', f"gw('{G}', '(p**2 - 4)/(p + 2)')"),
  t(r'\(\displaystyle \frac{p^2 - 4}{2p + 4}\)', 'gleichwertig', r'Zähler und Nenner sind mit \(2p\) erweitert:\[ 2p\left(\frac{p}{2} - \frac{2}{p}\right) = p^2 - 4 \]\[ 2p\left(1 + \frac{2}{p}\right) = 2p + 4 \]', f"gw('{G}', '(p**2 - 4)/(2*p + 4)')"),
  t(r'\(\displaystyle \frac{p^2 - 4}{2p} \cdot \frac{p}{p + 2}\)', 'gleichwertig', r'Zähler und Nenner stehen je auf einem Bruchstrich, dann wurde mit dem Kehrwert multipliziert:\[ \frac{p}{2} - \frac{2}{p} = \frac{p^2 - 4}{2p} \]\[ 1 + \frac{2}{p} = \frac{p + 2}{p} \]', f"gw('{G}', '(p**2 - 4)/(2*p)*p/(p + 2)')"),
  t(r'\(\displaystyle \left(\frac{p}{2} - \frac{2}{p}\right) \cdot \left(1 + \frac{p}{2}\right)\)', 'nicht gleichwertig', r'Der Kehrwert einer Summe ist nicht die Summe der Kehrwerte. Der Nenner ist \(1 + \frac{2}{p} = \frac{p + 2}{p}\), sein Kehrwert also \(\frac{p}{p + 2}\).', f"gw('{G}', '(p/2 - 2/p)*(1 + p/2)')"),
  t(r'\(\displaystyle \frac{p}{2} - 1\)', 'gleichwertig', r'Fertig vereinfacht ist der gegebene Term:\[ \frac{(p + 2)(p - 2)}{2p} \cdot \frac{p}{p + 2} = \frac{p - 2}{2} \]Auf zwei Brüche verteilt:\[ \frac{p}{2} - \frac{2}{2} = \frac{p}{2} - 1 \]', f"gw('{G}', 'p/2 - 1')"),
 ]),

 # ══ 1.3-1 Vertiefung (3 Aufgaben, 8 Teile) ════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=U, stufe='vertiefung', titel='Geschickt multiplizieren', rechner=False, lernen='p5', lang=True,
  auftrag='Multipliziere aus und fasse zusammen. Überlege zuerst, welcher Weg kurz ist.', teile=[
  t(r'\((m - 3 + n)(m - 3 - n)\)', r'\(m^2 - 6m + 9 - n^2\)', r'\(m - 3\) kommt in beiden Klammern vor und zählt als ein Ganzes. Dritte binomische Formel:\[ (m - 3)^2 - n^2 \]\[ = m^2 - 6m + 9 - n^2 \]', '(m - 3 + n)*(m - 3 - n)'),
  t(r'\((2a - 3)^3\)', r'\(8a^3 - 36a^2 + 54a - 27\)', r'Drei gleiche Faktoren: zuerst zwei mit der zweiten binomischen Formel, dann den dritten dazu.\[ (4a^2 - 12a + 9)(2a - 3) \]\[ = 8a^3 - 12a^2 - 24a^2 + 36a + 18a - 27 \]\[ = 8a^3 - 36a^2 + 54a - 27 \]', '(2*a - 3)**3'),
  t(r'\((c - 1)(c^2 + 1)(c + 1)(c^4 + 1)\)', r'\(c^8 - 1\)', r'Die Reihenfolge der Faktoren ist frei. Zuerst die erste und die dritte Klammer:\[ (c - 1)(c + 1) = c^2 - 1 \]Das passt zur zweiten Klammer, und das Resultat davon zur vierten:\[ (c^2 - 1)(c^2 + 1) = c^4 - 1 \]\[ (c^4 - 1)(c^4 + 1) = c^8 - 1 \]', '(c - 1)*(c**2 + 1)*(c + 1)*(c**4 + 1)'),
 ]),

 dict(id='v2', kompetenz=U, stufe='vertiefung', titel='Klammern voller Brüche', rechner=False, lernen='p9', lang=True,
  auftrag='Vereinfache so weit wie möglich. Alle Nenner und Divisoren sind ungleich null.', teile=[
  t(r'\(\displaystyle \left(x - \frac{6}{x + 1}\right) \cdot \left(1 + \frac{4}{x - 2}\right)\)', r'\(\frac{(x + 3)(x + 2)}{x + 1}\)', r'Jede Klammer für sich:\[ \frac{x(x + 1) - 6}{x + 1} = \frac{x^2 + x - 6}{x + 1} \]\[ \frac{x - 2 + 4}{x - 2} = \frac{x + 2}{x - 2} \]Den ersten Zähler zerlegen, multiplizieren und \(x - 2\) kürzen:\[ \frac{(x + 3)(x - 2)}{x + 1} \cdot \frac{x + 2}{x - 2} \]\[ = \frac{(x + 3)(x + 2)}{x + 1} \]', '(x - 6/(x + 1))*(1 + 4/(x - 2))'),
  t(r'\(\displaystyle \frac{1}{2x - 2y} - \frac{1}{2x + 2y} - \frac{y}{x^2 + y^2}\)', r'\(\frac{2y^3}{x^4 - y^4}\)', r'Zuerst nur die beiden ersten Brüche, sie passen zusammen:\[ \frac{x + y - (x - y)}{2(x - y)(x + y)} = \frac{y}{x^2 - y^2} \]Dann den dritten dazu. Der Hauptnenner ist \(x^4 - y^4\), nämlich \((x^2 - y^2)(x^2 + y^2)\).\[ \frac{y(x^2 + y^2) - y(x^2 - y^2)}{x^4 - y^4} \]\[ = \frac{2y^3}{x^4 - y^4} \]', '1/(2*x - 2*y) - 1/(2*x + 2*y) - y/(x**2 + y**2)'),
  t(r'\(\displaystyle \left(\frac{a}{a - b} - \frac{b}{a + b}\right) : \frac{a^4 - b^4}{(a + b)^2}\)', r'\(\frac{1}{(a - b)^2}\)', r'Die Klammer:\[ \frac{a(a + b) - b(a - b)}{(a - b)(a + b)} = \frac{a^2 + b^2}{(a - b)(a + b)} \]Den anderen Zähler zerlegen:\[ a^4 - b^4 = (a^2 + b^2)(a + b)(a - b) \]Mit dem Kehrwert multiplizieren:\[ \frac{a^2 + b^2}{(a - b)(a + b)} \cdot \frac{(a + b)^2}{(a^2 + b^2)(a + b)(a - b)} \]\[ = \frac{1}{(a - b)^2} \]', '(a/(a - b) - b/(a + b)) / ((a**4 - b**4)/(a + b)**2)'),
 ]),

 dict(id='v3', kompetenz=U, stufe='vertiefung', titel='Ein Muster mit ungeraden Zahlen', rechner=False, lernen='p5',
  auftrag='Multipliziere zwei aufeinanderfolgende ungerade Zahlen und addiere eins.', teile=[
  t(r'Berechne \(5 \cdot 7 + 1\), \(9 \cdot 11 + 1\) und \(13 \cdot 15 + 1\). Was fällt auf?', r'\(36 = 6^2\), \(100 = 10^2\) und \(196 = 14^2\): das Quadrat der Zahl dazwischen', r'\[ 5 \cdot 7 + 1 = 36 = 6^2 \]\[ 9 \cdot 11 + 1 = 100 = 10^2 \]\[ 13 \cdot 15 + 1 = 196 = 14^2 \]Es sind die Quadrate von \(6\), \(10\) und \(14\), also der Zahlen, die dazwischen liegen.', '(5*7 + 1, 9*11 + 1, 13*15 + 1)', terme=False),
  t('Zeige mit einem Term, dass das für alle solchen Paare gilt.', r'\((n - 1)(n + 1) + 1 = n^2\)', r'Die gerade Zahl dazwischen heisst \(n\). Dann sind die beiden ungeraden Zahlen \(n - 1\) und \(n + 1\). Mit der dritten binomischen Formel:\[ (n - 1)(n + 1) + 1 = n^2 - 1 + 1 = n^2 \]', '(n - 1)*(n + 1) + 1'),
 ]),

 # ══ 1.3-1 Zusatz (3 Aufgaben, 6 Teile) ════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=U, stufe='zusatz', titel='Brüche über Brüchen', rechner=False, lernen=DOPPEL,
  auftrag='Vereinfache so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle 2 - \frac{1}{\displaystyle 2 - \frac{1}{x}}\)', r'\(\frac{3x - 2}{2x - 1}\)', r'Von unten nach oben:\[ 2 - \frac{1}{x} = \frac{2x - 1}{x} \]Der Kehrwert davon ist \(\frac{x}{2x - 1}\). Jetzt die äussere Differenz:\[ 2 - \frac{x}{2x - 1} \]\[ = \frac{2(2x - 1) - x}{2x - 1} \]\[ = \frac{3x - 2}{2x - 1} \]', '2 - 1/(2 - 1/x)'),
  t(r'\(\displaystyle \frac{\displaystyle x - \frac{12}{x + 1}}{\displaystyle 1 - \frac{1}{\frac{x}{3}}}\)', r'\(\frac{x(x + 4)}{x + 1}\)', r'Zähler:\[ \frac{x(x + 1) - 12}{x + 1} = \frac{(x + 4)(x - 3)}{x + 1} \]Nenner, dabei ist \(\frac{3}{x}\) der Kehrwert von \(\frac{x}{3}\):\[ 1 - \frac{3}{x} = \frac{x - 3}{x} \]Mit dem Kehrwert multiplizieren und \(x - 3\) kürzen:\[ \frac{(x + 4)(x - 3)}{x + 1} \cdot \frac{x}{x - 3} \]\[ = \frac{x(x + 4)}{x + 1} \]', '(x - 12/(x + 1))/(1 - 1/(x/3))'),
 ]),

 dict(id='z2', kompetenz=U, stufe='zusatz', titel='Wann geht es auf?', rechner=False, lernen='p9', unbekannte='n',
  auftrag=r'Betrachte \(\displaystyle \frac{n + 6}{n - 2}\) für ganze Zahlen \(n \neq 2\).', teile=[
  t(r'Welche Zahl gehört in die Lücke? \(\displaystyle \frac{n + 6}{n - 2} = 1 + \frac{\square}{n - 2}\)', r'\(8\)', r'Den Zähler mit \(n - 2\) schreiben: \(n + 6 = (n - 2) + 8\). Dann auf zwei Brüche verteilen:\[ \frac{n - 2}{n - 2} + \frac{8}{n - 2} = 1 + \frac{8}{n - 2} \]', '((n + 6)/(n - 2) - 1)*(n - 2)', terme=False),
  t('Für welche \\(n\\) ist der Wert des Bruchs eine ganze Zahl?', r'\(\mathbb{L} = \{-6; -2; 0; 1; 3; 4; 6; 10\}\)', r'Der Wert ist genau dann ganz, wenn \(\frac{8}{n - 2}\) ganz ist. Dazu muss \(n - 2\) ein Teiler von \(8\) sein, auch negative sind erlaubt: \(-8\), \(-4\), \(-2\), \(-1\), \(1\), \(2\), \(4\) und \(8\).<br>Zu jedem Teiler \(2\) addieren:\[ \mathbb{L} = \{-6; -2; 0; 1; 3; 4; 6; 10\} \]',
    'menge(*[k for k in range(-60, 61) if k != 2 and (k + 6) % (k - 2) == 0])'),
 ]),

 dict(id='z3', kompetenz=U, stufe='zusatz', titel='Neunzehn Brüche auf einmal', rechner=False, lernen='p9',
  auftrag='Die zweite Teilaufgabe wird mit der ersten kurz.', teile=[
  t(r'Schreib \(\displaystyle \frac{1}{n} - \frac{1}{n + 1}\) als einen einzigen Bruch. Es gilt \(n \gt 0\).', r'\(\displaystyle \frac{1}{n(n + 1)}\)', r'Der Hauptnenner ist \(n(n + 1)\):\[ \frac{n + 1 - n}{n(n + 1)} = \frac{1}{n(n + 1)} \]', '1/n - 1/(n + 1)'),
  t(r'Addiere die \(19\) Brüche \(\frac{1}{1 \cdot 2}\), \(\frac{1}{2 \cdot 3}\), \(\frac{1}{3 \cdot 4}\) und so weiter bis \(\frac{1}{19 \cdot 20}\).', r'\(\frac{19}{20}\)', r'Jeden Bruch als Differenz schreiben, von rechts nach links wie in a):\[ \frac{1}{1 \cdot 2} = 1 - \frac{1}{2} \]\[ \frac{1}{2 \cdot 3} = \frac{1}{2} - \frac{1}{3} \]\[ \frac{1}{19 \cdot 20} = \frac{1}{19} - \frac{1}{20} \]Beim Addieren hebt sich \(-\frac{1}{2}\) mit \(+\frac{1}{2}\) auf, dann \(-\frac{1}{3}\) mit \(+\frac{1}{3}\) und so weiter. Übrig bleiben der erste und der letzte Summand:\[ 1 - \frac{1}{20} = \frac{19}{20} \]',
    'sum([1/(k*(k + 1)) for k in range(1, 20)])', terme=False),
 ]),

 # ══ 1.3-2 Faktorisieren: Kern (8 Aufgaben, 35 Teile) ══════════════════════════════════════════════
 dict(id='k24', kompetenz=F, stufe='kern', titel='Was steckt überall drin?', rechner=False, lernen='p6',
  auftrag='Klammere so viel wie möglich aus.', teile=[
  t(r'\(14a^2 - 35a\)', r'\(7a(2a - 5)\)', r'\(14\) und \(35\) haben den grössten gemeinsamen Teiler \(7\), beide Glieder enthalten \(a\).\[ 7a \cdot 2a - 7a \cdot 5 = 7a(2a - 5) \]', '14*a**2 - 35*a'),
  t(r'\(24u^3v^2 + 16u^2v^3 - 8u^2v^2\)', r'\(8u^2v^2(3u + 2v - 1)\)', r'Grösster gemeinsamer Teiler der Zahlen ist \(8\), bei den Variablen zählt der kleinste Exponent: \(u^2v^2\). Das letzte Glied steckt ganz im gemeinsamen Faktor, übrig bleibt dort \(1\):\[ 8u^2v^2(3u + 2v - 1) \]', '24*u**3*v**2 + 16*u**2*v**3 - 8*u**2*v**2'),
  t(r'\(-6n^2 - 9n + 3\), Faktor \(-3\) vor der Klammer', r'\(-3(2n^2 + 3n - 1)\)', r'Jedes Glied durch \(-3\) teilen. Dabei wechselt jedes Vorzeichen:\[ -3(2n^2 + 3n - 1) \]', '-6*n**2 - 9*n + 3'),
  t(r'\(\frac{5}{6}p - \frac{1}{4}q\), nur ganze Zahlen in der Klammer', r'\(\frac{1}{12}(10p - 3q)\)', r'Beide Brüche auf den Nenner \(12\) bringen, dann \(\frac{1}{12}\) ausklammern:\[ \frac{10}{12}p - \frac{3}{12}q = \frac{1}{12}(10p - 3q) \]', '5/6*p - 1/4*q'),
 ]),

 dict(id='k25', kompetenz=F, stufe='kern', titel='Von der Summe zum Produkt', rechner=False, lernen='p6',
  auftrag='Schreib als Produkt.', teile=[
  t(r'\(m(k - 3) + 4(k - 3)\)', r'\((k - 3)(m + 4)\)', r'Die Klammer \(k - 3\) ist in beiden Gliedern ein Faktor und lässt sich ausklammern:\[ (k - 3)(m + 4) \]', 'm*(k - 3) + 4*(k - 3)'),
  t(r'\(x(y - 5) - 2(5 - y)\)', r'\((y - 5)(x + 2)\)', r'Die Klammern sind Gegenzahlen: \(5 - y = -(y - 5)\). Aus \(-2(5 - y)\) wird \(+2(y - 5)\):\[ x(y - 5) + 2(y - 5) \]\[ = (y - 5)(x + 2) \]', 'x*(y - 5) - 2*(5 - y)'),
  t(r'\(12rs - 8r + 15s - 10\)', r'\((3s - 2)(4r + 5)\)', r'Je zwei Glieder zusammennehmen und ausklammern:\[ 4r(3s - 2) + 5(3s - 2) \]\[ = (3s - 2)(4r + 5) \]', '12*r*s - 8*r + 15*s - 10'),
  t(r'\(a^2 - ab - 6a + 6b\)', r'\((a - b)(a - 6)\)', r'Aus den letzten zwei Gliedern \(-6\) ausklammern, damit dieselbe Klammer entsteht:\[ a(a - b) - 6(a - b) \]\[ = (a - b)(a - 6) \]', 'a**2 - a*b - 6*a + 6*b'),
 ]),

 dict(id='k26', kompetenz=F, stufe='kern', titel='Kommt dir das bekannt vor?', rechner=False, lernen='p6',
  auftrag='Schreib als Produkt oder als Quadrat einer Klammer.', teile=[
  t(r'\(64x^2 - 9y^2\)', r'\((8x + 3y)(8x - 3y)\)', r'Differenz von zwei Quadraten, \((8x)^2 - (3y)^2\). Das ist die dritte binomische Formel rückwärts:\[ (8x + 3y)(8x - 3y) \]', '64*x**2 - 9*y**2'),
  t(r'\(4a^2 + 36ab + 81b^2\)', r'\((2a + 9b)^2\)', r'\(4a^2 = (2a)^2\) und \(81b^2 = (9b)^2\). Das mittlere Glied passt: \(2 \cdot 2a \cdot 9b = 36ab\).\[ (2a + 9b)^2 \]', '4*a**2 + 36*a*b + 81*b**2'),
  t(r'\(1 - 36z^6\)', r'\((1 + 6z^3)(1 - 6z^3)\)', r'\(36z^6\) ist das Quadrat von \(6z^3\), denn \(z^3 \cdot z^3 = z^6\).\[ 1^2 - (6z^3)^2 = (1 + 6z^3)(1 - 6z^3) \]', '1 - 36*z**6'),
  t(r'\(k^2 - k + \frac{1}{4}\)', r'\(\left(k - \frac{1}{2}\right)^2\)', r'\(\frac{1}{4} = \left(\frac{1}{2}\right)^2\), und das doppelte Produkt ist \(2 \cdot k \cdot \frac{1}{2} = k\).\[ \left(k - \frac{1}{2}\right)^2 \]', 'k**2 - k + 1/4'),
 ]),

 dict(id='k27', kompetenz=F, stufe='kern', titel='Summen mit drei Gliedern', rechner=False, lernen='p6',
  auftrag='Schreib als Produkt.', teile=[
  t(r'\(x^2 + 11x + 24\)', r'\((x + 3)(x + 8)\)', r'Gesucht sind zwei Zahlen mit dem Produkt \(24\) und der Summe \(11\): \(3\) und \(8\).\[ (x + 3)(x + 8) \]', 'x**2 + 11*x + 24'),
  t(r'\(x^2 - 13x + 30\)', r'\((x - 3)(x - 10)\)', r'Das Produkt \(30\) ist positiv, die Summe \(-13\) negativ. Also sind beide Zahlen negativ: \(-3\) und \(-10\).\[ (x - 3)(x - 10) \]', 'x**2 - 13*x + 30'),
  t(r'\(x^2 + 4x - 32\)', r'\((x + 8)(x - 4)\)', r'Das Produkt \(-32\) ist negativ, die Zahlen haben verschiedene Vorzeichen. Summe \(4\): Es sind \(8\) und \(-4\).\[ (x + 8)(x - 4) \]', 'x**2 + 4*x - 32'),
  t(r'\(a^2 - 5ab - 14b^2\)', r'\((a - 7b)(a + 2b)\)', r'Gleich wie mit einer Variablen: Produkt \(-14\), Summe \(-5\), also \(-7\) und \(2\). Hinten steht jedes Mal ein \(b\):\[ (a - 7b)(a + 2b) \]', 'a**2 - 5*a*b - 14*b**2'),
  t(r'\(54 - 3x - x^2\)', r'\(-(x + 9)(x - 6)\)', r'Ordnen und zuerst das Minus ausklammern:\[ -(x^2 + 3x - 54) \]Produkt \(-54\), Summe \(3\): Es sind \(9\) und \(-6\).\[ -(x + 9)(x - 6) \]Gleich gut ist \((9 + x)(6 - x)\).', '54 - 3*x - x**2'),
 ]),

 dict(id='k28', kompetenz=F, stufe='kern', titel='Möglichst viele Faktoren', rechner=False, lernen='p6',
  auftrag='Zerlege vollständig in Faktoren.', teile=[
  t(r'\(3x^3 - 75x\)', r'\(3x(x + 5)(x - 5)\)', r'Zuerst den gemeinsamen Faktor \(3x\), dann die dritte binomische Formel:\[ 3x(x^2 - 25) \]\[ = 3x(x + 5)(x - 5) \]', '3*x**3 - 75*x'),
  t(r'\(8x^2y - 24xy + 18y\)', r'\(2y(2x - 3)^2\)', r'Zuerst den gemeinsamen Faktor \(2y\):\[ 2y(4x^2 - 12x + 9) \]In der Klammer steht die zweite binomische Formel mit \((2x)^2\), \(3^2\) und dem doppelten Produkt \(2 \cdot 2x \cdot 3 = 12x\):\[ 2y(2x - 3)^2 \]', '8*x**2*y - 24*x*y + 18*y'),
  t(r'\(-2k^3 + 14k^2 - 24k\)', r'\(-2k(k - 3)(k - 4)\)', r'\(-2k\) ausklammern, dann steht das Quadrat ohne Minus da:\[ -2k(k^2 - 7k + 12) \]Zweiklammersatz mit Produkt \(12\) und Summe \(-7\):\[ -2k(k - 3)(k - 4) \]', '-2*k**3 + 14*k**2 - 24*k'),
  t(r'\(5a^4 - 80\)', r'\(5(a^2 + 4)(a + 2)(a - 2)\)', r'Nach dem Ausklammern passt die dritte binomische Formel zweimal:\[ 5(a^4 - 16) \]\[ = 5(a^2 + 4)(a^2 - 4) \]\[ = 5(a^2 + 4)(a + 2)(a - 2) \]\(a^2 + 4\) lässt sich mit reellen Zahlen nicht zerlegen.', '5*a**4 - 80'),
  t(r'\((x + 2)^2 - 49\)', r'\((x + 9)(x - 5)\)', r'Differenz von zwei Quadraten, die Klammer \(x + 2\) zählt als ein Ganzes:\[ (x + 2 + 7)(x + 2 - 7) \]\[ = (x + 9)(x - 5) \]', '(x + 2)**2 - 49'),
  t(r'\(a^2 - 4b^2 + 12b - 9\)', r'\((a + 2b - 3)(a - 2b + 3)\)', r'Aus den letzten drei Gliedern ein Minus ausklammern, in der Klammer steht dann ein Quadrat:\[ a^2 - (4b^2 - 12b + 9) \]\[ = a^2 - (2b - 3)^2 \]Dritte binomische Formel, die Klammer \(2b - 3\) zählt als ein Ganzes:\[ (a + (2b - 3))(a - (2b - 3)) \]\[ = (a + 2b - 3)(a - 2b + 3) \]', 'a**2 - 4*b**2 + 12*b - 9'),
 ]),

 dict(id='k29', kompetenz=F, stufe='kern', titel='Zuordnen: Womit fängst du an?', rechner=False, lernen='p6',
  auftrag='Du willst den Term vollständig in Faktoren zerlegen. Welcher Eintrag passt als erster Schritt? Einer bleibt übrig.', auswahl=WEGE, teile=[
  t(r'\(25 - 16x^2\)', WEGE[2], r'Die beiden Glieder haben keinen gemeinsamen Faktor. Es ist eine Differenz von zwei Quadraten, \(5^2 - (4x)^2\):\[ (5 + 4x)(5 - 4x) \]', 'weg(-16, 0, 25)'),
  t(r'\(6x^2 - 54\)', WEGE[0], r'\(6\) und \(54\) sind keine Quadratzahlen, aber beide haben den Teiler \(6\). Erst nach dem Ausklammern steht eine Differenz von zwei Quadraten da:\[ 6(x^2 - 9) = 6(x + 3)(x - 3) \]', 'weg(6, 0, -54)', terme=False),
  t(r'\(x^2 + 15x + 36\)', WEGE[3], r'\(36\) ist zwar ein Quadrat, aber \(2 \cdot x \cdot 6 = 12x\) passt nicht zu \(15x\). Gesucht sind zwei Zahlen mit dem Produkt \(36\) und der Summe \(15\), also \(3\) und \(12\):\[ (x + 3)(x + 12) \]', 'weg(1, 15, 36)'),
  t(r'\(x^2 + 4x + 9\)', WEGE[4], r'Für die erste binomische Formel müsste das mittlere Glied \(2 \cdot x \cdot 3 = 6x\) sein. Schreib den Term so:\[ x^2 + 4x + 4 + 5 = (x + 2)^2 + 5 \]Er ist immer mindestens \(5\). Hätte er einen Faktor wie \(x - 1\) oder \(x + 3\), dann wäre er für eine Zahl null.', 'weg(1, 4, 9)'),
 ]),

 dict(id='k30', kompetenz=F, stufe='kern', titel='Aussagen über Faktoren', rechner=False, lernen='p6',
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t(r'Für alle \(x\) gilt \(x^2 + 64 = (x + 8)^2\).', 'Falsch', r'Das doppelte Produkt fehlt: \((x + 8)^2 = x^2 + 16x + 64\). Mit \(x = 1\) steht links \(65\), rechts \(81\). \(x^2 + 64\) lässt sich mit reellen Zahlen nicht zerlegen.', 'gleich(x**2 + 64, (x + 8)**2)'),
  t(r'\((x - 3)(4x + 8)\) ist vollständig in Faktoren zerlegt.', 'Falsch', r'In \(4x + 8\) steckt noch der Faktor \(4\):\[ (x - 3)(4x + 8) = 4(x - 3)(x + 2) \]', 'not gleich((x - 3)*(4*x + 8), 4*(x - 3)*(x + 2))'),
  t(r'\(a - b\) ist ein Faktor von \(b^2 - a^2\).', 'Richtig', r'\(b^2 - a^2 = (b + a)(b - a)\), und \(b - a = -(a - b)\):\[ b^2 - a^2 = -(a + b)(a - b) \]', 'gleich(b**2 - a**2, -(a + b)*(a - b))'),
  t(r'\(x^2 + 10x - 24\) und \(x^2 - 10x + 24\) haben eine gemeinsame Klammer als Faktor.', 'Falsch', r'Beide zerlegen:\[ x^2 + 10x - 24 = (x + 12)(x - 2) \]\[ x^2 - 10x + 24 = (x - 4)(x - 6) \]Keine Klammer kommt zweimal vor.', 'any([k**2 + 10*k - 24 == 0 and k**2 - 10*k + 24 == 0 for k in range(-20, 21)])'),
 ]),

 dict(id='k31', kompetenz=F, stufe='kern', titel='Neun minus ein Quadrat', rechner=False, lernen='p8',
  auftrag=r'Welche Terme sind gleichwertig zu \(9 - (x - 2)^2\)? Es können mehrere sein.', auswahl=['gleichwertig', 'nicht gleichwertig'], teile=[
  t(r'\(13 - x^2\)', 'nicht gleichwertig', r'Hier wurde \((x - 2)^2\) mit \(x^2 - 4\) verwechselt. Richtig ist \((x - 2)^2 = x^2 - 4x + 4\).', "gw('9 - (x - 2)**2', '13 - x**2')"),
  t(r'\(-x^2 + 4x + 5\)', 'gleichwertig', r'Ausmultipliziert, das Minus gilt für alle drei Glieder:\[ 9 - (x^2 - 4x + 4) = -x^2 + 4x + 5 \]', "gw('9 - (x - 2)**2', '-x**2 + 4*x + 5')"),
  t(r'\((5 - x)^2\)', 'nicht gleichwertig', r'Hier wurde \(3^2 - (x - 2)^2\) mit \((3 - (x - 2))^2 = (5 - x)^2\) verwechselt. Probe mit \(x = 2\): Der gegebene Term ist \(9\), dieser hier auch \(9\). Mit \(x = 0\) aber ist er \(9 - 4 = 5\) und dieser hier \(25\). Eine Probe, die stimmt, beweist nichts.', "gw('9 - (x - 2)**2', '(5 - x)**2')"),
  t(r'\((1 + x)(5 - x)\)', 'gleichwertig', r'\(9 = 3^2\), also dritte binomische Formel mit der Klammer \(x - 2\) als Ganzes:\[ (3 + (x - 2))(3 - (x - 2)) = (1 + x)(5 - x) \]', "gw('9 - (x - 2)**2', '(1 + x)*(5 - x)')"),
 ]),

 # ══ 1.3-2 Vertiefung (2 Aufgaben, 6 Teile) ════════════════════════════════════════════════════════
 dict(id='v4', kompetenz=F, stufe='vertiefung', titel='Nicht auf den ersten Blick', rechner=False, lernen='p6',
  auftrag='Zerlege vollständig in Faktoren.', teile=[
  t(r'\((a + b)^2 - 5(a + b) - 24\)', r'\((a + b - 8)(a + b + 3)\)', r'Mit \(u = a + b\) steht da \(u^2 - 5u - 24\). Produkt \(-24\), Summe \(-5\): \((u - 8)(u + 3)\). Zurück einsetzen:\[ (a + b - 8)(a + b + 3) \]', '(a + b)**2 - 5*(a + b) - 24', werte=dict(u='a + b')),
  t(r'\(x^4 - 7x^2 - 18\)', r'\((x + 3)(x - 3)(x^2 + 2)\)', r'\(x^4\) ist das Quadrat von \(x^2\). Zweiklammersatz mit Produkt \(-18\) und Summe \(-7\):\[ (x^2 - 9)(x^2 + 2) \]Die erste Klammer lässt sich weiter zerlegen:\[ (x + 3)(x - 3)(x^2 + 2) \]', 'x**4 - 7*x**2 - 18'),
  t(r'\(k^2x - 25x - 3k^2 + 75\)', r'\((x - 3)(k + 5)(k - 5)\)', r'Je zwei Glieder zusammennehmen:\[ x(k^2 - 25) - 3(k^2 - 25) \]\[ = (k^2 - 25)(x - 3) \]Dazu die dritte binomische Formel:\[ (x - 3)(k + 5)(k - 5) \]', 'k**2*x - 25*x - 3*k**2 + 75'),
  t(r'\(3x^2 + 10x - 8\)', r'\((3x - 2)(x + 4)\)', r'\(3x^2\) entsteht nur aus \(3x \cdot x\), wenn die Zahlen ganz sein sollen. Der Ansatz ist eine Klammer mit \(3x\) und eine mit \(x\). Die Zahlen darin haben das Produkt \(-8\). Durchprobieren, bis das mittlere Glied \(10x\) ist:\[ (3x - 2)(x + 4) \]Kontrolle: \(12x - 2x = 10x\)', '3*x**2 + 10*x - 8'),
 ]),

 dict(id='v5', kompetenz=F, stufe='vertiefung', titel='Damit es sich kürzen lässt', rechner=False, lernen='p7', unbekannte='k',
  auftrag=r'Für welche Zahl \(k\) lässt sich der Bruch zu einem Term ohne Nenner kürzen? Gib auch den gekürzten Term an. Die Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{x^2 + 6x + k}{x + 2}\)', r'\(k = 8\), gekürzt \(x + 4\)', r'Der Zähler muss den Faktor \(x + 2\) haben: \((x + 2)(x + s)\).<br>Die Summe der beiden Zahlen ist \(6\), also ist die zweite Zahl \(4\). Ihr Produkt ist \(k = 2 \cdot 4 = 8\).\[ \frac{(x + 2)(x + 4)}{x + 2} = x + 4 \]', '(2*(6 - 2), x + (6 - 2), gleich((x**2 + 6*x + 8)/(x + 2), x + 4))', terme=False),
  t(r'\(\displaystyle \frac{x^2 + kx - 12}{x - 4}\)', r'\(k = -1\), gekürzt \(x + 3\)', r'Der Zähler muss den Faktor \(x - 4\) haben. Das Produkt der beiden Zahlen ist \(-12\), die eine ist \(-4\), also ist die andere \(3\). Ihre Summe ist \(k = -4 + 3 = -1\).\[ \frac{(x - 4)(x + 3)}{x - 4} = x + 3 \]', '(-4 + (-12)/(-4), x + (-12)/(-4), gleich((x**2 - x - 12)/(x - 4), x + 3))', terme=False),
 ]),

 # ══ Anwendung (6 Aufgaben, 13 Teile) ══════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=U, stufe='anwendung', niveau='einfach', titel='Mit dem Car ins Museum', rechner=False, lernen='p9',
  auftrag=r'Eine Gruppe mietet einen Reisecar für \(720\) CHF. Die Kosten werden gleichmässig auf \(x\) Personen verteilt. Kurz vor der Abfahrt melden sich noch \(4\) weitere Personen an.', teile=[
  t('Um wie viel sinkt der Preis pro Person? Gib einen Term mit einem einzigen Bruchstrich an.', r'\(\displaystyle \frac{2880}{x(x + 4)}\) CHF', r'Preis vorher minus Preis nachher, der Hauptnenner ist \(x(x + 4)\):\[ \frac{720}{x} - \frac{720}{x + 4} \]\[ = \frac{720(x + 4) - 720x}{x(x + 4)} \]\[ = \frac{2880}{x(x + 4)} \]', '720/x - 720/(x + 4)'),
  t(r'Berechne die Ersparnis für \(x = 20\) mit dem Term aus a) und kontrolliere sie mit den beiden Preisen.', r'\(6\) CHF', r'\[ \frac{2880}{20 \cdot 24} = \frac{2880}{480} = 6 \]Kontrolle: Vorher bezahlt jede Person \(\frac{720}{20} = 36\) CHF, nachher \(\frac{720}{24} = 30\) CHF. Das sind \(6\) CHF weniger.', '720/20 - 720/24', terme=False),
 ]),

 dict(id='a2', kompetenz=U, stufe='anwendung', niveau='einfach', titel='Einmal sparen, einmal nicht', rechner=False, lernen='p5',
  auftrag=r'Ein Betrieb braucht pro Jahr die Strommenge \(S\). Im ersten Jahr sinkt der Verbrauch um den Anteil \(q\), im zweiten Jahr steigt er wieder um denselben Anteil. Dabei heisst \(q = 0.3\), dass es \(30\,\%\) sind.', teile=[
  t('Gib den Verbrauch nach zwei Jahren als Term an und schreib ihn ohne Klammern.', r'\(S - Sq^2\)', r'Nach dem ersten Jahr ist der Verbrauch \(S(1 - q)\). Dieser neue Wert wird mit \(1 + q\) multipliziert. Dritte binomische Formel:\[ S(1 - q)(1 + q) = S(1 - q^2) = S - Sq^2 \]', 'S*(1 - q)*(1 + q)'),
  t(r'Liegt der Verbrauch am Schluss über oder unter dem Anfangswert, und um wie viele Prozent bei \(q = 0.3\)?', r'Darunter, um \(9\,\%\)', r'Von \(S\) wird \(Sq^2\) abgezogen, und das ist positiv. Der Verbrauch liegt also unter dem Anfangswert.<br>Bei \(q = 0.3\) ist \(q^2 = 0.09 = 9\,\%\).', '1 - (1 - 0.3)*(1 + 0.3)', werte=dict(q='0.3')),
 ]),

 dict(id='a3', kompetenz=U, stufe='anwendung', niveau='mittel', titel='Ein Raum wird umgebaut', rechner=False, lernen='p4', bild=umbau(), unbekannte='a',
  auftrag=r'Ein quadratischer Raum mit der Seite \(a\) (in Metern, \(a \gt 2\)) wird umgebaut. In der einen Richtung wird er \(3\,\text{m}\) länger, in der anderen \(2\,\text{m}\) kürzer.', teile=[
  t('Um wie viele Quadratmeter ist die neue Fläche grösser als die alte? Gib einen möglichst einfachen Term an.', r'\(a - 6\)', r'Neue Fläche minus alte Fläche:\[ (a + 3)(a - 2) - a^2 \]\[ = a^2 - 2a + 3a - 6 - a^2 \]\[ = a - 6 \]', '(a + 3)*(a - 2) - a**2'),
  t(r'Für welche \(a\) wird die Fläche grösser, für welches bleibt sie gleich? Was heisst das für einen Raum mit \(5\,\text{m}\) Seitenlänge?', r'Grösser für \(a \gt 6\), gleich für \(a = 6\). Der kleine Raum verliert \(1\) Quadratmeter.', r'Am Term \(a - 6\) liest man es ab: Er ist positiv, wenn die Seite länger als \(6\,\text{m}\) ist, und null für \(6\,\text{m}\).<br>Für \(5\,\text{m}\) ist er \(5 - 6 = -1\). Kontrolle: alt \(5 \cdot 5 = 25\), neu \(8 \cdot 3 = 24\).', "(bereich('(a + 3)*(a - 2) > a**2', 'a'), 6, 5*5 - 8*3)", schein=[6], terme=False),
 ]),

 dict(id='a4', kompetenz=U, stufe='anwendung', niveau='mittel', titel='Wärme durch die Wand', rechner=True, lernen=DOPPEL,
  auftrag=r'Eine Wand besteht aus Mauerwerk (Dicke \(a\), Wärmeleitfähigkeit \(p\)) und Dämmung (Dicke \(b\), Wärmeleitfähigkeit \(q\)). Je kleiner \(U\) ist, desto weniger Wärme geht verloren. Ohne den Einfluss der Oberflächen gilt \(\displaystyle U = \frac{1}{\frac{a}{p} + \frac{b}{q}}\).',
  werte=dict(U='1/(a/p + b/q)'), teile=[
  t(r'Schreib \(U\) ohne Doppelbruch.', r'\(\displaystyle U = \frac{pq}{aq + bp}\)', r'Den Nenner auf einen Bruchstrich bringen, der Hauptnenner ist \(pq\):\[ \frac{a}{p} + \frac{b}{q} = \frac{aq + bp}{pq} \]\(U\) ist der Kehrwert davon:\[ U = \frac{pq}{aq + bp} \]', '1/(a/p + b/q)', terme=False),
  t(r'Berechne \(U\) in \(\text{W/(m}^2\text{K)}\) für \(a = 0.3\), \(p = 0.6\), \(b = 0.14\) und \(q = 0.035\) (Dicken in \(\text{m}\), Wärmeleitfähigkeiten in \(\text{W/(m K)}\)). Runde auf zwei Dezimalen.', r'\(U \approx 0.22\)', r'\[ U = \frac{0.6 \cdot 0.035}{0.3 \cdot 0.035 + 0.14 \cdot 0.6} \]\[ U = \frac{0.021}{0.0945} \approx 0.22 \][[0.021÷0.0945|0.2222222222]]', '0.6*0.035/(0.3*0.035 + 0.14*0.6)',
    werte=dict(a='0.3', p='0.6', b='0.14', q='0.035', U='1/(0.3/0.6 + 0.14/0.035)'), terme=False),
 ]),

 dict(id='a5', kompetenz=U, stufe='anwendung', niveau='mittel', titel='Blech pro Inhalt', rechner=False, lernen='p7',
  auftrag=r'Eine geschlossene zylindrische Dose mit dem Radius \(r\) und der Höhe \(h\) hat die Oberfläche \(S = 2\pi r^2 + 2\pi rh\) und das Volumen \(V = \pi r^2h\). Der Quotient \(\frac{S}{V}\) sagt, wie viel Blech es pro Inhalt braucht.',
  werte=dict(S='2*pi*r**2 + 2*pi*r*h', V='pi*r**2*h'), teile=[
  t(r'Vereinfache \(\frac{S}{V}\) so weit wie möglich.', r'\(\displaystyle \frac{2(r + h)}{rh}\)', r'Im Zähler \(2\pi r\) ausklammern, dann mit \(\pi r\) kürzen:\[ \frac{2\pi r^2 + 2\pi rh}{\pi r^2h} \]\[ = \frac{2\pi r(r + h)}{\pi r^2h} \]\[ = \frac{2(r + h)}{rh} \]', '(2*pi*r**2 + 2*pi*r*h)/(pi*r**2*h)'),
  t(r'Bei einer grösseren Dose sind Radius und Höhe doppelt so gross. Wie verändert sich \(\frac{S}{V}\)?', r'Er halbiert sich, der Faktor ist \(\frac{1}{2}\).', r'Im vereinfachten Term \(2r\) statt \(r\) und \(2h\) statt \(h\) einsetzen:\[ \frac{2(2r + 2h)}{2r \cdot 2h} \]\[ = \frac{4(r + h)}{4rh} \]\[ = \frac{r + h}{rh} \]Das ist die Hälfte von vorher. Die grosse Dose braucht pro Liter Inhalt nur halb so viel Blech.',
    '((2*pi*(2*r)**2 + 2*pi*2*r*2*h)/(pi*(2*r)**2*2*h))/((2*pi*r**2 + 2*pi*r*h)/(pi*r**2*h))'),
 ]),

 dict(id='a6', kompetenz=U, stufe='anwendung', niveau='anspruchsvoll', titel='Mit und gegen den Wind', rechner=False, lernen='p9', bedingung='v > w',
  auftrag=r'Ein Kleinflugzeug fliegt eine Strecke \(s\) mit Rückenwind hin und mit Gegenwind zurück. Ohne Wind fliegt es mit der Geschwindigkeit \(v\), der Wind hat die Geschwindigkeit \(w\), und es gilt \(0 \lt w \lt v\). Die ganze Flugzeit ist \(\displaystyle t = \frac{s}{v + w} + \frac{s}{v - w}\).',
  werte=dict(t='s/(v + w) + s/(v - w)'), teile=[
  t(r'Schreib \(t\) mit einem einzigen Bruchstrich und vereinfache.', r'\(\displaystyle t = \frac{2sv}{v^2 - w^2}\)', r'Der Hauptnenner ist \((v + w)(v - w) = v^2 - w^2\):\[ \frac{s}{v + w} + \frac{s}{v - w} \]\[ = \frac{s(v - w) + s(v + w)}{v^2 - w^2} \]\[ = \frac{2sv}{v^2 - w^2} \]', 's/(v + w) + s/(v - w)', terme=False),
  t(r'Berechne \(t\) für \(s = 600\,\text{km}\), \(v = 250\,\text{km/h}\) und \(w = 50\,\text{km/h}\). Kontrolliere mit den Zeiten für Hinflug und Rückflug.', r'\(t = 5\,\text{h}\)', r'\[ t = \frac{2 \cdot 600 \cdot 250}{250^2 - 50^2} \]\[ t = \frac{300\,000}{60\,000} = 5 \]Kontrolle: Der Hinflug dauert \(\frac{600}{300} = 2\) Stunden, der Rückflug \(\frac{600}{200} = 3\) Stunden.', '600/(250 + 50) + 600/(250 - 50)',
    werte=dict(s='600', v='250', w='50', t='600/(250 + 50) + 600/(250 - 50)'), terme=False),
  t(r'Ohne Wind dauert der Flug \(\frac{2s}{v}\). Subtrahiere das von \(t\) und vereinfache. Gleicht der Rückenwind den Gegenwind aus?', r'\(\displaystyle \frac{2sw^2}{v(v^2 - w^2)}\). Nein, mit Wind dauert es länger.', r'Der Hauptnenner ist \(v(v^2 - w^2)\):\[ \frac{2sv}{v^2 - w^2} - \frac{2s}{v} \]\[ = \frac{2sv^2 - 2s(v^2 - w^2)}{v(v^2 - w^2)} \]\[ = \frac{2sw^2}{v(v^2 - w^2)} \]Zähler und Nenner sind positiv, denn \(v \gt w\) und \(w \gt 0\). Mit Wind dauert der Flug also länger. Mit Gegenwind bist du länger unterwegs als mit Rückenwind, darum wiegt er schwerer.', 's/(v + w) + s/(v - w) - 2*s/v', terme=False),
 ]),
]
