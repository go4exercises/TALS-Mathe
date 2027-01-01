"""Baut leitprogramme/geometrie-grundlagen.html aus einer Kapitelbeschreibung (24.12.2026).

  python3 scripts/lp/geometrie-grundlagen/seite.py

Leitprogramm zur Themenseite GF 5.1 Geometrie: Grundlagen, im Kapitelmuster und mit dem Geometrie-Arbeitsbereich des
Leitprogramms Dreiecke. Liest Kopf (inkl. <style>) und Grundskript aus der bestehenden Seite, ersetzt Inhalt, eigenes
CSS (seite.css) und Seitenskript (seite.js) und schreibt die Seite neu. Beim ersten Lauf kommt das Gerüst aus
leitprogramme/dreiecke.html. Wiederholbar; ein vorhandener SEO-Block (von build-seo.py, mit JSON-LD) bleibt
unangetastet. Siehe README.md.
"""
import html
import json
import math
import os
import re
import sys

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegen seite.js, seite.css, geom.py
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
sys.path.insert(0, SP)
from geom import richtung, abst  # noqa: E402,F401

ZIEL = R + 'leitprogramme/geometrie-grundlagen.html'
NAME = 'Geometrie-Grundlagen'
SCHLUESSEL = 'lp-geometrie-grundlagen-'
MARKE_CSS = '\n/* ════════ Geometrie-Grundlagen'
MARKE_JS = '<script>\n/* Leitprogramm Geometrie-Grundlagen —'
# Unverlinkt bis zur Freischaltung (HOWTO-leitprogramme §13/§15): build-seo.py schreibt den Block neu, sobald die Seite
# dort eingetragen ist. Nur beim ersten Lauf gesetzt — einen vorhandenen Block (mit JSON-LD) nie überschreiben.
SEO_LEER = ('<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
            '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->')

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/dreiecke.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = alt[:a] + SEO_LEER + alt[b:]
    alt = alt.replace('<title>Leitprogramm Dreiecke</title>', '<title>Leitprogramm ' + NAME + '</title>')
    alt = alt.replace('lp-dreiecke-', SCHLUESSEL)

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Dreiecke', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
kopf = kopf.rstrip('\n') + '\n\n'
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Dreiecke —'), alt.find(MARKE_JS)) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py (seit 10.10.2026): hier nur leere FUSS-Marken; nach dem Bau
# `python3 scripts/build-seo.py` laufen lassen.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):] if '<!-- FUSS:ANFANG' in alt else alt[alt.index('<footer class="site-footer">'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->|<footer class="site-footer">.*?</footer>',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S)

CSS = open(SP + 'seite.css').read()


def dauer(name):
    """Clipzeit aus dem Drehbuch (Summe der gemessenen Szenen, ohne Nachlauf), abgerundet (HOWTO §7)."""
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


def uebung(typ, titel, bild=None):
    svg = f'<svg class="geo-mini ue-bild" role="img" aria-label="{bild}"></svg>' if bild else ''
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          {svg}
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Zahlen</button></div>
          <div class="ue-rueck" aria-live="polite"></div>
        </div>'''


def regler(sim, p, label, mn, mx, st, val, akz='grau', einheit=''):
    return (f'<div class="sl-grp akz-{akz}"><label for="{sim}-{p}"><span class="var">{label}</span></label>'
            f'<input type="range" id="{sim}-{p}" data-p="{p}" data-einheit="{einheit}" min="{mn}" max="{mx}" step="{st}" value="{val}"><span class="sl-val"></span></div>')


def bereich(nr, label, regler_):
    return f'''      <figure class="sim geo" id="sim{nr}">
        <div class="leiste" aria-live="polite"></div>
        <div class="sim-formel" data-rolle="formel" aria-live="polite"></div>
        <svg role="img" aria-label="{label}"></svg>
        <div class="g-eingabe" hidden></div>
        <div class="g-rueck" aria-live="polite"></div>
        <div class="sl-row">
          {regler_}
        </div>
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


