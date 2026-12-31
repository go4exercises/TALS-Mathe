"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 3 Funktionen. Regeln: scripts/kompetenzen_daten.py."""
import math

from kompetenzen_bild import ACHSE, KURVE, PUNKT, bild, figur, schrift, strecke, tabelle, vieleck

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T1, L1 = 'grundlagen/g3-1-grundlagen.html', 'leitprogramme/funktionen-grundlagen.html'
T2, L2 = 'grundlagen/g3-2-lineare-funktionen.html', 'leitprogramme/lineare-funktionen.html'
T3, L3 = 'grundlagen/g3-3-quadratische-funktionen.html', 'leitprogramme/quadratische-funktionen.html'
QG = 'grundlagen/g2-2b-quadratische-gleichungen.html'
LGS = 'grundlagen/g2-3-lineare-gleichungssysteme.html'
S31 = 'schwerpunkt/s3-1-grundlagen.html'


def dazu(b, *teile):
    """Schriften in ein fertiges bild() setzen (Pixel des Bildes)."""
    return b.replace('</svg>', ''.join(teile) + '</svg>')


def kurvenzug(punkte):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in punkte)}" stroke="{KURVE}" stroke-width="2.4" fill="none"/>'


def fuellzeit(h):
    """Anteil der Fuellzeit bis zur relativen Hoehe h: Kegelstumpf, Radius unten 10, oben 40 (Pixel wie im Bild)."""
    return ((10 + 30 * h) ** 3 - 1000) / 63000


def gefaess():
    """Kegelstumpf von vorne, darunter drei Diagramme Fuellhoehe gegen Zeit; C ist fuer dieses Gefaess gerechnet."""
    r = 10 + 30 * 0.4
    t = [vieleck([(140 - 10, 90), (140 + 10, 90), (140 + r, 62), (140 - r, 62)], farbe='none', fuellung='#cfe0f2'),
         strecke(140 - 40, 20, 140 - 10, 90, farbe=ACHSE), strecke(140 - 10, 90, 140 + 10, 90, farbe=ACHSE),
         strecke(140 + 10, 90, 140 + 40, 20, farbe=ACHSE), strecke(140, 4, 140, 40, pfeil=True)]
    n = [i / 40 for i in range(41)]
    for x0, name, zug in ((22, 'A', [(h, h) for h in n]), (112, 'B', [(1 - fuellzeit(1 - h), h) for h in n]),
                          (202, 'C', [(fuellzeit(h), h) for h in n])):
        t += [strecke(x0, 180, x0 + 68, 180, farbe=ACHSE, dicke=1.3, pfeil=True), strecke(x0, 180, x0, 112, farbe=ACHSE, dicke=1.3, pfeil=True),
              kurvenzug([(x0 + 52 * a, 180 - 52 * h) for a, h in zug]),
              schrift(x0 + 64, 194, 't', stil='font-style="italic"'), schrift(x0 - 9, 122, 'h', stil='font-style="italic"'),
              schrift(x0 + 26, 198, name, farbe=PUNKT, groesse=13)]
    return figur('Oben: Gefäss von vorne, unten schmal, nach oben gleichmässig breiter, Wasser läuft hinein. '
                 'Darunter drei Diagramme der Füllhöhe h über der Zeit t: A ist eine Gerade, B wird immer steiler, C wird immer flacher.',
                 284, 204, *t)


def laterne():
    """Quader mit quadratischem Boden im Schraegbild, Verhaeltnis a : h beliebig (nicht das gesuchte)."""
    x, y, a, h, d = 40, 150, 70, 105, 25
    v = [(x, y), (x + a, y), (x + a, y - h), (x, y - h)]
    w = [(p + d, q - d) for p, q in v]
    t = [strecke(*w[0], *w[1], art='5 4', dicke=1.4), strecke(*w[0], *w[3], art='5 4', dicke=1.4), strecke(*w[0], *v[0], art='5 4', dicke=1.4),
         vieleck(v), strecke(*v[1], *w[1]), strecke(*w[1], *w[2]), strecke(*w[2], *v[2]), strecke(*w[2], *w[3]), strecke(*w[3], *v[3]),
         schrift(x + a / 2, y + 16, 'a'), schrift(x + a + 20, y - 4, 'a'), schrift(x - 12, y - h / 2, 'h')]
    return figur('Quader im Schrägbild mit quadratischem Boden: Bodenkanten a, Höhe h', 160, 175, *t)


def glasrest():
    """Rechtwinkliges Dreieck 80 cm x 60 cm massstaeblich (2.6 px/cm), Rechteck bei x = 24 (nicht das gesuchte)."""
    m, x0, y0 = 2.6, 46, 175
    x, y = 24, 60 - 0.75 * 24
    t = [vieleck([(x0, y0), (x0 + 80 * m, y0), (x0, y0 - 60 * m)]),
         vieleck([(x0, y0), (x0 + x * m, y0), (x0 + x * m, y0 - y * m), (x0, y0 - y * m)], farbe=PUNKT, fuellung='#fbead9'),
         schrift(x0 + x * m / 2, y0 - 7, 'x', farbe=PUNKT), schrift(x0 + 10, y0 - y * m / 2, 'y', farbe=PUNKT),
         schrift(x0 + 40 * m, y0 + 18, '80 cm'), schrift(x0 - 4, y0 - 30 * m, '60 cm', anker='end', groesse=11)]
    return figur('Rechtwinkliges Dreieck mit den Katheten 80 cm und 60 cm, im rechten Winkel ein Rechteck mit den Seiten x und y', 265, 200, *t)


