#!/usr/bin/env python3
r"""Selbsttest der Lernpfade (scripts/lernpfad_*.py), im Pre-Flight aufgerufen.

Drei voneinander unabhängige Rechnungen je Teilaufgabe:
  1. pruefung (Python, aus dem Auftrag gebildet) gegen das Resultat, das hier aus seinem LaTeX ausgewertet wird.
  2. Jede Gleichung und Ungleichung in Aufgabe, Resultat und Lösungsweg wird aus dem LaTeX nachgerechnet, bei Variablen
     an mehreren Stellen. Gerundete Werte müssen auf die gezeigten Stellen stimmen.
     Terme ohne Gleichheitszeichen (Aufgabe, abgesetzte Zeilen) müssen den Wert der pruefung haben.
  3. Jede Rechnereingabe [[Eingabe|Anzeige]] wird ausgerechnet und mit der Anzeige verglichen.
Dazu Umfang (UMFANG), Pflichtfelder, eindeutige ids, kein ß, kein Dezimalkomma.

Zwei Zähler zeigen, was der Test NICHT prüft, sonst gälte es still als geprüft:
  nicht auswertbar   Formeln, die sich nicht lesen lassen; mehr als OFFEN_MAX der Datendatei ist ein Fehler (--offen)
  lose               Teilaufgaben, deren pruefung nur Bedingungen liefert: Der Wortlaut des Resultats ist nicht mit ihr
                     verbunden und muss gelesen werden (--lose, zeigt auch auffällige Zeilen bei Ungleichungen und Polynomen)

  python3 scripts/verify_lernpfade.py [--offen] [--lose] [--nur s1_2]
  python3 scripts/verify_lernpfade.py --gegenprobe [--nur s1_2]   verfälscht jede Ziffer einzeln und zeigt, was der Test
                                                     nicht merkt (nach dem Bau von Hand aufrufen, nicht im Pre-Flight)
--nur prüft auch eine Datei, die noch nicht in lernpfade_liste.py steht.

Was in pruefung stehen darf (auch gemischt in einem Tupel, der Reihe nach zu den Formeln im Resultat):
  Zahl oder Term       wird mit der Formel verglichen
  None                 überspringt eine Formel
  True/False           Bedingung; beginnt das Resultat mit «Richtig»/«Falsch», ist es der Wahrheitswert der Aussage
  menge(2, -3)         Lösungsmenge, im Resultat \mathbb{L} = \{-3; 2\}; menge() ist leer: \{\,\}
  bereich('x < 2 or x >= 5')   Lösungsbereich einer Ungleichung: im Resultat als Ungleichung oder als Intervall
                                oder als Menge \{x \in R | …\}; in Auftrag und Lösungsweg wird diese Form nicht geprüft
  punkt(2, -3)         im Resultat S(2 \mid -3)
  v(1, 2, 3)           Vektor, im Resultat als pmatrix
Weitere Namen: log(basis, zahl), lg, ln, wurzel(n, x), sqrt, sin, cos, tan (Bogenmass), sind, cosd, tand (Grad), asind, acosd,
  atand, pi, e, norm, skalar, nullstellen(f, von, bis), gleich(a, b), gleichwertig('…', '…'), undefiniert('…'), ceil, floor.
  Eigene Hilfen gehören als HILFEN = dict(name=funktion) in die Datendatei.
werte (Aufgabe oder Teil) gibt dem Lösungsweg Grössen und Funktionen: dict(x='5', f='lambda x: x**2 - 3', h=['2', '5']);
  bei einer Liste genügt es, wenn die Zeile für einen der Werte stimmt. Vektoren heissen vec_a (\vec{a}), Strecken str_AB
  (\overline{AB}), griechische Buchstaben alpha (im Bogenmass), die Umkehrfunktion f_inv (f^{-1}).
Weitere freiwillige Felder
  schein=[1]           (Teil) Scheinlösungen: Zahlen, die im Lösungsweg vorkommen und durch die Probe wegfallen
  unbekannte='t'       (Aufgabe) heisst die gesuchte Grösse einer Lösungsmenge nicht x
  bereich=(-6, 6)      (Aufgabe) aus diesem Intervall kommen die Probewerte der Variablen, sonst positiv; bedingung schränkt weiter ein
  winkel='rad'         (Aufgabe) Rechnereingaben im Bogenmass statt in Grad
  terme=False          (Aufgabe oder Teil) ein Term der Aufgabe ist nicht gleich der pruefung (Beispiel: «Bestimme die Nullstellen»)
"""
import functools
import importlib
import itertools
import math
import os
import random
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lernpfade_liste import PFADE