def kapitel(n, kid, titel, zeit, ziel, clip1, sim, clip2, festhalten, uebungen, aufgaben, mehr, komp):
    ue = '\n        '.join(uebungen)
    return f'''
    <section class="kap" id="k{n}">
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-gf">GF 5.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../grundlagen/g5-1-grundlagen.html'


def fig(daten, fenster, breite=220, hoehe=150, karo=False):
    """Figur zu einer Aufgabe; daten: Liste wie in seite.js («Figuren zu den Aufgaben»)."""
    return (f'\n            <div class="mini-reihe"><svg class="geo-mini" data-fenster="{fenster}" data-breite="{breite}" data-hoehe="{hoehe}"'
            f'{" data-karo=\"ja\"" if karo else ""} data-fig="{html.escape(json.dumps(daten, ensure_ascii=False), quote=True)}"></svg></div>')


def r3(p):
    return [round(p[0], 3), round(p[1], 3)]


def pol(m, r, w):
    return (m[0] + r * math.cos(math.radians(w)), m[1] + r * math.sin(math.radians(w)))


def par_fig(al, marken, d=0, hoch=2.6):
    """Zwei Geraden g (y = 0) und h (durch Q, um d Grad gedreht), Schneidende unter al durch P und Q.
    marken: (Stelle, Text, Klasse) — Stellen p1 … p4, q1 … q4 wie in seite.js (sim1)."""
    v = hoch / 2 / math.tan(math.radians(al))
    P, Q = (3.8 - v, 0), (3.8 + v, hoch)
    W = {'p1': (P, 0, al), 'p2': (P, al, 180), 'p3': (P, 180, 180 + al), 'p4': (P, 180 + al, 360),
         'q1': (Q, d, al), 'q2': (Q, al, 180 + d), 'q3': (Q, 180 + d, 180 + al), 'q4': (Q, 180 + al, 360 + d)}
    hy = lambda x: Q[1] + (x - Q[0]) * math.tan(math.radians(d))
    dat = [['s', [-0.3, 0], [7.9, 0], 'figur-linie'], ['s', [-0.3, round(hy(-0.3), 3)], [7.9, round(hy(7.9), 3)], 'figur-linie'],
           ['s', r3(pol(P, -1.25, al)), r3(pol(Q, 1.25, al)), 'hilfe2'],
           ['t', [7.7, 0], 'g', 'seite', 0, -5], ['t', [7.7, round(hy(7.7), 3)], 'h', 'seite', 0, -5]]
    for stelle, text, cls in marken:
        m, w0, w1 = W[stelle]
        dat.append(['w', r3(m), r3(pol(m, 1, w0)), r3(pol(m, 1, w1)), text, 17, cls])
    return dat


# ------------------------------------------------------------------ Kapitel 0 · Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-gf">Vorwissen · Sek I</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Winkelarten, Rechteck, Satz des Pythagoras, Brüche kürzen und der Kreisumfang. Wenn die Winkelarten wackeln: zuerst der Clip, dann <a href="''' + TS + '''#typen">Themenseite 5.1, Winkeltypen</a>.</p>
      ''' + clipkarte('g5-1-winkelarten', 'Winkel: die Arten und wie man sie erkennt') + '''
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Spitz, recht, stumpf, gestreckt oder überstumpf? \(72°\); \(90°\); \(160°\); \(180°\); \(250°\).',
     r'<p>spitz; recht; stumpf; gestreckt; überstumpf (zwischen \(180°\) und \(360°\)).</p>', ''),
    ('0b', 2, r'Ein Rechteck ist \(8\,\text{cm}\) lang und \(5\,\text{cm}\) breit. Berechne Fläche und Umfang.',
     r'<p>\(A = 8 \cdot 5 = 40\,\text{cm}^2\); \(U = 2 \cdot (8 + 5) = 26\,\text{cm}\).</p>', ''),
    ('0c', 2, r'Ein rechtwinkliges Dreieck hat die Katheten \(6\,\text{cm}\) und \(8\,\text{cm}\). Wie lang ist die Hypotenuse?',
     r'<p>Satz des Pythagoras: \(c = \sqrt{6^2 + 8^2} = \sqrt{100} = 10\,\text{cm}\).</p><p class="komm">Den Satz brauchen die Kapitel 3 und 4 als Werkzeug. Ausführlich: <a href="dreiecke.html#k4">Leitprogramm Dreiecke, Kapitel 4</a>.</p>', ''),
    ('0d', 2, r'Kürze vollständig: \(\tfrac{48}{180}\) und \(\tfrac{210}{180}\).',
     r'<p>\(\tfrac{48}{180} = \tfrac{4}{15}\) (mit \(12\)); \(\tfrac{210}{180} = \tfrac{7}{6}\) (mit \(30\)).</p><p class="komm">Brüche mit dem Nenner \(180\) kürzt Kapitel 2 bei jedem Umrechnen.</p>', ''),
    ('0e', 2, r'Wie lang ist der Umfang eines Kreises mit dem Radius \(1\,\text{cm}\) — exakt und auf zwei Dezimalen?',
     r'<p>\(U = 2\pi r = 2\pi\,\text{cm} \approx 6.28\,\text{cm}\).</p><p class="komm">Auf diesem Umfang baut Kapitel 2 das zweite Winkelmass auf.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst den Clip oben und die verlinkte Stelle der Themenseite, dann Kapitel 1.</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1 · Winkel und Winkelpaare
sim1 = bereich(1, 'Zwei Geraden g und h, geschnitten von einer dritten Geraden unter dem Winkel alpha; acht Winkel an den beiden Schnittpunkten',
               regler('s1', 'al', 'Winkel α', 25, 155, 5, 55, 'orange', '°') + '\n          '
               + regler('s1', 'd', 'h drehen', -15, 15, 5, 0, einheit='°'))
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Winkel und Winkelpaare</div>
          <p>Ein <b>Winkel</b> hat einen <b>Scheitel</b> und zwei <b>Schenkel</b>. Seine Grösse sagt, wie weit der eine Schenkel gegen den anderen gedreht ist; in Grad: volle Drehung \(360°\).</p>
          <ul>
            <li><b>Nebenwinkel</b> liegen nebeneinander an einer Geraden: \(\alpha + \beta = 180°\).</li>
            <li><b>Scheitelwinkel</b> liegen sich an zwei sich schneidenden Geraden gegenüber: gleich gross. <b>Warum:</b> Beide ergänzen denselben Nebenwinkel zu \(180°\).</li>
            <li><b>Stufenwinkel</b> liegen an zwei Schnittpunkten an der gleichen Stelle, <b>Wechselwinkel</b> auf verschiedenen Seiten der Schneidenden zwischen den beiden Geraden. <b>An Parallelen</b> sind Stufenwinkel gleich gross, Wechselwinkel ebenso.</li>
            <li><b>Komplementwinkel</b> ergänzen sich zu \(90°\), <b>Supplementwinkel</b> zu \(180°\) — sie müssen dazu nicht nebeneinanderliegen.</li>
          </ul>
          <p>Schneidet eine Gerade zwei Parallelen, gibt es unter den acht Winkeln höchstens zwei Grössen: \(\alpha\) und \(180° - \alpha\). Bei \(\alpha = 90°\) sind alle acht gleich.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Neben- und Scheitelwinkel verwechseln: Nebenwinkel ergänzen sich, Scheitelwinkel sind gleich.</p>
          <p>Stufen- oder Wechselwinkel gleichsetzen, ohne dass die Geraden parallel sind.</p>
          <p>Komplement (\(90°\)) und Supplement (\(180°\)) vertauschen.</p>
        </div>
      </div>'''
# 1a: zwei Geraden schneiden sich in S(3.5 | 1.7) unter 38°.
S1a = (3.5, 1.7)
fig1a = [['s', [0, 1.7], [7, 1.7], 'figur-linie'], ['s', r3(pol(S1a, -3.4, 38)), r3(pol(S1a, 3.4, 38)), 'figur-linie'],
         ['w', r3(S1a), r3(pol(S1a, 1, 0)), r3(pol(S1a, 1, 38)), '38°', 30, 'w-a'],
         ['w', r3(S1a), r3(pol(S1a, 1, 38)), r3(pol(S1a, 1, 180)), 'β', 16, 'w-c'],
         ['w', r3(S1a), r3(pol(S1a, 1, 180)), r3(pol(S1a, 1, 218)), 'γ', 30, 'w-c'],
         ['w', r3(S1a), r3(pol(S1a, 1, 218)), r3(pol(S1a, 1, 360)), 'δ', 16, 'w-c']]
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 2, r'Zwei Geraden schneiden sich; ein Winkel misst \(38°\). Bestimme \(\beta\), \(\gamma\) und \(\delta\) im Bild und nenne je das Winkelpaar.',
     r'<p>\(\beta = 180° - 38° = 142°\) (Nebenwinkel); \(\gamma = 38°\) (Scheitelwinkel); \(\delta = 142°\) (Nebenwinkel von \(38°\), Scheitelwinkel von \(\beta\)).</p>',
     fig(fig1a, '-0.3,7.3,-0.9', 220, 150)),
    ('1b', 3, r'Im Bild ist \(g \parallel h\). Bestimme \(\beta\), \(\gamma\) und \(\delta\) und nenne je das Winkelpaar, das du benutzt.',
     r'<p>\(\beta = 112°\) (Stufenwinkel des gegebenen Winkels); \(\gamma = 180° - 112° = 68°\) (Nebenwinkel von \(\beta\)); \(\delta = 112°\) (Wechselwinkel des gegebenen Winkels — oder Scheitelwinkel von \(\beta\)).</p>',
     fig(par_fig(68, [('p2', '112°', 'w-a'), ('q2', 'β', 'w-c'), ('q1', 'γ', 'w-c'), ('q4', 'δ', 'w-c')]), '-0.6,8.2,-1.45', 240, 150)),
    ('1c', 2, r'(a) Wie gross sind der Komplement- und der Supplementwinkel von \(34°\)? (b) Welcher Winkel ist so gross wie sein eigener Komplementwinkel?',
     r'<p>(a) Komplementwinkel \(90° - 34° = 56°\); Supplementwinkel \(180° - 34° = 146°\). (b) \(45°\), denn \(45° + 45° = 90°\).</p>', ''),
    ('1d', 2, r'Warum sind Scheitelwinkel gleich gross? Begründe mit Nebenwinkeln.',
     r'<p>Zwei Scheitelwinkel \(\alpha\) und \(\gamma\) haben denselben Nebenwinkel \(\beta\) zwischen sich. Es gilt \(\alpha + \beta = 180°\) und \(\gamma + \beta = 180°\). Beide sind also \(180° - \beta\): \(\alpha = \gamma\).</p>', ''),
    ('1e', 3, r'Im Bild schneidet eine Gerade die Geraden \(g\) und \(h\). Gemessen wurden \(74°\) und \(104°\). Sind \(g\) und \(h\) parallel? Begründe. (Die Skizze ist nicht massstäblich.)',
     r'<p>Der Nebenwinkel von \(104°\) ist \(180° - 104° = 76°\). Er ist der Stufenwinkel des Winkels \(74°\). An Parallelen wären Stufenwinkel gleich gross; \(76° \neq 74°\), also sind \(g\) und \(h\) nicht parallel.</p><p class="komm">Dem Bild sieht man \(2°\) Unterschied nicht an. Darum rechnen, nicht messen.</p>',
     fig(par_fig(74, [('p1', '74°', 'w-a'), ('q2', '104°', 'w-a')], d=-2), '-0.6,8.2,-1.45', 240, 150)),
])
k1 = kapitel(1, 'winkelpaare', 'Winkel und Winkelpaare', 40,
             r'Du benennst Scheitel und Schenkel, erkennst Neben-, Scheitel-, Stufen- und Wechselwinkel in einer Figur, weisst, welche davon nur an Parallelen gleich gross sind, und berechnest damit Winkel — auch Komplement- und Supplementwinkel.',
             ('g5-1-lp-winkelpaare', 'Winkel und Winkelpaare'), sim1, ('g5-1-lp-kontrolle-winkelpaare', 'Kontrollfragen zu Winkelpaaren'),
             fest1, [uebung('paar-figur', 'Welcher Winkel ist es?', 'Zwei parallele Geraden mit einer Schneidenden, der Winkel alpha und drei nummerierte Winkel'), uebung('winkelpaar', 'Winkelpaare rechnen')],
             auf1, f'<a href="{TS}#typen">Themenseite 5.1, Winkeltypen und Winkelpaare</a> und <a href="{TS}#winkelpaare">die drei Winkelpaare zum Ausprobieren</a>', komp='Grundlage · kein eigener RLP-Punkt')

