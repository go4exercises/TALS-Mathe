#!/usr/bin/env python3
"""Sperrliste des Leitprogramms «Vektoren: Begriff und Komponenten» — maschinell erzeugt.

Die Zufallsübungen dürfen keine Aufgabe würfeln, die das Leitprogramm an fester Stelle stellt
(HOWTO-leitprogramme §15, «Sperrliste maschinell, nicht von Hand»). Dieses Skript liest die Quellen,
erkennt darin Vektoren, Punkte und Polarformen und bildet die Schlüssel in derselben Normalform, die die
Übungstypen in seite.js für ihre Würfe bilden:

    E:x,y[,z]     ein Vektor oder Punkt, der an fester Stelle vorkommt (Polarform aus Komponenten, Quadrant)
    B:p,q[,r]     dasselbe ohne Vorzeichen und Reihenfolge, Beträge aufsteigend — seit 27.12.2026 von keinem
                  Übungstyp mehr gebraucht: «Betrag» und «Vektor mit Länge» sperren nach E, sonst fegt jedes
                  feste Beispiel eine ganze Tripel-Familie (acht Vektoren) aus dem Wurfraum
    P:t1|t2       zwei Vektoren oder Punkte desselben Stücks, sortiert (Summe, Differenz, Vielfache,
                  Verbindungsvektor, Abstand, kollinear, Richtungen einer Zerlegung, Resultierende)
    O:r:phi       Polarform (r; φ)

Quellen (nur gelesen):
  eigen   seite.py (Festhalten, Aufgaben mit Lösungen, Vortest, Minigrafen), seite.js ausserhalb der
          Übungstypen (Leisten der Simulationen), clips/s4-3a-lp-*.json (Formeln, Notizen, Fragen, Pfeile
          im Bild samt ihrem Vektor Spitze minus Fuss), gesamttest.tex, bewertungspaket.tex
  thema   schwerpunkt/s4-3a-vektorbegriff-komponenten.html
  fremd   die Leitprogramme des Vorwissens (Seite, Gesamttest, Bewertungspaket) — von dort nur Paare von
          Punkten oder Vektoren (P), damit etwa «Abstand von A und B» keine Aufgabe von dort wiederholt.

Ein Stück ist eine Zeile (Seite, Skript, Themenseite), eine Szene samt ihrer Frage (Clip) oder eine Aufgabe
(LaTeX). Alle Vektoren und Punkte eines Stücks bilden miteinander Paare. Lieber zu viel sperren als zu wenig:
Was erkannt wird, aber kein Übungstyp würfeln kann, schadet nicht.

    python3 scripts/lp/vektoren-komponenten/sperre.py          Schlüssel mit Herkunft
    python3 scripts/lp/vektoren-komponenten/sperre.py --kurz   nur die Anzahl je Art

seite.py ruft fest() auf und setzt die Liste in seite.js ein — nach jeder Änderung an einer Quelle genügt ein
neuer Lauf von seite.py. Gegenprobe: pruef-eigen.mjs (20 000 Würfe je Typ, dazu eine zweite, von Hand
geschriebene Aufstellung der festen Aufgaben, die alle in dieser Liste stehen müssen).
"""
import glob
import html
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
NAME = 'vektoren-komponenten'
CLIPS = os.path.join(WURZEL, 'clips', 's4-3a-lp-*.json')
TEX = os.path.join(WURZEL, 'downloads', 'leitprogramme', NAME)
THEMENSEITE = os.path.join(WURZEL, 'schwerpunkt', 's4-3a-vektorbegriff-komponenten.html')
# Leitprogramme des Vorwissens (Vortest verweist auf sie) — feste Reihenfolge, damit die Liste wiederholbar ist
FREMD = ['dreiecke', 'trigonometrische-berechnungen', 'einheitskreis', 'geometrie-grundlagen', 'lineare-funktionen',
         'gleichungssysteme', 'raumgeometrie-grundlagen']


def tz(v):
    """Zahl wie tz() in seite.js: höchstens vier Dezimalen, ganze Zahlen ohne Punkt."""
    r = math.floor(abs(v) * 10000 + 0.5) / 10000
    if v < 0 and r != 0:
        r = -r
    return str(int(r)) if r == int(r) else repr(r)


Z = r'[-−]?\s?\d+(?:\.\d+)?'


