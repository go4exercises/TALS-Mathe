r"""Lernpfad 1.2 Zahlen und zugehörige Grundoperationen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 1.2 wiederholen.
Abgrenzung: nur Zahlen. Struktur von Termen, Klammern setzen und Einsetzen gehören zu 1.1, Bruchterme mit Variablen zu 1.3, Potenzgesetze,
wissenschaftliche Schreibweise und Rechnen mit Wurzeln zu 1.4. Beträge nur als Zahl und als Abstand, Betragsgleichungen mit
Fallunterscheidung gehören ins Schwerpunktfach.
"""
from fractions import Fraction
from math import isqrt, prod

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, figur, kreis, name, schrift, strecke, vieleck, zahl

TS, HI = 'grundlagen/g1-2-zahlen-grundoperationen.html', 'grundlagen/g1-1-grundlagen.html'
SEITE = dict(datei='lernpfade/zahlen-grundoperationen.html', nr='1.2', titel='Zahlen und zugehörige Grundoperationen', matrix='g1', nav='g1-2',
             lead='40 Aufgaben mit 136 Teilaufgaben, von den Zahlenmengen bis zum Doppelbruch. Zu jeder Aufgabe gibt es das Resultat und den '
                  'ganzen Lösungsweg.',
             vorwissen=r'Das kleine Einmaleins, die Quadratzahlen bis \(15^2 = 225\) und einfache Brüche, zum Beispiel \(\frac{6}{8} = \frac{3}{4}\).',
             vorlink=[('Themenseite 1.1 Grundlagen', HI)],
             einstieg=[('der Themenseite 1.2', TS)],
             themen=[('Zahlenmengen', TS + '#definition'),
                     ('Bruch, Dezimalzahl, Prozent', TS + '#darstellungen'),
                     ('Rechnen mit Prozent', TS + '#clip-g1-2-prozent-faktor'),
                     ('Vierfeldertafel', TS + '#vierfeldertafel'),
                     ('Periodische Dezimalzahlen', TS + '#clip-g1-2-periode-in-bruch'),
                     ('Zahlen ordnen', TS + '#ordnen'),
                     ('Runden', TS + '#runden'),
                     ('Betrag und Abstand', TS + '#betrag'),
                     ('Mengen aufzählen und beschreiben', TS + '#clip-g1-2-mengen-schreibweisen'),
                     ('Intervalle', TS + '#typen'),
                     ('Mengen verknüpfen', TS + '#clip-g1-2-mengen-verknuepfen'),
                     ('Rechnen mit Vorzeichen', TS + '#vorzeichen'),
                     ('Reihenfolge der Operationen', HI + '#hierarchie'),
                     ('Rechnen mit Brüchen', TS + '#brueche')],
             kurz=['Zahlen darstellen, einordnen, vergleichen', 'Mengen und Intervalle', 'Grundoperationen'],
             anwendung='Hier sind die drei Kompetenzen gemischt. Entscheide selbst, was gefragt ist.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[75, 40, 58], vertiefung=[20, 10, 15], zusatz=[0, 0, 10], anwendung=55)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '1.2-1'): 46, ('kern', '1.2-2'): 25, ('kern', '1.2-3'): 31,
          ('vertiefung', '1.2-1'): 9, ('vertiefung', '1.2-2'): 3, ('vertiefung', '1.2-3'): 4,
          ('zusatz', '1.2-3'): 2, ('anwendung', ''): 16}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Hilfen für den Selbsttest: Sie rechnen das Resultat aus dem Auftrag und geben es als Text zurück ──────────────────────────
F = Fraction


def kleinste(q=None, wurzel_aus=None, minus=False):
    """Kleinste Zahlenmenge: q rational, oder die Wurzel aus einer rationalen Zahl, sonst irrational."""
    if wurzel_aus is not None:
        r = F(wurzel_aus)
        z, n = isqrt(r.numerator), isqrt(r.denominator)
        q = F(z, n) if (z * z, n * n) == (r.numerator, r.denominator) else None
    if q is None:
        return r'\(\mathbb{R}\)'
    q = -F(q) if minus else F(q)
    return r'\(\mathbb{Q}\)' if q.denominator > 1 else r'\(\mathbb{N}\)' if q >= 0 else r'\(\mathbb{Z}\)'


