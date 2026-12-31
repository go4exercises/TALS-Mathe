"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 2 Gleichungen. Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import bild, schrift

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T1, L1 = 'grundlagen/g2-1-grundlagen.html', 'leitprogramme/gleichungen-grundlagen.html'
TM, LM = 'grundlagen/g2-modellieren.html', 'leitprogramme/modellieren.html'
T2A, L2A = 'grundlagen/g2-2a-lineare-gleichungen.html', 'leitprogramme/lineare-gleichungen.html'
T2B, L2B = 'grundlagen/g2-2b-quadratische-gleichungen.html', 'leitprogramme/quadratische-gleichungen.html'
T3, L3 = 'grundlagen/g2-3-lineare-gleichungssysteme.html', 'leitprogramme/gleichungssysteme.html'
F1, F3 = 'grundlagen/g3-1-grundlagen.html', 'grundlagen/g3-3-quadratische-funktionen.html'


def geraden(alt, fenster, kurven, punkte, namen, e=24):
    """bild() mit angeschriebenen Geraden; namen: (x, y, Text) in Koordinaten."""
    t = ''.join(schrift(12 + (x - fenster[0]) * e, 12 + (fenster[3] - y) * e, n, '#1a4f8a') for x, y, n in namen)
    return bild(alt, fenster, kurven, punkte, einheit=(e, e)).replace('</svg>', t + '</svg>')


