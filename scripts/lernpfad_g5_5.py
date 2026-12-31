r"""Lernpfad 5.5 Trigonometrische Gleichungen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 5.5 wiederholen.
Abgrenzung: Werte und Vorzeichen am Einheitskreis, Beziehungen und der Winkel in einem bekannten Quadranten gehören zu 5.4, Dreiecke zu 5.3,
Schwingungen und die allgemeine Sinusfunktion ins Schwerpunktfach (3.5). Hier: Gleichungen mit allen Lösungen in einem Intervall und allgemein.
Formeln für doppelte Winkel und Additionstheoreme führt dieses Lehrmittel nicht ein.

HILFEN    Alle rechnen mit der Gleichung aus dem Auftrag, f(x) = linke minus rechte Seite, x im Bogenmass.
          alle(f, a, b) sucht jede Lösung in [a; b[ (zu=True: [a; b]) auf einem feinen Raster, auch Berührstellen; nicht = Definitionslücken.
          G(f, a, b) und R(f, a, b) geben alle Lösungen als Tupel, G mit Grenzen in Grad. allg(f, i) die i-te Lösung in [0°; 360°[ in Grad.
"""
import math
import re
from math import acos, asin, atan, cos, degrees, pi, radians, sin, sqrt, tan

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, bogen, figur, graph_frei, kreis, name, ruecke, schrift, strecke, tafel

T5, PEK = 'grundlagen/g5-5-trigonometrische-gleichungen.html', 'praesentationen/einheitskreis.html'
SEITE = dict(datei='lernpfade/trigonometrische-gleichungen.html', nr='5.5', titel='Trigonometrische Gleichungen', matrix='g5', nav='g5-5',
             lead='29 Aufgaben mit 87 Teilaufgaben, vom Bild am Einheitskreis über die zweite Lösung bis zu Gleichungen, die du zuerst umformst. '
                  'Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Exakte Werte und Symmetrien am Einheitskreis, zum Beispiel \(\cos(120^\circ) = -\frac{1}{2}\), das Bogenmass und '
                       r'quadratische Gleichungen, zum Beispiel \(5u^2 - 7u + 2 = 0\). Winkel \(\varphi\) sind in Grad angegeben, \(x\) im Bogenmass.',
             vorlink=[('Themenseite 5.4 Einheitskreis', 'grundlagen/g5-4-einheitskreis.html'), ('Themenseite Quadratische Gleichungen', 'grundlagen/g2-2b-quadratische-gleichungen.html')],
             einstieg=[('der Themenseite 5.5', T5)],
             themen=[('Gleichung am Einheitskreis sehen', T5 + '#visualisierung'),
                     ('Vom Wert zu allen Winkeln', PEK + '#thema=6'),
                     ('Exakte Lösungen', T5 + '#spezial'),
                     ('Rechner und zweite Lösung', T5 + '#schemata'),
                     ('Lösungen an der Kurve', T5 + '#kurve'),
                     ('Intervall und allgemeine Lösung', T5 + '#loesungsmenge'),
                     ('Zuerst umformen', T5 + '#umformen'),
                     ('Vom Sachverhalt zur Gleichung', T5 + '#aufgaben')],
             kurz=['Gleichungen lösen'],
             anwendung='Schreib zuerst die Gleichung auf. Prüfe am Schluss, welche Lösungen zur Situation passen.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[160], vertiefung=[32], zusatz=[10], anwendung=36)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
K = '5.5-1'
UMFANG = {('kern', K): 67, ('vertiefung', K): 9, ('zusatz', K): 2, ('anwendung', ''): 9}
OFFEN_MAX = 1                # k3a: 3 cos φ = π gilt für keinen Winkel, es lässt sich keiner einsetzen

I360, I2PI = r'\(\left[0^\circ; 360^\circ\right[\)', r'\(\left[0; 2\pi\right[\)'


def t(text, resultat, loesung, pruefung, phi=(), x=(), werte=None, **mehr):
    """Teilaufgabe. phi und x: Lösungen, die im Lösungsweg φ₁, φ₂ … oder x₁, x₂ … heissen, als Zahl in Grad oder als Term im Bogenmass."""
    w = dict(werte or {})
    for n, reihe in (('varphi', phi), ('x', x)):
        term = [z if isinstance(z, str) else f'grad({z})' for z in reihe]
        w.update({f'{n}_{i}': z for i, z in enumerate(term, 1)})
        if n == 'varphi' and term:
            w.setdefault(n, term)
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=w) if w else {}), **mehr)


# ── Unabhängige Nachrechnung ──────────────────────────────────────────────────────────────────────
def alle(f, a, b, zu=False, nicht=None, n=7201):
    """Alle Lösungen von f(x) = 0 in [a; b[: Vorzeichenwechsel von f und (für Berührstellen) der Steigung, danach Probe."""
    def g(x):
        try:
            return f(x)
        except ZeroDivisionError:
            return float('nan')
    steig = lambda x: (g(x + 1e-4) - g(x - 1e-4)) / 2e-4
    rand, aus = (b - a) / n * 0.37, []
    xs = [a - rand + (b - a + 2 * rand) * i / n for i in range(n + 1)]
    for h in (g, steig):
        ys = [h(x) for x in xs]
        for p, q, u, v in zip(xs, xs[1:], ys, ys[1:]):
            if u * v > 0 or u != u or v != v:
                continue
            for _ in range(90):
                m = (p + q) / 2
                p, q = (p, m) if h(p) * h(m) <= 0 else (m, q)
            z = (p + q) / 2
            drin = a - 1e-7 <= z <= b + 1e-7 if zu else a - 1e-7 <= z < b - 1e-7
            if drin and abs(g(z)) < 1e-8 and not (nicht and nicht(z)) and not any(abs(z - w) < 1e-5 for w in aus):
                aus.append(z)
    return [round(z, 9) + 0.0 if abs(z) < 1e-8 else z for z in sorted(aus)]


def fein(z):
    """Nachschärfen: Berührstellen sind aus der Steigung nur auf etwa acht Stellen genau, exakte Winkel werden darum eingerastet."""
    e = round(z * 720 / pi) * pi / 720
    return e if abs(e - z) < 3e-7 else z


def R(f, a=0, b=2 * pi, **rest):
    return tuple(fein(z) for z in alle(f, a, b, **rest))


def G(f, a=0, b=360, **rest):
    return R(f, radians(a), radians(b), **rest)


def allg(f, i):
    return degrees(G(f)[i])


def anzahl(f, a=0, b=2 * pi, **rest):
    n = len(alle(f, a, b, **rest))
    return {0: 'keine', 1: 'eine', 2: 'zwei', 4: 'vier'}[n]


def paar(f, bedingung):
    """Ganzzahlige Winkel p < q in Grad mit f(p) = f(q), die die Bedingung (p, q, Wert) erfüllen; es darf nur ein Paar geben."""
    w = [(p, q) for p in range(360) for q in range(p + 1, 360) if abs(f(radians(p)) - f(radians(q))) < 1e-9 and bedingung(p, q, f(radians(p)))]
    assert len(w) == 1, w
    return w[0]


# ── Bilder: alle aus gerechneten Koordinaten ──────────────────────────────────────────────────────
def kreisbild(alt, art, c, m=80, namen=True, winkel=()):
    """Einheitskreis mit der Hilfslinie zur Gleichung sin, cos oder tan φ = c und den Schnittpunkten; winkel: (Grad, Text, dx, dy)."""
    l, r, o, u = (24, 30, 26, 18) if m < 60 else (46, 56, 36, 28)
    if art == 'tan':
        r = max(r, 34)
    x0, y0 = l + m, o + m
    P = lambda a, b: (x0 + m * a, y0 - m * b)
    t_ = [strecke(x0 - m - l + 6, y0, x0 + m + r - 8, y0, SCHWARZ, 1.2, pfeil=True), strecke(x0, y0 + m + u - 4, x0, y0 - m - o + 6, SCHWARZ, 1.2, pfeil=True),
          kreis(x0, y0, m, BLAU, 2), name(x0 + m + r - 9, y0 + 16, 'x', groesse=14), name(x0 + 11, y0 - m - o + 14, 'y', groesse=14)]
    if namen:
        t_ += [schrift(x0 + m + 7, y0 + 15, '1'), schrift(x0 - 8, y0 - m - 4, '1')]
    if art == 'sin':
        pt = [(-sqrt(1 - c * c), c), (sqrt(1 - c * c), c)]
        t_.append(strecke(*P(-1.22, c), *P(1.22, c), GRUEN, 2, '6 4'))
    elif art == 'cos':
        pt = [(c, sqrt(1 - c * c)), (c, -sqrt(1 - c * c))]
        t_.append(strecke(*P(c, -1.18), *P(c, 1.18), GRUEN, 2, '6 4'))
    else:
        w = atan(c)
        pt = [(cos(w), sin(w)), (-cos(w), -sin(w))]
        h = max(1.15, abs(c) + 0.15)
        t_ += [strecke(*P(1, -h), *P(1, h), GRAU, 1.5), strecke(*P(-1.2 * cos(w), -1.2 * sin(w)), *P(1.24, 1.24 * c), GRUEN, 2, '6 4'), kreis(*P(1, c), 3, GRAU, 1.5, GRAU)]
    t_ += [strecke(x0, y0, *P(*p), ORANGE, 1.8) for p in pt] + [kreis(*P(*p), 4, ORANGE, 1.5, ORANGE) for p in pt]
    for g, txt, dx, dy in winkel:
        a, b = P(cos(radians(g)), sin(radians(g)))
        t_.append(schrift(a + dx, b + dy, txt, ORANGE, 14))
    return figur(alt, l + 2 * m + r, o + 2 * m + u, *t_)


BILDER = {'Bild A': ('sin', 0.75), 'Bild B': ('cos', 0.75), 'Bild C': ('tan', 0.75), 'Bild D': ('sin', -0.75), 'Bild E': ('cos', -0.75), 'Bild F': ('tan', -0.75)}
ALT = dict(sin='einer horizontalen Geraden', cos='einer vertikalen Geraden', tan='einer Geraden durch den Mittelpunkt, die auch die Tangente x = 1 schneidet')
SEITEN = {('sin', 1): 'oberhalb der x-Achse', ('sin', -1): 'unterhalb der x-Achse', ('cos', 1): 'rechts der y-Achse', ('cos', -1): 'links der y-Achse', ('tan', 1): 'steigend', ('tan', -1): 'fallend'}
TAFEL = tafel([(n, kreisbild(f'Einheitskreis mit {ALT[a]}, {SEITEN[a, 1 if c > 0 else -1]}, und zwei markierten Schnittpunkten.', a, c, 46, False)) for n, (a, c) in BILDER.items()], 3, 130)


def bild_zu(f):
    """Das einzige Bild, dessen markierte Punkte genau die Lösungen von f = 0 sind (verglichen über die gezeichneten Werte)."""
    fn = dict(sin=sin, cos=cos, tan=tan)
    ja = [n for n, (a, c) in BILDER.items() if len(z := alle(f, 0, 2 * pi)) == 2 and all(abs(fn[a](x) - c) < 1e-7 for x in z)]
    assert len(ja) == 1, ja
    return ja[0]


