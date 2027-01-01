"""Baut leitprogramme/betrag-polynom-ungleichungen.html aus einer Kapitelbeschreibung (25.12.2026).

  python3 scripts/lp/betrag-polynom-ungleichungen/seite.py

Leitprogramm zur Themenseite SP 2.2c (schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html). Liest Kopf (inkl. <style>)
und Grundskript aus der bestehenden Seite, ersetzt Inhalt und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/terme-strukturen.html (Schwerpunktfach, violett), mit eigenem
Titel und eigenen localStorage-Schlüsseln (lp-betrag-polynom-ungleichungen-thema, …-stand).
Wiederholbar: zweimal laufen lassen ergibt dieselbe Datei. Danach Pre-Flight und (nach dem Eintragen) build-seo.py.
Siehe README.md.
"""
import json
import os
import re

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegt seite.js
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
ZIEL = R + 'leitprogramme/betrag-polynom-ungleichungen.html'
NAME = 'Betragsgleichungen, Polynomgleichungen, Ungleichungen'
SCHL = 'lp-betrag-polynom-ungleichungen-'
MARKE_CSS = '\n/* ════════ Betrag, Polynom, Ungleichungen'
MARKE_JS = '<script>\n/* Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen —'

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/terme-strukturen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = (alt[:a] + '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
           '<!-- SEO:ENDE -->' + alt[b:])
    alt = re.sub(r'<title>.*?</title>', '<title>Leitprogramm ' + NAME + '</title>', alt, count=1)
    alt = alt.replace('lp-terme-strukturen-', SCHL)

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Terme und Strukturen', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
kopf = kopf.rstrip('\n') + '\n'
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Struktur-Blick'), alt.find(MARKE_JS)) if k > 0)
basis = alt[i:j]
assert SCHL + 'thema' in basis and SCHL + 'stand' in basis, 'localStorage-Schlüssel fehlen'
# Footer erzeugt scripts/build-seo.py: der Block zwischen den FUSS-Marken bleibt, wie er ist (beim ersten Lauf leer).
fuss = alt[alt.index('<!-- FUSS:ANFANG'):]
if not os.path.exists(ZIEL):
    fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->',
                  lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
                  fuss, count=1, flags=re.S)

CSS = '''
/* ════════ Betrag, Polynom, Ungleichungen (25.12.2026) — Kapitelmuster mit Umformer ════════
   Grundgerüst (Leiste, Übungen, Minigrafen, Festhalten, PDF-Weg, Umformer) aus dem Leitprogramm «Quadratische
   Gleichungen», Kopf und Farben des Schwerpunktfachs aus «Struktur-Blick auf Terme».
   Farben: Gleichung/Ungleichung blau, Umformung und Fallbedingung orange, Lösungen grün, Fehler rot. */
.sim-gross{max-width:640px;margin:10px auto 6px}
.sim-gross > svg{max-width:520px}
.leiste{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 10px;padding:9px 12px;border-radius:9px;
  background:var(--orange-hell);border:1px solid var(--orange-rand);font-family:var(--sans);font-size:.92rem}
.leiste .ls-nr{font-family:var(--mono);font-size:.78rem;color:var(--orange);font-weight:700}
.leiste .ls-text{flex:1 1 260px;min-width:0}
.leiste .ls-aufl{display:block;margin-top:3px;color:var(--tinte-2)}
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
.sim .pfeil{fill:var(--tinte-2)} svg.mini .pfeil{fill:var(--tinte-2)}
.achsname{fill:var(--tinte);font-family:var(--serif);font-style:italic;font-size:12px;stroke:var(--karte);stroke-width:4px;paint-order:stroke}
svg.mini .achsname{font-size:10px;stroke-width:3px}
text.p-text{stroke:var(--karte);stroke-width:4px;paint-order:stroke}
.festhalten{display:grid;grid-template-columns:minmax(0,1fr);gap:0 26px}
@media(min-width:1180px){.festhalten{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
.merk ul,.merk ol{margin:0 0 10px;padding-left:1.25em}
.merk li{margin:2px 0}
.merk table{border-collapse:collapse;margin:4px 0 10px;font-size:.95em}
.merk table mjx-container,.vz-tabelle mjx-container{max-width:none;overflow:visible}
.merk table mjx-container > svg,.vz-tabelle mjx-container > svg{max-width:none}
.erw{font-family:var(--sans);font-size:.86rem;color:var(--tinte-2);border-left:3px solid var(--lila);padding:2px 0 2px 10px;margin:6px 0 10px}
.erw-marke{font-family:var(--sans);font-size:.72rem;font-weight:600;color:var(--lila);border:1px solid var(--lila);border-radius:999px;padding:0 7px;margin-right:6px;white-space:nowrap}
.tab-roll{overflow-x:auto;max-width:100%}
.merk td.fix{white-space:nowrap}
.kette mjx-container{margin:2px 0}
.merk td,.merk th{border-bottom:1px solid var(--linie);padding:4px 12px 4px 0;text-align:left;vertical-align:top}
.pdf-weg{margin:14px 0 4px;display:flex;flex-direction:column;gap:10px;font-family:var(--sans);font-size:.92rem}
.pdf-schritt{display:flex;gap:12px;align-items:flex-start}
.pdf-schritt .nr{flex:none;width:1.8em;height:1.8em;border-radius:50%;display:grid;place-items:center;background:var(--karte);border:1px solid var(--linie);font-weight:700}
.pdf-knopf{display:inline-block;margin-top:6px;padding:6px 14px;border-radius:999px;background:var(--lila-hell);border:1px solid var(--lila-rand);color:var(--tinte);text-decoration:none;font-weight:600}
.ue-eingabe select,.vz-wahl select{font-family:var(--sans);font-size:.88rem;padding:4px 6px;margin:0 3px;border:1.5px solid var(--linie);border-radius:6px;background:var(--papier);color:var(--tinte);max-width:100%}
.ue-eingabe select:focus{outline:none;border-color:var(--orange-rand)}
.ue-eingabe input.menge{width:9em}
.ue-aufgabe{line-height:1.9}
.sim-formel{line-height:1.7}
/* Regler des Testwerts: feste Breite für die Zahl, sonst wandert die Bahn mit jeder Ziffer unter dem Finger weg */
#sim4 .sl-grp{display:flex;align-items:center;gap:10px;flex:1;min-width:0;flex-wrap:wrap}
#sim4 .sl-grp input[type=range]{flex:1 1 200px;min-width:0}
#sim4 .sl-val{flex:0 0 2.8em;text-align:right}
.sim-formel .tx-blau{color:var(--blau)} .sim-formel .tx-orange{color:var(--orange)} .sim-formel .tx-gruen{color:var(--gruen)} .sim-formel .tx-rot{color:var(--rot)}
.p-loes{fill:var(--gruen)}
svg.mini .kurve.k1{stroke:var(--orange)} svg.mini .kurve.k2{stroke:var(--gruen)}
.nb{white-space:nowrap}
/* Umformer: Verlauf wie im Heft — Gleichung links, Umformung rechts daneben. */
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
.uf-probe{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:4px 2px}
/* Kapitel 4: Testwert am Zahlenstrahl */
.zs-achse{stroke:var(--tinte-2);stroke-width:1.4}
.zs-strich{stroke:var(--tinte-2);stroke-width:1}
.zs-zahl{font-family:var(--sans);font-size:12px;fill:var(--tinte-2)}
.zs-wahr{fill:var(--gruen)} .zs-falsch{fill:var(--rot)}
.zs-zeiger{fill:none;stroke:var(--blau);stroke-width:2.2}
.zs-zeiger-t{font-family:var(--sans);font-size:12px;font-weight:700;fill:var(--blau)}
.zs-legende{font-family:var(--sans);font-size:12px;fill:var(--tinte-2)}
.zs-menge{stroke:var(--gruen);stroke-width:5;stroke-linecap:butt}
.zs-klammer{fill:none;stroke:var(--gruen);stroke-width:2.4}
.zs-loch{fill:var(--karte);stroke:var(--rot);stroke-width:2}
.zs-vz{font-family:var(--sans);font-size:15px;font-weight:700;fill:var(--tinte)}
/* Kapitel 5: Vorzeichentabelle zum Ausfüllen */
.vzt{max-width:720px;margin:10px auto 6px}
.vz-ungl{font-size:1.08rem;color:var(--blau);margin:4px 2px 8px;overflow-x:auto}
.vz-tabelle{overflow-x:auto}
.vz-tabelle table{border-collapse:collapse;font-family:var(--sans);font-size:.88rem;margin:6px 0}
.vz-tabelle th,.vz-tabelle td{border:1px solid var(--linie);padding:5px 9px;text-align:center;white-space:nowrap}
.vz-tabelle th{background:var(--papier-2);font-weight:600}
.vz-tabelle td.vz-faktor{text-align:left;color:var(--blau)}
.vz-tabelle tr.vz-prod td{border-top:2.5px solid var(--tinte-2)}
.vz-zelle{font-family:var(--mono);font-size:1.05rem;font-weight:700;width:2.4em;height:2.1em;cursor:pointer;border-radius:7px;
  border:1.5px solid var(--orange-rand);background:var(--orange-hell);color:var(--tinte)}
.vz-zelle.falsch{border-color:var(--rot);background:var(--rot-hell)}
.vz-zelle.gut{border-color:var(--gruen-rand);background:var(--gruen-hell)}
.vz-zelle:disabled{cursor:default;opacity:1}
.vz-wahl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px}
.vz-frage{font-family:var(--sans);font-size:.88rem;color:var(--tinte-2);margin:10px 2px 6px;flex-basis:100%}
.vzt > svg{max-width:520px;margin-top:8px}
svg.strahl{width:300px;max-width:100%;height:auto;background:var(--karte);border:1px solid var(--linie);border-radius:6px}
'''


