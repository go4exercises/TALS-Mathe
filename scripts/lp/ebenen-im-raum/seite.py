"""Baut leitprogramme/ebenen-im-raum.html aus einer Kapitelbeschreibung (27.12.2026).

  python3 scripts/lp/ebenen-im-raum/seite.py

Leitprogramm zur Themenseite SP 4.3d Vektorgeometrie: Ebenen (Ergänzung TALS, nicht Teil des RLP-BM 2030), im
Kapitelmuster und mit dem Arbeitsbereich des Leitprogramms Raumgeometrie-Grundlagen (SP 4.1). Liest Kopf (inkl. <style>)
und Grundskript aus der bestehenden Seite, ersetzt Inhalt, eigenes CSS (seite.css) und Seitenskript (seite.js) und
schreibt die Seite neu. Beim ersten Lauf kommt das Gerüst aus leitprogramme/raumgeometrie-grundlagen.html. Wiederholbar;
ein vorhandener SEO-Block (von build-seo.py, mit JSON-LD) bleibt unangetastet. Raumbilder der Aufgaben rechnet raum.py,
die Sperrliste der Zufallsübungen sperre.py (wird hier in seite.js eingesetzt). Siehe README.md.
"""
import html
import json
import math
import os
import re
import sys

SP = os.path.dirname(os.path.abspath(__file__)) + '/'          # hier liegen seite.js, seite.css, raum.py
R = os.path.abspath(os.path.join(SP, '..', '..', '..')) + '/'
sys.path.insert(0, SP)
from raum import Sicht  # noqa: E402

ZIEL = R + 'leitprogramme/ebenen-im-raum.html'
NAME = 'Ebenen im Raum'
SCHLUESSEL = 'lp-ebenen-im-raum-'
MARKE_CSS = '\n/* ════════ Ebenen im Raum'
MARKE_JS = '<script>\n/* Leitprogramm Ebenen im Raum —'
# Unverlinkt bis zur Freischaltung (HOWTO-leitprogramme §13/§15): build-seo.py schreibt den Block neu, sobald die Seite
# dort eingetragen ist. Nur beim ersten Lauf gesetzt — einen vorhandenen Block (mit JSON-LD) nie überschreiben.
SEO_LEER = ('<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
            '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->')

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/raumgeometrie-grundlagen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = alt[:a] + SEO_LEER + alt[b:]
    alt = re.sub(r'<title>.*?</title>', '<title>Leitprogramm ' + NAME + '</title>', alt, count=1)
    alt = alt.replace('lp-raumgeometrie-grundlagen-', SCHLUESSEL)

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Raumgeometrie-Grundlagen', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
kopf = kopf.rstrip('\n') + '\n\n'
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Raumgeometrie-Grundlagen —'), alt.find(MARKE_JS)) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: Beim ersten Lauf stehen hier leere FUSS-Marken, ein vorhandener Footer bleibt.
fuss = alt[alt.index('<!-- FUSS:ANFANG'):] if '<!-- FUSS:ANFANG' in alt else alt[alt.index('<footer class="site-footer">'):]
fuss = re.sub(r'<!-- FUSS:ANFANG.*?<!-- FUSS:ENDE -->|<footer class="site-footer">.*?</footer>',
              lambda _: '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n<!-- FUSS:ENDE -->',
              fuss, count=1, flags=re.S) if not os.path.exists(ZIEL) else fuss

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


def uebung(typ, titel):
    svg = ''
    return f'''<div class="uebung" data-typ="{typ}">
          <div class="ue-kopf"><span class="ue-titel">🔁 {titel}</span><span class="ue-serie">0 in Folge</span></div>
          {svg}
          <p class="ue-aufgabe"></p>
          <div class="ue-zeile"><span class="ue-eingabe"></span><button type="button" class="ue-pruefen">Prüfen</button><button type="button" class="ue-neu">Neue Aufgabe</button></div>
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
        <div class="sl-row">
          {regler_}
        </div>
        <div class="g-rueck" aria-live="polite"></div>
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 4.3d · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../schwerpunkt/s4-3d-ebenen.html'


def fig(daten, fenster, breite=220, hoehe=150, karo=False):
    """Figur zu einer Aufgabe; daten: Liste wie in seite.js («Figuren zu den Aufgaben»)."""
    return (f'\n            <div class="mini-reihe"><svg class="geo-mini" data-fenster="{fenster}" data-breite="{breite}" data-hoehe="{hoehe}"'
            f'{" data-karo=\"ja\"" if karo else ""} data-fig="{html.escape(json.dumps(daten, ensure_ascii=False), quote=True)}"></svg></div>')



# ------------------------------------------------------------------ Schreibweisen (wie auf der Themenseite 4.3d)
def z(x):
    """Zahl für LaTeX: ganze Zahlen ohne Dezimalen, sonst mit Dezimalpunkt."""
    return str(int(x)) if float(x) == int(x) else repr(float(x))


def v(a, b, c):
    return r'\begin{pmatrix} %s \\ %s \\ %s \end{pmatrix}' % (z(a), z(b), z(c))


def p(a, b, c):
    return r'(%s \mid %s \mid %s)' % tuple(x if isinstance(x, str) else z(x) for x in (a, b, c))


def E(A, u, w, name='E'):
    return r'%s\!:\ \vec r = %s + s\,%s + t\,%s' % (name, v(*A), v(*u), v(*w))


def G(Q, d, name='g'):
    return r'%s\!:\ \vec r = %s + r\,%s' % (name, v(*Q), v(*d))


def plus(A, u, s, w=(0, 0, 0), t=0):
    return tuple(A[i] + s * u[i] + t * w[i] for i in range(3))


# ------------------------------------------------------------------ Raumbilder der Aufgaben (raum.py)
def r3(b):
    return [round(b[0], 3), round(b[1], 3)]


def raumbild(teile, az=30, breite=260, hoehe=190, rand=0.7, achsen=(4, 4, 3)):
    """Raumbild mit Achsen (senkrechte Parallelprojektion, Aufsicht 30° wie in den Arbeitsbereichen).
    teile: ('e', A, u, w, (s0, s1, t0, t1)) Ebenenstück mit Gitter · ('f', [P, …], cls) Fläche · ('s', P, Q, cls) Strecke ·
    ('a', P, Q, cls[, Name, dx, dy]) Pfeil · ('p', P, cls) Punkt · ('t', P, Text, cls, dx, dy, anker). Punkte als (x, y, z)."""
    S = Sicht('ortho', az, 30)
    dat, pts = [], []

    def q(P):
        b = S.p(P)
        pts.append(b)
        return r3(b)
    for name, e in (('x', (achsen[0], 0, 0)), ('y', (0, achsen[1], 0)), ('z', (0, 0, achsen[2]))):
        a_, b_ = S.p((0, 0, 0)), S.p(e)
        l_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        dat.append(['a', q((0, 0, 0)), q(e), 'achse3'])
        dat.append(['t', q(e), name, 'achsname3', round(10 * (b_[0] - a_[0]) / l_, 1), round(-10 * (b_[1] - a_[1]) / l_ + 4, 1)])
    for t in teile:
        if t[0] == 'e':
            A, u, w, b = t[1:5]
            eck = [q(plus(A, u, s, w, k)) for s, k in ((b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3]))]
            dat.append(['v', eck, 'r-ebene'])
            for i in range(math.ceil(b[0] + 1e-9), math.ceil(b[1] - 1e-9)):
                dat.append(['s', q(plus(A, u, i, w, b[2])), q(plus(A, u, i, w, b[3])), 'e-gitter'])
            for i in range(math.ceil(b[2] + 1e-9), math.ceil(b[3] - 1e-9)):
                dat.append(['s', q(plus(A, u, b[0], w, i)), q(plus(A, u, b[1], w, i)), 'e-gitter'])
        elif t[0] == 'f':
            dat.append(['v', [q(P) for P in t[1]], t[2]])
        elif t[0] == 's':
            dat.append(['s', q(t[1]), q(t[2]), t[3]])
        elif t[0] == 'a':                # Pfeil, auf Wunsch mit Namen (Pfeil darüber) in der Mitte: ('a', P, Q, cls, 'u', dx, dy)
            dat.append(['a', q(t[1]), q(t[2]), t[3]] + ([[q(plus(t[1], tuple(t[2][i] - t[1][i] for i in range(3)), 0.5)), t[4], t[5], t[6]]] if len(t) > 4 else []))
        elif t[0] == 'p':
            dat.append(['p', q(t[1]), t[2] if len(t) > 2 else ''])
        elif t[0] == 't':
            dat.append(['t', q(t[1]), t[2]] + list(t[3:]))
    x0, x1 = min(b[0] for b in pts) - rand, max(b[0] for b in pts) + rand
    y0, y1 = min(b[1] for b in pts) - rand, max(b[1] for b in pts) + rand
    span = max(x1 - x0, (y1 - y0) * breite / hoehe)
    px = breite / span
    for e in dat:                     # Bildregel: keine getönte Ebene schmaler als 12 px
        if e[0] == 'v' and e[2] == 'r-ebene':
            k = e[1]
            fl = abs(sum(k[i][0] * k[(i + 1) % len(k)][1] - k[(i + 1) % len(k)][0] * k[i][1] for i in range(len(k)))) / 2
            lg = max(math.dist(a_, b_) for a_ in k for b_ in k)
            assert fl / lg * px >= 12, ('Ebene zu schmal', round(fl / lg * px, 1))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return fig(dat, '%.3f,%.3f,%.3f' % (cx - span / 2, cx + span / 2, cy - span * hoehe / breite / 2), breite, hoehe)


LP_A, LP_B, LP_C = 'vektoren-komponenten.html', 'skalarprodukt.html', 'geraden-im-raum.html'

# ------------------------------------------------------------------ Kapitel 0 · Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · SP 4.3a, 4.3c · GF 2.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Vektoren in Komponenten addieren, vervielfachen und zwischen zwei Punkten bilden; kollineare Vektoren erkennen; die Parametergleichung einer Geraden lesen; ein Gleichungssystem mit zwei Unbekannten lösen. Dieses Leitprogramm rechnet damit, es leitet nichts davon neu her. Wenn etwas wackelt: zuerst die Clips, dann die Stelle, die bei der Lösung steht.</p>
      <div class="duo">
      ''' + clipkarte('s4-3a-vektoroperationen', 'Vektoren: addieren, subtrahieren, strecken') + '''
      ''' + clipkarte('s4-3c-gerade-im-raum', 'Vektoren: die Gerade im Raum') + '''
      </div>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Gegeben sind die Punkte \(P%s\) und \(Q%s\). Berechne den Vektor \(\overrightarrow{PQ}\).' % (p(2, -1, 4), p(5, 3, 1)),
     r'<p>Spitze minus Fuss: \(\overrightarrow{PQ} = %s = %s\).</p><p class="komm">Ausführlich: <a href="%s">Leitprogramm Vektoren: Begriff und Komponenten</a> (SP 4.3a).</p>'
     % (r'\begin{pmatrix} 5 - 2 \\ 3 - (-1) \\ 1 - 4 \end{pmatrix}', v(3, 4, -3), LP_A), ''),
    ('0b', 2, r'Gegeben sind \(\vec a = %s\) und \(\vec b = %s\). Berechne \(3\,\vec a - 2\,\vec b\).' % (v(1, 2, 0), v(-2, 1, 3)),
     r'<p>Komponente für Komponente: \(3\,\vec a - 2\,\vec b = %s = %s\).</p><p class="komm">Ausführlich: <a href="%s">Leitprogramm Vektoren: Begriff und Komponenten</a> (SP 4.3a).</p>'
     % (r'\begin{pmatrix} 3 + 4 \\ 6 - 2 \\ 0 - 6 \end{pmatrix}', v(7, 4, -6), LP_A), ''),
    ('0c', 2, r'Sind die Vektoren kollinear (parallel)? (1) \(%s\) und \(%s\); (2) \(%s\) und \(%s\).' % (v(6, -3, 9), v(-4, 2, -6), v(2, 4, 1), v(4, 8, 3)),
     r'<p>(1) Ja: Jede Komponente des zweiten Vektors ist das \(-\tfrac{2}{3}\)-Fache der Komponente des ersten. (2) Nein: Die ersten beiden Komponenten verlangen den Faktor \(2\), die dritte den Faktor \(3\).</p><p class="komm">Kollinear heisst: Ein Vektor ist ein Vielfaches des anderen — mit <b>einem</b> Faktor für alle Komponenten. Das braucht Kapitel 1.</p>', ''),
    ('0d', 2, r'Gegeben ist die Gerade \(%s\). (a) Welcher Punkt gehört zu \(r = 2\)? (b) Liegt \(Q%s\) auf \(g\)?' % (G((1, 2, 0), (2, -1, 3)), p(-3, 4, -6)),
     r'<p>(a) \(%s\). (b) Die \(x\)-Gleichung \(1 + 2r = -3\) gibt \(r = -2\). Damit in \(y\): \(2 + 2 = 4\) ✓, in \(z\): \(0 - 6 = -6\) ✓. \(Q\) liegt auf \(g\).</p><p class="komm">Eine Gleichung bestimmt den Parameter, die anderen testen: Genau so läuft in Kapitel 3 die Punktprobe für die Ebene. Ausführlich: <a href="%s">Leitprogramm Geraden im Raum</a> (SP 4.3c).</p>'
     % (p(5, 0, 6), LP_C), ''),
    ('0e', 2, r'Löse das Gleichungssystem: \(2s + t = 7\) und \(s - t = 2\).',
     r'<p>Addieren: \(3s = 9\), also \(s = 3\); eingesetzt: \(t = 1\). Probe: \(2 \cdot 3 + 1 = 7\) ✓, \(3 - 1 = 2\) ✓.</p><p class="komm">Ausführlich: <a href="gleichungssysteme.html">Leitprogramm Gleichungssysteme</a> (GF 2.3); Systeme mit drei Unbekannten — sie kommen in Kapitel 4 — stehen dort in <a href="gleichungssysteme.html#k5">Kapitel 5</a>.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die Clips oben und die verlinkten Leitprogramme, dann Kapitel 1. Wie Geraden und Ebenen im Raum liegen können (schneidend, parallel, Durchstosspunkt), zeigt ohne Koordinaten das <a href="raumgeometrie-grundlagen.html#k2">Leitprogramm Raumgeometrie: Grundlagen, Kapitel 2</a> (SP 4.1). Das Skalarprodukt (<a href="''' + LP_B + '''">SP 4.3b</a>) wird hier nicht gebraucht.</p>
    </section>'''

