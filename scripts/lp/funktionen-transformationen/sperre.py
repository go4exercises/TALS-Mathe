#!/usr/bin/env python3
"""Sperrliste des Leitprogramms «Funktionen: Graphen und Transformationen» — maschinell erzeugt.

Die Zufallsübungen dürfen keine Aufgabe würfeln, die das Leitprogramm an fester Stelle stellt
(HOWTO-leitprogramme §15, «Sperrliste maschinell, nicht von Hand»). Dieses Skript liest die Quellen,
erkennt darin Funktionen, Werte, Funktionspaare und Extremwertaufgaben und bildet daraus die Schlüssel
in derselben Normalform, die die Übungstypen in seite.js für ihre Würfe bilden:

    F:typ:a:u:v   y = a·f(x − u) + v (typ: quad, kub, wurzel, hyp, exp, log); Exponentialkurve mit ungeradem ganzem a
    L:m:q, Q:a:b:c   Gerade und Parabel, nur als Teil eines Paars
    P:k1|k2       Paar zweier Funktionen (f und g einer Aufgabe, beide Seiten einer Gleichung oder Ungleichung,
                  zwei Kurven im selben Bild), sortiert
    W:typ:x       Wert einer Grundfunktion an der Stelle x          S:id:e   Steckbrief, gefragte Eigenschaft
    A:p:k         Zielfunktion x·(p − k·x)                          M:a:b    Karton a auf b

Quellen (nur gelesen): seite.py (Festhalten, Aufgaben mit Lösungen, Vortest, Minigrafen), seite.js ausserhalb
der Übungstypen (Leistenziele, Paare und Aufgaben der Simulationen), clips/s3-1-lp-*.json (Formeln der Szenen,
Kurven, Fragen, Optionen), gesamttest.tex, bewertungspaket.tex und die Themenseite schwerpunkt/s3-1-grundlagen.html.

Vorgehen: Jede Quelle wird in Stücke geteilt (Zeile, Zeichenkette); LaTeX, Klartext («3√(x + 2) − 1»),
Python- und JS-Schreibweise werden in dieselbe Zeichenfolge übersetzt; jeder Ausdruck mit x wird NUMERISCH
ausgewertet und einer Kurvenfamilie angepasst (so ist die Schreibweise egal: «2 − 4/(x + 1)» und
«\\dfrac{-4}{x+1} + 2» geben denselben Schlüssel). Lieber zu viel sperren als zu wenig: Was erkannt wird,
aber kein Übungstyp würfeln kann, schadet nicht.

    python3 scripts/lp/funktionen-transformationen/sperre.py          Liste mit Herkunft (Quelle → Schlüssel)
    python3 scripts/lp/funktionen-transformationen/sperre.py --kurz   nur die Schlüssel

seite.py ruft fest() auf und setzt die Liste in seite.js ein — nach jeder Änderung an einer Quelle genügt
also ein neuer Lauf von seite.py. Gegenprobe: pruef-eigen.mjs (20 000 Würfe je Typ gegen eine zweite,
von Hand geschriebene Aufstellung der festen Aufgaben).
"""
import glob
import html
import itertools
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
CLIPS = os.path.join(WURZEL, 'clips', 's3-1-lp-*.json')
TEX = os.path.join(WURZEL, 'downloads', 'leitprogramme', 'funktionen-transformationen')
THEMENSEITE = os.path.join(WURZEL, 'schwerpunkt', 's3-1-grundlagen.html')


# ------------------------------------------------------------------ Zahlen wie tz() in seite.js
def tz(v):
    r = math.floor(abs(v) * 10000 + 0.5) / 10000
    if v < 0 and r != 0:
        r = -r
    return str(int(r)) if r == int(r) else repr(r)


def nah(a, b, tol=1e-7):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ------------------------------------------------------------------ Übersetzen in eine Zeichenfolge
BR = '\u00a6'          # Trennzeichen zwischen zwei Ausdrücken
HOCH = {'\u00b2': '^2', '\u00b3': '^3', '\u02e3': '^x', '\u207b': '^-'}
TIEF = str.maketrans('\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089', '0123456789')


