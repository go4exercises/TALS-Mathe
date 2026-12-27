#!/usr/bin/env python3
"""Prüft die Liste der festen Aufgaben (feste.json) und schreibt daraus die Sperrliste fest.json (HOWTO §15).

    python3 scripts/lp/kugel/pruefe_fest.py                         # Stellen vollständig? fest.json aktuell?
    python3 scripts/lp/kugel/pruefe_fest.py --schreiben             # fest.json aus feste.json neu schreiben, dann seite.py
    node scripts/lp/kugel/pruefe_sperre.mjs --dump <wuerfe.json>    # braucht den Server auf 8962
    python3 scripts/lp/kugel/pruefe_fest.py <wuerfe.json>           # dazu die maschinelle Gegenprobe aus den Texten

Zwei Wege, die sich gegenseitig prüfen (Fassung nach der Prüfung vom 27.12.2026 — vorher gab es nur den zweiten, und
er hatte Lücken und sperrte zugleich Aufgaben, die nirgends fest stehen):

1. **Von Hand, Stelle um Stelle** (feste.json): Jede Stelle, die eine feste Aufgabe tragen kann — Vortest, Festhalten,
   Kapitelaufgabe, Startstellung und Leistenaufgabe jeder Simulation, jede Szene jedes eigenen Clips samt Frage, jede
   Aufgabe des Gesamttests —, hat einen Eintrag mit ihren Schlüsseln (oder eine leere Liste). Dieses Skript zählt die
   Stellen in der gebauten Seite, den Drehbüchern und dem .tex nach: Fehlt eine in feste.json oder steht dort eine,
   die es nicht mehr gibt, ist das ein Fehler. Die Themenseite 4.2c steht ebenfalls von Hand drin.
   fest.json ist genau diese Liste, nicht mehr.
2. **Maschinell aus den Texten** (trifft, unten): wuerfe.json enthält jede Aufgabe, die eine Zufallsübung überhaupt
   stellen kann. Eine würfelbare Aufgabe trifft eine Texteinheit, wenn ihre Masse dort stehen (zwei Masse nahe
   beisammen, ein Mass hinter dem Wort, das es benennt).
   - Treffer in **fremden** Texten (Themenseite mit Clips und Druckseiten, andere Leitprogramme), die nicht in
     feste.json stehen, sind ein Fehler — ausser sie fallen dort unter «frei» (Muster des Schlüssels, Anfang der
     Quelle, Begründung). Ein «frei»-Eintrag ohne Treffer ist ebenfalls ein Fehler: Er wäre veraltet.
   - Treffer in den **eigenen** Texten über die Liste hinaus werden nur genannt: Dort stehen Zwischenwerte und
     Ergebnisse dicht beisammen, und was eine Aufgabe ist, sagt die Liste von Hand.
   - Umgekehrt muss die Maschine die Schlüssel in PFLICHT selbst finden (die zwölf Lücken der Prüfung); welche
     Schlüssel sonst nur von Hand feststehen (Faktoren in Worten, «halber Durchmesser»), nennt die Ausgabe.

Dazu der Wurfraum je Bauart: würfelbar, gesperrt, frei."""
import glob
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
FENSTER = 110
FENSTER_EIGEN = 320   # Leistenaufgabe mit Auflösung: Aufgabe und Zielwert stehen weiter auseinander


ZAHLWORT = [('fünfhundert', '500'), ('dreihundert', '300'), ('tausend', '1000'), ('zwölf', '12'), ('zehn', '10'), ('zwei', '2'), ('drei', '3'), ('vier', '4'),
            ('fünf', '5'), ('sechs', '6'), ('acht', '8')]


def klar(s):
    """Text ohne Auszeichnung, klein geschrieben; Tausender zusammengezogen, Hochzahlen der Einheiten weg."""
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    s = s.replace('\\\\', '\\')
    s = re.sub(r'(?<=\d)(?:\\,|\u2009|\u202f|\')(?=\d{3}(?!\d))', '', s)
    s = s.replace(r'\tfrac{1}{2}', '0.5')                                # k = 1/2
    s = re.sub(r'\\[td]?frac\{\d\}\{\d\}', ' ', s)                       # 4/3, 2/3, 1/3: Faktoren, keine Masse
    s = re.sub(r'\\text\{([^}]*)\}', r'\1', s)
    s = s.replace('\\ ', ' ').replace('³', '^3').replace('²', '^2')
    for wort, zahl in ZAHLWORT:                                           # Sprechertexte der Clips
        s = re.sub(r'\b' + wort + r'\b', zahl, s, flags=re.I)
    return re.sub(r'\s+', ' ', s)


