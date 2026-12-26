"""Erzeugt die zehn Drehbücher des Leitprogramms Raumgeometrie-Grundlagen (SP 4.1, 26.12.2026).

  python3 scripts/lp/raumgeometrie-grundlagen/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-1-lp-…).

Aufbau wie im Leitprogramm Geometrie-Grundlagen (von dort stammen die Helfer bis `clip`): Rechnung und Notizen links
(x 150), die Figur rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren", "achsen": false.

Raumbilder: Jeder Körper wird in raum.py projiziert (Schrägbild in Kapitel 1, sonst senkrechte Parallelprojektion mit
el = 20°); verdeckte Kanten gestrichelt und dünner. Körper entstehen Kante um Kante (`je`), das Hilfsdreieck wird
herausgehoben und flach gelegt (`bewegung` der Eckpunkte), der Quader dreht sich (`parameter` w = Azimut, Formeln aus
Sicht.pf) — die verdeckten Kanten bleiben zwischen 15° und 75° dieselben (zahlen.py).

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (bei Fragen
ohne Bild nichts); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort). Bei Klickfragen sind alle
Kandidaten gleich gezeichnet (orange, gestrichelt), die Auflösung zieht die richtige grün nach.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = der Körper (Kanten, getönte Flächen)                          \\fa{…}
  2 orange = das Hervorgehobene (Hilfsdreieck, Schenkel, Winkel φ)          \\fb{…}
  3 grün   = das Gesuchte, das Ergebnis                                     \\fc{…}
  4 rot    = Fehler                                                         \\fd{…}
  5 Tinte  = neutral (Beschriftung, Lot, Bezugsgerade)
Alle Zahlen in zahlen.py nachgerechnet.
"""
import difflib
import json
import math
import os
import re
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raum import Sicht, kanten, sub, skal, norm   # noqa: E402

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
PRAEFIX = 's4-1-lp-'
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
FEHLT = []
ANKER = []       # (Clip, Szene, Anker, Nr., gehörtes Wort, Sekunde) — mit ANKER=1 in der Umgebung ausgegeben


def rad(w):
    return math.radians(w)


def r3(p):
    return [round(p[0], 3), round(p[1], 3)]


def pol(m, r, w):
    return (m[0] + r * math.cos(rad(w)), m[1] + r * math.sin(rad(w)))


