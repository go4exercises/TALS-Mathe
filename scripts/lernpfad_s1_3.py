r"""Lernpfad 1.3 Logarithmen (Schwerpunktfach): nur die Aufgaben. Darstellung: scripts/build-lernpfade.py,
Nachrechnung: scripts/verify_lernpfade.py. Beide laufen im Pre-Flight.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus Themenseite,
Leitprogramm, «Teste dich selbst», Aufgabenserie, Gesamttest oder Kompetenzmatrix wiederholen.

Aufgabe   id (Buchstabe = Stufe: k Kern, v Vertiefung, z Zusatz, a Anwendung), kompetenz, stufe, titel (neutral, verrät
          keine Methode), rechner (True = braucht den Rechner; sonst steht «oHm» dabei, wenn der Lehrplan die Kompetenz «auch ohne Hilfsmittel» verlangt), lernen (Kürzel aus LERNEN, Pflicht: bestimmt auch die Ordnung nach Teilkapitel), auftrag, teile.
          Nur Anwendung: niveau; freiwillig: bild (SVG), auswahl (Liste zum Zuordnen; jedes Resultat ist ein Eintrag daraus), lang (True = eine Teilaufgabe je Zeile, wenn eine Formel in der Spalte zu klein würde), logarithmisch (die pruefung nennt den Zehnerlogarithmus des Resultats), bedingung (Python, Zusatz zu «alle Variablen positiv, nicht 1»).
Teil      text, resultat, loesung (HTML mit MathJax), pruefung; freiwillig bedingung und werte (Hilfsgrössen des Lösungswegs, damit
          der Selbsttest auch die Zwischenzeilen nachrechnet: dict(x='log(16, 32)')).
pruefung  Python-Ausdruck, aus dem AUFTRAG gebildet und nicht aus dem Resultat abgeschrieben:
            Zahl oder Term  wird mit der ersten Formel im Resultat verglichen, bei Variablen an mehreren Stellen
            Tupel           der Reihe nach mit den Formeln im Resultat; None überspringt eine, True/False ist eine Bedingung
            True/False      Bedingung; beginnt das Resultat mit «Richtig» oder «Falsch», ist es der Wahrheitswert der Aussage
          Bekannt sind log(basis, zahl), lg, ln, wurzel(n, x), e, gleich(a, b), undefiniert('Ausdruck').
Rechner   [[Eingabe|Anzeige]] im Lösungsweg: Eingabe am TI-30X Pro MathPrint in einer Zeile, Anzeige mit bis zu zehn
          Ziffern; der Selbsttest rechnet beides nach. Der Zehnerlogarithmus heisst auf dem Rechner log.
Niveau    Kern und Vertiefung sollen alle sicher können (Auftraggeber, 30.12.2026). Kern = auch Aufgaben, die mehrere Regeln verknüpfen (Massstab: Aufgaben zu 1.3 in den
          Schwerpunkt-Kurzserien). Vertiefung und Zusatz gehen bewusst darüber hinaus.
Anklicken Aufgaben mit auswahl und Aufgaben, deren Resultate alle «Richtig» oder «Falsch» heissen, sind auf der Seite anklickbar.
"""
from math import log10

SEITE = dict(datei='lernpfade/logarithmen.html', nr='1.3', titel='Logarithmen', matrix='s1', nav='s1-3',
             lead='48 Aufgaben mit 193 Teilaufgaben, von der ersten Umformung bis zu Anwendungen. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen='Potenzen mit negativen Exponenten und mit Brüchen im Exponenten, zum Beispiel '
                       r'\(2^{-3} = \frac{1}{8}\) und \(9^{\frac{1}{2}} = 3\).',
             vorlink=[('Präsentation Potenzen und Wurzeln', 'praesentationen/potenzen.html'), ('Themenseite Potenzen', 'schwerpunkt/s1-2-potenzen.html')],
             kurz=['Begriff und Werte', 'Logarithmengesetze', 'Verschiedene Basen'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[75, 70, 23], vertiefung=[20, 26, 12], zusatz=[10, 20, 10], anwendung=62)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '1.3-1'): 73, ('kern', '1.3-2'): 53, ('kern', '1.3-3'): 20,
          ('vertiefung', '1.3-1'): 8, ('vertiefung', '1.3-2'): 10, ('vertiefung', '1.3-3'): 5,
          ('zusatz', '1.3-1'): 2, ('zusatz', '1.3-2'): 4, ('zusatz', '1.3-3'): 2, ('anwendung', ''): 16}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

# Nachlesen: Zum Lernpfad gehört die Präsentation, nicht das Leitprogramm (das führt selbst durch Theorie und Aufgaben).
# Der Text steht bei der Aufgabe und nennt nur die Nummer des Themas: Der Titel könnte die Methode verraten.
LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/logarithmen.html#thema={n}') for n in range(1, 11)}


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


def frequenzachse():
    """Logarithmisch geteilte Achse 10 Hz bis 100 kHz: P in der Mitte zwischen 100 Hz und 1 kHz, Q auf dem Teilstrich 4 kHz."""
    x = lambda f: 22 + 78 * (log10(f) - 1)
    s = ['<svg class="lpf-bild" viewBox="0 0 360 74" role="img" aria-label="Logarithmisch geteilte Achse von 10 Hz bis 100 kHz. '
         'Der Punkt P liegt genau in der Mitte zwischen 100 Hz und 1 kHz. Der Punkt Q liegt auf dem dritten Teilstrich nach 1 kHz.">',
         f'<line x1="{x(10):.1f}" y1="40" x2="{x(1e5):.1f}" y2="40" stroke="#1c1a17" stroke-width="1.4"/>']
    for d in range(1, 6):
        for n in range(1, 10 if d < 5 else 2):
            f = n * 10 ** d
            s.append(f'<line x1="{x(f):.1f}" y1="{33 if n == 1 else 36}" x2="{x(f):.1f}" y2="{47 if n == 1 else 44}" '
                     f'stroke="#1c1a17" stroke-width="{1.4 if n == 1 else 0.8}"/>')
        s.append(f'<text x="{x(10 ** d):.1f}" y="62" text-anchor="middle" font-size="14" fill="#1c1a17">'
                 f'{["10 Hz", "100 Hz", "1 kHz", "10 kHz", "100 kHz"][d - 1]}</text>')
    for name, f in (('P', 10 ** 2.5), ('Q', 4000)):
        s.append(f'<circle cx="{x(f):.1f}" cy="40" r="4" fill="#b85c00"/>'
                 f'<text x="{x(f):.1f}" y="24" text-anchor="middle" font-size="14" font-weight="700" fill="#b85c00">{name}</text>')
    return ''.join(s) + '</svg>'


