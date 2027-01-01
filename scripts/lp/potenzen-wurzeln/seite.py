"""Baut leitprogramme/potenzen-wurzeln.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/potenzen-wurzeln/seite.py

Leitprogramm zur Themenseite SP 1.2 (schwerpunkt/s1-2-potenzen.html). Liest Kopf (inkl. <style>) und Grundskript
aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf
kommt das Gerüst aus leitprogramme/polynomfunktionen.html (Schwerpunktfach, violett), mit eigenem Titel und eigenen
localStorage-Schlüsseln (lp-potenzen-wurzeln-thema, lp-potenzen-wurzeln-stand). Wiederholbar: zweimal laufen lassen
ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py (Footer und SEO-Kopf, sobald die Seite
dort eingetragen ist). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/potenzen-wurzeln.html'
NAME = 'Potenzen und Wurzeln'
MARKE = '\n/* ════════ Potenzen und Wurzeln'
SKRIPT = '<script>\n/* Leitprogramm Potenzen und Wurzeln (SP 1.2) —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/polynomfunktionen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    assert '<title>Leitprogramm Polynomfunktionen</title>' in alt
    alt = alt.replace('<title>Leitprogramm Polynomfunktionen</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-polynom-', 'lp-potenzen-wurzeln-')
    alt = alt.replace('\n/* ════════ Polynomfunktionen', MARKE, 1)
    alt = alt.replace('<script>\n/* Leitprogramm Polynomfunktionen — Simulationen', SKRIPT, 1)

kopf = alt[:alt.index('</style>')]
if MARKE in kopf:
    kopf = kopf[:kopf.index(MARKE)]
i = alt.index('<script>\n  window.MathJax')
j = alt.index(SKRIPT)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py (seit 10.10.2026): hier nur leere FUSS-Marken.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Potenzen und Wurzeln (24.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie im Leitprogramm Zehnerpotenzen und Quadratwurzeln.
   Farben: Basis und Faktor blau; Exponent und Wurzelexponent orange; Ergebnis und Ziel grün; Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:340px}
.sim-breit > svg{max-width:600px}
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
.sim-schalter{display:flex;gap:7px;align-items:center;justify-content:center;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);margin:2px 0 8px;cursor:pointer}
.sim-wahl{font-family:var(--sans);font-size:.88rem;padding:4px 8px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe sup{font-size:1em;vertical-align:.9em;line-height:0}
.ue-eingabe sup input{width:3.2em}
.sim-formel{line-height:1.7}
.sim-formel sup{font-size:.72em;line-height:0}
/* Schmal: feste Mindesthöhe in der grössten gemessenen Höhe (360 px), sonst rutschen Bild und Regler beim Ziehen
   unter dem Finger weg (Prüfung 25.12.2026, M2). */
@media(max-width:560px){.sim-formel{box-sizing:border-box}#sim1 .sim-formel{min-height:126px}#sim2 .sim-formel{min-height:88px}#sim3 .sim-formel{min-height:107px}}
.nb{white-space:nowrap}
.gesetze{border-collapse:collapse;font-size:.95rem;margin:8px 0 10px;width:100%}
.gesetze td{border-top:1px solid var(--blau-rand);padding:5px 8px 5px 0;vertical-align:middle}
.gesetze td:first-child{font-family:var(--sans);font-size:.8rem;color:var(--tinte-2);white-space:nowrap}
/* Schmal: Name und Formel untereinander — nebeneinander blieb der Formel bei 360 px kein Platz (24.12.2026). */
@media(max-width:560px){.gesetze td{display:block}.gesetze td:first-child{padding-bottom:0;white-space:normal}.gesetze td+td{border-top:0;padding-top:2px}}
.merk ol{margin:6px 0 8px;padding-left:1.4em}
.st-kopf{fill:var(--tinte-2);font-family:var(--sans);font-size:15px}
@media(max-width:560px){.st-kopf{font-size:23px}}
.sim-notiz{display:block;font-family:var(--sans);font-size:.82rem;color:var(--tinte-2);line-height:1.45;margin-top:3px}
/* Simulation 1: Kacheln am Bruchstrich */
.ka{stroke-width:1.6}
.ka-n{fill:var(--blau-hell);stroke:var(--blau)}
.ka-m{fill:var(--orange-hell);stroke:var(--orange)}
.ka-gew{stroke-dasharray:5 3}
.ka-text{fill:var(--tinte);font-family:var(--serif);font-style:italic}
.ka-weg{opacity:.32}
.ka-strich{stroke:var(--rot);stroke-width:2.2}
.ka-zeichen{fill:var(--tinte);font-family:var(--serif);font-size:30px}
.ka-bruch{stroke:var(--tinte);stroke-width:2.4}
/* Simulation 2: Faktor-Kette */
.sl-fein{display:flex;gap:10px;justify-content:center;align-items:center;flex-wrap:wrap;font-family:var(--sans);font-size:.86rem;margin:6px 0 8px}
.sl-fein button{min-width:68px;min-height:42px;border:1.5px solid var(--blau);border-radius:8px;background:var(--blau-hell);color:var(--tinte);font-family:var(--mono);font-size:.95rem;font-weight:700;cursor:pointer}
.fk-zahl{fill:var(--blau);font-family:var(--mono);font-size:24px;font-weight:700}
.fk-bahn{fill:var(--papier-2);stroke:var(--linie);stroke-width:1}
.fk-balken{fill:var(--blau-hell);stroke:var(--blau);stroke-width:1.6}
.fk-balken.fk-treffer{fill:var(--gruen-hell);stroke:var(--gruen)}
.fk-ziel{stroke:var(--gruen);stroke-width:3}
.fk-zieltext{fill:var(--gruen);font-family:var(--sans);font-size:16px;font-weight:700}
@media(max-width:560px){.fk-zieltext{font-size:25px}.fk-zahl{font-size:26px}}
/* Simulation 3: Exponenten-Leiter */
.el-achse{stroke:var(--tinte);stroke-width:2.2}
.el-sprosse{stroke:var(--orange);stroke-width:1.6}
.el-exp{fill:var(--orange);font-family:var(--sans);font-size:16px;font-weight:700}
.el-wert{fill:var(--gruen);font-family:var(--sans);font-size:19px;font-weight:700}
.el-punkt{fill:var(--blau);stroke:none}
.el-zeiger{stroke:var(--blau);stroke-width:2}
.el-wexp{font-size:.62em;vertical-align:.7em;margin-right:-.1em}
@media(max-width:560px){.el-exp{font-size:24px}.el-wert{font-size:27px}}
/* Umformer: Verlauf wie im Heft — Term links, Schritt rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;gap:2px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.95em}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--mono);font-size:.95rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px}
.uf-feld input{width:4.2em;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
.uf-feld input.uf-menge{width:9em}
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


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp, phase2='Tüfteln'):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 1.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../schwerpunkt/s1-2-potenzen.html'
GF = '../grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html'
LPGF = 'zehnerpotenzen-quadratwurzeln.html'


def regler(sid, p, label, lo, hi, step, val, farbe):
    return (f'<div class="sl-grp akz-{farbe}"><label for="{sid}-{p}"><span class="var">{label}</span></label>'
            f'<input type="range" id="{sid}-{p}" data-p="{p}" min="{lo}" max="{hi}" step="{step}" value="{val}"><span class="sl-val"></span></div>')


# ------------------------------------------------------------------ Kapitel 1
sim1 = f'''      <figure class="sim sim-gross sim-breit" id="sim1">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 600 160" role="img" aria-label="Kacheln am Bruchstrich: Jede Kachel ist ein Faktor a. Eine Potenz mit negativem Exponenten legt ihre Kacheln auf die andere Seite des Bruchstrichs"></svg>
        <p class="sim-notiz">Jede Kachel ist ein Faktor \\(a\\), mit \\(a \\neq 0\\).</p>
        <div class="sl-row">
          {regler('s1', 'p', 'Exponent p (Zähler)', -4, 4, 1, 3, 'blau')}
          {regler('s1', 'q', 'Exponent q (Nenner)', -4, 4, 1, 2, 'orange')}
        </div>
      </figure>'''
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Potenzterme mit ganzzahligen Exponenten</div>
          <p>Die fünf Potenzgesetze (Themenseite), für ganzzahlige Exponenten \(m, n\) und Basen \(a, b \neq 0\):</p>
          <table class="gesetze">
            <tr><td>1 gleiche Basis multiplizieren</td><td>\(a^m \cdot a^n = a^{m+n}\)</td></tr>
            <tr><td>2 gleiche Basis dividieren</td><td>\(\dfrac{a^m}{a^n} = a^{m-n}\)</td></tr>
            <tr><td>3 Potenz einer Potenz</td><td>\(\left(a^m\right)^n = a^{m \cdot n}\)</td></tr>
            <tr><td>4 gleicher Exponent multiplizieren</td><td>\(a^n \cdot b^n = (a \cdot b)^n\)</td></tr>
            <tr><td>5 gleicher Exponent dividieren</td><td>\(\dfrac{a^n}{b^n} = \left(\dfrac{a}{b}\right)^n\)</td></tr>
          </table>
          <p><b>Negativer Exponent:</b> Er steht für den Kehrwert. Eine Potenz, die als Faktor im Zähler oder im Nenner steht, wechselt die Seite des Bruchstrichs, und ihr Exponent wechselt das Vorzeichen:</p>
          <p>\[ a^{-n} = \frac{1}{a^n}, \qquad \frac{1}{a^{-n}} = a^n \]</p>
          <p><b>Vorgehen bei mehreren Basen:</b> jede Basis für sich. Beispiel 1 der Themenseite:</p>
          <p>\[ \frac{a^3 \cdot b^2 \cdot a^{-1}}{b^{-1}} = a^{3 + (-1)} \cdot b^{2 - (-1)} = a^2 b^3 \]</p>
          <p><b>Gleicher Exponent:</b> zuerst die Basen zusammenfassen, dann potenzieren.</p>
          <p>\[ 5^3 \cdot 2^3 = (5 \cdot 2)^3 = 10^3 = 1000 \]</p>
          <p>\[ \frac{6^4}{3^4} = \left(\frac{6}{3}\right)^4 = 2^4 = 16 \]</p>
          <p>Rückwärts gelesen potenziert Gesetz 4 jeden Faktor einer Klammer: \(\left(2a^3\right)^4 = 2^4 \cdot \left(a^3\right)^4 = 16a^{12}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Für Summen gibt es kein Potenzgesetz: \(a^2 + a^3 \neq a^5\). Probe mit \(a = 2\): \(4 + 8 = 12\), aber \(2^5 = 32\).</p>
          <p>Der Exponent gehört nur zu dem, was direkt vor ihm steht: \(5y^{-2} = \dfrac{5}{y^2}\), nicht \(\dfrac{1}{5y^2}\).</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 14, [
    ('1a', 3, r'Vereinfache \((x, a, y \neq 0)\): \(x^5 \cdot x^{-8} \cdot x\); \(\left(a^{-2}\right)^{-3}\); \(\dfrac{y^4}{y^{-2}}\).',
     r'<p>\(x^{5 - 8 + 1} = x^{-2} = \dfrac{1}{x^2}\); \(a^{(-2) \cdot (-3)} = a^6\); \(y^{4 - (-2)} = y^6\).</p><p class="komm">\(x\) ohne Exponent ist \(x^1\).</p>', ''),
    ('1b', 2, r'Schreib ohne negative Exponenten \((a, x, y \neq 0)\): \(3a^{-2}b\); \(\dfrac{x^{-1}}{y^{-4}}\).',
     r'<p>\(\dfrac{3b}{a^2}\); \(\dfrac{y^4}{x}\).</p><p class="komm">Nur die Potenz mit negativem Exponenten wechselt die Seite. Die \(3\) und das \(b\) bleiben oben.</p>', ''),
    ('1c', 3, r'Vereinfache \((y, a, m, n \neq 0)\): \(\left(3x^2y^{-1}\right)^2\); \((2a)^3 \cdot a^{-5}\); \(\dfrac{\left(m^2 n\right)^3}{m \cdot n^5}\).',
     r'<p>\(3^2 \cdot x^4 \cdot y^{-2} = \dfrac{9x^4}{y^2}\); \(8a^3 \cdot a^{-5} = 8a^{-2} = \dfrac{8}{a^2}\); \(\dfrac{m^6 n^3}{m \cdot n^5} = m^{6-1} \cdot n^{3-5} = \dfrac{m^5}{n^2}\).</p>', ''),
    ('1d', 2, r'Berechne ohne Taschenrechner: \(0.5^4 \cdot 6^4\); \(28^3 : 7^3\).',
     r'<p>\((0.5 \cdot 6)^4 = 3^4 = 81\); \((28 : 7)^3 = 4^3 = 64\).</p><p class="komm">Gleicher Exponent: zuerst die Basen, dann die Potenz.</p>', ''),
    ('1e', 2, r'Vereinfache und schreib ohne negative Exponenten \((p, q \neq 0)\): \(\dfrac{\left(p^2 q^{-1}\right)^3}{p^{-1} \cdot q^2}\).',
     r'<p>\(\dfrac{p^6 q^{-3}}{p^{-1} q^2} = p^{6 - (-1)} \cdot q^{-3 - 2} = p^7 q^{-5} = \dfrac{p^7}{q^5}\).</p>', ''),
    ('1f', 2, r'Jemand rechnet: «\(2^3 \cdot 3^2 = 6^5\)». Was ist falsch? Rechne richtig.',
     r'<p>Weder die Basen noch die Exponenten sind gleich, also passt keines der fünf Gesetze. Es bleibt nur ausrechnen: \(8 \cdot 9 = 72\). Zum Vergleich: \(6^5 = 7776\).</p>', ''),
])
k1 = kapitel(1, 'potenzterme', 'Potenzterme mit ganzzahligen Exponenten', 40,
             r'Du vereinfachst Terme mit mehreren Basen und negativen Exponenten sicher mit den fünf Potenzgesetzen — und erkennst, wo keines der Gesetze passt.',
             ('s1-2-lp-potenzterme', 'Potenzterme: jede Basis für sich'),
             sim1, ('s1-2-lp-kontrolle-potenzterme', 'Kontrollfragen zu den Potenztermen'),
             fest1, [uebung('term-exponenten', 'Bruch mit zwei Basen'), uebung('klammer-potenz', 'Klammer potenzieren'), uebung('gleicher-exponent', 'Gleicher Exponent')],
             auf1, f'<a href="{TS}#definition">Themenseite 1.2, Definition</a> und <a href="{TS}#potenzgesetze">Die fünf Potenzgesetze</a>; die Gesetze mit ganzen Exponenten Schritt für Schritt im <a href="{LPGF}#k2">Leitprogramm Zehnerpotenzen und Quadratwurzeln, Kapitel 2</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 2
sim2 = f'''      <figure class="sim sim-gross sim-breit" id="sim2">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 600 142" role="img" aria-label="Faktor-Kette: n gleiche Faktoren x; ein Balken zeigt, wie nah ihr Produkt am Ziel liegt"></svg>
        <div class="sl-fein"><span>Faktor \\(x\\) in Zehnteln:</span>
          <button type="button" data-d="-1" aria-label="Faktor x um 0.1 kleiner">−0.1</button>
          <button type="button" data-d="1" aria-label="Faktor x um 0.1 grösser">+0.1</button></div>
        <div class="sl-row">
          {regler('s2', 'x', 'Faktor x', 0.1, 10, 0.1, 1, 'blau')}
          {regler('s2', 'n', 'Anzahl n', 2, 6, 1, 2, 'orange')}
        </div>
      </figure>'''
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Die n-te Wurzel und der Exponent 1/n</div>
          <p>Für \(a \geq 0\) und eine natürliche Zahl \(n \geq 2\) ist die <b>n-te Wurzel</b> aus \(a\) die nichtnegative Zahl, deren \(n\)-te Potenz \(a\) ist:</p>
          <p>\[ \sqrt[n]{a} = b \quad \Longleftrightarrow \quad b^n = a \qquad (a \geq 0,\ b \geq 0) \]</p>
          <p>\(n\) heisst <b>Wurzelexponent</b>, \(a\) <b>Radikand</b>. Für \(n = 2\) lässt man den Wurzelexponenten weg: \(\sqrt[2]{a} = \sqrt{a}\).</p>
          <p>\[ \sqrt[3]{64} = 4, \text{ denn } 4^3 = 64 \]</p>
          <p>\[ \sqrt[4]{81} = 3, \text{ denn } 3^4 = 81 \]</p>
          <p><b>Als Potenz</b> (Themenseite): Für \(a \gt 0\) definiert man</p>
          <p>\[ a^{\frac{1}{n}} = \sqrt[n]{a} \]</p>
          <p>Nur so bleibt das dritte Potenzgesetz gültig: \(\left(a^{\frac{1}{n}}\right)^n = a^{\frac{1}{n} \cdot n} = a^1 = a\). Also ist \(a^{\frac{1}{n}}\) die positive Zahl, deren \(n\)-te Potenz \(a\) ist.</p>
          <p><b>Einschachteln:</b> Ist der Radikand keine \(n\)-te Potenz einer ganzen Zahl, hilft der Vergleich mit den Nachbarn: \(2^3 = 8 \lt 20 \lt 27 = 3^3\), also \(2 \lt \sqrt[3]{20} \lt 3\).</p>
          <p>In diesem Leitprogramm ist der Radikand nie negativ. (Bei ungeradem \(n\) lässt sich die Wurzel auch für negative Radikanden erklären: Die <a href="../schwerpunkt/s3-2b-wurzelfunktionen.html">Themenseite 3.2b</a> nennt \(\sqrt[3]{-8} = -2\) und beschränkt sich danach auf nichtnegative Radikanden. Als Potenz mit gebrochenem Exponenten schreibt man sie nicht — warum, zeigt Kapitel 4.)</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die dritte Wurzel ist keine Division durch \(3\): \(\sqrt[3]{27} = 3\), nicht \(9\).</p>
          <p>Der Exponent \(\tfrac{1}{n}\) ist kein Faktor: \(64^{\frac{1}{3}} = 4\), nicht \(64 \cdot \tfrac{1}{3}\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 14, [
    ('2a', 3, r'Berechne: \(\sqrt[3]{\dfrac{27}{64}}\); \(\sqrt[6]{1\,000\,000}\); \(\sqrt[7]{128}\).',
     r'<p>\(\dfrac{3}{4}\), denn \(\left(\dfrac{3}{4}\right)^3 = \dfrac{27}{64}\); \(10\), denn \(10^6 = 1\,000\,000\); \(2\), denn \(2^7 = 128\).</p>', ''),
    ('2b', 3, r'Berechne: \(243^{\frac{1}{5}}\); \(0.0016^{\frac{1}{4}}\); \(\left(\dfrac{1}{32}\right)^{\frac{1}{5}}\).',
     r'<p>\(\sqrt[5]{243} = 3\), denn \(3^5 = 243\); \(\sqrt[4]{0.0016} = 0.2\), denn \(0.2^4 = 0.0016\); \(\sqrt[5]{\tfrac{1}{32}} = \tfrac{1}{2}\), denn \(\left(\tfrac{1}{2}\right)^5 = \tfrac{1}{32}\).</p>', ''),
    ('2c', 2, r'Schreib \(\sqrt[7]{b}\) als Potenz und \(y^{\frac{1}{4}}\) als Wurzel \((b, y \gt 0)\).',
     r'<p>\(\sqrt[7]{b} = b^{\frac{1}{7}}\); \(y^{\frac{1}{4}} = \sqrt[4]{y}\).</p>', ''),
    ('2d', 2, r'Zwischen welchen aufeinanderfolgenden ganzen Zahlen liegt \(\sqrt[3]{100}\), zwischen welchen \(\sqrt[4]{50}\)?',
     r'<p>\(4^3 = 64 \lt 100 \lt 125 = 5^3\), also \(4 \lt \sqrt[3]{100} \lt 5\). \(2^4 = 16 \lt 50 \lt 81 = 3^4\), also \(2 \lt \sqrt[4]{50} \lt 3\).</p>', ''),
    ('2e', 2, r'Ein Würfel hat das Volumen \(343\,\text{dm}^3\). Wie lang ist seine Kante? Ein zweiter Würfel hat das doppelte Volumen: Ist seine Kante doppelt so lang? Begründe, ohne die Kante auszurechnen.',
     r'<p>\(s = \sqrt[3]{343}\,\text{dm} = 7\,\text{dm}\), denn \(7^3 = 343\). Nein: Die doppelte Kante gäbe das \(2^3 = 8\)-fache Volumen. Die Kante des zweiten Würfels ist \(\sqrt[3]{686}\,\text{dm}\) und liegt wegen \(8^3 = 512 \lt 686 \lt 729 = 9^3\) zwischen \(8\,\text{dm}\) und \(9\,\text{dm}\).</p>', ''),
    ('2f', 2, r'Begründe mit einem Potenzgesetz, warum \(a^{\frac{1}{4}}\) für \(a \gt 0\) die vierte Wurzel aus \(a\) sein muss.',
     r'<p>Nach dem dritten Potenzgesetz ist \(\left(a^{\frac{1}{4}}\right)^4 = a^{\frac{1}{4} \cdot 4} = a^1 = a\). Also ist \(a^{\frac{1}{4}}\) eine positive Zahl, deren vierte Potenz \(a\) ist — genau das ist \(\sqrt[4]{a}\).</p>', ''),
])
k2 = kapitel(2, 'nte-wurzel', 'n-te Wurzeln und der Exponent 1/n', 40,
             r'Du erklärst die \(n\)-te Wurzel als Umkehrung des Potenzierens, berechnest sie ohne Taschenrechner und schreibst sie als Potenz mit dem Exponenten \(\tfrac{1}{n}\).',
             ('s1-2-lp-nte-wurzel', 'n-te Wurzel: gleiche Faktoren gesucht'),
             sim2, ('s1-2-lp-kontrolle-nte-wurzel', 'Kontrollfragen zur n-ten Wurzel'),
             fest2, [uebung('wurzel-n', 'Wurzel berechnen'), uebung('einschachteln-n', 'Wurzel einschachteln')],
             auf2, f'<a href="{TS}#rationale-exponenten">Themenseite 1.2, Rationale Exponenten</a>; die Quadratwurzel und ihre Gesetze im <a href="{LPGF}#k3">Leitprogramm Zehnerpotenzen und Quadratwurzeln, Kapitel 3 und 4</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 3
sim3 = f'''      <figure class="sim sim-gross sim-breit" id="sim3">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 600 176" role="img" aria-label="Exponenten-Leiter: Der Nenner n teilt jede Einheit in n Sprossen, der Zähler m zählt die Sprossen; über dem Punkt steht der Wert der Potenz"></svg>
        <div class="sl-row">
          {regler('s3', 'm', 'Zähler m', -8, 8, 1, 1, 'orange')}
          {regler('s3', 'n', 'Nenner n', 1, 6, 1, 1, 'orange')}
        </div>
      </figure>'''
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Rationale Exponenten</div>
          <p>Für \(a \gt 0\), eine ganze Zahl \(m\) und eine natürliche Zahl \(n \geq 2\) definiert man (Themenseite):</p>
          <p>\[ a^{\frac{m}{n}} = \left(\sqrt[n]{a}\right)^m = \sqrt[n]{a^m} \]</p>
          <p>Der <b>Nenner</b> ist der Wurzelexponent, der <b>Zähler</b> die Potenz. Strategie der Themenseite: erst die Wurzel, dann die Potenz — so bleiben die Zahlen klein.</p>
          <p>\[ 27^{\frac{2}{3}} = \left(\sqrt[3]{27}\right)^2 = 3^2 = 9 \]</p>
          <p><b>Negativer Exponent:</b> wie bei ganzen Exponenten der Kehrwert.</p>
          <p>\[ a^{-\frac{m}{n}} = \frac{1}{a^{\frac{m}{n}}} \]</p>
          <p>\[ 16^{-\frac{1}{2}} = \frac{1}{\sqrt{16}} = \frac{1}{4} = 0.25 \]</p>
          <p><b>Schreibweise wechseln:</b> \(\sqrt[4]{x^3} = x^{\frac{3}{4}}\) und \(\dfrac{1}{\sqrt{x}} = x^{-\frac{1}{2}}\) \((x \gt 0)\).</p>
          <p><b>Dezimalzahl als Exponent:</b> zuerst als Bruch schreiben. \(0.5 = \tfrac{1}{2}\), \(0.75 = \tfrac{3}{4}\), \(1.5 = \tfrac{3}{2}\); also \(16^{0.75} = 16^{\frac{3}{4}} = 2^3 = 8\).</p>
          <p>Gleichwertige Brüche geben bei positiver Basis denselben Wert: \(64^{\frac{3}{6}} = 64^{\frac{1}{2}} = 8\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Der Exponent ist kein Faktor: \(8^{\frac{2}{3}} = 4\), nicht \(8 \cdot \tfrac{2}{3}\).</p>
          <p>Der negative Exponent bildet den Kehrwert, er macht die Zahl nicht negativ: \(16^{-\frac{1}{2}} = \tfrac{1}{4}\), nicht \(-4\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 14, [
    ('3a', 4, r'Berechne: \(9^{\frac{3}{2}}\); \(32^{\frac{2}{5}}\); \(8^{\frac{5}{3}}\); \(10\,000^{0.75}\).',
     r'<p>\(\left(\sqrt{9}\right)^3 = 3^3 = 27\); \(\left(\sqrt[5]{32}\right)^2 = 2^2 = 4\); \(\left(\sqrt[3]{8}\right)^5 = 2^5 = 32\); \(10\,000^{\frac{3}{4}} = \left(\sqrt[4]{10\,000}\right)^3 = 10^3 = 1000\).</p>', ''),
    ('3b', 3, r'Berechne: \(27^{-\frac{2}{3}}\); \(64^{-\frac{5}{6}}\); \(\left(\dfrac{1}{4}\right)^{-\frac{1}{2}}\).',
     r'<p>\(\dfrac{1}{\left(\sqrt[3]{27}\right)^2} = \dfrac{1}{3^2} = \dfrac{1}{9}\); \(\dfrac{1}{\left(\sqrt[6]{64}\right)^5} = \dfrac{1}{2^5} = \dfrac{1}{32}\); \(\dfrac{1}{\sqrt{\tfrac{1}{4}}} = \dfrac{1}{\tfrac{1}{2}} = 2\).</p><p class="komm">Der negative Exponent bildet den Kehrwert. Bei einer Basis zwischen \(0\) und \(1\) wird der Wert dadurch grösser als \(1\).</p>', ''),
    ('3c', 3, r'Schreib als Potenz \((a, x, y \gt 0)\): \(\sqrt[3]{a^4}\); \(\dfrac{1}{\sqrt{x^3}}\); \(\sqrt[6]{y^5}\).',
     r'<p>\(a^{\frac{4}{3}}\); \(x^{-\frac{3}{2}}\); \(y^{\frac{5}{6}}\).</p>', ''),
    ('3d', 2, r'Schreib mit Wurzelzeichen, ohne negative Exponenten \((b, c \gt 0)\): \(b^{\frac{3}{5}}\); \(c^{-\frac{1}{4}}\).',
     r'<p>\(\sqrt[5]{b^3}\); \(\dfrac{1}{\sqrt[4]{c}}\).</p>', ''),
    ('3e', 2, r'Die Oberfläche eines Würfels lässt sich direkt aus seinem Volumen berechnen: \(O = 6 \cdot V^{\frac{2}{3}}\). Berechne \(O\) für \(V = 125\,\text{cm}^3\) und erkläre, was \(V^{\frac{1}{3}}\) und \(V^{\frac{2}{3}}\) am Würfel bedeuten.',
     r'<p>\(O = 6 \cdot 125^{\frac{2}{3}}\,\text{cm}^2 = 6 \cdot \left(\sqrt[3]{125}\right)^2\,\text{cm}^2\) \(= 6 \cdot 5^2\,\text{cm}^2 = 150\,\text{cm}^2\). \(V^{\frac{1}{3}}\) ist die Kante \((5\,\text{cm})\), \(V^{\frac{2}{3}}\) ihr Quadrat, also eine Seitenfläche \((25\,\text{cm}^2)\); der Würfel hat sechs davon.</p>', ''),
])
k3 = kapitel(3, 'rationale-exponenten', 'Rationale Exponenten', 40,
             r'Du deutest \(a^{\frac{m}{n}}\) als Wurzel und Potenz in einem, berechnest solche Potenzen ohne Taschenrechner und wechselst zwischen Wurzel- und Potenzschreibweise.',
             ('s1-2-lp-rationale-exponenten', 'Rationale Exponenten: Wurzel und Potenz in einem'),
             sim3, ('s1-2-lp-kontrolle-rationale-exponenten', 'Kontrollfragen zu den rationalen Exponenten'),
             fest3, [uebung('rational-wert', 'Potenz berechnen'), uebung('exponent-schreiben', 'Wurzel als Potenz schreiben')],
             auf3, f'<a href="{TS}#rationale-exponenten">Themenseite 1.2, Rationale Exponenten</a> (dort auch die <a href="{TS}#anim-exponenten-treppe">Exponenten-Treppe</a> zur Basis 16)', komp='K1')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Wurzelterme mit Potenzgesetzen</div>
          <p>Für positive Basen \(a, b\) gelten alle fünf Potenzgesetze auch mit rationalen Exponenten (Themenseite). Wurzelterme vereinfachst du darum so:</p>
          <ol>
            <li>Jede Wurzel als Potenz schreiben: \(\sqrt[n]{a^m} = a^{\frac{m}{n}}\).</li>
            <li>Das passende Potenzgesetz anwenden.</li>
            <li>Die Exponenten als Brüche verrechnen (gleichnamig machen, kürzen).</li>
            <li>Wenn verlangt: zurück in die Wurzelschreibweise.</li>
          </ol>
          <p>\[ \sqrt{a} \cdot \sqrt[3]{a} = a^{\frac{1}{2}} \cdot a^{\frac{1}{3}} = a^{\frac{1}{2} + \frac{1}{3}} = a^{\frac{5}{6}} \]</p>
          <p><b>Wurzel aus einer Wurzel</b> ist eine Potenz einer Potenz — die Wurzelexponenten werden multipliziert:</p>
          <p>\[ \sqrt[m]{\sqrt[n]{a}} = \left(a^{\frac{1}{n}}\right)^{\frac{1}{m}} = a^{\frac{1}{m \cdot n}} = \sqrt[m \cdot n]{a} \]</p>
          <p><b>Gleicher Wurzelexponent</b> ist gleicher Exponent (Gesetze 4 und 5):</p>
          <p>\[ \sqrt[n]{a} \cdot \sqrt[n]{b} = \sqrt[n]{a \cdot b}, \qquad \frac{\sqrt[n]{a}}{\sqrt[n]{b}} = \sqrt[n]{\frac{a}{b}} \]</p>
          <p>Die Wurzelgesetze der Quadratwurzel sind der Fall \(n = 2\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Wurzelexponenten werden nicht addiert: \(\sqrt{x} \cdot \sqrt[3]{x}\) ist nicht \(\sqrt[5]{x}\). Addiert werden die Exponenten \(\tfrac{1}{2}\) und \(\tfrac{1}{3}\) — als Brüche, gleichnamig.</p>
          <p>Nur positive Basen: \(\tfrac{1}{3}\) und \(\tfrac{2}{6}\) sind derselbe Exponent, aber \(\sqrt[3]{-8}\) wäre \(-2\) und \(\sqrt[6]{(-8)^2} = 2\). Darum ist \(a^{\frac{m}{n}}\) nur für \(a \gt 0\) erklärt.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 14, [
    ('4a', 3, r'Schreib als eine Potenz \((a, b, c \gt 0)\): \(a^{\frac{2}{3}} \cdot a^{\frac{1}{6}}\); \(b^{\frac{5}{4}} : b^{\frac{1}{2}}\); \(\left(c^{\frac{4}{9}}\right)^{\frac{3}{2}}\).',
     r'<p>\(a^{\frac{4}{6} + \frac{1}{6}} = a^{\frac{5}{6}}\); \(b^{\frac{5}{4} - \frac{2}{4}} = b^{\frac{3}{4}}\); \(c^{\frac{4}{9} \cdot \frac{3}{2}} = c^{\frac{12}{18}} = c^{\frac{2}{3}}\).</p>', ''),
    ('4b', 3, r'Schreib als eine Potenz \((x, a, y \gt 0)\): \(\sqrt{x} \cdot \sqrt[3]{x^2}\); \(\sqrt[4]{a^3} : \sqrt{a}\); \(\sqrt{\sqrt[3]{y^2}}\).',
     r'<p>\(x^{\frac{1}{2} + \frac{2}{3}} = x^{\frac{3}{6} + \frac{4}{6}} = x^{\frac{7}{6}}\); \(a^{\frac{3}{4} - \frac{1}{2}} = a^{\frac{1}{4}}\); \(\left(y^{\frac{2}{3}}\right)^{\frac{1}{2}} = y^{\frac{2}{3} \cdot \frac{1}{2}} = y^{\frac{1}{3}}\).</p>', ''),
    ('4c', 1, r'Berechne ohne Taschenrechner: \(\sqrt[3]{250} : \sqrt[3]{2}\).',
     r'<p>\(\sqrt[3]{250 : 2} = \sqrt[3]{125} = 5\).</p><p class="komm">Gleicher Wurzelexponent: Radikanden zusammenfassen.</p>', ''),
    ('4d', 2, r'Vereinfache \((x \gt 0)\): \(\left(x^{\frac{1}{2}} \cdot x^{-\frac{1}{3}}\right)^6\).',
     r'<p>In der Klammer: \(x^{\frac{1}{2} - \frac{1}{3}} = x^{\frac{3}{6} - \frac{2}{6}} = x^{\frac{1}{6}}\). Dann \(\left(x^{\frac{1}{6}}\right)^6 = x^1 = x\).</p>', ''),
    ('4e', 2, r'Vereinfache \((a \gt 0)\): \(\dfrac{\sqrt{a} \cdot a^{\frac{3}{2}}}{a^{-1}}\).',
     r'<p>\(a^{\frac{1}{2} + \frac{3}{2} - (-1)} = a^{2 + 1} = a^3\).</p>', ''),
    ('4f', 2, r'Jemand rechnet: «\(\sqrt[4]{x} \cdot \sqrt[4]{x} = \sqrt[16]{x}\)». Was ist falsch? Rechne richtig \((x \gt 0)\).',
     r'<p>Die Wurzelexponenten wurden multipliziert; das gilt nur für eine Wurzel aus einer Wurzel. Hier stehen die Wurzeln nebeneinander: \(x^{\frac{1}{4}} \cdot x^{\frac{1}{4}} = x^{\frac{1}{4} + \frac{1}{4}} = x^{\frac{1}{2}} = \sqrt{x}\).</p>', ''),
    ('4g', 1, r'Warum ist \(a^{\frac{1}{5}}\) nur für \(a \gt 0\) erklärt? Nimm an, \((-32)^{\frac{1}{5}}\) wäre erlaubt, und rechne denselben Exponenten als \(\tfrac{2}{10}\).',
     r'<p>Als fünfte Wurzel gelesen wäre \((-32)^{\frac{1}{5}} = -2\), denn \((-2)^5 = -32\). Aber \(\tfrac{1}{5} = \tfrac{2}{10}\), und \(\sqrt[10]{(-32)^2} = \sqrt[10]{1024} = 2\). Derselbe Exponent gäbe zwei verschiedene Werte. Bei positiver Basis geschieht das nicht.</p>', ''),
])
k4 = kapitel(4, 'wurzelterme', 'Potenzgesetze mit rationalen Exponenten', 45,
             r'Du vereinfachst Wurzelterme, indem du sie als Potenzen schreibst und die fünf Potenzgesetze mit Brüchen als Exponenten anwendest — und begründest, warum die Basis dabei positiv sein muss.',
             ('s1-2-lp-wurzelterme', 'Wurzelterme: mit Potenzgesetzen rechnen'),
             umformer(4, 'Umformer: Wurzelterme Schritt für Schritt mit Potenzgesetzen vereinfachen'),
             ('s1-2-lp-kontrolle-wurzelterme', 'Kontrollfragen zu den Wurzeltermen'),
             fest4, [uebung('exp-rechnen', 'Gesetze mit Bruchexponenten'), uebung('wurzel-zu-potenz', 'Zwei Wurzeln, eine Potenz')],
             auf4, f'<a href="{TS}#rationale-exponenten">Themenseite 1.2, Rationale Exponenten</a> (Beispiel 2 und Aufgabe A2); Bruchrechnen zum Nachschlagen: <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Themenseite GF 1.2</a>', komp='K1', phase2='Umformen')

# ------------------------------------------------------------------ Kapitel 5
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Hierarchie der Operationen</div>
          <p>Die Rangordnung (Themenseite):</p>
          <ol>
            <li>Klammern (von innen nach aussen)</li>
            <li>Potenzen (und Wurzeln)</li>
            <li>Punktrechnung (\(\cdot\), \(:\))</li>
            <li>Strichrechnung (\(+\), \(-\))</li>
          </ol>
          <p>Punktrechnungen unter sich und Strichrechnungen unter sich laufen von links nach rechts.</p>
          <p><b>Der Exponent als Ganzes:</b> Was hochgestellt ist, wird zuerst fertig ausgerechnet, als stünde es in einer Klammer — auch wenn es negativ, ein Bruch oder selbst ein Term ist. Dasselbe gilt für alles unter einem Wurzelzeichen und für Zähler und Nenner eines Bruchs.</p>
          <p>\[ 2 \cdot 3^{-2} = 2 \cdot \frac{1}{9} = \frac{2}{9} \]</p>
          <p>\[ 3 \cdot 25^{\frac{1}{2}} = 3 \cdot 5 = 15 \]</p>
          <p><b>Potenzturm:</b> ohne Klammer von oben nach unten (Themenseite).</p>
          <p>\[ 2^{3^2} = 2^{(3^2)} = 2^9 = 512 \]</p>
          <p>\[ \text{aber} \quad \left(2^3\right)^2 = 8^2 = 64 \]</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das Minus vor einer Potenz gehört nicht zur Basis: \(-3^2 = -9\), aber \((-3)^2 = 9\).</p>
          <p>Der Exponent gehört nur zur Zahl direkt vor ihm: \(3 \cdot 25^{\frac{1}{2}}\) ist nicht \(75^{\frac{1}{2}}\).</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 14, [
    ('5a', 3, r'Berechne Schritt für Schritt: \(1 + 2 \cdot 3^3 - (2 - 5)^2\).',
     r'<p>Klammer: \(1 + 2 \cdot 3^3 - (-3)^2\). Potenzen: \(1 + 2 \cdot 27 - 9\). Punkt: \(1 + 54 - 9\). Strich: \(46\).</p>', ''),
    ('5b', 3, r'Berechne: \(6 \cdot 8^{-\frac{1}{3}}\); \(49^{\frac{1}{2}} - 3 \cdot 2^2\); \((12 - 4)^{\frac{1}{3}} \cdot 5\).',
     r'<p>\(6 \cdot \tfrac{1}{2} = 3\); \(7 - 3 \cdot 4 = 7 - 12 = -5\); \(8^{\frac{1}{3}} \cdot 5 = 2 \cdot 5 = 10\).</p>', ''),
    ('5c', 2, r'Berechne \(10^{3^2} : \left(10^3\right)^2\).',
     r'<p>Turm von oben: \(10^{3^2} = 10^9\). Klammer: \(\left(10^3\right)^2 = 10^{3 \cdot 2} = 10^6\). Dann \(10^9 : 10^6 = 10^{9-6} = 10^3 = 1000\).</p><p class="komm">Wer auch den Turm als \(10^{3 \cdot 2}\) liest, erhält \(1\).</p>', ''),
    ('5d', 2, r'Berechne und vergleiche: \(-10^{-2} \cdot 300\) und \((-10)^{-2} \cdot 300\).',
     r'<p>\(-10^{-2} \cdot 300 = -\tfrac{1}{100} \cdot 300 = -3\). \((-10)^{-2} \cdot 300 = \tfrac{1}{(-10)^2} \cdot 300\) \(= \tfrac{1}{100} \cdot 300 = 3\).</p><p class="komm">Das Vorzeichen kommt vom Minus vor der Potenz, nicht vom negativen Exponenten.</p>', ''),
    ('5e', 2, r'Setz in jede Rechnung ein Klammerpaar, sodass sie stimmt: \(2 \cdot 3^2 = 36\); \(-4^2 + 20 = 36\).',
     r'<p>\((2 \cdot 3)^2 = 6^2 = 36\); \((-4)^2 + 20 = 16 + 20 = 36\).</p><p class="komm">Ohne Klammern: \(2 \cdot 9 = 18\) und \(-16 + 20 = 4\).</p>', ''),
    ('5f', 2, r'Jemand rechnet: «\(9^{\frac{1}{2}} \cdot 4 = 36^{\frac{1}{2}} = 6\)». Was ist falsch? Rechne richtig.',
     r'<p>Die Potenz kommt vor der Punktrechnung, und der Exponent gehört nur zur \(9\): \(9^{\frac{1}{2}} \cdot 4 = 3 \cdot 4 = 12\).</p>', ''),
])
k5 = kapitel(5, 'hierarchie', 'Hierarchie der Operationen', 40,
             r'Du erkennst in einem Term mit Klammern, Potenzen, Wurzeln und Potenztürmen die Reihenfolge der Rechenschritte und wendest sie an — auch bei negativen und gebrochenen Exponenten.',
             ('s1-2-lp-hierarchie', 'Hierarchie: Exponent zuerst, Turm von oben'),
             umformer(5, 'Umformer: bei jedem Term die Reihenfolge der Rechenschritte selbst wählen'),
             ('s1-2-lp-kontrolle-hierarchie', 'Kontrollfragen zur Hierarchie'),
             fest5, [uebung('hierarchie-rational', 'Term ausrechnen'), uebung('turm-minus', 'Turm, Klammer, Minus')],
             auf5, f'<a href="{TS}#hierarchie">Themenseite 1.2, Hierarchie der Operationen</a> (dort auch die Exponentenschreibweise \\(m \\cdot 10^k\\)); Rangordnung und \\(-3^2\\) mit ganzen Exponenten im <a href="{LPGF}#k5">Leitprogramm Zehnerpotenzen und Quadratwurzeln, Kapitel 5</a>', komp='K2', phase2='Umformen')

# ------------------------------------------------------------------ Vorwissen
k0 = f'''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 1.2 · GF 1.4</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Die Potenzgesetze mit ganzen Exponenten, die Quadratwurzel, Punkt vor Strich und das Rechnen mit Brüchen. Wenn das wackelt: zuerst das <a href="{LPGF}">Leitprogramm Zehnerpotenzen und Quadratwurzeln</a> (Grundlagenfach 1.4) und für die Brüche <a href="../grundlagen/g1-2-zahlen-grundoperationen.html">Teilgebiet GF 1.2, Zahlen und Grundoperationen</a>.</p>
''' + test('t0', 'Vortest', 12, [
    ('0a', 3, r'Schreib als eine Potenz \((x \neq 0)\): \(a^5 \cdot a^3\); \(x^7 : x^4\); \(\left(y^2\right)^5\).',
     r'<p>\(a^8\); \(x^3\); \(y^{10}\).</p><p class="komm">Kapitel 1 rechnet damit weiter, Kapitel 4 mit Brüchen als Exponenten.</p>', ''),
    ('0b', 3, r'Berechne: \(3^{-2}\); \(7^0\); \(10^{-3}\).',
     r'<p>\(\tfrac{1}{9}\); \(1\); \(\tfrac{1}{1000} = 0.001\).</p>', ''),
    ('0c', 2, r'Berechne: \(\sqrt{144}\); \(\sqrt{0.09}\).',
     r'<p>\(12\); \(0.3\).</p><p class="komm">Kapitel 2 verallgemeinert die Quadratwurzel.</p>', ''),
    ('0d', 2, r'Berechne: \(\dfrac{3}{4} - \dfrac{1}{6}\); \(\dfrac{2}{3} \cdot 6\).',
     r'<p>\(\tfrac{9}{12} - \tfrac{2}{12} = \tfrac{7}{12}\); \(\tfrac{12}{3} = 4\).</p><p class="komm">Ab Kapitel 3 sind die Exponenten Brüche.</p>', ''),
    ('0e', 2, r'Berechne: \(7 - 2 \cdot 3^2\); \((-4)^2\) und \(-4^2\).',
     r'<p>\(7 - 2 \cdot 9 = -11\); \(16\) und \(-16\).</p><p class="komm">Kapitel 5 baut darauf auf.</p>', ''),
], zwei=True) + f'''
      <p class="komm">Weniger als 8 von 12 Punkten: zuerst das <a href="{LPGF}">Leitprogramm Zehnerpotenzen und Quadratwurzeln</a>, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/potenzen-wurzeln/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 1.2 · Kapitel 1–5</span><span class="zeit">≈ 30 min · 25 Punkte</span></div>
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
            <tr><td>17 – 21 P</td><td>Den schwächsten Teil nochmals: Tüfteln oder Umformen und die Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2 und 3; G3 → 3; G4 → 4; G5 → 3 und 4; G6 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s1-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/potenzen.html">Lernpfad 1.2 Potenzen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Potenzen und Wurzeln, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/potenzen-wurzeln/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Gerüst vom Leitprogramm
     Polynomfunktionen (Schwerpunktfach, violett), Seitenskript und Clip-Erzeuger vom Leitprogramm Zehnerpotenzen und
     Quadratwurzeln (GF 1.4), auf dem dieses inhaltlich aufbaut. Das ältere, ausgeblendete Leitprogramm «Potenzen»
     (leitprogramme/potenzen.html) bleibt unverändert.

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.2 «Potenzen» — Kompetenzen wörtlich wie in der RLP-Box der Themenseite
     schwerpunkt/s1-2-potenzen.html (mit dem Lehrplan-PDF abgeglichen):
       K1  «die Potenzgesetze mit ganzzahligen und rationalen Exponenten verstehen und anwenden (auch ohne Hilfsmittel)»
       K2  «die Hierarchie der Operationen erkennen und anwenden»
     Kompetenzdeckung ehrlich: Der RLP nennt zwei Kompetenzen; K1 trägt vier Kapitel (ganzzahlig · n-te Wurzel als
     Voraussetzung der rationalen Exponenten · rationale Exponenten deuten · Gesetze damit anwenden).

     Kompetenzmatrix (Kompetenz | ohne HM? | Kapitel | Kapitelaufgaben | Gesamttest):
       K1 Potenzgesetze mit ganzzahligen Exponenten (mehrere Basen, negative Exponenten) | ja | 1 | 1a–1f | G1
       K1 n-te Wurzel, a^(1/n) verstehen                                | ja | 2 | 2a–2f | G2
       K1 a^(m/n) verstehen, berechnen, Schreibweise wechseln           | ja | 3 | 3a–3e | G2, G3, G5 (Sachaufgabe)
       K1 Potenzgesetze mit rationalen Exponenten anwenden              | ja | 4 | 4a–4f | G4
       K2 Hierarchie der Operationen                                    | nein | 5 | 5a–5f | G6
     Der Gesamttest wird ganz ohne Taschenrechner gelöst: K1 trägt den Vermerk «auch ohne Hilfsmittel»; K2 trägt ihn
     nicht, die Terme in Teil C sind aber so klein, dass der Rechner nichts bringt, und geübt wurde ohne (Umformer).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | GF 1.2, GF 1.4 | — | — | — | — | 10
       1 | Terme mit mehreren Basen und negativen Exponenten vereinfachen | K1 | s1-2-lp-potenzterme, -kontrolle-potenzterme | Kacheln am Bruchstrich, 7 Aufgaben | (a³)²·b/(a⁴·b⁻²) = a²b³, 15⁴ : 5⁴ = 81 (Aufgabe A2 der Themenseite), a³b²a⁻¹/b⁻¹ (Beispiel 1) | a² + a³ = a⁵, Exponent gehört nur zum Faktor davor | 40
       2 | n-te Wurzel erklären, berechnen, als a^(1/n) schreiben | K1 | s1-2-lp-nte-wurzel, -kontrolle-nte-wurzel | Faktor-Kette, 7 Aufgaben | ³√64 = 4 (eigenes), a^(1/n) = ⁿ√a (Themenseite) | durch n geteilt, Exponent als Faktor | 40
       3 | a^(m/n) deuten und berechnen, Schreibweise wechseln | K1 | s1-2-lp-rationale-exponenten, -kontrolle-rationale-exponenten | Exponenten-Leiter, 8 Aufgaben | 8^(2/3) = 4, 16^(−1/2) = 0.25 (Beispiel 2), 27^(2/3) = 9 (Themenseite) | Exponent als Faktor, negativ statt Kehrwert | 40
       4 | Wurzelterme mit Potenzgesetzen vereinfachen | K1 | s1-2-lp-wurzelterme, -kontrolle-wurzelterme | Umformer, 6 Aufgaben | √x · ⁴√x = x^(3/4) (Aufgabe A2), √a · ³√a = a^(5/6) (Themenseite) | Wurzelexponenten addiert, negative Basis | 45
       5 | Reihenfolge erkennen und anwenden | K2 | s1-2-lp-hierarchie, -kontrolle-hierarchie | Umformer «Was zuerst?», 6 Aufgaben | 5 + 3·2⁴ − (4 − 6)² = 49 (Beispiel 3), 2^(3^2) = 512 (Themenseite) | −3² und (−3)², Exponent nur zur Zahl davor | 40
       Gesamttest | 25
     Zeiten: 10 + 40 + 40 + 40 + 45 + 40 + 30 = 245 min (≈ 5½ Lektionen à 45 min). Clips: 10 eigene.
     Punkte: Vortest 12, Kapitel 14 · 14 · 14 · 14 · 14, Gesamttest 25 (A 5, B 16, C 4).

     Kern: alles oben. Vertiefung: keine.
     Bewusst weggelassen:
       – Was das Leitprogramm GF 1.4 trägt (Vortest mit Verweis): Potenzgesetze mit ganzen Exponenten an einer Basis,
         Zehnerpotenzen und Exponentenschreibweise m · 10^k, Quadratwurzel und ihre Gesetze, teilweises Wurzelziehen.
       – Von der Themenseite: Lernziel «exponentielles von linearem Wachstum unterscheiden» (Einstieg, Falt-Labor) —
         keine RLP-Kompetenz von 1.2, gehört zu SP 3.4; Zehnerpotenzen-Zoom; Taschenrechner (Clip s1-2-ti30x-op).
       – Nachbargebiete: Termstrukturen und binomische Formeln (SP 1.1), Logarithmen (SP 1.3), Potenz- und
         Wurzelfunktionen samt Wurzeln aus negativen Radikanden bei ungeradem n (SP 3.2).

     Konventionen wie auf der Themenseite: die fünf Potenzgesetze in ihrer Nummerierung und Schreibweise (a^m · a^n),
     a ≠ 0 bei ganzzahligen, a > 0 bei rationalen Exponenten, «erst die Wurzel, dann die Potenz», Rangordnung im
     Wortlaut «Klammern (von innen nach aussen) → Potenzen (und Wurzeln) → Punkt → Strich», Türme von oben, Dezimalpunkt.
     Ergänzt gegenüber der Themenseite: (1) die Definition der n-ten Wurzel selbst (die Themenseite setzt ⁿ√a voraus),
     für a ≥ 0 und nichtnegativ; (2) die Begründung, warum a^(m/n) eine positive Basis braucht (1/3 = 2/6).
     Wurzeln aus negativen Radikanden kommen nicht vor; siehe scripts/lp/potenzen-wurzeln/README.md (Zweifel).
     Farben: Basis und Faktor blau · Exponent und Wurzelexponent orange · Ergebnis und Ziel grün · Fehler rot.

     Muster je Kapitel: ① Einführungsclip → ② Simulation mit Aufgabenleiste (Kapitel 1–3) bzw. Umformer (Kapitel 4, 5)
     → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und
     Bewertungspaket nur als PDF aus LaTeX (downloads/leitprogramme/potenzen-wurzeln/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Potenzen und Wurzeln</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest — zusammen rund 245 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 1.2</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Potenzterme</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>n-te Wurzeln</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Rationale Exponenten</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Wurzelterme</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Hierarchie</span></a></li>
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
          <li><b>② Tüfteln oder Umformen:</b> In Kapitel 1–3 ziehst du an den Reglern und löst die Aufgaben der Leiste über dem Bild — sie zeigt ✓, sobald es stimmt. In Kapitel 4 und 5 wählst du im Umformer jeden Rechenschritt selbst.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
        <p>Der Taschenrechner bleibt in der Tasche: Der Lehrplan verlangt die Potenzgesetze auch ohne Hilfsmittel.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 1.2 «Potenzen»:</p>
        <ul>
          <li><b>K1</b> die Potenzgesetze mit ganzzahligen und rationalen Exponenten verstehen und anwenden <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 1 bis 4</li>
          <li><b>K2</b> die Hierarchie der Operationen erkennen und anwenden — Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">K1 ist hier in vier Schritte gegliedert: Terme mit ganzzahligen Exponenten (Kapitel 1), n-te Wurzel und Exponent 1/n (2), rationale Exponenten (3), Potenzgesetze mit rationalen Exponenten (4).</p>
        <p class="rlp-quelle">Nicht hier: Zehnerpotenzen, Exponentenschreibweise und die Gesetze der Quadratwurzel (im <a href="''' + LPGF + '''">Leitprogramm Zehnerpotenzen und Quadratwurzeln</a>), exponentielles Wachstum und die Bedienung des Taschenrechners (auf der <a href="''' + TS + '''">Themenseite 1.2</a>).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Potenzen und Wurzeln · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026): Vorwissen 10 · K1 40 · K2 40 · K3 40 · K4 45 · K5 40 · Gesamttest 30 = 245 min
assert 10 + 40 + 40 + 40 + 45 + 40 + 30 == 245
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
