#!/usr/bin/env python3
"""Sperrliste des Leitprogramms «Geraden in Ebene und Raum» — maschinell erzeugt.

Die Zufallsübungen dürfen keine Aufgabe würfeln, die an fester Stelle steht (HOWTO-leitprogramme §15, «Sperrliste
maschinell, nicht von Hand»). Dieses Skript liest die Quellen, erkennt darin Punkte, Vektoren und Geraden in
Parameterform und bildet die Schlüssel in derselben Normalform wie seite.js (gkey, wkey, K:…):

    G:d|m     Gerade: d = gekürzter Richtungsvektor (erste Komponente ≠ 0 positiv), m = A × d (Ebene: z = 0)
    W:d1|d2   Paar zweier Richtungen (gekürzt, sortiert) — Winkelaufgaben
    K:u|v     Vektorpaar, u mit dem Buchstaben k in einer Komponente — «für welches k senkrecht»

Quellen (nur gelesen):
  eigen     der Inhalt der Seite (Festhalten, Aufgaben, Vortest; von seite.py übergeben), seite.js ausserhalb der Würfel (SIMFEST, SIMWINKEL, Leistentexte), clips/s4-3c-lp-*.json,
            gesamttest.tex, bewertungspaket.tex und die Themenseite schwerpunkt/s4-3c-geraden.html
  fremd     alle anderen Leitprogramme (leitprogramme/*.html), ihre Gesamttests und Bewertungspakete
            (downloads/leitprogramme/*/*.tex) und die Themenseiten s4-3a, s4-3b, s4-3d
Erkannt wird je Zeile (bzw. je Zeichenkette eines Drehbuchs):
  1. Gerade in Parameterform: Vektor ± Parameter · Vektor (\\binom, pmatrix);
  2. je zwei nebeneinander stehende Punkte/Vektoren einer Zeile — eigen: als Gerade durch beide Punkte, als Stützpunkt
     mit Richtung und als Richtungspaar; fremd: nur als Richtungspaar und nur aus der Vektorgeometrie (SP 4.3a, b, d) —
     eine fremde Gerade zählt nur ausgeschrieben;
  3. die Richtungsvektoren zweier nebeneinander ausgeschriebener Geraden als Richtungspaar.
Gesperrt wird nur, was gestellt ist: Zu breite Listen verdrängen die ebenen Aufgaben (wenige kleine Zahlen), siehe
pruef-sperre.mjs (Anteil ebener Würfe roh und nach der Sperre).

    python3 scripts/lp/geraden-im-raum/sperre.py          Anzahl je Quelle
    python3 scripts/lp/geraden-im-raum/sperre.py --alle   jeder Schlüssel mit Herkunft

seite.py ruft fest() auf und setzt die Liste in seite.js ein. Gegenprobe: pruef-sperre.mjs.
"""
import glob
import html
import json
import os
import re
import sys
from fractions import Fraction as Fr
from math import gcd

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
NAME = 'geraden-im-raum'

ZAHL = r'-?\d+(?:\.\d+)?'
KOMP = r'\s*(' + ZAHL + r'|k|-k|\\frac\{-?\d+\}\{\d+\}|\\dfrac\{-?\d+\}\{\d+\})\s*'
TRENN = r'(?:\\mid|\|)'
RE_BINOM = re.compile(r'\\d?binom\{' + KOMP + r'\}\{' + KOMP + r'\}')
RE_PMAT = re.compile(r'\\begin\{[pb]?(?:small)?matrix\}(.*?)\\end\{[pb]?(?:small)?matrix\}', re.S)
RE_PUNKT = re.compile(r'\(' + KOMP + TRENN + KOMP + r'(?:' + TRENN + KOMP + r')?\)')
RE_GERADE = re.compile(r'⟦(\d+)⟧\s*([+-])\s*(?:[a-z]|\\lambda|\\mu)\s*(?:\\cdot|·)?\s*⟦(\d+)⟧')


def zahl(t):
    t = t.strip()
    m = re.match(r'\\d?frac\{(-?\d+)\}\{(\d+)\}$', t)
    if m:
        return Fr(int(m.group(1)), int(m.group(2)))
    if t in ('k', '-k'):
        return t
    return Fr(t)


def normal(s):
    s = html.unescape(s)
    for _ in range(3):
        s = s.replace('\\\\\\\\', '\\\\')
    s = s.replace('\\\\(', '\\(').replace('\\\\)', '\\)')
    s = re.sub(r'\\\\(?=[a-zA-Z])', r'\\', s)                 # \\binom (Python-/JS-Quelle) → \binom
    s = s.replace('−', '-').replace('\u2009', ' ').replace('&nbsp;', ' ')
    s = re.sub(r'\\[,;!]|\\left|\\right|\\phantom\{[^{}]*\}', '', s)
    s = re.sub(r'\\f[a-e]\{([^{}]*)\}', r'\1', s)              # Farbmakros der Clips
    s = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', s)
    return s


