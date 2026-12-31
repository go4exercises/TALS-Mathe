r"""Lernpfad 4.1 Grundlagen der Raumgeometrie (Schwerpunktfach): Schrägbild und Netz, Lage von Geraden und Ebenen, Winkel im Raum,
Stützdreieck, Skizze als Werkzeug, Überschlag, Cavalieri.
Felder: lernpfad_s1_3.py und verify_lernpfade.py. Nur eigene Aufgaben und Zahlen, auch nicht aus dem eigenen Material wiederholt.

Abgrenzung: Volumen und Oberfläche der einzelnen Körper gehören zu 4.2, Vektoren und Koordinaten zu 4.3. Die Trigonometrie der Ebene
(Grundlagenfach 5.3) wird benutzt.

Zeichnen  Blatt (eben), Koerperbild (Schrägbild), netz(), flach() (Dreieck in wahrer Form), quader_ecken(), pyramide_ecken(), prisma_ecken():
          allgemein gehalten, 4.2 und 4.3 können sie übernehmen. Koerperbild rechnet selbst aus, welche Kanten verdeckt sind.
HILFEN    rechnen aus den Eckpunkten: lage (zwei Geraden), lage_ge (Gerade und Ebene), schnitt_ee, winkel_ge, winkel_ee, winkel_bei, fuss,
          faltbar (Würfelnetz), schnittfigur (Ebene und Würfel), oberflaeche (Würfelbau).
"""
import itertools
import math

import numpy as np

from lernpfad_bild import BLAU, GITTER, GRAU, GRUEN, ORANGE, ROT, SCHWARZ, Raum, name, strecke, tafel
from lernpfad_raum import Blatt, flach, Koerperbild, nebeneinander, netz, prisma_ecken, pyramide_ecken, QUADER, quader_ecken, rechteck

SEITE = dict(datei='lernpfade/raumgeometrie-grundlagen.html', nr='4.1', titel='Grundlagen', matrix='s4a', nav='s4-1',
             lead='§A Aufgaben mit §T Teilaufgaben: Schrägbild und Netz, Lage von Geraden und Ebenen, Winkel im Raum, Skizze und Überschlag. '
                  'Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg.',
             vorwissen=r'Satz des Pythagoras und Winkelfunktionen im rechtwinkligen Dreieck, zum Beispiel \(\tan(\varphi) = \frac{3}{4}\), also \(\varphi \approx 36.87^\circ\).',
             vorlink=[('Präsentation Rechtwinkliges Dreieck', 'praesentationen/rechtwinkliges-dreieck.html'),
                      ('Themenseite Trigonometrische Berechnungen', 'grundlagen/g5-3-trigonometrische-berechnungen.html')],
             kurz=['Skizze und Plausibilität im Raum'],
             anwendung='Beginne jede Aufgabe mit einer Skizze. Zeichne das rechtwinklige Dreieck, mit dem du rechnest, daneben flach heraus.')
# Richtzeit in Minuten je Stufe (Annahmen, nicht erprobt)
ZEIT = dict(kern=[165], vertiefung=[40], zusatz=[10], anwendung=40)
# Teilaufgaben je Stufe und Kompetenz: Richtwerte, der Selbsttest erlaubt 10 % Abweichung
K = '4.1-1'
UMFANG = {('kern', K): 68, ('vertiefung', K): 11, ('zusatz', K): 2, ('anwendung', ''): 9}
OFFEN_MAX = 0                # Formeln, die der Selbsttest nicht auswerten kann

LERNEN = {f'p{n}': (f'Präsentation, Thema {n}', f'praesentationen/raumgeometrie-grundlagen.html#thema={n}') for n in range(1, 12)}


def t(text, resultat, loesung, pruefung, werte=None, **mehr):
    return dict(text=text, resultat=resultat, loesung=loesung, pruefung=pruefung, **(dict(werte=werte) if werte else {}), **mehr)


# ── Unabhängige Nachrechnung aus den Eckpunkten ───────────────────────────────────────────────────
def _mitte(e, *paare):
    """Kantenmitten ergänzen: ('M', 'BF')."""
    e = {k: np.array(v, float) for k, v in e.items()}
    for n, paar in paare:
        e[n] = (e[paar[0]] + e[paar[1]]) / 2
    return e


def _wuerfel(*paare):
    return _mitte(quader_ecken(2, 2, 2), *paare)


FIG = dict(                                                      # alle Figuren mit ihren Massen (Breite, Tiefe, Höhe)
    zeichnen=quader_ecken(7.5, 5, 4),
    wuerfel=_wuerfel(),
    lage=_mitte(quader_ecken(7, 4, 5), ('M', 'BF'), ('N', 'DH')),
    dreiecke=quader_ecken(6, 4, 3),
    diagonale=quader_ecken(12, 9, 8),
    mitte=_mitte(quader_ecken(12, 6, 7), ('M', 'GH')),
    pyramide={**pyramide_ecken([(14, 0), (14, 14), (0, 14), (0, 0)], (7, 7, 11))[0], 'M': (7, 7, 0), 'N': (7, 14, 0), 'R': (7, 0, 0)},
    netzpyr={**pyramide_ecken([(6, 0), (6, 6), (0, 6), (0, 0)], (3, 3, 4))[0], 'M': (3, 3, 0), 'N': (3, 6, 0)},
    randpyr={**pyramide_ecken([(6, 0), (6, 8), (0, 8), (0, 0)], (3, 0, 6))[0], 'M': (3, 0, 0)},
    ebene={**quader_ecken(20, 15, 8), 'L': (15 - 0.64 * 15, 0.64 * 20, 0)},             # L teilt AC im Verhältnis 20² : 15²
    prisma=_mitte(prisma_ecken([(3 * math.sqrt(3), 0), (3 * math.sqrt(3), 6), (0, 3)], 9)[0], ('M', 'AB')),
    pavillon=_mitte({**pyramide_ecken([(2.5 * math.sin(math.radians(60 * i + 9)), 2.5 * math.cos(math.radians(60 * i + 9))) for i in range(6)], (0, 0, 1.8))[0],
                     'M': (0, 0, 0)}, ('N', 'AB')),
    rahmen=_mitte(quader_ecken(160, 110, 80), ('S', 'AG')),
)


def _pt(fig, c):
    return np.array(FIG[fig][c], float)


def _ebene(fig, namen):
    a, b, c = (_pt(fig, x) for x in namen[:3])
    n = np.cross(b - a, c - a)
    return a, n / np.linalg.norm(n)


def abst(fig, paar):
    return float(np.linalg.norm(_pt(fig, paar[1]) - _pt(fig, paar[0])))


def lage(fig, g, h):
    a, b, c, d = (_pt(fig, x) for x in g + h)
    u, v = b - a, d - c
    if np.linalg.norm(np.cross(u, v)) < 1e-9:
        return 'parallel' if np.linalg.norm(np.cross(u, c - a)) > 1e-9 else 'identisch'
    return 'schneidend' if abs(np.dot(np.cross(u, v), c - a)) < 1e-9 else 'windschief'


def _name(fig, P):
    return next((k for k in FIG[fig] if np.linalg.norm(_pt(fig, k) - P) < 1e-9), None)


def lage_ge(fig, g, e):
    """'parallel', 'in' oder der Name des Durchstosspunkts ('Mitte' für den Mittelpunkt des Quaders)."""
    a, n = _ebene(fig, e)
    p, q = (_pt(fig, x) for x in g)
    u = q - p
    if abs(np.dot(u, n)) < 1e-9:
        return 'in' if abs(np.dot(p - a, n)) < 1e-9 else 'parallel'
    s = p + np.dot(a - p, n) / np.dot(u, n) * u
    if np.linalg.norm(s - np.mean([_pt(fig, c) for c in 'ABCDEFGH'], axis=0)) < 1e-9:
        return 'Mitte'
    return _name(fig, s)


def schnitt_ee(fig, e, f):
    """Schnittgerade zweier Ebenen: (Richtung parallel zur Kante, läuft durch die Mitte des Bodens)."""
    (a, n), (b, m) = _ebene(fig, e), _ebene(fig, f)
    r = np.cross(n, m)
    kante = next(k for k in ('AB', 'BC', 'AE') if np.linalg.norm(np.cross(r, _pt(fig, k[1]) - _pt(fig, k[0]))) < 1e-9)
    boden = (_pt(fig, 'A') + _pt(fig, 'C')) / 2
    return kante, abs(np.dot(boden - a, n)) < 1e-9 and abs(np.dot(boden - b, m)) < 1e-9


def lage_ee(fig, e, f):
    (a, n), (b, m) = _ebene(fig, e), _ebene(fig, f)
    if np.linalg.norm(np.cross(n, m)) > 1e-9:
        return 'schneidend'
    return 'identisch' if abs(np.dot(b - a, n)) < 1e-9 else 'parallel'


def fuss(fig, p, e):
    """Name des Lotfusspunkts von p in der Ebene e."""
    a, n = _ebene(fig, e)
    P = _pt(fig, p)
    return _name(fig, P - np.dot(P - a, n) * n)


def dreieck(fig, g, e):
    """Stützdreieck für den Winkel zwischen Gerade und Ebene: Schnittpunkt, Lotfusspunkt, anderer Punkt."""
    s = lage_ge(fig, g, e)
    p = g.replace(s, '')
    return ''.join(sorted(s + p + fuss(fig, p, e)))


def winkel_ge(fig, g, e):
    u = _pt(fig, g[1]) - _pt(fig, g[0])
    return math.degrees(math.asin(abs(np.dot(u, _ebene(fig, e)[1])) / np.linalg.norm(u)))


def winkel_ee(fig, e, f):
    return math.degrees(math.acos(min(1, abs(np.dot(_ebene(fig, e)[1], _ebene(fig, f)[1])))))


def winkel_bei(fig, w):
    """Winkel ABC mit Scheitel in der Mitte des Namens."""
    a, b, c = (_pt(fig, x) for x in w)
    return math.degrees(math.acos(np.dot(a - b, c - b) / np.linalg.norm(a - b) / np.linalg.norm(c - b)))


def _wuerfelseiten(zellen):
    """Faltet die Anordnung: nach aussen zeigende Richtung jeder Zelle, die Startzelle liegt unten."""
    start = zellen[0]
    lagen = {start: (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, -1)))}      # rechts, oben (im Netz), aussen
    offen_ = [start]
    while offen_:
        x, y = z = offen_.pop()
        r, o, n = lagen[z]
        for nachbar, neu in (((x + 1, y), (-n, o, r)), ((x - 1, y), (n, o, -r)), ((x, y + 1), (r, -n, o)), ((x, y - 1), (r, n, -o))):
            if nachbar in zellen and nachbar not in lagen:
                lagen[nachbar] = neu
                offen_.append(nachbar)
    return {z: tuple(int(k) for k in l[2]) for z, l in lagen.items()}


def faltbar(k):
    seiten = _wuerfelseiten(ANORDNUNG[k])
    return len(seiten) == 6 and len(set(seiten.values())) == 6


def koerper(k):
    """Name des Körpers, der aus NETZE[k] entsteht, sonst None. Geprüft wird an den Vielecken: Anzahl, Seitenlängen, Lage."""
    if isinstance(NETZE[k], dict):                                # Kreis r und Sektor s mit dem halben Winkel
        n = NETZE[k]
        return 'Kegel' if n['r'] < n['s'] and abs(2 * n['halb'] * n['s'] - 2 * math.pi * n['r']) < 1e-9 else None
    def seiten(f):
        return [math.dist(a, b) for a, b in zip(f, f[1:] + f[:1])]
    drei, vier = ([f for f in NETZE[k] if len(f) == n] for n in (3, 4))
    if len(vier) == 3 and len(drei) == 2:                         # Streifen aus drei Rechtecken, Dreiecke müssen an beiden Enden liegen
        oben = max(y for f in vier for _, y in f)
        enden = {max(y for _, y in f) > oben + 1e-9 for f in drei}
        breiten = sorted(max(x for x, _ in f) - min(x for x, _ in f) for f in vier)
        passt = all(np.allclose(sorted(seiten(f)), breiten) for f in drei)
        return 'gerades dreiseitiges Prisma' if passt and len(enden) == 2 else None
    if len(vier) == 1 and len(drei) == 4:                         # Quadrat und vier gleiche gleichschenklige Dreiecke, hoch genug
        a = seiten(vier[0])[0]
        gleich_ = np.allclose(seiten(vier[0]), a) and all(np.allclose(sorted(seiten(f)), sorted([a] + [max(seiten(drei[0]))] * 2)) for f in drei)
        return 'quadratische Pyramide' if gleich_ and max(seiten(drei[0])) > a / math.sqrt(2) else None
    return None


def skizze(fuss_, ziel):
    """Skizze, in der Fusspunkt und Ziel so liegen (Anteile von Tiefe und Breite des Bodens, Spiegelungen zählen gleich)."""
    def formen(a, b):
        return {tuple(round(abs(m - v), 6) for m, v in zip((x, y, x, y), a + b)) for x in (0, 1) for y in (0, 1)}
    treffer = [n for n, (_, a, b) in SKIZZEN.items() if formen(a, b) == formen(fuss_, ziel)]
    return f'Skizze {treffer[0]}' if len(treffer) == 1 else treffer


def fehler(k):
    """Sucht den Zeichenfehler in den Daten der Skizze."""
    d = FEHLERDATEN[k]
    e = {c: np.array(q, float) for c, q in d['ecken'].items()}
    aus = []
    if any('D' in kante for kante in d.get('ausgezogen', ())):    # D ist die verdeckte Ecke
        aus.append(0)
    if 'H' in e and any(np.linalg.norm(np.cross(e[a] - e[b], e['A'] - e['D'])) > 1e-9 for a, b in ('BC', 'FG', 'EH')):
        aus.append(1)
    if 'recht' in d and abs(np.dot(*(e[c] - e[d['recht']] for c in 'MNS' if c != d['recht']))) > 1e-9:
        aus.append(2)
    if 'fuss' in d and np.linalg.norm(e[d['fuss']] - (e['A'] + e['C']) / 2) > 1e-9:
        aus.append(3)
    return FEHLER_LISTE[aus[0]] if len(aus) == 1 else aus


def schnittecken(punkte):
    """Ecken der Schnittfigur einer Ebene (drei Punkte) mit dem Würfel FIG['wuerfel'], der Reihe nach."""
    e = {k: _pt('wuerfel', k) for k in 'ABCDEFGH'}
    a, b, c = (np.array(p, float) for p in punkte)
    n = np.cross(b - a, c - a)
    ecken = []
    for k in ('AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH'):
        p, q = e[k[0]], e[k[1]]
        f, g = np.dot(p - a, n), np.dot(q - a, n)
        for s in ([f / (f - g)] if abs(f - g) > 1e-9 else [0, 1] if abs(f) < 1e-9 else []):
            if -1e-9 <= s <= 1 + 1e-9 and not any(np.linalg.norm(p + s * (q - p) - r) < 1e-9 for r in ecken):
                ecken.append(p + s * (q - p))
    m = np.mean(ecken, axis=0)
    u = (ecken[0] - m) / np.linalg.norm(ecken[0] - m)
    v = np.cross(n, u) / np.linalg.norm(n)
    return sorted(ecken, key=lambda p: math.atan2(np.dot(p - m, v), np.dot(p - m, u)))


