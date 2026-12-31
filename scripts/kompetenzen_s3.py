"""Kompetenzmatrix, Schwerpunktfach, Lerngebiet 3 Funktionen. Regeln: scripts/kompetenzen_daten.py."""
import math

from kompetenzen_bild import GITTER, KURVE, PUNKT, bild, figur, schrift, strecke, vieleck

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T3, L3 = 'schwerpunkt/s3-3-polynomfunktionen.html', 'leitprogramme/polynomfunktionen.html'
P3 = 'praesentationen/polynomfunktionen.html#thema='
S31 = 'schwerpunkt/s3-1-grundlagen.html'
L1, P1 = 'leitprogramme/funktionen-transformationen.html', 'praesentationen/funktionen-transformationen.html#thema='
T2A, T2B = 'schwerpunkt/s3-2a-potenzfunktionen.html', 'schwerpunkt/s3-2b-wurzelfunktionen.html'
L2, P2 = 'leitprogramme/potenz-wurzelfunktionen.html', 'praesentationen/potenz-wurzelfunktionen.html#thema='
T4A, T4B = 'schwerpunkt/s3-4a-exponentialfunktionen.html', 'schwerpunkt/s3-4b-logarithmusfunktionen.html'
L4, P4 = 'leitprogramme/exp-log-funktionen.html', 'praesentationen/exponential-logarithmusfunktionen.html#thema='
T5, L5 = 'schwerpunkt/s3-5-trigonometrische-funktionen.html', 'leitprogramme/trigonometrische-funktionen.html'
P5 = 'praesentationen/trigonometrische-funktionen.html#thema='
T6, L6 = 'schwerpunkt/s3-6-betragsfunktionen.html', 'leitprogramme/betragsfunktionen.html'
P6 = 'praesentationen/betragsfunktionen.html#thema='
S22B = 'schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html'
S22C = 'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html'
GRUEN, GRAU, PI = '#1f6b3a', '#777', math.pi


def graf(alt, fenster, kurven=(), punkte=(), farben=(), strich=(), namen=(), einheit=(22, 22), **rest):
    """bild() mit mehreren unterscheidbaren Kurven: farben je Kurve, strich (x1, y1, x2, y2) gestrichelte
    Geraden (Asymptoten, y = x), namen (x, y, Text, Farbe) Beschriftungen; alles in Koordinaten des Graphen."""
    x0, _, _, y1 = fenster
    svg = bild(alt, fenster, kurven, punkte, einheit=einheit, **rest)

    def p(x, y):
        return 12 + (x - x0) * einheit[0], 12 + (y1 - y) * einheit[1]
    alte = f'stroke="{KURVE}" stroke-width="2.4"'
    teile = svg.split(alte)
    farben = list(farben) + [KURVE] * (len(teile) - 1 - len(farben))
    svg = teile[0] + ''.join(f'stroke="{f}" stroke-width="2.4"' + t for f, t in zip(farben, teile[1:]))
    linien = ''.join(strecke(*p(a, b), *p(c, d), farbe=GRAU, dicke=1.5, art='5 4') for a, b, c, d in strich)
    svg = svg.replace('<g font-size="10"', linien + '<g font-size="10"', 1)
    return svg.replace('</svg>', ''.join(schrift(*p(x, y), t, farbe=f) for x, y, t, f in namen) + '</svg>')


def pi_achse(y=-0.42):
    """Beschriftung der x-Achse in Vielfachen von π für trigonometrische Graphen von −π bis π."""
    return [(k * PI / 2, y, t, '#444') for k, t in ((-2, '−π'), (-1, '−π/2'), (1, 'π/2'), (2, 'π'))]


def faelle(*zeilen):
    return r'\begin{cases} ' + r' \\ '.join(a + r' & \text{für } ' + b for a, b in zeilen) + r' \end{cases}'


