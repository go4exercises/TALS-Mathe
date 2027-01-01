"""Baut leitprogramme/masszahlen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/masszahlen/seite.py

Leitprogramm zur Themenseite GF 4.3 (grundlagen/g4-3-masszahlen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf
kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen localStorage-Schlüsseln
(lp-masszahlen-thema, lp-masszahlen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei.

Die Sperrliste der Zufallsübungen entsteht maschinell (HOWTO-leitprogramme §15): Jede Zahlenliste (drei oder mehr
Zahlen, mit Strichpunkt getrennt) aus dem gebauten Seitentext, aus gesamttest.tex und bewertungspaket.tex, aus der
Themenseite, aus den Clips (feste-listen.json, geschrieben von clips.py) und aus der Liste ZUSATZ (Bilder und
Simulationen, die ihre Zahlen nicht als Liste zeigen) wird zum Schlüssel «li|sortierte Werte».
Danach Pre-Flight und python3 scripts/build-seo.py (Footer und SEO-Kopf). Siehe README.md.
"""
import html as htmlmod
import json
import os
import re
import statistics as st

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/masszahlen.html'
NAME = 'Datenanalyse: Masszahlen'
MARKE_CSS = '\n/* ════════ Datenanalyse: Masszahlen'
MARKE_JS = '<script>\n/* Leitprogramm Masszahlen —'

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
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-masszahlen-')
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
/* ════════ Datenanalyse: Masszahlen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Datenanalyse: Grundlagen. Eigene Bilder:
   Zahlenstrahl mit Punkten (Simulationen 1, 3, 5 und Aufgabenbilder), Wertkarten in zwei Hälften (Simulation 2),
   Abweichungstabelle (Simulation 3), Tabellenblatt (Simulation 4).
   Farben: Daten blau · was mit Rängen arbeitet (Median, Quartile, QD) orange · was mit allen Werten rechnet
   (Mittelwert, Abweichungen, s) grün · Fehler und Ausreisser rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:560px}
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
.sim-schalter{display:flex;flex-wrap:wrap;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.86rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe input{margin-right:10px}
.ue-aufgabe code,.inhaltbox code,.frage code,.merk code,.warn code{font-family:var(--mono);font-size:.88em;white-space:nowrap}
.sim-formel{line-height:1.6}
.nb{white-space:nowrap}
.tx-blau{color:var(--blau);font-weight:700} .tx-orange{color:var(--orange);font-weight:700} .tx-gruen{color:var(--gruen);font-weight:700}
.wertetab{border-collapse:collapse;font-family:var(--sans);font-size:.9rem;margin:8px 0}
.wertetab td,.wertetab th{border:1px solid var(--linie);padding:3px 10px;text-align:center}
.wertetab th{font-weight:400;color:var(--tinte-2);background:var(--papier-2)}
.wertetab td.links,.wertetab th.links{text-align:left}
.fz.lang code{white-space:normal}
/* schmale Bildschirme: der Regler bekommt eine eigene Zeile in voller Breite (Prüfung H2: Ziele sonst nicht einstellbar) */
@media (max-width:560px){.sim .sl-grp{flex-wrap:wrap}.sim .sl-grp label{max-width:none;flex:1 1 auto}.sim .sl-grp input[type=range]{order:3;flex:1 1 100%;min-height:28px}}
@media (max-width:480px){.wertetab{font-size:.74rem}.wertetab td,.wertetab th{padding:3px 4px;hyphens:auto;overflow-wrap:anywhere}}
.sl-row + .sl-row{margin-top:6px}
.sl-grp{display:flex;flex:1;gap:10px;align-items:center;min-width:0}
.sl-grp label{flex:none;max-width:58%}
.sl-grp input[type=range]{flex:1;min-width:0}
.sl-grp.akz-blau input{accent-color:var(--blau)} .sl-grp.akz-blau .var{color:var(--blau);font-weight:700}
.sl-grp.akz-orange input{accent-color:var(--orange)} .sl-grp.akz-orange .var{color:var(--orange);font-weight:700}
.sl-grp.akz-neutral{--akz:var(--tinte-2)} .sl-grp.akz-rot{--akz:var(--rot)}       /* style.css färbt Regler über --akz */
.ueb{text-decoration:overline}
.sim-info{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);text-align:center;margin:2px 0 8px;min-height:1.4em}
/* Zahlenstrahl mit Punkten */
.sim .a-zahl,.punktbild .a-zahl{font-family:var(--sans);font-size:10px;text-anchor:middle;fill:var(--tinte-2)}
.sim .a-name,.punktbild .a-name{font-family:var(--sans);font-size:9px;text-anchor:end;fill:var(--tinte-2)}
.punktbild .achse{stroke:var(--tinte-2);stroke-width:1.2}
.sim .dp,.punktbild .dp{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.3}
.sim .dp.w{fill:var(--blau)}
.sim .dp.neu{stroke-dasharray:2.5 2}
.sim .dp.rot{fill:var(--rot);stroke:var(--rot)}
.sim .m-med{fill:var(--orange)} .sim .m-mw{fill:var(--gruen)}
.sim .m-text{font-family:var(--sans);font-size:11px;text-anchor:middle;font-weight:700}
.sim .m-text.med{fill:var(--orange)} .sim .m-text.mw{fill:var(--gruen)}
.sim .m-linie{stroke-width:1.4;stroke-dasharray:3 3} .sim .m-linie.med{stroke:var(--orange)} .sim .m-linie.mw{stroke:var(--gruen);stroke-dasharray:none;stroke-width:1.8}
.sim .band-s{fill:var(--gruen);opacity:.2} .sim .band-q{fill:var(--orange);opacity:.45}
/* Wertkarten in zwei Hälften */
.sim .karte{fill:var(--papier);stroke:var(--tinte-2);stroke-width:1.1}
.sim .karte.blau{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.sim .k-zahl{font-family:var(--sans);font-size:13px;text-anchor:middle;fill:var(--tinte)}
.sim .k-zahl.blau{fill:var(--blau);font-weight:700}
.sim .k-rahmen{fill:none;stroke:var(--orange);stroke-width:2.2}
.sim .rl-titel{font-family:var(--sans);font-size:11px;fill:var(--tinte-2)}
.sim .kl{fill:none;stroke:var(--tinte-2);stroke-width:1.3}
.sim .kl-text{font-family:var(--sans);font-size:9.5px;text-anchor:middle;fill:var(--tinte-2)}
/* Abweichungstabelle */
.abw-tab{border-collapse:collapse;font-family:var(--sans);font-size:.88rem;margin:6px auto 10px}
.abw-tab th,.abw-tab td{border:1px solid var(--linie);padding:2px 12px;text-align:center;min-width:4.6em}
.abw-tab th{font-weight:400;color:var(--tinte-2);background:var(--papier-2)}
.abw-tab th + th,.abw-tab td + td{color:var(--gruen)}
.abw-tab tr.blau td:first-child{color:var(--blau);font-weight:700;background:var(--blau-hell)}
.abw-tab td.gross{font-weight:700;background:var(--gruen-hell)}
.abw-tab tr.summe td{font-weight:700;border-top:2px solid var(--tinte-2);white-space:nowrap}
/* Tabellenblatt */
.tabkalk{display:flex;flex-wrap:wrap;gap:12px 22px;justify-content:center;align-items:flex-start;margin:8px 0 12px}
.blaetter{display:flex;gap:10px}
.blatt{border-collapse:collapse;font-family:var(--sans);font-size:.82rem}
.blatt th{font-weight:400;color:var(--tinte-2);padding:1px 7px;font-size:.72rem;background:var(--papier-2);border:1px solid var(--linie)}
.blatt td{border:1px solid var(--blau-rand);padding:1px 10px;min-width:2.6em;height:1.5em;text-align:center;background:var(--blau-hell)}
.blatt td.falsch{background:var(--rot-hell);border-color:var(--rot-rand);color:var(--rot);font-weight:700}
.blatt td.wert{font-weight:700}
.formeln{display:flex;flex-direction:column;gap:6px;font-family:var(--sans);font-size:.86rem;min-width:0}
.fz{display:flex;gap:12px;align-items:center;justify-content:space-between}
.fz code{font-family:var(--mono);font-size:.8rem;white-space:nowrap}
.fz .erg{min-width:3.6em;text-align:center;padding:1px 8px;border-radius:6px;background:var(--papier-2);border:1px solid var(--linie);font-weight:700}
.fz .erg.gruen{background:var(--gruen-hell);border-color:var(--gruen-rand);color:var(--gruen)}
.fz .erg.orange{background:var(--orange-hell);border-color:var(--orange-rand);color:var(--orange)}
.formelliste{margin:8px 0 10px;padding-left:1.2em}
.formelliste li{margin:5px 0}
/* Punktdiagramme in den Aufgaben */
.punktbild{display:block;width:100%;max-width:330px;height:auto;margin:8px 0 4px}
.punktbild .pb-titel{font-family:var(--sans);font-size:10px;fill:var(--tinte);font-weight:700}
.bildpaar{display:flex;flex-wrap:wrap;gap:4px 22px}
.bildpaar > svg{flex:1 1 240px}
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


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp, zusatz=''):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 4.3 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
      <h2 id="{kid}">{titel}</h2>
      <p class="ziel">{ziel}</p>

      <p class="phase"><span>①</span> Clip</p>
      {clipkarte(*clip1)}

      <p class="phase"><span>②</span> Tüfteln</p>
{sim}

      <p class="phase"><span>③</span> Kontrollfragen</p>
      {clipkarte(*clip2)}

      <h3>Festhalten</h3>
{festhalten}{zusatz}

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


