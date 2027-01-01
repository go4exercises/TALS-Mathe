"""Baut leitprogramme/datenanalyse-grundlagen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/datenanalyse-grundlagen/seite.py

Leitprogramm zur Themenseite GF 4.1 (grundlagen/g4-1-grundlagen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf
kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen localStorage-Schlüsseln
(lp-datenanalyse-grundlagen-thema, lp-datenanalyse-grundlagen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Die Sperrliste der Zufallsübungen entsteht hier aus der
Liste FEST (alle festen Aufgaben der Seite, der Clips, der PDFs und der Themenseite) und wird in seite.js eingesetzt.
Danach Pre-Flight und python3 scripts/build-seo.py (Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/datenanalyse-grundlagen.html'
NAME = 'Datenanalyse: Grundlagen'
MARKE_CSS = '\n/* ════════ Datenanalyse: Grundlagen'
MARKE_JS = '<script>\n/* Leitprogramm Datenanalyse: Grundlagen —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
    j = alt.index(MARKE_JS)
else:                                                          # erster Lauf: Gerüst vom jüngsten Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Lineare Gleichungen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    assert 'lp-lineare-gleichungen-' in alt
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-datenanalyse-grundlagen-')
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
/* ════════ Datenanalyse: Grundlagen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Lineare Gleichungen. Eigene Bilder:
   Punktfeld der Schule (Simulationen 1 und 4), Wertkarten (Simulation 2), Tabellenblatt (Simulation 3).
   Farben: Grundgesamtheit und Daten blau, Stichprobe und Rang bzw. k orange, Ergebnisse grün, Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:520px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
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
/* Punktfeld: eine Person ein Kreis */
.sim .pers{fill:var(--karte);stroke:var(--blau);stroke-width:1.3}
.sim .pers.drin{fill:var(--orange);stroke:var(--orange)}
.sim .pers.aussen{stroke:var(--linie)}
.sim .pers.velo{fill:var(--blau)}
.sim .ring{fill:none;stroke:var(--orange);stroke-width:2}
.sim .tipp{fill:none;stroke:var(--tinte);stroke-width:1.6}
.sim .kl-name{font-family:var(--sans);font-size:8.5px;fill:var(--tinte-2)}
#sim1 svg{cursor:pointer;touch-action:manipulation}
/* Wertkarten */
.sim .karte{fill:var(--papier);stroke:var(--tinte-2);stroke-width:1.1}
.sim .karte.blau{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.sim .k-zahl{font-family:var(--sans);font-size:13px;text-anchor:middle;fill:var(--tinte)}
.sim .k-zahl.blau{fill:var(--blau);font-weight:700}
.sim .rang{font-family:var(--sans);font-size:12px;text-anchor:middle;fill:var(--tinte-2)}
.sim .rang.aktiv{fill:var(--orange);font-weight:700}
.sim .k-rahmen{fill:none;stroke:var(--orange);stroke-width:2.2}
.sim .rl-titel{font-family:var(--sans);font-size:12px;fill:var(--tinte-2)}
.sim .rl-titel.rang-wort{fill:var(--orange)}
.sim .rl-weg{stroke:var(--blau);stroke-width:1;stroke-dasharray:3 3}
/* Streifen 0 … 100 % */
.sim .st-achse{stroke:var(--tinte-2);stroke-width:1.2}
.sim .st-zahl{font-family:var(--sans);font-size:9px;text-anchor:middle;fill:var(--tinte-2)}
.sim .st-wahr{stroke:var(--gruen);stroke-width:2.4}
.sim .st-wahr-text{font-family:var(--sans);font-size:9px;fill:var(--gruen);font-weight:700}
.sim .st-zug{fill:var(--orange);opacity:.55}
.sim .st-zug.neu{opacity:1;stroke:var(--tinte);stroke-width:1}
/* Tabellenblatt */
.tabkalk{display:flex;flex-wrap:wrap;gap:12px 26px;justify-content:center;align-items:flex-start;margin:8px 0 12px}
.blatt{border-collapse:collapse;font-family:var(--sans);font-size:.86rem}
.blatt th{font-weight:400;color:var(--tinte-2);padding:2px 8px;font-size:.74rem;background:var(--papier-2);border:1px solid var(--linie)}
.blatt td{border:1px solid var(--linie);padding:2px 10px;min-width:4.4em;height:1.75em}
.blatt td + td{text-align:center}
.blatt td.kopf{font-weight:700}
.blatt td.im-bereich{background:var(--blau-hell);border-color:var(--blau-rand)}
.blatt td.wert{color:var(--blau);font-weight:700}
.blatt td.text{font-style:italic;color:var(--tinte-2)}
.formeln{display:flex;flex-direction:column;gap:9px;font-family:var(--sans);font-size:.88rem;min-width:0;padding-top:1.6em}
.fz{display:flex;gap:12px;align-items:center;justify-content:space-between}
.fz code{font-family:var(--mono);font-size:.84rem;white-space:nowrap}
.fz .erg{min-width:3.4em;text-align:center;padding:2px 8px;border-radius:6px;background:var(--gruen-hell);border:1px solid var(--gruen-rand);color:var(--gruen);font-weight:700}
.fz .erg.fehler{background:var(--rot-hell);border-color:var(--rot-rand);color:var(--rot);font-size:.8rem}
.fz-hinweis{font-size:.8rem;color:var(--tinte-2);margin:0;max-width:22em}
.formelliste{margin:8px 0 10px;padding-left:1.2em}
.formelliste li{margin:5px 0}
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 4.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TA = '../grundlagen/g4-1-grundlagen.html'
T = '\u202f'                      # schmales Leerzeichen in Tausendern (12 000)

# ------------------------------------------------------------------ Feste Aufgaben → Sperrliste
# Alles, was irgendwo fest steht (Clips, Simulationen, Festhalten, Kapitelaufgaben, Vortest, Gesamttest, Themenseite),
# damit keine Zufallsübung dieselben Zahlen bringt (HOWTO §15). Schlüssel wie in seite.js (T.schl).
FEST = {
    # (Umfang, Teil): Anteil und Rücklauf
    'pn': [(240, 60), (240, 20), (240, 30), (240, 240), (240, 40), (20, 5), (240, 96),        # Simulationen 1 und 4
           (5200, 400), (2000, 50), (100, 40), (10, 9), (20, 9),                               # Clips
           (12000, 150), (840, 105), (840, 168), (600, 150), (180, 153),                       # Kapitelaufgaben 1a, 1b, 4b, 4a
           (60, 18), (300, 45), (8, 7), (240, 36), (1200, 30), (24, 9),                        # Vortest
           (3600, 540), (3600, 720), (900, 108), (108, 81), (900, 90), (8, 1), (6, 4), (60, 27), (88, 22),                  # Gesamttest G1, G4; Aufgabe 4f; Festhalten 1
           (25, 18), (600, 30), (4200, 200)],                                                 # Themenseite
    # Urlisten (für die Rang-Übungen zählt die sortierte Liste)
    'li': [[3, 5, 2, 4, 6, 3, 0, 7, 4, 5], [12, 7, 9, 15, 7, 10], [11.8, 12.4, 11.5, 13.0, 12.1],
           [11.8, 12.4, 11.5, 13.0, 12.1, 11.2], [6, 2, 9, 5.5, 4, 7, 2, 5, 8, 4],
           [4.35, 3.90, 4.62, 4.10, 3.90, 4.48, 4.21], [2, 3, 4, 5, 5, 5, 8], [1, 1, 2, 4, 6],
           [14, 9, 17, 12, 9, 20, 15, 12, 9], [2.35, 2.4, 2.08, 2.3, 2.19], [17, 19, 16, 18, 17, 20, 16],
           [7.5, 6, 8, 6.5, 7, 6, 9, 8.5], [17, 19, 21, 18, 17, 20, 16], [14.2, 13.8, 15.1, 13.5, 14.0, 14.7, 13.9, 15.6, 14.2, 13.8]],
    # Tabellenspalten in Zellenreihenfolge
    'tb': [[3, 5, 2, 4, 6, 3], [3, 5, 7, 4, 6, 3], [3, 5, 7, 4, 6, 3, 1], [8, 5, 3, 9, 3], [8, 5, 3, 9, 3, 1], [8, 2, 3, 9, 3],
           [3, 5, 2, 4, 6, 3, 1, 7], [17, 19, 16, 18, 17, 20, 16], [7.5, 6, 8, 6.5, 7, 6, 9, 8.5], [17, 19, 21, 18, 17, 20, 16]],
    # (erste Zeile, Anzahl Werte): Bereich
    'br': [(2, 5), (2, 6), (2, 7), (2, 8), (2, 22), (2, 25), (2, 40), (3, 8), (1, 41)],
}
g = lambda v: '%g' % v
SPERRE = (['pn|%d|%d' % p for p in FEST['pn']] + ['li|' + ' '.join(g(v) for v in sorted(l)) for l in FEST['li']]
          + ['tb|' + ' '.join(g(v) for v in l) for l in FEST['tb']] + ['br|%d|%d' % b for b in FEST['br']])
assert len(SPERRE) == len(set(SPERRE)), 'feste Aufgaben doppelt: ' + str([s for s in SPERRE if SPERRE.count(s) > 1])

# Rechenproben zu den festen Aufgaben (jede Zahl der Seite steht hier einmal nachgerechnet)
assert sorted([2.35, 2.4, 2.08, 2.3, 2.19]) == [2.08, 2.19, 2.3, 2.35, 2.4]
assert (18 / 60, 45 / 300, 7 / 8, 0.15 * 240, 0.025 * 1200, 9 / 24, 23 - 2 + 1) == (0.3, 0.15, 0.875, 36, 30, 0.375, 22)
assert (105 / 840, 0.2 * 840, 150 / 600, 540 / 3600, 108 / 900, 0.85 * 180) == (0.125, 168, 0.25, 0.15, 0.12, 153)
_w = sorted([4.35, 3.90, 4.62, 4.10, 3.90, 4.48, 4.21])
assert len(_w) == 7 and _w.index(4.21) + 1 == 4 and _w[5] == 4.48
_a = sorted([17, 19, 16, 18, 17, 20, 16])
assert (len(_a), _a[0], _a[1], _a[3], _a[6]) == (7, 16, 16, 17, 20)
_a2 = sorted([17, 19, 21, 18, 17, 20, 16])                 # 3f: B4 von 16 auf 21
assert (len(_a2), _a2[0], _a2[1], _a2[3]) == (7, 16, 17, 18)
_u = [14, 9, 17, 12, 9, 20, 15, 12, 9]
_s = sorted(_u)
assert (len(_u), _s.index(14) + 1, _s[2], _s.index(17) + 1, _u.index(17) + 1) == (9, 6, 9, 8, 3) and _s == [9, 9, 9, 12, 12, 14, 15, 17, 20]
assert (_u.index(14) + 1, _u[2]) == (1, 17) and sum(1 for v in _u if v < 15) == 6 and _s.index(15) + 1 == 7   # G2: Nicht-Ordnen fällt auf
_b = [7.5, 6, 8, 6.5, 7, 6, 9, 8.5]                        # G3: B3:B10
assert (len(_b), sorted(_b)[3], sorted(_b)[7], _b[3]) == (8, 7, 9, 6.5)
_b2 = sorted(v for i, v in enumerate(_b) if i != 3)        # B6 enthält «6.5 h» (Text)
assert (len(_b2), _b2[3]) == (7, 7.5)
assert 0.2 * 3600 - 540 == 180 and 81 / 108 == 0.75 and 1 / 8 == 0.125 and round(4 / 6, 3) == 0.667 and 27 / 60 == 0.45
assert sum([16, 14, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2]) == 96 and 96 / 240 == 0.4 and 16 / 20 == 0.8 and 2 / 20 == 0.1

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Grundgesamtheit <select class="sim-wahl" aria-label="Grundgesamtheit">
          <option value="schule" selected>ganze Schule (12 Klassen)</option>
          <option value="klasse">nur Klasse 1</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 250" role="img" aria-label="Eine Schule mit 12 Klassen zu je 20 Lernenden; jede Person ein Kreis, die Stichprobe ist orange gefüllt"></svg>
        <p class="sim-info" data-rolle="info" aria-live="polite"></p>
''' + regler('s1', 'n', 'Stichprobenumfang n', 5, 240, 5, 40, 'orange') + '''
        <div class="sim-knoepfe"><button type="button" class="neu-ziehen">neu ziehen</button></div>
        <figcaption>Blau umrandet: Grundgesamtheit mit dem Umfang <i>N</i>. Orange gefüllt: Stichprobe mit dem Umfang <i>n</i>. Merkmal beim Antippen: Schulweg in Minuten.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Wer, was, welcher Wert</div>
          <p>Die <b>Grundgesamtheit</b> ist die Menge aller Objekte, über die eine Aussage gelten soll. Die <b>Stichprobe</b> ist die Teilmenge der Grundgesamtheit, an der tatsächlich gemessen wird. Der <b>Stichprobenumfang</b> \(n\) ist die Anzahl der Objekte in der Stichprobe; der Umfang der Grundgesamtheit heisst in diesem Leitprogramm \(N\).</p>
          <p>Jedes einzelne Objekt ist ein <b>Merkmalsträger</b>. Die Eigenschaft, die gemessen oder erfragt wird, heisst <b>Merkmal</b>; der Wert bei einem Merkmalsträger heisst <b>Ausprägung</b>.</p>
          <p>Beispiel der Themenseite: Grundgesamtheit «alle BM-Lernenden in der Schweiz», Stichprobe eine Klasse mit \(n = 22\); Merkmalsträger Anna, Merkmal Lernzeit pro Woche, Ausprägung \(3\,\mathrm{h}\).</p>
          <p>Welchen <b>Anteil</b> der Grundgesamtheit die Stichprobe umfasst, sagt der Quotient: \(22\) von \(88\) Lernenden sind \(\tfrac{22}{88} = 0.25 = 25\,\%\).</p>
          <p>Was Grundgesamtheit ist, legt die <b>Fragestellung</b> fest: Interessiert nur die eine Klasse, sind ihre \(22\) Lernenden selbst die Grundgesamtheit.</p>
          <p>Wird niemand ausgelassen, ist es eine <b>Vollerhebung</b>: Alle Objekte der Grundgesamtheit werden gemessen, \(n = N\). Von einer Stichprobe spricht man, wenn nur ein Teil ausgewählt wird.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Befragten für die Grundgesamtheit halten: «\(400\) wurden befragt» nennt \(n\), nicht die Grundgesamtheit.</p>
          <p>Antworten statt Personen zählen: Beantworten \(35\) Personen je \(4\) Fragen, ist \(n = 35\), nicht \(140\).</p>
          <p>Merkmal und Ausprägung verwechseln: «Länge» ist das Merkmal, «\(24.8\,\mathrm{mm}\)» eine Ausprägung.</p>
        </div>
      </div>'''
assert 22 / 88 == 0.25
auf1 = test('t1', 'Aufgaben · Kapitel 1', 11, [
    ('1a', 4, f'Ein Online-Händler verschickt an einem Tag 12{T}000 Pakete. 150 davon werden herausgegriffen und gewogen. Nenne Grundgesamtheit, Stichprobe, Stichprobenumfang, Merkmalsträger, Merkmal und eine mögliche Ausprägung.',
     f'<p>Grundgesamtheit: die 12{T}000 Pakete dieses Tages. Stichprobe: die 150 gewogenen Pakete, \\(n = 150\\). Merkmalsträger: ein einzelnes Paket. Merkmal: das Gewicht. Ausprägung: zum Beispiel \\(2.4\\,\\mathrm{{kg}}\\).</p>', ''),
    ('1b', 3, r'An einer Schule mit 840 Lernenden werden 105 befragt. Welchen Anteil der Grundgesamtheit umfasst die Stichprobe? Wie gross müsste \(n\) sein, damit es \(20\,\%\) sind?',
     r'<p>\(\tfrac{105}{840} = 0.125 = 12.5\,\%\). Für \(20\,\%\): \(n = 0.2 \cdot 840 = 168\).</p>', ''),
    ('1c', 2, r'Eine Werkstatt hat 14 Maschinen. Der Leiter notiert für jede die Betriebsstunden des letzten Monats. Nenne eine Fragestellung, bei der das eine Vollerhebung ist, und eine, bei der die 14 Maschinen eine Stichprobe sind.',
     r'<p>Vollerhebung: «Wie lange liefen die Maschinen dieser Werkstatt?» Dann sind die 14 die Grundgesamtheit, und keine wird ausgelassen. Stichprobe: «Wie lange laufen Maschinen dieses Typs in der ganzen Branche?» Dann sind die 14 nur ein Teil der Grundgesamtheit.</p><p class="komm">Ob eine einzelne Werkstatt dafür eine gute Stichprobe ist, klärt Kapitel 4.</p>', ''),
    ('1d', 2, r'In einer Meldung steht nur: «1000 Personen wurden gefragt, ob sie mit dem öffentlichen Verkehr zufrieden sind.» Welchen der Begriffe dieses Kapitels kannst du mit einer Zahl angeben, welcher fehlt in der Meldung ganz?',
     r'<p>Angeben lässt sich der Stichprobenumfang: \(n = 1000\). Es fehlt die Grundgesamtheit: Die Meldung sagt nicht, über wen die Aussage gelten soll, etwa über die Bevölkerung einer Stadt oder eines Kantons. Ohne sie lässt sich das Ergebnis nicht einordnen.</p>', ''),
])
k1 = kapitel(1, 'stichprobe', 'Grundgesamtheit, Stichprobe, Merkmal', 40,
             r'Du unterscheidest Grundgesamtheit und Stichprobe, gibst den Stichprobenumfang \(n\) an und benennst Merkmalsträger, Merkmal und Ausprägung.',
             ('g4-1-lp-stichprobe', 'Grundgesamtheit, Stichprobe, Merkmal'),
             sim1, ('g4-1-lp-kontrolle-stichprobe', 'Kontrollfragen zu Grundgesamtheit und Stichprobe'),
             fest1, [uebung('anteil', 'Stichprobe und Anteil'), uebung('begriffe', 'Welcher Begriff?')],
             auf1, f'<a href="{TA}#definition">Themenseite 4.1, Definitionen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 168" role="img" aria-label="Urliste mit zehn Werten, darunter dieselben Werte der Grösse nach geordnet als Rangliste mit den Rängen 1 bis 10"></svg>
''' + regler('s2', 'w', 'blauer Wert', 0, 10, 0.5, 5.5, 'blau') + '\n' + regler('s2', 'k', 'Rang k', 1, 10, 1, 4, 'orange') + '''
        <figcaption>Oben die Urliste, unten die Rangliste. Die gestrichelte Linie zeigt, wohin der blaue Wert wandert.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Urliste, Rangliste, Rang</div>
          <p>Die <b>Urliste</b> ist die rohe, unsortierte Liste der erhobenen Werte, in der Reihenfolge der Erhebung. Der Stichprobenumfang \(n\) zählt alle Werte der Urliste, einen je Merkmalsträger, doppelte mitgezählt.</p>
          <p>Der Grösse nach geordnet, vom kleinsten zum grössten, wird daraus die <b>Rangliste</b>. Der <b>Rang</b> eines Werts ist seine Position darin: Der kleinste Wert hat Rang \(1\), der grösste Rang \(n\).</p>
          <p>Urliste \(3;\ 5;\ 2;\ 4;\ 6;\ 3;\ 0;\ 7;\ 4;\ 5\) mit \(n = 10\) gibt die Rangliste \(0;\ 2;\ 3;\ 3;\ 4;\ 4;\ 5;\ 5;\ 6;\ 7\). Der Wert \(6\) hat Rang \(9\).</p>
          <p><b>Gleiche Werte:</b> In diesem Lehrmittel gilt die Vereinbarung, dass sie aufeinanderfolgende, verschiedene Ränge belegen. Die beiden Dreien haben Rang \(3\) und Rang \(4\). So bleibt der Rang die Position in der Rangliste.</p>
          <p class="komm">Das ist eine Vereinbarung: Manche Bücher und Programme geben gleichen Werten denselben Rang.</p>
          <p>Hat ein Wert Rang \(k\), stehen \(k - 1\) Werte vor ihm und \(n - k\) Werte nach ihm.</p>
          <p>Ränge gibt es nur für Werte, die sich der Grösse nach ordnen lassen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Platz in der Urliste für den Rang halten: Der Rang zählt in der Rangliste.</p>
          <p>Rang und Wert verwechseln: Der Wert \(0\) hat Rang \(1\).</p>
          <p>Gleiche Werte nur einmal zählen, beim Rang oder bei \(n\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 11, [
    ('2a', 4, r'Weitsprung, Weiten in Metern, in der Reihenfolge der Sprünge: \(4.35;\ 3.90;\ 4.62;\ 4.10;\ 3.90;\ 4.48;\ 4.21\). Gib \(n\) an, schreib die Rangliste auf und bestimme den Rang von \(4.21\) sowie den Wert mit Rang \(6\).',
     r'<p>\(n = 7\). Rangliste: \(3.90;\ 3.90;\ 4.10;\ 4.21;\ 4.35;\ 4.48;\ 4.62\). Der Wert \(4.21\) hat Rang \(4\). Rang \(6\) hat der Wert \(4.48\).</p>', ''),
    ('2b', 2, r'In einer Stichprobe mit \(n = 15\) hat ein Wert Rang \(12\). Wie viele Werte stehen in der Rangliste vor ihm, wie viele nach ihm?',
     r'<p>Vor ihm \(12 - 1 = 11\), nach ihm \(15 - 12 = 3\). Probe: \(11 + 1 + 3 = 15\).</p>', ''),
    ('2c', 2, r'Rangliste: \(2;\ 3;\ 4;\ 5;\ 5;\ 5;\ 8\). Welche Ränge belegt der Wert \(5\)? Welcher Wert hat Rang \(7\)?',
     r'<p>Die drei Fünfen belegen die Ränge \(4\), \(5\) und \(6\). Rang \(7\) hat der Wert \(8\).</p>', ''),
    ('2d', 2, r'Jemand gibt dir nur die Rangliste \(1;\ 1;\ 2;\ 4;\ 6\). Was weisst du über die Erhebung noch, was ist verloren?',
     r'<p>Erhalten sind alle Werte und \(n = 5\). Verloren ist die Reihenfolge der Erhebung: Welcher Wert zuerst kam, lässt sich aus der Rangliste nicht zurückgewinnen.</p>', ''),
    ('2e', 1, r'In einer Umfrage wird die Augenfarbe notiert. Warum lässt sich daraus keine Rangliste bilden?',
     r'<p>Augenfarben haben keine Grösse: Es gibt kein «kleiner» oder «grösser», nach dem sich ordnen liesse. Ohne Ordnung gibt es keinen Rang.</p>', ''),
], zwei=True)
k2 = kapitel(2, 'rangliste', 'Urliste, Rangliste, Rang', 35,
             r'Du erkennst eine Urliste, ordnest sie zur Rangliste und bestimmst zu einem Wert den Rang und zu einem Rang den Wert, auch bei gleichen Werten.',
             ('g4-1-lp-rangliste', 'Von der Urliste zur Rangliste'),
             sim2, ('g4-1-lp-kontrolle-rangliste', 'Kontrollfragen zu Urliste und Rang'),
             fest2, [uebung('rang', 'Rang eines Werts', 'Neue Zahlen'), uebung('rang-wert', 'Wert zum Rang', 'Neue Zahlen')],
             auf2, f'<a href="{TA}#definition">Themenseite 4.1, Definitionen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="tabkalk">
          <table class="blatt" aria-label="Tabellenblatt mit Namen in Spalte A und Lernzeiten in Spalte B">
            <thead><tr><th></th><th>A</th><th>B</th></tr></thead>
            <tbody></tbody>
          </table>
          <div class="formeln" aria-live="polite"></div>
        </div>
''' + regler('s3', 'w', 'Wert in B5', 0, 10, 0.5, 4, 'blau') + '\n' + regler('s3', 'e', 'Bereich bis Zeile', 5, 10, 1, 7, 'blau') + '\n' + regler('s3', 'k', 'k', 1, 8, 1, 2, 'orange') + '''
        <label class="sim-schalter"><input type="checkbox"> Gina fehlt: In B8 steht «krank» statt einer Zahl</label>
        <figcaption>Blau hinterlegt: der Bereich, den die Formeln ansehen. Grün: was sie liefern.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die Urliste in der Tabelle</div>
          <p>In der Tabellenkalkulation steht jede <b>Spalte</b> für ein Merkmal und jede <b>Zeile</b> für einen Merkmalsträger. Zeile 1 trägt die Überschriften, samt Einheit. Die Werte von <code>B2</code> bis <code>B7</code> bilden den <b>Bereich</b> <code>B2:B7</code>.</p>
          <p>Eine <b>Formel</b> beginnt mit <code>=</code> und rechnet von selbst neu, sobald sich ein Wert im Bereich ändert. So gibst du sie ein: eine leere Zelle anklicken, die Formel samt <code>=</code> tippen, mit der Eingabetaste abschliessen. Die Zelle zeigt dann das Ergebnis.</p>
          <ul class="formelliste">
            <li><code>=ANZAHL(B2:B7)</code> liefert, wie viele Zahlen im Bereich stehen: den Stichprobenumfang \(n\), wenn in jeder Zelle des Bereichs eine Zahl steht.</li>
            <li><code>=MIN(B2:B7)</code> liefert den kleinsten Wert, also den Wert mit Rang \(1\).</li>
            <li><code>=KKLEINSTE(B2:B7; k)</code> liefert den Wert mit Rang \(k\); mit \(k = n\) den grössten Wert.</li>
          </ul>
          <p>Mit <code>B2:B7</code> = \(3;\ 5;\ 2;\ 4;\ 6;\ 3\) liefert <code>=KKLEINSTE(B2:B7; 5)</code> den Wert \(5\), denn die Rangliste lautet \(2;\ 3;\ 3;\ 4;\ 5;\ 6\).</p>
          <p>Texte und leere Zellen im Bereich übergehen diese drei Formeln. Ist \(k\) grösser als die Anzahl Zahlen im Bereich, zeigt KKLEINSTE eine Fehlermeldung.</p>
          <p class="komm">Die Namen gelten für deutsch eingestellte Programme (Excel, LibreOffice Calc). Englisch eingestellt heissen sie <code>COUNT</code>, <code>MIN</code> und <code>SMALL</code>. Je nach Regionaleinstellung erwartet das Programm ein Dezimalkomma statt des Dezimalpunkts.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Der Bereich deckt nicht alle Daten ab: Eine neue Zeile unter dem Bereich sieht die Formel nicht.</p>
          <p>Die Einheit in die Zelle schreiben: «3.5 h» ist für das Programm ein Text und wird nicht mitgerechnet. Die Einheit gehört in die Überschrift.</p>
          <p>Ein Ergebnis von Hand eintippen statt als Formel: Es bleibt stehen, auch wenn sich die Daten ändern.</p>
        </div>
      </div>'''
tab3a = ('<table class="wertetab"><tr><th></th><th>A</th><th>B</th></tr><tr><th>1</th><td>Name</td><td>Alter</td></tr>'
         + ''.join(f'<tr><th>{i + 2}</th><td>{nm}</td><td>{w}</td></tr>' for i, (nm, w) in enumerate(
             [('Ali', 17), ('Bea', 19), ('Cem', 16), ('Dana', 18), ('Emil', 17), ('Fiona', 20), ('Gian', 16)])) + '</table>')
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 4, r'Was liefern für die Tabelle unten die Formeln <code>=ANZAHL(B2:B8)</code>, <code>=MIN(B2:B8)</code>, <code>=KKLEINSTE(B2:B8; 2)</code> und <code>=KKLEINSTE(B2:B8; 4)</code>? Schreib deine Voraussagen auf.',
     r'<p>Rangliste: \(16;\ 16;\ 17;\ 17;\ 18;\ 19;\ 20\). ANZAHL liefert \(7\), MIN liefert \(16\), KKLEINSTE mit \(k = 2\) liefert \(16\) (die zweite \(16\)), mit \(k = 4\) liefert sie \(17\) (die zweite \(17\)).</p>', tab3a),
    ('3b', 2, r'<b>Am Gerät:</b> Öffne deine Tabellenkalkulation und leg die Tabelle aus 3a an, mit den Überschriften in Zeile 1. Gib in vier freie Zellen die vier Formeln aus 3a ein und vergleiche mit deinen Voraussagen. Ändere dann <code>B4</code> von 16 auf 21. Welche der vier Ergebnisse ändern sich?',
     r'<p>Neue Rangliste: \(16;\ 17;\ 17;\ 18;\ 19;\ 20;\ 21\). ANZAHL bleibt \(7\), MIN bleibt \(16\) (Gian). KKLEINSTE mit \(k = 2\) liefert neu \(17\) statt \(16\), mit \(k = 4\) neu \(18\) statt \(17\).</p><p class="komm">Zeigt dein Programm etwas anderes, prüfe den Bereich und das Trennzeichen zwischen Bereich und \(k\).</p>', ''),
    ('3c', 2, r'In Spalte C stehen 40 Messwerte untereinander, der erste in <code>C2</code>; in <code>C1</code> steht die Überschrift. Wie heisst der Bereich, der genau alle Werte abdeckt? Jemand schreibt stattdessen <code>=ANZAHL(C1:C41)</code>. Was liefert diese Formel?',
     r'<p>Der letzte Wert steht in Zeile \(2 + 40 - 1 = 41\): Bereich <code>C2:C41</code>. Auch <code>=ANZAHL(C1:C41)</code> liefert \(40\): Die Überschrift ist ein Text und wird übergangen.</p><p class="komm">Sauberer ist trotzdem der Bereich ohne Überschrift.</p>', ''),
    ('3d', 2, r'Lea zählt ihre 25 Werte von Hand und tippt in eine Zelle die Zahl 25. Noah schreibt stattdessen <code>=ANZAHL(B2:B26)</code>. Beide Zellen zeigen 25. Was ist der Unterschied?',
     r'<p>Leas 25 ist ein fester Wert: Er bleibt stehen, auch wenn ein Wert gelöscht wird. Noahs Formel zählt bei jeder Änderung im Bereich neu.</p>', ''),
    ('3e', 2, r'In Spalte A stehen 25 Namen. <code>=ANZAHL(A2:A26)</code> liefert \(0\). Warum?',
     r'<p>ANZAHL zählt nur Zellen, in denen eine Zahl steht. Namen sind Texte und werden übergangen.</p>', ''),
    ('3f', 1, r'In <code>B5</code> steht «3.5 h» statt 3.5. Was bedeutet das für <code>=ANZAHL(B2:B9)</code>, wenn in den übrigen sieben Zellen Zahlen stehen?',
     r'<p>«3.5 h» ist ein Text. Die Formel liefert \(7\) statt \(8\). Die Einheit gehört in die Überschrift, in die Zelle nur die Zahl.</p>', ''),
])
k3 = kapitel(3, 'tabelle', 'Tabellenkalkulation', 45,
             r'Du legst eine Urliste als Tabelle an, auch am eigenen Gerät, gibst den passenden Bereich an und sagst voraus, was ANZAHL, MIN und KKLEINSTE liefern.',
             ('g4-1-lp-tabelle', 'Die Urliste in der Tabellenkalkulation'),
             sim3, ('g4-1-lp-kontrolle-tabelle', 'Kontrollfragen zur Tabellenkalkulation'),
             fest3, [uebung('formel-wert', 'Was liefert die Formel?', 'Neue Zahlen'), uebung('bereich', 'Bereich und Anzahl', 'Neue Zahlen')],
             auf3, f'<a href="{TA}#typen">Themenseite 4.1, Tabellenkalkulation als Werkzeug</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Befragt wird <select class="sim-wahl" aria-label="Auswahl der Befragten">
          <option value="alle" selected>zufällig aus der ganzen Schule</option>
          <option value="k1">nur aus Klasse 1</option>
          <option value="k12">nur aus Klasse 12</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 315" role="img" aria-label="Schule mit 240 Lernenden; gefüllte Kreise kommen mit dem Velo, orange Ringe markieren die Stichprobe; darunter ein Streifen von 0 bis 100 Prozent mit dem wahren Anteil und den Ergebnissen der Züge"></svg>
''' + regler('s4', 'n', 'Stichprobenumfang n', 5, 240, 5, 40, 'orange') + '''
        <div class="sim-knoepfe"><button type="button" class="neu-ziehen">neu ziehen</button></div>
        <figcaption>Gefüllt: kommt mit dem Velo. Oranger Ring: in der Stichprobe. Auf dem Streifen: ein Punkt je Zug, der letzte umrandet.</figcaption>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vier Fragen an jede Erhebung</div>
          <p><b>Wer wurde gefragt?</b> Eine Stichprobe ist <b>repräsentativ</b>, wenn sie die Grundgesamtheit im Kleinen abbildet. Am sichersten gelingt das mit einer <b>Zufallsstichprobe</b>: Jedes Objekt der Grundgesamtheit hat dieselbe Chance, ausgewählt zu werden. Sonst ist die Auswahl <b>verzerrt</b>.</p>
          <p><b>Wie wurde gefragt?</b> Eine Suggestivfrage legt die Antwort nahe, eine unklare Frage versteht jede Person anders. Auch das <b>Antwortverhalten</b> zählt: Wer nicht anonym antwortet, antwortet oft so, wie es erwartet wird.</p>
          <p><b>Wie viele wurden gefragt?</b> Kleine Stichproben schwanken stark von Zug zu Zug. Die Themenseite nennt als Faustregel \(n \geq 30\). Bei Fragebogen zählt die <b>Rücklaufquote</b>: \(18\) Antworten auf \(25\) Fragebogen sind \(\tfrac{18}{25} = 72\,\%\).</p>
          <p><b>Wie wurde gemessen?</b> <b>Objektiv</b> heisst: Das Ergebnis hängt nicht davon ab, wer misst. Wer eine Strecke in Schritten abmisst, misst nicht objektiv, denn jede Person hat eine andere Schrittlänge; mit dem Messband kommen alle auf denselben Wert. <b>Genau</b> heisst: Die Messung löst fein genug auf. «Etwa eine halbe Stunde» genügt für einen Schulweg, für eine Laufzeit über \(100\,\mathrm{m}\) nicht.</p>
          <p>Wer Daten beurteilt, fragt zuerst nach der Methode der Erhebung.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Ein grosses \(n\) für einen Beweis guter Daten halten: Ein grosser Umfang verkleinert die Schwankung, eine verzerrte Auswahl bleibt verzerrt.</p>
          <p>«Zufällig» mit «wer gerade vorbeikommt» verwechseln: Wer gerade vorbeikommt, ist nicht zufällig ausgewählt.</p>
        </div>
      </div>'''
assert 18 / 25 == 0.72
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Eine Gemeinde will wissen, ob ihre Bevölkerung ein neues Hallenbad wünscht. An einem heissen Sonntag werden 180 Personen im Freibad befragt; \(85\,\%\) sind dafür. Was ist die Grundgesamtheit, wo liegt die Schwäche, und wie ginge es besser?',
     r'<p>Grundgesamtheit: alle Einwohnerinnen und Einwohner der Gemeinde. Schwäche: Die Auswahl ist verzerrt, denn im Freibad trifft man vor allem Leute, die gern baden. Besser: eine Zufallsstichprobe aus dem Einwohnerregister.</p>', ''),
    ('4b', 2, r'Ein Fragebogen geht an 600 Haushalte, 150 antworten. Berechne die Rücklaufquote. Warum ist sie ein Problem, obwohl 150 Antworten nicht wenig sind?',
     r'<p>\(\tfrac{150}{600} = 0.25 = 25\,\%\). Drei Viertel fehlen. Wer antwortet, unterscheidet sich oft von denen, die schweigen, zum Beispiel durch eine besonders starke Meinung. Dann ist die Auswahl verzerrt.</p>', ''),
    ('4c', 2, r'Ein Geschäft fragt: «Wie zufrieden sind Sie mit unserem freundlichen Personal?» Zur Auswahl stehen «sehr zufrieden», «zufrieden» und «eher zufrieden». Nenne die zwei Stellen, die nicht neutral sind, und verbessere sie.',
     r'<p>Das Wort «freundlich» wertet schon, bevor geantwortet wird. Und die Antworten lassen nur Zufriedenheit zu. Besser: «Wie zufrieden sind Sie mit dem Personal?», mit Antworten von «sehr zufrieden» bis «sehr unzufrieden».</p><p class="komm">Die Frage darf keine Antwort nahelegen, und die Antworten müssen beide Richtungen zulassen.</p>', ''),
    ('4d', 2, r'Beim 60-m-Lauf stoppen zwei Personen von Hand dieselbe Läuferin: \(9.4\,\mathrm{s}\) und \(9.9\,\mathrm{s}\). Welche Anforderung an die Messung ist verletzt? Nenne eine Verbesserung.',
     r'<p>Die Objektivität: Das Ergebnis hängt davon ab, wer misst. Besser: eine Lichtschranke, oder immer dieselbe Person nach einer festen Regel.</p>', ''),
    ('4e', 2, r'In einer Erhebung wird die Körpergrösse auf \(10\,\mathrm{cm}\) gerundet notiert: \(160\), \(170\), \(180\). Welche Anforderung ist verletzt, und was geht verloren?',
     r'<p>Die Genauigkeit. Unterschiede von weniger als \(10\,\mathrm{cm}\) verschwinden: \(166\,\mathrm{cm}\) und \(174\,\mathrm{cm}\) werden beide zu \(170\).</p>', ''),
    ('4f', 2, r'Zwei Gruppen wollen wissen, welcher Anteil der Lernenden ihrer Schule mit dem Bus kommt. Beide losen aus allen Klassenlisten aus: Gruppe A 6 Personen, davon kommen 4 mit dem Bus; Gruppe B 60 Personen, davon 27. Berechne beide Anteile. Welchem Ergebnis traust du mehr, und warum?',
     r'<p>A: \(\tfrac{4}{6} \approx 66.7\,\%\). B: \(\tfrac{27}{60} = 45\,\%\). Dem Ergebnis von B: Bei \(n = 6\) verschiebt eine einzige Person den Anteil um einen Sechstel, bei \(n = 60\) nur um einen Sechzigstel. Der Umfang von A ist zu klein, das Ergebnis schwankt von Zug zu Zug stark.</p>', ''),
], zwei=True)
k4 = kapitel(4, 'qualitaet', 'Datengewinnung und Datenqualität', 40,
             r'Du beurteilst eine Erhebung: Du erkennst eine verzerrte Auswahl, eine Suggestivfrage, einen zu kleinen Umfang und eine unzuverlässige Messung, und du schlägst eine bessere Erhebung vor.',
             ('g4-1-lp-qualitaet', 'Wie gut sind die Daten?'),
             sim4, ('g4-1-lp-kontrolle-qualitaet', 'Kontrollfragen zur Datenqualität'),
             fest4, [uebung('ruecklauf', 'Rücklaufquote', 'Neue Zahlen'), uebung('verzerrung', 'Wo liegt die Schwäche?')],
             auf4, f'<a href="{TA}#theorie">Themenseite 4.1, Datengewinnung und Datenqualität</a>', komp='K3')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 1.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Dezimalzahlen ordnen, Anteile als Bruch und in Prozent angeben, Prozentwerte berechnen. Wenn das wackelt: <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet 1.2, Zahlen und Grundoperationen</a>.</p>
      ''' + clipkarte('g1-2-zahlformen', 'Zahlformen: Bruch, Dezimalzahl, Prozent, Promille') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Ordne der Grösse nach, die kleinste Zahl zuerst: \(2.35;\ 2.4;\ 2.08;\ 2.3;\ 2.19\).',
     r'<p>\(2.08;\ 2.19;\ 2.3;\ 2.35;\ 2.4\).</p><p class="komm">Ordnen braucht Kapitel 2.</p>', ''),
    ('0b', 3, r'Schreib als Prozent: 18 von 60; 45 von 300; 7 von 8.',
     r'<p>\(\tfrac{18}{60} = 30\,\%\); \(\tfrac{45}{300} = 15\,\%\); \(\tfrac{7}{8} = 87.5\,\%\).</p><p class="komm">Anteile braucht Kapitel 1 und Kapitel 4.</p>', ''),
    ('0c', 2, r'Berechne: \(15\,\%\) von \(240\); \(2.5\,\%\) von \(1200\).',
     r'<p>\(0.15 \cdot 240 = 36\); \(0.025 \cdot 1200 = 30\).</p>', ''),
    ('0d', 2, r'In einer Klasse mit 24 Lernenden tragen 9 eine Brille. Gib den Anteil als gekürzten Bruch und in Prozent an.',
     r'<p>\(\tfrac{9}{24} = \tfrac{3}{8} = 37.5\,\%\).</p>', ''),
    ('0e', 1, r'Wie viele ganze Zahlen gibt es von \(2\) bis \(23\), beide mitgezählt?',
     r'<p>\(23 - 2 + 1 = 22\).</p><p class="komm">So zählst du in Kapitel 3 die Zeilen eines Bereichs.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst das verlinkte Teilgebiet, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/datenanalyse-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 4.1 · Kapitel 1–4</span><span class="zeit">≈ 25 min · 22 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Begründungen. Ein Taschenrechner ist erlaubt, aber nicht nötig.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>19 – 22 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>15 – 18 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>10 – 14 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 9 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 3; G4 → 4</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g4-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/datenanalyse-grundlagen.html">Lernpfad 4.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Datenanalyse: Grundlagen, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/datenanalyse-grundlagen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm Lineare Gleichungen.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 4.1 «Grundlagen» der Datenanalyse — Kompetenzen wörtlich wie in der RLP-Box
     der Themenseite grundlagen/g4-1-grundlagen.html (ohne Vermerk «auch ohne Hilfsmittel»):
       K1  «Grundbegriffe der Datenanalyse (Grundgesamtheit, Urliste, Stichprobe, Stichprobenumfang, Rang) erklären»
       K2  «Tabellenkalkulation für die deskriptive Datenanalyse und -auswertung einsetzen»
       K3  «Datengewinnung und -qualität diskutieren»

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 | 1 (Grundgesamtheit, Stichprobe, Stichprobenumfang; dazu Merkmalsträger, Merkmal, Ausprägung) | 1a–1d | G1
       K1 | 2 (Urliste, Rangliste, Rang) | 2a–2e | G2
       K2 | 3 | 3a–3f (3b am eigenen Gerät) | G3
       K3 | 4 (Auswahl 4a, 4b · Frage 4c · Messung 4d, 4e · Umfang 4f) | 4a–4f | G4 (Messung a · Auswahl, Frage b, c · Umfang d)
     Hilfsmittel: Kapitel 3 verlangt, die Tabelle am eigenen Gerät nachzubauen (3b); die Simulation ersetzt das Programm
     nicht, sie macht Bereich und Formeln sichtbar. Der Gesamttest ist auf Papier lösbar (Formeln vorhersagen).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 1.2 | g1-2-zahlformen (Themenseite 1.2) | — | — | — | 10
       1 | Grundgesamtheit, Stichprobe, n, Merkmal | K1 | g4-1-lp-stichprobe, -kontrolle-stichprobe | Simulation «Stichprobe ziehen», 9 Aufgaben | Klassenumfrage Lernzeit, n = 22, Anna 3 h (Themenseite, Einstieg und Tabellenbeispiel) | n für die Grundgesamtheit halten, Antworten statt Personen zählen | 40
       2 | Urliste, Rangliste, Rang | K1 | g4-1-lp-rangliste, -kontrolle-rangliste | Simulation «Ein Wert wandert», 7 Aufgaben | die ersten zehn Antworten 3; 5; 2; 4; 6; 3; 0; 7; 4; 5 (Themenseite, Urliste) | Platz in der Urliste = Rang, Rang = Wert | 35
       3 | Tabelle, Bereich, ANZAHL, MIN, KKLEINSTE | K2 | g4-1-lp-tabelle, -kontrolle-tabelle | Simulation «Mini-Tabelle», 7 Aufgaben | Anna 3, Ben 5, Clara 2, Dario 4 in B2 ff. (Themenseite, Tabellenkalkulation) | Bereich deckt nicht alle Daten ab, Einheit in der Zelle | 45
       4 | Erhebung beurteilen | K3 | g4-1-lp-qualitaet, -kontrolle-qualitaet | Simulation «Stichproben im Vergleich», 7 Aufgaben | Rücklauf 18 von 25 = 72 % (Themenseite, A4-Umfeld); Mensa-Umfrage (eigenes Beispiel) | grosses n heilt Verzerrung | 40
       Gesamttest | 25
     Zeiten: 10 + 40 + 35 + 45 + 40 + 25 = 195 min (4 bis 5 Lektionen à 45 min). Clips: 8 eigene + 1 der Themenseite 1.2.
     Punkte: Vortest 10, Kapitel 11 · 11 · 13 · 13, Gesamttest 22 (A 10, B 6, C 6).

     Kern: K1–K3. Keine Vertiefung.
     Bewusst weggelassen:
       Merkmalstypen (kategorial, diskret, stetig; nominal, ordinal) — stehen auf der Themenseite 4.1, sind laut RLP aber
         Kompetenz von 4.2 («univariate Daten charakterisieren (kategorial, diskret, stetig)») → Themenseite 4.1,
         Abschnitt «Merkmalstypen», und Teilgebiet 4.2. Hier nur der eine Satz «Ränge nur für Werte, die sich ordnen lassen».
       Häufigkeiten, Häufigkeitstabelle, Klassen, Diagramme → 4.2. Mittelwert, Median, Streuung und die Formeln
         MITTELWERT, MEDIAN → 4.3. Sortieren per Menü der Tabellenkalkulation (programmabhängig) → Themenseite.

     Konventionen wie auf der Themenseite: Dezimalpunkt; Listen mit Strichpunkt; gleiche Werte belegen verschiedene,
     aufeinanderfolgende Ränge (im Festhalten ausdrücklich als Vereinbarung dieses Lehrmittels); Formelnamen deutsch (ANZAHL, MIN, KKLEINSTE) mit Strichpunkt zwischen den Argumenten;
     Faustregel n ≥ 30 nur als Zitat der Themenseite.
     Bewusst anders als auf der Themenseite: Du-Form ohne «wir»; «Rangliste» durchgehend (Themenseite: «sortierte
     Liste / Rangliste»); der Umfang der Grundgesamtheit heisst in der Simulation N (die Themenseite hat dafür keinen
     Buchstaben). «Vollerhebung» (n = N) ist hier eingeführt, damit «alle befragt» einen Namen hat und nicht «Stichprobe» heisst
     (die Themenseite kennt das Wort nicht).
     Farben: Grundgesamtheit und Daten blau, Stichprobe und Rang bzw. k orange, Ergebnisse grün, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten
     → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/datenanalyse-grundlagen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Datenanalyse: Grundlagen</h1>
      <p class="unter">Zuschauen, ausprobieren, kontrollieren, üben. Vier Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 195 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 4.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Stichprobe</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Rangliste</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Tabelle</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Datenqualität</span></a></li>
    </ol>
    <p class="lekt">Abschluss</p>
    <ol>
      <li><a href="#gesamttest"><span class="nr">✓</span><span>Gesamttest</span></a></li>
    </ol>
    <div class="fortschritt">
      <div class="balken"><i id="balken-fuellung"></i></div>
      <p id="fortschritt-text">0 von 5 Aufgabenblöcken bearbeitet</p>
      <button type="button" id="fortschritt-reset">zurücksetzen</button>
    </div>
  </nav>

  <main class="inhalt">

    <div class="duo">
      <details class="anleitung">
        <summary><h2 id="so-arbeitest-du">So arbeitest du</h2></summary>
        <ol>
          <li><b>① Clip</b> anschauen.</li>
          <li><b>② Tüfteln:</b> Du ziehst am Regler, wählst aus oder ziehst neu und löst die Aufgaben der Leiste. Sie zeigt ✓, sobald es stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 4.1:</p>
        <ul>
          <li><b>K1</b> Grundbegriffe der Datenanalyse (Grundgesamtheit, Urliste, Stichprobe, Stichprobenumfang, Rang) erklären — Kapitel 1 und 2</li>
          <li><b>K2</b> Tabellenkalkulation für die deskriptive Datenanalyse und -auswertung einsetzen — Kapitel 3</li>
          <li><b>K3</b> Datengewinnung und -qualität diskutieren — Kapitel 4</li>
        </ul>
        <p class="rlp-quelle">Zu Kapitel 3 gehört, die Tabelle am eigenen Gerät nachzubauen (Aufgabe 3b): Die Simulation zeigt, was die Formeln tun, sie ersetzt das Programm nicht.</p>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''#darstellungen">Themenseite 4.1</a> und in Teilgebiet 4.2: Merkmalstypen, Häufigkeiten und Diagramme. Mittelwert, Median und Streuung: Teilgebiet 4.3.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Datenanalyse: Grundlagen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026, nach der Prüfung): Vorwissen 10 · K1 40 · K2 35 · K3 45 · K4 40 · Gesamttest 25 = 195 min
assert 10 + 40 + 35 + 45 + 40 + 25 == 195
js = open(SP + 'seite.js').read()
assert js.count('/*SPERRE*/') == 1
js = js.replace('/*SPERRE*/', '\n      ' + ',\n      '.join(', '.join("'%s'" % s for s in SPERRE[a:a + 6]) for a in range(0, len(SPERRE), 6)) + '\n    ')
body = oben + k0 + k1 + k2 + k3 + k4 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(SPERRE), 'gesperrte Schlüssel')
