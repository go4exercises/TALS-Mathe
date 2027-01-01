"""Baut leitprogramme/zehnerpotenzen-quadratwurzeln.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/zehnerpotenzen-quadratwurzeln/seite.py

Leitprogramm zur Themenseite GF 1.4 (grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html). Liest Kopf (inkl. <style>)
und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-zehnerpotenzen-quadratwurzeln-thema, lp-zehnerpotenzen-quadratwurzeln-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf, sobald die Seite dort eingetragen ist). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/zehnerpotenzen-quadratwurzeln.html'
NAME = 'Zehnerpotenzen und Quadratwurzeln'
MARKE = '\n/* ════════ Zehnerpotenzen und Quadratwurzeln'
SKRIPT = '<script>\n/* Leitprogramm Zehnerpotenzen und Quadratwurzeln (GF 1.4) —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-zehnerpotenzen-quadratwurzeln-')
    alt = alt.replace('\n/* ════════ Lineare Gleichungen', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Lineare Gleichungen —', SKRIPT, 1)

kopf = alt[:alt.index('</style>')]
if MARKE in kopf:
    kopf = kopf[:kopf.index(MARKE)]
i = alt.index('<script>\n  window.MathJax')
j = alt.index(SKRIPT)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py (seit 10.10.2026): hier nur leere FUSS-Marken.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Zehnerpotenzen und Quadratwurzeln (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Lineare Gleichungen.
   Farben: Basis, Mantisse, erste Potenz und Seite blau; Exponent, zweite Potenz und Teilquadrat orange;
   Ergebnis und Ziel grün; Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:340px}
.sim-breit > svg{max-width:600px}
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
.kompetenzen .ohm{font-size:.72rem;padding:1px 7px;border-radius:999px;background:var(--orange-hell);border:1px solid var(--orange-rand);white-space:nowrap}
.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.sim-wahl{font-family:var(--sans);font-size:.88rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe sup{font-size:1em;vertical-align:.9em;line-height:0}
.ue-eingabe sup input{width:3.2em}
.sim-formel{line-height:1.7}
.sim-formel sup{font-size:.72em;line-height:0}
.nb{white-space:nowrap}
.gesetze{border-collapse:collapse;font-size:.95rem;margin:8px 0 10px;width:100%}
.gesetze td{border-top:1px solid var(--blau-rand);padding:5px 8px 5px 0;vertical-align:middle}
.gesetze td:first-child{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2);white-space:nowrap}
/* Schmal: Name und Formel untereinander — nebeneinander blieb der Formel bei 360 px kein Platz (24.12.2026). */
@media(max-width:560px){.gesetze td{display:block}.gesetze td:first-child{padding-bottom:0;white-space:normal}.gesetze td+td{border-top:0;padding-top:2px}}
/* Simulation 1: Stellentafel */
.st-zelle{fill:var(--papier-2);stroke:var(--linie);stroke-width:1}
.st-zelle.st-aktiv{fill:var(--orange-hell);stroke:var(--orange);stroke-width:2}
.st-ziffer{fill:var(--blau);font-family:var(--mono);font-size:27px;font-weight:700}
.st-ziffer.st-null{fill:var(--tinte-2);font-weight:400}
.st-kopf{fill:var(--tinte-2);font-family:var(--sans);font-size:15px}
.st-kopf-aktiv{fill:var(--orange);font-size:19px;font-weight:700}
.st-hoch{font-size:.74em}
@media(max-width:560px){.st-kopf{font-size:23px}.st-kopf-aktiv{font-size:27px}}
.st-punkt{fill:var(--tinte)}
.st-marke{fill:var(--orange)}
.st-mlinie{stroke:var(--orange);stroke-width:2.5;stroke-dasharray:5 4}
.st-pfeil{stroke:var(--orange);stroke-width:2}
/* Simulation 2: Faktor-Kacheln */
.ka{stroke-width:1.6}
.ka-n{fill:var(--blau-hell);stroke:var(--blau)}
.ka-m{fill:var(--orange-hell);stroke:var(--orange)}
.ka-text{fill:var(--tinte);font-family:var(--serif);font-style:italic}
.ka-weg{opacity:.32}
.ka-strich{stroke:var(--rot);stroke-width:2.2}
.ka-zeichen{fill:var(--tinte);font-family:var(--serif);font-size:30px}
.ka-bruch{stroke:var(--tinte);stroke-width:2.4}
.ka-reihe{fill:none;stroke:var(--orange);stroke-width:1.8}
/* Simulation 3: Quadrat einschachteln */
.qu-s{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2.4}
.qu-a{fill:none;stroke:var(--gruen);stroke-width:2.6;stroke-dasharray:7 5}
/* Simulation 4: Quadrat zerlegen */
.qz-gross{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2.6}
.qz-linie{stroke:var(--blau);stroke-width:1}
.qz-teil{fill:var(--orange-hell);stroke:var(--orange);stroke-width:2.6}
.qz-teil.qz-krumm{fill:var(--papier-2);stroke:var(--tinte-2);stroke-dasharray:4 3}
.qz-text{fill:var(--tinte);font-family:var(--sans);font-size:13px}
.qz-text.qz-o{fill:var(--orange);font-weight:700;font-size:14px}
/* Umformer: Verlauf wie im Heft — Term links, Schritt rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;gap:2px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.95em}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--mono);font-size:.95rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px}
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
.uf-loesung{color:var(--gruen);font-size:1.05rem;padding:4px 2px}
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


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp, phase2='Tüfteln'):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 1.4 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
      <h2 id="{kid}">{titel}</h2>
      <p class="ziel">{ziel}</p>

      <p class="phase"><span>①</span> Clip</p>
      {clipkarte(*clip1)}

      <p class="phase"><span>②</span> {phase2}</p>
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


TA = '../grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html'

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross sim-breit" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 600 160" role="img" aria-label="Stellentafel: Die Ziffern der Zahl stehen in ihren Spalten, der Exponent n markiert eine Spalte, dahinter steht der Punkt der Mantisse"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-orange"><label for="s1-n"><span class="var">Exponent n</span></label><input type="range" id="s1-n" data-p="n" min="-8" max="6" step="1" value="0"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Zehnerpotenzen und wissenschaftliche Notation</div>
          <p>Eine <b>Zehnerpotenz</b> ist eine Potenz mit Basis 10 (Themenseite):</p>
          <p>\[ 10^n = \underbrace{10 \cdot 10 \cdot \ldots \cdot 10}_{n \text{ Faktoren}} \quad (n \in \mathbb{N}) \]</p>
          <p>\[ 10^{-n} = \frac{1}{10^n}, \qquad 10^0 = 1 \]</p>
          <p>Der Exponent bei \(10^n\) ist die Anzahl Stellen, um die der Dezimalpunkt verschoben wird — bei positivem \(n\) nach rechts (die Zahl wird grösser), bei negativem \(n\) nach links (die Zahl wird kleiner). Das ist der Weg von der Mantisse zur Zahl; von der Zahl zur Mantisse wandert der Punkt umgekehrt.</p>
          <p>In der <b>wissenschaftlichen Notation</b> wird jede Zahl ausser null als Produkt einer Mantisse mit einer Zehnerpotenz geschrieben:</p>
          <p>\[ a \cdot 10^n \qquad \text{mit } 1 \leq |a| \lt 10 \text{ und } n \in \mathbb{Z} \]</p>
          <p>Die Mantisse \(a\) hat genau eine Ziffer vor dem Dezimalpunkt, und diese ist nicht null: \(46\,000 = 4.6 \cdot 10^4\) und \(0.0023 = 2.3 \cdot 10^{-3}\).</p>
          <p><b>Vergleichen:</b> Zwei positive Zahlen in wissenschaftlicher Notation (beide Mantissen zwischen \(1\) und \(10\)) vergleichst du so: zuerst die Exponenten, erst bei gleichem Exponenten die Mantissen. \(3.1 \cdot 10^5\) ist grösser als \(9.8 \cdot 10^4\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Der negative Exponent macht die Zahl klein, nicht negativ: \(10^{-3} = 0.001\), nicht \(-1000\).</p>
          <p>Nullen zählen statt Stellen: \(0.0023\) hat zwei Nullen nach dem Punkt, der Punkt wandert aber um drei Stellen — der Exponent ist \(-3\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 14, [
    ('1a', 3, r'Schreib als Dezimalzahl: \(10^5\); \(10^{-4}\); \(10^0\).',
     r'<p>\(10^5 = 100\,000\); \(10^{-4} = \tfrac{1}{10^4} = 0.0001\); \(10^0 = 1\).</p>', ''),
    ('1b', 3, r'Schreib in wissenschaftlicher Notation: \(64\,000\); \(0.000\,27\); \(7\,040\,000\).',
     r'<p>\(6.4 \cdot 10^4\); \(2.7 \cdot 10^{-4}\); \(7.04 \cdot 10^6\).</p><p class="komm">Der Punkt wandert hinter die erste Ziffer, die nicht null ist; die Zahl der Stellen ist der Exponent.</p>', ''),
    ('1c', 2, r'Schreib als Dezimalzahl: \(3.7 \cdot 10^3\); \(4.05 \cdot 10^{-3}\).',
     r'<p>\(3\,700\); \(0.004\,05\).</p>', ''),
    ('1d', 2, r'Ordne der Grösse nach, die kleinste Zahl zuerst: \(4.5 \cdot 10^{-4}\); \(9.1 \cdot 10^{-6}\); \(1.2 \cdot 10^{-3}\).',
     r'<p>\(9.1 \cdot 10^{-6} \lt 4.5 \cdot 10^{-4} \lt 1.2 \cdot 10^{-3}\). Alle drei Zahlen sind positiv und normiert, also entscheiden zuerst die Exponenten: \(-6 \lt -4 \lt -3\).</p><p class="komm">Die grösste Mantisse (9.1) gehört hier zur kleinsten Zahl.</p>', ''),
    ('1e', 2, r'Warum ist \(10^{-3}\) keine negative Zahl?',
     r'<p>\(10^{-3}\) heisst \(\tfrac{1}{10^3} = \tfrac{1}{1000} = 0.001\). Ein Bruch aus zwei positiven Zahlen ist positiv. Das Minus im Exponenten sagt nur: Die Zehnerpotenz steht im Nenner, die Zahl ist kleiner als \(1\).</p>', ''),
    ('1f', 2, r'Jemand schreibt: «\(0.000\,72 = 7.2 \cdot 10^{-3}\), denn es sind drei Nullen nach dem Punkt.» Was ist falsch? Schreib richtig.',
     r'<p>Gezählt werden die Stellen, um die der Punkt wandert, nicht die Nullen: Von \(0.000\,72\) bis \(7.2\) sind es vier Stellen. Richtig: \(7.2 \cdot 10^{-4}\). Probe: \(7.2 \cdot 10^{-3} = 0.0072\).</p>', ''),
])
k1 = kapitel(1, 'zehnerpotenzen', 'Zehnerpotenzen und wissenschaftliche Notation', 40,
             r'Du deutest Zehnerpotenzen mit positiven und negativen Exponenten und schreibst Zahlen in wissenschaftlicher Notation \(a \cdot 10^n\) — und zurück.',
             ('g1-4-lp-zehnerpotenzen', 'Zehnerpotenzen: der Punkt wandert'),
             sim1, ('g1-4-lp-kontrolle-zehnerpotenzen', 'Kontrollfragen zu den Zehnerpotenzen'),
             fest1, [uebung('wiss-schreiben', 'In wissenschaftliche Notation'), uebung('wiss-lesen', 'Zurück zur Dezimalzahl')],
             auf1, f'<a href="{TA}#zehnerpotenzen">Themenseite 1.4, Zehnerpotenzen</a> und <a href="{TA}#wissenschaftlich">Wissenschaftliche Notation</a> (dort auch die Engineering-Notation und die Vorsätze von Piko bis Tera)', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross sim-breit" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Modus <select class="sim-wahl" aria-label="Modus">
          <option value="mal" selected>mal: aⁿ · aᵐ</option>
          <option value="durch">durch: aⁿ : aᵐ</option>
          <option value="hoch">hoch: (aⁿ)ᵐ</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 600 230" role="img" aria-label="Faktor-Kacheln: Jede Kachel ist ein Faktor a; der Exponent zählt die Kacheln"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s2-n"><span class="var">n</span></label><input type="range" id="s2-n" data-p="n" min="1" max="6" step="1" value="3"><span class="sl-val"></span></div>
          <div class="sl-grp akz-orange"><label for="s2-m"><span class="var">m</span></label><input type="range" id="s2-m" data-p="m" min="1" max="6" step="1" value="4"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Potenzgesetze</div>
          <p>Für jede Basis \(a, b\) (mit \(a, b \neq 0\), wo Division oder negative Exponenten auftreten) und ganzzahlige Exponenten \(n, m\) (Themenseite):</p>
          <table class="gesetze">
            <tr><td>P1 gleiche Basis multiplizieren</td><td>\(a^n \cdot a^m = a^{n+m}\)</td></tr>
            <tr><td>P2 gleiche Basis dividieren</td><td>\(\dfrac{a^n}{a^m} = a^{n-m}\)</td></tr>
            <tr><td>P3 Potenz einer Potenz</td><td>\((a^n)^m = a^{n \cdot m}\)</td></tr>
            <tr><td>P4 Produkt potenzieren</td><td>\((a \cdot b)^n = a^n \cdot b^n\)</td></tr>
            <tr><td>P5 Quotient potenzieren</td><td>\(\left(\dfrac{a}{b}\right)^n = \dfrac{a^n}{b^n}\)</td></tr>
            <tr><td>P6 Exponent null</td><td>\(a^0 = 1\) (\(a \neq 0\))</td></tr>
            <tr><td>P7 negative Exponenten</td><td>\(a^{-n} = \dfrac{1}{a^n}\)</td></tr>
          </table>
          <p>Der Exponent zählt Faktoren: Darum addiert das Multiplizieren die Exponenten, und das Kürzen subtrahiert sie. P6 und P7 sind keine neuen Regeln, sondern das, was P2 verlangt, wenn unten gleich viele oder mehr Faktoren stehen.</p>
          <p><b>Gleicher Exponent statt gleicher Basis (P4, P5):</b> Die Faktoren lassen sich zu Paaren ordnen.</p>
          <p>\[ 2^4 \cdot 5^4 = (2 \cdot 5)^4 = 10^4, \qquad (5x)^2 = 5^2 \cdot x^2 = 25x^2 \]</p>
          <p>\[ \left(\frac{3}{4}\right)^2 = \frac{3^2}{4^2} = \frac{9}{16} \]</p>
          <p>Steht in der Klammer selbst eine Potenz, kommen P4 und P3 zusammen: \((2a^3)^2 = 2^2 \cdot (a^3)^2 = 4a^6\).</p>
          <p><b>Rechnen in wissenschaftlicher Notation:</b> Mantissen und Zehnerpotenzen getrennt verrechnen, am Schluss normieren.</p>
          <p>\[ (2.4 \cdot 10^3) \cdot (8 \cdot 10^9) = (2.4 \cdot 8) \cdot 10^{3+9} = 19.2 \cdot 10^{12} = 1.92 \cdot 10^{13} \]</p>
          <p>Ist die Mantisse nach dem Rechnen kleiner als \(1\), geht es in die andere Richtung — die Mantisse wird zehnmal grösser, der Exponent um \(1\) kleiner:</p>
          <p>\[ (1.2 \cdot 10^5) : (4 \cdot 10^{-2}) = (1.2 : 4) \cdot 10^{5-(-2)} = 0.3 \cdot 10^{7} = 3 \cdot 10^{6} \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>P1 und P2 gelten nur bei gleicher Basis: \(2^3 \cdot 5^4 \neq 10^7\). Der Wert ist \(8 \cdot 625 = 5\,000\).</p>
          <p>Für Summen gibt es kein Potenzgesetz: \(2^3 + 2^4 = 8 + 16 = 24\), nicht \(2^7\).</p>
          <p>Exponenten multiplizieren statt addieren: \(a^3 \cdot a^4 = a^7\), nicht \(a^{12}\) — das wäre \((a^3)^4\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 15, [
    ('2a', 3, r'Schreib als eine Potenz und berechne: \(2^3 \cdot 2^2\); \(\dfrac{3^6}{3^4}\); \((2^2)^4\).',
     r'<p>\(2^{3+2} = 2^5 = 32\); \(3^{6-4} = 3^2 = 9\); \(2^{2 \cdot 4} = 2^8 = 256\).</p>', ''),
    ('2b', 3, r'Berechne als Bruch oder ganze Zahl: \(4^{-2}\); \(7^0\); \(2^3 \cdot 2^{-5}\).',
     r'<p>\(4^{-2} = \tfrac{1}{4^2} = \tfrac{1}{16}\); \(7^0 = 1\); \(2^{3 + (-5)} = 2^{-2} = \tfrac{1}{4}\).</p>', ''),
    ('2c', 3, r'Vereinfache: \(x^4 \cdot x^{-1}\); \((3x^2)^3\); \(\dfrac{a^6}{a^2 \cdot a^5}\) (\(x, a \neq 0\)).',
     r'<p>\(x^{4-1} = x^3\); \(3^3 \cdot x^{2 \cdot 3} = 27x^6\) (P4 und P3); \(\dfrac{a^6}{a^7} = a^{-1} = \dfrac{1}{a}\).</p><p class="komm">Bei \((3x^2)^3\) gehört der Exponent auch zur \(3\).</p>', ''),
    ('2d', 2, r'Berechne und normiere: \((4 \cdot 10^6) \cdot (6 \cdot 10^{-10})\).',
     r'<p>\((4 \cdot 6) \cdot 10^{6 + (-10)} = 24 \cdot 10^{-4} = 2.4 \cdot 10^{-3}\).</p><p class="komm">Die Mantisse wird zehnmal kleiner, der Exponent um \(1\) grösser.</p>', ''),
    ('2e', 2, r'Ein Speicher fasst \(2 \cdot 10^{12}\) Byte. Ein Foto braucht \(5 \cdot 10^{6}\) Byte. Wie viele Fotos haben Platz? Gib das Ergebnis in wissenschaftlicher Notation an.',
     r'<p>Wie oft passt ein Foto in den Speicher? Das ist eine Division: \((2 \cdot 10^{12}) : (5 \cdot 10^{6}) = (2 : 5) \cdot 10^{12 - 6} = 0.4 \cdot 10^{6} = 4 \cdot 10^{5}\) Fotos.</p><p class="komm">Die Mantisse \(0.4\) ist kleiner als \(1\): Sie wird zehnmal grösser, der Exponent um \(1\) kleiner.</p>', ''),
    ('2f', 2, r'Warum lässt sich \(4^2 \cdot 5^2\) zu einer Potenz zusammenfassen, \(4^2 \cdot 5^3\) aber nicht?',
     r'<p>Bei \(4^2 \cdot 5^2\) sind die Exponenten gleich: Je ein Faktor \(4\) und ein Faktor \(5\) bilden ein Paar, \((4 \cdot 5)^2 = 20^2 = 400\) (P4). Bei \(4^2 \cdot 5^3\) sind weder die Basen noch die Exponenten gleich — ein Faktor \(5\) bleibt ohne Partner. Der Wert ist \(16 \cdot 125 = 2\,000\).</p>', ''),
])
k2 = kapitel(2, 'potenzgesetze', 'Potenzgesetze', 45,
             r'Du wendest die Potenzgesetze an — auch mit dem Exponenten null und negativen Exponenten — und rechnest damit in wissenschaftlicher Notation.',
             ('g1-4-lp-potenzgesetze', 'Potenzgesetze: der Exponent zählt Faktoren'),
             sim2, ('g1-4-lp-kontrolle-potenzgesetze', 'Kontrollfragen zu den Potenzgesetzen'),
             fest2, [uebung('potenz-exponent', 'Welcher Exponent?'), uebung('wiss-rechnen', 'Rechnen und normieren')],
             auf2, f'<a href="{TA}#potenzgesetze">Themenseite 1.4, Potenzgesetze</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Quadrat mit Seite s (blau) und Quadrat mit der Fläche A (grün gestrichelt)"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s3-s"><span class="var">Seite s</span></label><input type="range" id="s3-s" data-p="s" min="0" max="7" step="0.1" value="1"><span class="sl-val"></span></div>
          <div class="sl-grp akz-blau"><label for="s3-h"><span class="var">Hundertstel</span></label><input type="range" id="s3-h" data-p="h" min="0" max="9" step="1" value="0"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Quadratwurzel</div>
          <p>Die <b>Quadratwurzel</b> aus einer nichtnegativen Zahl \(a\) ist die nichtnegative Zahl, deren Quadrat \(a\) ergibt (Themenseite):</p>
          <p>\[ \sqrt{a} = b \quad \Longleftrightarrow \quad b \geq 0 \text{ und } b^2 = a \qquad (a \geq 0) \]</p>
          <p>Die Zahl unter der Wurzel heisst Radikand. \(\sqrt{a}\) ist die Seite des Quadrats mit der Fläche \(a\).</p>
          <p>\(\sqrt{a}\) ist nie negativ. Die Gleichung \(x^2 = 9\) hat zwei Lösungen, \(3\) und \(-3\); der Wert \(\sqrt{9}\) ist nur \(3\). Darum gilt \(\sqrt{a^2} = |a|\).</p>
          <p>Bei Zahlen zwischen \(0\) und \(1\) ist die Wurzel grösser als die Zahl: \(\sqrt{0.49} = 0.7\).</p>
          <p><b>Einschachteln:</b> Wurzeln aus natürlichen Zahlen, die keine Quadratzahlen sind, sind irrational. Ohne Taschenrechner sucht man die benachbarten Quadratzahlen und verfeinert Stelle für Stelle:</p>
          <p>\[ 5^2 = 25 \lt 30 \lt 36 = 6^2, \qquad 5.4^2 = 29.16 \lt 30 \lt 30.25 = 5.5^2 \]</p>
          <p>Also liegt \(\sqrt{30}\) zwischen \(5.4\) und \(5.5\). Die Themenseite halbiert stattdessen das Intervall; hier wird Stelle für Stelle gesucht, weil so die Dezimalzahl direkt entsteht.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(\sqrt{9} = \pm 3\) schreiben: Die Wurzel ist eine einzige Zahl, die nichtnegative.</p>
          <p>\(\sqrt{(-3)^2} = -3\): Zuerst das Quadrat, \(\sqrt{9} = 3\). Die Wurzel wirft das Vorzeichen weg.</p>
          <p>Halbieren statt Wurzelziehen: \(\sqrt{16} = 4\), nicht \(8\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 14, [
    ('3a', 3, r'Berechne: \(\sqrt{121}\); \(\sqrt{0.36}\); \(\sqrt{\dfrac{25}{64}}\).',
     r'<p>\(11\), denn \(11^2 = 121\); \(0.6\), denn \(0.6^2 = 0.36\); \(\tfrac{5}{8}\), denn \(\left(\tfrac{5}{8}\right)^2 = \tfrac{25}{64}\).</p>', ''),
    ('3b', 2, r'Zwischen welchen aufeinanderfolgenden ganzen Zahlen liegen \(\sqrt{70}\) und \(\sqrt{150}\)?',
     r'<p>\(8^2 = 64 \lt 70 \lt 81 = 9^2\), also \(8 \lt \sqrt{70} \lt 9\). \(12^2 = 144 \lt 150 \lt 169 = 13^2\), also \(12 \lt \sqrt{150} \lt 13\).</p>', ''),
    ('3c', 3, r'Schachtle \(\sqrt{11}\) ein: zuerst zwischen zwei ganzen Zahlen, dann zwischen zwei Zahlen mit einer Stelle nach dem Punkt.',
     r'<p>\(3^2 = 9 \lt 11 \lt 16 = 4^2\), also zwischen \(3\) und \(4\). Dann probieren: \(3.3^2 = 10.89 \lt 11 \lt 11.56 = 3.4^2\). \(\sqrt{11}\) liegt zwischen \(3.3\) und \(3.4\).</p><p class="komm">\(3.3^2\) von Hand: \(33 \cdot 33 = 1089\), zwei Stellen nach dem Punkt.</p>', ''),
    ('3d', 2, r'Berechne \(\sqrt{(-7)^2}\) und \(\left(\sqrt{7}\right)^2\).',
     r'<p>\(\sqrt{(-7)^2} = \sqrt{49} = 7\) — nicht \(-7\), denn \(\sqrt{a^2} = |a|\). \(\left(\sqrt{7}\right)^2 = 7\): Das ist die Definition der Wurzel.</p>', ''),
    ('3e', 2, r'Warum hat die Gleichung \(x^2 = 16\) zwei Lösungen, \(\sqrt{16}\) aber nur einen Wert?',
     r'<p>\(4^2 = 16\) und \((-4)^2 = 16\): Beide Zahlen erfüllen die Gleichung. Die Wurzel ist als die nichtnegative dieser Zahlen festgelegt, also \(\sqrt{16} = 4\). Nur so ist \(\sqrt{16}\) eine eindeutige Zahl.</p>', ''),
    ('3f', 2, r'Ein quadratisches Blech hat die Fläche \(2.25\,\text{m}^2\). Wie lang ist seine Seite?',
     r'<p>\(s = \sqrt{2.25\,\text{m}^2} = 1.5\,\text{m}\), denn \(1.5^2 = 2.25\) (\(15^2 = 225\), zwei Stellen nach dem Punkt).</p>', ''),
])
k3 = kapitel(3, 'quadratwurzeln', 'Quadratwurzeln', 40,
             r'Du erklärst die Quadratwurzel als nichtnegative Zahl, deren Quadrat den Radikanden ergibt, berechnest Wurzeln aus Quadratzahlen und schachtelst andere Wurzeln ohne Taschenrechner ein.',
             ('g1-4-lp-wurzel', 'Quadratwurzel: die Seite zur Fläche'),
             sim3, ('g1-4-lp-kontrolle-wurzel', 'Kontrollfragen zur Quadratwurzel'),
             fest3, [uebung('wurzel-wert', 'Wurzel berechnen'), uebung('einschachteln', 'Zwischen welchen Zahlen?')],
             auf3, f'<a href="{TA}#wurzeln">Themenseite 1.4, Quadratwurzeln</a> (dort die Quadratzahlen bis \\(18^2\\) und das Einschachteln durch Halbieren)', komp='K1')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Quadrat mit der Fläche N, geteilt in k mal k gleiche Teilquadrate"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s4-k"><span class="var">Teilung k</span></label><input type="range" id="s4-k" data-p="k" min="1" max="10" step="1" value="1"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Wurzelgesetze</div>
          <p>Für \(a, b \geq 0\) (beim Quotienten \(b \gt 0\)) gilt (Themenseite):</p>
          <table class="gesetze">
            <tr><td>Produktwurzel</td><td>\(\sqrt{a} \cdot \sqrt{b} = \sqrt{a \cdot b}\)</td></tr>
            <tr><td>Quotientenwurzel</td><td>\(\dfrac{\sqrt{a}}{\sqrt{b}} = \sqrt{\dfrac{a}{b}}\)</td></tr>
            <tr><td>Wurzel quadrieren</td><td>\(\left(\sqrt{a}\right)^2 = a\)</td></tr>
          </table>
          <p>Beide Gesetze gelten in beiden Richtungen. Warum: \(\left(\sqrt{a} \cdot \sqrt{b}\right)^2 = \left(\sqrt{a}\right)^2 \cdot \left(\sqrt{b}\right)^2 = a \cdot b\) (P4), und \(\sqrt{a} \cdot \sqrt{b}\) ist nicht negativ — also ist es die Wurzel aus \(a \cdot b\).</p>
          <p><b>Teilweises Wurzelziehen:</b> die grösste Quadratzahl aus dem Radikanden herausziehen.</p>
          <p>\[ \sqrt{72} = \sqrt{36 \cdot 2} = \sqrt{36} \cdot \sqrt{2} = 6\sqrt{2} \]</p>
          <p><b>Nenner rational machen:</b> mit der Wurzel erweitern.</p>
          <p>\[ \frac{1}{\sqrt{2}} = \frac{1 \cdot \sqrt{2}}{\sqrt{2} \cdot \sqrt{2}} = \frac{\sqrt{2}}{2} \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Es gibt keine Summen-Wurzel: \(\sqrt{a + b} \neq \sqrt{a} + \sqrt{b}\). Probe: \(\sqrt{9 + 16} = \sqrt{25} = 5\), aber \(\sqrt{9} + \sqrt{16} = 3 + 4 = 7\).</p>
          <p>Zu früh aufhören: \(\sqrt{72} = 3\sqrt{8}\) stimmt, aber in \(8\) steckt noch die Quadratzahl \(4\).</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 14, [
    ('4a', 3, r'Berechne mit einem Wurzelgesetz: \(\sqrt{3} \cdot \sqrt{12}\); \(\dfrac{\sqrt{80}}{\sqrt{5}}\); \(\sqrt{49 \cdot 4}\).',
     r'<p>\(\sqrt{36} = 6\); \(\sqrt{16} = 4\); \(\sqrt{49} \cdot \sqrt{4} = 7 \cdot 2 = 14\).</p>', ''),
    ('4b', 3, r'Zieh teilweise die Wurzel: \(\sqrt{28}\); \(\sqrt{63}\); \(\sqrt{180}\).',
     r'<p>\(\sqrt{4 \cdot 7} = 2\sqrt{7}\); \(\sqrt{9 \cdot 7} = 3\sqrt{7}\); \(\sqrt{36 \cdot 5} = 6\sqrt{5}\).</p><p class="komm">Bei \(180\) reicht \(\sqrt{4 \cdot 45} = 2\sqrt{45}\) nicht: In \(45\) steckt noch \(9\).</p>', ''),
    ('4c', 2, r'Mach den Nenner rational: \(\dfrac{10}{\sqrt{5}}\); \(\dfrac{3}{\sqrt{6}}\).',
     r'<p>\(\dfrac{10 \cdot \sqrt{5}}{\sqrt{5} \cdot \sqrt{5}} = \dfrac{10\sqrt{5}}{5} = 2\sqrt{5}\); \(\dfrac{3\sqrt{6}}{6} = \dfrac{\sqrt{6}}{2}\).</p>', ''),
    ('4d', 2, r'Jemand rechnet: «\(\sqrt{36 + 64} = 6 + 8 = 14\)». Was ist falsch? Rechne richtig.',
     r'<p>Für Summen gibt es kein Wurzelgesetz. Zuerst die Summe unter der Wurzel: \(\sqrt{36 + 64} = \sqrt{100} = 10\). Probe: \(14^2 = 196 \neq 100\).</p>', ''),
    ('4e', 2, r'Warum gilt \(\sqrt{a} \cdot \sqrt{b} = \sqrt{a \cdot b}\) für \(a, b \geq 0\)? Begründe mit dem Quadrat.',
     r'<p>\(\left(\sqrt{a} \cdot \sqrt{b}\right)^2 = \left(\sqrt{a}\right)^2 \cdot \left(\sqrt{b}\right)^2 = a \cdot b\) (Potenzgesetz P4). \(\sqrt{a} \cdot \sqrt{b}\) ist nicht negativ, und sein Quadrat ist \(a \cdot b\) — genau das ist die Definition von \(\sqrt{a \cdot b}\).</p>', ''),
    ('4f', 2, r'Ein Rechteck hat die Seiten \(\sqrt{8}\,\text{cm}\) und \(\sqrt{18}\,\text{cm}\). Berechne seine Fläche.',
     r'<p>\(A = \sqrt{8} \cdot \sqrt{18}\,\text{cm}^2 = \sqrt{144}\,\text{cm}^2 = 12\,\text{cm}^2\).</p>', ''),
])
k4 = kapitel(4, 'wurzelgesetze', 'Wurzelgesetze', 45,
             r'Du wendest die Wurzelgesetze für Produkt und Quotient an, ziehst teilweise die Wurzel und machst einen Nenner rational — und begründest, warum es für Summen kein Wurzelgesetz gibt.',
             ('g1-4-lp-wurzelgesetze', 'Wurzelgesetze: Produkt ja, Summe nein'),
             sim4, ('g1-4-lp-kontrolle-wurzelgesetze', 'Kontrollfragen zu den Wurzelgesetzen'),
             fest4, [uebung('teilwurzel', 'Teilweise die Wurzel ziehen'), uebung('wurzel-rechnen', 'Wurzeln multiplizieren und dividieren'), uebung('nenner-rational', 'Nenner rational machen')],
             auf4, f'<a href="{TA}#wurzelgesetze">Themenseite 1.4, Wurzelgesetze</a> (dort auch Wurzeln als Potenzen mit Bruchexponent und der Nenner mit einer Summe)', komp='K1')

# ------------------------------------------------------------------ Kapitel 5
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Hierarchie der Operationen</div>
          <p>Reihenfolge (Themenseite, Merksatz):</p>
          <ol>
            <li>Klammern</li>
            <li>Potenzen und Wurzeln (gleichberechtigt — jeweils im Innersten zuerst)</li>
            <li>Punktrechnungen (Multiplikation, Division)</li>
            <li>Strichrechnungen (Addition, Subtraktion)</li>
          </ol>
          <p>Auf derselben Stufe wird von links nach rechts gerechnet: \(18 : 3 \cdot 2 = 6 \cdot 2 = 12\) und \(3 - 8 + 16 = -5 + 16 = 11\).</p>
          <p>\[ 3 + 2 \cdot \sqrt{16} - (5 - 1)^2 = 3 + 2 \cdot 4 - 4^2 = 3 + 8 - 16 = -5 \]</p>
          <p>Das Wurzelzeichen wirkt wie eine Klammer: Was darunter steht, wird zuerst zusammengerechnet, \(\sqrt{25 - 9} = \sqrt{16} = 4\).</p>
          <p>Ein Exponent gehört nur zu dem, was direkt vor ihm steht: zur Zahl, zur Variablen oder zur Klammer.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(-3^2\) und \((-3)^2\) verwechseln: \(-3^2 = -(3^2) = -9\), die Potenz bindet stärker als das Vorzeichen. \((-3)^2 = 9\), die Klammer gehört zur Basis.</p>
          <p>Die Stufen übergehen und einfach von links nach rechts rechnen: \(2 + 3 \cdot 4^2\) ist \(2 + 3 \cdot 16 = 50\), nicht \(5 \cdot 16\) und nicht \(14^2\).</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 14, [
    ('5a', 4, r'Dieselben Zahlen, vier Terme. Berechne: \(4 + 2 \cdot 5^2\); \((4 + 2) \cdot 5^2\); \((4 + 2 \cdot 5)^2\); \(4 + (2 \cdot 5)^2\).',
     r'<p>\(4 + 2 \cdot 25 = 4 + 50 = 54\); \(6 \cdot 25 = 150\); \((4 + 10)^2 = 14^2 = 196\); \(4 + 10^2 = 4 + 100 = 104\).</p><p class="komm">Die Klammern entscheiden, wozu der Exponent gehört.</p>', ''),
    ('5b', 2, r'Berechne \(\sqrt{100 - 36} - 2^3\).',
     r'<p>\(\sqrt{64} - 8 = 8 - 8 = 0\). Zuerst die Differenz unter der Wurzel.</p>', ''),
    ('5c', 2, r'Berechne \(-4^2 + (-1)^3 \cdot 5\).',
     r'<p>\(-16 + (-1) \cdot 5 = -16 - 5 = -21\).</p><p class="komm">\(-4^2 = -(4^2) = -16\); \((-1)^3 = -1\).</p>', ''),
    ('5d', 2, r'Setz in \(3 + 5^2 \cdot 2\) ein Klammerpaar so, dass der Wert (a) \(128\), (b) \(56\) ist.',
     r'<p>Ohne Klammern: \(3 + 25 \cdot 2 = 53\). (a) \((3 + 5)^2 \cdot 2 = 64 \cdot 2 = 128\). (b) \((3 + 5^2) \cdot 2 = 28 \cdot 2 = 56\).</p>', ''),
    ('5e', 2, r'Warum ist \(-5^2\) nicht dasselbe wie \((-5)^2\)?',
     r'<p>Ohne Klammer gehört der Exponent nur zur \(5\): \(-5^2 = -(5 \cdot 5) = -25\). Mit Klammer ist \(-5\) die Basis: \((-5) \cdot (-5) = 25\). Die Potenz steht in der Hierarchie über dem Vorzeichen.</p>', ''),
    ('5f', 2, r'Berechne \(8 \cdot \sqrt{25 + 144} : (6 - 4)^2\).',
     r'<p>Klammer und Radikand: \(8 \cdot \sqrt{169} : 2^2\). Wurzel und Potenz: \(8 \cdot 13 : 4\). Punktrechnungen von links nach rechts: \(104 : 4 = 26\).</p>', ''),
])
k5 = kapitel(5, 'hierarchie', 'Hierarchie der Operationen', 40,
             r'Du erkennst in Termen mit Potenzen, Wurzeln und Klammern, was zuerst gerechnet wird, und wertest sie in der richtigen Reihenfolge aus.',
             ('g1-4-lp-hierarchie', 'Hierarchie: was zuerst gerechnet wird'),
             umformer(5, 'Umformer: Terme Schritt für Schritt in der richtigen Reihenfolge ausrechnen'),
             ('g1-4-lp-kontrolle-hierarchie', 'Kontrollfragen zur Hierarchie'),
             fest5, [uebung('hierarchie-wert', 'Term ausrechnen'), uebung('minus-quadrat', 'Minus und Potenz')],
             auf5, f'<a href="{TA}#hierarchie">Themenseite 1.4, Hierarchie</a> und <a href="../grundlagen/g1-1-grundlagen.html#hierarchie">Themenseite 1.1, Hierarchie der Operationen</a>', komp='K2')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 1.1 · 1.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Eine Potenz als kurze Schreibweise für ein Produkt, die Quadratzahlen, mal und durch \\(10\\), \\(100\\), \\(1000\\), Punkt vor Strich und Bruchrechnen. Wenn das wackelt: <a href="../grundlagen/g1-1-grundlagen.html#hierarchie">Teilgebiet 1.1, Hierarchie der Operationen</a> und <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet 1.2, Zahlen und Grundoperationen</a>.</p>
''' + test('t0', 'Vortest', 12, [
    ('0a', 2, r'Schreib als Potenz und berechne: \(2 \cdot 2 \cdot 2 \cdot 2 \cdot 2\); \(10 \cdot 10 \cdot 10\).',
     r'<p>\(2^5 = 32\); \(10^3 = 1000\).</p><p class="komm">Der Exponent zählt die Faktoren — die Grundlage von Kapitel 1 und 2.</p>', ''),
    ('0b', 3, r'Berechne \(7^2\), \(12^2\) und \(15^2\). Welche positive Zahl hat das Quadrat \(81\), welche \(169\)?',
     r'<p>\(49\), \(144\), \(225\); \(9\) und \(13\).</p><p class="komm">Die Quadratzahlen braucht Kapitel 3.</p>', ''),
    ('0c', 2, r'Berechne: \(0.37 \cdot 100\); \(5.2 : 1000\).',
     r'<p>\(37\); \(0.0052\).</p><p class="komm">Der Punkt wandert — das ist Kapitel 1.</p>', ''),
    ('0d', 3, r'Berechne: \(3 + 4 \cdot 5\); \((3 + 4) \cdot 5\); \(20 - 12 : 4\).',
     r'<p>\(23\); \(35\); \(17\).</p><p class="komm">Klammer, dann Punkt vor Strich — Kapitel 5 baut darauf auf.</p>', ''),
    ('0e', 2, r'Kürze \(\dfrac{18}{24}\) und berechne \(\dfrac{2}{3} \cdot \dfrac{3}{4}\).',
     r'<p>\(\tfrac{3}{4}\); \(\tfrac{6}{12} = \tfrac{1}{2}\).</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 8 von 12 Punkten: zuerst die verlinkten Teilgebiete, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/zehnerpotenzen-quadratwurzeln/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 1.4 · Kapitel 1–5</span><span class="zeit">≈ 25 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg, ohne Taschenrechner.<br>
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
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 1 und 2; G4 → 3; G5 → 4; G6 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g1-4">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/zehnerpotenzen-quadratwurzeln.html">Lernpfad 1.4 Zehnerpotenzen und Quadratwurzeln</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Zehnerpotenzen und Quadratwurzeln, Version 1.1 (24.12.2026, nach der unabhängigen Prüfung). Gebaut aus
     scripts/lp/zehnerpotenzen-quadratwurzeln/seite.py — Änderungen dort, nicht in dieser Datei.
     Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm Lineare Gleichungen. Löst das ältere, ausgeblendete
     Leitprogramm «Potenzen» (leitprogramme/potenzen.html, klassisches Format) ab; dieses bleibt unverändert.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 1.4 «Zehnerpotenzen und Quadratwurzeln» — Kompetenzen wörtlich wie in der
     RLP-Box der Themenseite grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html:
       K1  «die Wurzel- und Potenzgesetze verstehen und anwenden (auch ohne Hilfsmittel)»
       K2  «die Hierarchie der Operationen erkennen und anwenden»
     Kompetenzdeckung ehrlich: Der RLP nennt zwei Kompetenzen; K1 trägt vier Kapitel. Zehnerpotenzen und
     wissenschaftliche Notation (Kapitel 1) stehen im Titel des Teilgebiets und sind die Potenzgesetze mit Basis 10;
     Quadratwurzel und Einschachteln (Kapitel 3) sind das «verstehen» vor den Wurzelgesetzen (Kapitel 4).

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Potenzen: Zehnerpotenzen, wiss. Notation | ja   | 1 | 1a–1f | G1, G3
       K1 Potenzgesetze P1–P7, Rechnen in wiss. Notation (auch als Sachaufgabe: 2e) | ja | 2 | 2a–2f | G2, G3
       K1 Wurzeln: Definition, √(a²) = |a|, einschachteln | ja | 3 | 3a–3f | G4
       K1 Wurzelgesetze, teilweise ziehen, Nenner rational | ja | 4 | 4a–4f | G5
       K2 Hierarchie der Operationen                 | nein | 5 | 5a–5f | G6
     Der Gesamttest wird ganz ohne Taschenrechner gelöst: K1 trägt den Vermerk «auch ohne Hilfsmittel»; K2 trägt ihn
     nicht, die Terme in Teil C sind aber so klein, dass der Rechner nichts bringt, und geübt wurde ohne (Umformer).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 1.1, 1.2 | — | — | — | — | 10
       1 | Zehnerpotenzen deuten, wiss. Notation schreiben und lesen | K1 | g1-4-lp-zehnerpotenzen, -kontrolle-zehnerpotenzen | Stellentafel, 6 Aufgaben | 46 000 = 4.6 · 10⁴, 0.0023 = 2.3 · 10⁻³ (Tabelle der Themenseite) | 10⁻³ negativ, Nullen statt Stellen | 40
       2 | Potenzgesetze anwenden, in wiss. Notation rechnen | K1 | g1-4-lp-potenzgesetze, -kontrolle-potenzgesetze | Faktor-Kacheln, 7 Aufgaben | 2³ · 2⁴ = 2⁷ (P1), (2.4 · 10³) · (8 · 10⁹) (Beispiel der Themenseite) | verschiedene Basen, Exponenten multipliziert | 45
       3 | Quadratwurzel erklären, berechnen, einschachteln | K1 | g1-4-lp-wurzel, -kontrolle-wurzel | Quadrat einschachteln, 7 Aufgaben | √30 (Animation der Themenseite), √9 und x² = 9 | √9 = ±3, √((−3)²) = −3 | 40
       4 | Wurzelgesetze, teilweise ziehen, Nenner rational | K1 | g1-4-lp-wurzelgesetze, -kontrolle-wurzelgesetze | Quadrat zerlegen, 7 Aufgaben | √72 = 6√2, 1/√2 = √2/2, √(9 + 16) (Themenseite) | Summen-Wurzel, zu früh aufhören | 45
       5 | Reihenfolge erkennen und anwenden | K2 | g1-4-lp-hierarchie, -kontrolle-hierarchie | Umformer «Was zuerst?», 6 Aufgaben | 3 + 2 · √16 − (5 − 1)² = −5 (Themenseite) | −3² und (−3)² | 40
       Gesamttest | 25
     Zeiten: 10 + 40 + 45 + 40 + 45 + 40 + 25 = 245 min (≈ 5½ Lektionen à 45 min). Clips: 10 eigene.
     Punkte: Vortest 12, Kapitel 14 · 15 · 14 · 14 · 14, Gesamttest 25 (A 12, B 9, C 4).

     Kern: alles oben. Vertiefung: keine.
     Bewusst weggelassen (→ Themenseite 1.4): Engineering-Notation und SI-Vorsätze (Abschnitt «Wissenschaftliche
     Notation», dazu der Zehnerpotenztrainer); n-te Wurzeln und Potenzen mit Bruchexponent (W0, W3, W7 als Potenz —
     das Teilgebiet heisst «Quadratwurzeln», allgemeine Potenzen folgen im Schwerpunktfach); Nenner mit einer Summe
     aus Wurzeln (dritte binomische Formel); Wurzeln aus Termen mit Variablen (√(x²) = |x| nur als Zahlbeispiel);
     Taschenrechner (die vier Rechner-Clips der Themenseite) — K1 verlangt «auch ohne Hilfsmittel».

     Konventionen wie auf der Themenseite: Dezimalpunkt, Dreiergruppen mit schmalem Abstand (46 000, 0.000 047),
     a · 10^n mit 1 ≤ |a| < 10 und «Mantisse», P1–P7, «Produktwurzel», «Quotientenwurzel», «teilweises Wurzelziehen»,
     «Nenner rational machen», «Radikand», Merksatz der Hierarchie im Wortlaut.
     Bewusst anders als auf der Themenseite: (1) Einschachteln Stelle für Stelle statt durch Halbieren — so entsteht
     die Dezimalzahl direkt, und die Simulation braucht nur einen Regler; beide Verfahren sind im Festhalten genannt.
     (2) Von den zehn Wurzelgesetzen W0–W9 der Themenseite stehen nur Produkt, Quotient und (√a)² = a im Festhalten
     (W1/W4 und W2/W5 sind dieselbe Gleichung in zwei Richtungen).
     Widersprüche in der Themenseite (gemeldet, nicht übernommen): siehe scripts/lp/zehnerpotenzen-quadratwurzeln/README.md.
     Farben: Basis, Mantisse, erste Potenz, Seite blau · Exponent, zweite Potenz, Teilquadrat orange · Ergebnis grün ·
     Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste (Kapitel 1–4) bzw. Umformer (Kapitel 5)
     → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und
     Bewertungspaket nur als PDF aus LaTeX (downloads/leitprogramme/zehnerpotenzen-quadratwurzeln/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Zehnerpotenzen und Quadratwurzeln</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 245 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 1.4</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Zehnerpotenzen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Potenzgesetze</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Quadratwurzeln</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Wurzelgesetze</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Hierarchie</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1–4 ziehst du an den Reglern und löst die Aufgaben der Leiste über dem Bild — sie zeigt ✓, sobald es stimmt. In Kapitel 5 wählst du im Umformer jeden Rechenschritt selbst.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
        <p>Der Taschenrechner bleibt in der Tasche: Der Lehrplan verlangt die Gesetze auch ohne Hilfsmittel.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 1.4 «Zehnerpotenzen und Quadratwurzeln»:</p>
        <ul>
          <li><b>K1</b> die Wurzel- und Potenzgesetze verstehen und anwenden <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 1 bis 4</li>
          <li><b>K2</b> die Hierarchie der Operationen erkennen und anwenden — Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">K1 ist hier in vier Schritte gegliedert: Zehnerpotenzen und wissenschaftliche Notation (Kapitel 1), Potenzgesetze (2), Quadratwurzel (3), Wurzelgesetze (4).</p>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''">Themenseite 1.4</a>: Engineering-Notation und Vorsätze, Wurzeln als Potenzen mit Bruchexponent, der Nenner mit einer Summe aus Wurzeln und die Bedienung des Taschenrechners.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Zehnerpotenzen und Quadratwurzeln · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 45 · K3 40 · K4 45 · K5 40 · Gesamttest 25 = 245 min
assert 10 + 40 + 45 + 40 + 45 + 40 + 25 == 245
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