def gradkurve(alt, f, fenster, einheit=(19, 44), punkte=(), waag=()):
    """Kurve über einer Winkelachse: eine Einheit sind 30°, beschriftet alle 90°."""
    svg = graph_frei(alt, fenster, [dict(f=lambda x: f(x * pi / 6), farbe=BLAU)], punkte, schritt=(1, 0.5), einheit=einheit, text=(3, 1), waag=waag, achsen=('φ', 'y'))
    unten = 14 + (fenster[3] - fenster[2]) * einheit[1] + 14          # Winkel am unteren Rand: Auf der Achse lägen sie auf der Kurve
    svg = re.sub(r'<text x="([\d.]+)" y="[\d.]+"([^>]*)>(−?)(\d+)</text>',
                 lambda m: f'<text x="{m[1]}" y="{unten:g}"{m[2]}>{m[3]}{30 * int(m[4])}°</text>' if int(m[4]) >= 3 else m[0], svg)
    return ruecke(svg, y1=(-13, -9))


F12 = lambda x: 0.5 - x / 8
KURVE11 = gradkurve('Cosinuskurve über einer Winkelachse von −360° bis 360° mit Hoch- und Tiefpunkten auf den Höhen 1 und −1.', cos, (-12, 12.6, -1.3, 1.3), (13, 46))
KURVE12 = graph_frei('Sinuskurve und fallende Gerade für x von 0 bis 7. Die beiden Graphen schneiden sich dreimal.', (0, 7.4, -1.25, 1.25),
                     [dict(f=sin, bis=7, farbe=BLAU), dict(f=F12, bis=7, farbe=GRUEN)], schritt=(0.5, 0.25), einheit=(42, 78), text=(2, 2))


def hangbild():
    """Der Hang auf der Karte: Höhenlinien horizontal, steilste Richtung nach oben, ein Weg unter einem Winkel, der in keiner Teilaufgabe vorkommt."""
    x0, y0, g, r = 130, 128, 38, 52
    x1, y1 = x0 + 118 * sin(radians(g)), y0 - 118 * cos(radians(g))
    return figur('Hang auf der Karte mit horizontalen Höhenlinien. Vom Startpunkt aus führt ein Pfeil in die steilste Richtung und ein Weg, der davon um den Winkel φ im Uhrzeigersinn abweicht.', 300, 152,
                 *[strecke(14, y, 286, y, GRAU, 1) for y in (24, 50, 76, 102, 128)], strecke(x0, y0, x0, 14, BLAU, 2.2, pfeil=True), strecke(x0, y0, x1, y1, ORANGE, 2.2, pfeil=True),
                 f'<path d="M{x0} {y0 - r}A{r} {r} 0 0 1 {x0 + r * sin(radians(g)):.1f} {y0 - r * cos(radians(g)):.1f}" stroke="{ORANGE}" stroke-width="1.8" fill="none"/>',
                 name(x0 + 11, y0 - 32, 'φ', ORANGE), kreis(x0, y0, 3.5, SCHWARZ, 1.5, SCHWARZ), schrift(x0 - 8, 42, 'steilste Richtung', BLAU, anker='end'), schrift(x1 + 7, 42, 'Weg', ORANGE, anker='start'), schrift(20, 145, 'Höhenlinien', GRAU, 12, 'start'))


def wurfbild():
    """Die beiden Flugbahnen mit 25 m Weite, y = x · tan α · (1 − x/w), und die Decke auf 8 m."""
    m, x0, y0 = 11.5, 26, 230
    P = lambda x, y: (x0 + m * x, y0 - m * y)
    t_ = [strecke(*P(-1.5, 0), *P(27.5, 0), SCHWARZ, 1.6), strecke(*P(-1.5, 8), *P(27.5, 8), GRAU, 1.6, '6 4'), schrift(*P(12.5, 8.6), 'Decke, 8 m', GRAU)]
    for a, farbe, h in ((asin(0.625) / 2, GRUEN, 3.1), (pi / 2 - asin(0.625) / 2, ORANGE, 18.5)):
        weg = 'L'.join(f'{u:.1f} {v:.1f}' for u, v in [P(x, x * tan(a) * (1 - x / 25)) for x in [25 * i / 80 for i in range(81)]])
        t_ += [f'<path d="M{weg}" stroke="{farbe}" stroke-width="2.2" fill="none"/>', schrift(*P(12.5, h), f'{degrees(a):.1f}°', farbe, 14)]
    t_ += [kreis(*P(x, 0), 3.5, SCHWARZ, 1.5, SCHWARZ) for x in (0, 25)] + [schrift(*P(25, -1.5), '25 m')]
    return figur('Zwei Flugbahnen vom gleichen Startpunkt zum gleichen Ziel in 25 m Entfernung. Die flache bleibt unter der Decke, die steile geht weit darüber.', 360, 254, *t_)


BILD_A1, BILD_A4 = hangbild(), wurfbild()
BILD_V4 = graph_frei('Sinuskurve mit Amplitude 10 und Parabel. Sie schneiden sich im Ursprung und einmal rechts davon.', (-5, 5, -10.6, 12.6),
                     [dict(f=lambda x: 10 * sin(x), farbe=BLAU), dict(f=lambda x: x * x, farbe=GRUEN)], [(0, 0), (alle(lambda x: 10 * sin(x) - x * x, 2, 3)[0], alle(lambda x: 10 * sin(x) - x * x, 2, 3)[0] ** 2)],
                     schritt=(1, 2), einheit=(28, 9), text=(1, 5))


# Teile der Aufgaben, die in mehreren Lösungswegen gleich lauten
RAUS = 'liegt nicht im Intervall'