AZ = lambda s: regler(s, 'az', 'Ansicht drehen', 10, 60, 5, 30, einheit='°')
NL = '\n          '

# ------------------------------------------------------------------ Kapitel 1 · Die Ebene aufspannen
sim1 = bereich(1, 'Ebene im Raumbild mit den Achsen x, y, z: ein getöntes Gitter, aufgespannt von den Vektoren u (blau) und v (orange) ab dem Stützpunkt A; ein grüner Punkt P wandert mit den Reglern s und t über das Gitter',
               regler('s1', 's', 'Parameter s', -1, 3, 0.5, 1, 'blau') + NL + regler('s1', 't', 'Parameter t', -1, 2, 0.5, 1, 'orange') + NL
               + regler('s1', 'k', 'v drehen', 0, 2, 0.5, 0) + NL + AZ('s1'))
C1 = ((1, 0, 1), (2, 1, 0), (0, 1, 2))
figf1 = raumbild([('e', C1[0], C1[1], C1[2], (0, 3, 0, 2)),
                  ('s', C1[0], plus(*C1[:2], 2), 'weg-s'), ('s', plus(*C1[:2], 2), plus(C1[0], C1[1], 2, C1[2], 1), 'weg-t'),
                  ('a', C1[0], plus(*C1[:2], 1), 'vek-u', 'u', 2, 19), ('a', C1[0], plus(C1[0], C1[2], 1), 'vek-v', 'v', -12, 2),
                  ('p', C1[0]), ('t', C1[0], 'A', 'ecke', -9, 13), ('p', plus(C1[0], C1[1], 2, C1[2], 1), 'loes'), ('t', plus(C1[0], C1[1], 2, C1[2], 1), 'P', 'ecke loes', 11, -6),], breite=280, hoehe=230, achsen=(4, 3, 4))
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Parametergleichung der Ebene</div>
          <p>Eine Ebene ist festgelegt durch einen Punkt \(A\) und zwei Richtungen:</p>
          \[ E\!:\ \vec r = \vec r_A + s \cdot \vec u + t \cdot \vec v, \qquad s, t \in \mathbb{R} \]
          <ul>
            <li>\(\vec r_A\) ist der Ortsvektor des <b>Stützpunkts</b> \(A\): Dort beginnt jeder Weg.</li>
            <li>\(\vec u\) und \(\vec v\) sind die <b>Spannvektoren</b> (Richtungsvektoren) der Ebene.</li>
            <li>Zu jedem Paar \((s; t)\) gehört <b>genau ein Punkt</b> der Ebene: von \(A\) aus \(s\) Schritte entlang \(\vec u\) und \(t\) Schritte entlang \(\vec v\). Gerechnet wird Komponente für Komponente.</li>
            <li>\(s\) und \(t\) dürfen jede reelle Zahl sein, auch negativ oder gebrochen: Die Ebene hat keinen Rand.</li>
          </ul>
          <p><b>Beispiel:</b> \(''' + E(*C1) + r'''\). Zu \(s = 2\), \(t = 1\) gehört \(P(1 + 4 + 0 \mid 0 + 2 + 1 \mid 1 + 0 + 2) = P(5 \mid 3 \mid 3)\).</p>''' + figf1 + r'''
          <p><b>Bedingung:</b> \(\vec u\) und \(\vec v\) dürfen <b>nicht kollinear</b> sein. Ist \(\vec v = k \cdot \vec u\), liegen beide auf derselben Geraden (gleiche oder entgegengesetzte Richtung); die Gleichung beschreibt dann nur eine Gerade.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Stützpunkt vergessen: \(s \cdot \vec u + t \cdot \vec v\) allein ist der Weg, nicht der Punkt.</p>
          <p>\(s\) und \(t\) vertauschen: \(s\) gehört zum ersten Spannvektor, \(t\) zum zweiten.</p>
          <p>Kollinear nur bei gleichen Vektoren vermuten. Auch \(''' + v(-4, -2, 0) + r''' = -2 \cdot ''' + v(2, 1, 0) + r'''\) ist kollinear.</p>
        </div>
      </div>'''
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, r'Gegeben ist \(%s\). Berechne die Punkte zu (1) \(s = 1\), \(t = 1\); (2) \(s = 2\), \(t = -1\); (3) \(s = 0\), \(t = 3\).' % E((2, -1, 3), (1, 0, 2), (-1, 2, 1)),
     r'<p>(1) \((2 + 1 - 1 \mid -1 + 0 + 2 \mid 3 + 2 + 1) = (2 \mid 1 \mid 6)\). (2) \((2 + 2 + 1 \mid -1 + 0 - 2 \mid 3 + 4 - 1) = (5 \mid -3 \mid 6)\). (3) \((2 + 0 - 3 \mid -1 + 0 + 6 \mid 3 + 0 + 3) = (-1 \mid 5 \mid 6)\).</p><p class="komm">Alle drei Punkte liegen auf der Höhe \(z = 6\). Das ist Zufall dieser Parameter, keine Eigenschaft der Ebene: Zu \(s = 0\), \(t = 0\) gehört der Stützpunkt mit \(z = 3\).</p>', ''),
    ('1b', 3, r'Eine Ebene hat den Stützpunkt \(A%s\) und die Spannvektoren \(\vec u = %s\) und \(\vec v = %s\). (a) Schreib ihre Parametergleichung auf. (b) Welcher Punkt gehört zu \(s = -1\) und \(t = 2\)?' % (p(0, 2, -1), v(3, 1, 0), v(1, 0, -2)),
     r'<p>(a) \(%s\), \(s, t \in \mathbb{R}\). (b) \((0 - 3 + 2 \mid 2 - 1 + 0 \mid -1 + 0 - 4) = (-1 \mid 1 \mid -5)\).</p>' % E((0, 2, -1), (3, 1, 0), (1, 0, -2)), ''),
    ('1c', 3, r'Welche Paare spannen eine Ebene auf, welche nicht? Begründe. (1) \(%s\) und \(%s\); (2) \(%s\) und \(%s\); (3) \(%s\) und \(%s\).' % (v(2, -1, 3), v(-6, 3, -9), v(1, 2, 0), v(2, 1, 0), v(4, 0, -2), v(-2, 0, 1)),
     r'<p>(1) Keine Ebene: Der zweite Vektor ist das \(-3\)-Fache des ersten. (2) Eine Ebene: Die erste Komponente verlangt den Faktor \(2\), die zweite den Faktor \(\tfrac{1}{2}\) — kein gemeinsamer Faktor. (3) Keine Ebene: Der zweite Vektor ist das \(-\tfrac{1}{2}\)-Fache des ersten; die mittlere Komponente \(0\) passt zu jedem Faktor.</p>', ''),
    ('1d', 3, r'Lia schreibt: «\(%s\) ist eine Ebene, denn die Gleichung hat zwei Spannvektoren.» (a) Was beschreibt die Gleichung wirklich? (b) Ersetze den zweiten Vektor so, dass eine Ebene entsteht.' % E((1, 1, 1), (1, 2, 3), (2, 4, 6)),
     r'<p>(a) Der zweite Vektor ist das Doppelte des ersten. Jeder Punkt hat darum die Form \(%s + (s + 2t)\,%s\): Das ist die Gerade durch \((1 \mid 1 \mid 1)\) mit dem Richtungsvektor \(%s\). (b) Jeder Vektor, der kein Vielfaches von \(%s\) ist, zum Beispiel \(%s\).</p><p class="komm">Zwei Vektoren hinzuschreiben genügt nicht — sie dürfen nicht kollinear sein.</p>'
     % (v(1, 1, 1), v(1, 2, 3), v(1, 2, 3), v(1, 2, 3), v(1, 0, 0)), ''),
])
k1 = kapitel(1, 'aufspannen', 'Die Ebene aufspannen', 40,
             r'Du liest die Parametergleichung einer Ebene: Stützpunkt, zwei Spannvektoren, zwei Parameter. Du berechnest den Punkt zu gegebenen Parametern, stellst die Gleichung aus einem Punkt und zwei Richtungen auf und erkennst, wann zwei Vektoren keine Ebene aufspannen.',
             ('s4-3d-lp-aufspannen', 'Ebene: zwei Vektoren spannen auf'), sim1, ('s4-3d-lp-kontrolle-aufspannen', 'Kontrollfragen zur Parametergleichung'),
             fest1, [uebung('ebenenpunkt', 'Punkt zu den Parametern'), uebung('spannt-auf', 'Ebene oder nur eine Gerade?')],
             auf1, f'<a href="{TS}#definition">Themenseite 4.3d, Parametergleichung der Ebene</a> und die <a href="{TS}#anim-dachflaeche">Animation «Dachfläche»</a>', komp='K1 aus Punkt und zwei Richtungen')

# ------------------------------------------------------------------ Kapitel 2 · Ebene durch drei Punkte
sim2 = bereich(2, 'Drei Punkte A, B, C im Raumbild; die Vektoren von A nach B (blau) und von A nach C (orange) spannen ein getöntes Ebenenstück auf; der Punkt C lässt sich in der Höhe verschieben',
               regler('s2', 'c', 'Höhe von C', 0, 6, 1, 1) + NL + AZ('s2'))
C2 = ((2, 0, 1), (4, 1, 2), (1, 3, 3))
AB2, AC2 = tuple(C2[1][i] - C2[0][i] for i in range(3)), tuple(C2[2][i] - C2[0][i] for i in range(3))
figf2 = raumbild([('e', C2[0], AB2, AC2, (-0.25, 1.25, -0.25, 1.25)), ('a', C2[0], C2[1], 'vek-u'), ('a', C2[0], C2[2], 'vek-v'),
                  ('p', C2[0]), ('p', C2[1]), ('p', C2[2]), ('t', C2[0], 'A', 'ecke', -8, 14), ('t', C2[1], 'B', 'ecke', 11, 4), ('t', C2[2], 'C', 'ecke', 0, -9)],
                 breite=270, hoehe=215, achsen=(4, 3, 3))
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Ebene durch drei Punkte</div>
          <p>Drei Punkte \(A\), \(B\), \(C\), die <b>nicht auf einer Geraden</b> liegen, legen genau eine Ebene fest. So stellst du ihre Gleichung auf:</p>
          <ol>
            <li>Einen der Punkte als Stützpunkt wählen, zum Beispiel \(A\).</li>
            <li>Die Spannvektoren sind die Vektoren von \(A\) zu den beiden anderen Punkten (Spitze minus Fuss):
              \[ \vec u = \overrightarrow{AB}, \qquad \vec v = \overrightarrow{AC} \]</li>
            <li>Prüfen, dass \(\vec u\) und \(\vec v\) nicht kollinear sind, und einsetzen: \(E\!:\ \vec r = \vec r_A + s \cdot \overrightarrow{AB} + t \cdot \overrightarrow{AC}\).</li>
          </ol>
          <p><b>Beispiel:</b> \(A''' + p(*C2[0]) + r'''\), \(B''' + p(*C2[1]) + r'''\), \(C''' + p(*C2[2]) + r'''\) geben \(\overrightarrow{AB} = ''' + v(*AB2) + r'''\), \(\overrightarrow{AC} = ''' + v(*AC2) + r'''\) und \(''' + E(C2[0], AB2, AC2) + r'''\).</p>''' + figf2 + r'''
          <p><b>Kontrolle:</b> \(s = 1\), \(t = 0\) muss \(B\) liefern, \(s = 0\), \(t = 1\) muss \(C\) liefern.</p>
          <p><b>Nicht eindeutig:</b> Dieselbe Ebene hat viele Gleichungen. Jeder ihrer Punkte taugt als Stützpunkt, und statt \(\overrightarrow{AB}\) und \(\overrightarrow{AC}\) spannen auch \(\overrightarrow{BA}\) und \(\overrightarrow{BC}\) oder Vielfache davon dieselbe Ebene auf — sogar \(\overrightarrow{AB}\) und \(\overrightarrow{BC}\) mit dem Stützpunkt \(C\). Zwei verschieden aussehende Gleichungen können also beide richtig sein. Nur die Kontrolle oben passt dann nicht mehr: Sie gilt für die Gleichung mit \(\overrightarrow{AB}\) und \(\overrightarrow{AC}\) ab dem Stützpunkt \(A\). Darum ist diese Wahl am einfachsten.</p>
          <p><b>Drei Punkte auf einer Geraden</b> (\(\overrightarrow{AC} = k \cdot \overrightarrow{AB}\)) legen keine Ebene fest: Durch eine Gerade gehen unendlich viele Ebenen.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Ortsvektoren von \(B\) und \(C\) als Spannvektoren einsetzen. Spannvektoren sind Differenzen: \(B - A\) und \(C - A\).</p>
          <p>Addieren statt subtrahieren: \(\overrightarrow{AB}\) ist \(B - A\) (Spitze minus Fuss), nicht \(A + B\).</p>
          <p>Zweimal dieselbe Richtung nehmen, etwa \(\overrightarrow{AB}\) und \(\overrightarrow{BA}\): Sie sind kollinear und spannen keine Ebene auf.</p>
          <p>Einen Stützpunkt nehmen, der gar nicht in der Ebene liegt, etwa den Ursprung.</p>
          <p>Nicht prüfen, ob die drei Punkte auf einer Geraden liegen.</p>
        </div>
      </div>'''
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 3, r'Stell die Parametergleichung der Ebene durch \(A%s\), \(B%s\) und \(C%s\) auf und kontrolliere sie mit \(s = 1\), \(t = 0\).' % (p(1, 2, 0), p(3, 1, 4), p(0, 5, 2)),
     r'<p>\(\overrightarrow{AB} = %s\), \(\overrightarrow{AC} = %s\) — nicht kollinear. \(%s\). Kontrolle: \(s = 1\), \(t = 0\) gibt \((1 + 2 \mid 2 - 1 \mid 0 + 4) = (3 \mid 1 \mid 4) = B\) ✓.</p>' % (v(2, -1, 4), v(-1, 3, 2), E((1, 2, 0), (2, -1, 4), (-1, 3, 2))), ''),
    ('2b', 3, r'Legen die Punkte \(A%s\), \(B%s\) und \(C%s\) eine Ebene fest? Begründe mit einer Rechnung.' % (p(2, 1, -1), p(4, 4, 0), p(8, 10, 2)),
     r'<p>\(\overrightarrow{AB} = %s\), \(\overrightarrow{AC} = %s = 3 \cdot \overrightarrow{AB}\). Die Vektoren sind kollinear: Die drei Punkte liegen auf einer Geraden und legen keine Ebene fest.</p>' % (v(2, 3, 1), v(6, 9, 3)), ''),
    ('2c', 3, r'Eine Glasscheibe ist an drei Punkten befestigt: \(P%s\), \(Q%s\) und \(R%s\). (a) Stell eine Gleichung ihrer Ebene mit dem Stützpunkt \(P\) auf. (b) Stell eine zweite Gleichung mit dem Stützpunkt \(Q\) auf. (c) Wie kannst du prüfen, dass auch die zweite Gleichung durch \(R\) geht?' % (p(0, 0, 2), p(3, 0, 0), p(0, 4, 0)),
     r'<p>(a) \(\overrightarrow{PQ} = %s\), \(\overrightarrow{PR} = %s\): \(%s\). (b) \(\overrightarrow{QP} = %s\), \(\overrightarrow{QR} = %s\): \(%s\). (c) In (b) gehört zu \(s = 0\), \(t = 1\) der Punkt \((3 - 3 \mid 0 + 4 \mid 0 + 0) = (0 \mid 4 \mid 0) = R\) ✓.</p><p class="komm">Zwei Gleichungen, eine Ebene. Ob irgendein Punkt in einer Ebene liegt, prüfst du in Kapitel 3 mit der Punktprobe.</p>'
     % (v(3, 0, -2), v(0, 4, -2), E((0, 0, 2), (3, 0, -2), (0, 4, -2)), v(-3, 0, 2), v(-3, 4, 0), E((3, 0, 0), (-3, 0, 2), (-3, 4, 0))), ''),
    ('2d', 3, r'Tim soll die Ebene durch \(A%s\), \(B%s\) und \(C%s\) aufstellen und schreibt \(%s\). (a) Zeig mit \(s = 1\), \(t = 0\), dass etwas nicht stimmt. (b) Welchen Fehler hat Tim gemacht? (c) Schreib die richtige Gleichung auf.' % (p(1, 1, 2), p(3, 0, 5), p(2, 4, 1), E((1, 1, 2), (3, 0, 5), (2, 4, 1))),
     r'<p>(a) \(s = 1\), \(t = 0\) gibt \((1 + 3 \mid 1 + 0 \mid 2 + 5) = (4 \mid 1 \mid 7)\) — das müsste \(B(3 \mid 0 \mid 5)\) sein. Das zeigt, dass Tims Kontrolle nicht aufgeht. Dass \(B\) überhaupt nicht in seiner Ebene liegt, zeigt erst die Punktprobe aus Kapitel 3. (b) Tim hat die Ortsvektoren von \(B\) und \(C\) als Spannvektoren eingesetzt statt der Differenzen. (c) \(\overrightarrow{AB} = %s\), \(\overrightarrow{AC} = %s\): \(%s\).</p>'
     % (v(2, -1, 3), v(1, 3, -1), E((1, 1, 2), (2, -1, 3), (1, 3, -1))), ''),
])
k2 = kapitel(2, 'drei-punkte', 'Ebene durch drei Punkte', 35,
             r'Du stellst die Parametergleichung einer Ebene aus drei Punkten auf, kontrollierst sie, weisst, dass dieselbe Ebene viele Gleichungen hat, und erkennst drei Punkte, die keine Ebene festlegen.',
             ('s4-3d-lp-drei-punkte', 'Ebene durch drei Punkte'), sim2, ('s4-3d-lp-kontrolle-drei-punkte', 'Kontrollfragen zu drei Punkten'),
             fest2, [uebung('spannvektoren', 'Spannvektoren aus drei Punkten'), uebung('drei-punkte', 'Ebene festgelegt?')],
             auf2, f'<a href="{TS}#definition">Themenseite 4.3d, Ebene aus drei Punkten</a> und <a href="{TS}#aufgaben">Aufgabe A2</a>', komp='K1 aus drei Punkten')