def punktbild(werte, v0, v1, titel='', name='', schritt=1):
    """Punktdiagramm für eine Aufgabe: ein Punkt je Wert, gleiche Werte gestapelt (nur das Gegebene, keine Masszahl)."""
    hoch = max(werte.count(v) for v in set(werte))
    y = 24 + hoch * 13
    X = lambda v: 16 + (v - v0) / (v1 - v0) * 268
    t = [f'<svg class="punktbild" viewBox="0 0 300 {y + 34}" role="img" aria-label="Punktdiagramm{(": " + titel) if titel else ""}; die Werte: {"; ".join("%g" % v for v in sorted(werte))}">']
    if titel:
        t.append(f'<text x="8" y="12" class="pb-titel">{titel}</text>')
    t.append(f'<line x1="8" y1="{y}" x2="292" y2="{y}" class="achse"/>')
    v = v0
    while v <= v1 + 1e-9:
        t.append(f'<line x1="{X(v):.1f}" y1="{y - 3}" x2="{X(v):.1f}" y2="{y + 3}" class="achse"/><text x="{X(v):.1f}" y="{y + 14}" class="a-zahl">{v:g}</text>')
        v += schritt
    if name:
        t.append(f'<text x="292" y="{y + 28}" class="a-name">{name}</text>')
    h = {}
    for v in sorted(werte):
        k = h.get(v, 0)
        h[v] = k + 1
        t.append(f'<circle cx="{X(v):.1f}" cy="{y - 8 - k * 13}" r="5" class="dp"/>')
    return ''.join(t) + '</svg>'


TA = '../grundlagen/g4-3-masszahlen.html'
T = '\u202f'                      # schmales Leerzeichen in Tausendern (25 000)


# ------------------------------------------------------------------ Rechnen (Gegenrechnung zu seite.js, KERN)
def quart(l):
    """Median der Hälften wie auf der Themenseite 4.3: bei ungeradem n gehört der Median zu keiner Hälfte."""
    s = sorted(l)
    h = len(s) // 2
    return st.median(s[:h]), st.median(s), st.median(s[len(s) - h:])


def qs(l):
    m = sum(l) / len(l)
    return sum((v - m) ** 2 for v in l)


def inkl(l, p):
    """QUARTILE.INKL: lineare Interpolation am Platz 1 + (n − 1) · p."""
    s = sorted(l)
    t = (len(s) - 1) * p
    k = int(t)
    return s[k] + (t - k) * (s[k + 1] - s[k]) if k + 1 < len(s) else s[k]


nah = lambda a, b: abs(a - b) < 1e-9

# Datensatz der Clips und der Simulationen 1 bis 3 (Lerngruppe, Lernzeit in Stunden)
D7 = [3, 7, 2, 0, 8, 2, 6]
assert sum(D7) == 28 and st.mean(D7) == 4 and st.median(D7) == 3 and quart(D7) == (2, 3, 7) and qs(D7) == 54 and st.stdev(D7) == 3
D8 = D7 + [4]
assert st.mean(D8) == 4 and quart(D8) == (2, 3.5, 6.5)
K22 = [3, 5, 2, 4, 6, 3, 0, 7, 4, 5, 8, 3, 4, 2, 5, 6, 4, 3, 5, 4, 7, 4]     # Themenseite 4.1, Urliste der Klasse
assert len(K22) == 22 and sum(K22) == 94 and round(st.mean(K22), 2) == 4.27 and st.median(K22) == 4 and st.mode(K22) == 4
assert round(st.stdev(K22), 2) == 1.86 and quart(K22) == (3, 4, 5) and (inkl(K22, .25), inkl(K22, .75)) == (3, 5)
_k80 = K22[:10] + [80] + K22[11:]
assert K22[10] == 8 and round(st.mean(_k80), 2) == 7.55 and st.median(_k80) == 4 and round(st.stdev(_k80), 2) == 16.27
LOHN = [3500, 3800, 4000, 4200, 4400, 4600, 25000]                          # Themenseite 4.3, Robustheit
assert sum(LOHN) == 49500 and round(st.mean(LOHN)) == 7071 and quart(LOHN) == (3800, 4200, 4600) and round(st.stdev(LOHN)) == 7914

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter"><input type="checkbox"> achte Person mit 4 Stunden (gestrichelt)</label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 184" role="img" aria-label="Zahlenstrahl von 0 bis 15 Stunden mit einem Punkt je Person; Marken für Median und Mittelwert"></svg>
        <p class="sim-info" data-rolle="info" aria-live="polite"></p>
