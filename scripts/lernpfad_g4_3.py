r"""Lernpfad 4.3 Masszahlen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 4.3 wiederholen.
Alle Daten sind erfunden. Bilder und pruefung rechnen aus den Datenlisten.
Verfahren wie auf der Themenseite 4.3: Quartile als Mediane der Hälften (bei ungerader Anzahl gehört der Median zu keiner Hälfte),
Standardabweichung mit n - 1.
Abgrenzung: Grundbegriffe, Auszählen und Tabellenkalkulation ohne Masszahlen gehören zu 4.1, Diagramme zeichnen und vergleichen zu 4.2.
"""
import re
from collections import Counter
from statistics import mean, median, pstdev, stdev

from lernpfad_bild import BLAU, GITTER, GRAU, ORANGE, SCHWARZ, figur, kreis, schrift, strecke, tafel, vieleck

T = 'grundlagen/g4-3-masszahlen.html'
SEITE = dict(datei='lernpfade/masszahlen.html', nr='4.3', titel='Masszahlen', matrix='g4', nav='g4-3',
             lead='37 Aufgaben mit 109 Teilaufgaben, vom Mittelwert einer kurzen Liste bis zur Wahl der passenden Masszahl. Zu jeder Aufgabe '
                  'gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Dezimalzahlen ordnen, Quadrate und Quadratwurzeln, zum Beispiel \((-3)^2 = 9\) und \(\sqrt{0.16} = 0.4\).',
             vorlink=[('Themenseite 4.1 Grundlagen', 'grundlagen/g4-1-grundlagen.html')],
             einstieg=[('der Themenseite 4.3', T)],
             themen=[('Mittelwert', T + '#definition'), ('Median und Modus', T + '#definition'), ('Quartile und Quartilsdifferenz', T + '#quartile'),
                     ('Standardabweichung', T + '#standardabweichung'), ('Masszahlen aus einer Häufigkeitstabelle', T + '#haeufigkeitstabelle'),
                     ('Grosse Stichproben', T + '#typen'), ('Ausreisser und schiefe Daten', T + '#theorie'), ('Lage und Streuung zusammen', T + '#zusammenfassung')],
             kurz=['Masszahlen berechnen und deuten', 'Passende Masszahl wählen'],
             anwendung='Hier sind die zwei Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[105, 35], vertiefung=[20, 14], zusatz=[20, 0], anwendung=50)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '4.3-1'): 57, ('kern', '4.3-2'): 22, ('vertiefung', '4.3-1'): 7, ('vertiefung', '4.3-2'): 5, ('zusatz', '4.3-1'): 4, ('anwendung', ''): 14}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def zeichen(html):
    r"""\bar{x}, \tilde{x}, \hat{x} und \text{QD} am Anfang einer Gleichung als eigene Formel setzen: Der Selbsttest liest diese Zeichen nicht, den Rest
    der Gleichung aber schon. Das Bild bleibt gleich."""
    return re.sub(r'\\\((\\(?:bar\{x\}|tilde\{x\}|hat\{x\}|text\{QD\})) (?==|\\approx)', r'\\(\1\\)&nbsp;\\(', html)


def t(text, resultat, loesung, pruefung, liste=None, **mehr):
    """liste: Name einer Datenliste aus HILFEN; dann kennt der Lösungsweg Q_1, Q_3, R, s und n dieser Liste."""
    if liste:
        mehr['werte'] = {**dict(Q_1=f'q1({liste})', Q_3=f'q3({liste})', R=f'spw({liste})', s=f'sa({liste})', n=f'len({liste})'), **mehr.get('werte', {})}
    return dict(text=text, resultat=zeichen(resultat), loesung=zeichen(loesung), pruefung=pruefung, **mehr)


# ── Masszahlen wie auf der Themenseite ────────────────────────────────────────────────────────────
def haelften(liste):
    z = sorted(liste)
    return z[:len(z) // 2], z[-(len(z) // 2):]


def q1(liste):
    return median(haelften(liste)[0])


def q3(liste):
    return median(haelften(liste)[1])


def qd(liste):
    return q3(liste) - q1(liste)


def spw(liste):
    return max(liste) - min(liste)


def modi(liste):
    """Alle Modi, aufsteigend; leer, wenn jeder Wert gleich oft vorkommt."""
    z = Counter(liste)
    return [] if len(set(z.values())) == 1 else sorted(w for w, n in z.items() if n == max(z.values()))


def liste_aus(haeufigkeiten):
    return [w for w, n in haeufigkeiten.items() for _ in range(n)]


def ql_inkl(liste, k):
    """QUARTILE.INKL der Tabellenkalkulation: linear zwischen den Rängen."""
    z, r = sorted(liste), (len(liste) - 1) * k / 4
    return z[int(r)] + (r - int(r)) * (z[min(int(r) + 1, len(z) - 1)] - z[int(r)])


# ── Darstellung ───────────────────────────────────────────────────────────────────────────────────
def reihe(werte, stellen=0):
    """Liste aus einzelnen Formeln, damit sie am Handy umbrechen kann."""
    zahl = lambda w: f'{w:.{stellen}f}' if abs(w) < 10000 else f'{w:,.{stellen}f}'.replace(',', r'\,')
    return '; '.join(rf'\({zahl(w)}\)' for w in werte)


def code(text):
    return '<code>' + text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + '</code>'


FELD = 'border:1px solid var(--linie);padding:4px 11px;'
GRAUKOPF = FELD + 'background:var(--papier-2, #f0ede6);color:var(--tinte-2);font-weight:600;text-align:center'


def zelle(w):
    return f'<td style="{FELD}text-align:{"right" if re.match(r"-?[\d−]|<i>", str(w)) else "left"}">{w}</td>'


def tabelle(kopf, zeilen, titel):
    return (f'<table style="border-collapse:collapse;margin:8px 0 12px;font-size:0.92em" aria-label="{titel}"><tr>'
            + ''.join(f'<th scope="col" style="{GRAUKOPF}">{k}</th>' for k in kopf) + '</tr>'
            + ''.join('<tr>' + ''.join(map(zelle, z)) + '</tr>' for z in zeilen) + '</table>')


def blatt(zeilen, titel):
    """Ausschnitt einer Tabellenkalkulation mit Spaltenbuchstaben und Zeilennummern; zeilen beginnt mit Zeile 1."""
    kopf = ''.join(f'<th scope="col" style="{GRAUKOPF}">{b}</th>' for b in ' ABCDEF'[:len(zeilen[0]) + 1])
    return (f'<table style="border-collapse:collapse;margin:8px 0 12px;font-size:0.92em" aria-label="{titel}"><tr>{kopf}</tr>'
            + ''.join(f'<tr><th scope="row" style="{GRAUKOPF}">{i}</th>' + ''.join(map(zelle, z)) + '</tr>' for i, z in enumerate(zeilen, 1)) + '</table>')


def skala(x, von, bis, y, fein, grob, einheit=''):
    """Horizontale Achse: feine Teilstriche alle fein, beschriftete alle grob."""
    n, m = round((bis - von) / fein), round(grob / fein)
    aus = [strecke(x(von) - 8, y, x(bis) + 8, y, SCHWARZ, 1.3)]
    for i in range(n + 1):
        w, gross = von + i * fein, i % m == 0
        aus.append(strecke(x(w), y, x(w), y + (7 if gross else 4), SCHWARZ, 1.2))
        if gross:
            aus.append(schrift(x(w), y + 21, f'{w:g}', SCHWARZ, 13))
    return ''.join(aus) + (schrift((x(von) + x(bis)) / 2, y + 40, einheit, GRAU, 13) if einheit else '')


def boxplot(liste, von, bis, fein, grob, einheit, alt):
    """Boxplot mit Whiskern bis zum kleinsten und grössten Wert, mit feinem Gitter zum Ablesen."""
    x = lambda w: 22 + (w - von) * 312 / (bis - von)
    a, b, c, d, e = min(liste), q1(liste), median(liste), q3(liste), max(liste)
    n = round((bis - von) / fein)
    return figur(alt, 356, 128 if einheit else 108,
                 *(strecke(x(von + i * fein), 8, x(von + i * fein), 78, GITTER, 0.8) for i in range(n + 1)),
                 strecke(x(a), 42, x(b), 42, BLAU, 2), strecke(x(d), 42, x(e), 42, BLAU, 2), strecke(x(a), 30, x(a), 54, BLAU, 2), strecke(x(e), 30, x(e), 54, BLAU, 2),
                 vieleck([(x(b), 22), (x(d), 22), (x(d), 62), (x(b), 62)], BLAU, 2, '#e3ecf7'), strecke(x(c), 22, x(c), 62, ORANGE, 3), skala(x, von, bis, 78, fein, grob, einheit))


def punkte(liste, von, bis, grob, einheit, alt):
    """Punktdiagramm: gleiche Werte gestapelt."""
    x = lambda w: 20 + (w - von) * 316 / (bis - von)
    z = Counter(liste)
    boden = 14 + 15 * max(z.values())
    return figur(alt, 356, boden + 50, *(kreis(x(w), boden - 9 - 15 * i, 5.6, BLAU, 1, BLAU) for w, n in z.items() for i in range(n)), skala(x, von, bis, boden, 1, grob, einheit))


def saeulen_marken(haeufigkeiten, bis, hoch, marken, alt):
    """Säulendiagramm für die Werte 1 bis bis, ohne Zahlen auf der y-Achse, darunter Pfeile mit Buchstaben; marken: {Stelle: Buchstabe}."""
    x, y = (lambda w: 14 + (w - 0.5) * 28), (lambda h: 128 - h * 112 / hoch)
    return figur(alt, 28 + 28 * bis, 186, *(vieleck([(x(w) - 11, y(0)), (x(w) - 11, y(n)), (x(w) + 11, y(n)), (x(w) + 11, y(0))], BLAU, 1.2, '#b9cfe8') for w, n in haeufigkeiten.items()),
                 strecke(8, 128, 20 + 28 * bis, 128, SCHWARZ, 1.3), *(schrift(x(w), 145, str(w), SCHWARZ, 13) for w in range(1, bis + 1)),
                 *(vieleck([(x(w), 151), (x(w) - 6, 162), (x(w) + 6, 162)], ORANGE, 1, ORANGE) + schrift(x(w), 179, b, ORANGE, 14) for w, b in marken.items()))


# ── Daten (erfunden) ──────────────────────────────────────────────────────────────────────────────
ZWEI_NEU = [12, 19, 15, 22, 17]                                                                 # k5: zwei weitere Werte sind unbekannt
BSP1, BSP2, BSP3 = [2, 5, 7, 12, 24], [0, 5, 5, 6, 7, 10], [4, 4, 5, 7, 9, 10]                    # k6: Beispiele
QA, QB, QC = [3, 4, 7, 9, 10, 12, 15, 19], [21, 22, 25, 26, 30, 31, 33, 37, 40], [0.6, 1.4, 0.9, 1.1, 0.5, 1.7, 1.2, 0.8, 1.0, 1.5]
LUECKEN = [4, 6, 9, 10, 12, 15, 19, 22]
SA, SB, SC = [12, 23, 25], [22, 10, 10, 18], [2.4, 3.2, 2.8, 3.4, 3.2]
TERM = [6, 9, 9, 16]
REIHE_A, REIHE_B = [13, 18, 12, 8, 14, 13], [14, 11, 13, 15, 12, 13]
STOER = {0: 5, 1: 7, 2: 4, 3: 2, 4: 2}
PARK = {15: 14, 45: 22, 75: 9, 105: 5}
KOHL = [612, 745, 538, 690, 655, 820, 587, 701, 634, 668, 492, 759, 623, 716, 580, 647, 883, 605, 672, 731, 559, 694, 641, 628]
KARTEN = [('Filiale', 'Karten'), ('Aare', 70), ('Birs', 130), ('Emme', 60), ('Reuss', 110), ('Thur', 80), ('Total', 450)]
KEIM = [9, 5, 13, 6, 9, 7, 10, 8, 6]
KEIM_NEU = [31 if w == 13 else w for w in KEIM]
OFFERTEN = [4200, 4350, 3900, 4100, 10200, 4250, 4000]
LINIE_M, LINIE_N = liste_aus({1: 1, 2: 3, 3: 4, 4: 3, 5: 1}), liste_aus({0: 3, 1: 4, 2: 2, 5: 1, 9: 1, 14: 1})
SCHIEF, MARKEN = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 5, 9: 7, 10: 1}, {7: 'P', 8: 'Q', 9: 'R'}   # k24: Mittelwert 7, Median 8, Modus 9
WURZEL = [4, 17, 12, 8, 23, 15, 11, 19, 6, 14, 26, 13]
STROM = [31.2, 28.4, 9.6, 33.0, 30.5, 12.1, 30.2]
REICH = [178, 180, 183, 184, 185, 187, 188, 189, 190, 192, 192, 193, 194, 195, 196, 198, 199, 200, 201, 203, 203, 204, 205, 206, 207, 207, 208, 210, 213, 214, 214, 215, 217,
         219, 219, 219, 220, 227, 229, 236]
SEILE = [45, 39, 43, 41, 42, 42]
ANRUFE = {1: 16, 2: 13, 3: 8, 4: 5, 10: 4, 20: 4}

FORMELN = {'=MITTELWERT(B2:B61)': mean, '=MEDIAN(B2:B61)': median, '=MODUS.EINF(B2:B61)': lambda z: Counter(z).most_common(1)[0][0], '=STABW.S(B2:B61)': stdev,
           '=MAX(B2:B61)-MIN(B2:B61)': spw, '=QUARTILE.INKL(B2:B61; 3)-QUARTILE.INKL(B2:B61; 1)': lambda z: ql_inkl(z, 3) - ql_inkl(z, 1)}


def formel_fuer(bedeutung):
    """Der einzige Eintrag, der auf drei Zufallsreihen aus 60 Werten das Gesuchte liefert; gesucht wird ohne die Masszahl selbst."""
    import random
    passt = list(FORMELN)
    for start in (4, 9, 17):
        r = random.Random(start)
        z = [r.randint(20, 60) for _ in range(54)] + [37] * 6
        for f in list(passt):
            w = FORMELN[f](z)
            gut = dict(summe=abs(60 * w - sum(z)) < 1e-9, haeufig=all(z.count(w) >= z.count(v) for v in z) and w in z,
                       mitte=abs(sum(v < w for v in z) - sum(v > w for v in z)) <= z.count(w) and w != 60, mittlere=abs(w - (ql_inkl(z, 3) - ql_inkl(z, 1))) < 1e-9)[bedeutung]
            if not gut:
                passt.remove(f)
    return code(passt[0]) if len(passt) == 1 else str(passt)


def klasse_der_mitte():
    """Klasse der Aufgabe k14, in der die beiden mittleren Werte liegen."""
    n, bisher = sum(PARK.values()), 0
    for mitte, h in PARK.items():
        if bisher < n // 2 and n // 2 + 1 <= bisher + h:
            return rf'\([{mitte - 15}; {mitte + 15}[\)'
        bisher += h


def wirkung(masszahl):
    return 'bleibt gleich' if abs(masszahl(KEIM) - masszahl(KEIM_NEU)) < 1e-9 else 'ändert sich'


def marke_zu(masszahl):
    """Marke der Aufgabe k24, die genau auf der Masszahl steht."""
    return 'Marke ' + MARKEN[masszahl(liste_aus(SCHIEF))]


HILFEN = dict(mw=mean, med=median, q1=q1, q3=q3, qd=qd, spw=spw, sa=stdev, sn=pstdev, modi=modi, aus=liste_aus, formel_fuer=formel_fuer, wirkung=wirkung, marke_zu=marke_zu, klasse_der_mitte=klasse_der_mitte, code=code,
              ZWEI=ZWEI_NEU, BSP1=BSP1, BSP2=BSP2, BSP3=BSP3, QA=QA, QB=QB, QC=QC, LUE=LUECKEN, SA=SA, SB=SB, SC=SC, TERM=TERM, REIHE_A=REIHE_A, REIHE_B=REIHE_B,
              STOER=liste_aus(STOER), PARK=liste_aus(PARK), KOHL=KOHL, KARTEN=[z[1] for z in KARTEN[1:]], KEIM=KEIM, OFF=OFFERTEN, LM=LINIE_M, LN=LINIE_N, WURZEL=WURZEL,
              STROM=STROM, REICH=REICH, SEILE=SEILE, ANRUFE=liste_aus(ANRUFE))

AUFGABEN = [

 # ══ 4.3-1 Masszahlen berechnen, deuten, prüfen: Kern (19 Aufgaben, 57 Teile) ══════════════════════
 dict(id='k1', kompetenz='4.3-1', stufe='kern', titel='Durchschnitt kurzer Listen', rechner=False, lernen='p1', terme=False,
  auftrag='Berechne den Mittelwert.', teile=[
  t(reihe([5, 0, 6, 0, 4]), r'\(3\)', r'Die Nullen zählen bei der Anzahl mit, es sind fünf Werte.<br>\(\bar{x} = \frac{5 + 0 + 6 + 0 + 4}{5} = \frac{15}{5} = 3\)', 'mw([5, 0, 6, 0, 4])'),
  t(reihe([-4, 2, -7, 1, -2]), r'\(-2\)', r'Positive und negative Werte getrennt: \(2 + 1 = 3\) und \(-4 - 7 - 2 = -13\).<br>\(\bar{x} = \frac{3 - 13}{5} = \frac{-10}{5} = -2\)', 'mw([-4, 2, -7, 1, -2])'),
 ]),

 dict(id='k2', kompetenz='4.3-1', stufe='kern', titel='Wert in der Mitte', rechner=False, lernen='p2', terme=False,
  auftrag='Bestimme den Median.', teile=[
  t(reihe([11, 4, 15, 6, 9]), r'\(9\)', 'Zuerst ordnen: ' + reihe(sorted([11, 4, 15, 6, 9])) + r'. Bei fünf Werten steht der Median an der Stelle \(\frac{5 + 1}{2} = 3\).<br>\(\tilde{x} = 9\)', 'med([11, 4, 15, 6, 9])'),
  t(reihe([8, 3, 12, 5, 1, 7]), r'\(6\)', 'Geordnet: ' + reihe(sorted([8, 3, 12, 5, 1, 7])) + r'. Bei sechs Werten gibt es zwei mittlere, den dritten und den vierten. Der Median ist ihr Mittelwert.<br>\(\tilde{x} = \frac{5 + 7}{2} = 6\)', 'med([8, 3, 12, 5, 1, 7])'),
  t(reihe([-3, 5, -8, 0, 2, -1, 4, -6]), r'\(-0.5\)', 'Geordnet: ' + reihe(sorted([-3, 5, -8, 0, 2, -1, 4, -6])) + r'. In der Mitte stehen der vierte und der fünfte Wert.<br>\(\tilde{x} = \frac{-1 + 0}{2} = -0.5\)', 'med([-3, 5, -8, 0, 2, -1, 4, -6])'),
 ]),

 dict(id='k3', kompetenz='4.3-1', stufe='kern', titel='Was am häufigsten vorkommt', rechner=False, lernen='p2',
  auftrag='Bestimme den Modus. Gibt es mehrere, nenne alle. Gibt es keinen, schreibe «kein Modus».', teile=[
  t(reihe([21, 24, 26, 21, 24, 23]), r'\(21\) und \(24\)', r'\(21\) und \(24\) kommen je zweimal vor, die anderen Werte einmal. Es gibt zwei Modi.', 'tuple(modi([21, 24, 26, 21, 24, 23]))', terme=False),
  t(reihe([3.2, 3.5, 2.9, 3.1, 3.4], 1), 'kein Modus', 'Jeder Wert kommt genau einmal vor, keiner ist häufiger als die anderen.', "'kein Modus' if not modi([3.2, 3.5, 2.9, 3.1, 3.4]) else ''"),
  t('Holz der bestellten Tische: Eiche; Buche; Eiche; Esche; Buche; Eiche; Ahorn', 'Eiche', 'Eiche kommt dreimal vor, Buche zweimal. Holzarten kann man weder addieren noch ordnen, aber zählen. Darum gibt es hier nur den Modus.',
    "modi(['Eiche', 'Buche', 'Eiche', 'Esche', 'Buche', 'Eiche', 'Ahorn'])[0]"),
 ]),

 dict(id='k4', kompetenz='4.3-1', stufe='kern', titel='Vom Mittelwert zurück', rechner=False, lernen='p1', lang=True, terme=False,
  auftrag='Rechne mit der Summe der Werte.', teile=[
  t(r'Sechs Werte haben den Mittelwert \(8.4\). Ein Wert wird gestrichen, die übrigen fünf haben den Mittelwert \(8.5\). Welcher Wert wurde gestrichen?', r'\(7.9\)',
    r'Mittelwert mal Anzahl gibt die Summe.<br>Vorher: \(6 \cdot 8.4 = 50.4\)<br>Nachher: \(5 \cdot 8.5 = 42.5\)<br>Der Unterschied ist der gestrichene Wert: \(50.4 - 42.5 = 7.9\).', '6*8.4 - 5*8.5'),
  t(r'Zwölf Werte haben den Mittelwert \(30\). Als dreizehnter Wert kommt \(56\) dazu. Wie gross ist der neue Mittelwert?', r'\(32\)',
    r'Alte Summe: \(12 \cdot 30 = 360\). Neue Summe: \(360 + 56 = 416\).<br>\(\bar{x} = \frac{416}{13} = 32\)', '(12*30 + 56)/13'),
  t(r'Eine Gruppe von \(8\) Werten hat den Mittelwert \(15\), eine zweite von \(12\) Werten den Mittelwert \(20\). Wie gross ist der Mittelwert aller \(20\) Werte?', r'\(18\)',
    r'Die Gruppen sind verschieden gross. Darum darf man nicht einfach \(15\) und \(20\) mitteln, sondern rechnet mit den Summen.<br>\(8 \cdot 15 = 120\) und \(12 \cdot 20 = 240\)<br>\(\bar{x} = \frac{120 + 240}{20} = \frac{360}{20} = 18\)',
    '(8*15 + 12*20)/20'),
 ]),

 dict(id='k5', kompetenz='4.3-1', stufe='kern', titel='Zwei Werte sind unbekannt', rechner=False, lernen='p2', lang=True, unbekannte='y', bereich=(17, 30), terme=False,
  auftrag='Von sieben Messwerten kennst du fünf: ' + reihe(ZWEI_NEU) + r'. Die beiden anderen heissen \(x\) und \(y\).', teile=[
  t(r'Wie gross ist der Median mindestens, was auch immer \(x\) und \(y\) sind?', r'\(15\)', 'Geordnet: ' + reihe(sorted(ZWEI_NEU)) + r'. Der Median von sieben Werten ist der vierte.<br>Am kleinsten wird er, wenn \(x\) und \(y\) beide klein sind. Dann stehen sie vor der \(12\), und an vierter Stelle folgt \(15\).',
    'min(med(ZWEI + [a, b]) for a in range(40) for b in range(40))'),
  t('Wie gross ist der Median höchstens?', r'\(19\)', r'Am grössten wird er, wenn \(x\) und \(y\) beide gross sind. Dann stehen sie nach der \(22\), und an vierter Stelle steht \(19\).', 'max(med(ZWEI + [a, b]) for a in range(40) for b in range(40))'),
  t(r'Nun ist \(x = 13\) bekannt. Für welche Werte von \(y\) ist der Median \(17\)?', r'\(y \geq 17\)',
    r'Ohne \(y\), geordnet: ' + reihe(sorted(ZWEI_NEU + [13])) + r'.<br>Vor der \(17\) stehen drei Werte, sie ist der vierte. Das bleibt so, wenn \(y\) nicht vor der \(17\) steht. Also ist jede Zahl ab \(17\) richtig.',
    "(bereich('y >= 17', 'y'), all((med(ZWEI + [13, w/4]) == 17) == (w/4 >= 17) for w in range(160)))"),
  t(r'Es ist weiterhin \(x = 13\). Für welches \(y\) ist der Median \(16\)?', r'\(y = 16\)', r'\(16\) kommt in der Liste nicht vor. Bei sieben Werten ist der Median immer einer der Werte, also muss \(y\) selbst \(16\) sein. Probe: Vor der \(16\) stehen ' + reihe([12, 13, 15]) + r', sie ist der vierte Wert.',
    '[w for w in range(40) if med(ZWEI + [13, w]) == 16][0]'),
 ]),

 dict(id='k6', kompetenz='4.3-1', stufe='kern', titel='Zahlen erfinden', rechner=False, lernen='p2', lang=True, terme=False,
  auftrag='Gib ein Beispiel an. Es gibt viele richtige Lösungen.', teile=[
  t(r'Fünf verschiedene Zahlen mit dem Median \(7\) und dem Mittelwert \(10\)', 'zum Beispiel ' + reihe(BSP1), r'Geordnet steht an dritter Stelle die \(7\), zwei Zahlen sind kleiner und zwei grösser. Die Summe muss \(5 \cdot 10 = 50\) sein.<br>Mit \(2\) und \(5\) bleibt für die beiden grossen \(50 - 2 - 5 - 7 = 36\), zum Beispiel \(12 + 24 = 36\).',
    '(*BSP1, med(BSP1) == 7 and mw(BSP1) == 10 and len(set(BSP1)) == 5)', platz=22),
  t(r'Sechs Zahlen mit der Spannweite \(10\) und der Quartilsdifferenz \(2\)', 'zum Beispiel ' + reihe(BSP2), r'Zuerst die äusseren Zahlen: \(10 - 0 = 10\). Jede Hälfte hat drei Zahlen, ihr Median ist die mittlere. Also legen die zweite und die fünfte Zahl die Quartile fest: \(Q_1 = 5\) und \(Q_3 = 7\), das gibt \(7 - 5 = 2\).<br>Die dritte und die vierte Zahl liegen irgendwo dazwischen.',
    '(*BSP2, spw(BSP2) == 10 and qd(BSP2) == 2)', 'BSP2', platz=22),
  t(r'Sechs Zahlen mit dem Modus \(4\) und dem Median \(6\)', 'zum Beispiel ' + reihe(BSP3), r'Die beiden mittleren Zahlen müssen zusammen \(2 \cdot 6 = 12\) ergeben, zum Beispiel \(5 + 7 = 12\). Davor steht zweimal die \(4\), danach folgen zwei verschiedene Zahlen, die grösser als \(7\) sind.',
    '(*BSP3, modi(BSP3) == [4] and med(BSP3) == 6)', platz=22),
 ]),

 dict(id='k7', kompetenz='4.3-1', stufe='kern', titel='Die mittlere Hälfte', rechner=False, lernen='p3', terme=False,
  auftrag=r'Bestimme die Quartile \(Q_1\) und \(Q_3\) und die Quartilsdifferenz \(\text{QD}\). \(Q_1\) ist der Median der unteren Hälfte, \(Q_3\) der Median der oberen.', teile=[
  t(reihe(QA), r'\(Q_1 = 5.5\), \(Q_3 = 13.5\), \(\text{QD} = 8\)', 'Acht Werte, jede Hälfte hat vier: ' + reihe(QA[:4]) + ' und ' + reihe(QA[4:]) + r'.<br>\(Q_1 = \frac{4 + 7}{2} = 5.5\)<br>\(Q_3 = \frac{12 + 15}{2} = 13.5\)<br>\(\text{QD} = 13.5 - 5.5 = 8\)', '(q1(QA), q3(QA), None, qd(QA))', 'QA'),
  t(reihe(QB), r'\(Q_1 = 23.5\), \(Q_3 = 35\), \(\text{QD} = 11.5\)', r'Neun Werte, der Median \(30\) gehört zu keiner Hälfte. Es bleiben ' + reihe(QB[:4]) + ' und ' + reihe(QB[5:]) + r'.<br>\(Q_1 = \frac{22 + 25}{2} = 23.5\)<br>\(Q_3 = \frac{33 + 37}{2} = 35\)<br>\(\text{QD} = 35 - 23.5 = 11.5\)',
    '(q1(QB), q3(QB), None, qd(QB))', 'QB'),
  t(reihe(QC, 1), r'\(Q_1 = 0.8\), \(Q_3 = 1.4\), \(\text{QD} = 0.6\)', 'Zuerst ordnen. Untere Hälfte: ' + reihe(sorted(QC)[:5], 1) + '. Obere Hälfte: ' + reihe(sorted(QC)[5:], 1) + r'.<br>Jede Hälfte hat fünf Werte, ihr Median ist der dritte.<br>\(\text{QD} = 1.4 - 0.8 = 0.6\)', '(q1(QC), q3(QC), None, qd(QC))', 'QC'),
 ]),

 dict(id='k8', kompetenz='4.3-1', stufe='kern', titel='Lücken in der Liste', rechner=False, lernen='p3', terme=False,
  bild=boxplot(LUECKEN, 0, 24, 1, 4, '', 'Boxplot über einer Skala von 0 bis 24 mit Teilstrichen bei jeder ganzen Zahl. Kleinster Wert 4, Box von 7.5 bis 17 mit einem Strich bei 11, grösster Wert 22.'),
  auftrag=r'Acht geordnete Werte: \(4\); \(a\); \(9\); \(10\); \(b\); \(15\); \(19\); \(22\). Der Boxplot zeigt dieselben Daten.', teile=[
  t(r'Lies die Spannweite \(R\) und die Quartilsdifferenz \(\text{QD}\) ab.', r'\(R = 18\) und \(\text{QD} = 9.5\)', r'Die Spannweite ist der Abstand der äussersten Werte: \(R = 22 - 4 = 18\).<br>Die Quartilsdifferenz ist die Breite der Box: \(\text{QD} = 17 - 7.5 = 9.5\).', '(spw(LUE), None, qd(LUE))', 'LUE'),
  t(r'Bestimme \(a\).', r'\(a = 6\)', r'Die untere Hälfte besteht aus \(4\); \(a\); \(9\); \(10\). Ihr Median ist \(Q_1 = 7.5\):<br>\(\frac{a + 9}{2} = 7.5\)<br>\(a + 9 = 15\)<br>\(a = 6\)', '2*q1(LUE) - 9', 'LUE'),
  t(r'Bestimme \(b\).', r'\(b = 12\)', r'In der Mitte aller acht Werte stehen \(10\) und \(b\). Der Median ist \(11\):<br>\(\frac{10 + b}{2} = 11\)<br>\(10 + b = 22\)<br>\(b = 12\)', '2*med(LUE) - 10'),
 ]),

 dict(id='k9', kompetenz='4.3-1', stufe='kern', titel='Streuung von Hand', rechner=False, lernen='p4', terme=False,
  auftrag=r'Berechne die Standardabweichung \(s\) der Stichprobe (Teiler \(n - 1\)).', teile=[
  t(reihe(SA), r'\(s = 7\)', r'\(\bar{x} = \frac{60}{3} = 20\)<br>Abweichungen vom Mittelwert: ' + reihe([-8, 3, 5]) + r'. Ihre Summe ist \(0\) ✓.<br>Summe der Quadrate: \(64 + 9 + 25 = 98\)<br>Geteilt wird durch \(n - 1 = 2\):<br>\(s = \sqrt{\frac{98}{2}} = \sqrt{49} = 7\)', 'sa(SA)', 'SA'),
  t(reihe(SB), r'\(s = 6\)', r'\(\bar{x} = \frac{60}{4} = 15\)<br>Abweichungen: ' + reihe([7, -5, -5, 3]) + r'. Ihre Summe ist \(0\) ✓.<br>Summe der Quadrate: \(49 + 25 + 25 + 9 = 108\)<br>\(s = \sqrt{\frac{108}{4 - 1}} = \sqrt{36} = 6\)', 'sa(SB)', 'SB'),
  t(reihe(SC, 1), r'\(s = 0.4\)', r'\(\bar{x} = \frac{15}{5} = 3\)<br>Abweichungen: ' + reihe([-0.6, 0.2, -0.2, 0.4, 0.2], 1) + r'. Ihre Summe ist \(0\) ✓.<br>Quadrate: \(0.36 + 0.04 + 0.04 + 0.16 + 0.04 = 0.64\)<br>\(s = \sqrt{\frac{0.64}{5 - 1}} = \sqrt{0.16} = 0.4\)', 'sa(SC)', 'SC'),
 ]),

 dict(id='k10', kompetenz='4.3-1', stufe='kern', titel='Zuordnen: Welcher Term?', rechner=False, lernen='p4', terme=False,
  auftrag='Gegeben sind die Werte ' + reihe(TERM) + '. Welcher Term gibt das Gesuchte an? Zwei Terme bleiben übrig.',
  auswahl=[r'\(\sqrt{\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{3}}\)', r'\(\sqrt{\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{4}}\)', r'\(\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{3}\)',
           r'\(\sqrt{\dfrac{(-3)^2 + 0^2 + 0^2 + 7^2}{3}}\)', r'\(\sqrt{\dfrac{-4 - 1 - 1 + 6}{3}}\)'], teile=[
  t('Standardabweichung der Stichprobe', r'\(\sqrt{\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{3}}\)', r'Der Mittelwert ist \(\frac{40}{4} = 10\). Die Abweichungen davon sind ' + reihe([-4, -1, -1, 6]) + r'. Man quadriert sie, teilt die Summe durch \(n - 1 = 3\) und zieht die Wurzel.<br>Der Term mit \(-3\) und \(7\) rechnet mit dem Median \(9\) statt mit dem Mittelwert. Ohne Quadrate gibt die Summe immer \(0\).', 'sa(TERM)', 'TERM'),
  t(r'Varianz \(s^2\) der Stichprobe', r'\(\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{3}\)', r'Die Varianz ist das Quadrat der Standardabweichung, also derselbe Term ohne Wurzel. Ihr Wert ist \(\frac{16 + 1 + 1 + 36}{3} = \frac{54}{3} = 18\).', 'sa(TERM)**2', 'TERM'),
  t('Standardabweichung, wenn die vier Werte die ganze Grundgesamtheit sind', r'\(\sqrt{\dfrac{(-4)^2 + (-1)^2 + (-1)^2 + 6^2}{4}}\)', r'Sind alle Werte bekannt, gibt es nichts zu schätzen. Dann teilt man durch \(n = 4\), in der Tabellenkalkulation mit ' + code('STABW.N') + '.', 'sn(TERM)', 'TERM'),
 ]),

 dict(id='k11', kompetenz='4.3-1', stufe='kern', titel='Zwei Messreihen vergleichen', rechner=False, lernen='p8', lang=True,
  auftrag='Reihe A: ' + reihe(REIHE_A) + '<br>Reihe B: ' + reihe(REIHE_B) + '<br>Richtig oder falsch? Begründe.', teile=[
  t('Beide Reihen haben denselben Mittelwert.', 'Richtig', r'In beiden Reihen ist die Summe \(78\).<br>\(\bar{x} = \frac{78}{6} = 13\)', 'mw(REIHE_A) == mw(REIHE_B) == 13'),
  t('In der Reihe A ist der Modus grösser als der Median.', 'Falsch', 'A geordnet: ' + reihe(sorted(REIHE_A)) + r'. Die beiden mittleren Werte sind \(13\), also ist der Median \(13\). Auch der Modus ist \(13\). Die beiden sind gleich gross.', 'modi(REIHE_A)[0] > med(REIHE_A)'),
  t('Die Standardabweichung von A ist grösser als die von B.', 'Richtig', r'Das sieht man ohne Rechnung: Der Mittelwert ist gleich, aber in A liegen \(8\) und \(18\) viel weiter von \(13\) weg als alle Werte in B. Die übrigen vier Werte, ' + reihe([12, 13, 13, 14]) + r', sind in beiden Reihen dieselben. Gerechnet: ' + r'\(s_A = \sqrt{\frac{52}{5}} \approx 3.22\) und \(s_B = \sqrt{\frac{10}{5}} \approx 1.41\)',
    'sa(REIHE_A) > sa(REIHE_B)', werte=dict(s_A='sa(REIHE_A)', s_B='sa(REIHE_B)')),
  t('Auch die Quartilsdifferenz von A ist grösser als die von B.', 'Falsch', 'B geordnet: ' + reihe(sorted(REIHE_B)) + r'. In beiden Reihen ist \(Q_1 = 12\) und \(Q_3 = 14\), die Quartilsdifferenz ist beide Male \(14 - 12 = 2\). Die äussersten Werte haben darauf keinen Einfluss.', 'qd(REIHE_A) > qd(REIHE_B)', 'REIHE_B'),
 ]),

 dict(id='k12', kompetenz='4.3-1', stufe='kern', titel='Störungen an der Verpackungsmaschine', rechner=False, lernen='p5', terme=False,
  bild=tabelle(['Störungen pro Tag', 'Anzahl Tage'], list(STOER.items()), 'Häufigkeitstabelle: Störungen pro Tag und Anzahl Tage'),
  auftrag='Ein Betrieb zählt während mehrerer Wochen die Störungen an einer Maschine.', teile=[
  t('Mittelwert der Störungen pro Tag', r'\(1.45\)', r'Anzahl Tage: \(5 + 7 + 4 + 2 + 2 = 20\)<br>Jeder Wert zählt so oft, wie er vorkommt:<br>\(0 \cdot 5 + 1 \cdot 7 + 2 \cdot 4 + 3 \cdot 2 + 4 \cdot 2 = 29\)<br>\(\bar{x} = \frac{29}{20} = 1.45\)', 'mw(STOER)'),
  t('Median', r'\(1\)', r'Bei \(20\) Tagen stehen der zehnte und der elfte Wert in der Mitte. Die Werte \(1\) bis \(5\) der geordneten Liste sind \(0\), die Werte \(6\) bis \(12\) sind \(1\).<br>\(\tilde{x} = \frac{1 + 1}{2} = 1\)', 'med(STOER)'),
  t('Quartilsdifferenz', r'\(1.5\)', r'Jede Hälfte hat zehn Werte.<br>Untere Hälfte: Der fünfte Wert ist \(0\), der sechste ist \(1\). Also ist \(Q_1 = \frac{0 + 1}{2} = 0.5\).<br>Obere Hälfte: In der Mitte stehen der fünfzehnte und der sechzehnte Wert, beide sind \(2\). Also ist \(Q_3 = 2\).<br>\(\text{QD} = 2 - 0.5 = 1.5\)', 'qd(STOER)', 'STOER'),
 ]),

 dict(id='k13', kompetenz='4.3-1', stufe='kern', titel='Eine Häufigkeit fehlt', rechner=False, lernen='p5', lang=True, unbekannte='k', bereich=(16, 30), terme=False,
  bild=tabelle(['Dicke [mm]', 'Anzahl'], [(10, 6), (12, 9), (15, '<i>k</i>')], 'Häufigkeitstabelle: Dicke der Glasscheiben und Anzahl, die Anzahl der dicksten ist k'),
  auftrag=r'Ein Glaser notiert die Dicke der bestellten Scheiben. Die Anzahl \(k\) der dicksten Scheiben ist nicht mehr lesbar.', teile=[
  t(r'Der Mittelwert ist \(12\text{ mm}\). Bestimme \(k\).', r'\(k = 4\)', r'Der Mittelwert ist die Summe aller Dicken geteilt durch die Anzahl Scheiben.<br>Summe: \(6 \cdot 10 + 9 \cdot 12 + 15k = 168 + 15k\)<br>Anzahl: \(6 + 9 + k = 15 + k\)<br>\(\frac{168 + 15k}{15 + k} = 12\)<br>\(168 + 15k = 12 \cdot (15 + k)\)<br>\(168 + 15k = 180 + 12k\)<br>\(3k = 12\)<br>\(k = 4\)', '[k for k in range(100) if 6*10 + 9*12 + 15*k == 12*(15 + k)][0]'),
  t(r'Ab welcher Anzahl \(k\) ist der Median \(15\text{ mm}\)?', r'\(k \geq 16\)', r'Vor den dicksten Scheiben stehen \(6 + 9 = 15\) dünnere. Der Median ist \(15\text{ mm}\), wenn mehr als die Hälfte aller Scheiben \(15\text{ mm}\) dick ist. Dafür muss \(k\) grösser als \(15\) sein.<br>Bei genau \(k = 15\) wären die mittleren Werte \(12\) und \(15\), der Median also \(13.5\text{ mm}\).',
    "(bereich('k >= 16', 'k'), all((med([10]*6 + [12]*9 + [15]*k) == 15) == (k >= 16) for k in range(60)))"),
 ]),

 dict(id='k14', kompetenz='4.3-1', stufe='kern', titel='Parkdauer in Klassen', rechner=True, lernen='p5', lang=True, terme=False,
  bild=tabelle(['Parkdauer [min]', 'Anzahl Autos'], [('[0; 30[', 14), ('[30; 60[', 22), ('[60; 90[', 9), ('[90; 120[', 5)], 'Klassierte Daten: Parkdauer und Anzahl Autos'),
  auftrag='Eine Schranke hat die Parkdauern nur in Klassen gespeichert. Die genauen Werte fehlen. Rechne darum so, als ob jeder Wert in der Mitte seiner Klasse läge.', teile=[
  t('Bestimme den Mittelwert näherungsweise.', r'\(\bar{x} \approx 48\text{ min}\)', r'Klassenmitten in Minuten: ' + reihe(PARK) + r', zum Beispiel \(\frac{30 + 60}{2} = 45\).<br>Anzahl Autos: \(14 + 22 + 9 + 5 = 50\)<br>\(14 \cdot 15 + 22 \cdot 45 + 9 \cdot 75 + 5 \cdot 105 = 2400\)<br>\(\frac{2400}{50} = 48\)<br>Mit dem Rechner: Klassenmitten in L1, Anzahlen in L2, bei FRQ die Liste L2 wählen. Zuerst prüfen, ob \(n = 50\) angezeigt wird.', '(None, mw(PARK))', werte=dict(n='len(PARK)')),
  t(r'Bestimme die Standardabweichung \(s\) (Teiler \(n - 1\)) näherungsweise, auf eine Dezimale.', r'\(s \approx 27.9\text{ min}\)', r'Abweichungen der Klassenmitten von \(48\): ' + reihe([-33, -3, 27, 57]) + r'. Jedes Quadrat zählt so oft wie die Klasse Autos hat:<br>\(14 \cdot 33^2 + 22 \cdot 3^2 + 9 \cdot 27^2 + 5 \cdot 57^2 = 38\,250\)<br>Geteilt wird durch \(50 - 1 = 49\): [[√(38250÷49)|27.93943888]]', 'sa(PARK)', 'PARK'),
  t('In welcher Klasse liegt der Median der genauen Parkdauern?', r'\([30; 60[\)', r'Bei \(50\) Autos stehen der fünfundzwanzigste und der sechsundzwanzigste Wert in der Mitte. Die erste Klasse enthält die Werte \(1\) bis \(14\), die zweite die Werte \(15\) bis \(36\). Beide mittleren Werte liegen also in der zweiten Klasse. Diese Antwort ist genau, keine Näherung.', 'klasse_der_mitte()'),
 ]),

 dict(id='k15', kompetenz='4.3-1', stufe='kern', titel='Kohlrabi auf der Waage', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag='Eine Gärtnerei wiegt nach der Ernte ' + r'\(24\) Kohlrabi. Massen in Gramm:<br>' + reihe(KOHL) + '<br>Benutze die Statistikfunktion des Rechners oder eine Tabellenkalkulation.', teile=[
  t('Mittelwert, auf ganze Gramm gerundet', r'\(\bar{x} \approx 662\text{ g}\)', r'Alle Werte in die Liste L1 eintippen. Danach zuerst die Anzahl kontrollieren: \(n = 24\).<br>Die Summe ist \(15\,880\).<br>\(\bar{x} = \frac{15\,880}{24} \approx 662\)', '(None, mw(KOHL))', 'KOHL'),
  t(r'Standardabweichung \(s\) der Stichprobe (Teiler \(n - 1\)), auf eine Dezimale', r'\(s \approx 88.1\text{ g}\)', r'In der Tabellenkalkulation: ' + code('=STABW.S(A1:A24)') + r'. Geteilt wird durch \(n - 1 = 23\).<br>Steht bei dir \(86.2\), hast du den Wert mit dem Teiler \(n = 24\) genommen.', '(sa(KOHL), round(sn(KOHL), 1) == 86.2)', 'KOHL'),
  t(r'Wie viele Kohlrabi haben eine Masse zwischen \(\bar{x} - s\) und \(\bar{x} + s\)? Gib auch den Anteil in Prozent an.', r'\(18\) Kohlrabi, das sind \(75\,\%\)', r'\(662 - 88 = 574\) und \(662 + 88 = 750\)<br>Darunter liegen ' + reihe([492, 538, 559]) + ', darüber ' + reihe([759, 820, 883]) + r'. Es bleiben \(24 - 6 = 18\) Kohlrabi.<br>\(\frac{18}{24} = 0.75 = 75\,\%\)',
    '(sum(mw(KOHL) - sa(KOHL) <= w <= mw(KOHL) + sa(KOHL) for w in KOHL), 18/24)'),
 ]),

 dict(id='k16', kompetenz='4.3-1', stufe='kern', titel='Wanderkarten in fünf Filialen', rechner=False, lernen='p6', lang=True, terme=False,
  bild=blatt(KARTEN, 'Tabellenblatt: Filiale in Spalte A, verkaufte Karten in Spalte B, Zeile 7 ist das Total'),
  auftrag='In einer Tabellenkalkulation stehen die verkauften Karten von fünf Filialen und ihr Total.', teile=[
  t('Jemand berechnet den Mittelwert pro Filiale mit ' + code('=MITTELWERT(B2:B7)') + '. Welche Zahl erscheint?', r'\(150\)', r'Der Bereich umfasst sechs Zellen, auch das Total in B7.<br>\(\frac{70 + 130 + 60 + 110 + 80 + 450}{6} = \frac{900}{6} = 150\)<br>Das kann nicht stimmen: Keine Filiale hat mehr als \(130\) Karten verkauft.', 'mw(KARTEN)'),
  t('Wie lautet die richtige Formel, und welche Zahl liefert sie?', code('=MITTELWERT(B2:B6)') + r' liefert \(90\)', r'Nur die fünf Filialen gehören in den Bereich.<br>\(\bar{x} = \frac{450}{5} = 90\)', 'mw(KARTEN[:5])', platz=16),
  t('Wie gross ist der Median pro Filiale, und welche Zahl erscheint bei ' + code('=MEDIAN(B2:B7)') + '?', r'Der Median ist \(80\), es erscheint \(95\).', r'Die fünf Filialen, geordnet: ' + reihe(sorted(z[1] for z in KARTEN[1:6])) + r'. Der dritte Wert ist \(80\).<br>Mit dem Total sind es sechs Werte, in der Mitte stehen \(80\) und \(110\).<br>\(\frac{80 + 110}{2} = 95\)', '(med(KARTEN[:5]), med(KARTEN))'),
 ]),

 dict(id='k17', kompetenz='4.3-1', stufe='kern', titel='Zuordnen: Frage und Formel', rechner=False, lernen='p6',
  auftrag=r'In den Zellen B2 bis B61 stehen die Dauern von \(60\) Wartungen in Minuten. Welche Formel beantwortet die Frage? Zwei Formeln bleiben übrig.', auswahl=[code(f) for f in FORMELN], teile=[
  t('Welche Dauer kam am häufigsten vor?', code('=MODUS.EINF(B2:B61)'), 'Der häufigste Wert ist der Modus. Gibt es mehrere Modi, nennt die Formel nur einen davon.', "formel_fuer('haeufig')"),
  t(r'Welche Zahl, mal \(60\) gerechnet, ergibt die gesamte Wartungszeit?', code('=MITTELWERT(B2:B61)'), 'Mittelwert mal Anzahl gibt die Summe. Das gilt nur für den Mittelwert, nicht für Median oder Modus.', "formel_fuer('summe')"),
  t('Welche Dauer teilt die geordneten Werte in zwei gleich grosse Hälften?', code('=MEDIAN(B2:B61)'), r'Das ist der Median, bei \(60\) Werten die Mitte zwischen dem dreissigsten und dem einunddreissigsten.', "formel_fuer('mitte')"),
  t('Wie breit ist der Bereich, in dem rund die mittlere Hälfte der Dauern liegt?', code('=QUARTILE.INKL(B2:B61; 3)-QUARTILE.INKL(B2:B61; 1)'), 'Das ist die Quartilsdifferenz, oberes minus unteres Quartil. Das Programm bestimmt die Quartile nach einem eigenen Verfahren, das Ergebnis kann von der Handrechnung etwas abweichen.', "formel_fuer('mittlere')"),
 ]),

 dict(id='k18', kompetenz='4.3-1', stufe='kern', titel='Kann das stimmen?', rechner=False, lernen='p6', lang=True, auswahl=['möglich', 'unmöglich'],
  auftrag=r'In einem Labor wurde \(30\)-mal die Raumtemperatur gemessen. Der kleinste Wert ist \(19.2\,^\circ\text{C}\), der grösste \(23.6\,^\circ\text{C}\). Ist die angegebene Masszahl möglich?', teile=[
  t(r'Mittelwert \(24.1\,^\circ\text{C}\)', 'unmöglich', r'Der Mittelwert liegt nie über dem grössten und nie unter dem kleinsten Wert. \(24.1\) ist grösser als \(23.6\).', "'möglich' if 19.2 <= 24.1 <= 23.6 else 'unmöglich'"),
  t(r'Standardabweichung \(5.1\,^\circ\text{C}\)', 'unmöglich', r'Die Standardabweichung ist nie grösser als die Spannweite, und die ist hier nur \(23.6 - 19.2 = 4.4\). So weit kann kein Wert vom Mittelwert entfernt sein.', "'möglich' if sa([19.2]*15 + [23.6]*15) >= 5.1 else 'unmöglich'"),
  t(r'Quartilsdifferenz \(0\,^\circ\text{C}\)', 'möglich', r'Das geht, wenn \(Q_1\) und \(Q_3\) gleich gross sind. Dann sind die mittleren Werte alle gleich, zum Beispiel wenn ein einziger Wert \(28\)-mal gemessen wurde.', "'möglich' if qd([19.2] + [21.0]*28 + [23.6]) == 0 else 'unmöglich'", terme=False),
 ]),

 dict(id='k19', kompetenz='4.3-1', stufe='kern', titel='Zwei Bolzen passen nicht ins Bild', rechner=False, lernen='p4', lang=True, unbekannte='d', terme=False,
  auftrag=r'Neun Bolzen haben im Mittel die Länge \(25\text{ mm}\), ihre Standardabweichung (Teiler \(n - 1\)) ist \(s = 1.5\text{ mm}\). Sieben Bolzen sind genau \(25\text{ mm}\) lang, zwei nicht.', teile=[
  t('Wie lang sind die beiden anderen zusammen?', r'\(50\text{ mm}\)', r'Alle neun zusammen: \(9 \cdot 25 = 225\)<br>Die sieben gleichen: \(7 \cdot 25 = 175\)<br>Für die beiden anderen bleiben \(225 - 175 = 50\).', '9*25 - 7*25'),
  t('Wie lang ist jeder der beiden?', r'\(22\text{ mm}\) und \(28\text{ mm}\)', r'Zusammen sind sie \(50\text{ mm}\) lang. Der eine ist also um \(d\) kürzer als \(25\text{ mm}\), der andere um \(d\) länger. Zur Quadratsumme tragen nur diese beiden bei:<br>\(\frac{d^2 + d^2}{9 - 1} = 1.5^2\)<br>\(2d^2 = 8 \cdot 2.25 = 18\)<br>\(d^2 = 9\), also \(d = 3\)<br>Die Längen sind \(25 - 3 = 22\) und \(25 + 3 = 28\).',
    '(25 - 3, 25 + 3, gleich(sa([25]*7 + [22, 28]), 1.5))', werte=dict(d='3')),
 ]),

 # ══ 4.3-2 Passende Masszahl wählen: Kern (6 Aufgaben, 22 Teile) ═══════════════════════════════════
 dict(id='k20', kompetenz='4.3-2', stufe='kern', titel='Der langsamste Samen', rechner=False, lernen='p7', auswahl=['ändert sich', 'bleibt gleich'],
  auftrag='Neun Samen brauchten so viele Tage bis zum Keimen: ' + reihe(KEIM) + r'. Nimm an, der langsamste Samen hätte nicht \(13\), sondern \(31\) Tage gebraucht. Welche Masszahlen wären dann anders? Entscheide möglichst ohne Rechnung.', teile=[
  t('Mittelwert', 'ändert sich', r'Jeder Wert steckt in der Summe. Sie wird um \(31 - 13 = 18\) grösser, der Mittelwert um \(\frac{18}{9} = 2\) Tage.', 'wirkung(mw)'),
  t('Median', 'bleibt gleich', r'Geordnet steht \(8\) in der Mitte. Der geänderte Wert war schon der grösste und bleibt es. Die Mitte bleibt an ihrem Platz.', 'wirkung(med)'),
  t('Spannweite', 'ändert sich', r'Sie rechnet mit dem grössten Wert: vorher \(13 - 5 = 8\), nachher \(31 - 5 = 26\).', 'wirkung(spw)'),
  t('Quartilsdifferenz', 'bleibt gleich', r'\(Q_1 = 6\) und \(Q_3 = \frac{9 + 10}{2} = 9.5\) hängen nicht vom grössten Wert ab, solange er der grösste bleibt.', 'wirkung(qd)', 'KEIM'),
  t('Standardabweichung', 'ändert sich', r'Sie rechnet mit den Abweichungen aller Werte vom Mittelwert. Durch den Ausreisser wird sie viel grösser.<br>Masszahlen, die ein einzelner extremer Wert kaum verändert, heissen robust. Hier sind das Median und Quartilsdifferenz.', 'wirkung(sa)', 'KEIM'),
 ]),

 dict(id='k21', kompetenz='4.3-2', stufe='kern', titel='Sieben Offerten für eine Treppe', rechner=False, lernen='p7', lang=True, terme=False,
  auftrag='Für dieselbe Holztreppe gehen sieben Offerten ein, in CHF: ' + reihe(OFFERTEN), teile=[
  t('Bestimme Mittelwert und Median.', r'Mittelwert CHF \(5000\), Median CHF \(4200\)', 'Geordnet: ' + reihe(sorted(OFFERTEN)) + r'.<br>\(\bar{x} = \frac{35\,000}{7} = 5000\)<br>Der Median ist der vierte Wert:<br>\(\tilde{x} = 4200\)', '(mw(OFF), med(OFF))'),
  t('Welche der beiden Zahlen beschreibt eine übliche Offerte besser? Begründe mit den Daten.', r'der Median: \(6\) von \(7\) Offerten liegen unter dem Mittelwert', r'Die Offerte über CHF \(10\,200\) ist ein Ausreisser und zieht den Mittelwert nach oben. Keine einzige Offerte liegt in der Nähe von CHF \(5000\). Die anderen sechs liegen zwischen CHF \(3900\) und CHF \(4350\), nahe beim Median.',
    '(sum(w < mw(OFF) for w in OFF), len(OFF))', platz=24),
  t('Welches Streumass passt dazu? Berechne es.', r'die Quartilsdifferenz, CHF \(350\)', r'Zum Median gehört die Quartilsdifferenz, auch sie ist robust. Spannweite und Standardabweichung wären durch den Ausreisser stark vergrössert.<br>Der Median gehört zu keiner Hälfte: \(Q_1 = 4000\) und \(Q_3 = 4350\)<br>\(\text{QD} = 4350 - 4000 = 350\)', 'qd(OFF)', 'OFF', platz=24),
 ]),

 dict(id='k22', kompetenz='4.3-2', stufe='kern', titel='Zuordnen: Welches Lagemass passt?', rechner=False, lernen='p8', lang=True, auswahl=['Mittelwert', 'Median', 'Modus'],
  auftrag='Welches Lagemass beantwortet die Frage? Ein Lagemass kann mehrmals vorkommen.', teile=[
  t('Eine Band spielt als Zugabe nur ein einziges Lied. Vor dem Konzert durfte sich jede Person im Publikum ein Lied wünschen. Welches Lied soll es sein?', 'Modus', 'Passend ist das Lied, das am häufigsten gewünscht wurde. Lieder kann man zählen, aber nicht mitteln und nicht ordnen.', "'Modus'"),
  t('Eine Gemeinde kennt den Wasserverbrauch von einigen ausgelosten Haushalten und will daraus den Verbrauch aller Haushalte hochrechnen.', 'Mittelwert', 'Gesucht ist eine Summe. Mittelwert mal Anzahl Haushalte ergibt den gesamten Verbrauch, mit dem Median geht das nicht.', "'Mittelwert'"),
  t('Eine Familie sucht ein Haus und will wissen, was ein übliches Haus im Dorf kostet. Zu den Verkäufen gehören zwei sehr teure Villen.', 'Median', 'Die Villen sind Ausreisser und ziehen den Mittelwert nach oben. Der Median bleibt beim üblichen Preis.', "'Median'"),
  t('Gäste beurteilen das Essen mit «sehr gut», «gut», «genügend» oder «schlecht». Gesucht ist das Urteil in der Mitte.', 'Median', 'Die Urteile lassen sich ordnen, aber nicht addieren. Einen Mittelwert gibt es darum nicht, einen Wert in der Mitte der geordneten Liste schon.', "'Median'"),
 ]),

 dict(id='k23', kompetenz='4.3-2', stufe='kern', titel='Verspätung auf zwei Buslinien', rechner=False, lernen='p8', lang=True, terme=False,
  bild=tafel([('Linie M', punkte(LINIE_M, 0, 15, 5, 'Verspätung in Minuten', 'Punktdiagramm der Linie M über einer Skala von 0 bis 15 Minuten. Die zwölf Punkte liegen dicht beieinander zwischen 1 und 5.')),
              ('Linie N', punkte(LINIE_N, 0, 15, 5, 'Verspätung in Minuten', 'Punktdiagramm der Linie N über einer Skala von 0 bis 15 Minuten. Neun der zwölf Punkte liegen zwischen 0 und 2, je einer bei 5, 9 und 14.'))], spalten=2, breit=260),
  auftrag=r'Jeder Punkt steht für eine von \(12\) Fahrten.', teile=[
  t('Bestimme den Median beider Linien.', r'Linie M: \(3\text{ min}\), Linie N: \(1\text{ min}\)', r'Bei zwölf Fahrten stehen der sechste und der siebte Wert in der Mitte.<br>Linie M: Vier Fahrten haben \(1\) oder \(2\) Minuten Verspätung, die nächsten vier haben \(3\) Minuten. Beide mittleren Werte sind \(3\).<br>Linie N: Drei Fahrten sind pünktlich, die nächsten vier haben \(1\) Minute. Beide mittleren Werte sind \(1\).', '(med(LM), med(LN))'),
  t('Bestimme den Mittelwert beider Linien.', r'Linie M: \(3\text{ min}\), Linie N: \(3\text{ min}\)', r'Linie M: \(1 + 3 \cdot 2 + 4 \cdot 3 + 3 \cdot 4 + 5 = 36\)<br>Linie N: \(3 \cdot 0 + 4 \cdot 1 + 2 \cdot 2 + 5 + 9 + 14 = 36\)<br>In beiden Fällen ist \(\frac{36}{12} = 3\).', '(mw(LM), mw(LN))'),
  t(r'Du hast \(4\) Minuten Zeit zum Umsteigen und darfst den Anschluss nicht verpassen. Mit welcher Linie fährst du? Begründe mit der Anzahl Fahrten.', r'Mit Linie M: \(11\) von \(12\) Fahrten reichen, bei Linie N nur \(9\).',
    r'Der Anschluss klappt bei höchstens \(4\) Minuten Verspätung. Bei Linie M ist nur eine Fahrt zu spät, bei Linie N sind es drei.<br>Der kleinere Median von N hilft hier nicht: Meist ist N pünktlicher, aber die Verspätungen streuen viel stärker. Beide Mittelwerte liegen unter \(4\) Minuten, darum entscheidet hier die Streuung.', '(sum(w <= 4 for w in LM), len(LM), sum(w <= 4 for w in LN))', platz=26),
 ]),

 dict(id='k24', kompetenz='4.3-2', stufe='kern', titel='Zuordnen: Drei Marken unter den Säulen', rechner=False, lernen='p7', auswahl=['Marke P', 'Marke Q', 'Marke R'],
  bild=saeulen_marken(SCHIEF, 10, 7, MARKEN, f'Säulendiagramm mit den Werten 1 bis 10: Häufigkeiten {", ".join(str(SCHIEF.get(w, 0)) for w in range(1, 11))}. Marke P bei 7, Marke Q bei 8, Marke R bei 9.'),
  auftrag='Die Säulen zeigen, wie oft jeder Wert vorkommt. Die drei Marken stehen beim Mittelwert, beim Median und beim Modus dieser Daten. Welche gehört wozu? Entscheide ohne Rechnung.', teile=[
  t('Modus', 'Marke R', r'Der Modus ist der häufigste Wert. Die höchste Säule steht bei \(9\).', 'marke_zu(lambda z: modi(z)[0])'),
  t('Median', 'Marke Q', r'Der Median liegt in der Mitte der geordneten Werte. Die wenigen kleinen Werte zählen dabei nicht mehr als die anderen. Er bleibt darum nahe bei den hohen Säulen, bei \(8\).', 'marke_zu(med)'),
  t('Mittelwert', 'Marke P', r'Einige Werte liegen weit links. Der Mittelwert rechnet mit ihrer Grösse, sie ziehen ihn hier weiter nach links als den Median: auf \(7\). Solche Daten heissen linksschief.', 'marke_zu(mw)'),
 ]),

 dict(id='k25', kompetenz='4.3-2', stufe='kern', titel='Aussagen über Masszahlen', rechner=False, lernen='p8', lang=True,
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t('In jeder Datenreihe ist genau die Hälfte der Werte kleiner als der Mittelwert.', 'Falsch', 'Gegenbeispiel: ' + reihe([1, 1, 1, 9]) + r' hat den Mittelwert \(\frac{12}{4} = 3\). Drei von vier Werten sind kleiner. Zwei Hälften bildet der Median, nicht der Mittelwert.', 'sum(w < mw([1, 1, 1, 9]) for w in [1, 1, 1, 9]) == 2'),
  t('Kommt ein Wert dazu, der gleich gross ist wie der Mittelwert, so bleibt der Mittelwert gleich.', 'Richtig', r'Der Mittelwert ist der Ausgleichspunkt der Daten. Ein Wert, der genau dort liegt, zieht weder nach oben noch nach unten.<br>Beispiel: \(4\) und \(10\) haben den Mittelwert \(7\). Mit einer \(7\) dazu ist er \(\frac{4 + 10 + 7}{3} = \frac{21}{3} = 7\).', 'all(gleich(mw(l + [mw(l)]), mw(l)) for l in ([4, 10], [1, 1, 1, 9], [2, 5, 7, 12, 24]))'),
  t(r'Ist \(s = 0\), so sind alle Werte gleich.', 'Richtig', r'\(s\) ist nur dann \(0\), wenn die Summe der Quadrate \(0\) ist. Quadrate sind nie negativ, also muss jede einzelne Abweichung vom Mittelwert \(0\) sein.', 'sa([7, 7, 7, 7]) == 0 and sa([7, 7, 7, 7.1]) > 0', werte=dict(s='0')),
  t('Die Reihe mit der grösseren Spannweite hat auch die grössere Standardabweichung.', 'Falsch', 'Gegenbeispiel: ' + reihe([0, 5, 5, 5, 5, 10]) + r' hat die Spannweite \(10\), aber nur zwei Werte weichen vom Mittelwert \(5\) ab: \(s = \sqrt{\frac{50}{5}} \approx 3.2\).<br>' + reihe([0, 0, 0, 9, 9, 9]) + r' hat die Spannweite \(9\), aber alle Werte weichen um \(4.5\) ab: \(s = \sqrt{\frac{121.5}{5}} \approx 4.9\).',
    'sa([0, 5, 5, 5, 5, 10]) > sa([0, 0, 0, 9, 9, 9])', werte=dict(s=['sa([0, 5, 5, 5, 5, 10])', 'sa([0, 0, 0, 9, 9, 9])'])),
 ]),

 # ══ Vertiefung (5 Aufgaben, 12 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='4.3-1', stufe='vertiefung', titel='Von der Masse zum Preis', rechner=False, lernen='p4', lang=True, terme=False,
  auftrag=r'Die Pakete einer Firma haben im Mittel die Masse \(8.4\text{ kg}\), der Median ist \(8.1\text{ kg}\), die Standardabweichung \(1.2\text{ kg}\) und die Quartilsdifferenz \(1.6\text{ kg}\). Ein Paket zu verschicken kostet CHF \(4\) und dazu CHF \(2\) pro Kilogramm, genau nach Masse gerechnet.', teile=[
  t('Wie gross sind Mittelwert und Median der Preise?', r'Mittelwert CHF \(20.80\), Median CHF \(20.20\)', r'Aus jeder Masse wird der Preis: mal \(2\), dann plus \(4\). Die Reihenfolge der Pakete bleibt gleich, darum wird der Median genauso umgerechnet. Auch der Mittelwert: Jeder Summand wird verdoppelt und um \(4\) grösser.<br>\(2 \cdot 8.4 + 4 = 20.8\)<br>\(2 \cdot 8.1 + 4 = 20.2\)',
    '(2*8.4 + 4, 2*8.1 + 4, gleich(mw([2*w + 4 for w in QB]), 2*mw(QB) + 4))'),
  t('Wie gross sind Standardabweichung und Quartilsdifferenz der Preise?', r'Standardabweichung CHF \(2.40\), Quartilsdifferenz CHF \(3.20\)', r'Beide messen Abstände. Der Grundpreis verschiebt alle Preise gleich weit, die Abstände ändert er nicht. Der Faktor \(2\) verdoppelt jeden Abstand.<br>\(2 \cdot 1.2 = 2.4\)<br>\(2 \cdot 1.6 = 3.2\)',
    '(2*1.2, 2*1.6, gleich(sa([2*w + 4 for w in QB]), 2*sa(QB)))', platz=22),
  t(r'Ein zweiter Paketdienst rechnet auch mit einem Grundpreis und einem festen Preis pro Kilogramm. Bei denselben Paketen ist der Mittelwert der Preise wieder CHF \(20.80\), die Standardabweichung aber nur CHF \(1.20\). Wie hoch sind Grundpreis und Preis pro Kilogramm?', r'Grundpreis CHF \(12.40\), dazu CHF \(1\) pro Kilogramm',
    r'Nur der Preis pro Kilogramm verändert die Standardabweichung. Er ist der Faktor zwischen \(1.2\text{ kg}\) und CHF \(1.20\): \(\frac{1.2}{1.2} = 1\), also CHF \(1\) pro Kilogramm.<br>Im Mittel kostet die Masse damit CHF \(8.40\). Der Rest ist der Grundpreis: \(20.8 - 8.4 = 12.4\).', '(20.8 - 1.2/1.2*8.4, 1.2/1.2)', platz=26),
 ]),

 dict(id='v2', kompetenz='4.3-1', stufe='vertiefung', titel='Astlöcher in Brettern', rechner=False, lernen='p5', lang=True, terme=False,
  bild=tabelle(['Astlöcher im Brett', 'Anteil'], [(0, '10 %'), (1, '25 %'), (2, '40 %'), (3, '15 %'), (4, '10 %')], 'Tabelle: Astlöcher im Brett und Anteil der Bretter'),
  auftrag='Eine Sägerei kontrolliert Bretter. Vom Ergebnis sind nur die Anteile bekannt.', teile=[
  t('Berechne Mittelwert und Median der Anzahl Astlöcher pro Brett.', r'Mittelwert \(1.9\), Median \(2\)', r'Jeder Wert zählt mit seinem Anteil, zum Beispiel \(3 \cdot 0.15 = 0.45\). Alles zusammengezählt:<br>\(0 + 0.25 + 0.8 + 0.45 + 0.4 = 1.9\)<br>Für den Median die Anteile der Reihe nach addieren. Bis zum Wert \(1\) sind es \(35\,\%\), bis zum Wert \(2\) sind es \(75\,\%\). Die Mitte bei \(50\,\%\) liegt also beim Wert \(2\).',
    '(mw(aus({0: 10, 1: 25, 2: 40, 3: 15, 4: 10})), med(aus({0: 10, 1: 25, 2: 40, 3: 15, 4: 10})))'),
  t(r'Alle Bretter zusammen haben \(228\) Astlöcher. Wie viele Bretter wurden kontrolliert?', r'\(120\)', r'Mittelwert mal Anzahl gibt die Summe. Also ist die Anzahl die Summe geteilt durch den Mittelwert:<br>\(\frac{228}{1.9} = \frac{2280}{19} = 120\)', '228/mw(aus({0: 10, 1: 25, 2: 40, 3: 15, 4: 10}))'),
 ]),

 dict(id='v3', kompetenz='4.3-1', stufe='vertiefung', titel='Wurzellängen, genau und in Klassen', rechner=True, lernen='p5', lang=True, terme=False,
  auftrag='Zwölf Keimlinge haben diese Wurzellängen in Millimetern: ' + reihe(WURZEL), teile=[
  t(r'Berechne den Mittelwert zweimal, auf zwei Dezimalen: aus den genauen Werten und aus den Mitten der Klassen \([0; 10[\), \([10; 20[\), \([20; 30[\).', r'genau \(14\text{ mm}\), mit Klassen \(\approx 14.17\text{ mm}\)', r'Genau: \(\frac{168}{12} = 14\)<br>In den drei Klassen liegen \(3\), \(7\) und \(2\) Werte, die Klassenmitten sind ' + reihe([5, 15, 25]) + r'.<br>\(\frac{3 \cdot 5 + 7 \cdot 15 + 2 \cdot 25}{12} = \frac{170}{12} \approx 14.17\)',
    '(mw(WURZEL), mw([10*(w//10) + 5 for w in WURZEL]))'),
  t(r'Jemand kennt nur die Klassen. Um wie viele Millimeter kann sein Mittelwert höchstens vom genauen Mittelwert abweichen?', r'um höchstens \(5\text{ mm}\)', r'Jeder Wert liegt höchstens eine halbe Klassenbreite von seiner Klassenmitte weg, also höchstens \(\frac{10}{2} = 5\). Dann kann auch der Mittelwert nicht weiter abweichen. Genau \(5\text{ mm}\) sind es, wenn alle Werte am linken Rand ihrer Klasse liegen. Meist heben sich die Fehler zum Teil auf, hier bleiben nur \(0.17\text{ mm}\).',
    'max(mw([10*(w//10) + 5 for w in WURZEL]) - mw([10*(w//10) for w in WURZEL]), 0)', platz=26),
 ]),

 dict(id='v4', kompetenz='4.3-2', stufe='vertiefung', titel='Zwei Pumpen, zwei Grössen', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Eine kleine Pumpe dosiert im Mittel \(5.00\text{ ml}\) mit der Standardabweichung \(0.12\text{ ml}\), eine grosse im Mittel \(250.0\text{ ml}\) mit der Standardabweichung \(2.0\text{ ml}\). Um die Streuungen zu vergleichen, gibt man die Standardabweichung in Prozent des Mittelwerts an.', teile=[
  t('Welche Pumpe arbeitet, gemessen an ihrer Menge, genauer?', r'die grosse: \(0.8\,\%\) gegen \(2.4\,\%\)', r'Grosse Pumpe: \(\frac{2.0}{250} = 0.008 = 0.8\,\%\)<br>Kleine Pumpe: \(\frac{0.12}{5} = 0.024 = 2.4\,\%\)<br>In Millilitern streut die grosse Pumpe stärker, im Verhältnis zur Menge aber dreimal weniger.', '(2/250, 0.12/5)'),
  t(r'Eine dritte Pumpe dosiert im Mittel \(40\text{ ml}\). Ihre Streuung soll höchstens \(1.5\,\%\) des Mittelwerts betragen. Wie gross darf die Standardabweichung höchstens sein?', r'\(0.6\text{ ml}\)', r'\(1.5\,\%\) von \(40\) sind \(0.015 \cdot 40 = 0.6\).', '0.015*40'),
 ]),

 dict(id='v5', kompetenz='4.3-2', stufe='vertiefung', titel='S oder N am Schluss', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag='Die Tabellenkalkulation kennt ' + code('STABW.S') + r' (Teiler \(n - 1\)) und ' + code('STABW.N') + r' (Teiler \(n\)).', teile=[
  t(r'Für \(10\) Werte zeigt ' + code('STABW.S') + r' genau \(6\) an. Was zeigt ' + code('STABW.N') + ' für dieselben Werte? Runde auf zwei Dezimalen.', r'\(\approx 5.69\)', r'Aus dem ersten Ergebnis folgt die Summe der Quadrate: \(9 \cdot 6^2 = 324\)<br>Jetzt durch \(10\) teilen: \(\sqrt{\frac{324}{10}} = \sqrt{32.4} \approx 5.69\)', 'sqrt(9*6**2/10)'),
  t(r'Wie gross ist der Unterschied der beiden Anzeigen bei \(400\) Werten, wenn ' + code('STABW.S') + r' wieder \(6\) anzeigt? Runde auf drei Dezimalen.', r'\(\approx 0.008\)', r'\(\sqrt{\frac{399 \cdot 6^2}{400}} \approx 5.992\)<br>Der Unterschied ist \(6 - 5.992 = 0.008\). Bei grossen Stichproben spielt es kaum eine Rolle, welche der beiden Funktionen man nimmt.', '6 - sqrt(399*6**2/400)'),
  t(r'Aus einer Lieferung von \(5000\) Dichtungen werden \(40\) gemessen. Damit soll die Streuung der ganzen Lieferung geschätzt werden. Welche der beiden Funktionen passt? Begründe.', r'STABW.S, denn die \(40\) Dichtungen sind nur eine Stichprobe', r'Die \(40\) Dichtungen sind eine Stichprobe, die Grundgesamtheit ist die ganze Lieferung. Der Teiler \(n - 1\) ergibt die bessere Schätzung. ' + code('STABW.N') + r' passt nur, wenn die Werte schon die ganze Grundgesamtheit sind.', '(40, 40 < 5000)', platz=18),
 ]),

 # ══ Zusatz (2 Aufgaben, 4 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='4.3-1', stufe='zusatz', titel='Ein Paar kommt dazu', rechner=False, lernen='p4', lang=True, unbekannte='d', terme=False,
  auftrag=r'Fünf Werte haben den Mittelwert \(10\) und die Standardabweichung \(s = 3\) (Teiler \(n - 1\)). Zwei neue Werte kommen dazu: \(10 - d\) und \(10 + d\) mit \(d \geq 0\).', teile=[
  t(r'Für welches \(d\) haben alle sieben Werte zusammen wieder die Standardabweichung \(3\)?', r'\(d = 3\)',
    r'Der Mittelwert bleibt \(10\), denn die beiden neuen Werte liegen gleich weit darunter und darüber.<br>Summe der Quadrate der fünf Werte: \(4 \cdot 3^2 = 36\)<br>Die neuen Werte bringen zweimal \(d^2\) dazu, geteilt wird jetzt durch \(7 - 1 = 6\):<br>\(\frac{36 + 2d^2}{6} = 9\)<br>\(36 + 2d^2 = 54\)<br>\(d^2 = 9\), wegen \(d \geq 0\) also \(d = 3\)',
    '[d for d in range(0, 30) if gleich(sa([7, 7, 10, 13, 13, 10 - d, 10 + d]), 3)][0]'),
  t('Wie klein kann die Standardabweichung der sieben Werte werden? Gib den genauen Wert an.', r'\(\sqrt{6}\)',
    r'Je kleiner \(d\), desto kleiner die Summe der Quadrate. Am kleinsten ist sie für \(d = 0\), dann sind beide neuen Werte \(10\).<br>\(\sqrt{\frac{36}{6}} = \sqrt{6} \approx 2.45\)<br>Auf \(0\) kommt man nicht, denn die fünf alten Werte streuen weiterhin.', 'sa([7, 7, 10, 13, 13, 10, 10])', werte=dict(d='0')),
 ]),

 dict(id='z2', kompetenz='4.3-1', stufe='zusatz', titel='Wo ist die Summe der Quadrate am kleinsten?', rechner=False, lernen='p4', lang=True, unbekannte='c', terme=False,
  auftrag=r'Zu den Werten \(2\); \(3\); \(10\) und einer Zahl \(c\) gehört die Summe der quadrierten Abstände, \((2 - c)^2 + (3 - c)^2 + (10 - c)^2\). Sie heisst \(f(c)\).', teile=[
  t(r'Bringe \(f(c)\) auf die Grundform \(a c^2 + b c + d\).', r'\(3c^2 - 30c + 113\)', r'\((2 - c)^2 = 4 - 4c + c^2\)<br>\((3 - c)^2 = 9 - 6c + c^2\)<br>\((10 - c)^2 = 100 - 20c + c^2\)<br>Zusammengezählt: \(3c^2 - 30c + 113\)', '(2 - c)**2 + (3 - c)**2 + (10 - c)**2', werte=dict(f='lambda c: (2 - c)**2 + (3 - c)**2 + (10 - c)**2')),
  t(r'Für welches \(c\) ist \(f(c)\) am kleinsten? Was fällt dir auf?', r'\(c = 5\), das ist der Mittelwert der drei Werte', r'Der Graph ist eine nach oben geöffnete Parabel, ihr tiefster Punkt ist der Scheitel:<br>\(c = \frac{30}{2 \cdot 3} = 5\)<br>Auch der Mittelwert ist \(\frac{2 + 3 + 10}{3} = \frac{15}{3} = 5\). Von keiner anderen Zahl aus ist die Summe der quadrierten Abweichungen kleiner. Darum gehören Mittelwert und Standardabweichung zusammen.',
    'min(range(-20, 40), key=lambda c: (2 - c)**2 + (3 - c)**2 + (10 - c)**2)'),
 ]),

 # ══ Anwendungen (5 Aufgaben, 14 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='4.3-1, 4.3-2', stufe='anwendung', niveau='einfach', titel='Strom vom Dach', rechner=True, lernen='p1', lang=True,
  auftrag='Eine Solaranlage lieferte in einer Juniwoche an den einzelnen Tagen so viel Energie, in Kilowattstunden: ' + reihe(STROM, 1), teile=[
  t('Berechne Mittelwert und Median.', r'Mittelwert \(25\text{ kWh}\), Median \(30.2\text{ kWh}\)', r'\(\bar{x} = \frac{175}{7} = 25\)<br>Geordnet: ' + reihe(sorted(STROM), 1) + r'. Der vierte Wert ist der Median.', '(mw(STROM), med(STROM))'),
  t(r'Schätze, wie viel Energie die Anlage im ganzen Juni (\(30\) Tage) liefert. Welche der beiden Masszahlen brauchst du dafür, und warum?', r'mit dem Mittelwert, etwa \(750\text{ kWh}\)', r'Gesucht ist eine Summe. Mittelwert mal Anzahl gibt die Summe: \(30 \cdot 25 = 750\).<br>Der Median lässt die beiden trüben Tage ausser Acht. Mit ihm käme man auf \(30 \cdot 30.2 = 906\). Das wäre nur bei fast lauter sonnigen Tagen zu erwarten. Die Schätzung setzt voraus, dass das Wetter im übrigen Juni ähnlich ist.', '30*mw(STROM)', platz=26),
 ]),

 dict(id='a2', kompetenz='4.3-1, 4.3-2', stufe='anwendung', niveau='mittel', titel='Wie hoch darf das Regal sein?', rechner=False, lernen='p3', lang=True,
  bild=boxplot(REICH, 170, 240, 2, 10, 'Reichhöhe in cm', 'Boxplot über einer Skala von 170 bis 240 Zentimetern mit Teilstrichen alle zwei Zentimeter. Kleinster Wert 178, Box von 192 bis 214 mit einem Strich bei 203, grösster Wert 236.'),
  auftrag=r'Bei \(40\) Angestellten eines Lagers wurde gemessen, wie hoch sie mit ausgestrecktem Arm reichen. Der Boxplot fasst die Werte zusammen.', teile=[
  t('Das oberste Regal soll so hoch wie möglich sein, aber für etwa drei Viertel der Angestellten erreichbar. Wie hoch darf es liegen?', r'\(192\text{ cm}\)', r'Gesucht ist die Höhe, die etwa drei Viertel erreichen oder übertreffen. Das ist das untere Quartil, der linke Rand der Box: \(Q_1 = 192\text{ cm}\).', '(q1(REICH), 0.7 < sum(w >= q1(REICH) for w in REICH)/40 < 0.8)', 'REICH'),
  t('Die Leiterin schlägt vor, den Median als Höhe zu nehmen. Wie viele der Angestellten kämen dann ungefähr nicht hinauf?', r'etwa \(20\)', r'Der Median liegt bei \(203\text{ cm}\). Rund die Hälfte der Werte ist kleiner: \(\frac{40}{2} = 20\). Eine Höhe, die «im Mittel» passt, schliesst etwa die Hälfte aus.', '(20, abs(sum(w < med(REICH) for w in REICH) - 20) <= 1)'),
  t('Ein Kabelkanal soll so hoch hängen, dass ihn keine der gemessenen Personen berühren kann. Welche Masszahl ist dafür wichtig, und was folgt?', r'der grösste Wert: höher als \(236\text{ cm}\)', r'Hier geht es nicht um eine übliche Person, sondern um die grösste Reichhöhe. Sie steht am rechten Ende des Boxplots: \(236\text{ cm}\). Der Kanal muss höher hängen, am besten mit einer Reserve.', 'max(REICH)', platz=18),
 ]),

 dict(id='a3', kompetenz='4.3-1, 4.3-2', stufe='anwendung', niveau='mittel', titel='Sechs Drahtseile', rechner=False, lernen='p4', lang=True,
  auftrag='Eine Seilerei belastet sechs Seilstücke, bis sie reissen. Kraft beim Reissen in Kilonewton (kN): ' + reihe(SEILE) + r'.<br>Die Seilerei gibt eine Lieferung frei, wenn \(\bar{x} - 2s\) mindestens \(37\text{ kN}\) beträgt.', teile=[
  t(r'Berechne \(\bar{x}\) und \(s\) (Teiler \(n - 1\)).', r'Mittelwert \(42\text{ kN}\), Standardabweichung \(s = 2\text{ kN}\)', r'\(\bar{x} = \frac{252}{6} = 42\)<br>Abweichungen: ' + reihe([3, -3, 1, -1, 0, 0]) + r'<br>Summe der Quadrate: \(9 + 9 + 1 + 1 + 0 + 0 = 20\)<br>\(s = \sqrt{\frac{20}{6 - 1}} = \sqrt{4} = 2\)', '(mw(SEILE), sa(SEILE))', 'SEILE'),
  t('Wird die Lieferung freigegeben?', r'Ja, der Wert ist \(38\text{ kN}\).', r'\(42 - 2 \cdot 2 = 38\)<br>Verlangt sind mindestens \(37\), die Bedingung ist erfüllt.', '(mw(SEILE) - 2*sa(SEILE), mw(SEILE) - 2*sa(SEILE) >= 37)'),
  t(r'Eine andere Lieferung hat den höheren Mittelwert \(44\text{ kN}\) und \(s = 4\text{ kN}\). Entscheide auch hier und erkläre den Unterschied.', r'Nein, der Wert ist nur \(36\text{ kN}\).', r'\(44 - 2 \cdot 4 = 36\), das ist weniger als \(37\).<br>Im Mittel halten diese Seile mehr aus, aber die Werte streuen doppelt so stark. Darum muss man eher mit einzelnen schwachen Seilen rechnen. Der Mittelwert allein sagt das nicht.', '(44 - 2*4, 44 - 2*4 < 37)', platz=24, werte=dict(s='4')),
 ]),

 dict(id='a4', kompetenz='4.3-1, 4.3-2', stufe='anwendung', niveau='mittel', titel='Warten in der Leitung', rechner=True, lernen='p5', lang=True,
  bild=tabelle(['Wartezeit [min]', 'Anzahl Anrufe'], list(ANRUFE.items()), 'Häufigkeitstabelle: Wartezeit am Telefon und Anzahl Anrufe'),
  auftrag='Eine Kundenberatung hat an einem Tag die Wartezeiten der Anrufe festgehalten, auf ganze Minuten aufgerundet.', teile=[
  t('Berechne Mittelwert und Median der Werte in der Tabelle, wenn nötig auf zwei Dezimalen.', r'Mittelwert \(4.12\text{ min}\), Median \(2\text{ min}\)', r'Anzahl Anrufe: \(16 + 13 + 8 + 5 + 4 + 4 = 50\)<br>Jede Wartezeit mal ihre Anzahl, zum Beispiel \(4 \cdot 20 = 80\), alles zusammengezählt:<br>\(16 + 26 + 24 + 20 + 40 + 80 = 206\)<br>\(\bar{x} = \frac{206}{50} = 4.12\)<br>In der Mitte stehen der fünfundzwanzigste und der sechsundzwanzigste Wert. Die Werte \(17\) bis \(29\) der geordneten Liste sind \(2\).<br>\(\tilde{x} = 2\)', '(mw(ANRUFE), med(ANRUFE))'),
  t('Die Firma wirbt: «Mehr als die Hälfte der Anrufe nehmen wir innert zwei Minuten entgegen.» Eine Zeitung schreibt: «Im Durchschnitt wartet man über drei Minuten.» Wer hat recht? Beachte, dass aufgerundet wurde.', r'Beide: \(29\) von \(50\) warten höchstens zwei Minuten, und der genaue Mittelwert ist grösser als \(3.12\text{ min}\).', r'\(16 + 13 = 29\), das sind \(\frac{29}{50} = 58\,\%\).<br>Durch das Aufrunden ist jede Wartezeit um weniger als eine Minute zu gross. Der genaue Mittelwert ist also grösser als \(4.12 - 1 = 3.12\) Minuten, auch die Zeitung hat recht.<br>Die Daten sind schief: Acht Anrufe mit \(10\) oder \(20\) Minuten ziehen den Mittelwert nach oben. Jede Seite nennt die Masszahl, die ihr nützt. Ehrlich ist, beide anzugeben.',
    '(sum(w <= 2 for w in ANRUFE), 50, mw(ANRUFE) - 1)', platz=26),
  t(r'Neu werden die vier längsten Wartezeiten von \(20\) auf \(10\) Minuten verkürzt. Wie ändern sich Mittelwert und Median?', r'Der Mittelwert sinkt auf \(3.32\text{ min}\), der Median bleibt \(2\text{ min}\).', r'Die Summe sinkt um \(4 \cdot 10 = 40\).<br>\(\frac{206 - 40}{50} = \frac{166}{50} = 3.32\)<br>Die mittleren Werte der geordneten Liste sind dieselben. Der Median zeigt diese Verbesserung also nicht. Robust heisst nicht immer besser.', '(mw([min(w, 10) for w in ANRUFE]), med([min(w, 10) for w in ANRUFE]))'),
 ]),

 dict(id='a5', kompetenz='4.3-1, 4.3-2', stufe='anwendung', niveau='anspruchsvoll', titel='Fühler mit Aussetzern', rechner=True, lernen='p6', lang=True,
  bild=tabelle(['Formel', 'Anzeige'], [(code(f), w) for f, w in (('=ANZAHL(B2:B501)', '500'), ('=MIN(B2:B501)', '−99'), ('=MAX(B2:B501)', '6.2'), ('=MITTELWERT(B2:B501)', '3.176'), ('=MEDIAN(B2:B501)', '4.1'), ('=STABW.S(B2:B501)', '9.2'), ('=ZÄHLENWENN(B2:B501; -99)', '4'))],
               'Auswertung der Temperaturen: Formeln und angezeigte Werte'),
  auftrag=r'Ein Fühler misst in einem Kühlraum die Temperatur in Grad Celsius. Fällt er aus, schreibt er \(-99\) in die Tabelle. Alle echten Messwerte liegen zwischen \(2.3\) und \(6.2\).', teile=[
  t(r'Begründe mit der Spannweite, dass \(9.2\) nicht die Standardabweichung der echten Messwerte sein kann.', r'Ihre Spannweite ist höchstens \(3.9\), und \(9.2\) ist grösser.', r'Spannweite der echten Werte: höchstens \(6.2 - 2.3 = 3.9\). Die Standardabweichung ist nie grösser als die Spannweite. Der Wert \(9.2\) stammt fast ganz von den vier Einträgen \(-99\), deren Abweichung vom Mittelwert riesig ist.', '(6.2 - 2.3, 9.2, 9.2 > 6.2 - 2.3)', platz=20),
  t('Berechne die mittlere Temperatur aus den echten Messwerten.', r'\(4\,^\circ\text{C}\)', r'Summe mit den Fehlern: \(500 \cdot 3.176 = 1588\)<br>Vier Einträge \(-99\) wegnehmen: \(1588 - 4 \cdot (-99) = 1588 + 396 = 1984\)<br>Es bleiben \(500 - 4 = 496\) echte Werte.<br>\(\bar{x} = \frac{1984}{496} = 4\)', '(500*3.176 - 4*(-99))/(500 - 4)', terme=False),
  t(r'Um wie viele Plätze verschiebt sich die Mitte der geordneten Liste, wenn die vier Fehler gelöscht werden? Was heisst das für den Median?', r'Um \(2\) Plätze, der Median ändert sich kaum.', r'Mit den Fehlern stehen die Plätze \(250\) und \(251\) in der Mitte. Die vier Fehler belegen die Plätze \(1\) bis \(4\). Ohne sie stehen die alten Plätze \(252\) und \(253\) in der Mitte.<br>Unter \(500\) dicht liegenden Werten unterscheiden sich benachbarte kaum. Der Median ist robust, er lag schon vorher bei etwa \(4.1\,^\circ\text{C}\).',
    '(4 + (496 + 1)/2 - (500 + 1)/2,)', platz=24),
 ]),
]