# ------------------------------------------------------------------ Kapitel 3 · Punktprobe
sim3 = bereich(3, 'Ebene im Raumbild; der grüne Ebenenpunkt X wandert mit den Reglern s und t, der dunkle Punkt P lässt sich in der Höhe verschieben; eine gestrichelte Senkrechte zeigt, ob P über oder unter X liegt',
               regler('s3', 's', 'Parameter s', -1, 3, 0.5, 0, 'blau') + NL + regler('s3', 't', 'Parameter t', -1, 3, 0.5, 0, 'orange') + NL
               + regler('s3', 'h', 'Höhe von P', 0, 6, 0.5, 1) + NL + AZ('s3'))
C3 = ((1, 0, 2), (2, 1, 0), (1, 3, 1))
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Punktprobe</div>
          <p>Liegt \(P\) in \(E\)? Dann gibt es <b>ein</b> Paar \((s; t)\), das alle drei Koordinaten von \(P\) trifft. Die Vektorgleichung \(\vec r_P = \vec r_A + s \cdot \vec u + t \cdot \vec v\) zerfällt in <b>drei Gleichungen für zwei Unbekannte</b>:</p>
          <ol>
            <li>Die drei Gleichungen aufschreiben (\(x\), \(y\), \(z\)).</li>
            <li>Aus <b>zwei</b> Gleichungen \(s\) und \(t\) bestimmen. Nimm zwei, in denen zusammen \(s\) und \(t\) beide vorkommen — bequem ist eine, in der ein Parameter fehlt.</li>
            <li>\(s\) und \(t\) in die <b>dritte</b> Gleichung einsetzen: Geht sie auf, liegt \(P\) in \(E\) (\(P \in E\)). Geht sie nicht auf, liegt \(P\) nicht in \(E\) (\(P \notin E\)).</li>
          </ol>
          <p><b>Beispiel:</b> \(''' + E(*C3) + r'''\) und \(P(6 \mid 5 \mid 3)\).</p>
          \[ \begin{aligned} x&:\ 1 + 2s + t = 6 \\ y&:\ s + 3t = 5 \\ z&:\ 2 + t = 3 \end{aligned} \]
          <p>Aus \(z\): \(t = 1\). Aus \(y\): \(s = 5 - 3 = 2\). Test in \(x\): \(1 + 4 + 1 = 6\) ✓ — \(P \in E\). Für \(Q(6 \mid 5 \mid 4)\) gibt dieselbe Rechnung \(t = 2\), \(s = -1\) und in \(x\): \(1 - 2 + 2 = 1 \neq 6\) — \(Q \notin E\).</p>
          <p><b>Welche zwei Gleichungen?</b> Solche, die \(s\) und \(t\) eindeutig festlegen. Das tun nicht immer alle: Beim Dach \(''' + E((0, 0, 4), (6, 0, 0), (0, 5, 2)) + r'''\) enthalten die \(y\)- und die \(z\)-Zeile beide nur \(t\) — sie sagen nichts über \(s\). Dann gehört die \(x\)-Zeile dazu. Am Ergebnis ändert die Wahl nichts: Liegt der Punkt nicht in der Ebene, kommen je nach Wahl andere Werte für \(s\) und \(t\) heraus, die übrige Gleichung geht aber in keinem Fall auf.</p>
          <p><b>Fehlende Koordinate:</b> Soll \(R(x \mid y \mid ?)\) in \(E\) liegen, bestimmen zwei Gleichungen \(s\) und \(t\), und die dritte liefert die fehlende Koordinate.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Nach zwei Gleichungen aufhören. Die zwei Gleichungen, aus denen du \(s\) und \(t\) berechnest, gehen natürlich auf — erst die dritte entscheidet.</p>
          <p>Den Stützpunkt in den Gleichungen vergessen.</p>
          <p>\(s\) und \(t\) beim Einsetzen vertauschen.</p>
        </div>
      </div>'''
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Gegeben ist \(%s\). Liegt \(P%s\) in \(E\)?' % (E((2, 1, 0), (1, 0, 2), (0, 1, -1)), p(4, 3, 2)),
     r'<p>\(x\): \(2 + s = 4\), also \(s = 2\). \(y\): \(1 + t = 3\), also \(t = 2\). Test in \(z\): \(0 + 2 \cdot 2 - 2 = 2\) ✓. \(P \in E\).</p>', ''),
    ('3b', 3, r'Dieselbe Ebene wie in 3a. Liegt \(Q%s\) in \(E\)?' % p(1, 4, -4),
     r'<p>\(x\): \(2 + s = 1\), also \(s = -1\). \(y\): \(1 + t = 4\), also \(t = 3\). Test in \(z\): \(0 + 2 \cdot (-1) - 3 = -5 \neq -4\). \(Q \notin E\).</p><p class="komm">Zu \(s = -1\), \(t = 3\) gehört der Ebenenpunkt \((1 \mid 4 \mid -5)\): \(Q\) liegt eine Einheit darüber.</p>', ''),
    ('3c', 3, r'Der Punkt \(R%s\) liegt in der Ebene \(%s\). Bestimme \(z\).' % (p(7, 0, 'z'), E((0, 1, 1), (2, 1, 0), (1, -1, 3))),
     r'<p>\(x\): \(2s + t = 7\). \(y\): \(1 + s - t = 0\), also \(s - t = -1\). Addieren: \(3s = 6\), \(s = 2\), dann \(t = 3\). \(z = 1 + 0 + 3 \cdot 3 = 10\).</p><p class="komm">Hier enthält keine Gleichung nur einen Parameter: \(x\) und \(y\) bilden ein Gleichungssystem mit zwei Unbekannten.</p>', ''),
    ('3d', 3, r'Ein Tisch wackelt, wenn seine vier Fussenden nicht in einer Ebene liegen. Zum Nachmessen liegt ein Tisch umgedreht auf einer ebenen Werkbank. Gemessen wurden seine Fussenden in Zentimetern (\(z\) ist die Höhe über der Werkbank): \(A%s\), \(B%s\), \(C%s\) und \(D%s\). Wackelt der Tisch? Stell die Ebene durch \(A\), \(B\), \(C\) auf und mach die Punktprobe für \(D\).' % (p(0, 0, 72), p(120, 0, 72.2), p(0, 80, 71.9), p(120, 80, 72.3)),
     r'<p>\(\overrightarrow{AB} = %s\), \(\overrightarrow{AC} = %s\): \(%s\). Punktprobe für \(D\): \(x\): \(120s = 120\), also \(s = 1\). \(y\): \(80t = 80\), also \(t = 1\). Test in \(z\): \(72 + 0.2 - 0.1 = 72.1 \neq 72.3\). \(D\) liegt nicht in der Ebene der anderen drei Fussenden, sondern \(0.2\,\text{cm}\) darüber — der Tisch wackelt.</p><p class="komm">Drei Punkte liegen immer in einer Ebene, erst der vierte kann herausfallen. Darum wackelt ein dreibeiniger Hocker nie.</p>'
     % (v(120, 0, 0.2), v(0, 80, -0.1), E((0, 0, 72), (120, 0, 0.2), (0, 80, -0.1))), ''),
])
k3 = kapitel(3, 'punktprobe', 'Punktprobe', 45,
             r'Du prüfst mit der Punktprobe, ob ein Punkt in einer Ebene liegt: Zwei Gleichungen bestimmen \(s\) und \(t\), die dritte ist der Test. Du bestimmst eine fehlende Koordinate so, dass ein Punkt in der Ebene liegt.',
             ('s4-3d-lp-punktprobe', 'Punktprobe: liegt der Punkt in der Ebene?'), sim3, ('s4-3d-lp-kontrolle-punktprobe', 'Kontrollfragen zur Punktprobe'),
             fest3, [uebung('punktprobe', 'Punktprobe'), uebung('komponente', 'Fehlende Koordinate')],
             auf3, f'<a href="{TS}#definition">Themenseite 4.3d, Punktprobe und Beispiel 1</a> und <a href="{TS}#aufgaben">Aufgabe A3 a bis c</a>', komp='K2 Punktprobe')

# ------------------------------------------------------------------ Kapitel 4 · Gerade trifft Ebene
sim4 = bereich(4, 'Ebene im Raumbild und eine dunkle Gerade g, die sich mit zwei Reglern schwenken und heben lässt; der grüne Durchstosspunkt D wandert mit',
               regler('s4', 'c', 'Steigung c', -2, 2, 0.5, -1) + NL + regler('s4', 'h', 'Höhe h', 0, 5, 0.5, 3) + NL + AZ('s4'))
C4 = ((1, 0, 0), (1, 1, 0), (0, 1, 2))
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Durchstosspunkt</div>
          <p>Eine Gerade \(g\!:\ \vec r = \vec r_Q + r \cdot \vec d\) und eine Ebene \(E\) haben einen gemeinsamen Punkt, wenn beide Gleichungen denselben Ortsvektor liefern. <b>Gleichsetzen</b> gibt drei Gleichungen für die <b>drei</b> Unbekannten \(r\), \(s\), \(t\):</p>
          <ol>
            <li>Gleichsetzen und die drei Gleichungen aufschreiben. Die Gerade behält ihren eigenen Parameter \(r\).</li>
            <li>Das System lösen: mit einer Gleichung beginnen, in der nur zwei Parameter stehen, und einsetzen.</li>
            <li>\(r\) in die <b>Geraden</b>gleichung einsetzen: Das ist der Durchstosspunkt \(D\).</li>
            <li>Kontrolle: \(s\) und \(t\) in die Ebenengleichung einsetzen — es muss derselbe Punkt herauskommen.</li>
          </ol>
          <p><b>Beispiel:</b> \(''' + E(*C4) + r'''\) und \(''' + G((0, 4, 6), (1, -1, -2)) + r'''\).</p>
          \[ \begin{aligned} x&:\ 1 + s = r \\ y&:\ s + t = 4 - r \\ z&:\ 2t = 6 - 2r \end{aligned} \]
          <p>Aus \(x\): \(s = r - 1\). Aus \(z\): \(t = 3 - r\). In \(y\): \((r - 1) + (3 - r) = 4 - r\), also \(2 = 4 - r\) und \(r = 2\). Damit \(s = 1\), \(t = 1\). \(D = (0 + 2 \mid 4 - 2 \mid 6 - 4) = (2 \mid 2 \mid 2)\); Kontrolle mit \(E\): \((1 + 1 \mid 1 + 1 \mid 2) = (2 \mid 2 \mid 2)\) ✓.</p>
          <p><b>Sonderfälle</b> zeigt das System von selbst — dann fällt \(r\) heraus:</p>
          <ul>
            <li>Es bleibt ein <b>Widerspruch</b> wie \(2 = 3\): keine Lösung, \(g\) ist <b>echt parallel</b> zu \(E\).</li>
            <li>Es bleibt eine <b>immer wahre</b> Aussage wie \(0 = 0\): unendlich viele Lösungen, \(g\) <b>liegt in</b> \(E\).</li>
          </ul>
        </div>
        <div class="merk">
          <div class="titel">Die Lagen im Überblick</div>
          <div class="werte-huelle"><table class="werte lagen">
            <tr><th>Paarung</th><th>mögliche Lagen und wie du entscheidest</th></tr>
            <tr><td>Punkt – Ebene</td><td><b>in der Ebene · ausserhalb</b><br>Punktprobe: zwei Gleichungen bestimmen, eine testet</td></tr>
            <tr><td>Gerade – Ebene</td><td><b>schneidend · echt parallel · enthalten</b><br>Gleichsetzen: eine · keine · unendlich viele Lösungen</td></tr>
            <tr><td>Ebene – Ebene</td><td><b>Schnittgerade · echt parallel · identisch</b><br>Spannvektoren vergleichen, dann Punktprobe</td></tr>
          </table></div>
          <p><b>Zwei Ebenen</b> \(E\) und \(F\): Lassen sich <b>beide</b> Spannvektoren von \(F\) aus denen von \(E\) kombinieren (als Vielfaches, Summe oder Differenz), haben die Ebenen dieselbe Stellung. Dann entscheidet die Punktprobe mit dem Stützpunkt von \(F\): Liegt er in \(E\), sind die Ebenen <b>identisch</b>, sonst <b>echt parallel</b>. Lässt sich ein Spannvektor von \(F\) nicht kombinieren, <b>schneiden sich</b> die Ebenen in einer Geraden.</p>
          <p>Ob sich ein Vektor \(\vec w\) aus \(\vec u\) und \(\vec v\) kombinieren lässt, prüfst du wie bei der Punktprobe: \(\vec w = a \cdot \vec u + b \cdot \vec v\) gibt drei Gleichungen für \(a\) und \(b\); zwei bestimmen, die dritte testet.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Der Geraden und der Ebene denselben Buchstaben geben. Jeder Parameter gehört zu seinem Objekt: \(r\) zur Geraden, \(s\) und \(t\) zur Ebene.</p>
          <p>\(r\) in die Ebenengleichung einsetzen statt in die Geradengleichung.</p>
          <p>«Der Richtungsvektor der Geraden ist kein Spannvektor, also schneidet sie.» Auch wenn ihr Richtungsvektor eine Kombination der Spannvektoren ist (zum Beispiel \(\vec u + 2\,\vec v\)), durchstösst \(g\) die Ebene nicht: Sie ist dann echt parallel zu \(E\) oder liegt in \(E\).</p>
          <p>Die Kontrolle mit \(s\) und \(t\) weglassen.</p>
        </div>
      </div>'''