# ------------------------------------------------------------------ Kapitel 2 · Grad und Radiant
sim2 = bereich(2, 'Einheitskreis mit einem Winkel phi; der Bogen zum Winkel ist hervorgehoben',
               regler('s2', 'phi', 'Winkel φ', 0, 360, 15, 60, 'orange', '°'))
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Grad und Radiant</div>
          <p><b>Grad:</b> Die volle Drehung hat \(360°\). <b>Radiant</b> (Bogenmass): die Länge des Bogens, den der Winkel aus dem Kreis mit dem Radius \(1\) schneidet. Die volle Drehung ist der ganze Umfang, \(2\pi\).</p>
          <p>\[ 180° = \pi\,\text{rad} \]</p>
          <p>\[ \varphi_{\text{rad}} = \varphi_{\text{Grad}} \cdot \frac{\pi}{180°} \qquad \varphi_{\text{Grad}} = \varphi_{\text{rad}} \cdot \frac{180°}{\pi} \]</p>
          <div class="werte-huelle"><table class="werte">
            <tr><th>Grad</th><td>\(30°\)</td><td>\(45°\)</td><td>\(60°\)</td><td>\(90°\)</td><td>\(180°\)</td><td>\(270°\)</td><td>\(360°\)</td></tr>
            <tr><th>Radiant</th><td>\(\tfrac{\pi}{6}\)</td><td>\(\tfrac{\pi}{4}\)</td><td>\(\tfrac{\pi}{3}\)</td><td>\(\tfrac{\pi}{2}\)</td><td>\(\pi\)</td><td>\(\tfrac{3\pi}{2}\)</td><td>\(2\pi\)</td></tr>
          </table></div>
          <p>\(1\,\text{rad} = \tfrac{180°}{\pi} \approx 57.30°\): Der Bogen ist dann so lang wie der Radius.</p>
          <p><b>Schreibweise:</b> Mit Gradzeichen sind Grad gemeint. Ohne Zeichen — als Vielfaches von \(\pi\), als Dezimalzahl oder mit «rad» — ist es Radiant: \(30° \neq 30\).</p>
          <p><b>Gleichwertig:</b> Beide Masse beschreiben dieselbe Drehung. Alles über Winkel gilt in beiden: Nebenwinkel ergänzen sich zu \(180° = \pi\), Komplementwinkel zu \(90° = \tfrac{\pi}{2}\). Addieren und vergleichen darfst du nur im gleichen Mass.</p>
          <p>Der Taschenrechner kennt beide Masse; welches eingestellt ist, zeigt die Kopfzeile seiner Anzeige (DEG oder RAD). Gebraucht wird das ab Teilgebiet 5.3.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>\(\pi\) mit \(360°\) gleichsetzen. \(\pi\) ist der <b>gestreckte</b> Winkel, die volle Drehung ist \(2\pi\).</p>
          <p>Den Faktor verkehrt nehmen. Probe: Bis zur vollen Drehung bleibt die Zahl in Radiant unter \(6.3\).</p>
          <p>Grad und Radiant in einer Rechnung mischen: \(45° + \tfrac{\pi}{3}\) zuerst in ein Mass bringen.</p>
        </div>
      </div>'''
# 2e: Nebenwinkel an einer Geraden, Scheitel (3.5 | 0.4), der gegebene Winkel 4π/9 = 80°.
S2e = (3.5, 0.4)
fig2e = [['s', [0.2, 0.4], [6.8, 0.4], 'figur-linie'], ['s', r3(S2e), r3(pol(S2e, 3.1, 80)), 'figur-linie'],
         ['w', r3(S2e), r3(pol(S2e, 1, 0)), r3(pol(S2e, 1, 80)), '4π/9', 26, 'w-a'],
         ['w', r3(S2e), r3(pol(S2e, 1, 80)), r3(pol(S2e, 1, 180)), 'φ', 24, 'w-b']]
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Schreib in Radiant, als gekürztes Vielfaches von \(\pi\): \(20°\); \(150°\); \(252°\).',
     r'<p>\(20° = \tfrac{20}{180}\,\pi = \tfrac{\pi}{9}\); \(150° = \tfrac{150}{180}\,\pi = \tfrac{5\pi}{6}\); \(252° = \tfrac{252}{180}\,\pi = \tfrac{7\pi}{5}\).</p>', ''),
    ('2b', 3, r'Schreib in Grad: \(\tfrac{3\pi}{10}\); \(\tfrac{5\pi}{4}\); \(1.2\,\text{rad}\) (zwei Dezimalen).',
     r'<p>\(\tfrac{3\pi}{10} = \tfrac{3 \cdot 180°}{10} = 54°\); \(\tfrac{5\pi}{4} = \tfrac{5 \cdot 180°}{4} = 225°\); \(1.2 \cdot \tfrac{180°}{\pi} \approx 68.75°\).</p>', ''),
    ('2c', 2, r'Ordne der Grösse nach: \(2\,\text{rad}\); \(110°\); \(\tfrac{3\pi}{5}\).',
     r'<p>Alles in Grad: \(2\,\text{rad} \approx 114.59°\); \(\tfrac{3\pi}{5} = 108°\). Also \(\tfrac{3\pi}{5} \lt 110° \lt 2\,\text{rad}\).</p><p class="komm">Wer nur die Zahlen \(2\), \(110\) und \(1.88\) vergleicht, vergleicht verschiedene Masse.</p>', ''),
    ('2d', 2, r'Warum entspricht \(180°\) genau \(\pi\,\text{rad}\)? Begründe am Kreis mit dem Radius \(1\).',
     r'<p>Radiant misst die Länge des Bogens auf dem Kreis mit dem Radius \(1\). Sein ganzer Umfang ist \(2\pi \cdot 1 = 2\pi\); das gehört zur vollen Drehung \(360°\). Zum gestreckten Winkel \(180°\) gehört der halbe Umfang: \(\pi\).</p>', ''),
    ('2e', 2, r'Im Bild liegen zwei Winkel an einer Geraden. Der eine misst \(\tfrac{4\pi}{9}\). Wie gross ist \(\varphi\) — in Radiant und in Grad?',
     r'<p>Nebenwinkel ergänzen sich zu \(\pi\): \(\varphi = \pi - \tfrac{4\pi}{9} = \tfrac{5\pi}{9}\). In Grad: \(\tfrac{5 \cdot 180°}{9} = 100°\) (Probe: \(\tfrac{4\pi}{9} = 80°\), und \(80° + 100° = 180°\)).</p>',
     fig(fig2e, '-0.2,7.2,-0.5', 220, 125)),
])
k2 = kapitel(2, 'grad-radiant', 'Grad und Radiant', 45,
             r'Du erklärst den Radiant als Bogenlänge am Kreis mit dem Radius \(1\), rechnest zwischen Grad und Radiant um — exakt als Vielfaches von \(\pi\) und gerundet — und rechnest und vergleichst Winkel, die in verschiedenen Massen gegeben sind.',
             ('g5-1-lp-radiant', 'Grad und Radiant'), sim2, ('g5-1-lp-kontrolle-radiant', 'Kontrollfragen zu Grad und Radiant'),
             fest2, [uebung('in-radiant', 'Von Grad zu Radiant'), uebung('in-grad', 'Von Radiant zu Grad'), uebung('winkel-mischen', 'Zwei Masse, eine Rechnung')],
             auf2, f'<a href="{TS}#definition">Themenseite 5.1, Definitionen</a> (mit Bogenminuten und Bogensekunden), <a href="{TS}#darstellungen">Tabelle der Standardwinkel</a> und <a href="{TS}#trainer">Zufallswinkel-Trainer</a>', komp='K2')

# ------------------------------------------------------------------ Kapitel 3 · Vom Text zur Skizze
sim3 = bereich(3, 'Skizze zu einer Textaufgabe: der Weg eines Boots mit Drehwinkel, in späteren Aufgaben zwei Masten mit einem Seil',
               regler('s3', 'de', 'Drehwinkel δ', 30, 150, 5, 60, 'orange', '°'))
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Skizzieren in vier Schritten</div>
          <ol>
            <li><b>Lesen:</b> Gegebenes und Gesuchtes herausschreiben, mit Einheit.</li>
            <li><b>Skizzieren:</b> gross und von Hand. Die Skizze muss nicht massstäblich sein — aber was der Text festlegt, gibt sie treu wieder: die <b>Lage</b> (was woran stösst, welche Seite welchem Winkel gegenüberliegt), die <b>Reihenfolge</b> der Punkte, <b>rechte Winkel</b> und Parallelen. Einen gegebenen Winkel zeichnest du deutlich so, wie er ist: spitz als spitz, stumpf als stumpf.</li>
            <li><b>Beschriften:</b> jede Angabe an ihre Stelle, das Gesuchte mit einem Buchstaben oder Fragezeichen, rechte Winkel markieren.</li>
            <li><b>Prüfen:</b> Ist jede Angabe des Texts in der Skizze? Und nach dem Rechnen: Passt das Resultat zur Skizze? (Kapitel 4)</li>
          </ol>
          <p>Ablesen darfst du aus der Skizze nur, was du nach dem Text hineingelegt hast. Längen und Winkel, die der Text nicht nennt, hat sie zufällig so — sie werden gerechnet, nicht gemessen.</p>
          <p><b>Hilfslinien</b> machen aus der Figur ein rechtwinkliges Dreieck: die Waagrechte oder Senkrechte durch einen Punkt (zwei Masten: Kathete ist der Höhen<b>unterschied</b>), die Höhe im gleichschenkligen Dreieck (sie halbiert die Basis), die Verlängerung eines Wegstücks.</p>
          <p><b>Drehwinkel:</b> Wer um \(\delta\) abbiegt, dreht gegenüber der bisherigen Richtung. Im Dreieck aus Start, Wendepunkt und Ziel liegt am Wendepunkt der Nebenwinkel \(180° - \delta\).</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Eine Angabe an die falsche Seite schreiben, zum Beispiel die Länge der Leiter an die Wand.</p>
          <p>Den Drehwinkel als Winkel im Dreieck eintragen.</p>
          <p>Mit der ganzen Höhe statt mit dem Höhenunterschied rechnen.</p>
          <p>Längen oder Winkel aus einer Skizze abmessen, die nicht massstäblich ist.</p>
        </div>
      </div>'''
