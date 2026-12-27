#!/usr/bin/env python3
"""Sperrliste des Leitprogramms «Ebenen im Raum» — maschinell erzeugt.

Die Zufallsübungen dürfen keine Aufgabe würfeln, die an fester Stelle steht (HOWTO-leitprogramme §15, «Sperrliste
maschinell, nicht von Hand»). Dieses Skript liest die Quellen, erkennt darin Zahlentripel (Spaltenvektoren, Punkte,
Listen in JavaScript) und bildet daraus die Schlüssel in derselben Normalform wie die Übungstypen in seite.js:

    uv:a,b,c|d,e,f            zwei Vektoren, die im selben Stück vorkommen (sortiert) — sperrt jede Übung, deren Ebene
                              diese beiden Spannvektoren hat (ebenenpunkt, spannt-auf, punktprobe, komponente,
                              durchstoss, lage-ge, lage-ee, dachhoehe, unter-dach)
    p3:a,b,c|d,e,f|g,h,i      drei Punkte im selben Stück (sortiert) — sperrt spannvektoren und drei-punkte

Ein «Stück» ist eine Zeile (HTML, JavaScript, LaTeX), ein Absatz (LaTeX) oder eine Zeichenkette bzw. eine ganze Szene
(Drehbuch). Lieber zu viel sperren als zu wenig: Jedes Paar und jedes Tripel eines Stücks zählt, gleich ob die Zahlen
dort Punkt oder Vektor sind.

Quellen (nur gelesen): der Seiteninhalt aus seite.py (Vortest, Festhalten, Aufgaben), seite.js ausserhalb der
Übungstypen (Arbeitsbereiche), clips/s4-3d-lp-*.json, downloads/leitprogramme/ebenen-im-raum/*.tex, die Themenseite
schwerpunkt/s4-3d-ebenen.html, die Gesamttests und Bewertungspakete ALLER anderen Leitprogramme
(downloads/leitprogramme/*/*.tex) und die Seiten der vorausgesetzten Leitprogramme der Vektorgeometrie, soweit vorhanden.
Dazu HAND: Stellungen der Regler, die nirgends als Zahl im Quelltext stehen (v drehen, Höhe von C, Hinterkante).

    python3 scripts/lp/ebenen-im-raum/sperre.py          Übersicht: Quelle → Zahl der Schlüssel
    python3 scripts/lp/ebenen-im-raum/sperre.py --kurz   nur die Schlüssel

seite.py ruft fest(body) auf und setzt die Liste in seite.js ein. Gegenprobe: pruef-sperre.mjs.
"""
import glob
import html
import itertools
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, '..', '..', '..'))

ZAHL = r'[-−]?\d+(?:\.\d+)?'
MUSTER = [
    re.compile(r'\\begin\{pmatrix\}\s*(%s)\s*\\\\\s*(%s)\s*\\\\\s*(%s)\s*\\end\{pmatrix\}' % (ZAHL, ZAHL, ZAHL)),   # Spalte
    re.compile(r'\(\s*(%s)\s*(?:\\mid|\|)\s*(%s)\s*(?:\\mid|\|)\s*(%s)\s*\)' % (ZAHL, ZAHL, ZAHL)),                 # Punkt
    re.compile(r'[\[(]\s*(%s)\s*,\s*(%s)\s*,\s*(%s)\s*[\])]' % (ZAHL, ZAHL, ZAHL)),                                  # Liste, Tupel
    re.compile(r'\\[A-Za-z]+\{\s*(%s)\s*\}\{\s*(%s)\s*\}\{\s*(%s)\s*\}' % (ZAHL, ZAHL, ZAHL)),                          # LaTeX-Makro \vek{…}{…}{…}, \p{…}{…}{…}
]


def norm(s):
    x = float(s.replace('−', '-'))
    return str(int(x)) if x == int(x) else repr(x)


