"""Baut leitprogramme/kugel.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/kugel/seite.py

Leitprogramm zur Themenseite SP 4.2c (schwerpunkt/s4-2c-kugel.html). Liest Kopf (inkl. <style>) und
Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (teile/*.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/prismen-zylinder.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-kugel-thema, lp-kugel-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegen teile/*.js und fest.json
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/kugel.html'
NAME = 'Kugel und zusammengesetzte Körper'
MARKE = '\n/* ════════ Kugel und zusammengesetzte Körper'
SKRIPT = '<script>\n/* Leitprogramm Kugel und zusammengesetzte Körper'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/prismen-zylinder.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    # Bis zur Freischaltung unverlinkt: noindex, bis scripts/build-seo.py den Block erzeugt.
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Prismen und Zylinder</title>' in alt
    alt = alt.replace('<title>Leitprogramm Prismen und Zylinder</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-prismen-zylinder-', 'lp-kugel-')
    alt = alt.replace('\n/* ════════ Prismen und Zylinder', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Prismen und Zylinder', SKRIPT, 1)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(MARKE)]
i = alt.index('<script>\n  window.MathJax')
j = alt.index(SKRIPT)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Kugel und zusammengesetzte Körper (27.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Prismen und Zylinder.
   Farben: Kugel und Radius r blau, Schnittkreis, Schnittfläche und Radius a orange, Höhe h grün, Fehler und
   innen liegende Flächen rot, Vergleichskörper (Zylinder, Kegel) neutral. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:520px}
.sim-breit > svg{max-width:600px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
.leiste .ls-aufl{display:block;margin-top:5px;padding-top:5px;border-top:1px dashed var(--gruen-rand)}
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
.sim-formel{line-height:1.7;font-size:.92rem}
.nb{white-space:nowrap}
.lv-frage{display:inline-block;min-width:1.4em;text-align:center;border-radius:5px;background:var(--orange-hell);border:1px solid var(--orange-rand);font-weight:700}
/* Übungen: Zahlenfelder */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:11em;max-width:100%}
.ue-eingabe input.ue-schmal{width:5.6em}
.ue-aufgabe{line-height:1.9}
.ue-aufgabe code,.ue-rueck code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
.eingabehilfe{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);margin:6px 0 12px}
.eingabehilfe code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:2px 0}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)}
.sim-formel .tx-rot{color:var(--rot)}
/* Regler und Schalter der Simulationen: am Handy untereinander */
.sim .sl-row{flex-wrap:wrap;gap:6px 18px;margin-top:8px}
.sim .sl-grp{flex:1 1 230px;min-width:0;display:flex;align-items:center;gap:8px}
.sim .sl-grp label{flex:none;min-width:5.6em}
.sim .sl-grp.neutral input[type=range]{accent-color:var(--tinte-2)}
.sim-schalter{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.88rem;margin:8px 0 2px}
.sim-schalter label{display:inline-flex;gap:6px;align-items:center;cursor:pointer}
.sim-schalter select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
/* Bilder: Kugel blau, Schnitt orange, Höhe grün; Verdecktes gestrichelt */
.rk-k{stroke:var(--tinte);stroke-width:1.8;stroke-linecap:round}
.rk-v{fill:none;stroke:var(--tinte-2);stroke-width:1.1;stroke-dasharray:4 4}
.rk-s{fill:none;stroke:var(--tinte-2);stroke-width:.7;opacity:.75}
.rk-h{stroke:var(--gruen);stroke-width:3.2;stroke-linecap:round}
.rk-r{stroke:var(--blau);stroke-width:2.4;stroke-linecap:round}
.rk-p{fill:var(--blau)}
.rk-rw{fill:none;stroke:var(--tinte);stroke-width:1.2}
.rk-t{font-family:var(--sans);font-size:14px;fill:var(--tinte);paint-order:stroke;stroke:var(--karte);stroke-width:4px;stroke-linejoin:round}
.rk-var{font-family:var(--serif);font-style:italic;font-size:17px}
.rk-blau{fill:var(--blau)} .rk-orange{fill:var(--orange)} .rk-gruen{fill:var(--gruen)} .rk-rot{fill:var(--rot)}
.kg-kugel{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.8;stroke-linejoin:round}
.kg-umriss{fill:var(--karte);stroke:var(--blau);stroke-width:1.8}
.kg-schnitt{fill:var(--orange-hell);stroke:var(--orange);stroke-width:1.8;stroke-linejoin:round}
.kg-a{fill:none;stroke:var(--orange);stroke-width:3.2;stroke-linecap:round}
.kg-a.kg-duenn{stroke-width:1.4}
.kg-neutral{fill:var(--papier-2);stroke:var(--tinte);stroke-width:1.6;stroke-linejoin:round}
.kg-loch{fill:var(--linie);stroke:var(--tinte);stroke-width:1.4}
.kg-kegel{stroke:var(--tinte);stroke-width:1.5;stroke-dasharray:5 4}
.kg-spitze{fill:var(--tinte)}
.kg-mantel{fill:var(--papier-2);fill-opacity:.6;stroke:var(--tinte);stroke-width:1.4;stroke-linejoin:round}
.kg-rand{fill:none;stroke:var(--tinte);stroke-width:1.4}
.kg-kappe{fill:none;stroke:var(--blau);stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
.kg-kappe.kg-duenn{stroke-width:1.8}
.kg-segment{fill:var(--blau-hell);stroke:none}
.kg-sektor{fill:var(--blau-hell);fill-opacity:.85;stroke:var(--blau);stroke-width:1.2;stroke-linejoin:round}
.kg-innen{fill:var(--rot-hell);stroke:var(--rot);stroke-width:1.6}
.kg-innenrand{fill:none;stroke:var(--rot);stroke-width:3;stroke-linecap:round}
.rk-r.kg-strich{stroke-width:2}
/* Am Handy ist das Bild schmaler als sein Koordinatenraster: grössere Schrift, damit sie lesbar bleibt. */
@media(max-width:560px){.rk-t{font-size:18px} .rk-var{font-size:21px}}
@media(max-width:560px){.sim-breit .rk-t{font-size:21px} .sim-breit .rk-var{font-size:25px}}
@media(max-width:480px){.sim-formel{font-size:.84rem}}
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


RECHNER = ('<p class="eingabehilfe">In die Felder gehört nur die Zahl, mit Dezimalpunkt: <code>12.5</code>. Rechne mit der '
           'π-Taste und mit ungerundeten Zwischenwerten; gerundet wird erst das Ergebnis: auf zwei Dezimalen, wenn es nicht aufgeht, sonst genau.</p>')


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, hilfe, uebungen, aufgaben, mehr, komp, zusatz=''):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 4.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


def regler(sid, p, akz, label, lo, hi, start, wert, schritt=1):
    return (f'<div class="sl-grp{" " + akz if akz else " neutral"}"><label for="{sid}-{p}">{label}</label>'
            f'<input type="range" id="{sid}-{p}" data-p="{p}" min="{lo}" max="{hi}" step="{schritt}" value="{start}">'
            f'<span class="sl-val" data-v="{p}">{wert}</span></div>')


def simfig(sid, klasse, label, bild, schalter, reglerzeile, legende):
    sch = ('\n        <div class="sim-schalter">\n          ' + schalter + '\n        </div>') if schalter else ''
    # Satzzeichen nicht allein auf die nächste Zeile (am Handy)
    legende = re.sub(r'\\\((?:(?!\\\)).)+\\\)[.,;]', lambda m: '<span class="nb">' + m.group(0) + '</span>', legende)
    return (f'      <figure class="sim sim-gross{klasse}" id="{sid}" aria-label="{label}">\n'
            '        <div class="leiste" aria-live="polite"></div>\n'
            f'        <svg role="img" aria-label="{bild}"></svg>\n'
            '        <div class="sim-formel" aria-live="polite"></div>' + sch + '\n'
            '        <div class="sl-row">\n          ' + '\n          '.join(reglerzeile) + '\n        </div>\n'
            f'        <figcaption>{legende}</figcaption>\n'
            '      </figure>')


TS = '../schwerpunkt/s4-2c-kugel.html'
VERB = ' Die Zeile unter dem Bild rechnet mit der π-Taste und zeigt gerundete Werte; wonach eine Aufgabe fragt, zeigt sie erst nach dem ✓.'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 5.2 · SP 4.2a · SP 4.2b</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Die Kugel wird hier mit Körpern verglichen, die du schon kennst: mit dem Zylinder und dem Kegel. Dazu brauchst du die Kreisformeln, den Satz des Pythagoras und die Ähnlichkeit. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('s4-2b-pyramide-kegel', 'Körper: Pyramide und Kegel — der Faktor ein Drittel') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Ein Kreis hat den Radius \(8\ \text{cm}\). Berechne Umfang und Flächeninhalt, exakt mit \(\pi\) und auf zwei Dezimalen gerundet.',
     r'<p>\(U = 2\pi r = 16\pi\ \text{cm} \approx 50.27\ \text{cm}\); \(A = \pi r^2 = 64\pi\ \text{cm}^2 \approx 201.06\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="kreis-kreisteile.html#k2">Kreis und Kreisteile</a>, Kapitel 2.</p>', ''),
    ('0b', 2, r'In einem rechtwinkligen Dreieck misst die Hypotenuse \(41\ \text{cm}\), eine Kathete \(9\ \text{cm}\). Wie lang ist die andere Kathete?',
     r'<p>\(\sqrt{41^2 - 9^2}\ \text{cm} = \sqrt{1600}\ \text{cm} = 40\ \text{cm}\).</p><p class="komm">Unsicher? Leitprogramm <a href="dreiecke.html#k4">Dreiecke</a>, Kapitel 4.</p>', ''),
    ('0c', 2, r'Ein Zylinder hat den Radius \(4\ \text{cm}\) und die Höhe \(9\ \text{cm}\). Berechne Volumen und Mantel, je auf zwei Dezimalen. Was sagt das Prinzip von Cavalieri?',
     r'<p>\(V = \pi r^2 h = 144\pi\ \text{cm}^3 \approx 452.39\ \text{cm}^3\); \(M = 2\pi r h = 72\pi\ \text{cm}^2 \approx 226.19\ \text{cm}^2\).</p><p>Cavalieri: Zwei Körper mit gleicher Höhe, deren Schnittflächen in jeder Höhe gleich gross sind, haben dasselbe Volumen.</p><p class="komm">Unsicher? Leitprogramm Prismen und Zylinder, <a href="prismen-zylinder.html#k3">Kapitel 3</a> (Zylinder) und <a href="prismen-zylinder.html#k4">Kapitel 4</a> (Cavalieri).</p>', ''),
    ('0d', 2, r'Ein Kegel hat den Radius \(6\ \text{cm}\) und die Höhe \(10\ \text{cm}\). Berechne sein Volumen auf zwei Dezimalen.',
     r'<p>\(V = \tfrac{1}{3}\pi r^2 h = \tfrac{1}{3}\pi \cdot 36 \cdot 10\ \text{cm}^3 = 120\pi\ \text{cm}^3 \approx 376.99\ \text{cm}^3\). Ein Kegel fasst einen Drittel des Zylinders mit gleicher Grundfläche und Höhe.</p><p class="komm">Unsicher? Leitprogramm <a href="pyramiden-kegel-stuempfe.html">Pyramiden, Kegel und Stümpfe</a>.</p>', ''),
    ('0e', 2, r'Zwei Rechtecke sind ähnlich, der Streckfaktor ist \(k = 3\). Im kleinen Rechteck misst eine Seite \(4\ \text{cm}\), die Fläche \(10\ \text{cm}^2\). Wie lang ist die entsprechende Seite im grossen Rechteck, und wie gross ist seine Fläche?',
     r'<p>Längen ändern sich mit \(k\), Flächen mit \(k^2\): Seite \(3 \cdot 4\ \text{cm} = 12\ \text{cm}\), Fläche \(3^2 \cdot 10\ \text{cm}^2 = 90\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="aehnlichkeit.html#k3">Ähnlichkeit</a>, Kapitel 3.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = simfig('sim1', ' sim-breit', 'Halbkugel und Zylinder ohne Kegel: Ein Schnitt wandert durch beide Körper',
              'Links eine Halbkugel, rechts ein Zylinder, aus dem ein Kegel herausgenommen ist; darunter die zwei Schnittflächen von oben', '',
              [regler('s1', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 2, 6.5, 5, '5 cm', 0.5),
               regler('s1', 'h', 'akz-gruen', 'Schnitthöhe <span class="var">h</span>', 0, 5, 2, '2 cm', 0.5)],
              r'Links die Halbkugel mit dem Radius \(r\). Rechts der Vergleichskörper: ein Zylinder mit dem Radius \(r\) und der Höhe \(r\), aus dem ein Kegel mit der Spitze unten herausgenommen ist. Orange ist die Schnittfläche in der Höhe \(h\), unten nochmals von oben gesehen. Kleine Kugeln sind vergrössert gezeichnet.' + VERB)
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Das Volumen der Kugel</div>
          <p><b>Die Kugel:</b> Alle Punkte ihrer Oberfläche haben vom Mittelpunkt \(M\) denselben Abstand, den Radius \(r\). Ein ebener Schnitt durch \(M\) ist ein <b>Grosskreis</b> mit dem Radius \(r\); jeder andere ebene Schnitt ist ein kleinerer Kreis.</p>
          <p><b>Die Idee (Cavalieri):</b> Die Halbkugel wird mit einem Körper verglichen, dessen Volumen bekannt ist: einem Zylinder mit Radius \(r\) und Höhe \(r\), aus dem ein Kegel mit der Spitze unten herausgenommen ist.</p>
          <ul>
            <li>Halbkugel in der Höhe \(h\): ein Kreis mit \(a^2 = r^2 - h^2\) (Pythagoras), also \(\pi a^2 = \pi (r^2 - h^2)\).</li>
            <li>Vergleichskörper in der Höhe \(h\): ein Ring, aussen \(r\), innen \(h\), also \(\pi r^2 - \pi h^2\). Innen fehlt der Kegel: Er ist so hoch wie sein Radius, darum hat er in der Höhe \(h\) den Radius \(h\).</li>
          </ul>
          <p>Die Schnittflächen sind in <b>jeder</b> Höhe gleich gross. Also haben die zwei Körper dasselbe Volumen:</p>
          <p>\[ V_{\text{Halbkugel}} = \pi r^2 \cdot r - \tfrac{1}{3}\pi r^2 \cdot r = \tfrac{2}{3}\pi r^3 \]</p>
          <p>\[ V_{\text{Kugel}} = \tfrac{4}{3}\pi r^3 \]</p>
          <p><b>Beispiel:</b> Eine Kugel hat den Durchmesser \(15\ \text{cm}\), also \(r = 7.5\ \text{cm}\). \(V = \tfrac{4}{3}\pi \cdot 7.5^3\ \text{cm}^3 = 562.5\pi\ \text{cm}^3 \approx 1767.15\ \text{cm}^3\).</p>
          <p><b>Kugel im engsten Zylinder</b> (Radius \(r\), Höhe \(2r\)): Der Zylinder fasst \(2\pi r^3\), die Kugel zwei Drittel davon. Der Kegel mit gleicher Grundfläche und Höhe fasst einen Drittel: Kegel, Kugel und Zylinder verhalten sich wie \(1 : 2 : 3\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Durchmesser in die Formel einsetzen: Das Volumen wird achtmal zu gross, weil \((2r)^3 = 8r^3\).</p>
          <p>\(r^2\) statt \(r^3\) rechnen oder die Formel der Oberfläche nehmen: Ein Volumen braucht die dritte Potenz.</p>
          <p>Mit \(3.14\) rechnen oder Zwischenwerte runden: Nimm die π-Taste und runde erst das Ergebnis.</p>
          <p>Cavalieri mit einer einzigen Höhe begründen: Die Schnittflächen müssen in <b>jeder</b> Höhe gleich sein. Darum wird mit \(h\) gerechnet, nicht mit einer Zahl.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 2, r'Berechne das Volumen, je auf zwei Dezimalen: eine Kugel mit dem Radius \(9\ \text{cm}\); ein Ball mit dem Durchmesser \(22\ \text{cm}\), in \(\text{cm}^3\) und in Litern.',
     r'<p>\(V = \tfrac{4}{3}\pi \cdot 9^3\ \text{cm}^3 = 972\pi\ \text{cm}^3 \approx 3053.63\ \text{cm}^3\).</p><p>Ball: \(r = 11\ \text{cm}\), \(V = \tfrac{4}{3}\pi \cdot 11^3\ \text{cm}^3 \approx 5575.28\ \text{cm}^3 \approx 5.58\ \text{L}\).</p>', ''),
    ('1b', 3, r'Eine Kugel mit dem Radius \(25\ \text{cm}\) wird im Abstand \(7\ \text{cm}\) vom Mittelpunkt eben durchgeschnitten. Berechne den Radius und die Fläche des Schnittkreises. In welchem Abstand vom Mittelpunkt wäre die Schnittfläche halb so gross wie ein Grosskreis?',
     r'<p>\(a = \sqrt{25^2 - 7^2}\ \text{cm} = \sqrt{576}\ \text{cm} = 24\ \text{cm}\); \(A = \pi \cdot 24^2\ \text{cm}^2 = 576\pi\ \text{cm}^2 \approx 1809.56\ \text{cm}^2\).</p><p>Halber Grosskreis: \(\pi (r^2 - d^2) = \tfrac{1}{2}\pi r^2\), also \(d^2 = \tfrac{1}{2} r^2\) und \(d = \dfrac{25}{\sqrt{2}}\ \text{cm} \approx 17.68\ \text{cm}\).</p>', ''),
    ('1c', 3, r'Eine Halbkugel hat den Radius \(8\ \text{cm}\). Daneben steht der Vergleichskörper: ein Zylinder mit Radius \(8\ \text{cm}\) und Höhe \(8\ \text{cm}\), aus dem ein Kegel mit der Spitze unten herausgenommen ist. Berechne für die Höhe \(5\ \text{cm}\) beide Schnittflächen. Reicht dieser eine Vergleich, um zu sagen, dass die Körper gleich viel fassen?',
     r'<p>Halbkugel: \(a^2 = 8^2 - 5^2 = 39\), also \(\pi a^2 = 39\pi\ \text{cm}^2 \approx 122.52\ \text{cm}^2\).</p><p>Vergleichskörper: Ring mit \(\pi \cdot 8^2 - \pi \cdot 5^2 = 39\pi\ \text{cm}^2 \approx 122.52\ \text{cm}^2\).</p><p>Nein. Cavalieri verlangt gleiche Schnittflächen in jeder Höhe. Das zeigt erst die Rechnung mit \(h\): \(\pi (r^2 - h^2) = \pi r^2 - \pi h^2\).</p>', ''),
    ('1d', 2, r'Eine Kugel hat den Durchmesser \(20\ \text{cm}\). Jemand rechnet \(V = \tfrac{4}{3}\pi \cdot 20^3\ \text{cm}^3 \approx 33\,510.32\ \text{cm}^3\). Was ist falsch? Gib das richtige Volumen an. Um welchen Faktor ist das falsche Ergebnis zu gross?',
     r'<p>Eingesetzt wurde der Durchmesser. Der Radius ist \(10\ \text{cm}\): \(V = \tfrac{4}{3}\pi \cdot 10^3\ \text{cm}^3 \approx 4188.79\ \text{cm}^3\).</p><p>Das falsche Ergebnis ist achtmal zu gross, denn \(2^3 = 8\).</p>', ''),
    ('1e', 2, r'Drei gleiche Bälle mit dem Radius \(3.3\ \text{cm}\) liegen übereinander in einer zylinderförmigen Dose, in die sie genau hineinpassen. Wie viel Prozent des Doseninhalts füllen die Bälle?',
     r'<p>Dose: Radius \(3.3\ \text{cm}\), Höhe \(6 \cdot 3.3\ \text{cm} = 19.8\ \text{cm}\), also \(V = \pi \cdot 3.3^2 \cdot 19.8\ \text{cm}^3 \approx 677.40\ \text{cm}^3\).</p><p>Bälle: \(3 \cdot \tfrac{4}{3}\pi \cdot 3.3^3\ \text{cm}^3 \approx 451.60\ \text{cm}^3\). Anteil: \(451.60 : 677.40 \approx 66.67\ \%\).</p><p class="komm">Ohne Zahlen: Jeder Ball füllt zwei Drittel seines engsten Zylinders, also füllen alle drei zusammen zwei Drittel der Dose.</p>', ''),
])
k1 = kapitel(1, 'volumen', 'Das Volumen der Kugel', 40,
             'Du beschreibst die Kugel mit Mittelpunkt, Radius und Grosskreis, begründest mit dem Prinzip von Cavalieri, warum ihr Volumen vier Drittel mal π mal Radius hoch drei ist, und berechnest Kugelvolumen und Schnittkreise.',
             ('s4-2c-lp-volumen', 'Das Volumen der Kugel: Schnitt für Schnitt'), sim1,
             ('s4-2c-lp-kontrolle-volumen', 'Kontrolle: Schnittflächen und Kugelvolumen'), fest1, RECHNER,
             [uebung('kugel-vol', 'Volumen einer Kugel'), uebung('schnitt', 'Schnittkreis'), uebung('archimedes', 'Kugel im Zylinder')],
             auf1, 'Themenseite <a href="@TS@#definition">4.2c, Abschnitt «Die Kugel»</a>, mit der Animation <a href="@TS@#anim-archimedes">«Kugel im Zylinder»</a> und Aufgabe A7 (Kugel im Würfel).', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 2
sim2 = simfig('sim2', '', 'Kugel im engsten Zylinder: Oberfläche der Kugel und Mantel des Zylinders',
              'Kugel mit ihrem Radius; auf Wunsch der engste Zylinder darum herum',
              '<label><input type="checkbox" data-p="zyl" checked> engsten Zylinder zeigen</label>',
              [regler('s2', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 1, 6, 4, '4 cm', 0.5)],
              r'Die Kugel mit dem Radius \(r\). Der engste Zylinder um sie hat denselben Radius und die Höhe \(2r\).' + VERB)
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Oberfläche der Kugel, Radius gesucht</div>
          <p><b>Die Idee:</b> Denk dir die Kugel in sehr viele schmale Pyramiden zerlegt. Ihre Spitzen liegen im Mittelpunkt, ihre Grundflächen bedecken zusammen die Oberfläche \(O\), ihre Höhe ist \(r\). Alle zusammen fassen \(V = \tfrac{1}{3} \cdot O \cdot r\). Mit \(V = \tfrac{4}{3}\pi r^3\) folgt:</p>
          <p>\[ O = \frac{3V}{r} = 4\pi r^2 \]</p>
          <p>Die Kugeloberfläche ist so gross wie <b>vier Grosskreise</b>, und genau so gross wie der Mantel des engsten Zylinders: \(2\pi r \cdot 2r = 4\pi r^2\).</p>
          <p><b>Beispiel:</b> \(r = 6.5\ \text{cm}\): \(O = 4\pi \cdot 6.5^2\ \text{cm}^2 = 169\pi\ \text{cm}^2 \approx 530.93\ \text{cm}^2\).</p>
          <p><b>Halbkugel:</b> Die gewölbte Fläche misst \(2\pi r^2\). Bei einem massiven Körper kommt der Kreis dazu: \(3\pi r^2\).</p>
          <p><b>Radius gesucht:</b> Formel nach \(r\) auflösen.</p>
          <p>\[ r = \sqrt{\frac{O}{4\pi}} \qquad r = \sqrt[3]{\frac{3V}{4\pi}} \]</p>
          <p><b>Beispiele:</b> \(O = 250\ \text{cm}^2\): \(r^2 = \dfrac{250}{4\pi} \approx 19.89\), also \(r \approx 4.46\ \text{cm}\). \(V = 800\ \text{cm}^3\): \(r^3 = \dfrac{3 \cdot 800}{4\pi} \approx 190.99\), also \(r \approx 5.76\ \text{cm}\).</p>
          <p class="komm">Die Gleichung \(r^2 = 19.89\) hat zwei Lösungen, \(+4.46\) und \(-4.46\). Ein Radius ist eine Länge: Es zählt nur die positive. Bei \(r^3\) gibt es von Anfang an nur eine Lösung.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur durch \(\pi\) teilen statt durch \(4\pi\): Heraus kommt der Durchmesser statt des Radius.</p>
          <p>Beim Volumen die Quadratwurzel ziehen: Zu \(r^3\) gehört die dritte Wurzel.</p>
          <p>Das Zwischenergebnis \(r^2\) oder \(r^3\) runden und damit weiterrechnen: Lass den ganzen Wert im Rechner stehen.</p>
          <p>Volumen und Oberfläche verwechseln: \(r^3\) und \(\text{cm}^3\) gehören zum Volumen, \(r^2\) und \(\text{cm}^2\) zur Oberfläche.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 13, [
    ('2a', 2, r'Eine Kugel hat den Radius \(14\ \text{cm}\). Berechne ihre Oberfläche, exakt mit \(\pi\) und auf zwei Dezimalen.',
     r'<p>\(O = 4\pi \cdot 14^2\ \text{cm}^2 = 784\pi\ \text{cm}^2 \approx 2463.01\ \text{cm}^2\).</p>', ''),
    ('2b', 3, r'Eine Kugel hat das Volumen \(2000\ \text{cm}^3\). Berechne ihren Radius und ihre Oberfläche, je auf zwei Dezimalen.',
     r'<p>\(r^3 = \dfrac{3 \cdot 2000}{4\pi} \approx 477.46\), also \(r \approx 7.82\ \text{cm}\).</p><p>\(O = 4\pi r^2 \approx 767.66\ \text{cm}^2\), gerechnet mit dem ungerundeten Radius.</p>', ''),
    ('2c', 2, r'Eine Kugel hat die Oberfläche \(500\ \text{cm}^2\). Wie gross ist ihr Radius? Warum zählt nur eine der zwei Lösungen der Gleichung?',
     r'<p>\(r^2 = \dfrac{500}{4\pi} \approx 39.79\), also \(r \approx 6.31\ \text{cm}\).</p><p>Die Gleichung hat auch die Lösung \(-6.31\). Ein Radius ist eine Länge und darum positiv.</p>', ''),
    ('2d', 3, r'Eine Kuppel hat die Form einer Halbkugel mit dem Durchmesser \(16\ \text{m}\). Wie gross ist ihre gewölbte Fläche? Die Kuppel wird aussen gestrichen. Annahme: Ein Liter Farbe reicht für \(8\ \text{m}^2\). Wie viele ganze Liter braucht es mindestens?',
     r'<p>\(r = 8\ \text{m}\); gewölbte Fläche \(2\pi \cdot 8^2\ \text{m}^2 = 128\pi\ \text{m}^2 \approx 402.12\ \text{m}^2\).</p><p>\(402.12 : 8 \approx 50.27\). Es braucht mindestens \(51\ \text{L}\): Hier wird aufgerundet, sonst reicht die Farbe nicht.</p>', ''),
    ('2e', 3, r'Ein Würfel und eine Kugel haben beide die Oberfläche \(600\ \text{cm}^2\). Welcher Körper fasst mehr? Rechne beide Volumen aus.',
     r'<p>Würfel: \(6a^2 = 600\), also \(a = 10\ \text{cm}\) und \(V = 1000\ \text{cm}^3\).</p><p>Kugel: \(r = \sqrt{\dfrac{600}{4\pi}}\ \text{cm} \approx 6.91\ \text{cm}\), \(V = \tfrac{4}{3}\pi r^3 \approx 1381.98\ \text{cm}^3\).</p><p>Die Kugel fasst mehr, bei gleicher Oberfläche.</p>', ''),
])
zus2 = '''
      <p class="phase"><span>▶</span> Mit dem Taschenrechner</p>
      <p>Für den Radius aus dem Volumen brauchst du die dritte Wurzel. Wie Wurzeln mit beliebigem Wurzelexponenten am TI-30X Pro MathPrint getippt werden, zeigt der Clip zur Themenseite 1.4 des Grundlagenfachs.</p>
      ''' + clipkarte('g1-4-ti30x-potenzen-wurzeln', 'Potenzen: Quadrat, Potenz und Wurzel am Rechner') + '''
'''
k2 = kapitel(2, 'oberflaeche', 'Oberfläche und Radius gesucht', 45,
             'Du begründest die Formel für die Kugeloberfläche aus dem Volumen, vergleichst sie mit dem Mantel des engsten Zylinders und berechnest den Radius aus Oberfläche oder Volumen.',
             ('s4-2c-lp-oberflaeche', 'Die Oberfläche der Kugel und der Weg zurück zum Radius'), sim2,
             ('s4-2c-lp-kontrolle-oberflaeche', 'Kontrolle: Oberfläche und Radius'), fest2, RECHNER,
             [uebung('kugel-ober', 'Oberfläche: Kugel und Halbkugel'), uebung('radius-aus', 'Radius aus Volumen oder Oberfläche')],
             auf2, 'Themenseite <a href="@TS@#definition">4.2c, Abschnitt «Die Kugel»</a>, Beispiel 1 (Erdkugel) und Aufgabe A3.', 'K2', zus2)

# ------------------------------------------------------------------ Kapitel 3
sim3 = simfig('sim3', '', 'Kugelteile im Querschnitt: Kappe, Segment und Sektor mit dem Hilfsdreieck',
              'Querschnitt einer Kugel; eine Ebene schneidet oben ein Stück der Höhe h ab; eingezeichnet ist das Hilfsdreieck aus r, r minus h und a',
              '<label>Hervorheben <select data-p="teil" aria-label="Kugelteil hervorheben"><option value="kappe">Kappe (Fläche)</option><option value="segment">Segment (Körper)</option><option value="sektor">Sektor (Körper)</option></select></label>'
              '\n          <label><input type="checkbox" data-p="dreieck" checked> Hilfsdreieck</label>',
              [regler('s3', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 2, 6.5, 4.5, '4.5 cm', 0.5),
               regler('s3', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 0, 9, 2, '2 cm', 0.5)],
              r'Die Kugel im Querschnitt. Die Höhe \(h\) misst vom Pol bis zur Schnittebene. Dick blau ist die Kugelkappe, hellblau das Kugelsegment, mit dem Kegel bis zum Mittelpunkt wird daraus der Kugelsektor. Orange ist der Radius \(a\) des Schnittkreises. Kleine Kugeln sind vergrössert gezeichnet.' + VERB)
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Kugelteile</div>
          <p>Eine Ebene schneidet die Kugel in einem Kreis mit dem Radius \(a\). Die Höhe \(h\) misst vom <b>Pol</b> (dem äussersten Punkt) bis zur Schnittebene.</p>
          <ul>
            <li><b>Kugelkappe:</b> die gewölbte <b>Fläche</b> über dem Schnittkreis. \(A = 2\pi r h\)</li>
            <li><b>Kugelsegment:</b> der <b>Körper</b> zwischen Kappe und Schnittkreis, der abgeschnittene «Deckel». \(V = \tfrac{1}{3}\pi h^2 (3r - h)\)</li>
            <li><b>Kugelsektor:</b> das Segment zusammen mit dem Kegel, der vom Schnittkreis zum Mittelpunkt führt. \(V = \tfrac{2}{3}\pi r^2 h\)</li>
          </ul>
          <p><b>Hilfsdreieck:</b> Mittelpunkt der Kugel, Mittelpunkt des Schnittkreises und ein Punkt auf dem Schnittkreis bilden ein rechtwinkliges Dreieck mit den Katheten \(r - h\) und \(a\) und der Hypotenuse \(r\).</p>
          <p>\[ a^2 = r^2 - (r - h)^2 = h \cdot (2r - h) \]</p>
          <p><b>Beispiel:</b> \(r = 8.5\ \text{cm}\), \(h = 1\ \text{cm}\). Hilfsdreieck: \(r - h = 7.5\ \text{cm}\), \(a = \sqrt{8.5^2 - 7.5^2}\ \text{cm} = 4\ \text{cm}\). Kappe: \(A = 2\pi \cdot 8.5 \cdot 1\ \text{cm}^2 = 17\pi\ \text{cm}^2 \approx 53.41\ \text{cm}^2\). Segment: \(V = \tfrac{1}{3}\pi \cdot 1^2 \cdot (25.5 - 1)\ \text{cm}^3 \approx 25.66\ \text{cm}^3\). Sektor: \(V = \tfrac{2}{3}\pi \cdot 8.5^2 \cdot 1\ \text{cm}^3 \approx 151.32\ \text{cm}^3\).</p>
          <p class="komm">So hängen die Formeln zusammen: Wie die ganze Kugel in Kapitel 2 lässt sich der Sektor in schmale Pyramiden mit der Spitze im Mittelpunkt zerlegen. Ihre Grundflächen bilden die Kappe, ihre Höhe ist \(r\): \(V_{\text{Sektor}} = \tfrac{1}{3} \cdot A_{\text{Kappe}} \cdot r = \tfrac{1}{3} \cdot 2\pi r h \cdot r\). Für \(h = 2r\) wird die Kappe zur ganzen Kugeloberfläche \(4\pi r^2\).</p>
          <p class="komm">Ist \(h\) grösser als \(r\), so ist das Segment mehr als die halbe Kugel. Die Formeln gelten weiter; im Hilfsdreieck steht dann die Kathete \(h - r\). Der Sektor ist in diesem Fall das Segment ohne den Kegel.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Kappe und Segment verwechseln: Die Kappe ist eine Fläche (\(\text{cm}^2\)), das Segment ein Körper (\(\text{cm}^3\)).</p>
          <p>Die Höhe \(h\) vom Mittelpunkt aus messen: \(h\) misst vom Pol. Der Abstand der Schnittebene vom Mittelpunkt ist \(r - h\). In Kapitel 1 war \(h\) die Schnitthöhe über dem Mittelpunkt; darum stand dort \(a^2 = r^2 - h^2\).</p>
          <p>Für die Kappe den Schnittkreis \(\pi a^2\) rechnen: Der Schnittkreis ist eben, die Kappe gewölbt und grösser.</p>
          <p>In \(2\pi r h\) den Schnittkreisradius \(a\) einsetzen: In der Formel steht der Kugelradius \(r\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 2, r'Kugelkappe, Kugelsegment, Kugelsektor: Welches davon ist eine Fläche, welches ein Körper? Aus welchen zwei Körpern besteht ein Kugelsektor mit \(h \lt r\)?',
     r'<p>Die Kugelkappe ist eine Fläche. Kugelsegment und Kugelsektor sind Körper.</p><p>Der Sektor besteht aus dem Kugelsegment und dem Kegel, der vom Schnittkreis zum Mittelpunkt der Kugel führt.</p>', ''),
    ('3b', 3, r'Von einer Kugel mit dem Radius \(15\ \text{cm}\) wird ein Kugelsegment der Höhe \(3\ \text{cm}\) abgeschnitten. Skizziere den Querschnitt mit dem Hilfsdreieck. Berechne den Radius des Schnittkreises, die Fläche der Kappe und das Volumen des Segments.',
     r'<p>Hilfsdreieck: \(r - h = 12\ \text{cm}\), \(a = \sqrt{15^2 - 12^2}\ \text{cm} = \sqrt{81}\ \text{cm} = 9\ \text{cm}\).</p><p>Kappe: \(A = 2\pi \cdot 15 \cdot 3\ \text{cm}^2 = 90\pi\ \text{cm}^2 \approx 282.74\ \text{cm}^2\).</p><p>Segment: \(V = \tfrac{1}{3}\pi \cdot 3^2 \cdot (45 - 3)\ \text{cm}^3 = 126\pi\ \text{cm}^3 \approx 395.84\ \text{cm}^3\).</p>', ''),
    ('3c', 3, r'Ein kugelförmiger Tank hat den Innenradius \(6\ \text{dm}\). Die Flüssigkeit steht an der tiefsten Stelle \(4\ \text{dm}\) hoch. Wie viele Liter sind im Tank? Wie viel Prozent des ganzen Tanks sind das?',
     r'<p>Die Flüssigkeit füllt ein Kugelsegment mit \(h = 4\ \text{dm}\): \(V = \tfrac{1}{3}\pi \cdot 4^2 \cdot (18 - 4)\ \text{dm}^3 = \tfrac{224}{3}\pi\ \text{dm}^3 \approx 234.57\ \text{L}\).</p><p>Ganzer Tank: \(\tfrac{4}{3}\pi \cdot 6^3\ \text{dm}^3 = 288\pi\ \text{dm}^3 \approx 904.78\ \text{L}\). Anteil: \(\dfrac{224}{864} \approx 25.93\ \%\).</p><p class="komm">Der Tank ist zu einem Drittel der Höhe gefüllt, enthält aber nur gut einen Viertel: Unten ist die Kugel schmal.</p>', ''),
    ('3d', 3, r'Eine Kugel hat den Radius \(12\ \text{cm}\), ein Kugelsegment die Höhe \(4\ \text{cm}\). Berechne das Volumen des Segments und das Volumen des Kegels, der vom Schnittkreis zum Mittelpunkt führt, je als Vielfaches von \(\pi\). Prüfe: Zusammen ergeben sie den Kugelsektor.',
     r'<p>Segment: \(\tfrac{1}{3}\pi \cdot 4^2 \cdot (36 - 4)\ \text{cm}^3 = \tfrac{512}{3}\pi\ \text{cm}^3\).</p><p>Kegel: \(a^2 = 4 \cdot (24 - 4) = 80\), Höhe \(r - h = 8\ \text{cm}\), also \(\tfrac{1}{3}\pi \cdot 80 \cdot 8\ \text{cm}^3 = \tfrac{640}{3}\pi\ \text{cm}^3\).</p><p>Summe: \(\tfrac{1152}{3}\pi\ \text{cm}^3 = 384\pi\ \text{cm}^3\). Sektor: \(\tfrac{2}{3}\pi \cdot 12^2 \cdot 4\ \text{cm}^3 = 384\pi\ \text{cm}^3 \approx 1206.37\ \text{cm}^3\). Es stimmt.</p>', ''),
    ('3e', 2, r'Eine Kugel hat den Radius \(16\ \text{cm}\). Wie hoch muss eine Kugelkappe sein, damit sie einen Viertel der Kugeloberfläche ausmacht? Wie gross ist dann der Radius des Schnittkreises?',
     r'<p>\(2\pi r h = \tfrac{1}{4} \cdot 4\pi r^2 = \pi r^2\), also \(h = \tfrac{r}{2} = 8\ \text{cm}\).</p><p>\(a = \sqrt{8 \cdot (32 - 8)}\ \text{cm} = \sqrt{192}\ \text{cm} \approx 13.86\ \text{cm}\).</p>', ''),
])
k3 = kapitel(3, 'kugelteile', 'Kugelteile: Kappe, Segment, Sektor', 45,
             'Du unterscheidest Kugelkappe, Kugelsegment und Kugelsektor, bestimmst den Radius des Schnittkreises mit dem Hilfsdreieck und berechnest Fläche und Volumen der Kugelteile.',
             ('s4-2c-lp-kugelteile', 'Kugelteile: Kappe, Segment und Sektor'), sim3,
             ('s4-2c-lp-kontrolle-kugelteile', 'Kontrolle: Kugelteile'), fest3, RECHNER,
             [uebung('kappe', 'Schnittkreis und Kappe'), uebung('segment', 'Segment und Sektor')],
             auf3, 'Themenseite <a href="@TS@#darstellungen">4.2c, Abschnitt «Kugelteile»</a>, mit der Animation <a href="@TS@#anim-kugelteil">«Kugelteil»</a> und den Aufgaben A1 und A2 (Grenzfälle \\(h = r\\) und \\(h = 2r\\)).', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = simfig('sim4', '', 'Zusammengesetzte Körper aus Zylinder, Kegel und Halbkugel: zerlegen und wieder zusammensetzen',
              'Ein Körper aus Zylinder oder Kegel und einer oder zwei Halbkugeln; mit dem Regler «zerlegen» rücken die Teile auseinander',
              '<label>Körper <select data-p="form" aria-label="Körper wählen"><option value="silo">Silo: Zylinder und Halbkugel</option><option value="kapsel">Kapsel: Zylinder und zwei Halbkugeln</option><option value="tuete">Eistüte: Kegel und Halbkugel</option></select></label>',
              [regler('s4', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 1, 4, 2, '2 cm', 0.5),
               regler('s4', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 10, 4, '4 cm'),
               regler('s4', 't', '', 'zerlegen', 0, 100, 0, '0 %', 10)],
              r'Blau sind die Halbkugeln, grau der Zylinder oder der Kegel mit der Höhe \(h\). «zerlegen» zieht die Teile auseinander. Rot sind dann die Flächen, die im ganzen Körper innen liegen und nicht zur Oberfläche gehören.' + VERB)
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Zusammengesetzte Körper</div>
          <ol>
            <li><b>Zerlegen:</b> Aus welchen bekannten Körpern besteht er? Zylinder, Kegel, Halbkugel, Quader.</li>
            <li><b>Volumen:</b> Teile addieren. Was fehlt (Hohlraum, Mulde, Bohrung), wird abgezogen.</li>
            <li><b>Oberfläche:</b> Nur zählen, was aussen liegt. Wo sich zwei Teile berühren, fällt die Fläche an <b>beiden</b> weg. Die Wand einer Mulde oder eines Hohlraums kommt dazu.</li>
          </ol>
          <p><b>Bausteine:</b> Halbkugel \(V = \tfrac{2}{3}\pi r^3\), gewölbte Fläche \(2\pi r^2\). Zylinder \(V = \pi r^2 h\), Mantel \(2\pi r h\). Kegel \(V = \tfrac{1}{3}\pi r^2 h\) (Leitprogramm Pyramiden, Kegel und Stümpfe).</p>
          <p><b>Beispiel:</b> Auf einem Zylinder mit \(r = 6\ \text{cm}\) und \(h = 10\ \text{cm}\) sitzt eine Halbkugel mit demselben Radius.</p>
          <p>\(V = \pi \cdot 6^2 \cdot 10\ \text{cm}^3 + \tfrac{2}{3}\pi \cdot 6^3\ \text{cm}^3 = 360\pi\ \text{cm}^3 + 144\pi\ \text{cm}^3 = 504\pi\ \text{cm}^3 \approx 1583.36\ \text{cm}^3\).</p>
          <p>Oberfläche: Bodenkreis \(36\pi\), Mantel \(2\pi \cdot 6 \cdot 10 = 120\pi\), halbe Kugelfläche \(2\pi \cdot 6^2 = 72\pi\). Zusammen \(O = 228\pi\ \text{cm}^2 \approx 716.28\ \text{cm}^2\). Der Deckkreis des Zylinders und der Kreis der Halbkugel liegen innen.</p>
          <p><b>Hohlkugel:</b> \(V = \tfrac{4}{3}\pi \cdot (R^3 - r^3)\) mit Aussenradius \(R\) und Innenradius \(r\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Oberflächen der Teile einfach addieren: Die Berührungsflächen liegen innen und zählen nicht.</p>
          <p>Eine ganze Kugel rechnen, wo nur eine Halbkugel sitzt.</p>
          <p>Den Boden mitzählen oder weglassen, ohne den Text zu lesen: «Aussenfläche ohne Boden» und «ganze Oberfläche» sind verschiedene Fragen.</p>
          <p>Bei der Hohlkugel \(\tfrac{4}{3}\pi (R - r)^3\) rechnen: Abgezogen werden die Volumen, nicht die Radien.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Ein Poller besteht aus einem Zylinder mit dem Radius \(10\ \text{cm}\) und der Höhe \(60\ \text{cm}\) und einer Halbkugel obendrauf. Berechne sein Volumen und die Fläche, die gestrichen wird (alles ausser dem Boden), je auf zwei Dezimalen.',
     r'<p>\(V = \pi \cdot 10^2 \cdot 60\ \text{cm}^3 + \tfrac{2}{3}\pi \cdot 10^3\ \text{cm}^3 = \tfrac{20\,000}{3}\pi\ \text{cm}^3 \approx 20\,943.95\ \text{cm}^3\).</p><p>Gestrichen: Mantel \(2\pi \cdot 10 \cdot 60 = 1200\pi\) und halbe Kugelfläche \(2\pi \cdot 10^2 = 200\pi\), zusammen \(1400\pi\ \text{cm}^2 \approx 4398.23\ \text{cm}^2\).</p>', ''),
    ('4b', 3, r'Ein Gastank hat die Form eines Zylinders mit je einer Halbkugel an beiden Enden. Er ist im Ganzen \(5\ \text{m}\) lang und hat den Durchmesser \(1.2\ \text{m}\). Berechne sein Volumen in \(\text{m}^3\) und seine Oberfläche in \(\text{m}^2\), je auf zwei Dezimalen.',
     r'<p>\(r = 0.6\ \text{m}\). Die zwei Halbkugeln brauchen \(1.2\ \text{m}\) der Länge, der Zylinder ist \(3.8\ \text{m}\) lang.</p><p>\(V = \pi \cdot 0.6^2 \cdot 3.8\ \text{m}^3 + \tfrac{4}{3}\pi \cdot 0.6^3\ \text{m}^3 = 1.656\pi\ \text{m}^3 \approx 5.20\ \text{m}^3\).</p><p>\(O = 2\pi \cdot 0.6 \cdot 3.8\ \text{m}^2 + 4\pi \cdot 0.6^2\ \text{m}^2 = 6\pi\ \text{m}^2 \approx 18.85\ \text{m}^2\).</p>', ''),
    ('4c', 3, r'Eine Boje besteht aus einem Kegel (Radius \(6\ \text{dm}\), Höhe \(11\ \text{dm}\)) und einer Halbkugel mit demselben Radius, die auf der Grundfläche des Kegels sitzt. Berechne das Volumen in Litern, auf zwei Dezimalen.',
     r'<p>Kegel: \(\tfrac{1}{3}\pi \cdot 6^2 \cdot 11\ \text{dm}^3 = 132\pi\ \text{dm}^3\). Halbkugel: \(\tfrac{2}{3}\pi \cdot 6^3\ \text{dm}^3 = 144\pi\ \text{dm}^3\).</p><p>\(V = 276\pi\ \text{dm}^3 \approx 867.08\ \text{L}\).</p>', ''),
    ('4d', 2, r'Ein massiver Körper besteht aus einem Zylinder (\(r = 7\ \text{cm}\), \(h = 10\ \text{cm}\)) und einer Halbkugel mit demselben Radius, die auf dem Zylinder sitzt. Jemand addiert die ganze Oberfläche des Zylinders und die ganze Oberfläche der massiven Halbkugel und erhält \(385\pi\ \text{cm}^2\). Was ist falsch? Gib die richtige Oberfläche an.',
     r'<p>Die Berührungsfläche liegt innen. Sie fällt am Zylinder (Deckkreis) und an der Halbkugel (ebener Kreis) weg: zweimal \(49\pi\).</p><p>\(O = 385\pi\ \text{cm}^2 - 98\pi\ \text{cm}^2 = 287\pi\ \text{cm}^2 \approx 901.64\ \text{cm}^2\). Direkt: Bodenkreis \(49\pi\), Mantel \(140\pi\), halbe Kugelfläche \(98\pi\).</p>', ''),
    ('4e', 2, r'Eine Hohlkugel hat den Aussendurchmesser \(20\ \text{cm}\) und eine Wand von \(1\ \text{cm}\) Stärke. Wie viel Material steckt in der Wand?',
     r'<p>\(R = 10\ \text{cm}\), \(r = 9\ \text{cm}\): \(V = \tfrac{4}{3}\pi \cdot (10^3 - 9^3)\ \text{cm}^3 = \tfrac{4}{3}\pi \cdot 271\ \text{cm}^3 \approx 1135.16\ \text{cm}^3\).</p>', ''),
])
k4 = kapitel(4, 'zusammengesetzt', 'Zusammengesetzte Körper', 45,
             'Du zerlegst einen Körper in Zylinder, Kegel und Halbkugeln, berechnest sein Volumen als Summe oder Differenz und entscheidest bei der Oberfläche, welche Flächen aussen liegen.',
             ('s4-2c-lp-zusammen', 'Zusammengesetzte Körper: zerlegen und zählen, was aussen liegt'), sim4,
             ('s4-2c-lp-kontrolle-zusammen', 'Kontrolle: zusammengesetzte Körper'), fest4, RECHNER,
             [uebung('zusammen-v', 'Volumen zusammengesetzter Körper'), uebung('zusammen-o', 'Welche Flächen zählen?')],
             auf4, 'Themenseite <a href="@TS@#typen">4.2c, Abschnitt «Zusammengesetzte Körper»</a>, Beispiel 3 und Aufgabe A6 (Silo).', 'K2')

# ------------------------------------------------------------------ Kapitel 5
sim5 = simfig('sim5', '', 'Zwei ähnliche Kugeln: Streckfaktor, Oberfläche, Volumen und Masse',
              'Zwei Kugeln nebeneinander: links die Ausgangskugel mit dem Radius r, rechts die Kugel mit dem Radius k mal r',
              '<label>Material <select data-p="stoff" aria-label="Material wählen"><option value="stahl">Stahl</option><option value="beton">Beton</option><option value="wasser">Wasser</option></select></label>',
              [regler('s5', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 1, 3, 1, '1 cm', 0.5),
               regler('s5', 'k', '', 'Faktor <span class="var">k</span>', 0.5, 3, 1, '1', 0.5)],
              r'Links die Ausgangskugel, rechts die zweite Kugel mit dem \(k\)-fachen Radius. Die Zeile darunter zeigt Oberfläche, Volumen und Masse beider Kugeln. Dichten wie auf der Themenseite: Stahl \(7.85\ \text{g/cm}^3\), Beton \(2.4\ \text{g/cm}^3\), Wasser \(1\ \text{g/cm}^3\). Wonach eine Aufgabe fragt, zeigt die Zeile erst nach dem ✓.')
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ähnlichkeit und Dichte</div>
          <p><b>Alle Kugeln sind zueinander ähnlich.</b> Wie bei den ähnlichen Pyramiden und Kegeln (Leitprogramm Pyramiden, Kegel und Stümpfe) gilt: Wird der Radius mit dem Faktor \(k\) gestreckt, so ändern sich</p>
          <ul>
            <li>alle Längen (Radius, Durchmesser, Umfang) mit \(k\),</li>
            <li>alle Flächen (Oberfläche, Grosskreis) mit \(k^2\),</li>
            <li>das Volumen mit \(k^3\), und bei gleichem Material auch die Masse.</li>
          </ul>
          <p><b>Beispiel:</b> sechsfacher Radius, \(k = 6\): Die Oberfläche ist \(36\)-mal, das Volumen \(216\)-mal so gross.</p>
          <p>Rückwärts: Aus dem Faktor der Oberfläche die Wurzel, aus dem Faktor des Volumens die dritte Wurzel ziehen, das gibt \(k\).</p>
          <p><b>Dichte:</b> Die Dichte \(\rho\) sagt, wie viel Masse in einer Volumeneinheit steckt.</p>
          <p>\[ m = \rho \cdot V \qquad \rho = \frac{m}{V} \]</p>
          <p>\[ 1\ \text{g/cm}^3 = 1\ \text{kg/dm}^3 = 1\ \text{kg/L} = 1\ \text{t/m}^3 = 1000\ \text{kg/m}^3 \]</p>
          <p>Werte wie auf der Themenseite: Stahl \(7.85\ \text{g/cm}^3\), Beton \(2.4\ \text{t/m}^3\), Wasser \(1\ \text{kg/L}\).</p>
          <p><b>Beispiel:</b> Eine Betonkugel hat den Durchmesser \(20\ \text{cm}\), also \(r = 1\ \text{dm}\). \(V = \tfrac{4}{3}\pi \cdot 1^3\ \text{dm}^3 \approx 4.19\ \text{dm}^3\). Mit \(\rho = 2.4\ \text{kg/dm}^3\): \(m = 2.4 \cdot \tfrac{4}{3}\pi\ \text{kg} \approx 10.05\ \text{kg}\).</p>
          <p class="komm">Wähle die Längeneinheit so, dass sie zur Dichte passt: Zentimeter zu \(\text{g/cm}^3\), Dezimeter zu \(\text{kg/dm}^3\), Meter zu \(\text{t/m}^3\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Doppelter Radius, doppeltes Volumen»: Das Volumen wird achtmal so gross, die Oberfläche viermal.</p>
          <p>Einheiten mischen: Zentimeter mit \(\text{t/m}^3\) verrechnen gibt eine sinnlose Zahl.</p>
          <p>Bei der Dichte mit \(100\) umrechnen: \(1\ \text{g/cm}^3\) sind \(1000\ \text{kg/m}^3\).</p>
          <p>Die Dichte mit der Oberfläche multiplizieren: Die Masse hängt am Volumen.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 12, [
    ('5a', 2, r'Eine Kugel hat den Radius \(4\ \text{cm}\), eine zweite den Radius \(10\ \text{cm}\). Wie viel mal so gross sind Oberfläche und Volumen der zweiten Kugel?',
     r'<p>\(k = 10 : 4 = 2.5\). Oberfläche: \(k^2 = 6.25\)-mal. Volumen: \(k^3 = 15.625\)-mal.</p>', ''),
    ('5b', 2, r'Ein kugelförmiger Ballon wird aufgeblasen, bis sein Volumen \(125\)-mal so gross ist wie am Anfang. Mit welchem Faktor sind sein Radius und seine Oberfläche gewachsen?',
     r'<p>\(k^3 = 125\), also \(k = \sqrt[3]{125} = 5\): Der Radius ist \(5\)-mal, die Oberfläche \(k^2 = 25\)-mal so gross.</p>', ''),
    ('5c', 3, r'Eine Stahlkugel hat den Durchmesser \(10\ \text{cm}\). Stahl hat die Dichte \(7.85\ \text{g/cm}^3\). Wie schwer ist die Kugel in Kilogramm? Wie schwer wäre eine Stahlkugel mit dem halben Durchmesser?',
     r'<p>\(r = 5\ \text{cm}\): \(V = \tfrac{4}{3}\pi \cdot 5^3\ \text{cm}^3 \approx 523.60\ \text{cm}^3\), \(m = 7.85 \cdot V \approx 4110.25\ \text{g} \approx 4.11\ \text{kg}\).</p><p>Halber Durchmesser: \(k = \tfrac{1}{2}\), die Masse ist \(k^3 = \tfrac{1}{8}\) davon, rund \(513.78\ \text{g}\).</p>', ''),
    ('5d', 3, r'Eine Betonkugel hat den Durchmesser \(80\ \text{cm}\). Beton hat die Dichte \(2.4\ \text{t/m}^3\). Ein Hubwagen trägt höchstens \(600\ \text{kg}\). Reicht er?',
     r'<p>\(r = 4\ \text{dm}\): \(V = \tfrac{4}{3}\pi \cdot 4^3\ \text{dm}^3 \approx 268.08\ \text{dm}^3\).</p><p>\(2.4\ \text{t/m}^3 = 2.4\ \text{kg/dm}^3\), also \(m = 2.4 \cdot V \approx 643.40\ \text{kg}\). Der Hubwagen reicht nicht.</p>', ''),
    ('5e', 2, r'Eine Kugel mit dem Durchmesser \(8.4\ \text{cm}\) wiegt \(838\ \text{g}\). Welche Dichte hat ihr Material, in \(\text{g/cm}^3\) und in \(\text{kg/m}^3\)?',
     r'<p>\(r = 4.2\ \text{cm}\): \(V = \tfrac{4}{3}\pi \cdot 4.2^3\ \text{cm}^3 \approx 310.34\ \text{cm}^3\).</p><p>\(\rho = \dfrac{m}{V} \approx \dfrac{838}{310.34}\ \text{g/cm}^3 \approx 2.70\ \text{g/cm}^3 \approx 2700\ \text{kg/m}^3\).</p>', ''),
])
k5 = kapitel(5, 'aehnlichkeit-dichte', 'Ähnlichkeit und Dichte', 40,
             'Du nutzt, dass alle Kugeln ähnlich sind: Aus dem Streckfaktor der Radien schliesst du auf Oberfläche und Volumen und umgekehrt. Mit der Dichte berechnest du Massen und rechnest ihre Einheiten um.',
             ('s4-2c-lp-aehnlich-dichte', 'Ähnliche Kugeln und die Dichte'), sim5,
             ('s4-2c-lp-kontrolle-aehnlich-dichte', 'Kontrolle: Ähnlichkeit und Dichte'), fest5, RECHNER,
             [uebung('aehnlich', 'Streckfaktor, Oberfläche, Volumen'), uebung('masse', 'Wie schwer ist die Kugel?'), uebung('dichte-einh', 'Dichte umrechnen')],
             auf5, 'Themenseite <a href="@TS@#theorie">4.2c, Abschnitt «Ähnlichkeit und Anwendungen»</a>, Beispiel 4 und die Aufgaben A4 (Heissluftballon) und A5 (Eiskugel).', 'K3 · K2')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/kugel/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.2 · Kapitel 1–5</span><span class="zeit">≈ 40 min · 24 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Taschenrechner. Die Formeln stehen auf dem Blatt.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>21 – 24 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>16 – 20 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>10 – 15 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 9 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2, G3 → 2; G4 → 3; G5 → 4; G6, G7 → 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/stereometrie.html">Lernpfad 4.2 Stereometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Kugel und zusammengesetzte Körper, Version 1.0 (27.12.2026). Gebaut aus scripts/lp/kugel/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst, Aufgabenleiste und Übungen wie im
     Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/), Bereichsfarbe Violett wie in den Leitprogrammen
     des Schwerpunktfachs.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 «Stereometrie» (Geometrie) — die drei Kompetenzen, wörtlich wie in
     der RLP-Box der Themenseite schwerpunkt/s4-2c-kugel.html (kein Vermerk «ohne Hilfsmittel»):
       K1  «geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder,
            Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben»
       K2  «deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen,
            Oberfläche) berechnen»
       K3  «die Ähnlichkeit für Berechnungen im Raum nutzen»
     Dieses Leitprogramm deckt den Teil c des Teilgebiets: die Kugel, ihre Teile und zusammengesetzte Körper.

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Kugel und Kugelteile beschreiben (Mittelpunkt, Radius, Grosskreis, Schnittkreis, Kappe/Segment/Sektor) | 1, 3 | 1b, 1c, 3a | G2, G4a
       K2 Volumen, Oberfläche, Radius, Schnittkreis, Kugelteile, zusammengesetzte Körper berechnen            | 1–5  | 1a–1e, 2a–2e, 3b–3e, 4a–4e, 5c–5e | G1–G5, G7
       K3 Ähnlichkeit im Raum (k, k², k³)                                                                      | 5    | 5a, 5b, 5c (zweiter Teil) | G6

     Abgrenzung:
       Kreisformeln, Pythagoras (GF 5.2a, 5.2c), Ähnlichkeit in der Ebene mit k und k² (GF 5.2d, Leitprogramm
       aehnlichkeit.html), Zylinder und das Prinzip von Cavalieri (SP 4.2a, Leitprogramm prismen-zylinder.html),
       Kegelvolumen mit dem Faktor 1/3 (SP 4.2b, Leitprogramm pyramiden-kegel-stuempfe.html) sind Vorwissen:
       Vortest mit Verweis, je ein Satz, keine neue Herleitung, keine der dortigen festen Aufgaben.
       Das Kegelvolumen wird in Kapitel 1 und 4 nur gebraucht, nicht hergeleitet. Der Kegelmantel kommt nicht vor
       (zusammengesetzte Körper mit Kegel nur beim Volumen). Die Ähnlichkeit im Raum (k³) wird hier für die Kugel
       eingeführt, weil die Themenseite 4.2c sie so behandelt; für Pyramide und Kegel steht sie auf 4.2b.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | s4-2b-pyramide-kegel (Themenseite SP 4.2b) | — | — | — | 10
       1 | Kugel beschreiben; V = 4/3 π r³ mit Cavalieri (Halbkugel gegen Zylinder ohne Kegel); Schnittkreis; 2 : 3 | s4-2c-lp-volumen, -kontrolle-volumen | Schnitt wandert durch Halbkugel und Vergleichskörper, 6 Aufgaben | d = 15 cm (eigenes); Verhältnis 2 : 3 (Themenseite Einstieg) | d statt r; r² statt r³; eine Höhe statt jeder | 40
       2 | O = 4πr² aus dem Volumen; Mantel des engsten Zylinders; r aus O und V, positive Lösung | s4-2c-lp-oberflaeche, -kontrolle-oberflaeche, g1-4-ti30x-potenzen-wurzeln (Themenseite GF 1.4) | Kugel im engsten Zylinder, 6 Aufgaben | r = 6.5; O = 250; V = 800 (eigene) | π statt 4π; Quadratwurzel statt dritte Wurzel | 45
       3 | Kappe (Fläche), Segment, Sektor (Körper); Hilfsdreieck r − h, a, r | s4-2c-lp-kugelteile, -kontrolle-kugelteile | Querschnitt mit Hilfsdreieck, 6 Aufgaben | r = 8.5, h = 1 (eigenes) | Kappe/Segment; h vom Mittelpunkt; a statt r | 45
       4 | zerlegen; Volumen addieren/abziehen; welche Flächen zählen | s4-2c-lp-zusammen, -kontrolle-zusammen | Silo, Kapsel, Eistüte zum Zerlegen, 5 Aufgaben | Zylinder r = 6, h = 10 mit Halbkugel (eigenes; das Silo der Themenseite hat r = 3, dort ist 2/3 π r³ = 2 π r² in Zahlen) | Oberflächen addieren; ganze statt halbe Kugel | 45
       5 | alle Kugeln ähnlich: k, k², k³; m = ρ · V; Dichteeinheiten | s4-2c-lp-aehnlich-dichte, -kontrolle-aehnlich-dichte | zwei Kugeln mit Faktor k und Material, 5 Aufgaben | k = 6; Betonkugel d = 20 cm; Dichten (Themenseite «Ähnlichkeit und Anwendungen») | doppelter Radius, doppeltes Volumen; Faktor 100 | 40
       Gesamttest | 40
     Zeiten: 10 + 40 + 45 + 45 + 45 + 40 + 40 = 265 min (knapp 6 Lektionen à 45 min). Clips: 10 eigene + 2 bestehende.
     Punkte: Vortest 10, Kapitel 12 · 13 · 13 · 13 · 12, Gesamttest 24.
     Runden, eine Regel für Seite, Clips und Gesamttest: Was nicht aufgeht, auf zwei Dezimalen (Endnullen bleiben
     stehen); was aufgeht, genau. Beispiele ohne Zahlengleichheit: keine Kugel mit r = 3 dort, wo Volumen und
     Oberfläche nebeneinander stehen (beide 36π), kein Silo mit r = 3 (Halbkugel: 18π und 18π), kein Zylinder mit
     r = 2 neben Mantel und Volumen.

     Kern: V = 4/3 π r³ mit Begründung, O = 4πr², r aus V und O, Schnittkreis und Hilfsdreieck, Kappe/Segment/Sektor,
     zusammengesetzte Körper, k/k²/k³, m = ρ · V. Vertiefung: 1b (zweiter Teil), 2e, 3d.
     Bewusst weggelassen: Herleitung der Formeln für Kappe, Segment und Sektor (auch die Themenseite gibt sie nur an);
     Kugelschicht und Kugelzone (nicht auf der Themenseite); Kegelmantel in zusammengesetzten Körpern (4.2b);
     Erdkugel-Aufgaben (Themenseite Beispiel 1; das Leitprogramm Kreis und Kreisteile hat eine im Gesamttest);
     eigene Aussagen zur Bedienung des TI-30X (nur der bestehende Clip zu GF 1.4).

     Konventionen wie auf der Themenseite: r Kugelradius, h Höhe der Kappe vom Pol, a Radius des Schnittkreises,
     V = 4/3 π r³, O = 4πr², Kappe A = 2πrh, Segment V = πh²/3 · (3r − h), Sektor V = 2πr²h/3; Dezimalpunkt; π-Taste,
     Runden erst am Schluss.
     Bewusst anders als auf der Themenseite (gemeldet im Baubericht):
       Liter: Die Themenseite schreibt «l» und «Liter»; hier immer \\text{L} (STYLEGUIDE §2.3).
       Der Abstand der Schnittebene vom Mittelpunkt heisst hier d (Kapitel 1) bzw. r − h (Kapitel 3).
     Farben: Kugel und Radius r blau, Schnittkreis/Schnittfläche/Radius a orange, Höhe h grün, Fehler und innen
     liegende Flächen rot, Vergleichskörper neutral.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten →
     ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/kugel/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Kugel und zusammengesetzte Körper</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 265 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.2c</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Volumen der Kugel</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Oberfläche, Radius</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Kugelteile</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Zusammengesetzte Körper</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Ähnlichkeit, Dichte</span></a></li>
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
          <li><b>② Tüfteln:</b> Du stellst Regler und Schalter, bis die Leiste ✓ zeigt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 (Geometrie: Stereometrie):</p>
        <ul>
          <li><b>K1</b> geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder, Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben — hier für die Kugel und ihre Teile: Kapitel 1 und 3</li>
          <li><b>K2</b> deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen, Oberfläche) berechnen — hier für Kugel, Kugelteile und zusammengesetzte Körper: Kapitel 1 bis 5</li>
          <li><b>K3</b> die Ähnlichkeit für Berechnungen im Raum nutzen — hier für Kugeln: Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">Der Taschenrechner ist in allen Kapiteln erlaubt. Gerechnet wird mit der π-Taste, gerundet erst am Schluss: was nicht aufgeht, auf zwei Dezimalen; was aufgeht, gibst du genau an.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Kreisformeln, Pythagoras, Zylinder und das Prinzip von Cavalieri, das Volumen des Kegels, Ähnlichkeit in der Ebene. Nicht hier: Prisma und Zylinder (4.2a), Pyramide, Kegel und Stümpfe (4.2b).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Kugel und zusammengesetzte Körper · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 45 · K3 45 · K4 45 · K5 40 · Gesamttest 40 = 265 min
assert 10 + 40 + 45 + 45 + 45 + 40 + 40 == 265
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
body = body.replace('@TS@', TS)
assert '@' not in re.sub(r'<!--.*?-->', '', body, flags=re.S), 'Platzhalter übrig'
assert 'ß' not in body
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\)([.;])(?=[\s<])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
# Seitenskript: die drei Teile, dazu die Sperrliste aus fest.json (eine Quelle für Seite und Prüfer).
js = ''.join(open(SP + 'teile/' + t).read() for t in ('1-kern.js', '2-sims.js', '3-uebungen.js'))
sperre = sorted(set(json.load(open(SP + 'fest.json'))['sperre']))
assert '/*@SPERRE@*/[]' in js
js = js.replace('/*@SPERRE@*/[]', json.dumps(sperre, ensure_ascii=False))
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(sperre), 'gesperrte Schlüssel')