TEIL = [
 dict(nr='3.1', titel='Grundlagen', seite=S31, kompetenzen=[

  # ── 3.1-1 Gleichung und Graph elementarer Funktionen ─────────
  dict(
   lernen=dict(
    praesentation=[('Grundfunktionen im Steckbrief', P1 + '2'), ('Vom Graphen zur Gleichung', P1 + '8')],
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 2', L1 + '#k2'), ('Kapitel 3', L1 + '#k3')],
    clips=[('Grundfunktionen-Galerie', CL + 's3-1-anim-galerie'),
           ('Transformation erkennen', CL + 's3-1-anim-a1-erkennen')],
    themenseite=[('Grundgraphen im Steckbrief', S31 + '#darstellungen'), ('Transformationen', S31 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-transformationen.html#k1'), ('Anwendungen', 'lernpfade/funktionen-transformationen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d', L1 + '#k1'), ('Aufgaben 3b und 3c im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', L1 + '#k1'), ('Zufallsübungen zu Kapitel 3', L1 + '#k3')],
   verknuepfen=[('Grundfunktionen-Galerie', S31 + '#anim-galerie'),
                ('Drei Winkelfunktionen im Vergleich', T5 + '#anim-vergleich')],
   stufen=[
    (r'Ich kann ähnliche Grundkurven an ihren Merkmalen unterscheiden.',
     r'Die Graphen von \(y = \sqrt{x}\) und \(y = \log_2 x\) sehen ähnlich aus: Beide gehen durch \((4 \mid 2)\) und steigen immer langsamer. Nenne drei Unterschiede, an denen du sie sicher auseinanderhältst.',
     r'<p>\(y = \sqrt{x}\) beginnt im Punkt \((0 \mid 0)\), ist auch bei \(0\) definiert und wird nie negativ.</p><p>\(y = \log_2 x\) hat keinen Startpunkt. Die Funktion ist nur für \(x \gt 0\) definiert, und die \(y\)-Achse ist Asymptote. Die Nullstelle liegt bei \(1\), links davon sind die Werte negativ.</p><p>Auch bei \(x = 1\) sieht man es sofort: \(\sqrt{1} = 1\), aber \(\log_2 1 = 0\).</p>'
     + graf('Wurzelkurve ab (0 | 0) durch (1 | 1) und Logarithmuskurve durch (1 | 0), beide durch (4 | 2)', (-1, 9, -3, 4), [(math.sqrt, 0, 9), (lambda x: math.log2(x), 0.1, 9)], [(0, 0), (1, 1), (1, 0), (4, 2)], farben=[KURVE, GRUEN], einheit=(27, 24), namen=[(2.1, 2.0, '√x', KURVE), (3.3, 0.5, 'log₂ x', GRUEN)])),
    (r'Ich kann Grundfunktionen am Graphen bestimmen und aus der Gleichung skizzieren.',
     r'Bestimme die Gleichungen der beiden Graphen A und B. Die markierten Punkte liegen auf Gitterpunkten. Skizziere danach \(y = \dfrac{3}{x}\): Gib zuerst Definitionsmenge, Asymptoten und vier Gitterpunkte an.'
     + graf('Graph A steigt durch (1 | 0), (3 | 1) und (9 | 2), Graph B fällt durch (−2 | 4), (−1 | 2) und (0 | 1)', (-3, 10, -2, 5), [(lambda x: math.log(x, 3), 0.1, 10), lambda x: 0.5 ** x], [(1, 0), (3, 1), (9, 2), (-2, 4), (-1, 2), (0, 1)], farben=[KURVE, GRUEN], namen=[(6, 2.1, 'A', KURVE), (-2.7, 3.7, 'B', GRUEN)]),
     r'<p><strong>A:</strong> Nullstelle \(1\), die \(y\)-Achse ist Asymptote: Das ist eine Logarithmuskurve \(y = \log_a x\). Bei \(x = a\) ist der Wert \(1\), also \(a = 3\).</p>\[ y = \log_3 x \]<p>Kontrolle: \(\log_3 9 = 2\) ✓</p><p><strong>B:</strong> Durch \((0 \mid 1)\), immer positiv: eine Exponentialkurve \(y = a^x\). Mit \((-1 \mid 2)\):</p>\[ a^{-1} = 2 \]\[ a = \frac{1}{2} \]\[ y = \left(\tfrac{1}{2}\right)^x \]<p>Kontrolle: \(\left(\frac{1}{2}\right)^{-2} = 4\) ✓</p><p><strong>Skizze:</strong> \(D = \mathbb{R} \setminus \{0\}\), beide Achsen sind Asymptoten. Gitterpunkte sind \((1 \mid 3)\), \((3 \mid 1)\), \((-1 \mid -3)\) und \((-3 \mid -1)\).</p>'
     + bild('Hyperbel mit zwei Ästen durch (1 | 3), (3 | 1), (−1 | −3) und (−3 | −1)', (-5, 5, -5, 5), [(lambda x: 3 / x, 0.5, 5), (lambda x: 3 / x, -5, -0.5)], [(1, 3), (3, 1), (-1, -3), (-3, -1)], einheit=(20, 20))),
    (r'Ich kann ein Profil aus Stücken elementarer Funktionen beschreiben.',
     r'Auf einem Spielplatz steigt man links über ein Netz hinauf und rutscht rechts hinunter (Gitter: 1 m). Im Modell gehört das linke Stück zu \(y = a^x\), das rechte zu \(y = \dfrac{c}{x}\). Bestimme beide Gleichungen mit ihrem Bereich. Zeige, dass die Stücke oben ohne Lücke zusammenpassen, und berechne die Höhe der Rutsche bei \(x = 5\).'
     + bild('Profil aus zwei Kurvenstücken: links steigend durch (0 | 1), (1 | 2) und (2 | 4), rechts fallend durch (4 | 2) bis (8 | 1)', (0, 9, -0.6, 5), [(lambda x: 2 ** x, 0, 2), (lambda x: 8 / x, 2, 8)], [(0, 1), (1, 2), (2, 4), (4, 2), (8, 1)], einheit=(28, 28)),
     r'<p><strong>Links:</strong> Der Punkt \((1 \mid 2)\) zeigt die Basis, denn \(a^1 = 2\).</p>\[ y = 2^x \quad (0 \leq x \leq 2) \]<p><strong>Rechts:</strong> Punkt \((4 \mid 2)\) einsetzen:</p>\[ 2 = \frac{c}{4} \]\[ c = 8 \]\[ y = \frac{8}{x} \quad (2 \leq x \leq 8) \]<p>Kontrolle: \(\frac{8}{8} = 1\) ✓</p><p>Oben, bei \(x = 2\), haben beide denselben Wert: \(2^2 = 4\) und \(\frac{8}{2} = 4\). Die Stücke treffen sich in \((2 \mid 4)\).</p><p>Höhe bei \(x = 5\):</p>\[ y = \frac{8}{5} = 1.6 \]<p>Die Rutsche ist dort \(1.6\;\text{m}\) hoch.</p>'),
   ]),

  # ── 3.1-2 Schnittpunkte ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Schnittpunkte zweier Graphen', P1 + '9')],
    leitprogramm=[('Kapitel 4', L1 + '#k4')],
    clips=[('Schnittstellen zerlegen die Achse', CL + 's3-1-anim-ungleichungen'),
           ('Drohnenflug: Höhe und Schnittstellen', CL + 's3-1-anim-drohnenflug')],
    themenseite=[('Schnittpunkte und Gleichungen', S31 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-transformationen.html#k2'), ('Anwendungen', 'lernpfade/funktionen-transformationen.html#anwendungen')],
   uebergang=[('Aufgaben 4a und 4d im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Steckbrieftrainer: Schnittpunkte', WZ + 'steckbrieftrainer.html#thema=schnitt'),
                   ('Parametertrainer: Parabel und Gerade', WZ + 'parametertrainer.html#thema=gerade'),
                   ('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Drohnenflug', S31 + '#anim-drohnenflug'),
                ('Exponentialgleichung als Schnittpunkt', S22B + '#anim-schnittpunkt')],
   verbindet=[('g2.2-2', 'Quadratische Gleichungen mit Parameter')],
   stufen=[
    (r'Ich kann erklären, was das Gleichsetzen mit den Graphen zu tun hat.',
     r'Mia sagt: «Zwei Parabeln schneiden sich immer in zwei Punkten, denn beim Gleichsetzen entsteht eine quadratische Gleichung.» Prüfe das an \(f(x) = x^2 + 1\) und \(g(x) = x^2 - 4x + 5\), danach an \(f\) und \(h(x) = x^2 - 4\). Erkläre beide Ergebnisse am Bild der Graphen.',
     r'<p>Mia irrt sich. Beim Gleichsetzen fällt hier \(x^2\) weg.</p><p><strong>\(f\) und \(g\):</strong></p>\[ x^2 + 1 = x^2 - 4x + 5 \]\[ 4x = 4 \]\[ x = 1 \]<p>Es gibt genau einen Schnittpunkt: \((1 \mid 2)\). Im Bild ist \(g(x) = (x - 2)^2 + 1\) dieselbe Parabel wie \(f\), nur um \(2\) nach rechts verschoben. Die beiden kreuzen sich genau in der Mitte.</p><p><strong>\(f\) und \(h\):</strong></p>\[ x^2 + 1 = x^2 - 4 \]\[ 1 = -4 \]<p>Das ist nie erfüllt, es gibt keinen Schnittpunkt. Der Graph von \(h\) liegt überall \(5\) Einheiten unter dem von \(f\).</p>'),
    (r'Ich kann Schnittpunkte am Graphen finden und mit einer Rechnung bestätigen.',
     r'Skizziere \(f(x) = \sqrt{2x + 6}\) und \(g(x) = x - 1\) in ein Koordinatensystem und lies den Schnittpunkt ab. Bestätige ihn mit einer Rechnung. Warum liefert die Rechnung eine zweite Zahl?',
     r'<p>\(f\) beginnt in \((-3 \mid 0)\) und geht durch \((-1 \mid 2)\) und \((5 \mid 4)\). \(g\) ist eine Gerade durch \((1 \mid 0)\). Ablesen: \(S(5 \mid 4)\).</p>'
     + graf('Wurzelkurve f ab (−3 | 0) und Gerade g schneiden sich in (5 | 4)', (-4, 7, -4, 6), [(lambda x: math.sqrt(max(0, 2 * x + 6)), -3, 7), lambda x: x - 1], [(-3, 0), (-1, 2), (5, 4)], farben=[KURVE, GRUEN], namen=[(1.6, 3.7, 'f', KURVE), (2.7, 1.0, 'g', GRUEN)])
     + r'<p><strong>Ansatz:</strong> \(f(x) = g(x)\)</p>\[ \sqrt{2x + 6} = x - 1 \]\[ 2x + 6 = x^2 - 2x + 1 \]\[ x^2 - 4x - 5 = 0 \]\[ (x - 5)(x + 1) = 0 \]<p>\(x = 5\): \(f(5) = 4\) und \(g(5) = 4\) ✓</p><p>\(x = -1\): \(f(-1) = 2\), aber \(g(-1) = -2\) ✗</p><p>\(-1\) ist eine Scheinlösung. Beim Quadrieren geht das Vorzeichen verloren: \(2\) und \(-2\) haben dasselbe Quadrat. Im Bild schneiden sich die Graphen dort nicht.</p>'),
    (r'Ich kann herausfinden, wie eine Gerade liegen muss, damit sie einen Graphen berührt.',
     r'Die Gerade \(y = -x + k\) wird parallel verschoben. Für welche Werte von \(k\) hat sie mit der Hyperbel \(y = \dfrac{9}{x}\) genau einen gemeinsamen Punkt, für welche keinen? Gib die Berührungspunkte an.',
     r'<p><strong>Ansatz:</strong> Gleichsetzen und die Lösungen zählen.</p>\[ -x + k = \frac{9}{x} \]\[ -x^2 + kx = 9 \]\[ x^2 - kx + 9 = 0 \]\[ D = k^2 - 36 \]<p>Genau ein gemeinsamer Punkt: \(D = 0\), also \(k = 6\) oder \(k = -6\). Die Lösung ist dann \(x = \frac{k}{2}\).</p><p>\(k = 6\): \(x = 3\), Berührungspunkt \((3 \mid 3)\). \(k = -6\): \(x = -3\), Berührungspunkt \((-3 \mid -3)\).</p><p>Keinen gemeinsamen Punkt gibt es für \(D \lt 0\), also für \(-6 \lt k \lt 6\). Dort verläuft die Gerade zwischen den beiden Ästen.</p>'
     + graf('Hyperbel mit zwei Ästen und zwei gestrichelte Geraden, die sie in (3 | 3) und (−3 | −3) berühren', (-8, 8, -8, 8), [(lambda x: 9 / x, 1.1, 8), (lambda x: 9 / x, -8, -1.1)], [(3, 3), (-3, -3)], einheit=(15, 15), text=(2, 2), strich=[(-2, 8, 8, -2), (-8, 2, 2, -8)], namen=[(6.4, 3.4, 'k = 6', GRAU), (-6.2, -4.2, 'k = −6', GRAU)])),
   ]),

  # ── 3.1-3 Gleichungen und Ungleichungen visualisieren ────────
  dict(
   lernen=dict(
    praesentation=[('Gleichung und Ungleichung am Graphen', P1 + '10')],
    leitprogramm=[('Kapitel 4', L1 + '#k4')],
    clips=[('Schnittstellen zerlegen die Achse', CL + 's3-1-anim-ungleichungen')],
    themenseite=[('Gleichungen und Ungleichungen', S31 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-transformationen.html#k3'), ('Anwendungen', 'lernpfade/funktionen-transformationen.html#anwendungen')],
   uebergang=[('Aufgaben 4b, 4c und 4e im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Ungleichungs-Labor', S31 + '#anim-ungleichungen'),
                ('Vorzeichentabelle', S22C + '#anim-vorzeichentabelle')],
   stufen=[
    (r'Ich kann am Bild zweier Graphen erklären, was Lösungen sind.',
     r'Luca schreibt zum Bild: «\(f(x) = g(x)\) hat die Lösungen \((-2 \mid 0)\) und \((1 \mid 3)\). \(f(x) \gt g(x)\) gilt für \(0 \lt y \lt 3\).» Was ist falsch? Gib beide Lösungsmengen richtig an.'
     + graf('Nach unten geöffnete Parabel f und steigende Gerade g, Schnittpunkte (−2 | 0) und (1 | 3)', (-4, 4, -3, 5), [lambda x: 4 - x * x, lambda x: x + 2], [(-2, 0), (1, 3)], farben=[KURVE, GRUEN], einheit=(26, 26), namen=[(1.95, 1.0, 'f', KURVE), (2.6, 4.0, 'g', GRUEN)]),
     r'<p>Luca gibt Punkte und \(y\)-Werte an. Gesucht sind aber die Zahlen, die man für \(x\) einsetzen kann, also Stellen auf der \(x\)-Achse.</p><p>Gleichung: Die Graphen schneiden sich an den Stellen \(-2\) und \(1\).</p>\[ L = \{-2;\, 1\} \]<p>Ungleichung: Gesucht sind alle Stellen, über denen \(f\) höher liegt als \(g\). Das ist zwischen den Schnittstellen der Fall.</p>\[ L = \,]{-}2;\, 1[ \]<p>Die Ränder gehören nicht dazu, dort sind die Werte gleich gross.</p>'),
    (r'Ich kann eine Ungleichung mit zwei Graphen darstellen und lösen.',
     r'Löse \(\sqrt{x} \geq \dfrac{1}{2}x\). Fasse dazu beide Seiten als Funktionen auf und skizziere ihre Graphen. Berechne die Schnittstellen und lies die Lösungsmenge ab.',
     r'<p><strong>Ansatz:</strong> \(f(x) = \sqrt{x}\) und \(g(x) = \frac{1}{2}x\). Gesucht sind alle Stellen, an denen \(f\) auf oder über \(g\) liegt.</p>'
     + graf('Wurzelkurve f und Gerade g schneiden sich in (0 | 0) und (4 | 2), dazwischen liegt f oben', (-1, 8, -1, 4), [(math.sqrt, 0, 8), lambda x: 0.5 * x], [(0, 0), (4, 2)], farben=[KURVE, GRUEN], einheit=(28, 28), namen=[(1.6, 1.75, 'f', KURVE), (6.4, 3.6, 'g', GRUEN)])
     + r'<p>Schnittstellen:</p>\[ \sqrt{x} = \tfrac{1}{2}x \]\[ x = \tfrac{1}{4}x^2 \]\[ x \cdot \left(\tfrac{1}{4}x - 1\right) = 0 \]<p>\(x = 0\) oder \(x = 4\), beide erfüllen die Gleichung ✓</p><p>Testwert \(1\): \(1 \geq 0.5\) stimmt. Testwert \(9\): \(3 \geq 4.5\) stimmt nicht. Links von \(0\) ist \(\sqrt{x}\) nicht definiert.</p>\[ L = [0;\, 4] \]'),
    (r'Ich kann eine Ungleichung aus einer Situation am Graphen deuten.',
     r'Für bedruckte T-Shirts verlangt ein Betrieb \(240\) CHF Einrichtung und \(6\) CHF pro Stück. Bei \(x\) Stück kostet ein T-Shirt also \(p(x) = \dfrac{240}{x} + 6\) CHF. Skizziere den Graphen. Was fragt die Ungleichung \(p(x) \leq 10\), und wie heisst die Antwort? Erkläre am Graphen, warum \(p(x) \leq 6\) keine Lösung hat.',
     r'<p>\(p(x) \leq 10\) fragt: Ab welcher Stückzahl kostet ein T-Shirt höchstens \(10\) CHF? Im Bild: Wo liegt die Kurve auf oder unter der Horizontalen \(y = 10\)?</p>'
     + graf('Fallende Hyperbel durch (30 | 14), (60 | 10) und (120 | 8), horizontale Gerade bei 10 und Asymptote bei 6', (-20, 140, -2, 20), [(lambda x: 240 / x + 6, 17, 140)], [(30, 14), (60, 10), (120, 8)], schritt=(20, 2), einheit=(1.65, 9), text=(1, 2), achsen=('x', 'p'), strich=[(0, 10, 140, 10), (0, 6, 140, 6)], namen=[(128, 10.6, 'y = 10', GRAU), (128, 4.4, 'y = 6', GRAU)])
     + r'<p>Schnittstelle:</p>\[ \frac{240}{x} + 6 = 10 \]\[ \frac{240}{x} = 4 \]\[ x = 60 \]<p>Rechts davon liegt die Kurve tiefer, zum Beispiel ist \(p(120) = 8\). Ab \(60\) Stück kostet ein T-Shirt höchstens \(10\) CHF.</p><p>Die Gerade \(y = 6\) ist Asymptote. Der Anteil \(\frac{240}{x}\) wird immer kleiner, bleibt aber positiv. Die Kurve liegt darum immer über \(6\), und \(p(x) \leq 6\) hat keine Lösung: \(L = \{\,\}\).</p>'),
   ]),

  # ── 3.1-4 Extremwertaufgaben ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Das grösste Fenster', P1 + '11'), ('Extremwert ohne Scheitel', P1 + '12')],
    leitprogramm=[('Kapitel 5', L1 + '#k5')],
    clips=[('Weide am Fluss', CL + 's3-1-anim-weide'),
           ('Extremwert mit der Tabelle', CL + 'g3-3-ti30x-scheitel-tabelle')],
    themenseite=[('Extremwertaufgaben: die Strategie', S31 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-transformationen.html#k4'), ('Anwendungen', 'lernpfade/funktionen-transformationen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5d im Leitprogramm', L1 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L1 + '#k5')],
   verknuepfen=[('Weide am Fluss', S31 + '#anim-weide'), ('Schachtel falten', T3 + '#anim-schachtel')],
   stufen=[
    (r'Ich kann Zielgrösse und Nebenbedingung unterscheiden und das passende Verfahren wählen.',
     r'Zwei Aufgaben zu Rechtecken mit den Seiten \(x\) und \(y\) (in cm):<br>(A) Der Umfang ist \(36\;\text{cm}\), die Fläche soll möglichst gross sein.<br>(B) Die Fläche ist \(36\;\text{cm}^2\), der Umfang soll möglichst klein sein.<br>Nenne je Zielgrösse und Nebenbedingung und stelle die Zielfunktion mit Definitionsmenge auf. Bei welcher Aufgabe hilft der Scheitel, bei welcher nicht?',
     r'<p><strong>(A)</strong> Zielgrösse ist die Fläche \(x \cdot y\), Nebenbedingung \(2x + 2y = 36\), also \(y = 18 - x\).</p>\[ A(x) = x \cdot (18 - x) \]\[ D = \,]0;\, 18[ \]<p>Diese Funktion ist quadratisch. Der Scheitel gibt das Maximum, bei \(x = 9\).</p><p><strong>(B)</strong> Zielgrösse ist der Umfang \(2x + 2y\), Nebenbedingung \(x \cdot y = 36\), also \(y = \frac{36}{x}\).</p>\[ U(x) = 2x + \frac{72}{x} \]\[ D = \,]0;\, \infty[ \]<p>Diese Funktion ist nicht quadratisch, es gibt keine Scheitelform. Das Minimum kreist man mit der Tabellenfunktion ein. Was in (A) Nebenbedingung ist, ist in (B) Zielgrösse.</p>'),
    (r'Ich kann eine Zielfunktion aufstellen und ihren Extremwert über den Scheitel bestimmen.',
     r'Aus \(120\;\text{cm}\) Draht entsteht das Kantenmodell eines Quaders mit quadratischem Boden (Bodenkante \(a\), Höhe \(h\)). Der ganze Draht wird gebraucht. Bei welchen Massen ist die Oberfläche des Quaders am grössten, und wie gross ist sie?',
     r'<p><strong>Ansatz:</strong> Zielgrösse ist die Oberfläche. Der Quader hat \(8\) Kanten der Länge \(a\) und \(4\) der Länge \(h\).</p>\[ O = 2a^2 + 4ah \]\[ 8a + 4h = 120 \]\[ h = 30 - 2a \]<p>Einsetzen:</p>\[ O(a) = 2a^2 + 4a(30 - 2a) \]\[ O(a) = -6a^2 + 120a \]<p>\(h\) muss positiv sein, also \(D = \,]0;\, 15[\). Scheitelform:</p>\[ O(a) = -6(a - 10)^2 + 600 \]<p>Der Scheitel bei \(a = 10\) liegt in \(D\), die Parabel ist nach unten geöffnet. Dazu gehört \(h = 30 - 20 = 10\).</p><p>Am grössten ist die Oberfläche beim Würfel mit \(10\;\text{cm}\) Kantenlänge, sie misst \(600\;\text{cm}^2\). Kontrolle: \(O(9) = O(11) = 594\) ✓</p>'),
    (r'Ich kann einen Extremwert finden, wenn die Zielfunktion nicht quadratisch ist.',
     r'Ein Haus \(H\) steht \(120\;\text{m}\) neben einer geraden Strasse, der Stromanschluss \(P\) liegt an der Strasse. \(F\) ist der Punkt der Strasse, der dem Haus am nächsten liegt. Das Kabel folgt der Strasse bis \(Q\) und führt dann gerade durchs Feld zum Haus. Annahme: Ein Meter kostet an der Strasse \(50\) CHF, im Feld \(130\) CHF. Für welches \(x\) wird das Kabel am billigsten, und was kostet es dann?'
     + figur('Strasse von P über Q nach F, zusammen 300 m. Das Haus H liegt 120 m vertikal über F. Die Strecke von Q bis F heisst x', 320, 164,
             strecke(12, 134, 312, 134, farbe=GITTER, dicke=9), strecke(20, 134, 290, 134, farbe='#444', dicke=1),
             strecke(290, 134, 290, 26, farbe=GRAU, dicke=1.4, art='5 4'), strecke(20, 134, 186, 134, dicke=3), strecke(186, 134, 290, 26, dicke=3),
             strecke(286, 126, 282, 126, farbe=GRAU, dicke=1) + strecke(282, 126, 282, 134, farbe=GRAU, dicke=1) + strecke(282, 126, 290, 126, farbe=GRAU, dicke=1),
             *[f'<circle cx="{x}" cy="{y}" r="4" fill="{PUNKT}"/>' for x, y in ((20, 134), (186, 134), (290, 134), (290, 26))],
             schrift(20, 122, 'P'), schrift(182, 122, 'Q'), schrift(303, 126, 'F'), schrift(290, 16, 'H'),
             schrift(238, 128, 'x', stil='font-style="italic"'), schrift(286, 84, '120 m', anker='end', groesse=11),
             strecke(20, 150, 290, 150, farbe='#444', dicke=1), strecke(20, 146, 20, 154, farbe='#444', dicke=1), strecke(290, 146, 290, 154, farbe='#444', dicke=1),
             schrift(155, 154, '300 m', groesse=11)),
     r'<p><strong>Ansatz:</strong> An der Strasse liegen \(300 - x\) Meter. Im Feld liegt die Hypotenuse des Dreiecks \(QFH\).</p>\[ \overline{QH} = \sqrt{x^2 + 120^2} \]\[ K(x) = 50(300 - x) + 130\sqrt{x^2 + 120^2} \]<p>\(D = [0;\, 300]\). Die Funktion ist nicht quadratisch, darum mit der Tabellenfunktion einkreisen.</p><p>Schrittweite \(50\): \(K(0) = 30\,600\), \(K(50) = 29\,400\), \(K(100) \approx 30\,307\). Danach steigen die Werte.</p><p>Schrittweite \(10\): \(K(40) \approx 29\,444\), \(K(60) \approx 29\,441\).</p><p>Schrittweite \(1\): \(K(49) \approx 29\,400.4\), \(K(51) \approx 29\,400.4\).</p><p>Am billigsten wird es auf den Meter genau bei \(x = 50\;\text{m}\). Das Kabel folgt der Strasse \(250\;\text{m}\) weit, führt \(130\;\text{m}\) durchs Feld und kostet \(29\,400\) CHF. Das sind \(1200\) CHF weniger als mit \(x = 0\).</p>'),
   ]),

  # ── 3.1-5 Funktionstransformationen ──────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Verschieben', P1 + '3'), ('Strecken und Spiegeln', P1 + '5'), ('Alles zusammen', P1 + '7')],
    leitprogramm=[('Kapitel 2', L1 + '#k2'), ('Kapitel 3', L1 + '#k3')],
    clips=[('Transformationen im Labor', CL + 's3-1-anim-transformationen')],
    themenseite=[('Ein Schema für alle Funktionen', S31 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-transformationen.html#k5'), ('Anwendungen', 'lernpfade/funktionen-transformationen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e', L1 + '#k2'), ('Aufgaben 3a bis 3e im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L1 + '#k2'), ('Zufallsübungen zu Kapitel 3', L1 + '#k3'),
                   ('Parabeltrainer: «Scheitelform» wählen', WZ + 'parabeltrainer.html')],
   verknuepfen=[('Transformations-Labor', S31 + '#anim-transformationen'),
                ('Sinus-Baukasten', T5 + '#anim-baukasten')],
   verbindet=[('g2.3-1', 'Lineare Gleichungssysteme lösen')],
   stufen=[
    (r'Ich kann begründen, ob die Reihenfolge zweier Transformationen eine Rolle spielt.',
     r'Der Graph von \(f(x) = x^2\) wird an der \(x\)-Achse gespiegelt und verschoben. Spielt es eine Rolle, was zuerst kommt? Untersuche das für eine Verschiebung um \(3\) nach oben und für eine um \(3\) nach rechts. Gib jeweils die Gleichungen an.',
     r'<p><strong>\(3\) nach oben:</strong> Zuerst spiegeln, dann schieben gibt \(y = -x^2 + 3\). Zuerst schieben, dann spiegeln gibt</p>\[ y = -(x^2 + 3) = -x^2 - 3 \]<p>Die Reihenfolge spielt eine Rolle: Die Scheitel liegen bei \((0 \mid 3)\) und \((0 \mid -3)\). Das Spiegeln an der \(x\)-Achse kehrt auch die Verschiebung nach oben um.</p><p><strong>\(3\) nach rechts:</strong> Beide Wege geben \(y = -(x - 3)^2\). Das Spiegeln ändert nur die \(y\)-Werte, das Schieben nach rechts nur die Stellen. Die beiden stören sich nicht.</p>'),
    (r'Ich kann eine Folge von Transformationen an Gleichung und Graph ausführen.',
     r'Der Graph von \(f(x) = x^3\) wird an der \(x\)-Achse gespiegelt, in \(y\)-Richtung mit dem Faktor \(\frac{1}{2}\) gestaucht und danach um \(1\) nach rechts und um \(4\) nach oben verschoben. Gib die Gleichung von \(g\) an. Wohin wandern \((0 \mid 0)\), \((2 \mid 8)\) und \((-2 \mid -8)\)? Skizziere den Graphen von \(g\).',
     r'<p><strong>Ansatz:</strong> \(g(x) = a \cdot f(x - u) + v\) mit \(a = -\frac{1}{2}\), \(u = 1\) und \(v = 4\).</p>\[ g(x) = -\tfrac{1}{2}(x - 1)^3 + 4 \]<p>Punkte: \(x\) wird um \(1\) grösser, \(y\) wird mit \(-\frac{1}{2}\) multipliziert und dann um \(4\) grösser.</p>\[ (0 \mid 0) \to (1 \mid 4) \]\[ (2 \mid 8) \to (3 \mid 0) \]\[ (-2 \mid -8) \to (-1 \mid 8) \]<p>Kontrolle: \(g(3) = -\frac{1}{2} \cdot 8 + 4 = 0\) ✓</p>'
     + bild('Fallende Kurve dritten Grades durch (−1 | 8), (1 | 4) und (3 | 0)', (-2, 4, -3, 10), [lambda x: -0.5 * (x - 1) ** 3 + 4], [(-1, 8), (1, 4), (3, 0)], einheit=(34, 17), text=(1, 2))),
    (r'Ich kann Parameter in einer Situation deuten, auch wenn ich nur den Verlauf kenne.',
     r'\(f(t)\) ist die Temperatur in Gewächshaus A (in °C, \(t\) in Stunden nach Mitternacht). Der tiefste Punkt des Graphen ist \((5 \mid 12)\), der höchste \((14 \mid 26)\).<br>(1) In Gewächshaus B gilt \(g(t) = f(t + 1) - 4\). Was heisst das, und wo liegt der höchste Punkt?<br>(2) In Gewächshaus C gilt \(h(t) = a \cdot f(t) + v\). Der tiefste Punkt ist \((5 \mid 15)\), der höchste \((14 \mid 22)\). Bestimme \(a\) und \(v\) und deute \(a\).',
     r'<p><strong>(1)</strong> \(t + 1\) verschiebt den Graphen um \(1\) nach links, \(-4\) verschiebt ihn um \(4\) nach unten. In B läuft alles eine Stunde früher ab, und es ist immer \(4\) Grad kühler. Der höchste Punkt ist \((13 \mid 22)\): am wärmsten ist es um 13 Uhr mit \(22\) °C.</p><p><strong>(2)</strong> Beide Punkte einsetzen:</p>\[ 26a + v = 22 \]\[ 12a + v = 15 \]<p>Subtrahieren:</p>\[ 14a = 7 \]\[ a = 0.5 \]\[ v = 22 - 13 = 9 \]<p>Also \(h(t) = 0.5 \cdot f(t) + 9\). Der Faktor \(0.5\) heisst: Die Temperatur schwankt in C nur halb so stark wie in A, um \(7\) statt um \(14\) Grad.</p>'),
   ]),
 ]),

 dict(nr='3.2', titel='Potenz- und Wurzelfunktionen', seite=T2A, kompetenzen=[

  # ── 3.2-1 Wurzelfunktion als Umkehrfunktion (3.2a und 3.2b) ──
  dict(
   lernen=dict(
    praesentation=[('Gerader oder ungerader Exponent', P2 + '1'), ('Koordinaten tauschen', P2 + '7'), ('Umkehrfunktion berechnen', P2 + '10')],
    leitprogramm=[('Kapitel 1', L2 + '#k1'), ('Kapitel 4', L2 + '#k4'), ('Kapitel 5', L2 + '#k5')],
    clips=[('Umkehren heisst spiegeln', CL + 's3-2-lp-umkehren'),
           ('Der Exponent formt den Graphen', CL + 's3-2-lp-exponent')],
    themenseite=[('Potenzfunktionen: Typen', T2A + '#typen'), ('Umkehrbarkeit', T2B + '#darstellungen'), ('Wurzelfunktionen', T2B + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/potenz-wurzelfunktionen.html#k1'), ('Anwendungen', 'lernpfade/potenz-wurzelfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e', L2 + '#k4'), ('Aufgaben 5a bis 5e im Leitprogramm', L2 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L2 + '#k4'), ('Zufallsübungen zu Kapitel 5', L2 + '#k5'),
                   ('Gesetzetrainer: rationale Exponenten', WZ + 'gesetzetrainer.html#bereich=rational')],
   verknuepfen=[('Spiegelung an y = x', T2B + '#anim-spiegelung'), ('Fadenpendel', T2B + '#anim-pendel')],
   stufen=[
    (r'Ich kann erklären, was die Umkehrfunktion mit der Potenzfunktion zu tun hat.',
     r'Anna meint: «Die Umkehrfunktion von \(f(x) = x^4\) mit \(x \geq 0\) ist \(x^{-4}\), denn \(f^{-1}\) heisst hoch minus eins.» Prüfe das mit \(x = 2\) und gib die richtige Umkehrfunktion an. Welche Punkte haben die Graphen von \(f\) und \(f^{-1}\) gemeinsam, und warum?',
     r'<p>\(f(2) = 16\). Die Umkehrfunktion muss also aus \(16\) wieder \(2\) machen. \(16^{-4}\) ist aber eine winzige Zahl, nämlich ein Kehrwert. Richtig ist die vierte Wurzel:</p>\[ f^{-1}(x) = \sqrt[4]{x} \]<p>Kontrolle: \(\sqrt[4]{16} = 2\) ✓</p><p>Beim Umkehren tauschen \(x\) und \(y\), der Graph wird an der Geraden \(y = x\) gespiegelt. Gemeinsam sind die Punkte, die auf dieser Geraden liegen: \(x^4 = x\) gilt für \(x = 0\) und \(x = 1\), also \((0 \mid 0)\) und \((1 \mid 1)\).</p>'),
    (r'Ich kann eine Umkehrfunktion berechnen und beide Graphen zeichnen.',
     r'Gegeben ist \(f(x) = \dfrac{1}{2}x^2 + 1\) mit \(x \geq 0\). Berechne die Umkehrfunktion und gib ihre Definitionsmenge an. Zeichne beide Graphen (je drei Gitterpunkte) und die Gerade \(y = x\).',
     r'<p><strong>Ansatz:</strong> Nach \(x\) auflösen, dann \(x\) und \(y\) tauschen.</p>\[ y = \tfrac{1}{2}x^2 + 1 \]\[ x^2 = 2y - 2 \]\[ x = \sqrt{2y - 2} \]<p>Nur die positive Wurzel zählt, weil \(x \geq 0\) ist. Tauschen:</p>\[ f^{-1}(x) = \sqrt{2x - 2} \]<p>Der Radikand darf nicht negativ sein: \(D = [1;\, \infty[\). Das ist die Wertemenge von \(f\).</p><p>Punkte von \(f\): \((0 \mid 1)\), \((2 \mid 3)\), \((4 \mid 9)\). Getauscht liegen auf \(f^{-1}\): \((1 \mid 0)\), \((3 \mid 2)\), \((9 \mid 4)\).</p>'
     + graf('Halbe Parabel f durch (0 | 1), (2 | 3) und (4 | 9), gespiegelt an y = x die Wurzelkurve durch (1 | 0), (3 | 2) und (9 | 4)', (-1, 10, -1, 10), [(lambda x: 0.5 * x * x + 1, 0, 4.24), (lambda x: math.sqrt(max(0, 2 * x - 2)), 1, 10)], [(0, 1), (2, 3), (4, 9), (1, 0), (3, 2), (9, 4)], farben=[KURVE, GRUEN], strich=[(-1, -1, 10, 10)], einheit=(24, 24), namen=[(2.6, 6.2, 'f', KURVE), (6.3, 2.4, 'f⁻¹', GRUEN), (7.4, 8.3, 'y = x', GRAU)])),
    (r'Ich kann die Umkehrfunktion in einer Situation deuten und damit argumentieren.',
     r'Ein Holzwürfel mit der Kantenlänge \(a\) (in cm) hat die Masse \(m = 0.5a^3\) (in g). Welche Frage beantwortet die Umkehrfunktion? Berechne sie und damit die Kantenlänge für \(500\;\text{g}\). Jemand sagt: «Für die achtfache Masse muss die Kante achtmal so lang sein.» Was stimmt, und wie sieht man das am Graphen der Umkehrfunktion?',
     r'<p>Die Umkehrfunktion beantwortet die Frage: Wie lang ist die Kante, wenn die Masse bekannt ist?</p><p><strong>Ansatz:</strong> Nach \(a\) auflösen. Die Buchstaben bleiben, weil sie für bestimmte Grössen stehen.</p>\[ a^3 = 2m \]\[ a(m) = \sqrt[3]{2m} \]\[ a(500) = \sqrt[3]{1000} = 10 \]<p>Der Würfel hat \(10\;\text{cm}\) Kantenlänge.</p><p>Achtfache Masse:</p>\[ \sqrt[3]{2 \cdot 8m} = 2 \cdot \sqrt[3]{2m} \]<p>Die Kante wird nur doppelt so lang. Zum Beispiel hat ein Würfel von \(4\;\text{g}\) eine Kante von \(2\;\text{cm}\), einer von \(32\;\text{g}\) eine Kante von \(4\;\text{cm}\). Der Graph ist eine Wurzelkurve, er steigt immer langsamer.</p>'
     + bild('Wurzelkurve durch (4 | 2), (32 | 4) und (108 | 6)', (0, 120, -0.7, 7), [(lambda m: (2 * m) ** (1 / 3), 0, 120)], [(4, 2), (32, 4), (108, 6)], schritt=(20, 1), einheit=(2.1, 22), achsen=('m', 'a'))),
   ]),
 ]),

 dict(nr='3.3', titel='Polynomfunktionen', seite=T3, kompetenzen=[

  # ── 3.3-1 Linearfaktoren und Nullstellen ─────────────────────
  dict(
   lernen=dict(
    praesentation=[('Linearfaktoren und Nullstellen', P3 + '3'), ('Mehrfache Nullstellen', P3 + '4')],
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2')],
    clips=[('Nullstellen zusammenlegen', CL + 's3-3-anim-linearfaktoren'),
           ('Die Vielfachheit ablesen', CL + 's3-3-anim-a2-vielfachheit')],
    themenseite=[('Linearfaktoren und Nullstellen', T3 + '#darstellungen'), ('Mehrfache Nullstellen', T3 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/polynomfunktionen.html#k1'), ('Anwendungen', 'lernpfade/polynomfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1b bis 1d', L3 + '#k1'), ('Aufgaben 2a bis 2d im Leitprogramm', L3 + '#k2')],
   automatisieren=[('Termtrainer: Ausklammern und Faktorisieren', WZ + 'termtrainer.html#thema=ausklammern,faktorisieren'),
                   ('Zufallsübungen zu Kapitel 2', L3 + '#k2')],
   verknuepfen=[('Linearfaktor-Baukasten', T3 + '#anim-linearfaktoren'),
                ('Vorzeichentabelle bei Ungleichungen', 'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html#anim-vorzeichentabelle')],
   stufen=[
    (r'Ich kann erklären, warum die Nullstellen in den Linearfaktoren stehen.',
     r'Jemand liest aus \(f(x) = 3\,(x + 5)(x - 2)^2\) die Nullstellen \(3\), \(5\) und \(-2\) ab. Was ist falsch, was ist richtig? Und was bedeutet das Quadrat für den Graphen?',
     r'<p>Ein Produkt ist null, wenn ein Faktor null ist. \((x + 5)\) wird null bei \(-5\), \((x - 2)^2\) bei \(2\). Die Vorzeichen waren also beide verkehrt. Der Faktor \(3\) wird nie null, er streckt nur in \(y\)-Richtung.</p><p>\(-5\) ist eine einfache Nullstelle: Der Graph schneidet die \(x\)-Achse. \(2\) ist doppelt: Der Graph berührt sie nur.</p>'),
    (r'Ich kann die Gleichung aus dem Graphen aufstellen, auch bei einer mehrfachen Nullstelle.',
     r'Der Graph gehört zu einer Polynomfunktion dritten Grades. Bestimme ihre Gleichung. Die markierten Punkte liegen auf Gitterpunkten.'
     + bild('Graph dritten Grades: berührt die x-Achse bei −2, geht durch (0 | 2) und schneidet die x-Achse bei 1', (-4, 2, -4, 5), [lambda x: -0.5 * (x + 2) ** 2 * (x - 1)], [(-2, 0), (0, 2), (1, 0)], einheit=(28, 22)),
     r'<p>Bei \(-2\) berührt der Graph die \(x\)-Achse (doppelt), bei \(1\) schneidet er sie (einfach).</p><p><strong>Ansatz:</strong> Linearfaktoren mit unbekanntem Faktor \(a\).</p>\[ f(x) = a\,(x + 2)^2 (x - 1) \]<p>\((0 \mid 2)\) einsetzen:</p>\[ 2 = a \cdot 2^2 \cdot (-1) \]\[ a = -0.5 \]\[ f(x) = -0.5\,(x + 2)^2 (x - 1) \]<p>Kontrolle: \(a \lt 0\), der Graph fällt nach rechts unten ✓</p>'),
    (r'Ich kann aus Eigenschaften des Graphen auf alle Linearfaktoren schliessen.',
     r'Eine Polynomfunktion vierten Grades ist achsensymmetrisch zur \(y\)-Achse, hat bei \(3\) eine doppelte Nullstelle und geht durch \((0 \mid -27)\). Bestimme ihre Gleichung und beschreibe den Graphen.',
     r'<p><strong>Ansatz:</strong> Wegen der Symmetrie ist auch \(-3\) eine doppelte Nullstelle. Damit sind alle vier Linearfaktoren bekannt.</p>\[ f(x) = a\,(x - 3)^2 (x + 3)^2 \]\[ -27 = a \cdot 9 \cdot 9 \]\[ a = -\frac{1}{3} \]\[ f(x) = -\frac{1}{3}(x - 3)^2 (x + 3)^2 \]<p>Beide Enden zeigen nach unten. Der Graph berührt die \(x\)-Achse bei \(-3\) und \(3\) von unten, dort sind Hochpunkte. Dazwischen liegt der Tiefpunkt \((0 \mid -27)\).</p>'),
   ]),

  # ── 3.3-2 Verlauf qualitativ ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Der höchste Term gewinnt', P3 + '2'), ('Zur Skizze', P3 + '5'), ('Symmetrie', P3 + '7')],
    leitprogramm=[('Kapitel 3', L3 + '#k3')],
    clips=[('Was die beiden Enden verraten', CL + 's3-3-anim-globalverlauf'),
           ('Von weitem zählt nur x³', CL + 's3-3-anim-leitterm-zoom')],
    themenseite=[('Verlauf qualitativ', T3 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/polynomfunktionen.html#k2'), ('Anwendungen', 'lernpfade/polynomfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d im Leitprogramm', L3 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L3 + '#k3')],
   verknuepfen=[('Leitterm-Zoom', T3 + '#anim-leitterm-zoom'),
                ('Grundfunktionen-Galerie', S31 + '#anim-galerie')],
   stufen=[
    (r'Ich kann aus Grad und Leitkoeffizient sagen, wohin die Enden des Graphen zeigen.',
     r'Beim Graphen A zeigen beide Enden nach unten, der Graph B läuft von links unten nach rechts oben. Welcher gehört zu \(f(x) = x^3 - 6x^2 + 4\), welcher zu \(g(x) = 5x - 2x^4\)? Warum genügt dafür ein einziger Summand?',
     r'<p>\(f\) gehört zu B: Grad 3 (ungerade), Leitkoeffizient \(1 \gt 0\). \(g\) gehört zu A: Grad 4 (gerade), Leitkoeffizient \(-2 \lt 0\). Er steht bei \(g\) nicht vorne, sondern bei der höchsten Potenz.</p><p>Für grosse \(|x|\) wächst die höchste Potenz viel stärker als alle anderen. Die übrigen Summanden spielen für die Enden keine Rolle mehr.</p>'),
    (r'Ich kann den Graphen aus der Produktform von Hand skizzieren.',
     r'Skizziere den Graphen von \(f(x) = -x\,(x - 2)(x + 2)^2\). Bestimme dafür den Verlauf der Enden, die Nullstellen mit ihrer Vielfachheit und je einen Funktionswert zwischen den Nullstellen.',
     r'<p>Grad 4, Leitkoeffizient \(-1\): Beide Enden zeigen nach unten.</p><p>Nullstellen: \(-2\) doppelt (berühren), \(0\) und \(2\) einfach (schneiden).</p><p>Zwischenwerte: \(f(-1) = -3\) und \(f(1) = 9\).</p>'
     + bild('Graph vierten Grades: berührt die x-Achse bei −2 von unten, schneidet sie bei 0 und 2, verläuft durch (−1 | −3) und (1 | 9)', (-3, 3, -8, 12), [lambda x: -x * (x - 2) * (x + 2) ** 2], [(-2, 0), (-1, -3), (0, 0), (1, 9), (2, 0)], schritt=(1, 2), einheit=(30, 9), text=(1, 2))),
    (r'Ich kann vom Aussehen des Graphen auf Grad und Leitkoeffizient schliessen.',
     r'Der Graph einer Polynomfunktion hat genau drei lokale Extremstellen, und beide Enden zeigen nach oben. Welchen Grad hat sie mindestens, und welches Vorzeichen hat der Leitkoeffizient? Gib ein Beispiel an, das keine Nullstelle hat.',
     r'<p>Bei Grad \(n\) gibt es höchstens \(n - 1\) lokale Extremstellen. Drei Extremstellen verlangen also mindestens Grad 4. Beide Enden oben passt dazu: gerader Grad, Leitkoeffizient positiv.</p><p><strong>Beispiel:</strong> \(f(x) = x^4 - 2x^2 + 2\). Mit der binomischen Formel sieht man, dass es keine Nullstelle gibt:</p>\[ f(x) = (x^2 - 1)^2 + 1 \geq 1 \]<p>Die Tiefpunkte liegen bei \((-1 \mid 1)\) und \((1 \mid 1)\), der Hochpunkt dazwischen bei \((0 \mid 2)\).</p>'),
   ]),

  # ── 3.3-3 ausgezeichnete Stellen ─────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Lokal oder global?', P3 + '8'), ('Extrempunkte mit der Tabelle', P3 + '9'), ('Polynomgleichungen', P3 + '10')],
    leitprogramm=[('Kapitel 4', L3 + '#k4'), ('Kapitel 5', L3 + '#k5')],
    clips=[('Nullstelle und Extrempunkt', CL + 's3-3-anim-ablesen'),
           ('Schachtel falten', CL + 's3-3-anim-schachtel')],
    themenseite=[('Linearfaktor abspalten', T3 + '#darstellungen'), ('Extremalstellen', T3 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/polynomfunktionen.html#k3'), ('Anwendungen', 'lernpfade/polynomfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4d', L3 + '#k4'), ('Aufgaben 5a bis 5d im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L3 + '#k4'),
                   ('Termtrainer: Ausklammern und Faktorisieren', WZ + 'termtrainer.html#thema=ausklammern,faktorisieren')],
   verknuepfen=[('Schachtel falten', T3 + '#anim-schachtel'),
                ('Weide am Fluss', S31 + '#anim-weide')],
   verbindet=[('s3.1-4', 'Extremwertaufgaben lösen')],
   stufen=[
    (r'Ich kann Nullstelle, Extremstelle und Extremwert unterscheiden.',
     r'Der Graph einer Polynomfunktion dritten Grades hat den Hochpunkt \(H(1 \mid 6)\) und den Tiefpunkt \(T(4 \mid 0)\). Gib die Extremstellen, das lokale Maximum und das lokale Minimum an. Was ist die Stelle \(4\) ausserdem? Ist \(6\) der grösste Funktionswert überhaupt?',
     r'<p>Extremstellen sind \(x\)-Werte: \(1\) und \(4\). Extremwerte sind \(y\)-Werte: Das lokale Maximum ist \(6\), das lokale Minimum \(0\).</p><p>\(4\) ist auch eine Nullstelle, und zwar eine doppelte: Der Graph berührt dort die \(x\)-Achse.</p><p>\(6\) ist nicht der grösste Wert. Nach dem Tiefpunkt steigt der Graph bei Grad 3 über alle Grenzen, es gibt kein globales Maximum.</p>'),
    (r'Ich kann Nullstellen berechnen und Extrempunkte mit der Wertetabelle des Rechners annähern.',
     r'Gegeben ist \(f(x) = x^3 + x^2 - 10x + 8\). Berechne alle Nullstellen. Bestimme danach den Hochpunkt und den Tiefpunkt mit der Tabellenfunktion des Rechners auf zwei Dezimalen.',
     r'<p><strong>Nullstellen:</strong> Raten liefert \(f(1) = 1 + 1 - 10 + 8 = 0\). Linearfaktor abspalten:</p>\[ f(x) = (x - 1)(x^2 + 2x - 8) \]\[ f(x) = (x - 1)(x + 4)(x - 2) \]<p>Die Nullstellen sind \(-4\), \(1\) und \(2\).</p><p><strong>Hochpunkt</strong> zwischen \(-4\) und \(1\): Mit Schrittweite \(0.1\) ist der Wert bei \(-2.2\) am grössten, mit Schrittweite \(0.01\) bei \(-2.19\). Also \(H(-2.19 \mid 24.19)\).</p><p><strong>Tiefpunkt</strong> zwischen \(1\) und \(2\): zuerst \(1.5\), dann \(1.52\). Also \(T(1.52 \mid -1.38)\).</p>'),
    (r'Ich kann eine Grösse als Polynomfunktion beschreiben und ihren grössten Wert finden.',
     r'Aus einem runden Stamm mit Durchmesser \(30\;\text{cm}\) wird ein Balken mit rechteckigem Querschnitt gesägt, Breite \(b\) und Höhe \(h\). Seine Tragfähigkeit ist proportional zu \(b \cdot h^2\). Bei welcher Breite trägt er am meisten?',
     r'<p><strong>Ansatz:</strong> Die Diagonale des Querschnitts ist der Durchmesser, also \(b^2 + h^2 = 30^2\). Damit lässt sich \(h^2\) ersetzen.</p>\[ W(b) = b \cdot (900 - b^2) \]\[ W(b) = -b^3 + 900b \]<p>Sinnvoll ist \(D = \,]0;\, 30[\), an beiden Rändern wird \(W\) null. Tabelle mit Schrittweite \(1\): \(W(16) = 10\,304\), \(W(17) = 10\,387\), \(W(18) = 10\,368\). Mit Schrittweite \(0.1\) liegt der grösste Wert bei \(b = 17.3\).</p>\[ h = \sqrt{900 - 17.3^2} \approx 24.5 \]<p>Am meisten trägt der Balken mit rund \(17.3\;\text{cm}\) Breite und \(24.5\;\text{cm}\) Höhe. Zum Vergleich: Ein quadratischer Balken aus demselben Stamm (\(b = h \approx 21.2\;\text{cm}\)) erreicht nur \(W \approx 9546\), rund \(8\,\%\) weniger.</p>'),
   ]),
 ]),

 dict(nr='3.4', titel='Exponential- und Logarithmusfunktionen', seite=T4A, kompetenzen=[

  # ── 3.4-1 Exponentialfunktionen grafisch darstellen ──────────
  dict(
   lernen=dict(
    praesentation=[('Basis und Verlauf', P4 + '2'), ('Verschieben und strecken', P4 + '7')],
    leitprogramm=[('Kapitel 1', L4 + '#k1')],
    clips=[('Die Exponentialfunktion', CL + 's3-4-lp-exponentialfunktion'),
           ('Kurvenfamilie zu verschiedenen Basen', CL + 's3-4a-anim-typen')],
    themenseite=[('Die drei Darstellungen', T4A + '#darstellungen'), ('Die Basis bestimmt den Verlauf', T4A + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/exponential-logarithmusfunktionen.html#k1'), ('Anwendungen', 'lernpfade/exponential-logarithmusfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', L4 + '#k1')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', L4 + '#k1'),
                   ('Gesetzetrainer: Potenzgesetze', WZ + 'gesetzetrainer.html#bereich=potenzen,rational')],
   verknuepfen=[('Kurven im Vergleich', T4A + '#anim-typen'), ('Verschobene Exponentialkurve', T4A + '#anim-verschiebung')],
   stufen=[
    (r'Ich kann Fehler in einer Skizze von \(y = a^x\) finden und erklären.',
     r'Lea trägt für \(y = 3^x\) die Punkte \((-1 \mid -3)\), \((0 \mid 0)\) und \((1 \mid 3)\) ein. Wie hat sie gerechnet? Welche Punkte sind falsch, und wie heissen sie richtig? Woran sieht man auch ohne Rechnung, dass \((-1 \mid -3)\) nicht stimmen kann?',
     r'<p>Lea hat \(3 \cdot x\) gerechnet statt \(3^x\). Ihre Punkte liegen auf einer Geraden.</p><p>\((1 \mid 3)\) ist nur zufällig richtig, weil \(3^1 = 3 \cdot 1\) ist. Falsch sind die anderen beiden:</p>\[ 3^0 = 1 \]\[ 3^{-1} = \tfrac{1}{3} \]<p>Richtig sind \((0 \mid 1)\) und \((-1 \mid \frac{1}{3})\).</p><p>\(3^x\) ist immer positiv. Der ganze Graph liegt über der \(x\)-Achse, ein Punkt mit \(y = -3\) ist unmöglich.</p>'),
    (r'Ich kann \(y = a^x\) mit wenigen Punkten und der Asymptote zeichnen.',
     r'Zeichne \(y = 2.5^x\) für \(-2 \leq x \leq 2\). Berechne dazu die Werte bei \(-1\), \(0\), \(1\) und \(2\) von Hand. Zeichne danach \(y = 0.4^x\) ins gleiche Bild, ohne neue Werte zu berechnen. Warum geht das?',
     r'<p>\(2.5^0 = 1\), \(2.5^1 = 2.5\), \(2.5^2 = 6.25\) und</p>\[ 2.5^{-1} = \frac{1}{2.5} = 0.4 \]<p>Links nähert sich die Kurve der \(x\)-Achse, ohne sie zu erreichen.</p><p>\(0.4\) ist der Kehrwert von \(2.5\), also ist \(0.4^x = 2.5^{-x}\). Der Graph ist das Spiegelbild an der \(y\)-Achse. Er geht durch \((-2 \mid 6.25)\), \((-1 \mid 2.5)\), \((0 \mid 1)\) und \((1 \mid 0.4)\).</p>'
     + graf('Steigende Kurve durch (−1 | 0.4), (0 | 1), (1 | 2.5) und (2 | 6.25), dazu ihr fallendes Spiegelbild an der y-Achse', (-2, 2, -1, 7), [lambda x: 2.5 ** x, lambda x: 0.4 ** x], [(-1, 0.4), (0, 1), (1, 2.5), (2, 6.25), (-2, 6.25), (-1, 2.5), (1, 0.4)], farben=[KURVE, GRUEN], einheit=(58, 28), namen=[(1.25, 4.7, '2.5ˣ', KURVE), (-1.2, 4.7, '0.4ˣ', GRUEN)])),
    (r'Ich kann aus einer Eigenschaft der Funktionswerte auf Graph und Basis schliessen.',
     r'Bei einer Exponentialfunktion \(y = a^x\) verdoppelt sich der Funktionswert immer, wenn \(x\) um \(3\) zunimmt. Gib die Punkte bei \(x = -3\), \(0\), \(3\) und \(6\) an und zeichne den Graphen. Bestimme die Basis \(a\) exakt.',
     r'<p><strong>Ansatz:</strong> Ein Punkt ist sicher, denn \(a^0 = 1\). Von \((0 \mid 1)\) aus nach rechts verdoppeln, nach links halbieren.</p>\[ (-3 \mid 0.5), \; (0 \mid 1) \]\[ (3 \mid 2), \; (6 \mid 4) \]'
     + bild('Langsam steigende Exponentialkurve durch (−3 | 0.5), (0 | 1), (3 | 2) und (6 | 4)', (-6, 7, -1, 5), [lambda x: 2 ** (x / 3)], [(-3, 0.5), (0, 1), (3, 2), (6, 4)], einheit=(21, 26))
     + r'<p>Der Punkt \((3 \mid 2)\) gibt die Basis:</p>\[ a^3 = 2 \]\[ a = \sqrt[3]{2} \]<p>Kontrolle bei \(x = 6\): \(a^6 = (a^3)^2 = 2^2 = 4\) ✓</p>'),
   ]),

  # ── 3.4-2 Wachstum, Zerfall, Sättigung ───────────────────────
  dict(
   lernen=dict(
    praesentation=[('Anfangswert und Wachstumsfaktor', P4 + '3'), ('Verdopplungszeit und Halbwertszeit', P4 + '4'), ('Beschränktes Wachstum', P4 + '8')],
    leitprogramm=[('Kapitel 2', L4 + '#k2'), ('Kapitel 4', L4 + '#k4')],
    clips=[('Wachstum und Zerfall', CL + 's3-4-lp-wachstum-zerfall'), ('Sättigung', CL + 's3-4-lp-saettigung')],
    themenseite=[('Bakterienkultur', T4A + '#einstieg'), ('Sättigungsprozesse', T4A + '#saettigung'), ('Zerfall und Alter', T4B + '#anim-radiokarbon')]),
   lernpfad=[('Lernpfad', 'lernpfade/exponential-logarithmusfunktionen.html#k2'), ('Anwendungen', 'lernpfade/exponential-logarithmusfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e', L4 + '#k2'), ('Aufgaben 4a bis 4d im Leitprogramm', L4 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L4 + '#k2'), ('Zufallsübungen zu Kapitel 4', L4 + '#k4')],
   verknuepfen=[('Algenteppich', S22B + '#anim-algenteppich'), ('Radiokarbon-Datierung', T4B + '#anim-radiokarbon')],
   stufen=[
    (r'Ich kann die Zahlen in einem Zerfallsmodell deuten.',
     r'Die Kapazität eines E-Bike-Akkus wird mit \(K(t) = 500 \cdot 0.9^t\) beschrieben (\(K\) in Wh, \(t\) in Jahren, Annahme). Was bedeuten \(500\) und \(0.9\)? Nina sagt: «Er verliert jedes Jahr \(10\,\%\), also ist er nach 10 Jahren leer.» Berechne \(K(1)\) und \(K(2)\) und erkläre damit, was nicht stimmt.',
     r'<p>\(500\) ist die Kapazität am Anfang, in Wh. \(0.9\) ist der Faktor pro Jahr: Es bleiben jeweils \(90\,\%\), der Akku verliert also \(10\,\%\) pro Jahr.</p>\[ K(1) = 500 \cdot 0.9 = 450 \]\[ K(2) = 450 \cdot 0.9 = 405 \]<p>Im ersten Jahr gehen \(50\;\text{Wh}\) verloren, im zweiten nur noch \(45\;\text{Wh}\). Die \(10\,\%\) beziehen sich immer auf den aktuellen Wert, nicht auf den Anfangswert. Der Verlust wird darum jedes Jahr kleiner, und \(500 \cdot 0.9^t\) wird nie null.</p>'),
    (r'Ich kann ein Wachstum modellieren, zeichnen und berechnen.',
     r'Ein Verein hat \(5\;\text{GB}\) Fotos gespeichert. Die Datenmenge verdoppelt sich alle \(4\) Monate. Stelle das Modell \(N(t)\) auf (\(t\) in Monaten) und zeichne den Graphen für das erste Jahr. Nach welcher Zeit sind es \(160\;\text{GB}\)?',
     r'<p><strong>Ansatz:</strong> Startwert mal \(2\) hoch Anzahl Verdopplungen. In \(t\) Monaten sind es \(\frac{t}{4}\) Verdopplungen.</p>\[ N(t) = 5 \cdot 2^{t/4} \]<p>Punkte: \((0 \mid 5)\), \((4 \mid 10)\), \((8 \mid 20)\), \((12 \mid 40)\).</p>'
     + bild('Exponentialkurve durch (0 | 5), (4 | 10), (8 | 20) und (12 | 40)', (-1, 13, -5, 45), [(lambda t: 5 * 2 ** (t / 4), 0, 12.6)], [(0, 5), (4, 10), (8, 20), (12, 40)], schritt=(1, 5), einheit=(20, 4.4), text=(2, 2), achsen=('t', 'N'))
     + r'<p>Gesucht ist \(t\) mit \(N(t) = 160\):</p>\[ 5 \cdot 2^{t/4} = 160 \]\[ 2^{t/4} = 32 = 2^5 \]\[ \frac{t}{4} = 5 \]\[ t = 20 \]<p>Nach \(20\) Monaten sind es \(160\;\text{GB}\).</p>'),
    (r'Ich kann eine Sättigung am Graphen erkennen, modellieren und damit rechnen.',
     r'Ein Kondensator wird an einer Quelle mit \(8\;\text{V}\) geladen. Das Bild zeigt seine Spannung \(U\) (in Volt, \(t\) in Sekunden). Stelle das Modell \(U(t)\) auf. Nach welcher Zeit fehlen noch \(0.5\;\text{V}\) bis zu den \(8\;\text{V}\)? Tim sagt: «Nach \(3\) Sekunden ist er halb voll, nach \(6\) Sekunden also ganz voll.» Was stimmt nicht?'
     + graf('Steigende, immer flachere Kurve durch (0 | 0), (3 | 4), (6 | 6) und (9 | 7), gestrichelt die Gerade bei 8', (0, 13, -0.7, 9), [(lambda t: 8 - 8 * 0.5 ** (t / 3), 0, 13)], [(0, 0), (3, 4), (6, 6), (9, 7)], strich=[(0, 8, 13, 8)], einheit=(21, 21), achsen=('t', 'U')),
     r'<p><strong>Ansatz:</strong> Nicht die Spannung, sondern ihr Abstand zu \(8\;\text{V}\) nimmt exponentiell ab. Aus dem Bild: Der Abstand ist \(8\), dann \(4\), \(2\), \(1\). Er halbiert sich alle \(3\) Sekunden.</p>\[ U(t) = 8 - 8 \cdot \left(\tfrac{1}{2}\right)^{t/3} \]<p>Der Abstand soll \(0.5\) sein:</p>\[ 8 \cdot \left(\tfrac{1}{2}\right)^{t/3} = 0.5 \]\[ \left(\tfrac{1}{2}\right)^{t/3} = \tfrac{1}{16} = \left(\tfrac{1}{2}\right)^4 \]\[ t = 12 \]<p>Nach \(12\) Sekunden fehlen noch \(0.5\;\text{V}\).</p><p>Tim rechnet, als stiege die Spannung gleichmässig. In den zweiten \(3\) Sekunden kommt aber nur die Hälfte des Rests dazu, also \(2\;\text{V}\). Nach \(6\) Sekunden sind es \(6\;\text{V}\). Die \(8\;\text{V}\) werden im Modell nie ganz erreicht.</p>'),
   ]),

  # ── 3.4-3 e-Funktion und Basiswechsel ────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Die Zahl e', P4 + '5'), ('e-Funktion und Basiswechsel', P4 + '6')],
    leitprogramm=[('Kapitel 3', L4 + '#k3')],
    clips=[('Die e-Funktion und der Basiswechsel', CL + 's3-4-lp-e-funktion'),
           ('Zinseszins in n Schritten', CL + 's3-4a-anim-e-grenzwert')],
    themenseite=[('e-Funktion und Basiswechsel', T4A + '#theorie'), ('ln-Funktion', T4B + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/exponential-logarithmusfunktionen.html#k3'), ('Anwendungen', 'lernpfade/exponential-logarithmusfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d im Leitprogramm', L4 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L4 + '#k3'),
                   ('Gesetzetrainer: Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen')],
   verknuepfen=[('Der Grenzwert, der e ergibt', T4A + '#anim-e-grenzwert'),
                ('Basiswechsel beim Logarithmus', 'schwerpunkt/s1-3-logarithmen.html#anim-basiswechsel')],
   verbindet=[('s3.4-2', 'Zerfallsprozesse')],
   stufen=[
    (r'Ich kann Terme mit der Basis \(e\) vergleichen und ihre Graphen unterscheiden.',
     r'Je zwei dieser vier Terme beschreiben dieselbe Funktion: \(e^{2x}\), \(e^{x + 2}\), \((e^2)^x\) und \(e^2 \cdot e^x\). Welche gehören zusammen, und warum? Wo schneiden die beiden Graphen die \(y\)-Achse, und wie entstehen sie aus dem Graphen von \(y = e^x\)?',
     r'<p>Mit den Potenzgesetzen:</p>\[ e^{2x} = (e^2)^x \]\[ e^{x + 2} = e^2 \cdot e^x \]<p>\(y = e^{2x}\) schneidet die \(y\)-Achse bei \(e^0 = 1\). Das ist ein Basiswechsel: eine Exponentialfunktion mit der Basis \(e^2 \approx 7.4\). Die Kurve von \(e^x\) wird in \(x\)-Richtung auf die Hälfte gestaucht.</p><p>\(y = e^{x + 2}\) schneidet die \(y\)-Achse bei \(e^2\). Die Basis bleibt \(e\). Die Kurve von \(e^x\) wird um \(2\) nach links verschoben, oder gleichwertig in \(y\)-Richtung mit dem Faktor \(e^2\) gestreckt.</p>'),
    (r'Ich kann die Basis wechseln und die e-Funktion skizzieren.',
     r'Schreibe \(f(x) = 27^x\) zur Basis \(3\), zur Basis \(9\) und zur Basis \(e\). Skizziere danach \(y = e^x\). Berechne dazu die Werte bei \(-1\), \(0\), \(1\) und \(2\) von Hand mit \(e \approx 2.7\).',
     r'<p><strong>Ansatz:</strong> \(27\) als Potenz der neuen Basis schreiben.</p><p>\(27 = 3^3\):</p>\[ 27^x = 3^{3x} \]<p>\(27 = 9^{1.5}\), denn \(9^1 \cdot 9^{0.5} = 9 \cdot 3\):</p>\[ 27^x = 9^{1.5x} \]<p>\(27 = e^{\ln 27}\):</p>\[ 27^x = e^{(\ln 27) \cdot x} \]<p>Werte für die Skizze: \(e^0 = 1\), \(e^1 \approx 2.7\), \(e^2 \approx 2.7^2 \approx 7.3\) und \(e^{-1} \approx \frac{1}{2.7} \approx 0.4\). Die \(x\)-Achse ist Asymptote.</p>'
     + bild('Graph der e-Funktion durch (−1 | 0.4), (0 | 1), (1 | 2.7) und (2 | 7.4)', (-3, 3, -1, 8), [math.exp], [(-1, math.exp(-1)), (0, 1), (1, math.e), (2, math.exp(2))], einheit=(38, 24))),
    (r'Ich kann mit einem Basiswechsel eine Formel lesbar machen.',
     r'In einer Formelsammlung steht für den Zerfall eines Stoffes \(m(t) = 80 \cdot e^{-\frac{\ln 2}{5} \cdot t}\) (\(m\) in mg, \(t\) in Stunden). Wechsle zur Basis \(2\) und dann zur Basis \(\frac{1}{2}\). Lies die Halbwertszeit ab, berechne \(m(15)\) ohne Rechner und skizziere den Verlauf.',
     r'<p><strong>Ansatz:</strong> \(e^{\ln 2} = 2\).</p>\[ e^{-\frac{\ln 2}{5} \cdot t} = \left(e^{\ln 2}\right)^{-t/5} = 2^{-t/5} \]\[ m(t) = 80 \cdot 2^{-t/5} \]\[ m(t) = 80 \cdot \left(\tfrac{1}{2}\right)^{t/5} \]<p>Jetzt sieht man: Alle \(5\) Stunden kommt ein Faktor \(\frac{1}{2}\) dazu. Die Halbwertszeit ist \(5\) Stunden.</p>\[ m(15) = 80 \cdot \left(\tfrac{1}{2}\right)^3 = 10 \]<p>Nach \(15\) Stunden sind noch \(10\;\text{mg}\) da.</p>'
     + bild('Fallende Exponentialkurve durch (0 | 80), (5 | 40), (10 | 20), (15 | 10) und (20 | 5)', (-5, 22, -10, 90), [(lambda t: 80 * 0.5 ** (t / 5), 0, 22)], [(0, 80), (5, 40), (10, 20), (15, 10), (20, 5)], schritt=(5, 10), einheit=(10, 2.2), text=(1, 2), achsen=('t', 'm'))),
   ]),

  # ── 3.4-4 Logarithmusfunktion als Umkehrfunktion ─────────────
  dict(
   lernen=dict(
    praesentation=[('Logarithmus als Umkehrfunktion', P4 + '10'), ('Eigenschaften', P4 + '11')],
    leitprogramm=[('Kapitel 5', L4 + '#k5')],
    clips=[('Die Logarithmusfunktion', CL + 's3-4-lp-logarithmusfunktion'),
           ('Spiegelung an y = x', CL + 's3-4b-anim-spiegelung')],
    themenseite=[('Umkehrfunktion', T4B + '#definition'), ('Eigenschaften', T4B + '#eigenschaften'), ('Schieben und Strecken', T4B + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/exponential-logarithmusfunktionen.html#k4'), ('Anwendungen', 'lernpfade/exponential-logarithmusfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5e im Leitprogramm', L4 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L4 + '#k5'),
                   ('Gesetzetrainer: Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen')],
   verknuepfen=[('Wartezeit bis zur Zielmenge', T4B + '#anim-wartezeit'), ('Die log-Leiter', T4B + '#anim-log-leiter')],
   stufen=[
    (r'Ich kann begründen, warum der Logarithmus die Exponentialfunktion umkehrt.',
     r'Sven behauptet: «Die Umkehrfunktion von \(2^x\) ist \(\sqrt{x}\). Ich habe es getestet: \(2^4 = 16\) und \(\sqrt{16} = 4\).» Widerlege ihn mit \(x = 3\). Welche Funktion kehrt \(2^x\) wirklich um, und welche Funktion kehrt \(\sqrt{x}\) um?',
     r'<p>\(2^3 = 8\), aber \(\sqrt{8}\) ist nicht \(3\), denn \(3^2 = 9\). Dass es bei \(4\) stimmt, ist Zufall: \(2^4\) und \(4^2\) sind beide \(16\).</p><p>Die Umkehrung von \(2^x\) sucht den Exponenten. Das macht der Logarithmus zur Basis \(2\):</p>\[ \log_2 8 = 3 \]\[ \log_2 16 = 4 \]<p>Die Wurzel sucht dagegen die Basis: \(\sqrt{x}\) gehört zu \(x^2\) mit \(x \geq 0\).</p>'),
    (r'Ich kann die Umkehrfunktion berechnen und beide Graphen zeichnen.',
     r'Gegeben ist \(f(x) = 2^{x + 1}\). Berechne die Umkehrfunktion. Gib ihre Definitionsmenge, ihre Asymptote und ihre Nullstelle an. Zeichne beide Graphen und die Gerade \(y = x\).',
     r'<p><strong>Ansatz:</strong> Nach \(x\) auflösen, dann \(x\) und \(y\) tauschen.</p>\[ y = 2^{x + 1} \]\[ \log_2 y = x + 1 \]\[ x = \log_2 y - 1 \]\[ f^{-1}(x) = \log_2 x - 1 \]<p>\(D = \mathbb{R}^+\), Asymptote ist die \(y\)-Achse (\(x = 0\)). Nullstelle:</p>\[ \log_2 x = 1 \]\[ x = 2 \]<p>Punkte von \(f\): \((-1 \mid 1)\), \((0 \mid 2)\), \((1 \mid 4)\). Getauscht liegen auf \(f^{-1}\): \((1 \mid -1)\), \((2 \mid 0)\), \((4 \mid 1)\).</p>'
     + graf('Exponentialkurve f durch (−1 | 1), (0 | 2) und (1 | 4), gespiegelt an y = x die Logarithmuskurve durch (1 | −1), (2 | 0) und (4 | 1)', (-4, 6, -4, 6), [lambda x: 2 ** (x + 1), (lambda x: math.log2(x) - 1, 0.1, 6)], [(-1, 1), (0, 2), (1, 4), (1, -1), (2, 0), (4, 1)], farben=[KURVE, GRUEN], strich=[(-4, -4, 6, 6)], einheit=(24, 24), namen=[(1.7, 4.9, 'f', KURVE), (5.2, 0.75, 'f⁻¹', GRUEN), (3.7, 4.7, 'y = x', GRAU)])),
    (r'Ich kann den Logarithmus als Umkehrfunktion in einer Situation einsetzen.',
     r'Bei einem K.-o.-Turnier scheidet in jeder Runde die Hälfte der Teams aus. Für \(T = 2^n\) Teams braucht es \(n\) Runden.<br>(1) Schreibe \(n\) als Funktion von \(T\) und skizziere den Graphen für \(1 \leq T \leq 16\).<br>(2) Es kommen achtmal so viele Teams. Wie viele Runden braucht es zusätzlich?<br>(3) Zwischen welchen ganzen Zahlen liegt \(\log_2 1000\)? Was heisst das für \(1000\) Teams, wenn in der ersten Runde einige spielfrei haben dürfen?',
     r'<p><strong>(1)</strong> Umkehren heisst, nach dem Exponenten zu fragen:</p>\[ n(T) = \log_2 T \]<p>Punkte: \((1 \mid 0)\), \((2 \mid 1)\), \((4 \mid 2)\), \((8 \mid 3)\), \((16 \mid 4)\). Nur diese Punkte gehören zu einem Turnier ohne spielfreie Teams.</p>'
     + bild('Logarithmuskurve durch (1 | 0), (2 | 1), (4 | 2), (8 | 3) und (16 | 4)', (0, 17, -0.6, 5), [(lambda x: math.log2(x), 1, 17)], [(1, 0), (2, 1), (4, 2), (8, 3), (16, 4)], einheit=(16, 24), text=(2, 1), achsen=('T', 'n'))
     + r'<p><strong>(2)</strong> \(8 = 2^3\), also</p>\[ \log_2 (8T) = \log_2 T + 3 \]<p>Es braucht nur \(3\) Runden mehr, egal wie viele Teams es vorher waren.</p><p><strong>(3)</strong> \(2^9 = 512\) und \(2^{10} = 1024\), also liegt \(\log_2 1000\) zwischen \(9\) und \(10\). Neun Runden reichen nur für \(512\) Teams. Es braucht \(10\) Runden, und in der ersten haben \(1024 - 1000 = 24\) Teams spielfrei.</p>'),
   ]),
 ]),

 dict(nr='3.5', titel='Trigonometrische Funktionen', seite=T5, kompetenzen=[

  # ── 3.5-1 Verlauf, Periodizität, Symmetrien ──────────────────
  dict(
   lernen=dict(
    praesentation=[('Vom Einheitskreis zur Sinuskurve', P5 + '1'), ('Tangens', P5 + '3'), ('Symmetrien', P5 + '6')],
    leitprogramm=[('Kapitel 1', L5 + '#k1'), ('Kapitel 2', L5 + '#k2'), ('Kapitel 3', L5 + '#k3')],
    clips=[('Vom Einheitskreis zur Kurve', CL + 's3-5-lp-kreis-kurve'), ('Periode und Symmetrie', CL + 's3-5-lp-periode-symmetrie')],
    themenseite=[('Die drei Graphen', T5 + '#darstellungen'), ('Periodizität und Symmetrien', T5 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/trigonometrische-funktionen.html#k1'), ('Anwendungen', 'lernpfade/trigonometrische-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e', L5 + '#k1'), ('2a bis 2e', L5 + '#k2'), ('3a bis 3e im Leitprogramm', L5 + '#k3')],
   automatisieren=[('Einheitskreistrainer: Werte, Symmetrien', WZ + 'einheitskreistrainer.html#teil=werte,symmetrie'),
                   ('Zufallsübungen zu Kapitel 2', L5 + '#k2'), ('Zufallsübungen zu Kapitel 3', L5 + '#k3')],
   verknuepfen=[('Zeiger und Schwingung', T5 + '#anim-zeiger'),
                ('Vom Kreispunkt zur Kurve', 'grundlagen/g5-4-einheitskreis.html#anim-abwickler')],
   verbindet=[('g5.5-1', 'Trigonometrische Gleichungen lösen')],
   stufen=[
    (r'Ich kann Eigenschaften der Winkelfunktionen am Einheitskreis begründen.',
     r'Richtig oder falsch? Begründe am Einheitskreis, ohne Rechner (\(x\) im Bogenmass).<br>(1) \(\sin 4\) ist negativ.<br>(2) \(\cos(-2)\) und \(\cos 2\) sind gleich gross.<br>(3) Der Tangens hat wie Sinus und Cosinus die Periodenlänge \(2\pi\).<br>(4) Es gibt ein \(x\) mit \(\sin x = 1.2\).',
     r'<p>(1) Richtig. \(4\) liegt zwischen \(\pi \approx 3.14\) und \(\frac{3\pi}{2} \approx 4.71\), also im dritten Quadranten. Der Punkt \(P\) liegt unter der horizontalen Achse.</p><p>(2) Richtig. Die Punkte zu \(2\) und \(-2\) sind Spiegelbilder an der horizontalen Achse. Ihre \(x\)-Koordinate ist gleich.</p><p>(3) Falsch. Nach einer halben Umdrehung wechseln Sinus und Cosinus beide das Vorzeichen, der Quotient bleibt gleich. Die Periodenlänge ist \(\pi\).</p><p>(4) Falsch. \(\sin x\) ist die Höhe eines Punktes auf einem Kreis mit Radius \(1\), sie liegt zwischen \(-1\) und \(1\).</p>'),
    (r'Ich kann die drei Graphen skizzieren und ihre Eigenschaften angeben.',
     r'Skizziere \(y = \sin x\), \(y = \cos x\) und \(y = \tan x\) für \(-\pi \leq x \leq \pi\). Gib zu jeder Kurve die Nullstellen in diesem Bereich und die Symmetrie an. An welchen Stellen ist \(\sin x = \cos x\), und welchen Wert hat dort der Tangens?',
     r'<p><strong>Sinus:</strong> Nullstellen \(-\pi\), \(0\), \(\pi\), punktsymmetrisch zum Ursprung. <strong>Cosinus:</strong> Nullstellen \(-\frac{\pi}{2}\) und \(\frac{\pi}{2}\), achsensymmetrisch zur \(y\)-Achse.</p>'
     + graf('Sinuskurve und Cosinuskurve von −π bis π, sie schneiden sich bei −3π/4 und bei π/4', (-PI, PI, -1.25, 1.25), [math.sin, math.cos], [(PI / 4, math.sqrt(0.5)), (-3 * PI / 4, -math.sqrt(0.5))], farben=[KURVE, GRUEN], schritt=(PI / 2, 0.5), einheit=(42, 52), text=(99, 2), namen=pi_achse(-0.24) + [(2.15, 1.0, 'sin x', KURVE), (-1.12, 1.05, 'cos x', GRUEN)])
     + r'<p><strong>Tangens:</strong> Nullstellen \(-\pi\), \(0\), \(\pi\), punktsymmetrisch zum Ursprung, Pole bei \(-\frac{\pi}{2}\) und \(\frac{\pi}{2}\).</p>'
     + graf('Tangenskurve in drei Stücken mit Polgeraden bei −π/2 und π/2, durch (−3π/4 | 1) und (π/4 | 1)', (-PI, PI, -3, 3), [(math.tan, -PI, -PI / 2 - 0.3), (math.tan, -PI / 2 + 0.3, PI / 2 - 0.3), (math.tan, PI / 2 + 0.3, PI)], [(PI / 4, 1), (-3 * PI / 4, 1)], schritt=(PI / 2, 1), einheit=(42, 24), text=(99, 1), strich=[(-PI / 2, -3, -PI / 2, 3), (PI / 2, -3, PI / 2, 3)], namen=pi_achse(-0.52))
     + r'<p>Sinus und Cosinus sind gleich, wo ihre Graphen sich schneiden:</p>\[ x = \tfrac{\pi}{4}, \quad x = -\tfrac{3\pi}{4} \]<p>Dort ist der Quotient \(\tan x = \frac{\sin x}{\cos x} = 1\).</p>'),
    (r'Ich kann Periode und Symmetrie in einer Situation nutzen.',
     r'Eine Velokurbel ist \(17\;\text{cm}\) lang, ihre Achse liegt \(28\;\text{cm}\) über dem Boden. Sie dreht sich einmal pro Sekunde. Das rechte Pedal hat die Höhe \(h(t) = 28 + 17\cos(2\pi t)\) (in cm, \(t\) in s).<br>(1) Das linke Pedal steht immer genau gegenüber. Gib seine Höhe \(k(t)\) an und zeige, dass beide Höhen zusammen immer gleich viel ergeben.<br>(2) Wie lange ist das rechte Pedal in jeder Umdrehung höher als \(40\;\text{cm}\)? (mit Rechner)',
     r'<p><strong>(1)</strong> Gegenüber heisst: eine halbe Umdrehung weiter, der Winkel ist um \(\pi\) grösser. Am Einheitskreis gilt \(\cos(x + \pi) = -\cos x\).</p>\[ k(t) = 28 + 17\cos(2\pi t + \pi) \]\[ k(t) = 28 - 17\cos(2\pi t) \]\[ h(t) + k(t) = 56 \]<p>Die Summe ist immer \(56\;\text{cm}\), das Doppelte der Achshöhe.</p><p><strong>(2) Ansatz:</strong> Grenzfall \(h(t) = 40\), Rechner im Bogenmass.</p>\[ \cos(2\pi t) = \tfrac{12}{17} \]\[ 2\pi t \approx 0.787 \]\[ t \approx 0.125 \]<p>Bei \(t = 0\) ist das Pedal ganz oben. Der Graph ist achsensymmetrisch, also ist es schon \(0.125\;\text{s}\) vorher höher als \(40\;\text{cm}\). Das sind zusammen rund \(0.25\;\text{s}\). Weil die Periode \(1\;\text{s}\) beträgt, wiederholt sich das in jeder Umdrehung.</p>'),
   ]),
 ]),

 dict(nr='3.6', titel='Betragsfunktionen', seite=T6, ergaenzung=True, kompetenzen=[

  # ── 3.6-1 y = |x| ────────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Abstand von null', P6 + '1'), ('Ein V mit Knick', P6 + '3')],
    leitprogramm=[('Kapitel 1', L6 + '#k1')],
    clips=[('Die Betragsfunktion', CL + 's3-6-lp-betragsfunktion'), ('Abstand zum Bahnhof', CL + 's3-6-anim-abstand')],
    themenseite=[('Einstieg', T6 + '#einstieg'), ('Definition', T6 + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/betragsfunktionen.html#k1'), ('Anwendungen', 'lernpfade/betragsfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1f im Leitprogramm', L6 + '#k1')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', L6 + '#k1')],
   verknuepfen=[('Abstand zum Bahnhof', T6 + '#anim-abstand'), ('Betrags-Explorer', S22C + '#anim-betrags-explorer')],
   stufen=[
    (r'Ich kann begründen, welche Aussagen über den Betrag für alle Zahlen gelten.',
     r'Welche Aussagen stimmen für jede Zahl \(x\)? Teste mit \(x = 5\) und \(x = -5\) und begründe.<br>(1) \(|x| = x\)<br>(2) \(|x| = \sqrt{x^2}\)<br>(3) \(|-x| = x\)<br>(4) Für \(x \lt 0\) ist \(|x| = -x\).',
     r'<p>(1) Falsch. Für \(x = -5\) ist \(|x| = 5\), nicht \(-5\).</p><p>(2) Richtig. \(\sqrt{5^2} = 5\) und \(\sqrt{(-5)^2} = \sqrt{25} = 5\). Quadrieren macht die Zahl positiv, die Wurzel ist nie negativ.</p><p>(3) Falsch. Für \(x = -5\) ist \(|-x| = |5| = 5\), aber \(x = -5\). Richtig ist \(|-x| = |x|\).</p><p>(4) Richtig. \(-(-5) = 5\). Das Minus dreht das Vorzeichen um: Für negative \(x\) ist \(-x\) positiv.</p>'),
    (r'Ich kann \(|x|\) abschnittsweise definieren und den Graphen skizzieren.',
     r'Schreibe \(f(x) = |x|\) abschnittsweise auf und skizziere den Graphen für \(-5 \leq x \leq 5\). Welche Steigung hat jeder Ast? An welchen Stellen hat der Graph die Höhe \(3.5\)?',
     '\\[ f(x) = ' + faelle(('x', r'x \geq 0'), ('-x', r'x \lt 0')) + ' \\]'
     + r'<p>Der rechte Ast ist die Gerade \(y = x\) mit Steigung \(1\), der linke die Gerade \(y = -x\) mit Steigung \(-1\). Sie treffen sich im Knick \((0 \mid 0)\).</p>'
     + bild('V-förmiger Graph mit Knick (0 | 0) durch (−3.5 | 3.5) und (3.5 | 3.5)', (-5, 5, -1, 5), [abs], [(-3.5, 3.5), (0, 0), (3.5, 3.5)], einheit=(24, 24))
     + r'<p>Die Höhe \(3.5\) gibt es bei \(x = 3.5\) und bei \(x = -3.5\), denn beide Zahlen haben den Abstand \(3.5\) von null.</p>'),
    (r'Ich kann mit \(|x|\) neue abschnittsweise Funktionen bauen.',
     r'Ein Gleichrichter macht aus der Eingangsspannung \(x\) die Ausgangsspannung \(y\) (ideales Modell, in Volt). Typ A lässt positive Spannungen durch und macht aus negativen \(0\). Typ B klappt negative Spannungen ins Positive.<br>(1) Gib für Typ B die Gleichung an.<br>(2) Zeige mit der abschnittsweisen Form von \(|x|\), dass \(y = \dfrac{x + |x|}{2}\) den Typ A beschreibt, und skizziere den Graphen.',
     r'<p><strong>(1)</strong> \(y = |x|\): Positive Werte bleiben, negative wechseln das Vorzeichen.</p><p><strong>(2)</strong> Für \(x \geq 0\) ist \(|x| = x\):</p>\[ y = \frac{x + x}{2} = x \]<p>Für \(x \lt 0\) ist \(|x| = -x\):</p>\[ y = \frac{x + (-x)}{2} = 0 \]<p>Positive Spannungen bleiben also gleich, negative werden \(0\) ✓</p>'
     + graf('Graph auf der x-Achse für negative x, ab (0 | 0) Gerade mit Steigung 1', (-5, 5, -1, 5), [lambda x: (x + abs(x)) / 2], [(0, 0), (3, 3)], einheit=(24, 24))),
   ]),

  # ── 3.6-2 y = a|x − u| + v ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Das V verschieben und strecken', P6 + '4')],
    leitprogramm=[('Kapitel 2', L6 + '#k2')],
    clips=[('Das V verschieben und strecken', CL + 's3-6-lp-verschieben'), ('Knick und Steigung ablesen', CL + 's3-6-anim-v-labor')],
    themenseite=[('Das V verschieben und strecken', T6 + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/betragsfunktionen.html#k2'), ('Anwendungen', 'lernpfade/betragsfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L6 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L6 + '#k2')],
   verknuepfen=[('V-Labor', T6 + '#anim-v-labor'), ('Transformations-Labor', S31 + '#anim-transformationen')],
   verbindet=[('s3.6-5', 'Betragsungleichungen')],
   stufen=[
    (r'Ich kann erklären, was \(a\), \(u\) und \(v\) bewirken.',
     r'Vergleiche die Graphen von \(f(x) = 2|x - 3| - 4\) und \(g(x) = 2(x - 3)^2 - 4\). Was haben sie gemeinsam? Gehe vom tiefsten Punkt aus um \(1\) und um \(2\) nach rechts: Was bewirkt der Faktor \(2\) bei \(f\), was bei \(g\)?',
     r'<p>Gemeinsam: Der tiefste Punkt ist \((3 \mid -4)\), also \((u \mid v)\). Die Symmetrieachse ist \(x = 3\), beide öffnen sich nach oben. Bei \(f\) ist der Punkt ein Knick, bei \(g\) ein Scheitel.</p><p>Um \(1\) nach rechts steigen beide um \(2\). Um \(2\) nach rechts steigt \(f\) um \(2 \cdot 2 = 4\), \(g\) aber um \(2 \cdot 2^2 = 8\).</p><p>Bei \(f\) ist \(a = 2\) die Steigung des rechten Astes, sie bleibt überall gleich (links ist sie \(-2\)). Bei \(g\) wird die Kurve immer steiler, der Faktor \(2\) verdoppelt hier die Werte der Normalparabel.</p>'),
    (r'Ich kann den Graphen aus den Parametern skizzieren, ohne Wertetabelle.',
     r'Skizziere \(y = -1.5\,|x - 2| + 3\). Gib dazu den Knickpunkt, die Öffnung und die Steigungen der Äste an und berechne die Nullstellen.',
     r'<p>Knickpunkt \((2 \mid 3)\). Wegen \(a \lt 0\) ist der Graph nach unten geöffnet, ein Dach. Der linke Ast steigt mit \(1.5\), der rechte fällt mit \(-1.5\).</p><p>Nullstellen:</p>\[ -1.5\,|x - 2| + 3 = 0 \]\[ |x - 2| = 2 \]<p>\(x = 0\) oder \(x = 4\).</p>'
     + bild('Dachförmiger Graph mit Spitze (2 | 3) durch (0 | 0), (4 | 0), (−2 | −3) und (6 | −3)', (-3, 7, -4, 4), [lambda x: -1.5 * abs(x - 2) + 3], [(2, 3), (0, 0), (4, 0), (-2, -3), (6, -3)], einheit=(24, 24))),
    (r'Ich kann eine Form mit einer Betragsfunktion beschreiben und damit rechnen.',
     r'Das Bild zeigt den Querschnitt eines Hauses mit Satteldach. Beschreibe das Dach mit \(y = a\,|x - u| + v\); der Ursprung liegt unten in der linken Hausecke. Was bedeutet \(a\) am Haus? Auf \(5\;\text{m}\) Höhe liegt der Boden des Dachgeschosses. Auf welcher Breite ist das Dach mindestens \(2\;\text{m}\) über diesem Boden?'
     + figur('Hausquerschnitt: 10 m breit, Wände 5 m hoch, First in der Mitte auf 9 m Höhe', 300, 232,
             strecke(20, 202, 280, 202, farbe='#444', dicke=1.4), vieleck([(50, 202), (50, 102), (150, 22), (250, 102), (250, 202)], fuellung='#f4f1ea'),
             strecke(50, 102, 250, 102, farbe=GRAU, dicke=1.4, art='5 4'), strecke(150, 202, 150, 22, farbe=PUNKT, dicke=1.2, art='3 3'),
             schrift(44, 156, '5 m', anker='end', groesse=11), schrift(156, 156, '9 m', anker='start', groesse=11, farbe=PUNKT),
             strecke(50, 212, 250, 212, farbe='#444', dicke=1), strecke(50, 208, 50, 216, farbe='#444', dicke=1), strecke(250, 208, 250, 216, farbe='#444', dicke=1),
             schrift(150, 226, '10 m', groesse=11), schrift(46, 199, '0', anker='end', groesse=11)),
     r'<p><strong>Ansatz:</strong> Der First ist der Knickpunkt, also \(u = 5\) und \(v = 9\). Die linke Dachkante beginnt bei \((0 \mid 5)\):</p>\[ 5 = a \cdot |0 - 5| + 9 \]\[ a = -0.8 \]\[ y = -0.8\,|x - 5| + 9 \]<p>\(a\) gibt die Neigung an: Pro Meter zur Seite sinkt das Dach vom First aus um \(0.8\;\text{m}\).</p><p>\(2\;\text{m}\) über dem Boden heisst \(y \geq 7\):</p>\[ -0.8\,|x - 5| + 9 \geq 7 \]\[ -0.8\,|x - 5| \geq -2 \]\[ |x - 5| \leq 2.5 \]<p>Beim Teilen durch \(-0.8\) dreht das Zeichen. Es gilt \(2.5 \leq x \leq 7.5\), das ist eine Breite von \(5\;\text{m}\).</p>'),
   ]),

  # ── 3.6-3 Umklapp-Prinzip ────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Das Umklapp-Prinzip', P6 + '6')],
    leitprogramm=[('Kapitel 3', L6 + '#k3')],
    clips=[('Das Umklapp-Prinzip', CL + 's3-6-lp-umklappen'), ('Nur was unten liegt, klappt hoch', CL + 's3-6-anim-umklappen')],
    themenseite=[('Das Umklapp-Prinzip', T6 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/betragsfunktionen.html#k3'), ('Anwendungen', 'lernpfade/betragsfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3e im Leitprogramm', L6 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L6 + '#k3')],
   verknuepfen=[('Umklapp-Labor', T6 + '#anim-umklappen'), ('Die Horizontale am W', T6 + '#anim-waagrechte')],
   verbindet=[('g3.3-3', 'Quadratische Funktion aufstellen')],
   stufen=[
    (r'Ich kann begründen, wo beim Umklappen ein Knick entsteht.',
     r'Beide Funktionen haben genau eine Nullstelle: \(f(x) = 4 - 2x\) und \(g(x) = x^2 - 6x + 9\). Beschreibe, was beim Übergang zu \(|f|\) und zu \(|g|\) mit den Graphen geschieht. Wo entsteht ein Knick, wo nicht, und warum?',
     r'<p><strong>\(f\)</strong> hat die Nullstelle \(2\). Die Gerade fällt, rechts von \(2\) liegt sie unter der \(x\)-Achse. Dieser Teil wird nach oben geklappt. Bei \((2 \mid 0)\) entsteht ein Knick, weil \(f\) dort das Vorzeichen wechselt.</p><p><strong>\(g\)</strong> ist ein Quadrat:</p>\[ g(x) = (x - 3)^2 \]<p>Die Werte sind nie negativ. Der Graph berührt die \(x\)-Achse bei \(3\) nur, nichts liegt darunter. Es ist \(|g| = g\), und es entsteht kein Knick.</p><p>Eine Nullstelle allein genügt also nicht, es braucht einen Vorzeichenwechsel.</p>'),
    (r'Ich kann den Betrag einer quadratischen Funktion zeichnen.',
     r'Gegeben ist \(f(x) = -\dfrac{1}{2}x^2 + x + 4\). Zeichne den Graphen von \(y = |f(x)|\) für \(-4 \leq x \leq 6\). Bestimme dazu die Nullstellen und den Scheitel von \(f\) sowie die Werte an den Rändern.',
     r'<p><strong>Nullstellen:</strong></p>\[ -\tfrac{1}{2}(x^2 - 2x - 8) = 0 \]\[ -\tfrac{1}{2}(x + 2)(x - 4) = 0 \]<p>\(x = -2\) und \(x = 4\). Der Scheitel liegt in der Mitte bei \(x = 1\), \(f(1) = 4.5\).</p><p>Die Parabel ist nach unten geöffnet. Zwischen \(-2\) und \(4\) liegt sie oben und bleibt. Aussen liegt sie unter der \(x\)-Achse und wird umgeklappt: \(f(-4) = f(6) = -8\), also \(|f(-4)| = |f(6)| = 8\).</p>'
     + graf('Graph von |f| mit Knicken bei −2 und 4, Buckel (1 | 4.5) und Rändern (−4 | 8) und (6 | 8), gestrichelt die umgeklappten Teile von f', (-5, 7, -9, 9), [(lambda x: abs(-0.5 * x * x + x + 4), -4, 6)], [(-4, 8), (-2, 0), (1, 4.5), (4, 0), (6, 8)], schritt=(1, 1), einheit=(22, 13), text=(1, 2),
            strich=[(a, -0.5 * a * a + a + 4, a + 0.5, -0.5 * (a + 0.5) ** 2 + a + 4.5) for a in (-4, -3.5, -3, -2.5, 4, 4.5, 5, 5.5)], namen=[(1, 5.4, '|f|', KURVE), (5.9, -4.3, 'f', GRAU)])
     + r'<p>Knicke sind bei \((-2 \mid 0)\) und \((4 \mid 0)\). Der Scheitel \((1 \mid 4.5)\) bleibt, wo er ist.</p>'),
    (r'Ich kann vom Graphen von \(|f|\) auf die Funktion \(f\) zurückschliessen.',
     r'Das Bild zeigt \(y = |f(x)|\), dabei ist \(f\) eine quadratische Funktion. Die markierten Punkte liegen auf Gitterpunkten. Bestimme alle quadratischen Funktionen \(f\), die dazu passen. Warum ist es nicht nur eine?'
     + bild('W-förmiger Graph mit Knicken bei (1 | 0) und (5 | 0) und Buckel (3 | 2)', (-2, 8, -1, 7), [lambda x: abs(0.5 * (x - 1) * (x - 5))], [(1, 0), (3, 2), (5, 0)], einheit=(26, 26)),
     r'<p><strong>Ansatz:</strong> Die Knicke sind die Nullstellen von \(f\), also</p>\[ f(x) = a\,(x - 1)(x - 5) \]<p>Der Buckel \((3 \mid 2)\) zeigt nur \(|f(3)| = 2\). Der Wert kann \(-2\) oder \(2\) sein.</p>\[ f(3) = a \cdot 2 \cdot (-2) = -4a \]<p>\(-4a = -2\) gibt \(a = \frac{1}{2}\), und \(-4a = 2\) gibt \(a = -\frac{1}{2}\).</p>\[ f_1(x) = \tfrac{1}{2}(x - 1)(x - 5) \]\[ f_2(x) = -\tfrac{1}{2}(x - 1)(x - 5) \]<p>Die beiden Parabeln sind Spiegelbilder an der \(x\)-Achse. Bei \(f_1\) wird der Bogen in der Mitte hochgeklappt, bei \(f_2\) werden es die äusseren Teile. Der Betrag löscht das Vorzeichen, darum ist das Ergebnis gleich.</p>'),
   ]),

  # ── 3.6-4 abschnittsweise schreiben und lesen ────────────────
  dict(
   lernen=dict(
    praesentation=[('Betragsstriche auflösen', P6 + '5'), ('Summe zweier Beträge', P6 + '11')],
    leitprogramm=[('Kapitel 4', L6 + '#k4')],
    clips=[('Abschnittsweise schreiben', CL + 's3-6-lp-abschnittsweise'), ('Ein flacher Boden aus zwei Beträgen', CL + 's3-6-anim-wanne')],
    themenseite=[('Abschnittsweise schreiben', T6 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/betragsfunktionen.html#k4'), ('Anwendungen', 'lernpfade/betragsfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L6 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L6 + '#k4')],
   verknuepfen=[('Wannen-Labor', T6 + '#anim-wanne'), ('Betragsgleichungen mit zwei Fällen', S22C + '#definition')],
   stufen=[
    (r'Ich kann erklären, wo die Grenze zwischen den Abschnitten liegt.',
     'Jan schreibt \\(y = |3x - 12|\\) so ohne Betragsstriche:\\[ y = ' + faelle(('3x - 12', r'x \geq 0'), ('-3x + 12', r'x \lt 0')) + r' \]<p>Prüfe das mit \(x = 1\). Was hat er verwechselt? Schreibe es richtig auf.</p>',
     r'<p>\(x = 1\): Richtig ist \(|3 - 12| = 9\). Jans erste Zeile gibt \(3 - 12 = -9\). Ein Betrag ist aber nie negativ.</p><p>Jan hat die Grenze von \(|x|\) übernommen. Entscheidend ist, wo der Term zwischen den Betragsstrichen das Vorzeichen wechselt:</p>\[ 3x - 12 = 0 \]\[ x = 4 \]\[ y = '
     + faelle(('3x - 12', r'x \geq 4'), ('-3x + 12', r'x \lt 4')) + r' \]<p>Kontrolle mit \(x = 1\): \(-3 + 12 = 9\) ✓</p>'),
    (r'Ich kann Betragsterme abschnittsweise schreiben und solche Funktionen lesen.',
     r'(1) Schreibe \(y = |8 - 2x| - 3\) ohne Betragsstriche.<br>(2) Lies aus der abschnittsweisen Form von \(g\) die Werte \(g(0)\), \(g(2)\) und \(g(4)\) ab. Hat der Graph bei \(x = 2\) einen Sprung?<div>\[ g(x) = '
     + faelle((r'0.5x + 2', r'x \lt 2'), ('7 - 2x', r'x \geq 2')) + r' \]</div>',
     r'<p><strong>(1)</strong> Grenze: \(8 - 2x = 0\), also \(x = 4\). Links davon ist \(8 - 2x\) positiv (Test: \(x = 0\) gibt \(8\)), rechts negativ. Die \(-3\) steht ausserhalb und bleibt.</p><p>Für \(x \leq 4\):</p>\[ y = 8 - 2x - 3 = 5 - 2x \]<p>Für \(x \gt 4\):</p>\[ y = -(8 - 2x) - 3 = 2x - 11 \]<p>Kontrolle bei \(x = 5\): \(|-2| - 3 = -1\) und \(10 - 11 = -1\) ✓</p><p><strong>(2)</strong> \(0 \lt 2\), erste Zeile: \(g(0) = 2\). Die Stelle \(2\) gehört zur zweiten Zeile: \(g(2) = 7 - 4 = 3\). Ebenso \(g(4) = 7 - 8 = -1\).</p><p>Die erste Zeile nähert sich bei \(x = 2\) dem Wert \(0.5 \cdot 2 + 2 = 3\). Beide Stücke treffen sich in \((2 \mid 3)\), es gibt keinen Sprung, nur einen Knick.</p>'),
    (r'Ich kann eine Kennlinie mit zwei Beträgen abschnittsweise schreiben und deuten.',
     r'Ein Verstärker verdoppelt die Eingangsspannung \(x\), grosse Werte schneidet er ab. Seine Kennlinie ist \(y = |x + 2| - |x - 2|\) (beide in Volt). Schreibe \(y\) abschnittsweise ohne Betragsstriche und skizziere den Graphen. Ab welchen Eingangsspannungen wird abgeschnitten, und welche Ausgangsspannungen sind möglich?',
     r'<p><strong>Ansatz:</strong> Die Terme wechseln das Vorzeichen bei \(-2\) und bei \(2\). Das gibt drei Abschnitte.</p><p>\(x \lt -2\), beide Terme negativ:</p>\[ y = -(x + 2) + (x - 2) = -4 \]<p>\(-2 \leq x \leq 2\), \(x + 2\) ist nicht negativ, \(x - 2\) nicht positiv:</p>\[ y = (x + 2) + (x - 2) = 2x \]<p>\(x \gt 2\), beide Terme positiv:</p>\[ y = (x + 2) - (x - 2) = 4 \]'
     + bild('Horizontal bei −4 bis (−2 | −4), dann Gerade durch (0 | 0) bis (2 | 4), danach horizontal bei 4', (-5, 5, -5, 5), [lambda x: abs(x + 2) - abs(x - 2)], [(-2, -4), (0, 0), (2, 4)], einheit=(22, 22))
     + r'<p>Zwischen \(-2\;\text{V}\) und \(2\;\text{V}\) wird verdoppelt. Unter \(-2\;\text{V}\) und über \(2\;\text{V}\) wird abgeschnitten. Am Ausgang sind nur Spannungen von \(-4\;\text{V}\) bis \(4\;\text{V}\) möglich.</p>'),
   ]),

  # ── 3.6-5 Betragsgleichungen und -ungleichungen ──────────────
  dict(
   lernen=dict(
    praesentation=[('Betragsgleichungen: zwei Fälle', P6 + '7'), ('Betragsungleichungen', P6 + '9')],
    leitprogramm=[('Kapitel 5', L6 + '#k5')],
    clips=[('Gleichungen und Ungleichungen', CL + 's3-6-lp-gleichungen'), ('Lösungen zählen statt rechnen', CL + 's3-6-anim-waagrechte')],
    themenseite=[('Grafisch lösen', T6 + '#theorie'), ('Betragsgleichungen (2.2c)', S22C + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/betragsfunktionen.html#k5'), ('Anwendungen', 'lernpfade/betragsfunktionen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5e im Leitprogramm', L6 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L6 + '#k5')],
   verknuepfen=[('Die Horizontale am W', T6 + '#anim-waagrechte'), ('Toleranzband', S22C + '#anim-toleranzband')],
   stufen=[
    (r'Ich kann mit einer Skizze prüfen, ob eine Rechnung vollständig ist.',
     r'Lina löst \(|2x - 4| = 6\) so: «\(2x - 4 = 6\), also \(x = 5\).» Wie viele Lösungen zeigt eine Skizze von \(y = |2x - 4|\) und \(y = 6\)? Welchen Fall hat Lina vergessen, und wo liegt er im Bild? Wie wäre es bei \(|2x - 4| = -6\)?',
     r'<p>Der Graph ist ein V mit dem Knick bei \((2 \mid 0)\). Die Horizontale \(y = 6\) schneidet beide Äste, es gibt also zwei Lösungen.</p><p>Lina hat nur den rechten Ast. Auf dem linken Ast ist \(2x - 4\) negativ:</p>\[ 2x - 4 = -6 \]\[ x = -1 \]\[ L = \{-1;\, 5\} \]<p>Beide Stellen sind vom Knick \(2\) gleich weit entfernt, nämlich \(3\) ✓</p><p>Bei \(-6\) verläuft die Horizontale unter der \(x\)-Achse. Sie trifft das V nicht: \(L = \{\,\}\).</p>'),
    (r'Ich kann eine Betragsungleichung grafisch und rechnerisch lösen.',
     r'Löse \(\left|\frac{1}{2}x - 1\right| \leq 2\) zuerst mit einer Skizze, dann mit einer Rechnung. Vergleiche die beiden Lösungen.',
     r'<p><strong>Grafisch:</strong> V mit Knick bei \((2 \mid 0)\) und den Steigungen \(\pm\frac{1}{2}\), dazu die Horizontale \(y = 2\).</p>'
     + graf('V mit Knick (2 | 0), die Horizontale bei 2 schneidet es in (−2 | 2) und (6 | 2)', (-4, 8, -1, 4), [lambda x: abs(0.5 * x - 1)], [(-2, 2), (2, 0), (6, 2)], strich=[(-4, 2, 8, 2)], einheit=(23, 26))
     + r'<p>Das V liegt zwischen \(-2\) und \(6\) unter der Horizontalen oder auf ihr.</p><p><strong>Rechnerisch:</strong> Der Term liegt zwischen \(-2\) und \(2\).</p>\[ -2 \leq \tfrac{1}{2}x - 1 \leq 2 \]\[ -1 \leq \tfrac{1}{2}x \leq 3 \]\[ -2 \leq x \leq 6 \]\[ L = [-2;\, 6] \]<p>Beide Wege geben dasselbe. Die Skizze zeigt sofort, dass die Lösung ein einziges Intervall ist. Die Rechnung liefert die Grenzen genau, auch wenn sie nicht auf Gitterpunkten liegen.</p>'),
    (r'Ich kann Rechnung und Bild vergleichen, wenn auf beiden Seiten ein \(x\) steht.',
     r'Löse \(|x - 1| = 2x - 5\) rechnerisch mit zwei Fällen und danach mit einer Skizze der beiden Graphen. Warum stimmen die Ergebnisse zuerst nicht überein? Für welche \(x\) gilt \(|x - 1| \lt 2x - 5\)?',
     r'<p><strong>Rechnerisch:</strong></p>\[ x - 1 = 2x - 5 \]\[ x = 4 \]<p>oder</p>\[ -(x - 1) = 2x - 5 \]\[ x = 2 \]<p><strong>Grafisch:</strong> Das V mit Knick \((1 \mid 0)\) und die Gerade \(y = 2x - 5\) schneiden sich nur in \((4 \mid 3)\).</p>'
     + graf('V mit Knick (1 | 0) und Gerade durch (2 | −1), einziger Schnittpunkt (4 | 3)', (-3, 6, -5, 5), [lambda x: abs(x - 1), lambda x: 2 * x - 5], [(1, 0), (4, 3), (2, -1)], farben=[KURVE, GRUEN], einheit=(25, 24), namen=[(-1.5, 4.3, '|x − 1|', KURVE), (3.4, -1.6, '2x − 5', GRUEN)])
     + r'<p>Die Probe klärt es. \(x = 4\): \(|3| = 3\) und \(8 - 5 = 3\) ✓. \(x = 2\): \(|1| = 1\), aber \(4 - 5 = -1\) ✗.</p><p>\(x = 2\) ist eine Scheinlösung. Der zweite Fall gilt nur für \(x \lt 1\), und \(2\) liegt nicht in diesem Bereich. Also \(L = \{4\}\).</p><p>Rechts von \(4\) liegt die Gerade über dem V (Testwert \(5\): \(4 \lt 5\)). Links von \(4\) liegt sie darunter. Die Ungleichung gilt für \(x \gt 4\).</p>'),
   ]),
 ]),
]