def zahlen(s):
    """Liste (Stelle, Wert) aller Zahlen des Texts, ohne die Hochzahlen."""
    s = re.sub(r'\^\{?\\?[A-Za-z0-9]+\}?', lambda m: ' ' * len(m.group(0)), s)
    return [(m.start(), round(float(m.group(0)), 6)) for m in re.finditer(r'(?<![\w.])\d+(?:\.\d+)?', s)]


def beisammen(satz, E):
    """Stehen alle Zahlen des Satzes in einem Fenster von FENSTER Zeichen?"""
    if not satz <= E['menge']:
        return False
    vork = [(p, z) for p, z in E['zahlen'] if z in satz]
    weit = FENSTER_EIGEN if E['eigen'] else FENSTER
    for i, (p0, _) in enumerate(vork):
        if {z for p, z in vork[i:] if p - p0 <= weit} == satz:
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
        EINHEITEN.append({'quelle': quelle, 'eigen': quelle.startswith(('Seite', 'Clip ', 'Gesamttest')), 'text': t.lower(), 'zahlen': z, 'menge': {w for _, w in z}, 'masse': masse(t)})


def aus_html(pfad, name, js=True):
    t = open(pfad).read()
    skripte = re.findall(r'<script\b[^>]*>(.*?)</script>', t, flags=re.S)
    koerper = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S)
    # Aufgaben: nur die Aufgabenstellung (die Lösung rechnet mit Zwischenwerten, die keine Masse sind), dann die Absätze
    for m in re.finditer(r'<li>\s*<div class="frage">(.*?)</div>.*?</li>', koerper, flags=re.S):
        nr = re.search(r'class="nr">([^<]*)<', m.group(0))
        einheit('%s, Aufgabe %s' % (name, nr.group(1) if nr else '?'), re.sub(r'<span class="(nr|pkt)">[^<]*</span>', ' ', m.group(1)))
        if name == 'Seite':                  # eine gesuchte Dichte steht erst in der Lösung
            einheit('%s, Lösung %s' % (name, nr.group(1) if nr else '?'), m.group(0)[m.group(0).index(m.group(1)) + len(m.group(1)):])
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



KUGEL = ('kugel', 'kuppel', 'ball ', 'ball,', 'ball.', 'bälle')      # nicht «Ballone» (steigende Ballone in einem anderen Leitprogramm)


def quellen():
    aus_html(R + 'leitprogramme/kugel.html', 'Seite')
    for p in sorted(glob.glob(R + 'clips/s4-2c-lp-*.json')):
        aus_clip(p, 'Clip')
    p = R + 'downloads/leitprogramme/kugel/gesamttest.tex'
    if os.path.exists(p):
        aus_tex(p, 'Gesamttest')
    aus_html(R + 'schwerpunkt/s4-2c-kugel.html', 'Themenseite', js=False)
    for p in sorted(glob.glob(R + 'clips/s4-2c-*.json')):
        if '-lp-' not in p:
            aus_clip(p, 'Themenseite, Clip')
    for p in sorted(glob.glob(R + 'downloads/schwerpunkt/s4-2c-kugel/*.html')):
        aus_html(p, 'Themenseite, ' + os.path.basename(p), js=False)
    for p in sorted(glob.glob(R + 'leitprogramme/*.html')):
        n = os.path.basename(p)[:-5]
        if n != 'kugel':
            aus_html(p, 'Leitprogramm ' + n)
            q = R + 'downloads/leitprogramme/' + n + '/gesamttest.tex'
            if os.path.exists(q):
                aus_tex(q, 'Leitprogramm ' + n + ', Gesamttest')
    for p in sorted(glob.glob(R + 'clips/*-lp-*.json')):
        if '/s4-2c-lp-' not in p:
            try:
                aus_clip(p, 'anderes Leitprogramm, Clip')
            except (KeyError, ValueError):
                pass


def nach(E, werte, woerter, weit=48):
    """Steht einer der Werte kurz hinter einem der Wörter (das Wort benennt die Zahl)?"""
    t = E['text']
    return any(z in werte and any(w in t[max(0, p - weit):p] for w in woerter) for p, z in E['zahlen'])


