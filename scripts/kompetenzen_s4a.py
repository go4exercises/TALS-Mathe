"""Kompetenzmatrix, Schwerpunktfach, Lerngebiet 4 Geometrie, Teil 1 (4.1 und 4.2). Regeln: scripts/kompetenzen_daten.py."""
from math import cos, radians

from kompetenzen_bild import ACHSE, KURVE, PUNKT, figur, schrift, strecke, vieleck

CL, WZ, LP = 'clips.html#clip-', 'werkzeuge/', 'leitprogramme/'
S = 'schwerpunkt/s4-'
T1 = S + '1-grundlagen.html'
TA, TB, TC = S + '2a-prismen-zylinder.html', S + '2b-pyramiden-kegel-stuempfe.html', S + '2c-kugel.html'
L1, LA, LB, LC = LP + 'raumgeometrie-grundlagen.html', LP + 'prismen-zylinder.html', LP + 'pyramiden-kegel-stuempfe.html', LP + 'kugel.html'
RAUM, STEREO = 'praesentationen/raumgeometrie-grundlagen.html#thema=', 'praesentationen/stereometrie.html#thema='
WERK = WZ + 'schraegbild-werkstatt.html'
HELL, GRUEN = '#dce7f5', '#1f6b3a'
Q = 0.5 * cos(radians(45))                                         # Tiefe im Schraegbild: halbe Laenge unter 45 Grad


def schraeg(x0, y0, e):
    """Schraegbild 45 Grad, Faktor 1/2: liefert P(x, y, z) -> Pixel (x nach rechts, y nach hinten, z nach oben)."""
    return lambda x, y, z: (x0 + e * (x + Q * y), y0 - e * (z + Q * y))


def linie(p, q, **k):
    return strecke(*p, *q, **k)


def ellipse(x, y, a, b, farbe=KURVE, dicke=2, fuellung='none', hinten='5 4'):
    """Kreis im Schraegbild: vordere Haelfte ausgezogen, hintere nach Wahl strichliert."""
    f = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{fuellung}" stroke="none"/>' if fuellung != 'none' else ''
    v = f'<path d="M{x - a:.1f} {y:.1f}A{a:.1f} {b:.1f} 0 0 0 {x + a:.1f} {y:.1f}" stroke="{farbe}" stroke-width="{dicke}" fill="none"/>'
    h = (f'<path d="M{x - a:.1f} {y:.1f}A{a:.1f} {b:.1f} 0 0 1 {x + a:.1f} {y:.1f}" stroke="{farbe}" stroke-width="{dicke}" fill="none"'
         + (f' stroke-dasharray="{hinten}"' if hinten else '') + '/>')
    return f + h + v


# ── Figuren ────────────────────────────────────────────────────
def _wuerfel():
    def P(x, y, z):                                                # Tiefe halb unter 30 Grad: bei 45 Grad laege eine Diagonale im Bild genau auf zwei Kanten
        return 22 + 18 * (x + 0.5 * cos(radians(30)) * y), 178 - 18 * (z + 0.25 * y)
    A, B, C, D = P(0, 0, 0), P(6, 0, 0), P(6, 6, 0), P(0, 6, 0)
    E, F, G, H = P(0, 0, 6), P(6, 0, 6), P(6, 6, 6), P(0, 6, 6)
    duenn = dict(dicke=1.4, art='5 4')
    return figur('Schrägbild eines Würfels mit der Kante 6 cm; zwei Raumdiagonalen sind im Bild mit 11.4 cm und 8.2 cm gemessen', 260, 200,
                 linie(D, A, **duenn), linie(D, C, **duenn), linie(D, H, **duenn),
                 vieleck([A, B, F, E]), linie(B, C), linie(C, G), linie(G, F), linie(G, H), linie(H, E),
                 linie(A, G, farbe=PUNKT), linie(B, H, farbe=GRUEN),
                 schrift(76, 195, '6 cm'), schrift(G[0] + 6, G[1] + 4, '11.4 cm', farbe=PUNKT, anker='start'),
                 schrift(H[0] - 5, H[1] - 6, '8.2 cm', farbe=GRUEN))


