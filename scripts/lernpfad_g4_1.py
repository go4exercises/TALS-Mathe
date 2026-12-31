r"""Lernpfad 4.1 Grundlagen der Datenanalyse (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 4.1 wiederholen.
Alle Daten sind erfunden.
Abgrenzung: Grundbegriffe, Merkmalstypen, Auszählen, Tabellenkalkulation, Datengewinnung und Datenqualität. Klassen bilden und Diagramme
gehören zu 4.2, Mittelwert, Median und Streuung berechnen und deuten zu 4.3.
"""
import re

T1, T0 = 'grundlagen/g4-1-grundlagen.html', 'grundlagen/g4-0-praxisbeispiel-bm2-klasse.html'
SEITE = dict(datei='lernpfade/datenanalyse-grundlagen.html', nr='4.1', titel='Grundlagen', matrix='g4', nav='g4-1',
             lead='25 Aufgaben mit 83 Teilaufgaben, von den Grundbegriffen über Formeln in der Tabellenkalkulation bis zur Beurteilung einer '
                  'Erhebung. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Dezimalzahlen ordnen und mit Prozenten rechnen, zum Beispiel \(\frac{6}{40} = 0.15 = 15\,\%\).',
             vorlink=[('Themenseite 1.2 Zahlen und zugehörige Grundoperationen', 'grundlagen/g1-2-zahlen-grundoperationen.html')],
             einstieg=[('der Themenseite 4.1', T1), ('dem Praxisbeispiel', T0)],
             themen=[('Grundgesamtheit und Stichprobe', T1 + '#definition'), ('Merkmale und ihre Typen', T1 + '#darstellungen'),
                     ('Urliste und Rang', T1 + '#rang'), ('Häufigkeiten', T1 + '#clip-g4-1-haeufigkeit'),
                     ('Daten in der Tabelle', T1 + '#typen'), ('Formeln der Tabellenkalkulation', T1 + '#tabellenformeln'),
                     ('Daten gewinnen, Stichprobe auswählen', T1 + '#theorie'), ('Fragen, messen, notieren', T1 + '#verzerrung')],
             kurz=['Grundbegriffe', 'Tabellenkalkulation', 'Datengewinnung und Datenqualität'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[35, 30, 35], vertiefung=[6, 8, 12], zusatz=[0, 0, 12], anwendung=45)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.1-1'): 22, ('kern', '4.1-2'): 16, ('kern', '4.1-3'): 21,
          ('vertiefung', '4.1-1'): 3, ('vertiefung', '4.1-2'): 3, ('vertiefung', '4.1-3'): 3,
          ('zusatz', '4.1-3'): 3, ('anwendung', ''): 12}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Darstellung ───────────────────────────────────────────────────────────────────────────────────
def code(text):
    """Formel oder Zellbezug wie in der Tabellenkalkulation (ohne $ und < im HTML)."""
    return '<code>' + text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('$', '&#36;') + '</code>'


def reihe(werte, stellen=0):
    """Liste aus einzelnen Formeln, damit sie am Handy umbrechen kann."""
    return '; '.join(rf'\({w:.{stellen}f}\)' for w in werte)


FELD = 'border:1px solid var(--linie);padding:4px 11px;'
GRAUKOPF = FELD + 'background:var(--papier-2, #f0ede6);color:var(--tinte-2);font-weight:600;text-align:center'


def tabelle(kopf, zeilen, titel):
    """Gewöhnliche Datentabelle: Text links, Zahlen rechts."""
    zelle = lambda w: f'<td style="{FELD}text-align:{"right" if isinstance(w, (int, float)) else "left"}">{w}</td>'
    return (f'<table style="border-collapse:collapse;margin:8px 0 12px;font-size:0.92em" aria-label="{titel}"><tr>'
            + ''.join(f'<th scope="col" style="{GRAUKOPF}">{k}</th>' for k in kopf) + '</tr>'
            + ''.join('<tr>' + ''.join(map(zelle, z)) + '</tr>' for z in zeilen) + '</table>')


def blatt(zeilen, titel):
    """Ausschnitt einer Tabellenkalkulation mit Spaltenbuchstaben und Zeilennummern; zeilen beginnt mit Zeile 1."""
    zelle = lambda w: f'<td style="{FELD}text-align:{"right" if isinstance(w, (int, float)) else "left"}">{w}</td>'
    kopf = ''.join(f'<th scope="col" style="{GRAUKOPF}">{b}</th>' for b in ' ABCDEF'[:len(zeilen[0]) + 1])
    return (f'<table style="border-collapse:collapse;margin:8px 0 12px;font-size:0.92em" aria-label="{titel}"><tr>{kopf}</tr>'
            + ''.join(f'<tr><th scope="row" style="{GRAUKOPF}">{i}</th>' + ''.join(map(zelle, z)) + '</tr>' for i, z in enumerate(zeilen, 1)) + '</table>')


# ── Hilfen für pruefung: Sie rechnen aus den Daten der Aufgabe ────────────────────────────────────
def zellen(zeilen):
    return {f'{"ABCDEF"[j]}{i}': w for i, z in enumerate(zeilen, 1) for j, w in enumerate(z) if w != ''}


def tk(formel, blatt_):
    """Wert einer Formel wie in der Tabellenkalkulation: Texte und leere Zellen übergehen ANZAHL, MIN, MAX, MITTELWERT und KKLEINSTE."""
    name, spalte, von, bis, rest = re.fullmatch(r'=([A-ZÄ]+)\(([A-F])\$?(\d+):\2\$?(\d+)(?:; (.+))?\)', formel).groups()
    alle = [blatt_[f'{spalte}{i}'] for i in range(int(von), int(bis) + 1) if f'{spalte}{i}' in blatt_]
    zahlen = sorted(w for w in alle if isinstance(w, (int, float)))
    if name == 'KKLEINSTE':
        k = int(rest)
        return zahlen[k - 1] if 1 <= k <= len(zahlen) else 'Fehlermeldung'
    if name == 'ZÄHLENWENN':
        rest = rest.strip('"')
        if rest[0] in '<>':
            return sum(z < float(rest[1:]) if rest[0] == '<' else z > float(rest[1:]) for z in zahlen)
        return sum(str(w) == rest for w in alle)
    return {'SUMME': sum, 'ANZAHL': len, 'MIN': min, 'MAX': max, 'MITTELWERT': lambda z: sum(z) / len(z)}[name](zahlen)


def kopiert(formel, zeilen):
    """Formel nach unten kopiert: Zeilennummern ohne $ davor rücken mit."""
    return re.sub(r'([A-F])(\d+)', lambda m: f'{m[1]}{int(m[2]) + zeilen}', formel)


def quotient(formel, blatt_):
    """Wert von =B2/B5 im Blatt mit der Summe in B5; eine leere Zelle zählt als 0."""
    voll = {**blatt_, 'B5': tk('=SUMME(B2:B4)', blatt_)}
    a, b = (voll.get(z.replace('$', ''), 0) for z in formel[1:].split('/'))
    return a / b if b else 'Fehlermeldung'


def kopierbar(formeln, blatt_):
    """Die einzige Formel für C2, die nach C3 und C4 kopiert in jeder Zeile den richtigen Anteil liefert."""
    n = tk('=SUMME(B2:B4)', blatt_)
    gut = [f for f in formeln if all(quotient(kopiert(f, i), blatt_) == blatt_[f'B{2 + i}'] / n for i in range(3))]
    return code(gut[0]) if len(gut) == 1 else gut


def raenge(liste, wert):
    return tuple(i for i, w in enumerate(sorted(liste), 1) if w == wert)


def einzige(ziel):
    """Der Eintrag der Auswahl von k9, der auf drei Zufallsdatensätzen den gesuchten Wert liefert."""
    import random
    passt = list(FORMELN)
    for start in (3, 8, 21):
        z = random.Random(start)
        zeiten = [round(z.uniform(6, 15), 1) for _ in range(30)]
        zeiten = [w + i / 1000 for i, w in enumerate(zeiten)]                                  # alle verschieden
        befund = ['defekt' if i < z.randint(4, 9) else 'gut' for i in range(30)]
        b = zellen([('Nr.', 'Schaltzeit', 'Befund')] + [(i + 1, a, c) for i, (a, c) in enumerate(zip(zeiten, befund))])
        soll = dict(defekt=befund.count('defekt'), laengste=max(zeiten), drittlaengste=sorted(zeiten)[-3])[ziel]
        passt = [f for f in passt if tk(f, b) == soll]
    return code(passt[0]) if len(passt) == 1 else passt


