r"""Lernpfad 2.3 Lineare Gleichungssysteme (Grundlagenfach): nur die Aufgaben. Felder: lernpfad_s1_3.py und verify_lernpfade.py.

Eigene Aufgaben: Nichts aus Lehrbüchern übernehmen (öffentliches Repo) und keine Zahlen aus dem übrigen Material zu 2.3 wiederholen.
Abgrenzung: Hier werden Systeme gelöst und gedeutet. Der Ansatz ohne Lösung, Äquivalenz und Grundbegriffe gehören zu 2.1, Gleichungen mit
einer Unbekannten zu 2.2, Geraden aufstellen und deuten zu 3.2. Gauss-Schema und Cramersche Regel gehen über den Lehrplan hinaus und fehlen.

HILFEN    Das System steht als LaTeX-Zeilen in der Aufgabe. Dieselben Zeilen löst lm() bzw. loes() mit exakten Brüchen, ohne Verfahren aus dem
          Lösungsweg; sys_(…) baut damit pruefung und werte einer Teilaufgabe. fall() nennt den Lösungsfall, sonderwerte() sucht die Werte
          eines Parameters, bei denen es nicht genau eine Lösung gibt.
"""
import functools
import re
from fractions import Fraction as F
from math import gcd, isclose, sqrt

from lernpfad_bild import BLAU, GRAU, GRUEN, ORANGE, SCHWARZ, achse, figur, graph_frei, kreis, name, ruecke, schrift, strecke, tafel, vieleck

TS, TM = 'grundlagen/g2-3-lineare-gleichungssysteme.html', 'grundlagen/g2-modellieren.html'
SEITE = dict(datei='lernpfade/gleichungssysteme.html', nr='2.3', titel='Lineare Gleichungssysteme', matrix='g2', nav='g2-3',
             lead='38 Aufgaben mit 106 Teilaufgaben, vom Zahlenpaar bis zu drei Unbekannten und Parametern. Zu jeder Aufgabe gibt es das '
                  'Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Lineare Gleichungen lösen, zum Beispiel \(3(x - 2) = x + 4\), mit Brüchen rechnen und eine Gerade wie '
                       r'\(y = \frac{1}{2}x + 3\) zeichnen.',
             vorlink=[('Themenseite 2.2a Lineare Gleichungen', 'grundlagen/g2-2a-lineare-gleichungen.html'),
                      ('Themenseite 3.2 Lineare Funktionen', 'grundlagen/g3-2-lineare-funktionen.html')],
             einstieg=[('der Themenseite 2.3', TS)],
             themen=[('Was eine Lösung ist', TS + '#definition'),
                     ('Lösung im Koordinatensystem', TS + '#darstellungen'),
                     ('Einsetzen, Gleichsetzen, Addieren', TS + '#verfahren'),
                     ('Vom Text zum System', TM + '#definition'),
                     ('Eine, keine oder unendlich viele Lösungen', TS + '#loesungsfaelle'),
                     ('Lösungsfall mit Parameter', TS + '#parameter-k'),
                     ('Auflösen mit Parametern', TS + '#parameter-aufloesen'),
                     ('Unbekannte im Nenner oder unter der Wurzel', TS + '#substitution'),
                     ('Drei Variablen', TS + '#dreidim')],
             kurz=['Gleichungssysteme lösen', 'Lösungsmenge grafisch deuten'],
             anwendung='Hier geht es um Sachsituationen. Entscheide selbst, welche Gleichungen du brauchst.')
# Richtzeit in Minuten je Stufe, auf die Kompetenzen verteilt (Annahmen, nicht erprobt)
ZEIT = dict(kern=[150, 40], vertiefung=[32, 10], zusatz=[22, 0], anwendung=50)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
UMFANG = {('kern', '2.3-1'): 58, ('kern', '2.3-2'): 22, ('vertiefung', '2.3-1'): 9, ('vertiefung', '2.3-2'): 2,
          ('zusatz', '2.3-1'): 4, ('anwendung', ''): 11}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann


def t(text, resultat, loesung, pruefung, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **mehr)


# ── Hilfen für den Selbsttest: Sie rechnen das Resultat aus den Gleichungen der Aufgabe ─────────────────────────────────────────
@functools.lru_cache(maxsize=4096)
def python(tex):
    """Eine Seite einer Gleichung als Python-Ausdruck, Zahlen als genaue Brüche."""
    s = re.sub(r'\\left|\\right|\\,', '', tex).replace('\\dfrac', '\\frac')
    while '\\frac' in s:
        s, n = re.subn(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        if not n:
            s = re.sub(r'\\sqrt\{([^{}]*)\}', r'wurzel(\1)', s)
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'wurzel(\1)', s).replace('\\cdot', '*')
    aus = []
    for z in re.findall(r'\d+(?:\.\d+)?|wurzel|[a-zA-Z]|[-+*/()^]', s):
        if aus and re.match(r'[\da-zA-Z(]', z) and re.match(r"F\(|[a-zA-Z)]", aus[-1]) and aus[-1] != 'wurzel':
            aus.append('*')
        aus.append(f"F('{z}')" if z[0].isdigit() else '**' if z == '^' else z)
    return ''.join(aus)


def seiten(gl, werte):
    """Linke minus rechte Seite an der Stelle werte."""
    links, rechts = (eval(python(s), {'F': F, 'wurzel': sqrt}, werte) for s in gl.split('='))
    return links - rechts


def zeilen(gl, v, par):
    """Koeffizienten und Konstante je Gleichung, abgelesen aus Funktionswerten; prüft dabei, dass die Gleichung linear ist."""
    aus = []
    for g in gl:
        f = lambda *p: seiten(g, {**dict(zip(v, map(F, p))), **par})
        null = f(*[0] * len(v))
        k = [f(*[int(i == j) for j in range(len(v))]) - null for i in range(len(v))]
        probe = [3, -5, 7][:len(v)]
        if not isclose(f(*probe), null + sum(a * b for a, b in zip(k, probe)), abs_tol=1e-9):
            raise ValueError(f'nicht linear: {g}')
        aus.append([*k, -null])
    return aus


def stufenform(gl, v, par):
    m, r, null = zeilen(gl, v, par), 0, lambda z: abs(z) < 1e-9
    pivot = []
    for s in range(len(v)):
        p = max(range(r, len(m)), key=lambda i: abs(m[i][s]), default=None)
        if p is None or null(m[p][s]):
            continue
        m[r], m[p] = m[p], m[r]
        m[r] = [z / m[r][s] for z in m[r]]
        m = [z if i == r else [a - z[s] * b for a, b in zip(z, m[r])] for i, z in enumerate(m)]
        pivot.append(s)
        r += 1
    return m, pivot, any(not null(z[-1]) for z in m[r:])


@functools.lru_cache(maxsize=None)
def fall(*gl, v='xy', **par):
    _, pivot, falsch = stufenform(gl, v, par)
    return 'keine Lösung' if falsch else 'genau eine Lösung' if len(pivot) == len(v) else 'unendlich viele Lösungen'


@functools.lru_cache(maxsize=None)
def loes(*gl, v='xy', **par):
    """Die eindeutige Lösung als Tupel in der Reihenfolge von v."""
    if fall(*gl, v=v, **par) != 'genau eine Lösung':
        raise ValueError('nicht eindeutig')
    return tuple(z[-1] for z in stufenform(gl, v, par)[0][:len(v)])


def bruch(z):
    z = F(z)
    return str(z) if z.denominator == 1 else rf"{'-' if z < 0 else ''}\frac{{{abs(z.numerator)}}}{{{z.denominator}}}"


def lm(*gl, v='xy', zurueck=None):
    """Lösungsmenge als LaTeX, für die drei Fälle bei zwei Variablen und für ein eindeutiges System mit drei. zurueck: Ausdrücke, die nach
    einer Substitution aus der Lösung wieder x, y (und z) machen."""
    art = fall(*gl, v=v)
    if zurueck:
        w = dict(zip(v, loes(*gl, v=v)))
        return r'\(\mathbb{L} = \{(' + r' \mid '.join(bruch(eval(z, {}, w)) for z in zurueck) + r')\}\)'
    if art == 'keine Lösung':
        return r'\(\mathbb{L} = \{\,\}\)'
    if art == 'genau eine Lösung':
        return r'\(\mathbb{L} = \{(' + r' \mid '.join(bruch(z) for z in loes(*gl, v=v)) + r')\}\)'
    a, b, c = next(z for z in stufenform(gl, v[::-1], {})[0] if z[0])          # y + b·x = c
    m = '' if b == -1 else '-' if b == 1 else bruch(-b)
    return rf"\(\mathbb{{L}} = \{{(x \mid {m}x{f' {chr(43) if c > 0 else chr(45)} {bruch(abs(c))}' if c else ''}) : x \in \mathbb{{R}}\}}\)"


def linear(gl):
    try:
        return bool(zeilen([gl], 'xy', {}))
    except (ValueError, ZeroDivisionError):
        return False