''' + regler('s1', 'w', 'blauer Wert', 0, 15, 1, 8, 'blau') + '''
        <figcaption>Sieben Lernzeiten in Stunden: \\(3;\\ 7;\\ 2;\\ 0;\\ 8;\\ 2;\\ 6\\). Der blau gefüllte Punkt ist der Wert \\(8\\): Ihn verschiebst du.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Drei Lagemasse</div>
          <p>Ein <b>Lagemass</b> sagt mit einer einzigen Zahl, wo die Daten liegen.</p>
          <p>Der <b>Mittelwert</b> \(\bar{x}\) ist die Summe aller Werte, geteilt durch ihre Anzahl: \(\bar{x} = \dfrac{x_1 + x_2 + \dots + x_n}{n}\). Für \(3;\ 7;\ 2;\ 0;\ 8;\ 2;\ 6\) ist \(\bar{x} = \tfrac{28}{7} = 4\). Umgekehrt gilt: Mittelwert mal Anzahl gibt die Summe.</p>
          <p>Der <b>Median</b> \(\tilde{x}\) ist der Wert in der Mitte der <b>Rangliste</b>. Bei ungeradem \(n\) ist es der Wert mit dem Rang \(\tfrac{n+1}{2}\); bei geradem \(n\) der Mittelwert der beiden Werte mit den Rängen \(\tfrac{n}{2}\) und \(\tfrac{n}{2} + 1\). Rangliste \(0;\ 2;\ 2;\ 3;\ 6;\ 7;\ 8\): Rang \(4\), also \(\tilde{x} = 3\). Mit einem achten Wert \(4\): \(\tilde{x} = \tfrac{3 + 4}{2} = 3.5\).</p>
          <p>Der <b>Modus</b> \(\hat{x}\) ist der Wert, der am häufigsten vorkommt, hier \(\hat{x} = 2\). Kommen mehrere Werte gleich oft am häufigsten vor, gibt es mehrere Modi. Kommt jeder Wert nur einmal vor, gibt es keinen Modus.</p>
          <p>Den Modus gibt es auch bei Merkmalen ohne Reihenfolge (Verkehrsmittel, Lieblingsfach). Der Mittelwert braucht Zahlen. Für den Median genügen Werte, die sich ordnen lassen, zum Beispiel T-Shirt-Grössen.</p>
          <p class="komm">Die Themenseite 4.3 spricht beim Median von der «Position» in der sortierten Liste. Gemeint ist der Rang aus Teilgebiet 4.1.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Median in der Urliste ablesen. Er steht in der Mitte der Rangliste: zuerst ordnen.</p>
          <p>Rang und Wert verwechseln: \(\tfrac{7+1}{2} = 4\) ist der Rang, der Median ist der Wert mit diesem Rang.</p>
          <p>Bei gerader Anzahl nur einen der beiden mittleren Werte nehmen.</p>
          <p>Einen Wert \(0\) beim Zählen auslassen: «\(0\) Stunden» ist eine Antwort und zählt bei der Anzahl mit.</p>
        </div>
      </div>'''
_1a = [7, 9, 4, 9, 6, 1]
assert sum(_1a) == 36 and st.mean(_1a) == 6 and sorted(_1a) == [1, 4, 6, 7, 9, 9] and st.median(_1a) == 6.5 and st.mode(_1a) == 9
assert 4 * 4.5 == 18 and 4.5 + 5 + 3.5 == 13 and 18 - 13 == 5
_1c = [6, 1, 10, 3, 5]
assert _1c[2] == 10 and sorted(_1c) == [1, 3, 5, 6, 10] and st.median(_1c) == 5
_1d = [2, 2, 4, 8, 9]
assert st.median(_1d) == 4 and st.mode(_1d) == 2 and st.mean(_1d) == 5 and sum(_1d) == 25 and 25 - 2 - 2 - 4 == 17
_1e = [0] * 2 + [1] * 4 + [2] * 3 + [4]
assert len(_1e) == 10 and sum(_1e) == 14 and st.mean(_1e) == 1.4 and st.median(_1e) == 1 and st.mode(_1e) == 1
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, r'Beim Kegeln fallen in sechs Würfen \(7;\ 9;\ 4;\ 9;\ 6;\ 1\) Kegel. Bestimme Mittelwert, Median und Modus.',
     r'<p>\(\bar{x} = \tfrac{7 + 9 + 4 + 9 + 6 + 1}{6} = \tfrac{36}{6} = 6\).</p><p>Rangliste: \(1;\ 4;\ 6;\ 7;\ 9;\ 9\). Bei \(n = 6\) stehen die Ränge \(3\) und \(4\) in der Mitte: \(\tilde{x} = \tfrac{6 + 7}{2} = 6.5\).</p><p>Die \(9\) kommt zweimal vor, alle anderen Werte einmal: \(\hat{x} = 9\).</p>', ''),
    ('1b', 2, r'Nach drei Tests hat Lea die Noten \(4.5\), \(5\) und \(3.5\). Welche Note braucht sie im vierten Test, damit ihr Mittelwert \(4.5\) beträgt?',
     r'<p>Die Summe aller vier Noten muss \(4 \cdot 4.5 = 18\) sein. Bisher sind es \(4.5 + 5 + 3.5 = 13\). Es fehlt \(18 - 13 = 5\): Sie braucht eine \(5\).</p>', ''),
    ('1c', 2, r'Urliste: \(6;\ 1;\ 10;\ 3;\ 5\). Jemand schreibt: «Der Median ist \(10\), denn die \(10\) steht in der Mitte.» Was ist falsch? Gib den richtigen Median an.',
     r'<p>Die \(10\) steht in der Mitte der Urliste. Der Median ist die Mitte der Rangliste: \(1;\ 3;\ 5;\ 6;\ 10\), also \(\tilde{x} = 5\).</p><p class="komm">Die \(10\) ist sogar der grösste Wert: Als «Mitte» kann sie nicht stimmen.</p>', ''),
    ('1d', 2, r'Gib fünf ganze Zahlen an mit dem Median \(4\), dem Modus \(2\) und dem Mittelwert \(5\).',
     r'<p>Zum Beispiel \(2;\ 2;\ 4;\ 8;\ 9\).</p><p>So findest du es: In der Rangliste steht an dritter Stelle die \(4\) (Median). Davor stehen zwei Werte, die höchstens \(4\) sind; damit \(2\) der Modus ist, sind beide \(2\). Die Summe muss \(5 \cdot 5 = 25\) sein, für die beiden grössten Werte bleibt \(25 - 2 - 2 - 4 = 17\). Sie müssen grösser als \(4\) und verschieden sein, sonst gäbe es einen zweiten Modus: \(8\) und \(9\), \(7\) und \(10\), \(6\) und \(11\) oder \(5\) und \(12\).</p>', ''),
    ('1e', 3, r'Das Punktdiagramm zeigt, wie viele Geschwister zehn Lernende haben. Bestimme Mittelwert, Median und Modus.',
     r'<p>Abgelesen: zweimal \(0\), viermal \(1\), dreimal \(2\), einmal \(4\).</p><p>\(\bar{x} = \tfrac{2 \cdot 0 + 4 \cdot 1 + 3 \cdot 2 + 1 \cdot 4}{10} = \tfrac{14}{10} = 1.4\).</p><p>Bei \(n = 10\) stehen die Ränge \(5\) und \(6\) in der Mitte. Beide Werte sind \(1\): \(\tilde{x} = 1\).</p><p>Der höchste Stapel steht bei \(1\): \(\hat{x} = 1\).</p>',
     '\n            ' + punktbild(_1e, 0, 4, name='Anzahl Geschwister')),
])
k1 = kapitel(1, 'lagemasse', 'Mittelwert, Median, Modus', 40,
             r'Du berechnest Mittelwert, Median und Modus einer kleinen Stichprobe ohne Hilfsmittel und erklärst, was jedes der drei Lagemasse aussagt.',
             ('g4-3-lp-lagemasse', 'Mittelwert, Median, Modus'),
             sim1, ('g4-3-lp-kontrolle-lagemasse', 'Kontrollfragen zu Mittelwert, Median und Modus'),
             fest1, [uebung('mittelwert', 'Mittelwert'), uebung('median', 'Median')],
             auf1, f'<a href="{TA}#definition">Themenseite 4.3, Lagemasse</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 130" role="img" aria-label="Rangliste als Wertkarten, in eine untere und eine obere Hälfte geteilt; darüber die Quartile, darunter der Median"></svg>
        <p class="sim-info" data-rolle="info" aria-live="polite"></p>
''' + regler('s2', 'n', 'Anzahl Werte n', 5, 10, 1, 7, 'neutral') + '\n' + regler('s2', 'w', 'blauer Wert', 0, 20, 1, 8, 'blau') + '''
        <figcaption>Die Antworten treffen in dieser Reihenfolge ein: \\(3;\\ 7;\\ 2;\\ 0;\\ 8;\\ 2;\\ 6;\\ 4;\\ 5;\\ 9\\). Der Regler \\(n\\) legt fest, wie viele schon da sind. Die blaue Karte ist der Wert \\(8\\): Ihn verschiebst du.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Quartile und Quartilsdifferenz</div>
          <p>Ein <b>Streumass</b> sagt, wie weit die Werte auseinanderliegen. Das einfachste ist die <b>Spannweite</b>, grösster minus kleinster Wert; sie hängt aber nur an den beiden äussersten Werten.</p>
          <p>Die <b>Quartile</b> \(Q_1\) und \(Q_3\) kennst du vielleicht schon vom Boxplot (<a href="diagramme.html">Leitprogramm Datenanalyse: Diagramme</a>, Teilgebiet 4.2): Die Box reicht von \(Q_1\) bis \(Q_3\). Das Verfahren ist dasselbe: Werte ordnen, Median bestimmen, Hälften bilden; \(Q_1\) ist der Median der unteren Hälfte, \(Q_3\) der Median der oberen. Bei ungeradem \(n\) gehört der Median zu keiner Hälfte.</p>
          <p>Rangliste \(0;\ 2;\ 2;\ 3;\ 6;\ 7;\ 8\): untere Hälfte \(0;\ 2;\ 2\), obere Hälfte \(6;\ 7;\ 8\), also \(Q_1 = 2\) und \(Q_3 = 7\).</p>
          <p>Neu ist hier die <b>Quartilsdifferenz</b> als Streumass: \(\text{QD} = Q_3 - Q_1\), hier \(7 - 2 = 5\). Im Boxplot ist sie die Breite der Box. Von \(Q_1\) bis \(Q_3\) liegt rund die mittlere Hälfte der Werte; die Quartilsdifferenz ist die Breite dieses Bereichs.</p>
          <p class="komm">«Median der Hälften» ist das Verfahren der Themenseite 4.3 und dieses Leitprogramms. Es gibt andere Verfahren, die leicht andere Quartile liefern: siehe Kapitel 4.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Bei ungeradem \(n\) den Median in die Hälften mitnehmen. Er gehört zu keiner Hälfte.</p>
          <p>Die Hälften aus der Urliste bilden statt aus der Rangliste.</p>
          <p>Quartilsdifferenz und Spannweite verwechseln: Die Quartilsdifferenz rechnet mit \(Q_1\) und \(Q_3\), nicht mit dem kleinsten und dem grössten Wert.</p>
          <p>«Genau die Hälfte der Werte liegt zwischen \(Q_1\) und \(Q_3\)» stimmt bei kleinen Stichproben nur ungefähr (Aufgabe 2b).</p>
        </div>
      </div>'''
