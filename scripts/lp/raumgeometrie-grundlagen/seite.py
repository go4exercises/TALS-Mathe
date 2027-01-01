"""Baut leitprogramme/raumgeometrie-grundlagen.html aus einer Kapitelbeschreibung (26.12.2026).

  python3 scripts/lp/raumgeometrie-grundlagen/seite.py

Leitprogramm zur Themenseite SP 4.1 Geometrie: Grundlagen (räumliche Geometrie), im Kapitelmuster und mit dem
Geometrie-Arbeitsbereich des Leitprogramms Geometrie-Grundlagen (GF 5.1). Liest Kopf (inkl. <style>) und Grundskript aus
der bestehenden Seite, ersetzt Inhalt, eigenes CSS (seite.css) und Seitenskript (seite.js) und schreibt die Seite neu.
Beim ersten Lauf kommt das Gerüst aus leitprogramme/geometrie-grundlagen.html. Wiederholbar; ein vorhandener SEO-Block
(von build-seo.py, mit JSON-LD) bleibt unangetastet. Raumbilder der Aufgaben rechnet raum.py. Siehe README.md.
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
from raum import Sicht, kanten, kreuz, sub, skal, norm  # noqa: E402

ZIEL = R + 'leitprogramme/raumgeometrie-grundlagen.html'
NAME = 'Raumgeometrie-Grundlagen'
SCHLUESSEL = 'lp-raumgeometrie-grundlagen-'
MARKE_CSS = '\n/* ════════ Raumgeometrie-Grundlagen'
MARKE_JS = '<script>\n/* Leitprogramm Raumgeometrie-Grundlagen —'
# Unverlinkt bis zur Freischaltung (HOWTO-leitprogramme §13/§15): build-seo.py schreibt den Block neu, sobald die Seite
# dort eingetragen ist. Nur beim ersten Lauf gesetzt — einen vorhandenen Block (mit JSON-LD) nie überschreiben.
SEO_LEER = ('<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->\n'
            '<meta name="robots" content="noindex, nofollow">\n<!-- SEO:ENDE -->')

if os.path.exists(ZIEL):
    alt = open(ZIEL).read()
else:                                                          # erster Lauf: Gerüst vom Vorbild
    alt = open(R + 'leitprogramme/geometrie-grundlagen.html').read()
    a, b = alt.index('<!-- SEO:ANFANG'), alt.index('<!-- SEO:ENDE -->') + len('<!-- SEO:ENDE -->')
    alt = alt[:a] + SEO_LEER + alt[b:]
    alt = re.sub(r'<title>.*?</title>', '<title>Leitprogramm ' + NAME + '</title>', alt, count=1)
    alt = alt.replace('lp-geometrie-grundlagen-', SCHLUESSEL)

kopf = alt[:alt.index('</style>')]
for marke in ('\n/* ════════ Geometrie-Grundlagen', MARKE_CSS):
    if marke in kopf:
        kopf = kopf[:kopf.index(marke)]
kopf = kopf.rstrip('\n') + '\n\n'
i = alt.index('<script>\n  window.MathJax')
j = min(k for k in (alt.find('<script>\n/* Leitprogramm Geometrie-Grundlagen —'), alt.find(MARKE_JS)) if k > 0)
basis = alt[i:j]
# Footer erzeugt scripts/build-seo.py: hier nur leere FUSS-Marken; nach der Freischaltung `python3 scripts/build-seo.py`.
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
      <div class="kap-meta"><span class="marker">Kapitel {n}</span><span class="abz abz-sf">SP 4.1 · {komp}</span><span class="zeit">≈ {zeit} min</span></div>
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


TS = '../schwerpunkt/s4-1-grundlagen.html'


def fig(daten, fenster, breite=220, hoehe=150, karo=False):
    """Figur zu einer Aufgabe; daten: Liste wie in seite.js («Figuren zu den Aufgaben»)."""
    return (f'\n            <div class="mini-reihe"><svg class="geo-mini" data-fenster="{fenster}" data-breite="{breite}" data-hoehe="{hoehe}"'
            f'{" data-karo=\"ja\"" if karo else ""} data-fig="{html.escape(json.dumps(daten, ensure_ascii=False), quote=True)}"></svg></div>')


def r3(p):
    return [round(p[0], 3), round(p[1], 3)]


# ------------------------------------------------------------------ Raumbilder der Aufgaben (raum.py)
def quader(a, b, c):
    """Quader ABCDEFGH: Boden ABCD (A vorn links, B vorn rechts, C hinten rechts, D hinten links), E über A."""
    P = {'A': (0, 0, 0), 'B': (a, 0, 0), 'C': (a, b, 0), 'D': (0, b, 0), 'E': (0, 0, c), 'F': (a, 0, c), 'G': (a, b, c), 'H': (0, b, c)}
    return P, ['ADCB', 'EFGH', 'ABFE', 'BCGF', 'CDHG', 'DAEH']


def pyramide(a, h):
    """Gerade quadratische Pyramide ABCDS; M Mittelpunkt der Grundfläche, N Mitte von BC."""
    P = {'A': (0, 0, 0), 'B': (a, 0, 0), 'C': (a, a, 0), 'D': (0, a, 0), 'S': (a / 2, a / 2, h)}
    return P, ['ADCB', 'ABS', 'BCS', 'CDS', 'DAS'], {'M': (a / 2, a / 2, 0), 'N': (a, a / 2, 0)}


def dach(b, t, f):
    """Satteldach als liegendes Prisma: Traufen AB (vorn) … Breite b in x, Länge t in y, First f über der Mitte.
    Ecken: A, B vorn unten; D, C hinten unten; P, Q Firstenden vorn und hinten."""
    P = {'A': (0, 0, 0), 'B': (b, 0, 0), 'C': (b, t, 0), 'D': (0, t, 0), 'P': (b / 2, 0, f), 'Q': (b / 2, t, f)}
    return P, ['ADCB', 'ABP', 'BCQP', 'DQC', 'ADQP'[::-1]]


def raumfig(P, FL, sicht, extra=(), breite=230, hoehe=170, namen=None, zusatz=None, rand=0.8):
    """Raumbild als Figur: sichtbare Flächen getönt, sichtbare Kanten ausgezogen, verdeckte gestrichelt.
    extra: ('s', X, Y, cls) Strecke · ('f', [X, …], cls) Fläche · ('t', X, Text, cls, dx, dy, anker) · ('n', X, '1')
    Nummer · ('p', X) Punkt · ('w', S, X, Y, Text, rpx, cls) Winkel · ('r', S, X, Y) rechter Winkel im Raum.
    Punkte als Name ('A', auch aus zusatz) oder als Koordinaten (x, y, z)."""
    alle = dict(P)
    alle.update(zusatz or {})
    namen_ = list(P)
    V = [P[k] for k in namen_]
    F = [[namen_.index(c) for c in f] for f in FL]

    def p3(x):
        return alle[x] if isinstance(x, str) else x

    def p2(x):
        return sicht.p(p3(x))
    dat = []
    for f in F:
        if skal(kreuz(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]])), sicht.d) > 1e-9:
            dat.append(['f', [r3(sicht.p(V[k])) for k in f], 'r-flaeche'])
    for u, v, s in kanten(V, F, sicht):
        dat.append(['s', r3(sicht.p(V[u])), r3(sicht.p(V[v])), 'figur-linie' if s else 'verdeckt'])
    for e in extra:
        if e[0] == 's':
            dat.append(['s', r3(p2(e[1])), r3(p2(e[2])), e[3]])
        elif e[0] == 'f':
            dat.insert(0, ['f', [r3(p2(x)) for x in e[1]], e[2]])
        elif e[0] == 't':
            dat.append(['t', r3(p2(e[1])), e[2]] + list(e[3:]))
        elif e[0] == 'n':
            dat.append(['n', r3(p2(e[1])), e[2]])
        elif e[0] == 'p':
            dat.append(['p', r3(p2(e[1]))])
        elif e[0] == 'w':
            dat.append(['w', r3(p2(e[1])), r3(p2(e[2])), r3(p2(e[3]))] + list(e[4:]))
        elif e[0] == 'r':
            S_, X, Y = p3(e[1]), p3(e[2]), p3(e[3])
            q = e[4] if len(e) > 4 else 0.45
            u = [k / norm(sub(X, S_)) * q for k in sub(X, S_)]
            v = [k / norm(sub(Y, S_)) * q for k in sub(Y, S_)]
            a_ = tuple(S_[k] + u[k] for k in range(3))
            b_ = tuple(S_[k] + u[k] + v[k] for k in range(3))
            c_ = tuple(S_[k] + v[k] for k in range(3))
            dat.append(['s', r3(sicht.p(a_)), r3(sicht.p(b_)), 'g-rechts3'])
            dat.append(['s', r3(sicht.p(b_)), r3(sicht.p(c_)), 'g-rechts3'])
    pts = [sicht.p(v) for v in alle.values()]
    bildregel(dat, {k: sicht.p(P[k]) for k in P}, pts, breite, hoehe, rand)
    mx, my = sum(p[0] for p in sicht.p_liste(V)) / len(V), sum(p[1] for p in sicht.p_liste(V)) / len(V)
    for k in (namen if namen is not None else list(alle)):
        q = sicht.p(alle[k])
        ux, uy = q[0] - mx, q[1] - my
        l_ = math.hypot(ux, uy) or 1
        dat.append(['t', r3(q), k, 'ecke', round(11 * ux / l_, 1), round(-11 * uy / l_ + 4, 1)])
    x0, x1 = min(p[0] for p in pts) - rand, max(p[0] for p in pts) + rand
    y0, y1 = min(p[1] for p in pts) - rand, max(p[1] for p in pts) + rand
    span = max(x1 - x0, (y1 - y0) * breite / hoehe)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return fig(dat, '%.3f,%.3f,%.3f' % (cx - span / 2, cx + span / 2, cy - span * hoehe / breite / 2), breite, hoehe)


def bildregel(dat, ecken, pts, breite, hoehe, rand):
    """Bildregel (README «Fast-Deckungen vermeiden»): Keine gezeichnete Strecke läuft näher als 8 px an einer fremden Ecke
    vorbei, keine getönte Fläche ist schmaler als 12 px. Bricht den Bau ab, wenn eine Figur dagegen verstösst."""
    x0, x1 = min(p[0] for p in pts) - rand, max(p[0] for p in pts) + rand
    y0, y1 = min(p[1] for p in pts) - rand, max(p[1] for p in pts) + rand
    px = breite / max(x1 - x0, (y1 - y0) * breite / hoehe)

    def ab(q, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
        return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy) * px
    linien = [(e[1], e[2]) for e in dat if e[0] == 's' and e[3] != 'g-rechts3']
    for e in dat:
        if e[0] == 'f' and e[2] in ('r-ebene', 'r-hilfsdreieck'):
            q = e[1]
            linien += [(q[i], q[(i + 1) % len(q)]) for i in range(len(q))]
            fl = abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
            lg = max(math.dist(u, v) for u in q for v in q)
            assert fl / lg * px >= 12, ('Fläche zu schmal', e[2], round(fl / lg * px, 1))
    for name, q in ecken.items():
        for a, b in linien:
            if math.dist(q, a) * px < 1.5 or math.dist(q, b) * px < 1.5:
                continue
            assert ab(q, a, b) >= 8, ('Strecke zu nah an Ecke', name, a, b, round(ab(q, a, b), 1))


def flach(n0, n1, n2, t_an, t_geg, t_hyp, k1, k2, winkel='φ', gesucht='hyp', breite=190):
    """Hilfsdreieck flach herausgezeichnet: rechter Winkel bei n1 (unten rechts), Winkel bei n0 (unten links), n2 oben.
    k1, k2: Katheten (bestimmen nur die Form; sehr flache und sehr steile Dreiecke werden für die Skizze gestaucht).
    gesucht: 'hyp', 'winkel' oder beides ('hyp winkel') — grün angeschrieben."""
    B = 6.0
    H = B * min(max(k2 / k1, 0.38), 1.15)
    hoehe = round(breite * (H + 2.3) / (B + 3.4))
    X0, X1, X2 = [0, 0], [B, 0], [B, round(H, 3)]
    gl = lambda was: 'loes' if was in gesucht else 'mass'
    dat = [['v', [X0, X1, X2], 'r-hilfsdreieck'], ['r', X1, [-1, 0], [0, 1]],
           ['t', X0, n0, 'ecke', -10, 6], ['t', X1, n1, 'ecke', 10, 8], ['t', X2, n2, 'ecke', 9, -4],
           ['t', [B / 2, 0], t_an, 'mass', 0, 15], ['t', [B, H / 2], t_geg, 'mass', 8, 4, 'start'],
           ['t', [B / 2, H / 2], t_hyp, gl('hyp'), -8, -6, 'end']]
    if winkel:
        dat.insert(1, ['w', X0, X1, X2, winkel, 24, 'w-b' if 'winkel' in gesucht else 'w-a'])
    return fig(dat, '%.3f,%.3f,%.3f' % (-1.7 - (2.2 if len(t_hyp) > 6 else 0), B + 1.7 + (1.2 if len(t_geg) > 4 else 0), -1.1), breite + (40 if len(t_hyp) > 6 else 0), hoehe)


SKIZZE = ('<p class="komm"><b>Skizze prüfen:</b> ☐ rechter Winkel markiert · ☐ bekannte Längen angeschrieben · ☐ Gesuchtes markiert · '
          '☐ verdeckte Kanten gestrichelt. Schön muss die Skizze nicht sein — aber diese vier Dinge müssen stimmen.</p>')
Sicht.p_liste = lambda self, V: [self.p(v) for v in V]
SB = Sicht('schraeg', al=45, q=0.5)         # Schrägbild 45°, q = 1/2
OR = Sicht('ortho', 32, 20)                 # senkrechte Parallelprojektion, leicht von rechts oben
QU, QF = quader(5, 4, 3)                    # Quader für die Lage-Aufgaben (ohne Masse)

# ------------------------------------------------------------------ Kapitel 0 · Vorwissen
k0 = '''
    <section class="kap" id="k0">
      <div class="kap-meta"><span class="marker">Kapitel 0</span><span class="abz abz-sf">Vorwissen · GF 5.1–5.3</span><span class="zeit">≈ 10 min</span></div>
      <h2 id="vorwissen">Vorwissen</h2>
      <p class="ziel">Satz des Pythagoras, Winkel aus zwei Katheten mit dem Tangens, die Diagonale im Quadrat und die Teile von Würfel und Quader. Dieses Leitprogramm rechnet damit, es leitet nichts davon neu her. Wenn etwas wackelt: zuerst die Clips, dann die Stelle, die bei der Lösung steht.</p>
      <div class="duo">
      ''' + clipkarte('g5-2a-pythagoras', 'Dreieck: der Satz des Pythagoras') + '''
      ''' + clipkarte('g5-3-winkel-bestimmen', 'Trigonometrie: den Winkel zurückrechnen') + '''
      </div>
''' + test('t0', 'Vortest', 10, [
    ('0a', 2, r'Ein Rechteck ist \(40\,\text{cm}\) lang und \(9\,\text{cm}\) breit. Wie lang ist seine Diagonale?',
     r'<p>Die Diagonale ist die Hypotenuse: \(\sqrt{40^2 + 9^2} = \sqrt{1681} = 41\,\text{cm}\).</p><p class="komm">Ausführlich: <a href="dreiecke.html#k4">Leitprogramm Dreiecke, Kapitel 4</a>.</p>', ''),
    ('0b', 2, r'Ein rechtwinkliges Dreieck hat die Hypotenuse \(13\,\text{cm}\) und eine Kathete von \(5\,\text{cm}\). Wie lang ist die andere Kathete?',
     r'<p>\(\sqrt{13^2 - 5^2} = \sqrt{144} = 12\,\text{cm}\).</p><p class="komm">Die Hypotenuse ist die längste Seite: Eine Kathete ist immer kürzer. Diese Schranke braucht Kapitel 5.</p>', ''),
    ('0c', 2, r'In einem rechtwinkligen Dreieck liegt dem Winkel \(\varphi\) die Kathete \(5\,\text{cm}\) gegenüber, die andere Kathete misst \(8\,\text{cm}\). Wie gross ist \(\varphi\) (zwei Dezimalen)?',
     r'<p>\(\tan\varphi = \tfrac{5}{8}\), also \(\varphi = \arctan\tfrac{5}{8} \approx 32.01°\).</p><p class="komm">Der Rechner muss dazu in Grad rechnen; seine Kopfzeile zeigt DEG oder RAD. Ausführlich: <a href="trigonometrische-berechnungen.html#k2">Leitprogramm Trigonometrische Berechnungen, Kapitel 2</a>.</p>', ''),
    ('0d', 2, r'Ein Quadrat hat die Seitenlänge \(6\,\text{cm}\). Wie lang ist seine Diagonale — exakt und auf zwei Dezimalen? Wie weit ist es vom Mittelpunkt bis zu einer Ecke?',
     r'<p>\(\sqrt{6^2 + 6^2} = 6\sqrt{2} \approx 8.49\,\text{cm}\). Vom Mittelpunkt zur Ecke ist es die halbe Diagonale: \(3\sqrt{2} \approx 4.24\,\text{cm}\).</p><p class="komm">Die halbe Diagonale brauchen die Kapitel 3 und 4 bei der Pyramide.</p>', ''),
    ('0e', 2, r'Wie viele Ecken, Kanten und Flächen hat ein Quader? Welche Form haben seine Flächen?',
     r'<p>\(8\) Ecken, \(12\) Kanten, \(6\) Flächen. Jede Fläche ist ein Rechteck; gegenüberliegende Flächen sind gleich. Beim Würfel sind es sechs gleiche Quadrate.</p>', ''),
], zwei=True) + '''
      <p class="komm">Weniger als 7 von 10 Punkten: zuerst die Clips oben und die verlinkten Kapitel, dann Kapitel 1. Skizzieren und Plausibilität in der Ebene: <a href="geometrie-grundlagen.html">Leitprogramm Geometrie: Grundlagen</a> (GF 5.1).</p>
    </section>'''

# ------------------------------------------------------------------ Kapitel 1 · Schrägbild und Netz
sim1 = bereich(1, 'Schrägbild eines Quaders auf Karopapier; die Tiefenkanten laufen unter dem Winkel alpha nach hinten und sind mit dem Faktor q verkürzt',
               regler('s1', 'al', 'Winkel α', 15, 60, 15, 45, 'orange', '°') + '\n          '
               + regler('s1', 'q', 'Faktor q', 0.25, 1, 0.25, 0.5, 'orange'))
fest1 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Schrägbild und Netz</div>
          <p>Ein <b>Schrägbild</b> zeichnet einen Körper so auf das Blatt:</p>
          <ul>
            <li>Die <b>Frontfläche</b> und alles, was parallel zur Bildebene liegt (auch die Rückwand), erscheint in <b>wahrer Grösse</b>: Längen und Winkel stimmen.</li>
            <li>Kanten, die senkrecht dazu <b>in die Tiefe</b> laufen, werden unter dem Winkel \(\alpha\) gegen die Waagrechte gezeichnet und mit dem Faktor \(q\) verkürzt:
              \[ \text{Bildlänge} = q \cdot \text{wahre Länge} \]
              Üblich ist \(\alpha = 45°\) mit \(q = \tfrac{1}{2}\).</li>
            <li>Verdeckte Kanten werden gestrichelt.</li>
          </ul>
          <p><b>Sicher wahr</b> ist im Schrägbild nur, was parallel zur Bildebene liegt. Alles andere — Tiefenkanten, die Diagonalen von Boden, Deckfläche und Seitenflächen, Raumdiagonalen und die Winkel dazwischen — zeigt das Bild im Allgemeinen verzerrt; stimmt eine solche Länge im Bild doch einmal, ist das Zufall. Solche Längen und Winkel werden darum <b>gerechnet, nie gemessen</b>, und zwar mit den wahren Massen.</p>
          <p>Immer erhalten bleiben zwei Dinge: Parallelen bleiben parallel, und der Mittelpunkt einer Strecke bleibt ihr Mittelpunkt (Teilverhältnisse auf einer Geraden stimmen).</p>
          <p>Ein <b>Netz</b> ist die Oberfläche eines Körpers, aufgeschnitten und in die Ebene geklappt. Im Netz erscheint jede Fläche in wahrer Grösse. Das Netz eines Quaders besteht aus sechs Rechtecken, je zwei davon gleich.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Tiefenkanten unverkürzt zeichnen — oder die Front mitverkürzen.</p>
          <p>Einen Winkel aus dem Bild ablesen: Der rechte Winkel im Boden erscheint als \(45°\) oder \(135°\).</p>
          <p>Eine Diagonale im Bild abmessen oder mit der Bildlänge der Tiefenkante rechnen.</p>
        </div>
      </div>'''
P1a, F1a = quader(8, 5, 4)
fig1a = raumfig(P1a, F1a, SB, [('t', (4, 0, 0), '8 cm', 'mass', 0, 13), ('t', (8, 2.5, 0), '2.5 cm', 'mass', 8, 8, 'start'), ('t', (0, 0, 2), '4 cm', 'mass', -6, 4, 'end')], 250, 150, rand=1.5)
P1b, F1b = quader(5, 5, 5)
fig1b = raumfig(P1b, F1b, SB, [('s', 'B', 'F', 'kandidat-linie'), ('s', 'B', 'C', 'kandidat-linie'), ('s', 'B', 'G', 'kandidat-linie'),
                               ('n', (5, 0, 2.5), '1'), ('n', (5, 2.5, 0), '2'), ('n', (5, 2.5, 2.5), '3')], 220, 185, rand=1.1)
# 1d: Front (7 × 4) und Deckfläche (7 × 2) nebeneinander geklappt; Weg von A (0 | 0) nach G (7 | 6)
fig1d = [['v', [[0, 0], [7, 0], [7, 4], [0, 4]], 'netz'], ['v', [[0, 4], [7, 4], [7, 6], [0, 6]], 'netz'], ['s', [0, 0], [7, 6], 'weg-linie'],
         ['t', [0, 0], 'A', 'ecke', -9, 10], ['t', [7, 0], 'B', 'ecke', 9, 10], ['t', [7, 4], 'F', 'ecke', 10, 4], ['t', [0, 4], 'E', 'ecke', -10, 4],
         ['t', [7, 6], 'G', 'ecke', 9, -3], ['t', [0, 6], 'H', 'ecke', -9, -3], ['t', [3.5, 0], '7 cm', 'mass', 0, 13], ['t', [7, 2], '4 cm', 'mass', 8, 4, 'start'],
         ['t', [7, 5], '2 cm', 'mass', 8, 4, 'start'], ['t', [5.4, 1.2], 'Front', 'mass', 0, 4], ['t', [3.5, 5], 'Deckfläche', 'mass', -42, 4]]
auf1 = test('t1', 'Aufgaben · Kapitel 1', 12, [
    ('1a', 3, r'Ein Quader \(ABCDEFGH\) ist \(8\,\text{cm}\) breit, \(5\,\text{cm}\) tief und \(4\,\text{cm}\) hoch. Zeichne sein Schrägbild mit \(\alpha = 45°\) und \(q = \tfrac{1}{2}\). Wie lang zeichnest du die Kanten \(AB\), \(BC\) und \(AE\)? Kontrolliere deine Zeichnung mit der Liste in der Lösung.',
     r'<p>\(AB\) und \(AE\) liegen in der Front: \(8\,\text{cm}\) und \(4\,\text{cm}\), unverkürzt. \(BC\) läuft in die Tiefe: \(5 \cdot \tfrac{1}{2} = 2.5\,\text{cm}\), unter \(45°\) nach hinten.</p>' + fig1a
     + r'<p class="komm"><b>Zeichnung prüfen:</b> ☐ Front ein Rechteck \(8\,\text{cm} \times 4\,\text{cm}\) · ☐ alle vier Tiefenkanten parallel, unter \(45°\), \(2.5\,\text{cm}\) lang · ☐ die drei verdeckten Kanten (\(AD\), \(DC\), \(DH\)) gestrichelt · ☐ Ecken beschriftet, \(E\) über \(A\).</p>', ''),
    ('1b', 2, r'Das Schrägbild zeigt einen Würfel. Welche der drei nummerierten Strecken zeigt das Bild sicher in wahrer Länge? Begründe.',
     r'<p>Strecke 1, die Kante \(BF\): Sie liegt in der Frontfläche, parallel zur Bildebene. Strecke 2 (\(BC\)) ist eine Tiefenkante und mit \(q\) verkürzt. Strecke 3 (\(BG\)) ist die Diagonale der rechten Seitenfläche; sie liegt nicht parallel zur Bildebene, auf ihre Bildlänge ist kein Verlass.</p><p class="komm">Am Würfel sind \(BF\) und \(BC\) gleich lang — im Bild nicht.</p>',
     fig1b),
    ('1c', 3, r'Im Schrägbild eines Würfels (\(\alpha = 30°\), \(q = \tfrac{1}{3}\)) sind die Tiefenkanten \(3\,\text{cm}\) lang. (a) Wie lang ist eine Würfelkante? (b) Die Deckfläche sieht im Bild wie ein Parallelogramm aus. Warum ist das kein Widerspruch dazu, dass sie ein Quadrat ist?',
     r'<p>(a) \(3 : \tfrac{1}{3} = 9\,\text{cm}\). (b) Zwei Seiten der Deckfläche laufen in die Tiefe: Das Bild zeigt sie schräg (unter \(30°\)) und verkürzt. Parallele Seiten bleiben aber parallel — aus dem Quadrat wird im Bild ein Parallelogramm. Über die wahre Form sagt das Bild hier nichts.</p>', ''),
    ('1d', 4, r'Ein Quader \(ABCDEFGH\) ist \(7\,\text{cm}\) breit, \(2\,\text{cm}\) tief und \(4\,\text{cm}\) hoch. Eine Ameise läuft auf der Oberfläche von \(A\) nach \(G\): zuerst über die Frontfläche, dann über die Deckfläche. (a) Zeichne die beiden Flächen als Teil des Netzes aneinander. (b) Wie lang ist der kürzeste solche Weg? (c) Vergleich mit der Länge \(\sqrt{69} \approx 8.31\,\text{cm}\) der geraden Verbindung durch das Innere: Passt das?',
     r'<p>(a) Im Netz liegt die Deckfläche (\(7 \times 2\)) oben an der Front (\(7 \times 4\)): zusammen ein Rechteck \(7\,\text{cm} \times 6\,\text{cm}\). (b) Im Netz stimmen alle Längen, der kürzeste Weg ist die gerade Strecke: \(\sqrt{7^2 + 6^2} = \sqrt{85} \approx 9.22\,\text{cm}\). (c) Ja: Der Weg aussen herum muss länger sein als die gerade Verbindung durch das Innere, \(9.22 \gt 8.31\).</p>'
     + fig(fig1d, '-1.6,9.6,-1.2', 220, 165) + r'<p class="komm">Wie man die gerade Verbindung \(AG\) berechnet, zeigt Kapitel 3.</p>', ''),
])
k1 = kapitel(1, 'schraegbild', 'Schrägbild und Netz', 40,
             r'Du zeichnest und liest ein Schrägbild: Du weisst, welche Längen und Winkel es sicher in wahrer Grösse zeigt und welche nicht, rechnest zwischen Bildlänge und wahrer Länge um und nutzt ein Netz, wo es auf wahre Längen ankommt.',
             ('s4-1-lp-schraegbild', 'Schrägbild und Netz'), sim1, ('s4-1-lp-kontrolle-schraegbild', 'Kontrollfragen zum Schrägbild'),
             fest1, [uebung('bildlaenge', 'Längen im Schrägbild'), uebung('wahre-laenge', 'Wahr oder verzerrt?', 'Schrägbild eines Quaders mit drei nummerierten Strecken')],
             auf1, f'<a href="{TS}#darstellungen">Themenseite 4.1, Darstellungen</a> (Schrägbild, Netz), <a href="{TS}#anim-schraegbild">Animation zum Schrägbild</a> und die <a href="../werkzeuge/schraegbild-werkstatt.html" target="_blank" rel="noopener">Schrägbild-Werkstatt</a> zum Selberzeichnen', komp='K1 visualisieren')

# ------------------------------------------------------------------ Kapitel 2 · Lagen im Raum
sim2 = bereich(2, 'Quader ABCDEFGH in drehbarer Ansicht; eine Gerade oder Ebene ist hervorgehoben, Kandidaten sind orange gestrichelt',
               regler('s2', 'az', 'Ansicht drehen', 15, 75, 5, 25, einheit='°'))
fest2 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Lagen im Raum</div>
          <p><b>Zwei verschiedene Geraden</b> im Raum sind</p>
          <ul>
            <li><b>schneidend:</b> genau ein gemeinsamer Punkt;</li>
            <li><b>parallel:</b> gleiche Richtung, kein gemeinsamer Punkt;</li>
            <li><b>windschief:</b> kein gemeinsamer Punkt <b>und</b> nicht parallel.</li>
          </ul>
          <p>Schneidende und parallele Geraden liegen in einer gemeinsamen Ebene, windschiefe nicht. So prüfst du: Gleiche Richtung? Dann parallel. Sonst: Gibt es einen gemeinsamen Punkt? Dann schneidend, sonst windschief.</p>
          <p><b>Gerade und Ebene:</b> Die Gerade <b>liegt in der Ebene</b> (dazu genügt, dass zwei ihrer Punkte in der Ebene liegen), sie ist <b>parallel</b> zur Ebene (kein gemeinsamer Punkt) oder sie <b>durchstösst</b> die Ebene in genau einem Punkt, dem Durchstosspunkt.</p>
          <p><b>Zwei verschiedene Ebenen</b> sind parallel, oder sie schneiden sich in einer Geraden, der <b>Schnittgeraden</b>. Sie geht durch jeden Punkt, der in beiden Ebenen liegt.</p>
          <p><b>Schreibweise:</b> Die Gerade durch \(A\) und \(B\) heisst \(AB\), die Ebene durch die Ecken \(A\), \(B\), \(G\), \(H\) heisst \(ABGH\). Gemeint ist immer die ganze Gerade und die ganze Ebene, nicht nur das Stück am Körper.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>«Sie schneiden sich nicht» mit «parallel» gleichsetzen. Im Raum gibt es die dritte Möglichkeit.</p>
          <p>Eine Kreuzung im Bild für einen Schnittpunkt halten. Das Bild legt hintereinanderliegende Punkte aufeinander.</p>
          <p>«Windschief» sagen, ohne die Richtungen verglichen zu haben.</p>
        </div>
      </div>'''
fig2a = raumfig(QU, QF, OR, [], 220, 165)
fig2b = raumfig(QU, QF, Sicht('ortho', 72, 15), [('s', 'A', 'G', 'bezug'), ('s', 'B', 'H', 'hilfe')], 220, 165)
# 2b: das Viereck ABGH flach herausgezeichnet (Rechteck mit seinen Diagonalen)
fig2b_flach = fig([['v', [[0, 0], [6, 0], [6, 3.6], [0, 3.6]], 'r-ebene'], ['s', [0, 0], [6, 3.6], 'bezug'], ['s', [6, 0], [0, 3.6], 'hilfe'],
                   ['r', [6, 0], [-1, 0], [0, 1]], ['t', [0, 0], 'A', 'ecke', -10, 6], ['t', [6, 0], 'B', 'ecke', 10, 6],
                   ['t', [6, 3.6], 'G', 'ecke', 10, -2], ['t', [0, 3.6], 'H', 'ecke', -10, -2]], '-1.6,7.6,-1.1', 200, 125)
# 2d: Quader höher als breit (3 × 4 × 5), damit AG im Schrägbild die Kante BF wirklich kreuzt (bei x = 3 liegt AG auf der
# Höhe 4.36 < 5); zahlen.py rechnet es nach.
P2d, F2d = quader(3, 4, 5)
fig2d = raumfig(P2d, F2d, SB, [('s', 'A', 'G', 'bezug'), ('s', 'B', 'F', 'hilfe')], 190, 220)
auf2 = test('t2', 'Aufgaben · Kapitel 2', 12, [
    ('2a', 4, r'Quader \(ABCDEFGH\) wie im Bild. Wie liegen die Geraden zueinander: schneidend, parallel oder windschief? (1) \(AD\) und \(FG\); (2) \(AE\) und \(FG\); (3) \(AC\) und \(BD\); (4) \(BG\) und \(DE\).',
     r'<p>(1) parallel: beide laufen in die Tiefe. (2) windschief: \(AE\) läuft senkrecht, \(FG\) in die Tiefe, und sie haben keinen gemeinsamen Punkt. (3) schneidend: die beiden Diagonalen des Bodens, sie treffen sich in seiner Mitte. (4) windschief: \(BG\) liegt in der rechten, \(DE\) in der linken Seitenfläche; die Flächen sind parallel, also gibt es keinen gemeinsamen Punkt, und die Richtungen sind verschieden.</p>',
     fig2a),
    ('2b', 3, r'Die Raumdiagonalen \(AG\) und \(BH\) eines Quaders schneiden sich. Skizziere den Quader, zeichne das Viereck \(ABGH\) flach heraus — so, wie es wirklich aussieht — und begründe damit, ohne zu rechnen.',
     r'<p>\(A\), \(B\), \(G\) und \(H\) liegen in einer Ebene: \(AB\) und \(HG\) sind parallel. Das Viereck \(ABGH\) ist ein Rechteck (\(AB\) steht senkrecht auf der Seitenfläche \(BCGF\), also auf \(BG\)), und \(AG\) und \(BH\) sind seine Diagonalen. Die Diagonalen eines Rechtecks schneiden sich in seiner Mitte.</p>'
     + fig2b + fig2b_flach + r'<p class="komm"><b>Skizze prüfen:</b> ☐ verdeckte Kanten gestrichelt · ☐ \(ABGH\) flach als Rechteck, nicht als Parallelogramm · ☐ rechter Winkel markiert · ☐ beide Diagonalen eingezeichnet. Zwei Geraden in einer gemeinsamen Ebene können nicht windschief sein.</p>', ''),
    ('2c', 3, r'Quader \(ABCDEFGH\) (Boden \(ABCD\), \(E\) über \(A\)). Wie liegt die Gerade zur Ebene? (1) \(EG\) zur Bodenebene \(ABCD\); (2) \(BH\) zur Bodenebene \(ABCD\); (3) \(AH\) zur rechten Seitenfläche \(BCGF\).',
     r'<p>(1) parallel: \(EG\) liegt in der Deckfläche, überall gleich hoch über dem Boden. (2) \(BH\) durchstösst die Bodenebene in \(B\): \(B\) liegt im Boden, \(H\) nicht. (3) parallel: \(AH\) liegt in der linken Seitenfläche, und die ist parallel zur rechten.</p>', ''),
    ('2d', 2, r'Lia betrachtet das Schrägbild eines hohen Quaders: «Die Linien \(AG\) (dunkel) und \(BF\) (orange) kreuzen sich im Bild. Also schneiden sich die beiden Geraden.» Was stimmt daran nicht? Wie liegen die Geraden wirklich?',
     r'<p>Die Kreuzung gehört nur zum Bild. \(BF\) liegt in der Frontfläche; von der Geraden \(AG\) liegt dort nur der Punkt \(A\), und \(A\) liegt nicht auf \(BF\). Es gibt also keinen gemeinsamen Punkt. Parallel sind die beiden auch nicht: Sie sind windschief.</p>',
     fig2d),
])
k2 = kapitel(2, 'lagen', 'Lagen im Raum', 40,
             r'Du entscheidest für zwei Geraden an einem Körper, ob sie sich schneiden, parallel oder windschief sind, beschreibst die Lage einer Geraden zu einer Ebene und findest die Schnittgerade zweier Ebenen — nach den Punkten am Körper, nicht nach dem Aussehen des Bildes.',
             ('s4-1-lp-lagen', 'Lagen im Raum'), sim2, ('s4-1-lp-kontrolle-lagen', 'Kontrollfragen zu den Lagen'),
             fest2, [uebung('lage-geraden', 'Wie liegen die Geraden?', 'Quader mit einer dunklen und einer orangen Geraden'), uebung('lage-ebene', 'Gerade und Ebene', 'Quader mit einer getönten Ebene und einer dunklen Geraden')],
             auf2, f'<a href="{TS}#typen">Themenseite 4.1, Lagebeziehungen</a> und <a href="{TS}#anim-a1-lagen">Lagen am Würfel zum Durchklicken</a>', komp='K1 visualisieren')

# ------------------------------------------------------------------ Kapitel 3 · Hilfsdreieck, Winkel Gerade–Ebene
sim3 = bereich(3, 'Quader ABCDEFGH, 8 cm breit, 6 cm tief, mit einstellbarer Höhe, in drehbarer Ansicht; das Hilfsdreieck ACG ist hervorgehoben',
               regler('s3', 'c', 'Höhe c', 2, 12, 1, 6, 'blau', ' cm') + '\n          '
               + regler('s3', 'az', 'Ansicht drehen', 15, 75, 5, 60, einheit='°'))
fest3 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Hilfsdreieck und Winkel zwischen Gerade und Ebene</div>
          <p>Strecken und Winkel im Raum berechnest du in einem <b>rechtwinkligen Hilfsdreieck</b>, das im Körper liegt. Für die Raumdiagonale \(AG\) des Quaders ist es das Dreieck \(ACG\) aus Bodendiagonale, Höhe und Raumdiagonale.</p>
          <p><b>Warum rechtwinklig:</b> Die Kante \(CG\) steht senkrecht auf dem Boden. Eine Gerade, die senkrecht auf einer Ebene steht, steht senkrecht auf <b>jeder</b> Geraden der Ebene durch ihren Fusspunkt — also auch auf \(AC\). Der rechte Winkel liegt bei \(C\).</p>
          <p>Mit den Kanten \(a\), \(b\), \(c\): Bodendiagonale \(e = \sqrt{a^2 + b^2}\), dann</p>
          <p>\[ d = \sqrt{e^2 + c^2} = \sqrt{a^2 + b^2 + c^2} \]</p>
          <p><b>Winkel zwischen Gerade und Ebene:</b> der Winkel zwischen der Geraden \(g\) und ihrer <b>senkrechten Projektion</b> \(g'\) in die Ebene. Die Projektion findest du so: Von einem Punkt \(P\) der Geraden das Lot auf die Ebene fällen; \(g'\) geht durch den Durchstosspunkt und den Fusspunkt des Lots. Durchstosspunkt, \(P\) und Fusspunkt bilden das Hilfsdreieck, mit dem rechten Winkel beim Fusspunkt.</p>
          <p>Raumdiagonale \(AG\) und Boden: Das Lot von \(G\) trifft den Boden in \(C\), die Projektion ist \(AC\).</p>
          <p>\[ \tan\varphi = \frac{c}{\sqrt{a^2 + b^2}} \]</p>
          <p>Der Winkel liegt zwischen \(0°\) und \(90°\); \(90°\) erreicht er genau dann, wenn die Gerade senkrecht auf der Ebene steht.</p>
          <p><b>Gerade Pyramide:</b> Die Spitze \(S\) liegt senkrecht über dem Mittelpunkt \(M\) der Grundfläche. Für die Seitenkante \(BS\) ist \(MBS\) das Hilfsdreieck, mit dem rechten Winkel bei \(M\); \(MB\) ist die halbe Diagonale der Grundfläche.</p>
          <p><b>So skizzierst du:</b> (1) Den Körper als Schrägbild, verdeckte Kanten gestrichelt. (2) Das Hilfsdreieck im Körper einzeichnen und den rechten Winkel markieren. (3) Das Dreieck daneben <b>flach herauszeichnen</b>: in seiner wahren Form, mit den bekannten Längen und dem Gesuchten. Gerechnet wird am flachen Dreieck — im Schrägbild sieht sein rechter Winkel nicht nach \(90°\) aus.</p>
          FEST3FIG
          <p><b>Rechnen:</b> Zwischenresultate nicht runden — die Wurzel stehen lassen oder mit dem vollen Rechnerwert weiterrechnen. Das Resultat auf zwei Dezimalen, mit «\(\approx\)». Winkel in Grad: Die Kopfzeile des Rechners zeigt DEG.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Winkel zu einer <b>Kante</b> messen statt zur Projektion: \(AG\) und \(AB\) schliessen einen anderen Winkel ein als \(AG\) und \(AC\).</p>
          <p>Den anderen spitzen Winkel des Hilfsdreiecks angeben (bei \(G\) statt bei \(A\)).</p>
          <p>Mit der gerundeten Bodendiagonale weiterrechnen.</p>
          <p>Den Winkel im Schrägbild messen.</p>
        </div>
      </div>'''
P3f, F3f = quader(8, 6, 7)
fest3 = fest3.replace('FEST3FIG', '<div>' + raumfig(P3f, F3f, Sicht('ortho', 72, 20), [('f', ['A', 'C', 'G'], 'r-hilfsdreieck'), ('r', 'C', 'A', 'G', 0.7), ('w', 'A', 'C', 'G', 'φ', 22, 'w-a'),
    ('t', (4, 0, 0), 'a', 'mass', -4, 14), ('t', (8, 3, 0), 'b', 'mass', 10, 10), ('t', (8, 6, 3.5), 'c', 'mass', 10, 4)], 230, 190, rand=1.5)
    + flach('A', 'C', 'G', 'e', 'c', 'd', 10, 7) + '</div>')
P3a, F3a = quader(12, 5, 9)
fig3a = raumfig(P3a, F3a, Sicht('ortho', 76, 20), [('f', ['A', 'C', 'G'], 'r-hilfsdreieck'), ('r', 'C', 'A', 'G', 0.9), ('w', 'A', 'C', 'G', 'φ', 22, 'w-a'),
                               ('t', (6, 0, 0), '12', 'mass', -4, 14), ('t', (12, 2.5, 0), '5', 'mass', 10, 10), ('t', (12, 5, 4.5), '9', 'mass', 10, 4)], 250, 200, rand=1.6)
P3d, F3d, Z3d = pyramide(8, 3)
fig3d = raumfig(P3d, F3d, Sicht('ortho', 78, 15), [('f', ['M', 'B', 'S'], 'r-hilfsdreieck'), ('r', 'M', 'B', 'S', 0.6), ('s', 'M', 'S', 'hoehe'), ('p', 'M'), ('w', 'B', 'M', 'S', 'φ', 26, 'w-a'),
                               ('t', (4, 0, 0), '8', 'mass', -4, 14), ('t', (4, 4, 1.5), '3', 'mass', -7, 4, 'end')], 250, 150, zusatz={'M': Z3d['M']}, rand=1.2)
auf3 = test('t3', 'Aufgaben · Kapitel 3', 12, [
    ('3a', 3, r'Ein Quader \(ABCDEFGH\) ist \(12\,\text{cm}\) breit, \(5\,\text{cm}\) tief und \(9\,\text{cm}\) hoch. Skizziere ihn, zeichne das Hilfsdreieck \(ACG\) ein und daneben flach heraus. Berechne dann die Bodendiagonale \(AC\), die Raumdiagonale \(AG\) und den Winkel \(\varphi\) zwischen \(AG\) und der Bodenebene.',
     r'<p>\(\overline{AC} = \sqrt{12^2 + 5^2} = 13\,\text{cm}\). Hilfsdreieck \(ACG\), rechter Winkel bei \(C\): \(\overline{AG} = \sqrt{13^2 + 9^2} = \sqrt{250} \approx 15.81\,\text{cm}\). \(\tan\varphi = \tfrac{9}{13}\), \(\varphi \approx 34.70°\).</p>'
     + '<div class="duo">' + fig3a + flach('A', 'C', 'G', '13', '9', 'AG', 13, 9, gesucht='hyp winkel') + '</div>' + SKIZZE, ''),
    ('3b', 3, r'Ein Würfel hat die Kantenlänge \(5\,\text{cm}\). Wie lang ist seine Raumdiagonale? Wie gross ist der Winkel zwischen der Raumdiagonale und der Bodenfläche?',
     r'<p>Bodendiagonale \(5\sqrt{2}\,\text{cm}\), Raumdiagonale \(\sqrt{(5\sqrt{2})^2 + 5^2} = \sqrt{75} = 5\sqrt{3} \approx 8.66\,\text{cm}\). \(\tan\varphi = \tfrac{5}{5\sqrt{2}} = \tfrac{1}{\sqrt{2}}\), \(\varphi \approx 35.26°\).</p><p class="komm">Die Kantenlänge kürzt sich weg: In jedem Würfel misst dieser Winkel rund \(35.26°\) — nicht \(45°\), denn die Bodendiagonale ist länger als die Kante.</p>', ''),
    ('3c', 2, r'Auch das Dreieck \(AFG\) im Quader \(ABCDEFGH\) ist rechtwinklig (\(AF\) ist die Diagonale der Frontfläche). Wo liegt der rechte Winkel? Begründe.',
     r'<p>Die Kante \(FG\) steht senkrecht auf der Frontfläche \(ABFE\). Damit steht sie senkrecht auf jeder Geraden der Frontfläche durch \(F\), also auch auf der Diagonale \(AF\). Der rechte Winkel liegt bei \(F\), die Hypotenuse ist wieder \(AG\).</p><p class="komm">\(AF\) ist die senkrechte Projektion von \(AG\) in die Frontfläche: Mit diesem Dreieck berechnest du den Winkel zwischen \(AG\) und der Frontfläche. Im Schrägbild sieht der Winkel bei \(F\) nicht nach \(90°\) aus — begründet wird am Körper, nicht am Bild.</p>', ''),
    ('3d', 4, r'Eine gerade quadratische Pyramide \(ABCDS\) hat die Grundkante \(8\,\text{cm}\) und die Höhe \(3\,\text{cm}\); \(M\) ist der Mittelpunkt der Grundfläche. Skizziere die Pyramide und zeichne das Hilfsdreieck \(MBS\) flach heraus. Berechne dann die Länge der Seitenkante \(BS\) und den Winkel \(\varphi\) zwischen \(BS\) und der Grundfläche.',
     r'<p>\(\overline{MB}\) ist die halbe Diagonale des Quadrats: \(\tfrac{8\sqrt{2}}{2} = 4\sqrt{2}\,\text{cm}\). Hilfsdreieck \(MBS\), rechter Winkel bei \(M\) (die Höhe steht senkrecht auf der Grundfläche): \(\overline{BS} = \sqrt{(4\sqrt{2})^2 + 3^2} = \sqrt{41} \approx 6.40\,\text{cm}\). Das Lot von \(S\) trifft die Grundfläche in \(M\), die Projektion von \(BS\) ist \(BM\): \(\tan\varphi = \tfrac{3}{4\sqrt{2}}\), \(\varphi \approx 27.94°\).</p>'
     + '<div class="duo">' + fig3d + flach('B', 'M', 'S', '4√2', '3', 'BS', 5.66, 3, gesucht='hyp winkel') + '</div>' + SKIZZE, ''),
])
k3 = kapitel(3, 'hilfsdreieck', 'Hilfsdreieck und Winkel Gerade–Ebene', 55,
             r'Du findest zu einer Strecke im Raum das rechtwinklige Hilfsdreieck und begründest seinen rechten Winkel, berechnest damit Raumdiagonalen und Seitenkanten und bestimmst den Winkel zwischen einer Geraden und einer Ebene über die senkrechte Projektion.',
             ('s4-1-lp-hilfsdreieck', 'Das Hilfsdreieck im Raum'), sim3, ('s4-1-lp-kontrolle-hilfsdreieck', 'Kontrollfragen zum Hilfsdreieck'),
             fest3, [uebung('raumdiagonale', 'Raumdiagonale'), uebung('projektion', 'Welche Strecke ist die Projektion?', 'Quader mit einer getönten Fläche und einer dunklen Diagonale'), uebung('winkel-ge', 'Winkel zwischen Gerade und Ebene')],
             auf3, f'<a href="{TS}#definition">Themenseite 4.1, Winkel im Raum</a> und <a href="{TS}#anim-raumwinkel">Animation zum Winkel zwischen Gerade und Ebene</a>', komp='K1 visualisieren')

# ------------------------------------------------------------------ Kapitel 4 · Winkel zwischen zwei Ebenen
sim4 = bereich(4, 'Gerade quadratische Pyramide ABCDS mit Grundkante 6 cm und einstellbarer Höhe, in drehbarer Ansicht; M ist der Mittelpunkt der Grundfläche, N die Mitte der Kante BC',
               regler('s4', 'h', 'Höhe h', 2, 10, 1, 6, 'blau', ' cm') + '\n          '
               + regler('s4', 'az', 'Ansicht drehen', 15, 75, 5, 30, einheit='°'))
fest4 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Winkel zwischen zwei Ebenen</div>
          <p>Zwei Ebenen schneiden sich in der Geraden \(s\). Der <b>Winkel zwischen den Ebenen</b> wird so gemessen:</p>
          <ol>
            <li><b>Schnittgerade</b> \(s\) suchen.</li>
            <li>Einen Punkt \(P\) auf \(s\) wählen.</li>
            <li>In <b>jeder</b> der beiden Ebenen die Gerade durch \(P\) zeichnen, die <b>senkrecht auf \(s\)</b> steht.</li>
            <li>Der Winkel zwischen diesen beiden Geraden ist der Winkel zwischen den Ebenen. Er hängt nicht davon ab, wo auf \(s\) der Punkt \(P\) liegt.</li>
          </ol>
          <p>An der Schnittgeraden entstehen zwei Winkel, \(\varphi\) und \(180° - \varphi\). Als Winkel zwischen den Ebenen gilt der, der höchstens \(90°\) misst. Bei \(90°\) stehen die Ebenen senkrecht aufeinander.</p>
          <p><b>Quader, Ebene \(ABGH\) gegen den Boden:</b> Schnittgerade \(AB\). In \(B\) steht \(BC\) (im Boden) senkrecht auf \(AB\), und \(BG\) (in \(ABGH\)) ebenfalls — denn \(AB\) steht senkrecht auf der ganzen Seitenfläche \(BCGF\). Hilfsdreieck \(BCG\): \(\tan\varphi = \tfrac{c}{b}\).</p>
          <p><b>Gerade quadratische Pyramide, Seitenfläche gegen Grundfläche:</b> Schnittgerade ist die Grundkante \(BC\), \(P\) ihre Mitte \(N\). In der Grundfläche steht \(NM\) senkrecht auf \(BC\), in der Seitenfläche die <b>Seitenhöhe</b> \(NS\) (das Dreieck \(BCS\) ist gleichschenklig). Hilfsdreieck \(MNS\), rechter Winkel bei \(M\):</p>
          <p>\[ \tan\varphi = \frac{h}{a/2} \]</p>
          <p>Umgekehrt folgt aus der Neigung die Höhe: \(h = \tfrac{a}{2} \cdot \tan\varphi\). Beispiel: Grundkante \(6\,\text{cm}\), Neigung \(50°\): \(h = 3 \cdot \tan 50° \approx 3.58\,\text{cm}\).</p>
          <p>Zum Vergleich die Seiten<b>kante</b> \(BS\): Ihr Winkel gegen die Grundfläche liegt im Dreieck \(MBS\), mit der halben Diagonale \(\tfrac{a}{2}\sqrt{2}\) als Ankathete. Er ist kleiner: Die Kante steigt flacher als die Fläche.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Mit der Seitenkante statt mit der Seitenhöhe rechnen. Die Seitenkante steht nicht senkrecht auf der Grundkante.</p>
          <p>Einen Schenkel nehmen, der die Schnittgerade schräg trifft, zum Beispiel eine Diagonale.</p>
          <p>Die ganze Grundkante statt der halben einsetzen.</p>
        </div>
      </div>'''
P4a, F4a = quader(9, 6, 2)
fig4a = raumfig(P4a, F4a, Sicht('ortho', 58, 20), [('f', ['A', 'B', 'G', 'H'], 'r-ebene'), ('t', (4.5, 0, 0), '9', 'mass', -4, 14), ('t', (9, 3, 0), '6', 'mass', 10, 10), ('t', (9, 6, 1), '2', 'mass', 10, 4)], 250, 150, rand=1.4)
P4b, F4b, Z4b = pyramide(10, 12)
fig4b = raumfig(P4b, F4b, OR, [('f', ['M', 'N', 'S'], 'r-hilfsdreieck'), ('r', 'M', 'N', 'S', 0.9), ('s', 'M', 'S', 'hoehe'), ('p', 'M'), ('p', 'N'),
                               ('t', (5, 0, 0), '10', 'mass', -4, 14), ('t', (5, 5, 6), '12', 'mass', -7, 4, 'end')], 220, 215, zusatz=Z4b, rand=1.5)
P4c, F4c = dach(7, 9, 2)
fig4c = raumfig(P4c, F4c, Sicht('ortho', 18, 25), [('s', (3.5, 0, 0), 'P', 'hoehe'), ('t', (3.5, 0, 0), '7 m', 'mass', 0, 14), ('t', (3.5, 0, 1), '2 m', 'mass', 6, 4, 'start')], 250, 150, namen=[], rand=1.2)
auf4 = test('t4', 'Aufgaben · Kapitel 4', 12, [
    ('4a', 3, r'Ein Quader \(ABCDEFGH\) ist \(9\,\text{cm}\) breit (\(AB\)), \(6\,\text{cm}\) tief (\(BC\)) und \(2\,\text{cm}\) hoch. Die getönte Ebene \(ABGH\) schneidet die Bodenebene. Nenne die Schnittgerade und die beiden Schenkel des Winkels, und berechne den Winkel zwischen den beiden Ebenen.',
     r'<p>Schnittgerade \(AB\). In \(B\) stehen \(BC\) (im Boden) und \(BG\) (in der Ebene \(ABGH\)) senkrecht auf \(AB\). Hilfsdreieck \(BCG\), rechter Winkel bei \(C\): \(\tan\varphi = \tfrac{2}{6}\), \(\varphi \approx 18.43°\).</p><p class="komm">Die Breite \(9\,\text{cm}\) kommt in der Rechnung nicht vor: Sie liegt längs der Schnittgeraden.</p>',
     fig4a),
    ('4b', 4, r'Eine gerade quadratische Pyramide \(ABCDS\) hat die Grundkante \(10\,\text{cm}\) und die Höhe \(12\,\text{cm}\); \(M\) ist der Mittelpunkt der Grundfläche, \(N\) die Mitte von \(BC\). Skizziere sie und zeichne die Hilfsdreiecke \(MNS\) und \(MBS\) flach heraus. Berechne (a) die Seitenhöhe \(NS\), (b) den Winkel zwischen einer Seitenfläche und der Grundfläche, (c) den Winkel zwischen einer Seitenkante und der Grundfläche. (d) Welcher der beiden Winkel ist grösser, und warum?',
     r'<p>(a) Dreieck \(MNS\): \(\overline{NS} = \sqrt{5^2 + 12^2} = 13\,\text{cm}\). (b) \(\tan\varphi = \tfrac{12}{5}\), \(\varphi \approx 67.38°\). (c) Dreieck \(MBS\) mit \(\overline{MB} = 5\sqrt{2}\,\text{cm}\): \(\tan\psi = \tfrac{12}{5\sqrt{2}}\), \(\psi \approx 59.49°\). (d) Die Seitenfläche ist steiler: Beide Hilfsdreiecke haben dieselbe Höhe, aber zur Kantenmitte \(N\) ist es von \(M\) aus kürzer als zur Ecke \(B\).</p>'
     + fig4b + '<div class="duo">' + flach('N', 'M', 'S', '5', '12', 'NS', 5, 12, gesucht='hyp winkel', breite=150) + flach('B', 'M', 'S', '5√2', '12', 'BS', 7.07, 12, winkel='ψ', gesucht='winkel', breite=150) + '</div>' + SKIZZE, ''),
    ('4c', 3, r'Ein Satteldach ist \(7\,\text{m}\) breit; der First liegt in der Mitte, \(2\,\text{m}\) über dem Dachboden. (a) Unter welchem Winkel ist eine Dachfläche gegen den Dachboden geneigt? (b) Wie lang ist ein Sparren von der Traufe bis zum First?',
     r'<p>Schnittgerade von Dachfläche und Dachboden ist die Traufe. Senkrecht zu ihr liegt der Querschnitt des Dachs: ein rechtwinkliges Dreieck mit der halben Breite \(3.5\,\text{m}\) und der Firsthöhe \(2\,\text{m}\). (a) \(\tan\varphi = \tfrac{2}{3.5}\), \(\varphi \approx 29.74°\). (b) \(\sqrt{3.5^2 + 2^2} = \sqrt{16.25} \approx 4.03\,\text{m}\).</p>',
     fig4c),
    ('4d', 2, r'Noa berechnet die Neigung der Seitenflächen einer geraden quadratischen Pyramide (Grundkante \(8\,\text{cm}\), Höhe \(6\,\text{cm}\)) so: \(\tan\varphi = \tfrac{6}{4\sqrt{2}}\), also \(\varphi \approx 46.69°\). Was hat Noa berechnet? Korrigiere.',
     r'<p>\(4\sqrt{2}\,\text{cm}\) ist die halbe Diagonale der Grundfläche: Noa hat den Winkel einer Seiten<b>kante</b> gegen die Grundfläche berechnet. Die Seitenkante steht aber nicht senkrecht auf der Grundkante. Richtig ist das Dreieck \(MNS\) mit der halben Grundkante: \(\tan\varphi = \tfrac{6}{4}\), \(\varphi \approx 56.31°\).</p>', ''),
])
k4 = kapitel(4, 'ebenenwinkel', 'Winkel zwischen zwei Ebenen', 45,
             r'Du bestimmst den Winkel zwischen zwei Ebenen: Du suchst die Schnittgerade, wählst in jeder Ebene die Senkrechte dazu, benennst das Hilfsdreieck und rechnest — am Quader, an der Pyramide und am Dach.',
             ('s4-1-lp-ebenenwinkel', 'Der Winkel zwischen zwei Ebenen'), sim4, ('s4-1-lp-kontrolle-ebenenwinkel', 'Kontrollfragen zum Ebenenwinkel'),
             fest4, [uebung('ebenen-schenkel', 'Welche Schenkel?', 'Quader oder Pyramide mit einer getönten Ebene und der dicken Schnittgeraden'), uebung('ebenenwinkel', 'Winkel zwischen zwei Ebenen')],
             auf4, f'<a href="{TS}#definition">Themenseite 4.1, Winkel zwischen zwei Ebenen</a> und <a href="{TS}#aufgaben">Aufgabe A6 (Satteldach)</a>', komp='K1 visualisieren')

# ------------------------------------------------------------------ Kapitel 5 · Plausibilität im Raum
sim5 = bereich(5, 'Kiste ABCDEFGH, 4 m breit und 3 m tief, mit einstellbarer Höhe; die Raumdiagonale AG und ihr Winkel zum Boden sind hervorgehoben',
               regler('s5', 'c', 'Höhe c', 1, 8, 0.5, 4, 'blau', ' m') + '\n          '
               + regler('s5', 'az', 'Ansicht drehen', 15, 75, 5, 45, einheit='°'))
fest5 = r'''      <div class="festhalten">
        <div class="merk">
          <div class="titel">Plausibel im Raum?</div>
          <p>Vor dem Rechnen skizzieren und schätzen, nach dem Rechnen vergleichen. Drei Fragen:</p>
          <ul>
            <li><b>Schranken für Strecken.</b> Die Hypotenuse ist länger als jede Kathete, der direkte Weg kürzer als jeder Umweg. Für die Raumdiagonale \(d\) eines Quaders mit der Bodendiagonale \(e\) und der Höhe \(c\):
              \[ e \lt d \lt e + c \qquad\text{und gröber}\qquad \text{längste Kante} \lt d \lt a + b + c \]</li>
            <li><b>Winkel gegen \(45°\).</b> Im Hilfsdreieck entscheidet der Vergleich der Katheten: Ist die Höhe kleiner als die Bodendiagonale, ist \(\varphi \lt 45°\); sind sie gleich, ist \(\varphi = 45°\); ist die Höhe grösser, ist \(\varphi \gt 45°\). Verglichen wird mit der Boden<b>diagonale</b>, nicht mit einer Bodenkante.</li>
            <li><b>Grenzfälle.</b> Flache Kiste: \(\varphi\) nahe \(0°\). Hoher Turm: \(\varphi\) nahe \(90°\). Würfel: \(\varphi \approx 35.26°\). Liefert deine Formel dort das Erwartete?</li>
          </ul>
          <p>Winkel zwischen Gerade und Ebene und zwischen zwei Ebenen liegen zwischen \(0°\) und \(90°\). An der geraden quadratischen Pyramide ist die Seitenfläche steiler als die Seitenkante, und die Seitenkante länger als Seitenhöhe und Höhe.</p>
          <p><b>Was die Skizze dazu beiträgt:</b> Sie zeigt, welche Strecke Hypotenuse ist und welcher Weg ein Umweg. Verlass ist im Schrägbild aber nur auf das, was parallel zur Bildebene liegt — geschätzt wird darum mit den Massen und am flach herausgezeichneten Hilfsdreieck, nicht mit dem Augenmass am Schrägbild.</p>
          <p>Verletzt ein Resultat eine Schranke, ist es sicher falsch. <b>Plausibel heisst noch nicht richtig</b> — und manchmal entscheiden die Schranken nicht: Dann hilft nur die Rechnung.</p>
        </div>
        <div class="warn">
          <div class="titel">Häufiger Fehler</div>
          <p>Den Winkel der Raumdiagonale im Würfel für \(45°\) halten.</p>
          <p>Den Quotienten verkehrt bilden und den zu grossen Winkel nicht bemerken.</p>
          <p>Eine Seitenkante, die kürzer ist als die Höhe, hinnehmen.</p>
          <p>Ein plausibles Resultat für bewiesen halten.</p>
        </div>
      </div>'''
auf5 = test('t5', 'Aufgaben · Kapitel 5', 10, [
    ('5a', 3, r'Ein Quader ist \(20\,\text{cm}\) breit, \(5\,\text{cm}\) tief und \(4\,\text{cm}\) hoch. (a) Skizziere das Hilfsdreieck aus Bodendiagonale, Höhe und Raumdiagonale flach und berechne die Bodendiagonale. (b) Für die Raumdiagonale liegen drei Resultate vor: \(20.3\,\text{cm}\), \(21\,\text{cm}\), \(25.4\,\text{cm}\). Welche schliesst das Hilfsdreieck aus, und warum? (c) Prüf das verbleibende mit einer Rechnung.',
     r'<p>(a) Bodendiagonale \(e = \sqrt{20^2 + 5^2} = \sqrt{425} \approx 20.62\,\text{cm}\). (b) Die Raumdiagonale ist die Hypotenuse und damit länger als die Kathete \(e\): \(20.3\,\text{cm}\) ist unmöglich. Sie ist kürzer als der Umweg über \(C\), \(e + 4 \approx 24.62\,\text{cm}\): \(25.4\,\text{cm}\) ist unmöglich. (c) Bleibt \(21\,\text{cm}\): \(\sqrt{20^2 + 5^2 + 4^2} = \sqrt{441} = 21\). ✓</p>'
     + flach('A', 'C', 'G', 'e ≈ 20.62', '4', 'd', 20.62, 4, winkel=None) + r'<p class="komm">Die groben Schranken — längste Kante \(20\,\text{cm}\), Weg über drei Kanten \(29\,\text{cm}\) — hätten keines der beiden falschen Resultate entlarvt. Das flache Dreieck ist für die Skizze überhöht gezeichnet.</p>', ''),
    ('5b', 3, r'Ein Quader hat einen quadratischen Boden mit der Kante \(4\,\text{cm}\) und ist \(5\,\text{cm}\) hoch. Jan sagt: «Die Höhe ist grösser als jede Bodenkante, also ist der Winkel zwischen der Raumdiagonale und dem Boden grösser als \(45°\).» Skizziere das Hilfsdreieck flach und begründe ohne Winkelfunktion, dass das nicht stimmt. Ist der Winkel grösser oder kleiner als \(45°\)?',
     r'<p>Bei \(45°\) wären die beiden Katheten des Hilfsdreiecks gleich lang: die Höhe und die Boden<b>diagonale</b> — nicht eine Bodenkante. Die Bodendiagonale misst \(4\sqrt{2} \approx 5.66\,\text{cm}\), mehr als die Höhe \(5\,\text{cm}\). Die Gegenkathete ist also kürzer als die Ankathete: Der Winkel ist kleiner als \(45°\).</p>'
     + flach('A', 'C', 'G', '4√2 ≈ 5.66', '5', 'd', 5.66, 5) + r'<p class="komm">Gerechnet: \(\tan\varphi = \tfrac{5}{4\sqrt{2}}\), \(\varphi \approx 41.47°\).</p>', ''),
    ('5c', 2, r'Eine gerade quadratische Pyramide hat die Grundkante \(10\,\text{cm}\) und die Höhe \(8\,\text{cm}\). Für die Seitenkante wurde \(7.4\,\text{cm}\) berechnet. Warum kann das nicht stimmen? Berechne die Seitenkante.',
     r'<p>Die Seitenkante ist die Hypotenuse im Hilfsdreieck aus Höhe und halber Diagonale; sie muss länger sein als die Höhe \(8\,\text{cm}\). Richtig: \(\sqrt{(5\sqrt{2})^2 + 8^2} = \sqrt{114} \approx 10.68\,\text{cm}\).</p>', ''),
    ('5d', 2, r'Passt ein \(2\,\text{m}\) langer, dünner Stab in eine Kiste mit den Innenmassen \(1.6\,\text{m} \times 1\,\text{m} \times 0.8\,\text{m}\)? Schätz zuerst mit Schranken, entscheide dann.',
     r'<p>Am meisten Platz bietet die Raumdiagonale. Grobe Schranken: länger als die längste Kante \(1.6\,\text{m}\), kürzer als \(1.6 + 1 + 0.8 = 3.4\,\text{m}\). Enger mit dem Hilfsdreieck: Bodendiagonale \(e = \sqrt{1.6^2 + 1^2} = \sqrt{3.56} \approx 1.89\,\text{m}\), also \(1.89 \lt d \lt 1.89 + 0.8 = 2.69\). Die \(2\,\text{m}\) liegen auch hier dazwischen — die Schranken entscheiden nicht. Rechnung: \(\sqrt{1.6^2 + 1^2 + 0.8^2} = \sqrt{4.2} \approx 2.05\,\text{m}\). Der Stab passt, knapp.</p>', ''),
])
k5 = kapitel(5, 'plausibel', 'Plausibilität im Raum', 40,
             r'Du schätzt an der Skizze ab, zwischen welchen Schranken eine Strecke im Raum liegt und ob ein Winkel grösser oder kleiner als \(45°\) ist, prüfst Resultate an Grenzfällen und erkennst unmögliche Resultate ohne Nachrechnen.',
             ('s4-1-lp-plausibel', 'Plausibilität im Raum'), sim5, ('s4-1-lp-kontrolle-plausibel', 'Kontrollfragen zur Plausibilität im Raum'),
             fest5, [uebung('plausibel-raum', 'Welches Resultat ist plausibel?'), uebung('schranken-raum', 'Schranken für die Raumdiagonale'), uebung('winkel-45', 'Kleiner oder grösser als 45°?')],
             auf5, f'<a href="{TS}#theorie">Themenseite 4.1, Skizzen-Strategie: skizzieren, schätzen, rechnen, Grenzfälle</a>', komp='K1 Plausibilität')

# ------------------------------------------------------------------ Gesamttest
PDF = '../downloads/leitprogramme/raumgeometrie-grundlagen/'
gt = f'''
    <section class="kap" id="gesamttest">
      <div id="gemischt"></div><script src="gemischt.js"></script>
      <div class="gesamt">
        <div class="gesamt-kopf">
          <div class="kap-meta"><span class="marker">Abschluss</span><span class="abz abz-sf">SP 4.1 · Kapitel 1–5</span><span class="zeit">≈ 40 min · 25 Punkte</span></div>
          <h2 id="gesamttest-titel">Gesamttest</h2>
          <div class="pdf-weg">
            <div class="pdf-schritt"><span class="nr">1</span><div><b>Lösen</b> — auf Papier, mit Skizzen und Rechenweg; Geodreieck und Taschenrechner erlaubt.<br>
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
          <p>Aufgabe → Kapitel: G1 → 1; G2 → 2; G3 → 3; G4 → 4; G5 → 5</p>
          <p>🎯 <a href="../kompetenzen.html#tg-s4-1">Meinen Stand einschätzen</a>: Halte in der Kompetenzmatrix fest, was du sicher kannst und was noch fehlt.</p>
          <p>✏️ <a href="../lernpfade/raumgeometrie-grundlagen.html">Lernpfad 4.1 Grundlagen</a>: weitere Aufgaben in vier Stufen, mit Resultat und Lösungsweg.</p>
        </div>
      </div>
    </section>

    <section class="kap" id="weiter">
      <h2 id="weiter-titel">Weiter</h2>
      <p>Als Nächstes: Volumen und Oberfläche der einzelnen Körper — Prisma und Zylinder, Pyramide und Kegel, Kugel (Teilgebiet 4.2). Dort brauchst du genau die Hilfsdreiecke dieses Leitprogramms: Körperdiagonale, Seitenhöhe, Seitenkante.</p>
      <p>Nicht in diesem Leitprogramm, sondern auf der <a href="{TS}">Themenseite 4.1</a>: der Überblick über <a href="{TS}#theorie">Oberfläche, Volumen und das Prinzip von Cavalieri</a>, Schrägbilder mit anderen Faktoren (\\(\\alpha = 30°\\), \\(q = \\tfrac{{1}}{{3}}\\)) und die Vertiefungsaufgabe <a href="{TS}#aufgaben">A7</a>. Vektoren, Geraden und Ebenen in Koordinaten: Teilgebiet 4.3.</p>
    </section>'''

oben = '''<div id="nav-root"></div>
<!-- Leitprogramm Raumgeometrie-Grundlagen, Version 1.0 (26.12.2026). Gebaut aus scripts/lp/raumgeometrie-grundlagen/seite.py —
     Änderungen dort, nicht in dieser Datei. Grundlage: HOWTO-leitprogramme.md; Bauweise wie das Leitprogramm
     Geometrie-Grundlagen (Geometrie-Arbeitsbereich), dazu Raumbilder (Parallelprojektion, raum.py und seite.js).

     RLP-BM 2030, Schwerpunktfach, Lerngebiet 4 Geometrie, Teilgebiet 4.1 Grundlagen (gedruckte Seite 81), wörtlich wie in
     der Box der Themenseite — eine einzige Kompetenz:
       K1  Aufgabenstellungen mit Skizzen visualisieren und diese zur Abschätzung der Plausibilität des berechneten
           Resultats verwenden
     Kein Vermerk «auch ohne Hilfsmittel»: Taschenrechner erlaubt.

     a) Kompetenzmatrix (Teilkompetenz | ohne HM? | Kapitel | Arbeitsbereich/Übung | Kapitelaufgaben | Gesamttest):
       K1 visualisieren: Schrägbild lesen und zeichnen, wahr/verzerrt, Netz | nein | 1 | sim1 A1–A6, bildlaenge, wahre-laenge | 1a–1d | G1
       K1 visualisieren: Lagen von Geraden und Ebenen am Körper erkennen | nein | 2 | sim2 A1–A6, lage-geraden, lage-ebene | 2a–2d | G2
       K1 visualisieren: Hilfsdreieck einzeichnen und begründen, Strecke und Winkel Gerade–Ebene | nein | 3 | sim3 A1–A6,
          raumdiagonale, projektion, winkel-ge | 3a–3d | G3
       K1 visualisieren: Winkel Ebene–Ebene (Schnittgerade, Senkrechte, Hilfsdreieck) | nein | 4 | sim4 A1–A6,
          ebenen-schenkel, ebenenwinkel | 4a–4d | G4
       K1 Plausibilität: Schranken, Vergleich mit 45°, Grenzfälle | nein | 5 | sim5 A1–A5, plausibel-raum, schranken-raum,
          winkel-45 | 5a–5d | G5 (dazu G4(d))
     Selbst skizzieren (der Kern von K1) wird in jedem Kapitel verlangt und mit einer Liste «Skizze prüfen» kontrolliert:
     1a (Schrägbild), 2b (Viereck flach heraus), 3a und 3d, 4b, 5a und 5b (Hilfsdreieck flach heraus); Festhalten 3 zeigt
     das Vorgehen, der Clip Hilfsdreieck das herausgehobene Dreieck. Der Gesamttest verlangt es in G1(a), G3(a), G4(a), G5(a).
     Kein Kapitelziel ohne Gesamttestaufgabe; Begründung in G2(b), G2(d) und G3(c), Plausibilität in G4(d) und G5.
     Die Kompetenz nennt keine Inhalte. Die Inhalte (Schrägbild, Netz, Lagen, Winkel Gerade–Ebene und Ebene–Ebene) stammen
     von der Themenseite 4.1; sie sind das, womit im Raum skizziert wird, und die Voraussetzung für 4.2.

     b) Planungstabelle (Kapitel | Lernziel | Clips | Erkundung | Beispiel (Quelle) | Häufiger Fehler | min):
       0 Vorwissen     | Pythagoras, arctan, Quadratdiagonale, Teile des Quaders | g5-2a-pythagoras, g5-3-winkel-bestimmen | — | — | — | 10
       1 Schrägbild    | wahr/verzerrt, Bildlänge = q · wahre Länge, Netz | s4-1-lp-schraegbild, -kontrolle-schraegbild |
                         sim1 (α, q) | Quader 6 × 4 × 3 cm (eigenes) | Tiefe unverkürzt, Winkel und Diagonalen ablesen | 40
       2 Lagen         | schneidend/parallel/windschief; Gerade–Ebene; Schnittgerade | s4-1-lp-lagen, -kontrolle-lagen |
                         sim2 (Ansicht drehen) | Quader, AB gegen GH, BF, CG (eigenes) | nicht schneidend = parallel,
                         Bildkreuzung = Schnittpunkt | 40
       3 Hilfsdreieck  | Dreieck ACG, rechter Winkel begründet, d, Winkel Gerade–Ebene | s4-1-lp-hilfsdreieck,
                         -kontrolle-hilfsdreieck | sim3 (Höhe, Ansicht) | Quader 8 × 6 × 7 cm (eigenes) | Winkel zur Kante,
                         falscher spitzer Winkel, gerundet weiterrechnen | 55
       4 Ebenenwinkel  | Schnittgerade, zwei Senkrechte, Hilfsdreieck | s4-1-lp-ebenenwinkel, -kontrolle-ebenenwinkel |
                         sim4 (Pyramide: Höhe, Ansicht) | Quader 5 × 4 × 3 cm, Pyramide a = 6, h = 4 (eigene) |
                         Seitenkante statt Seitenhöhe, schräger Schenkel, ganze Grundkante | 45
       5 Plausibilität | Schranken, 45°-Vergleich, Grenzfälle | s4-1-lp-plausibel, -kontrolle-plausibel | sim5 (Höhe,
                         Ansicht) | Quader 12 × 4 × 3 dm, d = 13 (eigenes); Würfel 35.26° (Themenseite, Beispiel 2) |
                         Würfel = 45°, Quotient verkehrt, plausibel = richtig | 40
       Gesamttest 40. Summe 270 min = 6 Lektionen (Kapitel 3 mit zwei Skizzieraufgaben und drei Übungstypen ist das längste).
     Feste Aufgaben und Sperrliste der Übungen: scripts/lp/raumgeometrie-grundlagen/README.md, seite.js (SPERRE).

     c) Kern: alles oben. Bewusst weggelassen: Oberfläche, Volumen und das Prinzip von Cavalieri (Abschnitt und Lernziel
        der Themenseite 4.1, gehören nach Rahmenlehrplan zu 4.2 → Themenseite); die Sicherheits-Kontextaufgabe A4
        (Volumen eines Zimmers); Schrägbilder von Zylinder, Kegel und Kugel und der Faktor q = 1/3 als zweite Norm
        (→ Themenseite, Schrägbild-Werkstatt); das Netz anderer Körper als des Quaders; Abstände (Punkt–Ebene,
        windschiefe Geraden) und alles in Koordinaten (4.3). Vertiefungsaufgabe A7 der Themenseite (→ dort).

     d) Konventionen wie auf der Themenseite: Quader ABCDEFGH mit Boden ABCD und E über A; Gerade AB, Ebene durch Ecken
        benannt; Schrägbild mit α und q; Winkel Gerade–Ebene zur senkrechten Projektion; Winkel Ebene–Ebene zwischen den
        Senkrechten zur Schnittgeraden; Winkel in Grad, zwei Dezimalen. Abweichungen und Ungenauigkeiten der Themenseite
        (gemeldet, nicht übernommen): (1) Sie gibt für den Winkel Gerade–Ebene den Bereich ]0°; 90°] an und schliesst
        damit die parallele Gerade (0°) aus, ohne es zu sagen — hier: «zwischen 0° und 90°» für Geraden, die die Ebene
        durchstossen. (2) Sie nennt im Dach (A6) einen «Firstwinkel» von 126.87° als Winkel zwischen den Dachflächen; als
        Winkel zwischen zwei Ebenen gilt hier der Winkel bis 90° (dort wären es 53.13°) — das Leitprogramm fragt nur nach
        der Neigung gegen den Dachboden. (3) Ihr Lernziel und ein Abschnitt zu Oberfläche, Volumen und Cavalieri gehen
        über die Kompetenz 4.1 des Rahmenlehrplans hinaus (4.2). (4) Sie führt q = 1/2 bei 45° und q = 1/3 bei 30° als
        gleichberechtigt; hier ist 45° mit q = 1/2 die Norm, andere Werte kommen als Übung vor.

     Rechnerangabe: Einzige Aussage zum TI-30X Pro MathPrint ist «die Kopfzeile der Anzeige zeigt DEG oder RAD» (Vortest
     0c, Festhalten Kapitel 3, Rückmeldungen zu Winkeln in Radiant). Beleg: Rechnerclip clips/g1-4-ti30x-modus.json. Welche
     Tasten zu drücken sind und was der Rechner bei einer Rechnung anzeigt, behauptet das Leitprogramm nirgends.

     Farben: Körper blau, Hilfsdreieck und der Winkel, um den es geht, orange, Gesuchtes und Ergebnis grün, Fehler rot,
     die Gerade, um die es geht, dunkel, die Ebene, um die es geht, violett getönt.
     Muster je Kapitel: ① Einführungsclip → ② Geometrie-Arbeitsbereich mit Aufgabenleiste → ③ Kontrollclip mit Fragen →
     Festhalten → ④ Übungen mit Rückmeldung → ⑤ Aufgaben mit Lösungen. Gesamttest und Bewertungspaket nur als PDF aus
     LaTeX (downloads/leitprogramme/raumgeometrie-grundlagen/*.tex). -->
<header class="kopf">
  <div class="kopf-innen">
    <div>
      <p class="marke">begreifbar.ch · Leitprogramm</p>
      <h1>Raumgeometrie: Grundlagen</h1>
      <p class="unter">Zuschauen, tüfteln, kontrollieren, üben. Fünf Kapitel, dazu Vorwissen und Gesamttest — rund sechs Lektionen.</p>
    </div>
    <div class="kopf-rechts">
      <button class="themenschalter" type="button" id="themenschalter">Dunkel / Hell</button>
      <span>Schwerpunktfach 4.1</span>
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
      <li><a href="#k1"><span class="nr">1</span><span>Schrägbild und Netz</span></a></li>
      <li><a href="#k2"><span class="nr">2</span><span>Lagen im Raum</span></a></li>
      <li><a href="#k3"><span class="nr">3</span><span>Hilfsdreieck</span></a></li>
      <li><a href="#k4"><span class="nr">4</span><span>Ebenenwinkel</span></a></li>
      <li><a href="#k5"><span class="nr">5</span><span>Plausibilität</span></a></li>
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
          <li><b>② Tüfteln:</b> Im Arbeitsbereich drehst und veränderst du den Körper, tippst Strecken an und gibst Ergebnisse ein — er zeigt ✓, wenn es stimmt.</li>
          <li><b>③ Kontrollfragen:</b> Der Clip hält an. Erst antworten.</li>
          <li><b>④ Üben</b> mit Rückmeldung, bis drei in Folge sitzen.</li>
          <li><b>⑤ Aufgaben</b> auf Papier, mit Skizze, dann Lösung aufklappen, die eigene Skizze mit der Liste «Skizze prüfen» vergleichen und abhaken.</li>
        </ol>
        <p>Taschenrechner erlaubt. Winkel in Grad; gerundet wird auf zwei Dezimalen, Zwischenresultate ungerundet weiterverwenden. Körper heissen durchwegs gleich: Quader \\(ABCDEFGH\\) mit dem Boden \\(ABCD\\) und \\(E\\) über \\(A\\).</p>
      </details>
      <details class="anleitung kompetenzen">
        <summary><h2 id="kompetenzen">Kompetenzen</h2></summary>
        <p class="rlp-quelle">RLP-BM 2030, Schwerpunktfach, Teilgebiet 4.1 — Taschenrechner erlaubt:</p>
        <ul>
          <li><b>K1</b> Aufgabenstellungen mit Skizzen visualisieren und diese zur Abschätzung der Plausibilität des berechneten Resultats verwenden — Kapitel 1 bis 4 (visualisieren) und Kapitel 5 (Plausibilität)</li>
        </ul>
        <p class="rlp-quelle">Der Rahmenlehrplan nennt für 4.1 nur diese eine Kompetenz und keine Inhalte. Womit im Raum skizziert und gerechnet wird — Schrägbild, Lagen, Hilfsdreieck, Winkel zwischen Gerade und Ebene und zwischen zwei Ebenen —, folgt der <a href="''' + TS + '''">Themenseite 4.1</a>. Volumen und Oberfläche der einzelnen Körper gehören zum Teilgebiet 4.2. Der Satz des Pythagoras und die Winkelfunktionen sind hier Vorwissen: <a href="dreiecke.html">Leitprogramm Dreiecke</a> (GF 5.2a), <a href="trigonometrische-berechnungen.html">Leitprogramm Trigonometrische Berechnungen</a> (GF 5.3).</p>
      </details>
    </div>
'''
unten = '''
    <div class="fuss">
      <span>Leitprogramm Raumgeometrie: Grundlagen · Clips von mathe.begreifbar.ch</span>
      <span>Raphael Arnold Kohler</span>
    </div>

  </main>
</div>
</div>
'''
# Zeiten (26.12.2026, nach der Prüfung neu geschätzt): Vorwissen 10 · K1 40 · K2 40 · K3 55 · K4 45 · K5 40 · Gesamttest 40 = 270 min
body = oben + k0 + k1 + k2 + k3 + k4 + k5 + gt + unten
# Satzzeichen nach einer Formel nicht allein auf die nächste Zeile umbrechen lassen (360 px): Formel und Zeichen zusammenhalten.
body = re.sub(r'(\\\((?:(?!\\\)).)*\\\))([.,;:?!»)]+)(?=[\s<])', r'<span class="nb">\1\2</span>', body)
seite = kopf + CSS + '</style>\n</head>\n<body>\n' + body + '\n' + basis + open(SP + 'seite.js').read() + '\n' + fuss
open(ZIEL, 'w').write(seite)
print('geschrieben', len(seite.splitlines()), 'Zeilen')