# ── Daten (erfunden) ──────────────────────────────────────────────────────────────────────────────
LADEN = [23, 41, 18, 35, 27, 35, 52, 30, 18, 44, 35, 26]
KISTEN = [14.2, 13.1, None, 13.8, 15.0, 13.5, 14.6]
AUTOS = 'BEBDH BEBDB HEBDB EBHBD'
FLUEGE = [('Flug', 'Pilotin', 'Dauer [min]', 'Akku am Ende [%]'), (1, 'Lena', 18, 41), (2, 'Yara', 24, 22), (3, 'Lena', 15, 53),
          (4, 'Ivana', 27, 17), (5, 'Yara', 21, 30), (6, 'Ivana', 19, 38)]
REGEN = [('Tag', 'Niederschlag [mm]'), ('Montag', 5.5), ('Dienstag', 0), ('Mittwoch', 12), ('Donnerstag', 'defekt'), ('Freitag', 3.5),
         ('Samstag', 0), ('Sonntag', 9)]
FORMELN = ['=ANZAHL(B2:B31)', '=ANZAHL(C2:C31)', '=ZÄHLENWENN(C2:C31; "defekt")', '=KKLEINSTE(B2:B31; 3)', '=KKLEINSTE(B2:B31; 28)', '=KKLEINSTE(B2:B31; 30)']
BOHRUNG = [48, 31, 57, 39, 44, 52]
KERNE = [('Bohrkern', 'Länge [cm]', 'Rangliste')] + [(i + 1, w, '') for i, w in enumerate(BOHRUNG)]
LATTEN = [('Latte', 'Länge [cm]'), (1, 182), (2, 1.79), (3, 185), (4, '190 cm'), (5, 1810), (6, 188), (7, 184)]
LATTEN_NEU = LATTEN[:2] + [(2, 179), (3, 185), (4, 190), (5, 181)] + LATTEN[6:]
TUEREN = [('Mangel', 'Anzahl', 'Anteil'), ('Kratzer', 24, ''), ('Delle', 12, ''), ('Riss', 4, ''), ('Summe', '', '')]
BROCKI = {'9 bis 11 Uhr': (84, 252), '11 bis 13 Uhr': (96, 144), '13 bis 15 Uhr': (60, 90)}
TEMPO = [28, 31, 26, 34, 29, 30, 37, 25, 32, 28, 30, 33, 27, 29, 41, 30, 26, 35, 28, 31]
ORTE = dict(Dorf=(1500, 10), Au=(900, 20), Berg=(600, 30))                                      # Haushalte; Ja-Stimmen von je 40

HILFEN = dict(tk=tk, code=code, kopiert=kopiert, raenge=raenge, einzige=einzige, LADEN=LADEN, AUTOS=AUTOS, FLUEGE=zellen(FLUEGE), REGEN=zellen(REGEN),
              KERNE=zellen(KERNE), LATTEN=zellen(LATTEN), TUEREN=zellen(TUEREN), quotient=quotient, kopierbar=kopierbar, LATTEN_NEU=zellen(LATTEN_NEU), BROCKI=BROCKI, TEMPO=TEMPO, ORTE=ORTE, BOHRUNG=BOHRUNG,
              KISTEN=[w for w in KISTEN if w])

RANGFORMEL = '=KKLEINSTE(B2:B7; ZEILE()-1)'

