"""Kompetenzmatrix, Schwerpunktfach, Lerngebiet 1 Arithmetik und Algebra. Regeln: scripts/kompetenzen_daten.py."""

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T1, L1, P1 = 'schwerpunkt/s1-1-grundlagen.html', 'leitprogramme/terme-strukturen.html', 'praesentationen/terme-strukturen.html#thema='
T2, L2, P2 = 'schwerpunkt/s1-2-potenzen.html', 'leitprogramme/potenzen-wurzeln.html', 'praesentationen/potenzen.html#thema='
T3, L3, P3 = 'schwerpunkt/s1-3-logarithmen.html', 'leitprogramme/logarithmen.html', 'praesentationen/logarithmen.html#thema='

TEIL = [
 dict(nr='1.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 1.1-1 Strukturen erkennen ────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Was sich verteilen lässt', P1 + '8'), ('Teilterme als Ganzes sehen', P1 + '10')],
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 2', L1 + '#k2'), ('Kapitel 3', L1 + '#k3'), ('Kapitel 4', L1 + '#k4')],
    clips=[('Ein Treffer beweist keine Regel', CL + 's1-1-anim-regel-pruefstand'),
           ('Was im ganzen Quadrat steckt', CL + 's1-1-anim-struktur-waage')],
    themenseite=[('Werkzeuge zum Umformen', T1 + '#darstellungen'), ('Struktur-Regeln', T1 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/terme-strukturen.html#k1'), ('Anwendungen', 'lernpfade/terme-strukturen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e', L1 + '#k1'), ('Aufgaben 4a bis 4e im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Termtrainer: Binome, Faktorisieren, Brüche', WZ + 'termtrainer.html#thema=binome,faktorisieren,bruchterme'),
                   ('Zufallsübungen zu Kapitel 2', L1 + '#k2')],
   verknuepfen=[('Regeln prüfen und widerlegen', T1 + '#anim-regel-pruefstand'),
                ('Den Typ einer Gleichung erkennen', 'schwerpunkt/s2-1-grundlagen.html#anim-typen-bestimmer')],
   stufen=[
    (r'Ich kann an der Struktur erkennen, ob eine Umformung erlaubt ist, und falsche Regeln widerlegen.',
     r'Genau eine dieser Umformungen gilt für alle positiven Zahlen. Welche? Widerlege die anderen mit einem Zahlenbeispiel und schreib sie richtig auf.<br>(1) \(2^{a + b} = 2^a + 2^b\)<br>(2) \(\dfrac{12x + y}{4x} = 3 + y\)<br>(3) \(\lg(x \cdot y) = \lg(x) \cdot \lg(y)\)<br>(4) \((x \cdot y)^{-1} = x^{-1} \cdot y^{-1}\)',
     r'<p>(4) stimmt: In der Klammer steht ein Produkt, und eine Potenz verteilt sich auf Faktoren.</p><p>(1) Mit \(a = 1\) und \(b = 2\) ist \(2^3 = 8\), aber \(2 + 4 = 6\). Eine Summe im Exponenten gehört zu einem Produkt:</p>\[ 2^{a + b} = 2^a \cdot 2^b \]<p>Vorsicht: Mit \(a = b = 1\) stimmt (1) zufällig. Ein Treffer beweist nichts.</p><p>(2) Mit \(x = y = 1\) ist \(\frac{13}{4}\) nicht \(4\). Der Nenner teilt jeden Summanden:</p>\[ \frac{12x + y}{4x} = 3 + \frac{y}{4x} \]<p>(3) Mit \(x = 10\) und \(y = 100\) ist \(\lg(1000) = 3\), aber \(1 \cdot 2 = 2\). Richtig ist:</p>\[ \lg(x \cdot y) = \lg(x) + \lg(y) \]'),
    (r'Ich kann Bausteine in einem Term sehen und ihn damit geschickt umformen oder berechnen.',
     r'Nutze die Struktur, ohne Taschenrechner.<br>(a) Schreib als Quadrat: \(64a^2 + 48ab + 9b^2\).<br>(b) Berechne \(73^2 - 27^2\).<br>(c) Vereinfache \(\dfrac{\dfrac{x}{y} - \dfrac{y}{x}}{x - y}\) für \(x, y \neq 0\) und \(x \neq y\).',
     r'<p>(a) Die Bausteine sind \(8a\) und \(3b\), denn \(2 \cdot 8a \cdot 3b = 48ab\):</p>\[ (8a + 3b)^2 \]<p>(b) Das ist eine Differenz zweier Quadrate:</p>\[ (73 + 27)(73 - 27) \]\[ = 100 \cdot 46 = 4600 \]<p>(c) Zuerst den Zähler zu einem Bruch machen:</p>\[ \frac{x}{y} - \frac{y}{x} = \frac{x^2 - y^2}{xy} \]<p>Durch \(x - y\) teilen heisst, den Nenner damit multiplizieren. Dann faktorisieren und kürzen:</p>\[ \frac{(x + y)(x - y)}{xy(x - y)} = \frac{x + y}{xy} \]<p>Kontrolle mit \(x = 2\), \(y = 1\): \((2 - 0.5) : 1 = 1.5\) und \(\frac{3}{2} = 1.5\) ✓</p>'),
    (r'Ich kann eine Formel umformen und an ihrer Struktur eine allgemeine Aussage ablesen.',
     r'Ein Lieferwagen fährt eine Strecke \(s\) mit der Geschwindigkeit \(v\) hin und mit \(w\) zurück. Seine mittlere Geschwindigkeit ist der ganze Weg durch die ganze Zeit: \(m = \dfrac{2s}{\dfrac{s}{v} + \dfrac{s}{w}}\).<br>(a) Vereinfache den Term so, dass kein Doppelbruch mehr vorkommt.<br>(b) Berechne \(m\) für \(v = 40\;\text{km/h}\) und \(w = 60\;\text{km/h}\).<br>(c) Berechne \(\dfrac{v + w}{2} - m\) allgemein, schreib den Zähler als Quadrat und erkläre, was daraus folgt.',
     r'<p>(a) Im Nenner addieren, dann mit dem Kehrwert multiplizieren:</p>\[ \frac{s}{v} + \frac{s}{w} = \frac{s(w + v)}{vw} \]\[ m = 2s \cdot \frac{vw}{s(v + w)} = \frac{2vw}{v + w} \]<p>(b)</p>\[ m = \frac{2 \cdot 40 \cdot 60}{100} = 48 \]<p>Die mittlere Geschwindigkeit beträgt \(48\;\text{km/h}\), nicht \(50\;\text{km/h}\).</p><p>(c) Hauptnenner \(2(v + w)\):</p>\[ \frac{(v + w)^2 - 4vw}{2(v + w)} \]\[ = \frac{v^2 - 2vw + w^2}{2(v + w)} \]\[ = \frac{(v - w)^2}{2(v + w)} \]<p>Der Zähler ist ein Quadrat und nie negativ, der Nenner ist positiv. Also ist \(m\) nie grösser als \(\frac{v + w}{2}\). Gleich sind die beiden Werte nur für \(v = w\).</p>'),
   ]),
 ]),

 dict(nr='1.2', titel='Potenzen', seite=T2, kompetenzen=[

  # ── 1.2-1 Potenzgesetze ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Gleiche Basis: Faktoren zählen', P2 + '2'), ('Wurzeln als Potenzen', P2 + '7'), ('Der Nenner zieht die Wurzel', P2 + '8')],
    leitprogramm=[('Kapitel 1', L2 + '#k1'), ('Kapitel 2', L2 + '#k2'), ('Kapitel 3', L2 + '#k3'), ('Kapitel 4', L2 + '#k4')],
    clips=[('Wurzeln sind halbe Schritte', CL + 's1-2-anim-exponenten-treppe'),
           ('Gebrochene Exponenten sind Wurzeln', CL + 'g1-4-gebrochene-exponenten')],
    themenseite=[('Potenzgesetze', T2 + '#potenzgesetze'), ('Rationale Exponenten', T2 + '#rationale-exponenten')]),
   lernpfad=[('Lernpfad', 'lernpfade/potenzen.html#k1'), ('Anwendungen', 'lernpfade/potenzen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3e', L2 + '#k3'), ('Aufgaben 4a bis 4g im Leitprogramm', L2 + '#k4')],
   automatisieren=[('Gesetzetrainer: Potenzen, rationale Exponenten', WZ + 'gesetzetrainer.html#bereich=potenzen,rational'),
                   ('Zufallsübungen zu Kapitel 4', L2 + '#k4')],
   verknuepfen=[('Exponenten-Treppe', T2 + '#anim-exponenten-treppe'),
                ('Bakterienkultur: Zeit im Exponenten', 'schwerpunkt/s3-4a-exponentialfunktionen.html#anim-bakterien')],
   stufen=[
    (r'Ich kann mit den Potenzgesetzen begründen, was ein rationaler oder negativer Exponent bedeutet.',
     r'(a) Begründe mit einem Potenzgesetz, warum \(5^{\frac{2}{3}}\) die dritte Wurzel aus \(25\) sein muss.<br>(b) Lena rechnet \(25^{-\frac{1}{2}} = -5\) und \(x^{\frac{1}{2}} \cdot x^{\frac{1}{5}} = x^{\frac{1}{10}}\) für \(x \gt 0\). Erkläre beide Fehler und berichtige sie.',
     r'<p>(a) Beim Potenzieren einer Potenz werden die Exponenten multipliziert:</p>\[ \left(5^{\frac{2}{3}}\right)^3 = 5^{\frac{2}{3} \cdot 3} = 5^2 = 25 \]<p>\(5^{\frac{2}{3}}\) ist also die positive Zahl, die hoch \(3\) die Zahl \(25\) ergibt. Genau so ist \(\sqrt[3]{25}\) festgelegt.</p><p>(b) Das Minus im Exponenten bedeutet den Kehrwert, nicht ein negatives Ergebnis:</p>\[ 25^{-\frac{1}{2}} = \frac{1}{\sqrt{25}} = \frac{1}{5} \]<p>Bei gleicher Basis werden die Exponenten addiert. Lena hat sie multipliziert:</p>\[ x^{\frac{1}{2} + \frac{1}{5}} = x^{\frac{7}{10}} \]'),
    (r'Ich kann Potenz- und Wurzelterme von Hand vereinfachen und berechnen.',
     r'Rechne ohne Taschenrechner. Alle Variablen sind positiv.<br>(a) Berechne \(0.04^{-\frac{3}{2}}\).<br>(b) Vereinfache \(\dfrac{(a^{-2} \cdot b^3)^2}{a^{-5} \cdot b^4}\).<br>(c) Schreib \(\dfrac{\sqrt[4]{x^3} \cdot x}{\sqrt{x}}\) als eine Potenz von \(x\).',
     r'<p>(a) Zuerst als Bruch schreiben, \(0.04 = \frac{1}{25}\). Das Minus dreht den Bruch um:</p>\[ \left(\frac{1}{25}\right)^{-\frac{3}{2}} = 25^{\frac{3}{2}} \]\[ = \left(\sqrt{25}\right)^3 = 125 \]<p>(b) Zuerst den Zähler potenzieren, dann die Exponenten subtrahieren:</p>\[ \frac{a^{-4} \cdot b^6}{a^{-5} \cdot b^4} = a^{-4 - (-5)} \cdot b^{6 - 4} \]\[ = a \cdot b^2 \]<p>(c) Wurzeln als Potenzen schreiben:</p>\[ x^{\frac{3}{4} + 1 - \frac{1}{2}} = x^{\frac{5}{4}} \]'),
    (r'Ich kann eine technische Situation mit rationalen Exponenten beschreiben und berechnen.',
     r'Auf dem Klavier hat jeder Ton die \(2^{\frac{1}{12}}\)-fache Frequenz des Tons direkt links davon, die schwarzen Tasten mitgezählt. Diesen Schritt nennt man Halbton. Rechne ohne Taschenrechner.<br>(a) Mit welchem Faktor ändert sich die Frequenz bei \(12\) Halbtönen nach rechts, mit welchem bei \(12\) nach links?<br>(b) Ein Ton hat \(440\;\text{Hz}\). Gib die Frequenz des Tons \(18\) Halbtöne weiter rechts exakt an, mit einer Wurzel.<br>(c) Bei wie vielen Halbtönen nach rechts ist der Faktor \(\sqrt[4]{8}\)?',
     r'<p>(a) Zwölfmal derselbe Faktor, nach links mit negativem Exponenten:</p>\[ \left(2^{\frac{1}{12}}\right)^{12} = 2^1 = 2 \]\[ \left(2^{\frac{1}{12}}\right)^{-12} = 2^{-1} = \frac{1}{2} \]<p>Nach rechts verdoppelt sich die Frequenz, nach links halbiert sie sich.</p><p>(b)</p>\[ 440 \cdot 2^{\frac{18}{12}} = 440 \cdot 2^{\frac{3}{2}} \]\[ = 440 \cdot 2 \cdot \sqrt{2} = 880\sqrt{2} \]<p>Der Ton hat \(880\sqrt{2}\;\text{Hz}\).</p><p>(c) <strong>Ansatz:</strong> Den Faktor als Potenz von \(2\) mit dem Nenner \(12\) schreiben.</p>\[ \sqrt[4]{8} = \left(2^3\right)^{\frac{1}{4}} = 2^{\frac{3}{4}} \]\[ 2^{\frac{3}{4}} = 2^{\frac{9}{12}} \]<p>Es sind \(9\) Halbtöne.</p>'),
   ]),

  # ── 1.2-2 Hierarchie ─────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Hierarchie der Operationen', P2 + '5')],
    leitprogramm=[('Kapitel 5', L2 + '#k5')],
    clips=[('Rangordnung, Potenzturm, Vorzeichen', CL + 's1-2-hierarchie-potenzturm')],
    themenseite=[('Hierarchie der Operationen', T2 + '#hierarchie')]),
   lernpfad=[('Lernpfad', 'lernpfade/potenzen.html#k2'), ('Anwendungen', 'lernpfade/potenzen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5f im Leitprogramm', L2 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L2 + '#k5'),
                   ('Rechentrainer: Hierarchie und Vorzeichen', WZ + 'rechentrainer.html#thema=reihenfolge,vorzeichen')],
   verknuepfen=[('Terme mit Zehnerpotenzen', T2 + '#anim-zehnerpotenzen'),
                ('Wie die Zahl e entsteht', 'schwerpunkt/s3-4a-exponentialfunktionen.html#anim-e-grenzwert')],
   stufen=[
    (r'Ich kann die Reihenfolge der Rechenschritte erklären und falsche Reihenfolgen erkennen.',
     r'Berechne \(-3 \cdot 2^{1 + 2^2}\) und erkläre die Reihenfolge. Mira erhält \(-7776\), Jan erhält \(-1536\). Welchen Fehler haben die beiden vermutlich gemacht?',
     r'<p>Der Exponent wirkt wie eine Klammer und wird zuerst berechnet, darin die Potenz vor der Summe. Dann kommt die Potenz, zuletzt das Produkt.</p>\[ 1 + 2^2 = 1 + 4 = 5 \]\[ -3 \cdot 2^5 = -3 \cdot 32 = -96 \]<p>Mira hat zuerst \(-3 \cdot 2 = -6\) gerechnet und dann potenziert: \((-6)^5 = -7776\). Der Exponent gehört aber nur zur \(2\).</p><p>Jan hat im Exponenten zuerst addiert: \((1 + 2)^2 = 9\) und \(-3 \cdot 2^9 = -3 \cdot 512 = -1536\).</p>'),
    (r'Ich kann Terme mit Potenztürmen, negativen Basen und rationalen Exponenten berechnen.',
     r'Berechne.<br>(a) \((-1)^{3^2} + 3 \cdot 2^3\)<br>(b) \(-4^{\frac{3}{2}} + (-4)^2 \cdot 2^{-3}\)<br>(c) \((3^2 - 5)^{\frac{5}{2}} : 2^{4 - 1}\)',
     r'<p>(a) Der Potenzturm wird von oben gerechnet:</p>\[ (-1)^9 + 3 \cdot 8 = -1 + 24 = 23 \]<p>(b) Ohne Klammer gehört das Minus nicht zur Basis, mit Klammer schon:</p>\[ -\left(\sqrt{4}\right)^3 + 16 \cdot \frac{1}{8} \]\[ = -8 + 2 = -6 \]<p>(c) Klammer und Exponent zuerst, dann die Potenzen, dann die Division:</p>\[ 4^{\frac{5}{2}} : 2^3 = 2^5 : 8 \]\[ = 32 : 8 = 4 \]'),
    (r'Ich kann an der Stellung einer Grösse in der Formel ablesen, wie stark sie wirkt.',
     r'Hinter einer Schutzplatte der Dicke \(d\) (in \(\text{mm}\)) misst man noch die Strahlung \(S = 640 \cdot 2^{-\frac{d}{3}}\) (in Einheiten des Messgeräts, Annahme).<br>(a) Berechne \(S\) für \(d = 12\).<br>(b) Einmal wird die Zahl \(640\) verdoppelt, einmal die Dicke \(d\). Was geschieht jeweils mit dem Ergebnis aus (a)? Erkläre den Unterschied mit der Hierarchie.<br>(c) Livia gibt \(640 \cdot 2 \wedge (-12) : 3\) in den Rechner ein. Was berechnet er, und wo fehlt eine Klammer? Das Zeichen \(\wedge\) bedeutet «hoch».',
     r'<p>(a) Zuerst der Exponent, \(-12 : 3 = -4\), dann die Potenz, dann das Produkt:</p>\[ S = 640 \cdot 2^{-4} = \frac{640}{16} = 40 \]<p>(b) Mit \(1280\) statt \(640\):</p>\[ 1280 \cdot 2^{-4} = 80 \]<p>Mit \(d = 24\) statt \(12\):</p>\[ 640 \cdot 2^{-8} = \frac{640}{256} = 2.5 \]<p>Die \(640\) ist ein Faktor und kommt erst zuletzt dazu: Doppelter Faktor, doppeltes Ergebnis. Die Dicke steht im Exponenten: Es wird zusätzlich mit \(2^{-4}\) multipliziert, also durch \(16\) geteilt.</p><p>(c) Der Rechner nimmt nur \(-12\) als Exponenten und teilt danach das Ganze durch \(3\):</p>\[ \frac{640 \cdot 2^{-12}}{3} \approx 0.052 \]<p>Der ganze Exponent braucht eine Klammer: \(640 \cdot 2 \wedge (-12 : 3)\).</p>'),
   ]),
 ]),

 dict(nr='1.3', titel='Logarithmen', seite=T3, kompetenzen=[

  # ── 1.3-1 Exponential- und Logarithmusgleichung ──────────────
  dict(
   lernen=dict(
    praesentation=[('Die Frage nach dem Exponenten', P3 + '1'), ('Drei Zahlen, drei Fragen', P3 + '2'), ('Besondere Werte und Grenzen', P3 + '3')],
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2')],
    clips=[('Der gesuchte Exponent', CL + 's1-3-logarithmus-begriff'),
           ('lg ist die Position', CL + 's1-3-anim-potenz-leiter')],
    themenseite=[('Definition des Logarithmus', T3 + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/logarithmen.html#k1'), ('Anwendungen', 'lernpfade/logarithmen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e', L3 + '#k1'), ('Aufgaben 2a bis 2e im Leitprogramm', L3 + '#k2')],
   automatisieren=[('Gesetzetrainer: Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen'),
                   ('Zufallsübungen zu Kapitel 1', L3 + '#k1')],
   verknuepfen=[('Zehnerpotenz-Leiter', T3 + '#anim-potenz-leiter'),
                ('Logarithmuskurve als Spiegelbild', 'schwerpunkt/s3-4b-logarithmusfunktionen.html#anim-spiegelung')],
   stufen=[
    (r'Ich kann erklären, was Basis, Exponent und Potenzwert im Logarithmus bedeuten.',
     r'(a) Drei Personen formen \(3^7 = 2187\) um. Alma schreibt \(\log_7(2187) = 3\), Ben \(\log_3(2187) = 7\), Cem \(\log_{2187}(3) = 7\). Wer hat recht? Erkläre, was die Gleichungen der anderen bedeuten würden.<br>(b) Nina sagt: «\(\log_4(0.25)\) gibt es nicht, weil etwas Negatives herauskommt.» Nimm Stellung.',
     r'<p>(a) Ben hat recht: Die Basis \(3\) bleibt Basis, der Logarithmus ist der Exponent \(7\).</p><p>Almas Gleichung bedeutet \(7^3 = 2187\). Das ist falsch, denn \(7^3 = 343\). Sie hat Basis und Exponent vertauscht.</p><p>Cems Gleichung bedeutet \(2187^7 = 3\). Auch das ist falsch, denn \(2187^7\) ist viel grösser als \(2187\). Er hat Basis und Potenzwert vertauscht.</p><p>(b) Nina irrt sich. Der Logarithmus ist ein Exponent, und Exponenten dürfen negativ sein:</p>\[ 4^{-1} = 0.25 \iff \log_4(0.25) = -1 \]<p>Positiv sein muss dagegen die Zahl in der Klammer, denn \(4^x\) ist immer positiv.</p>'),
    (r'Ich kann in beide Richtungen umformen und so die fehlende Zahl bestimmen.',
     r'Rechne ohne Taschenrechner.<br>(a) Schreib als Logarithmusgleichung: \(7^{-2} = \dfrac{1}{49}\) und \(3^x = 11\).<br>(b) Schreib als Exponentialgleichung und bestimme \(x\): \(\log_2(x) = -4\), \(\log_x(64) = 3\) und \(\log_{25}(125) = x\).',
     r'<p>(a) Die Basis bleibt Basis, der Exponent steht allein:</p>\[ \log_7\!\left(\frac{1}{49}\right) = -2 \]\[ x = \log_3(11) \]<p>(b) Potenzwert gesucht:</p>\[ 2^{-4} = x \]\[ x = \frac{1}{16} \]<p>Basis gesucht, sie ist positiv:</p>\[ x^3 = 64 \]\[ x = \sqrt[3]{64} = 4 \]<p>Exponent gesucht, beide Seiten als Potenz von \(5\):</p>\[ 25^x = 125 \]\[ 5^{2x} = 5^3 \]\[ x = \frac{3}{2} \]'),
    (r'Ich kann in einer Situation entscheiden, welche der drei Zahlen gesucht ist, und passend umformen.',
     r'Ein Lager kennzeichnet \(1024\) Behälter mit Farbcodes. Ein Code besteht aus \(n\) Feldern, jedes Feld hat eine von \(a\) Farben. So gibt es \(a^n\) verschiedene Codes. Rechne ohne Taschenrechner.<br>(a) Wie viele Felder braucht es mit \(4\) Farben? Schreib die Bedingung als Exponential- und als Logarithmusgleichung.<br>(b) Wie viele Farben braucht es, wenn \(2\) Felder genügen sollen?<br>(c) Wie viele Felder braucht es mit \(16\) Farben?',
     r'<p><strong>Ansatz:</strong> \(a^n = 1024 = 2^{10}\)</p><p>(a) Gesucht ist der Exponent:</p>\[ 4^n = 1024 \iff n = \log_4(1024) \]\[ 2^{2n} = 2^{10} \]\[ n = 5 \]<p>Es braucht \(5\) Felder.</p><p>(b) Gesucht ist die Basis, das ist eine Wurzel und kein Logarithmus:</p>\[ a^2 = 1024 \]\[ a = \sqrt{2^{10}} = 2^5 = 32 \]<p>Es braucht \(32\) Farben.</p><p>(c)</p>\[ n = \log_{16}(1024) \]\[ 2^{4n} = 2^{10} \]\[ n = 2.5 \]<p>Halbe Felder gibt es nicht. Zwei Felder geben nur \(16^2 = 256\) Codes, also braucht es \(3\) Felder.</p>'),
   ]),

  # ── 1.3-2 Logarithmengesetze ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Rechenschieber: Mal wird Plus', P3 + '5'), ('Drei Regeln, die es nicht gibt', P3 + '7'), ('Terme zerlegen und zusammenfassen', P3 + '8')],
    leitprogramm=[('Kapitel 3', L3 + '#k3'), ('Kapitel 4', L3 + '#k4')],
    clips=[('Die drei Logarithmengesetze', CL + 's1-3-logarithmusgesetze'),
           ('Rechenschieber: Längen addieren', CL + 's1-3-anim-rechenschieber')],
    themenseite=[('Logarithmengesetze', T3 + '#logarithmengesetze')]),
   lernpfad=[('Lernpfad', 'lernpfade/logarithmen.html#k2'), ('Anwendungen', 'lernpfade/logarithmen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3e', L3 + '#k3'), ('Aufgaben 4a bis 4e im Leitprogramm', L3 + '#k4')],
   automatisieren=[('Gesetzetrainer: Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen'),
                   ('Zufallsübungen zu Kapitel 4', L3 + '#k4')],
   verknuepfen=[('Rechenschieber', T3 + '#anim-rechenschieber'),
                ('Gleichungen mit Logarithmen', 'schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html#anim-scheinloesung')],
   stufen=[
    (r'Ich kann die Logarithmengesetze begründen und erfundene Regeln widerlegen.',
     r'Welche Umformung gilt für alle \(x \gt 0\)? Begründe sie mit einem Potenzgesetz. Widerlege die beiden anderen und schreib die linke Seite von (3) richtig als eine Zahl.<br>(1) \(\lg(x) + \lg(x) = \lg(x^2)\)<br>(2) \(\log_3(x + 9) = \log_3(x) + 2\)<br>(3) \(\log_2(40) - \log_2(5) = \log_2(35)\)',
     r'<p>(1) gilt. Mit \(u = \lg(x)\) ist \(x = 10^u\). Beim Multiplizieren addieren sich die Exponenten:</p>\[ x^2 = 10^u \cdot 10^u = 10^{u + u} \]<p>Der Exponent von \(x^2\) ist also \(\lg(x) + \lg(x)\).</p><p>(2) ist falsch. Mit \(x = 9\) steht links \(\log_3(18)\), rechts \(2 + 2 = 4 = \log_3(81)\). Plus \(2\) entsteht nicht durch «plus \(9\)», sondern durch «mal \(9\)»: \(\log_3(9x) = \log_3(x) + 2\).</p><p>(3) ist falsch. Eine Differenz von Logarithmen gehört zu einem Quotienten:</p>\[ \log_2\!\left(\frac{40}{5}\right) = \log_2(8) = 3 \]<p>\(\log_2(35)\) ist dagegen grösser als \(\log_2(32) = 5\).</p>'),
    (r'Ich kann mit den Gesetzen von Hand rechnen, zerlegen und zusammenfassen.',
     r'Rechne ohne Taschenrechner. Alle Variablen sind positiv.<br>(a) Berechne \(\log_6(9) + \log_6(24)\).<br>(b) Berechne \(\log_5(75) - \log_5(3)\).<br>(c) Zerlege so weit wie möglich: \(\lg\!\left(\dfrac{y^2 \cdot \sqrt{x}}{1000}\right)\).<br>(d) Schreib als einen Logarithmus: \(2\ln(a) - 3\ln(b) + \ln(5)\).',
     r'<p>(a) Aus der Summe wird ein Produkt, \(216 = 6^3\):</p>\[ \log_6(9 \cdot 24) = \log_6(216) = 3 \]<p>(b) Aus der Differenz wird ein Quotient:</p>\[ \log_5(75 : 3) = \log_5(25) = 2 \]<p>(c) Zuerst Quotient und Produkt, dann die Exponenten nach vorne:</p>\[ \lg(y^2) + \lg\!\left(x^{\frac{1}{2}}\right) - \lg(1000) \]\[ = 2\lg(y) + \frac{1}{2}\lg(x) - 3 \]<p>(d) Zuerst die Faktoren in die Exponenten:</p>\[ \ln(a^2) - \ln(b^3) + \ln(5) \]\[ = \ln\!\left(\frac{5a^2}{b^3}\right) \]'),
    (r'Ich kann mit den Logarithmengesetzen erklären, warum man Pegel addieren darf.',
     r'Ein Bauteil verändert die Leistung eines Signals von \(P\) auf \(Q\). In Dezibel ausgedrückt ist das \(L = 10 \cdot \lg\!\left(\dfrac{Q}{P}\right)\). Rechne ohne Taschenrechner.<br>(a) Ein Kabel macht aus \(P\) die Leistung \(Q\), der Verstärker danach aus \(Q\) die Leistung \(R\). Zeige, dass man die beiden Dezibelwerte addieren darf.<br>(b) Das Kabel hat \(-20\) Dezibel, der Verstärker \(50\) Dezibel. Mit welchem Faktor ändert sich die Leistung insgesamt?<br>(c) In einem anderen Kabel bleibt nach je \(100\;\text{m}\) nur ein Viertel der Leistung. Wie viele Dezibel sind das auf \(300\;\text{m}\)? Rechne mit \(\lg(2) \approx 0.3\).',
     r'<p>(a) Den Faktor \(10\) ausklammern, dann das Produktgesetz rückwärts:</p>\[ 10 \cdot \left(\lg\!\left(\frac{Q}{P}\right) + \lg\!\left(\frac{R}{Q}\right)\right) \]\[ = 10 \cdot \lg\!\left(\frac{Q}{P} \cdot \frac{R}{Q}\right) = 10 \cdot \lg\!\left(\frac{R}{P}\right) \]<p>Das ist der Dezibelwert für beide Bauteile zusammen.</p><p>(b) Zusammen sind es \(-20 + 50 = 30\) Dezibel:</p>\[ 30 = 10 \cdot \lg\!\left(\frac{R}{P}\right) \]\[ 3 = \lg\!\left(\frac{R}{P}\right) \]\[ \frac{R}{P} = 10^3 = 1000 \]<p>Die Leistung wird \(1000\)-mal so gross.</p><p>(c) Dreimal ein Viertel, alles als Potenz von \(2\):</p>\[ \left(\frac{1}{4}\right)^3 = 2^{-6} \]\[ 10 \cdot \lg\!\left(2^{-6}\right) = -60 \cdot \lg(2) \]\[ \approx -60 \cdot 0.3 = -18 \]<p>Auf \(300\;\text{m}\) sind es rund \(-18\) Dezibel.</p>'),
   ]),

  # ── 1.3-3 verschiedene Basen ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Jede Basis wird rechenbar', P3 + '9'), ('Die Basen 10, 2 und e', P3 + '4')],
    leitprogramm=[('Kapitel 5', L3 + '#k5')],
    clips=[('Grössere Basis, weniger Schritte', CL + 's1-3-anim-basiswechsel'),
           ('Jede Basis direkt am Rechner', CL + 's1-3-ti30x-logbase')],
    themenseite=[('Basiswechsel', T3 + '#basiswechsel')]),
   lernpfad=[('Lernpfad', 'lernpfade/logarithmen.html#k3'), ('Anwendungen', 'lernpfade/logarithmen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5e im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L3 + '#k5'),
                   ('Gesetzetrainer: Logarithmen', WZ + 'gesetzetrainer.html#bereich=logarithmen')],
   verknuepfen=[('Basiswechsel-Labor', T3 + '#anim-basiswechsel'),
                ('Alter bestimmen mit Radiokohlenstoff', 'schwerpunkt/s3-4b-logarithmusfunktionen.html#anim-radiokarbon')],
   stufen=[
    (r'Ich kann den Basiswechsel begründen und ein Ergebnis durch Schätzen prüfen.',
     r'Tina und Leo berechnen \(\log_5(60)\). Tina rechnet \(\lg(60 : 5) \approx 1.08\), Leo rechnet \(\lg(60) : \lg(5) \approx 2.54\).<br>(a) Entscheide nur durch Schätzen, wer recht haben kann.<br>(b) Begründe den richtigen Weg: Beginne mit \(5^x = 60\) und wende auf beiden Seiten \(\lg\) an.<br>(c) Was hat die andere Person verwechselt?',
     r'<p>(a) \(5^2 = 25\) und \(5^3 = 125\). Der gesuchte Exponent liegt zwischen \(2\) und \(3\). Nur Leo kann recht haben.</p><p>(b)</p>\[ 5^x = 60 \]\[ \lg(5^x) = \lg(60) \]\[ x \cdot \lg(5) = \lg(60) \]\[ x = \frac{\lg(60)}{\lg(5)} \approx 2.54 \]<p>(c) Tina hat den Quotienten von zwei Logarithmen mit dem Logarithmus eines Quotienten verwechselt. \(\lg(60 : 5)\) ist die Differenz \(\lg(60) - \lg(5)\).</p>'),
    (r'Ich kann Logarithmen auf eine passende Basis umrechnen und so berechnen oder zusammenfassen.',
     r'(a) Berechne \(\log_7(0.2)\) auf zwei Dezimalen und kontrolliere mit einer Potenz.<br>(b) Bestimme \(\log_{32}(8)\) exakt, ohne Taschenrechner.<br>(c) Schreib \(\log_2(x) + \log_8(x)\) für \(x \gt 0\) mit einem einzigen Logarithmus zur Basis \(2\).',
     r'<p>(a)</p>\[ \log_7(0.2) = \frac{\ln(0.2)}{\ln(7)} \approx -0.83 \]<p>Kontrolle: \(7^{-0.83} \approx 0.199\) ✓ Der Wert ist negativ, weil \(0.2 \lt 1\) ist.</p><p>(b) Beide Zahlen sind Potenzen von \(2\), also zur Basis \(2\) wechseln:</p>\[ \log_{32}(8) = \frac{\log_2(8)}{\log_2(32)} = \frac{3}{5} \]<p>(c) Nur der zweite Summand braucht einen Basiswechsel:</p>\[ \log_8(x) = \frac{\log_2(x)}{\log_2(8)} = \frac{1}{3}\log_2(x) \]\[ \log_2(x) + \frac{1}{3}\log_2(x) = \frac{4}{3}\log_2(x) \]<p>Kontrolle mit \(x = 8\): \(3 + 1 = 4\) und \(\frac{4}{3} \cdot 3 = 4\) ✓</p>'),
    (r'Ich kann mit dem Basiswechsel allgemein zeigen, wie die Basis das Ergebnis verändert.',
     r'Ein Programm sucht einen Namen in einer alphabetischen Liste mit \(n\) Einträgen. In jedem Schritt teilt es die Liste in \(a\) gleich grosse Teile und behält nur einen. Nötig sind \(\log_a(n)\) Schritte, am Schluss aufgerundet.<br>(a) Wie viele Schritte braucht es bei \(n = 1\,000\,000\) mit \(a = 2\), wie viele mit \(a = 10\)?<br>(b) Zeige, dass \(\log_2(n)\) für jedes \(n \gt 1\) gleich viel mal so gross ist wie \(\lg(n)\). Wie gross ist dieser Faktor?<br>(c) Für welches \(a\) ist \(\log_a(n)\) immer genau halb so gross wie \(\log_2(n)\)?',
     r'<p>(a)</p>\[ \log_2(10^6) = \frac{6}{\lg(2)} \approx 19.93 \]\[ \lg(10^6) = 6 \]<p>Es braucht \(20\) Schritte mit \(a = 2\) und \(6\) Schritte mit \(a = 10\).</p><p>(b) Basiswechsel zur Basis \(10\):</p>\[ \log_2(n) = \frac{\lg(n)}{\lg(2)} = \frac{1}{\lg(2)} \cdot \lg(n) \]<p>Der Faktor \(\frac{1}{\lg(2)} \approx 3.32\) enthält kein \(n\), er ist also für jede Liste gleich.</p><p>(c) Basiswechsel zur Basis \(2\):</p>\[ \log_a(n) = \frac{\log_2(n)}{\log_2(a)} \]<p>Halb so gross ist das, wenn \(\log_2(a) = 2\) ist, also für \(a = 2^2 = 4\).</p><p>Das passt: Ein Schritt mit vier Teilen ersetzt zweimal Halbieren.</p>'),
   ]),
 ]),
]
