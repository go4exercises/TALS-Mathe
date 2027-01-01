"""Sperrliste des Leitprogramms Skalarprodukt: jede fest gestellte Aufgabe als Schlüssel.

  python3 scripts/lp/skalarprodukt/sperre.py        zeigt die Schlüssel mit Herkunft

Die Zufallsübungen in seite.js würfeln neu, wenn ihr Wurf einen dieser Schlüssel trifft. Die Liste wird
nicht von Hand geführt: Dieses Modul liest alle Stellen, an denen das Leitprogramm eine Aufgabe fest stellt —
  · den Seiteninhalt (Vortest, Festhalten, Aufgaben; von seite.py als Text übergeben),
  · die Aufgabenleisten der Simulationen (seite.js, Teil vor den Übungen),
  · die Drehbücher clips/s4-3b-lp-*.json (jede Zeichenkette),
  · downloads/leitprogramme/skalarprodukt/gesamttest.tex und bewertungspaket.tex,
  · die Themenseite schwerpunkt/s4-3b-skalarprodukt.html —
und bildet die Schlüssel in derselben Normalform wie seite.js:
  P:v1|v2      zwei Vektoren («x,y» oder «x,y,z»), sortiert; ein Parameter heisst t
  D:p1|p2|p3   drei Punkte der Ebene, sortiert
  G:m:n:w      zwei Beträge (m ≤ n) und der Zwischenwinkel
  W:F:s:w      Kraft, Weg, Winkel
  Q:a,b,c      Kantenlängen eines Quaders, sortiert
Bewusst grosszügig: Gesperrt wird jedes Vektorpaar, das im Quelltext näher als NAH Zeichen beisammensteht,
auch wenn es dort keine Aufgabe bildet. Zu viel sperren schadet nicht (die Würfelräume sind gross, siehe
pruef-eigen.mjs), zu wenig schon.
Nicht aus dem Text lesbar sind die Quader: die der Simulation (Regler) und die festen Quader des Leitprogramms
Raumgeometrie: Grundlagen. Sie stehen unten in QUADER, je mit Herkunft; bei den eigenen prüft fest(), dass die
Quelle sie wirklich nennt.
"""
import glob
import itertools
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
NAH = 520          # Zeichen: so nah beisammen gelten zwei Vektoren als «in derselben Aufgabe»
NAH_PUNKTE = 330

ZAHL = r'-?\d+'
RE_PM = re.compile(r'\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}', re.S)
RE_BINOM = re.compile(r'\\[dt]?binom\{\s*(' + ZAHL + r'|[a-z])\s*\}\{\s*(' + ZAHL + r'|[a-z])\s*\}')
RE_PUNKT = re.compile(r'([A-Z])\s*\(\s*(' + ZAHL + r')\s*(?:\\mid|\|)\s*(' + ZAHL + r')\s*\)')
RE_PUNKT3 = re.compile(r'([A-Z])\s*\(\s*(' + ZAHL + r')\s*(?:\\mid|\|)\s*(' + ZAHL + r')\s*(?:\\mid|\|)\s*(' + ZAHL + r')\s*\)')
RE_BA = re.compile(r'\|\\vec\{? ?a\}?\| = (\d+)')
RE_BB = re.compile(r'\|\\vec\{? ?b\}?\| = (\d+)')
RE_GRAD = re.compile(r'(\d+)\s*(?:\^\{?\\circ|°)')
EINH = r'\s*(?:\\\)|\\[,;]|~|&nbsp;)?\s*(?:\\(?:text|mathrm)\{\s*%s\s*\}|%s\b)'       # «50\,\text{N}» und «50\) N»
RE_N = re.compile(r'(\d+)' + EINH % ('N', 'N'))
RE_M = re.compile(r'(\d+)' + EINH % ('m', 'm'))

