"""Erzeugt die zehn Drehbücher des Leitprogramms Geraden in Ebene und Raum (SP 4.3c, 27.12.2026).

  python3 scripts/lp/geraden-im-raum/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-3c-lp-…).

Aufbau wie im Leitprogramm Raumgeometrie-Grundlagen (von dort stammen die Helfer bis `clip`): Rechnung und Notizen
links (x 150), das Bild rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren".
Ebene: Koordinatenbild mit Achsen; Geraden sind am Fenster abgeschnittene Strecken, Vektoren eine Strecke mit
Dreieck als Spitze (figuren kennen kein "pfeil"), der laufende Punkt ein Kreis mit `parameter` q (= t der Geraden).
Raum: senkrechte Parallelprojektion (el = 20°, Formeln wie raum.py im Leitprogramm Raumgeometrie-Grundlagen), um die
Mitte des Bodens gedreht; Boden als Gitter, jede Gerade mit ihrem Schatten auf dem Boden. Im Clip «lage» hebt der
Parameter c die Gerade h an, der Parameter w dreht die Ansicht.

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene;
Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Gerade g                                                   \\fa{…}
  2 orange = Richtungsvektoren und Parameter                                \\fb{…}
  3 grün   = das Gesuchte (laufender Punkt, Schnittpunkt, Lotfusspunkt, Schnittwinkel)   \\fc{…}
  4 rot    = Widerspruch, Fehler                                            \\fd{…}
  5 Tinte  = die zweite Gerade h, gegebene Punkte
Alle Zahlen in pruefe_zahlen.py nachgerechnet.
"""
import difflib
import json
import math
import os
import re
import sys
import zlib

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
PRAEFIX = 's4-3c-lp-'
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
FEHLT = []
ANKER = []       # (Clip, Szene, Anker, Nr., gehörtes Wort, Sekunde) — mit ANKER=1 in der Umgebung ausgegeben


def rad(w):
    return math.radians(w)


def r3(p):
    return [x if isinstance(x, str) else round(x, 3) for x in p[:2]]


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
    if pos < 0:
        sys.exit('Anker «%s» (Nr. %d) steht nicht im Sprechertext von %s / %s' % (wort, nr, clip_, szene))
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


# ---------------------------------------------------------------- Figuren
def V(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def S(a, b, farbe=2, gest=False, dicke=4, **kw):
    d = dict(art='strecke', von=r3(a), bis=r3(b), farbe=farbe, dicke=dicke, **kw)
    if gest:
        d['gestrichelt'] = True
    return d


def T(x, y, text, farbe=5, anker='middle', g=30, kursiv=True, **kw):
    return dict(art='text', bei=r3((x, y)), text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def RW(p, r1, r2, farbe=5, **kw):
    return dict(art='rechts', bei=r3(p), r1=round(r1, 2), r2=round(r2, 2), farbe=farbe, **kw)


def WI(p, w0, w1, farbe=2, r=44, **kw):
    return dict(art='winkel', bei=r3(p), von=round(w0, 2), bis=round(w1, 2), farbe=farbe, r_px=r, **kw)


def KR(m, r, farbe=1, fu=0.0, dicke=4, **kw):
    return dict(art='kreis', m=r3(m), r=round(r, 3), farbe=farbe, fuellung=fu, dicke=dicke, **kw)


def PKT(p, farbe=5, r=0.16, **kw):
    """Punkt als kleiner gefüllter Kreis (in Fenstereinheiten)."""
    return dict(art='kreis', m=r3(p), r=r, farbe=farbe, fuellung=1, dicke=2, **kw)


def mit(fg, **kw):
    """Zeiten und Felder nachtragen; eine Liste (Vektor aus Schaft und Spitze) bekommt sie in jedem Teil."""
    if isinstance(fg, list):
        return [mit(x, **kw) for x in fg]
    d = dict(fg)
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def fl(*teile):
    aus = []
    for t in teile:
        aus.extend(t if isinstance(t, list) else [t])
    return aus


def fen(x0, x1, y0, y1):
    assert x1 - x0 == y1 - y0, 'Fenster nicht quadratisch'
    return dict(xbereich=[x0, x1], ybereich=[y0, y1])


def GER(W, A, u, farbe=1, dicke=5, **kw):
    """Gerade A + t·u, am Fenster abgeschnitten."""
    (x0, x1), (y0, y1) = W['xbereich'], W['ybereich']
    t0, t1 = -1e9, 1e9
    for a, d, lo, hi in ((A[0], u[0], x0, x1), (A[1], u[1], y0, y1)):
        if d == 0:
            assert lo <= a <= hi
            continue
        p, q = (lo - a) / d, (hi - a) / d
        t0, t1 = max(t0, min(p, q)), min(t1, max(p, q))
    return S((A[0] + t0 * u[0], A[1] + t0 * u[1]), (A[0] + t1 * u[0], A[1] + t1 * u[1]), farbe, dicke=dicke, **kw)


def VEK(A, u, farbe=2, dicke=7, s=0.5, **kw):
    """Vektorpfeil von A nach A + u: Schaft und gefüllte Spitze (Länge s in Fenstereinheiten)."""
    l = math.hypot(u[0], u[1])
    e, n_ = (u[0] / l, u[1] / l), (-u[1] / l, u[0] / l)
    B = (A[0] + u[0], A[1] + u[1])
    fuss = (B[0] - s * e[0], B[1] - s * e[1])
    return [S(A, (B[0] - 0.8 * s * e[0], B[1] - 0.8 * s * e[1]), farbe, dicke=dicke, **kw),
            V([B, (fuss[0] + 0.42 * s * n_[0], fuss[1] + 0.42 * s * n_[1]), (fuss[0] - 0.42 * s * n_[0], fuss[1] - 0.42 * s * n_[1])],
              farbe, 1, dicke=2, **kw)]


def lauf(A, u, stuetz, farbe=3, r=0.2, **kw):
    """Punkt, der auf A + q·u fährt; stuetz = [[Zeit, q], …]."""
    return dict(art='kreis', m=['%g+%g*q' % (A[0], u[0]), '%g+%g*q' % (A[1], u[1])], r=r, farbe=farbe, fuellung=1, dicke=2,
                parameter=[[t, {'q': q}] for t, q in stuetz], **kw)


def graf(W, *figuren, ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=[], geraden=[], punkte=[], figuren=fl(*figuren), pfeile=True, **W)
    g.update(kw)
    return g


# ---------------------------------------------------------------- Raumbild
class Raum:
    """Senkrechte Parallelprojektion mit Azimut az und Höhenwinkel 20°, um die Bodenmitte C gedreht; Bild im Fenster
    0 … 10. p() rechnet Zahlen, pf() Formeln im Parameter w (Azimut) und c (Hub in z um dz je Einheit)."""
    W = dict(xbereich=[0, 10], ybereich=[0, 10], achsen=False, raster=False)

    def __init__(self, box, az, az2=None, hub=0.0):
        """Massstab und Lage so, dass der Kasten samt Achsenenden für alle Ansichten von az bis az2 ins Fenster passt."""
        self.box, self.az, self.k, self.ox, self.oy = box, az, 1.0, 0.0, 0.0
        self.C = (box[0] / 2, box[1] / 2, 0)
        self.se, self.ce = math.sin(rad(20)), math.cos(rad(20))
        bx, by, bz = box
        ecken = [(x, y, z) for x in (0, bx) for y in (0, by) for z in (0, bz + hub)] + [(bx + 1.5, 0, 0), (0, by + 1.5, 0)]
        w0, w1 = sorted((int(az), int(az if az2 is None else az2)))
        bild = [self.p(e, w) for e in ecken for w in range(w0, w1 + 1, 2)]
        x0, x1 = min(q[0] for q in bild), max(q[0] for q in bild)
        y0, y1 = min(q[1] for q in bild), max(q[1] for q in bild)
        self.k = min(8.8 / (x1 - x0), 8.4 / (y1 - y0))
        self.ox, self.oy = 5.0 - self.k * (x0 + x1) / 2, 5.0 - self.k * (y0 + y1) / 2

    def p(self, P, az=None):
        az = self.az if az is None else az
        x, y, z = (P[i] - self.C[i] for i in range(3))
        ca, sa = math.cos(rad(az)), math.sin(rad(az))
        return (self.ox + self.k * (ca * x + sa * y), self.oy + self.k * (-sa * self.se * x + ca * self.se * y + self.ce * z))

    def pf(self, P, dz=0.0):
        x, y, z = (P[i] - self.C[i] for i in range(3))
        return ['%.4f+%.4f*(%.4f*cosd(w)+%.4f*sind(w))' % (self.ox, self.k, x, y),
                '%.4f+%.4f*(%.4f*sind(w)+%.4f*cosd(w)+%.4f)' % (self.oy, self.k, -x * self.se, y * self.se, z * self.ce)
                + ('+%.4f*c' % (self.k * self.ce * dz) if dz else '')]

    def stueck(self, A, u):
        """Parameterbereich der Geraden A + t·u im Kasten."""
        t0, t1 = -1e9, 1e9
        for i in range(3):
            if u[i] == 0:
                continue
            p, q = (0 - A[i]) / u[i], (self.box[i] - A[i]) / u[i]
            t0, t1 = max(t0, min(p, q)), min(t1, max(p, q))
        return t0, t1

    def boden(self, dyn=None, schritt=2, achsen=True):
        """Bodengitter und Achsen; dyn = Parameterliste für die gedrehte Ansicht."""
        P = self.pf if dyn else self.p
        kw = dict(parameter=dyn) if dyn else {}
        bx, by, bz = self.box
        aus = []
        for i in range(0, bx + 1, schritt):
            aus.append(S(P((i, 0, 0)), P((i, by, 0)), 5, dicke=1, **kw))
        for j in range(0, by + 1, schritt):
            aus.append(S(P((0, j, 0)), P((bx, j, 0)), 5, dicke=1, **kw))
        for a, b, name in (((0, 0, 0), (bx + 0.8, 0, 0), 'x'), ((0, 0, 0), (0, by + 0.8, 0), 'y'), ((0, 0, 0), (0, 0, bz), 'z')) if achsen else ():
            aus.append(S(P(a), P(b), 5, dicke=3, **kw))
            e = [b[i] + (0.5 if b[i] else 0) for i in range(3)]
            if dyn:
                fx, fy = self.pf(e)
                aus.append(dict(art='text', bei=[fx, fy], text=name, farbe=5, anker='middle', groesse=28, kursiv=True, **kw))
            else:
                aus.append(T(*self.p(e), name, 5, 'middle', 28))
        return aus

    def gerade(self, A, u, farbe, dicke=6, dyn=None, dz=0.0, schatten=True, **kw):
        t0, t1 = self.stueck(A, u)
        a = [A[i] + t0 * u[i] for i in range(3)]
        b = [A[i] + t1 * u[i] for i in range(3)]
        aus = []
        if dyn:
            if schatten:
                aus.append(S(self.pf((a[0], a[1], 0)), self.pf((b[0], b[1], 0)), 5, True, 2, parameter=dyn, **kw))
            aus.append(S(self.pf(a, dz), self.pf(b, dz), farbe, dicke=dicke, parameter=dyn, **kw))
        else:
            if schatten:
                aus.append(S(self.p((a[0], a[1], 0)), self.p((b[0], b[1], 0)), 5, True, 2, **kw))
            aus.append(S(self.p(a), self.p(b), farbe, dicke=dicke, **kw))
        return aus


# ---------------------------------------------------------------- Text und Szenen
def f(t, y, g=46, ein=0.8, x=LX, **kw):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein, **kw)


def kette(ansatz, erg, y, g, ein, ein2, aus=None, x=LX):
    """Rechenkette in zwei Schritten (HOWTO §15: Glied um Glied zum Wort): zuerst der Ansatz — das Ergebnis steht als
    unsichtbarer Platzhalter da, damit nichts verrutscht —, beim Ergebniswort (ein2) löst die ganze Zeile sie ab."""
    if aus is None:
        if isinstance(ein2, str):
            m = re.match(r'(@[^+]+)\+([\d.]+)$', ein2)          # «@wort+0.9» → «@wort+1.2»
            aus = '%s+%.1f' % (m.group(1), float(m.group(2)) + 0.3) if m else ein2 + '+0.3'
        else:
            aus = ein2 + 0.3
    return [dict(typ='formel', text=ansatz + r'\phantom{' + erg + '}', x=x, y=y, groesse=g, ein=ein, aus=aus),
            dict(typ='formel', text=ansatz + erg, x=x, y=y, groesse=g, ein=ein2, anim='fade')]


def n(t, y, farbe='blau', g=44, ein=2.4, **kw):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein, **kw)