def schnittfigur(k):
    p = schnittecken(EBENEN[k])
    n = len(p)
    seiten = [p[(i + 1) % n] - p[i] for i in range(n)]
    l = [np.linalg.norm(s) for s in seiten]
    gleich_ = lambda *w: max(w) - min(w) < 1e-9
    recht = all(abs(np.dot(seiten[i], seiten[i - 1])) < 1e-9 for i in range(n))
    par = [i for i in range(n // 2) if np.linalg.norm(np.cross(seiten[i], seiten[i + n // 2])) < 1e-9] if n % 2 == 0 else []
    if n == 3:
        return 'gleichseitiges Dreieck' if gleich_(*l) else 'Dreieck'
    if n == 4:
        if recht:
            return 'Quadrat' if gleich_(*l) else 'Rechteck, kein Quadrat'
        if len(par) == 2:
            return 'Raute, kein Quadrat' if gleich_(*l) else 'Parallelogramm'
        return 'gleichschenkliges Trapez' if len(par) == 1 and gleich_(l[1 - par[0]], l[3 - par[0]]) else 'Viereck'
    weiten = [np.linalg.norm(q - np.mean(p, axis=0)) for q in p]
    return 'regelmässiges Sechseck' if n == 6 and gleich_(*l) and gleich_(*weiten) else f'{n}-Eck'


def oberflaeche(k):
    z = set(BAU[k])
    return sum((x + a, y + b, w + c) not in z for x, y, w in z for a, b, c in itertools.chain(*(((s, 0, 0), (0, s, 0), (0, 0, s)) for s in (1, -1))))


def anzahl(k):
    return len(BAU[k])


HILFEN = dict(abst=abst, lage=lage, lage_ge=lage_ge, lage_ee=lage_ee, koerper=koerper, skizze=skizze, fehler=fehler, schnitt_ee=schnitt_ee, dreieck=dreieck, winkel_ge=winkel_ge, winkel_ee=winkel_ee,
              winkel_bei=winkel_bei, faltbar=faltbar, schnittfigur=schnittfigur, oberflaeche=oberflaeche, anzahl=anzahl)


def w(fig, *strecken, **mehr):
    """werte für den Lösungsweg: Streckenlängen der Figur (str_AC) und weitere Ausdrücke."""
    return {**{'str_' + s: f"abst('{fig}', '{s}')" for s in strecken}, **mehr}



# ── Angaben zu einzelnen Aufgaben ─────────────────────────────────────────────────────────────────
ANORDNUNG = dict(A=[(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, -1)],
                 B=[(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2)],
                 C=[(0, 1), (1, 1), (1, 0), (2, 0), (3, 0), (3, -1)],
                 D=[(0, 0), (1, 0), (2, 0), (2, 1), (3, 0), (3, 1)])


def _ngon(P, Q, n=3):
    """Regelmässiges n-Eck links von der Strecke PQ."""
    p, d, r = [np.array(P, float)], np.array(Q, float) - np.array(P, float), 2 * math.pi / n
    for _ in range(n - 1):
        p.append(p[-1] + d)
        d = np.array((d[0] * math.cos(r) - d[1] * math.sin(r), d[0] * math.sin(r) + d[1] * math.cos(r)))
    return [tuple(float(c) for c in q) for q in p]


def _faecher(a=1.5, s=2.6):
    """Pyramidennetz: vier Dreiecke mit gemeinsamer Spitze, das Quadrat am zweiten."""
    w_ = 2 * math.asin(a / 2 / s)
    P = [(s * math.sin(w_ * (i - 1.5)), -s * math.cos(w_ * (i - 1.5))) for i in range(5)]
    return [[(0.0, 0.0), P[i], P[i + 1]] for i in range(4)] + [_ngon(P[2], P[1], 4)]


_STREIFEN = [rechteck(1.5 * i, 0, 1.5, 2.4) for i in range(3)]
NETZE = dict(A=_STREIFEN + [_ngon((1.5, 2.4), (3, 2.4)), _ngon((3, 0), (1.5, 0))], B=dict(r=1.15, s=3.2, halb=math.pi * 1.15 / 3.2), C=_faecher(),
             E=_STREIFEN + [_ngon((0, 2.4), (1.5, 2.4)), _ngon((3, 2.4), (4.5, 2.4))])       # E gehört zu den Anordnungen A bis D
# Skizzen: Art, Fusspunkt des Lots, Ziel (Anteile der Tiefe von hinten und der Breite von links)
SKIZZEN = dict(A=('nachbar', (0, 0), (0, 1)), B=('seite', (0.5, 0.5), (0.5, 1)), C=('mitte', (0.5, 0.5), (0, 1)), D=('kante', (0, 0.5), (1, 1)), E=('ecke', (0, 0), (1, 1)))
_QF, _PF = quader_ecken(5.6, 4, 3.6), {**pyramide_ecken([(5, 0), (5, 5), (0, 5), (0, 0)], (2.5, 2.5, 5))[0], 'M': (2.5, 2.5, 0), 'N': (2.5, 5, 0), 'T': (3.6, 1.1, 0)}
FEHLERDATEN = dict(A=dict(ecken=_QF, ausgezogen=['DH', 'DC']), B=dict(ecken={**_QF, 'G': (0, 6.9, 3.6), 'C': (0, 6.9, 0)}), C=dict(ecken=_PF, recht='N'), D=dict(ecken=_PF, fuss='T'))
_W = _wuerfel(('a', 'BF'), ('b', 'AB'), ('c', 'BC'), ('d', 'GH'), ('e', 'AE'))
EBENEN = dict(A=[_W[c] for c in 'ADF'], B=[_W[c] for c in 'AaG'], C=[_W[c] for c in 'bcE'], D=[_W[c] for c in 'cde'])
_ALLE = list(itertools.product(range(3), repeat=3))
BAU = dict(B=[z for z in _ALLE if z[1:] != (1, 1)])


# ── Bilder ────────────────────────────────────────────────────────────────────────────────────────
Q30 = dict(winkel=30, kurz=0.5)                                  # Würfel: bei 45° fielen Diagonalen im Bild auf Kanten
VORN = dict(winkel=90, kurz=0.35)                                # Drehkörper: Blick von vorn, etwas von oben


def quaderbild(fig, massstab, namen='ABCDEFGH', **blick):
    k = Koerperbild(massstab, **blick)
    k.polyeder({c: FIG[fig][c] for c in 'ABCDEFGH'}, QUADER)
    k.ecken.update({c: np.array(p, float) for c, p in FIG[fig].items()})
    k.namen(namen)
    return k


def pyramidenbild(fig, massstab, seiten='ABCD', namen='ABCDS', **blick):
    k = Koerperbild(massstab, **blick)
    k.polyeder({c: FIG[fig][c] for c in seiten + 'S'}, [seiten] + [a + b + 'S' for a, b in zip(seiten, seiten[1:] + seiten[0])])
    k.ecken.update({c: np.array(p, float) for c, p in FIG[fig].items()})
    k.namen(namen)
    return k


def wahr(fig, boden, fuss_, oben, masse=(), winkel=(), gross=150):
    """Stützdreieck in wahrer Form: rechter Winkel bei fuss_, boden links, oben senkrecht darüber. Längen aus FIG."""
    d, h = abst(fig, boden + fuss_), abst(fig, fuss_ + oben)
    return flach(f'Dreieck {boden}{fuss_}{oben} in wahrer Form, rechter Winkel bei {fuss_}', {boden: (0, 0), fuss_: (d, 0), oben: (d, h)}, fuss_, gross / max(d, h), masse, winkel)


def bild_im_bild():
    k = quaderbild('zeichnen', 26)
    k.mass('AB', '7.5 cm', seite=1)
    k.mass('BC', '5 cm', seite=1)
    k.mass('AE', '4 cm')
    k.strecke('AF', ORANGE, 2.2)
    return k.fertig('Schrägbild eines Quaders ABCDEFGH, 7.5 cm breit, 5 cm tief und 4 cm hoch; die Diagonale AF der Front ist eingezeichnet')


def _zeichne(form):
    """Lösungsbilder auf Karopapier; die Ecke A liegt auf einem Gitterpunkt."""
    k = Koerperbild(36)
    if form == 'zylinder':
        k = Koerperbild(36, 90, 0.5)
        k.drehkoerper((0, 0, 0), 1.5, 1.5, 4)
        k.ecken['A'] = np.array((1.5, -1.5, 0))                   # Bezugspunkt des Gitters, nicht beschriftet
        k.strecke(((0, 0, 0), (0, 1.5, 0)), GRUEN, 1.6)
        k.punkt((0, 0, 0))
        k.punkt((0, 0, 4))
        k.mass(((0, 0, 0), (0, 1.5, 0)), '1.5 cm', GRUEN, bei=(0.5,))
        k.mass(((0, 1.5, 0), (0, 1.5, 4)), '4 cm', seite=1)
        breit, hoch = 5, 6.5
    elif form == 'quader':
        k.polyeder(quader_ecken(5, 3, 2.5), QUADER)
        k.mass('AB', '5 cm', seite=1)
        k.mass('AE', '2.5 cm', bei=(0.5,))
        k.mass('BC', '1.5 cm', seite=1)
        breit, hoch = 7, 4.5
    else:
        e, f = pyramide_ecken([(4, 0), (4, 4), (0, 4), (0, 0)], (2, 2, 5))
        k.polyeder(e, f)
        k.verdeckt('AC', GRUEN)
        k.verdeckt('BD', GRUEN)
        k.ecken['M'] = np.array((2, 2, 0.0))
        k.strecke('MS', GRUEN)
        k.punkt('M', 'M')
        k.mass('AB', '4 cm', seite=1)
        k.mass('BC', '2 cm', seite=1)
        k.mass('MS', '5 cm', GRUEN, bei=(0.12, 0.16, 0.2, 0.24, 0.28))
        breit, hoch = 7, 7
    x, y = k.p('A')
    x0, y0 = x / 36 - 0.5, -y / 36 - 0.5
    d = ''.join(f'M{36 * (x0 + i / 2):.1f} {-36 * y0:.1f}V{-36 * (y0 + hoch):.1f}' for i in range(2 * breit + 1))
    d += ''.join(f'M{36 * x0:.1f} {-36 * (y0 + i / 2):.1f}H{36 * (x0 + breit):.1f}' for i in range(int(2 * hoch) + 1))
    k.teile.insert(0, f'<path d="{d}" stroke="{GITTER}" stroke-width="0.8" fill="none"/>')
    k.ausdehnung = getattr(k, 'ausdehnung', []) + [(36 * x0, -36 * y0), (36 * (x0 + breit), -36 * (y0 + hoch))]
    k.namen({'quader': 'ABCDEFGH', 'pyramide': 'ABCDS', 'zylinder': ''}[form])
    return k.fertig({'quader': 'Schrägbild des Quaders auf Karopapier', 'pyramide': 'Schrägbild der Pyramide auf Karopapier: Die Spitze liegt 5 cm über dem Schnittpunkt der Diagonalen',
                     'zylinder': 'Zylinder auf Karopapier: zwei Ellipsen, 3 cm breit und 1.5 cm hoch, im Abstand von 4 cm; die hintere Hälfte der unteren ist gestrichelt'}[form])


def bild_wuerfel():
    k = quaderbild('wuerfel', 84, **Q30)
    for s, f in (('CF', ORANGE), ('BG', GRUEN), ('AG', SCHWARZ)):
        k.strecke(s, f, 2.2)
    return k.fertig('Schrägbild eines Würfels ABCDEFGH mit den Strecken AG, BG und CF')


def _anordnung(k):
    z = ANORDNUNG[k]
    return netz(f'Anordnung {k} aus sechs Quadraten', [rechteck(x, y, 1, 1) for x, y in z], 34, breite=184,
                zahlen=[((x + 0.5, y + 0.5), str(i)) for i, (x, y) in enumerate(z, 1)])


def netz_kegel(r=1.15, s=3.2, m=26):
    """Mantel als Kreissektor (Bogen = Umfang des Grundkreises) und Grundkreis, der ihn berührt."""
    bl, halb = Blatt(m), math.pi * r / s
    bogen_ = [(s * math.sin(a), -s * math.cos(a)) for a in np.linspace(-halb, halb, 60)]
    bl.zug([(0, 0), *bogen_], BLAU, zu=True, fuellung=0.09)
    bl.zug([(r * math.cos(a), -s - r + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 73)[:-1]], BLAU, zu=True, fuellung=0.09)
    return bl.fertig('Netz aus einem Kreissektor und einem Kreis', breite=184)


BILD_NETZE = tafel([
    ('Netz A', netz('Netz aus drei Rechtecken nebeneinander und zwei gleichen Dreiecken', NETZE['A'], 30, breite=184)),
    ('Netz B', netz_kegel(NETZE['B']['r'], NETZE['B']['s'])),
    ('Netz C', netz('Netz aus vier gleichen gleichschenkligen Dreiecken mit gemeinsamer Spitze und einem Quadrat', NETZE['C'], 38, breite=184))], spalten=3, breit=150)
BILD_ANORDNUNG = tafel([(f'Anordnung {k}', _anordnung(k)) for k in 'ABCD']
                       + [('Anordnung E', netz('Anordnung E: drei Rechtecke nebeneinander, an der oberen Seite des ersten und des dritten je ein Dreieck', NETZE['E'], 30, breite=184,
                                               zahlen=[((1.5 * i + 0.75, 1.2), str(i + 1)) for i in range(3)] + [((0.75, 2.85), '4'), ((3.75, 2.85), '5')]))], spalten=3, breit=150)


def loesung_tetraeder():
    s, h = 3, 1.5 * math.sqrt(3)
    f = [_ngon((0, 0), (s, 0)), [(s, 0), (2 * s, 0), (1.5 * s, h)], [(s, 0), (1.5 * s, h), (s / 2, h)], [(s / 2, h), (1.5 * s, h), (s, 2 * h)]]
    return netz('Netz des Tetraeders: vier gleichseitige Dreiecke, zusammen ein grosses gleichseitiges Dreieck', f, 38, karo=(-0.5, 6.5, -0.5, 5.5),
                masse=[(((0, 0), (s, 0)), '3 cm'), (((2 * s, 0), (1.5 * s, h)), '3 cm')])


def loesung_pyramidennetz():
    a, b = 2.5, 2 * math.sqrt(2)
    f = [rechteck(0, 0, 4, 3), [(0, 0), (4, 0), (2, -a)], [(0, 3), (4, 3), (2, 3 + a)], [(0, 0), (0, 3), (-b, 1.5)], [(4, 0), (4, 3), (4 + b, 1.5)]]
    svg = netz('Netz der Pyramide: Rechteck 4 cm mal 3 cm mit vier Dreiecken; Höhe der Dreiecke 2.5 cm und 2.83 cm', f, 32, karo=(-3, 7, -3, 6),
               masse=[(((0, 0), (4, 0)), '4 cm', -1, (0.5,)), (((0, 0), (0, 3)), '3 cm', 1, (0.5,)), (((2, 3), (2, 3 + a)), '2.5 cm', None, (0.17,)), (((4, 1.5), (4 + b, 1.5)), '2.83 cm', None, (0.38,))])
    return svg.replace('</g></svg>', ''.join(f'<path d="M{32 * x:.1f} {-32 * y:.1f}L{32 * u:.1f} {-32 * v:.1f}" stroke="{GRUEN}" stroke-width="1.6"/>'
                                            for x, y, u, v in ((2, 3, 2, 3 + a), (4, 1.5, 4 + b, 1.5))) + '</g></svg>')


def bild_pyramidennetz():
    f = [rechteck(0, 0, 6, 6)] + [[(0, 0), (6, 0), (3, -5)], [(6, 0), (6, 6), (11, 3)], [(6, 6), (0, 6), (3, 11)], [(0, 6), (0, 0), (-5, 3)]]
    bl = Blatt(15)
    for q in f:
        bl.zug(q, BLAU, 0, zu=True, fuellung=0.09, linie=False)
    for q in f[1:]:
        bl.zug([q[1], q[2], q[0]], BLAU)
        bl.zug(q[:2], BLAU, 1.3, '4 3')
    bl.strecke(((6, 3), (11, 3)), GRUEN, 2)
    bl.recht((6, 3), (11, 3), (6, 6), 0.7)
    bl.mass(((0, 0), (0, 6)), '6 cm', seite=1)
    bl.mass(((6, 3), (11, 3)), '5 cm', GRUEN, seite=1, bei=(0.4,))
    return bl.fertig('Netz einer Pyramide: Quadrat mit der Seite 6 cm, an jeder Seite ein gleichschenkliges Dreieck mit der Höhe 5 cm')


def bild_lage():
    k = quaderbild('lage', 32)
    k.punkt('M', 'M')
    k.punkt('N', 'N')
    return k.fertig('Schrägbild eines Quaders ABCDEFGH; M ist die Mitte der Kante BF, N die Mitte der Kante DH')


def loesung_lage():
    k = quaderbild('lage', 16)                                    # klein, damit die Buchstaben am Handy lesbar bleiben
    k.punkt('M', 'M')
    k.punkt('N', 'N')
    e = {c: np.array(p, float) for c, p in FIG['lage'].items()}
    s = e['A'] + 2 * (e['M'] - e['A'])
    k.strecke((e['A'], e['A'] + 2.12 * (e['M'] - e['A'])), ORANGE, 2.2)
    k.strecke((e['E'], e['E'] + 2.12 * (e['F'] - e['E'])), ORANGE, 2.2)
    k.punkt(s, 'S', ORANGE)
    return k.fertig('Die Geraden AM und EF schneiden sich in S rechts vom Quader')


def bild_ebenen():
    return quaderbild('lage', 32).fertig('Schrägbild eines Quaders ABCDEFGH')


def loesung_ebenen():
    k = quaderbild('lage', 32)
    k.zug('ACGE', ORANGE, 1.6, zu=True, fuellung=0.13)
    k.zug('BDHF', GRUEN, 1.6, zu=True, fuellung=0.13)
    unten, oben = (0.5 * (k.punkt_von(a) + k.punkt_von(b)) for a, b in ('AC', 'EG'))
    k.strecke((unten, oben), SCHWARZ, 3)
    k.punkt(unten, 'P')
    k.punkt(oben, 'Q')
    return k.fertig('Die Ebenen ACGE und BDHF schneiden sich in der Geraden PQ durch die Mitten von Boden und Deckfläche')


def _schnittbild(k, figur_=False, breite=None, massstab=60):
    b = Koerperbild(massstab, **Q30)
    b.polyeder(quader_ecken(2, 2, 2), QUADER)
    if figur_:
        b.zug(schnittecken(EBENEN[k]), ORANGE, 2.2, zu=True, fuellung=0.2)
    for P in EBENEN[k]:
        b.punkt(P, farbe=ORANGE, r=4.5)
    return b.fertig(f'Würfel {k} mit drei markierten Punkten' + (' und der Schnittfigur' if figur_ else ''), breite=breite)


BILD_SCHNITT = tafel([(f'Würfel {k}', _schnittbild(k, breite=184)) for k in 'ABCD'], spalten=4, breit=130)


def bild_stuetz(gerade=None, dreieck_=None, recht=None, massstab=38):
    k = quaderbild('dreiecke', massstab)
    if dreieck_:
        a, b, c = dreieck_
        k.zug(dreieck_, GRUEN, 1.8, zu=True, fuellung=0.16)
        k.recht(recht, *(x for x in dreieck_ if x != recht), 0.45)
        k.strecke(gerade, ORANGE, 2.4)
    return k.fertig('Schrägbild eines Quaders ABCDEFGH' + (f' mit dem Dreieck {dreieck_}' if dreieck_ else ''))


def bild_diagonale(voll=False):
    k = quaderbild('diagonale', 17)
    k.mass('AB', '12 cm', seite=1)
    k.mass('BC', '9 cm', seite=1)
    k.mass('AE', '8 cm')
    k.strecke('AG', ORANGE, 2.4)
    if voll:
        k.strecke('AC', GRUEN)
        k.strecke('CG', GRUEN, 2.4)
        k.recht('C', 'A', 'G', 1)
        k.winkel('A', 'C', 'G', 'φ', 4.2)
    return k.fertig('Quader ABCDEFGH, 12 cm breit, 9 cm tief, 8 cm hoch, mit der Raumdiagonale AG' + (' und dem Stützdreieck ACG' if voll else ''))


def bild_pyramide(voll=False):
    k = pyramidenbild('pyramide', 13.5)
    k.mass('AB', '14 cm', seite=1)
    k.strecke('MS', GRUEN, 1.8)
    k.punkt('M', 'M')
    if voll == 'flaeche':
        k.strecke('MN', GRUEN)
        k.strecke('NS', ORANGE, 2.4)
        k.recht('M', 'N', 'S', 1)
        k.winkel('N', 'M', 'S', 'α', 3)
        k.punkt('N', 'N')
    elif voll == 'kante':
        k.strecke('MB', GRUEN)
        k.strecke('BS', ORANGE, 2.4)
        k.recht('M', 'B', 'S', 1)
        k.winkel('B', 'M', 'S', 'β', 3.4)
    elif voll:
        k.strecke('NR', GRUEN)
        k.strecke('NS', ORANGE, 2.4)
        k.strecke('RS', ORANGE, 2.4)
        k.winkel('S', 'R', 'N', 'γ', 3, abstand=15)
        k.punkt('N', 'N')
        k.punkt('R', 'R')
    else:
        k.mass('MS', '11 cm', GRUEN)
    return k.fertig('Gerade quadratische Pyramide ABCDS mit der Höhe MS' + (' und eingezeichnetem Stützdreieck' if voll else ', Grundkante 14 cm, Höhe 11 cm'))


def bild_mitte(voll=False):
    k = quaderbild('mitte', 16 if voll else 21)
    k.mass('AB', '12 cm', seite=1)
    k.mass('BC', '6 cm', seite=1)
    k.mass('AE', '7 cm')
    k.strecke('AM', ORANGE, 2.4)
    if voll:
        k.ecken['P'] = (k.punkt_von('C') + k.punkt_von('D')) / 2
        k.strecke('AP', GRUEN)
        k.strecke('PM', GRUEN)
        k.recht('P', 'A', 'M', 0.9)
        k.punkt('P', 'P')
    else:
        k.strecke('BM', ORANGE, 2.4)
    k.punkt('M', 'M')
    return k.fertig('Quader ABCDEFGH, 12 cm breit, 6 cm tief, 7 cm hoch; M ist die Mitte der Kante GH' + (', P die Mitte von CD' if voll else ', eingezeichnet sind AM und BM'))


def _skizze(art, a, b_):
    """Fünf Skizzen mit demselben Boden; nur die Lage des Dreiecks unterscheidet sie."""
    k = Koerperbild(26)
    b, l, h = 5.4, 4.4, 3.4
    e = quader_ecken(b, l, h)
    unten, ziel = ((l * x, b * y, 0) for x, y in (a, b_))
    oben = (unten[0], unten[1], h)
    if art == 'seite':
        k.polyeder({**{c: e[c] for c in 'ABCD'}, 'S': oben}, ['ABCD', 'ABS', 'BCS', 'CDS', 'DAS'])
    else:
        k.ecken.update({c: np.array(e[c]) for c in 'ABCD'})
        k.zug('ABCD', BLAU, zu=True, fuellung=0.09)
    k.zug([unten, ziel, oben], ORANGE, 0, zu=True, fuellung=0.12, linie=False)
    k.strecke((unten, oben), GRUEN, 2.2)
    k.strecke((unten, ziel), GRUEN)
    k.strecke((ziel, oben), ORANGE, 2.4)
    k.recht(unten, ziel, oben, 0.5)
    k.punkt(oben, farbe=ORANGE)
    text = {'nachbar': 'Rechteck, ein Punkt senkrecht über einer Ecke, verbunden mit der Nachbarecke', 'mitte': 'Rechteck, ein Punkt senkrecht über der Mitte, verbunden mit einer Ecke', 'ecke': 'Rechteck, ein Punkt senkrecht über einer Ecke, verbunden mit der Ecke gegenüber',
            'kante': 'Rechteck, ein Punkt senkrecht über der Mitte einer Kante, verbunden mit einer Ecke der Kante gegenüber',
            'seite': 'Pyramide mit der Verbindung von der Spitze zur Mitte einer Grundkante'}[art]
    return k.fertig(text, breite=212)


BILD_SKIZZEN = tafel([(f'Skizze {n}', _skizze(*d)) for n, d in SKIZZEN.items()], spalten=3, breit=140)


def loesung_randpyramide(weg=False):
    k = Koerperbild(30)
    k.polyeder({c: FIG['randpyr'][c] for c in 'ABCDS'}, ['ABCD', 'ABS', 'BCS', 'CDS', 'DAS'])
    k.ecken['M'] = np.array(FIG['randpyr']['M'], float)
    k.namen('ABCDS')
    k.mass('AB', '8 cm', seite=1)
    k.mass('BC', '6 cm' if weg else '3 cm im Bild', seite=1)
    k.strecke('MS', GRUEN, 1.8)
    if weg:
        k.strecke('MB', GRUEN)
        k.strecke('BS', ORANGE, 2.4)
        k.recht('M', 'B', 'S', 0.7)
        k.winkel('B', 'M', 'S', 'φ', 2)
    k.punkt('M', 'M')
    return k.fertig('Pyramide ABCDS im Schrägbild, S senkrecht über der Mitte M von AD' + (', mit dem Dreieck MBS' if weg else ''))


def _fehlerskizze(k_):
    k, d = Koerperbild(26), FEHLERDATEN[k_]
    if k_ in 'AB':
        k.polyeder(d['ecken'], QUADER, ton=False)
        for kante in d.get('ausgezogen', ()):
            k.strecke(kante)
        return k.fertig(f'Skizze {k_}: ein Quader', breite=206)
    k.polyeder({c: d['ecken'][c] for c in 'ABCDS'}, ['ABCD', 'ABS', 'BCS', 'CDS', 'DAS'])
    k.ecken.update({c: np.array(q, float) for c, q in d['ecken'].items()})
    if k_ == 'C':
        k.strecke('MS', GRUEN)
        k.strecke('MN', GRUEN)
        k.strecke('NS', ORANGE)
        k.recht('N', 'M', 'S', 0.6)
    else:
        k.verdeckt('AC', GRAU)
        k.verdeckt('BD', GRAU)
        k.strecke('TS', GRUEN)
        k.punkt('T')
    return k.fertig(f'Skizze {k_}: eine Pyramide mit eingezeichneter Höhe', breite=206)


BILD_FEHLER = tafel([(f'Skizze {k}', _fehlerskizze(k)) for k in 'ABCD'], spalten=2, breit=150)


def bild_kegelschnitt():
    r, m = 3.0, 34
    x = r * (2 - math.sqrt(2))
    b = Blatt(m)
    b.ecken.update(A=(-r, 0), B=(r, 0), S=(0, 2 * r), P=(x / math.sqrt(2), 0), Q=(x / math.sqrt(2), 2 * x), U=(-x / math.sqrt(2), 0), V=(-x / math.sqrt(2), 2 * x), M=(0, 0), O=(0, 2 * x))
    b.zug('ABS', BLAU, zu=True, fuellung=0.07)
    b.zug('UPQV', ORANGE, zu=True, fuellung=0.12)
    b.verdeckt('MS', GRAU)
    u = x / math.sqrt(2)
    b.strecke(((-u, -0.75), (u, -0.75)), ORANGE, 1.3)
    for z in (-u, u):
        b.strecke(((z, -0.62), (z, -0.88)), ORANGE, 1.3)
    b.mass(((-u, -0.75), (u, -0.75)), 'x√2', ORANGE, art='name', bei=(0.5,))
    b.mass('PQ', '2x', ORANGE, art='name')
    b.mass('MB', 'r', art='name', bei=(0.75,))
    b.namen('S')
    b.punkt('M')
    b.name('M', 'M', weg=(-1, -1))
    b.punkt('O')
    b.punkt('Q', 'Q', ORANGE)
    b.mass(((-r - 0.7, 0), (-r - 0.7, 2 * r)), '2r', GRAU, art='name')
    b.zug([(-r - 0.7, 0), (-r - 0.7, 2 * r)], GRAU, 1.2)
    b.verdeckt(((-r - 0.7, 2 * r), 'S'), GITTER)
    return b.fertig('Achsenschnitt: gleichschenkliges Dreieck mit der Grundseite 2r und der Höhe 2r, darin ein Rechteck mit der Breite Wurzel 2 mal x und der Höhe 2x')


def bild_schief():
    k = Koerperbild(22)
    boden = [(4, 1.7), (3.2, 4.5), (0.8, 4.9), (0, 2.6), (1.8, 0)]
    e, f = prisma_ecken(boden, 6)
    k.polyeder(e, f)
    e, f = prisma_ecken([(a, b + 8.5) for a, b in boden], 6, schub=(0, 3.4))
    k.polyeder({c.lower(): p for c, p in e.items()}, [q.lower() for q in f])
    for y0, y1 in ((4.9, 4.9), (13.4, 16.8)):                    # Höhe von der rechten Ecke der Deckfläche senkrecht auf den Boden, beim schiefen Prisma ausserhalb
        k.strecke(((0.8, y1, 0), (0.8, y1, 6)), GRUEN, 2.2)
        k.mass(((0.8, y1, 0), (0.8, y1, 6)), 'h', GRUEN, art='name', bei=(0.5,), seite=1)
        if y0 != y1:
            k.strecke(((0.8, y0, 0), (0.8, y1, 0)), GRUEN, 1.4, '5 4')
            k.recht((0.8, y1, 0), (0.8, y0, 0), (0.8, y1, 6))
    return k.fertig('Ein gerades und ein schiefes Prisma mit derselben Grundfläche und derselben Höhe auf derselben Ebene')


def bild_schief_dreieck():
    h = 10 * math.sin(math.radians(60))
    return flach('Rechtwinkliges Dreieck: Seitenkante 10 cm, Winkel 60 Grad gegen den Boden, gegenüber die Höhe h', dict(A=(0, 0), F=(5, 0), B=(5, h)), 'F', 17,
                 masse=[('AB', '10 cm'), ('FB', 'h', 'name')], winkel=[('A', '60°')])


BILD_BAU = Koerperbild(34, **Q30).wuerfelbau(BAU['B']).fertig('Würfel aus 27 kleinen Würfeln mit einem quadratischen Loch von vorn bis hinten durch die Mitte')


def bild_diagonalebene(voll=False):
    k = quaderbild('ebene', 12, winkel=30)
    k.zug('ACGE', GRUEN, 1.6, zu=True, fuellung=0.13)
    k.strecke('BG', ORANGE, 2.4)
    if voll:
        k.zug('BLG', ORANGE, 0, zu=True, fuellung=0.13, linie=False)
        k.strecke('BL', GRUEN, 2.4)
        k.strecke('LG', GRUEN, 2.4)
        k.recht('L', 'B', 'G', 1.4)
        k.winkel('G', 'L', 'B', 'φ', 4.5)
        k.punkt('L', 'L')
    else:
        k.mass('AB', '20 cm', seite=1)
        k.mass('BC', '15 cm', seite=1)
        k.mass('AE', '8 cm')
    return k.fertig('Quader ABCDEFGH mit der Ebene ACGE und der Strecke BG' + (' und dem Lot BL auf die Ebene' if voll else ', 20 cm breit, 15 cm tief, 8 cm hoch'))


def bild_prisma(voll=False):
    k = Koerperbild(24, 60, 0.45)
    e = FIG['prisma']
    k.polyeder({c: e[c] for c in 'ABCDEF'}, ['ABC', 'DEF', 'ABED', 'BCFE', 'CADF'])
    k.ecken['M'] = np.array(e['M'], float)
    k.namen('ABCDEF')
    if voll:
        k.zug('ABF', ORANGE, 2.2, zu=True, fuellung=0.13)
        k.strecke('MC', GRUEN)
        k.strecke('MF', GRUEN)
        k.recht('C', 'M', 'F', 0.7)
        k.winkel('M', 'C', 'F', 'φ', 1.8)
    else:
        k.mass('AB', '6 cm', seite=1)
        k.mass('AD', '9 cm')
    k.punkt('M')
    k.name('M', 'M', weg=(0, 1) if voll else (0, -1))
    return k.fertig('Gerades Prisma ABCDEF mit gleichseitiger Grundfläche; M ist die Mitte von AB' + (', eingezeichnet ist die Ebene ABF' if voll else ''))


def bild_wuerfelebenen(voll=False):
    k = quaderbild('wuerfel', 90, **Q30)
    k.zug('BDG', ORANGE, 1.8, zu=True, fuellung=0.15)
    k.zug('BDE', GRUEN, 1.8, zu=True, fuellung=0.15)
    if voll:
        k.ecken['M'] = (k.punkt_von('B') + k.punkt_von('D')) / 2
        k.strecke('MG', ORANGE, 2.4)
        k.strecke('ME', GRUEN, 2.4)
        k.verdeckt('AC', GRAU)
        k.verdeckt('EG', GRAU)
        k.winkel('M', 'G', 'E', 'δ', 0.55, SCHWARZ)
        k.punkt('M', 'M')
    return k.fertig('Würfel ABCDEFGH mit den Ebenen BDG und BDE' + (' und der Mitte M von BD' if voll else ''))


def bild_grenzfall():
    k = Koerperbild(26)
    e, f = pyramide_ecken([(5, 0), (5, 5), (0, 5), (0, 0)], (2.5, 2.5, 5))
    k.polyeder(e, f)
    k.ecken['M'] = np.array((2.5, 2.5, 0))
    k.strecke('MS', GRUEN)
    k.punkt('M')
    k.strecke('BS', ORANGE, 2.6)
    k.mass('MS', 'h', GRUEN, art='name')
    k.mass('CS', 's', ORANGE, art='name')
    k.strecke('CS', ORANGE, 2.6)
    k.mass('AB', 'a', art='name', seite=1)
    k.mass('BC', 'a', art='name', seite=1)
    return k.fertig('Gerade quadratische Pyramide mit Grundkante a, Höhe h und Seitenkante s')


def loesung_tetraederhoehe():
    a, r = 5.0, 5 / math.sqrt(3)
    ecken = [(r * math.sin(math.radians(w_)), r * math.cos(math.radians(w_))) for w_ in (28, 148, 268)]
    k = Koerperbild(34, 60, 0.45)
    e, f = pyramide_ecken(ecken, (0, 0, a * math.sqrt(2 / 3)))
    k.polyeder(e, f)
    k.ecken['M'] = np.zeros(3)
    k.strecke('MS', GRUEN, 1.8)
    k.strecke('MA', GRUEN)
    k.recht('M', 'A', 'S', 0.45)
    k.strecke('AS', ORANGE, 2.4)
    k.namen('ABCS')
    k.punkt('M', 'M')
    k.mass('AS', 'a', ORANGE, art='name')
    k.mass('MS', 'h', GRUEN, art='name')
    return k.fertig('Tetraeder ABCS mit der Höhe MS und dem rechtwinkligen Dreieck AMS')


def bild_faden():
    k = Koerperbild(9, winkel=90, kurz=0.35)
    k.drehkoerper((0, 0, 0), 5, 5, 24)
    schraube = [(5 * math.cos(a), 5 * math.sin(a), 24 * a / (2 * math.pi)) for a in np.linspace(0, 2 * math.pi, 121)]
    sichtbar = lambda p: p[0] > -1e-9
    vorn1, hinten, vorn2 = [p for p in schraube[:61] if sichtbar(p)], [p for p in schraube if p[0] < 1e-9], [p for p in schraube[60:] if sichtbar(p)]
    k.zug(hinten, ORANGE, 1.6, '4 4')
    k.zug(vorn1, ORANGE, 2.6)
    k.zug(vorn2, ORANGE, 2.6)
    k.punkt(schraube[0], 'P', ORANGE)
    k.punkt(schraube[-1], 'Q', ORANGE, d=(16, 18))
    k.mass(((0, 5, 0), (0, 5, 24)), '24 cm')
    k.strecke(((0, -5, 26.6), (0, 5, 26.6)), GRAU, 1.3)
    for y in (-5, 5):
        k.strecke(((0, y, 26.1), (0, y, 27.1)), GRAU, 1.3)
    k.text((0, 0, 28), '10 cm')
    return k.fertig('Zylinder, 10 cm dick und 24 cm hoch; ein Faden läuft vom Punkt P am unteren Rand einmal rundherum zum Punkt Q genau darüber am oberen Rand')


def loesung_faden():
    u = 10 * math.pi
    b = Blatt(7)
    b.zug([(0, 0), (u, 0), (u, 24), (0, 24)], BLAU, zu=True, fuellung=0.07)
    b.zug([(0, 0), (u, 24)], ORANGE, 2.4)
    b.mass(((0, 0), (u, 0)), '31.42 cm')
    b.mass(((u, 0), (u, 24)), '24 cm')
    b.punkt((0, 0), 'P', ORANGE)
    b.punkt((u, 24), 'Q', ORANGE)
    return b.fertig('Abgewickelter Mantel: Rechteck mit der Breite 31.42 cm und der Höhe 24 cm, der Faden ist die Diagonale')


def bild_seilbahn():
    return flach('Rechtwinkliges Dreieck: waagrecht 2100 m, senkrecht 860 m, das Seil ist die Hypotenuse', dict(T=(0, 0), F=(8.4, 0), B=(8.4, 3.44)), 'F', 25,
                 masse=[('TF', '2100 m'), ('FB', '860 m'), ('TB', 's', 'name')], winkel=[('T', 'φ')])


def bild_truhe():
    k = Koerperbild(6)
    k.polyeder(quader_ecken(36, 20, 15), QUADER)
    k.mass('AB', '36 cm', seite=1)
    k.mass('BC', '20 cm', seite=1)
    k.mass('AE', '15 cm')
    k.punkt('A', 'A', ORANGE)
    k.punkt('G', 'G', ORANGE)
    k.namen('BEF')
    return k.fertig('Truhe als Quader, 36 cm breit, 20 cm tief, 15 cm hoch; A liegt vorn links unten, G hinten rechts oben')


def _aufgeklappt(erstes, zweites, masse, ziel, alt, massstab):
    """Zwei Flächen in einer Ebene (x, y, breit, hoch) und der Weg von A nach ziel als Strecke."""
    b = Blatt(massstab)
    b.zug(rechteck(*erstes), BLAU, zu=True, fuellung=0.09)
    b.zug(rechteck(*zweites), BLAU, zu=True, fuellung=0.03)
    b.strecke(((0, 0), ziel), ORANGE, 2.4)
    for paar, text in masse:
        b.mass(paar, text)
    b.name((0, 0), 'A')
    b.name(ziel, 'G')
    return b.fertig(alt)


def loesung_truhe():
    return (_aufgeklappt((0, 0, 36, 15), (36, 0, 20, 15), [(((0, 0), (36, 0)), '36 cm'), (((36, 0), (56, 0)), '20 cm'), (((0, 0), (0, 15)), '15 cm')], (56, 15),
                         'Front und rechte Seite nebeneinander aufgeklappt, der Weg ist die Diagonale', 5),
            _aufgeklappt((0, 0, 36, 15), (0, 15, 36, 20), [(((0, 0), (36, 0)), '36 cm'), (((0, 0), (0, 15)), '15 cm'), (((0, 15), (0, 35)), '20 cm')], (36, 35),
                         'Front und Deckel aufgeklappt, der Weg ist die Diagonale', 5))


def loesung_wuerfelweg():
    return _aufgeklappt((0, 0, 12, 12), (12, 0, 12, 12), [(((0, 0), (12, 0)), '12 cm'), (((12, 0), (24, 0)), '12 cm'), (((0, 0), (0, 12)), '12 cm')], (24, 12),
                        'Zwei Würfelflächen nebeneinander aufgeklappt, der Weg ist die Diagonale', 9)


def bild_pavillon(voll=False):
    k = Koerperbild(46, 60, 0.45)
    e = FIG['pavillon']
    k.polyeder({c: e[c] for c in 'ABCDEFS'}, ['ABCDEF', 'ABS', 'BCS', 'CDS', 'DES', 'EFS', 'FAS'])
    k.ecken['M'] = np.zeros(3)
    k.strecke('MS', GRUEN, 1.8)
    if voll:
        k.ecken['N'] = np.array(e['N'], float)
        k.strecke('MN', GRUEN)
        k.strecke('NS', ORANGE, 2.4)
        k.recht('M', 'N', 'S', 0.28)
        k.winkel('N', 'M', 'S', 'φ', 0.65)
        k.punkt('N', 'N')
        k.namen('ABS')
        k.punkt('M', 'M')
    else:
        k.punkt('M')
        k.mass('MS', '1.8 m', GRUEN, bei=(0.05, 0.08))
        k.mass('BC', '2.5 m')
    return k.fertig('Dach als Pyramide über einem regelmässigen Sechseck' + (' mit der Mitte N einer Traufe' if voll else ', Seite 2.5 m, Höhe 1.8 m'))


def bild_rahmen(voll=False):
    k = quaderbild('rahmen', 1.3)
    if voll:
        k.zug('ASC', ORANGE, 0, zu=True, fuellung=0.15, linie=False)
        k.strecke('AC', GRUEN, 2)
        k.winkel('S', 'A', 'C', 'φ', 26)
    for c in 'ACFH':
        k.strecke('S' + c, ORANGE, 2.2)
    k.punkt('S', 'S', r=4)
    if not voll:
        k.mass('AB', '160 cm', seite=1)
        k.mass('BC', '110 cm', seite=1)
        k.mass('AE', '80 cm')
    return k.fertig('Quaderförmiger Rahmen ABCDEFGH mit dem Sensor S in der Mitte und vier Drähten zu den Ecken A, C, F und H' + (', dazu die Strecke AC' if voll else ', 160 cm breit, 110 cm tief, 80 cm hoch'))


# ── Auswahllisten ─────────────────────────────────────────────────────────────────────────────────
KOERPER = ['Tetraeder', 'gerades dreiseitiges Prisma', 'Kegel', 'quadratische Pyramide', 'Zylinder']
FIGUREN = ['gleichseitiges Dreieck', 'Quadrat', 'Rechteck, kein Quadrat', 'Raute, kein Quadrat', 'gleichschenkliges Trapez', 'regelmässiges Sechseck']
DREIECKE = [f'\\({d}\\)' for d in ('ABG', 'ACG', 'ADG', 'AFG', 'BGH')]
FEHLER_LISTE = ['Verdeckte Kanten sind ausgezogen.', 'Parallele Kanten sind nicht parallel gezeichnet.', 'Der rechte Winkel ist an der falschen Ecke markiert.',
                'Die Höhe endet nicht in der Mitte der Grundfläche.', 'Die Front ist nicht rechtwinklig.']

AUFGABEN = [
 # ══ Kern ══════════════════════════════════════════════════════════════════════════════════════════
 dict(id='k1', kompetenz=K, stufe='kern', titel='Im Bild und am Körper', rechner=False, lernen='p1', terme=False,
  auftrag=r'Der Quader \(ABCDEFGH\) ist 7.5 cm breit, 5 cm tief und 4 cm hoch. Das Schrägbild zeigt ihn mit dem Verzerrungswinkel \(\alpha = 45^\circ\) und dem '
          r'Faktor \(q = \frac{1}{2}\). Teilaufgabe c gehört zu einem anderen Bild.',
  bild=bild_im_bild(), werte=dict(alpha='pi/4', q='0.5'), teile=[
   t(r'Wie lang ist die Diagonale \(AF\) im Bild?', r'\(8.5\,\text{cm}\)',
     r'<p>\(AF\) liegt in der Front. Die Front ist parallel zur Bildebene und erscheint in wahrer Grösse. Auch \(AF\) ist im Bild so lang wie am Quader.</p>'
     r'\[\overline{AF} = \sqrt{7.5^2 + 4^2} = \sqrt{72.25} = 8.5\]', "abst('zeichnen', 'AF')", w('zeichnen', 'AF')),
   t(r'Wie gross ist der Winkel \(ABC\) im Bild, wie gross am Quader?', r'\(135^\circ\) im Bild, \(90^\circ\) am Quader',
     r'<p>Im Bild läuft \(BC\) unter \(45^\circ\) von der waagrechten Richtung weg nach hinten. \(AB\) zeigt von \(B\) aus nach links.</p>\[180^\circ - 45^\circ = 135^\circ\]'
     r'<p>Am Quader ist jede Ecke rechtwinklig, der Winkel misst \(90^\circ\). Nur in Flächen parallel zur Front stimmen die Winkel im Schrägbild.</p>', "(180 - 45, winkel_bei('zeichnen', 'ABC'))"),
   t(r'In einem Schrägbild mit \(\alpha = 30^\circ\) und \(q = \frac{1}{3}\) misst eine Tiefenkante 1.6 cm. Wie lang ist sie am Körper?', r'\(4.8\,\text{cm}\)',
     r'<p>Die wahre Länge \(l\) wurde mit \(q\) multipliziert. Rückwärts teilst du durch \(q\).</p>\[l \cdot \frac{1}{3} = 1.6\]\[l = 1.6 \cdot 3 = 4.8\]', '1.6 * 3', dict(alpha='pi/6', q='1/3', l='4.8')),
  ]),
 dict(id='k2', kompetenz=K, stufe='kern', titel='Drei Körper zeichnen', rechner=False, lernen='p1', karo=75, lang=True, terme=False,
  auftrag=r'Zeichne das Schrägbild mit \(\alpha = 45^\circ\) und \(q = \frac{1}{2}\). Zeichne verdeckte Kanten gestrichelt und beschrifte die Ecken.', werte=dict(alpha='pi/4', q='0.5'), teile=[
   t(r'Quader \(ABCDEFGH\), 5 cm breit (\(AB\)), 3 cm tief (\(BC\)) und 2.5 cm hoch (\(AE\))', r'Tiefenkanten im Bild: \(1.5\,\text{cm}\)' + _zeichne('quader'),
     r'<ol><li>Zeichne die Front \(ABFE\) in wahrer Grösse, 5 cm auf 2.5 cm.</li><li>Zeichne von allen vier Ecken der Front die Tiefenkanten nach hinten: unter \(45^\circ\), also entlang der Diagonalen '
     r'der Häuschen. Verkürzte Länge: \(3 \cdot \frac{1}{2} = 1.5\) cm.</li><li>Verbinde ihre Enden zur Rückseite \(DCGH\).</li><li>Die Ecke \(D\) ist verdeckt. Strichle die drei Kanten, '
     r'die in \(D\) zusammenlaufen.</li></ol>', '3 * 0.5', platz=0),
   t(r'gerade quadratische Pyramide \(ABCDS\) mit der Grundkante 4 cm und der Höhe 5 cm', r'Tiefenkanten im Bild: \(2\,\text{cm}\), Höhe im Bild: \(5\,\text{cm}\)' + _zeichne('pyramide'),
     r'<ol><li>Zeichne zuerst den Boden: \(AB\) 4 cm lang, \(BC\) und \(AD\) unter \(45^\circ\) mit \(4 \cdot \frac{1}{2} = 2\) cm.</li><li>Zeichne die Diagonalen des Bodens. Ihr Schnittpunkt '
     r'ist die Mitte \(M\), auch im Bild.</li><li>Die Höhe steht senkrecht und ist parallel zur Bildebene. Zeichne sie von \(M\) aus unverkürzt 5 cm nach oben.</li><li>Verbinde \(S\) mit den vier Ecken. '
     r'Verdeckt sind die drei Kanten, die in \(D\) zusammenlaufen.</li></ol><p>Häufiger Fehler: die Spitze über die Mitte der vorderen Kante \(AB\) setzen.</p>', '(4 * 0.5, 5)', platz=0),
   t(r'stehender Zylinder mit dem Radius 1.5 cm und der Höhe 4 cm. Zeichne ihn genau von vorn: Die Tiefe läuft im Bild senkrecht nach oben (\(\alpha = 90^\circ\)), \(q\) bleibt \(\frac{1}{2}\).',
     r'Ellipsen, \(3\,\text{cm}\) breit und \(1.5\,\text{cm}\) hoch' + _zeichne('zylinder'),
     r'<ol><li>Grund- und Deckkreis erscheinen als Ellipsen. In der Breite bleibt der Durchmesser \(2 \cdot 1.5 = 3\) cm, in der Tiefe wird er halbiert: \(3 \cdot \frac{1}{2} = 1.5\) cm.</li>'
     r'<li>Zeichne die Mitte der Deckfläche 4 cm senkrecht über der Mitte der Grundfläche. Beide Ellipsen sind gleich gross.</li><li>Verbinde sie links und rechts mit zwei senkrechten Mantellinien.</li>'
     r'<li>Die hintere Hälfte der unteren Ellipse ist verdeckt und wird gestrichelt.</li></ol>', '(2 * 1.5, 2 * 1.5 * 0.5)', dict(alpha='pi/2', q='0.5'), platz=0),
  ]),
 dict(id='k3', kompetenz=K, stufe='kern', titel='Was das Bild vom Würfel verrät', rechner=False, lernen='p2', terme=False,
  auftrag=r'Das Schrägbild zeigt einen Würfel mit den Strecken \(AG\), \(BG\) und \(CF\). Richtig oder falsch? Begründe am Würfel, nicht am Bild.', bild=bild_wuerfel(),
  werte=w('wuerfel', 'BG', 'CF', a='2'), teile=[
   t(r'Das Dreieck \(ABG\) ist am Würfel rechtwinklig, mit dem rechten Winkel bei \(B\).', 'Richtig',
     r'<p>\(AB\) steht senkrecht auf der rechten Seitenfläche \(BCGF\). Eine Gerade, die senkrecht auf einer Ebene steht, ist senkrecht zu jeder Geraden dieser Ebene. \(BG\) liegt in der Seitenfläche, also ist der '
     r'Winkel bei \(B\) ein rechter. Im Bild sieht man das nicht.</p>', "abs(winkel_bei('wuerfel', 'ABG') - 90) < 1e-9"),
   t(r'\(CF\) ist am Würfel kürzer als \(BG\), denn im Bild ist die Strecke \(CF\) deutlich kürzer.', 'Falsch',
     r'<p>\(BG\) und \(CF\) sind die beiden Diagonalen der rechten Seitenfläche \(BCGF\). Diese Fläche ist ein Quadrat mit der Kante \(a\), seine Diagonalen sind gleich lang.</p>\[\overline{BG} = \overline{CF} = a\sqrt{2}\]'
     r'<p>Das Bild verzerrt die Seitenfläche zu einem Parallelogramm, darum erscheint eine Diagonale kürzer. Längen darf man im Bild nur vergleichen, wenn beide Strecken parallel zur Front sind oder dieselbe Richtung haben.</p>', "abst('wuerfel', 'CF') < abst('wuerfel', 'BG') - 1e-9"),
  ]),
 dict(id='k4', kompetenz=K, stufe='kern', titel='Geht das Netz auf?', rechner=False, lernen='p3', terme=False,
  auftrag='Aus A bis D soll ein Würfel entstehen, aus E ein gerades dreiseitiges Prisma. Entscheide zuerst im Kopf. Richtig oder falsch?', bild=BILD_ANORDNUNG, teile=[
   t('Anordnung A ist ein Würfelnetz.', 'Richtig',
     '<p>Lass Quadrat 1 liegen. Die Quadrate 1 bis 4 bilden einen Ring: Boden, rechts, Decke, links. Quadrat 5 klappt nach hinten, Quadrat 6 auf der anderen Seite des Rings nach vorn. Jede Seite kommt genau einmal vor.</p>', "faltbar('A')"),
   t('Anordnung B ist ein Würfelnetz.', 'Falsch',
     '<p>Die Quadrate 1 bis 4 bilden den Ring aus Boden, rechter Seite, Decke und linker Seite. Quadrat 5 klappt von der linken Seite nach hinten. Quadrat 6 hängt an Quadrat 5 und landet auf der rechten Seite, dort liegt schon Quadrat 2. '
     'Vorn bleibt der Würfel offen.</p>', "faltbar('B')"),
   t('Anordnung C ist ein Würfelnetz.', 'Richtig',
     '<p>Lass Quadrat 1 liegen. Quadrat 2 wird zur rechten Seite, Quadrat 3 klappt nach vorn, Quadrat 4 wird zur Decke, Quadrat 5 zur Rückseite und Quadrat 6 zur linken Seite. Jede Seite kommt genau einmal vor.</p>',
     "faltbar('C')"),
   t('Anordnung D ist ein Würfelnetz.', 'Falsch',
     '<p>Die Quadrate 3, 4, 5 und 6 bilden einen Viererblock. In der Mitte des Blocks stossen vier Quadrate zusammen, an einer Würfelecke haben aber nur drei Platz. Selbst wenn man eine Kante im Block aufschneidet, fallen beim Falten zwei Quadrate aufeinander.</p>',
     "faltbar('D')"),
   t('Aus der Anordnung E entsteht das Prisma.', 'Falsch',
     '<p>Die drei Rechtecke bilden den Mantel. Die Dreiecke 4 und 5 hängen aber beide am oberen Rand. Sie fallen aufeinander, der untere Rand bleibt offen. Ein Dreieck gehört an den oberen Rand, das andere an den unteren.</p>',
     "koerper('E') == 'gerades dreiseitiges Prisma'"),
  ]),
 dict(id='k5', kompetenz=K, stufe='kern', titel='Zusammengefaltet', rechner=False, lernen='p3', terme=False,
  auftrag='Welcher Körper entsteht aus dem Netz? Zwei Körper bleiben übrig.', bild=BILD_NETZE, auswahl=KOERPER, teile=[
   t('Netz A', KOERPER[1], '<p>Die drei Rechtecke bilden den Mantel, die beiden gleichen Dreiecke Grund- und Deckfläche. Zwei gleiche, parallele Vielecke und dazwischen Rechtecke: Das ist ein gerades Prisma, hier mit drei Seiten.</p>', "koerper('A')"),
   t('Netz B', KOERPER[2], '<p>Der Kreis ist die Grundfläche. Der Kreissektor wird zum Mantel gerollt, sein Mittelpunkt wird zur Spitze. Das ist ein Kegel. Beim Zylinder wäre der abgewickelte Mantel ein Rechteck, und es gäbe zwei Kreise.</p>', "koerper('B')"),
   t('Netz C', KOERPER[3], '<p>Vier gleiche Dreiecke treffen sich in einem Punkt, der zur Spitze wird. Ihre freien Grundseiten legen sich um das Quadrat. Das ist eine quadratische Pyramide. Das Tetraeder hätte nur Dreiecke, kein Quadrat.</p>', "koerper('C')"),
  ]),
 dict(id='k6', kompetenz=K, stufe='kern', titel='Zwei Netze zeichnen', rechner=True, lernen='p3', karo=90, lang=True, terme=False,
  auftrag='Zeichne das Netz in wahrer Grösse. Berechne zuerst die fehlenden Längen auf zwei Dezimalen.', teile=[
   t('Tetraeder mit der Kante 3 cm. Gesucht ist die Höhe \\(h\\) der Dreiecke.', r'\(h \approx 2.60\,\text{cm}\)' + loesung_tetraeder(),
     r'<p>Alle vier Flächen sind gleichseitige Dreiecke mit der Seite 3 cm. Die Höhe halbiert die Grundseite.</p>\[h = \sqrt{3^2 - 1.5^2} = \sqrt{6.75} \approx 2.60\]'
     r'<p>Zeichne ein Dreieck und setze an jede Seite ein gleiches Dreieck. So entsteht ein grosses gleichseitiges Dreieck mit der Seite 6 cm. Auch ein Streifen aus vier Dreiecken ist ein richtiges Netz. '
     r'Mit dem Zirkel geht es ohne Rechnung.</p>', 'sqrt(3**2 - (3 / 2)**2)', platz=8),
   t(r'gerade Pyramide mit der Höhe 2 cm über einem Rechteck, 4 cm auf 3 cm. Gesucht sind die beiden Seitenhöhen, das sind die Höhen der Seitendreiecke: \(h_1\) an den langen Seiten, \(h_2\) an den kurzen.',
     r'\(h_1 = 2.5\,\text{cm}\), \(h_2 \approx 2.83\,\text{cm}\)' + loesung_pyramidennetz(),
     r'<p>Die Pyramidenhöhe steht in der Mitte der Grundfläche. Von dort sind es 1.5 cm bis zur Mitte einer langen Seite und 2 cm bis zur Mitte einer kurzen Seite. Mit der Höhe 2 cm entsteht je ein rechtwinkliges '
     r'Dreieck, seine Hypotenuse ist die gesuchte Seitenhöhe.</p>\[h_1 = \sqrt{1.5^2 + 2^2} = \sqrt{6.25} = 2.5\]\[h_2 = \sqrt{2^2 + 2^2} = \sqrt{8} \approx 2.83\]'
     r'<p>Häufiger Fehler: die Dreiecke 2 cm hoch zeichnen. Beide Seitenhöhen sind länger als die Pyramidenhöhe. Kontrolle: Alle acht Seitenkanten im Netz sind gleich lang.</p>',
     '(sqrt((3/2)**2 + 2**2), sqrt((4/2)**2 + 2**2))', dict(h_1='2.5', h_2='sqrt(8)'), platz=8),
  ]),
 dict(id='k7', kompetenz=K, stufe='kern', titel='Vom Netz zurück zum Körper', rechner=True, lernen='p3', terme=False,
  auftrag='Das Netz gehört zu einer geraden quadratischen Pyramide mit der Grundkante 6 cm. Die Seitenhöhe, also die Höhe der Seitendreiecke, misst 5 cm.', bild=bild_pyramidennetz(), werte=dict(s='sqrt(34)', h='4'), teile=[
   t(r'Wie gross ist die Höhe \(h\) der Pyramide, wie lang sind ihre Seitenkanten \(s\)? Runde \(s\) auf zwei Dezimalen.', r'\(h = 4\,\text{cm}\), \(s \approx 5.83\,\text{cm}\)',
     r'<p>Nach dem Falten bilden die Pyramidenhöhe \(h\), die halbe Grundkante und die Seitenhöhe ein rechtwinkliges Dreieck. Die Seitenhöhe 5 cm ist die Hypotenuse.</p>\[h = \sqrt{5^2 - 3^2} = \sqrt{16} = 4\]'
     r'<p>Die Seitenkante liegt im Netz als Rand eines Dreiecks. Dort ist sie die Hypotenuse über der Seitenhöhe und der halben Grundkante.</p>\[s = \sqrt{5^2 + 3^2} = \sqrt{34} \approx 5.83\]'
     r'<p>Plausibel: Höhe, Seitenhöhe, Seitenkante werden in dieser Reihenfolge länger.</p>', "(abst('netzpyr', 'MS'), abst('netzpyr', 'BS'))"),
   t(r'Mia zeichnet ein Netz mit derselben Grundkante, aber mit der Seitenhöhe 2.8 cm. Was geschieht beim Falten?', r'Es entsteht keine Pyramide, denn \(2.8 \lt 3\).',
     r'<p>Von der Mitte der Grundfläche bis zur Mitte einer Grundkante sind es \(6 : 2 = 3\) cm. Die Dreiecke sind nur 2.8 cm hoch und erreichen die Mitte nicht einmal, wenn man sie ganz flach nach innen klappt. '
     r'Ihre Spitzen treffen sich nie.</p><p>Die Seitenhöhe muss länger sein als die halbe Grundkante.</p>', '(2.8 < 6 / 2,)'),
  ]),
 dict(id='k8', kompetenz=K, stufe='kern', titel='Zwei Geraden am Quader', rechner=False, lernen='p4', terme=False,
  auftrag=r'\(M\) ist die Mitte der Kante \(BF\), \(N\) die Mitte der Kante \(DH\). Wie liegen die beiden Geraden zueinander? Geraden sind unbegrenzt, sie laufen über die Ecken hinaus.', bild=bild_lage(),
  auswahl=['schneidend', 'parallel', 'windschief'], teile=[
   t(r'\(BC\) und \(DH\)', 'windschief', r'<p>\(BC\) läuft waagrecht nach hinten, \(DH\) senkrecht nach oben: Die Richtungen sind verschieden. \(BC\) liegt in der rechten Seitenfläche, \(DH\) in der Ebene der linken. '
     r'Diese Ebenen sind parallel, es gibt keinen gemeinsamen Punkt.</p>', "lage('lage', 'BC', 'DH')"),
   t(r'\(AM\) und \(EF\)', 'schneidend', r'<p>Beide Geraden liegen in der Ebene der Front und sind nicht parallel. Zwei solche Geraden schneiden sich immer. Der Schnittpunkt \(S\) liegt ausserhalb des Quaders.</p>' + loesung_lage(),
     "lage('lage', 'AM', 'EF')"),
   t(r'\(AM\) und \(NG\)', 'parallel', r'<p>Von \(A\) nach \(M\) geht es um die ganze Breite nach rechts und um die halbe Höhe nach oben. Von \(N\) nach \(G\) ist es genauso. Gleiche Richtung, kein gemeinsamer Punkt: parallel.</p>',
     "lage('lage', 'AM', 'NG')"),
   t(r'\(AG\) und \(MN\)', 'schneidend', r'<p>Beide gehen durch die Mitte des Quaders. \(AG\) ist eine Raumdiagonale. \(M\) und \(N\) liegen auf halber Höhe an gegenüberliegenden Kanten, die Mitte von \(MN\) ist darum auch die Mitte des Quaders.</p>',
     "lage('lage', 'AG', 'MN')"),
  ]),
 dict(id='k9', kompetenz=K, stufe='kern', titel='Geraden und Ebenen am Quader', rechner=False, lernen='p5', terme=False,
  auftrag='Bestimme die Lage. Gib bei einem Durchstosspunkt den Punkt an und beschreibe bei einer Schnittgeraden, wo sie verläuft.', bild=bild_ebenen(), teile=[
   t(r'Gerade \(CF\) und Ebene \(ADE\)', r'parallel', r'<p>\(CF\) liegt in der rechten Seitenfläche. Die Ebene \(ADE\) ist die linke Seitenfläche. Diese beiden Ebenen sind parallel, darum ist auch jede Gerade der einen parallel zur anderen.</p>',
     "lage_ge('lage', 'CF', 'ADE')"),
   t(r'Gerade \(DF\) und Ebene \(BDH\)', 'Die Gerade liegt in der Ebene.', r'<p>\(BF\) und \(DH\) sind parallel, darum enthält die Ebene \(BDH\) auch den Punkt \(F\). Mit \(D\) und \(F\) liegt die ganze Gerade in der Ebene.</p>',
     "'Die Gerade liegt in der Ebene.' if lage_ge('lage', 'DF', 'BDH') == 'in' else 'nein'"),
   t(r'Gerade \(CE\) und Ebene \(BDH\)', 'Durchstosspunkt in der Mitte des Quaders',
     r'<p>\(CE\) ist eine Raumdiagonale und geht durch die Mitte des Quaders. Die Ebene \(BDH\) enthält die Raumdiagonale \(BH\) und damit auch die Mitte. \(C\) liegt nicht in der Ebene, also ist die Mitte der Durchstosspunkt.</p>',
     "'Durchstosspunkt in der Mitte des Quaders' if lage_ge('lage', 'CE', 'BDH') == 'Mitte' else 'nein'"),
   t(r'Ebene \(ACH\) und Ebene \(BEG\)', 'parallel', r'<p>\(AC\) ist parallel zu \(EG\), und \(AH\) ist parallel zu \(BG\). Zwei Richtungen der einen Ebene kommen auch in der anderen vor, darum sind die Ebenen parallel oder identisch. '
     r'\(B\) liegt nicht in der Ebene \(ACH\), also sind sie parallel.</p>', "lage_ee('lage', 'ACH', 'BEG')"),
   t(r'Ebene \(ABG\) und Ebene \(ABH\)', 'identisch', r'<p>\(GH\) ist parallel zu \(AB\). Darum liegt \(H\) in der Ebene \(ABG\). Beide Namen bezeichnen dieselbe Ebene, sie enthält \(A\), \(B\), \(G\) und \(H\).</p>', "lage_ee('lage', 'ABG', 'ABH')"),
   t(r'Ebene \(ACG\) und Ebene \(BDH\)', r'Schnittgerade durch die Mitten von Boden und Deckfläche, parallel zu \(AE\)',
     r'<p>\(ACG\) ist die Diagonalebene mit den Ecken \(A\), \(C\), \(G\), \(E\). \(BDH\) enthält auch \(F\). Im Boden schneiden sich \(AC\) und \(BD\) in der Mitte \(P\), in der Deckfläche schneiden sich \(EG\) und \(FH\) in der Mitte '
     r'\(Q\). Beide Punkte liegen in beiden Ebenen. Die Schnittgerade ist \(PQ\), sie ist parallel zu den senkrechten Kanten.</p>' + loesung_ebenen(),
     "'Schnittgerade durch die Mitten von Boden und Deckfläche, parallel zu \\\\(AE\\\\)' if schnitt_ee('lage', 'ACG', 'BDH') == ('AE', True) else 'nein'"),
  ]),
 dict(id='k10', kompetenz=K, stufe='kern', titel='Ebene Schnitte durch den Würfel', rechner=False, lernen='p5', terme=False,
  auftrag='Eine Ebene geht durch die drei markierten Punkte und schneidet den Würfel. Alle Punkte sind Ecken oder Kantenmitten. Welche Form hat die Schnittfigur? Zwei Formen bleiben übrig.', bild=BILD_SCHNITT, auswahl=FIGUREN, teile=[
   t(f'Würfel {k}', FIGUREN[i], weg_ + _schnittbild(k, True), f"schnittfigur('{k}')") for k, i, weg_ in (
    ('A', 2, r'<p>Der Punkt rechts oben hinten gehört auch zur Ebene: Zur Kante links unten gibt es rechts oben eine parallele Kante. Zwei Seiten der Figur sind Würfelkanten mit der Länge \(a\), die beiden anderen Flächendiagonalen mit der '
             r'Länge \(a\sqrt{2}\). Die Kanten stehen senkrecht auf Front und Rückseite, also sind alle Winkel \(90^\circ\).</p>'),
    ('B', 3, r'<p>Die Ebene schneidet parallele Würfelflächen in parallelen Strecken. Der vierte Eckpunkt ist darum die Mitte der linken hinteren Kante. Alle vier Seiten führen von einer Ecke zu einer Kantenmitte und sind gleich lang. '
             r'Die Diagonalen sind verschieden lang: Eine ist die Raumdiagonale \(a\sqrt{3}\), die andere so lang wie eine Flächendiagonale \(a\sqrt{2}\). Es ist eine Raute, aber kein Quadrat.</p>'),
    ('C', 4, r'<p>Im Boden verbindet die Schnittlinie zwei Kantenmitten. Sie ist parallel zur Diagonalen und halb so lang: \(\frac{a\sqrt{2}}{2}\). In der Deckfläche läuft die Schnittlinie parallel dazu durch die markierte Ecke, das ist die ganze '
             r'Diagonale \(a\sqrt{2}\). Zwei parallele, verschieden lange Seiten und zwei gleich lange Schenkel ergeben ein gleichschenkliges Trapez.</p>'),
    ('D', 5, r'<p>In parallelen Flächen verlaufen die Schnittlinien parallel. Ergänze so von Fläche zu Fläche: Die Ebene geht durch sechs Kantenmitten. Jede Seite verbindet die Mitten zweier benachbarter Kanten und ist \(\frac{a\sqrt{2}}{2}\) lang. '
             r'Es entsteht ein regelmässiges Sechseck.</p>'))
  ]),
 dict(id='k11', kompetenz=K, stufe='kern', titel='Das richtige Dreieck wählen', rechner=False, lernen='p8', terme=False,
  auftrag='In welchem rechtwinkligen Dreieck liegt der gesuchte Winkel? Zwei Dreiecke bleiben übrig.', bild=bild_stuetz(massstab=32), auswahl=DREIECKE, teile=[
   t(f'Winkel zwischen {g_} und {e_}', f'\\({d_}\\)', weg_ + (nebeneinander(bild_stuetz(gerade_, d_, r_), wahr('dreiecke', 'A', 'F', 'G')) if d_ == 'AFG' else bild_stuetz(gerade_, d_, r_)), f"'\\\\(' + dreieck('dreiecke', '{gerade_}', '{ebene_}') + '\\\\)'") for g_, e_, d_, gerade_, ebene_, r_, weg_ in (
    (r'\(AG\)', r'dem Boden \(ABCD\)', 'ACG', 'AG', 'ABC', 'C', r'<p>\(A\) liegt im Boden. Fälle von \(G\) das Lot auf den Boden, es trifft ihn in \(C\). Die Projektion von \(AG\) ist \(AC\). Der Winkel liegt bei \(A\), der rechte Winkel bei \(C\).</p>'),
    (r'\(AG\)', r'der Front \(ABFE\)', 'AFG', 'AG', 'ABF', 'F', r'<p>Dieselbe Strecke, aber eine andere Ebene. Das Lot von \(G\) auf die Front ist die Tiefenkante \(GF\). Die Projektion von \(AG\) ist \(AF\). Der Winkel liegt bei \(A\), der rechte Winkel bei \(F\). Im Schrägbild ist das Dreieck fast ein Strich, daneben steht es in wahrer Form.</p>'),
    (r'\(BH\)', r'der rechten Seitenfläche \(BCGF\)', 'BGH', 'BH', 'BCG', 'G', r'<p>\(B\) liegt in der Seitenfläche. Das Lot von \(H\) auf diese Fläche ist die Kante \(HG\). Die Projektion von \(BH\) ist \(BG\). Der Winkel liegt bei \(B\), der rechte Winkel bei \(G\).</p>'))
  ]),
 dict(id='k12', kompetenz=K, stufe='kern', titel='Wie steil ist die Diagonale?', rechner=True, lernen='p6', terme=False,
  auftrag=r'Der Quader ist 12 cm breit, 9 cm tief und 8 cm hoch. Schätze in b und c zuerst an der Skizze: Ist der Winkel grösser oder kleiner als \(45^\circ\)? Runde Winkel auf zwei Dezimalen.', bild=bild_diagonale(), teile=[
   t(r'Berechne \(\overline{AC}\) und \(\overline{AG}\).', r'\(\overline{AC} = 15\,\text{cm}\), \(\overline{AG} = 17\,\text{cm}\)',
     r'<p>\(AC\) ist die Diagonale des Bodens. Das Dreieck \(ACG\) hat bei \(C\) einen rechten Winkel, denn \(CG\) steht senkrecht auf dem Boden.</p>\[\overline{AC} = \sqrt{12^2 + 9^2} = \sqrt{225} = 15\]\[\overline{AG} = \sqrt{15^2 + 8^2} = \sqrt{289} = 17\]'
     r'<p>Plausibel: länger als 15 cm, kürzer als \(15 + 8 = 23\) cm.</p>', "(abst('diagonale', 'AC'), abst('diagonale', 'AG'))", w('diagonale', 'AC', 'AG')),
   t(r'Welchen Winkel \(\varphi\) schliesst \(AG\) mit dem Boden ein?', r'\(\varphi \approx 28.07^\circ\)',
     r'<p>\(AC\) ist die Projektion von \(AG\) auf den Boden. Der Winkel liegt im Dreieck \(ACG\) bei \(A\).</p>' + nebeneinander(bild_diagonale(True), wahr('diagonale', 'A', 'C', 'G', [('AC', '15 cm'), ('CG', '8 cm')], [('A', 'φ')])) + r'\[\tan(\varphi) = \frac{8}{15}\][[tan⁻¹(8÷15)|28.07248694]]\[\varphi \approx 28.07^\circ\]'
     r'<p>Zur Schätzung: Bei \(45^\circ\) wären beide Katheten gleich lang. Die Höhe ist nur etwa halb so lang wie die Bodendiagonale, der Winkel muss also deutlich kleiner sein.</p>', "winkel_ge('diagonale', 'AG', 'ABC')", dict(varphi="grad(winkel_ge('diagonale', 'AG', 'ABC'))")),
   t(r'Welchen Winkel \(\varphi\) schliesst \(AG\) mit der Front \(ABFE\) ein?', r'\(\varphi \approx 31.97^\circ\)',
     r'<p>Das Lot von \(G\) auf die Front ist die Kante \(GF\) mit 9 cm. Im Dreieck \(AFG\) liegt der rechte Winkel bei \(F\), \(AG\) ist die Hypotenuse.</p>' + wahr('diagonale', 'A', 'F', 'G', [('FG', '9 cm'), ('AG', '17 cm')], [('A', 'φ')]) + r'\[\sin(\varphi) = \frac{9}{17}\][[sin⁻¹(9÷17)|31.96571875]]\[\varphi \approx 31.97^\circ\]<p>Zur Schätzung: \(GF\) ist mit 9 cm kürzer als \(AF\), das schon länger als 12 cm ist. Der Winkel ist kleiner als \(45^\circ\).</p>',
     "winkel_ge('diagonale', 'AG', 'ABF')", dict(varphi="grad(winkel_ge('diagonale', 'AG', 'ABF'))")),
  ]),
 dict(id='k13', kompetenz=K, stufe='kern', titel='Winkel an der Pyramide', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Eine gerade quadratische Pyramide hat die Grundkante 14 cm und die Höhe 11 cm. Runde auf zwei Dezimalen.', bild=bild_pyramide(),
  werte=dict(w('pyramide', 'MB', 'MN'), alpha="grad(winkel_ee('pyramide', 'BCS', 'ABC'))", beta="grad(winkel_ge('pyramide', 'BS', 'ABC'))", gamma="grad(winkel_ee('pyramide', 'BCS', 'ADS'))"), teile=[
   t('Welcher Winkel gegen die Grundfläche ist grösser, der einer Seitenfläche oder der einer Seitenkante? Begründe mit einer Skizze, ohne zu rechnen.', 'der Winkel der Seitenfläche',
     r'<p>Beide Stützdreiecke haben dieselbe senkrechte Kathete, die Höhe der Pyramide. Bei der Seitenfläche führt die waagrechte Kathete von der Mitte zur Mitte einer Grundkante, bei der Seitenkante zur Ecke. Der Weg zur Ecke ist länger. '
     r'Bei gleicher Höhe ist das Dreieck mit der kürzeren waagrechten Kathete steiler.</p>',
     "'der Winkel der Seitenfläche' if winkel_ee('pyramide', 'BCS', 'ABC') > winkel_ge('pyramide', 'BS', 'ABC') else 'der Winkel der Seitenkante'"),
   t(r'Unter welchem Winkel \(\alpha\) ist eine Seitenfläche gegen die Grundfläche geneigt?', r'\(\alpha \approx 57.53^\circ\)',
     r'<p>Die Ebenen \(BCS\) und \(ABCD\) schneiden sich in \(BC\). Gemessen wird senkrecht zu \(BC\), in der Mitte \(N\): In der Grundfläche ist das \(NM\), in der Seitenfläche \(NS\).</p>' + nebeneinander(bild_pyramide('flaeche'), wahr('pyramide', 'N', 'M', 'S', [('NM', '7 cm'), ('MS', '11 cm')], [('N', 'α')]))
     + r'\[\overline{MN} = \frac{14}{2} = 7\]\[\tan(\alpha) = \frac{11}{7}\][[tan⁻¹(11÷7)|57.52880771]]\[\alpha \approx 57.53^\circ\]', "winkel_ee('pyramide', 'BCS', 'ABC')"),
   t(r'Unter welchem Winkel \(\beta\) ist eine Seitenkante gegen die Grundfläche geneigt?', r'\(\beta \approx 48.01^\circ\)',
     r'<p>Die Projektion von \(BS\) ist \(BM\), die halbe Diagonale des Quadrats.</p>' + nebeneinander(bild_pyramide('kante'), wahr('pyramide', 'B', 'M', 'S', [('BM', '9.90 cm'), ('MS', '11 cm')], [('B', 'β')])) + r'\[\overline{MB} = \frac{14\sqrt{2}}{2} = 7\sqrt{2}\]\[\tan(\beta) = \frac{11}{7\sqrt{2}}\][[tan⁻¹(11÷(7√(2)))|48.01424098]]\[\beta \approx 48.01^\circ\]'
     r'<p>Die Kante steigt flacher an als die Seitenfläche, wie in a begründet. Häufiger Fehler: die beiden Dreiecke verwechseln.</p>', "winkel_ge('pyramide', 'BS', 'ABC')"),
   t(r'Welchen Winkel \(\gamma\) schliessen zwei gegenüberliegende Seitenflächen an der Spitze ein?', r'\(\gamma \approx 64.94^\circ\)',
     r'<p>Die Ebenen \(BCS\) und \(ADS\) schneiden sich in einer Geraden durch \(S\), die parallel zu \(BC\) ist. Senkrecht dazu stehen \(SN\) und \(SR\). Im gleichschenkligen Dreieck \(RNS\) sind die beiden Basiswinkel \(\alpha\).</p>'
     + bild_pyramide(True) + r'\[\gamma = 180^\circ - 2\alpha\][[180-2×tan⁻¹(11÷7)|64.94238458]]\[\gamma \approx 64.94^\circ\]', "winkel_ee('pyramide', 'BCS', 'ADS')"),
  ]),
 dict(id='k14', kompetenz=K, stufe='kern', titel='Von einer Kantenmitte aus', rechner=True, lernen='p8', terme=False,
  auftrag=r'Der Quader ist 12 cm breit, 6 cm tief und 7 cm hoch. \(M\) ist die Mitte der Kante \(GH\). Runde Winkel auf zwei Dezimalen.', bild=bild_mitte(),
  werte=dict(w('mitte', 'AM', 'BM'), str_AP='sqrt(72)', delta="grad(winkel_bei('mitte', 'AMB'))"), teile=[
   t(r'Berechne \(\overline{AM}\).', r'\(\overline{AM} = 11\,\text{cm}\)',
     r'<p>Senkrecht unter \(M\) liegt \(P\), die Mitte von \(CD\). Von \(A\) nach \(P\) geht es 6 cm nach rechts und 6 cm nach hinten.</p>' + bild_mitte(True)
     + r'\[\overline{AP} = \sqrt{6^2 + 6^2} = \sqrt{72}\]\[\overline{AM} = \sqrt{72 + 7^2} = \sqrt{121} = 11\]<p>Rechne mit \(\sqrt{72}\) weiter, nicht mit einem gerundeten Wert.</p>', "abst('mitte', 'AM')"),
   t(r'Welchen Winkel \(\delta\) schliessen \(AM\) und \(BM\) ein?', r'\(\delta \approx 66.11^\circ\)',
     r'<p>\(M\) ist von \(A\) und \(B\) gleich weit entfernt, das Dreieck \(ABM\) ist gleichschenklig mit der Grundseite 12 cm und den Schenkeln 11 cm. Die Höhe von \(M\) halbiert die Grundseite und den Winkel.</p>'
     r'\[\sin\left(\frac{\delta}{2}\right) = \frac{6}{11}\][[2×sin⁻¹(6÷11)|66.1114623]]\[\delta \approx 66.11^\circ\]<p>Mit dem Cosinussatz geht es auch.</p>', "winkel_bei('mitte', 'AMB')"),
  ]),
 dict(id='k15', kompetenz=K, stufe='kern', titel='Welche Skizze passt?', rechner=False, lernen='p9', terme=False,
  auftrag='Welche Skizze passt zur Situation? Die gesuchte Länge oder der gesuchte Winkel liegt im orangen Dreieck. Eine Skizze bleibt übrig.', bild=BILD_SKIZZEN, auswahl=[f'Skizze {k}' for k in 'ABCDE'], teile=[
   t('Eine Lampe hängt über der Mitte eines rechteckigen Tisches. Wie weit ist sie von einer Tischecke entfernt?', 'Skizze C',
     '<p>Der Fusspunkt des Lots von der Lampe ist die Tischmitte. Die gesuchte Strecke endet in einer Ecke. Die waagrechte Kathete ist die halbe Diagonale des Tisches.</p>', "skizze((0.5, 0.5), (1, 1))"),
   t('Ein Zelt ist eine gerade Pyramide mit rechteckigem Boden. Wie stark ist eine Zeltwand gegen den Boden geneigt?', 'Skizze B',
     '<p>Gesucht ist ein Winkel zwischen zwei Ebenen. Man misst senkrecht zur Bodenkante, also von der Mitte des Bodens zur Mitte der Kante. In Skizze C läge der Winkel einer Zeltstange, die zur Ecke führt.</p>', "skizze((0.5, 0.5), (0.5, 1))"),
   t('Ein Mast steht in einer Ecke eines rechteckigen Platzes. Ein Seil führt von seiner Spitze zur Ecke gegenüber. Wie lang ist das Seil?', 'Skizze E',
     '<p>Der Fusspunkt des Mastes ist eine Ecke. Die waagrechte Kathete ist die ganze Diagonale des Platzes. In Skizze C wäre es nur die halbe.</p>', "skizze((0, 0), (1, 1))"),
   t('Eine Kamera hängt in einem Saal in der Mitte der Rückwand. Wie weit ist sie von einer vorderen Bodenecke entfernt?', 'Skizze D',
     '<p>Senkrecht unter der Kamera liegt die Mitte der hinteren Bodenkante. Die waagrechte Kathete führt von dort zur vorderen Ecke. Man berechnet sie aus der halben Breite und der ganzen Tiefe.</p>', "skizze((0, 0.5), (1, 1))"),
  ]),
 dict(id='k16', kompetenz=K, stufe='kern', titel='Zuerst zeichnen, dann rechnen', rechner=True, lernen='p9', karo=65, lang=True, terme=False,
  auftrag=r'Die Pyramide \(ABCDS\) steht auf dem Rechteck \(ABCD\) mit \(\overline{AB} = 8\) cm und \(\overline{BC} = 6\) cm. Die Spitze \(S\) liegt 6 cm senkrecht über der Mitte \(M\) der Kante \(AD\). Runde auf zwei Dezimalen.',
  werte=dict(w('randpyr', 'AB', 'BC', 'MB', 'BS', 'CS'), varphi="grad(winkel_ge('randpyr', 'BS', 'ABC'))", beta="grad(winkel_bei('randpyr', 'CBS'))", q='0.5'), teile=[
   t(r'Zeichne das Schrägbild (\(45^\circ\), \(q = \frac{1}{2}\)) mit \(AB\) vorn. Wie lang sind die Tiefenkanten im Bild?', r'\(3\,\text{cm}\)' + loesung_randpyramide(),
     r'<p>\(BC\) und \(AD\) laufen in die Tiefe: \(6 \cdot \frac{1}{2} = 3\) cm unter \(45^\circ\). \(M\) halbiert \(AD\) auch im Bild. Zeichne \(MS\) von dort aus senkrecht nach oben, 6 cm und unverkürzt. Verdeckt sind \(AD\), \(CD\) und \(DS\).</p>', '6 * 0.5', platz=0),
   t(r'Berechne die Kante \(\overline{BS}\) und ihren Winkel \(\varphi\) gegen die Grundfläche.', r'\(\overline{BS} \approx 10.44\,\text{cm}\), \(\varphi \approx 35.08^\circ\)',
     r'<p>\(MS\) steht senkrecht auf der Grundfläche. Das Dreieck \(MBS\) hat den rechten Winkel bei \(M\), und \(MB\) ist die Projektion von \(BS\). Zuerst \(MB\) im Dreieck \(ABM\) mit \(\overline{AM} = 3\) cm:</p>' + loesung_randpyramide(True)
     + r'\[\overline{MB} = \sqrt{8^2 + 3^2} = \sqrt{73}\]\[\overline{BS} = \sqrt{73 + 6^2} = \sqrt{109} \approx 10.44\]\[\tan(\varphi) = \frac{6}{\sqrt{73}}\][[tan⁻¹(6÷√(73))|35.07832965]]\[\varphi \approx 35.08^\circ\]',
     "(abst('randpyr', 'BS'), winkel_ge('randpyr', 'BS', 'ABC'))", dict(w('randpyr', 'MB', 'BS'), str_AM='3', varphi="grad(winkel_ge('randpyr', 'BS', 'ABC'))")),
   t(r'Wie gross ist der Winkel \(\beta\) bei \(B\) in der Seitenfläche \(BCS\)?', r'\(\beta \approx 73.30^\circ\)',
     r'<p>\(S\) ist von \(B\) und \(C\) gleich weit entfernt, das Dreieck \(BCS\) ist gleichschenklig. Die Höhe von \(S\) halbiert \(BC\). Zeichne das Dreieck flach heraus.</p>'
     + flach('Gleichschenkliges Dreieck BCS mit der Grundseite 6 cm und den Schenkeln 10.44 cm', dict(B=(0, 0), C=(6, 0), S=(3, 10.0)), '', 15, masse=[('BC', '6 cm'), ('BS', '10.44 cm')], winkel=[('B', 'β')])
     + r'\[\cos(\beta) = \frac{3}{\sqrt{109}}\][[cos⁻¹(3÷√(109))|73.30075577]]\[\beta \approx 73.30^\circ\]', "winkel_bei('randpyr', 'CBS')"),
  ]),
 dict(id='k17', kompetenz=K, stufe='kern', titel='Vier Skizzen mit je einem Fehler', rechner=False, lernen='p9', terme=False,
  auftrag='Die Skizzen A und B sollen einen Quader zeigen, C und D eine gerade quadratische Pyramide mit ihrer Höhe. Was ist falsch gezeichnet? Eine Antwort bleibt übrig.', bild=BILD_FEHLER, auswahl=FEHLER_LISTE, teile=[
   t('Skizze A', FEHLER_LISTE[0], '<p>Zwei der drei Kanten, die in der hinteren linken unteren Ecke zusammenlaufen, sind ausgezogen. Diese Ecke ist verdeckt, alle drei Kanten gehören gestrichelt. So weiss man nicht, welche Fläche vorn liegt.</p>', "fehler('A')"),
   t('Skizze B', FEHLER_LISTE[1], '<p>Die beiden rechten Tiefenkanten haben eine andere Richtung als die linken. Am Quader sind alle vier parallel und gleich lang, das muss auch im Schrägbild so sein.</p>', "fehler('B')"),
   t('Skizze C', FEHLER_LISTE[2], '<p>Die Höhe der Pyramide steht senkrecht auf der Grundfläche. Der rechte Winkel gehört an den Fusspunkt der Höhe, nicht an die Mitte der Grundkante. Mit dieser Skizze würde man Hypotenuse und Kathete verwechseln.</p>',
     "fehler('C')"),
   t('Skizze D', FEHLER_LISTE[3], '<p>Bei der geraden Pyramide liegt die Spitze senkrecht über dem Schnittpunkt der Diagonalen. Gezeichnet ist ein anderer Fusspunkt, darum steht die Strecke auch nicht senkrecht.</p>', "fehler('D')"),
  ]),
 dict(id='k18', kompetenz=K, stufe='kern', titel='Säule im Kegel', rechner=False, lernen='p9', lang=True, karo=55, terme=False,
  auftrag=r'In einem Kegel mit dem Radius \(r\) und der Höhe \(2r\) steht eine Säule: ein Quader mit quadratischer Grundfläche (Kante \(x\)) und der Höhe \(2x\). Ihre vier oberen Ecken berühren den Kegelmantel.', teile=[
   t(r'Skizziere den Schnitt durch die Kegelachse und zwei gegenüberliegende obere Ecken der Säule. Wie breit ist die Säule in diesem Schnitt?', r'\(x\sqrt{2}\)' + bild_kegelschnitt(),
     r'<p>Der Schnitt geht durch die Diagonale der quadratischen Grundfläche. Ein Quadrat mit der Seite \(x\) hat die Diagonale \(x\sqrt{2}\).</p><p>Ein Schnitt parallel zu einer Seitenfläche hilft nicht: Dort berührt das Rechteck den Rand '
     r'des Kegels nicht, denn die Ecken der Säule liegen weiter aussen.</p>', 'x * sqrt(2)'),
   t(r'Drücke \(x\) durch \(r\) aus.', r'\(x = (2 - \sqrt{2}) \cdot r\)',
     r'<p>Im Achsenschnitt liegt die obere Ecke \(Q\) auf der Mantellinie. Über der Säule bleibt ein kleines Dreieck mit der Höhe \(2r - 2x\) und der halben Breite \(\frac{x\sqrt{2}}{2}\). Es ist ähnlich zum halben Achsenschnitt mit der Höhe \(2r\) und '
     r'der Breite \(r\). In beiden ist die Breite halb so gross wie die Höhe.</p>\[\frac{x\sqrt{2}}{2} = \frac{2r - 2x}{2}\]<p>Mit 2 multiplizieren und nach \(x\) auflösen:</p>\[x\sqrt{2} + 2x = 2r\]\[x = \frac{2r}{2 + \sqrt{2}}\]'
     r'<p>Mit \(2 - \sqrt{2}\) erweitern, der Nenner wird \(4 - 2 = 2\):</p>\[x = \frac{2r \cdot (2 - \sqrt{2})}{2} = (2 - \sqrt{2}) \cdot r\]<p>Kontrolle an der Skizze: \(x \approx 0.59r\). Die Säule ist dann \(1.17r\) hoch, also niedriger als der Kegel mit \(2r\).</p>',
     '2 * r / (2 + sqrt(2))', dict(x='2 * r / (2 + sqrt(2))')),
  ]),
 dict(id='k19', kompetenz=K, stufe='kern', titel='Drei Resultate, eines kann stimmen', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag='Entscheide mit einer Skizze und einem Überschlag, welches Resultat richtig ist. Begründe, warum die beiden anderen nicht stimmen können.', teile=[
   t(r'Raumdiagonale \(d\) eines Quaders mit den Kanten 15 cm, 10 cm und 6 cm:<br>14.2 cm, 19 cm oder 31 cm', r'\(d = 19\,\text{cm}\)',
     r'<p>Die Raumdiagonale ist länger als die längste Kante, also länger als 15 cm. Und sie ist kürzer als der Weg über drei Kanten: \(15 + 10 + 6 = 31\) cm. Das zweite falsche Resultat ist genau dieser Umweg. Es bleibt 19 cm.</p>'
     r'<p>Kontrolle:</p>\[\sqrt{15^2 + 10^2 + 6^2} = \sqrt{361} = 19\]', 'sqrt(15**2 + 10**2 + 6**2)'),
   t(r'Winkel \(\varphi\) der Raumdiagonale gegen den Boden in einer flachen Schachtel, 30 cm lang, 20 cm breit und 3 cm hoch:<br>\(4.8^\circ\), \(45^\circ\) oder \(85.2^\circ\)', r'\(\varphi \approx 4.8^\circ\)',
     r'<p>Die Bodendiagonale ist länger als 30 cm, die Höhe nur 3 cm. Das Dreieck ist sehr flach. Für \(45^\circ\) müsste die Schachtel so hoch sein wie die Bodendiagonale. Und \(85.2^\circ\) ist der andere spitze Winkel, der gegen die Senkrechte.</p>'
     r'<p>Kontrolle mit dem Rechner:</p>\[\tan(\varphi) = \frac{3}{\sqrt{1300}}\]\[\varphi \approx 4.8^\circ\]', 'atand(3 / sqrt(30**2 + 20**2))', dict(varphi='atan(3 / sqrt(1300))')),
   t(r'Kürzester Weg \(w\) auf der Oberfläche eines Würfels mit der Kante 12 cm, von einer Ecke zu der am weitesten entfernten Ecke:<br>20.8 cm, 26.8 cm oder 29.0 cm', r'\(w \approx 26.8\,\text{cm}\)',
     r'<p>Quer durch den Würfel wären es \(12\sqrt{3} \approx 20.8\) cm. Auf der Oberfläche ist jeder Weg länger. Über eine Kante und eine Flächendiagonale sind es \(12 + 12\sqrt{2} \approx 29.0\) cm. Dieser Weg hat einen Knick, wenn man zwei Flächen aufklappt. '
     r'Der gerade Weg ist kürzer.</p>' + loesung_wuerfelweg() + r'<p>Kontrolle:</p>\[w = \sqrt{24^2 + 12^2} = \sqrt{720} \approx 26.8\]', 'sqrt((2 * 12)**2 + 12**2)'),
   t(r'Inhalt \(V\) eines zylindrischen Glases, innen 8 cm Durchmesser und 12 cm hoch:<br>0.06 Liter, 0.6 Liter oder 6 Liter', r'\(V \approx 0.6\,\text{Liter}\)',
     r'<p>Das Glas passt in eine Schachtel mit \(8 \cdot 8 \cdot 12 = 768\) Kubikzentimetern, also in rund 0.8 Liter. Damit sind 6 Liter unmöglich. Es füllt den grössten Teil der Schachtel, darum ist auch 0.06 Liter viel zu wenig.</p>'
     r'<p>Kontrolle: Ein Liter sind \(1000\) Kubikzentimeter.</p>\[V = \frac{\pi \cdot 4^2 \cdot 12}{1000} \approx 0.60\]', 'pi * 4**2 * 12 / 1000'),
  ]),
 dict(id='k20', kompetenz=K, stufe='kern', titel='Zwischen zwei Längen', rechner=True, lernen='p10', lang=True, terme=False,
  auftrag=r'Eine gerade quadratische Pyramide hat die Grundkante 16 cm und die Höhe 21 cm.', teile=[
   t(r'Skizziere das rechtwinklige Dreieck aus der Höhe, der halben Bodendiagonale und der Seitenkante \(s\). Zwischen welchen zwei Längen muss \(s\) also liegen? Begründe, ohne \(s\) zu berechnen. Runde auf eine Dezimale.', r'länger als \(21\,\text{cm}\), kürzer als \(32.3\,\text{cm}\)',
     r'<p>Die halbe Bodendiagonale misst rund 11.3 cm:</p>'
     + flach('Rechtwinkliges Dreieck: waagrecht die halbe Bodendiagonale 11.3 cm, senkrecht die Höhe 21 cm, die Seitenkante s ist die Hypotenuse', dict(A=(0, 0), M=(8 * math.sqrt(2), 0), S=(8 * math.sqrt(2), 21)), 'M', 8,
             masse=[('AM', '11.3 cm'), ('MS', '21 cm'), ('AS', 's', 'name')])
     + r'<p>Die Seitenkante ist die Hypotenuse, also länger als die Höhe 21 cm. Sie ist auch kürzer als der Umweg über die Mitte \(M\), das sind beide Katheten zusammen:</p>\[21 + \frac{16\sqrt{2}}{2} \approx 32.3\]', '(21, 21 + 16 * sqrt(2) / 2)'),
   t('Lea erhält für die Seitenkante 17.7 cm, Tim 37 cm. Was sagst du dazu?', 'Beide Resultate sind unmöglich.',
     r'<p>Leas Kante wäre kürzer als die Höhe, Tims Kante länger als der Umweg über die Mitte. Lea hat vermutlich unter der Wurzel subtrahiert statt addiert. Tim hat wohl einfach Höhe und Grundkante addiert.</p><p>Kontrolle mit dem Satz des Pythagoras:</p>'
     r'\[s = \sqrt{21^2 + (8\sqrt{2})^2} = \sqrt{569} \approx 23.9\]', "'Beide Resultate sind unmöglich.' if 17.7 < 21 and 37 > 21 + 16 * sqrt(2) / 2 else 'nein'", dict(s='sqrt(21**2 + 128)')),
  ]),
 dict(id='k21', kompetenz=K, stufe='kern', titel='Gerade und schief', rechner=True, lernen='p11', lang=True, terme=False,
  auftrag='Runde auf zwei Dezimalen, wo nötig. Das Bild zeigt ein gerades und ein schiefes Prisma mit derselben Grundfläche und derselben Höhe.', bild=bild_schief(), teile=[
   t(r'Ein schiefes Prisma hat die Grundfläche \(14\,\text{cm}^2\). Seine Seitenkanten sind 10 cm lang und um \(60^\circ\) gegen den Boden geneigt. Berechne das Volumen.', r'\(V \approx 121.24\,\text{cm}^3\)',
     r'<p>Nach dem Satz von Cavalieri hat es dasselbe Volumen wie ein gerades Prisma mit derselben Grundfläche und derselben Höhe. Die Höhe \(h\) misst man senkrecht zum Boden, nicht entlang der Kante.</p>' + bild_schief_dreieck()
     + r'\[h = 10 \cdot \sin(60^\circ) \approx 8.66\]\[V = 14 \cdot 10 \cdot \sin(60^\circ) \approx 121.24\]<p>Mit der Kantenlänge statt der Höhe käme \(140\) heraus, das ist zu viel.</p>', '14 * 10 * sind(60)', dict(h='10 * sind(60)')),
   t(r'Eine Pyramide und ein Kegel stehen auf derselben Ebene. Beide haben die Grundfläche \(27\,\text{cm}^2\) und die Höhe 9 cm. Wie gross sind ihre Schnittflächen 3 cm unter der Spitze? Was folgt für die Volumen?',
     r'je \(3\,\text{cm}^2\); die Volumen sind gleich',
     r'<p>Der abgeschnittene obere Teil ist ein verkleinertes Abbild des ganzen Körpers, mit dem Längenfaktor \(\frac{3}{9} = \frac{1}{3}\). Flächen ändern sich mit dem Quadrat dieses Faktors.</p>\[27 \cdot \left(\frac{1}{3}\right)^2 = 3\]'
     r'<p>Das gilt für beide Körper und ebenso auf jeder anderen Höhe. Die Schnittflächen sind immer gleich gross. Nach dem Satz von Cavalieri haben Pyramide und Kegel dasselbe Volumen.</p>', '27 * (3 / 9)**2'),
  ]),
 dict(id='k22', kompetenz=K, stufe='kern', titel='Würfel mit Loch', rechner=False, lernen='p11', terme=False,
  auftrag=r'Ein Würfel mit der Kante 3 cm ist aus 27 kleinen Würfeln gebaut. Durch die Mitte geht ein quadratisches Loch von vorn bis hinten.', bild=BILD_BAU, teile=[
   t(r'Bestimme das Volumen \(V\) und die Oberfläche \(O\) des Körpers. Vergleiche mit dem ganzen Würfel.', r'\(V = 24\,\text{cm}^3\), kleiner; \(O = 64\,\text{cm}^2\), grösser',
     r'<p>Es fehlen drei kleine Würfel hintereinander.</p>\[V = 27 - 3 = 24\]<p>Vorn und hinten verschwindet je ein kleines Quadrat. Neu dazu kommen die vier Wände des Lochs, jede aus drei kleinen Quadraten.</p>\[O = 54 - 2 + 4 \cdot 3 = 64\]'
     r'<p>Beim ganzen Würfel sind es 27 Kubikzentimeter und 54 Quadratzentimeter. Das Volumen ist kleiner, die Oberfläche grösser geworden.</p>', "(anzahl('B'), oberflaeche('B'))"),
  ]),
 # ══ Vertiefung ════════════════════════════════════════════════════════════════════════════════════
 dict(id='v1', kompetenz=K, stufe='vertiefung', titel='Winkel zur Diagonalebene', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag=r'Der Quader ist 20 cm breit, 15 cm tief und 8 cm hoch. Getönt ist die Ebene \(ACGE\). Runde den Winkel auf zwei Dezimalen.', bild=bild_diagonalebene(),
  werte=dict(w('ebene', 'AC', 'BG'), str_BL='12', varphi="grad(winkel_ge('ebene', 'BG', 'ACG'))"), teile=[
   t(r'Fälle in der Bodenfläche das Lot \(BL\) auf \(AC\). Wie lang ist es, und warum steht es senkrecht auf der ganzen Ebene \(ACGE\)?', r'\(\overline{BL} = 12\,\text{cm}\); \(BL\) steht senkrecht auf \(AC\) und auf \(CG\).',
     r'<p>\(BL\) ist die Höhe im rechtwinkligen Dreieck \(ABC\). Berechne seine Fläche auf zwei Arten: mit den Katheten und mit der Hypotenuse \(AC\).</p>\[\overline{AC} = \sqrt{20^2 + 15^2} = 25\]\[\frac{25 \cdot \overline{BL}}{2} = \frac{20 \cdot 15}{2}\]'
     r'\[\overline{BL} = \frac{300}{25} = 12\]<p>Nach Konstruktion ist \(BL\) senkrecht zu \(AC\). \(BL\) liegt im Boden, und \(CG\) steht senkrecht auf dem Boden, also auch auf \(BL\). Zwei verschiedene Richtungen in der Ebene \(ACGE\) genügen: \(BL\) ist ein Lot auf die Ebene.</p>',
     '20 * 15 / sqrt(20**2 + 15**2)'),
   t(r'Welchen Winkel \(\varphi\) schliesst \(BG\) mit der Ebene \(ACGE\) ein?', r'\(\varphi \approx 44.90^\circ\)',
     r'<p>\(G\) liegt in der Ebene, \(L\) ist der Fusspunkt des Lots von \(B\). Die Projektion von \(BG\) ist \(LG\). Das Stützdreieck \(BLG\) hat den rechten Winkel bei \(L\), die Hypotenuse ist \(BG\).</p>' + nebeneinander(bild_diagonalebene(True), wahr('ebene', 'G', 'L', 'B', [('LB', '12 cm'), ('GB', '17 cm')], [('G', 'φ')]))
     + r'\[\overline{BG} = \sqrt{15^2 + 8^2} = 17\]\[\sin(\varphi) = \frac{12}{17}\][[sin⁻¹(12÷17)|44.90087216]]\[\varphi \approx 44.90^\circ\]<p>Häufiger Fehler: den Winkel zwischen \(BG\) und \(CG\) nehmen. \(CG\) liegt zwar in der Ebene, ist aber nicht die Projektion von \(BG\).</p>',
     "winkel_ge('ebene', 'BG', 'ACG')"),
  ]),
 dict(id='v2', kompetenz=K, stufe='vertiefung', titel='Winkel im dreiseitigen Prisma', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Das gerade Prisma \(ABCDEF\) hat ein gleichseitiges Dreieck mit der Seite 6 cm als Grundfläche und ist 9 cm hoch. \(M\) ist die Mitte von \(AB\). Runde auf zwei Dezimalen, wo nötig.', bild=bild_prisma(),
  werte=w('prisma', 'CM', 'CE', 'BF', 'BM'), teile=[
   t(r'Winkel \(\varphi\) zwischen den Geraden \(AF\) und \(BF\)', r'\(\varphi \approx 32.20^\circ\)',
     r'<p>\(AF\) und \(BF\) sind Diagonalen gleicher Rechtecke, also gleich lang. Im gleichschenkligen Dreieck \(ABF\) halbiert die Höhe \(MF\) den Winkel bei \(F\) und die Seite \(AB\). Das Dreieck \(BMF\) hat den rechten Winkel bei \(M\).</p>'
     r'\[\overline{BF} = \sqrt{6^2 + 9^2} = \sqrt{117}\]\[\sin\left(\frac{\varphi}{2}\right) = \frac{3}{\sqrt{117}}\][[2×sin⁻¹(3÷√(117))|32.2042275]]\[\varphi \approx 32.20^\circ\]',
     "winkel_bei('prisma', 'AFB')", dict(varphi="grad(winkel_bei('prisma', 'AFB'))")),
   t(r'Winkel \(\varphi\) zwischen der Geraden \(CE\) und der Seitenfläche \(ABED\)', r'\(\varphi \approx 28.71^\circ\)',
     r'<p>Das Lot von \(C\) auf die Seitenfläche ist \(CM\): Es steht senkrecht auf \(AB\) und auf den senkrechten Kanten. \(E\) liegt in der Fläche, der rechte Winkel im Dreieck \(CME\) liegt bei \(M\).</p>'
     r'\[\overline{CM} = \sqrt{6^2 - 3^2} = \sqrt{27}\]\[\overline{CE} = \sqrt{6^2 + 9^2} = \sqrt{117}\]\[\sin(\varphi) = \frac{\sqrt{27}}{\sqrt{117}}\][[sin⁻¹(√(27÷117))|28.7105148]]\[\varphi \approx 28.71^\circ\]',
     "winkel_ge('prisma', 'CE', 'ABD')", dict(varphi="grad(winkel_ge('prisma', 'CE', 'ABD'))")),
   t(r'Winkel \(\varphi\) zwischen den Ebenen \(ABF\) und \(ABC\)', r'\(\varphi = 60^\circ\)',
     r'<p>Die Schnittgerade ist \(AB\). In \(M\) stehen \(MC\) und \(MF\) senkrecht darauf: Beide sind Höhen in gleichschenkligen Dreiecken über \(AB\). Im Dreieck \(MCF\) liegt der rechte Winkel bei \(C\).</p>' + nebeneinander(bild_prisma(True), wahr('prisma', 'M', 'C', 'F', [('MC', '√27 cm'), ('CF', '9 cm')], [('M', 'φ')]))
     + r'\[\tan(\varphi) = \frac{9}{\sqrt{27}} = \frac{9}{3\sqrt{3}} = \sqrt{3}\]\[\varphi = 60^\circ\]', "winkel_ee('prisma', 'ABF', 'ABC')", dict(varphi="grad(winkel_ee('prisma', 'ABF', 'ABC'))")),
  ]),
 dict(id='v3', kompetenz=K, stufe='vertiefung', titel='Zwei Ebenen im Würfel', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Im Würfel mit der Kante \(a\) sind die Ebenen \(BDG\) und \(BDE\) eingezeichnet. Runde auf zwei Dezimalen.', bild=bild_wuerfelebenen(),
  werte=dict(a='2', str_MC='sqrt(2)', varphi="grad(winkel_ee('wuerfel', 'BDG', 'ABC'))", delta="grad(winkel_ee('wuerfel', 'BDG', 'BDE'))"), teile=[
   t(r'Welchen Winkel \(\varphi\) schliesst die Ebene \(BDG\) mit dem Boden ein?', r'\(\varphi \approx 54.74^\circ\)',
     r'<p>Die Schnittgerade ist \(BD\) mit der Mitte \(M\). \(MC\) steht als halbe Diagonale des Bodens senkrecht auf \(BD\). \(MG\) ist die Höhe im gleichseitigen Dreieck \(BDG\) und steht auch senkrecht auf \(BD\). Im Dreieck \(MCG\) liegt der rechte Winkel bei \(C\).</p>'
     r'\[\overline{MC} = \frac{a\sqrt{2}}{2}\]\[\tan(\varphi) = \frac{a}{\frac{a\sqrt{2}}{2}} = \sqrt{2}\][[tan⁻¹(√(2))|54.73561032]]\[\varphi \approx 54.74^\circ\]<p>\(a\) kürzt sich: Der Winkel ist in jedem Würfel gleich.</p>', "winkel_ee('wuerfel', 'BDG', 'ABC')"),
   t(r'Welchen Winkel \(\delta\) schliessen die Ebenen \(BDG\) und \(BDE\) ein?', r'\(\delta \approx 70.53^\circ\)',
     r'<p>Die beiden Ebenen schneiden sich in \(BD\). Gemessen wird in \(M\) zwischen \(MG\) und \(ME\).</p>' + bild_wuerfelebenen(True)
     + r'<p>Bei \(M\) liegen in der Ebene \(ACGE\) drei Winkel nebeneinander, zusammen \(180^\circ\): links zwischen \(MA\) und \(ME\) der Winkel \(\varphi\) aus Teilaufgabe a, rechts zwischen \(MC\) und \(MG\) nochmals \(\varphi\), dazwischen \(\delta\).</p>'
     r'\[\delta = 180^\circ - 2\varphi\][[180-2×tan⁻¹(√(2))|70.52877937]]\[\delta \approx 70.53^\circ\]', "winkel_ee('wuerfel', 'BDG', 'BDE')"),
  ]),
 dict(id='v4', kompetenz=K, stufe='vertiefung', titel='Formeln am Extremfall testen', rechner=False, lernen='p10', lang=True, terme=False,
  auftrag=r'Eine gerade quadratische Pyramide hat die Grundkante \(a\), die Höhe \(h\) und die Seitenkante \(s\).', bild=bild_grenzfall(), teile=[
   t(r'Denk dir zuerst \(a\) fest und die Pyramide ganz flach, \(h = 0\). Danach \(h\) fest und die Grundfläche winzig, \(a = 0\). Welchen Wert muss eine Formel für \(s\) jeweils liefern?', r'\(\frac{a\sqrt{2}}{2}\) für \(h = 0\), \(h\) für \(a = 0\)',
     r'<p>Ist \(h = 0\), liegt die Spitze in der Mitte des Quadrats. Die Seitenkante ist dann die halbe Diagonale \(\frac{a\sqrt{2}}{2}\).</p><p>Ist \(a = 0\), bleibt nur eine senkrechte Strecke. Die Seitenkante ist so lang wie die Höhe \(h\).</p>',
     '(sqrt(a**2 + a**2) / 2, None, h)'),
   t(r'Welche Formel ist richtig? Schliesse die drei anderen mit den Extremfällen und einer Skizze aus.<br>'
     r'(1) \(s = \sqrt{h^2 + a^2}\)<br>(2) \(s = \sqrt{h^2 + \frac{a^2}{2}}\)<br>(3) \(s = \sqrt{h^2 + \frac{a^2}{4}}\)<br>(4) \(s = h + \frac{a\sqrt{2}}{2}\)', r'Formel (2): \(s = \sqrt{h^2 + \frac{a^2}{2}}\)',
     r'<p>Der Fall \(a = 0\) gibt bei allen vier Formeln \(h\) und entscheidet nichts. Setze \(h = 0\) ein:</p><ul><li>(1) gibt \(a\), das ist zu lang.</li><li>(2) gibt \(\sqrt{\frac{a^2}{2}} = \frac{a\sqrt{2}}{2}\), das passt.</li>'
     r'<li>(3) gibt \(\frac{a}{2}\), das ist zu kurz. Die Formel gehört zur Seitenhöhe.</li><li>(4) gibt \(\frac{a\sqrt{2}}{2}\), das passt auch.</li></ul><p>(4) ist aber der Umweg über die Mitte der Grundfläche. Die Hypotenuse ist immer kürzer als beide Katheten zusammen. '
     r'Also ist (2) richtig. Extremfälle entlarven falsche Formeln, sie beweisen keine.</p>\[s^2 = h^2 + \left(\frac{a\sqrt{2}}{2}\right)^2 = h^2 + \frac{a^2}{2}\]', 'sqrt(h**2 + (sqrt(2 * a**2) / 2)**2)',
     dict(s=['sqrt(h**2 + a**2 / 2)', 'sqrt(h**2 + a**2)', 'sqrt(h**2 + a**2 / 4)', 'h + a * sqrt(2) / 2'])),
  ]),
 dict(id='v5', kompetenz=K, stufe='vertiefung', titel='Lauter gleich lange Kanten', rechner=False, lernen='p8', lang=True, terme=False,
  auftrag=r'Alle Kanten des Körpers sind gleich lang, Länge \(a\). Gib exakte Resultate an, keine gerundeten.', teile=[
   t(r'gerade quadratische Pyramide: Höhe \(h\) und Winkel \(\varphi\) einer Seitenkante gegen die Grundfläche', r'\(h = \frac{a\sqrt{2}}{2}\), \(\varphi = 45^\circ\)',
     r'<p>Stützdreieck aus der Höhe \(h\), der halben Bodendiagonale \(\frac{a\sqrt{2}}{2}\) und der Seitenkante \(a\) als Hypotenuse:</p>\[h = \sqrt{a^2 - \left(\frac{a\sqrt{2}}{2}\right)^2} = \sqrt{\frac{a^2}{2}} = \frac{a\sqrt{2}}{2}\]'
     r'<p>Beide Katheten sind gleich lang. Das Stützdreieck ist gleichschenklig und rechtwinklig, der Winkel ist \(45^\circ\).</p>', '(sqrt(a**2 - (a * sqrt(2) / 2)**2), 45)', dict(h='a / sqrt(2)', varphi='pi/4')),
   t(r'Tetraeder: Höhe \(h\)', r'\(h = \frac{a\sqrt{6}}{3}\)',
     r'<p>Der Fusspunkt \(M\) der Höhe ist der Schwerpunkt des gleichseitigen Dreiecks \(ABC\). Er teilt dessen Höhe \(\frac{a\sqrt{3}}{2}\) im Verhältnis \(2 : 1\), von der Ecke aus gemessen.</p>' + loesung_tetraederhoehe()
     + r'\[\overline{MA} = \frac{2}{3} \cdot \frac{a\sqrt{3}}{2} = \frac{a\sqrt{3}}{3}\]\[h = \sqrt{a^2 - \left(\frac{a\sqrt{3}}{3}\right)^2} = \sqrt{\frac{2a^2}{3}} = \frac{a\sqrt{6}}{3}\]', 'sqrt(a**2 - (a / sqrt(3))**2)', dict(h='a * sqrt(2/3)', str_MA='a / sqrt(3)')),
  ]),
 # ══ Zusatz ════════════════════════════════════════════════════════════════════════════════════════
 dict(id='z1', kompetenz=K, stufe='zusatz', titel='Faden um den Zylinder', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Ein Zylinder ist 10 cm dick und 24 cm hoch. Ein straffer Faden läuft vom Punkt \(P\) am unteren Rand zum Punkt \(Q\) genau darüber am oberen Rand.', bild=bild_faden(), teile=[
   t(r'Der Faden geht genau einmal um den Zylinder. Wie lang ist er mindestens? Runde auf zwei Dezimalen.', r'\(l \approx 39.53\,\text{cm}\)',
     r'<p>Wickle den Mantel ab. Er wird zu einem Rechteck mit dem Umfang als Breite. Der kürzeste Faden ist darin eine gerade Strecke, die Diagonale.</p>' + loesung_faden() + r'\[l = \sqrt{(10\pi)^2 + 24^2} \approx 39.53\][[√((10π)²+24²)|39.53429448]]',
     'sqrt((pi * 10)**2 + 24**2)'),
   t(r'Der Faden ist 80 cm lang. Wie viele ganze Umrundungen sind höchstens möglich?', r'\(2\) Umrundungen',
     r'<p>Bei \(n\) Umrundungen ist die Breite im abgewickelten Bild \(n \cdot 10\pi\), die Höhe bleibt 24 cm. Der Faden darf höchstens 80 cm lang sein.</p>\[(n \cdot 10\pi)^2 + 24^2 = 80^2\]\[n = \frac{\sqrt{80^2 - 24^2}}{10\pi} \approx 2.43\]<p>Abgerundet sind es 2 ganze Umrundungen. '
     r'Kontrolle: Drei Umrundungen brauchen mehr als \(3 \cdot 10\pi \approx 94.25\) cm.</p>', 'floor(sqrt(80**2 - 24**2) / (10 * pi))', dict(n='sqrt(80**2 - 24**2) / (10 * pi)')),
  ]),
 # ══ Anwendung ═════════════════════════════════════════════════════════════════════════════════════
 dict(id='a1', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Betonplatte', rechner=True, lernen='p10', terme=False,
  auftrag=r'Für einen Geräteschuppen wird eine Betonplatte gegossen: 4.2 m lang, 2.9 m breit, 18 cm dick. In der Offerte stehen \(21.9\,\text{m}^3\) Beton.', teile=[
   t('Prüfe die Offerte mit einem Überschlag und berechne das Volumen dann auf zwei Dezimalen. Welcher Fehler ist wohl passiert?', r'\(V \approx 2.19\,\text{m}^3\); der Dezimalpunkt ist um eine Stelle verrutscht.',
     r'<p>Überschlag: Runde die Masse und rechne in Metern. 18 cm sind rund \(0.2\) m.</p>\[4 \cdot 3 \cdot 0.2 = 2.4\]<p>Die Offerte liegt fast beim Zehnfachen, sie kann nicht stimmen. Genau gerechnet:</p>\[V = 4.2 \cdot 2.9 \cdot 0.18 \approx 2.19\]'
     r'<p>Das passt zum Überschlag. Wahrscheinlich wurde die Dicke 18 cm als 1.8 m statt als 0.18 m eingesetzt.</p>', '4.2 * 2.9 * 0.18'),
  ]),
 dict(id='a2', kompetenz=K, stufe='anwendung', niveau='einfach', titel='Seilbahn auf der Karte', rechner=True, lernen='p6', lang=True, terme=False,
  auftrag=r'Auf einer Karte im Massstab \(1 : 25\,000\) liegen Tal- und Bergstation einer Seilbahn 8.4 cm auseinander. Die Talstation liegt auf 815 m, die Bergstation auf 1675 m über Meer. Nimm an, dass das Seil gerade gespannt ist.',
  werte=dict(s='sqrt(2100**2 + 860**2)', varphi='atan(860 / 2100)'), teile=[
   t(r'Skizziere die Situation von der Seite. Wie lang ist das Seil \(s\)? Runde auf ganze Meter.', r'\(s \approx 2269\,\text{m}\)' + bild_seilbahn(),
     r'<p>Die Karte zeigt die Situation senkrecht von oben. Die Strecke auf der Karte ist die waagrechte Projektion des Seils, nicht seine Länge.</p>\[8.4 \cdot 25\,000 = 210\,000\]<p>Das sind 210 000 cm, also 2100 m. Dazu kommt der Höhenunterschied:</p>'
     r'\[1675 - 815 = 860\]\[s = \sqrt{2100^2 + 860^2} \approx 2269\]<p>Plausibel: etwas länger als 2100 m.</p>', 'sqrt((8.4 * 25000 / 100)**2 + (1675 - 815)**2)'),
   t(r'Welchen Winkel \(\varphi\) schliesst das Seil mit der Horizontalebene ein? Runde auf eine Dezimale.', r'\(\varphi \approx 22.3^\circ\)',
     r'<p>Der Winkel zwischen dem Seil und seiner Projektion:</p>\[\tan(\varphi) = \frac{860}{2100}\][[tan⁻¹(860÷2100)|22.27026792]]\[\varphi \approx 22.3^\circ\]', 'atand((1675 - 815) / 2100)'),
  ]),
 dict(id='a3', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Lichterband an der Truhe', rechner=True, lernen='p3', lang=True, terme=False,
  auftrag=r'Eine Truhe ist 36 cm breit, 20 cm tief und 15 cm hoch. Ein Lichterband führt aussen von der Ecke \(A\) vorn unten zur Ecke \(G\) hinten oben. Runde auf zwei Dezimalen.', bild=bild_truhe(), teile=[
   t(r'Wie lang ist das kürzeste Band, wenn es über die Front \(ABFE\) und dann über die rechte Seite läuft?', r'\(57.97\,\text{cm}\)',
     r'<p>Klappe die rechte Seite in die Ebene der Front. Dort ist der kürzeste Weg eine gerade Strecke.</p>' + loesung_truhe()[0] + r'\[\sqrt{(36 + 20)^2 + 15^2} = \sqrt{3361} \approx 57.97\]', 'sqrt((36 + 20)**2 + 15**2)'),
   t(r'Wie viel kürzer ist das kürzeste Band über die Front und dann über den Deckel?', r'\(7.76\,\text{cm}\)',
     r'<p>Klappe den Deckel in die Ebene der Front.</p>' + loesung_truhe()[1] + r'\[\sqrt{36^2 + (15 + 20)^2} = \sqrt{2521} \approx 50.21\]<p>Unterschied, mit ungerundeten Werten gerechnet:</p>\[\sqrt{3361} - \sqrt{2521} \approx 7.76\]'
     r'<p>Kontrolle: Quer durch die Truhe wären es \(\sqrt{36^2 + 20^2 + 15^2} \approx 43.83\) cm. Beide Bänder sind länger.</p>', 'sqrt((36 + 20)**2 + 15**2) - sqrt(36**2 + (15 + 20)**2)'),
  ]),
 dict(id='a4', kompetenz=K, stufe='anwendung', niveau='mittel', titel='Dach eines Pavillons', rechner=True, lernen='p7', lang=True, terme=False,
  auftrag=r'Das Dach eines Pavillons ist eine gerade Pyramide über einem regelmässigen Sechseck mit der Seite 2.5 m. Die Spitze liegt 1.8 m über der Mitte. Runde auf zwei Dezimalen.', bild=bild_pavillon(), teile=[
   t(r'Wie lang ist ein Balken von einer Ecke zur Spitze?', r'\(3.08\,\text{m}\)',
     r'<p>Ein regelmässiges Sechseck besteht aus sechs gleichseitigen Dreiecken. Von der Mitte bis zu einer Ecke sind es darum auch 2.5 m. Mit der Höhe entsteht ein rechtwinkliges Dreieck, der Balken ist die Hypotenuse.</p>\[\sqrt{2.5^2 + 1.8^2} = \sqrt{9.49} \approx 3.08\]', "abst('pavillon', 'AS')"),
   t(r'Unter welchem Winkel \(\varphi\) ist eine Dachfläche gegen die Horizontale geneigt?', r'\(\varphi \approx 39.74^\circ\)',
     r'<p>Gemessen wird senkrecht zur Traufe \(AB\), in ihrer Mitte \(N\). \(\overline{MN}\) ist die Höhe eines gleichseitigen Dreiecks mit der Seite 2.5 m.</p>' + nebeneinander(bild_pavillon(True), wahr('pavillon', 'N', 'M', 'S', [('NM', '2.165 m'), ('MS', '1.8 m')], [('N', 'φ')]))
     + r'\[\overline{MN} = \sqrt{2.5^2 - 1.25^2} \approx 2.165\]\[\tan(\varphi) = \frac{1.8}{\sqrt{2.5^2 - 1.25^2}}\][[tan⁻¹(1.8÷√(2.5²-1.25²))|39.73960643]]\[\varphi \approx 39.74^\circ\]<p>Plausibel: Der Balken in Teilaufgabe a steigt flacher an, denn die Ecke liegt weiter von der Mitte weg.</p>',
     "winkel_ee('pavillon', 'ABS', 'ABC')", dict(str_MN='sqrt(2.5**2 - 1.25**2)', varphi="grad(winkel_ee('pavillon', 'ABS', 'ABC'))")),
  ]),
 dict(id='a5', kompetenz=K, stufe='anwendung', niveau='anspruchsvoll', titel='Sensor im Messrahmen', rechner=True, lernen='p8', lang=True, terme=False,
  auftrag=r'Ein quaderförmiger Rahmen \(ABCDEFGH\) ist 160 cm breit, 110 cm tief und 80 cm hoch. Genau in der Mitte hängt ein Sensor \(S\) an vier straffen Drähten zu den Ecken \(A\), \(C\), \(F\) und \(H\).', bild=bild_rahmen(),
  werte=dict(w('rahmen', 'AC', 'AF', 'AH', 'AS'), varphi="grad(winkel_bei('rahmen', 'ASC'))"), teile=[
   t(r'Wie lang ist ein Draht?', r'\(105\,\text{cm}\)',
     r'<p>Von der Mitte zu einer Ecke ist es die halbe Raumdiagonale. Alle vier Drähte sind darum gleich lang.</p>\[\sqrt{160^2 + 110^2 + 80^2} = \sqrt{44\,100} = 210\]\[\frac{210}{2} = 105\]', 'sqrt(160**2 + 110**2 + 80**2) / 2'),
   t(r'Zwischen welchen zwei Drähten ist der Winkel am grössten? Entscheide an der Skizze und berechne ihn dann auf eine Dezimale.', r'\(\varphi \approx 135.2^\circ\), zwischen den Drähten zu \(A\) und \(C\), ebenso zu \(F\) und \(H\)',
     r'<p>Je zwei Drähte bilden ein gleichschenkliges Dreieck mit den Schenkeln 105 cm. Der grösste Winkel gehört zur längsten Grundseite. Die Eckenabstände sind Diagonalen der Seitenflächen:</p>'
     r'\[\overline{AC} = \sqrt{160^2 + 110^2} \approx 194.2\]\[\overline{AF} = \sqrt{160^2 + 80^2} \approx 178.9\]\[\overline{AH} = \sqrt{110^2 + 80^2} \approx 136.0\]<p>\(AC\) ist am längsten, und \(FH\) ist gleich lang. Die Höhe von \(S\) halbiert Grundseite und Winkel.</p>'
     + nebeneinander(bild_rahmen(True), flach('Gleichschenkliges Dreieck ACS mit der Grundseite 194.2 cm und den Schenkeln 105 cm', dict(A=(0, 0), C=(math.sqrt(37700), 0), S=(math.sqrt(37700) / 2, 40)), '', 0.95,
                                                    masse=[('AC', '194.2 cm'), ('AS', '105 cm')], winkel=[('S', 'φ')]))
     + r'\[\sin\left(\frac{\varphi}{2}\right) = \frac{\overline{AC}}{2 \cdot 105}\][[2×sin⁻¹(√(160²+110²)÷210)|135.2146244]]\[\varphi \approx 135.2^\circ\]', "max(winkel_bei('rahmen', x) for x in ('ASC', 'ASF', 'ASH', 'CSF', 'CSH', 'FSH'))"),
  ]),
]

# Platz auf dem Aufgabenblatt in Millimetern je Aufgabe, gleichmässig auf die Teilaufgaben verteilt (nur gedruckt)
PLATZ = dict(k1=30, k3=15, k4=10, k5=3, k7=50, k8=5, k9=40, k10=3, k11=3, k12=70, k13=85, k14=55, k15=3, k16=60, k17=3, k18=50, k19=60, k20=45, k21=38, k22=22,
             v1=80, v2=90, v3=75, v4=35, v5=48, z1=50, a1=35, a2=55, a3=50, a4=60, a5=65)
for _a in AUFGABEN:
    for _t in _a['teile'] if _a['id'] in PLATZ else ():
        _t['platz'] = round(PLATZ[_a['id']] / len(_a['teile']), 1)

SEITE['lead'] = SEITE['lead'].replace('§A', str(len(AUFGABEN))).replace('§T', str(sum(len(a['teile']) for a in AUFGABEN)))