TEIL = [
 dict(nr='3.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 3.1-1 Zuordnung, D und W ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 3', L1 + '#k3')],
    clips=[('Was eine Funktion ausmacht', CL + 'g3-1-funktionsbegriff'),
           ('Definitionsmenge und Wertemenge', CL + 'g3-1-definitions-und-wertemenge')],
    themenseite=[('Definition', T1 + '#definition'), ('Definitions- und Wertemenge', T1 + '#bereiche'),
                 ('Funktion oder keine Funktion?', T1 + '#funktion-nicht')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 1b bis 1d', L1 + '#k1'), ('Aufgaben 3a bis 3c im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L1 + '#k3'),
                   ('Notationstrainer: Mengen und Intervalle', WZ + 'notationstrainer.html')],
   verknuepfen=[('Vertikaltest an vier Kurven', T1 + '#anim-vertikaltest'),
                ('Wann schliesst sich das Dreieck?', 'grundlagen/g5-2a-dreiecke.html#anim-dreiecksungleichung')],
   verbindet=[('g5.2-1', 'Dreiecke beschreiben')],
   stufen=[
    (r'Ich kann erklären, was eine Zuordnung zur Funktion macht.',
     r'Ein Paketdienst verlangt 8 CHF bis und mit 2 kg, 11 CHF bis und mit 10 kg und 20 CHF bis und mit 30 kg. Schwerere Pakete nimmt er nicht an. Warum ist die Zuordnung Gewicht \(\longmapsto\) Preis eine Funktion, obwohl viele Pakete gleich viel kosten? Warum ist die umgekehrte Zuordnung Preis \(\longmapsto\) Gewicht keine?',
     r'<p>Zu jedem Gewicht bis 30 kg gehört genau ein Preis, auch an den Grenzen: Genau 2 kg kosten 8 CHF. Dass verschiedene Gewichte denselben Preis haben, ist erlaubt.</p><p>Umgekehrt gehören zum Preis 8 CHF viele Gewichte, zum Beispiel 0.5 kg und 1.5 kg. Die Zuordnung ist nicht eindeutig, also keine Funktion.</p>'),
    (r'Ich kann Definitionsmenge und Wertemenge bestimmen und begründen.',
     r'Bestimme die grösstmögliche Definitionsmenge und die Wertemenge von \(f(x) = \sqrt{10 - 2x} + 1\) und von \(g(x) = 7 - x^2\). Begründe.',
     r'<p><strong>Ansatz:</strong> \(D\): Was darf man einsetzen? \(W\): Welche Werte kommen heraus?</p><p>Bei \(f\) darf unter der Wurzel nichts Negatives stehen:</p>\[ 10 - 2x \geq 0 \]\[ x \leq 5 \]\[ D = \; ]{-\infty};\, 5] \]<p>Die Wurzel nimmt alle Werte ab \(0\) an. Mit dem Summanden \(1\) ist \(W = [1;\, \infty[\).</p><p>Bei \(g\) ist jedes \(x\) erlaubt: \(D = \mathbb{R}\). Weil \(x^2 \geq 0\) ist, wird zu \(7\) nie etwas dazugezählt, nur etwas davon abgezogen: \(W = \; ]{-\infty};\, 7]\).</p>'),
    (r'Ich kann Definitionsmenge und Wertemenge aus einer Situation herleiten.',
     r'Ein gleichschenkliges Dreieck hat den Umfang \(20\;\text{cm}\). Die Funktion \(s\) ordnet der Länge \(x\) der Basis die Länge \(s(x)\) eines Schenkels zu (beides in cm). Bestimme \(s(x)\) und die Mengen \(D\) und \(W\), die zu einem echten Dreieck passen.',
     r'<p><strong>Ansatz:</strong> Basis und zwei Schenkel geben zusammen den Umfang.</p>\[ x + 2s = 20 \]\[ s(x) = 10 - 0.5x \]<p>Die Basis ist länger als \(0\). Und die beiden Schenkel müssen zusammen länger sein als die Basis, sonst schliesst sich das Dreieck nicht:</p>\[ x \lt 2s = 20 - x \]\[ 2x \lt 20 \]\[ x \lt 10 \]<p>Also ist \(D = \; ]0;\, 10[\).</p><p>\(s\) nimmt gleichmässig ab, von fast \(10\) bei \(x\) nahe \(0\) bis fast \(5\) bei \(x\) nahe \(10\): \(W = \; ]5;\, 10[\). Die Rechnung allein würde auch \(x = 14\) und \(s = 3\) zulassen, aber dieses Dreieck gibt es nicht.</p>'),
   ]),

  # ── 3.1-2 Änderungen beschreiben ─────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L1 + '#k2')],
    clips=[('Wasser im Becher', CL + 'g3-1-anim-becher'),
           ('Seite ändern, Fläche beobachten', CL + 'g3-3-anim-zaun')],
    themenseite=[('Einstieg: Wasser im Becher', T1 + '#einstieg'), ('Vier Darstellungsformen', T1 + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k2'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2c und 2d im Leitprogramm', L1 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L1 + '#k2')],
   verknuepfen=[('Zaun: Seite ändern, Fläche beobachten', T3 + '#anim-zaun'),
                ('Wasser im Becher', T1 + '#anim-becher')],
   verbindet=[('g1.3-1', 'Terme umformen')],
   stufen=[
    (r'Ich kann erklären, wie sich eine Grösse ändert, wenn die andere gleichmässig wächst.',
     r'In das abgebildete Gefäss fliesst pro Sekunde immer gleich viel Wasser. Wie verändert sich die Füllhöhe \(h\) mit der Zeit \(t\)? Welches Diagramm passt, und warum passen die beiden anderen nicht?'
     + gefaess(),
     r'<p>Unten ist das Gefäss schmal, die Füllhöhe steigt schnell. Weiter oben verteilt sich dieselbe Wassermenge auf eine grössere Fläche, die Höhe nimmt pro Sekunde immer weniger zu.</p><p>Dazu passt C: Der Graph steigt immer, wird aber flacher. A würde heissen, dass die Höhe pro Sekunde gleich viel zunimmt. Das gilt für ein überall gleich breites Gefäss. B gehört zu einem Gefäss, das nach oben schmaler wird.</p>'),
    (r'Ich kann Änderungen berechnen und den Verlauf als Ganzes beschreiben.',
     r'Ein rechteckiger Pausenplatz soll \(240\;\text{m}^2\) gross sein. Gib die Seite \(b\) als Funktion der anderen Seite \(a\) an. Wie ändert sich \(b\), wenn \(a\) von \(10\) auf \(12\;\text{m}\) wächst, und wie, wenn \(a\) von \(20\) auf \(24\;\text{m}\) wächst? Was passiert mit \(b\), wenn man \(a\) verdoppelt? Beschreibe den ganzen Zusammenhang in einem Satz.',
     r'<p><strong>Ansatz:</strong> \(a \cdot b = 240\), nach \(b\) auflösen.</p>\[ b(a) = \frac{240}{a} \]<p>\(b(10) = 24\) und \(b(12) = 20\): \(b\) nimmt um \(4\;\text{m}\) ab. \(b(20) = 12\) und \(b(24) = 10\): \(b\) nimmt nur noch um \(2\;\text{m}\) ab, obwohl \(a\) um \(4\;\text{m}\) gewachsen ist.</p><p>Verdoppelt man \(a\), halbiert sich \(b\):</p>\[ b(2a) = \frac{240}{2a} = \frac{1}{2} \cdot b(a) \]<p>Als Ganzes: Je länger \(a\) ist, desto kürzer ist \(b\), aber \(b\) nimmt immer langsamer ab und wird nie null.</p>'),
    (r'Ich kann die Änderung selbst als Funktion schreiben und damit rückwärts rechnen.',
     r'Ein quadratischer Platz besteht aus \(n\) Reihen mit je \(n\) Platten. Er wird um eine Reihe und eine Spalte grösser und ist dann wieder quadratisch. Jemand sagt: «Dafür braucht es immer gleich viele neue Platten.» Prüfe das für \(n = 4\) und \(n = 10\). Gib die Zahl \(Z(n)\) der neuen Platten an. Bei welchem \(n\) sind es \(31\)?',
     r'<p>Der Platz hat \(P(n) = n^2\) Platten. Neu dazu kommen</p>\[ P(5) - P(4) = 25 - 16 = 9 \]\[ P(11) - P(10) = 121 - 100 = 21 \]<p>Die Aussage ist falsch: Je grösser der Platz, desto mehr neue Platten braucht es.</p><p><strong>Ansatz:</strong> \(Z(n)\) ist der Unterschied zwischen zwei Quadratzahlen.</p>\[ Z(n) = (n + 1)^2 - n^2 \]\[ Z(n) = 2n + 1 \]\[ 2n + 1 = 31 \]\[ n = 15 \]<p>Kontrolle: \(16^2 - 15^2 = 256 - 225 = 31\) ✓</p>'),
   ]),

  # ── 3.1-3 vier Darstellungen, beliebige Symbole ──────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L1 + '#k2')],
    clips=[('Tabelle, Term und Graph', CL + 'g3-1-tabelle-term-graph'),
           ('Die Tabelle ist nur eine Stichprobe', CL + 'g3-1-anim-darstellungen')],
    themenseite=[('Vier Darstellungsformen', T1 + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k3'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2d im Leitprogramm', L1 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L1 + '#k2'),
                   ('Geraden- und Parabeltrainer («Ablesen» wählen)', WZ + 'parabeltrainer.html')],
   verknuepfen=[('Vier Darstellungen derselben Funktion', T1 + '#anim-darstellungen'),
                ('Riesenrad: Höhe als Funktion der Zeit', 'grundlagen/g5-5-trigonometrische-gleichungen.html#anim-riesenrad')],
   stufen=[
    (r'Ich kann prüfen, ob verschiedene Darstellungen dieselbe Funktion zeigen.',
     r'Die vier Karten sollen die Oberfläche \(O\) eines Würfels mit der Kantenlänge \(a\) beschreiben (in \(\text{cm}^2\) und cm). Eine Karte passt nicht zu den anderen. Welche? Berichtige sie.<br>(1) «Quadriere die Kantenlänge, dann nimm mal sechs.»<br>(2) \(O(a) = (6a)^2\)<br>(3) Wertetabelle<br>(4) Graph'
     + tabelle([[r'\(a\)', r'\(0\)', r'\(0.5\)', r'\(1\)', r'\(2\)'], [r'\(O(a)\)', r'\(0\)', r'\(1.5\)', r'\(6\)', r'\(24\)']], kopf='spalte')
     + bild('Kurve durch die Punkte (0 | 0), (1 | 6) und (2 | 24)', (-0.2, 2.5, -2, 30), [(lambda a: 6 * a * a, 0, 2.5)], [(1, 6), (2, 24)], schritt=(0.5, 6), einheit=(80, 5), achsen=('a', 'O')),
     r'<p>Karte (2) passt nicht. Für \(a = 1\) gibt sie \(6^2 = 36\), auf den anderen Karten ist es \(6\).</p><p>In den Worten auf Karte (1) wird zuerst quadriert, dann mal sechs gerechnet. Die Klammer auf Karte (2) dreht diese Reihenfolge um. Richtig ist</p>\[ O(a) = 6a^2 \]<p>Kontrolle mit der Tabelle: \(6 \cdot 0.5^2 = 1.5\) und \(6 \cdot 2^2 = 24\) ✓</p>'),
    (r'Ich kann von einer Darstellung in die anderen wechseln, auch mit anderen Buchstaben als \(x\) und \(y\).',
     r'Bei einer Ballonfahrt wird die Lufttemperatur \(T\) (in °C) in der Höhe \(h\) über dem Startplatz (in km) gemessen. Der Graph zeigt das Ergebnis. Schreibe die Funktion als Wertetabelle, in Worten und als Gleichung. Was bedeutet \(T(2) = 0\)?'
     + bild('Fallende Gerade durch die Gitterpunkte (0 | 12), (1 | 6), (2 | 0) und (3 | −6)', (-0.3, 4, -9, 15), [(lambda h: 12 - 6 * h, 0, 3)], [(0, 12), (1, 6), (2, 0), (3, -6)], schritt=(1, 3), einheit=(48, 7.5), achsen=('h', 'T')),
     tabelle([[r'\(h\)', r'\(0\)', r'\(1\)', r'\(2\)', r'\(3\)'], [r'\(T(h)\)', r'\(12\)', r'\(6\)', r'\(0\)', r'\(-6\)']], kopf='spalte')
     + r'<p>In Worten: Am Startplatz sind es \(12\) °C, und pro Kilometer Höhe wird es \(6\) °C kälter.</p>\[ T(h) = 12 - 6h \]<p>\(T(2) = 0\): Zwei Kilometer über dem Startplatz beträgt die Temperatur \(0\) °C.</p>'),
    (r'Ich kann entscheiden, welche Grösse das Argument ist, und das am Graphen deuten.',
     r'Eine Schachtel mit quadratischem Boden hat die Bodenkante \(a\), die Höhe \(h\) (in cm) und das Volumen \(V = a^2 \cdot h\). Einmal bleibt \(a = 2\) fest und \(h\) ändert sich, einmal bleibt \(h = 1\) fest und \(a\) ändert sich. Schreibe \(V\) beide Male als Funktion. Welcher Graph gehört wozu, und was gehört an die Achsen? Was sagt der markierte Punkt über die beiden Schachteln?'
     + dazu(bild('Zwei Graphen ohne Achsenbeschriftung: A ist eine Gerade durch den Ursprung, B eine Kurve, die immer steiler wird. Sie treffen sich im markierten Gitterpunkt (4 | 16).',
                 (-0.4, 6, -1.5, 24), [(lambda h: 4 * h, 0, 6), (lambda a: a * a, 0, 4.9)], [(4, 16)], schritt=(1, 4), einheit=(38, 7.5), achsen=('', '')),
            schrift(12 + 2.4 * 38 - 9, 12 + 16 * 7.5 - 7, 'A', farbe=KURVE), schrift(12 + 2.8 * 38 + 8, 12 + (24 - 5.76) * 7.5 + 12, 'B', farbe=KURVE)),
     r'<p><strong>Ansatz:</strong> Die feste Grösse einsetzen. Die andere ist das Argument.</p>\[ V(h) = 2^2 \cdot h = 4h \]\[ V(a) = a^2 \cdot 1 = a^2 \]<p>A ist eine Gerade durch den Ursprung und gehört zu \(V(h) = 4h\). Horizontal steht \(h\) in cm. B wird immer steiler und gehört zu \(V(a) = a^2\). Horizontal steht \(a\) in cm. Vertikal steht beide Male \(V\) in \(\text{cm}^3\).</p><p>Der Punkt \((4 \mid 16)\) gehört zu zwei verschiedenen Schachteln mit gleichem Volumen \(16\;\text{cm}^3\): Die eine hat \(a = 2\) und \(h = 4\), die andere \(a = 4\) und \(h = 1\).</p>'),
   ]),

  # ── 3.1-4 kontextspezifisch anwenden ─────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L1 + '#k2'), ('Kapitel 5', L1 + '#k5')],
    clips=[('Die Wertetabelle mit dem Rechner', CL + 'g3-1-ti30x-wertetabelle'),
           ('Tabelle, Term und Graph', CL + 'g3-1-tabelle-term-graph')],
    themenseite=[('Vier Darstellungsformen', T1 + '#darstellungen'), ('Aufgabe A6: Tank', T1 + '#A6')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k4'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2b und 2c', L1 + '#k2'), ('Aufgabe 5c im Leitprogramm', L1 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L1 + '#k2'), ('Zufallsübungen zu Kapitel 5', L1 + '#k5')],
   verknuepfen=[('Kartoffeln kaufen', T2 + '#anim-kartoffeln'),
                ('Wann ist das Budget erreicht?', 'grundlagen/g2-2a-lineare-gleichungen.html#anim-budget')],
   verbindet=[('g3.2-3', 'Geradengleichung aufstellen')],
   stufen=[
    (r'Ich kann begründen, ob Gleichung, Wertetabelle oder Graph zu einer Frage passt.',
     r'Der Druck von \(n\) Flyern kostet \(K(n) = 25 + 0.08n\) CHF. Eignet sich die Gleichung, eine Wertetabelle oder der Graph am besten? Begründe.<br>(1) Nina will den genauen Preis für \(1250\) Flyer.<br>(2) Die Druckerei will eine Preisliste für \(500\), \(1000\) und \(2000\) Flyer aushängen.<br>(3) Nina will auf einen Blick sehen, bei welchen Mengen eine zweite Druckerei günstiger ist.<br>Warum ist eine durchgezogene Linie als Graph hier nicht ganz genau?',
     r'<p>(1) Gleichung: Sie gibt jeden Wert genau. \(K(1250) = 25 + 100 = 125\), also 125 CHF.</p><p>(2) Wertetabelle: Sie zeigt einzelne Werte fertig ausgerechnet.</p><p>(3) Graph: Zeichnet man beide Druckereien ins gleiche Koordinatensystem, sieht man sofort, wo welcher Graph tiefer liegt.</p><p>\(n\) ist eine Anzahl. Halbe Flyer gibt es nicht, der Graph besteht genau genommen aus einzelnen Punkten. Die Linie macht den Verlauf nur besser sichtbar.</p>'),
    (r'Ich kann eine Situation mit Gleichung, Wertetabelle und Graph bearbeiten.',
     r'Eine Kugel rollt eine \(3.2\;\text{m}\) lange Rampe hinunter. Nach \(t\) Sekunden hat sie den Weg \(s(t) = 0.2t^2\) zurückgelegt (in Metern). Erstelle eine Wertetabelle in ganzen Sekunden, bis die Kugel unten ist, und zeichne den Graphen. Wie weit ist die Kugel nach der halben Zeit, und wann hat sie den halben Weg geschafft?',
     tabelle([[r'\(t\)', r'\(0\)', r'\(1\)', r'\(2\)', r'\(3\)', r'\(4\)'], [r'\(s(t)\)', r'\(0\)', r'\(0.2\)', r'\(0.8\)', r'\(1.8\)', r'\(3.2\)']], kopf='spalte')
     + r'<p>Nach \(4\) Sekunden ist die Kugel unten, sinnvoll ist also \(0 \leq t \leq 4\).</p>'
     + bild('Kurve von (0 | 0) über (1 | 0.2), (2 | 0.8) und (3 | 1.8) nach (4 | 3.2)', (-0.3, 5, -0.3, 4), [(lambda t: 0.2 * t * t, 0, 4)], [(0, 0), (1, 0.2), (2, 0.8), (3, 1.8), (4, 3.2)], einheit=(42, 32), achsen=('t', 's'))
     + r'<p>Halbe Zeit: \(s(2) = 0.8\), die Kugel hat erst \(0.8\;\text{m}\) geschafft. Das ist ein Viertel der Rampe.</p><p>Halber Weg:</p>\[ 0.2t^2 = 1.6 \]\[ t^2 = 8 \]\[ t = \sqrt{8} \approx 2.83 \]<p>Die Hälfte der Rampe hat die Kugel nach etwa \(2.8\) Sekunden hinter sich.</p>'),
    (r'Ich kann aus Messwerten eine Gleichung gewinnen und sagen, wo sie nicht mehr gilt.',
     r'An eine Feder werden verschiedene Massen \(m\) (in g) gehängt und die Länge \(l\) der Feder (in cm) gemessen. Gib eine Gleichung \(l(m)\) an, die zu den ersten vier Messungen passt. Welche Masse gehört zur Länge \(18.4\;\text{cm}\)? Was fällt bei der letzten Messung auf, und was heisst das für die Gleichung?'
     + tabelle([[r'\(m\)', r'\(0\)', r'\(50\)', r'\(100\)', r'\(200\)', r'\(300\)'], [r'\(l(m)\)', r'\(12\)', r'\(14\)', r'\(16\)', r'\(20\)', r'\(27\)']], kopf='spalte'),
     r'<p><strong>Ansatz:</strong> Ohne Masse ist die Feder \(12\;\text{cm}\) lang. Pro \(50\;\text{g}\) kommen \(2\;\text{cm}\) dazu, pro Gramm also \(0.04\;\text{cm}\).</p>\[ l(m) = 12 + 0.04m \]<p>Kontrolle: \(l(200) = 12 + 8 = 20\) ✓</p>\[ 12 + 0.04m = 18.4 \]\[ m = \frac{6.4}{0.04} = 160 \]<p>Zu \(18.4\;\text{cm}\) gehören \(160\;\text{g}\).</p><p>Für \(300\;\text{g}\) gibt die Gleichung \(24\;\text{cm}\), gemessen sind \(27\;\text{cm}\). Die Feder dehnt sich dort stärker, die Gleichung passt nicht mehr. Bestätigt ist sie nur für \(0 \leq m \leq 200\). Wo genau zwischen \(200\) und \(300\;\text{g}\) sie aufhört zu gelten, zeigt die Tabelle nicht.</p>'),
   ]),

  # ── 3.1-5 Notationen ─────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 3', L1 + '#k3')],
    clips=[('Vom Term zur Funktion', CL + 'g3-1-tabelle-term-graph'),
           ('Definitionsmenge und Wertemenge', CL + 'g3-1-definitions-und-wertemenge')],
    themenseite=[('Drei Schreibweisen', T1 + '#notationen')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k5'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgabe 1a', L1 + '#k1'), ('Aufgabe 3d im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Notationstrainer: Mengen und Intervalle', WZ + 'notationstrainer.html'),
                   ('Zufallsübungen zu Kapitel 1', L1 + '#k1')],
   verknuepfen=[('Intervalle: drei Schreibweisen', 'grundlagen/g1-2-zahlen-grundoperationen.html#anim-intervalle'),
                ('Schreibweisen für den Scheitelpunkt', T3 + '#definition')],
   stufen=[
    (r'Ich kann erklären, was die einzelnen Schreibweisen bedeuten.',
     r'Es geht um die Funktion \(f\) mit \(f(x) = x^2 + 2x\) und \(D = \mathbb{R}\). Stimmen die Aussagen? Berichtige, was falsch ist.<br>(1) «\(x^2 + 2x\) ist die Funktionsgleichung.»<br>(2) «\(t \longmapsto t^2 + 2t\) mit \(D = \mathbb{R}\) ist dieselbe Funktion.»<br>(3) «\(f(x) = 15\) heisst: Setze \(15\) ein.»',
     r'<p>(1) Falsch. \(x^2 + 2x\) ist der Funktionsterm. Die Funktionsgleichung ist \(y = x^2 + 2x\).</p><p>(2) Richtig. Der Buchstabe für das Argument ist frei. Jeder Zahl wird derselbe Wert zugeordnet, und die Definitionsmenge ist gleich.</p><p>(3) Falsch. \(15\) ist der Funktionswert, gesucht sind die Argumente dazu: \(x = 3\) und \(x = -5\), denn \(9 + 6 = 15\) und \(25 - 10 = 15\). «Setze \(15\) ein» schreibt man \(f(15)\).</p>'),
    (r'Ich kann eine Funktion in allen Schreibweisen notieren.',
     r'Die Funktion \(g\) verdoppelt eine Zahl und zieht das Ergebnis von \(10\) ab. Eingesetzt werden alle reellen Zahlen von \(-1\) bis und mit \(3\). Schreibe den Funktionsterm, die Funktionsgleichung, die Zuordnungsvorschrift und die Vollform \(g : D \longrightarrow W\) mit der Wertemenge.',
     r'<p>Funktionsterm: \(g(x)\), hier \(10 - 2x\)</p><p>Funktionsgleichung: \(y = 10 - 2x\)</p><p>Zuordnungsvorschrift: \(x \longmapsto 10 - 2x\)</p><p>Für die Vollform fehlt noch \(W\). Der Graph ist eine fallende Gerade, darum liegen der grösste und der kleinste Wert am Rand:</p>\[ g(-1) = 12, \quad g(3) = 4 \]\[ g : [-1;\, 3] \longrightarrow [4;\, 12] \]\[ x \longmapsto 10 - 2x \]<p>Der linke Rand von \(D\) gibt hier den rechten Rand von \(W\).</p>'),
    (r'Ich kann an der Vollform ablesen, ob zwei Funktionen gleich sind.',
     r'Gegeben sind drei Funktionen:\[ f : [0;\, 4] \longrightarrow [0;\, 16],\; x \longmapsto x^2 \]\[ g : [-4;\, 4] \longrightarrow [0;\, 16],\; x \longmapsto x^2 \]\[ h : [0;\, 4] \longrightarrow [0;\, 16],\; t \longmapsto t^2 \]Welche zwei sind gleich? Woran erkennt man am Graphen, dass die dritte anders ist? Bei welcher hat die Gleichung «Funktionswert gleich \(9\)» zwei Lösungen? Notiere eine Funktion mit derselben Vorschrift und \(W = [4;\, 16]\).',
     r'<p>\(f\) und \(h\) sind gleich: gleiche Definitionsmenge, gleiche Vorschrift. Der Name des Arguments spielt keine Rolle.</p><p>\(g\) hat eine andere Definitionsmenge. Ihr Graph ist ein Parabelbogen links und rechts der \(y\)-Achse, bei \(f\) und \(h\) gibt es nur die rechte Hälfte.</p><p>Zwei Lösungen gibt es nur bei \(g\), nämlich \(-3\) und \(3\). Bei \(f\) und \(h\) gehört \(-3\) nicht zu \(D\).</p><p>Für \(W = [4;\, 16]\) müssen die Quadrate von \(4\) bis \(16\) reichen, also zum Beispiel</p>\[ k : [2;\, 4] \longrightarrow [4;\, 16],\; x \longmapsto x^2 \]<p>Auch \(D = [-4;\, -2]\) ist möglich.</p>'),
   ]),

  # ── 3.1-6 Gleichungen visualisieren ──────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 4', L1 + '#k4')],
    clips=[('Nullstellen bestimmen', CL + 'g3-1-nullstellen'),
           ('Nullstellen zählen', CL + 'g3-1-anim-parabel')],
    themenseite=[('Schnittpunkte mit den Achsen', T1 + '#achsenschnitte'), ('Schnittpunkte zweier Graphen', T1 + '#schnittpunkte')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k6'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 4b bis 4d im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Quadratische Gleichung, dreimal gesehen', QG + '#anim-darstellungen'),
                ('Trigonometrische Gleichung an der Kurve', 'grundlagen/g5-5-trigonometrische-gleichungen.html#anim-kurven')],
   stufen=[
    (r'Ich kann erklären, wie man die Lösungen einer Gleichung im Bild sieht.',
     r'Ben löst die Gleichung \((x + 1)^2 = 4\) mit diesem Bild und schreibt \(\mathbb{L} = \{(-3 \mid 4);\, (1 \mid 4)\}\). Welche zwei Funktionen hat er gezeichnet? Was stimmt an der Lösungsmenge nicht? Wie sieht man im Bild, dass \((x + 1)^2 = -2\) keine Lösung hat?'
     + bild('Nach oben geöffnete Parabel mit Scheitelpunkt (−1 | 0) und Horizontale auf der Höhe 4, Schnittpunkte (−3 | 4) und (1 | 4) markiert', (-5, 3, -3, 7), [lambda x: (x + 1) ** 2, lambda x: 4], [(-3, 4), (1, 4)], einheit=(26, 20)),
     r'<p>Jede Seite der Gleichung ist eine Funktion: \(f(x) = (x + 1)^2\) gibt die Parabel, \(g(x) = 4\) die Horizontale.</p><p>Gesucht sind Zahlen \(x\), nicht Punkte. Die Lösungen sind die \(x\)-Koordinaten der Schnittpunkte: \(\mathbb{L} = \{-3;\, 1\}\). Die \(4\) ist der gemeinsame Funktionswert.</p><p>Für \(-2\) liegt die Horizontale unter der \(x\)-Achse, die Parabel liegt nirgends darunter. Es gibt keinen Schnittpunkt, also \(\mathbb{L} = \{\,\}\).</p>'),
    (r'Ich kann eine Gleichung mit zwei Graphen lösen und die Lösungen prüfen.',
     r'Löse die Gleichung \(0.5x^2 = x + 4\) grafisch: Fasse beide Seiten als Funktionen auf, zeichne die Graphen und lies die Lösungen ab. Kontrolliere durch Einsetzen.',
     r'<p><strong>Ansatz:</strong> \(f(x) = 0.5x^2\) und \(g(x) = x + 4\).</p>'
     + bild('Parabel und steigende Gerade mit den Schnittpunkten (−2 | 2) und (4 | 8)', (-5, 6, -1, 10), [lambda x: 0.5 * x * x, lambda x: x + 4], [(-2, 2), (4, 8)], einheit=(20, 18))
     + r'<p>Die Graphen treffen sich an den Stellen \(-2\) und \(4\).</p><p>Kontrolle für \(x = -2\): links \(0.5 \cdot 4 = 2\), rechts \(-2 + 4 = 2\) ✓</p><p>Kontrolle für \(x = 4\): links \(0.5 \cdot 16 = 8\), rechts \(4 + 4 = 8\) ✓</p>\[ \mathbb{L} = \{-2;\, 4\} \]'),
    (r'Ich kann am Bild begründen, wie viele Lösungen es gibt, und eine Lösung annähern.',
     r'Gegeben ist die Gleichung \(\sqrt{x} = 3 - 0.5x\). Begründe mit einer Skizze, dass sie genau eine Lösung hat. Nähere diese mit der Tabellenfunktion des Rechners auf eine Dezimale an, ohne die Gleichung umzuformen.',
     r'<p><strong>Ansatz:</strong> \(f(x) = \sqrt{x}\) und \(g(x) = 3 - 0.5x\).</p>'
     + bild('Wurzelkurve und fallende Gerade, die sich einmal schneiden, zwischen 2 und 3', (-0.3, 7, -0.4, 4), [(lambda x: math.sqrt(x), 0, 7), (lambda x: 3 - 0.5 * x, 0, 6.6)], [], einheit=(34, 34))
     + r'<p>\(f\) steigt immer, \(g\) fällt immer. Bei \(x = 0\) liegt \(f\) tiefer als \(g\), bei \(x = 4\) höher (\(2 \gt 1\)). Dazwischen schneiden sich die Graphen, und danach können sie sich nicht nochmals treffen.</p>'
     + tabelle([[r'\(x\)', r'\(f(x)\)', r'\(g(x)\)'], [r'\(2.6\)', r'\(1.612\)', r'\(1.7\)'], [r'\(2.7\)', r'\(1.643\)', r'\(1.65\)'], [r'\(2.75\)', r'\(1.658\)', r'\(1.625\)'], [r'\(2.8\)', r'\(1.673\)', r'\(1.6\)']])
     + r'<p>Zwischen \(2.7\) und \(2.75\) wechselt die grössere Spalte. Dort liegt die Lösung, gerundet \(x \approx 2.7\).</p>'),
   ]),

  # ── 3.1-7 Schnittpunkte ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 5', L1 + '#k5')],
    clips=[('Gleichsetzen, dann einsetzen', CL + 'g3-1-schnittpunkte'),
           ('Die Diskriminante zählt mit', CL + 'g3-1-anim-schnittpunkte')],
    themenseite=[('Schnittpunkte zweier Graphen', T1 + '#schnittpunkte')]),
   lernpfad=[('Lernpfad', 'lernpfade/funktionen-grundlagen.html#k7'), ('Anwendungen', 'lernpfade/funktionen-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 5a, 5b und 5d im Leitprogramm', L1 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L1 + '#k5'),
                   ('Steckbrieftrainer: Schnittpunkte', WZ + 'steckbrieftrainer.html#thema=schnitt')],
   verknuepfen=[('Gerade und Parabel verschieben', T1 + '#anim-schnittpunkte'),
                ('Gleichungssystem als Schnittpunkt', LGS + '#anim-kino')],
   verbindet=[('g2.2-2', 'Quadratische Gleichungen lösen')],
   stufen=[
    (r'Ich kann erklären, warum ein abgelesener Schnittpunkt eine Rechnung braucht.',
     r'Mia liest für \(f(x) = x + 1\) und \(g(x) = -x + 5.2\) im Bild den Schnittpunkt \(S(2 \mid 3)\) ab. Zeige durch Einsetzen, dass das nicht stimmt. Berechne den richtigen Schnittpunkt. Warum fällt der Fehler im Bild kaum auf?'
     + bild('Steigende und fallende Gerade, die sich in der Nähe des Gitterpunkts (2 | 3) schneiden', (-1, 6, -1, 6), [lambda x: x + 1, lambda x: 5.2 - x], [], einheit=(28, 28)),
     r'<p>\(f(2) = 3\), aber \(g(2) = -2 + 5.2 = 3.2\). Im Schnittpunkt müssten beide Funktionen denselben Wert haben.</p><p><strong>Ansatz:</strong> \(f(x) = g(x)\)</p>\[ x + 1 = -x + 5.2 \]\[ 2x = 4.2 \]\[ x = 2.1 \]<p>\(f(2.1) = 3.1\) und \(g(2.1) = 3.1\) ✓, also \(S(2.1 \mid 3.1)\).</p><p>Der Unterschied beträgt nur \(0.1\) Einheiten. Das entspricht etwa der Dicke der gezeichneten Linien. Ein abgelesener Punkt ist darum erst sicher, wenn er beide Gleichungen erfüllt.</p>'),
    (r'Ich kann Schnittpunkte zeichnen, ablesen und berechnen.',
     r'Bestimme die Schnittpunkte der Graphen von \(f(x) = -x^2 - 4x + 1\) und \(g(x) = -x - 3\) zuerst mit einer Zeichnung, dann mit einer Rechnung.',
     r'<p>Wertetabelle für \(f\), dann zeichnen:</p>'
     + tabelle([[r'\(x\)', r'\(-5\)', r'\(-4\)', r'\(-3\)', r'\(-2\)', r'\(-1\)', r'\(0\)', r'\(1\)'], [r'\(f(x)\)', r'\(-4\)', r'\(1\)', r'\(4\)', r'\(5\)', r'\(4\)', r'\(1\)', r'\(-4\)']], kopf='')
     + bild('Nach unten geöffnete Parabel und fallende Gerade mit den Schnittpunkten (−4 | 1) und (1 | −4)', (-6, 3, -6, 6), [lambda x: -x * x - 4 * x + 1, lambda x: -x - 3], [(-4, 1), (1, -4)], einheit=(23, 18))
     + r'<p>Abgelesen: \((-4 \mid 1)\) und \((1 \mid -4)\).</p><p><strong>Ansatz:</strong> \(f(x) = g(x)\)</p>\[ -x^2 - 4x + 1 = -x - 3 \]\[ -x^2 - 3x + 4 = 0 \]\[ x^2 + 3x - 4 = 0 \]\[ (x + 4)(x - 1) = 0 \]\[ x_1 = -4, \quad x_2 = 1 \]<p>Einsetzen in \(g\): \(g(-4) = 1\) und \(g(1) = -4\). Die Schnittpunkte sind \(S_1(-4 \mid 1)\) und \(S_2(1 \mid -4)\).</p>'),
    (r'Ich kann eine Situation als Schnitt zweier Graphen auffassen und die Lösungen deuten.',
     r'Am Fuss eines Hangs wird ein Ball hangaufwärts geworfen. Seine Flugbahn ist \(h(x) = -0.1x^2 + x + 2\), der Hang ist \(g(x) = 0.2x\). \(x\) ist die horizontale Entfernung vom Abwurf (alles in Metern). Wo trifft der Ball auf den Hang? Warum hat die Gleichung eine zweite Lösung, und warum zählt sie nicht? Wie weit käme der Ball auf ebenem Boden?',
     r'<p><strong>Ansatz:</strong> Beim Auftreffen sind Flugbahn und Hang gleich hoch, \(h(x) = g(x)\).</p>\[ -0.1x^2 + x + 2 = 0.2x \]\[ -0.1x^2 + 0.8x + 2 = 0 \]\[ x^2 - 8x - 20 = 0 \]\[ (x - 10)(x + 2) = 0 \]<p>\(x = 10\) und \(g(10) = 2\): Der Ball trifft bei \((10 \mid 2)\) auf, horizontal \(10\;\text{m}\) vom Abwurf entfernt und \(2\;\text{m}\) über dem Fuss des Hangs.</p><p>Bei \(x = -2\) schneiden sich die verlängerten Graphen auch. Diese Stelle liegt aber hinter dem Abwurf, dort fliegt der Ball nicht.</p><p>Auf ebenem Boden zählt \(h(x) = 0\):</p>\[ -0.1x^2 + x + 2 = 0 \]\[ x^2 - 10x - 20 = 0 \]\[ x = 5 + \sqrt{45} \approx 11.7 \]<p>Die zweite Lösung ist wieder negativ. Der Ball käme etwa \(11.7\;\text{m}\) weit.</p>'),
   ]),
 ]),

 dict(nr='3.2', titel='Lineare Funktionen', seite=T2, kompetenzen=[

  # ── 3.2-1 Graph darstellen ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2 + '#k1')],
    clips=[('Der y-Achsenabschnitt', CL + 'g3-2-achsenabschnitt'),
           ('Gerade zeichnen', CL + 'g3-2-anim-a2-zeichnen')],
    themenseite=[('Die drei Darstellungen', T2 + '#darstellungen'), ('Abschnittsweise lineare Funktionen', T2 + '#abschnittsweise')]),
   lernpfad=[('Lernpfad', 'lernpfade/lineare-funktionen.html#k1'), ('Anwendungen', 'lernpfade/lineare-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1a und 1e im Leitprogramm', L2 + '#k1')],
   automatisieren=[('Geraden- und Parabeltrainer («Gerade» wählen)', WZ + 'parabeltrainer.html')],
   verknuepfen=[('Kartoffeln kaufen', T2 + '#anim-kartoffeln'),
                ('Gleichungssystem als Schnittpunkt', LGS + '#anim-kino')],
   verbindet=[('g3.1-4', 'Funktionen kontextspezifisch anwenden')],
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
   lernpfad=[('Lernpfad', 'lernpfade/lineare-funktionen.html#k2'), ('Anwendungen', 'lernpfade/lineare-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L2 + '#k2')],
   automatisieren=[('Geraden- und Parabeltrainer («Gerade» wählen)', WZ + 'parabeltrainer.html'),
                   ('Zufallsübungen zu Kapitel 1', L2 + '#k1')],
   verknuepfen=[('Fixkosten und Kilopreis', T2 + '#anim-kartoffeln'),
                ('Lösungsfälle im Geradenbüschel', LGS + '#anim-bueschel')],
   verbindet=[('g3.1-4', 'Funktionen kontextspezifisch anwenden')],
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
    themenseite=[('Funktionsgleichung aufstellen', T2 + '#gleichung-aufstellen'), ('Parallele und senkrechte Geraden', T2 + '#parallel-senkrecht'), ('Schnittpunkte zweier Graphen', T1 + '#schnittpunkte')]),
   lernpfad=[('Lernpfad', 'lernpfade/lineare-funktionen.html#k3'), ('Anwendungen', 'lernpfade/lineare-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L2 + '#k4')],
   automatisieren=[('Steckbrieftrainer: Geraden', WZ + 'steckbrieftrainer.html#thema=gerade')],
   verknuepfen=[('Schnittpunkte von Gerade und Parabel', 'grundlagen/g3-1-grundlagen.html#anim-schnittpunkte'),
                ('Ansatz-Trainer für Textaufgaben', 'grundlagen/g2-modellieren.html#trainer')],
   verbindet=[('g5.2-2', 'Mittelsenkrechte')],
   stufen=[
    (r'Ich kann sagen, welche Angaben eine Gerade festlegen.',
     r'Bei welchen Angaben gibt es genau eine Gerade?<br>(1) \(m = 2\) und \(b = -5\)<br>(2) nur der Punkt \(P(3 \mid 4)\)<br>(3) zwei verschiedene Punkte<br>(4) parallel zu \(y = 4x\) und durch \(P(1 \mid 1)\)<br>(5) nur die Steigung \(m = 3\)',
     r'<p>Genau eine Gerade gibt es bei (1), (3) und (4). Bei (2) gehen unendlich viele Geraden durch \(P\), bei (5) gibt es unendlich viele parallele Geraden.</p><p>Es braucht also zwei Angaben, zum Beispiel Steigung und Punkt. Liegen bei (3) die Punkte vertikal übereinander, ist die Gerade kein Graph einer Funktion.</p>'),
    (r'Ich kann die Gleichung aus zwei Punkten bestimmen und mit einer Probe kontrollieren.',
     r'Bestimme die Gleichung der Geraden durch \(A(-2 \mid 5)\) und \(B(4 \mid -4)\).',
     r'<p><strong>Ansatz:</strong> \(y = m \cdot x + b\), zuerst die Steigung.</p>\[ m = \frac{-4 - 5}{4 - (-2)} = \frac{-9}{6} = -1.5 \]<p>\(A\) einsetzen:</p>\[ 5 = -1.5 \cdot (-2) + b \]\[ b = 2 \]\[ f(x) = -1.5x + 2 \]<p>Probe mit \(B\): \(f(4) = -6 + 2 = -4\) ✓</p>'),
    (r'Ich kann eine geometrische Bedingung in eine Geradengleichung übersetzen.',
     r'Zwei Dörfer liegen bei \(A(1 \mid 2)\) und \(B(5 \mid 4)\), die Strasse verläuft auf der \(x\)-Achse (Angaben in Kilometern). An der Strasse soll eine Haltestelle entstehen, die von beiden Dörfern gleich weit entfernt ist. Wo?',
     r'<p><strong>Ansatz:</strong> Gleich weit von \(A\) und \(B\) entfernt sind die Punkte der Mittelsenkrechten. Sie geht durch die Mitte \(M(3 \mid 3)\) und steht senkrecht auf \(AB\).</p>\[ m_{AB} = \frac{4 - 2}{5 - 1} = \frac{1}{2} \]\[ m = -2 \]<p>\(M\) einsetzen:</p>\[ 3 = -2 \cdot 3 + b \]\[ b = 9 \]<p>Die Mittelsenkrechte \(y = -2x + 9\) schneidet die \(x\)-Achse:</p>\[ 0 = -2x + 9 \]\[ x = 4.5 \]<p>Die Haltestelle liegt bei \((4.5 \mid 0)\). Kontrolle mit den Quadraten der Abstände: \(3.5^2 + 2^2 = 16.25\) und \(0.5^2 + 4^2 = 16.25\) ✓</p>'),
   ]),
 ]),

 dict(nr='3.3', titel='Quadratische Funktionen', seite=T3, kompetenzen=[

  # ── 3.3-1 Formen erläutern und überführen ────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 2', L3 + '#k2'), ('Kapitel 3', L3 + '#k3')],
    clips=[('Drei Formen, drei Blicke', CL + 'g3-3-lp-drei-formen'),
           ('Zwischen den Formen wechseln', CL + 'g3-3-formen-wechseln')],
    themenseite=[('Definition und die drei Formen', T3 + '#definition'), ('Umwandeln zwischen den Formen', T3 + '#umwandeln')]),
   lernpfad=[('Lernpfad', 'lernpfade/quadratische-funktionen.html#k1'), ('Anwendungen', 'lernpfade/quadratische-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e im Leitprogramm', L3 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', L3 + '#k2'),
                   ('Termtrainer: Binome und Faktorisieren', WZ + 'termtrainer.html#thema=binome,faktorisieren')],
   verknuepfen=[('Eine Parabel, drei Schreibweisen', T3 + '#anim-darstellungen'),
                ('Quadratisch ergänzen als Fläche', QG + '#anim-flaechenmodell')],
   verbindet=[('g3.3-2', 'Formen geometrisch interpretieren')],
   stufen=[
    (r'Ich kann erklären, wozu die drei Formen gut sind und dass sie dieselbe Funktion beschreiben.',
     r'Zeige, dass alle drei Terme dieselbe Funktion \(f\) beschreiben:<br>(A) \(-(x + 1)^2 + 9\)<br>(B) \(-(x - 2)(x + 4)\)<br>(C) \(-x^2 - 2x + 8\)<br>Welche Form nimmst du für welche Frage? Beantworte sie: Wo schneidet der Graph die \(x\)-Achse? Welches ist der grösste Funktionswert? Wie gross ist \(f(0)\)?',
     r'<p>(A) und (B) ausmultiplizieren:</p>\[ -(x^2 + 2x + 1) + 9 = -x^2 - 2x + 8 \]\[ -(x^2 + 2x - 8) = -x^2 - 2x + 8 \]<p>Beide geben (C).</p><p>Schnitt mit der \(x\)-Achse: Produktform (B), denn ein Produkt ist null, wenn ein Faktor null ist. Die Nullstellen sind \(2\) und \(-4\).</p><p>Grösster Wert: Scheitelform (A). Das Quadrat ist nie negativ und wird abgezogen, also ist \(9\) der grösste Wert, bei \(x = -1\).</p><p>\(f(0)\): Grundform (C), dort bleibt nur der letzte Summand: \(f(0) = 8\).</p>'),
    (r'Ich kann die Grundform in die Scheitelform und in die Produktform umwandeln.',
     r'Bringe \(f(x) = 3x^2 + 6x - 24\) in die Scheitelform und in die Produktform. Kontrolliere eines der Ergebnisse.',
     r'<p><strong>Scheitelform:</strong> \(3\) ausklammern und quadratisch ergänzen.</p>\[ 3(x^2 + 2x) - 24 \]\[ 3(x^2 + 2x + 1 - 1) - 24 \]\[ 3(x + 1)^2 - 3 - 24 \]\[ f(x) = 3(x + 1)^2 - 27 \]<p><strong>Produktform:</strong> \(3\) ausklammern und faktorisieren. Produkt \(-8\), Summe \(2\): Das sind \(4\) und \(-2\).</p>\[ 3(x^2 + 2x - 8) \]\[ f(x) = 3(x + 4)(x - 2) \]<p>Kontrolle mit \(x = 0\): \(3 \cdot 1 - 27 = -24\) und \(3 \cdot 4 \cdot (-2) = -24\) ✓</p>'),
    (r'Ich kann entscheiden, wann es eine Produktform gibt.',
     r'Für welche Zahlen \(c\) lässt sich \(f(x) = x^2 + 10x + c\) in der Produktform schreiben? Begründe mit der Scheitelform. Gib die Produktform für \(c = 16\) und für den grössten möglichen Wert von \(c\) an.',
     r'<p><strong>Ansatz:</strong> Die Produktform gibt es nur, wenn \(f\) Nullstellen hat. Zuerst quadratisch ergänzen:</p>\[ f(x) = x^2 + 10x + 25 - 25 + c \]\[ f(x) = (x + 5)^2 + (c - 25) \]<p>Die Parabel ist nach oben geöffnet, der Scheitelpunkt ist \(S(-5 \mid c - 25)\). Nullstellen gibt es, wenn er nicht über der \(x\)-Achse liegt:</p>\[ c - 25 \leq 0 \]\[ c \leq 25 \]<p>Für \(c = 16\): Produkt \(16\), Summe \(10\), also \(2\) und \(8\).</p>\[ f(x) = (x + 2)(x + 8) \]<p>Für \(c = 25\) liegt der Scheitelpunkt auf der \(x\)-Achse, beide Faktoren sind gleich:</p>\[ f(x) = (x + 5)(x + 5) = (x + 5)^2 \]'),
   ]),

  # ── 3.3-2 geometrisch interpretieren ─────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2'), ('Kapitel 3', L3 + '#k3')],
    clips=[('Zur Scheitelform', CL + 'g3-3-lp-verschieben'),
           ('c hebt, die Symmetrieachse bleibt', CL + 'g3-3-lp-achse-bleibt')],
    themenseite=[('Die drei Darstellungen', T3 + '#darstellungen'), ('Die Diskriminante', T3 + '#diskriminante'), ('Parabel und Gerade', T3 + '#parabel-gerade'), ('Typen', T3 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/quadratische-funktionen.html#k2'), ('Anwendungen', 'lernpfade/quadratische-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d', L3 + '#k1'), ('Aufgaben 3a bis 3e im Leitprogramm', L3 + '#k3')],
   automatisieren=[('Geraden- und Parabeltrainer (Parabeln)', WZ + 'parabeltrainer.html'),
                   ('Zufallsübungen zu Kapitel 1', L3 + '#k1')],
   verknuepfen=[('Parabel heben, Nullstellen zählen', T3 + '#anim-diskriminante'),
                ('Diskriminante am Zahlenstrahl', QG + '#anim-d-zahlenstrahl')],
   stufen=[
    (r'Ich kann ohne Zeichnung sagen, wie eine Parabel liegt und aussieht.',
     r'Vergleiche ohne zu zeichnen die Parabeln von \(f(x) = -2(x - 3)^2 + 5\) und \(g(x) = \frac{1}{2}(x - 3)^2 + 5\). Was haben sie gemeinsam? Worin unterscheiden sie sich? Wie viele Nullstellen hat jede? Begründe mit der Lage, ohne zu rechnen.',
     r'<p>Gemeinsam: Beide haben den Scheitelpunkt \(S(3 \mid 5)\) und die Symmetrieachse \(x = 3\).</p><p>Verschieden: \(f\) ist nach unten geöffnet (\(-2 \lt 0\)) und schmaler als die Normalparabel. \(g\) ist nach oben geöffnet (\(\frac{1}{2} \gt 0\)) und breiter.</p><p>Der Scheitelpunkt liegt über der \(x\)-Achse. \(f\) kommt von dort nach unten und schneidet die Achse links und rechts: zwei Nullstellen. \(g\) steigt von dort nach oben: keine Nullstelle.</p>'),
    (r'Ich kann Öffnung, Nullstellen, Scheitelpunkt und Achsenabschnitt bestimmen und die Parabel skizzieren.',
     r'Gegeben ist \(f(x) = -\frac{1}{2}(x + 2)(x - 6)\). Bestimme Öffnung, Nullstellen, Scheitelpunkt und \(y\)-Achsenabschnitt und skizziere die Parabel.',
     r'<p>Öffnung: \(a = -\frac{1}{2} \lt 0\), also nach unten.</p><p>Nullstellen: \(x_1 = -2\) und \(x_2 = 6\).</p><p>Scheitelpunkt: Er liegt in der Mitte der Nullstellen.</p>\[ u = \frac{-2 + 6}{2} = 2 \]\[ v = f(2) = -\tfrac{1}{2} \cdot 4 \cdot (-4) = 8 \]<p>\(y\)-Achsenabschnitt:</p>\[ f(0) = -\tfrac{1}{2} \cdot 2 \cdot (-6) = 6 \]<p>Mit \(S(2 \mid 8)\) und \((0 \mid 6)\) gehört wegen der Symmetrie auch \((4 \mid 6)\) dazu.</p>'
     + bild('Nach unten geöffnete Parabel durch (−2 | 0), (0 | 6), (2 | 8), (4 | 6) und (6 | 0)', (-4, 8, -3, 10), [lambda x: -0.5 * (x + 2) * (x - 6)], [(-2, 0), (0, 6), (2, 8), (4, 6), (6, 0)], einheit=(19, 17), text=(4, 2))),
    (r'Ich kann von der Lage der Parabel auf die Zahlen der Grundform schliessen.',
     r'Das Bild zeigt die Parabel von \(f(x) = ax^2 + bx + c\) ohne Zahlen an den Achsen. Welches Vorzeichen haben \(a\), \(b\), \(c\) und die Diskriminante \(D\)? Danach wird die Parabel vertikal nach unten geschoben, bis sie die \(x\)-Achse nur noch berührt. Welche der vier Zahlen ändern sich, und wie?'
     + bild('Parabel ohne Zahlen: nach unten geöffnet, Scheitelpunkt rechts der y-Achse und über der x-Achse, schneidet die y-Achse unter dem Ursprung', (-2, 8, -5, 4), [lambda x: -0.5 * (x - 3) ** 2 + 2], [], schritt=(100, 100), einheit=(24, 20)),
     r'<p>\(a \lt 0\): Die Parabel ist nach unten geöffnet.</p><p>\(c \lt 0\): Sie schneidet die \(y\)-Achse unter dem Ursprung.</p><p>\(D \gt 0\): Es gibt zwei Nullstellen.</p><p>\(b \gt 0\): Der Scheitelpunkt liegt rechts der \(y\)-Achse, also ist</p>\[ u = -\frac{b}{2a} \gt 0 \]<p>Weil \(2a\) negativ ist, muss \(b\) positiv sein.</p><p>Beim Schieben nach unten bleibt die Form gleich (\(a\)), und die Symmetrieachse bleibt an ihrem Ort (also auch \(b\)). Nur \(c\) wird kleiner. Dadurch nimmt \(D\) ab. Beim Berühren gibt es genau eine Nullstelle, dann ist \(D = 0\).</p>'),
   ]),

  # ── 3.3-3 Gleichung aufstellen ───────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 4', L3 + '#k4')],
    clips=[('Den Faktor a finden', CL + 'g3-3-lp-a-finden')],
    themenseite=[('Funktionsgleichung aufstellen', T3 + '#aufstellen'), ('Anwendungen der drei Formen', T3 + '#anwendungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/quadratische-funktionen.html#k3'), ('Anwendungen', 'lernpfade/quadratische-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4e im Leitprogramm', L3 + '#k4')],
   automatisieren=[('Steckbrieftrainer: Parabeln', WZ + 'steckbrieftrainer.html#thema=parabel'),
                   ('Zufallsübungen zu Kapitel 4', L3 + '#k4')],
   verknuepfen=[('Wurfparabel', T3 + '#anim-wurfparabel'),
                ('Gerade aus Angaben aufstellen', T2 + '#gleichung-aufstellen')],
   verbindet=[('g3.1-4', 'Funktionen kontextspezifisch anwenden'), ('g3.3-2', 'Scheitelpunkt bestimmen')],
   stufen=[
    (r'Ich kann den passenden Ansatz wählen und sagen, ob die Angaben reichen.',
     r'Welche Form nimmst du als Ansatz? Bei welchen Angaben gibt es genau eine Parabel?<br>(1) Scheitelpunkt \(S(4 \mid -1)\) und Punkt \(P(0 \mid 7)\)<br>(2) Nullstellen \(-3\) und \(5\)<br>(3) Punkte \((0 \mid 2)\), \((1 \mid 5)\) und \((4 \mid 2)\)<br>(4) Scheitelpunkt \(S(3 \mid 0)\) und Nullstelle \(3\)',
     r'<p>(1) Scheitelform. Offen ist nur \(a\), der Punkt \(P\) legt es fest: genau eine Parabel.</p><p>(2) Produktform. Für \(a\) fehlt eine Angabe: unendlich viele Parabeln.</p><p>(3) Grundform. Drei Punkte geben drei Gleichungen für \(a\), \(b\) und \(c\): genau eine Parabel.</p><p>(4) Scheitelform. Die Nullstelle \(3\) ist der Scheitelpunkt selbst und bringt nichts Neues. \(a\) bleibt offen: unendlich viele Parabeln.</p>'),
    (r'Ich kann die Gleichung aus drei Punkten bestimmen.',
     r'Eine Parabel geht durch \(A(0 \mid 3)\), \(B(1 \mid 0)\) und \(C(3 \mid 6)\). Bestimme ihre Gleichung.',
     r'<p><strong>Ansatz:</strong> \(f(x) = ax^2 + bx + c\), alle drei Punkte einsetzen.</p><p>\(A\) gibt \(c = 3\). Damit bleiben</p>\[ a + b + 3 = 0 \]\[ 9a + 3b + 3 = 6 \]<p>Die erste Gleichung gibt \(b = -a - 3\). In die zweite einsetzen:</p>\[ 9a + 3(-a - 3) + 3 = 6 \]\[ 6a - 6 = 6 \]\[ a = 2 \]\[ b = -5 \]\[ f(x) = 2x^2 - 5x + 3 \]<p>Probe mit \(C\): \(f(3) = 18 - 15 + 3 = 6\) ✓</p>'),
    (r'Ich kann aus Messwerten eine quadratische Funktion gewinnen und damit weiterrechnen.',
     r'Ein Ball wird vertikal hochgeworfen und gefilmt. Aus dem Film stammen die Höhen \(h\) (in m) zu den Zeiten \(t\) (in s). Zeige, dass alle vier Werte zu einer quadratischen Funktion passen, und gib sie an. Wie hoch steigt der Ball?'
     + tabelle([[r'\(t\)', r'\(0\)', r'\(0.5\)', r'\(1\)', r'\(1.5\)'], [r'\(h(t)\)', r'\(1.5\)', r'\(4\)', r'\(4\)', r'\(1.5\)']], kopf='spalte'),
     r'<p><strong>Ansatz:</strong> \(h(t) = at^2 + bt + c\), drei Werte einsetzen, den vierten zur Kontrolle nehmen.</p><p>\(h(0) = 1.5\) gibt \(c = 1.5\). Aus \(h(1) = 4\) und \(h(0.5) = 4\) folgt</p>\[ a + b = 2.5 \]\[ 0.25a + 0.5b = 2.5 \]<p>Zweite Gleichung mal \(2\), dann von der ersten abziehen:</p>\[ 0.5a + b = 5 \]\[ 0.5a = -2.5 \]\[ a = -5, \quad b = 7.5 \]\[ h(t) = -5t^2 + 7.5t + 1.5 \]<p>Kontrolle: \(h(1.5) = -11.25 + 11.25 + 1.5 = 1.5\) ✓ Auch der vierte Wert passt.</p><p>Der höchste Punkt liegt wegen der Symmetrie in der Mitte zwischen \(0.5\) und \(1\), also bei \(t = 0.75\):</p>\[ h(0.75) = 4.3125 \]<p>Der Ball steigt auf rund \(4.3\;\text{m}\). Dieser Wert steht nicht in der Tabelle.</p>'),
   ]),

  # ── 3.3-4 Extremwertaufgaben ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 5', L3 + '#k5')],
    clips=[('Die grösste Fläche liegt in der Mitte', CL + 'g3-3-lp-mitte'),
           ('Den Scheitelpunkt bestimmen', CL + 'g3-3-scheitelpunkt-bestimmen')],
    themenseite=[('Der Zaun mit dem grössten Feld', T3 + '#extremwert')]),
   lernpfad=[('Lernpfad', 'lernpfade/quadratische-funktionen.html#k4'), ('Anwendungen', 'lernpfade/quadratische-funktionen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5g im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L3 + '#k5')],
   verknuepfen=[('Zaun mit fester Länge', T3 + '#anim-zaun'),
                ('Weide am Fluss (Schwerpunktfach)', S31 + '#anim-weide')],
   verbindet=[('g3.2-3', 'Geradengleichung aufstellen')],
   stufen=[
    (r'Ich kann erklären, was der Scheitelpunkt über den grössten Wert sagt und wo er nicht genügt.',
     r'Eine Bäckerei rechnet mit dem Tagesgewinn \(G(x) = -2(x - 15)^2 + 300\) in CHF, wenn sie \(x\) Torten verkauft. Mehr als \(10\) Torten pro Tag kann sie nicht backen. Noah sagt: «Der grösste Gewinn ist 300 CHF.» Was bedeuten \(15\) und \(300\) in der Formel? Warum hat Noah trotzdem nicht recht, und wie gross ist der grösste Gewinn wirklich?',
     r'<p>\(S(15 \mid 300)\) ist der höchste Punkt der nach unten geöffneten Parabel: Bei \(15\) Torten wäre der Gewinn mit 300 CHF am grössten.</p><p>Möglich sind aber nur \(0 \leq x \leq 10\), der Scheitelpunkt liegt ausserhalb. Links vom Scheitelpunkt steigt die Parabel. Der grösste Gewinn liegt darum am Rand, bei \(x = 10\):</p>\[ G(10) = -2 \cdot (-5)^2 + 300 \]\[ G(10) = 250 \]<p>Die Bäckerei verdient höchstens 250 CHF pro Tag.</p>'),
    (r'Ich kann eine Grösse als quadratische Funktion schreiben und ihren grössten Wert bestimmen.',
     r'Das Gestell einer Laterne besteht aus den zwölf Kanten eines Quaders mit quadratischem Boden. Dafür werden \(240\;\text{cm}\) Holzleiste ganz verbraucht. Die vier Seitenwände werden mit Papier bespannt, Boden und Deckel bleiben offen. Wie lang müssen \(a\) und \(h\) sein, damit die Papierfläche am grössten ist? Wie gross ist sie dann?'
     + laterne(),
     r'<p><strong>Ansatz:</strong> Acht Kanten haben die Länge \(a\), vier die Länge \(h\).</p>\[ 8a + 4h = 240 \]\[ h = 60 - 2a \]<p>Papierfläche: vier Rechtecke mit den Seiten \(a\) und \(h\).</p>\[ A(a) = 4a(60 - 2a) \]<p>Zulässig ist \(0 \lt a \lt 30\). Die Nullstellen sind \(0\) und \(30\), der Scheitelpunkt liegt in der Mitte bei \(a = 15\). Vor \(a^2\) steht \(-8\), also ist es ein Maximum.</p>\[ h = 60 - 30 = 30 \]\[ A(15) = 4 \cdot 15 \cdot 30 = 1800 \]<p>Der Boden misst \(15\;\text{cm}\) mal \(15\;\text{cm}\), die Laterne ist \(30\;\text{cm}\) hoch. Dafür braucht es \(1800\;\text{cm}^2\) Papier.</p>'),
    (r'Ich kann eine Nebenbedingung selbst finden und damit den grössten Wert bestimmen.',
     r'Von einer Glasscheibe bleibt ein rechtwinkliges Dreieck mit den Katheten \(80\;\text{cm}\) und \(60\;\text{cm}\) übrig. Daraus wird ein Rechteck geschnitten, das im rechten Winkel liegt. Seine freie Ecke liegt auf der längsten Seite. Wie lang sind die Seiten des grössten Rechtecks, und welcher Anteil des Glases wird genutzt?'
     + glasrest(),
     r'<p><strong>Ansatz:</strong> Der rechte Winkel ist der Ursprung. Die längste Seite ist dann eine Gerade durch \((0 \mid 60)\) und \((80 \mid 0)\).</p>\[ m = -\frac{60}{80} = -\frac{3}{4} \]\[ y = -\tfrac{3}{4}x + 60 \]<p>Die freie Ecke \((x \mid y)\) liegt auf dieser Geraden. Fläche des Rechtecks:</p>\[ A(x) = x\left(60 - \tfrac{3}{4}x\right) \]<p>Zulässig ist \(0 \lt x \lt 80\). Die Nullstellen sind \(0\) und \(80\), der Scheitelpunkt liegt in der Mitte bei \(x = 40\). Vor \(x^2\) steht \(-\frac{3}{4}\), also ist es ein Maximum.</p>\[ y = 60 - 30 = 30 \]\[ A(40) = 40 \cdot 30 = 1200 \]<p>Das grösste Rechteck misst \(40\;\text{cm}\) mal \(30\;\text{cm}\). Das Dreieck hat \(\frac{1}{2} \cdot 80 \cdot 60 = 2400\;\text{cm}^2\). Genutzt wird also genau die Hälfte.</p>'),
   ]),
 ]),
]
