#!/usr/bin/env python3
"""Liest die festen Aufgaben aus den Texten und gleicht sie mit der Sperrliste fest.json ab (HOWTO §15, Sperrliste).

    node scripts/lp/pyramiden-kegel-stuempfe/pruefe_sperre.mjs --dump <wuerfe.json>      # braucht den Server auf 8961
    python3 scripts/lp/pyramiden-kegel-stuempfe/pruefe_fest.py <wuerfe.json>                # prüft
    python3 scripts/lp/pyramiden-kegel-stuempfe/pruefe_fest.py <wuerfe.json> --nachtragen   # trägt Fehlendes in fest.json ein

Verfahren wie im Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/pruefe_fest.py): Ein Körper steht im
Text in Worten; sicher lesen lässt sich seine **Zahlengruppe**.

  - wuerfe.json enthält jede Aufgabe, die eine Zufallsübung überhaupt stellen kann (2 000 000 Würfe je Typ ohne
    Sperrliste), mit ihrem Schlüssel und den Zahlen ihres Aufgabentexts.
  - Die festen Texte werden in Einheiten zerlegt: eine Aufgabe samt Lösung, ein Beispiel, eine Leistenaufgabe, eine
    Clipszene samt Frage, eine Aufgabe des Gesamttests, ein Absatz der Themenseite.
  - Eine würfelbare Aufgabe **trifft** eine Einheit, wenn die Einheit vom selben Körper handelt (Stichwort) und alle
    Zahlen der Aufgabe — oder alle Masse ihres Schlüssels — in ihr nahe beieinander stehen (Fenster von FENSTER
    Zeichen). Jeder solche Schlüssel muss in fest.json stehen.

Das sperrt eher zu viel als zu wenig — gewollt: Niemand soll in der Übung die Zahlen einer festen Aufgabe
wiederfinden. Wie viel je Typ übrig bleibt, prüft pruefe_sperre.mjs (mindestens 12 verschiedene Aufgaben).

wuerfe.json ist seit dem 27.12.2026 fest: pruefe_sperre.mjs --dump würfelt mit festem Zufall und hält jede
Textvariante eines Schlüssels fest; zwei Auszüge derselben Seite sind gleich, und der Prüfer gibt mit jedem dasselbe Urteil.

Quellen: die eigene Seite (Aufgaben, Beispiele, Leisten), die eigenen Clips, der eigene Gesamttest; die Themenseite
4.2b mit ihren Clips und Druckseiten; die Leitprogramme des Vorwissens (Prismen und Zylinder, Raumgeometrie,
Ähnlichkeit, Kreis und Kreisteile, trigonometrische Berechnungen) mit Clips und Gesamttest."""
import glob
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
FENSTER = 110
FENSTER_PAAR = 60
PYR = ('pyramide', 'dach', 'zelt')
KEG = ('kegel', 'trichter', 'tüte', 'spitzhut')
OHNE_STUMPF = ('pyr', 'rpyr', 'pyrG', 'kegel', 'kegelV', 'sek')    # die Masse eines Stumpfs (R, r, h) sind kein Kegel und keine Pyramide
ART = {
    'pyr': PYR, 'rpyr': PYR, 'pyrG': PYR + ('grundfläche',),
    'kegel': KEG, 'kegelV': KEG, 'sek': KEG + ('sektor',),
    'aehn': ('ähnlich', 'massstab', 'faktor k', 'k = ', 'vergrössert', 'verkleinert'),
    'koepf': ('spitze', 'geköpft', 'abgeschnitten', 'schnitt', 'unter der'),
    'kV': ('ähnlich',),
    'kst': ('stumpf', 'eimer', 'becher', 'kübel', 'topf'), 'pst': ('stumpf',),
}