PFLICHT = ('id', 'kompetenz', 'stufe', 'titel', 'rechner', 'lernen', 'auftrag', 'teile')
MATHE = re.compile(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', re.S)
ansehen = None                                                   # Liste nur mit --lose
fehler, offen, lose, zahl = [], [], [], dict(relationen=0, resultate=0, rechner=0)


# ── LaTeX lesen ───────────────────────────────────────────────────────────────────────────────────
class Unlesbar(Exception):
    pass


FUNKTION = {'\\lg': math.log10, '\\ln': math.log}
TRIG = {'\\sin': math.sin, '\\cos': math.cos, '\\tan': math.tan, '\\arcsin': math.asin, '\\arccos': math.acos, '\\arctan': math.atan}
UMKEHR = {'\\sin': math.asin, '\\cos': math.acos, '\\tan': math.atan}
GRIECHISCH = {'\\alpha', '\\beta', '\\gamma', '\\delta', '\\varphi', '\\phi', '\\omega', '\\lambda', '\\mu', '\\epsilon',
              '\\varepsilon', '\\Delta', '\\theta', '\\sigma', '\\rho'}
TOKEN = re.compile(r'\\[a-zA-Z]+(?:§[a-zA-Z0-9]+)?|\\%|\d+(?:\.\d+)?|[a-zA-Z]|[-+()^_{}\[\]:=|\']')
PERIODE = re.compile(r'(\d+)\.(\d*)\\overline\{(\d+)\}')           # 0.58\\overline{3}: genauer Bruch
BESCHREIBEND = re.compile(r'(?:[A-Z]\s*=\s*)?\\\{\s*([a-z])\s*\\in\s*\\mathbb\{([NZQR])\}(\^\*)?\s*\\mid(.*?)\\\}', re.S)   # {x \\in R | Bedingung}
EINHEIT = r'\\text\{[^}]*\}(?:\^\{?-?\d\}?)?'


@functools.lru_cache(maxsize=4096)
def zerlege(s):
    s = PERIODE.sub(lambda m: f"(\\frac{{{int(m[1] + m[2] + m[3]) - int(m[1] + m[2])}}}{{{(10 ** len(m[3]) - 1) * 10 ** len(m[2])}}})", s)
    s = re.sub(r'_\{?\\text\{([a-zA-Z0-9]+)\}\}?', r'_{\1}', s)  # V_{\text{K}} ist ein Name, keine Einheit
    s = re.sub(r'\\frac\{' + EINHEIT + r'\}\{' + EINHEIT + r'\}', '', s)
    s = re.sub(r'°?' + EINHEIT, '', s)
    s = re.sub(r'\^(?:\{\\circ\}|\\circ)', r' \\grad ', s).replace('\\dfrac', '\\frac')
    s = re.sub(r'\\begin\{pmatrix\}', r' \\vektor ', s)
    s = re.sub(r'\\end\{pmatrix\}', r' \\ende ', s)
    s = re.sub(r'\\\\', r' \\zeile ', s)
    s = re.sub(r'\\vec\{\s*([a-zA-Z]+)\s*\}', r'\\vec§\1 ', s)
    s = re.sub(r'\\overrightarrow\{\s*([a-zA-Z]+)\s*\}', r'\\vec§\1 ', s)
    s = re.sub(r'\\overline\{\s*([a-zA-Z]+)\s*\}', r'\\str§\1 ', s)
    s = re.sub(r'\\[lr]vert\b', '|', s)
    s = re.sub(r'(?<=\d)\\,(?=\d)', '', s)                       # 10\,000
    s = re.sub(r'\\left(?![a-z])|\\right(?![a-z])|\\[,;!]|\\q?quad|\\displaystyle|\s', lambda m: ' ' if m.group(0).isspace() else '', s)
    tok, i = [], 0
    while i < len(s):
        if s[i] == ' ':
            i += 1
            continue
        m = TOKEN.match(s, i)
        if not m:
            raise Unlesbar(s[i:i + 12])
        tok.append(m.group(0))
        i = m.end()
    return tuple(tok)


def betrag(x):
    return float(np.linalg.norm(x)) if isinstance(x, np.ndarray) else abs(x)


def mal(a, b):
    """Zahl mal Zahl, Zahl mal Vektor oder Skalarprodukt."""
    return float(np.dot(a, b)) if isinstance(a, np.ndarray) and isinstance(b, np.ndarray) else a * b


def plus(a, b):
    if isinstance(a, np.ndarray) != isinstance(b, np.ndarray) or (isinstance(a, np.ndarray) and a.shape != b.shape):
        raise Unlesbar('Vektor und Zahl gemischt')
    return a + b


class Leser:
    """Absteigender Leser für Terme: + - · : Brüche, Wurzeln, Potenzen, Beträge, log, lg, ln, sin, cos, tan, Vektoren,
    Variablen mit Index und Funktionen f(x) aus werte."""
    def __init__(self, tok, env):
        self.t, self.i, self.env, self.im_betrag = tok, 0, env, 0

    def da(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def nimm(self, was=None):
        x = self.da()
        if x is None or (was and x != was):
            raise Unlesbar(f'{was or "Ausdruck"} erwartet, da ist {x}')
        self.i += 1
        return x

    def summe(self):
        if self.da() == '-':
            self.nimm()
            v = -self.produkt()
        else:
            if self.da() == '+':
                self.nimm()
            v = self.produkt()
        while self.da() in ('+', '-'):
            v = plus(v, self.produkt()) if self.nimm() == '+' else plus(v, -self.produkt())
        return v

    def beginnt_faktor(self, x):
        if x == '|':
            return not self.im_betrag
        return x == '(' or x in ('\\frac', '\\sqrt', '\\log', '\\pi', '\\vektor') or x in FUNKTION or x in TRIG or x in GRIECHISCH \
            or x.startswith(('\\vec§', '\\str§')) or x[0].isalnum()

    def produkt(self):
        v = self.potenz()
        while True:
            x = self.da()
            if x in ('\\cdot', '\\times'):
                self.nimm()
                v = mal(v, self.potenz())
            elif x == ':':
                self.nimm()
                v = v / self.potenz()
            elif x == '\\%':
                self.nimm()
                v /= 100
            elif x == '\\grad':
                self.nimm()
                v = math.radians(v)
            elif x and self.beginnt_faktor(x):
                v = mal(v, self.potenz())
            else:
                return v

    def potenz(self):
        v = self.grund()
        if self.da() == '^':
            self.nimm()
            h = self.gruppe()
            if isinstance(v, np.ndarray):
                raise Unlesbar('Potenz eines Vektors')
            v = v ** h
        return v

    def klammer(self):
        """Argument einer Funktion: (…) oder ein einzelner Faktor wie in sin x."""
        if self.da() != '(':
            v = self.potenz()
            if self.da() == '\\grad':
                self.nimm()
                v = math.radians(v)
            return v
        self.nimm('(')
        merk, self.im_betrag = self.im_betrag, 0
        v = self.summe()
        self.im_betrag = merk
        self.nimm(')')
        return v

    def gruppe(self):
        if self.da() == '{':
            self.nimm()
            merk, self.im_betrag = self.im_betrag, 0
            v = self.summe()
            self.im_betrag = merk
            self.nimm('}')
            return v
        x = self.nimm()
        if x[0].isdigit() and len(x) > 1:                        # 10^12 setzt nur die 1 hoch
            raise Unlesbar(f'^{x} ohne Klammer')
        return float(x) if x[0].isdigit() else self.variable(x)

    def index(self, x):
        if self.da() == '_':
            self.nimm()
            if self.da() == '{':
                self.nimm()
                x += '_'
                while self.da() != '}':
                    x += self.nimm().lstrip('\\')
                self.nimm('}')
            else:
                x += '_' + self.nimm().lstrip('\\')
        if self.da() == "'":
            self.nimm()
            x += '_strich'
        return x

    def variable(self, x):
        if x == 'e' and 'e' not in self.env and self.da() != '_':
            return math.e
        x = self.index(x.replace('§', '_').lstrip('\\'))
        if x not in self.env:
            raise Unlesbar(f'unbekannt: {x}')
        v = self.env[x]
        if callable(v):
            if self.t[self.i:self.i + 5] == ['^', '{', '-', '1', '}']:
                self.i += 5
                v = self.env.get(x + '_inv')
                if v is None:
                    raise Unlesbar(f'Umkehrfunktion {x}_inv fehlt in werte')
            if self.da() != '(':
                raise Unlesbar(f'Funktion {x} ohne Argument')
            return v(self.klammer())
        return v

    def grund(self):
        x = self.nimm()
        if x[0].isdigit():
            return float(x)
        if x == '-':
            return -self.potenz()
        if x == '(':
            merk, self.im_betrag = self.im_betrag, 0
            v = self.summe()
            self.im_betrag = merk
            self.nimm(')')
            return v
        if x == '|':
            self.im_betrag += 1
            v = self.summe()
            self.im_betrag -= 1
            self.nimm('|')
            return betrag(v)
        if x == '\\pi':
            return math.pi
        if x == '\\vektor':
            zeilen = [self.summe()]
            while self.da() == '\\zeile':
                self.nimm()
                zeilen.append(self.summe())
            self.nimm('\\ende')
            return np.array(zeilen, float)
        if x == '\\frac':
            z = self.gruppe()
            return z / self.gruppe()
        if x == '\\sqrt':
            n = 2
            if self.da() == '[':
                self.nimm()
                n = self.summe()
                self.nimm(']')
            v = self.gruppe()
            if v < 0:
                raise ValueError('Wurzel aus einer negativen Zahl')
            return v ** (1 / n)
        if x == '\\log':
            self.nimm('_')
            b = self.gruppe()
            v = self.klammer()
            return math.log(v) / math.log(b)
        if x in FUNKTION:
            return FUNKTION[x](self.klammer())
        if x in TRIG:
            hoch = None
            if self.da() == '^':
                self.nimm()
                hoch = self.gruppe()
            if hoch == -1:
                return UMKEHR[x](self.klammer())
            v = TRIG[x](self.klammer())
            return v if hoch is None else v ** hoch
        if x in GRIECHISCH or x.startswith(('\\vec§', '\\str§')) or (x.isalpha() and len(x) == 1):
            return self.variable(x)
        raise Unlesbar(x)


def wert(tex, env):
    leser = Leser(list(zerlege(tex)), env)
    v = leser.summe()
    if leser.da() is not None:
        raise Unlesbar(f'Rest ab {leser.da()}')
    if isinstance(v, complex):
        raise ValueError('komplex')
    return v


# ── Vergleichen ───────────────────────────────────────────────────────────────────────────────────
def abstand(a, b):
    if isinstance(a, np.ndarray) != isinstance(b, np.ndarray) or (isinstance(a, np.ndarray) and a.shape != b.shape):
        raise Unlesbar('Vektor mit Zahl verglichen')
    return float(np.max(np.abs(a - b)))


def groesse(a):
    return float(np.max(np.abs(a)))


def gleich(a, b, tol=1e-9):
    return abstand(a, b) <= max(1e-12, tol * max(groesse(a), groesse(b)))


def stellen(tex):
    """Rundungsschranke einer gezeigten Dezimalzahl, auch in Prozent und Grad; None, wenn es ein Term ist."""
    if '\\begin{pmatrix}' in tex:                                # Vektor: die gröbste Komponente zählt
        teile = [stellen(z) for z in re.sub(r'\\(?:begin|end)\{pmatrix\}', '', tex).split('\\\\')]
        return max(teile) if None not in teile else None
    s = re.sub(r'\\frac\{' + EINHEIT + r'\}\{' + EINHEIT + r'\}|' + EINHEIT + r'|\\[,;!]|\s', '', tex)
    m = re.fullmatch(r'-?\d+(?:\.(\d+))?(\\%|\^\{?\\circ\}?|°)?', s)
    if not m:
        return None
    teiler = 100 if m.group(2) == '\\%' else 180 / math.pi if m.group(2) and 'circ' in m.group(2) else 1
    return 0.5000001 * 10 ** -len(m.group(1) or '') / teiler


REL = re.compile(r'(\\approx|\\neq|\\leq?(?![a-z])|\\geq?(?![a-z])|\\lt(?![a-z])|\\gt(?![a-z])|=)')
MENGE = re.compile(r'(?:\\mathbb\{L\}|(?<![a-zA-Z\\])L)(?:_\d)?\s*=\s*(?:\\left)?\\\{(.*?)(?:\\right)?\\\}', re.S)
PUNKT = re.compile(r"(?<![a-zA-Z\\])([A-Z])(?:_\{?(\w+)\}?)?(')?\s*(?:\\left)?\(((?:[^()]|\([^()]*\))*?\\mid(?:[^()]|\([^()]*\))*)\\?(?:right)?\)")
UND_ODER = r'\\text\{\s*(?:oder|und)\s*\}|\\(?:vee|wedge|lor|land)(?![a-z])'


def aussagen(tex):
    """Aussagen einer Formel: an \\iff, «und», «oder» und Strichpunkt getrennt, nur die mit Relationszeichen."""
    tex = PUNKT.sub(' ', MENGE.sub(' ', BESCHREIBEND.sub(' ', tex)))      # beschreibende Form: nur in bereich_stimmt geprüft
    return [a for a in re.split(r'\\iff|\\(?:Longl|L)eftrightarrow|\\(?:Longr|R)ightarrow|\\qquad|\\quad|' + UND_ODER + r'|;|(?<!\\),', tex) if REL.search(a)]


def kette_stimmt(tex, env):
    """a = b \\approx c \\lt d: jedes Glied gegen das vorige; nach \\approx mit der Rundung des gezeigten Werts."""
    teile = REL.split(tex)
    if not teile[0].strip():
        teile = ['', *teile[1:]]                                 # Zeile, die mit = beginnt: Anschluss an die vorige
    glieder, zeichen = teile[0::2], teile[1::2]
    if not glieder[0].strip():
        glieder, zeichen = glieder[1:], zeichen[1:]
    if len(glieder) < 2:
        wert(glieder[0], env)
        return True
    werte = [wert(g, env) for g in glieder]
    genau, rund = werte[0], 0.0
    for z, g, v in zip(zeichen, glieder[1:], werte[1:]):
        diff = abstand(genau, v)
        tol = max(1e-12, 1e-9 * max(groesse(genau), groesse(v))) + rund
        if z == '\\approx':
            s = stellen(g)
            schranke = s if s is not None else 0.01 * max(groesse(genau), 1e-12)
            if diff > schranke + 1e-12 + rund:
                return False
            rund = max(rund, schranke)
            continue
        if z == '=':
            ok = diff <= tol
        elif z == '\\neq':
            ok = diff > tol
        elif z == '\\lt':
            ok = genau < v
        elif z == '\\gt':
            ok = genau > v
        elif z.startswith('\\le'):
            ok = genau <= v + tol
        else:
            ok = genau >= v - tol
        if not ok:
            return False
        genau = v
    return True


def stimmt(tex, env):
    """Mit \\pm: Es genügt, wenn die Aussage für eines der beiden Vorzeichen stimmt."""
    if '\\pm' not in tex:
        return kette_stimmt(tex, env)
    return any(kette_stimmt(tex.replace('\\pm', a).replace('\\mp', b), env) for a, b in (('+', '-'), ('-', '+')))


# ── Was in pruefung stehen darf ───────────────────────────────────────────────────────────────────
class Menge(tuple):
    """Endliche Lösungsmenge."""


class Punkt(tuple):
    """Punkt in der Ebene oder im Raum."""


@functools.lru_cache(maxsize=2048)
def uebersetzt(ausdruck):
    return compile(ausdruck.strip(), 'pruefung', 'eval')


class Bereich:
    """Lösungsbereich einer Ungleichung, als Bedingung für eine Variable."""
    def __init__(self, bedingung, variable='x', namen=None):
        self.text, self.var, self.namen = bedingung, variable, namen or {}

    def gilt(self, x):
        return bool(eval(uebersetzt(self.text), {**NAMEN, **self.namen}, {self.var: x}))


def undefiniert(ausdruck):
    try:
        eval(ausdruck, dict(NAMEN))
    except (ValueError, ZeroDivisionError):
        return True
    return False


def gleichwertig(a, b, von=-30, bis=30, variable='x'):
    """Zwei Bedingungen gelten für dieselben Zahlen (geprüft auf einem feinen Raster mit allen Vierteln und Dritteln)."""
    ja = lambda text, x: bool(eval(uebersetzt(text), dict(NAMEN), {variable: x}))
    return all(ja(a, x) == ja(b, x) for x in raster(von, bis))


def raster(von=-30, bis=30):
    return [k / 12 for k in range(12 * von, 12 * bis + 1)] + [k / 12 + 0.0173 for k in range(12 * von, 12 * bis)]


def nullstellen(f, von, bis, n=4000):
    """Nullstellen mit Vorzeichenwechsel im Intervall, durch Halbieren."""
    xs, aus = [von + (bis - von) * i / n for i in range(n + 1)], []
    ys = [f(x) for x in xs]
    for a, b, fa, fb in zip(xs, xs[1:], ys, ys[1:]):
        if fa == 0:
            aus.append(a)
        elif fa * fb < 0:
            for _ in range(80):
                m = (a + b) / 2
                a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
            aus.append((a + b) / 2)
    return aus + ([bis] if ys[-1] == 0 else [])


NAMEN = dict(log=lambda b, x: math.log(x) / math.log(b), lg=math.log10, ln=math.log, sqrt=math.sqrt, e=math.e, pi=math.pi, ceil=math.ceil,
             floor=math.floor, wurzel=lambda n, x: x ** (1 / n), gleich=gleich, undefiniert=undefiniert, round=round, abs=betrag,
             sin=math.sin, cos=math.cos, tan=math.tan, asin=math.asin, acos=math.acos, atan=math.atan,
             sind=lambda w: math.sin(math.radians(w)), cosd=lambda w: math.cos(math.radians(w)), tand=lambda w: math.tan(math.radians(w)),
             asind=lambda x: math.degrees(math.asin(x)), acosd=lambda x: math.degrees(math.acos(x)), atand=lambda x: math.degrees(math.atan(x)),
             grad=math.radians, v=lambda *x: np.array(x, float), norm=betrag, skalar=lambda a, b: float(np.dot(a, b)),
             menge=lambda *x: Menge(x), punkt=lambda *x: Punkt(x), bereich=Bereich, gleichwertig=gleichwertig, nullstellen=nullstellen,
             max=max, min=min, sum=sum, all=all, any=any, len=len, sorted=sorted, range=range)


def proben(quelle, bedingung, grenzen=(0.3, 9), n=6):
    """Zufällige Werte für alle Variablen in quelle, die die Bedingung erfüllen (fester Startwert); sonst positiv, nicht 1."""
    text = re.sub(r"'[^']*'", '', quelle)
    namen = sorted(set(re.findall(r'\b[a-zA-Z](?:_\d)?\b', text)) - {'e'})
    if not namen:
        return [{}]
    wurf, treffer = random.Random(13), []
    for _ in range(20000):
        env = {k: wurf.uniform(*grenzen) for k in namen}
        if any(abs(v - 1) < 0.05 for v in env.values()) or (bedingung and not eval(bedingung, dict(NAMEN), env)):
            continue
        treffer.append(env)
        if len(treffer) == n:
            return treffer
    raise SystemExit(f'keine Probe erfüllt «{bedingung}»')


def rechnereingabe(s, bogenmass=False):
    """Eingabe am TI-30X Pro MathPrint in einer Zeile; Winkel in Grad, ausser die Aufgabe trägt winkel='rad'."""
    s = s.replace('÷', '/').replace('×', '*').replace('^', '**').replace('²', '**2').replace('√', 'sqrt').replace('π', 'pi').replace('−', '-')
    s = re.sub(r'(sin|cos|tan)⁻¹', r'a\1', s)
    s = re.sub(r'(?<![a-z])ln\(', 'LN(', s)
    s = re.sub(r'(?<![a-z])log\(', 'LG(', s)
    s = re.sub(r'(?<=[\d)])(?=pi|sqrt|LN|LG|a?sin|a?cos|a?tan|\()', '*', s)
    hin, her = (lambda w: w, lambda w: w) if bogenmass else (math.radians, math.degrees)
    return eval(s, dict(LN=math.log, LG=math.log10, sqrt=math.sqrt, pi=math.pi, e=math.e, abs=abs,
                        sin=lambda w: math.sin(hin(w)), cos=lambda w: math.cos(hin(w)), tan=lambda w: math.tan(hin(w)),
                        asin=lambda x: her(math.asin(x)), acos=lambda x: her(math.acos(x)), atan=lambda x: her(math.atan(x))))


# ── Eine Teilaufgabe ──────────────────────────────────────────────────────────────────────────────
def formeln(t):
    return [a or b for a, b in MATHE.findall(t)]


def liste_werte(text, env):
    text = re.sub(r'\\[,;!]|\s', ' ', text).strip()
    return [wert(x, env) for x in re.split(r'[;,]', text)] if text else []


def intervalle(tex, env):
    """[a; b[ ∪ ]c; \\infty[ als Bedingung für eine Zahl; None, wenn keine Intervalle dastehen. Offene Grenze ] [ oder ( )."""
    rand = lambda s: -math.inf if re.fullmatch(r'\s*-\s*\\infty\s*', s) else math.inf if re.fullmatch(r'\s*\+?\s*\\infty\s*', s) else wert(s, env)
    s = re.sub(r'\\left|\\right|\\[,!]', '', tex)
    s = re.sub(r'^\s*(?:\\mathbb\{[LD]\}|[LDW](?:_f)?)\s*=\s*', '', s)
    ohne = re.fullmatch(r'\s*\\mathbb\{R\}\s*(?:\\setminus\s*(.*))?', s)            # R oder R ohne einzelne Zahlen
    if ohne:
        weg = liste_werte(re.sub(r'\\left|\\right|\\[{}]', '', ohne.group(1)), env) if ohne.group(1) else []
        return lambda x: not any(gleich(x, z) for z in weg)
    stuecke = [re.fullmatch(r'\s*([\[\](])([^;,]*)[;,]([^;,]*)([\[\])])\s*', x) for x in re.split(r'\\cup', s)]
    if not all(stuecke):
        return None
    paare = [(m.group(1) == '[', rand(m.group(2)), rand(m.group(3)), m.group(4) == ']') for m in stuecke]
    return lambda x: any((a < x or (za and x == a)) and (x < b or (zb and x == b)) for za, a, b, zb in paare)


def bereich_stimmt(tex, soll, env):
    """Resultat einer Ungleichung gegen die Bedingung der pruefung, an jeder Stelle des Rasters."""
    m = BESCHREIBEND.search(tex)
    if m:                                                        # Grundmenge und Bedingung getrennt
        ganz = {'N': lambda x: x == int(x) and x >= (1 if m[3] else 0), 'Z': lambda x: x == int(x)}.get(m[2], lambda x: True)
        return all((ganz(x) and kette_stimmt(m[4], {**env, m[1]: x})) == soll.gilt(x) for x in raster())
    ist = intervalle(tex, env)
    if ist is None:
        def ist(x):
            teile = re.split(r'(' + UND_ODER + r')', tex)
            wahr = kette_stimmt(teile[0], {**env, soll.var: x})
            for art, t in zip(teile[1::2], teile[2::2]):
                w = kette_stimmt(t, {**env, soll.var: x})
                wahr = wahr or w if re.search(r'oder|vee|lor', art) else wahr and w
            return wahr
    return all(ist(x) == soll.gilt(x) for x in raster())


def teil_pruefen(a, wo, t, hilfen_modul=None):
    melde = lambda m: fehler.append(f'{wo}: {m}')
    namen = {**NAMEN, **(hilfen_modul or {})}
    bed = t.get('bedingung') or a.get('bedingung')
    texvars = ' '.join(re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'\\(?:text|vec|overline|overrightarrow|mathbb|begin|end)\{[^}]*\}', ' ', f)) for f in
                       formeln(t['text'] + t['resultat'] + t['loesung']))
    texvars = ' '.join(re.findall(r'(?<![a-zA-Z])[a-zA-Z]_\d|[a-zA-Z]', re.sub(r'([a-zA-Z])_(\d)', r' \1_\2 ', texvars)))
    werte = {**a.get('werte', {}), **t.get('werte', {})}
    ohne_namen = re.sub(r'\b(?:' + '|'.join(map(re.escape, namen)) + r')\b(?=\()', ' ', t['pruefung'])
    envs = proben(re.sub(r'\b\w+(?==)|lambda [^:]*:', ' ', ohne_namen) + ' ' + texvars, bed, a.get('bereich', (0.3, 9)))
    funktionen = {k: eval(w, dict(namen)) for k, w in werte.items() if isinstance(w, str) and w.startswith('lambda')}
    envs = [{**env, **funktionen} for env in envs]
    soll = [eval(t['pruefung'], {**namen, **env}) for env in envs]
    res, runden = formeln(t['resultat']), re.search(r'Dezimale|auf ganze|auf Zehntel|auf Hundertstel|signifikant|[Rr]unde', a['auftrag'] + t['text'])

    # 1. Resultat gegen pruefung
    zahl['resultate'] += 1
    kandidaten, loesungen, schon = {}, [], {}
    aussage = re.match(r'(Richtig|Falsch)\b', t['resultat'])
    if aussage:
        if any(bool(s) != (aussage.group(1) == 'Richtig') for s in soll):
            melde(f'«{aussage.group(1)}» widerspricht der pruefung')
    einzeln = lambda s: s if type(s) is tuple else (s,)
    if not aussage and 'auswahl' not in a and all(x is None or isinstance(x, (bool, np.bool_)) for s in soll for x in einzeln(s)):
        lose.append(f"{wo}: {t['resultat'][:110]}")
    for env, s in zip(envs, soll):
        i = 0
        for x in () if aussage else einzeln(s):
            if x is None:
                i += 1
                continue
            if isinstance(x, str):                               # Zuordnen ohne Formel: pruefung nennt den Eintrag als Text
                if x != t['resultat']:
                    melde(f"Resultat {t['resultat']} ist nicht {x}")
                continue
            if isinstance(x, (bool, np.bool_)):
                if not x:
                    melde('Bedingung in pruefung nicht erfüllt')
                continue
            if i >= len(res):
                melde(f'pruefung verlangt Formel {i + 1}, das Resultat hat nur {len(res)}')
                break
            f, i = res[i], i + 1
            if isinstance(x, Menge):
                m = MENGE.search(f)
                ist = sorted(liste_werte(m.group(1), env)) if m else None
                st = None
                if m and runden and m.group(1).strip():
                    st = max((stellen(g) or 0) for g in re.split(r'[;,]', re.sub(r'\\[,;!]', '', m.group(1))))
                if ist is None or len(ist) != len(x) or not all(gleich(p, q) or (st and abs(p - q) <= st) for p, q in zip(ist, sorted(x))):
                    melde(f'Resultat {f} ist nicht die Lösungsmenge {sorted(x)}')
                loesungen = list(x)
            elif isinstance(x, Bereich):
                x.namen = {**(hilfen_modul or {}), **funktionen}
                schluessel = (f, x.text, *(repr(env.get(k)) for k in sorted(set(re.findall(r'[a-zA-Z]', re.sub(r'\\[a-zA-Z]+', ' ', f)))) if k != x.var))
                if schluessel not in schon:                      # ohne weitere Variablen genügt eine Probe statt sechs
                    schon[schluessel] = bereich_stimmt(f, x, env)
                if not schon[schluessel]:
                    melde(f'Resultat {f} ist nicht der Bereich {x.text}')
                if not loesungen:
                    treffer = [z for z in raster(-12, 12) if x.gilt(z)]
                    loesungen = treffer[::max(1, len(treffer) // 25)]
            elif isinstance(x, Punkt):
                m = PUNKT.search(f)
                ist = [wert(k, env) for k in m.group(4).split('\\mid')] if m else []
                grob = [stellen(k) for k in m.group(4).split('\\mid')] if m and runden else [None] * len(ist)
                if len(ist) != len(x) or not all(gleich(p, q) or (st and abs(p - q) <= st) for p, q, st in zip(ist, x, grob)):
                    melde(f'Resultat {f} ist nicht der Punkt {tuple(x)}')
            elif a.get('logarithmisch'):
                mant, ex = re.fullmatch(r'([\d.]+) \\cdot 10\^\{(\d+)\}', f).groups()
                if int(ex) != math.floor(x) or abs(10 ** (x - int(ex)) - float(mant)) > stellen(mant):
                    melde(f'Resultat {f} passt nicht zu lg = {x}')
            else:
                glied = REL.split(f)
                m = re.fullmatch(r'\s*([a-zA-Z])(?:_\{?\d\}?)?\s*', glied[0])
                if len(glied) > 1 and glied[1] in ('=', '\\approx') and m and not isinstance(x, np.ndarray):
                    kandidaten.setdefault(m.group(1), [])
                    if x not in kandidaten[m.group(1)]:
                        kandidaten[m.group(1)].append(x)
                env_r = {**env, **{k: eval(w, {**namen, **env}) for k, w in werte.items() if isinstance(w, str)}}
                ist = wert(glied[-1], env_r)
                st = stellen(glied[-1]) if runden or (len(glied) > 1 and '\\approx' in glied) else None
                grad = '\\circ' in glied[-1] and not isinstance(x, np.ndarray)       # Winkel: pruefung in Grad oder Bogenmass
                if not any(gleich(ist, z) or (st and abstand(ist, z) <= st) for z in ([x, math.radians(x)] if grad else [x])):
                    melde(f'Resultat {glied[-1]} = {ist}, pruefung = {x}')

    # 2. alle Gleichungen
    quellen = [('Resultat', t['resultat']), ('Lösung', t['loesung'])] + ([] if aussage else [('Aufgabe', t['text'])])
    unbekannt = [dict(zip(kandidaten, k)) for k in zip(*kandidaten.values())] if kandidaten and all(
        len(k) == len(next(iter(kandidaten.values()))) for k in kandidaten.values()) else [{}]
    unbekannte, leer = a.get('unbekannte', 'x'), any(isinstance(x, Menge) and not x for x in einzeln(soll[0])) or t['resultat'] == r'\(\{\,\}\)'
    loesungen += [float(x) for x in t.get('schein', [])]         # Kandidaten, die die Probe ausschliesst: nur im Lösungsweg erlaubt
    if loesungen:
        unbekannt = [{**u, unbekannte: x} for u in unbekannt for x in loesungen]
    # Hilfsgrössen des Lösungswegs (werte), bei einer Liste genügt einer der Werte
    liste = {k: v if isinstance(v, list) else [v] for k, v in werte.items()}
    hilfen = [[{k: eval(w, {**namen, **env}) for k, w in zip(liste, wahl)} for env in envs]
              for wahl in itertools.product(*liste.values())]
    bekannt = set(kandidaten) | set(liste) | ({unbekannte} if loesungen else set())
    for name, q in quellen:
        for f in formeln(q):
            if '\\square' in f and res:                           # Lücke: das Resultat einsetzen, dann ist die Gleichung prüfbar
                f = f.replace('\\square', '(' + res[0] + ')')
            for m in MENGE.finditer(f):
                try:
                    gut = not any(isinstance(x, Menge) for x in einzeln(soll[0])) or any(
                        isinstance(x, Menge) and len(x) == len(w := liste_werte(m.group(1), envs[0])) and all(abstand(p, q2) <= 0.0051 for p, q2 in zip(sorted(w), sorted(x)))
                        for x in einzeln(soll[0]))
                except (Unlesbar, ValueError) as ex:
                    offen.append(f'{wo} {name}: {m.group(0)}  ({ex})')
                    continue
                if not gut:
                    melde(f'{name}: {m.group(0)} ist nicht die Lösungsmenge')
            for m in PUNKT.finditer(f):
                name_p = m.group(1) + (f'_{m.group(2)}' if m.group(2) else '') + ('_strich' if m.group(3) else '')
                try:
                    ist = [[wert(k, {**env, **h}) for k in m.group(4).split('\\mid')] for env, h in zip(envs, hilfen[0])]
                    grob = max((stellen(k) or 0) for k in m.group(4).split('\\mid')) if '\\approx' in f or runden else 0
                except (Unlesbar, ValueError) as ex:
                    offen.append(f'{wo} {name}: {m.group(0)}  ({ex})')
                    continue
                gesucht = [hilfen[0][0][name_p]] if name_p in hilfen[0][0] else [x for x in einzeln(soll[0]) if isinstance(x, Punkt)] if name != 'Aufgabe' else []
                if name_p in hilfen[0][0]:
                    if not any(len(w[0]) == len(g) and all(abs(p - q2) <= max(grob, 1e-9) for p, q2 in zip(w[0], g)) for w in [ist] for g in gesucht):
                        melde(f'{name}: {m.group(0)} ist nicht {name_p} aus werte')
                elif name == 'Lösung' and not any(len(ist[0]) == len(g) and all(abs(p - q2) <= max(grob, 1e-9) for p, q2 in zip(ist[0], g)) for g in gesucht):
                    offen.append(f'{wo} {name}: {m.group(0)}  (Punkt {name_p} fehlt in werte)')
            if intervall_lesbar(f):
                x = next((x for x in einzeln(soll[0]) if isinstance(x, Bereich)), None)
                if x is not None and name != 'Aufgabe' and re.match(r'\s*(?:\\mathbb\{L\}|L)', f) and not bereich_stimmt(f, x, envs[0]):
                    melde(f'{name}: {f} ist nicht der Lösungsbereich')
                continue
            for s in aussagen(f):
                hat_x = re.search(rf'(?<![a-zA-Z\\]){unbekannte}(?![a-zA-Z])', s)
                # Produkt gleich null: jede richtige Lösung muss es erfüllen, und jede Nullstelle muss Lösung oder Scheinlösung sein.
                # Sonst fiele ein falscher zweiter Faktor nicht auf.
                produkt = len(loesungen) > 1 and hat_x and name == 'Lösung' and re.search(r'\)\s*(?:\\cdot\s*)?(?:\\left)?\(.*=\s*0\s*$', s)
                polynom = not produkt and len(loesungen) > 1 and hat_x and name == 'Lösung' and re.search(rf'{unbekannte}\^\{{?\d.*=\s*0\s*$', s)
                try:
                    trifft, grund = [], None
                    for u in unbekannt:                          # eine Scheinlösung darf nicht einsetzbar sein, solange eine andere passt
                        try:
                            trifft.append(any(all(stimmt(s, {**env, **u, **h}) for env, h in zip(envs, hilf)) for hilf in hilfen))
                        except (Unlesbar, ValueError, ZeroDivisionError) as ex:
                            trifft.append(False)
                            grund = grund or ex
                        if trifft[-1] and not (produkt or polynom and ansehen is not None):
                            break
                    if grund and not any(trifft):
                        raise grund
                    gut = any(trifft)
                    if polynom and gut and ansehen is not None:
                        schein = [float(x) for x in t.get('schein', [])]
                        if not all(ja or any(gleich(u[unbekannte], x) for x in schein) for u, ja in zip(unbekannt, trifft)):
                            ansehen.append(f'{wo}: {s.strip()}  (nicht jede Lösung erfüllt diese Zeile)')
                    if produkt and gut:
                        schein = [float(x) for x in t.get('schein', [])]
                        gut = all(ja or any(gleich(u[unbekannte], x) for x in schein) for u, ja in zip(unbekannt, trifft))
                        links = s.rsplit('=', 1)[0]
                        allein = not re.search(r'[a-zA-Z]', re.sub(r'\\[a-zA-Z]+', ' ', links).replace(unbekannte, ''))
                        try:
                            null = nullstellen(lambda x: wert(links, {**envs[0], **hilfen[0][0], unbekannte: x}), -40, 40, 480) if gut and allein else []
                        except (Unlesbar, ValueError, ZeroDivisionError):
                            null = []                            # nicht überall definiert: es bleibt beim Einsetzen der Lösungen
                        for z in null:
                            if not any(abs(z - x) < 1e-6 * max(1, abs(x)) for x in loesungen):
                                melde(f'{name}: {s.strip()} hat die Nullstelle {z:.4g}, die weder Lösung noch Scheinlösung (schein) ist')
                except OverflowError:                            # 7^500: nur über den Logarithmus geprüft
                    zahl['gross'] = zahl.get('gross', 0) + 1
                    continue
                except (Unlesbar, ValueError, ZeroDivisionError, TypeError, IndexError) as ex:
                    if name == 'Aufgabe' and setzt_funktion(s, werte):
                        continue
                    if leer and hat_x and (not isinstance(ex, Unlesbar) or 'Wurzel aus' in str(ex)):   # kein Probewert lässt sich einsetzen
                        zahl['ohne Lösung'] = zahl.get('ohne Lösung', 0) + 1
                        continue
                    offen.append(f'{wo} {name}: {s.strip()}  ({ex})')
                    continue
                if not gut and leer and hat_x:
                    zahl['ohne Lösung'] = zahl.get('ohne Lösung', 0) + 1     # keine Zahl erfüllt die Gleichung: nicht prüfbar
                    continue
                zahl['relationen'] += 1
                if not gut and not setzt(s, bekannt):
                    melde(f'{name}: {s.strip()} stimmt nicht')

    # 2a. Umformungszeilen einer Ungleichung haben meist denselben Lösungsbereich wie die Aufgabe. Fälle und Definitionsmengen
    #     dürfen abweichen, darum kein Fehler, sondern eine Liste zum Ansehen (--lose).
    b0 = next((x for x in einzeln(soll[0]) if isinstance(x, Bereich)), None)
    if b0 is not None and ansehen is not None:
        for _, f in MATHE.findall(t['loesung']):
            if f and re.search(r'\\(?:lt|gt|leq|geq)\b', f) and re.search(rf'(?<![a-zA-Z\\]){b0.var}(?![a-zA-Z])', f):
                def ja(z):
                    try:
                        return stimmt(f, {**envs[0], **hilfen[0][0], b0.var: z})
                    except (Unlesbar, ValueError, ZeroDivisionError, TypeError, IndexError):
                        return False
                anders = [z for z in raster(-12, 12) if ja(z) != b0.gilt(z)]
                if anders:
                    ansehen.append(f'{wo}: {f.strip()}  (anders als das Resultat bei {anders[0]:.4g}{", …" if len(anders) > 1 else ""})')

    # 2b. Terme ohne Relationszeichen: der Term der Aufgabe und jede abgesetzte Zeile sind gleich gross wie die pruefung;
    #     eine Zeile, die mit = beginnt, setzt die vorige fort. terme=False (Aufgabe oder Teil) schaltet es ab und wird gezählt.
    zahlen = [einzeln(s)[0] for s in soll]
    nur_zahlen = all(isinstance(z, (int, float, np.ndarray)) and not isinstance(z, bool) for z in zahlen)
    if not t.get('terme', a.get('terme', True)):
        zahl['ohne Termvergleich'] = zahl.get('ohne Termvergleich', 0) + 1
    elif nur_zahlen and formeln(t['text']) and a['stufe'] != 'anwendung' and not a.get('logarithmisch'):
        liste_soll = [x for x in soll[0] if x is not None and not isinstance(x, bool)] if type(soll[0]) is tuple else []
        erste = formeln(t['text'])[0]
        if len(formeln(t['text'])) == len(liste_soll) > 2:                                  # Zahlen ordnen: dieselben Zahlen in Aufgabe und Resultat
            if not all(map(gleich, sorted(liste_soll), sorted(wert(f, {}) for f in formeln(t['text'])))):
                melde('Aufgabe und pruefung enthalten nicht dieselben Zahlen')
            erste = '='
        zeilen = [erste] if not REL.search(erste) else []
        zeilen += [b for _, b in MATHE.findall(t['loesung']) if b and not REL.search(b)]
        for z in zeilen:
            zahl['terme'] = zahl.get('terme', 0) + 1
            try:
                gut = any(all(gleich(wert(z, {**env, **h}), x) for env, h, x in zip(envs, hilf, zahlen)) for hilf in hilfen)
            except (Unlesbar, ValueError) as ex:
                offen.append(f'{wo} Term: {z.strip()}  ({ex})')
                continue
            if not gut:
                melde(f'Term {z.strip()} hat nicht den Wert der pruefung')
    vorige = None
    for _, b in MATHE.findall(t['loesung']):
        if b and b.strip().startswith('=') and vorige:
            for env, h in zip(envs, hilfen[0]):
                try:
                    passt = gleich(wert(REL.split(vorige)[-1], {**env, **unbekannt[0], **h}), wert(REL.split(b)[2], {**env, **unbekannt[0], **h}))
                except (Unlesbar, ValueError) as ex:
                    offen.append(f'{wo} Zeile: {b.strip()}  ({ex})')
                    break
                if not passt:
                    melde(f'Zeile {b.strip()} passt nicht zur Zeile davor')
                    break
        vorige = b or vorige

    # Anklickbar ist eine Aufgabe nur, wenn alle Resultate Richtig/Falsch heissen: gemischt wäre ein Teil nicht anklickbar
    if aussage and any(x['resultat'] not in ('Richtig', 'Falsch') for x in a['teile']):
        melde('Richtig/Falsch gemischt mit anderen Resultaten')

    # 2c. Zuordnen: Resultat steht in der Auswahl, und bei Termen passt genau ein Eintrag. Einträge ohne Formel («Bild A»)
    #     lassen sich nicht nachrechnen: Dort nennt pruefung das Resultat als Text, unabhängig aus der Aufgabe bestimmt.
    if 'auswahl' in a:
        if t['resultat'] not in a['auswahl']:
            melde('Resultat steht nicht in der auswahl')
        if any(isinstance(z, str) for z in soll):
            pass                                                 # in 1. mit dem Resultat verglichen
        elif not any(isinstance(z, (bool, np.bool_, tuple)) for z in soll):
            passt = [w for w in a['auswahl'] if all(gleich(wert(re.sub(r'^\s*(?:y|[a-zA-Z]\(x\))\s*=', '', formeln(w)[0]), env), x) for env, x in zip(envs, soll))]
            if passt != [t['resultat']]:
                melde(f'auswahl: {len(passt)} Einträge passen')

    # 3. Rechnereingaben
    for ein, aus in re.findall(r'\[\[(.*?)\|(.*?)\]\]', t['loesung']):
        zahl['rechner'] += 1
        v = rechnereingabe(ein, a.get('winkel') == 'rad')
        if float(f'{v:.10g}') != float(aus):
            melde(f'Rechner {ein} zeigt {v:.10g}, nicht {aus}')
    if a['rechner'] is False and '[[' in t['loesung']:
        melde('Rechnereingabe in einer Aufgabe ohne Rechner')


def intervall_lesbar(f):
    try:
        return intervalle(f, {}) is not None
    except (Unlesbar, ValueError):
        return False


def setzt(s, bekannt):
    """«u = 100» legt einen Wert fest (Gegenbeispiel, Angabe in der Aufgabe), solange u keine gesuchte Grösse ist."""
    m = re.fullmatch(r'\s*([a-zA-Z](?:_\d)?)\s*=\s*(?:-?[\d.\\,]+|-?\\frac\{\d+\}\{\d+\})\s*(?:' + EINHEIT + r'|\\frac\{' + EINHEIT + r'\}\{' + EINHEIT + r'\})?\s*', s)
    return bool(m) and m.group(1) not in bekannt


def setzt_funktion(s, werte):
    """Die Aufgabe nennt eine gesuchte Funktion nur beim Namen (f(x) = a · x + b mit unbekannten a, b)."""
    m = re.match(r'\s*([a-z])(?:_\d)?\(', s)
    return bool(m) and m.group(1) not in werte and m.group(1) in ('f', 'g', 'h', 'k', 'p', 'q')


def gegenprobe(pfade):
    """Jede Ziffer in den Formeln um 1 erhöhen: Merkt der Selbsttest es nicht, prüft er diese Stelle nicht."""
    for pfad in pfade:
        modul = importlib.import_module('lernpfad_' + pfad)
        for feld in ('resultat', 'loesung', 'text'):
            n, still = 0, []
            for a in modul.AUFGABEN:
                for i, t in enumerate(a['teile']):
                    s = t[feld]
                    formel = [m.span() for m in re.finditer(r'\\\(.*?\\\)|\\\[.*?\\\]|\[\[.*?\]\]', s, re.S)]
                    for m in re.finditer(r'\d', s):
                        if not any(x <= m.start() < y for x, y in formel):
                            continue
                        n += 1
                        fehler.clear()
                        offen.clear()
                        verfaelscht = s[:m.start()] + str((int(m.group()) + 1) % 10) + s[m.end():]
                        try:
                            teil_pruefen(a, pfad, {**t, feld: verfaelscht}, getattr(modul, 'HILFEN', None))
                        except Exception:                        # nicht mehr auswertbar: ebenfalls gemerkt
                            continue
                        if not fehler and not offen:
                            still.append(f"{a['id']}{'abcdefghij'[i]}: …{s[max(0, m.start() - 22):m.start()]}>{m.group()}<{s[m.end():m.end() + 12]}…")
            print(f'{pfad} {feld}: {n} Ziffern verfälscht, {len(still)} nicht gemerkt', *still, sep='\n   ')
    return 0


def main(argv):
    global ansehen
    ansehen = [] if '--lose' in argv else None
    pfade = [argv[argv.index('--nur') + 1]] if '--nur' in argv else PFADE
    if '--gegenprobe' in argv:
        return gegenprobe(pfade)
    for pfad in pfade:
        modul = importlib.import_module('lernpfad_' + pfad)
        aufgaben, vorher = modul.AUFGABEN, dict(zahl)
        ids, ist = [a['id'] for a in aufgaben], {}
        if len(ids) != len(set(ids)):
            fehler.append(f'{pfad}: doppelte id')
        for a in aufgaben:
            wo = f"{pfad} {a['id']}"
            for feld in PFLICHT:
                if feld not in a:
                    fehler.append(f'{wo}: Feld {feld} fehlt')
            if a['id'][0] != a['stufe'][0]:
                fehler.append(f"{wo}: die id beginnt nicht mit dem Buchstaben der Stufe {a['stufe']}")
            if (a['stufe'] == 'anwendung') != ('niveau' in a):
                fehler.append(f'{wo}: niveau gehört zu Anwendungsaufgaben und nur dorthin')
            schluessel = (a['stufe'], '' if a['stufe'] == 'anwendung' else a['kompetenz'])
            ist[schluessel] = ist.get(schluessel, 0) + len(a['teile'])
            alles = a['titel'] + a['auftrag'] + ''.join(t['text'] + t['resultat'] + t['loesung'] for t in a['teile'])
            if 'ß' in alles or '$' in alles or re.search(r'\d,\d', alles):
                fehler.append(f'{wo}: ß, $ oder Dezimalkomma')
            for i, t in enumerate(a['teile']):
                try:
                    teil_pruefen(a, f"{wo}{'abcdefghij'[i]}", t, getattr(modul, 'HILFEN', None))
                except Exception as ex:                          # ein kaputter Ausdruck soll die übrigen nicht verdecken
                    fehler.append(f"{wo}{'abcdefghij'[i]}: {type(ex).__name__} {ex}")
        for k in sorted(set(modul.UMFANG) | set(ist)):
            n, soll = ist.get(k, 0), modul.UMFANG.get(k, 0)
            if abs(n - soll) > max(1, 0.1 * soll):
                fehler.append(f'{pfad}: {" ".join(k)} hat {n} Teilaufgaben, Richtwert ist {soll}')
        mein, meine_losen = [o for o in offen if o.startswith(pfad + ' ')], [o for o in lose if o.startswith(pfad + ' ')]
        if len(mein) > getattr(modul, 'OFFEN_MAX', 0):
            fehler.append(f"{pfad}: {len(mein)} Ausdrücke nicht auswertbar, erlaubt sind {getattr(modul, 'OFFEN_MAX', 0)} (--offen zeigt sie)")
        neu = {k: v - vorher.get(k, 0) for k, v in zahl.items()}
        print(f'Lernpfad {pfad}: {len(aufgaben)} Aufgaben, {sum(ist.values())} Teilaufgaben; {neu}, nicht auswertbar {len(mein)}, lose {len(meine_losen)}')
    if '--offen' in argv:
        print('Nicht auswertbar:', *offen, sep='\n  ')
    if '--lose' in argv:
        print('Lose (Resultat selber lesen):', *lose, sep='\n  ')
        print('Zeilen, die nicht dasselbe sagen wie das Resultat (Fall oder Definitionsmenge? selber lesen):', *ansehen, sep='\n  ')
    if fehler:
        print('FEHLER:', *dict.fromkeys(fehler), sep='\n  ')
        return 1
    print('Alle Resultate, Lösungswege und Rechneranzeigen stimmen.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