# Quader, die nicht als Koordinaten im Text stehen. (Kanten, Herkunft, Suchtext in der Quelle oder None)
QUADER = [
    ((4, 3, 1), 'Simulation sim6, Höhe 1', None), ((4, 3, 2), 'Simulation sim6, Höhe 2; Festhalten Kapitel 5', None),
    ((4, 3, 5), 'Simulation sim6, Höhe 5', None), ((4, 3, 6), 'Simulation sim6, Höhe 6', None),
    # Leitprogramm Raumgeometrie: Grundlagen (SP 4.1) — dessen feste Quader, damit hier keiner wiederkommt
    ((6, 4, 3), 'raumgeometrie-grundlagen', None), ((5, 4, 3), 'raumgeometrie-grundlagen', None),
    ((7, 5, 4), 'raumgeometrie-grundlagen', None), ((8, 6, 7), 'raumgeometrie-grundlagen', None),
    ((8, 5, 4), 'raumgeometrie-grundlagen', None), ((7, 2, 4), 'raumgeometrie-grundlagen', None),
    ((6, 3, 2), 'raumgeometrie-grundlagen', None),
]

# Vektorpaare, die nirgends als zwei Spalten nebeneinander im Text stehen: Zielstellungen der Aufgabenleisten,
# Pfeile der Clipbilder (dort als Koordinaten der Figuren), Paare, die erst die Lösung bildet (eingesetzter Parameter,
# a · a). Von pruef-eigen.mjs aufgedeckt (27.12.2026): Dessen zweite, von Hand geführte Aufstellung fand sie gewürfelt.
PAARE = [
    ('3,1', '1,5', 'Seite 1d'), ('3,1', '3,-1', 'Seite 1d, Kontrollclip Komponenten'), ('4,3', '4,-2', 'Seite 1e, t eingesetzt'),
    ('3,4', '3,4', 'Leiste 1'), ('6,4', '6,-9', 'Seite 2c, t eingesetzt'), ('2,-1,-1', '3,2,4', 'Seite 2c, t eingesetzt'),
    ('4,2', '-4,-2', 'Leiste 2'), ('3,0', '4,4', 'Leiste 2'), ('3,0', '2,2', 'Leiste 2'), ('4,-1', '3,6', 'Leiste 3'), ('4,-1', '1,2', 'Leiste 3'), ('6,2', '1,5', 'Leiste 3'), ('4,0', '2,5', 'Leiste 2'),
    ('3,6', '-2,1', 'Leiste 2'), ('3,6', '2,-1', 'Leiste 2'),
    ('3,1', '2,4', 'Leiste 3'), ('2,2', '-3,0', 'Leiste 3'), ('3,2', '4,-1', 'Leiste 1'), ('3,1', '-3,-1', 'Leiste 1'),
    ('2,3', '6,0', 'Leiste 1'), ('2,3', '3,2', 'Leiste 1'), ('2,3', '0,4', 'Leiste 1'),
    ('3,1', '4,3', 'Kontrollclip Komponenten'), ('3,1', '1,2', 'Kontrollclip Komponenten'), ('3,1', '-1,3', 'Kontrollclip Komponenten'),
    ('3,1', '-3,1', 'Kontrollclip Schatten'), ('3,1', '2,3', 'Kontrollclip Schatten'), ('3,1', '1,-2', 'Kontrollclip Schatten'),
    ('6,0', '-2,3', 'Kontrollclip Schatten'), ('3,0', '-2,2', 'Kontrollclip Winkel'), ('3,0', '0,3', 'Kontrollclip Winkel'),
    ('3,0', '-3,0', 'Kontrollclip Winkel'), ('3,0', '2,2', 'Kontrollclip Winkel'), ('1,3', '6,-2', 'Kontrollclip Winkel'),
    ('4,2', '-3,1', 'Clip Projektion'), ('4,2', '1,3', 'Clip Projektion'), ('6,3', '2,6', 'Kontrollclip Projektion'),
    ('4,0', '2,2', 'Kontrollclip Figuren'), ('4,1', '4,1', 'Clip Komponenten'),
    ('3,-4', '3,-4', 'Gesamttest G1'), ('3,-4', '-8,4', 'Gesamttest G1'), ('1,-3,2', '4,2,1', 'Gesamttest G2, t eingesetzt'),
    ('5,0', '-2,4', 'Gesamttest G2'), ('2,-1', '2,4', 'Gesamttest G3'), ('2,-1', '-6,3', 'Gesamttest G3'), ('2,4,-4', '4,3,5', 'Seite 2c, t eingesetzt'), ('6,1', '2,5', 'Gesamttest G5'), ('-6,-1', '2,5', 'Gesamttest G5'), ('4,8,1', '0,8,0', 'Gesamttest G6'), ('0,-8,0', '4,0,1', 'Gesamttest G6'),
]
# Geometrische Aufgaben der Leiste 4 (Beträge und Winkel stehen dort als Zielwerte, nicht als Text)
ARBEIT = [((4, 5, 120), 'Leiste 4'), ((5, 3, 180), 'Leiste 4'), ((5, 4, 60), 'Leiste 4'), ((6, 5, 60), 'Leiste 4'), ((5, 4, 180), 'Leiste 4'), ((6, 5, 90), 'Leiste 4'), ((40, 12, 60), 'Gesamttest G3')]


