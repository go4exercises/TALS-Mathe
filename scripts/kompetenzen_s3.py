"""Kompetenzmatrix, Schwerpunktfach, Lerngebiet 3 Funktionen. Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import bild

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T3, L3 = 'schwerpunkt/s3-3-polynomfunktionen.html', 'leitprogramme/polynomfunktionen.html'
P3 = 'praesentationen/polynomfunktionen.html#thema='
S31 = 'schwerpunkt/s3-1-grundlagen.html'

TEIL = [
 dict(nr='3.3', titel='Polynomfunktionen', seite=T3, kompetenzen=[

  # ── 3.3-1 Linearfaktoren und Nullstellen ─────────────────────
  dict(
   lernen=dict(
    praesentation=[('Linearfaktoren und Nullstellen', P3 + '3'), ('Mehrfache Nullstellen', P3 + '4')],
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2')],
    clips=[('Nullstellen zusammenlegen', CL + 's3-3-anim-linearfaktoren'),
           ('Die Vielfachheit ablesen', CL + 's3-3-anim-a2-vielfachheit')],
    themenseite=[('Linearfaktoren und Nullstellen', T3 + '#darstellungen'), ('Mehrfache Nullstellen', T3 + '#theorie')]),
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
   uebergang=[('Aufgaben 4a bis 4d', L3 + '#k4'), ('Aufgaben 5a bis 5d im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L3 + '#k4'),
                   ('Termtrainer: Ausklammern und Faktorisieren', WZ + 'termtrainer.html#thema=ausklammern,faktorisieren')],
   verknuepfen=[('Schachtel falten', T3 + '#anim-schachtel'),
                ('Weide am Fluss', S31 + '#anim-weide')],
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
]
