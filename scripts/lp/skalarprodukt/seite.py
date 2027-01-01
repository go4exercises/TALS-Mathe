"""Baut leitprogramme/skalarprodukt.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/skalarprodukt/seite.py

Liest Kopf (inkl. <style>) und Grundskript (Thema, Clip-Karten, Tests, Fortschritt) aus der
bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf gibt es die Seite noch nicht — dann kommen Kopf, Grundskript und Fuss aus
leitprogramme/funktionen-transformationen.html (Schwerpunktfach, Violett), mit eigenem Titel,
eigenen localStorage-Schlüsseln (HOWTO-leitprogramme §5) und einem SEO-Block, der nur
«noindex, nofollow» trägt. Danach ist die eigene Seite die Quelle, damit der SEO-Block von
scripts/build-seo.py erhalten bleibt.
Die Laufzeiten der Clipkarten kommen aus den Drehbüchern (Summe der Szenendauern, ohne
Nachlauf) — nach einer Vertonung genügt ein neuer Lauf.
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und
python3 scripts/build-seo.py (macht der Hauptagent beim Eintragen). Siehe README.md.
"""
import json
import os
import re
import sys

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/skalarprodukt.html'
NAME = 'Skalarprodukt'
CSS_MARKE = '\n/* ════════ Skalarprodukt'
JS_MARKE = '<script>\n/* Leitprogramm Skalarprodukt — Simulationen'
SEO_LEER = ('<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
            '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->')

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/funktionen-transformationen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = alt[:a] + SEO_LEER + alt[b:]
    alt, n_ = re.subn(r'<title>.*?</title>', '<title>Leitprogramm ' + NAME + '</title>', alt, count=1)
    assert n_ == 1
    assert 'lp-funktionentransformationen-' in alt
    alt = alt.replace('lp-funktionentransformationen-', 'lp-skalarprodukt-')
    assert '\n/* ════════ Funktionen: Graphen und Transformationen' in alt
    alt = alt.replace('\n/* ════════ Funktionen: Graphen und Transformationen', CSS_MARKE)
    assert '<script>\n/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen' in alt
    alt = alt.replace('<script>\n/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen', JS_MARKE)
    alt = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
                 lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
                 alt, count=1, flags=re.S)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(CSS_MARKE)]
i = alt.index('<script>\n  window.MathJax')
basis = alt[i:alt.index(JS_MARKE)]
# Die Live-Formeln färben mit \class{tx-blau}{…} (Farbe aus dem Stylesheet, damit sie dem hellen und dem dunklen
# Thema folgt). \class gehört zum MathJax-Paket «html»; es wird hier ausdrücklich geladen (vendor/mathjax/input/tex/
# extensions/html.js), weil das automatische Nachladen es nicht kennt.
MJ_ALT = "    tex: { inlineMath: [['\\\\(','\\\\)']], displayMath: [['\\\\[','\\\\]']] },"
MJ_NEU = "    loader: { load: ['[tex]/html'] },\n    tex: { packages: {'[+]': ['html']}, inlineMath: [['\\\\(','\\\\)']], displayMath: [['\\\\[','\\\\]']] },"
if "packages: {'[+]': ['html']}" not in basis:
    assert MJ_ALT in basis, 'MathJax-Konfiguration nicht gefunden'
    basis = basis.replace(MJ_ALT, MJ_NEU)
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]

CSS = CSS_MARKE + ''' (27.12.2026) — Kapitelmuster wie Funktionen: Graphen und Transformationen ════════
   Grundgerüst (Leiste, Übungen, Minibilder, Festhalten, PDF-Weg) wie dort. Eigen sind die Vektorpfeile mit
   ziehbaren Spitzen, der Schatten, die Figuren mit ziehbaren Ecken und das drehbare Raumbild. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:440px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
.leiste .ls-ok{color:var(--gruen);font-weight:700;font-size:1.1rem;min-width:1em}
.leiste .ls-aufl{display:block;margin-top:4px;color:var(--tinte-2)}
.leiste .ls-weiter,.leiste .ls-neu{font-family:var(--sans);font-size:.8rem;cursor:pointer;border-radius:999px;padding:4px 12px;
  border:1px solid var(--linie);background:var(--karte);color:var(--tinte-2)}
.leiste.geloest{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.leiste.geloest .ls-weiter{border-color:var(--gruen-rand);color:var(--tinte);font-weight:700}
.leiste.fertig{background:var(--gruen-hell);border-color:var(--gruen-rand)}
.kap-clip{max-width:640px}
.kompetenzen ul{margin:10px 0 0;padding-left:1.25em;font-family:var(--sans);font-size:.92rem}
.kompetenzen li{margin:5px 0}
.kompetenzen .rlp-quelle{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2);margin:8px 0 0}
.kompetenzen .ohm{font-size:.72rem;padding:1px 7px;border-radius:999px;background:var(--orange-hell);border:1px solid var(--orange-rand)}
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:11px;fill:var(--tinte)}
.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe{line-height:2.3}
.sl-grp.akz-grau{--akz:var(--tinte-2)}
/* Farben im ganzen Leitprogramm, gleich wie in den Clips (farbe 1/2/3/4/5):
   blau = der erste Vektor (a, Weg s) · orange = der zweite Vektor (b, Kraft F) ·
   grün = Schatten in Richtung von a, Skalarprodukt positiv, spitzer Winkel ·
   rot = Schatten gegen a, Skalarprodukt negativ, stumpfer Winkel ·
   Tinte = Figur, Punkte, Lot, rechter Winkel (Skalarprodukt null). */
.vek line{stroke-width:2.8;stroke-linecap:round;fill:none}
.vek.va line{stroke:var(--blau)} .vek.va .kopf{fill:var(--blau)}
.vek.vb line{stroke:var(--orange)} .vek.vb .kopf{fill:var(--orange)}
.vek.vs line{stroke:var(--gruen)} .vek.vs .kopf{fill:var(--gruen)}
.vek.vt line{stroke:var(--tinte-2)} .vek.vt .kopf{fill:var(--tinte-2)}
.vek.geist line{stroke-dasharray:5 4;stroke-width:1.8;opacity:.8} .vek.geist .kopf{opacity:.8}
svg.mini .vek line{stroke-width:2.2}
.vname text{font-family:var(--serif);font-style:italic;font-size:14px;font-weight:700;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
.vname path{fill:none;stroke-width:1.2;stroke-linecap:round;stroke-linejoin:round}
.vname path.hof{stroke:var(--karte);stroke-width:4.5}
.vname.va text{fill:var(--blau)} .vname.va path:not(.hof){stroke:var(--blau)}
.vname.vb text{fill:var(--orange)} .vname.vb path:not(.hof){stroke:var(--orange)}
.schatten{stroke-width:9;stroke-linecap:round;opacity:.5;fill:none}
.schatten.pos{stroke:var(--gruen)} .schatten.neg{stroke:var(--rot)} .schatten.null{stroke:none}
.lot{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:3 3;fill:none}
.traeger{stroke:var(--tinte-2);stroke-width:1;stroke-dasharray:2 4;opacity:.7;fill:none}
.bog{stroke-width:1.5;fill-opacity:.28}
.bog.pos{fill:var(--gruen);stroke:var(--gruen)} .bog.neg{fill:var(--rot);stroke:var(--rot)}
.rw{fill:none;stroke:var(--tinte);stroke-width:1.5} .rw-punkt{fill:var(--tinte)}
.figur{fill:var(--papier-2);fill-opacity:.55;stroke:var(--tinte-2);stroke-width:1.6;stroke-linejoin:round}
/* touch-action wirkt in Chromium nicht auf <g> und <circle> im SVG, nur auf das <svg> selbst: Ohne diese Zeile
   bricht das Ziehen mit dem Finger nach einem Kästchen ab (pointercancel), und die Seite scrollt. Neben dem Bild
   bleibt die Seite scrollbar. */
#sim1 > svg,#sim2 > svg,#sim3 > svg,#sim5 > svg{touch-action:none}
.griff{cursor:grab;outline:none}
.griff .g-hof{fill:var(--lila);fill-opacity:0;stroke:none}
.griff .g-kern{stroke:var(--karte);stroke-width:1.6}
.griff.va .g-kern{fill:var(--blau)} .griff.vb .g-kern{fill:var(--orange)} .griff.ve .g-kern{fill:var(--tinte)}
.griff:hover .g-hof{fill-opacity:.12}
.griff:focus-visible .g-hof{fill-opacity:.12;stroke:var(--lila-rand);stroke-width:2}
.griff.zieht{cursor:grabbing} .griff.zieht .g-hof{fill-opacity:.2}
text.p-eck{font-weight:700;font-size:12px}
text.p-s{font-size:10.5px;font-weight:600} text.p-s.pos{fill:var(--gruen)} text.p-s.neg{fill:var(--rot)}
.p-pkt{fill:var(--tinte)}
.kante{stroke:var(--tinte-2);stroke-width:1.6;stroke-linecap:round;fill:none}
.kante.verdeckt{stroke-dasharray:4 3;stroke-width:1.1;opacity:.75}
.wagen{fill:var(--papier-2);stroke:var(--tinte-2);stroke-width:1.4}
.boden{stroke:var(--tinte-2);stroke-width:1.2} .rad{fill:var(--tinte-2)}
.sim-formel{line-height:2;font-family:var(--sans);padding:8px 8px 6px;box-sizing:border-box}
.sim-formel .nb{display:block;margin:0}
.sim-wort{display:block;font-family:var(--sans);font-size:.86rem;color:var(--tinte-2);line-height:1.4;margin-top:2px;min-height:2.8em}
.sim-wort.w-pos{color:var(--gruen)} .sim-wort.w-neg{color:var(--rot)}
mjx-container .tx-blau{fill:var(--blau)} mjx-container .tx-orange{fill:var(--orange)}
mjx-container .tx-gruen{fill:var(--gruen)} mjx-container .tx-rot{fill:var(--rot)}
.sim figcaption{margin-top:4px}
#sim4 > svg{max-width:500px}
.mini-reihe svg.mini{background:var(--karte)}
.schritte{margin:6px 0 6px;padding-left:1.3em}
.schritte li{margin:5px 0}
/* Ein Punkt direkt hinter einer Formel landet sonst allein auf der naechsten Zeile. */
.nb{white-space:nowrap}
/* Loesungsschritte der Uebungen: je Schritt ein Stueck, mit sichtbarem Abstand (sonst liest sich «= 0 2t = 4» als eine Gleichung). */
.ue-loes .nb{display:inline-block;margin:2px 26px 2px 0}
.ue-loes .nb:last-child{margin-right:0}
'''


