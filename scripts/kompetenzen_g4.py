"""Kompetenzmatrix, Grundlagenfach, Lerngebiet 4 Datenanalyse. Regeln: scripts/kompetenzen_daten.py.

Alle Datenreihen sind erfunden. Quartile als Median der Hälften (bei ungeradem n ohne Median), Standardabweichung
mit n - 1, wie auf der Themenseite 4.3."""
import math

from kompetenzen_bild import ACHSE, GITTER, KURVE, PUNKT, figur, kreis, schrift, strecke, tabelle, vieleck, zahl

CL, WZ, SI = 'clips.html#clip-', 'werkzeuge/', 'simulationen/'
T0 = 'grundlagen/g4-0-praxisbeispiel-bm2-klasse.html'
T1, L1 = 'grundlagen/g4-1-grundlagen.html', 'leitprogramme/datenanalyse-grundlagen.html'
T2, L2 = 'grundlagen/g4-2-diagramme.html', 'leitprogramme/diagramme.html'
T3, L3 = 'grundlagen/g4-3-masszahlen.html', 'leitprogramme/masszahlen.html'
HELL, ORANGE_HELL = '#cfdef0', '#f3dcc3'
FEIN = 'font-weight="400"'


def reihe(text, trenn=';'):
    """'3 5 2' wird zu einzelnen Formeln, damit die Liste am Handy umbrechen kann."""
    w = text.split()
    return ' '.join(rf'\({x}{trenn}\)' if i < len(w) - 1 else rf'\({x}\)' for i, x in enumerate(w))


def code(text):
    return f'<code>{text}</code>'.replace('$', '&#36;')      # Zellbezug B$2, kein Formelzeichen


# ── Diagramme (massstäblich, Achsen dürfen bei einem beliebigen Wert beginnen) ──────────────

class Feld:
    """Zeichenfläche mit Achsen: X(), Y() rechnen Werte in Pixel um, teile sammelt das SVG."""

    def __init__(self, fenster, breite=284, hoehe=196, links=36, unten=36, oben=18, rechts=12):
        self.x0, self.x1, self.y0, self.y1 = fenster
        self.b, self.h = breite, hoehe
        self.l, self.u, self.o, self.r = links, hoehe - unten, oben, breite - rechts
        self.teile = []

    def X(self, x):
        return self.l + (x - self.x0) / (self.x1 - self.x0) * (self.r - self.l)

    def Y(self, y):
        return self.u - (y - self.y0) / (self.y1 - self.y0) * (self.u - self.o)

    def achsen(self, xtitel, ytitel, xs=(), ys=(), xtext=None, ytext=None, xgitter=False):
        """xs, ys: Gitterstellen; xtext, ytext: die davon beschrifteten (ohne Angabe alle)."""
        t = self.teile
        t += [strecke(self.l, self.Y(y), self.r, self.Y(y), GITTER, 1) for y in ys]
        if xgitter:
            t += [strecke(self.X(x), self.u, self.X(x), self.o, GITTER, 1) for x in xs]
        t += [schrift(self.l - 5, self.Y(y) + 3.5, zahl(y), groesse=10, anker='end', stil=FEIN) for y in (ys if ytext is None else ytext)]
        for x in xs if xtext is None else xtext:
            t += [strecke(self.X(x), self.u, self.X(x), self.u + 4, ACHSE, 1), schrift(self.X(x), self.u + 15, zahl(x), groesse=10, stil=FEIN)]
        t.append(schrift((self.l + self.r) / 2, self.h - 5, xtitel, groesse=11))
        t.append(schrift(4, 10, ytitel, groesse=11, anker='start'))
        return self

    def rahmen(self):
        self.teile += [strecke(self.l, self.u, self.r, self.u, ACHSE, 1.3), strecke(self.l, self.u, self.l, self.o, ACHSE, 1.3)]
        return self

    def saeule(self, von, bis, hoehe, fuellung=HELL):
        if hoehe:
            a, b, y, n = self.X(von), self.X(bis), self.Y(hoehe), self.Y(0)
            self.teile.append(vieleck([(a, n), (a, y), (b, y), (b, n)], KURVE, 1.4, fuellung))

    def bild(self, alt):
        return figur(alt, self.b, self.h, *self.teile)


def histogramm(alt, start, breite, hoehen, xtitel, ymax, yschritt, ytitel='Anzahl'):
    f = Feld((start, start + breite * len(hoehen), 0, ymax))
    grenzen = [start + breite * i for i in range(len(hoehen) + 1)]
    f.achsen(xtitel, ytitel, grenzen, range(0, ymax + 1, yschritt))
    for g, h in zip(grenzen, hoehen):
        f.saeule(g, g + breite, h)
    return f.rahmen().bild(alt)


def balken(alt, daten, xtitel, ymax, yschritt, ytitel='Anzahl'):
    n = len(daten)
    f = Feld((0, n, 0, ymax))
    f.achsen(xtitel, ytitel, (), range(0, ymax + 1, yschritt))
    for i, (name, h) in enumerate(daten):
        f.saeule(i + 0.2, i + 0.8, h)
        f.teile += [schrift(f.X(i + 0.5), f.Y(h) - 4, str(h), KURVE, 11), schrift(f.X(i + 0.5), f.u + 14, name, groesse=10, stil=FEIN)]
    return f.rahmen().bild(alt)


def boxplot(alt, kennzahlen, von, bis, schritt, titel, punkte=()):
    """Boxplot über einer Zahlenachse; punkte: Einzelwerte als Punktdiagramm darüber (gleiche Werte gestapelt)."""
    oben = 14 + 10 * max((list(punkte).count(p) for p in punkte), default=0)
    f = Feld((von, bis, 0, 1), hoehe=oben + 78, links=14, rechts=14, unten=36, oben=oben)
    xs = [von + schritt * i for i in range(round((bis - von) / schritt) + 1)]
    y, d = oben + 18, 11
    f.teile += [strecke(f.X(x), oben, f.X(x), f.u, GITTER, 1) for x in xs]
    a, q1, m, q3, e = (f.X(k) for k in kennzahlen)
    f.teile += [strecke(a, y, q1, y), strecke(q3, y, e, y), strecke(a, y - 6, a, y + 6), strecke(e, y - 6, e, y + 6),
                vieleck([(q1, y - d), (q3, y - d), (q3, y + d), (q1, y + d)], KURVE, 2, HELL), strecke(m, y - d, m, y + d, PUNKT, 3)]
    for w in sorted(set(punkte)):
        f.teile += [kreis(f.X(w), oben - 6 - 10 * i, 3.8, PUNKT, 1, PUNKT) for i in range(list(punkte).count(w))]
    f.teile.append(strecke(f.l - 6, f.u, f.r + 6, f.u, ACHSE, 1.3))
    for x in xs:
        f.teile += [strecke(f.X(x), f.u, f.X(x), f.u + 4, ACHSE, 1), schrift(f.X(x), f.u + 15, zahl(x), groesse=10, stil=FEIN)]
    f.teile.append(schrift(f.b / 2, f.h - 5, titel, groesse=11))
    return f.bild(alt)


def kuchen(alt, sektoren):
    """sektoren: (Name, Winkel in Grad), im Uhrzeigersinn ab 12 Uhr."""
    mx, my, r, t, a = 142, 108, 98, [], 0
    for (name, w), farbe in zip(sektoren, [HELL, ORANGE_HELL, '#dcebdd', '#ece4f2']):
        p, q = math.radians(a), math.radians(a + w)
        t.append(f'<path d="M{mx} {my}L{mx + r * math.sin(p):.1f} {my - r * math.cos(p):.1f}A{r} {r} 0 {int(w > 180)} 1 '
                 f'{mx + r * math.sin(q):.1f} {my - r * math.cos(q):.1f}Z" fill="{farbe}" stroke="{ACHSE}" stroke-width="1.3"/>')
        m = math.radians(a + w / 2)
        ab = (0.52 if len(name) > 6 else 0.64) * r      # lange Namen weiter innen, sonst ragen sie über den Rand
        x, y = mx + ab * math.sin(m), my - ab * math.cos(m)
        t += [schrift(x, y - 2, name, groesse=10.5), schrift(x, y + 12, f'{w}°', groesse=11, stil=FEIN)]
        a += w
    return figur(alt, 284, 216, *t)