_2a = [2.4, 1.8, 3.0, 2.4, 5.2, 1.2, 2.8, 3.6]
assert sorted(_2a) == [1.2, 1.8, 2.4, 2.4, 2.8, 3.0, 3.6, 5.2]
assert all(nah(a, b) for a, b in zip(quart(_2a), (2.1, 2.6, 3.3))) and nah(3.3 - 2.1, 1.2) and nah(5.2 - 1.2, 4)
_2b = [8, 10, 12, 12, 15, 18, 20, 21, 25, 30, 42]
assert _2b == sorted(_2b) and len(_2b) == 11 and quart(_2b) == (12, 18, 25) and 25 - 12 == 13 and len([v for v in _2b if 12 <= v <= 25]) == 7
_2c = [3, 5, 6, 8, 10]
assert quart(_2c) == (4, 6, 9) and 9 - 4 == 5 and st.median([3, 5, 6]) == 5 and st.median([6, 8, 10]) == 8 and 8 - 5 == 3
_2dA, _2dB = [1, 4, 5, 5, 6, 6, 7, 10], [1, 2, 3, 5, 6, 8, 9, 10]
assert quart(_2dA) == (4.5, 5.5, 6.5) and quart(_2dB) == (2.5, 5.5, 8.5) and max(_2dA) - min(_2dA) == 9 == max(_2dB) - min(_2dB)
auf2 = test('t2', 'Aufgaben · Kapitel 2', 11, [
    ('2a', 3, r'Acht Pakete wiegen in Kilogramm: \(2.4;\ 1.8;\ 3.0;\ 2.4;\ 5.2;\ 1.2;\ 2.8;\ 3.6\). Bestimme Median, \(Q_1\), \(Q_3\) und die Quartilsdifferenz.',
     r'<p>Rangliste: \(1.2;\ 1.8;\ 2.4;\ 2.4;\ 2.8;\ 3.0;\ 3.6;\ 5.2\). Median: \(\tilde{x} = \tfrac{2.4 + 2.8}{2} = 2.6\,\mathrm{kg}\).</p><p>\(n = 8\) ist gerade, jede Hälfte hat vier Werte. Untere Hälfte \(1.2;\ 1.8;\ 2.4;\ 2.4\): \(Q_1 = \tfrac{1.8 + 2.4}{2} = 2.1\,\mathrm{kg}\). Obere Hälfte \(2.8;\ 3.0;\ 3.6;\ 5.2\): \(Q_3 = \tfrac{3.0 + 3.6}{2} = 3.3\,\mathrm{kg}\).</p><p>\(\text{QD} = 3.3 - 2.1 = 1.2\,\mathrm{kg}\).</p>', ''),
    ('2b', 3, r'Rangliste mit elf Werten: \(8;\ 10;\ 12;\ 12;\ 15;\ 18;\ 20;\ 21;\ 25;\ 30;\ 42\). Bestimme \(Q_1\), \(Q_3\) und die Quartilsdifferenz. Wie viele der elf Werte liegen von \(Q_1\) bis \(Q_3\), die Grenzen mitgezählt?',
     r'<p>Der Median ist der Wert mit Rang \(6\): \(\tilde{x} = 18\). Er gehört zu keiner Hälfte.</p><p>Untere Hälfte \(8;\ 10;\ 12;\ 12;\ 15\): \(Q_1 = 12\). Obere Hälfte \(20;\ 21;\ 25;\ 30;\ 42\): \(Q_3 = 25\). \(\text{QD} = 25 - 12 = 13\).</p><p>Von \(12\) bis \(25\) liegen \(12;\ 12;\ 15;\ 18;\ 20;\ 21;\ 25\), also \(7\) von \(11\) Werten.</p><p class="komm">Das ist mehr als die Hälfte: «rund die mittlere Hälfte» gilt bei kleinen Stichproben nur ungefähr.</p>', ''),
    ('2c', 2, r'Rangliste: \(3;\ 5;\ 6;\ 8;\ 10\). Jemand rechnet: «Untere Hälfte \(3;\ 5;\ 6\), also \(Q_1 = 5\). Obere Hälfte \(6;\ 8;\ 10\), also \(Q_3 = 8\). Quartilsdifferenz \(3\).» Finde den Fehler und rechne richtig.',
     r'<p>Der Median \(6\) wurde in beide Hälften mitgenommen. Bei ungeradem \(n\) gehört er zu keiner Hälfte.</p><p>Richtig: untere Hälfte \(3;\ 5\), also \(Q_1 = \tfrac{3 + 5}{2} = 4\); obere Hälfte \(8;\ 10\), also \(Q_3 = \tfrac{8 + 10}{2} = 9\). \(\text{QD} = 9 - 4 = 5\).</p>', ''),
    ('2d', 3, r'Zwei Gruppen mit je acht Werten. Bestimme für jede Gruppe die Spannweite und die Quartilsdifferenz. Welches der beiden Streumasse zeigt den Unterschied zwischen den Gruppen?',
     r'<p>Gruppe A: \(1;\ 4;\ 5;\ 5;\ 6;\ 6;\ 7;\ 10\). Spannweite \(10 - 1 = 9\). \(Q_1 = \tfrac{4 + 5}{2} = 4.5\), \(Q_3 = \tfrac{6 + 7}{2} = 6.5\), \(\text{QD} = 2\).</p><p>Gruppe B: \(1;\ 2;\ 3;\ 5;\ 6;\ 8;\ 9;\ 10\). Spannweite \(10 - 1 = 9\). \(Q_1 = \tfrac{2 + 3}{2} = 2.5\), \(Q_3 = \tfrac{8 + 9}{2} = 8.5\), \(\text{QD} = 6\).</p><p>Die Spannweite ist in beiden Gruppen gleich, weil sie nur den kleinsten und den grössten Wert ansieht. Die Quartilsdifferenz zeigt, dass die Werte in A viel enger beieinanderliegen.</p>',
     '\n            <div class="bildpaar">' + punktbild(_2dA, 0, 10, 'Gruppe A') + punktbild(_2dB, 0, 10, 'Gruppe B') + '</div>'),
])
k2 = kapitel(2, 'quartile', 'Quartile und Quartilsdifferenz', 35,
             r'Du bestimmst \(Q_1\) und \(Q_3\) als Mediane der Hälften, berechnest die Quartilsdifferenz und deutest sie als Breite der mittleren Hälfte.',
             ('g4-3-lp-quartile', 'Quartile und Quartilsdifferenz'),
             sim2, ('g4-3-lp-kontrolle-quartile', 'Kontrollfragen zu Quartilen und Quartilsdifferenz'),
             fest2, [uebung('quartile', 'Quartile'), uebung('qd', 'Quartilsdifferenz')],
             auf2, f'<a href="{TA}#definition">Themenseite 4.3, Quartile und Quartilsdifferenz</a> · 🧪 <a href="../simulationen/boxplot.html">Simulation Boxplot</a>: wie aus \\(Q_1\\), Median und \\(Q_3\\) ein Boxplot wird (Teilgebiet 4.2)', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 98" role="img" aria-label="Zahlenstrahl von 0 bis 20 mit den sieben Werten, dem Mittelwert als Linie und dem Bereich Mittelwert plus/minus Standardabweichung"></svg>
        <table class="abw-tab">
          <thead><tr><th>x</th><th>x − <span class="ueb">x</span></th><th>(x − <span class="ueb">x</span>)²</th></tr></thead>
          <tbody></tbody>
        </table>
''' + regler('s3', 'w', 'blauer Wert', 0, 15, 1, 8, 'blau') + '\n' + regler('s3', 'c', 'alle verschieben', 0, 5, 1, 0, 'neutral') + '\n' + regler('s3', 'k', 'Abstände stauchen', 0, 1, 0.25, 1, 'neutral') + '''
        <figcaption>Die sieben Lernzeiten \\(3;\\ 7;\\ 2;\\ 0;\\ 8;\\ 2;\\ 6\\). Blau: der Wert \\(8\\). Grün: Mittelwert, Abweichungen und der Bereich von \\(\\bar{x} - s\\) bis \\(\\bar{x} + s\\). Fett in der Tabelle: der grösste Beitrag zur Summe. Tabellenwerte auf zwei Stellen gerundet.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Standardabweichung</div>
          <p>Die <b>Standardabweichung</b> \(s\) misst, wie weit die Werte typischerweise vom Mittelwert abweichen:</p>
          <p>\[s = \sqrt{\dfrac{(x_1 - \bar{x})^2 + (x_2 - \bar{x})^2 + \dots + (x_n - \bar{x})^2}{n - 1}}\]</p>
          <ol class="formelliste">
            <li>Mittelwert \(\bar{x}\) berechnen.</li>
            <li>Für jeden Wert die <b>Abweichung</b> \(x - \bar{x}\) bilden. Kontrolle: Die Summe der Abweichungen ist \(0\).</li>
            <li>Jede Abweichung quadrieren und die Quadrate zusammenzählen.</li>
            <li>Durch \(n - 1\) teilen: Das ist die <b>Varianz</b> \(s^2\).</li>
            <li>Wurzel ziehen: \(s = \sqrt{s^2}\).</li>
          </ol>
          <p>Für \(3;\ 7;\ 2;\ 0;\ 8;\ 2;\ 6\) mit \(\bar{x} = 4\): Abweichungen \(-1;\ 3;\ -2;\ -4;\ 4;\ -2;\ 2\), Quadrate \(1;\ 9;\ 4;\ 16;\ 16;\ 4;\ 4\), Summe \(54\). \(s^2 = \tfrac{54}{6} = 9\), \(s = 3\,\mathrm{h}\).</p>
          <p>\(s\) hat dieselbe Einheit wie die Daten. Sind alle Werte gleich, ist \(s = 0\). Verschiebst du alle Werte um denselben Betrag, bleibt \(s\) gleich.</p>
          <p class="komm">Geteilt wird durch \(n - 1\), weil die Daten eine Stichprobe sind (so die Themenseite 4.3).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Durch \(n\) teilen statt durch \(n - 1\).</p>
          <p>Die Wurzel vergessen und die Varianz als Standardabweichung angeben.</p>
          <p>Beim Quadrieren das Minus behalten: \((-2)^2 = 4\), nicht \(-4\).</p>
          <p>Aus «Summe der Abweichungen \(= 0\)» schliessen, dass \(s = 0\) ist. Diese Summe ist bei jedem Datensatz \(0\).</p>
        </div>
      </div>'''
_3a = [9, 17, 11, 12, 11]
assert sum(_3a) == 60 and st.mean(_3a) == 12 and [v - 12 for v in _3a] == [-3, 5, -1, 0, -1] and qs(_3a) == 36 and st.stdev(_3a) == 3
_3b = [4.6, 4.2, 4.6, 4.6]
assert nah(sum(_3b), 18) and nah(st.mean(_3b), 4.5) and nah(qs(_3b), 0.12) and nah(0.12 / 3, 0.04) and nah(st.stdev(_3b), 0.2)
_3c = [2, 4, 9]
assert st.mean(_3c) == 5 and [v - 5 for v in _3c] == [-3, -1, 4] and qs(_3c) == 26 and round(13 ** 0.5, 2) == 3.61
_3dA, _3dB, _3dC = [5] * 5, [4, 4, 5, 6, 6], [1, 3, 5, 7, 9]
assert st.mean(_3dB) == 5 == st.mean(_3dC) and qs(_3dB) == 4 and st.stdev(_3dB) == 1 and qs(_3dC) == 40 and st.stdev(_3dA) == 0
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 4, r'Fünf Messwerte: \(9;\ 17;\ 11;\ 12;\ 11\). Berechne Mittelwert, Varianz und Standardabweichung. Schreib die Abweichungen und ihre Quadrate auf.',
     r'<p>\(\bar{x} = \tfrac{60}{5} = 12\).</p><p>Abweichungen: \(-3;\ 5;\ -1;\ 0;\ -1\) (Summe \(0\)). Quadrate: \(9;\ 25;\ 1;\ 0;\ 1\), Summe \(36\).</p><p>\(s^2 = \tfrac{36}{5 - 1} = 9\), \(s = \sqrt{9} = 3\).</p>', ''),
    ('3b', 3, r'Vier Noten: \(4.6;\ 4.2;\ 4.6;\ 4.6\). Berechne die Standardabweichung.',
     r'<p>\(\bar{x} = \tfrac{18}{4} = 4.5\). Abweichungen: \(0.1;\ -0.3;\ 0.1;\ 0.1\). Quadrate: \(0.01;\ 0.09;\ 0.01;\ 0.01\), Summe \(0.12\).</p><p>\(s^2 = \tfrac{0.12}{3} = 0.04\), \(s = \sqrt{0.04} = 0.2\).</p>', ''),
    ('3c', 2, r'Werte: \(2;\ 4;\ 9\). Jemand rechnet: «Die Abweichungen sind \(-3\), \(-1\) und \(4\). Ihre Summe ist \(0\), also ist \(s = 0\).» Was ist falsch? Berechne \(s\).',
     r'<p>Die Summe der Abweichungen ist bei jedem Datensatz \(0\). Darum werden die Abweichungen zuerst quadriert.</p><p>Quadrate: \(9;\ 1;\ 16\), Summe \(26\). \(s^2 = \tfrac{26}{2} = 13\), \(s = \sqrt{13} \approx 3.61\).</p><p class="komm">\(s = 0\) gibt es nur, wenn alle Werte gleich sind.</p>', ''),
    ('3d', 3, r'Drei Gruppen mit je fünf Werten und demselben Mittelwert \(5\). Ordne die Gruppen ohne Rechnung nach der Grösse ihrer Standardabweichung. Berechne dann \(s\) für Gruppe B.',
     r'<p>A: Alle Werte sind gleich, \(s = 0\). B: Die Werte liegen nahe am Mittelwert. C: Die Werte liegen weit auseinander. Also \(s_A < s_B < s_C\).</p><p>Gruppe B: \(4;\ 4;\ 5;\ 6;\ 6\). Abweichungen \(-1;\ -1;\ 0;\ 1;\ 1\), Quadrate \(1;\ 1;\ 0;\ 1;\ 1\), Summe \(4\). \(s^2 = \tfrac{4}{4} = 1\), \(s = 1\).</p><p class="komm">Zum Vergleich Gruppe C: Summe der Quadrate \(16 + 4 + 0 + 4 + 16 = 40\), \(s = \sqrt{10} \approx 3.16\).</p>',
     '\n            <div class="bildpaar">' + punktbild(_3dA, 0, 10, 'Gruppe A') + punktbild(_3dB, 0, 10, 'Gruppe B') + punktbild(_3dC, 0, 10, 'Gruppe C') + '</div>'),
])
assert round(10 ** 0.5, 2) == 3.16
k3 = kapitel(3, 'standardabweichung', 'Standardabweichung', 45,
             r'Du berechnest die Standardabweichung einer kleinen Stichprobe Schritt für Schritt ohne Hilfsmittel und deutest sie als typische Abweichung vom Mittelwert.',
             ('g4-3-lp-standardabweichung', 'Die Standardabweichung'),
             sim3, ('g4-3-lp-kontrolle-standardabweichung', 'Kontrollfragen zur Standardabweichung'),
             fest3, [uebung('quadratsumme', 'Summe der Quadrate'), uebung('standardabweichung', 'Standardabweichung')],
             auf3, f'<a href="{TA}#definition">Themenseite 4.3, Standardabweichung</a> · 🧪 <a href="../simulationen/standardabweichung.html">Simulation Standardabweichung</a>: die Quadrate als Flächen sehen', komp='K1')

# ------------------------------------------------------------------ Kapitel 4
def blatt(z0, z1):
    b12 = ' class="wert" data-zelle="B12"'
    zeilen = ''.join(f'<tr><th>{z}</th><td{b12 if z == 12 else ""}>{K22[z - 2]}</td></tr>' for z in range(z0, z1 + 1))
    return f'<table class="blatt"><thead><tr><th></th><th>B</th></tr></thead><tbody>{zeilen}</tbody></table>'


def fz(formel, schl, farbe='', lang=False):
    return f'<div class="fz{" lang" if lang else ""}"><code>{formel}</code><span class="erg{(" " + farbe) if farbe else ""}" data-erg="{schl}"></span></div>'


sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="tabkalk">
          <div class="blaetter">''' + blatt(2, 12) + blatt(13, 23) + '''</div>
          <div class="formeln" aria-live="polite">
            ''' + '\n            '.join([fz('=ANZAHL(B2:B23)', 'anzahl'), fz('=MIN(B2:B23)', 'min'), fz('=MAX(B2:B23)', 'max'),
                                         fz('=MITTELWERT(B2:B23)', 'mittelwert', 'gruen'), fz('=STABW.S(B2:B23)', 'stabw', 'gruen'),
                                         fz('=MEDIAN(B2:B23)', 'median', 'orange'), fz('=QUARTILE.INKL(B2:B23; 1)', 'q1', 'orange'),
                                         fz('=QUARTILE.INKL(B2:B23; 3)', 'q3', 'orange'),
                                         fz('=QUARTILE.INKL(B2:B23; 3) - QUARTILE.INKL(B2:B23; 1)', 'qd', 'orange', lang=True), fz('=MODUS.EINF(B2:B23)', 'modus')]) + '''
          </div>
        </div>
''' + regler('s4', 'w', 'Wert in B12', 0, 80, 1, 8, 'rot') + '''
        <figcaption>Die Lernzeiten der ganzen Klasse stehen in den Zellen B2 bis B23 (hier in zwei Blöcken gezeigt). Der Regler ändert nur die Zelle B12; richtig wäre dort \\(8\\). Rechts: was die Formeln liefern, auf zwei Stellen gerundet. Die Quartile rechnet das Programm nach einem eigenen Verfahren; bei dieser Liste kommt dasselbe heraus wie von Hand, bei den meisten anderen nicht.</figcaption>
      </figure>'''
TA1 = [12, 12, 14, 15, 17, 18, 20]                         # Themenseite 4.3, Aufgabe A1
assert quart(TA1) == (12, 15, 18) and (inkl(TA1, .25), inkl(TA1, .75)) == (13, 17.5)
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Formeln und Proben</div>
          <p>Bei grossen Stichproben rechnet die Tabellenkalkulation. Stehen die Werte in B2 bis B23:</p>
          <ul class="formelliste">
            <li><code>=MITTELWERT(B2:B23)</code> liefert \(\bar{x}\), <code>=MEDIAN(B2:B23)</code> liefert \(\tilde{x}\), <code>=MODUS.EINF(B2:B23)</code> den Modus (gibt es mehrere Modi, nennt die Formel nur einen).</li>
            <li><code>=STABW.S(B2:B23)</code> liefert die Standardabweichung \(s\) der Stichprobe (geteilt durch \(n - 1\)).</li>
            <li><code>=QUARTILE.INKL(B2:B23; 1)</code> liefert ein unteres, <code>=QUARTILE.INKL(B2:B23; 3)</code> ein oberes Quartil; die Differenz der beiden Formeln ist eine Quartilsdifferenz, jeweils nach dem Verfahren des Programms.</li>
            <li><code>=MIN(B2:B23)</code> und <code>=MAX(B2:B23)</code> liefern den kleinsten und den grössten Wert, <code>=ANZAHL(B2:B23)</code> die Anzahl.</li>
          </ul>
          <p><b>Vorsicht bei den Quartilen:</b> <code>QUARTILE.INKL</code> rechnet nach einem anderen Verfahren als «Median der Hälften». Für \(12;\ 12;\ 14;\ 15;\ 17;\ 18;\ 20\) ist von Hand \(Q_1 = 12\) und \(Q_3 = 18\), das Programm liefert \(13\) und \(17.5\). Beides ist nach dem jeweiligen Verfahren richtig; bei grossen Stichproben wird der Unterschied meist klein. In diesem Leitprogramm und im Gesamttest gilt der Median der Hälften. Kontrolliere deine Quartile von Hand darum nicht mit dieser Formel.</p>
          <p>Brauchst du bei einer grossen Stichprobe die Quartile nach dem Verfahren dieses Leitprogramms, hilft das Programm trotzdem: Sortiere die Spalte aufsteigend und nimm den Median jeder Hälfte. Bei \(22\) sortierten Werten in B2 bis B23 sind das <code>=MEDIAN(B2:B12)</code> und <code>=MEDIAN(B13:B23)</code>.</p>
          <p><b>Plausibilität prüfen</b> heisst, ein Ergebnis nicht blind zu übernehmen:</p>
          <ul class="formelliste">
            <li>Stimmt die Anzahl der Werte?</li>
            <li>Mittelwert und Median liegen nie unter dem kleinsten und nie über dem grössten Wert.</li>
            <li>\(s\) ist nie negativ und nie grösser als die Spannweite.</li>
            <li>Liegen Mittelwert und Median weit auseinander: Minimum und Maximum ansehen. Oft steckt ein Tippfehler oder ein Ausreisser dahinter, ein Wert weit weg von den anderen.</li>
          </ul>
          <p class="komm">Die Formelnamen gelten für deutsch eingestellte Programme; die englischen Namen stehen auf der Themenseite 4.3.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Ein Ergebnis übernehmen, ohne es anzusehen: Das Programm rechnet richtig, aber mit dem, was eingetippt wurde.</p>
          <p>Der Bereich erfasst nicht alle Werte oder eine Zeile zu viel, etwa eine Summenzeile. Die Probe mit <code>ANZAHL</code> zeigt es: Die Formel zählt die Zahlen im Bereich.</p>
          <p><code>STABW.N</code> statt <code>STABW.S</code> nehmen: <code>STABW.N</code> teilt durch \(n\) und liefert einen etwas kleineren Wert.</p>
          <p>Ein Quartil aus dem Programm für falsch halten, weil es vom Wert der Handrechnung abweicht.</p>
        </div>
      </div>'''
zusatz4 = '''
      <p class="komm">Mit dem Taschenrechner: Der TI-30X Pro MathPrint berechnet aus einer eingetippten Liste die Anzahl, den Mittelwert und den Median. Wie das geht, zeigt dieser Clip der Themenseite.</p>
      ''' + clipkarte('g4-3-ti30x-lagemasse', 'Lagemasse: aus einer Datenreihe mit dem Rechner')
_4d = [18, 20, 22, 25, 27, 30, 31, 36]
_4a = K22[:7] + [70] + K22[8:]                             # Tippfehler in B9 (richtig 7) — anders als Clip und Simulation (B12 = 80)
assert K22[7] == 7 and round(st.mean(_4a), 2) == 7.14 and round(st.stdev(_4a), 2) == 14.15 and st.median(_4a) == 4 and st.mode(_4a) == 4
assert quart(_4a) == (3, 4, 5) and (inkl(_4a, .25), inkl(_4a, .75)) == (3, 5) and sorted(K22)[:11][5] == 3 and sorted(K22)[11:][5] == 5
assert quart(_4d) == (21, 26, 30.5) and 30.5 - 21 == 9.5 and (inkl(_4d, .25), inkl(_4d, .75)) == (21.5, 30.25) and 181 - 2 + 1 == 180 and 6 - 1 == 5
auf4 = test('t4', 'Aufgaben · Kapitel 4', 10, [
    ('4a', 3, r'Am eigenen Gerät: Tippe die \(22\) Lernzeiten aus der Simulation in die Zellen B2 bis B23 einer Tabellenkalkulation. Lass Mittelwert, Median, Modus und Standardabweichung berechnen, dazu die Quartilsdifferenz als Differenz der beiden Quartilformeln. Ersetze danach den Wert in B9 durch \(70\) (ein Tippfehler für \(7\)) und notiere, welche der fünf Zahlen sich ändern.',
     r'<p>Formeln: <code>=MITTELWERT(B2:B23)</code>, <code>=MEDIAN(B2:B23)</code>, <code>=MODUS.EINF(B2:B23)</code>, <code>=STABW.S(B2:B23)</code>, <code>=QUARTILE.INKL(B2:B23; 3) - QUARTILE.INKL(B2:B23; 1)</code>.</p><p>Ergebnisse: \(\bar{x} \approx 4.27\), \(\tilde{x} = 4\), Modus \(4\), \(s \approx 1.86\), Quartilsdifferenz \(5 - 3 = 2\).</p><p>Mit \(70\) in B9: \(\bar{x} \approx 7.14\) und \(s \approx 14.15\). Median, Modus und Quartilsdifferenz bleiben \(4\), \(4\) und \(2\).</p><p class="komm">Bei dieser Liste liefert das Programm dieselben Quartile wie der Median der Hälften (sortiert: <code>=MEDIAN(B2:B12)</code> gibt \(3\), <code>=MEDIAN(B13:B23)</code> gibt \(5\)). Weicht dein Ergebnis ab, prüf mit <code>=ANZAHL(B2:B23)</code>, ob wirklich \(22\) Werte erfasst sind.</p>', ''),
    ('4b', 2, r'In einer Tabelle stehen Messwerte in den Zellen C2 bis C181. Wie viele Werte sind das? Schreib die Formeln für den Mittelwert und für die Standardabweichung der Stichprobe auf.',
     r'<p>\(181 - 2 + 1 = 180\) Werte.</p><p><code>=MITTELWERT(C2:C181)</code> und <code>=STABW.S(C2:C181)</code>.</p>', ''),
    ('4c', 2, r'Eine Liste enthält Zeugnisnoten von \(1\) bis \(6\). Das Programm zeigt den Mittelwert \(4.4\) und die Standardabweichung \(7.2\). Welche der beiden Zahlen kann nicht stimmen? Begründe.',
     r'<p>Die Standardabweichung \(7.2\) kann nicht stimmen: Sie ist nie grösser als die Spannweite, und die ist bei Noten höchstens \(6 - 1 = 5\).</p><p>Der Mittelwert \(4.4\) liegt zwischen \(1\) und \(6\); er ist möglich.</p><p class="komm">Eine mögliche Ursache: In einer Zelle steht ein Tippfehler, etwa \(45\) statt \(4.5\).</p>', ''),
    ('4d', 3, r'Rangliste: \(18;\ 20;\ 22;\ 25;\ 27;\ 30;\ 31;\ 36\). Bestimme von Hand \(Q_1\), \(Q_3\) und die Quartilsdifferenz. Das Programm liefert mit <code>QUARTILE.INKL</code> die Werte \(21.5\) und \(30.25\). Hat es sich verrechnet?',
     r'<p>Untere Hälfte \(18;\ 20;\ 22;\ 25\): \(Q_1 = \tfrac{20 + 22}{2} = 21\). Obere Hälfte \(27;\ 30;\ 31;\ 36\): \(Q_3 = \tfrac{30 + 31}{2} = 30.5\). \(\text{QD} = 30.5 - 21 = 9.5\).</p><p>Das Programm hat sich nicht verrechnet. <code>QUARTILE.INKL</code> benutzt ein anderes Verfahren als «Median der Hälften»; darum weichen die Werte bei kleinen Stichproben leicht ab.</p>', ''),
])
k4 = kapitel(4, 'hilfsmittel', 'Grosse Stichproben: Hilfsmittel und Plausibilität', 40,
             r'Du lässt die Masszahlen einer grossen Stichprobe von der Tabellenkalkulation berechnen und prüfst, ob die Ergebnisse stimmen können.',
             ('g4-3-lp-hilfsmittel', 'Grosse Stichproben und Plausibilität'),
             sim4, ('g4-3-lp-kontrolle-hilfsmittel', 'Kontrollfragen zu Hilfsmitteln und Plausibilität'),
             fest4, [uebung('formel', 'Welche Formel?'), uebung('plausibel', 'Kann das stimmen?')],
             auf4, f'<a href="{TA}#darstellungen">Themenseite 4.3, Tabellenkalkulation</a> · 🛠 <a href="../werkzeuge/kennzahlentrainer.html">Werkzeug Kennzahlentrainer</a>: eigene Daten mit Rechenweg auswerten', komp='K1', zusatz=zusatz4)

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 156" role="img" aria-label="Zahlenstrahl von 0 bis 40 000 Franken mit sieben Löhnen; Marken für Median mit Quartilsdifferenz und Mittelwert mit Standardabweichung"></svg>
''' + regler('s5', 'w', 'Lohn der Inhaberin', 3000, 40000, 500, 25000, 'rot') + f'''
        <figcaption>Monatslöhne in einem kleinen Betrieb: sechs Angestellte mit \\(3500;\\ 3800;\\ 4000;\\ 4200;\\ 4400;\\ 4600\\) Franken (blau) und die Inhaberin (rot). Orange: Median und Quartilsdifferenz. Grün: Mittelwert und Standardabweichung.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Welche Masszahl wann</div>
          <table class="wertetab">
            <tr><th class="links">Daten</th><th>Lagemass</th><th>Streumass</th></tr>
            <tr><td class="links">etwa symmetrisch, ohne Ausreisser</td><td>Mittelwert \(\bar{x}\)</td><td>Standardabweichung \(s\)</td></tr>
            <tr><td class="links">schief oder mit Ausreissern</td><td>Median \(\tilde{x}\)</td><td>Quartilsdifferenz QD</td></tr>
            <tr><td class="links">Merkmal ohne Reihenfolge (Verkehrsmittel)</td><td>Modus</td><td>—</td></tr>
          </table>
          <p>Ein <b>Ausreisser</b> ist ein Wert, der weit von den übrigen entfernt liegt. Eine Masszahl heisst <b>robust</b>, wenn ein Ausreisser sie kaum verändert. Median und Quartilsdifferenz sind robust, weil sie nur mit Rängen arbeiten. Mittelwert und Standardabweichung rechnen mit jedem Wert und reagieren auf Ausreisser stark.</p>
          <p>Löhne \(3500;\ 3800;\ 4000;\ 4200;\ 4400;\ 4600;\ 25\,000\) Franken: \(\bar{x} \approx 7071\) und \(s \approx 7914\), aber \(\tilde{x} = 4200\) und \(\text{QD} = 800\).</p>
          <p>Robust heisst nicht immer besser: Wer aus einer Masszahl die <b>Summe</b> berechnen will (Lohnsumme, Gesamtverbrauch), braucht den Mittelwert, denn Mittelwert mal Anzahl gibt die Summe.</p>
          <p>Liegen Mittelwert und Median weit auseinander, sind die Daten schief oder enthalten Ausreisser.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Der Median ist immer die bessere Zahl.» Es kommt auf die Frage an: typischer Wert oder Summe?</p>
          <p>Die Paare mischen: Zum Mittelwert gehört die Standardabweichung, zum Median die Quartilsdifferenz.</p>
          <p>Bei Messwerten den Modus angeben, obwohl kaum ein Wert zweimal vorkommt.</p>
          <p>Einen Ausreisser einfach streichen. Zuerst klären, ob er ein Fehler ist oder ein echter Wert.</p>
        </div>
      </div>'''
_5b = [2, 3, 3, 4, 5, 25]
assert sum(_5b) == 42 and st.mean(_5b) == 7 and st.median(_5b) == 3.5 and len([v for v in _5b if v < 7]) == 5
_5d = [0] * 5 + [1] * 4 + [2] * 2 + [3] + [9]
assert len(_5d) == 13 and sum(_5d) == 20 and round(20 / 13, 2) == 1.54 and st.median(_5d) == 1
auf5 = test('t5', 'Aufgaben · Kapitel 5', 11, [
    ('5a', 4, r'Welches Lagemass passt? Begründe jeweils in einem Satz. (1) Anzahl Follower der Konten einer Klasse: die meisten haben einige hundert, ein Konto hat \(250\,000\). (2) Lieblingssportart der Lernenden einer Schule. (3) Füllmengen von \(500\) Flaschen einer Abfüllmaschine, symmetrisch um \(500\,\mathrm{ml}\) verteilt. (4) Ein Restaurant will aus den Ausgaben pro Gast den Tagesumsatz hochrechnen.',
     r'<p>(1) Median: Das eine riesige Konto zieht den Mittelwert weit nach oben, den Median nicht.</p><p>(2) Modus: Sportarten haben keine Reihenfolge; man kann nur zählen, welche am häufigsten genannt wird.</p><p>(3) Mittelwert: Die Daten sind symmetrisch und ohne Ausreisser; dazu passt die Standardabweichung als Streumass.</p><p>(4) Mittelwert: Mittelwert mal Anzahl Gäste gibt die Summe. Mit dem Median geht das nicht.</p>', ''),
    ('5b', 3, r'Eine Kellnerin erhält an sechs Tischen Trinkgeld in Franken: \(2;\ 3;\ 3;\ 4;\ 5;\ 25\). Berechne Mittelwert und Median. Welche der beiden Zahlen beschreibt ein typisches Trinkgeld besser? Begründe.',
     r'<p>\(\bar{x} = \tfrac{42}{6} = 7\) Franken. Rangliste \(2;\ 3;\ 3;\ 4;\ 5;\ 25\): \(\tilde{x} = \tfrac{3 + 4}{2} = 3.5\) Franken.</p><p>Der Median beschreibt das typische Trinkgeld besser: Fünf der sechs Tische geben weniger als den Mittelwert von \(7\) Franken. Der eine Wert \(25\) zieht den Mittelwert nach oben.</p>', ''),
    ('5c', 2, r'Zwei Klassen haben denselben Test geschrieben. Was lässt sich aus den Masszahlen über die Noten der Klasse Q sagen, verglichen mit der Klasse P?',
     r'<p>Die Noten der Klasse Q streuen stärker: Ihre Standardabweichung ist mehr als doppelt so gross.</p><p>In Q liegt der Mittelwert deutlich unter dem Median. Das spricht für schiefe Daten: Einige sehr tiefe Noten ziehen den Mittelwert nach unten, während die Hälfte der Klasse \(4.9\) oder mehr erreicht hat.</p>',
     '\n            <table class="wertetab"><tr><th>Klasse</th><th>Mittelwert</th><th>Median</th><th>Standardabweichung</th></tr><tr><td>P</td><td>4.4</td><td>4.5</td><td>0.6</td></tr><tr><td>Q</td><td>4.4</td><td>4.9</td><td>1.3</td></tr></table>'),
    ('5d', 2, r'Das Punktdiagramm zeigt die Anzahl Absenzen von \(13\) Lernenden in einem Semester. Entscheide ohne Rechnung: Ist der Mittelwert grösser oder kleiner als der Median? Prüfe danach mit einer Rechnung.',
     r'<p>Die Daten sind schief: Die meisten Werte liegen bei \(0\) bis \(2\), ein Wert liegt weit rechts bei \(9\). Er zieht den Mittelwert nach oben, also ist der Mittelwert grösser als der Median.</p><p>Rechnung: \(\tilde{x}\) ist der Wert mit Rang \(7\), also \(1\). \(\bar{x} = \tfrac{5 \cdot 0 + 4 \cdot 1 + 2 \cdot 2 + 3 + 9}{13} = \tfrac{20}{13} \approx 1.54\).</p>',
     '\n            ' + punktbild(_5d, 0, 9, name='Anzahl Absenzen')),
])
k5 = kapitel(5, 'entscheiden', 'Welche Masszahl passt?', 35,
             r'Du entscheidest für eine Situation, welches Lagemass und welches Streumass passt, und begründest die Wahl mit der Form der Daten und mit der Frage, die beantwortet werden soll.',
             ('g4-3-lp-entscheiden', 'Welche Masszahl passt?'),
             sim5, ('g4-3-lp-kontrolle-entscheiden', 'Kontrollfragen zur Wahl der Masszahl'),
             fest5, [uebung('welche', 'Welches Lagemass?'), uebung('wirkung', 'Was ändert sich?', 'Neue Zahlen')],
             auf5, f'<a href="{TA}#theorie">Themenseite 4.3, Robustheit und Wahl der Masszahl</a>', komp='K2')

# ------------------------------------------------------------------ Vorwissen
_0a = [5.2, 4.8, 6, 4.8, 5.5]
assert sorted(_0a) == [4.8, 4.8, 5.2, 5.5, 6] and sorted(_0a).index(5.5) + 1 == 4
assert (12 + 7 + 5) / 3 == 8 and (4.5 + 5.5) / 2 == 5 and (-3) ** 2 == 9 and 0.5 ** 2 == 0.25 and round(1.2 ** 2, 2) == 1.44
assert 49 ** 0.5 == 7 and round(0.36 ** 0.5, 9) == 0.6 and 42 - 3 + 1 == 40
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 4.1, 1.4</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Werte zur Rangliste ordnen und Ränge angeben, Quadrate und Quadratwurzeln ohne Rechner bestimmen, einen Zellbereich lesen. Wenn die Rangliste wackelt: <a href="datenanalyse-grundlagen.html">Leitprogramm Datenanalyse: Grundlagen</a> (Teilgebiet 4.1). Quartile kommen schon im <a href="diagramme.html">Leitprogramm Datenanalyse: Diagramme</a> (Teilgebiet 4.2, Boxplot) vor; Kapitel 2 ruft sie nochmals auf. Wenn Quadrate und Wurzeln wackeln: <a href="../grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html">Teilgebiet 1.4</a>.</p>
      ''' + clipkarte('g1-4-wurzel-umkehrung', 'Potenzen: die Quadratwurzel macht hoch 2 rückgängig') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Urliste: \(5.2;\ 4.8;\ 6;\ 4.8;\ 5.5\). Schreib die Rangliste auf. Welchen Rang hat der Wert \(5.5\)?',
     r'<p>Rangliste: \(4.8;\ 4.8;\ 5.2;\ 5.5;\ 6\). Der Wert \(5.5\) hat den Rang \(4\).</p><p class="komm">Die Rangliste brauchst du ab Kapitel 1 für den Median.</p>', ''),
    ('0b', 2, r'Berechne ohne Rechner: \((12 + 7 + 5) : 3\) und \((4.5 + 5.5) : 2\).',
     r'<p>\(24 : 3 = 8\) und \(10 : 2 = 5\).</p>', ''),
    ('0c', 3, r'Berechne ohne Rechner: \((-3)^2\); \(0.5^2\); \(1.2^2\).',
     r'<p>\((-3)^2 = 9\); \(0.5^2 = 0.25\); \(1.2^2 = 1.44\).</p><p class="komm">Quadrate negativer Zahlen und von Dezimalzahlen braucht Kapitel 3.</p>', ''),
    ('0d', 2, r'Berechne ohne Rechner: \(\sqrt{49}\) und \(\sqrt{0.36}\).',
     r'<p>\(\sqrt{49} = 7\) und \(\sqrt{0.36} = 0.6\).</p>', ''),
    ('0e', 1, r'Wie viele Zellen umfasst der Bereich C3:C42?',
     r'<p>\(42 - 3 + 1 = 40\) Zellen.</p><p class="komm">Bereiche liest du in Kapitel 4.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Teile, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/masszahlen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 4.3 · Kapitel 1–5</span><span class="zeit">≈ 30 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg und Begründungen. Teil A ohne Hilfsmittel; für die Teile B und C ist ein Taschenrechner erlaubt, aber nicht nötig.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>22 – 25 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>17 – 21 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1 und 2; G2 → 3; G3 → 1 und 2; G4 → 4; G5 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g4-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/masszahlen.html">Lernpfad 4.3 Masszahlen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

ZEITEN = [('Vorwissen', 10), ('K1', 40), ('K2', 35), ('K3', 45), ('K4', 40), ('K5', 35), ('Gesamttest', 30)]
GESAMT = sum(z for _, z in ZEITEN)
assert GESAMT == 235

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Datenanalyse: Masszahlen, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/masszahlen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm Lineare Gleichungen,
     Vorbild Leitprogramm Datenanalyse: Grundlagen.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 4.3 «Masszahlen» der Datenanalyse — Kompetenzen wörtlich wie in der RLP-Box
     der Themenseite grundlagen/g4-3-masszahlen.html:
       K1  «Lagemasse (Mittelwert, Median, Modus) und Streumasse (Standardabweichung, Quartilsdifferenz) von kleinen
            Stichproben auch ohne Hilfsmittel und von grossen Stichproben mit Hilfsmitteln berechnen, interpretieren
            sowie auf ihre Plausibilität hin prüfen»
       K2  «entscheiden, wann welche Masszahl relevant ist»

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1, Lagemasse ohne Hilfsmittel, interpretieren | 1 | 1a–1e | G1 a, G3 a, G3 c (Mittelwert und Median im Vergleich)
       K1, Quartilsdifferenz ohne Hilfsmittel, interpretieren | 2 | 2a–2d | G1 b, G1 c, G3 a, G3 b
       K1, Standardabweichung ohne Hilfsmittel, interpretieren | 3 | 3a–3d | G2
       K1, grosse Stichproben mit Hilfsmitteln, Plausibilität | 4 | 4a–4d (4a am eigenen Gerät, mit Quartilsdifferenz) | G4
       K2 | 5 | 5a–5d | G5
     Hilfsmittel: Kapitel 1 bis 3 und Teil A des Gesamttests ohne Rechner (Zahlen so gewählt, dass es aufgeht).
     Kapitel 4 verlangt, die Tabelle am eigenen Gerät nachzubauen (4a); die Simulation ersetzt das Programm nicht.
     Der Gesamttest ist auf Papier lösbar (Formeln aufschreiben, Ausgaben beurteilen).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 4.1, 1.4 | g1-4-wurzel-umkehrung (Themenseite 1.4) | — | — | — | 10
       1 | Mittelwert, Median, Modus | K1 | g4-3-lp-lagemasse, -kontrolle-lagemasse | Simulation «Ein Wert wandert», 7 Aufgaben | sieben Lernzeiten 3; 7; 2; 0; 8; 2; 6 (eigenes Beispiel in der Datenwelt der Themenseite 4.1) | Median aus der Urliste, Rang statt Wert | 40
       2 | Quartile, Quartilsdifferenz | K1 | g4-3-lp-quartile, -kontrolle-quartile | Simulation «Hälften bilden», 7 Aufgaben | dieselben Lernzeiten; Verfahren «Median der Hälften» (Themenseite 4.3) | Median in die Hälften mitnehmen | 35 (Quartile sind aus 4.2 bekannt; neu ist die Quartilsdifferenz als Streumass)
       3 | Standardabweichung | K1 | g4-3-lp-standardabweichung, -kontrolle-standardabweichung | Simulation «Abweichungstabelle», 7 Aufgaben | dieselben Lernzeiten: Quadratsumme 54, s = 3 | durch n teilen, Wurzel vergessen | 45
       4 | Tabellenkalkulation, Plausibilität | K1 | g4-3-lp-hilfsmittel, -kontrolle-hilfsmittel; dazu g4-3-ti30x-lagemasse (Themenseite) | Simulation «Tabelle mit Tippfehler», 6 Aufgaben | Urliste der Klasse, n = 22 (Themenseite 4.1); 12; 12; 14; 15; 17; 18; 20 (Themenseite 4.3, A1) | Ergebnis ungeprüft übernehmen | 40 (4a am eigenen Gerät)
       5 | Masszahl wählen | K2 | g4-3-lp-entscheiden, -kontrolle-entscheiden | Simulation «Löhne mit Ausreisser», 6 Aufgaben | Löhne 3500 … 4600 und 25 000 (Themenseite 4.3, Robustheit) | «Median ist immer besser» | 35
       Gesamttest | 30
     Zeiten: 10 + 40 + 35 + 45 + 40 + 35 + 30 = 235 min (5 bis 6 Lektionen à 45 min). Clips: 10 eigene + 2 bestehende.
     Punkte: Vortest 10, Kapitel 12 · 11 · 12 · 10 · 11, Gesamttest 25 (A 15, B 5, C 5).

     Kern: K1 und K2. Keine Vertiefung.
     Bewusst weggelassen:
       Boxplot und die Faustregel 1.5 · QD für Ausreisser → Teilgebiet 4.2 (RLP: Boxplot gehört zu den Diagrammen) und
         Simulation Boxplot. «Ausreisser» heisst hier nur: ein Wert, der weit von den übrigen entfernt liegt.
       Spannweite → auf der Themenseite 4.3, im RLP nicht genannt; hier ein Satz im Clip und im Festhalten von Kapitel 2
         und als Schranke für s in Kapitel 4; im Gesamttest nur als Schranke für s (G4 d).
       Mittelwert aus einer Häufigkeitstabelle, klassierte Daten → Themenseite 4.3 und Clip g4-3-ti30x-haeufigkeiten.
       Taschenrechner: nur der Verweis auf den bestehenden Clip (n, Mittelwert, Median aus einer Liste). Standardabweichung
         und Quartile am TI-30X Pro MathPrint sind in keinem bestehenden Clip belegt und fehlen darum.
       Varianz als eigene Masszahl → nur als Zwischenschritt benannt.

     Konventionen wie auf der Themenseite: Dezimalpunkt; Listen mit Strichpunkt; x̄, x̃, x̂; Q1 und Q3 als Median der
     Hälften (bei ungeradem n gehört der Median zu keiner Hälfte); QD = Q3 − Q1; s mit n − 1; Formelnamen deutsch
     (MITTELWERT, MEDIAN, MODUS.EINF, STABW.S, QUARTILE.INKL) mit Strichpunkt zwischen den Argumenten.
     Bewusst anders als auf der Themenseite: Du-Form ohne «wir»; «Rang» statt «Position» (wie in Teilgebiet 4.1);
     «rund die mittlere Hälfte» statt «50 % der Werte» (bei kleinen Stichproben stimmt die Prozentangabe nicht genau).
     Farben: Daten blau · Median, Quartile, QD orange · Mittelwert, Abweichungen, s grün · Fehler und Ausreisser rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten
     → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/masszahlen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Datenanalyse: Masszahlen</h1>
      <p class="unter">Zuschauen, ausprobieren, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund ''' + str(GESAMT) + ''' Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 4.3</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Lagemasse</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Quartile</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Standardabweichung</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Hilfsmittel</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Masszahl wählen</span></a></li>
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
        <p class="komm">Kapitel 1 bis 3 löst du ohne Taschenrechner: Die Zahlen sind so gewählt, dass es aufgeht.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 4.3:</p>
        <ul>
          <li><b>K1</b> Lagemasse (Mittelwert, Median, Modus) und Streumasse (Standardabweichung, Quartilsdifferenz) von kleinen Stichproben auch ohne Hilfsmittel und von grossen Stichproben mit Hilfsmitteln berechnen, interpretieren sowie auf ihre Plausibilität hin prüfen — Kapitel 1 bis 4</li>
          <li><b>K2</b> entscheiden, wann welche Masszahl relevant ist — Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">Zu Kapitel 4 gehört, die Tabelle am eigenen Gerät nachzubauen (Aufgabe 4a): Die Simulation zeigt, was die Formeln liefern, sie ersetzt das Programm nicht.</p>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''">Themenseite 4.3</a> und in Teilgebiet 4.2 (<a href="diagramme.html">Leitprogramm Datenanalyse: Diagramme</a>): der Boxplot und Masszahlen aus Häufigkeitstabellen. Ausblick: Als Faustregel gilt ein Wert als Ausreisser, wenn er mehr als \\(1.5 \\cdot \\text{QD}\\) unter \\(Q_1\\) oder über \\(Q_3\\) liegt; die Themenseite 4.2 zeigt die Regel am Boxplot.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Datenanalyse: Masszahlen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten

# ------------------------------------------------------------------ Sperrliste (maschinell, HOWTO §15)
ZAHL = r'[-−]?\d+(?:\.\d+)?'
LISTE = re.compile(ZAHL + r'(?:\s*;\s*' + ZAHL + r'){2,}')


def listen(text):
    """Alle Zahlenlisten (≥ 3 Zahlen, mit Strichpunkt getrennt) eines Texts — HTML oder LaTeX."""
    t = re.sub(r'<svg.*?</svg>', lambda m: ' ' + ' '.join(re.findall(r'aria-label="([^"]*)"', m.group(0))) + ' ', text, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = htmlmod.unescape(t).replace('\\ ', ' ').replace('\\,', '').replace('\\(', ' ').replace('\\)', ' ').replace('\\;', ' ').replace('$', ' ')
    aus = []
    for m in LISTE.finditer(t):
        aus.append([float(x.replace('−', '-')) for x in re.findall(ZAHL, m.group(0))])
    return aus


def schl(l):
    return 'li|' + ' '.join('%g' % v for v in sorted(l))


quellen = {'Seite': listen(body)}
for datei in ('gesamttest.tex', 'bewertungspaket.tex'):
    p = R + 'downloads/leitprogramme/masszahlen/' + datei
    quellen[datei] = listen(open(p).read()) if os.path.exists(p) else []
quellen['Themenseite'] = listen(open(R + 'grundlagen/g4-3-masszahlen.html').read().replace(', ', '; '))
quellen['Clips'] = list(json.load(open(SP + 'feste-listen.json')).values()) if os.path.exists(SP + 'feste-listen.json') else []
# Was seine Zahlen nicht als Liste zeigt: Simulationen (Startzustand und Zustände, die eine Leistenaufgabe verlangt),
# Punktdiagramme der Aufgaben (stehen zusätzlich im aria-label), die Liste des verlinkten TI-Clips, Aufgabe 4a.
ZUSATZ = [D7, D8, K22, LOHN, [3, 7, 2, 0, 8, 2, 6, 4, 5], [3, 7, 2, 0, 8, 2, 6, 4, 5, 9], [3, 7, 2, 0, 8], [3, 7, 2, 0, 8, 2],
          [3, 7, 2, 0, 15, 2, 6], [3, 7, 2, 0, 3, 2, 6], [3, 7, 2, 0, 20, 2, 6], [3, 7, 2, 0, 2, 2, 6], [3, 7, 2, 0, 4, 2, 6, 4], [3, 7, 2, 0, 3, 2, 6, 4],
          [5, 9, 4, 2, 10, 4, 8], [3.5, 5.5, 3, 2, 6, 3, 5],
          _1a, _1c, _1d, _1e, _2a, _2b, _2c, _2dA, _2dB, _3a, _3b, _3c, _3dA, _3dB, _3dC, _4d, _5b, _5d, _0a, TA1, _4a,
          [3, 4, 4, 5, 5, 6, 9],                              # Clip g4-3-ti30x-lagemasse (verlinkt in Kapitel 4)
          [21, 15, 25, 17, 22], [21, 15, 25, 17]]            # Gesamttest G2 (im .tex steht nur die Viererliste)
quellen['Zusatz'] = ZUSATZ
SPERRE = []
for name, ls in quellen.items():
    for l in ls:
        if len(l) >= 3 and schl(l) not in SPERRE:
            SPERRE.append(schl(l))
# Plausibilität (Typ «plausibel»): kleinster und grösster Wert der festen Aufgaben (Kontrollclip 4, Gesamttest G4, Aufgabe 4c)
PL = [(158, 194), (12, 58), (1, 6)]
SPERRE += ['pl|%d|%d' % p for p in PL]
# Jede Liste der Aufgaben muss von der Maschine gefunden worden sein (sonst liest der Abgleich am Text vorbei)
_seite = {schl(l) for l in quellen['Seite']}
for l in (_1a, _1c, _2a, _2b, _2c, _2dA, _2dB, _3a, _3b, _3c, _3dB, _4d, _5b, _0a, D7, TA1):
    assert schl(l) in _seite, ('nicht im Seitentext gefunden', l)
# Feste Aufgaben paarweise verschieden (Kapitelaufgaben, Vortest, Kontrollfragen der Clips)
_fest = [_1a, _1c, _1d, _1e, _2a, _2b, _2c, _2dA, _2dB, _3a, _3b, _3c, _3dA, _3dB, _3dC, _4d, _5b, _5d, _0a] + \
        [l for k, l in (json.load(open(SP + 'feste-listen.json')).items() if os.path.exists(SP + 'feste-listen.json') else [])
         if k in ('Schulwege', 'Rangliste sechs Werte', 'Rangliste neun Werte', 'Fünf Messwerte')]
assert len({schl(l) for l in _fest}) == len(_fest), 'feste Aufgaben doppelt'

js = open(SP + 'seite.js').read()
assert js.count('/*SPERRE*/') == 1
js = js.replace('/*SPERRE*/', '\n      ' + ',\n      '.join(', '.join("'%s'" % s for s in SPERRE[a:a + 4]) for a in range(0, len(SPERRE), 4)) + '\n    ')
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(SPERRE), 'gesperrte Schlüssel;',
      ', '.join('%s %d' % (k, len(v)) for k, v in quellen.items()))
