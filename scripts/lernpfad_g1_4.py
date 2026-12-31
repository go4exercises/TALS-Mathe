r"""Lernpfad 1.4 Zehnerpotenzen und Quadratwurzeln (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Abgrenzung: Exponenten sind ganze Zahlen, Wurzeln sind Quadratwurzeln. Brüche im Exponenten, höhere Wurzeln und Gleichungen mit der
Unbekannten im Exponenten gehören zu 1.2, 1.3 und 2.2 im Schwerpunktfach, Rechnen mit Termen ohne Potenzgesetze zu 1.3.
"""
from lernpfad_bild import BLAU, GRUEN, SCHWARZ, figur, schrift, vieleck

SEITE = dict(datei='lernpfade/zehnerpotenzen-quadratwurzeln.html', nr='1.4', titel='Zehnerpotenzen und Quadratwurzeln', matrix='g1', nav='g1-4',
             lead='41 Aufgaben mit 137 Teilaufgaben, von der einzelnen Potenz bis zu Wurzeltermen und Anwendungen. Zu jeder Aufgabe gibt es '
                  'das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Rechnen mit Brüchen, Ausklammern und die binomischen Formeln, zum Beispiel \((a + b)(a - b) = a^2 - b^2\).',
             vorlink=[('Präsentation Terme und Strukturen', 'praesentationen/terme-strukturen.html'), ('Themenseite Algebraische Terme', 'grundlagen/g1-3-algebraische-terme.html')],
             kurz=['Potenz- und Wurzelgesetze', 'Hierarchie der Operationen'],
             anwendung='Hier sind die beiden Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[135, 27], vertiefung=[26, 8], zusatz=[6, 6], anwendung=45)
UMFANG = {('kern', '1.4-1'): 91, ('kern', '1.4-2'): 15, ('vertiefung', '1.4-1'): 11, ('vertiefung', '1.4-2'): 3,
          ('zusatz', '1.4-1'): 2, ('zusatz', '1.4-2'): 2, ('anwendung', ''): 13}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

# Die Themen 7 und 8 der Präsentation (Brüche im Exponenten) gehören zum Schwerpunktfach
LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/potenzen.html#thema={n}') for n in (1, 2, 3, 4, 5, 6, 9, 10, 11)}
K, H = '1.4-1', '1.4-2'


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


def weiden():
    """Zwei Quadrate mit 1800 und 3200 Quadratmetern auf derselben Grundlinie, massstäblich."""
    m = 3.1                                                      # Pixel je Meter
    a, b, x, y = 1800 ** 0.5 * m, 3200 ** 0.5 * m, 12, 190
    quadrat = lambda x, s, farbe, fuellung: vieleck([(x, y), (x + s, y), (x + s, y - s), (x, y - s)], farbe, 2.4, fuellung)
    return figur('Zwei Quadrate stehen nebeneinander auf derselben Grundlinie und berühren sich. Das linke ist kleiner und mit 1800 Quadratmetern '
                 'angeschrieben, das rechte ist grösser und mit 3200 Quadratmetern angeschrieben.', 2 * x + a + b, y + 12,
                 quadrat(x, a, GRUEN, '#e4f0e7'), quadrat(x + a, b, BLAU, '#dfe9f5'),
                 schrift(x + a / 2, y - a / 2 - 6, 'Schafe', SCHWARZ, 15), schrift(x + a / 2, y - a / 2 + 16, '1800 m²', SCHWARZ, 15),
                 schrift(x + a + b / 2, y - b / 2 - 6, 'Ziegen', SCHWARZ, 15), schrift(x + a + b / 2, y - b / 2 + 16, '3200 m²', SCHWARZ, 15))


AUFGABEN = [

 # ══ 1.4-1 Potenzgesetze: Kern ═════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe oder rechne nach.', teile=[
  t(r'\(4^3\) und \(3^4\) haben denselben Wert.', 'Falsch', r'Basis und Exponent darf man nicht vertauschen: \(4^3 = 4 \cdot 4 \cdot 4 = 64\), aber \(3^4 = 3 \cdot 3 \cdot 3 \cdot 3 = 81\).', 'gleich(4**3, 3**4)'),
  t(r'\((-1)^{15} + (-1)^{20} = 0\)', 'Richtig', r'Der Exponent \(15\) ist ungerade, also ist \((-1)^{15} = -1\). Der Exponent \(20\) ist gerade, also ist \((-1)^{20} = 1\). Die Summe ist \(-1 + 1 = 0\).', 'gleich((-1)**15 + (-1)**20, 0)'),
  t(r'Verdoppelt man eine Zahl, so wird ihre dritte Potenz achtmal so gross.', 'Richtig', r'Der Faktor \(2\) wird mitpotenziert: \((2a)^3 = 2^3 \cdot a^3 = 8a^3\)', 'gleich((2*a)**3, 8*a**3)'),
  t(r'Je grösser die natürliche Zahl \(n\) ist, desto grösser ist \(0.5^n\).', 'Falsch', r'Jeder weitere Faktor \(0.5\) halbiert den Wert: \(0.5^1 = 0.5\), \(0.5^2 = 0.25\), \(0.5^3 = 0.125\). Die Potenzen werden immer kleiner.', 'all(0.5**(k + 1) > 0.5**k for k in range(1, 12))'),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Potenzen ausrechnen', rechner=False, lernen='p1',
  auftrag='Berechne.', teile=[
  t(r'\(0.2^3\)', r'\(0.008\)', r'\(0.2 \cdot 0.2 = 0.04\) und \(0.04 \cdot 0.2 = 0.008\). Es sind drei Stellen nach dem Punkt, denn jeder der drei Faktoren hat eine.', '0.2**3'),
  t(r'\(-7^2\)', r'\(-49\)', r'Ohne Klammer gehört das Minus nicht zur Basis: \(-(7 \cdot 7) = -49\)', '-(7**2)'),
  t(r'\(\left(-\frac{3}{4}\right)^3\)', r'\(-\frac{27}{64}\)', r'Drei negative Faktoren geben ein negatives Resultat. Zähler und Nenner werden einzeln potenziert: \(-\frac{3^3}{4^3} = -\frac{27}{64}\)', '(-3/4)**3'),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Exponent null und kleiner', rechner=False, lernen='p3',
  auftrag='Berechne. Gib das Resultat als gekürzten Bruch an.', teile=[
  t(r'\(2^{-5}\)', r'\(\frac{1}{32}\)', r'Der negative Exponent bedeutet den Kehrwert: \(\frac{1}{2^5} = \frac{1}{32}\)', '2**-5'),
  t(r'\((-6)^{-2}\)', r'\(\frac{1}{36}\)', r'Zuerst den Kehrwert schreiben, dann potenzieren: \(\frac{1}{(-6)^2} = \frac{1}{36}\)', '(-6)**-2'),
  t(r'\(\left(\frac{2}{7}\right)^{-2}\)', r'\(\frac{49}{4}\)', r'Der Kehrwert eines Bruchs vertauscht Zähler und Nenner: \(\left(\frac{7}{2}\right)^2 = \frac{49}{4}\)', '(2/7)**-2'),
  t(r'\((-5)^0 - 3^{-2}\)', r'\(\frac{8}{9}\)', r'Der Exponent null gibt bei jeder Basis ausser null den Wert \(1\), auch bei einer negativen. Für eine Differenz gibt es kein Potenzgesetz, darum beide Glieder einzeln berechnen:\[ 1 - \frac{1}{9} = \frac{9}{9} - \frac{1}{9} = \frac{8}{9} \]', '(-5)**0 - 3**-2'),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Oben oder unten', rechner=False, lernen='p3',
  auftrag='Schreib a) und b) ohne negative Exponenten, c) ohne Bruchstrich. Keine Variable ist null.', teile=[
  t(r'\(7y^{-2}\)', r'\(\frac{7}{y^2}\)', r'Der Exponent gehört nur zu \(y\). Die \(7\) bleibt im Zähler: \(7 \cdot \frac{1}{y^2} = \frac{7}{y^2}\)', '7*y**-2'),
  t(r'\(\displaystyle \frac{2a^{-3}}{b^{-4}}\)', r'\(\frac{2b^4}{a^3}\)', r'Wechselt ein Faktor die Seite des Bruchstrichs, so wechselt sein Exponent das Vorzeichen: \(a^{-3}\) kommt als \(a^3\) nach unten, \(b^{-4}\) als \(b^4\) nach oben.', '2*a**-3/b**-4'),
  t(r'\(\displaystyle \frac{1}{4k^2}\)', r'\(4^{-1} \cdot k^{-2}\)', r'Beide Faktoren des Nenners kommen nach oben. Die \(4\) hat den Exponenten \(1\), daraus wird \(-1\). Auch \(0.25k^{-2}\) ist richtig.', '1/(4*k**2)'),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Eine einzige Potenz', rechner=False, lernen='p2',
  auftrag='Schreib als eine einzige Potenz. Keine Variable ist null.', teile=[
  t(r'\(4^6 \cdot 4^3\)', r'\(4^9\)', r'Gleiche Basis, Produkt: Exponenten addieren. Die Basis bleibt gleich:\[ 4^{6 + 3} = 4^9 \]', '4**6*4**3'),
  t(r'\(\displaystyle \frac{y^3}{y^8}\)', r'\(y^{-5}\)', r'Gleiche Basis, Quotient: Exponenten subtrahieren, oben minus unten: \(y^{3 - 8} = y^{-5}\)', 'y**3/y**8'),
  t(r'\(\displaystyle \frac{c^2 \cdot c^7}{c^{-1}}\)', r'\(c^{10}\)', r'Oben addieren, dann den unteren Exponenten subtrahieren. Minus \((-1)\) wird plus:\[ c^{2 + 7 - (-1)} = c^{10} \]', 'c**2*c**7/c**-1'),
  t(r'\((-b)^6 \cdot b\)', r'\(b^7\)', r'Der Exponent \(6\) ist gerade, also ist \((-b)^6 = b^6\). Jetzt sind die Basen gleich, und \(b\) hat den Exponenten \(1\):\[ b^6 \cdot b^1 = b^7 \]', '(-b)**6*b'),
  t(r'\(2^{n + 3} \cdot 2^{n - 1}\) für eine natürliche Zahl \(n\)', r'\(2^{2n + 2}\)', r'Auch Exponenten mit Variablen werden addiert:\[ 2^{(n + 3) + (n - 1)} = 2^{2n + 2} \]', '2**(n + 3)*2**(n - 1)'),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Die fehlende Zahl', rechner=False, lernen='p2',
  auftrag='Welche Zahl gehört in die Lücke?', teile=[
  t(r'\(3^2 : 3^{\square} = 3^6\)', r'\(-4\)', r'Beim Dividieren werden die Exponenten subtrahiert: \(2 - (-4) = 6\). Der gesuchte Exponent ist \(-4\).', 'log(3, 3**2/3**6)'),
  t(r'\(8^2 = 2^{\square}\)', r'\(6\)', r'Auch \(8\) ist eine Potenz von \(2\). Bei der Potenz einer Potenz werden die Exponenten multipliziert:\[ 8^2 = \left(2^3\right)^2 = 2^6 \]', 'log(2, 8**2)'),
  t(r'\(\frac{1}{125} = 5^{\square}\)', r'\(-3\)', r'\(125 = 5^3\), und der Kehrwert braucht den negativen Exponenten: \(\frac{1}{5^3} = 5^{-3}\)', 'log(5, 1/125)'),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Klammern und Brüche', rechner=False, lernen='p4',
  auftrag='Vereinfache so weit wie möglich. Schreib ohne Klammern und ohne negative Exponenten. Keine Variable ist null.', teile=[
  t(r'\((4a^2 b)^2\)', r'\(16a^4 b^2\)', r'Der Exponent gilt für jeden Faktor in der Klammer. Bei \((a^2)^2\) die Exponenten multiplizieren:\[ 4^2 \cdot (a^2)^2 \cdot b^2 = 16a^4 b^2 \]', '(4*a**2*b)**2'),
  t(r'\((3n^{-2})^{-3}\)', r'\(\frac{n^6}{27}\)', r'Beide Faktoren bekommen den Exponenten \(-3\):\[ 3^{-3} \cdot n^{(-2) \cdot (-3)} = 3^{-3} \cdot n^6 = \frac{n^6}{27} \]', '(3*n**-2)**-3'),
  t(r'\(\displaystyle \frac{(ab^2)^3}{a^{-1} b^4}\)', r'\(a^4 b^2\)', r'Zuerst den Zähler potenzieren, dann für jede Basis einzeln subtrahieren:\[ \frac{a^3 b^6}{a^{-1} b^4} = a^{3 - (-1)} \cdot b^{6 - 4} = a^4 b^2 \]', '(a*b**2)**3/(a**-1*b**4)'),
  t(r'\(\displaystyle \left(\frac{x}{3y}\right)^{-2} \cdot \frac{x^3}{y}\)', r'\(9xy\)', r'Der negative Exponent kehrt den Bruch um:\[ \left(\frac{3y}{x}\right)^2 \cdot \frac{x^3}{y} = \frac{9y^2}{x^2} \cdot \frac{x^3}{y} \]Kürzen: \(x^{3 - 2} = x\) und \(y^{2 - 1} = y\). Es bleibt \(9xy\).', '(x/(3*y))**-2*x**3/y'),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Rechnen ohne Aufwand', rechner=False, lernen='p4',
  auftrag='Berechne im Kopf. Suche zuerst einen Weg, bei dem die Zahlen einfach werden.', teile=[
  t(r'\(\displaystyle \frac{45^2}{15^2}\)', r'\(9\)', r'Gleicher Exponent: Basen dividieren.\[ \left(\frac{45}{15}\right)^2 = 3^2 = 9 \]', '45**2/15**2'),
  t(r'\(4^7 \cdot 25^6\) als \(m \cdot 10^k\) mit \(1 \leq m \lt 10\)', r'\(4 \cdot 10^{12}\)', r'Von \(4^7\) einen Faktor abspalten, dann sind die Exponenten gleich:\[ 4 \cdot 4^6 \cdot 25^6 = 4 \cdot (4 \cdot 25)^6 \]\[ = 4 \cdot 100^6 = 4 \cdot (10^2)^6 = 4 \cdot 10^{12} \]', '4**7*25**6', terme=False),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Gleichwertig oder nicht?', rechner=False, lernen='p4',
  auftrag=r'Gegeben ist \(\displaystyle T = \left(\frac{x^2}{3}\right)^n \cdot \frac{6^n}{x^n}\) mit \(x \gt 0\) und einer natürlichen Zahl \(n \geq 3\). Hat der Term für alle erlaubten \(x\) und \(n\) denselben Wert wie \(T\)? Richtig heisst ja, Falsch heisst nein. Mehrere können richtig sein.', teile=[
  t(r'\(\displaystyle \left(\frac{6x^2}{3x}\right)^n\)', 'Richtig', r'Alle Faktoren haben den Exponenten \(n\), also darf man sie in eine Klammer nehmen: \(\left(\frac{x^2}{3}\right)^n \cdot \left(\frac{6}{x}\right)^n = \left(\frac{6x^2}{3x}\right)^n\)', 'gleich((6*x**2/(3*x))**n, (x**2/3)**n*6**n/x**n)'),
  t(r'\(2x^n\)', 'Falsch', r'In der Klammer kürzen: \(\left(\frac{6x^2}{3x}\right)^n = (2x)^n = 2^n \cdot x^n\). Der Exponent gehört auch zur \(2\).', 'gleich(2*x**n, (x**2/3)**n*6**n/x**n)'),
  t(r'\((2x)^n\)', 'Richtig', r'\(\frac{6^n}{3^n} = 2^n\) und \(\frac{x^{2n}}{x^n} = x^{2n - n} = x^n\). Zusammen ist das \(2^n \cdot x^n = (2x)^n\).', 'gleich((2*x)**n, (x**2/3)**n*6**n/x**n)'),
  t(r'\(2^n \cdot x^2\)', 'Falsch', r'Beim Dividieren werden Exponenten subtrahiert, nicht dividiert: \(\frac{x^{2n}}{x^n} = x^{2n - n} = x^n\), nicht \(x^2\).', 'gleich(2**n*x**2, (x**2/3)**n*6**n/x**n)', bedingung='n > 2.5'),
 ]),

 # ── Zehnerpotenzen ────────────────────────────────────────────────────────────────────────────────
 dict(id='k10', kompetenz=K, stufe='kern', titel='Zahlen umschreiben', rechner=False, lernen='p6', terme=False,
  auftrag=r'Schreib a) und b) in wissenschaftlicher Schreibweise, also als \(m \cdot 10^k\) mit \(1 \leq m \lt 10\).', teile=[
  t(r'\(0.000506\)', r'\(5.06 \cdot 10^{-4}\)', r'Der Punkt wandert \(4\) Stellen nach rechts, bis er hinter der ersten Ziffer steht, die nicht null ist. Der Exponent \(-4\) gleicht das aus.', '0.000506'),
  t(r'\(36\) Milliarden', r'\(3.6 \cdot 10^{10}\)', r'Eine Milliarde ist \(10^9\):\[ 36 \cdot 10^9 = 3.6 \cdot 10^1 \cdot 10^9 = 3.6 \cdot 10^{10} \]', '36*10**9'),
  t(r'\(8.02 \cdot 10^{-5}\) als Dezimalzahl', r'\(0.0000802\)', r'Der Exponent \(-5\) schiebt den Punkt um \(5\) Stellen nach links. Leere Stellen füllt man mit Nullen.', '8.02e-5'),
  t(r'\(0.00041\) als \(m \cdot 10^k\), wobei \(k\) durch \(3\) teilbar ist und \(1 \leq m \lt 1000\)', r'\(410 \cdot 10^{-6}\)', r'In wissenschaftlicher Schreibweise ist die Zahl \(4.1 \cdot 10^{-4}\). Der nächstkleinere Exponent, der durch \(3\) teilbar ist, heisst \(-6\):\[ 4.1 \cdot 10^2 \cdot 10^{-6} = 410 \cdot 10^{-6} \]So lässt sich der Vorsatz ablesen: \(0.00041\,\text{m}\) sind \(410\,\mu\text{m}\).', '0.00041', werte=dict(m='410', k='-6')),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Zuordnen: Wie viele Meter?', rechner=False, lernen='p6', terme=False,
  auftrag='Welche Länge in Metern gehört dazu? Eine Länge darf mehrmals oder gar nicht vorkommen.',
  auswahl=[rf'\(4 \cdot 10^{{{k}}}\,\text{{m}}\)' for k in (-8, -7, -6, -4, -3, 5, 8)], teile=[
  t(r'\(40\,\text{nm}\)', r'\(4 \cdot 10^{-8}\,\text{m}\)', r'Nano bedeutet \(10^{-9}\):\[ 40 \cdot 10^{-9} = 4 \cdot 10^{-8} \]', '40*10**-9'),
  t(r'\(0.4\,\text{mm}\)', r'\(4 \cdot 10^{-4}\,\text{m}\)', r'Milli bedeutet \(10^{-3}\):\[ 0.4 \cdot 10^{-3} = 4 \cdot 10^{-4} \]', '0.4*10**-3'),
  t(r'\(0.4\,\text{Gm}\)', r'\(4 \cdot 10^{8}\,\text{m}\)', r'Giga bedeutet \(10^9\):\[ 0.4 \cdot 10^9 = 4 \cdot 10^8 \]', '0.4*10**9'),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Flächen und Volumen umrechnen', rechner=False, lernen='p6', terme=False,
  auftrag=r'Rechne in die verlangte Einheit um. Schreib das Resultat in wissenschaftlicher Schreibweise.', teile=[
  t(r'\(6\,\text{cm}^2\) in Quadratmeter', r'\(6 \cdot 10^{-4}\,\text{m}^2\)', r'Ein Zentimeter ist \(10^{-2}\,\text{m}\). Bei Flächen wird auch die Zehnerpotenz quadriert, \((10^{-2})^2 = 10^{-4}\):\[ 6 \cdot 10^{-4} \]', '6*(10**-2)**2'),
  t(r'\(250\,\text{ml}\) in Kubikmeter', r'\(2.5 \cdot 10^{-4}\,\text{m}^3\)', r'Ein Milliliter ist ein Kubikzentimeter. Der Faktor zum Kubikmeter ist \((10^{-2})^3 = 10^{-6}\):\[ 250 \cdot 10^{-6} = 2.5 \cdot 10^{-4} \]', '250*(10**-2)**3'),
  t(r'\(2\,\text{m}^3\) in Mikroliter', r'\(2 \cdot 10^9\,\mu\text{l}\)', r'Ein Kubikmeter hat \(10^3\) Liter, ein Liter hat \(10^6\) Mikroliter:\[ 2 \cdot 10^3 \cdot 10^6 = 2 \cdot 10^9 \]Probe: Ein Mikroliter ist ein Kubikmillimeter, und \(1\,\text{m}^3\) hat \((10^3)^3 = 10^9\) Kubikmillimeter.', '2*10**3*10**6', werte=dict(mu='1')),
 ]),

 dict(id='k13', kompetenz=K, stufe='kern', titel='Rechnen mit Zehnerpotenzen', rechner=False, lernen='p6',
  auftrag='Berechne. Schreib das Resultat in wissenschaftlicher Schreibweise.', teile=[
  t(r'\(\displaystyle \frac{1.8 \cdot 10^4}{6 \cdot 10^{-3}}\)', r'\(3 \cdot 10^6\)', r'Getrennt dividieren. Beim Exponenten steht minus \((-3)\):\[ 0.3 \cdot 10^{4 - (-3)} = 0.3 \cdot 10^7 = 3 \cdot 10^6 \]', '1.8e4/6e-3'),
  t(r'\((5 \cdot 10^{-4})^2\)', r'\(2.5 \cdot 10^{-7}\)', r'Beide Faktoren werden quadriert:\[ 5^2 \cdot 10^{-8} = 25 \cdot 10^{-8} = 2.5 \cdot 10^{-7} \]', '(5e-4)**2'),
  t(r'\(\displaystyle \frac{(4 \cdot 10^3) \cdot (1.5 \cdot 10^{-7})}{2 \cdot 10^{-6}}\)', r'\(3 \cdot 10^2\)', r'Die Zahlen geben \(4 \cdot 1.5 : 2 = 3\), die Exponenten \(3 + (-7) - (-6) = 2\):\[ 3 \cdot 10^2 \]', '4e3*1.5e-7/2e-6'),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Addieren und vergleichen', rechner=False, lernen='p6',
  auftrag='Fasse a) und b) zusammen und schreib das Resultat in wissenschaftlicher Schreibweise. Ordne in c) die Zahlen aufsteigend.', teile=[
  t(r'\(4.1 \cdot 10^{-5} - 6 \cdot 10^{-6}\)', r'\(3.5 \cdot 10^{-5}\)', r'Zusammenfassen lassen sich nur Vielfache derselben Zehnerpotenz. Beide mit \(10^{-6}\) schreiben, aus \(10^{-5}\) wird \(10 \cdot 10^{-6}\):\[ 41 \cdot 10^{-6} - 6 \cdot 10^{-6} = 35 \cdot 10^{-6} \]\[ = 3.5 \cdot 10^{-5} \]', '4.1e-5 - 6e-6'),
  t(r'\(9 \cdot 10^{-9} + 65 \cdot 10^{-10} - 0.5 \cdot 10^{-9}\)', r'\(1.5 \cdot 10^{-8}\)', r'\(65 \cdot 10^{-10} = 6.5 \cdot 10^{-9}\), dann haben alle dieselbe Zehnerpotenz:\[ (9 + 6.5 - 0.5) \cdot 10^{-9} = 15 \cdot 10^{-9} \]\[ = 1.5 \cdot 10^{-8} \]', '9e-9 + 65e-10 - 0.5e-9'),
  t(r'\(3 \cdot 10^{-4}\); \(20 \cdot 10^{-5}\); \(0.1 \cdot 10^{-2}\)', r'\(20 \cdot 10^{-5}\); \(3 \cdot 10^{-4}\); \(0.1 \cdot 10^{-2}\)', r'Alle mit derselben Zehnerpotenz schreiben:<br>\(20 \cdot 10^{-5} = 2 \cdot 10^{-4}\)<br>\(0.1 \cdot 10^{-2} = 10 \cdot 10^{-4}\)<br>Es ist \(2 \lt 3 \lt 10\).', '(20e-5, 3e-4, 0.1e-2, 20e-5 < 3e-4 < 0.1e-2)'),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Potenzen zusammenfassen', rechner=False, lernen='p2',
  auftrag=r'Fasse zusammen: a) zu einer einzigen Potenz, b) zur Form \(k \cdot 2^n\), c) und d) zur Form \(k \cdot 10^n\). Dabei ist \(k\) eine Zahl und \(n\) eine natürliche Zahl.', teile=[
  t(r'\(3^{20} + 3^{20} + 3^{20}\)', r'\(3^{21}\)', r'Es sind drei gleiche Summanden:\[ 3 \cdot 3^{20} = 3^1 \cdot 3^{20} = 3^{21} \]\(3^{60}\) wäre falsch: Exponenten addiert man nur bei Produkten.', '3**20 + 3**20 + 3**20'),
  t(r'\(2^{n + 4} - 6 \cdot 2^n\)', r'\(10 \cdot 2^n\)', r'\(2^{n + 4} = 2^4 \cdot 2^n = 16 \cdot 2^n\). Jetzt \(2^n\) ausklammern:\[ (16 - 6) \cdot 2^n = 10 \cdot 2^n \]', '2**(n + 4) - 6*2**n'),
  t(r'\(\displaystyle \frac{10^{3n}}{10^{2n}} + 10^{n - 1}\)', r'\(1.1 \cdot 10^n\)', r'Der Bruch ist \(10^{3n - 2n} = 10^n\). Der zweite Summand ist \(10^{-1} \cdot 10^n = 0.1 \cdot 10^n\):\[ 1 \cdot 10^n + 0.1 \cdot 10^n = 1.1 \cdot 10^n \]', '10**(3*n)/10**(2*n) + 10**(n - 1)'),
  t(r'\(10^{n + 2} - 0.1^{-n - 1}\)', r'\(90 \cdot 10^n\)', r'\(0.1\) ist \(10^{-1}\). Die Exponenten multiplizieren:\[ 0.1^{-n - 1} = 10^{(-1) \cdot (-n - 1)} = 10^{n + 1} \]Beide Summanden mit \(10^n\) schreiben:\[ 100 \cdot 10^n - 10 \cdot 10^n = 90 \cdot 10^n \]', '10**(n + 2) - 0.1**(-n - 1)'),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Hefe im Tank', rechner=False, lernen='p6',
  auftrag=r'In einem Tank mit \(250\) Litern Flüssigkeit wächst Hefe. In jedem Milliliter sind \(8 \cdot 10^6\) Zellen. Eine Zelle hat ein Volumen von rund \(6 \cdot 10^{-17}\,\text{m}^3\).', terme=False, teile=[
  t('Wie viele Hefezellen sind im Tank? Gib die Zahl in wissenschaftlicher Schreibweise an.', r'\(2 \cdot 10^{12}\) Zellen', r'\(250\) Liter sind \(250 \cdot 10^3 = 2.5 \cdot 10^5\) Milliliter:\[ (2.5 \cdot 10^5) \cdot (8 \cdot 10^6) = 20 \cdot 10^{11} = 2 \cdot 10^{12} \]Das sind zwei Billionen Zellen.', '250*1000*8e6'),
  t('Welches Volumen haben alle Hefezellen zusammen? Gib es in Litern an.', r'\(0.12\,\text{l}\)', r'Anzahl mal Volumen einer Zelle:\[ (2 \cdot 10^{12}) \cdot (6 \cdot 10^{-17}) = 12 \cdot 10^{-5} \]\[ = 1.2 \cdot 10^{-4} \]Das sind Kubikmeter. Ein Kubikmeter hat \(10^3\) Liter:\[ 1.2 \cdot 10^{-4} \cdot 10^3 = 1.2 \cdot 10^{-1} = 0.12 \]', '250*1000*8e6*6e-17*1000'),
 ]),

 # ── Quadratwurzeln ────────────────────────────────────────────────────────────────────────────────
 dict(id='k17', kompetenz=K, stufe='kern', titel='Aussagen über Wurzeln', rechner=False, lernen='p11',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\sqrt{64} = \pm 8\)', 'Falsch', r'Die Wurzel ist eine einzige Zahl, und zwar die nicht negative: \(\sqrt{64} = 8\). Zwei Lösungen, \(8\) und \(-8\), hat die Gleichung \(x^2 = 64\).', 'gleich(sqrt(64), -8)', werte=dict(x='8')),
  t(r'\(\sqrt{(-11)^2} = 11\)', 'Richtig', r'Zuerst wird quadriert, dann die Wurzel gezogen: \(\sqrt{(-11)^2} = \sqrt{121} = 11\)', 'gleich(sqrt((-11)**2), 11)'),
  t(r'Die Wurzel aus einer positiven Zahl ist immer kleiner als die Zahl selbst.', 'Falsch', r'Bei Zahlen zwischen \(0\) und \(1\) ist es umgekehrt. Gegenbeispiel: \(\sqrt{0.25} = 0.5\), und \(0.5 \gt 0.25\).', 'sqrt(0.25) < 0.25'),
  t(r'Für \(x = 3\) ist \(\sqrt{x - 7}\) nicht definiert.', 'Richtig', r'Unter der Wurzel steht \(3 - 7 = -4\). Das Quadrat einer reellen Zahl ist nie negativ, also gibt es keine reelle Zahl mit dem Quadrat \(-4\).', "undefiniert('sqrt(3 - 7)')"),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Wurzeln ohne Rechner', rechner=False, lernen='p11',
  auftrag=r'Berechne a) und b), beantworte c). Schreib d) und e) ohne Wurzel, dort ist \(x \gt 0\).', teile=[
  t(r'\(\sqrt{0.0036}\)', r'\(0.06\)', r'\(0.06^2 = 0.0036\). Aus vier Stellen nach dem Punkt werden zwei.', 'sqrt(0.0036)'),
  t(r'\(\sqrt{90\,000}\)', r'\(300\)', r'In zwei Faktoren zerlegen: \(\sqrt{9} \cdot \sqrt{10\,000} = 3 \cdot 100 = 300\)', 'sqrt(90000)'),
  t(r'Zwischen welchen zwei aufeinanderfolgenden ganzen Zahlen liegt \(\sqrt{130}\)?', r'Zwischen \(11\) und \(12\)', r'Benachbarte Quadratzahlen suchen: \(11^2 = 121\) und \(12^2 = 144\). Die Zahl \(130\) liegt dazwischen, also liegt \(\sqrt{130}\) zwischen \(11\) und \(12\).', '(floor(sqrt(130)), floor(sqrt(130)) + 1)', terme=False),
  t(r'\(\sqrt{81x^6}\)', r'\(9x^3\)', r'Gesucht ist ein Term, dessen Quadrat \(81x^6\) ist: \((9x^3)^2 = 81x^6\). Der Exponent wird halbiert, nicht radiziert.', 'sqrt(81*x**6)'),
  t(r'\(\sqrt{x^2 + 14x + 49}\)', r'\(x + 7\)', r'Aus einer Summe darf man die Wurzel nicht gliedweise ziehen. Hier steht aber ein Quadrat, denn \(2 \cdot x \cdot 7 = 14x\) und \(7^2 = 49\):\[ \sqrt{(x + 7)^2} = x + 7 \]Das stimmt, weil \(x + 7\) positiv ist.', 'sqrt(x**2 + 14*x + 49)'),
 ]),

 dict(id='k19', kompetenz=K, stufe='kern', titel='Wurzeln verrechnen', rechner=False, lernen='p9',
  auftrag=r'Berechne a) bis c) ohne Rechner. Schreib d) mit einer einzigen Wurzel und ohne Faktor davor. Ordne in e) aufsteigend. Es gilt \(a \gt 0\).', teile=[
  t(r'\(\sqrt{5} \cdot \sqrt{45}\)', r'\(15\)', r'Ein Produkt von Wurzeln ist die Wurzel des Produkts: \(\sqrt{5 \cdot 45} = \sqrt{225} = 15\)', 'sqrt(5)*sqrt(45)'),
  t(r'\(\displaystyle \frac{\sqrt{98}}{\sqrt{2}}\)', r'\(7\)', r'Dasselbe gilt für Quotienten: \(\sqrt{\frac{98}{2}} = \sqrt{49} = 7\)', 'sqrt(98)/sqrt(2)'),
  t(r'\(\displaystyle \frac{\sqrt{63a^5}}{\sqrt{7a}}\)', r'\(3a^2\)', r'Zuerst unter einer Wurzel kürzen:\[ \sqrt{\frac{63a^5}{7a}} = \sqrt{9a^4} = 3a^2 \]', 'sqrt(63*a**5)/sqrt(7*a)'),
  t(r'\(\frac{1}{2} \cdot \sqrt{28}\)', r'\(\sqrt{7}\)', r'Ein positiver Faktor kommt als Quadrat unter die Wurzel:\[ \sqrt{\frac{1}{4} \cdot 28} = \sqrt{7} \]', '1/2*sqrt(28)'),
  t(r'\(5\sqrt{2}\); \(7\); \(4\sqrt{3}\)', r'\(4\sqrt{3}\); \(7\); \(5\sqrt{2}\)', r'Alles unter eine Wurzel bringen:<br>\(5\sqrt{2} = \sqrt{25 \cdot 2} = \sqrt{50}\)<br>\(7 = \sqrt{49}\)<br>\(4\sqrt{3} = \sqrt{16 \cdot 3} = \sqrt{48}\)<br>Die grössere Zahl unter der Wurzel gibt die grössere Wurzel.', '(4*sqrt(3), 7, 5*sqrt(2), 4*sqrt(3) < 7 < 5*sqrt(2))'),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Vor die Wurzel', rechner=False, lernen='p9',
  auftrag=r'Zieh so viel wie möglich vor die Wurzel. Es gilt \(a, b \gt 0\).', teile=[
  t(r'\(\sqrt{108}\)', r'\(6\sqrt{3}\)', r'Die grösste Quadratzahl abspalten, die \(108\) teilt: \(\sqrt{36 \cdot 3} = 6\sqrt{3}\). Wer mit \(\sqrt{9 \cdot 12} = 3\sqrt{12}\) beginnt, muss weiterrechnen: In \(12\) steckt noch die Quadratzahl \(4\).', 'sqrt(108)'),
  t(r'\(\sqrt{0.75}\)', r'\(\frac{\sqrt{3}}{2}\)', r'Als Bruch schreiben: \(\sqrt{\frac{3}{4}} = \frac{\sqrt{3}}{\sqrt{4}} = \frac{\sqrt{3}}{2}\). Auch \(0.5\sqrt{3}\) ist richtig.', 'sqrt(0.75)'),
  t(r'\(\sqrt{24a^4 b}\)', r'\(2a^2\sqrt{6b}\)', r'\(4\) und \(a^4\) sind Quadrate, \(6b\) bleibt unter der Wurzel:\[ \sqrt{4a^4 \cdot 6b} = 2a^2\sqrt{6b} \]', 'sqrt(24*a**4*b)'),
  t(r'\(\sqrt{4x^2 + 12}\)', r'\(2\sqrt{x^2 + 3}\)', r'Aus einer Summe lässt sich nichts herausziehen. Zuerst ausklammern:\[ \sqrt{4(x^2 + 3)} = 2\sqrt{x^2 + 3} \]Weiter geht es nicht, denn \(x^2 + 3\) ist wieder eine Summe.', 'sqrt(4*x**2 + 12)'),
 ]),

 dict(id='k21', kompetenz=K, stufe='kern', titel='Wurzeln zusammenfassen', rechner=False, lernen='p9',
  auftrag=r'Fasse so weit wie möglich zusammen. Es gilt \(x \gt 0\).', teile=[
  t(r'\(6\sqrt{5} - \sqrt{5} + 2\sqrt{3}\)', r'\(5\sqrt{5} + 2\sqrt{3}\)', r'Gleiche Wurzeln zählt man wie gleiche Variablen, \(\sqrt{5}\) ist \(1 \cdot \sqrt{5}\):\[ (6 - 1)\sqrt{5} + 2\sqrt{3} = 5\sqrt{5} + 2\sqrt{3} \]Verschiedene Wurzeln bleiben stehen.', '6*sqrt(5) - sqrt(5) + 2*sqrt(3)'),
  t(r'\(2\sqrt{45} + \sqrt{80} - \sqrt{5}\)', r'\(9\sqrt{5}\)', r'Zuerst teilweise die Wurzel ziehen:<br>\(2\sqrt{45} = 2 \cdot 3\sqrt{5} = 6\sqrt{5}\)<br>\(\sqrt{80} = \sqrt{16 \cdot 5} = 4\sqrt{5}\)\[ 6\sqrt{5} + 4\sqrt{5} - \sqrt{5} = 9\sqrt{5} \]', '2*sqrt(45) + sqrt(80) - sqrt(5)'),
  t(r'\(6 \cdot \sqrt{\frac{1}{3}} + \sqrt{27}\)', r'\(5\sqrt{3}\)', r'Den Bruch unter der Wurzel mit \(3\) erweitern, damit im Nenner eine Quadratzahl steht:\[ 6 \cdot \sqrt{\frac{3}{9}} = 6 \cdot \frac{\sqrt{3}}{3} = 2\sqrt{3} \]Zusammen mit \(\sqrt{27} = 3\sqrt{3}\):\[ 2\sqrt{3} + 3\sqrt{3} = 5\sqrt{3} \]', '6*sqrt(1/3) + sqrt(27)'),
  t(r'\(\sqrt{50x} - 2\sqrt{2x}\)', r'\(3\sqrt{2x}\)', r'\(\sqrt{50x} = \sqrt{25 \cdot 2x} = 5\sqrt{2x}\), also:\[ 5\sqrt{2x} - 2\sqrt{2x} = 3\sqrt{2x} \]', 'sqrt(50*x) - 2*sqrt(2*x)'),
 ]),

 dict(id='k22', kompetenz=K, stufe='kern', titel='Klammern mit Wurzeln', rechner=False, lernen='p10',
  auftrag='Multipliziere aus und vereinfache so weit wie möglich.', teile=[
  t(r'\(\sqrt{3} \cdot \left(\sqrt{12} + \sqrt{6}\right)\)', r'\(6 + 3\sqrt{2}\)', r'Jeden Summanden mit \(\sqrt{3}\) multiplizieren:\[ \sqrt{36} + \sqrt{18} = 6 + 3\sqrt{2} \]', 'sqrt(3)*(sqrt(12) + sqrt(6))'),
  t(r'\(\left(\sqrt{10} - 3\sqrt{2}\right)^2\)', r'\(28 - 12\sqrt{5}\)', r'Zweite binomische Formel. Es ist \(\left(3\sqrt{2}\right)^2 = 9 \cdot 2 = 18\):\[ 10 - 2 \cdot \sqrt{10} \cdot 3\sqrt{2} + 18 = 28 - 6\sqrt{20} \]Mit \(\sqrt{20} = 2\sqrt{5}\):\[ 28 - 12\sqrt{5} \]', '(sqrt(10) - 3*sqrt(2))**2'),
  t(r'\(\left(\sqrt{6} + 2\right)\left(\sqrt{3} - \sqrt{2}\right)\)', r'\(\sqrt{2}\)', r'Jeden Summanden mit jedem multiplizieren:\[ \sqrt{18} - \sqrt{12} + 2\sqrt{3} - 2\sqrt{2} \]Teilweise die Wurzel ziehen, dann zusammenfassen:\[ 3\sqrt{2} - 2\sqrt{3} + 2\sqrt{3} - 2\sqrt{2} = \sqrt{2} \]', '(sqrt(6) + 2)*(sqrt(3) - sqrt(2))'),
  t(r'\(\left(5 + \sqrt{7}\right)^2 - \left(5 - \sqrt{7}\right)^2\)', r'\(20\sqrt{7}\)', r'Beide Quadrate ausrechnen:<br>\(\left(5 + \sqrt{7}\right)^2 = 25 + 10\sqrt{7} + 7 = 32 + 10\sqrt{7}\)<br>\(\left(5 - \sqrt{7}\right)^2 = 25 - 10\sqrt{7} + 7 = 32 - 10\sqrt{7}\)<br>Beim Subtrahieren die Klammer setzen:\[ 32 + 10\sqrt{7} - \left(32 - 10\sqrt{7}\right) = 20\sqrt{7} \]', '(5 + sqrt(7))**2 - (5 - sqrt(7))**2'),
 ]),

 dict(id='k23', kompetenz=K, stufe='kern', titel='Gilt das immer?', rechner=False, lernen='p10',
  auftrag=r'Gilt die Gleichung für alle positiven Zahlen \(a\) und \(b\)? Begründe durch eine Rechnung oder nenne ein Gegenbeispiel.', teile=[
  t(r'\((a + b)^{-1} = a^{-1} + b^{-1}\)', 'Falsch', r'Gegenbeispiel \(a = b = 1\): Links steht \(2^{-1} = \frac{1}{2}\), rechts \(1 + 1 = 2\). Ein Exponent lässt sich auf Faktoren verteilen, nicht auf Summanden.', 'gleich((a + b)**-1, a**-1 + b**-1)', werte=dict(a='1', b='1')),
  t(r'\(\sqrt{16 + a^2} = 4 + a\)', 'Falsch', r'Gegenbeispiel \(a = 3\). Links steht \(\sqrt{16 + 9} = \sqrt{25} = 5\), rechts \(4 + 3 = 7\). Für die Wurzel aus einer Summe gibt es kein Gesetz.', 'gleich(sqrt(16 + a**2), 4 + a)', werte=dict(a='3')),
  t(r'\(\sqrt{a} + \sqrt{a} = \sqrt{4a}\)', 'Richtig', r'Zwei gleiche Summanden sind \(2\sqrt{a}\). Den Faktor \(2\) unter die Wurzel nehmen: \(2\sqrt{a} = \sqrt{4} \cdot \sqrt{a} = \sqrt{4a}\)', 'gleich(sqrt(a) + sqrt(a), sqrt(4*a))'),
 ]),

 dict(id='k24', kompetenz=K, stufe='kern', titel='Keine Wurzel im Nenner', rechner=False, lernen='p9',
  auftrag=r'Schreib ohne Wurzel im Nenner und vereinfache. Es gilt \(x \gt 0\).', teile=[
  t(r'\(\displaystyle \frac{12}{\sqrt{6}}\)', r'\(2\sqrt{6}\)', r'Mit \(\sqrt{6}\) erweitern, denn \(\sqrt{6} \cdot \sqrt{6} = 6\):\[ \frac{12 \cdot \sqrt{6}}{\sqrt{6} \cdot \sqrt{6}} = \frac{12\sqrt{6}}{6} = 2\sqrt{6} \]', '12/sqrt(6)'),
  t(r'\(\displaystyle \sqrt{\frac{5}{8}}\)', r'\(\frac{\sqrt{10}}{4}\)', r'Unter der Wurzel mit \(2\) erweitern, dann steht unten die Quadratzahl \(16\):\[ \sqrt{\frac{10}{16}} = \frac{\sqrt{10}}{\sqrt{16}} = \frac{\sqrt{10}}{4} \]', 'sqrt(5/8)'),
  t(r'\(\displaystyle \frac{\sqrt{18} + 9}{\sqrt{3}}\)', r'\(\sqrt{6} + 3\sqrt{3}\)', r'Jeden Summanden durch \(\sqrt{3}\) teilen:<br>\(\frac{\sqrt{18}}{\sqrt{3}} = \sqrt{\frac{18}{3}} = \sqrt{6}\)<br>\(\frac{9}{\sqrt{3}} = \frac{9\sqrt{3}}{3} = 3\sqrt{3}\)\[ \sqrt{6} + 3\sqrt{3} \]', '(sqrt(18) + 9)/sqrt(3)'),
  t(r'\(\displaystyle \frac{x}{\sqrt{5x}}\)', r'\(\frac{\sqrt{5x}}{5}\)', r'Mit \(\sqrt{5x}\) erweitern und \(x\) kürzen:\[ \frac{x \cdot \sqrt{5x}}{5x} = \frac{\sqrt{5x}}{5} \]', 'x/sqrt(5*x)'),
 ]),

 dict(id='k25', kompetenz=K, stufe='kern', titel='Wurzelterme vereinfachen', rechner=False, lernen='p10',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(x \gt 9\).', bereich=(9.1, 20), teile=[
  t(r'\(\sqrt{(x + 6)^2 - 24x}\)', r'\(x - 6\)', r'Unter der Wurzel zuerst ausmultiplizieren und zusammenfassen:\[ \sqrt{x^2 + 12x + 36 - 24x} = \sqrt{x^2 - 12x + 36} \]Das ist das Quadrat von \(x - 6\):\[ \sqrt{(x - 6)^2} = x - 6 \]Das stimmt, weil \(x - 6\) für \(x \gt 9\) positiv ist.', 'sqrt((x + 6)**2 - 24*x)'),
  t(r'\(\displaystyle \frac{x^2 - 81}{\sqrt{x - 9} \cdot \sqrt{x + 9}}\)', r'\(\sqrt{x^2 - 81}\)', r'Im Nenner beide Wurzeln unter eine bringen, dann steht darunter die dritte binomische Formel:\[ \sqrt{(x - 9)(x + 9)} = \sqrt{x^2 - 81} \]\(x^2 - 81\) ist positiv, also ist der Zähler \(\sqrt{x^2 - 81} \cdot \sqrt{x^2 - 81}\). Kürzen:\[ \frac{x^2 - 81}{\sqrt{x^2 - 81}} = \sqrt{x^2 - 81} \]Weiter geht es nicht: \(x - 9\) wäre falsch.', '(x**2 - 81)/(sqrt(x - 9)*sqrt(x + 9))'),
  t(r'\(\displaystyle \frac{\left(\sqrt{x} + 3\right)\left(\sqrt{x} - 3\right)}{\sqrt{x^2 - 9x}} \cdot \sqrt{x}\)', r'\(\sqrt{x - 9}\)', r'Oben steht die dritte binomische Formel, unten lässt sich \(x\) ausklammern:\[ \frac{x - 9}{\sqrt{x(x - 9)}} \cdot \sqrt{x} = \frac{x - 9}{\sqrt{x} \cdot \sqrt{x - 9}} \cdot \sqrt{x} \]\(\sqrt{x}\) kürzen:\[ \frac{x - 9}{\sqrt{x - 9}} = \sqrt{x - 9} \]', '(sqrt(x) + 3)*(sqrt(x) - 3)/sqrt(x**2 - 9*x)*sqrt(x)'),
  t(r'\(\displaystyle \frac{x + \sqrt{x}}{1 + \frac{1}{\sqrt{x}}}\)', r'\(x\)', r'Mit \(\sqrt{x}\) erweitern, dann verschwindet der kleine Bruch im Nenner:\[ \frac{\sqrt{x} \cdot (x + \sqrt{x})}{\sqrt{x} + 1} = \frac{x\sqrt{x} + x}{\sqrt{x} + 1} \]Oben \(x\) ausklammern und kürzen:\[ \frac{x\left(\sqrt{x} + 1\right)}{\sqrt{x} + 1} = x \]', '(x + sqrt(x))/(1 + 1/sqrt(x))'),
 ]),

 # ══ 1.4-1 Vertiefung ══════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Lange Potenzterme', rechner=False, lernen='p4',
  auftrag='Vereinfache so weit wie möglich. Schreib das Resultat ohne negative Exponenten. Alle Variablen sind positive ganze Zahlen.', teile=[
  t(r'\(\displaystyle \left(\frac{3a^2}{b^{-1}}\right)^2 : \left(\frac{a}{3b}\right)^{-3}\)', r'\(\frac{a^7}{3b}\)', r'Beide Klammern einzeln auflösen:\[ \left(3a^2 b\right)^2 = 9a^4 b^2 \]\[ \left(\frac{a}{3b}\right)^{-3} = \left(\frac{3b}{a}\right)^3 = \frac{27b^3}{a^3} \]Dividieren heisst mit dem Kehrwert multiplizieren:\[ 9a^4 b^2 \cdot \frac{a^3}{27b^3} = \frac{a^7}{3b} \]', '(3*a**2/b**-1)**2/(a/(3*b))**-3', terme=False),
  t(r'\(\displaystyle \frac{\left(x^{m + 1}\right)^2 \cdot x^{-m}}{x^{2 - m}}\)', r'\(x^{2m}\)', r'Zähler: \(2(m + 1) - m = m + 2\). Den ganzen Exponenten des Nenners subtrahieren, darum die Klammer:\[ x^{m + 2 - (2 - m)} = x^{m + 2 - 2 + m} = x^{2m} \]', '(x**(m + 1))**2*x**-m/x**(2 - m)'),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Summen im Bruch', rechner=False, lernen='p2',
  auftrag=r'Vereinfache a) und b) so weit wie möglich. Schreib c) als eine einzige Potenz von \(10\). Es gilt \(a \gt 0\), und \(m\) und \(n\) sind natürliche Zahlen.', teile=[
  t(r'\(\displaystyle \frac{a^8 - a^6}{a^7 + a^6}\)', r'\(a - 1\)', r'Kürzen darf man nur Faktoren. Darum oben und unten \(a^6\) ausklammern:\[ \frac{a^6(a^2 - 1)}{a^6(a + 1)} = \frac{(a + 1)(a - 1)}{a + 1} = a - 1 \]', '(a**8 - a**6)/(a**7 + a**6)'),
  t(r'\(\displaystyle \frac{4 \cdot 3^{n + 2} - 3^n}{7 \cdot 3^{n - 1}}\)', r'\(15\)', r'Im Zähler \(3^n\) ausklammern, \(3^{n + 2} = 9 \cdot 3^n\):\[ \frac{(36 - 1) \cdot 3^n}{7 \cdot 3^{n - 1}} = \frac{35}{7} \cdot 3^{n - (n - 1)} \]\[ = 5 \cdot 3^1 = 15 \]', '(4*3**(n + 2) - 3**n)/(7*3**(n - 1))'),
  t(r'\(\displaystyle \frac{0.1^m \cdot 1000^n}{0.01^m \cdot 10^{n - 1}}\)', r'\(10^{m + 2n + 1}\)', r'Alles als Potenz von \(10\) schreiben, \(0.1 = 10^{-1}\), \(1000 = 10^3\) und \(0.01 = 10^{-2}\):\[ \frac{10^{-m} \cdot 10^{3n}}{10^{-2m} \cdot 10^{n - 1}} = \frac{10^{-m + 3n}}{10^{-2m + n - 1}} \]Den ganzen Exponenten des Nenners subtrahieren, darum die Klammer:\[ 10^{-m + 3n - (-2m + n - 1)} = 10^{m + 2n + 1} \]', '0.1**m*1000**n/(0.01**m*10**(n - 1))'),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Zwei Glieder und zwei Wurzeln', rechner=False, lernen='p10',
  auftrag='Schreib a) und b) ohne Wurzel im Nenner. Schreib c) ohne Wurzel. Vereinfache so weit wie möglich.', teile=[
  t(r'\(\displaystyle \frac{8}{\sqrt{11} + \sqrt{3}}\)', r'\(\sqrt{11} - \sqrt{3}\)', r'Mit der Differenz erweitern. Dann steht unten die dritte binomische Formel, und die Wurzeln fallen weg:\[ \frac{8\left(\sqrt{11} - \sqrt{3}\right)}{\left(\sqrt{11} + \sqrt{3}\right)\left(\sqrt{11} - \sqrt{3}\right)} = \frac{8\left(\sqrt{11} - \sqrt{3}\right)}{11 - 3} \]\[ = \sqrt{11} - \sqrt{3} \]', '8/(sqrt(11) + sqrt(3))', platz=17),
  t(r'\(\displaystyle \frac{1 + \sqrt{5}}{3 - \sqrt{5}}\)', r'\(2 + \sqrt{5}\)', r'Mit der Summe \(3 + \sqrt{5}\) erweitern:\[ \frac{\left(1 + \sqrt{5}\right)\left(3 + \sqrt{5}\right)}{9 - 5} = \frac{3 + \sqrt{5} + 3\sqrt{5} + 5}{4} \]\[ = \frac{8 + 4\sqrt{5}}{4} = 2 + \sqrt{5} \]', '(1 + sqrt(5))/(3 - sqrt(5))', platz=18),
  t(r'\(\sqrt{(2x + 3)^2} + \sqrt{4x^2 - 12x + 9}\) für \(-1.5 \lt x \lt 1.5\)', r'\(6\)', r'Unter der zweiten Wurzel steht \((2x - 3)^2\). Die Wurzel aus einem Quadrat ist der Betrag:\[ |2x + 3| + |2x - 3| \]Für die erlaubten \(x\) ist \(2x + 3\) positiv und \(2x - 3\) negativ. Der zweite Betrag dreht das Vorzeichen um:\[ 2x + 3 - (2x - 3) = 6 \]', 'sqrt((2*x + 3)**2) + sqrt(4*x**2 - 12*x + 9)', bedingung='-1.5 < x < 1.5', platz=18),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Variablen unter der Wurzel', rechner=False, lernen='p9',
  auftrag=r'Vereinfache a) und b) so weit wie möglich. Schreib c) ohne Wurzel im Nenner. Es gilt \(x \gt 4\).', bereich=(4.1, 12), teile=[
  t(r'\(\left(\sqrt{12x} - \sqrt{3x}\right)^2\)', r'\(3x\)', r'Zuerst die Klammer vereinfachen, \(\sqrt{12x} = \sqrt{4 \cdot 3x} = 2\sqrt{3x}\):\[ \left(2\sqrt{3x} - \sqrt{3x}\right)^2 = \left(\sqrt{3x}\right)^2 = 3x \]', '(sqrt(12*x) - sqrt(3*x))**2', platz=14),
  t(r'\(\displaystyle \frac{\sqrt{x^5} + \left(\sqrt{x}\right)^3}{\sqrt{x}}\)', r'\(x^2 + x\)', r'Jeden Summanden durch \(\sqrt{x}\) teilen:<br>\(\frac{\sqrt{x^5}}{\sqrt{x}} = \sqrt{x^4} = x^2\)<br>\(\frac{\left(\sqrt{x}\right)^3}{\sqrt{x}} = \left(\sqrt{x}\right)^2 = x\)\[ x^2 + x \]', '(sqrt(x**5) + sqrt(x)**3)/sqrt(x)', platz=16),
  t(r'\(\displaystyle \frac{\sqrt{x}}{\sqrt{x} + 2}\)', r'\(\frac{x - 2\sqrt{x}}{x - 4}\)', r'Mit der Differenz \(\sqrt{x} - 2\) erweitern. Sie ist nicht null, weil \(x \gt 4\) ist. Unten steht dann die dritte binomische Formel:\[ \frac{\sqrt{x} \cdot \left(\sqrt{x} - 2\right)}{\left(\sqrt{x} + 2\right)\left(\sqrt{x} - 2\right)} = \frac{x - 2\sqrt{x}}{x - 4} \]', 'sqrt(x)/(sqrt(x) + 2)', platz=16),
 ]),

 # ══ 1.4-1 Zusatz ══════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Mehr Ziffern als die Anzeige', rechner=False, lernen='p1',
  auftrag='Löse ohne Rechner.', terme=False, teile=[
  t(r'Welches ist die letzte Ziffer von \(7^{102}\)?', r'\(9\)', r'Für die letzte Ziffer zählt nur die letzte Ziffer der Zahl davor. Die Potenzen \(7^1\), \(7^2\), \(7^3\), \(7^4\), \(7^5\) enden auf \(7\), \(9\), \(3\), \(1\), \(7\). Nach vier Schritten beginnt es von vorn.<br>\(102 = 25 \cdot 4 + 2\), also endet \(7^{102}\) wie \(7^2 = 49\).', '7**102 % 10'),
  t(r'Zeige: \(4^{51} + 4^{50}\) ist durch \(5\) teilbar.', r'\(4^{51} + 4^{50} = 5 \cdot 4^{50}\)', r'\(4^{50}\) ausklammern:\[ 4 \cdot 4^{50} + 4^{50} = (4 + 1) \cdot 4^{50} = 5 \cdot 4^{50} \]\(5\) ist ein Faktor und \(4^{50}\) eine ganze Zahl, also ist die Summe durch \(5\) teilbar.', '(4**51 + 4**50, (4**51 + 4**50) % 5 == 0)'),
 ]),

 # ══ 1.4-2 Hierarchie der Operationen: Kern ════════════════════════════════════════════════════════
 dict(id='k26', kompetenz=H, stufe='kern', titel='Schritt für Schritt', rechner=False, lernen='p5',
  auftrag='Berechne. Gib das Resultat als ganze Zahl oder als gekürzten Bruch an.', teile=[
  t(r'\((5 - 2 \cdot 4)^3 + 20\)', r'\(-7\)', r'Zuerst die Klammer, darin Punkt vor Strich: \(5 - 8 = -3\).\[ (-3)^3 + 20 = -27 + 20 = -7 \]', '(5 - 2*4)**3 + 20'),
  t(r'\(48 : 2^3 \cdot 3\)', r'\(18\)', r'Zuerst die Potenz. Mal und geteilt stehen auf derselben Stufe, darum von links nach rechts:\[ 48 : 8 \cdot 3 = 6 \cdot 3 = 18 \]', '48/2**3*3'),
  t(r'\(\displaystyle \frac{2^5 - \sqrt{4}}{3 \cdot 2}\)', r'\(5\)', r'Der Bruchstrich wirkt wie Klammern um Zähler und Nenner:\[ \frac{32 - 2}{6} = \frac{30}{6} = 5 \]', '(2**5 - sqrt(4))/(3*2)'),
  t(r'\(\displaystyle \frac{3}{4 \cdot 5^{-2}}\)', r'\(\frac{75}{4}\)', r'Der Exponent gehört nur zur \(5\), nicht zur \(4\). Aus \(5^{-2}\) im Nenner wird \(5^2\) im Zähler:\[ \frac{3 \cdot 5^2}{4} = \frac{75}{4} \]', '3/(4*5**-2)'),
  t(r'\(\sqrt{10^2 \cdot 2^{-2} + 24}\)', r'\(7\)', r'Die Wurzel wirkt wie eine Klammer: Zuerst alles darunter ausrechnen, \(100 \cdot \frac{1}{4} = 25\).\[ \sqrt{25 + 24} = \sqrt{49} = 7 \]', 'sqrt(10**2*2**-2 + 24)'),
 ]),

 dict(id='k27', kompetenz=H, stufe='kern', titel='Zuordnen: Von der Anweisung zum Term', rechner=False, lernen='p5',
  auftrag=r'Zu jeder Rechenanweisung gehört ein Term. Ordne zu. \(a\) und \(b\) sind positiv. Ein Term darf mehrmals oder gar nicht vorkommen.',
  auswahl=[r'\(a^2 + b^2\)', r'\((a + b)^2\)', r'\(a + b^2\)', r'\(\sqrt{a^2 + b^2}\)', r'\(\sqrt{a} + \sqrt{b}\)', r'\(\left(\sqrt{a} + \sqrt{b}\right)^2\)'], terme=False, teile=[
  t(r'Addiere die beiden Zahlen und quadriere das Ergebnis.', r'\((a + b)^2\)', r'Zuerst kommt die Summe, darum braucht sie eine Klammer.', '(a + b)**2'),
  t(r'Quadriere beide Zahlen, addiere die Quadrate und zieh aus der Summe die Wurzel.', r'\(\sqrt{a^2 + b^2}\)', r'Die Wurzel kommt zuletzt und reicht über die ganze Summe. Sie ersetzt die Klammer.', 'sqrt(a**2 + b**2)'),
  t(r'Zieh aus beiden Zahlen die Wurzel, addiere und quadriere das Ergebnis.', r'\(\left(\sqrt{a} + \sqrt{b}\right)^2\)', r'Zuletzt wird quadriert, also steht die Summe der Wurzeln in einer Klammer. Der Term ist nicht gleich \(a + b\): Beim Ausmultiplizieren kommt noch \(2\sqrt{ab}\) dazu.', '(sqrt(a) + sqrt(b))**2'),
  t(r'Quadriere die zweite Zahl und addiere das Ergebnis zur ersten.', r'\(a + b^2\)', r'Die Potenz kommt ohnehin vor der Summe, es braucht keine Klammer. Quadriert wird nur \(b\).', 'a + b**2'),
 ]),

 dict(id='k28', kompetenz=H, stufe='kern', titel='Werte einsetzen', rechner=False, lernen='p5',
  auftrag='Setze ein und berechne.', terme=False, teile=[
  t(r'\(x^2 - 2x^3\) für \(x = -2\)', r'\(20\)', r'Negative Zahlen in Klammern einsetzen:\[ (-2)^2 - 2 \cdot (-2)^3 = 4 - 2 \cdot (-8) \]\[ = 4 + 16 = 20 \]', '(-2)**2 - 2*(-2)**3', werte=dict(x='-2')),
  t(r'\(\sqrt{b^2 - 4ac}\) für \(a = 2\), \(b = -7\) und \(c = 3\)', r'\(5\)', r'\[ \sqrt{(-7)^2 - 4 \cdot 2 \cdot 3} = \sqrt{49 - 24} \]\[ = \sqrt{25} = 5 \]', 'sqrt((-7)**2 - 4*2*3)', werte=dict(a='2', b='-7', c='3')),
  t(r'\(\displaystyle \frac{a^2 - b^{-1}}{ab}\) für \(a = 3\) und \(b = \frac{1}{2}\)', r'\(\frac{14}{3}\)', r'Der Kehrwert von \(\frac{1}{2}\) ist \(2\). Zähler und Nenner einzeln:<br>\(3^2 - 2 = 7\)<br>\(3 \cdot \frac{1}{2} = \frac{3}{2}\)\[ 7 : \frac{3}{2} = 7 \cdot \frac{2}{3} = \frac{14}{3} \]', '(3**2 - (1/2)**-1)/(3*1/2)', werte=dict(a='3', b='1/2')),
 ]),

 dict(id='k29', kompetenz=H, stufe='kern', titel='Mit dem Rechner', rechner=True, lernen='p5',
  auftrag='Berechne auf drei Dezimalen. Überlege zuerst, wo es bei der Eingabe Klammern braucht.', teile=[
  t(r'\(\sqrt{7.3^2 + 4.1^2}\)', r'\(8.373\)', r'Die ganze Summe steht unter der Wurzel:<br>[[√(7.3^2+4.1^2)|8.372574276]]', 'sqrt(7.3**2 + 4.1**2)'),
  t(r'\(\displaystyle \frac{(-2.4)^3}{1 + \sqrt{5}}\)', r'\(-4.272\)', r'Die negative Basis und der ganze Nenner brauchen Klammern:<br>[[(-2.4)^3÷(1+√(5))|-4.27185093]]', '(-2.4)**3/(1 + sqrt(5))'),
  t(r'\(\displaystyle \frac{6.2 \cdot 10^{-3}}{\sqrt{0.018}}\)', r'\(0.046\)', r'Der Exponent \(-3\) gehört nur zur \(10\):<br>[[6.2×10^(-3)÷√(0.018)|0.04621207153]]', '6.2e-3/sqrt(0.018)'),
 ]),

 # ══ 1.4-2 Vertiefung und Zusatz ═══════════════════════════════════════════════════════════════════
 dict(id='v5', kompetenz=H, stufe='vertiefung', titel='Potenzen im Exponenten', rechner=False, lernen='p5',
  auftrag='Berechne. Schreib jeden Schritt auf.', teile=[
  t(r'\(2^{3^2} - (2^3)^2\)', r'\(448\)', r'Ein Turm wird von oben gerechnet: \(2^{3^2} = 2^9 = 512\). Mit Klammer ist \((2^3)^2 = 8^2 = 64\).\[ 512 - 64 = 448 \]', '2**(3**2) - (2**3)**2'),
  t(r'\(\sqrt{2^{2^3}} - (-2)^{2^2}\)', r'\(0\)', r'Beide Exponenten zuerst: \(2^3 = 8\) und \(2^2 = 4\).\[ \sqrt{2^8} - (-2)^4 = \sqrt{256} - 16 \]\[ = 16 - 16 = 0 \]', 'sqrt(2**(2**3)) - (-2)**(2**2)'),
  t(r'\(\displaystyle \frac{\left(\sqrt{2^4 + 3^2} - 2\right)^{-2}}{3^{-3}}\)', r'\(3\)', r'Von innen nach aussen. Unter der Wurzel steht \(16 + 9 = 25\), in der Klammer also \(5 - 2 = 3\):\[ \frac{3^{-2}}{3^{-3}} = 3^{-2 - (-3)} = 3^1 = 3 \]', '(sqrt(2**4 + 3**2) - 2)**-2/3**-3'),
 ]),

 dict(id='z2', kompetenz=H, stufe='zusatz', titel='Wurzeln in Wurzeln', rechner=False, lernen='p5',
  auftrag='Löse ohne Rechner.', teile=[
  t(r'Berechne \(\displaystyle \sqrt{12 + \sqrt{12 + \sqrt{16}}}\).', r'\(4\)', r'Von innen nach aussen rechnen, \(\sqrt{16} = 4\):\[ \sqrt{12 + \sqrt{12 + 4}} = \sqrt{12 + 4} = 4 \]In jedem Schritt entsteht wieder \(4\).', 'sqrt(12 + sqrt(12 + sqrt(16)))'),
  t(r'Für welche Zahl \(k\) gilt \(\displaystyle \sqrt{k + \sqrt{k + \sqrt{25}}} = 5\)?', r'\(k = 20\)', r'Soll wie in a) in jedem Schritt wieder dieselbe Zahl entstehen, muss \(\sqrt{k + 5} = 5\) sein. Das gilt für \(k = 20\). Probe:\[ \sqrt{20 + \sqrt{20 + 5}} = \sqrt{20 + 5} = 5 \]Eine zweite Lösung gibt es nicht: Bei grösserem \(k\) wird auch der Wert links grösser.', '20 if gleich(sqrt(20 + sqrt(20 + sqrt(25))), 5) else 0', terme=False),
 ]),

 # ══ Anwendungen über beide Kompetenzen ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Hauchdünnes Gold', rechner=False, lernen='p6',
  auftrag=r'Eine Vergolderin arbeitet mit Blattgold. Aus \(0.5\,\text{cm}^3\) Gold wird eine Folie geschlagen, die überall \(1.25 \cdot 10^{-7}\,\text{m}\) dick ist.', teile=[
  t('Wie viele Quadratmeter misst die Folie?', r'\(4\,\text{m}^2\)', r'Volumen ist Fläche mal Dicke, also ist die Fläche das Volumen durch die Dicke. Zuerst alles in Meter: \(0.5\,\text{cm}^3\) sind \(0.5 \cdot 10^{-6} = 5 \cdot 10^{-7}\) Kubikmeter.\[ \frac{5 \cdot 10^{-7}}{1.25 \cdot 10^{-7}} = \frac{5}{1.25} = 4 \]', '0.5e-6/1.25e-7'),
  t(r'Die Folie wird ohne Verlust in quadratische Blätter mit der Seite \(8\,\text{cm}\) geschnitten. Wie viele Blätter gibt es?', r'\(625\) Blätter', r'Ein Blatt hat die Fläche \(8 \cdot 8 = 64\) Quadratzentimeter. Vier Quadratmeter sind \(4 \cdot 10^4\) Quadratzentimeter:\[ \frac{40\,000}{64} = 625 \]', '0.5e-6/1.25e-7/0.08**2'),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Kamera auf der Baustelle', rechner=True, lernen='p6',
  auftrag=r'Eine Kamera filmt eine Baustelle rund um die Uhr. Pro Sekunde entstehen \(6 \cdot 10^6\) Bit. Ein Byte hat \(8\) Bit, ein Gigabyte (GB) hat \(10^9\) Byte, ein Terabyte (TB) hat \(10^{12}\) Byte.', teile=[
  t('Wie viele Gigabyte entstehen an einem Tag? Gib das Resultat auf eine Dezimale an.', r'\(64.8\,\text{GB}\)', r'In Byte pro Sekunde umrechnen:\[ \frac{6 \cdot 10^6}{8} = 0.75 \cdot 10^6 = 7.5 \cdot 10^5 \]Ein Tag hat \(24 \cdot 3600 = 86\,400\) Sekunden:\[ 7.5 \cdot 10^5 \cdot 8.64 \cdot 10^4 = 64.8 \cdot 10^9 \]Das sind \(64.8\,\text{GB}\).', '6e6/8*24*3600/1e9'),
  t(r'Für wie viele ganze Tage reicht eine Festplatte mit \(2\,\text{TB}\)?', r'\(30\) Tage', r'\(2\,\text{TB}\) sind \(2000\,\text{GB}\):\[ \frac{2000}{64.8} \approx 30.9 \][[2000÷64.8|30.86419753]]<br>Der \(31\). Tag hat nicht mehr ganz Platz, darum wird abgerundet.', 'floor(2e12/(6e6/8*24*3600))'),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Zaun für zwei Weiden', rechner=True, lernen='p9', bild=weiden(),
  auftrag='Zwei quadratische Weiden liegen direkt nebeneinander. Das Bild zeigt sie von oben. Ringsum steht ein Zaun, und auch zwischen den beiden Weiden steht einer.', teile=[
  t('Berechne die Seiten der beiden Weiden exakt und zieh so viel wie möglich vor die Wurzel.', r'\(30\sqrt{2}\,\text{m}\) und \(40\sqrt{2}\,\text{m}\)', r'Die Seite ist die Wurzel aus der Fläche:<br>\(\sqrt{1800} = \sqrt{900 \cdot 2} = 30\sqrt{2}\)<br>\(\sqrt{3200} = \sqrt{1600 \cdot 2} = 40\sqrt{2}\)', '(sqrt(1800), sqrt(3200))'),
  t('Wie viele Meter Zaun braucht es? Gib die Länge exakt und auf ganze Meter gerundet an.', r'\(250\sqrt{2}\,\text{m}\), das sind rund \(354\,\text{m}\)', r'Die grosse Weide ist auf allen vier Seiten eingezäunt. Eine ganze Seite der kleinen Weide liegt an diesem Zaun, für sie braucht es nur noch drei Seiten:\[ 4 \cdot 40\sqrt{2} + 3 \cdot 30\sqrt{2} \]\[ = 160\sqrt{2} + 90\sqrt{2} = 250\sqrt{2} \][[250×√(2)|353.5533906]]', '(4*sqrt(3200) + 3*sqrt(1800), round(4*sqrt(3200) + 3*sqrt(1800)))'),
  t('Statt der beiden Weiden wird eine einzige quadratische Weide mit derselben Gesamtfläche eingezäunt. Wie viele Meter Zaun spart man? Gib die Länge exakt an.', r'\(50\sqrt{2}\,\text{m}\)', r'Die Gesamtfläche ist \(1800 + 3200 = 5000\) Quadratmeter. Die neue Seite:\[ \sqrt{5000} = \sqrt{2500 \cdot 2} = 50\sqrt{2} \]Vier Seiten sind \(200\sqrt{2}\,\text{m}\) Zaun. Man spart:\[ 250\sqrt{2} - 200\sqrt{2} = 50\sqrt{2} \]Das sind rund \(71\,\text{m}\). Die neue Seite ist nicht \(30\sqrt{2} + 40\sqrt{2}\), denn die Wurzel einer Summe ist nicht die Summe der Wurzeln.', '4*sqrt(3200) + 3*sqrt(1800) - 4*sqrt(1800 + 3200)'),
 ]),

 dict(id='a4', kompetenz='1.4-1, 1.4-2', stufe='anwendung', niveau='anspruchsvoll', titel='Wie weit sieht man?', rechner=True, lernen='p5',
  auftrag=r'Von einer Plattform in der Höhe \(h\) über dem Meer sieht man bis zum Horizont. Die Entfernung ist \(d = \sqrt{2Rh + h^2}\). Dabei ist \(R = 6.37 \cdot 10^6\,\text{m}\) der Erdradius, alle Längen sind in Metern.', teile=[
  t(r'Berechne \(d\) für \(h = 50\) in Kilometern, auf eine Dezimale.', r'\(d \approx 25.2\,\text{km}\)', r'Alles unter der Wurzel kommt zuerst, darin Potenz und Punkt vor Strich:<br>[[√(2×6.37×10^6×50+50^2)|25238.90846]]<br>Das ist in Metern, also rund \(25.2\,\text{km}\).', 'sqrt(2*6.37e6*50 + 50**2)/1000'),
  t(r'Wievielmal so gross wie \(h^2\) ist \(2Rh\) für \(h = 50\)? Gib das Resultat in wissenschaftlicher Schreibweise an und runde die Zahl vor der Zehnerpotenz auf zwei Dezimalen.', r'\(2.55 \cdot 10^5\)', r'Die beiden Summanden:<br>\(2Rh = 2 \cdot 6.37 \cdot 10^6 \cdot 50 = 6.37 \cdot 10^8\)<br>\(h^2 = 50^2 = 2.5 \cdot 10^3\)\[ \frac{6.37 \cdot 10^8}{2.5 \cdot 10^3} = 2.548 \cdot 10^5 \approx 2.55 \cdot 10^5 \]Der Summand \(h^2\) ist so klein, dass man ihn weglassen darf: \(d \approx \sqrt{2Rh}\).', 'round(2*6.37e6*50/50**2/1e5, 2)*1e5', werte=dict(R='6.37e6', h='50', d='sqrt(2*6.37e6*50)')),
  t(r'Rechne mit \(d \approx \sqrt{2Rh}\). Wie hoch müsste die Plattform sein, damit man doppelt so weit sieht wie von \(50\,\text{m}\) Höhe?', r'\(200\,\text{m}\)', r'Mit der vierfachen Höhe wird die Entfernung doppelt so gross, denn \(\sqrt{4} = 2\):\[ \sqrt{2R \cdot 4h} = \sqrt{4} \cdot \sqrt{2Rh} = 2 \cdot \sqrt{2Rh} \]Die Höhe ist \(4 \cdot 50 = 200\) Meter. Die doppelte Höhe genügt nicht, sie gibt nur den Faktor \(\sqrt{2} \approx 1.41\).', '(2*sqrt(2*6.37e6*50))**2/(2*6.37e6)', werte=dict(R='6.37e6', h='50', d='sqrt(2*6.37e6*50)')),
 ]),

 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Viel Oberfläche auf wenig Platz', rechner=False, lernen='p6',
  auftrag=r'Reaktionen an einem festen Stoff laufen an seiner Oberfläche ab. Je feiner der Stoff zerteilt ist, desto mehr Oberfläche gibt es. Ein Würfel mit der Kante \(1\,\text{cm}\) wird in Gedanken in lauter kleine Würfel mit der Kante \(100\,\text{nm}\) zerlegt.', teile=[
  t('Wie viele kleine Würfel entstehen?', r'\(10^{15}\) Würfel', r'\(100\,\text{nm}\) sind \(10^2 \cdot 10^{-9} = 10^{-7}\) Meter, \(1\,\text{cm}\) sind \(10^{-2}\) Meter. Auf eine Kante passen:\[ \frac{10^{-2}}{10^{-7}} = 10^5 \]Im Würfel gibt es drei Richtungen:\[ (10^5)^3 = 10^{15} \]', '(1e-2/100e-9)**3', platz=16),
  t('Wie viele Quadratmeter Oberfläche haben alle kleinen Würfel zusammen?', r'\(60\,\text{m}^2\)', r'Ein Würfel hat sechs Seitenflächen:\[ 6 \cdot (10^{-7})^2 = 6 \cdot 10^{-14} \]Das mal die Anzahl:\[ 6 \cdot 10^{-14} \cdot 10^{15} = 6 \cdot 10^1 = 60 \]Der grosse Würfel hatte nur \(6\,\text{cm}^2\), das sind \(6 \cdot 10^{-4}\,\text{m}^2\).', '6*(100e-9)**2*(1e-2/100e-9)**3', platz=18),
  t(r'Die Kante wird allgemein durch \(10^k\) geteilt, \(k\) ist eine natürliche Zahl. Mit welchem Faktor wächst die gesamte Oberfläche? Schreib ihn als eine Potenz.', r'Mit dem Faktor \(10^k\)', r'Die Anzahl der Würfel ist \((10^k)^3 = 10^{3k}\). Die Oberfläche eines Würfels wird mit \((10^{-k})^2 = 10^{-2k}\) multipliziert:\[ 10^{3k} \cdot 10^{-2k} = 10^{3k - 2k} = 10^k \]Kontrolle mit b): Dort ist \(k = 5\), und \(6 \cdot 10^{-4} \cdot 10^5 = 60\).', '(10**k)**3*(1/10**k)**2', platz=18),
 ]),
]