TEIL = [
 dict(nr='2.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 2.1-1 Sachverhalte formulieren ───────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Grundlagen, Kapitel 4', L1 + '#k4'), ('Grundlagen, Kapitel 5', L1 + '#k5'),
                  ('Modellieren, Kapitel 3', LM + '#k3')],
    clips=[('Von der Textaufgabe zur Gleichung', CL + 'g2-1-textaufgabe-in-gleichung'),
           ('Zuerst deklarieren, dann bilanzieren', CL + 'g2-M-deklarieren-bilanzieren')],
    themenseite=[('Sachverhalte formulieren', T1 + '#formulieren'),
                 ('Ungleichungen formulieren', T1 + '#ungleichungen-formulieren'),
                 ('Technische Sachverhalte', TM + '#technik')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/gleichungen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4d im Leitprogramm', L1 + '#k4'),
              ('Aufgaben 5a bis 5d im Leitprogramm', L1 + '#k5')],
   automatisieren=[('Ansatz-Trainer', TM + '#trainer'),
                   ('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Kinobillette als System', T3 + '#anim-kino'),
                ('Budget: Gleichung am Graphen', T2A + '#anim-budget')],
   verbindet=[('g2.3-1', 'Lineare Gleichungssysteme lösen')],
   stufen=[
    (r'Ich kann prüfen, ob ein Ansatz zum Text passt, und falsche Ansätze berichtigen.',
     r'Welche Ansätze stimmen? Berichtige die falschen und erkläre den Fehler.<br>'
     r'(1) In einem Kühler ist viermal so viel Wasser (\(w\) Liter) wie Frostschutz (\(f\) Liter): \(4w = f\).<br>'
     r'(2) Die Kraft \(F\) (in kN) einer Presse darf höchstens 80 kN betragen: \(F \leq 80\).<br>'
     r'(3) Von einem Kabel der Länge \(l\) (in m) schneidet man 3 Stücke zu je 2.5 m ab. Mindestens 10 m bleiben übrig: \(3 \cdot 2.5 - l \geq 10\).',
     r'<p>(1) ist falsch. Setz zur Kontrolle Zahlen ein: Bei 2 Litern Frostschutz sind es 8 Liter Wasser, aber \(4 \cdot 8 \neq 2\). Der Faktor 4 gehört zur kleineren Menge:</p>\[ w = 4f \]'
     r'<p>(2) stimmt: «höchstens» schliesst 80 ein, darum \(\leq\).</p>'
     r'<p>(3) ist falsch. Vom Ganzen wird das Abgeschnittene weggenommen, nicht umgekehrt:</p>\[ l - 3 \cdot 2.5 \geq 10 \]'),
    (r'Ich kann zu einem technischen Sachverhalt eine Gleichung, eine Ungleichung und ein Gleichungssystem aufstellen.',
     r'Auf einer Rolle für den 3D-Drucker sind 750 g Filament. Ein Gehäuse braucht 42 g, ein Deckel 15 g. Stelle zu jeder Situation den Ansatz auf. Lösen musst du ihn nicht.<br>'
     r'(1) Nach \(n\) Gehäusen sind noch 288 g auf der Rolle.<br>'
     r'(2) Man druckt 6 Gehäuse und dann \(d\) Deckel. Mindestens 60 g sollen übrig bleiben.<br>'
     r'(3) Man druckt \(x\) Gehäuse und \(y\) Deckel, zusammen 20 Teile. Sie verbrauchen 543 g.',
     r'<p><strong>Ansatz:</strong> Rest gleich Anfang minus Verbrauch, alles in Gramm.</p>'
     r'<p>(1) Gleichung:</p>\[ 750 - 42n = 288 \]'
     r'<p>(2) Ungleichung, «mindestens» heisst \(\geq\):</p>\[ 750 - 6 \cdot 42 - 15d \geq 60 \]'
     r'<p>(3) Gleichungssystem, eine Gleichung für die Anzahl und eine für die Masse:</p>\[ \begin{cases} x + y = 20 \\ 42x + 15y = 543 \end{cases} \]'
     r'<p>Zur Kontrolle, falls du doch gelöst hast: \(n = 11\), \(d \leq 29.2\) (also höchstens 29 Deckel), \(x = 9\) und \(y = 11\).</p>'),
    (r'Ich kann eine Bedingung aus dem Text so umschreiben, dass nur noch eine Variable vorkommt, und damit einen Plan beurteilen.',
     r'Zwei Förderbänder verladen 162 t Kies. Band A schafft 12 t pro Stunde und kostet 40 CHF pro Stunde, Band B schafft 18 t und kostet 70 CHF pro Stunde. Sie laufen nacheinander, zusammen genau 10 Stunden.<br>'
     r'a) Stelle ein Gleichungssystem für die Laufzeiten \(x\) (Band A) und \(y\) (Band B) auf und löse es.<br>'
     r'b) Das Verladen darf höchstens 550 CHF kosten. Schreibe diese Bedingung als Ungleichung, in der nur \(y\) vorkommt. Hält der Plan aus a) sie ein?',
     r'<p><strong>Ansatz:</strong> a) eine Gleichung für die Zeit, eine für die Masse.</p>\[ \begin{cases} x + y = 10 \\ 12x + 18y = 162 \end{cases} \]'
     r'<p>Mit \(x = 10 - y\):</p>\[ 12(10 - y) + 18y = 162 \]\[ 120 + 6y = 162 \]\[ y = 7, \quad x = 3 \]'
     r'<p>Band A läuft 3 Stunden, Band B 7 Stunden. Kontrolle: \(12 \cdot 3 + 18 \cdot 7 = 36 + 126 = 162\).</p>'
     r'<p>b) Die Kosten sind \(40x + 70y\), wieder mit \(x = 10 - y\):</p>\[ 40(10 - y) + 70y \leq 550 \]\[ 400 + 30y \leq 550 \]\[ y \leq 5 \]'
     r'<p>Band B dürfte höchstens 5 Stunden laufen. Der Plan braucht 7 Stunden und kostet 610 CHF, er hält die Bedingung also nicht ein.</p>'),
   ]),

  # ── 2.1-2 Äquivalenz erklären und anwenden ───────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L1 + '#k2')],
    clips=[('Was die Lösungsmenge erhält', CL + 'g2-1-aequivalenzumformungen'),
           ('Umformen an der Waage', CL + 'g2-1-anim-umformungen')],
    themenseite=[('Äquivalenz', T1 + '#aequivalenz'), ('Umformungen ausprobieren', T1 + '#anim-umformungen'),
                 ('Nach einer Grösse auflösen', T2A + '#parameter')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen-grundlagen.html#k2'), ('Anwendungen', 'lernpfade/gleichungen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2d im Leitprogramm', L1 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L1 + '#k2'),
                   ('Strategietrainer, lineare Gleichungen', WZ + 'strategietrainer.html#bereich=lin')],
   verknuepfen=[('Ungleichungen: das Zeichen kippt', T2A + '#anim-vorzeichenkipp'),
                ('Waage-Modell im Schwerpunktfach', 'schwerpunkt/s2-1-grundlagen.html#anim-waage')],
   stufen=[
    (r'Ich kann erklären, wann zwei Gleichungen äquivalent sind.',
     r'Erkläre in einem Satz, was «äquivalent» heisst. Welche dieser Gleichungen sind äquivalent zu \(3x = 12\)? Begründe jedes Mal.<br>'
     r'(1) \(3x - 5 = 7\)<br>(2) \(x^2 = 16\)<br>(3) \(x \cdot (x - 4) = 0\)<br>(4) \(0.5x = 2\)',
     r'<p>Zwei Gleichungen sind äquivalent, wenn sie dieselbe Lösungsmenge haben. \(3x = 12\) hat \(\mathbb{L} = \{4\}\).</p>'
     r'<p>(1) \(\mathbb{L} = \{4\}\): äquivalent, beidseitig wurde 5 subtrahiert.</p>'
     r'<p>(2) \(\mathbb{L} = \{-4;\ 4\}\): nicht äquivalent, \(-4\) ist dazugekommen.</p>'
     r'<p>(3) \(\mathbb{L} = \{0;\ 4\}\): nicht äquivalent, \(0\) ist dazugekommen.</p>'
     r'<p>(4) \(\mathbb{L} = \{4\}\): äquivalent, beidseitig wurde durch 6 geteilt.</p>'),
    (r'Ich kann eine Gleichung mit Äquivalenzumformungen lösen und jeden Schritt benennen.',
     r'Löse \(2(3x - 4) = x + 17\). Schreib zu jeder Äquivalenzumformung die Operation dazu. Bei welchem Schritt formst du nur einen Term um, statt beide Seiten zu verändern?',
     r'<p><strong>Ansatz:</strong> Klammer auflösen, dann \(x\) allein stellen.</p>\[ 2(3x - 4) = x + 17 \]\[ 6x - 8 = x + 17 \quad \mid -x \]\[ 5x - 8 = 17 \quad \mid +8 \]\[ 5x = 25 \quad \mid\; {:}\,5 \]\[ x = 5 \]'
     r'<p>Der erste Schritt ist eine Termumformung: Die Klammer wird aufgelöst, beide Seiten behalten ihren Wert. Danach wird jedes Mal auf beiden Seiten dasselbe getan.</p>'
     r'<p>Probe: links \(2(15 - 4) = 22\), rechts \(5 + 17 = 22\). Also \(\mathbb{L} = \{5\}\).</p>'),
    (r'Ich kann an der Lösungsmenge zeigen, ob ein Schritt erlaubt ist, und selbst äquivalente Gleichungen herstellen.',
     r'a) Für welche Zahl \(a\) ist \(2x + a = 11\) äquivalent zu \(5x - 4 = 3x + 2\)?<br>'
     r'b) Jonas multipliziert beide Seiten von \(x = 3\) mit \((x + 2)\). Zeige, dass das keine Äquivalenzumformung ist.<br>'
     r'c) Gib einen Term mit \(x\) an, mit dem Jonas multiplizieren dürfte. Begründe.',
     r'<p>a) Zuerst die zweite Gleichung lösen, dann die Lösung in die erste einsetzen:</p>\[ 5x - 4 = 3x + 2 \]\[ 2x = 6 \]\[ x = 3 \]\[ 2 \cdot 3 + a = 11 \]\[ a = 5 \]'
     r'<p>Kontrolle: \(2x + 5 = 11\) hat genau die Lösung \(3\).</p>'
     r'<p>b) Die neue Gleichung ist \(x(x + 2) = 3(x + 2)\). Für \(x = -2\) steht da \(0 = 0\), also ist auch \(-2\) eine Lösung. Aus \(\{3\}\) wird \(\{-2;\ 3\}\).</p>'
     r'<p>c) Sicher erlaubt ist ein Term, der für kein \(x\) null wird, zum Beispiel \(x^2 + 1\). Er ist immer mindestens \(1\), darum kommt keine Lösung dazu.</p>'),
   ]),

  # ── 2.1-3 Typ bestimmen, lösen, überprüfen ───────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 3', L1 + '#k3')],
    clips=[('Eine Gleichung ist eine Waage', CL + 'g2-1-anim-waage'),
           ('Erst Definitionsmenge, dann rechnen', CL + 'g2-2b-bruchgleichung-definitionsmenge')],
    themenseite=[('Gleichungstypen', T1 + '#typen'), ('Lösen und Probe', T1 + '#loesen-probe')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungen-grundlagen.html#k3'), ('Anwendungen', 'lernpfade/gleichungen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3e im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L1 + '#k3'),
                   ('Strategietrainer, Bruchgleichungen', WZ + 'strategietrainer.html#bereich=bruchgl')],
   verknuepfen=[('Gleichung als Schnittpunkt', F1 + '#anim-schnittpunkte'),
                ('Scheinlösung im Bild', 'schwerpunkt/s2-1-grundlagen.html#anim-scheinloesung')],
   verbindet=[('g2.2-2', 'Quadratische Gleichungen lösen')],
   stufen=[
    (r'Ich kann den Typ einer Gleichung bestimmen und sagen, worauf ich beim Lösen achten muss.',
     r'Bestimme den Typ jeder Gleichung und nenne den ersten Schritt. Bei welchen muss man die Definitionsmenge beachten oder die Probe machen, weil ein Kandidat falsch sein kann?'
     r'<p>(1) \(\dfrac{15}{x} = x + 2\)</p><p>(2) \(x(x - 5) = x^2 + 20\)<br>(3) \(\sqrt{x - 3} = x - 9\)<br>(4) \(3(x + 2) = x^2\)</p>',
     r'<p>(1) Bruchgleichung, \(x\) steht im Nenner. Zuerst \(\mathbb{D} = \mathbb{R} \setminus \{0\}\) notieren, dann mit \(x\) multiplizieren.</p>'
     r'<p>(2) Linear, auch wenn man \(x^2\) sieht. Ausmultiplizieren gibt \(x^2 - 5x = x^2 + 20\), und \(x^2\) fällt weg.</p>'
     r'<p>(3) Wurzelgleichung. Die Wurzel steht schon allein, also beidseitig quadrieren.</p>'
     r'<p>(4) Quadratisch. Alles auf eine Seite bringen: \(x^2 - 3x - 6 = 0\).</p>'
     r'<p>Bei (1) muss man die Definitionsmenge beachten, weil der Nenner nicht null sein darf. Bei (3) braucht es die Probe, weil beim Quadrieren falsche Kandidaten dazukommen können. Hier ist \(7\) so ein Kandidat: \(\sqrt{4} = 2\), aber \(7 - 9 = -2\). Bei (2) und (4) dient die Probe nur dazu, Rechenfehler zu finden.</p>'),
    (r'Ich kann eine Gleichung passend zu ihrem Typ lösen und das Ergebnis überprüfen.',
     r'Bestimme den Typ, löse die Gleichung und prüfe jeden Kandidaten.<br>(1) \(14 - 3(x - 2) = 2x + 5\)<br>(2) \(\sqrt{x + 10} = x - 2\)',
     r'<p>(1) Linear. Klammer auflösen und ordnen:</p>\[ 14 - 3x + 6 = 2x + 5 \]\[ 15 = 5x \]\[ x = 3 \]'
     r'<p>Probe: links \(14 - 3 \cdot 1 = 11\), rechts \(6 + 5 = 11\). \(\mathbb{L} = \{3\}\)</p>'
     r'<p>(2) Wurzelgleichung. Beidseitig quadrieren:</p>\[ x + 10 = x^2 - 4x + 4 \]\[ x^2 - 5x - 6 = 0 \]\[ (x - 6)(x + 1) = 0 \]'
     r'<p>Kandidaten sind \(6\) und \(-1\). Probe mit \(6\): \(\sqrt{16} = 4\) und \(6 - 2 = 4\), stimmt. Probe mit \(-1\): \(\sqrt{9} = 3\), aber \(-1 - 2 = -3\), stimmt nicht.</p><p>\(-1\) ist eine Scheinlösung, also \(\mathbb{L} = \{6\}\).</p>'),
    (r'Ich kann eine Gleichung zu einer vorgegebenen Lösung ergänzen und entscheiden, ob es weitere Lösungen gibt.',
     r'Die Gleichung \(\sqrt{2x + c} = x - 1\) soll die Lösung \(x = 4\) haben. Bestimme die Zahl \(c\). Hat die Gleichung mit diesem \(c\) noch eine zweite Lösung?',
     r'<p><strong>Ansatz:</strong> Eine Lösung erfüllt die Gleichung, also \(x = 4\) einsetzen.</p>\[ \sqrt{8 + c} = 3 \]\[ 8 + c = 9 \]\[ c = 1 \]'
     r'<p>Jetzt \(\sqrt{2x + 1} = x - 1\) ganz lösen, zuerst quadrieren:</p>\[ 2x + 1 = x^2 - 2x + 1 \]\[ 0 = x^2 - 4x \]\[ 0 = x(x - 4) \]'
     r'<p>Zweiter Kandidat ist \(x = 0\). Probe: \(\sqrt{1} = 1\), aber \(0 - 1 = -1\). Er ist eine Scheinlösung. Es gibt keine zweite Lösung, \(\mathbb{L} = \{4\}\).</p>'),
   ]),
 ]),

 dict(nr='2.2', titel='Lineare und quadratische Gleichungen', seite=[T2A, T2B], kompetenzen=[

  # ── 2.2-1 Lineare Gleichungen ────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2A + '#k1'), ('Kapitel 2', L2A + '#k2'), ('Kapitel 5', L2A + '#k5')],
    clips=[('Nennerfrei mit dem kgV', CL + 'g2-2a-kgv-nennerfrei'),
           ('Parameter: der Sonderwert entscheidet', CL + 'g2-2a-anim-parameter')],
    themenseite=[('Lösungsverfahren', T2A + '#verfahren'), ('Spezialfälle', T2A + '#spezialfaelle'),
                 ('Parameterdiskussion', T2A + '#parameter'), ('Vom Text zur Gleichung', TM + '#definition'),
                 ('Zahlenrätsel', TM + '#zahlen'), ('Mischen', TM + '#mischen')]),
   lernpfad=[('Lernpfad', 'lernpfade/lineare-quadratische-gleichungen.html#k1'), ('Anwendungen', 'lernpfade/lineare-quadratische-gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L2A + '#k2'),
              ('Aufgaben 5a bis 5d im Leitprogramm', L2A + '#k5')],
   automatisieren=[('Strategietrainer, lineare Gleichungen', WZ + 'strategietrainer.html#bereich=lin'),
                   ('Zufallsübungen zu Kapitel 5', L2A + '#k5')],
   verknuepfen=[('Die Lösung als Nullstelle', T2A + '#anim-darstellungen'),
                ('Nullstelle einer Geraden', 'grundlagen/g3-2-lineare-funktionen.html#steigung')],
   stufen=[
    (r'Ich kann zwei Lösungswege erklären und sagen, wann welcher günstig ist.',
     r'Löse \(4(x - 3) = 20\) auf zwei Wegen: einmal zuerst ausmultiplizieren, einmal zuerst durch 4 teilen. Warum sind beide Wege richtig? Welchen Weg wählst du bei \(4(x - 3) = 2x + 6\)? Begründe und löse auch diese Gleichung.',
     r'<p>Weg 1, zuerst ausmultiplizieren:</p>\[ 4x - 12 = 20 \]\[ 4x = 32 \]\[ x = 8 \]'
     r'<p>Weg 2, zuerst durch 4 teilen:</p>\[ x - 3 = 5 \]\[ x = 8 \]'
     r'<p>Beide Wege sind richtig. Ausmultiplizieren ändert den Wert des Terms nicht, und beidseitig durch 4 teilen ist eine Äquivalenzumformung.</p>'
     r'<p>Bei \(4(x - 3) = 2x + 6\) ist Weg 1 günstiger. Teilen durch 4 gäbe rechts Brüche: \(\frac{1}{2}x + \frac{3}{2}\).</p>\[ 4x - 12 = 2x + 6 \]\[ 2x = 18 \]\[ x = 9 \]'
     r'<p>Probe: \(4 \cdot 6 = 24\) und \(2 \cdot 9 + 6 = 24\).</p>'),
    (r'Ich kann eine lineare Gleichung mit Klammern und Brüchen sicher lösen.',
     r'Löse die Gleichung und mach die Probe:\[ \frac{x + 1}{3} - \frac{x - 2}{4} = 2 \]',
     r'<p><strong>Ansatz:</strong> Beidseitig mit dem Hauptnenner \(12\) multiplizieren.</p>\[ 4(x + 1) - 3(x - 2) = 24 \]\[ 4x + 4 - 3x + 6 = 24 \]\[ x + 10 = 24 \]\[ x = 14 \]'
     r'<p>Das Minus vor dem zweiten Bruch gilt für den ganzen Zähler, darum \(+6\).</p><p>Probe: \(\frac{15}{3} - \frac{12}{4} = 5 - 3 = 2\). Also \(\mathbb{L} = \{14\}\).</p>'),
    (r'Ich kann eine lineare Gleichung mit Parameter für alle Werte des Parameters lösen.',
     r'Gegeben ist \(a(x - 2) = 3x + 6\) mit \(a \in \mathbb{R}\).<br>a) Löse nach \(x\) auf und bestimme die Lösungsmenge für jeden Wert von \(a\).<br>b) Für welches \(a\) ist \(x = 4\) die Lösung?',
     r'<p><strong>Ansatz:</strong> Alle Terme mit \(x\) auf eine Seite, dann \(x\) ausklammern.</p>\[ ax - 2a = 3x + 6 \]\[ ax - 3x = 2a + 6 \]\[ (a - 3)x = 2a + 6 \]'
     r'<p>a) Durch \((a - 3)\) darf man nur teilen, wenn \(a \neq 3\) ist.</p>'
     r'<p>Fall \(a \neq 3\):</p>\[ \mathbb{L} = \left\{ \frac{2a + 6}{a - 3} \right\} \]'
     r'<p>Fall \(a = 3\): Es steht \(0 \cdot x = 12\) da, eine falsche Aussage. \(\mathbb{L} = \{\,\}\)</p>'
     r'<p>b) \(x = 4\) in die Ausgangsgleichung einsetzen:</p>\[ 2a = 18 \]\[ a = 9 \]'
     r'<p>Kontrolle mit der Formel: \(\frac{2 \cdot 9 + 6}{9 - 3} = \frac{24}{6} = 4\).</p>'),
   ]),

  # ── 2.2-2 Quadratische Gleichungen ───────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 3', L2B + '#k3'), ('Kapitel 4', L2B + '#k4'), ('Kapitel 5', L2B + '#k5')],
    clips=[('Die Mitternachtsformel anwenden', CL + 'g2-2b-mitternachtsformel'),
           ('Was der Parameter entscheidet', CL + 'g2-2b-quadratische-parametergleichung')],
    themenseite=[('Welches Verfahren wann?', T2B + '#verfahren'), ('Diskriminante', T2B + '#diskriminante'),
                 ('Parameterdiskussion', T2B + '#parameter')]),
   lernpfad=[('Lernpfad', 'lernpfade/lineare-quadratische-gleichungen.html#k2'), ('Anwendungen', 'lernpfade/lineare-quadratische-gleichungen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L2B + '#k4'),
              ('Aufgaben 5a bis 5d im Leitprogramm', L2B + '#k5')],
   automatisieren=[('Strategietrainer, quadratisch', WZ + 'strategietrainer.html#bereich=quad'),
                   ('Parametertrainer, Anzahl Lösungen', WZ + 'parametertrainer.html#thema=anzahl')],
   verknuepfen=[('Diskriminante und Parabel', F3 + '#anim-diskriminante'),
                ('Annas Velofahrt', T2B + '#anim-velo')],
   stufen=[
    (r'Ich kann erklären, warum ein Verfahren passt oder nicht passt.',
     r'Ali löst \((x - 3)(x + 2) = 14\) so: «\(x - 3 = 14\) oder \(x + 2 = 14\), also \(x = 17\) oder \(x = 12\).» Warum geht das nicht? Löse die Gleichung richtig und nenne ein zweites Verfahren, das auch zum Ziel führt.',
     r'<p>Aus einem Produkt kann man nur dann auf die Faktoren schliessen, wenn es null ist. Ein Produkt mit dem Wert 14 hat viele mögliche Faktoren, zum Beispiel \(2 \cdot 7\).</p>'
     r'<p>Richtig: ausmultiplizieren und alles auf eine Seite bringen.</p>\[ x^2 - x - 6 = 14 \]\[ x^2 - x - 20 = 0 \]\[ (x - 5)(x + 4) = 0 \]'
     r'<p>Also \(\mathbb{L} = \{-4;\ 5\}\). Probe: \(2 \cdot 7 = 14\) und \((-7) \cdot (-2) = 14\).</p>'
     r'<p>Statt zu faktorisieren kann man die Mitternachtsformel nehmen, mit \(D = 1 + 80 = 81\). Auch quadratisches Ergänzen geht.</p>'),
    (r'Ich kann quadratische Gleichungen mit einem passenden Verfahren lösen.',
     r'Löse beide Gleichungen mit einem Verfahren deiner Wahl. Begründe die Wahl in einem Satz.<br>(1) \(x^2 + 4x = 45\)<br>(2) \(2x^2 - 9x + 4 = 0\)',
     r'<p>(1) Faktorisieren, weil man die Zahlen schnell sieht: Produkt \(-45\), Summe \(4\).</p>\[ x^2 + 4x - 45 = 0 \]\[ (x + 9)(x - 5) = 0 \]'
     r'<p>\(\mathbb{L} = \{-9;\ 5\}\). Probe: \(81 - 36 = 45\) und \(25 + 20 = 45\).</p>'
     r'<p>(2) Mitternachtsformel, weil vor \(x^2\) eine 2 steht und man keine Zerlegung sofort sieht.</p>\[ D = 81 - 4 \cdot 2 \cdot 4 = 49 \]\[ x_{1,2} = \frac{9 \pm 7}{4} \]'
     r'<p>\(\mathbb{L} = \left\{\frac{1}{2};\ 4\right\}\). Probe: \(\frac{1}{2} - \frac{9}{2} + 4 = 0\) und \(32 - 36 + 4 = 0\).</p>'),
    (r'Ich kann mit der Diskriminante herausfinden, für welche Parameterwerte es zwei, eine oder keine Lösung gibt.',
     r'Für welche \(k \in \mathbb{R}\) hat \(x^2 - 2kx + k + 6 = 0\) zwei Lösungen, genau eine oder keine? Gib die Lösung überall dort an, wo es genau eine gibt.',
     r'<p><strong>Ansatz:</strong> Das Vorzeichen der Diskriminante untersuchen, mit \(a = 1\), \(b = -2k\) und \(c = k + 6\).</p>\[ D = (-2k)^2 - 4(k + 6) \]\[ D = 4k^2 - 4k - 24 \]\[ D = 4(k - 3)(k + 2) \]'
     r'<p>\(D\) ist null für \(k = 3\) und \(k = -2\). Als Funktion von \(k\) ist \(D\) eine nach oben geöffnete Parabel, darum gilt:</p>'
     r'<p>Zwei Lösungen für \(k \lt -2\) oder \(k \gt 3\), keine Lösung für \(-2 \lt k \lt 3\).</p>'
     r'<p>Genau eine Lösung für \(k = -2\) und \(k = 3\), nämlich</p>\[ x = \frac{2k}{2} = k \]'
     r'<p>Kontrolle: \(k = 3\) gibt \(x^2 - 6x + 9 = (x - 3)^2\), Lösung \(3\). \(k = -2\) gibt \(x^2 + 4x + 4 = (x + 2)^2\), Lösung \(-2\).</p>'),
   ]),
 ]),

 dict(nr='2.3', titel='Lineare Gleichungssysteme', seite=T3, kompetenzen=[

  # ── 2.3-1 LGS lösen ──────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L3 + '#k2'), ('Kapitel 3', L3 + '#k3'), ('Kapitel 5', L3 + '#k5')],
    clips=[('Additionsverfahren', CL + 'g2-3-additionsverfahren'),
           ('Drei Variablen auf zwei zurückführen', CL + 'g2-3-drei-variablen')],
    themenseite=[('Die drei Verfahren', T3 + '#anim-verfahren'), ('Drei Variablen', T3 + '#dreidim'), ('Vom Text zum System', TM + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungssysteme.html#k1'), ('Anwendungen', 'lernpfade/gleichungssysteme.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3e im Leitprogramm', L3 + '#k3'),
              ('Aufgaben 5a bis 5c im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Systemtrainer, zwei Variablen', WZ + 'systemtrainer.html#thema=zwei'),
                   ('Systemtrainer, drei Variablen', WZ + 'systemtrainer.html#thema=drei')],
   verknuepfen=[('Mischen und Verteilen', TM + '#mischen'),
                ('Der Schnittpunkt als Lösung', T3 + '#anim-darstellungen')],
   verbindet=[('g2.1-1', 'Sachverhalte formulieren')],
   stufen=[
    (r'Ich kann erklären, wie ein Verfahren eine Variable eliminiert, und Fehler finden.',
     r'Gegeben ist das System\[ \begin{cases} 3x - y = 4 & \text{(I)} \\ 2x + 5y = 14 & \text{(II)} \end{cases} \]'
     r'Paul löst (I) nach \(y\) auf und erhält \(y = 3x - 4\). Das setzt er in (I) ein, es bleibt \(4 = 4\). Er folgert: «unendlich viele Lösungen». Was hat er falsch gemacht, und warum sagt \(4 = 4\) hier nichts über das System? Löse richtig.',
     r'<p>Paul hat \(y = 3x - 4\) in dieselbe Gleichung eingesetzt, aus der er es gewonnen hat. Das gibt immer eine wahre Aussage. Die Gleichung (II) hat er gar nicht benutzt.</p>'
     r'<p>Richtig ist Einsetzen in (II):</p>\[ 2x + 5(3x - 4) = 14 \]\[ 17x - 20 = 14 \]\[ x = 2 \]\[ y = 3 \cdot 2 - 4 = 2 \]'
     r'<p>Probe: (I) \(6 - 2 = 4\), (II) \(4 + 10 = 14\). Also \(\mathbb{L} = \{(2 \mid 2)\}\).</p>'),
    (r'Ich kann ein System mit drei Variablen von Hand lösen.',
     r'Löse das Gleichungssystem und mach die Probe:\[ \begin{cases} x + 2y + z = 3 & \text{(I)} \\ 2x - y - z = 2 & \text{(II)} \\ 3x + y + 2z = 11 & \text{(III)} \end{cases} \]',
     r'<p><strong>Ansatz:</strong> \(z\) zweimal eliminieren, dann bleibt ein System mit zwei Variablen.</p>'
     r'<p>(I) + (II):</p>\[ 3x + y = 5 \]<p>(III) + 2 · (II):</p>\[ 7x - y = 15 \]'
     r'<p>Beide addieren:</p>\[ 10x = 20 \]\[ x = 2 \]\[ y = 5 - 3 \cdot 2 = -1 \]'
     r'<p>In (I): \(2 - 2 + z = 3\), also \(z = 3\).</p>'
     r'<p>Probe: (I) \(2 - 2 + 3 = 3\), (II) \(4 + 1 - 3 = 2\), (III) \(6 - 1 + 6 = 11\).</p>\[ \mathbb{L} = \{(2 \mid -1 \mid 3)\} \]'),
    (r'Ich kann eine Situation mit drei Unbekannten als System lösen und das Ergebnis an einer weiteren Angabe prüfen.',
     r'Eine Waage zeigt erst ab 10 kg etwas an. Drei Bauteile A, B und C werden darum paarweise gewogen: A und B zusammen 17 kg, B und C zusammen 20 kg, A und C zusammen 13 kg. Wie schwer ist jedes Bauteil? Alle drei zusammen zeigen 26 kg an. Was schliesst du daraus?',
     r'<p><strong>Ansatz:</strong> \(a\), \(b\), \(c\) sind die Massen in kg.</p>\[ \begin{cases} a + b = 17 & \text{(I)} \\ b + c = 20 & \text{(II)} \\ a + c = 13 & \text{(III)} \end{cases} \]'
     r'<p>(I) − (II) eliminiert \(b\):</p>\[ a - c = -3 \]<p>Dazu (III) addieren:</p>\[ 2a = 10 \]\[ a = 5 \]'
     r'<p>Damit \(b = 17 - 5 = 12\) und \(c = 13 - 5 = 8\). Probe in (II): \(12 + 8 = 20\).</p>'
     r'<p>A wiegt 5 kg, B 12 kg und C 8 kg, zusammen 25 kg. Die vierte Messung zeigt 26 kg. Die vier Angaben passen also nicht genau zusammen: Mindestens eine Messung ist ungenau oder falsch.</p>'),
   ]),

  # ── 2.3-2 Lösungsmenge grafisch ──────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 4', L3 + '#k4')],
    clips=[('Der Schnittpunkt ist die Lösung', CL + 'g2-3-grafisch'),
           ('Schneidend, parallel, identisch', CL + 'g2-3-anim-loesungsfaelle')],
    themenseite=[('Darstellungen', T3 + '#darstellungen'), ('Lösungsfälle', T3 + '#loesungsfaelle')]),
   lernpfad=[('Lernpfad', 'lernpfade/gleichungssysteme.html#k2'), ('Anwendungen', 'lernpfade/gleichungssysteme.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e im Leitprogramm', L3 + '#k1'),
              ('Aufgaben 4a bis 4d im Leitprogramm', L3 + '#k4')],
   automatisieren=[('Systemtrainer, Lage der Geraden', WZ + 'systemtrainer.html#thema=lage'),
                   ('Zufallsübungen zu Kapitel 4', L3 + '#k4')],
   verknuepfen=[('Geradenbüschel mit Parameter', T3 + '#anim-bueschel'),
                ('Schnittpunkte von Graphen', F1 + '#anim-schnittpunkte')],
   verbindet=[('g3.2-2', 'Steigung und Achsenabschnitt deuten')],
   stufen=[
    (r'Ich kann erklären, was ein Punkt im Bild mit den beiden Gleichungen zu tun hat.',
     r'Das Bild zeigt die Geraden zu (I) \(y = \frac{1}{2}x + 1\) und (II) \(y = -x + 4\). Welche Gleichungen erfüllt \(P(4 \mid 3)\), welche \(Q(1 \mid 3)\), welche der Ursprung? Lies die Lösungsmenge des Systems ab. Warum kann es keine zweite Lösung geben?'
     + geraden('Zwei Geraden (I) und (II) im Koordinatensystem, dazu die Punkte P(4 | 3) und Q(1 | 3)', (-2, 6, -1, 5),
               [lambda x: 0.5 * x + 1, lambda x: -x + 4], [(4, 3, 'P', 6, 14), (1, 3, 'Q', 6, -5)], [(5.5, 4.2, '(I)'), (4.5, 0.4, '(II)')], 28),
     r'<p>\(P\) liegt nur auf der Geraden (I), seine Koordinaten erfüllen also nur (I): \(\frac{1}{2} \cdot 4 + 1 = 3\).</p>'
     r'<p>\(Q\) liegt nur auf der Geraden (II) und erfüllt nur (II): \(-1 + 4 = 3\).</p>'
     r'<p>Der Ursprung liegt auf keiner Geraden und erfüllt keine der Gleichungen.</p>'
     r'<p>Beide Gleichungen erfüllt nur der Schnittpunkt:</p>\[ \mathbb{L} = \{(2 \mid 2)\} \]'
     r'<p>Zwei Geraden mit verschiedener Steigung schneiden sich in genau einem Punkt. Darum gibt es keine zweite Lösung.</p>'),
    (r'Ich kann ein System zeichnen, die Lösung ablesen und rechnerisch bestätigen.',
     r'Löse das System grafisch und bestätige die Lösung mit der Probe:\[ \begin{cases} x + 2y = 4 & \text{(I)} \\ 3x - 2y = -12 & \text{(II)} \end{cases} \]',
     r'<p><strong>Ansatz:</strong> Beide Gleichungen nach \(y\) auflösen, dann zeichnen.</p>\[ \text{(I)} \quad y = -0.5x + 2 \]\[ \text{(II)} \quad y = 1.5x + 6 \]'
     + geraden('Fallende Gerade durch (0 | 2) und steigende Gerade durch (−4 | 0), Schnittpunkt (−2 | 3)', (-5, 4, -1, 6),
               [lambda x: -0.5 * x + 2, lambda x: 1.5 * x + 6], [(-2, 3)], [(2.6, 1.3, '(I)'), (-4.4, 1.2, '(II)')])
     + r'<p>Der Schnittpunkt ist \((-2 \mid 3)\).</p><p>Probe: (I) \(-2 + 6 = 4\), (II) \(-6 - 6 = -12\). Beide stimmen.</p>\[ \mathbb{L} = \{(-2 \mid 3)\} \]'),
    (r'Ich kann zu einem gewünschten Lösungsfall eine passende zweite Gerade angeben.',
     r'Die erste Gleichung ist \(2x - 3y = 6\). Die zweite heisst \(-4x + by = c\). Bestimme jeweils passende Zahlen \(b\) und \(c\) und begründe mit der Lage der Geraden.<br>'
     r'(1) Das System hat keine Lösung.<br>(2) Das System hat unendlich viele Lösungen.<br>(3) Die einzige Lösung ist \((0 \mid -2)\).',
     r'<p>Die erste Gerade ist \(y = \frac{2}{3}x - 2\). Beidseitig mal \(-2\) wird ihre Gleichung zu \(-4x + 6y = -12\).</p>'
     r'<p>(1) Die Geraden müssen parallel und verschieden sein. Dieselbe Steigung gibt es mit \(b = 6\), und \(c\) darf jede Zahl ausser \(-12\) sein, zum Beispiel \(c = 0\).</p>'
     r'<p>(2) Beide Gleichungen müssen dieselbe Gerade beschreiben: \(b = 6\) und \(c = -12\).</p>'
     r'<p>(3) \((0 \mid -2)\) liegt auf der ersten Geraden, denn \(0 + 6 = 6\). Auf der zweiten liegt der Punkt, wenn \(-2b = c\) ist. Dazu muss die Steigung verschieden sein, also \(b \neq 6\). Zum Beispiel \(b = 1\) und \(c = -2\).</p>'
     r'<p>Kontrolle zu (3): \(y = 4x - 2\) hat die Steigung \(4\) statt \(\frac{2}{3}\) und geht auch durch \((0 \mid -2)\).</p>'),
   ]),
 ]),
]