def klar(s):
    """Text ohne Auszeichnung, klein geschrieben; Tausender zusammengezogen, Hochzahlen der Einheiten weg."""
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    s = s.replace('\\\\', '\\')
    s = re.sub(r'(?<=\d)(?:\\,|\u2009|\u202f|\')(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'\\t?frac\{1\}\{[23]\}', ' ', s)                 # ½ und ⅓ der Formeln sind keine Masse
    s = re.sub(r'\\text\{([^}]*)\}', r'\1', s)
    s = s.replace('\\ ', ' ').replace('³', '^3').replace('²', '^2')
    return re.sub(r'\s+', ' ', s)


def zahlen(s):
    """Liste (Stelle, Wert) aller Zahlen des Texts, ohne die Hochzahlen."""
    s = re.sub(r'\^\{?\\?[A-Za-z0-9]+\}?', lambda m: ' ' * len(m.group(0)), s)
    return [(m.start(), round(float(m.group(0)), 6)) for m in re.finditer(r'(?<![\w.])\d+(?:\.\d+)?', s)]


def beisammen(satz, E):
    """Stehen alle Zahlen des Satzes (ein Tupel in der Reihenfolge der Aufgabe) als Masse beisammen?
    Drei und mehr Zahlen: alle in einem Fenster von FENSTER Zeichen, Reihenfolge gleichgültig.
    Zwei Zahlen: unmittelbar nacheinander (keine andere Zahl dazwischen), in dieser Reihenfolge, höchstens
    FENSTER_PAAR Zeichen auseinander — sonst träfe jedes Zahlenpaar einer Rechnung («9 + 16», «r = 6, r = 3») und
    dazu jede Vertauschung, und die Hälfte aller Kegel wäre gesperrt."""
    menge = set(satz)
    if not menge <= E['menge']:
        return False
    if len(satz) == 2:
        z = E['zahlen']
        return any(z[i][1] == satz[0] and z[i + 1][1] == satz[1] and z[i + 1][0] - z[i][0] <= FENSTER_PAAR for i in range(len(z) - 1))
    vork = [(p, z) for p, z in E['zahlen'] if z in menge]
    for i, (p0, _) in enumerate(vork):
        if {z for p, z in vork[i:] if p - p0 <= FENSTER} == menge:
            return True
    return False


def masse(s):
    """(Wert, Einheit) aller Volumenangaben: 2.5 dm3, 35 L, 0.3 m3 …"""
    s = re.sub(r'\b(mm|cm|dm|m)\s?\^\{?3\}?', r'\g<1>3', s)
    s = re.sub(r'\b(Liter|Litern|l|L)\b', 'L', s)
    return {(round(float(w), 6), e) for w, e in re.findall(r'(?<![\w.])(\d+(?:\.\d+)?)\s?(mm3|cm3|dm3|m3|L)\b', s)}


EINHEITEN = []


def einheit(quelle, roh):
    t = klar(roh)
    z = zahlen(t)
    if z or 'eck' in t.lower():
        EINHEITEN.append({'quelle': quelle, 'roh': t, 'text': t.lower(), 'zahlen': z, 'menge': {w for _, w in z}, 'masse': masse(t)})


def aus_html(pfad, name, js=True):
    t = open(pfad).read()
    skripte = re.findall(r'<script\b[^>]*>(.*?)</script>', t, flags=re.S)
    koerper = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S)
    # Aufgaben: nur die Aufgabenstellung (die Lösung rechnet mit Zwischenwerten, die keine Masse sind), dann die Absätze
    for m in re.finditer(r'<li>\s*<div class="frage">(.*?)</div>.*?</li>', koerper, flags=re.S):
        nr = re.search(r'class="nr">([^<]*)<', m.group(0))
        einheit('%s, Aufgabe %s' % (name, nr.group(1) if nr else '?'), re.sub(r'<span class="(nr|pkt)">[^<]*</span>', ' ', m.group(1)))
    rest = re.sub(r'<li>\s*<div class="frage">.*?</li>', ' ', koerper, flags=re.S)
    for st in re.split(r'</?(?:p|li|ul|ol|div|td|th|tr|table|h[1-6]|section|details|summary|figure|figcaption|br|label|option)\b[^>]*>', rest):
        if st.strip():
            einheit(name, st)
    if js:
        for sk in skripte:
            for m in re.finditer(r"text: '((?:[^'\\]|\\.)*)'(?:,\s*aufl: '((?:[^'\\]|\\.)*)')?", sk):
                einheit(name + ', Leistenaufgabe', m.group(1) + ' ' + (m.group(2) or ''))


