"""Kompetenzmatrix, Schwerpunktfach, Lerngebiet 2 Gleichungen. Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import bild, schrift, tabelle

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
PG, PT = 'praesentationen/gleichungen-strategie.html#thema=', 'praesentationen/gleichungstypen.html#thema='
T1, L1 = 'schwerpunkt/s2-1-grundlagen.html', 'leitprogramme/gleichungen-strategie.html'
TA, LA = 'schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html', 'leitprogramme/potenz-wurzel-bruchgleichungen.html'
TB, LB = 'schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html', 'leitprogramme/exp-log-gleichungen.html'
TC, LC = 'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html', 'leitprogramme/betrag-polynom-ungleichungen.html'
F1 = 'schwerpunkt/s3-1-grundlagen.html'
F2A, F2B = 'schwerpunkt/s3-2a-potenzfunktionen.html', 'schwerpunkt/s3-2b-wurzelfunktionen.html'
F3, F4B, F6 = ('schwerpunkt/s3-3-polynomfunktionen.html', 'schwerpunkt/s3-4b-logarithmusfunktionen.html',
               'schwerpunkt/s3-6-betragsfunktionen.html')


def graphen(alt, fenster, kurven, punkte, namen, e=24):
    """bild() mit angeschriebenen Kurven; namen: (x, y, Text) in Koordinaten."""
    t = ''.join(schrift(12 + (x - fenster[0]) * e, 12 + (fenster[3] - y) * e, n, '#1a4f8a') for x, y, n in namen)
    return bild(alt, fenster, kurven, punkte, einheit=(e, e)).replace('</svg>', t + '</svg>')


TEIL = [
 dict(nr='2.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 2.1-1 Typ bestimmen ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Gleichungstyp erkennen', PG + '5'), ('Drei Strategien', PG + '6')],
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 2', L1 + '#k2')],
    clips=[('Die Stelle von x verrät die Methode', CL + 's2-1-anim-typen-bestimmer')],
    themenseite=[('Typen-Übersicht', T1 + '#typen'), ('Typen-Bestimmer', T1 + '#anim-typen-bestimmer')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen-strategie.html#k1'), ('Anwendungen', 'lernpfade/gleichungen-strategie.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d im Leitprogramm', L1 + '#k1')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', L1 + '#k1'), ('Zufallsübungen zu Kapitel 2', L1 + '#k2')],
   verknuepfen=[('Grundfunktionen und ihr Profil', F1 + '#anim-galerie'),
                ('Lineare und quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html#verfahren')],
   verbindet=[('s3.4-2', 'Wachstumsprozesse berechnen')],
   stufen=[
    (r'Ich kann an der Stelle von \(x\) den Typ erkennen und die passende Umkehrung nennen.',
     r'Alle fünf Gleichungen enthalten nur \(x\), 3 und 4. Bestimme den Typ, nenne den ersten Schritt und sag, wie viele Lösungen es gibt.<br>'
     r'(1) \(x^4 = 3\)<br>(2) \(4^x = 3\)<br>(3) \(\dfrac{4}{x} = 3\)<br>(4) \(\log_4(x) = 3\)<br>(5) \(|x - 4| = 3\)',
     r'<p>(1) \(x\) steht in der Basis: Potenzgleichung. 4. Wurzel ziehen, gerader Exponent, also zwei Lösungen \(\pm\sqrt[4]{3}\).</p>'
     r'<p>(2) \(x\) steht im Exponenten: Exponentialgleichung. Logarithmieren, eine Lösung \(\log_4(3)\).</p>'
     r'<p>(3) \(x\) steht im Nenner: rationale Gleichung. \(D = \mathbb{R} \setminus \{0\}\), mit \(x\) multiplizieren, eine Lösung \(\frac{4}{3}\).</p>'
     r'<p>(4) \(x\) steht im Logarithmus: logarithmische Gleichung. Als Potenz schreiben, eine Lösung \(4^3 = 64\).</p>'
     r'<p>(5) \(x\) steht im Betrag: Betragsgleichung. Zwei Fälle \(x - 4 = \pm 3\), zwei Lösungen \(1\) und \(7\).</p>'),
    (r'Ich kann den Typ auch dann bestimmen, wenn die Gleichung auf den ersten Blick anders aussieht, und sie passend lösen.',
     r'Bestimme den Typ und löse die Gleichung.'
     r'<p>(1) \(\dfrac{x + 1}{4} = x - 2\)</p><p>(2) \(\sqrt{3} \cdot x^3 = 8\sqrt{3}\)<br>(3) \(2 \cdot 5^x - 10 = 40\)<br>(4) \(3 + \sqrt{x - 1} = 7\)</p>',
     r'<p>(1) Linear. Im Nenner steht kein \(x\), darum ist es keine rationale Gleichung.</p>\[ x + 1 = 4x - 8 \]\[ x = 3 \]'
     r'<p>(2) Potenzgleichung. Unter der Wurzel steht nur eine Zahl.</p>\[ x^3 = 8 \]\[ x = 2 \]'
     r'<p>(3) Exponentialgleichung. Zuerst die Potenz allein stellen.</p>\[ 5^x = 25 \]\[ x = 2 \]'
     r'<p>(4) Wurzelgleichung. Zuerst die Wurzel allein stellen, dann quadrieren.</p>\[ \sqrt{x - 1} = 4 \]\[ x = 17 \]'
     r'<p>Kontrolle: (1) \(\frac{4}{4} = 1 = 3 - 2\), (2) \(\sqrt{3} \cdot 2^3 = 8\sqrt{3}\), (3) \(50 - 10 = 40\), (4) \(3 + \sqrt{16} = 7\).</p>'),
    (r'Ich kann zeigen, dass der Typ davon abhängt, welche Grösse gesucht ist.',
     r'Für Bakterienkulturen gilt \(N = N_0 \cdot q^t\) mit dem Anfangsbestand \(N_0\), dem Faktor \(q\) pro Stunde und der Zeit \(t\) in Stunden. Jede Zeile gehört zu einer anderen Kultur, und eine Grösse fehlt. Welcher Gleichungstyp entsteht? Berechne die fehlende Grösse.<br>'
     r'(1) \(N = 5400\), \(q = 3\), \(t = 3\)<br>(2) \(N = 4000\), \(N_0 = 500\), \(t = 3\)<br>(3) \(N = 4800\), \(N_0 = 300\), \(q = 4\)',
     r'<p><strong>Ansatz:</strong> Zahlen einsetzen und schauen, wo die Unbekannte steht.</p>'
     r'<p>(1) \(N_0\) ist nur mit einer Zahl multipliziert: lineare Gleichung.</p>\[ 5400 = N_0 \cdot 27 \]\[ N_0 = 200 \]'
     r'<p>(2) \(q\) steht in der Basis: Potenzgleichung.</p>\[ 4000 = 500 \cdot q^3 \]\[ q^3 = 8 \]\[ q = 2 \]'
     r'<p>(3) \(t\) steht im Exponenten: Exponentialgleichung.</p>\[ 4800 = 300 \cdot 4^t \]\[ 4^t = 16 \]\[ t = 2 \]'
     r'<p>Bei (1) waren es am Anfang 200 Bakterien, bei (2) verdoppelt sich der Bestand stündlich, bei (3) dauert es 2 Stunden. Dieselbe Formel führt auf drei verschiedene Typen.</p>'),
   ]),

  # ── 2.1-2 Lösung berechnen und überprüfen ────────────────────
  dict(
   lernen=dict(
    praesentation=[('Quadrieren schafft Scheinlösungen', PG + '3'), ('Probe und Lösungsmenge', PG + '7'),
                   ('Graph und Tabelle', PG + '8')],
    leitprogramm=[('Kapitel 3', L1 + '#k3'), ('Kapitel 4', L1 + '#k4')],
    clips=[('Scheinlösung im Bild', CL + 's2-1-anim-scheinloesung'),
           ('Die Wertetabelle mit dem Rechner', CL + 'g3-1-ti30x-wertetabelle')],
    themenseite=[('Scheinlösungen', T1 + '#anim-scheinloesung'), ('Der Fahrplan', T1 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen-strategie.html#k2'), ('Anwendungen', 'lernpfade/gleichungen-strategie.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d im Leitprogramm', L1 + '#k3'),
              ('Aufgaben 4a und 4b im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L1 + '#k3'), ('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Wurzelgleichung als Schnittpunkt', F2B + '#anim-wurzelgleichung'),
                ('Schachtel: Volumen am Graphen', F3 + '#anim-schachtel')],
   verbindet=[('g2.1-1', 'Sachverhalte formulieren')],
   stufen=[
    (r'Ich kann erklären, was die Probe zeigt und was sie nicht zeigt.',
     r'Überprüfe die Ergebnisse, ohne die Gleichungen neu zu lösen. Bei einer Aufgabe geht die Probe auf, und das Ergebnis ist trotzdem unvollständig. Bei welcher, und warum?<br>'
     r'(1) \(\sqrt{5 - x} = x + 1\), Ergebnis \(L = \{-4;\ 1\}\)<br>(2) \(3^x = 70\), Ergebnis \(x = 10\)<br>(3) \(x^3 = 7x^2\), Ergebnis \(x = 7\)',
     r'<p>(1) \(x = 1\): \(\sqrt{4} = 2\) und \(1 + 1 = 2\), stimmt. \(x = -4\): \(\sqrt{9} = 3\), aber \(-4 + 1 = -3\). \(-4\) ist eine Scheinlösung, richtig ist \(L = \{1\}\).</p>'
     r'<p>(2) \(3^{10}\) ist viel zu gross. Weil \(3^3 = 27\) und \(3^4 = 81\) ist, liegt die Lösung zwischen \(3\) und \(4\).</p>'
     r'<p>(3) \(7^3 = 343\) und \(7 \cdot 7^2 = 343\), die Probe geht auf. Trotzdem fehlt etwas: Auch \(x = 0\) erfüllt die Gleichung. Sie ging verloren, weil durch \(x^2\) geteilt wurde. Richtig ist \(L = \{0;\ 7\}\).</p>'
     r'<p>Die Probe findet falsche Kandidaten. Verlorene Lösungen findet sie nicht.</p>'),
    (r'Ich kann eine Gleichung vollständig lösen und die Lösungsmenge überprüfen.',
     r'Löse die Gleichungen und überprüfe deine Ergebnisse.<p>(1) \(2(x - 1)^3 + 5 = 59\)</p><p>(2) \(\dfrac{x}{x - 2} = \dfrac{2}{x - 2} + 3\)</p>',
     r'<p>(1) Potenzgleichung, Schicht um Schicht umkehren:</p>\[ 2(x - 1)^3 = 54 \]\[ (x - 1)^3 = 27 \]\[ x - 1 = 3 \]\[ x = 4 \]'
     r'<p>Probe: \(2 \cdot 27 + 5 = 59\). \(L = \{4\}\)</p>'
     r'<p>(2) Rationale Gleichung mit \(D = \mathbb{R} \setminus \{2\}\). Mit \((x - 2)\) multiplizieren:</p>\[ x = 2 + 3(x - 2) \]\[ x = 3x - 4 \]\[ x = 2 \]'
     r'<p>\(2\) gehört nicht zu \(D\), in der Ausgangsgleichung stünde null im Nenner. Also \(L = \{\,\}\).</p>'),
    (r'Ich kann eine Gleichung, zu der keine Umkehrung passt, mit der Tabelle lösen und das Ergebnis beurteilen.',
     r'Ein Behälter hat eine quadratische Grundfläche mit der Seitenlänge \(x\) (in dm). Er ist 1 dm höher als breit und fasst 50 Liter. Stelle eine Gleichung für \(x\) auf. Warum hilft hier keine der bekannten Umformungen? Bestimme \(x\) mit der Wertetabelle zwischen zwei Hundertsteln und prüfe, welcher Wert näher bei 50 Litern liegt.',
     r'<p><strong>Ansatz:</strong> Volumen gleich Grundfläche mal Höhe, 1 Liter ist \(1\;\text{dm}^3\).</p>\[ x^2 (x + 1) = 50 \]\[ x^3 + x^2 - 50 = 0 \]'
     r'<p>\(x\) kommt in zwei verschiedenen Potenzen vor, eine einzelne Wurzel hilft also nicht. Ausklammern hilft auch nicht, weil \(-50\) kein \(x\) enthält.</p>'
     r'<p>Wertetabelle für \(V(x) = x^3 + x^2\), jedes Mal mit feinerem Schritt:</p>'
     + tabelle([[r'\(x\)', r'\(V(x)\)'], [r'\(3\)', r'\(36\)'], [r'\(4\)', r'\(80\)'], [r'\(3.3\)', r'\(46.83\)'], [r'\(3.4\)', r'\(50.86\)'],
                [r'\(3.37\)', r'\(49.63\)'], [r'\(3.38\)', r'\(50.04\)']])
     + r'<p>Die Lösung liegt zwischen \(3.37\) und \(3.38\). Näher bei 50 liegt \(3.38\).</p>'
     r'<p>Der Behälter ist rund 3.38 dm breit und 4.38 dm hoch. Eine zweite positive Lösung gibt es nicht, denn mit \(x\) wächst auch das Volumen.</p>'),
   ]),
 ]),

 dict(nr='2.2', titel='Gleichungen und Ungleichungen', seite=TA, kompetenzen=[

  # ── 2.2-1 Ungleichungen ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Lineare Ungleichungen', PT + '11'), ('Quadratische am Graphen', PT + '12'), ('Vorzeichentabelle', PT + '13')],
    leitprogramm=[('Kapitel 4', LC + '#k4'), ('Kapitel 5', LC + '#k5')],
    clips=[('Tabelle und Parabel sagen dasselbe', CL + 's2-2c-anim-vorzeichentabelle'),
           ('Wann das Zeichen kippt', CL + 'g2-2a-zeichen-kippt')],
    themenseite=[('Ungleichungen', TC + '#typen'), ('Vorzeichentabellen-Labor', TC + '#anim-vorzeichentabelle')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k1'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4c im Leitprogramm', LC + '#k4'),
              ('Aufgaben 5a bis 5c im Leitprogramm', LC + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', LC + '#k4'), ('Zufallsübungen zu Kapitel 5', LC + '#k5')],
   verknuepfen=[('Ungleichung am Graphen', F1 + '#anim-ungleichungen'),
                ('Muster am Zahlenstrahl', 'grundlagen/g2-2b-quadratische-gleichungen.html#anim-vorzeichenmuster')],
   verbindet=[('s3.1-3', 'Ungleichungen mit Funktionen visualisieren'), ('g3.3-2', 'Scheitelpunkt deuten')],
   stufen=[
    (r'Ich kann erklären, wann sich das Ungleichheitszeichen dreht und wann ein Produkt negativ ist.',
     r'Beide Lösungen enthalten einen Fehler. Erkläre ihn und gib die richtige Lösungsmenge als Intervall an.<br>'
     r'(1) «\(-5x \gt 20\), also \(x \gt -4\)»<br>(2) «\((x - 3)(x + 6) \lt 0\), also \(x \lt 3\) und \(x \lt -6\)»',
     r'<p>(1) Beim Teilen durch \(-5\) muss sich das Zeichen drehen:</p>\[ x \lt -4 \]\[ L = \;]{-\infty};\, {-4}[ \]'
     r'<p>Kontrolle: \(x = -5\) gibt \(25 \gt 20\), das stimmt. \(x = 0\) gibt \(0 \gt 20\), falsch.</p>'
     r'<p>(2) Ein Produkt von zwei Faktoren ist negativ, wenn genau einer negativ ist. Sind beide negativ, ist es positiv. Die Vorzeichentabelle zeigt es:</p>'
     + tabelle([['', r'\(x \lt -6\)', r'\(-6 \lt x \lt 3\)', r'\(x \gt 3\)'], [r'\(x + 6\)', r'\(-\)', r'\(+\)', r'\(+\)'],
                [r'\(x - 3\)', r'\(-\)', r'\(-\)', r'\(+\)'], ['Produkt', r'\(+\)', r'\(-\)', r'\(+\)']])
     + r'\[ L = \;]{-6};\, 3[ \]<p>Kontrolle: \(x = 0\) gibt \((-3) \cdot 6 = -18 \lt 0\).</p>'),
    (r'Ich kann eine nichtlineare Ungleichung umformen und mit der Vorzeichentabelle lösen.',
     r'Löse die Ungleichung mit einer Vorzeichentabelle:\[ x^3 - 2x^2 \leq 8x \]',
     r'<p><strong>Ansatz:</strong> Alles auf eine Seite bringen und faktorisieren. Nicht durch \(x\) teilen, das Vorzeichen von \(x\) ist unbekannt.</p>\[ x^3 - 2x^2 - 8x \leq 0 \]\[ x(x^2 - 2x - 8) \leq 0 \]\[ x(x - 4)(x + 2) \leq 0 \]'
     r'<p>Nullstellen: \(-2\), \(0\) und \(4\).</p>'
     + tabelle([['', r'\(x \lt -2\)', r'\(-2 \lt x \lt 0\)', r'\(0 \lt x \lt 4\)', r'\(x \gt 4\)'],
                [r'\(x + 2\)', r'\(-\)', r'\(+\)', r'\(+\)', r'\(+\)'], [r'\(x\)', r'\(-\)', r'\(-\)', r'\(+\)', r'\(+\)'],
                [r'\(x - 4\)', r'\(-\)', r'\(-\)', r'\(-\)', r'\(+\)'], ['Produkt', r'\(-\)', r'\(+\)', r'\(-\)', r'\(+\)']])
     + r'<p>Gesucht ist negativ oder null, die Nullstellen gehören dazu:</p>\[ L = \;]{-\infty};\, {-2}] \cup [0;\, 4] \]'
     r'<p>Kontrolle in der Ausgangsungleichung: \(x = 1\) gibt \(-1 \leq 8\), stimmt. \(x = -1\) gibt \(-3 \leq -8\), falsch.</p>'),
    (r'Ich kann eine Ungleichung am Graphen lösen, das Ergebnis rechnerisch bestätigen und die Frage umkehren.',
     r'Das Bild zeigt die Graphen von \(f(x) = \frac{1}{2}x^2 - x - 2\) und \(g(x) = -x\).<br>'
     r'a) Lies ab, für welche \(x\) gilt \(f(x) \lt g(x)\), und bestätige das Ergebnis durch Rechnung.<br>'
     r'b) Für welche Zahlen \(c\) gilt \(f(x) \gt c\) für alle \(x\)?'
     + graphen('Nach oben geöffnete Parabel f und fallende Gerade g im Koordinatensystem', (-4, 6, -4, 6),
               [lambda x: 0.5 * x * x - x - 2, lambda x: -x], [], [(5.3, 4.1, 'f'), (-3.6, 2.9, 'g')]),
     r'<p>a) Die Parabel liegt zwischen den Schnittpunkten \((-2 \mid 2)\) und \((2 \mid -2)\) unter der Geraden, also für \(-2 \lt x \lt 2\).</p>'
     r'<p>Rechnung:</p>\[ \tfrac{1}{2}x^2 - x - 2 \lt -x \]\[ \tfrac{1}{2}x^2 \lt 2 \]\[ x^2 \lt 4 \]\[ L = \;]{-2};\, 2[ \]'
     r'<p>b) Der tiefste Punkt der Parabel muss über \(c\) liegen. Der Scheitel liegt bei</p>\[ x_S = -\frac{-1}{2 \cdot \frac{1}{2}} = 1 \]\[ f(1) = \tfrac{1}{2} - 1 - 2 = -2.5 \]'
     r'<p>Die Ungleichung gilt für alle \(x\), wenn \(c \lt -2.5\) ist. Bei \(c = -2.5\) wäre an der Stelle \(x = 1\) nur Gleichheit erfüllt.</p>'),
   ]),

  # ── 2.2-2 Potenzgleichungen ──────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Potenzgleichungen', PT + '1')],
    leitprogramm=[('Kapitel 1', LA + '#k1')],
    clips=[('Die Unbekannte in der Basis', CL + 's2-2a-potenzgleichungen')],
    themenseite=[('Definition', TA + '#definition'), ('Die Verfahren an Beispielen', TA + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k2'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', LA + '#k1')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', LA + '#k1'),
                   ('Gesetzetrainer, Potenzen', WZ + 'gesetzetrainer.html#bereich=potenzen')],
   verknuepfen=[('Ballon: Volumen und Zeit', F2A + '#anim-ballon'),
                ('Potenzfunktionen im Vergleich', F2A + '#anim-typen')],
   stufen=[
    (r'Ich kann begründen, wie viele Lösungen eine Potenzgleichung hat.',
     r'Tom schreibt: «Aus \(x^4 = 625\) folgt \(x = 5\). Die Gleichung \(x^3 = -216\) hat keine Lösung, weil man aus negativen Zahlen keine Wurzel ziehen darf.» Was stimmt nicht? Berichtige beides und erkläre es mit dem Exponenten.',
     r'<p>\(x^4 = 625\): Auch \((-5)^4 = 625\). Ein gerader Exponent macht das Minus zum Plus, darum gibt es zwei Lösungen:</p>\[ L = \{-5;\ 5\} \]'
     r'<p>\(x^3 = -216\): Ein ungerader Exponent behält das Vorzeichen, \((-6)^3 = -216\). Es gibt genau eine Lösung:</p>\[ L = \{-6\} \]'
     r'<p>Keine Lösung gibt es nur, wenn eine gerade Potenz eine negative Zahl ergeben soll, zum Beispiel bei \(x^4 = -625\).</p>'),
    (r'Ich kann eine Potenzgleichung lösen, indem ich zuerst die Potenz allein stelle.',
     r'Bestimme die Lösungsmenge.<br>(1) \(2x^3 + 1024 = 0\)<br>(2) \((x + 3)^4 = 16\)<br>(3) \(2x^6 + 10 = 4\)',
     r'<p>(1) Potenz allein stellen, ungerader Exponent:</p>\[ x^3 = -512 \]\[ L = \{-8\} \]'
     r'<p>(2) Gerader Exponent, also zwei Fälle:</p>\[ x + 3 = 2 \;\text{ oder }\; x + 3 = -2 \]\[ L = \{-5;\ {-1}\} \]'
     r'<p>(3) Potenz allein stellen:</p>\[ 2x^6 = -6 \]\[ x^6 = -3 \]\[ L = \{\,\} \]<p>Eine gerade Potenz ist nie negativ.</p>'
     r'<p>Kontrolle: (1) \(2 \cdot (-512) + 1024 = 0\), (2) \(2^4 = 16\) und \((-2)^4 = 16\).</p>'),
    (r'Ich kann mit einer Potenzgleichung eine Situation beschreiben und die Frage auch für Verhältnisse beantworten.',
     r'Für ein Windrad gilt näherungsweise \(P = k \cdot v^3\) mit der Leistung \(P\) (in kW) und der Windgeschwindigkeit \(v\) (in m/s). Annahme: Bei 5 m/s sind es 50 kW. Bei welcher Windgeschwindigkeit sind es 400 kW? Auf das Wievielfache muss \(v\) steigen, damit die Leistung 27-mal so gross wird?',
     r'<p><strong>Ansatz:</strong> Zuerst \(k\) aus dem bekannten Wert bestimmen.</p>\[ 50 = k \cdot 125 \]\[ k = 0.4 \]'
     r'<p>Dann die Potenzgleichung für \(P = 400\) lösen:</p>\[ 0.4 \cdot v^3 = 400 \]\[ v^3 = 1000 \]\[ v = 10 \]'
     r'<p>Bei 10 m/s sind es 400 kW. Kontrolle: Die Geschwindigkeit ist doppelt so gross, die Leistung \(2^3 = 8\)-mal, und \(8 \cdot 50 = 400\).</p>'
     r'<p>Für die 27-fache Leistung sei \(f\) der Faktor bei \(v\):</p>\[ k(fv)^3 = 27 \cdot kv^3 \]\[ f^3 = 27 \]\[ f = 3 \]'
     r'<p>Die Windgeschwindigkeit muss auf das Dreifache steigen, unabhängig vom Startwert.</p>'),
   ]),

  # ── 2.2-3 Wurzel- und rationale Gleichungen ──────────────────
  dict(
   lernen=dict(
    praesentation=[('Wurzelgleichungen', PT + '2'), ('Bruchgleichungen', PT + '3'), ('Bruch wird quadratisch', PT + '4')],
    leitprogramm=[('Kapitel 2', LA + '#k2'), ('Kapitel 4', LA + '#k4'), ('Kapitel 5', LA + '#k5')],
    clips=[('Wurzelgleichungen: quadrieren und prüfen', CL + 's2-2a-wurzelgleichungen'),
           ('Bruchgleichungen in vier Schritten', CL + 's2-2a-bruchgleichungen')],
    themenseite=[('Scheinlösungs-Labor', TA + '#anim-scheinloesung'), ('Pol-Falle', TA + '#anim-pol-falle'),
                 ('Die Verfahren an Beispielen', TA + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k3'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', LA + '#k2'),
              ('Aufgaben 4a bis 4d im Leitprogramm', LA + '#k4')],
   automatisieren=[('Strategietrainer, Bruchgleichungen', WZ + 'strategietrainer.html#bereich=bruchgl'),
                   ('Zufallsübungen zu Kapitel 2', LA + '#k2')],
   verknuepfen=[('Pendel: von der Dauer zur Länge', F2B + '#anim-pendel'),
                ('Hyperbel mit Polstelle', F2A + '#anim-hyperbel')],
   verbindet=[('g2.2-2', 'Quadratische Gleichungen lösen')],
   stufen=[
    (r'Ich kann an der Definitionsmenge und an den Vorzeichen erkennen, dass es keine Lösung gibt.',
     r'Begründe bei jeder Gleichung ohne lange Rechnung, warum sie keine Lösung hat.'
     r'<p>(1) \(\sqrt{x - 7} = 4 - x\)</p><p>(2) \(\dfrac{5}{x - 4} = 0\)</p><p>(3) \(\dfrac{3x}{x - 4} = \dfrac{12}{x - 4}\)</p>',
     r'<p>(1) Die Wurzel ist nur für \(x \geq 7\) definiert. Dann ist \(4 - x\) höchstens \(-3\), also negativ. Eine Wurzel ist nie negativ.</p>'
     r'<p>(2) Ein Bruch ist nur null, wenn der Zähler null ist. Der Zähler ist immer \(5\).</p>'
     r'<p>(3) Die Nenner sind gleich, also müssten die Zähler gleich sein: \(3x = 12\), \(x = 4\). Aber \(4\) gehört nicht zu \(D = \mathbb{R} \setminus \{4\}\).</p>'
     r'<p>In allen drei Fällen ist \(L = \{\,\}\).</p>'),
    (r'Ich kann Wurzel- und Bruchgleichungen lösen und jeden Kandidaten prüfen.',
     r'Bestimme die Definitionsmenge und löse die Gleichung.<p>(1) \(\sqrt{x + 11} = x - 1\)</p><p>(2) \(\dfrac{12}{x} - \dfrac{10}{x + 1} = 1\)</p>',
     r'<p>(1) \(x + 11 \geq 0\) gibt \(D = [{-11};\, \infty[\). Beidseitig quadrieren:</p>\[ x + 11 = x^2 - 2x + 1 \]\[ 0 = x^2 - 3x - 10 \]\[ 0 = (x - 5)(x + 2) \]'
     r'<p>Kandidaten \(5\) und \(-2\), beide in \(D\). Probe mit \(-2\): \(\sqrt{9} = 3\), aber \(-2 - 1 = -3\), Scheinlösung. Probe mit \(5\): \(\sqrt{16} = 4\) und \(5 - 1 = 4\), stimmt. \(L = \{5\}\)</p>'
     r'<p>(2) \(D = \mathbb{R} \setminus \{-1;\ 0\}\), Hauptnenner \(x(x + 1)\):</p>\[ 12(x + 1) - 10x = x(x + 1) \]\[ 2x + 12 = x^2 + x \]\[ x^2 - x - 12 = 0 \]\[ (x - 4)(x + 3) = 0 \]'
     r'<p>\(4\) und \(-3\) gehören beide zu \(D\). Probe: \(3 - 2 = 1\) und \(-4 + 5 = 1\). \(L = \{-3;\ 4\}\)</p>'),
    (r'Ich kann eine Bruchgleichung aus einer Situation aufstellen, lösen und die Lösungen deuten.',
     r'Zwei parallel geschaltete Widerstände \(R_1\) und \(R_2\) (in Ohm) haben den Gesamtwiderstand \(R\) mit\[ \frac{1}{R} = \frac{1}{R_1} + \frac{1}{R_2} \]\(R_2\) ist um 15 Ohm grösser als \(R_1\), und zusammen ergeben sie \(R = 10\) Ohm. Wie gross sind die beiden Widerstände?',
     r'<p><strong>Ansatz:</strong> \(x = R_1\) in Ohm, dann ist \(R_2 = x + 15\).</p>\[ \frac{1}{10} = \frac{1}{x} + \frac{1}{x + 15} \]'
     r'<p>\(D = \mathbb{R} \setminus \{-15;\ 0\}\), im Sachverhalt zudem \(x \gt 0\). Mit dem Hauptnenner \(10x(x + 15)\) multiplizieren:</p>\[ x(x + 15) = 10(x + 15) + 10x \]\[ x^2 + 15x = 20x + 150 \]\[ x^2 - 5x - 150 = 0 \]\[ (x - 15)(x + 10) = 0 \]'
     r'<p>\(-10\) löst zwar die Gleichung, aber ein Widerstand ist nicht negativ. Es bleibt \(x = 15\).</p>'
     r'<p>\(R_1\) hat 15 Ohm, \(R_2\) hat 30 Ohm. Kontrolle: \(\frac{1}{15} + \frac{1}{30} = \frac{3}{30} = \frac{1}{10}\).</p>'),
   ]),

  # ── 2.2-4 Exponential- und Logarithmusgleichungen ────────────
  dict(
   lernen=dict(
    praesentation=[('Exponenten vergleichen', PT + '5'), ('Logarithmieren', PT + '6'), ('Logarithmusgleichungen', PT + '8')],
    leitprogramm=[('Kapitel 1', LB + '#k1'), ('Kapitel 2', LB + '#k2'), ('Kapitel 4', LB + '#k4')],
    clips=[('Die Unbekannte im Exponenten', CL + 's2-2b-exponentialgleichungen'),
           ('Logarithmusgleichungen', CL + 's2-2b-logarithmusgleichungen')],
    themenseite=[('Wie viele Lösungen?', TB + '#darstellungen'), ('Die vier Techniken', TB + '#typen'),
                 ('Logarithmusgleichungen', TB + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k4'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', LB + '#k1'),
              ('Aufgaben 4a bis 4e im Leitprogramm', LB + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', LB + '#k1'),
                   ('Gesetzetrainer, Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen')],
   verknuepfen=[('Radiokarbon: vom Rest zum Alter', F4B + '#anim-radiokarbon'),
                ('Algenteppich', TB + '#anim-algenteppich')],
   verbindet=[('s3.4-2', 'Wachstums- und Zerfallsprozesse')],
   stufen=[
    (r'Ich kann Fehler beim Umformen von Potenzen und Logarithmen finden und erklären.',
     r'Beide Rechnungen sind falsch. Erkläre den Fehler und löse richtig.<br>'
     r'(1) «\(5 \cdot 2^x = 40\), also \(10^x = 40\)»<br>(2) «\(\lg(x) + \lg(4) = 2\), also \(x + 4 = 100\) und \(x = 96\)»',
     r'<p>(1) Die Potenz kommt vor dem Malnehmen, der Exponent gehört nur zur \(2\). Man darf \(5 \cdot 2\) nicht zusammenfassen. Zuerst durch 5 teilen:</p>\[ 2^x = 8 \]\[ x = 3 \]'
     r'<p>Probe: \(5 \cdot 8 = 40\). \(L = \{3\}\)</p>'
     r'<p>(2) Eine Summe von Logarithmen ist der Logarithmus des Produkts, nicht der Summe. Für \(x \gt 0\) gilt:</p>\[ \lg(4x) = 2 \]\[ 4x = 100 \]\[ x = 25 \]'
     r'<p>Probe: \(\lg(25) + \lg(4) = \lg(100) = 2\). \(L = \{25\}\)</p>'),
    (r'Ich kann eine Exponential- und eine Logarithmusgleichung ohne Rechner lösen und die Definitionsmenge beachten.',
     r'Bestimme die Lösungsmenge.<br>(1) \(8^{x - 1} = 4^{x + 1}\)<br>(2) \(\log_2(x + 2) + \log_2(x - 5) = 3\)',
     r'<p>(1) Beide Seiten als Potenz mit der Basis \(2\) schreiben, dann die Exponenten vergleichen:</p>\[ 2^{3(x - 1)} = 2^{2(x + 1)} \]\[ 3x - 3 = 2x + 2 \]\[ x = 5 \]'
     r'<p>Probe: \(8^4 = 4096\) und \(4^6 = 4096\). \(L = \{5\}\)</p>'
     r'<p>(2) Beide Argumente müssen positiv sein, also \(x \gt 5\) und \(D = \;]5;\, \infty[\).</p>\[ \log_2\bigl((x + 2)(x - 5)\bigr) = 3 \]\[ (x + 2)(x - 5) = 2^3 \]\[ x^2 - 3x - 18 = 0 \]\[ (x - 6)(x + 3) = 0 \]'
     r'<p>\(-3\) gehört nicht zu \(D\) und fällt weg. Probe mit \(6\): \(\log_2(8) + \log_2(1) = 3 + 0 = 3\). \(L = \{6\}\)</p>'),
    (r'Ich kann zwei Wachstumsmodelle gleichsetzen und einen Zeitpunkt exakt angeben.',
     r'In Probe A sind am Anfang 50 Keime, die Zahl verdoppelt sich jede Stunde. In Probe B sind es 3200 Keime, die Zahl halbiert sich jede Stunde.<br>'
     r'a) Nach wie vielen Stunden enthalten beide Proben gleich viele Keime?<br>'
     r'b) Wann enthält Probe A 1000 Keime? Gib die Zeit exakt als Logarithmus an und nenne die beiden ganzen Stunden, zwischen denen sie liegt.',
     r'<p><strong>Ansatz:</strong> \(t\) ist die Zeit in Stunden.</p>\[ A(t) = 50 \cdot 2^t \]\[ B(t) = 3200 \cdot \left(\tfrac{1}{2}\right)^t = 3200 \cdot 2^{-t} \]'
     r'<p>a) Gleichsetzen, durch \(50\) teilen und mit \(2^t\) multiplizieren:</p>\[ 50 \cdot 2^t = 3200 \cdot 2^{-t} \]\[ 2^{2t} = 64 \]\[ 2t = 6 \]\[ t = 3 \]'
     r'<p>Nach 3 Stunden sind es in beiden Proben gleich viele. Kontrolle: \(50 \cdot 8 = 400\) und \(3200 : 8 = 400\).</p>'
     r'<p>b) Zuerst die Potenz allein stellen:</p>\[ 50 \cdot 2^t = 1000 \]\[ 2^t = 20 \]\[ t = \log_2(20) \]'
     r'<p>Weil \(2^4 = 16\) und \(2^5 = 32\) ist, liegt der Zeitpunkt zwischen 4 und 5 Stunden.</p>'),
   ]),

  # ── 2.2-5 Betragsgleichungen ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Betragsgleichungen', PT + '9'), ('Betrag am Graphen', 'praesentationen/betragsfunktionen.html#thema=7')],
    leitprogramm=[('Kapitel 1', LC + '#k1')],
    clips=[('Zwei Fälle statt einem', CL + 's2-2c-betragsgleichungen'),
           ('Zwei, eine oder keine Lösung', CL + 's2-2c-anim-betrags-explorer')],
    themenseite=[('Betragsgleichungen', TC + '#definition'), ('Betrags-Explorer', TC + '#anim-betrags-explorer')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k5'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d im Leitprogramm', LC + '#k1')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', LC + '#k1')],
   verknuepfen=[('Toleranzband in der Fertigung', TC + '#anim-toleranzband'),
                ('Die Waagrechte am W', F6 + '#anim-waagrechte')],
   stufen=[
    (r'Ich kann eine Betragsgleichung als Abstand deuten und damit Lösungen beurteilen.',
     r'Mara löst \(|x - 5| = 8\) so: «\(x - 5 = 8\), also \(x = 13\). Beim Betrag kommt noch das Negative dazu, also \(L = \{-13;\ 13\}\).» Prüfe ihr Ergebnis und erkläre mit dem Abstand auf dem Zahlenstrahl, was richtig ist. Warum hat \(|x + 6| = -2\) keine Lösung?',
     r'<p>Probe mit \(-13\): \(|{-13} - 5| = 18\), nicht \(8\). Das Vorzeichen wechselt nicht bei \(x\), sondern beim ganzen Term \(x - 5\).</p>'
     r'<p>\(|x - 5| = 8\) heisst: \(x\) hat auf dem Zahlenstrahl von \(5\) den Abstand \(8\). Das sind \(5 + 8 = 13\) und \(5 - 8 = -3\).</p>\[ L = \{-3;\ 13\} \]'
     r'<p>\(|x + 6|\) ist der Abstand von \(x\) zu \(-6\). Ein Abstand ist nie negativ, darum ist \(L = \{\,\}\).</p>'),
    (r'Ich kann eine Betragsgleichung lösen, indem ich den Betrag allein stelle und zwei Fälle rechne.',
     r'Bestimme die Lösungsmenge und mach die Probe:\[ 2 \cdot |4x - 6| - 5 = 15 \]',
     r'<p><strong>Ansatz:</strong> Zuerst den Betrag allein stellen.</p>\[ 2 \cdot |4x - 6| = 20 \]\[ |4x - 6| = 10 \]'
     r'<p>Fall 1:</p>\[ 4x - 6 = 10 \]\[ x = 4 \]<p>Fall 2:</p>\[ 4x - 6 = -10 \]\[ x = -1 \]'
     r'<p>Probe: \(2 \cdot |10| - 5 = 15\) und \(2 \cdot |{-10}| - 5 = 15\). Also \(L = \{-1;\ 4\}\).</p>'),
    (r'Ich kann eine Situation mit einem Betrag beschreiben und entscheiden, welche Lösungen sinnvoll sind.',
     r'Eine Drohne startet am Boden und steigt senkrecht mit 2 m/s. Eine Kamera hängt in 30 m Höhe an einem Mast.<br>'
     r'a) Stelle eine Betragsgleichung auf: Wann beträgt der Höhenunterschied zwischen Drohne und Kamera 12 m?<br>'
     r'b) Wann beträgt er 36 m? Warum gibt es hier nur einen Zeitpunkt?',
     r'<p><strong>Ansatz:</strong> Nach \(t\) Sekunden ist die Drohne \(2t\) Meter hoch. Der Höhenunterschied ist \(|2t - 30|\), denn sie kann unter oder über der Kamera sein.</p>'
     r'<p>a)</p>\[ |2t - 30| = 12 \]\[ 2t = 42 \;\text{ oder }\; 2t = 18 \]\[ t = 21 \;\text{ oder }\; t = 9 \]'
     r'<p>Nach 9 s ist die Drohne auf 18 m, also 12 m unter der Kamera. Nach 21 s ist sie auf 42 m, also 12 m darüber.</p>'
     r'<p>b)</p>\[ |2t - 30| = 36 \]\[ 2t = 66 \;\text{ oder }\; 2t = -6 \]\[ t = 33 \;\text{ oder }\; t = -3 \]'
     r'<p>\(t = -3\) liegt vor dem Start und fällt weg. Unter der Kamera ist der Unterschied nie grösser als 30 m, darum gibt es nur den Zeitpunkt nach 33 s.</p>'),
   ]),

  # ── 2.2-6 Polynomgleichungen ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Polynomgleichungen', PT + '10')],
    leitprogramm=[('Kapitel 3', LC + '#k3')],
    clips=[('Nullstellen aus Linearfaktoren', CL + 's3-3-anim-linearfaktoren'),
           ('Numerisch lösen mit dem Rechner', CL + 's2-2c-ti30x-num-solv')],
    themenseite=[('Polynomgleichungen in Produktform', TC + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen.html#k6'), ('Anwendungen', 'lernpfade/gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d im Leitprogramm', LC + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', LC + '#k3'),
                   ('Strategietrainer, Faktorisieren', WZ + 'strategietrainer.html#bereich=fakt')],
   verknuepfen=[('Linearfaktor-Baukasten', F3 + '#anim-linearfaktoren'),
                ('Vielfachheit am Graphen', F3 + '#anim-a2-vielfachheit')],
   verbindet=[('g2.2-2', 'Parameterdiskussion quadratischer Gleichungen')],
   stufen=[
    (r'Ich kann erklären, wann der Satz vom Nullprodukt hilft und wann nicht.',
     r'Welche der beiden Gleichungen kannst du mit dem Satz vom Nullprodukt direkt lösen, welche nicht? Begründe und löse die eine. Warum wäre es ungünstig, dort zuerst auszumultiplizieren?<br>'
     r'(1) \(x(x - 6)(x^2 - 5) = 0\)<br>(2) \(x(x - 6)(x^2 - 5) = 10\)',
     r'<p>Der Satz gilt nur, wenn das Produkt null ist: Dann ist mindestens ein Faktor null. Das passt zu (1). Bei (2) ist das Produkt \(10\), daraus folgt nichts über die einzelnen Faktoren.</p>'
     r'<p>Lösung von (1), jeder Faktor für sich:</p>\[ x = 0 \]\[ x - 6 = 0 \;\Rightarrow\; x = 6 \]\[ x^2 - 5 = 0 \;\Rightarrow\; x = \pm\sqrt{5} \]\[ L = \{-\sqrt{5};\ 0;\ \sqrt{5};\ 6\} \]'
     r'<p>Ausmultipliziert stünde ein Polynom vom Grad 4 da. Dafür müsste man die Faktoren wieder suchen, die man schon hatte.</p>'),
    (r'Ich kann eine Polynomgleichung in Produktform vollständig lösen.',
     r'Bestimme die Lösungsmenge:\[ (2x - 5)(x^2 + 5x - 24)(x^2 + 4) = 0 \]',
     r'<p><strong>Ansatz:</strong> Satz vom Nullprodukt, jeden Faktor null setzen.</p>'
     r'<p>1. Faktor:</p>\[ 2x - 5 = 0 \]\[ x = 2.5 \]'
     r'<p>2. Faktor:</p>\[ x^2 + 5x - 24 = 0 \]\[ (x + 8)(x - 3) = 0 \]\[ x = -8 \;\text{ oder }\; x = 3 \]'
     r'<p>3. Faktor: \(x^2 = -4\) hat keine reelle Lösung.</p>\[ L = \{-8;\ 2.5;\ 3\} \]'
     r'<p>Kontrolle beim 2. Faktor: \(64 - 40 - 24 = 0\) und \(9 + 15 - 24 = 0\).</p>'),
    (r'Ich kann Gleichungen zu vorgegebenen Lösungen bauen und untersuchen, wann Lösungen zusammenfallen.',
     r'a) Gib eine Gleichung 4. Grades in Produktform an, die genau die Lösungen \(-1\) und \(4\) hat.<br>'
     r'b) Für welche Zahlen \(k\) hat \((x - 1)(x^2 - 8x + k) = 0\) genau zwei Lösungen? Gib sie jeweils an.',
     r'<p>a) Zum Beispiel mit einem quadratischen Faktor, der nie null wird:</p>\[ (x + 1)(x - 4)(x^2 + 1) = 0 \]'
     r'<p>Auch \((x + 1)^2(x - 4)^2 = 0\) ist richtig, dort kommt jede Lösung doppelt vor.</p>'
     r'<p>b) Eine Lösung ist immer \(x = 1\). Der quadratische Faktor muss also genau eine neue Lösung liefern. Dafür gibt es zwei Möglichkeiten.</p>'
     r'<p>Er hat nur eine Lösung, die Diskriminante ist null:</p>\[ 64 - 4k = 0 \]\[ k = 16 \]<p>Dann ist \(x^2 - 8x + 16 = (x - 4)^2\) und \(L = \{1;\ 4\}\).</p>'
     r'<p>Er hat zwei Lösungen, aber eine davon ist wieder \(1\):</p>\[ 1 - 8 + k = 0 \]\[ k = 7 \]<p>Dann ist \(x^2 - 8x + 7 = (x - 1)(x - 7)\) und \(L = \{1;\ 7\}\).</p>'),
   ]),
 ]),
]
