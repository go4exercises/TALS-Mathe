"""Baut leitprogramme/exp-log-gleichungen.html aus einer Kapitelbeschreibung (25.12.2026).

  python3 scripts/lp/exp-log-gleichungen/seite.py

Leitprogramm zur Themenseite SP 2.2b (schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html). Liest Kopf (inkl.
<style>) und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/terme-strukturen.html (Bereichsfarbe Violett), mit eigenem Titel und
eigenen localStorage-Schlüsseln (lp-exp-log-gleichungen-thema, lp-exp-log-gleichungen-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und python3 scripts/build-seo.py
(Footer und SEO-Kopf). Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/exp-log-gleichungen.html'
NAME = 'Exponential- und Logarithmusgleichungen'
MARKE_CSS = '\n/* ════════ Exponential- und Logarithmusgleichungen'
MARKE_JS = '<script>\n/* Leitprogramm Exponential- und Logarithmusgleichungen'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/terme-strukturen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = alt.replace('<title>Leitprogramm Struktur-Blick auf Terme</title>', '<title>Leitprogramm ' + NAME + '</title>')
    assert '<title>Leitprogramm ' + NAME + '</title>' in alt
    alt = alt.replace('lp-terme-strukturen-', 'lp-exp-log-gleichungen-')

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Terme und Strukturen', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Struktur-Blick'), alt.find(MARKE_JS)) if k > 0)
basis = alt[i:j]
assert 'lp-exp-log-gleichungen-stand' in basis and 'terme-strukturen' not in basis
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken (wie im Vorbild).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Exponential- und Logarithmusgleichungen (25.12.2026) — Kapitelmuster wie die anderen Leitprogramme ════════
   Grundgerüst (Leiste, Übungen, Festhalten, PDF-Weg, Umformer) wie in den Leitprogrammen Quadratische Gleichungen und
   Struktur-Blick auf Terme. Farben: Gleichung blau, Umformung und Substitution orange, Lösung grün, Fehler rot. */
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
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.nb{white-space:nowrap}
/* Übungen */
.ue-eingabe{display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.ue-eingabe input{width:5.2em;max-width:100%}
.ue-eingabe input.menge{width:9em}
.ue-eingabe select{font-family:var(--sans);font-size:.9rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;
  background:var(--papier);color:var(--tinte);max-width:100%}
.ue-aufgabe{line-height:1.9}
/* Umformer: Verlauf wie im Heft — Gleichung links, die Umformung rechts daneben. */
.umformer{max-width:720px;margin:10px auto 6px}
.uf-verlauf{display:grid;grid-template-columns:minmax(0,auto) auto;justify-content:start;align-items:center;gap:6px 22px;padding:10px 14px;
  border:1px solid var(--linie);border-radius:9px;background:var(--karte);min-height:2.6em;overflow-x:auto}
.uf-zeile{display:contents}
.uf-gl{color:var(--blau)}
.uf-op{color:var(--orange);font-size:.92em}
/* Schmaler Bildschirm: Die Umformung rückt unter die Gleichung, sonst drückt sie die Gleichung auf 7 px Ziffernhöhe zusammen. */
@media(max-width:560px){
  .uf-verlauf{grid-template-columns:minmax(0,1fr);gap:2px;padding:10px 10px}
  .uf-op{justify-self:end;margin-bottom:6px}
  .uf-op:empty{display:none}
}
.uf-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px}
.uf-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.uf-knopf{font-family:var(--sans);font-size:.88rem;cursor:pointer;border-radius:8px;padding:6px 12px;border:1.5px solid var(--orange-rand);
  background:var(--orange-hell);color:var(--tinte);text-align:left;max-width:100%}
.uf-knopf:hover,.uf-knopf:focus-visible{border-color:var(--orange)}
.uf-feld{font-family:var(--sans);font-size:.92rem;display:inline-flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:100%}
.uf-feld input{width:4.2em;max-width:100%;font-family:var(--mono);font-size:.95rem;padding:4px 6px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte)}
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
.uf-loesung{color:var(--gruen);font-size:1.02rem;padding:4px 2px;overflow-x:auto;max-width:100%}
.uf-probe{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:4px 2px;overflow-x:auto;max-width:100%}
.eingabehilfe{font-family:var(--sans);font-size:.84rem;color:var(--tinte-2);margin:6px 0 12px}
.eingabehilfe code,.uf-frage code,.uf-rueck code,.ue-rueck code{font-family:var(--mono);font-size:.9em;background:var(--papier-2);padding:1px 5px;border-radius:4px}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:2px 0}
table.wege{border-collapse:collapse;font-family:var(--sans);font-size:.88rem;margin:6px 0 12px;width:100%}
table.wege th,table.wege td{border-bottom:1px solid var(--linie);padding:6px 8px;text-align:left;vertical-align:top}
table.wege th{font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--tinte-2)}
table.werte{border-collapse:collapse;font-family:var(--mono);font-size:.86rem;margin:6px 0 10px}
table.werte th,table.werte td{border:1px solid var(--linie);padding:3px 9px;text-align:right}
table.werte th{font-family:var(--sans);font-weight:600;background:var(--papier-2)}
.tabhuelle{overflow-x:auto;max-width:100%}
/* Das lange Titelwort darf bei 360 px an der Fuge trennen (sonst ist die Seite 370 px breit). */
/* Bild zu einer Aufgabe (1f, 4g): Kurven mit Buchstaben, Waagrechte orange, Grenze der Definitionsmenge gepunktet */
.aufgbild{margin:10px 0 4px;max-width:440px}
.aufgbild svg{display:block;width:100%;height:auto;background:var(--karte);border:1px solid var(--linie);border-radius:9px}
.aufgbild .ab-r{stroke:var(--linie);stroke-width:.6}
.aufgbild .ab-a{stroke:var(--tinte-2);stroke-width:1.1}
.aufgbild .ab-z{fill:var(--tinte-2);font:10px var(--mono,ui-monospace,monospace)}
.aufgbild .ab-k1{fill:none;stroke:var(--blau);stroke-width:2.4;stroke-linejoin:round}
.aufgbild .ab-k2{fill:none;stroke:var(--rot);stroke-width:2.2;stroke-dasharray:7 5;stroke-linejoin:round}
.aufgbild .ab-w{stroke:var(--orange);stroke-width:1.8}
.aufgbild .ab-s{stroke:var(--tinte-2);stroke-width:1;stroke-dasharray:2 4}
.aufgbild .ab-t1{fill:var(--blau);font:700 14px system-ui,sans-serif}
.aufgbild .ab-t2{fill:var(--rot);font:700 14px system-ui,sans-serif}
.aufgbild .ab-tw{fill:var(--orange);font:600 11.5px system-ui,sans-serif}
.aufgbild .ab-ts{fill:var(--tinte-2);font:11px system-ui,sans-serif}
.nb{white-space:nowrap}
@media(max-width:480px){.kopf h1{font-size:1.75rem} table.werte{font-size:.78rem} table.werte th,table.werte td{padding:3px 5px}}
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


def aufgbild(label, x0, x1, y0, y1, xt, yt, kurven, waag=(), senk=(), texte=()):
    """Statisches SVG zu einer Aufgabe: Achsen, Kurven (Liste von (Klasse, [(x, y) …])), Waagrechte, Senkrechte, Texte.
    Farben über die Variablen der Seite (hell und dunkel); Kurven tragen Buchstaben, nicht nur Farben."""
    W, H, l, r, o, u = 360, 250, 14, 14, 12, 14
    X = lambda x: l + (x - x0) / (x1 - x0) * (W - l - r)
    Y = lambda y: H - u - (y - y0) / (y1 - y0) * (H - o - u)
    z = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
    t = lambda v: ('−' if v < 0 else '') + z(abs(v))
    a = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{label}">']
    for v in xt:
        if v: a.append(f'<line class="ab-r" x1="{z(X(v))}" y1="{o}" x2="{z(X(v))}" y2="{H - u}"/><text class="ab-z" x="{z(X(v))}" y="{z(Y(0) + 13)}" text-anchor="middle">{t(v)}</text>')
    for v in yt:
        if v: a.append(f'<line class="ab-r" x1="{l}" y1="{z(Y(v))}" x2="{W - r}" y2="{z(Y(v))}"/><text class="ab-z" x="{z(X(0) - 5)}" y="{z(Y(v) + 4)}" text-anchor="end">{t(v)}</text>')
    a.append(f'<line class="ab-a" x1="{l}" y1="{z(Y(0))}" x2="{W - r}" y2="{z(Y(0))}"/><line class="ab-a" x1="{z(X(0))}" y1="{o}" x2="{z(X(0))}" y2="{H - u}"/>')
    a.append(f'<text class="ab-z" x="{W - r - 2}" y="{z(Y(0) - 6)}" text-anchor="end" font-style="italic">x</text><text class="ab-z" x="{z(X(0) + 7)}" y="{o + 9}" font-style="italic">y</text>')
    for xs, kl in senk: a.append(f'<line class="{kl}" x1="{z(X(xs))}" y1="{o}" x2="{z(X(xs))}" y2="{H - u}"/>')
    for ys, kl in waag: a.append(f'<line class="{kl}" x1="{l}" y1="{z(Y(ys))}" x2="{W - r}" y2="{z(Y(ys))}"/>')
    for kl, pts in kurven:
        a.append(f'<polyline class="{kl}" points="' + ' '.join(f'{z(X(x))},{z(Y(y))}' for x, y in pts if y0 - 1e-9 <= y <= y1 + 1e-9) + '"/>')
    for x, y, kl, txt, anker in texte: a.append(f'<text class="{kl}" x="{z(X(x))}" y="{z(Y(y))}" text-anchor="{anker}">{txt}</text>')
    return '\n            <figure class="aufgbild">' + ''.join(a) + '</svg></figure>'


import math as _m
BILD1 = aufgbild('Graph K von y gleich 3 hoch x, dazu die Waagrechten y gleich 5 und y gleich minus 2', -4.4, 3.2, -3.4, 8.2,
                 range(-4, 4), range(-3, 9),
                 [('ab-k1', [(-4.4 + i * 0.02, 3 ** (-4.4 + i * 0.02)) for i in range(0, 381)])],
                 waag=[(5, 'ab-w'), (-2, 'ab-w')],
                 texte=[(1.55, 7.4, 'ab-t1', 'K', 'end'), (-4.3, 5.3, 'ab-tw', 'y = 5', 'start'), (-4.3, -1.7, 'ab-tw', 'y = −2', 'start')])
_A = [(15 + 10 ** (-3 + i * 0.01), _m.log10((15 + 10 ** (-3 + i * 0.01)) * 10 ** (-3 + i * 0.01))) for i in range(0, 420) if 15 + 10 ** (-3 + i * 0.01) <= 28]
_B = [(-10 ** (1.08 - i * 0.01), _m.log10(10 ** (1.08 - i * 0.01) * (10 ** (1.08 - i * 0.01) + 15))) for i in range(0, 420)]
BILD4 = aufgbild('Kurve A rechts von x gleich 15, gestrichelte Kurve B links von der y-Achse, dazu die Waagrechte y gleich 2', -12.5, 28.5, -1.6, 3.4,
                 range(-10, 30, 5), range(-1, 4),
                 [('ab-k1', _A), ('ab-k2', _B)],
                 waag=[(2, 'ab-w')], senk=[(15, 'ab-s')],
                 texte=[(26.3, 2.75, 'ab-t1', 'A', 'middle'), (-11.3, 2.75, 'ab-t2', 'B', 'middle'), (7.5, 2.15, 'ab-tw', 'y = 2', 'middle'), (14.4, -1.25, 'ab-ts', 'x = 15', 'end')])

MENGE = ('<p class="eingabehilfe">Lösungsmengen tippst du so: <code>{3}</code>, <code>{-1; 2}</code>, <code>{5/3}</code>, '
         'die leere Menge als <code>{}</code>. Brüche mit Schrägstrich, Dezimalzahlen mit Punkt.</p>')
OHNE = MENGE.replace('</p>', ' Rechne ohne Taschenrechner.</p>')
RECHNER = MENGE.replace('</p>', ' Näherungen auf drei Dezimalen; dafür brauchst du den Taschenrechner.</p>')


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, hilfe, uebungen, aufgaben, mehr, komp='K1'):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 2.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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
      {hilfe}
      <div class="duo">
        {ue}
      </div>

      <p class="phase"><span>⑤</span> Aufgaben mit Lösungen</p>
{aufgaben}
      <p class="ausf">Mehr dazu: {mehr}</p>
    </section>'''


TS = '../schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html'
LP_LOG = 'logarithmen.html'
LP_POT = 'potenzen-wurzeln.html'
LP_GG = 'gleichungen-grundlagen.html'
LP_QG = 'quadratische-gleichungen.html'
P = 's2-2b-lp-'

# ------------------------------------------------------------------ Kapitel 0
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · SP 1.2 · SP 1.3 · GF 2.1 · GF 2.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Dieses Leitprogramm setzt voraus: Potenzgesetze, den Logarithmus als Exponenten samt Logarithmengesetzen und Basiswechsel, die Probe und das Lösen quadratischer Gleichungen. Der Vortest zeigt dir, ob das sitzt. Wo nicht, führt dich der Link bei der Lösung zum passenden Leitprogramm.</p>
      <p class="phase"><span>▶</span> Zur Auffrischung</p>
      ''' + clipkarte('s1-3-logarithmus-begriff', 'Logarithmus: der gesuchte Exponent') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Schreib als Potenz der angegebenen Basis: \(243\) (Basis \(3\)), \(\tfrac{1}{32}\) (Basis \(2\)), \(0.0001\) (Basis \(10\)) und \(\sqrt{5}\) (Basis \(5\)).',
     rf'<p>\(3^5\); \(2^{{-5}}\); \(10^{{-4}}\); \(5^{{\frac{{1}}{{2}}}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_POT}#k1">Potenzen und Wurzeln</a>, Kapitel 1 und 3.</p>', ''),
    ('0b', 2, r'Schreib als eine Potenz von \(2\): \(8^x\), \(4^{x+1}\) und \(2^x \cdot 2^3\).',
     rf'<p>\(\left(2^3\right)^x = 2^{{3x}}\); \(\left(2^2\right)^{{x+1}} = 2^{{2x+2}}\); \(2^{{x+3}}\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_POT}#k1">Potenzen und Wurzeln</a>, Kapitel 1.</p>', ''),
    ('0c', 2, r'Bestimme ohne Taschenrechner \(\log_2(64)\) und \(\lg(0.01)\). Berechne mit dem Taschenrechner \(\log_4(30)\) auf drei Dezimalen.',
     rf'<p>\(\log_2(64) = 6\), denn \(2^6 = 64\). \(\lg(0.01) = -2\), denn \(10^{{-2}} = 0.01\). Basiswechsel: \(\log_4(30) = \tfrac{{\lg(30)}}{{\lg(4)}} \approx 2.453\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_LOG}#k1">Logarithmen</a>, Kapitel 1, 2 und 5.</p>', ''),
    ('0d', 2, r'Fasse zu einem Logarithmus zusammen und rechne aus, wo es geht: \(\lg(4) + \lg(25)\), \(\log_3(18) - \log_3(2)\) und \(\log_2(x) + \log_2(x + 1)\) für \(x \gt 0\). Schreib ausserdem \(\lg\left(2^x\right)\) als Produkt.',
     rf'<p>\(\lg(100) = 2\); \(\log_3(9) = 2\); \(\log_2\left(x \cdot (x + 1)\right) = \log_2\left(x^2 + x\right)\).</p><p>Potenzregel: \(\lg\left(2^x\right) = x \cdot \lg(2)\).</p><p class="komm">Unsicher? Leitprogramm <a href="{LP_LOG}#k3">Logarithmen</a>, Kapitel 3 und 4.</p>', ''),
    ('0e', 2, r'Löse \(u^2 - 7u - 18 = 0\). Prüfe dann mit der Probe, ob \(x = 3\) die Gleichung \(2^x + 1 = 9\) löst.',
     rf'<p>\((u - 9)(u + 2) = 0\): \(u = 9\) oder \(u = -2\). Probe: \(2^3 + 1 = 9\) ✓, also ist \(x = 3\) eine Lösung.</p><p class="komm">Unsicher? Leitprogramme <a href="{LP_QG}#k2">Quadratische Gleichungen</a> und <a href="{LP_GG}#k1">Gleichungen: Grundlagen</a>, Kapitel 1.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Exponenten vergleichen</div>
          <p><b>Exponentialgleichung:</b> Die Unbekannte steht im Exponenten, zum Beispiel \(5^{2x-1} = 125\).</p>
          <p><b>Gleiche Basis, gleiche Exponenten.</b> Für \(a \gt 0\) und \(a \neq 1\) gilt:</p>
          <p>\[ a^{T_1} = a^{T_2} \iff T_1 = T_2 \]</p>
          <p>Der Grund: Die Potenz \(a^x\) nimmt jeden positiven Wert an genau einer Stelle \(x\) an. Zwei Potenzen mit derselben Basis sind darum nur gleich, wenn ihre Exponenten gleich sind.</p>
          <p><b>Vorgehen:</b></p>
          <ol>
            <li>Beide Seiten als Potenz <b>derselben</b> Basis schreiben.</li>
            <li>Exponenten gleichsetzen.</li>
            <li>Die Gleichung für die Exponenten lösen, Probe.</li>
          </ol>
          <p>\[ \begin{aligned} 4^x &= 8 \\ \left(2^2\right)^x &= 2^3 \\ 2x &= 3 \\ x &= \tfrac{3}{2} \end{aligned} \]</p>
          <p>Brüche und Wurzeln sind auch Potenzen: \(\tfrac{1}{9} = 3^{-2}\), \(0.001 = 10^{-3}\), \(\sqrt{2} = 2^{\frac{1}{2}}\), \(1 = a^0\).</p>
          <p><b>Keine Lösung</b> hat \(a^{T} = b\), wenn \(b \leq 0\) ist: Eine Potenz mit positiver Basis ist für jedes \(x\) positiv. Dann ist \(\mathbb{L} = \{\,\}\).</p>
          <p class="komm">Die Lösung darf negativ, null oder ein Bruch sein. Nur die rechte Seite \(b\) muss positiv sein.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Basis wie einen Faktor behandeln: \(4^x = 8\) gibt nicht \(x = 8 : 4 = 2\). Probe: \(4^2 = 16\).</p>
          <p>Exponenten bei verschiedenen Basen vergleichen: Aus \(2^{x+3} = 4^x\) folgt nicht \(x + 3 = x\). Erst \(4^x = 2^{2x}\) schreiben.</p>
          <p>Bei der Potenz einer Potenz nur einen Teil multiplizieren: \(9^{x+1} = 3^{2(x+1)} = 3^{2x+2}\), nicht \(3^{2x+1}\).</p>
          <p>Negative rechte Seite mit negativem Exponenten verwechseln: \(3^x = \tfrac{1}{9}\) hat die Lösung \(-2\). \(3^x = -9\) hat keine.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 14, [
    ('1a', 3, r'Löse ohne Taschenrechner: \(4^{x-1} = 64\), \(10^{3x} = 0.01\) und \(7^{2x+6} = 1\).',
     r'<p>\(4^{x-1} = 4^3\): \(x - 1 = 3\), \(\mathbb{L} = \{4\}\).</p><p>\(10^{3x} = 10^{-2}\): \(3x = -2\), \(\mathbb{L} = \left\{-\tfrac{2}{3}\right\}\).</p><p>\(7^{2x+6} = 7^0\): \(2x + 6 = 0\), \(\mathbb{L} = \{-3\}\).</p>', ''),
    ('1b', 3, r'Stell zuerst dieselbe Basis her: \(25^x = 125\), \(8^{x+1} = 4^{x+3}\) und \(\left(\tfrac{1}{2}\right)^x = 16\).',
     r'<p>\(5^{2x} = 5^3\): \(\mathbb{L} = \left\{\tfrac{3}{2}\right\}\).</p><p>\(2^{3x+3} = 2^{2x+6}\): \(3x + 3 = 2x + 6\), \(\mathbb{L} = \{3\}\). Probe: \(8^4 = 4096\) und \(4^6 = 4096\) ✓.</p><p>\(2^{-x} = 2^4\): \(\mathbb{L} = \{-4\}\).</p>', ''),
    ('1c', 2, r'Gib die Lösungsmenge an und begründe: \(6^{x+2} = -36\) und \(6^{x+2} = \tfrac{1}{36}\).',
     r'<p>\(6^{x+2} = -36\): \(\mathbb{L} = \{\,\}\), denn eine Potenz von \(6\) ist für jedes \(x\) positiv.</p><p>\(6^{x+2} = 6^{-2}\): \(x + 2 = -2\), \(\mathbb{L} = \{-4\}\). Die rechte Seite ist positiv; negativ ist nur der Exponent.</p>', ''),
    ('1d', 2, r'In einem Heft steht: «\(16^x = 64\), also \(x = 4\).» Mach die Probe, benenne den Fehler und löse richtig.',
     r'<p>Probe: \(16^4 = 65\,536\), nicht \(64\). Der Fehler: \(64 : 16 = 4\) gerechnet, als wäre \(16\) ein Faktor.</p><p>Richtig: \(\left(2^4\right)^x = 2^6\), also \(4x = 6\) und \(\mathbb{L} = \left\{\tfrac{3}{2}\right\}\). Probe: \(16^{1.5} = 16 \cdot \sqrt{16} = 64\) ✓.</p>', ''),
    ('1e', 2, r'Jemand vergleicht in \(3^{x+4} = 27^x\) die Exponenten direkt: «\(x + 4 = x\), also keine Lösung.» Erkläre, warum das nicht erlaubt ist, und löse richtig.',
     r'<p>Die Regel «gleiche Potenzen, gleiche Exponenten» gilt nur bei <b>gleicher</b> Basis. Hier stehen die Basen \(3\) und \(27\).</p><p>Richtig: \(27^x = 3^{3x}\), also \(x + 4 = 3x\) und \(\mathbb{L} = \{2\}\). Probe: \(3^6 = 729\) und \(27^2 = 729\) ✓.</p>', ''),
    ('1f', 2, r'Das Bild zeigt den Graphen K von \(y = 3^x\) und die Waagrechten \(y = 5\) und \(y = -2\). Zähle nur die Schnittpunkte; ablesen musst du nichts. (1) Wie viele Schnittpunkte hat K mit jeder der beiden Waagrechten und mit der \(x\)-Achse? Was heisst das für die Anzahl der Lösungen von \(3^x = 5\), \(3^x = -2\) und \(3^x = 0\)? (2) Begründe am Bild: \(3^x = b\) hat für jedes \(b \gt 0\) genau eine Lösung.',
     rf'<p>(1) Mit \(y = 5\) genau einen: \(3^x = 5\) hat genau eine Lösung (ihren Wert liefert Kapitel 2). Mit \(y = -2\) und mit der \(x\)-Achse keinen: K liegt ganz oberhalb der \(x\)-Achse. Nach links kommt K ihr beliebig nahe, erreicht sie aber nie. \(3^x = -2\) und \(3^x = 0\) haben keine Lösung.</p><p>(2) K steigt von links nach rechts ständig. Nach links nähert sich K der \(x\)-Achse, nach rechts wächst K über jede Höhe hinaus. Jede Waagrechte oberhalb der \(x\)-Achse wird darum genau einmal geschnitten.</p><p class="komm">Zum Ausprobieren: Themenseite 2.2b, <a href="{TS}#anim-schnittpunkt">Gleichung als Schnittpunkt-Frage</a>.</p>', BILD1),
])
k1 = kapitel(1, 'vergleichen', 'Gleiche Basis: Exponenten vergleichen', 40,
             r'Du löst Exponentialgleichungen, bei denen sich beide Seiten als Potenz derselben Basis schreiben lassen, ohne Taschenrechner. Du erkennst, wann eine Exponentialgleichung keine Lösung hat.',
             (P + 'vergleichen', 'Gleiche Basis: Exponenten vergleichen'),
             umformer(1, 'Umformer: gleiche Basis herstellen und Exponenten vergleichen'),
             (P + 'kontrolle-vergleichen', 'Kontrollfragen: Exponenten vergleichen'),
             fest1, OHNE, [uebung('basis-zahl', 'Potenz gleich Zahl'), uebung('basis-beide', 'Zwei Potenzen, eine Basis')],
             auf1, f'<a href="{TS}#definition">Themenseite 2.2b, Definitionen und Lösungsverfahren</a>')

# ------------------------------------------------------------------ Kapitel 2
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Logarithmieren</div>
          <p>Lässt sich die rechte Seite nicht als Potenz der Basis schreiben, liefert der Logarithmus den Exponenten (Leitprogramm <a href="logarithmen.html#k1">Logarithmen</a>, Kapitel 1). Für \(a \gt 0\), \(a \neq 1\) und \(b \gt 0\):</p>
          <p>\[ a^x = b \iff x = \log_a(b) \]</p>
          <p><b>Exakt und genähert.</b> \(x = \log_3(20)\) ist die <b>exakte</b> Lösung. Den Näherungswert gibt der Basiswechsel am Taschenrechner:</p>
          <p>\[ \log_3(20) = \frac{\lg(20)}{\lg(3)} \approx 2.727 \]</p>
          <p>Schreib bei einer Näherung \(\approx\) und runde erst am Schluss. Kontrolle durch Einschachteln: \(3^2 = 9 \lt 20 \lt 27 = 3^3\), also liegt die Lösung zwischen \(2\) und \(3\).</p>
          <p><b>Vorgehen:</b></p>
          <ol>
            <li>Die Potenz allein stellen: \(5 \cdot 2^x = 60\) wird zu \(2^x = 12\).</li>
            <li>Rechte Seite prüfen: Ist sie \(\leq 0\), ist \(\mathbb{L} = \{\,\}\). Ist sie eine Potenz der Basis: Exponenten vergleichen.</li>
            <li>Sonst logarithmieren: \(x = \log_2(12) \approx 3.585\).</li>
          </ol>
          <p><b>Zwei verschiedene Basen:</b> beide Seiten logarithmieren. Das ist erlaubt, weil beide Seiten positiv sind. Die Potenzregel holt die Exponenten nach vorn, und es bleibt eine lineare Gleichung:</p>
          <p>\[ \begin{aligned} 2^{x+1} &= 3^x \\ (x + 1) \cdot \lg(2) &= x \cdot \lg(3) \\ x &= \frac{\lg(2)}{\lg(3) - \lg(2)} \approx 1.710 \end{aligned} \]</p>
          <p class="komm">Steht im Exponenten mehr als \(x\), liefert der Logarithmus den ganzen Exponenten: \(7^{3x+2} = 50\) gibt \(3x + 2 = \log_7(50)\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Faktor und Basis zusammenziehen: \(5 \cdot 2^x\) ist nicht \(10^x\). Der Exponent gehört nur zur \(2\). Mit \(x = 2\): \(5 \cdot 4 = 20\), aber \(10^2 = 100\).</p>
          <p>Basis und Argument vertauschen: \(3^x = 20\) gibt \(x = \log_3(20)\), nicht \(\log_{20}(3)\).</p>
          <p>Die Klammer um den Exponenten vergessen: \(\lg\left(2^{x+1}\right) = (x + 1) \cdot \lg(2)\), nicht \(x + 1 \cdot \lg(2)\).</p>
          <p>Eine negative Zahl logarithmieren: \(10^x = -4\) hat keine Lösung; \(\lg(-4)\) gibt es nicht.</p>
          <p>Zu früh runden oder \(=\) statt \(\approx\) schreiben: \(\log_3(20) = 2.727\) stimmt nicht genau.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Gib die Lösung exakt und auf drei Dezimalen an: \(7^x = 50\), \(2 \cdot 5^x = 9\) und \(10^x = 250\).',
     r'<p>\(x = \log_7(50) = \tfrac{\lg(50)}{\lg(7)} \approx 2.010\).</p><p>\(5^x = 4.5\): \(x = \log_5(4.5) \approx 0.935\).</p><p>\(x = \lg(250) \approx 2.398\).</p>', ''),
    ('2b', 2, r'Löse \(3^{2x+1} = 100\): exakt und auf drei Dezimalen.',
     r'<p>\(2x + 1 = \log_3(100)\), also \(x = \dfrac{\log_3(100) - 1}{2}\). Mit \(\log_3(100) \approx 4.192\): \(x \approx 1.596\).</p><p class="komm">Probe: \(3^{2 \cdot 1.596 + 1} = 3^{4.192} \approx 100.0\) ✓.</p>', ''),
    ('2c', 3, r'Löse \(5^x = 2^{x+3}\): exakt und auf drei Dezimalen.',
     r'<p>Beide Seiten logarithmieren: \(x \cdot \lg(5) = (x + 3) \cdot \lg(2)\). Ausmultiplizieren und sammeln: \(x \cdot \left(\lg(5) - \lg(2)\right) = 3 \cdot \lg(2)\).</p><p>\(x = \dfrac{3 \cdot \lg(2)}{\lg(5) - \lg(2)} \approx 2.269\).</p><p class="komm">Probe: \(5^{2.269} \approx 38.5\) und \(2^{5.269} \approx 38.6\) ✓ (der kleine Unterschied kommt vom Runden).</p>', ''),
    ('2d', 2, r'In einem Heft steht: «\(3 \cdot 2^x = 21\), also \(6^x = 21\) und \(x = \log_6(21) \approx 1.699\).» Mach die Probe, benenne den Fehler und löse richtig.',
     r'<p>Probe: \(3 \cdot 2^{1.699} \approx 3 \cdot 3.25 = 9.74\), nicht \(21\). Der Fehler: \(3 \cdot 2^x\) ist nicht \((3 \cdot 2)^x\); der Exponent gehört nur zur \(2\).</p><p>Richtig: \(2^x = 7\), also \(x = \log_2(7) \approx 2.807\).</p>', ''),
    ('2e', 2, r'Zwischen welchen aufeinanderfolgenden ganzen Zahlen liegt die Lösung von \(3^x = 50\)? Begründe ohne Taschenrechner. Erkläre dann, warum \(3^x = -50\) keine Lösung hat.',
     r'<p>\(3^3 = 27 \lt 50 \lt 81 = 3^4\): Die Lösung liegt zwischen \(3\) und \(4\).</p><p>\(3^x\) ist für jedes \(x\) positiv, kann also nie \(-50\) sein: \(\mathbb{L} = \{\,\}\). Logarithmieren hilft nicht: \(\log_3(-50)\) gibt es nicht.</p>', ''),
])
k2 = kapitel(2, 'logarithmieren', 'Logarithmieren: wenn die Basen nicht passen', 50,
             r'Du löst Exponentialgleichungen mit dem Logarithmus, auch mit zwei verschiedenen Basen. Du gibst die exakte Lösung als Logarithmus an und unterscheidest sie vom gerundeten Näherungswert.',
             (P + 'logarithmieren', 'Logarithmieren: wenn die Basen nicht passen'),
             umformer(2, 'Umformer: Potenz allein stellen und logarithmieren'),
             (P + 'kontrolle-logarithmieren', 'Kontrollfragen: Logarithmieren'),
             fest2, RECHNER, [uebung('log-exakt', 'Die exakte Lösung'), uebung('log-naeherung', 'Exakt, dann runden'),
                              uebung('zwei-basen', 'Zwei verschiedene Basen')],
             auf2, f'<a href="{TS}#typen">Themenseite 2.2b, Exponentialgleichungen</a>; Leitprogramm <a href="{LP_LOG}#k5">Logarithmen, Kapitel 5 (Basiswechsel)</a>')

# ------------------------------------------------------------------ Kapitel 3
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Summen von Potenzen</div>
          <p>Steht die Unbekannte in <b>mehreren</b> Potenzen, die addiert oder subtrahiert werden, hilft Logarithmieren nicht direkt: Für \(\lg(a + b)\) gibt es kein Gesetz. Zuerst muss aus der Summe <b>eine</b> Potenz werden.</p>
          <p><b>Ausklammern</b>, wenn dieselbe Potenz mehrmals vorkommt, nur verschoben. Mit \(a^{x+k} = a^x \cdot a^k\):</p>
          <p>\[ \begin{aligned} 2^{x+3} + 2^x &= 45 \\ 2^x \cdot \left(2^3 + 1\right) &= 45 \\ 2^x &= 5 \end{aligned} \]</p>
          <p>Jetzt steht eine einzige Potenz da: \(x = \log_2(5) \approx 2.322\).</p>
          <p><b>Substituieren</b>, wenn eine Potenz das Quadrat der anderen ist, zum Beispiel \(4^x = \left(2^x\right)^2\):</p>
          <ol>
            <li>Substitution: \(u = 2^x\). Weil eine Potenz positiv ist, gilt \(u \gt 0\).</li>
            <li>Die quadratische Gleichung in \(u\) lösen.</li>
            <li>Lösungen mit \(u \leq 0\) <b>verwerfen</b>.</li>
            <li>Rücksubstitution: für jedes positive \(u\) die Gleichung \(2^x = u\) lösen.</li>
          </ol>
          <p>\[ \begin{aligned} 4^x - 2 \cdot 2^x - 8 &= 0 \\ u^2 - 2u - 8 &= 0 \\ u = 4 \text{ oder } u &= -2 \end{aligned} \]</p>
          <p>\(u = -2\) fällt weg. Aus \(2^x = 4\) folgt \(x = 2\): \(\mathbb{L} = \{2\}\).</p>
          <p class="komm">\(u = 1\) ist positiv und bleibt: \(a^x = 1\) hat die Lösung \(x = 0\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Exponenten addieren, obwohl eine Summe dasteht: \(2^{x+3} + 2^x\) ist nicht \(2^{2x+3}\). Exponenten addiert man nur beim Multiplizieren von Potenzen.</p>
          <p>Gliedweise logarithmieren: \(\lg(a + b)\) ist nicht \(\lg(a) + \lg(b)\).</p>
          <p>Die Rücksubstitution vergessen: \(u = 4\) ist noch nicht die Lösung. Gesucht ist \(x\) mit \(2^x = 4\).</p>
          <p>Ein negatives \(u\) weiterrechnen: Aus \(2^x = -2\) wird nicht \(x = -1\). Probe: \(2^{-1} = \tfrac{1}{2}\).</p>
          <p>Beim Ausklammern die \(1\) vergessen: \(2^{x+3} + 2^x = 2^x \cdot (8 + 1)\), nicht \(2^x \cdot 8\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 2, r'Löse ohne Taschenrechner: \(2^{x+4} - 2^x = 120\).',
     r'<p>\(2^x \cdot \left(2^4 - 1\right) = 120\), also \(15 \cdot 2^x = 120\) und \(2^x = 8\): \(\mathbb{L} = \{3\}\).</p><p class="komm">Probe: \(2^7 - 2^3 = 128 - 8 = 120\) ✓.</p>', ''),
    ('3b', 3, r'Löse ohne Taschenrechner: \(4^x - 12 \cdot 2^x + 32 = 0\).',
     r'<p>\(u = 2^x\): \(u^2 - 12u + 32 = 0\), also \((u - 4)(u - 8) = 0\). Beide Lösungen sind positiv.</p><p>\(2^x = 4\) gibt \(x = 2\); \(2^x = 8\) gibt \(x = 3\): \(\mathbb{L} = \{2;\ 3\}\).</p><p class="komm">Probe: \(16 - 48 + 32 = 0\) ✓ und \(64 - 96 + 32 = 0\) ✓.</p>', ''),
    ('3c', 3, r'Löse ohne Taschenrechner: \(25^x - 4 \cdot 5^x - 5 = 0\).',
     r'<p>\(u = 5^x\): \(u^2 - 4u - 5 = 0\), also \((u - 5)(u + 1) = 0\): \(u = 5\) oder \(u = -1\).</p><p>\(u = -1\) fällt weg, weil \(5^x\) positiv ist. \(5^x = 5\) gibt \(x = 1\): \(\mathbb{L} = \{1\}\).</p><p class="komm">Probe: \(25 - 20 - 5 = 0\) ✓.</p>', ''),
    ('3d', 2, r'In einem Heft steht: «\(4^x - 3 \cdot 2^x - 4 = 0\). Mit \(u = 2^x\): \(u^2 - 3u - 4 = 0\), \(u = 4\) oder \(u = -1\). Also \(\mathbb{L} = \{-1;\ 4\}\).» Finde die zwei Fehler und gib die richtige Lösungsmenge an.',
     r'<p>Erster Fehler: \(4\) und \(-1\) sind Werte von \(u\), nicht von \(x\); die Rücksubstitution fehlt. Zweiter Fehler: \(u = -1\) muss verworfen werden, denn \(2^x\) ist nie negativ.</p><p>Richtig: \(2^x = 4\) gibt \(x = 2\), also \(\mathbb{L} = \{2\}\). Probe: \(16 - 12 - 4 = 0\) ✓.</p>', ''),
    ('3e', 3, r'Löse \(7^{x+1} + 7^x = 20\): exakt und auf drei Dezimalen. Begründe, warum du nicht jedes Glied einzeln logarithmieren darfst.',
     r'<p>\(7^x \cdot (7 + 1) = 20\), also \(7^x = 2.5\) und \(x = \log_7(2.5) \approx 0.471\).</p><p>Gliedweise logarithmieren hiesse, \(\lg(a + b) = \lg(a) + \lg(b)\) zu benutzen. Dieses Gesetz gibt es nicht: \(\lg(a) + \lg(b)\) ist \(\lg(a \cdot b)\).</p><p class="komm">Probe: \(7^{1.471} + 7^{0.471} \approx 17.5 + 2.5 = 20.0\) ✓.</p>', ''),
])
k3 = kapitel(3, 'substituieren', 'Summen von Potenzen: ausklammern und substituieren', 50,
             r'Du löst Exponentialgleichungen, in denen Potenzen addiert oder subtrahiert werden: durch Ausklammern oder mit der Substitution \(u = a^x\). Du verwirfst Werte \(u \leq 0\) und denkst an die Rücksubstitution.',
             (P + 'substituieren', 'Summen von Potenzen: ausklammern und substituieren'),
             umformer(3, 'Umformer: ausklammern oder substituieren'),
             (P + 'kontrolle-substituieren', 'Kontrollfragen: ausklammern und substituieren'),
             fest3, OHNE, [uebung('ausklammern', 'Ausklammern'), uebung('ruecksub', 'Rücksubstitution'), uebung('substitution', 'Substituieren')],
             auf3, f'<a href="{TS}#typen">Themenseite 2.2b, Exponentialgleichungen</a>; Leitprogramm <a href="{LP_QG}#k4">Quadratische Gleichungen, Kapitel 4</a>')

# ------------------------------------------------------------------ Kapitel 4
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Logarithmusgleichungen</div>
          <p><b>Logarithmusgleichung:</b> Die Unbekannte steht im Argument eines Logarithmus, zum Beispiel \(\log_2(x - 1) = 3\).</p>
          <p><b>Vorgehen:</b></p>
          <ol>
            <li><b>Definitionsmenge</b> \(\mathbb{D}\) bestimmen: Jedes Argument muss positiv sein. Bei mehreren Logarithmen gelten alle Bedingungen zugleich.</li>
            <li>Mit den Logarithmengesetzen zu <b>einem</b> Logarithmus zusammenfassen.</li>
            <li><b>Entlogarithmieren</b> mit der Definition: \(\log_a(T) = c\) heisst \(T = a^c\).</li>
            <li>Die Gleichung lösen. Ihre Lösungen sind erst <b>Kandidaten</b>.</li>
            <li>Kandidaten mit \(\mathbb{D}\) vergleichen. Was nicht in \(\mathbb{D}\) liegt, ist eine <b>Scheinlösung</b>.</li>
          </ol>
          <p>\[ \log_2(x) + \log_2(x - 6) = 4 \] \[ \mathbb{D}:\ x \gt 6 \]</p>
          <p>\[ \begin{aligned} \log_2\left(x \cdot (x - 6)\right) &= 4 \\ x^2 - 6x &= 2^4 \\ x = 8 \text{ oder } x &= -2 \end{aligned} \]</p>
          <p>\(-2\) liegt nicht in \(\mathbb{D}\): \(\mathbb{L} = \{8\}\). Probe: \(\log_2(8) + \log_2(2) = 3 + 1 = 4\) ✓.</p>
          <p><b>Woher die Scheinlösung kommt.</b> Das Entlogarithmieren selbst ist harmlos: \(\log_a(T) = c\) und \(T = a^c\) haben dieselben Lösungen, denn \(a^c\) ist positiv, also ist es auch \(T\). Zwei andere Schritte können die Definitionsmenge vergrössern:</p>
          <ul>
            <li><b>Zusammenfassen.</b> \(\log_2(x) + \log_2(x - 6)\) gibt es nur für \(x \gt 6\). Der zusammengefasste Term \(\log_2\left(x \cdot (x - 6)\right)\) ist auch für \(x \lt 0\) definiert, weil das Produkt zweier negativer Zahlen positiv ist.</li>
            <li><b>Argumente gleichsetzen.</b> Bei gleicher Basis folgt aus \(\log_a(T_1) = \log_a(T_2)\), dass \(T_1 = T_2\) ist. Umgekehrt gilt das nicht immer: \(T_1 = T_2\) kann auch dort stimmen, wo beide Argumente negativ sind. \(\lg(x - 7) = \lg(2x - 10)\) führt auf \(x = 3\); dort stünde auf beiden Seiten \(\lg(-4)\).</li>
          </ul>
          <p>Darum: zuerst \(\mathbb{D}\) der <b>gegebenen</b> Gleichung bestimmen und am Schluss jeden Kandidaten damit vergleichen.</p>
          <p class="komm">Der <b>Wert</b> eines Logarithmus darf negativ sein: \(\log_3(x) = -2\) hat die Lösung \(x = 3^{-2} = \tfrac{1}{9}\). Positiv sein muss das Argument.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Definitionsmenge gar nicht bestimmen oder erst an der umgeformten Gleichung. Dann bleibt die Scheinlösung stehen: \(\mathbb{L} = \{-2;\ 8\}\) ist falsch.</p>
          <p>Nur ein Argument prüfen: Für \(\lg(x) + \lg(x - 15)\) genügt \(x \gt 0\) nicht. Es gilt die strengere Bedingung \(x \gt 15\).</p>
          <p>Summe statt Produkt: \(\lg(x) + \lg(x - 3)\) ist \(\lg\left(x \cdot (x - 3)\right)\), nicht \(\lg(2x - 3)\).</p>
          <p>Malnehmen statt potenzieren: \(\log_5(T) = 2\) heisst \(T = 5^2 = 25\), nicht \(5 \cdot 2 = 10\).</p>
          <p>Eine Lösung verlieren: \(\lg\left(x^2\right) = 2\) hat die Lösungen \(10\) und \(-10\). Die Umformung zu \(2 \cdot \lg(x) = 2\) gilt nur für \(x \gt 0\) und verliert \(-10\). Die Probe merkt das nicht.</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 16, [
    ('4a', 3, r'Löse ohne Taschenrechner: \(\log_4(3x - 5) = 2\), \(\lg(x) = -3\) und \(\log_3(x + 1) = 0\).',
     r'<p>\(\mathbb{D}:\ x \gt \tfrac{5}{3}\). \(3x - 5 = 4^2 = 16\), also \(x = 7 \in \mathbb{D}\): \(\mathbb{L} = \{7\}\).</p><p>\(\mathbb{D}:\ x \gt 0\). \(x = 10^{-3} = 0.001 \in \mathbb{D}\): \(\mathbb{L} = \{0.001\}\).</p><p>\(\mathbb{D}:\ x \gt -1\). \(x + 1 = 3^0 = 1\), also \(x = 0 \in \mathbb{D}\): \(\mathbb{L} = \{0\}\).</p>', ''),
    ('4b', 3, r'Löse \(\log_6(x) + \log_6(x - 5) = 2\). Gib die Definitionsmenge an.',
     r'<p>\(\mathbb{D}:\ x \gt 5\). Zusammenfassen: \(\log_6\left(x^2 - 5x\right) = 2\), also \(x^2 - 5x = 36\).</p><p>\(x^2 - 5x - 36 = 0\) gibt \((x - 9)(x + 4) = 0\): Kandidaten \(9\) und \(-4\). \(-4 \notin \mathbb{D}\) ist eine Scheinlösung: \(\mathbb{L} = \{9\}\).</p><p class="komm">Probe: \(\log_6(9) + \log_6(4) = \log_6(36) = 2\) ✓.</p>', ''),
    ('4c', 2, r'Löse \(\lg(3x + 2) - \lg(x - 1) = 1\).',
     r'<p>\(\mathbb{D}:\ x \gt 1\). \(\lg\left(\tfrac{3x + 2}{x - 1}\right) = 1\), also \(\tfrac{3x + 2}{x - 1} = 10\). Mit \(x - 1\) multiplizieren: \(3x + 2 = 10x - 10\), also \(7x = 12\).</p><p>\(x = \tfrac{12}{7} \approx 1.714 \in \mathbb{D}\): \(\mathbb{L} = \left\{\tfrac{12}{7}\right\}\).</p>', ''),
    ('4d', 2, r'In einem Heft steht: «\(\log_3(x) + \log_3(x + 6) = 3\). Also \(x^2 + 6x = 27\), \(x = 3\) oder \(x = -9\), \(\mathbb{L} = \{-9;\ 3\}\).» Was fehlt? Gib die richtige Lösungsmenge an.',
     r'<p>Es fehlt die Definitionsmenge: \(x \gt 0\) und \(x \gt -6\), also \(\mathbb{D}:\ x \gt 0\). \(-9\) liegt nicht darin: \(\log_3(-9)\) gibt es nicht.</p><p>\(\mathbb{L} = \{3\}\). Probe: \(\log_3(3) + \log_3(9) = 1 + 2 = 3\) ✓.</p>', ''),
    ('4e', 2, r'Begründe, ohne die Gleichung umzuformen: \(\lg(x - 5) = \lg(1 - x)\) hat keine Lösung.',
     r'<p>Die Argumente müssen beide positiv sein: \(x - 5 \gt 0\) verlangt \(x \gt 5\), und \(1 - x \gt 0\) verlangt \(x \lt 1\). Keine Zahl erfüllt beides. Die Definitionsmenge ist leer, also auch \(\mathbb{L} = \{\,\}\).</p><p class="komm">Wer trotzdem rechnet, erhält \(x - 5 = 1 - x\), also den Kandidaten \(x = 3\). Er liegt nicht in der Definitionsmenge.</p>', ''),
    ('4f', 2, r'Vertiefung: Löse \(2 \cdot \log_2(x) = 6\) und \(\log_2\left(x^2\right) = 6\). Vergleiche die Lösungsmengen und erkläre den Unterschied.',
     r'<p>\(2 \cdot \log_2(x) = 6\): \(\mathbb{D}:\ x \gt 0\). \(\log_2(x) = 3\), also \(x = 2^3 = 8\): \(\mathbb{L} = \{8\}\).</p><p>\(\log_2\left(x^2\right) = 6\): \(\mathbb{D} = \mathbb{R} \setminus \{0\}\). \(x^2 = 2^6 = 64\), also \(x = 8\) oder \(x = -8\); beide liegen in \(\mathbb{D}\): \(\mathbb{L} = \{-8;\ 8\}\).</p><p>Die zweite Gleichung ist auch für negative \(x\) definiert, die erste nicht. \(\log_2\left(x^2\right) = 2 \cdot \log_2(x)\) gilt nur für \(x \gt 0\): Wer die zweite Gleichung so umformt, verliert die Lösung \(-8\).</p>', ''),
    ('4g', 2, r'Das Bild gehört zur Gleichung \(\lg(x) + \lg(x - 15) = 2\) aus dem Umformer. Kurve A ist die linke Seite \(y = \lg(x) + \lg(x - 15)\). Kurve B (gestrichelt) ist der zusammengefasste Term \(y = \lg\left(x \cdot (x - 15)\right)\) für \(x \lt 0\); für \(x \gt 15\) fällt er mit A zusammen. (1) Wie viele Schnittpunkte hat die Waagrechte \(y = 2\) mit A, wie viele mit B? (2) Die Rechnung liefert die Kandidaten \(20\) und \(-5\). Auf welcher Kurve liegt welcher? Was folgt für die Lösungsmenge?',
     rf'<p>(1) Je einen.</p><p>(2) \(20\) gehört zum Schnittpunkt mit A: Dort gibt es die linke Seite der gegebenen Gleichung, \(20\) ist Lösung. \(-5\) gehört zum Schnittpunkt mit B. Links von der \(y\)-Achse gibt es nur den zusammengefassten Term, nicht die linke Seite der gegebenen Gleichung: \(\lg(-5)\) existiert nicht. \(-5\) ist eine Scheinlösung, \(\mathbb{{L}} = \{{20\}}\).</p><p class="komm">Die gepunktete Linie \(x = 15\) ist der Rand der Definitionsmenge. Mit einem Regler: Themenseite 2.2b, <a href="{TS}#anim-scheinloesung">Animation zur Scheinlösung</a>.</p>', BILD4),
])
k4 = kapitel(4, 'logarithmusgleichungen', 'Logarithmusgleichungen: Definitionsmenge zuerst', 50,
             r'Du löst Logarithmusgleichungen: Definitionsmenge bestimmen, zusammenfassen, entlogarithmieren, Kandidaten prüfen. Du erklärst, wie eine Scheinlösung entsteht.',
             (P + 'logarithmusgleichungen', 'Logarithmusgleichungen: Definitionsmenge zuerst'),
             umformer(4, 'Umformer: Definitionsmenge, entlogarithmieren, Kandidaten prüfen'),
             (P + 'kontrolle-logarithmusgleichungen', 'Kontrollfragen: Logarithmusgleichungen'),
             fest4, OHNE, [uebung('log-definition', 'Entlogarithmieren'), uebung('dmenge', 'Definitionsmenge'), uebung('log-summe', 'Zusammenfassen und prüfen')],
             auf4, f'<a href="{TS}#theorie">Themenseite 2.2b, Logarithmische Gleichungen</a> mit der <a href="{TS}#anim-scheinloesung">Animation zur Scheinlösung</a>')

# ------------------------------------------------------------------ Kapitel 5
fest5 = (r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Den Weg wählen</div>
          <div class="tabhuelle"><table class="wege">
            <tr><th>So sieht die Gleichung aus</th><th>Weg</th></tr>
            <tr><td>je eine Potenz links und rechts, gleiche Basis möglich: \(27^x = 9^{x+1}\)</td><td>gleiche Basis herstellen, Exponenten vergleichen</td></tr>
            <tr><td>eine Potenz gleich einer Zahl, die keine Potenz der Basis ist: \(5^x = 12\)</td><td>Potenz allein stellen, logarithmieren</td></tr>
            <tr><td>zwei Potenzen mit verschiedenen Basen: \(2^{x+1} = 3^x\)</td><td>beide Seiten logarithmieren</td></tr>
            <tr><td>dieselbe Potenz mehrmals, verschoben: \(2^{x+3} + 2^x = 45\)</td><td>ausklammern</td></tr>
            <tr><td>eine Potenz und ihr Quadrat: \(4^x - 6 \cdot 2^x + 8 = 0\)</td><td>substituieren, \(u \gt 0\) beachten</td></tr>
            <tr><td>Unbekannte im Argument eines Logarithmus</td><td>Definitionsmenge, zusammenfassen, entlogarithmieren, Kandidaten prüfen</td></tr>
          </table></div>
          <p>Immer zuerst: Ist die Potenz gleich einer Zahl \(\leq 0\)? Dann ist \(\mathbb{L} = \{\,\}\).</p>
          <p><b>Sachaufgaben.</b> Wächst ein Kapital von \(4000\) CHF jedes Jahr um \(2.5\,\%\), sind es nach \(n\) Jahren \(4000 \cdot 1.025^n\) CHF. Wann sind es erstmals mehr als \(5000\) CHF?</p>
          <p>\[ \begin{aligned} 4000 \cdot 1.025^n &= 5000 \\ 1.025^n &= 1.25 \\ n &= \frac{\lg(1.25)}{\lg(1.025)} \approx 9.04 \end{aligned} \]</p>
          <p>Der Zins wird nur am Jahresende gutgeschrieben: \(n\) ist eine natürliche Zahl. Nach \(9\) Jahren sind es \(4995.45\) CHF, nach \(10\) Jahren \(5120.34\) CHF. Antwort: nach \(10\) Jahren.</p>
          <p class="komm">Die Lösung der Gleichung ist noch nicht die Antwort. Lies im Text, welche Zahlen in Frage kommen: nur ganze Jahre oder jede Zeit \(t \geq 0\).</p>
          <p><b>Vertiefung: wenn kein Weg passt.</b> In \(2^x = x + 3\) steht \(x\) im Exponenten und daneben. Mit den Verfahren dieses Leitprogramms lässt sich das nicht nach \(x\) auflösen. Eine Wertetabelle hilft: Alles auf eine Seite bringen, \(f(x) = 2^x - x - 3\), und suchen, wo \(f\) das Vorzeichen wechselt.</p>
          <div class="tabhuelle"><table class="werte">
            <tr><th>\(x\)</th><td>2</td><td>3</td><td>2.4</td><td>2.5</td><td>2.44</td><td>2.45</td></tr>
            <tr><th>\(f(x)\)</th><td>−1</td><td>2</td><td>−0.122</td><td>0.157</td><td>−0.014</td><td>0.014</td></tr>
          </table></div>
          <p>Zwischen \(2\) und \(3\) wechselt das Vorzeichen, dann zwischen \(2.4\) und \(2.5\), dann zwischen \(2.44\) und \(2.45\): Eine Lösung ist \(x \approx 2.4\). Eine zweite liegt zwischen \(-3\) und \(-2\), denn \(f(-3) = 0.125\) und \(f(-2) = -0.75\).</p>
          <p class="komm">Dass es genau diese zwei sind, sagt die Tabelle nicht. Das zeigt das Bild: Die Kurve \(y = 2^x\) und die Gerade \(y = x + 3\) schneiden sich zweimal. Mehr dazu auf der Themenseite 2.2b: <a href="TSLINK#darstellungen">Wie viele Lösungen? Der Blick auf die Graphen</a>.</p>
          <p class="komm">Wie der Taschenrechner eine Wertetabelle füllt, zeigt der Clip unten. Eine Tabelle findet nur, was sie trifft: Ohne Vorzeichenwechsel in der Tabelle kann zwischen zwei Zeilen trotzdem eine Lösung liegen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Sofort logarithmieren, obwohl eine Summe dasteht: zuerst ausklammern oder substituieren.</p>
          <p>Zum Rechner greifen, wo die Exponenten vergleichbar sind: \(27^x = 9^{x+1}\) gibt exakt \(x = 2\).</p>
          <p>In der Sachaufgabe die Lösung der Gleichung als Antwort nehmen: \(n \approx 9.04\) heisst bei jährlicher Verzinsung «nach \(10\) Jahren», nicht «nach \(9\)».</p>
          <p>Abrunden, wo die Schwelle noch nicht erreicht ist: Nach \(9\) Jahren fehlen noch \(4.55\) CHF.</p>
        </div>
      </div>
      <p class="phase"><span>▶</span> Zur Vertiefung</p>
      ''' + clipkarte('g3-1-ti30x-wertetabelle', 'Funktionen: die Wertetabelle vom Rechner füllen lassen')).replace('TSLINK', TS)
auf5 = test('t5', 'Aufgaben · Kapitel 5', 13, [
    ('5a', 4, r'Nenne den Weg und löse: (1) \(49^x = 7^{x+3}\) (2) \(2^x = 0.3\) (3) \(\log_5(x - 4) = 1\) (4) \(4^x - 9 \cdot 2^x + 8 = 0\)',
     r'<p>(1) Exponenten vergleichen: \(7^{2x} = 7^{x+3}\), \(\mathbb{L} = \{3\}\).</p><p>(2) Logarithmieren: \(x = \log_2(0.3) \approx -1.737\). Die Lösung ist negativ, weil \(0.3 \lt 1\) ist.</p><p>(3) Entlogarithmieren: \(\mathbb{D}:\ x \gt 4\); \(x - 4 = 5^1\), \(\mathbb{L} = \{9\}\).</p><p>(4) Substituieren, \(u = 2^x\): \(u^2 - 9u + 8 = 0\), \(u = 1\) oder \(u = 8\); \(\mathbb{L} = \{0;\ 3\}\).</p>', ''),
    ('5b', 3, r'Von einem Medikament sind \(200\) mg im Blut. Der Körper baut stetig ab: Nach \(t\) Stunden sind noch \(200 \cdot 0.85^t\) mg vorhanden. Nach welcher Zeit sind es noch \(50\) mg? Runde auf eine Dezimale.',
     r'<p>\(200 \cdot 0.85^t = 50\), also \(0.85^t = 0.25\) und \(t = \dfrac{\lg(0.25)}{\lg(0.85)} \approx 8.53\).</p><p>Der Abbau läuft stetig, jede Zeit \(t \geq 0\) kommt in Frage: nach rund \(8.5\) Stunden.</p>', ''),
    ('5c', 2, r'Ein Kapital von \(2500\) CHF wird zu \(1.5\,\%\) Jahreszins angelegt; der Zins wird am Jahresende gutgeschrieben und mitverzinst. Nach wie vielen Jahren sind es erstmals mehr als \(3000\) CHF?',
     r'<p>\(2500 \cdot 1.015^n = 3000\), also \(1.015^n = 1.2\) und \(n = \dfrac{\lg(1.2)}{\lg(1.015)} \approx 12.25\).</p><p>Gutgeschrieben wird nur am Jahresende: nach \(13\) Jahren. Kontrolle: nach \(12\) Jahren \(2989.05\) CHF, nach \(13\) Jahren \(3033.88\) CHF.</p>', ''),
    ('5d', 2, r'In einem Heft steht: «\(2^x + 2^{x+1} = 24\), also \(x + (x + 1) = \log_2(24)\).» Benenne den Fehler und löse richtig.',
     r'<p>Die Exponenten wurden addiert. Das gilt für ein Produkt von Potenzen, nicht für eine Summe; und für den Logarithmus einer Summe gibt es kein Gesetz.</p><p>Richtig: \(2^x \cdot (1 + 2) = 24\), also \(2^x = 8\) und \(\mathbb{L} = \{3\}\). Probe: \(8 + 16 = 24\) ✓.</p>', ''),
    ('5e', 2, r'Vertiefung: \(3^x = x + 4\) hat eine Lösung zwischen \(1\) und \(2\). Bestimme sie mit einer Wertetabelle auf zwei Dezimalen.',
     r'<p>\(f(x) = 3^x - x - 4\): \(f(1) = -2\), \(f(2) = 3\). Feiner: \(f(1.5) \approx -0.304\), \(f(1.6) \approx 0.200\). Noch feiner: \(f(1.56) \approx -0.010\), \(f(1.57) \approx 0.042\).</p><p>Das Vorzeichen wechselt zwischen \(1.56\) und \(1.57\). Zum Runden noch die Mitte: \(f(1.565) \approx 0.016\) ist positiv, die Lösung liegt also zwischen \(1.56\) und \(1.565\): \(x \approx 1.56\).</p>', ''),
])
k5 = kapitel(5, 'weg', 'Den Weg wählen und anwenden', 45,
             r'Du erkennst an der Form einer Gleichung, welches Verfahren passt. Du löst Sachaufgaben, die auf eine Exponentialgleichung führen, und gibst die Antwort in der Zahlenmenge, die zum Sachverhalt gehört.',
             (P + 'weg', 'Den Weg wählen und anwenden'),
             umformer(5, 'Umformer: Verfahren wählen und Gleichung lösen'),
             (P + 'kontrolle-weg', 'Kontrollfragen: den Weg wählen'),
             fest5, '<p class="eingabehilfe">Die zweite Übung braucht den Taschenrechner.</p>', [uebung('weg', 'Welches Verfahren?'), uebung('sach', 'Wann ist es so weit?')],
             auf5, f'<a href="{TS}#zusammenfassung">Themenseite 2.2b, Zusammenfassung</a>, <a href="{TS}#aufgaben">Aufgaben</a> und <a href="{TS}#darstellungen">Wie viele Lösungen? Der Blick auf die Graphen</a>')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/exp-log-gleichungen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 2.2 · Kapitel 1–5</span><span class="zeit">≈ 40 min · 26 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier. Teile A bis D ohne Taschenrechner, Teil E mit Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>23 – 26 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>17 – 22 P</td><td>Den schwächsten Teil nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2, G9 → 2; G3, G4 → 3; G5, G6 → 4; G7 → 1 und 4; G8, G10 → 5.</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s2-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/gleichungen.html">Lernpfad 2.2 Gleichungstypen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Exponential- und Logarithmusgleichungen, Version 1.0 (25.12.2026). Gebaut aus
     scripts/lp/exp-log-gleichungen/seite.py — Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md;
     Gerüst und Bereichsfarbe Violett wie im Leitprogramm Struktur-Blick auf Terme (SP 1.1), Umformer und Übungsrahmen
     wie im Leitprogramm Quadratische Gleichungen.

     RLP-BM 2030, Schwerpunktfach, Lerngebiet 2 «Gleichungen», Teilgebiet 2.2 «Gleichungstypen». Die Themenseite
     schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html behandelt die vierte der sechs Kompetenzen des
     Teilgebiets; wörtlich (RLP, Math-SP.pdf, und RLP-Box der Themenseite):
       K1  «elementare Exponential- und Logarithmusgleichungen lösen (auch ohne Hilfsmittel)»
     «Auch ohne Hilfsmittel»: Kapitel 1, 3 und 4, die exakten Lösungen in Kapitel 2 und die Teile A–D des Gesamttests
     kommen ohne Taschenrechner aus. Der Rechner wird nur für Näherungswerte von Logarithmen gebraucht (Kapitel 2 und 5,
     Teil E des Gesamttests) — der RLP sagt «auch», nicht «nur» ohne Hilfsmittel.

     Kompetenzmatrix (Teil von K1 | Kapitel | Kapitelaufgaben | Gesamttest):
       Exponentialgleichung, gleiche Basis; keine Lösung für b ≤ 0   | 1 | 1a–1f | G1, G7
       Exponentialgleichung, logarithmieren; exakt und genähert      | 2 | 2a–2e | G2, G9
       Exponentialgleichung mit Summen: ausklammern, substituieren   | 3 | 3a–3e | G3, G4
       Logarithmusgleichung: D, entlogarithmieren, Scheinlösung      | 4 | 4a–4g | G5, G6, G7
       Verfahren wählen; Sachaufgabe mit Grundmenge                  | 5 | 5a–5e | G8, G10

     Abgrenzung — vorausgesetzt und nur mit einem Satz und Verweis aufgerufen (Vortest, Festhalten):
       SP 1.2 (Leitprogramm potenzen-wurzeln): Potenzgesetze, negative und rationale Exponenten.
       SP 1.3 (Leitprogramm logarithmen): a^x = b ⇔ x = log_a(b), Logarithmengesetze, Basiswechsel, Einschachteln, lg und ln.
       GF 2.1 (Leitprogramm gleichungen-grundlagen): Probe, Äquivalenzumformung, Definitionsmenge, Scheinlösung als Begriff.
       GF 2.2 (Leitprogramm quadratische-gleichungen): quadratische Gleichungen lösen.
     Nicht hier: Exponential- und Logarithmusfunktionen, Wachstum und Zerfall als Funktion modellieren (SP 3.4,
     Leitprogramm exp-log-funktionen) — die Sachaufgaben geben das Modell vor oder nennen den Jahresfaktor, gelöst wird
     nur die Gleichung; Potenz-, Wurzel- und Bruchgleichungen (SP 2.2a); Betrag, Polynome, Ungleichungen (SP 2.2c).
     Feste Aufgaben jener Leitprogramme (3 · 3^t = 243, 100 · 0.5^{t/3} = 12.5, 2^t = 512, 1.04^n = 2) und die Beispiele
     der Themenseite (5^{2x−3} = 625, 6^x = 50, 2^{x+3} − 2^x = 63, 4^x + 32 = 12 · 2^x, log₃(5x − 1) = 2 + log₃(x − 1),
     log₂(x − 3) + log₂(x + 4) = 3, 2 log₃(x²) − 1 = 7 …) kommen hier nicht vor.

     Planung (Kapitel | Lernziel | Clips | Tüfteln | Beispiel (Quelle) | Häufiger Fehler | min):
       0 | Vorwissen prüfen | s1-3-logarithmus-begriff (Themenseite SP 1.3) | — | — | — | 10
       1 | gleiche Basis herstellen, Exponenten vergleichen; b ≤ 0 | s2-2b-lp-vergleichen, -kontrolle-vergleichen | Umformer, 6 Aufgaben | 4^x = 8 (eigenes: «8 : 4» gibt 2 statt 1.5; Themenseite Beispiel 1 nimmt 5^{2x−3} = 625) | Basis als Faktor; Vergleich bei verschiedenen Basen | 40
       2 | logarithmieren, exakt/genähert, zwei Basen | s2-2b-lp-logarithmieren, -kontrolle-logarithmieren | Umformer, 6 Aufgaben | 3^x = 20, 5 · 2^x = 60, 2^{x+1} = 3^x (eigene; Themenseite Beispiel 2: 6^x = 50) | 5 · 2^x = 10^x; Klammer um den Exponenten | 50
       3 | ausklammern, substituieren u = a^x, u > 0, Rücksubstitution | s2-2b-lp-substituieren, -kontrolle-substituieren | Umformer, 6 Aufgaben (die 6. Vertiefung) | 2^{x+3} + 2^x = 45, 4^x − 2 · 2^x − 8 = 0 (eigene; Themenseite Beispiele 3 und 4) | u < 0 weiterrechnen; Rücksubstitution vergessen | 50
       4 | D, zusammenfassen, entlogarithmieren, Scheinlösung | s2-2b-lp-logarithmusgleichungen, -kontrolle-… | Umformer, 6 Aufgaben | log₂(x) + log₂(x − 6) = 4 (eigenes; Themenseite Beispiel 6) | D vergessen; Summe statt Produkt | 50
       5 | Verfahren wählen; Sachaufgabe, Grundmenge | s2-2b-lp-weg, -kontrolle-weg; g3-1-ti30x-wertetabelle (Vertiefung) | Umformer, 6 Aufgaben (Verfahren wählen) | 4000 · 1.025^n = 5000 (eigenes: n ≈ 9.04, Antwort 10 Jahre) | Lösung der Gleichung als Antwort | 45
       Gesamttest | 40
     Zeiten (nach der Prüfung vom 26.12.2026 ehrlicher angesetzt): 10 + 40 + 50 + 50 + 50 + 45 + 40 = 285 min
     (≈ 6½ Lektionen à 45 min). Clips: 10 eigene + 2 bestehende.
     Punkte: Vortest 10, Kapitel 14 · 12 · 13 · 16 · 13, Gesamttest 26 (A 5, B 5, C 5, D 5, E 6).

     Kern: Kapitel 1–5 ohne die Vertiefungen. Vertiefung (nicht im Gesamttest): a^x und a^{−x} in einer Gleichung
     (Umformer Kapitel 3, Aufgabe 6); verlorene Lösung bei lg(x²) (Umformer Kapitel 4, Aufgabe 6; 4f); Gleichungen, die
     sich nicht auflösen lassen, mit der Wertetabelle einschachteln (Festhalten Kapitel 5, 5e).
     Bewusst weggelassen: ln und e als eigenes Thema (Themenseite Beispiel 5; das Leitprogramm logarithmen führt ln nur
     als Hilfsbasis ein, die e-Funktion gehört zu SP 3.4) — hier wird durchgehend mit lg und log_a gerechnet;
     grafisches Lösen als Schnittpunkt (Themenseite «Wie viele Lösungen?», gehört zu SP 3.1/3.4) — Näherungen gibt es
     nur über die Wertetabelle. Am Bild wird nur die ANZAHL der Lösungen gezählt (Aufgaben 1f und 4g), nie ein Wert
     abgelesen; Erdbebenstärke (Themenseite A7); Gleichungen mit Parameter.

     Konventionen: log_a(b) und lg(b) mit Klammer wie im Leitprogramm Logarithmen; Lösungsmenge 𝕃 mit Strichpunkt, leere
     Menge { }, Definitionsmenge 𝔻 wie im Leitprogramm Gleichungen: Grundlagen; Näherungen auf drei Dezimalen mit ≈.
     Bewusst anders als auf der Themenseite:
       · Die Themenseite schreibt L = {…} und D ohne Doppelstrich und lg x ohne Klammer; hier 𝕃, 𝔻, lg(x).
       · Substitutionsvariable u wie auf der Themenseite (der Auftrag nannte z).
       · Die Themenseite sagt pauschal «Entlogarithmieren ist keine Äquivalenzumformung». Hier genauer (Festhalten
         Kapitel 4, Entscheid nach der Prüfung vom 26.12.2026): log_a(T) = c ⇔ T = a^c ist äquivalent (T > 0 folgt von
         selbst). Kandidaten ausserhalb von 𝔻 entstehen beim Zusammenfassen (Produktregel) und beim Gleichsetzen der
         Argumente aus log_a(T₁) = log_a(T₂); darum immer zuerst 𝔻 der gegebenen Gleichung, am Schluss jeden Kandidaten
         vergleichen. Die Themenseite ist nicht geändert; die Abweichung ist dem Auftraggeber gemeldet.
     Farben: Gleichung blau, Umformung und Substitution orange, Lösung grün, Fehler und Scheinlösung rot.

     Muster je Kapitel: ① Einführungsclip → ② Umformer mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten
     → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/exp-log-gleichungen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Exponential- und Logarithmus&shy;gleichungen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — zusammen rund 285 Minuten.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 2.2</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Exponenten vergleichen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Logarithmieren</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Ausklammern, substituieren</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Logarithmusgleichungen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Den Weg wählen</span></a></li>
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
          <li><b>② Tüfteln:</b> Im Umformer wählst du jeden Schritt selbst, füllst Lücken und gibst am Schluss die Lösungsmenge ein. Ein falscher Schritt bekommt eine Rückmeldung; mit «Schritt zurück» nimmst du einen Schritt zurück.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.2 (Gleichungstypen) — die Kompetenz zu Exponential- und Logarithmusgleichungen:</p>
        <ul>
          <li><b>K1</b> elementare Exponential- und Logarithmusgleichungen lösen (auch ohne Hilfsmittel) — Exponentialgleichungen: Kapitel 1 bis 3; Logarithmusgleichungen: Kapitel 4; Verfahren wählen und anwenden: Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">«Auch ohne Hilfsmittel»: Die Kapitel 1, 3 und 4 kommen ohne Taschenrechner aus. Du brauchst ihn nur für Näherungswerte von Logarithmen (Kapitel 2 und 5).</p>
        <p class="rlp-quelle">Vorausgesetzt (siehe Vortest): Potenzgesetze, Logarithmen samt Gesetzen und Basiswechsel, Probe, quadratische Gleichungen. Nicht hier: Exponential- und Logarithmusfunktionen (Teilgebiet 3.4), Potenz-, Wurzel- und Bruchgleichungen sowie Betragsgleichungen und Ungleichungen (eigene Leitprogramme zu 2.2).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Exponential- und Logarithmusgleichungen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (26.12.2026, nach der Prüfung N7): Vorwissen 10 · K1 40 · K2 50 · K3 50 · K4 50 · K5 45 · Gesamttest 40 = 285 min
assert 10 + 40 + 50 + 50 + 50 + 45 + 40 == 285
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Am Handy setzt die Seite lange Formeln als eigenen Block; ein Punkt oder Strichpunkt dahinter stünde dann allein auf
# der nächsten Zeile. Darum wandert er bei langen Formeln in die Formel hinein.
# Seit der Prüfung vom 26.12.2026 (N8) für jede Formel, nicht erst ab 38 Zeichen: Auch nach einer kurzen Formel am
# Zeilenende blieb der Punkt allein. Ein ✓ nach einer langen Formel wandert als \checkmark mit hinein, und ein
# öffnendes « bleibt an seiner (kurzen) Formel.
body = re.sub(r'\\\(((?:(?!\\\)).){38,}?)\\\) ✓([.;]?)(?=[\s<])', lambda m: '\\(' + m.group(1) + '\\ \\checkmark' + m.group(2) + '\\)', body)
body = re.sub(r'\\\(((?:(?!\\\)).)+?)\\\)([.;])(?=[\s<»])', lambda m: '\\(' + m.group(1) + m.group(2) + '\\)', body)
body = re.sub(r'«(\\\((?:(?!\\\)).){1,34}?\\\))', lambda m: '<span class="nb">«' + m.group(1) + '</span>', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
