"""Baut leitprogramme/gleichungen-grundlagen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/gleichungen-grundlagen/seite.py

Leitprogramm zur Themenseite GF 2.1 (grundlagen/g2-1-grundlagen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf
kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen localStorage-Schlüsseln
(lp-gleichungen-grundlagen-thema, lp-gleichungen-grundlagen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf; setzt den Eintrag in dessen Tabelle SEITEN voraus). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/gleichungen-grundlagen.html'
NAME = 'Gleichungen: Grundlagen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-gleichungen-grundlagen-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Gleichungen (06.10.2026)', '\n/* ════════ Lineare Gleichungen', '\n/* ════════ Gleichungen: Grundlagen'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Lineare Gleichungen —'),
                    alt.find('<script>\n/* Leitprogramm Gleichungen: Grundlagen —')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py (seit 10.10.2026): hier nur leere FUSS-Marken.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Gleichungen: Grundlagen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Lineare Gleichungen.
   Farben: Gleichung, linke Seite und Kisten (x) blau, Umformung, rechte Seite und Grenze orange, Lösungen grün,
   Fehler und Scheinlösung rot, Gewichte und Bezugslinien Tinte. */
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
.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe input.menge{width:9em}
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px 2px;min-width:0}
.sim-formel{line-height:1.6}
.nb{white-space:nowrap}
.tx-blau{color:var(--blau)} .tx-orange{color:var(--orange)} .tx-gruen{color:var(--gruen)}
/* Umformer: Verlauf wie im Heft — Gleichung links, Umformung rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;gap:2px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-verlauf:empty{display:none}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.95em}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-form{display:block;font-size:.8rem;margin-top:2px}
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
.uf-probe{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:4px 2px;flex-basis:100%}
.sim-wahl{font-family:var(--sans);font-size:.95rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
/* Waage (Kapitel 1 und 2, Aufgabenbilder) */
.sim > svg.waage{max-width:400px}
.umformer > svg.waage{max-width:330px;margin:0 auto 8px}
.wg-balken{stroke:var(--tinte-2);stroke-width:2.2;stroke-linecap:round}
.wg-schale{stroke:var(--tinte);stroke-width:2.6;stroke-linecap:round}
.wg-fuss{fill:var(--papier-2);stroke:var(--tinte-2);stroke-width:1.4;stroke-linejoin:round}
.wg-achse{fill:var(--tinte)}
.wg-kiste{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.4}
.wg-x{fill:var(--blau);font-family:var(--serif);font-style:italic;font-size:12px}
.wg-gewicht{fill:var(--papier-2);stroke:var(--tinte);stroke-width:1.4;stroke-linejoin:round}
.wg-zahl{fill:var(--tinte);font-family:var(--sans);font-size:11px;font-weight:700}
svg.waage.gekippt .wg-schale{stroke:var(--rot)}
svg.mini-waage{display:block;width:340px;max-width:100%;height:auto;background:var(--karte);border:1px solid var(--linie);border-radius:6px}
/* Zahlenstrahl (Kapitel 5, Aufgabenbilder) */
.sim > svg.strahl{max-width:520px}
.zs-achse{stroke:var(--tinte-2);stroke-width:1.2}
.zs-pfeil{fill:var(--tinte-2)}
.zs-zahl{fill:var(--tinte-2);font-family:var(--sans);font-size:10px}
.zs-name{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px}
.zs-menge{stroke:var(--gruen);stroke-width:5;stroke-linecap:butt;opacity:.85}
.zs-spitze{fill:var(--gruen)}
.zs-klammer{fill:none;stroke:var(--orange);stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}
.zs-pruef{fill:var(--blau);stroke:var(--karte);stroke-width:1.5}
.zs-pruef-text{fill:var(--blau);font-family:var(--sans);font-size:10.5px;font-weight:700;stroke:var(--karte);stroke-width:3px;paint-order:stroke}
svg.mini-strahl{display:block;width:380px;max-width:100%;height:auto;background:var(--karte);border:1px solid var(--linie);border-radius:6px}
.bild-reihe{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 6px calc(5.8em + 11px)}
@media(max-width:600px){ .bild-reihe{margin-left:0} }
.wertetab{border-collapse:collapse;font-family:var(--sans);font-size:.9rem;margin:6px 0}
.wertetab td,.wertetab th{border:1px solid var(--linie);padding:3px 10px;text-align:center}
.wertetab th{background:var(--papier-2)}
.tab-roll{overflow-x:auto;max-width:100%}
.tab-roll .wertetab.breit{min-width:560px}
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 2.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


def waagebild(w, label):
    return f'\n            <div class="bild-reihe"><svg class="waage mini-waage" data-w="{w}" aria-label="{label}"></svg></div>'


def strahlbild(z, bereich, label, strich=5, zahl=10):
    return f'\n            <div class="bild-reihe"><svg class="strahl mini-strahl" data-z="{z}" data-bereich="{bereich}" data-strich="{strich}" data-zahl="{zahl}" aria-label="{label}"></svg></div>'


TA = '../grundlagen/g2-1-grundlagen.html'
L = r'\mathbb{L}'

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg class="waage" role="img" aria-label="Waage: linke Seite der Gleichung auf der linken Schale, rechte Seite auf der rechten; jede Kiste wiegt x"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s1-x"><span class="var">x</span></label><input type="range" id="s1-x" data-p="x" min="0" max="8" step="0.5" value="0"><span class="sl-val"></span></div>
        </div>
        <figcaption>Jede Kiste wiegt \\(x\\). Die Waage steht waagrecht, wenn beide Seiten denselben Wert haben.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Gleichung, Lösung, Probe</div>
          <p>Eine <b>Gleichung</b> verbindet zwei Terme mit einem Gleichheitszeichen, zum Beispiel \(4x + 3 = 15\). Sie ist eine Aussageform: Erst wenn für \(x\) eine Zahl eingesetzt wird, entsteht eine wahre oder eine falsche Aussage.</p>
          <p>Eine Zahl heisst <b>Lösung</b>, wenn beim Einsetzen die linke und die rechte Seite denselben Wert ergeben. Alle Lösungen zusammen bilden die <b>Lösungsmenge</b> \(''' + L + r'''\).</p>
          <p>Die <b>Grundmenge</b> \(\mathbb{G}\) sagt, welche Zahlen überhaupt in Frage kommen (ohne Angabe: \(\mathbb{G} = \mathbb{R}\)). \(2x = 7\) hat in \(\mathbb{R}\) die Lösungsmenge \(\{3.5\}\), in \(\mathbb{N}\) die Lösungsmenge \(\{\,\}\).</p>
          <p><b>Probe:</b> die Zahl in die <b>Ausgangsgleichung</b> einsetzen, beide Seiten getrennt ausrechnen, vergleichen.</p>
          <p>\[ 7x - 6 = 3x + 10, \quad x = 4: \qquad 7 \cdot 4 - 6 = 22, \quad 3 \cdot 4 + 10 = 22 \quad \checkmark \]</p>
          <p>Nicht jede Gleichung hat eine Lösung: Bei \(2x + 3 = 2x + 5\) ist die linke Seite für jede Zahl um \(2\) kleiner als die rechte. Keine Zahl erfüllt sie, auch in \(\mathbb{R}\) ist \(''' + L + r''' = \{\,\}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur eine Seite ausrechnen: Bei der Probe zählt der Vergleich beider Seiten.</p>
          <p>Eine negative Zahl ohne Klammer einsetzen: \((-3)^2 = 9\), aber \(-3^2 = -9\).</p>
          <p>Nach der ersten Lösung aufhören: \(x^2 = 9\) erfüllen \(3\) und \(-3\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 2, r'Ist \(x = 3\) eine Lösung von \(7x - 5 = 2x + 10\)? Mach die Probe.',
     r'<p>Links \(7 \cdot 3 - 5 = 16\), rechts \(2 \cdot 3 + 10 = 16\). Beide Seiten gleich: \(3\) ist eine Lösung.</p>', ''),
    ('1b', 2, r'Ist \(x = -2\) eine Lösung von \(4 - 3x = x + 12\)? Mach die Probe.',
     r'<p>Links \(4 - 3 \cdot (-2) = 4 + 6 = 10\), rechts \(-2 + 12 = 10\). Beide Seiten gleich: \(-2\) ist eine Lösung.</p><p class="komm">Die negative Zahl in Klammern einsetzen.</p>', ''),
    ('1c', 3, r'Welche der Zahlen \(2\), \(-3\) und \(3\) lösen \(x^2 + x = 6\)? Gib die Lösungen unter ihnen als Menge an.',
     r'<p>\(x = 2\): \(4 + 2 = 6\) ✓. \(x = -3\): \((-3)^2 + (-3) = 9 - 3 = 6\) ✓. \(x = 3\): \(9 + 3 = 12 \neq 6\). Lösungen darunter: \(\{-3;\ 2\}\).</p>', ''),
    ('1d', 2, r'Die Waage steht im Gleichgewicht; jede Kiste wiegt \(x\). Schreib die Gleichung auf und prüfe, ob \(x = 5\) sie löst.',
     r'<p>\(2x + 4 = 14\). Probe mit \(5\): links \(2 \cdot 5 + 4 = 14\), rechts \(14\) ✓.</p>',
     waagebild('2,4,0,14', 'Waage im Gleichgewicht: links zwei Kisten x und ein Gewicht 4, rechts ein Gewicht 14')),
    ('1e', 2, r'Gib die Lösungsmenge von \(6x = 15\) an: zuerst für \(\mathbb{G} = \mathbb{R}\), dann für \(\mathbb{G} = \mathbb{N}\).',
     r'<p>Nur \(2.5\) erfüllt die Gleichung: \(6 \cdot 2.5 = 15\). In \(\mathbb{R}\): \(' + L + r' = \{2.5\}\). In \(\mathbb{N}\) kommt \(2.5\) nicht vor: \(' + L + r' = \{\,\}\).</p>', ''),
    ('1f', 2, r'Jemand prüft \(x = 4\) für \(3x - 2 = 2x + 1\) so: «\(3 \cdot 4 - 2 = 10\), stimmt.» Was fehlt? Entscheide richtig.',
     r'<p>Die rechte Seite fehlt: \(2 \cdot 4 + 1 = 9\). Links \(10\), rechts \(9\): verschieden, \(4\) ist keine Lösung.</p><p class="komm">Eine Seite allein sagt nichts. Die Probe ist der Vergleich.</p>', ''),
])
k1 = kapitel(1, 'gleichung', 'Gleichung, Lösung und Probe', 40,
             r'Du erklärst, was eine Gleichung und was eine Lösung ist, prüfst mit der Probe, ob eine Zahl eine Gleichung löst, und gibst die Lösungsmenge für eine Grundmenge an.',
             ('g2-1-lp-gleichung', 'Gleichung, Lösung und Probe'),
             sim1, ('g2-1-lp-kontrolle-gleichung', 'Kontrollfragen zu Gleichung und Probe'),
             fest1, [uebung('probe', 'Probe: beide Seiten ausrechnen'), uebung('kandidaten', 'Welche Zahlen lösen die Gleichung?')],
             auf1, f'<a href="{TA}#definition">Themenseite 2.1, Was ist eine Gleichung?</a> und <a href="{TA}#loesen-probe">Lösen und Probe</a>', komp='K3')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim umformer" id="sim2" aria-label="Umformer: Äquivalenzumformungen wählen, die Waage macht mit">
        <div class="leiste" aria-live="polite"></div>
        <svg class="waage" role="img" aria-label="Waage zur aktuellen Gleichung; bei einem einseitigen Eingriff kippt sie"></svg>
        <div class="uf-verlauf" aria-live="polite"></div>
        <p class="uf-frage"></p>
        <div class="uf-wahl"></div>
        <div class="uf-rueck" aria-live="polite"></div>
        <div class="uf-werkzeug"><button type="button" class="uf-zurueck">↶ Schritt zurück</button></div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Äquivalenz und Äquivalenzumformungen</div>
          <p>Zwei Gleichungen heissen <b>äquivalent</b> (\(\Longleftrightarrow\)), wenn sie über derselben Grundmenge dieselbe Lösungsmenge haben.</p>
          <p>Eine <b>Äquivalenzumformung</b> macht aus einer Gleichung eine äquivalente. Vier Rechenschritte auf beiden Seiten sind es immer:</p>
          <ul>
            <li>auf beiden Seiten dieselbe Zahl oder denselben Term addieren,</li>
            <li>auf beiden Seiten dieselbe Zahl oder denselben Term subtrahieren,</li>
            <li>beide Seiten mit derselben Zahl \(c \neq 0\) multiplizieren,</li>
            <li>beide Seiten durch dieselbe Zahl \(c \neq 0\) dividieren.</li>
          </ul>
          <p>Die Umformung steht rechts neben der Zeile, auf die sie wirkt:</p>
          <p>\[ \begin{array}{rcll} 5x + 4 &=& 19 & \mid -4 \\ 5x &=& 15 & \mid :5 \\ x &=& 3 & \end{array} \]</p>
          <p>Jede lässt sich mit der Gegenoperation rückgängig machen: \(+\) mit \(-\), \(\cdot\) mit \(:\).</p>
          <p>Eine Seite <b>für sich</b> umformen (Klammer auflösen, zusammenfassen) ist immer erlaubt: Ihr Wert bleibt für jede Zahl derselbe. Das ist eine Termumformung, sie braucht keinen Vermerk hinter dem Strich.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur auf einer Seite addieren, subtrahieren, multiplizieren oder dividieren: Die Waage kippt, die neue Gleichung hat eine andere Lösung.</p>
          <p>Nur ein Glied multiplizieren: «mal \(4\)» gilt für jedes Glied der Seite. Aus \(\tfrac{x}{4} + 2 = 5\) wird \(x + 8 = 20\), nicht \(x + 2 = 5\).</p>
          <p>Keine Äquivalenzumformungen sind: beide Seiten mit \(0\) multiplizieren (aus \(x = 1\) wird \(0 = 0\), wahr für jede Zahl), beide Seiten quadrieren (aus \(x = 3\) wird \(x^2 = 9\) mit den Lösungen \(3\) und \(-3\)) und mit einem Term multiplizieren, der null werden kann.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 13, [
    ('2a', 2, r'Löse \(5x - 6 = 24\). Schreib jede Umformung neben die Zeile und mach die Probe.',
     r'<p>\(\mid +6\): \(5x = 30\); \(\mid :5\): \(x = 6\). Probe: \(5 \cdot 6 - 6 = 24\) ✓. \(' + L + r' = \{6\}\).</p>', ''),
    ('2b', 2, r'Löse \(\tfrac{x}{5} + 3 = 7\). Schreib jede Umformung neben die Zeile und mach die Probe.',
     r'<p>\(\mid -3\): \(\tfrac{x}{5} = 4\); \(\mid \cdot 5\): \(x = 20\). Probe: \(\tfrac{20}{5} + 3 = 7\) ✓. \(' + L + r' = \{20\}\).</p>', ''),
    ('2c', 3, r'Sind die beiden Gleichungen äquivalent? Begründe mit den Lösungsmengen. (a) \(2x = 8\) und \(x = 4\) (b) \(x = 6\) und \(x^2 = 36\) (c) \(x + 2 = 5\) und \(2x + 4 = 10\)',
     r'<p>(a) Ja: beide \(\{4\}\). (b) Nein: \(\{6\}\) und \(\{-6;\ 6\}\). (c) Ja: beide \(\{3\}\); die zweite ist die erste mal \(2\).</p>', ''),
    ('2d', 2, r'Jemand rechnet: «\(4x = 20 \Rightarrow x = 16\)». Mach die Probe, benenne den Fehler und löse richtig.',
     r'<p>Probe: \(4 \cdot 16 = 64 \neq 20\). Fehler: \(4\) subtrahiert statt durch \(4\) geteilt; \(4x\) heisst \(4 \cdot x\), die Gegenoperation ist \(:4\). Richtig: \(x = 5\), Probe \(4 \cdot 5 = 20\) ✓.</p>', ''),
    ('2e', 2, r'Bei «mal \(c\)» und «durch \(c\)» steht die Bedingung \(c \neq 0\). Begründe sie für beide Fälle.',
     r'<p>Durch \(0\) kann man nicht teilen. Mal \(0\) macht aus beiden Seiten \(0\): Es entsteht \(0 = 0\), wahr für jede Zahl. Aus einer Gleichung mit der Lösungsmenge \(\{3\}\) würde so eine mit \(\mathbb{R}\), und zurück geht es nicht.</p>', ''),
    ('2f', 2, r'Die Waage steht im Gleichgewicht; jede Kiste wiegt \(x\). Schreib die Gleichung auf und löse sie mit Äquivalenzumformungen. Was heisst jeder Schritt an der Waage?',
     r'<p>\(3x + 2 = x + 10\). \(\mid -x\) (von jeder Schale eine Kiste nehmen): \(2x + 2 = 10\); \(\mid -2\) (von jeder Schale 2 nehmen): \(2x = 8\); \(\mid :2\) (jede Schale halbieren): \(x = 4\). Probe: \(3 \cdot 4 + 2 = 14\) und \(4 + 10 = 14\) ✓.</p>',
     waagebild('3,2,1,10', 'Waage im Gleichgewicht: links drei Kisten x und ein Gewicht 2, rechts eine Kiste x und ein Gewicht 10')),
])
k2 = kapitel(2, 'aequivalenz', 'Äquivalenzumformungen', 40,
             r'Du erklärst, wann zwei Gleichungen äquivalent sind, wendest die vier Äquivalenzumformungen an und begründest, warum ein einseitiger Eingriff, «mal \(0\)» und Quadrieren keine sind.',
             ('g2-1-lp-aequivalenz', 'Äquivalenzumformungen an der Waage'),
             sim2, ('g2-1-lp-kontrolle-aequivalenz', 'Kontrollfragen zu den Äquivalenzumformungen'),
             fest2, [uebung('umformung', 'Welche Umformung war das?'), uebung('loesen2', 'In zwei Schritten zur Lösungsmenge')],
             auf2, f'<a href="{TA}#aequivalenz">Themenseite 2.1, Äquivalenzumformungen</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 3
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Typ bestimmen, dann lösen, dann prüfen</div>
          <div class="tab-roll"><table class="wertetab breit">
            <tr><th>Typ</th><th>Merkmal</th><th>Beispiel</th><th>beachten</th></tr>
            <tr><td>linear</td><td>\(x\) nur in der ersten Potenz</td><td>\(3x + 5 = 14\)</td><td>Äquivalenzumformungen genügen</td></tr>
            <tr><td>quadratisch</td><td>höchste Potenz ist \(x^2\)</td><td>\(x^2 - 5x + 6 = 0\)</td><td>bis zu zwei Lösungen</td></tr>
            <tr><td>Bruchgleichung</td><td>\(x\) im Nenner</td><td>\(\dfrac{2}{x - 1} = 4\)</td><td>Definitionsmenge: Nenner \(\neq 0\)</td></tr>
            <tr><td>Wurzelgleichung</td><td>\(x\) unter der Wurzel</td><td>\(\sqrt{x + 3} = 2\)</td><td>nach dem Quadrieren: Probe</td></tr>
          </table></div>
          <p>Der Typ zeigt sich an der vereinfachten Gleichung: \(x^2 + 3x = x^2 + 6\) ist linear, denn \(x^2\) fällt auf beiden Seiten weg.</p>
          <p><b>Drei Phasen:</b> ① Typ bestimmen. ② Mit der passenden Umformung lösbar machen: bei der Bruchgleichung mit dem Nenner multiplizieren, bei der Wurzelgleichung quadrieren. ③ Kandidaten prüfen: Probe in der Ausgangsgleichung, Vergleich mit der Definitionsmenge \(\mathbb{D}\).</p>
          <p>Die <b>Definitionsmenge</b> \(\mathbb{D}\) enthält alle Zahlen der Grundmenge, für die beide Seiten definiert sind. Bei \(\tfrac{2}{x - 1} = 4\) ist \(\mathbb{D} = \mathbb{R} \setminus \{1\}\): Ein Nenner darf nicht null werden. Unter einer Wurzel darf nichts Negatives stehen: Bei \(\sqrt{x + 3} = 2\) gehören nur Zahlen mit \(x \ge -3\) zu \(\mathbb{D}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Einen Kandidaten ungeprüft als Lösung nehmen: \(\sqrt{x + 3} = -2\) führt nach dem Quadrieren auf \(x = 1\), aber \(\sqrt{1 + 3} = 2 \neq -2\). \(1\) ist eine <b>Scheinlösung</b>, \(''' + L + r''' = \{\,\}\). Eine Wurzel ist nie negativ: Das sieht man hier schon vor dem Rechnen.</p>
          <p>Einen Bruch mit einer Zahl im Nenner für eine Bruchgleichung halten: \(\tfrac{x}{4} + 2 = 5\) ist linear.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 14, [
    ('3a', 4, r'Bestimme den Typ: (a) \(x^2 + 3x = 10\) (b) \(\dfrac{7}{x + 4} = 2\) (c) \(\sqrt{2x - 1} = 5\) (d) \(\dfrac{x}{3} + 2 = 5\)',
     r'<p>(a) quadratisch (höchste Potenz \(x^2\)). (b) Bruchgleichung (\(x\) im Nenner). (c) Wurzelgleichung (\(x\) unter der Wurzel). (d) linear: Im Nenner steht nur die Zahl \(3\).</p>', ''),
    ('3b', 2, r'Löse \(\sqrt{x - 4} = 6\) und mach die Probe.',
     r'<p>Quadrieren: \(x - 4 = 36\); \(\mid +4\): \(x = 40\). Probe: \(\sqrt{40 - 4} = \sqrt{36} = 6\) ✓. \(' + L + r' = \{40\}\).</p>', ''),
    ('3c', 2, r'Gib die Definitionsmenge an und löse \(\dfrac{12}{x + 1} = 4\).',
     r'<p>\(\mathbb{D} = \mathbb{R} \setminus \{-1\}\). \(\mid \cdot (x + 1)\): \(12 = 4(x + 1)\); \(\mid :4\): \(3 = x + 1\); \(\mid -1\): \(x = 2\). \(2 \in \mathbb{D}\), Probe: \(\tfrac{12}{3} = 4\) ✓. \(' + L + r' = \{2\}\).</p>', ''),
    ('3d', 2, r'Jemand löst \(\sqrt{x + 7} = -4\) so: «\(x + 7 = 16\), \(x = 9\), \(\mathbb{L} = \{9\}\)». Mach die Probe und korrigiere.',
     r'<p>Probe: \(\sqrt{9 + 7} = \sqrt{16} = 4 \neq -4\). \(9\) ist eine Scheinlösung, \(' + L + r' = \{\,\}\).</p><p class="komm">Eine Wurzel ist nie negativ: Das sieht man schon vor dem Rechnen.</p>', ''),
    ('3e', 2, r'Gib die Definitionsmenge an und löse \(\dfrac{2x}{x - 3} = \dfrac{6}{x - 3}\).',
     r'<p>\(\mathbb{D} = \mathbb{R} \setminus \{3\}\). \(\mid \cdot (x - 3)\): \(2x = 6\), \(x = 3\). Aber \(3 \notin \mathbb{D}\): Scheinlösung, \(' + L + r' = \{\,\}\).</p>', ''),
    ('3f', 2, r'Warum genügt bei einer linearen Gleichung die Probe als Kontrolle der Rechnung, während sie bei einer Wurzelgleichung über die Lösungsmenge entscheidet?',
     r'<p>Eine lineare Gleichung löst man nur mit Äquivalenzumformungen: Die Lösungsmenge bleibt in jedem Schritt gleich, die Probe deckt höchstens Rechenfehler auf. Quadrieren ist keine Äquivalenzumformung: Es können Lösungen dazukommen. Erst die Probe trennt Lösungen von Scheinlösungen.</p>', ''),
])
k3 = kapitel(3, 'typen', 'Gleichungstyp und Lösungsweg', 40,
             r'Du bestimmst, ob eine Gleichung linear, quadratisch, eine Bruch- oder eine Wurzelgleichung ist, wählst den passenden ersten Schritt und entscheidest mit Definitionsmenge und Probe, welche Kandidaten Lösungen sind.',
             ('g2-1-lp-typen', 'Gleichungstyp und Lösungsweg'),
             umformer(3, 'Umformer: Typ bestimmen, Schritt wählen, Kandidaten prüfen'),
             ('g2-1-lp-kontrolle-typen', 'Kontrollfragen zu Typ und Lösungsweg'),
             fest3, [uebung('typ', 'Welcher Typ?'), uebung('wurzel', 'Wurzelgleichung: Kandidat und Probe'), uebung('bruch', 'Bruchgleichung: ausschliessen und lösen')],
             auf3, f'<a href="{TA}#typen">Themenseite 2.1, Gleichungstypen</a> und <a href="{TA}#loesen-probe">Lösen und Probe</a>', komp='K3')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vom Sachverhalt zur Gleichung</div>
          <ol>
            <li><b>Was ist gesucht?</b> Variable festlegen, mit Grösse und Einheit: «\(t\) = Mietdauer in Tagen».</li>
            <li><b>Was ist gegeben?</b> Zahlen aus dem Text herausschreiben. Was zählt für jede Einheit neu, was nur einmal?</li>
            <li><b>Welche Gleichheit gilt?</b> Zwei Terme, die dasselbe beschreiben, gleichsetzen.</li>
          </ol>
          <p>\[ \underbrace{12 \cdot t}_{\text{12 CHF pro Tag}} + \underbrace{50}_{\text{einmal}} = \underbrace{170}_{\text{zusammen}} \qquad\Longrightarrow\qquad t = 10 \]</p>
          <p>Zum Schluss: <b>Probe am Text</b> (nicht nur an der eigenen Gleichung) und <b>Antwortsatz</b> mit Einheit: «Die Maschine wurde 10 Tage gemietet.»</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Fest und pro Einheit vertauschen: \(50 \cdot t + 12\) hiesse 50 CHF pro Tag und 12 CHF einmal.</p>
          <p>Die Probe nur an der eigenen Gleichung machen: Ist der Ansatz falsch, stimmt die Probe trotzdem. Am Text nachrechnen.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 2, r'Auf einer Palette von 22 kg stehen 8 gleiche Kisten. Zusammen wiegt alles 182 kg. Wie schwer ist eine Kiste? Leg die Variable fest, stell die Gleichung auf und löse sie.',
     r'<p>\(x\) = Masse einer Kiste in kg. \(8x + 22 = 182\); \(\mid -22\): \(8x = 160\); \(\mid :8\): \(x = 20\). Probe am Text: \(8 \cdot 20 + 22 = 182\) ✓. Eine Kiste wiegt 20 kg.</p>', ''),
    ('4b', 2, r'Ein Tank enthält 900 Liter. Pro Minute fliessen 65 Liter ab. Nach wie vielen Minuten sind noch 250 Liter drin?',
     r'<p>\(t\) = Zeit in Minuten. \(900 - 65t = 250\); \(\mid -900\): \(-65t = -650\); \(\mid :(-65)\): \(t = 10\). Probe: \(900 - 650 = 250\) ✓. Nach 10 Minuten.</p>', ''),
    ('4c', 3, r'Aus 44 cm Draht wird ein gleichschenkliges Dreieck gebogen. Jeder Schenkel ist 4 cm länger als die Basis. Wie lang sind Basis und Schenkel?',
     r'<p>\(b\) = Basis in cm, Schenkel \(b + 4\). \(b + 2(b + 4) = 44\), also \(3b + 8 = 44\); \(\mid -8\): \(3b = 36\); \(\mid :3\): \(b = 12\). Basis 12 cm, Schenkel je 16 cm. Probe: \(12 + 16 + 16 = 44\) ✓.</p>', ''),
    ('4d', 2, r'Ein Kopierer kostet 40 CHF Miete im Monat und 0.05 CHF pro Kopie. Die Monatsrechnung beträgt 100 CHF. Wie viele Kopien wurden gemacht?',
     r'<p>\(n\) = Anzahl Kopien. \(0.05n + 40 = 100\); \(\mid -40\): \(0.05n = 60\); \(\mid :0.05\): \(n = 1200\). Probe: \(0.05 \cdot 1200 + 40 = 100\) ✓. Es waren 1200 Kopien.</p>', ''),
    ('4e', 2, r'Erfinde einen Sachverhalt aus der Werkstatt, der auf \(3x + 20 = 110\) führt. Löse die Gleichung und schreib den Antwortsatz.',
     r'<p>Zum Beispiel: «Drei gleiche Motoren und eine Kiste von 20 kg wiegen zusammen 110 kg. Wie schwer ist ein Motor?» \(3x = 90\), \(x = 30\): Ein Motor wiegt 30 kg.</p><p class="komm">Passend ist jeder Text, in dem etwas dreimal vorkommt, 20 einmal dazukommt und zusammen 110 entsteht.</p>', ''),
    ('4f', 2, r'Ein Velo kostet 25 CHF Grundgebühr und 9 CHF pro Stunde. Bezahlt wurden 70 CHF. Jemand setzt an: «\(25x + 9 = 70\)». Was ist falsch? Stell richtig auf und löse.',
     r'<p>Fest und pro Stunde sind vertauscht: Die 9 CHF zählen für jede Stunde, die 25 CHF nur einmal. Richtig: \(9x + 25 = 70\), \(9x = 45\), \(x = 5\). Probe: \(9 \cdot 5 + 25 = 70\) ✓. Das Velo war 5 Stunden gemietet.</p>', ''),
])
k4 = kapitel(4, 'formulieren', 'Vom Sachverhalt zur Gleichung', 40,
             r'Du formulierst einen Sachverhalt aus dem technischen Alltag als Gleichung: Variable mit Einheit festlegen, Gegebenes herausschreiben, Gleichheit aufstellen — und prüfst die Lösung am Text.',
             ('g2-1-lp-formulieren', 'Vom Sachverhalt zur Gleichung'),
             umformer(4, 'Ansatz-Baukasten: Variable festlegen, Gleichung wählen, lösen'),
             ('g2-1-lp-kontrolle-formulieren', 'Kontrollfragen zum Formulieren'),
             fest4, [uebung('ansatz', 'Gleichung aufstellen und lösen'), uebung('rechteck', 'Länger als breit')],
             auf4, f'<a href="{TA}#formulieren">Themenseite 2.1, Sachverhalte als Gleichung formulieren</a>', komp='K1', phase2='Tüfteln')

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <label class="sim-schalter">Zeichen <select class="sim-wahl" aria-label="Ungleichheitszeichen">
          <option value="≤" selected>≤ (höchstens)</option>
          <option value="≥">≥ (mindestens)</option>
          <option value="&lt;">&lt; (weniger als)</option>
          <option value="&gt;">&gt; (mehr als)</option>
        </select></label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg class="strahl" role="img" aria-label="Zahlenstrahl von 0 bis 55: Lösungsmenge der Ungleichung als grüner Strahl, Klammer an der Grenze, Prüfwert als Punkt"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-orange"><label for="s5-g"><span class="var">Grenze</span></label><input type="range" id="s5-g" data-p="g" min="0" max="50" step="1" value="30"><span class="sl-val"></span></div>
        </div>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s5-x"><span class="var">Prüfwert x</span></label><input type="range" id="s5-x" data-p="x" min="0" max="50" step="1" value="20"><span class="sl-val"></span></div>
        </div>
        <figcaption>Die Klammer öffnet sich zur Lösungsmenge hin, wenn die Grenze dazugehört, sonst von ihr weg.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ungleichung und Gleichungssystem formulieren</div>
          <p>Eine <b>Ungleichung</b> verbindet zwei Terme mit \(\lt\), \(\le\), \(\gt\) oder \(\ge\). Das Signalwort im Text bestimmt das Zeichen:</p>
          <div class="tab-roll"><table class="wertetab">
            <tr><th>Signalwort</th><th>Zeichen</th><th>Grenze dabei?</th></tr>
            <tr><td>höchstens, maximal, nicht mehr als</td><td>\(\le\)</td><td>ja</td></tr>
            <tr><td>mindestens, wenigstens, nicht weniger als</td><td>\(\ge\)</td><td>ja</td></tr>
            <tr><td>weniger als, unter, kleiner als</td><td>\(\lt\)</td><td>nein</td></tr>
            <tr><td>mehr als, über, grösser als</td><td>\(\gt\)</td><td>nein</td></tr>
          </table></div>
          <p>Die Lösungsmenge ist ein Intervall, zum Beispiel für \(x \le 30\): \(''' + L + r''' = \,]-\infty;\ 30]\). Ist eine <b>Anzahl</b> gesucht, zählt nur die grösste (oder kleinste) ganze Zahl, die die Ungleichung noch erfüllt: Aus \(18n + 25 \le 450\) folgt \(n \le 23.61\ldots\), also höchstens 23.</p>
          <p><b>Auflösen:</b> Auf beiden Seiten dasselbe addieren oder subtrahieren und mit derselben <b>positiven</b> Zahl multiplizieren oder dividieren erhält die Lösungsmenge einer Ungleichung: \(18n + 25 \le 450 \ \mid -25\) gibt \(18n \le 425\), \(\mid :18\) gibt \(n \le 23.61\ldots\) Was bei einer negativen Zahl geschieht, klärt das Leitprogramm Lineare Gleichungen und Ungleichungen (2.2a).</p>
          <p>Ein <b>Gleichungssystem</b> besteht aus mehreren Gleichungen, die gleichzeitig gelten sollen. Zwei Unbekannte brauchen zwei Gleichungen. Eine Lösung ist ein Zahlenpaar, das <b>beide</b> erfüllt:</p>
          <p>\[ \begin{array}{rcl} a + b &=& 7 \\ a - b &=& 1 \end{array} \qquad (a \mid b) = (4 \mid 3): \quad 4 + 3 = 7\ \checkmark, \quad 4 - 3 = 1\ \checkmark \]</p>
          <p>Auch ein <b>Vergleich</b> zweier Unbekannter wird zu einer Gleichung. «\(x\) ist dreimal so gross wie \(y\)» heisst \(x = 3y\): Die grössere Grösse steht allein, die kleinere wird vervielfacht. Kontrolle mit Zahlen: \(y = 2\) gibt \(x = 6\), und \(6\) ist dreimal so gross wie \(2\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Höchstens» mit \(\lt\) übersetzen: Dann fehlt die Grenze selbst.</p>
          <p>Bei einer Anzahl kaufmännisch runden: \(23.61\ldots\) wird nicht \(24\), denn \(18 \cdot 24 + 25 = 457\) liegt über 450.</p>
          <p>Ein Zahlenpaar nur in einer der beiden Gleichungen prüfen.</p>
          <p>Einen Vergleich umkehren: «\(x\) ist dreimal so gross wie \(y\)» ist nicht \(3x = y\). Dann wäre \(y\) die grössere Grösse. Setz Zahlen ein.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 17, [
    ('5a', 5, r'Schreib als Ungleichung: (a) Der Druck \(p\) beträgt höchstens 8 bar. (b) Es braucht mindestens 4 Personen (\(n\)). (c) Die Temperatur \(T\) bleibt unter 50 °C. (d) Das Brett ist mehr als 3 m lang (\(l\)). (e) Zeichne zu (d) einen Zahlenstrahl von 0 bis 6, stell die Lösungsmenge dar und schreib sie als Intervall.',
     r'<p>(a) \(p \le 8\) (b) \(n \ge 4\) (c) \(T \lt 50\) (d) \(l \gt 3\)</p><p>(e) \(' + L + r' = \,]3;\ +\infty[\). Die Klammer steht bei \(3\) und wendet sich von der Menge ab: Die Grenze gehört nicht dazu.</p>'
     + strahlbild('>,3', '0,6', 'Zahlenstrahl von 0 bis 6: grüner Strahl ab 3 nach rechts, eckige Klammer bei 3, von der Menge weg offen', strich=1, zahl=1), ''),
    ('5b', 2, r'Abgebildet ist die Lösungsmenge einer Ungleichung. Schreib die Ungleichung und das Intervall auf.',
     r'<p>Die Klammer steht bei \(15\) und öffnet sich zur Menge hin: Die Grenze gehört dazu. \(x \ge 15\), \(' + L + r' = [15;\ +\infty[\).</p>',
     strahlbild('≥,15', '0,30', 'Zahlenstrahl von 0 bis 30, beschriftet in Fünferschritten: grüner Strahl ab 15 nach rechts, eckige Klammer bei 15, zur Menge hin offen', zahl=5)),
    ('5c', 3, r'Ein Lieferwagen hat 1200 kg Nutzlast. Fahrer und Werkzeug wiegen 350 kg, dazu kommen Zementsäcke zu je 40 kg. Stell die Ungleichung auf. Wie viele Säcke \(n\) dürfen höchstens mit?',
     r'<p>\(40n + 350 \le 1200\); \(\mid -350\): \(40n \le 850\); \(\mid :40\): \(n \le 21.25\). Höchstens 21 Säcke. Probe: \(40 \cdot 21 + 350 = 1190 \le 1200\) ✓, mit 22 Säcken wären es 1230 kg.</p>', ''),
    ('5d', 2, r'Ein Lager bestellt 40 Packungen Schrauben: grosse zu 12 CHF (\(x\) Stück) und kleine zu 8 CHF (\(y\) Stück), zusammen für 400 CHF. Stell das Gleichungssystem auf und prüfe, ob \((x \mid y) = (20 \mid 20)\) es löst.',
     r'<p>\(x + y = 40\) und \(12x + 8y = 400\). Probe: \(20 + 20 = 40\) ✓ und \(12 \cdot 20 + 8 \cdot 20 = 240 + 160 = 400\) ✓. Das Paar löst das System.</p><p class="komm">Wie man ein solches Paar findet, zeigt Teilgebiet 2.3.</p>', ''),
    ('5e', 2, r'Ein Paar erfüllt die erste Gleichung eines Systems, die zweite nicht. Ist es eine Lösung des Systems? Begründe am System \(x + y = 10\), \(x - y = 2\) mit dem Paar \((7 \mid 3)\).',
     r'<p>Nein. \(7 + 3 = 10\) ✓, aber \(7 - 3 = 4 \neq 2\). Die Gleichungen eines Systems gelten gleichzeitig: Eine Lösung muss alle erfüllen.</p>', ''),
    ('5f', 3, r'In einer Kiste liegen Schrauben (\(x\) Stück) und Muttern (\(y\) Stück), zusammen 96 Stück. Es sind dreimal so viele Schrauben wie Muttern. Jemand schreibt: «\(x + y = 96\) und \(3x = y\)». Zeig mit einem Zahlenbeispiel, was falsch ist, stell das System richtig auf und prüfe das Paar \((x \mid y) = (72 \mid 24)\).',
     r'<p>\(3x = y\) macht die Muttern zur grösseren Zahl: \(x = 10\) gäbe \(y = 30\), also mehr Muttern als Schrauben. Richtig: \(x + y = 96\) und \(x = 3y\). Probe: \(72 + 24 = 96\) ✓ und \(72 = 3 \cdot 24\) ✓. Das Paar löst das System.</p><p class="komm">Die grössere Grösse steht allein, die kleinere wird vervielfacht.</p>', ''),
])
k5 = kapitel(5, 'ungleichung', 'Ungleichung und Gleichungssystem formulieren', 40,
             r'Du übersetzt Signalwörter wie «höchstens» und «mindestens» in eine Ungleichung, löst sie in einfachen Fällen (mit positiven Zahlen), stellst ihre Lösungsmenge am Zahlenstrahl dar und formulierst zu zwei Unbekannten ein Gleichungssystem, dessen Lösung du mit der Probe bestätigst.',
             ('g2-1-lp-ungleichung', 'Ungleichung und Gleichungssystem aufstellen'),
             sim5, ('g2-1-lp-kontrolle-ungleichung', 'Kontrollfragen zu Ungleichung und Gleichungssystem'),
             fest5, [uebung('signalwort', 'Signalwort → Zeichen'), uebung('anzahl', 'Wie viele höchstens, wie viele mindestens?'), uebung('system', 'System aufstellen, Paar prüfen')],
             auf5, f'<a href="{TA}#ungleichungen-formulieren">Themenseite 2.1, Ungleichungen formulieren</a> und <a href="{TA}#formulieren">Sachverhalte formulieren (Gleichungssystem)</a>', komp='K1')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 1.1–1.4</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Einen Termwert berechnen, mit negativen Zahlen und Wurzeln rechnen, Terme vereinfachen, Zahlenmengen und Intervalle. Wenn das wackelt: <a href="../grundlagen/g1-1-grundlagen.html">Teilgebiet 1.1</a>, <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet 1.2, Zahlen</a> und <a href="../grundlagen/g1-3-algebraische-terme.html">Teilgebiet 1.3, Algebraische Terme</a>.</p>
      ''' + clipkarte('g1-2-zahlenmengen', 'Zahlenmengen: ℕ, ℤ, ℚ und ℝ') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Berechne den Wert von \(3x - 7\) für \(x = 4\) und für \(x = -2\).',
     r'<p>\(3 \cdot 4 - 7 = 5\); \(3 \cdot (-2) - 7 = -13\).</p><p class="komm">Einsetzen ist die Probe in Kapitel 1.</p>', ''),
    ('0b', 2, r'Berechne: \((-3)^2\); \(-3^2\); \(\sqrt{49}\).',
     r'<p>\(9\); \(-9\); \(7\).</p><p class="komm">Die Wurzel ist nie negativ: wichtig in Kapitel 3.</p>', ''),
    ('0c', 2, r'Vereinfache: \(5x + 3 - 2x + 4\); \(2(x + 3) - x\).',
     r'<p>\(3x + 7\); \(2x + 6 - x = x + 6\).</p>', ''),
    ('0d', 2, r'Zu welchen der Mengen \(\mathbb{N}\), \(\mathbb{Z}\), \(\mathbb{Q}\), \(\mathbb{R}\) gehören \(7\), \(-3\) und \(2.5\)?',
     r'<p>\(7\): zu allen vier. \(-3\): zu \(\mathbb{Z}\), \(\mathbb{Q}\), \(\mathbb{R}\). \(2.5\): zu \(\mathbb{Q}\) und \(\mathbb{R}\).</p><p class="komm">Die Grundmenge in Kapitel 1.</p>', ''),
    ('0e', 2, r'Schreib als Intervall: alle \(x\) mit \(x \ge 4\); alle \(x\) mit \(x \lt 10\).',
     r'<p>\([4;\ +\infty[\); \(]-\infty;\ 10[\).</p><p class="komm">Lösungsmengen von Ungleichungen in Kapitel 5.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Teilgebiete, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/gleichungen-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 2.1 · Kapitel 1–5</span><span class="zeit">≈ 30 min · 30 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Der Taschenrechner ist erlaubt, nötig ist er nicht.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>27 – 30 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>21 – 26 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>14 – 20 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 13 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2, G3, G4 → 2; G5, G6, G7 → 3; G8 → 4; G9, G10 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g2-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/gleichungen-grundlagen.html">Lernpfad 2.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Gleichungen: Grundlagen, Version 1.1 (25.12.2026, nach der unabhängigen Prüfung). Gebaut aus scripts/lp/gleichungen-grundlagen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst und Umformer vom Leitprogramm
     Lineare Gleichungen (GF 2.2a), dessen Vorgänger im Lernweg dieses Leitprogramm ist.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 2.1 «Grundlagen» — Kompetenzen wörtlich wie in der RLP-Box der Themenseite
     grundlagen/g2-1-grundlagen.html (im RLP ohne Vermerk «auch ohne Hilfsmittel»):
       K1  «gegebene Sachverhalte im technischen Kontext als Gleichung, Ungleichung oder Gleichungssystem formulieren»
       K2  «algebraische Äquivalenz erklären und anwenden»
       K3  «den Typ einer Gleichung bestimmen und beim Lösen entsprechend beachten, Lösungs- und Umformungsmethoden
            zielführend einsetzen sowie Lösungen überprüfen»

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 | — | 4 (Gleichung), 5 (Ungleichung, Gleichungssystem) | 4a–4f, 5a–5f | G8, G9, G10
       K2 | — | 2 | 2a–2f | G2, G3, G4
       K3 | — | 1 (Lösung, Probe), 3 (Typ, Lösungsweg, Scheinlösung) | 1a–1f, 3a–3f | G1, G5, G6, G7
     Der RLP verlangt hier nichts «ohne Hilfsmittel»; alle Zahlen sind trotzdem so gewählt, dass es ohne Rechner geht.

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | 1.1–1.4 | g1-2-zahlenmengen (Themenseite 1.2) | — | — | — | 10
       1 | Gleichung, Lösung, Lösungsmenge, Grundmenge, Probe | K3 | g2-1-lp-gleichung, -kontrolle-gleichung | Waage mit Regler x, 6 Aufgaben | 4x + 3 = 15 (Einstieg, Werkstatt-Waage); Probe an 7x − 6 = 3x + 10 (eigenes Beispiel: 5x − 7 = 2x + 8 der Themenseite ist das Musterbeispiel des Leitprogramms 2.2a) | nur eine Seite ausrechnen, −3² statt (−3)² | 40
       2 | äquivalent, vier Äquivalenzumformungen, was keine ist | K2 | g2-1-lp-aequivalenz, -kontrolle-aequivalenz | Umformer mit Waage, 6 Aufgaben | 4x + 3 = 15 ⟺ 4x = 12 ⟺ x = 3 (Clip), 5x + 4 = 19 (Festhalten); x + 1 = 5 mal (x − 3) (Häufiger Fehler) | einseitig umformen, mal 0, quadrieren | 40
       3 | Typ bestimmen, erster Schritt, Definitionsmenge, Scheinlösung | K3 | g2-1-lp-typen, -kontrolle-typen | Umformer «Typ, Schritt, Probe», 6 Aufgaben | Typentabelle (3x + 5 = 14, x² − 5x + 6 = 0, 2/(x − 1) = 4), drei Phasen | Kandidat ungeprüft übernehmen | 40
       4 | Sachverhalt als Gleichung | K1 | g2-1-lp-formulieren, -kontrolle-formulieren | Ansatz-Baukasten (Umformer), 5 Aufgaben | Mietkosten 12t + 50 = 170 (Formulieren) | fest und pro Einheit vertauscht | 40
       5 | Sachverhalt als Ungleichung und als Gleichungssystem | K1 | g2-1-lp-ungleichung, -kontrolle-ungleichung | Zahlenstrahl, 8 Aufgaben | Aufzug 75n ≤ 600, Gerüst 18n + 25 ≤ 450, Werkstücke a + b = 7 und a − b = 1 | «höchstens» mit <, Anzahl aufrunden, Vergleich umkehren (3x = y statt x = 3y) | 40
       Gesamttest | 30
     Zeiten: 10 + 40 + 40 + 40 + 40 + 40 + 30 = 240 min (≈ 5⅓ Lektionen à 45 min). Clips: 10 eigene + 1 der Themenseite 1.2.
     Punkte: Vortest 10, Kapitel 13 · 13 · 14 · 13 · 17, Gesamttest 30 (A 3, B 8, C 7, D 12).

     Kern: K1–K3 wie oben. Vertiefung: keine eigene; die Kandidaten-Probe an quadratischen Gleichungen (Kapitel 1 und 3)
     bereitet 2.2b vor, ohne zu lösen.
     Bewusst weggelassen:
       – der Vorzeichenkipp beim Multiplizieren oder Dividieren einer Ungleichung mit einer negativen Zahl
         (→ Leitprogramm 2.2a). Ungleichungen werden hier aufgelöst, aber nur mit positiven Faktoren; die Regel
         dazu steht ausdrücklich im Clip (Szene «Gerüst») und im Festhalten 5. Kein negativer Faktor, nirgends.
       – Lösungsverfahren für quadratische Gleichungen (→ 2.2b), Gleichungssysteme lösen (→ 2.3): Hier wird nur
         formuliert und mit der Probe geprüft.
       – längere Textaufgaben nach Typ (Mischen, Verteilen, Zins → 2.M Modellieren).
       – Bruch- und Wurzelgleichungen über die einfachsten Fälle hinaus (ein Bruch bzw. eine Wurzel, linearer Rest):
         Das Wurzelbeispiel der Themenseite, √(x + 3) = x − 1, führt auf eine quadratische Gleichung und dient hier
         nur zum Bestimmen des Typs, nie zum Lösen.
       – TI-30X (num-solv): Clip der Themenseite.

     Konventionen wie auf der Themenseite: 𝕃 mit Strichpunkt, leere Menge {}, Grundmenge 𝔾, Definitionsmenge 𝔻,
     «äquivalent» mit ⟺, Umformung rechts neben der Zeile («| −3»), Zahlenpaar (a | b), Intervalle ]a; b[.
     Bewusst genauer als die Themenseite:
       – «mal 0»: Die Themenseite schreibt, die Lösungsmenge ändere sich. Das gilt nicht immer (hat die Gleichung
         schon 𝕃 = ℝ, bleibt sie). Hier heisst es: Aus x = 1 wird 0 = 0, wahr für jede Zahl; die Umformung lässt sich
         nicht rückgängig machen.
       – Am Zahlenstrahl steht an der Grenze dieselbe Klammer wie in der Intervallschreibweise (STYLEGUIDE §2.7),
         kein gefüllter oder hohler Punkt.
     Farben: Gleichung, linke Seite und Kisten blau; Umformung, rechte Seite und Grenze orange; Lösungen grün;
     Fehler und Scheinlösung rot; Gewichte Tinte.

     Muster je Kapitel: ① Einführungsclip → ② Simulation (Kapitel 1, 5) bzw. Umformer (Kapitel 2–4) mit Aufgabenleiste
     → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und
     Bewertungspaket nur als PDF aus LaTeX (downloads/leitprogramme/gleichungen-grundlagen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Gleichungen: Grundlagen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 240 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 2.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Gleichung und Probe</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Äquivalenzumformungen</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Typ und Lösungsweg</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Gleichung aufstellen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Ungleichung und System</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 und 5 ziehst du am Regler und löst die Aufgaben der Leiste. In Kapitel 2–4 wählst du im Umformer jeden Schritt selbst und gibst am Schluss die Lösungsmenge ein — er zeigt ✓, wenn sie stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 2.1 (Grundlagen):</p>
        <ul>
          <li><b>K1</b> gegebene Sachverhalte im technischen Kontext als Gleichung, Ungleichung oder Gleichungssystem formulieren — Kapitel 4 und 5</li>
          <li><b>K2</b> algebraische Äquivalenz erklären und anwenden — Kapitel 2</li>
          <li><b>K3</b> den Typ einer Gleichung bestimmen und beim Lösen entsprechend beachten, Lösungs- und Umformungsmethoden zielführend einsetzen sowie Lösungen überprüfen — Kapitel 1 und 3</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in den folgenden Teilgebieten: lineare Gleichungen und Ungleichungen systematisch lösen (2.2a), quadratische Gleichungen lösen (2.2b), Gleichungssysteme lösen (2.3), längere Textaufgaben (2.M).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Gleichungen: Grundlagen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (25.12.2026): Vorwissen 10 · K1 40 · K2 40 · K3 40 · K4 40 · K5 40 · Gesamttest 30 = 240 min
assert 10 + 40 + 40 + 40 + 40 + 40 + 30 == 240
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
