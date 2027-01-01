"""Baut leitprogramme/zahlen-grundoperationen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/zahlen-grundoperationen/seite.py

Leitprogramm zur Themenseite GF 1.2 (grundlagen/g1-2-zahlen-grundoperationen.html). Liest Kopf (inkl. <style>)
und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/lineare-gleichungen.html, mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-zahlen-grundoperationen-thema, lp-zahlen-grundoperationen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/zahlen-grundoperationen.html'
NAME = 'Zahlen und Grundoperationen'
MARKE = '\n/* ════════ Zahlen und Grundoperationen'
SKRIPT = '<script>\n/* Leitprogramm Zahlen und Grundoperationen —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/lineare-gleichungen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Lineare Gleichungen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-lineare-gleichungen-', 'lp-zahlen-grundoperationen-')
    alt = alt.replace('\n/* ════════ Lineare Gleichungen', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Lineare Gleichungen —', SKRIPT, 1)

kopf = alt[:alt.index('</style>')]
kopf = kopf[:kopf.index(MARKE)]
basis = alt[alt.index('<script>\n  window.MathJax'):alt.index(SKRIPT)]
# Footer erzeugt scripts/build-seo.py: hier bleiben die FUSS-Marken, wie sie sind (beim ersten Lauf leer).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
if not os.path.exists(ZIEL):
    fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
                  lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
                  fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Zahlen und Grundoperationen (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Rechenweg nach dem Umformer) wie im Leitprogramm Lineare
   Gleichungen. Farben: erste Zahl (a, Zähler, linke Grenze) blau, zweite Zahl (b, Nenner, rechte Grenze) und der
   Schritt orange, Ergebnis (Ort der Zahl, Menge, Abstand) grün, Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:560px}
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
.kompetenzen .ohm,.ohm{font-size:.72rem;padding:1px 7px;border-radius:999px;background:var(--orange-hell);border:1px solid var(--orange-rand);white-space:nowrap;font-family:var(--sans)}
.sim .pfeil{fill:var(--tinte-2)} svg.zgmini .pfeil{fill:var(--tinte-2)}
.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.sim-schalter-reihe{display:flex;flex-wrap:wrap;gap:2px 22px;justify-content:center}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--blau-hell);border:1px solid var(--blau-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select{font-family:var(--mono);font-size:.95rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.sim-formel{line-height:1.6}
.nb{white-space:nowrap}
@media (max-width:560px){.nb{white-space:normal}}
.tx-blau{color:var(--blau);font-weight:700} .tx-orange{color:var(--orange);font-weight:700} .tx-gruen{color:var(--gruen);font-weight:700}
.sim-erkl{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2)}
.periode{text-decoration:overline}
.sl-row{flex-wrap:wrap;gap:6px 18px}
.sl-grp{flex:1 1 230px;display:flex;gap:8px;align-items:center;min-width:0}
.sl-grp input[type=range]{flex:1;min-width:0}
.sl-grp label{white-space:nowrap}
.sl-grp.akz-blau input{accent-color:var(--blau)} .sl-grp.akz-blau .var{color:var(--blau);font-weight:700}
.sl-grp.akz-orange input{accent-color:var(--orange)} .sl-grp.akz-orange .var{color:var(--orange);font-weight:700}
.sl-grp .sl-val{min-width:2.4em;text-align:right}
/* Zahlengeraden: Simulationen und kleine Bilder in den Aufgaben */
.sim .achse,svg.zgmini .achse{stroke:var(--tinte-2);stroke-width:1.2}
svg.zgmini .skala{fill:var(--tinte-2);font-family:var(--sans);font-size:10px}
.zg-text{font-family:var(--sans);font-size:11px;font-weight:600;stroke:var(--karte);stroke-width:3.5px;paint-order:stroke}
circle.p-erg{fill:var(--gruen)} text.p-erg{fill:var(--gruen)}
circle.p-a{fill:var(--blau)} text.p-a{fill:var(--blau)}
text.p-b{fill:var(--orange)}
circle.p-n{fill:var(--tinte)} text.p-n{fill:var(--tinte)}
circle.p-ziel{fill:var(--karte);stroke:var(--gruen);stroke-width:1.8} text.p-ziel{fill:var(--gruen)}
.sim .lupe{stroke:var(--tinte-2);stroke-width:.8;stroke-dasharray:3 3}
.sim .senk{stroke:var(--gruen);stroke-width:1.2;stroke-dasharray:3 3}
.sim .menge{fill:none;stroke:var(--linie);stroke-width:1.4}
.sim .menge.aktiv{stroke:var(--gruen);stroke-width:2.4;fill:var(--gruen-hell)}
.sim .menge-name{fill:var(--tinte);font-family:var(--serif);font-size:14px}
.sim .reihe-name{fill:var(--tinte-2);font-family:var(--sans);font-size:10px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;paint-order:stroke;stroke:var(--karte);stroke-width:5px;stroke-linejoin:round}
.iv{stroke:var(--gruen);stroke-width:5;stroke-linecap:butt}
.iv.blass{opacity:.3}
.iv-spitze{fill:var(--gruen)} .iv-spitze.blass{opacity:.3}
.kl-a{fill:none;stroke:var(--blau);stroke-width:2.6} .kl-b{fill:none;stroke:var(--orange);stroke-width:2.6} .kl-n{fill:none;stroke:var(--tinte);stroke-width:2.4}
line.pf-zahl{stroke:var(--orange);stroke-width:1.6;stroke-dasharray:4 3} .pf-zahl.fuell{fill:var(--orange);stroke:none}
line.pf-schritt{stroke:var(--orange);stroke-width:2.8} .pf-schritt.fuell{fill:var(--orange);stroke:none}
svg.zgmini{display:block;width:100%;max-width:340px;height:auto;margin:8px 0 2px}
svg.zgmini .mini-titel{fill:var(--tinte);font-family:var(--sans);font-size:12px;font-weight:700}
.zg-reihe{display:flex;flex-wrap:wrap;gap:4px 22px}
/* Rechenweg (Kapitel 5): Verlauf wie im Heft — Term links, Regel rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;gap:4px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.9em}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--mono);font-size:.95rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px}
.uf-feld input{width:4.2em;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.uf-feld input.uf-menge{width:7em}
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
.sim-wahl{font-family:var(--sans);font-size:.88rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.wertetab{border-collapse:collapse;font-family:var(--sans);font-size:.9rem;margin:6px 0}
.wertetab td,.wertetab th{border:1px solid var(--linie);padding:3px 10px;text-align:center}
.tab-huelle{overflow-x:auto}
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
    """Der Rechenweg trägt seine Aufgaben selbst (Aufgabenleiste); die Knoten stehen in seite.js."""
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 1.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


def zg(von, bis, **extra):
    """Kleine Zahlengerade in einer Aufgabe (seite.js, svg.zgmini). Unterstriche werden zu Bindestrichen."""
    att = ''.join(f' data-{a}="{v}"' for a, v in extra.items())
    return f'<svg class="zgmini" data-von="{von}" data-bis="{bis}"{att}></svg>'


def zgreihe(*svgs):
    return '\n            <div class="zg-reihe">' + ''.join(svgs) + '</div>'


def regler(sid, p, name, farbe, mn, mx, wert, schritt=1):
    return (f'<div class="sl-grp akz-{farbe}"><label for="{sid}"><span class="var">{name}</span></label>'
            f'<input type="range" id="{sid}" data-p="{p}" min="{mn}" max="{mx}" step="{schritt}" value="{wert}"><span class="sl-val"></span></div>')


TA = '../grundlagen/g1-2-zahlen-grundoperationen.html'
T11 = '../grundlagen/g1-1-grundlagen.html'
N, Z, Q, RR = r'\mathbb{N}', r'\mathbb{Z}', r'\mathbb{Q}', r'\mathbb{R}'

# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 282" role="img" aria-label="Der Bruch p durch q auf der Zahlengeraden, darunter vergrössert der Abschnitt zwischen zwei ganzen Zahlen und die vier verschachtelten Zahlenmengen"></svg>
        <div class="sl-row">
          {regler('s1-p', 'p', 'Zähler p', 'blau', -12, 12, 3)}
          {regler('s1-q', 'q', 'Nenner q', 'orange', 1, 12, 4)}
        </div>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Vier Zahlenmengen</div>
          <ul>
            <li><b>Natürliche Zahlen</b> \(\mathbb{N} = \{0;\,1;\,2;\,3;\,\ldots\}\) — zum Zählen. Die Null gehört hier dazu (Themenseite).</li>
            <li><b>Ganze Zahlen</b> \(\mathbb{Z} = \{\ldots;\,-2;\,-1;\,0;\,1;\,2;\,\ldots\}\) — dazu die negativen.</li>
            <li><b>Rationale Zahlen</b> \(\mathbb{Q}\): alle Brüche \(\tfrac{p}{q}\) mit \(p \in \mathbb{Z}\), \(q \in \mathbb{N}\), \(q \neq 0\). Ihre Dezimalzahl bricht ab oder ist periodisch: \(\tfrac{1}{3} = 0.333\ldots = 0.\overline{3}\) — der Strich steht über den Ziffern, die sich ohne Ende wiederholen.</li>
            <li><b>Reelle Zahlen</b> \(\mathbb{R}\): alle Punkte der Zahlengeraden — die rationalen und die <b>irrationalen</b> wie \(\sqrt{2}\) und \(\pi\), deren Dezimalzahl nie abbricht und nie periodisch wird.</li>
          </ul>
          <p>Jede Menge steckt in der nächsten: \[ \mathbb{N} \subset \mathbb{Z} \subset \mathbb{Q} \subset \mathbb{R} \]</p>
          <p><b>Klassieren</b> heisst: die <b>kleinste</b> Menge angeben, in der die Zahl liegt. Dazu zuerst vereinfachen — kürzen, Wurzel ziehen: \(\tfrac{12}{4} = 3 \in \mathbb{N}\), \(-\sqrt{16} = -4 \in \mathbb{Z}\), \(0.25 = \tfrac{1}{4} \in \mathbb{Q}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach dem Aussehen urteilen: \(\tfrac{12}{4}\) sieht aus wie ein Bruch und ist die natürliche Zahl \(3\); \(\sqrt{16}\) sieht aus wie eine Wurzel und ist \(4\). Es zählt der Wert, nicht die Schreibweise.</p>
          <p>«Kommazahl, also irrational»: \(0.25\) und \(0.\overline{3}\) sind Brüche (\(\tfrac{1}{4}\), \(\tfrac{1}{3}\)). Irrational ist nur, was nie abbricht <b>und</b> nie periodisch wird.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 13, [
    ('1a', 3, r'Gib für jede Zahl die kleinste Menge an, in der sie liegt: \(-8\); \(\tfrac{15}{3}\); \(2.4\); \(\sqrt{36}\); \(\sqrt{10}\); \(-\tfrac{7}{2}\).',
     r'<p>\(-8 \in \mathbb{Z}\); \(\tfrac{15}{3} = 5 \in \mathbb{N}\); \(2.4 = \tfrac{12}{5} \in \mathbb{Q}\); \(\sqrt{36} = 6 \in \mathbb{N}\); \(\sqrt{10} \in \mathbb{R}\) (irrational, \(10\) ist keine Quadratzahl); \(-\tfrac{7}{2} \in \mathbb{Q}\).</p><p class="komm">Je ½ Punkt.</p>', ''),
    ('1b', 2, r'Wahr oder falsch? Begründe kurz. (A) Jede ganze Zahl ist rational. (B) Jede reelle Zahl ist irrational. (C) \(-\sqrt{25} \in \mathbb{Z}\) (D) \(0 \in \mathbb{N}\)',
     r'<p>A wahr: \(n = \tfrac{n}{1}\). B falsch: \(2\) ist reell und rational. C wahr: \(-\sqrt{25} = -5\). D wahr: Hier gehört die Null zu \(\mathbb{N}\).</p>', ''),
    ('1c', 2, r'Gib je eine Zahl an, die (a) in \(\mathbb{Z}\) liegt, aber nicht in \(\mathbb{N}\); (b) in \(\mathbb{Q}\), aber nicht in \(\mathbb{Z}\); (c) in \(\mathbb{R}\), aber nicht in \(\mathbb{Q}\); (d) in allen vier Mengen.',
     r'<p>Zum Beispiel (a) \(-4\), (b) \(\tfrac{3}{4}\), (c) \(\sqrt{2}\), (d) \(3\).</p><p class="komm">(a) jede negative ganze Zahl, (b) jeder Bruch, der sich nicht zu einer ganzen Zahl kürzen lässt, (c) jede irrationale Zahl, (d) jede natürliche Zahl.</p>', ''),
    ('1d', 2, r'Jemand sagt: «\(1.5\) ist nicht rational, weil es kein Bruch ist.» Was antwortest du?',
     r'<p>\(1.5 = \tfrac{15}{10} = \tfrac{3}{2}\): Jede abbrechende Dezimalzahl lässt sich als Bruch ganzer Zahlen schreiben, also ist \(1.5 \in \mathbb{Q}\). Es zählt der Wert, nicht die Schreibweise.</p>', ''),
    ('1e', 2, r'Lies die Zahlen \(A\), \(B\), \(C\) und \(D\) ab (feine Teilung: \(0.5\)) und gib je die kleinste Menge an.',
     r'<p>\(A = -2.5 \in \mathbb{Q}\); \(B = -1 \in \mathbb{Z}\); \(C = 1.5 \in \mathbb{Q}\); \(D = 3 \in \mathbb{N}\).</p>',
     zgreihe(zg(-4, 4, klein=0.5, marken='-4,-2,0,2,4', punkte='A:-2.5;B:-1;C:1.5;D:3'))),
    ('1f', 2, r'\(1.4142\) ist rational, \(\sqrt{2} = 1.4142\ldots\) nicht. Erkläre den Unterschied. Prüfe dazu mit dem Rechner \(1.4142^2\).',
     r'<p>\(1.4142 = \tfrac{14142}{10000}\) bricht ab und ist ein Bruch. Aber \(1.4142^2 = 1.99996164 \neq 2\): \(1.4142\) ist nur ein Näherungswert. Die Dezimalzahl von \(\sqrt{2}\) geht ohne Ende und ohne Periode weiter; kein Bruch hat genau das Quadrat \(2\).</p>', ''),
])
k1 = kapitel(1, 'zahlenmengen', 'Zahlenmengen: wohin gehört die Zahl?', 35,
             r'Du ordnest jede Zahl der kleinsten der Mengen \(\mathbb{N}\), \(\mathbb{Z}\), \(\mathbb{Q}\), \(\mathbb{R}\) zu, in der sie liegt, und begründest es — auch wenn sich die Zahl verkleidet, etwa als \(\tfrac{12}{4}\) oder \(\sqrt{16}\).',
             ('g1-2-lp-zahlenmengen', 'Vier Mengen, eine Zahlengerade'),
             sim1, ('g1-2-lp-kontrolle-zahlenmengen', 'Kontrollfragen zu den Zahlenmengen'),
             fest1, [uebung('kleinste-menge', 'Kleinste Menge'), uebung('wie-viele', 'In wie vielen Mengen?')],
             auf1, f'<a href="{TA}#definition">Themenseite 1.2, Zahlenmengen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 352 196" role="img" aria-label="Drei Skalen von 0 bis 2 übereinander: Bruch, Dezimalzahl, Prozent. Eine senkrechte Linie zeigt dieselbe Zahl auf allen dreien"></svg>
        <div class="sl-row">
          {regler('s2-p', 'p', 'Zähler p', 'blau', 0, 16, 3)}
          {regler('s2-q', 'q', 'Nenner q', 'orange', 1, 12, 8)}
        </div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Drei Schreibweisen, eine Zahl</div>
          <ul>
            <li><b>Bruch → Dezimalzahl:</b> Der Bruchstrich heisst «geteilt durch»: \(\tfrac{3}{8} = 3 : 8 = 0.375\). Oder auf Zehntel, Hundertstel, Tausendstel erweitern: \(\tfrac{7}{20} = \tfrac{35}{100} = 0.35\).</li>
            <li><b>Dezimalzahl → Bruch:</b> Nachkommastellen zählen, dann kürzen: \(0.45 = \tfrac{45}{100} = \tfrac{9}{20}\).</li>
            <li><b>Prozent</b> heisst Hundertstel: \(0.375 = 37.5\,\%\), \(120\,\% = \tfrac{120}{100} = 1.2\). Mal \(100\) rückt den Dezimalpunkt zwei Stellen nach rechts.</li>
          </ul>
          <p><b>Bricht die Dezimalzahl ab?</b> Genau dann, wenn der <b>gekürzte</b> Nenner nur die Primfaktoren \(2\) und \(5\) hat — zerleg ihn dazu in ein Produkt aus Primzahlen (\(8 = 2 \cdot 2 \cdot 2\): ja; \(6 = 2 \cdot 3\): nein). Sonst wird sie periodisch: \(\tfrac{2}{3} = 0.\overline{6}\), \(\tfrac{5}{6} = 0.8\overline{3}\).</p>
          <p><b>Runden:</b> Es entscheidet die erste Ziffer, die wegfällt. \(0\) bis \(4\): abrunden; \(5\) bis \(9\): aufrunden. \(3.14159 \approx 3.14\), \(2.675 \approx 2.68\), \(-2.475 \approx -2.48\) (gerundet wird der Betrag).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Stufenweise runden: \(2.449 \approx 2.45 \approx 2.5\) ist falsch. Auf eine Nachkommastelle entscheidet allein die \(4\): \(2.449 \approx 2.4\).</p>
          <p>Zu früh runden: \(\tfrac{1}{3}\) ist nicht \(0.33\). Rechne mit dem Bruch weiter und runde erst das Schlussergebnis.</p>
          <p>Nur nach dem Nenner urteilen, ohne zu kürzen: \(\tfrac{3}{6} = \tfrac{1}{2} = 0.5\) bricht ab, obwohl \(6\) den Faktor \(3\) hat.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 14, [
    ('2a', 3, r'Ergänze die fehlenden Schreibweisen (Bruch gekürzt): (a) \(\tfrac{5}{8}\) als Dezimalzahl und in Prozent; (b) \(0.85\) als Bruch und in Prozent; (c) \(160\,\%\) als Dezimalzahl und als Bruch.',
     r'<div class="tab-huelle"><table class="wertetab"><tr><th>Bruch</th><th>Dezimalzahl</th><th>Prozent</th></tr><tr><td>\(\tfrac{5}{8}\)</td><td>\(0.625\)</td><td>\(62.5\,\%\)</td></tr><tr><td>\(\tfrac{17}{20}\)</td><td>\(0.85\)</td><td>\(85\,\%\)</td></tr><tr><td>\(\tfrac{8}{5}\)</td><td>\(1.6\)</td><td>\(160\,\%\)</td></tr></table></div>', ''),
    ('2b', 2, r'Entscheide ohne zu dividieren, ob die Dezimalzahl abbricht: \(\tfrac{7}{40}\); \(\tfrac{5}{12}\); \(\tfrac{9}{15}\); \(\tfrac{4}{11}\).',
     r'<p>\(\tfrac{7}{40}\): \(40 = 2 \cdot 2 \cdot 2 \cdot 5\), bricht ab (\(0.175\)). \(\tfrac{5}{12}\): \(12 = 2 \cdot 2 \cdot 3\), periodisch. \(\tfrac{9}{15} = \tfrac{3}{5}\): gekürzt nur der Faktor \(5\), bricht ab (\(0.6\)). \(\tfrac{4}{11}\): periodisch (\(0.\overline{36}\)).</p><p class="komm">Zuerst kürzen, dann den Nenner zerlegen.</p>', ''),
    ('2c', 2, r'Schreib \(\tfrac{7}{12}\) als Dezimalzahl mit Periodenstrich. Runde danach auf zwei Nachkommastellen.',
     r'<p>\(7 : 12 = 0.58333\ldots = 0.58\overline{3}\); gerundet \(0.58\) (die erste weggelassene Ziffer ist \(3\)).</p>', ''),
    ('2d', 2, r'Runde: \(4.3651\) auf zwei Nachkommastellen; \(-7.25\) auf eine Nachkommastelle; \(19.96\) auf eine Nachkommastelle.',
     r'<p>\(4.37\) (weggelassen: \(5\)); \(-7.3\) (der Betrag \(7.25\) wird aufgerundet); \(20.0\) (aus \(19.9\) wird beim Aufrunden \(20.0\); die Null zeigt, dass auf Zehntel gerundet ist).</p>', ''),
    ('2e', 2, r'Jemand rundet \(6.348\) auf eine Nachkommastelle so: «\(6.348 \approx 6.35 \approx 6.4\)». Was ist falsch? Wie heisst das richtige Ergebnis?',
     r'<p>Es wurde in zwei Stufen gerundet. Es entscheidet nur die erste Ziffer, die wegfällt, die \(4\): \(6.348 \approx 6.3\). Kontrolle: \(6.348\) liegt näher bei \(6.3\) (Abstand \(0.048\)) als bei \(6.4\) (Abstand \(0.052\)).</p>', ''),
    ('2f', 3, r'Die Strecke von \(0\) bis \(1\) ist in fünf gleiche Teile geteilt. Schreib \(A\), \(B\) und \(C\) je als gekürzten Bruch, als Dezimalzahl und in Prozent.',
     r'<p>\(A = \tfrac{2}{5} = 0.4 = 40\,\%\); \(B = \tfrac{7}{5} = 1.4 = 140\,\%\); \(C = \tfrac{9}{5} = 1.8 = 180\,\%\).</p>',
     zgreihe(zg(0, 2, klein=0.2, marken='0,1,2', punkte='A:0.4;B:1.4;C:1.8'))),
])
k2 = kapitel(2, 'darstellen', 'Bruch, Dezimalzahl, Prozent — und runden', 40,
             r'Du wechselst sicher zwischen Bruch, Dezimalzahl und Prozent, erkennst am Nenner, ob eine Dezimalzahl abbricht, und rundest auf eine verlangte Stelle.',
             ('g1-2-lp-darstellen', 'Ein Ort, drei Schreibweisen'),
             sim2, ('g1-2-lp-kontrolle-darstellen', 'Kontrollfragen zu Bruch, Dezimalzahl und Prozent'),
             fest2, [uebung('umwandeln', 'Bruch → Dezimalzahl und Prozent'), uebung('als-bruch', 'Zurück zum Bruch'), uebung('runden', 'Runden')],
             auf2, f'<a href="{TA}#darstellungen">Themenseite 1.2, Zahlendarstellungen</a> und <a href="{TA}#theorie">Runden</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 78" role="img" aria-label="Zahlengerade von −7 bis 7 mit dem eingestellten Intervall; an den Grenzen dieselben Klammern wie in der Schreibweise"></svg>
        <div class="sl-row">
          {regler('s3-a', 'a', 'linke Grenze', 'blau', -6.5, 6, 2, 0.5)}
          {regler('s3-b', 'b', 'rechte Grenze', 'orange', -6, 6.5, 5, 0.5)}
        </div>
        <div class="sim-schalter-reihe">
          <label class="sim-schalter"><input type="checkbox" data-s="a" checked> linke Grenze gehört dazu</label>
          <label class="sim-schalter"><input type="checkbox" data-s="b" checked> rechte Grenze gehört dazu</label>
          <label class="sim-schalter">Grundmenge <select class="sim-wahl" aria-label="Grundmenge"><option value="R" selected>ℝ — alle Zahlen</option><option value="Z">ℤ — nur ganze Zahlen</option></select></label>
        </div>
        <figcaption>Regler am Anschlag: kein Ende auf dieser Seite (\\(-\\infty\\) bzw. \\(+\\infty\\)).</figcaption>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ordnen und Intervalle</div>
          <p>\(a \lt b\) heisst: \(a\) liegt auf der Zahlengeraden <b>links</b> von \(b\). Darum ist \(-5 \lt -3\): Von zwei negativen Zahlen ist die kleiner, die weiter von der Null entfernt liegt. Brüche vergleichst du über den Hauptnenner oder als Dezimalzahlen: \(\tfrac{2}{3} = \tfrac{8}{12} \lt \tfrac{9}{12} = \tfrac{3}{4}\).</p>
          <p>Ein <b>Intervall</b> ist ein zusammenhängendes Stück der Zahlengeraden. Die Klammer zeigt, ob die Grenze dazugehört:</p>
          <div class="tab-huelle"><table class="wertetab">
            <tr><th>Intervall</th><th>Menge</th><th>Grenzen</th></tr>
            <tr><td>\([a;\,b]\)</td><td>\(\{x \in \mathbb{R} \mid a \leq x \leq b\}\)</td><td>beide dabei</td></tr>
            <tr><td>\(]a;\,b[\)</td><td>\(\{x \in \mathbb{R} \mid a \lt x \lt b\}\)</td><td>keine dabei</td></tr>
            <tr><td>\([a;\,b[\)</td><td>\(\{x \in \mathbb{R} \mid a \leq x \lt b\}\)</td><td>nur \(a\)</td></tr>
            <tr><td>\(]a;\,b]\)</td><td>\(\{x \in \mathbb{R} \mid a \lt x \leq b\}\)</td><td>nur \(b\)</td></tr>
            <tr><td>\(]{-\infty};\,b]\)</td><td>\(\{x \in \mathbb{R} \mid x \leq b\}\)</td><td>links kein Ende</td></tr>
            <tr><td>\([a;\,+\infty[\)</td><td>\(\{x \in \mathbb{R} \mid x \geq a\}\)</td><td>rechts kein Ende</td></tr>
          </table></div>
          <p>Merkhilfe: Die Klammer, die sich zum Intervall hin öffnet, nimmt die Grenze mit. Auf der Zahlengeraden steht dieselbe Klammer wie in der Schreibweise.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(-5 \gt -3\), «weil \(5\) grösser ist als \(3\)»: Links der Null ist es umgekehrt: Wer weiter von der Null entfernt liegt, liegt weiter links und ist kleiner.</p>
          <p>\([2;\,+\infty]\): \(\infty\) ist keine Zahl und kann nicht dazugehören. Bei \(\pm\infty\) steht immer die offene Klammer.</p>
          <p>\(\{2;\,5\}\) mit \([2;\,5]\) verwechseln: Die geschweifte Klammer zählt auf — das sind nur die zwei Zahlen \(2\) und \(5\). Das Intervall enthält alle Zahlen dazwischen.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 2, r'Ordne von der kleinsten zur grössten Zahl: \(-3.2\); \(-3.02\); \(\tfrac{5}{6}\); \(\tfrac{7}{9}\); \(-\tfrac{1}{3}\); \(-0.3\).',
     r'<p>\(-3.2 \lt -3.02 \lt -\tfrac{1}{3} \lt -0.3 \lt \tfrac{7}{9} \lt \tfrac{5}{6}\)</p><p class="komm">\(-\tfrac{1}{3} = -0.333\ldots\) liegt links von \(-0.3\). \(\tfrac{7}{9} = \tfrac{14}{18} \lt \tfrac{15}{18} = \tfrac{5}{6}\).</p>', ''),
    ('3b', 3, r'Schreib als Intervall und skizziere auf einer Zahlengeraden: (a) \(\{x \in \mathbb{R} \mid -3 \lt x \leq 4\}\); (b) alle reellen Zahlen, die mindestens \(-2.5\) sind; (c) alle reellen Zahlen, die kleiner als \(1\) sind.',
     r'<p>(a) \(]{-3};\,4]\) (b) \([-2.5;\,+\infty[\) (c) \(]{-\infty};\,1[\)</p>'
     + zgreihe(zg(-5, 5, marken='-4,-2,0,2,4', iv='-3,4,0,1', titel='(a)'), zg(-5, 5, klein=0.5, marken='-4,-2,0,2,4', iv='-2.5,inf,1,0', titel='(b)'), zg(-5, 5, marken='-4,-2,0,2,4', iv='-inf,1,0,0', titel='(c)')), ''),
    ('3c', 2, r'Schreib die beiden abgebildeten Mengen als Intervall und in der Mengenschreibweise (feine Teilung: \(0.5\)).',
     r'<p>A: \([-2;\,3[ \;= \{x \in \mathbb{R} \mid -2 \leq x \lt 3\}\). B: \(]{-\infty};\,1.5] = \{x \in \mathbb{R} \mid x \leq 1.5\}\).</p>',
     zgreihe(zg(-4, 4, klein=0.5, marken='-4,-2,0,2,4', iv='-2,3,1,0', titel='A'), zg(-4, 4, klein=0.5, marken='-4,-2,0,2,4', iv='-inf,1.5,0,1', titel='B'))),
    ('3d', 2, r'Zähle alle ganzen Zahlen auf, die im Intervall \(]{-2};\,4]\) liegen. Wie viele ganze Zahlen liegen in \([-2;\,4[\)?',
     r'<p>\(\{-1;\,0;\,1;\,2;\,3;\,4\}\). In \([-2;\,4[\) liegen \(-2;\,-1;\,0;\,1;\,2;\,3\): ebenfalls sechs — die \(-2\) kommt dazu, die \(4\) fällt weg.</p>', ''),
    ('3e', 2, r'Gehört die Zahl zum Intervall? (a) \(3\) zu \([-1;\,3[\) (b) \(-1\) zu \([-1;\,3[\) (c) \(2.999\) zu \([-1;\,3[\) (d) \(\pi\) zu \(]3;\,4[\)',
     r'<p>(a) nein, die rechte Grenze ist offen; (b) ja; (c) ja, \(2.999 \lt 3\); (d) ja, \(3 \lt 3.14\ldots \lt 4\).</p>', ''),
    ('3f', 2, r'(a) Jemand schreibt für alle reellen Zahlen bis und mit \(3\): \([-\infty;\,3]\). Was ist falsch? (b) Warum gibt es im Intervall \(]0;\,1[\) keine kleinste Zahl?',
     r'<p>(a) \(-\infty\) ist keine Zahl und kann nicht zum Intervall gehören: richtig ist \(]{-\infty};\,3]\). Die \(3\) gehört dazu, dort stimmt die Klammer. (b) Zu jeder Zahl \(x\) aus \(]0;\,1[\) liegt auch \(\tfrac{x}{2}\) im Intervall und ist kleiner. Die \(0\) selbst gehört nicht dazu.</p>', ''),
])
k3 = kapitel(3, 'intervalle', 'Ordnen und Intervalle', 40,
             r'Du vergleichst Zahlen — auch negative und Brüche — und beschreibst ein Stück der Zahlengeraden auf drei Arten: als Intervall, in der Mengenschreibweise und im Bild.',
             ('g1-2-lp-intervalle', 'Links ist kleiner: ordnen und Intervalle'),
             sim3, ('g1-2-lp-kontrolle-intervalle', 'Kontrollfragen zu Ordnung und Intervallen'),
             fest3, [uebung('vergleichen', 'Kleiner, gleich oder grösser?'), uebung('intervall', 'Als Intervall schreiben')],
             auf3, f'<a href="{TA}#typen">Themenseite 1.2, Intervalle auf der Zahlengeraden</a>', komp='K1 · K2')

# ------------------------------------------------------------------ Kapitel 4
sim4 = f'''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 360 140" role="img" aria-label="Zahlengerade von −16 bis 16: Start bei a, gestrichelter Pfeil für die Zahl b, ausgezogener Pfeil für den Schritt, Ziel beim Ergebnis"></svg>
        <label class="sim-schalter">Rechenart <select class="sim-wahl" aria-label="Rechenart"><option value="+">a + b</option><option value="-" selected>a − b</option></select></label>
        <div class="sl-row">
          {regler('s4-a', 'a', 'Start a', 'blau', -8, 8, 7)}
          {regler('s4-b', 'b', 'Zahl b', 'orange', -8, 8, -2)}
        </div>
        <figcaption>Gestrichelt: die Zahl \\(b\\) für sich. Ausgezogen: der Schritt, der gegangen wird.</figcaption>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Rechnen mit Vorzeichen</div>
          <p><b>Strichrechnung</b> — auf der Zahlengeraden gehen: Eine positive Zahl zeigt nach rechts, eine negative nach links. Das Plus übernimmt die Richtung, das Minus kehrt sie um.</p>
          <p>\[ a + (-b) = a - b \qquad\qquad a - (-b) = a + b \]</p>
          <p>Beispiele: \(5 + (-8) = 5 - 8 = -3\); \(7 - (-2) = 7 + 2 = 9\); \(-3 - 5 = -8\).</p>
          <p><b>Punktrechnung</b> — erst die Beträge, dann das Vorzeichen: gleiche Vorzeichen geben plus, verschiedene minus. Bei mehreren Faktoren die Minuszeichen zählen: gerade Anzahl → plus, ungerade → minus.</p>
          <p>\[ (-3) \cdot (-4) = 12 \qquad (-3) \cdot 4 = -12 \qquad (-12) : (-4) = 3 \qquad 12 : (-4) = -3 \]</p>
          <p><b>Betrag</b> \(|a|\): der Abstand der Zahl \(a\) zur Null, nie negativ. \(|-4| = 4\), \(|4| = 4\). Der Abstand zweier Zahlen ist \(|a - b|\): von \(-3\) bis \(2\) sind es \(|-3 - 2| = 5\).</p>
          <p><b>Gegenzahl:</b> \(-4\) ist die Gegenzahl von \(4\) — gleicher Abstand zur Null, anderes Vorzeichen. Eine Zahl und ihre Gegenzahl geben zusammen null: \(4 + (-4) = 0\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Minus und minus gibt plus» überall anwenden: \(-3 - 5\) ist \(-8\), nicht \(8\). Die Regel gilt, wenn ein Minus <b>auf</b> eine negative Zahl trifft: \(-(-5) = +5\) und \((-3) \cdot (-5) = 15\).</p>
          <p>Betragsstriche wie Klammern behandeln, die nur ein Minus streichen: \(|3 - 8|\) ist \(|-5| = 5\), nicht \(3 + 8\). Und \(|a - b|\) ist nicht \(|a| - |b|\).</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 14, [
    ('4a', 2, r'Berechne ohne Rechner: \(12 + (-20)\); \(-8 + 5\); \(-6 - 9\); \(4 - (-7)\).',
     r'<p>\(12 - 20 = -8\); \(-3\); \(-15\); \(4 + 7 = 11\).</p>', ''),
    ('4b', 2, r'Berechne ohne Rechner: \((-7) \cdot 6\); \((-48) : (-8)\); \((-2) \cdot (-3) \cdot (-5)\).',
     r'<p>\(-42\); \(6\); \(-30\) (drei Minuszeichen: ungerade Anzahl, also minus).</p>', ''),
    ('4c', 2, r'Berechne: \(|3 - 11|\); \(|-4| - |9|\). Schreib den Abstand der Zahlen \(-2\) und \(5\) mit Betragsstrichen und berechne ihn.',
     r'<p>\(|-8| = 8\); \(4 - 9 = -5\); \(|-2 - 5| = |-7| = 7\) (oder \(|5 - (-2)| = 7\)).</p><p class="komm">Ein einzelner Betrag ist nie negativ, die Differenz zweier Beträge schon.</p>', ''),
    ('4d', 2, r'Das Bild zeigt einen Schritt vom blauen Start zum grünen Ziel. Schreib zwei Rechnungen, die ihn beschreiben: eine mit Plus, eine mit Minus.',
     r'<p>Start \(-3\), Ziel \(4\), also \(7\) nach rechts: \(-3 + 7 = 4\) und \(-3 - (-7) = 4\).</p>',
     zgreihe(zg(-6, 6, marken='-6,-4,-2,0,2,4,6', pfeil='-3,4'))),
    ('4e', 3, r'Jemand rechnet: «\(-4 - 6 = 10\), denn minus und minus gibt plus.» Was ist falsch? In welchen zwei Fällen gilt die Regel wirklich? Gib je ein Beispiel.',
     r'<p>Richtig ist \(-4 - 6 = -10\): Von \(-4\) aus \(6\) nach links. Die beiden Minus treffen hier nicht aufeinander — das erste ist das Vorzeichen der \(4\), das zweite zieht \(6\) ab.</p><p>Die Regel gilt (1) beim Abziehen einer negativen Zahl, \(4 - (-6) = 4 + 6 = 10\), und (2) beim Multiplizieren oder Dividieren zweier negativer Zahlen, \((-4) \cdot (-6) = 24\).</p>', ''),
    ('4f', 3, r'Welches Vorzeichen hat ein Produkt aus sieben negativen Faktoren? Und eines aus zehn? Berechne \((-1) \cdot (-2) \cdot (-3) \cdot (-4)\).',
     r'<p>Sieben: negativ (ungerade Anzahl Minuszeichen). Zehn: positiv (gerade Anzahl) — je zwei Minuszeichen heben sich auf. \((-1) \cdot (-2) \cdot (-3) \cdot (-4) = 24\).</p>', ''),
])
k4 = kapitel(4, 'vorzeichen', 'Vorzeichen und Betrag', 40,
             r'Du rechnest mit negativen Zahlen ohne Rechner — plus, minus, mal, geteilt — und deutest den Betrag als Abstand auf der Zahlengeraden.',
             ('g1-2-lp-vorzeichen', 'Vorzeichen: Richtung und Schritt'),
             sim4, ('g1-2-lp-kontrolle-vorzeichen', 'Kontrollfragen zu Vorzeichen und Betrag'),
             fest4, [uebung('strich', 'Plus und Minus mit Vorzeichen'), uebung('punkt', 'Mal und geteilt mit Vorzeichen'), uebung('betrag', 'Betrag')],
             auf4, f'<a href="{TA}#theorie">Themenseite 1.2, Vorzeichen und Betrag</a>', komp='K1 · K3')

# ------------------------------------------------------------------ Kapitel 5
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Hierarchie der Operationen</div>
          <ol>
            <li><b>Klammern</b> zuerst — von innen nach aussen.</li>
            <li><b>Potenzen</b>: \(2 \cdot 3^2 = 2 \cdot 9 = 18\).</li>
            <li><b>Punktrechnung</b> (mal, geteilt).</li>
            <li><b>Strichrechnung</b> (plus, minus).</li>
          </ol>
          <p>Kurz: Klammer vor Potenz vor Punkt vor Strich. Auf <b>derselben</b> Stufe von links nach rechts: \(8 : 4 \cdot 2 = 2 \cdot 2 = 4\), \(8 - 3 + 2 = 5 + 2 = 7\).</p>
          <p>Potenz vor Vorzeichen: \(-3^2 = -9\), aber \((-3)^2 = 9\).</p>
          <div class="titel">Brüche</div>
          <ul>
            <li><b>Plus, minus:</b> auf den Hauptnenner bringen — das kleinste gemeinsame Vielfache der Nenner, bei \(3\) und \(4\) also \(12\) —, dann die Zähler verrechnen: \(\tfrac{2}{3} + \tfrac{1}{4} = \tfrac{8}{12} + \tfrac{3}{12} = \tfrac{11}{12}\).</li>
            <li><b>Mal:</b> Zähler mal Zähler, Nenner mal Nenner, kürzen: \(\tfrac{3}{5} \cdot \tfrac{10}{9} = \tfrac{30}{45} = \tfrac{2}{3}\).</li>
            <li><b>Geteilt:</b> mit dem Kehrwert multiplizieren: \(\tfrac{4}{7} : \tfrac{2}{3} = \tfrac{4}{7} \cdot \tfrac{3}{2} = \tfrac{12}{14} = \tfrac{6}{7}\).</li>
          </ul>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Von links nach rechts durchrechnen: \(2 + 3 \cdot 4\) ist \(2 + 12 = 14\), nicht \(5 \cdot 4 = 20\).</p>
          <p>Zähler plus Zähler, Nenner plus Nenner: \(\tfrac{1}{2} + \tfrac{1}{3}\) ist \(\tfrac{5}{6}\), nicht \(\tfrac{2}{5}\) — das wäre weniger als \(\tfrac{1}{2}\) allein.</p>
          <p>\(-3^2 = 9\): Ohne Klammer gehört das Minus nicht zur Basis.</p>
        </div>
      </div>
      <p class="komm">Am Rechner: Der TI-30X Pro MathPrint hält Punkt vor Strich ein; die Klammern setzt du selbst, und für das Vorzeichen gibt es eine eigene Taste. Zur Kontrolle deiner Handrechnung:</p>
      ''' + clipkarte('g1-2-ti30x-grundrechenarten', 'Zahlenbrüche: Vorrang, Vorzeichen und Bruchtaste am Rechner')
auf5 = test('t5', 'Aufgaben · Kapitel 5', 15, [
    ('5a', 3, r'Berechne ohne Rechner: \(10 - 2 \cdot 3\); \(15 - 2 \cdot (3 - 8)\); \(-5^2 + 30\).',
     r'<p>\(10 - 6 = 4\); \(15 - 2 \cdot (-5) = 15 + 10 = 25\); \(-25 + 30 = 5\).</p>', ''),
    ('5b', 2, r'Berechne ohne Rechner: \(36 : 6 \cdot 3\); \(40 - 4 \cdot 3^2\).',
     r'<p>\(6 \cdot 3 = 18\) (von links nach rechts); \(40 - 4 \cdot 9 = 40 - 36 = 4\).</p>', ''),
    ('5c', 2, r'Berechne und kürze: \(\tfrac{5}{6} - \tfrac{3}{4}\); \(\tfrac{3}{8} + \tfrac{5}{12}\).',
     r'<p>\(\tfrac{10}{12} - \tfrac{9}{12} = \tfrac{1}{12}\); \(\tfrac{9}{24} + \tfrac{10}{24} = \tfrac{19}{24}\).</p>', ''),
    ('5d', 2, r'Berechne und kürze: \(\tfrac{4}{9} \cdot \tfrac{3}{8}\); \(\tfrac{5}{6} : \tfrac{10}{3}\).',
     r'<p>\(\tfrac{12}{72} = \tfrac{1}{6}\); \(\tfrac{5}{6} \cdot \tfrac{3}{10} = \tfrac{15}{60} = \tfrac{1}{4}\).</p>', ''),
    ('5e', 3, r'Achte auf die Reihenfolge: \(\tfrac{1}{2} + \tfrac{1}{3} \cdot \tfrac{3}{4}\); \(\left(\tfrac{1}{2} + \tfrac{1}{3}\right) \cdot \tfrac{3}{4}\); \(\tfrac{2}{3} - \tfrac{1}{6} : \tfrac{1}{2}\).',
     r'<p>\(\tfrac{1}{2} + \tfrac{1}{4} = \tfrac{3}{4}\); \(\tfrac{5}{6} \cdot \tfrac{3}{4} = \tfrac{15}{24} = \tfrac{5}{8}\); \(\tfrac{2}{3} - \tfrac{1}{6} \cdot 2 = \tfrac{2}{3} - \tfrac{1}{3} = \tfrac{1}{3}\).</p><p class="komm">Punkt vor Strich gilt auch für Brüche.</p>', ''),
    ('5f', 3, r'Drei Rechnungen, drei Fehler. Erkläre jeden und rechne richtig: (a) «\(-4^2 = 16\)» (b) «\(\tfrac{1}{3} + \tfrac{1}{6} = \tfrac{2}{9}\)» (c) «\(10 - 4 + 3 = 3\)»',
     r'<p>(a) Potenz vor Vorzeichen: \(-4^2 = -(4 \cdot 4) = -16\). (b) Drittel und Sechstel sind verschieden grosse Stücke: \(\tfrac{2}{6} + \tfrac{1}{6} = \tfrac{3}{6} = \tfrac{1}{2}\). (c) Auf derselben Stufe von links nach rechts: \(10 - 4 + 3 = 6 + 3 = 9\); gerechnet wurde \(10 - (4 + 3)\).</p>', ''),
])
k5 = kapitel(5, 'hierarchie', 'Was zuerst? Hierarchie und Brüche', 50,
             r'Du rechnest Terme mit mehreren Operationen in der richtigen Reihenfolge aus — Klammer, Potenz, Punkt, Strich — und rechnest mit Brüchen, alles ohne Rechner.',
             ('g1-2-lp-hierarchie', 'Was zuerst? Die Hierarchie der Operationen'),
             umformer(5, 'Rechenweg: Reihenfolge wählen, Zwischenergebnisse rechnen, Ergebnis eingeben'),
             ('g1-2-lp-kontrolle-hierarchie', 'Kontrollfragen zur Hierarchie und zu Brüchen'),
             fest5, [uebung('hierarchie', 'Reihenfolge einhalten'), uebung('bruch-strich', 'Brüche: plus und minus'), uebung('bruch-punkt', 'Brüche: mal und geteilt')],
             auf5, f'<a href="{T11}#hierarchie">Themenseite 1.1, Hierarchie der Operationen</a> und <a href="{TA}#theorie">Themenseite 1.2, Grundoperationen mit Brüchen</a>', komp='K3')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · Sekundarstufe I</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Das kleine Einmaleins, Punkt vor Strich, Teiler und Vielfache, kürzen und erweitern, die Zahlengerade, Quadratzahlen und Wurzeln. Der Vortest zeigt dir, wo du stehst.</p>
''' + test('t0', 'Vortest', 12, [
    ('0a', 2, r'Berechne ohne Rechner: \(48 : 6 + 7 \cdot 3\); \(5 \cdot (12 - 4)\).',
     r'<p>\(8 + 21 = 29\); \(5 \cdot 8 = 40\).</p><p class="komm">Punkt vor Strich und Klammern baut Kapitel 5 aus.</p>', ''),
    ('0b', 2, r'Wie heisst das kleinste gemeinsame Vielfache von \(4\) und \(6\)? Und der grösste gemeinsame Teiler von \(18\) und \(24\)?',
     r'<p>\(12\); \(6\).</p><p class="komm">Hauptnenner und Kürzen in Kapitel 5.</p>', ''),
    ('0c', 3, r'Kürze \(\tfrac{18}{24}\) vollständig. Erweitere \(\tfrac{2}{3}\) auf Zwölftel. Wie viel sind \(\tfrac{3}{4}\) von \(20\)?',
     r'<p>\(\tfrac{3}{4}\); \(\tfrac{8}{12}\); \(15\).</p><p class="komm">Brüche als Zahlen: Kapitel 1 und 2.</p>', ''),
    ('0d', 2, r'Welche Zahl liegt auf der Zahlengeraden genau in der Mitte zwischen \(2\) und \(3\)? Welche liegt vier Einheiten links von \(1\)?',
     r'<p>\(2.5\); \(-3\).</p><p class="komm">Die Zahlengerade trägt alle fünf Kapitel.</p>', ''),
    ('0e', 3, r'Berechne \(7^2\), \(\sqrt{49}\) und \(\sqrt{64}\). Zwischen welchen zwei aufeinanderfolgenden natürlichen Zahlen liegt \(\sqrt{20}\)?',
     r'<p>\(49\); \(7\); \(8\). \(\sqrt{20}\) liegt zwischen \(4\) und \(5\), denn \(16 \lt 20 \lt 25\).</p><p class="komm">Wurzeln, die aufgehen oder nicht: Kapitel 1.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 8 von 12 Punkten? Schliess zuerst die Lücke, dann Kapitel 1. Punkt vor Strich und Klammern (0a): <a href="''' + T11 + '''#hierarchie">Themenseite 1.1, Hierarchie der Operationen</a>. Teiler, Vielfache, kürzen und erweitern (0b, 0c): <a href="''' + TA + '''#theorie">Themenseite 1.2, Grundoperationen mit Brüchen</a>, dort auch der Clip «Zahlenbrüche: ggT, kgV und die Primfaktoren auf Tastendruck». Zahlengerade, Quadratzahlen und Wurzeln (0d, 0e): Kapitel 1 baut beides nochmals von vorn auf — starte einfach dort.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/zahlen-grundoperationen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 1.2 · Kapitel 1–5</span><span class="zeit">≈ 25 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg, ohne Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>22 – 25 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>16 – 21 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>10 – 15 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 9 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2, G3 → 2; G4, G5 → 3; G6, G7 → 4; G8, G9 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g1-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/zahlen-grundoperationen.html">Lernpfad 1.2 Zahlen und zugehörige Grundoperationen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Zahlen und Grundoperationen, Version 1.0 (24.12.2026). Gebaut aus
     scripts/lp/zahlen-grundoperationen/seite.py — Änderungen dort, nicht in dieser Datei.
     Grundlage: HOWTO-leitprogramme.md; Vorbild leitprogramme/lineare-gleichungen.html.

     RLP-BM 2030, Grundlagenfach, Teilgebiet 1.2 «Zahlen und zugehörige Grundoperationen» — Kompetenzen wörtlich
     wie in der RLP-Box der Themenseite grundlagen/g1-2-zahlen-grundoperationen.html:
       K1  «Zahlen darstellen (Bruch-, Prozent- und Dezimaldarstellung), nach Typ klassieren (ℕ, ℤ, ℚ, ℝ) und
            elementare Eigenschaften erklären (Vorzeichen, Betrag, Rundung, Ordnungsrelationen)»
       K2  «Zahlenmengen symbolisch und grafisch beschreiben, insbesondere Intervalle auf der Zahlengeraden»
       K3  «Grundoperationen in verschiedenen Zahlenmengen unter Einhaltung der Regeln (Vorzeichenregeln,
            Hierarchie der Operationen) durchführen (auch ohne Hilfsmittel)»

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 klassieren                  | – (kein Rechner nötig) | 1 | 1a–1f | G1
       K1 darstellen, Rundung         | – (kein Rechner nötig) | 2 | 2a–2f | G2, G3
       K1 Ordnungsrelationen          | – (kein Rechner nötig) | 3 | 3a, 3e | G5
       K2 Intervalle                  | – (kein Rechner nötig) | 3 | 3b–3f | G4
       K1 Vorzeichen, Betrag          | ja                     | 4 | 4a–4f | G6, G7
       K3 Vorzeichenregeln            | ja                     | 4 | 4a, 4b, 4e, 4f | G6
       K3 Hierarchie, Grundoperationen| ja                     | 5 | 5a–5f | G8, G9
     Der Vermerk «auch ohne Hilfsmittel» steht im RLP nur bei K3. Der Gesamttest wird trotzdem ganz ohne
     Taschenrechner gelöst: Die Aufgaben zu K1 und K2 sind so gewählt, dass keiner nötig ist. Der Rechner kommt
     nur als Kontrolle vor (Kapitel 5, vorhandener Clip g1-2-ti30x-grundrechenarten).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | Sek I, 1.1 | — | — | — | — | 10
       1 | Zahl der kleinsten Menge zuordnen | K1 | g1-2-lp-zahlenmengen, -kontrolle-zahlenmengen | Simulation «Bruch p/q und seine Menge», 6 Aufgaben | −5, ¾, √2 (Themenseite, Werkstatt-Werte) | nach der Schreibweise urteilen (12/4, √16) | 35
       2 | Bruch ↔ Dezimalzahl ↔ Prozent, runden | K1 | g1-2-lp-darstellen, -kontrolle-darstellen | Simulation «Drei Skalen», 7 Aufgaben | 3/8 = 0.375 = 37.5 % (Themenseite, Darstellungen) | stufenweise runden, ungekürzter Nenner | 40
       3 | ordnen, Intervalle in drei Schreibweisen | K1, K2 | g1-2-lp-intervalle, -kontrolle-intervalle | Simulation «Intervall einstellen», 7 Aufgaben | [2; 5] (Themenseite, Intervalle) | −5 > −3, [2; +∞] | 40
       4 | Rechnen mit Vorzeichen, Betrag als Abstand | K1, K3 | g1-2-lp-vorzeichen, -kontrolle-vorzeichen | Simulation «Start, Zahl, Schritt», 6 Aufgaben | 7 − (−2) = 9 (Themenseite, Vorzeichen-Pfeile) | −3 − 5 = 8 | 40
       5 | Hierarchie, Bruchrechnen | K3 | g1-2-lp-hierarchie, -kontrolle-hierarchie | Rechenweg, 6 Aufgaben | 2 + 3 · 4 = 14 (TI-Clip der Themenseite), 2/3 + 1/4 = 11/12 (Themenseite, Bruchregeln), −3² = −9 (Themenseite 1.1) | links nach rechts durchrechnen, Zähler + Zähler / Nenner + Nenner | 45
       Gesamttest | 25
     Zeiten: 10 + 35 + 40 + 40 + 40 + 50 + 25 = 240 min (≈ 5⅓ Lektionen à 45 min). Clips: 10 eigene + 1 der Themenseite.
     Punkte: Vortest 12, Kapitel 13 · 14 · 13 · 14 · 15, Gesamttest 25 (A 14, B 11).

     Kern: K1–K3. Vertiefung: √2 als Zahl, der man mit Brüchen nur nahe kommt (Simulation 1, Aufgabe 1f).
     Bewusst weggelassen (→ Themenseite 1.2 bzw. ihre Clips): Mengenoperationen (Schnitt, Vereinigung, Differenz —
     Clips «Mengen: …»), Periode in Bruch umwandeln ausser 0.3… = 1/3 (Clip «Periode in Bruch»), signifikante
     Stellen und Runden grosser Zahlen (Abschnitt Runden; wissenschaftliche Schreibweise ist GF 1.4), Prozentrechnen
     mit Faktor (Clip «Prozent-Faktor»), Bedienung des Rechners im Einzelnen (TI-Clips der Themenseite).

     Konventionen wie auf der Themenseite: ℕ mit der Null; ℚ = {p/q | p ∈ ℤ, q ∈ ℕ, q ≠ 0}; Intervalle [a; b],
     ]a; b[ mit Strichpunkt, bei ±∞ offen; auf der Zahlengeraden dieselbe Klammer wie in der Schreibweise;
     «5 oder grösser → aufrunden», bei negativen Zahlen wird der Betrag gerundet (−2.475 ≈ −2.48); Betrag als
     Abstand; Regler p/a blau, q/b orange. Mengen in aufzählender Form mit Strichpunkt (STYLEGUIDE §2.11) —
     die Themenseite schreibt die Zahlenmengen noch mit Komma.
     Hierarchie der Operationen: im RLP bei 1.2 (K3), auf der Themenseite 1.2 nur in Aufgabe A3 und im TI-Clip;
     Wortlaut hier nach Themenseite 1.1 («Klammer vor Potenz vor Punkt vor Strich», auf derselben Stufe von links
     nach rechts, Potenz vor Vorzeichen).
     Farben: erste Zahl (a, Zähler p, linke Grenze) blau · zweite Zahl (b, Nenner q, rechte Grenze) und der Schritt
     orange · Ergebnis (Ort, Menge, Abstand) grün · Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste (Kapitel 1–4) bzw. Rechenweg (Kapitel 5)
     → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und
     Bewertungspaket nur als PDF aus LaTeX (downloads/leitprogramme/zahlen-grundoperationen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Zahlen und Grundoperationen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 240 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 1.2</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Zahlenmengen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Bruch, Dezimalzahl, Prozent</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Ordnen und Intervalle</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Vorzeichen und Betrag</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Hierarchie und Brüche</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1–4 ziehst du an den Reglern und löst die Aufgaben der Leiste — sie zeigt ✓, wenn es stimmt. In Kapitel 5 wählst du im Rechenweg jeden Schritt selbst und gibst am Schluss das Ergebnis ein.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
        <p class="komm">Der Taschenrechner bleibt in der Tasche: Hier geht es darum, die Regeln selbst zu beherrschen.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 1.2 «Zahlen und zugehörige Grundoperationen»:</p>
        <ul>
          <li><b>K1</b> Zahlen darstellen (Bruch-, Prozent- und Dezimaldarstellung), nach Typ klassieren (\\(\\mathbb{N}\\), \\(\\mathbb{Z}\\), \\(\\mathbb{Q}\\), \\(\\mathbb{R}\\)) und elementare Eigenschaften erklären (Vorzeichen, Betrag, Rundung, Ordnungsrelationen) — Kapitel 1 bis 4</li>
          <li><b>K2</b> Zahlenmengen symbolisch und grafisch beschreiben, insbesondere Intervalle auf der Zahlengeraden — Kapitel 3</li>
          <li><b>K3</b> Grundoperationen in verschiedenen Zahlenmengen unter Einhaltung der Regeln (Vorzeichenregeln, Hierarchie der Operationen) durchführen <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 4 und 5</li>
        </ul>
        <p class="rlp-quelle">Nicht hier, sondern auf der <a href="''' + TA + '''">Themenseite 1.2</a> und in ihren Clips: Mengen verknüpfen (Schnitt, Vereinigung), eine Periode in einen Bruch umwandeln, signifikante Stellen, die Bedienung des Taschenrechners.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Zahlen und Grundoperationen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 35 · K2 40 · K3 40 · K4 40 · K5 50 · Gesamttest 25 = 240 min
assert 10 + 35 + 40 + 40 + 40 + 50 + 25 == 240
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