def vor(E, werte, woerter, weit=14):
    """Steht eines der Wörter kurz hinter einem der Werte (Einheit, «-fach»)?"""
    t = E['text']
    return any(z in werte and any(w in t[p:p + len(str(z)) + weit] for w in woerter) for p, z in E['zahlen'])


def f(x):
    return round(float(x), 6)


def radius(E, r):
    return (nach(E, {f(r)}, ('radius', 'r =', 'r=')) or nach(E, {f(2 * r)}, ('durchmesser', 'd =', 'd='))
            or vor(E, {f(r)}, ('zentimeter radius', 'cm radius'), 24))


def paar(E, *saetze):
    return any(beisammen({f(x) for x in s}, E) for s in saetze if len({f(x) for x in s}) >= 2)


def trifft(schl, zs, E):
    art, rest = schl.split(':', 1)
    if ', Lösung ' in E['quelle'] and art != 'dichte':
        return False
    t = E['text']
    hat = lambda *w: any(x in t for x in w)
    kug = E['eigen'] or hat(*KUGEL)          # die eigenen Texte handeln alle von der Kugel
    if art == 'dichte':
        w = f(rest.split(',')[0])
        return vor(E, {w}, ('g/cm', 'kg/dm', 't/m', 'kg/m', 'kg/l'), 22)
    if art == 'aehn':
        typ, k = rest.split(',')
        k = float(k)
        gegeben = {'kO': k, 'kV': k, 'Vk': k ** 3, 'Ok': k ** 2, 'OV': k ** 2}[typ]
        wort = {'kO': ('radius', 'durchmesser', 'k ='), 'kV': ('radius', 'durchmesser', 'k ='), 'Vk': ('volumen', 'schwer', 'masse', 'fasst'),
                'Ok': ('oberfläche', 'fläche'), 'OV': ('oberfläche', 'fläche')}[typ]
        return kug and ((hat(*wort) and vor(E, {f(gegeben)}, ('-fach', 'fach', '-mal', 'mal so', ')-mal'))) or nach(E, {f(k)}, ('k =',), 12))
    if art == 'anz':
        a, b = (float(x) for x in rest.split(','))
        return hat('kugeln', 'kügelchen') and paar(E, (a, b), (2 * a, 2 * b))
    if art == 'masse':
        p = rest.split(',')
        if p[0] == 'stahl':
            return hat('stahl') and radius(E, float(p[1]))
        if p[0] == 'beton':
            d = float(p[1])
            return hat('beton') and nach(E, {f(d), f(d / 100), f(d / 10), f(d / 2), f(d / 200), f(d / 20)}, ('durchmesser', 'radius', 'r =', 'd ='))
        if p[0] == 'wasser':
            d = float(p[1])
            return hat('wasser') and hat(*KUGEL) and nach(E, {f(d), f(d / 2)}, ('durchmesser', 'radius', 'r =', 'd ='))
        r, rho = float(p[1]), float(p[2])
        return hat('dichte') and paar(E, (r, rho), (2 * r, rho))
    if art in ('rV', 'rO'):
        w = float(rest)
        if not kug:
            return False
        if art == 'rO':
            return nach(E, {f(w)}, ('oberfläche', 'o ='))
        return nach(E, {f(w)}, ('volumen', 'v =', 'fass', 'inhalt')) or (w >= 500 and nach(E, {f(w / 1000)}, ('volumen', 'fass', 'inhalt')) and hat(' l ', 'liter'))
    if art in ('kugel', 'halb', 'arch'):
        r = float(rest)
        if art == 'halb' and not hat('halbkugel', 'kuppel'):
            return False
        if art == 'arch' and not hat('zylinder', 'dose'):
            return False
        return kug and radius(E, r)
    a, b = (float(x) for x in rest.split(','))
    if art == 'schnitt':                     # Radius und Abstand der Ebene vom Mittelpunkt; bei Kugelteilen steht statt des Abstands die Höhe r − d
        return kug and hat('schnitt', 'abstand', 'kappe', 'segment', 'höhe') and paar(E, (a, b), (a, a - b))
    if art == 'teil':                        # Radius und Höhe der Kappe; im Schnitt-Wortlaut steht der Abstand r − h
        return kug and hat('schnitt', 'abstand', 'kappe', 'segment', 'sektor', 'tank', 'schale', 'höhe') and paar(E, (a, b), (a, abs(a - b)))
    if art in ('silo', 'tuete'):             # Radius und Höhe des Zylinders oder Kegels
        return hat('halbkugel') and hat('kegel' if art == 'tuete' else 'zylinder', 'silo' if art == 'silo' else 'kegel') and paar(E, (a, b), (2 * a, b))
    if art == 'kapsel':                      # Radius und Länge des Zylinders; im Text auch die ganze Länge h + 2r
        return hat('halbkugel') and hat('beiden', 'zwei', 'kapsel') and paar(E, (a, b), (2 * a, b), (a, b + 2 * a), (2 * a, b + 2 * a))
    if art == 'hohl':                        # Aussenradius und Innenradius; im Text auch die Wandstärke
        return hat('hohl') and paar(E, (a, b), (a, a - b), (2 * a, a - b), (2 * a, 2 * b))
    if art == 'mulde':
        return hat('mulde') and paar(E, (a, b), (a, 2 * b))
    raise SystemExit('unbekannte Bauart: ' + schl)