# 3a (Lösung): Mast 12 m, Pflock 3.5 m vom Fuss — Skizze bewusst nicht massstäblich: Boden 2.2, Mast 4.2 Einheiten.
fig3a = [['s', [0.2, 0], [5.2, 0], 'boden'], ['s', [3.6, 0], [3.6, 4.2], 'mast'], ['s', [1.4, 0], [3.6, 4.2], 'loes-linie'], ['r', [3.6, 0], [-1, 0], [0, 1]],
         ['t', [2.5, 0], '3.5 m', 'mass', 0, 13], ['t', [3.6, 2.1], '12 m', 'mass', 7, 4, 'start'], ['t', [2.5, 2.1], 's = ?', 'mass gesucht', -8, 0, 'end']]
# 3b (Lösung): 8 km nach Osten, Drehung um 50° nach links, 5 km. Massstab 0.5.
K3b = (4.5, 0.5)
Z3b = pol(K3b, 2.5, 50)
fig3b = [['s', [0.5, 0.5], list(K3b), 'weg'], ['s', list(K3b), r3(Z3b), 'weg'], ['s', list(K3b), [6.9, 0.5], 'verlaengerung'], ['s', [0.5, 0.5], r3(Z3b), 'loes-linie'],
         ['w', list(K3b), [6, 0.5], r3(Z3b), '50°', 24, 'w-a'], ['w', list(K3b), r3(Z3b), [0.5, 0.5], '130°', 13, 'w-c'],
         ['p', [0.5, 0.5]], ['p', list(K3b)], ['p', r3(Z3b)],
         ['t', [0.5, 0.5], 'Start', 'ecke', 0, 14], ['t', list(K3b), 'K', 'ecke', 0, 14], ['t', r3(Z3b), 'Ziel', 'ecke', 0, -7],
         ['t', [2.5, 0.5], '8 km', 'mass', 0, 13], ['t', r3(pol(K3b, 1.35, 50)), '5 km', 'mass', 8, 6, 'start'], ['t', [2.9, 1.55], 'd', 'mass gesucht', 0, -4]]
