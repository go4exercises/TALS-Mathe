r"""Lernpfad 1.1 Terme und ihre Struktur (Schwerpunktfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 1.1 wiederholen.
Abgrenzung: Zahlenmengen, Beträge und Intervalle gehören ins Grundlagenfach (1.1, 1.2), negative und gebrochene Exponenten zu 1.2,
Logarithmen zu 1.3, Gleichungen zu 2.x, Grad, Koeffizienten und Division von Polynomen zu 3.3.
"""
import ast
from math import cos, pi, sin

from kompetenzen_bild import kreis, strecke, vieleck
from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, Raum, figur, name, schrift

SEITE = dict(datei='lernpfade/terme-strukturen.html', nr='1.1', titel='Terme und ihre Struktur', matrix='s1', nav='s1-1',
             lead='33 Aufgaben mit 110 Teilaufgaben, vom Namen eines Terms bis zu Doppelbrüchen und Formeln aus der Technik. Zu jeder '
                  'Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Mit Brüchen rechnen, Potenzen mit natürlichen Exponenten und Quadratwurzeln, zum Beispiel \(\frac{2}{3} : \frac{4}{9} = \frac{3}{2}\) '
                       r'und \(\sqrt{49} = 7\).',
             vorlink=[('Themenseite Algebraische Terme', 'grundlagen/g1-3-algebraische-terme.html'),
                      ('Themenseite Zahlen und Grundoperationen', 'grundlagen/g1-2-zahlen-grundoperationen.html')],
             kurz=['Strukturen erkennen und nutzen'],
             anwendung='Hier stecken die Terme in Formeln und Figuren. Die Umformung zeigt jedes Mal etwas, das man der ersten Fassung nicht ansieht.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[120], vertiefung=[35], zusatz=[20], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '1.1-1'): 81, ('vertiefung', '1.1-1'): 13, ('zusatz', '1.1-1'): 4, ('anwendung', ''): 12}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/terme-strukturen.html#thema={n}') for n in range(1, 11)}
K = '1.1-1'


def art(term):
    """Name eines Terms nach der letzten Operation, unabhängig vom Resultat aus dem Python-Ausdruck gelesen."""
    k = ast.parse(term, mode='eval').body
    return {ast.Add: 'Summe', ast.Sub: 'Differenz', ast.Mult: 'Produkt', ast.Div: 'Quotient', ast.Pow: 'Potenz'}[type(k.op)]


HILFEN = dict(art=art)


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def platten():
    """Drei Plätze: innen n mal n dunkle Platten, rundherum eine Reihe helle, für n = 1, 2, 3."""
    s, x0, unten, teile = 23, 6, 126, []
    for n in (1, 2, 3):
        k = n + 2
        for i in range(k):
            for j in range(k):
                innen = 0 < i < k - 1 and 0 < j < k - 1
                x, y = x0 + i * s, unten - (j + 1) * s
                teile.append(vieleck([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], GRAU, 1.2, '#8a857a' if innen else '#fff'))
        teile.append(name(x0 + k * s / 2, unten + 20, f'n = {n}', SCHWARZ, 15))
        x0 += k * s + 32
    return figur('Drei quadratische Plätze aus Platten. Beim ersten ist innen 1 dunkle Platte, beim zweiten sind es 2 mal 2, beim dritten 3 mal 3. '
                 'Rundherum liegt jedes Mal genau eine Reihe heller Platten.', x0 - 26, 154, *teile)


def rinne():
    """Betonrinne mit U-förmigem Querschnitt: aussen 6x breit und 4x hoch, Rinne 4x breit und 3x tief, 10x lang. x nach vorn, y nach rechts, z nach oben."""
    R = Raum((130, 114), 27, 45, 0.5)
    L = 10
    v = [(L, y, z) for y, z in [(0, 0), (6, 0), (6, 4), (5, 4), (5, 1), (1, 1), (1, 4), (0, 4)]]
    h = lambda y, z: (0, y, z)
    kante = [(v[i], v[(i + 1) % 8]) for i in range(8)] + [(v[i], h(*v[i][1:])) for i in (1, 2, 3, 5, 6, 7)]
    kante += [(h(6, 0), h(6, 4)), (h(6, 4), h(5, 4)), (h(1, 4), h(0, 4)), (h(1, 4), h(1, 1)), (h(1, 1), h(2, 1))]        # hinten am Boden nur bis zur rechten Wand sichtbar
    m = lambda a, b: tuple((p + q) / 2 for p, q in zip(R.p(*a), R.p(*b)))
    schild = [(m(v[0], v[1]), 0, 19, '6x'), (m(v[7], v[0]), -15, 5, '4x'), (m(v[5], v[4]), 0, -8, '4x'), (m(v[3], v[4]), -14, 5, '3x'), (m(v[1], h(6, 0)), 18, 12, '10x')]
    return figur('Schrägbild einer Betonrinne. Der Querschnitt ist aussen 6x breit und 4x hoch. Oben ist in der Mitte eine Rinne ausgespart, 4x breit und 3x tief. '
                 'Die Rinne ist 10x lang.', 300, 236, R.flaeche(*v), R.kanten(*kante), *[name(x + dx, y + dy, w, SCHWARZ, 15) for (x, y), dx, dy, w in schild])


def ring():
    """Rohrquerschnitt mit Aussenradius R und Innenradius r (53 zu 47 wäre zu dünn zum Beschriften: nicht massstäblich)."""
    x, y, a, i = 100, 98, 88, 58
    w1, w2 = 0.62, 3.75                                                                    # Richtungen der beiden Radien
    zeiger = lambda w, r, f: strecke(x, y, x + r * cos(w), y - r * sin(w), f, 2, pfeil=True)
    ringform = (f'<path fill-rule="evenodd" d="M{x - a} {y}a{a} {a} 0 1 0 {2 * a} 0a{a} {a} 0 1 0 {-2 * a} 0ZM{x - i} {y}a{i} {i} 0 1 0 {2 * i} 0a{i} {i} 0 1 0 {-2 * i} 0Z" '
                f'fill="{BLAU}" fill-opacity="0.16"/>')
    return figur('Kreisring: Querschnitt eines Rohrs mit dem Aussenradius R und dem Innenradius r. Die Fläche zwischen den beiden Kreisen ist getönt.', 200, 214,
                 ringform, kreis(x, y, a, BLAU, 2), kreis(x, y, i, BLAU, 2), zeiger(w1, a, ORANGE), zeiger(w2, i, SCHWARZ), kreis(x, y, 2.6, SCHWARZ, 1, SCHWARZ),
                 name(x + 30, y - 32, 'R', ORANGE, 17), name(x - 22, y + 32, 'r', SCHWARZ, 17), schrift(100, 207, 'nicht massstäblich', GRAU))