def vorbereiten(s, art):
    """LaTeX, HTML, Klartext, Python- oder JS-Schreibweise -> eine Schreibweise; BR trennt Ausdrücke."""
    if art == 'js':
        s = s.replace('\\\\', '\\')
        s = re.sub(r'Math\.pow\(([^(),]*),\s*([^()]*)\)', r'((\1)^(\2))', s)
        s = s.replace('Math.sqrt', ' sqrt').replace('Math.sin', ' sin').replace('Math.log', BR)
    if art == 'python':
        s = s.replace('**', '^')
        s = re.sub(r'log\(([^()]*)\)\s*/\s*log\(2\)', r' log2(\1)', s)
    s = re.sub(r'<[^<>]{0,400}>', BR, s) if art in ('html', 'py') else s
    s = html.unescape(s)
    s = s.replace('\u2212', '-').replace('\u2013', '-').replace('\u00b7', '*').replace('\u00d7', '*')
    for k, v in HOCH.items():
        s = s.replace(k, v)
    s = re.sub(r'log([\u2080-\u2089]+)', lambda m: ' \\log_' + m.group(1).translate(TIEF) + ' ', s)
    s = s.replace('\u221a', ' \\sqrt ').replace('\u2264', ' \\leq ').replace('\u2265', ' \\geq ')
    s = re.sub(r'\\[()\[\]]', BR, s).replace('$', BR).replace('@', BR)
    s = re.sub(r'\\[{}]', BR, s)
    s = re.sub(r'\\[,;!: ]', ' ', s).replace('~', ' ')
    s = re.sub(r'\\(left|right|bigl|bigr|Bigl|Bigr|big|Big|displaystyle)\b', '', s)
    s = s.replace('{-}', '-')
    ganz_alt = None
    while ganz_alt != s:                 # von innen nach aussen: Brüche, Wurzeln, Exponenten, Farbmakros
        ganz_alt = s
        alt = None
        while alt != s:
            alt = s
            s = re.sub(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'((\1)/(\2))', s)
            s = re.sub(r'\\sqrt\s*\{([^{}]*)\}', r' sqrt(\1)', s)
            s = re.sub(r'\^\s*\{([^{}]*)\}', r'^(\1)', s)
            s = re.sub(r'_\{(\d+)\}', r'_\1', s)
            s = re.sub(r'\\(?:f[abcd]|textcolor\s*\{[^{}]*\})\s*\{([^{}]*)\}', r'\1', s)
            s = re.sub(r'\\(?:text|textbf|textit|mathrm|emph|mathbb|node|draw)\s*\{[^{}]*\}', BR, s)
        # erst wenn nichts davon mehr greift: eine übrige innerste Klammer {…} (pgfplots, Gruppen) wird rund
        s = re.sub(r'(?<![\\A-Za-z}])\{([^{}]*)\}(?!\s*\{)', r'(\1)', s, count=1)
    s = re.sub(r'\\log_(\d+)', r' log\1 ', s).replace('\\lg', ' log10 ')
    s = re.sub(r'\\sqrt\b', ' sqrt ', s).replace('\\sin', ' sin ').replace('\\cos', ' cos ')
    s = s.replace('\\cdot', '*').replace('\\times', '*')
    s = re.sub(r'\\(lt)\b', '<', s)
    s = re.sub(r'\\(gt)\b', '>', s)
    s = re.sub(r'\\(leq|le)\b', '\u2264', s)
    s = re.sub(r'\\(geq|ge)\b', '\u2265', s)
    s = re.sub(r'\\[A-Za-z]+', BR, s).replace('\\', BR)
    return s


TOKEN = re.compile(r'''
    (?P<zahl>\d+(?:\.\d+)?)
  | (?P<marke>(?<![A-Za-z])[A-Za-wyz]\s*\(\s*x\s*\))        # f(x), g(x), A(x), V(x)
  | (?P<wort>[A-Za-z\u00c0-\u024f]+\d*)
  | (?P<op>[-+*/^])
  | (?P<auf>\()
  | (?P<zu>\))
  | (?P<rel>[=<>\u2264\u2265])
  | (?P<leer>\s+)
  | (?P<rest>.)
''', re.X | re.S)
FUNKTIONEN = re.compile(r'^(sqrt|sin|cos|log\d+)$')


def laeufe(s):
    """-> Liste von Ereignissen: ('lauf', [Seiten]) und ('stelle',). Eine Seite ist eine Tokenliste."""
    aus, lauf, seite = [], [], []

    def seite_zu():
        nonlocal seite
        lauf.append(seite)
        seite = []

    def lauf_zu():
        nonlocal lauf
        seite_zu()
        if any(lauf):
            aus.append(('lauf', lauf))
        lauf = []

    for m in TOKEN.finditer(s):
        art, t = m.lastgroup, m.group()
        if art == 'leer':
            continue
        if art == 'zahl':
            seite.append(('n', t))
        elif art == 'marke':
            seite.append(('m', t[0]))
        elif art == 'wort':
            if t == 'x':
                seite.append(('x', 'x'))
            elif t == 'y':
                seite.append(('m', 'y'))
            elif FUNKTIONEN.match(t):
                seite.append(('f', t))
            else:
                # Ein einzelner Buchstabe ist ein Parameter (a, u, v …): Was an ihm hängt, ist kein fertiger
                # Ausdruck — «a·√(x − 1) − 3» darf nicht als «√(x − 1) − 3» gelesen werden.
                einzeln = len(t) == 1
                if einzeln:
                    seite.append(('!', t))
                lauf_zu()
                if einzeln:
                    seite.append(('!', t))
                if t == 'Stelle':
                    aus.append(('stelle',))
        elif art == 'op':
            seite.append(('o', t))
        elif art == 'auf':
            seite.append(('(', '('))
        elif art == 'zu':
            seite.append((')', ')'))
        elif art == 'rel':
            seite_zu()
        else:
            lauf_zu()
    lauf_zu()
    return aus