def clipzeit(datei):
    """Laufzeit aus dem Drehbuch: Summe der Szenendauern, ohne Nachlauf."""
    p = R + 'clips/' + datei + '.json'
    if not os.path.exists(p):
        return '–:––'
    s = round(sum(sz.get('dauer', 0) for sz in json.load(open(p, encoding='utf-8'))['szenen']))
    return '%d:%02d' % (s // 60, s % 60)


def clipkarte(datei, titel, zeit=None):
    zeit = zeit or clipzeit(datei)
    return f'''<div class="clipkarte kap-clip" data-clip="clips/{datei}.html" data-titel="{titel}">
        <button class="clip-start" type="button">
          <span class="clip-play" aria-hidden="true">▶</span>
          <span class="clip-txt"><span class="clip-titel">{titel}</span></span>
          <span class="clip-zeit">{zeit}</span>
        </button>
      </div>'''


def uebung(typ, titel, bild=False):
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          {'<svg class="mini gross ue-bild" role="img" aria-label="Dreieck zur Aufgabe im Koordinatensystem"></svg>' if bild else ''}
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Zahlen</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def regler(name, var, label, mn, mx, st, val, akz):
    return (f'<div class="sl-grp akz-{akz}"><label for="{name}-{var}"><span class="var">{label}</span></label>'
            f'<input type="range" id="{name}-{var}" data-p="{var}" min="{mn}" max="{mx}" step="{st}" value="{val}">'
            f'<span class="sl-val"></span></div>')


def test(tid, titel, punkte, aufgaben, zwei=True):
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


def kapitel(n, kid, titel, komp, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 4.3 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


def mini(inhalt):
    return '\n            <div class="mini-reihe">' + inhalt + '</div>'


def V(*k):
    """Spaltenvektor in LaTeX."""
    return r'\begin{pmatrix}' + r' \\ '.join(str(x) for x in k) + r'\end{pmatrix}'


TS = '../schwerpunkt/s4-3b-skalarprodukt.html'
PRAES = '<a href="../praesentationen/vektorgeometrie.html#thema=9" target="_blank" rel="noopener">Präsentation Vektorgeometrie (neues Fenster)</a>'
ZIEH = '<figcaption>Zieh an den Punkten — oder tipp einen Punkt an und verschieb ihn mit den Pfeiltasten.</figcaption>'


def ck(name, titel):
    return ('s4-3b-lp-' + name, titel)


def pfeilsim(sid, label):
    return f'''      <figure class="sim sim-gross" id="{sid}">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="{label}"></svg>
        {ZIEH}
      </figure>'''


# ------------------------------------------------------------------ Sperrliste
# Jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Seite, Leisten, Clips, Gesamttest, Bewertungspaket,
# Themenseite), ist für die Zufallsübungen gesperrt. Die Liste wird NICHT von Hand geführt: sperre.py (im selben
# Ordner) liest die Quellen und bildet die Schlüssel in der Normalform von seite.js; sie entsteht bei jedem Lauf
# dieses Skripts neu. Weil sperre.py auch die fertige Seite liest, läuft dieses Skript die Sperrliste zweimal an:
# einmal aus dem eben gebauten Inhalt (unten), sodass schon der erste Lauf vollständig ist.
# Sichten: python3 scripts/lp/skalarprodukt/sperre.py (Schlüssel mit Herkunft).
# Gegenprobe: pruef-eigen.mjs würfelt je Typ 20 000-mal gegen eine zweite, von Hand geschriebene Aufstellung.
sys.path.insert(0, SP)
import sperre  # noqa: E402

# ------------------------------------------------------------------ Kapitel 1
sim1 = pfeilsim('sim1', 'Zwei Vektorpfeile a und b mit ziehbaren Spitzen im Koordinatensystem; darüber das Skalarprodukt aus den Komponenten')
fest1 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Skalarprodukt in Komponenten</div>
          <p>Zwei Vektoren werden so multipliziert: <b>Gleiches mit Gleichem</b>, dann addieren.</p>
          <p>\[\vec a \cdot \vec b = \begin{{pmatrix}}a_1 \\ a_2\end{{pmatrix}} \cdot \begin{{pmatrix}}b_1 \\ b_2\end{{pmatrix}} = a_1 b_1 + a_2 b_2\]</p>
          <p>Im Raum kommt das Produkt der dritten Komponenten dazu: \(a_1 b_1 + a_2 b_2 + a_3 b_3\). Beispiel:</p>
          <p>\[{V(2, -1, 3)} \cdot {V(4, 5, -2)} = 8 - 5 - 6 = -3\]</p>
          <p>Das Ergebnis ist eine <b>Zahl</b> (ein Skalar), kein Vektor — daher der Name.</p>
          <div class="tabhuelle">
            <table class="gesetze formen">
              <thead><tr><th>Rechenregel</th><th>Formel</th></tr></thead>
              <tbody>
                <tr><td>vertauschen <span class="wort">(kommutativ)</span></td><td>\(\vec a \cdot \vec b = \vec b \cdot \vec a\)</td></tr>
                <tr><td>ausmultiplizieren <span class="wort">(distributiv)</span></td><td>\(\vec a \cdot (\vec b + \vec c)\) \(= \vec a \cdot \vec b + \vec a \cdot \vec c\)</td></tr>
                <tr><td>Zahl herausziehen</td><td>\((k\,\vec a) \cdot \vec b\) \(= k \cdot (\vec a \cdot \vec b)\)</td></tr>
                <tr><td>mit sich selbst</td><td>\(\vec a \cdot \vec a = |\vec a|^2\)</td></tr>
              </tbody>
            </table>
          </div>
          <p>Alle vier folgen aus der Komponentenformel. Die letzte zum Beispiel: \(\vec a \cdot \vec a = a_1 a_1 + a_2 a_2 = a_1^2 + a_2^2\) — und das ist das Quadrat des Betrags \(|\vec a| = \sqrt{{a_1^2 + a_2^2}}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Was mit dem Skalarprodukt nicht geht</div>
          <p><b>Drei Vektoren multiplizieren.</b> «\(\vec a \cdot \vec b \cdot \vec c\)» ohne Klammern hat keinen Sinn: \(\vec a \cdot \vec b\) ist eine Zahl, und Zahl mal \(\vec c\) ist ein Vielfaches von \(\vec c\). Mit \(\vec a = {V(1, 0)}\), \(\vec b = {V(1, 1)}\), \(\vec c = {V(0, 2)}\) ist \((\vec a \cdot \vec b)\,\vec c = 1 \cdot {V(0, 2)} = {V(0, 2)}\), aber \(\vec a\,(\vec b \cdot \vec c) = 2 \cdot {V(1, 0)} = {V(2, 0)}\).</p>
          <p><b>Kürzen.</b> Aus \(\vec a \cdot \vec b = \vec a \cdot \vec c\) folgt nicht \(\vec b = \vec c\): \({V(2, 1)} \cdot {V(3, 0)} = 6\) und \({V(2, 1)} \cdot {V(1, 4)} = 6\). Durch einen Vektor lässt sich nicht teilen.</p>
          <p><b>Häufiger Fehler:</b> die Komponenten multiplizieren, aber nicht addieren. \({V('a_1 b_1', 'a_2 b_2')}\) ist ein Vektor — das Skalarprodukt ist die Summe seiner Komponenten.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, rf'Berechne ohne Rechner: (i) \({V(5, -2)} \cdot {V(3, 4)}\); (ii) \({V(-6, 1)} \cdot {V(2, 9)}\); (iii) \({V(1, -4, 2)} \cdot {V(3, 2, 5)}\).',
     r'<p>(i) \(5 \cdot 3 + (-2) \cdot 4 = 15 - 8 = 7\)</p><p>(ii) \((-6) \cdot 2 + 1 \cdot 9 = -12 + 9 = -3\)</p><p>(iii) \(1 \cdot 3 + (-4) \cdot 2 + 2 \cdot 5 = 3 - 8 + 10 = 5\)</p>', ''),
    ('1b', 2, rf'Gegeben sind \(\vec a = {V(2, -3)}\), \(\vec b = {V(4, 1)}\) und \(\vec c = {V(-1, 5)}\). Berechne \(\vec a \cdot (\vec b + \vec c)\) auf zwei Wegen: zuerst die Summe, dann das Produkt — und umgekehrt.',
     rf'<p>Weg 1: \(\vec b + \vec c = {V(3, 6)}\), also \(\vec a \cdot (\vec b + \vec c) = 2 \cdot 3 + (-3) \cdot 6\) \(= 6 - 18 = -12\).</p><p>Weg 2: \(\vec a \cdot \vec b = 8 - 3 = 5\) und \(\vec a \cdot \vec c = -2 - 15 = -17\); zusammen \(5 + (-17) = -12\). Beide Wege stimmen überein (Distributivgesetz).</p>', ''),
    ('1c', 3, rf'Lena schreibt für \(\vec a = {V(1, 3)}\), \(\vec b = {V(5, 2)}\), \(\vec c = {V(-1, 4)}\) den Ausdruck «\(\vec a \cdot \vec b \cdot \vec c\)» hin. (i) Berechne \((\vec a \cdot \vec b)\,\vec c\). (ii) Berechne \(\vec a\,(\vec b \cdot \vec c)\). (iii) Was zeigt der Vergleich?',
     rf'<p>(i) \(\vec a \cdot \vec b = 5 + 6 = 11\), also \((\vec a \cdot \vec b)\,\vec c = 11 \cdot {V(-1, 4)} = {V(-11, 44)}\).</p><p>(ii) \(\vec b \cdot \vec c = -5 + 8 = 3\), also \(\vec a\,(\vec b \cdot \vec c) = 3 \cdot {V(1, 3)} = {V(3, 9)}\).</p><p>(iii) Je nach Klammer entsteht ein anderer Vektor. Ohne Klammern ist der Ausdruck nicht festgelegt — ein «Skalarprodukt von drei Vektoren» gibt es nicht.</p>', ''),
    ('1d', 2, rf'Es ist \(\vec a = {V(3, 1)}\) und \(\vec b = {V(2, 2)}\). Gib einen Vektor \(\vec c \neq \vec b\) an, für den \(\vec a \cdot \vec c = \vec a \cdot \vec b\) gilt. Was folgt daraus für das «Kürzen» von \(\vec a\)?',
     rf'<p>\(\vec a \cdot \vec b = 6 + 2 = 8\). Gesucht ist \(\vec c\) mit \(3c_1 + c_2 = 8\), zum Beispiel \(\vec c = {V(1, 5)}\) oder \(\vec c = {V(3, -1)}\).</p><p>Aus \(\vec a \cdot \vec b = \vec a \cdot \vec c\) folgt also nicht \(\vec b = \vec c\): Einen Vektor darf man aus einem Skalarprodukt nicht kürzen.</p>', ''),
    ('1e', 2, rf'Für welche Zahl \(t\) ist \({V('t', 3)} \cdot {V(4, -2)} = 10\)?',
     r'<p>\(4t + 3 \cdot (-2) = 10\) gibt \(4t - 6 = 10\), also \(t = 4\). Probe: \(4 \cdot 4 - 6 = 10\).</p>', ''),
])
k1 = kapitel(1, 'komponenten', 'Zwei Vektoren, eine Zahl', 'K1', 40,
             r'Du berechnest das Skalarprodukt zweier Vektoren aus ihren Komponenten — in der Ebene und im Raum —, rechnest mit seinen Regeln und begründest, warum das Ergebnis eine Zahl ist und kein Vektor.',
             ck('komponenten', 'Skalarprodukt sehen: zwei Vektoren, eine Zahl'),
             sim1, ck('kontrolle-komponenten', 'Skalarprodukt sehen: Kontrollfragen zur Komponentenformel'),
             fest1, [uebung('sp2', 'Skalarprodukt in der Ebene'), uebung('sp3', 'Skalarprodukt im Raum'), uebung('regel', 'Mit den Rechenregeln rechnen')],
             auf1, f'<a href="{TS}#definition">Themenseite 4.3b, Definition</a> und <a href="{TS}#typen">Rechenregeln</a>; {PRAES}')