E4 = ((0, 1, 2), (1, 0, 1), (0, 1, -1))
auf4 = test('t4', 'Aufgaben · Kapitel 4', 14, [
    ('4a', 4, r'Gegeben sind \(%s\) und \(%s\). Berechne den Durchstosspunkt und kontrolliere ihn mit der Ebenengleichung.' % (E(*E4), G((4, 0, 1), (-1, 1, 1))),
     r'<p>Gleichsetzen: \(x\): \(s = 4 - r\). \(y\): \(1 + t = r\), also \(t = r - 1\). \(z\): \(2 + s - t = 1 + r\). Einsetzen: \(2 + (4 - r) - (r - 1) = 1 + r\), also \(7 - 2r = 1 + r\) und \(r = 2\). Damit \(s = 2\), \(t = 1\). \(D = (4 - 2 \mid 0 + 2 \mid 1 + 2) = (2 \mid 2 \mid 3)\). Kontrolle mit \(E\): \((0 + 2 \mid 1 + 1 \mid 2 + 2 - 1) = (2 \mid 2 \mid 3)\) ✓.</p>', ''),
    ('4b', 3, r'Dieselbe Ebene wie in 4a. Wie liegt die Gerade \(%s\) zu \(E\)?' % G((1, 1, 5), (1, 2, -1), 'h'),
     r'<p>\(x\): \(s = 1 + r\). \(y\): \(1 + t = 1 + 2r\), also \(t = 2r\). In \(z\): \(2 + (1 + r) - 2r = 5 - r\), also \(3 - r = 5 - r\) und damit \(3 = 5\). Widerspruch: Das System hat keine Lösung, \(h\) ist echt parallel zu \(E\).</p><p class="komm">Der Richtungsvektor von \(h\) ist \(\vec u + 2\,\vec v\). Er sieht keinem Spannvektor ähnlich und verläuft trotzdem in der Stellung der Ebene.</p>', ''),
    ('4c', 2, r'Dieselbe Ebene wie in 4a. Wie liegt die Gerade \(%s\) zu \(E\)?' % G((2, 0, 5), (2, 1, 1), 'k'),
     r'<p>\(x\): \(s = 2 + 2r\). \(y\): \(1 + t = r\), also \(t = r - 1\). In \(z\): \(2 + (2 + 2r) - (r - 1) = 5 + r\), also \(5 + r = 5 + r\). Das stimmt für jedes \(r\): unendlich viele Lösungen, \(k\) liegt in \(E\).</p>', ''),
    ('4d', 3, r'Dieselbe Ebene wie in 4a und \(%s\). Wie liegen \(E\) und \(F\) zueinander?' % E((3, 2, 0), (1, 1, 0), (0, 2, -2), 'F'),
     r'<p>Spannvektoren von \(F\): \(%s = \vec u + \vec v\) und \(%s = 2\,\vec v\). Beide lassen sich aus \(\vec u\) und \(\vec v\) kombinieren: gleiche Stellung. Punktprobe für den Stützpunkt \((3 \mid 2 \mid 0)\) von \(F\) in \(E\): \(x\): \(s = 3\). \(y\): \(1 + t = 2\), also \(t = 1\). Test in \(z\): \(2 + 3 - 1 = 4 \neq 0\). Der Punkt liegt nicht in \(E\): Die Ebenen sind echt parallel.</p>' % (v(1, 1, 0), v(0, 2, -2)), ''),
    ('4e', 2, r'Dieselbe Ebene wie in 4a und \(%s\). (a) Warum sind \(E\) und \(H\) nicht parallel? (b) \(E\) und \(H\) haben denselben Stützpunkt und den Spannvektor \(%s\) gemeinsam. Welche Gerade liegt darum in beiden Ebenen?' % (E((0, 1, 2), (1, 0, 1), (0, 0, 1), 'H'), v(1, 0, 1)),
     r'<p>(a) Der Spannvektor \(%s\) von \(H\) lässt sich nicht aus \(\vec u\) und \(\vec v\) kombinieren: Die \(x\)-Komponente verlangt \(a = 0\), die \(y\)-Komponente \(b = 0\) — das gäbe den Nullvektor. (b) Die Gerade \(%s\): Jeder ihrer Punkte gehört in \(E\) zu \(t = 0\) und in \(H\) zu \(t = 0\). Sie ist die Schnittgerade.</p><p class="komm">Im Allgemeinen muss man die Schnittgerade zweier Ebenen berechnen. Das gehört nicht mehr zu diesem Leitprogramm.</p>' % (v(0, 0, 1), r'\vec r = %s + r\,%s' % (v(0, 1, 2), v(1, 0, 1))), ''),
])
k4 = kapitel(4, 'durchstoss', 'Gerade trifft Ebene', 75,
             r'Du berechnest den Durchstosspunkt einer Geraden durch eine Ebene mit einem Gleichungssystem für \(r\), \(s\) und \(t\), erkennst am Ergebnis die Sonderfälle (echt parallel, Gerade in der Ebene) und beschreibst, wie zwei Ebenen zueinander liegen.',
             ('s4-3d-lp-durchstoss', 'Gerade trifft Ebene'), sim4, ('s4-3d-lp-kontrolle-durchstoss', 'Kontrollfragen zum Durchstosspunkt'),
             fest4, [uebung('durchstoss', 'Durchstosspunkt berechnen'), uebung('lage-ge', 'Lage von Gerade und Ebene'), uebung('lage-ee', 'Lage zweier Ebenen')],
             auf4, f'<a href="{TS}#darstellungen">Themenseite 4.3d, Beispiel 2 (Durchstosspunkt)</a>, <a href="{TS}#typen">Lagen im Überblick</a> und die <a href="{TS}#anim-pultdach-schraegbild">Animation «Pultdach im Schrägbild»</a>; <a href="{TS}#aufgaben">Aufgaben A3 d und A6</a>', komp='K3, K4 Durchstosspunkt und Lagen')