def tripel(stueck):
    """alle Zahlentripel eines Stücks, jedes einmal, in der Reihenfolge des Auftretens"""
    s = re.sub(r'\\{2,}', lambda m: '\\' * (len(m.group(0)) // 2), stueck)       # JS/JSON: verdoppelte Rückstriche
    s = s.replace('\\\\\\\\', '\\\\')
    aus = []
    for kandidat in (stueck, s):
        for m in MUSTER:
            for t in m.finditer(kandidat):
                k = ','.join(norm(x) for x in t.groups())
                if k not in aus:
                    aus.append(k)
    return aus


def schluessel(stueck, tripelmax=14):
    t = tripel(stueck)
    if len(t) < 2 or len(t) > tripelmax:
        return []
    aus = ['uv:' + '|'.join(sorted(q)) for q in itertools.combinations(t, 2)]
    aus += ['p3:' + '|'.join(sorted(q)) for q in itertools.combinations(t, 3)]
    return aus


def stuecke_text(text, absatz=False):
    yield from text.split('\n')
    if absatz:
        yield from re.split(r'\n\s*\n', text)


def stuecke_json(pfad):
    d = json.load(open(pfad))

    def ketten(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, dict):
            for w in x.values():
                yield from ketten(w)
        elif isinstance(x, list):
            if x and all(isinstance(w, (int, float)) for w in x) and len(x) == 3:
                yield json.dumps(x)
            for w in x:
                yield from ketten(w)
    for sz in d.get('szenen', []):
        alle = list(ketten(sz))
        yield from alle
        yield ' '.join(a for a in alle if '\\' in a or '(' in a)          # die ganze Szene: Punkte stehen oft je in einer Zeile
    for fr in d.get('fragen', []):
        yield ' '.join(ketten(fr))


def hand():
    """Reglerstellungen der Arbeitsbereiche, die nicht als Zahl im Quelltext stehen."""
    def t(*a):
        return ','.join(norm(str(x)) for x in a)
    aus = []
    for k in (0, 0.5, 1, 1.5, 2):                                          # sim1: v(k) = (2k | 2 − k | k)
        aus.append('uv:' + '|'.join(sorted([t(2, 0, 1), t(2 * k, 2 - k, k)])))
    for c in range(0, 7):                                                  # sim2: C(5 | 3 | c)
        aus.append('p3:' + '|'.join(sorted([t(1, 1, 1), t(3, 2, 2), t(5, 3, c)])))
        aus.append('uv:' + '|'.join(sorted([t(2, 1, 1), t(4, 2, c - 1)])))
    for hk in (5, 5.5, 6, 6.5, 7):                                 # sim5: Hinterkante
        aus.append('uv:' + '|'.join(sorted([t(6, 0, 0), t(0, 5, hk - 4)])))
    return aus


def quellen(body):
    """(Name, [Stücke]) je Quelle"""
    q = [('Seiteninhalt (seite.py)', list(stuecke_text(html.unescape(body))))]
    js = open(os.path.join(HIER, 'seite.js')).read()
    js = js[:js.index('    var TYPEN = {')] + js[js.index('    /* Pultdach, Vordach oder Rampe'):]     # ohne die Übungstypen
    q.append(('seite.js (Arbeitsbereiche)', list(stuecke_text(js))))
    for p in sorted(glob.glob(os.path.join(WURZEL, 'clips', 's4-3d-lp-*.json'))):
        q.append(('clips/' + os.path.basename(p), list(stuecke_json(p))))
    for p in sorted(glob.glob(os.path.join(WURZEL, 'downloads', 'leitprogramme', '*', '*.tex'))):
        q.append((os.path.relpath(p, WURZEL), list(stuecke_text(open(p).read(), absatz=True))))
    seiten = ['schwerpunkt/s4-3d-ebenen.html'] + ['leitprogramme/%s.html' % n for n in
                                                  ('vektoren-komponenten', 'skalarprodukt', 'geraden-im-raum', 'raumgeometrie-grundlagen', 'gleichungssysteme')]
    for s in seiten:
        p = os.path.join(WURZEL, s)
        if os.path.exists(p):
            q.append((s, list(stuecke_text(html.unescape(open(p).read())))))
    return q


def fest(body, mit_herkunft=False):
    alle, herkunft = set(hand()), [('Reglerstellungen (HAND)', len(hand()))]
    for name, st in quellen(body):
        k = set()
        for s in st:
            k.update(schluessel(s))
        herkunft.append((name, len(k)))
        alle |= k
    return (sorted(alle), herkunft) if mit_herkunft else sorted(alle)


if __name__ == '__main__':
    ziel = os.path.join(WURZEL, 'leitprogramme', 'ebenen-im-raum.html')
    seite = open(ziel).read()
    body = seite[seite.index('<body>'):seite.index('<script>\n  window.MathJax')]
    liste, her = fest(body, True)
    if '--kurz' in sys.argv:
        print('\n'.join(liste))
    else:
        for name, n in her:
            print('%6d  %s' % (n, name))
        print('%6d  Schlüssel insgesamt (ohne Doppelte)' % len(liste))