def _komp(s):
    s = s.strip()
    if re.fullmatch(ZAHL, s):
        return str(int(s))
    if re.fullmatch(r'[a-z]', s):
        return 't'
    return None


def vektoren(text):
    """[(Ort, 'x,y' oder 'x,y,z')] — alle Spalten mit ganzen Zahlen (höchstens ein Parameter)."""
    aus = []
    for m in RE_PM.finditer(text):
        k = [_komp(x) for x in re.split(r'\\\\', m.group(1))]
        if len(k) in (2, 3) and None not in k and k.count('t') <= 1:
            aus.append((m.start(), ','.join(k)))
    for m in RE_BINOM.finditer(text):
        k = [_komp(m.group(1)), _komp(m.group(2))]
        if None not in k and k.count('t') <= 1:
            aus.append((m.start(), ','.join(k)))
    return sorted(aus)


def schluessel(text):
    """Alle Schlüssel eines Quelltexts (Menge)."""
    aus = set()
    v = vektoren(text)
    for i, (oi, vi) in enumerate(v):
        for oj, vj in v[i + 1:]:
            if oj - oi > NAH:
                break
            if vi.count(',') == vj.count(','):
                aus.add('P:' + '|'.join(sorted([vi, vj])))
    p = [(m.start(), m.group(1), '%d,%d' % (int(m.group(2)), int(m.group(3)))) for m in RE_PUNKT.finditer(text)]
    for i, (oi, _, _) in enumerate(p):
        nah = [q for q in p[i:] if q[0] - oi <= NAH_PUNKTE]
        for tr in itertools.combinations(nah, 3):
            if len({t[1] for t in tr}) == 3 and len({t[2] for t in tr}) == 3:
                aus.add('D:' + '|'.join(sorted(t[2] for t in tr)))
    for ma in RE_BA.finditer(text):
        for mb in RE_BB.finditer(text):
            if abs(mb.start() - ma.start()) <= 200:
                m_, n_ = sorted([int(ma.group(1)), int(mb.group(1))])
                for g in RE_GRAD.finditer(text):
                    if -200 <= g.start() - ma.start() <= NAH:
                        aus.add('G:%d:%d:%d' % (m_, n_, int(g.group(1))))
    for mn in RE_N.finditer(text):
        for mm in RE_M.finditer(text):
            if abs(mm.start() - mn.start()) <= 260:
                for g in RE_GRAD.finditer(text):
                    if abs(g.start() - mn.start()) <= NAH:
                        aus.add('W:%d:%d:%d' % (int(mn.group(1)), int(mm.group(1)), int(g.group(1))))
    # Quader und andere Körper aus Raumpunkten: grösste Koordinaten der Punkte, die beisammenstehen
    p3 = [(m.start(), [abs(int(m.group(i))) for i in (2, 3, 4)]) for m in RE_PUNKT3.finditer(text)]
    for i, (oi, _) in enumerate(p3):
        nah = [q[1] for q in p3[i:] if q[0] - oi <= 2 * NAH]
        if len(nah) >= 3:
            k = sorted(max(q[j] for q in nah) for j in range(3))
            if k[0] > 0:
                aus.add('Q:%d,%d,%d' % tuple(k))
    return aus


