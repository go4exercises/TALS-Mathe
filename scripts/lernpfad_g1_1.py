r"""Lernpfad 1.1 Grundlagen (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 1.1 wiederholen.
Abgrenzung: Hier geht es darum, den Aufbau eines Terms zu sehen und beim Auswerten und Umformen zu beachten. Rechnen nur mit Zahlen,
Beträge und Intervalle gehören zu 1.2, Klammer mal Klammer, Faktorisieren und Bruchterme zu 1.3, Potenz- und Wurzelgesetze zu 1.4.
"""
import ast
import random
from fractions import Fraction
from math import hypot, sqrt

from lernpfad_bild import BLAU, GRAU, ORANGE, SCHWARZ, Raum, figur, kreis, name, schrift, strecke, tafel, vieleck

PRAES, TS = 'praesentationen/terme-strukturen.html', 'grundlagen/g1-1-grundlagen.html'
SEITE = dict(datei='lernpfade/arithmetik-grundlagen.html', nr='1.1', titel='Grundlagen', matrix='g1', nav='g1-1',
             lead='26 Aufgaben mit 90 Teilaufgaben, vom Namen eines Terms bis zu Formeln aus Alltag und Technik. Zu jeder Aufgabe gibt es '
                  'das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Mit negativen Zahlen, einfachen Brüchen und Prozenten rechnen, Quadratzahlen und ihre Wurzeln kennen, zum Beispiel \((-3) \cdot 4 = -12\) '
                       r'und \(\sqrt{49} = 7\). Für eine Aufgabe zusätzlich Intervalle wie \(\left]-\infty; 6\right]\) lesen.',
             vorlink=[('Themenseite Zahlen und Grundoperationen', 'grundlagen/g1-2-zahlen-grundoperationen.html'), ('Intervalle', 'grundlagen/g1-2-zahlen-grundoperationen.html#typen')],
             einstieg=[('der Präsentation', PRAES), ('der Themenseite 1.1', TS)],
             themen=[('Name und Strukturbaum', PRAES + '#thema=1'), ('Reihenfolge und Klammern', PRAES + '#thema=2'),
                     ('Erlaubte Werte', 'grundlagen/g3-1-grundlagen.html#bereiche'), ('Gleichartige Glieder', PRAES + '#thema=3'),
                     ('Rechengesetze und Flächen', TS + '#theorie'), ('Was sich verteilen lässt', PRAES + '#thema=8'),
                     ('Teilterme als Ganzes', PRAES + '#thema=10')],
             kurz=['Strukturen erkennen und nutzen'],
             anwendung='Hier stecken die Terme in Figuren, Preisen und Formeln. Achte darauf, was zu einem Ganzen zusammengehört.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[95], vertiefung=[25], zusatz=[15], anwendung=35)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '1.1-1'): 67, ('vertiefung', '1.1-1'): 10, ('zusatz', '1.1-1'): 3, ('anwendung', ''): 10}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

K = '1.1-1'


# ── Hilfen für pruefung: Sie lesen den Term der Aufgabe, nicht das Resultat ──────────────────────
def lies(term):
    return ast.parse(term.replace(' ', ''), mode='eval').body


def art(term):
    """Name eines Terms nach der letzten Operation."""
    k = lies(term)
    if isinstance(k, ast.Call):
        return {'sqrt': 'Wurzel'}[k.func.id]
    return {ast.Add: 'Summe', ast.Sub: 'Differenz', ast.Mult: 'Produkt', ast.Div: 'Quotient', ast.Pow: 'Potenz'}[type(k.op)]


def werte_von(*terme):
    """Werte der Terme an zufälligen positiven Stellen; None, wo ein Term nicht definiert ist."""
    namen = sorted({k.id for t_ in terme for k in ast.walk(lies(t_)) if isinstance(k, ast.Name)} - {'sqrt', 'abs'})
    zufall = random.Random(11)
    for _ in range(40):
        env = {n: zufall.uniform(0.2, 9) for n in namen}
        yield [eval(t_, dict(sqrt=sqrt, abs=abs), env) for t_ in terme]


def gleichwert(a, b):
    return all(abs(x - y) < 1e-9 * max(1, abs(x), abs(y)) for x, y in werte_von(a, b))


def gw(a, b):
    return 'gleichwertig' if gleichwert(a, b) else 'nicht gleichwertig'


def passt(a, b):
    return 'passt' if gleichwert(a, b) else 'passt nicht'


def gesetz(vorher, nachher):
    """Welches Gesetz macht aus dem ersten Term den zweiten?"""
    if not gleichwert(vorher, nachher):
        return 'keines, die Umformung ist falsch'
    a, b = lies(vorher), lies(nachher)
    flach = lambda k, op: flach(k.left, op) + flach(k.right, op) if isinstance(k, ast.BinOp) and type(k.op) is op else [ast.dump(k)]
    if type(a.op) is type(b.op) and (ast.dump(a.left), ast.dump(a.right)) == (ast.dump(b.right), ast.dump(b.left)):
        return 'Kommutativgesetz'
    if type(a.op) is type(b.op) and flach(a, type(a.op)) == flach(b, type(a.op)):
        return 'Assoziativgesetz'
    return 'Distributivgesetz'


BAEUME = {'Baum A': '(4 - n)/3', 'Baum B': '4 - n/3', 'Baum C': '4/(3 - n)', 'Baum D': '4/3 - n'}


def baum_zu(term):
    return next(n for n, t_ in BAEUME.items() if ast.dump(lies(t_)) == ast.dump(lies(term)))


R = r'\mathbb{R}'
MENGEN = [(rf'\({R}\)', lambda x: True), (rf'\({R} \setminus \{{6\}}\)', lambda x: x != 6), (rf'\({R} \setminus \{{0; 6\}}\)', lambda x: x not in (0, 6)),
          (rf'\({R} \setminus \{{-1; 6\}}\)', lambda x: x not in (-1, 6)), (r'\(\left]-\infty; 6\right]\)', lambda x: x <= 6),
          (r'\(\left[6; +\infty\right[\)', lambda x: x >= 6), (r'\(\left]6; +\infty\right[\)', lambda x: x > 6)]


def defmenge(term):
    """Der Eintrag aus MENGEN, der genau die Zahlen enthält, für die sich der Term berechnen lässt."""
    def geht(x):
        try:
            eval(term, dict(sqrt=sqrt), dict(x=x))
            return True
        except (ValueError, ZeroDivisionError):
            return False
    stellen = [i / 4 for i in range(-80, 81)]
    return next(n for n, f in MENGEN if all(f(x) == geht(x) for x in stellen))


def wert_oder(term, **env):
    try:
        return eval(term, dict(abs=abs, sqrt=sqrt), env)
    except (ValueError, ZeroDivisionError):
        return 'nicht definiert'


def wie_oft(f, g):
    """Für wie viele Zahlen haben zwei Terme (höchstens zweiten Grades) denselben Wert? Aus drei Stellen exakt gerechnet."""
    d = lambda x: Fraction(eval(f, {}, dict(x=Fraction(x)))) - Fraction(eval(g, {}, dict(x=Fraction(x))))
    c, a2 = d(0), (d(1) + d(-1)) / 2 - d(0)
    b = (d(1) - d(-1)) / 2
    if a2 == b == c == 0:
        return 'für alle Zahlen gleich'
    if a2 == 0:
        return 'für genau eine Zahl gleich' if b else 'nie gleich'
    return {0: 'für genau eine Zahl gleich'}.get(b * b - 4 * a2 * c, 'nie gleich' if b * b < 4 * a2 * c else 'für genau zwei Zahlen gleich')


def groesster(*zahlen):
    """Grösster Wert, der sich aus den Zahlen mit + − · : und Klammern bilden lässt (jede genau einmal)."""
    def alle(l):
        if len(l) == 1:
            yield l[0]
        for i in range(len(l)):
            for j in range(len(l)):
                if i != j:
                    rest = [z for k, z in enumerate(l) if k not in (i, j)]
                    for w in (l[i] + l[j], l[i] - l[j], l[i] * l[j], *([l[i] / l[j]] if l[j] else [])):
                        yield from alle([*rest, w])
    return int(max(alle([Fraction(z) for z in zahlen])))


HILFEN = dict(art=art, gw=gw, passt=passt, gesetz=gesetz, baum_zu=baum_zu, defmenge=defmenge, wert_oder=wert_oder, wie_oft=wie_oft, groesster=groesster)


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
def baum(term, dx=44, dy=46, rand=20):
    """Strukturbaum eines Terms, aus dem Python-Ausdruck gezeichnet: oben die letzte Operation, unten Zahlen und Variablen."""
    zeichen = {ast.Add: '+', ast.Sub: '−', ast.Mult: '·', ast.Div: ':', ast.Pow: '^'}
    blaetter, tief, knoten, linien = [], [0], [], []

    def geh(k, stufe):
        tief[0] = max(tief[0], stufe)
        if isinstance(k, ast.BinOp):
            links, rechts = geh(k.left, stufe + 1), geh(k.right, stufe + 1)
            x = (links[0] + rechts[0]) / 2
            linien.extend(((x, stufe), e) for e in (links, rechts))
            knoten.append((x, stufe, zeichen[type(k.op)], stufe == 0))
        else:
            x = len(blaetter)
            blaetter.append(k)
            knoten.append((x, stufe, str(k.value) if isinstance(k, ast.Constant) else k.id, None))
        return x, stufe
    geh(lies(term), 0)
    X, Y = (lambda x: rand + dx * x), (lambda s: rand + dy * s)
    blatt = {(x, s) for x, s, _, oben in knoten if oben is None}
    teile = []
    for (a, b), (c, d) in linien:                                # vor einem Blatt aufhören, damit die Linie die Schrift nicht berührt
        x1, y1, x2, y2 = X(a), Y(b), X(c), Y(d)
        k = 1 - 14 / hypot(x2 - x1, y2 - y1) if (c, d) in blatt else 1
        teile.append(strecke(x1, y1, x1 + k * (x2 - x1), y1 + k * (y2 - y1), GRAU, 1.5))
    for x, s, text, oben in knoten:
        if oben is None:
            teile.append(name(X(x), Y(s) + 6, text, SCHWARZ, 17) if text.isalpha() else schrift(X(x), Y(s) + 6, text, SCHWARZ, 16, stil='font-weight="400"'))
        else:
            farbe = ORANGE if oben else BLAU
            teile += [kreis(X(x), Y(s), 14, farbe, 1.8, '#fff'), schrift(X(x), Y(s) + {'^': 10, '·': 9}.get(text, 6), text, farbe, 26 if text == '·' else 18, stil='font-weight="700"')]
    worte = {'+': 'plus', '−': 'minus', '·': 'mal', ':': 'geteilt', '^': 'hoch'}
    reihe = '; '.join(f'Ebene {s + 1}: ' + ', '.join(worte.get(z, z) for x, st, z, _ in sorted(knoten) if st == s) for s in range(tief[0] + 1))
    return figur(f'Strukturbaum von oben nach unten, je Ebene von links nach rechts. {reihe}', X(len(blaetter) - 1) + rand, Y(tief[0]) + rand, *teile)


def ecke():
    """Fläche: Rechteck 3x mal x + 2, oben rechts fehlt ein Rechteck x mal 2 (gezeichnet mit x = 3)."""
    e, x, x0, y0 = 26, 3, 66, 26
    P = lambda a, b: (x0 + a * e, y0 + (x + 2 - b) * e)
    ecken = [P(0, 0), P(3 * x, 0), P(3 * x, x), P(2 * x, x), P(2 * x, x + 2), P(0, x + 2)]
    rest = [P(2 * x, x + 2), P(3 * x, x + 2), P(3 * x, x)]
    return figur('Fläche mit sechs Ecken und lauter rechten Winkeln: ein Rechteck mit der Breite 3x und der Höhe x plus 2, bei dem oben rechts '
                 'ein Rechteck mit der Breite x und der Höhe 2 fehlt.', x0 + 3 * x * e + 34, y0 + (x + 2) * e + 30,
                 vieleck(ecken, BLAU, 2, '#e8f0fa'), *[strecke(*a, *b, GRAU, 1.4, '5 4') for a, b in zip(rest, rest[1:])],
                 name(P(1.5 * x, 0)[0], P(0, 0)[1] + 22, '3x', SCHWARZ, 17),
                 name(P(0, 0)[0] - 10, P(0, 2.5)[1] + 5, 'x + 2', SCHWARZ, 17, 'end'),
                 name(P(2.5 * x, 0)[0], P(0, x + 2)[1] - 8, 'x', SCHWARZ, 17), schrift(P(3 * x, 0)[0] + 13, P(0, x + 1)[1] + 6, '2', SCHWARZ, 16))


def fachwerk():
    """Träger mit 1, 2 und 3 quadratischen Feldern, jedes mit einer Diagonale."""
    s, x0, y0, teile = 46, 14, 14, []
    for n in (1, 2, 3):
        stab = [(i, 0, i, 1) for i in range(n + 1)] + [z for i in range(n) for z in ((i, 0, i + 1, 0), (i, 1, i + 1, 1), (i, 1, i + 1, 0))]
        teile += [strecke(x0 + a * s, y0 + b * s, x0 + c * s, y0 + d * s, BLAU, 2.6) for a, b, c, d in stab]
        teile += [kreis(x0 + i * s, y0 + j * s, 3.4, SCHWARZ, 1, SCHWARZ) for i in range(n + 1) for j in (0, 1)]
        teile.append(name(x0 + n * s / 2, y0 + s + 26, f'n = {n}', SCHWARZ, 15))
        x0 += n * s + 26
    return figur('Drei Träger aus Stäben mit einem, zwei und drei quadratischen Feldern nebeneinander. Benachbarte Felder teilen sich den Stab dazwischen, '
                 'in jedem Feld liegt eine Diagonale.', x0 - 12, y0 + s + 38, *teile)


def hochbeet():
    """Quader mit quadratischem Boden x mal x und Höhe h."""
    r = Raum((62, 104), 100, 45, 0.5)
    q = (1.3, 1.3, 0.62)
    m = lambda a, b: tuple((u + v) / 2 for u, v in zip(r.p(*a), r.p(*b)))
    unten, rechts, hoch = m((q[0], 0, 0), (q[0], q[1], 0)), m((q[0], q[1], 0), (0, q[1], 0)), m((0, q[1], 0), (0, q[1], q[2]))
    return figur('Schrägbild eines Kastens. Der Boden ist ein Quadrat mit der Seite x, die Höhe ist h.', 226, 186, r.quader(*q),
                 name(unten[0], unten[1] + 20, 'x', SCHWARZ, 17), name(rechts[0] + 13, rechts[1] + 12, 'x', SCHWARZ, 17), name(hoch[0] + 13, hoch[1] + 5, 'h', SCHWARZ, 17))


def balken():
    """Derselbe Querschnitt hochkant (Breite b, Höhe h = 3b) und flach, auf gleicher Unterlage."""
    b, boden = 38, 134
    r = lambda x, br, ho: vieleck([(x, boden - ho), (x + br, boden - ho), (x + br, boden), (x, boden)], BLAU, 2, '#e8f0fa')
    return figur('Zwei gleich grosse rechteckige Querschnitte eines Balkens. Links steht er hochkant, Breite b und Höhe h, die Höhe ist dreimal so gross wie die Breite. '
                 'Rechts liegt er flach.', 290, 178, strecke(10, boden, 280, boden, GRAU, 1.4), r(50, b, 3 * b), r(150, 3 * b, b),
                 name(50 + b / 2, boden + 19, 'b', SCHWARZ, 17), name(38, boden - 1.5 * b + 5, 'h', SCHWARZ, 17),
                 schrift(50 + b / 2, boden + 38, 'hochkant', GRAU, 14), schrift(150 + 1.5 * b, boden + 38, 'flach', GRAU, 14))


BAUM_K3 = '(a - 6)**2 + 3*b'

AUFGABEN = [

 # ══ Kern (18 Aufgaben, 67 Teile) ══════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Summe, Produkt oder etwas anderes?', rechner=False, lernen='p1',
  auftrag='Bestimme die Art des Terms, so wie er dasteht. Massgebend ist die Operation, die zuletzt ausgeführt wird. Eine Art darf mehrmals oder gar nicht vorkommen.',
  auswahl=['Summe', 'Differenz', 'Produkt', 'Quotient', 'Potenz', 'Wurzel'], teile=[
  t(r'\(9 - 2y\)', 'Differenz', r'Punkt vor Strich: Zuerst \(2 \cdot y\), zuletzt wird subtrahiert. Die letzte Operation gibt dem Term den Namen.', "art('9 - 2*y')"),
  t(r'\(3(m + 8)\)', 'Produkt', r'Zuerst die Klammer, zuletzt mal \(3\). Der Malpunkt vor der Klammer ist weggelassen.', "art('3*(m + 8)')"),
  t(r'\(7a + b : 4\)', 'Summe', r'\(7 \cdot a\) und \(b : 4\) sind beide Punktrechnungen und kommen vor dem Plus.', "art('7*a + b/4')"),
  t(r'\((5 - 2k)^2\)', 'Potenz', r'Die Differenz steht in der Klammer und wird zuerst gerechnet. Zuletzt wird quadriert.', "art('(5 - 2*k)**2')"),
  t(r'\(\sqrt{t^2 + 11}\)', 'Wurzel', r'Auch das Wurzelzeichen klammert: Zuerst die Summe \(t^2 + 11\), zuletzt die Wurzel.', "art('sqrt(t**2 + 11)')"),
 ]),

 dict(id='k2', kompetenz=K, stufe='kern', titel='Vier Bäume', rechner=False, lernen='p1',
  auftrag='Welcher Strukturbaum gehört zum Term? Ein Baum darf mehrmals oder gar nicht vorkommen.',
  bild=tafel([(n, baum(t_)) for n, t_ in BAEUME.items()], 4, 120), auswahl=list(BAEUME), teile=[
  t(r'\(\displaystyle 4 - \frac{n}{3}\)', 'Baum B', r'Zuletzt wird subtrahiert, also steht das Minus zuoberst. Links hängt \(4\), rechts der Quotient \(n : 3\).', "baum_zu('4 - n/3')"),
  t(r'\(\displaystyle \frac{4 - n}{3}\)', 'Baum A', r'Zuletzt wird durch \(3\) geteilt. Links hängt der ganze Zähler \(4 - n\).', "baum_zu('(4 - n)/3')"),
  t(r'\(\displaystyle \frac{4}{3} - n\)', 'Baum D', r'Zuletzt wird subtrahiert. Links hängt der Quotient \(4 : 3\), rechts \(n\).', "baum_zu('4/3 - n')"),
  t(r'\((4 - n) : 3\)', 'Baum A', 'Das ist derselbe Term wie in b). Was der Bruchstrich ohne Klammer zeigt, braucht beim Doppelpunkt eine Klammer.', "baum_zu('(4 - n)/3')"),
 ]),

 dict(id='k3', kompetenz=K, stufe='kern', titel='Vom Baum zum Term und zurück', rechner=False, lernen='p1', karo=60,
  auftrag=r'Das Bild zeigt den Strukturbaum eines Terms. Das Zeichen ^ steht für «hoch».', bild=baum(BAUM_K3), teile=[
  t('Schreib den Term auf.', r'\((a - 6)^2 + 3b\)', r'Zuoberst steht das Plus, also ist es eine Summe. Links hängt eine Potenz mit der Basis \(a - 6\). Die Basis ist eine Differenz und braucht darum eine Klammer. Rechts hängt das Produkt \(3 \cdot b\).', BAUM_K3),
  t(r'Berechne den Wert für \(a = 2\) und \(b = -5\).', r'\(1\)', r'Von unten nach oben:\[ (2 - 6)^2 + 3 \cdot (-5) \]\[ = (-4)^2 + (-15) \]\[ = 16 - 15 = 1 \]', '(2 - 6)**2 + 3*(-5)', werte=dict(a='2', b='-5')),
  t(r'Zeichne den Strukturbaum von \(\frac{x + 2}{y} - 5z\).', 'Zuoberst steht das Minus:' + baum('(x + 2)/y - 5*z'),
    r'Zuletzt wird subtrahiert. Links hängt der Quotient mit dem Zähler \(x + 2\) und dem Nenner \(y\), rechts das Produkt aus \(5\) und \(z\).', 'True', platz=0),
 ]),

 dict(id='k4', kompetenz=K, stufe='kern', titel='Worte und Terme', rechner=False, lernen='p1', terme=False, lang=True,
  auftrag='Schreib a) bis d) als Term.', teile=[
  t(r'Subtrahiere das Dreifache von \(x\) von \(20\).', r'\(20 - 3x\)', r'Subtrahiert wird <em>von</em> \(20\), also steht \(20\) vorn. Die Reihenfolge im Satz ist nicht die Reihenfolge im Term.', '20 - 3*x'),
  t(r'Dividiere die Summe von \(x\) und \(9\) durch das Doppelte von \(x\) (\(x \neq 0\)).', r'\(\displaystyle \frac{x + 9}{2x}\)', r'Der Term ist ein Quotient. Im Zähler steht die Summe, im Nenner das Doppelte.<br>Mit Doppelpunkt braucht es zwei Klammern: \((x + 9) : (2x)\).', '(x + 9)/(2*x)'),
  t(r'Das Quadrat der Differenz von \(a\) und \(b\), vermindert um das Produkt der beiden Zahlen', r'\((a - b)^2 - ab\)', r'«Vermindert um» ist der letzte Schritt, der Term ist eine Differenz. Der Minuend ist das Quadrat von \(a - b\), der Subtrahend ist \(ab\).', '(a - b)**2 - a*b'),
  t(r'Vermehre eine Zahl \(n\) um \(5\), multipliziere das Resultat mit \(4\) und subtrahiere das Vierfache der Zahl \(n\). Vereinfache danach.', r'\(4(n + 5) - 4n = 20\)',
    r'Multipliziert wird die ganze Summe, darum steht sie in einer Klammer:\[ 4(n + 5) - 4n \]\[ = 4n + 20 - 4n = 20 \]Das Resultat hängt nicht von \(n\) ab.', '4*(n + 5) - 4*n'),
  t(r'Beschreibe \(\displaystyle \frac{(x + 4)^2}{7}\) in einem Satz.', r'Zum Beispiel: Dividiere das Quadrat der Summe von \(x\) und \(4\) durch \(7\).', r'Zuletzt wird dividiert, der Term ist ein Quotient. Der Zähler ist ein Quadrat, seine Basis ist die Summe \(x + 4\).<br>Die Worte «der Summe» sind nötig: Ohne sie könnte auch \(x^2 + 4\) oder \(x + 4^2\) im Zähler stehen.', '(x, 4, 7)'),
 ]),

 dict(id='k5', kompetenz=K, stufe='kern', titel='Aussagen zu einem Term', rechner=False, lernen='p1', lang=True,
  auftrag=r'Gegeben ist \(\displaystyle T(x) = 6 - \frac{(x + 2)^2}{4}\). Richtig oder falsch? Es können mehrere Aussagen richtig sein.', werte=dict(T='lambda x: 6 - (x + 2)**2/4'), teile=[
  t(r'Der Term ist eine Differenz. Der Subtrahend ist ein Quotient.', 'Richtig', r'Zuletzt wird von \(6\) etwas subtrahiert. Dieses Etwas ist der ganze Bruch.', "art('6 - (x + 2)**2/4') == 'Differenz' and art('(x + 2)**2/4') == 'Quotient'"),
  t(r'Man rechnet zuerst \(6 - (x + 2)^2\) und teilt dann durch \(4\).', 'Falsch', r'Die \(6\) steht nicht im Zähler. Zuerst kommt der Bruch, zuletzt die Subtraktion.', "gw('6 - (x + 2)**2/4', '(6 - (x + 2)**2)/4') == 'gleichwertig'"),
  t(r'\(T(2) = 2\)', 'Richtig', r'\[ T(2) = 6 - \frac{4^2}{4} \]\[ = 6 - 4 = 2 \]', '6 - (2 + 2)**2/4 == 2'),
  t(r'Für \(x = -2\) lässt sich der Term nicht berechnen.', 'Falsch', r'Nur der Zähler wird null, und das ist erlaubt: \(T(-2) = 6 - \frac{0}{4} = 6\). Verboten wäre null im Nenner.', "undefiniert('6 - (-2 + 2)**2/4')"),
 ]),

 dict(id='k6', kompetenz=K, stufe='kern', titel='Braucht es die Klammer?', rechner=False, lernen='p2',
  auftrag='Links steht eine Klammer, rechts fehlt sie. Richtig oder falsch: Beide Terme haben für alle positiven Zahlen denselben Wert.', teile=[
  t(r'\((a \cdot b) + c = a \cdot b + c\)', 'Richtig', 'Punkt kommt ohnehin vor Strich. Die Klammer ist überflüssig.', 'gleich((a*b) + c, a*b + c)'),
  t(r'\(a - (b - c) = a - b - c\)', 'Falsch', r'Ohne Klammer wird auch \(c\) subtrahiert. Richtig ist \(a - (b - c) = a - b + c\). Gegenbeispiel mit \(a = 9\), \(b = 5\), \(c = 1\): links \(9 - 4 = 5\), rechts \(9 - 5 - 1 = 3\).', 'gleich(a - (b - c), a - b - c)'),
  t(r'\((a : b) \cdot c = a : b \cdot c\)', 'Richtig', 'Geteilt und mal sind gleichrangig. Gerechnet wird von links nach rechts, also zuerst die Division, auch ohne Klammer.', 'gleich((a/b)*c, a/b*c)'),
  t(r'\(a : (b \cdot c) = a : b \cdot c\)', 'Falsch', r'Ohne Klammer wird mit \(c\) multipliziert statt dadurch geteilt. Gegenbeispiel mit \(a = 12\), \(b = 2\), \(c = 3\): links \(12 : 6 = 2\), rechts \(6 \cdot 3 = 18\).', 'gleich(a/(b*c), a/b*c)'),
 ]),

 dict(id='k7', kompetenz=K, stufe='kern', titel='Klammern verändern den Wert', rechner=False, lernen='p2', terme=False,
  auftrag=r'Betrachte \(30 - 6 \cdot 2 + 1\).', teile=[
  t('Berechne den Wert, so wie der Term dasteht.', r'\(19\)', r'Punkt vor Strich, dann von links nach rechts:\[ 30 - 12 + 1 = 18 + 1 = 19 \]', '30 - 6*2 + 1'),
  t(r'Setze ein Klammerpaar so, dass der Wert \(12\) ist.', r'\(30 - 6 \cdot (2 + 1)\)', r'Mit der Klammer ist der zweite Faktor grösser, es wird mehr subtrahiert:\[ 30 - 6 \cdot 3 = 30 - 18 = 12 \]', '12'),
  t(r'Setze zwei Klammerpaare so, dass der Wert \(72\) ist.', r'\((30 - 6) \cdot (2 + 1)\)', r'Jetzt ist der Term ein Produkt aus einer Differenz und einer Summe:\[ 24 \cdot 3 = 72 \]', '72'),
 ]),

 dict(id='k8', kompetenz=K, stufe='kern', titel='Werte einsetzen', rechner=False, lernen='p2',
  auftrag='Berechne den Wert ohne Rechner.', teile=[
  t(r'\(-x^2 + 3x\) für \(x = -5\)', r'\(-40\)', r'Negative Zahlen in Klammern einsetzen:\[ -(-5)^2 + 3 \cdot (-5) \]Das Quadrat gehört nur zu \(x\), das Minus davor bleibt:\[ -25 - 15 = -40 \]', '-((-5)**2) + 3*(-5)', werte=dict(x='-5')),
  t(r'\((2x)^2 - 2x^2\) für \(x = -5\)', r'\(50\)', r'Links wird \(2x\) quadriert, rechts nur \(x\):\[ (-10)^2 - 2 \cdot 25 \]\[ = 100 - 50 = 50 \]', '(2*-5)**2 - 2*(-5)**2', werte=dict(x='-5')),
  t(r'\(\frac{b}{a} + ab\) für \(a = \frac{1}{2}\) und \(b = -\frac{2}{3}\)', r'\(-\frac{5}{3}\)', r'Durch \(\frac{1}{2}\) teilen heisst mal \(2\):\[ \frac{b}{a} = -\frac{2}{3} \cdot 2 = -\frac{4}{3} \]\[ ab = \frac{1}{2} \cdot \left(-\frac{2}{3}\right) = -\frac{1}{3} \]Die Summe der beiden ist \(-\frac{4}{3} - \frac{1}{3} = -\frac{5}{3}\).', '(-2/3)/(1/2) + (1/2)*(-2/3)', werte=dict(a='1/2', b='-2/3')),
 ]),

 dict(id='k9', kompetenz=K, stufe='kern', titel='Geht das?', rechner=False, lernen='p3',
  auftrag=r'Berechne den Wert ohne Rechner oder schreib «nicht definiert». \(|b|\) ist der Betrag von \(b\), das heisst der Abstand von \(b\) zur Null.', teile=[
  t(r'\(\sqrt{2a + 9}\) für \(a = -5\)', 'nicht definiert', r'Unter der Wurzel steht \(2 \cdot (-5) + 9 = -1\). Aus einer negativen Zahl gibt es keine reelle Wurzel.', "wert_oder('sqrt(2*a + 9)', a=-5)", werte=dict(a='-5')),
  t(r'\(\displaystyle \frac{a - |b|}{a + 3b}\) für \(a = -2\) und \(b = -4\)', r'\(\frac{3}{7}\)', r'Der Bruchstrich klammert: zuerst Zähler und Nenner, jeder für sich.\[ -2 - \left|-4\right| = -2 - 4 = -6 \]\[ -2 + 3 \cdot (-4) = -14 \]Der Quotient ist \(\frac{-6}{-14} = \frac{3}{7}\).', "wert_oder('(a - abs(b))/(a + 3*b)', a=-2, b=-4)", werte=dict(a='-2', b='-4'), terme=False),
  t(r'\(\displaystyle \frac{a - |b|}{a + 3b}\) für \(a = -6\) und \(b = 2\)', 'nicht definiert', r'Der Nenner ist \(-6 + 3 \cdot 2 = 0\). Durch null kann man nicht teilen.', "wert_oder('(a - abs(b))/(a + 3*b)', a=-6, b=2)", werte=dict(a='-6', b='2')),
 ]),

 dict(id='k10', kompetenz=K, stufe='kern', titel='Welche Zahlen sind erlaubt?', rechner=False, lernen='p3',
  auftrag=r'Wähle die Definitionsmenge \(D\), also alle reellen Zahlen, die man für \(x\) einsetzen darf. Eine Menge darf mehrmals oder gar nicht vorkommen.',
  auswahl=[m for m, _ in MENGEN], teile=[
  t(r'\(\displaystyle \frac{x + 1}{2x - 12}\)', MENGEN[1][0], r'Der Nenner darf nicht null sein. \(2x - 12\) ist null für \(x = 6\), diese Zahl fällt weg. Beim Zähler ist null erlaubt, darum bleibt \(-1\) in \(D\).', "defmenge('(x + 1)/(2*x - 12)')", werte=dict(x='6')),
  t(r'\(\displaystyle \frac{x - 6}{x^2 + 1}\)', MENGEN[0][0], r'Ein Quadrat ist nie negativ, also ist \(x^2 + 1 \geq 1\). Der Nenner wird nie null, alle Zahlen sind erlaubt.', "defmenge('(x - 6)/(x**2 + 1)')"),
  t(r'\(\displaystyle \frac{7}{x(x - 6)}\)', MENGEN[2][0], r'Der Nenner ist ein Produkt. Er ist null, wenn einer der Faktoren null ist: für \(x = 0\) und für \(x = 6\).', "defmenge('7/(x*(x - 6))')", werte=dict(x=['0', '6'])),
  t(r'\(\sqrt{6 - x}\)', MENGEN[4][0], r'Unter der Wurzel darf keine negative Zahl stehen: \(6 - x \geq 0\). Das gilt für \(x \leq 6\). Die Zahl \(6\) gehört dazu, denn \(\sqrt{0} = 0\).', "defmenge('sqrt(6 - x)')", werte=dict(x='5')),
  t(r'\(\displaystyle \frac{\sqrt{x - 6}}{x}\)', MENGEN[5][0], r'Zwei Bedingungen: Die Wurzel verlangt \(x \geq 6\), der Nenner \(x \neq 0\). Null ist kleiner als \(6\) und damit schon ausgeschlossen. Im Zähler darf die Wurzel null sein, darum gehört \(6\) dazu.', "defmenge('sqrt(x - 6)/x')", werte=dict(x='7')),
  t(r'\(\displaystyle \frac{5}{\sqrt{x - 6}}\)', MENGEN[6][0], r'Jetzt steht die Wurzel im Nenner und darf nicht null sein. Unter der Wurzel braucht es darum eine positive Zahl: \(x - 6 \gt 0\), also \(x \gt 6\).', "defmenge('5/sqrt(x - 6)')", werte=dict(x='7')),
 ]),

 dict(id='k11', kompetenz=K, stufe='kern', titel='Was passt zusammen?', rechner=False, lernen='p4',
  auftrag='Fasse so weit wie möglich zusammen.', teile=[
  t(r'\(4x^2 + x - x^2 + 6x\)', r'\(3x^2 + 7x\)', r'Gleichartig sind nur Glieder mit demselben Variablenteil:\[ (4 - 1)x^2 + (1 + 6)x \]\[ = 3x^2 + 7x \]Hier ist Schluss. \(x^2\) und \(x\) sind nicht gleichartig.', '4*x**2 + x - x**2 + 6*x'),
  t(r'\(2pq + 5p - qp + 3q\)', r'\(pq + 5p + 3q\)', r'\(qp\) ist dasselbe wie \(pq\), denn Faktoren darf man vertauschen: \(2pq - pq = pq\). Die Glieder \(5p\) und \(3q\) bleiben stehen.', '2*p*q + 5*p - q*p + 3*q'),
 ]),

 dict(id='k12', kompetenz=K, stufe='kern', titel='Minus vor der Klammer', rechner=False, lernen='p4',
  auftrag='Schreib ohne Klammern und fasse zusammen.', teile=[
  t(r'\(7a - (2b - 3a) + b\)', r'\(10a - b\)', r'Subtrahiert wird die ganze Klammer. Darum wechselt jedes Glied darin das Vorzeichen:\[ 7a - 2b + 3a + b \]\[ = 10a - b \]', '7*a - (2*b - 3*a) + b'),
  t(r'\(A - B\) für \(A = 3x^2 - 5x + 1\) und \(B = x^2 - 5x - 6\)', r'\(2x^2 + 7\)', r'\(B\) ist ein Ganzes und kommt beim Einsetzen in eine Klammer:\[ 3x^2 - 5x + 1 - (x^2 - 5x - 6) \]\[ = 3x^2 - 5x + 1 - x^2 + 5x + 6 \]\[ = 2x^2 + 7 \]', '3*x**2 - 5*x + 1 - (x**2 - 5*x - 6)',
    werte=dict(A='3*x**2 - 5*x + 1', B='x**2 - 5*x - 6')),
 ]),

 dict(id='k13', kompetenz=K, stufe='kern', titel='Eine Fläche, viele Terme', rechner=False, lernen='p5',
  auftrag='Welche Terme geben den Inhalt der getönten Fläche an? Es können mehrere sein.', bild=ecke(), auswahl=['passt', 'passt nicht'], teile=[
  t(r'\(3x(x + 2) - 2x\)', 'passt', r'Ganzes Rechteck minus fehlende Ecke. Das Rechteck ist \(3x\) breit und \(x + 2\) hoch, die Ecke misst \(x\) mal \(2\).', "passt('3*x*(x + 2) - x*2', '3*x*(x + 2) - 2*x')"),
  t(r'\(2x(x + 2) + 2x\)', 'passt nicht', r'\(2x(x + 2)\) ist der linke Teil, das stimmt. Rechts bleibt aber ein Quadrat mit dem Inhalt \(x \cdot x = x^2\), nicht \(2x\). Der Summand \(2x\) wäre die Ecke, die fehlt.', "passt('3*x*(x + 2) - x*2', '2*x*(x + 2) + 2*x')"),
  t(r'\(3x^2 + 4x\)', 'passt', r'Den Term aus a) umformen:\[ 3x(x + 2) - 2x \]\[ = 3x^2 + 6x - 2x \]\[ = 3x^2 + 4x \]', "passt('3*x*(x + 2) - x*2', '3*x**2 + 4*x')", terme=False),
  t(r'\(3x \cdot x + 2x \cdot 2\)', 'passt', r'Horizontal geschnitten: unten ein Rechteck \(3x\) mal \(x\), oben ein Rechteck \(2x\) mal \(2\).', "passt('3*x*(x + 2) - x*2', '3*x*x + 2*x*2')"),
 ]),

 dict(id='k14', kompetenz=K, stufe='kern', titel='Gleichwertig oder nicht?', rechner=False, lernen='p5',
  auftrag=r'Welche Terme sind gleichwertig zu \(14 - 4(x - 3)\)? Es können mehrere sein.', auswahl=['gleichwertig', 'nicht gleichwertig'], teile=[
  t(r'\(10(x - 3)\)', 'nicht gleichwertig', r'Hier wurde zuerst \(14 - 4\) gerechnet. Die \(4\) ist aber ein Faktor der Klammer, und Punkt kommt vor Strich. Probe mit \(x = 3\): Der gegebene Term ist \(14\), dieser hier \(0\).', "gw('14 - 4*(x - 3)', '10*(x - 3)')"),
  t(r'\(14 - 4x - 12\)', 'nicht gleichwertig', r'Der Faktor ist \(-4\). Er trifft auch die \(-3\): \((-4) \cdot (-3) = +12\). Das letzte Vorzeichen ist falsch.', "gw('14 - 4*(x - 3)', '14 - 4*x - 12')"),
  t(r'\(14 - 4x + 12\)', 'gleichwertig', r'\(-4\) mit beiden Gliedern der Klammer multipliziert: \(-4(x - 3) = -4x + 12\).', "gw('14 - 4*(x - 3)', '14 - 4*x + 12')"),
  t(r'\(2(13 - 2x)\)', 'gleichwertig', r'Beide Terme so weit wie möglich vereinfachen:\[ 14 - 4x + 12 = 26 - 4x \]\[ 2(13 - 2x) = 26 - 4x \]', "gw('14 - 4*(x - 3)', '2*(13 - 2*x)')"),
  t(r'\(14 + (3 - x) \cdot 4\)', 'gleichwertig', r'\(3 - x\) ist die Gegenzahl von \(x - 3\). Zwei Vorzeichen haben gewechselt, das vor der Klammer und das in der Klammer:\[ 4(3 - x) = 12 - 4x \]\[ -4(x - 3) = -4x + 12 \]', "gw('14 - 4*(x - 3)', '14 + (3 - x)*4')"),
 ]),

 dict(id='k15', kompetenz=K, stufe='kern', titel='Darf man das?', rechner=False, lernen='p6',
  auftrag='Richtig oder falsch? Gemeint ist: für alle positiven Zahlen. Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'\(\displaystyle \frac{a + b}{5} = \frac{a}{5} + \frac{b}{5}\)', 'Richtig', r'Durch \(5\) teilen heisst mal \(\frac{1}{5}\). Ein Faktor lässt sich auf die Summanden verteilen.', 'gleich((a + b)/5, a/5 + b/5)'),
  t(r'\(4(a \cdot b) = 4a \cdot 4b\)', 'Falsch', r'In der Klammer steht ein Produkt, keine Summe. Rechts kommt der Faktor \(4\) zweimal vor. Gegenbeispiel mit \(a = 1\) und \(b = 1\): links \(4\), rechts \(16\).', 'gleich(4*(a*b), 4*a*4*b)'),
  t(r'\((a - b)^2 = (b - a)^2\)', 'Richtig', r'\(b - a\) ist die Gegenzahl von \(a - b\). Zahl und Gegenzahl haben dasselbe Quadrat.', 'gleich((a - b)**2, (b - a)**2)'),
  t(r'\(\sqrt{a^2 + b^2} = a + b\)', 'Falsch', r'Die Wurzel lässt sich nicht auf Summanden verteilen. Gegenbeispiel mit \(a = 5\) und \(b = 12\): links \(\sqrt{25 + 144} = \sqrt{169} = 13\), rechts \(17\).', 'gleich(sqrt(a**2 + b**2), a + b)'),
 ]),

 dict(id='k16', kompetenz=K, stufe='kern', titel='Welches Gesetz steckt dahinter?', rechner=False, lernen='p5',
  auftrag='Aus dem ersten Term entsteht der zweite. Welches Rechengesetz wurde benutzt?',
  auswahl=['Kommutativgesetz', 'Assoziativgesetz', 'Distributivgesetz', 'keines, die Umformung ist falsch'], teile=[
  t(r'\(6x + 6 \cdot 9\) wird zu \(6(x + 9)\)', 'Distributivgesetz', r'Der gemeinsame Faktor \(6\) steht jetzt vor der Klammer. Aus der Summe ist ein Produkt geworden.', "gesetz('6*x + 6*9', '6*(x + 9)')"),
  t(r'\((y + 13) + 7\) wird zu \(y + (13 + 7)\)', 'Assoziativgesetz', r'Die Reihenfolge der Summanden ist gleich, nur die Klammer steht anders. So rechnet man bequem \(13 + 7 = 20\).', "gesetz('(y + 13) + 7', 'y + (13 + 7)')"),
  t(r'\((20 - x) - 6\) wird zu \(20 - (x - 6)\)', 'keines, die Umformung ist falsch', r'Beim Subtrahieren darf man die Klammer nicht versetzen. Links bleibt \(14 - x\), rechts gibt es \(26 - x\).', "gesetz('(20 - x) - 6', '20 - (x - 6)')"),
  t(r'\(a \cdot (b + 4)\) wird zu \((b + 4) \cdot a\)', 'Kommutativgesetz', r'Die beiden Faktoren haben den Platz getauscht. Die Klammer ist einer davon und bleibt ein Ganzes.', "gesetz('a*(b + 4)', '(b + 4)*a')"),
 ]),

 dict(id='k17', kompetenz=K, stufe='kern', titel='Nur ein Teil ist bekannt', rechner=False, lernen='p7', werte=dict(x='7 + 3*y'),
  auftrag=r'Für zwei Zahlen \(x\) und \(y\) gilt \(x - 3y = 7\). Mehr weiss man nicht. Berechne den Wert ohne Rechner.', teile=[
  t(r'\(5 + 2(x - 3y)\)', r'\(19\)', r'Die Klammer als Ganzes durch \(7\) ersetzen: \(5 + 2 \cdot 7 = 19\)', '5 + 2*7'),
  t(r'\(2x - 6y - 1\)', r'\(13\)', r'In den ersten beiden Gliedern steckt der bekannte Teil: \(2x - 6y = 2(x - 3y)\)\[ 2 \cdot 7 - 1 = 13 \]', '2*7 - 1'),
  t(r'\(\displaystyle \frac{x - 3y + 5}{3y - x}\)', r'\(-\frac{12}{7}\)', r'Im Nenner steht die Gegenzahl: \(3y - x = -(x - 3y) = -7\)\[ \frac{7 + 5}{-7} = -\frac{12}{7} \]', '(7 + 5)/(-7)'),
 ]),

 dict(id='k18', kompetenz=K, stufe='kern', titel='Ein Term im Term', rechner=False, lernen='p7',
  auftrag=r'Ersetze \(u\) durch den angegebenen Term und vereinfache.', teile=[
  t(r'\(3u - 4\) für \(u = x + 2\)', r'\(3x + 2\)', r'\(u\) steht für die ganze Summe, darum braucht es eine Klammer:\[ 3(x + 2) - 4 \]\[ = 3x + 6 - 4 = 3x + 2 \]', '3*(x + 2) - 4', werte=dict(u='x + 2')),
  t(r'\(10 - u\) für \(u = x - 3\)', r'\(13 - x\)', r'\[ 10 - (x - 3) \]\[ = 10 - x + 3 = 13 - x \]Ohne Klammer bliebe das zweite Vorzeichen fälschlich ein Minus.', '10 - (x - 3)', werte=dict(u='x - 3')),
  t(r'\(5 - u^2\) für \(u = 2x\)', r'\(5 - 4x^2\)', r'Quadriert wird das ganze Produkt \(2x\):\[ 5 - (2x)^2 \]\[ = 5 - 2x \cdot 2x \]\[ = 5 - 4x^2 \]', '5 - (2*x)**2', werte=dict(u='2*x')),
 ]),

 # ══ Vertiefung (3 Aufgaben, 10 Teile) ═════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Lange Terme, kurze Resultate', rechner=False, lernen='p7', lang=True,
  auftrag=r'Vereinfache so weit wie möglich. In c) ist \(p \neq 2q\).', teile=[
  t(r'\(3(x^2 + 5x - 7) - 2(x^2 + 5x - 7) - (x^2 + 5x)\)', r'\(-7\)', r'Die Klammer \(x^2 + 5x - 7\) kommt zweimal vor, sie heisst \(u\). Dann sind die ersten zwei Glieder \(3u - 2u = u\):\[ (x^2 + 5x - 7) - (x^2 + 5x) \]\[ = -7 \]', '3*(x**2 + 5*x - 7) - 2*(x**2 + 5*x - 7) - (x**2 + 5*x)', werte=dict(u='x**2 + 5*x - 7')),
  t(r'\((m + n - 4)(m - n) + (n - m)(m + n - 6)\)', r'\(2(m - n) = 2m - 2n\)', r'\(n - m\) ist die Gegenzahl von \(m - n\). Mit \(u = m - n\) steht da:\[ (m + n - 4)u - u(m + n - 6) \]\(u\) ist ein gemeinsamer Faktor. In der Klammer wird die ganze zweite Summe subtrahiert:\[ u\left(m + n - 4 - (m + n - 6)\right) \]\[ = u(-4 + 6) = 2u \]\[ = 2(m - n) \]',
    '(m + n - 4)*(m - n) + (n - m)*(m + n - 6)', werte=dict(u='m - n')),
  t(r'\(\displaystyle \frac{(p - 2q)^2 + 5(p - 2q)}{p - 2q}\)', r'\(p - 2q + 5\)', r'Mit \(u = p - 2q\) ist \(u \neq 0\). Der Bruchstrich teilt jeden Summanden des Zählers:\[ \frac{u^2 + 5u}{u} = \frac{u^2}{u} + \frac{5u}{u} \]\[ = u + 5 = p - 2q + 5 \]', '((p - 2*q)**2 + 5*(p - 2*q))/(p - 2*q)', werte=dict(u='p - 2*q')),
 ]),

 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Einen Term einsetzen', rechner=False, lernen='p7',
  auftrag=r'Setze für \(t\) den angegebenen Term ein und vereinfache. Es gilt \(c \gt 0\).', teile=[
  t(r'\(t^2 + ct\) für \(t = -2c\)', r'\(2c^2\)', r'\[ (-2c)^2 + c \cdot (-2c) \]\[ = 4c^2 - 2c^2 = 2c^2 \]', '(-2*c)**2 + c*(-2*c)', werte=dict(t='-2*c')),
  t(r'\(\displaystyle 5 - \frac{t^2}{c}\) für \(t = \sqrt{c}\)', r'\(4\)', r'Die Wurzel aus \(c\) ist die positive Zahl, deren Quadrat \(c\) ist: \(\left(\sqrt{c}\right)^2 = c\)\[ 5 - \frac{c}{c} = 5 - 1 = 4 \]', '5 - sqrt(c)**2/c', werte=dict(t='sqrt(c)')),
  t(r'\(\displaystyle t(t - \sqrt{c}) + \frac{6t^2}{c}\) für \(t = 2\sqrt{c}\)', r'\(2c + 24\)', r'In der Klammer steht \(2\sqrt{c} - \sqrt{c} = \sqrt{c}\). Der erste Summand ist\[ 2\sqrt{c} \cdot \sqrt{c} = 2c \]Für den zweiten gilt \(t^2 = \left(2\sqrt{c}\right)^2 = 4c\), also\[ \frac{6 \cdot 4c}{c} = 24 \]Zusammen sind das \(2c + 24\).', '2*sqrt(c)*(2*sqrt(c) - sqrt(c)) + 6*(2*sqrt(c))**2/c',
    werte=dict(t='2*sqrt(c)'), terme=False),
 ]),

 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Immer, manchmal oder nie', rechner=False, lernen='p6',
  auftrag='Wann haben die beiden Terme denselben Wert?', auswahl=['für alle Zahlen gleich', 'für genau eine Zahl gleich', 'nie gleich'], teile=[
  t(r'\(2 + 3x\) und \(5x\)', 'für genau eine Zahl gleich', r'Die Terme sind nicht gleichwertig, \(2\) und \(3x\) lassen sich nicht zusammenfassen. Rechts stehen aber \(2x\) mehr, links steht dafür \(2\). Beides ist nur für \(x = 1\) gleich viel. Eine einzige Probe mit \(x = 1\) würde also täuschen.', "wie_oft('2 + 3*x', '5*x')"),
  t(r'\(4(x - 1)\) und \(4x - 1\)', 'nie gleich', r'Ausmultipliziert ist der erste Term \(4x - 4\). Er ist für jedes \(x\) um \(3\) kleiner als \(4x - 1\).', "wie_oft('4*(x - 1)', '4*x - 1')"),
  t(r'\(x - (2 - x)\) und \(2(x - 1)\)', 'für alle Zahlen gleich', r'Beide lassen sich in denselben Term umformen:\[ x - (2 - x) = x - 2 + x = 2x - 2 \]\[ 2(x - 1) = 2x - 2 \]', "wie_oft('x - (2 - x)', '2*(x - 1)')"),
  t(r'\((x + 2)^2\) und \(x^2 + 4\)', 'für genau eine Zahl gleich', r'Jedes Glied mit jedem multiplizieren:\[ (x + 2)(x + 2) = x^2 + 2x + 2x + 4 \]\[ = x^2 + 4x + 4 \]Der Unterschied ist \(4x\). Er ist nur für \(x = 0\) null.', "wie_oft('(x + 2)**2', 'x**2 + 4')", terme=False),
 ]),

 # ══ Zusatz (1 Aufgabe, 3 Teile) ═══════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Vier Zahlen, ein Term', rechner=False, lernen='p2', terme=False,
  auftrag=r'Bilde Terme aus den Zahlen \(1\), \(3\), \(5\) und \(8\). Jede Zahl kommt genau einmal vor, die Reihenfolge ist frei. Erlaubt sind plus, minus, mal, geteilt und Klammern.', teile=[
  t(r'Finde einen Term mit dem Wert \(0\).', r'Zum Beispiel \(8 - 5 - 3 \cdot 1\)', r'\(8 - 5 = 3\), und mit \(1\) multiplizieren ändert nichts:\[ 8 - 5 - 3 \cdot 1 = 0 \]Andere Terme sind auch richtig.', '0'),
  t(r'Finde einen Term mit dem Wert \(50\).', r'Zum Beispiel \(5 \cdot (8 + 3 - 1)\)', r'\(50 = 5 \cdot 10\). Aus \(8\), \(3\) und \(1\) lässt sich \(10\) bilden:\[ 5 \cdot (8 + 3 - 1) = 5 \cdot 10 = 50 \]Andere Terme sind auch richtig.', '50'),
  t('Welches ist der grösste Wert, den ein solcher Term haben kann?', r'\(160\), zum Beispiel mit \((1 + 3) \cdot 5 \cdot 8\)', r'Multiplizieren bringt bei \(3\), \(5\) und \(8\) am meisten. Mit \(1\) multiplizieren bringt nichts, addieren schon. Am meisten nützt die \(1\) beim kleinsten Faktor:\[ (1 + 3) \cdot 5 \cdot 8 = 160 \]\[ 3 \cdot (1 + 5) \cdot 8 = 144 \]\[ 3 \cdot 5 \cdot (1 + 8) = 135 \]Wer alle Möglichkeiten durchprobiert, findet keinen grösseren Wert.',
    '(groesster(1, 3, 5, 8), (1 + 3)*5*8)'),
 ]),

 # ══ Anwendungen (4 Aufgaben, 10 Teile) ════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Träger aus Stäben', rechner=False, lernen='p4',
  auftrag=r'Ein Fachwerkträger besteht aus \(n\) quadratischen Feldern nebeneinander. Jedes Feld ist mit einer Diagonale verstärkt.', bild=fachwerk(), teile=[
  t('Wie viele Stäbe braucht ein Träger mit vier Feldern?', r'\(17\) Stäbe', r'Das erste Feld braucht \(5\) Stäbe: vier Seiten und eine Diagonale. Für jedes weitere Feld kommen nur \(4\) Stäbe dazu, denn die Seite dazwischen gibt es schon:\[ 5 + 3 \cdot 4 = 17 \]', '5 + 3*4'),
  t(r'Gib einen möglichst einfachen Term für die Anzahl Stäbe bei \(n\) Feldern an.', r'\(4n + 1\)', r'Auf das erste Feld folgen \(n - 1\) weitere:\[ 5 + 4(n - 1) \]\[ = 5 + 4n - 4 = 4n + 1 \]Probe mit dem Bild: Für \(n = 3\) sind es \(4 \cdot 3 + 1 = 13\) Stäbe.', '5 + (n - 1)*4'),
  t(r'Jana rechnet \(5n - (n - 1)\). Was zählt sie mit \(5n\), und warum subtrahiert sie \(n - 1\)? Zeige, dass ihr Term auch stimmt.', r'Sie zählt jedes Feld mit fünf Stäben. Die \(n - 1\) Stäbe zwischen den Feldern sind dann doppelt gezählt.', r'Zwischen \(n\) Feldern gibt es \(n - 1\) gemeinsame Stäbe. In \(5n\) kommen sie je zweimal vor, darum wird jeder einmal subtrahiert:\[ 5n - (n - 1) \]\[ = 5n - n + 1 = 4n + 1 \]',
    '(n - 1, gleich(5*n - (n - 1), 5 + (n - 1)*4))'),
 ]),

 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Rabatt und Gutschein', rechner=False, lernen='p5',
  auftrag=r'Ein Werkzeugkoffer kostet \(p\) CHF, mehr als \(100\) CHF. Du bekommst \(25\,\%\) Rabatt und hast einen Gutschein über \(20\) CHF. Laden A zieht zuerst den Rabatt ab und dann den Gutschein, Laden B macht es umgekehrt.', teile=[
  t('Schreib für beide Läden den Preis, den du bezahlst, als Term.', r'Laden A: \(0.75p - 20\), Laden B: \(0.75(p - 20)\)', r'Nach dem Rabatt bleiben \(75\,\%\), das heisst mal \(0.75\).<br>Laden A rechnet zuerst mal \(0.75\) und subtrahiert zuletzt, das ist eine Differenz. Laden B subtrahiert zuerst und rechnet zuletzt mal \(0.75\). Das ist ein Produkt und braucht eine Klammer.', '(p*(1 - 0.25) - 20, (p - 20)*(1 - 0.25))'),
  t('In welchem Laden bezahlst du weniger, und um wie viel? Begründe mit einer Umformung.', r'In Laden A, immer um \(5\) CHF', r'Bei Laden B die Klammer auflösen:\[ 0.75(p - 20) = 0.75p - 15 \]Bei Laden A sind es \(0.75p - 20\). Das sind \(20 - 15 = 5\) CHF weniger, unabhängig vom Preis \(p\). In Laden B wird auch der Gutschein um \(25\,\%\) kleiner.', '(p - 20)*(1 - 0.25) - (p*(1 - 0.25) - 20)'),
 ]),

 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Folie für ein Hochbeet', rechner=False, lernen='p2',
  auftrag=r'Ein Hochbeet hat einen quadratischen Boden mit der Seite \(x\) und die Höhe \(h\), beides in Metern. Innen werden der Boden und die vier Wände mit Folie bedeckt, oben ist es offen. Danach wird es ganz mit Erde gefüllt.', bild=hochbeet(), teile=[
  t(r'Gib das Volumen \(V\) der Erde und die Fläche \(F\) der Folie als Term an.', r'\(V = x^2h\), \(F = x^2 + 4xh\)', r'Volumen: Grundfläche mal Höhe, also \(x^2 \cdot h\).<br>Folie: ein Boden mit \(x^2\) und vier Wände mit je \(x \cdot h\). Oben kommt keine Folie hin.', '(x*x*h, x*x + 4*x*h)', werte=dict(V='x*x*h', F='x*x + 4*x*h')),
  t(r'Berechne \(V\) und \(F\) für \(x = 2\) und \(h = 0.6\).', r'\(V = 2.4\,\text{m}^3\), \(F = 8.8\,\text{m}^2\)', r'\[ V = 2^2 \cdot 0.6 = 4 \cdot 0.6 = 2.4 \]\[ F = 2^2 + 4 \cdot 2 \cdot 0.6 \]\[ = 4 + 4.8 = 8.8 \]', '(2*2*0.6, 2*2 + 4*2*0.6)', werte=dict(x='2', h='0.6', V='2*2*0.6', F='2*2 + 4*2*0.6')),
  t(r'Die Seite \(x\) wird verdoppelt, die Höhe bleibt gleich. Begründe mit den Termen: Es braucht viermal so viel Erde, aber weniger als viermal so viel Folie.', r'Neu sind es \(4x^2h\) Erde und \(4x^2 + 8xh\) Folie. Viermal so viel Folie wäre \(4x^2 + 16xh\).', r'\(2x\) statt \(x\) einsetzen, mit Klammer:\[ (2x)^2 \cdot h = 4x^2h \]\[ (2x)^2 + 4 \cdot 2x \cdot h = 4x^2 + 8xh \]Das Volumen ist ein Produkt, der Faktor \(4\) gilt für das Ganze. Die Folie ist eine Summe: Der Boden wird viermal so gross, die Wände werden nur doppelt so gross.',
    '((2*x)*(2*x)*h, (2*x)*(2*x) + 4*(2*x)*h, 4*(x*x + 4*x*h))'),
 ]),

 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Hochkant oder flach', rechner=False, lernen='p7',
  auftrag=r'Wie gut ein Holzbalken einer Biegung widersteht, beschreibt \(\displaystyle W = \frac{bh^2}{6}\). Dabei ist \(b\) die Breite und \(h\) die Höhe des Querschnitts. Bei gleichem Holz und gleicher Länge gilt: Je grösser \(W\), desto mehr trägt der Balken.', bild=balken(), teile=[
  t(r'Ein zweiter Balken ist halb so breit und doppelt so hoch wie der erste. Wie viel mal so gross ist sein \(W\)?', r'\(2\)-mal so gross', r'\(\frac{b}{2}\) statt \(b\) und \(2h\) statt \(h\) einsetzen. Quadriert wird die ganze neue Höhe:\[ \frac{\frac{b}{2} \cdot (2h)^2}{6} = \frac{\frac{b}{2} \cdot 4h^2}{6} \]\[ = \frac{2bh^2}{6} = 2 \cdot \frac{bh^2}{6} \]Der Querschnitt ist gleich gross, der Balken trägt trotzdem mehr.', '(b/2*(2*h)**2/6)/(b*h**2/6)'),
  t(r'Ein Balken ist hochkant dreimal so hoch wie breit, \(h = 3b\). Jemand legt ihn flach hin. Auf welchen Bruchteil sinkt \(W\)?', r'Auf \(\frac{1}{3}\)', r'Hochkant: Breite \(b\), Höhe \(3b\).\[ \frac{b \cdot (3b)^2}{6} = \frac{9b^3}{6} \]Flach: Breite \(3b\), Höhe \(b\).\[ \frac{3b \cdot b^2}{6} = \frac{3b^3}{6} \]Der Quotient flach durch hochkant ist \(\frac{3}{9} = \frac{1}{3}\). Die Höhe zählt mehr, weil sie im Quadrat vorkommt.',
    '(3*b*b**2/6)/(b*(3*b)**2/6)', werte=dict(h='3*b')),
 ]),
]
