"""Baut leitprogramme/arithmetik-grundlagen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/arithmetik-grundlagen/seite.py

Leitprogramm zur Themenseite GF 1.1 (grundlagen/g1-1-grundlagen.html). Liest Kopf (inkl. <style>) und
Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-arithmetik-grundlagen-thema, lp-arithmetik-grundlagen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/arithmetik-grundlagen.html'
NAME = 'Terme lesen: Hierarchie, Struktur, Rechengesetze'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Lineare Gleichungen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-arithmetik-grundlagen-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Lineare Gleichungen', '\n/* ════════ Arithmetik/Algebra'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Lineare Gleichungen —'),
                    alt.find('<script>\n/* Leitprogramm Arithmetik/Algebra: Grundlagen')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Arithmetik/Algebra: Grundlagen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Lineare Gleichungen. Neu: Term als
   antippbare Zeile, Strukturbaum, Termpaare am Zahlenstrahl, Flächenmodell.
   Farben: erster Baustein (linker Term) blau, zweiter Baustein (rechter Term) orange, Ergebnis grün, Fehler rot.
   Die Hauptoperation steht ungefärbt (Tinte) zwischen ihren beiden farbigen Bausteinen. */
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
.sim .pfeil{fill:var(--tinte-2)}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:12px;font-weight:700}
.sim-schalter{display:flex;flex-wrap:wrap;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.sim-formel{line-height:1.6}
.sim .sl-grp:not([class*="akz-"]) input[type=range]{accent-color:var(--tinte-2)}   /* x und a tragen keine Farbe: Blau und Orange gehören den beiden Bausteinen */
.sim .senk{stroke:var(--tinte-2);stroke-width:1;stroke-dasharray:3 3}
.p-loes{fill:var(--gruen)} .p-links{fill:var(--blau)} .p-rechts{fill:var(--orange)}
.nb{white-space:nowrap}
.tx-blau{color:var(--blau)} .tx-orange{color:var(--orange)} .tx-gruen{color:var(--gruen)}
.sim-wahl{font-family:var(--sans);font-size:.88rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.wertetab{border-collapse:collapse;font-family:var(--sans);font-size:.9rem;margin:6px 0}
.wertetab td,.wertetab th{border:1px solid var(--linie);padding:3px 10px;text-align:center}
/* Term als Zeile: Zahlen, Variablen, Operationen (als Knopf, wo sie antippbar sind). */
.term{font-family:var(--serif);font-size:1.2rem;line-height:2;white-space:nowrap}
.term sup{font-size:.72em;line-height:0}
.term .t-v{font-style:italic}
.term .t-z.neu{color:var(--gruen);font-weight:700}
.term .t-haupt{font-weight:800;padding:0 5px;border-bottom:2.5px solid var(--tinte)}
.t-bruch{display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;line-height:1.35;margin:0 3px}
.t-bruch .t-zae,.t-bruch .t-nen{padding:0 4px}
span.t-strich{display:block;align-self:stretch;border-top:1.5px solid currentColor;margin:2px 0}
.t-wurzel{display:inline-flex;align-items:center;vertical-align:middle}
.t-rad{border-top:1.5px solid currentColor;padding:0 4px;line-height:1.5}
button.t-op{font-family:var(--serif);font-size:1em;line-height:1.25;cursor:pointer;min-width:1.7em;padding:1px 6px;margin:0 2px;border-radius:7px;
  border:1.5px solid var(--linie);background:var(--papier-2);color:var(--tinte)}
button.t-op:hover,button.t-op:focus-visible{border-color:var(--tinte)}
button.t-strich{display:block;align-self:stretch;min-width:2.4em;height:15px;margin:3px 0;padding:0;
  background:linear-gradient(var(--tinte),var(--tinte)) center/calc(100% - 8px) 1.5px no-repeat var(--papier-2)}
button.t-hoch{font-size:.95em;min-width:1.5em;padding:0 5px}
button.t-vz{min-width:1.4em}
.tb-verlauf,.tb-term{padding:4px 14px;overflow-x:auto}
.tb-verlauf{border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em}
.tb-verlauf:empty{display:none}
.tb-zeile,.tb-term{display:flex;gap:8px;align-items:center}
.tb-term{min-height:3em;margin-top:6px}
.tb-term:empty{display:none}
.tb-gl{flex:none;width:1em;color:var(--tinte-2);font-family:var(--serif);font-size:1.2rem}
.tb-rueck{font-family:var(--sans);font-size:.9rem;margin-top:10px;border-radius:7px}
.tb-rueck:empty{display:none}
.tb-rueck.richtig{background:var(--gruen-hell);border-left:4px solid var(--gruen-rand);padding:8px 12px}
.tb-rueck.falsch{background:var(--rot-hell);border-left:4px solid var(--rot-rand);padding:8px 12px}
.tb-rueck.hinweis{background:var(--papier-2);padding:8px 12px}
.tb-werkzeug{display:flex;gap:8px;justify-content:flex-end;margin-top:8px}
.tb-werkzeug button{font-family:var(--sans);font-size:.8rem;cursor:pointer;border-radius:999px;padding:4px 12px;border:1px solid var(--linie);background:var(--karte);color:var(--tinte-2)}
.tb-werkzeug button:disabled{opacity:.4;cursor:default}
/* Strukturbaum: Hauptoperation zuoberst; linker Ast blau, rechter orange. */
.sb-baum,.baum-fest{display:flex;justify-content:safe center;overflow-x:auto;padding:8px 2px 4px}
.baum-fest{margin:8px 0}
.sb-knoten{display:flex;flex-direction:column;align-items:center;position:relative;padding:0 5px;flex:none}
.sb-kinder{display:flex;justify-content:center;align-items:flex-start;position:relative;margin-top:12px}
.sb-kinder::before{content:'';position:absolute;top:-12px;left:50%;height:12px;border-left:1.5px solid var(--tinte-2)}
.sb-kinder > .sb-knoten{padding-top:12px}
.sb-kinder > .sb-knoten::before{content:'';position:absolute;top:0;left:0;right:0;border-top:1.5px solid var(--tinte-2)}
.sb-kinder > .sb-knoten:first-child::before{left:50%}
.sb-kinder > .sb-knoten:last-child::before{right:50%}
.sb-kinder > .sb-knoten:only-child::before{display:none}
.sb-kinder > .sb-knoten::after{content:'';position:absolute;top:0;left:50%;height:12px;border-left:1.5px solid var(--tinte-2)}
.sb-kopf,.sb-kasten{display:flex;flex-direction:column;align-items:center;gap:1px;padding:3px 9px;border-radius:9px;border:1.5px solid var(--linie);
  background:var(--karte);color:var(--tinte);font-family:var(--sans)}
.sb-kasten{display:block;border-style:dashed;padding:2px 8px}
.sb-kopf .term,.sb-kasten.term{font-size:1.02rem;line-height:1.7}
.sb-kasten.term{line-height:2}
.sb-kopf .sb-teil{font-size:.92rem;color:var(--tinte-2)}
.sb-op{font-family:var(--serif);font-weight:800;font-size:1.05rem;line-height:1.1}
.sb-name{font-size:.7rem;color:var(--tinte-2);letter-spacing:.02em}
.sb-kopf.f-a,.sb-kasten.f-a{border-color:var(--blau-rand);background:var(--blau-hell)}
.sb-kopf.f-b,.sb-kasten.f-b{border-color:var(--orange-rand);background:var(--orange-hell)}
button.sb-wahl{cursor:pointer}
button.sb-wahl:hover,button.sb-wahl:focus-visible{border-color:var(--tinte)}
/* Termpaare */
.pa-zeile{overflow-x:auto;white-space:nowrap}
.pa-zeile .term{font-size:1.05rem}
.pa-x{font-family:var(--sans);font-size:.86rem;color:var(--tinte-2)}
/* Flächenmodell */
.fl-a{fill:var(--blau-hell)} .fl-b{fill:var(--orange-hell)} .fl-rest{fill:var(--gruen-hell)} .fl-weg{fill:var(--papier-2)}
.fl-gitter{stroke:var(--linie);stroke-width:.6}
.fl-rand{fill:none;stroke:var(--tinte);stroke-width:1.6}
.fl-schnitt{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:4 3}
.fl-text{font-family:var(--sans);font-size:12px;font-weight:600;fill:var(--tinte)}
.fl-text.tx-blau{fill:var(--blau)} .fl-text.tx-orange{fill:var(--orange)}
svg.mini-fl{display:block;width:100%;max-width:230px;margin:8px 0}
.namen-tab{border-collapse:collapse;font-family:var(--sans);font-size:.88rem;margin:8px 0;width:100%}
.namen-tab td,.namen-tab th{border-bottom:1px solid var(--linie);padding:4px 8px 4px 0;text-align:left;vertical-align:baseline}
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 1.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


def baum(term, ohne=False, label='Strukturbaum'):
    return f'\n            <div class="baum-fest" data-term="{term}"{" data-ohne" if ohne else ""} aria-label="{label}"></div>'


TA = '../grundlagen/g1-1-grundlagen.html'

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1" aria-label="Auswerter: die Operation antippen, die als Nächstes dran ist">
        <div class="leiste" aria-live="polite"></div>
        <div class="tb-verlauf" aria-live="polite"></div>
        <div class="tb-term"></div>
        <div class="tb-rueck" aria-live="polite"></div>
        <div class="tb-werkzeug"><button type="button" class="tb-neu">↺ Term von vorn</button></div>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vier Stufen und die Hauptoperation</div>
          <p>Ein <b>Term</b> ist ein Rechenausdruck aus Zahlen, Variablen, Operationszeichen und Klammern. Die Reihenfolge, in der gerechnet wird, ist festgelegt (Themenseite, Hierarchie):</p>
          <ol>
            <li><b>Klammern</b> — von innen nach aussen. Auch ein Bruchstrich und ein Wurzelzeichen klammern.</li>
            <li><b>Potenzen und Wurzeln</b></li>
            <li><b>Punktrechnung</b> — Multiplikation und Division</li>
            <li><b>Strichrechnung</b> — Addition und Subtraktion</li>
          </ol>
          <p>Auf gleicher Stufe von links nach rechts: \(10 - 3 + 2 = 7 + 2 = 9\).</p>
          <p>Die <b>Hauptoperation</b> ist die Operation, die <b>zuletzt</b> ausgeführt wird. Sie gibt dem Term den Namen: Summe, Differenz, Produkt, Quotient oder Potenz.</p>
          <p>\[ 3 \cdot (2 + 2)^2 - 5 = 3 \cdot 4^2 - 5 = 3 \cdot 16 - 5 = 48 - 5 = 43 \]</p>
          <p>Zuletzt wird subtrahiert: Der Term ist eine Differenz.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Von links nach rechts durchrechnen: \(2 + 3 \cdot 4\) ist \(2 + 12 = 14\), nicht \(5 \cdot 4 = 20\). Punkt vor Strich.</p>
          <p>Den Faktor mitpotenzieren: \(2 \cdot 3^2\) ist \(2 \cdot 9 = 18\), nicht \(6^2 = 36\). Potenz vor Punkt.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, r'Berechne ohne Taschenrechner, eine Stufe pro Zeile: (a) \(7 + 3 \cdot 6\) (b) \(20 - 8 : 4 \cdot 2\) (c) \(5 \cdot 2^3 - 4\)',
     r'<p>(a) \(7 + 18 = 25\). (b) \(20 - 2 \cdot 2 = 20 - 4 = 16\). (c) \(5 \cdot 8 - 4 = 40 - 4 = 36\).</p>', ''),
    ('1b', 2, r'Berechne: \((9 - 5)^2 : 8 + 3 \cdot (4 - 1)\)',
     r'<p>\(4^2 : 8 + 3 \cdot 3 = 16 : 8 + 9 = 2 + 9 = 11\).</p>', ''),
    ('1c', 3, r'Gib Hauptoperation und Namen des Terms an: (a) \(6 \cdot x - 5\) (b) \(6 \cdot (x - 5)\) (c) \((x - 5)^2\)',
     r'<p>(a) Zuletzt die Subtraktion: eine Differenz. (b) Zuletzt die Multiplikation: ein Produkt. (c) Zuletzt die Potenz: eine Potenz.</p><p class="komm">Dieselben Zeichen, andere Klammern — andere Hauptoperation.</p>', ''),
    ('1d', 2, r'Jemand rechnet: «\(24 : 4 \cdot 2 = 24 : 8 = 3\)». Was ist falsch? Rechne richtig.',
     r'<p>Division und Multiplikation stehen auf derselben Stufe: von links nach rechts. \(24 : 4 \cdot 2 = 6 \cdot 2 = 12\).</p>', ''),
    ('1e', 2, r'Setz in \(3 + 4 \cdot 5 - 2\) ein Klammerpaar so, dass der Wert (a) \(33\), (b) \(15\) ist. Welche Hauptoperation hat der Term jeweils?',
     r'<p>(a) \((3 + 4) \cdot 5 - 2 = 35 - 2 = 33\), Hauptoperation Subtraktion. (b) \(3 + 4 \cdot (5 - 2) = 3 + 12 = 15\), Hauptoperation Addition.</p><p class="komm">Ohne Klammer: \(3 + 20 - 2 = 21\).</p>', ''),
])
k1 = kapitel(1, 'hierarchie', 'Hierarchie und Hauptoperation', 40,
             r'Du rechnest einen Term in der richtigen Reihenfolge aus — Klammer, Potenz, Punkt, Strich — und bestimmst seine Hauptoperation: die Operation, die zuletzt ausgeführt wird.',
             ('g1-1-lp-einfuehrung-hauptoperation', 'Vier Stufen und die Hauptoperation'),
             sim1, ('g1-1-lp-kontrolle-hauptoperation', 'Kontrollfragen zur Hauptoperation'),
             fest1, [uebung('rechnen', 'Stufe um Stufe rechnen'), uebung('hauptop', 'Hauptoperation bestimmen')],
             auf1, f'<a href="{TA}#hierarchie">Themenseite 1.1, Hierarchie der Operationen</a>', komp='K1', phase2='Tüfteln im Auswerter')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2" aria-label="Strukturbaum: von oben nach unten bauen und Bausteine benennen">
        <div class="leiste" aria-live="polite"></div>
        <div class="sb-baum" aria-live="polite"></div>
        <div class="tb-rueck" aria-live="polite"></div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Strukturbaum und Bausteine</div>
          <p>Der <b>Strukturbaum</b> zeigt den Aufbau eines Terms: zuoberst die Hauptoperation, darunter ihre Bausteine, die selbst wieder Terme sind — bis unten nur noch Zahlen und Variablen stehen. Gerechnet wird von unten nach oben.</p>
          <div class="baum-fest" data-term="3*(x+2)^2-5" aria-label="Strukturbaum von 3 mal Klammer x plus 2 hoch 2 minus 5: zuoberst die Differenz, links das Produkt, rechts die 5"></div>
          <table class="namen-tab">
            <tr><th>Term</th><th>Hauptoperation</th><th>Bausteine</th></tr>
            <tr><td>Summe \(a + b\)</td><td>Addition</td><td>Summand, Summand</td></tr>
            <tr><td>Differenz \(a - b\)</td><td>Subtraktion</td><td>Minuend, Subtrahend</td></tr>
            <tr><td>Produkt \(a \cdot b\)</td><td>Multiplikation</td><td>Faktor, Faktor</td></tr>
            <tr><td>Quotient \(a : b\) oder \(\tfrac{a}{b}\)</td><td>Division</td><td>Dividend, Divisor — beim Bruch Zähler, Nenner</td></tr>
            <tr><td>Potenz \(a^n\)</td><td>Potenz</td><td>Basis, Exponent</td></tr>
          </table>
          <p>Eine Summe kann mehr als zwei Summanden haben, ein Produkt mehr als zwei Faktoren: \(4 \cdot x + 3 \cdot x + 5\) ist eine Summe aus drei Summanden.</p>
          <div class="baum-fest" data-term="4*x+3*x+5" aria-label="Strukturbaum von 4 mal x plus 3 mal x plus 5: zuoberst eine Summe; ihr linker Baustein ist wieder eine Summe aus zwei Produkten, der rechte die 5"></div>
          <p>Im Baum hat jede Operation genau zwei Bausteine: Unter dem obersten Plus hängt links wieder eine Summe. Plus und Plus stehen aber auf derselben Stufe — darum zählt man sie zusammen: drei Summanden \(4 \cdot x\), \(3 \cdot x\) und \(5\). Für Mal und Mal gilt dasselbe.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach dem ersten Zeichen urteilen: \(2 \cdot x + 3 \cdot x\) beginnt mit einem Produkt, ist aber eine Summe — das Plus wird zuletzt ausgeführt.</p>
          <p>Bausteine zerreissen: In \(5 \cdot (x + 3)^2\) ist die ganze Potenz \((x + 3)^2\) ein Faktor, nicht nur die Klammer.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Zeichne den Strukturbaum von \(7 - 3 \cdot x^2\) und benenne die beiden Bausteine der Hauptoperation.',
     r'<p>Zuoberst die Subtraktion: eine Differenz. Minuend \(7\), Subtrahend \(3 \cdot x^2\) — ein Produkt aus dem Faktor \(3\) und der Potenz \(x^2\).</p>' + baum('7-3*x^2'), ''),
    ('2b', 2, r'Der Baum zeigt nur Operationen und Blätter. Welcher Term gehört dazu? Was für ein Term ist es?',
     r'<p>\((x + 1) \cdot 3 - x^2\). Zuoberst steht die Subtraktion: eine Differenz. Die Summe \(x + 1\) braucht die Klammer, weil sie unter dem Produkt hängt.</p>',
     baum('(x+1)*3-x^2', True, 'Strukturbaum ohne Teilterme: zuoberst Differenz; links Produkt aus der Summe von x und 1 und der Zahl 3; rechts Potenz mit Basis x und Exponent 2')),
    ('2c', 3, r'\(5 \cdot (x - 2)^2 + 7\): Nenne (a) die beiden Summanden, (b) die Faktoren des ersten Summanden, (c) Basis und Exponent der Potenz.',
     r'<p>(a) \(5 \cdot (x - 2)^2\) und \(7\). (b) \(5\) und \((x - 2)^2\). (c) Basis \(x - 2\), Exponent \(2\).</p>' + baum('5*(x-2)^2+7'), ''),
    ('2d', 2, r'Warum ist \(2 \cdot x + 3 \cdot x\) eine Summe, obwohl zwei Multiplikationen und nur eine Addition vorkommen?',
     r'<p>Entscheidend ist nicht, was am häufigsten vorkommt, sondern was zuletzt ausgeführt wird. Punkt vor Strich: Zuerst die beiden Produkte, zuletzt die Addition. Die Produkte sind die Summanden.</p>', ''),
    ('2e', 2, r'Schreib als Term und gib die Hauptoperation an: «Das Produkt aus \(4\) und der Summe von \(x\) und \(3\), vermindert um \(5\).»',
     r'<p>\(4 \cdot (x + 3) - 5\). Zuletzt wird \(5\) subtrahiert: Hauptoperation Subtraktion, der Term ist eine Differenz.</p>', ''),
])
k2 = kapitel(2, 'strukturbaum', 'Strukturbaum und Bausteine', 40,
             r'Du zerlegst einen Term von der Hauptoperation aus in seine Bausteine, zeichnest den Strukturbaum und benennst die Bausteine: Summand, Minuend, Subtrahend, Faktor, Zähler, Nenner, Basis, Exponent.',
             ('g1-1-lp-einfuehrung-strukturbaum', 'Ein Term als Baum'),
             sim2, ('g1-1-lp-kontrolle-strukturbaum', 'Kontrollfragen zum Strukturbaum'),
             fest2, [uebung('baustein', 'Wie heisst der Baustein?'), uebung('ebenen', 'Summe oder Produkt?')],
             auf2, f'<a href="{TA}#strukturbaum">Themenseite 1.1, Strukturbäume</a> und <a href="{TA}#definition">Definition</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Termpaar <select class="sim-wahl" aria-label="Termpaar">
          <option value="A" selected>A: −x² und (−x)²</option>
          <option value="B">B: 2 · x² und (2 · x)²</option>
          <option value="C">C: 2 + x · 3 und (2 + x) · 3</option>
          <option value="D">D: (x + 6) / 2 und x + 6 / 2</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 320 96" role="img" aria-label="Zahlenstrahl mit den Werten der beiden Terme: erster Term blau oben, zweiter Term orange unten"></svg>
        <div class="sl-row">
          <div class="sl-grp"><label for="s3-x"><span class="var">x</span></label><input type="range" id="s3-x" data-p="x" min="-4" max="4" step="1" value="3"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Termwert berechnen</div>
          <ol>
            <li><b>Einsetzen:</b> jede Variable durch die Zahl ersetzen, negative Zahlen in Klammern.</li>
            <li><b>Stufe um Stufe</b> rechnen wie in Kapitel 1, eine Zeile pro Schritt.</li>
          </ol>
          <p>\(T(x)\), gelesen «T von x», ist ein Term mit der Variablen \(x\); \(T(-4)\) ist sein Wert für \(x = -4\).</p>
          <p>\(T(x) = 3 \cdot x^2 - 5\) für \(x = -4\):</p>
          <p>\[ T(-4) = 3 \cdot (-4)^2 - 5 = 3 \cdot 16 - 5 = 48 - 5 = 43 \]</p>
          <p>Die Struktur entscheidet über den Wert:</p>
          <ul>
            <li>Für \(x = 3\): \(-x^2 = -(3^2) = -9\), aber \((-x)^2 = (-3)^2 = 9\). Potenz vor Vorzeichen.</li>
            <li>Für \(x = 3\): \(2 \cdot x^2 = 2 \cdot 9 = 18\), aber \((2 \cdot x)^2 = 6^2 = 36\).</li>
            <li>Für \(x = 4\): \(\dfrac{x + 6}{2} = \dfrac{10}{2} = 5\), aber \(x + \dfrac{6}{2} = 4 + 3 = 7\). Der Bruchstrich klammert Zähler und Nenner.</li>
            <li>\(2 + x \cdot 3\) und \((2 + x) \cdot 3\) haben für kein \(x\) denselben Wert: Der Unterschied ist immer \(4\). Warum, zeigt Kapitel 4.</li>
          </ul>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Klammer beim Einsetzen weglassen: Für \(x = -4\) ist \(x^2 = (-4)^2 = 16\). Wer \(-4^2\) schreibt, rechnet \(-16\).</p>
          <p>Minus mal minus übersehen: \(10 - 2 \cdot (-3) = 10 + 6 = 16\), nicht \(4\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Berechne \(T(x) = 2 \cdot x^2 - 3 \cdot x + 1\) für \(x = 3\) und für \(x = -2\).',
     r'<p>\(T(3) = 2 \cdot 9 - 9 + 1 = 18 - 9 + 1 = 10\).</p><p>\(T(-2) = 2 \cdot (-2)^2 - 3 \cdot (-2) + 1 = 2 \cdot 4 + 6 + 1 = 15\).</p>', ''),
    ('3b', 2, r'Berechne: \(-5^2\); \((-5)^2\); \(-2^3\); \((-2)^3\)',
     r'<p>\(-25\); \(25\); \(-8\); \(-8\).</p><p class="komm">Bei ungeradem Exponenten bleibt das Minus auch mit Klammer: \((-2) \cdot (-2) \cdot (-2) = -8\).</p>', ''),
    ('3c', 2, r'Berechne \(\dfrac{x + 9}{x - 1}\) für \(x = 3\) und für \(x = -3\).',
     r'<p>\(x = 3\): \(\dfrac{12}{2} = 6\). \(x = -3\): \(\dfrac{6}{-4} = -1.5\).</p><p class="komm">Zuerst Zähler und Nenner je für sich, dann teilen.</p>', ''),
    ('3d', 3, r'Jemand berechnet \(T(x) = 10 - x^2\) für \(x = -3\): «\(10 - (-3)^2 = 10 + 9 = 19\)». Was ist falsch? Rechne richtig.',
     r'<p>Eingesetzt ist richtig. Dann gilt Potenz vor Strich: \((-3)^2 = 9\), und diese \(9\) wird subtrahiert: \(10 - 9 = 1\). Im Fehler wurde das Minus der Basis zweimal gebraucht — einmal beim Quadrieren, einmal als «minus mal minus».</p>', ''),
    ('3e', 2, r'Warum haben \(2 \cdot x^2\) und \((2 \cdot x)^2\) für jedes \(x \neq 0\) verschiedene Werte?',
     r'<p>In \(2 \cdot x^2\) wird nur \(x\) quadriert, dann verdoppelt. In \((2 \cdot x)^2\) wird das ganze Produkt quadriert: \((2 \cdot x) \cdot (2 \cdot x) = 4 \cdot x^2\), also das Doppelte von \(2 \cdot x^2\). Nur für \(x = 0\) sind beide \(0\).</p>', ''),
])
k3 = kapitel(3, 'termwert', 'Termwert berechnen', 40,
             r'Du setzt eine Zahl in einen Term ein — negative Zahlen in Klammern — und berechnest den Wert Stufe um Stufe. Du erklärst, warum \(-x^2\) und \((-x)^2\) verschiedene Terme sind und warum ein Bruchstrich klammert.',
             ('g1-1-lp-einfuehrung-termwert', 'Einsetzen: Die Struktur entscheidet'),
             sim3, ('g1-1-lp-kontrolle-termwert', 'Kontrollfragen zum Termwert'),
             fest3, [uebung('termwert', 'Termwert berechnen'), uebung('minus-potenz', 'Minus und Potenz')],
             auf3, f'<a href="{TA}#hierarchie">Themenseite 1.1, Hierarchie (Häufige Fehler)</a> und <a href="{TA}#aufgaben">Aufgabe A4</a>', komp='K3')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Bild <select class="sim-wahl" aria-label="Bild">
          <option value="plus" selected>a · (b + c): zwei Flächen zusammen</option>
          <option value="minus">a · (b − c): ein Streifen fällt weg</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 320 186" role="img" aria-label="Rechteck mit der Höhe a, geteilt in zwei Teilflächen mit den Breiten b und c"></svg>
        <div class="sl-row">
          <div class="sl-grp"><label for="s4-a"><span class="var">a</span></label><input type="range" id="s4-a" data-p="a" min="1" max="6" step="1" value="3"><span class="sl-val"></span></div>
          <div class="sl-grp akz-blau"><label for="s4-b"><span class="var">b</span></label><input type="range" id="s4-b" data-p="b" min="1" max="6" step="1" value="4"><span class="sl-val"></span></div>
          <div class="sl-grp akz-orange"><label for="s4-c"><span class="var">c</span></label><input type="range" id="s4-c" data-p="c" min="1" max="6" step="1" value="2"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Rechengesetze</div>
          <p>Zwei Terme sind <b>äquivalent</b>, wenn sie für jede erlaubte Einsetzung denselben Wert haben. Diese Gesetze formen einen Term in einen äquivalenten um:</p>
          <ul>
            <li><b>Kommutativgesetz</b> (vertauschen): \(a + b = b + a\) und \(a \cdot b = b \cdot a\)</li>
            <li><b>Assoziativgesetz</b> (Klammern versetzen): \((a + b) + c = a + (b + c)\) und \((a \cdot b) \cdot c = a \cdot (b \cdot c)\)</li>
            <li><b>Distributivgesetz:</b> \(a \cdot (b + c) = a \cdot b + a \cdot c\) und \(a \cdot (b - c) = a \cdot b - a \cdot c\)</li>
          </ul>
          <p>Kommutativ- und Assoziativgesetz gelten nur für Addition und Multiplikation. Eine Subtraktion schreibst du dafür als Addition der Gegenzahl: \(a - b = a + (-b)\).</p>
          <p>Das Distributivgesetz wechselt die Struktur: links ein Produkt, rechts eine Summe.</p>
          <p>\[ \underbrace{3 \cdot (2x + 5)}_{\text{Produkt}} \;\; \underset{\text{ausklammern}}{\overset{\text{ausmultiplizieren}}{\rightleftarrows}} \;\; \underbrace{6x + 15}_{\text{Summe}} \]</p>
          <p>Ab hier steht \(2x\) für \(2 \cdot x\): Zwischen Zahl und Variable darf der Malpunkt fehlen.</p>
          <p><b>Ausklammern</b> in drei Schritten, am Beispiel \(8x + 20\):</p>
          <ol>
            <li>Den grössten gemeinsamen Faktor suchen: Der grösste gemeinsame Teiler von \(8\) und \(20\) ist \(4\).</li>
            <li>Jedes Glied als Produkt mit diesem Faktor schreiben und ihn vor die Klammer setzen: \(8x + 20 = 4 \cdot 2x + 4 \cdot 5 = 4 \cdot (2x + 5)\).</li>
            <li>Probe durch Ausmultiplizieren: \(4 \cdot 2x + 4 \cdot 5 = 8x + 20\) ✓</li>
          </ol>
          <p>Minus vor der Klammer heisst mal \(-1\): \(7 - (x - 2) = 7 - x + 2 = 9 - x\).</p>
          <p><b>Zusammenfassen:</b> Gleichartige Glieder sammelst du mit dem Distributivgesetz, rückwärts gelesen: \(5x - 3x = (5 - 3) \cdot x = 2x\). Vorher ordnest du mit dem Kommutativgesetz: \(6x + 4 - 2x + 9 = 6x - 2x + 4 + 9 = 4x + 13\).</p>
          <p>Geschickt rechnen mit Kommutativ- und Assoziativgesetz: \(25 \cdot 17 \cdot 4 = 17 \cdot (25 \cdot 4) = 17 \cdot 100 = 1700\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur das erste Glied multiplizieren: \(3 \cdot (2x + 5)\) ist \(6x + 15\), nicht \(6x + 5\).</p>
          <p>Bei der Subtraktion vertauschen: \(a - b\) und \(b - a\) sind Gegenzahlen, \(7 - 2 = 5\), aber \(2 - 7 = -5\).</p>
          <p>Ein Gegenbeispiel genügt, um eine Umformung zu widerlegen: Für \(x = 0\) ist \(3 \cdot (x + 5) = 15\), aber \(3x + 5 = 5\).</p>
          <p>Umgekehrt beweist eine Probe, die stimmt, noch nichts: \(x^2\) und \(2x\) sind für \(x = 2\) beide \(4\), für \(x = 3\) aber \(9\) und \(6\).</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Löse die Klammer auf und fasse zusammen: (a) \(4 \cdot (3x + 2)\) (b) \(-2 \cdot (x - 4)\) (c) \(7 - (x - 2)\)',
     r'<p>(a) \(12x + 8\). (b) \(-2x + 8\). (c) \(7 - x + 2 = 9 - x\).</p>', ''),
    ('4b', 2, r'Klammere den grössten gemeinsamen Faktor aus: (a) \(12x + 18\) (b) \(15x - 10\)',
     r'<p>(a) \(6 \cdot (2x + 3)\). (b) \(5 \cdot (3x - 2)\).</p><p class="komm">Probe durch Ausmultiplizieren. Aus der Summe wird ein Produkt.</p>', ''),
    ('4c', 3, r'Vereinfache \(5 \cdot (x + 2) - 3 \cdot (x - 1)\) und mach die Probe mit \(x = 1\).',
     r'<p>\(5x + 10 - 3x + 3 = 2x + 13\). Probe mit \(x = 1\): \(5 \cdot 3 - 3 \cdot 0 = 15\) und \(2 + 13 = 15\) ✓.</p><p class="komm">\(-3 \cdot (-1) = +3\): Das Minus vor der \(3\) gilt für beide Glieder der Klammer.</p>', ''),
    ('4d', 2, r'Schreib die ganze Fläche des Rechtecks als Produkt und als Summe und berechne sie auf beide Arten.',
     r'<p>Produkt: \(4 \cdot (5 + 2) = 4 \cdot 7 = 28\). Summe: \(4 \cdot 5 + 4 \cdot 2 = 20 + 8 = 28\).</p>',
     '\n            <svg class="mini-fl" data-abc="4,5,2" aria-label="Rechteck mit der Höhe 4, geteilt in eine Teilfläche der Breite 5 und eine der Breite 2"></svg>'),
    ('4e', 3, r'Äquivalent oder nicht? Begründe mit einem Gesetz oder widerlege mit einem Gegenbeispiel: (a) \(2 \cdot (x + 3)\) und \(2x + 3\) (b) \((x + 1)^2\) und \(x^2 + 1\) (c) \(3x + 6\) und \(3 \cdot (x + 2)\)',
     r'<p>(a) Nicht äquivalent: Für \(x = 0\) ist \(2 \cdot 3 = 6\), aber \(0 + 3 = 3\). (b) Nicht äquivalent: Für \(x = 1\) ist \(2^2 = 4\), aber \(1 + 1 = 2\). (c) Äquivalent nach dem Distributivgesetz: \(3 \cdot (x + 2) = 3x + 6\).</p><p class="komm">Das Distributivgesetz verteilt einen Faktor auf eine Summe — keinen Exponenten.</p>', ''),
])
k4 = kapitel(4, 'gesetze', 'Rechengesetze: Struktur umbauen', 45,
             r'Du formst Terme mit dem Kommutativ-, dem Assoziativ- und dem Distributivgesetz um: ausmultiplizieren macht aus einem Produkt eine Summe, ausklammern aus einer Summe ein Produkt. Du prüfst mit Einsetzen, ob zwei Terme äquivalent sein können.',
             ('g1-1-lp-einfuehrung-rechengesetze', 'Distributivgesetz: Produkt wird Summe'),
             sim4, ('g1-1-lp-kontrolle-rechengesetze', 'Kontrollfragen zu den Rechengesetzen'),
             fest4, [uebung('ausmultiplizieren', 'Klammer auflösen'), uebung('ausklammern', 'Ausklammern'), uebung('gesetz', 'Welches Gesetz?')],
             auf4, f'<a href="{TA}#theorie">Themenseite 1.1, Rechengesetze</a>', komp='K4')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · Sekundarstufe I</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Mit negativen Zahlen rechnen, Quadratzahlen kennen, die Namen der vier Grundoperationen und einen Wortlaut als Term schreiben — das bringst du aus der Sekundarstufe I mit. Teilgebiet 1.1 ist das erste des Lehrmittels, es baut auf keinem anderen auf.</p>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Berechne: \(-7 + 4\); \(3 - 8\); \((-3) \cdot (-5)\); \((-12) : 4\)',
     r'<p>\(-3\); \(-5\); \(15\); \(-3\).</p><p class="komm">Negative Zahlen braucht Kapitel 3.</p>', ''),
    ('0b', 2, r'Berechne: \(7^2\); \(12^2\); \(2^3\); \(10^3\); \(\sqrt{81}\)',
     r'<p>\(49\); \(144\); \(8\); \(1000\); \(9\).</p>', ''),
    ('0c', 2, r'Wie heisst das Ergebnis einer Addition, einer Subtraktion, einer Multiplikation und einer Division?',
     r'<p>Summe, Differenz, Produkt, Quotient.</p><p class="komm">Mit diesen Namen arbeiten Kapitel 1 und 2.</p>', ''),
    ('0d', 2, r'Schreib als Term: «das Dreifache von \(x\), vermehrt um \(4\)»; «die Hälfte von \(x\)».',
     r'<p>\(3 \cdot x + 4\); \(x : 2\) oder \(\dfrac{x}{2}\).</p>', ''),
    ('0e', 2, r'Berechne \(4 \cdot 5 + 4 \cdot 2\) und \(4 \cdot 7\). Was fällt auf?',
     r'<p>\(20 + 8 = 28\) und \(28\): gleich viel, denn \(5 + 2 = 7\).</p><p class="komm">Das ist das Distributivgesetz aus Kapitel 4.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: Wiederhole das Rechnen mit negativen Zahlen und die Quadratzahlen bis \\(12^2\\), bevor du mit Kapitel 1 beginnst — zum Beispiel mit dem <a href="../werkzeuge/rechentrainer.html#thema=reihenfolge,vorzeichen">Rechentrainer</a>.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/arithmetik-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 1.1 · Kapitel 1–4</span><span class="zeit">≈ 25 min · 22 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Die Zahlen sind so gewählt, dass du keinen Taschenrechner brauchst.<br>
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
            <tr><td>14 – 18 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>9 – 13 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 8 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 3; G4 → 4</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g1-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/arithmetik-grundlagen.html">Lernpfad 1.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Arithmetik/Algebra: Grundlagen, Version 1.0 (24.12.2026). Gebaut aus
     scripts/lp/arithmetik-grundlagen/seite.py — Änderungen dort, nicht in dieser Datei.
     Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm Lineare Gleichungen.

     RLP-BM 2030, Grundlagenfach, Lerngebiet 1 Arithmetik/Algebra, Teilgebiet 1.1 Grundlagen — die eine Kompetenz
     wörtlich (Math-GL.pdf; gleich in der RLP-Box der Themenseite grundlagen/g1-1-grundlagen.html):
       «Strukturen von algebraischen Ausdrücken erkennen und beim Berechnen sowie Umformen entsprechend
        berücksichtigen»
     Kein Vermerk «auch ohne Hilfsmittel» bei 1.1. Für die Kompetenzmatrix in vier Teile gegliedert:
       K1  Strukturen erkennen: die Hierarchie der Operationen anwenden und die Hauptoperation bestimmen
       K2  Strukturen erkennen: einen Term in Bausteine zerlegen (Strukturbaum) und die Bausteine benennen
       K3  beim Berechnen berücksichtigen: Termwerte Stufe um Stufe berechnen, auch mit negativen Zahlen
       K4  beim Umformen berücksichtigen: Kommutativ-, Assoziativ- und Distributivgesetz anwenden
           (ausmultiplizieren, ausklammern), Äquivalenz mit Einsetzen prüfen

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 | RLP ohne Vermerk; hier ohne TR lösbar | 1 | 1a–1e | G1
       K2 | — (kein Rechnen)                      | 2 | 2a–2e | G2
       K3 | RLP ohne Vermerk; hier ohne TR lösbar | 3 | 3a–3e | G3
       K4 | RLP ohne Vermerk; hier ohne TR lösbar | 4 | 4a–4e | G4
     Der Taschenrechner kommt nirgends vor: Die Zahlen sind klein, bewertet wird der Rechenweg.
     Kompetenzdeckung: «Grundoperationen … unter Einhaltung der Regeln (Vorzeichenregeln, Hierarchie der Operationen)
     durchführen (auch ohne Hilfsmittel)» steht im RLP bei Teilgebiet 1.2. K1 und K3 decken das mit ab, weil die
     Themenseite 1.1 es auch tut; die Kompetenzbox sagt es.

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | Sek I | kein Clip (1.1 ist das erste Teilgebiet) | — | — | — | 10
       1 | Hierarchie, Hauptoperation | K1 | g1-1-lp-einfuehrung-hauptoperation, -kontrolle-hauptoperation | Auswerter, 9 Aufgaben | 2 + 3·4 = 14, 2·3² = 18, 10 − 3 + 2 = 9, 3·(x+2)² − 5 (Themenseite «Hierarchie», mit x = 2) | Punkt vor Strich, Potenz vor Punkt | 40
       2 | Strukturbaum, Bausteine | K2 | g1-1-lp-einfuehrung-strukturbaum, -kontrolle-strukturbaum | Baum bauen und Baustein antippen, 7 Aufgaben | 3·(x+2)² − 5 (Themenseite «Strukturbäume»), 4x + 3x + 5 (Einstieg) | nach dem ersten Zeichen urteilen | 40
       3 | Termwert berechnen | K3 | g1-1-lp-einfuehrung-termwert, -kontrolle-termwert | Termpaare am Zahlenstrahl, 7 Aufgaben | −x² und (−x)² mit x = 3 (Themenseite «Häufige Fehler») | Klammer beim Einsetzen, minus mal minus | 40
       4 | Rechengesetze | K4 | g1-1-lp-einfuehrung-rechengesetze, -kontrolle-rechengesetze | Flächenmodell, 6 Aufgaben | a·(b+c) mit a = 3, b = 4, c = 2 (Themenseite «Flächenmodell») | nur erstes Glied, a − b vertauschen | 45
       Gesamttest | 25
     Zeiten: 10 + 40 + 40 + 40 + 45 + 25 = 200 min (≈ 4½ Lektionen à 45 min). Clips: 8 eigene.
     Punkte: Vortest 10, Kapitel 12 · 12 · 12 · 13, Gesamttest 22 (G1 5, G2 5, G3 6, G4 6).

     Kern: K1–K4. Keine Vertiefung.
     Bewusst weggelassen: zwei Klammern (a+b)·(c+d) und binomische Formeln (Themenseite «Flächenmodell» zweite
     Stufe, A7; → 1.3 Algebraische Terme); Faktorisieren über das Ausklammern einer Zahl hinaus (→ 1.3);
     Potenz- und Wurzelgesetze (→ 1.4); Zahlenmengen (→ 1.2); Wurzeln in Strukturbäumen (die Wurzel kommt nur im
     Auswerter als «klammert wie der Bruchstrich» vor); Sachaufgabe Brett (Themenseite A6, Modellieren → 2.M).

     Konventionen wie auf der Themenseite: Hauptoperation = zuletzt ausgeführte Operation; vier Stufen Klammern,
     Potenzen/Wurzeln, Punkt, Strich; Namen Summand, Minuend/Subtrahend, Faktor, Dividend/Divisor bzw.
     Zähler/Nenner, Basis/Exponent; Dezimalpunkt; Malpunkt ausgeschrieben, wo die Struktur das Thema ist.
     Widerspruch auf der Themenseite, hier so entschieden: −x² heisst dort in der Tabelle «Negation einer Potenz»,
     in der Lösung von A1 «Multiplikation mit −1». Hier: «Vorzeichen» bzw. «Gegenzahl», als Regel «Potenz vor
     Vorzeichen»; in Übungen zur Hauptoperation kommt kein Term mit führendem Minus vor.
     Bewusst anders als auf der Themenseite: Dort färben die Animationen die Hauptoperation blau, das Flächenmodell
     aber b blau und c orange. Hier trägt eine Farbe überall eine Bedeutung — erster Baustein (linker Term) blau,
     zweiter Baustein (rechter Term) orange, Ergebnis grün, Fehler rot —, und die Hauptoperation steht ungefärbt
     (Tinte, unterstrichen) zwischen ihren Bausteinen.

     Muster je Kapitel: ① Einführungsclip → ② Tüfteln mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten
     → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/arithmetik-grundlagen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Terme lesen: Hierarchie, Struktur, Rechengesetze</h1>
      <p class="unter">Zuschauen, antippen, kontrollieren, üben. Vier Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 200 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 1.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Hauptoperation</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Strukturbaum</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Termwert</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Rechengesetze</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 und 2 tippst du im Term die Operation an, die dran ist. In Kapitel 3 und 4 ziehst du am Regler. Die Leiste stellt die Aufgaben und zeigt ✓, wenn eine gelöst ist.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 1.1:</p>
        <p>Strukturen von algebraischen Ausdrücken erkennen und beim Berechnen sowie Umformen entsprechend berücksichtigen</p>
        <p class="rlp-quelle">Hier in vier Teile gegliedert:</p>
        <ul>
          <li><b>K1</b> die Hierarchie der Operationen anwenden und die Hauptoperation bestimmen — Kapitel 1</li>
          <li><b>K2</b> einen Term in Bausteine zerlegen (Strukturbaum) und die Bausteine benennen — Kapitel 2</li>
          <li><b>K3</b> Termwerte Stufe um Stufe berechnen, auch mit negativen Zahlen — Kapitel 3</li>
          <li><b>K4</b> Terme mit Kommutativ-, Assoziativ- und Distributivgesetz umformen — Kapitel 4</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern später: zwei Klammern miteinander multiplizieren, binomische Formeln und Faktorisieren (Teilgebiet 1.3), Potenz- und Wurzelgesetze (Teilgebiet 1.4), Zahlenmengen (Teilgebiet 1.2).</p>
        <p class="rlp-quelle">Die Hierarchie der Operationen und die Vorzeichenregeln nennt der Rahmenlehrplan bei Teilgebiet 1.2 (dort «auch ohne Hilfsmittel»). Hier sind sie die Grundlage, um die Struktur eines Terms zu erkennen.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Terme lesen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 40 · K3 40 · K4 45 · Gesamttest 25 = 200 min
assert 10 + 40 + 40 + 40 + 45 + 25 == 200
body = oben + k0 + k1 + k2 + k3 + k4 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