def _wuerfel_dreieck():
    e, u = 13, 100
    return figur('Rechtwinkliges Dreieck mit der Flächendiagonale 8.49 cm, der Kante 6 cm und der Raumdiagonale d', 200, 122,
                 vieleck([(20, u), (20 + 8.485 * e, u), (20 + 8.485 * e, u - 6 * e)]),
                 strecke(20, u, 20 + 8.485 * e, u - 6 * e, farbe=PUNKT),
                 strecke(20 + 8.485 * e - 9, u, 20 + 8.485 * e - 9, u - 9, farbe=ACHSE, dicke=1.2), strecke(20 + 8.485 * e - 9, u - 9, 20 + 8.485 * e, u - 9, farbe=ACHSE, dicke=1.2),
                 schrift(75, u + 16, '8.49 cm'), schrift(136, u - 35, '6 cm', anker='start'), schrift(66, u - 47, 'd', farbe=PUNKT))


def _rampe():
    P = schraeg(20, 128, 68)
    A, B, C = P(0, 0, 0), P(3, 0, 0), P(3, 0, 0.8)
    A2, B2, C2 = P(0, 1.2, 0), P(3, 1.2, 0), P(3, 1.2, 0.8)
    return figur('Keil im Schrägbild, 3 m lang, 1.2 m breit, 0.8 m hoch; der Weg führt von der Ecke A schräg zur oberen Ecke S, F liegt vertikal darunter', 306, 150,
                 vieleck([A, C, C2, A2], fuellung=HELL), vieleck([A, B, C]), linie(B, B2), linie(B2, C2),
                 linie(A2, B2, dicke=1.4, art='5 4'), linie(A, B2, farbe=PUNKT, art='5 4'), linie(A, C2, farbe=PUNKT, dicke=2.6), linie(B2, C2, farbe=PUNKT, dicke=2.6),
                 schrift(A[0] - 9, A[1] + 5, 'A'), schrift(C2[0], C2[1] - 7, 'S'), schrift(B2[0] + 10, B2[1] + 7, 'F'),
                 schrift(120, 146, '3 m'), schrift(B[0] + 21, B[1] - 3, '1.2 m', anker='start'), schrift(C2[0] + 6, (B2[1] + C2[1]) / 2 + 4, '0.8 m', anker='start'))


def _turm():
    P = schraeg(40, 184, 13)
    A, B, C, D, M, S0, K = P(0, 0, 0), P(5, 0, 0), P(5, 5, 0), P(0, 5, 0), P(2.5, 2.5, 0), P(2.5, 2.5, 12), P(2.5, 0, 0)
    duenn = dict(dicke=1.4, art='5 4')
    return figur('Quadratische Pyramide im Schrägbild mit der Höhe h und der Höhe hs eines Seitendreiecks', 190, 206,
                 vieleck([A, B, S0], fuellung=HELL), linie(B, C), linie(C, S0), linie(A, D, **duenn), linie(D, C, **duenn), linie(D, S0, **duenn),
                 linie(S0, M, farbe=GRUEN, art='5 4'), linie(M, K, farbe=GRUEN, art='3 3'), linie(S0, K, farbe=PUNKT),
                 schrift(M[0] + 6, 118, 'h', farbe=GRUEN, anker='start'), schrift(K[0], K[1] + 16, '5 m'),
                 strecke(38, 88, 78, 101, farbe=ACHSE, dicke=1), schrift(28, 90, 'h', farbe=PUNKT), schrift(35, 94, 's', farbe=PUNKT, groesse=9))


def _drehfiguren():
    e, u = 15, 82
    def achse(x):
        return strecke(x, 10, x, u + 12, farbe=ACHSE, dicke=1.4, art='6 3')
    t = [achse(x) for x in (22, 92, 162, 232)]
    t += [vieleck([(22, u), (22 + 3 * e, u), (22, u - 4 * e)], fuellung=HELL),
          vieleck([(92, u), (92 + 2.6 * e, u), (92 + 2.6 * e, u - 4 * e), (92, u - 4 * e)], fuellung=HELL),
          vieleck([(162, u), (162 + 3 * e, u), (162 + 1.6 * e, u - 4 * e), (162, u - 4 * e)], fuellung=HELL),
          f'<path d="M232 {u}A{2 * e} {2 * e} 0 0 0 232 {u - 4 * e}Z" fill="{HELL}" stroke="{KURVE}" stroke-width="2"/>']
    t += [schrift(x + 20, u + 28, f'({i})') for i, x in enumerate((22, 92, 162, 232), 1)]
    return figur('Vier Figuren, je mit einer Seite auf einer vertikalen Achse: rechtwinkliges Dreieck, Rechteck, rechtwinkliges Trapez, Halbkreis', 285, 116, *t)