# 3c: Giebel 9 m breit, 2.4 m hoch. Massstab 0.7.
G3c = [[0.5, 0.4], [6.8, 0.4], [3.65, 2.08]]
fig3c = [['v', G3c], ['t', [3.65, 0.4], '9 m', 'mass', 0, 13], ['t', [5.3, 1.3], 's = ?', 'mass gesucht', 4, -5, 'start']]
fig3cL = [['v', G3c], ['s', [3.65, 0.4], [3.65, 2.08], 'hilfe'], ['r', [3.65, 0.4], [1, 0], [0, 1]],
          ['t', [5.2, 0.4], '4.5 m', 'mass', 0, 13], ['t', [3.65, 1.15], '2.4 m', 'mass', -6, 4, 'end'], ['t', [5.3, 1.3], 's', 'mass gesucht', 4, -5, 'start']]
# 3e: fehlerhafte Skizze zur Leiter (6 m lang, Fuss 2 m von der Wand): «6 m» steht an der Wand.
fig3e = [['s', [0.3, 0.4], [5.6, 0.4], 'boden'], ['s', [4.4, 0.4], [4.4, 4.3], 'mast'], ['s', [2.2, 0.4], [4.4, 3.9], 'figur-linie'], ['r', [4.4, 0.4], [-1, 0], [0, 1]],
         ['t', [3.3, 0.4], '2 m', 'mass', 0, 13], ['t', [4.4, 2.2], '6 m', 'mass', 7, 4, 'start'], ['t', [3.2, 2.2], 'h = ?', 'mass gesucht', -8, 0, 'end']]
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Ein Seil führt von einem Pflock im Boden zu einem senkrechten Mast und ist dort in \(12\,\text{m}\) Höhe befestigt. Der Pflock steckt \(3.5\,\text{m}\) vom Mastfuss entfernt. Skizziere, beschrifte und berechne die Länge des Seils.',
     r'<p>Mast und Boden bilden den rechten Winkel, das Seil ist die Hypotenuse: \(s = \sqrt{12^2 + 3.5^2} = \sqrt{156.25} = 12.5\,\text{m}\).</p>' + fig(fig3a, '-0.4,5.8,-0.8', 190, 165)
     + r'<p class="komm">Die Skizze ist nicht massstäblich — sie muss nur zeigen, welche Angabe wohin gehört.</p>', ''),
    ('3b', 3, r'Ein Schiff fährt \(8\,\text{km}\) nach Osten, dreht um \(50°\) nach links und fährt \(5\,\text{km}\) weiter. Skizziere den Weg mit der Luftlinie vom Start zum Ziel. Wo liegt der Winkel \(50°\)? Wie gross ist der Winkel im Dreieck am Wendepunkt?',
     r'<p>Der Drehwinkel \(50°\) liegt zwischen der Verlängerung des ersten Wegstücks und dem zweiten Wegstück. Im Dreieck liegt am Wendepunkt \(K\) sein Nebenwinkel: \(180° - 50° = 130°\).</p>' + fig(fig3b, '-0.3,7.3,-0.5', 230, 120)
     + r'<p class="komm">Die Luftlinie \(d\) ist hier nur eingezeichnet. Berechnen lässt sie sich mit den Mitteln von Teilgebiet 5.3.</p>', ''),
    ('3c', 2, r'Der Giebel im Bild hat die Form eines gleichschenkligen Dreiecks, \(9\,\text{m}\) breit und \(2.4\,\text{m}\) hoch. Gesucht ist die Länge \(s\) einer Dachschräge. Welche Hilfslinie zeichnest du ein? Beschrifte die Katheten und berechne \(s\).',
     r'<p>Die Höhe in der Mitte: Sie halbiert die Breite und steht senkrecht darauf. Katheten \(4.5\,\text{m}\) und \(2.4\,\text{m}\): \(s = \sqrt{4.5^2 + 2.4^2} = \sqrt{26.01} = 5.1\,\text{m}\).</p>' + fig(fig3cL, '-0.1,7.4,-0.5', 230, 105),
     fig(fig3c, '-0.1,7.4,-0.5', 230, 105)),
    ('3d', 2, r'Warum darf eine Skizze unmassstäblich sein — und was muss in ihr trotzdem stimmen?',
     r'<p>Gerechnet wird mit den Zahlen, nicht mit gemessenen Längen der Zeichnung; die Skizze zeigt nur, wie die Grössen zusammenhängen. Stimmen muss darum, was der Text festlegt: die Lage und die Reihenfolge der Punkte, welche Linien senkrecht oder parallel sind, welche Seite welchem Winkel gegenüberliegt, ob ein gegebener Winkel spitz oder stumpf ist — und dass jede Angabe an der richtigen Stelle steht.</p><p class="komm">Was der Text nicht festlegt (eine gesuchte Länge, ein gesuchter Winkel), zeigt die Skizze nur ungefähr. Daraus darfst du nichts ablesen.</p>', ''),
    ('3e', 2, r'Text: «Eine \(6\,\text{m}\) lange Leiter lehnt an einer senkrechten Wand, ihr Fuss steht \(2\,\text{m}\) von der Wand entfernt. Wie hoch reicht sie?» Dazu die Skizze im Bild. Was ist falsch beschriftet? Korrigiere und berechne.',
     r'<p>\(6\,\text{m}\) ist die Länge der Leiter und gehört an die schräge Seite; die senkrechte Seite ist die gesuchte Höhe. \(h = \sqrt{6^2 - 2^2} = \sqrt{32} \approx 5.66\,\text{m}\).</p><p class="komm">Mit der falschen Skizze käme für die Leiter \(\sqrt{6^2 + 2^2} \approx 6.32\,\text{m}\) heraus — länger, als sie laut Text ist.</p>',
     fig(fig3e, '-0.3,6.3,-0.6', 180, 150)),
])
k3 = kapitel(3, 'skizze', 'Vom Text zur Skizze', 40,
             r'Du übersetzt eine Aufgabe in vier Schritten in eine beschriftete Skizze, setzt jede Angabe an ihre Stelle — auch Drehwinkel — und findest die Hilfslinie, die ein rechtwinkliges Dreieck erzeugt.',
             ('g5-1-lp-skizze', 'Vom Text zur Skizze'), sim3, ('g5-1-lp-kontrolle-skizze', 'Kontrollfragen zur Skizze'),
             fest3, [uebung('skizze-seite', 'Welche Seite ist es?', 'Skizze eines rechtwinkligen Dreiecks über dem Boden mit drei nummerierten Seiten'), uebung('skizze-groesse', 'Was gehört in die Skizze?')],
             auf3, f'<a href="{TS}#theorie">Themenseite 5.1, Skizzieren als Workflow</a> und <a href="{TS}#skizzen-vergleich">zwei Skizzen zur selben Aufgabe</a>', komp='K1 visualisieren')