def ausdruck(tok):
    """Tokenliste einer Seite -> (Python-Ausdruck, enthält x) oder None. Malpunkte werden ergänzt."""
    tok = list(tok)
    if any(a in ('m', '!') for a, _ in tok):
        return None
    while tok and tok[-1][0] == 'o':
        tok.pop()
    offen, zuviel = 0, []
    for i, (a, _) in enumerate(tok):
        if a == '(':
            offen += 1
        elif a == ')':
            if offen:
                offen -= 1
            else:
                zuviel.append(i)
    # Eine schliessende Klammer ganz am Ende gehört zum Satz («… (unter der Parabel y = 9 − x²)»); alles andere
    # Unausgeglichene heisst: Der Ausdruck ist abgeschnitten — dann lieber nichts erkennen als das Falsche.
    if zuviel == [len(tok) - 1]:
        tok.pop()
        zuviel = []
    if offen or zuviel or not tok or (tok[0][0] == 'o' and tok[0][1] in '*/^'):
        return None
    teile, i, vor = [], 0, None
    while i < len(tok):
        a, t = tok[i]
        if a in ('n', 'x', 'f', '('):
            if vor in ('n', 'x', ')'):
                if a == 'n':
                    return None              # «x 2», «) 3», zwei Zahlen nebeneinander: kein Ausdruck
                teile.append('*')
        if a == 'f':
            if i + 1 >= len(tok):
                return None
            b, u = tok[i + 1]
            if b == '(':
                teile.append(t)
                vor = 'f'
                i += 1
                continue
            if b in ('n', 'x'):              # \log_2 x, √x, \sin x
                teile.append(t + '(' + u + ')')
                vor = ')'
                i += 2
                continue
            return None
        if a == 'o':
            teile.append('**' if t == '^' else t)
        else:
            teile.append(t)
        vor = a
        i += 1
    code = ''.join(teile)
    try:
        compile(code, '<a>', 'eval')
    except (SyntaxError, ValueError):
        return None
    return code, any(a == 'x' for a, _ in tok)


def _sqrt(v):
    if v < 0:
        raise ValueError
    return math.sqrt(v)


def _log(basis):
    def f(v):
        if v <= 0:
            raise ValueError
        return math.log(v) / math.log(basis)
    return f


NAMEN = dict(sqrt=_sqrt, sin=math.sin, cos=math.cos, __builtins__={})
NAMEN.update({'log%d' % b: _log(b) for b in range(2, 21)})


def funktion(code):
    c = compile(code, '<a>', 'eval')

    def f(x):
        try:
            y = eval(c, NAMEN, {'x': x})
        except (ValueError, ZeroDivisionError, OverflowError, NameError, TypeError):
            return None
        if isinstance(y, complex) or not isinstance(y, (int, float)) or math.isnan(y) or math.isinf(y):
            return None
        return float(y)
    return f


# ------------------------------------------------------------------ Kurve erkennen (numerisch)
def exp_normal(a, u):
    """a·2^(x−u) mit ungeradem ganzem a (wie fkey() in seite.js)."""
    k = 0
    while not nah(a, round(a)) and k < 60:
        a *= 2
        u += 1
        k += 1
    if not nah(a, round(a)) or round(a) == 0:
        return None
    a = round(a)
    while a % 2 == 0:
        a //= 2
        u -= 1
    return a, u