def _topf():
    e, m, u = 8, 125, 142
    a, b, c, d = (m - 7 * e, u), (m + 7 * e, u), (m + 10 * e, u - 14 * e), (m - 10 * e, u - 14 * e)
    return figur('Schnitt durch die Achse des Topfs: unten Radius 7 cm, oben Radius 10 cm, Höhe 14 cm', 250, 166,
                 vieleck([a, b, c, d], fuellung=HELL), strecke(m, u, m, u - 14 * e, farbe=ACHSE, dicke=1.4, art='6 3'),
                 strecke(m, u, *b, farbe=PUNKT, dicke=3), strecke(m, u - 14 * e, *c, farbe=PUNKT, dicke=3),
                 schrift(m + 28, u + 17, '7 cm', farbe=PUNKT), schrift(m + 40, u - 14 * e - 7, '10 cm', farbe=PUNKT),
                 schrift(m - 6, u - 7 * e + 4, '14 cm', anker='end'))


def _messkegel():
    e, m, o = 7, 112, 24
    s = o + 18 * e
    k = 12 / 18
    return figur('Kegel mit der Spitze unten, 18 cm hoch, das Wasser steht 12 cm hoch', 240, 165,
                 vieleck([(m - 8 * e * k, s - 12 * e), (m + 8 * e * k, s - 12 * e), (m, s)], fuellung=HELL, dicke=0.5),
                 strecke(m - 8 * e, o, m, s), strecke(m + 8 * e, o, m, s),
                 ellipse(m, o, 8 * e, 9, hinten=''), ellipse(m, s - 12 * e, 8 * e * k, 6, fuellung=HELL),
                 strecke(m + 70, o, m + 70, s, farbe=ACHSE, dicke=1.2), strecke(m + 64, o, m + 76, o, farbe=ACHSE, dicke=1.2), strecke(m + 6, s, m + 76, s, farbe=ACHSE, dicke=1, art='3 3'),
                 strecke(m - 58, s - 12 * e, m - 58, s, farbe=ACHSE, dicke=1.2), strecke(m - 64, s - 12 * e, m - 8 * e * k - 3, s - 12 * e, farbe=ACHSE, dicke=1, art='3 3'),
                 strecke(m - 64, s, m - 6, s, farbe=ACHSE, dicke=1, art='3 3'),
                 schrift(m + 76, (o + s) / 2 + 4, '18 cm', anker='start'), schrift(m - 63, s - 6 * e + 4, '12 cm', anker='end'))