# ------------------------------------------------------------------ Kapitel 2
sim2 = pfeilsim('sim2', 'Zwei Vektorpfeile a und b mit ziehbaren Spitzen; der Schatten von b auf a ist grün oder rot hervorgehoben, dazu der Zwischenwinkel und beide Formeln für das Skalarprodukt')
fest2 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Geometrische Form</div>
          <p>\[\vec a \cdot \vec b = |\vec a| \cdot |\vec b| \cdot \cos\varphi\]</p>
          <p>\(\varphi\) ist der <b>Zwischenwinkel</b>: Beide Pfeile beginnen im selben Punkt, und es gilt \(0^\circ \le \varphi \le 180^\circ\). Der Faktor \(|\vec b| \cdot \cos\varphi\) ist die Länge des <b>Schattens</b> von \(\vec b\) auf \(\vec a\) — mit Minuszeichen, wenn der Schatten gegen \(\vec a\) zeigt. Das Skalarprodukt ist also Länge von \(\vec a\) mal Schatten von \(\vec b\).</p>
          <div class="tabhuelle">
            <table class="gesetze formen">
              <thead><tr><th>Zwischenwinkel</th><th>Skalarprodukt</th><th>Schatten</th></tr></thead>
              <tbody>
                <tr><td>\(0^\circ \le \varphi \lt 90^\circ\): spitz; bei \(0^\circ\) gleich gerichtet</td><td>positiv</td><td class="wort">zeigt wie \(\vec a\)</td></tr>
                <tr><td>\(\varphi = 90^\circ\): recht</td><td>null</td><td class="wort">verschwindet</td></tr>
                <tr><td>\(90^\circ \lt \varphi \le 180^\circ\): stumpf; bei \(180^\circ\) entgegengesetzt</td><td>negativ</td><td class="wort">zeigt gegen \(\vec a\)</td></tr>
              </tbody>
            </table>
          </div>
          <p>Die Tabelle gilt für zwei Vektoren, von denen keiner der Nullvektor ist.</p>
          <p><b>Senkrecht (orthogonal):</b> Sind \(\vec a\) und \(\vec b\) beide nicht der Nullvektor, so gilt: \(\vec a \cdot \vec b = 0\) genau dann, wenn \(\vec a\) senkrecht auf \(\vec b\) steht.</p>
        </div>
        <div class="merk">
          <div class="titel">Warum beide Formeln dieselbe Zahl geben</div>
          <p>\(\vec a\) und \(\vec b\) spannen ein Dreieck auf. Seine dritte Seite ist der Verbindungsvektor der beiden Spitzen, \(\vec c = \vec a - \vec b\). Für ihre Länge gibt es zwei Rechnungen:</p>
          <ol class="schritte">
            <li><b>Cosinussatz</b> (der Winkel \(\varphi\) liegt der Seite \(\vec c\) gegenüber): \(|\vec c|^2 = |\vec a|^2 + |\vec b|^2 - 2 \cdot |\vec a| \cdot |\vec b| \cdot \cos\varphi\)</li>
            <li><b>Komponenten</b>, mit der binomischen Formel: \(|\vec c|^2 = (a_1 - b_1)^2 + (a_2 - b_2)^2\) \(= a_1^2 - 2 a_1 b_1 + b_1^2 + a_2^2 - 2 a_2 b_2 + b_2^2\) \(= a_1^2 + a_2^2 + b_1^2 + b_2^2 - 2\,(a_1 b_1 + a_2 b_2)\). Die ersten vier Summanden sind \(|\vec a|^2 + |\vec b|^2\).</li>
            <li><b>Vergleich:</b> Beide Zeilen beginnen mit \(|\vec a|^2 + |\vec b|^2\). Also muss auch der Rest gleich sein: \(|\vec a| \cdot |\vec b| \cdot \cos\varphi = a_1 b_1 + a_2 b_2\).</li>
          </ol>
          <p>Zahlenprobe mit \(\vec a = {V(5, 0)}\), \(\vec b = {V(3, 4)}\): \(\vec c = {V(2, -4)}\), also \(|\vec c|^2 = 4 + 16 = 20\). Cosinussatz mit \(\cos\varphi = \frac{{3}}{{5}}\) (Schatten \(3\), \(|\vec b| = 5\)): \(25 + 25 - 2 \cdot 5 \cdot 5 \cdot \frac{{3}}{{5}} = 20\). Komponenten: \(25 + 25 - 2 \cdot 15 = 20\). Im Raum läuft die Rechnung gleich, mit einem dritten Summanden. Liegen \(\vec a\) und \(\vec b\) auf einer Geraden, gibt es kein Dreieck; die Formel stimmt trotzdem, mit \(\cos 0^\circ = 1\) und \(\cos 180^\circ = -1\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Das Skalarprodukt ist null, also ist einer der Vektoren der Nullvektor.» Falsch: \({V(2, 4)} \cdot {V(-2, 1)} = -4 + 4 = 0\), und keiner der beiden ist der Nullvektor — sie stehen senkrecht.</p>
          <p>Umgekehrt gilt: Mit dem Nullvektor ist jedes Skalarprodukt null, aber einen Winkel gibt es nicht — der Nullvektor hat keine Richtung. Darum steht in der Regel «beide nicht der Nullvektor».</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Es ist \(|\vec a| = 6\) und \(|\vec b| = 5\). Berechne \(\vec a \cdot \vec b\) für den Zwischenwinkel (i) \(60^\circ\), (ii) \(90^\circ\), (iii) \(150^\circ\). (i) und (ii) ohne Rechner.',
     r'<p>(i) \(6 \cdot 5 \cdot \cos 60^\circ = 30 \cdot 0.5 = 15\)</p><p>(ii) \(6 \cdot 5 \cdot \cos 90^\circ = 0\)</p><p>(iii) \(6 \cdot 5 \cdot \cos 150^\circ \approx -25.98\) — negativ, weil der Winkel stumpf ist.</p>', ''),
    ('2b', 3, rf'Spitz, recht oder stumpf? Entscheide, ohne den Winkel zu berechnen. (i) \({V(5, 2)}\) und \({V(-2, 6)}\); (ii) \({V(3, -6)}\) und \({V(4, 2)}\); (iii) \({V(1, -3, 2)}\) und \({V(-2, 1, 1)}\).',
     r'<p>(i) \(-10 + 12 = 2 \gt 0\): spitz.</p><p>(ii) \(12 - 12 = 0\): rechter Winkel.</p><p>(iii) \(-2 - 3 + 2 = -3 \lt 0\): stumpf.</p>', ''),
    ('2c', 2, rf'Bestimme \(t\) so, dass die Vektoren senkrecht stehen: (i) \({V('t', 4)}\) und \({V(6, -9)}\); (ii) \({V(2, 't', -1)}\) und \({V(3, 2, 4)}\); (iii) \({V(2, 't', -4)}\) und \({V('t', 3, 5)}\) — hier steht \(t\) in beiden Vektoren.',
     r'<p>(i) \(6t - 36 = 0\), also \(t = 6\).</p><p>(ii) \(6 + 2t - 4 = 0\), also \(t = -1\).</p><p>(iii) \(2t + 3t - 20 = 0\): Beide Glieder mit \(t\) zählen, \(5t = 20\), also \(t = 4\). Probe: \(8 + 12 - 20 = 0\).</p>', ''),
    ('2d', 2, rf'Prüf an \(\vec a = {V(4, 0)}\) und \(\vec b = {V(3, -3)}\), dass beide Formeln dieselbe Zahl liefern. Den Winkel liest du aus einer Skizze ab.',
     r'<p>Komponenten: \(4 \cdot 3 + 0 \cdot (-3) = 12\).</p><p>Geometrisch: \(\vec a\) zeigt nach rechts, \(\vec b\) schräg nach rechts unten, gleich weit nach rechts wie nach unten, also \(\varphi = 45^\circ\). \(|\vec a| = 4\), \(|\vec b| = \sqrt{18}\): \(4 \cdot \sqrt{18} \cdot \cos 45^\circ = 12\). Der Schatten von \(\vec b\) auf \(\vec a\) ist \(3\) lang, und \(4 \cdot 3 = 12\).</p>',
     mini('<svg class="mini gross" data-fenster="-1.5,5.5,-4.5,2.5" data-pfeile="0,0,4,0,va;0,0,3,-3,vb" data-lot="3,-3,3,0" aria-label="Die Vektoren a nach rechts und b schräg nach rechts unten, mit dem Lot von der Spitze von b auf a"></svg>')),
    ('2e', 2, r'Tim behauptet: «Wenn \(\vec a \cdot \vec b = 0\) ist, stehen \(\vec a\) und \(\vec b\) senkrecht aufeinander.» Wann stimmt das, wann nicht? Begründe.',
     r'<p>Es stimmt, wenn beide Vektoren nicht der Nullvektor sind: Dann ist \(|\vec a| \cdot |\vec b| \neq 0\), also muss \(\cos\varphi = 0\) sein, und das heisst \(\varphi = 90^\circ\).</p><p>Ist einer der beiden der Nullvektor, ist das Skalarprodukt auch null — aber der Nullvektor hat keine Richtung, es gibt keinen Zwischenwinkel.</p>', ''),
])
k2 = kapitel(2, 'schatten', 'Länge mal Schatten: die zweite Formel', 'K1', 45,
             r'Du deutest das Skalarprodukt geometrisch als Länge mal Schatten, begründest, warum beide Formeln dieselbe Zahl liefern, liest am Vorzeichen ab, ob der Winkel spitz, recht oder stumpf ist, und prüfst, ob zwei Vektoren senkrecht stehen.',
             ck('schatten', 'Skalarprodukt sehen: Länge mal Schatten'),
             sim2, ck('kontrolle-schatten', 'Skalarprodukt sehen: Kontrollfragen zu Schatten und Vorzeichen'),
             fest2, [uebung('geo', 'Aus Beträgen und Winkel — ohne Rechner'), uebung('lage', 'Spitz, recht oder stumpf?'), uebung('senkrecht', 'Senkrecht stellen')],
             auf2, f'<a href="{TS}#definition">Themenseite 4.3b, Definition</a>, <a href="{TS}#darstellungen">Vorzeichen und Orthogonalität</a> mit dem <a href="{TS}#anim-winkel-labor">Winkel-Labor</a>')