def dauer(name):
    """Clipzeit aus dem Drehbuch (Summe der gemessenen Szenen, ohne Nachlauf — so rechnet
    die Bibliothek), abgerundet auf Sekunden (HOWTO-leitprogramme §7)."""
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


PUNKTE = {}


def test(tid, titel, punkte, aufgaben, zwei=False):
    lis = []
    for nr, p, frage, loes, extra in aufgaben:
        lis.append(f'''          <li>
            <div class="frage"><span class="nr">{nr}</span><span class="pkt">({p} P)</span><span class="txt">{frage}</span></div>{extra}
            <details class="loes"><summary>Lösung</summary><div class="inhaltbox">{loes}</div></details>
          </li>''')
    assert sum(a[1] for a in aufgaben) == punkte, (tid, punkte, sum(a[1] for a in aufgaben))
    PUNKTE[tid] = punkte
    return f'''<div class="test" data-test="{tid}">
        <div class="test-kopf">
          <h3>{titel} <span class="summe">· {punkte} P</span></h3>
          <span class="werkz"><button type="button" class="alle-loesungen">alle Lösungen</button><label title="Aufgaben auf Papier gelöst und mit den Lösungen verglichen — ob alles sitzt, zeigt der Gesamttest."><input type="checkbox" class="erledigt" aria-label="Aufgaben dieses Kapitels bearbeitet"> bearbeitet</label></span>
        </div>
        <ol class="aufg{' zwei' if zwei else ''}">
{chr(10).join(lis)}
        </ol>
      </div>'''


MINUTEN = {}


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp, erw=''):
    MINUTEN[n] = zeit
    erw = f'\n      <p class="erw"><b>Erweiterung über die Themenseite hinaus:</b> {erw}</p>' if erw else ''
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 2.2 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
      <h2 id="{kid}">{titel}</h2>
      <p class="ziel">{ziel}</p>{erw}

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


TB = '../schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html'
L = r'\mathbb{L}'
INF = r'{+\infty}'
MINF = r'{-\infty}'


def mini(k, fenster, xm, ym, punkte=None, titel=None, gross=True, sy=None):
    a = f' data-punkte="{punkte}"' if punkte else ''
    t = f' data-titel="{titel}"' if titel else ''
    s = f' data-sy="{sy}"' if sy else ''
    return f'<svg class="mini{" gross" if gross else ""}"{s} data-k="{k}" data-fenster="{fenster}" data-xm="{xm}" data-ym="{ym}"{a}{t}></svg>'


def strahl(von, bis, zahlen, links, rechts, label):
    """Zahlenstrahl mit einem markierten Intervall; links/rechts: 'zu' oder 'offen' (Klammer wie in der Schreibweise)."""
    return (f'<svg class="strahl" data-von="{von}" data-bis="{bis}" data-zahlen="{zahlen}" data-links="{links}" '
            f'data-rechts="{rechts}" role="img" aria-label="{label}"></svg>')