AUFGABEN = [

 # ══ Kern: sehen und exakt lösen ═══════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p1',
  auftrag='Richtig oder falsch? Begründe am Einheitskreis.', teile=[
  t(r'Ist \(-1 \lt c \lt 1\), so hat \(\cos\varphi = c\) im Intervall ' + I360 + ' genau zwei Lösungen.', 'Richtig',
    r'Die vertikale Gerade \(x = c\) schneidet den Kreis in zwei Punkten. Nur für \(c = 1\) und \(c = -1\) berührt sie ihn in einem einzigen.', 'all(len(G(lambda x: cos(x) - c/20)) == 2 for c in range(-19, 20))', werte=dict(c=['0.3', '1', '-1'], x=['0.3', '1', '-1'])),
  t(r'Die beiden Punkte zu \(\sin\varphi = 0.3\) liegen spiegelbildlich zur \(x\)-Achse.', 'Falsch',
    r'Gleicher Sinus heisst gleiche Höhe. Die beiden Punkte liegen also spiegelbildlich zur \(y\)-Achse: \(\varphi_2 = 180^\circ - \varphi_1\).', 'gleich(sum(G(lambda x: sin(x) - 0.3)), 2*pi)', phi=('asin(0.3)', 'pi - asin(0.3)'), werte=dict(varphi='asin(0.3)')),
  t(r'Hat \(\sin\varphi = c\) eine Lösung zwischen \(180^\circ\) und \(360^\circ\), so ist \(c\) negativ.', 'Richtig',
    r'Zwischen \(180^\circ\) und \(360^\circ\) liegt der Punkt unterhalb der \(x\)-Achse. Seine \(y\)-Koordinate ist der Sinus, und die ist dort negativ.', 'all(sind(w) < 0 for w in range(181, 360))', werte=dict(c='-0.5', varphi='grad(210)')),
  t(r'Für \(c \gt 1\) hat \(\tan\varphi = c\) keine Lösung.', 'Falsch',
    r'Diese Grenze gilt nur für Sinus und Cosinus. Die Gerade durch den Mittelpunkt und \(S(1 \mid c)\) schneidet den Kreis immer zweimal, auch wenn \(S\) sehr hoch liegt.', 'all(len(G(lambda x: tan(x) - c)) == 0 for c in (1.5, 4, 90))', werte=dict(c='1.5', varphi='atan(1.5)', S='punkt(1, 1.5)')),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Zuordnen: Welches Bild?', rechner=False, lernen='p1', bild=TAFEL,
  auftrag='Welches Bild zeigt die Lösungen der Gleichung? Zwei Bilder bleiben übrig.', auswahl=list(BILDER), teile=[
  t(r'\(4\sin\varphi = 3\)', 'Bild A', r'\(\sin\varphi = 0.75\). Der Sinus ist die \(y\)-Koordinate, also gehört dazu die horizontale Gerade auf der Höhe \(0.75\).', 'bild_zu(lambda x: 4*sin(x) - 3)', werte=dict(varphi='asin(0.75)')),
  t(r'\(\cos\varphi = -\frac{3}{4}\)', 'Bild E', r'Der Cosinus ist die \(x\)-Koordinate. Die vertikale Gerade liegt links der \(y\)-Achse, weil der Wert negativ ist.', 'bild_zu(lambda x: cos(x) + 3/4)', werte=dict(varphi='acos(-0.75)')),
  t(r'\(4\tan\varphi + 3 = 0\)', 'Bild F', r'\(\tan\varphi = -0.75\). Die Gerade durch den Mittelpunkt trifft die Tangente \(x = 1\) auf der Höhe \(-0.75\), sie fällt also.', 'bild_zu(lambda x: 4*tan(x) + 3)', werte=dict(varphi='atan(-0.75)', x='1')),
  t(r'\(1 - \sin\varphi = \frac{7}{4}\)', 'Bild D', r'\(\sin\varphi = 1 - \frac{7}{4} = -\frac{3}{4}\). Die horizontale Gerade liegt unterhalb der \(x\)-Achse.', 'bild_zu(lambda x: 1 - sin(x) - 7/4)', werte=dict(varphi='asin(-0.75)')),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Wie viele Lösungen?', rechner=False, lernen='p1',
  auftrag='Wie viele Lösungen hat die Gleichung im Intervall ' + I360 + '? Die Winkel musst du nicht ausrechnen.', auswahl=['keine', 'eine', 'zwei', 'vier'], teile=[
  t(r'\(3\cos\varphi = \pi\)', 'keine', r'\(\frac{\pi}{3} \approx 1.05\) ist grösser als \(1\). So weit rechts liegt kein Punkt des Einheitskreises.', 'anzahl(lambda x: 3*cos(x) - pi)', terme=False),
  t(r'\(4 - \sin\varphi = 5\)', 'eine', r'\(\sin\varphi = -1\) gilt nur im tiefsten Punkt des Kreises, also bei \(270^\circ\).', 'anzahl(lambda x: 4 - sin(x) - 5)', werte=dict(varphi='grad(270)')),
  t(r'\(\tan\varphi = -20\)', 'zwei', r'Der Tangens nimmt jeden Wert an, in \(360^\circ\) zweimal: einmal im II. und einmal im IV. Quadranten.', 'anzahl(lambda x: tan(x) + 20)', werte=dict(varphi='atan(-20)')),
  t(r'\(\sin^2\varphi = 0.15\)', 'vier', r'\(\sin\varphi = \sqrt{0.15}\) oder \(\sin\varphi = -\sqrt{0.15}\). Beide Werte liegen zwischen \(-1\) und \(1\) und geben je zwei Winkel.', 'anzahl(lambda x: sin(x)**2 - 0.15)', werte=dict(varphi=['asin(sqrt(0.15))', '-asin(sqrt(0.15))'])),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Zeichnen und messen', rechner=False, lernen='p2', karo=100,
  auftrag='Zeichne je einen Einheitskreis mit dem Radius \\(4\\text{ cm}\\) und darin alle Winkel zwischen \\(0^\\circ\\) und \\(360^\\circ\\), die zur Gleichung gehören. Miss sie auf ganze Grad.', teile=[
  t(r'\(\sin\varphi = -0.85\)', r'\(\varphi_1 \approx 238^\circ\), \(\varphi_2 \approx 302^\circ\)<br>' + kreisbild('Einheitskreis mit der Geraden y = −0.85 und den beiden Winkeln 238° und 302°.', 'sin', -0.85, winkel=[(238.2, '238°', -26, 14), (301.8, '302°', 26, 14)]),
    r'Die horizontale Gerade liegt \(0.85 \cdot 4\text{ cm} = 3.4\text{ cm}\) unter der \(x\)-Achse. Von den beiden Schnittpunkten aus zeichnest du die Radien. Gemessen wird ab der positiven \(x\)-Achse im Gegenuhrzeigersinn. Zwei Grad Abweichung sind in Ordnung.', 'G(lambda x: sin(x) + 0.85)', phi=('pi + asin(0.85)', '2*pi - asin(0.85)'), werte=dict(varphi='-asin(0.85)'), platz=0),
  t(r'\(\tan\varphi = 0.6\)', r'\(\varphi_1 \approx 31^\circ\), \(\varphi_2 \approx 211^\circ\)<br>' + kreisbild('Einheitskreis mit der Tangente x = 1, der Geraden durch den Mittelpunkt und den Punkt (1 | 0.6) und den beiden Winkeln 31° und 211°.', 'tan', 0.6, winkel=[(31, '31°', 34, 16), (211, '211°', -26, -4)]),
    r'Auf der Tangente \(x = 1\) misst du \(0.6 \cdot 4\text{ cm} = 2.4\text{ cm}\) nach oben. Die Gerade durch diesen Punkt und den Mittelpunkt schneidet den Kreis zweimal. Die beiden Winkel unterscheiden sich um \(180^\circ\).', 'G(lambda x: tan(x) - 0.6)', phi=('atan(0.6)', 'pi + atan(0.6)'), werte=dict(varphi='atan(0.6)', x='1'), platz=0),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Ohne Rechner', rechner=False, lernen='p3', lang=True,
  auftrag='Bestimme alle Lösungen exakt, in a und b im Intervall ' + I360 + ', in c und d im Intervall ' + I2PI + '.', teile=[
  t(r'\(\cos\varphi = \frac{\sqrt{3}}{2}\)', r'\(\mathbb{L} = \{30^\circ; 330^\circ\}\)', r'\(\cos(30^\circ) = \frac{\sqrt{3}}{2}\). Der zweite Punkt mit derselben \(x\)-Koordinate liegt spiegelbildlich zur \(x\)-Achse:\[ \varphi_2 = 360^\circ - 30^\circ = 330^\circ \]', 'menge(*G(lambda x: cos(x) - sqrt(3)/2))', phi=(30, 330)),
  t(r'\(\sin\varphi = -\frac{\sqrt{3}}{2}\)', r'\(\mathbb{L} = \{240^\circ; 300^\circ\}\)', r'\(\sin(60^\circ) = \frac{\sqrt{3}}{2}\). Der Sinus ist im III. und im IV. Quadranten negativ:\[ \varphi_1 = 180^\circ + 60^\circ = 240^\circ \]\[ \varphi_2 = 360^\circ - 60^\circ = 300^\circ \]', 'menge(*G(lambda x: sin(x) + sqrt(3)/2))', phi=(240, 300)),
  t(r'\(\tan x = \sqrt{3}\)', r'\(\mathbb{L} = \left\{\frac{\pi}{3}; \frac{4\pi}{3}\right\}\)', r'\(\tan\left(\frac{\pi}{3}\right) = \sqrt{3}\). Der Tangens wiederholt sich nach einer halben Umdrehung:\[ x_2 = \frac{\pi}{3} + \pi = \frac{4\pi}{3} \]', 'menge(*R(lambda x: tan(x) - sqrt(3)))', x=('pi/3', '4*pi/3')),
  t(r'\(\cos x = -\frac{\sqrt{2}}{2}\)', r'\(\mathbb{L} = \left\{\frac{3\pi}{4}; \frac{5\pi}{4}\right\}\)', r'\(\cos\left(\frac{\pi}{4}\right) = \frac{\sqrt{2}}{2}\). Der Cosinus ist im II. und im III. Quadranten negativ:\[ x_1 = \pi - \frac{\pi}{4} = \frac{3\pi}{4} \]\[ x_2 = \pi + \frac{\pi}{4} = \frac{5\pi}{4} \]', 'menge(*R(lambda x: cos(x) + sqrt(2)/2))', x=('3*pi/4', '5*pi/4')),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Gleicher Wert, andere Winkel', rechner=False, lernen='p2', lang=True,
  auftrag='Bestimme alle Winkel im Intervall ' + I360 + ' ohne Rechner. Skizziere dazu den Einheitskreis.', teile=[
  t(r'\(\cos\varphi = \cos(500^\circ)\)', r'\(\mathbb{L} = \{140^\circ; 220^\circ\}\)', r'\(500^\circ\) ist eine ganze Umdrehung und \(140^\circ\), also ist \(\varphi_1 = 500^\circ - 360^\circ = 140^\circ\). Gleicher Cosinus heisst gleiche \(x\)-Koordinate:\[ \varphi_2 = 360^\circ - 140^\circ = 220^\circ \]', 'menge(*G(lambda x: cos(x) - cosd(500)))', phi=(140, 220)),
  t(r'\(\tan\varphi = \tan(-38^\circ)\)', r'\(\mathbb{L} = \{142^\circ; 322^\circ\}\)', r'\(-38^\circ\) ' + RAUS + r'. Der Tangens wiederholt sich nach \(180^\circ\):\[ \varphi_1 = -38^\circ + 180^\circ = 142^\circ \]\[ \varphi_2 = 142^\circ + 180^\circ = 322^\circ \]', 'menge(*G(lambda x: tan(x) - tand(-38)))', phi=(142, 322)),
  t(r'\(\sin\varphi = -\sin(25^\circ)\)', r'\(\mathbb{L} = \{205^\circ; 335^\circ\}\)', r'Gesucht sind die Punkte, die gleich weit unter der \(x\)-Achse liegen wie der Punkt zu \(25^\circ\) darüber:\[ \varphi_1 = 180^\circ + 25^\circ = 205^\circ \]\[ \varphi_2 = 360^\circ - 25^\circ = 335^\circ \]', 'menge(*G(lambda x: sin(x) + sind(25)))', phi=(205, 335)),
  t(r'\(\sin\varphi = \cos(72^\circ)\)', r'\(\mathbb{L} = \{18^\circ; 162^\circ\}\)', r'Der Cosinus eines spitzen Winkels ist der Sinus seines Ergänzungswinkels \(90^\circ - 72^\circ = 18^\circ\):\[ \cos(72^\circ) = \sin(18^\circ) \]Damit ist \(\varphi_1 = 18^\circ\). Gleiche Höhe hat auch\[ \varphi_2 = 180^\circ - 18^\circ = 162^\circ \]', 'menge(*G(lambda x: sin(x) - cosd(72)))', phi=(18, 162)),
 ]),

 # ══ Kern: Rechner, Kurve, Intervall ═══════════════════════════════════════════════════════════════
 dict(id='k7', kompetenz=K, stufe='kern', titel='Mit dem Rechner', rechner=True, lernen='p4', lang=True,
  auftrag='Bestimme alle Lösungen im Intervall ' + I360 + ' auf eine Dezimale. Der Rechner steht im Gradmass (DEG).', teile=[
  t(r'\(\sin\varphi = 0.27\)', r'\(\mathbb{L} = \{15.7^\circ; 164.3^\circ\}\)', r'Zuerst der Hauptwert:<br>[[sin⁻¹(0.27)|15.66426685]]<br>Das ist \(\varphi_1\). Auf gleicher Höhe liegt der Punkt zu\[ \varphi_2 \approx 180^\circ - 15.7^\circ = 164.3^\circ \]', 'menge(*G(lambda x: sin(x) - 0.27))', phi=('asin(0.27)', 'pi - asin(0.27)')),
  t(r'\(\cos\varphi = -0.81\)', r'\(\mathbb{L} = \{144.1^\circ; 215.9^\circ\}\)', r'Zuerst der Hauptwert:<br>[[cos⁻¹(-0.81)|144.0959314]]<br>Das ist \(\varphi_1\). Spiegelbildlich zur \(x\)-Achse liegt\[ \varphi_2 \approx 360^\circ - 144.1^\circ = 215.9^\circ \]', 'menge(*G(lambda x: cos(x) + 0.81))', phi=('acos(-0.81)', '2*pi - acos(-0.81)')),
  t(r'\(\tan\varphi = -1.75\)', r'\(\mathbb{L} = \{119.7^\circ; 299.7^\circ\}\)', r'Zuerst der Hauptwert:<br>[[tan⁻¹(-1.75)|-60.2551187]]<br>Dieser Winkel ' + RAUS + r'. Zähle \(180^\circ\) dazu, dann noch einmal:\[ \varphi_1 \approx -60.3^\circ + 180^\circ = 119.7^\circ \]\[ \varphi_2 \approx 119.7^\circ + 180^\circ = 299.7^\circ \]', 'menge(*G(lambda x: tan(x) + 1.75))', phi=('pi - atan(1.75)', '2*pi - atan(1.75)')),
  t(r'\(\sin\varphi = -0.92\)', r'\(\mathbb{L} = \{246.9^\circ; 293.1^\circ\}\)', r'Zuerst der Hauptwert:<br>[[sin⁻¹(-0.92)|-66.92608193]]<br>Dieser Winkel ' + RAUS + r'. Eine Umdrehung weiter ist es derselbe Punkt:\[ \varphi_2 \approx -66.9^\circ + 360^\circ = 293.1^\circ \]Die andere Lösung ist\[ \varphi_1 \approx 180^\circ - (-66.9^\circ) = 246.9^\circ \]Beide liegen unterhalb der \(x\)-Achse, das passt zum negativen Sinus.', 'menge(*G(lambda x: sin(x) + 0.92))', phi=('pi + asin(0.92)', '2*pi - asin(0.92)')),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Rechner im Bogenmass', rechner=True, lernen='p4', lang=True, winkel='rad',
  auftrag='Bestimme alle Lösungen im Intervall ' + I2PI + ' auf zwei Dezimalen. Der Rechner steht im Bogenmass (RAD).', teile=[
  t(r'\(\cos x = 0.73\)', r'\(\mathbb{L} = \{0.75; 5.53\}\)', r'Zuerst der Hauptwert:<br>[[cos⁻¹(0.73)|0.7524743762]]<br>Das ist \(x_1\). Die zweite Lösung liegt spiegelbildlich zur \(x\)-Achse:\[ x_2 = 2\pi - x_1 \approx 5.53 \]', 'menge(*R(lambda x: cos(x) - 0.73))', x=('acos(0.73)', '2*pi - acos(0.73)')),
  t(r'\(\sin x = -0.18\)', r'\(\mathbb{L} = \{3.32; 6.10\}\)', r'Zuerst der Hauptwert:<br>[[sin⁻¹(-0.18)|-0.1809864512]]<br>Negativ, also ausserhalb des Intervalls. Eine Umdrehung sind hier \(2\pi\), eine halbe \(\pi\):\[ x_2 = -0.1810 + 2\pi \approx 6.10 \]\[ x_1 = \pi - (-0.1810) \approx 3.32 \]', 'menge(*R(lambda x: sin(x) + 0.18))', x=('pi + 0.1810', '2*pi - 0.1810')),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Von der Kurve ablesen', rechner=False, lernen='p5', bild=KURVE11, terme=False, lang=True,
  auftrag=r'Das Bild zeigt \(y = \cos\varphi\). Die vertikalen Gitterlinien haben den Abstand \(30^\circ\). Lies ab, für \(-360^\circ \leq \varphi \leq 360^\circ\).', teile=[
  t(r'Alle Lösungen von \(\cos\varphi = -1\)', r'\(\mathbb{L} = \{-180^\circ; 180^\circ\}\)', r'Die Kurve hat ihre Tiefpunkte bei \(-180^\circ\) und bei \(180^\circ\).', 'menge(*G(lambda x: cos(x) + 1, -360, 360, zu=True))', phi=(-180, 180), platz=5),
  t(r'Alle Lösungen von \(\cos\varphi = \frac{1}{2}\)', r'\(\mathbb{L} = \{-300^\circ; -60^\circ; 60^\circ; 300^\circ\}\)', r'Die horizontale Gerade \(y = \frac{1}{2}\) schneidet die Kurve viermal, in jeder Periode von \(360^\circ\) zweimal. Die Lösungen liegen symmetrisch zur \(y\)-Achse.', 'menge(*G(lambda x: cos(x) - 1/2, -360, 360, zu=True))', phi=(-300, -60, 60, 300), werte=dict(y='1/2'), platz=5),
  t(r'Alle Winkel mit \(\cos\varphi \lt 0\)', r'\(\left]-270^\circ; -90^\circ\right[ \cup \left]90^\circ; 270^\circ\right[\)', r'Die Kurve verläuft zwischen den Nullstellen \(-270^\circ\) und \(-90^\circ\) unter der Achse, ebenso zwischen \(90^\circ\) und \(270^\circ\). Bei den Nullstellen selbst ist der Cosinus null, darum sind die Intervalle offen.', "bereich('-2*pi <= x <= 2*pi and cos(x) < 0')", werte=dict(varphi='grad(120)'), platz=8),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='Kurve und Gerade', rechner=False, lernen='p5', bild=KURVE12, terme=False, lang=True,
  auftrag=r'Das Bild zeigt die Sinuskurve und eine Gerade für \(0 \leq x \leq 7\), \(x\) im Bogenmass. Die Gerade schneidet die Achsen auf Gitterlinien. Lies in b auf eine Dezimale ab.', teile=[
  t(r'Welche Gleichung haben die \(x\)-Koordinaten der Schnittpunkte als Lösungen? Schreib sie in der Form \(\sin x = mx + q\).', r'\(\sin x = -\frac{1}{8}x + \frac{1}{2}\)', r'Die Gerade geht durch \((0 \mid \frac{1}{2})\) und \((4 \mid 0)\). Also ist \(q = \frac{1}{2}\) und\[ m = \frac{0 - \frac{1}{2}}{4 - 0} = -\frac{1}{8} \]In den Schnittpunkten haben beide Graphen dieselbe Höhe.', '1/2 - alle(lambda x: sin(x) - 1/2 + x/8, 0, 7)[0]/8', werte=dict(m='-1/8', q='1/2', x='alle(lambda x: sin(x) - 1/2 + x/8, 0, 7)[0]'), platz=8),
  t(r'Lies alle Lösungen dieser Gleichung für \(0 \leq x \leq 7\) ab.', r'\(x_1 \approx 0.5\), \(x_2 \approx 3.0\), \(x_3 \approx 6.0\)', r'Gesucht sind die \(x\)-Koordinaten der drei Schnittpunkte. Von Hand lässt sich diese Gleichung nicht auflösen, weil \(x\) im Sinus und ausserhalb vorkommt.', 'tuple(alle(lambda x: sin(x) - 1/2 + x/8, 0, 7, zu=True))', werte={f'x_{i + 1}': f'alle(lambda x: sin(x) - 1/2 + x/8, 0, 7)[{i}]' for i in range(3)} | dict(x='alle(lambda x: sin(x) - 1/2 + x/8, 0, 7)[0]'), platz=6),
  t(r'Rechts vom Bild gibt es noch weitere Lösungen. Ab welcher Stelle \(x\) kann es keine mehr geben?', r'\(x = 12\)', r'Der Sinus wird nie kleiner als \(-1\). Die Gerade fällt und erreicht diese Höhe bei\[ \frac{1}{2} - \frac{x}{8} = -1 \]\[ \frac{x}{8} = \frac{3}{2} \]\[ x = 12 \]Rechts davon liegt sie unter der ganzen Sinuskurve.', '(1/2 + 1)*8'),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Alle Lösungen', rechner=True, lernen='p6', lang=True,
  auftrag=r'Gib alle Lösungen \(\varphi \in \mathbb{R}\) an, mit \(k \in \mathbb{Z}\). In a und b exakt, in c auf eine Dezimale.', teile=[
  t(r'\(\sin\varphi = -\frac{\sqrt{2}}{2}\)', r'\(\varphi = 225^\circ + k \cdot 360^\circ\) oder \(\varphi = 315^\circ + k \cdot 360^\circ\)', r'\(\sin(45^\circ) = \frac{\sqrt{2}}{2}\), und der Sinus ist im III. und im IV. Quadranten negativ. In einer Umdrehung sind es \(180^\circ + 45^\circ = 225^\circ\) und \(360^\circ - 45^\circ = 315^\circ\). Jede ganze Umdrehung führt wieder zu denselben Punkten.',
    '(allg(lambda x: sin(x) + sqrt(2)/2, 0) + k*360, allg(lambda x: sin(x) + sqrt(2)/2, 1) + k*360, len(G(lambda x: sin(x) + sqrt(2)/2)) == 2)', werte=dict(varphi=['grad(225 + k*360)', 'grad(315 + k*360)', 'grad(225)'])),
  t(r'\(\tan\varphi = -\frac{\sqrt{3}}{3}\)', r'\(\varphi = 150^\circ + k \cdot 180^\circ\)', r'\(\tan(30^\circ) = \frac{\sqrt{3}}{3}\), negativ ist der Tangens im II. und im IV. Quadranten: \(180^\circ - 30^\circ = 150^\circ\) und \(330^\circ\). Diese beiden liegen genau \(180^\circ\) auseinander. Darum genügt eine Formel mit der Periode \(180^\circ\).',
    '(allg(lambda x: tan(x) + sqrt(3)/3, 0) + k*180, gleich(allg(lambda x: tan(x) + sqrt(3)/3, 1), 330))', werte=dict(varphi=['grad(150 + k*180)', 'grad(150)'])),
  t(r'\(\cos\varphi = 0.15\)', r'\(\varphi \approx 81.4^\circ + k \cdot 360^\circ\) oder \(\varphi \approx 278.6^\circ + k \cdot 360^\circ\)', r'Zuerst der Hauptwert:<br>[[cos⁻¹(0.15)|81.37307344]]<br>Die zweite Lösung in der ersten Umdrehung ist \(360^\circ - 81.4^\circ = 278.6^\circ\). Zu beiden kommt \(k \cdot 360^\circ\) dazu. Gleichwertig ist \(\varphi \approx \pm 81.4^\circ + k \cdot 360^\circ\).',
    '(round(allg(lambda x: cos(x) - 0.15, 0), 1) + k*360, round(allg(lambda x: cos(x) - 0.15, 1), 1) + k*360, len(G(lambda x: cos(x) - 0.15)) == 2)', werte=dict(varphi=['acos(0.15) + k*2*pi', '-acos(0.15) + k*2*pi', '2*pi - acos(0.15) + k*2*pi', 'acos(0.15)'])),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Das Intervall entscheidet', rechner=True, lernen='p6', lang=True,
  auftrag='Bestimme alle Lösungen im angegebenen Intervall, in a bis c exakt und in d auf eine Dezimale.', teile=[
  t(r'\(\tan\varphi = -1\) für \(-180^\circ \leq \varphi \leq 180^\circ\)', r'\(\mathbb{L} = \{-45^\circ; 135^\circ\}\)', r'\(\tan(45^\circ) = 1\), also ist \(-45^\circ\) eine Lösung. Im Abstand \(180^\circ\) folgt \(135^\circ\). Die nächsten wären \(-225^\circ\) und \(315^\circ\), beide liegen ausserhalb.', 'menge(*G(lambda x: tan(x) + 1, -180, 180, zu=True))', phi=(-45, 135)),
  t(r'\(2\cos\varphi = \sqrt{3}\) für \(-360^\circ \leq \varphi \leq 0^\circ\)', r'\(\mathbb{L} = \{-330^\circ; -30^\circ\}\)', r'\(\cos\varphi = \frac{\sqrt{3}}{2}\) gilt bei \(30^\circ\) und bei \(330^\circ\). Eine Umdrehung zurück liegen beide im Intervall:\[ 30^\circ - 360^\circ = -330^\circ \]\[ 330^\circ - 360^\circ = -30^\circ \]', 'menge(*G(lambda x: 2*cos(x) - sqrt(3), -360, 0, zu=True))', phi=(-330, -30)),
  t(r'\(\sin x = -\frac{1}{2}\) für \(2\pi \leq x \leq 4\pi\)', r'\(\mathbb{L} = \left\{\frac{19\pi}{6}; \frac{23\pi}{6}\right\}\)', r'In der ersten Umdrehung sind es \(\pi + \frac{\pi}{6} = \frac{7\pi}{6}\) und \(2\pi - \frac{\pi}{6} = \frac{11\pi}{6}\). Das Intervall ist die zweite Umdrehung, darum kommt je \(2\pi\) dazu:\[ x_1 = \frac{7\pi}{6} + 2\pi = \frac{19\pi}{6} \]\[ x_2 = \frac{11\pi}{6} + 2\pi = \frac{23\pi}{6} \]', 'menge(*R(lambda x: sin(x) + 1/2, 2*pi, 4*pi, zu=True))', x=('19*pi/6', '23*pi/6')),
  t(r'\(\sin\varphi = 0.35\) für \(90^\circ \leq \varphi \leq 450^\circ\)', r'\(\mathbb{L} = \{159.5^\circ; 380.5^\circ\}\)', r'Zuerst der Hauptwert:<br>[[sin⁻¹(0.35)|20.48731511]]<br>Dieser Winkel ' + RAUS + r', eine Umdrehung später schon: \(20.5^\circ + 360^\circ = 380.5^\circ\). Die andere Lösung der ersten Umdrehung ist \(180^\circ - 20.5^\circ = 159.5^\circ\), sie liegt im Intervall.', 'menge(*G(lambda x: sin(x) - 0.35, 90, 450, zu=True))', phi=('pi - asin(0.35)', 'asin(0.35) + 2*pi')),
 ]),

 # ══ Kern: zuerst umformen ═════════════════════════════════════════════════════════════════════════
 dict(id='k13', kompetenz=K, stufe='kern', titel='Mehr als eine Umformung', rechner=True, lernen='p7', lang=True, unbekannte=r'\\varphi',
  auftrag='Bestimme alle Lösungen im Intervall ' + I360 + ' auf eine Dezimale.', teile=[
  t(r'\(9\sin\varphi + 1 = 4\sin\varphi + 2\)', r'\(\mathbb{L} = \{11.5^\circ; 168.5^\circ\}\)', r'Behandle \(\sin\varphi\) wie eine Variable:\[ 5\sin\varphi = 1 \]\[ \sin\varphi = 0.2 \][[sin⁻¹(0.2)|11.53695903]]\[ \varphi_2 \approx 180^\circ - 11.5^\circ = 168.5^\circ \]', 'menge(*G(lambda x: 9*sin(x) + 1 - 4*sin(x) - 2))', phi=('asin(0.2)', 'pi - asin(0.2)')),
  t(r'\(\frac{1 - 2\cos\varphi}{3} = 0.5\)', r'\(\mathbb{L} = \{104.5^\circ; 255.5^\circ\}\)', r'\[ 1 - 2\cos\varphi = 1.5 \]\[ \cos\varphi = -0.25 \][[cos⁻¹(-0.25)|104.4775122]]\[ \varphi_2 \approx 360^\circ - 104.5^\circ = 255.5^\circ \]', 'menge(*G(lambda x: (1 - 2*cos(x))/3 - 0.5))', phi=('acos(-0.25)', '2*pi - acos(-0.25)')),
  t(r'\(6 - \frac{\tan\varphi}{2} = 4.9\)', r'\(\mathbb{L} = \{65.6^\circ; 245.6^\circ\}\)', r'\[ \frac{\tan\varphi}{2} = 1.1 \]\[ \tan\varphi = 2.2 \][[tan⁻¹(2.2)|65.55604522]]\[ \varphi_2 \approx 65.6^\circ + 180^\circ = 245.6^\circ \]', 'menge(*G(lambda x: 6 - tan(x)/2 - 4.9))', phi=('atan(2.2)', 'atan(2.2) + pi')),
  t(r'\(2(\sin \varphi + 3) = 5\sin \varphi + 11\)', r'\(\mathbb{L} = \{\,\}\)', r'\[ 2\sin \varphi + 6 = 5\sin \varphi + 11 \]\[ -3\sin \varphi = 5 \]\[ \sin \varphi = -\frac{5}{3} \]Der Sinus ist nie kleiner als \(-1\), also gibt es keine Lösung. Der Rechner meldet bei der Eingabe einen Fehler.', 'menge(*G(lambda x: 2*(sin(x) + 3) - 5*sin(x) - 11))', werte=dict(varphi='1')),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Ein Term in der Klammer', rechner=False, lernen='p7', lang=True,
  auftrag='Bestimme alle Lösungen im angegebenen Intervall exakt.', teile=[
  t(r'\(\cos(\varphi - 70^\circ) = \frac{\sqrt{2}}{2}\) für \(0^\circ \leq \varphi \lt 360^\circ\)', r'\(\mathbb{L} = \{25^\circ; 115^\circ\}\)', r'Setze \(z = \varphi - 70^\circ\). Dann läuft \(z\) von \(-70^\circ\) bis \(290^\circ\). Dort ist \(\cos z = \frac{\sqrt{2}}{2}\) bei \(z = -45^\circ\) und bei \(z = 45^\circ\). Der Winkel \(z = 315^\circ\) liegt schon ausserhalb. Zurück mit \(\varphi = z + 70^\circ\):\[ \varphi_1 = -45^\circ + 70^\circ = 25^\circ \]\[ \varphi_2 = 45^\circ + 70^\circ = 115^\circ \]', 'menge(*G(lambda x: cos(x - grad(70)) - sqrt(2)/2))', phi=(25, 115), werte=dict(varphi=['grad(25)', 'grad(115)'], z=['grad(-45)', 'grad(45)', 'grad(315)'])),
  t(r'\(\tan(3\varphi) = 1\) für \(0^\circ \leq \varphi \lt 180^\circ\)', r'\(\mathbb{L} = \{15^\circ; 75^\circ; 135^\circ\}\)', r'Setze \(z = 3\varphi\). Dann läuft \(z\) von \(0^\circ\) bis \(540^\circ\). Dort ist \(\tan z = 1\) bei \(z = 45^\circ\), \(z = 225^\circ\) und \(z = 405^\circ\). Durch \(3\) teilen gibt drei Lösungen. Wer zuerst teilt und erst dann die Periode addiert, muss auch die Periode teilen: Die Lösungen liegen \(60^\circ\) auseinander.', 'menge(*G(lambda x: tan(3*x) - 1, 0, 180))', phi=(15, 75, 135), werte=dict(z=['grad(45)', 'grad(225)', 'grad(405)'])),
  t(r'\(\sin\left(\frac{\varphi}{4}\right) = \frac{1}{2}\) für \(0^\circ \leq \varphi \lt 360^\circ\)', r'\(\mathbb{L} = \{120^\circ\}\)', r'Setze \(z = \frac{\varphi}{4}\). Dann läuft \(z\) nur von \(0^\circ\) bis \(90^\circ\). Dort ist \(\sin z = \frac{1}{2}\) einzig bei \(z = 30^\circ\), also ist \(\varphi = 4 \cdot 30^\circ = 120^\circ\). Zu \(z = 150^\circ\) gehört \(\varphi = 600^\circ\), das liegt ausserhalb.', 'menge(*G(lambda x: sin(x/4) - 1/2))', werte=dict(varphi=['grad(120)', 'grad(600)'], z=['grad(30)', 'grad(150)'])),
  t(r'\(\sqrt{2} \cdot \sin\left(\frac{\pi}{4} - 2x\right) = 1\) für \(0 \leq x \lt \pi\)', r'\(\mathbb{L} = \left\{0; \frac{3\pi}{4}\right\}\)', r'Setze \(z = \frac{\pi}{4} - 2x\), dann ist \(\sin z = \frac{1}{\sqrt{2}} = \frac{\sqrt{2}}{2}\). Wächst \(x\) von \(0\) bis \(\pi\), so läuft \(z\) rückwärts, von \(\frac{\pi}{4}\) bis \(-\frac{7\pi}{4}\). Dort ist \(z = \frac{\pi}{4}\) oder \(z = -\frac{5\pi}{4}\). Zurück mit \(x = \frac{1}{2}\left(\frac{\pi}{4} - z\right)\):\[ x_1 = \frac{1}{2} \cdot 0 = 0 \]\[ x_2 = \frac{1}{2} \cdot \frac{3\pi}{2} = \frac{3\pi}{4} \]\(z = \frac{3\pi}{4}\) kommt nicht vor, weil \(z\) nie grösser als \(\frac{\pi}{4}\) ist.', 'menge(*R(lambda x: sqrt(2)*sin(pi/4 - 2*x) - 1, 0, pi))', x=('0', '3*pi/4'), werte=dict(z=['pi/4', '-5*pi/4', '3*pi/4'], x=['0', '3*pi/4'])),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Drei Gleichungen, ohne Rechner', rechner=False, lernen='p7', lang=True,
  auftrag='Bestimme alle Lösungen im Intervall ' + I360 + ' exakt.', teile=[
  t(r'\((\tan\varphi + 1)(2\sin\varphi - \sqrt{3}) = 0\)', r'\(\mathbb{L} = \{60^\circ; 120^\circ; 135^\circ; 315^\circ\}\)', r'Ein Produkt ist null, wenn ein Faktor null ist.<br>Erster Faktor: \(\tan\varphi = -1\) bei \(135^\circ\) und \(315^\circ\).<br>Zweiter Faktor: \(\sin\varphi = \frac{\sqrt{3}}{2}\) bei \(60^\circ\) und \(120^\circ\).<br>Bei allen vier Winkeln ist der Tangens definiert.', 'menge(*G(lambda x: (tan(x) + 1)*(2*sin(x) - sqrt(3))))', phi=(60, 120, 135, 315)),
  t(r'\(\sin^2\varphi = \sqrt{3} \cdot \sin\varphi \cdot \cos\varphi\)', r'\(\mathbb{L} = \{0^\circ; 60^\circ; 180^\circ; 240^\circ\}\)', r'Nicht durch \(\sin\varphi\) teilen, der Sinus kann null sein. Alles auf eine Seite bringen und ausklammern:\[ \sin\varphi \cdot (\sin\varphi - \sqrt{3} \cdot \cos\varphi) = 0 \]Aus \(\sin\varphi = 0\) folgt \(0^\circ\) und \(180^\circ\).<br>Aus \(\sin\varphi = \sqrt{3} \cdot \cos\varphi\) folgt \(\tan\varphi = \sqrt{3}\), also \(60^\circ\) und \(240^\circ\). Hier darf man durch \(\cos\varphi\) teilen: Wäre \(\cos\varphi = 0\), so müsste auch \(\sin\varphi = 0\) sein, und beides zugleich gibt es nicht.', 'menge(*G(lambda x: sin(x)**2 - sqrt(3)*sin(x)*cos(x)))', phi=(0, 60, 180, 240), werte=dict(varphi=['0', 'grad(60)', 'pi/2'])),
  t(r'\(\cos\varphi \cdot \tan\varphi = \cos\varphi\)', r'\(\mathbb{L} = \{45^\circ; 225^\circ\}\)', r'Definitionsmenge: Der Tangens ist bei \(90^\circ\) und \(270^\circ\) nicht definiert.\[ \cos\varphi \cdot (\tan\varphi - 1) = 0 \]\(\cos\varphi = 0\) gäbe genau \(90^\circ\) und \(270^\circ\), und die gehören nicht zur Definitionsmenge. Es bleibt \(\tan\varphi = 1\), also \(45^\circ\) und \(225^\circ\).', 'menge(*G(lambda x: cos(x)*tan(x) - cos(x)))', phi=(45, 225), werte=dict(varphi=['grad(45)', 'grad(225)', 'pi/2'])),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Zwei Funktionen in einer Gleichung', rechner=True, lernen='p7', lang=True, unbekannte=r'\\varphi',
  auftrag='Bestimme alle Lösungen, in a auf eine Dezimale, in b und c exakt.', teile=[
  t(r'\(4\sin\varphi - \cos\varphi = 2(\cos\varphi - 3\sin\varphi)\) für \(0^\circ \leq \varphi \lt 360^\circ\)', r'\(\mathbb{L} = \{16.7^\circ; 196.7^\circ\}\)', r'Ausmultiplizieren und nach Sinus und Cosinus ordnen:\[ 4\sin\varphi - \cos\varphi = 2\cos\varphi - 6\sin\varphi \]\[ 10\sin\varphi = 3\cos\varphi \]Durch \(\cos\varphi\) teilen. Das geht, weil Sinus und Cosinus nie zugleich null sind:\[ \tan\varphi = 0.3 \][[tan⁻¹(0.3)|16.69924423]]\[ \varphi_2 \approx 16.7^\circ + 180^\circ = 196.7^\circ \]', 'menge(*G(lambda x: 4*sin(x) - cos(x) - 2*(cos(x) - 3*sin(x))))', phi=('atan(0.3)', 'atan(0.3) + pi')),
  t(r'\(4\sin x \cdot \tan x = \frac{1}{\cos x}\) für \(0 \leq x \lt 2\pi\)', r'\(\mathbb{L} = \left\{\frac{\pi}{6}; \frac{5\pi}{6}; \frac{7\pi}{6}; \frac{11\pi}{6}\right\}\)', r'Definitionsmenge: \(\cos x \neq 0\). Den Tangens ersetzen und mit \(\cos x\) multiplizieren:\[ \frac{4\sin^2 x}{\cos x} = \frac{1}{\cos x} \]\[ \sin^2 x = \frac{1}{4} \]\[ \sin x = \pm\frac{1}{2} \]Der positive Wert gehört zu \(\frac{\pi}{6}\) und \(\frac{5\pi}{6}\), der negative zu \(\frac{7\pi}{6}\) und \(\frac{11\pi}{6}\). Bei allen vier Winkeln ist der Cosinus nicht null.', 'menge(*R(lambda x: 4*sin(x)*tan(x) - 1/cos(x)))', werte=dict(x=['pi/6', '5*pi/6', '7*pi/6', '11*pi/6'])),
  t(r'\(\frac{\cos \varphi - 1}{\sin \varphi} = 0\) für \(0^\circ \leq \varphi \lt 360^\circ\)', r'\(\mathbb{L} = \{\,\}\)', r'Ein Bruch ist null, wenn der Zähler null ist und der Nenner nicht. \(\cos\varphi = 1\) gilt nur bei \(0^\circ\). Dort ist aber auch \(\sin\varphi = 0\), der Bruch ist nicht definiert. Es gibt keine Lösung.', 'menge(*G(lambda x: (cos(x) - 1)/sin(x), nicht=lambda x: abs(sin(x)) < 1e-6))', werte=dict(varphi='0')),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Quadrate', rechner=False, lernen='p7', lang=True,
  auftrag='Bestimme alle Lösungen im Intervall ' + I360 + ' exakt.', teile=[
  t(r'\(3\tan^2\varphi = 1\)', r'\(\mathbb{L} = \{30^\circ; 150^\circ; 210^\circ; 330^\circ\}\)', r'\[ \tan^2\varphi = \frac{1}{3} \]\[ \tan\varphi = \pm\frac{1}{\sqrt{3}} = \pm\frac{\sqrt{3}}{3} \]Der positive Wert gehört zu \(30^\circ\) und \(210^\circ\), der negative zu \(150^\circ\) und \(330^\circ\).', 'menge(*G(lambda x: 3*tan(x)**2 - 1))', phi=(30, 150, 210, 330)),
  t(r'\((2\sin\varphi + 1)^2 = 9\)', r'\(\mathbb{L} = \{90^\circ\}\)', r'Ausmultiplizieren ist nicht nötig. Setze \(u = \sin\varphi\). Die Klammer ist \(3\) oder \(-3\):<br>Aus \(2u + 1 = 3\) folgt \(u = 1\), also \(\varphi = 90^\circ\).<br>Aus \(2u + 1 = -3\) folgt \(u = -2\). So klein wird der Sinus nie.', 'menge(*G(lambda x: (2*sin(x) + 1)**2 - 9))', werte=dict(varphi=['pi/2'], u=['1', '-2'])),
  t(r'\(2\cos^2\varphi + 7\cos\varphi + 3 = 0\)', r'\(\mathbb{L} = \{120^\circ; 240^\circ\}\)', r'Setze \(u = \cos\varphi\):\[ 2u^2 + 7u + 3 = 0 \]\[ (2u + 1)(u + 3) = 0 \]\(u = -3\) ist nicht möglich, der Cosinus liegt zwischen \(-1\) und \(1\). Es bleibt \(\cos\varphi = -\frac{1}{2}\), das gilt bei \(120^\circ\) und \(240^\circ\).', 'menge(*G(lambda x: 2*cos(x)**2 + 7*cos(x) + 3))', phi=(120, 240), werte=dict(u=['-1/2', '-3'])),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Sinus und Cosinus gemischt', rechner=False, lernen='p7', lang=True,
  auftrag='Bestimme alle Lösungen im Intervall ' + I2PI + ' exakt.', teile=[
  t(r'\(2\sin^2 x = 3(1 + \cos x)\)', r'\(\mathbb{L} = \left\{\frac{2\pi}{3}; \pi; \frac{4\pi}{3}\right\}\)', r'Aus \(\sin^2 x + \cos^2 x = 1\) folgt \(\sin^2 x = 1 - \cos^2 x\). Mit \(u = \cos x\):\[ 2(1 - u^2) = 3 + 3u \]\[ 2u^2 + 3u + 1 = 0 \]\[ (2u + 1)(u + 1) = 0 \]Aus \(u = -1\) folgt \(x = \pi\). Aus \(u = -\frac{1}{2}\) folgt \(x = \frac{2\pi}{3}\) oder \(x = \frac{4\pi}{3}\).', 'menge(*R(lambda x: 2*sin(x)**2 - 3*(1 + cos(x))))', werte=dict(u=['-1/2', '-1'])),
  t(r'\(\cos^2 x = \sin^2 x + \sin x + 1\)', r'\(\mathbb{L} = \left\{0; \pi; \frac{7\pi}{6}; \frac{11\pi}{6}\right\}\)', r'Hier bleibt der Sinus stehen, also \(\cos^2 x = 1 - \sin^2 x\). Mit \(u = \sin x\):\[ 1 - u^2 = u^2 + u + 1 \]\[ 2u^2 + u = 0 \]\[ u \cdot (2u + 1) = 0 \]Aus \(u = 0\) folgt \(x = 0\) oder \(x = \pi\). Aus \(u = -\frac{1}{2}\) folgt \(x = \pi + \frac{\pi}{6} = \frac{7\pi}{6}\) oder \(x = 2\pi - \frac{\pi}{6} = \frac{11\pi}{6}\).', 'menge(*R(lambda x: cos(x)**2 - sin(x)**2 - sin(x) - 1))', werte=dict(u=['0', '-1/2'])),
 ]),

 dict(id='k19', kompetenz=K, stufe='kern', titel='Was ist schiefgegangen?', rechner=True, lernen='p4', lang=True,
  auftrag='Jede Rechnung enthält einen Fehler. Nenne ihn und gib die richtige Lösungsmenge im Intervall ' + I360 + ' an, wo nötig auf eine Dezimale.', teile=[
  t(r'Gleichung \(\cos\varphi = 0.83\). «Der Rechner zeigt rund \(33.9^\circ\). Die zweite Lösung ist \(180^\circ\) minus dieser Wert, also \(146.1^\circ\).»', r'Regel des Sinus verwendet, \(\mathbb{L} = \{33.9^\circ; 326.1^\circ\}\)', r'\(180^\circ - \varphi_1\) gehört zum Sinus. Beim Cosinus ist es \(360^\circ - \varphi_1\):\[ \varphi_2 \approx 360^\circ - 33.9^\circ = 326.1^\circ \]Kontrolle: \(\cos(146.1^\circ)\) ist negativ, das passt nicht zu \(0.83\).', 'menge(*G(lambda x: cos(x) - 0.83))', phi=('acos(0.83)', '2*pi - acos(0.83)')),
  t(r'Gleichung \(\tan\varphi = 0.9\). «Der Rechner zeigt \(0.7328\). Die Lösungen sind rund \(0.7^\circ\) und \(180.7^\circ\).»', r'Rechner im Bogenmass, \(\mathbb{L} = \{42.0^\circ; 222.0^\circ\}\)', r'Der Rechner stand im Bogenmass, \(0.7328\) sind Radiant. Im Gradmass:<br>[[tan⁻¹(0.9)|41.9872125]]\[ \varphi_2 \approx 42.0^\circ + 180^\circ = 222.0^\circ \]Schätzen hilft: Ein Tangens nahe bei \(1\) gehört zu einem Winkel nahe bei \(45^\circ\).', 'menge(*G(lambda x: tan(x) - 0.9))', phi=('atan(0.9)', 'atan(0.9) + pi')),
  t(r'Gleichung \(\cos(2\varphi) = -\frac{\sqrt{3}}{2}\). «Es ist \(2\varphi = 150^\circ\) oder \(2\varphi = 210^\circ\). Die Lösungen sind \(75^\circ\) und \(105^\circ\).»', r'Zweite Umdrehung vergessen, \(\mathbb{L} = \{75^\circ; 105^\circ; 255^\circ; 285^\circ\}\)', r'Läuft \(\varphi\) von \(0^\circ\) bis \(360^\circ\), so läuft \(2\varphi\) von \(0^\circ\) bis \(720^\circ\), das sind zwei Umdrehungen. Es fehlen \(2\varphi = 510^\circ\) und \(2\varphi = 570^\circ\). Halbieren gibt die beiden vergessenen Lösungen:\[ \varphi_3 = \frac{510^\circ}{2} = 255^\circ \]\[ \varphi_4 = \frac{570^\circ}{2} = 285^\circ \]', 'menge(*G(lambda x: cos(2*x) + sqrt(3)/2))', phi=(75, 105, 255, 285), platz=25),
 ]),

 dict(id='k20', kompetenz=K, stufe='kern', titel='Nur bestimmte Winkel', rechner=True, lernen='p4', lang=True, unbekannte=r'\\varphi',
  auftrag='Bestimme alle Winkel, die zu den Angaben passen, wo nötig auf eine Dezimale. In c und d ist ' + r'\(0^\circ \leq \varphi \lt 360^\circ\).', teile=[
  t(r'\(\varphi\) ist ein Innenwinkel eines Dreiecks, und es ist \(\sin\varphi = 0.77\).', r'\(\mathbb{L} = \{50.4^\circ; 129.6^\circ\}\)', r'Zuerst der Hauptwert:<br>[[sin⁻¹(0.77)|50.35388885]]\[ \varphi_2 \approx 180^\circ - 50.4^\circ = 129.6^\circ \]Innenwinkel liegen zwischen \(0^\circ\) und \(180^\circ\). Beide Winkel sind also möglich.', 'menge(*G(lambda x: sin(x) - 0.77, 0, 180))', phi=('asin(0.77)', 'pi - asin(0.77)')),
  t(r'Wie in a, und ein anderer Winkel des Dreiecks misst \(65^\circ\).', r'\(\mathbb{L} = \{50.4^\circ\}\)', r'Mit dem stumpfen Winkel wäre die Winkelsumme schon zu gross: \(129.6^\circ + 65^\circ = 194.6^\circ \gt 180^\circ\). Es bleibt der spitze.', 'menge(*[z for z in G(lambda x: sin(x) - 0.77, 0, 180) if z + grad(65) < pi])', platz=10),
  t(r'\(\sin\varphi = -\frac{1}{2}\) und zugleich \(\tan\varphi = \frac{\sqrt{3}}{3}\)', r'\(\mathbb{L} = \{210^\circ\}\)', r'\(\sin\varphi = -\frac{1}{2}\) gilt bei \(210^\circ\) und \(330^\circ\). Der Tangens ist im III. Quadranten positiv, im IV. negativ. Beide Gleichungen erfüllt nur \(210^\circ\).', 'menge(*[z for z in G(lambda x: sin(x) + 1/2) if abs(tan(z) - sqrt(3)/3) < 1e-9])', werte=dict(varphi='grad(210)')),
  t(r'\(\sin \varphi = 0.6\) und zugleich \(\cos \varphi = 0.7\)', r'\(\mathbb{L} = \{\,\}\)', r'Für jeden Winkel gilt \(\sin^2\varphi + \cos^2\varphi = 1\). Hier wäre die Summe \(0.6^2 + 0.7^2 = 0.85\). Der Punkt \((0.7 \mid 0.6)\) liegt nicht auf dem Einheitskreis.', 'menge(*[z for z in G(lambda x: sin(x) - 0.6) if abs(cos(z) - 0.7) < 1e-9])', werte=dict(varphi='1')),
 ]),

 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Rückwärts gedacht', rechner=False, lernen='p2', lang=True,
  auftrag='Die Gleichung hat im Intervall ' + I360 + r' zwei Lösungen \(\varphi_1 \lt \varphi_2\). Der Wert \(c\) ist nicht bekannt. Bestimme beide Winkel.', teile=[
  t(r'\(\sin\varphi = c\) mit \(c \gt 0\), und \(\varphi_2\) ist viermal so gross wie \(\varphi_1\).', r'\(\varphi_1 = 36^\circ\), \(\varphi_2 = 144^\circ\)', r'Bei positivem \(c\) ist \(\varphi_2 = 180^\circ - \varphi_1\), die Summe der beiden Winkel ist also \(180^\circ\):\[ \varphi_1 + 4 \cdot \varphi_1 = 180^\circ \]\[ \varphi_1 = 36^\circ \]\[ \varphi_2 = 180^\circ - 36^\circ = 144^\circ \]', 'paar(sin, lambda p, q, w: w > 0 and q == 4*p)', phi=(36, 144), werte=dict(c='sind(36)')),
  t(r'\(\cos\varphi = c\) mit \(c \lt 0\), und die beiden Winkel unterscheiden sich um \(62^\circ\).', r'\(\varphi_1 = 149^\circ\), \(\varphi_2 = 211^\circ\)', r'Bei negativem \(c\) liegen die beiden Punkte links der \(y\)-Achse, gleich weit über und unter der \(x\)-Achse. Auf dem Bogen liegt \(180^\circ\) genau in der Mitte zwischen ihnen:\[ \varphi_1 = 180^\circ - 31^\circ = 149^\circ \]\[ \varphi_2 = 180^\circ + 31^\circ = 211^\circ \]', 'paar(cos, lambda p, q, w: w < 0 and q - p == 62)', phi=(149, 211), werte=dict(c='cosd(149)')),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Ein Parameter in der Gleichung', rechner=False, lernen='p1', lang=True,
  auftrag=r'Für welche Werte von \(p\) gilt das? Es ist \(0^\circ \leq \varphi \lt 360^\circ\).', teile=[
  t(r'\(3\sin\varphi = p + 1\) hat mindestens eine Lösung.', r'\(-4 \leq p \leq 2\)', r'\(\sin\varphi = \frac{p + 1}{3}\) ist lösbar, wenn die rechte Seite zwischen \(-1\) und \(1\) liegt:\[ -1 \leq \frac{p + 1}{3} \leq 1 \]\[ -3 \leq p + 1 \leq 3 \]\[ -4 \leq p \leq 2 \]', "bereich('abs((p + 1)/3) <= 1', 'p')", werte=dict(varphi='grad(30)', p='0.5')),
  t(r'\(3\sin\varphi = p + 1\) hat genau eine Lösung.', r'\(p = -4\) oder \(p = 2\)', r'Genau eine Lösung gibt es nur, wenn die horizontale Gerade den Kreis berührt, also bei \(\sin\varphi = 1\) oder \(\sin\varphi = -1\). Dann ist \(p + 1 = 3\) oder \(p + 1 = -3\).', '(-3 - 1, 3 - 1, [z for z in range(-8, 9) if len(G(lambda x: 3*sin(x) - z - 1)) == 1] == [-4, 2])', werte=dict(varphi=['pi/2', '-pi/2'], p=['2', '-4'])),
  t(r'\(\cos^2\varphi = p\) hat genau vier Lösungen.', r'\(0 \lt p \lt 1\)', r'Für \(p \gt 0\) ist \(\cos\varphi = \sqrt{p}\) oder \(\cos\varphi = -\sqrt{p}\). Beide Werte geben zwei Lösungen, solange \(\sqrt{p} \lt 1\) ist, also \(p \lt 1\).<br>Bei \(p = 0\) fallen die beiden Geraden zusammen, bei \(p = 1\) berühren sie den Kreis nur noch. In beiden Fällen gibt es nur zwei Lösungen. Für \(p \lt 0\) gibt es keine, denn ein Quadrat ist nie negativ.', "bereich('p > 0 and quadrat4(p)', 'p')", werte=dict(p=['0.25', '0', '1', '-1'], varphi=['acos(0.5)', 'acos(-0.5)'])),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Funktionen im Nenner', rechner=True, lernen='p7', lang=True, unbekannte=r'\\varphi',
  auftrag='Bestimme alle Lösungen im Intervall ' + I360 + ' auf eine Dezimale.', teile=[
  t(r'\(\frac{3}{\cos\varphi} = 10\cos\varphi - 1\)', r'\(\mathbb{L} = \{53.1^\circ; 120.0^\circ; 240.0^\circ; 306.9^\circ\}\)', r'Definitionsmenge: \(\cos\varphi \neq 0\). Setze \(u = \cos\varphi\) und multipliziere mit \(u\):\[ 3 = 10u^2 - u \]\[ 10u^2 - u - 3 = 0 \]\[ (5u - 3)(2u + 1) = 0 \]\(u = 0.6\): [[cos⁻¹(0.6)|53.13010235]] und \(360^\circ - 53.1^\circ = 306.9^\circ\).<br>\(u = -\frac{1}{2}\): \(120^\circ\) und \(240^\circ\).<br>Beide Werte von \(u\) sind nicht null, alle vier Lösungen gelten.', 'menge(*G(lambda x: 3/cos(x) - 10*cos(x) + 1))', phi=('acos(0.6)', 120, 240, '2*pi - acos(0.6)'), werte=dict(u=['0.6', '-1/2'])),
  t(r'\(\tan \varphi = \frac{3}{2\cos \varphi}\)', r'\(\mathbb{L} = \{\,\}\)', r'Definitionsmenge: \(\cos\varphi \neq 0\). Den Tangens ersetzen und mit \(\cos\varphi\) multiplizieren:\[ \frac{\sin \varphi}{\cos \varphi} = \frac{3}{2\cos \varphi} \]\[ \sin \varphi = 1.5 \]Der Sinus ist nie grösser als \(1\). Es gibt keine Lösung.', 'menge(*G(lambda x: tan(x) - 3/(2*cos(x))))', werte=dict(varphi='1')),
 ]),

 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Annähern statt auflösen', rechner=True, lernen='p5', lang=True, terme=False, winkel='rad',
  auftrag=r'Gegeben ist die Gleichung \(10\sin x = x^2\) mit \(x \in \mathbb{R}\) im Bogenmass. Der Rechner steht auf RAD.', teile=[
  t('Wie viele Lösungen hat sie? Skizziere dazu beide Seiten als Graphen und begründe.', r'\(2\) Lösungen<br>' + BILD_V4, r'Die Kurve \(y = 10\sin x\) schwingt zwischen \(-10\) und \(10\), die Parabel \(y = x^2\) ist nie negativ und für \(x \gt \sqrt{10} \approx 3.16\) schon höher als \(10\).<br>Für \(0 \leq x \leq \pi\) ist der Sinus positiv. Die Kurve startet im Ursprung steil, die Parabel flach. Bei \(x = \pi\) ist die Kurve wieder bei null und die Parabel hoch. Zwischen \(0\) und \(\pi\) ist die Sinuskurve nach unten gekrümmt, die Parabel nach oben. Zwei solche Kurven schneiden sich höchstens zweimal: im Ursprung und einmal rechts davon.<br>Links des Ursprungs ist der Sinus bis \(-\pi\) negativ, die Parabel positiv. Noch weiter links ist die Parabel wieder zu hoch.', 'len(alle(lambda x: 10*sin(x) - x*x, -12, 12))', werte=dict(y=['10*sin(x)', 'x**2'], x=['x', 'pi', '4']), platz=55),
  t('Bestimme die grösste Lösung mit einer Wertetabelle auf zwei Dezimalen.', r'\(x \approx 2.48\)', r'Betrachte den Unterschied \(d(x) = 10\sin x - x^2\) in einer Tabelle mit immer kleinerer Schrittweite:<br>\(d(2) \approx 5.09\) und \(d(3) \approx -7.59\), die Lösung liegt also zwischen \(2\) und \(3\).<br>\(d(2.4) \approx 0.99\) und \(d(2.5) \approx -0.27\)<br>\(d(2.47) \approx 0.12\) und \(d(2.48) \approx -0.01\)<br>\(d(2.475) \approx 0.06\)<br>Das Vorzeichen wechselt zwischen \(2.475\) und \(2.48\). Gerundet ist das \(2.48\).', 'alle(lambda x: 10*sin(x) - x*x, -12, 12)[-1]', werte=dict(d='lambda x: 10*sin(x) - x*x')),
 ]),

 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Links und rechts dieselbe Funktion', rechner=False, lernen='p2', lang=True,
  auftrag='Bestimme alle Lösungen exakt. Überlege am Einheitskreis, wann zwei verschiedene Winkel denselben Wert haben.', teile=[
  t(r'\(\cos(\varphi + 40^\circ) = \cos\varphi\) für \(0^\circ \leq \varphi \lt 360^\circ\)', r'\(\mathbb{L} = \{160^\circ; 340^\circ\}\)', r'Zwei Winkel haben denselben Cosinus, wenn sie zum selben Punkt gehören oder spiegelbildlich zur \(x\)-Achse liegen. Derselbe Punkt ist unmöglich, die Winkel unterscheiden sich um \(40^\circ\). Es bleibt\[ \varphi + 40^\circ = -\varphi + k \cdot 360^\circ \]\[ 2\varphi = -40^\circ + k \cdot 360^\circ \]\[ \varphi = -20^\circ + k \cdot 180^\circ \]Mit \(k = 1\) und \(k = 2\) liegen die Lösungen im Intervall.', 'menge(*G(lambda x: cos(x + grad(40)) - cos(x)))', phi=(160, 340), werte=dict(k=['1', '2'])),
  t(r'\(\sin(3\varphi) = \sin\varphi\) für \(0^\circ \leq \varphi \lt 180^\circ\)', r'\(\mathbb{L} = \{0^\circ; 45^\circ; 135^\circ\}\)', r'Zwei Winkel haben denselben Sinus, wenn sie zum selben Punkt gehören oder spiegelbildlich zur \(y\)-Achse liegen.<br>Erster Fall: \(3\varphi = \varphi + k \cdot 360^\circ\), also \(\varphi = k \cdot 180^\circ\). Im Intervall liegt nur \(0^\circ\).<br>Zweiter Fall: \(3\varphi = 180^\circ - \varphi + k \cdot 360^\circ\), also \(\varphi = 45^\circ + k \cdot 90^\circ\). Im Intervall liegen \(45^\circ\) und \(135^\circ\).', 'menge(*G(lambda x: sin(3*x) - sin(x), 0, 180))', phi=(0, 45, 135), werte=dict(k=['0', '1'])),
 ]),

 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Weg am Hang', rechner=True, lernen='p8', bild=BILD_A1, lang=True, unbekannte='varphi',
  auftrag=r'Ein gleichmässig geneigter Hang steigt in seiner steilsten Richtung mit \(40\,\%\) an. Ein gerader Weg weicht auf der Karte um den Winkel \(\varphi\) von dieser Richtung ab, gemessen im Uhrzeigersinn, \(0^\circ \leq \varphi \lt 360^\circ\). Seine Steigung ist dann \(s = 0.4 \cdot \cos\varphi\). Ein negatives \(s\) bedeutet Gefälle. Runde auf eine Dezimale.', teile=[
  t(r'In welchen Richtungen \(\varphi\) steigt ein Weg mit \(14\,\%\)?', r'\(\mathbb{L} = \{69.5^\circ; 290.5^\circ\}\)', r'\[ 0.4 \cdot \cos\varphi = 0.14 \]\[ \cos\varphi = 0.35 \][[cos⁻¹(0.35)|69.51268489]]\[ \varphi_2 \approx 360^\circ - 69.5^\circ = 290.5^\circ \]Der eine Weg führt nach rechts den Hang hinauf, der andere nach links.', 'menge(*G(lambda x: 0.4*cos(x) - 0.14))', phi=('acos(0.35)', '2*pi - acos(0.35)')),
  t(r'In welchen Richtungen fällt ein Weg mit \(26\,\%\)?', r'\(\mathbb{L} = \{130.5^\circ; 229.5^\circ\}\)', r'Gefälle heisst \(s = -0.26\):\[ 0.4 \cdot \cos\varphi = -0.26 \]\[ \cos\varphi = -0.65 \][[cos⁻¹(-0.65)|130.5416019]]\[ \varphi_2 \approx 360^\circ - 130.5^\circ = 229.5^\circ \]', 'menge(*G(lambda x: 0.4*cos(x) + 0.26))', phi=('acos(-0.65)', '2*pi - acos(-0.65)')),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Mondphasen', rechner=True, lernen='p8', lang=True, unbekannte='t', terme=False,
  auftrag=r'Von Neumond zu Neumond vergehen \(29.5\) Tage. Von der Erde aus gesehen wächst in dieser Zeit der Winkel \(\varphi\) zwischen den Richtungen zur Sonne und zum Mond von \(0^\circ\) auf \(360^\circ\), in einem einfachen Modell gleichmässig. Der beleuchtete Anteil der Mondscheibe ist dann \(a = \frac{1 - \cos\varphi}{2}\). Runde auf eine Dezimale.', teile=[
  t(r'Zu welchen beiden Zeitpunkten zwischen zwei Neumonden sind \(92\,\%\) der Mondscheibe beleuchtet? Gib die Tage seit Neumond an.', r'nach \(12.1\) und nach \(17.4\) Tagen', r'\[ \frac{1 - \cos\varphi}{2} = 0.92 \]\[ \cos\varphi = -0.84 \][[cos⁻¹(-0.84)|147.1401196]]<br>Die zweite Lösung ist \(\varphi_2 \approx 360^\circ - 147.1^\circ = 212.9^\circ\). Umrechnen in Tage:\[ t_1 \approx \frac{147.1}{360} \cdot 29.5 \approx 12.1 \]\[ t_2 \approx \frac{212.9}{360} \cdot 29.5 \approx 17.4 \]Dazwischen, nach knapp \(15\) Tagen, ist Vollmond.', 'tuple(z*29.5 for z in alle(lambda s: (1 - cos(2*pi*s))/2 - 0.92, 0, 1))', phi=('acos(-0.84)', '2*pi - acos(-0.84)'), werte=dict(t_1='acos(-0.84)/(2*pi)*29.5', t_2='29.5 - acos(-0.84)/(2*pi)*29.5')),
  t(r'Der Mond nimmt ab und ist noch zu \(25\,\%\) beleuchtet. Wie viele Tage sind seit Neumond vergangen?', r'\(24.6\) Tage', r'\[ \frac{1 - \cos\varphi}{2} = 0.25 \]\[ \cos\varphi = \frac{1}{2} \]Das gilt bei \(60^\circ\) und bei \(300^\circ\). Bei \(60^\circ\) nimmt der Mond noch zu, gesucht ist also \(300^\circ\):\[ \frac{300}{360} \cdot 29.5 \approx 24.6 \]', '[z*29.5 for z in alle(lambda s: (1 - cos(2*pi*s))/2 - 0.25, 0, 1) if z > 0.5][0]', werte=dict(varphi='grad(300)')),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Zwei Filter', rechner=True, lernen='p8', lang=True, unbekannte='varphi',
  auftrag=r'Licht geht durch zwei Polarisationsfilter. Sind sie um den Winkel \(\varphi\) gegeneinander verdreht, so ist die Helligkeit dahinter \(I = I_0 \cdot \cos^2\varphi\). Dabei ist \(I_0\) die grösste mögliche Helligkeit.', teile=[
  t(r'Bei welchen Winkeln mit \(0^\circ \leq \varphi \leq 180^\circ\) bleiben \(30\,\%\) der Helligkeit \(I_0\)? Runde auf eine Dezimale.', r'\(\mathbb{L} = \{56.8^\circ; 123.2^\circ\}\)', r'\[ \cos^2\varphi = 0.3 \]\[ \cos\varphi = \pm\sqrt{0.3} \]Beide Vorzeichen gelten:<br>[[cos⁻¹(√(0.3))|56.78908924]]<br>[[cos⁻¹(-√(0.3))|123.2109108]]<br>Zwischen \(0^\circ\) und \(180^\circ\) gibt es zu jedem Cosinus nur einen Winkel.', 'menge(*G(lambda x: cos(x)**2 - 0.3, 0, 180, zu=True))'),
  t(r'Der zweite Filter wird einmal ganz herumgedreht, \(0^\circ \leq \varphi \lt 360^\circ\). Bei welchen Winkeln ist es genau halb so hell wie \(I_0\)?', r'\(\mathbb{L} = \{45^\circ; 135^\circ; 225^\circ; 315^\circ\}\)', r'\[ \cos^2\varphi = \frac{1}{2} \]\[ \cos\varphi = \pm\frac{1}{\sqrt{2}} = \pm\frac{\sqrt{2}}{2} \]Der positive Wert gehört zu \(45^\circ\) und \(315^\circ\), der negative zu \(135^\circ\) und \(225^\circ\).', 'menge(*G(lambda x: cos(x)**2 - 1/2))'),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Ballwurf in der Halle', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Eine Maschine wirft Bälle vom Hallenboden aus unter dem Winkel \(\alpha\) schräg nach oben, \(0^\circ \lt \alpha \lt 90^\circ\). Ohne Luftwiderstand landet ein Ball nach \(w = 40 \cdot \sin(2\alpha)\) Metern wieder auf dem Boden. Unterwegs steigt er höchstens \(h = 20 \cdot \sin^2\alpha\) Meter hoch. Runde auf eine Dezimale.', teile=[
  t(r'Bei welchen Winkeln landet der Ball nach \(25\text{ m}\)?', r'\(\alpha_1 \approx 19.3^\circ\), \(\alpha_2 \approx 70.7^\circ\)', r'\[ \sin(2\alpha) = \frac{25}{40} = 0.625 \][[sin⁻¹(0.625)|38.68218745]]<br>\(2\alpha\) läuft von \(0^\circ\) bis \(180^\circ\), also gilt auch \(2\alpha \approx 180^\circ - 38.7^\circ = 141.3^\circ\). Halbieren gibt die beiden Winkel.', 'tuple(degrees(z) for z in alle(lambda x: 40*sin(2*x) - 25, 0, pi/2))', werte=dict(alpha=['asin(0.625)/2', 'pi/2 - asin(0.625)/2'], alpha_1='asin(0.625)/2', alpha_2='pi/2 - asin(0.625)/2')),
  t(r'Die Halle ist \(8\text{ m}\) hoch. Welcher der beiden Winkel ist brauchbar, und wie hoch fliegt der Ball dann?', r'\(\alpha_1 \approx 19.3^\circ\), Höhe \(2.2\text{ m}\)<br>' + BILD_A4, r'Mit drei Dezimalen sind die Winkel \(19.341^\circ\) und \(70.659^\circ\). Beide in die Formel für \(h\) einsetzen:<br>[[20sin(19.341)²|2.193732054]]<br>[[20sin(70.659)²|17.80626795]]<br>Mit dem grösseren Winkel würde der Ball gegen die Decke fliegen.', '[(degrees(z), 20*sin(z)**2) for z in alle(lambda x: 40*sin(2*x) - 25, 0, pi/2) if 20*sin(z)**2 < 8][0]', werte=dict(alpha_1='asin(0.625)/2')),
  t(r'Wie weit kommt ein Ball in dieser Halle höchstens, ohne die Decke zu berühren?', r'knapp \(39.2\text{ m}\)', r'Gerade noch bis zur Decke:\[ 20 \cdot \sin^2\alpha = 8 \]\[ \sin\alpha = \sqrt{0.4} \][[sin⁻¹(√(0.4))|39.23152048]]<br>Der negative Wert der Wurzel fällt weg, weil \(\alpha\) spitz ist. Ohne Decke wäre \(45^\circ\) am besten, bis dahin nimmt die Weite zu. Am weitesten fliegt der Ball also bei einem Winkel knapp unter \(39.23^\circ\):<br>[[40sin(2×39.23152048)|39.19183588]]', 'max(40*sin(2*x) for x in [i*pi/2/90000 for i in range(90001)] if 20*sin(x)**2 < 8)', werte=dict(alpha='asin(sqrt(0.4))')),
 ]),
]

HILFEN = dict(alle=alle, G=G, R=R, allg=allg, anzahl=anzahl, paar=paar, bild_zu=bild_zu, degrees=degrees,
              quadrat4=lambda p: p < 4 and anzahl(lambda x: cos(x) ** 2 - p, n=900) == 'vier')