def dezimal(z, n):
    """Bruch als Dezimalzahl mit Periodenstrich, durch schriftliches Dividieren."""
    vor, rest = divmod(z, n)
    ziffern, gesehen = '', {}
    while rest and rest not in gesehen:
        gesehen[rest] = len(ziffern)
        rest *= 10
        ziffern += str(rest // n)
        rest %= n
    if rest:
        i = gesehen[rest]
        return rf'\({vor}.{ziffern[:i]}\overline{{{ziffern[i:]}}}\)'
    return rf'\({vor}.{ziffern}\)' if ziffern else rf'\({vor}\)'


def aufzaehlen(elemente, weiter=False):
    elemente = list(elemente)
    if not elemente:
        return r'\(\{\,\}\)'
    return r'\(\{' + '; '.join(str(x) for x in (elemente if weiter else sorted(set(elemente)))) + (r'; \ldots' if weiter else '') + r'\}\)'


def intervall(a, b, links=True, rechts=True):
    """links, rechts: Gehört die Grenze dazu?"""
    return rf"\(\left{'[' if links else ']'}{a}; {b}\right{']' if rechts else '['}\)"


def muster(a, b, *weiter):
    """Beschreibende Form einer Folge mit festem Schritt, das erste Glied gehört zu n = 0."""
    if any(x != a + (b - a) * (k + 2) for k, x in enumerate(weiter)):
        return 'kein fester Schritt'
    return rf'\(\{{{b - a}n {a:+d} \mid n \in \mathbb{{N}}\}}\)'.replace('+', '+ ')


def zeichen(gilt, element=True):
    """∈ oder ∉ für ein Element, ⊂ oder ⊄ für eine Menge."""
    return (r'\(\in\)' if gilt else r'\(\notin\)') if element else (r'\(\subset\)' if gilt else r'\(\not\subset\)')


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def gerade(alt, von, bis, reihen, einheit=28, text=1, fein=None):
    """Je Reihe eine Zahlengerade: (Name, Stücke). Ein Stück ist (links, rechts, Klammern) mit Klammern wie in der Schreibweise, zum
    Beispiel ']['; None heisst kein Ende. Eine einzelne Zahl ist ein Punkt."""
    rand, zeile, oben = 18, 60, 36 if any(n for n, _ in reihen) else 18
    X = lambda v: rand + (v - von) * einheit
    teile = []
    for i, (titel, stuecke) in enumerate(reihen):
        y = oben + i * zeile
        teile.append(strecke(X(von) - 10, y, X(bis) + 14, y, SCHWARZ, 1.3, pfeil=True))
        for k in range(round((bis - von) / (fein or text)) + 1):
            v = von + k * (fein or text)
            gross = abs(v / text - round(v / text)) < 1e-9
            h = 6 if gross else 3.5
            teile.append(strecke(X(v), y - h, X(v), y + h, SCHWARZ if gross else GRAU, 1.2))
            if gross:
                teile.append(schrift(X(v) - (3 if v < 0 else 0), y + 23, zahl(v), SCHWARZ, 13))
        for s in stuecke:
            if not isinstance(s, tuple):
                teile.append(kreis(X(s), y, 5, ORANGE, 1, ORANGE))
                continue
            a, b, kl = s
            teile.append(strecke(X(von) - 10 if a is None else X(a), y, X(bis) + 4 if b is None else X(b), y, BLAU, 4.5))
            for v, z in ((a, kl[0]), (b, kl[1])):
                if v is not None:
                    d = 6 if z == '[' else -6
                    teile.append(f'<path d="M{X(v) + d:.1f} {y - 11}H{X(v):.1f}V{y + 11}H{X(v) + d:.1f}" stroke="{ORANGE}" stroke-width="2.6" fill="none"/>')
        if titel:
            teile.append(name(X(von) - 8, y - 17, titel, SCHWARZ, 15, 'start'))
    return figur(alt, 2 * rand + (bis - von) * einheit + 4, oben + (len(reihen) - 1) * zeile + 30, *teile)


def mengenbild():
    """Vier verschachtelte Felder mit Zahlen; drei stehen im falschen Feld."""
    kasten = lambda x, y, b, h, f: vieleck([(x, y), (x + b, y), (x + b, y + h), (x, y + h)], BLAU, 1.6, f)
    wurzel = lambda x, y, r, vor='': schrift(x, y, f'{vor}√<tspan text-decoration="overline">{r}</tspan>', SCHWARZ, 15)

    def bruch(x, y, z, n, vor=''):
        return (schrift(x, y - 5, z, SCHWARZ, 14) + strecke(x - 10, y, x + 10, y, SCHWARZ, 1.2) + schrift(x, y + 14, n, SCHWARZ, 14)
                + (schrift(x - 18, y + 5, vor, SCHWARZ, 15) if vor else ''))
    feld = lambda x, y, s: schrift(x, y, s, BLAU, 18, 'start', 'font-weight="700"')
    return figur('Vier ineinanderliegende Felder. Im innersten Feld N stehen 0, 19 und Wurzel aus 169. Im Feld Z ausserhalb von N stehen −14, −1 und '
                 '−20 Achtel. Im Feld Q ausserhalb von Z stehen 4.7, −1 Neuntel und 34 Halbe. Im Feld R ausserhalb von Q stehen Wurzel aus 15, −π und '
                 'Wurzel aus 1.44.', 356, 236,
                 kasten(3, 3, 350, 230, '#fff'), kasten(12, 34, 262, 190, '#eef3fa'), kasten(21, 66, 176, 149, '#dce7f5'), kasten(30, 100, 92, 106, '#c6d8ee'),
                 feld(12, 25, 'ℝ'), feld(21, 57, 'ℚ'), feld(30, 90, 'ℤ'), feld(38, 122, 'ℕ'),
                 schrift(62, 146, '0', SCHWARZ, 15), schrift(96, 128, '19', SCHWARZ, 15), wurzel(76, 184, '169'),
                 schrift(158, 98, '−14', SCHWARZ, 15), schrift(150, 138, '−1', SCHWARZ, 15), bruch(166, 178, '20', '8', '−'),
                 schrift(236, 74, '4.7', SCHWARZ, 15), bruch(244, 122, '1', '9', '−'), bruch(234, 180, '34', '2'),
                 wurzel(312, 66, '15'), schrift(314, 126, '−π', SCHWARZ, 15), wurzel(312, 186, '1.44'))


def anteile():
    """Drei Rechtecke mit gefärbtem Teil: 8 von 25 Feldern, Dreieck in 5 mal 4, Rahmen 4 mal 4 um 3 mal 3."""
    e, teile = 20, []

    def feld(x0, b, h, titel):
        gitter = ''.join(f'M{x0 + i * e} 30v{h * e}' for i in range(b + 1)) + ''.join(f'M{x0} {30 + j * e}h{b * e}' for j in range(h + 1))
        return f'<path d="{gitter}" stroke="{GRAU}" stroke-width="1.1" fill="none"/>' + name(x0 + b * e / 2, 20, titel, SCHWARZ, 16)
    mass = lambda a, b, y: strecke((a + b) / 2, y, a, y, SCHWARZ, 1.1, pfeil=True) + strecke((a + b) / 2, y, b, y, SCHWARZ, 1.1, pfeil=True)
    eck = lambda x0, *p: vieleck([(x0 + x * e, 30 + y * e) for x, y in p], BLAU, 1.2, '#8fb0d8')
    for x, y in [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (3, 2), (4, 3), (0, 4)]:
        teile.append(eck(10, (x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    teile += [feld(10, 5, 5, 'A'), eck(130, (0, 4), (4, 4), (2, 0)), feld(130, 5, 4, 'B')]
    teile += [eck(250, (0, 0), (4, 0), (4, 4), (0, 4)), vieleck([(250 + 0.5 * e, 30 + 0.5 * e), (250 + 3.5 * e, 30 + 0.5 * e), (250 + 3.5 * e, 30 + 3.5 * e), (250 + 0.5 * e, 30 + 3.5 * e)], BLAU, 1.2, '#fff')]
    teile += [name(290, 20, 'C', SCHWARZ, 16), mass(250, 330, 124), schrift(290, 141, '4 cm', SCHWARZ, 13), schrift(290, 74, '3 cm', SCHWARZ, 13), mass(260, 320, 80)]
    return figur('Drei Figuren. A: Quadrat aus 5 mal 5 gleichen Feldern, 8 davon sind gefärbt. B: Rechteck aus 5 mal 4 gleichen Feldern, darin ein '
                 'gefärbtes Dreieck mit der Grundseite 4 Felder und der Höhe 4 Felder. C: Quadrat mit der Seite 4 cm, darin in der Mitte ein weisses '
                 'Quadrat mit der Seite 3 cm. Gefärbt ist der Rahmen.', 344, 148, *teile)


def tafel4():
    """Tafel mit vier leeren Feldern P, Q, R, S, bekannt ist nur die Gesamtzahl."""
    z = 'padding:5px 8px;border:1px solid var(--linie);text-align:center'
    zeile = lambda kopf, *felder: f'<tr><th scope="row" style="{z}">{kopf}</th>' + ''.join(f'<td style="{z}">{f}</td>' for f in felder) + '</tr>'
    kopf = ''.join(f'<th scope="col" style="{z}">{k}</th>' for k in ('', 'gesperrt', 'nicht gesperrt', 'Total'))
    return (f'<table style="border-collapse:collapse;margin:8px 0 12px;font-size:0.92em"><tr>{kopf}</tr>' + zeile('Betrug', r'\(P\)', r'\(Q\)', '')
            + zeile('echt', r'\(R\)', r'\(S\)', '') + zeile('Total', '', '', r'\(20\,000\)') + '</table>')


HILFEN = dict(kleinste=kleinste, dezimal=dezimal, aufzaehlen=aufzaehlen, muster=muster, intervall=intervall, zeichen=zeichen,
              gerade=gerade, F=F, eval_produkt=lambda n: float(prod(1 - F(1, k) for k in range(2, n + 1))))

ZEICHNEN = [gerade('Zahlengerade von −5 bis 5, markiert von −3.5 bis 1. Beide Klammern öffnen sich nach rechts.', -5, 5, [('', [(-3.5, 1, '[[')])], fein=0.5),
            gerade('Zahlengerade von −5 bis 5, markiert ab −1.5 bis über den rechten Rand hinaus. Die Klammer bei −1.5 öffnet sich nach rechts.', -5, 5, [('', [(-1.5, None, '[ ')])], fein=0.5),
            gerade('Zahlengerade von −5 bis 5 mit fünf einzelnen Punkten bei −2, −1, 0, 1 und 2.', -5, 5, [('', [-2, -1, 0, 1, 2])], fein=0.5)]

AUFGABEN = [

 # ══ 1.2-1 Zahlen darstellen, einordnen, vergleichen: Kern (13 Aufgaben, 46 Teile) ═════════════════
 dict(id='k1', kompetenz='1.2-1', stufe='kern', titel='Zuordnen: Die kleinste Menge', rechner=False, lernen='p1',
  auftrag='In welcher kleinsten Zahlenmenge liegt die Zahl? Entscheide ohne Rechner.',
  auswahl=[r'\(\mathbb{N}\)', r'\(\mathbb{Z}\)', r'\(\mathbb{Q}\)', r'\(\mathbb{R}\)'], teile=[
  t(r'\(\frac{51}{17}\)', r'\(\mathbb{N}\)', r'Zuerst kürzen: \(\frac{51}{17} = 3\). Es zählt der Wert, nicht die Schreibweise.', 'kleinste(F(51, 17))'),
  t(r'\(-\sqrt{144}\)', r'\(\mathbb{Z}\)', r'\(144\) ist eine Quadratzahl: \(-\sqrt{144} = -12\). Das ist eine negative ganze Zahl.', 'kleinste(wurzel_aus=144, minus=True)'),
  t(r'\(0.3131\)', r'\(\mathbb{Q}\)', r'Die Dezimalzahl bricht ab, sie ist ein Bruch: \(0.3131 = \frac{3131}{10\,000}\).', 'kleinste(F(3131, 10000))'),
  t(r'\(\sqrt{18}\)', r'\(\mathbb{R}\)', r'\(18\) ist keine Quadratzahl, denn \(4^2 = 16\) und \(5^2 = 25\). Die Wurzel ist irrational.', 'kleinste(wurzel_aus=18)'),
 ]),

 dict(id='k2', kompetenz='1.2-1', stufe='kern', titel='Im falschen Feld', rechner=False, lernen='p1', bild=mengenbild(), terme=False,
  auftrag='Jede Zahl sollte im Feld ihrer kleinsten Zahlenmenge stehen. In drei Feldern stimmt je eine Zahl nicht. Welche ist es, und in welches Feld gehört sie?', teile=[
  t(r'Feld \(\mathbb{Z}\)', r'\(-\frac{20}{8}\) gehört ins Feld \(\mathbb{Q}\).', r'\(-\frac{20}{8} = -\frac{5}{2} = -2.5\) ist keine ganze Zahl, aber ein Bruch.', '(-20/8, None, kleinste(F(-20, 8)) == kleinste(F(1, 2)))'),
  t(r'Feld \(\mathbb{Q}\)', r'\(\frac{34}{2}\) gehört ins Feld \(\mathbb{N}\).', r'\(\frac{34}{2} = 17\) ist eine natürliche Zahl. Der Bruch geht auf.', '(34/2, None, kleinste(F(34, 2)) == kleinste(1))'),
  t(r'Feld \(\mathbb{R}\)', r'\(\sqrt{1.44}\) gehört ins Feld \(\mathbb{Q}\).', r'\(1.2^2 = 1.44\), also ist \(\sqrt{1.44} = 1.2 = \frac{6}{5}\) ein Bruch und nicht irrational.', "(1.44**0.5, None, kleinste(wurzel_aus='1.44') == kleinste(F(1, 2)))"),
 ]),

 dict(id='k3', kompetenz='1.2-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t('Die Differenz von zwei natürlichen Zahlen ist immer eine natürliche Zahl.', 'Falsch', r'Gegenbeispiel: \(6 - 13 = -7\) ist keine natürliche Zahl. Darum braucht es die ganzen Zahlen.', '6 - 13 >= 0'),
  t(r'Ist \(n\) eine natürliche Zahl und \(\sqrt{n}\) rational, so ist \(n\) eine Quadratzahl.', 'Richtig',
    r'Die Wurzel aus einer natürlichen Zahl ist entweder eine natürliche Zahl oder irrational. Rational ist sie also nur bei \(0; 1; 4; 9; 16; \ldots\)', "all((kleinste(wurzel_aus=n) != kleinste(wurzel_aus=2)) == (n in [k*k for k in range(40)]) for n in range(1000))"),
  t('Eine Dezimalzahl, die nie abbricht, ist irrational.', 'Falsch', r'Sie kann periodisch sein, zum Beispiel \(0.\overline{5} = \frac{5}{9}\). Irrational ist sie nur, wenn sie weder abbricht noch periodisch wird.', "'overline' not in dezimal(5, 9)"),
  t('Das Produkt von zwei irrationalen Zahlen ist immer irrational.', 'Falsch', r'Gegenbeispiel: \(\sqrt{7}\) ist irrational, aber \(\sqrt{7} \cdot \sqrt{7} = 7\) ist eine natürliche Zahl.', 'not gleich(sqrt(7)*sqrt(7), 7)'),
 ]),

 dict(id='k4', kompetenz='1.2-1', stufe='kern', titel='Drei Schreibweisen', rechner=False, lernen='p2',
  auftrag='Gib die beiden fehlenden Schreibweisen an: gekürzter Bruch, Dezimalzahl, Prozent. Rechne ohne Rechner.', teile=[
  t(r'\(\frac{9}{25}\)', r'\(0.36\) und \(36\,\%\)', r'Auf Hundertstel erweitern: \(\frac{9}{25} = \frac{36}{100} = 0.36 = 36\,\%\)', '(9/25, 9/25)'),
  t(r'\(0.65\)', r'\(\frac{13}{20}\) und \(65\,\%\)', r'Zwei Dezimalen sind Hundertstel: \(0.65 = \frac{65}{100} = \frac{13}{20}\), gekürzt mit \(5\). Hundertstel sind Prozent: \(65\,\%\).', '(0.65, 0.65)'),
  t(r'\(22.5\,\%\)', r'\(\frac{9}{40}\) und \(0.225\)', r'Prozent heisst Hundertstel: \(22.5\,\% = \frac{22.5}{100} = 0.225\). Drei Dezimalen sind Tausendstel: \(\frac{225}{1000} = \frac{9}{40}\)', '(0.225, 0.225)'),
  t(r'\(0.6\,\%\)', r'\(\frac{3}{500}\) und \(0.006\)', r'\(0.6\,\% = \frac{0.6}{100} = \frac{6}{1000} = 0.006\). Kürzen mit \(2\) gibt \(\frac{3}{500}\).', '(0.6/100, 0.6/100)'),
 ]),

 dict(id='k5', kompetenz='1.2-1', stufe='kern', titel='Gefärbter Teil', rechner=False, lernen='p2', bild=anteile(),
  auftrag=r'Welcher Anteil der ganzen Figur ist gefärbt? Gib ihn als gekürzten Bruch und in Prozent an. Figur C besteht aus zwei Quadraten mit den Seiten \(4\text{ cm}\) und \(3\text{ cm}\).', teile=[
  t('Figur A', r'\(\frac{8}{25}\), das sind \(32\,\%\)', r'\(8\) von \(25\) Feldern: \(\frac{8}{25} = \frac{32}{100} = 32\,\%\)', '(8/25, 8/25)'),
  t('Figur B', r'\(\frac{2}{5}\), das sind \(40\,\%\)', r'Dreieck in Feldern: \(\frac{4 \cdot 4}{2} = 8\). Das ganze Rechteck hat \(5 \cdot 4 = 20\) Felder.\[ \frac{8}{20} = \frac{2}{5} = 40\,\% \]', '(4*4/2/20, 4*4/2/20)'),
  t('Figur C', r'\(\frac{7}{16}\), das sind \(43.75\,\%\)', r'Der Rahmen ist das grosse Quadrat ohne das kleine. Flächen in Quadratzentimetern: \(4^2 - 3^2 = 16 - 9 = 7\). Das ganze Quadrat hat \(16\).\[ \frac{7}{16} = 7 : 16 = 0.4375 = 43.75\,\% \]', '((16 - 9)/16, (16 - 9)/16)'),
 ]),

 dict(id='k6', kompetenz='1.2-1', stufe='kern', titel='Prozent vom Richtigen', rechner=False, lernen='p3', terme=False,
  auftrag='Berechne ohne Rechner.', teile=[
  t(r'Wie viel sind \(15\,\%\) von CHF \(240\)?', r'CHF \(36\)', r'«Von» heisst mal: \(0.15 \cdot 240 = 36\). Im Kopf: \(10\,\%\) sind \(24\), die Hälfte davon sind \(12\), zusammen \(24 + 12 = 36\).', '0.15*240'),
  t(r'Ein Abo kostete bisher CHF \(80\), neu kostet es CHF \(92\). Um wie viel Prozent ist es teurer geworden?', r'\(15\,\%\)', r'Der Unterschied ist \(92 - 80 = 12\). Verglichen wird mit dem alten Preis: \(\frac{12}{80} = \frac{3}{20} = \frac{15}{100} = 15\,\%\)', '(92 - 80)/80'),
  t(r'\(42\) Personen sind \(35\,\%\) einer Abteilung. Wie viele Personen arbeiten dort?', r'\(120\) Personen',
    r'Gesucht ist das Ganze. \(35\,\%\) sind \(42\), also sind \(5\,\%\) der siebte Teil davon: \(42 : 7 = 6\). Das Ganze ist zwanzigmal so viel:\[ 20 \cdot 6 = 120 \]Oder in einem Schritt: \(42 : 0.35 = 120\)', '42/0.35'),
  t(r'Ein Preis steigt um \(5\,\%\) und beträgt danach CHF \(63\). Wie hoch war er vorher?', r'CHF \(60\)',
    r'Der neue Preis ist das \(1.05\)-Fache des alten. Zurück wird dividiert: \(63 : 1.05 = 6300 : 105 = 60\).<br>Falsch wäre, \(5\,\%\) von \(63\) abzuziehen: Die \(5\,\%\) beziehen sich auf den alten Preis.', '63/1.05'),
  t(r'Ein Preis steigt zuerst um \(20\,\%\) und sinkt dann um \(20\,\%\). Um wie viel Prozent liegt er am Schluss unter dem Anfang?', r'\(4\,\%\)',
    r'Die beiden Änderungen beziehen sich auf verschiedene Beträge. Mit Faktoren: \(1.2 \cdot 0.8 = 0.96 = 96\,\%\). Es fehlen \(4\,\%\).', '1 - 1.2*0.8'),
 ]),

 dict(id='k7', kompetenz='1.2-1', stufe='kern', titel='Gesperrt und trotzdem echt', rechner=True, lernen='p4', bild=tafel4(), lang=True,
  auftrag=r'Ein Filter kontrolliert \(20\,000\) Mails. \(2.5\,\%\) davon sind Betrugsversuche. Der Filter sperrt \(90\,\%\) der Betrugsversuche, irrtümlich aber auch \(4\,\%\) der echten Mails.', teile=[
  t(r'Welche Zahlen gehören in die Felder \(P\), \(Q\), \(R\) und \(S\)?', r'\(P = 450\), \(Q = 50\), \(R = 780\), \(S = 18\,720\)',
    r'Betrugsversuche: \(0.025 \cdot 20\,000 = 500\). Echt sind \(20\,000 - 500 = 19\,500\).<br>Die \(90\,\%\) beziehen sich auf die Betrugsversuche: \(P = 0.9 \cdot 500 = 450\) und \(Q = 500 - 450 = 50\).<br>Die \(4\,\%\) beziehen sich auf die echten Mails: \(R = 0.04 \cdot 19\,500 = 780\) und \(S = 19\,500 - 780 = 18\,720\).',
    '(0.9*0.025*20000, 0.1*0.025*20000, 0.04*0.975*20000, 0.96*0.975*20000)', terme=False),
  t('Wie viel Prozent der gesperrten Mails sind echt? Runde auf eine Dezimale.', r'\(63.4\,\%\)',
    r'Das Ganze sind jetzt nur die gesperrten Mails: \(450 + 780 = 1230\). Es sind so viele echte darunter, weil es insgesamt viel mehr echte als betrügerische gibt.\[ \frac{780}{1230} \approx 0.634 = 63.4\,\% \][[780÷1230|0.6341463415]]', '0.04*0.975/(0.04*0.975 + 0.9*0.025)'),
  t('Wie viel Prozent der nicht gesperrten Mails sind Betrugsversuche? Runde auf zwei Dezimalen.', r'\(0.27\,\%\)',
    r'Nicht gesperrt sind \(50 + 18\,720 = 18\,770\) Mails.\[ \frac{50}{18\,770} \approx 0.0027 = 0.27\,\% \][[50÷18770|0.002663825253]]', '0.1*0.025/(0.1*0.025 + 0.96*0.975)'),
 ]),

 dict(id='k8', kompetenz='1.2-1', stufe='kern', titel='Bruch durchdividieren', rechner=False, lernen='p5',
  auftrag='Entscheide zuerst am Nenner, ob die Dezimalzahl abbricht. Schreib sie dann auf, eine Periode mit dem Strich. Rechne ohne Rechner.', teile=[
  t(r'\(\frac{14}{9}\)', r'\(1.\overline{5}\)', r'\(9 = 3 \cdot 3\) enthält den Primfaktor \(3\), die Dezimalzahl ist periodisch. \(14 : 9\) gibt \(1\) Rest \(5\). Von da an bleibt immer der Rest \(5\), darum kommt immer die Ziffer \(5\).', 'dezimal(14, 9)'),
  t(r'\(\frac{33}{60}\)', r'\(0.55\)', r'Zuerst kürzen: \(\frac{33}{60} = \frac{11}{20}\). Der Primfaktor \(3\) fällt weg. Der gekürzte Nenner \(20 = 2 \cdot 2 \cdot 5\) hat nur die Primfaktoren \(2\) und \(5\), die Dezimalzahl bricht ab: \(\frac{11}{20} = \frac{55}{100} = 0.55\)', 'dezimal(33, 60)'),
  t(r'\(\frac{13}{11}\)', r'\(1.\overline{18}\)', r'\(11\) ist eine Primzahl, die Dezimalzahl ist periodisch. Schriftlich: \(13 : 11\) gibt \(1\) Rest \(2\), dann \(20 : 11\) gibt \(1\) Rest \(9\), dann \(90 : 11\) gibt \(8\) Rest \(2\). Der Rest \(2\) war schon da, ab hier wiederholt sich \(18\).', 'dezimal(13, 11)'),
  t(r'\(\frac{5}{22}\)', r'\(0.2\overline{27}\)', r'\(22 = 2 \cdot 11\), also periodisch. Schriftlich: \(50 : 22\) gibt \(2\) Rest \(6\), dann \(60 : 22\) gibt \(2\) Rest \(16\), dann \(160 : 22\) gibt \(7\) Rest \(6\). Der Rest \(6\) wiederholt sich, die erste \(2\) gehört nicht zur Periode.', 'dezimal(5, 22)'),
 ]),

 dict(id='k9', kompetenz='1.2-1', stufe='kern', titel='Zurück zum Bruch', rechner=False, lernen='p5',
  auftrag='Schreib als gekürzten Bruch. Rechne ohne Rechner.', teile=[
  t(r'\(0.\overline{8}\)', r'\(\frac{8}{9}\)', r'Mit \(z = 0.\overline{8}\) ist \(10z = 8.\overline{8}\). Subtrahieren, dann fällt die Periode weg:\[ 10z - z = 8 \]\[ 9z = 8 \]\[ z = \frac{8}{9} \]', '8/9', werte=dict(z='8/9')),
  t(r'\(0.\overline{45}\)', r'\(\frac{5}{11}\)', r'Die Periode hat zwei Stellen, darum mal \(100\). Mit \(z = 0.\overline{45}\):\[ 100z - z = 45 \]\[ 99z = 45 \]\[ z = \frac{45}{99} = \frac{5}{11} \]', '45/99', werte=dict(z='45/99')),
  t(r'\(0.5\overline{6}\)', r'\(\frac{17}{30}\)', r'Vor der Periode steht noch eine Ziffer. Darum zweimal multiplizieren, damit hinter dem Punkt beide Male dasselbe steht. Mit \(z = 0.5\overline{6}\):\[ 100z = 56.\overline{6} \]\[ 10z = 5.\overline{6} \]\[ 100z - 10z = 51 \]\[ z = \frac{51}{90} = \frac{17}{30} \]', '0.5 + 6/90', werte=dict(z='0.5 + 6/90')),
 ]),

 dict(id='k10', kompetenz='1.2-1', stufe='kern', titel='Von klein nach gross', rechner=False, lernen='p6',
  auftrag='Ordne die Zahlen, die kleinste zuerst. Rechne ohne Rechner.', teile=[
  t(r'\(0.6\), \(\frac{5}{9}\), \(0.5\overline{6}\), \(57\,\%\)', r'\(\frac{5}{9}\), \(0.5\overline{6}\), \(57\,\%\), \(0.6\)', r'Alle als Dezimalzahl mit drei Stellen: \(\frac{5}{9} = 0.\overline{5} \approx 0.556\), \(0.5\overline{6} \approx 0.567\), \(57\,\% = 0.570\) und \(0.6 = 0.600\).', '(5/9, 0.5 + 6/90, 0.57, 0.6)'),
  t(r'\(-1.3\), \(-\frac{4}{3}\), \(-1.\overline{32}\), \(-1.32\)', r'\(-\frac{4}{3}\), \(-1.\overline{32}\), \(-1.32\), \(-1.3\)',
    r'Beträge vergleichen: \(1.3 \lt 1.32 \lt 1.\overline{32} \lt 1.\overline{3} = \frac{4}{3}\). Bei negativen Zahlen dreht sich die Reihenfolge um: Der grösste Betrag gehört zur kleinsten Zahl.', '(-4/3, -(1 + 32/99), -1.32, -1.3)'),
  t(r'\(\frac{5}{14}\), \(\frac{1}{3}\), \(\frac{6}{17}\)', r'\(\frac{1}{3}\), \(\frac{6}{17}\), \(\frac{5}{14}\)',
    r'Je zwei Brüche auf denselben Nenner bringen und die Zähler vergleichen:\[ \frac{1}{3} = \frac{17}{51} \lt \frac{18}{51} = \frac{6}{17} \]\[ \frac{6}{17} = \frac{84}{238} \lt \frac{85}{238} = \frac{5}{14} \]', '(1/3, 6/17, 5/14)'),
  t(r'\(\frac{10}{3}\), \(\sqrt{11}\), \(3.31\), \(-3.4\)', r'\(-3.4\), \(3.31\), \(\sqrt{11}\), \(\frac{10}{3}\)',
    r'Die negative Zahl ist die kleinste. Positive Zahlen darf man über ihre Quadrate vergleichen:\[ 3.31^2 = 10.9561 \lt 11 \]\[ \left(\frac{10}{3}\right)^2 = \frac{100}{9} = 11.\overline{1} \gt 11 \]Also liegt \(\sqrt{11}\) zwischen \(3.31\) und \(\frac{10}{3}\).', '(-3.4, 3.31, sqrt(11), 10/3)'),
 ]),

 dict(id='k11', kompetenz='1.2-1', stufe='kern', titel='Genau genug', rechner=False, lernen='p7', terme=False,
  auftrag='Runde.', teile=[
  t(r'\(3.9962\) auf zwei Dezimalen', r'\(4.00\)', r'Die dritte Dezimale ist \(6\), also aufrunden: Aus \(3.99\) wird \(4.00\). Die Nullen bleiben stehen, sie zeigen die Genauigkeit.', 'round(3.9962, 2)'),
  t(r'\(-6.0451\) auf eine Dezimale', r'\(-6.0\)', r'Es entscheidet nur die zweite Dezimale, die \(4\): abrunden. Wer zuerst auf \(-6.05\) und dann auf \(-6.1\) rundet, macht einen Fehler.', 'round(-6.0451, 1)'),
  t(r'\(48\,371\) auf drei signifikante Stellen', r'\(48\,400\)', r'Die ersten drei Ziffern \(4\), \(8\) und \(3\) zählen. Danach steht \(7\), also wird aus \(483\) Hundertern \(484\) Hunderter.', 'round(48371, -2)'),
 ]),

 dict(id='k12', kompetenz='1.2-1', stufe='kern', titel='Betragsstriche', rechner=False, lernen='p8',
  auftrag='Berechne ohne Rechner.', teile=[
  t(r'\(\left|-7\right| - 2 \cdot \left|-6\right|\)', r'\(-5\)', r'\(7 - 2 \cdot 6 = 7 - 12 = -5\). Ein einzelner Betrag ist nie negativ, eine Differenz von Beträgen kann es sein.', 'abs(-7) - 2*abs(-6)'),
  t(r'\(-\left|-4.5\right| \cdot |2 - 8|\)', r'\(-27\)', r'Die Beträge sind \(\left|-4.5\right| = 4.5\) und \(\left|-6\right| = 6\). Das Minus vor dem ersten Betrag bleibt: \(-4.5 \cdot 6 = -27\)', '-abs(-4.5)*abs(2 - 8)'),
  t(r'\(\left|4 \cdot \left|-2\right| - 11\right|\)', r'\(3\)', r'Betragsstriche wirken wie eine Klammer. Von innen nach aussen:\[ 4 \cdot \left|-2\right| = 4 \cdot 2 = 8 \]\[ |8 - 11| = \left|-3\right| = 3 \]', 'abs(4*abs(-2) - 11)'),
 ]),

 dict(id='k13', kompetenz='1.2-1', stufe='kern', titel='Wie weit auseinander?', rechner=False, lernen='p8', terme=False,
  auftrag='Es geht um Abstände auf der Zahlengeraden. Rechne ohne Rechner.', teile=[
  t(r'Wie gross ist der Abstand von \(-6\) und \(11\)?', r'\(17\)', r'Der Abstand ist der Betrag der Differenz: \(\left|-6 - 11\right| = \left|-17\right| = 17\). In der anderen Reihenfolge kommt dasselbe heraus: \(|11 - (-6)| = 17\).', 'abs(-6 - 11)'),
  t(r'Wie gross ist der Abstand von \(-2.4\) und \(-9\)?', r'\(6.6\)', r'\(\left|-2.4 - (-9)\right| = \left|-2.4 + 9\right| = 6.6\)', 'abs(-2.4 + 9)'),
  t(r'Welche zwei Zahlen haben von \(-4\) den Abstand \(9\)?', r'\(-13\) und \(5\)', r'Von \(-4\) aus neun Schritte nach links und neun nach rechts: \(-4 - 9 = -13\) und \(-4 + 9 = 5\).', '(-4 - 9, -4 + 9)'),
 ]),

 # ══ 1.2-2 Mengen und Intervalle: Kern (7 Aufgaben, 25 Teile) ══════════════════════════════════════
 dict(id='k14', kompetenz='1.2-2', stufe='kern', titel='Zuordnen: Das passende Zeichen', rechner=False, lernen='p9',
  auftrag=r'Welches Zeichen gehört in die Lücke? Steht links eine Zahl, wähle \(\in\) (ist Element) oder \(\notin\) (ist nicht Element). Steht links eine Menge, wähle \(\subset\) (ist Teilmenge) oder \(\not\subset\) (ist nicht Teilmenge).',
  auswahl=[r'\(\in\)', r'\(\notin\)', r'\(\subset\)', r'\(\not\subset\)'], teile=[
  t(r'\(-7 \;\square\; \mathbb{N}\)', r'\(\notin\)', r'\(-7\) ist eine Zahl, also geht es um \(\in\) oder \(\notin\). Negative Zahlen sind nicht natürlich.', 'zeichen(-7 >= 0)'),
  t(r'\(\sqrt{196} \;\square\; \mathbb{Z}\)', r'\(\in\)', r'\(\sqrt{196} = 14\). Jede natürliche Zahl ist auch eine ganze Zahl.', 'zeichen(sqrt(196) == round(sqrt(196)))'),
  t(r'\(\{-1; 0.5; 2\} \;\square\; \mathbb{Z}\)', r'\(\not\subset\)', r'Links steht eine Menge. Ihr Element \(0.5\) ist keine ganze Zahl, also ist sie keine Teilmenge.', 'zeichen(all(x == round(x) for x in (-1, 0.5, 2)), False)'),
  t(r'\(\{4; 5\} \;\square\; \left[4; 5\right]\)', r'\(\subset\)', r'Beide Grenzen gehören zum Intervall. Es enthält \(4\) und \(5\) und dazu alle reellen Zahlen dazwischen.', 'zeichen(all(4 <= x <= 5 for x in (4, 5)), False)'),
  t(r'\(3 \;\square\; \left]3; 8\right]\)', r'\(\notin\)', r'Die Klammer bei \(3\) öffnet sich vom Intervall weg. Die Grenze \(3\) gehört nicht dazu.', 'zeichen(3 < 3 <= 8)'),
 ]),

 dict(id='k15', kompetenz='1.2-2', stufe='kern', titel='Grenzen lesen', rechner=False, lernen='p10',
  auftrag=r'Schreib die Menge aller dieser reellen Zahlen als Intervall oder mit \(\setminus\).', teile=[
  t(r'\(-7 \leq x \lt 2\)', r'\(\left[-7; 2\right[\)', r'\(x\) darf gleich \(-7\) sein, diese Grenze gehört dazu. \(x\) muss kleiner als \(2\) sein, diese Grenze gehört nicht dazu.', "bereich('-7 <= x < 2')", werte=dict(x='0')),
  t(r'\(x\) ist mindestens \(1.5\)', r'\(\left[1.5; +\infty\right[\)', r'«Mindestens» schliesst die Grenze ein: \(x \geq 1.5\). Nach oben gibt es kein Ende. Bei \(+\infty\) und \(-\infty\) öffnet sich die Klammer immer nach aussen.', "bereich('x >= 1.5')", werte=dict(x='2')),
  t(r'\(x\) darf jede reelle Zahl ausser \(-3\) sein.', r'\(\mathbb{R} \setminus \{-3\}\)', r'Aus \(\mathbb{R}\) wird eine einzige Zahl weggenommen. Mit Intervallen bräuchte es zwei Stücke: \(\left]-\infty; -3\right[ \cup \left]-3; +\infty\right[\)', "bereich('x != -3')"),
  t(r'Der Abstand von \(x\) zu \(0\) ist kleiner als \(6\).', r'\(\left]-6; 6\right[\)', r'Die Zahlen liegen links und rechts der Null, weniger als \(6\) weit weg. Es gilt also \(-6 \lt x \lt 6\). Kürzer geschrieben ist das \(|x| \lt 6\).', "bereich('abs(x) < 6')", werte=dict(x='1')),
 ]),

 dict(id='k16', kompetenz='1.2-2', stufe='kern', titel='Vom Bild zur Schreibweise', rechner=False, lernen='p10',
  bild=gerade('Zwei Zahlengeraden von −5 bis 5, fein geteilt in halbe Einheiten. A: markiert zwischen −4.5 und −2, beide Klammern öffnen sich nach rechts. '
              'B: markiert von 0.5 bis über den rechten Rand hinaus, die Klammer öffnet sich nach links.', -5, 5, [('A', [(-4.5, -2, '[[')]), ('B', [(0.5, None, '] ')])], fein=0.5),
  auftrag=r'Schreib die markierte Menge als Intervall und in der Form \(\{x \in \mathbb{R} \mid \ldots\}\).', teile=[
  t('Menge A', r'\(\left[-4.5; -2\right[\) und \(\{x \in \mathbb{R} \mid -4.5 \leq x \lt -2\}\)', r'Links öffnet sich die Klammer zum markierten Stück hin, \(-4.5\) gehört dazu. Rechts öffnet sie sich vom Stück weg, \(-2\) gehört nicht dazu.', "(bereich('-4.5 <= x < -2'), bereich('-4.5 <= x < -2'))"),
  t('Menge B', r'\(\left]0.5; +\infty\right[\) und \(\{x \in \mathbb{R} \mid x \gt 0.5\}\)', r'\(0.5\) gehört nicht dazu. Nach rechts gibt es kein Ende, darum genügt in der Menge eine einzige Bedingung.', "(bereich('x > 0.5'), bereich('x > 0.5'))"),
 ]),

 dict(id='k17', kompetenz='1.2-2', stufe='kern', titel='Auf der Zahlengeraden', rechner=False, lernen='p10', karo=50, lang=True,
  auftrag=r'Zeichne die Menge auf einer Zahlengeraden von \(-5\) bis \(5\).', teile=[
  t(r'\(\left[-3.5; 1\right[\)', ZEICHNEN[0], r'Auf der Zahlengeraden steht dieselbe Klammer wie in der Schreibweise. \(-3.5\) gehört dazu, \(1\) gehört nicht dazu.',
    "gerade('Zahlengerade von −5 bis 5, markiert von −3.5 bis 1. Beide Klammern öffnen sich nach rechts.', -5, 5, [('', [(-3.5, 1, '[[')])], fein=0.5)", platz=0),
  t(r'\(\{x \in \mathbb{R} \mid x \geq -1.5\}\)', ZEICHNEN[1], r'\(x\) darf auch gleich \(-1.5\) sein. Diese Grenze gehört dazu, die Klammer öffnet sich zum Stück hin. Nach rechts geht es ohne Ende weiter.',
    "gerade('Zahlengerade von −5 bis 5, markiert ab −1.5 bis über den rechten Rand hinaus. Die Klammer bei −1.5 öffnet sich nach rechts.', -5, 5, [('', [(-1.5, None, '[ ')])], fein=0.5)", platz=0),
  t(r'\(\{x \in \mathbb{Z} \mid -3 \lt x \leq 2\}\)', ZEICHNEN[2], r'Links vom Strich steht \(\mathbb{Z}\): Es sind nur ganze Zahlen, also einzelne Punkte und kein Intervall. \(-3\) gehört nicht dazu, \(2\) gehört dazu.',
    "gerade('Zahlengerade von −5 bis 5 mit fünf einzelnen Punkten bei −2, −1, 0, 1 und 2.', -5, 5, [('', [x for x in range(-5, 6) if -3 < x <= 2])], fein=0.5)", platz=0),
 ]),

 dict(id='k18', kompetenz='1.2-2', stufe='kern', titel='Alle Elemente aufschreiben', rechner=False, lernen='p9',
  auftrag=r'Zähle die Elemente auf. Bei unendlich vielen genügen die vier kleinsten und Pünktchen. In c) steht links vom Strich ein Term. Setze dort für \(n\) der Reihe nach \(1, 2, 3, \ldots\) ein, denn \(\mathbb{N}^*\) sind die natürlichen Zahlen ohne \(0\).', teile=[
  t(r'\(\{n \in \mathbb{N} \mid 3n \leq 20\}\)', r'\(\{0; 1; 2; 3; 4; 5; 6\}\)', r'\(3 \cdot 6 = 18 \leq 20\), aber \(3 \cdot 7 = 21 \gt 20\). Die \(0\) gehört zu \(\mathbb{N}\).', 'aufzaehlen(n for n in range(50) if 3*n <= 20)'),
  t(r'Alle ganzen Zahlen im Intervall \(\left[-1.5; 3\right[\)', r'\(\{-1; 0; 1; 2\}\)', r'Die kleinste ganze Zahl ab \(-1.5\) ist \(-1\). Die Grenze \(3\) gehört nicht zum Intervall.', 'aufzaehlen(x for x in range(-20, 20) if -1.5 <= x < 3)'),
  t(r'\(\{3n - 1 \mid n \in \mathbb{N}^*\}\)', r'\(\{2; 5; 8; 11; \ldots\}\)', r'Der Reihe nach \(n = 1\), \(n = 2\), \(n = 3\), \(n = 4\) einsetzen: \(3 \cdot 1 - 1 = 2\), \(3 \cdot 2 - 1 = 5\) und so weiter. Es geht immer um \(3\) weiter.', 'aufzaehlen([3*n - 1 for n in range(1, 5)], True)'),
 ]),

 dict(id='k19', kompetenz='1.2-2', stufe='kern', titel='Zwei Mengen verbinden', rechner=False, lernen='p11',
  auftrag=r'Gegeben sind \(A = \{-4; -1; 0; 3; 7\}\) und \(B = \{-2; 0; 3; 5\}\). Zähle die Elemente auf.', teile=[
  t(r'\(A \cap B\)', r'\(\{0; 3\}\)', 'Der Schnitt (auch Durchschnitt) enthält, was in beiden Mengen steht.', 'aufzaehlen({-4, -1, 0, 3, 7} & {-2, 0, 3, 5})'),
  t(r'\(A \cup B\)', r'\(\{-4; -2; -1; 0; 3; 5; 7\}\)', 'Die Vereinigung enthält, was in mindestens einer der beiden Mengen steht. Jedes Element schreibt man nur einmal.', 'aufzaehlen({-4, -1, 0, 3, 7} | {-2, 0, 3, 5})'),
  t(r'\(A \setminus B\)', r'\(\{-4; -1; 7\}\)', r'Die Differenz enthält, was in \(A\) steht, aber nicht in \(B\). Aus \(A\) fallen \(0\) und \(3\) weg.', 'aufzaehlen({-4, -1, 0, 3, 7} - {-2, 0, 3, 5})'),
  t(r'\((B \setminus A) \cup \{-1; 0\}\)', r'\(\{-2; -1; 0; 5\}\)', r'Zuerst die Klammer: In \(B\), aber nicht in \(A\) stehen \(-2\) und \(5\). Dazu kommen \(-1\) und \(0\).', 'aufzaehlen(({-2, 0, 3, 5} - {-4, -1, 0, 3, 7}) | {-1, 0})'),
 ]),

 dict(id='k20', kompetenz='1.2-2', stufe='kern', titel='Zwei Stücke der Zahlengeraden', rechner=False, lernen='p11',
  bild=gerade('Zwei Zahlengeraden von −4 bis 7. M: markiert von −3 bis 4, beide Klammern öffnen sich nach rechts. N: markiert von 1 bis 6, beide Klammern öffnen sich nach links.',
              -4, 7, [('M', [(-3, 4, '[[')]), ('N', [(1, 6, ']]')])], 27),
  auftrag=r'Gegeben sind \(M = \left[-3; 4\right[\) und \(N = \left]1; 6\right]\). Schreib das Resultat als Intervall oder als leere Menge.', teile=[
  t(r'\(M \cap N\)', r'\(\left]1; 4\right[\)', r'In beiden Mengen liegen die Zahlen zwischen \(1\) und \(4\). Die Grenzen fallen beide weg: \(1\) gehört nicht zu \(N\) und \(4\) nicht zu \(M\).', "bereich('-3 <= x < 4 and 1 < x <= 6')"),
  t(r'\(M \cup N\)', r'\(\left[-3; 6\right]\)', r'Die beiden Stücke überlappen und bilden zusammen eines. Beide äusseren Grenzen gehören dazu: \(-3\) liegt in \(M\) und \(6\) in \(N\).', "bereich('-3 <= x < 4 or 1 < x <= 6')"),
  t(r'\(M \setminus N\)', r'\(\left[-3; 1\right]\)', r'Von \(M\) fällt weg, was zu \(N\) gehört, also alles rechts von \(1\). Die \(1\) selbst gehört nicht zu \(N\), darum bleibt sie in \(M \setminus N\).', "bereich('-3 <= x < 4 and not 1 < x <= 6')"),
  t(r'\(M \cap \left[4; 5\right]\)', r'\(\{\,\}\)', r'Gemeinsam sein könnte nur die \(4\). Sie gehört aber nicht zu \(M\), also gibt es kein gemeinsames Element.', 'aufzaehlen(x/10 for x in range(-100, 100) if -3 <= x/10 < 4 and 4 <= x/10 <= 5)'),
 ]),

 # ══ 1.2-3 Grundoperationen: Kern (8 Aufgaben, 31 Teile) ═══════════════════════════════════════════
 dict(id='k21', kompetenz='1.2-3', stufe='kern', titel='Plus und Minus', rechner=False, lernen='p12',
  auftrag='Berechne.', teile=[
  t(r'\(-17 + 9\)', r'\(-8\)', r'Von \(-17\) aus \(9\) nach rechts. Die Beträge subtrahieren, \(17 - 9 = 8\), das Vorzeichen kommt von der Zahl mit dem grösseren Betrag.', '-17 + 9'),
  t(r'\(-6 - 15\)', r'\(-21\)', r'Von \(-6\) aus \(15\) weiter nach links: \(-(6 + 15) = -21\). «Minus und minus gibt plus» gilt hier nicht.', '-6 - 15'),
  t(r'\(-2.5 - (-3.8)\)', r'\(1.3\)', r'Eine negative Zahl subtrahieren heisst ihren Betrag addieren: \(-2.5 + 3.8 = 1.3\)', '-2.5 + 3.8'),
  t(r'\(4 - 11 - (-3) + (-6)\)', r'\(-10\)', r'Zuerst die doppelten Zeichen auflösen, dann von links nach rechts:\[ 4 - 11 + 3 - 6 \]\[ = -7 + 3 - 6 \]\[ = -4 - 6 = -10 \]', '4 - 11 + 3 - 6'),
 ]),

 dict(id='k22', kompetenz='1.2-3', stufe='kern', titel='Mal und Geteilt', rechner=False, lernen='p12',
  auftrag='Berechne.', teile=[
  t(r'\((-0.4) \cdot (-15)\)', r'\(6\)', r'Gleiche Vorzeichen geben ein positives Produkt: \(0.4 \cdot 15 = 6\)', '0.4*15'),
  t(r'\((-2) \cdot 4 \cdot (-1) \cdot (-5)\)', r'\(-40\)', r'Drei negative Faktoren, eine ungerade Anzahl: Das Produkt ist negativ. Beträge: \(2 \cdot 4 \cdot 1 \cdot 5 = 40\)', '-2*4*-1*-5'),
  t(r'\(5.6 : (-0.7)\)', r'\(-8\)', r'Verschiedene Vorzeichen, also negativ. Beide Beträge mal \(10\), dann verschwinden die Dezimalen: \(5.6 : 0.7 = 56 : 7 = 8\)', '-5.6/0.7'),
 ]),

 dict(id='k23', kompetenz='1.2-3', stufe='kern', titel='Stimmt die Regel?', rechner=False, lernen='p12',
  auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Ist \(a\) eine negative Zahl, so ist \(-a\) positiv.', 'Richtig', r'\(-a\) ist die Gegenzahl von \(a\). Beispiel: Für \(a = -4\) ist \(-a = -(-4) = 4\).', 'all(-a > 0 for a in (-4, -0.1, -90))', werte=dict(a='-4')),
  t('Die Summe aus einer negativen und einer positiven Zahl ist negativ.', 'Falsch', r'Es kommt auf die Beträge an. Gegenbeispiel: \(-3 + 10 = 7\)', '-3 + 10 < 0'),
  t(r'\(\displaystyle \frac{-5}{6}\), \(\displaystyle \frac{5}{-6}\) und \(\displaystyle -\frac{5}{6}\) haben denselben Wert.', 'Richtig', r'In jeder Schreibweise steht genau ein Minuszeichen, der Wert ist also jedes Mal negativ. Der Betrag ist überall \(\frac{5}{6}\).', '-5/6 == 5/-6 == -(5/6)'),
  t(r'\(0 : 9\) und \(9 : 0\) geben beide \(0\).', 'Falsch', r'\(0 : 9 = 0\), denn \(0 \cdot 9 = 0\). Dagegen ist \(9 : 0\) nicht definiert: Keine Zahl mal \(0\) gibt \(9\).', "not undefiniert('9/0')"),
 ]),

 dict(id='k24', kompetenz='1.2-3', stufe='kern', titel='Der Reihe nach', rechner=False, lernen='p13',
  auftrag='Berechne.', teile=[
  t(r'\(6 - 4 \cdot (2 - 7)\)', r'\(26\)', r'Klammer vor Punkt vor Strich:\[ 6 - 4 \cdot (-5) \]\[ = 6 + 20 = 26 \]', '6 - 4*(2 - 7)'),
  t(r'\(-60 : 12 \cdot 5\)', r'\(-25\)', r'Mal und geteilt sind gleichrangig, gerechnet wird von links nach rechts. Zuerst \(-60 : 12 = -5\), dann \(-5 \cdot 5 = -25\).', '-60/12*5'),
  t(r'\(-7^2 + (-5)^2 \cdot 2\)', r'\(1\)', r'Potenz vor Vorzeichen: Ohne Klammer wird nur die \(7\) quadriert, also \(-7^2 = -49\). Mit Klammer ist \((-5)^2 = 25\).\[ -49 + 25 \cdot 2 = -49 + 50 = 1 \]', '-49 + 25*2'),
  t(r'\(10 - \left(3 - (4 - 9)\right)\)', r'\(2\)', r'Von innen nach aussen:\[ 10 - (3 - (-5)) \]\[ = 10 - 8 = 2 \]', '10 - (3 - (4 - 9))'),
  t(r'\(\displaystyle \frac{4 - 3 \cdot 6}{-5 + 3}\)', r'\(7\)', r'Der Bruchstrich wirkt wie eine Klammer. Zähler und Nenner zuerst für sich:\[ 4 - 3 \cdot 6 = 4 - 18 = -14 \]\[ -5 + 3 = -2 \]\[ \frac{-14}{-2} = 7 \]', '(4 - 18)/(-5 + 3)', terme=False),
 ]),

 dict(id='k25', kompetenz='1.2-3', stufe='kern', titel='Gleicher Wert, andere Zahlen', rechner=False, lernen='p14', terme=False,
  auftrag='Kürze vollständig oder ergänze die Lücke.', teile=[
  t(r'\(\displaystyle \frac{84}{132}\)', r'\(\frac{7}{11}\)', r'Schrittweise mit gemeinsamen Teilern: \(\frac{84}{132} = \frac{42}{66} = \frac{21}{33} = \frac{7}{11}\). In einem Schritt geht es mit dem grössten gemeinsamen Teiler \(12\).', '84/132'),
  t(r'\(\displaystyle \frac{-14 \cdot 9}{45 \cdot 21}\)', r'\(-\frac{2}{15}\)', r'Vor dem Ausmultiplizieren kürzen, das hält die Zahlen klein: einmal mit \(9\) (bei \(9\) und \(45\)) und einmal mit \(7\) (bei \(14\) und \(21\)).\[ \frac{-2 \cdot 1}{5 \cdot 3} = -\frac{2}{15} \]', '-14*9/(45*21)'),
  t(r'\(\displaystyle \frac{5}{12} = \frac{\square}{84}\)', r'\(35\)', r'\(84 : 12 = 7\), also wird mit \(7\) erweitert: \(5 \cdot 7 = 35\)', '5*84/12'),
 ]),

 dict(id='k26', kompetenz='1.2-3', stufe='kern', titel='Zwei oder drei Brüche', rechner=False, lernen='p14',
  auftrag='Berechne und kürze vollständig.', teile=[
  t(r'\(\displaystyle \frac{3}{10} + \frac{4}{15}\)', r'\(\frac{17}{30}\)', r'Der Hauptnenner von \(10\) und \(15\) ist \(30\):\[ \frac{9}{30} + \frac{8}{30} = \frac{17}{30} \]', '3/10 + 4/15'),
  t(r'\(\displaystyle \frac{5}{6} - \frac{9}{14}\)', r'\(\frac{4}{21}\)', r'\(6 = 2 \cdot 3\) und \(14 = 2 \cdot 7\), der Hauptnenner ist \(2 \cdot 3 \cdot 7 = 42\):\[ \frac{35}{42} - \frac{27}{42} = \frac{8}{42} = \frac{4}{21} \]', '5/6 - 9/14'),
  t(r'\(\displaystyle -\frac{3}{4} - \frac{5}{18} + 2\)', r'\(\frac{35}{36}\)', r'Der Hauptnenner von \(4\) und \(18\) ist \(36\). Auch die ganze Zahl wird ein Bruch: \(2 = \frac{72}{36}\).\[ \frac{-27 - 10 + 72}{36} = \frac{35}{36} \]', '-3/4 - 5/18 + 2'),
  t(r'\(\displaystyle -\frac{14}{15} \cdot \left(-\frac{25}{28}\right)\)', r'\(\frac{5}{6}\)', r'Zwei negative Faktoren, das Produkt ist positiv. Vor dem Multiplizieren kürzen, \(14\) mit \(28\) und \(25\) mit \(15\):\[ \frac{14 \cdot 25}{15 \cdot 28} = \frac{1 \cdot 5}{3 \cdot 2} = \frac{5}{6} \]', '14*25/(15*28)'),
  t(r'\(\displaystyle \frac{6}{7} : (-3)\)', r'\(-\frac{2}{7}\)', r'Dividieren heisst mit dem Kehrwert multiplizieren. Der Kehrwert von \(-3\) ist \(-\frac{1}{3}\):\[ -\frac{6 \cdot 1}{7 \cdot 3} = -\frac{2}{7} \]', '-6/7/3'),
 ]),

 dict(id='k27', kompetenz='1.2-3', stufe='kern', titel='Alles in einem Term', rechner=False, lernen='p13',
  auftrag='Berechne. Schreib das Resultat als gekürzten Bruch oder als ganze Zahl.', teile=[
  t(r'\(\displaystyle \frac{4}{5} - \frac{2}{5} \cdot \frac{3}{4}\)', r'\(\frac{1}{2}\)', r'Punkt vor Strich, zuerst das Produkt:\[ \frac{2}{5} \cdot \frac{3}{4} = \frac{6}{20} = \frac{3}{10} \]\[ \frac{8}{10} - \frac{3}{10} = \frac{5}{10} = \frac{1}{2} \]', '4/5 - 2/5*3/4'),
  t(r'\(\displaystyle \left(\frac{1}{4} - \frac{2}{3}\right) : \frac{5}{36}\)', r'\(-3\)', r'Zuerst die Klammer:\[ \frac{3}{12} - \frac{8}{12} = -\frac{5}{12} \]Dann mit dem Kehrwert multiplizieren:\[ -\frac{5}{12} \cdot \frac{36}{5} = -3 \]', '(1/4 - 2/3)/(5/36)'),
  t(r'\(\displaystyle \left(-\frac{2}{3}\right)^2 - \frac{5}{6} : \frac{3}{2}\)', r'\(-\frac{1}{9}\)', r'Potenz, dann Punkt, dann Strich:\[ \left(-\frac{2}{3}\right)^2 = \frac{4}{9} \]\[ \frac{5}{6} \cdot \frac{2}{3} = \frac{10}{18} = \frac{5}{9} \]\[ \frac{4}{9} - \frac{5}{9} = -\frac{1}{9} \]', '4/9 - 5/6/1.5'),
  t(r'\(\displaystyle 0.6 : \frac{3}{4} - 1.2\)', r'\(-\frac{2}{5}\)', r'Alles als Bruch schreiben: \(0.6 = \frac{3}{5}\) und \(1.2 = \frac{6}{5}\).\[ \frac{3}{5} \cdot \frac{4}{3} = \frac{4}{5} \]\[ \frac{4}{5} - \frac{6}{5} = -\frac{2}{5} \]', '0.6/0.75 - 1.2'),
 ]),

 dict(id='k28', kompetenz='1.2-3', stufe='kern', titel='Bruch über Bruch', rechner=False, lernen='p14', terme=False,
  auftrag='Berechne. Schreib das Resultat als gekürzten Bruch oder als ganze Zahl.', teile=[
  t(r'\(\displaystyle \frac{\;\frac{5}{8}\;}{\;\frac{15}{4}\;}\)', r'\(\frac{1}{6}\)', r'Der grosse Bruchstrich heisst «geteilt durch»:\[ \frac{5}{8} : \frac{15}{4} = \frac{5}{8} \cdot \frac{4}{15} \]\[ = \frac{5 \cdot 4}{8 \cdot 15} = \frac{1}{6} \]', '5/8/(15/4)'),
  t(r'\(\displaystyle \frac{2 - \frac{1}{3}}{\frac{1}{2} + \frac{1}{3}}\)', r'\(2\)', r'Zähler und Nenner zuerst für sich:\[ 2 - \frac{1}{3} = \frac{5}{3} \]\[ \frac{1}{2} + \frac{1}{3} = \frac{5}{6} \]Dann teilen:\[ \frac{5}{3} : \frac{5}{6} = \frac{5}{3} \cdot \frac{6}{5} = 2 \]', '(2 - 1/3)/(1/2 + 1/3)'),
  t(r'\(\displaystyle \frac{6}{\;\frac{9}{4}\;}\)', r'\(\frac{8}{3}\)', r'Durch einen Bruch teilen heisst mit seinem Kehrwert multiplizieren. Der lange Bruchstrich steht unter der \(6\), also ist \(\frac{9}{4}\) der Nenner:\[ 6 : \frac{9}{4} = 6 \cdot \frac{4}{9} \]\[ = \frac{24}{9} = \frac{8}{3} \]', '6/(9/4)'),
 ]),

 # ══ Vertiefung (5 Aufgaben, 16 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='1.2-1', stufe='vertiefung', titel='Vom gerundeten Wert zurück', rechner=False, lernen='p7',
  auftrag='Ein Wert ist gerundet angegeben. Welche genauen Werte sind möglich?', teile=[
  t(r'Eine reelle Zahl, auf zwei Dezimalen gerundet: \(5.30\). Antworte mit einem Intervall.', r'\(\left[5.295; 5.305\right[\)', r'Ab \(5.295\) wird auf \(5.30\) aufgerundet, diese Grenze gehört dazu. Ab \(5.305\) wird schon auf \(5.31\) gerundet, diese Grenze gehört nicht dazu.', 'intervall(round(5.30 - 0.005, 3), round(5.30 + 0.005, 3), True, False)'),
  t(r'Eine ganze Zahl, auf Zehner gerundet: \(340\). Nenne die kleinste und die grösste Möglichkeit.', r'\(335\) und \(344\)', r'Bei \(335\) wird aufgerundet, bei \(344\) abgerundet. Die nächste Zahl \(345\) gäbe schon \(350\).', '(min(n for n in range(300, 400) if (n + 5)//10*10 == 340), max(n for n in range(300, 400) if (n + 5)//10*10 == 340))', terme=False),
  t(r'Eine reelle Zahl, auf eine Dezimale gerundet: \(-0.8\). Antworte mit einem Intervall.', r'\(\left]-0.85; -0.75\right]\)', r'Bei negativen Zahlen wird der Betrag gerundet. Er liegt ab \(0.75\) und unter \(0.85\). Mit dem Vorzeichen tauschen die Grenzen die Seite: \(-0.75\) gehört dazu, \(-0.85\) nicht.', 'intervall(round(-0.8 - 0.05, 2), round(-0.8 + 0.05, 2), False, True)'),
 ]),

 dict(id='v2', kompetenz='1.2-1', stufe='vertiefung', titel='Aussagen über Beträge', rechner=False, lernen='p8',
  auftrag=r'Gilt die Aussage für alle reellen Zahlen \(a\) und \(b\)? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(|a - b| = |b - a|\)', 'Richtig', r'Beide Seiten geben den Abstand von \(a\) und \(b\) an. Ein Abstand hängt nicht von der Reihenfolge ab.', 'all(abs(a - b) == abs(b - a) for a in range(-5, 6) for b in range(-5, 6))'),
  t(r'Aus \(|a| = |b|\) folgt \(a = b\).', 'Falsch', r'Gegenbeispiel: \(\left|-4\right| = |4|\), aber \(-4 \neq 4\). Bei gleichem Betrag sind die Zahlen gleich, oder die eine ist die Gegenzahl der anderen.', 'all(a == b for a in range(-5, 6) for b in range(-5, 6) if abs(a) == abs(b))'),
  t(r'Aus \(a \lt b\) folgt \(|a| \lt |b|\).', 'Falsch', r'Gegenbeispiel: \(-10 \lt 1\), aber \(\left|-10\right| \gt |1|\). Links der Null hat die kleinere Zahl den grösseren Betrag.', 'all(abs(a) < abs(b) for a in range(-5, 6) for b in range(-5, 6) if a < b)'),
 ]),

 dict(id='v3', kompetenz='1.2-1', stufe='vertiefung', titel='Gesucht sind alle Stellen', rechner=False, lernen='p8', terme=False,
  auftrag=r'Bestimme alle reellen Zahlen \(x\). Lies den Betrag als Abstand auf der Zahlengeraden. Schreib die Lösungsmenge \(\mathbb{L}\) auf.', teile=[
  t(r'\(|x - 9| = 5\)', r'\(\mathbb{L} = \{4; 14\}\)', r'\(|x - 9|\) ist der Abstand von \(x\) zu \(9\). Von \(9\) aus \(5\) nach links und nach rechts: \(9 - 5 = 4\) und \(9 + 5 = 14\).', 'menge(9 - 5, 9 + 5)'),
  t(r'\(|x + 3| = 7\)', r'\(\mathbb{L} = \{-10; 4\}\)', r'\(x + 3 = x - (-3)\): Es ist der Abstand zu \(-3\), nicht zu \(3\). Von dort \(7\) nach links und nach rechts: \(-3 - 7 = -10\) und \(-3 + 7 = 4\).', 'menge(-3 - 7, -3 + 7)'),
  t(r'\(3 - |x| = 8\)', r'\(\mathbb{L} = \{\,\}\)', r'Umgestellt: \(|x| = -5\). Ein Abstand ist nie negativ, keine Zahl erfüllt die Gleichung.', 'menge()'),
 ]),

 dict(id='v4', kompetenz='1.2-2', stufe='vertiefung', titel='Muster beschreiben', rechner=False, lernen='p9',
  auftrag=r'Schreib die Menge in beschreibender Form: a) und b) mit \(x \in \mathbb{Z}\) und einer Bedingung für \(x\), c) mit einem Term in \(n\) und \(n \in \mathbb{N}\).', teile=[
  t(r'\(\{-5; -4; -3; \ldots; 8; 9\}\)', r'\(\{x \in \mathbb{Z} \mid -5 \leq x \leq 9\}\)', r'Alle ganzen Zahlen von \(-5\) bis \(9\), beide eingeschlossen. Ebenso richtig sind andere Bedingungen mit denselben Zahlen, zum Beispiel \(\{x \in \mathbb{Z} \mid -6 \lt x \lt 10\}\).', "bereich('x in range(-5, 10)')"),
  t(r'\(\{\ldots; -4; -3; -2\}\)', r'\(\{x \in \mathbb{Z} \mid x \leq -2\}\)', r'Nach links geht die Aufzählung ohne Ende weiter, die grösste Zahl ist \(-2\). Mit \(x \lt -2\) würde sie fehlen.', "bereich('x == round(x) and x <= -2')"),
  t(r'\(\{1; 5; 9; 13; \ldots\}\)', r'\(\{4n + 1 \mid n \in \mathbb{N}\}\)', r'Es geht immer um \(4\) weiter, also steckt \(4n\) darin. Für \(n = 0\) soll \(1\) herauskommen, darum \(4n + 1\). Kontrolle mit \(n = 3\): \(4 \cdot 3 + 1 = 13\)', 'muster(1, 5, 9, 13)'),
 ]),

 dict(id='v5', kompetenz='1.2-3', stufe='vertiefung', titel='Genau rechnen', rechner=False, lernen='p14',
  auftrag='Berechne genau. Schreib das Resultat als gekürzten Bruch oder als ganze Zahl.', teile=[
  t(r'\(0.\overline{6} : 0.\overline{2}\)', r'\(3\)', r'Periodische Dezimalzahlen zuerst als Bruch schreiben, dann ist die Rechnung genau: \(0.\overline{6} = \frac{2}{3}\) und \(0.\overline{2} = \frac{2}{9}\).\[ \frac{2}{3} \cdot \frac{9}{2} = 3 \]', '(6/9)/(2/9)'),
  t(r'\(1.5 \cdot 0.\overline{4} - 0.1\overline{6}\)', r'\(\frac{1}{2}\)', r'\(1.5 = \frac{3}{2}\), \(0.\overline{4} = \frac{4}{9}\) und \(0.1\overline{6} = \frac{15}{90} = \frac{1}{6}\).\[ \frac{3}{2} \cdot \frac{4}{9} = \frac{2}{3} \]\[ \frac{2}{3} - \frac{1}{6} = \frac{4}{6} - \frac{1}{6} = \frac{1}{2} \]', '1.5*4/9 - 1/6'),
  t(r'\(\displaystyle 2 - \frac{3}{1 + \dfrac{1}{5}}\)', r'\(-\frac{1}{2}\)', r'Zuerst der Nenner des grossen Bruchs:\[ 1 + \frac{1}{5} = \frac{6}{5} \]\[ 3 : \frac{6}{5} = 3 \cdot \frac{5}{6} = \frac{5}{2} \]\[ 2 - \frac{5}{2} = -\frac{1}{2} \]', '2 - 3/(1 + 1/5)'),
  t(r'\(\displaystyle \frac{2}{3 - \dfrac{5}{1 + \dfrac{1}{4}}}\)', r'\(-2\)', r'Von unten nach oben:\[ 1 + \frac{1}{4} = \frac{5}{4} \]\[ 5 : \frac{5}{4} = 5 \cdot \frac{4}{5} = 4 \]\[ 3 - 4 = -1 \]\[ 2 : (-1) = -2 \]', '2/(3 - 5/(1 + 1/4))'),
 ]),

 # ══ Zusatz (1 Aufgabe, 2 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='1.2-3', stufe='zusatz', titel='Lange Rechnung, kurzer Weg', rechner=False, lernen='p14', terme=False,
  auftrag='Berechne. Suche ein Muster, bevor du losrechnest.', teile=[
  t(r'\(\displaystyle \left(1 - \frac{1}{2}\right) \cdot \left(1 - \frac{1}{3}\right) \cdot \left(1 - \frac{1}{4}\right) \cdot \ldots \cdot \left(1 - \frac{1}{40}\right)\)', r'\(\frac{1}{40}\)',
    r'Jede Klammer ausrechnen:\[ \frac{1}{2} \cdot \frac{2}{3} \cdot \frac{3}{4} \cdot \ldots \cdot \frac{39}{40} \]Jeder Zähler kürzt sich mit dem Nenner davor. Übrig bleiben der erste Zähler \(1\) und der letzte Nenner \(40\).', '1/40 if gleich(eval_produkt(40), 1/40) else 0'),
  t(r'\(\displaystyle \frac{1}{2 \cdot 3} + \frac{1}{3 \cdot 4} + \frac{1}{4 \cdot 5} + \ldots + \frac{1}{9 \cdot 10}\)', r'\(\frac{2}{5}\)',
    r'Jeder Bruch ist eine Differenz, zum Beispiel \(\frac{1}{2} - \frac{1}{3} = \frac{3 - 2}{2 \cdot 3} = \frac{1}{2 \cdot 3}\). So geschrieben hebt sich fast alles auf:\[ \frac{1}{2} - \frac{1}{3} + \frac{1}{3} - \frac{1}{4} + \ldots + \frac{1}{9} - \frac{1}{10} \]Es bleibt:\[ \frac{1}{2} - \frac{1}{10} = \frac{5}{10} - \frac{1}{10} = \frac{2}{5} \]', 'sum(1/(k*(k + 1)) for k in range(2, 10))'),
 ]),

 # ══ Anwendungen (6 Aufgaben, 16 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='1.2-1, 1.2-3', stufe='anwendung', niveau='einfach', titel='Höhen auf der Baustelle', rechner=False, lernen='p12',
  auftrag=r'Auf einer Baustelle werden Höhen von einem Nullpunkt aus gemessen. Punkt \(A\) liegt auf \(+1.85\text{ m}\), Punkt \(B\) auf \(-0.40\text{ m}\), Punkt \(C\) auf \(-2.15\text{ m}\).', teile=[
  t(r'Wie gross ist der Höhenunterschied zwischen \(A\) und \(C\)?', r'\(4\text{ m}\)', r'Gesucht ist der Abstand der beiden Zahlen, also der Betrag der Differenz \(1.85 - (-2.15)\). Das gibt \(1.85 + 2.15 = 4\). Der Unterschied beträgt \(4\text{ m}\).', '1.85 + 2.15'),
  t(r'Wie gross ist der Höhenunterschied zwischen \(B\) und \(C\)?', r'\(1.75\text{ m}\)', r'Gesucht ist der Betrag der Differenz \(-0.40 - (-2.15)\). Das gibt \(-0.40 + 2.15 = 1.75\). Der Unterschied beträgt \(1.75\text{ m}\).', '2.15 - 0.4'),
  t(r'Die Baugrube wird \(0.65\text{ m}\) tiefer ausgehoben, als \(C\) liegt. Welche Höhe hat ihr Boden?', r'\(-2.80\text{ m}\)', r'Tiefer heisst subtrahieren: \(-2.15 - 0.65 = -2.80\). Der Boden liegt auf \(-2.80\text{ m}\).', '-2.15 - 0.65'),
 ]),

 dict(id='a2', kompetenz='1.2-1, 1.2-3', stufe='anwendung', niveau='einfach', titel='Rabatt und Skonto', rechner=True, lernen='p3',
  auftrag=r'Eine Werkstatt kauft Material für CHF \(480\). Sie erhält \(10\,\%\) Rabatt. Weil sie sofort bezahlt, werden vom reduzierten Betrag nochmals \(2\,\%\) Skonto abgezogen.', teile=[
  t('Wie viel bezahlt sie?', r'CHF \(423.36\)', r'Zwei Faktoren nacheinander: \(480 \cdot 0.9 \cdot 0.98 = 423.36\).<br>[[480×0.9×0.98|423.36]]', '480*0.9*0.98'),
  t('Wie viel Prozent hat sie insgesamt gespart?', r'\(11.8\,\%\)', r'\(0.9 \cdot 0.98 = 0.882\), sie bezahlt also \(88.2\,\%\). Gespart sind \(1 - 0.882 = 0.118 = 11.8\,\%\), nicht \(12\,\%\): Die \(2\,\%\) werden von einem kleineren Betrag gerechnet.', '1 - 0.9*0.98'),
  t(r'Auf einer anderen Rechnung steht CHF \(248.63\), darin sind \(8.1\,\%\) Mehrwertsteuer enthalten. Wie hoch ist der Betrag ohne Steuer?', r'CHF \(230\)', r'Der Endbetrag ist das \(1.081\)-Fache des Betrags ohne Steuer. Zurück wird dividiert: \(248.63 : 1.081 = 230\).<br>[[248.63÷1.081|230]]', '248.63/1.081'),
 ]),

 dict(id='a3', kompetenz='1.2-1, 1.2-2', stufe='anwendung', niveau='mittel', titel='Zwei Fischarten im Aquarium', rechner=False, lernen='p11',
  auftrag=r'Für ein Aquarium gelten folgende Annahmen: Fischart A verträgt einen pH-Wert von mindestens \(6\) und höchstens \(7.5\). Fischart B braucht einen pH-Wert, der grösser als \(6.8\) und höchstens \(8\) ist.', teile=[
  t('Bei welchen pH-Werten kann man beide Arten zusammen halten? Antworte mit einem Intervall.', r'\(\left]6.8; 7.5\right]\)',
    r'A: \(\left[6; 7.5\right]\), B: \(\left]6.8; 8\right]\). Gesucht ist der Schnitt der beiden Intervalle. Er beginnt bei der grösseren unteren Grenze \(6.8\), die nicht dazugehört, und endet bei der kleineren oberen Grenze \(7.5\).'
    + gerade('Drei Zahlengeraden von 5.5 bis 8.5. A: von 6 bis 7.5 mit beiden Grenzen. B: von 6.8 bis 8 ohne 6.8. Beide: von 6.8 bis 7.5 ohne 6.8.', 5.5, 8.5,
             [('A', [(6, 7.5, '[]')]), ('B', [(6.8, 8, ']]')]), ('A und B', [(6.8, 7.5, ']]')])], 92, text=0.5, fein=0.1), "intervall(max(6, 6.8), min(7.5, 8), False, True)"),
  t(r'Das Messgerät zeigt \(7.45\) und weicht höchstens um \(0.1\) vom wahren Wert ab. In welchem Bereich liegt der wahre Wert? Eignet sich das Wasser sicher für beide Arten?', r'\(\left[7.35; 7.55\right]\). Nein, nicht sicher.',
    r'Der wahre Wert liegt zwischen \(7.45 - 0.1 = 7.35\) und \(7.45 + 0.1 = 7.55\). Dieser Bereich reicht über \(7.5\) hinaus. Für Fischart A könnte der pH-Wert also zu hoch sein, zum Beispiel bei \(7.52\). Für Fischart B passt jeder Wert in diesem Bereich.', "intervall(round(7.45 - 0.1, 2), round(7.45 + 0.1, 2)) + ('. Nein, nicht sicher.' if 7.45 + 0.1 > 7.5 else '')"),
 ]),

 dict(id='a4', kompetenz='1.2-1, 1.2-2', stufe='anwendung', niveau='mittel', titel='Geschirrspüler in der Nische', rechner=False, lernen='p10',
  auftrag=r'Eine Küchennische ist \(600\text{ mm}\) breit geplant. Beim Einbau sind Abweichungen bis \(1.5\text{ mm}\) nach oben und unten erlaubt. Der Geschirrspüler ist \(596\text{ mm}\) breit, mit Abweichungen bis \(1\text{ mm}\).', teile=[
  t('Schreib die möglichen Breiten der Nische und jene des Geräts als Intervall (in mm).', r'Nische \(\left[598.5; 601.5\right]\), Gerät \(\left[595; 597\right]\)', r'Nische: \(600 - 1.5 = 598.5\) und \(600 + 1.5 = 601.5\). Gerät: \(596 - 1 = 595\) und \(596 + 1 = 597\). Die Grenzen sind erlaubt und gehören dazu.', "'Nische ' + intervall(600 - 1.5, 600 + 1.5) + ', Gerät ' + intervall(596 - 1, 596 + 1)"),
  t('Wie viel Platz bleibt neben dem Gerät mindestens, wie viel höchstens (links und rechts zusammen)?', r'mindestens \(1.5\text{ mm}\), höchstens \(6.5\text{ mm}\)', r'Am wenigsten Platz bleibt, wenn die Nische möglichst schmal und das Gerät möglichst breit ist: \(598.5 - 597 = 1.5\). Am meisten bleibt im umgekehrten Fall: \(601.5 - 595 = 6.5\).', '(600 - 1.5 - (596 + 1), 600 + 1.5 - (596 - 1))'),
  t(r'Es sollen immer mindestens \(2\text{ mm}\) Platz bleiben. Welche Abweichung der Nische darf man höchstens erlauben?', r'\(1\text{ mm}\)', r'Das breiteste Gerät misst \(597\text{ mm}\), die Nische muss also mindestens \(597 + 2 = 599\) breit sein. Von \(600\) aus sind das \(600 - 599 = 1\), also \(1\text{ mm}\).', '600 - (596 + 1 + 2)'),
 ]),

 dict(id='a5', kompetenz='1.2-1, 1.2-3', stufe='anwendung', niveau='mittel', titel='Strom vom Dach', rechner=False, lernen='p14',
  auftrag=r'Von der Jahresproduktion einer Solaranlage braucht ein Haushalt \(\frac{3}{8}\) selbst. Vom Rest fliessen \(\frac{4}{5}\) ins Netz. Was dann noch übrig ist, lädt das Elektroauto.', teile=[
  t('Welcher Bruchteil der Jahresproduktion fliesst ins Netz, welcher ins Elektroauto?', r'Netz \(\frac{1}{2}\), Elektroauto \(\frac{1}{8}\)', r'Rest nach dem Haushalt: \(1 - \frac{3}{8} = \frac{5}{8}\). Ein Bruchteil vom Rest ist ein Produkt:\[ \frac{4}{5} \cdot \frac{5}{8} = \frac{4}{8} = \frac{1}{2} \]Für das Auto bleiben:\[ \frac{5}{8} - \frac{1}{2} = \frac{5}{8} - \frac{4}{8} = \frac{1}{8} \]', '(4/5*(1 - 3/8), 1/5*(1 - 3/8))'),
  t(r'Das Elektroauto lädt im Jahr \(900\text{ kWh}\) von dieser Anlage. Wie viel produziert sie im Jahr?', r'\(7200\text{ kWh}\)', r'\(\frac{1}{8}\) der Produktion sind \(900\text{ kWh}\), das Ganze ist achtmal so viel: \(8 \cdot 900 = 7200\)', '900/(1/5*(1 - 3/8))'),
 ]),

 dict(id='a6', kompetenz='1.2-1, 1.2-3', stufe='anwendung', niveau='anspruchsvoll', titel='Siebzehn gleiche Stufen', rechner=True, lernen='p7',
  auftrag=r'Eine Treppe überwindet \(290\text{ cm}\) Höhe mit \(17\) gleich hohen Stufen.', teile=[
  t('Wie hoch ist eine Stufe? Gib den genauen Wert als Bruch an und runde ihn auf eine Dezimale (in cm).', r'\(\frac{290}{17}\text{ cm}\), gerundet \(17.1\text{ cm}\)', r'Der Bruch \(\frac{290}{17}\) lässt sich nicht kürzen. Der Rechner gibt ungefähr \(17.06\), auf eine Dezimale sind es \(17.1\text{ cm}\).<br>[[290÷17|17.05882353]]', '(290/17, 290/17)'),
  t(r'Der Schreiner baut alle Stufen mit \(17.1\text{ cm}\). Um wie viele Millimeter wird die Treppe zu hoch?', r'\(7\text{ mm}\)', r'\(17 \cdot 17.1 = 290.7\). Das sind \(290.7 - 290 = 0.7\) Zentimeter zu viel, also \(7\text{ mm}\). Der kleine Rundungsfehler steckt in jeder der \(17\) Stufen.', '10*(17*17.1 - 290)'),
  t('Auf wie viele Dezimalen (in cm) muss man die Stufenhöhe mindestens runden, damit die ganze Treppe weniger als einen Millimeter falsch wird?', r'\(2\) Dezimalen', r'Eine Dezimale genügt nicht, das zeigt b). Mit zwei Dezimalen: \(17 \cdot 17.06 = 290.02\). Der Fehler ist \(290.02 - 290 = 0.02\) Zentimeter, also \(0.2\text{ mm}\). Das genügt.', 'min(n for n in range(6) if abs(17*round(290/17, n) - 290) < 0.1)'),
 ]),
]