def titel(t, y=280, g=86):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    flach = []
    for e in el:                      # kette() liefert zwei Elemente
        flach.extend(e if isinstance(e, list) else [e])
    return dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=flach)


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, k=0):
    """k dreht die Optionen: Die richtige Antwort steht dann an Stelle (richtig − k) mod 3. Je Clip so gewählt, dass
    sie über die vier Fragen verteilt ist (pruefe_zahlen.py zählt nach)."""
    dreh = lambda i: (i - k) % len(opt)
    opt = [opt[(i + k) % len(opt)] for i in range(len(opt))]
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'kopf': 'Kontrollfrage', 'text': text, 'optionen': opt,
         'richtig': dreh(richtig), 'rueck': {str(dreh(i)): v for i, v in rueck.items()}}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(dreh(i)): v for i, v in rueck_sprich.items()}
    return d


JETZT_DU = sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der Animation unter dem Clip|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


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
         'schlagworte': schlag, 'themenbereich': 'Vektorgeometrie · Geraden',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-3c'], 'stufe': ['BM1', 'BM2'], 'datum': '2027-01-01' if name in NEU_2027 else '2026-12-27',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Geraden sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms geraden-im-raum; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')


def b2(a, b):
    return r'\dbinom{%s}{%s}' % (a, b)      # \dbinom: dieselbe Schreibweise wie \binom auf der Seite, im Clip in voller Grösse


def p3(a, b, c):
    return r'\begin{pmatrix} %s \\ %s \\ %s \end{pmatrix}' % (a, b, c)


def G2(name, A, u, par='t'):
    return r'%s\colon\ \vec{r} = %s + %s%s' % (name, b2(*A), par, b2(*u))


def G3(name, A, u, par='t'):
    return r'%s\colon\ \vec{r} = %s + %s%s' % (name, p3(*A), par, p3(*u))


def GF(name, A, u, par='t'):
    """Gleichung in den Farben der Seite: g blau (h Tinte), der Summand mit Parameter und Richtungsvektor orange."""
    vek = b2 if len(A) == 2 else p3
    kopf = r'%s\colon\ \vec{r} = %s' % (name, vek(*A))
    return (r'\fa{%s}' % kopf if name == 'g' else kopf) + r' + \fb{%s%s}' % (par, vek(*u))


NEU_2027 = ('kontrolle-fahrplan', 'punktprobe', 'kontrolle-punktprobe', 'lage', 'schnittwinkel', 'lot')      # Ton oder Bild am 01.01.2027 geändert
FALSCH = 'Nicht ganz. Schau die Auflösung an.'

# ════════════════════════════════════════════════ Kapitel 1 · Einführung: die Gerade als Fahrplan
# g: A(−3 | −1), u = (2 | 1): t = 1 → (−1 | 0), t = 2 → (1 | 1), t = 3 → (3 | 2), t = 0.5 → (−2 | −0.5), t = −1 → (−5 | −2).
W1 = fen(-7, 7, -7, 7)
A1, U1 = (-3, -1), (2, 1)
SCHRITTE1 = [PKT((A1[0] + k * U1[0], A1[1] + k * U1[1]), 1, 0.11) for k in (-1, 1, 2, 3, 4)]
# Zwei Punkte: P(1 | 4), Q(4 | 2), PQ = (3 | −2).
W1b = fen(-3, 9, -4, 8)
# Raum: g: (1 | 0 | 2) + t·(1 | 2 | 1) im Kasten 6 × 8 × 6; t = 1 → (2 | 2 | 3), t = 2 → (3 | 4 | 4).
R1 = Raum((6, 8, 6), 32)
A1r, U1r = (1, 0, 2), (1, 2, 1)


def lauf3(Rm, A, u, stuetz, farbe=3, r=0.2, boden=False, **kw):
    a, b = Rm.p((A[0], A[1], 0 if boden else A[2])), Rm.p((A[0] + u[0], A[1] + u[1], 0 if boden else A[2] + u[2]))
    return dict(art='kreis', m=['%.4f+%.4f*q' % (a[0], b[0] - a[0]), '%.4f+%.4f*q' % (a[1], b[1] - a[1])], r=r, farbe=farbe,
                fuellung=1, dicke=2, parameter=[[t, {'q': q}] for t, q in stuetz], **kw)


