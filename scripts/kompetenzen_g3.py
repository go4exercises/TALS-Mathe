"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 3 Funktionen. Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import bild

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T2, L2 = 'grundlagen/g3-2-lineare-funktionen.html', 'leitprogramme/lineare-funktionen.html'
LGS = 'grundlagen/g2-3-lineare-gleichungssysteme.html'

TEIL = [
 dict(nr='3.2', titel='Lineare Funktionen', seite=T2, kompetenzen=[

  # ── 3.2-1 Graph darstellen ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2 + '#k1')],
    clips=[('Der y-Achsenabschnitt', CL + 'g3-2-achsenabschnitt'),
           ('Gerade zeichnen', CL + 'g3-2-anim-a2-zeichnen')],
    themenseite=[('Die drei Darstellungen', T2 + '#darstellungen')]),
   uebergang=[('Aufgaben 1a und 1e im Leitprogramm', L2 + '#k1')],
   automatisieren=[('Geraden- und Parabeltrainer («Gerade» wählen)', WZ + 'parabeltrainer.html')],
   verknuepfen=[('Kartoffeln kaufen', T2 + '#anim-kartoffeln'),
                ('Gleichungssystem als Schnittpunkt', LGS + '#anim-kino')],
   stufen=[
    (r'Ich kann erklären, wie die Gleichung und die Punkte des Graphen zusammenhängen.',
     r'Lena trägt für \(f(x) = -2x + 3\) die Punkte \((0 \mid 3)\), \((1 \mid 1)\) und \((3 \mid -2)\) ein. Einer davon ist falsch. Woran merkt sie das im Bild, und wie findet sie heraus, welcher?',
     r'<p>Im Bild liegen die drei Punkte nicht auf einer Geraden. Der Graph einer linearen Funktion ist aber immer eine Gerade.</p><p>Welcher Punkt falsch ist, zeigt das Einsetzen: \(f(0) = 3\) und \(f(1) = 1\) stimmen, aber \(f(3) = -2 \cdot 3 + 3 = -3\). Richtig ist \((3 \mid -3)\).</p>'),
    (r'Ich kann die Gerade mit Achsenabschnitt und Steigungsdreieck zeichnen, ohne Wertetabelle.',
     r'Zeichne den Graphen von \(f(x) = \dfrac{3}{4}x - 2\) für \(-4 \leq x \leq 8\).',
     r'<p>Start auf der \(y\)-Achse bei \((0 \mid -2)\). Dann vier nach rechts und drei hinauf: \((4 \mid 1)\), nochmals: \((8 \mid 4)\). Nach links vier zurück und drei hinunter: \((-4 \mid -5)\).</p>'
     + bild('Gerade durch (−4 | −5), (0 | −2), (4 | 1) und (8 | 4)', (-4, 8, -5, 4), [lambda x: 0.75 * x - 2], [(-4, -5), (0, -2), (4, 1), (8, 4)], einheit=(20, 20))),
    (r'Ich kann eine Situation als Gerade zeichnen und sagen, welche Punkte darauf sinnvoll sind.',
     r'Ein Brötchen kostet 2 CHF, ein Getränk 3 CHF. Du gibst genau 12 CHF aus: \(2x + 3y = 12\). Zeichne den Graphen mit \(x\) für die Brötchen und \(y\) für die Getränke. Welche Einkäufe sind möglich?',
     r'<p><strong>Ansatz:</strong> Nach \(y\) auflösen, dann zeichnen.</p>\[ 3y = -2x + 12 \]\[ y = -\frac{2}{3}x + 4 \]'
     + bild('Gerade von (0 | 4) über (3 | 2) nach (6 | 0)', (0, 7, 0, 5), [(lambda x: -2 / 3 * x + 4, 0, 6)], [(0, 4), (3, 2), (6, 0)], einheit=(26, 26))
     + r'<p>Sinnvoll sind nur Punkte mit ganzen Zahlen, die nicht negativ sind: \((0 \mid 4)\), \((3 \mid 2)\) und \((6 \mid 0)\). Es gibt also drei Einkäufe. Die übrigen Punkte der Geraden erfüllen die Gleichung, aber halbe Getränke kauft niemand.</p>'),
   ]),

  # ── 3.2-2 Koeffizienten interpretieren ───────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2 + '#k1'), ('Kapitel 2', L2 + '#k2'), ('Kapitel 3', L2 + '#k3')],
    clips=[('Was die Steigung bedeutet', CL + 'g3-2-steigung-bedeutung'),
           ('Was b verschiebt und m kippt', CL + 'g3-2-anim-darstellungen')],
    themenseite=[('Steigung, Achsenabschnitt, Nullstelle', T2 + '#steigung'), ('Typen', T2 + '#typen')]),
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L2 + '#k2')],
   automatisieren=[('Geraden- und Parabeltrainer («Gerade» wählen)', WZ + 'parabeltrainer.html'),
                   ('Zufallsübungen zu Kapitel 1', L2 + '#k1')],
   verknuepfen=[('Fixkosten und Kilopreis', T2 + '#anim-kartoffeln'),
                ('Lösungsfälle im Geradenbüschel', LGS + '#anim-bueschel')],
   stufen=[
    (r'Ich kann sagen, was \(m\) und \(b\) am Graphen bewirken.',
     r'Vergleiche ohne zu zeichnen die Graphen von \(f(x) = 0.5x + 4\), \(g(x) = 0.5x - 1\) und \(h(x) = -3x + 4\). Was haben je zwei gemeinsam, worin unterscheiden sie sich?',
     r'<p>\(f\) und \(g\) haben dieselbe Steigung \(0.5\): Die Geraden sind parallel, \(g\) liegt 5 Einheiten tiefer.</p><p>\(f\) und \(h\) haben denselben Achsenabschnitt: Beide gehen durch \((0 \mid 4)\). \(f\) steigt flach, \(h\) fällt steil.</p><p>\(g\) und \(h\) haben weder die Steigung noch den Achsenabschnitt gemeinsam. Sie schneiden sich irgendwo neben der \(y\)-Achse.</p>'),
    (r'Ich kann Steigung, Achsenabschnitt und Nullstelle am Graphen bestimmen.',
     r'Bestimme \(m\), \(b\) und die Nullstelle der abgebildeten Geraden. Die markierten Punkte liegen auf Gitterpunkten.'
     + bild('Fallende Gerade durch die Gitterpunkte (−2 | 4) und (4 | 1)', (-3, 5, -1, 5), [lambda x: -0.5 * x + 3], [(-2, 4), (4, 1)], einheit=(24, 24)),
     r'<p>Von \((-2 \mid 4)\) zu \((4 \mid 1)\) sind es sechs nach rechts und drei hinunter:</p>\[ m = \frac{1 - 4}{4 - (-2)} = -\frac{1}{2} \]<p>Die Gerade schneidet die \(y\)-Achse bei \(b = 3\), also ist \(f(x) = -\frac{1}{2}x + 3\).</p><p>Die Nullstelle liegt nicht mehr im Bild, darum rechnen:</p>\[ 0 = -\tfrac{1}{2}x_0 + 3 \]\[ x_0 = 6 \]'),
    (r'Ich kann Steigung, Achsenabschnitt und Nullstelle in einer Situation deuten, mit Einheiten.',
     r'Auf einer Velotour beschreibt \(s(t) = 90 - 18t\) die Entfernung zum Ziel (\(t\) in Stunden, \(s\) in Kilometern). Was bedeuten \(90\), \(-18\) und die Nullstelle? Der Graph einer zweiten Person beginnt im selben Punkt, fällt aber steiler. Was heisst das?',
     r'<p>\(90\): Beim Start sind es noch \(90\;\text{km}\) bis zum Ziel. \(-18\): Die Entfernung nimmt pro Stunde um \(18\;\text{km}\) ab, das Tempo beträgt also \(18\;\text{km/h}\).</p>\[ 0 = 90 - 18t \]\[ t = 5 \]<p>Die Nullstelle ist der Zeitpunkt der Ankunft, nach 5 Stunden. Die zweite Person startet gleich weit weg und fährt schneller, kommt also früher an.</p>'),
   ]),

  # ── 3.2-3 Gleichung aufstellen ───────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 4', L2 + '#k4')],
    clips=[('Gerade aus Punkt und Steigung', CL + 'g3-2-punkt-und-steigung'),
           ('Parallel und senkrecht', CL + 'g3-2-parallel-und-senkrecht')],
    themenseite=[('Funktionsgleichung aufstellen', T2 + '#gleichung-aufstellen')]),
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L2 + '#k4')],
   automatisieren=[('Steckbrieftrainer: Geraden', WZ + 'steckbrieftrainer.html#thema=gerade')],
   verknuepfen=[('Schnittpunkte von Gerade und Parabel', 'grundlagen/g3-1-grundlagen.html#anim-schnittpunkte'),
                ('Ansatz-Trainer für Textaufgaben', 'grundlagen/g2-modellieren.html#trainer')],
   stufen=[
    (r'Ich kann sagen, welche Angaben eine Gerade festlegen.',
     r'Bei welchen Angaben gibt es genau eine Gerade?<br>(1) \(m = 2\) und \(b = -5\)<br>(2) nur der Punkt \(P(3 \mid 4)\)<br>(3) zwei verschiedene Punkte<br>(4) parallel zu \(y = 4x\) und durch \(P(1 \mid 1)\)<br>(5) nur die Steigung \(m = 3\)',
     r'<p>Genau eine Gerade gibt es bei (1), (3) und (4). Bei (2) gehen unendlich viele Geraden durch \(P\), bei (5) gibt es unendlich viele parallele Geraden.</p><p>Es braucht also zwei Angaben, zum Beispiel Steigung und Punkt. Liegen bei (3) die Punkte senkrecht übereinander, ist die Gerade kein Graph einer Funktion.</p>'),
    (r'Ich kann die Gleichung aus zwei Punkten bestimmen und mit einer Probe kontrollieren.',
     r'Bestimme die Gleichung der Geraden durch \(A(-2 \mid 5)\) und \(B(4 \mid -4)\).',
     r'<p><strong>Ansatz:</strong> \(y = m \cdot x + b\), zuerst die Steigung.</p>\[ m = \frac{-4 - 5}{4 - (-2)} = \frac{-9}{6} = -1.5 \]<p>\(A\) einsetzen:</p>\[ 5 = -1.5 \cdot (-2) + b \]\[ b = 2 \]\[ f(x) = -1.5x + 2 \]<p>Probe mit \(B\): \(f(4) = -6 + 2 = -4\) ✓</p>'),
    (r'Ich kann eine geometrische Bedingung in eine Geradengleichung übersetzen.',
     r'Zwei Dörfer liegen bei \(A(1 \mid 2)\) und \(B(5 \mid 4)\), die Strasse verläuft auf der \(x\)-Achse (Angaben in Kilometern). An der Strasse soll eine Haltestelle entstehen, die von beiden Dörfern gleich weit entfernt ist. Wo?',
     r'<p><strong>Ansatz:</strong> Gleich weit von \(A\) und \(B\) entfernt sind die Punkte der Mittelsenkrechten. Sie geht durch die Mitte \(M(3 \mid 3)\) und steht senkrecht auf \(AB\).</p>\[ m_{AB} = \frac{4 - 2}{5 - 1} = \frac{1}{2} \]\[ m = -2 \]<p>\(M\) einsetzen:</p>\[ 3 = -2 \cdot 3 + b \]\[ b = 9 \]<p>Die Mittelsenkrechte \(y = -2x + 9\) schneidet die \(x\)-Achse:</p>\[ 0 = -2x + 9 \]\[ x = 4.5 \]<p>Die Haltestelle liegt bei \((4.5 \mid 0)\). Kontrolle mit den Quadraten der Abstände: \(3.5^2 + 2^2 = 16.25\) und \(0.5^2 + 4^2 = 16.25\) ✓</p>'),
   ]),
 ]),
]