# ------------------------------------------------------------------ Kapitel 4 · Plausibilität prüfen
sim4 = bereich(4, 'Weg aus zwei Stücken mit Drehwinkel delta, die Luftlinie vom Start zum Ziel und ein Zahlenstrahl mit ihren Schranken',
               regler('s4', 'de', 'Drehwinkel δ', 0, 180, 15, 60, 'orange', '°') + '\n          '
               + regler('s4', 'b', 'Wegstück b', 1.5, 6, 0.5, 3, 'blau', ' km'))
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Drei Fragen an jedes Resultat</div>
          <ul>
            <li><b>Grössenordnung:</b> Überschlag mit runden Zahlen. Stimmen Stellenzahl und Einheit?</li>
            <li><b>Schranken:</b> Zwischen welchen Werten muss das Resultat liegen? Der direkte Weg ist kürzer als jeder Umweg: Für zwei Wegstücke \(a \geq b\) und die Luftlinie \(d\) gilt
              \[ a - b \leq d \leq a + b \]
              Im rechtwinkligen Dreieck ist die Hypotenuse länger als jede Kathete und kürzer als beide zusammen.</li>
            <li><b>Spezialfall:</b> Ein Fall, dessen Ergebnis du ohne Rechnung kennst — geradeaus weiter (\(d = a + b\)), Kehrtwende (\(d = a - b\)). Liefert deine Rechnung dort das Bekannte?</li>
          </ul>
          <p><b>Winkel:</b> Steht fest, ob ein Winkel spitz oder stumpf ist, muss das Resultat dazu passen. Fest steht es, wenn die Aufgabe es sagt oder die Figur es erzwingt: Im rechtwinkligen Dreieck sind die beiden anderen Winkel immer spitz. Steht kein Gradzeichen da, kann es Radiant sein: \(1.05\,\text{rad}\) sind rund \(60°\).</p>
          <p>Die Probe findet grobe Fehler: vertauschte Seiten, eine vergessene Wurzel, ein verrutschter Dezimalpunkt, das falsche Winkelmass. <b>Plausibel heisst noch nicht richtig.</b> Umgekehrt: Verletzt ein Resultat eine Schranke oder die Grössenordnung, ist es sicher falsch. Widerspricht es nur dem Aussehen einer unmassstäblichen Skizze, ist noch nichts entschieden — dann Rechnung <b>und</b> Skizze prüfen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Das Resultat des Rechners ungeprüft abschreiben.</p>
          <p>Ein plausibles Resultat für bewiesen halten.</p>
          <p>Eine Kathete, die länger ist als die Hypotenuse, nicht bemerken.</p>
          <p>Aus einer unmassstäblichen Skizze ablesen, was der Text nicht festlegt.</p>
        </div>
      </div>'''
# 4e: Dreieck mit stumpfem Winkel φ bei B (ca. 126°): A(0.4 | 0.4), B(4 | 0.4), C = B + 2.6 (cos 54°, sin 54°).
C4e = pol((4, 0.4), 2.6, 54)
fig4e = [['v', [[0.4, 0.4], [4, 0.4], r3(C4e)]], ['w', [4, 0.4], r3(C4e), [0.4, 0.4], 'φ', 17, 'w-a']]
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 3, r'Ein Rechteck ist \(20\,\text{m}\) breit und \(21\,\text{m}\) lang. Für die Diagonale liegen drei Resultate vor: \(19\,\text{m}\), \(29\,\text{m}\), \(41\,\text{m}\). Welche sind unmöglich, und warum? Prüf das verbleibende mit einer Rechnung.',
     r'<p>\(19\,\text{m}\) ist kürzer als die Seite \(21\,\text{m}\); die Diagonale ist aber Hypotenuse, also länger als jede Seite. \(41\,\text{m} = 20 + 21\) ist der Umweg über zwei Seiten, die Diagonale ist kürzer. Bleibt \(29\,\text{m}\): \(\sqrt{20^2 + 21^2} = \sqrt{841} = 29\). ✓</p>', ''),
    ('4b', 3, r'Eine Drohne fliegt \(7\,\text{km}\) geradeaus, ändert die Richtung und fliegt \(4\,\text{km}\) weiter. Zwischen welchen Werten liegt ihre Entfernung vom Start? Bei welchem Drehwinkel wird die untere, bei welchem die obere Schranke erreicht?',
     r'<p>\(7 - 4 = 3\,\text{km} \leq d \leq 7 + 4 = 11\,\text{km}\). Obere Schranke bei \(0°\) (geradeaus weiter), untere bei \(180°\) (Kehrtwende).</p>', ''),
    ('4c', 2, r'Ein quadratischer Platz hat die Seitenlänge \(98\,\text{m}\). Für die Diagonale rechnet Lea \(138.6\,\text{m}\), Tim \(1386\,\text{m}\) und Mia \(13.86\,\text{m}\). Entscheide mit einem Überschlag, ohne Wurzel.',
     r'<p>Die Diagonale ist länger als eine Seite (rund \(100\,\text{m}\)) und kürzer als zwei Seiten zusammen (rund \(200\,\text{m}\)). Nur \(138.6\,\text{m}\) liegt dazwischen; die beiden anderen Resultate haben den Dezimalpunkt an der falschen Stelle.</p>', ''),
    ('4d', 2, r'Für die Höhe \(h\) eines gleichseitigen Dreiecks mit der Seite \(s\) stehen zwei Formeln im Raum: \(h \approx 0.87\,s\) und \(h \approx 1.73\,s\). Warum kann eine davon nicht stimmen? Begründe ohne Rechnung.',
     r'<p>Die Höhe ist die Kathete eines rechtwinkligen Dreiecks, dessen Hypotenuse die Seite \(s\) ist (Skizze: Höhe von der Spitze auf die Grundseite). Eine Kathete ist kürzer als die Hypotenuse, also \(h \lt s\). \(1.73\,s\) ist grösser als \(s\) und scheidet aus.</p><p class="komm">Damit ist \(0.87\,s\) nicht bewiesen, nur nicht widerlegt.</p>', ''),
    ('4e', 2, r'Der Winkel \(\varphi\) im Bild ist laut Aufgabe stumpf. Kim berechnet ihn und erhält \(2.2\). Sie stutzt: «Das ist doch viel zu klein!» Liegt ein Fehler vor?',
     r'<p>Nicht unbedingt: Ohne Gradzeichen kann das Resultat in Radiant stehen. \(2.2\,\text{rad} = 2.2 \cdot \tfrac{180°}{\pi} \approx 126.05°\) — ein stumpfer Winkel, wie verlangt. \(2.2°\) dagegen wäre sicher falsch.</p>',
     fig(fig4e, '-0.2,6.4,-0.4', 200, 100)),
])
k4 = kapitel(4, 'plausibel', 'Plausibilität prüfen', 40,
             r'Du prüfst ein Resultat mit drei Fragen — Grössenordnung, Schranken, Spezialfall — und an der Skizze, erkennst unmögliche Resultate ohne Nachrechnen, weisst, was eine Skizze beweist und was nicht, und dass plausibel noch nicht richtig heisst.',
             ('g5-1-lp-plausibel', 'Plausibilität prüfen'), sim4, ('g5-1-lp-kontrolle-plausibel', 'Kontrollfragen zur Plausibilität'),
             fest4, [uebung('plausibel', 'Welches Resultat ist plausibel?'), uebung('schranken', 'Schranken angeben')],
             auf4, f'<a href="{TS}#theorie">Themenseite 5.1, Plausibilitätsprüfung — drei Strategien</a> und <a href="{TS}#plausi-widget">Hypotenuse zwischen zwei Schranken</a>', komp='K1 Plausibilität')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/geometrie-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-gf">GF 5.1 · Kapitel 1–4</span><span class="zeit">≈ 30 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Skizze und Rechenweg; Taschenrechner erlaubt.<br>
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
            <tr><td>17 – 21 P</td><td>Das schwächste Kapitel nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>11 – 16 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 10 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 1 und 2; G4 → 3 (Teile (c) und (d) mit 4); G5 → 3 (Vergleich in (c) mit 4); G6 → 4 (Umrechnung in (c) mit 2)</p>
          <p>🎯 <a href="../kompetenzen.html#tg-g5-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/geometrie-grundlagen.html">Lernpfad 5.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>

    <section class="kap" id="weiter">
      <h2 id="weiter-titel">Weiter</h2>
      <p>Als Nächstes: <a href="dreiecke.html">Leitprogramm Dreiecke</a> (Themenseite 5.2a) — Winkelsumme, besondere Linien, Fläche und der Satz des Pythagoras von Grund auf. Die Winkelpaare aus Kapitel 1 tragen dort den Beweis der Winkelsumme.</p>
      <p>Nicht in diesem Leitprogramm, sondern auf der <a href="{TS}">Themenseite 5.1</a>: <a href="{TS}#definition">Bogenminuten und Bogensekunden</a>, der <a href="{TS}#klassifikator">Winkel-Klassifikator</a> zu den Winkelarten und die Vertiefungsaufgabe mit ähnlichen Dreiecken (<a href="{TS}#aufgaben">Aufgabe A7</a>). Bogenlänge und Sektor bei beliebigem Radius: <a href="kreis-kreisteile.html">Leitprogramm Kreis und Kreisteile</a> (5.2c). Sinus und Cosinus am Einheitskreis, in Grad und Radiant: <a href="einheitskreis.html">Leitprogramm Einheitskreis</a> (5.4).</p>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Geometrie-Grundlagen, Version 1.0 (24.12.2026). Gebaut aus scripts/lp/geometrie-grundlagen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Bauweise wie das Leitprogramm Dreiecke
     (Geometrie-Arbeitsbereich).

     RLP-BM 2030, Grundlagenfach, Lerngebiet 5 Geometrie, Teilgebiet 5.1 Grundlagen (gedruckte Seite 43), wörtlich wie in
     der Box der Themenseite:
       K1  Aufgabenstellungen mit Skizzen visualisieren und diese zur Abschätzung der Plausibilität des berechneten
           Resultats verwenden
       K2  Grad und Radiant gleichwertig als Winkelmass einsetzen
     Kein Vermerk «auch ohne Hilfsmittel»: Taschenrechner erlaubt.

     a) Kompetenzmatrix (Teilkompetenz | ohne HM? | Kapitel | Arbeitsbereich/Übung | Kapitelaufgaben | Gesamttest):
       K1 Aufgabenstellung mit einer Skizze visualisieren (Lage, Beschriftung) | nein | 3 | sim3 A1–A4, skizze-seite | 3a, 3b, 3d, 3e | G4(a), G5(a)
       K1 Hilfslinie finden, Grössen der Skizze bestimmen (Drehwinkel, Höhenunterschied) | nein | 3 | sim3 A2–A7, skizze-groesse | 3b, 3c | G4(a), G4(b), G5
       K1 Plausibilität: Schranken | nein | 4 | sim4 A1–A7, plausibel, schranken | 4a, 4b, 4d | G4(c), G4(d), G5(c), G6(b)
       K1 Plausibilität: Grössenordnung, Spezialfall, Abgleich mit der Skizze | nein | 4 | sim4 A2–A4, plausibel | 4b, 4c, 4e | G6(a), G6(c), G4(d) «plausibel ≠ richtig»
       K2 Radiant als Bogenlänge erklären, 180° = π | nein | 2 | sim2 A1, A2, A7 | 2d | G2(d)
       K2 umrechnen Grad ↔ Radiant, exakt und gerundet | nein | 2 | sim2 A3–A9, in-radiant, in-grad | 2a, 2b | G2
       K2 «gleichwertig einsetzen»: in beiden Massen rechnen und vergleichen | nein | 2 | sim2 A6, winkel-mischen | 2c, 2e | G2(d), G2(e), G3, G6(c)
       Grundlage (kein eigener RLP-Punkt; Lernziel der Themenseite, getragen von K1 und K2): Winkel, Neben-, Scheitel-,
          Stufen- und Wechselwinkel, Komplement und Supplement | nein | 1 | sim1, paar-figur, winkelpaar | 1a–1e | G1 (a: Winkelpaare, b: Komplement, c: nur an Parallelen), G3
     Kein Kapitelziel ohne Gesamttestaufgabe. Kapitel 1 steht unter keiner eigenen Kompetenz des Rahmenlehrplans: Die
     Themenseite führt die Winkelpaare als Lernziel («Ich kann Winkeltypen und Winkelpaare benennen»), Skizzen mit
     Winkeln (K1) und das Rechnen in zwei Winkelmassen (K2) brauchen sie, und das Leitprogramm Dreiecke setzt sie voraus.
     Der Satz des Pythagoras gehört zu 5.2a; hier ist er Vorwissen aus der Sekundarstufe I (Vortest 0c) und Werkzeug in
     den Kapiteln 3 und 4, wie auf der Themenseite 5.1 (Leiter, Schranken der Hypotenuse).

     b) Planungstabelle (Kapitel | Lernziel | Clips | Erkundung | Beispiel (Quelle) | Häufiger Fehler | min):
       0 Vorwissen    | Winkelarten, Rechteck, Pythagoras, kürzen, Kreisumfang | g5-1-winkelarten | — | — | — | 10
       1 Winkelpaare  | Neben-, Scheitel-, Stufen-, Wechselwinkel; Komplement, Supplement | g5-1-lp-winkelpaare,
                        -kontrolle-winkelpaare | sim1 (α, h drehen) | α = 55° (eigenes) | Neben-/Scheitelwinkel,
                        ohne Parallelität gleichsetzen | 40
       2 Grad/Radiant | Radiant als Bogen, umrechnen, gemischt rechnen | g5-1-lp-radiant, -kontrolle-radiant | sim2 (φ) |
                        75° = 5π/12 und 2π/3 = 120° (Themenseite, Beispiele) | π = 360°, Faktor verkehrt, mischen | 45
       3 Skizze       | vier Schritte, Beschriften, Drehwinkel (Clip: 110°), Hilfslinie | g5-1-lp-skizze, -kontrolle-skizze | sim3
                        (Boot mit δ; zwei Masten) | Leiter 5 m / 3 m (Themenseite, Workflow) | Angabe an falscher Seite,
                        Drehwinkel als Innenwinkel, ganze Höhe | 40
       4 Plausibel    | Grössenordnung, Schranken, Spezialfall | g5-1-lp-plausibel, -kontrolle-plausibel | sim4 (δ, b;
                        Zahlenstrahl) | Wegstücke 5 km und 2 km (eigenes) | ungeprüft übernehmen, plausibel = richtig | 40
       Gesamttest 30. Summe 205 min ≈ 4.6 Lektionen (vier Kapitel zu je knapp einer Lektion, dazu Vorwissen und Gesamttest).
     Feste Aufgaben und Sperrliste der Übungen: scripts/lp/geometrie-grundlagen/README.md, seite.js (SPERRE).

     c) Kern: alles oben. Bewusst weggelassen (→ Themenseite 5.1): Bogenminuten und Bogensekunden; das Klassifizieren der
        Winkelarten als eigenes Kapitel (Vorwissen, Clip g5-1-winkelarten); die Vertiefungsaufgabe A7 (ähnliche Dreiecke,
        gehört zu 5.2d); orientierte Winkel. Bogenlänge b = r·φ bei beliebigem Radius und Sektor: Leitprogramm Kreis und
        Kreisteile (5.2c). Sinus und Cosinus in beiden Winkelmassen, Rechnermodus beim Rechnen: 5.3 und 5.4.

     d) Konventionen wie auf der Themenseite: 180° = π rad; Umrechnungsfaktoren π/180° und 180°/π; «Radiant» für das
        Mass, Vielfache von π ohne Einheit, Dezimalwerte mit «rad»; Neben-, Scheitel-, Stufen-, Wechselwinkel,
        Komplement- und Supplementwinkel; Workflow Lesen – Skizzieren – Beschriften – Prüfen; Plausibilität mit
        Grössenordnung, Schranken, Spezialfall. Abweichungen und Ungenauigkeiten der Themenseite (gemeldet, nicht
        übernommen): Sie schreibt «Bogenmass» und «Radiant» nebeneinander — hier durchgehend «Radiant» (Wortlaut des
        Rahmenlehrplans), «Bogenmass» einmal als Zweitname; Radiant-Werte auf drei bis vier Dezimalen (1.309, 0.6109) —
        hier zwei Dezimalen wie in allen Leitprogrammen, in der Zeile des Arbeitsbereichs drei. Die Themenseite verlangt
        in A7 ähnliche Dreiecke, die erst 5.2d einführt.

     Rechnerangabe: Einzige Aussage zum TI-30X Pro MathPrint ist «die Kopfzeile der Anzeige zeigt DEG oder RAD» (Festhalten
     Kapitel 2, Clips Radiant und Plausibilität). Beleg: die Rechnerclips clips/g1-4-ti30x-modus.json und
     clips/g5-4-gradmass-bogenmass.json (dort an der TI-Hilfe nachgeschlagen). Was der Rechner bei einer Rechnung anzeigt,
     behauptet das Leitprogramm nirgends.

     Farben: Figur blau, Hilfslinie und der Winkel, um den es geht, orange, Gesuchtes und Ergebnis grün, Fehler rot.
     Muster je Kapitel: ① Einführungsclip → ② Geometrie-Arbeitsbereich mit Aufgabenleiste → ③ Kontrollclip mit Fragen →
     Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/geometrie-grundlagen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Geometrie: Grundlagen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Vier Kapitel zu je einer Lektion, dazu Vorwissen und Gesamttest.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Grundlagenfach 5.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Winkelpaare</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Grad und Radiant</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Vom Text zur Skizze</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Plausibilität</span></a></li>
    </ol>
    <p class="lekt">Abschluss</p>
    <ol>
      <li><a href="#gesamttest"><span class="nr">✓</span><span>Gesamttest</span></a></li>
    </ol>
    <div class="fortschritt">
      <div class="balken"><i id="balken-fuellung"></i></div>
      <p id="fortschritt-text">0 von 5 Aufgabenblöcken bearbeitet</p>
      <button type="button" id="fortschritt-reset">zurücksetzen</button>
    </div>
  </nav>

  <main class="inhalt">

    <div class="duo">
      <details class="anleitung">
        <summary><h2 id="so-arbeitest-du">So arbeitest du</h2></summary>
        <ol>
          <li><b>① Clip</b> anschauen.</li>
          <li><b>② Tüfteln:</b> Im Arbeitsbereich veränderst du die Figur, tippst Winkel und Linien an und gibst Ergebnisse ein — er zeigt ✓, wenn es stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, mit Skizze, dann Lösung aufklappen und abhaken.</li>
        </ol>
        <p>Taschenrechner erlaubt. Winkel in Grad mit Gradzeichen, in Radiant als Vielfaches von \\(\\pi\\) oder als Dezimalzahl; gerundet wird auf zwei Dezimalen, Zwischenresultate ungerundet weiterverwenden.</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Grundlagenfach, Teilgebiet 5.1 — Taschenrechner erlaubt:</p>
        <ul>
          <li><b>K1</b> Aufgabenstellungen mit Skizzen visualisieren und diese zur Abschätzung der Plausibilität des berechneten Resultats verwenden — Kapitel 3 (visualisieren) und Kapitel 4 (Plausibilität)</li>
          <li><b>K2</b> Grad und Radiant gleichwertig als Winkelmass einsetzen — Kapitel 2</li>
        </ul>
        <p class="rlp-quelle">Kapitel 1 (Winkel und Winkelpaare) steht unter keinem eigenen Punkt des Rahmenlehrplans: Es legt die Grundlage, auf der beide Kompetenzen und das Teilgebiet 5.2 aufbauen; Stufen- und Wechselwinkel braucht erst 5.2 (Winkelsumme). Der Satz des Pythagoras ist hier Vorwissen und Werkzeug; eingeführt wird er im <a href="dreiecke.html">Leitprogramm Dreiecke</a> (5.2a). Bogenminuten und Bogensekunden: <a href="''' + TS + '''#definition">Themenseite 5.1</a>.</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Geometrie: Grundlagen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (24.12.2026), geschätzt aus den Teilen: Vorwissen 10 · K1 40 · K2 45 · K3 40 · K4 40 · Gesamttest 30 = 205 min
body = oben + k0 + k1 + k2 + k3 + k4 + gt + unten
# Satzzeichen nach einer Formel nicht allein auf die nächste Zeile umbrechen lassen (360 px): Formel und Zeichen zusammenhalten.
body = re.sub(r'(\\\((?:(?!\\\)).)*\\\))([.,;:?!»)]+)(?=[\s<])', r'<span class="nb">\1\2</span>', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
