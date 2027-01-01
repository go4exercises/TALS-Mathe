"""Baut leitprogramme/diagramme.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/diagramme/seite.py

Leitprogramm zur Themenseite GF 4.2 (grundlagen/g4-2-diagramme.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf
kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen localStorage-Schlüsseln
(lp-diagramme-thema, lp-diagramme-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Die Sperrliste der Zufallsübungen entsteht hier aus der
Liste FEST (alle festen Aufgaben der Seite, der Clips, der PDFs und der Themenseite) und wird in seite.js eingesetzt.
Danach Pre-Flight und python3 scripts/build-seo.py (Footer und SEO-Kopf, sobald die Seite dort eingetragen ist).
Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/diagramme.html'
NAME = 'Diagramme'
MARKE_CSS = '\n/* ════════ Diagramme'
MARKE_JS = '<script>\n/* Leitprogramm Diagramme —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
    j = alt.index(MARKE_JS)
else:                                                          # erster Lauf: Gerüst vom Leitprogramm Lineare Gleichungen
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Lineare Gleichungen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    assert 'lp-lineare-gleichungen-' in alt
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-diagramme-')
    j = alt.index('<script>\n/* Leitprogramm Lineare Gleichungen —')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Lineare Gleichungen', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
kopf = kopf.rstrip('\n') + '\n'
i = alt.index('<script>\n  window.MathJax')
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Diagramme (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Datenanalyse: Grundlagen. Eigene Bilder:
   Balken- und Kuchendiagramm, Histogramm, Boxplot, Punktwolke — in den Simulationen und als kleine Bilder in
   Übungen und Aufgaben (Klassen b-…). Farben: Daten blau, Eingestelltes orange, Ergebnis grün, Täuschung rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:520px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
.leiste .ls-danach{display:block;margin-top:4px;font-weight:600}
.sim .b-gitter.fein,.bildsvg .b-gitter.fein{stroke-width:.35}
.leiste .ls-ok{color:var(--gruen);font-weight:700;font-size:1.1rem;min-width:1em}
.leiste .ls-weiter,.leiste .ls-neu{font-family:var(--sans);font-size:.8rem;cursor:pointer;border-radius:999px;padding:4px 12px;
  border:1px solid var(--linie);background:var(--karte);color:var(--tinte-2)}
.leiste.geloest{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.leiste.geloest .ls-weiter{border-color:var(--gruen-rand);color:var(--tinte);font-weight:700}
.leiste.fertig{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.kap-clip{max-width:640px}
.kompetenzen ul{margin:10px 0 0;padding-left:1.25em;font-family:var(--sans);font-size:.92rem}
.kompetenzen li{margin:5px 0}
.kompetenzen .rlp-quelle{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2);margin:8px 0 0}
.sim-schalter{display:flex;flex-wrap:wrap;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-aufgabe code,.inhaltbox code,.frage code,.merk code,.warn code{font-family:var(--mono);font-size:.88em;white-space:nowrap}
.sim-formel{line-height:1.6}
.nb{white-space:nowrap}
.sim-wahl{font-family:var(--sans);font-size:.88rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.wertetab{border-collapse:collapse;font-family:var(--sans);font-size:.9rem;margin:8px 0}
.wertetab td,.wertetab th{border:1px solid var(--linie);padding:3px 10px;text-align:center}
.wertetab th{font-weight:400;color:var(--tinte-2);background:var(--papier-2)}
.sl-row + .sl-row{margin-top:6px}
.sl-grp{display:flex;flex:1;gap:10px;align-items:center;min-width:0}
.sl-grp label{flex:none;max-width:55%}
.sl-grp input[type=range]{flex:1;min-width:0}
.sl-grp.akz-blau input{accent-color:var(--blau)} .sl-grp.akz-blau .var{color:var(--blau);font-weight:700}
.sl-grp.akz-orange input{accent-color:var(--orange)} .sl-grp.akz-orange .var{color:var(--orange);font-weight:700}
.sim-info{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);text-align:center;margin:2px 0 8px;min-height:2.7em}
/* Diagrammteile */
.sim .b-achse,.bildsvg .b-achse{stroke:var(--tinte);stroke-width:1.3;fill:none}
.sim .b-gitter,.bildsvg .b-gitter{stroke:var(--linie);stroke-width:.7}
.sim .b-gitter.fein{stroke-width:.4}
.sim .b-zahl,.bildsvg .b-zahl{font-family:var(--sans);font-size:10px;fill:var(--tinte-2)}
.sim .b-zahl.wahl{fill:var(--orange);font-weight:700}
.sim .b-zahl.grenze{fill:var(--orange)}
.sim .b-zahl.wert{fill:var(--blau);font-weight:700}
.sim .b-zahl.gruen{fill:var(--gruen);font-weight:700}
.sim .b-balken,.bildsvg .b-balken{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.2}
.sim .b-balken.wahl{fill:var(--orange-hell);stroke:var(--orange)}
.sim .b-balken.aktiv{fill:var(--blau);fill-opacity:.45}
.sim .b-sektor{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.2}
.sim .b-sektor.s0{fill:var(--blau);fill-opacity:.5}
.sim .b-sektor.s1{fill:var(--blau);fill-opacity:.3}
.sim .b-sektor.wahl{fill:var(--orange-hell);stroke:var(--orange);fill-opacity:1}
.sim .b-warnring{fill:none;stroke:var(--rot);stroke-width:1.8}
.sim .b-grenze{stroke:var(--orange);stroke-width:1.6}
.sim .b-wert{fill:var(--blau)}
.sim .b-box,.bildsvg .b-box{stroke:var(--blau);stroke-width:1.6;fill:none}
.sim .b-kasten,.bildsvg .b-kasten{fill:var(--blau-hell)}
.bildsvg .b-box.zwei{stroke:var(--orange)}
.bildsvg .b-kasten.zwei{fill:var(--orange-hell)}
.sim .b-median,.bildsvg .b-median{stroke:var(--gruen);stroke-width:2.6}
.bildsvg .b-name{font-family:var(--sans);font-size:10px;font-weight:700;fill:var(--blau)}
.bildsvg .b-name.zwei{fill:var(--orange)}
.sim .b-karte{fill:var(--papier);stroke:var(--tinte-2);stroke-width:1.1}
.sim .b-karte.blau{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.sim .b-kzahl{font-family:var(--sans);font-size:12px;fill:var(--tinte)}
.sim .b-kzahl.blau{fill:var(--blau);font-weight:700}
.sim .b-rahmen{fill:none;stroke:var(--gruen);stroke-width:2}
.sim .b-punkt,.bildsvg .b-punkt{fill:var(--blau)}
.sim .b-punkt.eigen{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2.4}
.bildsvg .b-punkt.marke{fill:var(--orange)}
.sim .b-lot{stroke:var(--blau);stroke-width:1;stroke-dasharray:3 3}
.bildsvg{display:block;width:100%;max-width:300px;height:auto;margin:6px 0}
.bildchen{display:block}
.bildreihe{display:flex;flex-wrap:wrap;gap:6px 14px;margin:6px 0}
.bildreihe > div{flex:1 1 150px;min-width:0;max-width:220px;font-family:var(--sans);font-size:.84rem}
.tx-rot{color:var(--rot)}
.sim-schalter input{margin-right:4px}
.sim .sl-row[hidden]{display:none}
'''


def dauer(name):
    """Clipzeit aus dem Drehbuch (Summe der gemessenen Szenen, ohne Nachlauf — so rechnet die Bibliothek),
    abgerundet auf Sekunden (HOWTO-leitprogramme §7)."""
    p = R + 'clips/' + name + '.json'
    if not os.path.exists(p):
        return '0:00'
    d = json.load(open(p))
    t = int(sum(s.get('dauer', 0) for s in d['szenen']))
    return '%d:%02d' % (t // 60, t % 60)


def clipkarte(datei, titel, zeit=None):
    zeit = zeit or dauer(datei)
    return f'''<div class="clipkarte kap-clip" data-clip="clips/{datei}.html" data-titel="{titel}">
        <button class="clip-start" type="button">
          <span class="clip-play" aria-hidden="true">▶</span>
          <span class="clip-txt"><span class="clip-titel">{titel}</span></span>
          <span class="clip-zeit">{zeit}</span>
        </button>
      </div>'''


def uebung(typ, titel, neu='Neue Aufgabe'):
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">{neu}</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def test(tid, titel, punkte, aufgaben, zwei=False):
    lis = []
    for nr, p, frage, loes, extra in aufgaben:
        lis.append(f'''          <li>
            <div class="frage"><span class="nr">{nr}</span><span class="pkt">({p} P)</span><span class="txt">{frage}</span></div>{extra}
            <details class="loes"><summary>Lösung</summary><div class="inhaltbox">{loes}</div></details>
          </li>''')
    assert sum(a[1] for a in aufgaben) == punkte, (tid, punkte, sum(a[1] for a in aufgaben))
    return f'''<div class="test" data-test="{tid}">
        <div class="test-kopf">
          <h3>{titel} <span class="summe">· {punkte} P</span></h3>
          <span class="werkz"><button type="button" class="alle-loesungen">alle Lösungen</button><label title="Aufgaben auf Papier gelöst und mit den Lösungen verglichen — ob alles sitzt, zeigt der Gesamttest."><input type="checkbox" class="erledigt" aria-label="Aufgaben dieses Kapitels bearbeitet"> bearbeitet</label></span>
        </div>
        <ol class="aufg{' zwei' if zwei else ''}">
{chr(10).join(lis)}
        </ol>
      </div>'''


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 4.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
      <h2 id="{kid}">{titel}</h2>
      <p class="ziel">{ziel}</p>

      <p class="phase"><span>①</span> Clip</p>
      {clipkarte(*clip1)}

      <p class="phase"><span>②</span> Tüfteln</p>
{sim}

      <p class="phase"><span>③</span> Kontrollfragen</p>
      {clipkarte(*clip2)}

      <h3>Festhalten</h3>
{festhalten}

      <p class="phase"><span>④</span> Üben mit Rückmeldung</p>
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


def regler(sid, p, name, mn, mx, step, wert, farbe):
    return (f'        <div class="sl-row"><div class="sl-grp akz-{farbe}"><label for="{sid}-{p}"><span class="var">{name}</span></label>'
            f'<input type="range" id="{sid}-{p}" data-p="{p}" min="{mn}" max="{mx}" step="{step}" value="{wert}"><span class="sl-val"></span></div></div>')


TA = '../grundlagen/g4-2-diagramme.html'

# ------------------------------------------------------------------ Rechenhelfer (wie in seite.js und clips.py)
def med(l):
    k = len(l)
    return l[k // 2] if k % 2 else (l[k // 2 - 1] + l[k // 2]) / 2


def fuenf(l):
    s = sorted(l)
    h = len(s) // 2
    return (s[0], med(s[:h]), med(s), med(s[len(s) - h:]), s[-1])


def gipfel(l):
    """Anzahl Gipfel; ein Plateau gleich hoher Klassen zählt als ein Gipfel (wie in seite.js)."""
    k, i, n = 0, 0, len(l)
    while i < n:
        j = i
        while j + 1 < n and l[j + 1] == l[i]:
            j += 1
        if l[i] > 0 and (i == 0 or l[i - 1] < l[i]) and (j == n - 1 or l[j + 1] < l[i]):
            k += 1
        i = j + 1
    return k


def klassen(daten, breite, von, anzahl):
    k = [0] * anzahl
    for v in daten:
        k[(v - von) // breite] += 1
    return k


def bild(art, **d):
    return '<span class="bildchen" data-art="%s" data-d=\'%s\'></span>' % (art, json.dumps(d, ensure_ascii=False))


g = lambda v: '%g' % v

# ------------------------------------------------------------------ Feste Daten und ihre Rechenproben
# Jede Zahl der Seite steht hier einmal nachgerechnet; dieselben Listen speisen die Sperrliste der Zufallsübungen.
DATEN = [156, 158, 158, 159, 159, 160, 161, 161, 161, 161, 162, 163, 163, 163, 164, 164, 164, 165, 165, 166, 166, 166, 166, 166, 167, 167,
         167, 168, 168, 168, 168, 168, 168, 169, 169, 170, 170, 170, 170, 171, 172, 172, 172, 172, 172, 173, 174, 174, 174, 175, 176, 176,
         176, 177, 178, 178, 179, 181, 182, 184]                      # die 60 Körpergrössen der Themenseite
assert len(DATEN) == 60 and klassen(DATEN, 5, 155, 6) == [5, 12, 18, 14, 8, 3] and max(DATEN) - min(DATEN) == 28
# Simulation 2: 59 feste Werte (DATEN ohne eine 170) und der blaue Wert w
D59 = list(DATEN)
D59.remove(170)
SIM2_JS = re.search(r"var FEST = \[(156,[^\]]*)\]", open(SP + 'seite.js').read()).group(1)
assert [int(v) for v in SIM2_JS.replace('\n', ' ').split(',')] == D59, 'Simulation 2: feste Werte weichen von der Themenseite ab'


def sim2(b, w):
    von = 156 // b * b
    return klassen(D59 + [w], b, von, (184 - von) // b + 1)


assert [len(sim2(b, 172)) for b in (1, 2, 3, 4, 5, 10, 15)] == [29, 15, 10, 8, 6, 4, 3]          # Aufgaben 2 und 3: b = 5, b = 4
assert sim2(5, 169) == [5, 12, 19, 13, 8, 3] and sim2(5, 170) == [5, 12, 18, 14, 8, 3]            # Aufgaben 4 und 5
assert all(0 not in sim2(b, w) for b in (2, 3, 4, 5, 10, 15) for w in range(157, 184)) and all(0 in sim2(1, w) for w in range(157, 184))   # 6
assert all(max(sim2(15, w)) > 30 for w in range(157, 184)) and all(max(sim2(b, w)) <= 30 for b in (1, 2, 3, 4, 5) for w in range(157, 184))  # 7
assert {max(sim2(10, w)) > 30 for w in range(160, 170)} == {True} and max(sim2(10, 172)) == 30
# Simulation 1: Bus 8, Zug 6, Velo h, zu Fuss 2
assert [h for h in range(17) if 3 * h == 16 + h] == [8] and [h for h in range(17) if 2 * h == 16 + h] == [16]
assert [h for h in range(17) if abs(h / (16 + h) - 0.36) < 1e-9] == [9] and [h for h in range(17) if abs(h / (16 + h) * 360 - 40) < 1e-9] == [2]
assert (8 - 1) / (2 - 1) == 7 and [a for a in (0, 0.5, 1, 1.5) if abs((8 - a) / (2 - a) - 13) < 1e-9] == [1.5]
# Simulation 3: Tabellen der Höhen
EINE = {2: [3, 12, 10, 8, 6, 4, 3, 2, 1], 3: [1, 6, 12, 10, 8, 6, 4, 2, 1], 4: [1, 4, 9, 12, 10, 7, 5, 2, 1], 5: [1, 3, 6, 10, 12, 10, 6, 3, 1]}
for p in (6, 7, 8):
    EINE[p] = EINE[10 - p][::-1]


def zwei(d):
    c, li = [0] * 9, 5 - d // 2
    for m in (li, li + d):
        for jj, h in enumerate([1, 4, 8, 4, 1]):
            if 0 <= m - 3 + jj < 9:
                c[m - 3 + jj] += h
    return c


assert all(gipfel(EINE[p]) == 1 and EINE[p].index(12) == p - 1 for p in EINE) and [p for p in EINE if EINE[p] == EINE[p][::-1]] == [5]
assert [gipfel(zwei(d)) for d in range(7)] == [1, 1, 2, 2, 2, 2, 2] and zwei(2) == [0, 1, 4, 9, 8, 9, 4, 1, 0] and zwei(1) == [0, 0, 1, 5, 12, 12, 5, 1, 0]
for src in ("2: [3, 12, 10, 8, 6, 4, 3, 2, 1]", "3: [1, 6, 12, 10, 8, 6, 4, 2, 1]", "4: [1, 4, 9, 12, 10, 7, 5, 2, 1]", "5: [1, 3, 6, 10, 12, 10, 6, 3, 1]", "HUEGEL = [1, 4, 8, 4, 1]"):
    assert src in open(SP + 'seite.js').read(), src
# Simulation 4: zehn feste Werte und der blaue Wert w
F4 = [1, 3, 4, 4, 6, 7, 8, 8, 9, 11]
S4 = {w: fuenf(F4 + [w]) for w in range(15)}
assert S4[0] == (0, 3, 6, 8, 11) and S4[6] == (1, 4, 6, 8, 11) and S4[14] == (1, 4, 7, 9, 14)
assert min(w for w in S4 if S4[w][2] == 7) == 7 and [w for w in S4 if S4[w][1] == 3 and S4[w][3] == 8] == [0, 1, 2, 3]
assert [w for w in S4 if S4[w][4] - S4[w][3] == S4[w][3] - S4[w][1]] == [14] and [w for w in S4 if S4[w][3] == 9 and S4[w][4] == 11] == [9, 10, 11]
assert S4[12][:4] == S4[13][:4] == S4[14][:4]

# Feste Aufgaben der Kapitel, des Vortests und des Gesamttests
GESCHW = [1, 0, 2, 1, 1, 3, 0, 1, 2, 1, 0, 2, 1, 1, 4, 0]                                         # 1b
assert len(GESCHW) == 16 and [GESCHW.count(k) for k in range(5)] == [4, 7, 3, 1, 1]
assert [100 * k / 16 for k in (4, 7, 3, 1)] == [25, 43.75, 18.75, 6.25]
ZNUENI = [30, 20, 13, 9]                                                                          # 1c
assert sum(ZNUENI) == 72 and [360 * k / 72 for k in ZNUENI] == [150, 100, 65, 45]
assert (52 - 46) / (48 - 46) == 3 and round(52 / 48, 2) == 1.08                                   # 1d
TEL = [3, 7, 12, 5, 9, 1, 14, 6, 10, 4, 8, 17, 2, 6, 11, 5, 9, 13, 7, 15]                         # 2a
assert len(TEL) == 20 and klassen(TEL, 5, 0, 4) == [4, 9, 5, 2]
assert round(150 ** 0.5, 1) == 12.2 and (98 - 41) / 12 == 4.75 and 40 + 12 * 5 == 100                                      # 2b
WEG = [4, 9, 15, 8, 4]                                                                            # 2c
assert sum(WEG) == 40 and 4 + 9 == 13 and 15 / 40 == 0.375
H3A, H3B, H3C, H3L, H3D = [1, 3, 7, 11, 7, 3, 1], [9, 12, 7, 4, 2, 1, 1], [2, 7, 10, 4, 3, 8, 5], [1, 2, 4, 7, 10, 6], [18, 14, 9, 5, 3, 1]   # 3a, 3b, 3d
assert H3A == H3A[::-1] and (gipfel(H3A), gipfel(H3B), gipfel(H3C), gipfel(H3L), gipfel(H3D)) == (1, 1, 2, 1, 1) and sum(H3D) == 50
U4A = [12, 7, 15, 9, 20, 11, 7, 14, 10]                                                           # 4a
assert sorted(U4A) == [7, 7, 9, 10, 11, 12, 14, 15, 20] and fuenf(U4A) == (7, 8, 11, 14.5, 20)
B4B, B4CA, B4CB = (2, 6, 8, 13, 20), (20, 35, 45, 50, 60), (10, 30, 40, 55, 70)                   # 4b, 4c
assert [B4B[k + 1] - B4B[k] for k in range(4)] == [4, 2, 5, 7]
assert (B4CA[3] - B4CA[1], B4CB[3] - B4CB[1], B4CA[4] - B4CA[0], B4CB[4] - B4CB[0]) == (15, 25, 40, 60)
P5A = [(1, 20), (2, 35), (2, 25), (3, 40), (4, 45), (5, 60), (6, 55), (7, 70)]                    # 5a
V0A = [8, 3, 11, 6, 3, 9, 5]                                                                      # Vortest
assert sorted(V0A) == [3, 3, 5, 6, 8, 9, 11] and (9 / 36, 21 / 60, 0.05 * 360, 0.45 * 360, (6 + 9) / 2) == (0.25, 0.35, 18, 162, 7.5)
GT1 = [20, 14, 10, 6]                                                                             # Gesamttest (PDF)
assert sum(GT1) == 50 and 14 / 50 == 0.28 and 360 * 10 / 50 == 72 and (20 - 4) / (6 - 4) == 8
GT2 = [12, 25, 8, 31, 17, 22, 45, 5, 28, 19, 33, 14, 20, 27, 9, 38, 16, 24, 30, 11, 21, 36, 18, 26]
assert len(GT2) == 24 and klassen(GT2, 10, 0, 5) == [3, 7, 8, 5, 1]
GT3 = [2, 3, 5, 8, 12, 9]
GT3B = [3, 8, 5, 2, 1, 2, 6, 9, 4]
assert gipfel(GT3) == 1 and gipfel(GT3B) == 2 and (21 - 15) / (8 - 6) == 3 and round(24 ** 0.5, 1) == 4.9
GT4 = [14, 6, 9, 21, 11, 6, 17, 12, 8, 15]
assert sorted(GT4) == [6, 6, 8, 9, 11, 12, 14, 15, 17, 21] and fuenf(GT4) == (6, 8, 11.5, 15, 21)

# ------------------------------------------------------------------ Feste Aufgaben → Sperrliste
# Alles, was irgendwo fest steht (Clips, Simulationen, Festhalten, Kapitelaufgaben, Vortest, Gesamttest, Themenseite),
# damit keine Zufallsübung dieselben Zahlen bringt (HOWTO §15). Schlüssel wie in seite.js (T.schl).
FEST = {
    # (absolute Häufigkeit, n): Anteil und Winkel
    'hn': [(8, 20), (6, 20), (4, 20), (2, 20), (14, 40), (12, 40), (6, 40), (8, 40), (11, 40)]                 # Clips
          + [(h, 16 + h) for h in range(1, 17) if h != 4] + [(8, 16 + h) for h in (6, 8, 9, 16)]               # Simulation 1
          + [(4, 16), (7, 16), (3, 16), (1, 16), (30, 72), (20, 72), (13, 72), (9, 72), (15, 40)]              # 1b, 1c, 2c
          + [(9, 36), (21, 60), (20, 50), (14, 50), (10, 50), (6, 50)]                                        # Vortest, Gesamttest
          + [(5, 60), (12, 60), (18, 60), (14, 60), (8, 60), (3, 60)],                                                           # Themenseite (Klassen)
    # (untere Grenze, obere Grenze, Werte): Klasse auszählen
    'kz': [(u, u + 5, TEL) for u in (0, 5, 10, 15)] + [(u, u + 10, GT2) for u in (0, 10, 20, 30, 40)],
    # (n, kleinster, grösster Wert): Faustregel
    'fr': [(60, 156, 184), (150, 41, 98), (150, 40, 100), (40, 0, 50)],
    # Häufigkeiten eines Histogramms
    'hf': [[2, 5, 9, 12, 9, 5, 2], [6, 12, 9, 6, 3, 2, 1], [1, 2, 3, 6, 9, 12, 6], [3, 9, 6, 2, 5, 10, 4],     # Clip Form
           [4, 11, 8, 5, 3, 1, 1], [3, 6, 10, 6, 3], [2, 5, 10, 6, 3, 8, 4], [1, 1, 2, 4, 8, 12, 7], [2, 7, 11, 6, 2, 4, 10, 6],   # Kontrollclip
           H3A, H3B, H3C, H3L, H3D, WEG, GT3, GT3B, [5, 12, 18, 14, 8, 3], [6, 14, 11, 6, 3], [5, 9, 13, 13, 10, 7, 2, 1]]
          + [EINE[p] for p in sorted(EINE)] + [zwei(d) for d in range(7)],
    # Urlisten (für die Kennzahlen zählt die sortierte Liste)
    'li': [[0, 2, 3, 3, 4, 5, 5, 6, 6, 7], [0, 2, 3, 3, 4, 5, 5, 6, 6, 7, 9], [3, 5, 6, 8, 9, 11, 12, 15, 20],  # Clips
           U4A, GT4, V0A, [2, 4, 4, 5, 6, 7, 8, 12], [1, 2, 3, 3, 4, 4, 4, 5, 5, 6, 12]]                       # Aufgaben, Themenseite
          + [F4 + [w] for w in range(15)],                                                                    # Simulation 4
    # fünf Kennzahlen eines Boxplots
    'bp': [(0, 3, 4.5, 6, 7), (0, 3, 5, 6, 9), (10, 20, 25, 40, 55), (3.4, 3.7, 3.9, 4.2, 4.6), (3.2, 3.9, 4.3, 4.6, 4.9),   # Clips
           B4B, B4CA, B4CB, fuenf(U4A), fuenf(GT4), (2, 4, 5.5, 7.5, 12), (1, 3, 4, 5, 12)]                    # Aufgaben, Themenseite
          + sorted(set(S4.values())),                                                                         # Simulation 4
}
assert fuenf([2, 4, 4, 5, 6, 7, 8, 12]) == (2, 4, 5.5, 7.5, 12) and fuenf([1, 2, 3, 3, 4, 4, 4, 5, 5, 6, 12]) == (1, 3, 4, 5, 12)
_li = lambda l: ' '.join(g(v) for v in sorted(l))
SPERRE = (sorted(set('hn|%d|%d' % p for p in FEST['hn'])) + ['kz|%d|%d|%s' % (u, o, _li(l)) for u, o, l in FEST['kz']]
          + ['fr|%d|%s|%s' % (n, g(a), g(b)) for n, a, b in FEST['fr']] + sorted(set('hf|' + ' '.join(map(str, l)) for l in FEST['hf']))
          + ['li|' + _li(l) for l in FEST['li']] + sorted(set('bp|' + '|'.join(g(v) for v in b) for b in FEST['bp'])))
assert len(SPERRE) == len(set(SPERRE)), 'feste Aufgaben doppelt: ' + str([s for s in SPERRE if SPERRE.count(s) > 1])
# Feste Aufgaben paarweise verschieden (HOWTO §15, Lehre aus GF 1.1–1.4): keine Urliste, kein Histogramm, kein Boxplot zweimal
for art, teile in (('li', [_li(l) for l in FEST['li']]), ('hf', [str(l) for l in FEST['hf']]), ('bp', [str(tuple(b)) for b in FEST['bp'] if b not in S4.values()])):
    assert len(teile) == len(set(teile)), (art, [t for t in teile if teile.count(t) > 1])

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 196" role="img" aria-label="Links ein Balkendiagramm, rechts ein Kuchendiagramm derselben vier Verkehrsmittel: Bus, Zug, Velo, zu Fuss"></svg>
''' + regler('s1', 'h', 'Velo', 0, 16, 1, 4, 'orange') + '\n' + regler('s1', 'a', 'Achsenanfang', 0, 1.5, 0.5, 0, 'orange') + '''
        <figcaption>20 Lernende nennen ihr Verkehrsmittel (wie im Clip). Orange: was du einstellst. Anteile und Winkel zeigt die Simulation nicht, die rechnest du selbst.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Merkmal, Häufigkeit, Diagramm</div>
          <p>Ein Merkmal ist <b>kategorial</b>, wenn seine Ausprägungen Namen sind (Verkehrsmittel), <b>diskret</b>, wenn gezählt wird und nur einzelne Werte vorkommen (Anzahl Geschwister), und <b>stetig</b>, wenn gemessen wird und jeder Zwischenwert möglich ist (Körpergrösse).</p>
          <p>Die <b>absolute Häufigkeit</b> \(h_i\) sagt, wie oft eine Ausprägung vorkommt; alle zusammen ergeben \(n\). Die <b>relative Häufigkeit</b> ist der Anteil \(\dfrac{h_i}{n}\); alle zusammen ergeben \(100\,\%\). Beispiel: Bus \(8\) von \(20\), also \(\tfrac{8}{20} = 0.4 = 40\,\%\).</p>
          <p>Im <b>Balkendiagramm</b> zeigt die Höhe jedes Balkens die Häufigkeit. Zwischen den Balken bleiben Lücken, und die Hochachse beginnt bei \(0\).</p>
          <p>Im <b>Kuchendiagramm</b> (Kreisdiagramm) bekommt jede Ausprägung den Winkel \(\alpha_i = \dfrac{h_i}{n} \cdot 360^\circ\). Beispiel: Bus \(0.4 \cdot 360^\circ = 144^\circ\). Es eignet sich für Anteile am Ganzen bei wenigen Kategorien (Themenseite: höchstens etwa sechs).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Jede Zahl für diskret halten: Eine Postleitzahl oder eine Trikotnummer ist nur ein Name. Rechnen ergibt damit keinen Sinn, das Merkmal ist kategorial.</p>
          <p>Prozent und Grad verwechseln: \(40\,\%\) sind nicht \(40^\circ\), denn der ganze Kreis hat \(360^\circ\), nicht \(100^\circ\).</p>
          <p>Balken vergleichen, obwohl die Hochachse nicht bei \(0\) beginnt: Dann stimmt das Verhältnis der Höhen nicht mit dem Verhältnis der Häufigkeiten überein.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 2, r'Die Spielerinnen einer Mannschaft tragen die Trikotnummern 1 bis 23. Ist die Trikotnummer ein diskretes Merkmal? Begründe.',
     r'<p>Nein, sie ist kategorial. Die Nummer ist nur ein Name für die Spielerin: Nummer 20 ist nicht «doppelt so viel» wie Nummer 10, und ein Mittelwert der Nummern sagt nichts aus.</p>', ''),
    ('1b', 4, r'16 Lernende geben die Anzahl ihrer Geschwister an: \(1;\ 0;\ 2;\ 1;\ 1;\ 3;\ 0;\ 1;\) \(2;\ 1;\ 0;\ 2;\ 1;\ 1;\ 4;\ 0\). Erstelle eine Häufigkeitstabelle mit absoluten und relativen Häufigkeiten und zeichne das Balkendiagramm.',
     r'<table class="wertetab"><tr><th>Geschwister</th><th>absolute Häufigkeit</th><th>relative Häufigkeit</th></tr><tr><td>0</td><td>4</td><td>25 %</td></tr><tr><td>1</td><td>7</td><td>43.75 %</td></tr><tr><td>2</td><td>3</td><td>18.75 %</td></tr><tr><td>3</td><td>1</td><td>6.25 %</td></tr><tr><td>4</td><td>1</td><td>6.25 %</td></tr></table>'
     + bild('histo', w=[4, 7, 3, 1, 1], namen=['0', '1', '2', '3', '4'], luecke=True, name='Anzahl Geschwister', grenzen=None, label='Balkendiagramm: 4, 7, 3, 1, 1')
     + r'<p class="komm">Kontrolle: \(4 + 7 + 3 + 1 + 1 = 16\). Fünf Balken mit Lücken, die Hochachse beginnt bei 0.</p>', ''),
    ('1c', 4, r'72 Lernende wurden nach ihrem Znüni gefragt: Sandwich 30, Frucht 20, Gipfeli 13, nichts 9. Berechne die vier Winkel für das Kuchendiagramm und kontrolliere die Summe.',
     r'<p>Jede Person entspricht \(360^\circ : 72 = 5^\circ\). Sandwich \(150^\circ\); Frucht \(100^\circ\); Gipfeli \(65^\circ\); nichts \(45^\circ\).</p><p>Kontrolle: \(150^\circ + 100^\circ + 65^\circ + 45^\circ = 360^\circ\).</p>', ''),
    ('1d', 2, r'Ein Balkendiagramm zeigt zwei Abstimmungsergebnisse: Ja \(52\,\%\), Nein \(48\,\%\). Die Hochachse beginnt bei \(46\,\%\). Wievielmal so hoch wie der Nein-Balken ist der Ja-Balken gezeichnet? Wie gross ist das Verhältnis wirklich?',
     r'<p>Gezeichnet werden nur die Stücke über \(46\,\%\): \(52 - 46 = 6\) und \(48 - 46 = 2\). Der Ja-Balken ist \(3\)-mal so hoch.</p><p>Wirklich: \(52 : 48 \approx 1.08\). Das Diagramm täuscht einen grossen Vorsprung vor.</p>', ''),
])
k1 = kapitel(1, 'haeufigkeit', 'Merkmal, Häufigkeit, Balken- und Kuchendiagramm', 40,
             r'Du erkennst, ob ein Merkmal kategorial, diskret oder stetig ist, bestimmst absolute und relative Häufigkeiten und stellst sie als Balken- und als Kuchendiagramm dar.',
             ('g4-2-lp-haeufigkeit', 'Vom Merkmal zum Balken- und Kuchendiagramm'),
             sim1, ('g4-2-lp-kontrolle-haeufigkeit', 'Kontrollfragen zu Häufigkeit, Balken und Kuchen'),
             fest1, [uebung('typ', 'Kategorial, diskret oder stetig?'), uebung('sektor', 'Anteil und Winkel')],
             auf1, f'<a href="{TA}#einstieg">Themenseite 4.2, Einstieg</a> und <a href="{TA}#anim-achse-abschneiden">Animation «Achse abschneiden»</a>', komp='K1, K4')

# ------------------------------------------------------------------ Kapitel 2
sim2h = '''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 206" role="img" aria-label="Histogramm von 60 Körpergrössen; die Klassengrenzen sind orange markiert, ein Wert ist blau"></svg>
''' + regler('s2', 'b', 'Klassenbreite', 0, 6, 1, 1, 'orange') + '\n' + regler('s2', 'w', 'blauer Wert', 157, 183, 1, 172, 'blau') + '''
        <figcaption>Die 60 Körpergrössen der Themenseite. Orange: Klassengrenzen. Blau: ein einzelner Wert und seine Klasse.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Klassen und Histogramm</div>
          <p>Stetige Daten teilst du in <b>Klassen</b> ein, ebenso diskrete Daten mit sehr vielen verschiedenen Werten (etwa Punktzahlen): gleich breite Abschnitte, die lückenlos aneinanderstossen. Die Klasse \([155;\,160[\) enthält alle Werte von \(155\) (dabei) bis unter \(160\) (nicht mehr dabei). Der Wert \(160\) gehört in die nächste Klasse \([160;\,165[\).</p>
          <p>Nur die <b>letzte Klasse</b> ist auch oben geschlossen, zum Beispiel \([180;\,185]\): So hat der grösste Wert auch dann einen Platz, wenn er genau auf der letzten Grenze liegt.</p>
          <p>Beim <b>Auszählen</b> kommt jeder Wert in genau eine Klasse; die Häufigkeiten ergeben zusammen \(n\). Für die 60 Körpergrössen: \(5 + 12 + 18 + 14 + 8 + 3 = 60\).</p>
          <p>Das <b>Histogramm</b> zeichnet über jeder Klasse einen Balken, dessen Höhe die Häufigkeit zeigt. Die Balken stossen ohne Lücke aneinander, weil auf der Achse eine durchgehende Zahlenachse steht.</p>
          <p><b>Faustregel</b> für die Anzahl Klassen: \(k \approx \sqrt{n}\). Die Klassenbreite ergibt sich aus der Spannweite (grösster minus kleinster Wert) geteilt durch \(k\), aufgerundet auf eine handliche Zahl. Beispiel: \(\sqrt{60} \approx 7.7\), also \(8\) Klassen; \(28 : 8 = 3.5\), also \(4\,\mathrm{cm}\). Die Faustregel ist ein Richtwert, keine Vorschrift: Auch die sechs Klassen zu \(5\,\mathrm{cm}\) von oben zeigen die Form gut.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Einen Wert auf der Grenze doppelt zählen oder in die falsche Klasse legen: \(160\) gehört zu \([160;\,165[\), nicht zu \([155;\,160[\).</p>
          <p>Im Histogramm Lücken zwischen den Balken lassen: Lücken gehören zum Balkendiagramm mit seinen getrennten Kategorien.</p>
          <p>Zu schmale oder zu breite Klassen wählen: Mit sehr schmalen Klassen sieht man nur Zacken, mit sehr breiten verschwindet die Form.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 11, [
    ('2a', 4, r'20 Telefonate dauerten (in Minuten): \(3;\ 7;\ 12;\ 5;\ 9;\ 1;\ 14;\) \(6;\ 10;\ 4;\ 8;\ 17;\ 2;\ 6;\) \(11;\ 5;\ 9;\ 13;\ 7;\ 15\). Zähle sie in die Klassen \([0;\,5[\), \([5;\,10[\), \([10;\,15[\), \([15;\,20]\) aus und zeichne das Histogramm.',
     r'<table class="wertetab"><tr><th>Klasse</th><td>\([0;\,5[\)</td><td>\([5;\,10[\)</td><td>\([10;\,15[\)</td><td>\([15;\,20]\)</td></tr><tr><th>Häufigkeit</th><td>4</td><td>9</td><td>5</td><td>2</td></tr></table>'
     + bild('histo', w=[4, 9, 5, 2], grenzen=[0, 5, 10, 15, 20], name='Dauer [min]', label='Histogramm: 4, 9, 5, 2')
     + r'<p class="komm">Kontrolle: \(4 + 9 + 5 + 2 = 20\). Die Werte \(5\), \(10\) und \(15\) liegen auf einer Grenze und gehören jeweils in die Klasse, die dort beginnt. Die letzte Klasse ist auch oben geschlossen: Ein Telefonat von genau \(20\) Minuten hätte darin Platz.</p>', ''),
    ('2b', 2, r'Eine Messreihe hat 150 Werte. Der kleinste ist \(41\), der grösste \(98\). Wie viele Klassen schlägt die Faustregel vor, und wie breit wählst du eine Klasse?',
     r'<p>\(\sqrt{150} \approx 12.2\), also etwa \(12\) Klassen. Spannweite \(98 - 41 = 57\); \(57 : 12 = 4.75\), aufgerundet auf die Klassenbreite \(5\).</p><p class="komm">Mit dem Anfang bei \(40\) reichen zwölf Klassen der Breite \(5\) bis \(100\): Alle Werte haben Platz.</p>', ''),
    ('2c', 3, r'Das Histogramm zeigt die Arbeitswege einer Firma. Lies ab: Wie viele Personen wurden befragt? Wie viele haben einen Arbeitsweg von weniger als \(20\,\mathrm{km}\)? Welche relative Häufigkeit hat die Klasse \([20;\,30[\)?',
     r'<p>Befragt: \(4 + 9 + 15 + 8 + 4 = 40\) Personen. Weniger als \(20\,\mathrm{km}\): \(4 + 9 = 13\). Klasse \([20;\,30[\): \(\tfrac{15}{40} = 0.375 = 37.5\,\%\).</p>',
     bild('histo', w=WEG, grenzen=[0, 10, 20, 30, 40, 50], schritt=5, fein=1, name='Arbeitsweg [km]', label='Histogramm mit fünf Klassen von 0 bis 50 km')),
    ('2d', 2, r'Aus einer Urliste lässt sich das Histogramm zeichnen. Lässt sich umgekehrt aus dem Histogramm die Urliste zurückgewinnen? Begründe.',
     r'<p>Nein. Das Histogramm zeigt nur, wie viele Werte in jeder Klasse liegen, nicht wo genau. Durch das Klassieren geht diese Information verloren, dafür wird die Form sichtbar.</p>', ''),
])
k2 = kapitel(2, 'klassen', 'Klassen bilden und Histogramm', 40,
             r'Du teilst stetige Daten in Klassen der Form \([a;\,b[\) ein, zählst aus, zeichnest und liest ein Histogramm und wählst die Klassenbreite mit der Faustregel.',
             ('g4-2-lp-klassen', 'Klassen bilden und das Histogramm'),
             sim2h, ('g4-2-lp-kontrolle-klassen', 'Kontrollfragen zu Klassen und Histogramm'),
             fest2, [uebung('klasse-zaehlen', 'Wie viele Werte in der Klasse?'), uebung('faustregel', 'Faustregel und Klassenbreite')],
             auf2, f'<a href="{TA}#definition">Themenseite 4.2, Klassieren</a> und <a href="{TA}#anim-klassenbreite">Animation «Klassenbreite»</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter"><input type="checkbox"> zwei Gruppen</label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 184" role="img" aria-label="Histogramm der Punktzahlen einer Prüfung in neun Klassen von 0 bis 90 Punkten"></svg>
''' + regler('s3', 'p', 'Gipfel', 2, 8, 1, 4, 'orange') + '\n' + regler('s3', 'd', 'Abstand der Gipfel', 0, 6, 1, 0, 'orange') + '''
        <figcaption>Punktzahlen einer Prüfung in neun Klassen. Die Simulation nennt die Form nicht: Die benennst du selbst.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die Form beschreiben</div>
          <p>Zwei Fragen beschreiben die Form eines Histogramms.</p>
          <p><b>Symmetrisch oder schief?</b> <b>Symmetrisch</b>: Die linke und die rechte Hälfte des Histogramms sind spiegelbildlich. <b>Rechtsschief</b>: der Schwanz läuft nach rechts aus, der Gipfel liegt links (Wartezeiten). <b>Linksschief</b>: der Schwanz läuft nach links aus, der Gipfel liegt rechts (Punktzahlen eines leichten Tests).</p>
          <p><b>Wie viele Gipfel?</b> <b>Unimodal</b>: ein Gipfel. <b>Bimodal</b>: zwei Gipfel. <b>Multimodal</b>: mehrere Gipfel. Ein Gipfel ist eine Klasse (oder mehrere gleich hohe nebeneinander), die höher ist als die Klassen links und rechts davon; am Rand zählt nur der eine Nachbar.</p>
          <p>Mehrere Gipfel deuten oft darauf hin, dass verschiedene Gruppen gemischt sind, zum Beispiel die Körpergrössen von Kindern und Erwachsenen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach dem Gipfel benennen statt nach dem Schwanz: Liegt der Gipfel links, ist die Verteilung <b>rechts</b>schief.</p>
          <p>Jede Zacke für einen Gipfel halten: Bei sehr schmalen Klassen entstehen Zacken durch Zufall. Erst mit einer sinnvollen Klassenbreite zeigt sich die Form (Kapitel 2).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 11, [
    ('3a', 3, r'Beschreibe die Form der drei Histogramme A, B und C: symmetrisch oder schief, und wie viele Gipfel?',
     r'<p>A: symmetrisch und unimodal. B: rechtsschief und unimodal (Gipfel links, Schwanz nach rechts). C: bimodal (Gipfel in der dritten und in der sechsten Klasse).</p>',
     '<div class="bildreihe"><div>A' + bild('histo', w=H3A, breit=170, hoch=100, label='Histogramm A') + '</div><div>B' + bild('histo', w=H3B, breit=170, hoch=100, label='Histogramm B')
     + '</div><div>C' + bild('histo', w=H3C, breit=170, hoch=100, label='Histogramm C') + '</div></div>'),
    ('3b', 2, r'Skizziere ein Histogramm mit sechs Klassen, das linksschief und unimodal ist.',
     r'<p>Zum Beispiel mit den Häufigkeiten \(1;\ 2;\ 4;\ 7;\ 10;\ 6\): Der Gipfel liegt rechts, nach links läuft die Verteilung lang aus.</p>'
     + bild('histo', w=H3L, breit=170, hoch=100, label='Beispiel: linksschief und unimodal'), ''),
    ('3c', 3, r'An einem Kinderkonzert wird das Alter aller Personen im Saal erfasst. Welche Form erwartest du für das Histogramm? Begründe. Was ändert sich, wenn nur die Kinder erfasst werden?',
     r'<p>Bimodal: Im Saal sitzen zwei Gruppen, Kinder (Gipfel etwa bei 5 bis 8 Jahren) und ihre erwachsenen Begleitpersonen (Gipfel etwa bei 35 bis 45 Jahren). Dazwischen, bei den Jugendlichen, liegt ein Tal.</p><p>Nur die Kinder: eine einzige Gruppe, das Histogramm wird unimodal.</p>', ''),
    ('3d', 3, r'Eine Hotline misst die Dauer von 50 Anrufen in Minuten: \([0;\,2[\): 18; \([2;\,4[\): 14; \([4;\,6[\): 9; \([6;\,8[\): 5; \([8;\,10[\): 3; \([10;\,12[\): 1. Beschreibe die Form. Jemand sagt: «Der Gipfel liegt links, also ist die Verteilung linksschief.» Was ist daran falsch?',
     r'<p>Unimodal und rechtsschief: Der Gipfel liegt in der ersten Klasse, nach rechts läuft die Verteilung lang aus.</p><p>Falsch ist die Benennung: Der Name richtet sich nach der Seite des Schwanzes, nicht nach der Seite des Gipfels.</p>', ''),
])
k3 = kapitel(3, 'form', 'Die Form einer Verteilung', 35,
             r'Du beschreibst ein Histogramm mit den Begriffen symmetrisch, rechtsschief, linksschief, unimodal und multimodal und deutest die Form im Sachzusammenhang.',
             ('g4-2-lp-form', 'Die Form einer Verteilung'),
             sim3, ('g4-2-lp-kontrolle-form', 'Kontrollfragen zur Form einer Verteilung'),
             fest3, [uebung('form', 'Welche Form? (Bild)'), uebung('form-tabelle', 'Welche Form? (Zahlen)')],
             auf3, f'<a href="{TA}#typen">Themenseite 4.2, Diagramme charakterisieren</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 152" role="img" aria-label="Oben eine Rangliste mit elf Werten, darunter der Boxplot dieser Werte über einer Achse von 0 bis 15"></svg>
''' + regler('s4', 'w', 'blauer Wert', 0, 14, 1, 6, 'blau') + '''
        <figcaption>Zehn feste Werte und ein blauer. Oben die Rangliste, unten ihr Boxplot. Das blaue Dreieck zeigt den blauen Wert auf der Achse.</figcaption>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Von der Rangliste zum Boxplot</div>
          <p>Ein <b>Boxplot</b> (Kastendiagramm) zeigt fünf Kennzahlen: den kleinsten Wert \(x_{\min}\), das untere Quartil \(Q_1\), den Median, das obere Quartil \(Q_3\) und den grössten Wert \(x_{\max}\).</p>
          <p><b>1.</b> Werte ordnen (Rangliste). <b>2.</b> Median: der mittlere Wert; bei gerader Anzahl die Mitte zwischen den beiden mittleren Werten. <b>3.</b> Quartile: \(Q_1\) ist der Median der unteren Hälfte, \(Q_3\) der Median der oberen Hälfte. Bei ungerader Anzahl gehört der Median selbst zu keiner Hälfte. Taschenrechner und Tabellenkalkulationen bestimmen Quartile zum Teil nach anderen Verfahren und liefern dann leicht andere Werte; hier gilt dieses Verfahren.</p>
          <p>Beispiel: \(0;\ 2;\ 3;\ 3;\ 4;\ 5;\ 5;\ 6;\ 6;\ 7\). Median \(\tfrac{4 + 5}{2} = 4.5\); untere Hälfte \(0;\ 2;\ 3;\ 3;\ 4\), also \(Q_1 = 3\); obere Hälfte \(5;\ 5;\ 6;\ 6;\ 7\), also \(Q_3 = 6\).</p>
          <p><b>Zeichnen:</b> Box von \(Q_1\) bis \(Q_3\), Strich beim Median, Antennen bis \(x_{\min}\) und \(x_{\max}\). <b>Lesen:</b> Die fünf Kennzahlen teilen die Daten in vier Stücke mit je etwa einem Viertel der Werte; in der Box liegt die mittlere Hälfte.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Median und Quartile aus der ungeordneten Urliste ablesen: Zuerst ordnen.</p>
          <p>Bei ungerader Anzahl den Median zu den Hälften zählen.</p>
          <p>Ein langes Stück für «viele Werte» halten: In jedem Stück liegen etwa gleich viele Werte. Lang heisst weit gestreut, kurz heisst dicht beisammen.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 4, r'Neun Personen brauchen für eine Aufgabe (in Minuten): \(12;\ 7;\ 15;\ 9;\ 20;\ 11;\ 7;\ 14;\ 10\). Bestimme die fünf Kennzahlen und zeichne den Boxplot.',
     r'<p>Rangliste: \(7;\ 7;\ 9;\ 10;\ 11;\ 12;\ 14;\ 15;\ 20\). Median: der 5. Wert, \(11\). Untere Hälfte \(7;\ 7;\ 9;\ 10\): \(Q_1 = \tfrac{7 + 9}{2} = 8\). Obere Hälfte \(12;\ 14;\ 15;\ 20\): \(Q_3 = \tfrac{14 + 15}{2} = 14.5\). Kleinster Wert \(7\), grösster Wert \(20\).</p>'
     + bild('box', k=[[7, 8, 11, 14.5, 20]], a=[6, 20, 2], klein=1, name='Zeit [min]', label='Boxplot 7, 8, 11, 14.5, 20'), ''),
    ('4b', 3, r'Lies aus dem Boxplot ab: Wie gross ist der Median? Zwischen welchen Werten liegt die mittlere Hälfte der Daten? In welchem der vier Stücke streuen die Werte am stärksten?',
     r'<p>Median \(8\). Die mittlere Hälfte liegt in der Box, zwischen \(Q_1 = 6\) und \(Q_3 = 13\). Am stärksten streut das oberste Viertel: Die rechte Antenne von \(13\) bis \(20\) ist mit \(7\) das längste Stück.</p>',
     bild('box', k=[list(B4B)], a=[0, 20, 2], klein=1, label='Boxplot über einer Achse von 0 bis 20')),
    ('4c', 3, r'Zwei Klassen A und B haben denselben Test geschrieben (Punktzahlen). Welche Klasse hat den höheren Median? In welcher streuen die Punktzahlen stärker? In welcher Klasse wurde die höchste Punktzahl erreicht?',
     r'<p>Höherer Median: A (\(45\) gegenüber \(40\)). Stärkere Streuung: B, denn die Box ist breiter (\(55 - 30 = 25\) gegenüber \(50 - 35 = 15\)) und der ganze Boxplot länger (\(70 - 10 = 60\) gegenüber \(60 - 20 = 40\)). Höchste Punktzahl: B mit \(70\).</p>',
     bild('box', k=[list(B4CA) + ['A'], list(B4CB) + ['B']], a=[0, 80, 10], klein=5, name='Punkte', label='Zwei Boxplots A und B über einer Achse von 0 bis 80 Punkten')),
    ('4d', 2, r'Jemand sagt: «Die rechte Antenne ist länger als die linke, also liegen rechts mehr Werte.» Was ist daran falsch?',
     r'<p>In jeder Antenne liegt etwa ein Viertel der Werte, unabhängig von ihrer Länge. Eine lange Antenne bedeutet, dass dieses Viertel weit gestreut ist, nicht dass es mehr Werte enthält.</p>', ''),
])
k4 = kapitel(4, 'boxplot', 'Boxplot', 45,
             r'Du bestimmst aus einer Urliste die fünf Kennzahlen (kleinster Wert, unteres Quartil, Median, oberes Quartil, grösster Wert), zeichnest den Boxplot und liest Boxplots.',
             ('g4-2-lp-boxplot', 'Der Boxplot'),
             sim4, ('g4-2-lp-kontrolle-boxplot', 'Kontrollfragen zum Boxplot'),
             fest4, [uebung('fuenfzahlen', 'Median und Quartile'), uebung('boxplot-lesen', 'Boxplot lesen')],
             auf4, f'<a href="{TA}#darstellungen">Themenseite 4.2, Darstellungen</a>; zum freien Ausprobieren mit eigenen Daten die <a href="../simulationen/boxplot.html" target="_blank" rel="noopener">Simulation Boxplot</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 244" role="img" aria-label="Streudiagramm mit 30 Punkten und einem eigenen, hervorgehobenen Punkt; beide Achsen von 0 bis 10"></svg>
''' + '\n'.join([regler('s5', 'm', 'Richtung', -1, 1, 0.25, 0.5, 'orange'), regler('s5', 's', 'Streuung', 0.25, 1.5, 0.25, 0.75, 'orange'),
                 regler('s5', 'x', 'eigener Punkt x', 0, 10, 0.5, 5, 'blau'), regler('s5', 'y', 'eigener Punkt y', 0, 10, 0.5, 5, 'blau')]) + '''
        <figcaption>30 Objekte mit zwei Merkmalen. Orange: was du an der Wolke einstellst. Der Punkt mit Rand ist dein eigener.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Zwei Merkmale, ein Bild</div>
          <p>Werden an jedem Objekt zwei Merkmale erhoben, heissen die Daten <b>bivariat</b>. Im <b>Streudiagramm</b> (Punktwolke) wird jedes Objekt zu einem Punkt \((x \mid y)\).</p>
          <p><b>Positiver Zusammenhang</b>: Die Wolke steigt; je grösser \(x\), desto grösser eher \(y\) (Körpergrösse und Schuhgrösse). <b>Negativer Zusammenhang</b>: Die Wolke fällt (Alter und Preis eines Velos). <b>Kein Zusammenhang</b>: Die Wolke hat keine Richtung.</p>
          <p>Ein Zusammenhang ist noch keine Ursache: Oft steckt eine dritte Grösse dahinter (Eisverkauf und Sonnenbrände hängen beide von der Sonne ab).</p>
          <table class="wertetab"><tr><th>Du willst zeigen</th><th>Diagramm</th></tr>
            <tr><td>Häufigkeiten von Kategorien oder wenigen einzelnen Werten vergleichen</td><td>Balkendiagramm</td></tr>
            <tr><td>Anteile am Ganzen, wenige Kategorien</td><td>Kuchendiagramm</td></tr>
            <tr><td>Form der Verteilung von Daten in Klassen</td><td>Histogramm</td></tr>
            <tr><td>Median und Streuung, auch für mehrere Gruppen</td><td>Boxplot</td></tr>
            <tr><td>Zusammenhang zweier Merkmale</td><td>Streudiagramm</td></tr></table>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Aus einem Zusammenhang eine Ursache machen: «Je mehr Feuerwehrleute, desto grösser der Schaden» heisst nicht, dass die Feuerwehr den Schaden verursacht.</p>
          <p>Einen Punkt falsch lesen: Ein Punkt steht für ein einzelnes Objekt mit seinen zwei Werten, nicht für mehrere Objekte.</p>
          <p>Das Diagramm nach Geschmack wählen statt nach den Daten und der Frage.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 11, [
    ('5a', 3, r'Acht Lernende geben an, wie viele Stunden sie für einen Test gelernt haben, und ihre Punktzahl: \((1 \mid 20);\) \((2 \mid 35);\) \((2 \mid 25);\) \((3 \mid 40);\) \((4 \mid 45);\) \((5 \mid 60);\) \((6 \mid 55);\) \((7 \mid 70)\). Zeichne das Streudiagramm und beschreibe den Zusammenhang.',
     bild('wolke', p=[list(q) for q in P5A], a={'x': [0, 8, 1], 'y': [0, 80, 20], 'xn': 'Lernzeit [h]', 'yn': 'Punkte'}, label='Streudiagramm der acht Wertepaare')
     + r'<p>Die Wolke steigt von links unten nach rechts oben: ein positiver Zusammenhang. Wer länger gelernt hat, hat eher mehr Punkte.</p>', ''),
    ('5b', 2, r'Im Streudiagramm von 5a: Was bedeutet der Punkt \((5 \mid 60)\)? Eine neunte Person hat \(6\) Stunden gelernt und \(30\) Punkte erreicht. Passt ihr Punkt zur Wolke?',
     r'<p>\((5 \mid 60)\): Eine Person hat \(5\) Stunden gelernt und \(60\) Punkte erreicht. Der Punkt \((6 \mid 30)\) passt nicht: Er liegt weit unter den anderen Punkten mit ähnlicher Lernzeit (\(55\) bis \(70\) Punkte) und fällt aus der Wolke.</p>', ''),
    ('5c', 3, r'Bei Kindern einer Primarschule zeigt sich: Je grösser die Schuhgrösse, desto besser können sie lesen. Welcher Zusammenhang ist das? Macht eine grössere Schuhgrösse zu einer besseren Leserin oder einem besseren Leser? Begründe.',
     r'<p>Ein positiver Zusammenhang. Eine Ursache ist er nicht: Beide Merkmale hängen von einer dritten Grösse ab, dem Alter. Ältere Kinder haben grössere Füsse und sind im Lesen geübter.</p>', ''),
    ('5d', 3, r'Welches Diagramm passt? (1) Die Sitzanteile von vier Parteien in einem Parlament. (2) Die Form der Verteilung von 200 gemessenen Reaktionszeiten. (3) Trainingsstunden pro Woche und Laufzeit über \(5\,\mathrm{km}\) von 30 Personen.',
     r'<p>(1) Kuchendiagramm: Anteile am Ganzen, wenige Kategorien. (2) Histogramm: ein stetiges Merkmal, gefragt ist die Form. (3) Streudiagramm: zwei Merkmale je Person, gefragt ist der Zusammenhang.</p>', ''),
])
k5 = kapitel(5, 'streudiagramm', 'Streudiagramm und Diagrammwahl', 40,
             r'Du stellst zwei Merkmale im Streudiagramm dar, beschreibst den Zusammenhang, unterscheidest ihn von einer Ursache und entscheidest, welches Diagramm zu welchen Daten passt.',
             ('g4-2-lp-streudiagramm', 'Streudiagramm und Diagrammwahl'),
             sim5, ('g4-2-lp-kontrolle-streudiagramm', 'Kontrollfragen zu Streudiagramm und Diagrammwahl'),
             fest5, [uebung('zusammenhang', 'Welcher Zusammenhang?'), uebung('diagrammwahl', 'Welches Diagramm passt?')],
             auf5, f'<a href="{TA}#theorie">Themenseite 4.2, Bivariate Daten</a> und <a href="{TA}#zusammenfassung">Zusammenfassung</a>', komp='K3, K4')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Vorab</span><span class="abz abz-gf">GF 1.2 und 4.1</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Werte ordnen, Anteile in Prozent angeben, Prozentwerte von 360 berechnen, Intervalle lesen. Wenn das wackelt: <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet 1.2, Zahlen und Grundoperationen</a>; zu Urliste und Rangliste <a href="../grundlagen/g4-1-grundlagen.html">Teilgebiet 4.1, Grundlagen der Datenanalyse</a>.</p>
      ''' + clipkarte('g1-2-zahlformen', 'Zahlformen: Bruch, Dezimalzahl, Prozent, Promille') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Ordne zur Rangliste und gib die Anzahl der Werte \(n\) an: \(8;\ 3;\ 11;\ 6;\ 3;\ 9;\ 5\).',
     r'<p>\(3;\ 3;\ 5;\ 6;\ 8;\ 9;\ 11\); \(n = 7\).</p><p class="komm">Ranglisten braucht Kapitel 4.</p>', ''),
    ('0b', 2, r'Schreib als Prozent: 9 von 36; 21 von 60.',
     r'<p>\(\tfrac{9}{36} = 0.25 = 25\,\%\); \(\tfrac{21}{60} = 0.35 = 35\,\%\).</p><p class="komm">Anteile braucht Kapitel 1.</p>', ''),
    ('0c', 2, r'Berechne: \(5\,\%\) von \(360\); \(45\,\%\) von \(360\).',
     r'<p>\(0.05 \cdot 360 = 18\); \(0.45 \cdot 360 = 162\).</p><p class="komm">So entstehen in Kapitel 1 die Winkel im Kuchendiagramm.</p>', ''),
    ('0d', 2, r'Welche der Zahlen \(5\), \(6.5\) und \(8\) liegen im Intervall \([5;\,8[\)?',
     r'<p>\(5\) und \(6.5\). Die linke Grenze \(5\) gehört dazu, die rechte Grenze \(8\) nicht.</p><p class="komm">So sind in Kapitel 2 die Klassen gebaut.</p>', ''),
    ('0e', 2, r'Welche Zahl liegt genau in der Mitte zwischen \(6\) und <span class="nb">\(9\)?</span> Wo liegt der Punkt \((4 \mid 3)\) im Koordinatensystem?',
     r'<p>\(\tfrac{6 + 9}{2} = 7.5\). Der Punkt \((4 \mid 3)\) liegt \(4\) Einheiten rechts vom Ursprung und \(3\) Einheiten darüber.</p><p class="komm">Die Mitte braucht Kapitel 4, den Punkt Kapitel 5.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Teilgebiete, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/diagramme/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 4.2 · Kapitel 1–5</span><span class="zeit">≈ 35 min · 26 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Begründungen. Du brauchst Lineal und Geodreieck; ein Taschenrechner ist erlaubt.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>23 – 26 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>18 – 22 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 17 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 3; G4 → 4; G5 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g4-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/diagramme.html">Lernpfad 4.2 Diagramme</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Diagramme, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/diagramme/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm Lineare Gleichungen,
     Muster vom Leitprogramm Datenanalyse: Grundlagen (GF 4.1), auf das dieses im Lernweg folgt.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 4.2 «Diagramme» der Datenanalyse — Kompetenzen wörtlich wie in der RLP-Box
     der Themenseite grundlagen/g4-2-diagramme.html:
       K1  «univariate Daten charakterisieren (kategorial, diskret, stetig), ordnen, klassieren (Rangliste, Klasseneinteilung)
            und visualisieren (Balkendiagramm, Kuchendiagramm, Histogramm, Boxplot)»
       K2  «Diagramme charakterisieren und interpretieren (symmetrisch, schief, unimodal, multimodal)»
       K3  «bivariate Daten charakterisieren, visualisieren und interpretieren»
       K4  «entscheiden, wann welches Diagramm angemessen ist»

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 | 1 (charakterisieren; Balken- und Kuchendiagramm) | 1a–1d | G1
       K1 | 2 (klassieren; Histogramm) | 2a–2d | G2
       K1 | 4 (ordnen; Boxplot) | 4a–4d | G4
       K2 | 3 | 3a–3d | G3
       K3 | 5 | 5a–5c | G5
       K4 | 1 (Balken oder Kuchen, Achsenanfang), 5 (alle fünf Diagramme) | 1d, 5d | G1d, G5d
     Der Boxplot steht im RLP ausdrücklich bei 4.2 (K1), nicht bei 4.3: Kapitel 4 bestimmt darum Median und Quartile so
     weit, wie der Boxplot sie braucht — wie der Clip «Boxplot erstellen» der Themenseite 4.2.

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 1.2, 4.1 | g1-2-zahlformen (Themenseite 1.2) | — | — | — | 10
       1 | Merkmalstyp, absolute und relative Häufigkeit, Balken- und Kuchendiagramm | K1, K4 | g4-2-lp-haeufigkeit, -kontrolle-haeufigkeit | Simulation «Vom Zählen zum Diagramm», 8 Aufgaben | Verkehrsmittel (Themenseite, Kuchendiagramm; eigene Zahlen 8, 6, 4, 2) | Zahl = diskret, Prozent = Grad, Achse nicht ab 0 | 40
       2 | Klassen [a; b[, auszählen, Histogramm, Faustregel | K1 | g4-2-lp-klassen, -kontrolle-klassen | Simulation «Klassen bilden», 7 Aufgaben | 60 Körpergrössen (Themenseite, Animation «Klassenbreite») | Grenzwert in die falsche Klasse, Lücken im Histogramm | 40
       3 | Form: symmetrisch, schief, unimodal, multimodal | K2 | g4-2-lp-form, -kontrolle-form | Simulation «Form einer Verteilung», 7 Aufgaben | Wartezeiten, leichter Test, Kinder und Erwachsene (Themenseite, «Diagramme charakterisieren») | nach dem Gipfel statt nach dem Schwanz benennen | 35
       4 | Fünf Kennzahlen, Boxplot zeichnen und lesen | K1 | g4-2-lp-boxplot, -kontrolle-boxplot | Simulation «Ein Wert im Boxplot», 7 Aufgaben | Lernzeiten (Themenseite, Boxplot; eigene Zahlen) | ungeordnet rechnen, Median zu den Hälften zählen, lang = viele | 45
       5 | Streudiagramm, Zusammenhang, Ursache, Diagrammwahl | K3, K4 | g4-2-lp-streudiagramm, -kontrolle-streudiagramm | Simulation «Punktwolke», 7 Aufgaben | Körpergrösse und Schuhgrösse; Eis und Sonnenbrand (Themenseite, «Bivariate Daten») | Zusammenhang = Ursache | 40
       Gesamttest | 25
     Zeiten: 10 + 40 + 40 + 35 + 45 + 40 + 35 = 245 min (≈ 5 Lektionen à 45 min). Clips: 10 eigene + 1 der Themenseite 1.2.
     Punkte: Vortest 10, Kapitel 12 · 11 · 11 · 12 · 11, Gesamttest 24 (G1 5, G2 5, G3 4, G4 5, G5 5).

     Kern: K1–K4. Keine Vertiefung.
     Bewusst weggelassen:
       Ausreisserregel am Boxplot (1.5 · QD) und die Quartilsdifferenz als Mass → Themenseite 4.2, Abschnitt «Darstellungen»,
         und Teilgebiet 4.3 (Streumasse). Hier reichen die Antennen bis zum kleinsten und grössten Wert.
       Mittelwert, Modus, Vergleich Mittelwert–Median bei Schiefe, Standardabweichung → Teilgebiet 4.3.
       Stichprobe, Urliste erheben, Rang, Tabellenkalkulation, Datenqualität → Teilgebiet 4.1 (eigenes Leitprogramm).
       Nichtlinearer Zusammenhang, Stärke des Zusammenhangs als Zahl → Themenseite 4.2, «Bivariate Daten».
       Letzte Klasse beidseitig geschlossen (Themenseite, A2), Piktogramme und 3D-Verzerrung → Themenseite.

     Konventionen wie auf der Themenseite: Dezimalpunkt; Listen mit Strichpunkt; absolute Häufigkeit h_i, relative h_i/n;
     Klassen halboffen [a; b[, die letzte geschlossen [a; b]; Faustregel k ≈ √n; α_i = h_i/n · 360°; Quartile als Mediane der Hälften, bei ungeradem n
     ohne den Median; Schiefe nach der Seite des Schwanzes; Begriffe Balkendiagramm, Kuchendiagramm (Kreisdiagramm),
     Histogramm, Boxplot (Kastendiagramm), Streudiagramm (Punktwolke).
     Bewusst anders als auf der Themenseite: Du-Form ohne «wir»; «Balkendiagramm» durchgehend (die Themenseite sagt in
     Lernzielen und Mini-Check auch «Säulendiagramm»); «Antennen» wie in den Clips der Themenseite (im Text dort «Whisker»).
     Farben: Daten blau, Eingestelltes orange, Ergebnis grün, Täuschung und Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten
     → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/diagramme/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Diagramme</h1>
      <p class="unter">Zuschauen, ausprobieren, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 245 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 4.2</span>
    </div>
  </div>
</header>

<div class="huelle">
<div class="raster">

  <nav class="schiene" aria-label="Kapitelnavigation">
    <h2 id="ablauf">Ablauf</h2>
    <p class="lekt">Vorab</p>
    <ol>
      <li><a href="#k0"><span class="nr">0</span><span>Vorwissen</span></a></li>
    </ol>
    <p class="lekt">Kapitel</p>
    <ol>
      <li><a href="#k1"><span class="nr">1</span><span>Häufigkeit</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Histogramm</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Form</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Boxplot</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Streudiagramm</span></a></li>
    </ol>
    <p class="lekt">Abschluss</p>
    <ol>
      <li><a href="#gesamttest"><span class="nr">✓</span><span>Gesamttest</span></a></li>
    </ol>
    <div class="fortschritt">
      <div class="balken"><i id="balken-fuellung"></i></div>
      <p id="fortschritt-text">0 von 6 Aufgabenblöcken bearbeitet</p>
      <button type="button" id="fortschritt-reset">zurücksetzen</button>
    </div>
  </nav>

  <main class="inhalt">

    <div class="duo">
      <details class="anleitung">
        <summary><h2 id="so-arbeitest-du">So arbeitest du</h2></summary>
        <ol>
          <li><b>① Clip</b> anschauen.</li>
          <li><b>② Tüfteln:</b> Du ziehst an den Reglern und löst die Aufgaben der Leiste. Sie zeigt ✓, sobald es stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 4.2:</p>
        <ul>
          <li><b>K1</b> univariate Daten charakterisieren (kategorial, diskret, stetig), ordnen, klassieren (Rangliste, Klasseneinteilung) und visualisieren (Balkendiagramm, Kuchendiagramm, Histogramm, Boxplot) — Kapitel 1, 2 und 4</li>
          <li><b>K2</b> Diagramme charakterisieren und interpretieren (symmetrisch, schief, unimodal, multimodal) — Kapitel 3</li>
          <li><b>K3</b> bivariate Daten charakterisieren, visualisieren und interpretieren — Kapitel 5</li>
          <li><b>K4</b> entscheiden, wann welches Diagramm angemessen ist — Kapitel 1 und 5</li>
        </ul>
        <p class="rlp-quelle">Diagramme zeichnest du auf Papier, mit Lineal und Geodreieck: Die Simulationen zeigen, wie ein Diagramm auf die Daten reagiert, sie ersetzen das Zeichnen nicht.</p>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''#darstellungen">Themenseite 4.2</a> und in Teilgebiet 4.3: Ausreisser im Boxplot, Mittelwert und Streumasse. Stichprobe, Urliste und Datenqualität: Teilgebiet 4.1.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Diagramme · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 40 · K3 35 · K4 45 · K5 40 · Gesamttest 35 = 245 min
assert 10 + 40 + 40 + 35 + 45 + 40 + 35 == 245
js = open(SP + 'seite.js').read()
assert js.count('/*SPERRE*/') == 1
js = js.replace('/*SPERRE*/', '\n      ' + ',\n      '.join(', '.join("'%s'" % s for s in SPERRE[a:a + 4]) for a in range(0, len(SPERRE), 4)) + '\n    ')
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(SPERRE), 'gesperrte Schlüssel')