def erkenne(f):
    """-> ('L', m, q) | ('Q', a, b, c) | ('C', a3, a2, a1, a0) | ('F', typ, a, u, v) | None"""
    gitter = [k / 2 for k in range(-24, 25)]
    w = {x: f(x) for x in gitter}
    da = [x for x in gitter if w[x] is not None]
    if len(da) < 8:
        return None
    fehlt = [x for x in gitter if w[x] is None]
    if not fehlt:
        g = [w[float(k)] for k in range(0, 4)]
        a3 = (g[3] - 3 * g[2] + 3 * g[1] - g[0]) / 6
        h = [g[k] - a3 * k ** 3 for k in range(3)]
        a2 = (h[2] - 2 * h[1] + h[0]) / 2
        a1 = h[1] - h[0] - a2
        a0 = h[0]
        if all(nah(w[x], ((a3 * x + a2) * x + a1) * x + a0, 1e-8) for x in gitter):
            a3, a2, a1, a0 = (0.0 if abs(c) < 1e-9 else c for c in (a3, a2, a1, a0))
            if a3:
                u = -a2 / (3 * a3)
                if nah(a1, 3 * a3 * u * u, 1e-7):
                    return ('F', 'kub', a3, u, a0 + a3 * u ** 3)
                return ('C', a3, a2, a1, a0)
            if a2:
                return ('Q', a2, a1, a0)
            if a1:
                return ('L', a1, a0)
            return None
        A = w[1.0] - w[0.0]
        v = w[0.0] - A
        if A and all(nah(w[x], A * 2 ** x + v, 1e-8) for x in (-3.0, -1.5, 2.0, 3.5, 6.0)):
            n = exp_normal(A, 0)
            if n:
                return ('F', 'exp', n[0], n[1], v)
        return None
    if len(fehlt) == 1 and gitter[0] < fehlt[0] < gitter[-1]:
        u = fehlt[0]
        a = (w[u + 1] - w[u - 1]) / 2
        v = (w[u + 1] + w[u - 1]) / 2
        if a and all(w.get(u + d) is not None and nah(w[u + d], a / d + v, 1e-8) for d in (2, -2, 4, -4, 0.5)):
            return ('F', 'hyp', a, u, v)
        return None
    erst = da[0]
    if fehlt == [x for x in gitter if x < erst]:            # nur rechts von einer Stelle definiert
        for u, punkte, typ in ((erst, ((4, 2), (2.25, 1.5), (9, 3)), 'wurzel'), (erst - 0.5, ((4, 2), (0.5, -1), (8, 3)), 'log')):
            v = f(u) if typ == 'wurzel' else f(u + 1)
            p1 = f(u + 1) if typ == 'wurzel' else f(u + 2)
            if v is None or p1 is None or nah(p1, v):
                continue
            a = p1 - v
            if all(f(u + d) is not None and nah(f(u + d), a * k + v, 1e-8) for d, k in punkte):
                return ('F', typ, a, u, v)
    return None


def seitenschluessel(e):
    if e is None or e[0] == 'C':
        return None
    return ':'.join([e[0]] + [x if isinstance(x, str) else tz(x) for x in e[1:]])


GRUND_ID = {'quad': 'quad', 'kub': 'kub', 'wurzel': 'wurzel', 'hyp': 'hyp', 'exp': 'exp2', 'log': 'log2'}


def einzelschluessel(e):
    """Schlüssel, die eine einzelne erkannte Funktion trägt."""
    aus = []
    if e is None:
        return aus
    if e[0] == 'F':
        aus.append(seitenschluessel(e))
    elif e[0] == 'Q':
        a, b, c = e[1:]
        u = -b / (2 * a)
        aus.append('F:quad:%s:%s:%s' % (tz(a), tz(u), tz(c - b * b / (4 * a))))
        if abs(c) < 1e-9 and a < 0 < b:                    # x·(p − k·x)
            aus.append('A:%s:%s' % (tz(b), tz(-a)))
    elif e[0] == 'C':
        a3, a2, a1, a0 = e[1:]
        if nah(a3, 4) and abs(a0) < 1e-9:                   # x(a − 2x)(b − 2x) = 4x³ − 2(a + b)x² + ab·x
            s, p = -a2 / 2, a1
            d = s * s - 4 * p
            if d >= 0:
                r1, r2 = (s - math.sqrt(d)) / 2, (s + math.sqrt(d)) / 2
                if r1 > 0 and nah(r1, round(r1)) and nah(r2, round(r2)):
                    aus.append('M:%d:%d' % (round(r1), round(r2)))
    return aus


def paar(k1, k2):
    return 'P:' + '|'.join(sorted([k1, k2]))


WERT = [
    (re.compile(r'^2\*\*\(?(-?\d+(?:\.\d+)?)\)?$'), 'exp'),
    (re.compile(r'^sqrt\((\d+(?:\.\d+)?)\)$'), 'wurzel'),
    (re.compile(r'^\((-\d+(?:\.\d+)?)\)\*\*3$|^(\d+(?:\.\d+)?)\*\*3$'), 'kub'),
    (re.compile(r'^\((-\d+(?:\.\d+)?)\)\*\*2$|^(\d+(?:\.\d+)?)\*\*2$'), 'quad'),
    (re.compile(r'^\(*1\)*/\(*(-?\d+(?:\.\d+)?)\)*$'), 'hyp'),
]
STECK_FN = [(re.compile(r'^(\d+(?:\.\d+)?)\*\*x$'), 'exp'), (re.compile(r'^log(\d+)\(x\)$'), 'log')]
STECK_WORT = {'d': re.compile(r'Definitionsmenge|definiert|(?<![A-Za-z])D(?![A-Za-z])'), 'w': re.compile(r'Wertemenge|(?<![A-Za-z])W(?![A-Za-z])'),
              'as': re.compile(r'Asymptote'), 'n': re.compile(r'Nullstelle')}


def wertschluessel(code):
    """Ausdruck ohne x: 2^(-3), √9, log₂ 8, (-2)³, 1/0.5 -> W:typ:x"""
    for muster, typ in WERT:
        m = muster.match(code)
        if m:
            return 'W:%s:%s' % (typ, tz(float(next(g for g in m.groups() if g is not None))))
    m = re.match(r'^log2\((.+)\)$', code)
    if m:
        v = funktion(m.group(1))(0)
        if v is not None and v > 0:
            return 'W:log:' + tz(v)
    return None