def formen(alt, *bilder):
    """Drei kleine Histogramme nebeneinander, nur die Form zählt."""
    t = []
    for k, (name, hoehen) in enumerate(bilder):
        x0, breite, u = 14 + 92 * k, 78, 96
        b = breite / len(hoehen)
        for i, h in enumerate(hoehen):
            t.append(vieleck([(x0 + i * b, u), (x0 + i * b, u - 7.6 * h), (x0 + (i + 1) * b, u - 7.6 * h), (x0 + (i + 1) * b, u)], KURVE, 1.2, HELL))
        t += [strecke(x0 - 3, u, x0 + breite + 3, u, ACHSE, 1.3), schrift(x0 + breite / 2, u + 14, 'Merkmal', groesse=10, stil=FEIN),
              schrift(x0 + breite / 2, u + 32, name, groesse=13)]
    t.append(schrift(4, 11, 'Anzahl', groesse=10, anker='start', stil=FEIN))
    return figur(alt, 284, 134, *t)


MIETEN = [(2, 2200), (4, 2100), (6, 2100), (8, 1900), (10, 1800), (12, 1900), (16, 1600), (18, 1500), (16, 2200)]


def mieten():
    f = Feld((0, 20, 1400, 2400), hoehe=214, links=38)
    f.achsen('Gehzeit zum Bahnhof [min]', 'Miete [CHF]', range(0, 21, 2), range(1400, 2401, 100), range(0, 21, 4), range(1400, 2401, 200), True)
    f.rahmen()
    f.teile += [kreis(f.X(x), f.Y(y), 4, PUNKT, 1, PUNKT) for x, y in MIETEN]
    return f.bild('Streudiagramm mit neun Punkten: acht bilden eine fallende Wolke, der Punkt (16 | 2200) liegt weit darüber')


MIT, OHNE = [(1, 26), (2, 28), (3, 32), (4, 34)], [(5, 10), (6, 12), (7, 16), (8, 18)]


def gruppen():
    f = Feld((0, 9, 0, 40), hoehe=206)
    f.achsen('Übungszeit [h]', 'Punkte', range(10), range(0, 41, 2), None, range(0, 41, 10), True)
    f.rahmen()
    f.teile += [kreis(f.X(x), f.Y(y), 4.2, KURVE, 1, KURVE) for x, y in MIT]
    f.teile += [vieleck([(f.X(x) + i, f.Y(y) + j) for i, j in ((-4, -4), (4, -4), (4, 4), (-4, 4))], PUNKT, 1.8, '#fff') for x, y in OHNE]
    f.teile += [schrift(f.X(4) + 9, f.Y(34) + 4, 'mit Vorkurs', KURVE, 11, 'start'), schrift(f.X(5) - 8, f.Y(10) + 4, 'ohne Vorkurs', PUNKT, 11, 'end')]
    return f.bild('Streudiagramm: Übungszeit und Punkte von acht Personen. Mit Vorkurs: (1 | 26), (2 | 28), (3 | 32), (4 | 34). '
                  'Ohne Vorkurs: (5 | 10), (6 | 12), (7 | 16), (8 | 18)')


