"""Baut leitprogramme/algebraische-terme.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/algebraische-terme/seite.py

Leitprogramm zur Themenseite GF 1.3 (grundlagen/g1-3-algebraische-terme.html). Liest Kopf (inkl. <style>)
und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und
eigenen localStorage-Schlüsseln (lp-algebraische-terme-thema, lp-algebraische-terme-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/algebraische-terme.html'
NAME = 'Algebraische Terme'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-algebraische-terme-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Lineare Gleichungen', '\n/* ════════ Algebraische Terme'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Lineare Gleichungen —'),
                    alt.find('<script>\n/* Leitprogramm Algebraische Terme —')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Algebraische Terme (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Lineare Gleichungen.
   Farben: der Term blau, die Regel (Umformung) orange, Ergebnis grün, Fehler rot.
   Flächenmodell: a blau, b orange, die gemischten Rechtecke a·b grün. */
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
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.sim-formel{line-height:1.7}
.nb{white-space:nowrap}
/* Übungen: Felder für ganze Terme */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:11em;max-width:100%}
.uebung[data-typ="kuerzen"] .ue-eingabe input,.uebung[data-typ="bruch-add"] .ue-eingabe input,.uebung[data-typ="bruch-hn"] .ue-eingabe input{width:8.5em}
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
/* Flächenmodell */
.fl-a{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.fl-b{fill:var(--orange-hell);stroke:var(--orange);stroke-width:2}
.fl-ab{fill:var(--gruen-hell);stroke:var(--gruen);stroke-width:2}
.fl-t{font-family:var(--sans);font-size:12px;font-weight:600}
.fl-ta{fill:var(--blau)} .fl-tb{fill:var(--orange)} .fl-tab{fill:var(--gruen)} .fl-tn{fill:var(--tinte)}
svg.fl-bild{display:block;width:100%;max-width:250px;height:auto;margin:8px 0 6px calc(5.8em + 11px)}
@media(max-width:560px){svg.fl-bild{margin-left:0}}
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


EINGABE = ('<p class="eingabehilfe">Terme tippst du so: <code>3x^2 - 2x + 1</code>; <code>2x(x + 3)(x - 3)</code>; '
           '<code>(x + 5)^2</code>. Das Malzeichen darfst du weglassen, Leerschläge sind egal.</p>')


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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 1.3 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
      {EINGABE}
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


def flaechenbild(xa, xb, ya, yb, texte, label):
    """Rechteck (xa + xb) mal (ya + yb), zerlegt in vier Teile; Masse in Bildeinheiten (px), texte = Beschriftungen
    [oben links, oben rechts, seitlich oben, seitlich unten, vier Flächen (oder None)]."""
    x0, y0 = 34, 26
    t = texte
    teile = [f'<rect x="{x0}" y="{y0}" width="{xa}" height="{ya}" class="fl-a"/>',
             f'<rect x="{x0 + xa}" y="{y0}" width="{xb}" height="{ya}" class="fl-ab"/>',
             f'<rect x="{x0}" y="{y0 + ya}" width="{xa}" height="{yb}" class="fl-ab"/>',
             f'<rect x="{x0 + xa}" y="{y0 + ya}" width="{xb}" height="{yb}" class="fl-b"/>',
             f'<text x="{x0 + xa / 2}" y="{y0 - 8}" text-anchor="middle" class="fl-t fl-tn">{t[0]}</text>',
             f'<text x="{x0 + xa + xb / 2}" y="{y0 - 8}" text-anchor="middle" class="fl-t fl-tn">{t[1]}</text>',
             f'<text x="{x0 - 7}" y="{y0 + ya / 2 + 4}" text-anchor="end" class="fl-t fl-tn">{t[2]}</text>',
             f'<text x="{x0 - 7}" y="{y0 + ya + yb / 2 + 4}" text-anchor="end" class="fl-t fl-tn">{t[3]}</text>']
    mitten = [(x0 + xa / 2, y0 + ya / 2), (x0 + xa + xb / 2, y0 + ya / 2), (x0 + xa / 2, y0 + ya + yb / 2), (x0 + xa + xb / 2, y0 + ya + yb / 2)]
    for (mx_, my_), s in zip(mitten, t[4:]):
        if s:
            teile.append(f'<text x="{mx_}" y="{my_ + 4}" text-anchor="middle" class="fl-t fl-tn">{s}</text>')
    return (f'\n            <svg class="fl-bild" viewBox="0 0 {x0 + xa + xb + 10} {y0 + ya + yb + 10}" role="img" aria-label="{label}">'
            + ''.join(teile) + '</svg>')


TA = '../grundlagen/g1-3-algebraische-terme.html'

# ------------------------------------------------------------------ Kapitel 1
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Zusammenfassen und Klammern auflösen</div>
          <p><b>Termumformen heisst:</b> die Form verändern, ohne den Wert zu verändern. Zwei Terme sind <b>äquivalent</b>, wenn sie für jede Zahl, die man einsetzt, denselben Wert haben. Ein einziges Gegenbeispiel widerlegt die Äquivalenz.</p>
          <p><b>Gleichartige Glieder</b> haben dieselben Variablen mit denselben Exponenten. Nur sie lassen sich zusammenfassen — man rechnet mit den Zahlen vor den Variablen (den Koeffizienten), das Vorzeichen gehört zum Glied:</p>
          <p>\[ 4x^2 + 3x - x^2 + 2x - 5 = 3x^2 + 5x - 5 \]</p>
          <p><b>Klammern auflösen:</b></p>
          <ul>
            <li>Plus vor der Klammer: Klammer weglassen. \(a + (b - c) = a + b - c\)</li>
            <li>Minus vor der Klammer: <b>jedes</b> Vorzeichen in der Klammer kehren. \(a - (b - c) = a - b + c\)</li>
            <li>Faktor vor der Klammer (Distributivgesetz): mit <b>jedem</b> Glied multiplizieren. \(a(b + c) = ab + ac\)</li>
            <li>Verschachtelt: von innen nach aussen.</li>
          </ul>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Ungleichartiges zusammenzählen: \(3x + 2x^2\) ist weder \(5x^2\) noch \(5x^3\) — der Term bleibt so stehen.</p>
          <p>Minusklammer nur halb auflösen: \(5 - (3x - 2)\) ist \(5 - 3x + 2 = 7 - 3x\), nicht \(5 - 3x - 2\).</p>
          <p>Nur das erste Glied multiplizieren: \(2(3x - 4)\) ist \(6x - 8\), nicht \(6x - 4\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 2, r'Vereinfache: \(6x - 5 + 2x + 9\) und \(2x^2 + 7x - 5x^2 - x + 4\).',
     r'<p>\(6x + 2x - 5 + 9 = 8x + 4\); \(2x^2 - 5x^2 + 7x - x + 4 = -3x^2 + 6x + 4\).</p>', ''),
    ('1b', 2, r'Löse die Klammer auf und vereinfache: \(12 - (5x + 4)\) und \(6x - (2x - 7)\).',
     r'<p>\(12 - 5x - 4 = 8 - 5x\); \(6x - 2x + 7 = 4x + 7\).</p><p class="komm">Das Minus kehrt jedes Vorzeichen in der Klammer.</p>', ''),
    ('1c', 2, r'Vereinfache \(4(2x - 1) - 3(x + 2)\).',
     r'<p>\(8x - 4 - 3x - 6 = 5x - 10\).</p>', ''),
    ('1d', 2, r'Jemand rechnet: «\(7 - (2x - 3) = 4 - 2x\)». Mach die Probe mit \(x = 1\), finde den Fehler und rechne richtig.',
     r'<p>Probe: \(7 - (2 \cdot 1 - 3) = 7 - (-1) = 8\), aber \(4 - 2 \cdot 1 = 2\). Die Terme sind nicht äquivalent. Fehler: Das Vorzeichen von \(-3\) wurde nicht gekehrt. Richtig: \(7 - 2x + 3 = 10 - 2x\); Probe: \(10 - 2 = 8\) ✓.</p><p class="komm">Die Probe mit einer Zahl kann einen Fehler aufdecken. Beweisen kann sie die Äquivalenz nicht.</p>', ''),
    ('1e', 2, r'Vereinfache \(3a - [2a - (5 - a)]\). Die eckige Klammer ist die äussere Klammer.',
     r'<p>Von innen nach aussen: \(3a - [2a - 5 + a] = 3a - [3a - 5] = 3a - 3a + 5 = 5\).</p><p class="komm">Der Term hat für jedes \(a\) den Wert \(5\).</p>', ''),
    ('1f', 2, r'Ein Rechteck hat die Seiten \(3x + 2\) und \(x - 1\) (in cm, \(x \gt 1\)). Schreib den Umfang als möglichst einfachen Term und prüfe mit \(x = 2\).',
     r'<p>\(2(3x + 2) + 2(x - 1) = 6x + 4 + 2x - 2 = 8x + 2\). Probe mit \(x = 2\): Seiten \(8\) und \(1\), Umfang \(18\); \(8 \cdot 2 + 2 = 18\) ✓.</p>', ''),
])
k1 = kapitel(1, 'zusammenfassen', 'Zusammenfassen und Klammern auflösen', 40,
             r'Du fasst gleichartige Glieder zusammen und löst Klammern auf — mit Plus, Minus oder einem Faktor davor, auch verschachtelt — und prüfst mit einer Wertprobe, ob zwei Terme äquivalent sein können.',
             ('g1-3-lp-klammern', 'Zusammenfassen und Klammern auflösen'),
             umformer(1, 'Umformer: Terme zusammenfassen und Klammern auflösen'),
             ('g1-3-lp-kontrolle-klammern', 'Kontrollfragen zum Zusammenfassen und zu Klammern'),
             fest1, [uebung('zusammenfassen', 'Gleichartige Glieder zusammenfassen'), uebung('minusklammer', 'Minus vor der Klammer'),
                     uebung('faktor-klammer', 'Faktor vor der Klammer')],
             auf1, f'<a href="{TA}#zusammenfassen">Themenseite 1.3, Zusammenfassen</a> und <a href="{TA}#klammern">Klammern auflösen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ausmultiplizieren und binomische Formeln</div>
          <p><b>Klammer mal Klammer:</b> jedes Glied der ersten mit jedem Glied der zweiten multiplizieren, dann zusammenfassen.</p>
          <p>\[ (a + b)(c + d) = ac + ad + bc + bd \]</p>
          <p><b>Binomische Formeln</b> — drei Abkürzungen dafür:</p>
          <p>\[ (a + b)^2 = a^2 + 2ab + b^2 \qquad (a - b)^2 = a^2 - 2ab + b^2 \qquad (a + b)(a - b) = a^2 - b^2 \]</p>
          <p>\(a\) und \(b\) stehen für beliebige Terme: In \((2x - 5)^2\) ist \(a = 2x\) und \(b = 5\), also \(4x^2 - 20x + 25\).</p>
          <p>Steht ein Minus vor einem Produkt, kommt das ausmultiplizierte Produkt zuerst in eine Klammer: \(-(x - 1)(x + 1) = -(x^2 - 1) = -x^2 + 1\).</p>
          <p>Auch Zahlen lassen sich so zerlegen: \(21^2 = (20 + 1)^2 = 400 + 40 + 1 = 441\) und \(19 \cdot 21 = (20 - 1)(20 + 1) = 400 - 1 = 399\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das doppelte Produkt vergessen: \((a + b)^2\) ist <b>nicht</b> \(a^2 + b^2\). Probe mit \(a = 3\), \(b = 4\): \(49 \neq 25\). Im Quadrat mit der Seite \(a + b\) fehlen sonst die beiden Rechtecke \(a \cdot b\).</p>
          <p>Den Faktor nicht mitquadrieren: \((3x)^2 = 9x^2\), nicht \(3x^2\).</p>
          <p>Bei \((a - b)^2\) ein Minus vor \(b^2\) setzen: \(b^2\) ist immer positiv.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 13, [
    ('2a', 2, r'Multipliziere aus: \((x + 4)(x - 6)\) und \((3x + 2)(x - 5)\).',
     r'<p>\(x^2 - 6x + 4x - 24 = x^2 - 2x - 24\); \(3x^2 - 15x + 2x - 10 = 3x^2 - 13x - 10\).</p>', ''),
    ('2b', 3, r'Multipliziere mit der passenden binomischen Formel aus: \((x - 7)^2\), \((5x + 2)^2\), \((2x + 7)(2x - 7)\).',
     r'<p>\(x^2 - 14x + 49\); \(25x^2 + 20x + 4\); \(4x^2 - 49\).</p>', ''),
    ('2c', 2, r'Jemand rechnet: «\((x + 5)^2 = x^2 + 25\)». Widerlege mit \(x = 1\), rechne richtig und sag am Quadrat mit der Seite \(x + 5\), was in der falschen Rechnung fehlt.',
     r'<p>\(x = 1\): \((1 + 5)^2 = 36\), aber \(1 + 25 = 26\). Richtig: \(x^2 + 2 \cdot x \cdot 5 + 5^2 = x^2 + 10x + 25\); Probe: \(1 + 10 + 25 = 36\) ✓.</p><p class="komm">Das Quadrat mit der Seite \(x + 5\) besteht aus \(x^2\), \(25\) und zwei Rechtecken \(5 \cdot x\). Die falsche Rechnung lässt die beiden Rechtecke weg, zusammen \(10x\).</p>', ''),
    ('2d', 2, r'Rechne im Kopf mit einer binomischen Formel: \(41^2\) und \(39 \cdot 41\).',
     r'<p>\(41^2 = (40 + 1)^2 = 1600 + 80 + 1 = 1681\); \(39 \cdot 41 = (40 - 1)(40 + 1) = 1600 - 1 = 1599\).</p>', ''),
    ('2e', 2, r'Vereinfache \((x + 3)^2 - (x - 3)^2\).',
     r'<p>\(x^2 + 6x + 9 - (x^2 - 6x + 9) = x^2 + 6x + 9 - x^2 + 6x - 9 = 12x\).</p><p class="komm">Das zweite Quadrat zuerst in eine Klammer setzen, dann die Minusklammer auflösen.</p>', ''),
    ('2f', 2, r'Das Rechteck hat die Seiten \(x + 4\) und \(x + 2\). Gib die Flächen der vier Teile an und schreib die ganze Fläche als Summe.',
     r'<p>Die Teile: \(x^2\), \(4x\), \(2x\) und \(8\). Zusammen: \((x + 4)(x + 2) = x^2 + 4x + 2x + 8 = x^2 + 6x + 8\).</p><p class="komm">«Jedes mit jedem» heisst im Bild: Jeder Abschnitt der einen Seite bildet mit jedem Abschnitt der anderen ein Teilrechteck.</p>',
     flaechenbild(96, 64, 96, 32, ['x', '4', 'x', '2', None, None, None, None], 'Rechteck mit den Seiten x plus 4 und x plus 2, in vier Teile zerlegt')),
])
sim2 = '''      <figure class="sim sim-gross" id="sim2f" aria-label="Flächenmodell: Quadrat mit der Seite a plus b">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Quadrat mit der Seite a plus b, zerlegt in a Quadrat, zwei Rechtecke a mal b und b Quadrat"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s2-a"><span class="var">a</span></label><input type="range" id="s2-a" data-p="a" min="1" max="6" step="1" value="3"><span class="sl-val" data-v="a">3</span></div>
          <div class="sl-grp akz-orange"><label for="s2-b"><span class="var">b</span></label><input type="range" id="s2-b" data-p="b" min="1" max="6" step="1" value="2"><span class="sl-val" data-v="b">2</span></div>
        </div>
        <figcaption>Das Quadrat mit der Seite \\(a + b\\) besteht aus vier Teilen: \\(a^2\\), zweimal \\(a \\cdot b\\) und \\(b^2\\).</figcaption>
      </figure>
''' + umformer(2, 'Umformer: Klammern ausmultiplizieren, binomische Formeln anwenden')
k2 = kapitel(2, 'ausmultiplizieren', 'Ausmultiplizieren und binomische Formeln', 45,
             r'Du multiplizierst zwei Klammern aus («jedes mit jedem»), erkennst, wann eine binomische Formel passt, und erklärst am Flächenbild, warum \((a + b)^2\) nicht \(a^2 + b^2\) ist.',
             ('g1-3-lp-binome', 'Klammer mal Klammer und binomische Formeln'),
             sim2,
             ('g1-3-lp-kontrolle-binome', 'Kontrollfragen zum Ausmultiplizieren'),
             fest2, [uebung('ausmultiplizieren', 'Klammer mal Klammer'), uebung('binom', 'Binomische Formeln')],
             auf2, f'<a href="{TA}#klammern">Themenseite 1.3, Klammern auflösen</a> und <a href="{TA}#binomi">Binomische Formeln</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Faktorisieren: aus der Summe ein Produkt</div>
          <p>Faktorisieren ist Ausmultiplizieren rückwärts. Die Kontrolle ist darum immer: wieder ausmultiplizieren.</p>
          <p><b>Reihenfolge</b> (Themenseite, Faktorisieren):</p>
          <ol>
            <li><b>Gemeinsamer Faktor?</b> Den grössten ausklammern: \(6x^2 + 9x = 3x(2x + 3)\).</li>
            <li><b>Zwei Glieder,</b> Differenz zweier Quadrate: \(a^2 - b^2 = (a + b)(a - b)\).</li>
            <li><b>Drei Glieder:</b> Passt eine binomische Formel, \(a^2 \pm 2ab + b^2 = (a \pm b)^2\)? Sonst der <b>Zweiklammersatz</b>: \(x^2 + px + q = (x + r)(x + s)\) mit \(r + s = p\) und \(r \cdot s = q\).</li>
            <li>Jeden Faktor nochmals anschauen: <b>vollständig</b> faktorisiert ist der Term erst, wenn keiner mehr zerfällt.</li>
          </ol>
          <p>\[ 2x^3 - 18x = 2x(x^2 - 9) = 2x(x + 3)(x - 3) \]</p>
          <p>Vorzeichen beim Zweiklammersatz: Ist \(q\) positiv, haben \(r\) und \(s\) dasselbe Vorzeichen wie \(p\). Ist \(q\) negativ, haben sie verschiedene Vorzeichen, und die Zahl mit dem grösseren Betrag hat das Vorzeichen von \(p\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Eine Summe von Quadraten zerlegen wollen: \(x^2 + 9\) ist nicht \((x + 3)^2\) und lässt sich nicht in Faktoren mit reellen Zahlen zerlegen.</p>
          <p>Zu früh aufhören: \(3(x^2 - 4)\) ist noch nicht fertig, \(x^2 - 4 = (x + 2)(x - 2)\).</p>
          <p>Beim Ausklammern ein Glied nicht teilen: \(6x^2 + 9x\) ist \(3x(2x + 3)\), nicht \(3x(2x + 9)\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 14, [
    ('3a', 2, r'Klammere den grössten gemeinsamen Faktor aus: \(8x^2 + 12x\) und \(10x^3 - 15x^2\).',
     r'<p>\(4x(2x + 3)\); \(5x^2(2x - 3)\).</p>', ''),
    ('3b', 3, r'Faktorisiere mit einer binomischen Formel: \(x^2 - 36\), \(4x^2 - 25\), \(x^2 - 12x + 36\).',
     r'<p>\((x + 6)(x - 6)\); \((2x + 5)(2x - 5)\); \((x - 6)^2\).</p>', ''),
    ('3c', 3, r'Faktorisiere mit dem Zweiklammersatz: \(x^2 + 9x + 20\), \(x^2 - 3x - 10\), \(x^2 - 8x + 15\).',
     r'<p>\((x + 4)(x + 5)\), denn \(4 + 5 = 9\) und \(4 \cdot 5 = 20\); \((x + 2)(x - 5)\), denn \(2 + (-5) = -3\) und \(2 \cdot (-5) = -10\); \((x - 3)(x - 5)\), denn \((-3) + (-5) = -8\) und \((-3) \cdot (-5) = 15\).</p>', ''),
    ('3d', 2, r'Faktorisiere vollständig: \(5x^2 - 45\) und \(2x^3 - 4x^2 - 30x\).',
     r'<p>\(5(x^2 - 9) = 5(x + 3)(x - 3)\); \(2x(x^2 - 2x - 15) = 2x(x + 3)(x - 5)\).</p><p class="komm">Immer zuerst ausklammern, dann die Klammer weiter zerlegen.</p>', ''),
    ('3e', 2, r'Jemand schreibt: «\(x^2 + 1 = (x + 1)^2\)». Widerlege mit \(x = 2\). Was ist \((x + 1)^2\) wirklich?',
     r'<p>\(x = 2\): \(4 + 1 = 5\), aber \((2 + 1)^2 = 9\). Richtig ist \((x + 1)^2 = x^2 + 2x + 1\): Es fehlt das doppelte Produkt \(2x\). Eine Summe von zwei Quadraten wie \(x^2 + 1\) lässt sich nicht in Faktoren mit reellen Zahlen zerlegen.</p>', ''),
    ('3f', 2, r'Welches Verfahren passt? Entscheide zuerst, dann faktorisiere: (A) \(7x^2 - 14x\) (B) \(x^2 - 100\) (C) \(x^2 + 3x - 18\) (D) \(x^2 - 16x + 64\)',
     r'<p>(A) ausklammern: \(7x(x - 2)\). (B) Differenz zweier Quadrate: \((x + 10)(x - 10)\). (C) Zweiklammersatz: \((x + 6)(x - 3)\). (D) zweite binomische Formel: \((x - 8)^2\).</p>', ''),
])
k3 = kapitel(3, 'faktorisieren', 'Faktorisieren', 45,
             r'Du verwandelst eine Summe in ein Produkt: grössten gemeinsamen Faktor ausklammern, binomische Formeln rückwärts lesen, den Zweiklammersatz anwenden — in dieser Reihenfolge und bis kein Faktor mehr zerfällt.',
             ('g1-3-lp-faktorisieren', 'Faktorisieren: aus der Summe ein Produkt'),
             umformer(3, 'Umformer: Terme vollständig faktorisieren'),
             ('g1-3-lp-kontrolle-faktorisieren', 'Kontrollfragen zum Faktorisieren'),
             fest3, [uebung('ausklammern', 'Gemeinsamen Faktor ausklammern'), uebung('binom-rueck', 'Binomische Formeln rückwärts'),
                     uebung('zweiklammer', 'Zweiklammersatz')],
             auf3, f'<a href="{TA}#faktorisieren">Themenseite 1.3, Faktorisieren</a> (dort auch das Gruppieren bei vier Gliedern)', komp='K2')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Bruchterme: Definitionsmenge, kürzen, mal, durch</div>
          <p>Ein <b>Bruchterm</b> hat eine Variable im Nenner. Der Nenner darf nicht null werden: Die <b>Definitionsmenge</b> \(D\) enthält alle Zahlen, für die jeder Nenner \(\neq 0\) ist. Man bestimmt sie am <b>ursprünglichen</b> Term, mit faktorisiertem Nenner.</p>
          <p><b>Kürzen:</b> Zähler und Nenner faktorisieren, dann gemeinsame <b>Faktoren</b> streichen.</p>
          <p>\[ \frac{x^2 - 9}{x^2 + 6x + 9} = \frac{(x + 3)(x - 3)}{(x + 3)^2} = \frac{x - 3}{x + 3}, \qquad D = \mathbb{R} \setminus \{-3\} \]</p>
          <p><b>Multiplizieren:</b> Zähler mal Zähler, Nenner mal Nenner — vorher faktorisieren und kürzen.</p>
          <p><b>Dividieren:</b> mit dem Kehrwert des zweiten Bruchs multiplizieren. Dann darf auch der Zähler des zweiten Bruchs nicht null sein.</p>
          <p>\[ \frac{a}{b} \cdot \frac{c}{d} = \frac{a \cdot c}{b \cdot d} \qquad\qquad \frac{a}{b} : \frac{c}{d} = \frac{a}{b} \cdot \frac{d}{c} \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Aus Summen kürzen: In \(\dfrac{x + 6}{x + 2}\) lässt sich nichts kürzen — \(x\) und die Zahlen sind Summanden, keine Faktoren. Probe mit \(x = 1\): \(\tfrac{7}{3}\), nicht \(3\).</p>
          <p>\(D\) erst nach dem Kürzen bestimmen: Aus \(\tfrac{x^2 - 9}{x^2 + 3x}\) wird gekürzt \(\tfrac{x - 3}{x}\). Der gekürzte Term verrät nicht mehr, dass im ursprünglichen auch \(-3\) ausgeschlossen war.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 2, r'Bestimme die Definitionsmenge: \(\dfrac{x + 1}{x^2 - 16}\) und \(\dfrac{5}{x^2 + 4x}\).',
     r'<p>\(x^2 - 16 = (x + 4)(x - 4)\): \(D = \mathbb{R} \setminus \{-4;\, 4\}\). \(x^2 + 4x = x(x + 4)\): \(D = \mathbb{R} \setminus \{-4;\, 0\}\).</p>', ''),
    ('4b', 3, r'Bestimme \(D\) und kürze: \(\dfrac{x^2 - 16}{x^2 + 4x}\) und \(\dfrac{2x + 6}{x^2 - 9}\).',
     r'<p>\(\dfrac{(x + 4)(x - 4)}{x(x + 4)} = \dfrac{x - 4}{x}\) mit \(D = \mathbb{R} \setminus \{-4;\, 0\}\). \(\dfrac{2(x + 3)}{(x + 3)(x - 3)} = \dfrac{2}{x - 3}\) mit \(D = \mathbb{R} \setminus \{-3;\, 3\}\).</p>', ''),
    ('4c', 2, r'Jemand kürzt: «\(\dfrac{x + 10}{x + 5} = 2\)». Widerlege mit \(x = 1\) und erkläre den Fehler.',
     r'<p>\(x = 1\): \(\tfrac{11}{6} \neq 2\). Es wurde aus Summen gekürzt (\(x\) gegen \(x\), \(10\) gegen \(5\)). Kürzen darf man nur Faktoren von Zähler und Nenner. \(x + 10\) und \(x + 5\) haben keinen gemeinsamen Faktor: Der Bruch bleibt, wie er ist.</p>', ''),
    ('4d', 3, r'Multipliziere und kürze: \(\dfrac{x^2 - 9}{2x} \cdot \dfrac{4x^2}{x - 3}\). Gib auch \(D\) an.',
     r'<p>\(\dfrac{(x + 3)(x - 3) \cdot 4x^2}{2x \cdot (x - 3)} = 2x(x + 3)\), mit \(D = \mathbb{R} \setminus \{0;\, 3\}\).</p><p class="komm">Gekürzt: \((x - 3)\) und \(2x\) (aus \(4x^2 : 2x = 2x\)).</p>', ''),
    ('4e', 3, r'Dividiere und kürze: \(\dfrac{x - 3}{x + 1} : \dfrac{x^2 - 9}{2x + 2}\). Gib auch \(D\) an.',
     r'<p>\(\dfrac{x - 3}{x + 1} \cdot \dfrac{2(x + 1)}{(x + 3)(x - 3)} = \dfrac{2}{x + 3}\), mit \(D = \mathbb{R} \setminus \{-3;\, -1;\, 3\}\).</p><p class="komm">Ausgeschlossen sind die Nullstellen beider Nenner (\(-1\)) und die des Divisor-Zählers \(x^2 - 9\) (\(-3\) und \(3\)): Durch null teilt man nicht.</p>', ''),
])
k4 = kapitel(4, 'bruchterme', 'Bruchterme: Definitionsmenge, kürzen, multiplizieren, dividieren', 45,
             r'Du bestimmst die Definitionsmenge eines Bruchterms, kürzest ihn vollständig — nur Faktoren, nie Summanden — und multiplizierst und dividierst Bruchterme.',
             ('g1-3-lp-bruchterme', 'Bruchterme: Definitionsmenge und Kürzen'),
             umformer(4, 'Umformer: Definitionsmenge bestimmen, Bruchterme kürzen, multiplizieren und dividieren'),
             ('g1-3-lp-kontrolle-bruchterme', 'Kontrollfragen zu Definitionsmenge und Kürzen'),
             fest4, [uebung('defmenge', 'Definitionsmenge'), uebung('kuerzen', 'Bruchterm kürzen')],
             auf4, f'<a href="{TA}#bruchterme">Themenseite 1.3, Bruchterme</a> (dort auch Doppelbrüche)', komp='K1 · K2')

# ------------------------------------------------------------------ Kapitel 5
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Bruchterme addieren und subtrahieren</div>
          <p>Wie bei Zahlenbrüchen: Addieren und subtrahieren geht nur mit <b>gleichen Nennern</b>.</p>
          <ol>
            <li>Nenner <b>faktorisieren</b>.</li>
            <li><b>Hauptnenner</b> bilden: das kleinste gemeinsame Vielfache der Nenner — jeder Faktor so oft, wie er in einem Nenner höchstens vorkommt.</li>
            <li>Jeden Bruch mit dem Faktor <b>erweitern</b>, der seinem Nenner fehlt.</li>
            <li>Zähler auf <b>einen Bruchstrich</b> schreiben — jeden Zähler in Klammern —, ausmultiplizieren, zusammenfassen.</li>
            <li>Zähler faktorisieren und, wenn möglich, <b>kürzen</b>.</li>
          </ol>
          <p>\[ \frac{3}{x - 2} + \frac{2}{x + 2} = \frac{3(x + 2) + 2(x - 2)}{(x - 2)(x + 2)} = \frac{5x + 2}{(x - 2)(x + 2)} \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Zähler plus Zähler, Nenner plus Nenner»: \(\tfrac{1}{2} + \tfrac{1}{3}\) ist \(\tfrac{5}{6}\), nicht \(\tfrac{2}{5}\) — bei Bruchtermen genauso.</p>
          <p>Das Minus vor einem Bruch gilt für den <b>ganzen</b> Zähler: \(-\dfrac{2(x - 3)}{\ldots}\) gibt im Zähler \(-2x + 6\). Der Bruchstrich wirkt wie eine Klammer.</p>
          <p>Nur den Nenner erweitern: Wer den Nenner mit \((x + 2)\) multipliziert, multipliziert auch den Zähler damit.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 13, [
    ('5a', 2, r'Addiere: \(\dfrac{3}{x + 1} + \dfrac{2}{x - 2}\).',
     r'<p>\(\dfrac{3(x - 2) + 2(x + 1)}{(x + 1)(x - 2)} = \dfrac{3x - 6 + 2x + 2}{(x + 1)(x - 2)} = \dfrac{5x - 4}{(x + 1)(x - 2)}\).</p>', ''),
    ('5b', 3, r'Subtrahiere: \(\dfrac{4}{x - 1} - \dfrac{3}{x + 2}\).',
     r'<p>\(\dfrac{4(x + 2) - 3(x - 1)}{(x - 1)(x + 2)} = \dfrac{4x + 8 - 3x + 3}{(x - 1)(x + 2)} = \dfrac{x + 11}{(x - 1)(x + 2)}\).</p><p class="komm">\(-3 \cdot (-1) = +3\): Das Minus gilt für den ganzen zweiten Zähler.</p>', ''),
    ('5c', 3, r'Addiere und kürze: \(\dfrac{8}{x^2 - 16} + \dfrac{1}{x + 4}\). Gib auch \(D\) an.',
     r'<p>\(x^2 - 16 = (x + 4)(x - 4)\) ist der Hauptnenner; \(D = \mathbb{R} \setminus \{-4;\, 4\}\). \(\dfrac{8 + (x - 4)}{(x + 4)(x - 4)} = \dfrac{x + 4}{(x + 4)(x - 4)} = \dfrac{1}{x - 4}\).</p>', ''),
    ('5d', 2, r'Jemand rechnet: «\(\dfrac{1}{x} + \dfrac{1}{x + 2} = \dfrac{2}{2x + 2}\)». Widerlege mit \(x = 1\) und rechne richtig.',
     r'<p>\(x = 1\): \(1 + \tfrac{1}{3} = \tfrac{4}{3}\), aber \(\tfrac{2}{4} = \tfrac{1}{2}\). Richtig: \(\dfrac{(x + 2) + x}{x(x + 2)} = \dfrac{2x + 2}{x(x + 2)}\); Probe: \(\tfrac{4}{3}\) ✓.</p>', ''),
    ('5e', 3, r'Subtrahiere und kürze: \(\dfrac{x}{x - 2} - \dfrac{4}{x^2 - 2x}\). Gib auch \(D\) an.',
     r'<p>\(x^2 - 2x = x(x - 2)\) ist der Hauptnenner; \(D = \mathbb{R} \setminus \{0;\, 2\}\). \(\dfrac{x \cdot x - 4}{x(x - 2)} = \dfrac{(x + 2)(x - 2)}{x(x - 2)} = \dfrac{x + 2}{x}\).</p><p class="komm">Hier treffen sich alle Kapitel: Hauptnenner, dritte binomische Formel rückwärts, kürzen.</p>', ''),
])
k5 = kapitel(5, 'addieren', 'Bruchterme addieren und subtrahieren', 40,
             r'Du addierst und subtrahierst Bruchterme: Nenner faktorisieren, Hauptnenner bilden, erweitern, Zähler zusammenfassen und zum Schluss kürzen.',
             ('g1-3-lp-hauptnenner', 'Bruchterme addieren: der Hauptnenner'),
             umformer(5, 'Umformer: Bruchterme auf den Hauptnenner bringen und addieren'),
             ('g1-3-lp-kontrolle-hauptnenner', 'Kontrollfragen zum Addieren von Bruchtermen'),
             fest5, [uebung('bruch-add', 'Zwei Brüche, zwei Nenner'), uebung('bruch-hn', 'Ein Nenner steckt im anderen')],
             auf5, f'<a href="{TA}#bruchterme">Themenseite 1.3, Bruchterme (Strichoperationen)</a>', komp='K1 · K2')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 1.1 · 1.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Punkt vor Strich, Vorzeichenregeln, einfache Potenzen, Zahlenbrüche, grösster gemeinsamer Teiler und kleinstes gemeinsames Vielfaches. Wenn das wackelt: <a href="../grundlagen/g1-1-grundlagen.html">Teilgebiet 1.1, Grundlagen</a> und <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet 1.2, Zahlen und Grundoperationen</a>.</p>
      ''' + clipkarte('g1-2-zahlenbrueche', 'Zahlenbrüche: Strich- und Punktoperation') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Rechne ohne Taschenrechner: \(7 - 3 \cdot (2 - 5)\) und \(-2^2 + (-2)^2\).',
     r'<p>\(7 - 3 \cdot (-3) = 7 + 9 = 16\); \(-4 + 4 = 0\).</p><p class="komm">Punkt vor Strich und Minus mal Minus braucht jedes Kapitel.</p>', ''),
    ('0b', 2, r'Schreib als eine Potenz oder ein Produkt: \(x \cdot x\), \(2x \cdot 3x\), \(x^2 \cdot x\).',
     r'<p>\(x^2\); \(6x^2\); \(x^3\).</p><p class="komm">Das braucht Kapitel 2 beim Ausmultiplizieren.</p>', ''),
    ('0c', 2, r'Rechne mit Brüchen: \(\tfrac{3}{4} + \tfrac{1}{6}\) und \(\tfrac{2}{3} \cdot \tfrac{9}{4}\).',
     r'<p>\(\tfrac{9}{12} + \tfrac{2}{12} = \tfrac{11}{12}\); \(\tfrac{18}{12} = \tfrac{3}{2}\).</p><p class="komm">Bruchterme in Kapitel 4 und 5 folgen denselben Regeln.</p>', ''),
    ('0d', 2, r'Bestimme den grössten gemeinsamen Teiler von \(12\) und \(18\) und das kleinste gemeinsame Vielfache von \(4\) und \(6\).',
     r'<p>\(6\); \(12\).</p><p class="komm">Ausklammern (Kapitel 3) sucht den grössten gemeinsamen Faktor, der Hauptnenner (Kapitel 5) ist ein kleinstes gemeinsames Vielfaches.</p>', ''),
    ('0e', 2, r'Kürze \(\tfrac{18}{24}\). Warum darf man in \(\tfrac{2 + 6}{2 + 10}\) die \(2\) nicht streichen?',
     r'<p>\(\tfrac{3}{4}\). Der Bruch hat den Wert \(\tfrac{8}{12} = \tfrac{2}{3}\); nach dem Streichen stünde \(\tfrac{6}{10} = \tfrac{3}{5}\). Kürzen heisst Zähler und Nenner durch dieselbe Zahl teilen — das geht nur mit Faktoren, nicht mit Summanden.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Teilgebiete, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/algebraische-terme/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 1.3 · Kapitel 1–5</span><span class="zeit">≈ 25 min · 25 Punkte</span></div>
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
            <tr><td>10 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 9 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2 (Wertprobe: 1); G3 → 3; G4, G5 → 4 (fehlt die Faktorisierung: 3); G6 → 5. Das Begründen am Flächenbild (Kapitel 2) kommt im Test nicht vor — dafür ist Aufgabe 2c da.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g1-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/algebraische-terme.html">Lernpfad 1.3 Grundoperationen mit algebraischen Termen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Algebraische Terme, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/algebraische-terme/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Vorbild für Gerüst, Umformer und
     Übungen ist das Leitprogramm Lineare Gleichungen (scripts/lp/lineare-gleichungen/).

     RLP-BM 2030, Grundlagenfach, Teilgebiet 1.3 «Grundoperationen mit algebraischen Termen» — Kompetenzen wörtlich
     wie in der RLP-Box der Themenseite grundlagen/g1-3-algebraische-terme.html (und im RLP, Math-GL.pdf):
       K1  «algebraische Terme unter Einhaltung der Regeln für die Grundoperationen umformen, ohne Polynomdivision
            (auch ohne Hilfsmittel)»
       K2  «einfache algebraische Terme faktorisieren (auch ohne Hilfsmittel)»

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 | ja | 1 (zusammenfassen, Klammern)        | 1a–1f | G1
       K1 | ja | 2 (ausmultiplizieren, Binome)       | 2a–2f | G2
       K2 | ja | 3 (faktorisieren)                   | 3a–3f | G3
       K1, K2 | ja | 4 (Bruchterme: D, kürzen, · und :) | 4a–4e | G4, G5
       K1, K2 | ja | 5 (Bruchterme: + und −)          | 5a–5e | G6
     Alles ohne Taschenrechner (RLP-Vermerk «auch ohne Hilfsmittel» bei beiden Kompetenzen).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 1.1, 1.2 | g1-2-zahlenbrueche (Themenseite 1.2) | — | — | — | 10
       1 | zusammenfassen, Klammern auflösen | K1 | g1-3-lp-klammern, -kontrolle-klammern | Umformer 6 Aufgaben, Wertprobe | 5x + 3 − 2x + 7, 5 − (3x − 2) (Themenseite «Zusammenfassen», «Klammern») | Ungleichartiges addieren, Minusklammer halb | 40
       2 | Klammer mal Klammer, binomische Formeln | K1 | g1-3-lp-binome, -kontrolle-binome | Flächenmodell 4 Aufgaben, Umformer 6 Aufgaben | (x + 3)², (2x − 5)², (3a + 4)(3a − 4) (Themenseite «Binomische Formeln») | (a + b)² = a² + b² | 45
       3 | faktorisieren | K2 | g1-3-lp-faktorisieren, -kontrolle-faktorisieren | Umformer 7 Aufgaben | 6x + 9, x² + 5x + 6, 2x³ − 18x (Themenseite «Faktorisieren») | zu früh aufhören, x² + 9 zerlegen | 45
       4 | Bruchterme: D, kürzen, mal, durch | K1, K2 | g1-3-lp-bruchterme, -kontrolle-bruchterme | Umformer 5 Aufgaben, Wertprobe zeigt «nicht definiert» | (x² − 9)/(x² + 6x + 9) (Themenseite «Kürzen») | aus Summen kürzen, D nach dem Kürzen | 45
       5 | Bruchterme addieren, subtrahieren | K1, K2 | g1-3-lp-hauptnenner, -kontrolle-hauptnenner | Umformer 5 Aufgaben | 3/(x − 2) + 2/(x + 2), 4/(x² − 4) + 1/(x + 2) (Themenseite «Strichoperationen») | Zähler + Zähler, Minus vor dem Zähler | 40
       Gesamttest | 25
     Zeiten: 10 + 40 + 45 + 45 + 45 + 40 + 25 = 250 min (≈ 5½ Lektionen à 45 min). Clips: 10 eigene + 1 der Themenseite 1.2.
     Punkte: Vortest 10, Kapitel 12 · 13 · 14 · 13 · 13, Gesamttest 25 (A 9, B 5, C 11).

     Kern: K1, K2 wie oben. Vertiefung: verschachtelte Klammern (Kapitel 1, Aufgabe 6 im Umformer, 1e), nicht im Gesamttest
     ausser in G1b.
     Bewusst weggelassen (→ Themenseite 1.3): Begriffe Monom, Polynom, Koeffizient, Grad im Einzelnen (Abschnitt
     «Definition», Animation «Polynom-Begriffe»); Gruppieren bei vier Gliedern (Faktorisieren, 6.4); Doppelbrüche
     (Bruchterme, 7.3); Terme mit mehreren Variablen kommen nur am Rand vor. Polynomdivision ist im RLP ausgeschlossen.

     Konventionen wie auf der Themenseite: Definitionsmenge D = ℝ \\ {…} mit Strichpunkt (kursives D wie im Fliesstext
     der Themenseite und STYLEGUIDE §2.5; der Werkzeug-Kasten der Themenseite schreibt 𝔻), «Zweiklammersatz»,
     «gleichartige Glieder», «Hauptnenner», Dezimalpunkt.
     Bewusst anders als auf der Themenseite: Der Umformer zeigt unter jeder Rechnung eine Wertprobe (Regler setzt
     eine Zahl ein) — Äquivalenz und Definitionsmenge werden so sichtbar. Die Themenseite zeigt die Äquivalenz in
     einer eigenen Animation.
     Farben: Term blau, Regel/Schritt orange, Ergebnis grün, Fehler rot. Flächenmodell: a blau, b orange, a·b grün.

     Muster je Kapitel: ① Einführungsclip → ② Umformer mit Aufgabenleiste (Kapitel 2 zuerst das Flächenmodell)
     → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und
     Bewertungspaket nur als PDF aus LaTeX (downloads/leitprogramme/algebraische-terme/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Algebraische Terme</h1>
      <p class="unter">Zuschauen, umformen, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 250 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 1.3</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Klammern auflösen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Ausmultiplizieren</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Faktorisieren</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Bruchterme kürzen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Bruchterme addieren</span></a></li>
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
          <li><b>② Tüfteln:</b> Im Umformer wählst du jeden Schritt selbst und schreibst die neue Zeile. Der Regler darunter setzt eine Zahl ein: Ausgangsterm und letzte Zeile müssen denselben Wert haben. Die Leiste zeigt ✓, wenn der Term fertig umgeformt ist.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 1.3 (Grundoperationen mit algebraischen Termen):</p>
        <ul>
          <li><b>K1</b> algebraische Terme unter Einhaltung der Regeln für die Grundoperationen umformen, ohne Polynomdivision <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 1, 2, 4 und 5</li>
          <li><b>K2</b> einfache algebraische Terme faktorisieren <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 3, angewendet in Kapitel 4 und 5</li>
        </ul>
        <p class="rlp-quelle">Alles in diesem Leitprogramm löst du ohne Taschenrechner.</p>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''">Themenseite 1.3</a>: die Begriffe Monom, Polynom und Grad im Einzelnen, das Gruppieren bei vier Gliedern und Doppelbrüche.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Algebraische Terme · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 45 · K3 45 · K4 45 · K5 40 · Gesamttest 25 = 250 min
assert 10 + 40 + 45 + 45 + 45 + 40 + 25 == 250
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