def aus_clip(pfad, name):
    d = json.load(open(pfad))

    def texte(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('text', 'sprecher', 'optionen', 'rueck', 'richtig_text', 'falsch_text'):
                    yield from ([v] if isinstance(v, str) else texte(v) if not isinstance(v, list) else [x for x in v if isinstance(x, str)])
                elif isinstance(v, (dict, list)):
                    yield from texte(v)
            if all(isinstance(v, str) for v in o.values()):
                yield from o.values()
        elif isinstance(o, list):
            for x in o:
                yield from texte(x)
    for q in d['szenen']:
        st = list(texte(q)) + [s for F in d.get('fragen', []) if F.get('szene') == q['name'] for s in texte(F)]
        einheit('%s «%s», Szene «%s»' % (name, d['dateiname'], q['name']), ' | '.join(st).replace('|', ' '))


def aus_tex(pfad, name):
    t = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', ' ', open(pfad).read(), flags=re.S)   # Koordinaten sind keine Masse
    for k, st in enumerate(re.split(r'\\begin\{lpaufgabe\}', t)[1:]):
        einheit('%s G%d' % (name, k + 1), st.split(r'\end{lpaufgabe}')[0])


def quellen():
    aus_html(R + 'leitprogramme/pyramiden-kegel-stuempfe.html', 'Seite')
    for p in sorted(glob.glob(R + 'clips/s4-2b-lp-*.json')):
        aus_clip(p, 'Clip')
    aus_tex(R + 'downloads/leitprogramme/pyramiden-kegel-stuempfe/gesamttest.tex', 'Gesamttest')
    aus_html(R + 'schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html', 'Themenseite', js=False)
    for p in sorted(glob.glob(R + 'clips/s4-2b-*.json')):
        if '-lp-' not in p:
            aus_clip(p, 'Themenseite, Clip')
    for p in sorted(glob.glob(R + 'downloads/schwerpunkt/s4-2b-pyramiden-kegel-stuempfe/*.html')):
        aus_html(p, 'Themenseite, ' + os.path.basename(p), js=False)
    for lp, praefix, titel in (('prismen-zylinder', 's4-2a-lp-', 'Prismen und Zylinder'), ('raumgeometrie-grundlagen', 's4-1-lp-', 'Raumgeometrie'),
                               ('aehnlichkeit', 'g5-2d-lp-', 'Ähnlichkeit'), ('kreis-kreisteile', 'g5-2c-lp-', 'Kreis und Kreisteile'),
                               ('trigonometrische-berechnungen', 'g5-3-lp-', 'Trigonometrische Berechnungen')):
        if os.path.exists(R + 'leitprogramme/' + lp + '.html'):
            aus_html(R + 'leitprogramme/' + lp + '.html', 'Leitprogramm ' + titel)
            for p in sorted(glob.glob(R + 'clips/' + praefix + '*.json')):
                aus_clip(p, 'Leitprogramm ' + titel + ', Clip')
            p = R + 'downloads/leitprogramme/' + lp + '/gesamttest.tex'
            if os.path.exists(p):
                aus_tex(p, 'Leitprogramm ' + titel + ', Gesamttest')


# ---------------- feste Körper, ausdrücklich (Behebung 27.12.2026, Prüfbefund Seite M1)
# Das Zahlengruppen-Verfahren oben findet nur, was im Text als würfelbare Zahlengruppe neben einem Stichwort steht.
# Es verfehlt «Beispiel: a = 16 cm, h = 15 cm» ohne das Wort Pyramide, die Zielkörper der Leistenaufgaben (sie stehen
# als Reglerstellung im Skript), Körper, die nur im Bild eines Clips beschriftet sind, und denselben Körper in einer
# anderen Übung (Pyramide a, h ↔ Grundfläche a², h; Kegel r, h ↔ Radius und Mantellinie). Darum zusätzlich:
#   1. KOERPER — von Hand: jeder feste Körper, der nicht als «a = …, h = …» im Text steht. Wer eine Leistenaufgabe,
#      eine Clipszene oder den Gesamttest ändert, führt die Tabelle nach.
#   2. zuweisungen() — liest aus jeder Einheit der eigenen Seite, der eigenen Clips, des Gesamttests und der Themenseite
#      die Zuweisungen «a = 16», «h = 15», «r = 7», «m = 25», «R = 8» … und bildet daraus die Körper.
#   3. ableiten() — nennt zu jedem Körper die Schlüssel aller Übungen, die ihn stellen können.
# Jeder so gefundene Schlüssel muss in fest.json stehen (Fundort «Körper: …»); viele liegen ausserhalb der Wertebereiche
# der Übungen und fallen nie — sie stehen vorsorglich da.
KOERPER = [
    # (Art, Masse, Fundort) — pyr: a, h · pyrG: G, h · kegel: r, h · sek: r, m · kst: R, r, h · pst: a1, a2, h · sonst der Schlüssel selbst
    ('pyr', (5, 6), 'Sim 1 Aufgabe 2, Sim 2 Aufgabe 4'), ('pyr', (8, 7), 'Sim 1 Aufgabe 3'), ('pyr', (9, 6), 'Sim 1 Aufgabe 4'),
    ('pyr', (3, 2), 'Sim 1 Aufgabe 5'), ('pyr', (3, 9), 'Sim 2 Aufgabe 6'), ('kegel', (3, 7), 'Sim 2 Aufgabe 5'),
    ('kegel', (4, 7), 'Sim 3 Aufgabe 2'), ('kegel', (6, 4.5), 'Sim 3 Aufgabe 3'), ('kegel', (5, 5), 'Sim 3 Aufgabe 4'),
    ('kegel', (4, 3), 'Sim 3 Aufgabe 5'), ('kegel', (2, 1.5), 'Sim 3 Aufgabe 6'),
    ('kst', (6, 4, 4), 'Sim 5 Aufgabe 2'), ('kst', (5, 2, 4), 'Sim 5 Aufgabe 3'), ('kst', (4, 2, 7), 'Sim 5 Aufgabe 4'), ('kst', (6, 3, 5), 'Sim 5 Aufgabe 5'),
    ('kst', (4.5, 1.5, 4), 'Sim 5 Startstellung'),
    ('pyr', (16, 15), 'Festhalten Kapitel 1'), ('kegel', (7, 24), 'Festhalten Kapitel 3'), ('sek', (7, 25), 'Festhalten Kapitel 3'),
    ('kst', (8, 2, 9), 'Festhalten Kapitel 5'), ('pst', (10, 4, 9), 'Festhalten Kapitel 5'),
    ('kst', (8, 5, 6), 'Aufgabe 5a'), ('pst', (20, 4, 15), 'Aufgabe 5b'), ('kst', (15, 10, 24), 'Aufgaben Kapitel 5'), ('pst', (10, 5, 6), 'Aufgaben Kapitel 5'),
    ('pyr', (6, 4), 'Clip pyramide, Clip drittel'), ('pyr', (6, 6), 'Clip drittel (Pyramide im Würfel)'), ('kegel', (3, 4), 'Clip drittel, Clip kegel'),
    ('kegel', (6, 12), 'Clip aehnlichkeit'), ('kegel', (3, 6), 'Clip aehnlichkeit (Spitze)'), ('kV:10,640', (), 'Clip aehnlichkeit'),
    ('kst', (5, 3, 6), 'Clip stumpf'), ('pst', (8, 4, 6), 'Clip stumpf'),
    ('pyr', (10, 12), 'Kontrollfrage Pyramide 1'), ('pyr', (8, 2), 'Kontrollfrage Pyramide 2'), ('pyr', (16, 6), 'Kontrollfrage Pyramide 3'),
    ('pyrG', (30, 7), 'Kontrollfrage Drittel 1'), ('pyrG', (24, 8), 'Kontrollfrage Drittel 3'), ('kegel', (5, 12), 'Kontrollfragen Drittel 5, Kegel 1'),
    ('sek', (2, 8), 'Kontrollfrage Kegel 2'), ('sek', (4, 12), 'Kontrollfrage Kegel 3'), ('sek', (8, 17), 'Kontrollfrage Kegel 4'), ('sek', (6, 12), 'Kontrollfrage Kegel 5'),
    ('koepf:10,4,250', (), 'Kontrollfrage Ähnlichkeit 3'), ('kV:2,54', (), 'Kontrollfrage Ähnlichkeit 4'),
    ('kst', (6, 2, 8), 'Kontrollfragen Stumpf 1 und 5'), ('kst', (7, 4, 4), 'Kontrollfrage Stumpf 2'), ('pst', (6, 3, 5), 'Kontrollfrage Stumpf 3'), ('kst', (8, 2, 8), 'Kontrollfrage Stumpf 5'),
    ('kegel', (6, 2), 'Themenseite, Clip kegel-labor'), ('kegel', (1.5, 7), 'Themenseite, Clip kegel-labor'), ('kegel', (4, 4), 'Themenseite, Clip kegel-labor'),
    ('kegel', (3, 10), 'Themenseite, Clip pyramide-kegel'),
    ('pyr', (18, 40), 'Gesamttest G1'), ('pyr', (12, 12), 'Gesamttest G2'), ('sek', (10, 15), 'Gesamttest G3'), ('kV:40,135', (), 'Gesamttest G4'),
    ('kst', (9, 6, 5), 'Gesamttest G5'), ('pst', (30, 20, 12), 'Gesamttest G6'),
]


def fz(x):
    """Zahl in der Schreibweise der Schlüssel (JavaScript): 4, 4.5"""
    x = round(float(x), 6)
    return str(int(x)) if x == int(x) else repr(x)


def glatt(x, teil=2):
    """x, wenn es ein Vielfaches von 1/teil ist (so nennen die Übungen ihre Masse), sonst None"""
    return round(x * teil) / teil if abs(x * teil - round(x * teil)) < 1e-9 else None


def ableiten(art, m):
    """Die Schlüssel aller Übungen, die den Körper stellen können."""
    aus = []
    if art == 'pyr':
        a, h = m
        aus += ['pyr:%s,%s' % (fz(a), fz(h)), 'pyrG:%s,%s' % (fz(a * a), fz(h))]
    elif art == 'pyrG':
        G, h = m
        aus.append('pyrG:%s,%s' % (fz(G), fz(h)))
        a = glatt(G ** 0.5, 1)
        if a:
            aus.append('pyr:%s,%s' % (fz(a), fz(h)))
    elif art == 'kegel':
        r, h = m
        aus.append('kegel:%s,%s' % (fz(r), fz(h)))
        mm = glatt((r * r + h * h) ** 0.5)
        if mm:
            aus.append('sek:%s,%s' % (fz(r), fz(mm)))
    elif art == 'sek':
        r, mm = m
        aus.append('sek:%s,%s' % (fz(r), fz(mm)))
        if mm > r:
            h = glatt((mm * mm - r * r) ** 0.5)
            if h:
                aus.append('kegel:%s,%s' % (fz(r), fz(h)))
    elif art in ('kst', 'pst'):
        aus.append('%s:%s' % (art, ','.join(fz(x) for x in m)))
    else:
        aus.append(art)
    return aus


ZUW = re.compile(r'(?<![A-Za-z\\])(a_\{?1\}?|a_\{?2\}?|G_\{?1\}?|G_\{?2\}?|h_\{?s\}?|a|h|r|R|m|d|G)\s*(?:=|\\approx|≈)\s*(\d+(?:\.\d+)?)(?![\d.]*\s*(?:\\cdot|·|\+|-|\^|\\pi|π|/))')


def zuweisungen():
    """Körper aus den Zuweisungen der eigenen Texte und der Themenseite: Fundort → Liste (Art, Masse)."""
    import itertools
    aus = []
    for E in EINHEITEN:
        q = E['quelle']
        if not (q.startswith('Seite') or q.startswith('Clip') or q.startswith('Gesamttest') or q.startswith('Themenseite')):
            continue
        v = {}
        for n, z in ZUW.findall(E['roh']):
            v.setdefault(n.replace('{', '').replace('}', ''), set()).add(float(z))
        g = lambda k: sorted(v.get(k, ()))
        gef = []
        for R_, r_, h_ in itertools.product(g('R'), g('r'), g('h')):
            if R_ > r_:
                gef.append(('kst', (R_, r_, h_)))
        for a1, a2, h_ in itertools.product(g('a_1'), g('a_2'), g('h')):
            if a1 > a2:
                gef.append(('pst', (a1, a2, h_)))
        for G1, G2, h_ in itertools.product(g('G_1'), g('G_2'), g('h')):
            a1, a2 = glatt(G1 ** 0.5, 1), glatt(G2 ** 0.5, 1)
            if a1 and a2 and a1 > a2:
                gef.append(('pst', (a1, a2, h_)))
        if not (v.get('R') or v.get('a_1') or v.get('G_1')):       # die Masse eines Stumpfs sind kein Kegel und keine Pyramide
            gef += [('pyr', x) for x in itertools.product(g('a'), g('h'))]
            gef += [('pyrG', x) for x in itertools.product(g('G'), g('h'))]
            gef += [('kegel', x) for x in itertools.product(g('r'), g('h'))]
            gef += [('kegel', (d / 2, h_)) for d, h_ in itertools.product(g('d'), g('h'))]
            gef += [('sek', x) for x in itertools.product(g('r'), g('m')) if x[1] > x[0]]
            for a, hs in itertools.product(g('a'), g('h_s')):
                if hs > a / 2:
                    h_ = glatt((hs * hs - a * a / 4) ** 0.5)
                    if h_:
                        gef.append(('pyr', (a, h_)))
        aus += [(art, m, q) for art, m in gef]
    return aus


def koerper_schluessel():
    aus = {}
    for art, m, wo in KOERPER + zuweisungen():
        for k in ableiten(art, m):
            aus.setdefault(k, 'Körper: ' + wo)
    return aus


def saetze(schl, zs):
    """Die Zahlengruppen (Tupel), an denen eine würfelbare Aufgabe in einem festen Text erkannt wird: die Zahlen
    ihres Aufgabentexts in dessen Reihenfolge und die Masse ihres Schlüssels."""
    art, rest = schl.split(':', 1)
    aus = [tuple(round(z, 6) for z in zs), tuple(round(float(x), 6) for x in rest.split(','))]
    if art == 'kegel':                       # derselbe Kegel, einmal mit dem Radius, einmal mit dem Durchmesser genannt
        r, h = (float(x) for x in rest.split(','))
        aus.append((round(2 * r, 6), round(h, 6)))
    return [s for s in aus if len(set(s)) >= 2]


def trifft(schl, zs, E):
    art = schl.split(':', 1)[0]
    t = E['text']
    if not any(w in t for w in ART[art]) or (art in OHNE_STUMPF and 'stumpf' in t):
        return False
    gruppen = saetze(schl, zs)
    if art == 'kegel' and 'durchmesser' not in t and len(gruppen) > 2:
        gruppen = gruppen[:2]
    return any(beisammen(s, E) for s in gruppen)


def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        sys.exit(__doc__)
    wuerfe = json.load(open(sys.argv[1]))
    fest = json.load(open(HIER + 'fest.json'))
    quellen()
    fehlt, je_art, alle = {}, {}, {}
    wo = {}                                  # Zahl → Einheiten, in denen sie vorkommt (sonst 165 000 Würfe × alle Einheiten)
    for i, E in enumerate(EINHEITEN):
        for z in E['menge']:
            wo.setdefault(z, set()).add(i)
    for typ, schl, zs in wuerfe:
        art = schl.split(':')[0]
        alle[art] = alle.get(art, 0) + 1
        kand = set()
        for s in saetze(schl, zs):
            kand |= set.intersection(*[wo.get(z, set()) for z in set(s)])
        for E in (EINHEITEN[i] for i in sorted(kand)):
            if trifft(schl, zs, E):
                je_art[art] = je_art.get(art, 0) + 1
                if schl not in fest['quellen']:
                    fehlt[schl] = 'maschinell: ' + E['quelle']
                break
    koerper = koerper_schluessel()
    fehlt_k = {k: v for k, v in koerper.items() if k not in fest['quellen']}
    fehlt.update(fehlt_k)
    gewuerfelt = {schl for _, schl, _ in wuerfe}
    print('%d feste Körper-Schlüssel (Tabelle KOERPER und Zuweisungen in den Texten), davon %d würfelbar, %d noch nicht gesperrt.'
          % (len(koerper), len(set(koerper) & gewuerfelt), len(fehlt_k)))
    print('%d Einheiten aus den Texten, %d würfelbare Aufgaben.' % (len(EINHEITEN), len(wuerfe)))
    for art in sorted(alle):
        print('  %-9s %6d würfelbar · %5d treffen eine feste Aufgabe (%4.1f %%)' % (art, alle[art], je_art.get(art, 0), 100 * je_art.get(art, 0) / alle[art]))
    if '--nachtragen' in sys.argv and fehlt:
        fest['quellen'].update(dict(sorted(fehlt.items())))
        fest['sperre'] = sorted(fest['quellen'])
        json.dump(fest, open(HIER + 'fest.json', 'w'), ensure_ascii=False, indent=1)
        print('%d Schlüssel in fest.json nachgetragen — jetzt seite.py und pruefe_sperre.mjs.' % len(fehlt))
        return
    for k in sorted(fehlt)[:40]:
        print('   fehlt:', k, '  ≙ ', fehlt[k])
    if len(fehlt) > 40:
        print('   … und %d weitere' % (len(fehlt) - 40))
    print('FESTE AUFGABEN: %d NICHT GESPERRT' % len(fehlt) if fehlt else
          'FESTE AUFGABEN BESTANDEN (jede würfelbare Aufgabe mit den Zahlen einer festen Aufgabe ist gesperrt; %d Schlüssel)' % len(fest['quellen']))
    sys.exit(1 if fehlt else 0)


if __name__ == '__main__':
    main()