NOETIG = {'dichte': ('g/cm', 'kg/dm', 't/m', 'kg/m', 'kg/l'), 'anz': ('kugeln', 'kügelchen'), 'masse': ('stahl', 'beton', 'wasser', 'dichte'),
          'silo': ('halbkugel',), 'tuete': ('halbkugel',), 'kapsel': ('halbkugel',), 'hohl': ('hohl',), 'mulde': ('mulde',)}
VORWAHL = {}


def vorwahl(art):
    """Die Einheiten, die für diese Bauart überhaupt in Frage kommen (ein Wort, das trifft() ohnehin verlangt) —
    sonst liefe jeder der rund 19 000 Würfe gegen jeden Absatz aller Leitprogramme."""
    if art not in VORWAHL:
        w = NOETIG.get(art, KUGEL)
        VORWAHL[art] = [E for E in EINHEITEN if E['eigen'] or any(x in E['text'] for x in w)]
    return VORWAHL[art]


PFLICHT = ['rO:250', 'rV:800', 'rO:300', 'rV:500', 'teil:8.5,1', 'teil:6,3', 'aehn:kO,6', 'aehn:kV,6', 'aehn:Vk,0.5', 'masse:stahl,2',
           'kugel:3.3', 'dw:2.7']
ARTEN = ('kO', 'kV', 'Vk', 'Ok', 'OV')


def hand():
    """feste.json → (Schlüssel → Stellen, frei)."""
    d = json.load(open(HIER + 'feste.json'))
    aus = {}
    for stelle, ks in d['stellen'].items():
        for k in ks:
            for q in (['aehn:%s,%s' % (a, k.split(',')[1]) for a in ARTEN] if k.startswith('aehn:*,') else [k]):
                aus.setdefault(q, []).append(stelle)
    return d, aus


def stellen_soll():
    """Jede Stelle, die eine feste Aufgabe tragen kann, aus den gebauten Dateien gezählt."""
    soll = []
    t = open(R + 'leitprogramme/kugel.html').read()
    for nr in re.findall(r'class="nr">(\d[a-e])<', t):
        soll.append(('Seite · Vortest ' if nr[0] == '0' else 'Seite · Aufgabe ') + nr)
    for k in range(1, t.count('<div class="festhalten">') + 1):
        soll.append('Seite · Festhalten %d' % k)
    teile = re.split(r"getElementById\('sim(\d)'\)", t)
    for k in range(1, len(teile), 2):
        soll.append('Seite · Simulation %s · Start' % teile[k])
        for j in range(1, teile[k + 1].split('/* ----------')[0].count("{ text: '") + 1):
            soll.append('Seite · Simulation %s · Aufgabe %d' % (teile[k], j))
    for p in sorted(glob.glob(R + 'clips/s4-2c-lp-*.json')):
        d = json.load(open(p))
        for q in d['szenen']:
            soll.append('Clip %s · %s' % (d['dateiname'].replace('s4-2c-lp-', ''), q['name']))
    tex = open(R + 'downloads/leitprogramme/kugel/gesamttest.tex').read()
    for g in re.findall(r'\\begin\{lpaufgabe\}\{(G\d+)\}', tex):
        soll.append('Gesamttest ' + g)
    return soll