TEIL = [
 dict(nr='4.1', titel='Grundlagen', seite=T1, kompetenzen=[

  # ── 4.1-1 Skizze und Plausibilität im Raum ───────────────────
  dict(
   lernen=dict(
    praesentation=[('Schrägbild', RAUM + '1'), ('Stützdreiecke im Körper', RAUM + '8'), ('Plausibilität', RAUM + '10')],
    leitprogramm=[('Kapitel 1', L1 + '#k1'), ('Kapitel 3', L1 + '#k3'), ('Kapitel 5', L1 + '#k5')],
    clips=[('Schrägbild: die Front bleibt', CL + 's4-1-anim-schraegbild'),
           ('Winkel im Raum: der Schatten am Boden', CL + 's4-1-anim-raumwinkel')],
    themenseite=[('Schrägbild und Netz', T1 + '#definition'), ('Winkel im Raum', T1 + '#typen'), ('Plausibilität', T1 + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/raumgeometrie-grundlagen.html#k1'), ('Anwendungen', 'lernpfade/raumgeometrie-grundlagen.html#anwendungen')],
   uebergang=[('Aufgaben 1a bis 1d im Leitprogramm', L1 + '#k1'), ('Aufgaben 3a bis 3d im Leitprogramm', L1 + '#k3'),
              ('Aufgaben 5a bis 5d im Leitprogramm', L1 + '#k5')],
   automatisieren=[('Schrägbild-Werkstatt', WERK), ('Zufallsübungen zu Kapitel 3', L1 + '#k3'), ('Zufallsübungen zu Kapitel 5', L1 + '#k5')],
   verknuepfen=[('Raumdiagonale am Quader', TA + '#anim-quader'),
                ('Pultdach mit Ebenengleichung', S + '3d-ebenen.html#anim-pultdach-schraegbild')],
   verbindet=[('s4.2-2', 'Oberfläche berechnen')],
   stufen=[
    (r'Ich kann erklären, was ein Schrägbild richtig zeigt und was nicht.',
     r'Timo zeichnet einen Würfel mit der Kante 6 cm als Schrägbild und misst darin zwei Raumdiagonalen: 11.4 cm und 8.2 cm. Er schliesst: «Die Raumdiagonalen sind verschieden lang.» Erkläre den Fehler. Skizziere ein rechtwinkliges Dreieck in wahrer Grösse, das eine Raumdiagonale enthält, und berechne ihre Länge. Zwischen welchen Werten muss sie liegen?'
     + _wuerfel(),
     r'<p>Im Schrägbild sind nur Strecken parallel zur Frontfläche in wahrer Länge. Raumdiagonalen laufen auch in die Tiefe. Sie werden darum verzerrt, je nach Richtung länger oder kürzer. Am Würfel sind alle vier gleich lang.</p><p><strong>Ansatz:</strong> Eine Raumdiagonale ist die Hypotenuse über der Flächendiagonale \(e\) und einer Kante.</p>\[ e = \sqrt{6^2 + 6^2} \approx 8.49 \]'
     + _wuerfel_dreieck()
     + r'\[ d = \sqrt{e^2 + 6^2} = \sqrt{108} \approx 10.39 \]<p>Die Raumdiagonale ist 10.39 cm lang.</p><p>Schranken aus dem Dreieck: länger als 8.49 cm und kürzer als \(8.49 + 6 = 14.49\;\text{cm}\) ✓</p>'),
    (r'Ich kann eine räumliche Situation skizzieren, darin rechnen und das Resultat beurteilen.',
     r'Eine Laderampe ist ein Keil: horizontal 3 m lang, 1.2 m breit und am hohen Ende 0.8 m hoch. Eine Karre wird schräg über die Rampe geschoben, von einer unteren Ecke zur gegenüberliegenden oberen Ecke. Zeichne ein Schrägbild mit dem passenden rechtwinkligen Dreieck. Berechne die Länge des Weges und seinen Winkel gegen den Boden. Beurteile beides im Vergleich mit dem geraden Weg.',
     _rampe()
     + r'<p><strong>Ansatz:</strong> \(F\) liegt vertikal unter \(S\). Im Dreieck \(AFS\) liegt der rechte Winkel bei \(F\). Zuerst die Strecke \(\overline{AF}\) am Boden.</p>\[ \overline{AF} = \sqrt{3^2 + 1.2^2} \approx 3.23 \]\[ \overline{AS} = \sqrt{3^2 + 1.2^2 + 0.8^2} \approx 3.33 \]\[ \tan(\varphi) = \frac{0.8}{3.23} \]\[ \varphi \approx 13.9° \]<p>Der Weg ist 3.33 m lang und steigt mit \(13.9°\) an.</p><p>Der gerade Weg ist \(\sqrt{3^2 + 0.8^2} \approx 3.10\;\text{m}\) lang, mit \(\tan(\varphi) = \frac{0.8}{3}\) also \(\varphi \approx 14.9°\). Der schräge Weg ist etwas länger und bei gleicher Höhe etwas flacher, das ist plausibel.</p>'),
    (r'Ich kann ein fremdes Resultat mit einer Skizze und Schranken prüfen.',
     r'Ein Kirchturmdach ist eine gerade Pyramide mit quadratischer Grundfläche: Seite 5 m, Höhe 12 m. In einer Offerte steht für die Dachfläche \(240\;\text{m}^2\). Skizziere das Dach und finde ohne genaue Rechnung zwei Schranken, zwischen denen die Dachfläche liegen muss. Wie ist die falsche Zahl wohl entstanden? Berechne die Dachfläche.',
     _turm()
     + r'<p>Das Dach besteht aus vier Dreiecken mit der Grundseite 5 m. Ihre Höhe \(h_s\) (orange) ist die Hypotenuse über der Dachhöhe 12 m (grün) und der halben Seite 2.5 m. Sie liegt also zwischen 12 m und 14.5 m.</p>\[ 4 \cdot \frac{5 \cdot 12}{2} = 120 \]\[ 4 \cdot \frac{5 \cdot 14.5}{2} = 145 \]<p>Die Dachfläche liegt zwischen \(120\;\text{m}^2\) und \(145\;\text{m}^2\). Die Offerte ist viel zu hoch.</p><p>Vermutlich wurde \(4 \cdot 5 \cdot 12 = 240\) gerechnet: Der Faktor \(\frac{1}{2}\) der Dreiecksfläche fehlt, und statt \(h_s\) steht die Dachhöhe.</p>\[ h_s = \sqrt{12^2 + 2.5^2} \approx 12.26 \]\[ M = 4 \cdot \frac{5 \cdot 12.26}{2} \approx 122.6 \]<p>Die Dachfläche misst etwa \(122.6\;\text{m}^2\) ✓</p>'),
   ]),
 ]),

 dict(nr='4.2', titel='Stereometrie', seite=TA, kompetenzen=[

  # ── 4.2-1 Körper beschreiben ─────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Prisma', STEREO + '2'), ('Kegel und Mantel', STEREO + '6'), ('Stumpf', STEREO + '7')],
    leitprogramm=[('Prismen, Kapitel 1', LA + '#k1'), ('Pyramiden, Kapitel 3', LB + '#k3'), ('Kugel, Kapitel 3', LC + '#k3')],
    clips=[('Prisma und Zylinder', CL + 's4-2a-prisma-zylinder'),
           ('Pyramide und Kegel', CL + 's4-2b-pyramide-kegel')],
    themenseite=[('Prisma, Quader, Würfel', TA + '#definition'), ('Stümpfe', TB + '#typen'), ('Kugel und ihre Teile', TC + '#darstellungen')]),
   lernpfad=[('Lernpfad', 'lernpfade/stereometrie.html#k1'), ('Anwendungen', 'lernpfade/stereometrie.html#anwendungen')],
   uebergang=[('Prismen: Aufgaben 1a bis 1e', LA + '#k1'), ('Pyramiden: Aufgaben 3a bis 3e', LB + '#k3')],
   automatisieren=[('Schrägbild-Werkstatt mit 3D-Modell und Netz', WERK), ('Pyramiden: Zufallsübungen zu Kapitel 3', LB + '#k3')],
   verknuepfen=[('Kugelteile durch Schneiden', TC + '#anim-kugelteil'),
                ('Lagen von Kanten und Ebenen', T1 + '#anim-a1-lagen')],
   stufen=[
    (r'Ich kann Körper an ihren Eigenschaften unterscheiden.',
     r'Ein Körper hat genau sechs ebene Flächen. Zwei davon sind parallele Quadrate. Nora sagt: «Das ist ein Quader.» Paul sagt: «Das muss nicht sein.» Wer hat recht? Nenne zwei andere Körper, auf die die Beschreibung passt, und sag, woran man sie vom Quader unterscheidet. Was haben alle drei gemeinsam?',
     r'<p>Paul hat recht. Die Beschreibung passt auch auf diese Körper:</p><p><strong>Pyramidenstumpf</strong> mit quadratischer Grundfläche: Die beiden Quadrate sind verschieden gross, die vier Seitenflächen sind Trapeze.</p><p><strong>Schiefes Prisma</strong> mit quadratischer Grundfläche: Die Quadrate sind gleich gross, liegen aber nicht vertikal übereinander. Die Seitenflächen sind Parallelogramme, nicht alle sind Rechtecke.</p><p>Beim Quader sind die Quadrate gleich gross, und alle vier Seitenflächen sind Rechtecke.</p><p>Gemeinsam haben alle drei acht Ecken, zwölf Kanten, vier Seitenflächen und zwei parallele Quadrate als Grund- und Deckfläche.</p>'),
    (r'Ich kann runde Körper benennen und ihre Flächen und Schnitte beschreiben.',
     r'Die vier Figuren drehen sich je einmal ganz um die gestrichelte Achse. Welche Körper entstehen? Beschreibe für jeden, welche Flächen ihn begrenzen und welche Figur ein Schnitt durch die Achse zeigt.'
     + _drehfiguren(),
     r'<p><strong>(1) Kreiskegel:</strong> ein Kreis als Grundfläche und ein gewölbter Mantel, der in einer Spitze endet. Schnitt durch die Achse: gleichschenkliges Dreieck.</p><p><strong>(2) Kreiszylinder:</strong> zwei gleich grosse, parallele Kreise und ein gewölbter Mantel. Schnitt durch die Achse: Rechteck.</p><p><strong>(3) Kreiskegelstumpf:</strong> zwei parallele, verschieden grosse Kreise und ein gewölbter Mantel. Schnitt durch die Achse: gleichschenkliges Trapez.</p><p><strong>(4) Kugel:</strong> eine einzige gewölbte Fläche, keine ebene Fläche und keine Kante. Schnitt durch die Achse: Kreis mit dem Radius der Kugel.</p>'),
    (r'Ich kann aus wenigen Angaben auf einen Körper schliessen und beschreiben, was ein Schnitt verändert.',
     r'Eine Pyramide hat 16 Kanten. Welches Vieleck ist ihre Grundfläche, und wie viele Ecken und Flächen hat sie? Die Pyramide wird parallel zur Grundfläche durchgeschnitten, die Spitze fällt weg. Wie heisst der Restkörper, und wie viele Ecken, Kanten und Flächen hat er? Gibt es ein Prisma mit 16 Kanten?',
     r'<p><strong>Ansatz:</strong> Hat die Grundfläche \(n\) Ecken, gibt es \(n\) Kanten am Boden und \(n\) Kanten zur Spitze.</p>\[ 2n = 16 \]\[ n = 8 \]<p>Die Grundfläche ist ein Achteck. Die Pyramide hat \(8 + 1 = 9\) Ecken und \(8 + 1 = 9\) Flächen.</p><p>Der Restkörper ist ein <strong>Pyramidenstumpf</strong>. Statt der Spitze hat er oben ein zweites, kleineres Achteck: \(2 \cdot 8 = 16\) Ecken, \(3 \cdot 8 = 24\) Kanten und \(8 + 2 = 10\) Flächen.</p><p>Ein Prisma hat \(3n\) Kanten: unten \(n\), oben \(n\) und \(n\) dazwischen. 16 ist nicht durch 3 teilbar, also gibt es kein solches Prisma.</p>'),
   ]),

  # ── 4.2-2 Elemente, Volumen, Oberfläche berechnen ────────────
  dict(
   lernen=dict(
    praesentation=[('Raumdiagonale', STEREO + '1'), ('Pyramide: Stützdreiecke', STEREO + '5'), ('Kugelvolumen', STEREO + '10')],
    leitprogramm=[('Prismen, Kapitel 1 bis 5', LA + '#k1'), ('Pyramiden, Kapitel 1 bis 3', LB + '#k1'), ('Kugel, Kapitel 1 bis 4', LC + '#k1')],
    clips=[('Raumdiagonale: zweimal Pythagoras', CL + 's4-2a-anim-quader'),
           ('Kegel-Labor', CL + 's4-2b-anim-kegel-labor')],
    themenseite=[('Zylinder', TA + '#darstellungen'), ('Kegel', TB + '#darstellungen'), ('Kugel', TC + '#definition')]),
   lernpfad=[('Lernpfad', 'lernpfade/stereometrie.html#k2'), ('Anwendungen', 'lernpfade/stereometrie.html#anwendungen')],
   uebergang=[('Zylinder: Aufgaben 3a bis 3e', LA + '#k3'), ('Kegel: Aufgaben 3a bis 3e', LB + '#k3'), ('Kugel: Aufgaben 4a bis 4e', LC + '#k4')],
   automatisieren=[('Prismen: Zufallsübungen zu Kapitel 3', LA + '#k3'), ('Pyramiden: Zufallsübungen zu Kapitel 3', LB + '#k3'),
                   ('Kugel: Zufallsübungen zu Kapitel 2', LC + '#k2')],
   verknuepfen=[('Kugel im Zylinder', TC + '#anim-archimedes'),
                ('Schachtel mit grösstem Volumen', 'schwerpunkt/s3-3-polynomfunktionen.html#anim-schachtel')],
   stufen=[
    (r'Ich kann begründen, wie Volumen und Mantel verwandter Körper zusammenhängen.',
     r'Ein Kegel und ein Zylinder haben beide den Radius 6 cm und die Höhe 8 cm. Der Kegel hat genau ein Drittel des Zylindervolumens. Lars meint: «Dann hat er auch ein Drittel der Mantelfläche.» Prüfe das mit einer Rechnung. Erkläre, welche Strecke des Kegels dabei wichtig ist und warum sie beim Volumen nicht vorkommt.',
     r'<p><strong>Ansatz:</strong> Für den Kegelmantel braucht es die Mantellinie \(m\).</p>\[ m = \sqrt{6^2 + 8^2} = 10 \]\[ M_\text{Kegel} = \pi \cdot 6 \cdot 10 = 60\pi \approx 188.5 \]\[ M_\text{Zylinder} = 2\pi \cdot 6 \cdot 8 = 96\pi \approx 301.6 \]\[ \frac{60\pi}{96\pi} = 0.625 \]<p>Die Aussage stimmt nicht: \(188.5\;\text{cm}^2\) sind 62.5 % von \(301.6\;\text{cm}^2\), nicht ein Drittel.</p><p>Der Mantel liegt schräg im Raum. Seine Fläche hängt von der Länge entlang der Schräge ab, also von \(m\). Das Volumen hängt nur von der Grundfläche und der senkrechten Höhe ab: \(\frac{1}{3} \cdot \pi \cdot 6^2 \cdot 8 = 96\pi\;\text{cm}^3\) sind ein Drittel von \(288\pi\;\text{cm}^3\).</p>'),
    (r'Ich kann Mantellinie, Öffnungswinkel, Volumen und Flächen eines Körpers berechnen.',
     r'Ein Blumentopf ist innen ein Kegelstumpf: oben 10 cm Radius, unten 7 cm Radius, 14 cm hoch. Wie viele Liter fasst er? Er wird innen glasiert, am Boden und am Mantel. Wie gross ist diese Fläche? Denkt man sich den Kegelstumpf nach unten zum ganzen Kegel verlängert, wie gross ist dessen Öffnungswinkel?'
     + _topf(),
     r'<p><strong>Ansatz:</strong> Volumen des Kegelstumpfs mit \(R = 10\) und \(r = 7\), für den Mantel zuerst die Mantellinie \(m\).</p>\[ V = \frac{\pi \cdot 14}{3} \cdot (10^2 + 10 \cdot 7 + 7^2) \]\[ V = 1022\pi \approx 3210.7 \]<p>Der Topf fasst \(3210.7\;\text{cm}^3\), also etwa 3.2 Liter.</p>\[ m = \sqrt{14^2 + (10 - 7)^2} \approx 14.32 \]\[ M = \pi \cdot (10 + 7) \cdot m \approx 764.7 \]\[ A = M + \pi \cdot 7^2 \approx 918.6 \]<p>Glasiert werden etwa \(919\;\text{cm}^2\).</p><p>Der halbe Öffnungswinkel steckt im rechtwinkligen Dreieck mit den Katheten \(10 - 7 = 3\) und 14:</p>\[ \tan\left(\tfrac{w}{2}\right) = \frac{3}{14} \]\[ w \approx 24.2° \]'),
    (r'Ich kann mehrere Körper in einer Situation verbinden und rückwärts rechnen.',
     r'Ein zylindrisches Glas hat innen den Radius 4 cm und ist 15 cm hoch. Das Wasser steht 11 cm hoch. Nun werden Glaskugeln mit dem Radius 1.5 cm vorsichtig hineingelegt. Alle gehen ganz unter. Um wie viel steigt das Wasser pro Kugel? Wie viele Kugeln kann man höchstens hineinlegen, ohne dass Wasser überläuft?',
     r'<p><strong>Ansatz:</strong> Jede Kugel verdrängt ihr Volumen. Dieses Wasser füllt eine Zylinderschicht mit der Grundfläche \(\pi \cdot 4^2\).</p>\[ V_\text{Kugel} = \frac{4}{3}\pi \cdot 1.5^3 = 4.5\pi \]\[ 16\pi \cdot \Delta h = 4.5\pi \]\[ \Delta h = 0.28125 \]<p>Pro Kugel steigt das Wasser um etwa 0.28 cm.</p><p>Bis zum Rand fehlen \(15 - 11 = 4\;\text{cm}\):</p>\[ \frac{4}{0.28125} \approx 14.2 \]<p>Es sind höchstens 14 Kugeln. Kontrolle: 14 Kugeln heben das Wasser um \(14 \cdot 0.28125 \approx 3.94\;\text{cm}\), mit 15 Kugeln wären es 4.22 cm, das ist zu viel ✓</p>'),
   ]),

  # ── 4.2-3 Ähnlichkeit im Raum ────────────────────────────────
  dict(
   lernen=dict(
    praesentation=[('Ähnlichkeit: k, k² und k³', STEREO + '9')],
    leitprogramm=[('Pyramiden, Kapitel 4', LB + '#k4'), ('Kugel, Kapitel 5', LC + '#k5')],
    clips=[('Kegel köpfen: ein Achtel Volumen', CL + 's4-2b-anim-aehnlichkeit'),
           ('Füllt die Kugel immer zwei Drittel?', CL + 's4-2c-anim-archimedes')],
    themenseite=[('Stümpfe und Ähnlichkeit', TB + '#typen'), ('Ähnlichkeit und Dichte', TC + '#theorie')]),
   lernpfad=[('Lernpfad', 'lernpfade/stereometrie.html#k3'), ('Anwendungen', 'lernpfade/stereometrie.html#anwendungen')],
   uebergang=[('Pyramiden: Aufgaben 4a bis 4e', LB + '#k4'), ('Kugel: Aufgaben 5a bis 5e', LC + '#k5')],
   automatisieren=[('Pyramiden: Zufallsübungen zu Kapitel 4', LB + '#k4'), ('Kugel: Zufallsübungen zu Kapitel 5', LC + '#k5')],
   verknuepfen=[('Ballon: Volumen und Radius', 'schwerpunkt/s3-2a-potenzfunktionen.html#anim-ballon'),
                ('Ähnliche Figuren in der Ebene', 'grundlagen/g5-2d-zentrische-streckung-aehnlichkeit.html#aehnlichkeit')],
   stufen=[
    (r'Ich kann erklären, wie sich Längen, Flächen und Volumen beim Vergrössern verändern.',
     r'Ein Café ersetzt seine Becher durch ähnliche Becher, die in allen Längen 20 % grösser sind. Der Preis steigt um 50 %. Lou sagt: «50 % mehr zahlen für 20 % mehr Inhalt, das ist unfair.» Beurteile die Aussage. Um wie viel Prozent wächst die Fläche des Bechers?',
     r'<p>Der Becher ist in der Breite, in der Tiefe und in der Höhe je 1.2-mal so gross. Sein Inhalt wächst mit \(k^3\):</p>\[ 1.2^3 = 1.728 \]<p>Er fasst also 72.8 % mehr, nicht 20 %. Lou hat nur die Längen verglichen. Für 50 % mehr Geld gibt es 72.8 % mehr Inhalt. Pro Deziliter ist der grosse Becher sogar günstiger.</p><p>Flächen wachsen mit \(k^2\):</p>\[ 1.2^2 = 1.44 \]<p>Die Fläche des Bechers ist 44 % grösser.</p>'),
    (r'Ich kann mit dem Ähnlichkeitsfaktor Volumen und Längen im Körper berechnen.',
     r'Ein Messgefäss ist ein Kegel mit der Spitze nach unten. Es ist innen 18 cm hoch und fasst randvoll 1.2 Liter. Wie viel Wasser ist darin, wenn es 12 cm hoch steht? In welcher Höhe muss die Marke für 0.6 Liter angebracht werden?'
     + _messkegel(),
     r'<p><strong>Ansatz:</strong> Das Wasser bildet einen Kegel, der zum ganzen Gefäss ähnlich ist. Der Faktor ist das Verhältnis der Höhen.</p>\[ k = \frac{12}{18} = \frac{2}{3} \]\[ V = \left(\tfrac{2}{3}\right)^3 \cdot 1.2 = \frac{8}{27} \cdot 1.2 \approx 0.356 \]<p>Es sind etwa 0.36 Liter, also weniger als ein Drittel, obwohl das Wasser zwei Drittel hoch steht.</p><p>Für 0.6 Liter ist das Volumen halb so gross:</p>\[ k^3 = \frac{0.6}{1.2} = 0.5 \]\[ k = \sqrt[3]{0.5} \approx 0.794 \]\[ h = 0.794 \cdot 18 \approx 14.3 \]<p>Die Marke liegt etwa 14.3 cm über der Spitze. Das ist plausibel: Unten ist der Kegel schmal, darum liegt die halbe Menge weit oben.</p>'),
    (r'Ich kann aus Massen oder Volumen auf Längen und Flächen zurückschliessen.',
     r'Zwei massive Figuren aus derselben Bronze sind zueinander ähnlich. Die kleine wiegt 2.7 kg, ist 24 cm hoch und braucht 90 ml Schutzlack. Die grosse wiegt 6.4 kg. Wie hoch ist die grosse Figur, und wie viel Lack braucht sie bei gleich dicker Schicht? Wie schwer wäre eine dritte ähnliche Figur, die nur 12 cm hoch ist?',
     r'<p><strong>Ansatz:</strong> Bei gleichem Material verhalten sich die Massen wie die Volumen, also wie \(k^3\).</p>\[ k^3 = \frac{6.4}{2.7} = \frac{64}{27} \]\[ k = \frac{4}{3} \]\[ h = \frac{4}{3} \cdot 24 = 32 \]<p>Der Lack verteilt sich auf die Oberfläche, diese wächst mit \(k^2\):</p>\[ \left(\tfrac{4}{3}\right)^2 \cdot 90 = \frac{16}{9} \cdot 90 = 160 \]<p>Die grosse Figur ist 32 cm hoch und braucht 160 ml Lack.</p><p>Die dritte Figur ist halb so hoch wie die kleine, \(k = \frac{1}{2}\):</p>\[ \left(\tfrac{1}{2}\right)^3 \cdot 2.7 = 0.3375 \]<p>Sie würde etwa 0.34 kg wiegen, also ein Achtel der kleinen Figur.</p>'),
   ]),
 ]),
]
