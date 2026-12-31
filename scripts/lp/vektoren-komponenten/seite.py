"""Baut leitprogramme/vektoren-komponenten.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/vektoren-komponenten/seite.py

Liest Kopf (inkl. <style>) und Grundskript (Thema, Clip-Karten, Tests, Fortschritt) aus der
bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf gibt es die Seite noch nicht — dann kommen Kopf, Grundskript und Fuss aus
leitprogramme/funktionen-transformationen.html (Schwerpunktfach, Violett), mit eigenem Titel und
eigenen localStorage-Schlüsseln (HOWTO-leitprogramme §5). Danach ist die eigene Seite die
Quelle, damit der SEO-Block von scripts/build-seo.py erhalten bleibt.
Die Laufzeiten der Clipkarten kommen aus den Drehbüchern (Summe der Szenendauern, ohne
Nachlauf) — nach einer Vertonung genügt ein neuer Lauf.
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und
python3 scripts/build-seo.py. Siehe README.md.
"""
import json
import os
import re
import sys

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/vektoren-komponenten.html'
CSS_MARKE = '\n/* ════════ Vektoren: Begriff und Komponenten'
JS_MARKE = '<script>\n/* Leitprogramm Vektoren: Begriff und Komponenten — Simulationen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/funktionen-transformationen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Funktionen: Graphen und Transformationen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Funktionen: Graphen und Transformationen</title>',
                      '<title>Leitprogramm Vektoren: Begriff und Komponenten</title>')
    assert 'lp-funktionentransformationen-' in alt
    alt = alt.replace('lp-funktionentransformationen-', 'lp-vektorenkomponenten-')
    assert '\n/* ════════ Funktionen: Graphen und Transformationen' in alt
    alt = alt.replace('\n/* ════════ Funktionen: Graphen und Transformationen', CSS_MARKE)
    assert '<script>\n/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen' in alt
    alt = alt.replace('<script>\n/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen', JS_MARKE)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(CSS_MARKE)]
i = alt.index('<script>\n  window.MathJax')
basis = alt[i:alt.index(JS_MARKE)]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken; nach dem Bau
# `python3 scripts/build-seo.py` laufen lassen (macht der Hauptagent beim Eintragen).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S) if not os.path.exists(ZIEL) else fuss