# ------------------------------------------------------------------ Kapitel 1
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Betrag und Betragsgleichung</div>
          <p>Der <b>Betrag</b> einer reellen Zahl ist ihr Abstand zum Nullpunkt: \(|x| = x\) für \(x \geq 0\) und \(|x| = -x\) für \(x \lt 0\). Es gilt stets \(|x| \geq 0\). \(|x - m|\) ist der Abstand von \(x\) zur Zahl \(m\).</p>
          <p><b>Lösen von \(|T(x)| = c\)</b> mit einer Zahl \(c\):</p>
          <div class="tab-roll"><table>
            <tr><td class="fix">\(c \gt 0\)</td><td>zwei Fälle: \(T(x) = c\) oder \(T(x) = -c\)</td></tr>
            <tr><td class="fix">\(c = 0\)</td><td>eine Bedingung: \(T(x) = 0\)</td></tr>
            <tr><td class="fix">\(c \lt 0\)</td><td>keine Lösung, \(''' + L + r''' = \{\,\}\) — ein Betrag ist nie negativ</td></tr>
          </table></div>
          <p><b>Zuerst den Betrag allein stellen</b>, dann die Fälle: <span class="kette">\(3\,|x - 2| - 4 = 11\) \(\Rightarrow\) \(|x - 2| = 5\) \(\Rightarrow\) \(x - 2 = 5\) oder \(x - 2 = -5\)</span>, also \(''' + L + r''' = \{-3;\ 7\}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nur einen Fall rechnen: Wer bei \(|x - 1| = 4\) nur \(x - 1 = 4\) löst, verliert \(x = -3\).</p>
          <p>Die rechte Seite nicht ansehen: Ist sie negativ, ist die Lösungsmenge leer — auch wenn sich «Lösungen» ausrechnen lassen.</p>
          <p>Die Fälle bilden, bevor der Betrag allein steht: Das \(\pm\) gehört zum Betrag, nicht zur ganzen linken Seite.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, r'Löse (a) \(|x - 6| = 2\) (b) \(|3x + 3| = 12\) (c) \(|x| + 5 = 2\).',
     r'<p>(a) \(x - 6 = 2\) oder \(x - 6 = -2\): \(' + L + r' = \{4;\ 8\}\). (b) \(3x + 3 = 12\) oder \(3x + 3 = -12\): \(x = 3\) oder \(x = -5\), \(' + L + r' = \{-5;\ 3\}\). (c) \(|x| = -3\): Ein Betrag ist nie negativ, \(' + L + r' = \{\,\}\).</p>', ''),
    ('1b', 3, r'Löse \(5 - 2\,|x + 1| = -3\) und mach die Probe.',
     r'<p>\(-2\,|x + 1| = -8\), also \(|x + 1| = 4\). \(x + 1 = 4\) oder \(x + 1 = -4\): \(' + L + r' = \{-5;\ 3\}\). Probe: \(5 - 2 \cdot |4| = -3\) ✓; \(5 - 2 \cdot |-4| = -3\) ✓.</p><p class="komm">Erst den Betrag allein stellen. Das Teilen durch \(-2\) ändert bei einer Gleichung nichts am Gleichheitszeichen.</p>', ''),
    ('1c', 2, r'Warum hat \(|T(x)| = -1\) keine Lösung — ganz gleich, welcher Term \(T(x)\) im Betrag steht?',
     r'<p>Die linke Seite ist ein Betrag, also ein Abstand, und damit für jedes \(x\) grösser oder gleich null. Rechts steht eine negative Zahl. Kein \(x\) kann beide Seiten gleich machen: \(' + L + r' = \{\,\}\).</p>', ''),
    ('1d', 2, r'Abgebildet sind \(y = |2x - 2|\) und \(y = 4\). Lies die Lösungen von \(|2x - 2| = 4\) ab und bestätige sie mit den zwei Fällen.',
     r'<p>Die Waagrechte trifft das V bei \(x = -1\) und \(x = 3\). Rechnung: \(2x - 2 = 4 \Rightarrow x = 3\); \(2x - 2 = -4 \Rightarrow x = -1\). \(' + L + r' = \{-1;\ 3\}\).</p>',
     '\n            <div class="mini-reihe">' + mini('b,2,-2;g,0,4', '-3,5,-1,7', '-1,1,2,3', '2,4,6') + '</div>'),
    ('1e', 2, r'Welche Zahlen haben auf der Zahlengeraden von \(-2\) den Abstand \(3.5\)? Schreib die Frage als Betragsgleichung und löse sie.',
     r'<p>\(|x - (-2)| = |x + 2| = 3.5\): \(x + 2 = 3.5\) oder \(x + 2 = -3.5\), also \(' + L + r' = \{-5.5;\ 1.5\}\).</p><p class="komm">Der Abstand zu \(-2\) ist \(|x + 2|\), nicht \(|x - 2|\).</p>', ''),
])
k1 = kapitel(1, 'betragsgleichungen', 'Betragsgleichungen: zwei Fälle', 40,
             r'Du löst Betragsgleichungen der Form \(|T(x)| = c\) über die zwei Fälle, stellst den Betrag zuerst allein und erkennst bei einem linearen Term im Betrag an der rechten Seite, ob es zwei, eine oder keine Lösung gibt.',
             ('s2-2c-lp-betrag', 'Betragsgleichungen: Abstand und zwei Fälle'),
             umformer(1, 'Umformer: Betragsgleichungen mit zwei Fällen lösen'),
             ('s2-2c-lp-kontrolle-betrag', 'Kontrollfragen zu den Betragsgleichungen'),
             fest1, [uebung('betrag-c', 'Betragsgleichung lösen'), uebung('betrag-isol', 'Erst den Betrag allein stellen')],
             auf1, f'<a href="{TB}#definition">Themenseite 2.2c, Betrag und Betragsgleichungen</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 2
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Fallunterscheidung mit Bedingung</div>
          <p>Steht auch ausserhalb des Betrags ein \(x\), genügt «\(T = \pm c\)» nicht mehr: Die rechte Seite kann negativ werden. Dann löst man den Betrag nach seiner Definition auf — jeder Fall gilt nur unter seiner <b>Bedingung</b>.</p>
          <ol>
            <li><b>Wechselstelle</b> bestimmen: Wo ist der Term im Betrag null?</li>
            <li><b>Fall 1</b> (Term \(\geq 0\)): Betragsstriche weglassen. <b>Fall 2</b> (Term \(\lt 0\)): Betragsstriche weglassen und ein Minus vor den <b>ganzen</b> Term setzen.</li>
            <li>Jede Fallgleichung lösen.</li>
            <li>Jeden Kandidaten <b>gegen die Bedingung seines Falls prüfen</b>. Nur wer sie erfüllt, ist Lösung.</li>
          </ol>
          <p>Beispiel \(|x - 3| = 2x\), Wechselstelle \(3\). Fall 1 (\(x \geq 3\)): \(x - 3 = 2x \Rightarrow x = -3\), aber \(-3 \geq 3\) ist falsch — verworfen. Fall 2 (\(x \lt 3\)): \(-(x - 3) = 2x \Rightarrow x = 1\), und \(1 \lt 3\) stimmt. \(''' + L + r''' = \{1\}\).</p>
          <p>Statt der Bedingung darf man mit jedem Kandidaten die <b>Probe</b> in der Ausgangsgleichung machen: \(|-3 - 3| = 6\), aber \(2 \cdot (-3) = -6\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Kandidaten ungeprüft übernehmen: Bei \(|x - 3| = 2x\) gäbe das \(\{-3;\ 1\}\) — die \(-3\) erfüllt die Gleichung nicht.</p>
          <p>Das Minus nur vor das erste Glied setzen: Im Fall 2 heisst es \(-(x - 3) = -x + 3\), nicht \(-x - 3\).</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Löse \(|x - 4| = 2x + 1\) mit Fallunterscheidung. Prüfe jeden Kandidaten gegen seine Bedingung.',
     r'<p>Wechselstelle \(4\). Fall 1 (\(x \geq 4\)): \(x - 4 = 2x + 1 \Rightarrow x = -5\); \(-5 \geq 4\) ist falsch — verworfen. Fall 2 (\(x \lt 4\)): \(-x + 4 = 2x + 1 \Rightarrow 3x = 3 \Rightarrow x = 1\); \(1 \lt 4\) ✓. \(' + L + r' = \{1\}\).</p>', ''),
    ('2b', 3, r'Löse \(|3x + 3| = x + 7\).',
     r'<p>Wechselstelle \(-1\). Fall 1 (\(x \geq -1\)): \(3x + 3 = x + 7 \Rightarrow x = 2\); \(2 \geq -1\) ✓. Fall 2 (\(x \lt -1\)): \(-3x - 3 = x + 7 \Rightarrow -4x = 10 \Rightarrow x = -2.5\); \(-2.5 \lt -1\) ✓. \(' + L + r' = \{-2.5;\ 2\}\).</p><p class="komm">Hier bestehen beide Kandidaten. Das weiss man erst nach der Prüfung.</p>', ''),
    ('2c', 2, r'Jemand löst \(|x + 1| = 2x - 4\) so: «\(x + 1 = 2x - 4\) gibt \(x = 5\); \(x + 1 = -2x + 4\) gibt \(x = 1\); also \(' + L + r' = \{1;\ 5\}\).» Was fehlt? Gib die richtige Lösungsmenge an.',
     r'<p>Es fehlt die Prüfung der Kandidaten. Probe mit \(1\): links \(|1 + 1| = 2\), rechts \(2 - 4 = -2\) — falsch (der zweite Fall gilt nur für \(x \lt -1\)). Probe mit \(5\): \(|6| = 6\) und \(10 - 4 = 6\) ✓. \(' + L + r' = \{5\}\).</p>', ''),
    ('2d', 2, r'Warum braucht \(|x - 3| = 5\) keine Prüfung der Kandidaten, \(|x - 3| = 2x\) aber schon?',
     r'<p>Bei \(|x - 3| = 5\) steht rechts eine positive Zahl: In beiden Fällen ist der Term im Betrag \(5\) oder \(-5\), und der Betrag davon ist \(5\) — beide Kandidaten passen sicher. Bei \(|x - 3| = 2x\) hängt die rechte Seite von \(x\) ab und kann für einen Kandidaten negativ sein. Ein Betrag ist aber nie negativ; ein solcher Kandidat ist keine Lösung.</p>', ''),
    ('2e', 2, r'Abgebildet sind \(y = |x - 1|\) und \(y = 0.5x + 1\). Lies die Lösungen von \(|x - 1| = 0.5x + 1\) ab und bestätige sie durch Rechnung.',
     r'<p>Schnittpunkte bei \(x = 0\) und \(x = 4\). Fall 1 (\(x \geq 1\)): \(x - 1 = 0.5x + 1 \Rightarrow x = 4\) ✓. Fall 2 (\(x \lt 1\)): \(-x + 1 = 0.5x + 1 \Rightarrow x = 0\) ✓. \(' + L + r' = \{0;\ 4\}\).</p>',
     '\n            <div class="mini-reihe">' + mini('b,1,-1;g,0.5,1', '-3,6,-1,5', '-2,-1,1,2,3,4,5', '1,2,3,4') + '</div>'),
])
k2 = kapitel(2, 'fallunterscheidung', 'Fallunterscheidung mit Bedingung', 40,
             r'Du löst Betragsgleichungen, in denen \(x\) auch ausserhalb des Betrags steht: Wechselstelle bestimmen, zwei Fälle mit Bedingung aufstellen und jede Fall-Lösung gegen ihre Bedingung prüfen.',
             ('s2-2c-lp-faelle', 'Betragsgleichungen: Fallunterscheidung mit Bedingung'),
             umformer(2, 'Umformer: Betragsgleichungen mit Fallunterscheidung lösen'),
             ('s2-2c-lp-kontrolle-faelle', 'Kontrollfragen zur Fallunterscheidung'),
             fest2, [uebung('fall-pruefen', 'Kandidaten prüfen'), uebung('fall-loesen', 'Mit Fallunterscheidung lösen')],
             auf2, f'<a href="{TB}#definition">Themenseite 2.2c, Definition des Betrags</a> und <a href="{TB}#aufgaben">Aufgabe A7</a>', komp='K2',
             erw=r'Die Themenseite 2.2c löst Betragsgleichungen der Form \(|T(x)| = c\) mit einer Zahl \(c\) (Kapitel 1). Steht \(x\) auch ausserhalb des Betrags, braucht es die Fallunterscheidung mit Bedingung — das zeigt dieses Kapitel. Der Lehrplan verlangt «elementare Betragsgleichungen»; im Gesamttest trägt dieses Kapitel 3 von 30 Punkten.')