# ------------------------------------------------------------------ Ein Stück Text -> Schlüssel
def aus_stueck(text, art, steckbrief=True, nur_steckbrief=False):
    """-> Menge von Schlüsseln, die dieses Stück (eine Zeile, eine Zeichenkette) trägt."""
    aus = set()
    roh = text.replace('\\\\', '\\') if art == 'js' else text
    s = vorbereiten(text, art)
    marken, grund_ids, verschoben = {}, set(), False
    letzte_grund, stelle_offen = None, False
    for ereignis in laeufe(s):
        if ereignis[0] == 'stelle':
            stelle_offen = True
            continue
        seiten = ereignis[1]
        erkannt = []                         # je Seite: (Art, Wert) — 'marke' | 'kurve' | 'zahl' | None
        for tok in seiten:
            if len(tok) == 1 and tok[0][0] == 'm':
                erkannt.append(('marke', tok[0][1]))
                continue
            a = ausdruck(tok)
            if a is None:
                erkannt.append(None)
                continue
            code, mit_x = a
            if not mit_x:
                k = wertschluessel(code)
                if k and not nur_steckbrief:
                    aus.add(k)
                erkannt.append(('zahl', code))
                continue
            e = erkenne(funktion(code))
            for muster, typ in STECK_FN:
                m = muster.match(code)
                if m:
                    grund_ids.add(typ + tz(float(m.group(1))))
            if code in ('sin(x)', 'cos(x)'):
                grund_ids.add(code[:3])
            if code == 'x' and erkannt and erkannt[-1] and erkannt[-1][0] == 'marke':      # «y = x», nicht jedes x
                grund_ids.add('lin')
            if e and e[0] == 'F':
                if nah(e[2], 1) and abs(e[3]) < 1e-9 and abs(e[4]) < 1e-9:
                    if e[1] != 'exp' or code == '2**x':
                        grund_ids.add(GRUND_ID[e[1]])
                        letzte_grund = e[1]
                else:
                    verschoben = True
            if e and e[0] == 'Q' and nah(e[1], 1) and abs(e[2]) < 1e-9 and abs(e[3]) < 1e-9:
                grund_ids.add('quad')
                letzte_grund = 'quad'
            if not nur_steckbrief:
                aus.update(einzelschluessel(e))
            erkannt.append(('kurve', e))
        if nur_steckbrief:
            continue
        # «an der Stelle −3», «an der Stelle x = 9»: Wert der zuletzt genannten Grundfunktion
        if stelle_offen:
            stelle_offen = False
            zahlen = [w for w in erkannt if w and w[0] == 'zahl']
            if letzte_grund and zahlen:
                v = funktion(zahlen[0][1])(0)
                if v is not None:
                    aus.add('W:%s:%s' % (letzte_grund, tz(v)))
        # beide Seiten einer Gleichung oder Ungleichung
        for l, r in zip(erkannt, erkannt[1:]):
            if l and r and l[0] == 'kurve' and r[0] == 'kurve':
                k1, k2 = seitenschluessel(l[1]), seitenschluessel(r[1])
                if k1 and k2:
                    aus.add(paar(k1, k2))
            if l and r and l[0] == 'marke' and r[0] == 'kurve' and seitenschluessel(r[1]):
                marken.setdefault(l[1], []).append(seitenschluessel(r[1]))
    if nur_steckbrief or steckbrief:
        if grund_ids and not verschoben and '<tr' not in roh:      # die Tabelle im Festhalten ist Nachschlagewerk, keine Aufgabe
            for e, muster in STECK_WORT.items():
                if muster.search(roh):
                    aus.update('S:%s:%s' % (i, e) for i in grund_ids)
    if nur_steckbrief:
        return aus
    # f(x) = … und g(x) = … im selben Stück
    namen = sorted(marken)
    for n1, n2 in itertools.combinations(namen, 2):
        if 'y' in (n1, n2):
            continue
        for k1 in marken[n1]:
            for k2 in marken[n2]:
                aus.add(paar(k1, k2))
    # Text: Zaunlänge, Blechstreifen, Karton, Nebenbedingung
    klar = re.sub(r'\\[()]|\$|~|\\,', ' ', roh)
    klar = re.sub(r'\\f[abcd]\s*\{([^{}]*)\}', r'\1', klar).replace('\u2212', '-')
    for m in re.finditer(r'(\d+)\s*m\s+Zaun', klar):
        L = int(m.group(1))
        aus.update(['A:%s:2' % tz(L), 'A:%s:3' % tz(L), 'A:%s:1' % tz(L / 2), 'A:%s:1.5' % tz(L / 2)])
    for m in re.finditer(r'(\d+)\s*cm\s+breite[rn]?\s+Blechstreifen', klar):
        aus.add('A:%s:2' % tz(int(m.group(1))))
    for m in re.finditer(r'(\d+)\s*(?:cm)?\s*(?:auf|mal|\u00d7|\\times)\s*(\d+)\s*cm', klar):
        a, b = sorted([int(m.group(1)), int(m.group(2))])
        aus.add('M:%d:%d' % (a, b))
    for m in re.finditer(r'(?<![\d.])(\d*)\s*x\s*\+\s*(\d*)\s*y\s*=\s*(\d+)', klar):
        p, q, L = int(m.group(1) or 1), int(m.group(2) or 1), int(m.group(3))
        aus.add('A:%s:%s' % (tz(L / q), tz(p / q)))
    return aus


