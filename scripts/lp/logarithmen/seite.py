"""Baut leitprogramme/logarithmen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/logarithmen/seite.py

Leitprogramm zur Themenseite SP 1.3 (schwerpunkt/s1-3-logarithmen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/terme-strukturen.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-logarithmen-thema, lp-logarithmen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/logarithmen.html'
NAME = 'Logarithmen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/terme-strukturen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Struktur-Blick auf Terme</title>' in alt
    alt = alt.replace('<title>Leitprogramm Struktur-Blick auf Terme</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-terme-strukturen-', 'lp-logarithmen-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Terme und Strukturen', '\n/* ════════ Logarithmen'):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Struktur-Blick'),
                    alt.find('<script>\n/* Leitprogramm Logarithmen')) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Logarithmen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Struktur-Blick auf Terme.
   Farben: Basis blau, Exponent (= Wert des Logarithmus) orange, Argument (Potenz) grün, Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:540px}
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
/* Übungen: Zahlenfelder */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:11em;max-width:100%}
.ue-eingabe input.ue-schmal{width:5.2em}
.ue-aufgabe{line-height:2}
.ue-aufgabe code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
/* Umformer: Verlauf wie im Heft — Term links, die Regel rechts daneben. */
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
.um-warte{color:var(--tinte-2)}
/* Am Handy steht die Regel unter ihrer Zeile: Neben der Zeile bliebe der Formel zu wenig Platz, und die Seite
   verkleinert zu breite Formeln auf die Spaltenbreite (Prüfung 25.12.2026: Ziffern 6 px hoch). */
@media(max-width:640px){
  .uf-verlauf{grid-template-columns:minmax(0,1fr);gap:2px 0}
  .uf-zeile{display:block;margin:0 0 8px}
  .uf-gl{display:block;overflow-x:auto;max-width:100%}
  .uf-op{display:block;margin:1px 0 0}
  .uf-op:empty{display:none}
}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)}
.sim-formel .tx-rot{color:var(--rot)}
/* Potenz-Leiter (Kapitel 1) */
.pl-t{font-family:var(--sans);font-size:13px;fill:var(--tinte)}
.pl-basis{fill:var(--blau);white-space:pre}
.pl-holm{stroke:var(--tinte-2);stroke-width:2.5;stroke-linecap:round}
.pl-sprosse{stroke:var(--tinte-2);stroke-width:2}
.pl-sprosse.an{stroke:var(--orange);stroke-width:6}
.pl-exp{fill:var(--orange)} .pl-pot{fill:var(--gruen)}
.pl-exp.an,.pl-pot.an{font-weight:700;font-size:15px}
.pl-klein{font-size:11px;font-weight:400}
/* Einschachteln (Kapitel 2) und Skala des Rechenschiebers (Kapitel 3) */
.es-achse{stroke:var(--tinte);stroke-width:2}
.es-strich{stroke:var(--tinte-2);stroke-width:1.5}
.es-t{font-family:var(--sans);font-size:13px;fill:var(--tinte)}
.es-zahl{fill:var(--gruen)}
.es-ziel{fill:var(--gruen)}
.es-zielt{fill:var(--gruen);font-weight:700}
.es-punkt{fill:var(--orange);stroke:var(--karte);stroke-width:2}
.rs-modus{font-family:var(--sans);font-size:.88rem;margin:2px 0 6px}
.rs-pfeil{stroke-width:4;stroke-linecap:round;stroke:var(--orange)}
.rs-spitze{fill:var(--orange);stroke:none}
.rs-pfeil.p2{stroke-dasharray:1 7}
.rs-lot{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:3 3}
.rs-zahl{fill:var(--gruen)} .rs-lg{fill:var(--orange);paint-order:stroke;stroke:var(--karte);stroke-width:4px;stroke-linejoin:round}
#s5-c{accent-color:var(--tinte-2)}
.rs-ziel{fill:var(--gruen);stroke:var(--karte);stroke-width:2}
.rs-rot{fill:var(--rot)} .rs-rott{fill:var(--rot);font-weight:700}
.rs-rotlot{stroke:var(--rot);stroke-width:1.2;stroke-dasharray:3 3}
/* Am Handy ist das Bild schmaler als sein Koordinatenraster: grössere Schrift, damit sie lesbar bleibt. */
@media(max-width:560px){.pl-t,.es-t{font-size:17px} .pl-exp.an,.pl-pot.an{font-size:19px} .pl-klein{font-size:14px}}
/* Basiswechsel (Kapitel 5) */
.bw-z{fill:var(--gruen-hell);stroke:var(--gruen);stroke-width:2}
.bw-n{fill:var(--blau-hell);stroke:var(--blau);stroke-width:2}
.bw-z-t{fill:var(--gruen);font-weight:600} .bw-n-t{fill:var(--blau);font-weight:600}
.bw-q{fill:var(--orange);font-weight:700}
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


ZAHLEN = ('<p class="eingabehilfe">Hier tippst du nur Zahlen, ohne Taschenrechner. Brüche schreibst du mit Schrägstrich: '
          '<code>1/8</code>, <code>-3/2</code>. Ein richtiger Bruch zählt auch ungekürzt; die gekürzte Form steht dann dabei.</p>')
ZAHLEN5 = ('<p class="eingabehilfe">Brüche schreibst du mit Schrägstrich: <code>3/2</code>. Den Taschenrechner brauchst du nur '
           'in der Übung «Mit dem Taschenrechner»; dort rundest du auf zwei Dezimalen.</p>')


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, hilfe, uebungen, aufgaben, mehr, komp, zusatz=''):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 1.3 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
{zusatz}
      <p class="phase"><span>④</span> Üben mit Rückmeldung</p>
      {hilfe}
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


def regler(sid, p, akz, label, lo, hi, start, wert):
    return (f'<div class="sl-grp{" " + akz if akz else ""}"><label for="{sid}-{p}">{label}</label>'
            f'<input type="range" id="{sid}-{p}" data-p="{p}" min="{lo}" max="{hi}" step="1" value="{start}">'
            f'<span class="sl-val" data-v="{p}">{wert}</span></div>')


TS = '../schwerpunkt/s1-3-logarithmen.html'
LP_ZW = 'zehnerpotenzen-quadratwurzeln.html'
# Leitprogramm SP 1.2 (Potenzen und Wurzeln): verlinkt, sobald es die Seite gibt — sonst die Themenseite.
if os.path.exists(R + 'leitprogramme/potenzen-wurzeln.html'):
    PW2 = 'Leitprogramm <a href="potenzen-wurzeln.html#k2">Potenzen und Wurzeln</a>, Kapitel 2 und 3'
else:
    PW2 = 'Themenseite <a href="../schwerpunkt/s1-2-potenzen.html">1.2 Potenzen und Wurzeln</a>'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 1.4 · SP 1.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Ein Logarithmus ist ein Exponent. Darum brauchst du hier die Potenzen: ganze, negative und gebrochene Exponenten und die Potenzgesetze. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('g1-4-potenzgesetze', 'Potenzen: die fünf Gesetze, je an einem Beispiel') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Berechne ohne Taschenrechner: \(2^6\), \(10^{-3}\), \(5^0\) und \(\left(\tfrac{1}{2}\right)^{-2}\).',
     r'<p>\(2^6 = 64\); \(10^{-3} = \tfrac{1}{1000} = 0.001\); \(5^0 = 1\); \(\left(\tfrac{1}{2}\right)^{-2} = 2^2 = 4\).</p><p class="komm">Unsicher? Leitprogramm <a href="@LPZW@#k1">Zehnerpotenzen und Quadratwurzeln</a>, Kapitel 1 und 2.</p>', ''),
    ('0b', 2, r'Schreib als eine einzige Potenz: \(3^4 \cdot 3^2\), \(\left(2^3\right)^4\) und \(10^7 : 10^2\).',
     r'<p>\(3^{4+2} = 3^6\); \(2^{3 \cdot 4} = 2^{12}\); \(10^{7-2} = 10^5\).</p><p class="komm">Unsicher? Leitprogramm <a href="@LPZW@#k2">Zehnerpotenzen und Quadratwurzeln</a>, Kapitel 2 (Potenzgesetze).</p>', ''),
    ('0c', 2, r'Berechne ohne Taschenrechner: \(9^{\frac{1}{2}}\), \(8^{\frac{1}{3}}\) und \(16^{\frac{3}{4}}\).',
     r'<p>\(9^{\frac{1}{2}} = \sqrt{9} = 3\); \(8^{\frac{1}{3}} = \sqrt[3]{8} = 2\); \(16^{\frac{3}{4}} = \left(\sqrt[4]{16}\right)^3 = 2^3 = 8\).</p><p class="komm">Unsicher? @PW2@.</p>', ''),
    ('0d', 2, r'Schreib als Potenz von \(10\): \(0.0001\), \(1\,000\,000\) und \(\sqrt{10}\).',
     r'<p>\(0.0001 = 10^{-4}\); \(1\,000\,000 = 10^6\); \(\sqrt{10} = 10^{\frac{1}{2}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="@LPZW@#k1">Zehnerpotenzen und Quadratwurzeln</a>, Kapitel 1; für die Wurzel: @PW2@.</p>', ''),
    ('0e', 2, r'Schreib als Potenz von \(2\): \(32\), \(\tfrac{1}{8}\) und \(\sqrt{2}\).',
     r'<p>\(32 = 2^5\); \(\tfrac{1}{8} = 2^{-3}\); \(\sqrt{2} = 2^{\frac{1}{2}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="@LPZW@#k2">Zehnerpotenzen und Quadratwurzeln</a>, Kapitel 2; für die Wurzel: @PW2@.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1" aria-label="Potenz-Leiter: zu jeder Sprosse gehören ein Exponent und eine Potenz">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Leiter mit neun Sprossen: oben die Exponenten von minus 3 bis 5, unten die Potenzen der gewählten Basis"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          ''' + regler('s1', 'a', 'akz-blau', 'Basis <span class="var">a</span>', 1, 10, 2, '2') + '''
          ''' + regler('s1', 'x', 'akz-orange', 'Exponent <span class="var">x</span>', -3, 5, 1, '1') + '''
        </div>
        <figcaption>Oben stehen die Exponenten, unten die Potenzen. Der blaue Regler wählt die Basis (ganz links \\(\\tfrac{1}{2}\\), dann \\(2\\) bis \\(10\\)), der orange die Sprosse. Die Zeile darunter zeigt dieselbe Aussage als Potenz und als Logarithmus.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Der Logarithmus ist ein Exponent</div>
          <p><b>Definition:</b> Der Logarithmus von \(b\) zur Basis \(a\) ist der Exponent, mit dem man \(a\) potenzieren muss, um \(b\) zu erhalten.</p>
          <p>\[ a^x = b \iff x = \log_a(b) \]</p>
          <p><b>Bedingungen:</b> \(a \gt 0\), \(a \neq 1\) und \(b \gt 0\). Die Zahl \(a\) heisst <b>Basis</b>, die Zahl \(b\) in der Klammer <b>Argument</b>.</p>
          <p><b>Die Frage dahinter:</b> «Basis hoch was gibt das Argument?»</p>
          <p>\[ 2^5 = 32 \iff \log_2(32) = 5 \]</p>
          <p>Beide Zeilen sagen dasselbe. Die Potenzgleichung fragt nach dem Ergebnis, die Logarithmusgleichung nach dem Exponenten.</p>
          <p><b>Zwei Werte für jede Basis:</b> \(\log_a(1) = 0\), denn \(a^0 = 1\). Und \(\log_a(a) = 1\), denn \(a^1 = a\).</p>
          <p><b>Der Wert darf negativ sein:</b> \(\log_2\!\left(\tfrac{1}{4}\right) = -2\), denn \(2^{-2} = \tfrac{1}{4}\). Argumente zwischen \(0\) und \(1\) haben bei einer Basis über \(1\) einen negativen Logarithmus.</p>
          <p><b>Basis zwischen \(0\) und \(1\):</b> Auch sie ist erlaubt, nur kehrt sich das Vorzeichen um. \(\log_{\frac{1}{2}}(8) = -3\), denn \(\left(\tfrac{1}{2}\right)^{-3} = 2^3 = 8\). Und \(\log_{\frac{1}{2}}\!\left(\tfrac{1}{4}\right) = 2\), denn \(\left(\tfrac{1}{2}\right)^2 = \tfrac{1}{4}\). Bei einer solchen Basis haben Argumente über \(1\) einen negativen Logarithmus und Argumente zwischen \(0\) und \(1\) einen positiven.</p>
          <p class="komm">Warum die Bedingungen? Eine Potenz mit positiver Basis ist immer positiv: \(2^x \gt 0\) für jedes \(x\). Darum gibt es \(\log_2(0)\) und \(\log_2(-4)\) nicht. Und \(1^x = 1\) für jedes \(x\): Mit der Basis \(1\) erreicht man keine andere Zahl.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Dividieren statt nach dem Exponenten fragen: \(\log_2(8)\) ist \(3\), nicht \(8 : 2 = 4\). Die Frage heisst «\(2\) hoch was gibt \(8\)?».</p>
          <p>Basis und Argument vertauschen: \(\log_2(8) = 3\), aber \(\log_8(2) = \tfrac{1}{3}\).</p>
          <p>Negativer <b>Wert</b> und negatives <b>Argument</b> verwechseln: \(\log_2\!\left(\tfrac{1}{4}\right) = -2\) ist in Ordnung. \(\log_2(-4)\) gibt es nicht.</p>
          <p>\(\log_a(1)\) für \(1\) halten: \(a^0 = 1\), also ist \(\log_a(1) = 0\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 3, r'Übersetze. Als Logarithmusgleichung: \(5^4 = 625\) und \(3^{-3} = \tfrac{1}{27}\). Als Potenzgleichung: \(\log_2(128) = 7\).',
     r'<p>\(\log_5(625) = 4\); \(\log_3\!\left(\tfrac{1}{27}\right) = -3\); \(2^7 = 128\).</p><p class="komm">Die Basis bleibt die Basis. Der Exponent ist der Wert des Logarithmus.</p>', ''),
    ('1b', 3, r'Bestimme ohne Taschenrechner: \(\log_9(81)\), \(\log_8(1)\) und \(\log_{\frac{1}{3}}(9)\).',
     r'<p>\(\log_9(81) = 2\), denn \(9^2 = 81\). \(\log_8(1) = 0\), denn \(8^0 = 1\). \(\log_{\frac{1}{3}}(9) = -2\), denn \(\left(\tfrac{1}{3}\right)^{-2} = 3^2 = 9\).</p><p class="komm">Die Basis \(\tfrac{1}{3}\) liegt zwischen \(0\) und \(1\): Für ein Argument über \(1\) braucht es einen negativen Exponenten.</p>', ''),
    ('1c', 2, r'Bestimme die Unbekannte: \(\log_a(121) = 2\) und \(\log_3(b) = 6\).',
     r'<p>\(a^2 = 121\), also \(a = 11\). Die zweite Lösung \(-11\) der Gleichung \(a^2 = 121\) scheidet aus: Eine Basis ist positiv.</p><p>\(b = 3^6 = 729\).</p>', ''),
    ('1d', 2, r'In einem Heft steht: «\(\log_4(-16) = -2\)». Was stimmt daran nicht? Welches Argument gehört bei der Basis \(4\) zum Wert \(-2\)?',
     r'<p>Ein Logarithmus hat nur positive Argumente: \(4^x\) ist für jedes \(x\) positiv, \(-16\) wird nie erreicht. \(\log_4(-16)\) gibt es nicht.</p><p>Zum Wert \(-2\) gehört \(4^{-2} = \tfrac{1}{16}\): \(\log_4\!\left(\tfrac{1}{16}\right) = -2\).</p><p class="komm">Ein negativer Exponent macht die Potenz klein, nicht negativ.</p>', ''),
    ('1e', 3, r'Eine Bakterienkultur verdoppelt sich jede Stunde. Aus einem Bakterium sind nach \(t\) Stunden \(2^t\) geworden. Nach wie vielen Stunden sind es \(512\)? Schreib \(t\) als Logarithmus und bestimme den Wert.',
     r'<p>\(2^t = 512\) heisst \(t = \log_2(512)\).</p><p>Verdoppeln: \(2, 4, 8, 16, 32, 64, 128, 256, 512\). Das sind neun Schritte: \(2^9 = 512\), also \(t = 9\). Nach \(9\) Stunden.</p>', ''),
])
k1 = kapitel(1, 'exponent', 'Der Logarithmus: der gesuchte Exponent', 40,
             r'Du übersetzt eine Potenzgleichung in eine Logarithmusgleichung und zurück, bestimmst Logarithmen mit ganzzahligem Wert im Kopf und begründest, für welche Basen und Argumente es einen Logarithmus gibt.',
             ('s1-3-lp-exponent', 'Der Logarithmus: der gesuchte Exponent'), sim1,
             ('s1-3-lp-kontrolle-exponent', 'Kontrollfragen: der gesuchte Exponent'),
             fest1, ZAHLEN, [uebung('uebersetzen', 'Potenz und Logarithmus übersetzen'), uebung('log-ganz', 'Logarithmus im Kopf'),
                             uebung('unbekannte', 'Basis oder Argument gesucht')],
             auf1, '<a href="@TS@#einstieg">Themenseite 1.3, Einstieg</a> und <a href="@TS@#definition">Definition</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2" aria-label="Einschachteln: einen Logarithmus zwischen zwei Exponenten einschliessen">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Streifen zwischen zwei aufeinanderfolgenden Potenzen der Basis, mit einer Marke für das Argument und einem Punkt für die eingestellte Potenz"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          ''' + regler('s2', 'n', 'akz-orange', 'ganze Schritte', -3, 6, 0, '0') + '''
          ''' + regler('s2', 'z', 'akz-orange', 'Zehntel', 0, 9, 0, '0') + '''
        </div>
        <figcaption>Basis und Argument gibt die Aufgabe vor. Der Streifen reicht von einer Potenz der Basis bis zur nächsten; die Striche dazwischen sind die Zehntel des Exponenten. Die grüne Marke ist das Argument, der orange Punkt die Potenz mit dem eingestellten Exponenten.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Logarithmen ohne Rechner</div>
          <p><b>Das Argument als Potenz der Basis schreiben.</b> Dann steht der Logarithmus da:</p>
          <p>\[ \log_a(a^n) = n \qquad (a \gt 0,\ a \neq 1) \]</p>
          <p>\(\log_5(125) = \log_5(5^3) = 3\). Das gilt für jeden Exponenten \(n\), auch für negative und gebrochene.</p>
          <p><b>Wurzeln sind gebrochene Exponenten:</b> \(\log_9(3) = \tfrac{1}{2}\), denn \(9^{\frac{1}{2}} = \sqrt{9} = 3\). \(\log_8(2) = \tfrac{1}{3}\), denn \(8^{\frac{1}{3}} = \sqrt[3]{8} = 2\).</p>
          <p><b>Zehnerlogarithmus:</b> Für die Basis \(10\) schreibt man kurz \(\lg\).</p>
          <p>\[ \lg(b) = \log_{10}(b) \qquad (b \gt 0) \]</p>
          <p>\(\lg(100\,000) = \lg(10^5) = 5\) und \(\lg(0.01) = \lg(10^{-2}) = -2\).</p>
          <p><b>Einschachteln:</b> Ist das Argument keine Potenz der Basis, liegt der Logarithmus zwischen zwei Exponenten. Aus \(16 \lt 20 \lt 32\), also \(2^4 \lt 20 \lt 2^5\), folgt \(4 \lt \log_2(20) \lt 5\).</p>
          <p><b>Hin und zurück:</b> Potenzieren und Logarithmieren mit derselben Basis heben sich auf.</p>
          <p>\[ a^{\log_a(b)} = b \quad (b \gt 0) \qquad \log_a(a^x) = x \]</p>
          <p>Beides gilt für \(a \gt 0\), \(a \neq 1\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Stellen statt Nullen zählen: \(\lg(1000) = 3\), nicht \(4\). \(1000 = 10^3\).</p>
          <p>Bei Dezimalzahlen falsch zählen: \(0.01 = 10^{-2}\), also \(\lg(0.01) = -2\). Der Exponent sagt, an welcher Stelle nach dem Punkt die \(1\) steht.</p>
          <p>Die Wurzel als Wert nehmen: \(\log_9(3)\) ist nicht \(3\). Gesucht ist der Exponent \(\tfrac{1}{2}\).</p>
          <p>Beim Einschachteln die Mitte nehmen: \(24\) liegt genau in der Mitte zwischen \(16\) und \(32\), aber \(\log_2(24) \approx 4.58\) und nicht \(4.5\). Zwischen zwei Sprossen wächst die Potenz nicht gleichmässig.</p>
          <p>Einschachteln mit Runden verwechseln: Aus \(2.8 \lt \log_5(100) \lt 2.9\) folgt nicht, dass \(2.8\) der gerundete Wert ist. Es ist \(\log_5(100) \approx 2.86\), auf eine Dezimale gerundet also \(2.9\). Die untere Grenze ist der abgeschnittene Wert.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Bestimme ohne Taschenrechner: \(\log_6(216)\), \(\log_2\!\left(\tfrac{1}{32}\right)\) und \(\log_7\!\left(\sqrt{7}\right)\).',
     r'<p>\(216 = 6^3\): \(\log_6(216) = 3\). \(\tfrac{1}{32} = 2^{-5}\): \(\log_2\!\left(\tfrac{1}{32}\right) = -5\). \(\sqrt{7} = 7^{\frac{1}{2}}\): \(\log_7\!\left(\sqrt{7}\right) = \tfrac{1}{2}\).</p>', ''),
    ('2b', 3, r'Bestimme ohne Taschenrechner: \(\lg(1\,000\,000)\), \(\lg(0.1)\) und \(\lg\!\left(\sqrt{10}\right)\).',
     r'<p>\(\lg(10^6) = 6\); \(\lg(10^{-1}) = -1\); \(\lg\!\left(10^{\frac{1}{2}}\right) = \tfrac{1}{2}\).</p>', ''),
    ('2c', 2, r'Zwischen welchen zwei aufeinanderfolgenden ganzen Zahlen liegen \(\log_2(100)\) und \(\lg(350)\)? Begründe mit Potenzen.',
     r'<p>\(2^6 = 64 \lt 100 \lt 128 = 2^7\): \(6 \lt \log_2(100) \lt 7\).</p><p>\(10^2 = 100 \lt 350 \lt 1000 = 10^3\): \(2 \lt \lg(350) \lt 3\).</p>', ''),
    ('2d', 2, r'Vereinfache ohne Taschenrechner: \(3^{\log_3(7)}\) und \(\log_5\!\left(5^{-4}\right)\).',
     r'<p>\(3^{\log_3(7)} = 7\): \(\log_3(7)\) ist gerade der Exponent, mit dem aus \(3\) die Zahl \(7\) wird.</p><p>\(\log_5\!\left(5^{-4}\right) = -4\).</p>', ''),
    ('2e', 2, r'In der Chemie ist der pH-Wert einer Lösung festgelegt als \(\text{pH} = -\lg(c)\). Dabei ist \(c\) der Zahlenwert der Konzentration der Oxonium-Ionen in Mol pro Liter. Bestimme den pH-Wert für \(c = 10^{-5}\) und für \(c = 0.0001\).',
     r'<p>\(c = 10^{-5}\): \(\text{pH} = -\lg(10^{-5}) = -(-5) = 5\).</p><p>\(c = 0.0001 = 10^{-4}\): \(\text{pH} = -(-4) = 4\).</p><p class="komm">Zehnmal mehr Oxonium-Ionen senken den pH-Wert um \(1\).</p>', ''),
])
k2 = kapitel(2, 'ohne-rechner', 'Logarithmen ohne Rechner bestimmen', 40,
             r'Du bestimmst Logarithmen, deren Argument eine Potenz oder eine Wurzel der Basis ist, liest Zehnerlogarithmen an den Nullen ab und schachtelst jeden anderen Logarithmus zwischen zwei Zahlen ein.',
             ('s1-3-lp-ohne-rechner', 'Logarithmen ohne Rechner bestimmen'), sim2,
             ('s1-3-lp-kontrolle-ohne-rechner', 'Kontrollfragen: Logarithmen ohne Rechner'),
             fest2, ZAHLEN, [uebung('wurzel-log', 'Wurzeln und gebrochene Werte'), uebung('lg-zehner', 'Zehnerpotenzen und Potenzen der Basis'),
                             uebung('einschachteln', 'Einschachteln')],
             auf2, '<a href="@TS@#definition">Themenseite 1.3, Definition und spezielle Basen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3" aria-label="Rechenschieber: zwei Logarithmen als Pfeile aneinanderlegen">
        <div class="leiste" aria-live="polite"></div>
        <p class="rs-modus"></p>
        <svg role="img" aria-label="Skala, auf der die Zehnerpotenzen in gleichen Abständen stehen; zwei Pfeile mit den Längen lg von u und lg von v"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          ''' + regler('s3', 'u', 'akz-gruen', '<span class="var">u</span>', 0, 15, 1, '2') + '''
          ''' + regler('s3', 'v', 'akz-gruen', '<span class="var">v</span>', 0, 15, 0, '1') + '''
        </div>
        <figcaption>Auf der Skala steht die Zahl \\(z\\) an der Stelle \\(\\lg(z)\\). Der durchgezogene Pfeil hat die Länge \\(\\lg(u)\\), der gepunktete die Länge \\(\\lg(v)\\). Ob multipliziert oder dividiert wird, gibt die Aufgabe vor.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Produkt und Quotient</div>
          <p>Für \(a \gt 0\), \(a \neq 1\) und \(u, v \gt 0\) gilt:</p>
          <p>\[ \log_a(u \cdot v) = \log_a(u) + \log_a(v) \]</p>
          <p>\[ \log_a\!\left(\frac{u}{v}\right) = \log_a(u) - \log_a(v) \]</p>
          <p><b>Der Grund</b> sind die Potenzgesetze. Mit \(u = a^r\) und \(v = a^s\) ist \(u \cdot v = a^{r+s}\): Beim Multiplizieren addieren sich die Exponenten, und Logarithmen sind Exponenten.</p>
          <p><b>Sonderfall Kehrwert:</b> Wegen \(\log_a(1) = 0\) gilt</p>
          <p>\[ \log_a\!\left(\frac{1}{v}\right) = -\log_a(v) \qquad (v \gt 0). \]</p>
          <p><b>In beide Richtungen lesen.</b> Zusammenfassen: \(\log_6(4) + \log_6(9) = \log_6(36) = 2\). Einzeln geht keiner der beiden Logarithmen auf, zusammen schon. Zerlegen: \(\log_2(4 \cdot 8) = \log_2(4) + \log_2(8) = 2 + 3 = 5\).</p>
          <p class="komm">Beide Logarithmen müssen dieselbe Basis haben. \(\log_2(8) + \log_3(9)\) lässt sich nicht zu einem Logarithmus zusammenfassen; ausrechnen geht trotzdem: \(3 + 2 = 5\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Ein Gesetz für die Summe im Argument erfinden: \(\lg(10 + 90) = \lg(100) = 2\). Aber \(\lg(10) + \lg(90) = \lg(900) \approx 2.95\). Für \(\log_a(u + v)\) gibt es kein Gesetz.</p>
          <p>Die Logarithmen multiplizieren: \(\log_2(4 \cdot 8)\) ist \(2 + 3 = 5\), nicht \(2 \cdot 3 = 6\).</p>
          <p>Die Differenz falsch herum lesen: \(\log_3(54) - \log_3(2) = \log_3\!\left(\tfrac{54}{2}\right) = \log_3(27) = 3\). Was abgezogen wird, steht im Nenner.</p>
          <p>Ein einzelner Treffer beweist nichts: \(\lg(2 + 2) = \lg(2) + \lg(2)\) stimmt, weil zufällig \(2 + 2 = 2 \cdot 2\) ist.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Berechne ohne Taschenrechner: \(\log_4(2) + \log_4(8)\), \(\log_5(50) - \log_5(2)\) und \(\lg(250) + \lg(4)\).',
     r'<p>\(\log_4(2 \cdot 8) = \log_4(16) = 2\).</p><p>\(\log_5\!\left(\tfrac{50}{2}\right) = \log_5(25) = 2\).</p><p>\(\lg(250 \cdot 4) = \lg(1000) = 3\).</p>', ''),
    ('3b', 2, r'Schreib als einen einzigen Logarithmus: \(\log_5(6) + \log_5(7)\) und \(\lg(48) - \lg(6)\).',
     r'<p>\(\log_5(6 \cdot 7) = \log_5(42)\); \(\lg\!\left(\tfrac{48}{6}\right) = \lg(8)\).</p>', ''),
    ('3c', 3, r'Gegeben sind \(\lg(2) \approx 0.301\) und \(\lg(7) \approx 0.845\). Berechne damit ohne Taschenrechner: \(\lg(14)\), \(\lg(3.5)\) und \(\lg(70)\).',
     r'<p>\(\lg(14) = \lg(2 \cdot 7) = \lg(2) + \lg(7) \approx 0.301 + 0.845 = 1.146\).</p><p>\(\lg(3.5) = \lg\!\left(\tfrac{7}{2}\right) = \lg(7) - \lg(2) \approx 0.845 - 0.301 = 0.544\).</p><p>\(\lg(70) = \lg(7 \cdot 10) = \lg(7) + \lg(10) \approx 0.845 + 1 = 1.845\).</p>', ''),
    ('3d', 2, r'In einem Heft steht: «\(\lg(20) + \lg(30) = \lg(50)\)». Was ist falsch? Schreib die rechte Seite richtig.',
     r'<p>Aus der Summe zweier Logarithmen wird das <b>Produkt</b> der Argumente, nicht ihre Summe: \(\lg(20) + \lg(30) = \lg(20 \cdot 30) = \lg(600)\).</p><p class="komm">Kontrolle durch Einschachteln: \(\lg(20)\) und \(\lg(30)\) liegen beide zwischen \(1\) und \(2\), die Summe also über \(2\). \(\lg(50)\) liegt unter \(2\).</p>', ''),
    ('3e', 2, r'Prüfe das Produktgesetz an \(\log_4(16 \cdot 64)\): Schreib \(16\), \(64\) und das Produkt als Potenzen von \(4\) und vergleiche die Exponenten.',
     r'<p>\(16 = 4^2\), \(64 = 4^3\), also \(16 \cdot 64 = 4^2 \cdot 4^3 = 4^{2+3} = 4^5\).</p><p>Links: \(\log_4(4^5) = 5\). Rechts: \(\log_4(16) + \log_4(64) = 2 + 3 = 5\). Die Exponenten addieren sich, weil die Potenzen multipliziert werden.</p>', ''),
])
k3 = kapitel(3, 'produkt-quotient', 'Logarithmengesetze: Produkt und Quotient', 40,
             r'Du schreibst den Logarithmus eines Produkts als Summe und den eines Quotienten als Differenz, fasst umgekehrt Summen und Differenzen zu einem Logarithmus zusammen und begründest die Gesetze mit den Potenzgesetzen.',
             ('s1-3-lp-produkt', 'Logarithmengesetze: Produkt und Quotient'), sim3,
             ('s1-3-lp-kontrolle-produkt', 'Kontrollfragen: Produkt und Quotient'),
             fest3, ZAHLEN, [uebung('zusammen-zahl', 'Zusammenfassen und ausrechnen'), uebung('ein-log', 'Ein einziger Logarithmus'),
                             uebung('zerlegen-zahl', 'Mit lg(2) und lg(3) rechnen')],
             auf3, '<a href="@TS@#logarithmengesetze">Themenseite 1.3, Die drei Logarithmengesetze</a> (Gesetze 1 und 2)', komp='K2')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die Potenzregel</div>
          <p>Für \(a \gt 0\), \(a \neq 1\), \(u \gt 0\) und jede reelle Zahl \(k\) gilt:</p>
          <p>\[ \log_a\!\left(u^k\right) = k \cdot \log_a(u) \]</p>
          <p><b>Der Grund:</b> \(\log_2(8^2) = \log_2(8 \cdot 8) = \log_2(8) + \log_2(8) = 2 \cdot \log_2(8)\). Der Exponent zählt, wie oft derselbe Logarithmus addiert wird. Für gebrochene Exponenten gilt dasselbe: \(\lg\!\left(\sqrt{u}\right) + \lg\!\left(\sqrt{u}\right) = \lg(u)\), also ist \(\lg\!\left(\sqrt{u}\right)\) die Hälfte von \(\lg(u)\).</p>
          <p><b>Wurzeln</b> sind Potenzen mit gebrochenem Exponenten: \(\lg\!\left(\sqrt{1000}\right) = \lg\!\left(1000^{\frac{1}{2}}\right) = \tfrac{1}{2} \cdot \lg(1000) = 1.5\).</p>
          <p><b>Zerlegen</b> (von aussen nach innen): zuerst Quotient und Produkt, dann die Exponenten nach vorn. Für \(x, y \gt 0\):</p>
          <p>\[ \lg\!\left(\frac{100\,x^3}{y}\right) = 2 + 3 \cdot \lg(x) - \lg(y) \]</p>
          <p><b>Zusammenfassen</b> (umgekehrt): zuerst jeden Faktor als Exponenten ins Argument, dann Summe und Differenz zu Produkt und Quotient.</p>
          <p>\[ 3 \cdot \log_6(2) + \log_6(27) = \log_6(8 \cdot 27) = \log_6(216) = 3 \]</p>
          <p class="komm">Die Bedingung \(u \gt 0\) braucht es: \(\lg\!\left((-10)^2\right) = \lg(100) = 2\) gibt es, \(2 \cdot \lg(-10)\) nicht.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Exponenten am Argument mit einem Exponenten am Logarithmus verwechseln: \(\lg(x^2) = 2 \cdot \lg(x)\), aber \((\lg(x))^2\) ist etwas anderes. Mit \(x = 1000\): \(\lg(1000^2) = 6\), aber \(3^2 = 9\).</p>
          <p>Den Faktor auf alles beziehen: \(2 \cdot \lg(5) + \lg(4)\) ist nicht \(2 \cdot \lg(5 \cdot 4)\). Richtig: \(\lg(5^2) + \lg(4) = \lg(100) = 2\).</p>
          <p>Einen Faktor im Argument nach vorn ziehen: \(\lg(100\,x)\) ist \(2 + \lg(x)\), nicht \(100 \cdot \lg(x)\). Nach vorn darf nur ein Exponent.</p>
          <p>Den Exponenten auf ein ganzes Produkt beziehen: In \(\lg(100\,x^3)\) gehört die \(3\) nur zu \(x\).</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Berechne ohne Taschenrechner: \(\log_2\!\left(4^7\right)\), \(\lg\!\left(\sqrt{10^5}\right)\) und \(\log_5\!\left(\sqrt[3]{25}\right)\).',
     r'<p>\(7 \cdot \log_2(4) = 7 \cdot 2 = 14\).</p><p>\(\tfrac{1}{2} \cdot \lg(10^5) = \tfrac{1}{2} \cdot 5 = 2.5\).</p><p>\(\tfrac{1}{3} \cdot \log_5(25) = \tfrac{1}{3} \cdot 2 = \tfrac{2}{3}\).</p>', ''),
    ('4b', 3, r'Zerlege so weit wie möglich (\(x, y \gt 0\)): \(\lg(x^2 y)\), \(\log_2\!\left(\dfrac{16x}{y^4}\right)\) und \(\lg\!\left(\dfrac{\sqrt{x}}{100}\right)\).',
     r'<p>\(\lg(x^2 y) = 2 \cdot \lg(x) + \lg(y)\).</p><p>\(\log_2\!\left(\tfrac{16x}{y^4}\right) = \log_2(16) + \log_2(x) - \log_2(y^4) = 4 + \log_2(x) - 4 \cdot \log_2(y)\).</p><p>\(\lg\!\left(\tfrac{\sqrt{x}}{100}\right) = \lg\!\left(x^{\frac{1}{2}}\right) - \lg(100) = \tfrac{1}{2} \cdot \lg(x) - 2\).</p>', ''),
    ('4c', 3, r'Fasse zu einem einzigen Logarithmus zusammen und rechne aus, wo es geht (\(x, y, z \gt 0\)): \(2 \cdot \log_3(6) - \log_3(4)\), \(2 \cdot \lg(x) - 3 \cdot \lg(y) + \tfrac{1}{2} \cdot \lg(z)\) und \(\tfrac{1}{2} \cdot \log_2(36) - \log_2(3)\).',
     r'<p>\(\log_3(6^2) - \log_3(4) = \log_3\!\left(\tfrac{36}{4}\right) = \log_3(9) = 2\).</p><p>\(\lg(x^2) - \lg(y^3) + \lg\!\left(\sqrt{z}\right) = \lg\!\left(\dfrac{x^2 \sqrt{z}}{y^3}\right)\).</p><p>\(\log_2\!\left(\sqrt{36}\right) - \log_2(3) = \log_2\!\left(\tfrac{6}{3}\right) = \log_2(2) = 1\).</p>', ''),
    ('4d', 2, r'In einem Heft steht: «\(\log_5(10^3) - \log_5(8) = 3 \cdot \log_5\!\left(\tfrac{10}{8}\right)\)». Wo steckt der Fehler? Berechne die linke Seite richtig.',
     r'<p>Der Exponent \(3\) gehört nur zu \(10\), nicht zum ganzen Quotienten. Er darf erst nach vorn, wenn er über dem ganzen Argument steht.</p><p>Richtig: \(\log_5(1000) - \log_5(8) = \log_5\!\left(\tfrac{1000}{8}\right) = \log_5(125) = 3\).</p><p class="komm">Die rechte Seite im Heft wäre \(3 \cdot \log_5(1.25) \approx 0.42\): viel zu klein.</p>', ''),
    ('4e', 2, r'Der Schallpegel ist \(L = 10 \cdot \lg\!\left(\dfrac{I}{I_0}\right)\) Dezibel; \(I\) ist die Schallintensität, \(I_0\) ein fester Bezugswert. Um wie viele Dezibel steigt der Pegel, wenn sich die Intensität verdoppelt? Rechne mit \(\lg(2) \approx 0.301\).',
     r'<p>Neuer Pegel: \(10 \cdot \lg\!\left(\dfrac{2I}{I_0}\right) = 10 \cdot \left(\lg(2) + \lg\!\left(\dfrac{I}{I_0}\right)\right) = 10 \cdot \lg(2) + L\).</p><p>Der Pegel steigt um \(10 \cdot \lg(2) \approx 3.01\) Dezibel, egal wie laut es vorher war.</p>', ''),
])
k4 = kapitel(4, 'potenzregel', 'Die Potenzregel: zerlegen und zusammenfassen', 45,
             r'Du holst einen Exponenten im Argument als Faktor vor den Logarithmus und bringst einen Faktor als Exponenten zurück. Mit allen drei Gesetzen zerlegst du Logarithmusterme und fasst sie zusammen.',
             ('s1-3-lp-potenz', 'Die Potenzregel: zerlegen und zusammenfassen'),
             umformer(4, 'Umformer: Logarithmusterme Schritt für Schritt zerlegen und zusammenfassen'),
             ('s1-3-lp-kontrolle-potenz', 'Kontrollfragen: die Potenzregel'),
             fest4, ZAHLEN, [uebung('potenz-zahl', 'Potenz oder Wurzel im Argument'), uebung('zerlegen-koeff', 'Zerlegen'),
                             uebung('faktor-hinein', 'Zusammenfassen und ausrechnen')],
             auf4, '<a href="@TS@#logarithmengesetze">Themenseite 1.3, Die drei Logarithmengesetze</a> (Gesetz 3 und Beispiel 1)', komp='K2')

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim sim-gross" id="sim5" aria-label="Basiswechsel: ein Logarithmus als Quotient zweier Logarithmen zu einer Hilfsbasis">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Zwei Balken: oben der Logarithmus des Arguments, unten der Logarithmus der Basis, beide zur Hilfsbasis"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          ''' + regler('s5', 'a', 'akz-blau', 'Basis <span class="var">a</span>', 0, 15, 0, '2') + '''
          ''' + regler('s5', 'b', 'akz-gruen', 'Argument <span class="var">b</span>', 0, 15, 6, '10') + '''
          ''' + regler('s5', 'c', '', 'Hilfsbasis <span class="var">c</span>', 0, 3, 2, '10 (lg)') + '''
        </div>
        <figcaption>Der grüne Balken ist der Logarithmus des Arguments zur Hilfsbasis \\(c\\), der blaue der Logarithmus der Basis. Ihr Quotient ist \\(\\log_a(b)\\). Der dritte Regler schaltet die Hilfsbasis zwischen \\(2\\), \\(3\\), \\(10\\) und \\(e\\) um.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Basiswechsel</div>
          <p>Für \(a, c \gt 0\), \(a, c \neq 1\) und \(b \gt 0\) gilt:</p>
          <p>\[ \log_a(b) = \frac{\log_c(b)}{\log_c(a)} \]</p>
          <p>Das Argument steht oben, die alte Basis unten. Die Hilfsbasis \(c\) wählst du frei.</p>
          <p><b>Der Grund:</b> \(x = \log_a(b)\) heisst \(a^x = b\). Dann sind auch die Logarithmen beider Seiten zur Basis \(c\) gleich: \(\log_c(a^x) = \log_c(b)\). Die Potenzregel macht daraus \(x \cdot \log_c(a) = \log_c(b)\), und \(\log_c(a)\) ist nicht \(0\), weil \(a \neq 1\) ist.</p>
          <p><b>Zwei Hilfsbasen sind üblich,</b> weil der Taschenrechner sie direkt liefert: \(\lg\) mit der Basis \(10\) und der natürliche Logarithmus \(\ln\) mit der Basis \(e \approx 2.718\).</p>
          <p>\[ \log_2(20) = \frac{\lg(20)}{\lg(2)} \approx \frac{1.301}{0.301} \approx 4.32 \]</p>
          <p>Mit \(\ln\) kommt dasselbe heraus: \(\tfrac{\ln(20)}{\ln(2)} \approx \tfrac{2.996}{0.693} \approx 4.32\).</p>
          <p><b>Am Rechner</b> tippst du den Quotienten als einen einzigen Ausdruck ein und rundest erst das Ergebnis. Die Zwischenwerte \(1.301\) und \(0.301\) stehen oben nur zur Anschauung.</p>
          <p><b>Exakt ohne Rechner</b>, wenn Basis und Argument Potenzen derselben Zahl sind: \(\log_4(8) = \dfrac{\log_2(8)}{\log_2(4)} = \dfrac{3}{2}\). Probe: \(4^{\frac{3}{2}} = \left(\sqrt{4}\right)^3 = 8\).</p>
          <p><b>Basis und Argument tauschen</b> gibt den Kehrwert: \(\log_a(b) \cdot \log_b(a) = 1\) für \(a, b \gt 0\) und \(a, b \neq 1\). Zum Beispiel \(\log_8(4) = \tfrac{2}{3}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Quotienten zweier Logarithmen mit dem Logarithmus eines Quotienten verwechseln: \(\dfrac{\lg(20)}{\lg(2)} \approx 4.32\), aber \(\lg\!\left(\tfrac{20}{2}\right) = \lg(10) = 1\). Der Quotient zweier Logarithmen ist nicht der Logarithmus des Quotienten.</p>
          <p>Oben und unten vertauschen: \(\dfrac{\lg(2)}{\lg(20)} \approx 0.23\) ist \(\log_{20}(2)\), nicht \(\log_2(20)\). Kontrolle durch Einschachteln: \(\log_2(20)\) muss zwischen \(4\) und \(5\) liegen.</p>
          <p>Zu früh runden: \(\tfrac{1.3}{0.3} \approx 4.33\) statt \(4.32\). Schon drei Dezimalen in den Zwischenwerten können die letzte Stelle verfälschen. Rechne mit den vollen Werten des Rechners und runde erst das Ergebnis.</p>
        </div>
      </div>'''
ti5 = '''
      <h3>Am Taschenrechner</h3>
      <p>Wie du einen Logarithmus mit beliebiger Basis am TI-30X Pro MathPrint eintippst, zeigt dieser Clip der Themenseite. Auf dem Rechner heisst der Zehnerlogarithmus \\(\\lg\\) «log». Den Basiswechsel brauchst du trotzdem: beim Rechnen ohne Rechner und beim Umformen von Termen.</p>
      ''' + clipkarte('s1-3-ti30x-logbase', 'Logarithmen: jede Basis direkt eintippen') + '''
'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 13, [
    ('5a', 3, r'Bestimme exakt, ohne Taschenrechner: \(\log_{16}(8)\), \(\log_{27}(81)\) und \(\log_{100}(0.1)\).',
     r'<p>\(\log_{16}(8) = \dfrac{\log_2(8)}{\log_2(16)} = \dfrac{3}{4}\).</p><p>\(\log_{27}(81) = \dfrac{\log_3(81)}{\log_3(27)} = \dfrac{4}{3}\).</p><p>\(\log_{100}(0.1) = \dfrac{\lg(0.1)}{\lg(100)} = \dfrac{-1}{2} = -\dfrac{1}{2}\).</p>', ''),
    ('5b', 3, r'Berechne mit dem Taschenrechner auf zwei Dezimalen: \(\log_3(50)\), \(\log_7(300)\) und \(\log_{0.5}(10)\).',
     r'<p>\(\log_3(50) = \dfrac{\lg(50)}{\lg(3)} \approx 3.56\).</p><p>\(\log_7(300) = \dfrac{\lg(300)}{\lg(7)} \approx 2.93\).</p><p>\(\log_{0.5}(10) = \dfrac{\lg(10)}{\lg(0.5)} \approx -3.32\).</p><p class="komm">Die Basis \(0.5\) liegt zwischen \(0\) und \(1\). Dann haben Argumente über \(1\) einen negativen Logarithmus: \(0.5^{-3.32} = 2^{3.32} \approx 10\).</p>', ''),
    ('5c', 3, r'Gegeben ist \(\log_2(5) \approx 2.32\). Bestimme damit ohne weitere Logarithmen: \(\log_5(2)\), \(\log_2(25)\) und \(\log_4(5)\).',
     r'<p>\(\log_5(2) = \dfrac{1}{\log_2(5)} \approx \dfrac{1}{2.32} \approx 0.43\).</p><p>\(\log_2(25) = \log_2(5^2) = 2 \cdot \log_2(5) \approx 4.64\).</p><p>\(\log_4(5) = \dfrac{\log_2(5)}{\log_2(4)} \approx \dfrac{2.32}{2} = 1.16\).</p>', ''),
    ('5d', 2, r'In einem Heft steht: «\(\log_2(12) = \lg(12) - \lg(2)\)». Was ist falsch? Was ergibt die rechte Seite wirklich, und wie heisst es richtig?',
     r'<p>Der Basiswechsel verlangt einen <b>Quotienten</b>, keine Differenz: \(\log_2(12) = \dfrac{\lg(12)}{\lg(2)} \approx 3.58\).</p><p>Die rechte Seite im Heft ist \(\lg(12) - \lg(2) = \lg\!\left(\tfrac{12}{2}\right) = \lg(6) \approx 0.78\).</p>', ''),
    ('5e', 2, r'Ein Medikament wird im Körper abgebaut: Nach jeder Stunde sind noch \(80\,\%\) der Menge vorhanden. Die Hälfte ist nach \(n\) Stunden erreicht, wenn \(0.8^n = 0.5\) gilt. Schreib \(n\) als Logarithmus und berechne den Wert mit dem Taschenrechner.',
     r'<p>\(0.8^n = 0.5\) heisst \(n = \log_{0.8}(0.5)\).</p><p>\(n = \dfrac{\lg(0.5)}{\lg(0.8)} \approx 3.11\). Nach gut \(3\) Stunden ist noch die Hälfte da.</p><p class="komm">Basis und Argument liegen beide zwischen \(0\) und \(1\): Der Logarithmus ist positiv. Probe: \(0.8^3 = 0.512\).</p>', ''),
])
k5 = kapitel(5, 'basiswechsel', 'Basiswechsel', 45,
             r'Du schreibst einen Logarithmus als Quotienten zweier Logarithmen zu einer anderen Basis. Damit bestimmst du Logarithmen exakt, berechnest sie mit \(\lg\) oder \(\ln\) am Taschenrechner und formst Terme mit verschiedenen Basen um.',
             ('s1-3-lp-basiswechsel', 'Basiswechsel: jeden Logarithmus mit einer anderen Basis berechnen'), sim5,
             ('s1-3-lp-kontrolle-basiswechsel', 'Kontrollfragen: Basiswechsel'),
             fest5, ZAHLEN5, [uebung('basiswechsel-exakt', 'Exakt mit Basiswechsel'), uebung('basiswechsel-rechner', 'Mit dem Taschenrechner'),
                              uebung('ln-e', 'Natürlicher Logarithmus')],
             auf5, '<a href="@TS@#basiswechsel">Themenseite 1.3, Basiswechsel</a>. Gleichungen mit Logarithmen löst du im Teilgebiet 2.2 (<a href="@TS@#exponentialgleichungen">Ausblick auf der Themenseite</a>)', komp='K3', zusatz=ti5)

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/logarithmen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 1.3 · Kapitel 1–5</span><span class="zeit">≈ 35 min · 28 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier. Die Teile A bis D ohne Taschenrechner, Teil E mit: Leg den Rechner erst für die letzte Seite bereit.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>25 – 28 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>19 – 24 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 18 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1, G2 → 1; G3 → 2; G4, G5 → 3; G6 → 4; G7, G8 → 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s1-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/logarithmen.html">Lernpfad 1.3 Logarithmen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Logarithmen, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/logarithmen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst, Aufgabenleiste und Übungen wie im
     Leitprogramm Struktur-Blick auf Terme (scripts/lp/terme-strukturen/), Bereichsfarbe Violett wie in den
     Leitprogrammen des Schwerpunktfachs.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.3 «Logarithmen» (Arithmetik und Algebra) — die drei Kompetenzen, wörtlich
     wie in der RLP-Box der Themenseite schwerpunkt/s1-3-logarithmen.html:
       K1  «eine Exponentialgleichung in die entsprechende Logarithmusgleichung umformen und umgekehrt:
            a^x = b ⟺ x = log_a(b) mit a, b ∈ R⁺, a ≠ 1» (auch ohne Hilfsmittel)
       K2  «die Logarithmengesetze bei Berechnungen sowie bei Umformungen anwenden» (auch ohne Hilfsmittel)
       K3  «Terme mit Logarithmen zu verschiedenen Basen umformen und berechnen» (ohne Vermerk)

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 umformen in beide Richtungen, Logarithmus als Zahl | 1, 2 | 1a–1e, 2a–2e | G1, G2, G3
       K2 Gesetze beim Berechnen und Umformen                | 3, 4 | 3a–3e, 4a–4e | G4, G5, G6
       K3 verschiedene Basen                                 | 5    | 5a–5e        | G7, G8

     Abgrenzung:
       Potenzgesetze, negative und rationale Exponenten sind Vorwissen (GF 1.4, SP 1.2): Vortest mit Verweis, keine
       neue Herleitung.
       Exponential- und Logarithmusgleichungen lösen gehört zu SP 2.2b: Hier wird eine Potenzgleichung nur in einen
       Logarithmus übersetzt (K1) und dieser als Zahl bestimmt (1e, 5e, G8b). Kein Lösen mit Umformungsketten, keine
       Gleichungen mit Logarithmen auf beiden Seiten, keine Definitionsmengen von Gleichungen.
       Logarithmusfunktionen (Graph, Umkehrfunktion, Monotonie) gehören zu SP 3.4b: Hier kein Graph. Die Basis zwischen
       0 und 1 kommt als Zahl vor (Potenz-Leiter Aufgabe 7, Kontrollfrage 5, Festhalten 1, Übung «Logarithmus im
       Kopf», 1b, 5b, 5e, Gesamttest), nicht als Graph.
       Neu gegenüber den Leitprogrammen SP 3.4a/b (exp-log-funktionen.html): Dort ist der Logarithmus Werkzeug für
       Funktionen; die Gesetze werden dort nicht geübt.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | g1-4-potenzgesetze (Themenseite GF 1.4) | — | — | — | 10
       1 | Potenz ⟷ Logarithmus übersetzen, ganzzahlige Werte, Bedingungen | s1-3-lp-exponent, -kontrolle-exponent | Potenz-Leiter, 7 Aufgaben | 2⁵ = 32 (eigenes; Themenseite «Einstieg» fragt «10 hoch was gibt …?») | dividieren statt Exponent suchen; negatives Argument | 40
       2 | log_a(aⁿ) = n, Wurzeln, lg, einschachteln, hin und zurück | s1-3-lp-ohne-rechner, -kontrolle-ohne-rechner | Einschachteln, 5 Aufgaben | log₅(125), log₂(20) (eigene; Themenseite «Definition», Zeile «Direkt aus der Definition») | Stellen statt Nullen zählen; Mitte nehmen | 40
       3 | Produkt- und Quotientenregel in beide Richtungen, Begründung | s1-3-lp-produkt, -kontrolle-produkt | Rechenschieber, 6 Aufgaben | log₂(4 · 8) (eigenes; Rechenschieber wie Themenseite «Logarithmengesetze») | Gesetz für Summe im Argument | 40
       4 | Potenzregel, zerlegen und zusammenfassen | s1-3-lp-potenz, -kontrolle-potenz | Umformer, 5 Aufgaben | lg(100x³/y) (Themenseite Beispiel 1) | lg(x²) = (lg x)²; Faktor auf alles beziehen | 45
       5 | Basiswechsel exakt und mit Rechner, ln, Kehrwert | s1-3-lp-basiswechsel, -kontrolle-basiswechsel, s1-3-ti30x-logbase (Themenseite) | Basiswechsel-Balken, 5 Aufgaben | log₄(8) = 3/2 (Themenseite Beispiel 2), log₂(20) | Quotient von Logarithmen ≠ Logarithmus des Quotienten | 45
       Gesamttest | 30
     Zeiten: 10 + 40 + 40 + 40 + 45 + 45 + 35 = 255 min (≈ 5½ Lektionen à 45 min). Clips: 10 eigene + 2 bestehende.
     Punkte: Vortest 10, Kapitel 13 · 12 · 12 · 13 · 13, Gesamttest 28.

     Bewusst weggelassen: Exponentialgleichungen lösen und Anwendungen mit Lösungsweg (Themenseite
     «Exponentialgleichungen und Anwendungen», A4–A6: SP 2.2b); Zweierlogarithmus als eigene Schreibweise (lb);
     Logarithmus als Funktion; eigene Aussagen zur Bedienung des TI-30X (nur der bestehende Clip der Themenseite).

     Konventionen wie auf der Themenseite: log_a(b) immer mit Klammer, lg und ln, «Basiswechsel», Gesetze 1–3 als
     Produkt/Quotient/Potenz, Dezimalpunkt. «Argument» für die Zahl in der Klammer wie im Clip der Themenseite
     (s1-3-logarithmus-begriff); hier wird das Wort in Kapitel 1 eingeführt.
     Bewusst anders als auf der Themenseite: Die Gesetze stehen dort «für a, u, v ∈ R⁺» ohne a ≠ 1; hier trägt jede
     Regel ihre vollen Bedingungen (a > 0, a ≠ 1; Argument > 0), beim Basiswechsel auch für die Hilfsbasis c.
     Farben: Basis blau, Exponent (= Wert des Logarithmus) orange, Argument (Potenz) grün, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation oder Umformer mit Aufgabenleiste → ③ Kontrollclip mit Fragen
     → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/logarithmen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Logarithmen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 255 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 1.3</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Der gesuchte Exponent</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Ohne Rechner</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Produkt und Quotient</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Potenzregel</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Basiswechsel</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1, 2, 3 und 5 stellst du Regler, bis die Leiste ✓ zeigt. In Kapitel 4 wählst du im Umformer jeden Schritt selbst und füllst die Lücken der nächsten Zeile.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.3 (Arithmetik und Algebra: Logarithmen):</p>
        <ul>
          <li><b>K1</b> eine Exponentialgleichung in die entsprechende Logarithmusgleichung umformen und umgekehrt: \\(a^x = b \\iff x = \\log_a(b)\\) mit \\(a, b \\in \\mathbb{R}^+,\\ a \\neq 1\\) <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 1 und 2</li>
          <li><b>K2</b> die Logarithmengesetze bei Berechnungen sowie bei Umformungen anwenden <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 3 und 4</li>
          <li><b>K3</b> Terme mit Logarithmen zu verschiedenen Basen umformen und berechnen — Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">Kapitel 1 bis 4 kommen ohne Taschenrechner aus. In Kapitel 5 brauchst du ihn für Näherungswerte.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Potenzen mit ganzen, negativen und gebrochenen Exponenten und die Potenzgesetze. Nicht hier: Gleichungen mit Exponenten und Logarithmen lösen (Teilgebiet 2.2) und Logarithmusfunktionen (Teilgebiet 3.4).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Logarithmen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (25.12.2026): Vorwissen 10 · K1 40 · K2 40 · K3 40 · K4 45 · K5 45 · Gesamttest 35 = 255 min
assert 10 + 40 + 40 + 40 + 45 + 45 + 35 == 255
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
body = body.replace('@TS@', TS).replace('@LPZW@', LP_ZW).replace('@PW2@', PW2)
assert '@' not in re.sub(r'<!--.*?-->', '', body, flags=re.S), 'Platzhalter übrig'
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