def tupel(text):
    """Alle Punkte und Vektoren einer Zeile in Lesereihenfolge: Liste (Position, Komponenten); dazu der Text mit ⟦i⟧."""
    funde = []
    for m in RE_BINOM.finditer(text):
        funde.append((m.start(), m.end(), [m.group(1), m.group(2)]))
    for m in RE_PMAT.finditer(text):
        teile = [t for t in re.split(r'\\\\', m.group(1)) if t.strip()]
        if 2 <= len(teile) <= 3 and all(re.fullmatch(KOMP, t) for t in teile):
            funde.append((m.start(), m.end(), teile))
    for m in RE_PUNKT.finditer(text):
        funde.append((m.start(), m.end(), [g for g in m.groups() if g is not None]))
    funde.sort()
    aus, marke, letzte = [], '', 0
    for a, e, komp in funde:
        if a < letzte:
            continue
        try:
            v = [zahl(k) for k in komp]
        except (ValueError, ZeroDivisionError):
            continue
        marke += text[letzte:a] + '⟦%d⟧' % len(aus)
        aus.append(v)
        letzte = e
    return aus, marke + text[letzte:]


def ganz(v):
    """Vektor aus Brüchen → ganzzahlig (mit dem kgV der Nenner erweitert)."""
    n = 1
    for x in v:
        n = n * x.denominator // gcd(n, x.denominator)
    return [int(x * n) for x in v]