def main():
    d, H = hand()
    schlecht = 0
    soll, ist = stellen_soll(), [s for s in d['stellen'] if not s.startswith('Themenseite · ')]
    for s in soll:
        if s not in d['stellen']:
            print('   Stelle ohne Eintrag in feste.json:', s); schlecht += 1
    for s in ist:
        if s not in soll:
            print('   Eintrag in feste.json ohne Stelle:', s); schlecht += 1
    print('%d Stellen gezählt (Seite, Clips, Gesamttest), dazu %d Einträge zur Themenseite; %d Schlüssel.'
          % (len(soll), len(d['stellen']) - len(ist), len(H)))
    neu = {'_': 'Sperrliste der Zufallsübungen. Erzeugt von pruefe_fest.py --schreiben aus feste.json — dort ändern, nicht hier.',
           'quellen': {k: '; '.join(sorted(set(H[k]))) for k in sorted(H)}, 'sperre': sorted(H)}
    if '--schreiben' in sys.argv:
        json.dump(neu, open(HIER + 'fest.json', 'w'), ensure_ascii=False, indent=1)
        print('fest.json geschrieben (%d Schlüssel) — jetzt seite.py.' % len(H))
    elif json.load(open(HIER + 'fest.json')).get('sperre') != neu['sperre']:
        print('   fest.json ist nicht die Liste aus feste.json (--schreiben, dann seite.py).'); schlecht += 1
    dateien = [a for a in sys.argv[1:] if not a.startswith('--')]
    if dateien:
        wuerfe = json.load(open(dateien[0]))
        quellen()
        raum, eigen, fremd, zusatz, frei_n = {}, {}, {}, {}, {}
        for typ, schl, zs in wuerfe:
            art = schl.split(':')[0]
            eintrag = 'dw:' + schl.split(':')[1].split(',')[0] if art == 'dichte' else schl
            name = art + ':' + schl.split(':')[1].split(',')[0] if art == 'aehn' else art
            raum.setdefault(name, {})[eintrag] = eintrag in H
            for E in vorwahl(art):
                if trifft(schl, zs, E):
                    (eigen if E['eigen'] else fremd).setdefault(eintrag, E['quelle'])
        for k in sorted(fremd):
            grund = [g for muster, wo, g in d['frei'] if re.match(muster + '$', k) and fremd[k].startswith(wo)]
            if grund:
                frei_n[grund[0]] = frei_n.get(grund[0], 0) + 1
            elif k not in H:
                print('   fremder Text, nicht in feste.json:', k, '  ≙ ', fremd[k]); schlecht += 1
        for muster, wo, g in d['frei']:
            if g not in frei_n:
                print('   «frei» ohne Treffer (streichen):', muster); schlecht += 1
        for g, n in frei_n.items():
            print('   frei (%d): %s' % (n, g))
        zusatz = sorted(k for k in eigen if k not in H)
        print('Maschinell in den eigenen Texten gefunden: %d Schlüssel, davon %d in der Liste; in fremden Texten: %d.'
              % (len(eigen), len([k for k in eigen if k in H]), len(fremd)))
        if zusatz:
            print('   in eigenen Texten zusätzlich getroffen, laut Liste keine Aufgabe (%d): %s%s'
                  % (len(zusatz), '  '.join('%s [%s]' % (k, eigen[k].replace('Seite, ', '').replace('s4-2c-lp-', '')[:38]) for k in zusatz), ''))
        wuerfelbar = {k for v in raum.values() for k in v}
        nur_hand = sorted(k for k in H if k in wuerfelbar and k not in eigen and k not in fremd)
        if nur_hand:
            print('   nur von Hand gesperrt, maschinell nicht gelesen (%d): %s' % (len(nur_hand), '  '.join(nur_hand)))
        for k in PFLICHT:
            if k not in eigen and k not in fremd:
                print('   PFLICHT nicht gefunden:', k); schlecht += 1
            if k not in H:
                print('   PFLICHT nicht gesperrt:', k); schlecht += 1
        print('Wurfraum je Bauart (verschiedene Aufgaben in %d Würfen): würfelbar · gesperrt · frei' % len(wuerfe))
        for name in sorted(raum):
            v = raum[name]
            print('  %-10s %6d · %4d · %6d' % (name, len(v), sum(v.values()), len(v) - sum(v.values())))
    print('FESTE AUFGABEN: %d FEHLER' % schlecht if schlecht else
          'FESTE AUFGABEN BESTANDEN (%d Stellen, %d Schlüssel%s)' % (len(soll), len(H), ', maschinelle Gegenprobe' if dateien else ''))
    sys.exit(1 if schlecht else 0)


if __name__ == '__main__':
    main()