def _js_leisten():
    t = open(SP + 'seite.js', encoding='utf-8').read()
    t = t[:t.index('var FEST = [')]
    return t.replace('\\\\', '\\')


def _json_texte(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for w in o.values():
            yield from _json_texte(w)
    elif isinstance(o, list):
        for w in o:
            yield from _json_texte(w)


def quellen(body=None):
    """[(Herkunft, Text)]"""
    q = []
    if body is None and os.path.exists(R + 'leitprogramme/skalarprodukt.html'):
        s = open(R + 'leitprogramme/skalarprodukt.html', encoding='utf-8').read()
        body = s[s.index('<body>'):s.index('<script>\n  window.MathJax')]
    if body:
        q.append(('Seite', body))
    q.append(('Leisten', _js_leisten()))
    for p in sorted(glob.glob(R + 'clips/s4-3b-lp-*.json')):
        d = json.load(open(p, encoding='utf-8'))
        for i, sz in enumerate(d.get('szenen', [])):
            q.append(('Clip ' + os.path.basename(p)[9:-5] + ' Szene %d' % (i + 1), '  '.join(_json_texte(sz))))
    for n in ('gesamttest.tex', 'bewertungspaket.tex'):
        p = R + 'downloads/leitprogramme/skalarprodukt/' + n
        if os.path.exists(p):
            # Die Quellen schreiben Spalten mit dem Makro \vk{…}; hier wieder als pmatrix, damit vektoren() sie liest.
            q.append((n, re.sub(r'\\vk\{([^{}]*)\}', r'\\begin{pmatrix}\1\\end{pmatrix}', open(p, encoding='utf-8').read())))
    q.append(('Themenseite', open(R + 'schwerpunkt/s4-3b-skalarprodukt.html', encoding='utf-8').read()))
    return q


def mit_herkunft(body=None):
    """{Schlüssel: [Herkunft, …]}"""
    aus = {}
    for name, text in quellen(body):
        for k in schluessel(text):
            aus.setdefault(k, []).append(name)
    for v1, v2, woher in PAARE:
        aus.setdefault('P:' + '|'.join(sorted([v1, v2])), []).append(woher)
    for (kraft, weg, wi), woher in ARBEIT:
        aus.setdefault('W:%d:%d:%d' % (kraft, weg, wi), []).append(woher)
        aus.setdefault('G:%d:%d:%d' % (min(kraft, weg), max(kraft, weg), wi), []).append(woher)
    for kanten, woher, _ in QUADER:
        aus.setdefault('Q:%d,%d,%d' % tuple(sorted(kanten)), []).append(woher)
    return aus


def fest(body=None):
    """Sortierte Liste der gesperrten Schlüssel — von seite.py in seite.js eingesetzt."""
    return sorted(mit_herkunft(body))


if __name__ == '__main__':
    h = mit_herkunft()
    for k in sorted(h):
        print('%-34s %s' % (k, ', '.join(sorted(set(h[k])))))
    n = {}
    for k in h:
        n[k[0]] = n.get(k[0], 0) + 1
    print(len(h), 'Schlüssel:', ', '.join('%s %d' % kv for kv in sorted(n.items())))