# ------------------------------------------------------------------ Kapitel 5 · Flächen modellieren
sim5 = bereich(5, 'Haus mit Pultdach im Raumbild; ein Grundrisspunkt G lässt sich mit zwei Reglern verschieben, eine gestrichelte Senkrechte führt von G zum grünen Dachpunkt P; ein dritter Regler hebt die Hinterkante des Dachs',
               regler('s5', 'x', 'Grundriss x', 0, 8, 0.5, 1, 'blau', ' m') + NL + regler('s5', 'y', 'Grundriss y', 0, 6, 0.5, 1, 'orange', ' m') + NL
               + regler('s5', 'hk', 'Hinterkante', 5, 7, 0.5, 6, einheit=' m') + NL + AZ('s5'))
C5 = ((0, 0, 3), (8, 0, 0), (0, 4, 2))
figf5 = raumbild([('f', [(0, 0, 0), (8, 0, 0), (8, 4, 0), (0, 4, 0)], 'r-flaeche'),
                  ('s', (0, 0, 0), (0, 0, 3), 'verdeckt'), ('s', (8, 0, 0), (8, 0, 3), 'figur-linie'), ('s', (8, 4, 0), (8, 4, 5), 'figur-linie'), ('s', (0, 4, 0), (0, 4, 5), 'verdeckt'),
                  ('s', (0, 0, 0), (8, 0, 0), 'figur-linie'), ('s', (8, 0, 0), (8, 4, 0), 'figur-linie'), ('s', (8, 4, 0), (0, 4, 0), 'verdeckt'), ('s', (0, 4, 0), (0, 0, 0), 'verdeckt'),
                  ('e', C5[0], C5[1], C5[2], (0, 1, 0, 1)), ('a', C5[0], (8, 0, 3), 'vek-u', 'u', 0, -8), ('a', C5[0], (0, 4, 5), 'vek-v', 'v', -13, 0),
                  ('p', C5[0]), ('t', C5[0], 'A', 'ecke', -10, 2), ('t', (8, 0, 3), 'B', 'ecke', 11, 4), ('t', (0, 4, 5), 'D', 'ecke', -9, -5),
                  ('t', (4, 0, 0), '8 m', 'mass gross', 0, 15), ('t', (8, 2, 0), '4 m', 'mass gross', 16, 8), ('t', (8, 0, 1.5), '3 m', 'mass gross', 8, 4, 'start'), ('t', (8, 4, 2.5), '5 m', 'mass gross', 8, 4, 'start')],
                 az=25, breite=300, hoehe=215, achsen=(9.6, 5.6, 6.2), rand=1.1)
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Eine ebene Fläche modellieren</div>
          <ol>
            <li><b>Koordinatensystem und Einheit festlegen</b> und hinschreiben: Wo liegt der Ursprung, wohin zeigen \(x\), \(y\), \(z\), ist in Metern oder Zentimetern gerechnet?</li>
            <li><b>Drei Ecken</b> der Fläche in Koordinaten angeben: eine Ecke \(A\) und ihre beiden Nachbarecken.</li>
            <li><b>Gleichung aufstellen:</b> Stützpunkt \(A\), Spannvektoren von \(A\) zu den Nachbarecken.</li>
            <li><b>Bereich angeben:</b> Die Ebene hat keinen Rand, die Fläche schon. Ein Rechteck oder Parallelogramm mit den Kanten \(\vec u\) und \(\vec v\) gehört zu \(0 \leq s \leq 1\) und \(0 \leq t \leq 1\).</li>
          </ol>
          <p><b>Beispiel:</b> Ein Flugdach ist \(8\,\text{m}\) breit und \(4\,\text{m}\) tief; die Vorderkante liegt \(3\,\text{m}\) hoch, die Hinterkante \(5\,\text{m}\). Ursprung am Boden unter der linken vorderen Ecke, \(x\) der Vorderkante entlang, \(y\) nach hinten, \(z\) nach oben, Einheit Meter. Ecken: \(A(0 \mid 0 \mid 3)\), \(B(8 \mid 0 \mid 3)\), \(D(0 \mid 4 \mid 5)\).</p>
          \[ ''' + E(*C5) + r''', \qquad 0 \leq s, t \leq 1 \]''' + figf5 + r'''
          <p><b>Höhe über einem Grundrisspunkt</b> \((x \mid y)\): Die \(x\)- und die \(y\)-Gleichung legen \(s\) und \(t\) fest, die \(z\)-Gleichung liefert die Höhe. Über \((6 \mid 3)\): \(8s = 6\), \(s = 0.75\); \(4t = 3\), \(t = 0.75\); \(z = 3 + 2 \cdot 0.75 = 4.5\,\text{m}\). Das ist der Durchstosspunkt der senkrechten Geraden durch \((6 \mid 3 \mid 0)\).</p>
          <p><b>Unter dem Dach oder daneben?</b> Über \((9 \mid 2)\) ist \(s = \tfrac{9}{8} \gt 1\): Die Ebene geht dort weiter, das Dach nicht.</p>
        </div>
        <div class="merk">
          <div class="titel">Schräge Stange, Seil, Strahl</div>
          <p>Trifft eine <b>schräge</b> Gerade die Fläche, genügen die \(x\)- und die \(y\)-Zeile nicht mehr. Du rechnest wie in Kapitel 4 — und prüfst am Schluss den Bereich:</p>
          <ol>
            <li><b>Gerade aufstellen:</b> Startpunkt und Richtungsvektor, mit einem eigenen Parameter \(r\).</li>
            <li><b>Gleichsetzen:</b> drei Gleichungen für \(r\), \(s\) und \(t\).</li>
            <li><b>Lösen</b> und den Treffpunkt \(T\) mit \(r\) aus der Geradengleichung berechnen.</li>
            <li><b>Bereich prüfen:</b> Liegen \(s\) und \(t\) beide zwischen \(0\) und \(1\), liegt \(T\) auf der Fläche. Sonst trifft die Gerade nur die Ebene, neben der Fläche.</li>
          </ol>
          <p><b>Beispiel:</b> Eine Stange beginnt beim Flugdach im Bodenpunkt \(Q(3 \mid 0 \mid 0)\) und zeigt in Richtung \(''' + v(1, 1, 2) + r'''\): \(''' + G((3, 0, 0), (1, 1, 2)) + r'''\).</p>
          \[ \begin{aligned} x&:\ 8s = 3 + r \\ y&:\ 4t = r \\ z&:\ 3 + 2t = 2r \end{aligned} \]
          <p>Aus \(y\): \(t = \tfrac{r}{4}\). In \(z\): \(3 + \tfrac{r}{2} = 2r\), also \(r = 2\). Treffpunkt aus der Geraden: \(T(3 + 2 \mid 0 + 2 \mid 0 + 4) = T(5 \mid 2 \mid 4)\). Dazu \(t = \tfrac{2}{4} = 0.5\) und aus \(x\): \(s = \tfrac{5}{8}\). Beide liegen zwischen \(0\) und \(1\): Die Stange trifft das Dach, \(4\,\text{m}\) über dem Boden.</p>
          <p>Beginnt dieselbe Stange in \((7 \mid 0 \mid 0)\), bleiben \(r = 2\) und \(t = 0.5\), aber \(8s = 9\) gibt \(s = \tfrac{9}{8} \gt 1\): Die Stange trifft die Ebene neben dem Dach.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Die Koordinate \(y\) für den Parameter \(t\) einsetzen. \(t\) ist der Anteil an der Kante: \(t = \tfrac{y}{4}\) im Beispiel.</p>
          <p>Einheiten mischen: Breite in Metern, Höhe in Zentimetern.</p>
          <p>Den Bereich vergessen und einen Punkt neben der Fläche für einen Punkt der Fläche halten.</p>
          <p>Das Ergebnis ohne Einheit angeben.</p>
        </div>
      </div>'''
fig5a = raumbild([('f', [(0, 0, 0), (3, 0, 0), (3, 6, 0), (0, 6, 0)], 'r-flaeche'), ('s', (0, 0, 0), (3, 0, 0), 'figur-linie'), ('s', (3, 0, 0), (3, 6, 0), 'figur-linie'),
                  ('s', (3, 6, 0), (0, 6, 0), 'verdeckt'), ('s', (0, 6, 0), (0, 0, 0), 'verdeckt'), ('s', (3, 6, 0), (3, 6, 0.9), 'figur-linie'), ('s', (0, 6, 0), (0, 6, 0.9), 'verdeckt'),
                  ('e', (0, 0, 0), (3, 0, 0), (0, 6, 0.9), (0, 1, 0, 1)),
                  ('t', (1.5, 0, 0), '3 m', 'mass gross', 0, 15), ('t', (3, 3, 0), '6 m', 'mass gross', 16, 8), ('t', (3, 6, 0.45), '0.9 m', 'mass gross', 8, 4, 'start')],
                 az=25, breite=260, hoehe=160, achsen=(4.2, 7.4, 2), rand=0.9)
auf5 = test('t5', 'Aufgaben · Kapitel 5', 17, [
    ('5a', 4, r'Eine Rampe ist \(3\,\text{m}\) breit, im Grundriss \(6\,\text{m}\) lang und steigt auf \(0.9\,\text{m}\). Ursprung in der vorderen linken Ecke am Boden, \(x\) der Vorderkante entlang, \(y\) in Fahrtrichtung, \(z\) nach oben, Einheit Meter. (a) Stell die Gleichung der Rampenfläche mit ihrem Bereich auf. (b) Wie hoch liegt die Rampe über dem Grundrisspunkt \((1 \mid 4)\)? (c) Wo ist die Rampe \(0.45\,\text{m}\) hoch?',
     r'<p>(a) Ecken: \((0 \mid 0 \mid 0)\), \((3 \mid 0 \mid 0)\), \((0 \mid 6 \mid 0.9)\). \(%s\), \(0 \leq s, t \leq 1\). (b) \(6t = 4\), also \(t = \tfrac{2}{3}\); \(z = 0.9 \cdot \tfrac{2}{3} = 0.6\,\text{m}\). (c) \(0.9\,t = 0.45\), also \(t = 0.5\) und \(y = 3\): überall auf halber Länge, quer über die ganze Breite.</p>' % E((0, 0, 0), (3, 0, 0), (0, 6, 0.9)), fig5a),
    ('5b', 3, r'Ein rechteckiges Solarpanel hat die Ecken \(A%s\), \(B%s\) und \(D%s\) (in Metern); \(B\) und \(D\) sind die Nachbarecken von \(A\). (a) Stell die Gleichung der Panelfläche mit ihrem Bereich auf. (b) Berechne die vierte Ecke \(C\). (c) Berechne den Mittelpunkt des Panels.' % (p(1, 0, 2), p(5, 0, 2), p(1, 3, 4)),
     r'<p>(a) \(\overrightarrow{AB} = %s\), \(\overrightarrow{AD} = %s\): \(%s\), \(0 \leq s, t \leq 1\). (b) \(C\) gehört zu \(s = 1\), \(t = 1\): \(C(5 \mid 3 \mid 4)\). (c) Der Mittelpunkt gehört zu \(s = 0.5\), \(t = 0.5\): \((3 \mid 1.5 \mid 3)\).</p>' % (v(4, 0, 0), v(0, 3, 2), E((1, 0, 2), (4, 0, 0), (0, 3, 2))), ''),
    ('5c', 3, r'Das Pultdach einer Halle wird beschrieben durch \(%s\) mit \(0 \leq s, t \leq 1\) (in Metern). (a) Ein Lüftungsrohr steht senkrecht über dem Grundrisspunkt \((8 \mid 9)\). In welcher Höhe durchstösst es das Dach? (b) Eine Lampe hängt im Punkt \((10 \mid 4 \mid 5.5)\). Wie weit unter dem Dach hängt sie, senkrecht gemessen?' % E((0, 0, 5), (20, 0, 0), (0, 12, 3)),
     r'<p>(a) \(12t = 9\), also \(t = 0.75\); \(z = 5 + 3 \cdot 0.75 = 7.25\,\text{m}\). (b) Über \((10 \mid 4)\) ist \(t = \tfrac{4}{12} = \tfrac{1}{3}\) und das Dach \(5 + 3 \cdot \tfrac{1}{3} = 6\,\text{m}\) hoch. Die Lampe hängt \(6 - 5.5 = 0.5\,\text{m}\) darunter.</p><p class="komm">Gemeint ist der senkrechte Abstand nach oben, nicht der kürzeste Abstand zur Dachfläche — der wäre etwas kleiner und gehört nicht zu diesem Leitprogramm.</p>', ''),
    ('5d', 3, r'Die Platte eines Schreibpults ist \(1.2\,\text{m}\) breit und im Grundriss \(60\,\text{cm}\) tief. Ihre Vorderkante liegt \(70\,\text{cm}\) über dem Boden, ihre Hinterkante \(82\,\text{cm}\). (a) Leg ein Koordinatensystem fest und stell die Gleichung der Platte in Zentimetern auf. (b) Wie hoch liegt die Mitte der Platte? (c) Ein Stift liegt über dem Grundrisspunkt \((30 \mid 45)\). Wie hoch liegt er?',
     r'<p>(a) Ursprung am Boden unter der linken vorderen Ecke, \(x\) der Vorderkante entlang, \(y\) nach hinten, \(z\) nach oben, alles in Zentimetern (\(1.2\,\text{m} = 120\,\text{cm}\)): \(%s\), \(0 \leq s, t \leq 1\). (b) \(s = t = 0.5\): \(z = 70 + 12 \cdot 0.5 = 76\,\text{cm}\). (c) \(60t = 45\), also \(t = 0.75\); \(z = 70 + 12 \cdot 0.75 = 79\,\text{cm}\).</p><p class="komm">Wer \(1.2\) neben \(60\) und \(70\) in die Gleichung schreibt, mischt Meter und Zentimeter.</p>' % E((0, 0, 70), (120, 0, 0), (0, 60, 12)), ''),
    ('5e', 4, r'Ein rechteckiges Sonnensegel hat die Ecken \(A%s\), \(B%s\) und \(D%s\) (in Metern); \(B\) und \(D\) sind die Nachbarecken von \(A\). Ein Scheinwerfer steht im Bodenpunkt \(Q%s\) und strahlt in Richtung \(%s\). (a) Stell die Gleichung des Segels mit ihrem Bereich und die Gleichung des Lichtstrahls auf. (b) In welchem Punkt \(T\) trifft der Strahl die Ebene des Segels? (c) Trifft er das Segel? Begründe. (d) Der Scheinwerfer wird nach \((4 \mid -1 \mid 0)\) verschoben, die Richtung bleibt. Trifft der Strahl das Segel noch?' % (p(0, 0, 2), p(6, 0, 2), p(0, 3, 3.5), p(2, -1, 0), v(1, 1, 1)),
     r'<p>(a) \(\overrightarrow{AB} = %s\), \(\overrightarrow{AD} = %s\): \(%s\), \(0 \leq s, t \leq 1\). Strahl: \(%s\). (b) Gleichsetzen: \(x\): \(6s = 2 + r\). \(y\): \(3t = -1 + r\). \(z\): \(2 + 1.5t = r\). Aus \(y\): \(t = \tfrac{r - 1}{3}\). In \(z\): \(2 + 0.5(r - 1) = r\), also \(1.5 = 0.5r\) und \(r = 3\). Aus der Geraden: \(T(2 + 3 \mid -1 + 3 \mid 3) = T(5 \mid 2 \mid 3)\). (c) \(t = \tfrac{2}{3}\) und \(s = \tfrac{5}{6}\) liegen beide zwischen \(0\) und \(1\): Der Strahl trifft das Segel. (d) \(y\)- und \(z\)-Zeile bleiben gleich, also wieder \(r = 3\) und \(t = \tfrac{2}{3}\). \(x\): \(6s = 4 + 3 = 7\), also \(s = \tfrac{7}{6} \gt 1\): Der Strahl trifft die Ebene im Punkt \((7 \mid 2 \mid 3)\), neben dem Segel.</p><p class="komm">Für die Gerade braucht es einen eigenen Buchstaben (\(r\)): \(s\) und \(t\) gehören schon der Ebene.</p>'
     % (v(6, 0, 0), v(0, 3, 1.5), E((0, 0, 2), (6, 0, 0), (0, 3, 1.5)), G((2, -1, 0), (1, 1, 1))), ''),
])
k5 = kapitel(5, 'modellieren', 'Flächen modellieren', 55,
             r'Du beschreibst eine ebene Fläche aus Technik und Architektur — ein Dach, eine Rampe — mit einer Parametergleichung und ihrem Bereich, legst dazu Koordinatensystem und Einheit fest, berechnest die Höhe der Fläche über einem Grundrisspunkt und prüfst, ob eine schräge Gerade die Fläche trifft.',
             ('s4-3d-lp-modellieren', 'Flächen modellieren: das Flugdach'), sim5, ('s4-3d-lp-kontrolle-modellieren', 'Kontrollfragen zum Modellieren'),
             fest5, [uebung('dachhoehe', 'Höhe über dem Grundriss'), uebung('unter-dach', 'Auf dem Dach oder daneben?'), uebung('schraeg', 'Schräge Gerade trifft die Fläche')],
             auf5, f'<a href="{TS}#einstieg">Themenseite 4.3d, Einstieg (Pultdach)</a>, <a href="{TS}#anim-dachflaeche">Animation «Dachfläche»</a> und <a href="{TS}#aufgaben">Aufgaben A4 und A5</a>', komp='K5 modellieren')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/ebenen-im-raum/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.3d · Kapitel 1–5</span><span class="zeit">≈ 45 min · 26 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Rechenweg; Taschenrechner erlaubt.<br>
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
            <tr><td>18 – 22 P</td><td>Das schwächste Kapitel nochmals: Tüfteln und Übungen des Kapitels, in dem du die meisten Punkte verloren hast.</td></tr>
            <tr><td>12 – 17 P</td><td>Zurück zu den Kapiteln aller Aufgaben, in denen du Punkte verloren hast.</td></tr>
            <tr><td>0 – 11 P</td><td>Zurück zu Kapitel 1 und von dort der Reihe nach weiter.</td></tr>
          </table>
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2 (die Punktprobe in b mit Kapitel 3); G3 → 3 (der Vergleich zweier Ebenen in b mit Kapitel 4); G4 → 4; G5 → 5 (das Gleichungssystem in b mit Kapitel 4)</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-3d">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/ebenen.html">Lernpfad 4.3d Ebenen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>

    <section class="kap" id="weiter">
      <h2 id="weiter-titel">Weiter</h2>
      <p>Mit den Ebenen endet die Vektorgeometrie dieses Lehrmittels. Zum Wiederholen der ganzen Reihe: <a href="{LP_A}">Vektoren: Begriff und Komponenten</a> (4.3a), <a href="{LP_B}">Skalarprodukt</a> (4.3b), <a href="{LP_C}">Geraden im Raum</a> (4.3c).</p>
      <p>Nicht in diesem Leitprogramm: die Normalenform und die Koordinatenform der Ebene, das Vektorprodukt, der Abstand eines Punkts von einer Ebene, der Winkel zwischen Gerade und Ebene in Koordinaten und die Berechnung der Schnittgeraden zweier Ebenen. Zum Weiterüben: die Vertiefungsaufgabe <a href="{TS}#aufgaben">A7 a und b</a> der Themenseite (eine Drohne trifft schräg auf das Dach) — sie verbindet Kapitel 4 und 5. Auf der Themenseite 4.3d findest du den <a href="{TS}#normalenvektor">Normalenvektor</a> mit der Normalenform als Ausblick und den Winkel am Boden bei den <a href="{TS}#koordinatenebene">Koordinatenebenen</a>; verlangt ist das hier nicht.</p>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Ebenen im Raum, Version 1.0 (27.12.2026). Gebaut aus scripts/lp/ebenen-im-raum/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Bauweise wie das Leitprogramm
     Raumgeometrie-Grundlagen (Arbeitsbereich mit Aufgabenleiste, Raumbilder mit raum.py und seite.js).

     Teilgebiet 4.3d «Ebenen» ist eine Ergänzung des TALS-Lehrmittels, kein Teil des RLP-BM 2030: Der Rahmenlehrplan
     (Schwerpunktfach, Lerngebiet 4 Geometrie, Teilgebiet 4.3 Vektorgeometrie, gedruckte Seite 81) führt Vektoren,
     Skalarprodukt und Geraden auf und endet bei der gegenseitigen Lage von Geraden und bei Längen-, Winkel- und
     Abstandsproblemen; Ebenen nennt er nicht. Die Kompetenzen stammen darum aus der Box der Themenseite 4.3d, wörtlich:
       K1  die Parametergleichung einer Ebene aus einem Punkt und zwei Richtungen oder aus drei Punkten aufstellen
       K2  mit der Punktprobe prüfen, ob ein Punkt in einer Ebene liegt (lineares Gleichungssystem)
       K3  den Durchstosspunkt einer Geraden durch eine Ebene berechnen und Sonderfälle (parallel, in der Ebene) erkennen
       K4  die gegenseitige Lage von Gerade und Ebene sowie von zwei Ebenen beschreiben
       K5  ebene Flächen aus Technik und Architektur (Dächer, Rampen) vektoriell modellieren
     Kein Vermerk «auch ohne Hilfsmittel»: Taschenrechner erlaubt, gebraucht wird er kaum (alle Systeme von Hand lösbar).

     a) Kompetenzmatrix (Teilkompetenz | ohne HM? | Kapitel | Arbeitsbereich/Übung | Kapitelaufgaben | Gesamttest):
       K1 aus Punkt und zwei Richtungen: Gleichung lesen, Punkt zu (s; t), nicht kollinear | nein | 1 | sim1 A1–A6,
          ebenenpunkt, spannt-auf | 1a–1d | G1
       K1 aus drei Punkten: Spannvektoren AB, AC; nicht eindeutig; drei Punkte auf einer Geraden | nein | 2 | sim2 A1–A6,
          spannvektoren, drei-punkte | 2a–2d | G2
       K2 Punktprobe; fehlende Koordinate | nein | 3 | sim3 A1–A5, punktprobe, komponente | 3a–3d | G3
       K3 Durchstosspunkt, Sonderfälle am Ergebnis des Systems | nein | 4 | sim4 A1–A4, durchstoss, lage-ge | 4a–4c | G4 (a), (b), (c)
       K4 Lage Gerade–Ebene, Lage zweier Ebenen (beschreiben) | nein | 4 | sim4 A3–A5, lage-ge, lage-ee | 4b–4e | G4 (b), (c), G3 (b)
       K5 Fläche modellieren: Koordinatensystem, Einheit, Bereich, Höhe über Grundrisspunkt, schräge Gerade trifft die Fläche | nein | 5 | sim5 A1–A6,
          dachhoehe, unter-dach, schraeg | 5a–5e | G5
     Kein Kapitelziel ohne Gesamttestaufgabe. Neue Bauart (11 von 26 Punkten, nach der Durchsicht vom 27.12.2026): G1 (b)
     umgekehrt gefragt (für welches k keine Ebene) mit Deutung, G2 (b) Fehlersuche, G3 (a) Lücke in einer vorgerechneten
     Punktprobe finden, G3 (b) «dieselbe Ebene?» zeigen, G4 (b) Gerade liegt in der Ebene (0 = 0), G4 (c) einen Fehlschluss
     widerlegen. G5 (b) schräge Stütze mit Bereich: Die Bauart wird in Festhalten 5 mit Schritten gezeigt und in der Übung
     «schraeg» und in Aufgabe 5e geübt (andere Zahlen, andere Einkleidung).

     b) Planungstabelle (Kapitel | Lernziel | Clips | Erkundung | Beispiel (Quelle) | Häufiger Fehler | min):
       0 Vorwissen    | Vektor zwischen Punkten, Linearkombination, kollinear, Gerade, 2×2-System |
                        s4-3a-vektoroperationen, s4-3c-gerade-im-raum | — | — | — | 10
       1 Aufspannen   | Parametergleichung, Punkt zu (s; t), nicht kollinear | s4-3d-lp-aufspannen,
                        -kontrolle-aufspannen | sim1 (s, t, v drehen, Ansicht) | A(1|0|1), u(2|1|0), v(0|1|2) (eigenes) |
                        Stützpunkt vergessen, s/t vertauscht, kollinear nur bei gleichen Vektoren | 40
       2 Drei Punkte  | u = AB, v = AC, Kontrolle, nicht eindeutig, Gerade | s4-3d-lp-drei-punkte,
                        -kontrolle-drei-punkte | sim2 (Höhe von C, Ansicht) | A(2|0|1), B(4|1|2), C(1|3|3) (eigenes) |
                        Ortsvektoren als Spannvektoren, Summe statt Differenz, AB und BA, Stützpunkt nicht in der Ebene | 35
       3 Punktprobe   | zwei Gleichungen bestimmen, dritte testet; fehlende Koordinate | s4-3d-lp-punktprobe,
                        -kontrolle-punktprobe | sim3 (s, t, Höhe von P, Ansicht) | E: (1|0|2) + s(2|1|0) + t(1|3|1),
                        P(6|5|3), Q(6|5|4) (eigenes) | nach zwei Gleichungen aufhören | 45
       4 Durchstoss   | 3×3-System für r, s, t; Widerspruch → echt parallel; wahre Aussage → in E; zwei Ebenen |
                        s4-3d-lp-durchstoss, -kontrolle-durchstoss | sim4 (Steigung c, Höhe h, Ansicht) |
                        E: (1|0|0) + s(1|1|0) + t(0|1|2), g: (0|4|6) + r(1|−1|−2), D(2|2|2) (eigenes) |
                        gleicher Buchstabe, r in E eingesetzt, «kein Spannvektor, also schneidend» | 75
                        (drei Übungen mit 3×3-Systemen von Hand und 14 Punkte Aufgaben; nicht geteilt, weil Gerade–Ebene
                        und Ebene–Ebene dieselbe Idee tragen: «lässt sich kombinieren?» und Punktprobe)
       5 Modellieren  | Koordinatensystem, Einheit, Ecken, Bereich 0 ≤ s, t ≤ 1, Höhe über (x | y) |
                        s4-3d-lp-modellieren, -kontrolle-modellieren | sim5 (Grundriss x, y, Hinterkante, Ansicht) |
                        Flugdach 8 m × 4 m, 3 m bis 5 m (eigenes); Arbeitsbereich: Pultdach der Themenseite (Einstieg) |
                        y statt t, Einheiten gemischt, Bereich vergessen | 55
                        (dazu das Beispiel «schräge Stange» mit Schritten, die Übung schraeg und Aufgabe 5e)
       Gesamttest 45. Summe 305 min, rund 7 Lektionen.
     Feste Aufgaben und Sperrliste der Übungen: scripts/lp/ebenen-im-raum/README.md, sperre.py, seite.js (SPERRE).

     c) Kern: alles oben. Bewusst weggelassen (→ Abschnitt «Weiter»): Normalenform und Koordinatenform (auf der
        Themenseite nur Ausblick), Vektorprodukt, Abstand Punkt–Ebene, Winkel Gerade–Ebene in Koordinaten, Berechnung der
        Schnittgeraden zweier Ebenen (die Lage zweier Ebenen wird nur beschrieben, wie in der Kompetenz K4);
        Die Vertiefungsaufgabe A7 der Themenseite (Drohne) ist im Abschnitt «Weiter» zum Weiterüben genannt. Dreieckige Flächen (Bereich s + t ≤ 1) kommen nicht vor.

     d) Konventionen wie auf den Themenseiten 4.3a–d: Vektoren als Spalten, Punkte als (x | y | z); Ebene
        E: r = r_A + s·u + t·v mit s, t ∈ ℝ; Gerade mit dem Parameter r; «Spannvektoren» (die Themenseite sagt
        «Richtungsvektoren (auch Spannvektoren genannt)»); Lagen in den Worten der Themenseite (schneidend · echt parallel ·
        enthalten; Schnittgerade · echt parallel · identisch). Abweichungen und Ungenauigkeiten der Themenseite (gemeldet,
        nicht übernommen): (1) Ihr Clip «Vektoren: die Ebene» (s4-3d-ebene) stellt die Ebene über den Normalenvektor vor,
        während die Seite selbst bei der Parameterform bleibt und die Normalenform nur als Ausblick nennt — das
        Leitprogramm verweist nicht auf diesen Clip. (2) Ihr «Parallel-Test» für zwei Ebenen («beide Spannvektoren der
        einen Ebene lassen sich aus denen der anderen kombinieren») sagt nicht, wie man das prüft; hier steht das
        Verfahren dabei (drei Gleichungen für zwei Faktoren, wie bei der Punktprobe).

     Rechnerangabe: Das Leitprogramm macht keine Aussage zum TI-30X Pro MathPrint. Der einzige passende Rechnerclip
     (clips/g2-3-ti30x-sys-solv.json) führt ein System mit zwei Unbekannten vor; für drei Unbekannte ist nichts belegt,
     darum sind alle Systeme so gewählt, dass sie sich von Hand durch Einsetzen lösen lassen.

     Farben: Spannvektor u und Parameter s blau, Spannvektor v und Parameter t orange, der gesuchte Punkt und das
     Ergebnis grün, die Ebene violett getönt, die Gerade g und gegebene Punkte dunkel, Fehler rot.
     Muster je Kapitel: ① Einführungsclip → ② Arbeitsbereich mit Aufgabenleiste → ③ Kontrollclip mit Fragen →
     Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/ebenen-im-raum/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Ebenen im Raum</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — rund sieben Lektionen.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.3d · Ergänzung TALS</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Aufspannen</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Drei Punkte</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Punktprobe</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Gerade trifft Ebene</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Modellieren</span></a></li>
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
          <li><b>② Tüfteln:</b> Im Arbeitsbereich verschiebst du Punkte, schwenkst Vektoren und Geraden und gibst Ergebnisse ein — er zeigt ✓, wenn es stimmt. Mit «Ansicht drehen» siehst du die Ebene von einer anderen Seite.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, dann Lösung aufklappen, vergleichen und abhaken.</li>
        </ol>
        <p>Taschenrechner erlaubt; nötig ist er kaum. Vektoren stehen als Spalten, Punkte als \\((x \\mid y \\mid z)\\). Die Ebene hat die Parameter \\(s\\) und \\(t\\), die Gerade den Parameter \\(r\\).</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">Teilgebiet 4.3d ist eine Ergänzung des TALS-Lehrmittels, kein Teilgebiet des RLP-BM 2030: Der Rahmenlehrplan führt in der Vektorgeometrie (Schwerpunktfach, Teilgebiet 4.3) Vektoren, Skalarprodukt und Geraden auf, Ebenen nennt er nicht. Die Kompetenzen der Themenseite — Taschenrechner erlaubt:</p>
        <ul>
          <li><b>K1</b> die Parametergleichung einer Ebene aus einem Punkt und zwei Richtungen oder aus drei Punkten aufstellen — Kapitel 1 und 2</li>
          <li><b>K2</b> mit der Punktprobe prüfen, ob ein Punkt in einer Ebene liegt (lineares Gleichungssystem) — Kapitel 3</li>
          <li><b>K3</b> den Durchstosspunkt einer Geraden durch eine Ebene berechnen und Sonderfälle (parallel, in der Ebene) erkennen — Kapitel 4</li>
          <li><b>K4</b> die gegenseitige Lage von Gerade und Ebene sowie von zwei Ebenen beschreiben — Kapitel 4</li>
          <li><b>K5</b> ebene Flächen aus Technik und Architektur (Dächer, Rampen) vektoriell modellieren — Kapitel 5</li>
        </ul>
        <p class="rlp-quelle">Auswahl und Notation folgen der <a href="''' + TS + '''">Themenseite 4.3d</a>. Vorausgesetzt sind die Leitprogramme <a href="''' + LP_A + '''">Vektoren: Begriff und Komponenten</a> (SP 4.3a), <a href="''' + LP_C + '''">Geraden im Raum</a> (SP 4.3c) und <a href="gleichungssysteme.html">Gleichungssysteme</a> (GF 2.3).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Ebenen im Raum · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten: Vorwissen 10 · K1 40 · K2 35 · K3 45 · K4 75 · K5 55 · Gesamttest 45 = 305 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Satzzeichen nach einer Formel nicht allein auf die nächste Zeile umbrechen lassen (360 px): Formel und Zeichen zusammenhalten.
body = re.sub(r'(\\\((?:(?!\\\)).)*\\\))([.,;:?!»)]+)(?=[\s<])', r'<span class="nb">\1\2</span>', body)
# Sperrliste der Zufallsübungen: maschinell aus allen festen Aufgaben (sperre.py), hier in seite.js eingesetzt.
import sperre  # noqa: E402
JS = open(SP + 'seite.js').read()
assert JS.count('[/*FEST*/]') == 1
JS = JS.replace('[/*FEST*/]', json.dumps(sperre.fest(body), ensure_ascii=False))
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + JS + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen; Sperrliste', len(sperre.fest(body)), 'Schlüssel')