# ------------------------------------------------------------------ Leistenziele in seite.js
GRUND = {
    'lin': lambda x: x, 'quad': lambda x: x * x, 'kub': lambda x: x ** 3,
    'wurzel': lambda x: math.sqrt(x) if x >= 0 else None, 'hyp': lambda x: 1 / x if x else None,
    'exp': lambda x: 2.0 ** x, 'log': lambda x: math.log2(x) if x > 0 else None, 'sin': math.sin,
}
ZAHL = r'(-?\d+(?:\.\d+)?)'


def trafo(typ, a, u, v):
    def f(x):
        y = GRUND[typ](x - u)
        return None if y is None else a * y + v
    return f


def fschluessel(typ, a, u, v):
    if typ == 'exp':
        n = exp_normal(a, u)
        if not n:
            return None
        a, u = n
    return 'F:%s:%s:%s:%s' % (typ, tz(a), tz(u), tz(v))


def leisten(js):
    """Liest die Aufgabenleisten der Simulationen 1 bis 3: Jede Bedingung ok(s) wird über alle Reglerstellungen
    ausgewertet; die Stellungen, die sie erfüllen, sind die festen Aufgaben. -> [(Herkunft, Schlüssel)]"""
    aus = []
    for sim in ('sim1', 'sim2', 'sim3'):
        i = js.find("getElementById('%s')" % sim)
        if i < 0:
            continue
        j = js.find('pruefen = Leiste(fig, [', i)
        k = js.find('], sim);', j)
        if j < 0 or k < 0:
            continue
        kopf, block = js[i:j], js[j:k]
        m = re.search(r"var REIHE = \[([^\]]*)\]", kopf)
        reihe = re.findall(r"'(\w+)'", m.group(1)) if m else []
        m = re.search(r"AW = \[([^\]]*)\]", kopf)
        aw = [float(x) for x in m.group(1).split(',')] if m else [1.0]
        for nr, eintrag in enumerate(re.split(r"\{\s*text:", block)[1:], 1):
            wo = 'seite.js Leiste %s Aufgabe %d' % (sim[-1], nr)
            m = re.search(r"ziel = \['(\w+)',\s*([^\]]*)\]", eintrag)
            if m:
                z = [float(x) for x in m.group(2).split(',')]
                z = [1.0] + z if len(z) == 2 else z
                aus.append((wo, fschluessel(m.group(1), *z)))
            for m in re.finditer(r"trafo\('(\w+)',\s*" + ZAHL + r",\s*" + ZAHL + r",\s*" + ZAHL + r",\s*false\)", eintrag):
                aus.append((wo, fschluessel(m.group(1), *[float(x) for x in m.groups()[1:]])))
            ok = re.search(r"ok:\s*function\(s\)\{(.*?)\}\s*(?:,\s*aufl|\}\s*,?\s*$)", eintrag, re.S)
            ok = ok.group(1) if ok else eintrag
            typ = re.findall(r"s\.typ === '(\w+)'", ok)
            nicht = re.findall(r"s\.typ !== '(\w+)'", ok)
            fest = {n: float(w) for n, w in re.findall(r"s\.([xuva]) === " + ZAHL, ok)}
            durch = [(float(a), float(b)) for a, b in re.findall(r"gl\(s\.f\(" + ZAHL + r"\),\s*" + ZAHL + r"\)", ok)]
            ywert = [float(a) for a in re.findall(r"gl\(s\.y,\s*" + ZAHL + r"\)", ok)]
            if re.search(r"(?<!!)s\.sp\b", ok):
                continue                     # an der y-Achse gespiegelt: würfelt kein Übungstyp
            if sim == 'sim1':
                if 'x' not in fest or '!s.def' in ok or not (typ or ywert):
                    continue
                for t in reihe:
                    if (typ and t not in typ) or t in nicht:
                        continue
                    y = GRUND[t](fest['x'])
                    if y is None or any(not nah(y, w) for w in ywert):
                        continue
                    aus.append((wo, 'W:%s:%s' % (t, tz(fest['x']))))
                continue
            if not typ or not (fest or durch):
                continue
            treffer = []
            for a in ([fest['a']] if 'a' in fest else aw):
                for u in range(-5, 6):
                    for v in range(-5, 6):
                        if ('u' in fest and u != fest['u']) or ('v' in fest and v != fest['v']):
                            continue
                        f = trafo(typ[0], a, u, v)
                        if all(f(x) is not None and nah(f(x), y) for x, y in durch):
                            treffer.append(fschluessel(typ[0], a, u, v))
            if 0 < len(treffer) <= 12:
                aus.extend((wo, t) for t in treffer)
    return [(wo, k) for wo, k in aus if k]