def zahl(s):
    s = s.replace('−', '-').replace(' ', '').replace('{', '').replace('}', '')
    try:
        return float(s)
    except ValueError:
        return None


def tupel(s):
    """Alle Vektoren und Punkte in einem Stück Text (LaTeX, Klartext, JS) als Tupel von Zahlen."""
    s = html.unescape(s)
    s = re.sub(r'\\+', r'\\', s)                       # Python- und JS-Quelltext verdoppeln den Rückstrich
    s = s.replace('\\,', ' ').replace('\\;', ' ').replace('\\!', '')
    aus = []
    for m in re.finditer(r'\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}', s, re.S):
        teile = [zahl(t) for t in re.split(r'\\(?![a-zA-Z])', m.group(1))]
        if 2 <= len(teile) <= 3 and all(t is not None for t in teile):
            aus.append(tuple(teile))
    for m in re.finditer(r'\\binom\{(%s)\}\{(%s)\}' % (Z, Z), s):
        aus.append((zahl(m.group(1)), zahl(m.group(2))))
    # Kürzel der beiden .tex: \vk{a}{b}, \vz{a}{b} (klein gesetzt), \vkk{a}{b}{c}, \vzz{a}{b}{c}
    for m in re.finditer(r'\\v[kz]\{(%s)\}\{(%s)\}' % (Z, Z), s):
        aus.append((zahl(m.group(1)), zahl(m.group(2))))
    for m in re.finditer(r'\\v(?:kk|zz)\{(%s)\}\{(%s)\}\{(%s)\}' % (Z, Z, Z), s):
        aus.append(tuple(zahl(g) for g in m.groups()))
    # Minigrafen der Seite: data-pfeile="xa,ya,xb,yb,…;…" — Fuss, Spitze und der Vektor dazwischen
    for m in re.finditer(r'data-pfeile="([^"]*)"', s):
        for st in m.group(1).split(';'):
            q = [zahl(x) for x in st.split(',')[:4]]
            if len(q) == 4 and all(x is not None for x in q):
                aus += [(q[0], q[1]), (q[2], q[3]), (round(q[2] - q[0], 6), round(q[3] - q[1], 6))]
    for m in re.finditer(r'\(\s*(%s)\s*(?:\\mid|\|)\s*(%s)(?:\s*(?:\\mid|\|)\s*(%s))?\s*\)' % (Z, Z, Z), s):
        aus.append(tuple(zahl(g) for g in m.groups() if g is not None))
    return [t for t in aus if all(abs(x) < 1000 for x in t)]


def tupel_js(s):
    """Dazu die Schreibweisen des Seitenskripts: S(4, -2), P(-5, 3) und Felder [4, 1]."""
    aus = tupel(s)
    for m in re.finditer(r'\b[SP]\(\s*(%s)\s*,\s*(%s)\s*\)' % (Z, Z), s):
        aus.append((zahl(m.group(1)), zahl(m.group(2))))
    for m in re.finditer(r'\[\s*(%s)\s*,\s*(%s)(?:\s*,\s*(%s))?\s*\]' % (Z, Z, Z), s):
        aus.append(tuple(zahl(g) for g in m.groups() if g is not None))
    return aus


def polar(s):
    s = re.sub(r'\\+', r'\\', html.unescape(s))
    s = re.sub(r'\\,\\text\{[^}]*\}', '', s).replace('\\,', ' ').replace('\\ ', ' ')
    aus = [(zahl(m.group(1)), zahl(m.group(2))) for m in re.finditer(r'\(\s*(%s)\s*;\s*(%s)\s*(?:\^\\circ|°)\s*\)' % (Z, Z), s)]
    rs = [zahl(m.group(1)) for m in re.finditer(r'\br\s*=\s*(%s)' % Z, s)]
    ps = [zahl(m.group(1)) for m in re.finditer(r'(?:\\varphi|φ)\s*=\s*(%s)\s*(?:\^\\circ|°)' % Z, s)]
    # ausgeschrieben: 5 · cos 35°
    aus += [(zahl(m.group(1)), zahl(m.group(2))) for m in re.finditer(r'(%s)\s*\\cdot\s*\\cos\s*(%s)\s*(?:\^\\circ|°)' % (Z, Z), s)]
    return aus + [(r, p) for r in rs for p in ps]