CSS = CSS_MARKE + ''' (27.12.2026) — Kapitelmuster wie Funktionen: Graphen und Transformationen ════════
   Grundgerüst (Leiste, Übungen, Minigrafen, Festhalten, PDF-Weg) wie dort. Eigen sind die Pfeile,
   die ziehbaren Griffe und die Spalten-Eingabe für Vektoren. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:460px}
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
.kompetenzen .ohm{font-size:.72rem;padding:1px 7px;border-radius:999px;background:var(--orange-hell);border:1px solid var(--orange-rand);white-space:nowrap}
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:11px}
svg.mini text.p-text{font-size:9.5px;stroke-width:3px}
.hilfs-schalter input,.sim-schalter input{margin:0 7px 0 0;vertical-align:middle}
.hilfs-schalter,.sim-schalter{display:block;text-align:center;line-height:1.5;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.ohne-hilfslinien .hilfslinie{display:none}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe{line-height:2.3}
.sim input[type=range]:disabled{opacity:.4}
.sl-grp.akz-grau{--akz:var(--tinte-2)}
/* Farben im ganzen Leitprogramm: blau = erster Vektor a und seine Zahlen (s, r), orange = zweiter
   Vektor b und seine Zahlen (t, Winkel), grün = Ergebnis und Ziel, rot = Fehlerbild, Tinte = Punkte,
   Komponentenschritte (gestrichelt), Hilfslinien. Dieselben Farben tragen die Clips (farbe 1/2/3/4/5). */
.vpfeil line{stroke-width:2.8;stroke-linecap:round;fill:none}
svg.mini .vpfeil line{stroke-width:2.1}
.vpfeil.v-a line{stroke:var(--blau)} .vpfeil.v-a .kopf{fill:var(--blau)}
.vpfeil.v-b line{stroke:var(--orange)} .vpfeil.v-b .kopf{fill:var(--orange)}
.vpfeil.v-c line{stroke:var(--gruen)} .vpfeil.v-c .kopf{fill:var(--gruen)}
.vpfeil.v-rot line{stroke:var(--rot)} .vpfeil.v-rot .kopf{fill:var(--rot)}
.vpfeil.v-tinte line{stroke:var(--tinte)} .vpfeil.v-tinte .kopf{fill:var(--tinte)}
.vpfeil.duenn line{stroke-width:1.5} .vpfeil.duenn{opacity:.8}
.vpfeil.strich line{stroke-dasharray:5 4}
.vpfeil.breit line{stroke-width:7} .vpfeil.breit{opacity:.36}
.schritt{stroke:var(--tinte-2);stroke-width:1.3;stroke-dasharray:4 3;fill:none}
text.p-schritt{fill:var(--tinte-2);font-size:10.5px}
svg.mini text.p-schritt{font-size:9px}
text.v-name{font-family:var(--serif);font-size:12px}
svg.mini text.v-name{font-size:10px}
.v-name .kursiv{font-style:italic}
text.v-name.v-a{fill:var(--blau)} text.v-name.v-b{fill:var(--orange)} text.v-name.v-c{fill:var(--gruen)} text.v-name.v-rot{fill:var(--rot)} text.v-name.v-tinte{fill:var(--tinte)}
.v-dach{fill:none;stroke-width:1;stroke-linecap:round;stroke-linejoin:round}
.v-dach.v-a{stroke:var(--blau)} .v-dach.v-b{stroke:var(--orange)} .v-dach.v-c{stroke:var(--gruen)} .v-dach.v-rot{stroke:var(--rot)} .v-dach.v-tinte{stroke:var(--tinte)}
.griff{cursor:grab;touch-action:none;outline:none}
.griff.zieht{cursor:grabbing}
.griff-flaeche{fill:transparent}
.griff-fahne{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:2 2}
.griff-ring{fill:var(--karte);stroke-width:2.4}
.griff.g-a .griff-ring{stroke:var(--blau)} .griff.g-b .griff-ring{stroke:var(--orange)} .griff.g-fuss .griff-ring{stroke:var(--tinte)}
.griff:hover .griff-ring,.griff.zieht .griff-ring{stroke-width:3.8}
.griff:focus-visible .griff-ring{stroke-width:3.8;fill:var(--orange-hell)}
.sim > svg{touch-action:pan-y}
/* Bilder mit Griffen: Der Finger zieht, die Seite rollt dort nicht (sonst bricht der Zug ab); daneben rollt sie weiter */
#sim1 > svg,#sim2 > svg,#sim3 > svg{touch-action:none}
/* Feste Höhe der Formelzeile je Zustand der Schalter (gemessen bei 320 bis 700 px, pruef-finger.mjs):
   Sonst springt das Bild beim Ziehen unter dem Finger weg und der Zug landet ein Kästchen daneben. */
#sim1 .sim-formel{min-height:78px}
#sim2 .sim-formel{min-height:52px}
#sim3 .sim-formel{min-height:38px}
#sim3:has(input[data-s="ev"]:checked) .sim-formel{min-height:80px}
#sim3:has(input[data-s="su"]:checked) .sim-formel{min-height:66px}
#sim3:has(input[data-s="ev"]:checked):has(input[data-s="su"]:checked) .sim-formel{min-height:108px}
#sim4 .sim-formel{min-height:52px}
#sim4:has(input[data-s="rw"]:checked) .sim-formel{min-height:85px}
#sim5 .sim-formel{min-height:52px}
@media(max-width:540px){#sim4:has(input[data-s="rw"]:checked) .sim-formel{min-height:111px}}
@media(max-width:460px){#sim5 .sim-formel{min-height:92px}}
@media(max-width:340px){
  #sim2 .sim-formel{min-height:92px}
  #sim3:has(input[data-s="su"]:checked) .sim-formel{min-height:94px}
  #sim3:has(input[data-s="ev"]:checked):has(input[data-s="su"]:checked) .sim-formel{min-height:135px}
  #sim4 .sim-formel{min-height:78px}
  #sim4:has(input[data-s="rw"]:checked) .sim-formel{min-height:163px}
}
.einheitskreis{fill:none;stroke:var(--tinte-2);stroke-width:1;stroke-dasharray:3 3}
.winkelbogen{fill:none;stroke:var(--orange);stroke-width:1.8}
text.p-phi{fill:var(--orange);font-family:var(--serif);font-style:italic;font-size:13px}
.richtung{stroke-width:1.1;stroke-dasharray:5 4;fill:none;opacity:.8}
.richtung.r-a{stroke:var(--blau)} .richtung.r-b{stroke:var(--orange)}
.p-pkt{fill:var(--tinte)} .p-ziel{fill:var(--gruen)}
.sim .lot,svg.mini .lot{stroke:var(--tinte-2);stroke-width:1.1;stroke-dasharray:3 3;fill:none}
svg.mini.breit{width:250px}
.mini-reihe svg.mini{background:var(--karte)}
.sim-formel{line-height:1.7;font-family:var(--sans);font-size:.95rem}
.sim-formel .teil{color:var(--tinte-2)}
.sim-formel .zeile{display:block}
.sim-formel .tx-rot{color:var(--rot)}
.sim-formel .tx-blau,.leiste .tx-blau{color:var(--blau)} .sim-formel .tx-orange,.leiste .tx-orange{color:var(--orange)} .sim-formel .tx-gruen,.leiste .tx-gruen{color:var(--gruen)}
.sim figcaption{max-width:52ch;margin-left:auto;margin-right:auto}
/* Vektor als Spalte eingeben: je Komponente ein Feld, zwischen runden Klammern */
.vek{display:inline-flex;flex-direction:column;gap:4px;vertical-align:middle;padding:5px 5px;margin:2px 4px;line-height:1;
  border-left:2px solid var(--tinte);border-right:2px solid var(--tinte);border-radius:13px / 50%}
.ue-eingabe .vek input{margin:0}
.pkt-feld{white-space:nowrap}
table.gesetze td.wort{font-family:var(--sans)}
.schritte{margin:6px 0 6px;padding-left:1.3em}
.schritte li{margin:5px 0}
/* Ein Punkt direkt hinter einer Formel landet sonst allein auf der naechsten Zeile. */
.nb{white-space:nowrap}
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
          {'<svg class="mini gross ue-bild" role="img" aria-label="Pfeil im Koordinatensystem zur Aufgabe"></svg>' if bild else ''}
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
    return r'\begin{pmatrix} ' + r' \\ '.join(str(x) for x in k) + r' \end{pmatrix}'


TS = '../schwerpunkt/s4-3a-vektorbegriff-komponenten.html'


def ck(name, titel):
    return ('s4-3a-lp-' + name, titel)


# ------------------------------------------------------------------ Sperrliste
# Jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Seite, Leisten, Clips, Gesamttest, Bewertungspaket,
# Themenseite), ist für die Zufallsübungen gesperrt. Die Liste wird NICHT von Hand geführt: sperre.py (im selben
# Ordner) liest die Quellen und bildet die Schlüssel in der Normalform von seite.js; sie entsteht bei jedem Lauf
# dieses Skripts neu. Sichten: python3 scripts/lp/vektoren-komponenten/sperre.py (Schlüssel mit Herkunft).
# Gegenprobe: pruef-eigen.mjs würfelt je Typ 20 000-mal und prüft eine zweite, von Hand geschriebene Aufstellung.
sys.path.insert(0, SP)
import sperre  # noqa: E402
FEST = sperre.fest()

GRIFF = 'Liegen zwei Griffe auf demselben Punkt, rückt einer an einem kurzen Strich zur Seite. Auch ohne Maus: mit Tab zum Griff, mit den Pfeiltasten verschieben.'

# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="group" aria-label="Koordinatensystem mit einem blauen Pfeil; sein Fuss und seine Spitze lassen sich ziehen, gestrichelt die Schritte in x- und y-Richtung"></svg>
        <figcaption>Zieh an den runden Griffen: An der <b>Spitze</b> ändert sich der Vektor, am <b>Fuss</b> wandert der ganze Pfeil. {GRIFF}</figcaption>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vektor, Pfeil, Komponenten</div>
          <p>Ein <b>Vektor</b> \(\vec{a}\) beschreibt eine Verschiebung: wie weit und in welche Richtung. Gezeichnet wird er als <b>Pfeil</b> vom Fuss zur Spitze. Alle Pfeile mit gleicher Länge und gleicher Richtung zeigen <b>denselben</b> Vektor — wo der Pfeil beginnt, spielt keine Rolle.</p>
          <p>Die <b>Komponenten</b> sind die Schritte vom Fuss zur Spitze: \(a_1\) in \(x\)-Richtung, \(a_2\) in \(y\)-Richtung. Sie stehen untereinander, als Spalte:</p>
          <p>\[\vec{a} = \begin{pmatrix} a_1 \\ a_2 \end{pmatrix}\]</p>
          <p>Zum Beispiel \(\vec{a} = \begin{pmatrix} 3 \\ -5 \end{pmatrix}\): 3 nach rechts, 5 nach unten.</p>
          <p>Der <b>Ortsvektor</b> \(\vec{r}_P = \vec{OP}\) führt vom Ursprung \(O\) zum Punkt \(P\). Er hat dieselben Zahlen wie der Punkt: Zu \(P(-3 \mid 5)\) gehört \(\vec{r}_P = \begin{pmatrix} -3 \\ 5 \end{pmatrix}\).</p>
          <p>Der <b>Verbindungsvektor</b> führt von \(A\) nach \(B\) — «Spitze minus Fuss»:</p>
          <p>\[\vec{AB} = \vec{r}_B - \vec{r}_A\]</p>
          <p>Für \(A(1 \mid 4)\) und \(B(6 \mid 2)\):</p>
          <p>\[\vec{AB} = \begin{pmatrix} 6 - 1 \\ 2 - 4 \end{pmatrix} = \begin{pmatrix} 5 \\ -2 \end{pmatrix}\]</p>
          <p><b>Im Raum</b> kommt eine dritte Komponente \(a_3\) für die \(z\)-Richtung dazu; gerechnet wird gleich. Für \(A(2 \mid -1 \mid 3)\) und \(B(5 \mid 1 \mid -1)\) ist \(\vec{AB} = \begin{pmatrix} 5 - 2 \\ 1 - (-1) \\ -1 - 3 \end{pmatrix} = \begin{pmatrix} 3 \\ 2 \\ -4 \end{pmatrix}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufige Fehler</div>
          <p><b>Fuss minus Spitze</b> gerechnet. Dann zeigt der Pfeil rückwärts: Du hast \(\vec{BA}\) statt \(\vec{AB}\). Die Probe dauert zehn Sekunden: Fuss plus Vektor muss die Spitze geben — \((1 + 5 \mid 4 + (-2)) = (6 \mid 2)\), das ist \(B\).</p>
          <p><b>Punkt und Vektor verwechselt.</b> \(P(-3 \mid 5)\) ist ein Ort; er steht in einer Zeile, mit Strich. \(\begin{pmatrix} -3 \\ 5 \end{pmatrix}\) ist eine Verschiebung; sie steht als Spalte. Dieselben Zahlen haben die beiden nur, wenn der Pfeil im Ursprung beginnt.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 11, [
    ('1a', 3, r'Berechne den Verbindungsvektor. (i) \(\vec{AB}\) für \(A(3 \mid -2)\), \(B(-1 \mid 4)\); (ii) \(\vec{PQ}\) für \(P(-2 \mid -5)\), \(Q(5 \mid -1)\); (iii) \(\vec{CD}\) für \(C(4 \mid 0 \mid -3)\), \(D(1 \mid 5 \mid 2)\)',
     r'<p>(i) \(\vec{AB} = \begin{pmatrix} -1 - 3 \\ 4 - (-2) \end{pmatrix} = \begin{pmatrix} -4 \\ 6 \end{pmatrix}\)</p><p>(ii) \(\vec{PQ} = \begin{pmatrix} 5 - (-2) \\ -1 - (-5) \end{pmatrix} = \begin{pmatrix} 7 \\ 4 \end{pmatrix}\)</p><p>(iii) \(\vec{CD} = \begin{pmatrix} 1 - 4 \\ 5 - 0 \\ 2 - (-3) \end{pmatrix} = \begin{pmatrix} -3 \\ 5 \\ 5 \end{pmatrix}\)</p>', ''),
    ('1b', 3, r'Das Bild zeigt fünf Pfeile. (i) Lies zu jedem Pfeil die Komponenten ab. (ii) Welche Pfeile zeigen denselben Vektor? (iii) Welcher Pfeil ist gleich lang wie \(\vec{u}\), zeigt aber in die Gegenrichtung?',
     r'<p>(i) \(\vec{u} = \begin{pmatrix} 4 \\ 1 \end{pmatrix}\), \(\vec{v} = \begin{pmatrix} 4 \\ 1 \end{pmatrix}\), \(\vec{w} = \begin{pmatrix} 4 \\ -1 \end{pmatrix}\), \(\vec{p} = \begin{pmatrix} -4 \\ -1 \end{pmatrix}\), \(\vec{q} = \begin{pmatrix} 1 \\ 4 \end{pmatrix}\)</p><p>(ii) \(\vec{u}\) und \(\vec{v}\): gleiche Komponenten, also derselbe Vektor — obwohl die Pfeile an verschiedenen Orten liegen.</p><p>(iii) \(\vec{p}\): Beide Komponenten haben das umgekehrte Vorzeichen. \(\vec{w}\) und \(\vec{q}\) sind zwar gleich lang wie \(\vec{u}\), zeigen aber in andere Richtungen.</p>',
     mini('<svg class="mini breit" data-fenster="-7.5,6.5,-5.5,6.5" data-pfeile="-6,2,-2,3,tinte,u;0,-4,4,-3,tinte,v,-1;1,1,5,0,tinte,w;-1,-1,-5,-2,tinte,p,-1;2,1,3,5,tinte,q,-1" aria-label="Fünf Pfeile u, v, w, p und q im Koordinatensystem"></svg>')),
    ('1c', 3, r'\(A(1 \mid 1)\), \(B(6 \mid 2)\) und \(C(8 \mid 5)\) sind drei Ecken des Parallelogramms \(ABCD\). Bestimme die Ecke \(D\) mit Vektoren und mach die Probe.',
     r'<p>Im Parallelogramm zeigen gegenüberliegende Seiten denselben Vektor: \(\vec{AD} = \vec{BC} = \begin{pmatrix} 8 - 6 \\ 5 - 2 \end{pmatrix} = \begin{pmatrix} 2 \\ 3 \end{pmatrix}\).</p><p>Von \(A\) aus: \(D(1 + 2 \mid 1 + 3) = D(3 \mid 4)\).</p><p>Probe mit dem anderen Seitenpaar: \(\vec{AB} = \begin{pmatrix} 5 \\ 1 \end{pmatrix}\) und \(\vec{DC} = \begin{pmatrix} 8 - 3 \\ 5 - 4 \end{pmatrix} = \begin{pmatrix} 5 \\ 1 \end{pmatrix}\). Stimmt.</p>', ''),
    ('1d', 2, r'Lea rechnet für \(A(2 \mid 7)\) und \(B(5 \mid 3)\): \(\vec{AB} = \begin{pmatrix} 2 - 5 \\ 7 - 3 \end{pmatrix} = \begin{pmatrix} -3 \\ 4 \end{pmatrix}\). Was hat sie tatsächlich berechnet? Zeig mit einer Probe, dass ihr Ergebnis nicht \(\vec{AB}\) sein kann, und gib \(\vec{AB}\) richtig an.',
     r'<p>Sie hat Fuss minus Spitze gerechnet — das ist \(\vec{BA}\), der Vektor von \(B\) zurück nach \(A\).</p><p>Probe: Fuss plus Vektor muss die Spitze geben. \((2 + (-3) \mid 7 + 4) = (-1 \mid 11)\) — das ist nicht \(B\).</p><p>Richtig: \(\vec{AB} = \begin{pmatrix} 5 - 2 \\ 3 - 7 \end{pmatrix} = \begin{pmatrix} 3 \\ -4 \end{pmatrix}\); Probe: \((2 + 3 \mid 7 - 4) = (5 \mid 3)\).</p>', ''),
])
k1 = kapitel(1, 'vektor-pfeil', 'Vektor, Pfeil und Komponenten', 'K4 · K1', 40,
             r'Du unterscheidest Vektor und Pfeil, liest Komponenten ab, erklärst den Ortsvektor und berechnest Verbindungsvektoren mit «Spitze minus Fuss» — in der Ebene und im Raum.',
             ck('pfeil-vektor', 'Pfeile rechnen: Vektor, Pfeil und Komponenten'),
             sim1, ck('kontrolle-pfeil-vektor', 'Pfeile rechnen: Kontrollfragen zu Vektor und Pfeil'),
             fest1, [uebung('verbindung', 'Verbindungsvektor berechnen'), uebung('endpunkt', 'Wo beginnt, wo endet der Pfeil?'),
                     uebung('pfeil-ablesen', 'Komponenten am Pfeil ablesen', True)],
             auf1, f'<a href="{TS}#definition">Themenseite 4.3a, Vektor und Komponenten</a> mit der Animation <a href="{TS}#anim-a1-ablesen">Komponenten ablesen</a>.')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="group" aria-label="Koordinatensystem mit den Pfeilen a (blau) und b (orange) aus dem Ursprung; b hängt zusätzlich an der Spitze von a, grün ist das Ergebnis"></svg>
        <label class="hilfs-schalter"><input type="checkbox"> zweiten Weg zeigen</label>
        <div class="sl-row">
          {regler('s2', 'op', 'Rechnung', 1, 3, 1, 1, 'grau')}
          {regler('s2', 's', 's', -3, 3, 0.5, 2, 'blau')}
        </div>
        <figcaption>Zieh die Spitzen von \\(\\vec{{a}}\\) (blau) und \\(\\vec{{b}}\\) (orange). Der Regler «Rechnung» wechselt zwischen Summe, Differenz und Vielfachem. {GRIFF}</figcaption>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Rechnen mit Vektoren — Zeile für Zeile</div>
          <p><b>Addieren:</b> Häng den Fuss von \(\vec{b}\) an die Spitze von \(\vec{a}\). Die Summe führt vom ersten Fuss zur letzten Spitze. Gerechnet wird komponentenweise:</p>
          <p>\[\vec{a} + \vec{b} = \begin{pmatrix} a_1 + b_1 \\ a_2 + b_2 \end{pmatrix}\]</p>
          <p>\[\begin{pmatrix} 2 \\ 3 \end{pmatrix} + \begin{pmatrix} 4 \\ -1 \end{pmatrix} = \begin{pmatrix} 2 + 4 \\ 3 + (-1) \end{pmatrix} = \begin{pmatrix} 6 \\ 2 \end{pmatrix}\]</p>
          <p>Die Reihenfolge ist egal: \(\vec{a} + \vec{b} = \vec{b} + \vec{a}\). Beide Ketten zusammen bilden ein Parallelogramm, die Summe ist seine Diagonale.</p>
          <p><b>Gegenvektor:</b> \(-\vec{a}\) ist gleich lang wie \(\vec{a}\) und entgegengesetzt gerichtet; alle Komponenten wechseln das Vorzeichen. \(\vec{a} + (-\vec{a}) = \vec{0}\), der <b>Nullvektor</b>.</p>
          <p><b>Subtrahieren</b> heisst den Gegenvektor addieren: \(\vec{a} - \vec{b} = \vec{a} + (-\vec{b})\), zum Beispiel \(\begin{pmatrix} 2 \\ 3 \end{pmatrix} - \begin{pmatrix} 4 \\ -1 \end{pmatrix} = \begin{pmatrix} -2 \\ 4 \end{pmatrix}\).</p>
          <p><b>Vervielfachen:</b> \(s \cdot \vec{a}\) multipliziert <b>jede</b> Komponente mit der Zahl \(s\) (dem Skalar): \(3 \cdot \begin{pmatrix} 2 \\ 3 \end{pmatrix} = \begin{pmatrix} 6 \\ 9 \end{pmatrix}\). Der Pfeil wird \(|s|\)-mal so lang; ist \(s\) negativ, dreht er um.</p>
          <p><b>Kollinear</b> heissen zwei Vektoren, wenn der eine ein Vielfaches des anderen ist: \(\vec{b} = s \cdot \vec{a}\). Ihre Pfeile sind parallel.</p>
          <p>Im Raum gilt alles gleich, mit drei Zeilen: \(\begin{pmatrix} 1 \\ -2 \\ 4 \end{pmatrix} + \begin{pmatrix} 3 \\ 5 \\ -1 \end{pmatrix} = \begin{pmatrix} 4 \\ 3 \\ 3 \end{pmatrix}\).</p>
          <p><b>Mittelpunkt</b> der Strecke \(AB\): Geh von \(A\) den halben Weg nach \(B\), also \(\vec{r}_M = \vec{r}_A + \tfrac{1}{2}\,\vec{AB} = \tfrac{1}{2}\,(\vec{r}_A + \vec{r}_B)\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufige Fehler</div>
          <p><b>Nur die erste Komponente vervielfacht.</b> \(3 \cdot \begin{pmatrix} 2 \\ 3 \end{pmatrix}\) ist nicht \(\begin{pmatrix} 6 \\ 3 \end{pmatrix}\): Dieser Pfeil hätte eine andere Richtung. Der Faktor gilt für jede Zeile.</p>
          <p><b>Reihenfolge beim Subtrahieren vertauscht.</b> \(\vec{a} - \vec{b}\) und \(\vec{b} - \vec{a}\) sind Gegenvektoren: \(\begin{pmatrix} -2 \\ 4 \end{pmatrix}\) und \(\begin{pmatrix} 2 \\ -4 \end{pmatrix}\). Im Bild führt \(\vec{a} - \vec{b}\) von der Spitze von \(\vec{b}\) zur Spitze von \(\vec{a}\), wenn beide im selben Punkt beginnen.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 13, [
    ('2a', 4, r'Gegeben sind \(\vec{a} = \begin{pmatrix} 5 \\ -2 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} -3 \\ 4 \end{pmatrix}\). Berechne ohne Rechner: (i) \(\vec{a} + \vec{b}\); (ii) \(\vec{a} - \vec{b}\); (iii) \(3\vec{a} - 2\vec{b}\); (iv) \(-\vec{a} + \tfrac{1}{2}\vec{b}\)',
     r'<p>(i) \(\begin{pmatrix} 5 + (-3) \\ -2 + 4 \end{pmatrix} = \begin{pmatrix} 2 \\ 2 \end{pmatrix}\)</p><p>(ii) \(\begin{pmatrix} 5 - (-3) \\ -2 - 4 \end{pmatrix} = \begin{pmatrix} 8 \\ -6 \end{pmatrix}\)</p><p>(iii) \(\begin{pmatrix} 15 \\ -6 \end{pmatrix} - \begin{pmatrix} -6 \\ 8 \end{pmatrix} = \begin{pmatrix} 21 \\ -14 \end{pmatrix}\)</p><p>(iv) \(\begin{pmatrix} -5 \\ 2 \end{pmatrix} + \begin{pmatrix} -1.5 \\ 2 \end{pmatrix} = \begin{pmatrix} -6.5 \\ 4 \end{pmatrix}\)</p>', ''),
    ('2b', 2, r'Im Raum: \(\vec{u} = \begin{pmatrix} 2 \\ 0 \\ -1 \end{pmatrix}\), \(\vec{v} = \begin{pmatrix} -4 \\ 3 \\ 5 \end{pmatrix}\). Berechne (i) \(\vec{u} + \vec{v}\); (ii) \(2\vec{u} - \vec{v}\).',
     r'<p>(i) \(\begin{pmatrix} 2 - 4 \\ 0 + 3 \\ -1 + 5 \end{pmatrix} = \begin{pmatrix} -2 \\ 3 \\ 4 \end{pmatrix}\)</p><p>(ii) \(\begin{pmatrix} 4 \\ 0 \\ -2 \end{pmatrix} - \begin{pmatrix} -4 \\ 3 \\ 5 \end{pmatrix} = \begin{pmatrix} 8 \\ -3 \\ -7 \end{pmatrix}\)</p>', ''),
    ('2c', 3, r'Das Bild zeigt \(\vec{a}\) und \(\vec{b}\). Übertrag es auf Häuschenpapier. (i) Zeichne \(\vec{a} + \vec{b}\) als Kette. (ii) Zeichne \(\vec{a} - \vec{b}\), indem du \(-\vec{b}\) an \(\vec{a}\) hängst. (iii) Lies beide Ergebnisse ab und prüf sie mit einer Rechnung.',
     r'<p>Abgelesen: \(\vec{a} = \begin{pmatrix} 3 \\ -1 \end{pmatrix}\), \(\vec{b} = \begin{pmatrix} 2 \\ 3 \end{pmatrix}\).</p><p>(i) und (iii): \(\vec{a} + \vec{b} = \begin{pmatrix} 3 + 2 \\ -1 + 3 \end{pmatrix} = \begin{pmatrix} 5 \\ 2 \end{pmatrix}\) — links im Bild.</p><p>(ii) und (iii): \(\vec{a} - \vec{b} = \begin{pmatrix} 3 - 2 \\ -1 - 3 \end{pmatrix} = \begin{pmatrix} 1 \\ -4 \end{pmatrix}\) — rechts im Bild, mit \(-\vec{b} = \begin{pmatrix} -2 \\ -3 \end{pmatrix}\) an der Spitze von \(\vec{a}\).</p>'
     + mini('<svg class="mini gross" data-fenster="-1.5,6.5,-5.5,4.5" data-pfeile="0,0,3,-1,a,a,-1;3,-1,5,2,b,b,-1;0,0,5,2,c" aria-label="Kette a, dann b; grün die Summe"></svg><svg class="mini gross" data-fenster="-1.5,6.5,-5.5,4.5" data-pfeile="0,0,3,-1,a,a;3,-1,1,-4,b,−b;0,0,1,-4,c" aria-label="Kette a, dann minus b; grün die Differenz"></svg>'),
     mini('<svg class="mini gross" data-fenster="-1.5,6.5,-5.5,4.5" data-pfeile="0,0,3,-1,a,a,-1;0,0,2,3,b,b" aria-label="Die Pfeile a und b aus dem Ursprung"></svg>')),
    ('2d', 2, r'Sind die beiden Vektoren kollinear? Gib, wenn ja, den Faktor an. (i) \(\begin{pmatrix} 6 \\ -9 \end{pmatrix}\) und \(\begin{pmatrix} -4 \\ 6 \end{pmatrix}\); (ii) \(\begin{pmatrix} 2 \\ 5 \end{pmatrix}\) und \(\begin{pmatrix} 6 \\ 14 \end{pmatrix}\); (iii) \(\begin{pmatrix} 1 \\ -2 \\ 3 \end{pmatrix}\) und \(\begin{pmatrix} -3 \\ 6 \\ -9 \end{pmatrix}\)',
     r'<p>(i) Ja: \(-4 = -\tfrac{2}{3} \cdot 6\) und \(6 = -\tfrac{2}{3} \cdot (-9)\) — derselbe Faktor \(s = -\tfrac{2}{3}\).</p><p>(ii) Nein: Oben wäre der Faktor \(3\), unten \(\tfrac{14}{5} = 2.8\). Es gibt kein gemeinsames \(s\).</p><p>(iii) Ja: Alle drei Komponenten werden mit \(s = -3\) multipliziert.</p>', ''),
    ('2e', 2, r'Gegeben sind \(A(-2 \mid 5)\) und \(B(6 \mid 1)\). (i) Berechne den Mittelpunkt \(M\) der Strecke \(AB\). (ii) Der Punkt \(P\) liegt auf der Strecke \(AB\), ein Viertel des Wegs von \(A\) nach \(B\). Berechne \(P\).',
     r'<p>(i) \(\vec{r}_M = \tfrac{1}{2}\left(\begin{pmatrix} -2 \\ 5 \end{pmatrix} + \begin{pmatrix} 6 \\ 1 \end{pmatrix}\right) = \tfrac{1}{2}\begin{pmatrix} 4 \\ 6 \end{pmatrix} = \begin{pmatrix} 2 \\ 3 \end{pmatrix}\), also \(M(2 \mid 3)\).</p><p>(ii) \(\vec{AB} = \begin{pmatrix} 8 \\ -4 \end{pmatrix}\); \(\vec{r}_P = \vec{r}_A + \tfrac{1}{4}\,\vec{AB} = \begin{pmatrix} -2 \\ 5 \end{pmatrix} + \begin{pmatrix} 2 \\ -1 \end{pmatrix} = \begin{pmatrix} 0 \\ 4 \end{pmatrix}\), also \(P(0 \mid 4)\).</p>', ''),
])
k2 = kapitel(2, 'rechnen', 'Addieren, subtrahieren, vervielfachen', 'K1 · K5 · K4', 45,
             r'Du addierst und subtrahierst Vektoren zeichnerisch (Kette, Parallelogramm) und komponentenweise, bildest Gegenvektor und Vielfache und erkennst kollineare Vektoren.',
             ck('addieren', 'Pfeile rechnen: addieren, subtrahieren, vervielfachen'),
             sim2, ck('kontrolle-addieren', 'Pfeile rechnen: Kontrollfragen zum Rechnen mit Vektoren'),
             fest2, [uebung('summe', 'Summe und Differenz'), uebung('kombi', 'Vielfache kombinieren'),
                     uebung('kollinear', 'Kollineare Vektoren')],
             auf2, f'<a href="{TS}#definition">Themenseite 4.3a, Vektoroperationen</a> mit dem <a href="{TS}#anim-addition">Additions-Labor</a>.')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="group" aria-label="Koordinatensystem mit dem Pfeil a aus dem Ursprung und seinen gestrichelten Schritten als rechtwinkliges Dreieck"></svg>
        <label class="sim-schalter"><input type="checkbox" data-s="ev"> Einheitsvektor zeigen</label>
        <label class="sim-schalter"><input type="checkbox" data-s="su"> zweiten Vektor anhängen (Summe)</label>
        <figcaption>Zieh die Spitze von \\(\\vec{{a}}\\). Die gestrichelten Schritte und der Pfeil bilden ein rechtwinkliges Dreieck. {GRIFF}</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Betrag und Einheitsvektor</div>
          <p>Der <b>Betrag</b> \(|\vec{a}|\) ist die Länge des Pfeils. Die Komponenten sind die Katheten, der Pfeil ist die Hypotenuse — Pythagoras:</p>
          <p>\[|\vec{a}| = \sqrt{a_1^2 + a_2^2}\]</p>
          <p>\[\left|\begin{pmatrix} -12 \\ 16 \end{pmatrix}\right| = \sqrt{(-12)^2 + 16^2} = \sqrt{400} = 20\]</p>
          <p>Im Raum kommt das dritte Quadrat dazu (wie bei der Raumdiagonale im Quader): \(|\vec{a}| = \sqrt{a_1^2 + a_2^2 + a_3^2}\), zum Beispiel \(\left|\begin{pmatrix} 4 \\ -4 \\ 7 \end{pmatrix}\right| = \sqrt{16 + 16 + 49} = 9\).</p>
          <p>Ein Betrag ist nie negativ. Null ist er nur beim Nullvektor \(\vec{0}\) — der hat die Länge 0 und keine Richtung.</p>
          <p>Der <b>Abstand</b> zweier Punkte ist der Betrag ihres Verbindungsvektors: \(|\vec{AB}|\).</p>
          <p>Beim Vervielfachen gilt \(|s \cdot \vec{a}| = |s| \cdot |\vec{a}|\): \(-2\vec{a}\) ist doppelt so lang wie \(\vec{a}\).</p>
          <p>Der <b>Einheitsvektor</b> \(\vec{e}_a\) zeigt wie \(\vec{a}\) und hat die Länge 1. Du erhältst ihn, indem du \(\vec{a}\) durch seinen Betrag teilst — das heisst <b>normieren</b>:</p>
          <p>\[\vec{e}_a = \frac{1}{|\vec{a}|} \cdot \vec{a}\]</p>
          <p>Für \(\vec{a} = \begin{pmatrix} -12 \\ 16 \end{pmatrix}\) mit \(|\vec{a}| = 20\):</p>
          <p>\[\vec{e}_a = \frac{1}{20} \cdot \begin{pmatrix} -12 \\ 16 \end{pmatrix} = \begin{pmatrix} -0.6 \\ 0.8 \end{pmatrix}\]</p>
          <p>Ein Vektor der Länge \(L\) in Richtung von \(\vec{a}\) ist \(L \cdot \vec{e}_a\); in die Gegenrichtung zeigt \(-L \cdot \vec{e}_a\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufige Fehler</div>
          <p><b>Beträge addiert statt Vektoren.</b> Im Allgemeinen ist \(|\vec{a} + \vec{b}| \neq |\vec{a}| + |\vec{b}|\). Für \(\vec{a} = \begin{pmatrix} 4 \\ 3 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} 4 \\ -3 \end{pmatrix}\) sind beide Beträge \(5\), zusammen \(10\). Die Summe \(\begin{pmatrix} 8 \\ 0 \end{pmatrix}\) hat aber den Betrag \(8\): Der direkte Weg ist kürzer als der Umweg. Gleich sind die beiden Werte nur, wenn \(\vec{a}\) und \(\vec{b}\) in dieselbe Richtung zeigen (oder einer der beiden der Nullvektor ist).</p>
          <p><b>Vorzeichen beim Quadrieren.</b> \((-12)^2 = 144\), nicht \(-144\). Tippst du in den Rechner, gehört die negative Zahl in Klammern.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 3, r'Berechne den Betrag ohne Rechner; lass eine Wurzel stehen, wenn sie nicht aufgeht. (i) \(\begin{pmatrix} -12 \\ 5 \end{pmatrix}\); (ii) \(\begin{pmatrix} 2 \\ -6 \end{pmatrix}\); (iii) \(\begin{pmatrix} 1 \\ -4 \\ 8 \end{pmatrix}\)',
     r'<p>(i) \(\sqrt{(-12)^2 + 5^2} = \sqrt{169} = 13\)</p><p>(ii) \(\sqrt{2^2 + (-6)^2} = \sqrt{40} = 2\sqrt{10}\) (mit Rechner \(\approx 6.32\))</p><p>(iii) \(\sqrt{1^2 + (-4)^2 + 8^2} = \sqrt{81} = 9\)</p>', ''),
    ('3b', 3, r'Das Dreieck \(ABC\) hat die Ecken \(A(1 \mid 1)\), \(B(7 \mid 3)\) und \(C(3 \mid 5)\). (i) Berechne die drei Seitenlängen (Wurzeln stehen lassen). (ii) Ist das Dreieck gleichschenklig? (iii) Ist es rechtwinklig? Begründe mit den Seitenlängen.',
     r'<p>(i) \(\vec{AB} = \begin{pmatrix} 6 \\ 2 \end{pmatrix}\), \(|\vec{AB}| = \sqrt{40}\); \(\vec{BC} = \begin{pmatrix} -4 \\ 2 \end{pmatrix}\), \(|\vec{BC}| = \sqrt{20}\); \(\vec{AC} = \begin{pmatrix} 2 \\ 4 \end{pmatrix}\), \(|\vec{AC}| = \sqrt{20}\).</p><p>(ii) Ja: \(|\vec{BC}| = |\vec{AC}|\). Die Schenkel treffen sich in \(C\).</p><p>(iii) Ja: \(20 + 20 = 40\), also \(|\vec{AC}|^2 + |\vec{BC}|^2 = |\vec{AB}|^2\). Nach der Umkehrung des Satzes von Pythagoras liegt der rechte Winkel bei \(C\), gegenüber der längsten Seite.</p>', ''),
    ('3c', 3, r'Gegeben ist \(\vec{a} = \begin{pmatrix} -15 \\ 8 \end{pmatrix}\). (i) Berechne \(|\vec{a}|\). (ii) Gib den Einheitsvektor \(\vec{e}_a\) an, exakt und auf zwei Dezimalen. (iii) Welcher Vektor hat die Länge \(34\) und zeigt in die Gegenrichtung von \(\vec{a}\)?',
     r'<p>(i) \(|\vec{a}| = \sqrt{225 + 64} = \sqrt{289} = 17\)</p><p>(ii) \(\vec{e}_a = \dfrac{1}{17} \cdot \begin{pmatrix} -15 \\ 8 \end{pmatrix} = \begin{pmatrix} -\frac{15}{17} \\ \frac{8}{17} \end{pmatrix} \approx \begin{pmatrix} -0.88 \\ 0.47 \end{pmatrix}\)</p><p>(iii) \(-34 \cdot \vec{e}_a = -2 \cdot \vec{a} = \begin{pmatrix} 30 \\ -16 \end{pmatrix}\). Probe: \(\sqrt{900 + 256} = \sqrt{1156} = 34\).</p>', ''),
    ('3d', 2, r'Der Vektor \(\vec{a} = \begin{pmatrix} k \\ 24 \end{pmatrix}\) hat den Betrag \(26\). Bestimme alle möglichen Werte von \(k\).',
     r'<p>\(\sqrt{k^2 + 576} = 26\) gibt \(k^2 + 576 = 676\), also \(k^2 = 100\).</p><p>\(k = 10\) oder \(k = -10\): zwei Pfeile, spiegelbildlich zur \(y\)-Achse, beide gleich lang.</p>', ''),
    ('3e', 2, r'Gegeben sind \(\vec{a} = \begin{pmatrix} 1 \\ 2 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} 3 \\ -1 \end{pmatrix}\). (i) Zeig mit einer Rechnung auf zwei Dezimalen, dass \(|\vec{a} + \vec{b}|\) kleiner ist als \(|\vec{a}| + |\vec{b}|\). (ii) Warum kann \(|\vec{a} + \vec{b}|\) nie grösser sein als \(|\vec{a}| + |\vec{b}|\)? Begründe am Bild der Kette.',
     r'<p>(i) \(|\vec{a}| = \sqrt{5} \approx 2.24\), \(|\vec{b}| = \sqrt{10} \approx 3.16\), zusammen \(\approx 5.40\). \(\vec{a} + \vec{b} = \begin{pmatrix} 4 \\ 1 \end{pmatrix}\) mit \(|\vec{a} + \vec{b}| = \sqrt{17} \approx 4.12\).</p><p>(ii) Die Kette aus \(\vec{a}\) und \(\vec{b}\) und der Summenpfeil bilden ein Dreieck. Der Summenpfeil ist der direkte Weg vom Fuss zur Spitze, die Kette ein Umweg — und der direkte Weg ist nie länger. Gleich lang sind beide nur, wenn beide Pfeile in dieselbe Richtung zeigen, die Kette also ohne Knick und ohne Umkehr weiterläuft (oder wenn einer der Pfeile der Nullvektor ist).</p>', ''),
])
k3 = kapitel(3, 'betrag', 'Betrag und Einheitsvektor', 'K4 · K1', 40,
             r'Du berechnest die Länge eines Vektors mit dem Satz von Pythagoras, in der Ebene und im Raum, bestimmst Abstände und normierst einen Vektor zum Einheitsvektor.',
             ck('betrag', 'Pfeile rechnen: Betrag und Einheitsvektor'),
             sim3, ck('kontrolle-betrag', 'Pfeile rechnen: Kontrollfragen zu Betrag und Einheitsvektor'),
             fest3, [uebung('betrag', 'Betrag eines Vektors'), uebung('abstand', 'Abstand zweier Punkte'),
                     uebung('laenge', 'Vektor mit vorgegebener Länge')],
             auf3, f'<a href="{TS}#definition">Themenseite 4.3a, Betrag</a> und <a href="{TS}#theorie">Einheitsvektor und Normieren</a>. Der Satz von Pythagoras von Grund auf: Leitprogramm <a href="dreiecke.html#k4">Dreiecke, Kapitel 4</a>; die Raumdiagonale: <a href="raumgeometrie-grundlagen.html#k3">Raumgeometrie: Grundlagen, Kapitel 3</a>.')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Koordinatensystem mit einem Pfeil aus dem Ursprung; ein Bogen zeigt seinen Winkel gegen die positive x-Achse, gestrichelt die beiden Komponenten"></svg>
        <label class="sim-schalter"><input type="checkbox" data-s="rw"> Rechnerwert \\(\\arctan\\dfrac{{a_2}}{{a_1}}\\) zeigen</label>
        <div class="sl-row">
          {regler('s4', 'r', 'r', 0, 8, 0.5, 4, 'blau')}
          {regler('s4', 'p', 'φ', 0, 355, 5, 30, 'orange')}
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Polarform \((r;\ \varphi)\)</div>
          <p>Ein Vektor der Ebene lässt sich auch durch seinen <b>Betrag</b> \(r = |\vec{a}|\) und seinen <b>Winkel</b> \(\varphi\) angeben. \(\varphi\) wird von der positiven \(x\)-Achse aus gegen den Uhrzeigersinn gemessen, in Grad, mit <span class="nb">\(0^\circ \leq \varphi \lt 360^\circ\).</span></p>
          <p><b>Von der Polarform zu den Komponenten</b> — wie am Einheitskreis, mit \(r\) gestreckt:</p>
          <p>\[a_1 = r \cdot \cos\varphi, \qquad a_2 = r \cdot \sin\varphi\]</p>
          <p>Beispiel \((4;\ 150^\circ)\): \(a_1 = 4 \cdot \cos 150^\circ \approx -3.46\) und \(a_2 = 4 \cdot \sin 150^\circ = 2\). Die Vorzeichen liefern Cosinus und Sinus selbst.</p>
          <p><b>Von den Komponenten zur Polarform:</b></p>
          <ol class="schritte">
            <li>\(r = \sqrt{a_1^2 + a_2^2}\)</li>
            <li>Rechnerwert \(\varphi^{\prime} = \arctan\dfrac{a_2}{a_1}\) (Rechner auf Grad). Er liegt immer zwischen \(-90^\circ\) und \(90^\circ\).</li>
            <li><b>Quadrant prüfen</b> — an den Vorzeichen der Komponenten oder mit einer Skizze.</li>
          </ol>
        </div>
        <div class="merk">
          <div class="titel">Vom Rechnerwert zum Winkel</div>
          <div class="tabhuelle">
            <table class="gesetze formen">
              <thead><tr><th>Komponenten</th><th>Quadrant</th><th>\(\varphi =\)</th></tr></thead>
              <tbody>
                <tr><td>\(a_1 \gt 0\), \(a_2 \geq 0\)</td><td class="wort">1.</td><td>\(\varphi^{\prime}\)</td></tr>
                <tr><td>\(a_1 \lt 0\)</td><td class="wort">2. oder 3.</td><td>\(\varphi^{\prime} + 180^\circ\)</td></tr>
                <tr><td>\(a_1 \gt 0\), \(a_2 \lt 0\)</td><td class="wort">4.</td><td>\(\varphi^{\prime} + 360^\circ\)</td></tr>
                <tr><td>\(a_1 = 0\), \(a_2 \gt 0\)</td><td class="wort">nach oben</td><td>\(90^\circ\)</td></tr>
                <tr><td>\(a_1 = 0\), \(a_2 \lt 0\)</td><td class="wort">nach unten</td><td>\(270^\circ\)</td></tr>
              </tbody>
            </table>
          </div>
          <p>Beispiel \(\vec{a} = \begin{pmatrix} -5 \\ -2 \end{pmatrix}\): \(r = \sqrt{29} \approx 5.39\); \(\varphi^{\prime} = \arctan\dfrac{-2}{-5} \approx 21.80^\circ\); \(a_1\) ist negativ, also \(\varphi \approx 21.80^\circ + 180^\circ = 201.80^\circ\).</p>
          <p>Der Nullvektor hat \(r = 0\) und keinen Winkel.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p><b>Den Rechnerwert ungeprüft übernehmen.</b> Für \(\begin{pmatrix} -5 \\ -2 \end{pmatrix}\) und \(\begin{pmatrix} 5 \\ 2 \end{pmatrix}\) ist der Quotient \(\dfrac{a_2}{a_1}\) derselbe, nämlich \(0.4\) — der Rechner kann die beiden Pfeile nicht unterscheiden und zeigt beide Male \(21.80^\circ\). Der erste Pfeil zeigt aber nach links unten. Probe: Rechne aus \(r\) und \(\varphi\) zurück; es müssen die ursprünglichen Komponenten herauskommen, mit den richtigen Vorzeichen.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 13, [
    ('4a', 3, r'Berechne die Komponenten auf zwei Dezimalen. (i) \((8;\ 40^\circ)\); (ii) \((5;\ 200^\circ)\); (iii) \((12;\ 315^\circ)\). Sag vor dem Rechnen, welche Vorzeichen du erwartest.',
     r'<p>(i) 1. Quadrant, beide positiv: \(\begin{pmatrix} 8\cos 40^\circ \\ 8\sin 40^\circ \end{pmatrix} \approx \begin{pmatrix} 6.13 \\ 5.14 \end{pmatrix}\)</p><p>(ii) 3. Quadrant, beide negativ: \(\begin{pmatrix} 5\cos 200^\circ \\ 5\sin 200^\circ \end{pmatrix} \approx \begin{pmatrix} -4.70 \\ -1.71 \end{pmatrix}\)</p><p>(iii) 4. Quadrant, \(a_1\) positiv, \(a_2\) negativ: \(\begin{pmatrix} 12\cos 315^\circ \\ 12\sin 315^\circ \end{pmatrix} \approx \begin{pmatrix} 8.49 \\ -8.49 \end{pmatrix}\)</p>', ''),
    ('4b', 4, r'Schreib in Polarform, \(r\) und \(\varphi\) auf zwei Dezimalen. (i) \(\begin{pmatrix} 7 \\ 3 \end{pmatrix}\); (ii) \(\begin{pmatrix} -4 \\ 7 \end{pmatrix}\); (iii) \(\begin{pmatrix} -2 \\ -9 \end{pmatrix}\); (iv) \(\begin{pmatrix} 0 \\ -3.5 \end{pmatrix}\)',
     r'<p>(i) \(r = \sqrt{58} \approx 7.62\); \(\varphi^{\prime} = \arctan\dfrac{3}{7} \approx 23.20^\circ\); 1. Quadrant: \(\varphi \approx 23.20^\circ\).</p><p>(ii) \(r = \sqrt{65} \approx 8.06\); \(\varphi^{\prime} = \arctan\dfrac{7}{-4} \approx -60.26^\circ\); \(a_1 \lt 0\): \(\varphi \approx -60.26^\circ + 180^\circ = 119.74^\circ\).</p><p>(iii) \(r = \sqrt{85} \approx 9.22\); \(\varphi^{\prime} = \arctan\dfrac{-9}{-2} \approx 77.47^\circ\); \(a_1 \lt 0\): \(\varphi \approx 77.47^\circ + 180^\circ = 257.47^\circ\).</p><p>(iv) Der Pfeil zeigt genau nach unten: \(r = 3.5\), \(\varphi = 270^\circ\). Der Quotient \(\dfrac{a_2}{a_1}\) ist hier nicht definiert.</p>', ''),
    ('4c', 2, r'Noah bestimmt den Winkel von \(\vec{a} = \begin{pmatrix} -6 \\ 4 \end{pmatrix}\). Sein Rechner zeigt \(\arctan\dfrac{4}{-6} \approx -33.69^\circ\), und er notiert \(\varphi = -33.69^\circ\). Erkläre, warum das nicht stimmen kann, und gib den richtigen Winkel an.',
     r'<p>\(a_1\) ist negativ und \(a_2\) positiv: Der Pfeil zeigt nach links oben, in den 2. Quadranten. \(-33.69^\circ\) zeigt aber nach rechts unten — das ist die Richtung von \(\begin{pmatrix} 6 \\ -4 \end{pmatrix}\), denn dieser Vektor hat denselben Quotienten.</p><p>Richtig: \(\varphi \approx -33.69^\circ + 180^\circ = 146.31^\circ\). Probe: \(r = \sqrt{52} \approx 7.21\) und \(7.21 \cdot \cos 146.31^\circ \approx -6.00\), \(7.21 \cdot \sin 146.31^\circ \approx 4.00\).</p>', ''),
    ('4d', 4, r'An einem Punkt greifen zwei Kräfte an, gegeben in Polarform: \(\vec{F}_1 = (40\,\text{N};\ 30^\circ)\) und \(\vec{F}_2 = (25\,\text{N};\ 140^\circ)\). (i) Berechne die Komponenten beider Kräfte. (ii) Kräfte am selben Punkt addieren sich wie Vektoren. Berechne die resultierende Kraft \(\vec{F} = \vec{F}_1 + \vec{F}_2\) in Komponenten. (iii) Gib \(\vec{F}\) in Polarform an. (iv) Warum darfst du nicht einfach \(40\,\text{N} + 25\,\text{N}\) und \(30^\circ + 140^\circ\) rechnen?',
     r'<p>(i) \(\vec{F}_1 \approx \begin{pmatrix} 34.64 \\ 20.00 \end{pmatrix}\text{N}\), \(\vec{F}_2 \approx \begin{pmatrix} -19.15 \\ 16.07 \end{pmatrix}\text{N}\)</p><p>(ii) \(\vec{F} \approx \begin{pmatrix} 34.64 - 19.15 \\ 20.00 + 16.07 \end{pmatrix}\text{N} = \begin{pmatrix} 15.49 \\ 36.07 \end{pmatrix}\text{N}\)</p><p>(iii) \(r \approx \sqrt{15.49^2 + 36.07^2} \approx 39.26\,\text{N}\); \(\varphi^{\prime} = \arctan\dfrac{36.07}{15.49} \approx 66.76^\circ\); 1. Quadrant, also \(\vec{F} \approx (39.26\,\text{N};\ 66.76^\circ)\).</p><p>(iv) Addiert werden Vektoren Zeile für Zeile — das geht nur mit Komponenten. Die Kräfte zeigen in verschiedene Richtungen, darum ist die Resultierende mit \(39.26\,\text{N}\) deutlich kleiner als \(65\,\text{N}\); und die Resultierende muss zwischen den beiden Kräften liegen, also zwischen \(30^\circ\) und \(140^\circ\) — \(170^\circ\) liegt ausserhalb.</p>', ''),
])
k4 = kapitel(4, 'polarform', 'Polarform und Komponenten', 'K2', 45,
             r'Du rechnest zwischen Polarform \((r;\ \varphi)\) und Komponenten um — in beide Richtungen — und prüfst beim Winkel den Quadranten, statt dem Rechnerwert blind zu trauen.',
             ck('polarform', 'Pfeile rechnen: Polarform und Komponenten'),
             sim4, ck('kontrolle-polarform', 'Pfeile rechnen: Kontrollfragen zur Polarform'),
             fest4, [uebung('polar-komp', 'Von der Polarform zu den Komponenten'), uebung('komp-polar', 'Von den Komponenten zur Polarform'),
                     uebung('quadrant', 'Rechnerwert und Quadrant')],
             auf4, f'<a href="{TS}#typen">Themenseite 4.3a, Polarform</a> mit der Animation <a href="{TS}#anim-polarform">Polarform und Komponenten</a>. Sinus und Cosinus für Winkel über \\(90^\\circ\\): Leitprogramm <a href="einheitskreis.html#k1">Einheitskreis, Kapitel 1</a>.')

# ------------------------------------------------------------------ Kapitel 5
sim5 = f'''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Koordinatensystem mit den Richtungen a (blau) und b (orange), dem Ziel c (grün) und der Kette aus s mal a und t mal b"></svg>
        <label class="hilfs-schalter"><input type="checkbox"> Hilfslinien zeigen: Parallelen zu \\(\\vec{{a}}\\) und \\(\\vec{{b}}\\) durch die Spitze von \\(\\vec{{c}}\\)</label>
        <div class="sl-row">
          {regler('s5', 's', 's', -3, 3, 0.5, 1, 'blau')}
          {regler('s5', 't', 't', -3, 3, 0.5, 1, 'orange')}
        </div>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Linearkombination und Zerlegung</div>
          <p>Eine <b>Linearkombination</b> von \(\vec{a}\) und \(\vec{b}\) ist eine Summe von Vielfachen: \(\vec{c} = s \cdot \vec{a} + t \cdot \vec{b}\). Im Bild: \(s\)-mal den Pfeil \(\vec{a}\) gehen, dann \(t\)-mal den Pfeil \(\vec{b}\).</p>
          <p>Umgekehrt heisst es <b>zerlegen</b>: Gegeben sind \(\vec{c}\) und die beiden Richtungen, gesucht sind \(s\) und \(t\).</p>
          <p><b>Zeichnerisch:</b> Alle drei Pfeile im selben Punkt beginnen lassen. Durch die Spitze von \(\vec{c}\) die Parallele zu \(\vec{a}\) und die Parallele zu \(\vec{b}\) zeichnen. Es entsteht ein Parallelogramm; seine Seiten sind \(s \cdot \vec{a}\) und \(t \cdot \vec{b}\).</p>
          <p><b>Rechnerisch:</b> Jede Zeile gibt eine Gleichung. Für \(\vec{a} = \begin{pmatrix} 3 \\ 1 \end{pmatrix}\), \(\vec{b} = \begin{pmatrix} -1 \\ 2 \end{pmatrix}\) und \(\vec{c} = \begin{pmatrix} 7 \\ 7 \end{pmatrix}\):</p>
          <p>\[s \cdot \begin{pmatrix} 3 \\ 1 \end{pmatrix} + t \cdot \begin{pmatrix} -1 \\ 2 \end{pmatrix} = \begin{pmatrix} 7 \\ 7 \end{pmatrix}\]</p>
          <p>Oben und unten je für sich gelesen:</p>
          <p>\[\begin{aligned} 3s - t &= 7 \\ s + 2t &= 7 \end{aligned}\]</p>
          <p>Das Gleichungssystem hat die Lösung \(s = 3\), \(t = 2\). Probe: \(3 \cdot 3 - 2 = 7\) und \(3 + 2 \cdot 2 = 7\).</p>
          <p>Sind \(\vec{a}\) und \(\vec{b}\) <b>nicht kollinear</b>, lässt sich jeder Vektor der Ebene so zerlegen — auf genau eine Art. Sind sie kollinear, erreichst du nur Vielfache von \(\vec{a}\), also nur Pfeile auf einer Geraden durch den Ursprung.</p>
          <p>Dann gibt es zwei Fälle. Liegt \(\vec{c}\) <b>neben</b> dieser Geraden, gibt es <b>keine</b> Zerlegung. Liegt \(\vec{c}\) <b>auf</b> ihr, gibt es <b>unendlich viele</b>: Für \(\vec{a} = \begin{pmatrix} 3 \\ 2 \end{pmatrix}\), \(\vec{b} = \begin{pmatrix} 6 \\ 4 \end{pmatrix}\) und \(\vec{c} = \begin{pmatrix} 15 \\ 10 \end{pmatrix}\) ist \(\vec{c} = 5\vec{a} + 0\vec{b} = 3\vec{a} + 1\vec{b} = 1\vec{a} + 2\vec{b} = \dots\) — jedes \(\vec{b}\) mehr ersetzt zwei \(\vec{a}\), denn \(\vec{b} = 2\vec{a}\).</p>
          <p>Die Komponenten selbst sind eine Zerlegung: Mit den Einheitsvektoren \(\vec{e}_1 = \begin{pmatrix} 1 \\ 0 \end{pmatrix}\) und \(\vec{e}_2 = \begin{pmatrix} 0 \\ 1 \end{pmatrix}\) in Achsenrichtung ist \(\vec{a} = a_1 \cdot \vec{e}_1 + a_2 \cdot \vec{e}_2\).</p>
          <p><b>Anwendung:</b> Geschwindigkeiten und Kräfte überlagern sich wie Vektoren. Ein Boot mit Eigengeschwindigkeit \(\vec{v}\) in einer Strömung \(\vec{w}\) bewegt sich über Grund mit \(\vec{v} + \vec{w}\); zwei Kräfte am selben Punkt wirken wie ihre Summe, die resultierende Kraft.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p><b>Die Gleichungen falsch gelesen.</b> Eine Gleichung entsteht aus einer <b>Zeile</b>, nicht aus einem Vektor: Die erste nimmt die oberen Komponenten von \(\vec{a}\), \(\vec{b}\) und \(\vec{c}\), also \(3s - t = 7\) — nicht \(3s + 1t\) aus den beiden Zahlen von \(\vec{a}\). Die Probe in <b>beiden</b> Zeilen deckt den Fehler auf.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 14, [
    ('5a', 3, r'Gegeben sind \(\vec{a} = \begin{pmatrix} 2 \\ -3 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} 4 \\ 1 \end{pmatrix}\). (i) Berechne \(2\vec{a} + \vec{b}\). (ii) Berechne \(-\vec{a} + 3\vec{b}\). (iii) Schreib \(\vec{a}\) als Linearkombination der Einheitsvektoren \(\vec{e}_1\) und \(\vec{e}_2\).',
     r'<p>(i) \(\begin{pmatrix} 4 \\ -6 \end{pmatrix} + \begin{pmatrix} 4 \\ 1 \end{pmatrix} = \begin{pmatrix} 8 \\ -5 \end{pmatrix}\)</p><p>(ii) \(\begin{pmatrix} -2 \\ 3 \end{pmatrix} + \begin{pmatrix} 12 \\ 3 \end{pmatrix} = \begin{pmatrix} 10 \\ 6 \end{pmatrix}\)</p><p>(iii) \(\vec{a} = 2 \cdot \vec{e}_1 - 3 \cdot \vec{e}_2\)</p>', ''),
    ('5b', 3, r'Zerlege \(\vec{c} = \begin{pmatrix} 1 \\ 8 \end{pmatrix}\) rechnerisch in die Richtungen \(\vec{a} = \begin{pmatrix} 2 \\ 1 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} -1 \\ 2 \end{pmatrix}\). Mach die Probe.',
     r'<p>Zeilenweise: \(2s - t = 1\) und \(s + 2t = 8\).</p><p>Aus der ersten Gleichung \(t = 2s - 1\), eingesetzt: \(s + 4s - 2 = 8\), also \(s = 2\) und \(t = 3\).</p><p>Probe: \(2 \cdot \begin{pmatrix} 2 \\ 1 \end{pmatrix} + 3 \cdot \begin{pmatrix} -1 \\ 2 \end{pmatrix} = \begin{pmatrix} 4 - 3 \\ 2 + 6 \end{pmatrix} = \begin{pmatrix} 1 \\ 8 \end{pmatrix}\).</p>', ''),
    ('5c', 2, r'Das Bild zeigt \(\vec{a}\), \(\vec{b}\) und \(\vec{c}\). Übertrag es auf Häuschenpapier und zerlege \(\vec{c}\) zeichnerisch in die Richtungen von \(\vec{a}\) und \(\vec{b}\). Lies \(s\) und \(t\) ab und prüf mit einer Rechnung.',
     r'<p>Die Parallele zu \(\vec{a}\) durch die Spitze von \(\vec{c}\) trifft die Gerade von \(\vec{b}\) im Punkt \((2 \mid -4)\) — das ist die Spitze von \(2\vec{b}\). Von dort führt einmal \(\vec{a}\) zur Spitze von \(\vec{c}\): \(s = 1\), \(t = 2\).</p><p>Probe: \(1 \cdot \begin{pmatrix} 2 \\ 3 \end{pmatrix} + 2 \cdot \begin{pmatrix} 1 \\ -2 \end{pmatrix} = \begin{pmatrix} 4 \\ -1 \end{pmatrix}\).</p>'
     + mini('<svg class="mini breit" data-fenster="-2.5,7.5,-4.5,3.5" data-linien="4,-1,2,-4;4,-1,2,3" data-pfeile="0,0,4,-1,c,c;0,0,2,-4,b,2b,-1;0,0,2,3,a,a,1" aria-label="Parallelogramm aus 1 mal a und 2 mal b mit c als Diagonale"></svg>'),
     mini('<svg class="mini breit" data-fenster="-2.5,7.5,-4.5,3.5" data-pfeile="0,0,4,-1,c,c;0,0,2,3,a,a,1;0,0,1,-2,b,b,-1" aria-label="Die Pfeile a, b und c aus dem Ursprung"></svg>')),
    ('5d', 3, r'Eine Fähre steuert genau quer zum Fluss, mit der Eigengeschwindigkeit \(\vec{v} = \begin{pmatrix} 0 \\ 2.4 \end{pmatrix}\text{m/s}\). Die Strömung treibt sie mit \(\vec{w} = \begin{pmatrix} 1.0 \\ 0 \end{pmatrix}\text{m/s}\) flussabwärts (die \(x\)-Achse liegt am Ufer). Der Fluss ist \(120\,\text{m}\) breit. (i) Wie schnell ist die Fähre über Grund? (ii) Unter welchem Winkel zum Ufer bewegt sie sich? (iii) Wie lange dauert die Überfahrt, und wie weit wird die Fähre abgetrieben?',
     r'<p>(i) \(\vec{v} + \vec{w} = \begin{pmatrix} 1.0 \\ 2.4 \end{pmatrix}\text{m/s}\), Betrag \(\sqrt{1.0^2 + 2.4^2} = \sqrt{6.76} = 2.6\,\text{m/s}\).</p><p>(ii) \(\varphi = \arctan\dfrac{2.4}{1.0} \approx 67.38^\circ\) (1. Quadrant).</p><p>(iii) Quer zum Fluss zählt nur die \(y\)-Komponente: \(120\,\text{m} : 2.4\,\text{m/s} = 50\,\text{s}\). In dieser Zeit treibt die Strömung die Fähre um \(1.0\,\text{m/s} \cdot 50\,\text{s} = 50\,\text{m}\) ab.</p><p>Probe über den Weg: \(\sqrt{50^2 + 120^2} = 130\,\text{m}\), und \(2.6\,\text{m/s} \cdot 50\,\text{s} = 130\,\text{m}\).</p>', ''),
    ('5e', 3, r'Tim will \(\vec{c} = \begin{pmatrix} 4 \\ 3 \end{pmatrix}\) in die Richtungen \(\vec{a} = \begin{pmatrix} 2 \\ -1 \end{pmatrix}\) und \(\vec{b} = \begin{pmatrix} -6 \\ 3 \end{pmatrix}\) zerlegen und findet keine Lösung. (i) Erkläre ohne Gleichungssystem, warum es keine geben kann. (ii) Mit denselben Richtungen soll nun \(\vec{d} = \begin{pmatrix} -8 \\ 4 \end{pmatrix}\) zerlegt werden. Gib zwei verschiedene Zerlegungen an. Wie viele gibt es?',
     r'<p>(i) \(\vec{b} = -3 \cdot \vec{a}\): Die beiden Richtungen sind kollinear. Jede Linearkombination ist darum selbst ein Vielfaches von \(\vec{a}\), hat also die Form \(\begin{pmatrix} 2k \\ -k \end{pmatrix}\).</p><p>Für \(\vec{c}\) müsste \(2k = 4\) und \(-k = 3\) gelten — \(k = 2\) und \(k = -3\) zugleich. Das geht nicht: \(\vec{c}\) liegt neben der Geraden von \(\vec{a}\).</p><p>(ii) \(\vec{d} = -4 \cdot \vec{a}\) liegt auf dieser Geraden. Zum Beispiel \(\vec{d} = -4\vec{a} + 0\vec{b}\) oder \(\vec{d} = -1\vec{a} + 1\vec{b}\), denn \(\begin{pmatrix} -2 \\ 1 \end{pmatrix} + \begin{pmatrix} -6 \\ 3 \end{pmatrix} = \begin{pmatrix} -8 \\ 4 \end{pmatrix}\). Es gibt unendlich viele: Jedes \(\vec{b}\) mehr gleichst du mit drei \(\vec{a}\) mehr aus <span class="nb">(\(\vec{b} + 3\vec{a} = \vec{0}\)),</span> etwa \(\vec{d} = 2\vec{a} + 2\vec{b}\).</p>', ''),
])
k5 = kapitel(5, 'linearkombination', 'Zerlegen und Linearkombination', 'K3 · K5', 55,
             r'Du zerlegst einen Vektor zeichnerisch und rechnerisch in zwei vorgegebene Richtungen, berechnest Linearkombinationen und überlagerst Geschwindigkeiten und Kräfte.',
             ck('zerlegen', 'Pfeile rechnen: zerlegen in zwei Richtungen'),
             sim5, ck('kontrolle-zerlegen', 'Pfeile rechnen: Kontrollfragen zur Linearkombination'),
             fest5, [uebung('linearkombi', 'In zwei Richtungen zerlegen'), uebung('zerlegbar', 'Geht die Zerlegung?'),
                     uebung('resultierende', 'Geschwindigkeiten und Kräfte überlagern')],
             auf5, f'<a href="{TS}#theorie">Themenseite 4.3a, Linearkombination und Zerlegung</a>, der <a href="{TS}#einstieg">Einstieg mit Boot und Strömung</a> und die Animation <a href="{TS}#anim-fluss">Boot im Fluss</a>. Gleichungssysteme lösen: Leitprogramm <a href="gleichungssysteme.html#k2">Gleichungssysteme, Kapitel 2 und 3</a>.')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 2.3 · 5.2 · 5.3 · 5.4 · SP 4.1</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Punkte im Koordinatensystem, der Satz von Pythagoras, Sinus, Cosinus und Tangens — im rechtwinkligen Dreieck und am Einheitskreis —, ein Gleichungssystem mit zwei Unbekannten und die Raumdiagonale im Quader: Das alles wird hier gebraucht, nicht neu erklärt.</p>
      <p class="komm">Kapitel 1 und 2 gehen ohne Taschenrechner. Ab Kapitel 3 brauchst du ihn für Wurzeln, die nicht aufgehen, und in Kapitel 4 (Polarform) für Sinus, Cosinus und Arkustangens; er muss auf Grad stehen.</p>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Ein rechtwinkliges Dreieck: (i) Die Katheten messen \(8\,\text{cm}\) und \(15\,\text{cm}\). Wie lang ist die Hypotenuse? (ii) Die Hypotenuse misst \(6.5\,\text{cm}\), eine Kathete \(2.5\,\text{cm}\). Wie lang ist die andere Kathete?',
     r'<p>(i) \(\sqrt{8^2 + 15^2} = \sqrt{289} = 17\,\text{cm}\). (ii) \(\sqrt{6.5^2 - 2.5^2} = \sqrt{36} = 6\,\text{cm}\).</p><p class="komm">Falsch? Leitprogramm <a href="dreiecke.html#k4">Dreiecke, Kapitel 4</a></p>', ''),
    ('0b', 2, r'In einem rechtwinkligen Dreieck misst die Hypotenuse \(12\,\text{cm}\), ein spitzer Winkel \(35^\circ\). Berechne die Ankathete und die Gegenkathete dieses Winkels auf zwei Dezimalen.',
     r'<p>Ankathete: \(12 \cdot \cos 35^\circ \approx 9.83\,\text{cm}\). Gegenkathete: \(12 \cdot \sin 35^\circ \approx 6.88\,\text{cm}\).</p><p class="komm">Falsch? Leitprogramm <a href="trigonometrische-berechnungen.html#k1">Trigonometrische Berechnungen, Kapitel 1</a></p>', ''),
    ('0c', 1, r'In einem rechtwinkligen Dreieck misst die Gegenkathete eines Winkels \(5\,\text{cm}\), seine Ankathete \(8\,\text{cm}\). Wie gross ist der Winkel?',
     r'<p>\(\tan\alpha = \dfrac{5}{8}\), also \(\alpha = \arctan\dfrac{5}{8} \approx 32.01^\circ\).</p><p class="komm">Falsch? Leitprogramm <a href="trigonometrische-berechnungen.html#k2">Trigonometrische Berechnungen, Kapitel 2</a></p>', ''),
    ('0d', 2, r'Am Einheitskreis, ohne Rechner: (i) Welche Vorzeichen haben \(\cos 155^\circ\) und \(\sin 155^\circ\)? (ii) Welcher Winkel zwischen \(180^\circ\) und \(270^\circ\) hat denselben Tangens wie \(40^\circ\)?',
     r'<p>(i) \(155^\circ\) liegt im 2. Quadranten: \(\cos 155^\circ\) ist negativ, \(\sin 155^\circ\) positiv. (ii) Der Tangens wiederholt sich nach \(180^\circ\): \(40^\circ + 180^\circ = 220^\circ\).</p><p class="komm">Falsch? Leitprogramm <a href="einheitskreis.html#k1">Einheitskreis, Kapitel 1</a> (Vorzeichen), dazu <a href="einheitskreis.html#k3">Kapitel 3</a> und <a href="einheitskreis.html#k5">Kapitel 5</a></p>', ''),
    ('0e', 2, r'Löse das Gleichungssystem: \(2s + t = 7\) und \(s - 3t = -7\).',
     r'<p>Aus der ersten Gleichung \(t = 7 - 2s\); eingesetzt: \(s - 21 + 6s = -7\), also \(s = 2\) und \(t = 3\). Probe: \(4 + 3 = 7\) und \(2 - 9 = -7\).</p><p class="komm">Falsch? Leitprogramm <a href="gleichungssysteme.html#k2">Gleichungssysteme, Kapitel 2 und 3</a></p>', ''),
    ('0f', 1, r'Ein Quader ist \(2\,\text{cm}\) breit, \(6\,\text{cm}\) tief und \(9\,\text{cm}\) hoch. Wie lang ist seine Raumdiagonale?',
     r'<p>\(\sqrt{2^2 + 6^2 + 9^2} = \sqrt{121} = 11\,\text{cm}\).</p><p class="komm">Falsch? Leitprogramm <a href="raumgeometrie-grundlagen.html#k3">Raumgeometrie: Grundlagen, Kapitel 3</a></p>', ''),
]) + '''
      <div class="merk" style="margin-top:10px">
        <div class="titel">So zählst du deine Punkte</div>
        <p>Vergleich jede Teilantwort mit der Lösung und zähl <b>ganze Punkte</b>:</p>
        <ul>
          <li><b>Mehrere Werte in einer Aufgabe:</b> Alle richtig → volle Punktzahl. Ein Wert falsch → ein Punkt weniger, mindestens 0.</li>
          <li><b>Rechenweg stimmt, Ergebnis nicht</b> (ein Vorzeichen, ein Zahlendreher): die Hälfte der Punkte dieser Teilaufgabe, aufgerundet.</li>
          <li><b>Ansatz fehlt</b> oder die Antwort beantwortet eine andere Frage: 0 Punkte für diese Teilaufgabe.</li>
          <li><b>Andere richtige Schreibweise</b> (Bruch statt Dezimalzahl, exakte Wurzel statt gerundetem Wert): zählt voll.</li>
        </ul>
      </div>
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme zu den falschen Aufgaben, dann Kapitel 1. Ist 0a falsch, zuerst dort nachholen — ohne Pythagoras geht Kapitel 3 nicht. Sind 0b, 0c oder 0d falsch: Kapitel 1 bis 3 kannst du trotzdem beginnen; vor Kapitel 4 (Polarform) müssen Sinus, Cosinus und Tangens sitzen. Ist 0e falsch, fehlt dir in Kapitel 5 das Werkzeug zum Zerlegen. Dieselbe Zählweise gilt für die Aufgaben der Kapitel; sie sind Übung, kein Test — entscheidend ist, ob du den Weg verstanden hast.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/vektoren-komponenten/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.3 · K1–K5</span><span class="zeit">≈ 45 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Rund 45 Minuten. Teil A (G1–G4, 16 Punkte) ohne Taschenrechner: Vektoren definieren, addieren, vervielfachen, normieren und zerlegen verlangt der Lehrplan «auch ohne Hilfsmittel». Teil B (G5 und G6, 9 Punkte) mit Taschenrechner: Polarform und eine Anwendung.<br>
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
          <p>Aufgabe → Kapitel: G1 Pfeil, Verbindungsvektor, Ortsvektor, Abstand → 1 (Teil d: 3); G2 rechnen und zeichnen, kollinear → 2; G3 Betrag und Einheitsvektor → 3; G4 zerlegen → 5; G5 Polarform → 4; G6 Flugzeug im Wind → 4 und 2 (Differenz)</p>
          <p><b>Noch gezielter — nach Fehlerart:</b> Fuss minus Spitze gerechnet oder Punkt und Vektor verwechselt (G1) → Kapitel 1; Faktor nur auf eine Komponente angewendet, Vorzeichen beim Subtrahieren (G2) → Kapitel 2, Übung «Vielfache kombinieren»; kollinear nicht erkannt (G2) → Kapitel 2, Übung «Kollineare Vektoren»; Komponenten addiert statt Pythagoras, Vorzeichen beim Quadrieren, Einheitsvektor ohne Division (G3) → Kapitel 3; Beträge addiert oder subtrahiert statt Vektoren (G3, G6) → Kapitel 3, Simulation mit Summe; Abstand ohne Verbindungsvektor gerechnet (G1) → Kapitel 3, Übung «Abstand zweier Punkte»; Gleichungen aus den falschen Zahlen gebildet oder Probe fehlt (G4) → Kapitel 5; Sinus und Cosinus vertauscht, Rechner nicht auf Grad (G5, G6) → Kapitel 4, Übung «Von der Polarform zu den Komponenten»; Rechnerwert ohne Quadrantenprüfung übernommen (G5) → Kapitel 4, Übung «Rechnerwert und Quadrant».</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/vektorgeometrie.html">Lernpfad 4.3 Zwei- und dreidimensionale Vektorgeometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Vektoren: Begriff und Komponenten, Version 1.0 (27.12.2026). Gebaut aus
     scripts/lp/vektoren-komponenten/seite.py — Änderungen dort, nicht in dieser Datei.

     RLP-BM 2030, Schwerpunktfach 4.3 «Zwei- und dreidimensionale Vektorgeometrie» (Lerngebiet 4,
     Geometrie), Kompetenzen wörtlich (Quelle ../Math-SP.pdf, S. 81; Vermerk «auch ohne Hilfsmittel»
     bei K1, K3, K4; K5 «in numerisch einfachen Fällen ohne, in schwierigen mit Hilfsmitteln»):
       K1  Vektoren definieren, skalieren, addieren, subtrahieren und normieren (auch ohne Hilfsmittel)
       K2  zweidimensionale Vektoren in kartesische Koordinaten und Polarkoordinaten darstellen,
           entsprechende Umrechnung durchführen
       K3  einen Vektor grafisch in vorgeschriebene Richtungen zerlegen und Linearkombinationen
           berechnen (als Übergang zur koordinatenbezogenen Vektorgeometrie) (auch ohne Hilfsmittel)
       K4  die Begriffe der koordinatenbezogenen Vektorrechnung (Richtung, Norm (Länge, Betrag),
           inverser Vektor (Gegenvektor), Ortsvektor, Einheitsvektor) erklären, anwenden und
           visualisieren (auch ohne Hilfsmittel)
       K5  die Operationen (Addition, Subtraktion, Multiplikation mit einem Skalar, Skalarprodukt)
           koordinatenbezogen ausführen und grafisch visualisieren, in numerisch einfachen Fällen
           ohne, in schwierigen mit Hilfsmitteln — hier ohne das Skalarprodukt (Teil 4.3b)
     Die beiden übrigen Kompetenzen von 4.3 (Parametergleichung der Geraden und gegenseitige Lage;
     Längen-, Winkel- und Abstandsprobleme) gehören zu den Teilen 4.3b bis 4.3d.

     Kompetenzmatrix  Kompetenz → Kapitel → Gesamttest:
       K1 → 1 (definieren), 2 (skalieren, addieren, subtrahieren), 3 (normieren, Abstand) → G1, G2, G3, G6 (Differenz)
       K2 → 4 → G5 (beide Richtungen, Quadrant), G6 (Polarform in der Anwendung)
       K3 → 5 → G4 (grafisch zerlegen, rechnerisch mit Probe)
       K4 → 1 (Ortsvektor, Richtung), 2 (Gegenvektor), 3 (Betrag, Einheitsvektor) → G1, G3
       K5 → 2 (Operationen koordinatenbezogen und im Bild), 4 und 5 (Anwendung mit Hilfsmitteln) → G2, G6
     Kein Kapitelziel ohne Kompetenz, keine Kompetenz ohne Kapitel und Testaufgabe.

     Planung (Minuten):
       0  Vorwissen (Vortest, 10 P)                         10
       1  Vektor, Pfeil und Komponenten        K4 K1        40   Clip 2 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 12 (11 P)
       2  Addieren, subtrahieren, vervielfachen K1 K5 K4    45   Tüfteln 9 · Festhalten 6 · Üben 10 · Aufgaben 14 (13 P)
       3  Betrag und Einheitsvektor            K4 K1        40   Tüfteln 8 · Festhalten 5 · Üben 9 · Aufgaben 12 (13 P)
       4  Polarform und Komponenten            K2           45   Tüfteln 8 · Festhalten 7 · Üben 10 · Aufgaben 14 (13 P), mit Rechner
       5  Zerlegen und Linearkombination       K3 K5        55   Tüfteln 9 · Festhalten 8 · Üben 13 · Aufgaben 19 (14 P)
       ✓  Gesamttest (25 P)                                 45
       Summe 280 min — gut sechs Lektionen.

     Abgrenzung. Vorwissen aus den Leitprogrammen Dreiecke (Pythagoras, GF 5.2), Trigonometrische
     Berechnungen (sin, cos, tan im rechtwinkligen Dreieck, GF 5.3), Einheitskreis (Winkel über 90°,
     Vorzeichen, Periode des Tangens, GF 5.4), Gleichungssysteme (GF 2.3) und Raumgeometrie:
     Grundlagen (Raumdiagonale, SP 4.1). Das wird mit einem Satz aufgerufen, nicht neu hergeleitet;
     keine feste Aufgabe von dort kommt hier wieder vor (sperre.py liest ihre Punktepaare mit).
     Zugewinn: der Vektor als Klasse gleich langer, gleich gerichteter Pfeile, Rechnen in Spalten,
     Betrag und Einheitsvektor, Polarform mit Quadrantenprüfung, Zerlegung in zwei Richtungen.
     Kern: Kapitel 1–5. Vertiefung: Mittelpunkt und Teilpunkt (2e), Dreieck prüfen (3b),
     Kräfte in Polarform addieren (4d), kollineare Richtungen (5e).
     Je Kapitel eine Warum-Aufgabe (1d, 2d ii, 3e, 4c, 5e) und eine am Bild (1b, 2c, 5c).
     Weggelassen, weil eigene Leitprogramme: Skalarprodukt, Winkel zwischen Vektoren, Orthogonalität
     (4.3b, skalarprodukt.html); Geraden (4.3c, geraden-im-raum.html); Ebenen (4.3d, ebenen-im-raum.html).
     Der Schwerpunkt eines Dreiecks (Themenseite A6) ist weggelassen: Er ist dort eine einzelne
     Aufgabe ohne Herleitung. Zwei und drei Dimensionen wie auf der Themenseite: Operationen,
     Verbindungsvektor und Betrag auch im Raum; Polarform und Zerlegung nur in der Ebene.

     Konventionen wie Themenseite SP 4.3a: Vektor mit Pfeil, Komponenten a₁, a₂, a₃; Punkt A(x | y);
     Ortsvektor r_A, Verbindungsvektor AB = r_B − r_A; Betrag |a|; Nullvektor 0 mit Pfeil; Gegenvektor −a;
     Einheitsvektor e_a, e₁, e₂; Polarform (r; φ) mit 0° ≤ φ < 360°; Linearkombination c = s·a + t·b.
     Abweichungen von der Themenseite, bewusst:
       · Spalten stehen hier überall als pmatrix (runde Klammern), auch im Fliesstext. Die Themenseite
         setzt im Fliesstext \\binom und abgesetzt pmatrix; \\binom kann keine drei Zeilen.
       · Die Summe ist hier grün, nicht violett: Die Clips (Theme begreifbar-schlicht) haben kein
         Violett, und eine Farbe soll in Clip und Seite dasselbe bedeuten.
       · Der Winkel wird immer gegen die positive x-Achse gemessen. Die Themenseite misst ihn in der
         Boot-Animation «zur Querrichtung»; die Fähre in 5d legt darum die x-Achse ans Ufer.
       · «Kräfteparallelogramm» steht hier nur bei Kräften, nicht bei Geschwindigkeiten.
     Rechner: keine Tastenfolge. Kein Clip belegt die Polar-Umrechnung des TI-30X Pro MathPrint
     (clips/g5-3-ti30x-dms.json nennt das Menü R-nach-P nur beim Namen); darum steht hier nur
     «Rechner auf Grad» und der Weg über arctan mit Quadrantenprüfung.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip
     mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen.
     Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/vektoren-komponenten/*.tex). Verfahren: HOWTO-leitprogramme.md. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Vektoren: Begriff und Komponenten</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 280 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.3a</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Vektor und Pfeil</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Rechnen mit Vektoren</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Betrag, Einheitsvektor</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Polarform</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Zerlegen</span></a></li>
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
          <li><b>② Tüfteln:</b> Aufgaben in der Animation lösen — sie zeigt ✓, wenn es stimmt. Pfeile ziehst du mit der Maus oder dem Finger am runden Griff.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen. Vektoren gibst du als Spalte ein: je Komponente ein Feld.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen nach Lehrplan</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach 4.3, Zwei- und dreidimensionale Vektorgeometrie (Wortlaut des Lehrplans)</p>
        <ul>
          <li><b>K1</b> Vektoren definieren, skalieren, addieren, subtrahieren und normieren <span class="ohm">auch ohne Hilfsmittel</span></li>
          <li><b>K2</b> zweidimensionale Vektoren in kartesische Koordinaten und Polarkoordinaten darstellen, entsprechende Umrechnung durchführen</li>
          <li><b>K3</b> einen Vektor grafisch in vorgeschriebene Richtungen zerlegen und Linearkombinationen berechnen (als Übergang zur koordinatenbezogenen Vektorgeometrie) <span class="ohm">auch ohne Hilfsmittel</span></li>
          <li><b>K4</b> die Begriffe der koordinatenbezogenen Vektorrechnung (Richtung, Norm (Länge, Betrag), inverser Vektor (Gegenvektor), Ortsvektor, Einheitsvektor) erklären, anwenden und visualisieren <span class="ohm">auch ohne Hilfsmittel</span></li>
          <li><b>K5</b> die Operationen (Addition, Subtraktion, Multiplikation mit einem Skalar, Skalarprodukt) koordinatenbezogen ausführen und grafisch visualisieren, in numerisch einfachen Fällen ohne, in schwierigen mit Hilfsmitteln</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in eigenen Leitprogrammen: das Skalarprodukt aus K5 und die Winkel zwischen Vektoren (Skalarprodukt, 4.3b), die Parametergleichung der Geraden (Geraden im Raum, 4.3c) und die Ebenen (Ebenen im Raum, 4.3d) — dazu gehören die beiden übrigen Kompetenzen des Lehrplans zu 4.3.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Vektoren: Begriff und Komponenten · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 45 · K3 40 · K4 45 · K5 55 · Gesamttest 45 = 280 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
js = open(SP + 'seite.js').read()
assert '[/*FEST*/]' in js
assert len(FEST) == len(set(FEST)), 'FEST enthält Dubletten'
js = js.replace('[/*FEST*/]', '[' + ', '.join("'%s'" % k for k in FEST) + ']')
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(FEST), 'gesperrte Schlüssel')
