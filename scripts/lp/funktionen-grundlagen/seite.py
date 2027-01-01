"""Baut leitprogramme/funktionen-grundlagen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/funktionen-grundlagen/seite.py

Liest Kopf (inkl. <style>) und Grundskript (Thema, Clip-Karten, Tests, Fortschritt) aus der
bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf gibt es die Seite noch nicht — dann kommen Kopf, Grundskript und Fuss aus
leitprogramme/lineare-funktionen.html, mit eigenem Titel und eigenen localStorage-
Schlüsseln (HOWTO-leitprogramme §5). Danach ist die eigene Seite die Quelle, damit der
SEO-Block von scripts/build-seo.py erhalten bleibt.
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und
python3 scripts/build-seo.py. Siehe README.md.
"""
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/funktionen-grundlagen.html'
CSS_MARKE = '\n/* ════════ Funktionen: Grundlagen'
JS_MARKE = '<script>\n/* Leitprogramm Funktionen: Grundlagen — Simulationen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-funktionen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Lineare Funktionen</title>',
                      '<title>Leitprogramm Funktionen: Grundlagen</title>')
    alt = alt.replace('lp-linfunktionen-', 'lp-funktionengrundlagen-')
    alt = alt.replace('\n/* ════════ Lineare Funktionen', CSS_MARKE)
    alt = alt.replace('<script>\n/* Leitprogramm Lineare Funktionen — Simulationen', JS_MARKE)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(CSS_MARKE)]
i = alt.index('<script>\n  window.MathJax')
basis = alt[i:alt.index(JS_MARKE)]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken; nach dem Bau
# `python3 scripts/build-seo.py` laufen lassen.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S) if not os.path.exists(ZIEL) else fuss

CSS = CSS_MARKE + ''' (24.12.2026) — Kapitelmuster wie Lineare Funktionen ════════
   Das Grundgerüst (Leiste, Übungen, Minigrafen, Festhalten, PDF-Weg) ist dasselbe wie im
   Leitprogramm Lineare Funktionen. Eigen sind die Farben der Bausteine und die Wertetabelle
   in Simulation 2. */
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
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:11px}
.hilfs-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.ohne-hilfslinien .hilfslinie{display:none}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe input:disabled{opacity:.35}
.sl-grp.akz-grau{--akz:var(--tinte-2)}
.sim input[type=range]:disabled{opacity:.4}
/* Farben im ganzen Leitprogramm: blau = die Funktion und ihr Graph, orange = Argument,
   Stelle x und Definitionsmenge, grün = Funktionswert y und Wertemenge (auch die
   Waagrechte y = c), rot = Gegenbeispiel (keine Funktion), Tinte = zweite Funktion und
   gegebene Punkte. Dieselben Farben tragen die Clips (farbe 1/2/3/4/5) und die Regler. */
.sim .kurve.g2,svg.mini .kurve.g2{stroke:var(--tinte-2)}
.sim .kurve.keine,svg.mini .kurve.keine{stroke:var(--rot)}
.sim .kurve.blass{opacity:.3}
.sim .normal{stroke-dasharray:5 4}
.sim .lot{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:3 3;fill:none}
.sim .stelle{stroke:var(--orange);stroke-width:2.2;fill:none}
.sim .hoehe{stroke:var(--gruen);stroke-width:2.2;fill:none}
.sim .dbalken{stroke:var(--orange);stroke-width:6;opacity:.85}
.sim .wbalken{stroke:var(--gruen);stroke-width:6;opacity:.85}
/* Intervallgrenzen im Bild als eckige Klammer, wie in der Schreibweise (STYLEGUIDE §2.7) */
.sim .dklammer{stroke:var(--orange);stroke-width:2.4;fill:none}
.sim .wklammer{stroke:var(--gruen);stroke-width:2.4;fill:none}
.p-x{fill:var(--orange)} .p-y{fill:var(--gruen)} .p-pkt{fill:var(--tinte)} .p-f{fill:var(--blau)} .p-rot{fill:var(--rot)}
.p-m{fill:var(--tinte-2);font-weight:600}
svg.mini .p-pkt{fill:var(--tinte)} svg.mini .p-f{fill:var(--blau)}
svg.mini .stueck{fill:none;stroke:var(--blau);stroke-width:2.2;stroke-linejoin:round}
.mini-reihe svg.mini{background:var(--karte)}
.sim-formel .teil{color:var(--tinte-2)}
.sim-formel .tx-rot{color:var(--rot)}
table.werttab{margin:8px auto 4px;border-collapse:collapse;font-family:var(--mono);font-size:.9rem}
table.werttab th,table.werttab td{padding:3px 12px;border-bottom:1px solid var(--linie);text-align:right}
table.werttab th{font-family:var(--sans);font-size:.76rem;font-weight:700;color:var(--tinte-2)}
table.werttab td:first-child,table.werttab th:first-child{color:var(--orange)}
table.werttab td:nth-child(2){color:var(--gruen)}
table.werttab td:nth-child(3){color:var(--tinte-2)}
table.werttab tr.aus td{color:var(--tinte-2);opacity:.55}
.werttab-hinweis{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2)}
/* Die Zeile über dem Bild behält ihre Höhe, damit Bild und Regler beim Ziehen nicht springen
   (gemessen: höchstens zwei Zeilen ab 520 px, drei darunter; Simulation 5 eine mehr). */
#sim1 .sim-formel,#sim3 .sim-formel,#sim4 .sim-formel{min-height:64px}
#sim5 .sim-formel{min-height:90px}
.werttab-hinweis{min-height:1.3em}
@media(max-width:520px){#sim1 .sim-formel,#sim3 .sim-formel,#sim4 .sim-formel{min-height:90px} #sim5 .sim-formel{min-height:142px}
  .werttab-hinweis{min-height:2.7em}}
@media(max-width:380px){#sim2 .sim-formel>span:first-child{display:block;min-height:47px}}
.sim .sl-row{flex-wrap:wrap}
#sim2 .sl-row,#sim2 .hilfs-schalter{margin-bottom:8px}
.tabstueck{display:inline-block;white-space:nowrap;margin:6px 18px 4px 0;vertical-align:top}
.rechnerweg{margin:10px 0 0;padding:10px 14px;border:1px solid var(--linie);border-radius:9px;background:var(--karte);font-family:var(--sans);font-size:.92rem}
.rechnerweg .titel{font-weight:700;margin-bottom:4px}
.rechnerweg ol{margin:6px 0 0;padding-left:1.3em}
.rechnerweg li{margin:5px 0}
/* Ein Punkt direkt hinter einer Formel landet sonst allein auf der naechsten Zeile. */
.nb{white-space:nowrap}
'''


