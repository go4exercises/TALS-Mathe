"""Kompetenzmatrix, Schwerpunktfach, Teilgebiet 4.3 Vektorgeometrie (mit Ergänzung 4.3d). Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import ACHSE, KURVE, PUNKT, bild, figur, kreis, schrift, strecke, vieleck

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
TA, TB = 'schwerpunkt/s4-3a-vektorbegriff-komponenten.html', 'schwerpunkt/s4-3b-skalarprodukt.html'
TC, TD = 'schwerpunkt/s4-3c-geraden.html', 'schwerpunkt/s4-3d-ebenen.html'
LV, LS = 'leitprogramme/vektoren-komponenten.html', 'leitprogramme/skalarprodukt.html'
LG, LE = 'leitprogramme/geraden-im-raum.html', 'leitprogramme/ebenen-im-raum.html'
PV = 'praesentationen/vektorgeometrie.html#thema='
S41, S42 = 'schwerpunkt/s4-1-grundlagen.html', 'schwerpunkt/s4-2a-prismen-zylinder.html'
LGS = 'grundlagen/g2-3-lineare-gleichungssysteme.html'
GRUEN, LILA = '#1f6b3a', '#5b2d8e'


def name(x, y, text, farbe=KURVE, dach=True):
    """Beschriftung eines Vektors: der letzte Buchstabe trägt einen Pfeil, z. B. 'a' oder '−2b'; x, y = Mitte."""
    vor, b = text[:-1], text[-1]
    w = 7.5 * len(vor)
    t = schrift(x + w / 2 - 3.5, y, vor, farbe, 13, 'end') if vor else ''
    t += schrift(x + w / 2, y, b, farbe, 14, 'middle', 'font-weight="700" font-style="italic"')
    if dach:
        l = x + w / 2 - 4
        t += f'<path d="M{l:.1f} {y - 12:.1f}h9m-3 -2.5l3 2.5l-3 2.5" stroke="{farbe}" stroke-width="1.3" fill="none"/>'
    return t


def gitter(alt, fenster, pfeile=(), linien=(), punkte=(), e=24, zusatz='', **mehr):
    """Koordinatensystem wie bild() mit Vektoren; pfeile: (x1, y1, x2, y2, Name, Farbe, dx, dy), dx/dy ab Pfeilmitte
    in Pixeln; linien: (x1, y1, x2, y2, Farbe) strichliert; zusatz(X, Y) gibt weitere SVG-Teile zurück."""
    def X(x):
        return 12 + (x - fenster[0]) * e

    def Y(y):
        return 12 + (fenster[3] - y) * e
    t = ''.join(strecke(X(a), Y(b), X(c), Y(d), f, 1.6, '5 4') for a, b, c, d, f in linien)
    t += ''.join(strecke(X(p[0]), Y(p[1]), X(p[2]), Y(p[3]), p[5], 2.4, pfeil=True) for p in pfeile)
    t += ''.join(name(X((p[0] + p[2]) / 2) + p[6], Y((p[1] + p[3]) / 2) + p[7], p[4], p[5]) for p in pfeile if p[4])
    t += zusatz(X, Y) if zusatz else ''
    return bild(alt, fenster, punkte=punkte, einheit=(e, e), **mehr).replace('</svg>', t + '</svg>')


def schraeg(e, ox, oy):
    """Schrägbild: x nach rechts, y nach hinten (verkürzt), z nach oben; gibt die Abbildung (x, y, z) -> Pixel."""
    return lambda x, y, z: (ox + e * (x + 0.42 * y), oy - e * (z + 0.34 * y))


def achsen(P, x, y, z):
    """Koordinatenachsen im Schrägbild ab dem Ursprung bis x, y, z."""
    t = ''
    for ende, n, dx, dy in [((x, 0, 0), 'x', 2, 14), ((0, y, 0), 'y', 9, 3), ((0, 0, z), 'z', -9, 6)]:
        a, b = P(0, 0, 0), P(*ende)
        t += strecke(*a, *b, ACHSE, 1.2, pfeil=True) + schrift(b[0] + dx, b[1] + dy, n, ACHSE, 13, stil='font-style="italic"')
    return t


def quader(alt):
    """Quader 8 x 6 x 4 mit den Kantenmitten P, Q, R um die Ecke (8 | 0 | 4)."""
    P = schraeg(24, 26, 160)
    e = {(x, y, z): P(x, y, z) for x in (0, 8) for y in (0, 6) for z in (0, 4)}
    t = achsen(P, 9.6, 9.4, 5.2)
    for a, b in [((0, 6, 0), (0, 0, 0)), ((0, 6, 0), (8, 6, 0)), ((0, 6, 0), (0, 6, 4))]:
        t += strecke(*e[a], *e[b], KURVE, 1.5, '5 4')
    for a, b in [((0, 0, 0), (8, 0, 0)), ((8, 0, 0), (8, 6, 0)), ((8, 6, 0), (8, 6, 4)), ((8, 6, 4), (0, 6, 4)), ((0, 6, 4), (0, 0, 4)),
                 ((0, 0, 4), (0, 0, 0)), ((0, 0, 4), (8, 0, 4)), ((8, 0, 4), (8, 6, 4)), ((8, 0, 4), (8, 0, 0))]:
        t += strecke(*e[a], *e[b], KURVE, 2)
    k = [P(4, 0, 4), P(8, 3, 4), P(8, 0, 2)]
    t += vieleck(k, PUNKT, 2, 'rgba(184,92,0,.16)')
    for (x, y), n, dx, dy in zip(k, 'PQR', (-4, 11, -11), (-9, 12, 8)):
        t += kreis(x, y, 3.5, PUNKT, 1, PUNKT) + schrift(x + dx, y + dy, n, PUNKT, 13)
    return figur(alt, 316, 184, t)


def haus(alt, masse=False):
    """Haus 10 x 8 mit Satteldach: Traufe 5, First PQ in der Mitte auf 8 (Meter)."""
    P = schraeg(19, 30, 200)
    unten, traufe = [P(0, 0, 0), P(10, 0, 0), P(10, 8, 0), P(0, 8, 0)], [P(0, 0, 5), P(10, 0, 5), P(10, 8, 5), P(0, 8, 5)]
    p, q = P(0, 4, 8), P(10, 4, 8)
    t = achsen(P, 12.2, 10.6, 9.6) if masse else ''
    t += vieleck([traufe[0], traufe[1], q, p], KURVE, 2, 'rgba(26,79,138,.14)')
    for a, b in [(unten[3], unten[0]), (unten[3], unten[2]), (unten[3], traufe[3]), (traufe[3], p), (traufe[3], traufe[2]), (traufe[3], traufe[0])]:
        t += strecke(*a, *b, KURVE, 1.3, '5 4')
    for a, b in [(unten[0], unten[1]), (unten[1], unten[2]), (unten[0], traufe[0]), (unten[1], traufe[1]), (unten[2], traufe[2]), (traufe[2], q)]:
        t += strecke(*a, *b, KURVE, 2)
    t += strecke(*p, *q, PUNKT, 2.8)
    if masse:
        t += schrift(P(5, 0, 0)[0], P(5, 0, 0)[1] + 15, '10 m') + schrift(P(10, 4, 0)[0] + 21, P(10, 4, 0)[1] + 9, '8 m')
        t += schrift(P(10, 0, 1.2)[0] - 16, P(10, 0, 1.2)[1], '5 m')
        t += schrift((p[0] + q[0]) / 2, p[1] - 7, 'First, 8 m hoch', PUNKT)
    else:
        t += schrift(p[0] - 6, p[1] - 5, 'P', PUNKT, 13) + schrift(q[0] + 7, q[1] - 5, 'Q', PUNKT, 13)
        t += schrift(P(5, 2, 6.5)[0], P(5, 2, 6.5)[1] + 4, 'vordere Dachfläche', KURVE)
    return figur(alt, 312, 222, t)


def gleiche_norm(X, Y):
    r = X(5) - X(0)
    return kreis(X(0), Y(0), r, KURVE, 1.8) + kreis(X(0), Y(0), r / 5, GRUEN, 1.8) + ''.join(
        strecke(X(0), Y(0), X(x), Y(y), PUNKT, 1.5, pfeil=True) for x in range(-5, 6) for y in range(-5, 6) if x * x + y * y == 25)


def funkmast(X, Y):
    return (kreis(X(2), Y(6), X(13) - X(0), GRUEN, 1.6, art='5 4') + strecke(X(-3), Y(-9), X(14.25), Y(14), KURVE, 1.5)
            + strecke(X(-1.2), Y(-6.6), X(13.2), Y(12.6), KURVE, 3.4) + strecke(X(2), Y(6), X(6), Y(3), PUNKT, 2)
            + strecke(X(2), Y(6), X(13.2), Y(12.6), GRUEN, 1.4, '3 3') + schrift(X(7) - 4, Y(10.6), '13 km', GRUEN, 11)
            + schrift(X(3), Y(3), '5 km', PUNKT, 11)
            + ''.join(kreis(X(x), Y(y), 3.5, PUNKT, 1, PUNKT) for x, y in [(2, 6), (6, 3)])
            + schrift(X(2) - 8, Y(6) - 4, 'P', PUNKT) + schrift(X(6) + 9, Y(3) + 9, 'F', PUNKT) + schrift(X(0) + 9, Y(-7.4) + 8, 'g', KURVE))


TEIL = [
 dict(nr='4.3', titel='Zwei- und dreidimensionale Vektorgeometrie', seite=TA, kompetenzen=[

  # ── 4.3-1 definieren, skalieren, addieren, subtrahieren, normieren ──
  dict(
   lernen=dict(
    praesentation=[('Ein Vektor ist eine Verschiebung', PV + '1'), ('Addition', PV + '3'), ('Vielfache und Normieren', PV + '5')],
    leitprogramm=[('Vektoren, Kapitel 2', LV + '#k2'), ('Kapitel 1', LV + '#k1'), ('Kapitel 3', LV + '#k3')],
    clips=[('Addieren, subtrahieren, strecken', CL + 's4-3a-vektoroperationen'),
           ('Richtung und Länge, nicht Ort', CL + 's4-3a-vektorbegriff')],
    themenseite=[('Vektor, Betrag, Gegenvektor', TA + '#definition'), ('Einheitsvektoren', TA + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k1'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 2a und 2b', LV + '#k2'), ('Aufgabe 3c im Leitprogramm Vektoren', LV + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 2', LV + '#k2'), ('Zufallsübungen zu Kapitel 3', LV + '#k3')],
   verknuepfen=[('Additions-Labor', TA + '#anim-addition'), ('Mit dem Boot über den Fluss', TA + '#anim-fluss')],
   verbindet=[('g5.2-1', 'Eigenschaften des Rhombus')],
   stufen=[
    (r'Ich kann erklären, was ein Vektor ist und was Vervielfachen und Normieren bewirken.',
     r'Erkläre in einem Satz, was ein Vektor ist. Welche Aussagen stimmen für jeden Vektor \(\vec{a} \neq \vec{0}\)? Begründe.<br>(1) Zwei Pfeile mit verschiedenen Anfangspunkten können beide \(\vec{a}\) darstellen.<br>(2) \(-3\vec{a}\) ist kürzer als \(\vec{a}\), weil \(-3\) negativ ist.<br>(3) \(\vec{a}\) und \(5\vec{a}\) haben denselben Einheitsvektor.<br>(4) \(\vec{a} - \vec{a}\) ist die Zahl \(0\).',
     r'<p>Ein Vektor ist eine Verschiebung: Alle Pfeile mit gleicher Länge und gleicher Richtung stellen denselben Vektor dar.</p><p>(1) stimmt. Der Anfangspunkt gehört nicht zum Vektor.</p><p>(2) ist falsch. \(-3\vec{a}\) ist dreimal so lang wie \(\vec{a}\). Das Minus kehrt nur die Richtung um.</p><p>(3) stimmt. Beide zeigen in dieselbe Richtung, und nach dem Normieren haben beide die Länge \(1\).</p><p>(4) ist falsch. Die Differenz zweier Vektoren ist wieder ein Vektor, hier der Nullvektor \(\vec{0}\).</p>'),
    (r'Ich kann Vektoren vervielfachen, addieren, subtrahieren und normieren.',
     r'Gegeben sind \(\vec{a} = \binom{9}{-1}\) und \(\vec{b} = \binom{-2}{-3}\). Berechne \(\vec{a} + \vec{b}\) und \(\vec{c} = 2\vec{a} - 3\vec{b}\). Normiere danach \(\vec{c}\).',
     r'<p>Jede Komponente einzeln rechnen:</p>\[ \vec{a} + \vec{b} = \binom{9 - 2}{-1 - 3} = \binom{7}{-4} \]\[ \vec{c} = \binom{18}{-2} - \binom{-6}{-9} = \binom{24}{7} \]<p>Normieren heisst durch den Betrag teilen:</p>\[ |\vec{c}| = \sqrt{576 + 49} = \sqrt{625} = 25 \]\[ \vec{e}_c = \frac{1}{25}\binom{24}{7} = \binom{0.96}{0.28} \]'),
    (r'Ich kann mit Einheitsvektoren eine Richtung finden, die einen Winkel halbiert.',
     r'Von der Ecke eines Grundstücks gehen zwei Grenzen aus, in den Richtungen \(\vec{a} = \binom{8}{6}\) und \(\vec{b} = \binom{0}{5}\). Ein Weg soll den Winkel dazwischen halbieren. Lena nimmt \(\vec{a} + \vec{b}\) als Richtung. Warum stimmt das nicht? Finde die richtige Richtung, indem du zuerst beide Vektoren normierst.',
     r'<p>\(\vec{a} + \vec{b}\) ist die Diagonale eines Parallelogramms mit den Seiten \(10\) und \(5\). Sie liegt näher bei der längeren Seite und halbiert den Winkel nicht.</p><p><strong>Ansatz:</strong> Mit gleich langen Seiten entsteht ein Rhombus. Seine Diagonale halbiert den Winkel.</p>\[ \vec{e}_a = \frac{1}{10}\binom{8}{6} = \binom{0.8}{0.6} \]\[ \vec{e}_b = \frac{1}{5}\binom{0}{5} = \binom{0}{1} \]\[ \vec{e}_a + \vec{e}_b = \binom{0.8}{1.6} = 0.8 \cdot \binom{1}{2} \]<p>Der Weg verläuft in der Richtung \(\binom{1}{2}\). Im Bild sind alle Pfeile fünfmal so lang gezeichnet:</p>'
     + gitter('Rhombus aus den Pfeilen (4, 3) und (0, 5) mit der Diagonale (4, 8)', (-1, 6, -1, 9),
              [(0, 0, 4, 3, '', KURVE, 0, 0), (0, 0, 0, 5, '', PUNKT, 0, 0), (0, 0, 4, 8, '', GRUEN, 0, 0)],
              [(4, 3, 4, 8, PUNKT), (0, 5, 4, 8, KURVE)], e=22)),
   ]),

  # ── 4.3-2 Polarkoordinaten ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Polarform: Betrag und Winkel', PV + '7')],
    leitprogramm=[('Vektoren, Kapitel 4', LV + '#k4')],
    clips=[('arctan kennt den Quadranten nicht', CL + 's4-3a-anim-polarform')],
    themenseite=[('Polarform', TA + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k2'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4d im Leitprogramm Vektoren', LV + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', LV + '#k4'),
                   ('Einheitskreistrainer: Werte und Winkel', WZ + 'einheitskreistrainer.html#teil=werte,umkehr')],
   verknuepfen=[('Polarform in allen vier Quadranten', TA + '#anim-polarform'),
                ('Zeiger und Schwingung', 'schwerpunkt/s3-5-trigonometrische-funktionen.html#anim-zeiger')],
   verbindet=[('s4.3-5', 'Vektoren koordinatenbezogen subtrahieren')],
   stufen=[
    (r'Ich kann am Winkel erkennen, wie ein Vektor liegt und welche Vorzeichen seine Komponenten haben.',
     r'Der Vektor \(\vec{a}\) hat die Polarform \((4;\ 120°)\). Gib ohne Rechner die Polarform von \(-\vec{a}\), von \(2\vec{a}\) und von \(\vec{b}\) an, dem Spiegelbild von \(\vec{a}\) an der \(x\)-Achse (Winkel zwischen \(0°\) und \(360°\)). Welche Vorzeichen haben jeweils die Komponenten?',
     r'<p>\(-\vec{a}\) ist gleich lang und zeigt in die Gegenrichtung, also \(120° + 180°\): Polarform \((4;\ 300°)\), 4. Quadrant. Die erste Komponente ist positiv, die zweite negativ.</p><p>\(2\vec{a}\) ist doppelt so lang mit derselben Richtung: \((8;\ 120°)\), 2. Quadrant. Die erste Komponente ist negativ, die zweite positiv.</p><p>\(\vec{b}\) ist gleich lang und liegt \(120°\) unter der \(x\)-Achse, also \(360° - 120°\): \((4;\ 240°)\), 3. Quadrant. Beide Komponenten sind negativ.</p>'),
    (r'Ich kann zwischen Polarform und Komponenten umrechnen, in beide Richtungen.',
     r'(1) Berechne die Komponenten des Vektors \(\vec{a}\) mit der Polarform \((6.5;\ 290°)\).<br>(2) Gib \(\vec{b} = \binom{-6}{11}\) in Polarform an.<br>Runde auf zwei Dezimalen.',
     r'<p>(1) Von der Polarform zu den Komponenten:</p>\[ a_1 = 6.5 \cdot \cos 290° \approx 2.22 \]\[ a_2 = 6.5 \cdot \sin 290° \approx -6.11 \]<p>\(290°\) liegt im 4. Quadranten, die Vorzeichen passen ✓</p><p>(2) Von den Komponenten zur Polarform:</p>\[ r = \sqrt{(-6)^2 + 11^2} = \sqrt{157} \approx 12.53 \]<p>Rechnerwert: \(\arctan\frac{11}{-6} \approx -61.39°\). Der Vektor zeigt aber nach links oben, in den 2. Quadranten:</p>\[ \varphi \approx -61.39° + 180° = 118.61° \]<p>Die Polarform ist \((12.53;\ 118.61°)\).</p>'),
    (r'Ich kann mit Vektoren in Polarform rechnen, indem ich über die Komponenten gehe.',
     r'Das Radar eines Hafens misst zwei Schiffe von seinem Standort aus: Schiff \(A\) bei \((8\;\text{km};\ 70°)\) und Schiff \(B\) bei \((5\;\text{km};\ 130°)\), Winkel von Osten aus im Gegenuhrzeigersinn. Schiff \(A\) soll geradlinig zu \(B\) fahren. Gib den Vektor \(\vec{AB}\) in Polarform an (eine Dezimale).',
     r'<p><strong>Ansatz:</strong> Polarformen lassen sich nicht direkt subtrahieren. Darum zuerst Komponenten, dann \(\vec{AB} = \vec{r}_B - \vec{r}_A\) (in km).</p>\[ \vec{r}_A = \binom{8\cos 70°}{8\sin 70°} \approx \binom{2.74}{7.52} \]\[ \vec{r}_B = \binom{5\cos 130°}{5\sin 130°} \approx \binom{-3.21}{3.83} \]\[ \vec{AB} \approx \binom{-5.95}{-3.69} \]\[ |\vec{AB}| \approx \sqrt{5.95^2 + 3.69^2} \approx 7.0 \]<p>Beide Komponenten sind negativ, also 3. Quadrant:</p>\[ \varphi \approx \arctan\frac{-3.69}{-5.95} + 180° \approx 211.8° \]<p>Schiff \(A\) fährt \(7.0\;\text{km}\) weit in Richtung \(211.8°\), also ungefähr nach Südwesten.</p><p>Kontrolle mit dem Cosinussatz, der Winkel beim Radar ist \(60°\): \(8^2 + 5^2 - 2 \cdot 8 \cdot 5 \cdot \cos 60° = 49 = 7^2\) ✓</p>'),
   ]),

  # ── 4.3-3 zerlegen und Linearkombinationen ───────────────────
  dict(
   lernen=dict(
    praesentation=[('Einen Vektor zerlegen', PV + '6')],
    leitprogramm=[('Vektoren, Kapitel 5', LV + '#k5')],
    clips=[('Die Fahrt als Summe zweier Pfeile', CL + 's4-3a-anim-fluss'),
           ('Addieren, subtrahieren, strecken', CL + 's4-3a-vektoroperationen')],
    themenseite=[('Linearkombinationen', TA + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k3'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5c und 5e im Leitprogramm Vektoren', LV + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', LV + '#k5'),
                   ('Systemtrainer: 2×2-Systeme', WZ + 'systemtrainer.html#thema=zwei')],
   verknuepfen=[('Mit dem Boot über den Fluss', TA + '#anim-fluss'),
                ('Lösungsfälle eines Gleichungssystems', LGS + '#anim-loesungsfaelle')],
   verbindet=[('s4.3-4', 'Norm (Länge, Betrag) anwenden')],
   stufen=[
    (r'Ich kann erklären, warum eine Zerlegung in zwei Richtungen eindeutig ist.',
     r'Ben und Mia zerlegen den Vektor \(\vec{c}\) in die Richtungen von \(\vec{a}\) und \(\vec{b}\). Ben geht vom Ursprung aus zuerst in Richtung \(\vec{a}\), dann in Richtung \(\vec{b}\). Mia beginnt mit \(\vec{b}\). Zeichne beide Wege. Erhalten sie dieselben Faktoren \(s\) und \(t\) in \(\vec{c} = s\,\vec{a} + t\,\vec{b}\)? Begründe.'
     + gitter('Drei Pfeile ab dem Ursprung: a nach (1 | 2), b nach (3 | 1) und c nach (5 | 5)', (-1, 6, -1, 6),
              [(0, 0, 5, 5, 'c', GRUEN, 14, 22), (0, 0, 1, 2, 'a', KURVE, -12, 0), (0, 0, 3, 1, 'b', PUNKT, 28, -16)], e=28),
     r'<p>Ben geht zweimal \(\vec{a}\) bis \((2 \mid 4)\), dann einmal \(\vec{b}\) bis \((5 \mid 5)\). Mia geht einmal \(\vec{b}\) bis \((3 \mid 1)\), dann zweimal \(\vec{a}\).</p>'
     + gitter('Parallelogramm mit den Ecken (0 | 0), (2 | 4), (5 | 5) und (3 | 1), die Diagonale ist c', (-1, 6, -1, 6),
              [(0, 0, 5, 5, 'c', GRUEN, 14, 22), (0, 0, 2, 4, '2a', KURVE, -17, 0), (0, 0, 3, 1, 'b', PUNKT, 28, -16),
               (2, 4, 5, 5, '', PUNKT, 0, 0), (3, 1, 5, 5, '', KURVE, 0, 0)], e=28)
     + r'<p>Beide erhalten \(s = 2\) und \(t = 1\). Die zwei Wege bilden ein Parallelogramm mit der Diagonale \(\vec{c}\), denn \(2\vec{a} + \vec{b} = \vec{b} + 2\vec{a}\).</p><p>Weil \(\vec{a}\) und \(\vec{b}\) nicht kollinear sind, gibt es nur dieses eine Parallelogramm und damit nur eine Zerlegung.</p>'),
    (r'Ich kann einen Vektor zeichnerisch zerlegen und eine Linearkombination berechnen.',
     r'Zerlege \(\vec{c}\) zeichnerisch in die Richtungen von \(\vec{a}\) und \(\vec{b}\). Lies \(s\) und \(t\) in \(\vec{c} = s\,\vec{a} + t\,\vec{b}\) ab und kontrolliere mit einer Rechnung. Berechne ausserdem \(\vec{d} = -2\vec{a} + 3\vec{b}\).'
     + gitter('Drei Pfeile ab dem Ursprung: a nach (4 | 1), b nach (1 | −2) und c nach (2 | 5)', (-3, 5, -3, 6),
              [(0, 0, 4, 1, 'a', KURVE, 26, -12), (0, 0, 1, -2, 'b', PUNKT, 13, 8), (0, 0, 2, 5, 'c', GRUEN, 15, 4)], e=25),
     r'<p>Die Parallele zu \(\vec{b}\) durch die Spitze von \(\vec{c}\) trifft die Gerade von \(\vec{a}\) in \((4 \mid 1)\), also genau an der Spitze von \(\vec{a}\). Die Parallele zu \(\vec{a}\) trifft die Gerade von \(\vec{b}\) in \((-2 \mid 4)\).</p>'
     + gitter('Parallelogramm mit den Ecken (0 | 0), (4 | 1), (2 | 5) und (−2 | 4), die Diagonale ist c', (-3, 5, -3, 6),
              [(0, 0, 4, 1, 'a', KURVE, 26, -12), (0, 0, 1, -2, 'b', PUNKT, 13, 8), (0, 0, -2, 4, '−2b', PUNKT, -20, 4), (0, 0, 2, 5, 'c', GRUEN, 15, 4)],
              [(4, 1, 2, 5, PUNKT), (-2, 4, 2, 5, KURVE)], e=25)
     + r'<p>Abgelesen: \(s = 1\) und \(t = -2\). Kontrolle:</p>\[ 1 \cdot \binom{4}{1} - 2 \cdot \binom{1}{-2} = \binom{2}{5} \;✓ \]\[ \vec{d} = \binom{-8}{-2} + \binom{3}{-6} = \binom{-5}{-8} \]'),
    (r'Ich kann eine Kraft zeichnerisch auf zwei Richtungen aufteilen und das Ergebnis deuten.',
     r'Ein Schild mit der Gewichtskraft \(60\;\text{N}\) hängt an zwei Seilen. Sie ziehen in die Richtungen \(\vec{u} = \binom{-2}{1}\) und \(\vec{v} = \binom{1}{1}\) und ergeben zusammen die Kraft \(\vec{F}\) mit \(60\;\text{N}\) nach oben. Zerlege \(\vec{F}\) zeichnerisch (ein Häuschen steht für \(10\;\text{N}\)). Wie stark zieht jedes Seil? Warum ist die Summe der beiden Beträge grösser als \(60\;\text{N}\)?'
     + gitter('Pfeil F vom Ursprung nach (0 | 6), dazu strichliert die beiden Seilrichtungen', (-5, 5, -1, 7),
              [(0, 0, 0, 6, 'F', GRUEN, 13, -8)], [(0, 0, -5, 2.5, KURVE), (0, 0, 5, 5, PUNKT)], e=24,
              zusatz=lambda X, Y: name(X(-3.4), Y(1.7) + 20, 'u') + name(X(3.6) + 14, Y(3.6) + 14, 'v', PUNKT)),
     r'<p>Parallelen zu den beiden Seilrichtungen durch die Spitze von \(\vec{F}\) ergeben das Parallelogramm:</p>'
     + gitter('Parallelogramm mit den Ecken (0 | 0), (−4 | 2), (0 | 6) und (4 | 4), die Diagonale ist F', (-5, 5, -1, 7),
              [(0, 0, 0, 6, 'F', GRUEN, 13, -8), (0, 0, -4, 2, '2u', KURVE, 8, -10), (0, 0, 4, 4, '4v', PUNKT, 20, 14)],
              [(-4, 2, 0, 6, PUNKT), (4, 4, 0, 6, KURVE)], e=24)
     + r'<p>Umgerechnet mit \(10\;\text{N}\) pro Häuschen:</p>\[ \vec{F}_1 = \binom{-40}{20}, \quad \vec{F}_2 = \binom{40}{40} \]\[ |\vec{F}_1| = \sqrt{2000} = 20\sqrt{5} \]\[ |\vec{F}_2| = \sqrt{3200} = 40\sqrt{2} \]<p>Seil 1 (Richtung \(\vec{u}\)) zieht mit \(20\sqrt{5} \approx 45\;\text{N}\), Seil 2 mit \(40\sqrt{2} \approx 57\;\text{N}\).</p><p>Die horizontalen Anteile \(-40\) und \(40\) heben sich auf. Die Seile ziehen also zum Teil gegeneinander. Im Bild sind zwei Seiten des Parallelogramms zusammen länger als die Diagonale.</p>'),
   ]),

  # ── 4.3-4 Begriffe der Vektorrechnung ────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Komponenten, Ortsvektor, Betrag', PV + '2'), ('Vielfache und Normieren', PV + '5')],
    leitprogramm=[('Vektoren, Kapitel 1', LV + '#k1'), ('Kapitel 3', LV + '#k3')],
    clips=[('Komponenten ablesen', CL + 's4-3a-anim-a1-ablesen'),
           ('Richtung und Länge, nicht Ort', CL + 's4-3a-vektorbegriff')],
    themenseite=[('Betrag und Gegenvektor', TA + '#definition'), ('Komponenten und Ortsvektor', TA + '#darstellungen'), ('Einheitsvektoren', TA + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k4'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 1b und 1d', LV + '#k1'), ('Aufgaben 3a bis 3d im Leitprogramm Vektoren', LV + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', LV + '#k1'), ('Zufallsübungen zu Kapitel 3', LV + '#k3')],
   verknuepfen=[('Komponenten am Pfeil ablesen', TA + '#anim-a1-ablesen'),
                ('Raumdiagonale im Quader', S42 + '#anim-quader')],
   stufen=[
    (r'Ich kann Ortsvektor, Gegenvektor und Einheitsvektor im Bild erkennen und erklären.',
     r'Welcher der vier Pfeile ist als Ortsvektor gezeichnet, welcher stellt einen Einheitsvektor dar, und welche zwei sind Gegenvektoren voneinander? Was hat der übrige Pfeil mit \(\vec{p}\) gemeinsam? Begründe.'
     + gitter('Vier Pfeile: p von (0 | 0) nach (3 | 2), q von (6 | 5) nach (3 | 3), u von (−3 | 1) nach (−3 | 2), v von (−4 | −1) nach (−1 | −3)', (-5, 7, -4, 6),
              [(0, 0, 3, 2, 'p', KURVE, -6, -8), (6, 5, 3, 3, 'q', PUNKT, -9, -6), (-3, 1, -3, 2, 'u', GRUEN, 13, 6), (-4, -1, -1, -3, 'v', LILA, 9, -2)], e=22),
     r'<p><strong>Ortsvektor:</strong> \(\vec{p}\). Nur dieser Pfeil beginnt im Ursprung.</p><p><strong>Einheitsvektor:</strong> \(\vec{u} = \binom{0}{1}\). Seine Norm ist \(1\).</p><p><strong>Gegenvektoren:</strong> \(\vec{p} = \binom{3}{2}\) und \(\vec{q} = \binom{-3}{-2}\). Sie sind gleich lang und zeigen in entgegengesetzte Richtungen.</p><p>\(\vec{v} = \binom{3}{-2}\) hat dieselbe Norm wie \(\vec{p}\), nämlich \(\sqrt{3^2 + 2^2} = \sqrt{13}\). Die Richtung ist eine andere.</p>'),
    (r'Ich kann Verbindungsvektor, Norm, Gegenvektor und Einheitsvektor berechnen und zeichnen.',
     r'Gegeben sind \(P(3 \mid -1)\) und \(Q(-1 \mid 2)\). Gib die beiden Ortsvektoren an und berechne \(\vec{PQ}\), seine Norm, seinen Gegenvektor und den Einheitsvektor \(\vec{e}\) in seiner Richtung. Zeichne beide Ortsvektoren, \(\vec{PQ}\) und \(\vec{e}\) (ab dem Ursprung).',
     r'\[ \vec{r}_P = \binom{3}{-1}, \quad \vec{r}_Q = \binom{-1}{2} \]\[ \vec{PQ} = \vec{r}_Q - \vec{r}_P = \binom{-4}{3} \]\[ |\vec{PQ}| = \sqrt{16 + 9} = 5 \]<p>Gegenvektor und Einheitsvektor:</p>\[ -\vec{PQ} = \vec{QP} = \binom{4}{-3} \]\[ \vec{e} = \frac{1}{5}\binom{-4}{3} = \binom{-0.8}{0.6} \]'
     + gitter('Ortsvektoren zu P(3 | −1) und Q(−1 | 2), der Pfeil von P nach Q und parallel dazu ein Pfeil der Länge 1 ab dem Ursprung', (-3, 4, -2, 3),
              [(0, 0, 3, -1, '', KURVE, 0, 0), (0, 0, -1, 2, '', KURVE, 0, 0), (3, -1, -1, 2, '', PUNKT, 0, 0), (0, 0, -0.8, 0.6, 'e', GRUEN, -12, 6)],
              punkte=[(3, -1, 'P', 7, 12), (-1, 2, 'Q', -14, -4)], e=34)),
    (r'Ich kann die Begriffe auf viele Vektoren gleichzeitig anwenden.',
     r'Stell dir alle Ortsvektoren der Ebene mit der Norm \(5\) vor. Auf welcher Figur liegen ihre Spitzen? Wie viele dieser Vektoren haben zwei ganzzahlige Komponenten, und wie viele Paare aus Vektor und Gegenvektor bilden sie? Wo liegen die Spitzen, wenn du alle Vektoren normierst? Zeichne.',
     r'<p>Die Norm ist der Abstand der Spitze vom Ursprung. Alle Spitzen liegen also auf dem Kreis um den Ursprung mit Radius \(5\).</p><p>Ganzzahlige Komponenten verlangen \(a_1^2 + a_2^2 = 25\). Das geht nur mit \(0\) und \(5\) oder mit \(3\) und \(4\):</p>\[ \binom{\pm 5}{0}, \; \binom{0}{\pm 5}, \; \binom{\pm 3}{\pm 4}, \; \binom{\pm 4}{\pm 3} \]<p>Das sind \(2 + 2 + 4 + 4 = 12\) Vektoren. Zu jedem gehört auch der Gegenvektor, also \(6\) Paare.</p>'
     + gitter('Kreis mit Radius 5 um den Ursprung mit zwölf Pfeilen zu Gitterpunkten, dazu der Kreis mit Radius 1', (-6, 6, -6, 6), e=21, zusatz=gleiche_norm)
     + r'<p>Beim Normieren behält jeder Vektor seine Richtung und erhält die Norm \(1\). Die Spitzen liegen dann auf dem Einheitskreis (grün).</p>'),
   ]),

  # ── 4.3-5 Operationen koordinatenbezogen, mit Skalarprodukt ──
  dict(
   lernen=dict(
    praesentation=[('Skalarprodukt: Schatten mal Länge', PV + '9'), ('Normalprojektion', PV + '11'), ('Addition', PV + '3')],
    leitprogramm=[('Skalarprodukt, Kapitel 1', LS + '#k1'), ('Kapitel 2', LS + '#k2'), ('Kapitel 4', LS + '#k4'), ('Vektoren, Kapitel 2', LV + '#k2')],
    clips=[('Das Skalarprodukt', CL + 's4-3b-skalarprodukt'),
           ('Addieren: jede Komponente für sich', CL + 's4-3a-anim-addition')],
    themenseite=[('Skalarprodukt: zwei Formeln', TB + '#definition'), ('Rechenregeln und Projektion', TB + '#typen'), ('Rechnen in Komponenten', TA + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k5'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgabe 2c im Leitprogramm Vektoren', LV + '#k2'), ('Aufgaben 1a und 1b', LS + '#k1'), ('Aufgaben 2b und 2d im Leitprogramm Skalarprodukt', LS + '#k2')],
   automatisieren=[('Skalarprodukt: Zufallsübungen zu Kapitel 1', LS + '#k1'), ('Skalarprodukt: Zufallsübungen zu Kapitel 2', LS + '#k2')],
   verknuepfen=[('Arbeit am Schlitten', TB + '#anim-arbeit'), ('Winkel-Labor', TB + '#anim-winkel-labor')],
   verbindet=[('s4.3-4', 'Norm (Länge, Betrag) anwenden')],
   stufen=[
    (r'Ich kann das Skalarprodukt im Bild als Länge mal Schatten erklären.',
     r'Berechne \(\vec{a} \cdot \vec{b}\), \(\vec{a} \cdot \vec{c}\) und \(\vec{a} \cdot \vec{d}\) für die Vektoren im Bild. Was fällt auf? Erkläre am Bild, warum das so ist, obwohl \(\vec{b}\), \(\vec{c}\) und \(\vec{d}\) verschieden lang sind. Gib dann einen Vektor \(\vec{e}\) an mit \(\vec{a} \cdot \vec{e} = -12\).'
     + gitter('Vier Pfeile ab dem Ursprung: a nach (6 | 0), b nach (2 | 1), c nach (2 | 4), d nach (2 | −3)', (-3, 7, -4, 5),
              [(0, 0, 6, 0, 'a', KURVE, 34, -8), (0, 0, 2, 1, 'b', PUNKT, 34, -8), (0, 0, 2, 4, 'c', GRUEN, -13, -4), (0, 0, 2, -3, 'd', LILA, 16, 4)], e=26),
     r'\[ \vec{a} \cdot \vec{b} = 6 \cdot 2 + 0 \cdot 1 = 12 \]\[ \vec{a} \cdot \vec{c} = 6 \cdot 2 + 0 \cdot 4 = 12 \]\[ \vec{a} \cdot \vec{d} = 6 \cdot 2 + 0 \cdot (-3) = 12 \]<p>Alle drei Ergebnisse sind gleich. Die Spitzen von \(\vec{b}\), \(\vec{c}\) und \(\vec{d}\) liegen vertikal übereinander. Darum werfen alle drei denselben Schatten der Länge \(2\) auf \(\vec{a}\), und das Skalarprodukt ist Länge mal Schatten: \(6 \cdot 2 = 12\).</p><p>Für \(-12\) muss der Schatten \(2\) lang sein und gegen \(\vec{a}\) zeigen. Es passt jeder Vektor mit der ersten Komponente \(-2\), zum Beispiel \(\vec{e} = \binom{-2}{3}\).</p>'),
    (r'Ich kann alle vier Operationen in Koordinaten ausführen und die Ergebnisse einzeichnen.',
     r'Gegeben sind \(\vec{a} = \binom{4}{2}\) und \(\vec{b} = \binom{-1}{3}\). Berechne \(\vec{a} + \vec{b}\), \(\vec{a} - \vec{b}\), \(-\frac{1}{2}\vec{a}\) und \(\vec{a} \cdot \vec{b}\). Zeichne alle Vektoren in ein Koordinatensystem. Was sagt \(\vec{a} \cdot \vec{b}\) über den Winkel zwischen \(\vec{a}\) und \(\vec{b}\)?',
     r'\[ \vec{a} + \vec{b} = \binom{4 - 1}{2 + 3} = \binom{3}{5} \]\[ \vec{a} - \vec{b} = \binom{4 + 1}{2 - 3} = \binom{5}{-1} \]\[ -\tfrac{1}{2}\vec{a} = \binom{-2}{-1} \]\[ \vec{a} \cdot \vec{b} = 4 \cdot (-1) + 2 \cdot 3 = 2 \]'
     + gitter('Pfeile a und b ab dem Ursprung, die Summe als Diagonale des Parallelogramms nach (3 | 5), die Differenz von (−1 | 3) nach (4 | 2), dazu der Pfeil nach (−2 | −1)', (-3, 5, -2, 6),
              [(0, 0, 4, 2, 'a', KURVE, 16, 14), (0, 0, -1, 3, 'b', PUNKT, -12, 4), (0, 0, 3, 5, '', GRUEN, 0, 0), (-1, 3, 4, 2, '', LILA, 0, 0), (0, 0, -2, -1, '', KURVE, 0, 0)],
              [(4, 2, 3, 5, PUNKT), (-1, 3, 3, 5, KURVE)], e=28)
     + r'<p>Grün ist \(\vec{a} + \vec{b}\), die Diagonale im Parallelogramm. Violett ist \(\vec{a} - \vec{b}\), von der Spitze von \(\vec{b}\) zur Spitze von \(\vec{a}\). Links unten liegt \(-\frac{1}{2}\vec{a}\).</p><p>Das Skalarprodukt ist eine Zahl und kein Pfeil. Es ist positiv, der Winkel ist also spitz. Das Produkt der Längen ist \(\sqrt{20} \cdot \sqrt{10} \approx 14\). Weil \(2\) im Vergleich dazu klein ist, liegt er nahe bei \(90°\).</p>'),
    (r'Ich kann einen Vektor mit dem Skalarprodukt in einen Anteil längs und einen Anteil quer zerlegen.',
     r'Ein Velo fährt auf einer geraden Strasse in Richtung \(\vec{u} = \binom{4}{3}\). Der Wind hat die Geschwindigkeit \(\vec{w} = \binom{-7}{1}\) (in m/s). Zeichne beide Vektoren. Zerlege \(\vec{w}\) in einen Anteil längs der Strasse und einen Anteil quer dazu. Wie stark sind Gegenwind und Seitenwind?',
     r'<p><strong>Ansatz:</strong> Der Anteil längs der Strasse ist die Normalprojektion von \(\vec{w}\) auf \(\vec{u}\).</p>\[ \vec{w} \cdot \vec{u} = -28 + 3 = -25 \]\[ |\vec{u}|^2 = 16 + 9 = 25 \]\[ \vec{w}_u = \frac{-25}{25} \cdot \binom{4}{3} = \binom{-4}{-3} \]<p>Der Rest ist der Anteil quer zur Strasse:</p>\[ \vec{q} = \vec{w} - \vec{w}_u = \binom{-3}{4} \]'
     + gitter('Pfeil u nach (4 | 3), Pfeil w nach (−7 | 1), dazu die beiden Anteile (−4 | −3) und (−3 | 4)', (-8, 5, -4, 5),
              [(0, 0, 4, 3, 'u', KURVE, 12, 14), (0, 0, -7, 1, 'w', GRUEN, -20, -8), (0, 0, -4, -3, '', PUNKT, 0, 0), (0, 0, -3, 4, 'q', LILA, 13, -4)],
              [(-7, 1, -4, -3, LILA), (-7, 1, -3, 4, PUNKT)], e=21)
     + r'<p>Kontrolle: \(\vec{q} \cdot \vec{u} = -12 + 12 = 0\), also senkrecht ✓</p><p>\(\vec{w}_u\) (orange) zeigt gegen \(\vec{u}\). Der Gegenwind beträgt \(|\vec{w}_u| = 5\;\text{m/s}\), der Seitenwind \(|\vec{q}| = 5\;\text{m/s}\).</p>'),
   ]),

  # ── 4.3-6 Parametergleichung und Lage zweier Geraden ─────────
  dict(
   lernen=dict(
    praesentation=[('Parametergleichung', PV + '12'), ('Lage zweier Geraden', PV + '14'), ('Schnittpunkt', PV + '15')],
    leitprogramm=[('Geraden, Kapitel 1', LG + '#k1'), ('Kapitel 2', LG + '#k2'), ('Kapitel 3', LG + '#k3')],
    clips=[('Die Gerade im Raum', CL + 's4-3c-gerade-im-raum'),
           ('Lage: erst Richtung, dann Punkt', CL + 's4-3c-anim-a1-lage')],
    themenseite=[('Parametergleichung, Punktprobe', TC + '#definition'), ('Gegenseitige Lage', TC + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k6'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 1b und 1c', LG + '#k1'), ('Aufgaben 3a bis 3c im Leitprogramm Geraden', LG + '#k3')],
   automatisieren=[('Geraden: Zufallsübungen zu Kapitel 3', LG + '#k3'),
                   ('Systemtrainer: lösen, Lösungsfall erkennen', WZ + 'systemtrainer.html#thema=zwei,lage')],
   verknuepfen=[('Windschiefe Geraden im Schrägbild', TC + '#anim-windschief'), ('Drohnenflug', TC + '#anim-drohne')],
   stufen=[
    (r'Ich kann erklären, was das Ergebnis beim Gleichsetzen über die Lage zweier Geraden sagt.',
     r'Du setzt die Gleichungen zweier Geraden im Raum gleich. Das Gleichungssystem für \(t\) und \(s\) hat (1) genau eine Lösung, (2) keine Lösung, (3) unendlich viele Lösungen. Welche Lagen sind jeweils möglich? In welchem Fall musst du zusätzlich die Richtungsvektoren anschauen? Was ist in der Ebene anders?',
     r'<p>(1) Es gibt genau einen gemeinsamen Punkt. Die Geraden schneiden sich.</p><p>(2) Es gibt keinen gemeinsamen Punkt. Die Geraden sind echt parallel oder windschief. Hier entscheiden die Richtungsvektoren: Sind sie kollinear, so sind die Geraden echt parallel, sonst windschief.</p><p>(3) Alle Punkte sind gemeinsam. Die Geraden sind identisch.</p><p>In der Ebene gibt es keine windschiefen Geraden. Dort heisst «keine Lösung» immer echt parallel.</p>'),
    (r'Ich kann Geraden durch zwei Punkte aufstellen und ihre Lage bestimmen.',
     r'Die Gerade \(g\) geht durch \(A(2 \mid -1 \mid 3)\) und \(B(3 \mid 1 \mid 2)\), die Gerade \(h\) durch \(C(0 \mid 5 \mid -1)\) und \(D(2 \mid 4 \mid 0)\). Stell beide Parametergleichungen auf und bestimme die gegenseitige Lage. Gib den Schnittpunkt an, falls es ihn gibt.',
     r'<p>Richtungsvektoren sind \(\vec{AB}\) und \(\vec{CD}\):</p>\[ g:\ \vec{r} = \begin{pmatrix} 2 \\ -1 \\ 3 \end{pmatrix} + t\begin{pmatrix} 1 \\ 2 \\ -1 \end{pmatrix} \]\[ h:\ \vec{r} = \begin{pmatrix} 0 \\ 5 \\ -1 \end{pmatrix} + s\begin{pmatrix} 2 \\ -1 \\ 1 \end{pmatrix} \]<p>Die Richtungsvektoren sind nicht kollinear. Also gleichsetzen:</p>\[ \begin{aligned} 2 + t &= 2s \\ -1 + 2t &= 5 - s \\ 3 - t &= -1 + s \end{aligned} \]<p>Aus der ersten Zeile folgt \(t = 2s - 2\). In die zweite einsetzen:</p>\[ -1 + 4s - 4 = 5 - s \]\[ 5s = 10 \]\[ s = 2, \quad t = 2 \]<p>Test in der dritten Zeile: \(3 - 2 = 1\) und \(-1 + 2 = 1\) ✓</p><p>Die Geraden schneiden sich. \(t = 2\) in \(g\) gibt \(S(4 \mid 3 \mid 1)\), \(s = 2\) in \(h\) denselben Punkt.</p>'),
    (r'Ich kann eine fehlende Angabe so bestimmen, dass zwei Geraden eine bestimmte Lage haben.',
     r'In einer Halle verläuft ein Lüftungsrohr durch \(A(0 \mid 1 \mid 3)\) in Richtung \(\begin{pmatrix} 2 \\ 1 \\ 0 \end{pmatrix}\). Ein gerades Kabelrohr beginnt an der Wand in \(B(8 \mid 0 \mid h)\) und hat die Richtung \(\begin{pmatrix} -2 \\ 4 \\ 1 \end{pmatrix}\) (alles in Metern, Rohre als Geraden betrachtet). Bei welcher Höhe \(h\) würden sich die Rohre treffen, und wo? Wie liegen die Geraden bei jeder anderen Höhe?',
     r'<p><strong>Ansatz:</strong> Beide Geraden aufstellen und gleichsetzen. Die Unbekannte \(h\) kommt nur in der dritten Zeile vor.</p>\[ \begin{aligned} 2t &= 8 - 2s \\ 1 + t &= 4s \\ 3 &= h + s \end{aligned} \]<p>Aus der zweiten Zeile folgt \(t = 4s - 1\). In die erste einsetzen:</p>\[ 8s - 2 = 8 - 2s \]\[ s = 1, \quad t = 3 \]<p>Dritte Zeile: \(3 = h + 1\), also \(h = 2\). Bei \(h = 2\;\text{m}\) treffen sich die Rohre im Punkt \((6 \mid 4 \mid 3)\).</p><p>Bei jeder anderen Höhe bleiben \(s = 1\) und \(t = 3\), aber die dritte Zeile ergibt einen Widerspruch. Die Richtungsvektoren sind nicht kollinear, also sind die Geraden dann windschief.</p>'),
   ]),

  # ── 4.3-7 Längen, Winkel, Abstände ───────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Winkel zwischen Vektoren', PV + '10'), ('Schnittwinkel', PV + '15'), ('Abstand Punkt–Gerade', PV + '16')],
    leitprogramm=[('Skalarprodukt, Kapitel 5', LS + '#k5'), ('Kapitel 3', LS + '#k3'), ('Geraden, Kapitel 4', LG + '#k4'), ('Kapitel 5', LG + '#k5')],
    clips=[('Lot: wo g dem Punkt P am nächsten ist', CL + 's4-3c-anim-lot'),
           ('Spitz, recht oder stumpf', CL + 's4-3b-anim-a1-vorzeichen')],
    themenseite=[('Winkel in Figuren', TB + '#theorie'), ('Schnittwinkel', TC + '#typen'), ('Abstand Punkt–Gerade', TC + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/vektorgeometrie.html#k7'), ('Anwendungen', 'lernpfade/vektorgeometrie.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5d im Leitprogramm Skalarprodukt', LS + '#k5'), ('Aufgaben 4a, 4b', LG + '#k4'), ('5a und 5b im Leitprogramm Geraden', LG + '#k5')],
   automatisieren=[('Skalarprodukt: Zufallsübungen zu Kapitel 5', LS + '#k5'), ('Geraden: Zufallsübungen zu Kapitel 5', LG + '#k5')],
   verknuepfen=[('Lot vom Punkt auf die Gerade', TC + '#anim-lot'),
                ('Cosinussatz dynamisch', 'grundlagen/g5-3-trigonometrische-berechnungen.html#anim-cosinussatz')],
   verbindet=[('g5.2-2', 'Sehne im Kreis berechnen')],
   stufen=[
    (r'Ich kann zu einer Länge, einem Winkel und einem Abstand den passenden Ansatz nennen.',
     r'Von einem Dreieck \(ABC\) im Raum kennst du die Koordinaten der Ecken. Welche Vektoren und welchen Ansatz brauchst du für<br>(1) die Länge der Seite \(BC\),<br>(2) den Winkel bei \(B\),<br>(3) den Abstand der Ecke \(C\) von der Geraden \(AB\)?<br>Bei welchem Dreieck ist \(B\) der Lotfusspunkt in (3)?',
     r'<p>(1) Verbindungsvektor \(\vec{BC}\), seine Länge ist der Betrag \(|\vec{BC}|\).</p><p>(2) Beide Vektoren zeigen von \(B\) weg, also \(\vec{BA}\) und \(\vec{BC}\):</p>\[ \cos\beta = \frac{\vec{BA} \cdot \vec{BC}}{|\vec{BA}| \cdot |\vec{BC}|} \]<p>(3) Gerade \(\vec{r} = \vec{r}_A + t \cdot \vec{AB}\) mit dem laufenden Punkt \(F\). Die Lotbedingung \(\vec{CF} \cdot \vec{AB} = 0\) liefert \(t\) und damit \(F\). Der Abstand ist \(|\vec{CF}|\).</p><p>\(B\) ist der Lotfusspunkt, wenn \(\vec{CB}\) senkrecht auf \(\vec{AB}\) steht. Das Dreieck hat dann bei \(B\) einen rechten Winkel, und der Abstand in (3) ist die Seitenlänge aus (1).</p>'),
    (r'Ich kann Länge, Winkel und Abstand in einem Dreieck im Raum berechnen.',
     r'Gegeben sind \(A(1 \mid 0 \mid 2)\), \(B(3 \mid 2 \mid 3)\) und \(C(7 \mid 0 \mid 8)\). Berechne ohne Rechner die Länge der Seite \(AC\), den Winkel \(\alpha\) bei \(A\) und den Abstand des Punktes \(C\) von der Geraden \(AB\).',
     r'\[ \vec{AB} = \begin{pmatrix} 2 \\ 2 \\ 1 \end{pmatrix}, \quad \vec{AC} = \begin{pmatrix} 6 \\ 0 \\ 6 \end{pmatrix} \]<p><strong>Länge:</strong> \(|\vec{AC}| = \sqrt{36 + 36} = 6\sqrt{2}\)</p><p><strong>Winkel:</strong> Mit \(|\vec{AB}| = \sqrt{9} = 3\) ist</p>\[ \cos\alpha = \frac{12 + 0 + 6}{3 \cdot 6\sqrt{2}} = \frac{1}{\sqrt{2}} \]\[ \alpha = 45° \]<p><strong>Abstand:</strong> Laufender Punkt \(F(1 + 2t \mid 2t \mid 2 + t)\) auf der Geraden \(AB\).</p>\[ \vec{CF} = \begin{pmatrix} 2t - 6 \\ 2t \\ t - 6 \end{pmatrix} \]<p>Lotbedingung \(\vec{CF} \cdot \vec{AB} = 0\):</p>\[ 4t - 12 + 4t + t - 6 = 0 \]\[ 9t = 18 \]\[ t = 2 \]\[ |\vec{CF}| = \left|\begin{pmatrix} -2 \\ 4 \\ -4 \end{pmatrix}\right| = \sqrt{36} = 6 \]<p>Kontrolle: \(F(5 \mid 4 \mid 4)\) und \(|\vec{AF}| = 2 \cdot 3 = 6\). Das rechtwinklige Dreieck \(AFC\) hat zwei gleich lange Katheten, das passt zu \(45°\) ✓</p>'),
    (r'Ich kann mit Lot und Pythagoras berechnen, wie lange etwas in Reichweite bleibt.',
     r'Ein Funkmast steht bei \(P(2 \mid 6)\) und reicht \(13\;\text{km}\) weit (Koordinaten in km). Ein Zug fährt mit \(120\;\text{km/h}\) auf der geraden Strecke \(g:\ \vec{r} = \binom{0}{-5} + t\binom{3}{4}\). Wie nahe kommt er dem Mast? Wie viele Minuten lang hat er Empfang?',
     r'<p><strong>Ansatz:</strong> Zuerst den Lotfusspunkt \(F\) und den Abstand \(d\). Danach liefert Pythagoras die halbe Strecke mit Empfang.</p>\[ \vec{PF} = \binom{3t - 2}{4t - 11} \]<p>Lotbedingung mit \(\binom{3}{4}\):</p>\[ 9t - 6 + 16t - 44 = 0 \]\[ t = 2 \]\[ F(6 \mid 3), \quad \vec{PF} = \binom{4}{-3} \]\[ d = 5 \]<p>Der Zug kommt dem Mast bis auf \(5\;\text{km}\) nahe.</p>'
     + gitter('Kreis mit Radius 13 um P(2 | 6), die Gerade g schneidet ihn in zwei Punkten, F(6 | 3) ist der Lotfusspunkt', (-12, 16, -9, 20), e=10, zusatz=funkmast, schritt=(5, 5))
     + r'<p>Die Strecke mit Empfang ist eine Sehne des Kreises mit Radius \(13\):</p>\[ 2 \cdot \sqrt{13^2 - 5^2} = 2 \cdot 12 = 24 \]<p>Für \(24\;\text{km}\) braucht der Zug \(\frac{24}{120}\;\text{h} = 0.2\;\text{h}\), also \(12\) Minuten.</p>'),
   ]),
 ]),

 dict(nr='4.3d', titel='Ebenen', seite=TD, ergaenzung=True, kompetenzen=[

  # ── 4.3d-1 Parametergleichung der Ebene ──────────────────────
  dict(
   lernen=dict(
    praesentation=[('Parametergleichung der Ebene', PV + '18')],
    leitprogramm=[('Ebenen, Kapitel 1', LE + '#k1'), ('Kapitel 2', LE + '#k2')],
    clips=[('Die Ebene', CL + 's4-3d-ebene'), ('Zwei Regler, zwei Richtungen', CL + 's4-3d-anim-dachflaeche')],
    themenseite=[('Parametergleichung', TD + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/ebenen.html#k1'), ('Anwendungen', 'lernpfade/ebenen.html#anwendungen')],
   uebergang=[('Aufgabe 1b', LE + '#k1'), ('Aufgaben 2a bis 2c im Leitprogramm Ebenen', LE + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', LE + '#k1'), ('Zufallsübungen zu Kapitel 2', LE + '#k2')],
   verknuepfen=[('Dachfläche mit zwei Reglern', TD + '#anim-dachflaeche'), ('Zum Vergleich: Gerade mit einem Regler', TC + '#anim-drohne')],
   stufen=[
    (r'Ich kann sagen, welche Angaben eine Ebene festlegen und woher die Spannvektoren kommen.',
     r'In welchen Fällen gibt es genau eine Ebene, die alles Genannte enthält? Gib dann an, woher zwei Spannvektoren kommen.<br>(1) drei Punkte, die ein Dreieck bilden<br>(2) eine Gerade und ein Punkt neben ihr<br>(3) zwei windschiefe Geraden<br>(4) zwei echt parallele Geraden<br>(5) eine einzige Gerade',
     r'<p>Genau eine Ebene gibt es bei (1), (2) und (4).</p><p>(1) Von einer Ecke zu den beiden anderen: \(\vec{AB}\) und \(\vec{AC}\).</p><p>(2) Der Richtungsvektor der Geraden und der Vektor von ihrem Stützpunkt zum Punkt.</p><p>(4) Ein Richtungsvektor und der Vektor von einem Stützpunkt zum anderen. Die beiden Richtungsvektoren genügen nicht, denn sie sind kollinear.</p><p>Bei (3) gibt es keine solche Ebene. Bei (5) gibt es unendlich viele, sie lassen sich um die Gerade drehen.</p>'),
    (r'Ich kann eine Ebene aus drei Punkten oder aus einem Punkt und zwei Richtungen aufstellen.',
     r'Stell je eine Parametergleichung auf.<br>(1) Die Ebene \(E\) geht durch \(A(2 \mid -1 \mid 4)\), \(B(5 \mid 1 \mid 4)\) und \(C(2 \mid 3 \mid 1)\).<br>(2) Die Ebene \(F\) geht durch \(D(0 \mid 5 \mid -2)\) und ist parallel zur \(x\)-Achse und zum Vektor \(\vec{v} = \begin{pmatrix} 1 \\ -3 \\ 2 \end{pmatrix}\).',
     r'<p>(1) Spannvektoren von \(A\) aus:</p>\[ \vec{AB} = \begin{pmatrix} 3 \\ 2 \\ 0 \end{pmatrix}, \quad \vec{AC} = \begin{pmatrix} 0 \\ 4 \\ -3 \end{pmatrix} \]<p>Sie sind nicht kollinear, also</p>\[ E:\ \vec{r} = \begin{pmatrix} 2 \\ -1 \\ 4 \end{pmatrix} + s\begin{pmatrix} 3 \\ 2 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ 4 \\ -3 \end{pmatrix} \]<p>Kontrolle: \(s = 1\), \(t = 0\) gibt \(B\), und \(s = 0\), \(t = 1\) gibt \(C\) ✓</p><p>(2) Die \(x\)-Achse hat die Richtung \(\begin{pmatrix} 1 \\ 0 \\ 0 \end{pmatrix}\):</p>\[ F:\ \vec{r} = \begin{pmatrix} 0 \\ 5 \\ -2 \end{pmatrix} + s\begin{pmatrix} 1 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 1 \\ -3 \\ 2 \end{pmatrix} \]<p>Andere Stützpunkte und Spannvektoren sind auch richtig.</p>'),
    (r'Ich kann die Gleichung einer Schnittfläche an einem Körper finden.',
     r'Von einem Holzquader (\(8\;\text{cm}\) breit, \(6\;\text{cm}\) tief, \(4\;\text{cm}\) hoch) wird eine Ecke abgesägt. Der Schnitt geht durch die Mitten \(P\), \(Q\) und \(R\) der drei Kanten, die dort zusammenlaufen. Stell eine Gleichung der Schnittebene auf. Ein zweiter Schnitt verläuft parallel dazu durch den Ursprung. Wie lautet seine Gleichung?'
     + quader('Schrägbild eines Quaders mit einer Ecke im Ursprung, x nach rechts, y nach hinten, z nach oben. P, Q und R sind die Mitten der drei Kanten an der Ecke vorne rechts oben'),
     r'<p><strong>Ansatz:</strong> Koordinaten der drei Punkte ablesen, dann Spannvektoren bilden. Die abgesägte Ecke ist \((8 \mid 0 \mid 4)\).</p>\[ P(4 \mid 0 \mid 4), \; Q(8 \mid 3 \mid 4), \; R(8 \mid 0 \mid 2) \]\[ \vec{PQ} = \begin{pmatrix} 4 \\ 3 \\ 0 \end{pmatrix}, \quad \vec{PR} = \begin{pmatrix} 4 \\ 0 \\ -2 \end{pmatrix} \]\[ E:\ \vec{r} = \begin{pmatrix} 4 \\ 0 \\ 4 \end{pmatrix} + s\begin{pmatrix} 4 \\ 3 \\ 0 \end{pmatrix} + t\begin{pmatrix} 4 \\ 0 \\ -2 \end{pmatrix} \]<p>Parallele Ebenen haben dieselben Spannvektoren. Nur der Stützpunkt ist anders, hier der Ursprung:</p>\[ F:\ \vec{r} = s\begin{pmatrix} 4 \\ 3 \\ 0 \end{pmatrix} + t\begin{pmatrix} 4 \\ 0 \\ -2 \end{pmatrix} \]'),
   ]),

  # ── 4.3d-2 Punktprobe ────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Parametergleichung und Punktprobe', PV + '18')],
    leitprogramm=[('Ebenen, Kapitel 3', LE + '#k3')],
    clips=[('Die Ebene', CL + 's4-3d-ebene')],
    themenseite=[('Punktprobe in der Ebene', TD + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/ebenen.html#k2'), ('Anwendungen', 'lernpfade/ebenen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d im Leitprogramm Ebenen', LE + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', LE + '#k3'), ('Systemtrainer: 2×2-Systeme', WZ + 'systemtrainer.html#thema=zwei')],
   verknuepfen=[('Punktprobe bei der Geraden', TC + '#definition'), ('Dachfläche mit zwei Reglern', TD + '#anim-dachflaeche')],
   verbindet=[('s4.3d-4', 'Lage von Gerade und Ebene beschreiben')],
   stufen=[
    (r'Ich kann erklären, welche Gleichung bei der Punktprobe entscheidet.',
     r'Gegeben ist die Ebene \[ E:\ \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 5 \end{pmatrix} + s\begin{pmatrix} 2 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 1 \\ 3 \\ 0 \end{pmatrix}. \] Entscheide, ohne \(s\) und \(t\) auszurechnen, welche der Punkte \(P(7 \mid -4 \mid 5)\), \(Q(2 \mid 3 \mid 0)\) und \(R(100 \mid 200 \mid 5)\) in \(E\) liegen. Warum genügt es hier, eine einzige Koordinate anzuschauen?',
     r'<p>Die drei Gleichungen für einen Punkt \((x \mid y \mid z)\) heissen:</p>\[ \begin{aligned} x &= 2s + t \\ y &= 3t \\ z &= 5 \end{aligned} \]<p>Die ersten zwei lassen sich für alle Werte von \(x\) und \(y\) lösen: Die zweite gibt \(t\), die erste danach \(s\). Sie schliessen keinen Punkt aus.</p><p>Der Test ist die dritte Gleichung. Sie enthält weder \(s\) noch \(t\) und verlangt \(z = 5\). Also liegen \(P\) und \(R\) in \(E\), \(Q\) nicht. \(E\) ist die horizontale Ebene auf der Höhe \(5\).</p>'),
    (r'Ich kann die Punktprobe vollständig durchführen.',
     r'Liegen \(P(4 \mid 5 \mid 4)\) und \(Q(5 \mid 1 \mid 6)\) in der folgenden Ebene? \[ E:\ \vec{r} = \begin{pmatrix} 1 \\ 2 \\ -1 \end{pmatrix} + s\begin{pmatrix} 2 \\ 1 \\ 3 \end{pmatrix} + t\begin{pmatrix} 1 \\ -1 \\ 1 \end{pmatrix} \]',
     r'<p><strong>Ansatz:</strong> Zwei Gleichungen bestimmen \(s\) und \(t\), die dritte ist der Test.</p><p><strong>\(P\):</strong> Erste und zweite Zeile:</p>\[ \begin{aligned} 1 + 2s + t &= 4 \\ 2 + s - t &= 5 \end{aligned} \]<p>Addieren gibt \(3 + 3s = 9\), also \(s = 2\) und \(t = -1\). Test in der dritten Zeile:</p>\[ -1 + 3 \cdot 2 - 1 = 4 \;✓ \]<p>\(P\) liegt in \(E\).</p><p><strong>\(Q\):</strong></p>\[ \begin{aligned} 1 + 2s + t &= 5 \\ 2 + s - t &= 1 \end{aligned} \]<p>Addieren gibt \(3 + 3s = 6\), also \(s = 1\) und \(t = 2\). Test:</p>\[ -1 + 3 \cdot 1 + 2 = 4 \neq 6 \]<p>\(Q\) liegt nicht in \(E\).</p>'),
    (r'Ich kann mit Punktproben entscheiden, ob eine ganze Gerade in einer Ebene liegt.',
     r'Auf einer ebenen, schrägen Platte \(E\) soll eine gerade Schiene \(g\) überall aufliegen. \[ E:\ \vec{r} = \begin{pmatrix} 2 \\ 0 \\ 1 \end{pmatrix} + s\begin{pmatrix} 1 \\ 1 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ 2 \\ -1 \end{pmatrix} \] \[ g:\ \vec{r} = \begin{pmatrix} 1 \\ 1 \\ 0 \end{pmatrix} + r\begin{pmatrix} 2 \\ 0 \\ 1 \end{pmatrix} \] Wie viele Punktproben genügen, um das zu zeigen? Führe sie durch. Was wüsstest du, wenn nur einer der geprüften Punkte in \(E\) läge?',
     r'<p><strong>Ansatz:</strong> Zwei Punktproben genügen. Liegen zwei Punkte einer Geraden in der Ebene, so liegt die ganze Gerade darin.</p><p><strong>\(r = 0\):</strong> \((1 \mid 1 \mid 0)\)</p>\[ 2 + s = 1, \quad s = -1 \]\[ 1 - t = 0, \quad t = 1 \]<p>Test in der zweiten Zeile: \(s + 2t = -1 + 2 = 1\) ✓</p><p><strong>\(r = 1\):</strong> \((3 \mid 1 \mid 1)\)</p>\[ 2 + s = 3, \quad s = 1 \]\[ 1 - t = 1, \quad t = 0 \]<p>Test: \(s + 2t = 1 + 0 = 1\) ✓</p><p>Die Schiene liegt überall auf der Platte.</p><p>Läge nur einer der beiden Punkte in \(E\), so würde \(g\) die Ebene genau dort schneiden. Die Schiene hätte nur diesen einen Punkt mit der Platte gemeinsam.</p>'),
   ]),

  # ── 4.3d-3 Durchstosspunkt ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Gerade trifft Ebene', PV + '19')],
    leitprogramm=[('Ebenen, Kapitel 4', LE + '#k4')],
    clips=[('Die Dachhöhe über der Drohne', CL + 's4-3d-anim-pultdach-schraegbild')],
    themenseite=[('Der Durchstosspunkt', TD + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/ebenen.html#k3'), ('Anwendungen', 'lernpfade/ebenen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4c im Leitprogramm Ebenen', LE + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', LE + '#k4'), ('Systemtrainer: 3×3-Systeme', WZ + 'systemtrainer.html#thema=drei')],
   verknuepfen=[('Pultdach im Schrägbild', TD + '#anim-pultdach-schraegbild'), ('Windschiefe Geraden im Schrägbild', TC + '#anim-windschief')],
   verbindet=[('s4.3-7', 'Längen berechnen')],
   stufen=[
    (r'Ich kann am Richtungsvektor erkennen, ob es einen Durchstosspunkt geben kann.',
     r'Eine Ebene \(E\) hat die Spannvektoren \(\vec{u} = \begin{pmatrix} 2 \\ 0 \\ 1 \end{pmatrix}\) und \(\vec{v} = \begin{pmatrix} 1 \\ 3 \\ 0 \end{pmatrix}\), eine Gerade \(g\) den Richtungsvektor \(\vec{w} = \begin{pmatrix} 3 \\ 3 \\ 1 \end{pmatrix}\). Lia setzt \(g\) und \(E\) gleich und erhält genau eine Lösung mit \(r = 2\). Warum muss sie sich verrechnet haben? Was kann beim Gleichsetzen herauskommen, und was heisst das?',
     r'<p>Es ist \(\vec{w} = \vec{u} + \vec{v}\). Die Richtung von \(g\) lässt sich also aus den Spannvektoren kombinieren. Darum durchstösst \(g\) die Ebene nicht, und genau eine Lösung ist unmöglich.</p><p>Möglich sind zwei Ergebnisse:</p><p>Ein Widerspruch wie \(0 = 3\): Es gibt keinen gemeinsamen Punkt, \(g\) ist echt parallel zu \(E\).</p><p>Eine wahre Aussage wie \(0 = 0\): Es gibt unendlich viele Lösungen, \(g\) liegt in \(E\).</p><p>Welcher Fall eintritt, hängt vom Stützpunkt von \(g\) ab.</p>'),
    (r'Ich kann den Durchstosspunkt berechnen und Sonderfälle erkennen.',
     r'Bestimme die gemeinsamen Punkte der Ebene \(E\) mit der Geraden \(g\) und mit der Geraden \(h\). \[ E:\ \vec{r} = \begin{pmatrix} 0 \\ 2 \\ 1 \end{pmatrix} + s\begin{pmatrix} 1 \\ 1 \\ 0 \end{pmatrix} + t\begin{pmatrix} 2 \\ 0 \\ 1 \end{pmatrix} \] \[ g:\ \vec{r} = \begin{pmatrix} 1 \\ 5 \\ -2 \end{pmatrix} + r\begin{pmatrix} 1 \\ -1 \\ 2 \end{pmatrix} \] \[ h:\ \vec{r} = \begin{pmatrix} 1 \\ 0 \\ 0 \end{pmatrix} + r\begin{pmatrix} 3 \\ 1 \\ 1 \end{pmatrix} \]',
     r'<p><strong>\(E\) und \(g\):</strong> gleichsetzen.</p>\[ \begin{aligned} s + 2t &= 1 + r \\ 2 + s &= 5 - r \\ 1 + t &= -2 + 2r \end{aligned} \]<p>Aus der zweiten Zeile folgt \(s = 3 - r\), aus der dritten \(t = 2r - 3\). In die erste einsetzen:</p>\[ 3 - r + 4r - 6 = 1 + r \]\[ 2r = 4 \]\[ r = 2, \quad s = 1, \quad t = 1 \]<p>\(r = 2\) in \(g\) gibt den Durchstosspunkt \(D(3 \mid 3 \mid 2)\). Kontrolle in \(E\): \((0 + 1 + 2 \mid 2 + 1 \mid 1 + 1) = (3 \mid 3 \mid 2)\) ✓</p><p><strong>\(E\) und \(h\):</strong></p>\[ \begin{aligned} s + 2t &= 1 + 3r \\ 2 + s &= r \\ 1 + t &= r \end{aligned} \]<p>Mit \(s = r - 2\) und \(t = r - 1\) wird die erste Zeile zu</p>\[ 3r - 4 = 1 + 3r \]\[ -4 = 1 \]<p>Das ist ein Widerspruch. \(h\) ist echt parallel zu \(E\), es gibt keinen gemeinsamen Punkt.</p>'),
    (r'Ich kann einen Schatten als Durchstosspunkt berechnen.',
     r'Ein Hang liegt in der Ebene \[ E:\ \vec{r} = s\begin{pmatrix} 1 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ 4 \\ 1 \end{pmatrix} \] (Koordinaten in Metern). Im Ursprung steht ein \(6\;\text{m}\) hoher, vertikaler Mast. Das Sonnenlicht hat die Richtung \(\begin{pmatrix} 1 \\ 4 \\ -2 \end{pmatrix}\). Wo liegt der Schatten der Mastspitze, und wie lang ist der Schatten des Masts auf dem Hang?',
     r'<p><strong>Ansatz:</strong> Der Lichtstrahl durch die Mastspitze \((0 \mid 0 \mid 6)\) ist eine Gerade. Ihr Schatten ist der Durchstosspunkt durch \(E\).</p>\[ g:\ \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 6 \end{pmatrix} + r\begin{pmatrix} 1 \\ 4 \\ -2 \end{pmatrix} \]\[ \begin{aligned} s &= r \\ 4t &= 4r \\ t &= 6 - 2r \end{aligned} \]<p>Aus der zweiten Zeile folgt \(t = r\). In die dritte einsetzen:</p>\[ r = 6 - 2r \]\[ r = 2 \]<p>Der Schatten der Spitze liegt bei \(D(2 \mid 8 \mid 2)\). Der Mastfuss ist der Ursprung, der Schatten des Masts also die Strecke von dort bis \(D\):</p>\[ \sqrt{2^2 + 8^2 + 2^2} = \sqrt{72} \approx 8.5 \]<p>Der Schatten auf dem Hang ist rund \(8.5\;\text{m}\) lang.</p>'),
   ]),

  # ── 4.3d-4 gegenseitige Lage ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Schneidet, parallel oder in der Ebene', PV + '19')],
    leitprogramm=[('Ebenen, Kapitel 4', LE + '#k4')],
    clips=[('Die Ebene', CL + 's4-3d-ebene'), ('Lage zweier Geraden zum Vergleich', CL + 's4-3c-anim-a1-lage')],
    themenseite=[('Die Lagen im Überblick', TD + '#typen'), ('Gerade und Ebene', TD + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/ebenen.html#k4'), ('Anwendungen', 'lernpfade/ebenen.html#anwendungen')],
   uebergang=[('Aufgaben 4b bis 4e im Leitprogramm Ebenen', LE + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', LE + '#k4')],
   verknuepfen=[('Lagen am Würfel erkennen', S41 + '#anim-a1-lagen'), ('Windschiefe Geraden im Schrägbild', TC + '#anim-windschief')],
   verbindet=[('s4.3d-3', 'Durchstosspunkt berechnen')],
   stufen=[
    (r'Ich kann Lagen von Geraden und Ebenen an einem Gebäude beschreiben.',
     r'Betrachte beim Haus mit Satteldach alle Flächen als unbegrenzte Ebenen. Wie liegen zueinander<br>(1) die Firstgerade \(PQ\) und die Bodenebene,<br>(2) \(PQ\) und die vordere Dachebene,<br>(3) die vordere und die hintere Dachebene,<br>(4) die vordere und die hintere Wandebene,<br>(5) die vordere Dachebene und die Bodenebene? Begründe (5).'
     + haus('Schrägbild eines Hauses mit Satteldach. Der First PQ verläuft horizontal in der Mitte über dem rechteckigen Grundriss'),
     r'<p>(1) Echt parallel: Der First ist überall gleich hoch über dem Boden.</p><p>(2) \(PQ\) liegt in der vorderen Dachebene.</p><p>(3) Sie schneiden sich. Die Schnittgerade ist die Firstgerade \(PQ\).</p><p>(4) Echt parallel.</p><p>(5) Sie schneiden sich in einer Geraden. Das Dach ist geneigt, also nicht parallel zum Boden. Verlängert man die vordere Dachfläche nach unten, trifft sie den Boden vor dem Haus, in einer Geraden parallel zum First.</p>'),
    (r'Ich kann die Lage zweier Ebenen und die Lage von Gerade und Ebene mit einer Rechnung bestimmen.',
     r'Gegeben sind \[ E:\ \vec{r} = \begin{pmatrix} 0 \\ 1 \\ 3 \end{pmatrix} + s\begin{pmatrix} 1 \\ 0 \\ -1 \end{pmatrix} + t\begin{pmatrix} 2 \\ 1 \\ 0 \end{pmatrix}, \] \[ F:\ \vec{r} = \begin{pmatrix} 3 \\ 2 \\ 5 \end{pmatrix} + s\begin{pmatrix} 3 \\ 1 \\ -1 \end{pmatrix} + t\begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} \] und die Gerade \[ g:\ \vec{r} = \begin{pmatrix} 3 \\ 2 \\ 2 \end{pmatrix} + r\begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix}. \] Wie liegt \(F\) zu \(E\), und wie liegt \(g\) zu \(E\)?',
     r'<p>\(\vec{u}\) und \(\vec{v}\) sind die Spannvektoren von \(E\). Zuerst die Richtungen vergleichen:</p>\[ \begin{pmatrix} 3 \\ 1 \\ -1 \end{pmatrix} = \begin{pmatrix} 1 \\ 0 \\ -1 \end{pmatrix} + \begin{pmatrix} 2 \\ 1 \\ 0 \end{pmatrix} = \vec{u} + \vec{v} \]\[ \begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix} = \begin{pmatrix} 2 \\ 1 \\ 0 \end{pmatrix} - \begin{pmatrix} 1 \\ 0 \\ -1 \end{pmatrix} = \vec{v} - \vec{u} \]<p>Alle Richtungen von \(F\) und \(g\) lassen sich aus \(\vec{u}\) und \(\vec{v}\) kombinieren. \(F\) ist also parallel zu \(E\) oder identisch, \(g\) ist parallel zu \(E\) oder liegt darin. Jetzt entscheidet die Punktprobe in \(E\).</p><p><strong>Stützpunkt von \(F\), \((3 \mid 2 \mid 5)\):</strong> Zweite Zeile \(1 + t = 2\), also \(t = 1\). Dritte Zeile \(3 - s = 5\), also \(s = -2\). Test in der ersten: \(s + 2t = 0 \neq 3\). \(E\) und \(F\) sind echt parallel.</p><p><strong>Stützpunkt von \(g\), \((3 \mid 2 \mid 2)\):</strong> \(t = 1\) und \(3 - s = 2\), also \(s = 1\). Test: \(s + 2t = 1 + 2 = 3\) ✓ \(g\) liegt in \(E\).</p>'),
    (r'Ich kann eine Höhe so bestimmen, dass eine Gerade parallel zu einer Ebene verläuft.',
     r'Ein Hang liegt in der Ebene \[ E:\ \vec{r} = s\begin{pmatrix} 10 \\ 0 \\ 2 \end{pmatrix} + t\begin{pmatrix} 0 \\ 10 \\ 3 \end{pmatrix} \] (Koordinaten in Metern). Ein straff gespanntes Seil führt von \(T_1(0 \mid 0 \mid 8)\) nach \(T_2(30 \mid 20 \mid h)\). Für welches \(h\) verläuft es parallel zum Hang? Wie liegt die Gerade \(T_1T_2\) zum Hang, wenn \(h = 17\) ist, und berührt das Seil ihn zwischen \(T_1\) und \(T_2\)?',
     r'<p><strong>Ansatz:</strong> Der Richtungsvektor des Seils muss sich aus den Spannvektoren kombinieren lassen.</p>\[ \begin{pmatrix} 30 \\ 20 \\ h - 8 \end{pmatrix} = a\begin{pmatrix} 10 \\ 0 \\ 2 \end{pmatrix} + b\begin{pmatrix} 0 \\ 10 \\ 3 \end{pmatrix} \]<p>Die ersten zwei Zeilen geben \(a = 3\) und \(b = 2\). Dritte Zeile:</p>\[ h - 8 = 3 \cdot 2 + 2 \cdot 3 = 12 \]\[ h = 20 \]<p>Bei \(h = 20\) ist das Seil echt parallel zum Hang, denn \(T_1\) liegt \(8\;\text{m}\) darüber.</p><p><strong>\(h = 17\):</strong> Die Richtung \(\begin{pmatrix} 30 \\ 20 \\ 9 \end{pmatrix}\) lässt sich nicht kombinieren, also schneidet die Gerade die Ebene. Gleichsetzen mit dem Parameter \(r\) gibt \(s = 3r\) und \(t = 2r\), dann</p>\[ 2 \cdot 3r + 3 \cdot 2r = 8 + 9r \]\[ 3r = 8 \]\[ r = \tfrac{8}{3} \]<p>Das Seil reicht von \(r = 0\) bei \(T_1\) bis \(r = 1\) bei \(T_2\). Der Schnittpunkt liegt erst hinter \(T_2\), das Seil berührt den Hang nicht.</p>'),
   ]),

  # ── 4.3d-5 Flächen modellieren ───────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Parametergleichung der Ebene', PV + '18')],
    leitprogramm=[('Ebenen, Kapitel 5', LE + '#k5')],
    clips=[('Dachfläche: zwei Richtungen', CL + 's4-3d-anim-dachflaeche'), ('Die Dachhöhe über der Drohne', CL + 's4-3d-anim-pultdach-schraegbild')],
    themenseite=[('Flächen modellieren', TD + '#theorie'), ('Einstieg: das Pultdach', TD + '#einstieg')]),
   lernpfad=[('Lernpfad', 'lernpfade/ebenen.html#k5'), ('Anwendungen', 'lernpfade/ebenen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5e im Leitprogramm Ebenen', LE + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', LE + '#k5')],
   verknuepfen=[('Pultdach im Schrägbild', TD + '#anim-pultdach-schraegbild'), ('Winkel im Raum am Würfel', S41 + '#anim-raumwinkel')],
   verbindet=[('s4.3-7', 'Winkelprobleme lösen')],
   stufen=[
    (r'Ich kann die Gleichung einer Dachfläche lesen und ihre Teile deuten.',
     r'Ein Pultdach wird beschrieben durch \[ \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 3 \end{pmatrix} + s\begin{pmatrix} 9 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ 6 \\ 2.5 \end{pmatrix} \] mit \(0 \leq s, t \leq 1\) (in Metern, \(z\) ist die Höhe über dem Boden). Was bedeuten der Stützpunkt, die beiden Spannvektoren und der Bereich für \(s\) und \(t\)? Wie hoch liegt die obere Kante, und wie lang ist das Dach der Schräge nach gemessen?',
     r'<p>Der Stützpunkt \((0 \mid 0 \mid 3)\) ist eine Ecke der unteren Kante, \(3\;\text{m}\) über dem Boden.</p><p>\(\begin{pmatrix} 9 \\ 0 \\ 0 \end{pmatrix}\) verläuft der unteren Kante entlang: Sie ist horizontal und \(9\;\text{m}\) lang. \(\begin{pmatrix} 0 \\ 6 \\ 2.5 \end{pmatrix}\) führt die Schräge hinauf: \(6\;\text{m}\) nach hinten und \(2.5\;\text{m}\) nach oben.</p><p>Der Bereich begrenzt die Fläche auf das Rechteck des Dachs. Ohne ihn wäre es eine Ebene ohne Rand.</p><p>Die obere Kante gehört zu \(t = 1\) und liegt auf \(3 + 2.5 = 5.5\;\text{m}\). Die Länge der Schräge ist ein Betrag:</p>\[ \sqrt{0^2 + 6^2 + 2.5^2} = \sqrt{42.25} = 6.5 \]<p>Das Dach ist der Schräge nach \(6.5\;\text{m}\) lang.</p>'),
    (r'Ich kann eine Dachfläche mit einer Gleichung beschreiben und Höhen berechnen.',
     r'Beschreibe die vordere und die hintere Dachfläche des Hauses je mit einer Parametergleichung und dem Bereich für \(s\) und \(t\). Der First verläuft in der Mitte. Wie hoch liegt das Dach über dem Grundrisspunkt \((3 \mid 6)\)?'
     + haus('Schrägbild eines Hauses mit Satteldach, 10 m breit in x-Richtung, 8 m tief in y-Richtung, Wände 5 m hoch, First 8 m hoch', True),
     r'<p><strong>Ansatz:</strong> Als Stützpunkt je eine untere Ecke nehmen. Der First liegt bei \(y = 4\) auf \(8\;\text{m}\), also \(4\;\text{m}\) weiter innen und \(3\;\text{m}\) höher als die Wände.</p><p>Vordere Dachfläche ab \((0 \mid 0 \mid 5)\):</p>\[ \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 5 \end{pmatrix} + s\begin{pmatrix} 10 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ 4 \\ 3 \end{pmatrix} \]<p>Hintere Dachfläche ab \((0 \mid 8 \mid 5)\):</p>\[ \vec{r} = \begin{pmatrix} 0 \\ 8 \\ 5 \end{pmatrix} + s\begin{pmatrix} 10 \\ 0 \\ 0 \end{pmatrix} + t\begin{pmatrix} 0 \\ -4 \\ 3 \end{pmatrix} \]<p>Bei beiden gilt \(0 \leq s, t \leq 1\).</p><p>\((3 \mid 6)\) liegt hinter dem First, denn \(6 \gt 4\). Also gilt die hintere Fläche:</p>\[ 8 - 4t = 6 \]\[ t = 0.5 \]\[ z = 5 + 3 \cdot 0.5 = 6.5 \]<p>Das Dach liegt dort \(6.5\;\text{m}\) hoch.</p>'),
    (r'Ich kann eine Fläche aus Bedingungen entwerfen und ihre Form prüfen.',
     r'Ein Sonnensegel wird an vier vertikalen Pfosten befestigt. Sie stehen im Grundriss bei \(A(0 \mid 0)\), \(B(6 \mid 0)\), \(C(6 \mid 4)\) und \(D(0 \mid 4)\) (in Metern). Die Befestigungen bei \(A\), \(B\) und \(D\) liegen auf \(3\;\text{m}\), \(4\;\text{m}\) und \(2.5\;\text{m}\) Höhe. Wie hoch muss die Befestigung bei \(C\) sein, damit das Segel eben ist? Wie hoch hängt seine Mitte? Ist das Segel genau rechteckig?',
     r'<p><strong>Ansatz:</strong> Ebene durch die drei bekannten Befestigungen, Stützpunkt \((0 \mid 0 \mid 3)\).</p>\[ \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 3 \end{pmatrix} + s\begin{pmatrix} 6 \\ 0 \\ 1 \end{pmatrix} + t\begin{pmatrix} 0 \\ 4 \\ -0.5 \end{pmatrix} \]<p>Zum Grundrisspunkt \((6 \mid 4)\) gehören \(s = 1\) und \(t = 1\):</p>\[ z = 3 + 1 - 0.5 = 3.5 \]<p>Die Befestigung bei \(C\) muss auf \(3.5\;\text{m}\) liegen.</p><p>Die Mitte gehört zu \(s = t = 0.5\):</p>\[ z = 3 + 0.5 - 0.25 = 3.25 \]<p>Sie hängt auf \(3.25\;\text{m}\) Höhe.</p><p>Für ein Rechteck müssten die Spannvektoren senkrecht stehen. Skalarprodukt:</p>\[ 6 \cdot 0 + 0 \cdot 4 + 1 \cdot (-0.5) = -0.5 \]<p>Es ist nicht null. Das Segel ist ein Parallelogramm, aber kein Rechteck, obwohl der Grundriss eines ist. Der Winkel weicht nur wenig von \(90°\) ab, er beträgt rund \(91.2°\).</p>'),
   ]),
 ]),
]