# ------------------------------------------------------------------ Kapitel 3
sim3 = pfeilsim('sim3', 'Zwei Vektorpfeile a und b mit ziehbaren Spitzen; darüber Skalarprodukt, Beträge, der Cosinus und der Zwischenwinkel')
fest3 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Winkelformel</div>
          <p>Beide Formeln für \(\vec a \cdot \vec b\) gleichsetzen und nach \(\cos\varphi\) auflösen — das geht, wenn keiner der Vektoren der Nullvektor ist:</p>
          <p>\[\cos\varphi = \frac{{\vec a \cdot \vec b}}{{|\vec a| \cdot |\vec b|}}\]</p>
          <ol class="schritte">
            <li><b>Skalarprodukt</b> aus den Komponenten.</li>
            <li><b>Beträge</b>: \(|\vec a| = \sqrt{{\vec a \cdot \vec a}}\), ebenso \(|\vec b|\).</li>
            <li><b>Teilen</b>, dann die Umkehrung des Cosinus: auf dem Rechner \(\cos^{{-1}}\) im Modus DEG.</li>
          </ol>
          <p>Beispiel \(\vec a = {V(5, 1)}\), \(\vec b = {V(2, 4)}\): \(\vec a \cdot \vec b = 14\), \(|\vec a| = \sqrt{{26}}\), \(|\vec b| = \sqrt{{20}}\), also \(\cos\varphi = \dfrac{{14}}{{\sqrt{{26}} \cdot \sqrt{{20}}}} \approx 0.6139\) und \(\varphi \approx 52.13^\circ\).</p>
          <p><b>Eindeutig:</b> Zu jedem Wert zwischen \(-1\) und \(1\) liefert \(\cos^{{-1}}\) genau einen Winkel zwischen \(0^\circ\) und \(180^\circ\) — genau der Bereich des Zwischenwinkels. Ein negativer Cosinus gibt von selbst einen stumpfen Winkel: Für \({V(3, -1)}\) und \({V(-2, 4)}\) ist \(\cos\varphi = \dfrac{{-10}}{{\sqrt{{10}} \cdot \sqrt{{20}}}} \approx -0.7071\), also \(\varphi = 135^\circ\).</p>
          <p><b>Im Raum</b> gilt dieselbe Formel: Für \({V(2, 2, 1)}\) und \({V(4, 0, 3)}\) ist \(\cos\varphi = \dfrac{{11}}{{3 \cdot 5}} \approx 0.7333\), also \(\varphi \approx 42.83^\circ\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p><b>Den Cosinus vorrunden.</b> Mit \(\cos\varphi \approx 0.61\) statt \(0.6139\ldots\) kommt \(52.41^\circ\) heraus statt \(52.13^\circ\). Lass den Quotienten im Rechner stehen und runde erst den Winkel — mit «\(\approx\)».</p>
          <p><b>Ein Cosinus grösser als \(1\).</b> Dann meldet der Rechner bei \(\cos^{{-1}}\) einen Fehler. Meist ist der Nenner zu klein: Es fehlt ein Betrag (\(\frac{{14}}{{\sqrt{{26}}}} \approx 2.75\)), oder die Beträge wurden addiert statt multipliziert (\(\frac{{14}}{{\sqrt{{26}} + \sqrt{{20}}}} \approx 1.46\)).</p>
          <p><b>Die Wurzeln vergessen.</b> Wer im Nenner \(\vec a \cdot \vec a\) und \(\vec b \cdot \vec b\) statt der Beträge einsetzt, bekommt keine Fehlermeldung, sondern einen falschen Winkel nahe \(90^\circ\): \(\frac{{14}}{{26 \cdot 20}} \approx 0.0269\) gibt \(88.46^\circ\) statt \(52.13^\circ\). Im Nenner stehen die Beträge, also die Wurzeln.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, rf'Berechne den Zwischenwinkel auf zwei Dezimalen: (i) \({V(7, 1)}\) und \({V(2, 3)}\); (ii) \({V(2, -5)}\) und \({V(-4, 3)}\).',
     r'<p>(i) \(\vec a \cdot \vec b = 14 + 3 = 17\); \(|\vec a| = \sqrt{50}\), \(|\vec b| = \sqrt{13}\); \(\cos\varphi = \dfrac{17}{\sqrt{50} \cdot \sqrt{13}} \approx 0.6668\), \(\varphi \approx 48.18^\circ\).</p><p>(ii) \(\vec a \cdot \vec b = -8 - 15 = -23\); \(|\vec a| = \sqrt{29}\), \(|\vec b| = 5\); \(\cos\varphi = \dfrac{-23}{\sqrt{29} \cdot 5} \approx -0.8542\), \(\varphi \approx 148.67^\circ\) — stumpf, wie das negative Skalarprodukt ankündigt.</p>', ''),
    ('3b', 3, rf'Berechne den Zwischenwinkel von \(\vec a = {V(1, 2, -2)}\) und \(\vec b = {V(6, 3, 2)}\).',
     r'<p>\(\vec a \cdot \vec b = 6 + 6 - 4 = 8\); \(|\vec a| = \sqrt{1 + 4 + 4} = 3\), \(|\vec b| = \sqrt{36 + 9 + 4} = 7\).</p><p>\(\cos\varphi = \dfrac{8}{3 \cdot 7} = \dfrac{8}{21} \approx 0.3810\), \(\varphi \approx 67.61^\circ\).</p>', ''),
    ('3c', 2, rf'Ohne Rechner: Welchen Winkel schliessen \({V(1, 0, 1)}\) und \({V(0, 1, 1)}\) ein?',
     r'<p>\(\vec a \cdot \vec b = 0 + 0 + 1 = 1\); \(|\vec a| = |\vec b| = \sqrt{2}\), also \(\cos\varphi = \dfrac{1}{\sqrt{2} \cdot \sqrt{2}} = \dfrac{1}{2}\) und \(\varphi = 60^\circ\).</p>', ''),
    ('3d', 2, rf'Sara will den Winkel zwischen \({V(2, 1)}\) und \({V(3, 1)}\) berechnen und tippt \(\cos^{{-1}}\!\left(\dfrac{{7}}{{\sqrt{{5}}}}\right)\) ein. Der Rechner meldet einen Fehler. Warum — und was ist richtig?',
     r'<p>\(\dfrac{7}{\sqrt{5}} \approx 3.13\) ist grösser als \(1\); einen solchen Cosinus gibt es nicht. Sara hat nur durch \(|\vec a| = \sqrt{5}\) geteilt, der Betrag \(|\vec b| = \sqrt{10}\) fehlt.</p><p>Richtig: \(\cos\varphi = \dfrac{7}{\sqrt{5} \cdot \sqrt{10}} \approx 0.9899\), \(\varphi \approx 8.13^\circ\).</p>', ''),
    ('3e', 2, r'Zwei Vektoren \(\vec a\) und \(\vec b\) schliessen \(70^\circ\) ein. Welchen Winkel schliessen ein: (i) \(\vec a\) und \(3\,\vec b\); (ii) \(\vec a\) und \(-\vec b\)? Begründe mit der Winkelformel.',
     r'<p>(i) \(70^\circ\): Zähler und Nenner werden beide dreimal so gross, \(\cos\varphi\) bleibt gleich.</p><p>(ii) \(110^\circ\): Der Zähler wechselt das Vorzeichen, der Nenner bleibt. Aus \(\cos\varphi\) wird \(-\cos\varphi\), und das ist der Cosinus von \(180^\circ - 70^\circ\).</p>', ''),
])
k3 = kapitel(3, 'winkel', 'Der Winkel zwischen zwei Vektoren', 'K2 · K1', 40,
             r'Du berechnest den Zwischenwinkel zweier Vektoren in der Ebene und im Raum mit der Winkelformel, rundest erst am Schluss und begründest, warum das Ergebnis eindeutig zwischen \(0^\circ\) und \(180^\circ\) liegt.',
             ck('winkel', 'Skalarprodukt sehen: der Winkel zwischen zwei Vektoren'),
             sim3, ck('kontrolle-winkel', 'Skalarprodukt sehen: Kontrollfragen zur Winkelformel'),
             fest3, [uebung('winkel2', 'Winkel in der Ebene'), uebung('winkel3', 'Winkel im Raum'), uebung('ausbetrag', 'Winkel aus Skalarprodukt und Beträgen')],
             auf3, f'<a href="{TS}#definition">Themenseite 4.3b, Winkelformel</a>. Die Umkehrung des Cosinus: Leitprogramm <a href="trigonometrische-berechnungen.html#k2">Trigonometrische Berechnungen, Kapitel 2</a>')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 180" role="img" aria-label="Vektor a waagrecht, Vektor b unter dem Winkel phi dazu; der Schatten von b auf a ist hervorgehoben, das Lot gestrichelt"></svg>
        <div class="sl-row">
          {regler('s4', 'p', 'φ', 0, 180, 5, 40, 'grau')}
          {regler('s4', 'b', '|b|', 1, 6, 0.5, 4, 'orange')}
          {regler('s4', 'a', '|a|', 1, 6, 0.5, 5, 'blau')}
        </div>
      </figure>'''
fest4 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Normalprojektion — der Schatten als Vektor</div>
          <p>Der Schatten von \(\vec b\) auf \(\vec a\) bei senkrechtem Licht heisst <b>Normalprojektion</b> \(\vec b_a\). Er liegt auf der Geraden von \(\vec a\); \(\vec a\) darf dabei nicht der Nullvektor sein:</p>
          <p>\[\vec b_a = \frac{{\vec a \cdot \vec b}}{{|\vec a|^2}} \cdot \vec a \qquad\qquad |\vec b_a| = \frac{{|\vec a \cdot \vec b|}}{{|\vec a|}}\]</p>
          <p><b>Woher der Faktor kommt:</b> Der Schatten ist ein Vielfaches von \(\vec a\), also \(\vec b_a = k \cdot \vec a\). Das Lot \(\vec b - k \cdot \vec a\) steht senkrecht auf \(\vec a\). Ausmultipliziert, mit \(\vec a \cdot \vec a = |\vec a|^2\):</p>
          <p>\[\begin{{aligned}}\vec a \cdot (\vec b - k \cdot \vec a) &= 0 \\ \vec a \cdot \vec b - k \cdot |\vec a|^2 &= 0 \\ k &= \frac{{\vec a \cdot \vec b}}{{|\vec a|^2}}\end{{aligned}}\]</p>
          <p>Die Länge folgt daraus: \(|\vec b_a| = |k| \cdot |\vec a|\), und einmal \(|\vec a|\) kürzt sich weg. Es ist der Schatten aus Kapitel 2, \(|\vec b| \cdot |\cos\varphi|\).</p>
          <p>Beispiel \(\vec a = {V(2, 4)}\), \(\vec b = {V(5, 0)}\): \(\vec a \cdot \vec b = 10\), \(|\vec a|^2 = 20\), \(k = 0.5\), also \(\vec b_a = {V(1, 2)}\). Probe: Das Lot \(\vec b - \vec b_a = {V(4, -2)}\) steht senkrecht auf \(\vec a\), denn \(8 - 8 = 0\).</p>
          <p>Ist das Skalarprodukt <b>negativ</b>, ist auch \(k\) negativ: Der Schatten zeigt gegen \(\vec a\). Der Betrag \(|\vec b_a|\) ist trotzdem positiv — darum stehen im Zähler Betragsstriche. Stehen die Vektoren senkrecht, ist \(\vec b_a\) der Nullvektor.</p>
        </div>
        <div class="merk">
          <div class="titel">Arbeit: Kraft in Wegrichtung mal Weg</div>
          <p>Zieht eine Kraft \(\vec F\) schräg zum Weg \(\vec s\), zählt für die Arbeit nur ihr Schatten auf dem Weg:</p>
          <p>\[W = \vec F \cdot \vec s = |\vec F| \cdot |\vec s| \cdot \cos\varphi\]</p>
          <p>Kraft in Newton, Weg in Metern, Arbeit in Joule (\(1\,\text{{J}} = 1\,\text{{N}} \cdot 1\,\text{{m}}\)). Bei \(90^\circ\) leistet die Kraft keine Arbeit, bei einem Winkel über \(90^\circ\) ist die Arbeit negativ: Die Kraft bremst. Die Formel gilt für eine gleichbleibende Kraft auf einem geraden Weg.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p><b>Die Rollen vertauschen.</b> \(\vec b_a\) (Schatten von \(\vec b\) auf \(\vec a\)) und \(\vec a_b\) (Schatten von \(\vec a\) auf \(\vec b\)) sind verschiedene Vektoren. Im Beispiel oben ist \(\vec a_b = \dfrac{{10}}{{25}} \cdot {V(5, 0)} = {V(2, 0)}\). Im Nenner steht immer der Vektor, <b>auf den</b> projiziert wird — und mit ihm wird multipliziert.</p>
          <p><b>Durch \(|\vec a|\) statt durch \(|\vec a|^2\) teilen.</b> Für den Vektor \(\vec b_a\) steht im Nenner das Quadrat, für seinen Betrag der Betrag selbst.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, rf'Berechne die Normalprojektion \(\vec b_a\) von \(\vec b = {V(4, 8)}\) auf \(\vec a = {V(3, 1)}\) und ihren Betrag. Mach die Probe mit dem Lot.',
     rf'<p>\(\vec a \cdot \vec b = 12 + 8 = 20\), \(|\vec a|^2 = 10\), also \(\vec b_a = 2 \cdot {V(3, 1)} = {V(6, 2)}\) und \(|\vec b_a| = \sqrt{{40}} \approx 6.32\).</p><p>Probe: Lot \(\vec b - \vec b_a = {V(-2, 6)}\); \({V(3, 1)} \cdot {V(-2, 6)} = -6 + 6 = 0\).</p>', ''),
    ('4b', 2, rf'Berechne \(\vec b_a\) für \(\vec a = {V(1, -2)}\) und \(\vec b = {V(-4, 3)}\). Was sagt das Vorzeichen des Faktors über den Zwischenwinkel?',
     rf'<p>\(\vec a \cdot \vec b = -4 - 6 = -10\), \(|\vec a|^2 = 5\): \(\vec b_a = -2 \cdot {V(1, -2)} = {V(-2, 4)}\).</p><p>Der Faktor ist negativ: Der Schatten zeigt gegen \(\vec a\), der Zwischenwinkel ist stumpf.</p>', ''),
    ('4c', 3, rf'Im Raum: Berechne \(\vec b_a\) für \(\vec a = {V(2, 2, 1)}\) und \(\vec b = {V(5, 1, 6)}\), den Betrag von \(\vec b_a\) und das Lot. Prüf, dass das Lot senkrecht auf \(\vec a\) steht.',
     rf'<p>\(\vec a \cdot \vec b = 10 + 2 + 6 = 18\), \(|\vec a|^2 = 9\): \(\vec b_a = 2 \cdot {V(2, 2, 1)} = {V(4, 4, 2)}\), \(|\vec b_a| = 6\).</p><p>Lot: \(\vec b - \vec b_a = {V(1, -3, 4)}\); \({V(2, 2, 1)} \cdot {V(1, -3, 4)} = 2 - 6 + 4 = 0\).</p>', ''),
    ('4d', 3, r'Ein Rollkoffer wird \(25\,\text{m}\) weit gezogen. Die Zugkraft misst \(30\,\text{N}\), der Griff schliesst mit der Bewegungsrichtung \(50^\circ\) ein. (i) Wie gross ist die Kraft in Wegrichtung? (ii) Wie gross ist die Arbeit? (iii) Bei welchem Winkel wäre die Arbeit halb so gross wie bei \(0^\circ\)?',
     r'<p>(i) \(30\,\text{N} \cdot \cos 50^\circ \approx 19.28\,\text{N}\)</p><p>(ii) \(W = 30\,\text{N} \cdot 25\,\text{m} \cdot \cos 50^\circ \approx 482.1\,\text{J}\)</p><p>(iii) Verlangt ist \(\cos\varphi = 0.5\), also \(\varphi = 60^\circ\).</p>', ''),
    ('4e', 2, rf'Die Kraft \(\vec F = {V(12, -5)}\,\text{{N}}\) verschiebt einen Körper um \(\vec s = {V(6, 8)}\,\text{{m}}\). (i) Berechne die Arbeit. (ii) Zeig, dass die Kraft \(\vec F_2 = {V(4, -3)}\,\text{{N}}\) auf demselben Weg keine Arbeit leistet, und deute das.',
     r'<p>(i) \(W = 12 \cdot 6 + (-5) \cdot 8 = 72 - 40 = 32\,\text{J}\)</p><p>(ii) \(4 \cdot 6 + (-3) \cdot 8 = 24 - 24 = 0\): \(\vec F_2\) steht senkrecht auf dem Weg und hat keinen Anteil in Wegrichtung.</p>', ''),
])
k4 = kapitel(4, 'projektion', 'Normalprojektion und Arbeit', 'K1', 40,
             r'Du berechnest die Normalprojektion eines Vektors auf einen anderen — den Schatten als Vektor — samt Betrag, deutest das Vorzeichen des Faktors und berechnest die Arbeit einer schräg ziehenden Kraft.',
             ck('projektion', 'Skalarprodukt sehen: der Schatten als Vektor'),
             sim4, ck('kontrolle-projektion', 'Skalarprodukt sehen: Kontrollfragen zu Projektion und Arbeit'),
             fest4, [uebung('proj', 'Normalprojektion berechnen'), uebung('arbeit', 'Arbeit: Kraft mal Weg in Wegrichtung')],
             auf4, f'<a href="{TS}#typen">Themenseite 4.3b, Normalprojektion</a> und <a href="{TS}#einstieg">Einstieg mit dem Schlitten</a> (<a href="{TS}#anim-arbeit">Animation Arbeit</a>)')

# ------------------------------------------------------------------ Kapitel 5
sim5 = f'''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Dreieck oder Viereck mit ziehbaren Ecken im Koordinatensystem; an der gewählten Ecke die beiden Vektoren zu den Nachbarecken und der Winkel"></svg>
        <label class="sim-schalter"><input type="checkbox"> ersten Pfeil umdrehen (häufiger Fehler)</label>
        <div class="sl-row">
          {regler('s5', 'e', 'Ecke', 1, 4, 1, 1, 'grau')}
        </div>
        {ZIEH}
      </figure>
      <p>Im Raum geht es gleich — mit drei Komponenten. Das Bild zeigt den Winkel verzerrt; die Rechnung nicht.</p>
      <figure class="sim sim-gross" id="sim6">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 250" role="img" aria-label="Drehbarer Quader A B C D E F G H, vier breit und drei tief; von der Ecke A gehen zwei Vektorpfeile aus, dazwischen der Winkel"></svg>
        <div class="sl-row">
          {regler('s6', 'w', 'drehen', 10, 80, 5, 30, 'grau')}
          {regler('s6', 'c', 'Höhe', 1, 6, 1, 2, 'grau')}
          {regler('s6', 'p', 'Pfeile', 1, 3, 1, 1, 'grau')}
        </div>
        <figcaption>Quader \\(ABCDEFGH\\) mit \\(A\\) im Ursprung: \\(4\\) breit (\\(AB\\)), \\(3\\) tief (\\(AD\\)), Höhe einstellbar (\\(AE\\)). Läuft ein Pfeil im Bild durch eine fremde Ecke, dreh ein Stück weiter.</figcaption>
      </figure>'''
fest5 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Winkel an einer Ecke</div>
          <p>Der Winkel bei der Ecke \(A\) liegt zwischen den beiden Vektoren <b>von \(A\) weg</b> zu den Nachbarecken, also zwischen \(\vec{{AB}}\) und \(\vec{{AC}}\).</p>
          <ol class="schritte">
            <li>Beide Verbindungsvektoren aufstellen: Spitze minus Fuss.</li>
            <li>Winkelformel anwenden.</li>
          </ol>
          <p>Beispiel \(A(1 \mid 2)\), \(B(6 \mid 1)\), \(C(4 \mid 6)\): \(\vec{{AB}} = {V(5, -1)}\), \(\vec{{AC}} = {V(3, 4)}\), \(\vec{{AB}} \cdot \vec{{AC}} = 15 - 4 = 11\), also \(\cos\alpha = \dfrac{{11}}{{\sqrt{{26}} \cdot 5}} \approx 0.4315\) und \(\alpha \approx 64.44^\circ\).</p>
          <p><b>Kontrolle:</b> Ebenso gerechnet sind \(\beta \approx 56.89^\circ\) und \(\gamma \approx 58.67^\circ\) — zusammen \(180^\circ\).</p>
          <p><b>Rechter Winkel?</b> Dafür braucht es keinen Winkel: Es genügt, dass das Skalarprodukt der beiden Vektoren von der Ecke weg null ist.</p>
        </div>
        <div class="merk">
          <div class="titel">Im Raum: zwei Wege, ein Winkel</div>
          <p>Quader mit \(A(0 \mid 0 \mid 0)\), \(C(4 \mid 3 \mid 0)\), \(G(4 \mid 3 \mid 2)\). Gesucht ist der Winkel zwischen der Raumdiagonale \(AG\) und der Bodendiagonale \(AC\).</p>
          <p><b>Mit Vektoren:</b> \(\vec{{AG}} = {V(4, 3, 2)}\), \(\vec{{AC}} = {V(4, 3, 0)}\); \(\cos\varphi = \dfrac{{16 + 9 + 0}}{{\sqrt{{29}} \cdot 5}} \approx 0.9285\), \(\varphi \approx 21.80^\circ\).</p>
          <p><b>Mit dem Hilfsdreieck</b> \(ACG\) (rechter Winkel bei \(C\), wie im Leitprogramm <a href="raumgeometrie-grundlagen.html#k3">Raumgeometrie: Grundlagen, Kapitel 3</a>): \(\tan\varphi = \dfrac{{2}}{{5}}\), \(\varphi \approx 21.80^\circ\).</p>
          <p>Beide Wege treffen sich. Der Vektorweg braucht kein rechtwinkliges Dreieck: Für die Flächendiagonalen \(\vec{{AF}} = {V(4, 0, 2)}\) und \(\vec{{AH}} = {V(0, 3, 2)}\) liefert er direkt \(\cos\varphi = \dfrac{{4}}{{\sqrt{{20}} \cdot \sqrt{{13}}}} \approx 0.2481\), \(\varphi \approx 75.64^\circ\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p><b>Ein Pfeil zeigt zur Ecke hin.</b> Wer im Beispiel oben \(\vec{{BA}} = {V(-5, 1)}\) statt \(\vec{{AB}}\) nimmt, erhält \(\vec{{BA}} \cdot \vec{{AC}} = -11\), \(\cos\varphi \approx -0.4315\) und \(\varphi \approx 115.56^\circ\). Das ist der <b>Nebenwinkel</b> \(180^\circ - \alpha\), nicht der Winkel im Dreieck. Beide Vektoren beginnen in der Ecke.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 15, [
    ('5a', 4, r'Dreieck \(A(-2 \mid 1)\), \(B(2 \mid -3)\), \(C(1 \mid 6)\). Berechne alle drei Winkel und kontrollier mit der Winkelsumme.',
     rf'<p>\(\alpha\): \(\vec{{AB}} = {V(4, -4)}\), \(\vec{{AC}} = {V(3, 5)}\), Skalarprodukt \(12 - 20 = -8\); \(\cos\alpha = \dfrac{{-8}}{{\sqrt{{32}} \cdot \sqrt{{34}}}} \approx -0.2425\), \(\alpha \approx 104.04^\circ\).</p><p>\(\beta\): \(\vec{{BA}} = {V(-4, 4)}\), \(\vec{{BC}} = {V(-1, 9)}\), Skalarprodukt \(4 + 36 = 40\); \(\cos\beta = \dfrac{{40}}{{\sqrt{{32}} \cdot \sqrt{{82}}}} \approx 0.7809\), \(\beta \approx 38.66^\circ\).</p><p>\(\gamma\): \(\vec{{CA}} = {V(-3, -5)}\), \(\vec{{CB}} = {V(1, -9)}\), Skalarprodukt \(-3 + 45 = 42\); \(\cos\gamma = \dfrac{{42}}{{\sqrt{{34}} \cdot \sqrt{{82}}}} \approx 0.7954\), \(\gamma \approx 37.30^\circ\).</p><p>Summe: \(104.04^\circ + 38.66^\circ + 37.30^\circ = 180.00^\circ\).</p>',
     mini('<svg class="mini gross" data-fenster="-3.5,3.5,-4,7" data-poly="-2,1,A;2,-3,B;1,6,C" aria-label="Das Dreieck A B C im Koordinatensystem"></svg>')),
    ('5b', 3, r'Dreieck \(P(1 \mid -2)\), \(Q(5 \mid 1)\), \(R(-2 \mid 2)\). Hat es einen rechten Winkel — und wenn ja, bei welcher Ecke? Berechne dann seinen Flächeninhalt.',
     rf'<p>Bei \(P\): \(\vec{{PQ}} = {V(4, 3)}\), \(\vec{{PR}} = {V(-3, 4)}\), Skalarprodukt \(-12 + 12 = 0\) — rechter Winkel bei \(P\). (Bei \(Q\) und \(R\) ist das Skalarprodukt je \(25\).)</p><p>Die Katheten messen \(|\vec{{PQ}}| = |\vec{{PR}}| = 5\): \(A = \tfrac{{1}}{{2}} \cdot 5 \cdot 5 = 12.5\).</p>', ''),
    ('5c', 3, r'Viereck \(A(1 \mid 1)\), \(B(7 \mid 3)\), \(C(6 \mid 6)\), \(D(0 \mid 4)\). (i) Zeig, dass es ein Parallelogramm ist. (ii) Ist es ein Rechteck? (iii) Stehen seine Diagonalen senkrecht aufeinander?',
     rf'<p>(i) \(\vec{{AB}} = {V(6, 2)}\) und \(\vec{{DC}} = {V(6, 2)}\) sind gleich: Parallelogramm.</p><p>(ii) \(\vec{{AB}} \cdot \vec{{AD}} = {V(6, 2)} \cdot {V(-1, 3)} = -6 + 6 = 0\): rechter Winkel bei \(A\). Ein Parallelogramm mit einem rechten Winkel ist ein Rechteck.</p><p>(iii) \(\vec{{AC}} \cdot \vec{{BD}} = {V(5, 5)} \cdot {V(-7, 1)}\) \(= -35 + 5 = -30 \neq 0\): nein. Das Rechteck ist kein Quadrat.</p>', ''),
    ('5d', 3, r'Gerade Pyramide mit der Grundfläche \(A(0 \mid 0 \mid 0)\), \(B(4 \mid 0 \mid 0)\), \(C(4 \mid 4 \mid 0)\), \(D(0 \mid 4 \mid 0)\) und der Spitze \(S(2 \mid 2 \mid 5)\). Berechne (i) den Winkel \(\angle ASB\) an der Spitze; (ii) den Winkel zwischen der Seitenkante \(AS\) und der Grundkante \(AB\).',
     rf'<p>(i) \(\vec{{SA}} = {V(-2, -2, -5)}\), \(\vec{{SB}} = {V(2, -2, -5)}\), Skalarprodukt \(-4 + 4 + 25 = 25\), beide Beträge \(\sqrt{{33}}\): \(\cos\varphi = \dfrac{{25}}{{33}} \approx 0.7576\), \(\varphi \approx 40.75^\circ\).</p><p>(ii) \(\vec{{AS}} = {V(2, 2, 5)}\), \(\vec{{AB}} = {V(4, 0, 0)}\), Skalarprodukt \(8\): \(\cos\varphi = \dfrac{{8}}{{\sqrt{{33}} \cdot 4}} \approx 0.3482\), \(\varphi \approx 69.63^\circ\).</p>', ''),
    ('5e', 2, r'Im Dreieck \(A(2 \mid 1)\), \(B(8 \mid 2)\), \(C(5 \mid 6)\) berechnet Noah den Winkel bei \(B\) mit \(\vec{AB}\) und \(\vec{BC}\) und erhält \(117.41^\circ\). Finde seinen Fehler und berechne den richtigen Winkel.',
     rf'<p>\(\vec{{AB}}\) zeigt zu \(B\) hin, nicht von \(B\) weg. Noah hat den Nebenwinkel berechnet.</p><p>Richtig: \(\vec{{BA}} = {V(-6, -1)}\), \(\vec{{BC}} = {V(-3, 4)}\), Skalarprodukt \(18 - 4 = 14\); \(\cos\beta = \dfrac{{14}}{{\sqrt{{37}} \cdot 5}} \approx 0.4603\), \(\beta \approx 62.59^\circ\). Probe: \(180^\circ - 117.41^\circ = 62.59^\circ\).</p>',
     mini('<svg class="mini gross" data-fenster="0,10,-1,8" data-poly="2,1,A;8,2,B;5,6,C" aria-label="Das Dreieck A B C im Koordinatensystem"></svg>')),
])
k5 = kapitel(5, 'figuren', 'Winkel in Figuren', 'K2', 45,
             r'Du berechnest Winkel in Dreiecken, Vierecken und Körpern aus den Koordinaten der Ecken, wählst dafür die richtigen Vektoren — beide von der Ecke weg — und weist rechte Winkel mit dem Skalarprodukt nach.',
             ck('figuren', 'Skalarprodukt sehen: Winkel in Figuren'),
             sim5, ck('kontrolle-figuren', 'Skalarprodukt sehen: Kontrollfragen zu Winkeln in Figuren'),
             fest5, [uebung('eckwinkel', 'Winkel im Dreieck', True), uebung('rechtwinklig', 'Rechter Winkel — wo?', True), uebung('raumwinkel', 'Winkel im Quader')],
             auf5, f'<a href="{TS}#theorie">Themenseite 4.3b, Winkel in Figuren</a> und <a href="{TS}#aufgaben">Aufgaben A5 bis A7</a>. Winkel zwischen Geraden und das Lot auf eine Gerade folgen im Leitprogramm <a href="geraden-im-raum.html">Geraden im Raum</a>, Ebenen im Leitprogramm <a href="ebenen-im-raum.html">Ebenen im Raum</a>.')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · SP 4.3a · GF 5.3 · 5.4</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Vektoren in Komponenten, Verbindungsvektor «Spitze minus Fuss» und Betrag kommen aus dem Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a>. Dazu aus dem Grundlagenfach: der Cosinus besonderer und stumpfer Winkel, seine Umkehrung und der Cosinussatz. Alles wird hier gebraucht, nicht neu erklärt.</p>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Gegeben sind \(A(2 \mid -1)\) und \(B(-3 \mid 4)\). Gib den Verbindungsvektor \(\vec{AB}\) und seinen Betrag an.',
     rf'<p>Spitze minus Fuss: \(\vec{{AB}} = {V('-3 - 2', '4 - (-1)')} = {V(-5, 5)}\); \(|\vec{{AB}}| = \sqrt{{25 + 25}} = \sqrt{{50}} \approx 7.07\).</p><p class="komm">Falsch? Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a></p>', ''),
    ('0b', 2, rf'Berechne ohne Rechner den Betrag von \(\vec v = {V(2, -6, 3)}\).',
     r'<p>\(|\vec v| = \sqrt{4 + 36 + 9} = \sqrt{49} = 7\)</p><p class="komm">Falsch? Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a></p>', ''),
    ('0c', 2, r'Gib ohne Rechner an: \(\cos 60^\circ\), \(\cos 90^\circ\), \(\cos 120^\circ\), \(\cos 180^\circ\).',
     r'<p>\(\cos 60^\circ = 0.5\), \(\cos 90^\circ = 0\), \(\cos 120^\circ = -0.5\), \(\cos 180^\circ = -1\). Für stumpfe Winkel ist der Cosinus negativ.</p><p class="komm">Falsch? Leitprogramm <a href="einheitskreis.html#k2">Einheitskreis, Kapitel 2 und 4</a></p>', ''),
    ('0d', 2, r'In einem Dreieck messen zwei Seiten \(8\,\text{cm}\) und \(3\,\text{cm}\); sie schliessen \(60^\circ\) ein. Wie lang ist die dritte Seite?',
     r'<p>Cosinussatz: \(c^2 = 8^2 + 3^2 - 2 \cdot 8 \cdot 3 \cdot \cos 60^\circ\) \(= 64 + 9 - 24 = 49\), also \(c = 7\,\text{cm}\).</p><p class="komm">Falsch? Leitprogramm <a href="trigonometrische-berechnungen.html#k5">Trigonometrische Berechnungen, Kapitel 5</a></p>', ''),
    ('0e', 2, r'Bestimme mit dem Rechner den Winkel zwischen \(0^\circ\) und \(180^\circ\): (i) \(\cos\varphi = 0.4\); (ii) \(\cos\varphi = -0.4\).',
     r'<p>(i) \(\varphi \approx 66.42^\circ\); (ii) \(\varphi \approx 113.58^\circ\) — auf dem Rechner mit \(\cos^{-1}\) im Modus DEG. Die beiden Winkel ergänzen sich zu \(180^\circ\).</p><p class="komm">Falsch? Leitprogramme <a href="trigonometrische-berechnungen.html#k2">Trigonometrische Berechnungen, Kapitel 2</a> und <a href="einheitskreis.html#k5">Einheitskreis, Kapitel 5</a></p>', ''),
]) + '''
      <div class="merk" style="margin-top:10px">
        <div class="titel">So zählst du deine Punkte</div>
        <p>Vergleich jede Teilantwort mit der Lösung und zähl <b>ganze Punkte</b>:</p>
        <ul>
          <li><b>Mehrere Werte in einer Aufgabe:</b> Alle richtig → volle Punktzahl. Ein Wert falsch → ein Punkt weniger, mindestens 0.</li>
          <li><b>Rechenweg stimmt, Ergebnis nicht</b> (ein Vorzeichen, ein Zahlendreher): die Hälfte der Punkte dieser Teilaufgabe, aufgerundet.</li>
          <li><b>Ansatz fehlt</b> oder die Antwort beantwortet eine andere Frage: 0 Punkte für diese Teilaufgabe.</li>
          <li><b>Andere richtige Schreibweise</b> (Wurzel statt Dezimalzahl, Bruch statt Dezimalzahl): zählt voll.</li>
        </ul>
      </div>
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme zu den falschen Aufgaben, dann Kapitel 1. Sind 0a oder 0b falsch, zuerst dort nachholen — ohne Verbindungsvektor und Betrag gehen die Kapitel 3 bis 5 nicht. Dieselbe Zählweise gilt für die Aufgaben der Kapitel; sie sind Übung, kein Test — entscheidend ist, ob du den Weg verstanden hast.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/skalarprodukt/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.3 · K1–K2</span><span class="zeit">≈ 45 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Rund 45 Minuten. Teil A (G1–G3) ohne Taschenrechner: Der Lehrplan verlangt die Operationen «in numerisch einfachen Fällen ohne» Hilfsmittel. Teil B (G4–G6) mit Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — mit dem Punkteraster im Bewertungspaket selbst, zusammen mit einer Lehrperson, oder wahlweise von einer KI. Für den KI-Weg die Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Paket hochladen. Das Paket enthält die Musterlösung: erst nach dem Lösen öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>22 – 25 P</td><td>Die Teile dieses Tests sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>17 – 21 P</td><td>Den schwächsten Teil nochmals: Simulation und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 rechnen mit dem Skalarprodukt → 1; G2 Länge mal Schatten, Vorzeichen und senkrecht → 2; G3 Normalprojektion und Arbeit → 4; G4 Winkel im Raum mit Fehlersuche → 3; G5 Parallelogramm → 5; G6 Quader im Raum → 5 (und 3)</p>
          <p><b>Noch gezielter — nach Fehlerart:</b> Vorzeichenfehler beim Multiplizieren oder Rechenregel falsch angewendet (G1) → Kapitel 1, Übungen; Winkelart aus dem Vorzeichen falsch gelesen oder die Richtung des Schattens übersehen (G2) → Kapitel 2, Festhalten; durch den Betrag statt durch sein Quadrat geteilt oder die Rollen vertauscht (G3) → Kapitel 4; Cosinus vorgerundet oder Nenner ohne Wurzeln (G4) → Kapitel 3; falsche Pfeilrichtung, Nebenwinkel erhalten (G4, G5, G6) → Kapitel 5, Simulation mit «Pfeil umdrehen»; Verbindungsvektor falsch aufgestellt (G5, G6) → Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a>.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/vektorgeometrie.html">Lernpfad 4.3 Zwei- und dreidimensionale Vektorgeometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Skalarprodukt, Version 1.0 (27.12.2026). Gebaut aus
     scripts/lp/skalarprodukt/seite.py — Änderungen dort, nicht in dieser Datei.

     RLP-BM 2030, Schwerpunktfach 4.3 «Zwei- und dreidimensionale Vektorgeometrie» (Lerngebiet 4),
     Kompetenzen wörtlich (Quelle ../Math-SP.pdf, PDF-Seite 4, gedruckt S. 81). Das Teilgebiet nennt sieben
     Kompetenzen; dieses Leitprogramm (Teil b) trägt zwei davon, je zum Teil:
       K1  die Operationen (Addition, Subtraktion, Multiplikation mit einem Skalar, Skalarprodukt)
           koordinatenbezogen ausführen und grafisch visualisieren, in numerisch einfachen Fällen ohne,
           in schwierigen mit Hilfsmitteln                    — hier: das Skalarprodukt
       K2  Längen-, Winkel- und Abstandsprobleme lösen: numerisch einfache Fälle und geometrisch einfache
           Lagen auch ohne Hilfsmittel, numerisch schwierige Fälle und geometrisch komplizierte Lagen mit
           Hilfsmitteln                                       — hier: die Winkelprobleme
     Die übrigen fünf (Vektorbegriff und Normieren, Polarkoordinaten, Zerlegen und Linearkombination,
     Begriffe der Vektorrechnung, Parametergleichung der Geraden) und die Reste von K1 und K2 (Addition,
     Subtraktion, Vielfache; Längen- und Abstandsprobleme) tragen die Leitprogramme Vektoren und Komponenten
     (4.3a), Geraden im Raum (4.3c) und Ebenen im Raum (4.3d).

     Kompetenzmatrix  Kompetenz → Kapitel → Gesamttest:
       K1 (Skalarprodukt ausführen, visualisieren) → 1, 2, 4 → G1 (Komponenten, Regeln, Begründung),
            G2 (Schatten am Bild lesen, beide Formeln vergleichen, Vorzeichen, senkrecht),
            G3 (Normalprojektion zeichnen und rechnen, Betrag, Lot; Arbeit aus Beträgen und Winkel)
       K2 (Winkelprobleme) → 3, 5 → G4 (Winkel im Raum, Fehlersuche), G5 (Parallelogramm),
            G6 (Quader: Winkel, rechter Winkel im Raum)
     Kein Kapitelziel ohne Kompetenz, keine Kompetenz ohne Kapitel und Testaufgabe.

     Planung (Minuten), aus den Teilen geschätzt (Clip nach Laufzeit, Tüfteln 1 bis 1.5 min je Auftrag,
     Kontrollclip 4, Festhalten 5 bis 7, Üben 3 min je Typ, Aufgaben rund 1 min je Punkt):
       0  Vorwissen (Vortest, 10 P)                          10
       1  Zwei Vektoren, eine Zahl               K1          40   Clip 3 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 11 (12 P)
       2  Länge mal Schatten: die zweite Formel  K1          45   Clip 3 · Tüfteln 8 · Kontrolle 4 · Festhalten 8 (Begründung) · Üben 9 · Aufgaben 13 (12 P)
       3  Der Winkel zwischen zwei Vektoren      K2 K1       40   Clip 3 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 11 (12 P)
       4  Normalprojektion und Arbeit            K1          40   Clip 3 · Tüfteln 9 · Kontrolle 4 · Festhalten 6 · Üben 6 · Aufgaben 12 (13 P)
       5  Winkel in Figuren                      K2          45   Clip 3 · Tüfteln 11 (zwei Simulationen) · Kontrolle 4 · Festhalten 6 · Üben 9 · Aufgaben 12 (15 P)
       ✓  Gesamttest (25 P)                                  45
       Summe 265 min — sechs Lektionen.

     Abgrenzung. Vorwissen aus dem Leitprogramm Vektoren und Komponenten (4.3a, parallel gebaut):
     Vektorbegriff, Komponenten, Betrag, Verbindungsvektor, Einheitsvektor — mit einem Satz aufgerufen,
     im Vortest geprüft (0a, 0b), nicht neu hergeleitet. Aus dem Grundlagenfach: Cosinus besonderer und
     stumpfer Winkel (Einheitskreis, 5.4), Umkehrung und Cosinussatz (Trigonometrische Berechnungen, 5.3).
     Aus Raumgeometrie: Grundlagen (SP 4.1) stammt der Weg über das Hilfsdreieck; hier steht der zweite
     Weg mit Vektoren, verglichen an EINER eigenen Figur (Quader 4 × 3 × 2, Festhalten Kapitel 5). Keine
     feste Aufgabe eines anderen Leitprogramms kommt hier wieder vor.
     Nicht hier: Geraden, Winkel zwischen Geraden, Lot auf eine Gerade (4.3c), Ebenen (4.3d),
     Vektorprodukt und Normalenform (weder im RLP 4.3 noch auf der Themenseite).
     Kern: Kapitel 1 bis 5. Vertiefung: Normalprojektion im Raum (4c), Winkel in der Pyramide (5d).
     Je Kapitel eine Begründungs- oder Fehlersuch-Aufgabe (1c/1d, 2e, 3d/3e, 4b, 5e).

     Konventionen wie Themenseiten SP 4.3a–d: Vektoren mit Pfeil, Punkte A(x | y), Zwischenwinkel φ,
     Normalprojektion als «Schatten», a blau, b orange, Schatten grün. Abweichungen und Befunde zur
     Themenseite 4.3b (im Bericht an den Hauptagenten genannt):
       · Sie schreibt Spalten in der Ebene mit \\binom, im Raum mit pmatrix; hier überall pmatrix
         (Vorgabe für die Leitprogramme 4.3a–d, einheitlich in Ebene und Raum).
       · «Beide Formeln liefern dieselbe Zahl» begründet sie seit 01.01.2027 mit dem Cosinussatz, wie hier
         (Festhalten Kapitel 2, Clip «schatten»).
       · Ihre Definition projiziert a auf b (Vektor a_b), ihr Winkel-Labor b auf a (b_a); hier
         durchgehend b auf a, die andere Richtung als Warnung «Rollen vertauschen».
       · Ihre Vorzeichentabelle schreibt die Bereiche 0° ≤ φ < 90° und 90° < φ ≤ 180°; hier ebenso, und 0° und 180° heissen
         eigens «gleich gerichtet» und «entgegengesetzt» (Kapitel 2, Tabelle und Simulation).
     Eine vorzeichenbehaftete «skalare Projektion» führt die Themenseite nicht als Begriff; hier steht dafür
     «Länge des Schattens, mit Minuszeichen, wenn er gegen a zeigt» und der Betrag mit Betragsstrichen.
     Rechner: nur, was clips/g5-3-lp-winkel.json und clips/g5-3-winkel-bestimmen.json belegen
     (cos⁻¹ im Modus DEG). Kein Vektormodus, keine Tastenfolge.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip
     mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen.
     Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/skalarprodukt/*.tex). Verfahren: HOWTO-leitprogramme.md. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Skalarprodukt</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel vom Skalarprodukt bis zum Winkel in Figuren, dazu Vorwissen und Gesamttest — zusammen rund 265 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.3 · Teil b</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Zwei Vektoren, eine Zahl</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Länge mal Schatten</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Winkel zwischen Vektoren</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Projektion und Arbeit</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Winkel in Figuren</span></a></li>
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
          <li><b>② Tüfteln:</b> Aufgaben in der Animation lösen — sie zeigt ✓, wenn es stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
        <p class="notiz">Taschenrechner im Gradmodus (DEG). Winkel auf zwei Dezimalen runden, mit «≈»; Zwischenergebnisse ungerundet weiterverwenden.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen nach Lehrplan</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach 4.3 «Zwei- und dreidimensionale Vektorgeometrie» (Wortlaut des Lehrplans). Von den sieben Kompetenzen des Teilgebiets trägt dieses Leitprogramm zwei, je zum Teil:</p>
        <ul>
          <li><b>K1</b> die Operationen (Addition, Subtraktion, Multiplikation mit einem Skalar, Skalarprodukt) koordinatenbezogen ausführen und grafisch visualisieren, <span class="ohm">in numerisch einfachen Fällen ohne, in schwierigen mit Hilfsmitteln</span> — hier: das <b>Skalarprodukt</b></li>
          <li><b>K2</b> Längen-, Winkel- und Abstandsprobleme lösen: <span class="ohm">numerisch einfache Fälle und geometrisch einfache Lagen auch ohne Hilfsmittel</span>, numerisch schwierige Fälle und geometrisch komplizierte Lagen mit Hilfsmitteln — hier: die <b>Winkelprobleme</b></li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in eigenen Leitprogrammen: Vektorbegriff, Addition, Vielfache, Betrag und Längen — <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a>; Geraden, Winkel zwischen Geraden und Abstände — <a href="geraden-im-raum.html">Geraden im Raum</a>; Ebenen — <a href="ebenen-im-raum.html">Ebenen im Raum</a>.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Skalarprodukt · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 45 · K3 40 · K4 40 · K5 45 · Gesamttest 45 = 265 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Satzzeichen nach einer Formel nicht allein auf die nächste Zeile umbrechen lassen (360 px): Formel und Zeichen zusammenhalten.
body = re.sub(r'(\\\((?:(?!\\\)).)*\\\))([.,;:?!»)]+)(?=[\s<])', r'<span class="nb">\1\2</span>', body)
FEST = sperre.fest(body)
js = open(SP + 'seite.js').read()
assert '[/*FEST*/]' in js
assert len(FEST) == len(set(FEST)), 'FEST enthält Dubletten'
js = js.replace('[/*FEST*/]', '[' + ', '.join("'%s'" % k for k in FEST) + ']')
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(FEST), 'gesperrte Schlüssel')