clip('fahrplan', 1, 'Geraden sehen: die Gerade als Fahrplan',
     'Ein Stützpunkt und ein Richtungsvektor legen eine Gerade fest. Der Parameter t zählt die Schritte: Ein Punkt fährt die '
     'Gerade ab, vorwärts und rückwärts. Dazu die Gerade durch zwei Punkte und die Gerade im Raum.',
     ['Parametergleichung', 'Stützpunkt', 'Richtungsvektor', 'Parameter', 'Gerade im Raum'], [
         sz('Punkt und Richtung',
            'Eine Gerade ist festgelegt durch einen Punkt und eine Richtung. Der Punkt heisst Stützpunkt, hier A mit den '
            'Koordinaten minus drei, minus eins. Die Richtung gibt ein Vektor an, der Richtungsvektor u: zwei nach rechts, '
            'eins nach oben.',
            n('Stützpunkt @A(-3 \\mid -1)@', 300, 'blau', 46, ein='@Stützpunkt'),
            f(r'\text{Richtungsvektor }\fb{\vec{u} = ' + b2(2, 1) + '}', 420, 46, ein='@Richtungsvektor'),
            graf(W1, mit(PKT(A1, 5, 0.2), ein='@Stützpunkt'), mit(T(-3.5, -1.9, 'A', 5, 'middle', 34), ein='@Stützpunkt'),
                 mit(VEK(A1, U1), ein='@Richtungsvektor'), ein=0.3)),
         sz('Schritt für Schritt',
            'Vom Stützpunkt aus gehst du Schritte in Richtung u. Ein Schritt führt zum Punkt minus eins, null. '
            'Zwei Schritte zum Punkt eins, eins. Drei Schritte zum Punkt drei, zwei. Die Zahl der Schritte heisst Parameter t.',
            n('@t = 1@:  @(-1 \\mid 0)@', 300, 'gruen', 46, ein='@Ein'),
            n('@t = 2@:  @(1 \\mid 1)@', 390, 'gruen', 46, ein='@Schritte#3'),
            n('@t = 3@:  @(3 \\mid 2)@', 480, 'gruen', 46, ein='@Schritte#4'),
            n('Parameter @t@: Zahl der Schritte', 620, 'orange', 46, ein='@Parameter'),
            graf(W1, PKT(A1, 5, 0.2), T(-3.5, -1.9, 'A', 5, 'middle', 34), VEK(A1, U1),
                 mit(VEK((-1, 0), U1), ein='@Schritte#3'), mit(VEK((1, 1), U1), ein='@Schritte#4'),
                 lauf(A1, U1, [[0.3, 0], ['@Ein', 0], ['@Ein+1.0', 1], ['@Schritte#3', 1], ['@Schritte#3+1.0', 2], ['@Schritte#4', 2], ['@Schritte#4+1.0', 3]]), ein=0.05)),
         sz('Die ganze Gerade',
            't muss keine ganze Zahl sein. Ein halber Schritt, t gleich null Komma fünf, liegt dazwischen. Und ein negatives t '
            'läuft rückwärts: t gleich minus eins gibt den Punkt minus fünf, minus zwei. Lässt du t alle reellen Zahlen '
            'durchlaufen, entsteht die ganze Gerade.',
            n('@t = 0.5@:  @(-2 \\mid -0.5)@', 300, 'gruen', 46, ein='@halber'),
            n('@t = -1@:  @(-5 \\mid -2)@', 390, 'gruen', 46, ein='@gibt'),
            n('@t \\in \\mathbb{R}@: die ganze Gerade', 530, 'blau', 46, ein='@Gerade'),
            graf(W1, mit(GER(W1, A1, U1, 1, 5), ein='@Gerade'), mit(fl(*SCHRITTE1), ein='@Gerade'),
                 PKT(A1, 5, 0.2), T(-3.5, -1.9, 'A', 5, 'middle', 34), VEK(A1, U1),
                 lauf(A1, U1, [[0.3, 3], ['@halber', 3], ['@halber+1.4', 0.5], ['@negatives', 0.5], ['@negatives+1.6', -1],
                               ['@Lässt', -1], ['@Lässt+1.2', -2], ['@Lässt+4.4', 5]]), ein=0.05)),
         sz('Die Gleichung',
            'Das ist die Parametergleichung: Ortsvektor r gleich Stützvektor plus t mal Richtungsvektor. Für jedes t liefert '
            'sie einen Punkt der Geraden. t gleich zwei gibt: minus drei plus zwei mal zwei, also eins. Und minus eins plus '
            'zwei mal eins, also eins.',
            f(r'\fa{g\colon\ \vec{r} = ' + b2(-3, -1) + r'} + \fb{t' + b2(2, 1) + '}', 300, 50, ein='@Parametergleichung'),
            kette(r't = 2\colon\quad ' + b2(r'-3 + 2 \cdot 2', r'-1 + 2 \cdot 1'), r' = \fc{' + b2(1, 1) + '}', 500, 46, '@gibt', '@also#2'),
            graf(W1, GER(W1, A1, U1, 1, 5), fl(*SCHRITTE1), PKT(A1, 5, 0.2), T(-3.5, -1.9, 'A', 5, 'middle', 34), VEK(A1, U1),
                 lauf(A1, U1, [[0.3, 0], ['@gibt', 0], ['@gibt+2.0', 2]]), ein=0.05)),
         sz('Aus zwei Punkten',
            'Oft sind zwei Punkte gegeben, hier P eins, vier und Q vier, zwei. Dann ist P der Stützpunkt, und der '
            'Richtungsvektor führt von P nach Q: Spitze minus Anfang, also drei, minus zwei. Mit t gleich eins landest du '
            'genau bei Q.',
            n('@P(1 \\mid 4)@,  @Q(4 \\mid 2)@', 290, 'blau', 46, ein='@Punkte'),
            kette(r'\fb{\overrightarrow{PQ}} = ' + b2('4 - 1', '2 - 4'), r' = \fb{' + b2(3, -2) + '}', 410, 46, '@Spitze', '@also'),
            f(r'\fa{g\colon\ \vec{r} = ' + b2(1, 4) + r'} + \fb{t' + b2(3, -2) + '}', 590, 46, ein='@Mit'),
            graf(W1b, mit(GER(W1b, (1, 4), (3, -2), 1, 5), ein='@Mit'), mit(PKT((1, 4), 5, 0.18), ein='@Punkte'),
                 mit(T(0.5, 4.5, 'P', 5, 'middle', 34), ein='@Punkte'), mit(PKT((4, 2), 5, 0.18), ein='@Punkte'),
                 mit(T(4.5, 2.5, 'Q', 5, 'middle', 34), ein='@Punkte'), mit(VEK((1, 4), (3, -2), s=0.45), ein='@Richtungsvektor'),
                 mit(lauf((1, 4), (3, -2), [['@Mit', 0], ['@Mit+0.3', 0], ['@Mit+1.8', 1]], r=0.18), ein='@Mit'), ein=0.3)),
         sz('Im Raum',
            'Im Raum ändert sich nichts, nur haben Punkt und Vektor drei Koordinaten. Vom Stützpunkt eins, null, zwei geht es '
            'mit dem Richtungsvektor eins, zwei, eins Schritt für Schritt weiter: zum Punkt zwei, zwei, drei, dann zum Punkt '
            'drei, vier, vier. Die gestrichelte Linie ist der Schatten der Geraden auf dem Boden.',
            f(r'\fa{g\colon\ \vec{r} = ' + p3(1, 0, 2) + r'} + \fb{t' + p3(1, 2, 1) + '}', 330, 46, ein='@Koordinaten'),
            n('@t = 1@:  @(2 \\mid 2 \\mid 3)@', 600, 'gruen', 44, ein='@zum'),
            n('@t = 2@:  @(3 \\mid 4 \\mid 4)@', 690, 'gruen', 44, ein='@dann'),
            graf(Raum.W, R1.boden(), R1.gerade(A1r, U1r, 1), PKT(R1.p(A1r), 5, 0.14),
                 lauf3(R1, A1r, U1r, [[0.3, 0], ['@zum', 0], ['@zum+1.2', 1], ['@dann', 1], ['@dann+1.2', 2], ['@gestrichelte', 2], ['@gestrichelte+2.4', 4]], 5, 0.09, boden=True),
                 lauf3(R1, A1r, U1r, [[0.3, 0], ['@zum', 0], ['@zum+1.2', 1], ['@dann', 1], ['@dann+1.2', 2], ['@gestrichelte', 2], ['@gestrichelte+2.4', 4]], 3, 0.16), ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Eine Gerade braucht einen Stützpunkt und einen Richtungsvektor. Der Parameter t sagt, wie viele '
            'Schritte du vom Stützpunkt aus gehst. In der Ebene und im Raum.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'\fa{g\colon\ \vec{r} = \vec{r}_A} + \fb{t \cdot \vec{u}}', 400, 60, ein='@Gerade'),
            n('Stützpunkt, Richtungsvektor, Parameter', 540, 'blau', 46, ein='@Parameter')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrollfragen
WK1 = fen(-5, 7, -3, 9)
clip('kontrolle-fahrplan', 2, 'Geraden sehen: Kontrollfragen zur Parametergleichung',
     'Vier Fragen: der Punkt zu einem Parameterwert, der Richtungsvektor aus zwei Punkten, der Parameterwert des '
     'Stützpunkts und das Tempo einer geradlinigen Bewegung.',
     ['Parametergleichung', 'Richtungsvektor', 'Parameter', 'Tempo', 'Kontrollfragen'], [
         sz('Frage 1',
            'Setz t gleich zwei ein. Erste Zeile: zwei plus zwei mal minus eins gibt null. Zweite Zeile: minus eins plus zwei '
            'mal drei gibt fünf. Der Punkt ist null, fünf.',
            f(G2('g', (2, -1), (-1, 3)), 290, 46, ein=0.05),
            kette(r't = 2\colon\quad ' + b2(r'2 + 2 \cdot (-1)', r'-1 + 2 \cdot 3'), r' = \fc{' + b2(0, 5) + '}', 480, 44, 1.0, '@gibt#2'),
            graf(WK1, GER(WK1, (2, -1), (-1, 3), 1, 5), PKT((2, -1), 5, 0.18), VEK((2, -1), (-1, 3)),
                 mit(VEK((1, 2), (-1, 3)), ein='@Punkt+0.9'),
                 mit(lauf((2, -1), (-1, 3), [[1.0, 0], ['@Punkt', 0], ['@Punkt+0.8', 1], ['@Punkt+0.9', 1], ['@Punkt+1.7', 2]]), ein=1.0), ein=1.0)),
         sz('Frage 2',
            'Der Richtungsvektor führt von A nach B: Spitze minus Anfang. Drei minus minus eins gibt vier, fünf minus zwei '
            'gibt drei. Der Vektor drei, fünf ist der Ortsvektor von B. Er zeigt vom Ursprung nach B, nicht von A nach B.',
            n('@A(-1 \\mid 2)@,  @B(3 \\mid 5)@', 290, 'blau', 46, ein=0.05),
            kette(r'\fb{\overrightarrow{AB}} = ' + b2('3 - (-1)', '5 - 2'), r' = \fb{' + b2(4, 3) + '}', 430, 46, 1.0, '@gibt#2'),
            n('@(3 \\mid 5)@: Ortsvektor von @B@', 600, 'rot', 44, ein='@Ortsvektor'),
            graf(WK1, PKT((-1, 2), 5, 0.18), T(-1.5, 2.6, 'A', 5, 'middle', 34), PKT((3, 5), 5, 0.18), T(3.5, 5.6, 'B', 5, 'middle', 34),
                 mit(VEK((-1, 2), (4, 3)), ein=1.0), mit(S((0, 0), (3, 5), 4, True, 4), ein='@Ortsvektor'), ein=0.05)),
         sz('Frage 3',
            'Für t gleich null fällt der Richtungsvektor weg. Übrig bleibt der Stützvektor: Der Punkt ist der Stützpunkt '
            'vier, eins.',
            f(G2('g', (4, 1), (2, -3)), 290, 46, ein=0.05),
            f(r't = 0\colon\quad ' + b2(4, 1) + r' + 0 \cdot ' + b2(2, -3) + r' = \fc{' + b2(4, 1) + '}', 480, 44, ein=1.0)),
         sz('Frage 4',
            'In jeder Sekunde kommt ein Richtungsvektor dazu. Seine Länge ist die Strecke pro Sekunde: Wurzel aus zwölf im '
            'Quadrat plus fünf im Quadrat, also Wurzel aus hundertneunundsechzig. Das Boot fährt mit dreizehn Metern pro Sekunde.',
            f(r'\text{Boot:}\quad \vec{r}(t) = ' + b2(0, 0) + ' + t' + b2(12, 5), 290, 46, ein=0.05),
            kette(r'|\vec{v}| = \sqrt{12^2 + 5^2} = \sqrt{169}', r' = \fc{13}', 480, 46, 1.0, '@fährt')),
         sz('Merke',
            'Zum Mitnehmen: t einsetzen heisst, jede Zeile einzeln rechnen. Der Richtungsvektor ist Spitze minus Anfang. '
            'Und bei einer Bewegung ist sein Betrag das Tempo.',
            titel('Zum Mitnehmen', 250, 76),
            n('Richtungsvektor: Spitze minus Anfang|Tempo: Betrag des Richtungsvektors', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'Welcher Punkt von g gehört zu t = 2?',
              ['(0 | 5)', '(−2 | 6)', '(1 | 2)'], 0,
              {0: 'Ja.', 1: 'Das ist nur zweimal der Richtungsvektor. Wo beginnt der Weg?', 2: 'Das ist der Punkt zu einem anderen Parameterwert.'},
              sprich='Die Gerade g hat den Stützpunkt zwei, minus eins und den Richtungsvektor minus eins, drei. Welcher Punkt gehört zu t gleich zwei?',
              rueck_sprich={1: 'Das ist nur zweimal der Richtungsvektor. Wo beginnt der Weg?', 2: 'Das ist der Punkt zu einem anderen Parameterwert.'}, k=2),
         wahl('Frage 2', 'Welcher Vektor ist ein Richtungsvektor der Geraden durch A und B?',
              ['(4 | 3)', '(3 | 5)', '(2 | 7)'], 0,
              {0: 'Ja.', 1: 'Von wo nach wo zeigt dieser Vektor?', 2: 'Ein Verbindungsvektor ist eine Differenz.'},
              sprich='Eine Gerade geht durch A minus eins, zwei und B drei, fünf. Welcher Vektor ist ein Richtungsvektor?',
              rueck_sprich={1: 'Von wo nach wo zeigt dieser Vektor?', 2: 'Ein Verbindungsvektor ist eine Differenz.'}, k=0),
         wahl('Frage 3', 'Welcher Parameterwert gehört zum Stützpunkt von g?',
              ['t = 0', 't = 1', 't = 4'], 0,
              {0: 'Ja.', 1: 'Mit t = 1 gehst du schon einen Schritt weg vom Stützpunkt.', 2: 'Die 4 ist eine Koordinate, kein Parameterwert.'},
              sprich='Die Gerade g hat den Stützpunkt vier, eins und den Richtungsvektor zwei, minus drei. Welcher Parameterwert gehört zum Stützpunkt?',
              rueck_sprich={1: 'Mit t gleich eins gehst du schon einen Schritt weg vom Stützpunkt.', 2: 'Die Vier ist eine Koordinate, kein Parameterwert.'}, k=1),
         wahl('Frage 4', 'Längen in Metern, t in Sekunden. Wie schnell fährt das Boot?',
              ['13 m/s', '17 m/s', '60 m/s'], 0,
              {0: 'Ja.', 1: 'Die Länge eines Vektors ist nicht die Summe seiner Komponenten.', 2: 'Gesucht ist die Länge des Vektors, kein Produkt.'},
              sprich='Ein Boot startet im Ursprung und fährt mit dem Richtungsvektor zwölf, fünf. Längen in Metern, t in Sekunden. Wie schnell ist es?',
              rueck_sprich={1: 'Die Länge eines Vektors ist nicht die Summe seiner Komponenten.', 2: 'Gesucht ist die Länge des Vektors, kein Produkt.'}, k=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung: Punktprobe
# g: (−2 | −1) + t·(3 | 2). P(4 | 3): t = 2 und t = 2. Q(7 | 4): t = 3 (→ (7 | 5)) und t = 2.5 (→ (5.5 | 4)).
# Raum: g: (2 | 0 | 1) + t·(1 | 2 | −1), R(5 | 6 | −1): t = 3, 3, 2. Dieselbe Gerade: (4 | 3) + s·(−6 | −4).
W2 = fen(-4, 10, -5, 9)
A2, U2 = (-2, -1), (3, 2)
BILD2 = fl(GER(W2, A2, U2, 1, 5), PKT(A2, 5, 0.18), T(-1.6, -1.95, 'A', 5, 'middle', 34), VEK(A2, U2))
# Raumbild zur Szene «Im Raum»: g: (2 | 0 | 1) + t·(1 | 2 | −1) für 0 ≤ t ≤ 4 und R(5 | 6 | −1). Der Punkt von g zu t = 3 ist
# (5 | 6 | −2), genau eine Einheit unter R. Das Gitter ist nur ein Bezugsboden (Ebene z = −3, darum ohne Achsen): Z2 hebt alles um 3.
R2 = Raum((6, 8, 5), 30)
Z2 = lambda P: (P[0], P[1], P[2] + 3)
BILD2R = fl(R2.boden(achsen=False), R2.gerade(Z2((2, 0, 1)), (1, 2, -1), 1), T(*R2.p(Z2((1.6, -0.8, 1.7))), 'g', 1, 'middle', 34),
            S(R2.p((5, 6, 0)), R2.p(Z2((5, 6, -2))), 5, True, 2))
clip('punktprobe', 3, 'Geraden sehen: Punktprobe mit einem einzigen t',
     'Liegt ein Punkt auf einer Geraden? Jede Zeile liefert einen Parameterwert. Nur wenn alle Zeilen dasselbe t geben, '
     'liegt der Punkt auf der Geraden. Dazu: eine Gerade, viele Gleichungen.',
     ['Punktprobe', 'Parameter', 'Parametergleichung', 'Gerade im Raum', 'Stützpunkt'], [
         sz('Die Frage',
            'Liegt ein Punkt auf einer Geraden? Am Bild lässt sich das nicht immer sicher ablesen. Die Rechnung dazu heisst '
            'Punktprobe. Hier ist die Gerade g, und gefragt ist nach dem Punkt P vier, drei.',
            f(GF('g', A2, U2), 300, 48, ein='@Gerade#2'),
            n('Liegt @P(4 \\mid 3)@ auf @g@?', 480, 'blau', 48, ein='@gefragt'),
            graf(W2, BILD2, mit(PKT((4, 3), 5, 0.18), ein='@gefragt'), mit(T(4.5, 2.3, 'P', 5, 'middle', 34), ein='@gefragt'), ein=0.3)),
         sz('Zeile für Zeile',
            'Setz die Koordinaten von P ein. Das gibt zwei Gleichungen, eine für jede Zeile. Die erste Zeile: minus zwei plus '
            'drei t gleich vier. Also t gleich zwei. Die zweite Zeile: minus eins plus zwei t gleich drei. Wieder t gleich '
            'zwei. Dasselbe t in beiden Zeilen: P liegt auf g.',
            f(b2(4, 3) + ' = ' + b2(-2, -1) + ' + t' + b2(3, 2), 280, 44, ein='@Setz'),
            kette(r'-2 + 3t = 4', r'\quad\Rightarrow\quad \fb{t = 2}', 430, 46, '@erste', '@Also'),
            kette(r'-1 + 2t = 3', r'\quad\Rightarrow\quad \fb{t = 2}', 520, 46, '@Zeile#3', '@gleich#4'),
            n('dasselbe @t@:  @P@ liegt auf @g@', 660, 'gruen', 48, ein='@Dasselbe'),
            graf(W2, BILD2, PKT((4, 3), 5, 0.18), T(4.5, 2.3, 'P', 5, 'middle', 34),
                 mit(lauf(A2, U2, [['@Dasselbe', 0], ['@Dasselbe+0.2', 0], ['@Dasselbe+2.0', 2]], 3, 0.24), ein='@Dasselbe'), ein=0.05)),
         sz('Nicht auf g',
            'Jetzt der Punkt Q sieben, vier. Die erste Zeile gibt t gleich drei. Die zweite Zeile gibt t gleich zwei Komma '
            'fünf. Zwei verschiedene Werte. Die erste Zeile will den Punkt hier, die zweite den Punkt dort. Kein t passt für '
            'beide: Q liegt nicht auf g.',
            n('@Q(7 \\mid 4)@', 280, 'blau', 48, ein=0.5),
            kette(r'-2 + 3t = 7', r'\quad\Rightarrow\quad \fb{t = 3}', 400, 46, '@erste', '@gibt'),
            kette(r'-1 + 2t = 4', r'\quad\Rightarrow\quad \fb{t = 2.5}', 490, 46, '@zweite#2', '@gibt#2'),
            n('verschiedene @t@:  @Q@ liegt nicht auf @g@', 640, 'rot', 46, ein='@Kein'),
            graf(W2, BILD2, PKT((7, 4), 4, 0.18), T(7.6, 3.4, 'Q', 4, 'middle', 34),
                 mit(S((7, 4), (7, 5), 5, True, 3), ein='@will+0.5'), mit(KR((7, 5), 0.3, 2, 0, 5), ein='@will+0.5'),
                 mit(S((7, 4), (5.5, 4), 5, True, 3), ein='@dort'), mit(KR((5.5, 4), 0.3, 2, 0, 5), ein='@dort'), ein=0.05)),
         sz('Im Raum',
            'Im Raum gibt es drei Zeilen, und alle drei müssen dasselbe t liefern. Bei dieser Geraden und dem Punkt R fünf, '
            'sechs, minus eins geben die ersten zwei Zeilen t gleich drei. Die dritte Zeile aber gibt t gleich zwei. '
            'R liegt nicht auf g. Wer nach zwei Zeilen aufhört, übersieht das.',
            f(GF('g', (2, 0, 1), (1, 2, -1)), 265, 42, ein=0.4),
            n('@R(5 \\mid 6 \\mid -1)@', 468, 'blau', 44, ein='@Punkt'),
            f(r'2 + t = 5 \quad\Rightarrow\quad \fb{t = 3}', 550, 44, ein='@ersten'),
            f(r'2t = 6 \quad\Rightarrow\quad \fb{t = 3}', 625, 44, ein='@ersten+0.5'),
            f(r'1 - t = -1 \quad\Rightarrow\quad \fd{t = 2}', 700, 44, ein='@dritte'),
            n('@R@ liegt nicht auf @g@', 800, 'rot', 46, ein='@liegt'),
            graf(Raum.W, BILD2R, mit(PKT(R2.p(Z2((5, 6, -1))), 4, 0.18), ein='@Punkt'),
                 mit(T(R2.p(Z2((5, 6, -1)))[0] + 0.55, R2.p(Z2((5, 6, -1)))[1] + 0.25, 'R', 4, 'middle', 34), ein='@Punkt'),
                 mit(PKT(R2.p(Z2((5, 6, -2))), 1, 0.16), ein='@dritte'),
                 mit(S(R2.p(Z2((5, 6, -2))), R2.p(Z2((5, 6, -1))), 4, dicke=6), ein='@dritte'), ein=0.3)),
         sz('Dieselbe Gerade',
            'Eine Gerade hat viele Gleichungen. Nimm einen anderen Punkt der Geraden als Stützpunkt, hier vier, drei, und '
            'ein Vielfaches des Richtungsvektors, hier minus sechs, minus vier. Die Gleichung sieht anders aus, die Gerade '
            'ist dieselbe. Nur die Parameterwerte sind andere.',
            f(GF('g', A2, U2), 290, 46, ein=0.4),
            f(GF('h', (4, 3), (-6, -4), 's'), 450, 46, ein='@Vielfaches'),
            n('dieselbe Gerade', 610, 'gruen', 50, ein='@dieselbe'),
            graf(W2, BILD2, mit(PKT((4, 3), 5, 0.2), ein='@anderen'), mit(VEK((4, 3.35), (-6, -4), 2, 5), ein='@Vielfaches'), ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Jede Zeile liefert ein t. Nur wenn alle Zeilen dasselbe t liefern, liegt der Punkt auf der '
            'Geraden. Eine einzelne Zeile beweist nichts.',
            titel('Zum Mitnehmen', 250, 76),
            n('Punktprobe:|ein und dasselbe @t@ in allen Zeilen', 400, 'blau', 48, ein='@Nur')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrollfragen
WK2 = fen(-3, 9, -5, 7)
clip('kontrolle-punktprobe', 4, 'Geraden sehen: Kontrollfragen zur Punktprobe',
     'Vier Fragen: eine Punktprobe in der Ebene, die dritte Zeile im Raum, ein neuer Stützpunkt für dieselbe Gerade und eine '
     'Gerade mit einer Null im Richtungsvektor.',
     ['Punktprobe', 'Parametergleichung', 'kollinear', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die erste Zeile: eins plus zwei t gleich sieben, also t gleich drei. Die zweite Zeile: zwei minus t gleich '
            'minus eins, also wieder t gleich drei. Beide Zeilen stimmen überein: P liegt auf g.',
            f(G2('g', (1, 2), (2, -1)) + r',\qquad P(7 \mid -1)', 290, 44, ein=0.05),
            kette(r'1 + 2t = 7', r'\quad\Rightarrow\quad \fb{t = 3}', 470, 44, 1.0, '@also'),
            f(r'2 - t = -1 \quad\Rightarrow\quad \fb{t = 3}', 550, 44, ein='@zweite#2'),
            n('@P@ liegt auf @g@', 680, 'gruen', 46, ein='@Beide'),
            graf(WK2, GER(WK2, (1, 2), (2, -1), 1, 5), PKT((1, 2), 5, 0.18), VEK((1, 2), (2, -1)), PKT((7, -1), 5, 0.18),
                 T(7.6, -1.8, 'P', 5, 'middle', 34), mit(lauf((1, 2), (2, -1), [[1.0, 0], ['@Beide', 0], ['@Beide+1.8', 3]]), ein='@Beide'), ein=1.0)),
         sz('Frage 2',
            'Zwei Zeilen genügen im Raum nicht. Die dritte Zeile: vier minus t gleich drei, das gibt t gleich eins. '
            'Das passt nicht zu t gleich zwei. Q liegt nicht auf g.',
            f(G3('g', (0, 1, 4), (1, 2, -1)) + r',\qquad Q(2 \mid 5 \mid 3)', 300, 42, ein=0.05),
            n('Zeilen 1 und 2:  @t = 2@', 480, 'orange', 44, ein=0.05),
            kette(r'4 - t = 3', r'\quad\Rightarrow\quad \fd{t = 1}', 590, 44, '@dritte', '@gibt'),
            n('@Q@ liegt nicht auf @g@', 710, 'rot', 46, ein='@nicht#3')),
         sz('Frage 3',
            'Als Stützpunkt taugt jeder Punkt der Geraden. Die Punktprobe für fünf, vier: Die erste Zeile gibt t gleich zwei, '
            'die zweite auch. Der Punkt liegt auf g. Bei vier, drei gibt die erste Zeile t gleich eins, die zweite aber t gleich '
            'eins Komma fünf. Und eins, zwei ist der Richtungsvektor, kein Punkt der Geraden.',
            f(G2('g', (3, 0), (1, 2)), 280, 44, ein=0.05),
            kette(r'(5 \mid 4)\colon\ \ 3 + t = 5,\ \ 2t = 4', r'\ \ \Rightarrow\ \ \fb{t = 2}', 440, 40, '@Punktprobe', '@auch'),
            n('@(5 \\mid 4)@ liegt auf @g@', 530, 'gruen', 46, ein='@liegt'),
            kette(r'(4 \mid 3)\colon\ \ 3 + t = 4,\ \ 2t = 3', r'\ \ \Rightarrow\ \ \fd{t = 1,\ t = 1.5}', 640, 40, '@Bei', '@aber'),
            n('@(1 \\mid 2)@: der Richtungsvektor', 750, 'rot', 44, ein='@Richtungsvektor'),
            graf(WK2, GER(WK2, (3, 0), (1, 2), 1, 5), PKT((3, 0), 5, 0.18), VEK((3, 0), (1, 2)), mit(PKT((5, 4), 3, 0.22), ein='@liegt'),
                 mit(PKT((4, 3), 4, 0.18), ein='@Bei'), ein=1.0)),
         sz('Frage 4',
            'Die erste Komponente des Richtungsvektors ist null. Die x-Koordinate bleibt also für jedes t gleich zwei. '
            'Ein Punkt mit der x-Koordinate drei kann nicht auf g liegen. Die beiden anderen Punkte gehören zu t gleich eins '
            'und t gleich minus zwei.',
            f(G3('g', (2, 5, 1), (0, 3, 1)), 300, 44, ein=0.05),
            n('@x = 2@ für jedes @t@', 500, 'orange', 46, ein=1.0),
            n('@(3 \\mid 8 \\mid 2)@ liegt nicht auf @g@', 610, 'rot', 44, ein='@kann')),
         sz('Merke',
            'Zum Mitnehmen: Im Raum entscheidet oft erst die dritte Zeile. Und dieselbe Gerade erkennst du an zwei Dingen: '
            'kollineare Richtungsvektoren und ein gemeinsamer Punkt.',
            titel('Zum Mitnehmen', 250, 76),
            n('dieselbe Gerade:|Richtungsvektoren kollinear|und ein gemeinsamer Punkt', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'Liegt P(7 | −1) auf g?',
              ['ja, mit t = 3', 'nein: t = 3 und t = 1', 'ja, mit t = −1'], 0,
              {0: 'Ja.', 1: 'Rechne die zweite Zeile nochmals: 2 − t = −1.', 2: 'Welches t liefert die erste Zeile?'},
              sprich='Die Gerade g hat den Stützpunkt eins, zwei und den Richtungsvektor zwei, minus eins. Liegt der Punkt P sieben, minus eins auf g?',
              rueck_sprich={1: 'Rechne die zweite Zeile nochmals: zwei minus t gleich minus eins.', 2: 'Welches t liefert die erste Zeile?'}, k=1),
         wahl('Frage 2', 'Was machst du jetzt?',
              ['dritte Zeile prüfen', 'aufhören: Q liegt auf g', 'erste Zeile nochmals'], 0,
              {0: 'Ja.', 1: 'Noch nicht: Eine Zeile fehlt.', 2: 'Die Zeilen 1 und 2 stimmen schon.'},
              sprich='Eine Gerade im Raum und ein Punkt Q. Die ersten zwei Zeilen geben beide t gleich zwei. Was jetzt?',
              rueck_sprich={1: 'Noch nicht: Eine Zeile fehlt.', 2: 'Die Zeilen eins und zwei stimmen schon.'}, k=0),
         wahl('Frage 3', 'Welcher Punkt taugt als neuer Stützpunkt von g?',
              ['(5 | 4)', '(4 | 3)', '(1 | 2)'], 0,
              {0: 'Ja.', 1: 'Punktprobe: Geben beide Zeilen dasselbe t?', 2: 'Das sind die Zahlen des Richtungsvektors.'},
              sprich='Die Gleichung von g steht da. Welcher der drei Punkte taugt als neuer Stützpunkt?',
              rueck_sprich={1: 'Punktprobe: Geben beide Zeilen dasselbe t?', 2: 'Das sind die Zahlen des Richtungsvektors.'}, k=2),
         wahl('Frage 4', 'Welcher Punkt kann nicht auf g liegen?',
              ['(3 | 8 | 2)', '(2 | 8 | 2)', '(2 | −1 | −1)'], 0,
              {0: 'Ja.', 1: 'Setz t = 1 ein.', 2: 'Setz t = −2 ein.'},
              sprich='Die Gleichung der Geraden g steht im Bild. Welcher der drei Punkte kann nicht auf g liegen?',
              rueck_sprich={1: 'Setz t gleich eins ein.', 2: 'Setz t gleich minus zwei ein.'}, k=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung: gegenseitige Lage
# g: (2 | 1 | 0) + t·(1 | 2 | 1), h: (1 | 9 | 5) + s·(2 | −1 | −1): t = 3, s = 2, S(5 | 7 | 3). h um 1 gehoben: (1 | 9 | 6) →
# Zeilen (I), (II) geben wieder s = 2, t = 3, Zeile (III) 3 ≠ 4: windschief. Derselbe Buchstabe: (I) t = 1, (II) 3 ≠ 8.
# Parallele k: (5 | 0 | 1) + r·(1 | 2 | 1); um (−3 | 1 | −1) verschoben liegt sie auf g.
R3 = Raum((8, 10, 6), 28, -60, hub=1.0)
A3, U3, B3, V3 = (2, 1, 0), (1, 2, 1), (1, 9, 5), (2, -1, -1)
S3 = (5, 7, 3)
DREH3 = [[0.3, {'w': 28, 'c': 0}], ['@angehoben', {'w': 28, 'c': 0}], ['@angehoben+1.6', {'w': 28, 'c': 1}],
         ['@Dreht-2.2', {'w': 28, 'c': 1}], ['@Dreht+1.4', {'w': -60, 'c': 1}]]


def par3():
    """Parallele k als Strecke mit Schatten; sie fährt auf g und wieder zurück."""
    a, b = (5, 0, 1), (8, 6, 4)
    a2, b2_ = (2, 1, 0), (5, 7, 3)
    hin = {'von': r3(R3.p(a2)), 'bis': r3(R3.p(b2_))}
    weg = {'von': r3(R3.p(a)), 'bis': r3(R3.p(b))}
    return [mit(S(R3.p(a), R3.p(b), 5, dicke=6), ein='@parallel',
                bewegung=[['@identisch#2-1.4', weg], ['@identisch#2', hin], ['@Sonst-0.2', hin], ['@Sonst+1.2', weg]])]


def luecke3():
    """Über dem Kreuzungspunkt der Schatten (5 | 7 | 0): g in der Höhe 3, h in der Höhe 3 + c. Lot gestrichelt, Lücke rot."""
    unten, aufg, aufh = R3.pf((5, 7, 0)), R3.pf(S3), R3.pf(S3, 1.0)
    return [dict(art='strecke', von=unten, bis=aufg, farbe=5, dicke=2, gestrichelt=True, parameter=DREH3, ein='@angehoben'),
            dict(art='strecke', von=aufg, bis=aufh, farbe=4, dicke=7, parameter=DREH3, ein='@angehoben'),
            dict(art='kreis', m=aufg, r=0.13, farbe=1, fuellung=1, dicke=2, parameter=DREH3, ein='@angehoben'),
            dict(art='kreis', m=aufh, r=0.13, farbe=5, fuellung=1, dicke=2, parameter=DREH3, ein='@angehoben')]


GL3 = [f(r'\text{(I)}\quad 2 + t = 1 + 2s', 540, 44, ein='@drei'),
       f(r'\text{(II)}\quad 1 + 2t = 9 - s', 620, 44, ein='@drei+0.4'),
       f(r'\text{(III)}\quad t = 5 - s', 700, 44, ein='@drei+0.8')]
clip('lage', 5, 'Geraden sehen: vier Lagen, ein Fahrplan',
     'Identisch, echt parallel, schneidend oder windschief: erst die Richtungsvektoren vergleichen, dann Punktprobe oder '
     'Gleichsetzen mit zwei Parametern. Die dritte Zeile entscheidet — eine Gerade wird angehoben, die Ansicht dreht sich.',
     ['gegenseitige Lage', 'windschief', 'Schnittpunkt', 'Gleichsetzen', 'parallel', 'identisch'], [
         sz('Vier Lagen',
            'Zwei Geraden im Raum können auf vier Arten zueinander liegen: identisch, echt parallel, schneidend oder '
            'windschief. Welche Lage vorliegt, entscheidet eine Rechnung in fester Reihenfolge.',
            titel('Vier Lagen', 250, 76),
            n('identisch', 380, 'blau', 48, ein='@identisch'), n('echt parallel', 460, 'blau', 48, ein='@echt'),
            n('schneidend', 540, 'gruen', 48, ein='@schneidend'), n('windschief', 620, 'rot', 48, ein='@windschief')),
         sz('Erst die Richtung',
            'Erster Schritt: Vergleich die Richtungsvektoren. Ist der eine ein Vielfaches des anderen, sind die Geraden '
            'parallel oder sogar identisch. Dann entscheidet die Punktprobe: Liegt der Stützpunkt der einen auf der '
            'anderen, sind sie identisch. Sonst echt parallel.',
            n('1. Richtungsvektoren vergleichen', 290, 'orange', 44, ein='@Vergleich'),
            n('kollinear:|parallel oder identisch', 400, 'blau', 44, ein='@Vielfaches'),
            n('2. Punktprobe mit dem Stützpunkt', 580, 'orange', 44, ein='@Punktprobe'),
            graf(Raum.W, R3.boden(), R3.gerade(A3, U3, 1), mit(T(*R3.p((6.9, 10.6, 4.9)), 'g', 1, 'middle', 34)), par3(), ein=0.3)),
         sz('Gleichsetzen',
            'Sind die Richtungsvektoren nicht kollinear, setz die Geraden gleich. Wichtig: Jede Gerade bekommt ihren eigenen '
            'Parameter, t für g und s für h. Das gibt drei Gleichungen für zwei Unbekannte.',
            f(GF('g', A3, U3), 290, 38, ein='@setz'),
            f(GF('h', B3, V3, 's'), 290, 38, ein='@setz', x=620),
            *GL3),
         sz('Lösen und prüfen',
            'Lös zwei der Gleichungen, hier die erste und die dritte: s gleich zwei, t gleich drei. Dann die Probe in der '
            'Gleichung, die noch nicht gebraucht wurde: links sieben, rechts sieben. Sie stimmt. Die Geraden schneiden sich, '
            'im Punkt fünf, sieben, drei.',
            f(r'\text{(I), (III)}\colon\quad 7 - s = 1 + 2s', 290, 42, ein='@erste'),
            f(r'\fb{s = 2},\quad \fb{t = 3}', 370, 46, ein='@gleich#2'),
            f(r'\text{(II)}\colon\quad 1 + 2 \cdot 3 = 7,\qquad 9 - 2 = 7', 500, 42, ein='@links'),
            n('schneidend:  @S(5 \\mid 7 \\mid 3)@', 640, 'gruen', 48, ein='@schneiden'),
            graf(Raum.W, R3.boden(), R3.gerade(A3, U3, 1), R3.gerade(B3, V3, 5), T(*R3.p((6.9, 10.6, 4.9)), 'g', 1, 'middle', 34),
                 T(*R3.p((-0.5, 9.6, 6.1)), 'h', 5, 'middle', 34), mit(PKT(R3.p(S3), 3, 0.2), ein='@schneiden'),
                 mit(T(R3.p(S3)[0] + 0.75, R3.p(S3)[1] - 0.15, 'S', 3, 'middle', 36), ein='@schneiden'), ein=0.3)),
         sz('Windschief',
            'Jetzt wird h um eine Einheit angehoben. Die erste und die zweite Gleichung bleiben, also wieder s gleich zwei '
            'und t gleich drei. Aber die dritte verlangt drei gleich vier. Ein Widerspruch: kein gemeinsamer Punkt. '
            'Die Geraden sind windschief. Wo sich die Schatten kreuzen, liegt h jetzt eine Einheit über g. Dreht sich die Ansicht, '
            'siehst du die Lücke.',
            f(GF('h', (1, 9, r'\fd{6}'), V3, 's'), 280, 42, ein='@angehoben'),
            f(r'\text{(I), (II)}\colon\quad \fb{s = 2},\ \fb{t = 3}', 530, 42, ein='@also'),
            f(r'\text{(III)}\colon\quad t = 6 - s\colon\ \ \fd{3 = 4}', 610, 44, ein='@dritte'),
            n('Widerspruch: windschief', 730, 'rot', 48, ein='@windschief'),
            graf(Raum.W, R3.boden(DREH3), R3.gerade(A3, U3, 1, dyn=DREH3), R3.gerade(B3, V3, 5, dyn=DREH3, dz=1.0), luecke3(),
                 dict(art='text', bei=R3.pf((6.9, 10.6, 4.9)), text='g', farbe=1, anker='middle', groesse=34, kursiv=True, parameter=DREH3),
                 dict(art='text', bei=R3.pf((-0.5, 9.6, 6.1), 1.0), text='h', farbe=5, anker='middle', groesse=34, kursiv=True, parameter=DREH3), ein=0.05)),
         sz('Derselbe Buchstabe',
            'Ein häufiger Fehler: für beide Geraden denselben Buchstaben nehmen. Dann verlangt man, dass beide den '
            'Schnittpunkt mit demselben Parameterwert erreichen, bei zwei Bewegungen also zur selben Zeit. Bei den schneidenden Geraden von vorhin gäbe die erste '
            'Zeile t gleich eins, und die zweite Zeile wäre falsch: drei ist nicht acht. Man hielte die Geraden für '
            'windschief, obwohl sie sich schneiden.',
            n('Fehler: zweimal @t@', 290, 'rot', 48, ein='@Fehler'),
            n('hiesse: derselbe Parameterwert in @S@', 350, 'blau', 38, ein='@demselben'),
            f(r'2 + t = 1 + 2t \quad\Rightarrow\quad t = 1', 420, 44, ein='@erste'),
            f(r'1 + 2t = 9 - t\colon\quad \fd{3 \neq 8}', 510, 44, ein='@falsch-1.3'),
            n('falscher Schluss: «windschief»', 650, 'rot', 44, ein='@hielte')),
         sz('In der Ebene',
            'In der Ebene gibt es nur zwei Zeilen. Sind die Richtungen nicht kollinear, hat das System immer eine Lösung: '
            'Die Geraden schneiden sich. Windschief gibt es nur im Raum.',
            n('Ebene: zwei Zeilen, zwei Unbekannte', 320, 'blau', 46, ein='@zwei'),
            n('nicht kollinear: immer schneidend', 440, 'gruen', 46, ein='@immer'),
            n('windschief: nur im Raum', 560, 'rot', 46, ein='@Windschief')),
         sz('Merke',
            'Zum Mitnehmen: erst die Richtungen, dann Punktprobe oder Gleichsetzen. Zwei Parameter. Und die dritte Zeile nie '
            'weglassen.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. Richtungen vergleichen|2. Punktprobe oder Gleichsetzen|zwei Parameter, dritte Zeile prüfen', 390, 'blau', 46, ein='@erst')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrollfragen
WK3 = fen(-2, 10, -3, 9)
clip('kontrolle-lage', 6, 'Geraden sehen: Kontrollfragen zur Lage',
     'Vier Fragen: was kollineare Richtungsvektoren bedeuten, ein Widerspruch in der dritten Zeile, ein Schnittpunkt in '
     'der Ebene und zwei Flugbahnen, die sich kreuzen.',
     ['gegenseitige Lage', 'windschief', 'Schnittpunkt', 'parallel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der zweite Richtungsvektor ist das Minus-Zweifache des ersten. Die Geraden sind also parallel oder identisch. '
            'Welches von beiden, entscheidet die Punktprobe: Die erste Zeile gibt t gleich eins Komma fünf, die zweite t '
            'gleich minus vier. Der Stützpunkt von h liegt nicht auf g: echt parallel.',
            f(G3('g', (1, 0, 2), (2, -1, 3)), 280, 38, ein=0.05),
            f(G3('h', (4, 4, 0), (-4, 2, -6), 's'), 280, 38, ein=0.05, x=620),
            f(p3(-4, 2, -6) + r' = -2 \cdot ' + p3(2, -1, 3), 470, 34, ein=1.0),
            f(r'1 + 2t = 4 \Rightarrow \fb{t = 1.5},\qquad -t = 4 \Rightarrow \fd{t = -4}', 640, 40, ein='@Punktprobe'),
            n('echt parallel', 740, 'blau', 48, ein='@echt')),
         sz('Frage 2',
            'Die dritte Zeile widerspricht. Es gibt kein Paar t und s, das alle drei Zeilen erfüllt: kein gemeinsamer '
            'Punkt. Parallel sind die Geraden auch nicht. Sie sind windschief.',
            n('Richtungsvektoren nicht kollinear', 290, 'blau', 44, ein=0.05),
            n('Zeilen 1 und 2:  @t = 2@, @s = 1@', 390, 'orange', 44, ein=0.05),
            n('Zeile 3:  @5 = 7@', 490, 'rot', 44, ein=0.05),
            n('kein gemeinsamer Punkt', 630, 'rot', 46, ein='@kein#2'),
            n('nicht parallel: windschief', 710, 'rot', 46, ein='@Sie')),
         sz('Frage 3',
            'Gleichsetzen gibt zwei Gleichungen. Zählst du sie zusammen, fällt s weg: zwei plus drei t gleich acht, also t '
            'gleich zwei. Eingesetzt in g: der Punkt drei, fünf. Mit s gleich minus drei liefert h denselben Punkt.',
            f(G2('g', (1, 1), (1, 2)), 270, 42, ein=0.05),
            f(G2('h', (6, 2), (1, -1), 's'), 270, 42, ein=0.05, x=560),
            f(r'1 + t = 6 + s,\qquad 1 + 2t = 2 - s', 430, 42, ein=1.0),
            kette(r'2 + 3t = 8 \quad\Rightarrow\quad \fb{t = 2}', r',\ \fb{s = -3}', 520, 42, '@Zählst', '@Mit'),
            n('@S(3 \\mid 5)@', 650, 'gruen', 50, ein='@Punkt'),
            graf(WK3, GER(WK3, (1, 1), (1, 2), 1, 5), GER(WK3, (6, 2), (1, -1), 5, 5), T(4.9, 7.4, 'g', 1, 'middle', 34), T(8.4, 0.4, 'h', 5, 'middle', 34),
                 mit(PKT((3, 5), 3, 0.22), ein='@Punkt'), mit(T(3.7, 5.2, 'S', 3, 'middle', 34), ein='@Punkt'), ein=1.0)),
         sz('Frage 4',
            'Die Bahnen schneiden sich, aber die Flugzeuge sind zu verschiedenen Zeiten dort. Für einen Zusammenstoss '
            'müssten beide zur selben Zeit im Schnittpunkt sein.',
            n('Flugzeug 1:  @t = 4@ in @S@', 300, 'blau', 46, ein=0.05),
            n('Flugzeug 2:  @t = 6@ in @S@', 390, 'blau', 46, ein=0.05),
            n('Bahnen schneiden sich —|kein Zusammenstoss', 540, 'gruen', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Kollinear heisst parallel oder identisch, nie schneidend. Nicht kollinear heisst schneidend oder '
            'windschief. Und bei Bewegungen zählt, ob die Zeiten übereinstimmen.',
            titel('Zum Mitnehmen', 250, 76),
            n('kollinear: parallel oder identisch|nicht kollinear: schneidend oder windschief', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'Richtungen verglichen: Was folgt?',
              ['parallel oder identisch', 'schneidend oder windschief', 'sicher identisch'], 0,
              {0: 'Ja.', 1: 'Ist ein Richtungsvektor ein Vielfaches des anderen?', 2: 'Dafür fehlt noch die Punktprobe.'},
              sprich='Zwei Geraden im Raum. Was weisst du nach dem Vergleich der Richtungsvektoren?',
              rueck_sprich={1: 'Ist ein Richtungsvektor ein Vielfaches des anderen?', 2: 'Dafür fehlt noch die Punktprobe.'}, k=0),
         wahl('Frage 2', 'Wie liegen die beiden Geraden zueinander?',
              ['windschief', 'schneidend', 'echt parallel'], 0,
              {0: 'Ja.', 1: 'Gibt es ein Paar t und s, das alle drei Zeilen erfüllt?', 2: 'Parallel wären sie nur mit kollinearen Richtungsvektoren.'},
              sprich='Die Richtungsvektoren sind nicht kollinear. Zwei Zeilen geben t gleich zwei und s gleich eins. Die dritte Zeile lautet damit fünf gleich sieben. Wie liegen die Geraden?',
              rueck_sprich={1: 'Gibt es ein Paar t und s, das alle drei Zeilen erfüllt?', 2: 'Parallel wären sie nur mit kollinearen Richtungsvektoren.'}, k=1),
         wahl('Frage 3', 'Rechne: Wo schneiden sich g und h?',
              ['(3 | 5)', '(5 | 3)', '(2 | 3)'], 0,
              {0: 'Ja.', 1: 'Prüf den Punkt in beiden Geraden.', 2: 'Dieser Punkt liegt auf g. Liegt er auch auf h?'},
              sprich='Zwei Geraden in der Ebene. Rechne: Wo schneiden sich g und h?',
              rueck_sprich={1: 'Prüf den Punkt in beiden Geraden.', 2: 'Dieser Punkt liegt auf g. Liegt er auch auf h?'}, k=2),
         wahl('Frage 4', 'Die Flugbahnen schneiden sich in S. Stossen die Flugzeuge zusammen?',
              ['nein', 'ja', 'je nach Tempo'], 0,
              {0: 'Richtig: verschiedene Zeiten.', 1: 'Vergleich die beiden Zeiten.', 2: 'Die Zeiten sind schon bekannt.'},
              sprich='Zwei Flugbahnen schneiden sich im Punkt S. Flugzeug eins ist bei t gleich vier in S, Flugzeug zwei bei t gleich sechs. Stossen sie zusammen?',
              rueck_sprich={1: 'Vergleich die beiden Zeiten.', 2: 'Die Zeiten sind schon bekannt.'}, k=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung: Schnittwinkel
# u = (4 | 1), v = (−2 | 3): u·v = −5, |u| = √17, |v| = √13; Winkel zwischen den Vektoren 109.65°, Schnittwinkel 70.35°.
# Richtungen: u 14.04°, v 123.69°, −v 303.69°, −u 194.04°. Senkrecht: (3 | 2)·(−2 | 3) = 0.
W4 = fen(-6, 6, -6, 6)
O, U4, V4 = (0, 0), (4, 1), (-2, 3)
WU, WV = math.degrees(math.atan2(1, 4)), math.degrees(math.atan2(3, -2))
LIN4 = fl(GER(W4, O, U4, 1, 5), GER(W4, O, V4, 5, 5), T(5.4, 2.0, 'g', 1, 'middle', 34), T(-3.2, 5.6, 'h', 5, 'middle', 34))
clip('schnittwinkel', 7, 'Geraden sehen: der Schnittwinkel und der Betrag im Zähler',
     'An einer Kreuzung entstehen zwei Winkel; der Schnittwinkel ist der kleinere. Der Winkel zwischen den '
     'Richtungsvektoren kann stumpf sein — ein Vektor dreht sich um, die Gerade bleibt. Der Betrag im Zähler löst das.',
     ['Schnittwinkel', 'Skalarprodukt', 'Richtungsvektor', 'senkrecht', 'Betrag'], [
         sz('Zwei Winkel',
            'Schneiden sich zwei Geraden, entstehen an der Kreuzung im Allgemeinen zwei verschiedene Winkel. Zusammen geben sie '
            'hundertachtzig Grad. Als Schnittwinkel gilt der kleinere der beiden. Er ist höchstens neunzig Grad.',
            n('zwei Winkel, zusammen @180^\\circ@', 300, 'blau', 46, ein='@Zusammen'),
            n('Schnittwinkel @\\varphi@: der kleinere', 420, 'gruen', 46, ein='@Schnittwinkel'),
            f(r'0^\circ \leq \fc{\varphi} \leq 90^\circ', 540, 50, ein='@höchstens'),
            graf(W4, LIN4, mit(WI(O, WU, WV, 2, 70), ein='@zwei', aus='@Schnittwinkel'), mit(WI(O, WV, WU + 180, 3, 70), ein='@verschiedene'), ein=0.3)),
         sz('Richtungsvektoren',
            'Der Winkel hängt nur von den Richtungen ab. Nimm also die Richtungsvektoren u und v und rechne wie beim Winkel '
            'zwischen zwei Vektoren: Skalarprodukt geteilt durch das Produkt der Beträge. Hier ist das Skalarprodukt minus fünf.',
            f(r'\fb{\vec{u} = ' + b2(4, 1) + r'},\qquad \fb{\vec{v} = ' + b2(-2, 3) + '}', 300, 46, ein='@Richtungsvektoren'),
            kette(r'\vec{u} \cdot \vec{v} = 4 \cdot (-2) + 1 \cdot 3', r' = \fd{-5}', 480, 44, '@Skalarprodukt', '@minus'),
            graf(W4, LIN4, mit(VEK(O, U4), ein='@Richtungsvektoren'), mit(VEK(O, V4), ein='@Richtungsvektoren'), ein=0.05)),
         sz('Stumpf',
            'Mit minus fünf wird der Kosinus negativ, und der Winkel zwischen den Vektoren ist stumpf: rund hundertneun '
            'Komma sechs fünf Grad. Das ist der grössere der beiden Winkel an der Kreuzung, nicht der Schnittwinkel.',
            f(r'\dfrac{\vec{u} \cdot \vec{v}}{|\vec{u}| \cdot |\vec{v}|} = \dfrac{-5}{\sqrt{17} \cdot \sqrt{13}}', 310, 44, ein='@wird'),
            n('Winkel zwischen den Vektoren:|@\\approx 109.65^\\circ@', 500, 'orange', 46, ein='@rund'),
            n('nicht der Schnittwinkel', 660, 'rot', 46, ein='@nicht'),
            graf(W4, LIN4, VEK(O, U4), VEK(O, V4), mit(WI(O, WU, WV, 2, 70), ein='@stumpf'), ein=0.05)),
         sz('Umdrehen',
            'Dreh den Vektor v um. Minus v beschreibt dieselbe Gerade h. Aber jetzt ist der Winkel zwischen den Vektoren '
            'spitz: siebzig Komma drei fünf Grad. Die Gerade ist gleich geblieben, der Winkel zwischen den Vektoren nicht.',
            n('@-\\vec{v}@: dieselbe Gerade @h@', 300, 'blau', 46, ein='@Minus'),
            n('Winkel zwischen @\\vec{u}@ und @-\\vec{v}@:|@\\approx 70.35^\\circ@', 430, 'gruen', 46, ein='@spitz'),
            graf(W4, LIN4, VEK(O, U4),
                 mit(VEK(O, V4), um=[0, 0], bewegung=[[0.3, {'drehung': 0}], ['@Dreh', {'drehung': 0}], ['@Dreh+2.0', {'drehung': 180}]]),
                 mit(WI(O, WU, WV, 2, 70), aus='@Dreh'), mit(WI(O, WV + 180, WU + 360, 3, 70), ein='@spitz'), ein=0.05)),
         sz('Betrag',
            'Damit immer der kleinere Winkel herauskommt, steht im Zähler der Betrag des Skalarprodukts. Dann ist der Kosinus '
            'nie negativ, und der Winkel liegt zwischen null und neunzig Grad. Hier: fünf durch Wurzel aus siebzehn mal '
            'Wurzel aus dreizehn, also rund siebzig Komma drei fünf Grad.',
            f(r'\cos\fc{\varphi} = \dfrac{\fd{|}\vec{u} \cdot \vec{v}\fd{|}}{|\vec{u}| \cdot |\vec{v}|}', 310, 50, ein='@Betrag'),
            kette(r'\cos\varphi = \dfrac{5}{\sqrt{17} \cdot \sqrt{13}}', r'\quad\Rightarrow\quad \fc{\varphi \approx 70.35^\circ}', 530, 42, '@Hier', '@rund'),
            graf(W4, LIN4, VEK(O, U4), VEK(O, (-V4[0], -V4[1])), WI(O, WV + 180, WU + 360, 3, 70), ein=0.05)),
         sz('Senkrecht',
            'Ein Sonderfall braucht keinen Rechner: Ist das Skalarprodukt der Richtungsvektoren null, stehen die Geraden '
            'senkrecht aufeinander. Zum Beispiel bei drei, zwei und minus zwei, drei.',
            f(b2(3, 2) + r' \cdot ' + b2(-2, 3) + r' = -6 + 6 = \fc{0}', 320, 46, ein='@Beispiel'),
            n('Skalarprodukt null: senkrecht', 500, 'gruen', 46, ein='@senkrecht'),
            graf(W4, GER(W4, O, (3, 2), 1, 5), GER(W4, O, (-2, 3), 5, 5), mit(VEK(O, (3, 2)), ein='@Beispiel'), mit(VEK(O, (-2, 3)), ein='@Beispiel'),
                 mit(RW(O, math.degrees(math.atan2(2, 3)), math.degrees(math.atan2(3, -2)), 3), ein='@senkrecht'), ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Der Schnittwinkel ist höchstens neunzig Grad. Darum steht im Zähler der Betrag. Ein stumpfes '
            'Ergebnis ist der Winkel zwischen den Vektoren, nicht der Schnittwinkel.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'\cos\fc{\varphi} = \dfrac{|\vec{u} \cdot \vec{v}|}{|\vec{u}| \cdot |\vec{v}|}', 420, 54, ein='@Betrag')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrollfragen
WK4 = dict(fen(-6, 6, -6, 6), achsen=False, raster=False)
UK4 = (4 * math.cos(rad(10)), 4 * math.sin(rad(10)))
VK4 = (4 * math.cos(rad(140)), 4 * math.sin(rad(140)))
clip('kontrolle-schnittwinkel', 8, 'Geraden sehen: Kontrollfragen zum Schnittwinkel',
     'Vier Fragen: vom stumpfen Winkel zum Schnittwinkel, senkrechte Geraden, wozu der Betrag im Zähler steht und ein '
     'Kosinus im Kopf.',
     ['Schnittwinkel', 'Skalarprodukt', 'senkrecht', 'Betrag', 'Kontrollfragen'], [
         sz('Frage 1',
            'Hundertdreissig Grad ist stumpf, also der grössere Winkel an der Kreuzung. Der Schnittwinkel ist die Ergänzung '
            'auf hundertachtzig Grad: fünfzig Grad.',
            n('Winkel zwischen den Vektoren:  @130^\\circ@', 300, 'orange', 44, ein=0.05),
            kette(r'\fc{\varphi} = 180^\circ - 130^\circ', r' = \fc{50^\circ}', 460, 48, '@Ergänzung', '@Ergänzung+1.8', aus='@Ergänzung+2.1'),
            graf(WK4, GER(WK4, O, UK4, 1, 5), GER(WK4, O, VK4, 5, 5), VEK(O, UK4), VEK(O, VK4), WI(O, 10, 140, 2, 80),
                 T(0.5, 2.6, '130°', 2, 'middle', 30, kursiv=False), mit(WI(O, 140, 190, 3, 110), ein='@Ergänzung+1.8'),
                 mit(T(-3.4, 0.95, '50°', 3, 'middle', 30, kursiv=False), ein='@Ergänzung+1.8'), ein=0.05)),
         sz('Frage 2',
            'Das Skalarprodukt: zwei mal eins, plus eins mal zwei, plus minus zwei mal zwei. Das gibt zwei plus zwei minus '
            'vier, also null. Die Geraden stehen senkrecht aufeinander.',
            f(r'\vec{u} = ' + p3(2, 1, -2) + r',\qquad \vec{v} = ' + p3(1, 2, 2), 310, 44, ein=0.05),
            kette(r'\vec{u} \cdot \vec{v} = 2 + 2 - 4', r' = \fc{0}', 520, 46, 1.0, '@also'),
            n('senkrecht', 640, 'gruen', 50, ein='@senkrecht')),
         sz('Frage 3',
            'Ohne Betrag kann der Kosinus negativ werden. Dann käme ein stumpfer Winkel heraus. Mit dem Betrag ist der '
            'Kosinus nie negativ, und der Winkel bleibt bei höchstens neunzig Grad.',
            f(r'\cos\varphi = \dfrac{\fd{|}\vec{u} \cdot \vec{v}\fd{|}}{|\vec{u}| \cdot |\vec{v}|}', 320, 50, ein=0.05),
            n('@\\cos\\varphi \\geq 0@, also @\\varphi \\leq 90^\\circ@', 540, 'gruen', 46, ein=1.0)),
         sz('Frage 4',
            'Im Zähler steht der Betrag von minus sechs, also sechs. Im Nenner drei mal vier, also zwölf. Sechs Zwölftel '
            'sind null Komma fünf. Der Schnittwinkel ist sechzig Grad.',
            n('@\\vec{u} \\cdot \\vec{v} = -6@,  @|\\vec{u}| = 3@,  @|\\vec{v}| = 4@', 300, 'blau', 44, ein=0.05),
            kette(r'\cos\varphi = \dfrac{|-6|}{3 \cdot 4} = \dfrac{6}{12}', r' = \fc{0.5}', 470, 46, 1.0, '@sind'),
            n('@\\varphi = 60^\\circ@', 640, 'gruen', 48, ein='@Schnittwinkel')),
         sz('Merke',
            'Zum Mitnehmen: Stumpf heisst, du hast den Winkel zwischen den Vektoren. Der Schnittwinkel ist dann '
            'hundertachtzig Grad minus dieser Winkel. Und Skalarprodukt null heisst senkrecht.',
            titel('Zum Mitnehmen', 250, 76),
            n('stumpfes Ergebnis:  @180^\\circ - \\ldots@|Skalarprodukt null: senkrecht', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'Wie gross ist der Schnittwinkel der beiden Geraden?',
              ['50°', '130°', '40°'], 0,
              {0: 'Ja.', 1: 'Wie gross kann ein Schnittwinkel höchstens sein?', 2: 'Die beiden Winkel an der Kreuzung geben zusammen 180°.'},
              sprich='Der Winkel zwischen den Richtungsvektoren zweier Geraden ist hundertdreissig Grad. Wie gross ist der Schnittwinkel der Geraden?',
              rueck_sprich={1: 'Wie gross kann ein Schnittwinkel höchstens sein?', 2: 'Die beiden Winkel an der Kreuzung geben zusammen hundertachtzig Grad.'}, k=1),
         wahl('Frage 2', 'Zwei Geraden mit diesen Richtungsvektoren schneiden sich. Wie stehen sie zueinander?',
              ['senkrecht', 'unter 45°', 'unter 60°'], 0,
              {0: 'Ja.', 1: 'Rechne das Skalarprodukt aus.', 2: 'Rechne das Skalarprodukt aus.'},
              sprich='Zwei Geraden schneiden sich. Ihre Richtungsvektoren siehst du im Bild. Wie stehen die Geraden zueinander?',
              rueck_sprich={1: 'Rechne das Skalarprodukt aus.', 2: 'Rechne das Skalarprodukt aus.'}, k=2),
         wahl('Frage 3', 'Wozu steht im Zähler der Betrag?',
              ['damit φ ≤ 90° wird', 'damit φ grösser wird', 'wegen des Nenners'], 0,
              {0: 'Ja.', 1: 'Was macht der Betrag aus einem negativen Wert?', 2: 'Längen sind nie negativ. Und der Zähler?'},
              sprich='Wozu steht im Zähler der Formel für den Schnittwinkel der Betrag?',
              rueck_sprich={1: 'Was macht der Betrag aus einem negativen Wert?', 2: 'Längen sind nie negativ. Und der Zähler?'}, k=0),
         wahl('Frage 4', 'u · v = −6, |u| = 3, |v| = 4. Welchen Wert hat cos φ für den Schnittwinkel φ?',
              ['0.5', '−0.5', '2'], 0,
              {0: 'Ja.', 1: 'Denk an den Betrag im Zähler.', 2: 'Was steht im Zähler, was im Nenner?'},
              sprich='Das Skalarprodukt ist minus sechs, die Beträge sind drei und vier. Welchen Wert hat der Kosinus des Schnittwinkels?',
              rueck_sprich={1: 'Denk an den Betrag im Zähler.', 2: 'Was steht im Zähler, was im Nenner?'}, k=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung: Lotfusspunkt
# g: (1 | −2) + t·(1 | 2), P(6 | 3): PF = (t − 5 | 2t − 5), PF·u = 5t − 15 = 0 → t = 3, F(4 | 4), PF = (−2 | 1), d = √5 ≈ 2.24.
# Abstand zum Stützpunkt: √50 ≈ 7.07.
W5 = fen(-3, 9, -4, 8)
A5, U5, P5, F5 = (1, -2), (1, 2), (6, 3), (4, 4)
BILD5 = fl(GER(W5, A5, U5, 1, 5), PKT(A5, 5, 0.16), T(0.4, -2.0, 'A', 5, 'middle', 32), PKT(P5, 5, 0.18), T(6.5, 2.5, 'P', 5, 'middle', 34))
LOT5 = fl(S(P5, F5, 3, dicke=6), PKT(F5, 3, 0.2), T(3.45, 4.45, 'F', 3, 'middle', 34),
          RW(F5, math.degrees(math.atan2(-2, -1)), math.degrees(math.atan2(-1, 2)), 3))
SUCH5 = [[0.3, 0.5], ['@Weg+0.6', 0.5], ['@Weg+3.4', 4.6], ['@wieder-0.4', 4.6], ['@wieder+1.3', 3]]


def such5():
    par = [[t, {'q': q}] for t, q in SUCH5]
    fx, fy = '1+1*q', '-2+2*q'
    return [dict(art='strecke', von=list(P5), bis=[fx, fy], farbe=2, dicke=5, gestrichelt=True, parameter=par),
            dict(art='kreis', m=[fx, fy], r=0.2, farbe=3, fuellung=1, dicke=2, parameter=par)]


clip('lot', 9, 'Geraden sehen: der kürzeste Weg zur Geraden',
     'Ein Punkt wandert auf der Geraden; die Verbindung zu P wird kürzer und wieder länger. Am kürzesten ist sie, wo sie '
     'senkrecht steht: Lotfusspunkt über das Skalarprodukt, Abstand als Betrag.',
     ['Abstand Punkt–Gerade', 'Lotfusspunkt', 'Skalarprodukt', 'Lotbedingung', 'Betrag'], [
         sz('Kürzester Weg',
            'Wie weit ist der Punkt P von der Geraden g entfernt? Gemeint ist der kürzeste Weg. Probier Punkte auf der '
            'Geraden durch: Die Verbindung wird kürzer und dann wieder länger.',
            f(GF('g', A5, U5) + r',\qquad P(6 \mid 3)', 300, 44, ein=0.6),
            n('Abstand: der kürzeste Weg', 480, 'blau', 46, ein='@kürzeste'),
            graf(W5, BILD5, such5(), ein=0.3)),
         sz('Senkrecht',
            'Am kürzesten ist die Verbindung genau dort, wo sie senkrecht auf der Geraden steht. Dieser Punkt heisst '
            'Lotfusspunkt F. Senkrecht heisst: Das Skalarprodukt mit dem Richtungsvektor ist null.',
            n('Lotfusspunkt @F@', 300, 'gruen', 48, ein='@Lotfusspunkt'),
            f(r'\overrightarrow{PF} \cdot \fb{\vec{u}} = 0', 440, 54, ein='@Skalarprodukt'),
            graf(W5, BILD5, VEK(A5, U5), LOT5, ein=0.05)),
         sz('Allgemeiner Punkt',
            'Rechne so: F liegt auf g, hat also die Koordinaten eins plus t und minus zwei plus zwei t. Der Vektor von P '
            'nach F ist F minus P: t minus fünf und zwei t minus fünf.',
            f(r'F(1 + t \mid -2 + 2t)', 300, 46, ein='@Koordinaten'),
            kette(r'\overrightarrow{PF} = ' + b2('1 + t - 6', '-2 + 2t - 3'), ' = ' + b2('t - 5', '2t - 5'), 460, 44, '@von', '@minus#3'),
            graf(W5, BILD5, VEK(A5, U5), ein=0.05)),
         sz('Lotbedingung',
            'Jetzt die Lotbedingung: Vektor P F mal Richtungsvektor gleich null. Das gibt t minus fünf, plus zwei mal zwei t '
            'minus fünf: fünf t minus fünfzehn gleich null. Also t gleich drei.',
            f(b2('t - 5', '2t - 5') + r' \cdot \fb{' + b2(1, 2) + '} = 0', 290, 46, ein='@Lotbedingung'),
            kette(r'(t - 5) + 2\,(2t - 5)', r' = 5t - 15 = 0', 450, 44, '@gibt', '@gleich#2'),
            f(r'\fb{t = 3}', 560, 54, ein='@Also'),
            graf(W5, BILD5, VEK(A5, U5), ein=0.05)),
         sz('Abstand',
            't gleich drei in die Gerade eingesetzt gibt den Lotfusspunkt vier, vier. Der Vektor von P nach F ist minus '
            'zwei, eins. Sein Betrag ist der Abstand: Wurzel aus fünf, rund zwei Komma zwei vier.',
            f(r'\fc{F(4 \mid 4)}', 290, 50, ein='@Lotfusspunkt'),
            f(r'\overrightarrow{PF} = ' + b2(-2, 1), 400, 46, ein='@von'),
            kette(r'd = |\overrightarrow{PF}| = \sqrt{(-2)^2 + 1^2} = \sqrt{5}', r' \approx \fc{2.24}', 560, 44, '@Betrag', '@Wurzel+0.9'),
            graf(W5, BILD5, VEK(A5, U5), mit(lauf(A5, U5, [[0.3, 0], [0.5, 0], [2.3, 3]], 3, 0.2), aus='@Lotfusspunkt'),
                 mit(LOT5, ein='@Lotfusspunkt'), ein=0.05)),
         sz('Nicht der Stützpunkt',
            'Vorsicht: Der Abstand zum Stützpunkt ist etwas anderes. Der Stützpunkt ist irgendein Punkt der Geraden. '
            'Von P aus ist er hier Wurzel aus fünfzig entfernt, rund sieben Komma null sieben. Der Lotfusspunkt liegt viel näher.',
            n('Abstand zum Stützpunkt:|@\\sqrt{50} \\approx 7.07@', 300, 'rot', 46, ein='@Wurzel'),
            n('Abstand zur Geraden:|@\\sqrt{5} \\approx 2.24@', 500, 'gruen', 46, ein='@näher'),
            graf(W5, BILD5, LOT5, mit(S(P5, A5, 4, True, 5), ein='@Stützpunkt'), ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: allgemeiner Punkt, Verbindungsvektor, Lotbedingung, Betrag. Vier Schritte führen zum Abstand.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. allgemeiner Punkt @F@|2. Vektor @\\overrightarrow{PF}@|3. @\\overrightarrow{PF} \\cdot \\vec{u} = 0@|4. @d = |\\overrightarrow{PF}|@', 370, 'blau', 46, ein='@Punkt')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrollfragen
# g: (0 | 1) + t·(1 | 1), P(4 | 3): PF = (t − 4 | t − 2), PF·u = 2t − 6 → t = 3, F(3 | 4), PF = (−1 | 1), d = √2 ≈ 1.41;
# Abstand zum Stützpunkt √20 ≈ 4.47.
WK5 = fen(-3, 7, -2, 8)
BILDK5 = fl(GER(WK5, (0, 1), (1, 1), 1, 5), PKT((0, 1), 5, 0.16), PKT((4, 3), 5, 0.18), T(4.5, 2.5, 'P', 5, 'middle', 34))
clip('kontrolle-lot', 10, 'Geraden sehen: Kontrollfragen zum Lotfusspunkt',
     'Vier Fragen: die Lotbedingung, der Vektor vom Punkt zum allgemeinen Geradenpunkt, der Abstand als Betrag und was '
     'der Abstand null bedeutet.',
     ['Abstand Punkt–Gerade', 'Lotfusspunkt', 'Lotbedingung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der kürzeste Weg steht senkrecht auf der Geraden. Senkrecht heisst: Das Skalarprodukt von P F mit dem '
            'Richtungsvektor ist null.',
            n('Lotfusspunkt @F@ von @P@ auf @g@|@g@ hat den Richtungsvektor @\\vec{u}@', 300, 'blau', 46, ein=0.05),
            f(r'\overrightarrow{PF} \cdot \fb{\vec{u}} = 0', 460, 54, ein=1.0)),
         sz('Frage 2',
            'Spitze minus Anfang: F minus P. Erste Komponente t minus vier, zweite Komponente eins plus t minus drei, also '
            't minus zwei. Die Lotbedingung gibt dann zwei t minus sechs gleich null, also t gleich drei.',
            f(G2('g', (0, 1), (1, 1)) + r',\qquad P(4 \mid 3)', 280, 44, ein=0.05),
            n('allgemeiner Punkt @F(t \\mid 1 + t)@', 430, 'blau', 44, ein=0.05),
            kette(r'\overrightarrow{PF} = ' + b2('t - 4', '1 + t - 3'), ' = ' + b2('t - 4', 't - 2'), 550, 44, 1.0, '@also'),
            f(r'(t - 4) + (t - 2) = 2t - 6 = 0 \quad\Rightarrow\quad \fb{t = 3}', 700, 42, ein='@Lotbedingung'),
            graf(WK5, BILDK5, VEK((0, 1), (1, 1)), ein=0.05)),
         sz('Frage 3',
            'Mit t gleich drei ist F der Punkt drei, vier. Der Vektor von P nach F ist minus eins, eins. Sein Betrag ist '
            'Wurzel aus zwei, rund eins Komma vier eins. Wurzel aus zwanzig wäre der Abstand zum Stützpunkt.',
            n('@P(4 \\mid 3)@,  @t = 3@:  @F(3 \\mid 4)@', 300, 'blau', 46, ein=0.05),
            f(r'\overrightarrow{PF} = ' + b2(-1, 1), 430, 44, ein='@Vektor'),
            kette(r'd = |\overrightarrow{PF}| = \sqrt{2}', r' \approx \fc{1.41}', 570, 44, '@Betrag', '@Wurzel+1.0'),
            n('@\\sqrt{20}@: Abstand zum Stützpunkt', 690, 'rot', 44, ein='@Wurzel#2'),
            graf(WK5, BILDK5, mit(S((4, 3), (3, 4), 3, dicke=6), ein=1.0), mit(PKT((3, 4), 3, 0.2), ein=1.0), mit(T(2.5, 4.6, 'F', 3, 'middle', 34), ein=1.0),
                 mit(RW((3, 4), 225, 315, 3), ein=1.0), mit(S((4, 3), (0, 1), 4, True, 4), ein='@Wurzel#2'), ein=0.05)),
         sz('Frage 4',
            'Abstand null heisst: Der kürzeste Weg hat die Länge null. P fällt mit seinem Lotfusspunkt zusammen. '
            'P liegt auf der Geraden. Der Stützpunkt muss es deswegen nicht sein.',
            n('@d = 0@', 300, 'blau', 54, ein=0.05),
            n('@P = F@:  @P@ liegt auf @g@', 460, 'gruen', 48, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Die Lotbedingung liefert t. Mit t bekommst du F, und der Betrag von P F ist der Abstand. '
            'Nicht der Abstand zum Stützpunkt.',
            titel('Zum Mitnehmen', 250, 76),
            n('Lotbedingung → @t@ → @F@ → @d = |\\overrightarrow{PF}|@', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'Welche Bedingung legt den Lotfusspunkt F fest?',
              ['PF · u = 0', '|PF| = 0', 'PF = u'], 0,
              {0: 'Ja.', 1: 'Dann läge P auf der Geraden.', 2: 'Der kürzeste Weg läuft nicht in Richtung der Geraden.'},
              sprich='F ist der Lotfusspunkt von P auf der Geraden g mit dem Richtungsvektor u. Welche Bedingung legt F fest?',
              rueck_sprich={1: 'Dann läge P auf der Geraden.', 2: 'Der kürzeste Weg läuft nicht in Richtung der Geraden.'}, k=2),
         wahl('Frage 2', 'Wie lautet der Vektor PF?',
              ['(t − 4 | t − 2)', '(t + 4 | t + 4)', '(4 − t | 2 − t)'], 0,
              {0: 'Ja.', 1: 'Ein Verbindungsvektor ist eine Differenz.', 2: 'Das ist der Vektor von F nach P. Gefragt ist der von P nach F.'},
              sprich='Der allgemeine Punkt der Geraden ist F mit den Koordinaten t und eins plus t. Wie lautet der Vektor von P nach F?',
              rueck_sprich={1: 'Ein Verbindungsvektor ist eine Differenz.', 2: 'Das ist der Vektor von F nach P. Gefragt ist der von P nach F.'}, k=1),
         wahl('Frage 3', 'Wie gross ist der Abstand von P zu g?',
              ['√2 ≈ 1.41', '√20 ≈ 4.47', '2'], 0,
              {0: 'Ja.', 1: 'Von welchem Punkt der Geraden aus hast du gemessen?', 2: 'Rechne den Betrag des Vektors von P nach F.'},
              sprich='Gleiche Gerade, gleicher Punkt. Die Lotbedingung gibt t gleich drei, also F drei, vier. Wie gross ist der Abstand von P zu g?',
              rueck_sprich={1: 'Von welchem Punkt der Geraden aus hast du gemessen?', 2: 'Rechne den Betrag des Vektors von P nach F.'}, k=0),
         wahl('Frage 4', 'Der Abstand von P zu g ist 0. Was folgt?',
              ['P liegt auf g', 'P ist der Stützpunkt', 'P ist der Ursprung'], 0,
              {0: 'Ja.', 1: 'Welche Punkte haben alle den Abstand 0?', 2: 'Der Ursprung kommt in der Frage nicht vor.'},
              sprich='Der Abstand eines Punktes P von einer Geraden g ist null. Was folgt daraus?',
              rueck_sprich={1: 'Welche Punkte haben alle den Abstand null?', 2: 'Der Ursprung kommt in der Frage nicht vor.'}, k=1),
     ], art='Kontrollclip')

if os.environ.get('ANKER'):
    for a in ANKER:
        print('  %-24s %-22s @%-16s #%d  «%s»  %.2f s' % a)
if FEHLT:
    print(len(FEHLT), 'Anker ohne Messung (geschätzt):')
    for c_, s_, w_ in FEHLT:
        print('   ', c_.replace(PRAEFIX, ''), '/', s_, '/', w_)