AUFGABEN = [

 # ══ Kern (22 Aufgaben, 81 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Zuordnen: Wie heisst der Term?', rechner=False, lernen='p1',
  auftrag='Setze in Gedanken Zahlen ein. Der Rechenschritt, den du zuletzt ausführst, gibt dem Term den Namen. Ein Name darf mehrmals vorkommen.',
  auswahl=['Summe', 'Differenz', 'Produkt', 'Quotient', 'Potenz'], teile=[
  t(r'\(5a + 3b \cdot c\)', 'Summe', r'Zuerst \(3b \cdot c\), zuletzt wird addiert.', "art('5*a + 3*b*c') == 'Summe'"),
  t(r'\((4x - 1)^3\)', 'Potenz', r'Zuerst die Klammer, zuletzt wird potenziert. Die Differenz steckt nur im Innern.', "art('(4*x - 1)**3') == 'Potenz'"),
  t(r'\(6y^4\)', 'Produkt', r'Der Exponent gehört nur zu \(y\). Zuerst \(y^4\), zuletzt mal \(6\).', "art('6*y**4') == 'Produkt'"),
  t(r'\(\displaystyle \frac{2r - s}{r + s}\)', 'Quotient', r'Der Bruchstrich wirkt wie eine Klammer: zuerst Zähler und Nenner, zuletzt wird geteilt.', "art('(2*r - s)/(r + s)') == 'Quotient'"),
  t(r'\(p^2 - (q + 1)^2\)', 'Differenz', r'Zuerst beide Quadrate, zuletzt wird subtrahiert.', "art('p**2 - (q + 1)**2') == 'Differenz'"),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='In Worten beschrieben', rechner=False, lernen='p1',
  auftrag=r'Welcher Term passt? \(a\) und \(b\) sind positive Zahlen. Ein Term bleibt übrig.',
  auswahl=[r'\((a + b)^2\)', r'\(a^2 + b^2\)', r'\(2(a - b)\)', r'\(\frac{1}{a + b}\)', r'\(\frac{1}{a} + \frac{1}{b}\)', r'\(a + b^2\)'], teile=[
  t('Die Summe der Quadrate der beiden Zahlen', r'\(a^2 + b^2\)', r'Das erste Wort nennt den letzten Rechenschritt: Es ist eine Summe. Ihre Summanden sind die Quadrate \(a^2\) und \(b^2\).', 'a**2 + b**2'),
  t('Das Quadrat der Summe der beiden Zahlen', r'\((a + b)^2\)', r'Ein Quadrat, darin die Summe. Weil zuerst addiert wird, braucht es die Klammer.', '(a + b)**2'),
  t('Das Doppelte der Differenz der beiden Zahlen', r'\(2(a - b)\)', r'Ein Produkt mit dem Faktor \(2\). Der andere Faktor ist die ganze Differenz.', '2*(a - b)'),
  t('Der Kehrwert der Summe der beiden Zahlen', r'\(\frac{1}{a + b}\)', r'Der Kehrwert ist \(1\) durch das Ganze. Das Ganze ist hier die Summe.', '1/(a + b)'),
  t('Die Summe der Kehrwerte der beiden Zahlen', r'\(\frac{1}{a} + \frac{1}{b}\)', r'Eine Summe aus zwei Kehrwerten. Sie ist nicht dasselbe wie der Kehrwert der Summe: Sind beide Zahlen \(2\), so ist sie \(1\), der andere Term \(\frac{1}{4}\).', '1/a + 1/b'),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Was kommt zuerst?', rechner=False, lernen='p2',
  auftrag='Berechne ohne Taschenrechner.', teile=[
  t(r'\((5 + 2 \cdot 3)^2\)', r'\(121\)', r'Zuerst die ganze Klammer: \((5 + 6)^2 = 11^2 = 121\)', '(5 + 2*3)**2'),
  t(r'\(48 : 8 \cdot 2\)', r'\(12\)', r'Mal und geteilt sind gleichrangig, gerechnet wird von links nach rechts: \(6 \cdot 2 = 12\)', '48/8*2'),
  t(r'\(-5^2 - (-5)^2\)', r'\(-50\)', r'Ohne Klammer gehört das Quadrat nur zur \(5\): \(-5^2 = -25\). Mit Klammer ist \((-5)^2 = 25\).\[ -25 - 25 = -50 \]', '-(5**2) - (-5)**2'),
  t(r'Setze in \(2 \cdot 3^2 + 1\) ein einziges Klammerpaar so, dass der Wert \(20\) ist.', r'\(2 \cdot (3^2 + 1)\)', r'Ohne Klammer ist der Wert \(2 \cdot 9 + 1 = 19\). Zuletzt soll mit \(2\) multipliziert werden, der andere Faktor muss \(10\) sein: \(2 \cdot (9 + 1) = 20\)', '(20, 2*(3**2 + 1) == 20)', terme=False),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Einsetzen', rechner=False, lernen='p2',
  auftrag='Berechne den Wert ohne Taschenrechner.', teile=[
  t(r'\(2x^2 - 7x + 3\) für \(x = -3\)', r'\(42\)', r'Eine negative Zahl kommt beim Einsetzen in Klammern:\[ 2 \cdot (-3)^2 - 7 \cdot (-3) + 3 \]\[ = 18 + 21 + 3 = 42 \]', '2*9 + 21 + 3', werte=dict(x='-3')),
  t(r'\(\displaystyle \frac{ab - b^2}{a + 2b}\) für \(a = 4\) und \(b = -3\)', r'\(\frac{21}{2}\)', r'Zuerst Zähler und Nenner für sich:\[ 4 \cdot (-3) - (-3)^2 = -12 - 9 = -21 \]\[ 4 + 2 \cdot (-3) = -2 \]'
    r'Zuletzt teilen:\[ \frac{-21}{-2} = \frac{21}{2} \]', '(4*-3 - (-3)**2)/(4 + 2*-3)', werte=dict(a='4', b='-3'), terme=False),
  t(r'\(|2u - v| - |v|\) für \(u = -1\) und \(v = 5\)', r'\(2\)', r'Die Betragsstriche wirken wie Klammern: \(|-2 - 5| - |5| = 7 - 5 = 2\)', 'abs(2*-1 - 5) - abs(5)', werte=dict(u='-1', v='5')),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Zusammenfassen', rechner=False, lernen='p3',
  auftrag='Schreib ohne Klammern und fasse so weit wie möglich zusammen.', teile=[
  t(r'\(4a^2b - ab^2 + 3ab^2 - 6a^2b\)', r'\(-2a^2b + 2ab^2\)', r'Gleichartig sind nur Glieder mit genau demselben Variablenteil. \(a^2b\) und \(ab^2\) sind verschieden.\[ (4 - 6)a^2b + (-1 + 3)ab^2 \]\[ = -2a^2b + 2ab^2 \]',
    '4*a**2*b - a*b**2 + 3*a*b**2 - 6*a**2*b'),
  t(r'\(5x^2 - (3x - 2x^2) + 4x\)', r'\(7x^2 + x\)', r'Das Minus vor der Klammer dreht jedes Vorzeichen darin:\[ 5x^2 - 3x + 2x^2 + 4x \]\[ = 7x^2 + x \]', '5*x**2 - (3*x - 2*x**2) + 4*x'),
  t(r'\(9 - (4 - (3m - 7))\)', r'\(3m - 2\)', r'Von innen nach aussen:\[ 9 - (4 - 3m + 7) \]\[ = 9 - (11 - 3m) \]\[ = 9 - 11 + 3m = 3m - 2 \]', '9 - (4 - (3*m - 7))'),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Klammer mal Klammer', rechner=False, lernen='p4',
  auftrag='Verwandle in eine Summe und fasse zusammen.', teile=[
  t(r'\((2a - b + 3)(a + 2b)\)', r'\(2a^2 + 3ab - 2b^2 + 3a + 6b\)', r'Jedes Glied mit jedem, drei mal zwei Glieder gibt sechs Produkte:\[ 2a^2 + 4ab - ab - 2b^2 + 3a + 6b \]\[ = 2a^2 + 3ab - 2b^2 + 3a + 6b \]', '(2*a - b + 3)*(a + 2*b)'),
  t(r'\(-x(x - 2)(x + 7)\)', r'\(-x^3 - 5x^2 + 14x\)', r'Zuerst die beiden Klammern, dann mal \(-x\):\[ -x(x^2 + 7x - 2x - 14) \]\[ = -x(x^2 + 5x - 14) \]\[ = -x^3 - 5x^2 + 14x \]', '-x*(x - 2)*(x + 7)'),
  t(r'\((x + 5)^2 - (x - 3)(x + 4)\)', r'\(9x + 37\)', r'Das Minus gilt für das ganze Produkt. Darum bleibt es zuerst in Klammern:\[ x^2 + 10x + 25 - (x^2 + x - 12) \]\[ = x^2 + 10x + 25 - x^2 - x + 12 \]\[ = 9x + 37 \]', '(x + 5)**2 - (x - 3)*(x + 4)'),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Besondere Produkte', rechner=False, lernen='p5',
  auftrag='Verwandle in eine Summe.', teile=[
  t(r'\((4x + 3y)^2\)', r'\(16x^2 + 24xy + 9y^2\)', r'Erste binomische Formel. Das Mittelglied ist das doppelte Produkt: \(2 \cdot 4x \cdot 3y = 24xy\)', '(4*x + 3*y)**2'),
  t(r'\((-2k - 5)^2\)', r'\(4k^2 + 20k + 25\)', r'Ein Quadrat ändert sich nicht, wenn man das Vorzeichen der ganzen Klammer dreht:\[ (-2k - 5)^2 = (2k + 5)^2 \]\[ = 4k^2 + 20k + 25 \]', '(-2*k - 5)**2'),
  t(r'\((x^2 + 7)(7 - x^2)\)', r'\(49 - x^4\)', r'Anders geordnet steht die dritte binomische Formel da:\[ (7 + x^2)(7 - x^2) \]\[ = 7^2 - (x^2)^2 = 49 - x^4 \]', '(x**2 + 7)*(7 - x**2)'),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Was fehlt?', rechner=False, lernen='p5',
  lang=True, auftrag=r'Die Gleichung soll für jedes \(x\) stimmen. Bestimme die Zahlen \(A\) und \(B\).', teile=[
  t(r'\((x + A)^2 = x^2 + 14x + B\)', r'\(A = 7\), \(B = 49\)', r'Das Mittelglied ist \(2 \cdot x \cdot A = 14x\), also \(A = 7\). Dann ist \(B = 7^2 = 49\).', '(14/2, (14/2)**2)'),
  t(r'\((2x - A)^2 + B = 4x^2 - 12x + 14\)', r'\(A = 3\), \(B = 5\)', r'Aus dem Mittelglied \(2 \cdot 2x \cdot A = 12x\) folgt \(A = 3\). Das Quadrat liefert \(4x^2 - 12x + 9\). Bis \(14\) fehlen noch \(B = 14 - 9 = 5\).', '(12/(2*2), 14 - (12/(2*2))**2)'),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Aus der Summe ein Produkt', rechner=False, lernen='p6',
  auftrag='Klammere so viel wie möglich aus, in b) so, dass in der Klammer nur noch ganze Zahlen vorkommen.', teile=[
  t(r'\(12x^2y - 18xy^2\)', r'\(6xy(2x - 3y)\)', r'Der grösste gemeinsame Faktor ist \(6xy\).', '12*x**2*y - 18*x*y**2'),
  t(r'\(\frac{3}{8}r - \frac{1}{4}s\)', r'\(\frac{1}{8}(3r - 2s)\)', r'\(\frac{1}{8}\) ausklammern, denn \(\frac{1}{4} = \frac{2}{8} = \frac{1}{8} \cdot 2\).', '3*r/8 - s/4'),
  t(r'\(y(m - n) + 5(n - m)\)', r'\((m - n)(y - 5)\)', r'Die Klammern unterscheiden sich nur im Vorzeichen: \(n - m = -(m - n)\)\[ y(m - n) - 5(m - n) \]\[ = (m - n)(y - 5) \]', 'y*(m - n) + 5*(n - m)'),
  t(r'\(6xy - 9x + 2y - 3\)', r'\((2y - 3)(3x + 1)\)', r'Die vier Glieder haben keinen gemeinsamen Faktor. Zwei und zwei zusammennehmen:\[ 3x(2y - 3) + 1 \cdot (2y - 3) \]\[ = (2y - 3)(3x + 1) \]', '6*x*y - 9*x + 2*y - 3'),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='In möglichst viele Faktoren', rechner=False, lernen='p6',
  auftrag='Zerlege vollständig in Faktoren.', teile=[
  t(r'\(16a^2 - 56ab + 49b^2\)', r'\((4a - 7b)^2\)', r'Die Quadratglieder gehören zu \(4a\) und \(7b\). Das Mittelglied passt: \(2 \cdot 4a \cdot 7b = 56ab\). Zweite binomische Formel.', '16*a**2 - 56*a*b + 49*b**2'),
  t(r'\(x^2 + 3x - 40\)', r'\((x + 8)(x - 5)\)', r'Zweiklammersatz: Gesucht sind zwei Zahlen mit Produkt \(-40\) und Summe \(3\). Das sind \(8\) und \(-5\).', 'x**2 + 3*x - 40'),
  t(r'\(2x^3 + 20x^2 + 50x\)', r'\(2x(x + 5)^2\)', r'Zuerst ausklammern, dann die erste binomische Formel:\[ 2x(x^2 + 10x + 25) = 2x(x + 5)^2 \]', '2*x**3 + 20*x**2 + 50*x'),
  t(r'\(81 - t^4\)', r'\((9 + t^2)(3 + t)(3 - t)\)', r'Zweimal die dritte binomische Formel:\[ (9 + t^2)(9 - t^2) \]\[ = (9 + t^2)(3 + t)(3 - t) \]Die Summe \(9 + t^2\) lässt sich nicht weiter zerlegen.', '81 - t**4'),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Stimmt das immer?', rechner=False, lernen='p8',
  auftrag='Richtig oder falsch? Gemeint ist: für alle positiven Werte der Variablen. Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\((-3ab)^2 = 9a^2b^2\)', 'Richtig', r'In der Klammer steht ein Produkt. Das Quadrat verteilt sich auf jeden Faktor, auch auf \(-3\).', 'gleich((-3*a*b)**2, 9*a**2*b**2)'),
  t(r'\((x - 6)^2 = x^2 - 36\)', 'Falsch', r'In der Klammer steht eine Differenz, das Mittelglied fehlt: \((x - 6)^2 = x^2 - 12x + 36\). Gegenbeispiel \(x = 10\): links \(16\), rechts \(64\).', 'gleich((x - 6)**2, x**2 - 36)', werte=dict(x='10')),
  t(r'\(\sqrt{x^2 + 36} = x + 6\)', 'Falsch', r'Die Wurzel verteilt sich nicht auf Summanden. Gegenbeispiel \(x = 8\): \(\sqrt{64 + 36} = 10\), aber \(8 + 6 = 14\).', 'gleich(sqrt(x**2 + 36), x + 6)', werte=dict(x='8')),
  t(r'\(\displaystyle \frac{1}{a} + \frac{1}{b} = \frac{1}{a + b}\)', 'Falsch', r'Nenner werden nicht addiert. Richtig ist \(\frac{1}{a} + \frac{1}{b} = \frac{a + b}{ab}\). Gegenbeispiel \(a = 1\), \(b = 1\): links \(2\), rechts \(\frac{1}{2}\).', 'gleich(1/a + 1/b, 1/(a + b))'),
  t(r'Haben zwei Terme für \(x = 1\) denselben Wert und auch für \(x = 2\), dann sind sie für jedes \(x\) gleich.', 'Falsch',
    r'Treffer beweisen nichts. Gegenbeispiel: \(x^2 + 2\) und \(3x\) sind für \(x = 1\) beide \(3\) und für \(x = 2\) beide \(6\). Für \(x = 3\) sind es \(11\) und \(9\).', '(1**2 + 2 == 3*1 and 2**2 + 2 == 3*2) and 3**2 + 2 == 3*3', werte=dict(x=['1', '2', '3'])),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Geschickt statt lang', rechner=False, lernen='p5',
  auftrag='Berechne ohne Taschenrechner. Forme zuerst so um, dass die Rechnung einfach wird.', teile=[
  t(r'\(38 \cdot 42\)', r'\(1596\)', r'Beide Zahlen liegen gleich weit von \(40\) entfernt:\[ (40 - 2)(40 + 2) = 1600 - 4 = 1596 \]', '38*42'),
  t(r'\(62^2 - 38^2\)', r'\(2400\)', r'Differenz zweier Quadrate:\[ (62 + 38)(62 - 38) = 100 \cdot 24 = 2400 \]', '62**2 - 38**2'),
  t(r'\(x^2 - 22x + 121\) für \(x = 61\)', r'\(2500\)', r'Zuerst als Quadrat schreiben, dann einsetzen:\[ (x - 11)^2 = 50^2 = 2500 \]', '61**2 - 22*61 + 121', werte=dict(x='61')),
 ]),

 dict(id='k13', kompetenz=K, stufe='kern', titel='So einfach wie möglich', rechner=False, lernen='p7',
  auftrag=r'Vereinfache so weit wie möglich. Gib bei b) bis e) an, für welche \(x\) der ursprüngliche Term nicht definiert ist. In a) sind \(a\) und \(b\) nicht null.', teile=[
  t(r'\(\displaystyle \frac{15a^3b}{20ab^2}\)', r'\(\displaystyle \frac{3a^2}{4b}\)', r'Zähler und Nenner sind Produkte. Gemeinsame Faktoren sind \(5\), \(a\) und \(b\).', '15*a**3*b/(20*a*b**2)'),
  t(r'\(\displaystyle \frac{(x^2 - 4)^2}{(x + 2)^2}\)', r'\((x - 2)^2\), nicht definiert für \(-2\)', r'Im Zähler steht das Quadrat eines Produkts, es verteilt sich auf die Faktoren:\[ \frac{(x + 2)^2(x - 2)^2}{(x + 2)^2} = (x - 2)^2 \]Der ursprüngliche Nenner \((x + 2)^2\) ist null für \(x = -2\).', '((x**2 - 4)**2/(x + 2)**2, -2)'),
  t(r'\(\displaystyle \frac{5x - 20}{4x - x^2}\)', r'\(-\frac{5}{x}\), nicht definiert für \(0\) und \(4\)', r'Zähler und Nenner faktorisieren:\[ \frac{5(x - 4)}{x(4 - x)} \]Die Klammern sind Gegenzahlen: \(4 - x = -(x - 4)\)\[ \frac{5(x - 4)}{-x(x - 4)} = -\frac{5}{x} \]Der ursprüngliche Nenner \(x(4 - x)\) ist null für \(x = 0\) und \(x = 4\).',
    '((5*x - 20)/(4*x - x**2), 0, 4)'),
  t(r'\(\displaystyle \frac{x^2 + 3x - 28}{x^2 - 16}\)', r'\(\frac{x + 7}{x + 4}\), nicht definiert für \(4\) und \(-4\)', r'Zähler mit dem Zweiklammersatz, Nenner mit der dritten binomischen Formel:\[ \frac{(x + 7)(x - 4)}{(x + 4)(x - 4)} = \frac{x + 7}{x + 4} \]Hier ist Schluss: \(x\) ist oben und unten ein Summand, kein Faktor. Der ursprüngliche Nenner ist null für \(x = 4\) und \(x = -4\).',
    '((x**2 + 3*x - 28)/(x**2 - 16), 4, -4)'),
  t(r'\(\displaystyle \frac{x^3 - x^2 + 6x - 6}{3x - 3}\)', r'\(\displaystyle \frac{x^2 + 6}{3}\), nicht definiert für \(1\)', r'Im Zähler zwei und zwei Glieder zusammennehmen: \(x^2(x - 1) + 6(x - 1)\). Der gemeinsame Faktor ist \(x - 1\), der Zähler wird zu \((x - 1)(x^2 + 6)\).<br>Dann kürzen:\[ \frac{(x - 1)(x^2 + 6)}{3(x - 1)} = \frac{x^2 + 6}{3} \]Der ursprüngliche Nenner \(3(x - 1)\) ist null für \(x = 1\).',
    '((x**3 - x**2 + 6*x - 6)/(3*x - 3), 1)'),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Eine Klammer ist bekannt', rechner=False, lernen='p6',
  auftrag=r'Es gilt \(x^3 - 4x^2 + x + 6 = (x - 2)(x^2 + Ax + B)\) mit zwei ganzen Zahlen \(A\) und \(B\).', teile=[
  t(r'Bestimme \(A\) und \(B\).', r'\(A = -2\), \(B = -3\)', r'Denke dir die rechte Seite ausmultipliziert und vergleiche mit links.<br>Die Zahl ohne \(x\) ist \(-2 \cdot B = 6\), also \(B = -3\).<br>Vor \(x^2\) steht rechts \(A - 2\) und links \(-4\). Aus \(A - 2 = -4\) folgt \(A = -2\).<br>'
    r'Probe mit dem Glied mit \(x\): \(B - 2A = -3 + 4 = 1\), wie links.', '(-4 + 2, 6/-2, gleich(x**3 - 4*x**2 + x + 6, (x - 2)*(x**2 - 2*x - 3)))', werte=dict(A='-2', B='-3')),
  t(r'Zerlege \(x^3 - 4x^2 + x + 6\) vollständig in Faktoren.', r'\((x - 2)(x + 1)(x - 3)\)', r'Die zweite Klammer mit dem Zweiklammersatz weiter zerlegen (Produkt \(-3\), Summe \(-2\)):\[ (x - 2)(x^2 - 2x - 3) \]\[ = (x - 2)(x + 1)(x - 3) \]', 'x**3 - 4*x**2 + x + 6'),
  t(r'Vereinfache \(\displaystyle \frac{2x^3 - 8x^2 + 2x + 12}{2x - 4}\) für \(x \neq 2\).', r'\(x^2 - 2x - 3\)', r'Oben und unten \(2\) ausklammern und kürzen. Oben bleibt der Term von vorhin:\[ \frac{x^3 - 4x^2 + x + 6}{x - 2} \]\[ = \frac{(x - 2)(x^2 - 2x - 3)}{x - 2} \]\[ = x^2 - 2x - 3 \]', '(2*x**3 - 8*x**2 + 2*x + 12)/(2*x - 4)'),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Ein Fehler im Heft', rechner=False, lernen='p7',
  auftrag='In jedem Heft steckt ein Fehler. Erkläre ihn und gib das richtige Resultat an.', teile=[
  t(r'\(\displaystyle \frac{x^2 + 4x}{x}\) wird zu \(x^2 + 4\)', r'\(x + 4\)', r'Gekürzt wurde nur aus dem zweiten Summanden. Der Nenner teilt den ganzen Zähler, darum zuerst ausklammern:\[ \frac{x(x + 4)}{x} = x + 4 \]', '(x**2 + 4*x)/x'),
  t(r'\(\displaystyle \frac{(x + 2) + 5}{x + 2}\) wird zu \(5\)', r'\(\frac{x + 7}{x + 2}\)', r'\((x + 2)\) ist im Zähler ein Summand, kein Faktor. Es gibt nichts zu kürzen, nur zusammenzufassen:\[ \frac{x + 2 + 5}{x + 2} = \frac{x + 7}{x + 2} \]', '(x + 2 + 5)/(x + 2)'),
  t(r'\(\displaystyle 5 - \frac{x - 3}{2}\) wird zu \(\displaystyle \frac{10 - x - 3}{2}\)', r'\(\frac{13 - x}{2}\)', r'Der Bruchstrich wirkt wie eine Klammer. Das Minus davor dreht beide Vorzeichen im Zähler:\[ \frac{10 - (x - 3)}{2} = \frac{10 - x + 3}{2} \]\[ = \frac{13 - x}{2} \]', '5 - (x - 3)/2'),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Neuer Nenner, gleicher Wert', rechner=False, lernen='p9',
  auftrag='Schreib den Bruch mit dem angegebenen Nenner. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{a}{a - 2}\), neuer Nenner \(a^2 - 4\)', r'\(\displaystyle \frac{a^2 + 2a}{a^2 - 4}\)', r'\(a^2 - 4 = (a - 2)(a + 2)\), es fehlt der Faktor \(a + 2\):\[ \frac{a(a + 2)}{(a - 2)(a + 2)} = \frac{a^2 + 2a}{a^2 - 4} \]', 'a/(a - 2)'),
  t(r'\(\displaystyle \frac{5}{3 - t}\), neuer Nenner \(t^2 - 3t\)', r'\(\displaystyle \frac{-5t}{t^2 - 3t}\)', r'\(t^2 - 3t = t(t - 3) = -t(3 - t)\). Zähler und Nenner mit \(-t\) erweitern:\[ \frac{5 \cdot (-t)}{(3 - t) \cdot (-t)} = \frac{-5t}{t^2 - 3t} \]', '5/(3 - t)'),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Auf einen Bruchstrich', rechner=False, lernen='p9',
  auftrag='Schreib als einen einzigen Bruch oder als Zahl und kürze so weit wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{5}{6x} - \frac{3}{4x}\)', r'\(\frac{1}{12x}\)', r'Der Hauptnenner ist \(12x\):\[ \frac{10}{12x} - \frac{9}{12x} = \frac{1}{12x} \]', '5/(6*x) - 3/(4*x)'),
  t(r'\(\displaystyle \frac{2}{a} + \frac{3}{a + 1}\)', r'\(\frac{5a + 2}{a(a + 1)}\)', r'Die Nenner haben keinen gemeinsamen Faktor, der Hauptnenner ist ihr Produkt:\[ \frac{2(a + 1) + 3a}{a(a + 1)} = \frac{5a + 2}{a(a + 1)} \]', '2/a + 3/(a + 1)'),
  t(r'\(\displaystyle x + 1 - \frac{x^2}{x + 2}\)', r'\(\frac{3x + 2}{x + 2}\)', r'Den vorderen Teil \(x + 1\) als Bruch mit dem Nenner \(x + 2\) schreiben:\[ \frac{(x + 1)(x + 2) - x^2}{x + 2} \]\[ = \frac{x^2 + 3x + 2 - x^2}{x + 2} \]\[ = \frac{3x + 2}{x + 2} \]', 'x + 1 - x**2/(x + 2)'),
  t(r'\(\displaystyle \frac{x}{x - 3} - \frac{18}{x^2 - 9}\)', r'\(\frac{x + 6}{x + 3}\)', r'\(x^2 - 9 = (x + 3)(x - 3)\) ist der Hauptnenner:\[ \frac{x(x + 3) - 18}{(x + 3)(x - 3)} \]\[ = \frac{x^2 + 3x - 18}{(x + 3)(x - 3)} \]Den Zähler zerlegen und kürzen:\[ \frac{(x + 6)(x - 3)}{(x + 3)(x - 3)} = \frac{x + 6}{x + 3} \]', 'x/(x - 3) - 18/(x**2 - 9)'),
  t(r'\(\displaystyle \frac{4x^2}{x^2 - 1} + \frac{3x^2 + 1}{(1 + x)(1 - x)}\)', r'\(1\)', r'Der zweite Nenner ist \(1 - x^2 = -(x^2 - 1)\). Das Minus vor den Bruch nehmen:\[ \frac{4x^2}{x^2 - 1} - \frac{3x^2 + 1}{x^2 - 1} \]\[ = \frac{4x^2 - 3x^2 - 1}{x^2 - 1} \]\[ = \frac{x^2 - 1}{x^2 - 1} = 1 \]', '4*x**2/(x**2 - 1) + (3*x**2 + 1)/((1 + x)*(1 - x))'),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Mal und geteilt', rechner=False, lernen='p7',
  auftrag='Vereinfache so weit wie möglich. Alle Nenner und Divisoren sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{x^2 - 4x}{6} : (x^2 - 16)\)', r'\(\frac{x}{6(x + 4)}\)', r'Durch \(x^2 - 16\) teilen heisst, den Nenner damit multiplizieren. Zuerst faktorisieren, dann kürzen:\[ \frac{x(x - 4)}{6(x + 4)(x - 4)} = \frac{x}{6(x + 4)} \]', '(x**2 - 4*x)/6/(x**2 - 16)'),
  t(r'\(\displaystyle \frac{a^2 - b^2}{4ab} : \frac{a - b}{2b}\)', r'\(\frac{a + b}{2a}\)', r'Durch einen Bruch teilen heisst mit dem Kehrwert multiplizieren:\[ \frac{(a + b)(a - b)}{4ab} \cdot \frac{2b}{a - b} \]\[ = \frac{(a + b) \cdot 2b}{4ab} = \frac{a + b}{2a} \]', '(a**2 - b**2)/(4*a*b) / ((a - b)/(2*b))'),
  t(r'\(\displaystyle \left(\frac{1}{x} - \frac{1}{3}\right) \cdot \frac{6x}{3 - x}\)', r'\(2\)', r'Zuerst die Klammer, Hauptnenner \(3x\):\[ \frac{1}{x} - \frac{1}{3} = \frac{3 - x}{3x} \]Dann multiplizieren und kürzen:\[ \frac{3 - x}{3x} \cdot \frac{6x}{3 - x} = \frac{6x}{3x} = 2 \]', '(1/x - 1/3)*6*x/(3 - x)', terme=False),
 ]),

 dict(id='k19', kompetenz=K, stufe='kern', titel='Brüche im Bruch', rechner=False, lernen='p10',
  auftrag='Schreib ohne Doppelbruch und so einfach wie möglich. Alle Nenner sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{\frac{2}{5} + \frac{1}{2}}{\frac{3}{4}}\)', r'\(\frac{6}{5}\)', r'Zuerst der Zähler: \(\frac{2}{5} + \frac{1}{2} = \frac{9}{10}\). Dann mit dem Kehrwert des Nenners multiplizieren:\[ \frac{9}{10} \cdot \frac{4}{3} = \frac{36}{30} = \frac{6}{5} \]', '(2/5 + 1/2)/(3/4)'),
  t(r'\(\displaystyle \frac{\frac{a}{b} + 1}{\frac{a}{b} - 1}\)', r'\(\frac{a + b}{a - b}\)', r'Zähler und Nenner mit \(b\) erweitern, dann verschwinden die kleinen Brüche:\[ \frac{\left(\frac{a}{b} + 1\right) \cdot b}{\left(\frac{a}{b} - 1\right) \cdot b} = \frac{a + b}{a - b} \]', '(a/b + 1)/(a/b - 1)'),
  t(r'\(\displaystyle \frac{x - \frac{9}{x}}{1 + \frac{3}{x}}\)', r'\(x - 3\)', r'Mit \(x\) erweitern, dann faktorisieren und kürzen:\[ \frac{x^2 - 9}{x + 3} = \frac{(x + 3)(x - 3)}{x + 3} \]\[ = x - 3 \]', '(x - 9/x)/(1 + 3/x)'),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Gleiches Muster, anderer Inhalt', rechner=False, lernen='p10',
  auftrag='Schreib a) bis c) als Produkt mit möglichst vielen Faktoren. Vereinfache d) so weit wie möglich.', teile=[
  t(r'\((3x - 2)^2 - 25\)', r'\(3(x + 1)(3x - 7)\)', r'Mit \(u = 3x - 2\) steht da \(u^2 - 5^2 = (u + 5)(u - 5)\). Zurück einsetzen:\[ (3x - 2 + 5)(3x - 2 - 5) \]\[ = (3x + 3)(3x - 7) \]\[ = 3(x + 1)(3x - 7) \]', '(3*x - 2)**2 - 25', werte=dict(u='3*x - 2')),
  t(r'\((a + b)^2 - 4a - 4b\)', r'\((a + b)(a + b - 4)\)', r'In den letzten beiden Gliedern steckt dieselbe Summe: \(-4a - 4b = -4(a + b)\)\[ (a + b)^2 - 4(a + b) \]\[ = (a + b)(a + b - 4) \]', '(a + b)**2 - 4*a - 4*b'),
  t(r'\(x^4 - 29x^2 + 100\)', r'\((x + 2)(x - 2)(x + 5)(x - 5)\)', r'Mit \(u = x^2\) steht da \(u^2 - 29u + 100\). Zweiklammersatz: \((u - 4)(u - 25)\). Zurück einsetzen:\[ (x^2 - 4)(x^2 - 25) \]Beide Klammern mit der dritten binomischen Formel weiter zerlegen:\[ (x + 2)(x - 2)(x + 5)(x - 5) \]', 'x**4 - 29*x**2 + 100', werte=dict(u='x**2')),
  t(r'\(\displaystyle \frac{1 - \sin^2(\alpha)}{1 - \sin(\alpha)}\) für \(\sin(\alpha) \neq 1\)', r'\(1 + \sin(\alpha)\)', r'Mit \(u = \sin(\alpha)\) steht im Zähler \(1 - u^2 = (1 + u)(1 - u)\):\[ \frac{(1 + u)(1 - u)}{1 - u} = 1 + u \]\[ = 1 + \sin(\alpha) \]', '(1 - sin(0.7)**2)/(1 - sin(0.7))', werte=dict(alpha='0.7', u='sin(0.7)')),
 ]),

 dict(id='k21', kompetenz=K, stufe='kern', titel='Buchstaben im Exponenten', rechner=False, lernen='p10',
  auftrag=r'Vereinfache so weit wie möglich. \(n\) ist eine natürliche Zahl, alle Basen, Nenner und Divisoren sind ungleich null. Zur Erinnerung: \(a^{2n} = \left(a^n\right)^2\), \(a^{n + 1} = a^n \cdot a\) und \(a^0 = 1\).', teile=[
  t(r'\(\displaystyle \frac{x^{2n} - 5x^n}{x^{2n} - 25}\)', r'\(\displaystyle \frac{x^n}{x^n + 5}\)', r'Mit \(u = x^n\) ist \(x^{2n} = u^2\):\[ \frac{u^2 - 5u}{u^2 - 25} = \frac{u(u - 5)}{(u + 5)(u - 5)} \]\[ = \frac{u}{u + 5} = \frac{x^n}{x^n + 5} \]', '(x**(2*n) - 5*x**n)/(x**(2*n) - 25)', werte=dict(u='x**n')),
  t(r'\(\displaystyle \frac{a^{2n} - 9}{2a^{2n} - 12a^n + 18}\)', r'\(\displaystyle \frac{a^n + 3}{2(a^n - 3)}\)', r'Im Nenner zuerst \(2\) ausklammern, dann ist \(a^{2n} - 6a^n + 9\) ein Quadrat. Im Zähler steht die dritte binomische Formel:\[ \frac{(a^n + 3)(a^n - 3)}{2(a^n - 3)^2} = \frac{a^n + 3}{2(a^n - 3)} \]', '(a**(2*n) - 9)/(2*a**(2*n) - 12*a**n + 18)'),
  t(r'\(\displaystyle \frac{a^{n + 2} - 9a^n}{a^{n + 1} + 3a^n}\)', r'\(a - 3\)', r'Oben und unten ist \(a^n\) ein gemeinsamer Faktor, denn \(a^{n + 2} = a^n \cdot a^2\):\[ \frac{a^n(a^2 - 9)}{a^n(a + 3)} \]\[ = \frac{(a + 3)(a - 3)}{a + 3} = a - 3 \]', '(a**(n + 2) - 9*a**n)/(a**(n + 1) + 3*a**n)'),
  t(r'\(\displaystyle \frac{4a^n - 4b^n}{b^{2n} - a^{2n}}\)', r'\(\displaystyle - \frac{4}{a^n + b^n}\)', r'\[ \frac{4(a^n - b^n)}{(b^n + a^n)(b^n - a^n)} \]Die Differenzen sind Gegenzahlen, \(b^n - a^n = -(a^n - b^n)\). Beim Kürzen bleibt \(-1\):\[ -\frac{4}{a^n + b^n} \]', '(4*a**n - 4*b**n)/(b**(2*n) - a**(2*n))'),
  t(r'\(\displaystyle \frac{x^{n + 1} - x}{y^2 + 3y} : \frac{x^n - x^0}{y + 3}\)', r'\(\frac{x}{y}\)', r'\(x^0 = 1\) und \(x^{n + 1} = x^n \cdot x\). Mit dem Kehrwert multiplizieren und faktorisieren:\[ \frac{x(x^n - 1)}{y(y + 3)} \cdot \frac{y + 3}{x^n - 1} = \frac{x}{y} \]', '(x**(n + 1) - x)/(y**2 + 3*y)/((x**n - 1)/(y + 3))'),
 ]),

 dict(id='k22', kompetenz=K, stufe='kern', titel='Unter der Wurzel', rechner=False, lernen='p8',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(a \gt b \gt 1\).', teile=[
  t(r'\(\sqrt{(3a + 1)^2 - 12a}\)', r'\(3a - 1\)', r'Unter der Wurzel steht eine Differenz. Die Wurzel darf man nicht Glied für Glied ziehen. Zuerst ausmultiplizieren und zusammenfassen:\[ 9a^2 + 6a + 1 - 12a = 9a^2 - 6a + 1 \]Das ist wieder ein Quadrat:\[ \sqrt{(3a - 1)^2} = 3a - 1 \]Wegen \(a \gt 1\) ist \(3a - 1\) positiv.', 'sqrt((3*a + 1)**2 - 12*a)', terme=False, bedingung='a > 1'),
  t(r'\(\displaystyle \frac{a - b}{\sqrt{a} + \sqrt{b}}\)', r'\(\sqrt{a} - \sqrt{b}\)', r'Auch \(a\) ist ein Quadrat, nämlich \(\left(\sqrt{a}\right)^2\). Dritte binomische Formel im Zähler:\[ \frac{\left(\sqrt{a} + \sqrt{b}\right)\left(\sqrt{a} - \sqrt{b}\right)}{\sqrt{a} + \sqrt{b}} \]\[ = \sqrt{a} - \sqrt{b} \]', '(a - b)/(sqrt(a) + sqrt(b))', bedingung='a > b > 1'),
  t(r'\(\displaystyle \frac{\sqrt{4a^2 - 4ab + b^2}}{4a^2 - b^2}\)', r'\(\frac{1}{2a + b}\)', r'Der Zähler ist \(\sqrt{(2a - b)^2} = 2a - b\), denn wegen \(a \gt b\) ist \(2a - b\) positiv. Den Nenner zerlegen und kürzen:\[ \frac{2a - b}{(2a + b)(2a - b)} = \frac{1}{2a + b} \]', 'sqrt(4*a**2 - 4*a*b + b**2)/(4*a**2 - b**2)', bedingung='a > b > 1'),
  t(r'\(\sqrt{\sqrt{a} + \sqrt{b}} \cdot \sqrt{\sqrt{a} - \sqrt{b}}\)', r'\(\sqrt{a - b}\)', r'Aus zwei Wurzeln eine machen, denn die Wurzel verteilt sich auf Faktoren:\[ \sqrt{\left(\sqrt{a} + \sqrt{b}\right)\left(\sqrt{a} - \sqrt{b}\right)} \]Dritte binomische Formel unter der Wurzel:\[ \sqrt{\left(\sqrt{a}\right)^2 - \left(\sqrt{b}\right)^2} = \sqrt{a - b} \]', 'sqrt(sqrt(a) + sqrt(b))*sqrt(sqrt(a) - sqrt(b))', bedingung='a > b > 1'),
 ]),

 # ══ Vertiefung (4 Aufgaben, 13 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Zerlegen in mehreren Schritten', rechner=False, lernen='p6',
  auftrag='Zerlege vollständig in Faktoren.', teile=[
  t(r'\(a^2 - 3ab - 28b^2\)', r'\((a + 4b)(a - 7b)\)', r'Zweiklammersatz mit zwei Variablen: Produkt \(-28\), Summe \(-3\). Das sind \(4\) und \(-7\), je mal \(b\).', 'a**2 - 3*a*b - 28*b**2'),
  t(r'\(6x^2 - 7x - 3\)', r'\((2x - 3)(3x + 1)\)', r'Vor \(x^2\) steht nicht \(1\). Das Mittelglied so aufteilen, dass sich zwei Paare bilden lassen. Gesucht sind zwei Zahlen mit Summe \(-7\) und Produkt \(6 \cdot (-3) = -18\): \(-9\) und \(2\).'
    r'\[ 6x^2 - 9x + 2x - 3 \]\[ = 3x(2x - 3) + 1 \cdot (2x - 3) \]\[ = (2x - 3)(3x + 1) \]', '6*x**2 - 7*x - 3'),
  t(r'\(x^2 - 6xy + 9y^2 - 16\)', r'\((x - 3y + 4)(x - 3y - 4)\)', r'Die ersten drei Glieder sind ein Quadrat. Dann ist es eine Differenz zweier Quadrate:\[ (x - 3y)^2 - 4^2 \]\[ = (x - 3y + 4)(x - 3y - 4) \]', 'x**2 - 6*x*y + 9*y**2 - 16'),
  t(r'\(5x^3 - 5x^2 - 45x + 45\)', r'\(5(x - 1)(x + 3)(x - 3)\)', r'Ausklammern, paarweise zusammennehmen, dritte binomische Formel:\[ 5(x^3 - x^2 - 9x + 9) \]\[ = 5\left(x^2(x - 1) - 9(x - 1)\right) \]\[ = 5(x - 1)(x^2 - 9) \]\[ = 5(x - 1)(x + 3)(x - 3) \]', '5*x**3 - 5*x**2 - 45*x + 45'),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Drei Glieder in der Klammer', rechner=False, lernen='p5',
  auftrag='Verwandle in eine Summe.', teile=[
  t(r'\((3x - y + 4)(3x + y - 4)\)', r'\(9x^2 - y^2 + 8y - 16\)', r'In der ersten Klammer steht \(-y + 4 = -(y - 4)\). Mit \((y - 4)\) als Ganzem passt die dritte binomische Formel:\[ (3x)^2 - (y - 4)^2 \]\[ = 9x^2 - (y^2 - 8y + 16) \]\[ = 9x^2 - y^2 + 8y - 16 \]', '(3*x - y + 4)*(3*x + y - 4)'),
  t(r'\((2a - b - 1)^2\)', r'\(4a^2 - 4ab + b^2 - 4a + 2b + 1\)', r'\((2a - b)\) als ein Ganzes sehen:\[ (2a - b)^2 - 2(2a - b) + 1 \]\[ = 4a^2 - 4ab + b^2 - 4a + 2b + 1 \]', '(2*a - b - 1)**2'),
  t(r'\((x + 2)^3\)', r'\(x^3 + 6x^2 + 12x + 8\)', r'Schrittweise: \((x + 2)^3 = (x + 2)^2 \cdot (x + 2)\)\[ (x^2 + 4x + 4)(x + 2) \]\[ = x^3 + 2x^2 + 4x^2 + 8x + 4x + 8 \]\[ = x^3 + 6x^2 + 12x + 8 \]', '(x + 2)**3'),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Viele Brüche', rechner=False, lernen='p9',
  auftrag='Vereinfache so weit wie möglich. Alle Nenner und Divisoren sind ungleich null.', teile=[
  t(r'\(\displaystyle \frac{2}{x^2 - 2x} - \frac{1}{x - 2} + \frac{3}{x}\)', r'\(\frac{2}{x}\)', r'\(x^2 - 2x = x(x - 2)\) ist der Hauptnenner:\[ \frac{2 - x + 3(x - 2)}{x(x - 2)} \]\[ = \frac{2x - 4}{x(x - 2)} \]\[ = \frac{2(x - 2)}{x(x - 2)} = \frac{2}{x} \]', '2/(x**2 - 2*x) - 1/(x - 2) + 3/x'),
  t(r'\(\displaystyle \left(\frac{a + b}{a - b} - \frac{a - b}{a + b}\right) \cdot \frac{a^2 - b^2}{2ab}\)', r'\(2\)', r'Zuerst die Klammer mit dem Hauptnenner \((a - b)(a + b) = a^2 - b^2\):\[ \frac{(a + b)^2 - (a - b)^2}{a^2 - b^2} = \frac{4ab}{a^2 - b^2} \]'
    r'Dann multiplizieren und kürzen:\[ \frac{4ab}{a^2 - b^2} \cdot \frac{a^2 - b^2}{2ab} = 2 \]', '((a + b)/(a - b) - (a - b)/(a + b))*(a**2 - b**2)/(2*a*b)'),
  t(r'\(\displaystyle \frac{\frac{1}{x} - \frac{1}{x + h}}{h}\)', r'\(\frac{1}{x(x + h)}\)', r'Zuerst der Zähler:\[ \frac{1}{x} - \frac{1}{x + h} = \frac{x + h - x}{x(x + h)} = \frac{h}{x(x + h)} \]Dann durch \(h\) teilen, das heisst mit \(\frac{1}{h}\) multiplizieren:\[ \frac{h}{x(x + h)} \cdot \frac{1}{h} = \frac{1}{x(x + h)} \]', '(1/x - 1/(x + h))/h', terme=False),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Immer oder nur manchmal?', rechner=False, lernen='p8',
  auftrag='Begründe mit einer Umformung.', teile=[
  t('Zeige: Die Summe von fünf aufeinanderfolgenden ganzen Zahlen ist immer durch fünf teilbar.', r'Ist \(n\) die mittlere Zahl, so ist die Summe \(5n\).',
    r'Die mittlere Zahl heisst \(n\). Dann sind es die Zahlen \(n - 2\), \(n - 1\), \(n\), \(n + 1\) und \(n + 2\). Je zwei Zahlen gleich weit von \(n\) entfernt zusammennehmen:\[ (n - 2) + (n + 2) = 2n \]\[ (n - 1) + (n + 1) = 2n \]Mit der mittleren Zahl gibt das\[ 2n + 2n + n = 5n \]Als Produkt mit dem Faktor \(5\) ist die Summe durch fünf teilbar.',
    '(None, (n - 2) + (n - 1) + n + (n + 1) + (n + 2))'),
  t('Zeige: Das Quadrat einer ungeraden Zahl ist immer um eins grösser als ein Vielfaches von vier.', r'\((2n + 1)^2 = 4n(n + 1) + 1\)',
    r'Jede ungerade Zahl hat die Form \(2n + 1\) mit einer ganzen Zahl \(n\).\[ (2n + 1)^2 = 4n^2 + 4n + 1 \]\[ = 4n(n + 1) + 1 \]Der erste Summand ist ein Vielfaches von \(4\).', '(2*n + 1)**2'),
  t(r'Lars behauptet: \((a - b)^2\) und \(a^2 - b^2\) sind dasselbe. Für welche Zahlen \(a\) und \(b\) hat er zufällig recht?', r'Nur für \(b = 0\) oder \(a = b\)',
    r'Den Unterschied der beiden Terme berechnen und in Faktoren zerlegen:\[ a^2 - b^2 - (a - b)^2 \]\[ = a^2 - b^2 - a^2 + 2ab - b^2 \]\[ = 2ab - 2b^2 = 2b(a - b) \]Ein Produkt ist nur dann null, wenn ein Faktor null ist. Entweder ist \(b = 0\), oder \(a - b\) ist null. Im zweiten Fall ist \(a = b\).',
    '(0, None, gleich(a**2 - b**2 - (a - b)**2, 2*b*(a - b)))', terme=False, werte=dict(b=['0', 'a'])),
 ]),

 # ══ Zusatz (2 Aufgaben, 4 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Versteckte Struktur', rechner=False, lernen='p10',
  auftrag='Rechne ohne Taschenrechner. Alle Nenner sind ungleich null.', teile=[
  t(r'Vereinfache \(\displaystyle \frac{4}{\displaystyle 1 + \frac{3}{\displaystyle 1 - \frac{4}{x}}}\).', r'\(\frac{x - 4}{x - 1}\)', r'Von innen nach aussen:\[ 1 - \frac{4}{x} = \frac{x - 4}{x} \]\(3\) geteilt durch diesen Bruch ist \(\frac{3x}{x - 4}\).\[ 1 + \frac{3x}{x - 4} = \frac{x - 4 + 3x}{x - 4} \]\[ = \frac{4x - 4}{x - 4} = \frac{4(x - 1)}{x - 4} \]\(4\) geteilt durch diesen Bruch:\[ \frac{4(x - 4)}{4(x - 1)} = \frac{x - 4}{x - 1} \]',
    '4/(1 + 3/(1 - 4/x))', terme=False),
  t(r'Für eine Zahl \(x\) gilt \(x + \frac{1}{x} = 3\). Bestimme \(x^2 + \frac{1}{x^2}\), ohne \(x\) zu berechnen.', r'\(7\)', r'Das Quadrat der Summe enthält den gesuchten Term:\[ \left(x + \frac{1}{x}\right)^2 = x^2 + 2 \cdot x \cdot \frac{1}{x} + \frac{1}{x^2} \]\[ = x^2 + \frac{1}{x^2} + 2 \]Links steht \(3^2 = 9\), also\[ x^2 + \frac{1}{x^2} = 9 - 2 = 7 \]',
    '((3 + sqrt(5))/2)**2 + (2/(3 + sqrt(5)))**2', werte=dict(x='(3 + sqrt(5))/2'), terme=False),
 ]),

 dict(id='z2', kompetenz=K, stufe='zusatz', titel='Eine Summe, die sich doch zerlegen lässt', rechner=False, lernen='p6',
  auftrag=r'Betrachte \(n^4 + 4\) für die natürlichen Zahlen \(n = 1, 2, 3, \ldots\)', teile=[
  t(r'Zerlege \(n^4 + 4\) in zwei Klammern. Tipp: Ergänze zuerst zum Quadrat \((n^2 + 2)^2\).', r'\((n^2 + 2n + 2)(n^2 - 2n + 2)\)', r'\((n^2 + 2)^2 = n^4 + 4n^2 + 4\) ist um \(4n^2\) zu gross. Das wird wieder abgezogen:\[ (n^2 + 2)^2 - (2n)^2 \]Dritte binomische Formel:\[ (n^2 + 2 + 2n)(n^2 + 2 - 2n) \]', 'n**4 + 4'),
  t(r'Für welche \(n\) ist \(n^4 + 4\) eine Primzahl?', r'Nur für \(n = 1\)', r'Eine Primzahl hat nur die Faktoren \(1\) und sich selbst. Einer der beiden Faktoren aus a) müsste also \(1\) sein. Der erste ist immer grösser als \(1\). Der zweite ist\[ n^2 - 2n + 2 = (n - 1)^2 + 1 \]und das ist nur für \(n = 1\) gleich \(1\). Dann ist \(1^4 + 4 = 5\), eine Primzahl.',
    '(1, all(any((n**4 + 4) % d == 0 for d in range(2, n**2 + 1)) for n in range(2, 40)))', terme=False, werte=dict(n='1')),
 ]),

 # ══ Anwendungen (5 Aufgaben, 12 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Ein Platz aus Platten', rechner=False, lernen='p5',
  auftrag=r'Ein quadratischer Platz wird mit quadratischen Platten belegt: innen \(n\) mal \(n\) dunkle Platten, rundherum eine Reihe helle.', bild=platten(), teile=[
  t(r'Wie viele helle Platten braucht es für \(n = 4\), wie viele für \(n = 10\)?', r'\(20\) und \(44\)', r'Alle Platten minus die dunklen:\[ 6^2 - 4^2 = 36 - 16 = 20 \]\[ 12^2 - 10^2 = 144 - 100 = 44 \]', '(6**2 - 4**2, 12**2 - 10**2)', werte=dict(n=['4', '10'])),
  t(r'Drei Personen geben einen Term für die Anzahl heller Platten an. Nora: \((n + 2)^2 - n^2\), Luca: \(4(n + 1)\), Eda: \(4(n + 2)\). Wer hat recht? Welcher Denkfehler steckt im falschen Term?', 'Nora und Luca haben recht. Eda zählt die vier Ecken doppelt.',
    r'Nora rechnet alles minus innen. Ausmultipliziert:\[ n^2 + 4n + 4 - n^2 = 4n + 4 \]Bei Luca ist \(4(n + 1) = 4n + 4\) dasselbe.<br>Eda nimmt vier Seiten mit je \(n + 2\) Platten. So zählt sie jede der vier Ecken doppelt:\[ 4(n + 2) = 4n + 8 \]Das sind \(4\) zu viel.',
    'gleich((n + 2)**2 - n**2, 4*(n + 1)) and gleich(4*(n + 2) - ((n + 2)**2 - n**2), 4)'),
  t(r'Auf einem solchen Platz liegen \(84\) helle Platten. Wie viele dunkle sind es?', r'\(400\) dunkle Platten', r'Lucas Term ist am bequemsten:\[ 4(n + 1) = 84 \]\[ n + 1 = 21 \]Also ist \(n = 20\), und innen liegen \(20^2 = 400\) Platten.', '(84/4 - 1)**2', werte=dict(n='20')),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Rinne aus Beton', rechner=False, lernen='p3',
  auftrag=r'Eine Rinne wird aus Beton gegossen. Die Wände links und rechts sind gleich dick. Alle Längen sind Vielfache von \(x\).', bild=rinne(), teile=[
  t(r'Gib das Volumen \(V\) des Betons und die ganze Oberfläche \(S\) als möglichst einfachen Term an.', r'\(V = 120x^3\), \(S = 284x^2\)',
    r'Querschnitt: ganzes Rechteck minus Aussparung\[ 6x \cdot 4x - 4x \cdot 3x \]\[ = 24x^2 - 12x^2 = 12x^2 \]Volumen: Querschnitt mal Länge\[ V = 12x^2 \cdot 10x = 120x^3 \]Jede Wand ist \((6x - 4x) : 2 = x\) dick. Umfang des Querschnitts: unten \(6x\), aussen zweimal \(4x\), oben zweimal \(x\), innen zweimal \(3x\) und einmal \(4x\)'
    r'\[ 6x + 8x + 2x + 6x + 4x = 26x \]Oberfläche: vorn und hinten der Querschnitt, dazu Umfang mal Länge\[ S = 2 \cdot 12x^2 + 26x \cdot 10x \]\[ = 24x^2 + 260x^2 = 284x^2 \]',
    '((6*4 - 4*3)*10*x**3, 2*(6*4 - 4*3)*x**2 + (6 + 2*4 + (6 - 4) + 2*3 + 4)*10*x**2)', werte=dict(V='12*x**2*10*x', S='2*12*x**2 + 26*x*10*x')),
  t(r'Die Rinne wird doppelt so gross gebaut, also mit \(2x\) statt \(x\). Wie viel mal so viel Beton braucht es, und wie viel mal so viel Farbe für die ganze Oberfläche?', r'\(8\)-mal so viel Beton, \(4\)-mal so viel Farbe',
    r'\(2x\) statt \(x\) einsetzen. Die Potenz verteilt sich auf beide Faktoren:\[ 120 \cdot (2x)^3 = 120 \cdot 8x^3 \]\[ = 8 \cdot 120x^3 \]\[ 284 \cdot (2x)^2 = 284 \cdot 4x^2 \]\[ = 4 \cdot 284x^2 \]', '(120*(2*x)**3/(120*x**3), 284*(2*x)**2/(284*x**2))'),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Zwei Pumpen', rechner=False, lernen='p10',
  auftrag=r'Eine Pumpe leert ein Becken allein in \(x\) Stunden, eine andere allein in \(y\) Stunden. Laufen beide, so dauert es \(\displaystyle t = \frac{1}{\frac{1}{x} + \frac{1}{y}}\) Stunden.', teile=[
  t(r'Schreib \(t\) ohne Doppelbruch und berechne \(t\) für \(x = 6\) und \(y = 12\).', r'\(t = \frac{xy}{x + y}\); für \(x = 6\) und \(y = 12\) dauert es \(4\) Stunden.',
    r'Mit \(xy\) erweitern:\[ \frac{1 \cdot xy}{\left(\frac{1}{x} + \frac{1}{y}\right) \cdot xy} = \frac{xy}{y + x} \]Einsetzen:\[ \frac{6 \cdot 12}{6 + 12} = \frac{72}{18} = 4 \]', '(1/(1/x + 1/y), None, None, 1/(1/6 + 1/12))', werte=dict(t='1/(1/x + 1/y)')),
  t(r'Begründe an der neuen Form von \(t\): Zusammen sind die Pumpen immer schneller fertig als jede allein.', r'\(t = x \cdot \frac{y}{x + y}\), und der Bruch ist kleiner als \(1\).',
    r'Den Faktor \(x\) vor den Bruch nehmen:\[ t = \frac{xy}{x + y} = x \cdot \frac{y}{x + y} \]Weil \(x\) positiv ist, ist der Nenner grösser als der Zähler: \(\frac{y}{x + y} \lt 1\). Also ist \(t \lt x\). Vertauscht man \(x\) und \(y\), folgt genauso \(t \lt y\).',
    '(1/(1/x + 1/y), None, 1/(1/x + 1/y) < min(x, y))', werte=dict(t='1/(1/x + 1/y)')),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Querschnitt eines Rohrs', rechner=False, lernen='p6',
  auftrag=r'Die Wand eines Rohrs hat die Querschnittsfläche \(A = \pi R^2 - \pi r^2\).', bild=ring(), teile=[
  t(r'Zerlege \(A\) in Faktoren und berechne damit \(A\) ohne Taschenrechner für \(R = 53\,\text{mm}\) und \(r = 47\,\text{mm}\). Lass \(\pi\) stehen.', r'\(A = \pi(R + r)(R - r)\), das gibt \(600\pi\,\text{mm}^2\).',
    r'Zuerst \(\pi\) ausklammern, dann die dritte binomische Formel:\[ A = \pi(R^2 - r^2) \]\[ = \pi(R + r)(R - r) \]Einsetzen:\[ \pi \cdot 100 \cdot 6 = 600\pi \]', '(pi*53**2 - pi*47**2, pi*53**2 - pi*47**2)', werte=dict(R='53', r='47', A='pi*53**2 - pi*47**2')),
  t(r'Bekannt sind jetzt der Innenradius \(r\) und die Wandstärke \(d\). Schreib \(A\) als Produkt mit \(r\) und \(d\).', r'\(A = \pi d(2r + d)\)',
    r'Es ist \(R = r + d\), also \(R - r = d\) und \(R + r = 2r + d\). In die zerlegte Form einsetzen:\[ A = \pi(R + r)(R - r) \]\[ = \pi(2r + d) \cdot d = \pi d(2r + d) \]', 'pi*(r + d)**2 - pi*r**2', werte=dict(R='r + d', A='pi*(r + d)**2 - pi*r**2')),
 ]),

 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Beim Bremsen', rechner=False, lernen='p6',
  auftrag=r'Ein Auto mit der Masse \(m\) bremst von der Geschwindigkeit \(v\) auf \(w\) ab. Die Bremsen nehmen dabei die Energie \(E = \frac{1}{2}mv^2 - \frac{1}{2}mw^2\) auf.', teile=[
  t(r'Zerlege \(E\) in Faktoren.', r'\(E = \frac{1}{2}m(v + w)(v - w)\)', r'Den gemeinsamen Faktor ausklammern, dann die dritte binomische Formel:\[ E = \frac{1}{2}m(v^2 - w^2) \]\[ = \frac{1}{2}m(v + w)(v - w) \]', 'm*v**2/2 - m*w**2/2', werte=dict(E='m*v**2/2 - m*w**2/2')),
  t(r'Wobei nehmen die Bremsen mehr Energie auf: beim Bremsen von \(60\,\frac{\text{km}}{\text{h}}\) auf \(50\,\frac{\text{km}}{\text{h}}\) oder von \(30\,\frac{\text{km}}{\text{h}}\) bis zum Stillstand? Entscheide ohne Taschenrechner.', r'Von \(60\) auf \(50\,\frac{\text{km}}{\text{h}}\)',
    r'Der Faktor \(\frac{1}{2}m\) und die Einheit sind beide Male gleich. Es genügt, die Produkte \((v + w)(v - w)\) zu vergleichen:\[ (60 + 50)(60 - 50) = 110 \cdot 10 = 1100 \]\[ (30 + 0)(30 - 0) = 30 \cdot 30 = 900 \]Das erste Produkt ist grösser, obwohl der Unterschied der Geschwindigkeiten kleiner ist.',
    '(None, None, 60**2 - 50**2 > 30**2)', werte=dict(v=['60', '30'], w=['50', '0'])),
  t(r'Das Auto wird um \(10\,\frac{\text{km}}{\text{h}}\) langsamer. Rechne ohne Einheiten, also mit \(w = v - 10\). Zeige, dass \(E = 10m(v - 5)\) ist. Was heisst das für das Bremsen bei hohem Tempo?', r'\(E = 10m(v - 5)\): Je grösser \(v\), desto mehr Energie nehmen die Bremsen für dieselbe Abnahme auf.',
    r'\(v - w = 10\) und \(v + w = 2v - 10\). In die Form aus a) einsetzen:\[ E = \frac{1}{2}m \cdot (2v - 10) \cdot 10 \]\[ = 5m(2v - 10) = 10m(v - 5) \]\(E\) wächst mit \(v\). Dieselbe Abnahme der Geschwindigkeit braucht bei hohem Tempo mehr Energie als bei tiefem.', 'm*v**2/2 - m*(v - 10)**2/2', werte=dict(w='v - 10', E='m*v**2/2 - m*(v - 10)**2/2')),
 ]),
]
