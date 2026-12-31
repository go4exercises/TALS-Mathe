"""Baut leitprogramme/funktionen-transformationen.html aus einer Kapitelbeschreibung (26.12.2026).

  python3 scripts/lp/funktionen-transformationen/seite.py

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

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/funktionen-transformationen.html'
CSS_MARKE = '\n/* ════════ Funktionen: Graphen und Transformationen'
JS_MARKE = '<script>\n/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/polynomfunktionen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Polynomfunktionen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Polynomfunktionen</title>',
                      '<title>Leitprogramm Funktionen: Graphen und Transformationen</title>')
    alt = alt.replace('lp-polynom-', 'lp-funktionentransformationen-')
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

CSS = CSS_MARKE + ''' (26.12.2026) — Kapitelmuster wie Polynomfunktionen ════════
   Grundgerüst (Leiste, Übungen, Minigrafen, Festhalten, PDF-Weg) wie dort. Eigen sind die
   Farben der Bausteine und die zweiteilige Simulation in Kapitel 5. */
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
.kompetenzen .ohm{font-size:.72rem;padding:1px 7px;border-radius:999px;background:var(--orange-hell);border:1px solid var(--orange-rand);white-space:nowrap}
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke;font-family:var(--sans);font-size:11px}
.hilfs-schalter,.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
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
.sl-grp.akz-grau{--akz:var(--tinte-2)}
.sim input[type=range]:disabled{opacity:.4}
/* Farben im ganzen Leitprogramm: blau = die Kurve f und ihr Faktor a, orange = Verschiebung u
   und Stellen auf der x-Achse, grün = Verschiebung v, Werte, Lösungsbereich und Extremwert,
   rot = Gegenbeispiel, Tinte = Grundkurve (gestrichelt), zweite Funktion g, Asymptoten,
   gegebene Punkte. Dieselben Farben tragen die Clips (farbe 1/2/3/4/5) und die Regler. */
.sim .normal{stroke-dasharray:5 4;stroke:var(--tinte-2);fill:none;stroke-width:1.4;opacity:.7}
.sim .asym,svg.mini .asym{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:4 3;fill:none}
.sim .zielkurve{stroke:var(--gruen);stroke-width:5;opacity:.38;fill:none;stroke-dasharray:none}
.sim .kurve.g2,svg.mini .kurve.g2{stroke:var(--tinte-2)}
.sim .lot{stroke:var(--tinte-2);stroke-width:1.2;stroke-dasharray:3 3;fill:none}
svg.mini .lot{stroke:var(--tinte-2);stroke-width:1;stroke-dasharray:3 3;fill:none}
.sim .stelle{stroke:var(--orange);stroke-width:1.6;fill:none;stroke-dasharray:5 4}
.sim .dbalken{stroke:var(--orange);stroke-width:6;stroke-linecap:round;opacity:.85}
.sim .wbalken,svg.mini .wbalken{stroke:var(--gruen);stroke-width:6;stroke-linecap:round;opacity:.85}
.sim .streifen{fill:var(--orange-hell);opacity:.55;stroke:none}
.sim .streifen.gut{fill:var(--gruen-hell);opacity:.7}
.sim .feld{fill:var(--gruen-hell);stroke:var(--gruen);stroke-width:1.6}
.p-x{fill:var(--orange)} .p-y{fill:var(--gruen)} .p-pkt{fill:var(--tinte)} .p-f{fill:var(--blau)} .p-rot{fill:var(--rot)}
.p-spur{fill:var(--gruen);opacity:.4}
.sim .p-geist{fill:var(--tinte-2);opacity:.45}
svg.mini .p-pkt{fill:var(--tinte)} svg.mini .p-f{fill:var(--blau)} svg.mini .p-x{fill:var(--orange)}
.mini-reihe svg.mini{background:var(--karte)}
.sim-formel{line-height:1.6}
.sim-formel .teil{color:var(--tinte-2)}
.sim-formel .tx-rot{color:var(--rot)}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)}
#sim5 > svg{max-width:400px}
table.werttab{margin:8px 0 8px;border-collapse:collapse;font-family:var(--mono);font-size:.88rem}
table.werttab th,table.werttab td{padding:3px 10px;border-bottom:1px solid var(--linie);text-align:right}
table.werttab th{font-family:var(--sans);font-size:.76rem;font-weight:700;color:var(--tinte-2)}
table.werttab tr.um td{background:var(--gruen-hell)}
table.werttab.eng th,table.werttab.eng td{padding:3px 5px}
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
          {'<svg class="mini gross ue-bild" role="img" aria-label="Graph zur Aufgabe"></svg>' if bild else ''}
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 3.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../schwerpunkt/s3-1-grundlagen.html'


def ck(name, titel):
    return ('s3-1-lp-' + name, titel)


# ------------------------------------------------------------------ Sperrliste
# Jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Seite, Leisten, Clips, Gesamttest, Bewertungspaket,
# Themenseite), ist für die Zufallsübungen gesperrt. Die Liste wird NICHT von Hand geführt: sperre.py (im selben
# Ordner) liest die Quellen und bildet die Schlüssel in der Normalform von seite.js; sie entsteht bei jedem Lauf
# dieses Skripts neu. Sichten: python3 scripts/lp/funktionen-transformationen/sperre.py (Schlüssel mit Herkunft).
# Gegenprobe: pruef-eigen.mjs würfelt je Typ 20 000-mal gegen eine zweite, von Hand geschriebene Aufstellung.
import sys
sys.path.insert(0, SP)
import sperre  # noqa: E402
FEST = sperre.fest()

# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Eine von acht Grundkurven, dazu ein Punkt, der auf der Kurve zur eingestellten Stelle x fährt"></svg>
        <div class="sl-row">
          {regler('s1', 'k', 'Kurve', 1, 8, 1, 1, 'blau')}
          {regler('s1', 'x', 'x', -5, 7, 0.5, 1, 'orange')}
        </div>
      </figure>'''
fest1 = r'''      <div class="tabhuelle">
        <table class="gesetze formen">
          <thead><tr><th>Grundfunktion</th><th>\(D\)</th><th>\(W\)</th><th>markante Punkte</th><th>Erkennungszeichen</th></tr></thead>
          <tbody>
            <tr><td>\(y = x\)</td><td>\(\mathbb{R}\)</td><td>\(\mathbb{R}\)</td><td>\((0 \mid 0)\), \((1 \mid 1)\)</td><td class="wort">Gerade durch den Ursprung</td></tr>
            <tr><td>\(y = x^2\)</td><td>\(\mathbb{R}\)</td><td>\([0;\, \infty[\)</td><td>\((0 \mid 0)\), \((\pm 1 \mid 1)\), \((\pm 2 \mid 4)\)</td><td class="wort">Parabel, Scheitel im Ursprung, symmetrisch zur \(y\)-Achse</td></tr>
            <tr><td>\(y = x^3\)</td><td>\(\mathbb{R}\)</td><td>\(\mathbb{R}\)</td><td>\((0 \mid 0)\), \((1 \mid 1)\), \((-1 \mid -1)\)</td><td class="wort">steigt überall, im Ursprung flach, punktsymmetrisch zum Ursprung</td></tr>
            <tr><td>\(y = \sqrt{x}\)</td><td>\([0;\, \infty[\)</td><td>\([0;\, \infty[\)</td><td>\((0 \mid 0)\), \((1 \mid 1)\), \((4 \mid 2)\)</td><td class="wort">beginnt im Ursprung (Startpunkt), steigt immer langsamer</td></tr>
            <tr><td>\(y = \dfrac{1}{x}\)</td><td>\(\mathbb{R} \setminus \{0\}\)</td><td>\(\mathbb{R} \setminus \{0\}\)</td><td>\((1 \mid 1)\), \((-1 \mid -1)\)</td><td class="wort">Hyperbel aus zwei Ästen; beide Achsen sind Asymptoten</td></tr>
            <tr><td>\(y = a^x\) (\(a \gt 0\), \(a \neq 1\))</td><td>\(\mathbb{R}\)</td><td>\(]0;\, \infty[\)</td><td>\((0 \mid 1)\), \((1 \mid a)\)</td><td class="wort">für \(a \gt 1\) steigt sie immer schneller, für \(a \lt 1\) fällt die Kurve; die \(x\)-Achse ist Asymptote; keine Nullstelle</td></tr>
            <tr><td>\(y = \log_a x\) (\(a \gt 1\))</td><td>\(]0;\, \infty[\)</td><td>\(\mathbb{R}\)</td><td>\((1 \mid 0)\), \((a \mid 1)\)</td><td class="wort">steigt immer langsamer; die \(y\)-Achse ist Asymptote</td></tr>
            <tr><td>\(y = \sin x\)</td><td>\(\mathbb{R}\)</td><td>\([-1;\, 1]\)</td><td>\((0 \mid 0)\), \(\left(\frac{\pi}{2} \mid 1\right)\), \((\pi \mid 0)\)</td><td class="wort">Welle, wiederholt sich nach \(2\pi\) (\(x\) im Bogenmass)</td></tr>
          </tbody>
        </table>
      </div>
      <div class="festhalten">
        <div class="merk">
          <div class="titel">Skizzieren ohne Hilfsmittel</div>
          <p>Jede Grundfunktion hat einen <b>Steckbrief</b>: Definitionsmenge \(D\), Wertemenge \(W\), zwei oder drei markante Punkte und ein Erkennungszeichen. Wer den Steckbrief kennt, braucht keine Wertetabelle.</p>
          <ol class="schritte">
            <li><b>Markante Punkte</b> eintragen — sie liegen auf Gitterpunkten.</li>
            <li><b>Ränder und Asymptoten</b>: Wo beginnt die Kurve, wo hat sie eine Lücke, welcher Geraden nähert sie sich?</li>
            <li><b>Verlauf</b> glatt durchziehen: steigend oder fallend, immer schneller oder immer langsamer.</li>
          </ol>
          <p>Eine <b>Asymptote</b> ist eine Gerade, der sich der Graph weit aussen oder an einer Lücke beliebig nähert.</p>
          <p>\(\cos x\) sieht aus wie \(\sin x\), beginnt aber im Hochpunkt \((0 \mid 1)\). Exponential- und Logarithmuskurve mit derselben Basis sind Spiegelbilder an der Geraden \(y = x\): Aus \((1 \mid 2)\) auf \(y = 2^x\) wird \((2 \mid 1)\) auf \(y = \log_2 x\). \(\lg x\) ist die Kurzschreibweise für \(\log_{10} x\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(2^x\) und \(x^2\) verwechseln. Bei \(x^2\) steht die Variable unten: eine Parabel durch \((0 \mid 0)\). Bei \(2^x\) steht sie im Exponenten: eine Exponentialkurve durch \((0 \mid 1)\), die nie null wird. An der Stelle \(-1\) sieht man den Unterschied sofort: \((-1)^2 = 1\), aber \(2^{-1} = 0.5\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 4, r'Berechne ohne Rechner: (i) den Wert von \(y = 2^x\) an der Stelle \(-3\); (ii) den Wert von \(y = \sqrt{x}\) an der Stelle \(0.09\); (iii) den Wert von \(y = \log_2 x\) an der Stelle \(\frac{1}{16}\); (iv) den Wert von \(y = \dfrac{1}{x}\) an der Stelle \(-0.2\).',
     r'<p>(i) \(2^{-3} = \dfrac{1}{2^3} = 0.125\)</p><p>(ii) \(\sqrt{0.09} = 0.3\), denn \(0.3^2 = 0.09\)</p><p>(iii) \(\log_2 \frac{1}{16} = -4\), denn \(2^{-4} = \frac{1}{16}\)</p><p>(iv) \(\dfrac{1}{-0.2} = -5\)</p>', ''),
    ('1b', 3, r'Skizziere \(y = \sqrt{x}\) und \(y = \dfrac{1}{x}\) in je ein Koordinatensystem. Trag zuerst je drei Punkte ein, die auf Gitterpunkten oder halben Kästchen liegen.',
     r'<p>\(y = \sqrt{x}\): \((0 \mid 0)\), \((1 \mid 1)\), \((4 \mid 2)\); die Kurve beginnt im Ursprung und steigt immer langsamer.</p><p>\(y = \dfrac{1}{x}\): \((1 \mid 1)\), \((-1 \mid -1)\), \((2 \mid 0.5)\); zwei Äste, die sich beiden Achsen nähern.</p>'
     + mini('<svg class="mini gross" data-g="wurzel,1,0,0" data-fenster="-1,6,-2,5" data-punkte="0,0;1,1;4,2"></svg><svg class="mini gross" data-g="hyp,1,0,0" data-fenster="-4,4,-4,4" data-punkte="1,1;-1,-1;2,0.5"></svg>'), ''),
    ('1c', 3, r'Welche Grundfunktion ist es? Gib die Gleichung an. (i) Exponentialkurve durch \((0 \mid 1)\) und \((3 \mid 8)\); (ii) \(D = \,]0;\, \infty[\), der Graph läuft durch \((1 \mid 0)\) und \((9 \mid 2)\); (iii) punktsymmetrisch zum Ursprung, überall definiert, durch \((2 \mid 8)\).',
     r'<p>(i) \(y = 2^x\): \(2^3 = 8\).</p><p>(ii) \(y = \log_3 x\): Nur der Logarithmus hat \(D = \,]0;\, \infty[\) und die Nullstelle \(1\); \(\log_3 9 = 2\), weil \(3^2 = 9\).</p><p>(iii) \(y = x^3\): \(2^3 = 8\). Die Hyperbel ist auch punktsymmetrisch, aber bei \(0\) nicht definiert.</p>', ''),
    ('1d', 2, r'Begründe mit dem Steckbrief: Warum hat \(y = 2^x\) keine Nullstelle, \(y = \log_2 x\) aber eine?',
     r'<p>\(2^x\) hat die Wertemenge \(]0;\, \infty[\): Eine Potenz mit positiver Basis ist immer positiv, die \(x\)-Achse ist nur Asymptote.</p><p>\(\log_2 x\) hat die Wertemenge \(\mathbb{R}\); der Wert \(0\) wird bei \(x = 1\) angenommen, weil \(2^0 = 1\).</p>', ''),
])
k1 = kapitel(1, 'grundgraphen', 'Acht Grundkurven im Steckbrief', 'K1', 40,
             r'Du erkennst die Graphen der elementaren Funktionen an ihrem Steckbrief und skizzierst sie ohne Hilfsmittel — aus markanten Punkten, Rändern und Asymptoten.',
             ck('grundgraphen', 'Graphen verwandeln: acht Grundkurven, acht Steckbriefe'),
             sim1, ck('kontrolle-grundgraphen', 'Graphen verwandeln: Kontrollfragen zu den Grundkurven'),
             fest1, [uebung('grundwert', 'Wert einer Grundfunktion — ohne Rechner'), uebung('steckbrief', 'Steckbrief einer Grundfunktion'),
                     uebung('graf-erkennen', 'Grundkurve erkennen', True)],
             auf1, f'<a href="{TS}#typen">Themenseite 3.1, Elementare Funktionen</a> mit der <a href="{TS}#anim-galerie">Grundfunktionen-Galerie</a>. Die einzelnen Funktionstypen im Detail: Leitprogramme <a href="potenz-wurzelfunktionen.html">Potenz- und Wurzelfunktionen</a>, <a href="exp-log-funktionen.html">Exponential- und Logarithmusfunktionen</a>, <a href="trigonometrische-funktionen.html">Trigonometrische Funktionen</a>.')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Eine Grundkurve gestrichelt und dieselbe Kurve verschoben; ein markierter Punkt und die Asymptoten wandern mit"></svg>
        <label class="hilfs-schalter"><input type="checkbox" checked> Grundkurve zeigen</label>
        <div class="sl-row">
          {regler('s2', 'k', 'Kurve', 1, 4, 1, 1, 'blau')}
          {regler('s2', 'u', 'u', -5, 5, 1, 0, 'orange')}
          {regler('s2', 'v', 'v', -5, 5, 1, 0, 'gruen')}
        </div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Verschieben: \(y = f(x - u) + v\)</div>
          <p>Aus dem Graphen von \(y = f(x)\) wird der Graph von \(y = f(x - u) + v\), indem jeder Punkt um \(u\) nach rechts und um \(v\) nach oben wandert:</p>
          <p>\[(x_0 \mid y_0) \;\longmapsto\; (x_0 + u \mid y_0 + v)\]</p>
          <p>Negatives \(u\) schiebt nach links, negatives \(v\) nach unten. Die Form der Kurve bleibt gleich.</p>
          <p>Du kennst das von der Parabel: In \(y = (x - x_s)^2 + y_s\) ist \(u = x_s\) und \(v = y_s\) — der Scheitel wandert aus dem Ursprung nach \((x_s \mid y_s)\). Neu: Es gilt für jede Funktion.</p>
          <p><b>Alles wandert mit:</b> Startpunkt, Asymptoten, Definitionsmenge und Wertemenge. Beispiel \(y = \sqrt{x - 3} + 1\): Startpunkt \((3 \mid 1)\), \(D = [3;\, \infty[\), \(W = [1;\, \infty[\).</p>
          <p><b>Ablesen am Graphen:</b> \(u\) und \(v\) stehen dort, wohin der Ankerpunkt der Grundkurve gewandert ist — bei Wurzel und \(x^3\) der Punkt aus dem Ursprung, bei der Hyperbel der Kreuzungspunkt der Asymptoten. Bei der Exponentialkurve zeigt die waagrechte Asymptote \(y = v\), und der Punkt \((0 \mid 1)\) ist nach \((u \mid 1 + v)\) gewandert; bei der Logarithmuskurve zeigt die senkrechte Asymptote \(x = u\), und der Punkt \((1 \mid 0)\) ist nach \((1 + u \mid v)\) gewandert.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(y = \sqrt{x + 3}\) schiebt nicht nach rechts, sondern um \(3\) nach <b>links</b>: \(x + 3 = x - (-3)\), also \(u = -3\). Die Probe: Der Startpunkt liegt dort, wo der Ausdruck unter der Wurzel null ist — bei \(x = -3\). Die Zahl bei \(x\) wirkt gegenläufig, die Zahl ausserhalb gleichsinnig.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 14, [
    ('2a', 3, r'Wie entsteht der Graph aus seiner Grundkurve, und wohin wandert der genannte Punkt? (i) \(y = (x - 4)^3 + 1\), Punkt \((0 \mid 0)\); (ii) \(y = 2^{x + 3}\), Punkt \((0 \mid 1)\); (iii) \(y = \dfrac{1}{x} - 2\), Punkt \((1 \mid 1)\)',
     r'<p>(i) \(y = x^3\) um \(4\) nach rechts und \(1\) nach oben: \((4 \mid 1)\).</p><p>(ii) \(y = 2^x\) um \(3\) nach links (\(u = -3\)): \((-3 \mid 1)\).</p><p>(iii) \(y = \dfrac{1}{x}\) um \(2\) nach unten: \((1 \mid -1)\).</p>', ''),
    ('2b', 3, r'Skizziere \(y = \sqrt{x - 1} - 2\). Gib Startpunkt, \(D\), \(W\) und die Nullstelle an.',
     r'<p>Wurzelkurve um \(1\) nach rechts und \(2\) nach unten: Startpunkt \((1 \mid -2)\), \(D = [1;\, \infty[\), \(W = [-2;\, \infty[\).</p><p>Nullstelle: \(\sqrt{x - 1} = 2\) gibt \(x - 1 = 4\), also \(x_0 = 5\). Probe: \(\sqrt{4} - 2 = 0\).</p>'
     + mini('<svg class="mini gross" data-g="wurzel,1,1,-2" data-fenster="-1,7,-4,4" data-punkte="1,-2;2,-1;5,0"></svg>'), ''),
    ('2c', 3, r'Der Graph ist eine verschobene Hyperbel \(y = \dfrac{1}{x - u} + v\). Gib die Asymptoten, die Gleichung und die Definitionsmenge an.',
     r'<p>Asymptoten \(x = 2\) und \(y = 1\), also \(u = 2,\ v = 1\): \(y = \dfrac{1}{x - 2} + 1\).</p><p>\(D = \mathbb{R} \setminus \{2\}\). Probe mit dem Punkt \((3 \mid 2)\): \(\dfrac{1}{1} + 1 = 2\).</p>',
     mini('<svg class="mini gross" data-g="hyp,1,2,1" data-asym="x=2;y=1" data-fenster="-3,6,-4,5" data-punkte="3,2;1,0"></svg>')),
    ('2d', 3, r'Gegeben ist \(y = \log_2(x + 4) - 1\). Gib die Asymptote, die Definitionsmenge und die Nullstelle an.',
     r'<p>\(y = \log_2 x\) um \(4\) nach links und \(1\) nach unten. Die Asymptote \(x = 0\) wandert mit: \(x = -4\); \(D = \,]{-}4;\, \infty[\).</p><p>Nullstelle: \(\log_2(x + 4) = 1\) gibt \(x + 4 = 2\), also \(x_0 = -2\).</p>', ''),
    ('2e', 2, r'Warum schiebt \(y = f(x - 2)\) den Graphen von \(f\) nach <b>rechts</b>, obwohl in der Klammer ein Minus steht? Begründe mit der Frage: An welcher Stelle hat die neue Funktion den Wert, den \(f\) an der Stelle \(0\) hat?',
     r'<p>Die neue Funktion rechnet an der Stelle \(x\) den Wert \(f(x - 2)\) aus. Den Wert \(f(0)\) liefert sie also erst an der Stelle \(x = 2\), denn \(2 - 2 = 0\); den Wert \(f(1)\) an der Stelle \(3\), und so weiter.</p><p>Jeder Wert von \(f\) erscheint um \(2\) später — jeder Punkt des Graphen liegt um \(2\) weiter rechts.</p>', ''),
])
k2 = kapitel(2, 'verschieben', 'Verschieben', 'K5 · K1', 45,
             r'Du verschiebst einen Graphen waagrecht und senkrecht, liest \(u\) und \(v\) aus Gleichung und Graph und sagst, wohin Punkte, Asymptoten, \(D\) und \(W\) wandern.',
             ck('verschieben', 'Graphen verwandeln: die ganze Kurve verschieben'),
             sim2, ck('kontrolle-verschieben', 'Graphen verwandeln: Kontrollfragen zum Verschieben'),
             fest2, [uebung('anker', 'Wohin wandert der Punkt?'), uebung('graf-uv', 'Verschiebung am Graphen ablesen', True),
                     uebung('asym', 'Asymptote angeben')],
             auf2, f'<a href="{TS}#theorie">Themenseite 3.1, Transformationen</a> mit dem <a href="{TS}#anim-transformationen">Transformations-Labor</a>')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Eine Grundkurve gestrichelt und dieselbe Kurve gestreckt, gespiegelt und verschoben"></svg>
        <label class="sim-schalter"><input type="checkbox"> an der y-Achse spiegeln (x → −x)</label>
        <label class="hilfs-schalter"><input type="checkbox" checked> Grundkurve zeigen</label>
        <div class="sl-row">
          {regler('s3', 'k', 'Kurve', 1, 4, 1, 1, 'grau')}
          {regler('s3', 'a', 'a', 0, 7, 1, 5, 'blau')}
          {regler('s3', 'u', 'u', -4, 4, 1, 0, 'orange')}
          {regler('s3', 'v', 'v', -4, 4, 1, 0, 'gruen')}
        </div>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Strecken und Spiegeln: \(y = a \cdot f(x - u) + v\)</div>
          <p>Der Faktor \(a\) multipliziert jeden \(y\)-Wert der Grundkurve:</p>
          <ul>
            <li>\(|a| \gt 1\): in \(y\)-Richtung <b>gestreckt</b>; \(0 \lt |a| \lt 1\): <b>gestaucht</b>;</li>
            <li>\(a \lt 0\): zusätzlich an der \(x\)-Achse <b>gespiegelt</b>.</li>
          </ul>
          <p>Zusammen mit der Verschiebung: \[(x_0 \mid y_0) \;\longmapsto\; (x_0 + u \mid a \cdot y_0 + v)\] Zuerst wird gestreckt, dann verschoben — \(v\) wird nicht mitgestreckt.</p>
          <p><b>Spiegeln an der \(y\)-Achse:</b> \(x\) durch \(-x\) ersetzen. Aus \(y = 2^x\) wird \(y = 2^{-x}\), aus \((1 \mid 2)\) wird \((-1 \mid 2)\).</p>
          <p><b>Reihenfolge bei der Spiegelung an der \(y\)-Achse:</b> Sie vertauscht nicht mit dem Verschieben nach rechts oder links. <i>Erst verschieben, dann spiegeln:</i> In \(y = \sqrt{x - 2}\) überall \(x\) durch \(-x\) ersetzen gibt \(y = \sqrt{-x - 2}\) — Startpunkt \((-2 \mid 0)\), die Kurve läuft nach links. <i>Erst spiegeln, dann verschieben:</i> \(y = \sqrt{-x}\) um \(2\) nach rechts gibt \(y = \sqrt{-(x - 2)} = \sqrt{-x + 2}\) — Startpunkt \((2 \mid 0)\). Zwei verschiedene Kurven. Der Schalter in der Simulation ersetzt \(x\) durch \(-x\) in der ganzen eingestellten Gleichung, spiegelt also die schon verschobene Kurve.</p>
          <p><b>Vom Graphen zur Gleichung:</b></p>
          <ol class="schritte">
            <li><b>Typ</b> erkennen (Kapitel 1).</li>
            <li><b>\(u\) und \(v\)</b> am Ankerpunkt oder an den Asymptoten ablesen (Kapitel 2).</li>
            <li><b>\(a\)</b> mit einem zweiten Gitterpunkt berechnen: Koordinaten einsetzen, nach \(a\) auflösen.</li>
            <li><b>Probe</b> mit einem dritten Punkt.</li>
          </ol>
          <p>Beispiel: Wurzelkurve mit Startpunkt \((1 \mid -3)\) durch \((5 \mid 1)\). Einsetzen in \(y = a\sqrt{x - 1} - 3\): \(1 = a \cdot \sqrt{4} - 3\), also \(a = 2\).</p>
          <p><b>Sonderfall Exponentialkurve:</b> Bei ihr leistet eine Verschiebung nach rechts dasselbe wie ein Stauchen: \(2^{x - 1} = 2^x \cdot 2^{-1} = 0.5 \cdot 2^x\). Dieselbe Kurve hat darum mehrere Gleichungen mit \(a\) und \(u\). Eindeutig wird es ohne \(u\): Die Gleichung heisst \(y = a \cdot 2^x + v\); \(v\) zeigt die Asymptote, \(a\) folgt aus einem Punkt.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die beiden Spiegelungen verwechseln. \(-\sqrt{x}\) klappt die Wurzelkurve nach <b>unten</b> (an der \(x\)-Achse): \(D\) bleibt \([0;\, \infty[\). \(\sqrt{-x}\) klappt sie nach <b>links</b> (an der \(y\)-Achse): \(D\) wird \(]{-}\infty;\, 0]\). Das Minus vor der Funktion ändert die Werte, das Minus bei \(x\) ändert die Stellen.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 15, [
    ('3a', 3, r'Beschreib Schritt für Schritt, wie aus \(y = \sqrt{x}\) der Graph von \(y = -2\sqrt{x + 1} + 3\) entsteht. Gib \(D\) und \(W\) an.',
     r'<p>Mit dem Faktor \(2\) in \(y\)-Richtung strecken, an der \(x\)-Achse spiegeln <span style="white-space:nowrap">(\(a = -2\)),</span> dann um \(1\) nach links und \(3\) nach oben verschieben.</p><p>Startpunkt \((-1 \mid 3)\), von dort fällt die Kurve: \(D = [-1;\, \infty[\), \(W = \,]{-}\infty;\, 3]\).</p>'
     + mini('<svg class="mini gross" data-g="wurzel,-2,-1,3" data-fenster="-3,6,-4,5" data-punkte="-1,3;0,1;3,-1"></svg>'), ''),
    ('3b', 4, r'Bestimme die Gleichung der gezeichneten Hyperbel \(y = \dfrac{a}{x - u} + v\). Die markierten Punkte liegen auf Gitterpunkten. Mach die Probe mit einem zweiten Punkt.',
     r'<p>Asymptoten \(x = 1\) und \(y = -2\): \(u = 1\), \(v = -2\).</p><p>Punkt \((2 \mid 1)\) einsetzen: \(1 = \dfrac{a}{2 - 1} - 2\), also \(a = 3\): \(y = \dfrac{3}{x - 1} - 2\).</p><p>Probe mit \((4 \mid -1)\): \(\dfrac{3}{3} - 2 = -1\). Und mit \((0 \mid -5)\): \(\dfrac{3}{-1} - 2 = -5\).</p>',
     mini('<svg class="mini gross" data-g="hyp,3,1,-2" data-asym="x=1;y=-2" data-fenster="-4,6,-7,3" data-punkte="2,1;4,-1;0,-5"></svg>')),
    ('3c', 3, r'Eine Exponentialkurve \(y = a \cdot 2^x + v\) hat die Asymptote \(y = -3\) und läuft durch \((1 \mid 1)\). Bestimme \(a\) und \(v\) und den \(y\)-Achsenabschnitt.',
     r'<p>Die Asymptote gibt \(v = -3\). Punkt einsetzen: \(1 = a \cdot 2^1 - 3\), also \(a = 2\): \(y = 2 \cdot 2^x - 3\).</p><p>\(y\)-Achsenabschnitt: \(2 \cdot 2^0 - 3 = -1\).</p>', ''),
    ('3d', 3, r'Der Graph von \(y = 2^x\) wird gespiegelt: (i) an der \(x\)-Achse; (ii) an der \(y\)-Achse; (iii) an beiden Achsen. Gib jeweils die Gleichung an und sag, wohin der Punkt \((1 \mid 2)\) wandert.',
     r'<p>(i) \(y = -2^x\); \((1 \mid -2)\)</p><p>(ii) \(y = 2^{-x}\); \((-1 \mid 2)\)</p><p>(iii) \(y = -2^{-x}\); \((-1 \mid -2)\)</p><p class="komm">\(2^{-x}\) ist dasselbe wie \(0.5^x\): Die gespiegelte Kurve fällt.</p>', ''),
    ('3e', 2, r'Lea sagt: «In \(y = 3\sqrt{x} + 2\) wird der Startpunkt \((0 \mid 0)\) der Wurzelkurve zuerst um \(2\) angehoben und dann mit \(3\) gestreckt. Er liegt also bei \((0 \mid 6)\).» Was stimmt nicht? Begründe, warum \(v\) nicht mitgestreckt wird.',
     r'<p>Einsetzen von \(x = 0\): \(3 \cdot \sqrt{0} + 2 = 2\). Der Startpunkt liegt bei \((0 \mid 2)\).</p><p>Punkt vor Strich: Zuerst wird der Wert der Grundkurve mit \(a = 3\) multipliziert, erst danach kommt \(v = 2\) dazu. \(v\) steht ausserhalb des Produkts und wird darum nicht mitgestreckt. Leas Reihenfolge gehört zu einer anderen Gleichung: \(y = 3(\sqrt{x} + 2) = 3\sqrt{x} + 6\).</p>', ''),
])
k3 = kapitel(3, 'strecken-spiegeln', 'Strecken, spiegeln — und die Gleichung finden', 'K5 · K1', 50,
             r'Du streckst, stauchst und spiegelst Graphen, deutest \(a\), \(u\) und \(v\) in \(y = a \cdot f(x - u) + v\) und bestimmst aus einem Graphen seine Gleichung.',
             ck('strecken-spiegeln', 'Graphen verwandeln: strecken, stauchen, spiegeln'),
             sim3, ck('kontrolle-strecken-spiegeln', 'Graphen verwandeln: Kontrollfragen zu Strecken und Spiegeln'),
             fest3, [uebung('bildpunkt', 'Punkt mitnehmen: strecken, dann verschieben'), uebung('a-bestimmen', 'Den Faktor a berechnen'),
                     uebung('graf-gleichung', 'Vom Graphen zur Gleichung', True)],
             auf3, f'<a href="{TS}#theorie">Themenseite 3.1, Transformationen</a>. Dieselbe Form bei einzelnen Funktionstypen: Leitprogramme <a href="quadratische-funktionen.html">Quadratische Funktionen</a> (Scheitelform), <a href="potenz-wurzelfunktionen.html#k3">Potenz- und Wurzelfunktionen, Kapitel 3</a>, <a href="betragsfunktionen.html">Betragsfunktionen</a>, <a href="trigonometrische-funktionen.html">Trigonometrische Funktionen</a>.')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 300" role="img" aria-label="Zwei Graphen f und g und ein einstellbares Intervall auf der x-Achse; die Anzeige sagt, wie f im Intervall zu g liegt"></svg>
        <div class="sl-row">
          {regler('s4', 'p', 'Paar', 1, 3, 1, 1, 'grau')}
          {regler('s4', 'a', 'linke Grenze', -5, 7, 0.5, -1, 'orange')}
          {regler('s4', 'b', 'rechte Grenze', -5, 7, 0.5, 1, 'orange')}
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Gleichung und Ungleichung am Graphen</div>
          <p>Schnittpunkte zweier Graphen berechnest du wie bisher: gleichsetzen, lösen, einsetzen. Neu ist, was die Schnittstellen leisten: Schnittstellen und Definitionslücken teilen die \(x\)-Achse in Abschnitte; in jedem Abschnitt entscheidet ein Testwert, welcher Graph oben liegt.</p>
          <ul>
            <li>\(f(x) = g(x)\): die <b>Schnittstellen</b>;</li>
            <li>\(f(x) \lt g(x)\): alle \(x\), über denen der Graph von \(f\) <b>unter</b> dem von \(g\) liegt;</li>
            <li>\(f(x) \gt g(x)\): alle \(x\), über denen er <b>darüber</b> liegt.</li>
          </ul>
          <p><b>Ungleichung lösen:</b></p>
          <ol class="schritte">
            <li>Schnittstellen berechnen und Definitionslücken notieren.</li>
            <li>In jedem Abschnitt <b>einen Testwert</b> einsetzen.</li>
            <li>Lösungsmenge als Intervall schreiben. Bei \(\leq\) und \(\geq\) gehören die Schnittstellen dazu, eine Lücke nie.</li>
          </ol>
          <p>Beispiel \(x^2 - 3 \lt x - 1\): Schnittstellen aus \(x^2 - x - 2 = 0\) sind \(-1\) und \(2\), Lücken gibt es keine. Testwert \(0\): \(-3 \lt -1\) stimmt. Testwerte \(-2\) und \(3\): \(1 \lt -3\) und \(6 \lt 2\) stimmen nicht. \(\mathbb{L} = \,]{-}1;\, 2[\).</p>
          <p>Beispiel mit Lücke, \(\dfrac{2}{x} \gt x + 1\): Schnittstellen aus \(2 = x^2 + x\), also \(x^2 + x - 2 = 0\): \(-2\) und \(1\). Dazu die Lücke bei \(0\) — das gibt vier Abschnitte.</p>
          <table class="werttab eng">
            <tr><th>Abschnitt</th><th>Testwert</th><th>2/x</th><th>x + 1</th><th>gilt?</th></tr>
            <tr class="um"><td class="nb">x &lt; −2</td><td>−4</td><td>−0.5</td><td>−3</td><td>ja</td></tr>
            <tr><td class="nb">−2 &lt; x &lt; 0</td><td>−1</td><td>−2</td><td>0</td><td>nein</td></tr>
            <tr class="um"><td class="nb">0 &lt; x &lt; 1</td><td>0.5</td><td>4</td><td>1.5</td><td>ja</td></tr>
            <tr><td class="nb">x &gt; 1</td><td>2</td><td>1</td><td>3</td><td>nein</td></tr>
          </table>
          <p>\(\mathbb{L} = \,]{-}\infty;\, -2[ \,\cup\, ]0;\, 1[\). An der Lücke wechselt die Lage, ohne dass sich die Graphen schneiden.</p>
          <p><b>Wie viele Lösungen?</b> Steigt \(f\) überall und fällt \(g\) überall, gibt es höchstens eine Schnittstelle. So hat \(2^x = 6 - x\) nur die Lösung \(2\).</p>
        </div>
        <div class="merk">
          <div class="titel">Schnittstelle einkreisen mit der Tabelle</div>
          <p>Manche Gleichungen lassen sich nicht nach \(x\) auflösen, etwa \(2^x = 5 - x\). Dann wird die Schnittstelle mit der Wertetabelle des TI-30X Pro MathPrint eingekreist — nicht am Graphen abgelesen. Das Vorgehen kennst du aus <a href="funktionen-grundlagen.html#k4">Funktionen: Grundlagen, Kapitel 4 und 5</a>; hier stehen zwei Funktionen nebeneinander.</p>
          <ol class="schritte">
            <li>Taste <code>table</code>, Zeile <code>1:Add/Edit Func</code>; bei <code>f(x)=</code> und <code>g(x)=</code> die beiden Terme eintippen.</li>
            <li><b>Grob suchen:</b> <code>Start</code> \(0\), <code>Step</code> \(1\). Zwischen welchen Zeilen wechselt \(f\) von «kleiner als \(g\)» zu «grösser als \(g\)» oder umgekehrt? Hier zwischen \(1\) und \(2\). Bei durchgehenden Graphen liegt dort eine Schnittstelle; an einer Definitionslücke kann die Lage auch ohne Schnittstelle wechseln.</li>
            <li><b>Verfeinern:</b> <code>Start</code> \(1\), <code>Step</code> \(0.1\) — der Wechsel liegt zwischen \(1.7\) und \(1.8\). Dann <code>Start</code> \(1.7\), <code>Step</code> \(0.01\).</li>
          </ol>
          <table class="werttab">
            <tr><th>x</th><th>f(x) = 2ˣ</th><th>g(x) = 5 − x</th><th></th></tr>
            <tr><td>1.6</td><td>3.031</td><td>3.4</td><td>f &lt; g</td></tr>
            <tr class="um"><td>1.7</td><td>3.249</td><td>3.3</td><td>f &lt; g</td></tr>
            <tr class="um"><td>1.8</td><td>3.482</td><td>3.2</td><td>f &gt; g</td></tr>
            <tr><td>1.9</td><td>3.732</td><td>3.1</td><td>f &gt; g</td></tr>
          </table>
          <p>Mit Step \(0.01\) liegt der Wechsel zwischen \(1.71\) und \(1.72\). Welche der beiden Zahlen ist die Lösung auf zwei Dezimalen? Das entscheidet der <b>Wert in der Mitte</b> (<code>Start</code> \(1.715\)): \(f(1.715) \approx 3.2830 \lt g(1.715) = 3.285\). Bei \(1.715\) liegt \(f\) noch unter \(g\), die Lösung liegt also über \(1.715\): \(x \approx 1.72\).</p>
          <p>Stehen in einer Zeile zwei gleiche Werte, ist die Stelle genau getroffen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Lösung einer Ungleichung sind <b>Stellen auf der \(x\)-Achse</b>, nicht Punkte und nicht \(y\)-Werte. Und ohne Testwert ist die Richtung geraten: Ob «zwischen» oder «ausserhalb» der Schnittstellen gilt, zeigt erst das Einsetzen.</p>
        </div>
      </div>
      ''' + clipkarte('g3-1-ti30x-wertetabelle', 'Rechner: die Wertetabelle vom TI-30X Pro MathPrint füllen lassen')
auf4 = test('t4', 'Aufgaben · Kapitel 4', 18, [
    ('4a', 5, r'Gegeben sind \(f(x) = \dfrac{4}{x}\) und \(g(x) = x - 3\). (i) Berechne die Schnittpunkte. (ii) Für welche \(x\) gilt \(f(x) \gt g(x)\)? Denk an die Definitionslücke.',
     r'<p>(i) \(\dfrac{4}{x} = x - 3\); mit \(x\) multiplizieren (\(x \neq 0\)): \(4 = x^2 - 3x\), also \(x^2 - 3x - 4 = 0\) und \((x - 4)(x + 1) = 0\).</p><p>\(x_1 = -1\), \(x_2 = 4\); einsetzen in \(g\): \(S_1(-1 \mid -4)\), \(S_2(4 \mid 1)\).</p><p class="komm">Probe in \(f\): \(\dfrac{4}{-1} = -4\), \(\dfrac{4}{4} = 1\).</p><p>(ii) Schnittstellen \(-1\) und \(4\), Lücke bei \(0\): vier Abschnitte. Testwert \(-2\): \(-2 \gt -5\) stimmt. Testwert \(-0.5\): \(-8 \gt -3.5\) stimmt nicht. Testwert \(1\): \(4 \gt -2\) stimmt. Testwert \(5\): \(0.8 \gt 2\) stimmt nicht.</p><p>\(\mathbb{L} = \,]{-}\infty;\, -1[ \,\cup\, ]0;\, 4[\)</p>', ''),
    ('4b', 4, r'Gegeben sind \(f(x) = x^2 - 2x - 3\) und \(g(x) = -x + 3\). Für welche \(x\) gilt \(f(x) \geq g(x)\)? Gib die Lösungsmenge mit Intervallen an und deute sie am Graphen.',
     r'<p>Schnittstellen: \(x^2 - 2x - 3 = -x + 3\) gibt \(x^2 - x - 6 = 0\), also \((x - 3)(x + 2) = 0\): \(-2\) und \(3\).</p><p>Testwert \(0\): \(f(0) = -3\), \(g(0) = 3\) — die Ungleichung stimmt dort nicht. Testwert \(4\): \(f(4) = 5 \geq g(4) = -1\) stimmt; Testwert \(-3\): \(f(-3) = 12 \geq 6\) stimmt.</p><p>\(\mathbb{L} = \,]{-}\infty;\, -2] \cup [3;\, \infty[\). Am Graphen: Dort liegt die Parabel auf oder über der Geraden.</p>'
     + mini('<svg class="mini gross" data-q="1,-2,-3;0,-1,3" data-fenster="-4,5,-5,9" data-punkte="-2,5;3,0" data-ym="5"></svg>'), ''),
    ('4c', 3, r'(i) Zeig, dass \(x = 2\) eine Lösung von \(2^x = 6 - x\) ist. (ii) Begründe ohne Rechnung, warum es keine zweite Lösung gibt. (iii) Gib die Lösungsmenge von \(2^x \gt 6 - x\) an.',
     r'<p>(i) \(2^2 = 4\) und \(6 - 2 = 4\).</p><p>(ii) \(y = 2^x\) steigt überall, \(y = 6 - x\) fällt überall: Die Graphen können sich höchstens einmal schneiden.</p><p>(iii) Rechts von der Schnittstelle liegt die Exponentialkurve über der Geraden (Testwert \(3\): \(8 \gt 3\)): \(\mathbb{L} = \,]2;\, \infty[\).</p>', ''),
    ('4d', 3, r'Die Gleichung \(x^3 = 5 - x\) lässt sich nicht durch Umformen lösen. Kreis die Lösung mit der Wertetabelle des Rechners auf zwei Dezimalen ein. Schreib auf, zwischen welchen Zeilen der Wechsel liegt.',
     r'<p>\(f(x) = x^3\), \(g(x) = 5 - x\). Start \(0\), Step \(1\): \(f(1) = 1 \lt g(1) = 4\), \(f(2) = 8 \gt g(2) = 3\) — Wechsel zwischen \(1\) und \(2\).</p><p>Start \(1\), Step \(0.1\): \(f(1.5) = 3.375 \lt 3.5\), \(f(1.6) = 4.096 \gt 3.4\).</p><p>Start \(1.5\), Step \(0.01\): \(f(1.51) \approx 3.443 \lt 3.49\), \(f(1.52) \approx 3.512 \gt 3.48\). Die Lösung liegt zwischen \(1.51\) und \(1.52\).</p><p>Wert in der Mitte: \(f(1.515) \approx 3.4773 \lt g(1.515) = 3.485\). Bei \(1.515\) liegt \(f\) noch unter \(g\), die Lösung liegt über \(1.515\): \(x \approx 1.52\).</p><p class="komm">Weil \(x^3\) steigt und \(5 - x\) fällt, ist es die einzige Lösung.</p>', ''),
    ('4e', 3, r'Im Bild sind die Parabel \(f\) (blau) und die Gerade \(g\) gezeichnet; die markierten Schnittpunkte liegen auf Gitterpunkten. (i) Lies die Schnittstellen ab und gib die Lösungsmenge von \(f(x) \leq g(x)\) an. (ii) Bestätige beide Schnittstellen durch Einsetzen in \(f(x) = x^2 - 4x + 5\) und \(g(x) = x + 1\), und prüf einen Testwert.',
     r'<p>(i) Schnittpunkte \((1 \mid 2)\) und \((4 \mid 5)\), also Schnittstellen \(1\) und \(4\). Dazwischen liegt die Parabel unter der Geraden, an den Schnittstellen sind die Werte gleich: \(\mathbb{L} = [1;\, 4]\).</p><p>(ii) \(f(1) = 1 - 4 + 5 = 2\) und \(g(1) = 2\); \(f(4) = 16 - 16 + 5 = 5\) und \(g(4) = 5\). Testwert \(2\): \(f(2) = 1 \leq g(2) = 3\) stimmt. Ausserhalb, Testwert \(0\): \(f(0) = 5 \leq g(0) = 1\) stimmt nicht.</p>',
     mini('<svg class="mini gross" data-q="1,-4,5;0,1,1" data-fenster="-2,7,-1,8" data-punkte="1,2;4,5" data-xm="1,4" data-ym="2,5" aria-label="Parabel f und Gerade g; sie schneiden sich in den Gitterpunkten (1 | 2) und (4 | 5), dazwischen liegt die Parabel unter der Geraden"></svg>')),
])
k4 = kapitel(4, 'ungleichung-sehen', 'Gleichungen und Ungleichungen am Graphen', 'K2 · K3', 55,
             r'Du berechnest Schnittpunkte auch bei krummen Graphen, deutest \(f(x) \lt g(x)\) als «liegt darunter», gibst Lösungsmengen als Intervalle an und kreist nicht auflösbare Schnittstellen mit der Tabelle ein.',
             ck('ungleichung-sehen', 'Graphen verwandeln: wo eine Kurve unter der anderen liegt'),
             sim4, ck('kontrolle-ungleichung-sehen', 'Graphen verwandeln: Kontrollfragen zu Ungleichungen am Graphen'),
             fest4, [uebung('schnitt-parabeln', 'Zwei Parabeln schneiden'), uebung('ungleichung', 'Ungleichung mit Testwert lösen'),
                     uebung('einkreisen', 'Schnittstelle in der Tabelle einkreisen')],
             auf4, f'<a href="{TS}#theorie">Themenseite 3.1, Schnittpunkte, Gleichungen und Ungleichungen</a> mit dem <a href="{TS}#anim-ungleichungen">Ungleichungs-Labor</a>. Schnittpunkte von Geraden und Parabeln von Grund auf: Leitprogramm <a href="funktionen-grundlagen.html#k5">Funktionen: Grundlagen, Kapitel 5</a>.')

# ------------------------------------------------------------------ Kapitel 5
sim5 = f'''      <figure class="sim sim-gross" id="sim5">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 300 360" role="img" aria-label="Oben ein Rechteck, dessen Breite x sich einstellen lässt; unten die Zielgrösse zu jeder besuchten Breite als Punkt"></svg>
        <label class="hilfs-schalter"><input type="checkbox"> Kurve der Zielfunktion zeigen</label>
        <div class="sl-row">
          {regler('s5', 's', 'Aufgabe', 1, 3, 1, 1, 'grau')}
          {regler('s5', 'i', 'x', 0, 24, 1, 6, 'orange')}
        </div>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Extremwertaufgabe in fünf Schritten</div>
          <ol class="schritte">
            <li><b>Skizze und Variable:</b> Was lässt sich frei wählen? Das wird \(x\).</li>
            <li><b>Zielgrösse:</b> Was soll möglichst gross oder klein werden? Formel aufschreiben — sie enthält meist noch zwei Variablen.</li>
            <li><b>Nebenbedingung:</b> Was ist fest vorgegeben? Nach der zweiten Variablen auflösen.</li>
            <li><b>Zielfunktion:</b> einsetzen — jetzt hängt die Zielgrösse nur noch von \(x\) ab. <b>Definitionsmenge</b> dazuschreiben: Welche \(x\) sind im Sachverhalt möglich?</li>
            <li><b>Extremum bestimmen</b> und Antwortsatz mit allen gefragten Grössen.</li>
          </ol>
          <p>Beispiel: Mit \(40\) m Zaun ein Rechteck an einer Mauer. Zielgrösse \(A = x \cdot y\) — zwei Variablen. Nebenbedingung \(2x + y = 40\), also \(y = 40 - 2x\); Zielfunktion \(A(x) = x(40 - 2x)\). Beide Seiten sind positiv: \(x \gt 0\) und \(40 - 2x \gt 0\), also \(D = \,]0;\, 20[\).</p>
          <p><b>Ist die Zielfunktion quadratisch</b>, kennst du den Rest aus <a href="quadratische-funktionen.html#k5">Quadratische Funktionen, Kapitel 5</a>: Das Extremum liegt im Scheitel — ein Maximum, wenn die Parabel nach unten geöffnet ist, sonst ein Minimum. Hier: Nullstellen \(0\) und \(20\), Scheitel bei \(x = 10\) m; \(y = 20\) m, \(A = 200\ \text{m}^2\).</p>
          <p><b>Zwei Bedingungen gehören dazu:</b></p>
          <ul>
            <li>«Scheitel in der Mitte zwischen den Nullstellen» gilt nur, wenn die Parabel zwei Nullstellen hat — am einfachsten, wenn die Zielfunktion als Produkt geschrieben ist. Sonst: Scheitelform.</li>
            <li>Der Scheitel zählt nur, wenn er <b>in \(D\)</b> liegt. Sonst liegt das Extremum am <b>Rand</b> von \(D\).</li>
          </ul>
          <p>Beispiel zum Rand: Ist die Mauer nur \(12\) m lang, muss \(y = 40 - 2x \leq 12\) sein, also \(x \geq 14\): \(D = [14;\, 20[\). Der Scheitel bei \(x = 10\) liegt nicht in \(D\). Rechts vom Scheitel fällt die Parabel, die grösste Fläche liegt darum am linken Rand: \(x = 14\) m, \(y = 12\) m, \(A = 168\ \text{m}^2\).</p>
        </div>
        <div class="merk">
          <div class="titel">Nicht quadratisch: mit der Tabelle einkreisen</div>
          <p>Bei \(A(x) = x(9 - x^2)\) — Rechteck unter der Parabel \(y = 9 - x^2\) — gibt es keinen Scheitel zum Ausrechnen. Das Maximum wird mit der Tabelle des TI-30X Pro MathPrint eingekreist:</p>
          <ol class="schritte">
            <li><code>table</code>, <code>1:Add/Edit Func</code>, Term bei <code>f(x)=</code> eintippen.</li>
            <li><b>Grob absuchen:</b> <code>Start</code> \(0\), <code>Step</code> \(0.5\) über ganz \(D = \,]0;\, 3[\). Die Werte steigen bis \(10.125\) bei \(1.5\) und fallen danach.</li>
            <li><b>Umkehr finden:</b> Das Maximum liegt zwischen den Nachbarn des grössten Werts, hier zwischen \(1\) und \(2\).</li>
            <li><b>Verfeinern:</b> <code>Start</code> \(1\), <code>Step</code> \(0.1\); danach <code>Start</code> \(1.6\), <code>Step</code> \(0.01\).</li>
          </ol>
          <table class="werttab">
            <tr><th>x</th><th>A(x)</th></tr>
            <tr><td>1.6</td><td>10.304</td></tr>
            <tr class="um"><td>1.7</td><td>10.387</td></tr>
            <tr><td>1.8</td><td>10.368</td></tr>
          </table>
          <p>Mit Step \(0.01\): \(A(1.72) \approx 10.3916\), \(A(1.73) \approx 10.3923\), \(A(1.74) \approx 10.3920\). Also \(x \approx 1.73\) und \(A \approx 10.39\). Die Tabelle findet nur, was sie trifft — darum zuerst grob über ganz \(D\) und erst dann fein.</p>
          <p>Der Rechnerclip unten zeigt das Einkreisen an einem Zaun, der <b>rundum</b> steht: \(40\) m, \(A(x) = x(20 - x)\). Im Einführungsclip stand der Zaun an einer Mauer: \(A(x) = x(40 - 2x)\). Gleiche Zaunlänge, andere Nebenbedingung — darum andere Ergebnisse.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach der Stelle aufhören. Gefragt sind meist auch die zweite Seite und der Extremwert selbst — beides folgt durch Einsetzen. Und die Definitionsmenge nicht vergessen: Eine Seitenlänge ist positiv, und der Sachverhalt kann \(D\) weiter einschränken — dann kann das Extremum am Rand liegen.</p>
        </div>
      </div>
      ''' + clipkarte('g3-3-ti30x-scheitel-tabelle', 'Rechner: einen Extremwert in der Tabelle einkreisen (am Beispiel Scheitel)')
auf5 = test('t5', 'Aufgaben · Kapitel 5', 15, [
    ('5a', 4, r'Mit \(48\) m Zaun wird an einer Mauer ein rechteckiges Gehege abgesteckt und durch einen Zaun senkrecht zur Mauer in zwei Teile getrennt. An der Mauer braucht es keinen Zaun. Wie lang sind die Seiten, wenn die Fläche möglichst gross sein soll, und wie gross ist sie?',
     r'<p>\(x\): Seiten senkrecht zur Mauer (drei Stück), \(y\): Seite parallel zur Mauer. Zielgrösse \(A = x \cdot y\).</p><p>Nebenbedingung \(3x + y = 48\), also \(y = 48 - 3x\). Zielfunktion \(A(x) = x(48 - 3x)\), \(D = \,]0;\, 16[\).</p><p>Nullstellen \(0\) und \(16\), Scheitel bei \(x = 8\): \(y = 48 - 24 = 24\), \(A = 8 \cdot 24 = 192\).</p><p>Die Seiten senkrecht zur Mauer messen 8 m, die Seite parallel dazu 24 m; die Fläche beträgt 192 m².</p>', ''),
    ('5b', 4, r'Ein rechteckiges Beet wird rundum mit Randbrettern eingefasst; \(32\) m Bretter stehen bereit. Zwischen Hauswand und Weg ist das Beet höchstens \(5\) m tief: Für die Seite \(x\) gilt \(0 \lt x \leq 5\). (i) Stell die Zielfunktion für die Fläche auf und gib \(D\) an. (ii) Für welches \(x\) ist die Fläche am grössten, und wie gross ist sie? (iii) Warum liegt die grösste Fläche hier nicht im Scheitel?',
     r'<p>(i) Nebenbedingung \(2x + 2y = 32\), also \(y = 16 - x\). Zielfunktion \(A(x) = x(16 - x)\), \(D = \,]0;\, 5]\).</p><p>(ii) Nullstellen \(0\) und \(16\), Scheitel bei \(x = 8\) — nicht in \(D\). Die Parabel ist nach unten geöffnet und steigt links vom Scheitel: Auf \(D\) wächst die Fläche mit \(x\). Grösster Wert am rechten Rand: \(x = 5\), \(y = 11\), \(A = 5 \cdot 11 = 55\).</p><p>Das Beet ist 5 m tief und 11 m breit; die Fläche beträgt 55 m². Zum Vergleich: \(A(4) = 48\).</p><p>(iii) Der Scheitel \(x = 8\) wäre ein Quadrat von 8 m Seitenlänge — so tief darf das Beet nicht sein. Der Scheitel gibt das Extremum nur, wenn er in \(D\) liegt.</p>', ''),
    ('5c', 3, r'Aus einem Karton von 18 cm auf 28 cm werden an den Ecken Quadrate der Seite \(x\) weggeschnitten und die Ränder zu einer offenen Schachtel hochgeklappt. Stell die Zielfunktion für das Volumen auf, gib \(D\) an und kreis das grösste Volumen mit der Tabelle ein (\(x\) auf zwei Dezimalen).',
     r'<p>\(V(x) = x(18 - 2x)(28 - 2x)\), \(D = \,]0;\, 9[\).</p><p>Start \(1\), Step \(1\): \(V(3) = 792\), \(V(4) = 800\), \(V(5) = 720\) — Maximum zwischen \(3\) und \(5\).</p><p>Start \(3\), Step \(0.1\): \(V(3.5) = 808.5\), \(V(3.6) \approx 808.70\), \(V(3.7) \approx 807.93\) — zwischen \(3.5\) und \(3.7\).</p><p>Start \(3.5\), Step \(0.01\): \(V(3.56) \approx 808.741\), \(V(3.57) \approx 808.746\), \(V(3.58) \approx 808.742\). Also \(x \approx 3.57\) cm und \(V \approx 809\ \text{cm}^3\).</p>', ''),
    ('5d', 4, r'Ein rechteckiges Beet an einer Hauswand soll 50 m² gross werden. Eingezäunt werden nur die drei freien Seiten. \(x\) ist die Seite senkrecht zur Wand. (i) Stell die Zielfunktion für die Zaunlänge auf und kreis mit der Tabelle ein, für welches \(x\) am wenigsten Zaun nötig ist. (ii) Warum genügt die Tabelle mit Step \(0.1\) allein nicht für die Aussage «genau bei \(x = 5\)»?',
     r'<p>(i) Nebenbedingung \(x \cdot y = 50\), also \(y = \dfrac{50}{x}\). Zielfunktion \(L(x) = 2x + \dfrac{50}{x}\), \(D = \,]0;\, \infty[\).</p><p>Start \(1\), Step \(1\): \(L(4) = 20.5\), \(L(5) = 20\), \(L(6) \approx 20.33\) — Minimum zwischen \(4\) und \(6\).</p><p>Start \(4\), Step \(0.1\): \(L(4.9) \approx 20.004\), \(L(5) = 20\), \(L(5.1) \approx 20.004\) — Minimum zwischen \(4.9\) und \(5.1\); der kleinste Tabellenwert steht bei \(x = 5\).</p><p>Das Beet ist 5 m tief und 10 m breit; es braucht 20 m Zaun.</p><p>(ii) Die Tabelle zeigt nur die Stellen, die sie trifft. Sicher ist: Das Minimum liegt zwischen \(4.9\) und \(5.1\). Ob dazwischen ein noch kleinerer Wert liegt, sieht man ihr nicht an. Hier lässt es sich nachrechnen: \(L(x) - 20 = \dfrac{2x^2 - 20x + 50}{x} = \dfrac{2(x - 5)^2}{x}\). Für \(x \gt 0\) ist das nie negativ und nur bei \(x = 5\) null — \(20\) m ist wirklich der kleinste Wert.</p><p class="komm">Hier wird ein Minimum gesucht: Die Werte fallen zuerst und steigen dann wieder.</p>', ''),
])
k5 = kapitel(5, 'extremwert', 'Extremwertaufgaben', 'K4', 55,
             r'Du übersetzt eine Extremwertaufgabe in eine Zielfunktion mit Definitionsmenge und bestimmst das Extremum — über den Scheitel, wenn sie quadratisch ist und der Scheitel im zulässigen Bereich liegt, am Rand, wenn er ausserhalb liegt, und durch Einkreisen mit der Tabelle, wenn sie nicht quadratisch ist.',
             ck('extremwert', 'Graphen verwandeln: vom Sachverhalt zur Zielfunktion'),
             sim5, ck('kontrolle-extremwert', 'Graphen verwandeln: Kontrollfragen zu Extremwertaufgaben'),
             fest5, [uebung('nebenbedingung', 'Zielfunktion aufstellen'), uebung('zaun', 'Grösste Fläche über den Scheitel'),
                     uebung('tabelle-extremum', 'Maximum in der Tabelle einkreisen')],
             auf5, f'<a href="{TS}#theorie">Themenseite 3.1, Extremwertaufgaben</a> mit der Animation <a href="{TS}#anim-weide">Weide am Fluss</a>. Extremwertaufgaben mit quadratischer Zielfunktion von Grund auf: Leitprogramm <a href="quadratische-funktionen.html#k5">Quadratische Funktionen, Kapitel 5</a>.')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · GF 3.1 · 3.2 · 3.3 · SP 1.2 · 1.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Funktionswerte berechnen, Definitionsmenge angeben, Geraden und Parabeln lesen, quadratische Gleichungen und lineare Ungleichungen lösen — das kommt aus dem Grundlagenfach. Dazu aus dem Schwerpunktfach: Potenzen mit negativem Exponenten und Logarithmen ohne Rechner. Alles wird hier gebraucht, nicht neu erklärt.</p>
      <p class="komm">In Kapitel 1 kommt die Sinuskurve vor, mit \\(x\\) im Bogenmass (\\(\\pi\\) entspricht \\(180^\\circ\\)). Mehr als ihren Steckbrief brauchst du hier nicht; das Bogenmass steht im Vorwissen des Leitprogramms <a href="trigonometrische-funktionen.html#k0">Trigonometrische Funktionen</a>.</p>
''' + test('t0', 'Vortest', 12, [
    ('0a', 3, r'Gegeben ist \(f(x) = \sqrt{x + 3}\). Gib die Definitionsmenge an und berechne \(f(1)\) und \(f(6)\).',
     r'<p>\(D = [-3;\, \infty[\), denn verlangt ist \(x + 3 \geq 0\). \(f(1) = \sqrt{4} = 2\), \(f(6) = \sqrt{9} = 3\).</p><p class="komm">Falsch? Leitprogramm <a href="funktionen-grundlagen.html#k3">Funktionen: Grundlagen, Kapitel 1 und 3</a></p>', ''),
    ('0b', 2, r'Eine Gerade hat die Steigung \(1.5\) und den \(y\)-Achsenabschnitt \(-3\). Gib ihre Gleichung und ihre Nullstelle an.',
     r'<p>\(y = 1.5x - 3\); Nullstelle: \(1.5x = 3\), also \(x_0 = 2\).</p><p class="komm">Falsch? Leitprogramm <a href="lineare-funktionen.html">Lineare Funktionen</a></p>', ''),
    ('0c', 3, r'Gegeben ist die Parabel \(y = (x - 3)^2 - 4\). Gib den Scheitel an, sag, ob sie nach oben oder unten geöffnet ist, und berechne die Nullstellen.',
     r'<p>Scheitel \((3 \mid -4)\), nach oben geöffnet. Nullstellen: \((x - 3)^2 = 4\) gibt \(x - 3 = \pm 2\), also \(x_1 = 1\) und \(x_2 = 5\).</p><p class="komm">Falsch? Leitprogramm <a href="quadratische-funktionen.html">Quadratische Funktionen</a></p>', ''),
    ('0d', 2, r'Löse: (i) \(x^2 - x - 12 = 0\); (ii) \(3x - 4 \lt 8\) — Lösungsmenge als Intervall.',
     r'<p>(i) \((x - 4)(x + 3) = 0\): \(\mathbb{L} = \{-3;\, 4\}\). (ii) \(3x \lt 12\), also \(x \lt 4\): \(\mathbb{L} = \,]{-}\infty;\, 4[\).</p><p class="komm">Falsch? Themenseiten <a href="../grundlagen/g2-2b-quadratische-gleichungen.html">2.2b, Quadratische Gleichungen</a> und <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">1.2, Intervalle</a></p>', ''),
    ('0e', 2, r'Berechne ohne Rechner: (i) \(3^{-2}\); (ii) \(\log_5 25\).',
     r'<p>(i) \(3^{-2} = \dfrac{1}{3^2} = \dfrac{1}{9}\). (ii) \(\log_5 25 = 2\), denn \(5^2 = 25\).</p><p class="komm">Falsch? Leitprogramme <a href="potenzen-wurzeln.html#k1">Potenzen und Wurzeln, Kapitel 1</a> und <a href="logarithmen.html#k1">Logarithmen, Kapitel 1</a></p>', ''),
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
      <p class="komm">Weniger als 8 von 12 Punkten: zuerst die verlinkten Leitprogramme zu den falschen Aufgaben, dann Kapitel 1. Ist 0c oder 0d falsch, zuerst dort nachholen — ohne Scheitel und quadratische Gleichungen gehen die Kapitel 4 und 5 nicht. Ist 0e falsch: Ohne negative Exponenten und Logarithmen fehlen dir in Kapitel 1 die Werte der Exponential- und der Logarithmuskurve. Dieselbe Zählweise gilt für die Aufgaben der Kapitel; sie sind Übung, kein Test — entscheidend ist, ob du den Weg verstanden hast.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/funktionen-transformationen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 3.1 · K1–K5</span><span class="zeit">≈ 35 min · 24 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg. Rund 35 Minuten. Teil A (G1–G3) ohne Taschenrechner: Graphen erkennen, skizzieren und ihre Gleichung bestimmen verlangt der Lehrplan «auch ohne Hilfsmittel». Teil B (G4–G6) mit Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — mit dem Punkteraster im Bewertungspaket selbst, zusammen mit einer Lehrperson, oder wahlweise von einer KI. Für den KI-Weg die Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Paket hochladen. Das Paket enthält die Musterlösung: erst nach dem Lösen öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>21 – 24 P</td><td>Die Teile dieses Tests sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>16 – 20 P</td><td>Den schwächsten Teil nochmals: Simulation und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 15 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 Grundkurven erkennen → 1; G2 von der Gleichung zum Graphen → 2 und 3; G3 Fehlersuche an der Hyperbel → 3; G4 zwei Parabeln mit Ungleichung → 4; G5 Tabelle deuten und verfeinern → 4 (Einkreisen); G6 das grösste Paket → 5</p>
          <p><b>Noch gezielter — nach Fehlerart:</b> Kurven verwechselt (etwa Exponentialkurve und Parabel, Wurzel- und Logarithmuskurve) oder Definitionsmenge und Asymptoten falsch (G1) → Kapitel 1; Startpunkt in die falsche Richtung verschoben (G2) → Kapitel 2; an der falschen Achse gespiegelt oder Wertemenge falsch (G2) → Kapitel 3; falsche Angabe nicht gefunden, Vorzeichen von <i>u</i> oder Faktor <i>a</i> falsch (G3) → Kapitel 3, «Vom Graphen zur Gleichung»; Lösungsmenge der Ungleichung auf der falschen Seite oder Ränder falsch (G4) → Kapitel 4, Testwert; Tabelle nicht verfeinert oder ohne den Wert in der Mitte gerundet (G5) → Kapitel 4, Einkreisen; Zielfunktion oder Definitionsmenge falsch, nur grob gesucht oder nur die Stelle angegeben (G6) → Kapitel 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s3-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/funktionen-transformationen.html">Lernpfad Funktionen und Transformationen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Funktionen: Graphen und Transformationen, Version 1.0 (26.12.2026). Gebaut aus
     scripts/lp/funktionen-transformationen/seite.py — Änderungen dort, nicht in dieser Datei.

     RLP-BM 2030, Schwerpunktfach 3.1 «Grundlagen» (Lerngebiet 3, Funktionen), Kompetenzen wörtlich
     (Quelle ../Math-SP.pdf, S. 3; nur K1 trägt den Vermerk «auch ohne Hilfsmittel»):
       K1  aus der Gleichung einer elementaren Funktion den Graphen skizzieren und aus dem Graphen
           einer elementaren Funktion seine Funktionsgleichung bestimmen (auch ohne Hilfsmittel)
       K2  Schnittpunkte von Funktionsgraphen grafisch bestimmen und berechnen
       K3  Gleichungen und Ungleichungen mithilfe von Funktionen visualisieren und interpretieren
       K4  Extremwertaufgaben lösen
       K5  Funktionstransformationen (Verschiebungen, Spiegelungen, Streckungen/Stauchungen)
           algebraisch und grafisch durchführen, Parameter interpretieren

     Kompetenzmatrix  Kompetenz → Kapitel → Gesamttest:
       K1 → 1, 2, 3 → G1 (Grundkurven erkennen), G2 (skizzieren), G3 (Gleichung aus dem Graphen, Fehlersuche)
       K2 → 4 → G4 (zwei Parabeln schneiden), G5 (Schnittstelle einkreisen)
       K3 → 4 → G4 (Ungleichung, Lage deuten), G5 (Tabelle deuten)
       K4 → 5 → G6 (Paket, nicht quadratische Zielfunktion, Maximum mit der Tabelle)
       K5 → 2, 3 → G2 (verschieben, spiegeln), G3 (a, u, v deuten)
     Kein Kapitelziel ohne Kompetenz, keine Kompetenz ohne Kapitel und Testaufgabe.

     Planung (Minuten), nach der unabhängigen Prüfung aus den Teilen neu geschätzt:
       0  Vorwissen (Vortest, 12 P)                        10
       1  Acht Grundkurven im Steckbrief        K1         40   Clip 2 · Tüfteln 8 · Kontrolle 4 · Festhalten 5 · Üben 9 · Aufgaben 12 (12 P)
       2  Verschieben                           K5 K1      45   wie oben, Aufgaben 15 (14 P, mit Warum-Aufgabe 2e)
       3  Strecken, spiegeln, Gleichung finden  K5 K1      50   Festhalten 7 (Reihenfolge, Exponentialkurve) · Üben 12 · Aufgaben 15 (15 P, mit 3e)
       4  Gleichungen und Ungleichungen         K2 K3      55   Clips 3 · Rechnerclip g3-1-ti30x-wertetabelle 1:22 · Tüfteln 8 ·
                                                                Festhalten 9 (Lücken, Einkreisen bis zum Wert in der Mitte) · Üben 13 ·
                                                                Aufgaben 21 (18 P, mit Lücke 4a ii und Bild 4e)
       5  Extremwertaufgaben                    K4         55   Clips 3 · Rechnerclip g3-3-ti30x-scheitel-tabelle 1:28 · Tüfteln 8 ·
                                                                Festhalten 8 (Rand von D, Einkreisen) · Üben 10 · Aufgaben 25 (15 P;
                                                                5c und 5d mit mehreren Tabellendurchgängen)
       ✓  Gesamttest (24 P)                                35
       Summe 290 min — sechs bis sieben Lektionen.

     Abgrenzung. Vorwissen aus den Leitprogrammen Funktionen: Grundlagen (GF 3.1), Lineare
     Funktionen (GF 3.2) und Quadratische Funktionen (GF 3.3): Funktionsbegriff, D und W,
     f(x) = c am Graphen, Schnittpunkte Gerade/Gerade und Gerade/Parabel, Scheitelform. Das
     wird mit einem Satz aufgerufen, nicht neu hergeleitet; keine feste Aufgabe von dort
     kommt hier wieder vor. So auch die Extremwertaufgabe mit quadratischer Zielfunktion
     (Quadratische Funktionen, Kapitel 5): Hier neu sind die Nebenbedingung mit zwei Variablen,
     D aus dem Sachverhalt, das Extremum am Rand von D und nicht quadratische Zielfunktionen.
     Dazu aus dem Schwerpunktfach 1.2 und 1.3 (Leitprogramme Potenzen und Wurzeln, Logarithmen):
     negative Exponenten und Logarithmen ohne Rechner — im Vortest geprüft (0e). Zugewinn: Steckbriefe aller elementaren Funktionen, Transformation
     a·f(x − u) + v für beliebiges f samt Spiegelung an der y-Achse, Gleichung aus dem Graphen,
     Ungleichungen am Graphen mit Intervall-Lösungsmenge, Monotonie-Argument für die Anzahl
     Lösungen, Einkreisen mit der Tabelle, Extremwertaufgaben mit Nebenbedingung.
     Kern: Kapitel 1–5 wie geplant. Vertiefung: Spiegelung an der y-Achse (Kapitel 3),
     Minimum statt Maximum (Kapitel 5, Simulation C und Aufgabe 5d).
     Je Kapitel eine Warum-Aufgabe (1d, 2e, 3e, 4c ii, 5b iii und 5d ii) und eine Aufgabe am
     gegebenen Graphen (2c, 3b, 4e); Ungleichung über eine Definitionslücke in 4a (ii).
     Weggelassen, weil in den Leitprogrammen der einzelnen Funktionstypen: Potenzfunktionen
     mit beliebigem Exponenten und Wurzelfunktionen im Detail (3.2), Polynome und ihre
     Nullstellen (3.3), Exponential- und Logarithmusfunktionen mit Wachstum (3.4),
     trigonometrische Funktionen mit Periode und Amplitude (3.5), Betragsfunktionen (3.6).
     Streckung in x-Richtung nennt die Themenseite nicht — sie kommt bei den trigonometrischen
     Funktionen. Wurzel- und Exponentialgleichungen als Verfahren gehören zum Lerngebiet 2.

     Konventionen wie Themenseite SP 3.1: y = a·f(x − u) + v mit a blau, u orange, v grün;
     D, W; S(x | y); Intervalle [a; b] und ]a; b[. Abweichungen von der Themenseite, bewusst:
     Sie schreibt L, hier steht 𝕃 wie im STYLEGUIDE und in den übrigen Leitprogrammen; sie gibt
     Lösungsmengen von Ungleichungen als {x | …} an, hier als Intervalle (STYLEGUIDE §2.7);
     sie sagt in A6/A7 «lies ab» und in der Extremwert-Strategie «grafisch oder mit
     Wertetabelle» — hier wird nicht exakt Bestimmbares mit der Tabelle des TI-30X Pro
     MathPrint eingekreist und am Graphen nur auf Gitterpunkten abgelesen, mit Probe.
     Rechner: nur, was clips/g3-1-ti30x-wertetabelle.json und clips/g3-3-ti30x-scheitel-tabelle.json
     belegen (table, 1:Add/Edit Func, f(x)=, g(x)=, Start, Step).

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste → ③ Kontrollclip
     mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen.
     Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/funktionen-transformationen/*.tex). Verfahren: HOWTO-leitprogramme.md. -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Funktionen: Graphen und Transformationen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 290 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 3.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Grundkurven</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Verschieben</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Strecken, spiegeln</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Ungleichung am Graphen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Extremwerte</span></a></li>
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
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach 3.1 (Wortlaut des Lehrplans)</p>
        <ul>
          <li><b>K1</b> aus der Gleichung einer elementaren Funktion den Graphen skizzieren und aus dem Graphen einer elementaren Funktion seine Funktionsgleichung bestimmen <span class="ohm">auch ohne Hilfsmittel</span></li>
          <li><b>K2</b> Schnittpunkte von Funktionsgraphen grafisch bestimmen und berechnen</li>
          <li><b>K3</b> Gleichungen und Ungleichungen mithilfe von Funktionen visualisieren und interpretieren</li>
          <li><b>K4</b> Extremwertaufgaben lösen</li>
          <li><b>K5</b> Funktionstransformationen (Verschiebungen, Spiegelungen, Streckungen/Stauchungen) algebraisch und grafisch durchführen, Parameter interpretieren</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern in eigenen Leitprogrammen: die einzelnen Funktionstypen im Detail — <a href="potenz-wurzelfunktionen.html">Potenz- und Wurzelfunktionen</a>, <a href="polynomfunktionen.html">Polynomfunktionen</a>, <a href="exp-log-funktionen.html">Exponential- und Logarithmusfunktionen</a>, <a href="trigonometrische-funktionen.html">Trigonometrische Funktionen</a>, <a href="betragsfunktionen.html">Betragsfunktionen</a>. Gestreckt und gestaucht wird hier in \\(y\\)-Richtung; die Streckung in \\(x\\)-Richtung folgt im Leitprogramm <a href="trigonometrische-funktionen.html#k4">Trigonometrische Funktionen, Kapitel 4</a>.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Funktionen: Graphen und Transformationen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 45 · K3 50 · K4 55 · K5 55 · Gesamttest 35 = 290 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
js = open(SP + 'seite.js').read()
assert '[/*FEST*/]' in js
assert len(FEST) == len(set(FEST)), 'FEST enthält Dubletten'
js = js.replace('[/*FEST*/]', '[' + ', '.join("'%s'" % k for k in FEST) + ']')
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + js + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