# ------------------------------------------------------------------ Kapitel 3
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Polynomgleichungen in Produktform</div>
          <p><b>Satz vom Nullprodukt:</b> Ein Produkt ist genau dann null, wenn mindestens ein Faktor null ist: \(A \cdot B = 0 \iff A = 0 \;\text{oder}\; B = 0\).</p>
          <p>Liegt eine Polynomgleichung als Produkt linearer und quadratischer Faktoren vor, wird jeder Faktor einzeln null gesetzt — die Teillösungen bilden zusammen die Lösungsmenge: \((x + 1)(x - 2)(x^2 - 9) = 0\) hat \(''' + L + r''' = \{-3;\ {-}1;\ 2;\ 3\}\).</p>
          <ul>
            <li>Ein quadratischer Faktor wird wie eine quadratische Gleichung gelöst (Wurzelziehen, Zweiklammersatz, Mitternachtsformel). Hat er keine reelle Lösung, wie \(x^2 + 4\), trägt er nichts bei.</li>
            <li>Ein Faktor, der mehrfach vorkommt, gibt seine Lösung nur einmal: \((x - 1)^2 = 0\) hat nur \(x = 1\).</li>
            <li>Ein Zahlfaktor wie \(2\) wird nie null.</li>
          </ul>
          <p><b>Noch keine Produktform?</b> Erst alles auf eine Seite bringen, dann ausklammern und weiter faktorisieren: <span class="kette">\(x^3 = 9x\) \(\Rightarrow\) \(x^3 - 9x = 0\) \(\Rightarrow\) \(x\,(x^2 - 9) = 0\) \(\Rightarrow\) \(x\,(x - 3)(x + 3) = 0\)</span>, also \(''' + L + r''' = \{-3;\ 0;\ 3\}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Durch \(x\) teilen: Aus \(x^3 = 9x\) wird \(x^2 = 9\) — und die Lösung \(x = 0\) ist weg. Teilen durch einen Term mit \(x\) setzt voraus, dass er nicht null ist. Darum: ausklammern statt teilen.</p>
          <p>Das Nullprodukt anwenden, obwohl rechts nicht \(0\) steht.</p>
          <p>Vorzeichen: Aus dem Faktor \((x + 5)\) folgt die Lösung \(x = -5\).</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 13, [
    ('3a', 3, r'Löse (a) \((x - 7)(x + 3)(x + 8) = 0\) (b) \((2x + 5)(x^2 - 49) = 0\) (c) \((x^2 + 3)(x - 6)^2 = 0\).',
     r'<p>(a) \(' + L + r' = \{-8;\ {-}3;\ 7\}\). (b) \(2x + 5 = 0 \Rightarrow x = -2.5\); \(x^2 = 49 \Rightarrow x = \pm 7\): \(' + L + r' = \{-7;\ {-}2.5;\ 7\}\). (c) \(x^2 + 3 = 0\) hat keine reelle Lösung; \((x - 6)^2 = 0 \Rightarrow x = 6\): \(' + L + r' = \{6\}\).</p>', ''),
    ('3b', 3, r'Löse \(x^3 + 3x^2 = 10x\).',
     r'<p>\(x^3 + 3x^2 - 10x = 0\), \(x\) ausklammern: \(x\,(x^2 + 3x - 10) = 0\). Zweiklammersatz: \(x\,(x + 5)(x - 2) = 0\). \(' + L + r' = \{-5;\ 0;\ 2\}\).</p><p class="komm">Erst alles auf eine Seite. Wer durch \(x\) teilt, verliert die \(0\).</p>', ''),
    ('3c', 2, r'Jemand rechnet: «\(x^4 = 25x^2 \;\mid\; : x^2\), also \(x^2 = 25\) und \(' + L + r' = \{-5;\ 5\}\).» Welche Lösung fehlt, und warum? Löse richtig.',
     r'<p>Es fehlt \(x = 0\): Probe \(0^4 = 25 \cdot 0^2\) ✓. Das Teilen durch \(x^2\) ist nur für \(x \neq 0\) erlaubt und verliert genau diese Lösung. Richtig: \(x^4 - 25x^2 = 0\), \(x^2\,(x^2 - 25) = 0\), \(x^2\,(x - 5)(x + 5) = 0\): \(' + L + r' = \{-5;\ 0;\ 5\}\).</p>', ''),
    ('3d', 3, r'Löse \((x^2 - 4x + 3)(x^2 - 4x + 5) = 0\). Warum trägt einer der beiden Faktoren nichts zur Lösungsmenge bei?',
     r'<p>Erster Faktor: \(x^2 - 4x + 3 = (x - 1)(x - 3)\), also \(x = 1\) oder \(x = 3\). Zweiter Faktor: \(D = 16 - 20 = -4 \lt 0\) — keine reelle Lösung, der Faktor wird für kein \(x\) null. \(' + L + r' = \{1;\ 3\}\).</p>', ''),
    ('3e', 2, r'Abgebildet ist \(y = x^3 - 4x\). Lies die Lösungen von \(x^3 - 4x = 0\) ab und bestätige sie durch Ausklammern.',
     r'<p>Der Graph schneidet die \(x\)-Achse bei \(-2\), \(0\) und \(2\). Rechnung: \(x\,(x^2 - 4) = x\,(x - 2)(x + 2) = 0\), \(' + L + r' = \{-2;\ 0;\ 2\}\).</p><p class="komm">Die Lösungen der Gleichung sind die Nullstellen der Funktion (Teilgebiet 3.3).</p>',
     '\n            <div class="mini-reihe">' + mini('p,1,0,-4,0', '-3,3,-4,4', '-2,-1,1,2', '-3,-2,-1,1,2,3') + '</div>'),
])
k3 = kapitel(3, 'polynomgleichungen', 'Polynomgleichungen: Nullprodukt statt teilen', 45,
             r'Du löst Polynomgleichungen höheren Grades in Produktform mit dem Satz vom Nullprodukt — Faktor für Faktor, lineare wie quadratische — und bringst eine Gleichung durch Ausklammern selbst in diese Form, statt durch \(x\) zu teilen.',
             ('s2-2c-lp-nullprodukt', 'Polynomgleichungen: Nullprodukt statt teilen'),
             umformer(3, 'Umformer: Polynomgleichungen mit dem Nullprodukt lösen'),
             ('s2-2c-lp-kontrolle-nullprodukt', 'Kontrollfragen zu den Polynomgleichungen'),
             fest3, [uebung('produktform', 'Produktform ablesen'), uebung('ausklammern', 'Ausklammern, dann Nullprodukt'), uebung('anzahl', 'Wie viele Lösungen?')],
             auf3, f'<a href="{TB}#darstellungen">Themenseite 2.2c, Polynomgleichungen in Produktform</a>', komp='K3')