# ------------------------------------------------------------------ Quellen
def lies(pfad):
    try:
        with open(pfad, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


# Zähler, die 0 bleiben müssen: Ein Stück, das der Erkenner nicht lesen kann, wird nicht still verworfen.
STATISTIK = {'unlesbar': 0, 'quellen': {}}


def sicher(wo, *args, **kw):
    try:
        return aus_stueck(*args, **kw)
    except Exception as e:                      # noqa: BLE001 — der Lauf soll weitergehen, der Zähler meldet es
        STATISTIK['unlesbar'] += 1
        print('[WARN] sperre.py: nicht gelesen (%s): %s' % (e.__class__.__name__, wo), file=sys.stderr)
        return set()


def sammeln():
    """-> {Schlüssel: [Herkunft, …]}"""
    herkunft = {}
    STATISTIK['unlesbar'] = 0
    STATISTIK['quellen'] = {}

    def merke(wo, schluessel):
        q = wo.split(':')[0].split(' ')[0]
        STATISTIK['quellen'][q] = STATISTIK['quellen'].get(q, 0) + 1
        for k in schluessel:
            herkunft.setdefault(k, [])
            if wo not in herkunft[k]:
                herkunft[k].append(wo)

    def kurz(t):
        return re.sub(r'\s+', ' ', t).strip()[:70]

    # seite.py: alles ausser dem Stil und einer allfälligen alten Handliste FEST = [...]
    py = lies(os.path.join(HIER, 'seite.py'))
    py = re.sub(r"(?ms)^FEST = \[.*?^\]", '', py)
    py = re.sub(r"(?ms)^CSS = .*?^'''", '', py)
    for nr, zeile in enumerate(py.split('\n'), 1):
        if not zeile.strip() or zeile.lstrip().startswith('#'):
            continue
        merke('seite.py: ' + kurz(zeile), sicher('seite.py: ' + kurz(zeile), zeile, 'py'))
        for m in re.finditer(r'<svg class="mini[^>]*>', zeile):          # Minigrafen
            tag, ks = m.group(), []
            try:
                g = re.search(r'data-g="([^"]*)"', tag)
                for teil in (g.group(1).split(';') if g else []):
                    q = teil.split(',')
                    if len(q) >= 4 and (len(q) < 5 or q[4] != '1') and q[0] in GRUND_ID:
                        k = fschluessel(q[0], float(q[1]), float(q[2]), float(q[3]))
                        if k:
                            ks.append(k)
                            merke('seite.py Minigraf: ' + teil, [k])
                g = re.search(r'data-q="([^"]*)"', tag)
                for teil in (g.group(1).split(';') if g else []):
                    a, b, c = (float(x) for x in teil.split(','))
                    e = ('Q', a, b, c) if a else ('L', b, c)
                    merke('seite.py Minigraf: ' + teil, einzelschluessel(e))
                    ks.append(seitenschluessel(e))
            except ValueError:
                STATISTIK['unlesbar'] += 1
                print('[WARN] sperre.py: Minigraf nicht gelesen: ' + tag[:90], file=sys.stderr)
            for k1, k2 in itertools.combinations(ks, 2):
                merke('seite.py Minigraf: zwei Kurven im selben Bild', [paar(k1, k2)])

    # seite.js ohne die Übungstypen (dort stehen die Erzeuger, keine festen Aufgaben)
    js = lies(os.path.join(HIER, 'seite.js'))
    a, b = js.find('/* ---------- Übungen mit Rückmeldung'), js.find('/* ---------- Minigrafen')
    fest_js = js[:a] if a > 0 else js
    for zeile in fest_js.split('\n'):
        if zeile.strip():
            merke('seite.js: ' + kurz(zeile), sicher('seite.js: ' + kurz(zeile), zeile, 'js', steckbrief=False))
    try:
        for wo, k in leisten(fest_js):
            merke(wo, [k])
    except Exception as e:                      # noqa: BLE001
        STATISTIK['unlesbar'] += 1
        print('[WARN] sperre.py: Leistenziele nicht gelesen (%s: %s)' % (e.__class__.__name__, e), file=sys.stderr)

    # Drehbücher der Clips: jede Zeichenkette; Kurven desselben Bilds als Paar
    for pfad in sorted(glob.glob(CLIPS)):
        name = os.path.basename(pfad)[:-5]
        try:
            daten = json.loads(lies(pfad))
        except ValueError:
            STATISTIK['unlesbar'] += 1
            print('[WARN] sperre.py: Drehbuch nicht lesbar: ' + name, file=sys.stderr)
            continue

        def geh(o, schluessel=''):
            if isinstance(o, str):
                if schluessel in ('sprecher', 'titel', 'dateiname', 'kurzbeschrieb', 'schlagworte', 'datum', 'lektion', 'stufe'):
                    return
                art = 'python' if schluessel in ('formel', 'von', 'bis', 'm', 'x', 'y') else 'tex'
                merke('Clip %s: %s' % (name, kurz(o)), sicher('Clip %s: %s' % (name, kurz(o)), o, art))
            elif isinstance(o, list):
                for v in o:
                    geh(v, schluessel)
            elif isinstance(o, dict):
                for k, v in o.items():
                    geh(v, k)
                kurven = [k.get('formel') for k in o.get('kurven', []) if isinstance(k, dict) and isinstance(k.get('formel'), str)]
                ks = []
                for f in kurven:
                    ereignisse = [e for e in laeufe(vorbereiten(f, 'python')) if e[0] == 'lauf']
                    c = ausdruck(ereignisse[0][1][0]) if len(ereignisse) == 1 and len(ereignisse[0][1]) == 1 else None
                    k = seitenschluessel(erkenne(funktion(c[0]))) if c and c[1] else None
                    if k:
                        ks.append(k)
                for k1, k2 in itertools.combinations(ks, 2):
                    merke('Clip %s: zwei Kurven im selben Bild' % name, [paar(k1, k2)])
        geh(daten)

    # Gesamttest und Bewertungspaket: zeilenweise; für den Steckbrief die ganze Aufgabe
    for datei in ('gesamttest.tex', 'bewertungspaket.tex'):
        tex = lies(os.path.join(TEX, datei))
        tex = tex[tex.find('\\begin{document}'):] if '\\begin{document}' in tex else tex
        for zeile in tex.split('\n'):
            if zeile.strip() and not zeile.lstrip().startswith('%'):
                merke('%s: %s' % (datei, kurz(zeile)), sicher('%s: %s' % (datei, kurz(zeile)), zeile, 'tex', steckbrief=False))
        for m in re.finditer(r'\\begin\{lpaufgabe\}\{([^{}]*)\}(.*?)\\end\{lpaufgabe\}', tex, re.S):
            ganze = '\n'.join(z for z in m.group(2).split('\n') if not z.lstrip().startswith('%'))
            merke('%s Aufgabe %s (Steckbrief)' % (datei, m.group(1)), sicher('%s Aufgabe %s' % (datei, m.group(1)), ganze, 'tex', nur_steckbrief=True))

    # Themenseite: Text ohne Skripte und Stil
    seite = lies(THEMENSEITE)
    seite = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', seite)
    for zeile in seite.split('\n'):
        if zeile.strip():
            merke('Themenseite 3.1: ' + kurz(re.sub(r'<[^>]*>', ' ', zeile)), sicher('Themenseite 3.1: ' + kurz(zeile), zeile, 'html'))
    return herkunft


WUERFELBAR = ('F:', 'P:', 'W:', 'S:', 'A:', 'M:')


QUELLEN = ('seite.py', 'seite.js', 'Clip', 'gesamttest.tex', 'bewertungspaket.tex', 'Themenseite')


def meldung():
    """Was der Lauf gelesen hat — und was fehlt. -> (Text, in Ordnung?)"""
    q = STATISTIK['quellen']
    fehlt = [n for n in QUELLEN if not q.get(n)]
    text = 'gelesen: ' + ', '.join('%s %d' % (n, q.get(n, 0)) for n in QUELLEN) + ' Stücke'
    if fehlt:
        text += '\n[WARN] sperre.py: Quelle ohne Inhalt: ' + ', '.join(fehlt)
    if STATISTIK['unlesbar']:
        text += '\n[WARN] sperre.py: %d Stücke nicht gelesen (siehe oben)' % STATISTIK['unlesbar']
    return text, not fehlt and not STATISTIK['unlesbar']


def fest():
    """Die Sperrliste, sortiert — für seite.py. Fehlt eine Quelle oder blieb ein Stück ungelesen, steht es auf stderr."""
    liste = sorted(k for k in sammeln() if k.startswith(WUERFELBAR))
    text, gut = meldung()
    if not gut:
        print(text, file=sys.stderr)
    return liste


if __name__ == '__main__':
    H = sammeln()
    liste = sorted(k for k in H if k.startswith(WUERFELBAR))
    if '--kurz' in sys.argv:
        print('\n'.join(liste))
    else:
        for k in liste:
            print(k)
            for wo in H[k][:4]:
                print('      ' + wo)
            if len(H[k]) > 4:
                print('      … und %d weitere' % (len(H[k]) - 4))
    arten = {}
    for k in liste:
        arten[k[0]] = arten.get(k[0], 0) + 1
    text, gut = meldung()
    print('\n%d Schlüssel: %s\n%s' % (len(liste), ', '.join('%s %d' % (a, n) for a, n in sorted(arten.items())), text), file=sys.stderr)
    sys.exit(0 if gut else 1)
