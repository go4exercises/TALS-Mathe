"""Baut leitprogramme/terme-strukturen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/terme-strukturen/seite.py

Leitprogramm zur Themenseite SP 1.1 (schwerpunkt/s1-1-grundlagen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/algebraische-terme.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-terme-strukturen-thema, lp-terme-strukturen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/terme-strukturen.html'
NAME = 'Struktur-Blick auf Terme'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/algebraische-terme.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Algebraische Terme</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-algebraische-terme-', 'lp-terme-strukturen-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Algebraische Terme', '\n/* ════════ Terme und Strukturen'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Algebraische Terme —'),
                    alt.find('<script>\n/* Leitprogramm Struktur-Blick')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Terme und Strukturen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Algebraische Terme.
   Farben: Term/linke Seite/erster Baustein blau, Regel/rechte Seite/zweiter Baustein orange, Ergebnis grün, Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:400px}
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
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.sim-formel{line-height:1.7}
.nb{white-space:nowrap}
/* Übungen: Felder für ganze Terme */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:11em;max-width:100%}
.uebung[data-typ="kuerzen-struktur"] .ue-eingabe input{width:8.5em}
.ue-eingabe input.ue-schmal{width:5.2em}
.ue-aufgabe{line-height:2}
/* Umformer: Verlauf wie im Heft — Term links, die Regel rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;align-items:center;gap:6px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-family:var(--sans);font-size:.82rem}
.uf-probe-zeile{margin:10px 2px 0}
.uf-probe-zeile label{font-family:var(--sans);font-size:.85rem;white-space:nowrap}
.uf-wert{font-family:var(--sans);font-size:.85rem;color:var(--tinte-2);margin:4px 2px 0;min-height:1.4em}
.uf-wert b{color:var(--tinte)}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--sans);font-size:.92rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.uf-feld input{width:11em;max-width:100%;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.uf-feld input.uf-schmal{width:4.2em}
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
.eingabehilfe{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);margin:6px 0 12px}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:2px 0}
.eingabehilfe code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
/* Flächen (Kapitel 3) und Balken (Kapitel 1) */
.fl-a{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.fl-b{fill:var(--orange-hell);stroke:var(--orange);stroke-width:2}
.fl-t{font-family:var(--sans);font-size:14px;font-weight:600}
.fl-ta{fill:var(--blau)} .fl-tb{fill:var(--orange)} .fl-tn{fill:var(--tinte)}
.um-loch{fill:none;stroke:var(--orange);stroke-width:1.5;stroke-dasharray:5 4}
.um-warte{color:var(--tinte-2)}
.um-stand{min-width:9.5em;text-align:left}
.sim-gross > svg{max-width:460px}
.pb-regel{margin:2px 0 8px}
.pb-l{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.pb-r{fill:var(--orange-hell);stroke:var(--orange);stroke-width:2}
.pb-neg{fill:var(--rot-hell);stroke:var(--rot);stroke-width:2}
.pb-t{font-family:var(--sans);font-size:15px;font-weight:600;fill:var(--tinte)}
.pb-gleich{fill:var(--gruen)} .pb-ungleich{fill:var(--rot)}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)}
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
    """Der Umformer trägt seine Aufgaben selbst (Aufgabenleiste); die Knoten stehen in seite.js.
    Unter dem Verlauf die Wertprobe: ein Regler setzt eine Zahl in Ausgangsterm und letzte Zeile ein."""
    return f'''      <figure class="sim umformer" id="sim{nr}" aria-label="{label}">
        <div class="leiste" aria-live="polite"></div>
        <div class="uf-verlauf" aria-live="polite"></div>
        <div class="sl-row uf-probe-zeile"><div class="sl-grp akz-blau"><label for="sim{nr}-x">Wertprobe: <span class="var">x</span> =</label><input type="range" id="sim{nr}-x" min="-6" max="6" step="1" value="4"><span class="sl-val">4</span></div></div>
        <p class="uf-wert" aria-live="polite"></p>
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


EINGABE = ('<p class="eingabehilfe">Terme tippst du so: <code>9x^2 - 12xy + 4y^2</code>; <code>(3x + 2y)(3x - 2y)</code>; '
           '<code>(x + 5)^2</code>. Das Malzeichen darfst du weglassen, Leerschläge sind egal.</p>')
ZAHLEN = '<p class="eingabehilfe">Hier tippst du nur Zahlen. Rechne im Kopf oder auf Papier, ohne Taschenrechner.</p>'


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, hilfe, uebungen, aufgaben, mehr, komp):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 1.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../schwerpunkt/s1-1-grundlagen.html'
LP_AG = 'arithmetik-grundlagen.html'
LP_AT = 'algebraische-terme.html'
LP_ZG = 'zahlen-grundoperationen.html'
LP_ZW = 'zehnerpotenzen-quadratwurzeln.html'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 1.1 · GF 1.2 · GF 1.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Dieses Leitprogramm baut auf dem Grundlagenfach auf: Terme lesen, binomische Formeln mit einer Variablen, Faktorisieren, Bruchrechnen. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('g1-3-binome-erkennen', 'Binome: geschickt ausmultiplizieren — und zurück') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Welcher Rechenschritt wird zuletzt ausgeführt (im Grundlagenfach: die Hauptoperation)? Benenne damit \(4x^2 + 1\) und \((4x + 1)^2\).',
     rf'<p>\(4x^2 + 1\): zuletzt wird addiert, also eine Summe. \((4x + 1)^2\): zuletzt wird quadriert, also eine Potenz.</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_AG}#k1">Terme lesen</a>, Kapitel 1 und 2.</p>', ''),
    ('0b', 2, r'Berechne den Wert von \(2x^2 - x\) für \(x = -3\).',
     rf'<p>\(2 \cdot (-3)^2 - (-3) = 2 \cdot 9 + 3 = 21\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_AG}#k3">Terme lesen</a>, Kapitel 3.</p>', ''),
    ('0c', 2, r'Multipliziere aus: \((x + 5)^2\) und \((2x - 3)(2x + 3)\).',
     rf'<p>\(x^2 + 10x + 25\); \(4x^2 - 9\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_AT}#k2">Algebraische Terme</a>, Kapitel 2.</p>', ''),
    ('0d', 2, r'Faktorisiere: \(6x^2 + 15x\) und \(x^2 - 81\).',
     rf'<p>\(3x(2x + 5)\); \((x + 9)(x - 9)\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_AT}#k3">Algebraische Terme</a>, Kapitel 3.</p>', ''),
    ('0e', 2, r'Rechne ohne Taschenrechner: \(\tfrac{2}{3} + \tfrac{1}{4}\), \(\tfrac{3}{5} : \tfrac{9}{10}\) und \(\sqrt{144}\).',
     rf'<p>\(\tfrac{{8}}{{12}} + \tfrac{{3}}{{12}} = \tfrac{{11}}{{12}}\); \(\tfrac{{3}}{{5}} \cdot \tfrac{{10}}{{9}} = \tfrac{{30}}{{45}} = \tfrac{{2}}{{3}}\); \(\sqrt{{144}} = 12\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_ZG}">Zahlen und Grundoperationen</a>. Quadratwurzeln findest du im Leitprogramm <a href="{LP_ZW}">Zehnerpotenzen und Quadratwurzeln</a>.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme des Grundlagenfachs, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1" aria-label="Regel-Prüfstand: linke und rechte Seite einer Regel mit Zahlen vergleichen">
        <div class="leiste" aria-live="polite"></div>
        <p class="sim-formel pb-regel"></p>
        <svg role="img" aria-label="Zwei Balken: der Wert der linken Seite und der Wert der rechten Seite"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s1-a"><span class="var">a</span></label><input type="range" id="s1-a" data-p="a" min="0" max="10" step="1" value="2"><span class="sl-val" data-v="a">2</span></div>
          <div class="sl-grp akz-orange"><label for="s1-b"><span class="var">b</span></label><input type="range" id="s1-b" data-p="b" min="0" max="10" step="1" value="1"><span class="sl-val" data-v="b">1</span></div>
        </div>
        <figcaption>Die Aufgabe wählt die Regel; sie steht über den Balken. Die Regler setzen Zahlen für \\(a\\) und \\(b\\) ein, die Balken zeigen beide Seiten.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die Struktur entscheidet</div>
          <p><b>Struktur eines Terms:</b> Der Rechenschritt, der beim Einsetzen von Zahlen <b>zuletzt</b> ausgeführt wird, gibt dem Term seinen Namen (im Grundlagenfach: die Hauptoperation). \(3x^2 + 1\) ist eine Summe, \((3x + 1)^2\) eine Potenz, \(\sqrt{x \cdot y}\) eine Wurzel. Neu ist der zweite Blick: Was steht <b>in</b> der Klammer, was <b>unter</b> der Wurzel?</p>
          <p><b>Steht innen ein Produkt oder ein Quotient, verteilen sich Potenz und Wurzel:</b></p>
          <p>\[ (a \cdot b)^2 = a^2 \cdot b^2 \qquad \left(\frac{a}{b}\right)^2 = \frac{a^2}{b^2} \quad (b \neq 0) \]</p>
          <p>\[ \sqrt{a \cdot b} = \sqrt{a} \cdot \sqrt{b} \quad (a, b \geq 0) \]</p>
          <p>\[ \sqrt{\frac{a}{b}} = \frac{\sqrt{a}}{\sqrt{b}} \quad (a \geq 0,\ b \gt 0) \]</p>
          <p>Der Grund: \((a \cdot b)^2 = a \cdot b \cdot a \cdot b\), und Faktoren darf man umordnen. Dasselbe gilt für höhere Potenzen: \((2x)^4 = 2x \cdot 2x \cdot 2x \cdot 2x = 16x^4\). Ein Quotient ist ein Produkt mit dem Kehrwert, darum gilt für ihn dasselbe: \(\left(\tfrac{2x}{3}\right)^2 = \tfrac{4x^2}{9}\).</p>
          <p class="komm">Die Bedingung \(a, b \geq 0\) braucht es: \(\sqrt{(-4) \cdot (-9)} = \sqrt{36} = 6\), aber \(\sqrt{-4}\) gibt es nicht.</p>
          <p><b>Steht innen eine Summe oder eine Differenz, verteilen sie sich nicht.</b> \((a + b)^2\) ist \(a^2 + 2ab + b^2\); für \(\sqrt{a + b}\) gibt es gar keine Umformung.</p>
          <p><b>Gegenbeispiel:</b> Wie im Grundlagenfach gilt: Ein einziges Zahlenpaar, bei dem die beiden Seiten verschieden sind, widerlegt eine Regel. Ein Zahlenpaar, bei dem sie gleich sind, beweist nichts.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das Quadrat über eine Summe verteilen: \((a + b)^2 = a^2 + b^2\). Mit \(a = 2\), \(b = 3\) steht links \(25\), rechts \(13\).</p>
          <p>Die Wurzel über eine Summe verteilen: \(\sqrt{25 + 144}\) ist \(\sqrt{169} = 13\), nicht \(5 + 12 = 17\).</p>
          <p>Nur die Variablen potenzieren: \((6ab)^2\) ist \(36a^2b^2\), nicht \(6a^2b^2\).</p>
          <p>Mit \(0\) oder mit zwei gleichen Zahlen prüfen: Gerade dort stimmen falsche Regeln oft zufällig. \((a - b)^2 = a^2 - b^2\) stimmt für \(a = b\) und für \(b = 0\), sonst nicht.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 4, r'Benenne die Struktur. Schreib dann, wo es erlaubt ist, ohne Klammer oder rechne aus: \((5xy)^2\), \(\sqrt{49 \cdot 81}\), \((x + 5)^2\), \(\left(\dfrac{3a}{4}\right)^2\).',
     r'<p>\((5xy)^2\): Potenz eines Produkts, \(25x^2y^2\). \(\sqrt{49 \cdot 81}\): Wurzel aus einem Produkt, \(7 \cdot 9 = 63\). \((x + 5)^2\): Potenz einer Summe. Sie verteilt sich nicht; die binomische Formel gibt \(x^2 + 10x + 25\). \(\left(\tfrac{3a}{4}\right)^2\): Potenz eines Quotienten, \(\tfrac{9a^2}{16}\).</p>', ''),
    ('1b', 3, r'Jemand behauptet: \(\sqrt{a + b} = \sqrt{a} + \sqrt{b}\). Widerlege die Regel mit \(a = 81\), \(b = 144\). Mit \(b = 0\) stimmen beide Seiten für jedes \(a \geq 0\) überein. Warum rettet das die Regel nicht?',
     r'<p>Links \(\sqrt{81 + 144} = \sqrt{225} = 15\), rechts \(9 + 12 = 21\). Die Seiten sind verschieden: Die Regel ist widerlegt.</p><p>Mit \(b = 0\) steht links \(\sqrt{a}\) und rechts \(\sqrt{a} + 0\). Eine Regel muss aber für <b>alle</b> zugelassenen Zahlen gelten. Treffer zeigen das nicht, ein einziges Gegenbeispiel genügt zum Widerlegen.</p>', ''),
    ('1c', 2, r'Berechne ohne Taschenrechner: \(\sqrt{16 \cdot 25}\) und \(\sqrt{100 - 36}\).',
     r'<p>\(\sqrt{16} \cdot \sqrt{25} = 4 \cdot 5 = 20\). Unter der zweiten Wurzel steht eine Differenz: zuerst subtrahieren, \(\sqrt{64} = 8\).</p><p class="komm">Nicht \(10 - 6 = 4\).</p>', ''),
    ('1d', 2, r'In einem Heft steht: «\((3a)^3 = 3a^3\)». Zeig mit \(a = 2\), dass das nicht stimmt, und schreib die rechte Seite richtig.',
     r'<p>Mit \(a = 2\): links \(6^3 = 216\), rechts \(3 \cdot 8 = 24\). Richtig: \((3a)^3 = 3^3 \cdot a^3 = 27a^3\).</p><p class="komm">Die Klammer enthält ein Produkt. Die Potenz gilt für jeden Faktor.</p>', ''),
    ('1e', 2, r'Erkläre in zwei, drei Sätzen: Warum verteilt sich das Quadrat über ein Produkt, über eine Summe aber nicht?',
     r'<p>\((a \cdot b)^2 = a \cdot b \cdot a \cdot b\). Faktoren darf man umordnen: \(a \cdot a \cdot b \cdot b = a^2 \cdot b^2\).</p><p>\((a + b)^2 = (a + b)(a + b)\). Hier wird jedes Glied mit jedem multipliziert. Neben \(a^2\) und \(b^2\) entstehen die gemischten Produkte \(ab\) und \(ba\), zusammen \(2ab\).</p>', ''),
])
k1 = kapitel(1, 'verteilen', 'Die Struktur entscheidet: Was verteilt sich?', 40,
             r'Du bestimmst die Struktur eines Terms am zuletzt ausgeführten Rechenschritt. Damit entscheidest du, ob sich eine Potenz oder eine Wurzel auf die Teile verteilen lässt, und widerlegst falsche Regeln mit einem Gegenbeispiel.',
             ('s1-1-lp-verteilen', 'Die Struktur entscheidet: Was verteilt sich?'), sim1,
             ('s1-1-lp-kontrolle-verteilen', 'Kontrollfragen: Was verteilt sich?'),
             fest1, EINGABE, [uebung('gegenbeispiel', 'Eine Regel mit Zahlen prüfen'), uebung('wurzel-struktur', 'Wurzel: Produkt oder Summe?'),
                     uebung('potenz-produkt', 'Potenz eines Produkts')],
             auf1, f'<a href="{TS}#definition">Themenseite 1.1, Die Struktur eines Terms</a> und <a href="{TS}#typen">Struktur-Regeln</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Bausteine sehen</div>
          <p>Die drei binomischen Formeln und das Faktorisieren mit einer Variablen kennst du aus dem Grundlagenfach (Leitprogramm <a href="algebraische-terme.html#k2">Algebraische Terme</a>, Kapitel 2 und 3). Neu ist der Blick für die <b>Bausteine</b>: Für \(u\) und \(v\) darf alles stehen, auch ein Produkt mit einer zweiten Variablen wie \(5y\) oder eine ganze Klammer.</p>
          <p>\[ u^2 \pm 2uv + v^2 = (u \pm v)^2 \qquad u^2 - v^2 = (u + v)(u - v) \]</p>
          <p><b>Vom Term zum Produkt in drei Schritten:</b></p>
          <ol>
            <li>Bausteine suchen: die Wurzeln der Quadratglieder.</li>
            <li>Mittelglied prüfen: Ist es das doppelte Produkt der Bausteine?</li>
            <li>Formel wählen: drei Glieder mit passendem Mittelglied sind ein Quadrat; zwei Quadrate mit einem Minus dazwischen passen zur 3. Formel.</li>
          </ol>
          <p>\(9x^2 + 30xy + 25y^2\) hat die Bausteine \(3x\) und \(5y\); das Mittelglied \(2 \cdot 3x \cdot 5y = 30xy\) passt:</p>
          <p>\[ 9x^2 + 30xy + 25y^2 = (3x + 5y)^2 \]</p>
          <p><b>Eine Klammer als Baustein:</b> \((2x + 3)^2 - 16\) ist \(u^2 - 4^2\) mit \(u = 2x + 3\), also \((2x + 3 + 4)(2x + 3 - 4) = (2x + 7)(2x - 1)\). Die Klammer kann vorn stehen, hinten (\(25 - (x + 2)^2\)) oder an beiden Stellen.</p>
          <p class="komm">Wie im Grundlagenfach gilt: zuerst einen gemeinsamen Faktor ausklammern, dann das Muster suchen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das Mittelglied nicht prüfen: \(4x^2 + 6xy + 9y^2\) ist kein Quadrat. Die Bausteine \(2x\) und \(3y\) verlangen \(2 \cdot 2x \cdot 3y = 12xy\).</p>
          <p>Die Glieder statt ihrer Wurzeln nehmen: \(16a^2 - 49b^2\) ist \((4a + 7b)(4a - 7b)\), nicht \((16a + 49b)(16a - 49b)\).</p>
          <p>Steht die Klammer hinten, wird sie zur Minusklammer: \(25 - (x + 2)^2 = (5 + x + 2)(5 - x - 2)\), nicht \((5 + x + 2)(5 - x + 2)\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Faktorisiere vollständig: \(4a^2 - 20ab + 25b^2\), \(36x^2 - 25y^2\) und \(121u^2 - 64v^2\).',
     r'<p>\((2a - 5b)^2\); \((6x + 5y)(6x - 5y)\); \((11u + 8v)(11u - 8v)\).</p>', ''),
    ('2b', 2, r'Multipliziere aus: \((2a - 7b)^2\) und \((5x + y)(5x - y)\).',
     r'<p>\(4a^2 - 28ab + 49b^2\); \(25x^2 - y^2\).</p>', ''),
    ('2c', 2, r'Jemand schreibt: «\(a^2 + 5ab + 25b^2 = (a + 5b)^2\)». Prüfe mit \(a = 2\), \(b = 1\), nenne den Fehler und gib an, wie das Mittelglied heissen müsste.',
     r'<p>Links \(4 + 10 + 25 = 39\), rechts \(7^2 = 49\). Die Bausteine sind \(a\) und \(5b\); ihr doppeltes Produkt ist \(2 \cdot a \cdot 5b = 10ab\), nicht \(5ab\). Richtig wäre \(a^2 + 10ab + 25b^2 = (a + 5b)^2\).</p>', ''),
    ('2d', 2, r'Faktorisiere \((x - 4)^2 - 9y^2\). Lies die Klammer als einen Baustein.',
     r'<p>Bausteine \(x - 4\) und \(3y\): \((x - 4 + 3y)(x - 4 - 3y)\).</p><p class="komm">Probe mit \(x = 6\), \(y = 2\): \(4 - 36 = -32\) und \(8 \cdot (-4) = -32\) ✓.</p>', ''),
    ('2e', 3, r'Faktorisiere \(x^2 + 6xy + 9y^2\). Begründe damit: Dieser Term wird für keine Zahlen \(x\) und \(y\) negativ.',
     r'<p>Bausteine \(x\) und \(3y\), Mittelglied \(2 \cdot x \cdot 3y = 6xy\) ✓: \(x^2 + 6xy + 9y^2 = (x + 3y)^2\).</p><p>Der Term ist das Quadrat der Zahl \(x + 3y\). Ein Quadrat ist nie negativ, also ist auch der Term nie negativ.</p><p class="komm">An der Summenform sieht man das nicht, weil \(6xy\) negativ sein kann. Die Produktform zeigt es sofort.</p>', ''),
])
k2 = kapitel(2, 'bausteine', 'Bausteine sehen: Binome mit zwei Variablen', 45,
             r'Du erkennst in einem Term die Bausteine einer binomischen Formel, auch wenn sie Produkte wie \(5y\) oder Klammern wie \((x + 2)\) sind, und formst damit in beide Richtungen um.',
             ('s1-1-lp-bausteine', 'Bausteine sehen: Binome mit zwei Variablen'),
             umformer(2, 'Umformer: Bausteine erkennen, faktorisieren und ausmultiplizieren'),
             ('s1-1-lp-kontrolle-bausteine', 'Kontrollfragen: Bausteine sehen'),
             fest2, EINGABE, [uebung('baustein-binom', 'Mit Bausteinen faktorisieren'), uebung('mittelglied', 'Das Mittelglied prüfen'),
                     uebung('klammer-baustein', 'Eine Klammer als Baustein')],
             auf2, f'<a href="{TS}#darstellungen">Themenseite 1.1, Die Umform-Werkzeuge und ihre Richtungen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3" aria-label="Flächen-Umbau: Aus einem Quadrat mit quadratischer Lücke wird ein Rechteck">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Quadrat mit der Seite a, oben rechts fehlt ein Quadrat mit der Seite b; der obere Streifen dreht sich und legt sich rechts an"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s3-a"><span class="var">a</span></label><input type="range" id="s3-a" data-p="a" min="8" max="50" step="1" value="12"><span class="sl-val" data-v="a">12</span></div>
          <div class="sl-grp akz-orange"><label for="s3-b"><span class="var">b</span></label><input type="range" id="s3-b" data-p="b" min="1" max="6" step="1" value="3"><span class="sl-val" data-v="b">3</span></div>
        </div>
        <div class="sl-row">
          <div class="sl-grp akz-gruen"><label for="s3-u">umbauen</label><input type="range" id="s3-u" data-p="u" min="0" max="100" step="5" value="0"><span class="sl-val um-stand" data-v="u">Quadrat mit Lücke</span></div>
        </div>
        <figcaption>Aus dem Quadrat \\(a^2\\) fehlt oben rechts das Quadrat \\(b^2\\). Der obere Streifen dreht sich und legt sich rechts an.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Struktur nutzen: geschickt rechnen</div>
          <p><b>Zwei Faktoren, gleich weit von einer runden Zahl \(m\) entfernt:</b></p>
          <p>\[ (m - d)(m + d) = m^2 - d^2 \]</p>
          <p>\[ 17 \cdot 23 = 20^2 - 3^2 = 400 - 9 = 391 \]</p>
          <p><b>Ein Quadrat nahe bei einer runden Zahl:</b></p>
          <p>\[ 61^2 = (60 + 1)^2 = 3600 + 120 + 1 = 3721 \]</p>
          <p>\[ 79^2 = (80 - 1)^2 = 6400 - 160 + 1 = 6241 \]</p>
          <p><b>Eine Differenz zweier Quadrate:</b> zuerst Summe und Differenz bilden.</p>
          <p>\[ 75^2 - 25^2 = (75 + 25)(75 - 25) = 100 \cdot 50 = 5000 \]</p>
          <p><b>Ein gemeinsamer Faktor:</b> \(25 \cdot 16 + 25 \cdot 4 = 25 \cdot (16 + 4) = 25 \cdot 20 = 500\).</p>
          <p><b>Erst umformen, dann einsetzen:</b> \(x^2 + 6x + 9\) für \(x = 97\) ist \((x + 3)^2 = 100^2 = 10\,000\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die falsche Mitte nehmen: \(18 \cdot 24\) hat die Mitte \(21\), nicht \(20\). Richtig: \((21 - 3)(21 + 3) = 441 - 9 = 432\).</p>
          <p>Die Abweichung nicht quadrieren: \(17 \cdot 23\) ist \(400 - 9\), nicht \(400 - 3\).</p>
          <p>Bei \(a^2 - b^2\) die Differenz quadrieren: \(75^2 - 25^2\) ist nicht \(50^2 = 2500\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Rechne geschickt, ohne Taschenrechner: \(94 \cdot 106\), \(71 \cdot 69\) und \(14 \cdot 46 + 14 \cdot 54\).',
     r'<p>\((100 - 6)(100 + 6) = 10\,000 - 36 = 9964\); \((70 + 1)(70 - 1) = 4900 - 1 = 4899\); \(14 \cdot (46 + 54) = 14 \cdot 100 = 1400\).</p>', ''),
    ('3b', 2, r'Berechne mit einer binomischen Formel: \(52^2\) und \(98^2\).',
     r'<p>\((50 + 2)^2 = 2500 + 200 + 4 = 2704\); \((100 - 2)^2 = 10\,000 - 400 + 4 = 9604\).</p>', ''),
    ('3c', 2, r'Berechne \(85^2 - 15^2\). Bestimme dann den Wert von \(x^2 - y^2\) für \(x = 7.5\) und \(y = 2.5\), indem du zuerst faktorisierst.',
     r'<p>\((85 + 15)(85 - 15) = 100 \cdot 70 = 7000\).</p><p>\(x^2 - y^2 = (x + y)(x - y)\); mit den Zahlen: \(10 \cdot 5 = 50\).</p><p class="komm">Probe direkt: \(56.25 - 6.25 = 50\) ✓.</p>', ''),
    ('3d', 2, r'Aus einer quadratischen Platte mit der Seite \(a = 1.2\ \text{m}\) wird ein Quadrat mit der Seite \(b = 0.8\ \text{m}\) herausgeschnitten. Wie gross ist die Fläche des Rests? Rechne über die Produktform.',
     r'<p>\(a^2 - b^2 = (a + b)(a - b) = 2.0\ \text{m} \cdot 0.4\ \text{m} = 0.8\ \text{m}^2\).</p><p class="komm">Direkt: \(1.44\ \text{m}^2 - 0.64\ \text{m}^2 = 0.8\ \text{m}^2\) ✓.</p>', ''),
    ('3e', 3, r'Zeig: Das Produkt der beiden Nachbarn einer Zahl \(n\) ist immer um \(1\) kleiner als \(n^2\). Berechne damit \(29 \cdot 31\) und \(199 \cdot 201\).',
     r'<p>Die Nachbarn sind \(n - 1\) und \(n + 1\). Nach der 3. binomischen Formel ist \((n - 1)(n + 1) = n^2 - 1\). Das gilt für jede Zahl \(n\).</p><p>\(29 \cdot 31 = 30^2 - 1 = 899\); \(199 \cdot 201 = 200^2 - 1 = 39\,999\).</p>', ''),
])
k3 = kapitel(3, 'rechenvorteil', 'Struktur nutzen: geschickt rechnen', 40,
             r'Du nutzt die Struktur von Zahlen und Termen, um ohne Taschenrechner schnell zu rechnen: Produkte als Differenz zweier Quadrate, Quadrate mit einer binomischen Formel, gemeinsame Faktoren, Terme vor dem Einsetzen umformen.',
             ('s1-1-lp-rechenvorteil', 'Struktur nutzen: geschickt rechnen'), sim3,
             ('s1-1-lp-kontrolle-rechenvorteil', 'Kontrollfragen: geschickt rechnen'),
             fest3, ZAHLEN, [uebung('binom3-kopf', 'Produkt um eine runde Mitte'), uebung('quadrat-kopf', 'Quadrat nahe einer runden Zahl'),
                     uebung('diff-quadrate', 'Differenz zweier Quadrate')],
             auf3, f'<a href="{TS}#typen">Themenseite 1.1, Beispiel 2 (Rechenvorteile)</a> und <a href="{TS}#theorie">Strukturgerecht berechnen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Der Struktur-Fahrplan</div>
          <p>Bruchterme kürzen kennst du aus dem Grundlagenfach (Leitprogramm <a href="algebraische-terme.html#k4">Algebraische Terme</a>, Kapitel 4). Neu ist der feste Ablauf davor und danach, und neu sind die Doppelbrüche.</p>
          <ol>
            <li><b>Struktur bestimmen:</b> Was wird zuletzt gerechnet? Was steht im Zähler, was im Nenner?</li>
            <li><b>Werkzeug wählen:</b> Summe im Zähler oder Nenner: faktorisieren. Doppelbruch: Zähler und Nenner je zu einem Bruch machen, dann mit dem Kehrwert multiplizieren.</li>
            <li><b>Umformen.</b></li>
            <li><b>Zahlenprobe:</b> eine Zahl in den Anfang und ins Ergebnis einsetzen. Nicht \(0\) und nicht \(1\), und keine Zahl, bei der ein Nenner null wird.</li>
          </ol>
          <p>\[ \frac{x^2 - 4}{2x - 4} = \frac{(x + 2)(x - 2)}{2(x - 2)} = \frac{x + 2}{2} \quad (x \neq 2) \]</p>
          <p>Probe mit \(x = 4\): \(\tfrac{16 - 4}{8 - 4} = \tfrac{12}{4} = 3\) und \(\tfrac{4 + 2}{2} = 3\) ✓. Wer stattdessen gliedweise kürzt (\(x^2 : 2x\) und \(4 : 4\)), erhält \(\tfrac{x}{2} - 1\); die Probe gibt \(1\) statt \(3\) und deckt den Fehler auf.</p>
          <p><b>Warum nur Faktoren?</b> Kürzen heisst: Zähler und Nenner durch dieselbe Zahl teilen. Bei einem Produkt genügt es, einen Faktor zu teilen: \(\tfrac{3 \cdot (2x + 3)}{3} = \tfrac{3}{3} \cdot (2x + 3)\). Bei einer Summe müsste <b>jeder</b> Summand geteilt werden; einen einzelnen Summanden zu streichen, teilt den Zähler nicht.</p>
          <p><b>Doppelbruch:</b> Der grosse Bruchstrich ist eine Division.</p>
          <p>\[ \frac{\frac{1}{2} + \frac{1}{3}}{\frac{1}{6}} = \frac{\frac{5}{6}}{\frac{1}{6}} = \frac{5}{6} \cdot \frac{6}{1} = 5 \]</p>
          <p class="komm">Zweiter Weg: Zähler und Nenner des grossen Bruchs mit dem Hauptnenner aller kleinen Brüche erweitern, hier mit \(6\): \(\tfrac{3 + 2}{1} = 5\).</p>
          <p>Die Probe kann einen Fehler aufdecken. Beweisen kann sie eine Umformung nicht.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Aus einer Summe kürzen: \(\tfrac{x + 6}{6}\) lässt sich nicht zu \(x\) kürzen. Mit \(x = 6\) hat der Bruch den Wert \(2\), nicht \(6\).</p>
          <p>Der Probe blind trauen: Bei \(\tfrac{x^2 - 9}{x + 3}\) gibt auch das falsche gliedweise Kürzen (\(x^2 : x\) und \(9 : 3\)) zufällig \(x - 3\). Das Ergebnis stimmt, der Weg nicht; beim nächsten Bruch geht er schief.</p>
          <p>Im Doppelbruch nur einen Teil des Zählers teilen: Der grosse Bruchstrich teilt den <b>ganzen</b> Zähler.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 2, r'Kürze vollständig: \(\dfrac{12a + 18b}{6}\) und \(\dfrac{x^2 - 25}{2x + 10}\).',
     r'<p>\(\dfrac{6(2a + 3b)}{6} = 2a + 3b\); \(\dfrac{(x + 5)(x - 5)}{2(x + 5)} = \dfrac{x - 5}{2}\) für \(x \neq -5\).</p>', ''),
    ('4b', 3, r'Berechne die Doppelbrüche: \(\dfrac{\frac{3}{4} + \frac{1}{8}}{\frac{7}{16}}\) und \(\dfrac{\frac{2}{3} - \frac{1}{2}}{\frac{5}{6} - \frac{1}{2}}\).',
     r'<p>Zähler: \(\tfrac{6}{8} + \tfrac{1}{8} = \tfrac{7}{8}\); dann \(\tfrac{7}{8} \cdot \tfrac{16}{7} = 2\).</p><p>Zähler: \(\tfrac{4}{6} - \tfrac{3}{6} = \tfrac{1}{6}\). Nenner: \(\tfrac{5}{6} - \tfrac{3}{6} = \tfrac{2}{6} = \tfrac{1}{3}\). Dann \(\tfrac{1}{6} \cdot \tfrac{3}{1} = \tfrac{1}{2}\).</p>', ''),
    ('4c', 3, r'Jemand kürzt \(c\) aus der Summe: aus \(\dfrac{a + c}{b + c}\) wird \(\dfrac{a}{b}\). Widerlege das mit \(a = 2\), \(b = 3\), \(c = 4\). Erkläre dann in einem Satz, warum man \(c\) in \(\dfrac{a \cdot c}{b \cdot c}\) kürzen darf, hier aber nicht.',
     r'<p>Links \(\tfrac{2 + 4}{3 + 4} = \tfrac{6}{7}\), rechts \(\tfrac{2}{3}\): verschieden, also widerlegt.</p><p>Kürzen heisst: Zähler und Nenner durch dieselbe Zahl teilen. In \(\tfrac{a \cdot c}{b \cdot c}\) ist \(c\) ein Faktor des ganzen Zählers und des ganzen Nenners; beide lassen sich durch \(c\) teilen. In \(\tfrac{a + c}{b + c}\) ist \(c\) ein Summand: Wer ihn streicht, zieht oben und unten \(c\) ab, statt zu teilen.</p>', ''),
    ('4d', 3, r'Geh nach dem Fahrplan vor: Vereinfache \(\dfrac{a^2 - 2ab + b^2}{a^2 - b^2}\) und mach die Probe mit \(a = 5\), \(b = 2\).',
     r'<p>Struktur: Quotient zweier Summen, also zuerst faktorisieren. \(\dfrac{(a - b)^2}{(a + b)(a - b)} = \dfrac{a - b}{a + b}\) für \(a \neq b\) und \(a \neq -b\).</p><p>Probe: \(\tfrac{25 - 20 + 4}{25 - 4} = \tfrac{9}{21} = \tfrac{3}{7}\) und \(\tfrac{5 - 2}{5 + 2} = \tfrac{3}{7}\) ✓.</p>', ''),
    ('4e', 2, r'Vertiefung: Vereinfache \(\dfrac{1 - \frac{1}{x^2}}{1 + \frac{1}{x}}\) für \(x \neq 0\) und \(x \neq -1\).',
     r'<p>Zweiter Weg aus dem Festhalten, mit \(x^2\) erweitern: \(\dfrac{x^2 - 1}{x^2 + x} = \dfrac{(x + 1)(x - 1)}{x(x + 1)} = \dfrac{x - 1}{x}\).</p><p class="komm">Probe mit \(x = 2\): \(\tfrac{3}{4} : \tfrac{3}{2} = \tfrac{1}{2}\) und \(\tfrac{2 - 1}{2} = \tfrac{1}{2}\) ✓.</p>', ''),
])
k4 = kapitel(4, 'fahrplan', 'Der Struktur-Fahrplan: Bruchterme und Doppelbrüche', 45,
             r'Du gehst bei Bruchtermen und Doppelbrüchen nach dem Struktur-Fahrplan vor: Struktur bestimmen, Werkzeug wählen, umformen, mit einer Zahl prüfen. Du kürzt nur Faktoren und begründest, warum.',
             ('s1-1-lp-fahrplan', 'Der Struktur-Fahrplan: Bruchterme und Doppelbrüche'),
             umformer(4, 'Umformer: Bruchterme und Doppelbrüche nach dem Struktur-Fahrplan'),
             ('s1-1-lp-kontrolle-fahrplan', 'Kontrollfragen: der Struktur-Fahrplan'),
             fest4, EINGABE, [uebung('kuerzen-struktur', 'Erst die Struktur, dann kürzen'), uebung('doppelbruch', 'Doppelbruch aus Zahlen')],
             auf4, f'<a href="{TS}#theorie">Themenseite 1.1, Strukturgerecht berechnen und prüfen</a>', komp='K1')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/terme-strukturen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 1.1 · Kapitel 1–4</span><span class="zeit">≈ 30 min · 26 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, ohne Taschenrechner. In Teil C zählt nur, was als Umformung dasteht.<br>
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
            <tr><td>17 – 22 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1, G2 → 1; G3, G4 → 2; G5, G6 → 3; G7, G8 → 4 (fehlt in G7 die Faktorisierung: 2).</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s1-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/terme-strukturen.html">Lernpfad 1.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Struktur-Blick auf Terme, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/terme-strukturen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst, Umformer und Übungen wie im
     Leitprogramm Algebraische Terme (scripts/lp/algebraische-terme/), Bereichsfarbe Violett wie in den Leitprogrammen
     des Schwerpunktfachs (z. B. polynomfunktionen.html).

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.1 «Grundlagen» (Arithmetik und Algebra) — die einzige Kompetenz, wörtlich
     wie in der RLP-Box der Themenseite schwerpunkt/s1-1-grundlagen.html (und im RLP, Math-SP.pdf):
       K1  «Strukturen von algebraischen Ausdrücken erkennen und beim Berechnen sowie Umformen entsprechend
            berücksichtigen»
     Der RLP trägt bei K1 keinen Vermerk «auch ohne Hilfsmittel». Kapitel 3 und der Gesamttest sind trotzdem bewusst
     ohne Taschenrechner gestellt: Der Rechner würde die Kompetenz (Struktur beim Berechnen nutzen) verdecken. Das ist
     ein Entscheid dieses Leitprogramms, keine RLP-Vorgabe; die Seite gibt es auch nicht als solche aus.

     Kompetenzmatrix (Teil von K1 | Kapitel | Kapitelaufgaben | Gesamttest):
       erkennen (Struktur benennen, Gegenbeispiel)         | 1 | 1a–1e | G1, G2
       beim Umformen berücksichtigen (Bausteine, Binome)   | 2 | 2a–2e | G3, G4
       beim Berechnen berücksichtigen (Rechenvorteile)     | 3 | 3a–3e | G5, G6
       beim Umformen und Berechnen (Bruchterme, Doppelbr.) | 4 | 4a–4e | G7, G8

     Abgrenzung zum Grundlagenfach — das Folgende wird hier nicht neu hergeleitet, sondern mit einem Satz und Verweis
     aufgerufen (Vortest, Festhalten Kapitel 2 und 4); feste Beispiele jener Leitprogramme ((3x)², 3(x² − 4), √(9 + 16),
     (x + 3)² − (x − 3)²) kommen hier nicht vor (Prüfung 24.12.2026, Seite M1):
       GF 1.1 (Leitprogramm arithmetik-grundlagen): Hierarchie, Hauptoperation, Strukturbaum, Termwert, Rechengesetze.
       GF 1.3 (Leitprogramm algebraische-terme): Klammern, binomische Formeln mit einer Variablen samt Flächenbild von
       (a + b)², Faktorisieren, Bruchterme kürzen/multiplizieren/addieren, Definitionsmenge.
     Neu gegenüber dem Grundlagenfach: die Frage «verteilt sich die Operation über die Struktur?» (Potenz und Wurzel über
     Produkt/Quotient, nicht über Summe/Differenz) mit Gegenbeispiel und Zufallstreffer; Bausteine, die selbst Produkte
     (3x, 2y) oder Klammern sind, Binome mit zwei Variablen; Rechenvorteile mit Zahlen; Struktur-Fahrplan mit Zahlenprobe;
     Doppelbrüche (im Leitprogramm GF 1.3 ausdrücklich weggelassen).

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | g1-3-binome-erkennen (Themenseite GF 1.3) | — | — | — | 10
       1 | Struktur bestimmen; was verteilt sich? Gegenbeispiel | s1-1-lp-verteilen, -kontrolle-verteilen | Regel-Prüfstand, 6 Aufgaben | (a + b)² gegen a² + b², √(25 + 144) statt √(9 + 16) (Themenseite «Einstieg», «Struktur-Regeln») | Quadrat/Wurzel über Summe verteilen; Treffer als Beweis | 40
       2 | Bausteine erkennen, Binome mit zwei Variablen, Klammer als Baustein | s1-1-lp-bausteine, -kontrolle-bausteine | Umformer, 6 Aufgaben | (2x + 3y)², 9a² − 4b² (eigene; Themenseite A2 nicht wörtlich) | Mittelglied nicht prüfen | 45
       3 | Struktur beim Berechnen nutzen | s1-1-lp-rechenvorteil, -kontrolle-rechenvorteil | Flächen-Umbau, 5 Aufgaben | 17 · 23, 25 · 16 + 25 · 4 (Themenseite Beispiel 2, Mini-Check) | falsche Mitte, Abweichung nicht quadriert | 40
       4 | Struktur-Fahrplan: Bruchterme, Doppelbrüche | s1-1-lp-fahrplan, -kontrolle-fahrplan | Umformer, 5 Aufgaben (die 5. Vertiefung) | (x² − 4)/(2x − 4) (eigenes: gliedweises Kürzen gibt hier ein anderes Ergebnis; (x² − 9)/(x + 3) der Themenseite nur im Warnkasten), (1/2 + 1/3)/(1/6) (Themenseite Beispiel 1 und 3) | aus Summen kürzen | 45
       Gesamttest | 25
     Zeiten: 10 + 40 + 45 + 40 + 45 + 30 = 210 min (≈ 4½ Lektionen à 45 min). Clips: 8 eigene + 1 der Themenseite GF 1.3.
     Punkte: Vortest 10, Kapitel 13 · 12 · 12 · 13, Gesamttest 26 (A 6, B 7, C 6, D 7).

     Kern: Kapitel 1–4 ohne die Vertiefungen. Vertiefung: Doppelbruch mit Variable (Umformer Kapitel 4, Aufgabe 5; 4e),
     nicht im Gesamttest.
     Bewusst weggelassen: Logarithmus-Zeile der Struktur-Regeln (Themenseite «Struktur-Regeln»; Logarithmen sind
     Teilgebiet 1.3 und hier noch nicht eingeführt); Potenzgesetze und rationale Exponenten (Teilgebiet 1.2) — die Potenz
     kommt nur als Quadrat und als (ab)ⁿ mit n = 2, 3 vor; Strukturbaum und Termwert an sich (GF 1.1); Definitionsmenge
     bestimmen (GF 1.3) — ausgeschlossene Stellen werden nur genannt.

     Konventionen wie auf der Themenseite: «Struktur» = zuletzt ausgeführter Rechenschritt, «Struktur-Fahrplan»,
     «Zahlenprobe», «Gegenbeispiel», Dezimalpunkt.
     Bewusst anders als auf der Themenseite: Die Tabelle «Struktur-Regeln» der Themenseite schreibt
     √(a + b) ≠ √a + √b ohne Einschränkung; hier heisst es «verteilt sich nicht» und die Sonderfälle, in denen beide
     Seiten doch gleich sind (a = 0 oder b = 0), sind Thema (Zufallstreffer).
     Farben: Term/linke Seite/erster Baustein blau, Regel/rechte Seite/zweiter Baustein orange, Ergebnis grün, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation oder Umformer mit Aufgabenleiste → ③ Kontrollclip mit Fragen
     → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/terme-strukturen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Struktur-Blick auf Terme</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Vier Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 210 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 1.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Was verteilt sich?</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Bausteine sehen</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Geschickt rechnen</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Struktur-Fahrplan</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 und 3 stellst du Regler, bis die Leiste ✓ zeigt. In Kapitel 2 und 4 wählst du im Umformer jeden Schritt selbst und schreibst die neue Zeile; der Regler darunter setzt eine Zahl ein, und Ausgangsterm und letzte Zeile müssen denselben Wert haben.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.1 (Arithmetik und Algebra: Grundlagen) — die eine Kompetenz des Teilgebiets:</p>
        <ul>
          <li><b>K1</b> Strukturen von algebraischen Ausdrücken erkennen und beim Berechnen sowie Umformen entsprechend berücksichtigen — erkennen: Kapitel 1; umformen: Kapitel 2 und 4; berechnen: Kapitel 3 und 4</li>
        </ul>
        <p class="rlp-quelle">Die Zahlen sind so gewählt, dass du keinen Taschenrechner brauchst: Der Blick für die Struktur ersetzt ihn.</p>
        <p class="rlp-quelle">Vorausgesetzt aus dem Grundlagenfach (siehe Vortest): Terme lesen, binomische Formeln, Faktorisieren, Bruchterme. Nicht hier: Potenzgesetze (Teilgebiet 1.2) und Logarithmen (Teilgebiet 1.3).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Struktur-Blick auf Terme · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 45 · K3 40 · K4 45 · Gesamttest 30 = 210 min
assert 10 + 40 + 45 + 40 + 45 + 30 == 210
body = oben + k0 + k1 + k2 + k3 + k4 + gt + unten
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