def clipkarte(datei, titel, zeit):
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
          {'<svg class="mini gross ue-bild" role="img" aria-label="Graph zur Aufgabe"></svg>' if bild else ''}
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Zahlen</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def regler(name, var, label, mn, mx, st, val, akz, namen=None):
    return (f'<div class="sl-grp akz-{akz}"><label for="{name}-{var}"><span class="var">{label}</span></label>'
            f'<input type="range" id="{name}-{var}" data-p="{var}" min="{mn}" max="{mx}" step="{st}" value="{val}"'
            + (f' data-namen="{namen}"' if namen else '') + '>'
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 3.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../grundlagen/g3-1-grundlagen.html'
# Laufzeiten der Clips ohne Nachlauf — nach der Vertonung aus den Drehbüchern nachgeführt
# (README.md, «Laufzeiten»).
ZEIT = {
    'zuordnung': '1:13', 'kontrolle-zuordnung': '1:02',
    'darstellungen': '1:43', 'kontrolle-darstellungen': '0:59',
    'definitionsmenge': '1:25', 'kontrolle-definitionsmenge': '1:03',
    'gleichung-sehen': '1:24', 'kontrolle-gleichung-sehen': '1:05',
    'schnittpunkte': '1:25', 'kontrolle-schnittpunkte': '1:01',
}


RECHNERCLIP = clipkarte('g3-1-ti30x-wertetabelle', 'Funktionen: die Wertetabelle vom Rechner füllen lassen', '1:22')


def ck(name, titel):
    return ('g3-1-lp-' + name, titel, ZEIT[name])


# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Vier Kurven zur Auswahl, dazu eine verschiebbare Senkrechte, die ihre Schnittpunkte mit der Kurve zeigt"></svg>
        <div class="sl-row">
          {regler('s1', 'k', 'Kurve', 1, 4, 1, 1, 'blau', 'A,B,C,D')}
          {regler('s1', 'x', 'x', -6, 6, 0.5, 1, 'orange')}
        </div>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Funktion</div>
          <p>Eine <b>Funktion</b> \(f\) ordnet jedem \(x\) aus ihrer Definitionsmenge <b>genau einen</b> Wert \(y\) zu.</p>
          <p>\(x\) heisst <b>Argument</b> oder Stelle, \(y = f(x)\) heisst <b>Funktionswert</b>. \(f(2) = -1\) liest sich «\(f\) von \(2\) ist \(-1\)»: An der Stelle \(2\) hat \(f\) den Wert <span class="nb">\(-1\);</span> der Punkt \((2 \mid -1)\) liegt auf dem Graphen.</p>
          <p><b>Einsetzen:</b> Für jedes \(x\) im Term die Zahl schreiben — negative Zahlen in Klammern: \(f(-2) = (-2)^2 - 5 = -1\).</p>
          <p><b>Am Graphen:</b> Trifft jede Senkrechte die Kurve höchstens einmal, ist sie der Graph einer Funktion. Trifft auch nur <em>eine</em> Senkrechte sie mehr als einmal, ist sie es nicht — darum ist auch eine senkrechte Gerade kein Funktionsgraph.</p>
          <p><b>Punktprobe:</b> Ein Punkt \((a \mid b)\) liegt genau dann auf dem Graphen, wenn \(f(a) = b\) ist — einsetzen und vergleichen.</p>
          <p><b>In der Tabelle:</b> Jedes \(x\) kommt nur mit einem \(y\) vor. Dasselbe \(y\) bei verschiedenen \(x\) ist erlaubt.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(f(x)\) ist kein Produkt «\(f\) mal \(x\)», sondern der Wert von \(f\) an der Stelle \(x\). Und beim Einsetzen negativer Zahlen fehlt oft die Klammer: \((-2)^2 = 4\), aber \(-2^2 = -4\).</p>
        </div>
      </div>
      <div class="tabhuelle">
        <table class="gesetze formen">
          <thead><tr><th>Schreibweise</th><th>Beispiel</th><th>gelesen</th></tr></thead>
          <tbody>
            <tr><td>Funktionsterm</td><td>\(f(x)\), hier \(x^2 - 5\)</td><td class="wort">der Rechenausdruck; \(f(x) = x^2 - 5\) liest sich «\(f\) von \(x\) gleich …»</td></tr>
            <tr><td>Funktionsgleichung</td><td>\(y = x^2 - 5\)</td><td class="wort">die Gleichung, die alle Punkte \((x \mid y)\) des Graphen erfüllen</td></tr>
            <tr><td>Zuordnungsvorschrift</td><td>\(x \mapsto x^2 - 5\)</td><td class="wort">«\(x\) wird abgebildet auf …»</td></tr>
          </tbody>
        </table>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 4, r'\(f(x) = x^2 - 4x + 1\). (i) Berechne \(f(3)\), \(f(-2)\) und \(f(0.5)\). (ii) Liegen \(P(4 \mid 2)\) und \(Q(-1 \mid 6)\) auf dem Graphen von \(f\)? Rechne nach.',
     r'<p>(i) \(f(3) = 9 - 12 + 1 = -2\)</p><p>\(f(-2) = (-2)^2 - 4 \cdot (-2) + 1 = 4 + 8 + 1 = 13\)</p><p>\(f(0.5) = 0.25 - 2 + 1 = -0.75\)</p><p>(ii) \(f(4) = 16 - 16 + 1 = 1 \neq 2\): \(P\) liegt nicht auf dem Graphen. \(f(-1) = 1 + 4 + 1 = 6\): \(Q\) liegt auf dem Graphen.</p>', ''),
    ('1b', 3, r'Welche Tabellen beschreiben eine Funktion \(x \mapsto y\)? Begründe.<br><span class="tabstueck">(i) \(\begin{array}{c|cccc} x & 1 & 2 & 3 & 4 \\ \hline y & 2 & 2 & 2 & 2 \end{array}\)</span> <span class="tabstueck">(ii) \(\begin{array}{c|cccc} x & 0 & 1 & 1 & 4 \\ \hline y & 0 & 1 & -1 & 2 \end{array}\)</span> <span class="tabstueck">(iii) \(\begin{array}{c|cccc} x & -1 & 0 & 1 & 2 \\ \hline y & 3 & 0 & 3 & 12 \end{array}\)</span>',
     r'<p>(i) Funktion: Jedes \(x\) hat genau ein \(y\) — dass es immer dasselbe ist, stört nicht.</p><p>(ii) Keine Funktion: Zu \(x = 1\) gehören die zwei Werte \(1\) und \(-1\).</p><p>(iii) Funktion: \(y = 3\) kommt zweimal vor, aber bei verschiedenen \(x\).</p>', ''),
    ('1c', 4, 'Welche der fünf Kurven sind Graphen einer Funktion? Begründe mit einer Senkrechten.',
     r'<p>A und D sind Funktionsgraphen: Jede Senkrechte trifft sie höchstens einmal.</p><p>B (Kreis) und C (liegende Parabel) sind es nicht: Die Senkrechte bei \(x = 1\) trifft beide zweimal.</p><p>E (senkrechte Gerade) ist es auch nicht: Die Senkrechte bei \(x = 2\) liegt auf ihr und trifft sie in jedem Punkt — zu \(x = 2\) gehören unendlich viele \(y\).</p>',
     mini('<svg class="mini" data-q="-0.5,0,2" data-titel="A"></svg><svg class="mini" data-kreis="0,0,3" data-titel="B"></svg><svg class="mini" data-quer="1,-1" data-titel="C"></svg><svg class="mini" data-q="0,-0.5,1" data-titel="D"></svg><svg class="mini" data-stueck="2,-5 2,5" data-titel="E"></svg>')),
    ('1d', 2, r'Bei \(g(x) = x^2\) ist \(g(-3) = g(3) = 9\). Warum ist \(g\) trotzdem eine Funktion — und was dürfte <em>nicht</em> vorkommen?',
     r'<p>Verlangt ist nur, dass jedes \(x\) genau <em>einen</em> Wert bekommt. \(-3\) bekommt einen (\(9\)), \(3\) bekommt einen (\(9\)) — dass beide gleich sind, ist erlaubt.</p><p>Nicht vorkommen dürfte, dass <em>ein</em> \(x\) zwei verschiedene Werte bekommt.</p>', ''),
], zwei=False)
k1 = kapitel(1, 'zuordnung', 'Was eine Funktion ist', 'K1 · K5', 40,
             r'Du erklärst, was eine Funktion zur Funktion macht, berechnest Funktionswerte und entscheidest an Tabelle und Graph, ob eine Zuordnung eine Funktion ist.',
             ck('zuordnung', 'Funktion sehen: jedem x genau ein y'),
             sim1, ck('kontrolle-zuordnung', 'Funktion sehen: Kontrollfragen zur Zuordnung'),
             fest1, [uebung('wert-einsetzen', 'Funktionswert berechnen'), uebung('tabelle-funktion', 'Funktion oder nicht?'),
                     uebung('graf-wert', 'Funktionswert am Graphen ablesen', True)],
             auf1, f'<a href="{TS}#definition">Themenseite 3.1, Definition</a> und <a href="{TS}#funktion-nicht">Funktion oder nicht?</a>')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sl-row">
          {regler('s2', 'fn', 'Funktion', 1, 3, 1, 1, 'blau', 'A,B,C')}
          {regler('s2', 'start', 'Start', -4, 4, 0.5, 0, 'orange')}
          {regler('s2', 'step', 'Step', 0.5, 2, 0.5, 1, 'grau')}
        </div>
        <label class="hilfs-schalter"><input type="checkbox"> Kurve zeigen</label>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Fünf Punkte einer Wertetabelle im Koordinatensystem, die Kurve dazu lässt sich einblenden"></svg>
      </figure>'''
fest2 = r'''      <p class="komm">Die Tabelle ist breit — auf dem Handy lässt sie sich seitlich schieben.</p>
      <div class="tabhuelle">
        <table class="gesetze formen">
          <thead><tr><th>Darstellung</th><th>Beispiel</th><th>zeigt gut</th><th>zeigt nicht</th></tr></thead>
          <tbody>
            <tr><td>in Worten</td><td class="wort">«16 cm hoch, pro Stunde 2 cm weniger»</td><td class="wort">den Sachverhalt</td><td class="wort">einzelne Werte</td></tr>
            <tr><td>Wertetabelle</td><td>\(\begin{array}{c|ccc} t & 0 & 1 & 2 \\ \hline h & 16 & 14 & 12 \end{array}\)</td><td class="wort">genaue Werte an einzelnen Stellen</td><td class="wort">was dazwischen passiert</td></tr>
            <tr><td>Graph</td><td class="wort">Kurve im Koordinatensystem</td><td class="wort">den Verlauf als Ganzes: steigen, fallen, höchster Punkt</td><td class="wort">genaue Werte (nur abgelesen)</td></tr>
            <tr><td>Term</td><td>\(h(t) = 16 - 2t\)</td><td class="wort">jeden Wert genau, durch Einsetzen</td><td class="wort">den Verlauf auf einen Blick</td></tr>
          </tbody>
        </table>
      </div>
      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vier Darstellungen, eine Funktion</div>
          <p>Die Buchstaben sind frei: \(h(t)\) für eine Höhe nach der Zeit \(t\), \(A(s)\) für eine Fläche zur Seite \(s\), \(K(n)\) für Kosten bei \(n\) Stück. Vorn steht der Funktionswert, in der Klammer das Argument. Auf der waagrechten Achse liegt das Argument, auf der senkrechten der Funktionswert.</p>
          <p><b>Änderung lesen:</b> Wächst das Argument um einen Schritt, zeigt die Funktion, was mit dem Wert passiert. Bei \(h(t) = 16 - 2t\) sinkt \(h\) jede Stunde um gleich viel; bei \(A(s) = s^2\) wächst \(A\) von Schritt zu Schritt um immer mehr.</p>
          <p><b>Tabelle mit dem TI-30X Pro MathPrint:</b> Taste <code>table</code>, Zeile <code>1:Add/Edit Func</code>, Term bei <code>f(x)=</code> eintippen; dann <code>Start</code> (erste Zeile) und <code>Step</code> (Abstand der Zeilen) wählen. Der Rechner zeigt eine Wertetabelle, keine Kurve.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Eine Tabelle ist eine Stichprobe. Fünf Punkte auf einer Linie heissen noch nicht, dass der Graph eine Gerade ist — was zwischen den Stellen passiert, sagt erst der Term oder eine feinere Tabelle.</p>
        </div>
      </div>
      <p class="komm">So sieht es am Rechner aus — der Clip zeigt jeden Schritt am TI-30X Pro MathPrint:</p>
      ''' + RECHNERCLIP
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Erstelle zu \(f(x) = 0.5x^2 - 2x\) eine Wertetabelle für \(x = -2,\ 0,\ 2,\ 4,\ 6\) und zeichne den Graphen.',
     r'<p>\(\begin{array}{c|ccccc} x & -2 & 0 & 2 & 4 & 6 \\ \hline f(x) & 6 & 0 & -2 & 0 & 6 \end{array}\)</p><p class="komm">Die fünf Punkte mit einer glatten Kurve verbinden, nicht mit dem Lineal — die Tabelle zeigt nur Stichproben. Mit dem Rechner: <code>table</code>, Term eintippen, Start \(-2\), Step \(2\).</p>'
     + mini('<svg class="mini gross" data-q="0.5,-2,0" data-fenster="-3,7,-3,7" data-punkte="-2,6;0,0;2,-2;4,0;6,6"></svg>'), ''),
    ('2b', 3, r'Ein Wassertank enthält 120 Liter. Pro Minute fliessen 15 Liter dazu. Gib den Term \(V(t)\) an (\(t\) in Minuten, \(V\) in Litern). Wie viel ist nach 6 Minuten im Tank, und wann sind es 300 Liter?',
     r'<p>\(V(t) = 120 + 15t\)</p><p>\(V(6) = 120 + 90 = 210\), also 210 L.</p><p>\(120 + 15t = 300\) gibt \(15t = 180\), also \(t = 12\): nach 12 Minuten.</p>', ''),
    ('2c', 3, r'Der Graph zeigt eine Wanderung: \(s\) ist der zurückgelegte Weg in km nach \(t\) Stunden. (i) Wie weit ist die Gruppe nach 2 Stunden? (ii) Was passiert zwischen \(t = 2\) und \(t = 3\)? (iii) In welchem Abschnitt ist sie schneller unterwegs, im ersten oder im letzten?',
     r'<p>(i) \(s(2) = 6\): 6 km.</p><p>(ii) Der Weg wächst nicht — eine Pause.</p><p>(iii) Im ersten: 6 km in 2 Stunden sind 3 km pro Stunde; im letzten 4 km in 2 Stunden, also 2 km pro Stunde. Der steilere Abschnitt ist der schnellere.</p>',
     mini('<svg class="mini gross" data-stueck="0,0 2,6 3,6 5,10" data-fenster="-1,6,-1.5,11.5" data-punkte="0,0;2,6;3,6;5,10" data-xname="t" data-yname="s" data-ym="5,10" data-sy="1"></svg>')),
    ('2d', 3, r'Ein Quadrat mit der Seite \(s\) hat die Fläche \(A(s) = s^2\) und den Umfang \(U(s) = 4s\). Fülle für \(s = 1,\ 2,\ 4,\ 8\) eine Tabelle mit beiden aus. Was passiert mit \(U\) und was mit \(A\), wenn sich \(s\) verdoppelt?',
     r'<p>\(\begin{array}{c|cccc} s & 1 & 2 & 4 & 8 \\ \hline U(s) & 4 & 8 & 16 & 32 \\ A(s) & 1 & 4 & 16 & 64 \end{array}\)</p><p>\(U\) verdoppelt sich mit, \(A\) vervierfacht sich: \((2s)^2 = 4s^2\).</p>', ''),
])
k2 = kapitel(2, 'darstellungen', 'Vier Darstellungen einer Funktion', 'K2 · K3 · K4', 40,
             r'Du wechselst zwischen Worten, Wertetabelle, Graph und Term — mit beliebigen Buchstaben — und beschreibst, wie sich eine Grösse ändert, wenn die andere wächst.',
             ck('darstellungen', 'Funktion sehen: Worte, Tabelle, Graph, Term'),
             sim2, ck('kontrolle-darstellungen', 'Funktion sehen: Kontrollfragen zu den Darstellungen'),
             fest2, [uebung('text-term', 'Sachtext → Term'), uebung('aenderung', 'Wie stark ändert sich der Wert?')],
             auf2, f'<a href="{TS}#darstellungen">Themenseite 3.1, Darstellungsformen</a>')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Parabelstück über einer einstellbaren Definitionsmenge, die Wertemenge als Balken auf der y-Achse"></svg>
        <div class="sl-row">
          {regler('s3', 'a', 'linke Grenze', -3, 3, 0.5, -1, 'orange')}
          {regler('s3', 'b', 'rechte Grenze', -3, 3, 0.5, 1, 'orange')}
        </div>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Definitionsmenge und Wertemenge</div>
          <p>Die <b>Definitionsmenge</b> \(D\) enthält alle \(x\), die eingesetzt werden dürfen. Die <b>Wertemenge</b> \(W\) enthält alle Funktionswerte, die dabei herauskommen. Kurz: \(f\colon D \to W\). Ausgeschrieben, für die Kerze aus Kapitel 2: \(h\colon [0;\, 8] \to [0;\, 16],\ t \mapsto 16 - 2t\) — gelesen «\(h\) bildet \([0;\, 8]\) nach \([0;\, 16]\) ab, \(t\) wird abgebildet auf \(16 - 2t\)».</p>
          <p>Steht nichts da, ist \(D\) die grösstmögliche Menge reeller Zahlen. Drei Dinge schränken sie ein:</p>
          <ul>
            <li>ein <b>Nenner</b> darf nicht null sein: \(f(x) = \dfrac{6}{x - 1}\) hat \(D = \mathbb{R} \setminus \{1\}\);</li>
            <li>unter einer <b>Wurzel</b> darf nichts Negatives stehen: \(f(x) = \sqrt{x + 2}\) hat \(D = [-2;\, \infty[\);</li>
            <li>der <b>Sachverhalt</b>: Eine Kerze brennt nicht vor \(t = 0\) und nicht länger, als sie reicht.</li>
          </ul>
          <p><b>\(W\) am Graphen:</b> den Graphen in Gedanken waagrecht auf die \(y\)-Achse schieben. Was dort bedeckt ist, ist \(W\): alle Höhen, die der Graph erreicht. Bei einem durchgehenden Graphen über einem Intervall \(D = [a;\, b]\) reicht \(W\) vom tiefsten bis zum höchsten Punkt.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Werte an den Rändern von \(D\) sind nicht immer die Ränder von \(W\). Bei \(f(x) = 0.5x^2 - 1\) auf \(D = [-2;\, 4]\) ist \(f(-2) = 1\) und \(f(4) = 7\), aber der tiefste Punkt liegt dazwischen bei \(x = 0\): \(W = [-1;\, 7]\), nicht \([1;\, 7]\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 4, r'Gib die grösstmögliche Definitionsmenge an und begründe sie je mit der Bedingung, die \(x\) erfüllen muss: (i) \(f(x) = \dfrac{3}{2x - 8}\); (ii) \(g(x) = \sqrt{x + 1}\); (iii) \(h(x) = \dfrac{2}{\sqrt{x - 5}}\); (iv) \(k(x) = x^2 + 3\)',
     r'<p>(i) \(D = \mathbb{R} \setminus \{4\}\) — verlangt ist \(2x - 8 \neq 0\), also \(x \neq 4\).</p><p>(ii) \(D = [-1;\, \infty[\) — verlangt ist \(x + 1 \geq 0\).</p><p>(iii) \(D = \,]5;\, \infty[\) — unter der Wurzel nichts Negatives <em>und</em> der Nenner nicht null, also \(x - 5 \gt 0\).</p><p>(iv) \(D = \mathbb{R}\) — nichts schränkt ein.</p>', ''),
    ('3b', 3, r'Bestimme die Wertemenge: (i) \(f(x) = x^2 + 1\) auf \(D = [-3;\, 2]\); (ii) \(g(x) = -x^2 + 4\) auf \(D = [-1;\, 3]\); (iii) \(h(x) = 2x - 1\) auf \(D = [0;\, 4]\)',
     r'<p>(i) Tiefster Punkt bei \(x = 0\): \(f(0) = 1\); höchster am Rand: \(f(-3) = 10\). \(W = [1;\, 10]\).</p><p>(ii) Höchster Punkt bei \(x = 0\): \(g(0) = 4\); tiefster am Rand: \(g(3) = -5\). \(W = [-5;\, 4]\).</p><p>(iii) Die Gerade steigt nur: \(W = [h(0);\, h(4)] = [-1;\, 7]\).</p><p class="komm">Eine Skizze oder eine Wertetabelle mit dem Rechner zeigt, ob zwischen den Rändern ein tiefster oder höchster Punkt liegt.</p>', ''),
    ('3c', 2, 'Lies Definitionsmenge und Wertemenge der gezeichneten Funktion ab. (Die Endpunkte gehören dazu.)',
     r'<p>\(D = [-1;\, 3]\) — so weit reicht der Graph nach links und rechts.</p><p>\(W = [-3;\, 1]\) — vom tiefsten Punkt \((1 \mid -3)\) bis zur Höhe der beiden Endpunkte.</p>',
     mini('<svg class="mini gross" data-q="1,-2,-2" data-von="-1" data-bis="3" data-fenster="-3,5,-4,4" data-punkte="-1,1;3,1"></svg>')),
    ('3d', 3, r'Ein Gleitschirm startet auf 1800 m über Meer und sinkt gleichmässig um 3 m pro Sekunde, bis er auf dem Landeplatz auf 600 m über Meer aufsetzt: \(h(t) = 1800 - 3t\) (\(t\) in Sekunden, \(h\) in m über Meer). (i) Welche Definitionsmenge und welche Wertemenge passen zur Sache? (ii) Schreib die Funktion in der Form \(h\colon D \to W,\ t \mapsto \dots\)',
     r'<p>(i) Der Flug endet, wenn \(1800 - 3t = 600\), also bei \(t = 400\). \(D = [0;\, 400]\).</p><p>Die Höhe sinkt dabei von 1800 m auf 600 m — nicht auf null: \(W = [600;\, 1800]\).</p><p>(ii) \(h\colon [0;\, 400] \to [600;\, 1800],\ t \mapsto 1800 - 3t\)</p>', ''),
])
k3 = kapitel(3, 'definitionsmenge', 'Definitionsmenge und Wertemenge', 'K1 · K5', 40,
             r'Du bestimmst, welche \(x\) eine Funktion zulässt und welche Werte sie annimmt — am Term, am Graphen und im Sachverhalt — und schreibst \(f\colon D \to W\).',
             ck('definitionsmenge', 'Funktion sehen: was hinein darf, was herauskommt'),
             sim3, ck('kontrolle-definitionsmenge', 'Funktion sehen: Kontrollfragen zu D und W'),
             fest3, [uebung('def-menge', 'Definitionsmenge bestimmen'), uebung('werte-menge', 'Wertemenge auf einem Intervall')],
             auf3, f'<a href="{TS}#bereiche">Themenseite 3.1, Definitions- und Wertemenge</a> und <a href="{TS}#notationen">Notationen</a>')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Parabel und eine verschiebbare Waagrechte auf der Höhe c; die Schnittstellen sind die Lösungen von f(x) = c"></svg>
        <div class="sl-row">
          {regler('s4', 'c', 'c', -4, 6, 0.5, 2, 'gruen')}
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Gleichung am Graphen</div>
          <p>Die Gleichung \(f(x) = c\) fragt: <em>An welchen Stellen hat \(f\) den Wert \(c\)?</em> Am Graphen: die Waagrechte auf der Höhe \(c\) einzeichnen — die \(x\)-Werte der Schnittpunkte sind die Lösungen. Die Gleichung hat so viele Lösungen, wie die Waagrechte Schnittpunkte mit dem Graphen hat — bei einer Parabel zwei, eine oder keine. Kein Schnittpunkt: \(\mathbb{L} = \{\,\}\).</p>
          <p>Für \(c = 0\) ist die Waagrechte die \(x\)-Achse. Die Lösungen von \(f(x) = 0\) heissen <b>Nullstellen</b>.</p>
          <p>Der <b>\(y\)-Achsenabschnitt</b> ist etwas anderes: der Wert \(f(0)\), abgelesen dort, wo der Graph die \(y\)-Achse schneidet.</p>
          <p>Jede Gleichung lässt sich so lesen: alles auf eine Seite bringen, die Seite als \(f(x)\) auffassen, Nullstellen suchen. Aus \(x^2 + 3x = 10\) wird \(x^2 + 3x - 10 = 0\).</p>
          <p><b>Am Graphen ablesen</b> lässt sich nur eine Lösung, die auf einem Gitterpunkt liegt — und auch sie wird durch Einsetzen bestätigt. Jede andere Lösung wird gerechnet oder mit der Tabelle des Rechners eingekreist (Kasten unten).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nullstelle und \(y\)-Achsenabschnitt verwechseln. Für die Nullstelle wird \(f(x) = 0\) gesetzt und nach \(x\) aufgelöst; für den \(y\)-Achsenabschnitt wird \(x = 0\) eingesetzt und \(f(0)\) ausgerechnet.</p>
        </div>
      </div>
      <div class="rechnerweg">
        <div class="titel">Eine Nullstelle mit der Tabelle des TI-30X Pro MathPrint einkreisen</div>
        <p>Beispiel: \(f(x) = x^2 - 2x - 1\) (Funktion A aus Kapitel 2). Ihre Nullstellen liegen nicht auf dem Gitter.</p>
        <ol>
          <li><b>Eintippen:</b> Taste <code>table</code>, Zeile <code>1:Add/Edit Func</code>, bei <code>f(x)=</code> den Term.</li>
          <li><b>Grob suchen:</b> <code>Start</code> \(0\), <code>Step</code> \(1\). Die Tabelle zeigt
            \(\begin{array}{c|cccc} x & 0 & 1 & 2 & 3 \\ \hline f(x) & -1 & -2 & -1 & 2 \end{array}\)
            Eine \(0\) steht nicht da — aber zwischen \(x = 2\) und \(x = 3\) wechselt das Vorzeichen. Der Graph ist durchgehend, also liegt dazwischen eine Nullstelle.</li>
          <li><b>Verfeinern:</b> <code>Start</code> \(2\), <code>Step</code> \(0.1\). Jetzt steht da
            \(\begin{array}{c|ccc} x & 2.3 & 2.4 & 2.5 \\ \hline f(x) & -0.31 & -0.04 & 0.25 \end{array}\)
            Der Wechsel liegt zwischen \(2.4\) und \(2.5\): Die Nullstelle ist \(x \approx 2.4\), auf eine Dezimale eingegrenzt.</li>
          <li><b>Noch genauer?</b> <code>Start</code> auf \(2.4\) legen und <code>Step</code> nochmals verkleinern. Den genauen Wert gibt erst die Rechnung: \(x = 1 + \sqrt{2}\).</li>
        </ol>
        <p class="komm">Dasselbe geht für jede Gleichung \(f(x) = c\): die Zeilen suchen, zwischen denen \(f(x)\) den Wert \(c\) überschreitet. Vorsicht: Kein Vorzeichenwechsel heisst nicht «keine Nullstelle» — zwischen zwei Zeilen können zwei Nullstellen liegen, oder der Graph berührt die Achse nur. Die zweite Nullstelle von \(f\) findest du gleich: Sie liegt zwischen \(-1\) und \(0\) (\(f(-1) = 2\), \(f(0) = -1\)).</p>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 3, r'Bestimme Nullstellen und \(y\)-Achsenabschnitt: (i) \(f(x) = -2x + 7\); (ii) \(g(x) = x^2 - 9\)',
     r'<p>(i) \(-2x + 7 = 0\) gibt \(x_0 = 3.5\); \(f(0) = 7\).</p><p>(ii) \(x^2 = 9\) gibt \(x_1 = -3\) und \(x_2 = 3\); \(g(0) = -9\).</p>', ''),
    ('4b', 4, r'Lies am Graphen von \(f\) die Lösungsmengen ab: (i) \(f(x) = 0\); (ii) \(f(x) = 3\); (iii) \(f(x) = -1\); (iv) \(f(x) = -2\)',
     r'<p>(i) \(\mathbb{L} = \{1;\, 3\}\) — die Nullstellen.</p><p>(ii) \(\mathbb{L} = \{0;\, 4\}\)</p><p>(iii) \(\mathbb{L} = \{2\}\) — die Waagrechte berührt den Graphen im tiefsten Punkt.</p><p>(iv) \(\mathbb{L} = \{\,\}\) — die Waagrechte liegt ganz unter dem Graphen.</p><p class="komm">Kontrolle durch Einsetzen: Der Graph gehört zu \(f(x) = x^2 - 4x + 3\). \(f(1) = 1 - 4 + 3 = 0\), \(f(4) = 16 - 16 + 3 = 3\), \(f(2) = 4 - 8 + 3 = -1\).</p>',
     mini('<svg class="mini gross" data-q="1,-4,3" data-fenster="-2,6,-3,5" data-xm="1,2,3,4" data-ym="-2,-1,1,3"></svg>')),
    ('4c', 3, r'Löse \(x^2 + x = 6\) und deute die Lösungen an einem Graphen: Von welcher Funktion sind es die Nullstellen?',
     r'<p>Alles auf eine Seite: \(x^2 + x - 6 = 0\), also \((x + 3)(x - 2) = 0\) und \(\mathbb{L} = \{-3;\, 2\}\).</p><p>Es sind die Nullstellen von \(f(x) = x^2 + x - 6\): Dort schneidet ihr Graph die \(x\)-Achse.</p>', ''),
    ('4d', 2, r'\(f(x) = x^2 - 7\) hat eine Nullstelle zwischen \(2\) und \(3\). Kreise sie mit der Tabelle des Rechners ein (Start \(2\), Step \(0.1\)): Zwischen welchen zwei Zeilen liegt sie?',
     r'<p>Die Tabelle zeigt \(f(2.6) = -0.24\) und \(f(2.7) = 0.29\): Das Vorzeichen wechselt, die Nullstelle liegt zwischen \(2.6\) und \(2.7\).</p><p class="komm">Genau ist sie \(\sqrt{7} \approx 2.65\).</p>', ''),
])
k4 = kapitel(4, 'gleichung-sehen', 'Gleichungen am Graphen sehen', 'K6', 40,
             r'Du deutest eine Gleichung \(f(x) = c\) als Schnitt des Graphen mit einer Waagrechten, liest Lösungen und ihre Anzahl ab und unterscheidest Nullstelle und \(y\)-Achsenabschnitt.',
             ck('gleichung-sehen', 'Funktion sehen: eine Gleichung ist eine Höhe'),
             sim4, ck('kontrolle-gleichung-sehen', 'Funktion sehen: Kontrollfragen zu Gleichung und Graph'),
             fest4, [uebung('achsenschnitte', 'Nullstellen und y-Achsenabschnitt'), uebung('stelle-zu-wert', 'An welcher Stelle steht der Wert?'),
                     uebung('anzahl-loesungen', 'Wie viele Lösungen?', True)],
             auf4, f'<a href="{TS}#achsenschnitte">Themenseite 3.1, Schnittpunkte mit den Achsen</a>')

# ------------------------------------------------------------------ Kapitel 5
sim5 = f'''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Feste Parabel f und eine über zwei Regler einstellbare Gerade g mit ihren Schnittpunkten"></svg>
        <div class="sl-row">
          {regler('s5', 'm', 'm', -3, 3, 0.5, 1, 'grau')}
          {regler('s5', 'b', 'b', -4, 4, 0.5, 1, 'grau')}
        </div>
        <figcaption>\\(g(x) = m\\,x + b\\): \\(b\\) ist der Wert von \\(g\\) bei \\(x = 0\\); \\(m\\) sagt, um wie viel \\(g\\) wächst, wenn \\(x\\) um \\(1\\) wächst. Mehr dazu im Leitprogramm Lineare Funktionen.</figcaption>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Schnittpunkte zweier Graphen</div>
          <p>Im Schnittpunkt haben beide Funktionen an derselben Stelle denselben Wert: \(f(x) = g(x)\).</p>
          <ol>
            <li><b>Gleichsetzen:</b> \(f(x) = g(x)\) hinschreiben.</li>
            <li><b>Lösen:</b> Die Lösungen sind die Schnittstellen \(x_S\).</li>
            <li><b>Einsetzen:</b> \(y_S = f(x_S)\) — oder \(g(x_S)\), beide geben dasselbe.</li>
            <li><b>Probe</b> in der anderen Funktion, dann \(S(x_S \mid y_S)\) angeben.</li>
          </ol>
          <p><b>Grafisch:</b> beide Graphen in ein Koordinatensystem zeichnen und den gemeinsamen Punkt ablesen. Ablesen lässt sich nur ein Gitterpunkt — und auch er wird durch Einsetzen in beide Terme bestätigt.</p>
          <p><b>Liegt der Schnittpunkt nicht auf dem Gitter:</b> rechnen — oder mit der Tabelle des TI-30X Pro MathPrint einkreisen: bei <code>f(x)=</code> und <code>g(x)=</code> je einen Term eintragen, dann stehen beide Spalten nebeneinander. Wo beide denselben Wert zeigen, liegt ein Schnittpunkt; wo die grössere Spalte wechselt, liegt einer dazwischen — <code>Start</code> dorthin legen und <code>Step</code> verkleinern, wie in Kapitel 4.</p>
          <p><b>Im Sachverhalt</b> sagt der Schnittpunkt, wo zwei Angebote gleich viel kosten oder zwei Behälter gleich viel enthalten; links und rechts davon liegt je ein Graph tiefer.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach dem Lösen aufhören. Die Lösung der Gleichung ist erst die Stelle \(x_S\); zum Schnitt<em>punkt</em> gehört auch \(y_S\).</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 14, [
    ('5a', 4, r'\(f(x) = 3x - 5\) und \(g(x) = -x + 7\). (i) Bestimme den Schnittpunkt grafisch: Erstelle für beide eine Wertetabelle mit \(x = 0,\ 2,\ 4\), zeichne beide Graphen in ein Koordinatensystem, lies den Schnittpunkt ab und bestätige ihn durch Einsetzen. (ii) Berechne ihn zur Kontrolle durch Gleichsetzen.',
     r'<p>(i) \(\begin{array}{c|ccc} x & 0 & 2 & 4 \\ \hline f(x) & -5 & 1 & 7 \\ g(x) & 7 & 5 & 3 \end{array}\)</p><p>Die Geraden treffen sich im Gitterpunkt \((3 \mid 4)\). Bestätigt: \(f(3) = 9 - 5 = 4\) und \(g(3) = -3 + 7 = 4\).</p>'
     + mini('<svg class="mini gross" data-q="0,3,-5;0,-1,7" data-fenster="-2,6,-6,8" data-punkte="3,4" data-xm="2,4" data-ym="-4,-2,2,4,6"></svg>')
     + r'<p>(ii) \(3x - 5 = -x + 7\) gibt \(4x = 12\), also \(x_S = 3\); \(y_S = f(3) = 4\). \(S(3 \mid 4)\).</p>', ''),
    ('5b', 4, r'Berechne die Schnittpunkte von \(f(x) = x^2 - 3\) und \(g(x) = -2x\).',
     r'<p>\(x^2 - 3 = -2x\) gibt \(x^2 + 2x - 3 = 0\), also \((x + 3)(x - 1) = 0\): \(x_1 = -3\), \(x_2 = 1\).</p><p>\(g(-3) = 6\) und \(g(1) = -2\): \(S_1(-3 \mid 6)\), \(S_2(1 \mid -2)\).</p><p class="komm">Probe in \(f\): \(f(-3) = 9 - 3 = 6\), \(f(1) = 1 - 3 = -2\).</p>', ''),
    ('5c', 3, r'Kopierladen A verlangt 15 CHF Grundgebühr und 0.10 CHF pro Kopie, Laden B keine Grundgebühr und 0.25 CHF pro Kopie. Bei wie vielen Kopien kosten beide gleich viel, und welcher ist darüber günstiger?',
     r'<p>\(A(n) = 15 + 0.1n\), \(B(n) = 0.25n\). Gleichsetzen: \(15 + 0.1n = 0.25n\) gibt \(15 = 0.15n\), also \(n = 100\).</p><p>Bei 100 Kopien kosten beide 25 CHF. Darüber ist A günstiger: Sein Graph steigt flacher.</p>', ''),
    ('5d', 3, r'Wie viele gemeinsame Punkte haben \(f(x) = x^2 + 2\) und \(g(x) = 2x + 1\)? Rechne und beschreibe, wie die Gerade zur Parabel liegt.',
     r'<p>\(x^2 + 2 = 2x + 1\) gibt \(x^2 - 2x + 1 = 0\), also \((x - 1)^2 = 0\): nur \(x_S = 1\).</p><p>Genau ein gemeinsamer Punkt, \(S(1 \mid 3)\): Die Gerade berührt die Parabel dort.</p>', ''),
])
k5 = kapitel(5, 'schnittpunkte', 'Schnittpunkte zweier Graphen', 'K4 · K7', 45,
             r'Du bestimmst Schnittpunkte zweier Funktionsgraphen grafisch und rechnerisch und deutest sie im Sachverhalt.',
             ck('schnittpunkte', 'Funktion sehen: wo zwei Graphen sich treffen'),
             sim5, ck('kontrolle-schnittpunkte', 'Funktion sehen: Kontrollfragen zu Schnittpunkten'),
             fest5, [uebung('schnitt-geraden', 'Schnittpunkt zweier Geraden'), uebung('schnitt-parabel', 'Gerade trifft Parabel'),
                     uebung('tarif', 'Zwei Angebote vergleichen')],
             auf5, f'<a href="{TS}#schnittpunkte">Themenseite 3.1, Schnittpunkte zweier Funktionen</a>')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 1.1 · 1.2 · 2.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Zahlen in einen Term einsetzen, lineare und quadratische Gleichungen lösen, Intervalle schreiben, Punkte im Koordinatensystem lesen. Der Clip frischt die Intervallschreibweise auf.</p>
      ''' + clipkarte('g1-2-anim-intervalle', 'Intervalle: dieselbe Klammer in der Schreibweise und am Zahlenstrahl', '0:53') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Berechne den Wert des Terms \(3a^2 - 2a\) für \(a = -2\) und für \(a = 0.5\).',
     r'<p>\(3 \cdot (-2)^2 - 2 \cdot (-2) = 12 + 4 = 16\) und \(3 \cdot 0.25 - 1 = -0.25\).</p><p class="komm">Falsch? Klammer um negative Zahlen. <a href="../grundlagen/g1-1-grundlagen.html">Themenseite 1.1, Grundlagen der Arithmetik</a></p>', ''),
    ('0b', 3, r'Löse: \(5x - 8 = 2x + 7\); \(x^2 - 5x + 6 = 0\); \(x^2 = 16\).',
     r'<p>\(\mathbb{L} = \{5\}\); \(\mathbb{L} = \{2;\, 3\}\); \(\mathbb{L} = \{-4;\, 4\}\).</p><p class="komm">Falsch? <a href="../grundlagen/g2-2a-lineare-gleichungen.html">Themenseite 2.2a, Lineare Gleichungen</a> und <a href="../grundlagen/g2-2b-quadratische-gleichungen.html">2.2b, Quadratische Gleichungen</a> — oder geführt: Leitprogramme <a href="lineare-gleichungen.html">Lineare Gleichungen</a> und <a href="quadratische-gleichungen.html">Quadratische Gleichungen</a>.</p>', ''),
    ('0c', 2, r'Schreib als Intervall: (i) alle \(x\) mit \(-2 \leq x \lt 5\); (ii) alle \(x\) mit \(x \gt 3\).',
     r'<p>(i) \([-2;\, 5[\) — \(-2\) gehört dazu, \(5\) nicht. (ii) \(]3;\, \infty[\)</p><p class="komm">Falsch? <a href="../grundlagen/g1-2-zahlen-grundoperationen.html#anim-intervalle">Themenseite 1.2, Intervalle</a> und der Clip oben.</p>', ''),
    ('0d', 3, r'Lies die Koordinaten der drei Punkte ab (von links nach rechts). Welcher liegt auf der \(y\)-Achse?',
     r'<p>\((-3 \mid 1)\), \((0 \mid -2)\) und \((2 \mid 3)\) — zuerst \(x\) (waagrecht), dann \(y\) (senkrecht). Auf der \(y\)-Achse liegt \((0 \mid -2)\): Seine erste Koordinate ist \(0\).</p>',
     mini('<svg class="mini gross" data-fenster="-4,4,-4,4" data-punkte="-3,1;0,-2;2,3" data-xm="-2,2" data-ym="-2,2"></svg>')),
]) + '''
      <div class="merk" style="margin-top:10px">
        <div class="titel">So zählst du deine Punkte</div>
        <p>Vergleich jede Teilantwort mit der Lösung und zähl <b>ganze Punkte</b>:</p>
        <ul>
          <li><b>Mehrere Werte in einer Aufgabe:</b> Alle richtig → volle Punktzahl. Ein Wert falsch → ein Punkt weniger, mindestens 0.</li>
          <li><b>Rechenweg stimmt, Ergebnis nicht</b> (ein Vorzeichen, ein Zahlendreher): die Hälfte der Punkte dieser Teilaufgabe, aufgerundet.</li>
          <li><b>Ansatz fehlt</b> oder die Antwort beantwortet eine andere Frage: 0 Punkte für diese Teilaufgabe.</li>
          <li><b>Andere richtige Schreibweise</b> (Bruch statt Dezimalzahl, Ungleichung statt Intervall): zählt voll.</li>
        </ul>
      </div>
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Stellen zu den falschen Aufgaben, dann Kapitel 1. Ist 0b falsch, zuerst das Lösen von Gleichungen — ohne das gehen die Kapitel 4 und 5 nicht. Dieselbe Zählweise gilt für die Aufgaben der Kapitel; sie sind Übung, kein Test — entscheidend ist, ob du den Weg verstanden hast.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/funktionen-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 3.1 · K1–K7</span><span class="zeit">≈ 35 min · 26 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Der Taschenrechner ist erlaubt: Keine Kompetenz dieses Teilgebiets trägt im Lehrplan den Vermerk «auch ohne Hilfsmittel».<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — mit dem Punkteraster im Bewertungspaket selbst, zusammen mit einer Lehrperson, oder wahlweise von einer KI. Für den KI-Weg die Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Paket hochladen. Das Paket enthält die Musterlösung: erst nach dem Lösen öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>23 – 26 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>18 – 22 P</td><td>Den schwächsten Teil nochmals: Simulation und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 17 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1, G2 → 1; G3 → 2 (Tabelle, Term, Änderung) und 3 (Definitions- und Wertemenge, Schreibweise \\(h\\colon D \\to W\\)); G4 → 3; G5 → 4; G6, G7 → 5</p>
          <p><b>Noch gezielter — nach Fehlerart:</b> Vorzeichen beim Einsetzen (G1, G6) → Kapitel 1; Term aus dem Text falsch aufgestellt (G3, G7) → Kapitel 2; Ränder statt tiefster oder höchster Punkt (G4) → Kapitel 3; Nullstelle und <i>y</i>-Achsenabschnitt verwechselt (G5) → Kapitel 4; nur die Stelle statt den Punkt angegeben (G6, G7) oder den Schnittpunkt nicht aus der Zeichnung ablesen können (G7) → Kapitel 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g3-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/funktionen-grundlagen.html">Lernpfad 3.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Funktionen: Grundlagen, Version 1.1 (26.12.2026, nach der unabhängigen Prüfung). Gebaut aus
     scripts/lp/funktionen-grundlagen/seite.py — Änderungen dort, nicht in dieser Datei.

     RLP-BM 2030, Grundlagenfach 3.1 «Grundlagen» (Lerngebiet 3, Funktionen), Kompetenzen wörtlich
     (Quelle ../Math-GL.pdf, S. 3; keine trägt den Vermerk «auch ohne Hilfsmittel» — der
     Rechner ist überall erlaubt). Der Lehrplan schreibt «Definitionsbereich D» und
     «Wertebereich W»; auf der Seite steht wie auf Themenseite 3.1 und nach STYLEGUIDE §2.5
     «Definitionsmenge» und «Wertemenge». Im aufklappbaren Kasten steht der Wortlaut des Lehrplans.
       K1  reelle Funktionen als Zuordnung/Abbildung zwischen dem reellen Definitionsbereich D
           und dem reellen Wertebereich W verstehen und erläutern
       K2  mit Funktionen beschreiben, wie sich Änderungen einer Grösse auf eine abhängige
           Grösse auswirken und damit auch den Zusammenhang als Ganzes erfassen
       K3  reelle Funktionen verbal, tabellarisch, grafisch (in kartesischen Koordinaten) und
           analytisch mit beliebigen Symbolen für Argumente und Werte lesen, schreiben und interpretieren
       K4  Funktionsgleichung, Wertetabelle und Graph kontextspezifisch anwenden
       K5  reelle Funktionen (D → W) in verschiedenen Notationen lesen und schreiben:
           Zuordnungsvorschrift x ↦ f(x), Funktionsgleichung f: D → W mit y = f(x), Funktionsterm f(x)
       K6  Gleichungen mithilfe von Funktionen visualisieren und interpretieren
       K7  Schnittpunkte von Funktionsgraphen grafisch und rechnerisch bestimmen

     Kompetenzmatrix  Kompetenz → Kapitel → Gesamttest:
       K1 → 1, 3 → G1, G2, G4      K2 → 2 → G3d                     K3 → 2 → G3 (Text, Tabelle, Term), G7 (Graph zeichnen)
       K4 → 2, 5 → G3, G7          K5 → 1, 3 → G3c (h: D → W, t ↦ …) K6 → 4 → G5
       K7 → 5 → G6 (rechnerisch), G7 (grafisch, mit Rechnung bestätigt)
     Kein Kapitelziel ohne Kompetenz, keine Kompetenz ohne Kapitel und Testaufgabe.

     Planung (Minuten):
       0  Vorwissen (Vortest)                         10
       1  Was eine Funktion ist            K1 K5      40   Clip 2 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 12
       2  Vier Darstellungen               K2 K3 K4   40   wie oben
       3  Definitionsmenge und Wertemenge  K1 K5      40   wie oben
       4  Gleichungen am Graphen sehen     K6         40   wie oben
       5  Schnittpunkte zweier Graphen     K4 K7      45   Aufgaben 17 (Sachaufgabe)
       ✓  Gesamttest                                  35
       Summe 250 min — fünf Lektionen für die Kapitel, Vorwissen und Gesamttest davor und danach.

     Kern: Zuordnungsbegriff, Einsetzen, Wechsel der Darstellungen, D und W, f(x) = c am
     Graphen, Schnittpunkte. Vertiefung: Wertemenge auf einem Intervall mit innerem Tiefpunkt
     (Kapitel 3), Berührung Gerade–Parabel (Kapitel 5).
     Weggelassen, weil in anderen Teilgebieten: Steigung, Steigungsdreieck und das Aufstellen
     der Geradengleichung (GF 3.2), Scheitelpunkt und Formen der quadratischen Funktion
     (GF 3.3), das Lösen der Gleichungen selbst (GF 2.2a/2.2b, hier Vorwissen) und lineare
     Gleichungssysteme als Verfahren (GF 2.3). Umkehrfunktion und Monotonie nennt der
     Lehrplan in 3.1 nicht.

     Konventionen wie Themenseite 3.1: D, W, f: D → W, x₀ für die Nullstelle, S(x | y),
     Intervalle [a; b] und ]a; b[, 𝕃 = {…; …}. Abweichung von der Themenseite: Sie nennt die
     Parameter der Geraden in einer Animation a und b, sonst m und b — hier durchgehend m und b.
     Rechner: nur, was clips/g3-1-ti30x-wertetabelle.json belegt (table, 1:Add/Edit Func, f(x)=,
     g(x)= daneben, Start, Step — auch krumm) und clips/g3-3-ti30x-scheitel-tabelle.json (grob
     suchen, dann Start und Step verfeinern). Näherungen werden nie am Graphen abgelesen:
     abgelesen wird nur auf Gitterpunkten und durch Einsetzen bestätigt, alles andere wird
     gerechnet oder mit der Tabelle eingekreist (Festhalten 4 und 5).

     Muster je Kapitel: ① Einführungsclip (zeigt alles, Auftrag am Schluss) → ② Simulation
     mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit
     Rückmeldung → ⑤ Aufgaben mit Lösungen.
     Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/funktionen-grundlagen/*.tex). Verfahren: HOWTO-leitprogramme.md. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Funktionen: Grundlagen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 250 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 3.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Was eine Funktion ist</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Vier Darstellungen</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>D und W</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Gleichung am Graphen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Schnittpunkte</span></a></li>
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
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen nach Lehrplan</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach 3.1 (Wortlaut des Lehrplans; er schreibt «Definitionsbereich» und «Wertebereich» für Definitionsmenge und Wertemenge)</p>
        <ul>
          <li><b>K1</b> reelle Funktionen als Zuordnung/Abbildung zwischen dem reellen Definitionsbereich \\(D\\) und dem reellen Wertebereich \\(W\\) verstehen und erläutern</li>
          <li><b>K2</b> mit Funktionen beschreiben, wie sich Änderungen einer Grösse auf eine abhängige Grösse auswirken und damit auch den Zusammenhang als Ganzes erfassen</li>
          <li><b>K3</b> reelle Funktionen verbal, tabellarisch, grafisch (in kartesischen Koordinaten) und analytisch mit beliebigen Symbolen für Argumente und Werte lesen, schreiben und interpretieren</li>
          <li><b>K4</b> Funktionsgleichung, Wertetabelle und Graph kontextspezifisch anwenden</li>
          <li><b>K5</b> reelle Funktionen (\\(D \\to W\\)) in verschiedenen Notationen lesen und schreiben: Zuordnungsvorschrift \\(x \\mapsto f(x)\\), Funktionsgleichung \\(f\\colon D \\to W\\) mit \\(y = f(x)\\), Funktionsterm \\(f(x)\\)</li>
          <li><b>K6</b> Gleichungen mithilfe von Funktionen visualisieren und interpretieren</li>
          <li><b>K7</b> Schnittpunkte von Funktionsgraphen grafisch und rechnerisch bestimmen</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in den nächsten Leitprogrammen: Steigung und Geradengleichung (<a href="lineare-funktionen.html">Lineare Funktionen</a>), Scheitelpunkt und Formen der Parabel (<a href="quadratische-funktionen.html">Quadratische Funktionen</a>).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Funktionen: Grundlagen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 40 · K3 40 · K4 40 · K5 45 · Gesamttest 35 = 250 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