def tk(t):
    return ','.join(tz(x) for x in t)


def schluessel(ts, einzeln=True):
    ts = list(dict.fromkeys(ts))[:40]
    k = []
    if einzeln:
        for t in ts:
            k.append('E:' + tk(t))
            k.append('B:' + ','.join(tz(x) for x in sorted(abs(x) for x in t)))
    for i, t in enumerate(ts):
        for u in ts[i + 1:]:
            if len(t) == len(u):
                k.append('P:' + '|'.join(sorted([tk(t), tk(u)])))
    return k


def texte(o):
    """Alle Zeichenketten unterhalb eines JSON-Elements."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from texte(v)
    elif isinstance(o, list):
        for v in o:
            yield from texte(v)


def pfeile(o):
    """Pfeile im Bild eines Clips: Fuss, Spitze und der Vektor Spitze minus Fuss; dazu Punkte und Klickziele."""
    if isinstance(o, dict):
        if o.get('pfeil') and 'von' in o and 'bis' in o and not o.get('_name'):      # _name: Pfeilchen über einem Vektornamen
            a, b = o['von'], o['bis']
            yield tuple(a)
            yield tuple(b)
            yield tuple(round(q - p, 6) for p, q in zip(a, b))
        if '_vektor' in o:
            for t in o['_vektor']:
                yield tuple(t)
        if 'x' in o and 'y' in o and isinstance(o['x'], (int, float)) and isinstance(o['y'], (int, float)) and 'typ' not in o:
            yield (o['x'], o['y'])
        if isinstance(o.get('ziel'), list) and len(o['ziel']) == 2 and all(isinstance(q, (int, float)) for q in o['ziel']):
            yield tuple(o['ziel'])
        for v in o.values():
            yield from pfeile(v)
    elif isinstance(o, list):
        for v in o:
            yield from pfeile(v)


# Feste Aufgaben, deren Zahlen nirgends ausgeschrieben stehen: Lösungen von Leistenaufgaben (der Text nennt nur das Ziel),
# Ergebnisse, die eine Aufgabe erst liefert, und Angaben, die ein Wort ersetzt («der Vektor aus (a)»).
# Jede Zeile ist EINE Aufgabe: ihre Punkte und Vektoren, dazu Polarformen (r, φ).
ZUSATZ = [
    ('Leiste 1, Aufgabe 2', [(-5, 3), (4, -2), (-1, 1)], []),
    ('Leiste 1, Aufgabe 3', [(-4, -3), (2, 1), (6, 4)], []),
    ('Leiste 2, Aufgabe 1', [(4, 1), (-2, 4), (2, 5)], []),
    ('Simulation 2, Startzustand', [(4, 1), (1, 3), (5, 4)], []),
    ('Leiste 2, Aufgabe 6 (Lösung)', [(-2, 1), (6, -3)], []),
    ('Leiste 2, Aufgabe 2', [(4, 1), (-4, -1)], []),
    ('Leiste 2, Aufgabe 3', [(5, 2), (4, -2), (1, 4)], []),
    ('Leiste 2, Aufgabe 4', [(3, 4), (-2, 4), (5, 0)], []),
    ('Leiste 3', [(3, 4)], []), ('Leiste 3', [(-3, -4)], []), ('Leiste 3', [(6, -8)], []),
    ('Leiste 4', [(0, -5)], [(6, 120), (5, 270), (3, 225)]),
    ('Seite, Festhalten 1 (Beispiel über zwei Zeilen)', [(1, 4), (6, 2), (5, -2)], []),
    ('Seite, Aufgabe 1c', [(1, 1), (2, 3), (3, 4)], []), ('Seite, Aufgabe 1c', [(3, 4), (8, 5)], []),
    ('Seite, Aufgabe 3d', [(10, 24)], []), ('Seite, Aufgabe 3d', [(-10, 24)], []),
    ('Seite, Aufgabe 4c', [(6, -4)], []),
    ('Gesamttest G1', [(-5, 2), (4, -1), (9, -3)], []), ('Gesamttest G1', [(6, 4), (9, -3), (-3, 7)], []),
    ('Gesamttest G1', [(1, -3, 4), (3, -13, 15), (2, -10, 11)], []),
    ('Gesamttest G2', [(-1, 5), (5, 1), (6, -4), (3, -2), (4, 6), (-6, 4)], []), ('Gesamttest G2', [(-1, 5), (3, -15)], []),
    ('Gesamttest G3', [(-7, 24), (7, 24), (0, 48)], []), ('Gesamttest G3', [(3, -10), (-14, 48), (-11, 38)], []),
    ('Gesamttest G4', [(5, 2), (1, -3), (9, 7), (10, 4), (-1, 3)], []),
    ('Gesamttest G5', [(-7, 4)], [(9, 250)]), ('Gesamttest G5', [(-8, -3)], []), ('Gesamttest G5', [(8, 3)], []),
    ('Gesamttest G6', [], [(210, 65), (50, 200)]),
    ('Themenseite, kollinear', [(2, 3), (4, 6)], []),
]


def stuecke():
    """(Herkunft, Tupel, Polarformen, einzeln?) je Stück."""
    for wo, ts, ps in ZUSATZ:
        yield wo + ' (ZUSATZ in sperre.py)', ts, ps, True
    # eigene Seite: Zeile für Zeile
    for i, z in enumerate(open(os.path.join(HIER, 'seite.py'), encoding='utf-8').read().splitlines(), 1):
        yield 'seite.py:%d' % i, tupel(z), polar(z), True
    js = open(os.path.join(HIER, 'seite.js'), encoding='utf-8').read()
    a, b = js.index('var TRIPEL'), js.index('ALLE.forEach(function(box)')
    for i, z in enumerate((js[:a] + js[b:]).splitlines(), 1):
        if 'S(' in z or 'P(' in z or 'auf(' in z or 'stelle(' in z:
            yield 'seite.js:%d' % i, tupel_js(z), polar(z), True
    # Clips: je Szene, mit den Fragen dieser Szene
    for f in sorted(glob.glob(CLIPS)):
        d = json.load(open(f, encoding='utf-8'))
        for sz in d['szenen']:
            fr = [q for q in d.get('fragen', []) if q.get('szene') == sz['name']]
            t = ' ¦ '.join(list(texte(sz.get('elemente', []))) + list(texte(fr)))
            yield '%s / %s' % (os.path.basename(f)[:-5], sz['name']), tupel(t) + list(pfeile(sz.get('elemente', []))) + list(pfeile(fr)), polar(t), True
    # Gesamttest und Bewertungspaket: je Aufgabe
    for name in ('gesamttest.tex', 'bewertungspaket.tex'):
        p = os.path.join(TEX, name)
        if os.path.exists(p):
            t = open(p, encoding='utf-8').read()
            for i, st in enumerate(re.split(r'\\begin\{lpaufgabe\}|\\subsection\*|\\section\*', t)):
                yield '%s, Stück %d' % (name, i), tupel(st), polar(st), True
    # Themenseite: Zeile für Zeile
    for i, z in enumerate(open(THEMENSEITE, encoding='utf-8').read().splitlines(), 1):
        yield 'Themenseite:%d' % i, tupel(z), polar(z), True
    # Vorwissen: nur Paare
    for n in FREMD:
        for p in (os.path.join(WURZEL, 'leitprogramme', n + '.html'),
                  os.path.join(WURZEL, 'downloads', 'leitprogramme', n, 'gesamttest.tex'),
                  os.path.join(WURZEL, 'downloads', 'leitprogramme', n, 'bewertungspaket.tex')):
            if os.path.exists(p):
                for i, z in enumerate(open(p, encoding='utf-8').read().splitlines(), 1):
                    if '\\mid' in z or '|' in z:
                        yield '%s:%d' % (os.path.relpath(p, WURZEL), i), tupel(z), [], False


def herkunft():
    """Schlüssel → erste Herkunft."""
    aus = {}
    for wo, ts, ps, einzeln in stuecke():
        for k in schluessel(ts, einzeln) + ['O:%s:%s' % (tz(r), tz(p)) for r, p in ps]:
            aus.setdefault(k, wo)
    return aus


def fest():
    return sorted(herkunft())


if __name__ == '__main__':
    H = herkunft()
    if '--kurz' not in sys.argv:
        for k in sorted(H):
            print('%-28s %s' % (k, H[k]))
    for art in 'EBPO':
        print(art, sum(1 for k in H if k[0] == art))
    print('zusammen', len(H))
