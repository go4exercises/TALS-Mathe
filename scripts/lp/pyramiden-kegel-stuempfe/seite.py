"""Baut leitprogramme/pyramiden-kegel-stuempfe.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/pyramiden-kegel-stuempfe/seite.py

Leitprogramm zur Themenseite SP 4.2b (schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html). Liest Kopf (inkl. <style>) und
Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (teile/*.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/prismen-zylinder.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-pyramiden-kegel-stuempfe-thema, lp-pyramiden-kegel-stuempfe-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegen teile/*.js und fest.json
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/pyramiden-kegel-stuempfe.html'
NAME = 'Pyramiden, Kegel und Stümpfe'
MARKE = '\n/* ════════ Pyramiden, Kegel und Stümpfe'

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
    alt = alt.replace('lp-prismen-zylinder-', 'lp-pyramiden-kegel-stuempfe-')
    alt = alt.replace('\n/* ════════ Prismen und Zylinder', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Prismen und Zylinder', '<script>\n/* Leitprogramm Pyramiden, Kegel und Stümpfe', 1)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(MARKE)]
i = alt.index('<script>\n  window.MathJax')
j = alt.index('<script>\n/* Leitprogramm Pyramiden, Kegel und Stümpfe')
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Pyramiden, Kegel und Stümpfe (27.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Raumbilder) wie im Leitprogramm Prismen und Zylinder.
   Farben: Grundfläche, Grundkante und Radius blau; Mantel, Seitenhöhe und Mantellinie orange; Körperhöhe grün;
   Seitenkante in Tinte; Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:520px}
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
/* Raumbilder: Grundfläche blau, Mantel orange, Höhe grün; verdeckte Kanten gestrichelt */
.rk-g{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.8;stroke-linejoin:round}
.rk-m{fill:var(--orange-hell);stroke:var(--orange);stroke-width:1.8;stroke-linejoin:round}
.rk-offen{fill:none;stroke:var(--blau);stroke-width:1.8}
.rk-ohne{stroke:none}
.rk-fest{stroke-width:1.6}
.rk-fuge{stroke:var(--orange-hell);stroke-width:.8}
.rk-mk{stroke:var(--orange);stroke-width:1.8;stroke-linecap:round}
.rk-k{stroke:var(--tinte);stroke-width:1.8;stroke-linecap:round}
.rk-v{fill:none;stroke:var(--tinte-2);stroke-width:1.1;stroke-dasharray:4 4}
.rk-s{fill:none;stroke:var(--tinte-2);stroke-width:.7;opacity:.75}
.rk-h{stroke:var(--gruen);stroke-width:3.2;stroke-linecap:round}
.rk-hg{stroke-dasharray:6 4}
.rk-u{stroke:var(--orange);stroke-width:3.2;stroke-linecap:round}
.rk-r{stroke:var(--blau);stroke-width:2.4;stroke-linecap:round}
.rk-p{fill:var(--blau)}
.rk-rw{fill:none;stroke:var(--tinte);stroke-width:1.2}
.rk-hilf{stroke:var(--tinte-2);stroke-width:1.4;stroke-dasharray:5 4}
.rk-t{font-family:var(--sans);font-size:14px;fill:var(--tinte);paint-order:stroke;stroke:var(--karte);stroke-width:4px;stroke-linejoin:round}
.rk-var{font-family:var(--serif);font-style:italic;font-size:17px}
.rk-blau{fill:var(--blau)} .rk-orange{fill:var(--orange)} .rk-gruen{fill:var(--gruen)}
/* Am Handy ist das Bild schmaler als sein Koordinatenraster: grössere Schrift, damit sie lesbar bleibt. */
@media(max-width:560px){.rk-t{font-size:18px} .rk-var{font-size:21px}}
/* Stützdreiecke (Kapitel 1), Seitenkante, abgehobene Spitze (Kapitel 4) */
.rk-st1{fill:var(--orange-hell);fill-opacity:.85;stroke:none}
.rk-st2{fill:var(--papier-2);fill-opacity:.85;stroke:none}
.rk-sk{stroke:var(--tinte);stroke-width:3.2;stroke-linecap:round}
.rk-kl{fill:var(--lila-hell);stroke:var(--lila-rand);stroke-width:1.8;stroke-linejoin:round}
/* Figuren in Aufgaben */
.aufg-bild{display:block;width:100%;max-width:300px;height:auto;margin:8px 0 2px}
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
GANZ = ('<p class="eingabehilfe">In die Felder gehört nur die Zahl, ohne Einheit. Dezimalzahlen schreibst du mit Punkt: <code>12.5</code>.</p>')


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



TS = '../schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html'

# ------------------------------------------------------------------ Kapitel 0
k0 = r'''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 5.2 · GF 5.4 · SP 4.1 · SP 4.2a</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Pyramide und Kegel sind spitze Verwandte von Prisma und Zylinder. Du brauchst hier das rechtwinklige Hilfsdreieck im Raum, den Kreissektor, die Strahlensätze, die Winkelfunktionen und das Volumen des Zylinders. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Rechtwinklige Dreiecke: Die Katheten messen \(11\ \text{cm}\) und \(60\ \text{cm}\). Wie lang ist die Hypotenuse? Die Hypotenuse misst \(8.5\ \text{cm}\), eine Kathete \(4\ \text{cm}\). Wie lang ist die andere Kathete?',
     r'<p>\(\sqrt{11^2 + 60^2}\ \text{cm} = \sqrt{3721}\ \text{cm} = 61\ \text{cm}\); \(\sqrt{8.5^2 - 4^2}\ \text{cm} = \sqrt{56.25}\ \text{cm} = 7.5\ \text{cm}\).</p><p class="komm">Unsicher? Leitprogramm <a href="raumgeometrie-grundlagen.html#k3">Raumgeometrie: Grundlagen</a>, Kapitel 3. Dort lernst du auch, das rechtwinklige Hilfsdreieck in einem Körper zu finden.</p>', ''),
    ('0b', 2, r'Ein Kreissektor hat den Radius \(12\ \text{cm}\) und den Winkel \(150^\circ\). Berechne die Länge seines Bogens und seinen Flächeninhalt, je auf zwei Dezimalen.',
     r'<p>Bogen: \(b = 2\pi \cdot 12 \cdot \tfrac{150}{360}\ \text{cm} = 10\pi\ \text{cm} \approx 31.42\ \text{cm}\). Fläche: \(A = \pi \cdot 12^2 \cdot \tfrac{150}{360}\ \text{cm}^2 = 60\pi\ \text{cm}^2 \approx 188.50\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="kreis-kreisteile.html#k3">Kreis und Kreisteile</a>, Kapitel 3.</p>', ''),
    ('0c', 2, r'Ein Dreieck ist \(12\ \text{cm}\) hoch, seine Grundseite misst \(9\ \text{cm}\). Eine Parallele zur Grundseite verläuft \(4\ \text{cm}\) unter der Spitze. Wie lang ist die Strecke, die das Dreieck aus der Parallelen schneidet? Eine Figur mit dem Flächeninhalt \(5\ \text{cm}^2\) wird mit dem Faktor \(k = 3\) gestreckt. Wie gross ist der Flächeninhalt danach?',
     r'<p>Strahlensatz: Die Strecke verhält sich zur Grundseite wie \(4 : 12\), also \(\tfrac{1}{3} \cdot 9\ \text{cm} = 3\ \text{cm}\).</p><p>Flächen ändern mit \(k^2\): \(5 \cdot 3^2\ \text{cm}^2 = 45\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="aehnlichkeit.html#k2">Ähnlichkeit</a>, Kapitel 2 und 3.</p>', ''),
    ('0d', 2, r'In einem rechtwinkligen Dreieck messen die Katheten \(5\ \text{cm}\) und \(8\ \text{cm}\). Wie gross ist der Winkel, der der kürzeren Kathete gegenüberliegt? Runde auf zwei Dezimalen.',
     r'<p>\(\tan(\varphi) = \tfrac{5}{8}\), also \(\varphi = \arctan\left(\tfrac{5}{8}\right) \approx 32.01^\circ\).</p><p class="komm">Unsicher? Leitprogramm <a href="trigonometrische-berechnungen.html#k2">Trigonometrische Berechnungen</a>, Kapitel 2.</p>', ''),
    ('0e', 2, r'Ein Zylinder hat den Radius \(6\ \text{cm}\) und die Höhe \(3.5\ \text{cm}\). Berechne sein Volumen und seinen Mantel, je auf zwei Dezimalen.',
     r'<p>\(V = \pi r^2 h = \pi \cdot 6^2 \cdot 3.5\ \text{cm}^3\) \(= 126\pi\ \text{cm}^3 \approx 395.84\ \text{cm}^3\);</p><p>\(M = 2\pi r h = 2\pi \cdot 6 \cdot 3.5\ \text{cm}^2\) \(= 42\pi\ \text{cm}^2 \approx 131.95\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="prismen-zylinder.html#k3">Prismen und Zylinder</a>, Kapitel 3. Aus Kapitel 4 dort brauchst du hier auch das Prinzip von Cavalieri.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = r'''      <figure class="sim sim-gross" id="sim1" aria-label="Gerade quadratische Pyramide mit zwei Stützdreiecken, drehbar">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Pyramide im Schrägbild; die beiden Stützdreiecke lassen sich einblenden"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label><input type="checkbox" data-p="d1"> Stützdreieck mit \(h_s\)</label>
          <label><input type="checkbox" data-p="d2"> Stützdreieck mit \(s\)</label>
        </div>
        <div class="sl-row">
          ''' + regler('s1', 'a', 'akz-blau', 'Grundkante <span class="var">a</span>', 2, 10, 6, '6 cm') + '''
          ''' + regler('s1', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 1, 12, 4, '4 cm') + '''
          ''' + regler('s1', 'w', '', 'drehen', -60, 60, 25, '25°', 5) + r'''
        </div>
        <figcaption>Blau beschriftet ist die Grundkante \(a\), orange die Seitenhöhe \(h_s\), grün die Höhe \(h\). Das erste Stützdreieck reicht von der Mitte der Grundfläche zur Mitte einer Grundkante, das zweite zu einer Ecke; \(d\) ist die Diagonale der Grundfläche. Die Zeile unter dem Bild rechnet mit; wonach eine Aufgabe fragt, zeigt sie erst nach dem ✓.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die gerade Pyramide</div>
          <p><b>So entsteht sie:</b> Alle Ecken eines Vielecks, der <b>Grundfläche</b> \(G\), werden mit einem Punkt ausserhalb seiner Ebene verbunden, der <b>Spitze</b> \(S\). Die Seitenflächen sind Dreiecke; zusammen bilden sie den <b>Mantel</b> \(M\). Eine Pyramide über einem \(n\)-Eck hat \(n + 1\) Ecken, \(2n\) Kanten und \(n + 1\) Flächen.</p>
          <p><b>Gerade</b> heisst die Pyramide, wenn die Spitze senkrecht über dem Mittelpunkt der Grundfläche liegt (beim Quadrat und beim Rechteck ist das der Schnittpunkt der Diagonalen). Hier ist die Grundfläche ein Quadrat mit der Grundkante \(a\).</p>
          <p><b>Drei Strecken, drei Namen:</b></p>
          <ul>
            <li>Die <b>Höhe</b> \(h\) steht senkrecht auf der Grundfläche: von der Spitze zum Mittelpunkt.</li>
            <li>Die <b>Seitenhöhe</b> \(h_s\) ist die Höhe eines Seitendreiecks: von der Spitze zur Mitte einer Grundkante.</li>
            <li>Die <b>Seitenkante</b> \(s\) läuft von der Spitze zu einer Ecke.</li>
          </ul>
          <p><b>Zwei Stützdreiecke:</b> Im Leitprogramm «Raumgeometrie: Grundlagen» hiessen sie Hilfsdreiecke, hier heissen sie Stützdreiecke — es ist dasselbe. Die Höhe steht senkrecht auf der Grundfläche, also senkrecht auf jeder Strecke, die in der Grundfläche durch ihren Fusspunkt geht. Darum sind beide Dreiecke beim Fusspunkt rechtwinklig, und \(h\) ist in beiden eine Kathete.</p>
          <p>\[ h_s = \sqrt{h^2 + \left(\tfrac{a}{2}\right)^2} \]</p>
          <p>\[ s = \sqrt{h^2 + \left(\tfrac{d}{2}\right)^2} \quad\text{mit } \tfrac{d}{2} = \tfrac{a\sqrt{2}}{2} \]</p>
          <p>In beiden Dreiecken ist \(h\) eine Kathete, also kürzer als die Hypotenuse. Und weil \(\tfrac{d}{2}\) länger ist als \(\tfrac{a}{2}\), ist \(s\) länger als \(h_s\). Es gilt immer \(h \lt h_s \lt s\).</p>
          <p><b>Mantel und Oberfläche:</b> Der Mantel besteht aus vier gleichen Dreiecken mit der Grundseite \(a\) und der Höhe \(h_s\).</p>
          <p>\[ M = 4 \cdot \tfrac{1}{2} \cdot a \cdot h_s = 2 \cdot a \cdot h_s \qquad\quad O = a^2 + M \]</p>
          <p><b>Beispiel:</b> \(a = 16\ \text{cm}\), \(h = 15\ \text{cm}\). \(h_s = \sqrt{15^2 + 8^2}\ \text{cm} = 17\ \text{cm}\); \(s = \sqrt{15^2 + 128}\ \text{cm} = \sqrt{353}\ \text{cm} \approx 18.79\ \text{cm}\); \(M = 2 \cdot 16 \cdot 17\ \text{cm}^2 = 544\ \text{cm}^2\); \(O = 256\ \text{cm}^2 + 544\ \text{cm}^2 = 800\ \text{cm}^2\).</p>
          <p class="komm">Ist die Grundfläche ein Rechteck, so gibt es zwei verschiedene Seitenhöhen: Die Seitenhöhe über einer Grundkante rechnest du mit der halben <b>anderen</b> Rechteckseite.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Mantel mit der Höhe \(h\) rechnen: Die Höhe eines Seitendreiecks ist \(h_s\), nicht \(h\). Im Beispiel gäbe \(2 \cdot 16 \cdot 15 = 480\) statt \(544\).</p>
          <p>Die ganze Grundkante ins Stützdreieck setzen: Vom Mittelpunkt bis zur Kante ist es nur \(\tfrac{a}{2}\).</p>
          <p>Seitenhöhe und Seitenkante verwechseln: \(h_s\) endet in der Mitte einer Kante, \(s\) in einer Ecke.</p>
          <p>Bei der Oberfläche zwei Grundflächen zählen: Die Pyramide hat nur eine, oben ist die Spitze.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 2, r'Wie viele Ecken, Kanten und Flächen hat eine Pyramide über einem Sechseck? Eine andere Pyramide hat \(16\) Kanten: Welche Form hat ihre Grundfläche?',
     r'<p>Sechseck: \(6 + 1 = 7\) Ecken, \(2 \cdot 6 = 12\) Kanten, \(6 + 1 = 7\) Flächen.</p><p>\(16\) Kanten: \(2n = 16\), also \(n = 8\). Die Grundfläche ist ein Achteck.</p>', ''),
    ('1b', 3, r'Eine gerade quadratische Pyramide hat die Grundkante \(12\ \text{cm}\) und die Höhe \(8\ \text{cm}\). Berechne die Seitenhöhe, die Seitenkante, den Mantel und die Oberfläche.',
     r'<p>\(h_s = \sqrt{8^2 + 6^2}\ \text{cm} = 10\ \text{cm}\); \(s = \sqrt{8^2 + 72}\ \text{cm} = \sqrt{136}\ \text{cm} \approx 11.66\ \text{cm}\) (\(\tfrac{d}{2} = 6\sqrt{2}\), im Quadrat \(72\)).</p><p>\(M = 2 \cdot 12 \cdot 10\ \text{cm}^2 = 240\ \text{cm}^2\); \(O = 144\ \text{cm}^2 + 240\ \text{cm}^2 = 384\ \text{cm}^2\).</p>', ''),
    ('1c', 2, r'Eine Pyramide hat die Grundkante \(18\ \text{cm}\) und die Höhe \(12\ \text{cm}\). Jemand rechnet für den Mantel \(2 \cdot 18 \cdot 12 = 432\ \text{cm}^2\). Was ist falsch? Gib den richtigen Mantel an.',
     r'<p>Gerechnet wurde mit der Höhe \(h\) der Pyramide. Die Höhe eines Seitendreiecks ist die Seitenhöhe: \(h_s = \sqrt{12^2 + 9^2}\ \text{cm} = 15\ \text{cm}\).</p><p>\(M = 2 \cdot 18 \cdot 15\ \text{cm}^2 = 540\ \text{cm}^2\).</p>', ''),
    ('1d', 3, r'Ein Turmdach hat die Form einer geraden quadratischen Pyramide. Die Grundkante misst \(6\ \text{m}\), jede Seitenkante \(9\ \text{m}\). Wie hoch ist das Dach, und wie gross ist die Dachfläche? Runde auf zwei Dezimalen.',
     r'<p>Höhe: \(\left(\tfrac{d}{2}\right)^2 = \left(3\sqrt{2}\right)^2 = 18\), also \(h = \sqrt{9^2 - 18}\ \text{m} = \sqrt{63}\ \text{m} \approx 7.94\ \text{m}\).</p><p>Seitenhöhe: Jede Dachfläche ist ein gleichschenkliges Dreieck mit den Schenkeln \(9\ \text{m}\) und der Grundseite \(6\ \text{m}\). \(h_s = \sqrt{9^2 - 3^2}\ \text{m} = \sqrt{72}\ \text{m} \approx 8.49\ \text{m}\).</p><p>Dachfläche: \(M = 2 \cdot 6 \cdot \sqrt{72}\ \text{m}^2 \approx 101.82\ \text{m}^2\).</p><p class="komm">Das ist ein drittes rechtwinkliges Dreieck: halbe Grundkante, Seitenhöhe, Seitenkante. Es liegt in der Seitenfläche.</p>', ''),
    ('1e', 3, r'Die Grundfläche einer geraden Pyramide ist ein Rechteck mit den Seiten \(16\ \text{cm}\) und \(12\ \text{cm}\). Die Pyramide ist \(8\ \text{cm}\) hoch. Begründe, warum es zwei verschiedene Seitenhöhen gibt, und berechne den Mantel auf zwei Dezimalen.',
     r'<p>Der Mittelpunkt ist von den langen Kanten \(6\ \text{cm}\) entfernt, von den kurzen \(8\ \text{cm}\). Die Stützdreiecke haben darum verschiedene Katheten.</p><p>Zur Kante \(16\ \text{cm}\): \(\sqrt{8^2 + 6^2}\ \text{cm} = 10\ \text{cm}\). Zur Kante \(12\ \text{cm}\): \(\sqrt{8^2 + 8^2}\ \text{cm} = \sqrt{128}\ \text{cm} \approx 11.31\ \text{cm}\).</p><p>\(M = 2 \cdot \tfrac{1}{2} \cdot 16 \cdot 10\ \text{cm}^2\) \(+\; 2 \cdot \tfrac{1}{2} \cdot 12 \cdot \sqrt{128}\ \text{cm}^2\) \(\approx 295.76\ \text{cm}^2\).</p>', ''),
])
k1 = kapitel(1, 'pyramide', 'Die gerade Pyramide: Höhe, Seitenhöhe, Seitenkante', 40,
             'Du beschreibst eine gerade Pyramide, unterscheidest Höhe, Seitenhöhe und Seitenkante, findest zu jeder das passende Stützdreieck und berechnest Mantel und Oberfläche.',
             ('s4-2b-lp-pyramide', 'Die Pyramide: Höhe, Seitenhöhe, Seitenkante'), sim1,
             ('s4-2b-lp-kontrolle-pyramide', 'Kontrolle: Pyramide und Stützdreiecke'), fest1, RECHNER,
             [uebung('pyr-strecken', 'Seitenhöhe und Seitenkante'), uebung('pyr-mantel', 'Mantel und Oberfläche')],
             auf1, 'Themenseite <a href="@TS@#definition">4.2b, Abschnitt «Die gerade Pyramide»</a>, Aufgaben A1 (Element erkennen) und A2 (Cheops nachgerechnet).', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 2
sim2 = r'''      <figure class="sim sim-gross" id="sim2" aria-label="Pyramide oder Kegel als Treppe aus gleich dicken Schichten">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Treppenkörper aus Schichten, der die Pyramide oder den Kegel umschliesst"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label>Körper <select data-p="form" aria-label="Pyramide oder Kegel"><option value="pyramide">Pyramide</option><option value="kegel">Kegel</option></select></label>
        </div>
        <div class="sl-row">
          ''' + regler('s2', 'n', 'akz-orange', 'Schichten', 0, 11, 3, '4') + '''
          ''' + regler('s2', 'a', 'akz-blau', 'Breite <span class="var">a</span>', 2, 8, 6, '6 cm') + '''
          ''' + regler('s2', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 10, 5, '5 cm') + '''
          ''' + regler('s2', 'w', '', 'drehen', -60, 60, 25, '25°', 5) + r'''
        </div>
        <figcaption>Gezeichnet ist die <b>äussere Treppe</b>: Jede Schicht ist ein flaches Prisma (beim Kegel ein flacher Zylinder), so breit wie die Pyramide an der Unterseite der Schicht. Gestrichelt siehst du die Pyramide darin. Die <b>innere Treppe</b> ist dieselbe ohne die unterste Schicht, um eine Stufe nach unten gerückt; sie passt ganz in die Pyramide. Die Prozente vergleichen mit dem Prisma (Zylinder) gleicher Grundfläche und Höhe. Bei der Pyramide ist \(a\) die Grundkante, beim Kegel der Durchmesser.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Volumen: ein Drittel von Grundfläche mal Höhe</div>
          <p>\[ V = \tfrac{1}{3} \cdot G \cdot h \qquad\quad \text{Kegel: } V = \tfrac{1}{3} \cdot \pi r^2 \cdot h \]</p>
          <p>Eine Pyramide fasst ein Drittel des Prismas mit gleicher Grundfläche und gleicher Höhe, ein Kegel ein Drittel des Zylinders.</p>
          <p><b>Warum ein Drittel?</b></p>
          <ul>
            <li><b>Würfel zerlegen:</b> Ein Würfel mit der Kante \(a\) zerfällt in drei Pyramiden. Ihre gemeinsame Spitze ist eine Ecke, ihre Grundflächen sind die drei Würfelflächen, die diese Ecke nicht berühren. Die drei sind deckungsgleich: Dreht man den Würfel um die Raumdiagonale durch diese Ecke um ein Drittel einer vollen Drehung, so geht jede in die nächste über. Also fasst jede \(\tfrac{1}{3} a^3\); mit \(G = a^2\) und \(h = a\) ist das \(\tfrac{1}{3} \cdot G \cdot h\). <i>Gezeigt ist das Drittel damit für diese eine schiefe Pyramide.</i></li>
            <li><b>Spitze verschieben:</b> Das Prinzip von Cavalieri sagt: Zwei Körper mit gleicher Höhe, deren Schnittflächen in jeder Höhe gleich gross sind, haben dasselbe Volumen. Wandert die Spitze parallel zur Grundfläche, so wird die Schnittfläche in jeder Höhe nur zur Seite geschoben: Sie bleibt gleich gross. <i>Also gilt das Drittel für jede Pyramide über einem Quadrat mit \(h = a\), auch für die gerade.</i></li>
            <li><b>Höhe ändern:</b> Wird eine Pyramide bei gleicher Grundfläche \(c\)-mal so hoch, so wird jede dünne Schicht \(c\)-mal so dick. Pyramide und Prisma wachsen beide auf das \(c\)-Fache: Das Drittel bleibt. <i>Damit gilt es für jede Höhe.</i></li>
            <li><b>Grundfläche ändern:</b> In jeder Pyramide und in jedem Kegel ist die Schnittfläche eine verkleinerte Kopie der Grundfläche; wie stark sie verkleinert ist, hängt nur davon ab, wie hoch der Schnitt liegt (Kapitel 4). Zwei spitze Körper mit gleich grosser Grundfläche und gleicher Höhe haben darum in jeder Höhe gleich grosse Schnittflächen, nach Cavalieri also dasselbe Volumen. <i>Damit gilt das Drittel für jede Grundfläche, auch für den Kreis.</i></li>
            <li><b>Schichten:</b> Die Treppen der Simulation sind kein Beweis, aber eine Probe in Zahlen: Sie schliessen die Pyramide von aussen und von innen ein, und beide Anteile nähern sich einem Drittel des Prismas.</li>
          </ul>
          <p><b>Beispiele:</b> Pyramide mit \(a = 9\ \text{cm}\), \(h = 10\ \text{cm}\): \(V = \tfrac{1}{3} \cdot 81 \cdot 10\ \text{cm}^3 = 270\ \text{cm}^3\). Kegel mit \(r = 5\ \text{cm}\), \(h = 9\ \text{cm}\): \(V = \tfrac{1}{3} \cdot \pi \cdot 25 \cdot 9\ \text{cm}^3 = 75\pi\ \text{cm}^3 \approx 235.62\ \text{cm}^3\).</p>
          <p><b>Rückwärts:</b> Formel hinschreiben, einsetzen, nach der gesuchten Grösse auflösen.</p>
          <p>\[ h = \frac{3V}{G} \qquad\quad r^2 = \frac{3V}{\pi h} \;\Longrightarrow\; r = \sqrt{\frac{3V}{\pi h}} \]</p>
          <p>Die Gleichung \(r^2 = \ldots\) hat zwei Lösungen. Hier zählt nur die positive: Ein Radius ist eine Länge.</p>
          <p><b>Beispiel:</b> Ein Kegel fasst \(200\ \text{cm}^3\) und ist \(6\ \text{cm}\) hoch. \(r = \sqrt{\tfrac{600}{6\pi}}\ \text{cm} = \sqrt{\tfrac{100}{\pi}}\ \text{cm} \approx 5.64\ \text{cm}\).</p>
          <p><b>Runden:</b> Rechne mit der π-Taste, nicht mit \(3.14\). Lass Zwischenwerte im Rechner stehen und runde erst das Ergebnis: auf zwei Dezimalen, wenn es nicht aufgeht. Ein gerundeter Wert bekommt das Zeichen \(\approx\). Was aufgeht, gibst du genau an.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Faktor \(\tfrac{1}{3}\) vergessen: \(G \cdot h\) ist das Prisma oder der Zylinder, also dreimal zu viel.</p>
          <p>Mit \(\tfrac{1}{2}\) rechnen, weil die Pyramide von der Seite wie ein Dreieck aussieht: Im Raum ist der Faktor \(\tfrac{1}{3}\).</p>
          <p>Mit der Seitenhöhe oder der Mantellinie rechnen: Ins Volumen gehört die Höhe \(h\), die senkrecht auf der Grundfläche steht.</p>
          <p>Durchmesser statt Radius einsetzen: Das Volumen wird viermal zu gross.</p>
          <p>Beim Umstellen die \(3\) auf die falsche Seite bringen: Aus \(V = \tfrac{1}{3} G h\) folgt \(h = \tfrac{3V}{G}\), nicht \(\tfrac{V}{3G}\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 2, r'Die Grundfläche einer Pyramide ist ein Rechteck mit den Seiten \(12\ \text{cm}\) und \(7\ \text{cm}\). Die Pyramide ist \(10\ \text{cm}\) hoch. Berechne ihr Volumen.',
     r'<p>\(V = \tfrac{1}{3} \cdot G \cdot h = \tfrac{1}{3} \cdot 12 \cdot 7 \cdot 10\ \text{cm}^3 = 280\ \text{cm}^3\).</p>', ''),
    ('2b', 2, r'Ein Kegel hat den Durchmesser \(14\ \text{cm}\) und die Höhe \(15\ \text{cm}\). Berechne sein Volumen auf zwei Dezimalen.',
     r'<p>\(r = 7\ \text{cm}\). \(V = \tfrac{1}{3} \cdot \pi \cdot 7^2 \cdot 15\ \text{cm}^3 = 245\pi\ \text{cm}^3 \approx 769.69\ \text{cm}^3\).</p>', ''),
    ('2c', 3, r'Ein Kegel und ein Zylinder haben denselben Radius. Der Zylinder ist \(8\ \text{cm}\) hoch. Wie hoch muss der Kegel sein, damit er gleich viel fasst? Begründe. Gilt deine Antwort für jeden Radius?',
     r'<p>Bei gleicher Grundfläche und gleicher Höhe fasst der Kegel nur ein Drittel. Damit er gleich viel fasst, muss er dreimal so hoch sein: \(24\ \text{cm}\).</p><p>Probe: \(\tfrac{1}{3} \cdot \pi r^2 \cdot 24 = \pi r^2 \cdot 8\). Der Radius kürzt sich weg, die Antwort gilt für jeden Radius.</p>', ''),
    ('2d', 3, r'Ein kegelförmiger Sandhaufen ist \(1.8\ \text{m}\) hoch und enthält \(12\ \text{m}^3\) Sand. Welchen Durchmesser hat seine Grundfläche? Runde auf zwei Dezimalen.',
     r'<p>\(r^2 = \dfrac{3V}{\pi h} = \dfrac{36}{1.8\pi} = \dfrac{20}{\pi}\), also \(r = \sqrt{\tfrac{20}{\pi}}\ \text{m} \approx 2.52\ \text{m}\) (nur die positive Lösung: \(r\) ist eine Länge).</p><p>Durchmesser: \(2r \approx 5.05\ \text{m}\).</p><p class="komm">Wer den gerundeten Radius verdoppelt, bekommt \(5.04\ \text{m}\). Darum: Zwischenwerte nicht runden.</p>', ''),
    ('2e', 2, r'Eine quadratische Pyramide ist \(9\ \text{cm}\) hoch und fasst \(147\ \text{cm}^3\). Wie lang ist ihre Grundkante?',
     r'<p>\(a^2 = \dfrac{3V}{h} = \dfrac{441}{9}\ \text{cm}^2 = 49\ \text{cm}^2\), also \(a = 7\ \text{cm}\).</p><p>Die zweite Lösung \(-7\) der Gleichung \(a^2 = 49\) fällt weg: Eine Kante ist eine Länge.</p>', ''),
])
k2 = kapitel(2, 'drittel', 'Volumen: warum ein Drittel?', 40,
             'Du begründest, warum eine Pyramide ein Drittel des Prismas und ein Kegel ein Drittel des Zylinders fasst, berechnest das Volumen und stellst die Formel nach einer fehlenden Länge um.',
             ('s4-2b-lp-drittel', 'Volumen: warum ein Drittel?'), sim2,
             ('s4-2b-lp-kontrolle-drittel', 'Kontrolle: Volumen von Pyramide und Kegel'), fest2, RECHNER,
             [uebung('vol-spitz', 'Volumen von Pyramide und Kegel'), uebung('vol-rueck', 'Fehlende Länge aus dem Volumen')],
             auf2, 'Themenseite <a href="@TS@#einstieg">4.2b, Einstieg «Warum ein Drittel?»</a> mit dem Füll-Experiment.', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 3
sim3 = r'''      <figure class="sim sim-gross" id="sim3" aria-label="Kreiskegel: der Mantel rollt zu einem Kreissektor ab">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Kreiskegel; mit dem Regler «abrollen» wird der Mantel zum Kreissektor"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label><input type="checkbox" data-p="seite"> von der Seite</label>
        </div>
        <div class="sl-row">
          ''' + regler('s3', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 1, 6, 3, '3 cm', 0.5) + '''
          ''' + regler('s3', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 1, 8, 4, '4 cm', 0.5) + '''
          ''' + regler('s3', 't', 'akz-orange', 'abrollen', 0, 100, 0, '0 %', 5) + r'''
        </div>
        <figcaption>Blau ist der Radius \(r\) des Grundkreises, orange die Mantellinie \(m\) (abgerollt: der Mantel), grün die Höhe \(h\). «von der Seite» zeigt den Kegel als Dreieck mit dem Öffnungswinkel \(w\) an der Spitze. Die Zeile unter dem Bild rechnet mit der π-Taste; wonach eine Aufgabe fragt, zeigt sie erst nach dem ✓.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Der gerade Kreiskegel</div>
          <p><b>So entsteht er:</b> Alle Punkte eines Kreises mit dem Radius \(r\) werden mit der Spitze verbunden, die senkrecht über dem Mittelpunkt liegt. Jede dieser Strecken ist eine <b>Mantellinie</b> \(m\); beim geraden Kegel sind alle gleich lang.</p>
          <p><b>Stützdreieck:</b> Radius, Höhe und Mantellinie bilden ein rechtwinkliges Dreieck. Der rechte Winkel liegt beim Mittelpunkt, weil die Höhe senkrecht auf der Grundfläche steht.</p>
          <p>\[ m = \sqrt{r^2 + h^2} \]</p>
          <p><b>Mantel:</b> Entlang einer Mantellinie aufgeschnitten und abgerollt, wird er ein Kreissektor. Sein Radius ist \(m\), sein Bogen ist der Umfang \(2\pi r\) des Grundkreises. Der Sektor ist also der Anteil \(\tfrac{2\pi r}{2\pi m} = \tfrac{r}{m}\) des ganzen Kreises mit dem Radius \(m\):</p>
          <p>\[ \alpha = \frac{r}{m} \cdot 360^\circ \]</p>
          <p>\[ M = \frac{r}{m} \cdot \pi m^2 = \pi \cdot r \cdot m \]</p>
          <p>\[ O = \pi r^2 + \pi r m = \pi r \cdot (r + m) \]</p>
          <p><b>Öffnungswinkel</b> \(w\): der Winkel an der Spitze zwischen zwei gegenüberliegenden Mantellinien. Die Höhe (die Achse des Kegels) halbiert ihn; im Stützdreieck liegt \(\tfrac{w}{2}\) an der Spitze, dem Radius gegenüber.</p>
          <p>\[ \sin\left(\tfrac{w}{2}\right) = \frac{r}{m} \qquad\quad \tan\left(\tfrac{w}{2}\right) = \frac{r}{h} \]</p>
          <p><b>Beispiel:</b> \(r = 7\ \text{cm}\), \(h = 24\ \text{cm}\). \(m = \sqrt{7^2 + 24^2}\ \text{cm} = 25\ \text{cm}\); \(\alpha = \tfrac{7}{25} \cdot 360^\circ = 100.8^\circ\); \(M = \pi \cdot 7 \cdot 25\ \text{cm}^2 = 175\pi\ \text{cm}^2 \approx 549.78\ \text{cm}^2\); \(O = \pi \cdot 7 \cdot 32\ \text{cm}^2 = 224\pi\ \text{cm}^2 \approx 703.72\ \text{cm}^2\); \(w = 2 \cdot \arcsin\left(\tfrac{7}{25}\right) \approx 32.52^\circ\).</p>
          <p><b>Vom Sektor zum Kegel:</b> Der Radius des Sektors wird zur Mantellinie, sein Bogen zum Umfang des Grundkreises: \(r = m \cdot \dfrac{\alpha}{360^\circ}\), dann \(h = \sqrt{m^2 - r^2}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Mantel mit der Höhe rechnen: \(\pi r h\) ist falsch, in den Mantel gehört die Mantellinie \(m\). Im Beispiel gäbe das \(168\pi\) statt \(175\pi\).</p>
          <p>Den Mantel wie beim Zylinder als Rechteck ansehen: \(2\pi r \cdot m\) ist doppelt so gross wie der Sektor.</p>
          <p>Sektorwinkel und Öffnungswinkel verwechseln: \(\alpha\) gehört zum abgerollten Mantel, \(w\) zum Kegel selbst.</p>
          <p>Den halben Öffnungswinkel für den ganzen halten: Das Stützdreieck liefert \(\tfrac{w}{2}\).</p>
          <p>Beim Rollen den Radius des Sektors für den Radius des Kegels halten: Er wird zur Mantellinie.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 3, r'Ein Kegel hat den Radius \(9\ \text{cm}\) und die Höhe \(12\ \text{cm}\). Berechne die Mantellinie, den Mantel und die Oberfläche (Flächen auf zwei Dezimalen).',
     r'<p>\(m = \sqrt{9^2 + 12^2}\ \text{cm} = 15\ \text{cm}\).</p><p>\(M = \pi \cdot 9 \cdot 15\ \text{cm}^2 = 135\pi\ \text{cm}^2 \approx 424.12\ \text{cm}^2\).</p><p>\(O = \pi \cdot 9 \cdot (9 + 15)\ \text{cm}^2\) \(= 216\pi\ \text{cm}^2 \approx 678.58\ \text{cm}^2\).</p>', ''),
    ('3b', 2, r'Ein Kegel hat den Radius \(4\ \text{cm}\) und die Mantellinie \(9\ \text{cm}\). Wie gross ist der Winkel des abgerollten Mantels? Begründe ohne Rechnung: Wird der Winkel grösser oder kleiner, wenn der Kegel bei gleichem Radius höher wird?',
     r'<p>\(\alpha = \tfrac{4}{9} \cdot 360^\circ = 160^\circ\).</p><p>Kleiner. Der Bogen \(2\pi r\) bleibt gleich lang, aber die Mantellinie und damit der Radius des Sektors wächst. Derselbe Bogen ist dann ein kleinerer Teil des ganzen Kreises.</p>', ''),
    ('3c', 3, r'Aus einem Viertelkreis mit dem Radius \(20\ \text{cm}\) wird ein Kegelmantel gerollt. Berechne Radius, Höhe und Öffnungswinkel des Kegels. Runde, wo nötig, auf zwei Dezimalen.',
     r'<p>\(m = 20\ \text{cm}\), \(\alpha = 90^\circ\): \(r = 20 \cdot \tfrac{90}{360}\ \text{cm} = 5\ \text{cm}\).</p><p>\(h = \sqrt{20^2 - 5^2}\ \text{cm} = \sqrt{375}\ \text{cm} \approx 19.36\ \text{cm}\).</p><p>\(\sin\left(\tfrac{w}{2}\right) = \tfrac{5}{20}\), also \(w = 2 \cdot \arcsin(0.25) \approx 28.96^\circ\).</p>', ''),
    ('3d', 3, r'Eine kegelförmige Tüte hat den Öffnungswinkel \(40^\circ\), ihre Mantellinie misst \(30\ \text{cm}\). Berechne den Radius der Öffnung, die Höhe der Tüte und die Fläche des Kartons (ohne Klebelasche), je auf zwei Dezimalen.',
     r'<p>Im Stützdreieck liegt an der Spitze der Winkel \(20^\circ\), die Mantellinie ist die Hypotenuse.</p><p>\(r = 30 \cdot \sin(20^\circ)\ \text{cm} \approx 10.26\ \text{cm}\); \(h = 30 \cdot \cos(20^\circ)\ \text{cm} \approx 28.19\ \text{cm}\).</p><p>Die Tüte ist oben offen, der Karton ist nur der Mantel: \(M = \pi \cdot r \cdot m\) \(= \pi \cdot 30 \cdot \sin(20^\circ) \cdot 30\ \text{cm}^2\) \(\approx 967.04\ \text{cm}^2\).</p>', ''),
    ('3e', 2, r'Ein Kegel hat den Radius \(20\ \text{cm}\) und die Höhe \(21\ \text{cm}\). Jemand rechnet für den Mantel \(\pi \cdot 20 \cdot 21\ \text{cm}^2 \approx 1319.47\ \text{cm}^2\). Was ist falsch? Gib den richtigen Mantel an.',
     r'<p>Gerechnet wurde mit der Höhe. In den Mantel gehört die Mantellinie: \(m = \sqrt{20^2 + 21^2}\ \text{cm} = 29\ \text{cm}\).</p><p>\(M = \pi \cdot 20 \cdot 29\ \text{cm}^2 = 580\pi\ \text{cm}^2 \approx 1822.12\ \text{cm}^2\).</p>', ''),
])
k3 = kapitel(3, 'kegel', 'Der Kreiskegel: Mantellinie, Mantel, Öffnungswinkel', 55,
             'Du beschreibst einen geraden Kreiskegel, berechnest Mantellinie, Mantel, Oberfläche und Öffnungswinkel und rechnest zwischen dem Kegel und seinem abgerollten Mantel hin und her.',
             ('s4-2b-lp-kegel', 'Der Kegel: Mantellinie und abgerollter Mantel'), sim3,
             ('s4-2b-lp-kontrolle-kegel', 'Kontrolle: Kegel, Mantel und Sektor'), fest3, RECHNER,
             [uebung('kegel-mantel', 'Mantellinie, Mantel, Oberfläche'), uebung('sektor', 'Kegel und Sektor'), uebung('oeffnung', 'Öffnungswinkel')],
             auf3, 'Themenseite <a href="@TS@#darstellungen">4.2b, Abschnitt «Der gerade Kreiskegel»</a> mit dem Kegel-Labor, Abschnitt <a href="@TS@#theorie">«Rückwärts rechnen — vom Mantel zum Körper»</a>, Aufgaben A4 (Kirchturmdach) und A5 (Kieshaufen).', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = r'''      <figure class="sim sim-gross" id="sim4" aria-label="Kegel oder Pyramide parallel zur Grundfläche schneiden: die Spitze ist eine verkleinerte Kopie">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Kegel oder Pyramide mit abgeschnittener Spitze, die sich abheben lässt"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label>Körper <select data-p="form" aria-label="Kegel oder Pyramide"><option value="kegel">Kegel</option><option value="pyramide">Pyramide</option></select></label>
        </div>
        <div class="sl-row">
          ''' + regler('s4', 'k', 'akz-orange', 'Faktor <span class="var">k</span>', 0.1, 0.9, 0.7, '0.70', 0.05) + '''
          ''' + regler('s4', 'd', '', 'abheben', 0, 3, 0, '0 cm', 0.5) + r'''
        </div>
        <figcaption>Der Kegel hat den Radius \(4\ \text{cm}\) und die Höhe \(8\ \text{cm}\), die Pyramide die Grundkante \(6\ \text{cm}\) und die Höhe \(9\ \text{cm}\). Violett ist die abgeschnittene Spitze: eine Kopie des ganzen Körpers mit dem Faktor \(k\). Unten bleibt der Stumpf.</figcaption>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ähnliche Körper: \(k\), \(k^2\), \(k^3\)</div>
          <p>Zwei Körper sind <b>ähnlich</b>, wenn der eine eine massstäbliche Kopie des anderen ist: Jede Länge wird mit demselben Faktor \(k\) multipliziert, alle Winkel bleiben gleich.</p>
          <p>\[ \text{Längen} \cdot k \qquad \text{Flächen} \cdot k^2 \qquad \text{Volumen} \cdot k^3 \]</p>
          <p><b>Warum?</b> Eine Fläche hat zwei Ausdehnungen, jede wird mit \(k\) gestreckt. Ein Volumen hat drei. Am Würfel siehst du es direkt: Kante \(k \cdot a\), Fläche \(k^2 \cdot a^2\), Volumen \(k^3 \cdot a^3\).</p>
          <p><b>Köpfen:</b> Ein Schnitt parallel zur Grundfläche trennt von einer Pyramide oder einem Kegel eine Spitze ab, die dem ganzen Körper ähnlich ist (Strahlensatz, mit der Spitze als Zentrum). Ihr Faktor ist</p>
          <p>\[ k = \frac{\text{Höhe der abgeschnittenen Spitze}}{\text{Höhe des ganzen Körpers}} \]</p>
          <p>Die Spitze hat das Volumen \(k^3 \cdot V\), der Stumpf den Rest \(\left(1 - k^3\right) \cdot V\).</p>
          <p><b>Beispiel:</b> Eine Pyramide ist \(15\ \text{cm}\) hoch und fasst \(500\ \text{cm}^3\). Sie wird \(9\ \text{cm}\) unter der Spitze geschnitten. \(k = \tfrac{9}{15} = 0.6\), \(k^3 = 0.216\). Spitze: \(0.216 \cdot 500\ \text{cm}^3 = 108\ \text{cm}^3\). Stumpf: \(500\ \text{cm}^3 - 108\ \text{cm}^3 = 392\ \text{cm}^3\). Die Schnittfläche ist \(k^2 = 0.36\) mal die Grundfläche.</p>
          <p><b>Rückwärts:</b> Aus dem Verhältnis zweier Flächen folgt \(k = \sqrt{\ldots}\), aus dem Verhältnis zweier Volumen \(k = \sqrt[3]{\ldots}\). Der Faktor ist positiv: Er vergleicht Längen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Alles mit \(k\) rechnen: Bei doppelten Längen ist die Oberfläche viermal, das Volumen achtmal so gross.</p>
          <p>«Halbe Höhe, halbes Volumen»: In halber Höhe geschnitten, hat die Spitze nur \(\tfrac{1}{8}\) des Volumens.</p>
          <p>Die Höhe vom falschen Ende messen: \(k\) vergleicht die Höhe der abgeschnittenen Spitze mit der ganzen Höhe, von der Spitze aus gemessen.</p>
          <p>Aus dem Volumenverhältnis die Quadratwurzel ziehen: Zu Volumen gehört die dritte Wurzel.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 2, r'Ein Körper hat die Oberfläche \(120\ \text{cm}^2\) und das Volumen \(64\ \text{cm}^3\). Er wird mit dem Faktor \(k = 2.5\) vergrössert. Berechne Oberfläche und Volumen des neuen Körpers.',
     r'<p>\(O = 120 \cdot 2.5^2\ \text{cm}^2 = 120 \cdot 6.25\ \text{cm}^2 = 750\ \text{cm}^2\).</p><p>\(V = 64 \cdot 2.5^3\ \text{cm}^3 = 64 \cdot 15.625\ \text{cm}^3 = 1000\ \text{cm}^3\).</p>', ''),
    ('4b', 2, r'Ein kegelförmiges Glas (Spitze unten) ist innen \(12\ \text{cm}\) hoch und fasst randvoll \(2\ \text{dl}\). Es ist \(9\ \text{cm}\) hoch gefüllt. Wie viel ist im Glas? Runde auf zwei Dezimalen.',
     r'<p>Die Flüssigkeit bildet einen Kegel, der dem ganzen Glas ähnlich ist: \(k = \tfrac{9}{12} = \tfrac{3}{4}\).</p><p>\(V = \left(\tfrac{3}{4}\right)^3 \cdot 2\ \text{dl} = \tfrac{27}{64} \cdot 2\ \text{dl} \approx 0.84\ \text{dl}\). Das ist weniger als die Hälfte, obwohl das Glas zu drei Vierteln hoch gefüllt ist.</p>', ''),
    ('4c', 3, r'Ein Turm wird im Massstab \(1 : 50\) nachgebaut. Das Modell ist \(32\ \text{cm}\) hoch, sein Dach misst \(150\ \text{cm}^2\), sein Volumen \(2.4\ \text{dm}^3\). Berechne Höhe, Dachfläche und Volumen des echten Turms in \(\text{m}\), \(\text{m}^2\) und \(\text{m}^3\).',
     r'<p>\(k = 50\). Höhe: \(32 \cdot 50\ \text{cm} = 1600\ \text{cm} = 16\ \text{m}\).</p><p>Dachfläche: \(150 \cdot 50^2\ \text{cm}^2 = 375\,000\ \text{cm}^2 = 37.5\ \text{m}^2\).</p><p>Volumen: \(2.4 \cdot 50^3\ \text{dm}^3 = 300\,000\ \text{dm}^3 = 300\ \text{m}^3\).</p>', ''),
    ('4d', 3, r'«Schneide ich eine Pyramide in halber Höhe durch, so sind beide Teile gleich gross.» Widerlege die Aussage. Eine Pyramide ist \(10\ \text{cm}\) hoch: Wie weit unter der Spitze muss der Schnitt liegen, damit beide Teile gleich viel fassen? Runde auf zwei Dezimalen.',
     r'<p>In halber Höhe ist \(k = \tfrac{1}{2}\). Die Spitze hat \(k^3 = \tfrac{1}{8}\) des Volumens, der Stumpf \(\tfrac{7}{8}\): Der Stumpf ist siebenmal so gross.</p><p>Gleich grosse Teile: \(k^3 = \tfrac{1}{2}\), also \(k = \sqrt[3]{0.5} \approx 0.7937\). Der Schnitt liegt \(10 \cdot \sqrt[3]{0.5}\ \text{cm} \approx 7.94\ \text{cm}\) unter der Spitze.</p>', ''),
    ('4e', 2, r'Zwei Kegel sind ähnlich. Ihre Mäntel messen \(45\ \text{cm}^2\) und \(125\ \text{cm}^2\). Der kleine fasst \(54\ \text{cm}^3\). Wie viel fasst der grosse?',
     r'<p>\(k^2 = \tfrac{125}{45} = \tfrac{25}{9}\), also \(k = \tfrac{5}{3}\) (positiv, weil \(k\) Längen vergleicht).</p><p>\(V = 54 \cdot \left(\tfrac{5}{3}\right)^3\ \text{cm}^3 = 54 \cdot \tfrac{125}{27}\ \text{cm}^3 = 250\ \text{cm}^3\).</p>', ''),
])
k4 = kapitel(4, 'aehnlichkeit', 'Ähnlichkeit im Raum: k, k² und k³', 40,
             'Du nutzt die Ähnlichkeit im Raum: Du rechnest Längen, Flächen und Volumen ähnlicher Körper mit den Faktoren k, k² und k³ um, auch rückwärts, und erklärst, warum die abgeschnittene Spitze eine Kopie des ganzen Körpers ist.',
             ('s4-2b-lp-aehnlichkeit', 'Ähnliche Körper: k, k² und k³'), sim4,
             ('s4-2b-lp-kontrolle-aehnlichkeit', 'Kontrolle: Ähnlichkeit im Raum'), fest4, GANZ,
             [uebung('aehnlich', 'Länge, Fläche, Volumen'), uebung('koepfen', 'Köpfen und vergleichen')],
             auf4, 'Themenseite <a href="@TS@#typen">4.2b, Abschnitt «Ähnlichkeit: Längen, Flächen, Volumen»</a> mit der Animation «Kegel köpfen».', 'K3')

# ------------------------------------------------------------------ Kapitel 5
sim5 = r'''      <figure class="sim sim-gross" id="sim5" aria-label="Kegelstumpf mit Ergänzungskegel">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Kegelstumpf; die abgeschnittene Spitze lässt sich einblenden"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label><input type="checkbox" data-p="erg"> Ergänzungskegel zeigen</label>
        </div>
        <div class="sl-row">
          ''' + regler('s5', 'R', 'akz-blau', 'unten <span class="var">R</span>', 2, 6, 5, '5 cm', 0.5) + '''
          ''' + regler('s5', 'r', 'akz-blau', 'oben <span class="var">r</span>', 1, 5.5, 3, '3 cm', 0.5) + '''
          ''' + regler('s5', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 8, 6, '6 cm', 0.5) + r'''
        </div>
        <figcaption>Blau sind der Deckkreis und die Radien \(R\) und \(r\), orange ist die Mantellinie \(m\), grün die Höhe \(h\) des Stumpfs. Gestrichelt ist der Ergänzungskegel mit der Höhe \(x\): die Spitze, die dem Stumpf zum ganzen Kegel fehlt. Liegt sie ausserhalb des Bildes, nennt die Zeile unter dem Bild ihre Höhe \(x\). Der obere Radius bleibt kleiner als der untere.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Stümpfe: gross minus klein</div>
          <p><b>So entsteht ein Stumpf:</b> Ein Schnitt parallel zur Grundfläche trennt von einer Pyramide oder einem Kegel die Spitze ab. Was bleibt, ist der <b>Pyramidenstumpf</b> oder <b>Kegelstumpf</b>. Grundfläche \(G_1\) und Deckfläche \(G_2\) sind ähnlich und parallel; ihr Abstand ist die Höhe \(h\).</p>
          <p><b>Volumen als Differenz:</b> ganzer Körper minus Ergänzungskörper (die abgeschnittene Spitze). Die Höhe \(x\) der Spitze liefert der Strahlensatz, beim Kegelstumpf mit den Radien \(R\) (unten) und \(r\) (oben):</p>
          <p>\[ \frac{x}{x + h} = \frac{r}{R} \;\Longrightarrow\; x = \frac{h \cdot r}{R - r} \]</p>
          <p><b>Beispiel:</b> \(R = 8\ \text{cm}\), \(r = 2\ \text{cm}\), \(h = 9\ \text{cm}\). \(x = \tfrac{9 \cdot 2}{8 - 2}\ \text{cm} = 3\ \text{cm}\), der ganze Kegel ist \(12\ \text{cm}\) hoch. Ganzer Kegel: \(\tfrac{1}{3} \pi \cdot 8^2 \cdot 12\ \text{cm}^3 = 256\pi\ \text{cm}^3\); Spitze: \(\tfrac{1}{3} \pi \cdot 2^2 \cdot 3\ \text{cm}^3 = 4\pi\ \text{cm}^3\); Stumpf: \(V = 252\pi\ \text{cm}^3 \approx 791.68\ \text{cm}^3\).</p>
          <p><b>Formeln:</b> Wer die Differenz allgemein ausrechnet, erhält</p>
          <p>\[ V = \frac{h}{3} \cdot \left(G_1 + \sqrt{G_1 \cdot G_2} + G_2\right) \]</p>
          <p>und für den Kegelstumpf</p>
          <p>\[ V = \frac{\pi h}{3} \cdot \left(R^2 + R \cdot r + r^2\right) \]</p>
          <p>Probe am Beispiel: \(\tfrac{9\pi}{3} \cdot (64 + 16 + 4)\ \text{cm}^3 = 252\pi\ \text{cm}^3\). Für \(r = 0\) wird daraus der Kegel, für \(r = R\) der Zylinder.</p>
          <p><b>Mantel des Kegelstumpfs:</b> Die Mantellinie \(m\) ist die Hypotenuse eines Stützdreiecks mit den Katheten \(h\) und \(R - r\). Der Mantel ist der grosse Sektor minus den kleinen.</p>
          <p>\[ m = \sqrt{h^2 + (R - r)^2} \]</p>
          <p>\[ M = \pi \cdot (R + r) \cdot m \qquad\quad O = \pi R^2 + \pi r^2 + M \]</p>
          <p class="komm">So entsteht die Formel: Nach dem Strahlensatz misst die Mantellinie des ganzen Kegels \(\tfrac{R}{R - r} \cdot m\), die der Spitze \(\tfrac{r}{R - r} \cdot m\). Grosser Mantel minus kleiner: \(\pi R \cdot \tfrac{R}{R - r} \cdot m - \pi r \cdot \tfrac{r}{R - r} \cdot m\) \(= \pi \cdot \tfrac{R^2 - r^2}{R - r} \cdot m\) \(= \pi \cdot (R + r) \cdot m\), denn \(R^2 - r^2 = (R + r) \cdot (R - r)\).</p>
          <p>Im Beispiel: \(m = \sqrt{9^2 + 6^2}\ \text{cm} = \sqrt{117}\ \text{cm} \approx 10.82\ \text{cm}\), \(M = \pi \cdot 10 \cdot \sqrt{117}\ \text{cm}^2 \approx 339.82\ \text{cm}^2\), \(O = 64\pi\ \text{cm}^2 + 4\pi\ \text{cm}^2 + M\) \(\approx 553.44\ \text{cm}^2\).</p>
          <p><b>Pyramidenstumpf:</b> Mit Quadraten der Kanten \(a_1\) und \(a_2\) ist \(\sqrt{G_1 \cdot G_2} = a_1 \cdot a_2\). Beispiel: \(a_1 = 10\ \text{cm}\), \(a_2 = 4\ \text{cm}\), \(h = 9\ \text{cm}\): \(V = \tfrac{9}{3} \cdot (100 + 40 + 16)\ \text{cm}^3 = 468\ \text{cm}^3\). Sein Mantel besteht aus vier Trapezen; du rechnest sie einzeln, mit der Höhe eines Trapezes aus einem Stützdreieck.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Mittelwert der beiden Flächen mal die Höhe nehmen: Das gibt zu viel. Im Beispiel wären es \(\tfrac{64\pi + 4\pi}{2} \cdot 9 = 306\pi\) statt \(252\pi\).</p>
          <p>Das gemischte Glied \(R \cdot r\) oder \(\sqrt{G_1 \cdot G_2}\) vergessen.</p>
          <p>Beim Strahlensatz \(x\) mit \(h\) vergleichen: Die Spitze ist eine Kopie des <b>ganzen</b> Kegels, also \(x : (x + h) = r : R\).</p>
          <p>Ins Stützdreieck den ganzen Radius \(R\) setzen: Die Kathete ist nur die Differenz \(R - r\).</p>
          <p>Im Mantel die Höhe statt der Mantellinie nehmen.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 13, [
    ('5a', 3, r'Ein Kegelstumpf hat die Radien \(R = 8\ \text{cm}\) und \(r = 5\ \text{cm}\) und die Höhe \(6\ \text{cm}\). Berechne die Mantellinie, das Volumen und den Mantel, je auf zwei Dezimalen.',
     r'<p>\(m = \sqrt{6^2 + (8 - 5)^2}\ \text{cm} = \sqrt{45}\ \text{cm} \approx 6.71\ \text{cm}\).</p><p>\(V = \tfrac{6\pi}{3} \cdot (64 + 40 + 25)\ \text{cm}^3\) \(= 258\pi\ \text{cm}^3 \approx 810.53\ \text{cm}^3\).</p><p>\(M = \pi \cdot (8 + 5) \cdot \sqrt{45}\ \text{cm}^2\) \(\approx 273.97\ \text{cm}^2\) (mit dem ungerundeten \(m\)).</p>', ''),
    ('5b', 3, r'Ein Pyramidenstumpf hat als Grundfläche ein Quadrat mit der Kante \(20\ \text{cm}\), als Deckfläche ein Quadrat mit der Kante \(4\ \text{cm}\), und er ist \(15\ \text{cm}\) hoch. Berechne das Volumen und die Oberfläche.',
     r'<p>\(V = \tfrac{15}{3} \cdot (400 + 20 \cdot 4 + 16)\ \text{cm}^3\) \(= 5 \cdot 496\ \text{cm}^3 = 2480\ \text{cm}^3\).</p><p>Mantel: vier gleiche Trapeze. Die Höhe eines Trapezes ist die Hypotenuse eines Stützdreiecks mit den Katheten \(15\ \text{cm}\) (Höhe des Stumpfs) und \(\tfrac{20 - 4}{2}\ \text{cm} = 8\ \text{cm}\): \(\sqrt{15^2 + 8^2}\ \text{cm} = 17\ \text{cm}\).</p><p>\(M = 4 \cdot \tfrac{20 + 4}{2} \cdot 17\ \text{cm}^2 = 816\ \text{cm}^2\); \(O = 400\ \text{cm}^2 + 16\ \text{cm}^2 + 816\ \text{cm}^2\) \(= 1232\ \text{cm}^2\).</p>', ''),
    ('5c', 3, r'Ein Eimer hat die Form eines Kegelstumpfs. Sein Durchmesser misst oben \(30\ \text{cm}\) und am Boden \(20\ \text{cm}\), er ist \(24\ \text{cm}\) hoch. Wie viele Liter fasst er? Runde auf zwei Dezimalen.',
     r'<p>Radien \(15\ \text{cm}\) und \(10\ \text{cm}\). Welcher Kreis oben liegt, spielt für das Volumen keine Rolle.</p><p>\(V = \tfrac{24\pi}{3} \cdot (15^2 + 15 \cdot 10 + 10^2)\ \text{cm}^3\) \(= 8\pi \cdot 475\ \text{cm}^3 = 3800\pi\ \text{cm}^3\) \(\approx 11\,938.05\ \text{cm}^3 \approx 11.94\ \text{L}\).</p>', ''),
    ('5d', 2, r'Ein Kegelstumpf hat die Radien \(R = 10\ \text{cm}\) und \(r = 4\ \text{cm}\) und die Höhe \(9\ \text{cm}\). Wie hoch war der ganze Kegel? Begründe deinen Ansatz.',
     r'<p>Die abgeschnittene Spitze ist dem ganzen Kegel ähnlich (Strahlensatz mit der Spitze als Zentrum): \(\dfrac{x}{x + 9} = \dfrac{4}{10}\).</p><p>\(10x = 4x + 36\), also \(x = 6\ \text{cm}\). Der ganze Kegel war \(6\ \text{cm} + 9\ \text{cm} = 15\ \text{cm}\) hoch.</p>', ''),
    ('5e', 2, r'Ein Pyramidenstumpf hat die Grundfläche \(100\ \text{cm}^2\), die Deckfläche \(25\ \text{cm}^2\) und die Höhe \(6\ \text{cm}\). Jemand rechnet \(\tfrac{100 + 25}{2} \cdot 6 = 375\ \text{cm}^3\). Was ist falsch? Gib das richtige Volumen an.',
     r'<p>Gerechnet wurde ein Prisma mit dem Mittelwert der beiden Flächen als Grundfläche. Der Stumpf fasst weniger, weil sein Querschnitt nach oben nicht gleichmässig, sondern mit dem Quadrat der Länge abnimmt.</p><p>\(V = \tfrac{6}{3} \cdot \left(100 + \sqrt{100 \cdot 25} + 25\right)\ \text{cm}^3\) \(= 2 \cdot 175\ \text{cm}^3 = 350\ \text{cm}^3\).</p>', ''),
])
k5 = kapitel(5, 'stumpf', 'Stümpfe: gross minus klein', 55,
             'Du beschreibst Pyramidenstumpf und Kegelstumpf, bestimmst den Ergänzungskörper mit dem Strahlensatz, berechnest das Volumen als Differenz und mit der Formel und den Mantel des Kegelstumpfs.',
             ('s4-2b-lp-stumpf', 'Stümpfe: gross minus klein'), sim5,
             ('s4-2b-lp-kontrolle-stumpf', 'Kontrolle: Pyramidenstumpf und Kegelstumpf'), fest5, RECHNER,
             [uebung('stumpf-vol', 'Volumen eines Stumpfs'), uebung('stumpf-mantel', 'Mantel des Kegelstumpfs'), uebung('ergaenzung', 'Ergänzungskegel')],
             auf5, 'Themenseite <a href="@TS@#typen">4.2b, Abschnitt «Stümpfe — abgeschnittene spitze Körper»</a>, Aufgabe A7 (Vertiefung: vom Sektor zum Kegel).', 'K1 · K2 · K3')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/pyramiden-kegel-stuempfe/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.2 · Kapitel 1–5</span><span class="zeit">≈ 40 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Taschenrechner und einem eigenen Formelblatt (die Formeln aus den Kästen «Festhalten», ohne Beispiele).<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>22 – 25 P</td><td>Die getesteten Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>17 – 21 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1 (Teil d: 2); G2 → 2; G3 → 3 (Teil d: 4); G4 → 4; G5 → 5; G6 → 5; G7 → 2 (Teil b: 4).</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/stereometrie.html">Lernpfad 4.2 Stereometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Pyramiden, Kegel und Stümpfe, Version 1.0 (27.12.2026). Gebaut aus scripts/lp/pyramiden-kegel-stuempfe/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst, Aufgabenleiste, Übungen und
     Raumbilder wie im Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/), Bereichsfarbe Violett wie in
     den Leitprogrammen des Schwerpunktfachs.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 «Stereometrie» (Geometrie) — die drei Kompetenzen, wörtlich wie in
     der RLP-Box der Themenseite schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html (kein Vermerk «ohne Hilfsmittel»):
       K1  «geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder,
            Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben»
       K2  «deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen,
            Oberfläche) berechnen»
       K3  «die Ähnlichkeit für Berechnungen im Raum nutzen»
     Dieses Leitprogramm deckt den Teil b des Teilgebiets: Pyramide, Kreiskegel und ihre Stümpfe.

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Pyramide, Kegel, Stümpfe beschreiben (Grundfläche, Spitze, Mantel, Stützdreiecke, Ergänzungskörper) | 1, 2, 3, 5 | 1a, 1e, 2c, 3b, 5d | G1b, G2, G5a
       K2 Höhen (h, h_s, s), Mantellinie, Öffnungswinkel; Volumen, Mantel, Oberfläche berechnen                | 1, 2, 3, 5 | 1b–1e, 2a–2e, 3a–3e, 5a–5e | G1, G3, G5, G6, G7a
       K3 Ähnlichkeit im Raum nutzen (k, k², k³; Köpfen; Ergänzungskörper mit dem Strahlensatz)                 | 4, 5       | 4a–4e, 5d | G3d, G4, G5a, G7b
     Nicht hier: Prisma und Kreiszylinder (4.2a, Leitprogramm prismen-zylinder.html), Kugel und zusammengesetzte
     Körper mit Kugel (4.2c), Körperdiagonale (gehört zum Quader: 4.1 und 4.2a).

     Abgrenzung:
       Hilfsdreieck im Raum (SP 4.1), Kreissektor (GF 5.2c), Strahlensätze und k, k² (GF 5.2d), Winkelfunktionen
       (GF 5.4), Zylinder und Prinzip von Cavalieri (SP 4.2a) sind Vorwissen: Vortest mit Verweis, je ein Satz, keine
       neue Herleitung, keine der dortigen festen Aufgaben.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | — | — | — | — | 10
       1 | Pyramide beschreiben; h, h_s, s mit zwei Stützdreiecken; M = 2·a·h_s, O | s4-2b-lp-pyramide, -kontrolle-pyramide | Pyramide mit Stützdreiecken, 5 Aufgaben | a = 6, h = 4 (Themenseite «Die gerade Pyramide», nur im Clip); a = 16, h = 15 (Festhalten) | h statt h_s; a statt a/2 | 40
       2 | V = ⅓·G·h begründen (Würfel, Cavalieri, Schichten), rückwärts | s4-2b-lp-drittel, -kontrolle-drittel | Treppenkörper, 6 Aufgaben | Würfel Kante 6 in drei Pyramiden (eigenes Beispiel); a = 9, h = 10; Kegel r = 5, h = 9 | ⅓ vergessen; ½ statt ⅓ | 40
       3 | Kegel: m, Mantel als Sektor, α, O, Öffnungswinkel; vom Sektor zum Kegel | s4-2b-lp-kegel, -kontrolle-kegel | Kegel rollt ab, 6 Aufgaben | r = 3, h = 4 (Themenseite «Der gerade Kreiskegel», nur im Clip); r = 7, h = 24 (Festhalten) | π·r·h; α mit w verwechseln | 55
       4 | k, k², k³; Köpfen; rückwärts mit Wurzel und dritter Wurzel | s4-2b-lp-aehnlichkeit, -kontrolle-aehnlichkeit | Köpfen mit Faktor k, 6 Aufgaben | Kegel r = 6, h = 12 in halber Höhe (Themenseite Beispiel 3, nur im Clip); Pyramide 500 cm³, k = 0.6 (Festhalten) | alles mit k; halbe Höhe = halbes Volumen | 40
       5 | Stümpfe: Ergänzungskörper mit Strahlensatz, V als Differenz und mit Formel, Mantel des Kegelstumpfs | s4-2b-lp-stumpf, -kontrolle-stumpf | Kegelstumpf mit Ergänzungskegel, 5 Aufgaben | R = 5, r = 3, h = 6 (Themenseite A3d, nur im Clip); R = 8, r = 2, h = 9 (Festhalten) | Mittelwert der Flächen; R statt R − r | 55
       Gesamttest | 40
     Zeiten: 10 + 40 + 40 + 55 + 40 + 55 + 40 = 280 min (gut 6 Lektionen à 45 min). Clips: 10 eigene.
     Punkte: Vortest 10, Kapitel 13 · 12 · 13 · 12 · 13, Gesamttest 25.
     Die Clips rechnen Körper der Themenseite vor (Pyramide a = 6, h = 4; Kegel r = 3, h = 4; Beispiel 3; A3d);
     «Mehr dazu» verweist darum zum Üben nur auf A1, A2, A4, A5, A7 (A6 ist Beispiel 3, das der Clip Ähnlichkeit vorrechnet).
     Runden, eine Regel für Seite, Clips und Gesamttest: Was nicht aufgeht, auf zwei Dezimalen (Endnullen bleiben
     stehen: 204.20); was aufgeht, genau.

     Kern: Stützdreiecke, M und O von Pyramide und Kegel, V = ⅓·G·h, Sektor, k/k²/k³, Stumpf als Differenz.
     Vertiefung: 1e (Rechteck-Pyramide), 3d (Tüte mit Öffnungswinkel), 4d (gleich grosse Teile), 5b (Mantel des
     Pyramidenstumpfs aus Trapezen). Bewusst weggelassen: geschlossene Mantelformel des Pyramidenstumpfs (die
     Themenseite rechnet die Trapeze einzeln); Mantel schiefer Pyramiden und Kegel; Dichte und Masse; Kugel (4.2c);
     jede Aussage zur Bedienung des TI-30X (zu 4.2b gibt es keinen Rechner-Clip).

     Konventionen wie auf der Themenseite: Pyramide a, h, h_s, s; Kegel r, h, Mantellinie m, Öffnungswinkel w,
     Sektorwinkel α; Stumpf G₁ (unten), G₂ (oben), R (unten), r (oben); Faktor k; Dezimalpunkt; π-Taste.
     Widersprüche auf der Themenseite (gemeldet im Baubericht, hier nach der Seite selbst entschieden):
       Der Clip s4-2b-pyramide-kegel nennt die Mantellinie «s»; die Seite schreibt m und braucht s für die
       Seitenkante der Pyramide. Hier: m.
       Die Lernziele der Themenseite nennen den «Mantel von Pyramiden- und Kegelstumpf»; die Seite gibt für den
       Pyramidenstumpf nur «Trapeze, je Seite einzeln». Hier ebenso (5b, als Vertiefung).
     Farben: Grundfläche/Grundkante/Radius blau, Mantel/Seitenhöhe/Mantellinie orange, Körperhöhe grün,
     Seitenkante in Tinte, abgeschnittene Spitze violett, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten →
     ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/pyramiden-kegel-stuempfe/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Pyramiden, Kegel und Stümpfe</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 280 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.2b</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Pyramide, Stützdreiecke</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Volumen: ein Drittel</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Kreiskegel</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Ähnlichkeit im Raum</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Stümpfe</span></a></li>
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
          <li><b>② Tüfteln:</b> Regler und Schalter stellen, bis die Leiste ✓ zeigt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 (Geometrie: Stereometrie):</p>
        <ul>
          <li><b>K1</b> geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder, Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben — hier für Pyramide, Kreiskegel und ihre Stümpfe: Kapitel 1, 2, 3 und 5</li>
          <li><b>K2</b> deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen, Oberfläche) berechnen — hier Höhe, Seitenhöhe, Seitenkante, Mantellinie und Öffnungswinkel: Kapitel 1, 2, 3 und 5</li>
          <li><b>K3</b> die Ähnlichkeit für Berechnungen im Raum nutzen: Kapitel 4 und 5</li>
        </ul>
        <p class="rlp-quelle">Der Taschenrechner ist in allen Kapiteln erlaubt. Gerechnet wird mit der π-Taste, gerundet erst am Schluss: was nicht aufgeht, auf zwei Dezimalen; was aufgeht, gibst du genau an.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Hilfsdreieck im Raum, Kreissektor, Strahlensätze, Winkelfunktionen, Zylinder. Nicht hier: Prisma und Zylinder (<a href="prismen-zylinder.html">4.2a</a>), Kugel (4.2c).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Pyramiden, Kegel und Stümpfe · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 40 · K3 55 · K4 40 · K5 55 · Gesamttest 40 = 280 min
assert 10 + 40 + 40 + 55 + 40 + 55 + 40 == 280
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
