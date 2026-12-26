#!/usr/bin/env python3
"""Liest die festen Aufgaben aus den Texten und gleicht sie mit der Sperrliste fest.json ab (HOWTO §15, Sperrliste).

    node scripts/lp/prismen-zylinder/pruefe_sperre.mjs --dump <wuerfe.json>      # braucht den Server auf 8960
    python3 scripts/lp/prismen-zylinder/pruefe_fest.py <wuerfe.json>                # prüft
    python3 scripts/lp/prismen-zylinder/pruefe_fest.py <wuerfe.json> --nachtragen   # trägt Fehlendes in fest.json ein

Warum: Die Sperrliste war von Hand zusammengetragen, und die unabhängige Prüfung fand 20 feste Körper, die fehlten
(TI-30X-Clip, Themenseite, Leitprogramm Raumgeometrie). Ein Körper steht im Text in Worten; sicher lesen lässt sich
aber seine **Zahlengruppe**. Darum der Abgleich von der anderen Seite her:

  - wuerfe.json enthält jede Aufgabe, die eine Zufallsübung überhaupt stellen kann (200 000 Würfe je Typ ohne
    Sperrliste), mit ihrem Schlüssel und den Zahlen ihres Aufgabentexts.
  - Die festen Texte werden in Einheiten zerlegt: eine Aufgabe samt Lösung, ein Beispiel, eine Leistenaufgabe, eine
    Clipszene samt Frage, eine Aufgabe des Gesamttests, ein Absatz der Themenseite.
  - Eine würfelbare Aufgabe **trifft** eine Einheit, wenn die Einheit vom selben Körper handelt (Stichwort) und alle
    Zahlen der Aufgabe in ihr nahe beieinander stehen (in einem Fenster von FENSTER Zeichen: so stehen die Masse
    eines Körpers im Satz oder in der Formel, während Ergebnisse weiter hinten folgen). Jeder solche Schlüssel muss
    in fest.json stehen.

Das sperrt eher zu viel als zu wenig (auch vertauschte Rollen: r = 8, h = 3 neben r = 3, h = 8; auch eine Zahl der
Rechnung, die nahe bei den Massen steht) — gewollt: Niemand soll in der Übung die Zahlen einer festen Aufgabe wiederfinden. Wie viel je Typ
übrig bleibt, steht in der Ausgabe und prüft pruefe_sperre.mjs (mindestens 12 verschiedene Aufgaben).

Grenze: wuerfe.json ist gewürfelt, nicht aufgezählt. Bei den Typen mit sehr vielen Möglichkeiten (zusammengesetzte
Körper, Trapezprismen) erreichen 200 000 Würfe nicht jede Aufgabe; ein zweiter Lauf mit neuem Auszug findet darum
vereinzelt weitere Schlüssel. Nach jeder Änderung an festen Aufgaben: Auszug neu ziehen, prüfen, nachtragen, bis der
Lauf grün ist.

Quellen: die eigene Seite (Aufgaben, Beispiele, Leisten), die eigenen Clips, der eigene Gesamttest; die Themenseite
4.2a mit ihren Clips (auch dem TI-30X-Clip) und ihren Druckseiten; das Leitprogramm Raumgeometrie (SP 4.1, Vorwissen)
mit Clips und Gesamttest."""
import glob
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
FENSTER = 110
VIELECK = {3: 'dreieck', 4: 'viereck', 5: 'fünfeck', 6: 'sechseck', 7: 'siebeneck', 8: 'achteck', 9: 'neuneck', 10: 'zehneck',
           11: 'elfeck', 12: 'zwölfeck'}
ZYL = ('zylinder', 'dose', 'becher', 'tonne', 'topf', 'walze', 'säule', 'gefäss', 'münz', 'rohr', 'radius', 'durchmesser', '\\pi', 'π')
ART = {
    'dreieck': ('dreieck', 'kathete'),
    'quader': ('quader', 'schachtel', 'becken', 'aquarium', 'tank', 'kiste', 'würfel', '×', 'times', ' lang'),
    'quaderc': ('quader', 'schachtel', 'becken', 'aquarium', 'tank', 'kiste', '×', 'times'),
    'trapez': ('trapez',), 'dach': ('dach', 'giebel'), 'allg': ('prisma',),
    'zyl': ZYL, 'rzyl': ZYL, 'hzyl': ZYL, 'hzylM': ZYL,
    'schief': ('schief', 'geneigt', 'verschoben', 'neigung'), 'schiefw': ('schief', 'geneigt', 'neigung'),
    'wuerfelO': ('würfel',), 'wuerfelV': ('würfel',),
    'haus': ('halle', 'dach'), 'bohr': ('loch', 'bohr'), 'rohr': ('rohr',),
    'turmw': ('steht', 'darauf', 'auf einem', 'auf dem'), 'turmz': ('steht', 'darauf', 'auf einem', 'auf dem'),
}