AUFGABEN = [

 # ══ 4.1-1 Grundbegriffe: Kern (6 Aufgaben, 22 Teile) ══════════════════════════════════════════════
 dict(id='k1', kompetenz='4.1-1', stufe='kern', titel='Zuordnen: Wer, was, wie viele?', rechner=False, lernen='p1',
  auftrag=r'Eine Gemeinde hat \(380\) Hausanschlüsse für Trinkwasser. Sie will wissen, wie hart das Wasser in den Häusern ist, und lost \(24\) Anschlüsse aus. '
          r'Dort wird die Wasserhärte gemessen. Am Anschluss Nr. \(117\) sind es \(21.5\,^\circ\text{fH}\) (französische Härtegrade). Ordne den richtigen Begriff zu. Ein Begriff bleibt übrig.',
  auswahl=['Grundgesamtheit', 'Stichprobe', 'Stichprobenumfang', 'Merkmal', 'Ausprägung', 'Merkmalsträger'], teile=[
  t(r'die \(24\) ausgelosten Anschlüsse', 'Stichprobe', 'An diesen Anschlüssen wird wirklich gemessen. Sie sind ein Teil aller Anschlüsse.', "'Stichprobe'"),
  t(r'die \(380\) Anschlüsse der Gemeinde', 'Grundgesamtheit', 'Über alle Häuser der Gemeinde will man etwas wissen, nicht nur über die ausgelosten.', "'Grundgesamtheit'"),
  t('die Wasserhärte', 'Merkmal', 'Das Merkmal ist die Eigenschaft, die an jedem Anschluss gemessen wird.', "'Merkmal'"),
  t(r'\(21.5\,^\circ\text{fH}\)', 'Ausprägung', 'Das ist der Wert, den das Merkmal bei einem bestimmten Anschluss annimmt.', "'Ausprägung'"),
  t(r'der Anschluss Nr. \(117\)', 'Merkmalsträger', r'An diesem einzelnen Objekt wird das Merkmal gemessen.<br>Übrig bleibt der Stichprobenumfang. Er ist eine Zahl: \(n = 24\).', "'Merkmalsträger'"),
 ]),

 dict(id='k2', kompetenz='4.1-1', stufe='kern', titel='Zuordnen: Merkmalstypen', rechner=False, lernen='p2',
  auftrag='Welcher Merkmalstyp liegt vor? Ein Typ darf mehrmals vorkommen.', auswahl=['nominal', 'ordinal', 'diskret', 'stetig'], teile=[
  t('Holzart eines Bretts', 'nominal', 'Fichte, Buche, Eiche: Das sind Kategorien ohne Reihenfolge.', "'nominal'"),
  t(r'Kraft, bei der ein Seil reisst, in \(\text{kN}\)', 'stetig', 'Eine Kraft wird gemessen. Zwischen zwei Werten sind immer weitere möglich.', "'stetig'"),
  t('Energieklasse eines Kühlschranks (A bis G)', 'ordinal', 'Die Klassen haben eine Reihenfolge, A ist sparsamer als B. Rechnen kann man damit nicht.', "'ordinal'"),
  t('Tischnummer in einem Restaurant', 'nominal', 'Die Zahl ist nur ein Name für den Tisch. Eine Summe oder ein Mittelwert von Tischnummern sagt nichts aus.', "'nominal'"),
  t('Anzahl Fahrgäste in einem Bus', 'diskret', r'Personen werden gezählt. Zwischen zwei benachbarten Werten wie \(12\) und \(13\) gibt es keinen weiteren.', "'diskret'"),
 ]),

 dict(id='k3', kompetenz='4.1-1', stufe='kern', titel='Ladezeiten', rechner=False, lernen='p3',
  auftrag=r'An einer Schnellladesäule wurden die Ladezeiten von zwölf Elektroautos in Minuten notiert:<br>' + reihe(LADEN) + r'<br>Der kleinste Wert hat Rang \(1\). Gleiche Werte belegen aufeinanderfolgende Ränge.', teile=[
  t('Schreib die Rangliste auf.', reihe(sorted(LADEN)), 'Ordne vom kleinsten zum grössten Wert und streiche jeden übertragenen Wert in der Urliste durch. Mehrfache Werte schreibst du so oft auf, wie sie vorkommen. '
    r'Kontrolle: Auch die Rangliste hat \(12\) Werte.', 'tuple(sorted(LADEN))', werte=dict()),
  t(r'Welche Ränge belegt der Wert \(35\)?', r'die Ränge \(7\), \(8\) und \(9\)', r'Vor \(35\) stehen sechs Werte: ' + reihe([w for w in sorted(LADEN) if w < 35]) + r'. Der Wert \(35\) kommt dreimal vor und belegt die nächsten drei Plätze.', 'raenge(LADEN, 35)', terme=False),
  t(r'Ein dreizehntes Auto lädt \(29\) Minuten. Welchen Rang hat jetzt der Wert \(44\)?', r'Rang \(12\)', r'Bisher hatte \(44\) den Rang \(11\), nur \(52\) ist grösser. Der neue Wert ist kleiner als \(44\) und schiebt sich davor. Darum rückt \(44\) um einen Platz nach hinten.',
    'raenge([*LADEN, 29], 44)', terme=False),
 ]),

 dict(id='k4', kompetenz='4.1-1', stufe='kern', titel='Ein Wert ist unlesbar', rechner=False, lernen='p3',
  auftrag=r'Sieben Kisten Birnen wurden gewogen, die Massen stehen in Kilogramm da. Ein Wert ist verschmiert:<br>' + '; '.join(r'\(\square\)' if w is None else rf'\({w}\)' for w in KISTEN)
          + r'<br>Du weisst noch: Alle sieben Werte sind verschieden, und \(13.8\) hat den Rang \(4\).', teile=[
  t(r'Ist der verschmierte Wert kleiner oder grösser als \(13.8\)?', 'kleiner', r'Rang \(4\) heisst: Drei Werte sind kleiner als \(13.8\). Lesbar sind davon nur zwei, nämlich \(13.1\) und \(13.5\). Der dritte ist der verschmierte.',
    "'kleiner' if raenge(KISTEN, 13.8)[0] < 4 else 'grösser'"),
  t(r'Welchen Rang hat \(14.6\)?', r'Rang \(6\)', r'Nur \(15.0\) ist grösser. Bei sieben Werten hat der grösste den Rang \(7\), der zweitgrösste den Rang \(6\).', 'raenge([*KISTEN, 13.0], 14.6)', terme=False),
  t('Welche Ränge kann der verschmierte Wert haben?', r'Rang \(1\), \(2\) oder \(3\)', r'Er ist kleiner als \(13.8\). Unter \(13.1\) hätte er den Rang \(1\), zwischen \(13.1\) und \(13.5\) den Rang \(2\), zwischen \(13.5\) und \(13.8\) den Rang \(3\).',
    'tuple(sorted({raenge([*KISTEN, w], w)[0] for w in (12.9, 13.0, 13.2, 13.4, 13.6, 13.7)}))', terme=False),
 ]),

 dict(id='k5', kompetenz='4.1-1', stufe='kern', titel='Autos auszählen', rechner=False, lernen='p4',
  auftrag=r'In einer Tiefgarage wurde bei \(20\) Autos der Antrieb notiert: B für Benzin, D für Diesel, E für Elektro, H für Hybrid.<br><strong>' + ' &emsp; '.join(f'<span class="lpf-nb">{" ".join(g)}</span>' for g in AUTOS.split()) + '</strong>', teile=[
  t('Gib für jeden Antrieb die absolute Häufigkeit an.', r'B: \(9\), D: \(4\), E: \(4\), H: \(3\)', r'Mach eine Strichliste und geh die Urliste nur einmal durch. Kontrolle: \(9 + 4 + 4 + 3 = 20\).', "tuple(AUTOS.count(x) for x in 'BDEH')"),
  t('Gib die relativen Häufigkeiten in Prozent an.', r'B: \(45\,\%\), D: \(20\,\%\), E: \(20\,\%\), H: \(15\,\%\)',
    r'Teile jede absolute Häufigkeit durch den Stichprobenumfang \(20\):\[ \frac{9}{20} = 0.45 = 45\,\% \]\[ \frac{4}{20} = 0.2 = 20\,\% \]\[ \frac{3}{20} = 0.15 = 15\,\% \]Kontrolle: Zusammen sind es \(100\,\%\).', "tuple(AUTOS.count(x)/20 for x in 'BDEH')"),
  t('Danach fahren noch fünf Elektroautos ein. Wie gross ist jetzt die relative Häufigkeit von E?', r'\(36\,\%\)', r'Zähler und Nenner wachsen beide um \(5\):\[ \frac{4 + 5}{20 + 5} = \frac{9}{25} = 36\,\% \]', "(AUTOS.count('E') + 5)/(20 + 5)"),
 ]),

 dict(id='k6', kompetenz='4.1-1', stufe='kern', titel='Aus Anteilen schliessen', rechner=False, lernen='p4',
  auftrag='In einer Umfrage gibt jede Person genau eine Antwort.', teile=[
  t(r'Auf eine Frage gibt es nur «Ja» und «Nein». «Nein» sagen \(35\,\%\), und «Ja» sagen \(24\) Personen mehr als «Nein». Wie viele Personen wurden befragt?', r'\(80\)',
    r'«Ja» sagen \(100\,\% - 35\,\% = 65\,\%\). Der Unterschied ist \(65\,\% - 35\,\% = 30\,\%\), und das sind \(24\) Personen. Dann ist \(1\,\%\) gleich \(24 : 30 = 0.8\) Personen, und \(100\,\%\) sind \(100 \cdot 0.8 = 80\) Personen.<br>'
    r'Kontrolle: \(0.35 \cdot 80 = 28\) und \(0.65 \cdot 80 = 52\), der Unterschied ist \(24\).', '24/((1 - 0.35) - 0.35)', terme=False),
  t(r'Für vier Antworten stehen in einem Bericht die relativen Häufigkeiten \(0.28\), \(0.35\), \(0.22\) und \(0.25\). Nur die letzte ist falsch. Wie heisst sie richtig?', r'\(0.15\)',
    r'Alle relativen Häufigkeiten zusammen geben \(1\). Hier ist die Summe \(1.1\), also um \(0.1\) zu gross.\[ 1 - 0.28 - 0.35 - 0.22 = 0.15 \]', '1 - 0.28 - 0.35 - 0.22', terme=False),
  t(r'Bei \(25\) Befragten soll eine Antwort die relative Häufigkeit \(0.3\) haben, ohne Rundung. Ist das möglich?', 'nein',
    r'Die absolute Häufigkeit wäre \(0.3 \cdot 25 = 7.5\). Gezählt werden aber ganze Personen. Möglich sind nur Vielfache von \(\frac{1}{25} = 0.04\), zum Beispiel \(0.28\) oder \(0.32\).', "'ja' if any(gleich(k/25, 0.3) for k in range(26)) else 'nein'"),
 ]),

 # ══ 4.1-2 Tabellenkalkulation: Kern (5 Aufgaben, 16 Teile) ════════════════════════════════════════
 dict(id='k7', kompetenz='4.1-2', stufe='kern', titel='Drohnenflüge', rechner=False, lernen='p5', lang=True,
  auftrag='Eine Vermessungsfirma führt Buch über die Flüge ihrer Drohne.', bild=blatt(FLUEGE, 'Tabelle mit den Spalten A bis D und den Zeilen 1 bis 7'), teile=[
  t('Was ist hier ein Merkmalsträger, und welche drei Merkmale werden zu ihm notiert?', 'Merkmalsträger: ein Flug. Merkmale: Pilotin, Dauer und Akkustand am Ende.',
    'Jede Zeile ab Zeile 2 gehört zu einem Flug. Jede Spalte gehört zu einem Merkmal, sein Name steht in Zeile 1. Spalte A nummeriert nur die Flüge.', "[FLUEGE[z] for z in ('B1', 'C1', 'D1')] == ['Pilotin', 'Dauer [min]', 'Akku am Ende [%]']", platz=11),
  t('Beschreib in einem Satz, was in der Zelle ' + code('D5') + ' steht.', r'Nach Flug \(4\) hatte der Akku noch \(17\,\%\).', r'Spalte D enthält den Akkustand am Ende. In Zeile \(5\) steht Flug \(4\), denn Zeile \(1\) ist für die Überschriften da.', "(FLUEGE['A5'], FLUEGE['D5']/100)", terme=False, platz=11),
  t(r'Unten kommen \(35\) weitere Flüge dazu, einer je Zeile. Welcher Bereich enthält dann alle Flugdauern?', code('C2:C42'), r'Dann sind es \(6 + 35 = 41\) Flüge. Der erste steht in Zeile \(2\), der letzte in Zeile \(41 + 1 = 42\). Die Dauer steht in Spalte C.', "code(f'C2:C{6 + 35 + 1}')", platz=11),
 ]),

 dict(id='k8', kompetenz='4.1-2', stufe='kern', titel='Was zeigt die Zelle?', rechner=False, lernen='p6',
  auftrag='Eine Wetterstation hat eine Woche lang den Niederschlag gemessen. Am Donnerstag ist das Gerät ausgefallen. Welche Zahl liefert die Formel?', bild=blatt(REGEN, 'Tabelle mit den Spalten A und B und den Zeilen 1 bis 8'), teile=[
  t(code('=ANZAHL(B2:B8)'), r'\(6\)', r'ANZAHL zählt nur Zellen mit einer Zahl. «defekt» ist ein Text und zählt nicht. Die Null zählt dagegen mit, sie ist ein Messwert.', "tk('=ANZAHL(B2:B8)', REGEN)", platz=9),
  t(code('=KKLEINSTE(B2:B8; 3)'), r'\(3.5\)', 'Gesucht ist der Wert mit Rang 3. Die Rangliste ist ' + r'\(0\); \(0\); \(3.5\); \(5.5\); \(9\); \(12\)' + '. Auf den Rängen 1 und 2 stehen die beiden Nullen.', "tk('=KKLEINSTE(B2:B8; 3)', REGEN)", platz=9),
  t(code('=MITTELWERT(B2:B8)'), r'\(5\)', r'Der Mittelwert ist die Summe geteilt durch die Anzahl. Der Text wird übergangen, also wird durch \(6\) geteilt, nicht durch \(7\):\[ \frac{5.5 + 0 + 12 + 3.5 + 0 + 9}{6} = \frac{30}{6} = 5 \]', "tk('=MITTELWERT(B2:B8)', REGEN)", platz=9),
  t(code('=ZÄHLENWENN(B2:B8; 0)'), r'\(2\)', 'Die Formel zählt die Zellen, in denen genau 0 steht. Das sind Dienstag und Samstag, also die Tage, an denen die Station keinen Niederschlag gemessen hat.', "tk('=ZÄHLENWENN(B2:B8; 0)', REGEN)", platz=9),
 ]),

 dict(id='k9', kompetenz='4.1-2', stufe='kern', titel='Zuordnen: Welche Formel passt?', rechner=False, lernen='p6',
  auftrag=r'Ein Labor hat \(30\) Relais getestet. In ' + code('B2:B31') + ' steht die Schaltzeit in Millisekunden, alle Werte sind verschieden. In ' + code('C2:C31') + ' steht der Befund, «gut» oder «defekt». Welche Formel liefert die gesuchte Zahl? Drei Formeln bleiben übrig.',
  auswahl=[code(f) for f in FORMELN], teile=[
  t('Anzahl der defekten Relais', code(FORMELN[2]), 'ZÄHLENWENN zählt die Zellen, die ein Kriterium erfüllen. Der Befund steht in Spalte C, der gesuchte Text gehört in Anführungszeichen. ANZAHL zählt nur Zahlen, in Spalte C also keine Zelle.', "einzige('defekt')"),
  t('die längste Schaltzeit', code(FORMELN[5]), r'Der grösste von \(30\) Werten hat den Rang \(30\).', "einzige('laengste')"),
  t('die drittlängste Schaltzeit', code(FORMELN[4]), r'Die längste hat den Rang \(30\), die zweitlängste \(29\), die drittlängste \(28\). Mit \(k = 3\) erhält man die dritt<em>kürzeste</em>.', "einzige('drittlaengste')"),
 ]),

 dict(id='k10', kompetenz='4.1-2', stufe='kern', titel='Eine Formel nach unten kopieren', rechner=False, lernen='p6', lang=True,
  auftrag='In Spalte C soll die Rangliste entstehen. In ' + code('C2') + ' steht ' + code(RANGFORMEL) + '. Die Formel wird nach unten bis ' + code('C7') + ' kopiert. Dabei wächst jede Zeilennummer in der Formel mit, ausser vor ihr steht ein '
          + code('$') + '. ' + code('ZEILE()') + ' liefert die Nummer der Zeile, in der die Formel steht.', bild=blatt(KERNE, 'Tabelle mit den Spalten A bis C und den Zeilen 1 bis 7, Spalte C ist noch leer'), teile=[
  t('Welche Formel steht nach dem Kopieren in ' + code('C4') + '?', code('=KKLEINSTE(B4:B9; ZEILE()-1)'), r'Von ' + code('C2') + ' nach ' + code('C4') + ' sind es zwei Zeilen. Aus ' + code('B2') + ' wird ' + code('B4') + ', aus ' + code('B7') + ' wird ' + code('B9') + '.', "code(kopiert('=KKLEINSTE(B2:B7; ZEILE()-1)', 2))", platz=12),
  t('Welche Zahl zeigt ' + code('C4') + ', und welche müsste dort stehen?', r'Sie zeigt \(52\) statt \(44\).', r'In Zeile \(4\) ist ' + code('ZEILE()-1') + r' gleich \(3\). Der verschobene Bereich enthält nur noch ' + reihe(BOHRUNG[2:]) + r', die Zellen darunter sind leer. Davon ist \(52\) der drittkleinste Wert.<br>Unter allen sechs Werten ' + reihe(sorted(BOHRUNG)) + r' ist der drittkleinste \(44\).',
    "(tk('=KKLEINSTE(B4:B9; 3)', KERNE), sorted(BOHRUNG)[2])", terme=False, platz=12),
  t('Wie muss die Formel in ' + code('C2') + ' heissen, damit das Kopieren stimmt? Welche Zahl steht dann in ' + code('C5') + '?', code('=KKLEINSTE(B$2:B$7; ZEILE()-1)') + r', in ' + code('C5') + r' steht \(48\)', r'Das Zeichen ' + code('$') + ' vor den Zeilennummern hält den Bereich fest. ' + code('ZEILE()-1')
    + r' darf mitwachsen, das ist der Rang. In Zeile \(5\) ist er \(4\), und der viertkleinste Wert ist \(48\).<br>Auch ' + code('$B$2:$B$7') + ' ist richtig. Das ' + code('$') + ' vor dem B braucht es nur, wenn man nach rechts kopiert.', "tk(kopiert('=KKLEINSTE(B$2:B$7; 4)', 3), KERNE)", terme=False, platz=12),
 ]),

 dict(id='k11', kompetenz='4.1-2', stufe='kern', titel='Anteile in der Tabelle', rechner=False, lernen='p6', lang=True,
  auftrag='Bei der Kontrolle von Türen wurde die Art der Mängel gezählt. ' + code('B5') + ' soll die Summe zeigen, Spalte C die relativen Häufigkeiten. SUMME addiert die Zahlen eines Bereichs.',
  bild=blatt(TUEREN, 'Tabelle mit den Spalten A bis C und den Zeilen 1 bis 5, die Summe und Spalte C sind noch leer'), teile=[
  t('Welche Formel gehört in ' + code('B5') + ', und welche Zahl zeigt sie?', code('=SUMME(B2:B4)') + r', sie zeigt \(40\)', r'Der Bereich reicht von der ersten bis zur letzten Anzahl: \(24 + 12 + 4 = 40\). Auch ' + code('=B2+B3+B4') + ' ist richtig.', "tk('=SUMME(B2:B4)', TUEREN)", terme=False, platz=12),
  t('In ' + code('C2') + ' steht eine Formel, die du bis ' + code('C4') + ' kopieren kannst. Wie heisst sie?', code('=B2/B$5'), 'Der Anteil ist die Anzahl geteilt durch die Summe. Der Zähler soll beim Kopieren mitwachsen, der Nenner nicht. Darum steht das ' + code('$') + ' nur vor der 5. Auch ' + code('=B2/$B$5') + ' ist richtig.',
    "kopierbar(['=B2/B5', '=B2/B$5', '=B$2/B$5', '=B$2/B5'], TUEREN)", platz=12),
  t('Welche Zahlen stehen dann in ' + code('C2') + ' bis ' + code('C4') + '? Was geschieht in ' + code('C3') + ', wenn das ' + code('$') + ' fehlt?', r'\(0.6\), \(0.3\) und \(0.1\). Ohne ' + code('$') + ' zeigt ' + code('C3') + ' eine Fehlermeldung.',
    r'\[ \frac{24}{40} = 0.6 \]\[ \frac{12}{40} = 0.3 \]\[ \frac{4}{40} = 0.1 \]Kontrolle: Zusammen geben sie \(1\).<br>Ohne ' + code('$') + ' heisst die Formel in ' + code('C3') + ' ' + code('=B3/B6') + '. Die Zelle ' + code('B6') + ' ist leer und zählt als 0, und durch 0 kann man nicht teilen.',
    "tuple(quotient(kopiert('=B2/B$5', i), TUEREN) for i in range(3)) if quotient(kopiert('=B2/B5', 1), TUEREN) == 'Fehlermeldung' else None", terme=False, platz=16),
 ]),

 # ══ 4.1-3 Datengewinnung und Datenqualität: Kern (6 Aufgaben, 21 Teile) ═══════════════════════════
 dict(id='k12', kompetenz='4.1-3', stufe='kern', titel='Zuordnen: Woher kommen die Daten?', rechner=False, lernen='p7',
  auftrag='<strong>Befragung:</strong> Personen geben selbst Auskunft. <strong>Beobachtung:</strong> Es wird gezählt oder gemessen, was ohnehin geschieht. <strong>Experiment:</strong> Eine Bedingung wird gezielt verändert und ihre Wirkung gemessen. '
          '<strong>Vorhandene Daten:</strong> Sie wurden früher für einen anderen Zweck gesammelt.<br>Welche Art liegt vor?', auswahl=['Befragung', 'Beobachtung', 'Experiment', 'Vorhandene Daten'], teile=[
  t('Eine Schlaufe im Asphalt erfasst jedes Fahrzeug, das darüberfährt.', 'Beobachtung', 'Die Fahrzeuge fahren auch ohne die Schlaufe vorbei. Sie werden nur gezählt, niemand gibt Auskunft.', "'Beobachtung'"),
  t(r'Ein Labor lagert gleiche Brote bei \(5\), \(15\) und \(25\,^\circ\text{C}\) und zählt die Tage bis zum ersten Schimmel.', 'Experiment', 'Das Labor verändert gezielt eine Bedingung, die Temperatur. Alles andere bleibt gleich. So lässt sich die Wirkung der Temperatur erkennen.', "'Experiment'"),
  t('Patientinnen geben am Telefon an, wie lange sie in der letzten Nacht geschlafen haben.', 'Befragung', 'Gemessen wird der Schlaf nicht. Die Angaben hängen von der Erinnerung und der Ehrlichkeit der Befragten ab.', "'Befragung'"),
  t(r'Für eine Arbeit über Hitzetage wertet Nina die Aufzeichnungen einer Wetterstation aus den letzten \(40\) Jahren aus.', 'Vorhandene Daten', 'Nina misst nicht selbst. Sie muss prüfen, ob die alten Daten zu ihrer Frage passen, zum Beispiel ob die Station immer am gleichen Ort stand.', "'Vorhandene Daten'"),
 ]),

 dict(id='k13', kompetenz='4.1-3', stufe='kern', titel='Wer fehlt in der Stichprobe?', rechner=False, lernen='p7',
  auftrag='Zu jeder Frage steht, wer oder was untersucht wird. Fällt das Ergebnis eher zu hoch oder eher zu tief aus?', auswahl=['eher zu hoch', 'eher zu tief'], teile=[
  t('Welcher Anteil der Haushalte hat keinen Internetanschluss? Ausgewertet wird eine Online-Umfrage.', 'eher zu tief', 'Haushalte ohne Anschluss können kaum mitmachen. Gerade sie fehlen, der Anteil wird unterschätzt.', "'eher zu tief'"),
  t('Wie viele Jahre läuft eine Waschmaschine bis zum ersten Defekt? Ausgewertet werden die Maschinen, die in den ersten fünf Jahren in die Reparatur kamen.', 'eher zu tief', 'Maschinen, die länger als fünf Jahre ohne Defekt laufen, kommen in den Daten nicht vor. Alle ausgewerteten Zeiten sind höchstens fünf Jahre.', "'eher zu tief'"),
  t('Wie viel Strom braucht ein Haushalt einer Gemeinde durchschnittlich pro Jahr? Ausgewertet werden nur Einfamilienhäuser.', 'eher zu hoch', 'Es fehlen die Wohnungen in Mehrfamilienhäusern. Sie sind meist kleiner, und dort leben oft weniger Personen. Sie brauchen darum im Durchschnitt weniger Strom als ein Einfamilienhaus.', "'eher zu hoch'"),
 ]),

 dict(id='k14', kompetenz='4.1-3', stufe='kern', titel='Fragen verbessern', rechner=False, lernen='p8', lang=True,
  auftrag='Jede Frage aus einem Fragebogen hat mindestens eine deutliche Schwäche. Nenne sie und verbessere die Frage oder die Antworten.', teile=[
  t('«Unterstützen Sie den dringend nötigen Ausbau der Ladestationen?»<br>Antworten: «ja», «nein»', 'Die Wörter «dringend nötig» werten. Besser: «Sollen mehr Ladestationen gebaut werden?» mit «ja», «nein», «weiss nicht»',
    'Die Frage sagt schon, was richtig sein soll, und drängt zum Ja. Eine Frage, die eine Antwort nahelegt, heisst Suggestivfrage. Neutral ist sie ohne Wertung und mit einer Antwort für Unentschiedene.', 'True', platz=14),
  t('«Wie zufrieden sind Sie mit den Preisen und der Auswahl?»<br>Antworten: «sehr», «eher», «eher nicht», «gar nicht»', 'Es sind zwei Fragen in einer. Besser: je eine Frage zu den Preisen und zur Auswahl.',
    'Wer die Auswahl gut findet und die Preise zu hoch, kann nicht passend antworten. Beim Auswerten weiss niemand, worauf sich die Antwort bezieht.', 'True', platz=14),
  t(r'«Wie viele Stunden arbeiten Sie pro Woche am Bildschirm?»<br>Antworten: <span class="lpf-nb">«\(0\) bis \(10\)»</span>, <span class="lpf-nb">«\(10\) bis \(20\)»</span>, <span class="lpf-nb">«\(20\) bis \(30\)»</span><br>Hier sind es zwei Schwächen.', r'Die Antworten überschneiden sich bei \(10\) und \(20\), und über \(30\) fehlt eine. Besser: <span class="lpf-nb">«unter \(10\)»</span>, <span class="lpf-nb">«\(10\) bis unter \(20\)»</span>, <span class="lpf-nb">«\(20\) bis unter \(30\)»</span>, <span class="lpf-nb">«\(30\) und mehr»</span>',
    r'Wer \(10\) Stunden arbeitet, kann zwei Antworten ankreuzen. Wer \(38\) Stunden arbeitet, findet keine. Zu jedem Wert muss genau eine Antwort gehören.',
    '(10, 20, 30, None, None, None, None, None, None, [sum(a <= h <= b for a, b in ((0, 10), (10, 20), (20, 30))) for h in (10, 20, 38)] == [2, 2, 0] and [sum(a <= h < b for a, b in ((0, 10), (10, 20), (20, 30), (30, 169))) for h in (10, 20, 38)] == [1, 1, 1])', platz=14, terme=False),
 ]),

 dict(id='k15', kompetenz='4.1-3', stufe='kern', titel='Zuordnen: Was ist schiefgegangen?', rechner=False, lernen='p8',
  auftrag='<strong>Systematischer Fehler:</strong> Das Gerät oder die Methode verschiebt alle Werte in dieselbe Richtung. <strong>Zufälliger Fehler:</strong> Die Werte schwanken bei jeder Messung ein wenig, nach oben und nach unten. '
          '<strong>Übertragungsfehler:</strong> Ein Wert wird falsch notiert oder abgetippt. <strong>Fälschung:</strong> Jemand verändert oder entfernt Daten mit Absicht.<br>Was liegt vor?', auswahl=['systematischer Fehler', 'zufälliger Fehler', 'Übertragungsfehler', 'Fälschung'], teile=[
  t(r'Eine Waage zeigt schon \(4\,\text{g}\), wenn nichts darauf liegt. Damit werden alle Teebeutel gewogen.', 'systematischer Fehler', r'Jede Masse ist um \(4\,\text{g}\) zu gross. Auch viele Messungen helfen nicht. Man muss die Waage richtig einstellen oder von jedem Wert \(4\,\text{g}\) abziehen.', "'systematischer Fehler'"),
  t('Livia liest den Wasserstand in einem Messzylinder ab. Zwischen zwei Strichen muss sie schätzen, einmal schätzt sie etwas zu viel, einmal etwas zu wenig.', 'zufälliger Fehler', 'Das Schätzen gelingt nicht jedes Mal gleich gut, und die Abweichung geht in beide Richtungen. Ganz vermeiden lässt sich das nicht. Der Mittelwert aus mehreren Ablesungen gleicht die Fehler zum Teil aus.', "'zufälliger Fehler'"),
  t('Drei Messwerte liegen über dem erlaubten Grenzwert. Der Betrieb lässt sie im Protokoll weg.', 'Fälschung', 'Unerwünschte Werte wegzulassen verändert das Ergebnis mit Absicht. Ein auffälliger Wert darf nur weg, wenn ein Messfehler nachgewiesen ist, und das gehört ins Protokoll.', "'Fälschung'"),
  t(r'Im Protokoll steht \(407\) Ohm, in der Tabelle \(47\) Ohm. Alle anderen Werte liegen zwischen \(395\) und \(420\) Ohm.', 'Übertragungsfehler', 'Beim Abtippen ging die Null verloren. Der Wert fällt auf, weil er weit neben allen anderen liegt. Ein solcher Blick auf die Daten heisst Plausibilitätskontrolle.', "'Übertragungsfehler'"),
 ]),

 dict(id='k16', kompetenz='4.1-3', stufe='kern', titel='Was folgt aus der Tabelle?', rechner=False, lernen='p7', lang=True,
  auftrag='Ein Brockenhaus hat an einem Samstag gezählt, wie viele Personen eingekauft und wie viele Gegenstände sie gekauft haben. «Richtig» heisst: Die Aussage folgt aus der Tabelle. «Falsch» heisst: Sie folgt nicht daraus. Es können mehrere Aussagen richtig sein.',
  bild=tabelle(('Zeit', 'Personen', 'Gegenstände'), [(z, *w) for z, w in BROCKI.items()], 'Personen und verkaufte Gegenstände in drei Zeitabschnitten'), teile=[
  t(r'\(35\,\%\) der Personen haben zwischen \(9\) und \(11\) Uhr eingekauft.', 'Richtig', r'Insgesamt waren es \(84 + 96 + 60 = 240\) Personen. Davon kamen \(\frac{84}{240} = 0.35 = 35\,\%\) zwischen \(9\) und \(11\) Uhr.', "gleich(BROCKI['9 bis 11 Uhr'][0]/sum(p for p, _ in BROCKI.values()), 0.35)"),
  t(r'Zwischen \(9\) und \(11\) Uhr hat jede Person drei Gegenstände gekauft.', 'Falsch', r'Richtig ist nur der Durchschnitt: \(252 : 84 = 3\). Wie sich die Gegenstände auf die Personen verteilen, steht nicht in der Tabelle. Jemand kann einen gekauft haben, jemand anderes zehn.', "not gleich(BROCKI['9 bis 11 Uhr'][1]/BROCKI['9 bis 11 Uhr'][0], 3)"),
  t('Am Samstag kaufen mehr Leute ein als an den anderen Tagen.', 'Falsch', 'Das kann stimmen, folgt aber nicht aus der Tabelle. Gezählt wurde nur an einem einzigen Tag, es fehlt der Vergleich.', 'len({"Samstag"}) > 1'),
  t(r'Mehr als die Hälfte der Gegenstände wurde zwischen \(9\) und \(11\) Uhr verkauft.', 'Richtig', r'Verkauft wurden \(252 + 144 + 90 = 486\) Gegenstände. Die Hälfte davon ist \(243\), und \(252 \gt 243\).', "BROCKI['9 bis 11 Uhr'][1] > sum(g for _, g in BROCKI.values())/2"),
 ]),

 dict(id='k17', kompetenz='4.1-3', stufe='kern', titel='Drei Messungen beurteilen', rechner=False, lernen='p8', lang=True,
  auftrag='Richtig oder falsch? Begründe.', teile=[
  t('Mia und Jonas bestimmen mit einer Farbkarte, welche Aprikosen einer Kiste reif sind. Unabhängig voneinander wählen sie dieselben Früchte aus. Das spricht dafür, dass die Messung objektiv ist.', 'Richtig',
    'Objektiv heisst: Das Ergebnis hängt nicht davon ab, wer misst. Nach Augenmass wäre das anders, denn jede Person hält etwas anderes für reif.', 'True'),
  t(r'Eine Fahrzeugwaage misst auf \(20\,\text{kg}\) genau. Um Kiesladungen von rund \(12\,\text{t}\) zu vergleichen, die sich um mehrere hundert Kilogramm unterscheiden, ist sie genau genug.', 'Richtig',
    r'Die Unsicherheit von \(20\,\text{kg}\) ist viel kleiner als die Unterschiede, um die es geht. Genauigkeit muss zum Zweck passen, sie muss nicht möglichst gross sein.', '20 < 200/5'),
  t(r'Ein Thermometer zeigt \(21.34\,^\circ\text{C}\), sein Fühler misst auf \(0.5\,^\circ\text{C}\) genau. Dann ist die Temperatur auf Hundertstelgrad genau bekannt.', 'Falsch',
    r'Die Anzeige hat mehr Stellen, als der Fühler hergibt. Die Temperatur kann irgendwo zwischen \(20.84\,^\circ\text{C}\) und \(21.84\,^\circ\text{C}\) liegen. Sinnvoll ist die Angabe «rund \(21\,^\circ\text{C}\)».', '0.5 <= 0.01'),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.1-1', stufe='vertiefung', titel='Im Käsekeller', rechner=False, lernen='p1', lang=True,
  auftrag=r'In einem Keller lagern \(480\) Käselaibe. Eine Maschine wägt jeden davon. Wird die ganze Grundgesamtheit untersucht, ist es eine Vollerhebung, sonst eine Stichprobe. Entscheide und begründe.', teile=[
  t(r'Gefragt ist: Wie viele der Laibe in diesem Keller sind schwerer als \(7\,\text{kg}\)?', 'Vollerhebung', r'Die Grundgesamtheit sind die \(480\) Laibe im Keller, und alle werden gewogen. Der Umfang der Messung ist gleich gross wie die Grundgesamtheit.', "'Vollerhebung' if 480 == 480 else 'Stichprobe'"),
  t('Gefragt ist: Wie schwer sind die Laibe, die diese Käserei in einem Jahr herstellt?', 'Stichprobe', r'Die Daten sind dieselben, die Frage ist eine andere. Jetzt gehören alle Laibe eines Jahres zur Grundgesamtheit. Die \(480\) im Keller sind nur ein Teil davon. '
    'Zufällig ausgewählt sind sie nicht: Im Winter hergestellte Laibe könnten anders sein als jene vom Sommer.', "'Stichprobe'"),
  t(r'Um den Geschmack zu beurteilen, schneidet man nur \(12\) Laibe an. Nenne zwei Gründe, warum man hier keine Vollerhebung macht.', 'Zum Beispiel: Angeschnittene Laibe lassen sich nicht mehr ganz verkaufen. Und alle zu probieren dauert zu lange.',
    r'Beim Wägen bleibt der Laib heil, beim Probieren nicht. Bei einer Vollerhebung wären alle \(480\) Laibe angeschnitten. Darum genügt eine Stichprobe, am besten eine ausgeloste. Auch die Kosten sind ein richtiger Grund.', 'True', platz=14),
 ]),

 dict(id='v2', kompetenz='4.1-2', stufe='vertiefung', titel='Verdächtige Einträge', rechner=False, lernen='p5', lang=True,
  auftrag='Die Längen von sieben ähnlichen Latten wurden erfasst. Abgelesen wurde richtig, aber beim Eintippen ging dreimal etwas schief.', bild=blatt(LATTEN, 'Tabelle mit den Spalten A und B und den Zeilen 1 bis 8'), teile=[
  t('Was liefern ' + code('=ANZAHL(B2:B8)') + ' und ' + code('=MAX(B2:B8)') + ' vor der Korrektur? MAX steht für den grössten Wert.', r'\(6\) und \(1810\)', r'In ' + code('B5') + r' steht wegen der Einheit ein Text. ANZAHL zählt ihn nicht mit, es bleiben \(6\) Zahlen. MAX kennt die Einheit nicht und nimmt die grösste Zahl, auch wenn \(1810\,\text{cm}\) für eine Latte unmöglich ist.',
    "(tk('=ANZAHL(B2:B8)', LATTEN), tk('=MAX(B2:B8)', LATTEN))", platz=12),
  t('Welche drei Zellen musst du korrigieren, und welche Zahl gehört hinein?', code('B3') + r': \(179\), ' + code('B5') + r': \(190\), ' + code('B6') + r': \(181\)',
    r'Alle Latten sind ungefähr gleich lang, rund \(1.8\,\text{m}\).<br>' + code('B3') + r' wurde in Metern notiert: \(1.79 \cdot 100 = 179\).<br>' + code('B5') + ' enthält die Einheit. Sie gehört nur in die Überschrift.<br>' + code('B6') + r' wurde in Millimetern notiert: \(1810 : 10 = 181\).', '(1.79*100, 190, 1810/10)', terme=False, platz=12),
  t('Was liefern nach der Korrektur ' + code('=ANZAHL(B2:B8)') + ' und ' + code('=KKLEINSTE(B2:B8; 2)') + '?', r'\(7\) und \(181\)', 'Jetzt stehen in allen sieben Zellen Zahlen. Die Rangliste ist ' + reihe(sorted(z[1] for z in LATTEN_NEU[1:])) + r'. Rang \(2\) hat der Wert \(181\).',
    "(tk('=ANZAHL(B2:B8)', LATTEN_NEU), tk('=KKLEINSTE(B2:B8; 2)', LATTEN_NEU))", platz=12),
 ]),

 dict(id='v3', kompetenz='4.1-3', stufe='vertiefung', titel='Drei Ortsteile', rechner=True, lernen='p7', lang=True,
  auftrag=r'Eine Gemeinde hat \(3000\) Haushalte: \(1500\) im Dorf, \(900\) in der Au und \(600\) am Berg. Sie will \(120\) Haushalte fragen, ob sie einen Nachtbus wünschen.', teile=[
  t('Jeder Ortsteil soll in der Stichprobe denselben Anteil haben wie in der Gemeinde. Wie viele Haushalte sind je Ortsteil auszulosen?', r'Dorf: \(60\), Au: \(36\), Berg: \(24\)',
    r'Die Stichprobe umfasst \(\frac{120}{3000} = 0.04 = 4\,\%\) der Haushalte. Dieser Anteil gilt in jedem Ortsteil:\[ 0.04 \cdot 1500 = 60 \]\[ 0.04 \cdot 900 = 36 \]\[ 0.04 \cdot 600 = 24 \]Kontrolle: \(60 + 36 + 24 = 120\).', '(120/3000*1500, 120/3000*900, 120/3000*600)', terme=False),
  t(r'Ausgelost wurden stattdessen in jedem Ortsteil \(40\). Ja sagen im Dorf \(10\), in der Au \(20\), am Berg \(30\). Die Gemeinde schreibt: «Die Hälfte aller Haushalte wünscht einen Nachtbus.» Berechne einen besseren Schätzwert in Prozent.', r'\(42.5\,\%\)',
    r'Von den \(120\) Antworten sind \(60\) ein Ja. Der Berg mit seinen vielen Ja ist aber zu stark vertreten. Rechne darum jeden Ortsteil einzeln auf seine Haushalte hoch:\[ \frac{10}{40} \cdot 1500 = 375 \]\[ \frac{20}{40} \cdot 900 = 450 \]\[ \frac{30}{40} \cdot 600 = 450 \]'
    r'Zusammen sind es \(375 + 450 + 450 = 1275\) von \(3000\) Haushalten.\[ \frac{1275}{3000} = 0.425 = 42.5\,\% \]', 'sum(h*ja/40 for h, ja in ORTE.values())/sum(h for h, _ in ORTE.values())', terme=False),
  t(r'Wie lost man im Dorf \(60\) von \(1500\) Haushalten so aus, dass jeder dieselbe Chance hat?', r'Zum Beispiel alle Haushalte von \(1\) bis \(1500\) nummerieren und mit einem Zufallsgenerator \(60\) verschiedene Nummern ziehen.',
    'Wichtig sind zwei Dinge: eine vollständige Liste aller Haushalte und eine Auswahl, die niemand beeinflusst. Wer einfach an den ersten Türen läutet oder Freiwillige sucht, hat keine Zufallsstichprobe.', 'True', platz=14),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='4.1-3', stufe='zusatz', titel='Wie viele Karpfen sind im Weiher?', rechner=True, lernen='p7', lang=True,
  auftrag=r'Eine Biologin fängt \(60\) Karpfen, markiert sie und setzt sie zurück. Zwei Wochen später fängt sie \(75\) Karpfen, davon sind \(18\) markiert. Nimm an, dass dieser zweite Fang ein gutes Abbild aller Karpfen ist und dass keine dazugekommen oder gestorben sind.', teile=[
  t('Schätze, wie viele Karpfen im Weiher leben.', r'rund \(250\)', r'Im zweiten Fang ist der Anteil der markierten Karpfen \(\frac{18}{75} = 0.24\). Im ganzen Weiher soll er gleich gross sein. Dort sind \(60\) markiert, also gilt für die Anzahl \(N\) aller Karpfen:\[ 0.24 \cdot N = 60 \]\[ N = \frac{60}{0.24} = 250 \]', '60/(18/75)', werte=dict(N='250'), terme=False),
  t(r'Wie gross wäre die Schätzung mit \(16\) statt \(18\) markierten Karpfen? Runde auf ganze Karpfen.', r'\(281\)', r'\[ \frac{60 \cdot 75}{16} = 281.25 \approx 281 \]Zwei markierte Karpfen weniger im Fang verschieben die Schätzung um mehr als \(30\). Das Resultat ist darum nur ein ungefährer Wert.', '60*75/16', terme=False),
  t('Markierte Karpfen sind scheu geworden und gehen seltener ins Netz. Fällt die Schätzung dadurch zu hoch oder zu tief aus?', 'zu hoch',
    'Im zweiten Fang sind dann zu wenige markierte Karpfen. Ihr Anteil wird unterschätzt. Er steht im Nenner, ein kleinerer Nenner gibt einen grösseren Bruch. Der zweite Fang ist kein gutes Abbild mehr.', "'zu hoch' if 60*75/16 > 60*75/18 else 'zu tief'"),
 ]),

 # ══ Anwendungen ═══════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.1-1, 4.1-3', stufe='anwendung', niveau='einfach', titel='Tempo im Quartier', rechner=False, lernen='p4', lang=True,
  auftrag=r'In einer Quartierstrasse sind \(30\,\frac{\text{km}}{\text{h}}\) erlaubt. An einem Mittwoch werden zwischen \(14\) und \(15\) Uhr die Tempi von \(20\) Autos gemessen, in Kilometern pro Stunde:<br>' + reihe(TEMPO), teile=[
  t('Wie viel Prozent der Autos fahren zu schnell?', r'\(40\,\%\)', r'Zu schnell sind nur Werte über \(30\), genau \(30\) ist erlaubt: ' + reihe(w for w in TEMPO if w > 30) + r'. Das sind \(8\) von \(20\) Autos.\[ \frac{8}{20} = 0.4 = 40\,\% \]', 'sum(w > 30 for w in TEMPO)/len(TEMPO)'),
  t(r'Der kleinste Wert hat Rang \(1\). Die Gemeinde schaut die Fahrten ab Rang \(18\) genauer an. Bei welchem Tempo beginnt diese Gruppe?', r'bei \(35\,\frac{\text{km}}{\text{h}}\)', r'Von Rang \(18\) bis Rang \(20\) sind es die drei schnellsten Autos. Dafür brauchst du nur das Ende der Rangliste: ' + reihe(sorted(TEMPO)[-3:]) + '.', 'sorted(TEMPO)[17]', terme=False),
  t(r'Die Zeitung schreibt: «In dieser Strasse fahren \(40\,\%\) zu schnell.» Was ist an diesem Satz nicht belegt?', 'Gemessen wurde nur eine Stunde an einem Tag. Für andere Zeiten ist nichts bekannt, zum Beispiel für den Morgenverkehr, die Nacht oder das Wochenende.',
    r'Die Grundgesamtheit wären alle Fahrten in dieser Strasse. Die \(20\) Autos sind eine kleine Stichprobe und nicht zufällig über die Woche verteilt. Belegt ist nur: «Am Mittwoch zwischen \(14\) und \(15\) Uhr fuhren \(8\) von \(20\) gemessenen Autos zu schnell.»', 'True', platz=14),
 ]),

 dict(id='a2', kompetenz='4.1-2, 4.1-3', stufe='anwendung', niveau='mittel', titel='Pipettenspitzen im Labor', rechner=True, lernen='p6', lang=True,
  auftrag=r'Ein Labor erhält \(8000\) Pipettenspitzen. Von \(50\) wird das Volumen gemessen. Die Werte stehen in den Zellen ' + code('B2:B51') + r', in Mikrolitern (\(\mu\text{l}\)). Brauchbar sind Spitzen mit \(197\,\mu\text{l}\) bis \(203\,\mu\text{l}\), die Grenzen gehören dazu.', teile=[
  t('Was zählt die Formel ' + code('=ZÄHLENWENN(B2:B51; "<197")') + '? Schreib die Formel auf, welche die Spitzen mit zu grossem Volumen zählt.', 'Sie zählt die Spitzen mit zu kleinem Volumen. Zu gross: ' + code('=ZÄHLENWENN(B2:B51; ">203")'),
    r'Das Kriterium in Anführungszeichen vergleicht jede Zelle mit \(197\). Gezählt werden nur Werte unter \(197\), nicht \(197\) selbst. Für zu grosse Volumen braucht es das andere Vergleichszeichen und die obere Grenze.', "tk('=ZÄHLENWENN(B2:B51; \"<197\")', dict(B2=196.9, B3=197, B4=203, B5=203.1)) == 1 and tk('=ZÄHLENWENN(B2:B51; \">203\")', dict(B2=196.9, B3=197, B4=203, B5=203.1)) == 1"),
  t(r'Die Formeln liefern \(2\) und \(1\). Mit wie vielen unbrauchbaren Spitzen muss das Labor in der ganzen Lieferung rechnen?', r'mit rund \(480\)', r'In der Stichprobe sind \(3\) von \(50\) unbrauchbar, das sind \(\frac{3}{50} = 6\,\%\). Hochgerechnet auf die Lieferung:\[ 0.06 \cdot 8000 = 480 \]Das ist eine Schätzung. Eine einzige unbrauchbare Spitze mehr in der Stichprobe gäbe schon \(\frac{4}{50} \cdot 8000 = 640\).', '(2 + 1)/50*8000', terme=False),
  t(r'Alle \(50\) Spitzen stammen aus derselben Schachtel. Die Lieferung hat \(80\) Schachteln. Warum ist die Schätzung unsicher, und wie geht es besser?', r'Über die anderen Schachteln weiss man nichts, und diese eine kann besonders gut oder schlecht sein. Besser sind \(50\) Spitzen aus vielen zufällig gewählten Schachteln.',
    r'Spitzen aus einer Schachtel wurden vermutlich kurz nacheinander auf derselben Maschine hergestellt und gleichen sich. Über die anderen \(79\) Schachteln sagen sie wenig. Mehr Spitzen aus derselben Schachtel würden daran nichts ändern.', 'True', platz=16),
 ]),

 dict(id='a3', kompetenz='4.1-1, 4.1-3', stufe='anwendung', niveau='mittel', titel='Sitzplätze im Freien', rechner=False, lernen='p2', lang=True,
  auftrag=r'Eine Architektin plant für eine Schule mit \(720\) Lernenden Sitzplätze im Freien. Du sollst mit einer Befragung herausfinden, was gebraucht wird. Bei offenen Fragen ist das Resultat ein Beispiel.', teile=[
  t('Nenne die Grundgesamtheit. Im Entwurf des Fragebogens steht auch «Hast du ein Haustier?». Soll diese Frage bleiben? Begründe.', r'Grundgesamtheit: alle \(720\) Lernenden der Schule. Die Frage soll weg, sie hilft bei der Planung der Sitzplätze nicht.',
    'Zur Grundgesamtheit gehören alle, für die die Antwort gelten soll. Sollen auch die Lehrpersonen dort sitzen, gehören sie dazu.<br>Frag nur, was du für die Auswertung brauchst. Ein kurzer Fragebogen wird eher ganz ausgefüllt, und unnötige persönliche Daten sammelt man nicht.', 'True', platz=16),
  t(r'Welcher Merkmalstyp gehört zu jeder Frage?<br>(1) «Was würdest du dort am häufigsten tun?» (essen, lernen, ausruhen, anderes)<br>(2) «Wie wichtig ist dir Schatten?» (unwichtig, eher wichtig, sehr wichtig)<br>(3) «An wie vielen Tagen pro Woche würdest du dort sitzen?»<br>'
    'Formuliere eine vierte passende Frage mit einem stetigen Merkmal.', '(1) nominal, (2) ordinal, (3) diskret<br>stetig zum Beispiel: «Wie viele Minuten bist du an einem Schultag draussen?»',
    '(1) Die Tätigkeiten haben keine Reihenfolge. (2) Die Antworten lassen sich ordnen, aber man kann mit ihnen nicht rechnen. (3) Tage werden gezählt.<br>Stetig ist, was man misst, zum Beispiel eine Dauer oder eine Länge. Wird die Dauer auf ganze Minuten gerundet, bleibt das Merkmal stetig. Nur die Angabe ist gerundet.', 'True', platz=24),
  t(r'Du willst \(60\) Lernende befragen. Warum genügt es nicht, sie über Mittag im Schulhof anzusprechen? Schlage etwas Besseres vor.', r'Im Schulhof fehlen jene, die drinnen oder auswärts essen. Besser: \(60\) Namen aus der Liste aller Lernenden auslosen.',
    r'Wer schon jetzt draussen ist, nutzt neue Plätze wohl häufiger. Das Ergebnis fiele zu günstig aus. Beim Auslosen hat jede Person dieselbe Chance, nämlich \(\frac{60}{720} = \frac{1}{12}\). Wichtig ist auch, bei Ausgelosten nachzufragen, die nicht antworten.', 'True', platz=16),
 ]),

 dict(id='a4', kompetenz='4.1-1, 4.1-3', stufe='anwendung', niveau='anspruchsvoll', titel='Neun von zehn schlafen besser', rechner=True, lernen='p7', lang=True,
  auftrag=r'Eine Firma wirbt: «Neun von zehn schlafen mit unserer App besser.» Im Kleingedruckten steht: \(1200\) Personen haben die App geladen, \(150\) davon benutzten sie nach vier Wochen noch. Diese \(150\) erhielten eine Umfrage, \(60\) antworteten, und \(54\) gaben an, besser zu schlafen.', teile=[
  t('Woher kommt «neun von zehn»? Gib den Bruch an und sag, auf wen er sich bezieht.', r'\(\frac{54}{60} = 90\,\%\), bezogen auf die Personen, die geantwortet haben', r'Geteilt wird durch die Anzahl der Antworten. Das sind weder alle, die die App geladen haben, noch alle, die sie nach vier Wochen benutzen.', '54/60', terme=False),
  t(r'Von wie viel Prozent aller \(1200\) Personen weiss man, dass sie nach eigener Angabe besser schlafen?', r'\(4.5\,\%\)', r'Eine solche Antwort haben nur \(54\) Personen gegeben:\[ \frac{54}{1200} = 0.045 = 4.5\,\% \]Das heisst nicht, dass die übrigen \(1200 - 54 = 1146\) Personen schlecht schlafen. Von den meisten fehlt die Antwort.', '54/1200', terme=False),
  t('An zwei Stellen fallen viele Personen weg. Nenne beide und erkläre, warum das Ergebnis dadurch eher zu günstig ausfällt.', 'Zuerst fallen jene weg, die die App nicht mehr benutzen, danach jene, die nicht antworten. Beide Male bleiben eher die Zufriedenen übrig.',
    r'Wer keine Wirkung spürt, löscht die App eher: \(1200 - 150 = 1050\) Personen wurden gar nicht gefragt. Von den Gefragten schweigen \(150 - 60 = 90\). Wer zufrieden ist, antwortet einer Firma vermutlich lieber.<br>Dazu kommt: Auch ohne App schläft man manchmal nach vier Wochen besser. Dafür bräuchte es eine Vergleichsgruppe ohne App.', 'True', platz=20),
 ]),
]
