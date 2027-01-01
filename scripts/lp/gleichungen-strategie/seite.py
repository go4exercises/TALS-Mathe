"""Baut leitprogramme/gleichungen-strategie.html aus einer Kapitelbeschreibung (25.12.2026).

  python3 scripts/lp/gleichungen-strategie/seite.py

Leitprogramm zur Themenseite SP 2.1 (schwerpunkt/s2-1-grundlagen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/terme-strukturen.html (Schwerpunktfach, Violett), mit eigenem
Titel und eigenen localStorage-Schlüsseln (lp-gleichungen-strategie-thema, lp-gleichungen-strategie-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/gleichungen-strategie.html'
NAME = 'Gleichungen: Typ und Strategie'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/terme-strukturen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Struktur-Blick auf Terme</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-terme-strukturen-', 'lp-gleichungen-strategie-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Terme und Strukturen', '\n/* ════════ Gleichungen: Typ und Strategie'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Struktur-Blick'),
                    alt.find('<script>\n/* Leitprogramm Gleichungen: Typ und Strategie')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Gleichungen: Typ und Strategie (25.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie in den Leitprogrammen Gleichungen: Grundlagen und
   Struktur-Blick auf Terme. Farben: linke Seite und x blau, rechte Seite und Umformung orange, Lösungen grün,
   Fehler, Scheinlösung und verlorene Lösung rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:440px}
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
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.sim-formel{line-height:1.75;text-align:center;font-family:var(--sans);font-size:.92rem}
.sim-formel .sim-gl{font-size:1.15em;font-weight:600}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)} .sim-formel .tx-rot{color:var(--rot)}
.nb{white-space:nowrap}
.bruch{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.15;font-size:.88em}
.bruch span + span{border-top:1.5px solid currentColor}
.sim-schalter{display:flex;flex-wrap:wrap;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:2px 0 8px}
.sim-wahl{font-family:var(--sans);font-size:.92rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.sl-grp[hidden]{display:none}
/* Kurven und Punkte: linke Seite blau (Grundklasse .kurve), rechte Seite orange, gespiegelter Ast gestrichelt */
.sim .k-orange,svg.mini .k-orange{stroke:var(--orange)}
.sim .k-strich{stroke-dasharray:6 5;stroke-width:2}
svg.mini .k-strich{stroke-dasharray:5 4}
.sim .pfeil,svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
.sim circle.p-gruen{fill:var(--gruen);stroke:var(--karte);stroke-width:1.5}
.sim circle.p-rot{fill:var(--karte);stroke:var(--rot);stroke-width:2.4}
.sim text.p-text{font-family:var(--sans);font-size:11.5px;font-weight:600;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
.sim text.p-gruen{fill:var(--gruen)} .sim text.p-rot{fill:var(--rot)}
/* echte Lösung, die beim Teilen verloren geht: grün gefüllt (Lösung), roter Rand (verloren) */
.sim circle.p-verloren{stroke:var(--rot);stroke-width:2.4}
.sim text.p-verloren{fill:var(--rot)}
.tb-band{fill:var(--orange);opacity:.1}
.tb-grenze{stroke:var(--rot);stroke-width:1.4;stroke-dasharray:5 4}
/* Wertetabelle (Kapitel 4) */
.tb-knoepfe{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;justify-content:center;margin:8px 0;font-family:var(--sans);font-size:.85rem;color:var(--tinte-2)}
.tb-knoepfe button{font-family:var(--sans);font-size:.82rem;cursor:pointer;border-radius:999px;padding:4px 12px;border:1px solid var(--linie);background:var(--karte);color:var(--tinte)}
.tb-knoepfe button.aktiv{background:var(--orange-hell);border-color:var(--orange-rand);font-weight:700}
table.wt{border-collapse:collapse;margin:6px auto 4px;font-family:var(--mono);font-size:.84rem}
table.wt th,table.wt td{border:1px solid var(--linie);padding:2px 10px;text-align:right}
table.wt th{font-family:var(--sans);font-weight:600;background:var(--papier-2);text-align:center}
table.wt .wt-x{font:inherit;color:var(--blau);background:none;border:0;padding:0 2px;cursor:pointer;text-decoration:underline dotted}
table.wt tr.wt-wechsel td{background:var(--rot-hell)}
table.wt tr.wt-wechsel .wt-f{font-weight:700}
table.wt tr.wt-null td{background:var(--gruen-hell);font-weight:700}
table.wt-klein{margin:8px 0 2px;font-size:.82rem}
@media(max-width:420px){table.wt th,table.wt td{padding:2px 5px}}
/* Simulation 4: Die ganze Zeile ist die Tippfläche (mindestens 32 px hoch). */
#sim4 table.wt tbody tr{cursor:pointer}
#sim4 table.wt tbody td{padding:6px 10px}
#sim4 table.wt tbody tr:hover td{box-shadow:inset 0 0 0 999px rgba(127,127,127,.08)}
@media(max-width:420px){#sim4 table.wt tbody td{padding:6px 5px}}
.frage .mini-reihe,.mini-reihe{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 6px}
svg.mini.gross{width:230px;max-width:100%}
/* Übungen */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:5.4em;max-width:100%}
.ue-eingabe input.menge{width:9em}
.ue-eingabe select{max-width:100%}
.ue-aufgabe{line-height:1.9}
/* Umformer: Verlauf wie im Heft — Gleichung links, die Umformung rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;align-items:center;gap:6px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-family:var(--sans);font-size:.82rem}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--sans);font-size:.92rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.uf-feld input{width:4.6em;max-width:100%;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.uf-feld input.uf-menge{width:9em}
.uf-feld input:focus{outline:none;border-color:var(--orange-rand)}
.uf-pruefen,.uf-werkzeug button{font-family:var(--sans);font-size:.8rem;cursor:pointer;border-radius:999px;padding:4px 12px;border:1px solid var(--orange-rand);background:var(--karte);color:var(--tinte)}
.uf-werkzeug{display:flex;gap:8px;justify-content:flex-end;margin-top:8px}
.uf-werkzeug button{border-color:var(--linie);color:var(--tinte-2)}
.uf-werkzeug button:disabled{opacity:.4;cursor:default}
.uf-rueck{font-family:var(--sans);font-size:.9rem;margin-top:10px;border-radius:7px}
.uf-rueck:empty{display:none}
.uf-rueck.richtig{background:var(--gruen-hell);border-left:4px solid var(--gruen-rand);padding:8px 12px}
.uf-rueck.falsch{background:var(--rot-hell);border-left:4px solid var(--rot-rand);padding:8px 12px}
.uf-rueck.hinweis{background:var(--papier-2);padding:8px 12px}
.uf-loesung{color:var(--gruen);font-size:1.02rem;padding:4px 2px;overflow-x:auto;max-width:100%}
.uf-probe{font-family:var(--sans);font-size:.88rem;margin:4px 2px 0;overflow-x:auto;max-width:100%}
.eingabehilfe{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);margin:6px 0 12px}
.eingabehilfe code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:3px 0}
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


def uebung(typ, titel):
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Zahlen</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def umformer(nr, label):
    """Der Umformer trägt seine Aufgaben selbst (Aufgabenleiste); die Knoten stehen in seite.js."""
    return f'''      <figure class="sim umformer" id="sim{nr}" aria-label="{label}">
        <div class="leiste" aria-live="polite"></div>
        <div class="uf-verlauf" aria-live="polite"></div>
        <p class="uf-frage"></p>
        <div class="uf-wahl"></div>
        <div class="uf-rueck" aria-live="polite"></div>
        <div class="uf-werkzeug"><button type="button" class="uf-zurueck">↶ Schritt zurück</button></div>
      </figure>'''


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


MENGE = ('<p class="eingabehilfe">Lösungsmengen tippst du so: <code>{-2; 2}</code>, <code>{3}</code>, leere Menge <code>{}</code>. '
         'Elemente mit Strichpunkt trennen, Dezimalzahlen mit Punkt.</p>')
LISTE = '<p class="eingabehilfe">Hier wählst du aus der Liste. Frag jedes Mal zuerst: Wo steht \\(x\\)?</p>'
ZAHLEN = ('<p class="eingabehilfe">Zahlen tippst du mit Dezimalpunkt und Minuszeichen: <code>-1.7</code>, <code>2.4</code>. '
          'Der Taschenrechner ist erlaubt.</p>')


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, hilfe, uebungen, aufgaben, mehr, komp):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 2.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
      {hilfe}
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


TS = '../schwerpunkt/s2-1-grundlagen.html'
LP_GG = 'gleichungen-grundlagen.html'
LP_LG = 'lineare-gleichungen.html'
LP_QG = 'quadratische-gleichungen.html'
LP_PW = 'potenzen-wurzeln.html'
LP_LOG = 'logarithmen.html'
LP_ZG = 'zahlen-grundoperationen.html'
LP_FG = 'funktionen-grundlagen.html'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 2.1 · GF 2.2 · GF 3.1 · SP 1.2 · SP 1.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Dieses Leitprogramm baut auf dem Grundlagenfach auf: Gleichung, Lösungsmenge, Probe und Äquivalenzumformung kennst du aus dem Leitprogramm <a href="''' + LP_GG + '''">Gleichungen: Grundlagen</a>. Dazu brauchst du Potenzen, Wurzeln, Logarithmen und den Betrag, und du kennst Funktionswert, Wertetabelle und Graph aus dem Leitprogramm <a href="''' + LP_FG + '''">Funktionen: Grundlagen</a>. In den Bildern dieses Leitprogramms musst du Kurven nur lesen: Jeder Schnittpunkt der beiden Kurven gehört zu einer Lösung. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('s2-1-anim-waage', 'Waage-Modell: beidseitig umformen, bis x allein dasteht') + '''
''' + test('t0', 'Vortest', 12, [
    ('0a', 2, r'Löse \(5x - 7 = 2x + 11\) und mach die Probe.',
     rf'<p>\(3x = 18\), also \(x = 6\). Probe: links \(5 \cdot 6 - 7 = 23\), rechts \(2 \cdot 6 + 11 = 23\). \(\mathbb{{L}} = \{{6\}}\).</p><p class="komm">Unsicher? Leitprogramme <a href="{LP_GG}#k2">Gleichungen: Grundlagen</a>, Kapitel 2, und <a href="{LP_LG}">Lineare Gleichungen</a>.</p>', ''),
    ('0b', 2, r'Löse \(x^2 - 2x - 15 = 0\).',
     rf'<p>\((x - 5)(x + 3) = 0\), also \(\mathbb{{L}} = \{{-3;\ 5\}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_QG}">Quadratische Gleichungen</a>.</p>', ''),
    ('0c', 2, r'Berechne ohne Taschenrechner: \(\sqrt[3]{125}\), \(\sqrt[4]{16}\), \(2^5\) und \(10^{-2}\).',
     rf'<p>\(5\); \(2\); \(32\); \(0.01\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_PW}">Potenzen und Wurzeln</a>, Kapitel 1 und 2.</p>', ''),
    ('0d', 2, r'Berechne ohne Taschenrechner: \(\log_2 8\), \(\lg 1000\) und \(\lg 0.1\).',
     rf'<p>\(3\), denn \(2^3 = 8\); \(3\), denn \(10^3 = 1000\); \(-1\), denn \(10^{{-1}} = 0.1\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_LOG}#k1">Logarithmen</a>, Kapitel 1 und 2.</p>', ''),
    ('0e', 2, r'Berechne \(|-7|\) und \(|3 - 8|\). Welche Zahlen haben den Betrag \(4\)?',
     rf'<p>\(7\); \(|-5| = 5\); die Zahlen \(4\) und \(-4\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_ZG}#k4">Zahlen und Grundoperationen</a>, Kapitel 4.</p>', ''),
    ('0f', 2, r'Gegeben ist \(f(x) = 2x^2 - 1\). Berechne \(f(2)\) und \(f(-1)\). Liegt der Punkt \((3 \mid 17)\) auf dem Graphen von \(f\)?',
     rf'<p>\(f(2) = 2 \cdot 4 - 1 = 7\) und \(f(-1) = 2 \cdot 1 - 1 = 1\).</p><p>\(f(3) = 2 \cdot 9 - 1 = 17\): Ja, der Punkt liegt auf dem Graphen.</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_FG}">Funktionen: Grundlagen</a>.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 9 von 12 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1" aria-label="Typ-Baukasten: x an eine von fünf Stellen setzen und beide Seiten der Gleichung als Kurven sehen">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">x steht <select class="sim-wahl" aria-label="Stelle von x">
          <option value="basis">in der Basis: xⁿ = c</option>
          <option value="expo">im Exponenten: nˣ = c</option>
          <option value="radikand">unter der Wurzel: √(x + n) = c</option>
          <option value="nenner">im Nenner: n/x = c</option>
          <option value="betrag">zwischen Betragsstrichen: |x − n| = c</option>
        </select></label>
        <svg viewBox="0 0 300 270" role="img" aria-label="Linke Seite der Gleichung als blaue Kurve, rechte Seite als orange Waagrechte, Lösungen als grüne Punkte"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s1-n"><span class="var">n</span></label><input type="range" id="s1-n" data-p="n" min="2" max="5" step="1" value="2"><span class="sl-val">2</span></div>
          <div class="sl-grp akz-orange"><label for="s1-c"><span class="var">c</span></label><input type="range" id="s1-c" data-p="c" min="-3" max="4" step="1" value="4"><span class="sl-val">4</span></div>
        </div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <figcaption>Blau: die linke Seite mit \\(x\\). Orange: \\(c\\), die rechte Seite. Jeder Schnittpunkt gehört zu einer Lösung. Jede Aufgabe beginnt wieder bei \\(x^2 = 4\\).</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Wo steht die Unbekannte?</div>
          <p>Der <b>Typ</b> einer Gleichung hängt davon ab, an welcher Stelle die Unbekannte steht. Der Typ nennt die <b>Methode</b>:</p>
          <ul>
            <li>in der <b>Basis</b> einer Potenz, \(x^5 = 32\): <b>Potenzgleichung</b> → Wurzel ziehen</li>
            <li>im <b>Exponenten</b>, \(5^x = 125\): <b>Exponentialgleichung</b> → Exponenten vergleichen oder logarithmieren</li>
            <li>unter der <b>Wurzel</b> (im Radikanden), \(\sqrt{2x + 1} = 7\): <b>Wurzelgleichung</b> → quadrieren, dann Probe</li>
            <li>im <b>Nenner</b>, \(\dfrac{6}{x + 1} = 2\): <b>rationale Gleichung</b> (im Grundlagenfach: Bruchgleichung) → Definitionsmenge notieren, mit dem Nenner multiplizieren</li>
            <li>zwischen <b>Betragsstrichen</b>, \(|x - 4| = 9\): <b>Betragsgleichung</b> → zwei Fälle</li>
            <li>im <b>Argument eines Logarithmus</b>, \(\lg(x + 3) = 2\): <b>Logarithmusgleichung</b> → als Potenz schreiben</li>
          </ul>
          <p><b>Linear</b> heisst: \(x\) steht nur in der ersten Potenz, nicht im Exponenten, im Nenner, unter einer Wurzel, zwischen Betragsstrichen oder im Logarithmus. Methode: mit Äquivalenzumformungen nach \(x\) auflösen. Kommt als höchste Potenz \(x^2\) vor, ist die Gleichung <b>quadratisch</b>; die einfachste Form \(x^2 = c\) ist zugleich eine Potenzgleichung. Beide kennst du aus dem Grundlagenfach.</p>
          <p><b>Produktform:</b> Steht links ein Produkt und rechts \(0\), wie in \(x\,(x - 3)(x + 2) = 0\), hilft der Satz vom Nullprodukt (Kapitel 2).</p>
          <p><b>Im Bild:</b> Die Kurve einer Seite zeigt zu jedem \(x\) den Wert dieser Seite. Wo sich die beiden Kurven schneiden, haben die linke und die rechte Seite denselben Wert: Die \(x\)-Koordinate jedes Schnittpunkts ist eine Lösung. Du musst die Kurven hier nur lesen, nicht selbst zeichnen.</p>
          <p class="komm">Die Lösungsmenge heisst hier \(\mathbb{L}\), die Definitionsmenge \(\mathbb{D}\), wie im Grundlagenfach. Die Themenseite schreibt dafür \(L\) und \(D\); gemeint ist dasselbe.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Jeden Bruch für eine rationale Gleichung halten: In \(\dfrac{x + 1}{4} = 3\) steht im Nenner nur eine Zahl. Die Gleichung ist linear.</p>
          <p>Jede Potenz für eine Exponentialgleichung halten: In \(2^3 \cdot x = 40\) enthält die Potenz kein \(x\). Sie ist die Zahl \(8\), die Gleichung ist linear.</p>
          <p>Basis und Exponent verwechseln: \(x^2 = 4\) hat die Lösungen \(-2\) und \(2\), aber \(2^x = 4\) nur die Lösung \(2\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 3, r'Wo steht \(x\)? Bestimme den Typ: \(7^x = 49\); \(x^7 = 49\); \(\sqrt{3x - 2} = 5\); \(\dfrac{12}{x + 4} = 3\); \(|2x - 6| = 10\); \(\log_3(x) = 4\).',
     r'<p>\(7^x = 49\): im Exponenten, Exponentialgleichung. \(x^7 = 49\): in der Basis, Potenzgleichung. \(\sqrt{3x - 2} = 5\): unter der Wurzel, Wurzelgleichung. \(\tfrac{12}{x + 4} = 3\): im Nenner, rationale Gleichung. \(|2x - 6| = 10\): zwischen Betragsstrichen, Betragsgleichung. \(\log_3(x) = 4\): im Argument des Logarithmus, Logarithmusgleichung.</p>', ''),
    ('1b', 3, r'Drei Gleichungen sehen nach einem neuen Typ aus. Bestimme den Typ und löse: \(\dfrac{x - 5}{3} = 2\); \(4^2 \cdot x = 48\); \((x + 1)(x - 6) = 0\).',
     r'<p>\(\tfrac{x - 5}{3} = 2\): im Nenner steht kein \(x\), also linear. \(x - 5 = 6\), \(x = 11\).</p><p>\(4^2 \cdot x = 48\): Die Potenz enthält kein \(x\), also linear. \(16x = 48\), \(x = 3\).</p><p>\((x + 1)(x - 6) = 0\): Produktform. Ein Faktor muss null sein: \(\mathbb{L} = \{-1;\ 6\}\).</p>', ''),
    ('1c', 3, r'Nenne zu jeder Gleichung die Methode und was du als Erstes notierst. Lösen musst du nicht: \(x^3 = 64\); \(6^x = 216\); \(\dfrac{10}{x - 1} = 2\); \(|x + 7| = 2\).',
     r'<p>\(x^3 = 64\): Potenzgleichung, 3. Wurzel ziehen. \(6^x = 216\): Exponentialgleichung, \(216\) als Potenz von \(6\) schreiben und die Exponenten vergleichen. \(\tfrac{10}{x - 1} = 2\): rationale Gleichung, zuerst \(\mathbb{D} = \mathbb{R} \setminus \{1\}\), dann mit \((x - 1)\) multiplizieren. \(|x + 7| = 2\): Betragsgleichung, zwei Fälle \(x + 7 = 2\) oder \(x + 7 = -2\).</p>', ''),
    ('1d', 2, r'Das Bild zeigt beide Seiten der Gleichung \(|x - 3| = 2\): blau die linke, orange die rechte. Lies am Bild ab, wie viele Lösungen es gibt und wo sie etwa liegen. Bestätige durch Einsetzen.',
     r'<p>Die Kurven schneiden sich zweimal: Es gibt zwei Lösungen, bei \(x = 1\) und bei \(x = 5\). Einsetzen: \(|1 - 3| = |-2| = 2\) und \(|5 - 3| = 2\). \(\mathbb{L} = \{1;\ 5\}\).</p>',
     '\n            <div class="mini-reihe"><svg class="mini gross" data-bild="betrag-1d" aria-label="Betrag von x minus 3 als blaue Kurve in V-Form, die Zahl 2 als orange Waagrechte"></svg></div>'),
    ('1e', 2, r'\(x^2 = 64\) hat zwei Lösungen, \(2^x = 64\) nur eine. Erkläre den Unterschied in zwei, drei Sätzen.',
     r'<p>In \(x^2 = 64\) steht \(x\) in der Basis: Auch die negative Zahl \(-8\) gibt quadriert \(64\), darum \(\mathbb{L} = \{-8;\ 8\}\).</p><p>In \(2^x = 64\) steht \(x\) im Exponenten: Mit jedem grösseren \(x\) wird \(2^x\) grösser, der Wert \(64\) wird also nur einmal erreicht, bei \(x = 6\). Im Bild: Die Parabel trifft die Waagrechte zweimal, die Kurve \(2^x\) nur einmal.</p>', ''),
])
k1 = kapitel(1, 'typ', 'Wo steht die Unbekannte? Typ und Methode', 40,
             r'Du bestimmst den Typ einer Gleichung an der Stelle, an der die Unbekannte steht, und nennst die Methode, die zu diesem Typ gehört. Du erkennst, wann ein Bruch oder eine Potenz den Typ nicht ändert.',
             ('s2-1-lp-typ', 'Wo steht die Unbekannte? Typ und Methode'), sim1,
             ('s2-1-lp-kontrolle-typ', 'Kontrollfragen: Typ und Methode'),
             fest1, LISTE, [uebung('typ', 'Typ bestimmen'), uebung('methode', 'Methode wählen')],
             auf1, f'<a href="{TS}#darstellungen">Themenseite 2.1, Der Typen-Bestimmer</a> und <a href="{TS}#typen">Die Typen-Übersicht</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Umkehren, Schicht um Schicht</div>
          <p>Um \(x\) liegen Rechenschritte wie Schichten. Abgetragen wird <b>von aussen nach innen</b>: zuerst der Schritt, der beim Ausrechnen zuletzt käme. Jede Schicht verschwindet mit ihrer Umkehrung, auf beiden Seiten.</p>
          <p>\[ 3 \cdot 2^x + 1 = 25 \;\Rightarrow\; 3 \cdot 2^x = 24 \;\Rightarrow\; 2^x = 8 \;\Rightarrow\; x = 3 \]</p>
          <p>Steht der Typ rein da, gilt:</p>
          <ul>
            <li><b>Potenzgleichung</b> \(x^n = c\) mit <b>geradem</b> \(n\): für \(c \gt 0\) zwei Lösungen \(\pm\sqrt[n]{c}\), für \(c = 0\) die eine Lösung \(0\), für \(c \lt 0\) keine.</li>
            <li><b>Potenzgleichung</b> \(x^n = c\) mit <b>ungeradem</b> \(n\): immer genau eine Lösung, mit dem Vorzeichen von \(c\). Beispiel: \(x^3 = -27\) hat \(\mathbb{L} = \{-3\}\).</li>
            <li><b>Exponentialgleichung</b> \(b^x = c\) (mit \(b \gt 0\), \(b \neq 1\)): für \(c \gt 0\) genau eine Lösung, nämlich \(x = \log_b c\); für \(c \leq 0\) keine. Ist \(c\) eine Potenz von \(b\), vergleichst du die Exponenten.</li>
            <li><b>Betragsgleichung</b> \(|T| = c\): für \(c \gt 0\) zwei Fälle, \(T = c\) oder \(T = -c\); für \(c = 0\) nur \(T = 0\); für \(c \lt 0\) keine Lösung.</li>
            <li><b>Logarithmusgleichung</b> \(\log_b(T) = c\): als Potenz geschrieben \(T = b^c\). Das Argument \(T\) muss positiv sein; mehr zur Definitionsmenge in Kapitel 3.</li>
            <li><b>Satz vom Nullprodukt:</b> Ein Produkt ist genau dann null, wenn mindestens ein Faktor null ist. Jeder Faktor wird einzeln gleich null gesetzt.</li>
          </ul>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Bei geradem Exponenten die negative Lösung vergessen: \(x^4 = 81\) hat \(\mathbb{L} = \{-3;\ 3\}\), nicht nur \(\{3\}\).</p>
          <p>Bei ungeradem Exponenten und negativer rechter Seite «keine Lösung» schreiben: \(x^3 = -27\) hat die Lösung \(-3\).</p>
          <p>Beim Betrag nur einen Fall lösen: \(|x - 4| = 9\) hat neben \(13\) auch die Lösung \(-5\).</p>
          <p>Einen Faktor in die Basis ziehen: \(4 \cdot 3^x\) ist nicht \(12^x\).</p>
          <p>Den Logarithmus wie einen Faktor behandeln: Aus \(\lg(x) = 3\) folgt \(x = 10^3 = 1000\), nicht \(x = 30\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 13, [
    ('2a', 3, r'Gib die Lösungsmenge an: \(x^5 = -243\); \(3x^4 = 48\); \(x^6 = -1\).',
     r'<p>\(x^5 = -243\): ungerader Exponent, \(\mathbb{L} = \{-3\}\), denn \((-3)^5 = -243\).</p><p>\(3x^4 = 48\): zuerst \(:3\), \(x^4 = 16\); gerader Exponent, \(\mathbb{L} = \{-2;\ 2\}\).</p><p>\(x^6 = -1\): Eine gerade Potenz ist nie negativ, \(\mathbb{L} = \{\,\}\).</p>', ''),
    ('2b', 3, r'Löse Schicht um Schicht: \(7 \cdot 2^x - 5 = 107\); \(2 \cdot 5^x + 4 = 54\); \(10^x = 0.001\).',
     r'<p>\(7 \cdot 2^x = 112\), \(2^x = 16 = 2^4\), \(x = 4\).</p><p>\(2 \cdot 5^x = 50\), \(5^x = 25 = 5^2\), \(x = 2\).</p><p>\(0.001 = 10^{-3}\), also \(x = -3\).</p>', ''),
    ('2c', 3, r'Löse \(|x - 6| = 4\) und \(|2x + 1| = 9\). Begründe ohne Rechnung, warum \(|x + 3| = -2\) keine Lösung hat.',
     r'<p>\(x - 6 = 4\) oder \(x - 6 = -4\): \(\mathbb{L} = \{2;\ 10\}\).</p><p>\(2x + 1 = 9\) oder \(2x + 1 = -9\): \(x = 4\) oder \(x = -5\), \(\mathbb{L} = \{-5;\ 4\}\).</p><p>Ein Betrag ist ein Abstand und darum nie negativ. Die linke Seite kann den Wert \(-2\) nicht annehmen.</p>', ''),
    ('2d', 2, r'Löse \(\log_2(x) = 5\) und \((x + 7)(3x - 12) = 0\).',
     r'<p>\(x = 2^5 = 32\).</p><p>\(x + 7 = 0\) oder \(3x - 12 = 0\): \(\mathbb{L} = \{-7;\ 4\}\).</p>', ''),
    ('2e', 2, r'Das Bild zeigt blau die Kurve \(y = x^3\) und orange die Waagrechte \(y = -8\). Lies am Bild ab, wie viele Lösungen \(x^3 = -8\) hat und wo sie etwa liegen. Bestätige durch Einsetzen. Warum hat \(x^3 = c\) für jede Zahl \(c\) genau eine Lösung, \(x^2 = c\) aber nicht?',
     r'<p>Die Kurven schneiden sich einmal: Es gibt eine Lösung, bei \(x = -2\). Einsetzen: \((-2)^3 = -8\). \(\mathbb{L} = \{-2\}\).</p><p>Die Kurve \(y = x^3\) steigt überall und nimmt jeden Wert genau einmal an, auch jeden negativen: Jede Waagrechte trifft sie genau einmal.</p><p>Die Parabel \(y = x^2\) liegt nie unter der \(x\)-Achse und ist symmetrisch: Eine Waagrechte \(y = c\) trifft sie zweimal (\(c \gt 0\)), einmal (\(c = 0\)) oder gar nicht (\(c \lt 0\)).</p>',
     '\n            <div class="mini-reihe"><svg class="mini gross" data-bild="potenz-2e" aria-label="Die Kurve y gleich x hoch 3 in Blau und die Waagrechte y gleich minus 8 in Orange"></svg></div>'),
])
k2 = kapitel(2, 'umkehren', 'Umkehren, Schicht um Schicht', 45,
             r'Du trägst die Rechenschritte um die Unbekannte von aussen nach innen ab, bis der Typ rein dasteht. Dann wendest du an, was der Typ verlangt: zwei Lösungen bei geradem Exponenten, zwei Fälle beim Betrag, die Potenzschreibweise beim Logarithmus, das Nullprodukt.',
             ('s2-1-lp-umkehren', 'Umkehren, Schicht um Schicht'),
             umformer(2, 'Umformer: Gleichungen Schicht um Schicht lösen'),
             ('s2-1-lp-kontrolle-umkehren', 'Kontrollfragen: Umkehren'),
             fest2, MENGE, [uebung('potenz', 'Potenzgleichung: gerade oder ungerade?'), uebung('betrag', 'Betragsgleichung'), uebung('schichten', 'Exponentialgleichung, Schicht um Schicht')],
             auf2, f'<a href="{TS}#typen">Themenseite 2.1, Die Typen-Übersicht</a>. Die Verfahren im Einzelnen folgen in den Teilgebieten 2.2a bis 2.2c.', komp='K1, K2')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3" aria-label="Gerade verschieben: Kandidaten nach dem Quadrieren und ihre Probe; danach, was das Teilen durch x kostet">
        <div class="leiste" aria-live="polite"></div>
        <svg viewBox="0 0 330 270" role="img" aria-label="Linke Seite blau, rechte Seite orange; echte Lösungen grün, Scheinlösungen als roter Ring, die beim Teilen verlorene Lösung grün mit rotem Rand"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-orange" data-fam="A"><label for="s3-b"><span class="var">b</span></label><input type="range" id="s3-b" data-p="b" min="-2" max="3" step="0.25" value="3"><span class="sl-val">3</span></div>
          <div class="sl-grp akz-orange" data-fam="B" hidden><label for="s3-k"><span class="var">k</span></label><input type="range" id="s3-k" data-p="k" min="-3" max="4" step="1" value="3"><span class="sl-val">3</span></div>
        </div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <figcaption>Aufgaben 1 bis 4: \\(2\\sqrt{x} = x - b\\). Gestrichelt ist der gespiegelte Ast \\(-2\\sqrt{x}\\). Trifft ihn die Gerade unterhalb der \\(x\\)-Achse, liefert das Quadrieren dort einen Kandidaten, der die Probe nicht besteht: roter Ring. Aufgaben 5 und 6: \\(x^2 = k \\cdot x\\). Grün mit rotem Rand: die Lösung \\(0\\), die beim Teilen durch \\(x\\) verloren geht.</figcaption>
      </figure>'''
fest3 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Gefährliche Umformungen</div>
          <p>Eine Äquivalenzumformung lässt die Lösungsmenge unverändert (Leitprogramm <a href="{LP_GG}#k2">Gleichungen: Grundlagen</a>, Kapitel 2). Drei Umformungen tun das nicht immer:</p>
          <ul>
            <li><b>Quadrieren</b> (jede gerade Potenz) kann Lösungen <b>hinzufügen</b>, denn aus \(a^2 = b^2\) folgt nur \(a = b\) oder \(a = -b\). Was herauskommt, sind Kandidaten. Darum: <b>Probe in der Ausgangsgleichung</b>.</li>
            <li><b>Multiplizieren mit einem Term</b>, der \(x\) enthält, kann Lösungen hinzufügen: dort, wo der Term null ist. Darum: zuerst die <b>Definitionsmenge</b> notieren und die Kandidaten damit vergleichen.</li>
            <li><b>Dividieren durch einen Term</b>, der \(x\) enthält, kann Lösungen <b>entfernen</b>: dort, wo der Term null ist. Darum: nicht teilen, sondern alles auf eine Seite bringen, <b>ausklammern</b> und den Satz vom Nullprodukt anwenden.</li>
          </ul>
          <p>Ein Kandidat, der die Probe nicht besteht oder nicht in \(\mathbb{{D}}\) liegt, heisst <b>Scheinlösung</b>. Quadrieren <b>kann</b> eine Scheinlösung bringen, muss aber nicht: \(\sqrt{{x}} = x\) führt auf die Kandidaten \(0\) und \(1\), und beide sind Lösungen.</p>
          <p><b>Definitionsmenge \(\mathbb{{D}}\):</b> alle Zahlen, für die beide Seiten der Gleichung definiert sind.</p>
          <ul>
            <li>Ein Nenner ist nicht null: \(\dfrac{{5}}{{x - 3}}\) verlangt \(x \neq 3\).</li>
            <li>Ein Radikand (unter einer Quadratwurzel) ist nicht negativ: \(\sqrt{{x - 3}}\) verlangt \(x \geq 3\).</li>
            <li>Das Argument eines Logarithmus ist positiv: \(\lg(x - 3)\) verlangt \(x \gt 3\).</li>
          </ul>
          <p>Steht \(x\) mit einem Minus da, dreht sich das Zeichen beim Auflösen: \(\sqrt{{5 - x}}\) verlangt \(5 - x \geq 0\), also \(x \leq 5\). Kontrolle mit zwei Zahlen: Für \(x = 1\) steht \(\sqrt{{4}}\) da, für \(x = 9\) stünde \(\sqrt{{-4}}\) da.</p>
          <p><b>Und der Logarithmus?</b> «Als Potenz schreiben» ist bei \(\log_b(T) = c\) eine Äquivalenzumformung: \(b^c\) ist positiv, die Bedingung an \(T\) ist also von selbst erfüllt. \(\mathbb{{D}}\) notierst du trotzdem: Bei Gleichungen mit mehreren Logarithmen (Teilgebiet 2.2b) entscheidet sie über Scheinlösungen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Probe in der quadrierten Gleichung machen: Dort stimmt jeder Kandidat. Die Probe gehört in die <b>Ausgangsgleichung</b>.</p>
          <p>Durch \(x\) teilen: Aus \(x^2 = 3x\) wird so \(x = 3\), und die Lösung \(0\) ist verloren. Richtig: \(x^2 - 3x = 0\), \(x\,(x - 3) = 0\), \(\mathbb{{L}} = \{{0;\ 3\}}\).</p>
          <p>Bei der Wurzel die Grenze ausschliessen oder beim Logarithmus einschliessen: \(\sqrt{{0}} = 0\) ist erlaubt, \(\lg 0\) gibt es nicht.</p>
          <p>Eine Wurzel negativ rechnen: \(\sqrt{{4}}\) ist \(2\), nie \(-2\). Darum kann \(\sqrt{{x + 6}} = x\) keine negative Lösung haben.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 3, r'Für welche \(x\) ist der Term definiert? \(\dfrac{7}{x + 2}\); \(\sqrt{12 - 3x}\); \(\lg(2x + 8)\).',
     r'<p>\(x + 2 \neq 0\): \(x \neq -2\), also \(\mathbb{D} = \mathbb{R} \setminus \{-2\}\).</p><p>\(12 - 3x \geq 0\): \(12 \geq 3x\), also \(x \leq 4\).</p><p>\(2x + 8 \gt 0\): \(x \gt -4\).</p>', ''),
    ('3b', 3, r'Löse \(\sqrt{2x + 3} = x\). Mach für jeden Kandidaten die Probe. Das Bild zeigt blau \(\sqrt{2x + 3}\), gestrichelt den gespiegelten Ast \(-\sqrt{2x + 3}\) und orange die Gerade \(y = x\): Wo liegt die Scheinlösung im Bild?',
     r'<p>Quadrieren: \(2x + 3 = x^2\), also \(x^2 - 2x - 3 = 0\), \((x - 3)(x + 1) = 0\). Kandidaten: \(3\) und \(-1\).</p><p>Probe mit \(3\): links \(\sqrt{9} = 3\), rechts \(3\). ✓</p><p>Probe mit \(-1\): links \(\sqrt{1} = 1\), rechts \(-1\). Scheinlösung.</p><p>\(\mathbb{L} = \{3\}\).</p><p>Im Bild: Bei \(x = -1\) trifft die Gerade nur den gestrichelten Ast, im Punkt \((-1 \mid -1)\). Die durchgezogene Kurve trifft sie nur bei \(x = 3\).</p>',
     '\n            <div class="mini-reihe"><svg class="mini gross" data-bild="wurzel-3b" aria-label="Wurzel aus 2 x plus 3 in Blau, ihr Spiegelbild gestrichelt, die Gerade y gleich x in Orange"></svg></div>'),
    ('3c', 3, r'Löse \(\dfrac{x^2}{x - 2} = \dfrac{4}{x - 2}\). Notiere zuerst die Definitionsmenge.',
     r'<p>\(\mathbb{D} = \mathbb{R} \setminus \{2\}\). Mal \((x - 2)\): \(x^2 = 4\), Kandidaten \(2\) und \(-2\).</p><p>\(2\) liegt nicht in \(\mathbb{D}\): Scheinlösung. \(-2\) liegt in \(\mathbb{D}\); Probe: \(\tfrac{4}{-4} = -1\) auf beiden Seiten. ✓</p><p>\(\mathbb{L} = \{-2\}\).</p>', ''),
    ('3d', 2, r'In einem Heft steht: «\((x - 4)(x + 3) = 5(x - 4) \mid :(x - 4)\), also \(x + 3 = 5\) und \(x = 2\).» Welche Lösung ging verloren? Löse richtig.',
     r'<p>Verloren ging \(x = 4\): Für diese Zahl ist \(x - 4\) null, es wurde also durch null geteilt. Einsetzen: links \(0 \cdot 7 = 0\), rechts \(5 \cdot 0 = 0\).</p><p>Richtig: alles auf eine Seite und ausklammern. \((x - 4)(x + 3) - 5(x - 4) = 0\), \((x - 4)(x + 3 - 5) = 0\), \((x - 4)(x - 2) = 0\), \(\mathbb{L} = \{2;\ 4\}\).</p>', ''),
    ('3e', 2, r'Nach dem Quadrieren genügt die Probe, um die Lösungsmenge richtig zu bekommen. Nach dem Teilen durch \(x\) genügt sie nicht. Erkläre den Unterschied.',
     r'<p>Quadrieren kann nur Lösungen hinzufügen: Alle echten Lösungen stehen unter den Kandidaten, und die Probe sortiert die falschen aus.</p><p>Teilen kann Lösungen entfernen: Die verlorene Zahl steht gar nicht mehr unter den Kandidaten. Die Probe prüft nur, was übrig ist, und findet sie darum nicht.</p>', ''),
])
k3 = kapitel(3, 'gefahr', 'Gefährliche Umformungen', 45,
             r'Du unterscheidest Äquivalenzumformungen von Umformungen, die Lösungen hinzufügen oder entfernen können. Du bestimmst die Definitionsmenge, entlarvst Scheinlösungen mit der Probe und vermeidest es, durch einen Term mit der Unbekannten zu teilen.',
             ('s2-1-lp-gefahr', 'Gefährliche Umformungen: Scheinlösung und verlorene Lösung'), sim3,
             ('s2-1-lp-kontrolle-gefahr', 'Kontrollfragen: gefährliche Umformungen'),
             fest3, MENGE, [uebung('dmenge', 'Wo ist der Term definiert?'), uebung('schein', 'Kandidaten prüfen'), uebung('verlust', 'Verlorene Lösung zurückholen')],
             auf3, f'<a href="{TS}#definition">Themenseite 2.1, Definitionen</a> mit der <a href="{TS}#anim-scheinloesung">Scheinlösungs-Grafik</a>', komp='K1, K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4" aria-label="Lösungen zählen und einkreisen: Bild beider Seiten und Wertetabelle mit Start und Step">
        <div class="leiste" aria-live="polite"></div>
        <svg viewBox="0 0 300 240" role="img" aria-label="Linke Seite blau, rechte Seite orange; der Bereich der Tabelle ist hinterlegt, ein Vorzeichenwechsel rot gestrichelt eingegrenzt"></svg>
        <div class="tb-knoepfe">
          <button type="button" data-a="zurueck">◀ Start − Step</button>
          <button type="button" data-a="vor">Start + Step ▶</button>
          <span>Step:</span>
          <button type="button" data-step="1">1</button>
          <button type="button" data-step="0.1">0.1</button>
          <button type="button" data-step="0.01">0.01</button>
        </div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <table class="wt" aria-label="Wertetabelle">
          <thead><tr><th>x</th><th>links</th><th>rechts</th><th>f(x)</th></tr></thead>
          <tbody></tbody>
        </table>
        <figcaption>\\(f(x)\\) ist linke Seite minus rechte Seite. Ein Tipp auf eine Zeile der Tabelle macht ihr \\(x\\) zum neuen Start. Rot hinterlegt: zwei Nachbarzeilen mit Vorzeichenwechsel. Grün: \\(f(x)\\) ist genau null. Die Tabelle zeigt gerundete Werte; eine \\(0\\) steht nur dort, wo der Wert genau null ist.</figcaption>
      </figure>

      <p class="phase"><span>▶</span> Am Rechner</p>
      ''' + clipkarte('g3-1-ti30x-wertetabelle', 'Funktionen: die Wertetabelle vom Rechner füllen lassen') + '''
      <p class="komm">Der Clip zeigt die Tabellenfunktion des TI-30X Pro MathPrint mit Start und Step an einer Funktion. Für eine Gleichung gibst du als \\(f(x)\\) die linke Seite minus die rechte Seite ein.</p>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Der Fahrplan — lösen und überprüfen</div>
          <ol>
            <li><b>Typ bestimmen:</b> Wo steht \(x\)?</li>
            <li><b>Definitionsmenge notieren:</b> Nenner, Radikand, Argument des Logarithmus.</li>
            <li><b>Methode anwenden.</b> Passt kein Typ, hilft die Wertetabelle (unten).</li>
            <li><b>Überprüfen:</b> Probe, Bild, Plausibilität.</li>
          </ol>
          <p><b>Drei Kontrollen, drei Aufgaben:</b></p>
          <ul>
            <li>Die <b>Probe</b> in der Ausgangsgleichung fängt Rechenfehler und Scheinlösungen. Eine verlorene Lösung findet sie nicht.</li>
            <li>Das <b>Bild</b> beider Seiten zeigt, wie viele Lösungen im gezeichneten Bereich liegen und ungefähr wo. Ein Schnittpunkt mehr als gefundene Lösungen heisst: Eine Lösung fehlt.</li>
            <li>Die <b>Plausibilität</b> prüft in einer Anwendung, ob die Lösung zur Sache passt: Ist sie positiv, wo eine Länge gemeint ist? Liegt sie im Bereich, für den die Aufgabe gilt? Es können auch beide Lösungen passen.</li>
          </ul>
          <p><b>Einkreisen mit der Wertetabelle:</b> Bring alles auf eine Seite, \(f(x) = \text{linke Seite} - \text{rechte Seite}\). Eine Lösung der Gleichung ist eine Stelle mit \(f(x) = 0\). Wechselt \(f\) zwischen zwei Nachbarzeilen das Vorzeichen und ist \(f\) dazwischen überall definiert und ohne Sprung, liegt dort eine Lösung. Dann verfeinern: Start auf die erste der beiden Zeilen, Step zehnmal kleiner.</p>
          <p>Für \(2^x = x + 2\) findest du die Lösung \(2\) durch Probieren. Die zweite kreist du ein: \(f(-2) = 0.25\) und \(f(-1) = -0.5\); dann \(f(-1.7) \approx 0.008\) und \(f(-1.6) \approx -0.070\). Sie liegt zwischen \(-1.7\) und \(-1.6\).</p>
          <p><b>Kein Bild zur Hand?</b> Eine Tabelle mit Step \(1\) über einen breiten Bereich zeigt, wo \(f\) das Vorzeichen wechselt. Ganz ersetzt sie das Bild nicht: Zwei Lösungen zwischen zwei Zeilen übersieht sie.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Kein Vorzeichenwechsel, also keine Lösung»: Liegen zwei Lösungen zwischen zwei Zeilen, zeigt die Tabelle nichts. Eine Tabelle findet nur, was sie trifft. Darum zuerst das Bild.</p>
          <p>Einen Vorzeichenwechsel über eine Stelle hinweg deuten, an der \(f\) nicht definiert ist: \(\tfrac{4}{x} - 2^x\) wechselt bei \(x = 0\) das Vorzeichen, ohne null zu werden.</p>
          <p>Die Werte von \(f\) für die Lösung halten: Gesucht ist das \(x\), bei dem \(f(x) = 0\) ist.</p>
          <p>In einer Anwendung beide Lösungen hinschreiben: \(x\,(x + 1) = 20\) hat die Lösungen \(4\) und \(-5\), aber eine Breite von \(-5\) m gibt es nicht.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Löse \(\dfrac{12}{x - 1} = x\) nach dem Fahrplan: Typ, Definitionsmenge, Methode, Probe.',
     r'<p>Typ: \(x\) im Nenner, rationale Gleichung. \(\mathbb{D} = \mathbb{R} \setminus \{1\}\).</p><p>Mal \((x - 1)\): \(12 = x^2 - x\), also \(x^2 - x - 12 = 0\), \((x - 4)(x + 3) = 0\). Kandidaten \(4\) und \(-3\), beide in \(\mathbb{D}\).</p><p>Probe: \(\tfrac{12}{3} = 4\) ✓ und \(\tfrac{12}{-4} = -3\) ✓. \(\mathbb{L} = \{-3;\ 4\}\).</p>', ''),
    ('4b', 3, r'Gesucht ist die Lösung von \(x^3 + 2x = 20\). Die Tabelle zeigt \(f(x) = x^3 + 2x - 20\) mit Start \(0\) und Step \(1\). Zwischen welchen ganzen Zahlen liegt die Lösung? Welchen Start und welchen Step wählst du als Nächstes? Kreise die Lösung mit dem Taschenrechner auf Zehntel ein.',
     r'<p>\(f(2) = -8\) und \(f(3) = 13\): Vorzeichenwechsel, die Lösung liegt zwischen \(2\) und \(3\).</p><p>Nächste Tabelle: Start \(2\), Step \(0.1\). Sie zeigt \(f(2.4) = -1.376\) und \(f(2.5) = 0.625\): Die Lösung liegt zwischen \(2.4\) und \(2.5\).</p>',
     '\n            <table class="wt wt-klein"><tr><th>\\(x\\)</th><th>\\(f(x)\\)</th></tr><tr><td>0</td><td>−20</td></tr><tr><td>1</td><td>−17</td></tr><tr><td>2</td><td>−8</td></tr><tr><td>3</td><td>13</td></tr><tr><td>4</td><td>52</td></tr></table>'),
    ('4c', 3, r'Eine Rechnung zu \(\sqrt{x + 5} = x - 1\) liefert die Kandidaten \(-1\) und \(4\). Das Bild zeigt beide Seiten: blau die linke, orange die rechte. Was sagt das Bild? Bestätige es mit der Probe und gib die Lösungsmenge an.',
     r'<p>Das Bild zeigt nur einen Schnittpunkt, bei \(x = 4\). Also ist höchstens einer der Kandidaten echt.</p><p>Probe mit \(4\): links \(\sqrt{9} = 3\), rechts \(4 - 1 = 3\). ✓</p><p>Probe mit \(-1\): links \(\sqrt{4} = 2\), rechts \(-1 - 1 = -2\). Scheinlösung.</p><p>\(\mathbb{L} = \{4\}\).</p>',
     '\n            <div class="mini-reihe"><svg class="mini gross" data-bild="wurzel-4c" aria-label="Wurzel aus x plus 5 als blaue Kurve, x minus 1 als orange Gerade"></svg></div>'),
    ('4d', 2, r'Zwei Anwendungen; beide Gleichungen sind schon gelöst. Welche Lösungen passen zur Sache? Begründe je in einem Satz.<br>(1) Ein Draht von \(30\) cm Länge wird zu einem Rechteck mit \(54\ \text{cm}^2\) Fläche gebogen. Für eine Seite \(x\) (in cm) gilt \(x\,(15 - x) = 54\), mit den Lösungen \(6\) und \(9\).<br>(2) Ein Zug bremst und steht nach \(5\) s still. Bis dahin legt er in \(t\) Sekunden den Weg \(30t - 3t^2\) (in m) zurück. Die Gleichung \(30t - 3t^2 = 48\) hat die Lösungen \(2\) und \(8\).',
     r'<p>(1) Beide passen, und sie beschreiben dasselbe Rechteck: Ist die eine Seite 6 cm lang, misst die andere \(15 - 6 = 9\) cm, und umgekehrt. Kontrolle: \(6 \cdot 9 = 54\). ✓</p><p>(2) Nur \(t = 2\) passt: Nach 5 s steht der Zug, für \(t = 8\) gilt die Formel nicht mehr. Kontrolle: \(30 \cdot 2 - 3 \cdot 2^2 = 60 - 12 = 48\). ✓</p><p>Eine Lösung kann positiv sein und trotzdem nicht zur Sache passen.</p>', ''),
    ('4e', 2, r'Jemand tabelliert \(f(x) = x^2 - x + 0.2\) mit Start \(0\) und Step \(1\), sieht keinen Vorzeichenwechsel und schliesst, die Gleichung \(x^2 + 0.2 = x\) habe keine Lösung. Stimmt das? Prüfe mit \(x = 0.5\) und erkläre.',
     r'<p>\(f(0) = 0.2\) und \(f(1) = 0.2\), beide positiv. Aber \(f(0.5) = 0.25 - 0.5 + 0.2 = -0.05\): Dazwischen wird \(f\) negativ.</p><p>Zwischen \(0\) und \(0.5\) und zwischen \(0.5\) und \(1\) wechselt das Vorzeichen je einmal: Die Gleichung hat zwei Lösungen. Die Tabelle mit Step \(1\) hat beide übersprungen. Darum zuerst das Bild oder einen kleineren Step.</p>', ''),
])
k4 = kapitel(4, 'pruefen', 'Überprüfen: Probe, Bild und Plausibilität', 45,
             r'Du überprüfst Lösungen auf drei Arten: mit der Probe, am Bild beider Seiten und in Anwendungen mit der Plausibilität. Passt kein Typ, kreist du eine Lösung mit der Wertetabelle ein. Du löst Gleichungen nach dem Fahrplan in vier Schritten.',
             ('s2-1-lp-pruefen', 'Überprüfen: Probe, Bild und Plausibilität'), sim4,
             ('s2-1-lp-kontrolle-pruefen', 'Kontrollfragen: Überprüfen'),
             fest4, ZAHLEN, [uebung('einkreisen', 'Lösung in der Tabelle einkreisen'), uebung('plausibel', 'Welche Lösung passt zur Sache?')],
             auf4, f'<a href="{TS}#theorie">Themenseite 2.1, Der Fahrplan — lösen und überprüfen</a>', komp='K2')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/gleichungen-strategie/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 2.1 · Kapitel 1–4</span><span class="zeit">≈ 30 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier. Der Taschenrechner ist erlaubt; in Teil D brauchst du seine Wertetabelle.<br>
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
            <tr><td>16 – 21 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>10 – 15 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 9 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1, G2 → 1; G3, G4, G5 → 2; G6, G7, G8 → 3; G9, G10, G11 → 4.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s2-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/gleichungen-strategie.html">Lernpfad 2.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Gleichungen: Typ und Strategie, Version 1.1 (26.12.2026, nach der Prüfung). Gebaut aus
     scripts/lp/gleichungen-strategie/seite.py — Änderungen dort, nicht in dieser Datei. Grundlage:
     HOWTO-leitprogramme.md; Gerüst wie im Leitprogramm Struktur-Blick auf Terme (Schwerpunktfach, Violett), Umformer und
     Übungsgerüst wie im Leitprogramm Gleichungen: Grundlagen, Koordinatensystem wie im Leitprogramm Polynomfunktionen.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.1 «Grundlagen» (Gleichungen, Ungleichungen und Gleichungssysteme) —
     die zwei Kompetenzen, wörtlich wie im RLP (Math-SP.pdf) und in der RLP-Box der Themenseite
     schwerpunkt/s2-1-grundlagen.html:
       K1  «den Typ einer Gleichung bestimmen und beim Lösen entsprechend beachten»
       K2  «mit geeigneten Lösungsmethoden die Lösung berechnen und überprüfen»
     Der RLP trägt bei keiner der beiden einen Vermerk «auch ohne Hilfsmittel»: Der Taschenrechner ist erlaubt und in
     Kapitel 4 nötig (Wertetabelle).

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Typ bestimmen                         | 1    | 1a–1e      | G1, G2
       K1 beim Lösen beachten, K2 berechnen     | 2, 3 | 2a–2e, 3a–3e | G3–G8
       Je Kapitel eine Aufgabe am Bild (1d, 2e, 3b, 4c) und eine «Warum»-Aufgabe (1e, 2e, 3e, 4e).
       K2 überprüfen (Probe, Bild, Plausibilität, Tabelle) | 3, 4 | 3b, 3c, 4a–4e | G7, G8, G9 (Bild), G10 (Tabelle), G11

     Abgrenzung zum Grundlagenfach (Leitprogramm gleichungen-grundlagen, GF 2.1): Gleichung, Lösungsmenge, Probe,
     Äquivalenzumformung an der Waage, die vier Typen linear/quadratisch/Bruch/Wurzel mit erstem Schritt, Scheinlösung
     bei √(…) = Zahl und bei einem Bruch, Ansatz aus dem Sachverhalt, Ungleichung und Gleichungssystem formulieren.
     Das wird hier nicht neu hergeleitet, sondern im Vortest geprüft und mit einem Satz aufgerufen (Festhalten
     Kapitel 3); feste Aufgaben jenes Leitprogramms kommen hier nicht vor.
     Neu gegenüber dem Grundlagenfach: Exponential-, Betrags- und Logarithmusgleichung und die Potenzgleichung mit
     n > 2 als Typen; «Schicht um Schicht» umkehren; gerader/ungerader Exponent; der gespiegelte Ast als Grund der
     Scheinlösung und dass Quadrieren nicht immer eine bringt; die verlorene Lösung beim Dividieren; Definitionsmenge
     bei Wurzel und Logarithmus; Lösungen am Bild zählen; eine Lösung mit der Wertetabelle einkreisen; Plausibilität.
     Abgrenzung zu SP 2.2a–c: Die Lösungsverfahren im Einzelnen (Substitution, Logarithmieren mit beliebigen Zahlen,
     Wurzelgleichungen mit zwei Wurzeln, Bruchgleichungen mit Hauptnenner) folgen dort.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen (GF 2.1, 2.2, 3.1; SP 1.2, 1.3) | s2-1-anim-waage (Themenseite) | — | — | — | 10
       1 | Typ an der Stelle von x bestimmen, Methode nennen | s2-1-lp-typ, -kontrolle-typ | Typ-Baukasten, 7 Aufgaben | x² = 4 gegen 2^x = 4 (eigen; Themenseite: x⁴ = 81 gegen 4^x = 81), Landkarte der Themenseite | Bruch oder Potenz ohne x für neuen Typ halten | 40
       2 | Schichten umkehren; was jeder Typ verlangt | s2-1-lp-umkehren, -kontrolle-umkehren | Umformer, 6 Aufgaben | 3 · 2^x + 1 = 25 (eigen), x⁴ = 81, |x − 4| = 9, lg(x + 3) = 2 (Themenseite, Landkarte) | negative Lösung vergessen, nur ein Fall | 45
       3 | gefährliche Umformungen, 𝔻, Scheinlösung, verlorene Lösung | s2-1-lp-gefahr, -kontrolle-gefahr | Gerade verschieben (2√x = x − b, nicht das Clip-Beispiel), 6 Aufgaben | √x = x − 2 (Themenseite, Scheinlösungs-Grafik), x² = 3x (eigen; Themenseite A7: x² = 4x) | Probe in der quadrierten Gleichung; durch x teilen | 45
       4 | überprüfen: Probe, Bild, Plausibilität; einkreisen mit der Tabelle; Fahrplan | s2-1-lp-pruefen, -kontrolle-pruefen (+ g3-1-ti30x-wertetabelle) | Bild mit Wertetabelle (x² = 2^x, x³ = 3x + 1, 4/x = 2^x), 5 Aufgaben | 2^x = x + 2 (eigen), Terrasse x(x + 1) = 20 (eigen) | «kein Vorzeichenwechsel, also keine Lösung» | 45
       Gesamttest | 30
     Zeiten: 10 + 40 + 45 + 45 + 45 + 30 = 215 min (knapp 5 Lektionen à 45 min). Clips: 8 eigene + 1 der Themenseite
     + 1 Rechner-Clip (GF 3.1).
     Punkte: Vortest 12, Kapitel 13 · 13 · 13 · 13, Gesamttest 25 (A 5, B 6, C 8, D 6).

     Kern: Kapitel 1–4. Keine Vertiefung.
     Bewusst weggelassen: die Lösungsverfahren im Einzelnen (2.2a–c), Substitution und Mischformen wie
     4^x − 4 · 2^x = 32, Ungleichungen (GF 2.1 Kapitel 5), x^x = 27 (Themenseite A7), der Satz von Vieta.
     Numerische Näherung: nur mit der Wertetabelle (Vorzeichenwechsel einkreisen), nie «am Graphen ablesen»; am
     Rechner belegt ist nur, was die Clips g3-1-ti30x-wertetabelle und g3-3-ti30x-scheitel-tabelle zeigen (Start, Step).
     Das Bild beider Seiten dient zum Zählen der Lösungen und zur Kontrolle, nicht zum Ablesen von Dezimalen.

     Konventionen wie auf der Themenseite: «Wo steht die Unbekannte?», Typnamen, «Scheinlösung», Fahrplan
     Typ → Definitionsmenge → Methode → Überprüfen (Probe, grafisch, Plausibilität), Dezimalpunkt.
     Bewusst anders als auf der Themenseite: Die Themenseite schreibt L, D, G; hier stehen 𝕃 und 𝔻 wie in den
     Leitprogrammen des Grundlagenfachs und in HOWTO §10 (auf der Seite einmal gesagt, Festhalten Kapitel 1).
     Die Themenseite nennt das Entlogarithmieren «keine Äquivalenzumformung»; hier gilt für log_b(T) = c: «Als Potenz
     schreiben» ist äquivalent, weil b^c positiv ist (Festhalten Kapitel 3). Die Definitionsmenge wird trotzdem notiert.
     Ablesen am Bild: nur die Zahl der Lösungen und ihre ungefähre Lage, bestätigt durch Einsetzen (1d, 2e).
     Farben: linke Seite und x blau, rechte Seite und Umformung orange, Lösungen grün, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation oder Umformer mit Aufgabenleiste → ③ Kontrollclip mit Fragen
     → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/gleichungen-strategie/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Gleichungen: Typ und Strategie</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Vier Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 215 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 2.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Wo steht x?</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Schicht um Schicht</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Gefährliche Umformungen</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Überprüfen</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 und 3 stellst du Regler, bis die Leiste ✓ zeigt. In Kapitel 2 wählst du im Umformer jeden Schritt selbst. In Kapitel 4 kreist du Lösungen mit einer Wertetabelle ein.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.1 (Gleichungen: Grundlagen) — die zwei Kompetenzen des Teilgebiets:</p>
        <ul>
          <li><b>K1</b> den Typ einer Gleichung bestimmen und beim Lösen entsprechend beachten — Kapitel 1 bis 3</li>
          <li><b>K2</b> mit geeigneten Lösungsmethoden die Lösung berechnen und überprüfen — Kapitel 2 bis 4</li>
        </ul>
        <p class="rlp-quelle">Der Taschenrechner ist erlaubt. In Kapitel 4 brauchst du seine Wertetabelle.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Gleichungen aus dem Grundlagenfach, Potenzen und Wurzeln, Logarithmen, Betrag, dazu Funktionswert, Wertetabelle und Graph (Grundlagenfach 3.1). Nicht hier: die Lösungsverfahren der einzelnen Typen im Detail (Teilgebiete 2.2a bis 2.2c).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Gleichungen: Typ und Strategie · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (25.12.2026): Vorwissen 10 · K1 40 · K2 45 · K3 45 · K4 45 · Gesamttest 30 = 215 min
assert 10 + 40 + 45 + 45 + 45 + 30 == 215
body = oben + k0 + k1 + k2 + k3 + k4 + gt + unten
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