def richtung(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360


# ---------------------------------------------------------------- Zeiten auf den Ton (wie Leitprogramm Modellieren)
SPRECH = {}


def passt(wort, gehoert):
    g = re.sub(r'[^\wäöü]', '', gehoert.lower())
    w_ = wort.lower()
    if not g:
        return False
    if g.startswith(w_) or (len(w_) >= 6 and w_ in g):
        return True
    return (len(w_) >= 5 and w_[0] == g[0] and abs(len(w_) - len(g)) <= 3
            and difflib.SequenceMatcher(None, w_, g).ratio() >= 0.7)


def wann(clip_, szene, wort, nr=1, dazu=0.0):
    """Sekunde ab Szenenbeginn, zu der `wort` zum nr-ten Mal beginnt (Wortzeiten von faster-whisper,
    wortzeiten.py). Ohne Messung geschätzt aus der Lage des Wortes im Sprechertext."""
    w = WZ.get(clip_.replace(PRAEFIX, ''), {}).get(szene)
    text = SPRECH.get((clip_, szene), '')
    if w and w.get('sprecher') == text:
        k = 0
        for wt, a, e in w['woerter']:
            if passt(wort, wt):
                k += 1
                if k == nr:
                    ANKER.append((clip_.replace(PRAEFIX, ''), szene, wort, nr, wt.strip(), a))
                    return round(max(0.3, a + dazu), 2)
    FEHLT.append((clip_, szene, wort))
    if w and w.get('sprecher') == text and w['woerter']:
        # Whisper hat das Wort anders geschrieben (Zahlen als Ziffern): die Lage des Wortes im Sprechertext auf die
        # gemessenen Wörter übertragen.
        ws = text.split()
        k, idx = 0, None
        for i, t in enumerate(ws):
            if re.sub(r'[^\wäöü]', '', t.lower()).startswith(wort.lower()):
                k += 1
                if k == nr:
                    idx = i
                    break
        if idx is not None:
            j = min(len(w['woerter']) - 1, round(idx / len(ws) * len(w['woerter'])))
            return round(max(0.3, w['woerter'][j][1] + dazu), 2)
    pos, k = -1, 0
    for m in re.finditer(r'(?<!\w)' + re.escape(wort), text, re.I):
        k += 1
        if k == nr:
            pos = m.start()
            break
    d = len(text.split()) / 2.5 + 1.0
    return round(max(0.3, 0.4 + max(0, pos) / max(1, len(text)) * (d - 1.0) + dazu), 2)


def zeiten(clip_, szenen):
    """Ersetzt `ein`/`aus` und Zeiten von `bewegung`/`parameter` der Form «@wort», «@wort#2», «@wort+0.3»
    oder «@wort-0.3» durch Sekunden."""
    def los(sname, v):
        if isinstance(v, str) and v.startswith('@'):
            m = re.match(r'@([^#+\-]+)(?:#(\d+))?(?:([+\-])([\d.]+))?$', v)
            dazu = float(m.group(4) or 0) * (-1 if m.group(3) == '-' else 1)
            return wann(clip_, sname, m.group(1), int(m.group(2) or 1), dazu)
        return v
    for q in szenen:
        SPRECH[(clip_, q['name'])] = q['sprecher']
    for q in szenen:
        for el in q['elemente']:
            for z in ('ein', 'aus'):
                if z in el:
                    el[z] = los(q['name'], el[z])
            for art in ('figuren', 'punkte'):
                for k in el.get(art) or []:
                    for z in ('ein', 'aus'):
                        if z in k:
                            k[z] = los(q['name'], k[z])
                    for zf in ('bewegung', 'parameter'):
                        if zf in k:
                            k[zf] = [[los(q['name'], b[0])] + b[1:] for b in k[zf]]


# ---------------------------------------------------------------- Fenster und Figuren
def geo(x0, y0, span):
    return dict(xbereich=[x0, x0 + span], ybereich=[y0, y0 + span], achsen=False)


def V(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def S(a, b, farbe=2, gest=False, dicke=4, **kw):
    d = dict(art='strecke', von=r3(a), bis=r3(b), farbe=farbe, dicke=dicke, **kw)
    if gest:
        d['gestrichelt'] = True
    return d


def T(x, y, text, farbe=5, anker='middle', g=30, kursiv=True, **kw):
    return dict(art='text', bei=[round(x, 3), round(y, 3)], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def RW(p, r1, r2, farbe=5, **kw):
    return dict(art='rechts', bei=r3(p), r1=round(r1, 2), r2=round(r2, 2), farbe=farbe, **kw)


def WI(p, w0, w1, farbe=2, r=44, **kw):
    return dict(art='winkel', bei=r3(p), von=round(w0, 2), bis=round(w1, 2), farbe=farbe, r_px=r, **kw)


def KR(m, r, farbe=1, fu=0.0, dicke=4, **kw):
    return dict(art='kreis', m=r3(m), r=round(r, 3), farbe=farbe, fuellung=fu, dicke=dicke, **kw)


def SEK(m, r, w0, w1, farbe=3, fu=0.25, dicke=3, **kw):
    return dict(art='sektor', m=r3(m), r=round(r, 3), von=round(w0, 2), bis=round(w1, 2), farbe=farbe, fuellung=fu, dicke=dicke, **kw)


def BOG(m, r, w0, w1, farbe=2, dicke=8, **kw):
    return dict(art='bogen', m=r3(m), r=round(r, 3), von=round(w0, 2), bis=round(w1, 2), farbe=farbe, dicke=dicke, **kw)


def PKT(p, farbe=5, r=0.12, **kw):
    """Punkt als kleiner gefüllter Kreis (in Fenstereinheiten)."""
    return dict(art='kreis', m=r3(p), r=r, farbe=farbe, fuellung=1, dicke=2, **kw)


def SEG(m, r, w0, w1, farbe=3, fu=0.45, dicke=3, n=40, **kw):
    """Segment: Vieleck aus den Bogenpunkten von w0 bis w1, durch die Sehne geschlossen."""
    return V([pol(m, r, w0 + (w1 - w0) * k / n) for k in range(n + 1)], farbe, fu, dicke=dicke, **kw)


def mit(fg, **kw):
    d = dict(fg)
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def graf(W, figuren=(), punkte=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=[], geraden=[], punkte=list(punkte), figuren=list(figuren), pfeile=True, tippbar=True, **W)
    g.update(kw)
    return g


def weich(q):
    return q * q * (3 - 2 * q)


def dicht(t0, t1, felder, schritt=0.05):
    """Stützpunkte alle 0.05 s für Bewegungen, die nicht linear in den Feldern sind (starre Drehung und
    Verschiebung eines Sektors). felder(u) mit u = 0 … 1, weich."""
    n_ = max(1, int(round((t1 - t0) / schritt)))
    return [[round(t0 + (t1 - t0) * i / n_, 3), felder(weich(i / n_))] for i in range(n_ + 1)]


# ---------------------------------------------------------------- Text und Szenen
def f(t, y, g=50, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def kette(ansatz, erg, y, g, ein, ein2, aus=None, x=LX):
    """Rechenkette in zwei Schritten (HOWTO §15: Glied um Glied zum Wort): zuerst der Ansatz — das Ergebnis steht als
    unsichtbarer Platzhalter da, damit nichts verrutscht —, beim Ergebniswort (ein2) löst die ganze Zeile sie ab."""
    if aus is None:
        aus = ein2 + '+0.3' if isinstance(ein2, str) else ein2 + 0.3
    return [dict(typ='formel', text=ansatz + r'\phantom{' + erg + '}', x=x, y=y, groesse=g, ein=ein, aus=aus),
            dict(typ='formel', text=ansatz + erg, x=x, y=y, groesse=g, ein=ein2, anim='fade')]


def n(t, y, farbe='blau', g=44, ein=2.4):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)


def titel(t, y=280, g=86):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    flach = []
    for e in el:                      # kette() liefert zwei Elemente
        flach.extend(e if isinstance(e, list) else [e])
    return dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=flach)


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, k=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie in den Vorbildern). k legt die
    Drehung fest, wo der Zufall in einem Clip alle richtigen Antworten an dieselbe Stelle gelegt hätte."""
    if k is None:
        k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt)
    dreh = lambda i: (i - k) % len(opt)
    opt = [opt[(i + k) % len(opt)] for i in range(len(opt))]
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': opt,
         'richtig': dreh(richtig), 'rueck': {str(dreh(i)): v for i, v in rueck.items()}}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(dreh(i)): v for i, v in rueck_sprich.items()}
    return d


def klick(szene, text, ziel, richtig_text, fallen, falsch_text, sprich=None, falsch_sprich=None, tol=0.8, bei=0.3):
    # Ohne "eingabe": Die Figuren stehen ohne Achsen (wie in der Planimetrie).
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    return d


JETZT_DU = sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|im Arbeitsbereich unter dem Clip|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


def clip(name, folge, titel_, kurz, schlag, szenen, fragen=None, art='Einfuehrungsclip'):
    dname = PRAEFIX + name
    zeiten(dname, szenen)
    alt = R + 'clips/' + dname + '.json'
    if os.path.exists(alt):
        # dauer nach Szenenname retten: build-clip-ton.py --szenen braucht die Planung der bisherigen Spur. Eine Szene mit
        # neuem Sprechertext behält ihre alte dauer, bis sie neu vertont ist (Hinweis unten).
        frueher = {q['name']: (q.get('sprecher'), q.get('dauer')) for q in json.load(open(alt))['szenen']}
        for k, q in enumerate(szenen):
            spr, d_ = frueher.get(q['name'], (None, None))
            if d_:
                q['dauer'] = d_
            if spr is not None and spr != q['sprecher']:
                print('  neu zu vertonen:', dname, 'Szene', k + 1, q['name'])
    d = {'titel': titel_, 'dateiname': dname, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Stereometrie · Grundlagen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-26',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Raumgeometrie sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms raumgeometrie-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')



# ---------------------------------------------------------------- Raumbilder (raum.py)
W = geo(0, 0, 10)


def quader(a, b, c, zentriert=True):
    """Quader ABCDEFGH: Boden ABCD (A vorn links, B vorn rechts, C hinten rechts, D hinten links), E über A."""
    x, y, z = (-a / 2, -b / 2, -c / 2) if zentriert else (0, 0, 0)
    P = {'A': (x, y, z), 'B': (x + a, y, z), 'C': (x + a, y + b, z), 'D': (x, y + b, z),
         'E': (x, y, z + c), 'F': (x + a, y, z + c), 'G': (x + a, y + b, z + c), 'H': (x, y + b, z + c)}
    return P, ['ADCB', 'EFGH', 'ABFE', 'BCGF', 'CDHG', 'DAEH']


def pyramide(a, h):
    """Gerade quadratische Pyramide ABCDS, zentriert; M Mittelpunkt der Grundfläche, N Mitte von BC."""
    r, u = a / 2, -h / 2
    P = {'A': (-r, -r, u), 'B': (r, -r, u), 'C': (r, r, u), 'D': (-r, r, u), 'S': (0, 0, u + h)}
    return P, ['ADCB', 'ABS', 'BCS', 'CDS', 'DAS'], {'M': (0, 0, u), 'N': (r, 0, u)}


def kantenliste(P, FL, sicht):
    namen = list(P)
    V_ = [P[k] for k in namen]
    F_ = [[namen.index(c) for c in f] for f in FL]
    return [(namen[i], namen[j], s) for i, j, s in kanten(V_, F_, sicht)]


def kant(P, FL, sicht, farbe=1, dicke=4, ein=None, je=None, **kw):
    """Kanten des Körpers: sichtbare ausgezogen, verdeckte gestrichelt und dünner. je: {'AB': ein, …} für Kanten, die zu
    einem eigenen Zeitpunkt erscheinen (Schlüssel alphabetisch)."""
    aus = []
    for u, v, s in kantenliste(P, FL, sicht):
        merk(sicht, [tuple(P[u]), tuple(P[v])], [(tuple(P[u]), tuple(P[v]))])
        e = (je or {}).get(u + v, ein)
        aus.append(mit(S(sicht.p(P[u]), sicht.p(P[v]), farbe, gest=not s, dicke=dicke if s else max(2, dicke - 2), **kw), ein=e))
    return aus


def schwer(P, sicht):
    q = [sicht.p(v) for k, v in P.items() if k in 'ABCDEFGHS']
    return (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))


BILDREG = {}                                        # Bildregel: je Sicht die Ecken und die gezeichneten Strecken (im Raum)


def merk(sicht, ecken_=(), strecken=()):
    r_ = BILDREG.setdefault(id(sicht), [sicht, [], []])
    r_[1].extend(e for e in ecken_ if e not in r_[1])
    r_[2].extend(strecken)


def ecken(P, sicht, namen=None, g=28, ab=0.42, farbe=5, je=None, zusatz=None, weit=None, **kw):
    """Eckennamen, vom Schwerpunkt des Bildes weg nach aussen gesetzt. weit: {'F': (dx, dy)} verschiebt einen Namen, der
    sonst unter einer dicken Linie läge."""
    m = schwer(P, sicht)
    alle = dict(P)
    alle.update(zusatz or {})
    aus = []
    merk(sicht, [tuple(alle[k]) for k in (namen or list(P))])
    for k in (namen or list(P)):
        q = sicht.p(alle[k])
        u = (q[0] - m[0], q[1] - m[1])
        l_ = math.hypot(*u) or 1
        dx, dy = (weit or {}).get(k, (0, 0))
        aus.append(mit(T(q[0] + ab * u[0] / l_ + dx, q[1] + ab * u[1] / l_ - 0.14 + dy, k, farbe, 'middle', g, False, **kw), ein=(je or {}).get(k)))
    return aus


def str3(sicht, a, b, farbe=2, **kw):
    merk(sicht, (), [(tuple(a), tuple(b))])
    return S(sicht.p(a), sicht.p(b), farbe, **kw)


def fl3(sicht, pkte, farbe=2, fu=0.22, **kw):
    return V([sicht.p(p) for p in pkte], farbe, fu, **kw)


def einh3(u):
    n_ = norm(u)
    return tuple(k / n_ for k in u)


def plus3(p, u, s, v=None, t=0):
    return tuple(p[k] + s * u[k] + (t * v[k] if v else 0) for k in range(3))


def rw3(sicht, p, x, y, q=0.5, farbe=5, dicke=3, **kw):
    """Zeichen für den rechten Winkel bei p zwischen den Richtungen zu x und y (im Raum: im Bild ein Parallelogramm)."""
    u, v = einh3(sub(x, p)), einh3(sub(y, p))
    return [S(sicht.p(plus3(p, u, q)), sicht.p(plus3(p, u, q, v, q)), farbe, dicke=dicke, **kw),
            S(sicht.p(plus3(p, u, q, v, q)), sicht.p(plus3(p, v, q)), farbe, dicke=dicke, **kw)]


def wi3(sicht, p, x, y, r=1.2, farbe=2, fu=0.35, text=None, tr=None, g=30, **kw):
    """Winkel im Raum bei p zwischen den Richtungen zu x und y: gefüllter Sektor in der Ebene der Schenkel."""
    u, v = einh3(sub(x, p)), einh3(sub(y, p))
    w = math.acos(max(-1, min(1, skal(u, v))))
    e2 = einh3(tuple(v[k] - math.cos(w) * u[k] for k in range(3)))
    pts = [sicht.p(p)] + [sicht.p(plus3(p, u, r * math.cos(w * i / 14), e2, r * math.sin(w * i / 14))) for i in range(15)]
    aus = [V(pts, farbe, fu, dicke=2, **kw)]
    if text:
        q = sicht.p(plus3(p, u, (tr or r * 1.55) * math.cos(w / 2), e2, (tr or r * 1.55) * math.sin(w / 2)))
        aus.append(T(q[0], q[1] - 0.14, text, farbe, 'middle', g, True, **kw))
    return aus


def mitein(liste, ein=None, aus=None):
    return [mit(x, ein=ein, aus=aus) for x in liste]


def seg(sicht, a, b):
    """Klickziel: Strecke im Bild."""
    return [r3(sicht.p(a)), r3(sicht.p(b))]


FALSCH = 'Nicht ganz. Grün siehst du die gesuchte Strecke.'

# ════════════════════════════════════════════════ Kapitel 1 · Einführung: Schrägbild und Netz
# Quader 6 × 4 × 3 cm, Schrägbild α = 45°, q = 1/2; 1 cm = 1 Fenstereinheit; A liegt bei (1.2 | 3).
SB = Sicht('schraeg', al=45, q=0.5, ox=1.2, oy=3.0, k=1.0)
P1, F1 = quader(6, 4, 3, False)
VORN = {'AB': None, 'AE': None, 'BF': None, 'EF': None}
p1 = {k: SB.p(v) for k, v in P1.items()}


def front(ein=None, farbe=1):
    return [mit(V([p1['A'], p1['B'], p1['F'], p1['E']], farbe, 0.10), ein=ein)]


def tiefen(ein=None, farbe=1, dicke=4):
    return [mit(S(p1[u], p1[v], farbe, gest=(u == 'D'), dicke=dicke if u != 'D' else 2), ein=ein) for u, v in (('B', 'C'), ('F', 'G'), ('E', 'H'), ('D', 'A'))]


def hinten(ein=None, ein_verdeckt=None):
    return [mit(S(p1['C'], p1['G'], 1), ein=ein), mit(S(p1['G'], p1['H'], 1), ein=ein),
            mit(S(p1['D'], p1['C'], 1, gest=True, dicke=2), ein=ein_verdeckt or ein), mit(S(p1['D'], p1['H'], 1, gest=True, dicke=2), ein=ein_verdeckt or ein)]


MASS1 = [T(4.2, 2.45, '6 cm', 5, 'middle', 28, False), T(0.95, 4.35, '3 cm', 5, 'end', 28, False)]
# Netz: Front 6 × 3 in der Mitte, Deckfläche und Boden (6 × 4) darüber und darunter, Seiten (4 × 3) links und rechts,
# Rückwand über der Deckfläche. Massstab 0.6; Front unten links bei (2.6 | 3.0).
NK, NX, NY = 0.6, 2.6, 3.0


def nr(x0, y0, b, h):
    return [(NX + NK * x0, NY + NK * y0), (NX + NK * (x0 + b), NY + NK * y0), (NX + NK * (x0 + b), NY + NK * (y0 + h)), (NX + NK * x0, NY + NK * (y0 + h))]


def klapp(von, nach, t0, t1, farbe=1):
    """Fläche, die aus einer Kante (flach zusammengelegt) in ihre Lage im Netz klappt."""
    return mit(V(von, farbe, 0.12), ein=t0, bewegung=[[t0, {}], [t1, {'punkte': [r3(p) for p in nach]}]])


NETZ_FRONT = nr(0, 0, 6, 3)
clip('schraegbild', 1, 'Raumgeometrie sehen: Schrägbild und Netz',
     'Wie ein Quader aufs Blatt kommt: Die Front erscheint in wahrer Grösse, die Tiefe schräg unter dem Winkel α und mit dem '
     'Faktor q verkürzt. Was in die Tiefe läuft, zeigt das Bild verzerrt — gerechnet wird mit den wahren Massen. Dazu das Netz.',
     ['Schrägbild', 'Netz', 'Verkürzungsfaktor', 'Quader', 'wahre Länge', 'Tiefenkante'], [
         sz('Drei Richtungen',
            'Ein Quader hat drei Richtungen: Breite, Höhe und Tiefe. Das Blatt hat nur zwei. Ein Schrägbild löst das so: '
            'Die Frontfläche kommt unverändert aufs Blatt. Nur die Tiefe wird schräg gezeichnet.',
            n('Körper: Breite, Höhe, Tiefe', 300, 'blau', 46, ein='@drei'),
            n('Blatt: nur zwei Richtungen', 400, 'blau', 46, ein='@Blatt'),
            n('Front unverändert,|Tiefe schräg', 540, 'orange', 46, ein='@Frontfläche'),
            graf(W, front('@Frontfläche') + tiefen('@Nur#2') + hinten('@schräg'), ein=0.3)),
         sz('Front',
            'Dieser Quader ist sechs Zentimeter breit, vier Zentimeter tief und drei Zentimeter hoch. Die Front zeichnest du in '
            'wahrer Grösse: sechs Zentimeter breit, drei Zentimeter hoch. Längen und Winkel stimmen hier.',
            f(r'6\,\text{cm} \times 4\,\text{cm} \times 3\,\text{cm}', 290, 48, ein=0.6),
            n('Front: wahre Grösse', 420, 'blau', 46, ein='@wahrer'),
            n('Längen und Winkel stimmen', 520, 'gruen', 46, ein='@Längen'),
            graf(W, front(0.3) + [mit(x, ein='@wahrer') for x in MASS1], ein=0.3)),
         sz('Tiefe',
            'Die Tiefenkanten laufen unter dem Winkel Alpha nach hinten, üblich sind fünfundvierzig Grad. Und sie werden '
            'verkürzt, mit dem Faktor q. Üblich ist ein Halb: Aus vier Zentimetern Tiefe werden im Bild zwei Zentimeter.',
            f(r'\fb{\alpha = 45^\circ}', 290, 50, ein='@fünfundvierzig'),
            f(r'\text{Bildlänge} = q \cdot \text{wahre Länge}', 400, 44, ein='@Faktor'),
            kette(r'4\,\text{cm} \cdot \tfrac{1}{2}', r' = \fc{2\,\text{cm}}', 530, 50, '@Halb', '@zwei'),
            graf(W, front() + MASS1 + [mit(S(p1['B'], (p1['B'][0] + 1.9, p1['B'][1]), 5, gest=True, dicke=2), ein='@Winkel')]
                 + [mit(S(p1['B'], p1['B'], 2, dicke=6), ein='@Tiefenkanten', bewegung=[['@Tiefenkanten', {}], ['@Tiefenkanten+1.2', {'bis': r3(p1['C'])}]])]
                 + [mit(x, ein='@Winkel') for x in [WI(p1['B'], 0, 45, 2, 50), T(p1['B'][0] + 1.05, p1['B'][1] + 0.22, 'α', 2, 'middle', 30)]]
                 + [mit(T(8.25, 3.55, '2 cm', 3, 'start', 28, False), ein='@zwei')]
                 + [mit(S(p1[u], p1[v], 1), ein='@verkürzt') for u, v in (('F', 'G'), ('E', 'H'))], ein=0.3)),
         sz('Rückwand',
            'Jetzt die Rückwand: Sie ist wieder ein Rechteck in wahrer Grösse. Was am Quader parallel ist, bleibt im Bild '
            'parallel. Kanten, die man nicht sieht, werden gestrichelt.',
            n('Rückwand: wahre Grösse', 300, 'blau', 46, ein='@Rückwand'),
            n('parallel bleibt parallel', 410, 'blau', 46, ein='@parallel'),
            n('verdeckte Kanten: gestrichelt', 520, 'blau', 46, ein='@gestrichelt'),
            graf(W, front() + [S(p1[u], p1[v], 1) for u, v in (('B', 'C'), ('F', 'G'), ('E', 'H'))]
                 + [mit(S(p1['C'], p1['G'], 1), ein='@Rückwand'), mit(S(p1['G'], p1['H'], 1), ein='@Rückwand')]
                 + [mit(S(p1[u], p1[v], 1, gest=True, dicke=2), ein='@gestrichelt') for u, v in (('D', 'A'), ('D', 'C'), ('D', 'H'))]
                 + ecken(P1, SB, je={'D': '@gestrichelt', 'C': '@Rückwand', 'G': '@Rückwand', 'H': '@Rückwand'}), ein=0.3)),
         sz('Verzerrt',
            'Aber Vorsicht: Der Boden ist ein Rechteck, im Bild sieht er aus wie ein Parallelogramm. Der rechte Winkel bei B '
            'erscheint als hundertfünfunddreissig Grad. Und die Bodendiagonale von A nach C? Im Bild misst sie rund siebeneinhalb '
            'Zentimeter. In Wirklichkeit sind es Wurzel aus sechs Quadrat plus vier Quadrat, rund sieben Komma zwei eins '
            'Zentimeter. Was in die Tiefe läuft, wird gerechnet, nicht gemessen.',
            f(r'\angle ABC\!: \text{ im Bild } \fd{135^\circ}, \text{ wahr } \fc{90^\circ}', 280, 42, ein='@hundertfünfunddreissig'),
            f(r'\overline{AC}\!: \text{ im Bild} \approx \fd{7.5\,\text{cm}}', 390, 42, ein='@misst'),
            kette(r'\overline{AC} = \sqrt{6^2 + 4^2}', r' \approx \fc{7.21\,\text{cm}}', 490, 42, '@Wirklichkeit', '@rund#2'),
            n('in die Tiefe: rechnen, nicht messen', 620, 'rot', 42, ein='@gerechnet'),
            graf(W, kant(P1, F1, SB) + ecken(P1, SB)
                 + [mit(V([p1['A'], p1['B'], p1['C'], p1['D']], 2, 0.25, dicke=3), ein='@Boden'),
                    mit(WI(p1['B'], 45, 180, 4, 44), ein='@rechte#2'),
                    mit(S(p1['A'], p1['C'], 2, dicke=5), ein='@Bodendiagonale')], ein=0.3)),
         sz('Netz',
            'Ein Netz zeigt den Körper auf eine andere Art flach: Die Oberfläche wird aufgeschnitten und in die Ebene geklappt. '
            'Im Netz hat jede Fläche ihre wahre Grösse. Beim Quader sind es sechs Rechtecke, je zwei davon gleich.',
            n('Netz: aufgeschnitten|und flach geklappt', 300, 'blau', 46, ein='@aufgeschnitten'),
            n('jede Fläche in wahrer Grösse', 470, 'gruen', 44, ein='@wahre'),
            n('Quader: sechs Rechtecke', 570, 'blau', 44, ein='@sechs'),
            graf(W, [V(NETZ_FRONT, 1, 0.12),
                     klapp([NETZ_FRONT[3], NETZ_FRONT[2], NETZ_FRONT[2], NETZ_FRONT[3]], nr(0, 3, 6, 4), '@aufgeschnitten', '@aufgeschnitten+1.2'),
                     klapp([NETZ_FRONT[0], NETZ_FRONT[1], NETZ_FRONT[1], NETZ_FRONT[0]], nr(0, -4, 6, 4), '@aufgeschnitten+0.3', '@aufgeschnitten+1.5'),
                     klapp([NETZ_FRONT[0], NETZ_FRONT[0], NETZ_FRONT[3], NETZ_FRONT[3]], nr(-4, 0, 4, 3), '@geklappt', '@geklappt+1.2'),
                     klapp([NETZ_FRONT[1], NETZ_FRONT[1], NETZ_FRONT[2], NETZ_FRONT[2]], nr(6, 0, 4, 3), '@geklappt+0.3', '@geklappt+1.5'),
                     klapp([nr(0, 3, 6, 4)[3], nr(0, 3, 6, 4)[2], nr(0, 3, 6, 4)[2], nr(0, 3, 6, 4)[3]], nr(0, 7, 6, 3), '@Netz#2', '@Netz#2+1.2'),
                     T(NX + 1.8, NY + 0.75, 'Front', 5, 'middle', 26, False),
                     mit(T(NX + 1.8, NY + 2.85, 'Deckfläche', 5, 'middle', 26, False), ein='@geklappt'),
                     mit(T(NX + 1.8, NY - 1.35, 'Boden', 5, 'middle', 26, False), ein='@geklappt'),
                     mit(T(NX + 1.8, NY + 4.95, 'Rückwand', 5, 'middle', 26, False), ein='@jede')], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Längen und Winkel stimmen im Schrägbild nur dort sicher, wo sie parallel zur Bildebene liegen. '
            'Alles andere rechnest du aus den wahren Massen, du misst es nie. Was parallel ist, bleibt aber auch im Bild parallel.',
            titel('Zum Mitnehmen', 250, 76),
            n('parallel zur Bildebene: wahre Grösse|alles andere: rechnen, nie messen|parallel bleibt parallel', 380, 'blau', 44, ein=1.0)),
         JETZT_DU])

# Ab hier ohne Karoraster: Die senkrechte Parallelprojektion hat keinen Massstab, der zum Raster passt.
_graf = graf


def graf(W, figuren=(), punkte=(), ein=0.05, **kw):   # noqa: F811
    kw.setdefault('raster', False)
    return _graf(W, figuren, punkte, ein, **kw)


# ════════════════════════════════════════════════ Kapitel 1 · Kontrollfragen
# F2: Würfel 4 × 4 × 4 im Schrägbild (45°, 1/2), A bei (2.2 | 2.6), Massstab 1.1: AB (Front, wahr), FG (Tiefe), EG (schief).
# Ziel AB hat mit keiner Falle eine Ecke gemeinsam (Abstand 4.4 E): Ein Tipp nahe F oder E zählt nie als Treffer.
SBW = Sicht('schraeg', al=45, q=0.5, ox=2.2, oy=2.6, k=1.1)
PW, FW = quader(4, 4, 4, False)
pw = {k: SBW.p(v) for k, v in PW.items()}
clip('kontrolle-schraegbild', 2, 'Raumgeometrie sehen: Kontrollfragen zum Schrägbild',
     'Vier Fragen: eine Tiefenkante verkürzen, die Strecke in wahrer Länge antippen, ein Winkel im Bild und am Körper, '
     'und was ein Netz zeigt.',
     ['Schrägbild', 'Netz', 'wahre Länge', 'Verkürzungsfaktor', 'Kontrollfragen'], [
         sz('Frage 1',
            'Tiefenkanten werden mit q multipliziert. Acht Zentimeter mal ein Halb sind vier Zentimeter.',
            f(r'8\,\text{cm} \cdot \tfrac{1}{2} = \fc{4\,\text{cm}}', 300, 52, ein=1.0)),
         sz('Frage 2',
            'Die vordere untere Kante liegt in der Frontfläche, parallel zur Bildebene: Das Bild zeigt sie in wahrer Länge. '
            'Die Kante nach hinten ist verkürzt. Die Diagonale der Deckfläche liegt nicht parallel zur Bildebene: '
            'Auf ihre Länge im Bild ist kein Verlass.',
            n('parallel zur Bildebene:|wahre Länge', 300, 'gruen', 46, ein=1.0),
            graf(W, kant(PW, FW, SBW) + ecken(PW, SBW, weit={'F': (0.3, -0.3)})
                 + [S(pw['A'], pw['B'], 2, dicke=6), S(pw['F'], pw['G'], 2, dicke=6), S(pw['E'], pw['G'], 2, dicke=6)], ein=0.05),
            graf(W, [S(pw['A'], pw['B'], 3, dicke=8)], ein=1.0, raster=False)),
         sz('Frage 3',
            'Der Boden eines Quaders ist ein Rechteck. Am Körper misst der Winkel neunzig Grad. Die fünfundvierzig Grad '
            'gehören nur zum Bild.',
            f(r'\text{im Bild } 45^\circ, \text{ am Körper } \fc{90^\circ}', 300, 46, ein=1.0)),
         sz('Frage 4',
            'Im Netz liegt jede Fläche flach in der Zeichenebene. Darum erscheint jede in wahrer Grösse, und keine fehlt.',
            n('Netz: jede Fläche|in wahrer Grösse', 300, 'gruen', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Frag bei jeder Strecke im Schrägbild zuerst, ob sie parallel zur Bildebene liegt oder in die Tiefe läuft.',
            titel('Zum Mitnehmen', 250, 76),
            n('parallel zur Bildebene: sicher wahr|sonst: rechnen, nicht messen', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'Ein Quader ist 8 cm tief. Wie lang zeichnest du eine Tiefenkante im Schrägbild mit q = ½?',
              ['4 cm', '8 cm', '16 cm'], 0,
              {0: 'Ja.', 1: 'Das ist die wahre Länge. Was geschieht im Schrägbild mit der Tiefe?', 2: 'Die Tiefenkante wird im Bild kürzer, nicht länger.'},
              sprich='Ein Quader ist acht Zentimeter tief. Wie lang zeichnest du eine Tiefenkante im Schrägbild mit q gleich ein Halb?',
              rueck_sprich={1: 'Das ist die wahre Länge. Was geschieht im Schrägbild mit der Tiefe?', 2: 'Die Tiefenkante wird im Bild kürzer, nicht länger.'}),
         klick('Frage 2', 'Schrägbild eines Würfels. Tipp die orange Strecke an, die das Bild sicher in wahrer Länge zeigt.', [r3(pw['A']), r3(pw['B'])],
               'Getroffen: Sie liegt in der Frontfläche.',
               [{'bei': [r3(pw['F']), r3(pw['G'])], 'text': 'Diese Kante läuft in die Tiefe: Das Bild zeigt sie verkürzt.',
                 'sprich': 'Diese Kante läuft in die Tiefe: Das Bild zeigt sie verkürzt.'},
                {'bei': [r3(pw['E']), r3(pw['G'])], 'text': 'Diese Diagonale liegt nicht parallel zur Bildebene: Auf ihre Länge im Bild ist kein Verlass.',
                 'sprich': 'Diese Diagonale liegt nicht parallel zur Bildebene: Auf ihre Länge im Bild ist kein Verlass.'}],
               FALSCH, sprich='Schrägbild eines Würfels. Tipp die orange Strecke an, die das Bild sicher in wahrer Länge zeigt.', tol=0.8),
         wahl('Frage 3', 'Im Schrägbild eines Quaders misst der Winkel ∠BAD 45°. Wie gross ist er am Körper?',
              ['135°', '90°', '45°'], 1,
              {1: 'Ja.', 2: 'Das ist der Winkel im Bild. Welche Form hat der Boden eines Quaders?', 0: 'Auch das ist ein Winkel des Bildes. Welche Form hat der Boden eines Quaders?'},
              sprich='Im Schrägbild eines Quaders misst der Winkel zwischen den Bodenkanten A B und A D fünfundvierzig Grad. Wie gross ist er am Körper?',
              rueck_sprich={2: 'Das ist der Winkel im Bild. Welche Form hat der Boden eines Quaders?', 0: 'Auch das ist ein Winkel des Bildes. Welche Form hat der Boden eines Quaders?'}, k=0),
         wahl('Frage 4', 'Was gilt für das Netz eines Körpers?',
              ['alle Flächen in wahrer Grösse', 'verdeckte Flächen fehlen', 'Tiefe verkürzt'], 0,
              {0: 'Ja.', 2: 'Verkürzt wird im Schrägbild, nicht im Netz.', 1: 'Das Netz breitet die ganze Oberfläche aus.'},
              sprich='Was gilt für das Netz eines Körpers?',
              rueck_sprich={2: 'Verkürzt wird im Schrägbild, nicht im Netz.', 1: 'Das Netz breitet die ganze Oberfläche aus.'}, k=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung: Lagen im Raum
# Quader 7 × 5 × 4, zentriert, senkrechte Parallelprojektion (el = 20°), Massstab 0.85, Mitte (5 | 5.2); Ansicht 25° (bei 40° läge AG im Bild genau über D und F).
K2 = 0.85
S2 = Sicht('ortho', 25, 20, ox=5, oy=5.2, k=K2)
P2, F2 = quader(7, 5, 4)
KOERPER2 = kant(P2, F2, S2) + ecken(P2, S2)


def L2(a, b, farbe=2, dicke=7, **kw):
    return str3(S2, P2[a], P2[b], farbe, dicke=dicke, **kw)


# drehender Quader: Ansicht w von 25° auf 65° (verdeckte Kanten bleiben dieselben: AD, CD, DH)
DREH2 = [[0.3, {'w': 25}], ['@dreht', {'w': 25}], ['@dreht+3.2', {'w': 65}]]


def dreh_s(a, b, farbe=1, dicke=4, gest=False, **kw):
    d = dict(art='strecke', von=S2.pf(a), bis=S2.pf(b), farbe=farbe, dicke=dicke, parameter=DREH2, **kw)
    if gest:
        d['gestrichelt'] = True
    return d


def dreh_koerper():
    aus = [dreh_s(P2[u], P2[v], 1, 4 if s else 2, not s) for u, v, s in kantenliste(P2, F2, S2)]
    # Eckennamen: knapp ausserhalb der Ecke (Punkt um 8 % vom Mittelpunkt weggeschoben)
    for k, (dx, dy) in {'A': (-0.38, -0.14), 'B': (0.0, -0.6), 'C': (0.4, -0.3), 'F': (0.32, 0.12)}.items():
        fx, fy = S2.pf(P2[k])
        aus.append(dict(art='text', bei=['%s%+.2f' % (fx, dx), '%s%+.2f' % (fy, dy)], text=k, farbe=5, anker='middle', groesse=28, kursiv=False, parameter=DREH2))
    return aus


def kreuzung(az):
    """Bildpunkt, in dem sich AC und BF im Bild kreuzen."""
    s_ = Sicht('ortho', az, 20, ox=5, oy=5.2, k=K2)
    a, c, b, f_ = (s_.p(P2[k]) for k in 'ACBF')
    t = (b[0] - a[0]) / (c[0] - a[0])          # BF steht im Bild senkrecht (x konstant)
    return (b[0], a[1] + t * (c[1] - a[1]))


clip('lagen', 3, 'Raumgeometrie sehen: Lagen im Raum',
     'Zwei Geraden im Raum sind schneidend, parallel oder windschief. Eine Kreuzung im Bild ist noch kein Schnittpunkt: Dreht '
     'sich der Quader, wandert sie. Dazu die Lagen von Gerade und Ebene und die Schnittgerade zweier Ebenen.',
     ['windschief', 'parallel', 'schneidend', 'Schnittgerade', 'Durchstosspunkt', 'Quader'], [
         sz('Drei Lagen',
            'In der Ebene gibt es für zwei verschiedene Geraden zwei Möglichkeiten: Sie schneiden sich, oder sie sind parallel. '
            'Im Raum kommt eine dritte dazu. Am Quader findest du alle drei.',
            n('in der Ebene:|schneidend oder parallel', 300, 'blau', 46, ein='@schneiden'),
            n('im Raum: eine dritte Lage', 480, 'orange', 46, ein='@dritte'),
            graf(W, kant(P2, F2, S2, je={'AB': 0.3, 'AE': 0.3, 'BF': 0.3, 'EF': 0.3}, ein='@Raum') + ecken(P2, S2, ein='@Quader'), ein=0.3)),
         sz('Schneidend und parallel',
            'Die Kante von A nach B und die Kante von B nach F treffen sich im Punkt B: Sie sind schneidend. '
            'Die Kante von A nach B und die Kante von H nach G haben dieselbe Richtung und keinen gemeinsamen Punkt: Sie sind parallel.',
            n('schneidend:|ein gemeinsamer Punkt', 300, 'orange', 46, ein='@schneidend'),
            n('parallel:|gleiche Richtung', 480, 'gruen', 46, ein='@parallel'),
            graf(W, KOERPER2 + [mit(L2('A', 'B', 5), ein=0.6), mit(L2('B', 'F', 2), ein='@treffen', aus='@dieselbe-1.5'),
                               mit(PKT(S2.p(P2['B']), 4, 0.16), ein='@schneidend', aus='@dieselbe-1.5'),
                               mit(L2('H', 'G', 3), ein='@dieselbe')], ein=0.3)),
         sz('Windschief',
            'Und die Kante von A nach B und die Kante von C nach G? Sie haben keinen gemeinsamen Punkt. Parallel sind sie auch '
            'nicht: Die eine läuft nach rechts, die andere nach oben. Solche Geraden heissen windschief. Es gibt keine Ebene, '
            'in der beide liegen.',
            n('kein gemeinsamer Punkt', 290, 'blau', 46, ein='@keinen'),
            n('nicht parallel', 390, 'blau', 46, ein='@Parallel'),
            n('windschief', 510, 'orange', 60, ein='@windschief'),
            n('keine gemeinsame Ebene', 630, 'blau', 42, ein='@keine#2'),
            graf(W, KOERPER2 + [mit(L2('A', 'B', 5), ein=0.5), mit(L2('C', 'G', 2), ein=0.9)], ein=0.3)),
         sz('Bild täuscht',
            'Vorsicht mit dem Bild. Hier kreuzen sich die Bodendiagonale von A nach C und die Kante von B nach F. Aber dreht sich '
            'der Quader, wandert die Kreuzung. Sie gehört zum Bild, nicht zum Körper. Die Diagonale liegt im Boden, die Kante '
            'trifft den Boden nur in B, und B liegt nicht auf der Diagonale. Die beiden sind windschief.',
            n('Kreuzung im Bild', 290, 'rot', 46, ein='@kreuzen'),
            n('sie wandert:|kein Punkt des Körpers', 390, 'rot', 44, ein='@wandert'),
            n('kein gemeinsamer Punkt,|nicht parallel: windschief', 580, 'orange', 44, ein='@windschief'),
            graf(W, dreh_koerper() + [dreh_s(P2['A'], P2['C'], 2, 7), dreh_s(P2['B'], P2['F'], 2, 7),
                                      mit(KR(kreuzung(25), 0.24, 4, 0.0, 4), ein='@kreuzen', aus='@dreht'),
                                      mit(KR(kreuzung(65), 0.24, 4, 0.0, 4), ein='@dreht+3.3')], ein=0.3)),
         sz('Gerade und Ebene',
            'Eine Gerade und eine Ebene haben ebenfalls drei Lagen. Die Diagonale von A nach C liegt in der Bodenebene. '
            'Die Diagonale von F nach H, oben in der Deckfläche, ist parallel zum Boden: kein gemeinsamer Punkt. '
            'Und die Raumdiagonale von A nach G durchstösst den Boden, im Punkt A.',
            n('liegt in der Ebene', 300, 'blau', 46, ein='@liegt'),
            n('parallel zur Ebene', 400, 'gruen', 46, ein='@parallel'),
            n('durchstösst die Ebene', 500, 'orange', 46, ein='@durchstösst'),
            graf(W, [fl3(S2, [P2[k] for k in 'ABCD'], 1, 0.22, dicke=1)] + KOERPER2
                 + [mit(L2('A', 'C', 1, 6), ein='@liegt'), mit(L2('F', 'H', 3, 6), ein='@Deckfläche'), mit(L2('A', 'G', 2, 6), ein='@Raumdiagonale'),
                    mit(PKT(S2.p(P2['A']), 2, 0.17), ein='@durchstösst')], ein=0.3)),
         sz('Zwei Ebenen',
            'Zwei Ebenen sind parallel, wie Boden und Deckfläche. Oder sie schneiden sich, und zwar in einer Geraden. '
            'Die schräge Ebene durch A, B, G und H schneidet den Boden in der Kante von A nach B. Das ist ihre Schnittgerade.',
            n('parallel', 300, 'blau', 46, ein='@parallel'),
            n('oder: Schnittgerade', 410, 'gruen', 46, ein='@Geraden'),
            graf(W, [fl3(S2, [P2[k] for k in 'ABCD'], 1, 0.22, dicke=1), mit(fl3(S2, [P2[k] for k in 'EFGH'], 1, 0.22, dicke=1), ein='@Deckfläche', aus='@schräge'),
                     mit(fl3(S2, [P2[k] for k in 'ABGH'], 2, 0.28, dicke=2), ein='@schräge')] + KOERPER2
                 + [mit(L2('A', 'B', 3, 8), ein='@Schnittgerade')], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Prüf zuerst die Richtung, dann den gemeinsamen Punkt. Gleiche Richtung heisst parallel. '
            'Ein gemeinsamer Punkt heisst schneidend. Weder noch heisst windschief.',
            titel('Zum Mitnehmen', 250, 76),
            n('gleiche Richtung: parallel|gemeinsamer Punkt: schneidend|weder noch: windschief', 380, 'blau', 46, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrollfragen
clip('kontrolle-lagen', 4, 'Raumgeometrie sehen: Kontrollfragen zu den Lagen',
     'Vier Fragen: zwei Kanten ohne gemeinsamen Punkt, die schneidende Kante antippen, eine Kante und eine Fläche, und was '
     'eine Kreuzung im Bild bedeutet.',
     ['windschief', 'parallel', 'schneidend', 'Gerade und Ebene', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die eine Kante läuft in die Tiefe, die andere nach oben: nicht parallel. Einen gemeinsamen Punkt haben sie auch '
            'nicht. Die beiden sind windschief.',
            n('nicht parallel,|kein gemeinsamer Punkt:|windschief', 300, 'orange', 46, ein=1.0),
            graf(W, kant(P2, F2, S2) + ecken(P2, S2, weit={'D': (-0.05, 0.5)}) + [L2('A', 'D', 5), L2('B', 'F', 2)], ein=0.05)),   # D über die dicke Linie AD gehoben
         sz('Frage 2',
            'Die Kante nach hinten beginnt im Punkt F, dem Endpunkt der dicken Kante: Die beiden schneiden sich. Die hintere '
            'untere Kante ist parallel, die Kante unten rechts windschief.',
            n('gemeinsamer Punkt @F@:|schneidend', 300, 'gruen', 46, ein=1.0),
            graf(W, KOERPER2 + [L2('E', 'F', 5), L2('F', 'G', 2, 6), L2('D', 'C', 2, 6), L2('B', 'C', 2, 6)], ein=0.05),
            graf(W, [L2('F', 'G', 3, 8), PKT(S2.p(P2['F']), 3, 0.17)], ein=1.0, raster=False)),
         sz('Frage 3',
            'Die Kante von C nach G steht hinten rechts, überall gleich weit von der Frontfläche entfernt. Sie hat keinen Punkt '
            'mit ihr gemeinsam: Sie ist parallel zur Frontfläche.',
            n('überall gleich weit entfernt:|parallel zur Ebene', 300, 'gruen', 46, ein=1.0),
            graf(W, [fl3(S2, [P2[k] for k in 'ABFE'], 1, 0.25, dicke=1)] + KOERPER2 + [L2('C', 'G', 5)], ein=0.05)),
         sz('Frage 4',
            'Eine Kreuzung im Bild sagt nichts. Das Bild legt Punkte aufeinander, die hintereinanderliegen. '
            'Entschieden wird am Körper: mit den Punkten und den Richtungen.',
            n('Kreuzung im Bild:|am Körper prüfen', 300, 'blau', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Im Raum ist nicht schneidend noch lange nicht parallel. Und was sich im Bild kreuzt, muss sich im Raum nicht treffen.',
            titel('Zum Mitnehmen', 250, 76),
            n('nicht schneidend ≠ parallel|Kreuzung im Bild ≠ Schnittpunkt', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'Quader ABCDEFGH. Wie liegen die Geraden AD (dunkel) und BF (orange) zueinander?',
              ['schneidend', 'parallel', 'windschief'], 2,
              {2: 'Ja.', 0: 'Welcher Punkt läge auf beiden Geraden?', 1: 'Vergleich die Richtungen der beiden Kanten am Körper.'},
              sprich='Quader A B C D E F G H. Wie liegen die dunkle Gerade A D und die orange Gerade B F zueinander?',
              rueck_sprich={0: 'Welcher Punkt läge auf beiden Geraden?', 1: 'Vergleich die Richtungen der beiden Kanten am Körper.'}),
         klick('Frage 2', 'Die dunkle Linie ist die Kante EF. Tipp die orange Kante an, die EF schneidet.', seg(S2, P2['F'], P2['G']),
               'Getroffen: Die beiden treffen sich in F.',
               [{'bei': seg(S2, P2['D'], P2['C']), 'text': 'Diese Kante hat dieselbe Richtung wie EF: parallel.',
                 'sprich': 'Diese Kante hat dieselbe Richtung wie E F: parallel.'},
                {'bei': seg(S2, P2['B'], P2['C']), 'text': 'Diese Kante hat keinen Punkt mit EF gemeinsam und eine andere Richtung: windschief.',
                 'sprich': 'Diese Kante hat keinen Punkt mit E F gemeinsam und eine andere Richtung: windschief.'}],
               FALSCH, sprich='Die dunkle Linie ist die Kante E F. Tipp die orange Kante an, die E F schneidet.', tol=0.7),
         wahl('Frage 3', 'Wie liegt die Kante CG (dunkel) zur getönten Frontfläche ABFE?',
              ['darin', 'durchstösst sie', 'parallel dazu'], 2,
              {2: 'Ja.', 0: 'Liegen C und G in der Frontfläche?', 1: 'Wo wäre der Durchstosspunkt?'},
              sprich='Wie liegt die dunkle Kante C G zur getönten Frontfläche?',
              rueck_sprich={0: 'Liegen C und G in der Frontfläche?', 1: 'Wo wäre der Durchstosspunkt?'}, k=0),
         wahl('Frage 4', 'Im Bild kreuzen sich zwei Linien. Was folgt daraus für die beiden Geraden im Raum?',
              ['noch nichts', 'schneidend', 'windschief'], 0,
              {0: 'Ja: Das wird am Körper geprüft.', 1: 'Denk an AC und BF aus dem Clip: Kreuzung im Bild, kein gemeinsamer Punkt.', 2: 'Nicht sicher: Auch Geraden, die sich schneiden, kreuzen sich im Bild.'},
              sprich='Im Bild kreuzen sich zwei Linien. Was folgt daraus für die beiden Geraden im Raum?',
              rueck_sprich={1: 'Denk an A C und B F aus dem Clip: Kreuzung im Bild, kein gemeinsamer Punkt.', 2: 'Nicht sicher: Auch Geraden, die sich schneiden, kreuzen sich im Bild.'}, k=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung: Hilfsdreieck, Winkel Gerade–Ebene
# Quader 8 × 6 × 7 cm, zentriert, Ansicht 55° (bei rund 25° liefe AG im Bild über F und D), Massstab 0.62, Mitte (5 | 5.3). Flach gelegtes Dreieck: A′(1.7 | 2.6),
# C′(7.7 | 2.6), G′(7.7 | 6.8) (Massstab 0.6: 10 cm → 6, 7 cm → 4.2).
S3 = Sicht('ortho', 62, 20, ox=5, oy=5.3, k=0.62)   # 62°: bei 55° stand die Kante BF im Bild nur 0.20 E neben D
P3, F3 = quader(8, 6, 7)
p3 = {k: S3.p(v) for k, v in P3.items()}
KOERPER3 = kant(P3, F3, S3) + ecken(P3, S3)
MASS3 = [T((p3['A'][0] + p3['B'][0]) / 2 - 0.1, (p3['A'][1] + p3['B'][1]) / 2 - 0.55, '8', 5, 'middle', 26, False),
         T((p3['B'][0] + p3['C'][0]) / 2 + 0.4, (p3['B'][1] + p3['C'][1]) / 2 - 0.4, '6', 5, 'middle', 26, False),
         T(p3['C'][0] + 0.35, (p3['C'][1] + p3['G'][1]) / 2, '7', 5, 'start', 26, False)]
FLACH = [(1.7, 2.6), (7.7, 2.6), (7.7, 6.8)]
DREI3 = [p3['A'], p3['C'], p3['G']]
PP, FP, ZP = pyramide(6, 4)
SP3 = Sicht('ortho', 70, 20, ox=5, oy=5.0, k=0.95)   # 70°: Das Dreieck MBS liegt breit im Bild (bei 45° wäre es ein Strich)
ALLP = dict(PP)
ALLP.update(ZP)


def L3(a, b, farbe=2, dicke=6, **kw):
    return str3(S3, P3[a], P3[b], farbe, dicke=dicke, **kw)


clip('hilfsdreieck', 5, 'Raumgeometrie sehen: das Hilfsdreieck im Raum',
     'Die Raumdiagonale eines Quaders steckt in einem rechtwinkligen Dreieck aus Bodendiagonale und Höhe. Warum es '
     'rechtwinklig ist, wie man damit die Länge berechnet und wie der Winkel zwischen Gerade und Ebene über die Projektion '
     'gemessen wird. Beispiel: Quader 8 cm × 6 cm × 7 cm.',
     ['Raumdiagonale', 'Hilfsdreieck', 'Projektion', 'Winkel Gerade–Ebene', 'Pythagoras', 'Tangens'], [
         sz('Frage',
            'Ein Quader, acht Zentimeter breit, sechs tief, sieben hoch. Wie lang ist die Raumdiagonale von A nach G? Messen '
            'lässt sie sich im Bild nicht: Sie läuft in die Tiefe. Aber sie lässt sich rechnen, mit einem Dreieck, das im Quader steckt.',
            f(r'8\,\text{cm} \times 6\,\text{cm} \times 7\,\text{cm}', 290, 48, ein=0.6),
            n('Raumdiagonale @AG@: wie lang?', 410, 'gruen', 46, ein='@Raumdiagonale'),
            n('nicht messen: rechnen', 520, 'blau', 46, ein='@rechnen'),
            graf(W, KOERPER3 + MASS3 + [mit(L3('A', 'G', 3, 7), ein='@Raumdiagonale')], ein=0.3)),
         sz('Hilfsdreieck',
            'Unter der Raumdiagonale liegt im Boden die Diagonale von A nach C. Mit der Kante von C nach G schliesst sich ein '
            'Dreieck. Diese Kante steht senkrecht auf dem Boden. Damit steht sie senkrecht auf jeder Geraden im Boden, die durch '
            'C geht, also auch auf der Bodendiagonale. Das Dreieck hat bei C einen rechten Winkel.',
            n('Dreieck @ACG@', 290, 'orange', 50, ein='@Dreieck'),
            n('@CG@ senkrecht auf dem Boden', 400, 'blau', 44, ein='@senkrecht'),
            n('also senkrecht auf @AC@', 490, 'blau', 44, ein='@also'),
            n('rechter Winkel bei @C@', 600, 'orange', 46, ein='@rechten'),
            graf(W, [mit(fl3(S3, [P3[k] for k in 'ACG'], 2, 0.25, dicke=2), ein='@Dreieck')] + KOERPER3 + [L3('A', 'G', 3, 7)]
                 + [mit(L3('A', 'C', 2), ein='@Diagonale#2'), mit(L3('C', 'G', 2), ein='@Kante')]
                 + mitein(rw3(S3, P3['C'], P3['A'], P3['G'], 0.8, 2, 4), '@rechten'), ein=0.3)),
         sz('Herausheben',
            'Heb das Dreieck heraus und leg es flach hin. Jetzt zeigt es seine wahre Form. Die Bodendiagonale folgt aus dem '
            'Boden: Wurzel aus acht Quadrat plus sechs Quadrat, das sind zehn Zentimeter. Die Höhe ist sieben Zentimeter.',
            n('flach hingelegt: wahre Form', 290, 'blau', 46, ein='@wahre'),
            kette(r'\overline{AC} = \sqrt{8^2 + 6^2}', r' = \fb{10\,\text{cm}}', 420, 46, '@Wurzel', '@zehn'),
            f(r'\overline{CG} = \fb{7\,\text{cm}}', 530, 46, ein='@sieben'),
            graf(W, mitein(kant(P3, F3, S3, 5, 3), aus='@heraus+1.4')
                 + [mit(V(DREI3, 2, 0.25, dicke=5), bewegung=[['@heraus', {}], ['@heraus+2.2', {'punkte': [r3(p) for p in FLACH]}]])]
                 + [mit(x, ein='@flach+0.8') for x in [T(1.35, 2.3, 'A', 5, 'middle', 28, False), T(8.05, 2.3, 'C', 5, 'middle', 28, False), T(8.05, 6.9, 'G', 5, 'middle', 28, False),
                                                    RW(FLACH[1], 90, 180, 2, px=22)]]
                 + [mit(T(4.7, 2.0, '10 cm', 2, 'middle', 28, False), ein='@zehn'), mit(T(7.95, 4.6, '7 cm', 2, 'start', 28, False), ein='@sieben')], ein=0.3)),
         sz('Rechnen',
            'Die Raumdiagonale ist die Hypotenuse: Wurzel aus zehn Quadrat plus sieben Quadrat, also Wurzel aus '
            'hundertneunundvierzig. Das sind rund zwölf Komma zwei eins Zentimeter. In einem Schritt: Wurzel aus acht Quadrat plus '
            'sechs Quadrat plus sieben Quadrat.',
            dict(typ='formel', text=r'd = \sqrt{10^2 + 7^2}\phantom{ = \sqrt{149} \approx \fc{12.21\,\text{cm}}}', x=LX, y=300, groesse=44, ein='@Wurzel', aus='@hundertneunundvierzig+0.3'),
            dict(typ='formel', text=r'd = \sqrt{10^2 + 7^2} = \sqrt{149}\phantom{ \approx \fc{12.21\,\text{cm}}}', x=LX, y=300, groesse=44, ein='@hundertneunundvierzig', aus='@rund+0.3', anim='fade'),
            dict(typ='formel', text=r'd = \sqrt{10^2 + 7^2} = \sqrt{149} \approx \fc{12.21\,\text{cm}}', x=LX, y=300, groesse=44, ein='@rund', anim='fade'),
            f(r'd = \sqrt{8^2 + 6^2 + 7^2}', 450, 46, ein='@Schritt'),
            f(r'd = \sqrt{a^2 + b^2 + c^2}', 570, 50, ein='@Schritt+3.0'),
            graf(W, [V(FLACH, 2, 0.25, dicke=5), T(1.35, 2.3, 'A', 5, 'middle', 28, False), T(8.05, 2.3, 'C', 5, 'middle', 28, False), T(8.05, 6.9, 'G', 5, 'middle', 28, False),
                     RW(FLACH[1], 90, 180, 2, px=22), T(4.7, 2.0, '10 cm', 2, 'middle', 28, False), T(7.95, 4.6, '7 cm', 2, 'start', 28, False),
                     mit(S(FLACH[0], FLACH[2], 3, dicke=7), ein='@Hypotenuse'), mit(T(3.6, 5.35, 'd ≈ 12.21 cm', 3, 'middle', 28, False), ein='@rund')], ein=0.3)),
         sz('Winkel',
            'Und wie steil steigt die Raumdiagonale? Der Winkel zwischen einer Geraden und einer Ebene wird zur senkrechten '
            'Projektion gemessen. Fäll von G das Lot auf den Boden: Es trifft ihn in C. Die Projektion der Raumdiagonale ist '
            'also die Bodendiagonale, und der Winkel liegt bei A.',
            n('Winkel Gerade–Ebene:|zur senkrechten Projektion', 290, 'blau', 44, ein='@Projektion'),
            n('Lot von @G@ trifft den Boden in @C@', 470, 'blau', 42, ein='@Lot'),
            n('Projektion von @AG@: @AC@', 570, 'orange', 44, ein='@Bodendiagonale'),
            graf(W, [fl3(S3, [P3[k] for k in 'ABCD'], 1, 0.2, dicke=1), mit(fl3(S3, [P3[k] for k in 'ACG'], 2, 0.2, dicke=2), ein='@Bodendiagonale')] + KOERPER3
                 + [L3('A', 'G', 3, 7), mit(L3('G', 'C', 5, 5, gest=True), ein='@Lot'), mit(L3('A', 'C', 2), ein='@Bodendiagonale')]
                 + mitein(rw3(S3, P3['C'], P3['A'], P3['G'], 0.8, 5, 3), '@trifft')
                 + mitein(wi3(S3, P3['A'], P3['C'], P3['G'], 2.2, 2, 0.4, 'φ'), '@liegt'), ein=0.3)),
         sz('Winkel rechnen',
            'Im Hilfsdreieck ist die Höhe die Gegenkathete und die Bodendiagonale die Ankathete. Der Tangens von Phi ist sieben '
            'Zehntel. Phi misst rund vierunddreissig Komma neun neun Grad. Nicht verwechseln: Mit der Kante von A nach B '
            'schliesst die Raumdiagonale einen anderen, grösseren Winkel ein.',
            kette(r'\tan\fb{\varphi} = \tfrac{7}{10}', r'\quad \fb{\varphi} \approx \fc{34.99^\circ}', 300, 48, '@Tangens', '@rund'),
            n('nicht zur Kante @AB@ messen', 450, 'rot', 44, ein='@verwechseln'),
            n('immer zur Projektion', 550, 'gruen', 44, ein='@anderen'),
            graf(W, [fl3(S3, [P3[k] for k in 'ACG'], 2, 0.2, dicke=2)] + KOERPER3 + [L3('A', 'G', 3, 7), L3('A', 'C', 2)]
                 + wi3(S3, P3['A'], P3['C'], P3['G'], 2.2, 2, 0.4, 'φ') + [mit(L3('A', 'B', 4, 7), ein='@Kante')], ein=0.3)),
         sz('Pyramide',
            'Dasselbe in einer geraden Pyramide: Die Spitze S liegt senkrecht über dem Mittelpunkt M der Grundfläche. '
            'Für die Seitenkante von B nach S ist M B S das Hilfsdreieck, mit dem rechten Winkel bei M. '
            'Die Strecke von M nach B ist die halbe Diagonale des Quadrats.',
            n('gerade Pyramide:|@S@ senkrecht über @M@', 290, 'blau', 44, ein='@senkrecht'),
            n('Hilfsdreieck @MBS@', 470, 'orange', 46, ein='@Hilfsdreieck'),
            n('@MB@: halbe Diagonale', 570, 'blau', 44, ein='@halbe'),
            graf(W, [mit(fl3(SP3, [ALLP[k] for k in 'MBS'], 2, 0.25, dicke=3), ein='@Hilfsdreieck')] + kant(PP, FP, SP3) + ecken(PP, SP3)
                 + [mit(str3(SP3, ALLP['M'], ALLP['S'], 5, gest=True, dicke=3), ein='@senkrecht'), mit(PKT(SP3.p(ALLP['M']), 5, 0.12), ein='@Mittelpunkt'),
                    mit(T(SP3.p(ALLP['M'])[0] - 0.35, SP3.p(ALLP['M'])[1] - 0.5, 'M', 5, 'middle', 28, False), ein='@Mittelpunkt')]
                 + mitein(rw3(SP3, ALLP['M'], ALLP['B'], ALLP['S'], 0.5, 2, 3), '@rechten'), ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Such im Körper das rechtwinklige Dreieck. Der rechte Winkel liegt dort, wo eine Kante oder Höhe '
            'senkrecht auf einer Ebene steht. Und der Winkel zwischen Gerade und Ebene wird zur Projektion gemessen.',
            titel('Zum Mitnehmen', 250, 76),
            n('Hilfsdreieck suchen|rechter Winkel: am Fuss des Lots|Winkel zur Projektion messen', 380, 'blau', 46, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrollfragen
# Derselbe Quader in der Ansicht 15°: Die Diagonale BD liegt dann breit im Bild (bei 55° stünde sie fast senkrecht,
# über der Kante BF).
S3K = Sicht('ortho', 15, 20, ox=5, oy=5.3, k=0.62)
KOERPER3K = kant(P3, F3, S3K) + ecken(P3, S3K)


def L3K(a, b, farbe=2, dicke=6, **kw):
    return str3(S3K, P3[a], P3[b], farbe, dicke=dicke, **kw)


clip('kontrolle-hilfsdreieck', 6, 'Raumgeometrie sehen: Kontrollfragen zum Hilfsdreieck',
     'Vier Fragen: die Projektion einer Raumdiagonale erkennen, die Raumdiagonale eines Würfels, der Tangens im Hilfsdreieck '
     'und die Begründung des rechten Winkels.',
     ['Raumdiagonale', 'Projektion', 'Hilfsdreieck', 'Würfel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Das Lot von H auf den Boden trifft ihn in D. Die Projektion der Raumdiagonale führt also von B nach D. '
            'Der gesuchte Winkel liegt bei B, zwischen der Raumdiagonale und dieser Bodendiagonale.',
            n('Lot von @H@ trifft den Boden in @D@', 300, 'blau', 44, ein=1.0),
            n('Projektion: @BD@', 410, 'gruen', 48, ein=1.0),
            graf(W, [fl3(S3K, [P3[k] for k in 'ABCD'], 1, 0.2, dicke=1)] + KOERPER3K
                 + [L3K('B', 'H', 5, 7), L3K('B', 'D', 2, 6), L3K('A', 'B', 2, 6), L3K('D', 'H', 2, 6)], ein=0.05),
            graf(W, [L3K('B', 'D', 3, 8)] + wi3(S3K, P3['B'], P3['D'], P3['H'], 2.0, 3, 0.35), ein=1.0, raster=False)),
         sz('Frage 2',
            'Die Bodendiagonale misst vier mal Wurzel zwei. Mit der Höhe vier folgt die Raumdiagonale: Wurzel aus zweiunddreissig '
            'plus sechzehn, also vier mal Wurzel drei, rund sechs Komma neun drei Zentimeter.',
            f(r'd = \sqrt{(4\sqrt{2})^2 + 4^2} = \sqrt{48}', 300, 46, ein=1.0),
            f(r'd = 4\sqrt{3} \approx \fc{6.93\,\text{cm}}', 420, 50, ein=1.0)),
         sz('Frage 3',
            'Die Gegenkathete ist die Höhe zwei, die Ankathete die Bodendiagonale vier mal Wurzel zwei. Die Kante vier wäre '
            'der falsche Schenkel: Gemessen wird zur Projektion.',
            f(r'\tan\varphi = \frac{2}{4\sqrt{2}}', 300, 54, ein=1.0),
            n('Ankathete: die Bodendiagonale', 460, 'gruen', 44, ein=1.0)),
         sz('Frage 4',
            'Die Kante von C nach G steht senkrecht auf dem Boden, und damit auf jeder Geraden des Bodens durch C. '
            'Das Aussehen im Bild ist kein Grund: Im Schrägbild sieht der Winkel gar nicht nach neunzig Grad aus.',
            n('@CG@ senkrecht auf dem Boden,|also senkrecht auf @AC@', 300, 'gruen', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Zuerst das Lot, dann die Projektion, dann der Winkel. Und die Ankathete ist die Projektion, keine Kante.',
            titel('Zum Mitnehmen', 250, 76),
            n('Lot → Projektion → Winkel', 400, 'blau', 50, ein=1.0)),
     ], [
         # Wahlfrage statt Klickfrage: Das Lot DH und jede Bodenkante teilen zwingend eine Ecke mit der Projektion BD;
         # ein Tipp nahe der gemeinsamen Ecke zählte sonst als Treffer (Nachtrag Klickfragen, 26.12.2026).
         wahl('Frage 1', 'Raumdiagonale BH (dunkel) und Boden: Welche orange Strecke ist die Projektion von BH?',
              ['DH', 'BD', 'AB'], 1,
              {1: 'Ja: H liegt senkrecht über D.', 0: 'Das ist das Lot von H. Die Projektion liegt im Boden.',
               2: 'Über welchem Punkt des Bodens liegt H?'},
              sprich='Gesucht ist der Winkel zwischen der dunklen Raumdiagonale B H und dem Boden. Welche orange Strecke ist die Projektion von B H in den Boden?',
              rueck_sprich={0: 'Das ist das Lot von H auf den Boden. Die Projektion liegt im Boden.',
                            2: 'Diese Kante liegt im Boden. Aber über welchem Punkt des Bodens liegt H?'}, k=0),
         wahl('Frage 2', 'Ein Würfel hat die Kantenlänge 4 cm. Wie lang ist seine Raumdiagonale?',
              ['4·√2 ≈ 5.66 cm', '12 cm', '4·√3 ≈ 6.93 cm'], 2,
              {2: 'Ja.', 0: 'Das ist die Diagonale einer Fläche. Wohin führt die Raumdiagonale?', 1: 'Das ist der Weg über drei Kanten. Wie lang ist der direkte Weg im Vergleich dazu?'},
              sprich='Ein Würfel hat die Kantenlänge vier Zentimeter. Wie lang ist seine Raumdiagonale?',
              rueck_sprich={0: 'Das ist die Diagonale einer Fläche. Wohin führt die Raumdiagonale?', 1: 'Das ist der Weg über drei Kanten. Wie lang ist der direkte Weg im Vergleich dazu?'}),
         wahl('Frage 3', 'Ein Quader ist 4 cm breit, 4 cm tief und 2 cm hoch. φ ist der Winkel zwischen Raumdiagonale und Boden. tan φ = …',
              ['2 : (4·√2)', '2 : 4', '(4·√2) : 2'], 0,
              {0: 'Ja.', 1: 'Die 4 ist eine Kante. Wo liegt die Projektion?', 2: 'Welche Kathete liegt dem Winkel gegenüber?'},
              sprich='Ein Quader ist vier Zentimeter breit, vier Zentimeter tief und zwei Zentimeter hoch. Phi ist der Winkel zwischen Raumdiagonale und Boden. Wie gross ist Tangens Phi?',
              rueck_sprich={1: 'Die Vier ist eine Kante. Wo liegt die Projektion?', 2: 'Welche Kathete liegt dem Winkel gegenüber?'}, k=0),
         wahl('Frage 4', 'Warum ist ACG im Quader rechtwinklig?',
              ['AG ist am längsten', 'es sieht so aus', 'CG steht senkrecht auf dem Boden'], 2,
              {2: 'Ja.', 0: 'Fast jedes Dreieck hat eine längste Seite.', 1: 'Das Bild verzerrt Winkel in der Tiefe.'},
              sprich='Warum ist das Dreieck A C G im Quader rechtwinklig?',
              rueck_sprich={0: 'Fast jedes Dreieck hat eine längste Seite.', 1: 'Das Bild verzerrt Winkel in der Tiefe.'}, k=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung: Winkel zwischen zwei Ebenen
# Zwei Rechtecke mit gemeinsamer Kante PQ: Boden 6 × 4.5, die zweite Ebene klappt um PQ auf (Winkel w). Zentriert,
# Ansicht 28°, Massstab 0.8, Mitte (5 | 4.6). Quader 5 × 4 × 3 und Pyramide 6 / 4 in eigener Sicht.
S4 = Sicht('ortho', 28, 22, ox=5.3, oy=4.2, k=0.8)
BL, BT = 6.0, 4.6                                   # Länge der Schnittgeraden, Tiefe der Rechtecke
E4 = {'P': (-BL / 2, -BT / 2, 0), 'Q': (BL / 2, -BT / 2, 0), 'R': (BL / 2, BT / 2, 0), 'T': (-BL / 2, BT / 2, 0)}


def klappe(w):
    c, s_ = math.cos(rad(w)), math.sin(rad(w))
    return [E4['P'], E4['Q'], (BL / 2, -BT / 2 + BT * c, BT * s_), (-BL / 2, -BT / 2 + BT * c, BT * s_)]


def klapp_formel(x, t, w='w'):
    """Bildpunkt von (x | −BT/2 + t·cos w | t·sin w) als Formel in w."""
    az, el_ = rad(28), rad(22)
    ca, sa, ce, se = math.cos(az), math.sin(az), math.cos(el_), math.sin(el_)
    y0 = -BT / 2
    fx = '%.4f+%.4f*(%.4f+%.4f*cosd(%s))' % (S4.ox, S4.k, x * ca + y0 * sa, t * sa, w)
    fy = '%.4f+%.4f*(%.4f+%.4f*cosd(%s)+%.4f*sind(%s))' % (S4.oy, S4.k, (-x * sa + y0 * ca) * se, t * ca * se, w, t * ce, w)
    return [fx, fy]


KLAPP4 = [[0.3, {'w': 12}], ['@Buch', {'w': 12}], ['@Buch+3.5', {'w': 70}], ['@Winkel', {'w': 70}], ['@Winkel+2.5', {'w': 38}]]
MP = (0.6, -BT / 2, 0)                              # gewählter Punkt auf der Schnittgeraden
S4Q = Sicht('ortho', 32, 20, ox=5, oy=5.2, k=1.05)
P4, F4 = quader(5, 4, 3)
S4P = Sicht('ortho', 30, 20, ox=5, oy=5.0, k=0.95)
FLACH4 = [(2.6, 2.6), (7.4, 2.6), (7.4, 6.2)]       # B′, C′, G′: 4 → 4.8, 3 → 3.6 (Massstab 1.2)


def L4q(a, b, farbe=2, dicke=6, **kw):
    return str3(S4Q, P4[a], P4[b], farbe, dicke=dicke, **kw)


def L4p(a, b, farbe=2, dicke=6, **kw):
    return str3(S4P, ALLP[a], ALLP[b], farbe, dicke=dicke, **kw)


PYR4 = kant(PP, FP, S4P) + ecken(PP, S4P)
MN4 = [PKT(S4P.p(ALLP['M']), 5, 0.11), T(S4P.p(ALLP['M'])[0] - 0.38, S4P.p(ALLP['M'])[1] - 0.45, 'M', 5, 'middle', 28, False),
       PKT(S4P.p(ALLP['N']), 5, 0.11), T(S4P.p(ALLP['N'])[0] + 0.45, S4P.p(ALLP['N'])[1] - 0.35, 'N', 5, 'middle', 28, False)]
clip('ebenenwinkel', 7, 'Raumgeometrie sehen: der Winkel zwischen zwei Ebenen',
     'Der Winkel zwischen zwei Ebenen wird an der Schnittgeraden gemessen: in jeder Ebene die Senkrechte zur Schnittgeraden. '
     'Am Quader (schräge Ebene gegen den Boden) und an der Pyramide (Seitenfläche gegen Grundfläche) — und warum die '
     'Seitenkante der falsche Schenkel ist.',
     ['Winkel Ebene–Ebene', 'Schnittgerade', 'Seitenhöhe', 'Pyramide', 'Hilfsdreieck', 'Tangens'], [
         sz('Aufklappen',
            'Zwei Ebenen, die sich schneiden: wie ein Buch, das aufklappt. Je weiter es aufgeht, desto grösser der Winkel '
            'zwischen den beiden Ebenen. Aber wo genau wird er gemessen?',
            n('zwei Ebenen, ein Winkel', 300, 'blau', 46, ein='@Buch'),
            n('Wo wird er gemessen?', 420, 'orange', 46, ein='@wo'),
            graf(W, [fl3(S4, [E4[k] for k in 'PQRT'], 1, 0.2, dicke=3),
                     dict(art='vieleck', punkte=[r3(S4.p(E4['P'])), r3(S4.p(E4['Q'])), klapp_formel(BL / 2, BT), klapp_formel(-BL / 2, BT)], farbe=2, fuellung=0.25, dicke=3, parameter=KLAPP4)], ein=0.3)),
         sz('Regel',
            'Die beiden Ebenen schneiden sich in einer Geraden, der Schnittgeraden. Wähl darauf einen Punkt. Zeichne von dort in '
            'jeder der beiden Ebenen die Linie, die senkrecht auf der Schnittgeraden steht. Der Winkel zwischen diesen beiden '
            'Linien ist der Winkel zwischen den Ebenen.',
            n('1. Schnittgerade', 280, 'gruen', 44, ein='@Schnittgeraden'),
            n('2. Punkt darauf', 370, 'blau', 44, ein='@Punkt'),
            n('3. in jeder Ebene:|senkrecht zur Schnittgeraden', 460, 'orange', 44, ein='@jeder'),
            n('4. Winkel dazwischen', 630, 'orange', 44, ein='@Winkel'),
            graf(W, [fl3(S4, [E4[k] for k in 'PQRT'], 1, 0.2, dicke=3), fl3(S4, klappe(38), 2, 0.22, dicke=3),
                     mit(str3(S4, E4['P'], E4['Q'], 3, dicke=8), ein='@Schnittgeraden'), mit(PKT(S4.p(MP), 5, 0.15), ein='@Punkt'),
                     mit(str3(S4, MP, (MP[0], MP[1] + 3.4, 0), 2, dicke=6), ein='@jeder'),
                     mit(str3(S4, MP, (MP[0], MP[1] + 3.4 * math.cos(rad(38)), 3.4 * math.sin(rad(38))), 2, dicke=6), ein='@jeder+1.6')]
                 + mitein(rw3(S4, MP, E4['Q'], (MP[0], MP[1] + 1, 0), 0.45, 5, 3), '@senkrecht')
                 + mitein(rw3(S4, MP, E4['Q'], (MP[0], MP[1] + math.cos(rad(38)), math.sin(rad(38))), 0.45, 5, 3), '@senkrecht')
                 + mitein(wi3(S4, MP, (MP[0], MP[1] + 1, 0), (MP[0], MP[1] + math.cos(rad(38)), math.sin(rad(38))), 1.5, 2, 0.45, 'φ'), '@Winkel'), ein=0.3)),
         sz('Quader',
            'Im Quader, fünf breit, vier tief, drei hoch: die schräge Ebene durch A, B, G und H gegen den Boden. '
            'Schnittgerade ist die Kante von A nach B. Im Punkt B steht die Bodenkante nach C senkrecht darauf. Und die '
            'Diagonale von B nach G steht auch senkrecht darauf, denn die Schnittgerade steht senkrecht auf der ganzen rechten '
            'Seitenfläche. Der Winkel liegt bei B.',
            f(r'5 \times 4 \times 3', 280, 48, ein=0.6),
            n('Schnittgerade @AB@', 380, 'gruen', 44, ein='@Schnittgerade'),
            n('@BC@ und @BG@:|beide senkrecht auf @AB@', 470, 'orange', 44, ein='@auch'),
            n('Winkel bei @B@', 640, 'orange', 44, ein='@liegt'),
            graf(W, [mit(fl3(S4Q, [P4[k] for k in 'ABGH'], 2, 0.2, dicke=2), ein='@schräge'), mit(fl3(S4Q, [P4[k] for k in 'BCGF'], 1, 0.22, dicke=1), ein='@ganzen', aus='@liegt')]
                 + kant(P4, F4, S4Q) + ecken(P4, S4Q)
                 + [mit(L4q('A', 'B', 3, 8), ein='@Schnittgerade'), mit(L4q('B', 'C', 2), ein='@Bodenkante'), mit(L4q('B', 'G', 2), ein='@Diagonale')]
                 + mitein(wi3(S4Q, P4['B'], P4['C'], P4['G'], 1.3, 2, 0.45, 'φ'), '@liegt'), ein=0.3)),
         sz('Quader rechnen',
            'Das Dreieck aus B, C und G hat bei C den rechten Winkel. Die Gegenkathete misst drei, die Ankathete vier. '
            'Der Tangens von Phi ist drei Viertel, Phi misst rund sechsunddreissig Komma acht sieben Grad.',
            kette(r'\tan\fb{\varphi} = \tfrac{3}{4}', r'\quad \fb{\varphi} \approx \fc{36.87^\circ}', 320, 48, '@Tangens', '@rund'),
            n('Die Breite 5 kommt nicht vor:|Sie liegt längs der Schnittgeraden.', 480, 'blau', 40, ein='@rund+2.0'),
            graf(W, mitein(kant(P4, F4, S4Q, 5, 3), aus=1.6)
                 + [mit(V([S4Q.p(P4[k]) for k in 'BCG'], 2, 0.25, dicke=5), bewegung=[[0.6, {}], [2.6, {'punkte': [r3(p) for p in FLACH4]}]])]
                 + [mit(x, ein=2.8) for x in [T(2.25, 2.3, 'B', 5, 'middle', 28, False), T(7.75, 2.3, 'C', 5, 'middle', 28, False), T(7.75, 6.3, 'G', 5, 'middle', 28, False),
                                             RW(FLACH4[1], 90, 180, 2, px=22)]]
                 + [mit(T(5.0, 2.0, '4', 2, 'middle', 30, False), ein='@Ankathete'), mit(T(7.7, 4.3, '3', 2, 'start', 30, False), ein='@Gegenkathete')]
                 + [mit(x, ein='@Tangens') for x in [WI(FLACH4[0], 0, 36.87, 2, 70), T(4.0, 2.95, 'φ', 2, 'middle', 30)]], ein=0.3)),
         sz('Pyramide',
            'Jetzt eine gerade quadratische Pyramide: Grundkante sechs Zentimeter, Höhe vier Zentimeter. Wie steil ist eine '
            'Seitenfläche? Schnittgerade ist die Grundkante von B nach C. Als Punkt nimmst du ihre Mitte N. In der Grundfläche '
            'führt von N die Strecke zum Mittelpunkt M, senkrecht zur Grundkante. In der Seitenfläche führt von N die '
            'Seitenhöhe zur Spitze, auch senkrecht zur Grundkante, weil das Dreieck gleichschenklig ist.',
            f(r'a = 6\,\text{cm},\quad h = 4\,\text{cm}', 270, 46, ein='@Grundkante'),
            n('Schnittgerade @BC@, Punkt @N@', 370, 'gruen', 42, ein='@Schnittgerade'),
            n('in der Grundfläche: @NM@', 460, 'orange', 42, ein='@Grundfläche'),
            n('in der Seitenfläche:|Seitenhöhe @NS@', 550, 'orange', 42, ein='@Spitze-0.9'),
            graf(W, [mit(fl3(S4P, [ALLP[k] for k in 'BCS'], 1, 0.22, dicke=1), ein='@Seitenfläche')] + PYR4
                 + [mit(L4p('B', 'C', 3, 8), ein='@Schnittgerade'), mit(L4p('M', 'S', 5, 3, gest=True), ein='@Mittelpunkt')]
                 + [mit(x, ein='@Mitte') for x in MN4[2:]] + [mit(x, ein='@Mittelpunkt') for x in MN4[:2]]
                 + [mit(L4p('N', 'M', 2), ein='@Mittelpunkt'), mit(L4p('N', 'S', 2), ein='@Spitze-0.9')], ein=0.3)),
         sz('Pyramide rechnen',
            'Im Dreieck aus M, N und S liegt der rechte Winkel bei M. Die Ankathete ist die halbe Grundkante, drei Zentimeter, '
            'die Gegenkathete die Höhe, vier Zentimeter. Der Tangens von Phi ist vier Drittel, Phi misst rund dreiundfünfzig Komma '
            'eins drei Grad.',
            f(r'\overline{MN} = \tfrac{6}{2} = 3\,\text{cm},\quad h = 4\,\text{cm}', 290, 42, ein='@Ankathete'),
            kette(r'\tan\fb{\varphi} = \tfrac{4}{3}', r'\quad \fb{\varphi} \approx \fc{53.13^\circ}', 420, 48, '@Tangens', '@rund'),
            graf(W, [fl3(S4P, [ALLP[k] for k in 'MNS'], 2, 0.25, dicke=3)] + PYR4 + MN4
                 + [L4p('M', 'S', 5, 3, gest=True), L4p('N', 'M', 2), L4p('N', 'S', 2)] + rw3(S4P, ALLP['M'], ALLP['N'], ALLP['S'], 0.5, 2, 3)
                 + mitein(wi3(S4P, ALLP['N'], ALLP['M'], ALLP['S'], 0.9, 2, 0.45, 'φ', 1.5), '@Tangens'), ein=0.3)),
         sz('Fehler',
            'Der häufigste Fehler: mit der Seitenkante rechnen statt mit der Seitenhöhe. Die Seitenkante von C zur Spitze trifft '
            'die Grundkante schräg. Ihr Winkel gegen die Grundfläche ist kleiner, nur rund dreiundvierzig Komma drei eins Grad. '
            'Die Kante steigt flacher als die Fläche.',
            n('Seitenkante @CS@: schräg zur Grundkante', 290, 'rot', 40, ein='@schräg'),
            f(r'\text{Kante: } \fd{43.31^\circ} \qquad \text{Fläche: } \fc{53.13^\circ}', 420, 42, ein='@rund'),
            n('Kante flacher als Fläche', 540, 'blau', 44, ein='@flacher'),
            graf(W, [fl3(S4P, [ALLP[k] for k in 'MNS'], 2, 0.2, dicke=2), mit(fl3(S4P, [ALLP[k] for k in 'MCS'], 4, 0.2, dicke=2), ein='@Seitenkante#2')] + PYR4 + MN4
                 + [L4p('M', 'S', 5, 3, gest=True), L4p('N', 'S', 3), mit(L4p('C', 'S', 4, 7), ein='@Seitenkante#2')], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Schnittgerade suchen, einen Punkt wählen, in jeder Ebene die Senkrechte dazu. Bei der Pyramide ist '
            'das die Seitenhöhe, nicht die Seitenkante.',
            titel('Zum Mitnehmen', 250, 76),
            n('Schnittgerade → Punkt →|zwei Senkrechte → Winkel|Pyramide: Seitenhöhe, nicht Seitenkante', 380, 'blau', 44, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrollfragen
# F3: Pyramide mit N′ als Mitte von AB.
NAB = (0, -3, -2)
clip('kontrolle-ebenenwinkel', 8, 'Raumgeometrie sehen: Kontrollfragen zum Ebenenwinkel',
     'Vier Fragen: die Schnittgerade antippen, die Neigung einer Seitenfläche, die beiden Schenkel an der Pyramide und der '
     'Vergleich von Seitenfläche und Seitenkante.',
     ['Winkel Ebene–Ebene', 'Schnittgerade', 'Seitenhöhe', 'Pyramide', 'Kontrollfragen'], [
         sz('Frage 1',
            'G und H liegen in der getönten Ebene und in der Deckfläche. Also liegt die ganze Kante von G nach H in beiden: '
            'Sie ist die Schnittgerade.',
            n('@G@ und @H@ liegen in beiden Ebenen', 300, 'blau', 44, ein=1.0),
            n('Schnittgerade @GH@', 410, 'gruen', 48, ein=1.0),
            graf(W, [fl3(S4Q, [P4[k] for k in 'ABGH'], 2, 0.2, dicke=1)] + kant(P4, F4, S4Q) + ecken(P4, S4Q)
                 + [L4q('G', 'H', 2, 6), L4q('A', 'B', 2, 6), L4q('E', 'F', 2, 6), L4q('B', 'F', 2, 6)], ein=0.05),
            graf(W, [L4q('G', 'H', 3, 8)], ein=1.0, raster=False)),
         sz('Frage 2',
            'Von der Mitte der Grundfläche bis zur Kante sind es vier Zentimeter, die halbe Grundkante. Die Höhe ist auch vier. '
            'Der Tangens ist eins, der Winkel fünfundvierzig Grad.',
            f(r'\tan\varphi = \tfrac{4}{4} = 1', 300, 50, ein=1.0),
            f(r'\varphi = \fc{45^\circ}', 420, 54, ein=1.0)),
         sz('Frage 3',
            'Beide Schenkel beginnen in N, auf der Schnittgeraden, und stehen senkrecht auf ihr: einer in der Grundfläche, '
            'zum Mittelpunkt, einer in der Seitenfläche, zur Spitze.',
            n('@NM@ und @NS@:|beide senkrecht auf @AB@', 300, 'gruen', 46, ein=1.0),
            graf(W, [fl3(S4P, [ALLP[k] for k in 'ABS'], 1, 0.22, dicke=1)] + PYR4 + [PKT(S4P.p(ALLP['M']), 5, 0.11), T(S4P.p(ALLP['M'])[0] + 0.4, S4P.p(ALLP['M'])[1] + 0.2, 'M', 5, 'middle', 28, False),
                                                                               PKT(S4P.p(NAB), 5, 0.11), T(S4P.p(NAB)[0] - 0.1, S4P.p(NAB)[1] - 0.6, 'N', 5, 'middle', 28, False)], ein=0.05),
            graf(W, [str3(S4P, NAB, ALLP['M'], 3, dicke=7), str3(S4P, NAB, ALLP['S'], 3, dicke=7)], ein=1.0, raster=False)),
         sz('Frage 4',
            'Beide Hilfsdreiecke haben dieselbe Höhe. Zur Mitte der Grundkante ist es aber kürzer als zur Ecke. '
            'Darum ist die Seitenfläche steiler als die Seitenkante.',
            n('gleiche Höhe,|kürzere Ankathete: steiler', 300, 'gruen', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Der Winkel zwischen zwei Ebenen liegt an der Schnittgeraden, und beide Schenkel stehen senkrecht auf ihr.',
            titel('Zum Mitnehmen', 250, 76),
            n('beide Schenkel:|senkrecht zur Schnittgeraden', 400, 'blau', 48, ein=1.0)),
     ], [
         klick('Frage 1', 'Die getönte Ebene ABGH schneidet die Deckfläche EFGH. Tipp die orange Kante an, die ihre Schnittgerade ist.',
               seg(S4Q, P4['G'], P4['H']), 'Getroffen: G und H liegen in beiden Ebenen.',
               [{'bei': seg(S4Q, P4['A'], P4['B']), 'text': 'Diese Kante liegt in der getönten Ebene, aber im Boden, nicht in der Deckfläche.',
                 'sprich': 'Diese Kante liegt in der getönten Ebene, aber im Boden, nicht in der Deckfläche.'},
                {'bei': seg(S4Q, P4['E'], P4['F']), 'text': 'Diese Kante liegt in der Deckfläche. Liegen E und F auch in der getönten Ebene?',
                 'sprich': 'Diese Kante liegt in der Deckfläche. Liegen E und F auch in der getönten Ebene?'},
                {'bei': seg(S4Q, P4['B'], P4['F']), 'text': 'Diese Kante liegt weder in der Deckfläche noch in der getönten Ebene: Nur F liegt in der Deckfläche, nur B in der getönten Ebene.',
                 'sprich': 'Diese Kante liegt weder in der Deckfläche noch in der getönten Ebene: Nur F liegt in der Deckfläche, nur B in der getönten Ebene.'}],
               FALSCH, sprich='Die getönte Ebene durch A, B, G und H schneidet die Deckfläche. Tipp die orange Kante an, die ihre Schnittgerade ist.', tol=0.8),
         wahl('Frage 2', 'Gerade quadratische Pyramide: Grundkante 8 cm, Höhe 4 cm. Wie stark ist eine Seitenfläche gegen die Grundfläche geneigt?',
              ['45°', 'rund 26.57°', 'rund 35.26°'], 0,
              {0: 'Ja.', 1: 'Im Ansatz steckt die ganze Grundkante.', 2: 'Das ist die Neigung der Seitenkante.'},
              sprich='Gerade quadratische Pyramide: Grundkante acht Zentimeter, Höhe vier Zentimeter. Wie stark ist eine Seitenfläche gegen die Grundfläche geneigt?',
              rueck_sprich={1: 'Im Ansatz steckt die ganze Grundkante.', 2: 'Das ist die Neigung der Seitenkante.'}, k=0),
         wahl('Frage 3', 'M: Mitte der Grundfläche, N: Mitte von AB. Welche Strecken schliessen den Winkel von ABS zur Grundfläche ein?',
              ['AM und AS', 'AB und NS', 'NM und NS'], 2,
              {2: 'Ja.', 0: 'AS trifft die Schnittgerade AB schräg.', 1: 'AB ist die Schnittgerade selbst.'},
              sprich='Pyramide A B C D S: M ist der Mittelpunkt der Grundfläche, N die Mitte der Kante A B. Welche Strecken schliessen den Winkel zwischen der Seitenfläche A B S und der Grundfläche ein?',
              rueck_sprich={0: 'A S trifft die Schnittgerade A B schräg.', 1: 'A B ist die Schnittgerade selbst.'}, k=0),
         wahl('Frage 4', 'Was ist an einer geraden Pyramide steiler geneigt: Seitenkante oder Seitenfläche?',
              ['gleich steil', 'die Fläche', 'die Kante'], 1,
              {1: 'Ja.', 2: 'Beide Hilfsdreiecke haben dieselbe Höhe. Welche Ankathete ist kürzer?', 0: 'Beide Hilfsdreiecke haben dieselbe Höhe. Sind auch die Ankatheten gleich lang?'},
              sprich='An einer geraden quadratischen Pyramide: Was ist steiler gegen die Grundfläche geneigt, die Seitenkante oder die Seitenfläche?',
              rueck_sprich={2: 'Beide Hilfsdreiecke haben dieselbe Höhe. Welche Ankathete ist kürzer?', 0: 'Beide Hilfsdreiecke haben dieselbe Höhe. Sind auch die Ankatheten gleich lang?'}, k=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung: Plausibilität im Raum
# Kiste 12 × 4 × 3 dm, zentriert, Ansicht 30°, Massstab 0.6, Mitte (5 | 5). Grenzfälle: Boden 5 × 5, Höhe c von 5 auf 1,
# auf 9 und zurück auf 5 (Würfel); Massstab 0.62, Boden auf z = −2.6.
S5 = Sicht('ortho', 30, 20, ox=5, oy=5.2, k=0.6)
P5, F5 = quader(12, 4, 3)
KOERPER5 = kant(P5, F5, S5) + ecken(P5, S5)
MASS5 = [T(S5.p((0, -2, -1.5))[0] - 0.2, S5.p((0, -2, -1.5))[1] - 0.6, '12', 5, 'middle', 26, False),
         T(S5.p((6, 0, -1.5))[0] + 0.45, S5.p((6, 0, -1.5))[1] - 0.35, '4', 5, 'middle', 26, False),
         T(S5.p((6, 2, 0))[0] + 0.35, S5.p((6, 2, 0))[1] - 0.1, '3', 5, 'start', 26, False)]


def L5(a, b, farbe=2, dicke=6, **kw):
    return str3(S5, P5[a], P5[b], farbe, dicke=dicke, **kw)


# Ansicht −20°: Bei +30° lief AG für c ≈ 3.64 im Bild genau durch D und F. Von vorn links gesehen (verdeckte Ecke C) bleibt
# AG für jedes c von 1 bis 9 mindestens 0.40 E von jeder fremden Ecke.
S5G = Sicht('ortho', -20, 20, ox=5, oy=2.6, k=0.62)
GA = 5.0
GRENZ = [[0.3, {'c': 5}], ['@flacher', {'c': 5}], ['@flacher+2.4', {'c': 1}], ['@höher', {'c': 1}], ['@höher+2.6', {'c': 9}],
         ['@Würfel', {'c': 9}], ['@Würfel+2.0', {'c': 5}]]


def gp(x, y, oben):
    """Bildpunkt der Ecke (x | y | 0 oder c) als Formel in c."""
    q = S5G.p((x, y, 0))
    return [round(q[0], 4), ('%.4f+%.4f*c' % (q[1], S5G.k * math.cos(rad(20)))) if oben else round(q[1], 4)]


def grenz_koerper():
    r = GA / 2
    U = {'A': (-r, -r), 'B': (r, -r), 'C': (r, r), 'D': (-r, r)}
    aus = []
    for u, v, verdeckt in (('A', 'B', 0), ('B', 'C', 1), ('C', 'D', 1), ('D', 'A', 0)):
        aus.append(dict(art='strecke', von=gp(*U[u], False), bis=gp(*U[v], False), farbe=1, dicke=2 if verdeckt else 4, **({'gestrichelt': True} if verdeckt else {})))
        aus.append(dict(art='strecke', von=gp(*U[u], True), bis=gp(*U[v], True), farbe=1, dicke=4, parameter=GRENZ))
    for u in 'ABCD':
        aus.append(dict(art='strecke', von=gp(*U[u], False), bis=gp(*U[u], True), farbe=1, dicke=2 if u == 'C' else 4, parameter=GRENZ, **({'gestrichelt': True} if u == 'C' else {})))
    aus.append(dict(art='vieleck', punkte=[gp(*U['A'], False), gp(*U['C'], False), gp(*U['C'], True)], farbe=2, fuellung=0.25, dicke=3, parameter=GRENZ))
    aus.append(dict(art='strecke', von=gp(*U['A'], False), bis=gp(*U['C'], True), farbe=3, dicke=7, parameter=GRENZ))
    return aus


clip('plausibel', 9, 'Raumgeometrie sehen: Plausibilität im Raum',
     'Ein Resultat im Raum prüfen, ohne es nachzurechnen: Schranken für die Raumdiagonale (länger als jede Kante, kürzer als '
     'der Weg über drei Kanten), der Vergleich mit 45° und Grenzfälle. Beispiel: Kiste 12 dm × 4 dm × 3 dm; im Würfel misst '
     'der Winkel rund 35.26°, nicht 45°.',
     ['Plausibilität', 'Schranken', 'Raumdiagonale', 'Grenzfall', 'Würfel', 'Skizze'], [
         sz('Warum',
            'Ein Resultat kann falsch sein: vertippt, falsche Formel, Quotient verkehrt herum. Im Raum hilft das Augenmass wenig, '
            'denn das Bild verzerrt. Prüfen lässt sich ein Resultat trotzdem: mit Schranken und mit Grenzfällen.',
            n('Resultat prüfen —|ohne es nachzurechnen', 300, 'blau', 46, ein='@falsch'),
            n('Schranken', 480, 'orange', 50, ein='@Schranken'),
            n('Grenzfälle', 580, 'orange', 50, ein='@Grenzfällen'),
            graf(W, KOERPER5, ein=0.3)),
         sz('Schranken',
            'Eine Kiste ist zwölf Dezimeter breit, vier tief und drei hoch. Wie lang ist die Raumdiagonale? Vor dem Rechnen: '
            'Sie ist eine Hypotenuse, also länger als jede Kante, länger als zwölf. Und sie ist der direkte Weg, also kürzer als '
            'der Weg über drei Kanten: zwölf plus vier plus drei, neunzehn.',
            f(r'12\,\text{dm} \times 4\,\text{dm} \times 3\,\text{dm}', 280, 46, ein=0.6),
            n('länger als jede Kante', 390, 'blau', 44, ein='@länger'),
            n('kürzer als der Weg über drei Kanten', 480, 'blau', 40, ein='@kürzer'),
            f(r'12 \lt d \lt 19', 600, 56, ein='@neunzehn'),
            graf(W, KOERPER5 + MASS5 + [mit(L5('A', 'G', 3, 7), ein='@Raumdiagonale')]
                 + [mit(L5('A', 'B', 2), ein='@Weg#2'), mit(L5('B', 'C', 2), ein='@Weg#2+0.5'), mit(L5('C', 'G', 2), ein='@Weg#2+1.0')], ein=0.3)),
         sz('Drei Resultate',
            'Drei Resultate stehen zur Wahl: elf Komma vier, dreizehn und neunzehn Komma drei. Elf Komma vier ist kürzer als die '
            'längste Kante: unmöglich. Neunzehn Komma drei ist länger als der Umweg: unmöglich. Dreizehn passt. Und die Rechnung '
            'bestätigt es: Wurzel aus hundertneunundsechzig ist genau dreizehn.',
            mit(f(r'11.4 \qquad 13 \qquad 19.3', 280, 50, ein='@elf'), aus='@passt'),
            f(r'\fd{11.4} \lt 12', 390, 46, ein='@längste'),
            f(r'\fd{19.3} \gt 19', 480, 46, ein='@Umweg'),
            f(r'\fd{11.4} \qquad \fc{13} \qquad \fd{19.3}', 280, 50, ein='@passt'),
            f(r'\sqrt{12^2 + 4^2 + 3^2} = \sqrt{169} = \fc{13}', 600, 44, ein='@Wurzel'),
            graf(W, KOERPER5 + MASS5 + [L5('A', 'G', 3, 7)], ein=0.3)),
         sz('Winkel',
            'Jetzt der Winkel zwischen Raumdiagonale und Boden. Die Kiste ist flach: Die Höhe drei ist viel kleiner als die '
            'Bodendiagonale, rund zwölf Komma sechs fünf. Bei fünfundvierzig Grad wären beide gleich lang. Der Winkel ist also '
            'deutlich kleiner. Wer sechsundsiebzig Komma sechs sechs Grad erhält, hat den Quotienten verkehrt gebildet. '
            'Richtig sind rund dreizehn Komma drei vier Grad.',
            f(r'\text{Höhe } 3 \;\ll\; \text{Bodendiagonale} \approx 12.65', 280, 40, ein='@kleiner'),
            f(r'\Rightarrow\; \fb{\varphi} \lt 45^\circ', 390, 50, ein='@deutlich'),
            f(r'\fd{76.66^\circ}\!: \text{ Quotient verkehrt}', 500, 42, ein='@wer'),
            f(r'\tan\fb{\varphi} = \tfrac{3}{\sqrt{160}},\quad \fb{\varphi} \approx \fc{13.34^\circ}', 610, 42, ein='@Richtig'),
            graf(W, [fl3(S5, [P5[k] for k in 'ACG'], 2, 0.25, dicke=2)] + KOERPER5 + [L5('A', 'G', 3, 7), L5('A', 'C', 2), L5('C', 'G', 2)]
                 + wi3(S5, P5['A'], P5['C'], P5['G'], 3.2, 2, 0.45, 'φ', 4.3), ein=0.3)),
         sz('Grenzfälle',
            'Grenzfälle zeigen, ob eine Rechnung vernünftig ist. Wird der Körper flacher, sinkt der Winkel gegen null Grad. '
            'Wird er höher, wächst der Winkel gegen neunzig Grad. Und beim Würfel? Nicht fünfundvierzig Grad: Die Bodendiagonale '
            'ist länger als die Kante. Der Winkel misst nur rund fünfunddreissig Komma zwei sechs Grad.',
            n('flach: gegen @0^\\circ@', 290, 'blau', 46, ein='@sinkt'),
            n('hoch: gegen @90^\\circ@', 390, 'blau', 46, ein='@wächst'),
            n('Würfel: nicht @45^\\circ@', 500, 'rot', 46, ein='@Nicht'),
            f(r'\tan\varphi = \tfrac{1}{\sqrt{2}},\quad \varphi \approx \fc{35.26^\circ}', 610, 44, ein='@fünfunddreissig'),
            graf(W, grenz_koerper(), ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Verletzt ein Resultat eine Schranke, ist es sicher falsch. Liegt es dazwischen, ist es plausibel. '
            'Plausibel heisst aber noch nicht richtig.',
            titel('Zum Mitnehmen', 250, 76),
            n('ausserhalb der Schranken: sicher falsch|innerhalb: plausibel|plausibel ≠ richtig', 380, 'blau', 44, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrollfragen
clip('kontrolle-plausibel', 10, 'Raumgeometrie sehen: Kontrollfragen zur Plausibilität im Raum',
     'Vier Fragen: die plausible Raumdiagonale, der Vergleich mit 45°, eine unmögliche Seitenkante und was «plausibel» bedeutet.',
     ['Plausibilität', 'Schranken', 'Raumdiagonale', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Raumdiagonale ist länger als die längste Kante, acht, und kürzer als der Weg über drei Kanten, dreizehn. '
            'Dazwischen liegt nur neun. Die Rechnung bestätigt: Wurzel aus einundachtzig ist neun.',
            f(r'8 \lt d \lt 8 + 4 + 1 = 13', 300, 48, ein=1.0),
            f(r'\sqrt{8^2 + 4^2 + 1^2} = \sqrt{81} = \fc{9}', 420, 46, ein=1.0)),
         sz('Frage 2',
            'Die Bodendiagonale misst Wurzel aus zwölf Quadrat plus fünf Quadrat, also dreizehn. Die Höhe ist auch dreizehn. '
            'Gegenkathete und Ankathete sind gleich lang: genau fünfundvierzig Grad.',
            f(r'\overline{AC} = \sqrt{12^2 + 5^2} = 13 = c', 300, 46, ein=1.0),
            f(r'\varphi = \fc{45^\circ}', 420, 54, ein=1.0)),
         sz('Frage 3',
            'Die Seitenkante ist die Hypotenuse im Hilfsdreieck aus Höhe und halber Diagonale. Sie ist länger als die Höhe, '
            'wie gross die Grundkante auch ist.',
            n('Seitenkante: Hypotenuse,|länger als die Höhe', 300, 'gruen', 46, ein=1.0)),
         sz('Frage 4',
            'Die Schranken schliessen nur aus. Ein Resultat dazwischen kann trotzdem falsch sein. '
            'Plausibel heisst: nicht widerlegt.',
            n('plausibel = nicht widerlegt', 300, 'blau', 48, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Vor dem Rechnen schätzen, nach dem Rechnen vergleichen. Das kostet eine halbe Minute und findet die groben Fehler.',
            titel('Zum Mitnehmen', 250, 76),
            n('vorher schätzen,|nachher vergleichen', 400, 'blau', 48, ein=1.0)),
     ], [
         wahl('Frage 1', 'Ein Quader ist 8 cm breit, 4 cm tief und 1 cm hoch. Welche Länge der Raumdiagonale ist plausibel?',
              ['7.4 cm', '9 cm', '13.5 cm'], 1,
              {1: 'Ja.', 0: 'Vergleich mit der längsten Kante.', 2: 'Vergleich mit dem Weg über drei Kanten.'},
              sprich='Ein Quader ist acht Zentimeter breit, vier Zentimeter tief und einen Zentimeter hoch. Welche Länge der Raumdiagonale ist plausibel?',
              rueck_sprich={0: 'Vergleich mit der längsten Kante.', 2: 'Vergleich mit dem Weg über drei Kanten.'}, k=2),
         wahl('Frage 2', 'Ein Quader ist 12 cm breit, 5 cm tief und 13 cm hoch. Der Winkel zwischen Raumdiagonale und Boden ist …',
              ['genau 45°', 'über 45°', 'unter 45°'], 0,
              {0: 'Ja.', 2: 'Womit wird die Höhe verglichen?', 1: 'Verglichen wird mit der Bodendiagonale.'},
              sprich='Ein Quader ist zwölf Zentimeter breit, fünf Zentimeter tief und dreizehn Zentimeter hoch. Wie gross ist der Winkel zwischen Raumdiagonale und Boden?',
              rueck_sprich={2: 'Womit wird die Höhe verglichen?', 1: 'Verglichen wird mit der Bodendiagonale.'}, k=0),
         wahl('Frage 3', 'Pyramide, Höhe 9 cm. Berechnete Seitenkante: 8.2 cm. Das ist …',
              ['plausibel', 'unmöglich', 'unklar'], 1,
              {1: 'Ja: Die Seitenkante ist Hypotenuse, also länger als die Höhe.', 0: 'Skizziere das Hilfsdreieck aus Höhe und Seitenkante: Welche ist die Hypotenuse?', 2: 'Hängt es von der Grundkante ab, welche Seite die Hypotenuse ist?'},
              sprich='Eine gerade Pyramide ist neun Zentimeter hoch. Für eine Seitenkante wurde acht Komma zwei Zentimeter berechnet. Was gilt?',
              rueck_sprich={0: 'Skizziere das Hilfsdreieck aus Höhe und Seitenkante: Welche ist die Hypotenuse?', 2: 'Hängt es von der Grundkante ab, welche Seite die Hypotenuse ist?'}, k=0),
         wahl('Frage 4', 'Dein Resultat liegt zwischen den beiden Schranken. Dann ist es …',
              ['nicht widerlegt', 'richtig', 'zu ungenau'], 0,
              {0: 'Ja: plausibel, aber noch nicht bewiesen.', 1: 'Zwischen den Schranken liegen viele Werte. Können alle richtig sein?', 2: 'Schranken finden grobe Fehler. Über die Genauigkeit sagen sie nichts.'},
              sprich='Dein Resultat liegt zwischen der unteren und der oberen Schranke. Was weisst du jetzt?',
              rueck_sprich={1: 'Zwischen den Schranken liegen viele Werte. Können alle richtig sein?', 2: 'Schranken finden grobe Fehler. Über die Genauigkeit sagen sie nichts.'}, k=0),
     ], art='Kontrollclip')

# ---------------------------------------------------------------- Bildregel und Klickfragen (maschinell, bei jedem Lauf)
def _dps(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l_ = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l_)) if l_ else 0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _dps3(p, a, b):
    d = sub(b, a)
    l_ = sum(k * k for k in d)
    t = max(0, min(1, sum((p[k] - a[k]) * d[k] for k in range(3)) / l_)) if l_ else 0
    return math.sqrt(sum((p[k] - a[k] - t * d[k]) ** 2 for k in range(3)))


merk(SB, [tuple(v) for v in P1.values()],
     [(tuple(P1[u]), tuple(P1[v])) for u, v in ('AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH', 'AC')])
merk(SBW, (), [(tuple(PW['E']), tuple(PW['G']))])
ECKE_MIN = 0.25                                     # Fenstereinheiten; 1 E = 72 Bühnenpixel (1080 hoch), also 18 px
_eng, _min = [], 9
for sicht_, eck_, str_ in BILDREG.values():
    for a_, b_ in str_:
        for e_ in eck_:
            if _dps3(e_, a_, b_) < 1e-6:            # die Ecke liegt im Raum wirklich auf der Strecke (Endpunkt, N auf BC)
                continue
            d_ = _dps(sicht_.p(e_), sicht_.p(a_), sicht_.p(b_))
            _min = min(_min, d_)
            if d_ < ECKE_MIN:
                _eng.append((round(d_, 3), a_, b_, e_))
print('Bildregel: %d Sichten, kleinster Abstand Strecke – fremde Ecke %.2f E, Verstösse (< %.2f E): %d' % (len(BILDREG), _min, ECKE_MIN, len(_eng)))
for x_ in _eng:
    print('   ', x_)
for dn_ in sorted(os.listdir(R + 'clips')):
    if not (dn_.startswith(PRAEFIX + 'kontrolle-') and dn_.endswith('.json')):
        continue
    for fr_ in json.load(open(R + 'clips/' + dn_)).get('fragen', []):
        if fr_['typ'] != 'klick':
            continue
        z_ = fr_['ziel']
        ab_ = min(min(_dps(z_[0], *fl_['bei']), _dps(z_[1], *fl_['bei']), _dps(fl_['bei'][0], *z_), _dps(fl_['bei'][1], *z_)) for fl_ in fr_['fallen'])
        gut_ = fr_['toleranz'] <= ab_ / 2 + 1e-9
        print('Klickfrage %s %s: Ziel – nächste Falle %.2f E, Toleranz %.2f E → %s' % (
            dn_[len(PRAEFIX):-5], fr_['szene'], ab_, fr_['toleranz'], 'kein Fallenpunkt im Zielstreifen' if gut_ else 'ZU NAH'))
        assert gut_, dn_

if FEHLT:
    print('ohne gemessene Wortzeit (geschätzt):', len(FEHLT))
    for c_, s_, w_ in FEHLT:
        print('   ', c_.replace(PRAEFIX, ''), '|', s_, '|', w_)
if os.environ.get('ANKER'):
    for a_ in ANKER:
        print('  %-22s %-26s @%-18s #%d → %-18s %5.1f s' % a_)