# ------------------------------------------------------------------ Kapitel 4
sim4 = '''      <figure class="sim sim-gross" id="sim4">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg viewBox="0 0 520 120" role="img" aria-label="Zahlenstrahl: jeder geprüfte Testwert ist grün (Aussage wahr) oder rot (Aussage falsch) markiert"></svg>
        <div class="sl-row">
          <div class="sl-grp akz-blau"><label for="s4-x"><span class="var">Testwert x</span></label><input type="range" id="s4-x" data-p="x" min="-7" max="7" step="0.5" value="0"><span class="sl-val"></span></div>
        </div>
      </figure>'''
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Lineare Ungleichungen und Betragsungleichungen</div>
          <p><b>Äquivalenzumformungen bei Ungleichungen:</b></p>
          <div class="tab-roll"><table>
            <tr><td>beidseitig addieren oder subtrahieren</td><td>das Relationszeichen bleibt</td></tr>
            <tr><td>mit einer <b>positiven</b> Zahl multiplizieren oder dividieren</td><td>bleibt</td></tr>
            <tr><td>mit einer <b>negativen</b> Zahl multiplizieren oder dividieren</td><td><b>dreht</b> (aus \(\lt\) wird \(\gt\))</td></tr>
          </table></div>
          <p>Beispiel: <span class="kette">\(5 - 2x \lt 11\) \(\Rightarrow\) \(-2x \lt 6\) \(\Rightarrow\) \(x \gt -3\)</span>. Die Lösungsmenge ist ein Intervall: \(''' + L + r''' = \,]{-3};\ ''' + INF + r'''[\). Die Klammer zeigt vom Intervall weg, wenn die Grenze nicht dazugehört, und zum Intervall hin, wenn sie dazugehört (bei \(\leq\), \(\geq\)).</p>
          <p><b>Betragsungleichungen</b> (\(r \gt 0\)) liest man als Abstand:</p>
          <div class="tab-roll"><table>
            <tr><td class="fix">\(|x - m| \leq r\)</td><td>Abstand von \(m\) höchstens \(r\):<br>\(''' + L + r''' = [m - r;\ m + r]\)</td></tr>
            <tr><td class="fix">\(|x - m| \gt r\)</td><td>Abstand von \(m\) grösser als \(r\):<br>\(''' + L + r''' = \,]''' + MINF + r''';\ m - r[\) \(\cup\) \(]m + r;\ ''' + INF + r'''[\)</td></tr>
          </table></div>
          <p>Mit \(\lt\) und \(\geq\) genauso, nur drehen die Klammern. Das Zeichen \(\cup\) heisst «vereinigt mit»: Die Lösungsmenge besteht aus beiden Stücken. Die Themenseite schreibt dieselbe Menge als \(\{x \mid x \lt m - r \ \vee\ x \gt m + r\}\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das Relationszeichen nicht gedreht: \(-2x \lt 6\) heisst \(x \gt -3\), nicht \(x \lt -3\). Probe mit einem Testwert: \(x = 0\) erfüllt \(-2 \cdot 0 = 0 \lt 6\), also muss \(0\) in der Lösungsmenge liegen.</p>
          <p>\(|x - m| \gt r\) als ein einziges Intervall schreiben: Es sind zwei Stücke, links und rechts von \(m\).</p>
        </div>
      </div>'''
auf4 = test('t4', 'Aufgaben · Kapitel 4', 15, [
    ('4a', 3, r'Löse und gib die Lösungsmenge als Intervall an: (a) \(8 - 3x \leq 20\) (b) \(2\,(x - 1) \lt 5x + 7\) (c) \(-\tfrac{x}{4} \gt 2\).',
     r'<p>(a) \(-3x \leq 12\), durch \(-3\): \(x \geq -4\), \(' + L + r' = [-4;\ ' + INF + r'[\). (b) \(2x - 2 \lt 5x + 7 \Rightarrow -3x \lt 9 \Rightarrow x \gt -3\), \(' + L + r' = \,]{-3};\ ' + INF + r'[\). (c) mal \(-4\): \(x \lt -8\), \(' + L + r' = \,]' + MINF + r';\ {-}8[\).</p><p class="komm">In allen drei Aufgaben dreht das Zeichen genau einmal.</p>', ''),
    ('4b', 3, r'Löse (a) \(|x + 3| \lt 5\) (b) \(|x - 1| \geq 4\).',
     r'<p>(a) Abstand von \(-3\) kleiner als \(5\): \(' + L + r' = \,]{-8};\ 2[\). (b) Abstand von \(1\) mindestens \(4\): \(x \leq -3\) oder \(x \geq 5\), \(' + L + r' = \,]' + MINF + r';\ {-}3]\ \cup\ [5;\ ' + INF + r'[\).</p>', ''),
    ('4c', 2, r'Erkläre an \(2 \lt 5\) und der Zahlengeraden, warum das Relationszeichen dreht, wenn man beide Seiten mit \(-1\) multipliziert.',
     r'<p>\(2\) liegt links von \(5\). Mal \(-1\) spiegelt jede Zahl am Nullpunkt: Aus \(2\) wird \(-2\), aus \(5\) wird \(-5\). Beim Spiegeln tauschen links und rechts — \(-2\) liegt rechts von \(-5\), also \(-2 \gt -5\). Jede negative Zahl als Faktor enthält diese Spiegelung.</p>', ''),
    ('4d', 2, r'Ein Sensor arbeitet zuverlässig, wenn die Temperatur \(T\) (in °C) höchstens \(15\) von \(20\) abweicht. Schreib die Bedingung als Betragsungleichung und als Intervall. Sind \(-2\,^\circ\text{C}\) und \(35\,^\circ\text{C}\) zulässig?',
     r'<p>\(|T - 20| \leq 15\), also \(T \in [5;\ 35]\). \(-2\) liegt ausserhalb (\(|-2 - 20| = 22 \gt 15\)): nicht zulässig. \(35\) ist der Rand (\(|35 - 20| = 15\)): zulässig.</p>', ''),
    ('4e', 3, r'Ein Lieferwagen darf \(1200\) kg laden. Eine Palette von \(150\) kg steht schon darauf; dazu kommen Kisten zu je \(40\) kg. Stell eine Ungleichung für die Anzahl \(n\) der Kisten auf, löse sie und gib die Lösungsmenge an. Beachte: \(n\) ist eine Anzahl.',
     r'<p>\(150 + 40n \leq 1200 \Rightarrow 40n \leq 1050 \Rightarrow n \leq 26.25\). Die Anzahl ist eine natürliche Zahl (oder null): \(' + L + r' = \{0;\ 1;\ 2;\ \ldots;\ 26\}\) — höchstens \(26\) Kisten.</p><p class="komm">Die Lösungsmenge liegt in der Grundmenge des Sachverhalts: Halbe und negative Kisten gibt es nicht.</p>', ''),
    ('4f', 2, r'Abgebildet ist eine Lösungsmenge am Zahlenstrahl. Schreib sie als Intervall und als Betragsungleichung.',
     r'<p>\([-2;\ 6]\) — beide Klammern zeigen zum Intervall, die Grenzen gehören dazu. Mitte \(m = 2\), Abstand zum Rand \(r = 4\): \(|x - 2| \leq 4\).</p>',
     '\n            <div class="mini-reihe">' + strahl(-2, 6, '-4,-2,0,2,4,6,8', 'zu', 'zu', 'Zahlenstrahl von −5 bis 9: markiert ist die Strecke von −2 bis 6, an beiden Enden eine Klammer, die zum Intervall zeigt') + '</div>'),
])
k4 = kapitel(4, 'ungleichungen', 'Lineare Ungleichungen und Betragsungleichungen', 45,
             r'Du formst lineare Ungleichungen um, drehst das Relationszeichen beim Multiplizieren oder Dividieren mit einer negativen Zahl, schreibst die Lösungsmenge als Intervall und deutest \(|x - m| \leq r\) als Intervall um \(m\).',
             ('s2-2c-lp-ungleichung', 'Ungleichungen: Wann dreht das Zeichen?'),
             sim4, ('s2-2c-lp-kontrolle-ungleichung', 'Kontrollfragen zu den Ungleichungen'),
             fest4, [uebung('lin-ungl', 'Lineare Ungleichung'), uebung('betrag-ungl', 'Betragsungleichung'), uebung('intervall-betrag', 'Vom Intervall zum Betrag')],
             auf4, f'<a href="{TB}#typen">Themenseite 2.2c, Ungleichungen</a> und <a href="{TB}#theorie">Betragsungleichungen</a>', komp='K1')

# ------------------------------------------------------------------ Kapitel 5
sim5 = '''      <figure class="sim vzt" id="sim5" aria-label="Vorzeichentabelle zum Ausfüllen">
        <div class="leiste" aria-live="polite"></div>
        <div class="vz-ungl" aria-live="polite"></div>
        <div class="vz-tabelle"></div>
        <div class="vz-wahl"></div>
        <div class="uf-rueck vz-rueck" aria-live="polite"></div>
        <svg viewBox="0 0 520 78" role="img" aria-label="Zahlenstrahl mit den Nullstellen der Faktoren; nach der Lösung ist die Lösungsmenge grün markiert"></svg>
      </figure>'''
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Nichtlineare Ungleichungen: die Vorzeichentabelle</div>
          <ol>
            <li>Alles auf eine Seite bringen und <b>faktorisieren</b>: Produkt (oder Bruch) \(\gt 0\), \(\geq 0\), \(\lt 0\) oder \(\leq 0\).</li>
            <li>Die <b>Nullstellen aller Faktoren</b> bestimmen — sie zerlegen die Zahlengerade in Abschnitte.</li>
            <li>Je Abschnitt das Vorzeichen jedes Faktors notieren (Testwert einsetzen); das Vorzeichen des Produkts folgt daraus.</li>
            <li>Die Abschnitte mit dem gesuchten Vorzeichen bilden die Lösungsmenge. Randpunkte gehören nur bei \(\geq\) und \(\leq\) dazu.</li>
          </ol>
          <p>Beispiel \((x + 2)(x - 1) \gt 0\): links von \(-2\) sind beide Faktoren negativ (Produkt \(+\)), dazwischen ist nur \(x + 2\) positiv (Produkt \(-\)), rechts von \(1\) beide positiv (Produkt \(+\)). \(''' + L + r''' = \,]''' + MINF + r''';\ {-}2[\ \cup\ ]1;\ ''' + INF + r'''[\).</p>
          <p><b>Mit einer Grafik:</b> Die Parabel \(y = (x + 2)(x - 1)\) liegt genau dort über der \(x\)-Achse, wo das Produkt positiv ist. Tabelle und Graph sagen dasselbe.</p>
          <p><b>Mehrfache Faktoren:</b> Ein Faktor im Quadrat wie \((x - 1)^2\) ist nie negativ. An seiner Nullstelle wechselt das Produkt das Vorzeichen <b>nicht</b>.</p>
          <p><span class="erw-marke">Erweiterung</span><b>Bruchungleichungen:</b> Ein Bruch hat dasselbe Vorzeichen wie das Produkt aus Zähler und Nenner — dieselbe Tabelle. Die Nullstelle des Nenners ist eine Definitionslücke und gehört <b>nie</b> zur Lösungsmenge. Steht rechts nicht \(0\): erst alles nach links und auf einen Bruch bringen: \(\dfrac{x + 3}{x - 1} \leq 2 \Rightarrow \dfrac{x + 3 - 2\,(x - 1)}{x - 1} \leq 0 \Rightarrow \dfrac{5 - x}{x - 1} \leq 0\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Mit einem Term multiplizieren, dessen Vorzeichen man nicht kennt: Aus \(\tfrac{x + 3}{x - 1} \leq 2\) wird mit «mal \((x - 1)\)» fälschlich \(x \geq 5\). Für \(x \lt 1\) ist \(x - 1\) negativ, das Zeichen müsste drehen — die Lösungen \(x \lt 1\) gehen verloren.</p>
          <p>Aus \(x^2 \gt 4\) nur \(x \gt 2\) folgern: Auch \(x \lt -2\) gehört dazu. Erst \(x^2 - 4 \gt 0\), dann \((x - 2)(x + 2) \gt 0\) und die Tabelle.</p>
          <p>Die Vorzeichen einfach abwechseln lassen: An einer doppelten Nullstelle wechselt nichts.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 16, [
    ('5a', 3, r'Löse \(x^2 + 2x - 15 \lt 0\) mit der Vorzeichentabelle.',
     r'<p>\((x + 5)(x - 3) \lt 0\), Nullstellen \(-5\) und \(3\). \(x \lt -5\): \((-)(-) = +\); \(-5 \lt x \lt 3\): \((+)(-) = -\); \(x \gt 3\): \((+)(+) = +\). Negativ dazwischen, Ränder nicht dabei: \(' + L + r' = \,]{-5};\ 3[\).</p>', ''),
    ('5b', 3, r'Löse \((x + 4)(x - 1)(x - 6) \geq 0\).',
     r'<p>Nullstellen \(-4\), \(1\), \(6\). Produkt: \(x \lt -4\): \((-)(-)(-) = -\); \(-4 \lt x \lt 1\): \((+)(-)(-) = +\); \(1 \lt x \lt 6\): \((+)(+)(-) = -\); \(x \gt 6\): \(+\). Wegen \(\geq\) gehören die Nullstellen dazu: \(' + L + r' = [-4;\ 1]\ \cup\ [6;\ ' + INF + r'[\).</p>', ''),
    ('5c', 3, r'Löse \(x\,(x - 5)^2 \gt 0\). Was ist an der Stelle \(5\) besonders?',
     r'<p>Nullstellen \(0\) (einfach) und \(5\) (doppelt). \((x - 5)^2\) ist nie negativ, das Vorzeichen des Produkts ist das von \(x\): negativ für \(x \lt 0\), positiv für \(0 \lt x \lt 5\) und für \(x \gt 5\). Bei \(5\) wechselt das Vorzeichen nicht, aber das Produkt ist dort \(0\) — und \(0 \gt 0\) ist falsch. \(' + L + r' = \,]0;\ 5[\ \cup\ ]5;\ ' + INF + r'[\).</p>', ''),
    ('5d', 3, r'<span class="erw-marke">Erweiterung</span>Löse \(\dfrac{x + 2}{x - 3} \geq 2\).',
     r'<p>Alles nach links: \(\dfrac{x + 2 - 2\,(x - 3)}{x - 3} \geq 0\), also \(\dfrac{8 - x}{x - 3} \geq 0\). Nullstelle des Zählers \(8\), Definitionslücke \(3\). \(x \lt 3\): \(\tfrac{+}{-} = -\); \(3 \lt x \lt 8\): \(\tfrac{+}{+} = +\); \(x \gt 8\): \(\tfrac{-}{+} = -\). \(8\) gehört dazu, \(3\) nie: \(' + L + r' = \,]3;\ 8]\).</p><p class="komm">«Mal \((x - 3)\)» gäbe \(x \leq 8\) — und damit fälschlich auch alle \(x \lt 3\).</p>', ''),
    ('5e', 2, r'Abgebildet ist \(y = x^2 - 2x - 3\). Lies am Graphen die Lösungsmenge von (a) \(x^2 - 2x - 3 \leq 0\) und (b) \(x^2 - 2x - 3 \gt 0\) ab. Kontrolliere die abgelesenen Schnittstellen mit der \(x\)-Achse durch Einsetzen.',
     r'<p>Die Parabel schneidet die \(x\)-Achse bei \(-1\) und \(3\) und liegt dazwischen unter der Achse. Kontrolle durch Einsetzen: \((-1)^2 - 2 \cdot (-1) - 3 = 1 + 2 - 3 = 0\) ✓ und \(3^2 - 2 \cdot 3 - 3 = 9 - 6 - 3 = 0\) ✓. (a) \(' + L + r' = [-1;\ 3]\). (b) \(' + L + r' = \,]' + MINF + r';\ {-}1[\ \cup\ ]3;\ ' + INF + r'[\).</p>',
     '\n            <div class="mini-reihe">' + mini('q,1,-2,-3', '-3,5,-5,6', '-2,-1,1,2,3,4', '-4,-2,2,4') + '</div>'),
    ('5f', 2, r'<span class="erw-marke">Erweiterung</span>Warum darf man \(\dfrac{3}{x - 4} \lt 1\) nicht einfach mit \((x - 4)\) multiplizieren?',
     r'<p>Das Vorzeichen von \(x - 4\) ist nicht bekannt: Für \(x \gt 4\) ist es positiv und das Zeichen bliebe, für \(x \lt 4\) ist es negativ und das Zeichen müsste drehen. Eine einzige Umformung kann nicht beides. Darum: \(1\) abziehen, auf einen Bruch bringen und die Vorzeichentabelle aufstellen.</p>', ''),
])
k5 = kapitel(5, 'vorzeichentabelle', 'Nichtlineare Ungleichungen: die Vorzeichentabelle', 55,
             r'Du löst quadratische Ungleichungen, Polynomungleichungen in Produktform und Bruchungleichungen mit der Vorzeichentabelle, beachtest mehrfache Faktoren und die Definitionslücke und liest die Lösungsmenge auch an einer Grafik ab.',
             ('s2-2c-lp-vorzeichentabelle', 'Nichtlineare Ungleichungen: die Vorzeichentabelle'),
             sim5, ('s2-2c-lp-kontrolle-vorzeichentabelle', 'Kontrollfragen zur Vorzeichentabelle'),
             fest5, [uebung('vz-quadr', 'Quadratische Ungleichung'), uebung('vz-zeichen', 'Vorzeichen im Abschnitt'), uebung('vz-bruch', 'Bruchungleichung (Erweiterung)')],
             auf5, f'<a href="{TB}#typen">Themenseite 2.2c, Vorzeichentabelle</a> und <a href="{TB}#anim-vorzeichentabelle">Vorzeichentabellen-Labor</a>', komp='K1',
             erw=r'Die Themenseite 2.2c zeigt die Vorzeichentabelle an Produkten. <b>Bruchungleichungen</b> kommen dort nicht vor; hier sind sie mit «Erweiterung» bezeichnet (Tabellen 5 und 6 beim Tüfteln, Übung «Bruchungleichung», Aufgaben 5d und 5f). Im Gesamttest tragen sie 2 von 30 Punkten.')

# ------------------------------------------------------------------ Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 1.2 · GF 2.1 · GF 2.2</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Lineare und quadratische Gleichungen lösen (auch durch Ausklammern), der Betrag einer Zahl als Abstand, einfache lineare Ungleichungen und Intervalle. Wenn das wackelt: die Leitprogramme <a href="gleichungen-grundlagen.html">Gleichungen: Grundlagen</a> (GF 2.1, Ungleichungen und Intervalle in Kapitel 5), <a href="lineare-gleichungen.html">Lineare Gleichungen</a> (GF 2.2a) und <a href="quadratische-gleichungen.html">Quadratische Gleichungen</a> (GF 2.2b); für den Betrag der Clip unten.</p>
      <div class="duo">
        ''' + clipkarte('g1-2-betrag', 'Zahlenmengen: der Betrag als Abstand', '0:54') + '''
        ''' + clipkarte('g2-2a-loesungsmenge-intervall', 'Ungleichungen: Lösungsmenge und Intervall', '0:58') + '''
      </div>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Löse \(4x - 7 = 2x + 5\) und mach die Probe.',
     r'<p>\(2x = 12\), \(x = 6\). Probe: \(24 - 7 = 17\) und \(12 + 5 = 17\) ✓.</p><p class="komm">Falsch? Leitprogramm Lineare Gleichungen.</p>', ''),
    ('0b', 2, r'Löse \(x^2 + 5x - 14 = 0\).',
     r'<p>Zweiklammersatz: \((x + 7)(x - 2) = 0\), \(' + L + r' = \{-7;\ 2\}\).</p><p class="komm">Falsch? Leitprogramm Quadratische Gleichungen, Kapitel 2.</p>', ''),
    ('0c', 2, r'Löse (a) \(x^2 - 5x = 0\) (b) \(x^2 = 49\).',
     r'<p>(a) Ausklammern: \(x\,(x - 5) = 0\), \(' + L + r' = \{0;\ 5\}\). (b) \(' + L + r' = \{-7;\ 7\}\).</p><p class="komm">Falsch? Leitprogramm Quadratische Gleichungen, Kapitel 1. Ausklammern statt teilen trägt Kapitel 3.</p>', ''),
    ('0d', 2, r'Berechne \(|-4.5|\) und \(|3 - 8|\). Wie gross ist der Abstand von \(-2\) und \(5\) auf der Zahlengeraden?',
     r'<p>\(4.5\); \(|-5| = 5\); Abstand \(|5 - (-2)| = 7\).</p><p class="komm">Der Betrag als Abstand trägt Kapitel 1, 2 und 4.</p>', ''),
    ('0e', 2, r'(a) Löse \(3x + 2 \leq 14\). (b) Schreib als Intervall: alle \(x\) mit \(-1 \leq x \lt 4\).',
     r'<p>(a) \(3x \leq 12\), \(x \leq 4\). (b) \([-1;\ 4[\). Die Klammer zeigt zum Intervall, wenn die Grenze dazugehört, sonst von ihm weg.</p><p class="komm">Falsch? Leitprogramm Gleichungen: Grundlagen, Kapitel 5. Was beim Teilen durch eine negative Zahl geschieht, klärt hier Kapitel 4.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 8 von 10 Punkten: zuerst die verlinkten Leitprogramme, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/betrag-polynom-ungleichungen/'
GT_MIN, GT_P = 45, 30
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 2.2 · Kapitel 1–5</span><span class="zeit">≈ {GT_MIN} min · {GT_P} Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg, ohne Taschenrechner.<br>
              <a class="pdf-knopf" href="{PDF}gesamttest.pdf" download>⬇ Gesamttest (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">2</span><div><b>Bewerten lassen</b> — Lösung scannen oder fotografieren (ohne Namen und Standort) und mit dem Bewertungspaket einer KI geben oder selbst bewerten. Das Paket enthält die Musterlösung: erst danach öffnen.<br>
              <a class="pdf-knopf" href="{PDF}bewertungspaket.pdf" download>⬇ Bewertungspaket (PDF)</a></div></div>
            <div class="pdf-schritt"><span class="nr">3</span><div><b>Gezielt wiederholen</b> — nach der Tabelle unten.</div></div>
          </div>
        </div>
        <div class="bewertung">
          <b>Selbsteinschätzung</b>
          <table>
            <tr><td>27 – 30 P</td><td>Die geprüften Teile sitzen. Wo du Punkte verloren hast: das Kapitel dieser Aufgabe nochmals (Zuordnung unten).</td></tr>
            <tr><td>20 – 26 P</td><td>Das Kapitel, in dem du die meisten Punkte verloren hast, nochmals: Tüfteln und Übungen.</td></tr>
            <tr><td>13 – 19 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 12 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 1 und 4; G3 → 2; G4, G5 → 3; G6, G7 → 4; G8, G9, G10 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s2-2">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/gleichungen.html">Lernpfad 2.2 Gleichungstypen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
        <p class="ausf">Weiter: <a href="potenz-wurzelfunktionen.html">Leitprogramm Potenz- und Wurzelfunktionen</a> (SP 3.2), <a href="polynomfunktionen.html">Polynomfunktionen</a> (SP 3.3, dort die Graphen zu Nullprodukt und Vorzeichentabelle) und <a href="betragsfunktionen.html">Betragsfunktionen</a> (Ergänzung 3.6, dort das V-Bild zu den Betragsgleichungen). Nicht in diesem Leitprogramm: Gleichungen mit zwei Beträgen wie \\(|x - 1| = |2x - 5|\\) (Themenseite, Aufgabe A7), Substitution und Polynomdivision (Polynome, die nicht als Produkt vorliegen) sowie das numerische Lösen mit dem Taschenrechner — auf der <a href="{TB}">Themenseite 2.2c</a> und im Leitprogramm Polynomfunktionen. Potenz-, Wurzel- und Bruchgleichungen: Teilgebiet 2.2a; Exponential- und Logarithmusgleichungen: 2.2b.</p>
      </div>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen, Version 1.0 (25.12.2026). Gebaut aus
     scripts/lp/betrag-polynom-ungleichungen/seite.py — Änderungen dort, nicht in dieser Datei.
     Grundlage: HOWTO-leitprogramme.md (Kapitelmuster, §8d Umformer). Gerüst: Leitprogramme «Quadratische Gleichungen»
     (Umformer für Gleichungen) und «Struktur-Blick auf Terme» (Schwerpunktfach).

     RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.2 «Gleichungstypen» — die drei Kompetenzen dieses Leitprogramms,
     wörtlich wie in der Kompetenzbox der Themenseite 2.2c (dort Nr. 1, 5 und 6 von sechs):
       K1  «lineare und nichtlineare Ungleichungen mithilfe einer Grafik oder der Vorzeichentabelle umformen und
            lösen (auch ohne Hilfsmittel)»
       K2  «elementare Betragsgleichungen lösen (auch ohne Hilfsmittel)»
       K3  «Polynomgleichungen höheren Grades lösen, wenn das Polynom als Produkt linearer und quadratischer
            Faktoren vorliegt (auch ohne Hilfsmittel)»
     Nicht in diesem Leitprogramm (übrige Kompetenzen von 2.2): Potenz-, Wurzel- und rationale Gleichungen → 2.2a
     (Leitprogramm potenz-wurzel-bruchgleichungen); Exponential- und Logarithmusgleichungen → 2.2b.

     Kompetenzmatrix (Kompetenz | ohne HM | Kapitel | Kapitelaufgaben | Gesamttest):
       K2 | ja | 1 (|T(x)| = c), 2 (Fallunterscheidung mit Bedingung) | 1a–1e, 2a–2e | G1 (3 P), G2 (2 P), G3 (3 P)
       K3 | ja | 3 | 3a–3e | G4 (4 P), G5 (2 P)
       K1 | ja | 4 (linear, Betragsungleichung), 5 (Vorzeichentabelle, Grafik) | 4a–4f, 5a–5f | G6 (5 P), G7 (3 P), G8 (4 P), G9 (2 P), G10 (2 P)
     Alles ohne Taschenrechner (alle drei Kompetenzen tragen den Vermerk «auch ohne Hilfsmittel»).

     Planung (Kapitel | Lernziel | Kompetenz | Clips | Tüfteln | Beispiel (Quelle) | häufiger Fehler | min):
       0 | Vorwissen | — | g1-2-betrag, g2-2a-loesungsmenge-intervall | Vortest | — | — | 10
       1 | |T(x)| = c über zwei Fälle; c = 0, c < 0; Betrag zuerst allein | K2 | betrag, kontrolle-betrag | Umformer 1 | |2x + 1| = 7 (Themenseite, Beispiel 1), |x − 1| = 4, 3|x − 2| − 4 = 11 | nur ein Fall; Fälle vor dem Isolieren | 40
       2 | Fallunterscheidung mit Bedingung, Kandidaten prüfen | K2 | faelle, kontrolle-faelle | Umformer 2 | |x − 3| = 2x, |2x − 4| = x + 1 (eigene; die Themenseite hat keines mit x rechts) | Kandidat ungeprüft; Minus nur vor dem ersten Glied | 40
       3 | Nullprodukt, quadratische Faktoren, ausklammern statt teilen | K3 | nullprodukt, kontrolle-nullprodukt | Umformer 3 | (x + 1)(x − 2)(x² − 9) = 0, x³ = 9x (Themenseite, Beispiele 2 und 3) | durch x teilen | 40
       4 | lineare Ungleichung, Zeichen dreht, Intervall, |x − m| ≤ r | K1 | ungleichung, kontrolle-ungleichung | Testwert am Zahlenstrahl | 5 − 2x < 11, |x − 2| ≤ 3 (Themenseite, Beispiel 5) | Zeichen nicht gedreht | 40
       5 | Vorzeichentabelle: quadratisch, Polynom (mehrfache Faktoren), Bruch; Grafik | K1 | vorzeichentabelle, kontrolle-vorzeichentabelle | Vorzeichentabelle zum Ausfüllen | (x + 2)(x − 1) > 0 (Themenseite, Labor), (x − 1)²(x + 2) < 0, (x + 1)/(x − 2) ≥ 0 | mit dem Nenner multiplizieren; Vorzeichen blind abwechseln | 45
       Gesamttest 45 min · Summe 280 min ≈ 6.2 Lektionen (fünf Kapitel zu je rund einer Lektion, dazu Vorwissen und Gesamttest).
       Zeiten nach der Prüfung vom 26.12.2026 angehoben (Kapitel 3 und 4 je 45, Kapitel 5 55, Gesamttest 45).

     Kern: die drei Verfahren (zwei Fälle / Fallunterscheidung, Nullprodukt, Vorzeichentabelle) samt ihren Fallen.
     Erweiterung über die Themenseite hinaus (auf der Seite so bezeichnet): Kapitel 2 (Fallunterscheidung mit
     Bedingung) und die Bruchungleichungen in Kapitel 5; im Gesamttest zusammen 5 von 30 Punkten (G3 3 P, G9 2 P).
     Vertiefung: Bruchungleichung mit rechter Seite ≠ 0, |x − m| > r als Vereinigung.
     Bewusst weggelassen (→ Themenseite 2.2c bzw. andere Leitprogramme): Betrag gegen Betrag (A7), Gewinnzone (A5),
     V-Kurven zuordnen (A1, gehört zu 3.6), Substitution und Polynomdivision (das Polynom liegt nach RLP als Produkt
     vor; Ausklammern von x ist der einzige Schritt dorthin), numerisches Lösen mit dem TI-30X (RLP: ohne Hilfsmittel;
     darum kommt in diesem Leitprogramm kein Rechner vor).

     Konventionen wie auf der Themenseite: Betrag als Abstand, «Satz vom Nullprodukt», «Vorzeichentabelle»,
     «Relationszeichen dreht», Intervalle ]a; b[ mit +∞/−∞ (STYLEGUIDE §2.7), leere Menge {}, Elemente mit Strichpunkt.
     Abweichungen, je mit Grund:
       - Lösungsmenge 𝕃 statt L (HOWTO §10, STYLEGUIDE §2.11); die Themenseite schreibt durchgehend L.
       - Zweiteilige Lösungsmengen als Vereinigung ]−∞; a[ ∪ ]b; +∞[ (wie die Präsentation Gleichungstypen); die
         Themenseite schreibt {x | x < a ∨ x > b}. Im Festhalten 4 einmal nebeneinandergestellt.
     Widersprüche in der Themenseite: keiner, der ein Kapitel betrifft (siehe Bericht: L statt 𝕃).
     Vorwissen (Entscheid 26.12.2026): nur GF 1.2 (Betrag einer Zahl, Abstand), GF 2.1 (Ungleichung mit positiven Zahlen,
     Intervall) und GF 2.2 (lineare und quadratische Gleichungen). Betragsfunktionen (3.6) und Polynomfunktionen (3.3)
     sind kein Vorwissen, sondern stehen unter «Weiter». Die Leitprogramme GF 2.1 und 2.2a lösen Ungleichungen nur mit positiven Zahlen bzw. gar nicht (2.2a
     verweist auf seine Themenseite). Der Vorzeichenkipp wird darum in Kapitel 4 vollständig erarbeitet (RLP K1 nennt
     die linearen Ungleichungen ausdrücklich). Das Leitprogramm Betragsfunktionen (3.6) nennt seinerseits 2.2c als
     Vorwissen; hier wird nur «Betrag = Abstand» (GF 1.2) vorausgesetzt.
     Farben: Gleichung/Ungleichung blau, Umformung und Fallbedingung orange, Lösungen grün, Fehler/verworfen rot.

     Muster je Kapitel: ① Einführungsclip → ② Umformer (Kapitel 1–3), Testwert-Simulation (4), Vorzeichentabelle (5),
     je mit Aufgabenleiste → ③ Kontrollclip mit Fragen → Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit
     Lösungen. Gesamttest und Bewertungspaket nur als PDF aus LaTeX
     (downloads/leitprogramme/betrag-polynom-ungleichungen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Betragsgleichungen, Polynomgleichungen, Ungleichungen</h1>
      <p class="unter">Zuschauen, umformen, kontrollieren, üben. Fünf Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 2.2c</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Betragsgleichungen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Fallunterscheidung</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Polynomgleichungen</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Ungleichungen</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Vorzeichentabelle</span></a></li>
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
          <li><b>② Tüfteln:</b> In Kapitel 1–3 wählst du im Umformer jeden Schritt selbst und gibst am Schluss die Lösungsmenge ein — er zeigt ✓, wenn sie stimmt. In Kapitel 4 prüfst du Testwerte am Zahlenstrahl, in Kapitel 5 füllst du die Vorzeichentabelle aus.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen und abhaken.</li>
        </ol>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 2.2 (Gleichungstypen) — die drei Kompetenzen der Themenseite 2.2c:</p>
        <ul>
          <li><b>K1</b> lineare und nichtlineare Ungleichungen mithilfe einer Grafik oder der Vorzeichentabelle umformen und lösen <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 4 und 5</li>
          <li><b>K2</b> elementare Betragsgleichungen lösen <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 1 und 2</li>
          <li><b>K3</b> Polynomgleichungen höheren Grades lösen, wenn das Polynom als Produkt linearer und quadratischer Faktoren vorliegt <span class="ohm">auch ohne Hilfsmittel</span> — Kapitel 3</li>
        </ul>
        <p class="rlp-quelle">Alle drei gelten «auch ohne Hilfsmittel»: Dieses Leitprogramm kommt ohne Taschenrechner aus.</p>
        <p class="rlp-quelle"><b>Über die Themenseite hinaus</b> gehen Kapitel 2 (Fallunterscheidung mit Bedingung) und die Bruchungleichungen in Kapitel 5; beide sind auf der Seite als «Erweiterung» bezeichnet und tragen im Gesamttest zusammen 5 von 30 Punkten.</p>
        <p class="rlp-quelle">Nicht hier: Potenz-, Wurzel- und rationale Gleichungen (Teilgebiet 2.2a), Exponential- und Logarithmusgleichungen (2.2b). Auf der <a href="''' + TB + '''">Themenseite 2.2c</a> bleiben: zwei Beträge in einer Gleichung, die Gewinnzone, das numerische Lösen mit dem Rechner.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (26.12.2026, nach der Prüfung): Vorwissen 10 · K1 40 · K2 40 · K3 45 · K4 45 · K5 55 · Gesamttest 45 = 280 min
summe = 10 + sum(MINUTEN.values()) + GT_MIN
assert summe == 280, summe
assert sum(PUNKTE[t] for t in ('t1', 't2', 't3', 't4', 't5')) == 68 and PUNKTE['t0'] == 10
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen;', summe, 'min')