def grundform(gl):
    """(a, b, c) mit kleinsten ganzen Zahlen und a > 0."""
    k = zeilen([gl], 'xy', {})[0]
    n = functools.reduce(lambda p, q: p * q // gcd(p, q), [z.denominator for z in k])
    k = [int(z * n) for z in k]
    n = functools.reduce(gcd, k) * (1 if k[0] > 0 else -1)
    return tuple(z // n for z in k)


def paare(gl, zahlen):
    return ', '.join(rf'\(({x} \mid {y})\)' for x in zahlen for y in zahlen if seiten(gl, dict(x=F(x), y=F(y))) == 0)


SCHRITTE = {'(I) + (II)': (1, 1), '(I) − (II)': (1, -1), '2 · (I) + (II)': (2, 1), '(I) − 3 · (II)': (1, -3), '(I) in (II) einsetzen': None}


def schritt(*gl):
    """Welcher der Schritte lässt sofort eine Variable wegfallen? Es darf nur einer sein."""
    z1, z2 = zeilen(gl, 'xy', {})
    passt = [n for n, f in SCHRITTE.items() if f and any(f[0] * z1[i] + f[1] * z2[i] == 0 for i in (0, 1))]
    passt += ['(I) in (II) einsetzen'] if re.match(r'[xy] =', gl[0]) else []
    return passt[0] if len(passt) == 1 else str(passt)


@functools.lru_cache(maxsize=None)
def sonderwerte(*gl, p='a', v='xy', art=None):
    """Alle Parameterwerte auf einem Viertelraster, bei denen es nicht genau eine Lösung gibt (oder genau der Fall art eintritt)."""
    aus = [F(k, 4) for k in range(-80, 81)]
    return [z for z in aus if (fall(*gl, v=v, **{p: z}) == art if art else fall(*gl, v=v, **{p: z}) != 'genau eine Lösung')]


def lage(*gl):
    return lm(*gl) + {'keine Lösung': ', die Geraden sind parallel', 'unendlich viele Lösungen': ', die Geraden sind identisch',
                      'genau eine Lösung': ', die Geraden schneiden sich im Ursprung' if fall(*gl) == 'genau eine Lösung' and set(loes(*gl)) == {0}
                      else ', die Geraden schneiden sich'}[fall(*gl)]


# ── Ein System setzen und eine Teilaufgabe daraus bauen ──────────────────────────────────────────────────────────────────────────
def lgs(*gl):
    """Gleichungen untereinander mit geschweifter Klammer und Nummer. Jede Zeile ist eine eigene Formel: So rechnet der Selbsttest sie nach."""
    n = len(gl)
    klammer = (f'<svg viewBox="0 0 10 100" preserveAspectRatio="none" aria-hidden="true" style="position:absolute;left:0;top:0;width:9px;height:100%">'
               f'<path d="M9 1Q5 1 5 {24 / n:g}V{50 - 24 / n:g}Q5 50 1 50Q5 50 5 {50 + 24 / n:g}V{100 - 24 / n:g}Q5 99 9 99" stroke="{SCHWARZ}" stroke-width="1.4" '
               'vector-effect="non-scaling-stroke" fill="none"/></svg>')
    zeile = ''.join(rf'<span style="white-space:nowrap">\({g}\)</span><span style="color:{GRAU}">({"I" * (i + 1)})</span>' for i, g in enumerate(gl))
    return (f'<span style="display:inline-grid;position:relative;grid-template-columns:auto auto;gap:{9 if any('frac' in g for g in gl) else 3}px 14px;align-items:baseline;margin:2px 0;padding:1px 0 1px 15px">'
            + zeile + klammer + '</span>')


def sys_(gl, resultat, loesung, v='xy', vorn='', pruefung=None, **mehr):
    """Teilaufgabe «Löse das System»: pruefung rechnet die Lösungsmenge aus den Gleichungen, werte setzt sie in jede Zeile ein."""
    aufruf = f"{', '.join(map(repr, gl))}, v={v!r}"
    art = fall(*gl, v=v)
    if art == 'genau eine Lösung':
        mehr.setdefault('werte', {k: f'F({str(z)!r})' for k, z in zip(v, loes(*gl, v=v))})
    elif art == 'unendlich viele Lösungen':
        m, c = [(-z[1], z[2]) for z in stufenform(gl, v[::-1], {})[0] if z[0]][0]
        mehr.setdefault('werte', dict(x='2.5', y=f"{m}*2.5 + {c}"))
    return t(vorn + lgs(*gl), resultat, loesung, pruefung or (f'(lm({aufruf}), menge())' if art == 'keine Lösung' else f'lm({aufruf})'), **mehr)


# ── Bilder ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GERADEN = dict(g='y = -x + 3', h='y = 2x - 3', k='y = 0.5x + 3')


def als_funktion(gl):
    """Gleichung einer Geraden als Funktion y(x); bei einer Vertikalen die Zahl x."""
    a, b, c = map(float, zeilen([gl], 'xy', {})[0])
    return (lambda x: (c - a * x) / b) if b else c / a


def geraden(alt, fenster, linien, einheit=(24, 24), punkte=(), **rest):
    """linien: (Gleichung, Name, Stelle des Namens, dx, dy, Farbe); Vertikalen zeichnet graph_frei nicht, darum als eigene Strecke."""
    kurven, extra = [], ''
    links = 30 if fenster[0] > -1 and rest.get('zahlen', True) else 14
    for gl, n, bei, dx, dy, farbe in linien:
        f = als_funktion(gl)
        if callable(f):
            kurven.append(dict(f=f, farbe=farbe, **(dict(name=n, bei=bei, dx=dx, dy=dy) if n else {})))
        else:
            x = links + (f - fenster[0]) * einheit[0]
            extra += strecke(x, 14, x, 14 + (fenster[3] - fenster[2]) * einheit[1], farbe, 2.4) + (name(x + dx, 14 + (fenster[3] - bei) * einheit[1] + dy, n, farbe, 16) if n else '')
    return graph_frei(alt, fenster, kurven, punkte, einheit=einheit, extra=extra, **rest)


VIER = ruecke(geraden('Drei Geraden g, h und k. g fällt, h steigt steil, k steigt flach. Je zwei schneiden sich auf einem Gitterpunkt.', (-4, 6, -4, 7),
               [(GERADEN['g'], 'g', -3, 9, 0, BLAU), (GERADEN['h'], 'h', -0.2, -14, 4, ORANGE), (GERADEN['k'], 'k', -3, 0, -9, GRUEN)], einheit=(28, 28)), y3=(29, 2), ym3=(0, -5))
PAARE = {'Bild A': ('y = -2x + 4', 'y = -2x - 2'), 'Bild B': ('x = 2', 'y = -x + 1'), 'Bild C': ('y = x - 2', 'y = -x + 4'),
         'Bild D': ('y = 0.5x + 1', 'y = -0.5x + 3'), 'Bild E': ('y = 2x - 5', 'y = -2x + 7')}
FREI = {'Bild B': lambda svg: ruecke(svg, x2=(10, 0)), 'Bild C': lambda svg: achse(svg, 'x', 2, -26)}    # Zahl und Name, die auf einer Geraden lägen
FUENF = tafel([(n, FREI.get(n, str)(geraden(f'{n}: zwei Geraden im Koordinatensystem von −2 bis 5', (-2, 5, -3, 5), [(a, '', 0, 0, 0, BLAU), (b, '', 0, 0, 0, ORANGE)], einheit=(20, 20), text=(2, 2))))
               for n, (a, b) in PAARE.items()], spalten=3, breit=132)


def bildname(*gl):
    """Das Bild, in dem genau diese beiden Geraden stehen."""
    norm = lambda paar: {grundform(g) for g in paar}
    return [n for n, p in PAARE.items() if norm(p) == norm(gl)][0]


SKIZZE = [geraden('Steil fallende Gerade durch (0 | 1) und steigende Gerade durch (0 | −3), Schnittpunkt (1 | −2)', (-3, 5, -5, 5),
                  [('3x + y = 1', '(I)', -1, -16, 6, BLAU), ('x - y = 3', '(II)', 4, -14, -10, ORANGE)], punkte=[dict(x=1, y=-2, name='', farbe=SCHWARZ)]),
          geraden('Fallende Gerade durch (0 | −1) und steigende Gerade durch (0 | −4), Schnittpunkt (3 | −2)', (-4, 7, -6, 3),
                  [('x + 3y = -3', '(I)', 6, 4, -9, BLAU), ('2x - 3y = 12', '(II)', -2, 20, 8, ORANGE)], punkte=[dict(x=3, y=-2, name='', farbe=SCHWARZ)])]
BUESCHEL = geraden('Zwei Geraden schneiden sich in (3 | 5). Eine dritte, steigende Gerade geht durch denselben Punkt und schneidet die y-Achse bei −1.', (-1, 6, -5, 9),
                   [('y = 3x - 4', '', 0, 0, 0, BLAU), ('y = -x + 8', '', 0, 0, 0, ORANGE), ('y = 2x - 1', '', 0, 0, 0, GRUEN)], punkte=[dict(x=3, y=5, name='', farbe=SCHWARZ)], einheit=(24, 20))


def kosten():
    """Zwei Kostengeraden: x in Jahren, y in 1000 CHF."""
    return graph_frei('Koordinatensystem: x-Achse 0 bis 16 Jahre, y-Achse 0 bis 60 Tausend CHF. Die Gerade G beginnt bei 10 und steigt steil, die Gerade W beginnt bei 30 '
                      'und steigt flach. Sie schneiden sich.', (0, 16, 0, 60),
                      [dict(f=lambda x: 10 + 3 * x, farbe=ORANGE, name='G', bei=15, dx=-16, dy=-2), dict(f=lambda x: 30 + x, farbe=BLAU, name='W', bei=15, dx=0, dy=20)],
                      schritt=(2, 10), einheit=(17, 3.4), text=(1, 1),
                      extra=schrift(302, 210, 'Jahre', GRAU, 13, 'end') + schrift(52, 16, '(1000 CHF)', GRAU, 13, 'start'))


def schaltung():
    """Zwei Quellen mit je einem Widerstand, gemeinsamer Zweig mit R3 in der Mitte."""
    l, m, r, o, u = 44, 176, 308, 48, 196
    draht = lambda *p: ''.join(strecke(*a, *b, SCHWARZ, 1.8) for a, b in zip(p, p[1:]))
    quer = lambda x: vieleck([(x - 22, o - 8), (x + 22, o - 8), (x + 22, o + 8), (x - 22, o + 8)], SCHWARZ, 1.8, '#fff')
    quelle = lambda x: kreis(x, 126, 17, SCHWARZ, 1.8, '#fff') + strecke(x, 109, x, 143, SCHWARZ, 1.8)
    pfeil = lambda *p: strecke(*p, BLAU, 2.2, pfeil=True)
    return figur('Schaltplan mit zwei Maschen. Links die Quelle mit 12 Volt und der Widerstand R1, rechts die Quelle U2 und der Widerstand R2. Beide speisen den mittleren Zweig mit '
                 'R3. Der Strom I1 fliesst von links, I2 von rechts zum oberen Knoten, I3 fliesst in der Mitte nach unten.', 352, 212,
                 draht((m, o), (l, o), (l, u), (r, u), (r, o), (m, o), (m, u)), quer(100), quer(252), vieleck([(m - 8, 104), (m + 8, 104), (m + 8, 148), (m - 8, 148)], SCHWARZ, 1.8, '#fff'),
                 quelle(l), quelle(r), kreis(m, o, 3.5, SCHWARZ, 1, SCHWARZ), kreis(m, u, 3.5, SCHWARZ, 1, SCHWARZ),
                 name(100, 30, 'R', index='1'), name(252, 30, 'R', index='2'), name(m + 24, 131, 'R', index='3'), name(l + 32, 131, 'U', index='1'), name(r - 32, 131, 'U', index='2'),
                 pfeil(132, o, 162, o), pfeil(220, o, 190, o), pfeil(m, 60, m, 92), name(147, 72, 'I', BLAU, index='1'), name(206, 72, 'I', BLAU, index='2'), name(m - 16, 92, 'I', BLAU, index='3'))


HILFEN = dict(lm=lm, loes=loes, fall=fall, linear=linear, grundform=grundform, paare=paare, schritt=schritt, sonderwerte=sonderwerte, lage=lage, bildname=bildname, gerade=als_funktion,
              F=F, GER=GERADEN, SKIZZE=SKIZZE)
KEINE, VIELE = r'\(\mathbb{L} = \{\,\}\)', 'unendlich viele Lösungen'

AUFGABEN = [

 # ══ 2.3-1 Gleichungssysteme lösen: Kern (19 Aufgaben, 58 Teile) ═══════════════════════════════════════════════
 dict(id='k1', kompetenz='2.3-1', stufe='kern', titel='Zuordnen: Welches Paar passt?', rechner=False, lernen='p1',
  auftrag=r'Welches Zahlenpaar \((x \mid y)\) ist die Lösung des Systems? Setz ein, du musst nicht rechnerisch auflösen.',
  auswahl=[r'\((4 \mid -1)\)', r'\((-1 \mid 4)\)', r'\((2 \mid 5)\)', r'\((5 \mid 2)\)', r'\((-3 \mid -2)\)'], teile=[
  t(lgs(*g), r, l, f"lm(*{g!r}).replace(r'\\mathbb{{L}} = \\{{', '').replace(r'\\}}', '')", werte={k: str(z) for k, z in zip('xy', loes(*g))}) for g, r, l in [
   (('x + y = 3', '2x - y = 9'), r'\((4 \mid -1)\)', r'(I): \(4 + (-1) = 3\)<br>(II): \(2 \cdot 4 - (-1) = 9\)<br>Auch \((-1 \mid 4)\) erfüllt (I), aber (II) nicht: \(2 \cdot (-1) - 4 = -6\)'),
   (('y = 3x + 7', 'x + y = 3'), r'\((-1 \mid 4)\)', r'(I): \(4 = 3 \cdot (-1) + 7\)<br>(II): \(-1 + 4 = 3\)<br>Die Reihenfolge zählt: Zuerst steht \(x\), dann \(y\). Darum ist \((4 \mid -1)\) falsch.'),
   (('4x - y = 3', 'y - x = 3'), r'\((2 \mid 5)\)', r'(I): \(4 \cdot 2 - 5 = 3\)<br>(II): \(5 - 2 = 3\)'),
   (('x - 2y = 1', '3x + y = 17'), r'\((5 \mid 2)\)', r'(I): \(5 - 2 \cdot 2 = 1\)<br>(II): \(3 \cdot 5 + 2 = 17\)<br>Das Paar \((-3 \mid -2)\) erfüllt nur (I).')]
 ]),

 dict(id='k2', kompetenz='2.3-1', stufe='kern', titel='Linear oder nicht?', rechner=False, lernen='p1', bereich=(-6, 6),
  auftrag=r'Ist die Gleichung linear in \(x\) und \(y\)? Wenn ja, schreib sie in der Form \(a \cdot x + b \cdot y = c\) mit möglichst kleinen ganzen Zahlen und \(a \gt 0\).', teile=[
  t(r'\(y = \frac{3}{4}x - 2\)', r'Linear: \(3x - 4y = 8\)', r'Beidseitig mal \(4\):\[ 4y = 3x - 8 \]Die Variablen kommen auf eine Seite, die Zahl auf die andere: \(3x - 4y = 8\)', "(grundform('y = \\\\frac{3}{4}x - 2')[2], linear('y = \\\\frac{3}{4}x - 2'))", werte=dict(y='3/4*x - 2')),
  t(r'\(\frac{5}{x} + y = 2\)', 'Nicht linear', r'\(x\) steht im Nenner. \(\frac{5}{x}\) lässt sich nicht als «Zahl mal \(x\)» schreiben.', "'Linear' if linear('\\\\frac{5}{x} + y = 2') else 'Nicht linear'", werte=dict(y='2 - 5/x'), bedingung='abs(x) > 0.2'),
  t(r'\(\frac{x}{6} = 1 - \frac{y}{4}\)', r'Linear: \(2x + 3y = 12\)', r'Hier stehen nur Zahlen im Nenner, das ist erlaubt. Beidseitig mal \(12\):\[ 2x = 12 - 3y \]\[ 2x + 3y = 12 \]', "(grundform('\\\\frac{x}{6} = 1 - \\\\frac{y}{4}')[2], linear('\\\\frac{x}{6} = 1 - \\\\frac{y}{4}'))", werte=dict(y='4 - 2*x/3')),
  t(r'\((x - 2)^2 = x^2 + 8y\)', r'Linear: \(x + 2y = 1\)', r'Zuerst ausmultiplizieren:\[ x^2 - 4x + 4 = x^2 + 8y \]\(x^2\) fällt weg:\[ -4x + 4 = 8y \]\[ 4 = 4x + 8y \]Teile durch \(4\): \(x + 2y = 1\)', "(grundform('(x - 2)^2 = x^2 + 8y')[2], linear('(x - 2)^2 = x^2 + 8y'))", werte=dict(y='(1 - x)/2')),
 ]),

 dict(id='k3', kompetenz='2.3-1', stufe='kern', titel='Nur eine Gleichung', rechner=False, lernen='p1',
  auftrag=r'Gib alle Zahlenpaare \((x \mid y)\) an, welche die Gleichung erfüllen.', teile=[
  t(r'\(2x + 3y = 24\), beide Zahlen aus \(\mathbb{N}\) (mit \(0\))', r'\((0 \mid 8)\), \((3 \mid 6)\), \((6 \mid 4)\), \((9 \mid 2)\), \((12 \mid 0)\)',
    r'Löse nach \(x\) auf:\[ x = 12 - \frac{3}{2}y \]Ganzzahlig wird \(x\) nur für gerades \(y\). Setz \(y = 8\), dann \(6\), \(4\), \(2\) und \(0\) ein. Ab \(y = 10\) ist \(x\) negativ.', "paare('2x + 3y = 24', range(30))", werte=dict(x=['0', '-3'], y=['8', '10'])),
  t(r'\(5x - 2y = 1\), beide Zahlen ganz und von \(-5\) bis \(5\)', r'\((-1 \mid -3)\), \((1 \mid 2)\)',
    r'Löse nach \(y\) auf:\[ y = \frac{5x - 1}{2} \]Der Zähler muss gerade sein, also ist \(x\) ungerade. \(x = 1\) gibt \(y = 2\), \(x = -1\) gibt \(y = -3\). Bei \(x = 3\) ist \(y = 7\) schon zu gross, bei \(x = -3\) ist \(y = -8\) zu klein.', "paare('5x - 2y = 1', range(-5, 6))", werte=dict(x=['1', '-1', '3', '-3'], y=['2', '-3', '7', '-8'])),
  t(r'\(6x - 2y = 10\), beide Zahlen aus \(\mathbb{R}\)', r'\(\mathbb{L} = \{(x \mid 3x - 5) : x \in \mathbb{R}\}\)',
    r'\(x\) darfst du frei wählen, dann ist \(y\) festgelegt:\[ -2y = 10 - 6x \]\[ y = 3x - 5 \]Es gibt unendlich viele Paare. Sie bilden eine Gerade.', "lm('6x - 2y = 10')", werte=dict(y='3*x - 5')),
 ]),

 dict(id='k4', kompetenz='2.3-1', stufe='kern', titel='Erste Systeme', rechner=False, lernen='p3', auftrag='Bestimme die Lösungsmenge.', teile=[
  sys_(('y = 2x - 9', 'x + y = 6'), r'\(\mathbb{L} = \{(5 \mid 1)\}\)', r'\(y\) steht in (I) schon allein. Setz den Term in (II) ein:\[ x + (2x - 9) = 6 \]\[ 3x = 15 \]\[ x = 5 \]In (I): \(y = 2 \cdot 5 - 9 = 1\)<br>Probe in (II): \(5 + 1 = 6\)'),
  sys_(('y = -3x + 4', 'y = 2x + 14'), r'\(\mathbb{L} = \{(-2 \mid 10)\}\)', r'Beide Terme sind gleich \(y\), also sind sie auch untereinander gleich:\[ -3x + 4 = 2x + 14 \]\[ -5x = 10 \]\[ x = -2 \]In (II): \(y = 2 \cdot (-2) + 14 = 10\)<br>Probe in (I): \(-3 \cdot (-2) + 4 = 10\)'),
  sys_(('x = 4y + 3', '3x - 5y = 2'), r'\(\mathbb{L} = \{(-1 \mid -1)\}\)', r'Setz den Term für \(x\) in (II) ein, mit Klammer:\[ 3(4y + 3) - 5y = 2 \]\[ 12y + 9 - 5y = 2 \]\[ 7y = -7 \]\[ y = -1 \]In (I): \(x = 4 \cdot (-1) + 3 = -1\)<br>Probe in (II): \(3 \cdot (-1) - 5 \cdot (-1) = 2\)'),
  sys_(('5y = 2x + 4', '6x - 5y = 8'), r'\(\mathbb{L} = \{(3 \mid 2)\}\)', r'In (II) kommt \(5y\) als Ganzes vor. Du musst (I) also nicht durch \(5\) teilen:\[ 6x - (2x + 4) = 8 \]\[ 4x = 12 \]\[ x = 3 \]In (I): \(5y = 2 \cdot 3 + 4 = 10\), also \(y = 2\)<br>Probe in (II): \(6 \cdot 3 - 5 \cdot 2 = 8\)'),
 ]),

 dict(id='k5', kompetenz='2.3-1', stufe='kern', titel='Ein Zahlenpaar gesucht', rechner=False, lernen='p3',
  auftrag=r'Löse das System und ergänze: \(\mathbb{L} = \{(\;\ldots \mid \ldots\;)\}\)', teile=[
  sys_(('7x + 2y = -4', '7x + 5y = 11'), r'\(\mathbb{L} = \{(-2 \mid 5)\}\)', r'Vor \(x\) steht in beiden Gleichungen \(7\), darum fällt \(x\) beim Subtrahieren weg.<br>(II) − (I):\[ 3y = 15 \]\[ y = 5 \]In (I):\[ 7x + 10 = -4 \]\[ x = -2 \]Probe in (II): \(7 \cdot (-2) + 5 \cdot 5 = 11\)'),
  sys_(('8x - 3y = 17', '5x + 6y = -13'), r'\(\mathbb{L} = \{(1 \mid -3)\}\)', r'Weil \(6\) das Doppelte von \(3\) ist, multipliziere (I) mit \(2\):\[ 16x - 6y = 34 \]Addiere (II), \(y\) fällt weg:\[ 21x = 21 \]\[ x = 1 \]In (II):\[ 5 + 6y = -13 \]\[ y = -3 \]Probe in (I): \(8 \cdot 1 - 3 \cdot (-3) = 17\)'),
  sys_(('4x + 9y = 6', '6x - 5y = -28'), r'\(\mathbb{L} = \{(-3 \mid 2)\}\)', r'Bring \(x\) in beiden Gleichungen auf den Koeffizienten \(12\).<br>3 · (I):\[ 12x + 27y = 18 \]2 · (II):\[ 12x - 10y = -56 \]Die zweite Zeile von der ersten subtrahieren:\[ 37y = 74 \]\[ y = 2 \]In (I):\[ 4x + 18 = 6 \]\[ x = -3 \]Probe in (II): \(6 \cdot (-3) - 5 \cdot 2 = -28\)'),
 ]),

 dict(id='k6', kompetenz='2.3-1', stufe='kern', titel='Zuordnen: Der erste Schritt', rechner=False, lernen='p3',
  auftrag='Welcher Schritt führt sofort auf eine Gleichung mit nur einer Variablen?', auswahl=list(SCHRITTE), teile=[
  t(lgs(*g), r, l, f'schritt(*{g!r})', werte={k: str(z) for k, z in zip('xy', loes(*g))}) for g, r, l in [
   (('6x + 5y = 8', '3x - 5y = 19'), '(I) + (II)', r'\(5y\) und \(-5y\) heben sich beim Addieren auf:\[ 9x = 27 \]'),
   (('4x - 7y = 1', '4x + 3y = 11'), '(I) − (II)', r'\(4x\) steht in beiden Gleichungen. Beim Subtrahieren fällt es weg:\[ -10y = -10 \]'),
   (('3x + 2y = 8', '5x - 4y = 6'), '2 · (I) + (II)', r'2 · (I) macht aus \(2y\) das Gegenstück zu \(-4y\):\[ 6x + 4y = 16 \]Addiert mit (II):\[ 11x = 22 \]'),
   (('y = 5 - 2x', '4x + 3y = 9'), '(I) in (II) einsetzen', r'\(y\) steht in (I) schon allein:\[ 4x + 3(5 - 2x) = 9 \]\[ -2x = -6 \]')]
 ]),

 dict(id='k7', kompetenz='2.3-1', stufe='kern', titel='Aussagen prüfen', rechner=False, lernen='p3', auftrag='Richtig oder falsch? Begründe oder nenne ein Gegenbeispiel.', teile=[
  t(r'Das System aus \(x + y = 9\) und \(x - y = 5\) hat zwei Lösungen, nämlich \(7\) und \(2\).', 'Falsch', r'\(x = 7\) und \(y = 2\) gehören zusammen. Es ist eine einzige Lösung, das Paar \((7 \mid 2)\).', "fall('x + y = 9', 'x - y = 5') != 'genau eine Lösung'", werte=dict(x='7', y='2')),
  t(r'Multipliziert man eine der beiden Gleichungen beidseitig mit \(-3\), so ändert sich die Lösungsmenge des Systems nicht.', 'Richtig', r'Beidseitig mit einer Zahl ungleich null zu multiplizieren ist eine Äquivalenzumformung. Mit \(0\) ginge es nicht: Aus der Gleichung würde \(0 = 0\) und die Bedingung wäre verloren.',
    "all(lm(f'{a}x + 2y = {c}', '5x - y = 4') == lm(f'{-3*a}x - 6y = {-3*c}', '5x - y = 4') for a in range(1, 5) for c in range(1, 5))"),
  t(r'Kommt \(y\) in beiden Gleichungen vor, so darfst du den berechneten Wert von \(x\) in (I) oder in (II) einsetzen. Beide geben dasselbe \(y\).', 'Richtig', r'Das gesuchte Paar erfüllt beide Gleichungen. Nimm die einfachere und benutze die andere für die Probe.',
    "all(gleich(loes('3x - 2y = 1', f'x = {x}')[1], loes(f'{a}x + 5y = {a*x + 5*(3*x - 1)/2}', f'x = {x}')[1]) for a in (1, 2) for x in (1, 3))"),
 ]),

 dict(id='k8', kompetenz='2.3-1', stufe='kern', titel='Zuerst ordnen', rechner=False, lernen='p3', auftrag='Bestimme die Lösungsmenge.', teile=[
  sys_(('4x = 3y + 4', '9(y - 1) = -2x'), r'\(\mathbb{L} = \{(\frac{3}{2} \mid \frac{2}{3})\}\)', r'Bring beide Gleichungen auf dieselbe Form:\[ 4x - 3y = 4 \]\[ 2x + 9y = 9 \]Die erste mal \(3\), dann die zweite addieren:\[ 14x = 21 \]\[ x = \frac{3}{2} \]In die erste:\[ 6 - 3y = 4 \]\[ y = \frac{2}{3} \]Probe in (II): \(9 \cdot \left(\frac{2}{3} - 1\right) = -3\) und \(-2 \cdot \frac{3}{2} = -3\)'),
  sys_((r'\dfrac{x}{2} + \dfrac{y}{3} = 1', r'\dfrac{x}{4} - \dfrac{y}{9} = 3'), r'\(\mathbb{L} = \{(8 \mid -9)\}\)', r'Nenner beseitigen: (I) mal \(6\), (II) mal \(36\).\[ 3x + 2y = 6 \]\[ 9x - 4y = 108 \]Das Doppelte der ersten Zeile zur zweiten addieren:\[ 15x = 120 \]\[ x = 8 \]\[ 2y = 6 - 24 = -18 \]\[ y = -9 \]Probe in (II): \(\frac{8}{4} - \frac{-9}{9} = 2 + 1 = 3\)'),
  sys_(('(x + 5)(y - 1) = (x + 2)(y + 3)', '(x + 4)(y - 2) = (x + 2)y'), r'\(\mathbb{L} = \{(1 \mid 5)\}\)', r'(I) ausmultiplizieren. Das Produkt \(xy\) steht links und rechts und fällt weg:\[ xy - x + 5y - 5 = xy + 3x + 2y + 6 \]\[ -4x + 3y = 11 \]Ebenso (II):\[ xy - 2x + 4y - 8 = xy + 2y \]\[ y = x + 4 \]Einsetzen:\[ -4x + 3(x + 4) = 11 \]\[ -x = -1 \]\[ x = 1 \]\[ y = 1 + 4 = 5 \]Probe in (I): \(6 \cdot 4 = 24\) und \(3 \cdot 8 = 24\)<br>Probe in (II): \(5 \cdot 3 = 15\) und \(3 \cdot 5 = 15\)'),
 ]),

 dict(id='k9', kompetenz='2.3-1', stufe='kern', titel='Falsch gerechnet', rechner=False, lernen='p3', lang=True, auftrag='In der Rechnung steckt genau ein Fehler. Beschreibe ihn und gib die richtige Lösung an.', teile=[
  t(lgs('5x - 2y = 4', '3x - 2y = -4') + r'<br>Rechnung: (I) − (II) gibt \(2x = 0\), also \(x = 0\) und mit (I) \(y = -2\).', r'Auf der rechten Seite ist ein Vorzeichen falsch: \(x = 4\), \(y = 8\)',
    r'Beim Subtrahieren wird auch die rechte Seite subtrahiert:\[ 4 - (-4) = 8 \]Also ist\[ 2x = 8 \]\[ x = 4 \]In (I):\[ 20 - 2y = 4 \]\[ y = 8 \]Die Probe in (II) hätte den Fehler gezeigt: \(3 \cdot 0 - 2 \cdot (-2) = 4\), verlangt ist \(-4\).', "loes('5x - 2y = 4', '3x - 2y = -4')", werte=dict(x=['4', '0'], y=['8', '-2'])),
  t(lgs('x = 3 - 2y', '4x + 3y = 2') + r'<br>Rechnung: (I) in (II) gibt \(4 \cdot 3 - 2y + 3y = 2\), also \(y = -10\) und mit (I) \(x = 23\).', r'Beim Einsetzen fehlt die Klammer: \(x = -1\), \(y = 2\)',
    r'Der Faktor \(4\) gehört zum ganzen Term für \(x\):\[ 4(3 - 2y) + 3y = 2 \]\[ 12 - 8y + 3y = 2 \]\[ -5y = -10 \]\[ y = 2 \]In (I): \(x = 3 - 2 \cdot 2 = -1\)<br>Probe in (II): \(4 \cdot (-1) + 3 \cdot 2 = 2\)', "loes('x = 3 - 2y', '4x + 3y = 2')", werte=dict(x=['-1', '23'], y=['2', '-10'])),
 ]),

 dict(id='k10', kompetenz='2.3-1', stufe='kern', titel='Zwei Bedingungen', rechner=False, lernen='p4', lang=True, auftrag='Lege die Unbekannten fest, stelle ein Gleichungssystem auf und löse es.', teile=[
  t(r'Addiert man zur ersten Zahl die Hälfte der zweiten, so erhält man \(50\). Addiert man zur zweiten Zahl ein Drittel der ersten, so erhält man ebenfalls \(50\). Wie heissen die beiden Zahlen?', r'Die erste Zahl ist \(30\), die zweite \(40\).',
    r'\(x\): erste Zahl, \(y\): zweite Zahl.\[ x + \frac{y}{2} = 50 \]\[ y + \frac{x}{3} = 50 \]Die erste mal \(2\), die zweite mal \(3\):\[ 2x + y = 100 \]\[ x + 3y = 150 \]Aus der ersten: \(y = 100 - 2x\)<br>Einsetzen:\[ x + 3(100 - 2x) = 150 \]\[ -5x = -150 \]\[ x = 30 \]\[ y = 100 - 2 \cdot 30 = 40 \]Probe am Text: \(30 + 20 = 50\) und \(40 + 10 = 50\)', "loes('x + \\\\frac{y}{2} = 50', 'y + \\\\frac{x}{3} = 50')", werte=dict(x='30', y='40')),
  t(r'Wird ein Rechteck \(3\) cm länger und \(2\) cm schmaler, so bleibt seine Fläche gleich. Auch wenn es \(3\) cm kürzer und \(4\) cm breiter wird, bleibt die Fläche gleich. Wie lang und wie breit ist es?', r'Länge \(9\text{ cm}\), Breite \(8\text{ cm}\)',
    r'\(a\): Länge, \(b\): Breite in cm. Die Fläche ist \(ab\).\[ (a + 3)(b - 2) = ab \]\[ (a - 3)(b + 4) = ab \]Ausmultipliziert fällt \(ab\) weg:\[ -2a + 3b = 6 \]\[ 4a - 3b = 12 \]Addieren:\[ 2a = 18 \]\[ a = 9 \]\[ 3b = 6 + 2 \cdot 9 = 24 \]\[ b = 8 \]Probe: \(9 \cdot 8 = 72\), \(12 \cdot 6 = 72\) und \(6 \cdot 12 = 72\)', "loes('(a + 3)(b - 2) = ab', '(a - 3)(b + 4) = ab', v='ab')", werte=dict(a='9', b='8')),
  t(r'Jonas hat zwei Konten. Auf dem zweiten liegen CHF \(6000\) mehr als auf dem ersten. Das erste wird zu \(1.2\,\%\) verzinst, das zweite zu \(1.8\,\%\). Nach einem Jahr erhält er zusammen CHF \(528\) Zins. Wie viel lag am Anfang auf jedem Konto?', r'CHF \(14\,000\) auf dem ersten, CHF \(20\,000\) auf dem zweiten',
    r'\(x\), \(y\): Beträge in CHF auf dem ersten und auf dem zweiten Konto. Eine Gleichung vergleicht die Beträge, die andere zählt den Zins:\[ y = x + 6000 \]\[ 0.012x + 0.018y = 528 \]Einsetzen:\[ 0.012x + 0.018(x + 6000) = 528 \]\[ 0.03x + 108 = 528 \]\[ 0.03x = 420 \]\[ x = 14\,000 \]\[ y = 14\,000 + 6000 = 20\,000 \]Probe: \(0.012 \cdot 14\,000 + 0.018 \cdot 20\,000 = 168 + 360 = 528\)', "loes('y = x + 6000', '0.012x + 0.018y = 528')", werte=dict(x='14000', y='20000')),
 ]),

 dict(id='k11', kompetenz='2.3-1', stufe='kern', titel='Unterwegs', rechner=False, lernen='p4', lang=True, auftrag='Rechne mit konstanten Geschwindigkeiten.', teile=[
  t(r'Ein Rollband im Flughafen läuft mit \(0.5\) m/s. Mia geht darauf in Laufrichtung und ist nach \(40\) s am anderen Ende. Neben dem Band braucht sie für dieselbe Strecke \(56\) s, wenn sie gleich schnell geht. Wie schnell geht Mia, und wie lang ist das Band?', r'Mia geht \(1.25\text{ m/s}\), das Band ist \(70\text{ m}\) lang',
    r'\(v\): Geschwindigkeit von Mia in m/s, \(s\): Länge des Bands in m. Auf dem Band kommt sie mit \(v + 0.5\) voran. Weg ist Geschwindigkeit mal Zeit:\[ s = 40(v + 0.5) \]\[ s = 56v \]Gleichsetzen:\[ 40v + 20 = 56v \]\[ 16v = 20 \]\[ v = 1.25 \]\[ s = 56 \cdot 1.25 = 70 \]Probe auf dem Band: \(40 \cdot 1.75 = 70\)', "loes('s = 40(v + 0.5)', 's = 56v', v='vs')", werte=dict(v='1.25', s='70')),
  t(r'Ein Zug fährt mit konstanter Geschwindigkeit in \(8\) s an einem Signal vorbei. Für einen \(300\) m langen Tunnel braucht er \(20\) s, von der Einfahrt der Spitze bis zur Ausfahrt des letzten Wagens. Wie lang ist der Zug, und wie schnell fährt er?', r'\(200\text{ m}\) lang, \(25\text{ m/s}\)',
    r'\(l\): Länge des Zugs in m, \(v\): Geschwindigkeit in m/s. Am Signal fährt der Zug gerade seine eigene Länge weit. Beim Tunnel sind es die Länge des Tunnels und seine eigene:\[ l = 8v \]\[ l + 300 = 20v \]Einsetzen:\[ 8v + 300 = 20v \]\[ 12v = 300 \]\[ v = 25 \]\[ l = 8 \cdot 25 = 200 \]Probe: \(200 + 300 = 500\) und \(20 \cdot 25 = 500\)<br>In km/h sind das \(25 \cdot 3.6 = 90\).', "loes('l = 8v', 'l + 300 = 20v', v='lv')", werte=dict(l='200', v='25')),
 ]),

 dict(id='k12', kompetenz='2.3-1', stufe='kern', titel='Zwei Angaben, zwei Zahlen', rechner=False, lernen='p4', lang=True, auftrag='Bestimme die gesuchten Zahlen mit einem Gleichungssystem.', teile=[
  t(r'Die Länge \(y\) einer Feder (in cm) hängt linear von der Zugkraft \(x\) (in N) ab: \(y = ax + b\). Bei \(3\) N misst sie \(17\) cm, bei \(7\) N \(25\) cm. Bestimme \(a\) und \(b\).', r'\(a = 2\), \(b = 11\)',
    r'Jede Messung gibt eine Gleichung:\[ 3a + b = 17 \]\[ 7a + b = 25 \]Subtrahieren (zweite minus erste):\[ 4a = 8 \]\[ a = 2 \]\[ b = 17 - 3 \cdot 2 = 11 \]Die Feder ist ohne Last \(11\) cm lang und wird je Newton \(2\) cm länger.', "loes('3a + b = 17', '7a + b = 25', v='ab')", werte=dict(x='3', y='17')),
  t(r'Eine Monteurin verrechnet eine feste Anfahrt und einen Ansatz pro Stunde. Ein Einsatz von \(2.5\) Stunden kostet CHF \(290\). Ab \(4\) Stunden ist der Stundenansatz \(10\,\%\) tiefer, und zwar für alle Stunden. Ein Einsatz von \(4\) Stunden kostet CHF \(400\). Wie hoch sind die Anfahrt und der normale Stundenansatz?', r'Anfahrt CHF \(40\), normaler Ansatz CHF \(100\) pro Stunde',
    r'\(p\): Anfahrt in CHF, \(s\): normaler Ansatz in CHF pro Stunde. Der tiefere Ansatz ist \(0.9s\).\[ p + 2.5s = 290 \]\[ p + 4 \cdot 0.9s = 400 \]Subtrahieren (zweite minus erste):\[ 1.1s = 110 \]\[ s = 100 \]\[ p = 290 - 250 = 40 \]Probe: \(40 + 4 \cdot 90 = 400\)', "loes('p + 2.5s = 290', 'p + 4 \\\\cdot 0.9s = 400', v='ps')", werte=dict(p='40', s='100')),
  t(r'Der Graph von \(y = ax^2 + c\) geht durch die Punkte \((1 \mid 5)\) und \((3 \mid -11)\). Bestimme \(a\) und \(c\).', r'\(a = -2\), \(c = 7\)',
    r'Setz die Koordinaten beider Punkte ein. In \(a\) und \(c\) sind die Gleichungen linear:\[ a + c = 5 \]\[ 9a + c = -11 \]Subtrahieren (zweite minus erste):\[ 8a = -16 \]\[ a = -2 \]\[ c = 5 - (-2) = 7 \]', "loes('a + c = 5', '9a + c = -11', v='ac')", werte=dict(x='1', y='5')),
 ]),

 dict(id='k13', kompetenz='2.3-1', stufe='kern', titel='Buchstaben im System', rechner=False, lernen='p7', bereich=(-6, 6), auftrag=r'Löse nach \(x\) und \(y\) auf. Die anderen Buchstaben sind Parameter.', teile=[
  t(lgs('x + 2y = 7k', '3x - y = 0'), r'\(x = k\), \(y = 3k\)', r'Rechne mit \(k\) wie mit einer Zahl. Aus (II): \(y = 3x\)<br>In (I):\[ x + 6x = 7k \]\[ x = k \]\[ y = 3k \]Probe in (I): \(k + 2 \cdot 3k = 7k\)', "loes('x + 2y = 7k', '3x - y = 0', k=k)", werte=dict(x='k', y='3*k')),
  t(lgs('x + y = 3a', 'x - y = a - 2b'), r'\(x = 2a - b\), \(y = a + b\)', r'(I) + (II):\[ 2x = 4a - 2b \]\[ x = 2a - b \]In (I):\[ y = 3a - (2a - b) = a + b \]Probe in (II): \((2a - b) - (a + b) = a - 2b\)', "loes('x + y = 3a', 'x - y = a - 2b', a=a, b=b)", werte=dict(x='2*a - b', y='a + b')),
  t(lgs('2x + y = 4a - 2', 'ax - y = a^2 - 3a') + r'<br>für \(a \neq -2\)', r'\(x = a - 1\), \(y = 2a\)', r'(I) + (II), \(y\) fällt weg:\[ 2x + ax = a^2 + a - 2 \]Links \(x\) ausklammern, rechts in Faktoren zerlegen:\[ (a + 2)x = (a + 2)(a - 1) \]Wegen \(a \neq -2\) darfst du durch \(a + 2\) teilen:\[ x = a - 1 \]In (I):\[ y = 4a - 2 - 2(a - 1) = 2a \]Probe in (II): \(a(a - 1) - 2a = a^2 - 3a\)', "loes('2x + y = 4a - 2', 'ax - y = a^2 - 3a', a=a)", werte=dict(x='a - 1', y='2*a'), bedingung='abs(a + 2) > 0.3'),
 ]),

 dict(id='k14', kompetenz='2.3-1', stufe='kern', titel='Je nach Parameter', rechner=False, lernen='p7', lang=True, bereich=(-6, 6),
  auftrag=r'Löse nach \(x\) und \(y\) auf. Untersuche auch die Werte des Parameters, für die es nicht genau eine Lösung gibt.', teile=[
  t(lgs('ax + 2y = a', 'x - y = 2'), r'\(a \neq -2\): \(x = \dfrac{a + 4}{a + 2}\), \(y = \dfrac{-a}{a + 2}\)<br>\(a = -2\): \(\mathbb{L} = \{\,\}\)', r'(I) + 2 · (II), \(y\) fällt weg:\[ (a + 2)x = a + 4 \]Durch \(a + 2\) darfst du nur teilen, wenn der Term nicht null ist.<br><strong>Fall</strong> \(a \neq -2\):\[ x = \frac{a + 4}{a + 2} \]Aus (II):\[ y = x - 2 = \frac{a + 4 - 2(a + 2)}{a + 2} = \frac{-a}{a + 2} \]<strong>Fall</strong> \(a = -2\): Links steht \(0 \cdot x\), rechts \(2\). Das geht für keine Zahl \(x\), also gibt es keine Lösung.',
    "(sonderwerte('ax + 2y = a', 'x - y = 2')[0], *loes('ax + 2y = a', 'x - y = 2', a=a), fall('ax + 2y = a', 'x - y = 2', a=-2) == 'keine Lösung', len(sonderwerte('ax + 2y = a', 'x - y = 2')) == 1)", werte=dict(x='(a + 4)/(a + 2)', y='-a/(a + 2)'), bedingung='abs(a + 2) > 0.3'),
  t(lgs('x + by = b', 'x + y = 1'), r'\(b \neq 1\): \(x = 0\), \(y = 1\)<br>\(b = 1\): \(\mathbb{L} = \{(x \mid 1 - x) : x \in \mathbb{R}\}\)', r'(I) − (II):\[ by - y = b - 1 \]\[ (b - 1)y = b - 1 \]<strong>Fall</strong> \(b \neq 1\): Teilen durch \(b - 1\) gibt \(y = 1\), mit (II) \(x = 0\). Die Lösung ist für alle diese \(b\) dieselbe.<br><strong>Fall</strong> \(b = 1\): Beide Gleichungen heissen \(x + y = 1\). Jedes Paar mit \(y = 1 - x\) ist eine Lösung:\[ \mathbb{L} = \{(x \mid 1 - x) : x \in \mathbb{R}\} \]',
    "(sonderwerte('x + by = b', 'x + y = 1', p='b')[0], *loes('x + by = b', 'x + y = 1', b=b), fall('x + by = b', 'x + y = 1', b=1) == 'unendlich viele Lösungen')", werte=dict(x='0', y='1')),
  t(lgs('ax + 3y = 6', '3x + ay = 6'), r'\(a \neq 3\) und \(a \neq -3\): \(x = \dfrac{6}{a + 3}\), \(y = \dfrac{6}{a + 3}\)<br>\(a = 3\): \(\mathbb{L} = \{(x \mid 2 - x) : x \in \mathbb{R}\}\)<br>\(a = -3\): \(\mathbb{L} = \{\,\}\)', r'\(a\) · (I) − 3 · (II), \(y\) fällt weg:\[ a^2x - 9x = 6a - 18 \]\[ (a + 3)(a - 3)x = 6(a - 3) \]<strong>Fall</strong> \(a \neq 3\) und \(a \neq -3\):\[ x = \frac{6(a - 3)}{(a + 3)(a - 3)} = \frac{6}{a + 3} \]Aus (I) folgt\[ 3y = 6 - \frac{6a}{a + 3} = \frac{18}{a + 3} \]\[ y = \frac{6}{a + 3} \]<strong>Fall</strong> \(a = 3\): Beide Gleichungen heissen \(3x + 3y = 6\), also \(y = 2 - x\).\[ \mathbb{L} = \{(x \mid 2 - x) : x \in \mathbb{R}\} \]<strong>Fall</strong> \(a = -3\): Addierst du (I) und (II), steht links \(0\) und rechts \(12\). Das ist ein Widerspruch, es gibt keine Lösung.',
    "(max(sonderwerte('ax + 3y = 6', '3x + ay = 6')), min(sonderwerte('ax + 3y = 6', '3x + ay = 6')), *loes('ax + 3y = 6', '3x + ay = 6', a=a), fall('ax + 3y = 6', '3x + ay = 6', a=3) == 'unendlich viele Lösungen', fall('ax + 3y = 6', '3x + ay = 6', a=-3) == 'keine Lösung')", werte=dict(x=['6/(a + 3)', '5'], y=['6/(a + 3)', '-3']), bedingung='abs(abs(a) - 3) > 0.3'),
 ]),

 dict(id='k15', kompetenz='2.3-1', stufe='kern', titel='Parameter gesucht', rechner=False, lernen='p7', lang=True, auftrag='Bestimme die Parameter.', teile=[
  t(lgs('ax + 2y = 4', '3x - by = 13') + r'<br>Die Lösung ist \((2 \mid -1)\). Bestimme \(a\) und \(b\).', r'\(a = 3\), \(b = 7\)', r'Setz \(x = 2\) und \(y = -1\) in beide Gleichungen ein.<br>(I):\[ 2a - 2 = 4 \]\[ a = 3 \](II):\[ 6 + b = 13 \]\[ b = 7 \]', "loes('2a + 2(-1) = 4', '3 \\\\cdot 2 - b(-1) = 13', v='ab')", werte=dict(x='2', y='-1')),
  t(r'Die Gleichung \(ax + by = 12\) hat die Lösungen \((2 \mid 3)\) und \((6 \mid -3)\). Bestimme \(a\) und \(b\).', r'\(a = 3\), \(b = 2\)', r'Jedes Paar erfüllt die Gleichung. Setz beide ein:\[ 2a + 3b = 12 \]\[ 6a - 3b = 12 \]Addieren:\[ 8a = 24 \]\[ a = 3 \]In die erste:\[ 6 + 3b = 12 \]\[ b = 2 \]', "loes('2a + 3b = 12', '6a - 3b = 12', v='ab')", werte=dict(x=['2', '6'], y=['3', '-3'])),
  t(lgs('x + y = a', 'x - y = 3a - 4', '2x + 3y = 7') + r'<br>Für welchen Wert von \(a\) gibt es ein Paar \((x \mid y)\), das alle drei Gleichungen erfüllt? Gib auch das Paar an.', r'\(a = 5\) mit \(x = 8\) und \(y = -3\)', r'Behandle \(a\) wie eine dritte Unbekannte. (I) + (II):\[ 2x = 4a - 4 \]\[ x = 2a - 2 \]In (I):\[ y = a - (2a - 2) = 2 - a \]Beides in (III):\[ 2(2a - 2) + 3(2 - a) = 7 \]\[ a + 2 = 7 \]\[ a = 5 \]Damit ist \(x = 2 \cdot 5 - 2 = 8\) und \(y = 2 - 5 = -3\).<br>Probe in (III): \(2 \cdot 8 + 3 \cdot (-3) = 7\)', "loes('x + y = a', 'x - y = 3a - 4', '2x + 3y = 7', v='axy')", werte=dict(x='8', y='-3')),
 ]),

 dict(id='k16', kompetenz='2.3-1', stufe='kern', titel='Drei Gleichungen mit Lücken', rechner=False, lernen='p9', auftrag='Bestimme die Lösungsmenge.', teile=[
  sys_(('2x + y - z = 9', 'y - 2z = 5', '3z = -6'), r'\(\mathbb{L} = \{(3 \mid 1 \mid -2)\}\)', r'Beginne bei der Gleichung mit nur einer Unbekannten.<br>(III): \(z = -2\)<br>In (II):\[ y + 4 = 5 \]\[ y = 1 \]In (I):\[ 2x + 1 + 2 = 9 \]\[ x = 3 \]', v='xyz'),
  sys_(('x + 2y = 4', 'y + 2z = 7', '3x + z = -4'), r'\(\mathbb{L} = \{(-2 \mid 3 \mid 2)\}\)', r'In jeder Gleichung fehlt eine Unbekannte. Drücke zwei davon durch die dritte aus.<br>Aus (I): \(x = 4 - 2y\)<br>In (III):\[ 3(4 - 2y) + z = -4 \]\[ z = 6y - 16 \]In (II):\[ y + 2(6y - 16) = 7 \]\[ 13y = 39 \]\[ y = 3 \]\[ x = 4 - 2 \cdot 3 = -2 \]\[ z = 6 \cdot 3 - 16 = 2 \]Probe in (II): \(3 + 2 \cdot 2 = 7\)', v='xyz'),
  sys_(('4x + y = 2', '2y - 3z = 5', 'x + y + z = -4'), r'\(\mathbb{L} = \{(1 \mid -2 \mid -3)\}\)', r'\(z\) kommt nur in (II) und (III) vor. (II) + 3 · (III):\[ 3x + 5y = -7 \]Aus (I): \(y = 2 - 4x\). Einsetzen:\[ 3x + 5(2 - 4x) = -7 \]\[ -17x = -17 \]\[ x = 1 \]\[ y = 2 - 4 \cdot 1 = -2 \]In (III): \(z = -4 - 1 + 2 = -3\)<br>Probe in (II): \(2 \cdot (-2) - 3 \cdot (-3) = 5\)', v='xyz'),
 ]),

 dict(id='k17', kompetenz='2.3-1', stufe='kern', titel='Drei volle Gleichungen', rechner=False, lernen='p9', auftrag='Bestimme die Lösungsmenge.', teile=[
  sys_(('x + y + z = 2', 'x - y + 2z = 9', '2x + y - z = -3'), r'\(\mathbb{L} = \{(1 \mid -2 \mid 3)\}\)', r'\(y\) fällt durch blosses Addieren weg.<br>(I) + (II):\[ 2x + 3z = 11 \](II) + (III):\[ 3x + z = 6 \]Jetzt bleibt ein System mit zwei Unbekannten. Aus der zweiten Zeile: \(z = 6 - 3x\)\[ 2x + 3(6 - 3x) = 11 \]\[ -7x = -7 \]\[ x = 1 \]\[ z = 6 - 3 = 3 \]In (I): \(y = 2 - 1 - 3 = -2\)<br>Probe in (III): \(2 \cdot 1 + (-2) - 3 = -3\)', v='xyz'),
  sys_(('2x + 3y - z = 3', 'x - 2y + 3z = 12', '3x + y + z = 13'), r'\(\mathbb{L} = \{(4 \mid -1 \mid 2)\}\)', r'\(z\) zweimal eliminieren.<br>(I) + (III):\[ 5x + 4y = 16 \]3 · (I) + (II):\[ 7x + 7y = 21 \]\[ x + y = 3 \]Mit \(y = 3 - x\):\[ 5x + 4(3 - x) = 16 \]\[ x = 4 \]\[ y = 3 - 4 = -1 \]In (III): \(z = 13 - 12 + 1 = 2\)<br>Probe in (II): \(4 - 2 \cdot (-1) + 3 \cdot 2 = 12\)', v='xyz'),
  sys_(('4x + 3y + 2z = 2', '3x + 2y - 4z = -2', '5x + 4y + 6z = 5'), r'\(\mathbb{L} = \{(-2 \mid 3 \mid \frac{1}{2})\}\)', r'\(z\) hat die günstigsten Koeffizienten.<br>2 · (I) + (II):\[ 11x + 8y = 2 \]3 · (I) − (III):\[ 7x + 5y = 1 \]Die erste Zeile mal \(5\), die zweite mal \(8\):\[ 55x + 40y = 10 \]\[ 56x + 40y = 8 \]Subtrahieren (zweite minus erste):\[ x = -2 \]\[ 5y = 1 + 14 = 15 \]\[ y = 3 \]In (I):\[ -8 + 9 + 2z = 2 \]\[ z = \frac{1}{2} \]Probe in (III): \(5 \cdot (-2) + 4 \cdot 3 + 6 \cdot \frac{1}{2} = 5\)', v='xyz'),
 ]),

 dict(id='k18', kompetenz='2.3-1', stufe='kern', titel='Drei Grössen gesucht', rechner=False, lernen='p9', lang=True, auftrag='Stelle ein Gleichungssystem mit drei Unbekannten auf und löse es.', teile=[
  t(r'Ein Labor kauft \(40\) Gefässe für CHF \(253\): Bechergläser zu CHF \(4\), Kolben zu CHF \(7\) und Messzylinder zu CHF \(10\). Es sind doppelt so viele Bechergläser wie Messzylinder. Wie viele sind es von jeder Sorte?', r'\(18\) Bechergläser, \(13\) Kolben, \(9\) Messzylinder',
    r'\(x\): Anzahl Bechergläser, \(y\): Anzahl Kolben, \(z\): Anzahl Messzylinder.\[ x + y + z = 40 \]\[ 4x + 7y + 10z = 253 \]\[ x = 2z \]Die dritte Gleichung in die beiden anderen einsetzen:\[ y + 3z = 40 \]\[ 7y + 18z = 253 \]Mit \(y = 40 - 3z\):\[ 7(40 - 3z) + 18z = 253 \]\[ 280 - 3z = 253 \]\[ z = 9 \]\[ x = 2 \cdot 9 = 18 \]\[ y = 40 - 3 \cdot 9 = 13 \]Probe: \(4 \cdot 18 + 7 \cdot 13 + 10 \cdot 9 = 253\)', "loes('x + y + z = 40', '4x + 7y + 10z = 253', 'x = 2z', v='xyz')", werte=dict(x='18', y='13', z='9')),
  t(r'Drei Zellkulturen wiegen zusammen \(340\) mg, A ist \(60\) mg schwerer als B. In einem Tag wächst A um \(20\,\%\), B um \(50\,\%\), und C verdoppelt sich. Danach wiegen sie zusammen \(502\) mg. Wie schwer waren sie am Anfang?', r'A \(160\text{ mg}\), B \(100\text{ mg}\), C \(80\text{ mg}\)',
    r'\(a\), \(b\), \(c\): Massen am Anfang in mg.\[ a + b + c = 340 \]\[ a = b + 60 \]\[ 1.2a + 1.5b + 2c = 502 \]Die zweite in die erste einsetzen:\[ 2b + 60 + c = 340 \]\[ c = 280 - 2b \]Beides in die dritte:\[ 1.2(b + 60) + 1.5b + 2(280 - 2b) = 502 \]\[ 632 - 1.3b = 502 \]\[ b = 100 \]\[ a = 100 + 60 = 160 \]\[ c = 280 - 2 \cdot 100 = 80 \]Probe: \(1.2 \cdot 160 = 192\), \(1.5 \cdot 100 = 150\) und \(2 \cdot 80 = 160\), zusammen \(502\)', "loes('a + b + c = 340', 'a = b + 60', '1.2a + 1.5b + 2c = 502', v='abc')", werte=dict(a='160', b='100', c='80')),
  t(r'Lea ist auf dem Weg zur Arbeit \(55\) km unterwegs: zu Fuss mit \(6\) km/h, mit dem Velo mit \(18\) km/h und mit dem Zug mit \(72\) km/h. Ohne Wartezeiten dauert das \(1\) h \(10\) min. Die Zugstrecke ist achtmal so lang wie die Velostrecke. Wie lang sind die drei Strecken?', r'\(1\text{ km}\) zu Fuss, \(6\text{ km}\) Velo, \(48\text{ km}\) Zug',
    r'\(x\): zu Fuss, \(y\): Velo, \(z\): Zug, alles in km. Zeit ist Weg durch Geschwindigkeit, und \(1\) h \(10\) min sind \(\frac{7}{6}\) h:\[ x + y + z = 55 \]\[ \frac{x}{6} + \frac{y}{18} + \frac{z}{72} = \frac{7}{6} \]\[ z = 8y \]Die zweite Gleichung mal \(72\):\[ 12x + 4y + z = 84 \]Die dritte in beide einsetzen:\[ x + 9y = 55 \]\[ 12x + 12y = 84 \]\[ x + y = 7 \]Subtrahieren:\[ 8y = 48 \]\[ y = 6 \]\[ x = 7 - 6 = 1 \]\[ z = 8 \cdot 6 = 48 \]Probe: \(\frac{1}{6} + \frac{6}{18} + \frac{48}{72} = \frac{7}{6}\)', "loes('x + y + z = 55', '\\\\frac{x}{6} + \\\\frac{y}{18} + \\\\frac{z}{72} = \\\\frac{7}{6}', 'z = 8y', v='xyz')", werte=dict(x='1', y='6', z='48')),
 ]),

 dict(id='k19', kompetenz='2.3-1', stufe='kern', titel='Sieht schwieriger aus', rechner=False, lernen='p8', auftrag=r'Welche Werte sind für \(x\) und \(y\) nicht erlaubt? Bestimme dann die Lösungsmenge.', teile=[
  t(lgs(*g), r, l, f'lm({p}, v={v!r}, zurueck={z!r})', werte=w) for g, r, l, p, v, z, w in [
   ((r'\dfrac{1}{x} + \dfrac{1}{y} = 5', r'\dfrac{1}{x} - \dfrac{1}{y} = 1'), r'\(\mathbb{L} = \{(\frac{1}{3} \mid \frac{1}{2})\}\)', r'Ein Nenner darf nicht null sein: \(x \neq 0\) und \(y \neq 0\)<br>Setz \(u = \frac{1}{x}\) und \(v = \frac{1}{y}\):\[ u + v = 5 \]\[ u - v = 1 \]Addieren gibt \(2u = 6\), also \(u = 3\) und \(v = 2\).<br>Zurück zu \(x\) und \(y\) mit dem Kehrwert:\[ x = \frac{1}{u} = \frac{1}{3} \]\[ y = \frac{1}{v} = \frac{1}{2} \]Beide Werte sind erlaubt.', "'u + v = 5', 'u - v = 1'", 'uv', ('1/u', '1/v'), dict(u='3', v='2', x='F(1, 3)', y='F(1, 2)')),
   ((r'2\sqrt{x} + y = 11', r'\sqrt{x} - y = -2'), r'\(\mathbb{L} = \{(9 \mid 5)\}\)', r'Unter der Wurzel darf keine negative Zahl stehen: \(x \geq 0\). Für \(y\) ist jede Zahl erlaubt.<br>Mit \(u = \sqrt{x}\):\[ 2u + y = 11 \]\[ u - y = -2 \]Addieren:\[ 3u = 9 \]\[ u = 3 \]\[ y = 3 + 2 = 5 \]Zurück durch Quadrieren: \(x = u^2 = 9\). Das passt, weil \(u\) nicht negativ ist.<br>Probe in (I): \(2 \cdot \sqrt{9} + 5 = 11\)', "'2u + y = 11', 'u - y = -2'", 'uy', ('u**2', 'y'), dict(u='3', x='9', y='5'))]
 ]),

 # ══ 2.3-1 Vertiefung (4 Aufgaben, 9 Teile) ═══════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz='2.3-1', stufe='vertiefung', titel='Zwei Parameter', rechner=False, lernen='p7', lang=True, bereich=(-6, 6), auftrag=r'Löse nach \(x\) und \(y\) auf.', teile=[
  t(lgs('ax + by = a^2 + b^2', 'bx - ay = 0') + r'<br>\(a\) und \(b\) sind nicht beide null.', r'\(x = a\), \(y = b\)', r'\(a\) · (I) + \(b\) · (II), \(y\) fällt weg:\[ a^2x + b^2x = a(a^2 + b^2) \]\[ (a^2 + b^2)x = a(a^2 + b^2) \]\(a^2 + b^2\) ist positiv, weil nicht beide null sind. Teilen ist also erlaubt:\[ x = a \]\(b\) · (I) − \(a\) · (II), \(x\) fällt weg:\[ (b^2 + a^2)y = b(a^2 + b^2) \]\[ y = b \]Probe in (I): \(a \cdot a + b \cdot b = a^2 + b^2\)', "loes('ax + by = a^2 + b^2', 'bx - ay = 0', a=a, b=b)", werte=dict(x='a', y='b'), bedingung='abs(a) > 0.3 and abs(b) > 0.3'),
  t(lgs('px + y = q', 'x + py = 1') + r'<br>Für welche Werte von \(p\) gibt es genau eine Lösung? Gib diese Lösung an.', r'\(p \neq 1\) und \(p \neq -1\): \(x = \dfrac{pq - 1}{p^2 - 1}\), \(y = \dfrac{p - q}{p^2 - 1}\)', r'\(p\) · (I) − (II), \(y\) fällt weg:\[ (p^2 - 1)x = pq - 1 \]\(p\) · (II) − (I), \(x\) fällt weg:\[ (p^2 - 1)y = p - q \]Beide Male teilst du durch \(p^2 - 1 = (p + 1)(p - 1)\). Das geht nur für \(p \neq 1\) und \(p \neq -1\):\[ x = \frac{pq - 1}{p^2 - 1} \]\[ y = \frac{p - q}{p^2 - 1} \]In den beiden anderen Fällen hängt es von \(q\) ab. Unendlich viele Lösungen gibt es, wenn \(p\) und \(q\) beide \(1\) oder beide \(-1\) sind. Sonst gibt es dann keine.', "(max(sonderwerte('px + y = 2', 'x + py = 1', p='p')), min(sonderwerte('px + y = 2', 'x + py = 1', p='p')), *loes('px + y = q', 'x + py = 1', p=p, q=q), fall('px + y = q', 'x + py = 1', p=1, q=1) == fall('px + y = q', 'x + py = 1', p=-1, q=-1) == 'unendlich viele Lösungen', fall('px + y = q', 'x + py = 1', p=1, q=-1) == fall('px + y = q', 'x + py = 1', p=-1, q=1) == 'keine Lösung')", werte=dict(x='(p*q - 1)/(p*p - 1)', y='(p - q)/(p*p - 1)'), bedingung='abs(abs(p) - 1) > 0.3'),
 ]),

 dict(id='v2', kompetenz='2.3-1', stufe='vertiefung', titel='Ganze Klammern', rechner=False, lernen='p8', lang=True, auftrag='Bestimme die Lösungsmenge. Achte auf die nicht erlaubten Werte.', teile=[
  t(lgs(r'\dfrac{6}{x - 3} + \dfrac{8}{y + 1} = 1', r'\dfrac{4}{x - 3} - \dfrac{4}{y + 1} = 3'), r'\(\mathbb{L} = \{(5 \mid -5)\}\)', r'Nicht erlaubt sind \(3\) für \(x\) und \(-1\) für \(y\).<br>Mit \(u = \frac{1}{x - 3}\) und \(v = \frac{1}{y + 1}\):\[ 6u + 8v = 1 \]\[ 4u - 4v = 3 \]Das Doppelte der zweiten Zeile zur ersten addieren:\[ 14u = 7 \]\[ u = \frac{1}{2} \]\[ 4v = 4 \cdot \frac{1}{2} - 3 = -1 \]\[ v = -\frac{1}{4} \]Zurück: \(x - 3 = 2\), also \(x = 5\), und \(y + 1 = -4\), also \(y = -5\)<br>Probe in (I): \(\frac{6}{2} + \frac{8}{-4} = 3 - 2 = 1\)', "lm('6u + 8v = 1', '4u - 4v = 3', v='uv', zurueck=('1/u + 3', '1/v - 1'))", werte=dict(u='F(1, 2)', v='F(-1, 4)', x='5', y='-5')),
  t(lgs(r'\dfrac{10}{x + y} + \dfrac{3}{x - y} = 1', r'\dfrac{20}{x + y} - \dfrac{9}{x - y} = 7'), r'\(\mathbb{L} = \{(1 \mid 4)\}\)', r'\(x + y \neq 0\) und \(x - y \neq 0\)<br>Mit \(u = \frac{1}{x + y}\) und \(v = \frac{1}{x - y}\):\[ 10u + 3v = 1 \]\[ 20u - 9v = 7 \]Das Dreifache der ersten Zeile zur zweiten addieren:\[ 50u = 10 \]\[ u = \frac{1}{5} \]\[ 3v = 1 - 10 \cdot \frac{1}{5} = -1 \]\[ v = -\frac{1}{3} \]Zurück gibt es ein zweites System:\[ x + y = 5 \]\[ x - y = -3 \]Addieren: \(2x = 2\), also \(x = 1\) und \(y = 4\)<br>Probe in (II): \(\frac{20}{5} - \frac{9}{-3} = 4 + 3 = 7\)', "lm('10u + 3v = 1', '20u - 9v = 7', v='uv', zurueck=('(1/u + 1/v)/2', '(1/u - 1/v)/2'))", werte=dict(u='F(1, 5)', v='F(-1, 3)', x='1', y='4')),
  t(lgs(r'\sqrt{x} + 3\sqrt{y} = 1', r'2\sqrt{x} - \sqrt{y} = 9'), KEINE, r'\(x \geq 0\) und \(y \geq 0\)<br>Ersetze \(\sqrt{x}\) durch \(u\) und \(\sqrt{y}\) durch \(v\):\[ u + 3v = 1 \]\[ 2u - v = 9 \]Das Dreifache der zweiten Zeile zur ersten addieren:\[ 7u = 28 \]\[ u = 4 \]\[ v = 2 \cdot 4 - 9 = -1 \]\(v\) steht für eine Wurzel, und eine Wurzel ist nie negativ. Es gibt also kein \(y\), obwohl das System in \(u\) und \(v\) lösbar ist.', "(loes('u + 3v = 1', '2u - v = 9', v='uv')[1] < 0, menge())", werte=dict(u='4', v='-1')),
 ]),

 dict(id='v3', kompetenz='2.3-1', stufe='vertiefung', titel='Ungewohnte Form', rechner=False, lernen='p3', lang=True, auftrag='Bestimme die Lösungsmenge.', teile=[
  t(lgs(r'\dfrac{2}{x + 3} = \dfrac{1}{y - 1}', r'\dfrac{x + 2}{y - 3} = 5'), r'\(\mathbb{L} = \{(3 \mid 4)\}\)', r'Nicht erlaubt sind \(-3\) für \(x\) sowie \(1\) und \(3\) für \(y\).<br>Mal beide Nenner, dann werden die Gleichungen linear:\[ 2(y - 1) = x + 3 \]\[ x + 2 = 5(y - 3) \]Nach \(x\) aufgelöst: \(x = 2y - 5\) und \(x = 5y - 17\)<br>Gleichsetzen:\[ 2y - 5 = 5y - 17 \]\[ 3y = 12 \]\[ y = 4 \]\[ x = 2 \cdot 4 - 5 = 3 \]Beide Werte sind erlaubt. Probe in (I): \(\frac{2}{6} = \frac{1}{3}\)', "(lm('2(y - 1) = x + 3', 'x + 2 = 5(y - 3)'))", werte=dict(x='3', y='4')),
  t(r'\(3x - y = x + 2y + 1 = 2x + 4\)', r'\(\mathbb{L} = \{(11 \mid 7)\}\)', r'Drei Terme sind gleich. Das sind zwei Gleichungen, zum Beispiel erster und dritter Term, zweiter und dritter Term:\[ 3x - y = 2x + 4 \]\[ x + 2y + 1 = 2x + 4 \]Aus der ersten: \(x = y + 4\)<br>Aus der zweiten: \(x = 2y - 3\)<br>Gleichsetzen:\[ y + 4 = 2y - 3 \]\[ y = 7 \]\[ x = 7 + 4 = 11 \]Probe: Alle drei Terme haben den Wert \(26\).', "lm('3x - y = 2x + 4', 'x + 2y + 1 = 3x - y')", werte=dict(x='11', y='7')),
 ]),

 dict(id='v4', kompetenz='2.3-1', stufe='vertiefung', titel='Drei Gleichungen, ein Sonderfall', rechner=False, lernen='p9', auftrag=r'Bestimme die Lösungsmenge. Gibt es unendlich viele Lösungen, so setz \(z = t\).', teile=[
  t(lgs('x + 2y - z = 1', '2x - y + 3z = 4', 'x - 3y + 4z = 2'), KEINE, r'(II) − (I):\[ x - 3y + 4z = 3 \]Links steht dasselbe wie in (III), rechts aber \(3\) statt \(2\). Das ist ein Widerspruch: Kein Tripel erfüllt alle drei Gleichungen.', "(fall('x + 2y - z = 1', '2x - y + 3z = 4', 'x - 3y + 4z = 2', v='xyz') == 'keine Lösung', menge())"),
  t(lgs('x + y - z = 3', 'x - y + z = 5', '3x + y - z = 11'), r'\(\mathbb{L} = \{(4 \mid t - 1 \mid t) : t \in \mathbb{R}\}\)', r'(I) + (II):\[ 2x = 8 \]\[ x = 4 \]In (I): \(y - z = -1\)<br>In (III): \(12 + y - z = 11\), also wieder \(y - z = -1\). Die dritte Gleichung sagt nichts Neues.<br>Wähle \(z = t\) frei, dann ist \(y = t - 1\).<br>Probe mit \(t = 6\), also \((4 \mid 5 \mid 6)\): \(4 + 5 - 6 = 3\), \(4 - 5 + 6 = 5\) und \(12 + 5 - 6 = 11\)',
    r"(r'\(\mathbb{L} = \{(4 \mid t - 1 \mid t) : t \in \mathbb{R}\}\)' if fall('x + y - z = 3', 'x - y + z = 5', '3x + y - z = 11', v='xyz') == 'unendlich viele Lösungen' and all(loes('x + y - z = 3', 'x - y + z = 5', f'z = {n}', v='xyz') == (4, n - 1, n) for n in range(5)) else 'anders')", werte=dict(x='4', y=['5', '1.5'], z=['6', '2.5'], t=['6', '2.5'])),
 ]),

 # ══ 2.3-1 Zusatz (2 Aufgaben, 4 Teile) ═══════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz='2.3-1', stufe='zusatz', titel='Drei Unbekannte, anders verpackt', rechner=False, lernen='p9', lang=True, bereich=(-6, 6), auftrag='Löse das System.', teile=[
  t(lgs(r'\dfrac{1}{x} + \dfrac{1}{y} = \dfrac{3}{4}', r'\dfrac{1}{y} + \dfrac{1}{z} = -\dfrac{3}{4}', r'\dfrac{1}{x} + \dfrac{1}{z} = -\dfrac{1}{2}'), r'\(\mathbb{L} = \{(2 \mid 4 \mid -1)\}\)', r'\(x\), \(y\) und \(z\) dürfen nicht null sein. Mit den Kehrwerten \(u\), \(v\), \(w\) von \(x\), \(y\), \(z\):\[ u + v = \frac{3}{4} \]\[ v + w = -\frac{3}{4} \]\[ u + w = -\frac{1}{2} \]Alle drei addieren, jede Unbekannte kommt zweimal vor:\[ 2u + 2v + 2w = -\frac{1}{2} \]\[ u + v + w = -\frac{1}{4} \]Davon je eine Gleichung subtrahieren:\[ w = -\frac{1}{4} - \frac{3}{4} = -1 \]\[ u = -\frac{1}{4} + \frac{3}{4} = \frac{1}{2} \]\[ v = -\frac{1}{4} + \frac{1}{2} = \frac{1}{4} \]Kehrwerte: \(x = 2\), \(y = 4\), \(z = -1\)', r"lm('u + v = \\frac{3}{4}', 'v + w = -\\frac{3}{4}', 'u + w = -\\frac{1}{2}', v='uvw', zurueck=('1/u', '1/v', '1/w'))", werte=dict(u='F(1, 2)', v='F(1, 4)', w='-1', x='2', y='4', z='-1')),
  t(lgs('x + y + z = 1', 'x + my + z = 2', 'x + y + mz = m') + r'<br>Bestimme die Lösung in Abhängigkeit von \(m\). Für welchen Wert von \(m\) gibt es keine?', r'\(m \neq 1\): \(x = \dfrac{-1}{m - 1}\), \(y = \dfrac{1}{m - 1}\), \(z = 1\)<br>\(m = 1\): \(\mathbb{L} = \{\,\}\)', r'(II) − (I):\[ (m - 1)y = 1 \](III) − (I):\[ (m - 1)z = m - 1 \]Für \(m \neq 1\) darfst du teilen:\[ y = \frac{1}{m - 1} \]\[ z = 1 \]In (I):\[ x = 1 - y - z = -y = \frac{-1}{m - 1} \]Für \(m = 1\) steht in der Zeile (II) − (I) links \(0\) und rechts \(1\). Dann gibt es keine Lösung.', "(sonderwerte('x + y + z = 1', 'x + my + z = 2', 'x + y + mz = m', p='m', v='xyz')[0], *loes('x + y + z = 1', 'x + my + z = 2', 'x + y + mz = m', v='xyz', m=m), fall('x + y + z = 1', 'x + my + z = 2', 'x + y + mz = m', v='xyz', m=1) == 'keine Lösung')", werte=dict(x='-1/(m - 1)', y='1/(m - 1)', z='1'), bedingung='abs(m - 1) > 0.3'),
 ]),

 dict(id='z2', kompetenz='2.3-1', stufe='zusatz', titel='Mischen, ein für alle Mal', rechner=False, lernen='p7', lang=True, bereich=(0.02, 0.95), bedingung='p + 0.1 < r < q - 0.1',
  auftrag=r'Aus \(x\) Litern mit dem Anteil \(p\) und \(y\) Litern mit dem Anteil \(q\) eines Stoffs entsteht \(1\) Liter mit dem Anteil \(r\). Dabei ist \(p \lt q\).', teile=[
  t(r'Drücke \(x\) und \(y\) durch \(p\), \(q\) und \(r\) aus.', r'\(x = \dfrac{q - r}{q - p}\), \(y = \dfrac{r - p}{q - p}\)', r'Volumen und Stoffmenge:\[ x + y = 1 \]\[ px + qy = r \]Mit \(x = 1 - y\):\[ p(1 - y) + qy = r \]\[ (q - p)y = r - p \]Wegen \(p \lt q\) ist \(q - p\) nicht null:\[ y = \frac{r - p}{q - p} \]\[ x = 1 - \frac{r - p}{q - p} = \frac{q - p - r + p}{q - p} = \frac{q - r}{q - p} \]', "loes('x + y = 1', 'px + qy = r', p=p, q=q, r=r)", werte=dict(x='(q - r)/(q - p)', y='(r - p)/(q - p)')),
  t(r'Für welche \(r\) ist das Mischen möglich? Begründe mit deinen Formeln.', r'Für \(p \leq r \leq q\)', r'Beide Mengen müssen mindestens null sein. Der Nenner \(q - p\) ist positiv, also entscheiden die Zähler: \(q - r \geq 0\) und \(r - p \geq 0\). Durch Mischen kommt man nie über den höheren und nie unter den tieferen Anteil.', "(None, min(loes('x + y = 1', 'px + qy = r', p=p, q=q, r=r)) > 0, min(loes('x + y = 1', 'px + qy = r', p=p, q=q, r=q + 0.01)) < 0, min(loes('x + y = 1', 'px + qy = r', p=p, q=q, r=p - 0.01)) < 0)"),
 ]),

 # ══ 2.3-2 Lösungsmenge grafisch deuten: Kern (7 Aufgaben, 22 Teile) ═══════════════════════════════════════════
 dict(id='k20', kompetenz='2.3-2', stufe='kern', titel='Drei Geraden', rechner=False, lernen='p2', bild=VIER, auftrag='Lies aus dem Bild ab. Jede Gerade gehört zu einer linearen Gleichung.', teile=[
  t(r'Lösungsmenge des Systems aus den Gleichungen von \(g\) und \(h\)', r'\(\mathbb{L} = \{(2 \mid 1)\}\)', r'Die Lösung ist der gemeinsame Punkt von \(g\) und \(h\). Nur seine Koordinaten erfüllen beide Gleichungen: \((2 \mid 1)\)', "lm(GER['g'], GER['h'])"),
  t(r'Lösungsmenge des Systems aus den Gleichungen von \(h\) und \(k\)', r'\(\mathbb{L} = \{(4 \mid 5)\}\)', r'\(h\) und \(k\) schneiden sich im Punkt \((4 \mid 5)\).', "lm(GER['h'], GER['k'])"),
  t(r'Gib die Gleichungen von \(g\) und \(k\) an, nach \(y\) aufgelöst. Setz in beide \(x = 0\) ein: Was sagt das über dieses System?', r'\(g\): \(y = -x + 3\), \(k\): \(y = \frac{1}{2}x + 3\), gemeinsamer Punkt bei \(x = 0\), \(y = 3\)', r'Beide Geraden schneiden die \(y\)-Achse bei \(3\). Die Gerade \(g\) fällt um \(1\) je Schritt nach rechts, \(k\) steigt um \(1\) auf zwei Schritte.\[ y = -x + 3 \]\[ y = \frac{1}{2}x + 3 \]Für \(x = 0\) geben beide Gleichungen \(y = 3\). Das Paar \((0 \mid 3)\) ist die Lösung.', "(None, gerade(GER['g'])(x), None, gerade(GER['k'])(x), *loes(GER['g'], GER['k']))", werte=dict(x=['x', '0'], y=['-x + 3', 'x/2 + 3', '3'])),
 ]),

 dict(id='k21', kompetenz='2.3-2', stufe='kern', titel='Zuordnen: System und Bild', rechner=False, lernen='p2', bild=FUENF, auftrag='Zu welchem Bild gehört das System?', auswahl=list(PAARE), teile=[
  t(lgs(*g), r, l, f'bildname(*{g!r})', **m) for g, r, l, m in [
   (('x - y = 2', 'x + y = 4'), 'Bild C', r'Nach \(y\) aufgelöst: \(y = x - 2\) und \(y = -x + 4\). Eine Gerade steigt, die andere fällt, beide um \(1\) je Schritt. Der Schnittpunkt ist \((3 \mid 1)\). In Bild E schneiden sich steilere Geraden im selben Punkt.', dict(werte=dict(x='3', y='1'))),
   (('2x + y = 4', '4x + 2y = -4'), 'Bild A', r'Nach \(y\) aufgelöst: \(y = -2x + 4\) und \(y = -2x - 2\). Beide Geraden haben die Steigung \(-2\), sie sind parallel. Das System hat keine Lösung.', dict(werte=dict(y=['-2*x + 4', '-2*x - 2']))),
   (('x = 2', 'x + y = 1'), 'Bild B', r'\(x = 2\) ist eine vertikale Gerade: \(y\) ist frei. Die andere Gerade ist \(y = -x + 1\). Der Schnittpunkt ist \((2 \mid -1)\).', dict(werte=dict(x='2', y='-1'))),
   (('x - 2y = -2', 'x + 2y = 6'), 'Bild D', r'Nach \(y\) aufgelöst: \(y = \frac{1}{2}x + 1\) und \(y = -\frac{1}{2}x + 3\). Der Schnittpunkt ist \((2 \mid 2)\).', dict(werte=dict(x='2', y='2')))]
 ]),

 dict(id='k22', kompetenz='2.3-2', stufe='kern', titel='Selber zeichnen', rechner=False, lernen='p2', karo=70, auftrag='Löse das System grafisch und bestätige die Lösung mit einer Probe.', teile=[
  sys_(('3x + y = 1', 'x - y = 3'), r'\(\mathbb{L} = \{(1 \mid -2)\}\)' + SKIZZE[0], r'Nach \(y\) auflösen, dann zeichnen:\[ y = -3x + 1 \]\[ y = x - 3 \]Der Schnittpunkt ist \((1 \mid -2)\).<br>Probe: \(3 \cdot 1 + (-2) = 1\) und \(1 - (-2) = 3\)', pruefung="lm('3x + y = 1', 'x - y = 3') + SKIZZE[0]", platz=0),
  sys_(('x + 3y = -3', '2x - 3y = 12'), r'\(\mathbb{L} = \{(3 \mid -2)\}\)' + SKIZZE[1], r'Nach \(y\) auflösen:\[ y = -\frac{1}{3}x - 1 \]\[ y = \frac{2}{3}x - 4 \]Geh von \((0 \mid -1)\) drei Schritte nach rechts und einen nach unten, von \((0 \mid -4)\) drei nach rechts und zwei nach oben. Beide Male kommst du zu \((3 \mid -2)\).<br>Probe: \(3 + 3 \cdot (-2) = -3\) und \(2 \cdot 3 - 3 \cdot (-2) = 12\)', pruefung="lm('x + 3y = -3', '2x - 3y = 12') + SKIZZE[1]", platz=8),
 ]),

 dict(id='k23', kompetenz='2.3-2', stufe='kern', titel='Zuordnen: Wie viele Lösungen?', rechner=False, lernen='p5', auftrag='Wie viele Lösungen hat das System? Entscheide, ohne es zu lösen.', auswahl=['genau eine Lösung', 'keine Lösung', VIELE], teile=[
  t(lgs(*g), r, l, f'fall(*{g!r})', **m) for g, r, l, m in [
   (('y = 4x - 3', 'y = 4x + 1'), 'keine Lösung', r'Gleiche Steigung \(4\), aber verschiedene Achsenabschnitte: Die Geraden sind parallel und haben keinen gemeinsamen Punkt.', dict(werte=dict(y=['4*x - 3', '4*x + 1']))),
   (('3x + 2y = 0', '2x + 3y = 0'), 'genau eine Lösung', r'Die Steigungen sind \(-\frac{3}{2}\) und \(-\frac{2}{3}\), also verschieden. Die Geraden schneiden sich in genau einem Punkt, hier im Ursprung. Dass rechts zweimal \(0\) steht, ändert daran nichts.', dict(werte=dict(x='0', y='0'))),
   (('10x - 4y = 6', '-15x + 6y = -9'), VIELE, r'(I) durch \(2\) gibt \(5x - 2y = 3\). Teilst du (II) durch \(-3\), so erhältst du dasselbe. Beide Gleichungen gehören zur selben Geraden.', dict(werte=dict(x='1', y='1'))),
   (('x - 5y = 2', '0.4x - 2y = 1'), 'keine Lösung', r'(I) mal \(0.4\) gibt \(0.4x - 2y = 0.8\). Links steht dasselbe wie in (II), rechts aber \(0.8\) statt \(1\). Die Geraden sind parallel.', dict(werte=dict(y=['(x - 2)/5', '(0.4*x - 1)/2'])))]
 ]),

 dict(id='k24', kompetenz='2.3-2', stufe='kern', titel='Lösungsmenge und Lage', rechner=False, lernen='p5', auftrag='Bestimme die Lösungsmenge und beschreibe, wie die beiden Geraden liegen.', teile=[
  t(lgs('x - 3y = 2', '-2x + 6y = 5'), KEINE + ', die Geraden sind parallel', r'2 · (I) + (II): Links fallen beide Variablen weg, es bleibt \(0\). Rechts steht \(9\). Das ist falsch, egal was man für \(x\) und \(y\) einsetzt. Die Geraden haben dieselbe Steigung \(\frac{1}{3}\) und keinen gemeinsamen Punkt.', "(lage('x - 3y = 2', '-2x + 6y = 5'), menge())"),
  t(lgs(r'y = 3 - \dfrac{x}{4}', '2x + 8y = 24'), r'\(\mathbb{L} = \{(x \mid -\frac{1}{4}x + 3) : x \in \mathbb{R}\}\), die Geraden sind identisch', r'(I) in (II):\[ 2x + 8\left(3 - \frac{x}{4}\right) = 24 \]\[ 2x + 24 - 2x = 24 \]\[ 24 = 24 \]Das ist immer wahr. (II) sagt dasselbe wie (I). Jeder Punkt der Geraden ist eine Lösung, aber nicht jedes Zahlenpaar.', "lage('y = 3 - \\\\frac{x}{4}', '2x + 8y = 24')", werte=dict(x='2', y='2.5')),
  t(lgs('5x + 2y = 0', '3x - 4y = 0'), r'\(\mathbb{L} = \{(0 \mid 0)\}\), die Geraden schneiden sich im Ursprung', r'2 · (I) + (II):\[ 13x = 0 \]\[ x = 0 \]In (I): \(2y = 0\), also \(y = 0\)<br>Achtung: \(x = 0\) ist ein gewöhnlicher Wert und nicht «keine Lösung».', "lage('5x + 2y = 0', '3x - 4y = 0')", werte=dict(x='0', y='0')),
 ]),

 dict(id='k25', kompetenz='2.3-2', stufe='kern', titel='Welche Werte?', rechner=False, lernen='p6', lang=True, auftrag='Bestimme die Parameter so, dass die Bedingung erfüllt ist. Begründe mit der Lage der Geraden.', teile=[
  t(lgs('(a + 1)x - 6y = 2', '3x + 9y = 4') + r'<br>Das System hat keine Lösung.', r'\(a = -3\)', r'Die Geraden müssen parallel sein, also dieselbe Steigung haben. Dann sind die Koeffizienten proportional. Den Faktor von (II) zu (I) liest du bei \(y\) ab:\[ \frac{-6}{9} = -\frac{2}{3} \]Bei \(x\):\[ a + 1 = -\frac{2}{3} \cdot 3 = -2 \]\[ a = -3 \]Rechts wäre das \(-\frac{2}{3} \cdot 4 = -\frac{8}{3}\) und nicht \(2\). Die Geraden sind also verschieden, es gibt wirklich keine Lösung.', "(sonderwerte('(a + 1)x - 6y = 2', '3x + 9y = 4', art='keine Lösung')[0], len(sonderwerte('(a + 1)x - 6y = 2', '3x + 9y = 4')) == 1)", werte=dict(y=['(-2*x - 2)/6', '(4 - 3*x)/9'])),
  t(lgs('x - 4y = 3', '3x - 12y = c') + r'<br>Das System hat unendlich viele Lösungen.', r'\(c = 9\)', r'Links ist (II) das Dreifache von (I). Die Geraden sind für jedes \(c\) parallel oder identisch. Identisch sind sie, wenn auch rechts das Dreifache steht:\[ c = 3 \cdot 3 = 9 \]', "sonderwerte('x - 4y = 3', '3x - 12y = c', p='c', art='unendlich viele Lösungen')[0]", werte=dict(y='(x - 3)/4')),
  t(lgs('(k - 2)x + 3y = 6', 'x + y = 4') + r'<br>Das System hat genau eine Lösung.', r'\(k \neq 5\)', r'Genau eine Lösung heisst: Die Steigungen sind verschieden. Gleich wären sie, wenn die Koeffizienten von (I) das Dreifache von (II) sind:\[ k - 2 = 3 \]\[ k = 5 \]Für jeden anderen Wert von \(k\) schneiden sich die Geraden.', "(sonderwerte('(k - 2)x + 3y = 6', 'x + y = 4', p='k')[0], len(sonderwerte('(k - 2)x + 3y = 6', 'x + y = 4', p='k')) == 1)", werte=dict(k=['5', '8'], x='-2', y='6')),
  t(lgs('mx + 5y = 10', '4x - 2y = n') + r'<br>Das System hat unendlich viele Lösungen.', r'\(m = -10\), \(n = -4\)', r'(I) muss ein Vielfaches von (II) sein. Den Faktor liest du bei \(y\) ab:\[ \frac{5}{-2} = -2.5 \]Bei \(x\):\[ m = -2.5 \cdot 4 = -10 \]Rechts:\[ -2.5n = 10 \]\[ n = -4 \]', "[(m, n) for m in range(-20, 21) for n in range(-20, 21) if fall('mx + 5y = 10', '4x - 2y = n', m=F(m), n=F(n)) == 'unendlich viele Lösungen'][0]", werte=dict(y='2*x + 2')),
 ]),

 dict(id='k26', kompetenz='2.3-2', stufe='kern', titel='Aussagen über Geraden', rechner=False, lernen='p5', auftrag='Richtig oder falsch? Es geht um Systeme aus zwei linearen Gleichungen, zu denen je eine Gerade gehört.', teile=[
  t(r'Es gibt ein System mit genau zwei Lösungen.', 'Falsch', r'Haben zwei Geraden zwei verschiedene Punkte gemeinsam, so sind sie identisch. Dann haben sie alle Punkte gemeinsam. Möglich sind nur keine, genau eine oder unendlich viele Lösungen.', "not {fall(f'{a}x + {b}y = {c}', '2x + 3y = 6') for a in range(1, 5) for b in range(1, 7) for c in (6, 12, 5)} <= {'keine Lösung', 'genau eine Lösung', 'unendlich viele Lösungen'}"),
  t(r'Haben die Geraden verschiedene Steigungen, so hat das System genau eine Lösung. Die Achsenabschnitte spielen dabei keine Rolle.', 'Richtig', r'Zwei Geraden mit verschiedener Steigung schneiden sich immer in genau einem Punkt. Die Achsenabschnitte bestimmen nur, wo er liegt.', "all(fall(f'y = 2x + {b}', f'y = {m}x + {c}') == 'genau eine Lösung' for m in (1, 3, 5) for b in range(4) for c in range(4))"),
 ]),

 # ══ 2.3-2 Vertiefung (1 Aufgabe, 2 Teile) ════════════════════════════════════════════════════════════════════
 dict(id='v5', kompetenz='2.3-2', stufe='vertiefung', titel='Durch denselben Punkt', rechner=False, lernen='p6', lang=True, auftrag=r'Zu jedem Wert von \(a\) gehört eine Gerade.', teile=[
  t(r'Für welchen Wert von \(a\) gehen die drei Geraden \(y = 3x - 4\), \(y = -x + 8\) und \(y = ax - 1\) durch denselben Punkt?', r'\(a = 2\)', r'Schnittpunkt der ersten beiden:\[ 3x - 4 = -x + 8 \]\[ 4x = 12 \]\[ x = 3 \]\[ y = -3 + 8 = 5 \]Die dritte Gerade muss auch durch \((3 \mid 5)\) gehen:\[ 3a - 1 = 5 \]\[ a = 2 \]' + BUESCHEL, "[a for a in range(-20, 21) if fall('y = 3x - 4', 'y = -x + 8', 'y = ax - 1', a=F(a)) == 'genau eine Lösung'][0]", werte=dict(x='3', y='5'), terme=False),
  t(lgs('ax - y = 3a - 2', 'x + 2y = 7') + r'<br>Zeig, dass \((3 \mid 2)\) für jedes \(a\) eine Lösung ist. Für welches \(a\) gibt es noch weitere?', r'Weitere Lösungen gibt es nur für \(a = -\frac{1}{2}\).', r'Einsetzen von \(x = 3\) und \(y = 2\): (I) gibt \(3a - 2 = 3a - 2\), wahr für jedes \(a\). (II) gibt \(3 + 2 \cdot 2 = 7\).<br>Alle Geraden (I) gehen also durch \((3 \mid 2)\), nur die Steigung \(a\) ändert sich. Weitere Lösungen gibt es, wenn (I) und (II) dieselbe Gerade sind, also bei gleicher Steigung.\[ y = -\frac{1}{2}x + \frac{7}{2} \]Die Steigung von (II) ist \(-\frac{1}{2}\).', "(sonderwerte('ax - y = 3a - 2', 'x + 2y = 7', art='unendlich viele Lösungen')[0], all(loes('ax - y = 3a - 2', 'x + 2y = 7', a=F(k)) == (3, 2) for k in range(5)))", werte=dict(x='3', y='2')),
 ]),

 # ══ Anwendungen (5 Aufgaben, 11 Teile) ═══════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz='2.3-1', stufe='anwendung', niveau='einfach', titel='Zwei Stromtarife', rechner=True, lernen='p4', lang=True,
  auftrag=r'Ein Haushalt bezahlt für Strom am Tag und in der Nacht verschiedene Preise pro kWh. Im Januar kosten \(320\) kWh am Tag und \(180\) kWh in der Nacht zusammen CHF \(133.80\). Im März kosten \(250\) kWh am Tag und \(260\) kWh in der Nacht zusammen CHF \(129.60\).', teile=[
  t('Wie viel kostet eine Kilowattstunde am Tag, wie viel in der Nacht?', r'Tag CHF \(0.30\), Nacht CHF \(0.21\)', r'\(t\): Preis am Tag, \(n\): Preis in der Nacht, in CHF pro kWh.\[ 320t + 180n = 133.8 \]\[ 250t + 260n = 129.6 \]Die erste Zeile mal \(25\), die zweite mal \(32\):\[ 8000t + 4500n = 3345 \]\[ 8000t + 8320n = 4147.2 \]Subtrahieren (zweite minus erste):\[ 3820n = 802.2 \]\[ n = 0.21 \]In die erste:\[ 320t = 133.8 - 180 \cdot 0.21 = 96 \]\[ t = 0.3 \]Probe: \(250 \cdot 0.3 + 260 \cdot 0.21 = 129.6\)', "loes('320t + 180n = 133.8', '250t + 260n = 129.6', v='tn')", werte=dict(t='0.3', n='0.21')),
  t(r'Im April braucht der Haushalt \(460\) kWh und bezahlt CHF \(120\). Wie viele kWh waren es in der Nacht?', r'\(200\text{ kWh}\)', r'\(x\): kWh am Tag, \(y\): kWh in der Nacht. Jetzt sind die Preise bekannt und die Mengen gesucht:\[ x + y = 460 \]\[ 0.3x + 0.21y = 120 \]Mit \(x = 460 - y\):\[ 0.3(460 - y) + 0.21y = 120 \]\[ 138 - 0.09y = 120 \]\[ y = 200 \]', "loes('x + y = 460', '0.3x + 0.21y = 120')[1]", werte=dict(x='260', y='200')),
 ]),

 dict(id='a2', kompetenz='2.3-2', stufe='anwendung', niveau='mittel', titel='Heizung ersetzen', rechner=False, lernen='p2', lang=True, bild=kosten(),
  auftrag=r'Ein Hausbesitzer vergleicht eine Gasheizung (\(G\)) und eine Wärmepumpe (\(W\)). Das Bild zeigt die gesamten Kosten \(y\) (in \(1000\) CHF) nach \(x\) Jahren, Anschaffung und Betrieb zusammen.', teile=[
  t(r'Wann sind beide gleich teuer, und wie hoch sind die Kosten dann?', r'Nach \(10\) Jahren, je CHF \(40\,000\)', r'Der Schnittpunkt ist \((10 \mid 40)\). Die erste Koordinate sind die Jahre, die zweite die Kosten in \(1000\) CHF. Vorher ist die Gasheizung günstiger, nachher die Wärmepumpe.', "(loes('y = 3x + 10', 'y = x + 30')[0], 1000*loes('y = 3x + 10', 'y = x + 30')[1])"),
  t(r'Gib zu beiden Geraden die Gleichung an und bestätige a) rechnerisch.', r'\(G\): \(y = 3x + 10\), \(W\): \(y = x + 30\)', r'\(G\) beginnt bei \(10\) und steigt in \(10\) Jahren um \(30\), also um \(3\) pro Jahr. \(W\) beginnt bei \(30\) und steigt in \(10\) Jahren um \(10\), also um \(1\) pro Jahr.\[ y = 3x + 10 \]\[ y = x + 30 \]Gleichsetzen:\[ 3x + 10 = x + 30 \]\[ x = 10 \]\[ y = 10 + 30 = 40 \]', "(None, gerade('y = 3x + 10')(x), None, gerade('y = x + 30')(x))", werte=dict(x=['x', '10'], y=['3*x + 10', 'x + 30', '40'])),
  t(r'Gas wird teurer, der Betrieb der Gasheizung kostet neu CHF \(3500\) pro Jahr statt \(3000\). Wie wandert der Schnittpunkt? Berechne ihn.', r'Er liegt früher und tiefer: \(x = 8\), \(y = 38\)', r'\(G\) beginnt am selben Ort, steigt aber steiler. Darum wird \(W\) früher erreicht, und der Schnittpunkt wandert auf \(W\) nach links unten.\[ 3.5x + 10 = x + 30 \]\[ 2.5x = 20 \]\[ x = 8 \]\[ y = 8 + 30 = 38 \]Beide Heizungen sind dann nach \(8\) Jahren gleich teuer, je CHF \(38\,000\).', "loes('y = 3.5x + 10', 'y = x + 30')", werte=dict(x='8', y='38')),
 ]),

 dict(id='a3', kompetenz='2.3-1', stufe='anwendung', niveau='mittel', titel='Zwei Drucker', rechner=False, lernen='p8', lang=True,
  auftrag=r'Zwei 3D-Drucker A und B stellen gleiche Zahnräder her, jeder in seinem eigenen Tempo. Druckt zuerst A \(30\) Stück und danach B \(6\) Stück, so dauert das zusammen \(2\) h. Druckt zuerst A \(20\) Stück und danach B \(15\) Stück, so dauert es \(2\) h \(15\) min.', teile=[
  t('Wie viele Zahnräder druckt jeder Drucker pro Stunde?', r'A \(20\) Stück, B \(12\) Stück', r'\(x\) und \(y\): Stück pro Stunde von A und B. Die Zeit ist die Anzahl durch die Stückzahl pro Stunde, und \(2\) h \(15\) min sind \(\frac{9}{4}\) h:\[ \frac{30}{x} + \frac{6}{y} = 2 \]\[ \frac{20}{x} + \frac{15}{y} = \frac{9}{4} \]Mit \(u = \frac{1}{x}\) und \(v = \frac{1}{y}\):\[ 30u + 6v = 2 \]\[ 20u + 15v = \frac{9}{4} \]Das Fünffache der ersten Zeile minus das Doppelte der zweiten:\[ 110u = \frac{11}{2} \]\[ u = \frac{1}{20} \]\[ 6v = 2 - \frac{30}{20} = \frac{1}{2} \]\[ v = \frac{1}{12} \]Kehrwerte: \(x = 20\), \(y = 12\)<br>Probe: \(\frac{20}{20} + \frac{15}{12} = 1 + \frac{5}{4} = \frac{9}{4}\)', "tuple(1/z for z in loes('30u + 6v = 2', '20u + 15v = \\\\frac{9}{4}', v='uv'))", werte=dict(u='F(1, 20)', v='F(1, 12)', x='20', y='12')),
  t(r'Die Firma kauft einen zweiten Drucker vom Typ A. Wie lange brauchen alle drei zusammen für \(156\) Stück?', r'\(3\text{ h}\)', r'Zusammen drucken sie pro Stunde\[ 20 + 20 + 12 = 52 \]Stück. Für \(156\) Stück dauert das \(156 : 52 = 3\) Stunden.', "156 * loes('30u + 6v = 2', '20u + 15v = \\\\frac{9}{4}', v='uv')[0] / (2 + loes('30u + 6v = 2', '20u + 15v = \\\\frac{9}{4}', v='uv')[0] / loes('30u + 6v = 2', '20u + 15v = \\\\frac{9}{4}', v='uv')[1])", terme=False),
 ]),

 dict(id='a4', kompetenz='2.3-1', stufe='anwendung', niveau='anspruchsvoll', titel='Schaltung mit zwei Quellen', rechner=False, lernen='p9', lang=True, bild=schaltung(),
  auftrag=r'Es gilt \(U_1 = 12\) V, \(R_1 = 3\;\Omega\), \(R_2 = 4\;\Omega\) und \(R_3 = 2\;\Omega\). Am Knoten ist der Strom, der wegfliesst, so gross wie die Summe der Ströme, die ankommen: \(I_3 = I_1 + I_2\). In jeder der beiden Maschen ist die Spannung der Quelle gleich der Summe aus Widerstand mal Strom: links \(U_1 = R_1 I_1 + R_3 I_3\), rechts \(U_2 = R_2 I_2 + R_3 I_3\).', teile=[
  t(r'Wie gross sind die drei Ströme, wenn \(U_2 = 10\) V ist?', r'\(I_1 = 2\text{ A}\), \(I_2 = 1\text{ A}\), \(I_3 = 3\text{ A}\)', r'Mit den Zahlen, Ströme in Ampere:\[ I_3 = I_1 + I_2 \]\[ 3I_1 + 2I_3 = 12 \]\[ 4I_2 + 2I_3 = 10 \]Die erste Gleichung in die beiden anderen einsetzen:\[ 5I_1 + 2I_2 = 12 \]\[ 2I_1 + 6I_2 = 10 \]Das Dreifache der ersten Zeile minus die zweite:\[ 13I_1 = 26 \]\[ I_1 = 2 \]\[ 2I_2 = 12 - 5 \cdot 2 = 2 \]\[ I_2 = 1 \]\[ I_3 = 2 + 1 = 3 \]Probe rechts: \(4 \cdot 1 + 2 \cdot 3 = 10\)', "loes('c = a + b', '3a + 2c = 12', '4b + 2c = 10', v='abc')", werte=dict(I_1='2', I_2='1', I_3='3', U_2='10')),
  t(r'Bei welcher Spannung \(U_2\) fliesst durch die rechte Quelle kein Strom?', r'\(U_2 = 4.8\text{ V}\)', r'Jetzt ist \(I_2 = 0\) gegeben und \(U_2\) gesucht. Dann ist \(I_3 = I_1\), und links gilt\[ 3I_1 + 2I_1 = 12 \]\[ I_1 = 2.4 \]Rechts bleibt nur die Spannung am mittleren Widerstand:\[ U_2 = 4 \cdot 0 + 2 \cdot 2.4 = 4.8 \]', "loes('c = a', '3a + 2c = 12', 'u = 4 \\\\cdot 0 + 2c', v='acu')[2]", werte=dict(I_1='2.4', I_2='0', I_3='2.4', U_2='4.8')),
 ]),

 dict(id='a5', kompetenz='2.3-1', stufe='anwendung', niveau='anspruchsvoll', titel='Rotguss aus Resten', rechner=False, lernen='p9', lang=True,
  auftrag=r'Eine Giesserei schmilzt drei Sorten Metallreste zusammen. Sorte A enthält \(90\,\%\) Kupfer und \(10\,\%\) Zinn, Sorte B \(80\,\%\) Kupfer, \(5\,\%\) Zinn und \(15\,\%\) Zink, Sorte C \(60\,\%\) Kupfer und \(40\,\%\) Zink. Es sollen \(100\) kg Rotguss entstehen.', teile=[
  t(r'Der Rotguss soll \(7\,\%\) Zinn und \(11\,\%\) Zink enthalten. Wie viele Kilogramm braucht es von jeder Sorte?', r'\(60\text{ kg}\) von A, \(20\text{ kg}\) von B, \(20\text{ kg}\) von C', r'\(a\), \(b\), \(c\): Massen in kg. Die erste Gleichung zählt alles, die zweite nur Zinn, die dritte nur Zink:\[ a + b + c = 100 \]\[ 0.1a + 0.05b = 7 \]\[ 0.15b + 0.4c = 11 \]Die zweite und die dritte mal \(20\):\[ 2a + b = 140 \]\[ 3b + 8c = 220 \]Das Doppelte der ersten Gleichung minus \(2a + b = 140\):\[ b + 2c = 60 \]Mit \(b = 60 - 2c\):\[ 3(60 - 2c) + 8c = 220 \]\[ 2c = 40 \]\[ c = 20 \]\[ b = 60 - 2 \cdot 20 = 20 \]\[ a = 100 - 20 - 20 = 60 \]Kontrolle mit dem Kupfer:\[ 0.9 \cdot 60 + (0.8 + 0.6) \cdot 20 = 82 \]Zusammen mit Zinn und Zink sind das \(82 + 7 + 11 = 100\) kg.', "loes('a + b + c = 100', '0.1a + 0.05b = 7', '0.15b + 0.4c = 11', v='abc')", werte=dict(a='60', b='20', c='20')),
  t(r'Ein Kunde möchte \(9\,\%\) Zinn und \(10\,\%\) Zink. Geht das mit diesen drei Sorten?', r'Nein, denn für B ergibt die Rechnung \(-120\) kg.', r'Nur die rechten Seiten ändern sich:\[ 2a + b = 180 \]\[ 3b + 8c = 200 \]Wie vorher folgt \(b + 2c = 20\), also\[ 3(20 - 2c) + 8c = 200 \]\[ 2c = 140 \]\[ c = 70 \]\[ b = 20 - 2 \cdot 70 = -120 \]Das System hat genau eine Lösung, aber eine negative Masse gibt es nicht. Mit diesen Resten lässt sich der Wunsch nicht erfüllen.', "loes('a + b + c = 100', '0.1a + 0.05b = 9', '0.15b + 0.4c = 10', v='abc')[1]", werte=dict(a='150', b='-120', c='70')),
 ]),
]
