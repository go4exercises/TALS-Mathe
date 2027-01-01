"""Baut leitprogramme/geraden-im-raum.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/geraden-im-raum/seite.py

Liest Kopf (inkl. <style>) und Grundskript (Thema, Clip-Karten, Tests, Fortschritt) aus der
bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf gibt es die Seite noch nicht — dann kommen Kopf, Grundskript und Fuss aus
leitprogramme/polynomfunktionen.html (Schwerpunktfach, Violett), mit eigenem Titel und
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
ZIEL = R + 'leitprogramme/geraden-im-raum.html'
CSS_MARKE = '\n/* ════════ Geraden in Ebene und Raum'
JS_MARKE = '<script>\n/* Leitprogramm Geraden in Ebene und Raum — Simulationen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/polynomfunktionen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Polynomfunktionen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Polynomfunktionen</title>',
                      '<title>Leitprogramm Geraden in Ebene und Raum</title>')
    alt = alt.replace('lp-polynom-', 'lp-geraden-im-raum-')
    alt = alt.replace('\n/* ════════ Polynomfunktionen', CSS_MARKE)
    alt = alt.replace('<script>\n/* Leitprogramm Polynomfunktionen — Simulationen', JS_MARKE)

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
   Grundgerüst (Leiste, Übungen, Minigrafen, Festhalten, PDF-Weg) wie dort. Eigen sind die
   Vektorpfeile, das Raumbild in Kapitel 3 und die Schrittknöpfe an den Reglern für t. */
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
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:11px}
text.p-text.achsname3{font-family:var(--serif);font-style:italic;font-size:12px;fill:var(--tinte-2)}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe{line-height:2.4}
.ue-eingabe input{width:3.4em}
.ue-teil{white-space:nowrap;margin-right:.9em}
@media(max-width:480px){.ue-teil{white-space:normal}}
.sl-grp.akz-grau{--akz:var(--tinte-2)}
.sl-row{flex-wrap:wrap}
.sl-row .sl-grp{flex:1 1 150px;min-width:0}
.sl-grp .sl-val{min-width:3.2em;white-space:nowrap}
button.schritt{flex:none;width:40px;height:40px;border-radius:50%;border:1px solid var(--linie);background:var(--karte);color:var(--tinte);
  font-family:var(--mono);font-size:1.1rem;cursor:pointer;line-height:1}
button.schritt:active{background:var(--orange-hell)}
.sl-grp.breit{flex:1 1 100%}
/* Farben im ganzen Leitprogramm: blau = die Gerade g, orange = Richtungsvektoren und Parameter,
   grün = das Gesuchte (laufender Punkt, Schnittpunkt, Lotfusspunkt, Schnittwinkel), rot = Widerspruch
   und Fehler, Tinte = die zweite Gerade h und gegebene Punkte. Dieselben Farben tragen die Clips
   (farbe 1/2/3/4/5) und die Regler. */
.sim .kurve.g2,svg.mini .kurve.g2{stroke:var(--tinte-2)}
.sim .vek,svg.mini .vek{stroke-width:3;fill:none;stroke-linecap:round}
.sim .vek.v-u,svg.mini .vek.v-u{stroke:var(--orange)}
.sim .vekspitze.v-u,svg.mini .vekspitze.v-u{fill:var(--orange);stroke:none}
.sim .lot{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:3 3;fill:none}
.sim .lotweg{stroke:var(--rot);stroke-width:2;stroke-dasharray:5 4;fill:none}
.sim .lotgut{stroke:var(--gruen);stroke-width:2.6;fill:none}
.sim .rw{stroke:var(--gruen);stroke-width:1.6;fill:none}
.sim .ring-t{fill:none;stroke:var(--orange);stroke-width:2}
.sim .schatten{stroke:var(--tinte-2);stroke-width:1.1;opacity:.5;fill:none}
.sim .luecke{stroke:var(--rot);stroke-width:2.4;stroke-dasharray:4 3;fill:none}
.sim .bogen-v{stroke:var(--orange);stroke-width:2.4;fill:none}
.sim .bogen-phi{stroke:var(--gruen);stroke-width:4;fill:none;opacity:.85}
.p-x{fill:var(--orange)} .p-y{fill:var(--gruen)} .p-pkt{fill:var(--tinte)} .p-f{fill:var(--blau)} .p-rot{fill:var(--rot)}
.sim .p-schritt{fill:var(--blau);opacity:.45}
svg.mini .p-pkt{fill:var(--tinte)} svg.mini .p-f{fill:var(--blau)} svg.mini .p-y{fill:var(--gruen)}
.mini-reihe svg.mini{background:var(--karte)}
.sim-formel{line-height:1.6}
.sim-formel .teil{color:var(--tinte-2)}
.sim-formel .tx-rot{color:var(--rot)}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)}
#sim3 > svg{max-width:480px}
.schritte{margin:6px 0 6px;padding-left:1.3em}
.schritte li{margin:5px 0}
/* Ein Punkt direkt hinter einer Formel landet sonst allein auf der naechsten Zeile. */
.nb{white-space:nowrap}
.ue-loes .nb{display:inline-block;margin:3px 1.6em 3px 0}
@media(max-width:400px){.sim-formel{font-size:.86rem}}
/* g und h in den Übungen: nebeneinander, wo Platz ist, sonst untereinander */
.ue-paar{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 2.2em;margin:12px 0 4px}
.sim .kurve.g2.deckt{stroke-dasharray:9 7}
#sim3 > svg.drehbar{cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}
#sim3 > svg.drehbar:active{cursor:grabbing}
/* Handy: Schrift in den Bildern, Ziele für den Finger, Tabelle der vier Lagen ohne seitliches Schieben */
@media(max-width:520px){
  .sim text.p-text{font-size:13.5px}.sim text.p-text.achsname3{font-size:14.5px}.sim .achsname{font-size:13px}.sim .skala{font-size:12.5px}
  .ue-eingabe input{width:3em}
  table.lagen th,table.lagen td{padding:6px 5px;font-size:.8rem;line-height:1.35;white-space:normal;min-width:0}
  table.lagen .wort{min-width:0;white-space:normal}
  table.gesetze.lagen th{letter-spacing:0;text-transform:none;font-size:.74rem}
  table.gesetze.lagen th,table.gesetze.lagen td,table.gesetze.lagen td:first-child{white-space:normal;padding:6px 4px;font-size:.78rem}
}
@media(pointer:coarse),(max-width:520px){
  .sl-row input[type=range]{height:34px}
  .leiste .ls-weiter,.leiste .ls-neu,.ue-zeile button,.ue-weiter{min-height:38px;padding:6px 15px}
  .ue-eingabe input,.ue-eingabe select{min-height:34px}
}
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


def uebung(typ, titel):
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Zahlen</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def regler(name, var, label, mn, mx, st, val, akz, breit=False):
    return (f'<div class="sl-grp akz-{akz}{" breit" if breit else ""}"><label for="{name}-{var}"><span class="var">{label}</span></label>'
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


def z(x):
    return x if isinstance(x, str) else ('%g' % x)


def v(*k):
    """Spaltenvektor: in der Ebene \\binom, im Raum pmatrix (wie Themenseite 4.3c)."""
    if len(k) == 2:
        return r'\binom{%s}{%s}' % (z(k[0]), z(k[1]))
    return r'\begin{pmatrix} %s \end{pmatrix}' % r' \\ '.join(z(x) for x in k)


def P(*k):
    return '(' + r' \mid '.join(z(x) for x in k) + ')'


def G(name, A, u, par='t'):
    return r'%s\colon\ \vec{r} = %s + %s%s' % (name, v(*A), par, v(*u))


def paar(a, b):
    """Zwei Gleichungen untereinander: nebeneinander schrumpft die Zeile bei 360 px auf die halbe Schriftgrösse."""
    return r'\begin{gathered} %s \\[5pt] %s \end{gathered}' % (a, b)


TS = '../schwerpunkt/s4-3c-geraden.html'


def ck(name, titel):
    return ('s4-3c-lp-' + name, titel)


# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Gerade durch den Stützpunkt A mit Richtungsvektor; ein Punkt fährt mit dem Parameter t die Gerade ab, die Schritte t = 0, 1, 2 sind markiert"></svg>
        <div class="sl-row">
          {regler('s1', 't', 't', -3, 3, 0.5, 1, 'orange', True)}
          {regler('s1', 'a', 'u<sub>1</sub>', -4, 4, 1, 2, 'orange')}
          {regler('s1', 'b', 'u<sub>2</sub>', -4, 4, 1, 1, 'orange')}
        </div>
        <figcaption>Stützpunkt \\(A(-2 \\mid 1)\\) fest; \\(u_1\\) und \\(u_2\\) sind die Komponenten des Richtungsvektors.</figcaption>
      </figure>'''
fest1 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Parametergleichung einer Geraden</div>
          <p>Eine Gerade ist durch einen Punkt und eine Richtung festgelegt:</p>
          <p>\[g\colon\ \vec{{r}} = \vec{{r}}_A + t \cdot \vec{{u}}, \qquad t \in \mathbb{{R}}\]</p>
          <p>\(\vec{{r}}_A\) ist der <b>Stützvektor</b> (Ortsvektor des Stützpunkts \(A\)), \(\vec{{u}} \neq \vec{{0}}\) der <b>Richtungsvektor</b>, \(t\) der <b>Parameter</b>. Jeder Wert von \(t\) liefert genau einen Punkt: \(t = 0\) den Stützpunkt, \(t = 1\) einen Schritt weiter, negatives \(t\) die Gegenrichtung. In der Ebene haben die Vektoren zwei Komponenten, im Raum drei — sonst ändert sich nichts.</p>
          <p><b>Gerade durch zwei Punkte:</b> Stützpunkt \(A\), Richtungsvektor \(\overrightarrow{{AB}} = \vec{{r}}_B - \vec{{r}}_A\). Beispiel \(A{P(2, 5)}\), \(B{P(6, 3)}\):</p>
          <p>\[\overrightarrow{{AB}} = {v(6, 3)} - {v(2, 5)} = {v(4, -2)}\]</p>
          <p>\[{G('g', (2, 5), (4, -2))}\]</p>
          <p>\(t = 1\) gibt \(B\), \(t = 0.5\) die Mitte \({P(4, 4)}\) der Strecke \(AB\), \(t = 2\) den Punkt \({P(10, 1)}\) jenseits von \(B\).</p>
          <p><b>In der Ebene</b> gehört zum Richtungsvektor \((u_1 \mid u_2)\) mit \(u_1 \neq 0\) die Steigung \(m = \dfrac{{u_2}}{{u_1}}\) — hier \(m = -0.5\). Ist \(u_1 = 0\), läuft die Gerade parallel zur \(y\)-Achse; \(y = mx + q\) kann das nicht, die Parametergleichung schon.</p>
          <p><b>Bewegung:</b> Ist \(t\) die Zeit, beschreibt \(\vec{{r}}(t) = \vec{{r}}_0 + t \cdot \vec{{v}}\) eine geradlinige Bewegung mit konstantem Tempo \(|\vec{{v}}|\): In jeder Zeiteinheit kommt ein \(\vec{{v}}\) dazu.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Ortsvektor von \(B\) als Richtungsvektor nehmen. Er zeigt vom Ursprung nach \(B\), nicht von \(A\) nach \(B\). Im Beispiel wäre \({v(2, 5)} + t{v(6, 3)}\) eine andere Gerade: Für \(t = 1\) liefert sie \({P(8, 8)}\) statt \(B\). Die Probe kostet eine Zeile — setz \(t = 1\) ein.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, rf'Gegeben ist \({G("g", (3, -2, 1), (-1, 2, 4))}\). Berechne die Punkte zu \(t = 0\), \(t = 2\) und \(t = -1\).',
     rf'<p>\(t = 0\): \({P(3, -2, 1)}\), der Stützpunkt.</p><p>\(t = 2\): \({P('3 - 2', '-2 + 4', '1 + 8')} = {P(1, 2, 9)}\)</p><p>\(t = -1\): \({P('3 + 1', '-2 - 2', '1 - 4')} = {P(4, -4, -3)}\)</p>', ''),
    ('1b', 3, rf'Die Gerade \(g\) geht durch \(P{P(-2, 3)}\) und \(Q{P(4, -1)}\). (i) Gib eine Parametergleichung an. (ii) Welcher Parameterwert gehört zu \(Q\)? (iii) Berechne den Mittelpunkt der Strecke \(PQ\) mit der Gleichung.',
     rf'<p>(i) \(\overrightarrow{{PQ}} = {v('4 + 2', '-1 - 3')} = {v(6, -4)}\), also \({G("g", (-2, 3), (6, -4))}\).</p><p>(ii) \(t = 1\). (iii) \(t = 0.5\): \({P('-2 + 3', '3 - 2')} = {P(1, 1)}\).</p><p class="komm">Auch \({v(3, -2)}\) ist ein Richtungsvektor; dann gehört \(t = 2\) zu \(Q\) und \(t = 1\) zur Mitte.</p>'
     + mini('<svg class="mini gross" data-fenster="-4,6,-3,5" data-linien="-2,3,6,-4" data-punkte="-2,3,P;4,-1,Q;1,1,M" data-xm="1" data-ym="1"></svg>'), ''),
    ('1c', 3, rf'Gib je eine Parametergleichung an: (i) die Gerade durch \(A{P(1, -1, 4)}\) parallel zur \(z\)-Achse; (ii) die Gerade durch den Ursprung und \(B{P(0, 2, -3)}\). (iii) Welche Koordinate ist auf der Geraden aus (i) für jeden Punkt gleich, welche auf der Geraden aus (ii)?',
     rf'<p>(i) \({G("g", (1, -1, 4), (0, 0, 1))}\) (ii) \({G("h", (0, 0, 0), (0, 2, -3), "s")}\)</p><p>(iii) Auf \(g\) bleiben \(x = 1\) und \(y = -1\); auf \(h\) bleibt \(x = 0\) — die Gerade liegt in der \(yz\)-Ebene.</p>', ''),
    ('1d', 3, rf'Ein Frachtschiff fährt geradlinig: \(\vec{{r}}(t) = {v(2, 9)} + t{v(8, -15)}\) (Längen in km, \(t\) in Stunden). (i) Wo ist es nach \(1.5\) Stunden? (ii) Wie schnell fährt es? (iii) Ein zweites Schiff fährt nach \(\vec{{r}}(t) = {v(2, 9)} + t{v(16, -30)}\). Was ist gleich, was anders? Begründe.',
     rf'<p>(i) \({P('2 + 12', '9 - 22.5')} = {P(14, -13.5)}\)</p><p>(ii) \(|\vec{{v}}| = \sqrt{{8^2 + 15^2}} = \sqrt{{289}} = 17\), also \(17\ \text{{km/h}}\).</p><p>(iii) Der Richtungsvektor ist das Doppelte: dieselbe Gerade, also dieselbe Bahn — aber in jeder Stunde zwei Schritte statt einem. Das Tempo ist \(34\ \text{{km/h}}\).</p>', ''),
])
k1 = kapitel(1, 'fahrplan', 'Die Gerade als Fahrplan', 'K1', 40,
             r'Du stellst die Parametergleichung einer Geraden in der Ebene und im Raum auf — aus Punkt und Richtung oder aus zwei Punkten —, berechnest den Punkt zu einem Parameterwert und liest eine geradlinige Bewegung samt Tempo daraus ab.',
             ck('fahrplan', 'Geraden sehen: die Gerade als Fahrplan'),
             sim1, ck('kontrolle-fahrplan', 'Geraden sehen: Kontrollfragen zur Parametergleichung'),
             fest1, [uebung('punkt-bei-t', 'Punkt zum Parameterwert'), uebung('gerade-aus-punkten', 'Richtungsvektor aus zwei Punkten'),
                     uebung('tempo', 'Bewegung: Ort und Tempo')],
             auf1, f'<a href="{TS}#definition">Themenseite 4.3c, Parametergleichung</a> mit der Animation <a href="{TS}#anim-drohne">Drohnenflug</a>. Steigung und Achsenabschnitt von Grund auf: Leitprogramm <a href="lineare-funktionen.html">Lineare Funktionen</a>.')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Gerade g und ein verschiebbarer Punkt P; zwei Kreise auf der Geraden zeigen die Punkte, die die beiden Zeilen der Punktprobe verlangen"></svg>
        <div class="sl-row">
          {regler('s2', 'x', 'x von P', -7, 7, 1, 2, 'gruen')}
          {regler('s2', 'y', 'y von P', -7, 7, 1, -3, 'gruen')}
          {regler('s2', 'k', 'Richtungsvektor', 1, 4, 1, 3, 'orange', True)}
        </div>
      </figure>'''
fest2 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Punktprobe: Liegt \(P\) auf \(g\)?</div>
          <ol class="schritte">
            <li>Koordinaten von \(P\) für \(\vec{{r}}\) einsetzen — das gibt <b>eine Gleichung je Zeile</b>.</li>
            <li>Aus einer Zeile \(t\) bestimmen.</li>
            <li>Dieses \(t\) in <b>allen</b> anderen Zeilen prüfen. Stimmen alle: \(P\) liegt auf \(g\). Widerspricht eine: \(P\) liegt nicht auf \(g\).</li>
          </ol>
          <p>Beispiel \({G('g', (5, 1, -2), (2, -3, 1))}\) und \(P{P(-1, 10, -5)}\):</p>
          <p>\[\begin{{aligned}} 5 + 2t &= -1 &&\Rightarrow\ t = -3 \\ 1 - 3t &= 10 &&\Rightarrow\ t = -3 \\ -2 + t &= -5 &&\Rightarrow\ t = -3 \end{{aligned}}\]</p>
          <p>Dreimal dasselbe \(t\): \(P\) liegt auf \(g\).</p>
          <p><b>Nullkomponente:</b> Bei \({G('g', (1, 4, 2), (3, 0, -1))}\) lautet die zweite Zeile \(y = 4\) — ohne \(t\). Sie ist eine Bedingung an den Punkt: \({P(7, 4, 0)}\) erfüllt sie, und die anderen beiden Zeilen geben \(t = 2\). Ein Punkt mit \(y \neq 4\) liegt nie auf \(g\).</p>
          <p><b>Eine Gerade, viele Gleichungen.</b> Stützpunkt darf jeder Punkt der Geraden sein, Richtungsvektor jedes Vielfache (ausser dem Nullfachen). Diese drei Gleichungen beschreiben dieselbe Gerade:</p>
          <p>\[{v(2, 5)} + t{v(4, -2)} \qquad {v(6, 3)} + t{v(-2, 1)} \qquad {v(0, 6)} + t{v(2, -1)}\]</p>
          <p>Zwei Gleichungen beschreiben dieselbe Gerade, wenn (1) die Richtungsvektoren kollinear sind <b>und</b> (2) der Stützpunkt der einen auf der anderen liegt.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur eine Zeile prüfen. Eine einzelne Zeile lässt sich fast immer nach \(t\) auflösen — das beweist nichts. Erst wenn <b>ein und dasselbe</b> \(t\) alle Zeilen erfüllt, liegt der Punkt auf der Geraden. Im Raum entscheidet oft erst die dritte Zeile.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, rf'Gegeben ist \({G("g", (4, -1, 3), (-2, 1, 2))}\). Liegen \(P{P(-2, 2, 9)}\) und \(Q{P(0, 1, 6)}\) auf \(g\)?',
     rf'<p>\(P\): \(4 - 2t = -2 \Rightarrow t = 3\); \(-1 + t = 2 \Rightarrow t = 3\); \(3 + 2t = 9 \Rightarrow t = 3\). Dasselbe \(t\): \(P\) liegt auf \(g\).</p><p>\(Q\): \(4 - 2t = 0 \Rightarrow t = 2\); \(-1 + t = 1 \Rightarrow t = 2\); \(3 + 2t = 6 \Rightarrow t = 1.5\). Die dritte Zeile widerspricht: \(Q\) liegt nicht auf \(g\).</p>', ''),
    ('2b', 3, rf'Der Punkt \(P(10 \mid y \mid z)\) liegt auf \({G("g", (1, 2, -4), (3, -1, 2))}\). Bestimme \(y\) und \(z\).',
     rf'<p>Erste Zeile: \(1 + 3t = 10 \Rightarrow t = 3\).</p><p>\(y = 2 - 3 = -1\), \(z = -4 + 6 = 2\), also \(P{P(10, -1, 2)}\).</p>', ''),
    ('2c', 3, rf'Gegeben ist \({G("g", (3, 1), (2, -4))}\). Welche der beiden Gleichungen beschreibt dieselbe Gerade? \[{paar(G("h", (0, 7), (-1, 2), "s"), G("k", (5, -2), (1, -2), "r"))}\]',
     rf'<p>Beide Richtungsvektoren sind Vielfache von \({v(2, -4)}\) (Faktoren \(-0.5\) und \(0.5\)). Es entscheidet die Punktprobe mit dem Stützpunkt:</p><p>\(h\): \(3 + 2t = 0 \Rightarrow t = -1.5\); \(1 - 4 \cdot (-1.5) = 7\) ✓ — \(h\) ist dieselbe Gerade wie \(g\).</p><p>\(k\): \(3 + 2t = 5 \Rightarrow t = 1\); \(1 - 4 = -3 \neq -2\) — \(k\) ist parallel zu \(g\), aber nicht dieselbe Gerade.</p>'
     + mini('<svg class="mini gross" data-fenster="-2,8,-5,9" data-linien="3,1,2,-4;5,-2,1,-2,2" data-punkte="3,1;0,7;5,-2" data-xm="1" data-ym="1"></svg>'), ''),
    ('2d', 3, rf'Gegeben ist \({G("g", (2, -3, 5), (0, 4, -1))}\). (i) Liegt \(P{P(2, 9, 2)}\) auf \(g\)? (ii) Warum kann kein Punkt mit \(x = 3\) auf \(g\) liegen? (iii) Gib eine zweite Gleichung derselben Geraden an — mit anderem Stützpunkt und anderem Richtungsvektor.',
     rf'<p>(i) Erste Zeile: \(2 = 2\) ✓ (ohne \(t\)). Zweite: \(-3 + 4t = 9 \Rightarrow t = 3\). Dritte: \(5 - 3 = 2\) ✓. \(P\) liegt auf \(g\).</p><p>(ii) Die erste Komponente des Richtungsvektors ist \(0\): Für jedes \(t\) ist \(x = 2\).</p><p>(iii) Zum Beispiel mit dem Punkt zu \(t = 1\) und dem \((-2)\)-fachen Richtungsvektor: \({v(2, 1, 4)} + s{v(0, -8, 2)}\).</p>', ''),
])
k2 = kapitel(2, 'punktprobe', 'Punktprobe — und viele Gleichungen für eine Gerade', 'K1', 40,
             r'Du prüfst mit der Punktprobe, ob ein Punkt auf einer Geraden liegt, bestimmst fehlende Koordinaten und erkennst, ob zwei verschiedene Parametergleichungen dieselbe Gerade beschreiben.',
             ck('punktprobe', 'Geraden sehen: Punktprobe mit einem einzigen t'),
             sim2, ck('kontrolle-punktprobe', 'Geraden sehen: Kontrollfragen zur Punktprobe'),
             fest2, [uebung('punktprobe', 'Punktprobe'), uebung('fehlende-koordinate', 'Fehlende Koordinaten'),
                     uebung('gleiche-gerade', 'Dieselbe Gerade?')],
             auf2, f'<a href="{TS}#definition">Themenseite 4.3c, Parametergleichung</a>. Kollineare Vektoren: Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a>.')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 340 300" role="img" aria-label="Raumbild mit zwei Geraden g und h über einem Bodengitter; die Schatten der Geraden auf dem Boden sind dünn eingezeichnet, das Bild lässt sich drehen"></svg>
        <div class="sl-row">
          {regler('s3', 'az', 'Ansicht drehen', 10, 80, 2, 46, 'grau', True)}
          {regler('s3', 'b', 'Stützpunkt h', 1, 4, 1, 1, 'grau')}
          {regler('s3', 'v', 'Richtung h', 1, 4, 1, 4, 'orange')}
        </div>
      </figure>'''
fest3 = rf'''      <div class="tabhuelle">
        <table class="gesetze formen lagen">
          <thead><tr><th>Richtungs&shy;vektoren kollinear?</th><th>zweiter Schritt</th><th>Lage</th><th>gemein&shy;same Punkte</th></tr></thead>
          <tbody>
            <tr><td rowspan="2">ja</td><td class="wort">Punktprobe: Stützpunkt von \(h\) liegt auf \(g\)</td><td><b>identisch</b></td><td class="wort">alle</td></tr>
            <tr><td class="wort">Punktprobe: liegt nicht auf \(g\)</td><td><b>echt parallel</b></td><td class="wort">keiner</td></tr>
            <tr><td rowspan="2">nein</td><td class="wort">Gleich&shy;setzen: das System hat eine Lösung \((t;\, s)\)</td><td><b>schneidend</b></td><td class="wort">genau einer, der Schnitt&shy;punkt \(S\)</td></tr>
            <tr><td class="wort">Gleich&shy;setzen: Widerspruch</td><td><b>windschief</b> (nur im Raum)</td><td class="wort">keiner</td></tr>
          </tbody>
        </table>
      </div>
      <div class="festhalten">
        <div class="merk">
          <div class="titel">Gleichsetzen — mit zwei Parametern</div>
          <p>Die Reihenfolge ist fest: <b>zuerst die Richtungen</b>, dann Punktprobe oder Gleichsetzen. Beim Gleichsetzen bekommt jede Gerade ihren eigenen Parameter, \(t\) für \(g\) und \(s\) für \(h\). Beispiel:</p>
          <p>\[{paar(G('g', (0, 3, 1), (1, -1, 2)), G('h', (5, 2, 4), (3, 1, -1), 's'))}\]</p>
          <p>Die Richtungsvektoren sind nicht kollinear. Zeilenweise gleichsetzen:</p>
          <p>\[\begin{{array}}{{lrcl}} \text{{(I)}} & t & = & 5 + 3s \\ \text{{(II)}} & 3 - t & = & 2 + s \\ \text{{(III)}} & 1 + 2t & = & 4 - s \end{{array}}\]</p>
          <p>(I) in (II): \(3 - 5 - 3s = 2 + s\), also \(s = -1\) und \(t = 2\). <b>Probe in (III):</b> \(1 + 4 = 5\) und \(4 + 1 = 5\) ✓. Die Geraden schneiden sich; \(t = 2\) in \(g\) gibt \(S{P(2, 1, 5)}\), \(s = -1\) in \(h\) denselben Punkt.</p>
          <p>Stünde bei \(h\) der Stützpunkt \({P(5, 2, 3)}\), blieben (I) und (II) gleich, aber (III) verlangte \(5 = 4\): Widerspruch, die Geraden wären <b>windschief</b>.</p>
          <p><b>In der Ebene</b> gibt es nur zwei Zeilen und zwei Unbekannte: Sind die Richtungsvektoren nicht kollinear, hat das System immer genau eine Lösung. Windschief gibt es dort nicht.</p>
          <p>Das System aus zwei Zeilen kannst du mit dem Rechner kontrollieren, wenn du es zuerst ordnest (\(t\) und \(s\) links, die Zahl rechts). Der Rechner nennt die beiden Unbekannten \(x\) und \(y\): Hier steht \(x\) für \(t\) und \(y\) für \(s\). Die dritte Zeile prüfst du trotzdem von Hand:</p>
          {clipkarte('g2-3-ti30x-sys-solv', 'Gleichungssysteme: 2×2 mit sys-solv lösen')}
        </div>
        <div class="warn">
          <div class="titel">Häufige Fehler</div>
          <p><b>Derselbe Buchstabe für beide Parameter.</b> Mit \(t\) auf beiden Seiten verlangt man, dass beide Geraden den Schnittpunkt mit demselben Parameterwert erreichen. Im Beispiel gäbe (I) dann \(t = 5 + 3t\), also \(t = -2.5\), und (II) wäre verletzt — man hielte schneidende Geraden für windschief.</p>
          <p><b>Die dritte Zeile weglassen.</b> Zwei Zeilen haben fast immer eine Lösung. Ob die Geraden sich wirklich treffen, entscheidet im Raum erst die dritte.</p>
          <p><b>Bahnen kreuzen sich — Fahrzeuge nicht unbedingt.</b> Bei Bewegungen ist der Parameter die Zeit. Die Bahnen schneiden sich, wenn es <i>irgendwelche</i> \(t\) und \(s\) gibt; zum Zusammenstoss kommt es nur, wenn beide zur <b>selben</b> Zeit am Schnittpunkt sind.</p>
        </div>
      </div>'''
ROBOTER = (rf'\vec{{r}}_1(t) = {v(0, 2)} + t{v(2, 1)}', rf'\vec{{r}}_2(t) = {v(10, 0)} + t{v(-1, 3)}')
auf3 = test('t3', 'Aufgaben · Kapitel 3', 15, [
    ('3a', 3, rf'Berechne den Schnittpunkt der Geraden in der Ebene. \[{paar(G("g", (-1, 4), (2, -3)), G("h", (6, 4), (1, 2), "s"))}\]',
     rf'<p>(I) \(-1 + 2t = 6 + s\), (II) \(4 - 3t = 4 + 2s\). Aus (I): \(s = 2t - 7\). In (II): \(4 - 3t = 4 + 4t - 14\), also \(7t = 14\), \(t = 2\) und \(s = -3\).</p><p>\(t = 2\) in \(g\): \(S{P(3, -2)}\). Kontrolle mit \(s = -3\) in \(h\): \({P('6 - 3', '4 - 6')} = {P(3, -2)}\) ✓</p>'
     + mini('<svg class="mini gross" data-fenster="-3,8,-5,6" data-linien="-1,4,2,-3;6,4,1,2,2" data-punkte="3,-2,S" data-xm="1" data-ym="1"></svg>'), ''),
    ('3b', 4, rf'Gegeben ist \({G("g", (1, 2, -1), (1, -2, 2))}\). Bestimme die Lage von \(g\) zu jeder der beiden Geraden. \[{paar(G("h", (3, -1, 4), (-3, 6, -6), "s"), G("k", (-1, 6, -5), (2, -4, 4), "r"))}\]',
     rf'<p>Beide Richtungsvektoren sind Vielfache von \({v(1, -2, 2)}\) (Faktoren \(-3\) und \(2\)): parallel oder identisch.</p><p>\(h\), Punktprobe mit \({P(3, -1, 4)}\): \(1 + t = 3 \Rightarrow t = 2\); \(2 - 2t = -1 \Rightarrow t = 1.5\). Widerspruch: \(g\) und \(h\) sind <b>echt parallel</b>.</p><p>\(k\), Punktprobe mit \({P(-1, 6, -5)}\): \(1 + t = -1 \Rightarrow t = -2\); \(2 + 4 = 6\) ✓; \(-1 - 4 = -5\) ✓. \(g\) und \(k\) sind <b>identisch</b>.</p>', ''),
    ('3c', 4, rf'Bestimme die gegenseitige Lage. \[{paar(G("g", (3, 0, -2), (1, 2, 1)), G("h", (0, 4, 6), (2, -1, -3), "s"))}\]',
     rf'<p>Die Richtungsvektoren sind nicht kollinear (\(1 \cdot 2 = 2\), aber \(2 \cdot 2 \neq -1\)).</p><p>(I) \(3 + t = 2s\), (II) \(2t = 4 - s\), (III) \(-2 + t = 6 - 3s\). Aus (I): \(t = 2s - 3\). In (II): \(4s - 6 = 4 - s\), also \(s = 2\) und \(t = 1\).</p><p>Probe in (III): links \(-2 + 1 = -1\), rechts \(6 - 6 = 0\). Widerspruch: Die Geraden sind <b>windschief</b>.</p>', ''),
    ('3d', 4, rf'Zwei Roboter fahren geradlinig durch eine Halle (Längen in m, \(t\) in s, beide starten bei \(t = 0\)): \[{paar(ROBOTER[0], ROBOTER[1])}\] (i) Wo kreuzen sich die Bahnen? (ii) Stossen die Roboter zusammen? Begründe. (iii) Wie weit sind sie zur Zeit \(t = 2\) voneinander entfernt?',
     rf'<p>(i) Bahnen gleichsetzen, mit \(t\) und \(s\): \(2t = 10 - s\) und \(2 + t = 3s\). Aus der zweiten: \(t = 3s - 2\); eingesetzt: \(6s - 4 = 10 - s\), also \(s = 2\), \(t = 4\). Kreuzungspunkt \({P(8, 6)}\).</p><p>(ii) Nein: Roboter 1 ist nach \(4\) s dort, Roboter 2 schon nach \(2\) s.</p><p>(iii) \(t = 2\): Roboter 1 bei \({P(4, 4)}\), Roboter 2 bei \({P(8, 6)}\). Abstand \(\sqrt{{4^2 + 2^2}} = \sqrt{{20}} \approx 4.47\) m.</p>', ''),
])
k3 = kapitel(3, 'lage', 'Gegenseitige Lage zweier Geraden', 'K1', 65,
             r'Du bestimmst die gegenseitige Lage zweier Geraden in fester Reihenfolge — erst die Richtungen, dann Punktprobe oder Gleichsetzen mit zwei Parametern — und berechnest den Schnittpunkt.',
             ck('lage', 'Geraden sehen: vier Lagen, ein Fahrplan'),
             sim3, ck('kontrolle-lage', 'Geraden sehen: Kontrollfragen zur Lage'),
             fest3, [uebung('lage-raum', 'Lage zweier Geraden im Raum'), uebung('schnittpunkt', 'Schnittpunkt berechnen')],
             auf3, f'<a href="{TS}#darstellungen">Themenseite 4.3c, Gegenseitige Lage</a> mit der Animation <a href="{TS}#anim-windschief">Windschiefe Geraden im Schrägbild</a>. Gleichungssysteme von Grund auf: Leitprogramm <a href="gleichungssysteme.html">Gleichungssysteme</a>. Die Lagen am Körper, ohne Koordinaten: Leitprogramm <a href="raumgeometrie-grundlagen.html#k2">Raumgeometrie-Grundlagen, Kapitel 2</a>.')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Zwei Geraden durch den Ursprung mit ihren Richtungsvektoren; ein oranger Bogen zeigt den Winkel zwischen den Vektoren, ein grüner den Schnittwinkel der Geraden"></svg>
        <div class="sl-row">
          {regler('s4', 'a', 'v<sub>1</sub>', -4, 4, 1, 1, 'orange')}
          {regler('s4', 'b', 'v<sub>2</sub>', -4, 4, 1, -2, 'orange')}
        </div>
        <figcaption>\\(g\\) hat den festen Richtungsvektor \\(\\vec{{u}} = (1 \\mid 3)\\); \\(v_1\\) und \\(v_2\\) sind die Komponenten des Richtungsvektors von \\(h\\).</figcaption>
      </figure>'''
fest4 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Schnittwinkel zweier Geraden</div>
          <p>Schneiden sich zwei Geraden, entstehen an der Kreuzung zwei Winkel, die sich zu \(180^\circ\) ergänzen. Der <b>Schnittwinkel</b> \(\varphi\) ist der kleinere: \(0^\circ \leq \varphi \leq 90^\circ\). Er hängt nur von den Richtungsvektoren ab:</p>
          <p>\[\cos\varphi = \frac{{|\vec{{u}} \cdot \vec{{v}}|}}{{|\vec{{u}}| \cdot |\vec{{v}}|}}\]</p>
          <p>Der <b>Betrag im Zähler</b> sorgt dafür, dass der Kosinus nicht negativ wird — also \(\varphi \leq 90^\circ\). Ohne Betrag liefert die Formel den Winkel zwischen den Vektoren, und der liegt zwischen \(0^\circ\) und \(180^\circ\): Zeigt ein Richtungsvektor «rückwärts», ist dieser Winkel stumpf. Für die Gerade ist es gleich, ob \(\vec{{v}}\) oder \(-\vec{{v}}\) in der Gleichung steht.</p>
          <p>Beispiel im Raum, \(\vec{{u}} = {v(1, 2, 2)}\) und \(\vec{{v}} = {v(-2, 1, -2)}\):</p>
          <p>\[\vec{{u}} \cdot \vec{{v}} = -2 + 2 - 4 = -4 \qquad |\vec{{u}}| = |\vec{{v}}| = \sqrt{{9}} = 3\]</p>
          <p>\[\cos\varphi = \frac{{|-4|}}{{3 \cdot 3}} = \frac{{4}}{{9}} \qquad \varphi \approx 63.61^\circ\]</p>
          <p>Ohne den Betrag stünde \(-\frac{{4}}{{9}}\) da, und der Rechner lieferte \(116.39^\circ\) — den Winkel zwischen den Vektoren. Der Schnittwinkel ist seine Ergänzung auf \(180^\circ\).</p>
          <p><b>Sonderfälle:</b> \(\vec{{u}} \cdot \vec{{v}} = 0\) heisst \(\varphi = 90^\circ\) — die Geraden stehen <b>senkrecht</b> aufeinander, ganz ohne Rechner. Kollineare Richtungsvektoren geben \(\varphi = 0^\circ\): Die Geraden sind dann parallel oder identisch.</p>
          <p>Der Rechner muss im Gradmass stehen (Kopfzeile <b>DEG</b>).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufige Fehler</div>
          <p><b>Betrag vergessen</b> und einen stumpfen Winkel als Schnittwinkel angeben. Kontrolle: Ein Schnittwinkel über \(90^\circ\) kann nicht stimmen — der richtige ist dann \(180^\circ\) minus dein Ergebnis.</p>
          <p><b>Mit den Stützvektoren rechnen.</b> Sie sagen, wo die Gerade liegt, nicht wohin sie läuft. In die Formel gehören die Vektoren hinter den Parametern.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 3, rf'Berechne den Schnittwinkel (zwei Dezimalen). \[{paar(G("g", (1, 2), (3, -2)), G("h", (1, 2), (1, 5), "s"))}\]',
     rf'<p>\(\vec{{u}} \cdot \vec{{v}} = 3 - 10 = -7\), \(|\vec{{u}}| = \sqrt{{13}}\), \(|\vec{{v}}| = \sqrt{{26}}\)</p><p>\(\cos\varphi = \dfrac{{|-7|}}{{\sqrt{{13}} \cdot \sqrt{{26}}}} = \dfrac{{7}}{{\sqrt{{338}}}}\), also \(\varphi \approx 67.62^\circ\).</p>', ''),
    ('4b', 3, rf'Die Geraden schneiden sich im gemeinsamen Stützpunkt. Berechne den Schnittwinkel; die Beträge findest du ohne Rechner. \[{paar(G("g", (2, 0, 1), (2, 2, 1)), G("h", (2, 0, 1), (1, -4, 8), "s"))}\]',
     rf'<p>\(\vec{{u}} \cdot \vec{{v}} = 2 - 8 + 8 = 2\), \(|\vec{{u}}| = \sqrt{{9}} = 3\), \(|\vec{{v}}| = \sqrt{{81}} = 9\)</p><p>\(\cos\varphi = \dfrac{{2}}{{27}}\), also \(\varphi \approx 85.75^\circ\).</p>', ''),
    ('4c', 3, rf'(i) Zeig ohne Rechner, dass zwei Geraden mit den Richtungsvektoren \({v(6, -3)}\) und \({v(2, 4)}\) senkrecht aufeinander stehen. (ii) Für welches \(k\) stehen Geraden mit den Richtungsvektoren \(\begin{{pmatrix}} 4 \\ k \\ -2 \end{{pmatrix}}\) und \({v(3, 2, 5)}\) senkrecht aufeinander?',
     rf'<p>(i) \(6 \cdot 2 + (-3) \cdot 4 = 12 - 12 = 0\): senkrecht.</p><p>(ii) \(4 \cdot 3 + k \cdot 2 + (-2) \cdot 5 = 2k + 2 = 0\), also \(k = -1\).</p>', ''),
    ('4d', 3, rf'Mia berechnet für zwei sich schneidende Geraden mit den Richtungsvektoren \({v(2, -1, 2)}\) und \({v(-4, 0, 3)}\) den «Schnittwinkel \(97.66^\circ\)». (i) Woran erkennst du ohne Rechnung, dass das nicht stimmt? (ii) Was hat Mia berechnet, und wie gross ist der Schnittwinkel?',
     rf'<p>(i) Ein Schnittwinkel ist höchstens \(90^\circ\).</p><p>(ii) \(\vec{{u}} \cdot \vec{{v}} = -8 + 0 + 6 = -2\), \(|\vec{{u}}| = 3\), \(|\vec{{v}}| = 5\). Mia hat ohne Betrag gerechnet: \(\cos = -\dfrac{{2}}{{15}}\) gibt den Winkel zwischen den Vektoren, \(\approx 97.66^\circ\). Mit Betrag: \(\cos\varphi = \dfrac{{2}}{{15}}\), \(\varphi \approx 82.34^\circ\) — das ist \(180^\circ - 97.66^\circ\).</p>', ''),
])
k4 = kapitel(4, 'schnittwinkel', 'Schnittwinkel', 'K2', 35,
             r'Du berechnest den Schnittwinkel zweier Geraden aus den Richtungsvektoren, unterscheidest ihn vom Winkel zwischen zwei Vektoren und erkennst senkrechte Geraden am Skalarprodukt.',
             ck('schnittwinkel', 'Geraden sehen: der Schnittwinkel und der Betrag im Zähler'),
             sim4, ck('kontrolle-schnittwinkel', 'Geraden sehen: Kontrollfragen zum Schnittwinkel'),
             fest4, [uebung('schnittwinkel', 'Schnittwinkel berechnen'), uebung('senkrecht-k', 'Senkrecht: das fehlende k')],
             auf4, f'<a href="{TS}#typen">Themenseite 4.3c, Schnittwinkel</a>. Skalarprodukt und Winkel zwischen Vektoren von Grund auf: Leitprogramm <a href="skalarprodukt.html">Skalarprodukt</a>.')

# ------------------------------------------------------------------ Kapitel 5
sim5 = f'''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Gerade g, ein Punkt P daneben und ein Punkt F, der mit dem Parameter t auf der Geraden wandert; die Verbindung von P nach F wird grün, wenn sie senkrecht auf g steht"></svg>
        <div class="sl-row">
          {regler('s5', 'i', 't', 0, 24, 1, 4, 'orange', True)}
          {regler('s5', 'k', 'Fall', 1, 3, 1, 1, 'grau')}
        </div>
      </figure>'''
fest5 = rf'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Abstand eines Punktes von einer Geraden</div>
          <p>Der Abstand von \(P\) zu \(g\) ist die Länge der kürzesten Verbindung — und die steht senkrecht auf \(g\). Ihr Endpunkt auf \(g\) heisst <b>Lotfusspunkt</b> \(F\).</p>
          <ol class="schritte">
            <li><b>Allgemeiner Geradenpunkt:</b> \(F\) mit den Koordinaten aus der Geradengleichung, abhängig von \(t\).</li>
            <li><b>Verbindungsvektor</b> \(\overrightarrow{{PF}} = \vec{{r}}_F - \vec{{r}}_P\), ebenfalls mit \(t\).</li>
            <li><b>Lotbedingung</b> \(\overrightarrow{{PF}} \cdot \vec{{u}} = 0\): eine Gleichung für \(t\).</li>
            <li>\(t\) in \(g\) einsetzen gibt \(F\); der <b>Abstand</b> ist \(d = |\overrightarrow{{PF}}|\).</li>
          </ol>
          <p>Beispiel im Raum, \({G('g', (1, 0, 2), (2, 1, -2))}\) und \(P{P(8, -1, 4)}\):</p>
          <p>Allgemeiner Geradenpunkt: \(F(1 + 2t \mid t \mid 2 - 2t)\). Davon \(P\) abziehen:</p>
          <p>\[\overrightarrow{{PF}} = \begin{{pmatrix}} 1 + 2t - 8 \\ t + 1 \\ 2 - 2t - 4 \end{{pmatrix}} = \begin{{pmatrix}} 2t - 7 \\ t + 1 \\ -2t - 2 \end{{pmatrix}}\]</p>
          <p>\[\begin{{aligned}} \overrightarrow{{PF}} \cdot \vec{{u}} &= 2(2t - 7) + (t + 1) - 2(-2t - 2) \\ &= 9t - 9 = 0 \quad\Rightarrow\quad t = 1 \end{{aligned}}\]</p>
          <p>\(F{P(3, 1, 0)}\), \(\overrightarrow{{PF}} = {v(-5, 2, -4)}\), \(d = \sqrt{{25 + 4 + 16}} = \sqrt{{45}} \approx 6.71\).</p>
          <p>Kontrolle: \(\overrightarrow{{PF}} \cdot \vec{{u}} = -10 + 2 + 8 = 0\) ✓. Ist \(d = 0\), liegt \(P\) auf \(g\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Abstand zum Stützpunkt nehmen. Der Stützpunkt ist irgendein Punkt der Geraden — und höchstens zufällig der nächste. Im Beispiel ist \(P\) vom Stützpunkt \({P(1, 0, 2)}\) um \(\sqrt{{49 + 1 + 4}} = \sqrt{{54}} \approx 7.35\) entfernt, vom Lotfusspunkt nur um \(6.71\).</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 12, [
    ('5a', 3, rf'Bestimme den Lotfusspunkt von \(P{P(3, 5)}\) auf \({G("g", (-1, -3), (3, 1))}\) und den Abstand von \(P\) zu \(g\) (zwei Dezimalen).',
     rf'<p>\(\overrightarrow{{PF}} = \binom{{-1 + 3t - 3}}{{-3 + t - 5}} = \binom{{3t - 4}}{{t - 8}}\); Lotbedingung: \(3(3t - 4) + (t - 8) = 10t - 20 = 0\), also \(t = 2\).</p><p>\(F{P(5, -1)}\), \(\overrightarrow{{PF}} = {v(2, -6)}\), \(d = \sqrt{{40}} \approx 6.32\).</p>'
     + mini('<svg class="mini gross" data-fenster="-3,9,-5,7" data-linien="-1,-3,3,1" data-vek="3,5,2,-6" data-punkte="3,5,P;5,-1,F,7,13" data-xm="1" data-ym="1"></svg>'), ''),
    ('5b', 4, rf'Berechne den Abstand des Punktes \(P{P(1, -7, 4)}\) von \({G("g", (0, 1, -1), (1, -2, 2))}\). Mach am Schluss die Kontrolle mit dem Skalarprodukt.',
     rf'<p>\(\overrightarrow{{PF}} = \begin{{pmatrix}} t - 1 \\ 8 - 2t \\ 2t - 5 \end{{pmatrix}}\); Lotbedingung: \((t - 1) - 2(8 - 2t) + 2(2t - 5) = 9t - 27 = 0\), also \(t = 3\).</p><p>\(F{P(3, -5, 5)}\), \(\overrightarrow{{PF}} = {v(2, 2, 1)}\), \(d = \sqrt{{4 + 4 + 1}} = 3\).</p><p>Kontrolle: \(2 \cdot 1 + 2 \cdot (-2) + 1 \cdot 2 = 0\) ✓</p>', ''),
    ('5c', 3, rf'Eine Strasse verläuft geradlinig durch \(A{P(0, 0)}\) und \(B{P(8, 6)}\) (eine Einheit sind \(100\) m). Ein Hof liegt bei \(H{P(1, 7)}\). Wo trifft die kürzeste Zufahrt auf die Strasse, und wie lang ist sie?',
     rf'<p>\({G("g", (0, 0), (4, 3))}\) (Richtungsvektor \(\overrightarrow{{AB}}\) halbiert). \(\overrightarrow{{HF}} = \binom{{4t - 1}}{{3t - 7}}\); Lotbedingung: \(4(4t - 1) + 3(3t - 7) = 25t - 25 = 0\), also \(t = 1\).</p><p>\(F{P(4, 3)}\), \(\overrightarrow{{HF}} = {v(3, -4)}\), \(d = \sqrt{{9 + 16}} = 5\). Die Zufahrt trifft die Strasse bei \({P(4, 3)}\) und ist \(500\) m lang.</p>', ''),
    ('5d', 2, r'Begründe: Warum ist der Lotfusspunkt \(F\) derjenige Punkt der Geraden, der \(P\) am nächsten liegt? Betrachte einen beliebigen anderen Punkt \(Q\) auf \(g\).',
     r'<p>Das Dreieck \(PFQ\) hat bei \(F\) einen rechten Winkel. \(PQ\) ist seine Hypotenuse und damit länger als die Kathete \(PF\): \(|PQ|^2 = |PF|^2 + |FQ|^2 \gt |PF|^2\). Jeder andere Punkt der Geraden ist also weiter von \(P\) entfernt als \(F\).</p>', ''),
])
k5 = kapitel(5, 'abstand', 'Abstand Punkt–Gerade: der Lotfusspunkt', 'K2', 45,
             r'Du bestimmst den Lotfusspunkt eines Punktes auf einer Geraden mit der Lotbedingung und berechnest daraus den Abstand des Punktes von der Geraden — in der Ebene und im Raum.',
             ck('lot', 'Geraden sehen: der kürzeste Weg zur Geraden'),
             sim5, ck('kontrolle-lot', 'Geraden sehen: Kontrollfragen zum Lotfusspunkt'),
             fest5, [uebung('lotfuss', 'Lotfusspunkt bestimmen'), uebung('abstand', 'Abstand Punkt–Gerade')],
             auf5, f'<a href="{TS}#theorie">Themenseite 4.3c, Abstand Punkt–Gerade</a> mit der Animation <a href="{TS}#anim-lot">Lot vom Punkt auf die Gerade</a>. Wie es mit Ebenen weitergeht: Leitprogramm <a href="ebenen-im-raum.html">Ebenen im Raum</a>.')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · SP 4.3 · GF 2.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Verbindungsvektor, kollineare Vektoren, Betrag und Skalarprodukt kommen aus den Leitprogrammen <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a> und <a href="skalarprodukt.html">Skalarprodukt</a>, das Lösen eines Systems aus zwei Gleichungen aus dem Leitprogramm <a href="gleichungssysteme.html">Gleichungssysteme</a>. Alles wird hier gebraucht, nicht neu erklärt.</p>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, rf'Berechne den Verbindungsvektor \(\overrightarrow{{AB}}\) für \(A{P(3, -1, 2)}\) und \(B{P(-1, 4, 5)}\).',
     rf'<p>\(\overrightarrow{{AB}} = {v('-1 - 3', '4 + 1', '5 - 2')} = {v(-4, 5, 3)}\) — Spitze minus Anfang.</p><p class="komm">Falsch? Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a></p>', ''),
    ('0b', 2, rf'Sind die Vektoren kollinear? (i) \({v(6, -9, 3)}\) und \({v(-4, 6, -2)}\); (ii) \({v(2, 3)}\) und \({v(4, 5)}\).',
     r'<p>(i) Ja: Jede Komponente des zweiten ist das \(\left(-\frac{2}{3}\right)\)-Fache der entsprechenden des ersten. (ii) Nein: \(4 = 2 \cdot 2\), aber \(5 \neq 2 \cdot 3\).</p><p class="komm">Falsch? Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a></p>', ''),
    ('0c', 2, rf'Berechne ohne Rechner die Beträge von \({v(2, -6, 3)}\) und \({v(-5, 12)}\).',
     r'<p>\(\sqrt{4 + 36 + 9} = \sqrt{49} = 7\) und \(\sqrt{25 + 144} = \sqrt{169} = 13\).</p><p class="komm">Falsch? Leitprogramm <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a></p>', ''),
    ('0d', 2, rf'Berechne das Skalarprodukt von \({v(3, -2, 4)}\) und \({v(2, 5, 1)}\). Was folgt daraus für die beiden Vektoren?',
     r'<p>\(3 \cdot 2 + (-2) \cdot 5 + 4 \cdot 1 = 6 - 10 + 4 = 0\): Die Vektoren stehen senkrecht aufeinander.</p><p class="komm">Falsch? Leitprogramm <a href="skalarprodukt.html">Skalarprodukt</a></p>', ''),
    ('0e', 2, r'Löse das Gleichungssystem: (I) \(2t - s = 4\), (II) \(t + 3s = 9\).',
     r'<p>Aus (I): \(s = 2t - 4\). In (II): \(t + 6t - 12 = 9\), also \(t = 3\) und \(s = 2\). Probe in (II): \(3 + 6 = 9\) ✓</p><p class="komm">Falsch? Leitprogramm <a href="gleichungssysteme.html">Gleichungssysteme</a></p>', ''),
]) + '''
      <div class="merk" style="margin-top:10px">
        <div class="titel">So zählst du deine Punkte</div>
        <p>Vergleich jede Teilantwort mit der Lösung und zähl <b>ganze Punkte</b>:</p>
        <ul>
          <li><b>Mehrere Werte in einer Aufgabe:</b> Alle richtig → volle Punktzahl. Ein Wert falsch → ein Punkt weniger, mindestens 0.</li>
          <li><b>Rechenweg stimmt, Ergebnis nicht</b> (ein Vorzeichen, ein Zahlendreher): die Hälfte der Punkte dieser Teilaufgabe, aufgerundet.</li>
          <li><b>Ansatz fehlt</b> oder die Antwort beantwortet eine andere Frage: 0 Punkte für diese Teilaufgabe.</li>
          <li><b>Andere richtige Schreibweise</b> (ein anderer Stützpunkt, ein Vielfaches des Richtungsvektors, Bruch statt Dezimalzahl): zählt voll.</li>
        </ul>
      </div>
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme zu den falschen Aufgaben, dann Kapitel 1. Ist 0e falsch, zuerst dort nachholen — ohne Gleichungssysteme geht Kapitel 3 nicht. Ist 0d falsch: Ohne Skalarprodukt fehlt dir in den Kapiteln 4 und 5 das Werkzeug. Dieselbe Zählweise gilt für die Aufgaben der Kapitel; sie sind Übung, kein Test — entscheidend ist, ob du den Weg verstanden hast.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/geraden-im-raum/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.3 · K1–K2</span><span class="zeit">≈ 50 min · 28 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Rund 50 Minuten. Teil A (G1–G4) ohne Taschenrechner: Der Lehrplan verlangt numerisch einfache Fälle «ohne Hilfsmittel». Teil B (G5–G6) mit Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — mit dem Punkteraster im Bewertungspaket selbst, zusammen mit einer Lehrperson, oder wahlweise von einer KI. Für den KI-Weg die Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Paket hochladen. Das Paket enthält die Musterlösung: erst nach dem Lösen öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>25 – 28 P</td><td>Die Teile dieses Tests sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>19 – 24 P</td><td>Den schwächsten Teil nochmals: Simulation und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>13 – 18 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 12 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 Seilbahn (Parametergleichung, Punkt, Länge) → 1; G2 Punktprobe und fehlende Koordinate → 2; G3 Lage und Schnittpunkt, windschief → 3; G4 dieselbe Gerade oder echt parallel → 2 und 3; G5 Schnittwinkel und senkrecht → 4; G6 kleinster Abstand zum Sensor, Zeit und Strecke → 1 und 5</p>
          <p><b>Noch gezielter — nach Fehlerart:</b> Ortsvektor statt Verbindungsvektor als Richtung (G1) → Kapitel 1; nur eine Zeile geprüft (G2) → Kapitel 2; derselbe Buchstabe für beide Parameter oder dritte Zeile nicht geprüft (G3) → Kapitel 3, «Häufige Fehler»; kollinear erkannt, aber Punktprobe ausgelassen (G4) → Kapitel 2, «Eine Gerade, viele Gleichungen»; stumpfer Winkel als Schnittwinkel (G5) → Kapitel 4; Abstand zum Stützpunkt statt zum Lotfusspunkt (G6) → Kapitel 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-3">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/vektorgeometrie.html">Lernpfad 4.3 Zwei- und dreidimensionale Vektorgeometrie</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Geraden in Ebene und Raum, Version 1.0 (27.12.2026). Gebaut aus
     scripts/lp/geraden-im-raum/seite.py — Änderungen dort, nicht in dieser Datei.

     RLP-BM 2030, Schwerpunktfach 4.3 «Vektorgeometrie» (Lerngebiet 4, Geometrie), Kompetenzen wörtlich
     (Quelle ../Math-SP.pdf, S. 4; von den sieben Punkten zu 4.3 gehören die letzten zwei hierher,
     die übrigen zu den Leitprogrammen Vektoren in Komponenten, Skalarprodukt und Ebenen im Raum):
       K1  die Parametergleichung einer Geraden aufstellen und die gegenseitige Lage von zwei Geraden
           bestimmen, in numerisch einfachen Fällen ohne, in schwierigen mit Hilfsmitteln
       K2  Längen-, Winkel- und Abstandsprobleme lösen: numerisch einfache Fälle und geometrisch
           einfache Lagen auch ohne Hilfsmittel, numerisch schwierige Fälle und geometrisch
           komplizierte Lagen mit Hilfsmitteln

     Kompetenzmatrix  Kompetenz → Kapitel → Gesamttest:
       K1 → 1, 2, 3 → G1 (Parametergleichung aus zwei Punkten, Punkt zum Parameterwert),
                      G2 (Punktprobe, fehlende Koordinate), G3 (Lage, Schnittpunkt, windschief begründen),
                      G4 (dieselbe Gerade, echt parallel, Gleichung nach Vorgabe)
       K2 → 1, 4, 5 → G1c (Länge einer Strecke), G5 (Schnittwinkel, senkrecht), G6 (Abstand Punkt–Gerade,
                      Bewegung: Zeit, Tempo und Strecke)
     Kein Kapitelziel ohne Kompetenz, keine Kompetenz ohne Kapitel und Testaufgabe.

     Planung (Minuten):
       0  Vorwissen (Vortest, 10 P)                         10
       1  Die Gerade als Fahrplan               K1          40   Clip 3 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 11 (12 P)
       2  Punktprobe, viele Gleichungen         K1          40   wie oben (12 P, Warum-Aufgabe 2d)
       3  Gegenseitige Lage                     K1          65   Clip 4 · Tüfteln 9 · Kontrolle 4 · Festhalten 8 · Üben 18 · Aufgaben 22 (15 P)
       4  Schnittwinkel                         K2          35   Clip 3 · Tüfteln 7 · Kontrolle 4 · Festhalten 4 · Üben 7 · Aufgaben 10 (12 P)
       5  Abstand Punkt–Gerade                  K2          45   Clip 3 · Tüfteln 8 · Kontrolle 4 · Festhalten 6 · Üben 12 · Aufgaben 12 (12 P)
       ✓  Gesamttest (28 P)                                 50
       Summe 285 min — sechs bis sieben Lektionen (Durchsicht 27.12.2026: Kapitel 3 mit mindestens sechs von Hand
       gelösten Gleichungssystemen und der Gesamttest waren zu knapp gerechnet).

     Abgrenzung. Vorwissen aus den Leitprogrammen Vektoren in Komponenten (SP 4.3a: Ortsvektor,
     Verbindungsvektor, Betrag, kollinear), Skalarprodukt (SP 4.3b: Skalarprodukt, Winkel zwischen
     Vektoren, senkrecht), Gleichungssysteme (GF 2.3: zwei Gleichungen, zwei Unbekannte), Lineare
     Funktionen (GF 3.2: Steigung — hier nur der eine Satz m = u2/u1, den die Themenseite zieht) und
     Raumgeometrie-Grundlagen (SP 4.1: die Lagen schneidend, parallel, windschief am Körper, ohne
     Koordinaten). Das wird mit einem Satz aufgerufen und im Vortest geprüft, nicht neu hergeleitet;
     keine feste Aufgabe von dort kommt hier wieder vor. Zugewinn: Parametergleichung, Punktprobe,
     Lage rechnerisch mit zwei Parametern, Schnittwinkel mit Betrag, Lotfusspunkt und Abstand.
     Kern: Kapitel 1–5. Vertiefung: Bewegung mit Tempo (Kapitel 1, Übung «Bewegung», 1d), Bahnschnitt
     ohne Zusammenstoss (3d), Fehlersuche (4d), Begründung des kürzesten Wegs (5d).
     Weggelassen, weil im Leitprogramm Ebenen im Raum (SP 4.3d): Ebenen, Durchstosspunkt, Lage
     Gerade–Ebene. Weggelassen, weil der Lehrplan es nicht verlangt: Abstand windschiefer Geraden
     (auf der Themenseite als Ergänzung, in der Simulation von Kapitel 3 nur als Bild der Lücke),
     Abstand paralleler Geraden als eigenes Verfahren, Normalen- und Koordinatenform, Vektorprodukt.

     Konventionen wie Themenseite SP 4.3c: g: r = r_A + t·u mit Stützvektor r_A, Richtungsvektor u,
     Parameter t ∈ ℝ; zweite Gerade mit Parameter s; Spalten in der Ebene als \\binom, im Raum als
     pmatrix; Punkte A(x | y | z); Lotfusspunkt F, Abstand d = |PF|; Schnittwinkel φ mit Betrag im
     Zähler, 0° ≤ φ ≤ 90°. Bewusst anders als die Themenseite: Sie rundet Winkel einmal auf eine
     (Beispiel 4: 63.4°), einmal auf zwei Dezimalen (A3d: 63.43°) — hier durchgehend zwei Dezimalen,
     gerundete Werte immer mit «≈». Sie nennt die Lage «echt parallel»; so auch hier.
     Rechner: nur, was clips/g2-3-ti30x-sys-solv.json (System aus zwei Gleichungen) und
     clips/g1-4-ti30x-modus.json (Kopfzeile DEG) belegen; kein Vektor-Modus, keine Tastenfolgen.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip
     mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen.
     Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/geraden-im-raum/*.tex). Verfahren: HOWTO-leitprogramme.md. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Geraden in Ebene und Raum</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 285 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.3</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Gerade als Fahrplan</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Punktprobe</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Gegenseitige Lage</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Schnittwinkel</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Abstand, Lotfusspunkt</span></a></li>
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
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach 4.3 (Wortlaut des Lehrplans)</p>
        <ul>
          <li><b>K1</b> die Parametergleichung einer Geraden aufstellen und die gegenseitige Lage von zwei Geraden bestimmen, in numerisch einfachen Fällen ohne, in schwierigen mit Hilfsmitteln</li>
          <li><b>K2</b> Längen-, Winkel- und Abstandsprobleme lösen: numerisch einfache Fälle und geometrisch einfache Lagen auch ohne Hilfsmittel, numerisch schwierige Fälle und geometrisch komplizierte Lagen mit Hilfsmitteln</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in eigenen Leitprogrammen: Vektoren und ihre Rechenregeln — <a href="vektoren-komponenten.html">Vektoren: Begriff und Komponenten</a>; Skalarprodukt und Winkel zwischen Vektoren — <a href="skalarprodukt.html">Skalarprodukt</a>; Ebenen, Durchstosspunkt und die Lage von Gerade und Ebene — <a href="ebenen-im-raum.html">Ebenen im Raum</a>.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Geraden in Ebene und Raum · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 40 · K3 65 · K4 35 · K5 45 · Gesamttest 50 = 285 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Ein Satzzeichen direkt hinter einer Formel bleibt an ihr (sonst steht es allein auf der nächsten Zeile).
body = re.sub(r'(\\\((?:(?!\\\(|\\\))[^<>]){1,80}\\\))([.,;:!?])(?=[\s<])', r'<span class="nb">\1\2</span>', body)

# ------------------------------------------------------------------ Sperrliste
# Jede Gerade und jedes Vektorpaar an fester Stelle (Seite, Leisten, Clips, Gesamttest, Bewertungspaket, Themenseite,
# andere Leitprogramme) ist für die Zufallsübungen gesperrt. Die Liste wird NICHT von Hand geführt: sperre.py liest
# die Quellen — den Seiteninhalt bekommt es von hier — und bildet die Schlüssel in der Normalform von seite.js.
sys.path.insert(0, SP)
import sperre  # noqa: E402
FEST = sperre.fest(body)

js = open(SP + 'seite.js').read()
assert '[/*FEST*/]' in js
assert len(FEST) == len(set(FEST)), 'FEST enthält Dubletten'
js = js.replace('[/*FEST*/]', '[' + ', '.join("'%s'" % k for k in FEST) + ']')
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen,', len(FEST), 'gesperrte Schlüssel')
