r"""Lernpfad 1.2 Potenzen und Wurzeln (Schwerpunktfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Abgrenzung: Logarithmen stehen in 1.3, Potenz-, Wurzel- und Exponentialgleichungen in 2.2. Eine Unbekannte im Exponenten kommt
nur vor, wo der Vergleich der Exponenten genügt (Potenzbegriff). Bruchterme ohne Potenzgesetze gehören zu 1.1.
"""
import ast

from lernpfad_bild import BLAU, ORANGE, SCHWARZ, figur, kreis, name, rechterwinkel, schrift, strecke, vieleck

SEITE = dict(datei='lernpfade/potenzen.html', nr='1.2', titel='Potenzen und Wurzeln', matrix='s1', nav='s1-2',
             lead='48 Aufgaben mit 168 Teilaufgaben, von der einzelnen Potenz bis zu verschachtelten Wurzeln und Anwendungen. Zu jeder '
                  'Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Rechnen mit Brüchen, Ausklammern und die binomischen Formeln, zum Beispiel \((a + b)(a - b) = a^2 - b^2\).',
             vorlink=[('Präsentation Terme und Strukturen', 'praesentationen/terme-strukturen.html'), ('Themenseite Grundlagen', 'schwerpunkt/s1-1-grundlagen.html')],
             kurz=['Potenzgesetze und Wurzeln', 'Hierarchie der Operationen'],
             anwendung='Hier sind die beiden Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[130, 25], vertiefung=[35, 7], zusatz=[20, 8], anwendung=55)
UMFANG = {('kern', '1.2-1'): 104, ('kern', '1.2-2'): 26, ('vertiefung', '1.2-1'): 14, ('vertiefung', '1.2-2'): 3,
          ('zusatz', '1.2-1'): 4, ('zusatz', '1.2-2'): 2, ('anwendung', ''): 15}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/potenzen.html#thema={n}') for n in range(1, 12)}


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


def letzte(ausdruck):
    """Name der Operation, die Python in diesem Ausdruck zuletzt rechnet (unabhängig vom Resultat bestimmt)."""
    k = ast.parse(ausdruck, mode='eval').body
    return {'Add': 'Summe', 'Sub': 'Differenz', 'Mult': 'Produkt', 'Div': 'Quotient', 'Pow': 'Potenz'}[type(k.op).__name__]


HILFEN = dict(letzte=letzte)


# ── Bilder ───────────────────────────────────────────────────────────────────────────────────────
def rechenbaeume():
    """Drei Bäume mit denselben Zahlen 5, 2, 3, 4 und denselben Operationen. Verschachtelt: (Zeichen, links, rechts)."""
    baeume = [('A', ('−', ('·', '5', ('hoch', '2', '3')), '4')), ('B', ('−', ('hoch', ('·', '5', '2'), '3'), '4')),
              ('C', ('·', '5', ('hoch', '2', ('−', '3', '4'))))]
    teile, links = [], 8
    for buchstabe, baum in baeume:
        spalte = [0]

        def setze(k, tiefe):
            """Blätter der Reihe nach nach rechts, Knoten in die Mitte darüber; liefert die Lage (x, y)."""
            y = 46 + 44 * tiefe
            if isinstance(k, str):
                x = links + 14 + 27 * spalte[0]
                spalte[0] += 1
                teile.append((2, kreis(x, y, 11.5, BLAU, 1.6, '#fff') + schrift(x, y + 5, k, SCHWARZ, 14)))
                return x, y
            (x1, y1), (x2, y2) = setze(k[1], tiefe + 1), setze(k[2], tiefe + 1)
            x = (x1 + x2) / 2
            teile.append((1, strecke(x, y, x1, y1, SCHWARZ, 1.3) + strecke(x, y, x2, y2, SCHWARZ, 1.3)))
            b = 21 if k[0] == 'hoch' else 12
            teile.append((2, vieleck([(x - b, y - 12), (x + b, y - 12), (x + b, y + 12), (x - b, y + 12)], ORANGE, 1.6, '#fff')
                          + schrift(x, y + 5, k[0], ORANGE, 14, stil='font-weight="700"')))
            return x, y
        setze(baum, 0)
        teile.append((3, name(links + 8, 24, buchstabe, SCHWARZ, 17)))
        links += 118
    return figur('Drei Rechenbäume A, B und C mit den Zahlen 5, 2, 3 und 4. In jedem kommen Mal, Hoch und Minus je einmal vor, aber in anderer Anordnung.',
                 354, 194, *(s for _, s in sorted(teile, key=lambda p: p[0])))


def rundstab():
    """Kreis mit dem grössten Quadrat darin, Durchmesser d als Diagonale, Seite s."""
    x, y, r = 95, 95, 78
    h = r / 2 ** 0.5
    ecken = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
    return figur('Querschnitt: ein Kreis mit dem Durchmesser d, darin das grösste Quadrat mit der Seite s. Die Ecken des Quadrats liegen auf dem Kreis.', 190, 190,
                 kreis(x, y, r, SCHWARZ, 2, '#f1ede4'), vieleck(ecken, BLAU, 2.4, '#dfe9f5'),
                 strecke(x - h, y + h, x + h, y - h, ORANGE, 2), rechterwinkel(x + h, y + h, (-1, 0), (0, -1)),
                 name(x - 14, y - 10, 'd', ORANGE, 18), name(x, y + h - 9, 's', BLAU, 18))


def teppich():
    """Stufen 0, 1 und 2: aus jedem Quadrat fällt das mittlere von neun gleich grossen heraus."""
    def quadrate(n, x, y, a):
        if n == 0:
            return [(x, y, a)]
        b = a / 3
        return [q for i in range(3) for j in range(3) if (i, j) != (1, 1) for q in quadrate(n - 1, x + i * b, y + j * b, b)]
    teile = []
    for n in range(3):
        x0 = 6 + 118 * n
        teile.append(''.join(f'<rect x="{x:.2f}" y="{y:.2f}" width="{a:.2f}" height="{a:.2f}" fill="{ORANGE}" fill-opacity="0.75" stroke="#fff" stroke-width="0.8"/>'
                             for x, y, a in quadrate(n, x0, 6, 108)))
        teile.append(schrift(x0 + 54, 134, f'Stufe {n}', SCHWARZ, 14))
    return figur('Drei Quadrate nebeneinander. Stufe 0 ist voll. In Stufe 1 fehlt das mittlere von neun gleich grossen Quadraten. In Stufe 2 fehlt '
                 'zusätzlich in jedem der acht übrigen Quadrate das mittlere.', 356, 142, *teile)


AUFGABEN = [

 # ══ 1.2-1 Potenzgesetze und Wurzeln: Kern ═════════════════════════════════════════════════════════
 dict(id='k1', kompetenz='1.2-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe oder rechne nach.', teile=[
  t(r'\(5^4\) bedeutet \(5 \cdot 4\).', 'Falsch', r'Der Exponent zählt die Faktoren: \(5^4 = 5 \cdot 5 \cdot 5 \cdot 5 = 625\). Das Produkt \(5 \cdot 4 = 20\) ist etwas anderes.', 'gleich(5**4, 5*4)'),
  t(r'Ist \(n\) eine gerade natürliche Zahl, so ist \((-3)^n\) positiv.', 'Richtig',
    r'Bei gerader Anzahl lassen sich die Faktoren zu Paaren ordnen, und jedes Paar ist positiv: \((-3) \cdot (-3) = 9\). Zum Beispiel ist \((-3)^4 = 9 \cdot 9 = 81\).', 'all((-3)**k > 0 for k in range(2, 20, 2))'),
  t(r'\(3^{-2}\) ist eine negative Zahl.', 'Falsch', r'Das Minus im Exponenten bedeutet den Kehrwert: \(3^{-2} = \frac{1}{3^2} = \frac{1}{9}\). Diese Zahl ist positiv.', '3**-2 < 0'),
  t(r'\(5^3 \cdot 5^3 = 25^3\)', 'Richtig', r'Der Exponent ist gleich, darum darf man die Basen multiplizieren: \(5^3 \cdot 5^3 = (5 \cdot 5)^3 = 25^3\). Auch \(5^6\) ist dieselbe Zahl.', 'gleich(5**3*5**3, 25**3)'),
 ]),

 dict(id='k2', kompetenz='1.2-1', stufe='kern', titel='Potenzen ausrechnen', rechner=False, lernen='p1',
  auftrag='Berechne.', teile=[
  t(r'\(3^5\)', r'\(243\)', r'\(3 \cdot 3 \cdot 3 \cdot 3 \cdot 3 = 9 \cdot 9 \cdot 3 = 243\)', '3**5'),
  t(r'\((-2)^6\)', r'\(64\)', r'Die Basis ist \(-2\). Sechs Faktoren sind eine gerade Anzahl, das Resultat ist positiv: \((-2)^6 = 2^6 = 64\)', '(-2)**6'),
  t(r'\(-2^6\)', r'\(-64\)', r'Ohne Klammer gehört das Minus nicht zur Basis. Es kommt erst nach der Potenz dazu: \(-2^6 = -(2^6) = -64\)', '-(2**6)'),
  t(r'\(\left(-\frac{2}{5}\right)^3\)', r'\(-\frac{8}{125}\)', r'Drei Faktoren sind eine ungerade Anzahl, das Minus bleibt. Zähler und Nenner einzeln potenzieren: \(-\frac{2^3}{5^3} = -\frac{8}{125}\)', '(-2/5)**3'),
  t(r'\((-1)^{2n} - 4 \cdot (-1)^{2n + 1}\) für eine natürliche Zahl \(n\)', r'\(5\)',
    r'\(2n\) ist immer gerade, also ist \((-1)^{2n} = 1\). Dagegen ist \(2n + 1\) immer ungerade, also ist \((-1)^{2n + 1} = -1\).\[ 1 - 4 \cdot (-1) = 5 \]',
    '((-1)**(2*3) - 4*(-1)**(2*3 + 1), all((-1)**(2*k) - 4*(-1)**(2*k + 1) == 5 for k in range(1, 9)))', werte=dict(n='3')),
 ]),

 dict(id='k3', kompetenz='1.2-1', stufe='kern', titel='Exponenten bis null und darunter', rechner=False, lernen='p3',
  auftrag='Berechne. Gib das Resultat als ganze Zahl oder als gekürzten Bruch an.', teile=[
  t(r'\((-4)^{-3}\)', r'\(-\frac{1}{64}\)', r'Zuerst den Kehrwert schreiben, dann potenzieren: \(\frac{1}{(-4)^3} = \frac{1}{-64} = -\frac{1}{64}\)<br>Negativ ist das Resultat wegen der Basis und des ungeraden Exponenten, nicht wegen des Minus im Exponenten.', '(-4)**-3'),
  t(r'\(\left(\frac{5}{3}\right)^{-3}\)', r'\(\frac{27}{125}\)', r'Der Kehrwert eines Bruchs vertauscht Zähler und Nenner: \(\left(\frac{3}{5}\right)^3 = \frac{3^3}{5^3} = \frac{27}{125}\)', '(5/3)**-3'),
  t(r'\(0.5^{-3}\)', r'\(8\)', r'\(0.5 = \frac{1}{2}\), der Kehrwert davon ist \(2\): \(\left(\frac{1}{2}\right)^{-3} = 2^3 = 8\)', '0.5**-3'),
  t(r'\(6^0 - 6^{-1}\)', r'\(\frac{5}{6}\)', r'\(6^0 = 1\) und \(6^{-1} = \frac{1}{6}\):\[ 1 - \frac{1}{6} = \frac{5}{6} \]', '6**0 - 6**-1'),
 ]),

 dict(id='k4', kompetenz='1.2-1', stufe='kern', titel='Mit und ohne Bruchstrich', rechner=False, lernen='p3',
  auftrag='Schreib in a) bis c) als einen einzigen Bruch ohne negative Exponenten, in d) ohne Bruchstrich. Alle Variablen sind positiv.', teile=[
  t(r'\((4x)^{-2}\)', r'\(\frac{1}{16x^2}\)', r'Der Exponent gilt für die ganze Klammer, auch für die \(4\): \(\frac{1}{(4x)^2} = \frac{1}{16x^2}\)<br>Ohne Klammer wäre es anders: \(4x^{-2} = \frac{4}{x^2}\).', '(4*x)**-2'),
  t(r'\(\displaystyle \frac{a^{-2}}{3b^{-5}}\)', r'\(\frac{b^5}{3a^2}\)', r'Ein Faktor wechselt die Seite des Bruchstrichs, dabei wechselt sein Exponent das Vorzeichen. Die \(3\) hat den Exponenten \(1\) und bleibt unten: \(\frac{b^5}{3a^2}\)', 'a**-2/(3*b**-5)'),
  t(r'\(x^{-1} + y^{-1}\)', r'\(\frac{x + y}{xy}\)', r'Jeder Summand ist ein eigener Bruch. Dann gleichnamig machen:\[ \frac{1}{x} + \frac{1}{y} = \frac{y}{xy} + \frac{x}{xy} \]\[ = \frac{x + y}{xy} \]', 'x**-1 + y**-1'),
  t(r'\(\displaystyle \frac{a + b}{c^{n - 1}}\)', r'\((a + b) \cdot c^{1 - n}\)', r'Der ganze Exponent wechselt das Vorzeichen: \(-(n - 1) = 1 - n\). Die Summe braucht jetzt eine Klammer.', '(a + b)/c**(n - 1)'),
 ]),

 dict(id='k5', kompetenz='1.2-1', stufe='kern', titel='Mal und geteilt', rechner=False, lernen='p2',
  auftrag='Berechne in a) und b). Schreib in c) bis f) als eine einzige Potenz. Alle Variablen sind positiv.', teile=[
  t(r'\(2^{-6} \cdot 2^9\)', r'\(8\)', r'Gleiche Basis, Produkt: Exponenten addieren.\[ 2^{-6 + 9} = 2^3 = 8 \]', '2**-6*2**9'),
  t(r'\(10^{-3} : 10^{-7}\)', r'\(10\,000\)', r'Gleiche Basis, Quotient: Exponenten subtrahieren. Den zweiten Exponenten in Klammern setzen:\[ 10^{-3 - (-7)} = 10^4 = 10\,000 \]', '10**-3/10**-7'),
  t(r'\(x^9 \cdot x^{-4} : x^6\)', r'\(x^{-1}\)', r'\[ x^{9 + (-4) - 6} = x^{-1} \]Das ist dasselbe wie \(\frac{1}{x}\).', 'x**9*x**-4/x**6'),
  t(r'\((-a)^5 \cdot a^2\)', r'\(-a^7\)', r'Die Basen sind verschieden. Zuerst das Minus herausholen, der Exponent \(5\) ist ungerade:\[ (-a)^5 = -a^5 \]\[ -a^5 \cdot a^2 = -a^7 \]', '(-a)**5*a**2'),
  t(r'\((3 - x)^4 \cdot (x - 3)\) für \(x \gt 3\)', r'\((x - 3)^5\)', r'\(3 - x\) ist \(-(x - 3)\). Beim Exponenten \(4\) fällt das Minus weg: \((3 - x)^4 = (x - 3)^4\). Jetzt ist die Basis gleich:\[ (x - 3)^{4 + 1} = (x - 3)^5 \]', '(3 - x)**4*(x - 3)', bedingung='x > 3'),
  t(r'\(z^{3m + 1} : z^{m - 2}\)', r'\(z^{2m + 3}\)', r'Den ganzen zweiten Exponenten subtrahieren, darum die Klammer:\[ z^{3m + 1 - (m - 2)} = z^{3m + 1 - m + 2} \]\[ = z^{2m + 3} \]', 'z**(3*m + 1)/z**(m - 2)'),
 ]),

 dict(id='k6', kompetenz='1.2-1', stufe='kern', titel='Klammern und Exponenten', rechner=False, lernen='p4',
  auftrag='Berechne in a) und b). Schreib in c) und d) ohne Klammern und ohne negative Exponenten. Alle Variablen sind positiv.', teile=[
  t(r'\(5^4 \cdot 20^4\)', r'\(100\,000\,000\)', r'Gleicher Exponent: Basen multiplizieren.\[ (5 \cdot 20)^4 = 100^4 = 10^8 \]', '5**4*20**4'),
  t(r'\(30^3 : 6^3\)', r'\(125\)', r'Gleicher Exponent: Basen dividieren.\[ (30 : 6)^3 = 5^3 = 125 \]', '30**3/6**3'),
  t(r'\((-2a^3)^4\)', r'\(16a^{12}\)', r'Jeder Faktor in der Klammer bekommt den Exponenten \(4\). Bei \((a^3)^4\) die Exponenten multiplizieren:\[ (-2)^4 \cdot (a^3)^4 = 16a^{12} \]', '(-2*a**3)**4'),
  t(r'\((5x^2 y^{-1})^{-2}\)', r'\(\frac{y^2}{25x^4}\)', r'Jeder Faktor bekommt den Exponenten \(-2\):\[ 5^{-2} \cdot x^{2 \cdot (-2)} \cdot y^{(-1) \cdot (-2)} \]\[ = 5^{-2} \cdot x^{-4} \cdot y^2 = \frac{y^2}{25x^4} \]', '(5*x**2*y**-1)**-2'),
 ]),

 dict(id='k7', kompetenz='1.2-1', stufe='kern', titel='Summen von Potenzen', rechner=False, lernen='p2',
  auftrag='Fasse so weit wie möglich zusammen.', teile=[
  t(r'\(2a^3 + a^2 - 5a^3 + 4a^2\)', r'\(-3a^3 + 5a^2\)', r'Nur Potenzen mit gleicher Basis und gleichem Exponenten lassen sich zusammenfassen:\[ (2 - 5)a^3 + (1 + 4)a^2 = -3a^3 + 5a^2 \]Weiter geht es nicht.', '2*a**3 + a**2 - 5*a**3 + 4*a**2'),
  t(r'\(5 \cdot 2^n + 3 \cdot 2^n\)', r'\(2^{n + 3}\)', r'\[ (5 + 3) \cdot 2^n = 8 \cdot 2^n \]\(8\) ist auch eine Potenz von \(2\):\[ 2^3 \cdot 2^n = 2^{n + 3} \]', '5*2**n + 3*2**n'),
  t(r'\(3^{n + 2} - 2 \cdot 3^{n + 1}\)', r'\(3^{n + 1}\)', r'Beide Potenzen mit \(3^n\) schreiben:\[ 3^2 \cdot 3^n - 2 \cdot 3 \cdot 3^n \]\[ = 9 \cdot 3^n - 6 \cdot 3^n = 3 \cdot 3^n = 3^{n + 1} \]', '3**(n + 2) - 2*3**(n + 1)'),
 ]),

 dict(id='k8', kompetenz='1.2-1', stufe='kern', titel='Vom Produkt zur Summe und zurück', rechner=False, lernen='p10',
  auftrag='Schreib a) ohne Klammern und b) und c) als Produkt mit möglichst vielen Faktoren. Alle Variablen sind positiv.', teile=[
  t(r'\((u^n - u^{-n})^2\)', r'\(u^{2n} - 2 + u^{-2n}\)', r'Zweite binomische Formel:\[ (u^n)^2 - 2 \cdot u^n \cdot u^{-n} + (u^{-n})^2 \]In der Mitte ist \(u^n \cdot u^{-n} = u^0 = 1\):\[ u^{2n} - 2 + u^{-2n} \]', '(u**n - u**-n)**2', bedingung='n < 4'),
  t(r'\(16c^7 - c^3\)', r'\(c^3(4c^2 + 1)(2c + 1)(2c - 1)\)', r'Ausklammern, dann zweimal die dritte binomische Formel:\[ c^3(16c^4 - 1) = c^3(4c^2 + 1)(4c^2 - 1) \]\[ = c^3(4c^2 + 1)(2c + 1)(2c - 1) \]', '16*c**7 - c**3'),
  t(r'\(3b^{n + 3} - 12b^{n + 1}\)', r'\(3b^{n + 1}(b + 2)(b - 2)\)', r'\(3b^{n + 1}\) ausklammern, denn \(b^{n + 3} = b^{n + 1} \cdot b^2\):\[ 3b^{n + 1}(b^2 - 4) \]In der Klammer steht eine Differenz zweier Quadrate:\[ 3b^{n + 1}(b + 2)(b - 2) \]', '3*b**(n + 3) - 12*b**(n + 1)'),
 ]),

 dict(id='k9', kompetenz='1.2-1', stufe='kern', titel='Brüche mit Summen', rechner=False, lernen='p10',
  auftrag=r'Vereinfache so weit wie möglich. Alle Variablen sind positiv, und kein Nenner ist \(0\).', teile=[
  t(r'\(\displaystyle \frac{6x^8 - 4x^5}{2x^5}\)', r'\(3x^3 - 2\)', r'Zuerst im Zähler ausklammern, erst dann kürzen:\[ \frac{2x^5(3x^3 - 2)}{2x^5} = 3x^3 - 2 \]', '(6*x**8 - 4*x**5)/(2*x**5)'),
  t(r'\(\displaystyle \frac{4x^{2n} - 1}{2x^{n + 1} + x}\)', r'\(\frac{2x^n - 1}{x}\)', r'\(4x^{2n}\) ist das Quadrat von \(2x^n\). Oben steht die dritte binomische Formel, unten lässt sich \(x\) ausklammern:\[ \frac{(2x^n + 1)(2x^n - 1)}{x(2x^n + 1)} = \frac{2x^n - 1}{x} \]', '(4*x**(2*n) - 1)/(2*x**(n + 1) + x)'),
  t(r'\(\displaystyle \frac{a^{n + 3} - a^{n + 1}}{a^{n + 2} - a^{n + 1}}\)', r'\(a + 1\)', r'Oben und unten \(a^{n + 1}\) ausklammern und kürzen:\[ \frac{a^{n + 1}(a^2 - 1)}{a^{n + 1}(a - 1)} = \frac{(a + 1)(a - 1)}{a - 1} \]\[ = a + 1 \]', '(a**(n + 3) - a**(n + 1))/(a**(n + 2) - a**(n + 1))'),
 ]),

 dict(id='k10', kompetenz='1.2-1', stufe='kern', titel='Brüche in Klammern', rechner=False, lernen='p4',
  auftrag='Vereinfache so weit wie möglich. Schreib das Resultat ohne negative Exponenten. Alle Variablen sind positiv.', teile=[
  t(r'\(\displaystyle \left(\frac{2x^3}{y^2}\right)^2 \cdot \left(\frac{y}{x^2}\right)^3\)', r'\(\frac{4}{y}\)', r'Zähler und Nenner einzeln potenzieren, dann kürzen:\[ \frac{4x^6}{y^4} \cdot \frac{y^3}{x^6} = \frac{4}{y} \]', '(2*x**3/y**2)**2*(y/x**2)**3'),
  t(r'\(\displaystyle \left(\frac{3b^2}{a^{-1}}\right)^2 - \frac{2a^5 b^3}{a^3 b^{-1}}\)', r'\(7a^2 b^4\)', r'Beide Teile einzeln vereinfachen:\[ \left(\frac{3b^2}{a^{-1}}\right)^2 = \left(3ab^2\right)^2 = 9a^2 b^4 \]\[ \frac{2a^5 b^3}{a^3 b^{-1}} = 2a^{5 - 3} \cdot b^{3 - (-1)} = 2a^2 b^4 \]Basen und Exponenten sind gleich, also zusammenfassen:\[ 9a^2 b^4 - 2a^2 b^4 = 7a^2 b^4 \]', '(3*b**2/a**-1)**2 - 2*a**5*b**3/(a**3*b**-1)'),
  t(r'\(\displaystyle \left(\frac{2x^{-1}}{y^3}\right)^{-2} \cdot \left(\frac{(x^2 y^{-2})^3}{4y}\right)^{-1}\)', r'\(\frac{y^{13}}{x^4}\)', r'Beide Klammern einzeln auflösen:\[ \left(\frac{2x^{-1}}{y^3}\right)^{-2} = 2^{-2} \cdot x^2 \cdot y^6 \]\[ \left(\frac{x^6 y^{-6}}{4y}\right)^{-1} = \frac{4y}{x^6 y^{-6}} = 4x^{-6} y^7 \]Multiplizieren, für jede Basis einzeln. Dabei ist \(2^{-2} \cdot 4 = 1\):\[ x^{2 - 6} \cdot y^{6 + 7} = x^{-4} \cdot y^{13} = \frac{y^{13}}{x^4} \]', '(2*x**-1/y**3)**-2*((x**2*y**-2)**3/(4*y))**-1'),
  t(r'\(\displaystyle \left(\frac{3p + q}{p - 2q}\right)^5 \cdot \left(\frac{p - 2q}{3p + q}\right)^2 : \left(\frac{3p + q}{p - 2q}\right)^{-1}\) für \(p \gt 2q\)', r'\(\left(\frac{3p + q}{p - 2q}\right)^4\)', r'Der mittlere Bruch ist der Kehrwert der beiden anderen. Mit dem Exponenten \(-2\) statt \(2\) hat er dieselbe Basis:\[ \left(\frac{p - 2q}{3p + q}\right)^2 = \left(\frac{3p + q}{p - 2q}\right)^{-2} \]Jetzt gibt es nur noch eine Basis. Die Exponenten geben \(5 + (-2) - (-1) = 4\):\[ \left(\frac{3p + q}{p - 2q}\right)^4 \]', '((3*p + q)/(p - 2*q))**5*((p - 2*q)/(3*p + q))**2/((3*p + q)/(p - 2*q))**-1', bedingung='p > 2*q + 0.2'),
  t(r'\(\displaystyle \frac{(xy)^{2n}}{x^{n - 1}} \cdot \left(\frac{y^n}{x}\right)^{-2}\)', r'\(x^{n + 3}\)', r'Den zweiten Faktor auflösen:\[ \left(\frac{y^n}{x}\right)^{-2} = \frac{x^2}{y^{2n}} \]Alles auf einen Bruch:\[ \frac{x^{2n} \cdot y^{2n} \cdot x^2}{x^{n - 1} \cdot y^{2n}} = x^{2n + 2 - (n - 1)} \]\[ = x^{n + 3} \]', '(x*y)**(2*n)/x**(n - 1)*(y**n/x)**-2'),
 ]),

 dict(id='k11', kompetenz='1.2-1', stufe='kern', titel='Grosse und kleine Zahlen', rechner=False, lernen='p6',
  auftrag=r'Schreib a) bis d) in wissenschaftlicher Schreibweise \(m \cdot 10^k\) mit \(1 \leq m \lt 10\), in b) und c) in der angegebenen Einheit. Runde in d) die Zahl \(m\) auf zwei Dezimalen. Schreib e) ohne Zehnerpotenz.', teile=[
  t(r'\(408\,000\)', r'\(4.08 \cdot 10^5\)', r'Der Punkt wandert um \(5\) Stellen nach links, bis eine Ziffer vor ihm steht. Der Faktor \(10^5\) gleicht das aus.', '408000'),
  t(r'\(84\,\text{nm}\) in Meter', r'\(8.4 \cdot 10^{-8}\,\text{m}\)', r'Nano bedeutet \(10^{-9}\):\[ 84 \cdot 10^{-9} = 8.4 \cdot 10^1 \cdot 10^{-9} = 8.4 \cdot 10^{-8} \]', '84*10**-9', terme=False),
  t(r'\(0.04\,\text{mm}^2\) in Quadratmeter', r'\(4 \cdot 10^{-8}\,\text{m}^2\)', r'Ein Millimeter ist ein Tausendstel eines Meters. Bei Flächen wird auch die Zehnerpotenz quadriert, der Faktor ist \((10^{-3})^2 = 10^{-6}\):\[ 0.04 \cdot 10^{-6} = 4 \cdot 10^{-8} \]', '0.04*(10**-3)**2', terme=False),
  t(r'\(0.0407168\)', r'\(4.07 \cdot 10^{-2}\)', r'\[ 0.0407168 = 4.07168 \cdot 10^{-2} \]Gerundet ist \(m = 4.07\). Die Nullen am Anfang von \(0.0407168\) zählen beim Runden nicht mit.', 'round(0.0407168*100, 2)/100', werte=dict(m='4.07'), terme=False),
  t(r'\(7.05 \cdot 10^{-4}\)', r'\(0.000705\)', r'Der Exponent \(-4\) schiebt den Punkt um \(4\) Stellen nach links, die leeren Stellen füllt man mit Nullen.', '7.05e-4', terme=False),
 ]),

 dict(id='k12', kompetenz='1.2-1', stufe='kern', titel='Rechnen mit Zehnerpotenzen', rechner=False, lernen='p6',
  auftrag=r'Berechne und schreib das Resultat in wissenschaftlicher Schreibweise.', teile=[
  t(r'\((3 \cdot 10^{-2}) : (6 \cdot 10^5)\)', r'\(5 \cdot 10^{-8}\)', r'Zahlen und Zehnerpotenzen getrennt dividieren:\[ 0.5 \cdot 10^{-2 - 5} = 0.5 \cdot 10^{-7} = 5 \cdot 10^{-8} \]', '3e-2/6e5'),
  t(r'\(2.5 \cdot 10^{-6} + 4 \cdot 10^{-7} - 60 \cdot 10^{-8}\)', r'\(2.3 \cdot 10^{-6}\)',
    r'Zum Addieren braucht es überall dieselbe Zehnerpotenz, hier \(10^{-7}\):\[ 25 \cdot 10^{-7} + 4 \cdot 10^{-7} - 6 \cdot 10^{-7} \]\[ = 23 \cdot 10^{-7} = 2.3 \cdot 10^{-6} \]', '2.5e-6 + 4e-7 - 60e-8'),
  t(r'\(\sqrt{1.6 \cdot 10^{-5}}\)', r'\(4 \cdot 10^{-3}\)', r'Der Exponent soll gerade sein, damit die Wurzel aufgeht:\[ \sqrt{16 \cdot 10^{-6}} = \sqrt{16} \cdot 10^{-6 : 2} \]\[ = 4 \cdot 10^{-3} \]', 'sqrt(1.6e-5)'),
 ]),

 dict(id='k13', kompetenz='1.2-1', stufe='kern', titel='Zwei Schreibweisen', rechner=False, lernen='p7',
  auftrag='Schreib a) als Potenz ohne Wurzel und ohne Bruchstrich, b) bis d) mit Wurzeln und ohne negative Exponenten. Alle Variablen sind positiv.', teile=[
  t(r'\(\displaystyle \frac{1}{\sqrt[4]{y^3}}\)', r'\(y^{-\frac{3}{4}}\)', r'Der Wurzelexponent kommt in den Nenner, der Exponent unter der Wurzel in den Zähler. Der Bruchstrich gibt das Minus:\[ \frac{1}{y^{\frac{3}{4}}} = y^{-\frac{3}{4}} \]', '1/wurzel(4, y**3)'),
  t(r'\(z^{-\frac{3}{2}}\)', r'\(\frac{1}{\sqrt{z^3}}\)', r'Das Minus gibt den Kehrwert, der Nenner \(2\) die Quadratwurzel:\[ \frac{1}{z^{\frac{3}{2}}} = \frac{1}{\sqrt{z^3}} \]', 'z**(-3/2)'),
  t(r'\(a^{0.6}\)', r'\(\sqrt[5]{a^3}\)', r'Den Exponenten als gekürzten Bruch schreiben, \(0.6 = \frac{3}{5}\):\[ a^{\frac{3}{5}} = \sqrt[5]{a^3} \]', 'a**0.6'),
  t(r'\(4a^{\frac{1}{3}}\)', r'\(4 \cdot \sqrt[3]{a}\)', r'Der Exponent gehört nur zu \(a\), die \(4\) bleibt vor der Wurzel. Mit Klammer wäre es \((4a)^{\frac{1}{3}} = \sqrt[3]{4a}\).', '4*a**(1/3)'),
 ]),

 dict(id='k14', kompetenz='1.2-1', stufe='kern', titel='Werte ohne Rechner', rechner=False, lernen='p8',
  auftrag='Berechne. Gib das Resultat als Dezimalzahl oder als gekürzten Bruch an.', teile=[
  t(r'\(\sqrt[3]{0.008}\)', r'\(0.2\)', r'Gesucht ist die Zahl, deren dritte Potenz \(0.008\) ist: \(0.2^3 = 0.008\)', 'wurzel(3, 0.008)'),
  t(r'\(16^{\frac{5}{4}}\)', r'\(32\)', r'Zuerst die Wurzel, dann die Potenz, so bleiben die Zahlen klein:\[ \left(\sqrt[4]{16}\right)^5 = 2^5 = 32 \]', '16**(5/4)'),
  t(r'\(\left(\frac{4}{9}\right)^{-\frac{3}{2}}\)', r'\(\frac{27}{8}\)', r'Der Kehrwert vertauscht Zähler und Nenner:\[ \left(\frac{9}{4}\right)^{\frac{3}{2}} = \left(\sqrt{\frac{9}{4}}\right)^3 \]\[ = \left(\frac{3}{2}\right)^3 = \frac{27}{8} \]', '(4/9)**(-3/2)'),
  t(r'\(0.001^{\frac{4}{3}}\)', r'\(0.0001\)', r'Als Zehnerpotenz schreiben, \(0.001 = 10^{-3}\):\[ (10^{-3})^{\frac{4}{3}} = 10^{-4} = 0.0001 \]', '0.001**(4/3)'),
 ]),

 dict(id='k15', kompetenz='1.2-1', stufe='kern', titel='Brüche im Exponenten', rechner=False, lernen='p8',
  auftrag='Berechne in a) und b). Vereinfache in c) und d) und schreib jede Variable nur einmal. Alle Basen sind positiv.', teile=[
  t(r'\(12^{\frac{1}{2}} \cdot 3^{\frac{1}{2}}\)', r'\(6\)', r'Gleicher Exponent: Basen multiplizieren.\[ (12 \cdot 3)^{\frac{1}{2}} = 36^{\frac{1}{2}} = 6 \]', '12**0.5*3**0.5'),
  t(r'\(\left(32^{-\frac{3}{10}}\right)^{-2}\)', r'\(8\)', r'Exponenten multiplizieren und kürzen, dann die Wurzel ziehen:\[ 32^{\frac{6}{10}} = 32^{\frac{3}{5}} = \left(\sqrt[5]{32}\right)^3 \]\[ = 2^3 = 8 \]', '(32**(-3/10))**-2'),
  t(r'\(a^{\frac{3}{4}} : a^{-\frac{1}{2}}\)', r'\(a^{\frac{5}{4}}\)', r'Exponenten subtrahieren, dazu gleichnamig machen:\[ a^{\frac{3}{4} - \left(-\frac{1}{2}\right)} = a^{\frac{3}{4} + \frac{2}{4}} = a^{\frac{5}{4}} \]', 'a**(3/4)/a**(-1/2)'),
  t(r'\(\displaystyle \left(\frac{16x^8}{y^{-4}}\right)^{-\frac{1}{4}}\)', r'\(\frac{1}{2x^2 y}\)', r'Jeden Faktor einzeln mit \(-\frac{1}{4}\) potenzieren:<br>\(16^{-\frac{1}{4}} = \frac{1}{\sqrt[4]{16}} = \frac{1}{2}\)<br>\((x^8)^{-\frac{1}{4}} = x^{-2}\)<br>\((y^4)^{-\frac{1}{4}} = y^{-1}\), denn \(y^{-4}\) im Nenner ist \(y^4\) im Zähler.\[ \frac{1}{2} \cdot x^{-2} \cdot y^{-1} = \frac{1}{2x^2 y} \]', '(16*x**8/y**-4)**(-1/4)'),
 ]),

 dict(id='k16', kompetenz='1.2-1', stufe='kern', titel='Verschiedene Zahlen als Basis', rechner=False, lernen='p8',
  auftrag=r'Berechne. Das Resultat ist immer eine ganze Zahl, auch in c) und d), wo \(n\) eine natürliche Zahl ist.', teile=[
  t(r'\(\displaystyle \frac{6^5 \cdot 4^2}{12^4}\)', r'\(6\)', r'Alle Basen in Primfaktoren zerlegen, dann die Exponenten verrechnen:\[ \frac{(2 \cdot 3)^5 \cdot (2^2)^2}{(2^2 \cdot 3)^4} = \frac{2^5 \cdot 3^5 \cdot 2^4}{2^8 \cdot 3^4} \]\[ = 2^{5 + 4 - 8} \cdot 3^{5 - 4} = 2 \cdot 3 = 6 \]', '6**5*4**2/12**4'),
  t(r'\(\sqrt[3]{20} \cdot \sqrt[6]{2500}\)', r'\(10\)', r'In Primfaktoren zerlegen, \(20 = 2^2 \cdot 5\) und \(2500 = 2^2 \cdot 5^4\):\[ \sqrt[3]{2^2 \cdot 5} = 2^{\frac{2}{3}} \cdot 5^{\frac{1}{3}} \]\[ \sqrt[6]{2^2 \cdot 5^4} = 2^{\frac{1}{3}} \cdot 5^{\frac{2}{3}} \]Das Produkt:\[ 2^{\frac{2}{3} + \frac{1}{3}} \cdot 5^{\frac{1}{3} + \frac{2}{3}} = 2 \cdot 5 = 10 \]', 'wurzel(3, 20)*wurzel(6, 2500)'),
  t(r'\(\displaystyle \frac{2^{n + 3} - 2^{n + 1}}{4^n \cdot 2^{-n}}\)', r'\(6\)', r'Oben \(2^n\) ausklammern. Unten ist \(4^n = 2^{2n}\):\[ \frac{2^n \cdot (2^3 - 2^1)}{2^{2n - n}} = \frac{2^n \cdot 6}{2^n} = 6 \]', '(2**(n + 3) - 2**(n + 1))/(4**n*2**-n)'),
  t(r'\(\displaystyle \frac{10^{2n} \cdot 3^{n + 1}}{12^n \cdot 25^n}\)', r'\(3\)', r'Mit \(10 = 2 \cdot 5\), \(12 = 2^2 \cdot 3\) und \(25 = 5^2\):\[ \frac{2^{2n} \cdot 5^{2n} \cdot 3^{n + 1}}{2^{2n} \cdot 3^n \cdot 5^{2n}} \]Die Potenzen von \(2\) und \(5\) kürzen sich weg:\[ 3^{n + 1 - n} = 3^1 = 3 \]', '10**(2*n)*3**(n + 1)/(12**n*25**n)'),
 ]),

 dict(id='k17', kompetenz='1.2-1', stufe='kern', titel='Der Grösse nach', rechner=False, lernen='p8',
  auftrag='Ordne die Zahlen aufsteigend.', teile=[
  t(r'\(2^{40}\); \(3^{30}\); \(5^{20}\)', r'\(2^{40}\); \(5^{20}\); \(3^{30}\)',
    r'Alle Exponenten sind durch \(10\) teilbar. Mit gleichem Exponenten entscheidet die Basis:<br>\(2^{40} = (2^4)^{10} = 16^{10}\)<br>\(3^{30} = (3^3)^{10} = 27^{10}\)<br>\(5^{20} = (5^2)^{10} = 25^{10}\)', '(2**40, 5**20, 3**30, 2**40 < 5**20 < 3**30)'),
  t(r'\(\sqrt{2}\); \(\sqrt[3]{3}\); \(\sqrt[6]{7}\)', r'\(\sqrt[6]{7}\); \(\sqrt{2}\); \(\sqrt[3]{3}\)',
    r'Alle Zahlen als sechste Wurzel schreiben:<br>\(\sqrt{2} = 2^{\frac{3}{6}} = \sqrt[6]{8}\)<br>\(\sqrt[3]{3} = 3^{\frac{2}{6}} = \sqrt[6]{9}\)<br>Es ist \(7 \lt 8 \lt 9\).', '(wurzel(6, 7), sqrt(2), wurzel(3, 3), wurzel(6, 7) < sqrt(2) < wurzel(3, 3))'),
 ]),

 dict(id='k18', kompetenz='1.2-1', stufe='kern', titel='Mehrere Wurzeln', rechner=False, lernen='p8',
  auftrag=r'Schreib in a) bis d) als eine einzige Potenz von \(x\), in e) mit einer einzigen Wurzel. Alle Variablen sind positiv.', teile=[
  t(r'\(\sqrt[4]{x} \cdot \sqrt[12]{x}\)', r'\(x^{\frac{1}{3}}\)', r'Wurzeln als Potenzen schreiben, dann die Exponenten addieren:\[ x^{\frac{1}{4} + \frac{1}{12}} = x^{\frac{4}{12}} = x^{\frac{1}{3}} \]', 'wurzel(4, x)*wurzel(12, x)'),
  t(r'\(\sqrt[4]{x^3 \cdot \sqrt{x}}\)', r'\(x^{\frac{7}{8}}\)', r'Von innen nach aussen. Zuerst der Term unter der vierten Wurzel:\[ x^3 \cdot x^{\frac{1}{2}} = x^{\frac{7}{2}} \]Dann die vierte Wurzel, Exponenten multiplizieren:\[ \left(x^{\frac{7}{2}}\right)^{\frac{1}{4}} = x^{\frac{7}{8}} \]', 'wurzel(4, x**3*sqrt(x))', terme=False),
  t(r'\(\displaystyle \frac{\sqrt{x^5 \cdot \sqrt[3]{x}} \cdot \sqrt[6]{x^5}}{\left(\sqrt[4]{x^2 \cdot \sqrt[3]{x^2}}\right)^2}\)', r'\(x^{\frac{13}{6}}\)', r'Jede Wurzel für sich, von innen nach aussen:\[ \sqrt{x^5 \cdot x^{\frac{1}{3}}} = \left(x^{\frac{16}{3}}\right)^{\frac{1}{2}} = x^{\frac{8}{3}} \]\[ \left(\sqrt[4]{x^2 \cdot x^{\frac{2}{3}}}\right)^2 = \left(x^{\frac{8}{3}}\right)^{\frac{2}{4}} = x^{\frac{4}{3}} \]Zusammen:\[ x^{\frac{8}{3} + \frac{5}{6} - \frac{4}{3}} = x^{\frac{16 + 5 - 8}{6}} = x^{\frac{13}{6}} \]', 'sqrt(x**5*wurzel(3, x))*wurzel(6, x**5)/wurzel(4, x**2*wurzel(3, x**2))**2'),
  t(r'\(\displaystyle \sqrt[3]{\frac{\sqrt{x^{-5}}}{x^2 \cdot \sqrt[4]{x^{-1}}}}\)', r'\(x^{-\frac{17}{12}}\)', r'Zuerst der Nenner:\[ x^2 \cdot x^{-\frac{1}{4}} = x^{\frac{7}{4}} \]Dann der Bruch unter der Wurzel:\[ x^{-\frac{5}{2} - \frac{7}{4}} = x^{-\frac{10}{4} - \frac{7}{4}} = x^{-\frac{17}{4}} \]Zuletzt die äussere Wurzel:\[ \left(x^{-\frac{17}{4}}\right)^{\frac{1}{3}} = x^{-\frac{17}{12}} \]', 'wurzel(3, sqrt(x**-5)/(x**2*wurzel(4, x**-1)))'),
  t(r'\(\displaystyle \sqrt[3]{a^2 b} : \sqrt[6]{\frac{a}{b}}\)', r'\(\sqrt{ab}\)', r'Für jede Basis die Exponenten einzeln sammeln:<br>\(a^{\frac{2}{3}} : a^{\frac{1}{6}} = a^{\frac{4}{6} - \frac{1}{6}} = a^{\frac{1}{2}}\)<br>\(b^{\frac{1}{3}} : b^{-\frac{1}{6}} = b^{\frac{2}{6} + \frac{1}{6}} = b^{\frac{1}{2}}\)<br>Beide Exponenten sind \(\frac{1}{2}\), also unter eine Quadratwurzel:\[ a^{\frac{1}{2}} \cdot b^{\frac{1}{2}} = \sqrt{ab} \]', 'wurzel(3, a**2*b)/wurzel(6, a/b)'),
 ]),

 dict(id='k19', kompetenz='1.2-1', stufe='kern', titel='Gleichwertige Terme', rechner=False, lernen='p8',
  auftrag=r'Ist der Term für alle \(x, y \gt 0\) gleich gross wie \(\displaystyle \sqrt[3]{\frac{x}{y^2}}\)? Antworte mit Richtig oder Falsch.', teile=[
  t(r'\(x^{\frac{1}{3}} \cdot y^{-\frac{2}{3}}\)', 'Richtig', r'Zähler und Nenner einzeln als Potenz schreiben: \(\sqrt[3]{\frac{x}{y^2}} = \frac{x^{\frac{1}{3}}}{y^{\frac{2}{3}}} = x^{\frac{1}{3}} \cdot y^{-\frac{2}{3}}\)', 'gleich(x**(1/3)*y**(-2/3), wurzel(3, x/y**2))'),
  t(r'\(\displaystyle \frac{\sqrt[3]{xy}}{y}\)', 'Richtig', r'Mit \(y = y^{\frac{3}{3}}\) wird \(\frac{x^{\frac{1}{3}} \cdot y^{\frac{1}{3}}}{y^{\frac{3}{3}}} = x^{\frac{1}{3}} \cdot y^{-\frac{2}{3}}\).', 'gleich(wurzel(3, x*y)/y, wurzel(3, x/y**2))'),
  t(r'\(\displaystyle \frac{x^{\frac{1}{3}}}{y^{\frac{3}{2}}}\)', 'Falsch', r'Der Wurzelexponent gehört in den Nenner des Exponenten: \(\sqrt[3]{y^2} = y^{\frac{2}{3}}\). Mit \(y = 64\) ist \(64^{\frac{2}{3}} = 16\), aber \(64^{\frac{3}{2}} = 512\).', 'gleich(64**(2/3), 64**1.5)'),
  t(r'\(\displaystyle \left(\frac{y^2}{x}\right)^{-\frac{1}{3}}\)', 'Richtig', r'Das Minus im Exponenten bildet den Kehrwert des Bruchs: \(\left(\frac{y^2}{x}\right)^{-\frac{1}{3}} = \left(\frac{x}{y^2}\right)^{\frac{1}{3}}\)', 'gleich((y**2/x)**(-1/3), wurzel(3, x/y**2))'),
 ]),

 dict(id='k20', kompetenz='1.2-1', stufe='kern', titel='Vor und unter der Wurzel', rechner=False, lernen='p9',
  auftrag='Zieh in a) bis c) möglichst viel vor die Wurzel. Schreib in d) und e) unter eine einzige Wurzel und vereinfache. Alle Variablen sind positiv.', teile=[
  t(r'\(\sqrt{72a^3}\)', r'\(6a\sqrt{2a}\)', r'Den grössten quadratischen Faktor abspalten:\[ \sqrt{36a^2 \cdot 2a} = \sqrt{36a^2} \cdot \sqrt{2a} = 6a\sqrt{2a} \]', 'sqrt(72*a**3)'),
  t(r'\(\sqrt[3]{40x^7}\)', r'\(2x^2 \cdot \sqrt[3]{5x}\)', r'Bei der dritten Wurzel braucht es Kubikzahlen und Exponenten, die durch \(3\) teilbar sind:\[ \sqrt[3]{8x^6 \cdot 5x} = 2x^2 \cdot \sqrt[3]{5x} \]', 'wurzel(3, 40*x**7)'),
  t(r'\(\sqrt{9x^3 + 9x^2}\)', r'\(3x\sqrt{x + 1}\)', r'Aus einer Summe lässt sich nichts herausziehen. Zuerst ausklammern:\[ \sqrt{9x^2(x + 1)} = 3x\sqrt{x + 1} \]', 'sqrt(9*x**3 + 9*x**2)'),
  t(r'\(\sqrt[3]{144} : \sqrt[3]{9} \cdot \sqrt[3]{4}\)', r'\(\sqrt[3]{64} = 4\)', r'Gleicher Wurzelexponent: Alles kommt unter eine Wurzel.\[ \sqrt[3]{144 : 9 \cdot 4} = \sqrt[3]{64} = 4 \]', 'wurzel(3, 144)/wurzel(3, 9)*wurzel(3, 4)'),
  t(r'\(\displaystyle \frac{x}{2} \cdot \sqrt{\frac{8}{x}}\)', r'\(\sqrt{2x}\)', r'Der Faktor \(\frac{x}{2}\) kommt als Quadrat unter die Wurzel:\[ \sqrt{\frac{x^2}{4} \cdot \frac{8}{x}} = \sqrt{\frac{8x^2}{4x}} = \sqrt{2x} \]', 'x/2*sqrt(8/x)'),
 ]),

 dict(id='k21', kompetenz='1.2-1', stufe='kern', titel='Rechnen mit Wurzeln', rechner=False, lernen='p9',
  auftrag=r'Fasse so weit wie möglich zusammen. Es gilt \(x \gt 0\).', teile=[
  t(r'\(\sqrt{50} + \sqrt{18} - \sqrt{8}\)', r'\(6\sqrt{2}\)', r'Zuerst bei jeder Wurzel möglichst viel herausziehen, dann gleiche Wurzeln wie gleiche Variablen zählen:\[ 5\sqrt{2} + 3\sqrt{2} - 2\sqrt{2} = 6\sqrt{2} \]', 'sqrt(50) + sqrt(18) - sqrt(8)'),
  t(r'\(\sqrt[3]{40} + \sqrt[3]{135}\)', r'\(5 \cdot \sqrt[3]{5}\)', r'\[ \sqrt[3]{8 \cdot 5} + \sqrt[3]{27 \cdot 5} = 2 \cdot \sqrt[3]{5} + 3 \cdot \sqrt[3]{5} \]\[ = 5 \cdot \sqrt[3]{5} \]', 'wurzel(3, 40) + wurzel(3, 135)'),
  t(r'\(2\sqrt{x} \cdot \left(3\sqrt{x} - \frac{1}{\sqrt{x}}\right)\)', r'\(6x - 2\)', r'Ausmultiplizieren, dabei ist \(\sqrt{x} \cdot \sqrt{x} = x\):\[ 6x - \frac{2\sqrt{x}}{\sqrt{x}} = 6x - 2 \]', '2*sqrt(x)*(3*sqrt(x) - 1/sqrt(x))'),
  t(r'\(\left(\sqrt{6} - \sqrt{2}\right)^2\)', r'\(8 - 4\sqrt{3}\)', r'Zweite binomische Formel:\[ 6 - 2 \cdot \sqrt{6} \cdot \sqrt{2} + 2 = 8 - 2\sqrt{12} \]Mit \(\sqrt{12} = 2\sqrt{3}\):\[ 8 - 4\sqrt{3} \]', '(sqrt(6) - sqrt(2))**2'),
 ]),

 dict(id='k22', kompetenz='1.2-1', stufe='kern', titel='Wurzeln im Nenner', rechner=False, lernen='p9',
  auftrag='Schreib ohne Wurzel im Nenner und vereinfache.', teile=[
  t(r'\(\displaystyle \frac{14}{\sqrt{7}}\)', r'\(2\sqrt{7}\)', r'Mit \(\sqrt{7}\) erweitern:\[ \frac{14 \cdot \sqrt{7}}{\sqrt{7} \cdot \sqrt{7}} = \frac{14\sqrt{7}}{7} = 2\sqrt{7} \]', '14/sqrt(7)'),
  t(r'\(\displaystyle \frac{1}{\sqrt[3]{4}}\)', r'\(\frac{\sqrt[3]{2}}{2}\)', r'Unter der dritten Wurzel soll eine Kubikzahl entstehen. Dazu mit \(\sqrt[3]{2}\) erweitern:\[ \frac{\sqrt[3]{2}}{\sqrt[3]{4} \cdot \sqrt[3]{2}} = \frac{\sqrt[3]{2}}{\sqrt[3]{8}} = \frac{\sqrt[3]{2}}{2} \]', '1/wurzel(3, 4)'),
  t(r'\(\displaystyle \frac{6}{\sqrt{10} - 2}\)', r'\(\sqrt{10} + 2\)', r'Mit der Summe erweitern, dann entsteht unten die dritte binomische Formel:\[ \frac{6\left(\sqrt{10} + 2\right)}{\left(\sqrt{10} - 2\right)\left(\sqrt{10} + 2\right)} = \frac{6\left(\sqrt{10} + 2\right)}{10 - 4} \]\[ = \sqrt{10} + 2 \]', '6/(sqrt(10) - 2)'),
 ]),

 dict(id='k23', kompetenz='1.2-1', stufe='kern', titel='Wurzelterme vereinfachen', rechner=False, lernen='p10',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(x \gt 4\).', teile=[
  t(r'\(\displaystyle \sqrt{x \cdot \sqrt{16x^2}} + \frac{x^{\frac{5}{3}}}{\sqrt[3]{x^2}}\)', r'\(3x\)', r'Der erste Summand, von innen nach aussen:\[ \sqrt{x \cdot 4x} = \sqrt{4x^2} = 2x \]Der zweite Summand:\[ x^{\frac{5}{3} - \frac{2}{3}} = x^1 = x \]Zusammen:\[ 2x + x = 3x \]', 'sqrt(x*sqrt(16*x**2)) + x**(5/3)/wurzel(3, x**2)', bedingung='x > 4'),
  t(r'\(\displaystyle \frac{\sqrt{x^2 - 8x + 16}}{x - 2\sqrt{x}}\)', r'\(\frac{\sqrt{x} + 2}{\sqrt{x}}\)', r'Unter der Wurzel steht ein Binom. Wegen \(x \gt 4\) ist \(x - 4\) positiv:\[ \sqrt{(x - 4)^2} = x - 4 = \left(\sqrt{x} + 2\right)\left(\sqrt{x} - 2\right) \]Unten \(\sqrt{x}\) ausklammern und kürzen:\[ \frac{\left(\sqrt{x} + 2\right)\left(\sqrt{x} - 2\right)}{\sqrt{x}\left(\sqrt{x} - 2\right)} = \frac{\sqrt{x} + 2}{\sqrt{x}} \]Auch \(1 + \frac{2}{\sqrt{x}}\) ist richtig.', 'sqrt(x**2 - 8*x + 16)/(x - 2*sqrt(x))', bedingung='x > 4.1'),
  t(r'\(\displaystyle \frac{\sqrt{x} - \frac{4}{\sqrt{x}}}{1 + \frac{2}{\sqrt{x}}}\)', r'\(\sqrt{x} - 2\)', r'Den Doppelbruch mit \(\sqrt{x}\) erweitern:\[ \frac{\sqrt{x} \cdot \sqrt{x} - 4}{\sqrt{x} + 2} = \frac{x - 4}{\sqrt{x} + 2} \]Der Zähler ist eine Differenz zweier Quadrate:\[ \frac{\left(\sqrt{x} + 2\right)\left(\sqrt{x} - 2\right)}{\sqrt{x} + 2} = \sqrt{x} - 2 \]', '(sqrt(x) - 4/sqrt(x))/(1 + 2/sqrt(x))', bedingung='x > 4'),
  t(r'\(\sqrt{x + 2\sqrt{x}} \cdot \sqrt{x - 2\sqrt{x}}\)', r'\(\sqrt{x^2 - 4x}\)', r'Beides unter eine Wurzel schreiben. Es entsteht die dritte binomische Formel:\[ \sqrt{\left(x + 2\sqrt{x}\right)\left(x - 2\sqrt{x}\right)} = \sqrt{x^2 - \left(2\sqrt{x}\right)^2} \]\[ = \sqrt{x^2 - 4x} \]', 'sqrt(x + 2*sqrt(x))*sqrt(x - 2*sqrt(x))', bedingung='x > 4'),
 ]),

 dict(id='k24', kompetenz='1.2-1', stufe='kern', titel='Aussagen über Summen', rechner=False, lernen='p10',
  auftrag=r'Gilt die Gleichung für alle positiven Zahlen \(a\) und \(b\)? Begründe durch eine Rechnung oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\sqrt{9a} = 3\sqrt{a}\)', 'Richtig', r'Unter der Wurzel steht ein Produkt: \(\sqrt{9a} = \sqrt{9} \cdot \sqrt{a} = 3\sqrt{a}\)', 'gleich(sqrt(9*a), 3*sqrt(a))'),
  t(r'\(\sqrt{a^2 + 4b^2} = a + 2b\)', 'Falsch', r'Gegenbeispiel \(a = 6\), \(b = 4\): \(\sqrt{36 + 64} = \sqrt{100} = 10\), aber \(6 + 2 \cdot 4 = 14\). Für die Wurzel aus einer Summe gibt es kein Gesetz.', 'gleich(sqrt(6**2 + 4*4**2), 6 + 2*4)'),
  t(r'\(\sqrt{a^2 + 6a + 9} = a + 3\)', 'Richtig', r'Der Term unter der Wurzel ist ein Quadrat: \(\sqrt{(a + 3)^2} = a + 3\). Das stimmt, weil \(a + 3\) positiv ist.', 'gleich(sqrt(a**2 + 6*a + 9), a + 3)'),
  t(r'\(\left(\sqrt{a} + \sqrt{b}\right)^2 = a + b\)', 'Falsch', r'Es fehlt das mittlere Glied der binomischen Formel: \(\left(\sqrt{a} + \sqrt{b}\right)^2 = a + 2\sqrt{ab} + b\)', 'gleich((sqrt(a) + sqrt(b))**2, a + b)'),
 ]),

 dict(id='k25', kompetenz='1.2-1', stufe='kern', titel='Erlaubte Zahlen', rechner=False, lernen='p11',
  auftrag=r'Für welche reellen Zahlen \(x\) ist der Term definiert?', terme=False, teile=[
  t(r'\(\sqrt{5 - 2x}\)', r'\(x \leq \frac{5}{2}\)', r'Unter der Wurzel darf keine negative Zahl stehen:\[ 5 - 2x \geq 0 \]\[ 5 \geq 2x \]\[ x \leq \frac{5}{2} \]', "bereich('5 - 2*x >= 0')"),
  t(r'\(\sqrt[4]{-x}\)', r'\(x \leq 0\)', r'Es muss \(-x \geq 0\) sein, also \(x \leq 0\). Das Minus vor \(x\) bedeutet nicht, dass \(-x\) negativ ist: Setzt man für \(x\) die Zahl \(-16\) ein, gibt es \(\sqrt[4]{16} = 2\).', "bereich('-x >= 0')"),
  t(r'\((x + 6)^{-\frac{1}{2}}\)', r'\(x \gt -6\)', r'Als Bruch schreiben: \(\frac{1}{\sqrt{x + 6}}\). Unter der Wurzel darf keine negative Zahl stehen, und der Nenner darf nicht \(0\) sein. Beides zusammen heisst:\[ x + 6 \gt 0 \]\[ x \gt -6 \]', "bereich('x + 6 > 0')"),
  t(r'\(\sqrt{x + 1} \cdot \sqrt{4 - x}\)', r'\(-1 \leq x \leq 4\)', r'Beide Wurzeln müssen definiert sein:<br>\(x + 1 \geq 0\), also \(x \geq -1\)<br>\(4 - x \geq 0\), also \(x \leq 4\)<br>Beides gilt für \(-1 \leq x \leq 4\).', "bereich('x + 1 >= 0 and 4 - x >= 0')"),
 ]),

 dict(id='k26', kompetenz='1.2-1', stufe='kern', titel='Unbekannte in der Potenz', rechner=False, lernen='p7',
  auftrag=r'Bestimme \(x\). In d) ist \(x \gt 0\).', teile=[
  t(r'\(3^{2x} : 3^5 = 27\)', r'\(x = 4\)', r'Beide Seiten als eine Potenz von \(3\) schreiben, dann die Exponenten vergleichen:\[ 3^{2x - 5} = 3^3 \]\[ 2x - 5 = 3 \]\[ x = 4 \]', '(log(3, 27) + 5)/2'),
  t(r'\(\left(\frac{1}{4}\right)^x = 8\)', r'\(x = -\frac{3}{2}\)', r'Beide Zahlen sind Potenzen von \(2\), denn \(\frac{1}{4} = 2^{-2}\):\[ 2^{-2x} = 2^3 \]\[ -2x = 3 \]\[ x = -\frac{3}{2} \]', 'log(1/4, 8)'),
  t(r'\(\sqrt[x]{64} = 2^{\frac{3}{4}}\)', r'\(x = 8\)', r'Links auch als Potenz von \(2\) schreiben:\[ \left(2^6\right)^{\frac{1}{x}} = 2^{\frac{6}{x}} \]\[ \frac{6}{x} = \frac{3}{4} \]\[ x = 6 \cdot \frac{4}{3} = 8 \]', 'log(2, 64)/(3/4)'),
  t(r'\(\sqrt{x^3} = 64\)', r'\(x = 16\)', r'Hier ist die Basis gesucht. Als Potenz schreiben:\[ x^{\frac{3}{2}} = 64 \]Beide Seiten mit \(\frac{2}{3}\) potenzieren, dann hat \(x\) den Exponenten \(1\):\[ x = 64^{\frac{2}{3}} = \left(\sqrt[3]{64}\right)^2 = 16 \]', '64**(2/3)'),
 ]),

 # ══ 1.2-1 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='1.2-1', stufe='vertiefung', titel='Kehrwerte und Summen', rechner=False, lernen='p3',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(a, b, x, y \gt 0\) und \(x \neq y\).', bedingung='abs(x - y) > 0.1', teile=[
  t(r'\((a^{-1} + b^{-1})^{-1}\)', r'\(\frac{ab}{a + b}\)', r'Zuerst die Klammer als einen Bruch schreiben, dann den Kehrwert bilden:\[ \left(\frac{1}{a} + \frac{1}{b}\right)^{-1} = \left(\frac{a + b}{ab}\right)^{-1} \]\[ = \frac{ab}{a + b} \]\(a + b\) wäre falsch: Den Exponenten darf man nicht auf Summanden verteilen.', '(a**-1 + b**-1)**-1', bedingung='a > 0'),
  t(r'\(\displaystyle \frac{x^{-2} - y^{-2}}{x^{-1} - y^{-1}}\)', r'\(\frac{x + y}{xy}\)', r'Der Zähler ist eine Differenz zweier Quadrate, denn \(x^{-2} = (x^{-1})^2\):\[ \frac{(x^{-1} + y^{-1})(x^{-1} - y^{-1})}{x^{-1} - y^{-1}} = x^{-1} + y^{-1} \]Als ein Bruch:\[ \frac{1}{x} + \frac{1}{y} = \frac{x + y}{xy} \]', '(x**-2 - y**-2)/(x**-1 - y**-1)'),
 ]),

 dict(id='v2', kompetenz='1.2-1', stufe='vertiefung', titel='Buchstaben im Exponenten', rechner=False, lernen='p8',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(x \gt 0\), und \(n\), \(p\) und \(q\) sind natürliche Zahlen ab \(2\).', teile=[
  t(r'\(\displaystyle 3 \cdot 2^{n + 2} - 0.25^{-n} \cdot 2^{-n} + \frac{8^n}{4^{n - 1}}\)', r'\(15 \cdot 2^n\)', r'Jeden Summanden mit \(2^n\) schreiben:<br>\(3 \cdot 2^{n + 2} = 12 \cdot 2^n\)<br>\(0.25^{-n} \cdot 2^{-n} = 2^{2n} \cdot 2^{-n} = 2^n\)<br>\(\frac{8^n}{4^{n - 1}} = 2^{3n - (2n - 2)} = 2^{n + 2} = 4 \cdot 2^n\)\[ (12 - 1 + 4) \cdot 2^n = 15 \cdot 2^n \]', '3*2**(n + 2) - 0.25**(-n)*2**(-n) + 8**n/4**(n - 1)'),
  t(r'\(\left(x^{\frac{p}{q}}\right)^2 \cdot x^{\frac{1 - p}{q}} : \sqrt[q]{x^p}\)', r'\(x^{\frac{1}{q}}\)', r'Alles als Potenz von \(x\) schreiben, jeder Exponent hat den Nenner \(q\):\[ x^{\frac{2p}{q}} \cdot x^{\frac{1 - p}{q}} : x^{\frac{p}{q}} = x^{\frac{2p + 1 - p - p}{q}} \]\[ = x^{\frac{1}{q}} \]', '(x**(p/q))**2*x**((1 - p)/q)/wurzel(q, x**p)'),
  t(r'\(\left(\sqrt[n]{x^2}\right)^{3n} \cdot \sqrt[n]{x^{-4n}}\)', r'\(x^2\)', r'Der erste Faktor:\[ \left(x^{\frac{2}{n}}\right)^{3n} = x^6 \]Der zweite Faktor:\[ x^{-\frac{4n}{n}} = x^{-4} \]Zusammen:\[ x^{6 - 4} = x^2 \]', 'wurzel(n, x**2)**(3*n)*wurzel(n, x**(-4*n))'),
 ]),

 dict(id='v3', kompetenz='1.2-1', stufe='vertiefung', titel='Gebrochene Exponenten', rechner=False, lernen='p8',
  auftrag='Vereinfache so weit wie möglich. Alle Variablen sind positiv.', teile=[
  t(r'\(\displaystyle \left(x^{\frac{3}{4}} + x^{\frac{1}{4}}\right)\left(x^{\frac{1}{4}} - x^{-\frac{1}{4}}\right)\)', r'\(x - 1\)', r'Ausmultiplizieren, bei jedem Produkt die Exponenten addieren:\[ x^1 - x^{\frac{1}{2}} + x^{\frac{1}{2}} - x^0 = x - 1 \]', '(x**0.75 + x**0.25)*(x**0.25 - x**-0.25)'),
  t(r'\(\displaystyle \frac{a^{\frac{1}{2}} - 4b^{\frac{1}{2}}}{a^{\frac{1}{4}} + 2b^{\frac{1}{4}}}\)', r'\(a^{\frac{1}{4}} - 2b^{\frac{1}{4}}\)', r'\(a^{\frac{1}{2}}\) ist das Quadrat von \(a^{\frac{1}{4}}\), und \(4b^{\frac{1}{2}}\) ist das Quadrat von \(2b^{\frac{1}{4}}\). Der Zähler ist also eine Differenz zweier Quadrate:\[ \frac{\left(a^{\frac{1}{4}} + 2b^{\frac{1}{4}}\right)\left(a^{\frac{1}{4}} - 2b^{\frac{1}{4}}\right)}{a^{\frac{1}{4}} + 2b^{\frac{1}{4}}} = a^{\frac{1}{4}} - 2b^{\frac{1}{4}} \]', '(a**0.5 - 4*b**0.5)/(a**0.25 + 2*b**0.25)'),
  t(r'\(\displaystyle \sqrt[3]{\frac{x^4}{\sqrt{x \cdot \sqrt[3]{x^2}}}}\)', r'\(x^{\frac{19}{18}}\)', r'Von innen nach aussen:\[ x \cdot \sqrt[3]{x^2} = x^{1 + \frac{2}{3}} = x^{\frac{5}{3}} \]\[ \frac{x^4}{\sqrt{x^{\frac{5}{3}}}} = x^{4 - \frac{5}{6}} = x^{\frac{19}{6}} \]\[ \sqrt[3]{x^{\frac{19}{6}}} = x^{\frac{19}{18}} \]', 'wurzel(3, x**4/sqrt(x*wurzel(3, x**2)))'),
 ]),

 dict(id='v4', kompetenz='1.2-1', stufe='vertiefung', titel='Summen im Nenner', rechner=False, lernen='p9',
  auftrag=r'Schreib ohne Wurzel im Nenner und vereinfache. Es gilt \(x \gt 0\).', teile=[
  t(r'\(\displaystyle \frac{2\sqrt{3} - 1}{\sqrt{3} + 2}\)', r'\(5\sqrt{3} - 8\)', r'Mit der Differenz \(2 - \sqrt{3}\) erweitern, dann bleibt der Nenner positiv:\[ \frac{\left(2\sqrt{3} - 1\right)\left(2 - \sqrt{3}\right)}{\left(2 + \sqrt{3}\right)\left(2 - \sqrt{3}\right)} = \frac{4\sqrt{3} - 6 - 2 + \sqrt{3}}{4 - 3} \]\[ = 5\sqrt{3} - 8 \]', '(2*sqrt(3) - 1)/(sqrt(3) + 2)'),
  t(r'\(\displaystyle \frac{1}{\sqrt{x + 1} - \sqrt{x}}\)', r'\(\sqrt{x + 1} + \sqrt{x}\)', r'Mit der Summe erweitern. Im Nenner fällt \(x\) weg:\[ \frac{\sqrt{x + 1} + \sqrt{x}}{(x + 1) - x} = \sqrt{x + 1} + \sqrt{x} \]', '1/(sqrt(x + 1) - sqrt(x))'),
  t(r'\(\displaystyle \frac{1}{\sqrt{2} + 1} + \frac{1}{\sqrt{3} + \sqrt{2}} + \frac{1}{2 + \sqrt{3}}\)', r'\(1\)', r'Jeden Bruch mit der Differenz erweitern. In jedem Nenner entsteht \(1\):<br>\(\frac{1}{\sqrt{2} + 1} = \frac{\sqrt{2} - 1}{2 - 1} = \sqrt{2} - 1\)<br>\(\frac{1}{\sqrt{3} + \sqrt{2}} = \frac{\sqrt{3} - \sqrt{2}}{3 - 2} = \sqrt{3} - \sqrt{2}\)<br>\(\frac{1}{2 + \sqrt{3}} = \frac{2 - \sqrt{3}}{4 - 3} = 2 - \sqrt{3}\)<br>In der Summe heben sich alle Wurzeln auf:\[ \sqrt{2} - 1 + \sqrt{3} - \sqrt{2} + 2 - \sqrt{3} = 1 \]', '1/(sqrt(2) + 1) + 1/(sqrt(3) + sqrt(2)) + 1/(2 + sqrt(3))'),
 ]),

 dict(id='v5', kompetenz='1.2-1', stufe='vertiefung', titel='Quadrat und Wurzel', rechner=False, lernen='p11', bereich=(-6, 6),
  auftrag=r'Schreib ohne Wurzel. \(x\) ist eine beliebige reelle Zahl, ausser es steht etwas anderes da.', teile=[
  t(r'\(\sqrt{49x^2}\)', r'\(7|x|\)', r'\(7x\) wäre für negative \(x\) negativ, eine Wurzel ist aber nie negativ. Darum braucht es den Betrag: \(\sqrt{49x^2} = 7|x|\)', 'sqrt(49*x**2)'),
  t(r'\(\sqrt{x^2 - 10x + 25}\) für \(x \lt 5\)', r'\(5 - x\)', r'\[ \sqrt{(x - 5)^2} = |x - 5| \]Für \(x \lt 5\) ist \(x - 5\) negativ. Der Betrag dreht das Vorzeichen um:\[ -(x - 5) = 5 - x \]', 'sqrt(x**2 - 10*x + 25)', bedingung='x < 5'),
  t(r'\(\displaystyle \frac{\sqrt{x^2}}{x} + \sqrt[4]{x^4}\) für \(x \lt 0\)', r'\(-1 - x\)', r'Für \(x \lt 0\) ist \(\sqrt{x^2} = |x| = -x\), und ebenso \(\sqrt[4]{x^4} = |x| = -x\).\[ \frac{-x}{x} + (-x) = -1 - x \]', 'sqrt(x**2)/x + (x**4)**0.25', bedingung='x < 0'),
 ]),

 # ══ 1.2-1 Zusatz ══════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='1.2-1', stufe='zusatz', titel='Zahlen aus Nullen und Einsen', rechner=False, lernen='p1',
  auftrag=r'Im Zweiersystem gehört zu jeder Stelle eine Potenz von \(2\), ganz rechts \(2^0\). Die Ziffernfolge 1011 bedeutet \(1 \cdot 2^3 + 0 \cdot 2^2 + 1 \cdot 2^1 + 1 \cdot 2^0 = 11\).', teile=[
  t(r'Welche Zahl gehört zur Ziffernfolge 1101010?', r'\(106\)', r'Die sieben Stellen gehören zu \(2^6\) bis \(2^0\). Nur die Stellen mit der Ziffer 1 zählen:\[ 2^6 + 2^5 + 2^3 + 2^1 = 64 + 32 + 8 + 2 = 106 \]', "sum(2**i for i, z in enumerate(reversed('1101010')) if z == '1')"),
  t(r'Schreib die Zahl \(75\) im Zweiersystem.', r'\(1001011\)', r'Immer die grösste Potenz von \(2\) abspalten, die noch Platz hat:\[ 75 = 64 + 8 + 2 + 1 = 2^6 + 2^3 + 2^1 + 2^0 \]Bei \(2^6\), \(2^3\), \(2^1\) und \(2^0\) steht eine 1, bei den übrigen Stellen eine 0.', "int(format(75, 'b'))", terme=False),
 ]),

 dict(id='z2', kompetenz='1.2-1', stufe='zusatz', titel='Ohne Wurzel im Nenner, ohne Wurzel in der Wurzel', rechner=False, lernen='p9',
  auftrag='Forme um wie verlangt.', teile=[
  t(r'Schreib \(\frac{1}{\sqrt[3]{2} - 1}\) ohne Wurzel im Nenner.<br>Hinweis: \((a - 1)(a^2 + a + 1) = a^3 - 1\)', r'\(\sqrt[3]{4} + \sqrt[3]{2} + 1\)',
    r'Im Hinweis \(a = \sqrt[3]{2}\) setzen. Dann ist \(a^2 = \sqrt[3]{4}\) und \(a^3 = 2\). Mit \(a^2 + a + 1\) erweitern:\[ \frac{\sqrt[3]{4} + \sqrt[3]{2} + 1}{\left(\sqrt[3]{2}\right)^3 - 1} = \frac{\sqrt[3]{4} + \sqrt[3]{2} + 1}{2 - 1} \]\[ = \sqrt[3]{4} + \sqrt[3]{2} + 1 \]', '1/(wurzel(3, 2) - 1)', werte=dict(a='wurzel(3, 2)')),
  t(r'Schreib \(\sqrt{7 + 4\sqrt{3}}\) als Summe einer ganzen Zahl und einer Wurzel.', r'\(2 + \sqrt{3}\)',
    r'Gesucht ist ein Binom \(\left(u + \sqrt{3}\right)^2 = u^2 + 2u\sqrt{3} + 3\), das gleich \(7 + 4\sqrt{3}\) ist. Der Vergleich der Wurzelglieder gibt \(2u = 4\), also \(u = 2\). Probe:\[ \left(2 + \sqrt{3}\right)^2 = 4 + 4\sqrt{3} + 3 = 7 + 4\sqrt{3} \]Beide Summanden sind positiv, darum ist die Wurzel \(2 + \sqrt{3}\).', 'sqrt(7 + 4*sqrt(3))', werte=dict(u='2')),
 ]),

 # ══ 1.2-2 Hierarchie der Operationen: Kern ════════════════════════════════════════════════════════
 dict(id='k27', kompetenz='1.2-2', stufe='kern', titel='Schritt für Schritt', rechner=False, lernen='p5',
  auftrag='Berechne. Schreib jeden Schritt auf.', teile=[
  t(r'\(35 - 4 \cdot 2^3\)', r'\(3\)', r'Potenz, dann Punkt, dann Strich:\[ 35 - 4 \cdot 8 = 35 - 32 = 3 \]', '35 - 4*2**3'),
  t(r'\(2 \cdot (7 - 4)^3 - 4^2\)', r'\(38\)', r'Die Klammer kommt zuerst:\[ 2 \cdot 3^3 - 4^2 = 2 \cdot 27 - 16 \]\[ = 54 - 16 = 38 \]', '2*(7 - 4)**3 - 4**2'),
  t(r'\(3 \cdot 2^{-2} + 2^0\)', r'\(\frac{7}{4}\)', r'Der Exponent \(-2\) gehört nur zur \(2\), nicht zur \(3\):\[ 3 \cdot \frac{1}{4} + 1 = \frac{3}{4} + 1 = \frac{7}{4} \]', '3*2**-2 + 2**0'),
  t(r'\(6 - (2 - 5)^3 : 9\)', r'\(9\)', r'\[ 6 - (-3)^3 : 9 = 6 - (-27) : 9 \]\[ = 6 - (-3) = 9 \]', '6 - (2 - 5)**3/9'),
 ]),

 dict(id='k28', kompetenz='1.2-2', stufe='kern', titel='Zuordnen: Was kommt zuletzt?', rechner=False, lernen='p5',
  auftrag=r'Nach der Operation, die man zuletzt rechnet, heisst der ganze Term. Zum Beispiel ist \(x \cdot y + 2\) eine Summe. Ordne zu. Eine Bezeichnung passt zweimal.',
  auswahl=['Summe', 'Differenz', 'Produkt', 'Quotient', 'Potenz'], terme=False, teile=[
  t(r'\(3x^2\)', 'Produkt', r'Zuerst wird \(x\) quadriert, dann mal \(3\) gerechnet.', "letzte('3*x**2')"),
  t(r'\((5x)^3\)', 'Potenz', r'Zuerst die Klammer, zuletzt hoch \(3\).', "letzte('(5*x)**3')"),
  t(r'\(5 + 7(x - 1)^3\)', 'Summe', r'Klammer, Potenz, Produkt, zuletzt plus \(5\).', "letzte('5 + 7*(x - 1)**3')"),
  t(r'\((x + 2)^2 : 5\)', 'Quotient', r'Klammer, Potenz, zuletzt durch \(5\).', "letzte('(x + 2)**2/5')"),
  t(r'\(2^{x + 1}\)', 'Potenz', r'Der Exponent wirkt wie eine Klammer. Zuerst \(x + 1\), zuletzt die Potenz.', "letzte('2**(x + 1)')"),
  t(r'\(x^2 - 4x\)', 'Differenz', r'Zuerst das Quadrat und das Produkt, zuletzt minus.', "letzte('x**2 - 4*x')"),
 ]),

 dict(id='k29', kompetenz='1.2-2', stufe='kern', titel='Rechenbäume', rechner=False, lernen='p5', bild=rechenbaeume(),
  auftrag='Die Bäume werden von unten nach oben gerechnet. Bei «hoch» steht links die Basis und rechts der Exponent. Schreib den Term zum Baum auf und berechne ihn.', teile=[
  t(r'Baum \(A\)', r'\(5 \cdot 2^3 - 4 = 36\)', r'Zuunterst steht \(2^3\), darüber das Produkt mit \(5\), zuoberst minus \(4\). Der Term braucht keine Klammer:\[ 5 \cdot 2^3 - 4 = 5 \cdot 8 - 4 = 36 \]', '5*2**3 - 4', terme=False),
  t(r'Baum \(B\)', r'\((5 \cdot 2)^3 - 4 = 996\)', r'Zuunterst steht das Produkt \(5 \cdot 2\). Es ist die Basis der Potenz und braucht eine Klammer:\[ (5 \cdot 2)^3 - 4 = 10^3 - 4 = 996 \]', '(5*2)**3 - 4', terme=False),
  t(r'Baum \(C\)', r'\(5 \cdot 2^{3 - 4} = \frac{5}{2}\)', r'Zuunterst steht die Differenz \(3 - 4\). Sie ist der Exponent:\[ 5 \cdot 2^{3 - 4} = 5 \cdot 2^{-1} = \frac{5}{2} \]', '5*2**(3 - 4)', terme=False),
 ]),

 dict(id='k30', kompetenz='1.2-2', stufe='kern', titel='Exponenten mit Rechnung', rechner=False, lernen='p5',
  auftrag=r'Berechne in a) und b). Schreib c) als eine einzige Potenz. Es gilt \(x \gt 0\).', teile=[
  t(r'\(4^{3^2} : (4^3)^2\)', r'\(64\)', r'Den Turm rechnet man von oben: \(4^{3^2} = 4^9\). Mit Klammer werden die Exponenten multipliziert: \((4^3)^2 = 4^6\).\[ 4^9 : 4^6 = 4^3 = 64 \]', '4**(3**2)/(4**3)**2'),
  t(r'\(-2^{4 - 2^2}\)', r'\(-1\)', r'Zuerst der ganze Exponent: \(4 - 2^2 = 4 - 4 = 0\). Dann die Potenz, zuletzt das Minus:\[ -2^0 = -1 \]', '-(2**(4 - 2**2))'),
  t(r'\((x^2)^{2^3} : x^{2^3}\)', r'\(x^8\)', r'In beiden Potenzen ist der Exponent \(2^3 = 8\):\[ (x^2)^8 : x^8 = x^{16 - 8} = x^8 \]', '(x**2)**(2**3)/x**(2**3)'),
 ]),

 dict(id='k31', kompetenz='1.2-2', stufe='kern', titel='Stimmt die Rechnung?', rechner=False, lernen='p5',
  auftrag='Richtig oder falsch? Begründe durch eine Rechnung.', teile=[
  t(r'\(5 \cdot 4^{\frac{1}{2}} = 20^{\frac{1}{2}}\)', 'Falsch', r'Der Exponent gehört nur zur \(4\): \(5 \cdot 4^{\frac{1}{2}} = 5 \cdot 2 = 10\). Rechts steht \(\sqrt{20} \approx 4.5\).', 'gleich(5*4**0.5, 20**0.5)'),
  t(r'\(4^{\frac{5}{2}} - 125^{\frac{1}{3}} = 27\)', 'Richtig', r'Zuerst beide Potenzen, dann die Differenz: \(4^{\frac{5}{2}} = 2^5 = 32\) und \(125^{\frac{1}{3}} = 5\). Es bleibt \(32 - 5 = 27\).', 'gleich(4**2.5 - 125**(1/3), 27)'),
  t(r'\(36 : 2^2 \cdot 3 = 3\)', 'Falsch', r'Punktrechnungen rechnet man von links nach rechts: \(36 : 4 \cdot 3 = 9 \cdot 3 = 27\). Für \(3\) bräuchte es eine Klammer: \(36 : (2^2 \cdot 3) = 3\).', 'gleich(36/2**2*3, 3)'),
  t(r'Für jede Zahl \(x \neq 0\) ist \(-x^2\) negativ.', 'Richtig', r'Zuerst wird quadriert, und \(x^2\) ist für \(x \neq 0\) positiv. Das Minus kommt erst danach. Zum Beispiel für \(x = -3\): \(-(-3)^2 = -9\).', 'all(-(k**2) < 0 for k in (-7, -3, -0.2, 0.4, 5))'),
 ]),

 dict(id='k32', kompetenz='1.2-2', stufe='kern', titel='Werte einsetzen', rechner=False, lernen='p5',
  auftrag='Setz ein und berechne.', terme=False, teile=[
  t(r'\(-x^2 - 5x\) für \(x = -6\)', r'\(-6\)', r'Negative Zahlen in Klammern einsetzen:\[ -(-6)^2 - 5 \cdot (-6) = -36 + 30 = -6 \]', '-((-6)**2) - 5*(-6)', werte=dict(x='-6')),
  t(r'\(x^{-2} - x^{-1}\) für \(x = -\frac{1}{2}\)', r'\(6\)', r'Der Kehrwert von \(-\frac{1}{2}\) ist \(-2\):\[ (-2)^2 - (-2)^1 = 4 + 2 = 6 \]', '(-1/2)**-2 - (-1/2)**-1', werte=dict(x='-1/2')),
  t(r'\((a - b)^2 \cdot a^b\) für \(a = 2\) und \(b = -1\)', r'\(\frac{9}{2}\)', r'\[ (2 - (-1))^2 \cdot 2^{-1} = 3^2 \cdot \frac{1}{2} = \frac{9}{2} \]', '(2 - (-1))**2*2**-1', werte=dict(a='2', b='-1')),
 ]),

 dict(id='k33', kompetenz='1.2-2', stufe='kern', titel='Mit dem Rechner', rechner=True, lernen='p5',
  auftrag='Berechne auf drei Dezimalen. Überlege zuerst, wo es bei der Eingabe Klammern braucht.', teile=[
  t(r'\(\sqrt[5]{20}\)', r'\(1.821\)', r'Als Potenz eingeben, der Bruch im Exponenten braucht eine Klammer:<br>[[20^(1÷5)|1.820564203]]<br>Ohne Klammer rechnet der Rechner \(20^1 : 5 = 4\).', '20**(1/5)'),
  t(r'\((-1.7)^4 - 1.7^3\)', r'\(3.439\)', r'Die negative Basis steht in Klammern:<br>[[(-1.7)^4-1.7^3|3.4391]]', '(-1.7)**4 - 1.7**3'),
  t(r'\(\displaystyle \frac{3^{0.4}}{2 + \sqrt[3]{6}}\)', r'\(0.407\)', r'Der ganze Nenner braucht eine Klammer:<br>[[3^(0.4)÷(2+6^(1÷3))|0.4065487417]]', '3**0.4/(2 + wurzel(3, 6))'),
 ]),

 # ══ 1.2-2 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v6', kompetenz='1.2-2', stufe='vertiefung', titel='Klammern setzen', rechner=False, lernen='p5',
  auftrag='Setz im Term ein einziges Klammerpaar, sodass er den verlangten Wert hat.', terme=False, teile=[
  t(r'\(2 + 3 \cdot 2^2\) soll \(20\) ergeben.', r'\((2 + 3) \cdot 2^2 = 20\)', r'Ohne Klammer gibt es \(2 + 3 \cdot 4 = 14\). Gesucht ist \(20\), das ist \(5 \cdot 4\), und \(5\) ist \(2 + 3\):\[ (2 + 3) \cdot 2^2 = 5 \cdot 4 = 20 \]', '(20, not gleich(2 + 3*2**2, 20), gleich((2 + 3)*2**2, 20))'),
  t(r'\(5 \cdot 2^2 - 3\) soll \(97\) ergeben.', r'\((5 \cdot 2)^2 - 3 = 97\)', r'Ohne Klammer gibt es \(5 \cdot 4 - 3 = 17\). Gesucht ist \(97\), das ist \(100 - 3\), und \(100\) ist \(10^2\):\[ (5 \cdot 2)^2 - 3 = 10^2 - 3 = 97 \]', '(97, not gleich(5*2**2 - 3, 97), gleich((5*2)**2 - 3, 97))'),
  t(r'\(-1 - 3^2 : 8\) soll \(2\) ergeben.', r'\((-1 - 3)^2 : 8 = 2\)', r'\(2\) ist \(16 : 8\), und \(16\) ist \((-4)^2\):\[ (-1 - 3)^2 : 8 = (-4)^2 : 8 = 16 : 8 = 2 \]', '(2, not gleich(-1 - 3**2/8, 2), gleich((-1 - 3)**2/8, 2))'),
 ]),

 dict(id='z3', kompetenz='1.2-2', stufe='zusatz', titel='Riesige Zahlen', rechner=False, lernen='p5',
  auftrag='Rechne ohne Rechner.', terme=False, teile=[
  t(r'Wie viele Stellen hat die Zahl \(4^{15} \cdot 5^{28}\)?', r'\(29\) Stellen', r'Zusammen sollen Zehnerpotenzen entstehen. Dazu \(4\) als \(2^2\) schreiben:\[ 4^{15} \cdot 5^{28} = 2^{30} \cdot 5^{28} \]\[ = 2^2 \cdot 2^{28} \cdot 5^{28} = 4 \cdot 10^{28} \]Das ist eine \(4\) mit \(28\) Nullen, also \(29\) Stellen.', 'len(str(4**15*5**28))'),
  t(r'Wie viele Nullen hat die Zahl \(5^{4^2} \cdot (2^4)^4\)?', r'\(16\) Nullen', r'Der Turm wird von oben gerechnet, \(4^2 = 16\). In der Klammer werden die Exponenten multipliziert, \(4 \cdot 4 = 16\):\[ 5^{16} \cdot 2^{16} = 10^{16} \]Das ist eine \(1\) mit \(16\) Nullen.', 'str(5**(4**2)*(2**4)**4).count("0")'),
 ]),

 # ══ Anwendungen über beide Kompetenzen ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='1.2-1', stufe='anwendung', niveau='einfach', titel='Regen auf dem Dach', rechner=False, lernen='p6',
  auftrag=r'Auf ein Flachdach von \(120\,\text{m}^2\) fallen \(15\,\text{mm}\) Regen. Rechne mit \(5 \cdot 10^{-9}\,\text{m}^3\) für einen Tropfen.', teile=[
  t(r'Wie viele Tropfen fallen auf das Dach? Gib die Zahl in wissenschaftlicher Schreibweise an.', r'\(3.6 \cdot 10^8\) Tropfen', r'Volumen des Wassers, \(15\,\text{mm}\) sind \(1.5 \cdot 10^{-2}\,\text{m}\):\[ V = 120 \cdot 1.5 \cdot 10^{-2} = 1.8 \]Das sind \(1.8\,\text{m}^3\). Durch das Volumen eines Tropfens teilen:\[ \frac{1.8}{5 \cdot 10^{-9}} = 0.36 \cdot 10^9 = 3.6 \cdot 10^8 \]Es sind \(360\) Millionen Tropfen.', '120*0.015/5e-9', werte=dict(V='120*0.015')),
  t(r'Der Regen fällt gleichmässig während \(2\) Stunden. Wie viele Tropfen treffen in jeder Sekunde einen Quadratmeter? Runde auf ganze Tropfen.', r'\(417\) Tropfen', r'Auf einen Quadratmeter fallen \(\frac{3.6 \cdot 10^8}{120} = 3 \cdot 10^6\) Tropfen.<br>\(2\) Stunden sind \(7200\) Sekunden:\[ \frac{3 \cdot 10^6}{7200} = \frac{30\,000}{72} \approx 417 \]', 'round(0.015/5e-9/7200)'),
 ]),

 dict(id='a2', kompetenz='1.2-1', stufe='anwendung', niveau='mittel', titel='Ladestationen', rechner=True, lernen='p7',
  auftrag=r'In einer Stadt hat sich die Anzahl der Ladestationen in \(5\) Jahren verdreifacht. Nimm an, dass sie jedes Jahr mit demselben Faktor \(q\) gewachsen ist.', teile=[
  t(r'Bestimme \(q\) auf drei Dezimalen. Um wie viel Prozent wuchs die Anzahl also jedes Jahr, auf ganze Prozent?', r'\(q \approx 1.246\), also rund \(25\,\%\)', r'Fünfmal der Faktor \(q\) gibt den Faktor \(3\):\[ q^5 = 3 \]\[ q = \sqrt[5]{3} = 3^{\frac{1}{5}} \approx 1.246 \][[3^(1÷5)|1.24573094]]<br>Jedes Jahr kommen \(24.6\,\%\) dazu, das sind rund \(25\,\%\).', '(3**(1/5), round(100*(3**(1/5) - 1))/100)', werte=dict(q='3**(1/5)')),
  t(r'Jemand rechnet: «Verdreifachen heisst plus \(200\,\%\), also sind es jedes Jahr plus \(40\,\%\).» Auf das Wievielfache wäre die Anzahl damit in \(5\) Jahren gewachsen, auf eine Dezimale?', r'Auf das \(5.4\)-fache', r'Plus \(40\,\%\) ist der Faktor \(1.4\):\[ 1.4^5 \approx 5.4 \][[1.4^5|5.37824]]<br>Das ist weit mehr als das Dreifache. Prozente bei wiederholtem Wachstum darf man nicht auf die Jahre verteilen, der Zuwachs vom Vorjahr wächst mit.', '1.4**5'),
 ]),

 dict(id='a3', kompetenz='1.2-1', stufe='anwendung', niveau='mittel', titel='Vierkant aus einem Rundstab', rechner=False, lernen='p9', bild=rundstab(),
  auftrag=r'Aus einem Rundstab mit dem Durchmesser \(d\) wird ein Stab mit quadratischem Querschnitt gefräst, so dick wie möglich.', teile=[
  t(r'Berechne die Seite \(s\) für \(d = 40\,\text{mm}\) exakt, ohne Wurzel im Nenner.', r'\(s = 20\sqrt{2}\,\text{mm}\)', r'Der Durchmesser ist die Diagonale des Quadrats. Nach Pythagoras:\[ s^2 + s^2 = 40^2 \]\[ 2s^2 = 1600 \]\[ s = \sqrt{800} = \sqrt{400 \cdot 2} = 20\sqrt{2} \]Das sind rund \(28.3\,\text{mm}\).', '40/sqrt(2)', werte=dict(s='40/sqrt(2)')),
  t(r'Zeige: Der Anteil des Querschnitts, der übrig bleibt, hängt nicht von \(d\) ab. Gib ihn exakt an.', r'Der Anteil ist immer \(\frac{2}{\pi}\).', r'Die Seite allgemein:\[ s = \frac{d}{\sqrt{2}} = d \cdot 2^{-\frac{1}{2}} \]Quadrat und Kreis:\[ s^2 = d^2 \cdot 2^{-1} = \frac{d^2}{2} \]\[ \pi \cdot \left(\frac{d}{2}\right)^2 = \frac{\pi d^2}{4} \]Der Anteil:\[ \frac{d^2}{2} : \frac{\pi d^2}{4} = \frac{d^2}{2} \cdot \frac{4}{\pi d^2} = \frac{2}{\pi} \]\(d^2\) kürzt sich weg. Übrig bleiben immer rund \(64\,\%\).', '(d/sqrt(2))**2/(pi*(d/2)**2)', werte=dict(s='d/sqrt(2)')),
 ]),

 dict(id='a4', kompetenz='1.2-1, 1.2-2', stufe='anwendung', niveau='mittel', titel='Durchfluss durch eine Kanüle', rechner=True, lernen='p5',
  auftrag=r'Eine Flüssigkeit fliesst aus einem Beutel durch eine Kanüle. Im Modell ist der Durchfluss \(Q = 40 \cdot \frac{h \cdot d^4}{L}\) (in \(\frac{\text{ml}}{\text{min}}\)). Dabei ist \(h\) die Höhe des Beutels in \(\text{cm}\), \(d\) der Innendurchmesser und \(L\) die Länge der Kanüle, beide in \(\text{mm}\).', teile=[
  t(r'Berechne \(Q\) für \(h = 90\), \(d = 0.8\) und \(L = 32\), auf ganze Zahlen gerundet.', r'\(Q \approx 46\,\frac{\text{ml}}{\text{min}}\)', r'Zuerst die Potenz, dann Produkt und Quotient:\[ Q = 40 \cdot \frac{90 \cdot 0.8^4}{32} \approx 46 \][[40×90×0.8^4÷32|46.08]]', '40*90*0.8**4/32', werte=dict(Q='40*90*0.8**4/32')),
  t(r'Einmal wird nur \(h\) verdoppelt, einmal nur \(d\). Mit welchem Faktor ändert sich \(Q\) jeweils? Woran siehst du das an der Formel?', r'Mit dem Faktor \(2\) bei \(h\) und dem Faktor \(16\) bei \(d\)', r'\(h\) steht als einfacher Faktor in der Formel. Doppeltes \(h\) gibt doppeltes \(Q\).<br>Der Exponent \(4\) gehört nur zu \(d\). Verdoppelt man \(d\), wird auch der Faktor \(2\) potenziert:\[ (2d)^4 = 2^4 \cdot d^4 = 16d^4 \]', '(40*2*h*d**4/L/(40*h*d**4/L), None, 40*h*(2*d)**4/L/(40*h*d**4/L))'),
  t(r'Der Durchfluss soll halb so gross werden. Mit welchem Faktor muss man \(d\) multiplizieren, wenn \(h\) und \(L\) gleich bleiben? Runde auf zwei Dezimalen.', r'Mit dem Faktor \(0.84\)', r'Ist \(k\) der gesuchte Faktor, so ist \(k^4 = \frac{1}{2}\):\[ k = \left(\frac{1}{2}\right)^{\frac{1}{4}} = \sqrt[4]{0.5} \approx 0.84 \][[0.5^(1÷4)|0.8408964153]]<br>Schon \(16\,\%\) weniger Durchmesser halbieren den Durchfluss.', '0.5**(1/4)', werte=dict(k='0.5**(1/4)')),
 ]),

 dict(id='a5', kompetenz='1.2-1', stufe='anwendung', niveau='anspruchsvoll', titel='Schiffsmodell im Schleppkanal', rechner=False, lernen='p8',
  auftrag=r'Ein Schiff ist \(k\)-mal so lang wie sein Modell. Damit die Wellen ähnlich aussehen, muss es \(k^{\frac{1}{2}}\)-mal so schnell fahren wie das Modell. Masse und Widerstandskraft sind beim Schiff \(k^3\)-mal so gross. Hier ist \(k = 25\).', teile=[
  t(r'Das Modell fährt mit \(1.2\,\frac{\text{m}}{\text{s}}\) und hat die Masse \(8\,\text{kg}\). Wie gross sind Geschwindigkeit und Masse des Schiffs?', r'\(6\,\frac{\text{m}}{\text{s}}\) und \(125\,\text{t}\)', r'Der Faktor für die Geschwindigkeit ist \(25^{\frac{1}{2}} = 5\):\[ 1.2 \cdot 5 = 6 \]Der Faktor für die Masse ist \(25^3 = 15\,625\):\[ 8 \cdot 15\,625 = 125\,000 \]\(125\,000\,\text{kg}\) sind \(125\,\text{t}\).', '(1.2*25**0.5, 8*25**3/1000)'),
  t(r'Die Leistung ist Kraft mal Geschwindigkeit. Mit welcher Potenz von \(k\) wächst sie?', r'Mit \(k^{\frac{7}{2}}\)', r'Die beiden Faktoren werden multipliziert, gleiche Basis:\[ k^3 \cdot k^{\frac{1}{2}} = k^{3 + \frac{1}{2}} = k^{\frac{7}{2}} \]', 'k**3*k**0.5'),
  t(r'Das Modell braucht eine Leistung von \(1.6\,\text{W}\). Welche Leistung braucht das Schiff in \(\text{kW}\)?', r'\(125\,\text{kW}\)', r'Zuerst die Wurzel, dann die Potenz:\[ 25^{\frac{7}{2}} = \left(\sqrt{25}\right)^7 = 5^7 = 78\,125 \]\[ 1.6 \cdot 78\,125 = 125\,000 \]\(125\,000\,\text{W}\) sind \(125\,\text{kW}\).', '1.6*25**3.5/1000'),
 ]),

 dict(id='a6', kompetenz='1.2-1, 1.2-2', stufe='anwendung', niveau='anspruchsvoll', titel='Antenne mit Muster', rechner=True, lernen='p4', bild=teppich(),
  auftrag=r'Eine quadratische Kupferfläche mit der Seite \(81\,\text{mm}\) (Stufe \(0\)) wird zur Antenne für mehrere Frequenzen. In jedem Schritt teilt man jedes Quadrat in \(9\) gleich grosse Quadrate und entfernt das mittlere.', teile=[
  t(r'Wie viele Quadrate hat Stufe \(4\), und wie lang ist die Seite eines dieser Quadrate?', r'\(4096\) Quadrate mit der Seite \(1\,\text{mm}\)', r'In jedem Schritt werden aus einem Quadrat \(8\) kleinere:\[ 8^4 = 4096 \]Die Seite wird jedes Mal durch \(3\) geteilt:\[ 81 \cdot 3^{-4} = \frac{81}{81} = 1 \]', '(8**4, 81*3**-4)'),
  t(r'Welcher Bruchteil der ursprünglichen Kupferfläche ist auf Stufe \(n\) noch da? Schreib ihn als eine einzige Potenz.', r'\(\left(\frac{8}{9}\right)^n\)', r'Es sind \(8^n\) Quadrate. Jedes hat die Seite \(81 \cdot 3^{-n}\), also den Anteil \((3^{-n})^2 = 3^{-2n} = 9^{-n}\) an der ganzen Fläche:\[ 8^n \cdot 9^{-n} = \frac{8^n}{9^n} = \left(\frac{8}{9}\right)^n \]', '8**n*(81*3**-n)**2/81**2'),
  t(r'Auf welcher Stufe ist zum ersten Mal weniger als die Hälfte der Kupferfläche übrig? Probiere mit dem Rechner.', r'Auf Stufe \(6\)', r'Mit wachsendem \(n\) wird der Anteil kleiner. Einsetzen:<br>[[(8÷9)^5|0.5549289573]]<br>[[(8÷9)^6|0.4932701843]]<br>Auf Stufe \(5\) ist es noch etwas mehr als die Hälfte, auf Stufe \(6\) weniger.', 'next(k for k in range(1, 30) if (8/9)**k < 0.5)'),
 ]),
]