TEIL = [
 dict(nr='4.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 4.1-1 Grundbegriffe erklären ─────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 2', L1 + '#k2')],
    clips=[('Grundgesamtheit und Stichprobe', CL + 'g4-1-grundgesamtheit-stichprobe'),
           ('Eine Urliste auszählen', CL + 'g4-1-anim-klassenumfrage')],
    themenseite=[('Definitionen', T1 + '#definition'), ('Praxisbeispiel: Urliste und Rang', T0 + '#begriffe')]),
   lernpfad=[('Lernpfad', 'lernpfade/datenanalyse-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/datenanalyse-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d', L1 + '#k1'), ('Aufgaben 2a bis 2e im Leitprogramm', L1 + '#k2')],
   automatisieren=[('Zufallsübungen zu Kapitel 1', L1 + '#k1'), ('Zufallsübungen zu Kapitel 2', L1 + '#k2')],
   verknuepfen=[('Stichproben aus einer Klasse ziehen', T0 + '#stichprobe'),
                ('Quartile in der sortierten Liste', T3 + '#anim-quartile')],
   stufen=[
    (r'Ich kann die Grundbegriffe an einem Beispiel erklären.',
     r'Eine Gärtnerei zieht \(800\) Tomatensetzlinge. Nach drei Wochen misst Mira die Höhe von fünf zufällig ausgewählten Setzlingen. Sie notiert der Reihe nach in Zentimetern: ' + reihe('14 9 12 17 11')
     + r'. Erkläre an diesem Beispiel die Begriffe Grundgesamtheit, Stichprobe, Stichprobenumfang, Urliste und Rang.',
     r'<p><strong>Grundgesamtheit:</strong> alle \(800\) Setzlinge. Über sie will die Gärtnerei etwas wissen.</p><p><strong>Stichprobe:</strong> die fünf Setzlinge, die Mira wirklich misst. <strong>Stichprobenumfang:</strong> ihre Anzahl, \(n = 5\).</p><p><strong>Urliste:</strong> die Werte in der Reihenfolge der Messung, noch ungeordnet.</p><p><strong>Rang:</strong> der Platz eines Werts in der sortierten Liste ' + reihe('9 11 12 14 17')
     + r'. Der Wert \(14\) hat zum Beispiel den Rang 4, obwohl er in der Urliste zuerst steht.</p>'),
    (r'Ich kann zu einer Erhebung die Begriffe angeben und Ränge bestimmen, auch bei gleichen Werten.',
     r'Eine Schreinerei liefert \(240\) Tischplatten. Bei acht zufällig ausgewählten wird die Dicke in Millimetern gemessen: ' + reihe('25.2 24.8 25.1 24.8 25.4 24.9 25.0 25.1')
     + r'. Nenne Grundgesamtheit und Stichprobenumfang und schreib die Rangliste auf. Welche Ränge belegt der Wert \(25.1\)? Tim gibt dem Wert \(25.4\) den Rang 6. Was hat er falsch gemacht?',
     r'<p>Grundgesamtheit: die \(240\) Tischplatten. Stichprobenumfang: \(n = 8\).</p><p>Rangliste: ' + reihe('24.8 24.8 24.9 25.0 25.1 25.1 25.2 25.4')
     + r'.</p><p>Der Wert \(25.1\) kommt zweimal vor und belegt die Ränge 5 und 6.</p><p>Tim hat gleiche Werte nur einmal gezählt. Jeder Wert belegt aber einen eigenen Platz. \(25.4\) ist der grösste von acht Werten und hat den Rang 8.</p>'),
    (r'Ich kann beurteilen, was ein Rang in der Stichprobe über die Grundgesamtheit aussagt.',
     r'An einem Volkslauf nehmen \(420\) Personen teil, alle Laufzeiten sind verschieden. Nora notiert die Zeiten von \(16\) ausgelosten Personen. Alis Zeit hat in dieser Stichprobe den Rang 10.<br>(1) Wie viele der Ausgelosten waren schneller als Ali, wie viele langsamer?<br>(2) Auf welchen Plätzen kann Ali im ganzen Lauf liegen?<br>(3) Nora nimmt drei weitere Zeiten dazu, zwei davon sind kürzer als die von Ali. Welchen Rang hat Ali jetzt, bei welchem Stichprobenumfang?',
     r'<p>(1) Der kleinste Wert hat Rang 1, das ist die schnellste Zeit. Schneller waren \(10 - 1 = 9\), langsamer \(16 - 10 = 6\) Personen.</p><p>(2) Der Rang gilt nur in der Stichprobe. Sicher ist: Mindestens 9 Personen waren schneller und mindestens 6 langsamer. Möglich sind also die Plätze 10 bis \(420 - 6 = 414\).</p><p>(3) Zwei Werte kommen vor Ali dazu, einer danach: Rang \(10 + 2 = 12\) bei \(n = 16 + 3 = 19\).</p>'),
   ]),

  # ── 4.1-2 Tabellenkalkulation einsetzen ──────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 3', L1 + '#k3')],
    clips=[('Urliste in der Tabelle (Leitprogramm)', L1 + '#k3')],
    themenseite=[('Tabellenkalkulation als Werkzeug', T1 + '#typen'), ('Formeln für Masszahlen', T3 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/datenanalyse-grundlagen.html#k2'), ('Anwendungen', 'lernpfade/datenanalyse-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3f im Leitprogramm', L1 + '#k3')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L1 + '#k3')],
   verknuepfen=[('Praxisbeispiel: Urliste ändern, exportieren', T0 + '#urliste'),
                ('Masszahlen am Praxisbeispiel', T0 + '#kennzahlen')],
   stufen=[
    (r'Ich kann erklären, wie eine Datentabelle aufgebaut ist und was beim Sortieren geschieht.',
     r'In einer Tabelle stehen Laufzeiten über \(80\;\text{m}\). Jan markiert nur die Spalte B und sortiert sie aufsteigend. Welche Zeit steht danach neben Lia, und warum ist die Tabelle jetzt unbrauchbar? Wie erhält er die Rangliste, ohne die Urliste zu verändern?'
     + tabelle([('', 'A', 'B'), ('1', 'Name', 'Zeit [s]'), ('2', 'Lia', '12.4'), ('3', 'Max', '11.8'), ('4', 'Noé', '13.1'), ('5', 'Pia', '12.0')]),
     r'<p>Neben Lia steht neu \(11.8\), die kleinste Zeit. Gelaufen ist sie aber \(12.4\).</p><p>Jede Zeile gehört zu einer Person. Wird nur eine Spalte sortiert, bleiben die Namen stehen, und die Zeiten gehören zu falschen Personen.</p><p>Besser ist eine eigene Spalte C für die Rangliste. In C2 steht ' + code('=KKLEINSTE(B$2:B$5; ZEILE()-1)')
     + r', dann nach unten bis C5 kopieren. ' + code('ZEILE()-1') + r' liefert der Reihe nach die Ränge 1 bis 4. Die Urliste bleibt, wie sie ist. Sortiert Jan die Spalten A und B gemeinsam, passen Namen und Zeiten zwar zusammen, aber die Reihenfolge der Urliste geht verloren.</p>'),
    (r'Ich kann eine Urliste anlegen und mit Formeln auswerten.',
     r'Eine Bäckerei notiert zehn Tage lang die Anzahl verkaufter Brote: ' + reihe('84 91 78 102 95 88 97 110 85 90')
     + r'. Lege die Daten in B2 bis B11 an. Bestimme mit Formeln Stichprobenumfang, kleinsten Wert, Mittelwert und Median und erzeuge in Spalte C die Rangliste. Ändere danach \(110\) auf \(120\). Welche der vier Ergebnisse ändern sich?',
     r'<ul><li>' + code('=ANZAHL(B2:B11)') + r' liefert \(10\).</li><li>' + code('=MIN(B2:B11)') + r' liefert \(78\).</li><li>' + code('=MITTELWERT(B2:B11)') + r' liefert \(92\).</li><li>' + code('=MEDIAN(B2:B11)')
     + r' liefert \(90.5\).</li></ul><p>Rangliste: in C2 ' + code('=KKLEINSTE(B$2:B$11; ZEILE()-1)') + r' eingeben und bis C11 kopieren. Es erscheinen ' + reihe('78 84 85 88 90 91 95 97 102 110')
     + r'.</p><p>Mit \(120\) statt \(110\) ändert sich nur der Mittelwert, er steigt auf \(93\). Anzahl, kleinster Wert und Median bleiben gleich, denn der geänderte Wert war schon vorher der grösste.</p>'),
    (r'Ich kann eine ungünstige Tabelle umbauen und Formeln selbst zusammensetzen.',
     r'Eine Werkstatt hat Reparaturzeiten in Minuten notiert:' + tabelle([('E-Bike', '50, 70, 30'), ('Velo', '25, 40, 35, 65')], 'spalte')
     + r'<p>(1) Baue daraus eine Tabelle, in der jede Zeile eine Reparatur ist. Welche Spalten hat sie, und bis zu welcher Zeile reicht sie?<br>(2) ' + code('ZÄHLENWENN(Bereich; Kriterium)') + r' zählt die Zellen, die ein Kriterium erfüllen. Wie zählst du damit die E-Bikes?<br>(3) Welche Formel liefert die zweitlängste Zeit? Die Anzahl \(n\) soll dabei nicht von Hand eingetippt sein.</p>',
     r'<p>(1) Jede Spalte ist ein Merkmal: A Fahrzeug, B Zeit in Minuten. Sieben Reparaturen und die Überschrift geben 8 Zeilen.</p>'
     + tabelle([('', 'A', 'B'), ('1', 'Fahrzeug', 'Zeit [min]'), ('2', 'E-Bike', '50'), ('3', 'E-Bike', '70'), ('4', 'E-Bike', '30'), ('5', 'Velo', '25'), ('6', 'Velo', '40'), ('7', 'Velo', '35'), ('8', 'Velo', '65')])
     + r'<p>(2) ' + code('=ZÄHLENWENN(A2:A8; "E-Bike")') + r' liefert \(3\).</p><p>(3) Die längste Zeit hat den Rang \(n\), die zweitlängste den Rang \(n - 1\). Die Anzahl \(n\) liefert ' + code('ANZAHL') + r':</p><p>' + code('=KKLEINSTE(B2:B8; ANZAHL(B2:B8)-1)')
     + r'</p><p>Kontrolle an der Rangliste ' + reihe('25 30 35 40 50 65 70') + r': Rang 6 hat der Wert \(65\) ✓</p>'),
   ]),

  # ── 4.1-3 Datengewinnung und Datenqualität ───────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 4', L1 + '#k4')],
    clips=[('Grundgesamtheit und Stichprobe', CL + 'g4-1-grundgesamtheit-stichprobe'),
           ('Je mehr Daten, desto stabiler', CL + 'g4-1-anim-klassenumfrage')],
    themenseite=[('Datengewinnung und Datenqualität', T1 + '#theorie'), ('Praxisbeispiel: typische Fallen', T0 + '#qualitaet')]),
   lernpfad=[('Lernpfad', 'lernpfade/datenanalyse-grundlagen.html#k3'), ('Anwendungen', 'lernpfade/datenanalyse-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 4a bis 4f im Leitprogramm', L1 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 4', L1 + '#k4')],
   verknuepfen=[('Zufallsstichproben schwanken', T0 + '#stichprobe'),
                ('Abgeschnittene Achse', T2 + '#anim-achse-abschneiden')],
   stufen=[
    (r'Ich kann erklären, warum eine grosse Stichprobe nicht immer eine gute ist.',
     r'Wie oft benutzen die Erwachsenen einer Stadt den öffentlichen Verkehr? Umfrage A befragt \(2000\) Personen am Bahnhof. Umfrage B befragt \(100\) Personen, die aus dem Einwohnerregister ausgelost wurden. Welcher Umfrage traust du mehr? Warum hilft es A nicht, noch mehr Leute zu befragen?',
     r'<p>B ist vertrauenswürdiger. Am Bahnhof trifft man vor allem Leute, die Zug, Tram oder Bus benutzen. Die Auswahl ist verzerrt (Auswahl-Bias), das Ergebnis von A fällt zu hoch aus.</p><p>Ein grosses \(n\) macht nur die zufälligen Schwankungen kleiner. Weitere Personen am Bahnhof haben dieselbe Verzerrung, der Fehler bleibt also.</p><p>Bei B hat jede Person dieselbe Chance, ausgelost zu werden. Das Ergebnis schwankt etwas, ist aber nicht einseitig verschoben.</p>'),
    (r'Ich kann eine Erhebung beurteilen und eine bessere vorschlagen.',
     r'Ein Fitnesscenter mit \(900\) Mitgliedern will wissen, wie viele Stunden pro Woche sie trainieren. An einem Montagabend fragt die Trainerin \(20\) Anwesende: «Du trainierst doch sicher mehr als drei Stunden pro Woche, oder?» Nenne drei verschiedene Schwächen. Fällt das Ergebnis eher zu hoch oder zu tief aus? Wie ginge es besser?',
     r'<p><strong>Auswahl:</strong> Wer oft trainiert, ist am Montagabend eher da. Wer selten kommt, fehlt.</p><p><strong>Frage:</strong> Sie legt die Antwort «ja» nahe. Ausserdem liefert sie nur ja oder nein, keine Stunden.</p><p><strong>Antwort:</strong> Die Trainerin fragt persönlich. Viele geben lieber zu viel an als zu wenig.</p><p>Dazu ist \(n = 20\) klein, das Ergebnis schwankt stark. Die drei Schwächen wirken in dieselbe Richtung: Das Ergebnis fällt eher zu hoch aus.</p><p><strong>Besser:</strong> zum Beispiel \(90\) Mitglieder aus der Mitgliederliste auslosen und anonym schriftlich fragen: «Wie viele Stunden hast du in den letzten sieben Tagen trainiert?»</p>'),
    (r'Ich kann abschätzen, was fehlende Antworten für ein Ergebnis bedeuten.',
     r'Ein Betrieb schickt allen \(500\) Angestellten einen Fragebogen zur Kantine. \(200\) antworten, davon sind \(150\) zufrieden. Im Bericht steht: «\(75\,\%\) unserer Angestellten sind mit der Kantine zufrieden.»<br>(1) Wie gross ist die Rücklaufquote?<br>(2) Zwischen welchen Werten kann der Anteil der Zufriedenen unter allen \(500\) liegen?<br>(3) Wann wären \(75\,\%\) trotzdem eine gute Schätzung? Formuliere den Satz im Bericht korrekt.',
     r'<p>(1) \(\frac{200}{500} = 40\,\%\).</p><p>(2) Von \(300\) Personen fehlt die Antwort. Im einen Extrem ist keine davon zufrieden, im anderen sind es alle:</p>\[ \frac{150}{500} = 30\,\% \]\[ \frac{150 + 300}{500} = 90\,\% \]<p>Der wahre Anteil liegt irgendwo zwischen \(30\,\%\) und \(90\,\%\).</p><p>(3) Die Schätzung ist gut, wenn die Antwortenden ähnlich denken wie die übrigen, wenn das Schweigen also nichts mit der Zufriedenheit zu tun hat. Das ist fraglich: Wer die Kantine nie besucht, antwortet vielleicht gar nicht.</p><p>Korrekt: «Von \(500\) Angestellten haben \(200\) geantwortet. \(75\,\%\) dieser Antwortenden sind zufrieden.»</p>'),
   ]),
 ]),

 dict(nr='4.2', titel='Diagramme', seite=T2, kompetenzen=[

  # ── 4.2-1 univariate Daten ordnen, klassieren, darstellen ────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L2 + '#k1'), ('Kapitel 2', L2 + '#k2'), ('Kapitel 4', L2 + '#k4')],
    clips=[('Das Histogramm', CL + 'g4-2-histogramm'),
           ('Einen Boxplot erstellen', CL + 'g4-2-boxplot-erstellen')],
    themenseite=[('Klassieren und Histogramm', T2 + '#definition'), ('Die vier Standarddiagramme', T2 + '#darstellungen'), ('Merkmalstypen', T1 + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/diagramme.html#k1'), ('Anwendungen', 'lernpfade/diagramme.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1c', L2 + '#k1'), ('2a und 2b', L2 + '#k2'), ('4a im Leitprogramm', L2 + '#k4')],
   automatisieren=[('Kennzahlentrainer: Häufigkeit, Kennzahlen', WZ + 'kennzahlentrainer.html#thema=haeufigkeit,quartile'),
                   ('Zufallsübungen zu Kapitel 2', L2 + '#k2')],
   verknuepfen=[('Klassenbreite wählen', T2 + '#anim-klassenbreite'),
                ('Simulation: den Boxplot aufbauen', SI + 'boxplot.html#anim-bauen')],
   stufen=[
    (r'Ich kann ein Merkmal charakterisieren und sagen, was das für die Darstellung heisst.',
     r'Eine Velowerkstatt notiert zu jedem Velo die Marke, die Rahmengrösse (S, M, L), die Anzahl Gänge und die gefahrene Strecke in Kilometern. Welches Merkmal ist kategorial, diskret oder stetig? Bei welchen lassen sich die Werte ordnen? Warum teilt man die Strecke für ein Diagramm in Klassen ein, die Anzahl Gänge aber nicht?',
     r'<p>Kategorial sind die Marke und die Rahmengrösse, diskret ist die Anzahl Gänge (gezählt), stetig die Strecke (gemessen).</p><p>Ordnen lassen sich die Anzahl Gänge, die Strecke und auch die Rahmengrösse: S, M, L haben eine natürliche Reihenfolge. Marken haben keine.</p><p>Bei der Strecke ist fast jeder Wert verschieden, jeder käme etwa einmal vor. Erst in Klassen sieht man, wo viele Werte liegen. Bei den Gängen kommen wenige Werte oft vor, ein Balken pro Wert genügt.</p>'),
    (r'Ich kann Daten ordnen, in Klassen einteilen und als Histogramm und Boxplot darstellen.',
     r'Elf E-Bikes wurden getestet. Reichweiten mit einer Akkuladung in Kilometern: ' + reihe('62 48 71 55 60 43 67 52 78 56 63')
     + r'. Schreib die Rangliste auf und zähle die Werte in vier Klassen der Breite \(10\;\text{km}\) aus, beginnend bei \(40\;\text{km}\). Zeichne das Histogramm und den Boxplot.',
     r'<p>Rangliste: ' + reihe('43 48 52 55 56 60 62 63 67 71 78') + r'.</p>'
     + tabelle([('Klasse [km]', 'Anzahl'), (r'\([40;\, 50[\)', '2'), (r'\([50;\, 60[\)', '3'), (r'\([60;\, 70[\)', '4'), (r'\([70;\, 80]\)', '2')])
     + r'<p>Der Wert \(60\) liegt auf einer Grenze. Er gehört zur Klasse, die dort beginnt.</p>'
     + histogramm('Histogramm der Reichweiten mit den Klassen ab 40, 50, 60 und 70 Kilometern und den Anzahlen 2, 3, 4 und 2', 40, 10, [2, 3, 4, 2], 'Reichweite [km]', 5, 1)
     + r'<p>Der Median ist der 6. von elf Werten, er gehört zu keiner Hälfte. Die Quartile sind die Mediane der beiden Hälften mit je fünf Werten, also der 3. und der 9. Wert:</p>\[ \tilde{x} = 60 \]\[ Q_1 = 52, \quad Q_3 = 67 \]<p>Der kleinste Wert ist \(43\), der grösste \(78\).</p>'
     + boxplot('Boxplot mit den Kennzahlen 43, 52, 60, 67 und 78', (43, 52, 60, 67, 78), 40, 80, 5, 'Reichweite [km]')),
    (r'Ich kann aus einem Diagramm auf die Daten zurückrechnen und sie anders darstellen.',
     r'Das Kuchendiagramm zeigt, womit die Häuser eines Quartiers geheizt werden. \(36\) Häuser heizen mit Holz. Wie viele Häuser hat das Quartier? Zeichne das Balkendiagramm mit den absoluten Häufigkeiten.'
     + kuchen('Kuchendiagramm: Wärmepumpe 135 Grad, Gas 90 Grad, Fernwärme 81 Grad, Holz 54 Grad', [('Wärmepumpe', 135), ('Gas', 90), ('Fernwärme', 81), ('Holz', 54)]),
     r'<p><strong>Ansatz:</strong> Der Winkel ist der Anteil am ganzen Kreis. Aus dem Sektor Holz folgt der Anteil und daraus \(n\).</p>\[ \frac{54^\circ}{360^\circ} = 0.15 \]\[ 0.15 \cdot n = 36 \]\[ n = 240 \]<p>Das Quartier hat \(240\) Häuser. Die übrigen Häufigkeiten:</p>\[ \tfrac{135}{360} \cdot 240 = 90 \]\[ \tfrac{90}{360} \cdot 240 = 60 \]\[ \tfrac{81}{360} \cdot 240 = 54 \]'
     + balken('Balkendiagramm: Wärmepumpe 90, Gas 60, Fernwärme 54, Holz 36', [('Wärmep.', 90), ('Gas', 60), ('Fernw.', 54), ('Holz', 36)], 'Heizung', 100, 20)
     + r'<p>Kontrolle: \(90 + 60 + 54 + 36 = 240\) ✓</p>'),
   ]),

  # ── 4.2-2 Form einer Verteilung ──────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 3', L2 + '#k3')],
    clips=[('Einen Boxplot lesen', CL + 'g4-2-boxplot-lesen'),
           ('Klassenbreite und Form', CL + 'g4-2-anim-klassenbreite')],
    themenseite=[('Diagramme charakterisieren', T2 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/diagramme.html#k2'), ('Anwendungen', 'lernpfade/diagramme.html#anwendungen')],
   uebergang=[('Aufgaben 3a bis 3d', L2 + '#k3'), ('4b bis 4d im Leitprogramm', L2 + '#k4')],
   automatisieren=[('Zufallsübungen zu Kapitel 3', L2 + '#k3'),
                   ('Kennzahlentrainer: Boxplot lesen', WZ + 'kennzahlentrainer.html#thema=boxplot')],
   verknuepfen=[('Simulation: vier Teile des Boxplots', SI + 'boxplot.html#anim-viertel'),
                ('Schiefe, Mittelwert und Median', T3 + '#anim-robustheit')],
   verbindet=[('g4.2-1', 'Daten ordnen und Boxplots zeichnen')],
   stufen=[
    (r'Ich kann die Form einer Verteilung benennen und mit einer Situation verbinden.',
     r'Beschreibe die Form jedes Histogramms mit den Fachwörtern. Ordne dann zu und begründe:<br>(1) Länge von Nägeln aus derselben Maschine<br>(2) Uhrzeit, zu der Velos an einem Werktag bei einer Zählstelle vorbeifahren<br>(3) Betrag pro Einkauf an einem Kiosk'
     + formen('Drei Histogramme mit den Säulenhöhen A: 2, 7, 4, 2, 3, 5, 8, 3; B: 1, 3, 6, 9, 6, 3, 1; C: 9, 7, 4, 3, 2, 1, 1', ('A', [2, 7, 4, 2, 3, 5, 8, 3]), ('B', [1, 3, 6, 9, 6, 3, 1]), ('C', [9, 7, 4, 3, 2, 1, 1])),
     r'<p><strong>A: bimodal</strong> (zwei Gipfel), gehört zu (2). Viele fahren am Morgen zur Arbeit und am Abend zurück, dazwischen sind es weniger.</p><p><strong>B: symmetrisch und unimodal</strong>, gehört zu (1). Die Maschine trifft die Länge meist gut, kleine Abweichungen nach oben und unten sind gleich häufig.</p><p><strong>C: rechtsschief und unimodal</strong>, gehört zu (3). Die meisten Einkäufe kosten wenig, einzelne kosten viel. Der Schwanz läuft nach rechts aus.</p>'),
    (r'Ich kann ein Histogramm lesen, seine Form benennen und deuten.',
     r'Das Histogramm zeigt das Alter von \(50\) Occasionsautos bei einem Händler. Beschreibe die Form. Welcher Anteil der Autos ist mindestens 8 Jahre alt? In welcher Klasse liegt der Median? Ist der Mittelwert grösser oder kleiner als der Median?'
     + histogramm('Histogramm mit sieben Klassen der Breite 2 von 0 bis 14 Jahren und den Anzahlen 6, 14, 12, 8, 6, 2, 2', 0, 2, [6, 14, 12, 8, 6, 2, 2], 'Alter [Jahre]', 16, 2),
     r'<p>Die Verteilung ist unimodal und rechtsschief: ein Gipfel links bei 2 bis 4 Jahren, der Schwanz läuft nach rechts aus. Der Händler hat vor allem jüngere Autos und wenige alte.</p><p>Mindestens 8 Jahre alt sind \(6 + 2 + 2 = 10\) Autos:</p>\[ \frac{10}{50} = 20\,\% \]<p>Der Median liegt zwischen dem 25. und dem 26. Wert. In den ersten zwei Klassen liegen \(6 + 14 = 20\) Werte, in den ersten drei \(20 + 12 = 32\). Der Median liegt also in der Klasse \([4;\, 6[\).</p><p>Die wenigen alten Autos ziehen den Mittelwert nach oben. Er ist grösser als der Median.</p>'),
    (r'Ich kann erkennen, was ein Boxplot über die Form verschweigt.',
     r'Der Boxplot zeigt die Arbeitswege von zwölf Angestellten. Nora sagt: «Er ist symmetrisch, also haben die meisten einen Weg von etwa \(10\;\text{km}\).» Gib zwölf Werte an, die zum Boxplot passen und Nora widerlegen. Welche Form hat diese Verteilung, und was könnte dahinterstecken?'
     + boxplot('Boxplot mit den Kennzahlen 2, 4, 10, 16 und 18 Kilometer', (2, 4, 10, 16, 18), 0, 20, 2, 'Arbeitsweg [km]'),
     r'<p><strong>Ansatz:</strong> Der Median ist das Mittel des 6. und 7. Werts. Diese beiden dürfen weit auseinanderliegen, zum Beispiel \(5\) und \(15\).</p><p>Mögliche Werte: ' + reihe('2 3 4 4 4 5 15 16 16 16 17 18') + r'.</p>'
     + boxplot('Punktdiagramm mit je sechs Werten um 4 und um 16, darunter der Boxplot aus der Aufgabe', (2, 4, 10, 16, 18), 0, 20, 2, 'Arbeitsweg [km]', (2, 3, 4, 4, 4, 5, 15, 16, 16, 16, 17, 18))
     + r'<p>Kontrolle, passend zum Boxplot:</p>\[ \tilde{x} = \tfrac{5 + 15}{2} = 10 \]\[ Q_1 = \tfrac{4 + 4}{2} = 4 \]\[ Q_3 = \tfrac{16 + 16}{2} = 16 \]<p>Die Verteilung ist symmetrisch, aber bimodal. Niemand hat einen Weg von etwa \(10\;\text{km}\). Vielleicht wohnt eine Gruppe im Ort und eine zweite in der nächsten Stadt. Ein Boxplot zeigt Gipfel nicht, dafür braucht es ein Histogramm oder die Einzelwerte.</p>'),
   ]),

  # ── 4.2-3 bivariate Daten ────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 5', L2 + '#k5')],
    clips=[('Das Streudiagramm', CL + 'g4-2-streudiagramm')],
    themenseite=[('Bivariate Daten, Streudiagramm', T2 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/diagramme.html#k3'), ('Anwendungen', 'lernpfade/diagramme.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5c im Leitprogramm', L2 + '#k5')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L2 + '#k5')],
   verknuepfen=[('Praxisbeispiel: Grösse und Masse', T0 + '#diagramme'),
                ('Lineare Funktionen: Steigungsdreieck', 'grundlagen/g3-2-lineare-funktionen.html#anim-steigungsdreieck')],
   stufen=[
    (r'Ich kann erkennen, ob Daten bivariat sind.',
     r'Welche Daten sind bivariat? Wofür steht dort ein Punkt im Streudiagramm? Was machst du mit den anderen Daten?<br>(1) die Körpergrössen von \(30\) Personen aus Klasse X und von \(28\) Personen aus Klasse Y<br>(2) Körpergrösse und Armspannweite von \(30\) Personen<br>(3) der Puls von \(25\) Personen, bei jeder vor und nach einem Lauf gemessen',
     r'<p>Bivariat heisst: Von jeder Person sind zwei Werte bekannt, die zusammengehören.</p><p>(2) und (3) sind bivariat. Ein Punkt steht für eine Person, bei (2) mit den Koordinaten (Körpergrösse | Armspannweite), bei (3) mit (Puls vorher | Puls nachher).</p><p>(1) ist nicht bivariat: Es ist ein einziges Merkmal in zwei Gruppen. Zu einer Grösse aus X gehört keine bestimmte Grösse aus Y, schon die Anzahlen sind verschieden. Hier passen zwei Boxplots nebeneinander.</p>'),
    (r'Ich kann ein Streudiagramm zeichnen und den Zusammenhang beschreiben.',
     r'Neun Wohnungen mit gleich vielen Zimmern sind ausgeschrieben (Gehzeit zum Bahnhof in Minuten, Monatsmiete in CHF). Zeichne das Streudiagramm, beschreibe den Zusammenhang und nenne das Fachwort. Welche Wohnung passt nicht zur Wolke, und was könnte der Grund sein?'
     + tabelle([('Gehzeit [min]', 'Miete [CHF]')] + [(str(x), str(y)) for x, y in MIETEN]),
     mieten() + r'<p>Die Wolke fällt von links oben nach rechts unten. Es ist ein negativer Zusammenhang: Je länger der Weg zum Bahnhof, desto tiefer ist eher die Miete.</p><p>Nicht zur Wolke passt \((16 \mid 2200)\). Ähnlich gelegene Wohnungen kosten etwa \(1500\) bis \(1600\) CHF. Ein möglicher Grund: Sie ist neu gebaut, grösser oder hat Seesicht. Das Diagramm zeigt nur, dass sie abweicht, nicht warum.</p><p>Die Achse für die Miete darf hier bei \(1400\) beginnen, denn im Streudiagramm zählt die Lage der Punkte, nicht die Länge eines Balkens.</p>'),
    (r'Ich kann prüfen, ob eine dritte Grösse hinter einem Zusammenhang steckt.',
     r'Acht Personen haben denselben Test geschrieben, vier davon hatten vorher einen Vorkurs besucht. Jemand sieht die Punktwolke und sagt: «Wer länger übt, schneidet schlechter ab. Üben schadet.» Beschreibe den Zusammenhang für alle acht Punkte und danach für jede Gruppe einzeln. Nimm Stellung zur Aussage.' + gruppen(),
     r'<p><strong>Alle acht Punkte:</strong> Die Wolke fällt insgesamt, der Zusammenhang ist negativ.</p><p><strong>Jede Gruppe einzeln:</strong> Beide Wolken steigen, der Zusammenhang ist positiv. Wer in seiner Gruppe länger geübt hat, hat mehr Punkte.</p><p>Die Aussage ist nicht haltbar, denn in beiden Gruppen gehört mehr Übungszeit zu mehr Punkten. Hinter der fallenden Wolke steckt eine dritte Grösse, der Vorkurs. Wer ihn besucht hat, kann vermutlich schon viel und übt weniger. Wer ihn nicht besucht hat, übt länger und liegt trotzdem noch zurück. Ein Zusammenhang allein beweist keine Ursache.</p>'),
   ]),

  # ── 4.2-4 Diagramm wählen ────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 5', L2 + '#k5'), ('Kapitel 1', L2 + '#k1')],
    clips=[('Welches Diagramm?', CL + 'g4-2-anim-vier-diagramme')],
    themenseite=[('Welches Diagramm wann?', T2 + '#theorie'), ('Übersicht', T2 + '#zusammenfassung')]),
   lernpfad=[('Lernpfad', 'lernpfade/diagramme.html#k4'), ('Anwendungen', 'lernpfade/diagramme.html#anwendungen')],
   uebergang=[('Aufgabe 5d im Leitprogramm', L2 + '#k5'), ('Aufgaben A1 und A7 der Themenseite', T2 + '#aufgaben')],
   automatisieren=[('Zufallsübungen zu Kapitel 5', L2 + '#k5')],
   verknuepfen=[('Vier Datensätze, vier Diagramme', T2 + '#anim-vier-diagramme'),
                ('Alle Diagramme an einer Klasse', T0 + '#diagramme')],
   stufen=[
    (r'Ich kann begründen, warum ein Diagramm nicht zu den Daten passt.',
     r'Warum passen diese Vorschläge nicht? Nenne jeweils ein besseres Diagramm.<br>(1) ein Kuchendiagramm zur Frage «Welche Verkehrsmittel benutzt du?» mit Mehrfachnennungen: Velo \(62\,\%\), ÖV \(48\,\%\), Auto \(35\,\%\)<br>(2) ein Histogramm zum Berufswunsch von \(80\) Jugendlichen<br>(3) ein eigener Balken für jeden Messwert, wenn \(200\) Schrauben auf \(0.001\;\text{mm}\) genau gemessen wurden',
     r'<p>(1) Die Anteile ergeben zusammen \(62 + 48 + 35 = 145\) Prozent. Ein Kuchen zeigt Teile eines Ganzen, die zusammen \(100\,\%\) ergeben. Besser ist ein Balkendiagramm.</p><p>(2) Ein Histogramm braucht eine Zahlenachse. Berufe sind Kategorien ohne Reihenfolge und Abstand. Besser ist ein Balkendiagramm mit Lücken.</p><p>(3) Die Länge ist stetig, fast jeder Wert kommt nur ein- oder zweimal vor. Man sieht viele niedrige Balken, aber keine Form. Besser ist ein Histogramm mit Klassen.</p>'),
    (r'Ich kann zu jeder Frage das passende Diagramm wählen und begründen.',
     r'Ein Veloverleih notiert zu \(500\) Ausleihen den Velotyp (City, E-Bike, Cargo), die Anzahl gemieteter Velos (1 bis 5), die Dauer in Minuten, die Strecke in Kilometern und ob es ein Werktag oder Wochenende war. Welches Diagramm beantwortet welche Frage?<br>(1) Welchen Anteil hat jeder Velotyp?<br>(2) Wie sind die Dauern verteilt?<br>(3) Sind die Ausleihen am Wochenende länger als am Werktag?<br>(4) Gehört zu einer längeren Dauer auch eine längere Strecke?<br>(5) Wie oft werden 1, 2, 3, 4 oder 5 Velos gemietet?',
     r'<p>(1) <strong>Kuchendiagramm:</strong> drei Kategorien, gefragt sind Anteile am Ganzen.</p><p>(2) <strong>Histogramm:</strong> Die Dauer ist stetig, gefragt ist die Form der Verteilung.</p><p>(3) <strong>Zwei Boxplots</strong> über derselben Achse: Zwei Gruppen werden in Lage und Streuung verglichen.</p><p>(4) <strong>Streudiagramm:</strong> zwei Merkmale je Ausleihe, gefragt ist der Zusammenhang.</p><p>(5) <strong>Balkendiagramm:</strong> Das Merkmal ist diskret und hat nur fünf Werte.</p>'),
    (r'Ich kann prüfen, welche Diagramme mit den vorhandenen Angaben überhaupt möglich sind.',
     r'Eine Gemeinde mit \(4500\) Personen veröffentlicht nur diese Tabelle. Sie will zeigen, wie sich die Bevölkerung auf die Altersgruppen verteilt. Prüfe Histogramm, Boxplot, Streudiagramm, Kuchendiagramm und Balkendiagramm: Was ist mit diesen Angaben möglich, was nicht? Entscheide dich für eines.'
     + tabelle([('Alter', 'Personen'), ('0 bis 19', '900'), ('20 bis 39', '1100'), ('40 bis 64', '1600'), ('65 und älter', '900')]),
     r'<p><strong>Histogramm:</strong> nein. Die Klassen sind verschieden breit, und die letzte hat keine obere Grenze. Das Bild wäre verzerrt.</p><p><strong>Boxplot:</strong> nein. Für Quartile und Maximum braucht es die einzelnen Werte. Bekannt sind nur die Anzahlen je Gruppe.</p><p><strong>Streudiagramm:</strong> nein. Es gibt nur ein Merkmal je Person.</p><p><strong>Balkendiagramm:</strong> möglich, es vergleicht die Anzahlen der vier Gruppen.</p><p><strong>Kuchendiagramm:</strong> möglich. Jede Person gehört zu genau einer der vier Gruppen, zusammen sind es \(900 + 1100 + 1600 + 900 = 4500\). Die Winkel betragen \(72^\circ\), \(88^\circ\), \(128^\circ\) und \(72^\circ\).</p><p><strong>Entscheid:</strong> Gefragt ist die Aufteilung eines Ganzen auf wenige Gruppen, also das Kuchendiagramm. Wer vor allem die Anzahlen vergleichen will, wählt mit gutem Grund das Balkendiagramm.</p>'),
   ]),
 ]),

 dict(nr='4.3', titel='Masszahlen', seite=T3, kompetenzen=[

  # ── 4.3-1 Masszahlen berechnen, deuten, prüfen ───────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 1', L3 + '#k1'), ('Kapitel 2', L3 + '#k2'), ('Kapitel 3', L3 + '#k3'), ('Kapitel 4', L3 + '#k4')],
    clips=[('Der Median', CL + 'g4-3-median'),
           ('Die Standardabweichung', CL + 'g4-3-standardabweichung')],
    themenseite=[('Lagemasse', T3 + '#definition'), ('Streumasse', T3 + '#darstellungen'), ('Grosse Stichproben', T3 + '#typen')]),
   lernpfad=[('Lernpfad', 'lernpfade/masszahlen.html#k1'), ('Anwendungen', 'lernpfade/masszahlen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1e', L3 + '#k1'), ('2a bis 2d', L3 + '#k2'), ('3a bis 3d', L3 + '#k3'), ('4a bis 4d im Leitprogramm', L3 + '#k4')],
   automatisieren=[('Kennzahlentrainer: Mitte und Quartile', WZ + 'kennzahlentrainer.html#thema=mitte,quartile'),
                   ('Zufallsübungen zu Kapitel 3', L3 + '#k3')],
   verknuepfen=[('Simulation: Standardabweichung', SI + 'standardabweichung.html#anim-formel'),
                ('Simulation: Quartile und Boxplot', SI + 'boxplot.html#anim-sortieren')],
   verbindet=[('g4.1-2', 'Tabellenkalkulation einsetzen')],
   stufen=[
    (r'Ich kann erklären, worauf Lagemasse und Streumasse reagieren.',
     r'Samira hat \(20\) Bolzen gemessen und ausgewertet. Danach merkt sie, dass ihr Messgerät verstellt war: Jeder Wert ist um \(0.3\;\text{mm}\) zu gross. Wie lauten die richtigen Masszahlen? Begründe, ohne neu zu messen.'
     + tabelle([('Masszahl', 'berechnet [mm]'), ('Mittelwert', '12.5'), ('Median', '12.4'), ('Modus', '12.4'), ('Quartilsdifferenz', '0.4'), ('Standardabweichung', '0.3')]),
     r'<p>Alle Werte rücken um \(0.3\;\text{mm}\) nach unten, die Reihenfolge und die Abstände zwischen ihnen bleiben gleich.</p><p><strong>Lagemasse</strong> rücken mit: Mittelwert \(12.2\;\text{mm}\), Median \(12.1\;\text{mm}\), Modus \(12.1\;\text{mm}\).</p><p><strong>Streumasse</strong> messen nur Abstände und bleiben: Quartilsdifferenz \(0.4\;\text{mm}\), Standardabweichung \(0.3\;\text{mm}\). Bei \(Q_3 - Q_1\) und bei \(x_i - \bar{x}\) fällt die Verschiebung weg.</p>'),
    (r'Ich kann alle Lage- und Streumasse einer kleinen Stichprobe von Hand berechnen und deuten.',
     r'Eine Velowerkstatt nimmt an acht Tagen so viele Velos zur Reparatur an: ' + reihe('10 6 17 7 5 12 6 9')
     + r'. Bestimme ohne Hilfsmittel Mittelwert, Median, Modus, Quartilsdifferenz und Standardabweichung. Deute den Mittelwert und die beiden Streumasse. Ist es plausibel, dass der Mittelwert grösser ist als der Median?',
     r'<p>Rangliste: ' + reihe('5 6 6 7 9 10 12 17') + r'.</p>\[ \bar{x} = \frac{72}{8} = 9 \]\[ \tilde{x} = \frac{7 + 9}{2} = 8 \]\[ \hat{x} = 6 \]<p>Untere Hälfte ' + reihe('5 6 6 7') + r', obere Hälfte ' + reihe('9 10 12 17')
     + r':</p>\[ Q_1 = 6, \quad Q_3 = \frac{10 + 12}{2} = 11 \]\[ \text{QD} = 11 - 6 = 5 \]<p>Abweichungen vom Mittelwert: ' + reihe('-4 -3 -3 -2 0 1 3 8') + r', ihre Summe ist \(0\) ✓. Summe der Quadrate:</p>\[ 16 + 9 + 9 + 4 + 0 + 1 + 9 + 64 \]\[ = 112 \]\[ s = \sqrt{\frac{112}{8 - 1}} = \sqrt{16} = 4 \]<p><strong>Deutung:</strong> Im Mittel sind es 9 Velos pro Tag, typisch weicht ein Tag um etwa 4 Velos davon ab. Rund die mittlere Hälfte der Tage liegt zwischen 6 und 11 Velos, dieser Bereich ist 5 Velos breit.</p><p>Es ist plausibel: Der Tag mit 17 Velos zieht den Mittelwert nach oben, den Median nicht.</p>'),
    (r'Ich kann Masszahlen einer grossen Stichprobe prüfen und einen Fehler ohne neue Auswertung korrigieren.',
     r'Die Arbeitszeiten von \(200\) Personen an einem Tag stehen in B2 bis B201, in Stunden. Das Programm zeigt: kleinster Wert \(6.5\), grösster Wert \(84\), Mittelwert \(8.578\), Median \(8.2\), Standardabweichung \(5.4\).<br>(1) Mit welchen Formeln berechnet es die letzten drei Zahlen?<br>(2) Welche zwei Zahlen sind verdächtig, und warum?<br>(3) Statt \(84\) müsste \(8.4\) stehen. Berechne den richtigen Mittelwert von Hand. Wie ändern sich Median und Standardabweichung ungefähr?',
     r'<p>(1) ' + code('=MITTELWERT(B2:B201)') + ', ' + code('=MEDIAN(B2:B201)') + ' und ' + code('=STABW.S(B2:B201)')
     + r'.</p><p>(2) Der grösste Wert \(84\): Ein Tag hat nur 24 Stunden. Auch die Standardabweichung \(5.4\) ist zu gross. Sie hiesse, dass die Zeiten typisch zwischen etwa 3 und 14 Stunden liegen, der kleinste Wert ist aber \(6.5\).</p><p>(3) <strong>Ansatz:</strong> Mittelwert mal Anzahl gibt die Summe.</p>\[ 200 \cdot 8.578 = 1715.6 \]\[ 1715.6 - 84 + 8.4 = 1640 \]\[ \bar{x} = \frac{1640}{200} = 8.2 \]<p>Der Median bleibt etwa gleich: \(84\) und \(8.4\) liegen beide über \(8.2\), der Wert bleibt also in der oberen Hälfte.</p><p>Die Standardabweichung wird viel kleiner. Fast die ganze Quadratsumme stammt vom falschen Wert:</p>\[ (84 - 8.578)^2 \approx 5688 \]\[ 199 \cdot 5.4^2 \approx 5803 \]'),
   ]),

  # ── 4.3-2 Masszahl wählen ────────────────────────────────────
  dict(
   lernen=dict(
    praesentation=None,
    leitprogramm=[('Kapitel 5', L3 + '#k5')],
    clips=[('Was ein Ausreisser anrichtet', CL + 'g4-3-robust-oder-empfindlich'),
           ('Median gegen Mittelwert', CL + 'g4-3-median-mittelwert')],
    themenseite=[('Mittelwert oder Median?', T3 + '#theorie'), ('Übersicht', T3 + '#zusammenfassung')]),
   lernpfad=[('Lernpfad', 'lernpfade/masszahlen.html#k2'), ('Anwendungen', 'lernpfade/masszahlen.html#anwendungen')],
   uebergang=[('Aufgaben 5a bis 5d im Leitprogramm', L3 + '#k5')],
   automatisieren=[('Kennzahlentrainer: Ausreisser, Lagemass', WZ + 'kennzahlentrainer.html#thema=ausreisser'),
                   ('Zufallsübungen zu Kapitel 5', L3 + '#k5')],
   verknuepfen=[('Der Lohn der Inhaberin', T3 + '#anim-robustheit'),
                ('Simulation: drei Streumasse', SI + 'standardabweichung.html#anim-vergleich')],
   stufen=[
    (r'Ich kann erklären, warum die Frage bestimmt, welche Masszahl passt.',
     r'Ein Veloladen hat \(33\) Velos verkauft. Er berechnet für die Rahmenhöhe den Mittelwert \(54\;\text{cm}\) und den Median \(54\;\text{cm}\). Darum bestellt er vor allem Rahmen mit \(54\;\text{cm}\) nach. Warum ist das ein Fehler? Welche Masszahl hilft hier, und was zeigt die Tabelle sonst noch?'
     + tabelle([('Höhe [cm]', 'Anzahl'), ('48', '3'), ('50', '9'), ('52', '4'), ('54', '2'), ('56', '3'), ('58', '8'), ('60', '4')]),
     r'<p>Mittelwert und Median sind richtig berechnet, sie beantworten aber die falsche Frage. Die Höhe \(54\;\text{cm}\) wurde nur zweimal verkauft, seltener als jede andere.</p><p>Der Laden will wissen, was am häufigsten verlangt wird. Das sagt der Modus: \(50\;\text{cm}\), neunmal verkauft.</p><p>Die Tabelle zeigt einen zweiten Gipfel bei \(58\;\text{cm}\) mit acht Velos. Die Verteilung ist bimodal, der Laden bestellt also vor allem \(50\;\text{cm}\) und \(58\;\text{cm}\).</p>'),
    (r'Ich kann zu einem Datensatz das passende Paar aus Lagemass und Streumass wählen.',
     r'Beschreibe jeden Datensatz mit einem Lagemass und einem Streumass. Entscheide zuerst, welche passen, begründe und berechne dann nur diese.<br>(1) Lieferzeiten eines Onlineshops in Tagen: ' + reihe('3 28 2 4 3 5 2 4 3')
     + r'<br>(2) Masse von acht Brötchen in Gramm: ' + reihe('62 64 60 65 62 59 63 61'),
     r'<p><strong>(1) Median und Quartilsdifferenz.</strong> Der Wert \(28\) ist ein Ausreisser. Median und Quartilsdifferenz sind robust, er verändert sie kaum.</p><p>Rangliste: ' + reihe('2 2 3 3 3 4 4 5 28') + r'. Der Median ist der 5. Wert, er gehört zu keiner Hälfte.</p>\[ \tilde{x} = 3 \]\[ Q_1 = \tfrac{2 + 3}{2} = 2.5 \]\[ Q_3 = \tfrac{4 + 5}{2} = 4.5 \]\[ \text{QD} = 4.5 - 2.5 = 2 \]<p>Üblich sind also rund 3 Tage. Der Mittelwert wäre \(\frac{54}{9} = 6\) Tage, länger als 5 Tage dauerte es aber nur einmal.</p><p><strong>(2) Mittelwert und Standardabweichung.</strong> Die Werte liegen symmetrisch von \(59\) bis \(65\), ohne Ausreisser.</p>\[ \bar{x} = \frac{496}{8} = 62 \]<p>Summe der Quadrate: \(2 \cdot (3^2 + 2^2 + 1^2) = 28\).</p>\[ s = \sqrt{\frac{28}{8 - 1}} = 2 \]<p>Ein Brötchen wiegt im Mittel \(62\;\text{g}\) und weicht typisch um \(2\;\text{g}\) davon ab.</p>'),
    (r'Ich kann mit Masszahlen eine Entscheidung treffen und sagen, wann sie anders ausfiele.',
     r'Zwei Sägen schneiden Leisten. Verlangt sind \(600\;\text{mm}\), erlaubt ist eine Abweichung von höchstens \(1\;\text{mm}\). Von jeder Säge wurden \(50\) Leisten gemessen.'
     + tabelle([('Säge', 'Mittelwert', 'Standardabw.'), ('A', '600.0 mm', '1.5 mm'), ('B', '602.0 mm', '0.2 mm')])
     + r'<p>(1) Bei beiden Sägen lässt sich der Anschlag verschieben, dann werden alle Leisten um gleich viel kürzer oder länger. Welche Säge wählst du, und welche Masszahl entscheidet?<br>(2) Was gilt, wenn sich der Anschlag nicht verschieben lässt?</p>',
     r'<p>(1) Verschieben ändert nur den Mittelwert, die Standardabweichung bleibt. Sie entscheidet also.</p><p>Säge B: Anschlag um \(2\;\text{mm}\) verschieben, dann ist der Mittelwert \(600.0\;\text{mm}\). Die typische Abweichung von \(0.2\;\text{mm}\) ist viel kleiner als \(1\;\text{mm}\). Bei Säge A beträgt sie \(1.5\;\text{mm}\), viele Leisten sind unbrauchbar, und der Anschlag hilft dagegen nicht. Die Wahl fällt auf B.</p><p>(2) Jetzt zählt auch die Lage. Erlaubt sind \(599\) bis \(601\;\text{mm}\). Die Leisten von B liegen eng um \(602\;\text{mm}\), praktisch alle sind zu lang. Bei A stimmt der Mittelwert, darum ist wenigstens ein Teil der Leisten brauchbar. Gut ist dann keine der beiden Sägen.</p><p>Der Mittelwert allein hätte bei (1) zur falschen Wahl geführt.</p>'),
   ]),
 ]),
]
