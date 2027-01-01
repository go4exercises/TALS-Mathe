"""Baut leitprogramme/potenz-wurzel-bruchgleichungen.html aus einer Kapitelbeschreibung (25.12.2026).

  python3 scripts/lp/potenz-wurzel-bruchgleichungen/seite.py

Leitprogramm zur Themenseite SP 2.2a (schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html). Liest Kopf (inkl.
<style>) und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/terme-strukturen.html (Schwerpunktfach, Violett), mit eigenem
Titel und eigenen localStorage-Schlüsseln (lp-potenz-wurzel-bruchgleichungen-thema, …-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
LPNAME = 'potenz-wurzel-bruchgleichungen'
ZIEL = R + 'leitprogramme/' + LPNAME + '.html'
NAME = 'Potenz-, Wurzel- und Bruchgleichungen'
CSS_MARKE = '\n/* ════════ Potenz-, Wurzel- und Bruchgleichungen'
JS_MARKE = '<script>\n/* Leitprogramm Potenz-, Wurzel- und Bruchgleichungen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/terme-strukturen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Struktur-Blick auf Terme</title>', '<title>Leitprogramm ' + NAME + '</title>')
    assert '<title>Leitprogramm ' + NAME + '</title>' in alt
    alt = alt.replace('lp-terme-strukturen-', 'lp-' + LPNAME + '-')
    alt = alt.replace('\n/* ════════ Terme und Strukturen', CSS_MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Struktur-Blick', JS_MARKE, 1)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(CSS_MARKE)]
i = alt.index('<script>\n  window.MathJax')
basis = alt[i:alt.index(JS_MARKE)]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Potenz-, Wurzel- und Bruchgleichungen (25.12.2026) — Kapitelmuster mit Simulation und Umformer ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Quadratische Gleichungen,
   Bereichsfarbe Violett wie im Leitprogramm Struktur-Blick auf Terme.
   Farben: Gleichung und Kurve blau, Umformung, Parameter und Gerade orange, Lösungen grün, Fehler und Scheinlösung rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:440px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
.leiste .ls-nach{display:block;margin-top:4px;color:var(--gruen);font-weight:600}
.leiste .ls-ok{color:var(--gruen);font-weight:700;font-size:1.1rem;min-width:1em}
.leiste .ls-weiter,.leiste .ls-neu{font-family:var(--sans);font-size:.8rem;cursor:pointer;border-radius:999px;padding:4px 12px;
  border:1px solid var(--linie);background:var(--karte);color:var(--tinte-2)}
.leiste.geloest{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.leiste.geloest .ls-weiter{border-color:var(--gruen-rand);color:var(--tinte);font-weight:700}
.leiste.fertig{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.kap-clip{max-width:640px}
/* Regler: Wertanzeige mit fester Breite, sonst ändert der Regler beim Ziehen seine Länge (Prüfung M2);
   Knöpfe − und + für einzelne Schritte (Prüfung M3); Live-Zeile mit fester Höhe für vier Zeilen. */
#sim1 .sl-grp .sl-val,#sim2 .sl-grp .sl-val{flex:none;width:5ch;min-width:5ch;text-align:right}
.sl-schritt{flex:none;width:34px;height:34px;padding:0;border-radius:8px;border:1.5px solid var(--linie);background:var(--karte);
  color:var(--tinte);font-family:var(--mono);font-size:1.1rem;line-height:1;cursor:pointer}
.sl-schritt:hover,.sl-schritt:focus-visible{border-color:var(--orange)}
#sim1 .sim-formel,#sim2 .sim-formel{min-height:calc(6.4em + 12px)}
.sim text.skala-hof{stroke:var(--karte);stroke-width:3px;paint-order:stroke}
.uf-pz,.ue-lz{display:inline-block;max-width:100%;margin-right:1.2em}
.kompetenzen ul{margin:10px 0 0;padding-left:1.25em;font-family:var(--sans);font-size:.92rem}
.kompetenzen li{margin:5px 0}
.kompetenzen .rlp-quelle{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2);margin:8px 0 0}
.sim .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe input.menge{width:9em;max-width:100%}
.ue-aufgabe{line-height:2}
.sim-formel{line-height:1.6}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)} .sim-formel .tx-rot{color:var(--rot)}
.p-loes{fill:var(--gruen)}
.p-schein{fill:var(--rot)}
.sim .gerade{fill:none;stroke:var(--orange);stroke-width:2.4}
.sim .lot{stroke:var(--gruen);stroke-width:1.4;stroke-dasharray:4 4}
.sim .kurve.k-spiegel{stroke-dasharray:6 5;opacity:.55}
.nb{white-space:nowrap}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:2px 0}
.merk table{border-collapse:collapse;margin:4px 0 10px;font-size:.95rem}
.merk th,.merk td{border:1px solid var(--blau-rand);padding:4px 10px;text-align:left;vertical-align:top}
.merk th{font-family:var(--sans);font-size:.82rem}
.eingabehilfe{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);margin:6px 0 12px}
.eingabehilfe code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
/* Umformer: Verlauf wie im Heft — Gleichung links, Umformung rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;align-items:center;gap:6px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.95em;line-height:1.9}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--mono);font-size:.95rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.uf-feld input{width:4.2em;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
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
.uf-loesung{color:var(--gruen);font-size:1.05rem;padding:4px 2px;overflow-x:auto;max-width:100%}
.uf-probe{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:4px 2px;overflow-x:auto;max-width:100%}
/* Am Handy steht die Umformung unter der Gleichung statt daneben: So bleibt der Gleichung die ganze Breite,
   und die Formel wird nicht verkleinert (Prüfung M1: Ziffernhöhe mindestens 6.5 px). */
@media(max-width:560px){
  .uf-verlauf{grid-template-columns:minmax(0,1fr);gap:2px 0;padding:10px 8px}
  .uf-op{justify-self:end;text-align:right;margin-bottom:6px;line-height:1.5}
  .uf-op:empty{display:none}
  .sim-formel{font-size:.92rem}
}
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


PUNKTE = {}


def test(tid, titel, punkte, aufgaben, zwei=False):
    lis = []
    for nr, p, frage, loes, extra in aufgaben:
        lis.append(f'''          <li>
            <div class="frage"><span class="nr">{nr}</span><span class="pkt">({p} P)</span><span class="txt">{frage}</span></div>{extra}
            <details class="loes"><summary>Lösung</summary><div class="inhaltbox">{loes}</div></details>
          </li>''')
    assert sum(a[1] for a in aufgaben) == punkte, (tid, punkte, sum(a[1] for a in aufgaben))
    PUNKTE[tid] = punkte
    return f'''<div class="test" data-test="{tid}">
        <div class="test-kopf">
          <h3>{titel} <span class="summe">· {punkte} P</span></h3>
          <span class="werkz"><button type="button" class="alle-loesungen">alle Lösungen</button><label title="Aufgaben auf Papier gelöst und mit den Lösungen verglichen — ob alles sitzt, zeigt der Gesamttest."><input type="checkbox" class="erledigt" aria-label="Aufgaben dieses Kapitels bearbeitet"> bearbeitet</label></span>
        </div>
        <ol class="aufg{' zwei' if zwei else ''}">
{chr(10).join(lis)}
        </ol>
      </div>'''


MINUTEN = {}
HILFE = ('<p class="eingabehilfe">Lösungsmengen tippst du so: <code>{-2; 3}</code>, <code>{4}</code>, leere Menge <code>{}</code>. '
         'Dezimalzahlen mit Punkt, Brüche als <code>1/2</code>. Rechne auf Papier, ohne Taschenrechner.</p>')


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp):
    MINUTEN[n] = zeit
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 2.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
      {HILFE}
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


TS = '../schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html'
TS12 = '../schwerpunkt/s1-2-potenzen.html'
LP_GG = 'gleichungen-grundlagen.html'
LP_LG = 'lineare-gleichungen.html'
LP_QG = 'quadratische-gleichungen.html'
LP_AT = 'algebraische-terme.html'
L = r'\mathbb{L}'
D = r'\mathbb{D}'
LEER = L + r' = \{\,\}'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 2.1 · GF 2.2 · SP 1.2 · SP 2.1</span><span class="zeit">≈ 15 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Dieses Leitprogramm baut auf dem Grundlagenfach auf: lineare und quadratische Gleichungen lösen, Äquivalenzumformungen, binomische Formeln. Bruch- und Wurzelgleichung, Definitionsmenge \\(\\mathbb{D}\\), Probe und Scheinlösung kennst du aus dem Leitprogramm <a href="gleichungen-grundlagen.html#k3">Gleichungen: Grundlagen</a> (Kapitel 3) schon an einfachen Beispielen. Aus dem Schwerpunktfach kommen die \\(n\\)-te Wurzel (1.2) und der Überblick über die Gleichungstypen dazu (Leitprogramm <a href="gleichungen-strategie.html">Gleichungen: Strategie</a>, 2.1). Neu ist hier, dass du solche Gleichungen sicher und ohne Hilfsmittel löst — auch mit zwei Wurzeln, und auch wenn eine Bruchgleichung quadratisch wird. Der Vortest zeigt dir, ob das Vorwissen sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('g2-1-lp-aequivalenz', 'Äquivalenzumformungen: Was die Lösungsmenge nicht ändert') + '''
''' + test('t0', 'Vortest', 13, [
    ('0a', 2, r'Löse \(5x - 7 = 2x + 8\).',
     rf'<p>\(3x = 15\), also \(x = 5\); \({L} = \{{5\}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_LG}#k1">Lineare Gleichungen</a>, Kapitel 1.</p>', ''),
    ('0b', 2, r'Löse \(x^2 - 3x - 28 = 0\).',
     rf'<p>\((x - 7)(x + 4) = 0\), also \({L} = \{{-4;\ 7\}}\). Mit der Mitternachtsformel: \(D = 9 + 112 = 121\), \(x = \tfrac{{3 \pm 11}}{{2}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_QG}#k2">Quadratische Gleichungen</a>, Kapitel 2 und 3.</p>', ''),
    ('0c', 3, r'(a) Multipliziere aus: \((x - 4)^2\) und \((3 + 2x)^2\). (b) Schreib als Produkt: \(x^2 - 25\).',
     rf'<p>(a) \(x^2 - 8x + 16\); \(9 + 12x + 4x^2\). Das Mittelglied ist das doppelte Produkt. (b) \((x - 5)(x + 5)\), die dritte binomische Formel.</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_AT}#k2">Algebraische Terme</a>, Kapitel 2.</p>', ''),
    ('0d', 2, r'Berechne ohne Taschenrechner: \((-3)^4\), \((-2)^5\), \(\sqrt{0.49}\) und \(\sqrt[3]{64}\).',
     rf'<p>\(81\); \(-32\); \(0.7\); \(4\) (denn \(4^3 = 64\)).</p><p class="komm">Unsicher? Themenseite <a href="{TS12}">1.2 Potenzen und Wurzeln</a>.</p>', ''),
    ('0e', 2, r'Welche Umformungen sind Äquivalenzumformungen (die Lösungsmenge bleibt gleich)? (a) \(\mid +7\) (b) \(\mid \cdot (-2)\) (c) \(\mid \cdot 0\) (d) beide Seiten quadrieren',
     rf'<p>Nur (a) und (b). (c) macht aus jeder Gleichung \(0 = 0\). (d) kann Lösungen dazubringen: \(x = 3\) hat eine Lösung, \(x^2 = 9\) hat zwei.</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_GG}#k2">Gleichungen: Grundlagen</a>, Kapitel 2.</p>', ''),
    ('0f', 2, r'(a) Löse \(\sqrt{x - 3} = 5\) und mach die Probe. (b) Welche Zahl ist bei \(\dfrac{10}{x + 1} = 2\) ausgeschlossen? Gib die Definitionsmenge an.',
     rf'<p>(a) Quadriert: \(x - 3 = 25\), \(x = 28\). Probe: \(\sqrt{{28 - 3}} = \sqrt{{25}} = 5\) ✓. \({L} = \{{28\}}\). (b) Für \(x = -1\) wird der Nenner null: \({D} = \mathbb{{R}} \setminus \{{-1\}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_GG}#k3">Gleichungen: Grundlagen</a>, Kapitel 3.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 9 von 13 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 280" role="img" aria-label="Kurve y = x hoch n und Waagrechte y = a mit den Lösungen der Gleichung x hoch n = a"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s1-n"><span class="var">n</span></label><input type="range" id="s1-n" data-p="n" min="2" max="5" step="1" value="2"><span class="sl-val"></span></div>
        </div>
        <div class="sl-row">
          <div class="sl-grp akz-orange"><label for="s1-a"><span class="var">a</span></label><button type="button" class="sl-schritt" data-ziel="s1-a" data-d="-1" aria-label="a um 1 kleiner">−</button><input type="range" id="s1-a" data-p="a" min="-32" max="32" step="1" value="9"><button type="button" class="sl-schritt" data-ziel="s1-a" data-d="1" aria-label="a um 1 grösser">+</button><span class="sl-val"></span></div>
        </div>
        <figcaption>Blau: die Kurve von x hoch n. Orange: die Waagrechte auf der Höhe a. Grün: die Lösungen — dort, wo die Waagrechte die Kurve trifft. Mit − und + stellst du a in Einerschritten.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Potenzgleichung \(x^n = a\)</div>
          <p>Eine Gleichung, in der die Unbekannte als Basis einer Potenz steht, heisst <b>Potenzgleichung</b>. In der einfachsten Form steht die Potenz allein: \(x^n = a\) mit einer natürlichen Zahl \(n \geq 2\). Der Exponent entscheidet, wie viele Lösungen es gibt:</p>
          <table>
            <tr><th></th><th>\(a \gt 0\)</th><th>\(a = 0\)</th><th>\(a \lt 0\)</th></tr>
            <tr><th>\(n\) gerade</th><td>zwei Lösungen: \(x = \pm\sqrt[n]{a}\)</td><td>eine Lösung: \(x = 0\)</td><td>keine Lösung</td></tr>
            <tr><th>\(n\) ungerade</th><td>eine Lösung: \(x = \sqrt[n]{a}\)</td><td>eine Lösung: \(x = 0\)</td><td>eine Lösung: \(x = -\sqrt[n]{|a|}\)</td></tr>
          </table>
          <p>\(\sqrt[n]{a}\) ist für \(a \geq 0\) die nicht negative Zahl, deren \(n\)-te Potenz \(a\) ist. Darum steht bei negativem \(a\) das Minus <b>vor</b> der Wurzel: \(x^3 = -125\) hat die Lösung \(x = -\sqrt[3]{125} = -5\).</p>
          <p>Geht die Wurzel nicht auf, bleibt sie stehen: \(x^4 = 5\) hat die Lösungen \(x = \pm\sqrt[4]{5}\).</p>
          <p><b>Erst allein stellen:</b> Steht die Potenz nicht allein, bringst du sie mit Äquivalenzumformungen auf die Form \(x^n = a\): \(4x^3 + 3 = 111 \;\mid -3\;\) gibt \(4x^3 = 108 \;\mid :4\;\) gibt \(x^3 = 27\), also \(x = 3\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Bei geradem Exponenten nur die positive Lösung nennen: \(x^4 = 256\) hat die Lösungen \(4\) <b>und</b> \(-4\), denn \((-4)^4 = 256\).</p>
          <p>Bei ungeradem Exponenten ein \(\pm\) setzen oder «keine Lösung» schreiben: \(x^3 = -125\) hat genau die Lösung \(-5\). \(5\) ist keine, denn \(5^3 = +125\).</p>
          <p>Teilen statt Wurzel ziehen: Aus \(x^3 = 216\) folgt nicht \(x = 216 : 3 = 72\). Gesucht ist die Zahl, deren dritte Potenz \(216\) ist: \(x = 6\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 14, [
    ('1a', 3, r'Löse (a) \(x^3 = 343\) (b) \(x^8 = 256\) (c) \(x^5 = -1024\).',
     rf'<p>(a) \(7^3 = 343\): \({L} = \{{7\}}\). (b) Exponent gerade, rechte Seite positiv, \(2^8 = 256\): \({L} = \{{-2;\ 2\}}\). (c) Exponent ungerade, \(4^5 = 1024\): \(x = -\sqrt[5]{{1024}} = -4\), \({L} = \{{-4\}}\).</p>', ''),
    ('1b', 2, r'Wie viele Lösungen? Entscheide ohne zu rechnen. (a) \(x^8 = 5\) (b) \(x^7 = -5\) (c) \(x^6 = -5\) (d) \(x^4 = 0\)',
     r'<p>(a) zwei (gerade, positiv). (b) eine (ungerade). (c) keine (gerade, negativ). (d) eine, nämlich \(0\).</p>', ''),
    ('1c', 3, r'Stell zuerst die Potenz allein, dann löse. (a) \(2x^4 - 162 = 0\) (b) \(5x^3 + 40 = 0\)',
     rf'<p>(a) \(2x^4 = 162\), \(x^4 = 81\): \({L} = \{{-3;\ 3\}}\). (b) \(5x^3 = -40\), \(x^3 = -8\): \({L} = \{{-2\}}\).</p>', ''),
    ('1d', 2, r'Ein Würfel hat das Volumen \(0.125\ \text{m}^3\). Wie lang ist seine Kante? Stell die Gleichung auf.',
     r'<p>\(x^3 = 0.125\). Weil \(0.5^3 = 0.125\) ist, gilt \(x = 0.5\): Die Kante ist \(0.5\ \text{m}\) lang. (Als Gleichung hätte \(x^3 = 0.125\) nur diese eine Lösung — der Exponent ist ungerade.)</p>', ''),
    ('1e', 2, r'Jemand schreibt: «\(x^3 = -1000\) hat keine Lösung, denn aus einer negativen Zahl kann man keine Wurzel ziehen.» Was stimmt daran nicht? Gib die Lösungsmenge an.',
     rf'<p>Der Exponent ist ungerade: Eine negative Zahl hoch drei ist negativ. \((-10)^3 = -1000\), also \({L} = \{{-10\}}\). Geschrieben wird \(x = -\sqrt[3]{{1000}} = -10\). «Keine Lösung» gilt nur bei geradem Exponenten und negativer rechter Seite.</p>', ''),
    ('1f', 2, r'Die Wurzel geht nicht auf. Gib die Lösungsmenge exakt an (mit Wurzelzeichen). (a) \(x^4 = 7\) (b) \(x^3 = -5\)',
     rf'<p>(a) \({L} = \{{-\sqrt[4]{{7}};\ \sqrt[4]{{7}}\}}\). (b) \({L} = \{{-\sqrt[3]{{5}}\}}\).</p>', ''),
], zwei=True)
k1 = kapitel(1, 'potenzgleichungen', 'Potenzgleichungen', 40,
             r'Du löst Gleichungen der Form \(x^n = a\), sagst vor dem Rechnen, wie viele Lösungen es gibt, und stellst die Potenz zuerst allein, wenn sie es noch nicht ist.',
             ('s2-2a-lp-potenz', 'Potenzgleichungen: Wie viele Lösungen?'), sim1,
             ('s2-2a-lp-kontrolle-potenz', 'Kontrollfragen zu Potenzgleichungen'),
             fest1, [uebung('anzahl', 'Wie viele Lösungen?'), uebung('potenz', 'Potenzgleichung lösen'), uebung('potenz-iso', 'Erst allein stellen')],
             auf1, f'<a href="{TS}#typen">Themenseite 2.2a, Potenzgleichungen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 308 242" role="img" aria-label="Wurzelkurve, ihr gespiegelter Ast und eine verschiebbare Gerade mit Lösungen und Scheinlösungen"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-orange"><label for="s2-q"><span class="var">q</span></label><button type="button" class="sl-schritt" data-ziel="s2-q" data-d="-1" aria-label="q um 0.25 kleiner">−</button><input type="range" id="s2-q" data-p="q" min="-4" max="5" step="0.25" value="0"><button type="button" class="sl-schritt" data-ziel="s2-q" data-d="1" aria-label="q um 0.25 grösser">+</button><span class="sl-val"></span></div>
        </div>
        <figcaption>Blau: die Wurzelkurve zur linken Seite. Gestrichelt: dieselbe Kurve nach unten gespiegelt. Orange: die Gerade zur rechten Seite. Die quadrierte Gleichung findet die Schnittstellen mit <b>beiden</b> Kurven — nur die auf der blauen sind Lösungen.</figcaption>
      </figure>'''
fest2 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Wurzelgleichung mit einer Wurzel</div>
          <p>Wurzelgleichung, Probe und Scheinlösung kennst du aus dem Leitprogramm Gleichungen: Grundlagen — dort stand der Wurzel eine Zahl gegenüber. <b>Neu ist hier:</b> Auf der anderen Seite steht ein Term mit \(x\). Beim Quadrieren brauchst du die binomische Formel, es entsteht eine quadratische Gleichung, und es gibt bis zu zwei Kandidaten.</p>
          <p>Steht die Unbekannte unter einer Wurzel, heisst die Gleichung <b>Wurzelgleichung</b>. Der Term unter der Wurzel, der Radikand, darf nicht negativ sein: Das legt die Definitionsmenge fest. Für \(\sqrt{{5 - x}}\) ist \({D} = \{{x \in \mathbb{{R}} \mid x \leq 5\}}\).</p>
          <ol>
            <li><b>Wurzel allein stellen.</b> Ist die andere Seite jetzt negativ, bist du fertig: Eine Wurzel ist nie negativ, \({LEER}\).</li>
            <li><b>Beide Seiten quadrieren.</b> Steht rechts eine Summe oder Differenz: binomische Formel.</li>
            <li><b>Lösen</b> wie eine lineare oder quadratische Gleichung. Das gibt die <b>Kandidaten</b>.</li>
            <li><b>Probe</b> mit jedem Kandidaten in der <b>Ausgangsgleichung</b>. Sie gehört zur Lösung, nicht zur Kontrolle.</li>
          </ol>
          <p><b>Warum die Probe Pflicht ist:</b> Quadrieren ist keine Äquivalenzumformung. Aus der falschen Aussage \(-3 = 3\) wird durch Quadrieren die wahre Aussage \(9 = 9\). Die quadrierte Gleichung kann darum Lösungen haben, die die Ausgangsgleichung nicht hat: <b>Scheinlösungen</b>. Verloren geht beim Quadrieren keine Lösung.</p>
          <p><b>Die Probe in Kurzform:</b> Steht die Wurzel allein, darf die andere Seite für den Kandidaten nicht negativ sein. Bei \(\sqrt{{x + 6}} = x\) heisst das \(x \geq 0\): Der Kandidat \(3\) besteht, \(-2\) nicht. Diese Vorzeichenbedingung zählt wie die Probe.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Probe weglassen oder in der quadrierten Gleichung machen: \(\sqrt{{x + 6}} = x\) führt auf \(3\) und \(-2\). In \(x + 6 = x^2\) passen beide, in der Ausgangsgleichung nur \(3\): \(\sqrt{{-2 + 6}} = 2 \neq -2\).</p>
          <p>Quadrieren, bevor die Wurzel allein steht: Aus \(\sqrt{{x - 2}} + 5 = 8\) wird nicht \(x - 2 + 25 = 64\). Erst \(\mid -5\), dann quadrieren.</p>
          <p>Die Definitionsmenge für die Probe halten: \(-2\) liegt in der Definitionsmenge von \(\sqrt{{x + 6}} = x\) und ist trotzdem keine Lösung.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 14, [
    ('2a', 2, r'Für welche \(x\) ist die Wurzel definiert? (a) \(\sqrt{3x + 12}\) (b) \(\sqrt{8 - 2x}\)',
     r'<p>(a) \(3x + 12 \geq 0 \iff x \geq -4\). (b) \(8 - 2x \geq 0 \iff 8 \geq 2x \iff x \leq 4\).</p>', ''),
    ('2b', 2, r'Löse \(\sqrt{2x - 5} + 4 = 7\).',
     rf'<p>\(\sqrt{{2x - 5}} = 3\), quadriert \(2x - 5 = 9\), \(x = 7\). Probe: \(\sqrt{{9}} + 4 = 7\) ✓. \({L} = \{{7\}}\).</p>', ''),
    ('2c', 3, r'Löse \(\sqrt{4x - 3} = x\).',
     rf'<p>Quadriert: \(4x - 3 = x^2\), also \(x^2 - 4x + 3 = 0\), \((x - 1)(x - 3) = 0\). Kandidaten \(1\) und \(3\). Probe: \(\sqrt{{1}} = 1\) ✓; \(\sqrt{{9}} = 3\) ✓. Beide sind Lösungen: \({L} = \{{1;\ 3\}}\). Nicht jede Wurzelgleichung hat eine Scheinlösung — das zeigt erst die Probe.</p>', ''),
    ('2d', 3, r'Löse \(\sqrt{2x + 5} = x - 5\).',
     rf'<p>Quadriert: \(2x + 5 = x^2 - 10x + 25\), also \(x^2 - 12x + 20 = 0\), \((x - 10)(x - 2) = 0\). Probe: \(x = 10\): \(\sqrt{{25}} = 5 = 10 - 5\) ✓. \(x = 2\): \(\sqrt{{9}} = 3 \neq 2 - 5 = -3\): Scheinlösung. \({L} = \{{10\}}\).</p>', ''),
    ('2e', 2, r'In einer Lösung steht: «\(\sqrt{3x + 4} = x\), quadriert \(3x + 4 = x^2\), also \(x^2 - 3x - 4 = 0\) mit \(x_1 = 4\) und \(x_2 = -1\). Probe: \(3 \cdot 4 + 4 = 4^2\) ✓ und \(3 \cdot (-1) + 4 = (-1)^2\) ✓. \(\mathbb{L} = \{-1;\ 4\}\).» Die Rechnung stimmt, die Lösungsmenge nicht. Was ist bei der Probe schiefgegangen? Gib die richtige Lösungsmenge an.',
     rf'<p>Die Probe steht in der <b>quadrierten</b> Gleichung — dort passt jeder Kandidat, denn aus ihr wurde er berechnet. Sie gehört in die Ausgangsgleichung: \(\sqrt{{3 \cdot 4 + 4}} = \sqrt{{16}} = 4\) ✓; \(\sqrt{{3 \cdot (-1) + 4}} = \sqrt{{1}} = 1 \neq -1\): Scheinlösung. \({L} = \{{4\}}\).</p>', ''),
    ('2f', 2, r'Von einem Turm der Höhe \(h\) (in Metern) sieht man bei klarer Sicht etwa \(s = 3.57 \cdot \sqrt{h}\) Kilometer weit. Wie hoch muss der Turm sein, damit man \(35.7\ \text{km}\) weit sieht?',
     r'<p>\(3.57 \cdot \sqrt{h} = 35.7 \;\mid :3.57\;\) gibt \(\sqrt{h} = 10\), quadriert \(h = 100\). Probe: \(3.57 \cdot \sqrt{100} = 35.7\) ✓. Der Turm muss \(100\ \text{m}\) hoch sein.</p>', ''),
], zwei=True)
k2 = kapitel(2, 'wurzelgleichungen', 'Wurzelgleichungen: quadrieren und Probe', 50,
             r'Du löst Gleichungen mit einer Wurzel: Wurzel allein stellen, quadrieren, lösen. Mit der Probe trennst du Lösungen von Scheinlösungen, und du erklärst, woher Scheinlösungen kommen.',
             ('s2-2a-lp-wurzel', 'Wurzelgleichungen: quadrieren und Probe'), sim2,
             ('s2-2a-lp-kontrolle-wurzel', 'Kontrollfragen zu Wurzelgleichungen'),
             fest2, [uebung('defmenge', 'Wann ist die Wurzel definiert?'), uebung('wurzel-lin', 'Wurzel allein stellen'), uebung('wurzel-quad', 'Quadrieren und Probe')],
             auf2, f'<a href="{TS}#anim-scheinloesung">Themenseite 2.2a, Animation zur Scheinlösung</a> und <a href="{TS}#typen">Wurzelgleichungen</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 3
fest3 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Zwei Wurzeln</div>
          <ul>
            <li><b>Dieselbe Wurzel mehrmals:</b> wie eine Variable zusammenfassen. \(3\sqrt{{x}} = 10 + \sqrt{{x}} \;\mid -\sqrt{{x}}\;\) gibt \(2\sqrt{{x}} = 10\), also \(\sqrt{{x}} = 5\) und \(x = 25\). Probe: \(3 \cdot 5 = 15\) und \(10 + 5 = 15\) ✓.</li>
            <li><b>Wurzel gleich Wurzel:</b> einmal quadrieren. \(\sqrt{{2x + 1}} = \sqrt{{x + 4}}\) gibt \(2x + 1 = x + 4\), also \(x = 3\). Probe: Beide Radikanden sind \(7\), also nicht negativ ✓.</li>
            <li><b>Zwei verschiedene Wurzeln und eine Zahl:</b> eine Wurzel allein stellen, quadrieren (binomische Formel), die übrige Wurzel allein stellen, nochmals quadrieren.</li>
          </ul>
          <p>Beispiel: \(\sqrt{{x + 5}} + \sqrt{{x}} = 5\). Allein stellen: \(\sqrt{{x + 5}} = 5 - \sqrt{{x}}\). Quadrieren: \(x + 5 = 25 - 10\sqrt{{x}} + x\). Wurzel allein: \(10\sqrt{{x}} = 20\), \(\sqrt{{x}} = 2\). Nochmals quadrieren: \(x = 4\). Probe: \(\sqrt{{9}} + \sqrt{{4}} = 5\) ✓.</p>
          <p>Die Probe in der Ausgangsgleichung gehört zu <b>jeder</b> Wurzelgleichung, auch zur einfachsten — nach jedem Quadrieren können Scheinlösungen dazukommen. Steht unterwegs «Wurzel = negative Zahl», gibt es keine Lösung.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Eine Summe gliedweise quadrieren: \((\sqrt{{x + 5}} + \sqrt{{x}})^2\) ist nicht \(x + 5 + x\). Das gäbe \(2x + 5 = 25\), also \(x = 10\) — und die Probe \(\sqrt{{15}} + \sqrt{{10}} \approx 7\) zeigt, dass das falsch ist. Das Quadrat einer Summe hat ein Mittelglied.</p>
          <p>Beim Quadrieren den Faktor vergessen: \((4\sqrt{{x - 3}})^2 = 16\,(x - 3)\), nicht \(4\,(x - 3)\).</p>
          <p>Bei «Wurzel = Wurzel» die Probe weglassen: \(\sqrt{{x - 7}} = \sqrt{{2x - 12}}\) führt auf \(x = 5\), aber beide Radikanden sind dann \(-2\). \({LEER}\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 2, r'Löse \(\sqrt{5x + 4} = \sqrt{2x + 19}\).',
     rf'<p>Quadriert: \(5x + 4 = 2x + 19\), \(3x = 15\), \(x = 5\). Probe: Beide Radikanden sind \(29\) ✓. \({L} = \{{5\}}\).</p>', ''),
    ('3b', 2, r'Löse \(7\sqrt{x} - 4 = 3\sqrt{x} + 8\).',
     rf'<p>\(\mid -3\sqrt{{x}} + 4\): \(4\sqrt{{x}} = 12\), \(\sqrt{{x}} = 3\), \(x = 9\). Probe: \(7 \cdot 3 - 4 = 17\) und \(3 \cdot 3 + 8 = 17\) ✓. \({L} = \{{9\}}\).</p>', ''),
    ('3c', 3, r'Löse \(\sqrt{x + 12} - \sqrt{x} = 2\).',
     rf'<p>\(\sqrt{{x + 12}} = 2 + \sqrt{{x}}\). Quadriert: \(x + 12 = 4 + 4\sqrt{{x}} + x\), also \(4\sqrt{{x}} = 8\), \(\sqrt{{x}} = 2\), \(x = 4\). Probe: \(\sqrt{{16}} - \sqrt{{4}} = 4 - 2 = 2\) ✓. \({L} = \{{4\}}\).</p>', ''),
    ('3d', 4, r'In einer Lösung steht: «\(\sqrt{x + 3} + \sqrt{x} = 3 \;\mid (\ldots)^2\): \(x + 3 + x = 9\), also \(x = 3\).» (a) Zeig mit der Probe, dass \(3\) keine Lösung ist. (b) Welcher Fehler ist passiert? (c) Löse richtig.',
     rf'<p>(a) \(\sqrt{{6}} + \sqrt{{3}}\) ist grösser als \(2 + 1.5 = 3.5\), also nicht \(3\). (b) Die Summe wurde gliedweise quadriert; das Mittelglied \(2\sqrt{{x + 3}}\,\sqrt{{x}}\) fehlt. (c) \(\sqrt{{x + 3}} = 3 - \sqrt{{x}}\), quadriert \(x + 3 = 9 - 6\sqrt{{x}} + x\), also \(6\sqrt{{x}} = 6\), \(\sqrt{{x}} = 1\), \(x = 1\). Probe: \(\sqrt{{4}} + \sqrt{{1}} = 3\) ✓. \({L} = \{{1\}}\).</p>', ''),
    ('3e', 2, r'Begründe ohne zu quadrieren, dass \(\sqrt{x - 2} + \sqrt{x + 3} = 1\) keine Lösung hat.',
     rf'<p>Die erste Wurzel ist nur für \(x \geq 2\) definiert. Dann ist \(x + 3 \geq 5\), also \(\sqrt{{x + 3}} \geq \sqrt{{5}} \gt 2\). Die linke Seite ist somit immer grösser als \(2\) und kann nicht \(1\) sein: \({LEER}\).</p><p class="komm">Gerechnet kommt dasselbe heraus: \(\sqrt{{x + 3}} = 1 - \sqrt{{x - 2}}\) führt auf \(\sqrt{{x - 2}} = -2\).</p>', ''),
], zwei=True)
k3 = kapitel(3, 'zwei-wurzeln', 'Gleichungen mit zwei Wurzeln', 60,
             r'Du löst Gleichungen mit zwei Wurzeln: Gleiche Wurzeln fasst du zusammen, bei «Wurzel gleich Wurzel» quadrierst du einmal, sonst stellst du eine Wurzel allein und quadrierst zweimal — mit der binomischen Formel.',
             ('s2-2a-lp-zweiwurzeln', 'Zwei Wurzeln: zusammenfassen oder zweimal quadrieren'), umformer(3, 'Umformer: Gleichungen mit zwei Wurzeln'),
             ('s2-2a-lp-kontrolle-zweiwurzeln', 'Kontrollfragen zu Gleichungen mit zwei Wurzeln'),
             fest3, [uebung('gleichewurzeln', 'Gleiche Wurzeln zusammenfassen'), uebung('wurzelgleich', 'Wurzel gleich Wurzel'), uebung('zweiwurzeln', 'Zweimal quadrieren')],
             auf3, f'<a href="{TS}#typen">Themenseite 2.2a, Beispiele mit zwei Wurzeln</a> und <a href="{TS}#aufgaben">Aufgaben</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 4
fest4 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Bruchgleichung</div>
          <p>Bruchgleichung, Definitionsmenge und Scheinlösung kennst du aus dem Leitprogramm Gleichungen: Grundlagen — dort mit einem einzigen Nenner. <b>Neu ist hier:</b> mehrere verschiedene Nenner. Dafür brauchst du den Hauptnenner.</p>
          <p>Steht die Unbekannte in einem Nenner, heisst die Gleichung <b>Bruchgleichung</b> (rationale Gleichung). Zahlen, für die ein Nenner null wird, sind ausgeschlossen. Für \(\tfrac{{4}}{{x - 1}} = \tfrac{{2}}{{x + 3}}\) ist \({D} = \mathbb{{R}} \setminus \{{-3;\ 1\}}\).</p>
          <ol>
            <li><b>Definitionsmenge bestimmen:</b> jeden Nenner gleich null setzen.</li>
            <li><b>Mit dem Hauptnenner multiplizieren</b> — jedes Glied, auch Zahlen ohne Bruch. Der Hauptnenner ist der <b>kleinste gemeinsame Nenner</b>: der einfachste Term, der jeden Nenner als Faktor enthält. Haben die Nenner keinen gemeinsamen Faktor, ist er ihr Produkt. Dann kürzen: Die Brüche verschwinden.</li>
            <li><b>Lösen.</b> Das gibt die Kandidaten.</li>
            <li><b>Mit \({D}\) vergleichen:</b> Ein Kandidat, der ausgeschlossen ist, ist eine Scheinlösung.</li>
          </ol>
          <p>Bei zwei einzelnen Brüchen heisst Schritt 2 auch «über Kreuz multiplizieren»: \(\tfrac{{4}}{{x - 1}} = \tfrac{{2}}{{x + 3}}\) gibt \(4(x + 3) = 2(x - 1)\).</p>
          <p><b>Warum Schritt 4 nötig ist:</b> Die Multiplikation mit dem Hauptnenner ist nur für Zahlen aus \({D}\) eine Äquivalenzumformung. Für eine ausgeschlossene Zahl hat die Ausgangsgleichung gar keinen Wert — ein Nenner wäre null. Die neue Gleichung hat keine Nenner mehr und lässt diese Zahl zu. Ein Kandidat ist darum nur dann eine Lösung, wenn er in \({D}\) liegt.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Kandidaten nicht mit \({D}\) vergleichen: \(\tfrac{{x}}{{x - 4}} = \tfrac{{4}}{{x - 4}} + 2\) führt auf \(x = 4\). Aber \(4\) ist ausgeschlossen: \({LEER}\).</p>
          <p>Eine Zahl ohne Bruch nicht mitmultiplizieren: Aus \(\tfrac{{x}}{{x - 4}} = \tfrac{{4}}{{x - 4}} + 2\) wird \(x = 4 + 2(x - 4)\), nicht \(x = 4 + 2\).</p>
          <p>Aus Summen kürzen: In \(\tfrac{{x + 2}}{{x - 2}}\) lässt sich \(x\) nicht kürzen. Gekürzt werden Faktoren, nicht Summanden.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 2, r'Bestimme die Definitionsmenge von \(\dfrac{2}{x + 4} = \dfrac{1}{3x - 6}\). (Lösen musst du die Gleichung nicht.)',
     rf'<p>\(x + 4 = 0\) für \(x = -4\); \(3x - 6 = 0\) für \(x = 2\). \({D} = \mathbb{{R}} \setminus \{{-4;\ 2\}}\).</p>', ''),
    ('4b', 2, r'Löse \(\dfrac{x + 4}{x - 1} = 2\).',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{1\}}\). \(\mid \cdot (x - 1)\): \(x + 4 = 2(x - 1) = 2x - 2\), also \(x = 6\). \(6 \in {D}\): \({L} = \{{6\}}\). Probe: \(\tfrac{{10}}{{5}} = 2\) ✓.</p>', ''),
    ('4c', 3, r'Löse \(\dfrac{2}{x - 5} = \dfrac{5}{x + 1}\).',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{-1;\ 5\}}\). Mit \((x - 5)(x + 1)\) multipliziert: \(2(x + 1) = 5(x - 5)\), also \(2x + 2 = 5x - 25\), \(27 = 3x\), \(x = 9\). \(9 \in {D}\): \({L} = \{{9\}}\). Probe: \(\tfrac{{2}}{{4}} = \tfrac{{5}}{{10}}\) ✓.</p>', ''),
    ('4d', 3, r'Löse \(\dfrac{3x - 2}{x - 2} = \dfrac{4}{x - 2} + 1\).',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{2\}}\). \(\mid \cdot (x - 2)\): \(3x - 2 = 4 + (x - 2)\), also \(3x - 2 = x + 2\), \(2x = 4\), \(x = 2\). Aber \(2 \notin {D}\): Scheinlösung. \({LEER}\).</p>', ''),
    ('4e', 2, r'Löse \(\dfrac{1}{x} + \dfrac{1}{2x} = \dfrac{1}{4}\).',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{0\}}\). Hauptnenner \(4x\): \(4 + 2 = x\), also \(x = 6\). \(6 \in {D}\): \({L} = \{{6\}}\). Probe: \(\tfrac{{1}}{{6}} + \tfrac{{1}}{{12}} = \tfrac{{3}}{{12}} = \tfrac{{1}}{{4}}\) ✓.</p>', ''),
], zwei=True)
k4 = kapitel(4, 'bruchgleichungen', 'Bruchgleichungen: Definitionsmenge und Hauptnenner', 50,
             r'Du bestimmst die Definitionsmenge einer Bruchgleichung, multiplizierst mit dem Hauptnenner, löst die lineare Gleichung, die entsteht, und vergleichst jeden Kandidaten mit der Definitionsmenge.',
             ('s2-2a-lp-bruch', 'Bruchgleichungen: Definitionsmenge und Hauptnenner'), umformer(4, 'Umformer: Bruchgleichungen, die linear werden'),
             ('s2-2a-lp-kontrolle-bruch', 'Kontrollfragen zu Bruchgleichungen'),
             fest4, [uebung('bruchdef', 'Definitionsmenge'), uebung('bruchlin', 'Über Kreuz'), uebung('bruchschein', 'Kandidat oder Scheinlösung?')],
             auf4, f'<a href="{TS}#anim-pol-falle">Themenseite 2.2a, Animation zur Definitionslücke</a> und <a href="{TS}#typen">Rationale Gleichungen</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 5
fest5 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Bruchgleichung, die quadratisch wird</div>
          <p>Das Verfahren bleibt dasselbe: Definitionsmenge, Hauptnenner, lösen, mit \({D}\) vergleichen. Neu ist nur, dass nach dem Multiplizieren ein \(x^2\) stehen bleibt. Dann alles auf eine Seite bringen und die quadratische Gleichung lösen (Faktorisieren oder Mitternachtsformel). Das gibt höchstens zwei Kandidaten.</p>
          <p>Beispiel: \(\tfrac{{10}}{{x}} = x + 3\) mit \({D} = \mathbb{{R}} \setminus \{{0\}}\). \(\mid \cdot x\): \(10 = x^2 + 3x\), also \(x^2 + 3x - 10 = 0\), \((x + 5)(x - 2) = 0\). Beide Kandidaten liegen in \({D}\): \({L} = \{{-5;\ 2\}}\).</p>
          <p><b>Nenner zuerst faktorisieren.</b> Sonst siehst du weder alle ausgeschlossenen Zahlen noch den Hauptnenner: \(x^2 - 4 = (x - 2)(x + 2)\). Für \(\tfrac{{1}}{{x - 2}} + 1 = \tfrac{{4}}{{x^2 - 4}}\) ist \({D} = \mathbb{{R}} \setminus \{{-2;\ 2\}}\) und der Hauptnenner \((x - 2)(x + 2)\). Der Faktor \(x - 2\) steckt in beiden Nennern, im Hauptnenner steht er nur einmal: Der Hauptnenner ist der kleinste gemeinsame Nenner, nicht immer das Produkt der Nenner.</p>
          <p><b>Sachaufgaben:</b> Nicht jede Lösung der Gleichung passt zur Frage. Eine Anzahl Personen oder eine Geschwindigkeit ist nicht negativ.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Beide Kandidaten ungeprüft übernehmen: \(\tfrac{{1}}{{x - 2}} + 1 = \tfrac{{4}}{{x^2 - 4}}\) führt auf \(x^2 + x - 6 = 0\) mit den Kandidaten \(2\) und \(-3\). \(2\) ist ausgeschlossen: \({L} = \{{-3\}}\).</p>
          <p>Nur einen Teil multiplizieren: Aus \(\tfrac{{10}}{{x}} = x + 3\) wird \(10 = x^2 + 3x\), nicht \(10 = x^2 + 3\).</p>
          <p>Mit zu viel multiplizieren: Das Produkt der Nenner \((x - 2)(x^2 - 4)\) enthält den Faktor \(x - 2\) doppelt. Es ist ein gemeinsamer Nenner, aber nicht der kleinste — es entstünde eine Gleichung dritten Grades.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 14, [
    ('5a', 2, r'Löse \(x + \dfrac{12}{x} = 7\).',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{0\}}\). \(\mid \cdot x\): \(x^2 + 12 = 7x\), also \(x^2 - 7x + 12 = 0\), \((x - 3)(x - 4) = 0\). Beide in \({D}\): \({L} = \{{3;\ 4\}}\).</p>', ''),
    ('5b', 3, r'Löse \(\dfrac{6}{x + 1} = x\) und mach mit beiden Lösungen die Probe.',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{-1\}}\). \(\mid \cdot (x + 1)\): \(6 = x^2 + x\), also \(x^2 + x - 6 = 0\), \((x + 3)(x - 2) = 0\). \({L} = \{{-3;\ 2\}}\). Probe: \(\tfrac{{6}}{{-2}} = -3\) ✓; \(\tfrac{{6}}{{3}} = 2\) ✓.</p>', ''),
    ('5c', 3, r'Löse \(\dfrac{2}{x - 1} - 1 = \dfrac{4}{x^2 - 1}\).',
     rf'<p>\(x^2 - 1 = (x - 1)(x + 1)\), also \({D} = \mathbb{{R}} \setminus \{{-1;\ 1\}}\). Mit \((x - 1)(x + 1)\) multipliziert: \(2(x + 1) - (x^2 - 1) = 4\), also \(-x^2 + 2x + 3 = 4\), \(x^2 - 2x + 1 = 0\), \((x - 1)^2 = 0\). Einziger Kandidat: \(x = 1\). Aber \(1 \notin {D}\): \({LEER}\).</p>', ''),
    ('5d', 3, r'Löse \(\dfrac{1}{x} + \dfrac{1}{x + 2} = 1\). Die Wurzel geht nicht auf: Lass sie stehen.',
     rf'<p>\({D} = \mathbb{{R}} \setminus \{{-2;\ 0\}}\). Mit \(x(x + 2)\) multipliziert: \((x + 2) + x = x^2 + 2x\), also \(2 = x^2\). \(x = \pm\sqrt{{2}}\), beide in \({D}\): \({L} = \{{-\sqrt{{2}};\ \sqrt{{2}}\}}\).</p>', ''),
    ('5e', 3, r'Eine Velofahrerin fährt \(60\ \text{km}\). Wäre sie \(5\ \text{km/h}\) schneller, bräuchte sie eine Stunde weniger. Wie schnell fährt sie? Stell eine Gleichung für die Geschwindigkeit \(v\) auf (Zeit = Weg : Geschwindigkeit).',
     r'<p>Zeiten in Stunden: \(\dfrac{60}{v} - \dfrac{60}{v + 5} = 1\). Mit \(v(v + 5)\) multipliziert: \(60(v + 5) - 60v = v^2 + 5v\), also \(300 = v^2 + 5v\), \(v^2 + 5v - 300 = 0\), \((v - 15)(v + 20) = 0\). \(v = -20\) passt nicht zur Frage. Sie fährt \(15\ \text{km/h}\). Probe: \(\tfrac{60}{15} = 4\ \text{h}\), \(\tfrac{60}{20} = 3\ \text{h}\) ✓.</p>', ''),
], zwei=True)
k5 = kapitel(5, 'bruchgleichungen-quadratisch', 'Bruchgleichungen, die quadratisch werden', 65,
             r'Du löst Bruchgleichungen, die auf eine quadratische Gleichung führen, faktorisierst dafür zuerst die Nenner und sortierst Kandidaten aus, die nicht in der Definitionsmenge liegen — auch in Sachaufgaben.',
             ('s2-2a-lp-bruchquad', 'Bruchgleichungen, die quadratisch werden'), umformer(5, 'Umformer: Bruchgleichungen, die quadratisch werden'),
             ('s2-2a-lp-kontrolle-bruchquad', 'Kontrollfragen zu quadratischen Bruchgleichungen'),
             fest5, [uebung('bruchquad', 'Bruchgleichung mit zwei Lösungen'), uebung('bruchfalle', 'Kandidaten prüfen')],
             auf5, f'<a href="{TS}#typen">Themenseite 2.2a, Beispiele</a> und <a href="{TS}#aufgaben">Aufgaben</a>', komp='K2')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/' + LPNAME + '/'
GT_MIN, GT_P = 45, 34
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 2.2 · Kapitel 1–5</span><span class="zeit">≈ {GT_MIN} min · {GT_P} Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, ohne Taschenrechner, mit Rechenweg.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>30 – 34 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>23 – 29 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>15 – 22 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 14 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1, G2 → 1; G3, G4 → 2; G5, G6, G7 → 3; G8 → 4; G9, G10 → 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s2-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/gleichungen.html">Lernpfad 2.2 Gleichungstypen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

GESAMT = 15 + 40 + 50 + 60 + 50 + 65 + GT_MIN
assert GESAMT == 325
oben = f'''<div id="nav-root"></div>
<!-- Leitprogramm Potenz-, Wurzel- und Bruchgleichungen, Version 1.0 (25.12.2026). Gebaut aus
     scripts/lp/potenz-wurzel-bruchgleichungen/seite.py — Änderungen dort, nicht in dieser Datei.
     Grundlage: HOWTO-leitprogramme.md; Gerüst und Bereichsfarbe Violett wie im Leitprogramm Struktur-Blick auf Terme
     (SP 1.1), Umformer, Aufgabenleiste und Übungsrahmen wie im Leitprogramm Quadratische Gleichungen (GF 2.2b).

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.2 «Gleichungstypen» — die zwei Kompetenzen dieses Leitprogramms,
     wörtlich wie in der RLP-Box der Themenseite schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html
     (im RLP, Math-SP.pdf, steht «Potenz-Gleichungen» mit Bindestrich, sonst gleich):
       K1  elementare Potenzgleichungen lösen (auch ohne Hilfsmittel)
       K2  Wurzelgleichungen und rationale Gleichungen lösen, die auf lineare oder quadratische Gleichungen führen
           (auch ohne Hilfsmittel)
     Die übrigen Kompetenzen von SP 2.2 (Exponential- und Logarithmusgleichungen: Themenseite 2.2b; Betrags-,
     Polynom- und Ungleichungen: Themenseite 2.2c) gehören nicht hierher.

     Kompetenzmatrix (Einführung | Erarbeitung | Übung | Gesamttest):
       K1                     | Clip 1 | Sim 1 (Kurve und Waagrechte), Kontrollclip 1 | Übungen anzahl, potenz, potenz-iso; 1a–1f | G1, G2
       K2 Wurzelgleichungen   | Clip 2, 3 | Sim 2 (gespiegelter Ast), Umformer 3, Kontrollclips 2, 3 | defmenge, wurzel-lin, wurzel-quad,
                                gleichewurzeln, wurzelgleich, zweiwurzeln; 2a–2f, 3a–3e | G3, G4, G5, G6, G7
       K2 rationale Gleichungen | Clip 4, 5 | Umformer 4, 5, Kontrollclips 4, 5 | bruchdef, bruchlin, bruchschein, bruchquad,
                                bruchfalle; 4a–4e, 5a–5e | G8, G9, G10

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Simulation | Vorzeigebeispiel | typischer Fehler | Minuten):
       0 | Vorwissen: lineare und quadratische Gleichung, Binom, Potenzen und Wurzeln, Äquivalenzumformung | — |
           g2-1-lp-aequivalenz (bestehend) | — | — | — | 15
       1 | x^n = a lösen, Anzahl Lösungen vorhersagen, Potenz allein stellen | K1 | potenz, kontrolle-potenz |
           Kurve y = x^n und Waagrechte y = a, 7 Aufgaben | x⁴ = 256, x⁴ = −256, x³ = −125, 4x³ + 3 = 111 |
           nur die positive Lösung; ± oder «keine Lösung» bei ungeradem Exponenten | 40
       2 | eine Wurzel: allein stellen, quadrieren, Probe; Scheinlösung erklären | K2 | wurzel, kontrolle-wurzel |
           √(x + 4) = x + q mit gespiegeltem Ast, 6 Aufgaben | √(x + 6) = x (Kandidaten 3 und −2) |
           Probe weglassen; quadrieren, bevor die Wurzel allein steht | 50
       3 | zwei Wurzeln: zusammenfassen, einmal oder zweimal quadrieren | K2 | zweiwurzeln, kontrolle-zweiwurzeln |
           Umformer, 6 Aufgaben | √(x + 5) + √x = 5 (richtig 4; gliedweise quadriert 10) und √(x + 5) − √x = 5 (keine) |
           Summe gliedweise quadrieren | 60
       4 | Bruchgleichung → linear: 𝔻, Hauptnenner, Kandidat mit 𝔻 vergleichen | K2 | bruch, kontrolle-bruch |
           Umformer, 5 Aufgaben | 4/(x − 1) = 2/(x + 3); x/(x − 4) = 4/(x − 4) + 2 (Kandidat 4 ausgeschlossen) |
           Kandidat nicht mit 𝔻 vergleichen; Zahl ohne Bruch nicht mitmultiplizieren | 50
       5 | Bruchgleichung → quadratisch: Nenner faktorisieren, Kandidaten aussortieren, Sachaufgabe | K2 |
           bruchquad, kontrolle-bruchquad | Umformer, 5 Aufgaben | 10/x = x + 3; 1/(x − 2) + 1 = 4/(x² − 4) (Kandidat 2
           ausgeschlossen); Rechnung teilen | beide Kandidaten ungeprüft übernehmen | 65
       Gesamttest | — | K1, K2 | — | — | — | — | 45
       Summe 325 min ≈ 7 bis 8 Lektionen zu 45 min (nach der Prüfung vom 26.12.2026 angehoben: Kapitel 3 und 5
       brauchen mit Umformer, drei Übungstypen und Aufgaben deutlich über eine Lektion).

     Abgrenzung (Prüfung vom 26.12.2026): Das Leitprogramm Gleichungen: Grundlagen (GF 2.1, Kapitel 3) führt Bruch- und
     Wurzelgleichung, 𝔻, Probe und Scheinlösung an einfachen Beispielen ein (Wurzel = Zahl, ein Nenner); das
     Leitprogramm Gleichungen: Strategie (SP 2.1) ordnet die Typen und zeigt am Bild 2√x = x − b, dass es
     Scheinlösungen gibt. Hier wird das aufgerufen (Vortest 0f, erster Satz im Festhalten von Kapitel 2 und 4), nicht
     neu aufgebaut. Der Zugewinn: sicher ohne Hilfsmittel lösen, rechts ein Term mit x (binomische Formel), zwei
     Wurzeln, mehrere Nenner (Hauptnenner), Bruchgleichungen, die quadratisch werden. Simulation 2 nimmt ein anderes
     Beispiel als SP 2.1 (√(x + 4) = x + q): Kandidaten rechnen und im Bild wiederfinden.

     Vorzeigebeispiele sind so gewählt, dass der typische Fehler ein anderes Ergebnis gibt (pruefe.py):
       √(x + 5) + √x = 5 gliedweise quadriert gibt 10 statt 4; x³ = 216 «geteilt» gibt 72 statt 6;
       x/(x − 4) = 4/(x − 4) + 2 ohne Multiplikation der 2 gibt 6 statt «keine Lösung».

     Bewusst weggelassen: Substitution (√ als neue Variable; Themenseite, Vertiefung) — jede Gleichung dieses
     Leitprogramms geht ohne sie; Wurzelgleichungen mit drei Wurzeln oder höheren Wurzeln; Potenzgleichungen mit
     gebrochenem oder negativem Exponenten (Potenzgesetze: SP 1.2); Näherungslösungen mit dem Taschenrechner (beide
     Kompetenzen tragen im RLP den Vermerk «auch ohne Hilfsmittel»; das ganze Leitprogramm und der Gesamttest kommen
     ohne Taschenrechner aus, es gibt darum auch keine Angaben zum TI-30X); Bruchungleichungen und
     Parameterdiskussionen; Exponential-, Logarithmus-, Betrags- und Polynomgleichungen (SP 2.2b, 2.2c).
     Vorausgesetzt (Vortest mit Verweis): lineare Gleichungen, quadratische Gleichungen, Äquivalenzumformungen,
     binomische Formeln, Potenzen und n-te Wurzeln.

     Konventionen und Abweichungen von der Themenseite:
       · Lösungsmenge 𝕃 und Definitionsmenge 𝔻 mit Doppelstrich (\\mathbb), Elemente mit Strichpunkt, leere Menge {{}}
         (HOWTO-leitprogramme §10, STYLEGUIDE §2.11). Die Themenseite 2.2a schreibt im Fliesstext L und D.
       · Wurzeln nur aus nicht negativen Radikanden, auch bei ungeradem Wurzelexponenten: x³ = −125 hat die Lösung
         x = −∛125 (wie die Tabelle der Themenseite: x = −ⁿ√|c|). Die Themenseite schreibt an zwei Stellen (Mini-Check,
         Lösung A3) dagegen ∛(−27) = −3.
       · Bei Wurzelgleichungen entscheidet die Probe in der Ausgangsgleichung, nicht die Definitionsmenge (ein Kandidat
         kann in 𝔻 liegen und trotzdem Scheinlösung sein). Bei Bruchgleichungen genügt der Vergleich mit 𝔻.
     Farben: Gleichung und Kurve blau, Umformung, Parameter und Gerade orange, Lösungen grün, Fehler und Scheinlösung rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation oder Umformer mit Aufgabenleiste → ③ Kontrollclip mit Fragen
     → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/potenz-wurzel-bruchgleichungen/*.tex). Alle festen Aufgaben: feste.py. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>{NAME}</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund {GESAMT} Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 2.2</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Potenzgleichungen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Wurzelgleichungen</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Zwei Wurzeln</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Bruchgleichungen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Bruchgleichungen, quadratisch</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 und 2 stellst du Regler, bis die Leiste ✓ zeigt. In Kapitel 3 bis 5 wählst du im Umformer jeden Schritt selbst, füllst Lücken und gibst am Schluss die Lösungsmenge ein.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.2 (Gleichungstypen) — die zwei Kompetenzen dieses Leitprogramms:</p>
        <ul>
          <li><b>K1</b> elementare Potenzgleichungen lösen (auch ohne Hilfsmittel) — Kapitel 1</li>
          <li><b>K2</b> Wurzelgleichungen und rationale Gleichungen lösen, die auf lineare oder quadratische Gleichungen führen (auch ohne Hilfsmittel) — Wurzelgleichungen: Kapitel 2 und 3; rationale Gleichungen (Bruchgleichungen): Kapitel 4 und 5</li>
        </ul>
        <p class="rlp-quelle">«Auch ohne Hilfsmittel» heisst: Alles hier geht ohne Taschenrechner, auch der Gesamttest.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): lineare und quadratische Gleichungen, Äquivalenzumformungen, binomische Formeln, Potenzen und \\(n\\)-te Wurzeln, dazu Bruch- und Wurzelgleichung an einfachen Beispielen (Gleichungen: Grundlagen, Kapitel 3). Nicht hier: Substitution (Themenseite 2.2a, Vertiefung — jede Gleichung hier geht ohne sie), Exponential- und Logarithmusgleichungen (Themenseite 2.2b), Betrags-, Polynom- und Ungleichungen (Themenseite 2.2c).</p>
      </details>
    </div>
'''
unten = f'''
    <div class="fuss">
      <span>Leitprogramm {NAME} · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
assert MINUTEN == {1: 40, 2: 50, 3: 60, 4: 50, 5: 65}, MINUTEN
assert sum(PUNKTE.values()) == 13 + 14 + 14 + 13 + 12 + 14, PUNKTE
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
