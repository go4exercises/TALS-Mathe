"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 1 Arithmetik und Algebra. Regeln: scripts/kompetenzen_daten.py."""
from kompetenzen_bild import ACHSE, KURVE, PUNKT, figur, schrift, strecke, tabelle, zahl

CL, WZ = 'clips.html#clip-', 'werkzeuge/'
T1, L1 = 'grundlagen/g1-1-grundlagen.html', 'leitprogramme/arithmetik-grundlagen.html'
T2, L2 = 'grundlagen/g1-2-zahlen-grundoperationen.html', 'leitprogramme/zahlen-grundoperationen.html'
T3, L3 = 'grundlagen/g1-3-algebraische-terme.html', 'leitprogramme/algebraische-terme.html'
T4, L4 = 'grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html', 'leitprogramme/zehnerpotenzen-quadratwurzeln.html'
P1, PP = 'praesentationen/terme-strukturen.html#thema=', 'praesentationen/potenzen.html#thema='


def baum(alt, breite, hoehe, knoten, kanten):
    """Strukturbaum: knoten {Name: (x, y, Text, Farbe)}, kanten [(oben, unten)]."""
    linien = ''.join(strecke(*knoten[a][:2], *knoten[b][:2], farbe='#999', dicke=1.4) for a, b in kanten)
    kreise = ''.join(f'<circle cx="{x}" cy="{y}" r="15" fill="#fff" stroke="{f}" stroke-width="1.8"/>'
                     f'<text x="{x}" y="{y + 4.5}" font-size="13" text-anchor="middle" font-weight="700" fill="{f}">{t}</text>'
                     for x, y, t, f in knoten.values())
    return figur(alt, breite, hoehe, linien, kreise)


def zahlengerade(alt, von, bis, mengen, einheit, text=1, fein=None):
    """Je Menge eine Zahlengerade: (Name, [(links, rechts, Klammern)]), Klammern wie in der Schreibweise, z. B. '[[';
    rechts=None: kein Ende."""
    rand, zeile = 16, 58
    def X(v):
        return rand + (v - von) * einheit
    t = ''
    for i, (name, stuecke) in enumerate(mengen):
        y = 34 + i * zeile
        t += strecke(X(von) - 8, y, X(bis) + 12, y, farbe=ACHSE, dicke=1.3, pfeil=True)
        n = round((bis - von) / (fein or text))
        for k in range(n + 1):
            v = von + k * (fein or text)
            gross = abs(v / text - round(v / text)) < 1e-9
            t += strecke(X(v), y - (5 if gross else 3), X(v), y + (5 if gross else 3), farbe=ACHSE, dicke=1.1)
            if gross:
                t += schrift(X(v), y + 19, zahl(v), groesse=10, stil='')
        for a, b, kl in stuecke:
            t += strecke(X(a), y, X(bis) + 2 if b is None else X(b), y, dicke=4)
            for v, z in ((a, kl[0]), (b, kl[1])):
                if v is None:
                    continue
                d = 5 if z == '[' else -5
                t += (f'<path d="M{X(v) + d:.1f} {y - 10}H{X(v):.1f}V{y + 10}H{X(v) + d:.1f}" '
                      f'stroke="{PUNKT}" stroke-width="2.2" fill="none"/>')
        if name:
            t += schrift(X(von) - 8, y - 17, name, anker='start', groesse=11)
    return figur(alt, 2 * rand + (bis - von) * einheit, 34 + (len(mengen) - 1) * zeile + 26, t)