AUFGABEN = [

 # ══ 1.3-1 Begriff und Werte: Kern (14 Aufgaben, 73 Teile) ═════════════════════════════════════════
 dict(id='k1', kompetenz='1.3-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p3',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\log_7(12)\) ist der Exponent, mit dem man \(7\) potenzieren muss, um \(12\) zu erhalten.', 'Richtig',
    r'Das ist die Definition: \(7^x = 12 \iff x = \log_7(12)\).', 'gleich(7**log(7, 12), 12)', werte=dict(x='log(7, 12)')),
  t(r'Aus \(\log_2(x) = 5\) folgt \(x = 5^2\).', 'Falsch',
    r'Die Basis ist \(2\), der Exponent ist \(5\). Es folgt \(x = 2^5 = 32\), nicht \(25\).', 'gleich(log(2, 5**2), 5)', werte=dict(x='2**5')),
  t(r'Für jede erlaubte Basis \(a\) ist \(\log_a(a) = 0\).', 'Falsch',
    r'\(a^1 = a\), also ist \(\log_a(a) = 1\). Den Wert \(0\) hat \(\log_a(1)\), denn \(a^0 = 1\).', 'gleich(log(7, 7), 0)'),
  t(r'Die Zahl \(0\) hat zu keiner erlaubten Basis einen Logarithmus.', 'Richtig',
    r'Eine Potenz mit positiver Basis ist immer positiv, auch bei negativem Exponenten: \(a^x \gt 0\) für jedes \(x\).',
    "undefiniert('log(2, 0)') and undefiniert('log(0.5, 0)')"),
  t(r'Ist der Wert von \(\log_6(b)\) negativ, so ist auch \(b\) negativ.', 'Falsch',
    r'Negativ ist der Exponent, nicht die Potenz. Gegenbeispiel: \(\log_6(b) = -1\) heisst \(b = 6^{-1} = \frac{1}{6}\). '
    r'Der Wert ist negativ, wenn \(b\) zwischen \(0\) und \(1\) liegt.', '6**-1 < 0', werte=dict(b='1/6')),
 ]),

 dict(id='k2', kompetenz='1.3-1', stufe='kern', titel='Andere Schreibweise', rechner=False, lernen='p2',
  auftrag='Schreib als Logarithmusgleichung.', teile=[
  t(r'\(2^{10} = 1024\)', r'\(\log_2(1024) = 10\)', r'Die Basis \(2\) bleibt Basis, der Exponent \(10\) steht allein.', 'gleich(log(2, 2**10), 10)'),
  t(r'\(4^{-3} = \frac{1}{64}\)', r'\(\log_4\!\left(\frac{1}{64}\right) = -3\)',
    r'Basis \(4\), Exponent \(-3\). Der Bruch ist der Potenzwert und kommt in die Klammer.', 'gleich(log(4, 4**-3), -3)'),
  t(r'\(10^{-5} = 0.00001\)', r'\(\lg(0.00001) = -5\)', r'Zur Basis \(10\) schreibt man \(\lg\) statt \(\log_{10}\).', 'gleich(lg(0.00001), -5)'),
  t(r'\(64^{\frac{1}{3}} = 4\)', r'\(\log_{64}(4) = \frac{1}{3}\)', r'Basis \(64\), Exponent \(\frac{1}{3}\).', 'gleich(log(64, 4), 1/3)'),
  t(r'\(e^x = 20\)', r'\(x = \ln(20)\)', r'Zur Basis \(e\) schreibt man \(\ln\) statt \(\log_e\). Der gesuchte Exponent ist \(x\).', 'ln(20)'),
 ]),

 dict(id='k3', kompetenz='1.3-1', stufe='kern', titel='Zurück übersetzen', rechner=False, lernen='p2',
  auftrag='Schreib als Potenzgleichung.', teile=[
  t(r'\(\log_7(49) = 2\)', r'\(7^2 = 49\)', r'Die Basis \(7\) bleibt Basis, der Wert \(2\) ist der Exponent.', 'gleich(log(7, 49), 2)'),
  t(r'\(\log_3\!\left(\frac{1}{243}\right) = -5\)', r'\(3^{-5} = \frac{1}{243}\)', r'Basis \(3\), Exponent \(-5\).', 'gleich(log(3, 1/243), -5)'),
  t(r'\(\log_{49}(7) = \frac{1}{2}\)', r'\(49^{\frac{1}{2}} = 7\)', r'Basis \(49\), Exponent \(\frac{1}{2}\). Das ist die Wurzel: \(\sqrt{49} = 7\).', 'gleich(log(49, 7), 1/2)'),
  t(r'\(\log_{0.5}(0.125) = 3\)', r'\(0.5^3 = 0.125\)', r'Auch eine Basis zwischen \(0\) und \(1\) bleibt Basis.', 'gleich(log(0.5, 0.125), 3)'),
  t(r'\(\ln(x) = 2.5\)', r'\(x = e^{2.5}\)', r'\(\ln\) hat die Basis \(e\), der Exponent ist \(2.5\).', 'e**2.5'),
 ]),

 dict(id='k4', kompetenz='1.3-1', stufe='kern', titel='Werte bestimmen', rechner=False, lernen='p1',
  auftrag='Bestimme den Wert.', teile=[
  t(r'\(\log_{13}(169)\)', r'\(2\)', r'\(13^2 = 169\)', 'log(13, 169)'),
  t(r'\(\log_2(256)\)', r'\(8\)', r'\(2^8 = 256\)', 'log(2, 256)'),
  t(r'\(\log_{17}(17)\)', r'\(1\)', r'\(17^1 = 17\)', 'log(17, 17)'),
  t(r'\(\log_{12}(1)\)', r'\(0\)', r'\(12^0 = 1\)', 'log(12, 1)'),
  t(r'\(\log_{20}(8000)\)', r'\(3\)', r'\(20^3 = 2^3 \cdot 10^3 = 8000\)', 'log(20, 8000)'),
 ]),

 dict(id='k5', kompetenz='1.3-1', stufe='kern', titel='Brüche im Logarithmus', rechner=False, lernen='p1',
  auftrag='Bestimme den Wert.', teile=[
  t(r'\(\log_6\!\left(\frac{1}{36}\right)\)', r'\(-2\)', r'\(6^{-2} = \frac{1}{6^2} = \frac{1}{36}\)', 'log(6, 1/36)'),
  t(r'\(\log_4\!\left(\frac{1}{256}\right)\)', r'\(-4\)', r'\(4^{-4} = \frac{1}{4^4} = \frac{1}{256}\)', 'log(4, 1/256)'),
  t(r'\(\log_{20}(0.05)\)', r'\(-1\)', r'\(0.05 = \frac{5}{100} = \frac{1}{20} = 20^{-1}\)', 'log(20, 0.05)'),
  t(r'\(\log_{\frac{1}{2}}\!\left(\frac{1}{32}\right)\)', r'\(5\)', r'\(\left(\frac{1}{2}\right)^5 = \frac{1}{32}\)', 'log(1/2, 1/32)'),
  t(r'\(\log_{\frac{1}{3}}(81)\)', r'\(-4\)', r'Der negative Exponent kehrt den Bruch um: \(\left(\frac{1}{3}\right)^{-4} = 3^4 = 81\)', 'log(1/3, 81)'),
 ]),

 dict(id='k6', kompetenz='1.3-1', stufe='kern', titel='Zehnerlogarithmen', rechner=False, lernen='p4',
  auftrag='Bestimme den Wert.', teile=[
  t(r'\(\lg(10^{12})\)', r'\(12\)', r'Gefragt ist der Exponent zur Basis \(10\), und der steht schon da.', 'lg(10**12)'),
  t(r'\(\lg(0.0000001)\)', r'\(-7\)', r'Die \(1\) steht an der siebten Stelle nach dem Punkt: \(0.0000001 = 10^{-7}\).', 'lg(0.0000001)'),
  t(r'\(\lg\!\left(\frac{1}{10\,000}\right)\)', r'\(-4\)', r'\(\frac{1}{10\,000} = \frac{1}{10^4} = 10^{-4}\)', 'lg(1/10000)'),
  t(r'\(\lg\!\left(\sqrt[3]{10}\right)\)', r'\(\frac{1}{3}\)', r'\(\sqrt[3]{10} = 10^{\frac{1}{3}}\)', 'lg(wurzel(3, 10))'),
  t(r'\(\lg(0.1^6)\)', r'\(-6\)', r'\(0.1^6 = (10^{-1})^6 = 10^{-6}\)', 'lg(0.1**6)'),
 ]),

 dict(id='k7', kompetenz='1.3-1', stufe='kern', titel='Natürliche Logarithmen', rechner=False, lernen='p4',
  auftrag='Bestimme den Wert.', teile=[
  t(r'\(\ln(e^8)\)', r'\(8\)', r'\(\ln\) fragt nach dem Exponenten zur Basis \(e\).', 'ln(e**8)'),
  t(r'\(\ln\!\left(\frac{1}{e}\right)\)', r'\(-1\)', r'\(\frac{1}{e} = e^{-1}\)', 'ln(1/e)'),
  t(r'\(\ln(e^{-0.4})\)', r'\(-0.4\)', r'Der Exponent zur Basis \(e\) steht schon da.', 'ln(e**-0.4)'),
  t(r'\(\ln\!\left(\sqrt[3]{e}\right)\)', r'\(\frac{1}{3}\)', r'\(\sqrt[3]{e} = e^{\frac{1}{3}}\)', 'ln(wurzel(3, e))'),
  t(r'\(\ln\!\left(\frac{1}{\sqrt[4]{e}}\right)\)', r'\(-\frac{1}{4}\)', r'\(\frac{1}{\sqrt[4]{e}} = \frac{1}{e^{\frac{1}{4}}} = e^{-\frac{1}{4}}\)', 'ln(1/wurzel(4, e))'),
 ]),

 dict(id='k8', kompetenz='1.3-1', stufe='kern', titel='Grosse Basis, kleine Zahl', rechner=False, lernen='p3',
  auftrag='Bestimme den Wert als Bruch.', teile=[
  t(r'\(\log_{25}(5)\)', r'\(\frac{1}{2}\)', r'\(25^{\frac{1}{2}} = \sqrt{25} = 5\)', 'log(25, 5)'),
  t(r'\(\log_{125}(5)\)', r'\(\frac{1}{3}\)', r'\(125^{\frac{1}{3}} = \sqrt[3]{125} = 5\)', 'log(125, 5)'),
  t(r'\(\log_{64}(2)\)', r'\(\frac{1}{6}\)', r'\(2^6 = 64\), also \(64^{\frac{1}{6}} = \sqrt[6]{64} = 2\)', 'log(64, 2)'),
  t(r'\(\log_{1\,000\,000}(10)\)', r'\(\frac{1}{6}\)', r'\(1\,000\,000 = 10^6\), also \(1\,000\,000^{\frac{1}{6}} = 10\)', 'log(1000000, 10)'),
 ]),

 dict(id='k8b', kompetenz='1.3-1', stufe='kern', titel='Gebrochene Werte', rechner=False, lernen='p3',
  auftrag='Bestimme den Wert als Bruch.', teile=[
  t(r'\(\log_{16}(32)\)', r'\(\frac{5}{4}\)',
    r'Ansatz: \(16^x = 32\). Beide Zahlen sind Potenzen von \(2\):\[ 2^{4x} = 2^5 \]\[ 4x = 5 \]\[ x = \frac{5}{4} \]', 'log(16, 32)', werte=dict(x='log(16, 32)')),
  t(r'\(\log_{81}\!\left(\frac{1}{9}\right)\)', r'\(-\frac{1}{2}\)', r'\(81^{\frac{1}{2}} = 9\), der Kehrwert braucht den negativen Exponenten: \(81^{-\frac{1}{2}} = \frac{1}{9}\)', 'log(81, 1/9)'),
  t(r'\(\log_{32}\!\left(\frac{1}{2}\right)\)', r'\(-\frac{1}{5}\)', r'\(32^{\frac{1}{5}} = 2\), der Kehrwert braucht den negativen Exponenten: \(32^{-\frac{1}{5}} = \frac{1}{2}\)', 'log(32, 1/2)'),
  t(r'\(\log_{\frac{1}{9}}(27)\)', r'\(-\frac{3}{2}\)',
    r'Ansatz: \(\left(\frac{1}{9}\right)^x = 27\). Beide Zahlen sind Potenzen von \(3\):\[ 3^{-2x} = 3^3 \]\[ -2x = 3 \]\[ x = -\frac{3}{2} \]', 'log(1/9, 27)', werte=dict(x='log(1/9, 27)')),
 ]),

 dict(id='k9', kompetenz='1.3-1', stufe='kern', titel='Buchstaben als Basis', rechner=False, lernen='p3',
  auftrag=r'Bestimme den Wert. Es gilt \(a \gt 0\) und \(a \neq 1\).', teile=[
  t(r'\(\log_a(a^6)\)', r'\(6\)', r'Gefragt ist der Exponent, der aus \(a\) die Zahl \(a^6\) macht.', 'log(a, a**6)'),
  t(r'\(\log_a\!\left(\frac{1}{a^4}\right)\)', r'\(-4\)', r'\(\frac{1}{a^4} = a^{-4}\)', 'log(a, 1/a**4)'),
  t(r'\(\log_a\!\left(\sqrt[3]{a^2}\right)\)', r'\(\frac{2}{3}\)', r'\(\sqrt[3]{a^2} = a^{\frac{2}{3}}\)', 'log(a, wurzel(3, a**2))'),
  t(r'\(\log_a\!\left(a^2 \cdot \sqrt{a}\right)\)', r'\(\frac{5}{2}\)', r'Als eine einzige Potenz schreiben: \(a^2 \cdot a^{\frac{1}{2}} = a^{\frac{5}{2}}\)', 'log(a, a**2*sqrt(a))'),
  t(r'\(\log_a\!\left(\frac{1}{a^{-7}}\right)\)', r'\(7\)', r'\(\frac{1}{a^{-7}} = a^7\)', 'log(a, 1/a**-7)'),
 ]),

 dict(id='k10', kompetenz='1.3-1', stufe='kern', titel='Zuordnen: Wie gross ist der Wert?', rechner=False, lernen='p3',
  auftrag='Welche Beschreibung passt? Entscheide, ohne den Wert zu berechnen. Eine Beschreibung darf mehrmals vorkommen.',
  auswahl=['nicht definiert', r'kleiner als \(0\)', r'gleich \(0\)', r'zwischen \(0\) und \(1\)', r'gleich \(1\)', r'grösser als \(1\)'], teile=[
  t(r'\(\log_{18}(1)\)', r'gleich \(0\)', r'\(18^0 = 1\)', '(log(18, 1), gleich(log(18, 1), 0))'),
  t(r'\(\log_3(17)\)', r'grösser als \(1\)', r'Die Zahl ist grösser als die Basis: \(3^1 = 3 \lt 17\).', 'log(3, 17) > 1'),
  t(r'\(\log_9(5)\)', r'zwischen \(0\) und \(1\)', r'\(9^0 = 1 \lt 5 \lt 9 = 9^1\)', '0 < log(9, 5) < 1'),
  t(r'\(\log_4\!\left(\frac{1}{7}\right)\)', r'kleiner als \(0\)', r'\(\frac{1}{7} \lt 1 = 4^0\), also braucht es einen negativen Exponenten.', 'log(4, 1/7) < 0'),
  t(r'\(\log_5(-25)\)', 'nicht definiert', r'\(5^x\) ist immer positiv. Mit \(\log_5(25) = 2\) hat das nichts zu tun.', "undefiniert('log(5, -25)')"),
  t(r'\(\log_{0.3}(0.3)\)', r'gleich \(1\)', r'\(0.3^1 = 0.3\)', '(log(0.3, 0.3), gleich(log(0.3, 0.3), 1))'),
  t(r'\(\log_{0.5}(0.9)\)', r'zwischen \(0\) und \(1\)', r'\(0.5^1 = 0.5 \lt 0.9 \lt 1 = 0.5^0\)', '0 < log(0.5, 0.9) < 1'),
  t(r'\(\log_{0.2}(6)\)', r'kleiner als \(0\)', r'Bei einer Basis zwischen \(0\) und \(1\) gibt erst ein negativer Exponent mehr als \(1\), zum Beispiel \(0.2^{-1} = 5\).', 'log(0.2, 6) < 0'),
 ]),

 dict(id='k11', kompetenz='1.3-1', stufe='kern', titel='Unbekannte in der Klammer', rechner=False, lernen='p2',
  auftrag=r'Bestimme \(x\).', teile=[
  t(r'\(\log_{15}(x) = 2\)', r'\(x = 225\)', r'\(x = 15^2 = 225\)', '15**2'),
  t(r'\(\lg(x) = -9\)', r'\(x = 0.000000001\)', r'\(x = 10^{-9} = 0.000000001\)', '10**-9'),
  t(r'\(\log_8(x) = -2\)', r'\(x = \frac{1}{64}\)', r'\(x = 8^{-2} = \frac{1}{8^2} = \frac{1}{64}\)', '8**-2'),
  t(r'\(\log_{144}(x) = \frac{1}{2}\)', r'\(x = 12\)', r'\(x = 144^{\frac{1}{2}} = \sqrt{144} = 12\)', '144**0.5'),
  t(r'\(\log_{\frac{1}{2}}(x) = -6\)', r'\(x = 64\)', r'\(x = \left(\frac{1}{2}\right)^{-6} = 2^6 = 64\)', '(1/2)**-6'),
 ]),

 dict(id='k12', kompetenz='1.3-1', stufe='kern', titel='Unbekannte als Basis', rechner=False, lernen='p2',
  auftrag=r'Bestimme \(x\).', teile=[
  t(r'\(\log_x(400) = 2\)', r'\(x = 20\)', r'\(x^2 = 400\), also \(x = 20\). Die Lösung \(-20\) fällt weg, eine Basis ist positiv.', 'wurzel(2, 400)'),
  t(r'\(\log_x(11) = 1\)', r'\(x = 11\)', r'\(x^1 = 11\)', '11'),
  t(r'\(\log_x(216) = 3\)', r'\(x = 6\)', r'\(x^3 = 216\), also \(x = \sqrt[3]{216} = 6\)', 'wurzel(3, 216)'),
  t(r'\(\log_x(6) = \frac{1}{2}\)', r'\(x = 36\)', r'\(x^{\frac{1}{2}} = \sqrt{x} = 6\), also \(x = 6^2 = 36\)', '6**2'),
  t(r'\(\log_x\!\left(\frac{1}{16}\right) = -2\)', r'\(x = 4\)', r'\(x^{-2} = \frac{1}{x^2} = \frac{1}{16}\), also \(x^2 = 16\) und \(x = 4\). Die Basis ist positiv.', '(1/16)**(-1/2)'),
  t(r'\(\log_x\!\left(\frac{1}{1000}\right) = 3\)', r'\(x = \frac{1}{10}\)', r'\(x^3 = \frac{1}{1000} = \left(\frac{1}{10}\right)^3\)', 'wurzel(3, 1/1000)'),
 ]),

 dict(id='k13', kompetenz='1.3-1', stufe='kern', titel='Mit dem Rechner', rechner=True, lernen='p4',
  auftrag='Berechne auf drei Dezimalen.', teile=[
  t(r'\(\lg(75)\)', r'\(1.875\)', r'Der Zehnerlogarithmus \(\lg\) heisst auf dem Rechner log.<br>[[log(75)|1.875061263]]', 'lg(75)'),
  t(r'\(\ln(75)\)', r'\(4.317\)', r'[[ln(75)|4.317488114]]', 'ln(75)'),
  t(r'\(\lg(0.036)\)', r'\(-1.444\)', r'[[log(0.036)|-1.443697499]]<br>Negativ, weil \(0.036 \lt 1\) ist.', 'lg(0.036)'),
  t(r'\(\ln(0.6)\)', r'\(-0.511\)', r'[[ln(0.6)|-0.5108256238]]', 'ln(0.6)'),
  t(r'\(\lg(4.2 \cdot 10^{15})\)', r'\(15.623\)', r'[[log(4.2×10^15)|15.62324929]]<br>Die Zahl liegt zwischen \(10^{15}\) und \(10^{16}\), der Wert zwischen \(15\) und \(16\).', 'lg(4.2e15)'),
  t(r'\(\ln(-8)\)', 'nicht definiert', r'Der Rechner meldet einen Fehler: \(e^x\) ist immer positiv und wird nie \(-8\).', "undefiniert('ln(-8)')"),
 ]),

 # ══ 1.3-1 Vertiefung (3 Aufgaben, 8 Teile) ════════════════════════════════════════════════════════
 dict(id='v2', kompetenz='1.3-1', stufe='vertiefung', titel='Der Grösse nach', rechner=False, lernen='p4',
  auftrag='Ordne die Zahlen aufsteigend.', teile=[
  t(r'\(4\); \(\log_2(30)\); \(2\); \(\log_5(90)\); \(\lg(4000)\); \(3\)',
    r'\(2\); \(\log_5(90)\); \(3\); \(\lg(4000)\); \(4\); \(\log_2(30)\)',
    r'Jeden Logarithmus zwischen zwei ganze Zahlen legen:<br>\(5^2 = 25 \lt 90 \lt 125 = 5^3\) heisst: \(\log_5(90)\) liegt zwischen \(2\) und \(3\).<br>'
    r'\(10^3 = 1000 \lt 4000 \lt 10\,000 = 10^4\) heisst: \(\lg(4000)\) liegt zwischen \(3\) und \(4\).<br>'
    r'\(2^4 = 16 \lt 30 \lt 32 = 2^5\) heisst: \(\log_2(30)\) liegt zwischen \(4\) und \(5\).',
    '(2, log(5, 90), 3, lg(4000), 4, log(2, 30), 2 < log(5, 90) < 3 < lg(4000) < 4 < log(2, 30))'),
  t(r'\(-1\); \(\log_2(0.1)\); \(-4\); \(\lg(0.02)\); \(\log_3(0.01)\); \(\log_5(0.3)\); \(-2\)',
    r'\(\log_3(0.01)\); \(-4\); \(\log_2(0.1)\); \(-2\); \(\lg(0.02)\); \(-1\); \(\log_5(0.3)\)',
    r'Mit Brüchen vergleichen:<br>\(3^{-5} = \frac{1}{243} \lt 0.01 \lt \frac{1}{81} = 3^{-4}\) heisst: \(\log_3(0.01)\) liegt zwischen \(-5\) und \(-4\).<br>'
    r'\(2^{-4} = 0.0625 \lt 0.1 \lt 0.125 = 2^{-3}\) heisst: \(\log_2(0.1)\) liegt zwischen \(-4\) und \(-3\).<br>'
    r'\(10^{-2} = 0.01 \lt 0.02 \lt 0.1 = 10^{-1}\) heisst: \(\lg(0.02)\) liegt zwischen \(-2\) und \(-1\).<br>'
    r'\(5^{-1} = 0.2 \lt 0.3 \lt 1 = 5^0\) heisst: \(\log_5(0.3)\) liegt zwischen \(-1\) und \(0\).',
    '(log(3, 0.01), -4, log(2, 0.1), -2, lg(0.02), -1, log(5, 0.3), log(3, 0.01) < -4 < log(2, 0.1) < -2 < lg(0.02) < -1 < log(5, 0.3))'),
 ]),

 dict(id='v3', kompetenz='1.3-1', stufe='vertiefung', titel='Logarithmus im Exponenten', rechner=False, lernen='p3',
  auftrag='Berechne.', teile=[
  t(r'\(10^{2 - \lg(8)}\)', r'\(12.5\)',
    r'Eine Differenz im Exponenten gehört zu einem Quotienten:\[ 10^{2 - \lg(8)} = \frac{10^2}{10^{\lg(8)}} \]\(\lg(8)\) ist der Exponent, der aus \(10\) die Zahl \(8\) macht:\[ \frac{100}{8} = 12.5 \]', '10**(2 - lg(8))'),
  t(r'\(e^{-\ln(4)}\)', r'\(\frac{1}{4}\)', r'Der negative Exponent gibt den Kehrwert:\[ e^{-\ln(4)} = \frac{1}{e^{\ln(4)}} = \frac{1}{4} \]', 'e**(-ln(4))'),
  t(r'\(5^{2 + \log_5(4)}\)', r'\(100\)',
    r'Eine Summe im Exponenten gehört zu einem Produkt:\[ 5^{2 + \log_5(4)} = 5^2 \cdot 5^{\log_5(4)} \]\(\log_5(4)\) ist der Exponent, der aus \(5\) die Zahl \(4\) macht:\[ 25 \cdot 4 = 100 \]',
    '5**(2 + log(5, 4))'),
  t(r'\(9^{\log_3(4)}\)', r'\(16\)',
    r'Die Basis zuerst als Potenz von \(3\) schreiben:\[ 9^{\log_3(4)} = \left(3^2\right)^{\log_3(4)} \]Die Reihenfolge der Exponenten darf man tauschen:\[ \left(3^{\log_3(4)}\right)^2 = 4^2 = 16 \]',
    '9**log(3, 4)'),
 ]),

 dict(id='v4', kompetenz='1.3-1', stufe='vertiefung', titel='Erlaubte Zahlen', rechner=False, lernen='p3',
  auftrag=r'Welche Zahlen darf man für \(x\) einsetzen (Definitionsmenge)? Löse danach die Gleichung.', teile=[
  t(r'\(\lg(40 - 3x) = 2\)', r'Erlaubt sind alle \(x \lt \frac{40}{3}\); \(x = -20\)',
    r'Die Klammer muss positiv sein: \(40 - 3x \gt 0\), also \(x \lt \frac{40}{3}\).<br>Mit der Definition des Logarithmus:'
    r'\[ 40 - 3x = 10^2 \]\[ -3x = 60 \]\[ x = -20 \]\(-20\) ist erlaubt. Eine negative Zahl für \(x\) stört nicht, nur die Klammer muss positiv sein.',
    "(40/3, -20, undefiniert('lg(40 - 3*13.34)'), gleich(40 - 3*(40/3), 0), lg(40 - 3*13.33) < 0)"),
  t(r'\(\log_5(x^2 - 11) = 2\)', r'Erlaubt sind alle \(x \lt -\sqrt{11}\) und alle \(x \gt \sqrt{11}\); \(x = -6\) oder \(x = 6\)',
    r'Die Klammer muss positiv sein: \(x^2 \gt 11\). Das stimmt für \(x \gt \sqrt{11}\) und für \(x \lt -\sqrt{11}\).<br>Mit der Definition des Logarithmus:'
    r'\[ x^2 - 11 = 5^2 \]\[ x^2 = 36 \]\[ x = -6 \text{ oder } x = 6 \]Beide sind erlaubt, denn \(\sqrt{11} \approx 3.3\).',
    "(-sqrt(11), sqrt(11), -6, 6, undefiniert('log(5, 3.31**2 - 11)'), log(5, 3.32**2 - 11) < 0, gleich(log(5, 36 - 11), 2))"),
 ]),

 # ══ 1.3-1 Zusatz (1 Aufgabe, 2 Teile) ═════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='1.3-1', stufe='zusatz', titel='Verschachtelte Terme', rechner=False, lernen='p3',
  auftrag=r'Vereinfache so weit wie möglich. Es gilt \(a, b \gt 0\), \(a \neq 1\), \(b \neq 1\), und \(n\) ist eine natürliche Zahl ab \(2\).', teile=[
  t(r'\(\log_a\!\left(\log_b\!\left(b^{(a^n)}\right)\right)\)', r'\(n\)',
    r'Von innen nach aussen. Der innere Logarithmus fragt nach dem Exponenten zur Basis \(b\):\[ \log_b\!\left(b^{(a^n)}\right) = a^n \]'
    r'Der äussere fragt nach dem Exponenten zur Basis \(a\):\[ \log_a(a^n) = n \]', 'log(a, a**n)', bedingung='n < 3 and a < 3 and b < 3'),
  t(r'\(\log_{a^2}\!\left(a \cdot \sqrt[n]{a}\right)\)', r'\(\frac{n + 1}{2n}\)',
    r'Ansatz: Mit welchem Exponenten \(x\) wird aus \(a^2\) die Zahl in der Klammer?\[ \left(a^2\right)^x = a \cdot a^{\frac{1}{n}} \]'
    r'\[ a^{2x} = a^{1 + \frac{1}{n}} \]\[ 2x = 1 + \frac{1}{n} = \frac{n + 1}{n} \]\[ x = \frac{n + 1}{2n} \]', 'log(a**2, a*wurzel(n, a))', werte=dict(x='log(a**2, a*wurzel(n, a))')),
 ]),

 # ══ 1.3-2 Logarithmengesetze: Kern (11 Aufgaben, 53 Teile) ═════════════════════════════════════════
 dict(id='k14', kompetenz='1.3-2', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p7',
  auftrag=r'Gilt die Aussage für alle \(u, v \gt 0\) mit \(u \gt v\)? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\lg(u) \cdot \lg(v) = \lg(u \cdot v)\)', 'Falsch',
    r'Mit \(u = 1000\) und \(v = 10\) steht links \(3 \cdot 1 = 3\), rechts \(\lg(10\,000) = 4\). Richtig ist \(\lg(u) + \lg(v) = \lg(u \cdot v)\).',
    'gleich(lg(1000)*lg(10), lg(1000*10))'),
  t(r'\(\lg(u^3) = 3 \cdot \lg(u)\)', 'Richtig',
    r'\(\lg(u^3) = \lg(u \cdot u \cdot u) = \lg(u) + \lg(u) + \lg(u)\)', 'gleich(lg(u**3), 3*lg(u))'),
  t(r'\(\lg(u) - \lg(v) = \lg(u - v)\)', 'Falsch',
    r'Mit \(u = 100\) und \(v = 10\) steht links \(2 - 1 = 1\), rechts \(\lg(90) \approx 1.95\). Richtig ist \(\lg(u) - \lg(v) = \lg\!\left(\frac{u}{v}\right)\).',
    'gleich(lg(100) - lg(10), lg(100 - 10))'),
 ]),

 dict(id='k15', kompetenz='1.3-2', stufe='kern', titel='Summen und Differenzen berechnen', rechner=False, lernen='p5',
  auftrag='Berechne.', teile=[
  t(r'\(\log_6(12) + \log_6(3)\)', r'\(2\)', r'\(\log_6(12 \cdot 3) = \log_6(36) = 2\)', 'log(6, 12) + log(6, 3)'),
  t(r'\(\log_2(80) - \log_2(5)\)', r'\(4\)', r'\(\log_2\!\left(\frac{80}{5}\right) = \log_2(16) = 4\)', 'log(2, 80) - log(2, 5)'),
  t(r'\(3\lg(2) + \lg(125)\)', r'\(3\)', r'\(\lg(2^3) + \lg(125) = \lg(8 \cdot 125) = \lg(1000) = 3\)', '3*lg(2) + lg(125)'),
 ]),

 dict(id='k16', kompetenz='1.3-2', stufe='kern', titel='Werte verrechnen', rechner=False, lernen='p5',
  auftrag='Berechne.', teile=[
  t(r'\(\lg(700) - \lg(0.7)\)', r'\(3\)', r'Aus der Differenz wird ein Quotient: \(\lg\!\left(\frac{700}{0.7}\right) = \lg(1000) = 3\)', 'lg(700) - lg(0.7)'),
  t(r'\(\frac{1}{2}\log_5(625) - 4\log_{\frac{1}{2}}(8)\)', r'\(14\)',
    r'Zuerst jeden Logarithmus für sich: \(\log_5(625) = 4\) und \(\log_{\frac{1}{2}}(8) = -3\).\[ \frac{1}{2} \cdot 4 - 4 \cdot (-3) = 2 + 12 = 14 \]', '1/2*log(5, 625) - 4*log(1/2, 8)'),
  t(r'\(\ln\!\left(\sqrt{e^7}\right) + \ln\!\left(\frac{1}{e}\right)\)', r'\(\frac{5}{2}\)',
    r'\(\sqrt{e^7} = e^{\frac{7}{2}}\) und \(\frac{1}{e} = e^{-1}\):\[ \frac{7}{2} - 1 = \frac{5}{2} \]', 'ln(sqrt(e**7)) + ln(1/e)'),
  t(r'\(\log_2\!\left(\sqrt[3]{32}\right) \cdot \log_{12}(1728)\)', r'\(5\)',
    r'\(\sqrt[3]{32} = 2^{\frac{5}{3}}\) und \(1728 = 12^3\):\[ \frac{5}{3} \cdot 3 = 5 \]Für ein Produkt von zwei Logarithmen gibt es kein Gesetz. Darum zuerst die Werte bestimmen.', 'log(2, wurzel(3, 32))*log(12, 1728)'),
 ]),

 dict(id='k17', kompetenz='1.3-2', stufe='kern', titel='Zuordnen: Was ist gleich gross?', rechner=False, lernen='p7',
  auftrag=r'Welcher Term aus der Auswahl ist für alle \(x \gt 0\) gleich gross? Zwei Terme bleiben übrig.',
  auswahl=[r'\(100\lg(x)\)', r'\(\lg(x) - 2\)', r'\(\frac{1}{2}\lg(x)\)', r'\(2\lg(x)\)', r'\(2 + \lg(x)\)', r'\(\lg(x) \cdot \lg(x)\)'], teile=[
  t(r'\(\lg(100x)\)', r'\(2 + \lg(x)\)', r'\(\lg(100x) = \lg(100) + \lg(x) = 2 + \lg(x)\)<br>Ein Faktor in der Klammer wird zu einem Summanden, nicht zu einem Faktor.', 'lg(100*x)'),
  t(r'\(\lg(x^2)\)', r'\(2\lg(x)\)', r'\(\lg(x^2) = \lg(x) + \lg(x) = 2\lg(x)\)<br>\(\lg(x) \cdot \lg(x)\) ist dagegen das Quadrat des Logarithmus.', 'lg(x**2)'),
  t(r'\(\lg\!\left(\frac{x}{100}\right)\)', r'\(\lg(x) - 2\)', r'\(\lg\!\left(\frac{x}{100}\right) = \lg(x) - \lg(100) = \lg(x) - 2\)', 'lg(x/100)'),
  t(r'\(\lg\!\left(\sqrt{x}\right)\)', r'\(\frac{1}{2}\lg(x)\)', r'\(\lg\!\left(\sqrt{x}\right) = \lg\!\left(x^{\frac{1}{2}}\right) = \frac{1}{2}\lg(x)\)', 'lg(sqrt(x))'),
 ]),

 dict(id='k18', kompetenz='1.3-2', stufe='kern', titel='Zerlegen', rechner=False, lernen='p8',
  auftrag='Zerlege so weit wie möglich. Alle Variablen sind positiv.', teile=[
  t(r'\(\log_3(7x)\)', r'\(\log_3(7) + \log_3(x)\)', r'Der Logarithmus eines Produkts ist die Summe der Logarithmen.', 'log(3, 7*x)'),
  t(r'\(\lg\!\left(\frac{x}{8}\right)\)', r'\(\lg(x) - \lg(8)\)', r'Der Logarithmus eines Quotienten ist die Differenz: Zähler minus Nenner. Auch \(\lg(x) - 3\lg(2)\) ist richtig.', 'lg(x/8)'),
  t(r'\(\ln(y^4)\)', r'\(4\ln(y)\)', r'Der Exponent kommt als Faktor nach vorne.', 'ln(y**4)'),
  t(r'\(\log_2(8xy)\)', r'\(3 + \log_2(x) + \log_2(y)\)', r'Aus dem Produkt wird eine Summe:\[ \log_2(8) + \log_2(x) + \log_2(y) \]Darin ist \(\log_2(8) = 3\).', 'log(2, 8*x*y)'),
  t(r'\(\lg(x^2 z^5)\)', r'\(2\lg(x) + 5\lg(z)\)', r'Zuerst das Produkt, dann die Exponenten: \(\lg(x^2) + \lg(z^5) = 2\lg(x) + 5\lg(z)\)', 'lg(x**2*z**5)'),
  t(r'\(\ln\!\left(\frac{x^3}{2y}\right)\)', r'\(3\ln(x) - \ln(2) - \ln(y)\)',
    r'Der ganze Nenner wird abgezogen, darum die Klammer:\[ \ln(x^3) - \left(\ln(2) + \ln(y)\right) \]\[ = 3\ln(x) - \ln(2) - \ln(y) \]', 'ln(x**3/(2*y))'),
  t(r'\(\lg\!\left(\sqrt{x^3 y}\right)\)', r'\(\frac{3}{2}\lg(x) + \frac{1}{2}\lg(y)\)',
    r'Die Wurzel als Potenz schreiben, der Exponent gilt für das ganze Produkt:\[ \lg\!\left(\left(x^3 y\right)^{\frac{1}{2}}\right) = \frac{1}{2}\lg(x^3 y) \]'
    r'\[ = \frac{1}{2}\left(3\lg(x) + \lg(y)\right) \]\[ = \frac{3}{2}\lg(x) + \frac{1}{2}\lg(y) \]', 'lg(sqrt(x**3*y))'),
 ]),

 dict(id='k19', kompetenz='1.3-2', stufe='kern', titel='Zusammenfassen', rechner=False, lernen='p8',
  auftrag='Schreib als einen einzigen Logarithmus. Alle Variablen sind positiv.', teile=[
  t(r'\(\lg(3) + \lg(x)\)', r'\(\lg(3x)\)', r'Aus der Summe wird ein Produkt in der Klammer.', 'lg(3) + lg(x)'),
  t(r'\(\ln(20) - \ln(4)\)', r'\(\ln(5)\)', r'Aus der Differenz wird ein Quotient: \(\ln\!\left(\frac{20}{4}\right) = \ln(5)\)', 'ln(20) - ln(4)'),
  t(r'\(6\log_2(x)\)', r'\(\log_2(x^6)\)', r'Der Faktor wird zum Exponenten in der Klammer.', '6*log(2, x)'),
  t(r'\(\lg(x) + \lg(y) - \lg(6)\)', r'\(\lg\!\left(\frac{xy}{6}\right)\)', r'Was addiert wird, kommt in den Zähler; was abgezogen wird, in den Nenner.', 'lg(x) + lg(y) - lg(6)'),
  t(r'\(2\ln(x) + 3\ln(y)\)', r'\(\ln(x^2 y^3)\)', r'Zuerst die Faktoren in die Exponenten, dann das Produkt: \(\ln(x^2) + \ln(y^3) = \ln(x^2 y^3)\)', '2*ln(x) + 3*ln(y)'),
  t(r'\(4\log_3(a) - \log_3(b) - \log_3(c)\)', r'\(\log_3\!\left(\frac{a^4}{bc}\right)\)', r'Beide abgezogenen Logarithmen kommen in den Nenner:\[ \log_3(a^4) - \left(\log_3(b) + \log_3(c)\right) \]\[ = \log_3(a^4) - \log_3(bc) = \log_3\!\left(\frac{a^4}{bc}\right) \]', '4*log(3, a) - log(3, b) - log(3, c)'),
  t(r'\(\frac{3}{4}\lg(x) - \frac{1}{2}\lg(y)\)', r'\(\lg\!\left(\frac{\sqrt[4]{x^3}}{\sqrt{y}}\right)\)',
    r'Zuerst die Faktoren in die Exponenten:\[ \lg\!\left(x^{\frac{3}{4}}\right) - \lg\!\left(y^{\frac{1}{2}}\right) \]Dann den Quotienten bilden, gebrochene Exponenten sind Wurzeln:\[ \lg\!\left(\frac{x^{\frac{3}{4}}}{y^{\frac{1}{2}}}\right) = \lg\!\left(\frac{\sqrt[4]{x^3}}{\sqrt{y}}\right) \]', '3/4*lg(x) - 1/2*lg(y)'),
  t(r'\(2 + \log_3(x) - \frac{1}{2}\log_3(y)\)', r'\(\log_3\!\left(\frac{9x}{\sqrt{y}}\right)\)',
    r'Auch die Zahl \(2\) als Logarithmus zur Basis \(3\) schreiben: \(2 = \log_3(3^2) = \log_3(9)\).\[ \log_3(9) + \log_3(x) - \log_3\!\left(\sqrt{y}\right) \]\[ = \log_3\!\left(\frac{9x}{\sqrt{y}}\right) \]', '2 + log(3, x) - 1/2*log(3, y)'),
 ]),

 dict(id='k20', kompetenz='1.3-2', stufe='kern', titel='Alles zusammen', rechner=False, lernen='p8',
  auftrag=r'Vereinfache und schreib als einen einzigen Logarithmus. Alle Variablen sind positiv, \(a \neq 1\).', teile=[
  t(r'\(\log_5(125) \cdot \lg(x) - \lg(x^2)\)', r'\(\lg(x)\)', r'\(\log_5(125) = 3\) ist eine Zahl:\[ 3\lg(x) - 2\lg(x) = \lg(x) \]', 'log(5, 125)*lg(x) - lg(x**2)'),
  t(r'\(2\left(\lg(x) - 3\lg(y)\right) + 7\lg(y)\)', r'\(\lg(x^2 y)\)',
    r'Zuerst ausmultiplizieren, dann gleiche Logarithmen zusammenzählen:\[ 2\lg(x) - 6\lg(y) + 7\lg(y) \]\[ = 2\lg(x) + \lg(y) = \lg(x^2 y) \]', '2*(lg(x) - 3*lg(y)) + 7*lg(y)'),
  t(r'\(\log_a(x^2 y) - 2\left(\log_a(x) - 1\right)\)', r'\(\log_a(a^2 y)\)',
    r'Zerlegen und ausmultiplizieren. Das Minus gilt für die ganze Klammer:\[ 2\log_a(x) + \log_a(y) - 2\log_a(x) + 2 \]\[ = \log_a(y) + 2 \]Die Zahl \(2\) als Logarithmus zur Basis \(a\) schreiben, \(2 = \log_a(a^2)\):\[ \log_a(y) + \log_a(a^2) = \log_a(a^2 y) \]', 'log(a, x**2*y) - 2*(log(a, x) - 1)'),
  t(r'\(\log_{11}(121) \cdot \left(\lg(x) + 4\lg(y) - 2\lg(xy)\right) + 3\lg(xy)\)', r'\(\lg(x y^7)\)',
    r'Mit \(\lg(xy) = \lg(x) + \lg(y)\) wird die Klammer zu \(-\lg(x) + 2\lg(y)\). Dazu ist \(\log_{11}(121) = 2\):\[ 2\left(-\lg(x) + 2\lg(y)\right) + 3\left(\lg(x) + \lg(y)\right) \]\[ = \lg(x) + 7\lg(y) = \lg(x y^7) \]', 'log(11, 121)*(lg(x) + 4*lg(y) - 2*lg(x*y)) + 3*lg(x*y)'),
  t(r'\(\frac{1}{2}\left(\log_a(x^4 y) - 3\right) - \left(\log_a\!\left(\sqrt{y}\right) - \frac{1}{2}\right)\)', r'\(\log_a\!\left(\frac{x^2}{a}\right)\)',
    r'Die Logarithmen zerlegen und ausmultiplizieren:\[ 2\log_a(x) + \frac{1}{2}\log_a(y) - \frac{3}{2} - \frac{1}{2}\log_a(y) + \frac{1}{2} \]\[ = 2\log_a(x) - 1 \]'
    r'Mit \(1 = \log_a(a)\) folgt:\[ \log_a(x^2) - \log_a(a) = \log_a\!\left(\frac{x^2}{a}\right) \]', '(log(a, x**4*y) - 3)/2 - (log(a, sqrt(y)) - 1/2)'),
 ]),

 dict(id='k20b', kompetenz='1.3-2', stufe='kern', titel='Zwei Werte sind bekannt', rechner=False, lernen='p8',
  auftrag=r'Es gilt \(\log_a(x) = 4\) und \(\log_a(y) = -3\). Bestimme den Wert.', teile=[
  t(r'\(\log_a(xy)\)', r'\(1\)', r'\(\log_a(xy) = \log_a(x) + \log_a(y) = 4 + (-3) = 1\)', 'log(a, a**4*a**-3)', werte=dict(x='a**4', y='a**-3')),
  t(r'\(\log_a\!\left(\frac{x^2}{y}\right)\)', r'\(11\)', r'\[ 2\log_a(x) - \log_a(y) = 2 \cdot 4 - (-3) = 11 \]', 'log(a, (a**4)**2/a**-3)', werte=dict(x='a**4', y='a**-3')),
  t(r'\(\log_a\!\left(\sqrt{x} \cdot y\right)\)', r'\(-1\)', r'\[ \frac{1}{2}\log_a(x) + \log_a(y) = 2 - 3 = -1 \]', 'log(a, sqrt(a**4)*a**-3)', werte=dict(x='a**4', y='a**-3')),
  t(r'\(\log_a\!\left(\frac{a}{x y^2}\right)\)', r'\(3\)', r'Im Zähler steht die Basis, \(\log_a(a) = 1\):\[ 1 - \log_a(x) - 2\log_a(y) = 1 - 4 + 6 = 3 \]', 'log(a, a/(a**4*(a**-3)**2))', werte=dict(x='a**4', y='a**-3')),
  t(r'\(\frac{\log_a(x)}{\log_a(y)}\)', r'\(-\frac{4}{3}\)', r'Hier steht ein Quotient von zwei Logarithmen, kein Logarithmus eines Quotienten. Die Werte direkt einsetzen:\[ \frac{4}{-3} = -\frac{4}{3} \]'
    r'\(\log_a\!\left(\frac{x}{y}\right)\) wäre dagegen \(4 - (-3) = 7\).', 'log(a, a**4)/log(a, a**-3)', werte=dict(x='a**4', y='a**-3')),
 ]),

 dict(id='k20c', kompetenz='1.3-2', stufe='kern', titel='Ohne Logarithmustaste', rechner=False, lernen='p8',
  auftrag=r'Gerundet gilt \(\lg(2) \approx 0.301\) und \(\lg(7) \approx 0.845\). Berechne daraus einen Näherungswert auf drei Dezimalen.', teile=[
  t(r'\(\lg(28)\)', r'\(\lg(28) \approx 1.447\)', r'\(28 = 2^2 \cdot 7\):\[ 2\lg(2) + \lg(7) \approx 0.602 + 0.845 = 1.447 \]', 'lg(28)'),
  t(r'\(\lg(3.5)\)', r'\(\lg(3.5) \approx 0.544\)', r'\(3.5 = \frac{7}{2}\):\[ \lg(7) - \lg(2) \approx 0.845 - 0.301 = 0.544 \]', 'lg(3.5)'),
  t(r'\(\lg(5)\)', r'\(\lg(5) \approx 0.699\)', r'Aus \(2\) und \(7\) allein entsteht die \(5\) nicht. Es hilft aber \(\lg(10) = 1\) mit \(5 = \frac{10}{2}\):\[ \lg(10) - \lg(2) \approx 1 - 0.301 = 0.699 \]', 'lg(5)'),
  t(r'\(\lg\!\left(\sqrt{14}\right)\)', r'\(\lg\!\left(\sqrt{14}\right) \approx 0.573\)', r'\[ \frac{1}{2}\left(\lg(2) + \lg(7)\right) \approx \frac{1}{2} \cdot 1.146 = 0.573 \]', 'lg(sqrt(14))'),
 ]),

 dict(id='k20d', kompetenz='1.3-2', stufe='kern', titel='Lücken füllen', rechner=False, lernen='p8', lang=True,
  auftrag=r'Welcher Term gehört in die Lücke \(\square\)? Es gilt \(x, y \gt 0\).', teile=[
  t(r'\(\lg(\square) + \lg(5x) = \lg(20x^3)\)', r'\(4x^2\)', r'Die Summe gehört zum Produkt, also \(\square \cdot 5x = 20x^3\). Teilen durch \(5x\):\[ \frac{20x^3}{5x} = 4x^2 \]', '20*x**3/(5*x)'),
  t(r'\(3\log_7(\square) = \log_7(8y^6)\)', r'\(2y^2\)', r'Der Faktor \(3\) gehört in den Exponenten: \(\square^3 = 8y^6\). Dritte Wurzel ziehen:\[ \sqrt[3]{8y^6} = 2y^2 \]', 'wurzel(3, 8*y**6)'),
  t(r'\(\ln(x^4 y) - \ln(\square) = \ln(x y^3)\)', r'\(\frac{x^3}{y^2}\)', r'Die Differenz gehört zum Quotienten: \(x^4 y\) geteilt durch \(\square\) gibt \(x y^3\). Also:\[ \frac{x^4 y}{x y^3} = \frac{x^3}{y^2} \]', 'x**4*y/(x*y**3)'),
  t(r'\(2\log_5(\square) + \log_5(y) = \log_5(49x^6 y^5)\)', r'\(7x^3 y^2\)', r'Es gilt \(\square^2 \cdot y = 49x^6 y^5\), also \(\square^2 = 49x^6 y^4\). Das Argument ist positiv:\[ \sqrt{49x^6 y^4} = 7x^3 y^2 \]', 'sqrt(49*x**6*y**5/y)'),
 ]),

 dict(id='k20e', kompetenz='1.3-2', stufe='kern', titel='Immer gleich gross?', rechner=False, lernen='p7',
  auftrag=r'Ist der Term für alle \(x \gt 0\) gleich gross wie \(\log_5(9x^4)\)? Entscheide mit Richtig oder Falsch und begründe.', teile=[
  t(r'\(2\log_5(3x^2)\)', 'Richtig', r'\[ 2\log_5(3x^2) = \log_5\!\left((3x^2)^2\right) = \log_5(9x^4) \]', 'gleich(log(5, 9*x**4), 2*log(5, 3*x**2))'),
  t(r'\(4\log_5(9x)\)', 'Falsch', r'\[ 4\log_5(9x) = \log_5\!\left((9x)^4\right) = \log_5(6561x^4) \]Der Exponent \(4\) gehört nur zu \(x\), nicht zu \(9\).', 'gleich(log(5, 9*x**4), 4*log(5, 9*x))'),
  t(r'\(2\log_5(3) + 4\log_5(x)\)', 'Richtig', r'\[ \log_5(9x^4) = \log_5(3^2) + \log_5(x^4) \]\[ = 2\log_5(3) + 4\log_5(x) \]', 'gleich(log(5, 9*x**4), 2*log(5, 3) + 4*log(5, x))'),
  t(r'\(\log_5(9) \cdot \log_5(x^4)\)', 'Falsch', r'Aus dem Produkt in der Klammer wird eine Summe:\[ \log_5(9x^4) = \log_5(9) + \log_5(x^4) \]Für \(x = 1\) ist der angegebene Term \(0\), \(\log_5(9)\) aber nicht.', 'gleich(log(5, 9*x**4), log(5, 9)*log(5, x**4))'),
  t(r'\(\log_5(45x^4) - 1\)', 'Richtig', r'Mit \(1 = \log_5(5)\):\[ \log_5(45x^4) - \log_5(5) \]\[ = \log_5\!\left(\frac{45x^4}{5}\right) = \log_5(9x^4) \]', 'gleich(log(5, 9*x**4), log(5, 45*x**4) - 1)'),
  t(r'\(\frac{\lg(9x^4)}{\lg(5)}\)', 'Richtig', r'Das ist die Formel für den Wechsel zur Basis \(10\):\[ \log_5(9x^4) = \frac{\lg(9x^4)}{\lg(5)} \]', 'gleich(log(5, 9*x**4), lg(9*x**4)/lg(5))'),
 ]),

 # ══ 1.3-2 Vertiefung (3 Aufgaben, 10 Teile) ═══════════════════════════════════════════════════════
 dict(id='v5', kompetenz='1.3-2', stufe='vertiefung', titel='Wurzeln und Brüche', rechner=False, lernen='p8',
  auftrag='Zerlege so weit wie möglich. Alle Variablen sind positiv, \\(a \\neq 1\\).', teile=[
  t(r'\(\log_2\!\left(\frac{\sqrt[3]{x}}{16y^2}\right)\)', r'\(\frac{1}{3}\log_2(x) - 4 - 2\log_2(y)\)',
    r'Der ganze Nenner wird abgezogen:\[ \log_2\!\left(x^{\frac{1}{3}}\right) - \left(\log_2(16) + \log_2(y^2)\right) \]\[ = \frac{1}{3}\log_2(x) - 4 - 2\log_2(y) \]', 'log(2, wurzel(3, x)/(16*y**2))'),
  t(r'\(\lg\!\left(\left(\frac{10x}{y^2}\right)^3\right)\)', r'\(3 + 3\lg(x) - 6\lg(y)\)',
    r'Zuerst den äusseren Exponenten nach vorne, die Klammer bleibt stehen:\[ 3 \cdot \left(\lg(10) + \lg(x) - 2\lg(y)\right) \]\[ = 3 + 3\lg(x) - 6\lg(y) \]', 'lg((10*x/y**2)**3)'),
  t(r'\(\log_a\!\left(\sqrt[4]{\frac{a^3}{b}}\right)\)', r'\(\frac{3}{4} - \frac{1}{4}\log_a(b)\)',
    r'\[ \frac{1}{4}\log_a\!\left(\frac{a^3}{b}\right) = \frac{1}{4}\left(\log_a(a^3) - \log_a(b)\right) \]Mit \(\log_a(a^3) = 3\):\[ \frac{1}{4}\left(3 - \log_a(b)\right) = \frac{3}{4} - \frac{1}{4}\log_a(b) \]', 'log(a, wurzel(4, a**3/b))'),
 ]),

 dict(id='v6', kompetenz='1.3-2', stufe='vertiefung', titel='Geht es noch weiter?', rechner=False, lernen='p7',
  auftrag=r'Zerlege so weit wie möglich. Geht es nicht, begründe. Es gilt \(x \gt 4\) und \(y \gt 0\).', bedingung='x > 4', teile=[
  t(r'\(\lg(5x + 5y)\)', r'\(\lg(5) + \lg(x + y)\)',
    r'Ausklammern macht aus der Summe ein Produkt:\[ \lg\!\left(5(x + y)\right) = \lg(5) + \lg(x + y) \]\(\lg(x + y)\) lässt sich nicht weiter zerlegen.', 'lg(5*x + 5*y)'),
  t(r'\(\ln(x^2 + 25)\)', 'Nicht zerlegbar',
    r'In der Klammer steht eine Summe, und \(x^2 + 25\) lässt sich nicht faktorisieren. Für Summen gibt es kein Logarithmengesetz: '
    r'\(\ln(x^2 + 25) \neq \ln(x^2) + \ln(25)\).', 'not gleich(ln(x**2 + 25), 2*ln(x) + 2*ln(5))'),
  t(r'\(\log_2(x^2 - 16)\)', r'\(\log_2(x + 4) + \log_2(x - 4)\)',
    r'Differenz zweier Quadrate:\[ \log_2\!\left((x + 4)(x - 4)\right) \]\[ = \log_2(x + 4) + \log_2(x - 4) \]Wegen \(x \gt 4\) sind beide Klammern positiv.', 'log(2, x**2 - 16)'),
  t(r'\(\lg(x^2 + 6x + 9)\)', r'\(2\lg(x + 3)\)',
    r'In der Klammer steht ein Binom:\[ \lg\!\left((x + 3)^2\right) = 2\lg(x + 3) \]Wegen \(x \gt 4\) ist \(x + 3\) positiv.', 'lg(x**2 + 6*x + 9)'),
  t(r'\(\ln\!\left(\frac{x^2 - x}{x^2 + 1}\right)\)', r'\(\ln(x) + \ln(x - 1) - \ln(x^2 + 1)\)',
    r'Der Zähler lässt sich faktorisieren, der Nenner nicht:\[ \ln\!\left(\frac{x(x - 1)}{x^2 + 1}\right) \]\[ = \ln(x) + \ln(x - 1) - \ln(x^2 + 1) \]', 'ln((x**2 - x)/(x**2 + 1))'),
 ]),

 dict(id='v7', kompetenz='1.3-2', stufe='vertiefung', titel='Ein einziger Logarithmus', rechner=False, lernen='p8', bedingung='x > 3',
  auftrag=r'Schreib als einen einzigen Logarithmus und vereinfache. Es gilt \(x \gt 3\).', teile=[
  t(r'\(\lg(x^2 - 9) - \lg(x - 3)\)', r'\(\lg(x + 3)\)',
    r'Als Quotient schreiben, dann den Zähler faktorisieren und kürzen:\[ \lg\!\left(\frac{(x + 3)(x - 3)}{x - 3}\right) = \lg(x + 3) \]', 'lg(x**2 - 9) - lg(x - 3)'),
  t(r'\(\ln(x^2 + 10x + 25) - \ln(x^2 + 5x)\)', r'\(\ln\!\left(\frac{x + 5}{x}\right)\)',
    r'Zähler und Nenner faktorisieren und kürzen:\[ \ln\!\left(\frac{(x + 5)^2}{x(x + 5)}\right) = \ln\!\left(\frac{x + 5}{x}\right) \]', 'ln(x**2 + 10*x + 25) - ln(x**2 + 5*x)'),
 ]),

 # ══ 1.3-2 Zusatz (2 Aufgaben, 4 Teile) ════════════════════════════════════════════════════════════
 dict(id='z2', kompetenz='1.3-2', stufe='zusatz', titel='Allgemein begründen', rechner=False, lernen='p8',
  auftrag='Zeige, dass die Gleichung für alle erlaubten Zahlen gilt.', teile=[
  t(r'\(u^{\log_a(v)} = v^{\log_a(u)}\) für \(a, u, v \gt 0\) und \(a \neq 1\)', r'Beide Seiten haben den Logarithmus \(\log_a(u) \cdot \log_a(v)\).',
    r'Von beiden Seiten den Logarithmus zur Basis \(a\) bilden und die Exponenten nach vorne holen:'
    r'\[ \log_a\!\left(u^{\log_a(v)}\right) = \log_a(v) \cdot \log_a(u) \]\[ \log_a\!\left(v^{\log_a(u)}\right) = \log_a(u) \cdot \log_a(v) \]'
    r'Die Logarithmen sind gleich. Zu jedem Logarithmus gehört nur eine Zahl, also sind auch die beiden Potenzen gleich.'
    r'<br>Probe mit \(a = 10\), \(u = 100\), \(v = 1000\): \(100^3 = 1\,000\,000\) und \(1000^2 = 1\,000\,000\)', 'log(a, u**log(a, v))'),
  t(r'\(\log_a\!\left(x - \sqrt{x^2 - 1}\right) = -\log_a\!\left(x + \sqrt{x^2 - 1}\right)\) für \(x \gt 1\), \(a \gt 0\) und \(a \neq 1\)',
    r'Die Summe der beiden Logarithmen ist \(0\).',
    r'Beide Logarithmen addieren, das gibt ein Produkt in der Klammer:\[ \log_a\!\left(\left(x - \sqrt{x^2 - 1}\right)\left(x + \sqrt{x^2 - 1}\right)\right) \]'
    r'Das ist die Differenz zweier Quadrate:\[ x^2 - (x^2 - 1) = 1 \]\[ \log_a(1) = 0 \]Die Summe ist \(0\), also ist der eine Logarithmus das Negative des anderen.',
    'log(a, x - sqrt(x**2 - 1)) + log(a, x + sqrt(x**2 - 1))', bedingung='x > 1'),
 ]),

 dict(id='z3', kompetenz='1.3-2', stufe='zusatz', titel='Zu gross für die Anzeige', rechner=True, lernen='p6', logarithmisch=True,
  auftrag=r'Schreib in wissenschaftlicher Schreibweise \(m \cdot 10^k\), \(m\) auf zwei Dezimalen.', teile=[
  t(r'\(7^{500}\)', r'\(3.54 \cdot 10^{422}\)',
    r'Der Rechner kann die Zahl nicht anzeigen, ihren Logarithmus schon:\[ \lg(7^{500}) = 500 \cdot \lg(7) \approx 422.54902 \][[500×log(7)|422.54902]]<br>'
    r'Zurück zur Potenz, ganze Zahl und Rest trennen:\[ 7^{500} \approx 10^{422.54902} = 10^{0.54902} \cdot 10^{422} \][[10^(0.54902)|3.540136436]]', '500*lg(7)'),
  t(r'\(6^{(6^6)}\)', r'\(2.66 \cdot 10^{36305}\)',
    r'Zuerst der Exponent: \(6^6 = 46\,656\).\[ \lg(6^{46\,656}) = 46\,656 \cdot \lg(6) \approx 36\,305.42474 \][[46656×log(6)|36305.42474]]<br>'
    r'\[ 6^{(6^6)} \approx 10^{0.42474} \cdot 10^{36\,305} \][[10^(0.42474)|2.659132635]]', '6**6*lg(6)'),
 ]),

 # ══ 1.3-3 Basiswechsel: Kern (5 Aufgaben, 20 Teile) ═══════════════════════════════════════════════
 dict(id='k21', kompetenz='1.3-3', stufe='kern', titel='Nur lg oder ln', rechner=False, lernen='p9',
  auftrag=r'Schreib in a) und b) nur mit \(\lg\), in c) nur mit \(\ln\). Alle Variablen sind positiv, \(a \neq 1\).', teile=[
  t(r'\(\log_5(18)\)', r'\(\frac{\lg(18)}{\lg(5)}\)', r'Die Zahl aus der Klammer steht oben, die alte Basis unten.', 'log(5, 18)'),
  t(r'\(\log_8(x)\)', r'\(\frac{\lg(x)}{\lg(8)}\)', r'Die Variable steht oben, die alte Basis \(8\) unten.', 'log(8, x)'),
  t(r'\(\log_a(3)\)', r'\(\frac{\ln(3)}{\ln(a)}\)', r'Auch eine Variable als Basis kommt in den Nenner. Ihr Logarithmus ist nicht \(0\), weil \(a \neq 1\) ist.', 'log(a, 3)'),
 ]),

 dict(id='k22', kompetenz='1.3-3', stufe='kern', titel='Verschiedene Basen', rechner=True, lernen='p9',
  auftrag='Berechne auf drei Dezimalen.', teile=[
  t(r'\(\log_2(9)\)', r'\(3.170\)', r'\(\log_2(9) = \frac{\lg(9)}{\lg(2)}\)<br>[[log(9)÷log(2)|3.169925001]]<br>Nicht log(9÷2) eingeben: Das wäre \(\lg(9) - \lg(2)\).', 'log(2, 9)'),
  t(r'\(\log_4(50)\)', r'\(2.822\)', r'\(\log_4(50) = \frac{\lg(50)}{\lg(4)}\)<br>[[log(50)÷log(4)|2.821928095]]', 'log(4, 50)'),
  t(r'\(\log_7(2)\)', r'\(0.356\)', r'\(\log_7(2) = \frac{\lg(2)}{\lg(7)}\)<br>[[log(2)÷log(7)|0.3562071871]]', 'log(7, 2)'),
  t(r'\(\log_6(0.3)\)', r'\(-0.672\)', r'\(\log_6(0.3) = \frac{\lg(0.3)}{\lg(6)}\)<br>[[log(0.3)÷log(6)|-0.6719500162]]<br>Negativ, weil \(0.3 \lt 1\) und die Basis grösser als \(1\) ist.', 'log(6, 0.3)'),
  t(r'\(\log_{1.02}(1.5)\)', r'\(20.475\)', r'\(\log_{1.02}(1.5) = \frac{\lg(1.5)}{\lg(1.02)}\)<br>[[log(1.5)÷log(1.02)|20.47531886]]', 'log(1.02, 1.5)'),
  t(r'\(\log_{0.9}(0.4)\)', r'\(8.697\)', r'\(\log_{0.9}(0.4) = \frac{\lg(0.4)}{\lg(0.9)}\)<br>[[log(0.4)÷log(0.9)|8.696718369]]<br>Positiv, weil Basis und Zahl beide zwischen \(0\) und \(1\) liegen.', 'log(0.9, 0.4)'),
 ]),

 dict(id='k23', kompetenz='1.3-3', stufe='kern', titel='Lage und Wert', rechner=True, lernen='p9',
  auftrag='Zwischen welchen zwei benachbarten ganzen Zahlen liegt der Wert? Entscheide ohne Rechner. Berechne ihn dann auf zwei Dezimalen.', teile=[
  t(r'\(\log_3(100)\)', r'\(4.19\), zwischen \(4\) und \(5\)', r'\(3^4 = 81 \lt 100 \lt 243 = 3^5\)<br>[[log(100)÷log(3)|4.191806549]]', '(log(3, 100), 4, 5, 4 < log(3, 100) < 5)'),
  t(r'\(\log_5(700)\)', r'\(4.07\), zwischen \(4\) und \(5\)', r'\(5^4 = 625 \lt 700 \lt 3125 = 5^5\)<br>[[log(700)÷log(5)|4.070415071]]', '(log(5, 700), 4, 5, 4 < log(5, 700) < 5)'),
  t(r'\(\log_2(0.2)\)', r'\(-2.32\), zwischen \(-3\) und \(-2\)', r'\(2^{-3} = 0.125 \lt 0.2 \lt 0.25 = 2^{-2}\)<br>[[log(0.2)÷log(2)|-2.321928095]]', '(log(2, 0.2), -3, -2, -3 < log(2, 0.2) < -2)'),
  t(r'\(\log_{0.5}(12)\)', r'\(-3.58\), zwischen \(-4\) und \(-3\)', r'\(0.5^{-3} = 8 \lt 12 \lt 16 = 0.5^{-4}\)<br>Bei einer Basis zwischen \(0\) und \(1\) wird die Potenz grösser, wenn der Exponent kleiner wird.<br>[[log(12)÷log(0.5)|-3.584962501]]', '(log(0.5, 12), -4, -3, -4 < log(0.5, 12) < -3)'),
 ]),

 dict(id='k24', kompetenz='1.3-3', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p9',
  auftrag='Richtig oder falsch? Begründe ohne Rechner.', teile=[
  t(r'\(\log_3(8) = \lg(8 : 3)\)', 'Falsch',
    r'Richtig ist \(\log_3(8) = \frac{\lg(8)}{\lg(3)}\), ein Quotient von zwei Logarithmen. \(\lg(8 : 3)\) ist die Differenz \(\lg(8) - \lg(3)\). '
    r'Auch Schätzen hilft: \(\log_3(8) \gt 1\), aber \(\lg(8 : 3) \lt 1\).', 'gleich(log(3, 8), lg(8/3))'),
  t(r'\(\log_4(10)\) ist grösser als \(\log_3(10)\), weil \(4\) grösser ist als \(3\).', 'Falsch',
    r'Es ist umgekehrt: Mit der grösseren Basis genügt ein kleinerer Exponent, um \(10\) zu erreichen. '
    r'\(\log_4(10) = \frac{\lg(10)}{\lg(4)}\) hat den grösseren Nenner als \(\log_3(10) = \frac{\lg(10)}{\lg(3)}\).', 'log(4, 10) > log(3, 10)'),
  t(r'\(\log_4(9) = \log_2(3)\)', 'Richtig',
    r'Zur Basis \(2\) wechseln:\[ \log_4(9) = \frac{\log_2(9)}{\log_2(4)} = \frac{2\log_2(3)}{2} = \log_2(3) \]', 'gleich(log(4, 9), log(2, 3))'),
  t(r'\(\log_6(11) \cdot \log_{11}(6) = 1\)', 'Richtig',
    r'\[ \frac{\lg(11)}{\lg(6)} \cdot \frac{\lg(6)}{\lg(11)} = 1 \]Basis und Zahl zu tauschen gibt den Kehrwert.', 'gleich(log(6, 11)*log(11, 6), 1)'),
 ]),

 dict(id='k24b', kompetenz='1.3-3', stufe='kern', titel='Verwandte Basen', rechner=False, lernen='p9',
  auftrag=r'Vereinfache so, dass kein Logarithmus mehr vorkommt. Es gilt \(a \gt 0\) und \(a \neq 1\).', teile=[
  t(r'\(\log_9\!\left(\sqrt{3^n}\right)\)', r'\(\frac{n}{4}\)', r'Alles als Potenz von \(3\) schreiben: \(\sqrt{3^n} = 3^{\frac{n}{2}}\) und \(9 = 3^2\). Zur Basis \(3\) wechseln:'
    r'\[ \frac{\log_3\!\left(3^{\frac{n}{2}}\right)}{\log_3(9)} = \frac{\frac{n}{2}}{2} = \frac{n}{4} \]', 'log(9, sqrt(3**n))'),
  t(r'\(\log_8\!\left(4^{3n + 1}\right)\)', r'\(2n + \frac{2}{3}\)', r'\(4\) und \(8\) sind Potenzen von \(2\), und \(4^{3n + 1} = 2^{6n + 2}\). Zur Basis \(2\) wechseln:'
    r'\[ \frac{\log_2(2^{6n + 2})}{\log_2(8)} = \frac{6n + 2}{3} = 2n + \frac{2}{3} \]', 'log(8, 4**(3*n + 1))'),
  t(r'\(\log_{\frac{1}{a}}(a^5) + \log_{\frac{1}{a}}\!\left(\sqrt{a}\right)\)', r'\(-\frac{11}{2}\)',
    r'Es gilt \(\log_{\frac{1}{a}}(a) = -1\), denn \(\left(\frac{1}{a}\right)^{-1} = a\). Potenzen von \(a\) geben darum den Exponenten mit umgekehrtem Vorzeichen:\[ -5 - \frac{1}{2} = -\frac{11}{2} \]', 'log(1/a, a**5) + log(1/a, sqrt(a))'),
 ]),

 # ══ 1.3-3 Vertiefung (1 Aufgabe, 5 Teile) ═════════════════════════════════════════════════════════
 dict(id='v8', kompetenz='1.3-3', stufe='vertiefung', titel='Vorgegebene Basis', rechner=False, lernen='p9',
  auftrag=r'Schreib mit Logarithmen zur angegebenen Basis und vereinfache. Es gilt \(x \gt 0\) und \(x \neq 1\).', teile=[
  t(r'\(\log_9(x)\), Basis \(3\)', r'\(\frac{1}{2}\log_3(x)\)', r'\[ \log_9(x) = \frac{\log_3(x)}{\log_3(9)} = \frac{\log_3(x)}{2} \]', 'log(9, x)'),
  t(r'\(\log_{\sqrt{2}}(x)\), Basis \(2\)', r'\(2\log_2(x)\)', r'\[ \log_{\sqrt{2}}(x) = \frac{\log_2(x)}{\log_2\!\left(\sqrt{2}\right)} \]\(\log_2\!\left(\sqrt{2}\right) = \frac{1}{2}\), und durch \(\frac{1}{2}\) teilen heisst verdoppeln.', 'log(sqrt(2), x)'),
  t(r'\(\log_{\frac{1}{5}}(x)\), Basis \(5\)', r'\(-\log_5(x)\)', r'\[ \log_{\frac{1}{5}}(x) = \frac{\log_5(x)}{\log_5\!\left(\frac{1}{5}\right)} = \frac{\log_5(x)}{-1} \]', 'log(1/5, x)'),
  t(r'\(\log_x(7)\), Basis \(7\)', r'\(\frac{1}{\log_7(x)}\)', r'\[ \log_x(7) = \frac{\log_7(7)}{\log_7(x)} = \frac{1}{\log_7(x)} \]', 'log(x, 7)'),
  t(r'\(\log_4(8x^3)\), Basis \(2\)', r'\(\frac{3}{2} + \frac{3}{2}\log_2(x)\)',
    r'\[ \log_4(8x^3) = \frac{\log_2(8x^3)}{\log_2(4)} \]\[ = \frac{\log_2(8) + 3\log_2(x)}{2} \]\[ = \frac{3 + 3\log_2(x)}{2} = \frac{3}{2} + \frac{3}{2}\log_2(x) \]', 'log(4, 8*x**3)'),
 ]),

 # ══ 1.3-3 Zusatz (1 Aufgabe, 2 Teile) ═════════════════════════════════════════════════════════════
 dict(id='z4', kompetenz='1.3-3', stufe='zusatz', titel='Mehrere Basen, ein Logarithmus', rechner=False, lernen='p9',
  auftrag=r'Schreib als einen einzigen Logarithmus zur angegebenen Basis. Alle Variablen sind positiv, \(a \neq 1\).', teile=[
  t(r'\(\log_2(x) - \log_4(y) + \log_8(z^3)\), Basis \(2\)', r'\(\log_2\!\left(\frac{xz}{\sqrt{y}}\right)\)',
    r'Jeden Summanden zur Basis \(2\) schreiben:\[ \log_4(y) = \frac{\log_2(y)}{2} = \log_2\!\left(\sqrt{y}\right) \]\[ \log_8(z^3) = \frac{3\log_2(z)}{3} = \log_2(z) \]'
    r'Zusammenfassen:\[ \log_2(x) - \log_2\!\left(\sqrt{y}\right) + \log_2(z) = \log_2\!\left(\frac{xz}{\sqrt{y}}\right) \]', 'log(2, x) - log(4, y) + log(8, z**3)'),
  t(r'\(\log_a(x) + \log_{a^2}(y) + \log_{\frac{1}{a}}(z)\), Basis \(a\)', r'\(\log_a\!\left(\frac{x\sqrt{y}}{z}\right)\)',
    r'Die Nenner beim Basiswechsel sind \(\log_a(a^2) = 2\) und \(\log_a\!\left(\frac{1}{a}\right) = -1\):\[ \log_{a^2}(y) = \frac{\log_a(y)}{2} = \log_a\!\left(\sqrt{y}\right) \]\[ \log_{\frac{1}{a}}(z) = -\log_a(z) \]'
    r'Zusammenfassen:\[ \log_a(x) + \log_a\!\left(\sqrt{y}\right) - \log_a(z) = \log_a\!\left(\frac{x\sqrt{y}}{z}\right) \]', 'log(a, x) + log(a**2, y) + log(1/a, z)'),
 ]),

 # ══ Anwendungen über alle drei Kompetenzen (7 Aufgaben, 16 Teile) ═════════════════════════════════
 dict(id='a1', kompetenz='1.3-1, 1.3-3', stufe='anwendung', niveau='einfach', titel='Messwerte speichern', rechner=True, lernen='p9',
  auftrag=r'Ein Messgerät teilt seinen Messbereich in \(N\) gleich grosse Stufen und speichert die Nummer der Stufe. Mit \(n\) Bits lassen sich '
          r'\(2^n\) Stufen unterscheiden. Nötig sind also \(n = \log_2(N)\) Bits, aufgerundet auf eine ganze Zahl. Wie viele Bits braucht das Gerät?', teile=[
  t(r'Ein Thermometer misst von \(-40\,°\text{C}\) bis \(85\,°\text{C}\) in Stufen von \(0.5\,°\text{C}\).', r'\(8\) Bits',
    r'Anzahl Stufen: \(N = \frac{85 - (-40)}{0.5} = 250\)\[ n = \log_2(250) = \frac{\lg(250)}{\lg(2)} \approx 7.97 \][[log(250)÷log(2)|7.965784285]]<br>'
    r'Aufgerundet \(8\) Bits. Probe: \(2^7 = 128\) Stufen sind zu wenig, \(2^8 = 256\) genügen.', 'ceil(log(2, 125/0.5))', werte=dict(N='125/0.5', n='log(2, 250)')),
  t(r'Ein Kraftsensor misst von \(0\,\text{N}\) bis \(500\,\text{N}\) in Stufen von \(0.02\,\text{N}\).', r'\(15\) Bits',
    r'Anzahl Stufen: \(N = \frac{500}{0.02} = 25\,000\)\[ n = \log_2(25\,000) = \frac{\lg(25\,000)}{\lg(2)} \approx 14.61 \][[log(25000)÷log(2)|14.60964047]]<br>'
    r'Aufgerundet \(15\) Bits.', 'ceil(log(2, 500/0.02))', werte=dict(N='500/0.02', n='log(2, 25000)')),
 ]),

 dict(id='a2', kompetenz='1.3-3', stufe='anwendung', niveau='einfach', titel='Tonhöhen vergleichen', rechner=True, lernen='p9',
  auftrag=r'Den Abstand zweier Töne misst man in Cent. Für die Frequenzen \(f_1\) und \(f_2\) gilt \(c = 1200 \cdot \log_2\!\left(\frac{f_2}{f_1}\right)\). '
          r'Ein Halbton hat \(100\) Cent. Berechne \(c\) auf ganze Cent.', teile=[
  t(r'Eine Saite sollte mit \(440\,\text{Hz}\) schwingen, das Stimmgerät misst \(446\,\text{Hz}\).', r'\(23\) Cent zu hoch',
    r'\[ c = 1200 \cdot \log_2\!\left(\frac{446}{440}\right) = 1200 \cdot \frac{\lg\!\left(\frac{446}{440}\right)}{\lg(2)} \approx 23 \][[1200×log(446÷440)÷log(2)|23.44822367]]<br>Das ist knapp ein Viertel eines Halbtons.', 'round(1200*log(2, 446/440))', werte=dict(c='1200*log(2, 446/440)')),
  t(r'Zwei benachbarte Saiten einer Geige schwingen mit \(196\,\text{Hz}\) und \(294\,\text{Hz}\).', r'\(702\) Cent',
    r'\[ c = 1200 \cdot \log_2\!\left(\frac{294}{196}\right) = 1200 \cdot \log_2(1.5) \approx 702 \][[1200×log(294÷196)÷log(2)|701.9550009]]<br>Das sind rund sieben Halbtöne.', 'round(1200*log(2, 294/196))', werte=dict(c='1200*log(2, 294/196)')),
 ]),

 dict(id='a3', kompetenz='1.3-1, 1.3-2', stufe='anwendung', niveau='mittel', titel='Schutzfilter', rechner=True, lernen='p5',
  auftrag=r'Ein Filter lässt nur den Anteil \(T\) des Lichts durch. Seine optische Dichte ist \(D = -\lg(T)\).', teile=[
  t(r'Ein Filter lässt \(3.5\,\%\) des Lichts durch. Wie gross ist \(D\), auf zwei Dezimalen?', r'\(D \approx 1.46\)',
    r'\[ D = -\lg(0.035) \approx 1.46 \][[-log(0.035)|1.455931956]]', '-lg(0.035)', werte=dict(D='-lg(0.035)')),
  t(r'Zwei Filter mit \(D_1 = 0.6\) und \(D_2 = 1.2\) stehen hintereinander. Wie viel Prozent des Lichts gehen durch beide, auf eine Dezimale? '
    r'Wie gross ist die optische Dichte beider Filter zusammen?', r'\(1.6\,\%\) des Lichts, Dichte \(1.8\)',
    r'Nach dem Anteil auflösen: \(\lg(T) = -D\), also \(T = 10^{-D}\).<br>Durch den zweiten Filter geht nur ein Teil von dem, was der erste durchlässt. Die Anteile werden multipliziert:'
    r'\[ T = 10^{-0.6} \cdot 10^{-1.2} = 10^{-1.8} \approx 0.016 \][[10^(-1.8)|0.01584893192]]<br>Es gehen rund \(1.6\,\%\) durch. Zusammen ist \(D = -\lg(10^{-1.8}) = 1.8\): '
    r'Anteile werden multipliziert, Dichten addiert.', '(10**-0.6 * 10**-1.2, -lg(10**-0.6 * 10**-1.2))', werte=dict(T='10**-1.8', D='0.6 + 1.2')),
 ]),

 dict(id='a4', kompetenz='1.3-1', stufe='anwendung', niveau='mittel', titel='Raketenstart', rechner=True, lernen='p4',
  auftrag=r'Eine Rakete stösst Gas mit der Geschwindigkeit \(w\) aus. Beim Start hat sie die Masse \(m_0\), nach dem Brennen des Treibstoffs noch die Masse \(m_1\). '
          r'Ohne Luft und Schwerkraft nimmt ihre Geschwindigkeit um \(v = w \cdot \ln\!\left(\frac{m_0}{m_1}\right)\) zu. Hier ist \(w = 3.1\,\frac{\text{km}}{\text{s}}\).', teile=[
  t(r'Wie gross ist \(v\) für \(m_0 = 540\,\text{t}\) und \(m_1 = 130\,\text{t}\), auf zwei Dezimalen?', r'\(v \approx 4.41\,\frac{\text{km}}{\text{s}}\)',
    r'\[ v = 3.1 \cdot \ln\!\left(\frac{540}{130}\right) \approx 4.41 \][[3.1×ln(540÷130)|4.414507536]]<br>Die Geschwindigkeit nimmt um rund \(4.41\,\frac{\text{km}}{\text{s}}\) zu.', '3.1*ln(540/130)', werte=dict(v='3.1*ln(540/130)')),
  t(r'Für eine Umlaufbahn rechnet man mit \(v = 9.3\,\frac{\text{km}}{\text{s}}\). Darin ist ein Zuschlag für Luft und Schwerkraft enthalten. Wie viel Mal so schwer wie am Schluss muss die Rakete beim Start sein, auf eine Dezimale? '
    r'Wie viel Prozent der Startmasse sind dann Treibstoff, auf ganze Prozent?', r'\(20.1\)-mal so schwer, \(95\,\%\) Treibstoff',
    r'Zuerst den Logarithmus allein stellen:\[ 9.3 = 3.1 \cdot \ln\!\left(\frac{m_0}{m_1}\right) \]\[ 3 = \ln\!\left(\frac{m_0}{m_1}\right) \]Als Potenz schreiben:\[ \frac{m_0}{m_1} = e^3 \approx 20.1 \]'
    r'[[e^(3)|20.08553692]]<br>Am Schluss bleibt der Anteil \(\frac{1}{e^3} \approx 0.05\), also rund \(5\,\%\). Der Treibstoff macht rund \(95\,\%\) aus. Für Rakete und Nutzlast bleibt so wenig, dass man mehrere Stufen baut.', '(e**(9.3/3.1), 1 - e**(-9.3/3.1))', werte=dict(m_0='e**3 * 130', m_1='130', v='9.3')),
 ]),

 dict(id='a5', kompetenz='1.3-1, 1.3-3', stufe='anwendung', niveau='mittel', titel='Wert einer Maschine', rechner=True, lernen='p9',
  auftrag=r'Eine Maschine kostet neu \(48\,000\) Franken. Jedes Jahr verliert sie \(15\,\%\) ihres Werts. Nach \(n\) Jahren ist sie also noch \(48\,000 \cdot 0.85^n\) Franken wert.', teile=[
  t(r'Nach wie vielen Jahren ist sie noch \(20\,000\) Franken wert, auf eine Dezimale?', r'Nach \(5.4\) Jahren',
    r'\[ 48\,000 \cdot 0.85^n = 20\,000 \]\[ 0.85^n = \frac{20\,000}{48\,000} = \frac{5}{12} \]Der gesuchte Exponent ist ein Logarithmus zur Basis \(0.85\):\[ n = \log_{0.85}\!\left(\frac{5}{12}\right) = \frac{\ln\!\left(\frac{5}{12}\right)}{\ln(0.85)} \approx 5.4 \][[ln(5÷12)÷ln(0.85)|5.38687241]]',
    'log(0.85, 20000/48000)', werte=dict(n='log(0.85, 5/12)')),
  t(r'Nach wie vielen ganzen Jahren ist sie zum ersten Mal weniger als ein Viertel des Neupreises wert?', r'Nach \(9\) Jahren',
    r'Der Neupreis spielt keine Rolle:\[ 0.85^n = 0.25 \]\[ n = \log_{0.85}(0.25) = \frac{\ln(0.25)}{\ln(0.85)} \approx 8.53 \][[ln(0.25)÷ln(0.85)|8.530048564]]<br>Nach \(8\) Jahren ist es noch etwas mehr als ein Viertel, nach \(9\) Jahren weniger.',
    'ceil(log(0.85, 0.25))', werte=dict(n='log(0.85, 0.25)')),
 ]),

 dict(id='a6', kompetenz='1.3-1, 1.3-2, 1.3-3', stufe='anwendung', niveau='anspruchsvoll', titel='Richtig belichten', rechner=True, lernen='p6',
  auftrag=r'Beim Fotografieren wählt man die Blendenzahl \(k\) und die Belichtungszeit \(t\) (in Sekunden). Daraus ergibt sich der Lichtwert \(E = \log_2\!\left(\frac{k^2}{t}\right)\). '
          r'Ein Bild ist richtig belichtet, wenn der Lichtwert der Kamera zur Helligkeit der Szene passt. Dabei ist \(\frac{k^2}{t}\) proportional zur Helligkeit.', teile=[
  t(r'Berechne \(E\) für \(k = 8\) und \(t = \frac{1}{125}\), auf eine Dezimale.', r'\(E \approx 13.0\)',
    r'\[ \frac{k^2}{t} = 8^2 \cdot 125 = 8000 \]\[ E = \log_2(8000) = \frac{\lg(8000)}{\lg(2)} \approx 13.0 \][[log(8000)÷log(2)|12.96578428]]', 'log(2, 8**2/(1/125))', werte=dict(k='8', t='1/125', E='log(2, 8000)')),
  t(r'Zu einer Strasse in der Sonne gehört \(E = 15\), zu einem Büro \(E = 7.5\). Wie viel Mal so hell ist die Strasse, auf ganze Zahlen gerundet?', r'\(181\)-mal so hell',
    r'Die Helligkeiten verhalten sich wie die Zahlen in der Klammer, also wie \(2^{15}\) und \(2^{7.5}\):\[ \frac{2^{15}}{2^{7.5}} = 2^{15 - 7.5} = 2^{7.5} \approx 181 \][[2^(7.5)|181.019336]]<br>'
    r'Eine Differenz von Lichtwerten ist ein Faktor: Jede Stufe verdoppelt die Helligkeit.', 'round(2**15/2**7.5)'),
  t(r'Du verdoppelst die Blendenzahl. Zeige, dass \(E\) bei gleicher Belichtungszeit immer um gleich viel zunimmt. Wie musst du die Belichtungszeit ändern, damit \(E\) gleich bleibt?',
    r'\(E\) nimmt um \(2\) zu; die Belichtungszeit vervierfachen.',
    r'Mit \(2k\) statt \(k\):\[ \log_2\!\left(\frac{(2k)^2}{t}\right) = \log_2\!\left(4 \cdot \frac{k^2}{t}\right) \]\[ = \log_2(4) + \log_2\!\left(\frac{k^2}{t}\right) = 2 + E \]'
    r'Die Zunahme \(2\) hängt weder von \(k\) noch von \(t\) ab.<br>\(E\) bleibt gleich, wenn der Bruch gleich bleibt. Der Zähler ist \(4\)-mal so gross, also muss auch der Nenner \(4\)-mal so gross werden:'
    r'\[ \frac{(2k)^2}{4t} = \frac{4k^2}{4t} = \frac{k^2}{t} \]', '(None, log(2, (2*k)**2/t) - log(2, k**2/t), gleich((2*k)**2/(4*t), k**2/t))', werte=dict(E='log(2, k**2/t)')),
 ]),

 dict(id='a7', kompetenz='1.3-1, 1.3-2', stufe='anwendung', niveau='anspruchsvoll', titel='Frequenzachse', rechner=True, lernen='p10',
  auftrag=r'Der Frequenzgang eines Lautsprechers wird über dieser Achse gezeichnet. Eine Frequenz \(f\) (in Hz) steht an der Stelle \(\lg(f)\). In der Originalgrösse ist es von \(10\,\text{Hz}\) bis \(100\,\text{Hz}\) genau \(3\,\text{cm}\).',
  bild=frequenzachse(), teile=[
  t(r'Lies die Frequenzen bei \(P\) und \(Q\) ab. \(P\) liegt genau in der Mitte zwischen \(100\,\text{Hz}\) und \(1\,\text{kHz}\). Gib \(P\) auf ganze Hertz an.', r'\(P\): \(316\,\text{Hz}\); \(Q\): \(4000\,\text{Hz}\)',
    r'\(P\) liegt in der Mitte zwischen \(\lg(100) = 2\) und \(\lg(1000) = 3\), also bei \(\lg(f) = 2.5\):\[ f = 10^{2.5} \approx 316 \][[10^(2.5)|316.227766]]<br>Es ist nicht \(550\,\text{Hz}\): Gleich weit entfernt heisst hier gleicher Faktor, nicht gleiche Differenz.<br>'
    r'\(Q\) steht beim dritten Teilstrich nach \(1\,\text{kHz}\). Die Teilstriche bedeuten \(2\), \(3\) und \(4\,\text{kHz}\), also ist \(f = 4000\,\text{Hz}\).', '(None, round(10**((lg(100) + lg(1000))/2)), None, 1000 + 3*1000)', werte=dict(f=['10**2.5', '4000'])),
  t(r'Wie weit liegen \(50\,\text{Hz}\) und \(20\,\text{kHz}\) in der Originalgrösse auseinander, auf eine Dezimale?', r'\(7.8\,\text{cm}\)',
    r'Der Abstand ist die Differenz der Logarithmen, je Einheit \(3\,\text{cm}\):\[ 3 \cdot \left(\lg(20\,000) - \lg(50)\right) = 3 \cdot \lg\!\left(\frac{20\,000}{50}\right) \]\[ = 3 \cdot \lg(400) \approx 7.8 \][[3×log(400)|7.806179974]]', '3*(lg(20000) - lg(50))'),
  t(r'Zeige allgemein: Genau in der Mitte zwischen den Frequenzen \(f_1\) und \(f_2\) steht die Frequenz \(\sqrt{f_1 \cdot f_2}\).', r'Die Mitte steht an der Stelle \(\lg\!\left(\sqrt{f_1 \cdot f_2}\right)\).',
    r'Die Mitte zwischen zwei Stellen ist ihr Mittelwert:\[ \frac{\lg(f_1) + \lg(f_2)}{2} = \frac{1}{2}\lg(f_1 \cdot f_2) \]\[ = \lg\!\left((f_1 \cdot f_2)^{\frac{1}{2}}\right) = \lg\!\left(\sqrt{f_1 \cdot f_2}\right) \]'
    r'An dieser Stelle steht die Frequenz \(\sqrt{f_1 \cdot f_2}\). Probe mit a): \(\sqrt{100 \cdot 1000} \approx 316\)', '(lg(f_1) + lg(f_2))/2'),
 ]),
]