def prim(u):
    d = ganz(list(u) + [Fr(0)] * (3 - len(u)))
    g = gcd(gcd(abs(d[0]), abs(d[1])), abs(d[2])) or 1
    d = [x // g for x in d]
    e = d[0] if d[0] else d[1] if d[1] else d[2]
    return [-x for x in d] if e < 0 else d


def kreuz(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def gkey(A, u):
    if not any(u):
        return None
    d = prim(u)
    m = kreuz(list(A) + [Fr(0)] * (3 - len(A)), d)
    if any(Fr(x).denominator != 1 for x in m):
        return None                                           # kein Wurf hat ein gebrochenes Moment
    return 'G:' + ','.join(str(x) for x in d) + '|' + ','.join(str(int(x)) for x in m)


def wkey(u, v):
    if not any(u) or not any(v):
        return None
    return 'W:' + '|'.join(sorted([','.join(map(str, prim(u))), ','.join(map(str, prim(v)))]))


def fmt(x):
    return x if isinstance(x, str) else (str(int(x)) if x.denominator == 1 else str(float(x)))


def aus_text(text, alle_paare, richtung=True):
    """Schlüssel einer Zeile."""
    keys = set()
    T, marke = tupel(normal(text))
    if not T:
        return keys
    rein = [not any(isinstance(x, str) for x in v) for v in T]
    for m in RE_GERADE.finditer(marke):
        i, j = int(m.group(1)), int(m.group(3))
        if rein[i] and rein[j] and len(T[i]) == len(T[j]):
            keys.add(gkey(T[i], T[j]))
    richt = []                                             # Richtungsvektoren der ausgeschriebenen Geraden, in Lesereihenfolge
    for m in RE_GERADE.finditer(marke):
        j = int(m.group(3))
        if rein[j]:
            richt.append(T[j])
    for u, v in zip(richt, richt[1:]):                         # zwei Geraden nebeneinander: ihr Richtungspaar (Schnittwinkel)
        if len(u) == len(v) and richtung:
            keys.add(wkey(u, v))
    # Nur was gestellt ist (Durchsicht 27.12.2026, Seite M8): je zwei NEBENEINANDER stehende Punkte/Vektoren. Früher wurde
    # jedes Paar einer Zeile in drei Rollen gesperrt; das fegte die ebenen Würfe fast leer (Schnittwinkel 29 → 4 %).
    #   eigen: Gerade durch beide Punkte, Stützpunkt mit Richtung, Richtungspaar;  fremd: nur das Richtungspaar.
    n = len(T)
    for i in range(n - 1):
        P, Q = T[i], T[i + 1]
        if len(P) != len(Q) or P == Q:
            continue
        if rein[i] and rein[i + 1]:
            if alle_paare:
                keys.add(gkey(P, [q - p for p, q in zip(P, Q)]))
                keys.add(gkey(P, Q))
            if richtung:
                keys.add(wkey(P, Q))
    for i in range(n):                                         # Vektor mit k und ein Zahlenvektor derselben Zeile
        for j in range(i + 1, min(n, i + 16)):
            P, Q = T[i], T[j]
            if len(P) != len(Q) or rein[i] == rein[j]:
                continue
            ku, zv = (P, Q) if rein[j] else (Q, P)
            if sum(1 for x in ku if isinstance(x, str)) == 1 and 'k' in ku:
                keys.add('K:' + ','.join(fmt(x) for x in ku) + '|' + ','.join(fmt(x) for x in zv))
    keys.discard(None)
    return keys


def lies(pfad):
    with open(pfad, encoding='utf-8') as fh:
        return fh.read()


def js_fest(js):
    """SIMFEST (Geraden der Simulationen) und SIMWINKEL (Richtungspaare) aus seite.js."""
    keys = set()
    m = re.search(r'var SIMFEST = (\[.*?\]);', js, re.S)
    for A, u in json.loads(m.group(1)):
        keys.add(gkey([Fr(x) for x in A], [Fr(x) for x in u]))
    m = re.search(r'var SIMWINKEL = (\[.*?\]);', js, re.S)
    for u, v in json.loads(m.group(1)):
        keys.add(wkey([Fr(x) for x in u], [Fr(x) for x in v]))
    keys.discard(None)
    return keys


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


VEKTORQUELLEN = ('vektoren-komponenten', 'skalarprodukt', 'ebenen-im-raum', 'schwerpunkt/s4-3')


def sammeln(seite=None):
    """Liste (Quelle, Schlüsselmenge). `seite`: Inhalt der Seite (von seite.py); sonst wird die gebaute Seite gelesen."""
    aus = []

    def zeilen(name, text, alle):
        k = set()
        for z in text.split('\n'):
            k |= aus_text(z, alle)
        aus.append((name, k))

    if seite is None:
        seite = lies(os.path.join(WURZEL, 'leitprogramme', NAME + '.html'))
        seite = seite[seite.index('<body>'):seite.index('/* Leitprogramm Geraden in Ebene und Raum — Simulationen')]
    zeilen('Seite (Inhalt)', seite, True)
    js = lies(os.path.join(HIER, 'seite.js'))
    aus.append(('seite.js SIMFEST/SIMWINKEL', js_fest(js)))
    a, b = js.index('/* ---------- Übungen mit Rückmeldung'), js.index('/* ---------- Minigrafen')
    zeilen('seite.js Leisten', js[:a] + js[b:], True)
    for p in sorted(glob.glob(os.path.join(WURZEL, 'clips', 's4-3c-lp-*.json'))):
        k = set()
        for s in strings(json.load(open(p, encoding='utf-8'))):
            k |= aus_text(s, True)
        aus.append((os.path.basename(p), k))
    for t in ('gesamttest.tex', 'bewertungspaket.tex'):
        p = os.path.join(WURZEL, 'downloads', 'leitprogramme', NAME, t)
        if os.path.exists(p):
            zeilen(t, lies(p), True)
    zeilen('Themenseite s4-3c', lies(os.path.join(WURZEL, 'schwerpunkt', 's4-3c-geraden.html')), True)
    fremd = sorted(glob.glob(os.path.join(WURZEL, 'leitprogramme', '*.html'))
                   + glob.glob(os.path.join(WURZEL, 'downloads', 'leitprogramme', '*', '*.tex'))
                   + glob.glob(os.path.join(WURZEL, 'schwerpunkt', 's4-3[abd]-*.html')))
    for p in fremd:
        if '/' + NAME + '.html' in p or '/' + NAME + '/' in p:
            continue
        # Richtungspaare zählen nur aus der Vektorgeometrie. Zwei Punkte eines Funktionsgrafen (lineare-funktionen,
        # diagramme, …) sind keine Winkelaufgabe; von dort gilt nur eine ausgeschriebene Gerade.
        vektor = any(t in p for t in VEKTORQUELLEN)
        k = set()
        for z in lies(p).split('\n'):
            if '\\binom' in z or 'matrix' in z or '\\mid' in z:
                k |= aus_text(z, False, vektor)
        if k:
            aus.append(('fremd: ' + os.path.relpath(p, WURZEL), k))
    return aus


def fest(seite=None):
    k = set()
    for _, s in sammeln(seite):
        k |= s
    return sorted(k)


if __name__ == '__main__':
    gesamt = set()
    for name, k in sammeln():
        print('%5d  %s' % (len(k), name))
        if '--alle' in sys.argv:
            for x in sorted(k):
                print('         ', x)
        gesamt |= k
    print('%5d  Schlüssel insgesamt' % len(gesamt))
