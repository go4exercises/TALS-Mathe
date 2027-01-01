"""Baut leitprogramme/prismen-zylinder.html aus einer Kapitelbeschreibung (26.12.2026).

  python3 scripts/lp/prismen-zylinder/seite.py

Leitprogramm zur Themenseite SP 4.2a (schwerpunkt/s4-2a-prismen-zylinder.html). Liest Kopf (inkl. <style>) und
Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (teile/*.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/logarithmen.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-prismen-zylinder-thema, lp-prismen-zylinder-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegen teile/*.js und fest.json
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/prismen-zylinder.html'
NAME = 'Prismen und Zylinder'
MARKE = '\n/* ════════ Prismen und Zylinder'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/logarithmen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    # Bis zur Freischaltung unverlinkt: noindex, bis scripts/build-seo.py den Block erzeugt.
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Logarithmen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Logarithmen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-logarithmen-', 'lp-prismen-zylinder-')
    alt = alt.replace('\n/* ════════ Logarithmen', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Logarithmen', '<script>\n/* Leitprogramm Prismen und Zylinder', 1)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(MARKE)]
i = alt.index('<script>\n  window.MathJax')
j = alt.index('<script>\n/* Leitprogramm Prismen und Zylinder')
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Prismen und Zylinder (26.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg) wie im Leitprogramm Logarithmen.
   Farben: Grundfläche und Deckfläche blau, Mantel, Umfang und Seitenkante orange, Höhe grün, Fehler rot. */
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
/* Rückwärts rechnen (Kapitel 5): Eingabezeile unter dem Bild */
.rw-zeile{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.95rem;margin:6px 0 4px}
.rw-zeile input{width:6.5em;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.rw-zeile input:focus{outline:none;border-color:var(--orange-rand)}
.rw-pruefen{font-family:var(--sans);font-size:.82rem;cursor:pointer;border-radius:999px;padding:4px 14px;border:1px solid var(--orange-rand);background:var(--karte);color:var(--tinte)}
.rw-rueck{font-family:var(--sans);font-size:.9rem;border-radius:7px;margin:6px auto 0;max-width:60ch}
.rw-rueck:empty{display:none}
.rw-rueck.richtig{background:var(--gruen-hell);border-left:4px solid var(--gruen-rand);padding:8px 12px}
.rw-rueck.falsch{background:var(--rot-hell);border-left:4px solid var(--rot-rand);padding:8px 12px}
.rw-rueck.hinweis{background:var(--papier-2);padding:8px 12px}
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


TS = '../schwerpunkt/s4-2a-prismen-zylinder.html'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 5.2 · GF 5.4 · SP 4.1</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Jedes Prisma steht auf einer ebenen Figur, jeder Zylinder auf einem Kreis. Darum brauchst du hier die Flächen von Dreieck, Trapez und Kreis, den Satz des Pythagoras und den Sinus im rechtwinkligen Dreieck. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('g5-2c-kreis-flaeche-umfang', 'Kreis: Umfang, Fläche und der Sektor') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Berechne den Flächeninhalt: ein Dreieck mit der Grundseite \(8\ \text{cm}\) und der zugehörigen Höhe \(5\ \text{cm}\); ein Trapez mit den parallelen Seiten \(9\ \text{cm}\) und \(5\ \text{cm}\) im Abstand \(4\ \text{cm}\).',
     r'<p>Dreieck: \(A = \tfrac{1}{2} \cdot 8 \cdot 5\ \text{cm}^2 = 20\ \text{cm}^2\). Trapez: \(A = \tfrac{9 + 5}{2} \cdot 4\ \text{cm}^2 = 28\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramme <a href="dreiecke.html#k3">Dreiecke</a>, Kapitel 3, und <a href="vierecke.html#k2">Vierecke</a>, Kapitel 2 und 3.</p>', ''),
    ('0b', 2, r'Ein Kreis hat den Radius \(3\ \text{cm}\). Berechne Umfang und Flächeninhalt, exakt mit \(\pi\) und auf zwei Dezimalen gerundet.',
     r'<p>\(U = 2\pi r = 6\pi\ \text{cm} \approx 18.85\ \text{cm}\); \(A = \pi r^2 = 9\pi\ \text{cm}^2 \approx 28.27\ \text{cm}^2\).</p><p class="komm">Unsicher? Leitprogramm <a href="kreis-kreisteile.html#k2">Kreis und Kreisteile</a>, Kapitel 2.</p>', ''),
    ('0c', 2, r'Rechtwinklige Dreiecke: Die Katheten messen \(20\ \text{cm}\) und \(21\ \text{cm}\) — wie lang ist die Hypotenuse? Die Hypotenuse misst \(37\ \text{cm}\), eine Kathete \(12\ \text{cm}\) — wie lang ist die andere Kathete?',
     r'<p>\(\sqrt{20^2 + 21^2}\ \text{cm} = \sqrt{841}\ \text{cm} = 29\ \text{cm}\); \(\sqrt{37^2 - 12^2}\ \text{cm} = \sqrt{1225}\ \text{cm} = 35\ \text{cm}\).</p><p class="komm">Unsicher? Leitprogramm <a href="dreiecke.html#k4">Dreiecke</a>, Kapitel 4.</p>', ''),
    ('0d', 2, r'In einem rechtwinkligen Dreieck misst die Hypotenuse \(12\ \text{cm}\), ein spitzer Winkel \(35^\circ\). Wie lang ist die Kathete, die diesem Winkel gegenüberliegt? Runde auf zwei Dezimalen.',
     r'<p>Gegenkathete \(= 12 \cdot \sin(35^\circ)\ \text{cm} \approx 6.88\ \text{cm}\).</p><p class="komm">Unsicher? Leitprogramm <a href="trigonometrische-berechnungen.html#k1">Trigonometrische Berechnungen</a>, Kapitel 1.</p>', ''),
    ('0e', 2, r'Ein Quader hat die Kanten \(2\ \text{cm}\), \(3\ \text{cm}\) und \(6\ \text{cm}\). Wie lang ist seine Raumdiagonale?',
     r'<p>\(d = \sqrt{2^2 + 3^2 + 6^2}\ \text{cm} = \sqrt{49}\ \text{cm} = 7\ \text{cm}\).</p><p class="komm">Unsicher? Leitprogramm <a href="raumgeometrie-grundlagen.html#k3">Raumgeometrie: Grundlagen</a>, Kapitel 3. Dort lernst du auch, Körper im Schrägbild zu lesen und Winkel im Raum zu bestimmen; hier wird beides vorausgesetzt.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
sim1 = '''      <figure class="sim sim-gross" id="sim1" aria-label="Gerades Prisma über einem regelmässigen Vieleck: drehen und zum Netz aufklappen">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Prisma im Schrägbild; mit dem Regler «aufklappen» wird daraus das Netz"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sl-row">
          ''' + regler('s1', 'n', 'akz-blau', 'Ecken <span class="var">n</span>', 3, 8, 4, '4') + '''
          ''' + regler('s1', 'a', 'akz-blau', 'Seite <span class="var">a</span>', 2, 6, 3, '3 cm') + '''
          ''' + regler('s1', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 10, 4, '4 cm') + '''
          ''' + regler('s1', 't', 'akz-orange', 'aufklappen', 0, 100, 0, '0 %', 5) + '''
          ''' + regler('s1', 'w', '', 'drehen', -60, 60, 25, '25°', 5) + '''
        </div>
        <figcaption>Die Grundfläche ist ein regelmässiges Vieleck mit \\(n\\) Ecken und der Seite \\(a\\). Blau sind Grundfläche und Deckfläche, orange die Seitenflächen (der Mantel), verdeckte Kanten sind gestrichelt. Die Zeile unter dem Bild rechnet mit; wonach eine Aufgabe fragt, zeigt sie erst nach dem ✓.</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Das gerade Prisma</div>
          <p><b>So entsteht es:</b> Eine ebene Figur mit geraden Seiten, die <b>Grundfläche</b> \(G\), wird senkrecht um die <b>Höhe</b> \(h\) verschoben. Oben liegt die gleich grosse, parallele <b>Deckfläche</b>. Die Seitenflächen sind Rechtecke; zusammen bilden sie den <b>Mantel</b> \(M\).</p>
          <p><b>Zählen:</b> Ein Prisma über einem \(n\)-Eck hat \(2n\) Ecken, \(3n\) Kanten und \(n + 2\) Flächen.</p>
          <p><b>Netz:</b> Aufgeklappt liegen die Seitenflächen nebeneinander und bilden ein Rechteck. Seine Breite ist der Umfang \(U\) der Grundfläche, seine Höhe ist \(h\).</p>
          <p>\[ M = U \cdot h \qquad O = 2 \cdot G + M \]</p>
          <p><b>Beispiel:</b> Die Grundfläche ist ein rechtwinkliges Dreieck mit den Seiten \(9\), \(12\) und \(15\ \text{cm}\), die Höhe \(h = 7\ \text{cm}\). Dann ist \(U = 36\ \text{cm}\), \(M = 36 \cdot 7\ \text{cm}^2 = 252\ \text{cm}^2\), \(G = \tfrac{1}{2} \cdot 9 \cdot 12\ \text{cm}^2 = 54\ \text{cm}^2\) und \(O = 2 \cdot 54\ \text{cm}^2 + 252\ \text{cm}^2 = 360\ \text{cm}^2\).</p>
          <p><b>Quader und Würfel</b> sind Prismen mit einem Rechteck oder Quadrat als Grundfläche: \(O = 2 \cdot (ab + ac + bc)\), beim Würfel \(O = 6a^2\).</p>
          <p class="komm">Die Grundfläche muss nicht unten liegen. Bei einem liegenden Prisma (Dach, Trog) sind Grundfläche und Deckfläche die zwei gleichen, parallelen Flächen an den Enden; die Höhe des Prismas ist dann seine Länge.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Mantel und Oberfläche verwechseln: Der Mantel sind nur die Seitenflächen. Zur Oberfläche gehören Grundfläche <b>und</b> Deckfläche dazu, also zweimal \(G\).</p>
          <p>Beim Umfang eine Seite vergessen: Im Dreieck gehört die Hypotenuse dazu, im Rechteck sind es vier Seiten.</p>
          <p>Offene Körper: Eine Schachtel ohne Deckel hat nur <b>ein</b> Rechteck als Boden. Lies genau, welche Flächen wirklich da sind.</p>
          <p>«Grundfläche ist, was unten liegt»: Beim liegenden Prisma stimmt das nicht.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 2, r'Die Grundfläche eines Prismas ist ein Achteck. Wie viele Ecken, Kanten und Flächen hat das Prisma? Ein anderes Prisma hat \(11\) Flächen: Welche Form hat seine Grundfläche?',
     r'<p>Achteck: \(2 \cdot 8 = 16\) Ecken, \(3 \cdot 8 = 24\) Kanten, \(8 + 2 = 10\) Flächen.</p><p>\(11\) Flächen: \(n + 2 = 11\), also \(n = 9\). Die Grundfläche ist ein Neuneck.</p>', ''),
    ('1b', 3, r'Ein gerades Prisma hat als Grundfläche ein rechtwinkliges Dreieck mit den Seiten \(8\ \text{cm}\), \(15\ \text{cm}\) und \(17\ \text{cm}\). Es ist \(8\ \text{cm}\) hoch. Berechne Mantel und Oberfläche.',
     r'<p>\(U = 8 + 15 + 17 = 40\ \text{cm}\), also \(M = U \cdot h = 40 \cdot 8\ \text{cm}^2 = 320\ \text{cm}^2\).</p><p>\(G = \tfrac{1}{2} \cdot 8 \cdot 15\ \text{cm}^2 = 60\ \text{cm}^2\) (die Katheten sind \(8\) und \(15\)).</p><p>\(O = 2 \cdot 60\ \text{cm}^2 + 320\ \text{cm}^2 = 440\ \text{cm}^2\).</p>', ''),
    ('1c', 2, r'Eine oben offene Schachtel ist \(20\ \text{cm}\) lang, \(12\ \text{cm}\) breit und \(6\ \text{cm}\) hoch. Wie viel Karton braucht sie (ohne Klebelaschen)?',
     r'<p>Boden: \(20 \cdot 12\ \text{cm}^2 = 240\ \text{cm}^2\). Mantel: \(U \cdot h = 2 \cdot (20 + 12) \cdot 6\ \text{cm}^2 = 384\ \text{cm}^2\).</p><p>Zusammen \(240\ \text{cm}^2 + 384\ \text{cm}^2 = 624\ \text{cm}^2\). Der Deckel fehlt, darum zählt das Rechteck nur einmal.</p>', ''),
    ('1d', 2, r'Zwei gerade Prismen sind gleich hoch. Das eine hat ein Quadrat mit der Seite \(6\ \text{cm}\) als Grundfläche, das andere ein gleichseitiges Dreieck mit der Seite \(8\ \text{cm}\). Haben sie denselben Mantel? Haben sie dieselbe Oberfläche? Begründe.',
     r'<p>Mantel: ja. Beide Grundflächen haben den Umfang \(24\ \text{cm}\) (\(4 \cdot 6\) und \(3 \cdot 8\)), und \(M = U \cdot h\).</p><p>Oberfläche: nein. Das Quadrat misst \(36\ \text{cm}^2\), das Dreieck \(\tfrac{\sqrt{3}}{4} \cdot 8^2\ \text{cm}^2 \approx 27.71\ \text{cm}^2\). Gleicher Umfang heisst nicht gleiche Fläche.</p>', ''),
    ('1e', 3, r'Eine Säule mit quadratischem Querschnitt (Seite \(0.4\ \text{m}\)) ist \(3\ \text{m}\) hoch. Ihre Seitenflächen werden gestrichen. Wie gross ist die Fläche? Für wie viele solche Säulen reicht ein Kessel Farbe, der \(30\ \text{m}^2\) deckt?',
     r'<p>Gestrichen wird der Mantel: \(M = U \cdot h = 4 \cdot 0.4 \cdot 3\ \text{m}^2 = 4.8\ \text{m}^2\).</p><p>\(30 : 4.8 = 6.25\). Der Kessel reicht für \(6\) ganze Säulen.</p>', ''),
])
k1 = kapitel(1, 'prisma', 'Das gerade Prisma: Netz, Mantel, Oberfläche', 40,
             'Du beschreibst ein gerades Prisma mit Grundfläche, Deckfläche, Mantel und Höhe, liest sein Netz und berechnest Mantel und Oberfläche, auch bei offenen Körpern.',
             ('s4-2a-lp-prisma', 'Das gerade Prisma: Netz, Mantel und Oberfläche'), sim1,
             ('s4-2a-lp-kontrolle-prisma', 'Kontrolle: Prisma, Mantel und Oberfläche'), fest1, GANZ,
             [uebung('ekf', 'Ecken, Kanten, Flächen'), uebung('mantel-ober', 'Mantel und Oberfläche'), uebung('offen', 'Oben offen')],
             auf1, 'Themenseite <a href="@TS@#definition">4.2a, Abschnitt «Prisma, Quader, Würfel»</a>, Aufgabe A2 (Netz skizzieren).', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 2
sim2 = '''      <figure class="sim sim-gross" id="sim2" aria-label="Prisma aus Schichten von einem Zentimeter Höhe">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Quader oder Dreiecksprisma, in Schichten von einem Zentimeter geteilt"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label>Grundfläche <select data-p="form" aria-label="Form der Grundfläche"><option value="rechteck">Rechteck</option><option value="dreieck">rechtwinkliges Dreieck</option></select></label>
          <label><input type="checkbox" data-p="lieg"> liegend</label>
        </div>
        <div class="sl-row">
          ''' + regler('s2', 'a', 'akz-blau', 'Seite <span class="var">a</span>', 1, 8, 4, '4 cm') + '''
          ''' + regler('s2', 'b', 'akz-blau', 'Seite <span class="var">b</span>', 1, 6, 3, '3 cm') + '''
          ''' + regler('s2', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 1, 8, 2, '2 cm') + '''
          ''' + regler('s2', 'w', '', 'drehen', -60, 60, 30, '30°', 5) + '''
        </div>
        <figcaption>Jede Schicht ist \\(1\\ \\text{cm}\\) dick. Beim Rechteck siehst du die einzelnen Würfel von \\(1\\ \\text{cm}^3\\). Beim Dreieck sind \\(a\\) und \\(b\\) die beiden Katheten. «liegend» kippt den Körper: Die Grundfläche steht dann vorn, die Höhe des Prismas wird zur Länge.</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Volumen: Grundfläche mal Höhe</div>
          <p><b>Die Idee:</b> Eine Schicht von \(1\ \text{cm}\) Höhe fasst so viele Kubikzentimeter, wie die Grundfläche Quadratzentimeter misst. Ein Prisma der Höhe \(h\) besteht aus \(h\) solchen Schichten.</p>
          <p>\[ V = G \cdot h \]</p>
          <p>Das gilt für <b>jedes</b> Prisma, welche Form die Grundfläche auch hat. Beim Quader ist \(G = a \cdot b\), also \(V = a \cdot b \cdot c\); beim Würfel \(V = a^3\).</p>
          <p><b>Beispiel:</b> Die Grundfläche ist ein rechtwinkliges Dreieck mit den Katheten \(9\ \text{cm}\) und \(12\ \text{cm}\), die Höhe \(h = 7\ \text{cm}\). \(G = \tfrac{1}{2} \cdot 9 \cdot 12\ \text{cm}^2 = 54\ \text{cm}^2\), \(V = 54 \cdot 7\ \text{cm}^3 = 378\ \text{cm}^3\).</p>
          <p><b>Liegendes Prisma:</b> Zuerst die zwei gleichen, parallelen Flächen suchen. Das ist die Grundfläche. Ihr Abstand ist die Höhe \(h\), auch wenn er im Bild «Länge» heisst.</p>
          <p><b>Einheiten:</b> Von einer Volumeneinheit zur nächsten ist der Faktor \(1000\).</p>
          <p>\[ 1\ \text{m}^3 = 1000\ \text{dm}^3 \qquad 1\ \text{dm}^3 = 1000\ \text{cm}^3 \qquad 1\ \text{cm}^3 = 1000\ \text{mm}^3 \]</p>
          <p>\[ 1\ \text{L} = 1\ \text{dm}^3 = 1000\ \text{cm}^3 \qquad 1\ \text{m}^3 = 1000\ \text{L} \]</p>
          <p class="komm">Warum \(1000\)? Ein Würfel von \(1\ \text{dm}\) Kantenlänge ist \(10\ \text{cm}\) lang, breit und hoch: \(10 \cdot 10 \cdot 10 = 1000\) Würfel von \(1\ \text{cm}^3\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Faktor \(\tfrac{1}{2}\) der Dreiecksfläche vergessen: \(9 \cdot 12 \cdot 7\) wäre ein Quader, das Dreiecksprisma ist halb so gross.</p>
          <p>Mit \(100\) oder \(10\) umrechnen: \(10\) gilt für Längen, \(100\) für Flächen, \(1000\) für Volumen. \(2.5\ \text{dm}^3\) sind \(2500\ \text{cm}^3\), nicht \(250\ \text{cm}^3\).</p>
          <p>Einheiten mischen: Alle Längen zuerst in dieselbe Einheit bringen, dann rechnen.</p>
          <p>Beim liegenden Prisma die Höhe der Grundfläche (des Giebels) für die Höhe des Prismas halten.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 2, r'Die Grundfläche eines Prismas ist ein Trapez mit den parallelen Seiten \(7\ \text{cm}\) und \(3\ \text{cm}\) im Abstand \(4\ \text{cm}\). Das Prisma ist \(12\ \text{cm}\) hoch. Berechne das Volumen.',
     r'<p>\(G = \tfrac{7 + 3}{2} \cdot 4\ \text{cm}^2 = 20\ \text{cm}^2\), \(V = G \cdot h = 20 \cdot 12\ \text{cm}^3 = 240\ \text{cm}^3\).</p>', ''),
    ('2b', 3, r'Rechne um: \(3.2\ \text{dm}^3\) in \(\text{cm}^3\); \(750\ \text{cm}^3\) in Liter; \(0.045\ \text{m}^3\) in Liter.',
     r'<p>\(3.2\ \text{dm}^3 = 3200\ \text{cm}^3\); \(750\ \text{cm}^3 = 0.75\ \text{dm}^3 = 0.75\ \text{L}\); \(0.045\ \text{m}^3 = 45\ \text{dm}^3 = 45\ \text{L}\).</p>', ''),
    ('2c', 3, r'Ein Schwimmbecken ist \(25\ \text{m}\) lang und \(10\ \text{m}\) breit. Die Wassertiefe nimmt in Längsrichtung gleichmässig von \(1.2\ \text{m}\) auf \(2\ \text{m}\) zu. Wie viel Wasser fasst das Becken, in \(\text{m}^3\) und in Litern?',
     r'<p>Das Becken ist ein liegendes Prisma. Seine Grundfläche ist die Seitenwand, ein Trapez: \(G = \tfrac{1.2 + 2}{2} \cdot 25\ \text{m}^2 = 40\ \text{m}^2\).</p><p>Die Höhe des Prismas ist die Breite des Beckens: \(V = 40 \cdot 10\ \text{m}^3 = 400\ \text{m}^3 = 400\,000\ \text{L}\).</p>', ''),
    ('2d', 2, r'Ein Dachraum hat die Form eines liegenden Prismas. Der Giebel ist ein Dreieck, \(8\ \text{m}\) breit und \(3\ \text{m}\) hoch; das Dach ist \(12\ \text{m}\) lang. Jemand rechnet \(8 \cdot 3 \cdot 12 = 288\ \text{m}^3\). Was ist falsch? Gib das richtige Volumen an.',
     r'<p>Die Grundfläche ist ein Dreieck, es fehlt der Faktor \(\tfrac{1}{2}\): \(G = \tfrac{1}{2} \cdot 8 \cdot 3\ \text{m}^2 = 12\ \text{m}^2\).</p><p>\(V = 12 \cdot 12\ \text{m}^3 = 144\ \text{m}^3\). Gerechnet wurde ein Quader, der doppelt so gross ist.</p>', ''),
    ('2e', 2, r'Eine Pflanzkiste ist innen \(80\ \text{cm}\) lang, \(20\ \text{cm}\) breit und \(15\ \text{cm}\) hoch. Sie wird bis \(2\ \text{cm}\) unter den Rand mit Erde gefüllt. Reicht ein Sack mit \(20\ \text{L}\) Erde?',
     r'<p>Füllhöhe \(13\ \text{cm}\): \(V = 80 \cdot 20 \cdot 13\ \text{cm}^3 = 20\,800\ \text{cm}^3 = 20.8\ \text{L}\).</p><p>Der Sack reicht knapp nicht: Es fehlen \(0.8\ \text{L}\).</p>', ''),
])
k2 = kapitel(2, 'volumen', 'Volumen: Grundfläche mal Höhe', 40,
             'Du begründest mit Schichten, warum das Volumen eines Prismas Grundfläche mal Höhe ist, wendest das auf stehende und liegende Prismen an und rechnest Volumeneinheiten und Liter um.',
             ('s4-2a-lp-volumen', 'Volumen: Grundfläche mal Höhe'), sim2,
             ('s4-2a-lp-kontrolle-volumen', 'Kontrolle: Volumen und Einheiten'), fest2, GANZ,
             [uebung('vol-prisma', 'Volumen eines Prismas'), uebung('einheiten', 'Volumeneinheiten umrechnen'), uebung('liter', 'Wie viele Liter?')],
             auf2, 'Themenseite <a href="@TS@#definition">4.2a, Abschnitt «Prisma, Quader, Würfel»</a>, Aufgabe A1 (Körper und Formel zuordnen). Das Aquarium der Aufgabe A4 kennst du aus dem Clip.', 'K2')

# ------------------------------------------------------------------ Kapitel 3
sim3 = '''      <figure class="sim sim-gross" id="sim3" aria-label="Kreiszylinder: der Mantel rollt zu einem Rechteck ab">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Kreiszylinder; mit dem Regler «abrollen» wird der Mantel zum Rechteck, Boden und Deckel klappen weg"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label><input type="checkbox" data-p="deckel" checked> mit Deckel</label>
        </div>
        <div class="sl-row">
          ''' + regler('s3', 'r', 'akz-blau', 'Radius <span class="var">r</span>', 1, 5, 3, '3 cm', 0.5) + '''
          ''' + regler('s3', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 10, 8, '8 cm') + '''
          ''' + regler('s3', 't', 'akz-orange', 'abrollen', 0, 100, 0, '0 %', 5) + '''
          ''' + regler('s3', 'e', '', 'Blickhöhe', 5, 60, 20, '20°', 5) + '''
        </div>
        <figcaption>Blau sind die Kreise (Boden und Deckel), orange ist der Mantel. Die Zeile unter dem Bild rechnet mit der π-Taste und zeigt gerundete Werte; wonach eine Aufgabe fragt, zeigt sie erst nach dem ✓.</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Der gerade Kreiszylinder</div>
          <p><b>So entsteht er:</b> Ein Kreis mit Radius \(r\) wird senkrecht um die Höhe \(h\) verschoben. Der Zylinder ist ein «Prisma mit unendlich vielen Ecken»: Alles vom Prisma gilt weiter, nur ist die Grundfläche ein Kreis.</p>
          <p>\[ G = \pi r^2 \qquad V = G \cdot h = \pi r^2 h \]</p>
          <p><b>Mantel:</b> Entlang einer <b>Mantellinie</b> aufgeschnitten und abgerollt, wird er ein Rechteck. Seine Breite ist der Kreisumfang \(2\pi r\), seine Höhe ist \(h\).</p>
          <p>\[ M = 2\pi r \cdot h \qquad O = 2 \cdot \pi r^2 + 2\pi r h = 2\pi r \cdot (r + h) \]</p>
          <p><b>Beispiel:</b> \(r = 5\ \text{cm}\), \(h = 4\ \text{cm}\). \(V = \pi \cdot 5^2 \cdot 4\ \text{cm}^3 = 100\pi\ \text{cm}^3 \approx 314.16\ \text{cm}^3\); \(M = 2\pi \cdot 5 \cdot 4\ \text{cm}^2 = 40\pi\ \text{cm}^2 \approx 125.66\ \text{cm}^2\); \(O = 2\pi \cdot 5 \cdot (5 + 4)\ \text{cm}^2 = 90\pi\ \text{cm}^2 \approx 282.74\ \text{cm}^2\).</p>
          <p><b>Runden:</b> Rechne mit der π-Taste, nicht mit \(3.14\). Lass Zwischenwerte im Rechner stehen und runde erst das Ergebnis: auf zwei Dezimalen, wenn es nicht aufgeht. Ein gerundeter Wert bekommt das Zeichen \(\approx\). Was aufgeht, gibst du genau an, zum Beispiel \(187.5\ \text{cm}^3\) oder \(0.216\ \text{m}^3\).</p>
          <p class="komm">Die Mantellinien sind die Strecken auf dem Mantel, die Boden und Deckel senkrecht verbinden. Beim geraden Zylinder ist jede so lang wie die Höhe.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Durchmesser statt Radius einsetzen: Bei \(d = 10\ \text{cm}\) ist \(r = 5\ \text{cm}\). Mit \(d\) gerechnet wird das Volumen viermal zu gross.</p>
          <p>Das Quadrat vergessen oder am falschen Ort setzen: \(\pi r^2 h\) ist das Volumen, \(2\pi r h\) der Mantel.</p>
          <p>Offene Gefässe: Ein Becher oder eine Tonne ohne Deckel hat aussen nur <b>einen</b> Kreis: \(\pi r^2 + 2\pi r h\).</p>
          <p>Mit \(3.14\) rechnen oder unterwegs runden: Das Ergebnis weicht in der letzten Stelle ab.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 3, r'Ein Zylinder hat den Radius \(4.5\ \text{cm}\) und die Höhe \(14\ \text{cm}\). Berechne Volumen, Mantel und Oberfläche, je auf zwei Dezimalen.',
     r'<p>\(V = \pi \cdot 4.5^2 \cdot 14\ \text{cm}^3 = 283.5\pi\ \text{cm}^3 \approx 890.64\ \text{cm}^3\).</p><p>\(M = 2\pi \cdot 4.5 \cdot 14\ \text{cm}^2 = 126\pi\ \text{cm}^2 \approx 395.84\ \text{cm}^2\).</p><p>\(O = 2\pi \cdot 4.5 \cdot (4.5 + 14)\ \text{cm}^2 = 166.5\pi\ \text{cm}^2 \approx 523.08\ \text{cm}^2\).</p>', ''),
    ('3b', 2, r'Eine Konservendose hat den Durchmesser \(7.4\ \text{cm}\) und die Höhe \(11\ \text{cm}\). Wie viel fasst sie, und wie gross ist das Etikett, das den ganzen Mantel bedeckt?',
     r'<p>\(r = 3.7\ \text{cm}\). \(V = \pi \cdot 3.7^2 \cdot 11\ \text{cm}^3 \approx 473.09\ \text{cm}^3\).</p><p>Etikett \(= M = 2\pi \cdot 3.7 \cdot 11\ \text{cm}^2 = 81.4\pi\ \text{cm}^2 \approx 255.73\ \text{cm}^2\).</p>', ''),
    ('3c', 2, r'Eine Plakatsäule hat den Durchmesser \(1.2\ \text{m}\) und ist \(3\ \text{m}\) hoch. Wie gross ist die Fläche, die sich bekleben lässt?',
     r'<p>Beklebt wird der Mantel: \(M = 2\pi r h = \pi \cdot 1.2 \cdot 3\ \text{m}^2 = 3.6\pi\ \text{m}^2 \approx 11.31\ \text{m}^2\).</p>', ''),
    ('3d', 3, r'Ein Blatt A4 (\(29.7\ \text{cm} \times 21\ \text{cm}\)) lässt sich auf zwei Arten zu einem Zylindermantel rollen: mit der langen oder mit der kurzen Seite als Umfang. Vergleiche Mantel und Volumen der beiden Zylinder.',
     r'<p>Der Mantel ist beide Male das Blatt: \(29.7 \cdot 21\ \text{cm}^2 = 623.7\ \text{cm}^2\).</p><p>Lange Seite als Umfang: \(r = \tfrac{29.7}{2\pi}\ \text{cm} \approx 4.73\ \text{cm}\), \(h = 21\ \text{cm}\), \(V \approx 1474.08\ \text{cm}^3\).</p><p>Kurze Seite als Umfang: \(r = \tfrac{21}{2\pi}\ \text{cm} \approx 3.34\ \text{cm}\), \(h = 29.7\ \text{cm}\), \(V \approx 1042.28\ \text{cm}^3\).</p><p>Gleicher Mantel, aber der niedrige, breite Zylinder fasst rund \(1.41\)-mal so viel: Der Radius zählt im Quadrat.</p>', ''),
    ('3e', 3, r'Eine zylinderförmige Dose hat innen den Durchmesser \(12\ \text{cm}\) und die Höhe \(15\ \text{cm}\). Passt ein gerader Stab von \(20\ \text{cm}\) Länge ganz hinein, wenn der Deckel geschlossen wird?',
     r'<p>Die längste Strecke in der Dose führt schräg vom Bodenrand zum gegenüberliegenden Deckelrand. Sie ist die Hypotenuse eines rechtwinkligen Dreiecks mit den Katheten \(d = 12\ \text{cm}\) und \(h = 15\ \text{cm}\).</p><p>\(\sqrt{12^2 + 15^2}\ \text{cm} = \sqrt{369}\ \text{cm} \approx 19.21\ \text{cm}\). Der Stab ist länger: Er passt nicht hinein.</p>', ''),
])
zus3 = ''
k3 = kapitel(3, 'zylinder', 'Der Kreiszylinder', 45,
             'Du überträgst die Formeln des Prismas auf den Kreiszylinder, rollst den Mantel zu einem Rechteck ab und berechnest Volumen, Mantel und Oberfläche — auch bei offenen Gefässen und wenn der Durchmesser gegeben ist.',
             ('s4-2a-lp-zylinder', 'Der Kreiszylinder: Volumen, Mantel, Oberfläche'), sim3,
             ('s4-2a-lp-kontrolle-zylinder', 'Kontrolle: der Kreiszylinder'), fest3, RECHNER,
             [uebung('zyl-vol', 'Volumen eines Zylinders'), uebung('zyl-ober', 'Mantel und Oberfläche')],
             auf3, 'Themenseite <a href="@TS@#darstellungen">4.2a, Abschnitt «Der gerade Kreiszylinder»</a>. Die Körper der Aufgaben A3 bis A5 dort rechnen die Clips dieses Leitprogramms vor: zum Nachlesen, nicht zum Üben.', 'K1 · K2', zus3)

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4" aria-label="Stapel aus Schichten: die Deckfläche wird seitlich verschoben">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Stapel aus dünnen Schichten, geschert zu einem schiefen Körper; eingezeichnet sind Höhe h, Seitenkante s und Verschiebung v"></svg>
        <div class="sim-formel" aria-live="polite"></div>
        <div class="sim-schalter">
          <label>Körper <select data-p="form" aria-label="Form des Stapels"><option value="prisma">Prisma (Quadrat, 3 cm)</option><option value="zylinder">Zylinder (r = 1.5 cm)</option></select></label>
        </div>
        <div class="sl-row">
          ''' + regler('s4', 'h', 'akz-gruen', 'Höhe <span class="var">h</span>', 2, 8, 6, '6 cm', 0.5) + '''
          ''' + regler('s4', 'v', 'akz-orange', 'schieben <span class="var">v</span>', 0, 6, 0, '0 cm', 0.5) + '''
        </div>
        <figcaption>Der Stapel besteht aus Schichten von \\(0.5\\ \\text{cm}\\). Der orange Regler schiebt die Deckfläche um \\(v\\) nach rechts; jede Schicht rutscht ein Stück mit. Grün gestrichelt ist die Höhe \\(h\\), orange die Seitenkante \\(s\\) (beim Zylinder: die Mantellinie).</figcaption>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Schiefe Körper und das Prinzip von Cavalieri</div>
          <p><b>Schief</b> heisst: Die Deckfläche liegt nicht senkrecht über der Grundfläche. Grundfläche und Deckfläche bleiben gleich gross und parallel, die Seitenflächen werden Parallelogramme.</p>
          <p><b>Höhe:</b> Die Höhe \(h\) ist der <b>senkrechte Abstand</b> zwischen Grundfläche und Deckfläche. Die Seitenkante \(s\) (beim Zylinder: die Mantellinie) steht schief und ist länger als \(h\).</p>
          <p><b>Prinzip von Cavalieri:</b> Zwei Körper mit gleicher Höhe, deren Schnittflächen in jeder Höhe gleich gross sind, haben dasselbe Volumen. Darum gilt auch für schiefe Prismen und Zylinder:</p>
          <p>\[ V = G \cdot h \]</p>
          <p><b>Die Höhe finden:</b> Seitenkante \(s\), Verschiebung \(v\) der Deckfläche und Höhe \(h\) bilden ein rechtwinkliges Dreieck mit der Hypotenuse \(s\).</p>
          <p>\[ h = \sqrt{s^2 - v^2} \qquad \text{oder} \qquad h = s \cdot \sin(\alpha) \]</p>
          <p>Dabei ist \(\alpha\) der Neigungswinkel der Seitenkante gegen die Grundfläche.</p>
          <p><b>Beispiel:</b> \(G = 30\ \text{cm}^2\), \(s = 10\ \text{cm}\), \(v = 6\ \text{cm}\). Dann ist \(h = \sqrt{10^2 - 6^2}\ \text{cm} = 8\ \text{cm}\) und \(V = 30 \cdot 8\ \text{cm}^3 = 240\ \text{cm}^3\).</p>
          <p class="komm">Die Themenseite nennt die schiefe Kante des Münzstapels «Seitenlinie». Hier heisst sie beim Prisma Seitenkante und beim Zylinder Mantellinie, wie im Rahmenlehrplan.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(G \cdot s\) rechnen: Ins Volumen gehört die Höhe, nicht die Seitenkante. Mit \(s\) wird das Volumen zu gross.</p>
          <p>\(h = s - v\) rechnen: Die drei Strecken bilden ein rechtwinkliges Dreieck, es gilt Pythagoras.</p>
          <p>Sinus und Cosinus vertauschen: Die Höhe liegt dem Neigungswinkel gegenüber, also \(h = s \cdot \sin(\alpha)\). \(s \cdot \cos(\alpha)\) ist die Verschiebung.</p>
          <p>\(M = U \cdot h\) auch beim schiefen Körper verwenden: Das gilt nur für gerade Prismen und Zylinder. In diesem Leitprogramm berechnest du bei schiefen Körpern nur das Volumen.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 11, [
    ('4a', 3, r'Ein schiefes Prisma hat ein Quadrat mit der Seite \(5\ \text{cm}\) als Grundfläche. Seine Seitenkanten sind \(8.5\ \text{cm}\) lang, die Deckfläche ist um \(4\ \text{cm}\) verschoben. Berechne Höhe und Volumen.',
     r'<p>\(h = \sqrt{8.5^2 - 4^2}\ \text{cm} = \sqrt{56.25}\ \text{cm} = 7.5\ \text{cm}\).</p><p>\(V = G \cdot h = 25 \cdot 7.5\ \text{cm}^3 = 187.5\ \text{cm}^3\).</p>', ''),
    ('4b', 3, r'Ein schiefer Zylinder hat den Radius \(3\ \text{cm}\). Seine Mantellinien sind \(12\ \text{cm}\) lang und um \(70^\circ\) gegen die Grundfläche geneigt. Berechne die Höhe und das Volumen, je auf zwei Dezimalen.',
     r'<p>\(h = 12 \cdot \sin(70^\circ)\ \text{cm} \approx 11.28\ \text{cm}\).</p><p>\(V = \pi \cdot 3^2 \cdot 12 \cdot \sin(70^\circ)\ \text{cm}^3 \approx 318.83\ \text{cm}^3\) (mit der ungerundeten Höhe gerechnet).</p>', ''),
    ('4c', 2, r'Ein Stapel von \(500\) Blatt A4 (\(21\ \text{cm} \times 29.7\ \text{cm}\)) ist \(5\ \text{cm}\) hoch. Jemand stösst dagegen, der Stapel steht jetzt schief. Wie gross ist sein Volumen vorher und nachher? Begründe.',
     r'<p>Vorher: \(V = 21 \cdot 29.7 \cdot 5\ \text{cm}^3 = 3118.5\ \text{cm}^3\).</p><p>Nachher gleich viel: Jedes Blatt ist noch da und gleich gross, es liegt nur verschoben. Höhe und Schnittflächen sind gleich geblieben (Prinzip von Cavalieri).</p>', ''),
    ('4d', 3, r'Ein schiefes Prisma hat die Grundfläche \(24\ \text{cm}^2\), Seitenkanten von \(15\ \text{cm}\) und die Höhe \(12\ \text{cm}\). Jemand rechnet \(V = 24 \cdot 15 = 360\ \text{cm}^3\). Was ist falsch? Gib das richtige Volumen an und berechne, um wie viel die Deckfläche verschoben ist.',
     r'<p>Gerechnet wurde mit der Seitenkante statt mit der Höhe. Richtig: \(V = G \cdot h = 24 \cdot 12\ \text{cm}^3 = 288\ \text{cm}^3\).</p><p>Verschiebung: \(v = \sqrt{15^2 - 12^2}\ \text{cm} = \sqrt{81}\ \text{cm} = 9\ \text{cm}\).</p>', ''),
])
k4 = kapitel(4, 'schief', 'Schiefe Körper und das Prinzip von Cavalieri', 35,
             'Du unterscheidest gerade und schiefe Prismen und Zylinder, begründest mit dem Prinzip von Cavalieri, warum das Volumen gleich bleibt, und bestimmst die Höhe aus Seitenkante und Verschiebung oder Neigungswinkel.',
             ('s4-2a-lp-schief', 'Schiefe Körper und das Prinzip von Cavalieri'), sim4,
             ('s4-2a-lp-kontrolle-schief', 'Kontrolle: schiefe Körper'), fest4, RECHNER,
             [uebung('schief-vol', 'Höhe aus Seitenkante und Verschiebung'), uebung('schief-winkel', 'Höhe aus dem Neigungswinkel')],
             auf4, 'Themenseite <a href="@TS@#einstieg">4.2a, Einstieg «Münzstapel»</a>.', 'K1 · K2')

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim sim-gross" id="sim5" aria-label="Rückwärts rechnen: aus Volumen, Mantel oder Oberfläche eine fehlende Länge bestimmen">
        <div class="leiste" aria-live="polite"></div>
        <svg role="img" aria-label="Körper mit einer unbekannten Länge"></svg>
        <div class="rw-zeile"><label class="rw-label" for="s5-x">h =</label><input type="text" id="s5-x" data-p="x" inputmode="decimal" autocomplete="off" spellcheck="false"><span class="rw-einheit">cm</span><button type="button" class="rw-pruefen">Prüfen</button></div>
        <div class="rw-rueck" aria-live="polite"></div>
        <figcaption>Rechne auf Papier und mit dem Taschenrechner, tipp den Wert ein (Dezimalpunkt, ohne Einheit) und prüf ihn. Nach dem ✓ steht der Lösungsweg in der Leiste.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Rückwärts rechnen und zusammensetzen</div>
          <p><b>Formel umstellen:</b> Schreib die Formel hin, setz ein, was du kennst, und löse nach der gesuchten Grösse auf.</p>
          <p>\[ V = G \cdot h \;\Longrightarrow\; h = \frac{V}{G} \qquad\quad M = 2\pi r h \;\Longrightarrow\; h = \frac{M}{2\pi r} \]</p>
          <p><b>Steht die gesuchte Länge im Quadrat,</b> so löst du zuerst nach dem Quadrat auf und ziehst dann die Wurzel:</p>
          <p>\[ V = \pi r^2 h \;\Longrightarrow\; r^2 = \frac{V}{\pi h} \;\Longrightarrow\; r = \sqrt{\frac{V}{\pi h}} \]</p>
          <p>Die Gleichung \(r^2 = \ldots\) hat zwei Lösungen. Hier zählt nur die positive: Ein Radius ist eine Länge.</p>
          <p><b>Beispiel:</b> Ein Zylinder fasst \(750\ \text{cm}^3\) und ist \(12\ \text{cm}\) hoch. \(r = \sqrt{\tfrac{750}{12\pi}}\ \text{cm} \approx 4.46\ \text{cm}\).</p>
          <p><b>Würfel:</b> Aus \(O = 6a^2\) folgt \(a = \sqrt{O : 6}\), aus \(V = a^3\) folgt \(a = \sqrt[3]{V}\). Die Raumdiagonale ist \(d = a\sqrt{3}\), beim Quader \(d = \sqrt{a^2 + b^2 + c^2}\).</p>
          <p><b>Zusammengesetzte Körper:</b> Zerlege sie in Prismen und Zylinder. Volumen von Teilen, die aneinanderstossen, werden addiert; Hohlräume und Bohrungen werden abgezogen.</p>
          <p><b>Oberfläche zusammengesetzter Körper:</b> Nur was aussen liegt, zählt. Wo zwei Teile sich berühren, fällt die Berührungsfläche an <b>beiden</b> Teilen weg. Bei einer Bohrung fallen zwei Kreise weg, und die Innenwand kommt dazu.</p>
          <p><b>Beispiel:</b> Auf einem Quader (\(10\ \text{cm}\) lang, \(6\ \text{cm}\) breit, \(4\ \text{cm}\) hoch) steht ein Würfel mit der Kante \(3\ \text{cm}\). Volumen: \(10 \cdot 6 \cdot 4\ \text{cm}^3 + 3^3\ \text{cm}^3 = 267\ \text{cm}^3\). Oberfläche: Der Quader allein hat \(2 \cdot (60 + 40 + 24)\ \text{cm}^2 = 248\ \text{cm}^2\), der Würfel allein \(6 \cdot 9\ \text{cm}^2 = 54\ \text{cm}^2\). Die Berührungsfläche von \(9\ \text{cm}^2\) liegt innen, am Würfel unten und auf dem Quader oben:</p>
          <p>\[ O = 248\ \text{cm}^2 + 54\ \text{cm}^2 - 2 \cdot 9\ \text{cm}^2 = 284\ \text{cm}^2 \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Wurzel vergessen: \(\tfrac{V}{\pi h}\) ist erst \(r^2\).</p>
          <p>Halbieren statt die Wurzel ziehen: Aus \(r^2 = 25\) folgt \(r = 5\), nicht \(12.5\).</p>
          <p>Liter nicht umrechnen: \(1\ \text{L} = 1000\ \text{cm}^3\). Wer mit \(1\) statt \(1000\) rechnet, bekommt eine viel zu kleine Länge.</p>
          <p>Bei zusammengesetzten Körpern einfach die Oberflächen der Teile addieren: Die Berührungsflächen liegen innen und zählen nicht. Im Beispiel wären das \(302\ \text{cm}^2\) statt \(284\ \text{cm}^2\). Wer die Berührungsfläche nur einmal abzieht, kommt auf \(293\ \text{cm}^2\).</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 17, [
    ('5a', 2, r'Ein zylinderförmiges Messgefäss mit dem Radius \(5\ \text{cm}\) soll genau \(1\ \text{L}\) fassen. Wie hoch muss es mindestens sein? Runde auf zwei Dezimalen.',
     r'<p>\(1\ \text{L} = 1000\ \text{cm}^3\). \(h = \dfrac{V}{\pi r^2} = \dfrac{1000}{25\pi}\ \text{cm} \approx 12.73\ \text{cm}\).</p>', ''),
    ('5b', 3, r'Ein Würfel hat das Volumen \(343\ \text{cm}^3\). Berechne seine Kante, seine Oberfläche und seine Raumdiagonale.',
     r'<p>\(a = \sqrt[3]{343}\ \text{cm} = 7\ \text{cm}\).</p><p>\(O = 6 \cdot 7^2\ \text{cm}^2 = 294\ \text{cm}^2\).</p><p>\(d = a\sqrt{3} = 7\sqrt{3}\ \text{cm} \approx 12.12\ \text{cm}\).</p>', ''),
    ('5c', 3, r'Ein Rohr ist \(2\ \text{m}\) lang. Sein Aussendurchmesser misst \(10\ \text{cm}\), sein Innendurchmesser \(8\ \text{cm}\). Wie viel Material steckt in der Rohrwand, in \(\text{cm}^3\) und in \(\text{dm}^3\)?',
     r'<p>Aussenradius \(5\ \text{cm}\), Innenradius \(4\ \text{cm}\), Länge \(200\ \text{cm}\).</p><p>\(V = \pi \cdot 5^2 \cdot 200\ \text{cm}^3 - \pi \cdot 4^2 \cdot 200\ \text{cm}^3 = \pi \cdot (25 - 16) \cdot 200\ \text{cm}^3 = 1800\pi\ \text{cm}^3 \approx 5654.87\ \text{cm}^3 \approx 5.65\ \text{dm}^3\).</p>', ''),
    ('5d', 3, r'Ein Quader aus Aluminium ist \(12\ \text{cm}\) lang, \(8\ \text{cm}\) breit und \(5\ \text{cm}\) hoch. Von oben nach unten wird ein Loch mit dem Durchmesser \(6\ \text{cm}\) gebohrt. Berechne Volumen und Oberfläche des Werkstücks, je auf zwei Dezimalen.',
     r'<p>Volumen: \(12 \cdot 8 \cdot 5\ \text{cm}^3 - \pi \cdot 3^2 \cdot 5\ \text{cm}^3 = (480 - 45\pi)\ \text{cm}^3 \approx 338.63\ \text{cm}^3\).</p><p>Oberfläche: Der Quader hat \(2 \cdot (12 \cdot 8 + 12 \cdot 5 + 8 \cdot 5)\ \text{cm}^2 = 392\ \text{cm}^2\). Oben und unten fällt je ein Kreis weg: \(2 \cdot \pi \cdot 3^2 = 18\pi\). Die Innenwand kommt dazu: \(2\pi \cdot 3 \cdot 5 = 30\pi\).</p><p>\(O = (392 - 18\pi + 30\pi)\ \text{cm}^2 = (392 + 12\pi)\ \text{cm}^2 \approx 429.70\ \text{cm}^2\).</p>', ''),
    ('5e', 3, r'In eine leere, zylinderförmige Tonne mit dem Innendurchmesser \(60\ \text{cm}\) werden \(40\ \text{L}\) Wasser gegossen. Wie hoch steht das Wasser? Wie viele Liter braucht es für jeden weiteren Zentimeter? Runde je auf zwei Dezimalen.',
     r'<p>\(r = 30\ \text{cm}\), \(V = 40\ \text{L} = 40\,000\ \text{cm}^3\). \(h = \dfrac{V}{\pi r^2} = \dfrac{40\,000}{900\pi}\ \text{cm} \approx 14.15\ \text{cm}\).</p><p>Eine Schicht von \(1\ \text{cm}\) fasst \(\pi \cdot 30^2 \cdot 1\ \text{cm}^3 = 900\pi\ \text{cm}^3 \approx 2827.43\ \text{cm}^3 \approx 2.83\ \text{L}\).</p>', ''),
    ('5f', 3, r'Auf einem Quader (\(10\ \text{cm}\) lang, \(8\ \text{cm}\) breit, \(5\ \text{cm}\) hoch) steht ein Zylinder mit dem Radius \(3\ \text{cm}\) und der Höhe \(4\ \text{cm}\). Berechne Volumen und Oberfläche des ganzen Körpers, je auf zwei Dezimalen.',
     r'<p>Volumen: \(10 \cdot 8 \cdot 5\ \text{cm}^3 + \pi \cdot 3^2 \cdot 4\ \text{cm}^3 = (400 + 36\pi)\ \text{cm}^3 \approx 513.10\ \text{cm}^3\).</p><p>Oberfläche: Der Quader allein hat \(2 \cdot (80 + 50 + 40)\ \text{cm}^2 = 340\ \text{cm}^2\), der Zylinder allein \(2 \cdot \pi \cdot 3^2 + 2\pi \cdot 3 \cdot 4 = 42\pi\). Die Berührungsfläche ist ein Kreis von \(9\pi\); sie fällt am Zylinder unten und auf dem Quader oben weg.</p><p>\(O = (340 + 42\pi - 2 \cdot 9\pi)\ \text{cm}^2 = (340 + 24\pi)\ \text{cm}^2 \approx 415.40\ \text{cm}^2\).</p><p class="komm">Kurz: Der Deckel des Zylinders ersetzt den verdeckten Kreis auf dem Quader. Neu dazu kommt nur der Mantel des Zylinders.</p>', ''),
])
zus5 = '''
      <p class="phase"><span>▶</span> Mit dem Taschenrechner</p>
      <p>Wer dieselbe Formel für mehrere Körper braucht, tippt sie beim TI-30X Pro MathPrint nur einmal ein. Der Clip der Themenseite zeigt, wie.</p>
      ''' + clipkarte('s4-2a-ti30x-expr-eval', 'TI-30X: eine Formel einmal eintippen, mehrfach auswerten') + '''
'''
k5 = kapitel(5, 'rueckwaerts', 'Rückwärts rechnen und zusammensetzen', 50,
             'Du stellst die Formeln für Volumen, Mantel und Oberfläche nach einer fehlenden Länge um, begründest, warum nur die positive Wurzel zählt, und berechnest Volumen und Oberfläche zusammengesetzter Körper.',
             ('s4-2a-lp-rueckwaerts', 'Rückwärts rechnen und zusammensetzen'), sim5,
             ('s4-2a-lp-kontrolle-rueckwaerts', 'Kontrolle: rückwärts rechnen und zusammensetzen'), fest5, RECHNER,
             [uebung('radius', 'Radius aus Volumen und Höhe'), uebung('rueck', 'Fehlende Länge'), uebung('zusammen', 'Zusammengesetzte Körper')],
             auf5, 'Themenseite <a href="@TS@#theorie">4.2a, Abschnitt «Formeln umstellen und zusammensetzen»</a>, Aufgabe A7 (Vertiefung: die optimale Dose).', 'K2', zus5)

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/prismen-zylinder/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.2 · Kapitel 1–5</span><span class="zeit">≈ 35 min · 24 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Taschenrechner und Formelsammlung.<br>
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
          <p>Aufgabe → Kapitel: G1, G2 → 1 (G2c → 2); G3 → 2; G4 → 3; G5 → 4; G6, G7 → 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/stereometrie.html">Lernpfad 4.2 Stereometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Prismen und Zylinder, Version 1.1 (26.12.2026, nach der unabhängigen Prüfung). Gebaut aus scripts/lp/prismen-zylinder/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst, Aufgabenleiste und Übungen wie im
     Leitprogramm Logarithmen (scripts/lp/logarithmen/), Bereichsfarbe Violett wie in den Leitprogrammen des
     Schwerpunktfachs.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 «Stereometrie» (Geometrie) — die drei Kompetenzen, wörtlich wie in
     der RLP-Box der Themenseite schwerpunkt/s4-2a-prismen-zylinder.html (kein Vermerk «ohne Hilfsmittel»):
       K1  «geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder,
            Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben»
       K2  «deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen,
            Oberfläche) berechnen»
       K3  «die Ähnlichkeit für Berechnungen im Raum nutzen»
     Dieses Leitprogramm deckt den Teil a des Teilgebiets: Prisma und Kreiszylinder.

     Kompetenzmatrix (Kompetenz | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Prisma und Kreiszylinder beschreiben (Grund-, Deckfläche, Mantel, Netz, gerade/schief) | 1, 3, 4 | 1a, 1d, 4c | G1, G3a, G5c
       K2 Höhe, Mantellinie, Körperdiagonale; Volumen, Mantel, Oberfläche berechnen             | 1–5     | 1b–1e, 2a–2e, 3a–3e, 4a–4d, 5a–5f | G2–G7
       K3 Ähnlichkeit im Raum                                                                    | nicht in diesem Leitprogramm
     K3 fehlt bewusst: Die Themenseite 4.2a behandelt die Ähnlichkeit nicht (sie steht auf 4.2b, Pyramide und Kegel).
     Ebenfalls nicht hier: Pyramide, Kegel, Stümpfe (4.2b), Kugel (4.2c), Öffnungswinkel (gehört zum Kegel).

     Abgrenzung:
       Flächen von Dreieck, Trapez und Kreis, Pythagoras, Sinus im rechtwinkligen Dreieck sind Vorwissen (GF 5.2a–c,
       GF 5.4): Vortest mit Verweis, je ein Satz, keine neue Herleitung, keine der dortigen festen Aufgaben.
       Schrägbild lesen, Raumdiagonale des Quaders, Winkel im Raum sind Vorwissen aus SP 4.1 (Leitprogramm
       raumgeometrie-grundlagen.html): Vortest 0e mit Verweis. Die Raumdiagonale kommt hier nur als Anwendung vor
       (3e, 5b), ohne Herleitung.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | g5-2c-kreis-flaeche-umfang (Themenseite GF 5.2c) | — | — | — | 10
       1 | Prisma beschreiben, Netz, M = U·h, O = 2G + M | s4-2a-lp-prisma, -kontrolle-prisma | Prisma mit Netz, 6 Aufgaben | gleichseitiges Dreieck a = 6, h = 10 (Themenseite Beispiel 2); Quader 4 × 3 × 2 (Themenseite «Prisma, Quader, Würfel») | Mantel statt Oberfläche; offene Körper | 40
       2 | V = G·h aus Schichten, liegendes Prisma, Einheiten und Liter | s4-2a-lp-volumen, -kontrolle-volumen | Schichten, 6 Aufgaben | Quader 4 × 3 × 2; Dach 6 / 1.5 / 10 (Themenseite A6); 112 000 cm³ = 112 L (Themenseite A4) | ½ beim Dreieck; Faktor 100 statt 1000 | 40
       3 | Zylinder: V, abgerollter Mantel, O, offene Gefässe, d statt r | s4-2a-lp-zylinder, -kontrolle-zylinder | Zylinder rollt ab, 6 Aufgaben | r = 3, h = 8 (Themenseite «Der gerade Kreiszylinder»); d = 80 (Themenseite A5) | d statt r; Deckel | 45
       4 | gerade/schief, Cavalieri, h aus s und v oder Winkel | s4-2a-lp-schief, -kontrolle-schief | schiefer Stapel, 5 Aufgaben | Münzstapel r = 2, h = 6, v = 2.5 (Themenseite Einstieg; nur im Clip, nur das Volumen) | G·s; h = s − v | 35
       5 | Formeln umstellen, positive Wurzel, zusammengesetzte Körper | s4-2a-lp-rueckwaerts, -kontrolle-rueckwaerts, s4-2a-ti30x-expr-eval (Themenseite) | Rückwärts mit Eingabefeld, 5 Aufgaben | V = 500, h = 10 (Themenseite Beispiel 1); Würfel O = 96; Halle (A6); Bohrung (Themenseite «Formeln umstellen und zusammensetzen»); zwei Körper aufeinander (Festhalten, 5f) | Wurzel vergessen; Oberflächen addieren | 50
       Gesamttest | 35
     Zeiten: 10 + 40 + 40 + 45 + 35 + 50 + 35 = 255 min (gut 5½ Lektionen à 45 min). Clips: 10 eigene + 2 bestehende.
     Punkte: Vortest 10, Kapitel 12 · 12 · 13 · 11 · 17, Gesamttest 24.
     Die Clips rechnen Körper der Themenseite vor (A3a, A3c–e, A4, A5, A6); «Mehr dazu» verweist darum zum Üben nur
     auf A1, A2 und A7.
     Runden, eine Regel für Seite, Clips und Gesamttest: Was nicht aufgeht, auf zwei Dezimalen (Endnullen bleiben
     stehen: 150.80); was aufgeht, genau (0.216 m³). Beispiele ohne Zahlengleichheit: kein Dreieck 6-8-10 oder
     5-12-13 als Grundfläche (U = G), kein Zylinder mit r = 2 neben Mantel und Volumen (M = V).

     Kern: M = U·h, O = 2G + M, V = G·h (auch liegend und schief), Zylinderformeln, Einheiten, Umstellen.
     Vertiefung: 3d (A4-Blatt), 5d (Oberfläche mit Bohrung). Bewusst weggelassen: Dichte und Masse (die Themenseite
     verlangt sie nicht); Extremalaufgabe «optimale Dose» (Themenseite A7: Vertiefung dort, braucht Funktionen);
     Mantel schiefer Körper; eigene Aussagen zur Bedienung des TI-30X (nur der bestehende Clip der Themenseite).

     Konventionen wie auf der Themenseite: V = G·h, M = U·h, O = 2G + M, Zylinder V = πr²h, M = 2πrh,
     O = 2πr(r + h); Quader a, b, c; Dezimalpunkt; π-Taste, Runden erst am Schluss.
     Bewusst anders als auf der Themenseite (Widersprüche, gemeldet im Baubericht):
       Liter: Die Themenseite schreibt «l», «L» und «Liter» gemischt; hier immer \\text{L} (STYLEGUIDE §2.3).
       «Seitenlinie» (Themenseite, Münzstapel) heisst hier Seitenkante (Prisma) und Mantellinie (Zylinder), wie im RLP.
     Farben: Grundfläche/Deckfläche blau, Mantel/Umfang/Seitenkante orange, Höhe grün, Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten →
     ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/prismen-zylinder/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Prismen und Zylinder</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 255 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.2a</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Prisma, Netz, Mantel</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Volumen</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Kreiszylinder</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Schiefe Körper</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Rückwärts, zusammensetzen</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1 bis 4 stellst du Regler und Schalter, bis die Leiste ✓ zeigt. In Kapitel 5 rechnest du auf Papier und tippst das Ergebnis ein.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.2 (Geometrie: Stereometrie):</p>
        <ul>
          <li><b>K1</b> geometrische Sachverhalte von elementaren Objekten (Prisma, Pyramide, Pyramidenstumpf, Kreiszylinder, Kreiskegel, Kreiskegelstumpf, Kugel) beschreiben — hier für Prisma und Kreiszylinder: Kapitel 1, 3 und 4</li>
          <li><b>K2</b> deren Elemente (Körperdiagonale, Höhen, Öffnungswinkel, Mantellinie) und Zusammenhänge (Volumen, Oberfläche) berechnen — hier für Prisma und Kreiszylinder: Kapitel 1 bis 5</li>
          <li><b>K3</b> die Ähnlichkeit für Berechnungen im Raum nutzen — nicht in diesem Leitprogramm (Themenseite <a href="../schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html">4.2b</a>)</li>
        </ul>
        <p class="rlp-quelle">Der Taschenrechner ist in allen Kapiteln erlaubt. Gerechnet wird mit der π-Taste, gerundet erst am Schluss: was nicht aufgeht, auf zwei Dezimalen; was aufgeht, gibst du genau an.</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Flächen von Dreieck, Trapez und Kreis, Pythagoras, Sinus im rechtwinkligen Dreieck, Raumdiagonale des Quaders. Nicht hier: Pyramide, Kegel und Stümpfe (4.2b), Kugel (4.2c).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Prismen und Zylinder · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 40 · K3 45 · K4 35 · K5 50 · Gesamttest 35 = 255 min
assert 10 + 40 + 40 + 45 + 35 + 50 + 35 == 255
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