TEIL = [
 dict(nr='1.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 1.1-1 Strukturen erkennen ────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Welche Operation kommt zuletzt?', P1 + '1'), ('Klammern, Potenz, Punkt, Strich', P1 + '2')],
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 2', L1 + '#k2'), ('Kapitel 3', L1 + '#k3'), ('Kapitel 4', L1 + '#k4')],
    clips=[('Stufe um Stufe zur Hauptoperation', CL + 'g1-1-anim-auswertung'),
           ('Strukturbaum lesen', CL + 'g1-1-anim-strukturbaum')],
    themenseite=[('Hierarchie der Operationen', T1 + '#hierarchie'), ('Strukturbaum lesen', T1 + '#strukturbaum'),
                 ('Rechengesetze', T1 + '#theorie'), ('Welche Werte sind erlaubt?', 'grundlagen/g3-1-grundlagen.html#bereiche')]),
   lernpfad=[('Lernpfad', 'lernpfade/arithmetik-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/arithmetik-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2e', L1 + '#k2'), ('Aufgaben 4a bis 4e im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Rechentrainer: Hierarchie und Vorzeichen', WZ + 'rechentrainer.html#thema=reihenfolge,vorzeichen'),
                   ('Zufallsübungen zu Kapitel 1', L1 + '#k1')],
   verknuepfen=[('Strukturbaum erkunden', T1 + '#anim-strukturbaum'),
                ('Gleichungen Schritt für Schritt umformen', 'grundlagen/g2-1-grundlagen.html#anim-umformungen')],
   stufen=[
    (r'Ich kann mit der Hauptoperation und den Bausteinen begründen, welche Rechnung erlaubt ist.',
     r'Nora sagt: «In \(6 + 2 \cdot (x - 3)^2\) kann ich zuerst \(6 + 2\) rechnen, das gibt \(8 \cdot (x - 3)^2\).» Erkläre mit der Struktur des Terms, warum das falsch ist. Zeige es auch mit \(x = 5\).',
     r'<p>Zuletzt wird addiert. Der Term ist eine Summe mit den Summanden \(6\) und \(2 \cdot (x - 3)^2\). Die \(2\) ist kein Summand, sondern ein Faktor im zweiten Summanden. Sie lässt sich darum nicht mit der \(6\) verrechnen.</p>'
     + baum('Strukturbaum: zuoberst plus, darunter links 6 und rechts mal; unter mal stehen 2 und hoch; unter hoch stehen minus und 2; unter minus stehen x und 3',
            250, 206,
            dict(p=(90, 20, '+', PUNKT), a=(40, 62, '6', ACHSE), m=(140, 62, '·', KURVE), b=(95, 104, '2', ACHSE), h=(185, 104, '^', KURVE),
                 s=(145, 146, '−', KURVE), e=(225, 146, '2', ACHSE), x=(110, 188, 'x', ACHSE), d=(180, 188, '3', ACHSE)),
            [('p', 'a'), ('p', 'm'), ('m', 'b'), ('m', 'h'), ('h', 's'), ('h', 'e'), ('s', 'x'), ('s', 'd')])
     + r'<p>Mit \(x = 5\):</p>\[ 6 + 2 \cdot 2^2 = 6 + 8 = 14 \]\[ 8 \cdot 2^2 = 32 \]<p>Die Werte sind verschieden, die Umformung ist also widerlegt.</p>'),
    (r'Ich kann einen Term nach seiner Struktur berechnen und umformen.',
     r'Gegeben ist \(T(x) = 20 - 3 \cdot (2x - 4)\).<br>(a) Nenne die Hauptoperation und ihre beiden Bausteine.<br>(b) Berechne \(T(-1)\).<br>(c) Löse die Klammer auf, fasse zusammen und kontrolliere mit \(x = -1\).',
     r'<p>(a) Zuletzt wird subtrahiert, der Term ist eine Differenz. Der Minuend ist \(20\), der Subtrahend ist das Produkt \(3 \cdot (2x - 4)\).</p><p>(b) Die negative Zahl in Klammern einsetzen:</p>\[ T(-1) = 20 - 3 \cdot (2 \cdot (-1) - 4) \]\[ T(-1) = 20 - 3 \cdot (-6) \]\[ T(-1) = 20 + 18 = 38 \]<p>(c) Das ganze Produkt wird abgezogen:</p>\[ T(x) = 20 - (6x - 12) \]\[ T(x) = 20 - 6x + 12 \]\[ T(x) = 32 - 6x \]<p>Kontrolle: \(32 - 6 \cdot (-1) = 38\) ✓</p>'),
    (r'Ich kann eine Situation in die Struktur eines Terms übersetzen und umgekehrt.',
     r'Ein Klassenlager kostet pro Person \(42\) CHF je Nacht für fünf Nächte und \(36\) CHF für die Reise. Dazu kommen für die ganze Gruppe einmal \(380\) CHF für den Materialtransport.<br>(a) Schreib die Gesamtkosten für \(n\) Personen als Term. Welche Hauptoperation hat er?<br>(b) Jemand schreibt \(n \cdot (5 \cdot 42 + 36 + 380)\). Welche Situation beschreibt dieser Term?<br>(c) Um wie viel unterscheiden sich die beiden Beträge bei \(20\) Personen?',
     r'<p>(a) Pro Person sind es \(5 \cdot 42 + 36\), das gilt für jede der \(n\) Personen. Der Transport kommt einmal dazu:</p>\[ n \cdot (5 \cdot 42 + 36) + 380 \]<p>Die Hauptoperation ist die Addition.</p><p>(b) Die \(380\) steht in der Klammer und wird mit \(n\) multipliziert. Der Term beschreibt ein Lager, bei dem jede Person \(380\) CHF für den Transport bezahlt.</p><p>(c) Mit \(n = 20\):</p>\[ 20 \cdot 246 + 380 = 5300 \]\[ 20 \cdot 626 = 12\,520 \]<p>Der Unterschied beträgt \(7220\) CHF. Kontrolle: Der Transport ist \(19\)-mal zu viel gerechnet, \(19 \cdot 380 = 7220\) ✓</p>'),
   ]),
 ]),

 dict(nr='1.2', titel='Zahlen und zugehörige Grundoperationen', seite=T2, kompetenzen=[

  # ── 1.2-1 darstellen, klassieren, Eigenschaften ──────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2 + '#k1'), ('Kapitel 2', L2 + '#k2'), ('Kapitel 3', L2 + '#k3'), ('Kapitel 4', L2 + '#k4')],
    clips=[('Bruch, Dezimalzahl, Prozent', CL + 'g1-2-zahlformen'),
           ('Die kleinste Zahlenmenge finden', CL + 'g1-2-zahl-einordnen')],
    themenseite=[('Die vier Zahlenmengen', T2 + '#definition'), ('Drei Darstellungen', T2 + '#darstellungen'),
                 ('Betrag, Ordnung, Runden', T2 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/zahlen-grundoperationen.html#k1'), ('Anwendungen', 'lernpfade/zahlen-grundoperationen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1f', L2 + '#k1'), ('Aufgaben 2a bis 2f im Leitprogramm', L2 + '#k2')],
   automatisieren=[('Rechentrainer: Zahlenmengen und Umwandeln', WZ + 'rechentrainer.html#thema=mengen,umwandeln,periodisch'),
                   ('Zufallsübungen zu Kapitel 2', L2 + '#k2')],
   verknuepfen=[('Konverter für Bruch, Dezimalzahl, Prozent', T2 + '#anim-konverter'),
                ('Eine irrationale Zahl einschachteln', T4 + '#anim-einschachteln')],
   stufen=[
    (r'Ich kann Aussagen über Zahlen prüfen und mit ihren Eigenschaften begründen.',
     r'Wahr oder falsch? Begründe.<br>(1) \(-\sqrt{81}\) ist keine ganze Zahl, weil eine Wurzel darin steht.<br>(2) \(0.\overline{27}\) ist irrational, weil die Dezimalzahl nie aufhört.<br>(3) \(-8\) ist kleiner als \(5\), hat aber den grösseren Betrag.<br>(4) Der Betrag jeder reellen Zahl ist positiv.',
     r'<p>(1) Falsch. Es zählt der Wert: \(-\sqrt{81} = -9\) ist eine ganze Zahl.</p><p>(2) Falsch. Die Dezimalzahl hört zwar nicht auf, ist aber periodisch. Periodische Dezimalzahlen sind immer Brüche. Mit \(z = 0.\overline{27}\) ist \(100z - z = 27\), also</p>\[ z = \frac{27}{99} = \frac{3}{11} \]<p>Die Zahl ist rational.</p><p>(3) Wahr. \(-8\) liegt auf der Zahlengeraden links von \(5\), aber weiter weg von der Null: \(|-8| = 8 \gt 5 = |5|\).</p><p>(4) Falsch. Es gibt eine Ausnahme: \(|0| = 0\), und null ist nicht positiv. Richtig ist: Der Betrag ist nie negativ.</p>'),
    (r'Ich kann Zahlen als Bruch, Dezimalzahl und in Prozent schreiben, ordnen und klassieren.',
     r'Bei vier Lieferungen ist der Anteil defekter Teile verschieden notiert: A \(\dfrac{7}{80}\), B \(0.084\), C \(8.8\,\%\), D \(\dfrac{4}{45}\).<br>(a) Gib jeden Anteil als gekürzten Bruch, als Dezimalzahl und in Prozent an (Prozent wo nötig auf eine Dezimale gerundet).<br>(b) Ordne die Anteile, den kleinsten zuerst.<br>(c) Welche Dezimalzahl bricht nicht ab? In welcher kleinsten Zahlenmenge liegen die vier Zahlen?',
     r'<p>(a)</p>' + tabelle([['', 'Bruch', 'Dezimalzahl', 'Prozent'],
                              ['A', r'\(\frac{7}{80}\)', r'\(0.0875\)', r'\(\approx 8.8\,\%\)'],
                              ['B', r'\(\frac{21}{250}\)', r'\(0.084\)', r'\(8.4\,\%\)'],
                              ['C', r'\(\frac{11}{125}\)', r'\(0.088\)', r'\(8.8\,\%\)'],
                              ['D', r'\(\frac{4}{45}\)', r'\(0.0\overline{8}\)', r'\(\approx 8.9\,\%\)']])
     + r'<p>(b) Verglichen werden die genauen Dezimalzahlen. Gerundet hätten A und C denselben Prozentsatz.</p>\[ 0.084 \lt 0.0875 \lt 0.088 \lt 0.0\overline{8} \]<p>Die Reihenfolge ist B, A, C, D.</p><p>(c) Nur D bricht nicht ab, denn der gekürzte Nenner \(45 = 3 \cdot 3 \cdot 5\) enthält den Primfaktor \(3\). Alle vier Zahlen sind Brüche und keine ganzen Zahlen: Die kleinste Menge ist \(\mathbb{Q}\).</p>'),
    (r'Ich kann von einer gerundeten Zahl auf die möglichen genauen Werte schliessen.',
     r'Zwei Waagen wiegen dasselbe Paket mit der Masse \(m\). Waage A rundet auf eine Dezimale und zeigt \(2.4\;\text{kg}\). Waage B rundet auf zwei Dezimalen und zeigt \(2.35\;\text{kg}\).<br>(a) Welche Massen sind bei A möglich, welche bei B? Schreib mit \(\leq\) und \(\lt\).<br>(b) Können beide Anzeigen stimmen?<br>(c) Was bedeutet \(|m - 2.4|\), und wie gross ist dieser Wert bei Waage A höchstens? Gib das auch in Prozent der Anzeige an.',
     r'<p>(a) Ab \(5\) wird aufgerundet, darum gehört die untere Grenze dazu und die obere nicht. Für A und B gilt, in Kilogramm:</p>\[ 2.35 \leq m \lt 2.45 \]\[ 2.345 \leq m \lt 2.355 \]<p>(b) Ja. Beide Bedingungen sind erfüllt für \(2.35 \leq m \lt 2.355\), zum Beispiel für \(m = 2.352\).</p><p>(c) \(|m - 2.4|\) ist der Abstand zwischen der wahren Masse und der Anzeige von A. Am grössten ist er bei \(m = 2.35\):</p>\[ |2.35 - 2.4| = 0.05 \]\[ \frac{0.05}{2.4} = \frac{1}{48} \approx 2.1\,\% \]<p>Die Anzeige weicht höchstens um \(0.05\;\text{kg}\) ab, das sind rund \(2.1\,\%\).</p>'),
   ]),

  # ── 1.2-2 Zahlenmengen und Intervalle ────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 3', L2 + '#k3')],
    clips=[('Intervalle: Klammer und Zahlengerade', CL + 'g1-2-anim-intervalle'),
           ('Mengen aufzählen oder beschreiben', CL + 'g1-2-mengen-schreibweisen')],
    themenseite=[('Intervalle', T2 + '#typen'), ('Die vier Zahlenmengen', T2 + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/zahlen-grundoperationen.html#k2'), ('Anwendungen', 'lernpfade/zahlen-grundoperationen.html#anwendungen')],
   uebergang=[('Aufgaben 3b bis 3f im Leitprogramm', L2 + '#k3')],
   automatisieren=[('Notationstrainer: Intervalle und Mengen', WZ + 'notationstrainer.html'),
                   ('Zufallsübungen zu Kapitel 3', L2 + '#k3')],
   verknuepfen=[('Intervalle, drei Schreibweisen', T2 + '#anim-intervalle'),
                ('Lösungen einer Ungleichung', 'grundlagen/g2-1-grundlagen.html#anim-ungleichung')],
   stufen=[
    (r'Ich kann erklären, wodurch sich ähnlich geschriebene Zahlenmengen unterscheiden.',
     r'Vergleiche \(A = [-2;\, 3]\), \(B = \,]{-2};\, 3[\) und \(C = \{x \in \mathbb{Z} \mid -2 \leq x \leq 3\}\). Zu welchen dieser Mengen gehören \(-2\), \(0.5\) und \(3\)? Bei welcher Menge kannst du alle Elemente aufzählen? Tu es.',
     tabelle([['', r'\(A\)', r'\(B\)', r'\(C\)'], [r'\(-2\)', 'ja', 'nein', 'ja'], [r'\(0.5\)', 'ja', 'ja', 'nein'], [r'\(3\)', 'ja', 'nein', 'ja']])
     + r'<p>\(A\) und \(B\) unterscheiden sich nur in den beiden Grenzen: Bei \(A\) gehören sie dazu, bei \(B\) nicht. Beide enthalten unendlich viele Zahlen.</p><p>\(C\) enthält nur ganze Zahlen und lässt sich aufzählen:</p>\[ C = \{-2;\, -1;\, 0;\, 1;\, 2;\, 3\} \]'),
    (r'Ich kann ein Stück der Zahlengeraden als Intervall und als Menge schreiben und umgekehrt.',
     r'(a) Schreib die abgebildete Menge \(M\) als Intervall und in der Mengenschreibweise (feine Teilung: \(0.5\)).<br>(b) Zeichne \(N = \{x \in \mathbb{R} \mid x \gt -1\}\) auf einer Zahlengeraden und schreib \(N\) als Intervall.<br>(c) Welche Zahlen liegen in \(M\) und in \(N\)? Antworte mit einem Intervall.'
     + zahlengerade('Zahlengerade von −5 bis 3 mit einem markierten Stück. Die Klammer bei −4 öffnet sich nach links, die Klammer bei 1.5 ebenfalls',
                    -5, 3, [('M', [(-4, 1.5, ']]')])], 32, fein=0.5),
     r'<p>(a) Die Klammer bei \(-4\) öffnet sich vom markierten Stück weg, \(-4\) gehört nicht dazu. Die Klammer bei \(1.5\) öffnet sich zum Stück hin, \(1.5\) gehört dazu.</p>\[ M = \,]{-4};\, 1.5] \]\[ M = \{x \in \mathbb{R} \mid -4 \lt x \leq 1.5\} \]<p>(b) \(-1\) gehört nicht dazu, nach rechts gibt es kein Ende:</p>\[ N = \,]{-1};\, +\infty[ \]'
     + zahlengerade('Zahlengerade von −5 bis 3: markiert ab −1 bis über den rechten Rand hinaus, die Klammer bei −1 öffnet sich nach links',
                    -5, 3, [('N', [(-1, None, '] ')])], 32, fein=0.5)
     + r'<p>(c) Die Zahlen müssen grösser als \(-1\) und höchstens \(1.5\) sein: \(]{-1};\, 1.5]\).</p>'),
    (r'Ich kann Bedingungen aus dem Alltag mit Intervallen beschreiben und miteinander vergleichen.',
     r'Für einen Akku gelten folgende Annahmen: Laden darf man ihn bei mindestens \(0\) und höchstens \(45\) Grad Celsius. Benutzen darf man ihn, wenn die Temperatur über \(-20\) Grad liegt und höchstens \(60\) Grad beträgt.<br>(a) Schreib beide Bereiche als Intervall.<br>(b) Bei welchen Temperaturen darf man den Akku benutzen, aber nicht laden? Beschreibe sie mit Intervallen und auf einer Zahlengeraden.',
     r'<p>(a) Laden: \([0;\, 45]\). Benutzen: \(]{-20};\, 60]\).</p><p>(b) Vom Bereich «Benutzen» fällt der Bereich «Laden» weg. Links und rechts davon bleibt je ein Stück:</p>\[ ]{-20};\, 0[ \quad \text{und} \quad ]45;\, 60] \]'
     + zahlengerade('Drei Zahlengeraden von −30 bis 70: Laden von 0 bis 45 mit beiden Grenzen; Benutzen von −20 bis 60 ohne −20; benutzen, aber nicht laden: ein Stück zwischen −20 und 0 ohne beide Grenzen und ein Stück von 45 bis 60 ohne 45',
                    -30, 70, [('Laden', [(0, 45, '[]')]), ('Benutzen', [(-20, 60, ']]')]),
                              ('Benutzen, aber nicht laden', [(-20, 0, ']['), (45, 60, ']]')])], 2.8, text=10, fein=5)
     + r'<p>\(0\) und \(45\) gehören nicht dazu, denn dort darf man laden. Darum kehren sich an diesen Stellen die Klammern um.</p>'),
   ]),

  # ── 1.2-3 Grundoperationen ───────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 4', L2 + '#k4'), ('Kapitel 5', L2 + '#k5')],
    clips=[('Zahlenbrüche: Strich und Punkt', CL + 'g1-2-zahlenbrueche'),
           ('Vorzeichen als Pfeile', CL + 'g1-2-anim-vorzeichen-pfeile')],
    themenseite=[('Vorzeichen und Brüche', T2 + '#theorie'), ('Hierarchie der Operationen', T1 + '#hierarchie')]),
   lernpfad=[('Lernpfad', 'lernpfade/zahlen-grundoperationen.html#k3'), ('Anwendungen', 'lernpfade/zahlen-grundoperationen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4f', L2 + '#k4'), ('Aufgaben 5a bis 5f im Leitprogramm', L2 + '#k5')],
   automatisieren=[('Rechentrainer: Vorzeichen, Hierarchie, Brüche', WZ + 'rechentrainer.html#thema=vorzeichen,reihenfolge,brueche'),
                   ('Zufallsübungen zu Kapitel 5', L2 + '#k5')],
   verknuepfen=[('Plus und Minus als Pfeile', T2 + '#anim-vorzeichen-pfeile'),
                ('Vorzeichen bei Ungleichungen', 'grundlagen/g2-2a-lineare-gleichungen.html#anim-vorzeichenkipp')],
   stufen=[
    (r'Ich kann in einer Rechnung die verletzte Regel finden und benennen.',
     r'Beide Rechnungen sind falsch. Welche Regel wurde verletzt? Rechne richtig.<br>(1) \(-6 - 4 \cdot (-2) = -10 \cdot (-2) = 20\)<br>(2) \(-\dfrac{2}{3} - \left(-\dfrac{1}{6}\right) = -\dfrac{4}{6} - \dfrac{1}{6} = -\dfrac{5}{6}\)',
     r'<p>(1) Punkt vor Strich: Zuerst wird \(4 \cdot (-2)\) gerechnet, nicht \(-6 - 4\).</p>\[ -6 - 4 \cdot (-2) = -6 - (-8) \]\[ = -6 + 8 = 2 \]<p>(2) Eine negative Zahl wird subtrahiert, das gibt plus:</p>\[ -\frac{2}{3} - \left(-\frac{1}{6}\right) = -\frac{4}{6} + \frac{1}{6} \]\[ = -\frac{3}{6} = -\frac{1}{2} \]'),
    (r'Ich kann mit negativen Zahlen, Dezimalzahlen und Brüchen in der richtigen Reihenfolge rechnen.',
     r'Berechne ohne Taschenrechner.<br>(a) \(-18 : (-3) - 4 \cdot (5 - 7)\)<br>(b) \(1.5 - 2.4 : 0.8\)<br>(c) \(\left(\dfrac{1}{2} - \dfrac{5}{6}\right) \cdot \left(-\dfrac{9}{4}\right)\)',
     r'<p>(a) Klammer, dann Punkt, dann Strich:</p>\[ -18 : (-3) - 4 \cdot (-2) \]\[ = 6 - (-8) = 14 \]<p>(b) Zuerst dividieren, \(2.4 : 0.8 = 24 : 8 = 3\):</p>\[ 1.5 - 3 = -1.5 \]<p>(c) Zuerst die Klammer auf den Hauptnenner bringen:</p>\[ \frac{3}{6} - \frac{5}{6} = -\frac{2}{6} = -\frac{1}{3} \]\[ -\frac{1}{3} \cdot \left(-\frac{9}{4}\right) = \frac{9}{12} = \frac{3}{4} \]'),
    (r'Ich kann eine Situation mit Brüchen als eine Rechnung schreiben und rückwärts auf das Ganze schliessen.',
     r'Ein Wassertank ist zu \(\dfrac{3}{4}\) voll. Davon werden \(\dfrac{2}{5}\) verbraucht. Danach füllt man Wasser nach, genau ein Viertel des ganzen Tanks.<br>(a) Welcher Bruchteil des Tanks ist jetzt voll? Schreib die Rechnung als einen einzigen Term.<br>(b) Bis der Tank voll ist, fehlen noch \(1200\) Liter. Wie viel fasst er?',
     r'<p>(a) <strong>Ansatz:</strong> Verbraucht werden \(\frac{2}{5}\) von \(\frac{3}{4}\), also ein Produkt.</p>\[ \frac{3}{4} - \frac{2}{5} \cdot \frac{3}{4} + \frac{1}{4} \]\[ = \frac{3}{4} - \frac{3}{10} + \frac{1}{4} \]\[ = \frac{15}{20} - \frac{6}{20} + \frac{5}{20} = \frac{14}{20} = \frac{7}{10} \]<p>(b) Es fehlen \(1 - \frac{7}{10} = \frac{3}{10}\) des Tanks. Das sind \(1200\) Liter. Ein Zehntel ist also \(1200 : 3 = 400\) Liter.</p>\[ 10 \cdot 400 = 4000 \]<p>Der Tank fasst \(4000\) Liter. Kontrolle: \(\frac{7}{10}\) davon sind \(2800\) Liter, und \(2800 + 1200 = 4000\) ✓</p>'),
   ]),
 ]),

 dict(nr='1.3', titel='Grundoperationen mit algebraischen Termen', seite=T3, kompetenzen=[

  # ── 1.3-1 Terme umformen ─────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Ausmultiplizieren als Fläche', P1 + '4'), ('Binomische Formeln als Flächen', P1 + '5'), ('Bruchterme addieren', P1 + '9')],
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2'), ('Kapitel 4', L3 + '#k4'), ('Kapitel 5', L3 + '#k5')],
    clips=[('Verschachtelte Klammern', CL + 'g1-3-klammern-verschachtelt'),
           ('Bruchterme: Strich und Punkt', CL + 'g1-3-bruchterme-strich-punkt')],
    themenseite=[('Klammern auflösen', T3 + '#klammern'), ('Binomische Formeln', T3 + '#binomi'), ('Bruchterme', T3 + '#bruchterme')]),
   lernpfad=[('Lernpfad', 'lernpfade/algebraische-terme.html#k1'), ('Anwendungen', 'lernpfade/algebraische-terme.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2f', L3 + '#k2'), ('Aufgaben 5a bis 5e im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Termtrainer: Klammern und Binome', WZ + 'termtrainer.html#thema=zusammenfassen,klammern,ausmultiplizieren,binome'),
                   ('Strategietrainer: Bruchterme', WZ + 'strategietrainer.html#bereich=bruchterm')],
   verknuepfen=[('Binomische Formeln als Flächen', T3 + '#anim-binome-geometrisch'),
                ('Quadratische Ergänzung im Bild', 'grundlagen/g2-2b-quadratische-gleichungen.html#anim-flaechenmodell')],
   stufen=[
    (r'Ich kann Fehler in einer Umformung finden und erklären.',
     r'Jemand rechnet:<br>\((x - 4)^2 - 2(x - 5)\)<br>\(= x^2 - 16 - 2x - 10\)<br>\(= x^2 - 2x - 26\)<br>Zeige mit \(x = 1\), dass etwas nicht stimmt. Finde beide Fehler, erkläre sie und rechne richtig.',
     r'<p>Mit \(x = 1\) hat der erste Term den Wert \((-3)^2 - 2 \cdot (-4) = 9 + 8 = 17\), der letzte den Wert \(1 - 2 - 26 = -27\).</p><p>Fehler 1: \((x - 4)^2\) ist nicht \(x^2 - 16\). Das doppelte Produkt \(-8x\) fehlt, und \(4^2\) wird addiert.</p><p>Fehler 2: Der Faktor \(-2\) gilt für beide Glieder, \(-2 \cdot (-5) = +10\).</p><p>Richtig:</p>\[ x^2 - 8x + 16 - 2x + 10 \]\[ = x^2 - 10x + 26 \]<p>Kontrolle mit \(x = 1\): \(1 - 10 + 26 = 17\) ✓</p>'),
    (r'Ich kann Terme mit Klammern und Bruchterme vereinfachen.',
     r'Vereinfache so weit wie möglich. Gib bei (b) auch die Definitionsmenge an.<br>(a) \((3x - 2)(x + 4) - 3x(x - 1)\)<br>(b) \(\dfrac{5}{x + 3} - \dfrac{2}{x}\)',
     r'<p>(a) Jedes Glied mit jedem multiplizieren, dann zusammenfassen:</p>\[ 3x^2 + 12x - 2x - 8 - 3x^2 + 3x \]\[ = 13x - 8 \]<p>(b) \(D = \mathbb{R} \setminus \{-3;\, 0\}\), der Hauptnenner ist \(x(x + 3)\).</p>\[ \frac{5x - 2(x + 3)}{x(x + 3)} \]\[ = \frac{5x - 2x - 6}{x(x + 3)} \]\[ = \frac{3x - 6}{x(x + 3)} \]<p>Der Zähler ist \(3(x - 2)\). Er hat keinen Faktor mit dem Nenner gemeinsam, es lässt sich nichts kürzen.</p>'),
    (r'Ich kann eine Behauptung über alle Zahlen mit einem Term beweisen.',
     r'Zahlentrick: Denk dir eine Zahl, aber nicht null. Addiere \(5\) und quadriere das Ergebnis. Subtrahiere das Quadrat der gedachten Zahl, dann noch \(25\). Teile durch die gedachte Zahl.<br>(a) Probiere es mit \(2\) aus und beweise, dass immer dasselbe Ergebnis herauskommt.<br>(b) Ersetze die Zahlen \(5\) und \(25\) so, dass immer \(14\) herauskommt.',
     r'<p>(a) Mit \(2\): \(7^2 = 49\), dann \(49 - 4 - 25 = 20\), dann \(20 : 2 = 10\).</p><p><strong>Ansatz:</strong> Die gedachte Zahl heisst \(x\).</p>\[ \frac{(x + 5)^2 - x^2 - 25}{x} \]\[ = \frac{x^2 + 10x + 25 - x^2 - 25}{x} \]\[ = \frac{10x}{x} = 10 \]<p>Das gilt für jede Zahl \(x \neq 0\).</p><p>(b) Übrig bleibt immer das Doppelte der addierten Zahl. Für \(14\) addiert man \(7\) statt \(5\) und subtrahiert am Schluss \(7^2 = 49\) statt \(25\):</p>\[ \frac{x^2 + 14x + 49 - x^2 - 49}{x} = 14 \]'),
   ]),

  # ── 1.3-2 Faktorisieren ──────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Aus der Summe wird ein Produkt', P1 + '6')],
    leitprogramm=[('Kapitel 3', L3 + '#k3')],
    clips=[('Faktorisieren: die Reihenfolge', CL + 'g1-3-faktorisieren-strategie'),
           ('Der Zweiklammersatz', CL + 'g1-3-zweiklammersatz')],
    themenseite=[('Faktorisieren', T3 + '#faktorisieren')]),
   lernpfad=[('Lernpfad', 'lernpfade/algebraische-terme.html#k2'), ('Anwendungen', 'lernpfade/algebraische-terme.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3f im Leitprogramm', L3 + '#k3')],
   automatisieren=[('Termtrainer: Ausklammern und Faktorisieren', WZ + 'termtrainer.html#thema=ausklammern,faktorisieren'),
                   ('Strategietrainer: Faktorisieren', WZ + 'strategietrainer.html#bereich=fakt')],
   verknuepfen=[('Teilerpaare durchprobieren', T3 + '#anim-teilerpaare'),
                ('Eine Parabel, drei Schreibweisen', 'grundlagen/g3-3-quadratische-funktionen.html#anim-darstellungen')],
   stufen=[
    (r'Ich kann erkennen, ob ein Term vollständig faktorisiert ist.',
     r'Welche Terme sind vollständig faktorisiert? Begründe und faktorisiere die übrigen fertig.<br>(1) \(3(x^2 - 25)\)<br>(2) \(x(x - 4) + 3\)<br>(3) \(4x(2x + 6)\)<br>(4) \((x + 2)(x^2 + 4)\)',
     r'<p>(1) Noch nicht: In der Klammer steht eine Differenz zweier Quadrate.</p>\[ 3(x + 5)(x - 5) \]<p>(2) Noch nicht: Zuletzt wird addiert, der Term ist eine Summe und kein Produkt. Zuerst ausmultiplizieren, dann der Zweiklammersatz:</p>\[ x^2 - 4x + 3 = (x - 1)(x - 3) \]<p>(3) Noch nicht: In \(2x + 6\) steckt der gemeinsame Faktor \(2\).</p>\[ 4x \cdot 2(x + 3) = 8x(x + 3) \]<p>(4) Fertig: \(x + 2\) zerfällt nicht weiter, und eine Summe zweier Quadrate wie \(x^2 + 4\) lässt sich mit reellen Zahlen nicht zerlegen.</p>'),
    (r'Ich kann das passende Verfahren wählen und vollständig faktorisieren.',
     r'Faktorisiere vollständig.<br>(a) \(18x^2 - 12x\)<br>(b) \(4x^2 - 36x + 81\)<br>(c) \(x^2 + 5x - 24\)<br>(d) \(3x^3 - 48x\)',
     r'<p>(a) Den grössten gemeinsamen Faktor ausklammern:</p>\[ 6x(3x - 2) \]<p>(b) Zweite binomische Formel, denn \(2 \cdot 2x \cdot 9 = 36x\):</p>\[ (2x - 9)^2 \]<p>(c) Zweiklammersatz mit Summe \(5\) und Produkt \(-24\), das sind \(8\) und \(-3\):</p>\[ (x + 8)(x - 3) \]<p>(d) Zuerst ausklammern, dann die dritte binomische Formel:</p>\[ 3x(x^2 - 16) = 3x(x + 4)(x - 4) \]'),
    (r'Ich kann den Zweiklammersatz rückwärts denken und alle Möglichkeiten finden.',
     r'Für welche ganzen Zahlen \(p\) lässt sich \(x^2 + px + 18\) als \((x + r)(x + s)\) mit ganzen Zahlen \(r\) und \(s\) schreiben? Finde alle, erkläre, warum es keine weiteren gibt, und gib die Zerlegung für das kleinste \(p\) an.',
     r'<p><strong>Ansatz:</strong> Es muss \(r \cdot s = 18\) und \(r + s = p\) sein. Man geht alle Teilerpaare von \(18\) durch.</p>'
     + tabelle([[r'\(r\) und \(s\)', r'\(p = r + s\)'], [r'\(1\) und \(18\)', r'\(19\)'], [r'\(2\) und \(9\)', r'\(11\)'], [r'\(3\) und \(6\)', r'\(9\)'],
                [r'\(-1\) und \(-18\)', r'\(-19\)'], [r'\(-2\) und \(-9\)', r'\(-11\)'], [r'\(-3\) und \(-6\)', r'\(-9\)']])
     + r'<p>Das Produkt ist positiv, darum haben \(r\) und \(s\) dasselbe Vorzeichen. Weitere Teilerpaare hat \(18\) nicht. Es gibt also genau sechs Werte: \(-19\), \(-11\), \(-9\), \(9\), \(11\) und \(19\).</p><p>Zum kleinsten Wert \(p = -19\) gehört:</p>\[ x^2 - 19x + 18 = (x - 1)(x - 18) \]'),
   ]),
 ]),

 dict(nr='1.4', titel='Zehnerpotenzen und Quadratwurzeln', seite=T4, kompetenzen=[

  # ── 1.4-1 Wurzel- und Potenzgesetze ──────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Gleiche Basis: Faktoren zählen', PP + '2'), ('Zehnerpotenzen', PP + '6'), ('Teilweise radizieren', PP + '9')],
    leitprogramm=[('Kapitel 1', L4 + '#k1'), ('Kapitel 2', L4 + '#k2'), ('Kapitel 3', L4 + '#k3'), ('Kapitel 4', L4 + '#k4')],
    clips=[('Die fünf Potenzgesetze', CL + 'g1-4-potenzgesetze'),
           ('Die Quadratwurzel als Umkehrung', CL + 'g1-4-wurzel-umkehrung')],
    themenseite=[('Potenzgesetze', T4 + '#potenzgesetze'), ('Quadratwurzeln', T4 + '#wurzeln'),
                 ('Wissenschaftliche Notation', T4 + '#wissenschaftlich')]),
   lernpfad=[('Lernpfad', 'lernpfade/zehnerpotenzen-quadratwurzeln.html#k1'), ('Anwendungen', 'lernpfade/zehnerpotenzen-quadratwurzeln.html#anwendungen')],
   uebergang=[('Aufgaben 2a bis 2f', L4 + '#k2'), ('Aufgaben 4a bis 4f im Leitprogramm', L4 + '#k4')],
   automatisieren=[('Gesetzetrainer: Potenzen und Wurzeln', WZ + 'gesetzetrainer.html#bereich=potenzen,wurzeln'),
                   ('Zehnerpotenztrainer: Notation', WZ + 'zehnerpotenztrainer.html#thema=notation')],
   verknuepfen=[('Faktor-Kacheln', T4 + '#anim-faktor-kacheln'),
                ('Wurzeln beim Satz des Pythagoras', 'grundlagen/g5-1-grundlagen.html#anim-pythagoras')],
   stufen=[
    (r'Ich kann entscheiden, welches Gesetz gilt und welches nur erfunden ist.',
     r'Eine der vier Umformungen stimmt. Welche? Erkläre bei den anderen den Fehler und schreib das richtige Ergebnis auf.<br>(1) \(5^2 \cdot 5^3 = 25^5\)<br>(2) \(\sqrt{49} + \sqrt{16} = \sqrt{65}\)<br>(3) \((2x^4)^3 = 8x^{12}\)<br>(4) \(9^{-2} = -81\)',
     r'<p>(3) stimmt: Die Potenz gilt für jeden Faktor, \(2^3 = 8\) und \((x^4)^3 = x^{12}\).</p><p>(1) Die Basis bleibt, nur die Exponenten werden addiert: \(5^2 \cdot 5^3 = 5^5 = 3125\).</p><p>(2) Für Summen gibt es kein Wurzelgesetz. Richtig ist \(7 + 4 = 11\). Die Zahl \(\sqrt{65}\) ist kleiner als \(\sqrt{81} = 9\), also sicher nicht \(11\).</p><p>(4) Ein negativer Exponent bedeutet den Kehrwert, nicht ein negatives Ergebnis:</p>\[ 9^{-2} = \frac{1}{9^2} = \frac{1}{81} \]'),
    (r'Ich kann mit den Gesetzen Terme vereinfachen und von Hand rechnen.',
     r'Rechne ohne Taschenrechner.<br>(a) Vereinfache \(\dfrac{(3a^2)^3}{9a^4}\) für \(a \neq 0\).<br>(b) Berechne \(\sqrt{6} \cdot \sqrt{24}\).<br>(c) Zieh teilweise die Wurzel: \(\sqrt{175}\).<br>(d) Schreib \((8 \cdot 10^{-4}) \cdot (5 \cdot 10^{9})\) in wissenschaftlicher Notation.',
     r'<p>(a) Zuerst den Zähler potenzieren, dann dividieren:</p>\[ \frac{27a^6}{9a^4} = 3a^2 \]<p>(b) Unter eine Wurzel bringen:</p>\[ \sqrt{6 \cdot 24} = \sqrt{144} = 12 \]<p>(c) Die grösste Quadratzahl, die \(175\) teilt, ist \(25\):</p>\[ \sqrt{25 \cdot 7} = 5\sqrt{7} \]<p>(d) Zahlen und Zehnerpotenzen getrennt multiplizieren, dann normieren:</p>\[ 40 \cdot 10^{-4 + 9} = 40 \cdot 10^5 \]\[ = 4 \cdot 10^6 \]'),
    (r'Ich kann Potenz- und Wurzelgesetze in einer technischen Situation verbinden.',
     r'Ein quadratischer Bildsensor ist \(2 \cdot 10^{-2}\;\text{m}\) breit. Lückenlos darauf liegen \(10^8\) gleich grosse quadratische Pixel. Rechne ohne Taschenrechner.<br>(a) Wie gross ist die Fläche eines Pixels in \(\text{m}^2\)?<br>(b) Wie lang ist die Seite eines Pixels in Mikrometern (\(1\;\mu\text{m} = 10^{-6}\;\text{m}\))?<br>(c) Ein anderer Sensor derselben Grösse hat doppelt so viele Pixel. Mit welchem Faktor wird die Pixelseite kleiner?',
     r'<p>(a) <strong>Ansatz:</strong> Fläche des Sensors durch die Anzahl Pixel.</p>\[ (2 \cdot 10^{-2})^2 = 4 \cdot 10^{-4} \]\[ \frac{4 \cdot 10^{-4}}{10^8} = 4 \cdot 10^{-12} \]<p>Ein Pixel hat die Fläche \(4 \cdot 10^{-12}\;\text{m}^2\).</p><p>(b) Die Seite ist die Wurzel aus der Fläche. Es gilt \((10^{-6})^2 = 10^{-12}\), also:</p>\[ \sqrt{4 \cdot 10^{-12}} = \sqrt{4} \cdot \sqrt{10^{-12}} \]\[ = 2 \cdot 10^{-6} \]<p>Die Seite misst \(2\;\mu\text{m}\).</p><p>(c) Jedes Pixel hat nur noch die halbe Fläche \(A\):</p>\[ \sqrt{\frac{A}{2}} = \frac{\sqrt{A}}{\sqrt{2}} \]<p>Die Seite wird durch \(\sqrt{2} \approx 1.41\) geteilt, nicht durch \(2\).</p>'),
   ]),

  # ── 1.4-2 Hierarchie ─────────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Klammern, Potenz, Punkt, Strich', P1 + '2')],
    leitprogramm=[('Kapitel 5', L4 + '#k5')],
    clips=[('Potenz und Wurzel am Rechner', CL + 'g1-4-ti30x-potenzen-wurzeln'),
           ('Stufe um Stufe rechnen', CL + 'g1-1-anim-auswertung')],
    themenseite=[('Hierarchie mit Potenzen und Wurzeln', T4 + '#hierarchie')]),
   lernpfad=[('Lernpfad', 'lernpfade/zehnerpotenzen-quadratwurzeln.html#k2'), ('Anwendungen', 'lernpfade/zehnerpotenzen-quadratwurzeln.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5f im Leitprogramm', L4 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L4 + '#k5'),
                   ('Rechentrainer: Hierarchie und Vorzeichen', WZ + 'rechentrainer.html#thema=reihenfolge,vorzeichen')],
   verknuepfen=[('Auswertung Schritt für Schritt', T1 + '#anim-auswertung'),
                ('Woher die Formel der Standardabweichung kommt', 'simulationen/standardabweichung.html')],
   stufen=[
    (r'Ich kann die Reihenfolge der Rechenschritte angeben und begründen.',
     r'Beschreibe zuerst in Worten, in welcher Reihenfolge du \(40 - 2 \cdot \sqrt{7^2 - 24} : 10\) rechnest, und berechne dann den Wert. Dario beginnt so: \(\sqrt{7^2 - 24} = 7 - \sqrt{24}\). Was ist daran falsch?',
     r'<p>Das Wurzelzeichen wirkt wie eine Klammer: Zuerst kommt alles darunter, und dort die Potenz vor der Subtraktion. Dann die Wurzel, dann mal und geteilt von links nach rechts, zuletzt die Subtraktion.</p>\[ 40 - 2 \cdot \sqrt{49 - 24} : 10 \]\[ = 40 - 2 \cdot 5 : 10 \]\[ = 40 - 10 : 10 \]\[ = 40 - 1 = 39 \]<p>Dario zieht die Wurzel aus jedem Glied der Differenz einzeln. Das geht nur bei Faktoren. Richtig ist \(\sqrt{25} = 5\), sein Ausdruck ergibt aber nur rund \(2.1\).</p>'),
    (r'Ich kann Terme mit Potenzen, Wurzeln und Klammern Schritt für Schritt berechnen.',
     r'Berechne.<br>(a) \(50 - 3 \cdot (2 - 5)^2\)<br>(b) \(-6^2 + 2 \cdot \sqrt{10^2 - 6^2}\)<br>(c) \((4 \cdot \sqrt{9} - 2^3)^2 : 8\)',
     r'<p>(a) Klammer, Potenz, Punkt, Strich:</p>\[ 50 - 3 \cdot (-3)^2 = 50 - 3 \cdot 9 \]\[ = 50 - 27 = 23 \]<p>(b) Bei \(-6^2\) gehört das Minus nicht zur Basis:</p>\[ -36 + 2 \cdot \sqrt{100 - 36} \]\[ = -36 + 2 \cdot 8 = -20 \]<p>(c) Zuerst die Klammer, darin Wurzel und Potenz vor Mal und Minus:</p>\[ (4 \cdot 3 - 8)^2 : 8 = 4^2 : 8 \]\[ = 16 : 8 = 2 \]'),
    (r'Ich kann eine Formel mit Bruchstrich und Wurzel so in eine Zeile schreiben, dass die Reihenfolge stimmt.',
     r'Tim will \(\dfrac{\sqrt{a^2 + b^2}}{2 \cdot c}\) für \(a = -8\), \(b = 15\) und \(c = 17\) berechnen. In seinen Rechner gibt er eine Zeile ein: \(\sqrt{-8^2 + 15^2} : 2 \cdot 17\). Der Rechner hält sich an die Hierarchie.<br>(a) Welchen Wert hat der Bruch wirklich?<br>(b) Was berechnet der Rechner stattdessen? Erkläre beide Fehler.<br>(c) Schreib die Zeile mit den nötigen Klammern.',
     r'<p>(a) Zähler und Nenner je für sich:</p>\[ \frac{\sqrt{64 + 225}}{2 \cdot 17} = \frac{17}{34} = 0.5 \]<p>(b) Fehler 1: Ohne Klammer ist \(-8^2 = -64\). Unter der Wurzel steht dann \(-64 + 225 = 161\) statt \(289\).</p><p>Fehler 2: Geteilt und mal stehen auf derselben Stufe. Es wird von links nach rechts gerechnet, also durch \(2\) geteilt und danach mit \(17\) multipliziert:</p>\[ \sqrt{161} : 2 \cdot 17 \approx 107.9 \]<p>(c) Die negative Zahl und der ganze Nenner brauchen Klammern:</p>\[ \sqrt{(-8)^2 + 15^2} : (2 \cdot 17) \]'),
   ]),
 ]),
]