def klar(s):
    """Text ohne Auszeichnung, klein geschrieben; Tausender zusammengezogen, Hochzahlen der Einheiten weg."""
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    s = s.replace('\\\\', '\\')
    s = re.sub(r'(?<=\d)(?:\\,|\u2009|\u202f|\')(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'\\t?frac\{1\}\{2\}', ' ', s)
    s = re.sub(r'\\text\{([^}]*)\}', r'\1', s)
    s = s.replace('\\ ', ' ').replace('³', '^3').replace('²', '^2')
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
    for i, (p0, _) in enumerate(vork):
        if {z for p, z in vork[i:] if p - p0 <= FENSTER} == satz:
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
        EINHEITEN.append({'quelle': quelle, 'text': t.lower(), 'zahlen': z, 'menge': {w for _, w in z}, 'masse': masse(t)})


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
    aus_html(R + 'leitprogramme/prismen-zylinder.html', 'Seite')
    for p in sorted(glob.glob(R + 'clips/s4-2a-lp-*.json')):
        aus_clip(p, 'Clip')
    aus_tex(R + 'downloads/leitprogramme/prismen-zylinder/gesamttest.tex', 'Gesamttest')
    aus_html(R + 'schwerpunkt/s4-2a-prismen-zylinder.html', 'Themenseite', js=False)
    for p in sorted(glob.glob(R + 'clips/s4-2a-*.json')):
        if '-lp-' not in p:
            aus_clip(p, 'Themenseite, Clip')
    for p in sorted(glob.glob(R + 'downloads/schwerpunkt/s4-2a-prismen-zylinder/*.html')):
        aus_html(p, 'Themenseite, ' + os.path.basename(p), js=False)
    if os.path.exists(R + 'leitprogramme/raumgeometrie-grundlagen.html'):
        aus_html(R + 'leitprogramme/raumgeometrie-grundlagen.html', 'Leitprogramm Raumgeometrie')
        for p in sorted(glob.glob(R + 'clips/s4-1-lp-*.json')):
            aus_clip(p, 'Leitprogramm Raumgeometrie, Clip')
        p = R + 'downloads/leitprogramme/raumgeometrie-grundlagen/gesamttest.tex'
        if os.path.exists(p):
            aus_tex(p, 'Leitprogramm Raumgeometrie, Gesamttest')


def trifft(schl, zs, E):
    art, rest = schl.split(':', 1)
    t = E['text']
    if art == 'ekf':
        n = int(rest[1:])
        if 'prisma' not in t:
            return False
        if rest[0] == 'n':
            return bool(re.search(r'\b%s' % VIELECK[n], t)) if n in VIELECK else False
        wort, wert = {'E': ('ecken', 2 * n), 'K': ('kanten', 3 * n), 'F': ('flächen', n + 2)}[rest[0]]
        return bool(re.search(r'(?<![\d.])%d\b[^.;:]{0,12}%s' % (wert, wort), t))
    if art == 'einh':
        m = re.match(r'([\d.e-]+)\\text\{(\w+)\}(\^3)?', rest)
        return (round(float(m.group(1)), 6), m.group(2) + ('3' if m.group(3) else '')) in E['masse']
    if not any(w in t for w in ART[art]):
        return False
    if art == 'allg' and 'grundfläche' not in t and 'g =' not in t:
        return False
    saetze = [set(round(z, 6) for z in zs)]
    if art == 'zyl':                         # derselbe Zylinder, einmal mit dem Radius, einmal mit dem Durchmesser genannt
        r, h = (float(x) for x in rest.split(','))
        saetze = [{r, h}, {round(2 * r, 6), h}]
    if art == 'bohr':                        # das Loch ist mit dem Durchmesser oder mit dem Radius genannt
        a, b, c, d = (float(x) for x in rest.split(','))
        saetze = [{a, b, c, d}, {a, b, c, round(d / 2, 6)}]
    if art.startswith('wuerfel'):           # eine Zahl (O, V oder die Kante): Das Wort «Würfel» muss in ihrer Nähe stehen
        w = float(rest)
        kante = round((w / 6) ** 0.5 if art == 'wuerfelO' else w ** (1 / 3), 6)
        return any(z in (w, kante) and 'würfel' in t[max(0, p - 60):p + 60] for p, z in E['zahlen'])
    return any(len(s) >= 2 and beisammen(s, E) for s in saetze)


def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        sys.exit(__doc__)
    wuerfe = json.load(open(sys.argv[1]))
    fest = json.load(open(HIER + 'fest.json'))
    quellen()
    fehlt, je_art, alle = {}, {}, {}
    for typ, schl, zs in wuerfe:
        art = schl.split(':')[0]
        alle[art] = alle.get(art, 0) + 1
        for E in EINHEITEN:
            if trifft(schl, zs, E):
                je_art[art] = je_art.get(art, 0) + 1
                if schl not in fest['quellen']:
                    fehlt[schl] = 'maschinell: ' + E['quelle']
                break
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
