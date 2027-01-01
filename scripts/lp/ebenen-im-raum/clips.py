"""Erzeugt die zehn Drehbücher des Leitprogramms Ebenen im Raum (SP 4.3d, TALS-Ergänzung, 27.12.2026).

  python3 scripts/lp/ebenen-im-raum/clips.py          (FEHLT=1 listet geschätzte Anker, ANKER=1 alle gemessenen)

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-3d-lp-…).

Aufbau wie im Leitprogramm Raumgeometrie-Grundlagen (von dort stammen die Helfer bis `clip`): Rechnung und Notizen links
(x 150), das Raumbild rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren", "achsen": false.

Raumbilder: senkrechte Parallelprojektion aus raum.py (Azimut 30°, Höhenwinkel 30°, wie die Arbeitsbereiche der Seite);
`blick` legt den Ausschnitt so, dass alles ins Fenster passt (sonst bricht das Skript ab). Die Ebene ist ein getöntes
Parallelogramm mit Gitter (Linien bei ganzen s und t), das Gitter spannt sich Linie um Linie auf; ein Punkt läuft
zuerst s·u, dann t·v ab; die Gerade ist hinter dem Ebenenstück gestrichelt (`hinter` rechnet den Sehstrahl).

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (die
Gleichung, oben); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort). Nur Wahlfragen, keine Klickfragen:
Im Raumbild lägen Ziel und Fallen zu nah (Auftrag, Nachtrag Klickfragen).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Spannvektor u und sein Parameter s                            \\fa{…}
  2 orange = Spannvektor v und sein Parameter t                            \\fb{…}
  3 grün   = das Gesuchte, das Ergebnis (Punkt P, Durchstosspunkt D)       \\fc{…}
  4 rot    = Fehler, Sonderfall ohne Ebene oder ohne Schnittpunkt          \\fd{…}
  5 Tinte  = neutral: Achsen, gegebene Punkte, die Gerade g, das Ebenenstück (getönt; auf der Seite violett getönt —
             das Clip-Thema kennt kein Violett)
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
from raum import Sicht   # noqa: E402

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
PRAEFIX = 's4-3d-lp-'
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
        # exakte Treffer (Wortanfang) zählen vor ähnlichen: «zweite» ist sonst ein Treffer für «Zeile»
        genau = [x for x in w['woerter'] if re.sub(r'[^\wäöü]', '', x[0].lower()).startswith(wort.lower())]
        treffer = genau if len(genau) >= nr else [x for x in w['woerter'] if passt(wort, x[0])]
        if len(treffer) >= nr:
            wt, a, e = treffer[nr - 1]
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
                            zt = [b[0] for b in k[zf]]
                            assert all(x <= y for x, y in zip(zt, zt[1:])), ('Stützpunkte einer Bewegung nicht aufsteigend', clip_, q['name'], zt)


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
             kurven=[], geraden=[], punkte=list(punkte), figuren=list(figuren), pfeile=True, tippbar=True, raster=False, **W)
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


def kette3(a, b, c, y, g, ein, ein2, ein3, x=LX):
    """Rechenkette in drei Schritten: wie kette(), mit einem Zwischenstand."""
    k = kette(a, b + r'\phantom{' + c + '}', y, g, ein, ein2, x=x)
    k[0]['text'] = a + r'\phantom{' + b + c + '}'
    k[1]['aus'] = ein3 + '+0.3'
    return k + [dict(typ='formel', text=a + b + c, x=x, y=y, groesse=g, ein=ein3, anim='fade')]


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
         'schlagworte': schlag, 'themenbereich': 'Vektorgeometrie · Ebenen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-3d'], 'stufe': ['BM1', 'BM2'], 'datum': '2027-01-01' if name in NEU_2027 else '2026-12-27',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Ebenen sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms ebenen-im-raum; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')




# ---------------------------------------------------------------- Raumbilder (raum.py)
W = geo(0, 0, 10)
EL = 30


def plus3(p, u, s=1, v=None, t=0):
    return tuple(p[k] + s * u[k] + (t * v[k] if v else 0) for k in range(3))


def blick(pkte, az=30, rand=0.45, k=None, dx=0.0, dy=0.0, el=EL):
    """Sicht (senkrechte Parallelprojektion, el = 30° wie auf der Seite, wo nichts anderes steht), die alle pkte ins Fenster 10 × 10 legt."""
    s0 = Sicht('ortho', az, el)
    q = [s0.p(p) for p in pkte]
    bx, by = max(a[0] for a in q) - min(a[0] for a in q), max(a[1] for a in q) - min(a[1] for a in q)
    if k is None:
        k = min((10 - 2 * rand) / bx, (10 - 2 * rand) / by)
    mx, my = (max(a[0] for a in q) + min(a[0] for a in q)) / 2, (max(a[1] for a in q) + min(a[1] for a in q)) / 2
    si = Sicht('ortho', az, el, ox=5 - k * mx + dx, oy=5 - k * my + dy, k=k)
    for p in pkte:
        x, y = si.p(p)
        assert 0.25 <= x <= 9.75 and 0.25 <= y <= 9.75, ('ausserhalb des Fensters', p, x, y)
    return si


def kopf(a, b, farbe, l=0.36, br=0.15, **kw):
    """Pfeilspitze (gefülltes Dreieck) bei b, aus Richtung a; a, b im Bild."""
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    f_ = (b[0] - l * ux, b[1] - l * uy)
    return V([b, (f_[0] - br * uy, f_[1] + br * ux), (f_[0] + br * uy, f_[1] - br * ux)], farbe, 1, dicke=1, **kw)


def pf(si, a, b, farbe, dicke=6, ein=None, aus=None):
    """Vektorpfeil von a nach b (im Raum)."""
    a2, b2 = si.p(a), si.p(b)
    d = math.hypot(b2[0] - a2[0], b2[1] - a2[1])
    m = (b2[0] - (b2[0] - a2[0]) * 0.22 / d, b2[1] - (b2[1] - a2[1]) * 0.22 / d)
    return [mit(S(a2, m, farbe, dicke=dicke), ein=ein, aus=aus), mit(kopf(a2, b2, farbe), ein=ein, aus=aus)]


def vn(si, p, name, farbe, dx=0.0, dy=0.0, ein=None, aus=None, g=32):
    """Vektorname mit Pfeil darüber (im Bild steht kein LaTeX)."""
    x, y = si.p(p)
    x, y = x + dx, y + dy
    return [mit(T(x, y, name, farbe, 'middle', g), ein=ein, aus=aus),
            mit(S((x - 0.17, y + 0.40), (x + 0.15, y + 0.40), farbe, dicke=2.5), ein=ein, aus=aus),
            mit(kopf((x - 0.17, y + 0.40), (x + 0.24, y + 0.40), farbe, 0.15, 0.07), ein=ein, aus=aus)]


def achsen(si, lx, ly, lz, ein=None):
    aus = []
    for name, e, dxy in (('x', (lx, 0, 0), (0.25, -0.30)), ('y', (0, ly, 0), (0.28, 0.02)), ('z', (0, 0, lz), (-0.30, -0.05))):
        a2, b2 = si.p((0, 0, 0)), si.p(e)
        aus += [mit(S(a2, b2, 5, dicke=2), ein=ein), mit(kopf(a2, b2, 5, 0.26, 0.10), ein=ein),
                mit(T(b2[0] + dxy[0], b2[1] + dxy[1], name, 5, 'middle', 26), ein=ein)]
    return aus


def ebene(si, A, u, v, sb, tb, ein=None, aus=None, schritt=1.0, fu=0.10, gitter=True, je=None, farbe=5, rand=True):
    """Ebenenstück als getöntes Parallelogramm mit Gitter (Linien bei ganzen s und t). je(art, wert) → eigener Zeitpunkt."""
    ecken_ = [plus3(A, u, sb[0], v, tb[0]), plus3(A, u, sb[1], v, tb[0]), plus3(A, u, sb[1], v, tb[1]), plus3(A, u, sb[0], v, tb[1])]
    aus_ = [mit(V([si.p(p) for p in ecken_], farbe, fu, dicke=2 if rand else 0.01), ein=ein, aus=aus)]
    if gitter:
        t = math.ceil(tb[0] / schritt - 1e-9) * schritt
        while t <= tb[1] + 1e-9:
            if tb[0] + 1e-9 < t < tb[1] - 1e-9:
                aus_.append(mit(S(si.p(plus3(A, u, sb[0], v, t)), si.p(plus3(A, u, sb[1], v, t)), farbe, dicke=1.5, deckkraft=0.45),
                                ein=je('t', t) if je else ein, aus=aus))
            t += schritt
        s = math.ceil(sb[0] / schritt - 1e-9) * schritt
        while s <= sb[1] + 1e-9:
            if sb[0] + 1e-9 < s < sb[1] - 1e-9:
                aus_.append(mit(S(si.p(plus3(A, u, s, v, tb[0])), si.p(plus3(A, u, s, v, tb[1])), farbe, dicke=1.5, deckkraft=0.45),
                                ein=je('s', s) if je else ein, aus=aus))
            s += schritt
    return aus_


def pkt(si, p, name=None, farbe=5, dx=0.32, dy=0.18, ein=None, aus=None, r=0.11, g=30, anker='middle'):
    q = si.p(p)
    a = [mit(PKT(q, farbe, r), ein=ein, aus=aus)]
    if name:
        a.append(mit(T(q[0] + dx, q[1] + dy, name, farbe, anker, g, False), ein=ein, aus=aus))
    return a


def weg(si, a, b, farbe, t0, t1, dicke=7, aus=None):
    """Strecke, die von a nach b wächst (im Raum gerade → im Bild gerade)."""
    return mit(S(si.p(a), si.p(a), farbe, dicke=dicke), ein=t0, aus=aus, bewegung=[[t0, {}], [t1, {'bis': r3(si.p(b))}]])


def laeufer(si, stationen, farbe=3, r=0.15, aus=None):
    """Punkt, der die Stationen [(t, Punkt), …] der Reihe nach abläuft."""
    t0, p0 = stationen[0]
    return mit(PKT(si.p(p0), farbe, r), ein=t0, aus=aus, bewegung=[[t0, {}]] + [[t, {'m': r3(si.p(p))}] for t, p in stationen[1:]])


def lin(si, a, b, farbe=5, gest=False, dicke=3, ein=None, aus=None):
    return mit(S(si.p(a), si.p(b), farbe, gest=gest, dicke=dicke), ein=ein, aus=aus)


def mitein(liste, ein=None, aus=None):
    return [mit(x, ein=ein, aus=aus) for x in liste]


def pm(a, b, c):
    def z_(x):
        return str(int(x)) if float(x) == int(x) else repr(float(x))
    return r'\begin{pmatrix} %s \\ %s \\ %s \end{pmatrix}' % (z_(a), z_(b), z_(c))


def glE(A, u, v, name='E'):
    return r'%s\!:\ \vec r = %s + \fa{s\,%s} + \fb{t\,%s}' % (name, pm(*A), pm(*u), pm(*v))


def glG(Q, d, name='g'):
    return r'%s\!:\ \vec r = %s + r\,%s' % (name, pm(*Q), pm(*d))


NEU_2027 = ('aufspannen', 'kontrolle-aufspannen', 'drei-punkte', 'kontrolle-drei-punkte', 'punktprobe', 'kontrolle-punktprobe',
            'durchstoss', 'modellieren', 'kontrolle-modellieren')      # Ton oder Bild am 01.01.2027 geändert
FALSCH = 'Das trifft es nicht.'

# ================================================================ Clip 1: zwei Vektoren spannen auf
A1, U1, V1 = (1, 0, 1), (2, 1, 0), (0, 1, 2)
SB1, TB1 = (-1, 2), (-0.5, 1.5)
ECK1 = [plus3(A1, U1, s, V1, t) for s in SB1 for t in TB1]
S1 = blick(ECK1 + [(0, 0, 0), (5.0, 0, 0), (0, 3.6, 0), (0, 0, 4.2), plus3(A1, U1, 2.5)])
AX1 = achsen(S1, 5.0, 3.6, 4.2)
PA1 = pkt(S1, A1, 'A', 5, -0.34, -0.42)
PU1 = pf(S1, A1, plus3(A1, U1), 1) + vn(S1, plus3(A1, U1, 0.62), 'u', 1, 0.10, -0.62)
PV1 = pf(S1, A1, plus3(A1, V1), 2) + vn(S1, plus3(A1, V1, 0.6), 'v', 2, -0.42, 0.0)
G1 = lin(S1, plus3(A1, U1, -1), plus3(A1, U1, 2.5), 5, dicke=2.5)


def gitter1(t0):
    """Gitter, das sich aufspannt: von jedem Punkt der Geraden aus wächst eine Linie in Richtung v, dann die Querlinien."""
    a = []
    for i, s in enumerate((-1, 0, 1, 2)):
        ta = t0 if isinstance(t0, str) else t0
        e0 = '%s+%.2f' % (ta, 0.25 * i)
        e1 = '%s+%.2f' % (ta, 0.25 * i + 1.1)
        m = plus3(A1, U1, s)
        a.append(mit(S(S1.p(m), S1.p(m), 2, dicke=2.5, deckkraft=0.75), ein=e0,
                     bewegung=[[e0, {}], [e1, {'von': r3(S1.p(plus3(m, V1, TB1[0]))), 'bis': r3(S1.p(plus3(m, V1, TB1[1])))}]]))
    return a


def quer1(ein):
    return [mit(S(S1.p(plus3(A1, U1, SB1[0], V1, t)), S1.p(plus3(A1, U1, SB1[1], V1, t)), 1, dicke=2.5, deckkraft=0.75), ein=ein)
            for t in (-0.5, 0.5, 1, 1.5)]


E1 = ebene(S1, A1, U1, V1, SB1, TB1)
P1 = plus3(A1, U1, 2, V1, 1)
P1b = plus3(A1, U1, -1, V1, 0.5)
V1K = (4, 2, 0)


def falten1(ab, bis):
    """Ebenenstück mit Gitter, das auf die Gerade zusammenfällt, wenn v kollinear zu u wird (t läuft dabei nur noch von −0.25 bis 0.25)."""
    vor = lambda s, t_: r3(S1.p(plus3(A1, U1, s, V1, t_)))
    nach = lambda s, t_: r3(S1.p(plus3(A1, U1, s, V1K, t_ / 4 - 0.125)))
    ecken_ = [(-1, -0.5), (2, -0.5), (2, 1.5), (-1, 1.5)]
    aus_ = [mit(V([vor(*e) for e in ecken_], 5, 0.10, dicke=2), bewegung=[[ab, {}], [bis, {'punkte': [nach(*e) for e in ecken_]}]])]
    for p, q in [((s, -0.5), (s, 1.5)) for s in (0, 1)] + [((-1, t_), (2, t_)) for t_ in (0, 0.5, 1)]:
        aus_.append(mit(S(vor(*p), vor(*q), 5, dicke=1.5, deckkraft=0.45), bewegung=[[ab, {}], [bis, {'von': nach(*p), 'bis': nach(*q)}]]))
    return aus_

clip('aufspannen', 1, 'Ebenen sehen: zwei Vektoren spannen auf',
     'Von der Geraden zur Ebene: Ein zweiter Vektor spannt mit dem ersten ein Gitter auf. Die Parametergleichung führt mit '
     'zwei Parametern s und t zu jedem Punkt der Ebene. Sind die beiden Spannvektoren kollinear, bleibt nur eine Gerade.',
     ['Ebene', 'Parametergleichung', 'Spannvektoren', 'Stützvektor', 'kollinear', 'Parameter'], [
         sz('Eine Richtung',
            'Eine Gerade im Raum kennst du schon: ein Stützpunkt A und ein Richtungsvektor u. Der Parameter s führt einen Punkt '
            'der Geraden entlang. Mehr als diese Gerade erreichst du so aber nicht. Für eine Fläche braucht es eine zweite Richtung.',
            n('Gerade: ein Punkt, eine Richtung', 290, 'blau', 46, ein='@Stützpunkt'),
            f(r'g\!:\ \vec r = \vec r_A + \fa{s\,\vec u}', 420, 52, ein='@Parameter'),
            n('Fläche: zweite Richtung nötig', 580, 'orange', 46, ein='@Fläche'),
            graf(W, AX1 + mitein(PA1, '@Stützpunkt') + mitein(PU1, '@Richtungsvektor') + [mit(G1, ein='@Parameter')]
                 + [laeufer(S1, [('@Parameter', A1), ('@Parameter+1.6', plus3(A1, U1, 2)), ('@Parameter+3.4', plus3(A1, U1, -1)),
                                 ('@Parameter+4.8', plus3(A1, U1, 1))], aus='@zweite')]
                 + mitein(PV1, '@zweite'), ein=0.3)),
         sz('Aufspannen',
            'Nimm einen zweiten Vektor dazu, den Vektor v. Von jedem Punkt der Geraden aus geht es jetzt auch in Richtung v weiter. '
            'So entsteht ein Gitter. Die beiden Vektoren spannen eine Ebene auf, darum heissen sie Spannvektoren. '
            'Die Ebene selbst hört nirgends auf, das Bild zeigt nur einen Ausschnitt.',
            n('von jedem Punkt aus weiter|in Richtung v', 290, 'orange', 46, ein='@jedem'),
            f(r'\fa{\vec u},\ \fb{\vec v}\!:\ \text{Spannvektoren}', 480, 50, ein='@Spannvektoren'),
            n('Ebene: ohne Rand,|das Bild zeigt einen Ausschnitt', 600, 'blau', 44, ein='@nirgends'),
            graf(W, AX1 + mitein(ebene(S1, A1, U1, V1, SB1, TB1, gitter=False), '@spannen') + [G1] + gitter1('@jedem') + quer1('@Gitter')
                 + PA1 + PU1 + mitein(PV1, 0.6), ein=0.05)),
         sz('Parametergleichung',
            'Jeden Punkt der Ebene erreichst du so: Du startest im Stützpunkt A, gehst s Mal den Vektor u und dann t Mal den '
            'Vektor v. Das ist die Parametergleichung der Ebene. Sie hat zwei Parameter, weil eine Fläche zwei Richtungen hat. '
            'Hier heisst sie so.',
            f(r'E\!:\ \vec r = \vec r_A + \fa{s\,\vec u} + \fb{t\,\vec v}', 290, 54, ein='@startest'),
            n('zwei Parameter: s und t', 420, 'blau', 46, ein='@zwei'),
            f(glE(A1, U1, V1), 600, 44, ein='@Hier'),
            graf(W, AX1 + E1 + PA1 + PU1 + PV1, ein=0.05)),
         sz('Punkt berechnen',
            'Ein Beispiel: s gleich zwei und t gleich eins. Vom Stützpunkt aus zweimal den Vektor u, dann einmal den Vektor v. '
            'Gerechnet wird Zeile für Zeile: eins plus vier plus null gibt fünf, null plus zwei plus eins gibt drei, '
            'eins plus null plus zwei gibt drei. Der Punkt P hat die Koordinaten fünf, drei, drei.',
            f(r'\fa{s = 2},\quad \fb{t = 1}', 230, 46, ein=0.6),
            f(r'\vec r = %s + \fa{2\,%s} + \fb{1\,%s}' % (pm(*A1), pm(*U1), pm(*V1)), 340, 42, ein='@Vom'),
            f(r'\phantom{\vec r} = \begin{pmatrix} 1 + 4 + 0 \\ 0 + 2 + 1 \\ 1 + 0 + 2 \end{pmatrix}', 545, 42, ein='@Zeile'),
            f(r'P\,(5 \mid 3 \mid 3)', 770, 50, ein='@Koordinaten'),
            graf(W, AX1 + E1 + PA1 + PU1 + PV1
                 + [weg(S1, A1, plus3(A1, U1, 2), 1, '@aus', '@aus+1.4'), weg(S1, plus3(A1, U1, 2), P1, 2, '@einmal', '@einmal+1.2'),
                    laeufer(S1, [('@aus', A1), ('@aus+1.4', plus3(A1, U1, 2)), ('@einmal', plus3(A1, U1, 2)), ('@einmal+1.2', P1)])]
                 + [mit(T(S1.p(P1)[0] + 0.36, S1.p(P1)[1] + 0.22, 'P', 3, 'middle', 32, False), ein='@Koordinaten')], ein=0.05)),
         sz('Rückwärts und halbe Schritte',
            'Die Parameter dürfen auch negativ sein oder Brüche. Mit s gleich minus eins und t gleich null Komma fünf gehst du '
            'einmal rückwärts gegen u und einen halben Vektor v weiter. Das gibt den Punkt minus eins, minus null Komma fünf, zwei. '
            'Jedes Zahlenpaar s und t liefert genau einen Punkt der Ebene.',
            f(r'\fa{s = -1},\quad \fb{t = 0.5}', 250, 46, ein='@Mit'),
            *kette(r'%s \fa{{}- 1\,%s} + \fb{0.5\,%s}' % (pm(*A1), pm(*U1), pm(*V1)), r' = \fc{%s}' % pm(-1, -0.5, 2), 420, 40, '@rückwärts', '@gibt'),
            n('jedes Paar (s; t):|genau ein Punkt der Ebene', 620, 'gruen', 46, ein='@Jedes'),
            graf(W, AX1 + E1 + PA1 + PU1 + PV1
                 + [weg(S1, A1, plus3(A1, U1, -1), 1, '@rückwärts', '@rückwärts+1.2'), weg(S1, plus3(A1, U1, -1), P1b, 2, '@halben', '@halben+1.0'),
                    laeufer(S1, [('@rückwärts', A1), ('@rückwärts+1.2', plus3(A1, U1, -1)), ('@halben', plus3(A1, U1, -1)), ('@halben+1.0', P1b)])],
                 ein=0.05)),
         sz('Kollinear',
            'Achtung: Wenn der zweite Vektor vier, zwei, null heisst, ist er das Doppelte von u. Beide zeigen in dieselbe Richtung, '
            'sie sind kollinear. Dann führt auch t nur der Geraden entlang: Das Gitter fällt zu einer Geraden zusammen. '
            'Spannvektoren dürfen darum nicht kollinear sein.',
            f(r'\fb{%s} = 2 \cdot \fa{%s}' % (pm(*V1K), pm(*U1)), 290, 46, ein='@Doppelte'),
            n('kollinear: gleiche Richtung', 530, 'rot', 46, ein='@kollinear'),
            n('nur eine Gerade, keine Ebene', 620, 'rot', 46, ein='@zusammen'),
            n('Spannvektoren: nicht kollinear', 750, 'blau', 46, ein='@Spannvektoren'),
            graf(W, AX1
                 + falten1('@Gitter', '@Gitter+1.8')
                 + [mit(S(S1.p(A1), S1.p(plus3(A1, V1)), 2, dicke=6), bewegung=[['@zweite', {}], ['@Doppelte', {'bis': r3(S1.p(plus3(A1, V1K)))}]]),
                    mit(PKT(S1.p(plus3(A1, V1)), 2, 0.13), bewegung=[['@zweite', {}], ['@Doppelte', {'m': r3(S1.p(plus3(A1, V1K)))}]])]
                 + [mit(lin(S1, plus3(A1, U1, -1.5), plus3(A1, U1, 2.6), 4, dicke=3, gest=True), ein='@Gitter+1.5')]
                 + PA1 + PU1, ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Stützvektor plus s Mal u plus t Mal v. Zwei Spannvektoren, die nicht kollinear sind, spannen eine Ebene auf.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'E\!:\ \vec r = \vec r_A + \fa{s\,\vec u} + \fb{t\,\vec v}', 420, 54, ein='@Stützvektor'),
            n('u und v nicht kollinear', 560, 'blau', 46, ein='@nicht'),
            graf(W, AX1 + E1 + PA1 + PU1 + PV1, ein=0.05)),
         JETZT_DU,
     ])

# ---------------------------------------------------------------- Kontrollclip 1
AK1, UK1, VK1 = (2, 1, 0), (1, 0, 2), (0, 2, 1)
GEG1 = f(glE(AK1, UK1, VK1), 250, 40, ein=0.05)
SK1 = blick([plus3(AK1, UK1, s, VK1, t) for s in (-0.5, 2.5) for t in (-0.5, 1.5)] + [(0, 0, 0), (4.8, 0, 0), (0, 5.2, 0), (0, 0, 5.6)], az=75)
PK1 = plus3(AK1, UK1, 2, VK1, 1)
clip('kontrolle-aufspannen', 2, 'Ebenen sehen: Kontrollfragen zur Parametergleichung',
     'Vier Fragen zur Parametergleichung der Ebene: einen Punkt aus s und t berechnen, die Wirkung eines Parameters, '
     'kollineare Spannvektoren und was ein verdoppelter Spannvektor ändert.',
     ['Ebene', 'Parametergleichung', 'Spannvektoren', 'kollinear', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zeile für Zeile: zwei plus zwei plus null gibt vier, eins plus null plus zwei gibt drei, null plus vier plus eins gibt fünf. '
            'Der Stützvektor gehört dazu, und s gehört zu u, t zu v.',
            GEG1,
            f(r'%s + \fa{2\,%s} + \fb{1\,%s} = \fc{%s}' % (pm(*AK1), pm(*UK1), pm(*VK1), pm(*PK1)), 620, 40, ein=1.0),
            graf(W, achsen(SK1, 4.8, 5.2, 5.6) + ebene(SK1, AK1, UK1, VK1, (-0.5, 2.5), (-0.5, 1.5)) + pkt(SK1, AK1, 'A', 5, -0.34, -0.40)
                 + pf(SK1, AK1, plus3(AK1, UK1), 1) + pf(SK1, AK1, plus3(AK1, VK1), 2)
                 + [weg(SK1, AK1, plus3(AK1, UK1, 2), 1, 1.2, 2.6), weg(SK1, plus3(AK1, UK1, 2), PK1, 2, 2.8, 4.0),
                    laeufer(SK1, [(1.2, AK1), (2.6, plus3(AK1, UK1, 2)), (2.8, plus3(AK1, UK1, 2)), (4.0, PK1)])], ein=1.0)),
         sz('Frage 2',
            'Wächst t um eins, kommt einmal der Vektor v dazu. Der Punkt verschiebt sich um null, zwei, eins, '
            'in Richtung des zweiten Spannvektors.',
            GEG1,
            f(r'\fb{t \to t + 1}\!:\quad \vec r \ \to\ \vec r + \fb{%s}' % pm(*VK1), 620, 44, ein=1.0)),
         sz('Frage 3',
            'Minus zwei, null, minus vier ist minus zwei Mal u. Die beiden Vektoren sind kollinear. '
            'Übrig bleibt nur eine Gerade durch A.',
            GEG1,
            f(r'%s = -2 \cdot \fa{%s}' % (pm(-2, 0, -4), pm(*UK1)), 620, 44, ein=1.0),
            n('kollinear: nur eine Gerade', 830, 'rot', 46, ein='@kollinear')),
         sz('Frage 4',
            'Der doppelte Vektor zeigt in dieselbe Richtung wie u. Es bleibt dieselbe Ebene. Nur die Werte von s halbieren sich: '
            'Derselbe Punkt gehört jetzt zu einem anderen Zahlenpaar.',
            GEG1,
            n('dieselbe Ebene,|andere Parameterwerte', 620, 'gruen', 46, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Stützvektor plus s Mal u plus t Mal v. Jedes Zahlenpaar gibt einen Punkt, '
            'und die Spannvektoren dürfen nicht kollinear sein.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'E\!:\ \vec r = \vec r_A + \fa{s\,\vec u} + \fb{t\,\vec v}', 420, 54, ein=1.0),
            n('jedes Paar (s; t): ein Punkt|u und v nicht kollinear', 560, 'blau', 44, ein='@Jedes')),
     ], [
         wahl('Frage 1', 'Welcher Punkt gehört zu s = 2 und t = 1?', ['(4 | 3 | 5)', '(2 | 2 | 5)', '(3 | 5 | 4)'], 0,
              {0: 'Ja.', 1: 'Hier fehlt etwas: Wo startet der Weg?', 2: 'Prüfe, welcher Parameter zu welchem Vektor gehört.'},
              sprich='Welcher Punkt gehört zu s gleich zwei und t gleich eins?',
              rueck_sprich={1: 'Hier fehlt etwas: Wo startet der Weg?', 2: 'Prüfe, welcher Parameter zu welchem Vektor gehört.'}, k=2),
         wahl('Frage 2', 'Der Parameter t wächst um 1, s bleibt gleich. Um welchen Vektor (als Zeile geschrieben) verschiebt sich der Punkt?',
              ['(0 | 2 | 1)', '(1 | 0 | 2)', '(2 | 1 | 0)'], 0,
              {0: 'Ja.', 1: 'Das ist u. Zu welchem Vektor gehört t?', 2: 'Das ist der Stützvektor. Er hängt nicht von t ab.'},
              sprich='Der Parameter t wächst um eins, s bleibt gleich. Um welchen Vektor verschiebt sich der Punkt?',
              rueck_sprich={1: 'Das ist u. Zu welchem Vektor gehört t?', 2: 'Das ist der Stützvektor. Er hängt nicht von t ab.'}, k=0),
         wahl('Frage 3', 'Statt v steht der Vektor (−2 | 0 | −4), als Zeile geschrieben. Was beschreibt die Gleichung dann?',
              ['eine Gerade', 'eine Ebene', 'einen Punkt'], 0,
              {0: 'Ja.', 1: 'Vergleiche den neuen Vektor mit u.', 2: 's und t laufen weiter durch alle Zahlen.'},
              sprich='Statt v steht der Vektor minus zwei, null, minus vier. Was beschreibt die Gleichung dann?',
              rueck_sprich={1: 'Vergleiche den neuen Vektor mit u.', 2: 's und t laufen weiter durch alle Zahlen.'}, k=1),
         wahl('Frage 4', 'Statt u steht der doppelte Vektor 2 · u. Was ändert sich?',
              ['nur die Parameter', 'die Lage', 'die Grösse'], 0,       # kurz: drei Knöpfe in einer Reihe, sonst ragt der Kasten aus der Bühne
              {0: 'Ja.', 1: 'Zeigt der doppelte Vektor in eine andere Richtung als u?', 2: 'Eine Ebene hat keinen Rand.'},
              sprich='Statt u steht der doppelte Vektor, zwei Mal u. Was ändert sich?',
              rueck_sprich={1: 'Zeigt der doppelte Vektor in eine andere Richtung als u?', 2: 'Eine Ebene hat keinen Rand.'}, k=2),
     ], art='Kontrollclip')

# ================================================================ Clip 2: Ebene durch drei Punkte
A2, B2, C2, C2S = (2, 0, 1), (4, 1, 2), (1, 3, 3), (6, 2, 3)
AB2, AC2 = (2, 1, 1), (-1, 3, 2)
SB2 = (-0.25, 1.25)
S2 = blick([plus3(A2, AB2, s, AC2, t) for s in SB2 for t in SB2] + [(0, 0, 0), (5.4, 0, 0), (0, 4.4, 0), (0, 0, 4.6), C2S, plus3(A2, AB2, 2.3)])
AX2 = achsen(S2, 5.4, 4.4, 4.6)
PKT2 = pkt(S2, A2, 'A', 5, -0.10, -0.50) + pkt(S2, B2, 'B', 5, 0.38, -0.20) + pkt(S2, C2, 'C', 5, -0.10, 0.30)
E2 = ebene(S2, A2, AB2, AC2, SB2, SB2, schritt=0.25)
PAB2 = pf(S2, A2, B2, 1)
PAC2 = pf(S2, A2, C2, 2)
BA2, BC2 = (-2, -1, -1), (-3, 2, 1)

clip('drei-punkte', 3, 'Ebenen sehen: die Ebene durch drei Punkte',
     'Drei Punkte legen eine Ebene fest. Ein Punkt wird Stützpunkt, die Spannvektoren führen von ihm zu den beiden anderen: '
     'Spitze minus Fuss. Die Gleichung ist nicht eindeutig, und liegen die drei Punkte auf einer Geraden, gibt es keine eindeutige Ebene.',
     ['Ebene', 'drei Punkte', 'Spannvektoren', 'Parametergleichung', 'kollinear', 'Verbindungsvektor'], [
         sz('Drei Punkte',
            'Ein Tisch mit drei Beinen wackelt nie: Drei Punkte legen eine Ebene fest. Hier sind es A, B und C. '
            'Gesucht ist die Parametergleichung der Ebene durch diese drei Punkte.',
            n('drei Punkte: eine Ebene', 280, 'blau', 46, ein='@Punkte'),
            f(r'A\,(2 \mid 0 \mid 1)', 400, 46, ein='@Hier'), f(r'B\,(4 \mid 1 \mid 2)', 480, 46, ein='@Hier+0.3'),
            f(r'C\,(1 \mid 3 \mid 3)', 560, 46, ein='@Hier+0.6'),
            n('gesucht: Parametergleichung', 700, 'orange', 46, ein='@Gesucht'),
            graf(W, AX2 + mitein(PKT2, '@Hier') + [mit(V([S2.p(A2), S2.p(B2), S2.p(C2)], 5, 0.14, dicke=2), ein='@Gesucht')], ein=0.3)),
         sz('Spannvektoren',
            'Einen der Punkte nimmst du als Stützpunkt, zum Beispiel A. Die Spannvektoren führen von A zu den beiden anderen Punkten: '
            'der Vektor A B und der Vektor A C. Gerechnet wird Spitze minus Fuss: B minus A gibt zwei, eins, eins. '
            'Ebenso C minus A: Das ergibt minus eins, drei, zwei.',
            n('Stützpunkt: A', 240, 'blau', 46, ein='@Stützpunkt'),
            kette(r'\fa{\overrightarrow{AB}} = %s - %s' % (pm(*B2), pm(*A2)), r' = \fa{%s}' % pm(*AB2), 400, 42, '@Spitze', '@gibt'),
            kette(r'\fb{\overrightarrow{AC}} = %s - %s' % (pm(*C2), pm(*A2)), r' = \fb{%s}' % pm(*AC2), 600, 42, '@Ebenso', '@ergibt'),
            graf(W, AX2 + [V([S2.p(A2), S2.p(B2), S2.p(C2)], 5, 0.14, dicke=2)] + PKT2
                 + mitein(PAB2, '@führen') + mitein(PAC2, '@führen+0.6'), ein=0.05)),
         sz('Gleichung',
            'Damit steht die Gleichung: Stützvektor von A, plus s Mal A B, plus t Mal A C. Die Kontrolle ist einfach: '
            'Mit s gleich eins und t gleich null landest du in B. Und mit s gleich null und t gleich eins erreichst du C.',
            f(glE(A2, AB2, AC2), 300, 44, ein='@steht'),
            n('s = 1, t = 0: Punkt B', 540, 'blau', 46, ein='@landest'),
            n('s = 0, t = 1: Punkt C', 640, 'orange', 46, ein='@erreichst'),
            graf(W, AX2 + mitein(E2, '@steht') + PKT2 + PAB2 + PAC2
                 + [laeufer(S2, [('@Kontrolle', A2), ('@landest-1.2', A2), ('@landest', B2), ('@landest+0.8', B2), ('@landest+1.7', A2),
                                 ('@erreichst-1.2', A2), ('@erreichst', C2)])], ein=0.05)),
         sz('Nicht eindeutig',
            'Diese Gleichung ist nicht die einzige. Nimmst du B als Stützpunkt, heissen die Spannvektoren B A und B C, also '
            'minus zwei, minus eins, minus eins und minus drei, zwei, eins. Die Gleichung sieht anders aus, sie beschreibt aber '
            'dieselbe Ebene. Zu einer Ebene gehören viele Parametergleichungen.',
            kette3(r'E\!:\ \vec r = %s' % pm(*B2), r' + \fa{s\,%s}' % pm(*BA2), r' + \fb{t\,%s}' % pm(*BC2), 300, 42, '@Nimmst', '@also', '@drei'),
            n('andere Gleichung,|dieselbe Ebene', 530, 'gruen', 46, ein='@beschreibt+0.4'),
            n('viele Parametergleichungen', 720, 'blau', 46, ein='@viele'),
            graf(W, AX2 + E2 + PKT2 + mitein(PAB2 + PAC2, None, '@Nimmst')
                 + mitein(pf(S2, B2, A2, 1) + pf(S2, B2, C2, 2), '@Nimmst'), ein=0.05)),
         sz('Sonderfall',
            'Ein Sonderfall: Statt C ist ein anderer dritter Punkt gegeben, sechs, zwei, drei. Der Vektor von A dorthin ist '
            'vier, zwei, zwei, das Doppelte von A B. Die Spannvektoren sind kollinear: Die drei Punkte liegen auf einer Geraden. '
            'Durch eine Gerade gehen unendlich viele Ebenen, eine eindeutige Ebene gibt es nicht. '
            'Prüfe das, bevor du die Gleichung aufschreibst.',
            f(r"C'\,(6 \mid 2 \mid 3)", 240, 46, ein='@anderer'),
            f(r"\overrightarrow{AC'} = %s = 2 \cdot \fa{%s}" % (pm(4, 2, 2), pm(*AB2)), 360, 44, ein='@Doppelte'),
            n('kollinear: drei Punkte|auf einer Geraden', 600, 'rot', 46, ein='@sind'),
            n('keine eindeutige Ebene', 780, 'rot', 46, ein='@unendlich'),
            graf(W, AX2 + pkt(S2, A2, 'A', 5, -0.10, -0.50) + pkt(S2, B2, 'B', 5, 0.10, -0.52)
                 + pkt(S2, C2S, 'C′', 5, 0.10, -0.52, ein='@anderer')
                 + [mit(lin(S2, plus3(A2, AB2, -0.5), plus3(A2, AB2, 2.3), 4, dicke=3, gest=True), ein='@Geraden')]
                 + mitein(pf(S2, A2, C2S, 2, dicke=10), '@dorthin') + PAB2, ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Ein Punkt wird Stützpunkt, die Spannvektoren führen zu den beiden anderen. '
            'Vorher prüfen, dass die Spannvektoren nicht kollinear sind.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'E\!:\ \vec r = \vec r_A + \fa{s\,\overrightarrow{AB}} + \fb{t\,\overrightarrow{AC}}', 420, 50, ein='@Stützpunkt'),
            n('zuerst prüfen: nicht kollinear', 570, 'blau', 46, ein='@Vorher'),
            graf(W, AX2 + E2 + PKT2 + PAB2 + PAC2, ein=0.05)),
         JETZT_DU,
     ])

# ---------------------------------------------------------------- Kontrollclip 2
AK2, BK2, CK2 = (1, 1, 0), (2, 3, 1), (4, 2, 3)      # eigene Zahlen: AB = (1|2|1), AC = (3|1|3), BC = (2|−1|2)
GEG2 = f(r'A\,(1 \mid 1 \mid 0),\quad B\,(2 \mid 3 \mid 1),\quad C\,(4 \mid 2 \mid 3)', 250, 42, ein=0.05)
clip('kontrolle-drei-punkte', 4, 'Ebenen sehen: Kontrollfragen zu drei Punkten',
     'Vier Fragen zur Ebene durch drei Punkte: einen Verbindungsvektor berechnen, die richtigen Spannvektoren wählen, '
     'drei Punkte auf einer Geraden erkennen und eine zweite Gleichung derselben Ebene deuten.',
     ['Ebene', 'drei Punkte', 'Spannvektoren', 'kollinear', 'Kontrollfragen'], [
         sz('Frage 1',
            'Spitze minus Fuss, also B minus A: zwei minus eins, drei minus eins, eins minus null. Das gibt eins, zwei, eins.',
            GEG2,
            f(r'\overrightarrow{AB} = %s - %s = \fc{%s}' % (pm(*BK2), pm(*AK2), pm(1, 2, 1)), 620, 44, ein=1.0)),
         sz('Frage 2',
            'Spannvektoren liegen in der Ebene. Sie führen vom Stützpunkt A zu den beiden anderen Punkten: A B und A C. '
            'Ortsvektoren starten im Ursprung und liegen meist nicht in der Ebene.',
            GEG2,
            f(glE(AK2, (1, 2, 1), (3, 1, 3)), 620, 42, ein=1.0)),
         sz('Frage 3',
            'Der Vektor von A zum neuen Punkt ist drei, sechs, drei, das Dreifache von A B. Die drei Punkte liegen auf einer Geraden. '
            'Um diese Gerade lässt sich eine Ebene drehen wie eine Tür um ihre Angel: Es gibt unendlich viele.',
            GEG2,
            f(r'%s = 3 \cdot %s' % (pm(3, 6, 3), pm(1, 2, 1)), 620, 44, ein=1.0),
            n('auf einer Geraden:|unendlich viele Ebenen', 830, 'rot', 44, ein='@Geraden')),
         sz('Frage 4',
            'Auch diese Gleichung führt mit passenden Parametern zu A, zu B und zu C. Drei Punkte legen die Ebene fest, '
            'also ist es dieselbe Ebene. Die Parametergleichung ist nicht eindeutig.',
            GEG2,
            f(glE(BK2, (-1, -2, -1), (2, -1, 2)), 620, 42, ein=1.0),
            n('dieselbe Ebene', 830, 'gruen', 46, ein='@also')),
         sz('Merke',
            'Zum Mitnehmen: Spannvektoren sind Verbindungsvektoren zwischen den Punkten, keine Ortsvektoren. '
            'Und drei Punkte auf einer Geraden legen keine Ebene fest.',
            titel('Zum Mitnehmen', 250, 76),
            n('Spannvektoren: von Punkt zu Punkt|drei Punkte auf einer Geraden:|keine eindeutige Ebene', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'Welcher Vektor (als Zeile geschrieben) führt von A nach B?', ['(1 | 2 | 1)', '(3 | 4 | 1)', '(−1 | −2 | −1)'], 0,
              {0: 'Ja.', 1: 'Das ist die Summe. Gefragt ist der Weg von A nach B.', 2: 'Die Richtung ist verkehrt: Welcher Punkt ist die Spitze?'},
              sprich='Welcher Vektor führt von A nach B?',
              rueck_sprich={1: 'Das ist die Summe. Gefragt ist der Weg von A nach B.', 2: 'Die Richtung ist verkehrt: Welcher Punkt ist die Spitze?'}, k=1),
         wahl('Frage 2', 'A ist Stützpunkt. Welche zwei Vektoren spannen die Ebene durch A, B und C auf?',
              ['AB, AC', 'Ortsvektoren von B und C', 'AB, BA'], 0,
              {0: 'Ja.', 1: 'Ortsvektoren starten im Ursprung. Wo starten Spannvektoren?', 2: 'Vergleiche die Richtungen dieser beiden Vektoren.'},
              sprich='A ist Stützpunkt. Welche zwei Vektoren spannen die Ebene durch A, B und C auf?',
              rueck_sprich={1: 'Ortsvektoren starten im Ursprung. Wo starten Spannvektoren?', 2: 'Vergleiche die Richtungen dieser beiden Vektoren.'}, k=0),
         wahl('Frage 3', 'Statt C ist der Punkt (4 | 7 | 3) gegeben. Wie viele Ebenen enthalten die drei Punkte?',
              ['unendlich viele', 'genau eine', 'keine'], 0,
              {0: 'Ja.', 1: 'Berechne die beiden Spannvektoren und vergleiche sie.', 2: 'Drei Punkte liegen immer in mindestens einer Ebene.'},
              sprich='Statt C ist der Punkt vier, sieben, drei gegeben. Wie viele Ebenen enthalten die drei Punkte?',
              rueck_sprich={1: 'Berechne die beiden Spannvektoren und vergleiche sie.', 2: 'Drei Punkte liegen immer in mindestens einer Ebene.'}, k=2),
         wahl('Frage 4', 'Neu ist B der Stützpunkt, die Spannvektoren sind BA und BC. Was beschreibt diese Gleichung?',
              ['dieselbe Ebene', 'echt parallel', 'schneidend'], 0,
              {0: 'Ja.', 1: 'Liegen A, B und C auch in der neuen Ebene?', 2: 'Liegen A, B und C auch in der neuen Ebene?'},
              sprich='Neu ist B der Stützpunkt, die Spannvektoren sind B A und B C. Was beschreibt diese Gleichung?',
              rueck_sprich={1: 'Liegen A, B und C auch in der neuen Ebene?', 2: 'Liegen A, B und C auch in der neuen Ebene?'}, k=1),
     ], art='Kontrollclip')

# ================================================================ Clip 3: Punktprobe
A3, U3, V3 = (1, 0, 2), (2, 1, 0), (1, 3, 1)
SB3, TB3 = (-1, 3), (0, 2)
P3_, Q3_ = (6, 5, 3), (6, 5, 4)
S3 = blick([plus3(A3, U3, s, V3, t) for s in SB3 for t in TB3] + [(0, 0, 0), (6.5, 0, 0), (0, 5.0, 0), (0, 0, 5.0), Q3_], az=15, el=50)
AX3 = achsen(S3, 6.5, 5.0, 5.0)
E3 = ebene(S3, A3, U3, V3, SB3, TB3)
PA3 = pkt(S3, A3, 'A', 5, -0.30, -0.40)
PP3 = pkt(S3, P3_, 'P', 5, 0.36, -0.22)
ZL3 = [r'\text{I}\quad\ \ 1 + 2s + t = 6', r'\text{II}\quad\ s + 3t = 5', r'\text{III}\quad 2 + t = 3']


def zeilen3(y0=270, g=40, dy=70, ein=(0.05, 0.05, 0.05)):
    return [f(ZL3[i], y0 + i * dy, g, ein=ein[i]) for i in range(3)]


clip('punktprobe', 5, 'Ebenen sehen: die Punktprobe',
     'Liegt ein Punkt in der Ebene? Der Ansatz liefert drei Gleichungen für die zwei Parameter s und t. Zwei Gleichungen '
     'bestimmen s und t, die dritte prüft. Erst wenn alle drei mit demselben Zahlenpaar stimmen, liegt der Punkt in der Ebene.',
     ['Punktprobe', 'Ebene', 'Parametergleichung', 'Gleichungssystem', 'Probe', 'Parameter'], [
         sz('Die Frage',
            'Gegeben sind eine Ebene E und ein Punkt P mit den Koordinaten sechs, fünf, drei. Liegt P in der Ebene? '
            'Am Bild lässt sich das nicht entscheiden: Ein Raumbild zeigt nicht, ob ein Punkt in der Ebene liegt oder davor schwebt. '
            'Das entscheidet die Rechnung, die Punktprobe.',
            f(glE(A3, U3, V3), 250, 42, ein=0.5),
            f(r'P\,(6 \mid 5 \mid 3)', 470, 46, ein='@Punkt'),
            n('Liegt P in E?', 580, 'orange', 46, ein='@Liegt'),
            n('Punktprobe: rechnen, nicht schauen', 710, 'blau', 44, ein='@Rechnung'),
            graf(W, AX3 + E3 + PA3 + pf(S3, A3, plus3(A3, U3), 1) + pf(S3, A3, plus3(A3, V3), 2) + mitein(PP3, '@Punkt'), ein=0.3)),
         sz('Ansatz',
            'P liegt genau dann in E, wenn es ein Zahlenpaar s und t gibt, das auf P führt. Setz den Ortsvektor von P für r ein. '
            'Das gibt drei Gleichungen. Die erste Zeile, für x: eins plus zwei s plus t gleich sechs. '
            'Die zweite Zeile, für y: s plus drei t gleich fünf. Die dritte Zeile, für z: zwei plus t gleich drei.',
            f(r'%s = %s + \fa{s\,%s} + \fb{t\,%s}' % (pm(*P3_), pm(*A3), pm(*U3), pm(*V3)), 270, 40, ein='@Setz'),
            f(ZL3[0], 470, 44, ein='@erste'), f(ZL3[1], 560, 44, ein='@Zeile#2-0.3'), f(ZL3[2], 650, 44, ein='@dritte'),
            graf(W, AX3 + E3 + PA3 + pf(S3, A3, plus3(A3, U3), 1) + pf(S3, A3, plus3(A3, V3), 2) + PP3, ein=0.05)),
         sz('Zwei Gleichungen bestimmen',
            'Drei Gleichungen, aber nur zwei Unbekannte. Zwei Gleichungen bestimmen s und t. Am einfachsten ist die dritte Zeile: '
            't gleich eins. Eingesetzt in die zweite Zeile: s plus drei gleich fünf, also s gleich zwei.',
            *zeilen3(),
            n('zwei Unbekannte: s und t', 500, 'blau', 44, ein='@Unbekannte'),
            kette(r'\text{III:}\quad 2 + t = 3', r'\ \ \Rightarrow\ \ \fb{t = 1}', 620, 46, '@einfachsten', '@gleich#3'),
            kette(r'\text{II:}\quad s + 3 \cdot 1 = 5', r'\ \ \Rightarrow\ \ \fa{s = 2}', 720, 46, '@Eingesetzt', '@also'),
            graf(W, AX3 + E3 + PA3 + pf(S3, A3, plus3(A3, U3), 1) + pf(S3, A3, plus3(A3, V3), 2) + PP3, ein=0.05)),
         sz('Die dritte prüft',
            'Jetzt kommt der entscheidende Schritt: Die übrige Gleichung, hier die erste, muss mit denselben Werten auch stimmen. '
            'Eins plus vier plus eins gibt sechs. Das stimmt. Also liegt P in der Ebene, mit s gleich zwei und t gleich eins.',
            *zeilen3(),
            f(r'\fa{s = 2},\quad \fb{t = 1}', 500, 44, ein=0.3),
            kette(r'\text{I:}\quad 1 + 2 \cdot \fa{2} + \fb{1}', r' = 6\ \ \fc{\checkmark}', 610, 46, '@übrige', '@stimmt#2'),
            n('P liegt in E', 740, 'gruen', 50, ein='@Also'),
            graf(W, AX3 + E3 + PA3 + PP3
                 + [weg(S3, A3, plus3(A3, U3, 2), 1, '@Also', '@Also+1.3'), weg(S3, plus3(A3, U3, 2), P3_, 2, '@Also+1.5', '@Also+2.6'),
                    laeufer(S3, [('@Also', A3), ('@Also+1.3', plus3(A3, U3, 2)), ('@Also+1.5', plus3(A3, U3, 2)), ('@Also+2.6', P3_)])], ein=0.05)),
         sz('Gegenbeispiel',
            'Nun der Punkt Q mit sechs, fünf, vier. Die dritte Zeile gibt t gleich zwei, die zweite dann s gleich minus eins. '
            'Die Probe in der ersten Zeile: eins minus zwei plus zwei gibt eins, nicht sechs. Kein Zahlenpaar passt für alle drei Zeilen: '
            'Q liegt nicht in der Ebene. Wer die Probe weglässt, übersieht das.',
            f(r'Q\,(6 \mid 5 \mid 4)', 250, 46, ein=0.5),
            f(r'\text{III:}\quad 2 + t = 4\ \ \Rightarrow\ \ \fb{t = 2}', 370, 44, ein='@dritte'),
            f(r'\text{II:}\quad s + 3 \cdot 2 = 5\ \ \Rightarrow\ \ \fa{s = -1}', 460, 44, ein='@dann-0.4'),
            kette(r'\text{I:}\quad 1 + 2 \cdot (-1) + 2', r' = 1\ \fd{\neq 6}', 570, 44, '@Probe', '@nicht'),
            n('Q liegt nicht in E', 700, 'rot', 50, ein='@liegt'),
            n('die Probe gehört immer dazu', 800, 'blau', 44, ein='@weglässt'),
            graf(W, AX3 + E3 + PA3 + PP3 + pkt(S3, Q3_, 'Q', 5, 0.36, 0.20, ein=0.5, aus='@Kein') + pkt(S3, Q3_, 'Q', 4, 0.36, 0.20, ein='@Kein')
                 + [mit(lin(S3, P3_, Q3_, 4, gest=True, dicke=3), ein='@Kein')], ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Zwei Zeilen bestimmen s und t, die dritte Zeile prüft. Passt sie, liegt der Punkt in der Ebene. '
            'Passt sie nicht, liegt er daneben.',
            titel('Zum Mitnehmen', 250, 76),
            n('zwei Zeilen, die s und t festlegen', 400, 'blau', 46, ein='@Zwei'),
            n('dritte Zeile: prüfen', 500, 'orange', 46, ein='@dritte'),
            n('passt: in E|passt nicht: nicht in E', 620, 'gruen', 46, ein='@liegt')),
         JETZT_DU,
     ])

# ---------------------------------------------------------------- Kontrollclip 3
AK3, UK3, VK3 = (0, 1, 1), (1, 1, 0), (0, 2, 1)
GEG3 = f(glE(AK3, UK3, VK3), 250, 40, ein=0.05)
clip('kontrolle-punktprobe', 6, 'Ebenen sehen: Kontrollfragen zur Punktprobe',
     'Vier Fragen zur Punktprobe: s und t aus zwei Zeilen bestimmen, mit der dritten Zeile entscheiden, einen Punkt '
     'neben der Ebene erkennen und eine fehlende Koordinate berechnen.',
     ['Punktprobe', 'Ebene', 'Parameter', 'Probe', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die x-Zeile heisst s gleich drei. Die z-Zeile heisst eins plus t gleich eins, also t gleich null.',
            GEG3,
            f(r'x\!:\ \ \fa{s = 3}', 600, 46, ein=1.0),
            kette(r'z\!:\ \ 1 + t = 1', r'\ \ \Rightarrow\ \ \fb{t = 0}', 700, 46, '@heisst#2', '@also')),
         sz('Frage 2',
            'Die y-Zeile entscheidet: eins plus drei plus null gibt vier. Das passt. P liegt in E.',
            GEG3,
            f(r'y\!:\ \ 1 + \fa{3} + 2 \cdot \fb{0} = 4\ \ \fc{\checkmark}', 620, 46, ein=1.0),
            n('P liegt in E', 740, 'gruen', 48, ein='@passt')),
         sz('Frage 3',
            'Die x-Zeile gibt s gleich drei, die z-Zeile t gleich zwei. In der y-Zeile steht dann eins plus drei plus vier, '
            'das gibt acht und nicht sechs. Q liegt nicht in E.',
            GEG3,
            f(r'\fa{s = 3},\quad \fb{t = 2}', 600, 46, ein=1.0),
            f(r'y\!:\ \ 1 + 3 + 2 \cdot 2 = 8\ \fd{\neq 6}', 700, 46, ein='@steht'),
            n('Q liegt nicht in E', 810, 'rot', 48, ein='@nicht')),
         sz('Frage 4',
            'Die x-Zeile gibt s gleich eins, die z-Zeile t gleich zwei. Die y-Zeile liefert jetzt die fehlende Koordinate: '
            'eins plus eins plus vier gibt sechs.',
            GEG3,
            f(r'\fa{s = 1},\quad \fb{t = 2}', 600, 46, ein=1.0),
            f(r'y = 1 + 1 + 2 \cdot 2 = \fc{6}', 700, 46, ein='@liefert')),
         sz('Merke',
            'Zum Mitnehmen: Zwei Zeilen bestimmen s und t, die dritte Zeile prüft. Erst wenn alle drei passen, '
            'liegt der Punkt in der Ebene.',
            titel('Zum Mitnehmen', 250, 76),
            n('zwei Zeilen, die s und t festlegen;|die dritte prüft', 400, 'blau', 46, ein=1.0)),
     ], [
         wahl('Frage 1', 'P(3 | 4 | 1): Welche Werte liefern die x-Zeile und die z-Zeile?', ['s = 3, t = 0', 's = 3, t = 1', 's = 0, t = 3'], 0,
              {0: 'Ja.', 1: 'Die z-Zeile enthält auch die 1 des Stützvektors.', 2: 'Welcher Parameter steht in der x-Zeile?'},
              sprich='Der Punkt P hat die Koordinaten drei, vier, eins. Welche Werte liefern die x-Zeile und die z-Zeile?',
              rueck_sprich={1: 'Die z-Zeile enthält auch die Eins des Stützvektors.', 2: 'Welcher Parameter steht in der x-Zeile?'}, k=0),
         wahl('Frage 2', 'Mit s = 3 und t = 0: Liegt P(3 | 4 | 1) in E?', ['ja', 'nein', 'nicht entscheidbar'], 0,
              {0: 'Ja.', 1: 'Setz s und t in die y-Zeile ein.', 2: 'Eine Zeile ist noch ungenutzt.'},
              sprich='Mit s gleich drei und t gleich null: Liegt der Punkt P drei, vier, eins in E?',
              rueck_sprich={1: 'Setz s und t in die y-Zeile ein.', 2: 'Eine Zeile ist noch ungenutzt.'}, k=2),
         wahl('Frage 3', 'Liegt Q(3 | 6 | 3) in E?', ['nein, eine Zeile passt nicht', 'ja, mit s = 3 und t = 2', 'nein, es gibt kein s'], 0,
              {0: 'Ja.', 1: 'Zwei Zeilen passen. Und die dritte?', 2: 'Die x-Zeile liefert ein s. Rechne weiter.'},
              sprich='Liegt der Punkt Q mit den Koordinaten drei, sechs, drei in E?',
              rueck_sprich={1: 'Zwei Zeilen passen. Und die dritte?', 2: 'Die x-Zeile liefert ein s. Rechne weiter.'}, k=1),
         wahl('Frage 4', 'R(1 | y | 3) liegt in E. Wie gross ist y?', ['y = 6', 'y = 5', 'y = 4'], 0,
              {0: 'Ja.', 1: 'Auch der Stützvektor trägt zur y-Zeile bei.', 2: 'Prüfe t mit der z-Zeile.'},
              sprich='Der Punkt R hat die Koordinaten eins, y, drei und liegt in E. Wie gross ist y?',
              rueck_sprich={1: 'Auch der Stützvektor trägt zur y-Zeile bei.', 2: 'Prüfe t mit der z-Zeile.'}, k=2),
     ], art='Kontrollclip')

# ================================================================ Clip 4: Gerade trifft Ebene
A4, U4, V4 = (1, 0, 0), (1, 1, 0), (0, 1, 2)
Q4, D4R = (0, 4, 6), (1, -1, -2)
SB4, TB4 = (-0.5, 2.5), (-0.25, 2.25)
DP4 = (2, 2, 2)
G4A, G4B = plus3(Q4, D4R, -0.2), plus3(Q4, D4R, 3.4)
S4 = blick([plus3(A4, U4, s, V4, t) for s in SB4 for t in TB4] + [(0, 0, 0), (4.6, 0, 0), (0, 3.0, 0), (0, 0, 6.0), G4A, G4B], az=40)
AX4 = achsen(S4, 4.6, 3.0, 6.0)
E4 = ebene(S4, A4, U4, V4, SB4, TB4)


def hinter(si, X, A, u, v, sb, tb):
    """Liegt X vom Betrachter aus hinter dem Ebenenstück? Der Sehstrahl X + λ·d (d zum Betrachter) trifft das Stück mit λ > 0."""
    d = si.d
    # A + s u + t v − λ d = X  → 3×3 nach Cramer
    def det(a, b, c):
        return (a[0] * (b[1] * c[2] - b[2] * c[1]) - b[0] * (a[1] * c[2] - a[2] * c[1]) + c[0] * (a[1] * b[2] - a[2] * b[1]))
    md = tuple(-k for k in d)
    r_ = tuple(X[k] - A[k] for k in range(3))
    D_ = det(u, v, md)
    s, t, lam = det(r_, v, md) / D_, det(u, r_, md) / D_, det(u, v, r_) / D_
    return lam > 1e-6 and sb[0] <= s <= sb[1] and tb[0] <= t <= tb[1]


def gerade(si, Q, d, r0, r1, A, u, v, sb, tb, farbe=5, dicke=5, ein=None, aus=None, n_=140):
    """Gerade von r0 bis r1; Stücke hinter dem Ebenenstück gestrichelt und dünner."""
    aus_, k0, h0 = [], 0, None
    for k in range(n_):
        h = hinter(si, plus3(Q, d, r0 + (r1 - r0) * (k + 0.5) / n_), A, u, v, sb, tb)
        if h0 is None:
            h0 = h
        if h != h0:
            aus_.append(mit(S(si.p(plus3(Q, d, r0 + (r1 - r0) * k0 / n_)), si.p(plus3(Q, d, r0 + (r1 - r0) * k / n_)), farbe, gest=h0, dicke=dicke if not h0 else 2.5), ein=ein, aus=aus))
            k0, h0 = k, h
    aus_.append(mit(S(si.p(plus3(Q, d, r0 + (r1 - r0) * k0 / n_)), si.p(plus3(Q, d, r1)), farbe, gest=h0, dicke=dicke if not h0 else 2.5), ein=ein, aus=aus))
    return aus_


GER4 = gerade(S4, Q4, D4R, -0.2, 3.4, A4, U4, V4, SB4, TB4)
GN4 = [T(S4.p(G4A)[0] + 0.34, S4.p(G4A)[1] - 0.05, 'g', 5, 'middle', 32), T(S4.p(plus3(A4, U4, SB4[1], V4, TB4[1]))[0] + 0.30, S4.p(plus3(A4, U4, SB4[1], V4, TB4[1]))[1] - 0.1, 'E', 5, 'middle', 32)]
RH4 = next(k / 1000 for k in range(200, 2000) if hinter(S4, plus3(Q4, D4R, k / 1000), A4, U4, V4, SB4, TB4))      # ab hier läuft der Punkt hinter dem Ebenenstück


def lauf4(ab, bis):
    """Punkt auf g von r = 0.2 bis D; hinter dem Ebenenstück ist er offen gezeichnet."""
    th = ab + '+1.20'
    offen = laeufer(S4, [(th, plus3(Q4, D4R, RH4)), (bis, DP4)], 3, 0.15, aus=bis)
    offen['fuellung'] = 0
    offen['dicke'] = 3
    return [laeufer(S4, [(ab, plus3(Q4, D4R, 0.2)), (th, plus3(Q4, D4R, RH4))], 3, 0.15, aus=th), offen, mit(PKT(S4.p(DP4), 3, 0.15), ein=bis)]


PD4 = pkt(S4, DP4, 'D', 3, 0.42, 0.22, r=0.15)
ZL4 = [r'\text{I}\quad\ \ 1 + s = r', r'\text{II}\quad\ s + t = 4 - r', r'\text{III}\quad 2t = 6 - 2r']
G42, G43 = ((0, 0, 3), (1, 1, 0)), ((2, 1, 0), (1, 1, 0))
F4 = (0, 0, 3)
SBF4, TBF4 = (-0.25, 3.5), (-1.25, 1.25)      # Stück von F in der Szene «Zwei Ebenen»
for _s in SBF4:
    for _t in TBF4:
        _x, _y = S4.p(plus3(F4, U4, _s, V4, _t))
        assert 0.15 <= _x <= 9.85 and 0.15 <= _y <= 9.85, ('F ausserhalb des Fensters', _s, _t, _x, _y)

clip('durchstoss', 7, 'Ebenen sehen: Gerade trifft Ebene',
     'Wo durchstösst eine Gerade eine Ebene? Gleichsetzen liefert drei Gleichungen mit den drei Parametern r, s und t. '
     'Genau eine Lösung heisst Durchstosspunkt, ein Widerspruch echt parallel, eine wahre Aussage: Die Gerade liegt in der Ebene.',
     ['Durchstosspunkt', 'Gerade und Ebene', 'Gleichungssystem', 'echt parallel', 'Lagebeziehung', 'Parameter'], [
         sz('Gerade trifft Ebene',
            'Eine Gerade g und eine Ebene E im Raum. Meistens durchstösst die Gerade die Ebene in genau einem Punkt, '
            'dem Durchstosspunkt D. Dort liegt ein Punkt der Geraden zugleich in der Ebene. Genau das wird zur Gleichung.',
            f(glE(A4, U4, V4), 240, 40, ein=0.5),
            f(glG(Q4, D4R), 430, 40, ein=0.8),
            n('Durchstosspunkt D:|auf g und zugleich in E', 650, 'gruen', 46, ein='@Durchstosspunkt'),
            graf(W, AX4 + E4 + GER4 + GN4
                 + lauf4('@Meistens', '@Durchstosspunkt')
                 + [mit(T(S4.p(DP4)[0] + 0.42, S4.p(DP4)[1] + 0.22, 'D', 3, 'middle', 30, False), ein='@Durchstosspunkt')], ein=0.3)),
         sz('Gleichsetzen',
            'Setz die beiden Gleichungen gleich. Wichtig: Die Gerade hat ihren eigenen Parameter r, die Ebene hat s und t. '
            'Das sind drei verschiedene Unbekannte. Zeile für Zeile entstehen drei Gleichungen. Die erste: eins plus s gleich r. '
            'Die zweite: s plus t gleich vier minus r. Die dritte: zwei t gleich sechs minus zwei r.',
            f(r'%s + \fa{s\,%s} + \fb{t\,%s} = %s + r\,%s' % (pm(*A4), pm(*U4), pm(*V4), pm(*Q4), pm(*D4R)), 250, 36, ein='@Setz'),
            n('drei Unbekannte: r, s, t', 450, 'orange', 46, ein='@verschiedene'),
            f(ZL4[0], 570, 44, ein='@erste'), f(ZL4[1], 660, 44, ein='@erste+2.4'), f(ZL4[2], 750, 44, ein='@dritte'),
            graf(W, AX4 + E4 + GER4 + GN4 + PD4, ein=0.05)),
         sz('Lösen',
            'Drei Gleichungen, drei Unbekannte: Das ist ein lineares Gleichungssystem. Aus der ersten Gleichung folgt s gleich r minus eins, '
            'aus der dritten t gleich drei minus r. Beides in die zweite eingesetzt: r minus eins plus drei minus r gleich vier minus r. '
            'Links bleibt zwei, also ist r gleich zwei. Damit sind s gleich eins und t gleich eins.',
            f(ZL4[0], 240, 38, ein=0.05), f(ZL4[1], 305, 38, ein=0.05), f(ZL4[2], 370, 38, ein=0.05),
            f(r'\text{I:}\quad s = r - 1', 480, 42, ein='@ersten'),
            f(r'\text{III:}\quad t = 3 - r', 560, 42, ein='@dritten'),
            f(r'\text{II:}\quad (r - 1) + (3 - r) = 4 - r', 650, 42, ein='@eingesetzt'),
            kette(r'2 = 4 - r', r'\ \ \Rightarrow\ \ \fc{r = 2}', 740, 44, '@Links', '@also'),
            f(r'\fa{s = 1},\quad \fb{t = 1}', 830, 44, ein='@Damit'),
            graf(W, AX4 + E4 + GER4 + GN4 + PD4, ein=0.05)),
         sz('Durchstosspunkt',
            'Den Durchstosspunkt erhältst du, wenn du r gleich zwei in die Geradengleichung einsetzt: null plus zwei, vier minus zwei, '
            'sechs minus vier. D hat die Koordinaten zwei, zwei, zwei. Zur Kontrolle setzt du s gleich eins und t gleich eins '
            'in die Ebenengleichung ein: Es kommt derselbe Punkt heraus.',
            *kette(r'%s + 2\,%s' % (pm(*Q4), pm(*D4R)), r' = \fc{%s}' % pm(*DP4), 250, 42, '@einsetzt-0.8', '@Koordinaten'),
            f(r'D\,(2 \mid 2 \mid 2)', 470, 50, ein='@Koordinaten'),
            f(r'%s + \fa{1\,%s} + \fb{1\,%s} = %s\ \ \fc{\checkmark}' % (pm(*A4), pm(*U4), pm(*V4), pm(*DP4)), 640, 40, ein='@Kontrolle'),
            graf(W, AX4 + E4 + GER4 + GN4 + PD4
                 + [weg(S4, A4, plus3(A4, U4), 1, '@Kontrolle', '@Kontrolle+1.2'), weg(S4, plus3(A4, U4), DP4, 2, '@Kontrolle+1.4', '@Kontrolle+2.6')]
                 + pkt(S4, A4, None, 5, ein='@Kontrolle'), ein=0.05)),
         sz('Sonderfälle',
            'Nicht jede Gerade durchstösst die Ebene. Bleibt beim Lösen ein Widerspruch stehen, zum Beispiel zwei gleich drei, '
            'dann gibt es keinen gemeinsamen Punkt: Die Gerade ist echt parallel zur Ebene. Bleibt eine wahre Aussage wie null gleich null '
            'und r ist frei wählbar, dann liegt die Gerade ganz in der Ebene.',
            f(glG(*G42, name='g_2'), 230, 36, ein='@Widerspruch'),
            n('Widerspruch (2 = 3):|echt parallel zu E', 420, 'rot', 44, ein='@keinen'),
            f(glG(*G43, name='g_3'), 590, 36, ein='@wahre'),
            n('wahre Aussage (0 = 0), r frei:|g liegt in E', 780, 'gruen', 44, ein='@liegt'),
            graf(W, AX4 + E4 + GN4[1:]
                 + mitein(gerade(S4, G42[0], G42[1], -0.3, 3.3, A4, U4, V4, SB4, TB4, 4), '@Widerspruch')
                 + [mit(T(S4.p(plus3(G42[0], G42[1], 3.3))[0] + 0.42, S4.p(plus3(G42[0], G42[1], 3.3))[1] + 0.05, 'g₂', 4, 'middle', 30), ein='@Widerspruch')]
                 + [mit(lin(S4, plus3(G43[0], G43[1], -1.5), plus3(G43[0], G43[1], 1.5), 3, dicke=6), ein='@wahre'),
                    mit(T(S4.p(plus3(G43[0], G43[1], 1.5))[0] + 0.45, S4.p(plus3(G43[0], G43[1], 1.5))[1] - 0.25, 'g₃', 3, 'middle', 30), ein='@wahre')], ein=0.05)),
         sz('Zwei Ebenen',
            'Dieselben drei Lagen gibt es bei zwei Ebenen: Sie schneiden sich in einer Geraden, sie sind echt parallel oder sie sind identisch. '
            'Ein Beispiel: Die Ebene F hat dieselben Spannvektoren wie E. Ihr Stützpunkt null, null, drei liegt aber nicht in E, '
            'das zeigt die Punktprobe. Also ist F echt parallel zu E.',
            n('zwei Ebenen: Schnittgerade,|echt parallel oder identisch', 240, 'blau', 44, ein='@schneiden'),
            f(glE(F4, U4, V4, name='F').replace('F\\!:', '\\fd{F}\\!:'), 450, 40, ein='@Beispiel'),
            f(r'\fa{s = -1},\ \fb{t = 1}\!:\quad z = 2\ \fd{\neq 3}', 640, 42, ein='@Punktprobe'),
            n('Stützpunkt nicht in E:|F echt parallel zu E', 760, 'rot', 44, ein='@Also'),
            # Bild nach der Durchsicht (27.12.2026): F rot und nicht deckungsgleich mit E; der Abstand wird auf der z-Achse gezeigt,
            # wo er im Bild gross ist — E trifft sie in (0|0|2) (s = -1, t = 1), F hat dort ihren Stützpunkt (0|0|3).
            graf(W, AX4 + ebene(S4, A4, U4, V4, (-1.25, SB4[1]), TB4)
                 + mitein(ebene(S4, F4, U4, V4, SBF4, TBF4, fu=0.10, farbe=4), '@Beispiel')
                 + [T(S4.p(plus3(A4, U4, SB4[1], V4, TB4[1]))[0] + 0.30, S4.p(plus3(A4, U4, SB4[1], V4, TB4[1]))[1] - 0.25, 'E', 5, 'middle', 32),
                    mit(T(S4.p(plus3(F4, U4, SBF4[1], V4, TBF4[0]))[0] + 0.30, S4.p(plus3(F4, U4, SBF4[1], V4, TBF4[0]))[1] - 0.05, 'F', 4, 'middle', 32), ein='@Beispiel')]
                 + pkt(S4, F4, '(0 | 0 | 3)', 4, -1.05, 0.10, ein='@Stützpunkt', r=0.14, g=28)
                 + [mit(lin(S4, (0, 0, 2), F4, 4, dicke=7), ein='@liegt')]
                 + pkt(S4, (0, 0, 2), None, 5, ein='@liegt', r=0.12), ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Gleichsetzen, drei Gleichungen mit r, s und t lösen. Genau eine Lösung: Durchstosspunkt. '
            'Widerspruch: echt parallel. Wahre Aussage: Die Gerade liegt in der Ebene.',
            titel('Zum Mitnehmen', 250, 76),
            n('genau eine Lösung: Durchstosspunkt', 400, 'gruen', 44, ein='@Genau'),
            n('Widerspruch: echt parallel', 490, 'rot', 44, ein='@Widerspruch'),
            n('wahre Aussage: g liegt in E', 580, 'blau', 44, ein='@Wahre'),
            graf(W, AX4 + E4 + GER4 + GN4 + PD4, ein=0.05)),
         JETZT_DU,
     ])

# ---------------------------------------------------------------- Kontrollclip 4
AK4, UK4, VK4, QK4, DK4 = (0, 0, 1), (1, 0, 1), (0, 1, 1), (4, 3, 2), (-1, -1, 0)
GEG4 = [f(glE(AK4, UK4, VK4), 230, 36, ein=0.05), f(glG(QK4, DK4), 400, 36, ein=0.05)]
clip('kontrolle-durchstoss', 8, 'Ebenen sehen: Kontrollfragen zum Durchstosspunkt',
     'Vier Fragen zu Gerade und Ebene: die Unbekannten des Gleichungssystems zählen, aus der Lösung den Durchstosspunkt '
     'bestimmen, eine wahre Aussage deuten und die Lage zweier Ebenen ohne gemeinsamen Punkt benennen.',
     ['Durchstosspunkt', 'Gerade und Ebene', 'Lagebeziehung', 'echt parallel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Ebene bringt s und t mit, die Gerade ihr eigenes r. Das sind drei Unbekannte in drei Gleichungen.',
            *GEG4,
            f(r's = 4 - r,\qquad t = 3 - r,\qquad 1 + s + t = 2', 620, 42, ein=1.0),
            n('drei Unbekannte: r, s, t', 730, 'gruen', 46, ein='@drei')),
         sz('Frage 2',
            'r gleich drei in die Geradengleichung: vier minus drei, drei minus drei, zwei plus null. Der Durchstosspunkt ist '
            'eins, null, zwei. Die Ebenengleichung liefert mit s gleich eins und t gleich null denselben Punkt.',
            *GEG4,
            f(r'%s + 3\,%s = \fc{%s}' % (pm(*QK4), pm(*DK4), pm(1, 0, 2)), 620, 42, ein=1.0),
            f(r'D\,(1 \mid 0 \mid 2)', 830, 48, ein='@ist')),
         sz('Frage 3',
            'Null gleich null stimmt für jedes r. Jeder Punkt der Geraden liegt also in der Ebene: Die Gerade liegt in E.',
            n('0 = 0, r frei:|jeder Punkt von g liegt in E', 300, 'gruen', 46, ein=1.0)),
         sz('Frage 4',
            'Zwei Ebenen ohne gemeinsamen Punkt sind echt parallel. Windschief können nur zwei Geraden sein: '
            'Zwei Ebenen, die nicht parallel sind, schneiden sich immer in einer Geraden.',
            n('kein gemeinsamer Punkt:|echt parallel', 300, 'gruen', 46, ein=1.0),
            n('windschief: nur bei Geraden', 480, 'blau', 46, ein='@können')),
         sz('Merke',
            'Zum Mitnehmen: Gleichsetzen gibt drei Gleichungen mit r, s und t. Eine Lösung heisst Durchstosspunkt, '
            'ein Widerspruch echt parallel, und bei einer wahren Aussage liegt die Gerade in der Ebene.',
            titel('Zum Mitnehmen', 250, 76),
            n('eine Lösung: Durchstosspunkt|Widerspruch: echt parallel|wahre Aussage: g liegt in E', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'E und g werden gleichgesetzt. Wie viele Unbekannte hat das Gleichungssystem?', ['drei', 'zwei', 'eine'], 0,
              {0: 'Ja.', 1: 'Zähle die Parameter beider Gleichungen.', 2: 'Zähle die Parameter beider Gleichungen.'},
              sprich='E und g werden gleichgesetzt. Wie viele Unbekannte hat das Gleichungssystem?',
              rueck_sprich={1: 'Zähle die Parameter beider Gleichungen.', 2: 'Zähle die Parameter beider Gleichungen.'}, k=1),
         wahl('Frage 2', 'Das System hat die Lösung r = 3, s = 1, t = 0. Welcher Punkt ist der Durchstosspunkt?',
              ['(1 | 0 | 2)', '(3 | 1 | 0)', '(4 | 3 | 2)'], 0,
              {0: 'Ja.', 1: 'Das sind die Parameter. Wohin führen sie?', 2: 'Dieser Punkt gehört zu r = 0.'},
              sprich='Das System hat die Lösung r gleich drei, s gleich eins, t gleich null. Welcher Punkt ist der Durchstosspunkt?',
              rueck_sprich={1: 'Das sind die Parameter. Wohin führen sie?', 2: 'Dieser Punkt gehört zu r gleich null.'}, k=2),
         wahl('Frage 3', 'Bei einer anderen Geraden bleibt beim Lösen 0 = 0 stehen, r ist frei wählbar. Wie liegt sie?',
              ['liegt in E', 'echt parallel zu E', 'durchstösst E'], 0,
              {0: 'Ja.', 1: 'Dann gäbe es kein passendes r.', 2: 'Dann gäbe es genau ein r.'},
              sprich='Bei einer anderen Geraden bleibt beim Lösen null gleich null stehen, r ist frei wählbar. Wie liegt sie?',
              rueck_sprich={1: 'Dann gäbe es kein passendes r.', 2: 'Dann gäbe es genau ein r.'}, k=0),
         wahl('Frage 4', 'Zwei Ebenen haben keinen gemeinsamen Punkt. Wie liegen sie zueinander?', ['echt parallel', 'identisch', 'windschief'], 0,
              {0: 'Ja.', 1: 'Identische Ebenen haben alle Punkte gemeinsam.', 2: 'Bei welchen Objekten kommt diese Lage vor?'},
              sprich='Zwei Ebenen haben keinen gemeinsamen Punkt. Wie liegen sie zueinander?',
              rueck_sprich={1: 'Identische Ebenen haben alle Punkte gemeinsam.', 2: 'Bei welchen Objekten kommt diese Lage vor?'}, k=1),
     ], art='Kontrollclip')

# ================================================================ Clip 5: Flächen modellieren
A5, U5, V5 = (0, 0, 3), (8, 0, 0), (0, 4, 2)
DACH5 = [A5, plus3(A5, U5), plus3(A5, U5, 1, V5, 1), plus3(A5, V5)]
BOD5 = [(0, 0, 0), (8, 0, 0), (8, 4, 0), (0, 4, 0)]
S5 = blick(DACH5 + BOD5 + [(10.2, 0, 0), (0, 5.6, 0), (0, 0, 6.2), (9.6, 5.2, 5.6), (-1.2, -1.2, 2.4)], rand=0.6)
AX5 = achsen(S5, 10.2, 5.6, 6.2)


HK5 = next(k / 1000 for k in range(1, 1001) if hinter(S5, (6, 3, 4.5 * k / 1000 - 1e-4), A5, U5, V5, (0, 1), (0, 1))) * 4.5      # ab dieser Höhe verdeckt das Dach die Stütze


def stuetze5(ab, dauer):
    """Die Stütze wächst vom Boden zum Dach; das Stück hinter der Dachfläche ist gestrichelt."""
    tk = '%s+%.2f' % (ab, dauer * HK5 / 4.5)
    m = S5.p((6, 3, HK5))
    return [mit(S(S5.p(G5), S5.p(G5), 3, dicke=6), ein=ab, bewegung=[[ab, {}], [tk, {'bis': r3(m)}]]),
            mit(S(m, m, 3, dicke=4, gest=True), ein=tk, bewegung=[[tk, {}], ['%s+%.2f' % (ab, dauer), {'bis': r3(S5.p(H5))}]])]


def haus5(ein=None):
    a = [mit(V([S5.p(p) for p in BOD5], 5, 0.05, dicke=2), ein=ein)]
    for b, d_ in zip(BOD5, DACH5):
        a.append(mit(lin(S5, b, d_, 5, dicke=3), ein=ein))
    return a


DF5 = [V([S5.p(p) for p in DACH5], 5, 0.22, dicke=4)]
PU5 = pf(S5, A5, plus3(A5, U5), 1) + vn(S5, plus3(A5, U5, 0.5), 'u', 1, 0.0, -0.75)
PV5 = pf(S5, A5, plus3(A5, V5), 2) + vn(S5, plus3(A5, V5, 0.5), 'v', 2, 0.55, -0.15)
G5, H5 = (6, 3, 0), (6, 3, 4.5)
G5B, H5B = (9, 2, 0), (9, 2, 4)
GROSS5 = ebene(S5, A5, U5, V5, (-0.15, 1.2), (-0.3, 1.3), gitter=False, fu=0.07)

clip('modellieren', 9, 'Ebenen sehen: Flächen modellieren',
     'Ein Flugdach als Stück einer Ebene: Koordinatensystem festlegen, Stützpunkt und Spannvektoren aus den Massen ablesen, '
     'die Grenzen für s und t dazuschreiben. Damit lässt sich die Höhe des Dachs über jedem Bodenpunkt berechnen.',
     ['Modellieren', 'Ebene', 'Dachfläche', 'Parametergleichung', 'Koordinatensystem', 'Parameterbereich'], [
         sz('Das Flugdach',
            'Ein Flugdach über einem Veloständer: acht Meter breit, vier Meter tief. Die Vorderkante liegt drei Meter über dem Boden, '
            'die Hinterkante fünf Meter. Für die Rechnung braucht es ein Koordinatensystem: Der Ursprung liegt am Boden unter der '
            'vorderen linken Ecke. x läuft der Vorderkante entlang, y nach hinten, z nach oben. Die Einheit ist der Meter.',
            n('8 m breit, 4 m tief', 280, 'blau', 46, ein='@breit'),
            n('vorn 3 m hoch, hinten 5 m', 380, 'blau', 46, ein='@Vorderkante'),
            n('Ursprung: am Boden,|unter der Ecke vorn links', 520, 'orange', 44, ein='@Ursprung'),
            n('Einheit: Meter', 700, 'orange', 44, ein='@Einheit'),
            graf(W, mitein(AX5, '@Koordinatensystem') + haus5() + DF5
                 + [mit(T(S5.p((4, 0, 0))[0], S5.p((4, 0, 0))[1] - 0.45, '8 m', 5, 'middle', 28, False), ein='@breit'),
                    mit(T(S5.p((8, 2, 0))[0] + 0.55, S5.p((8, 2, 0))[1] - 0.25, '4 m', 5, 'middle', 28, False), ein='@tief'),
                    mit(T(S5.p((8, 0, 1.5))[0] + 0.50, S5.p((8, 0, 1.5))[1], '3 m', 5, 'middle', 28, False), ein='@Vorderkante'),
                    mit(T(S5.p((8, 4, 2.9))[0] + 0.52, S5.p((8, 4, 2.9))[1], '5 m', 5, 'middle', 28, False), ein='@Hinterkante')], ein=0.3)),
         sz('Modell',
            'Die Dachfläche ist ein Stück einer Ebene. Als Stützpunkt dient die vordere linke Ecke A: null, null, drei. '
            'Der Vektor u führt der Vorderkante entlang: acht, null, null. Der Vektor v führt die Schräge hinauf zur Hinterkante: '
            'vier Meter nach hinten und zwei Meter nach oben, also null, vier, zwei.',
            f(r'A\,(0 \mid 0 \mid 3)', 240, 46, ein='@Stützpunkt'),
            f(r'\fa{\vec u = %s}' % pm(*U5), 360, 44, ein='@entlang-0.8'),
            *kette(r'\fb{\vec v}', r'\fb{{} = %s}' % pm(*V5), 590, 44, '@Schräge', '@also'),
            graf(W, AX5 + haus5() + DF5 + pkt(S5, A5, 'A', 5, -0.36, 0.12, ein='@Stützpunkt')
                 + mitein(PU5, '@entlang-0.8') + mitein(PV5, '@Schräge'), ein=0.05)),
         sz('Ebene und Dach',
            'Damit steht die Gleichung. Aber Achtung: Die Ebene reicht unendlich weit, das Dach nicht. Zum Dach gehören nur die Punkte, '
            'bei denen s und t zwischen null und eins liegen. Mit s gleich eins bist du an der rechten Kante, '
            'mit t gleich eins an der Hinterkante.',
            f(glE(A5, U5, V5), 260, 42, ein=0.6),
            n('Ebene: ohne Rand', 490, 'blau', 44, ein='@unendlich'),
            f(r'\text{Dach:}\quad 0 \leq s \leq 1,\quad 0 \leq t \leq 1', 610, 44, ein='@zwischen'),
            graf(W, AX5 + mitein(GROSS5, '@unendlich') + haus5() + DF5 + pkt(S5, A5, 'A', 5, -0.36, 0.12) + PU5 + PV5
                 + [mit(lin(S5, DACH5[1], DACH5[2], 1, dicke=8), ein='@Kante-0.3', aus='@Hinterkante'),
                    mit(lin(S5, DACH5[3], DACH5[2], 2, dicke=8), ein='@Hinterkante')], ein=0.05)),
         sz('Höhe über einem Bodenpunkt',
            'Wie lang wird eine Stütze, die am Boden im Punkt sechs, drei steht? Senkrecht über diesem Punkt ist x gleich sechs und '
            'y gleich drei. Die erste Zeile gibt acht s gleich sechs, also s gleich null Komma sieben fünf. Die zweite Zeile gibt '
            'vier t gleich drei, also t gleich null Komma sieben fünf. Die dritte Zeile liefert die Höhe: drei plus zwei mal '
            'null Komma sieben fünf, das sind vier Komma fünf Meter. Beide Parameter liegen zwischen null und eins: Die Stütze trifft das Dach.',
            kette(r'x\!:\ \ 8s = 6', r'\ \ \Rightarrow\ \ \fa{s = 0.75}', 290, 44, '@erste', '@also'),
            kette(r'y\!:\ \ 4t = 3', r'\ \ \Rightarrow\ \ \fb{t = 0.75}', 390, 44, '@Zeile#2-0.3', '@also#2'),
            kette(r'z = 3 + 2 \cdot 0.75', r' = \fc{4.5\,\text{m}}', 510, 46, '@dritte', '@sind'),
            n('s und t zwischen 0 und 1:|die Stütze trifft das Dach', 650, 'gruen', 44, ein='@Beide'),
            graf(W, AX5 + haus5() + DF5 + pkt(S5, G5, '(6 | 3)', 5, 0.15, -0.48, ein=0.6)
                 + stuetze5('@Senkrecht', 1.5)
                 + pkt(S5, H5, '4.5 m', 3, 0.75, 0.05, ein='@sind', r=0.15), ein=0.05)),
         sz('Neben dem Dach',
            'Und der Bodenpunkt neun, zwei? Die erste Zeile gibt acht s gleich neun, also s gleich neun Achtel. Das ist grösser als eins. '
            'Über diesem Punkt liegt zwar die Ebene, aber nicht mehr das Dach: Der Punkt steht einen Meter neben der rechten Kante im Regen.',
            kette3(r'x\!:\ \ 8s = 9', r'\ \ \Rightarrow\ \ s = \tfrac{9}{8}', r'\ \fd{> 1}', 300, 46, '@erste', '@also', '@grösser'),
            n('in der Ebene,|aber neben dem Dach', 450, 'rot', 46, ein='@zwar'),
            graf(W, AX5 + GROSS5 + haus5() + DF5 + pkt(S5, G5B, '(9 | 2)', 5, 0.20, -0.48, ein=0.6)
                 + [mit(S(S5.p(G5B), S5.p(G5B), 4, dicke=4, gest=True), ein='@Über', bewegung=[['@Über', {}], ['@Über+1.2', {'bis': r3(S5.p(H5B))}]])]
                 + pkt(S5, H5B, None, 4, ein='@zwar', r=0.14), ein=0.05)),
         sz('Merke',
            'Zum Mitnehmen: Koordinatensystem festlegen, Stützpunkt und Spannvektoren aus den Massen ablesen, '
            'und die Grenzen für s und t dazuschreiben.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. Koordinatensystem und Einheit', 400, 'blau', 44, ein='@festlegen'),
            n('2. Stützpunkt, Spannvektoren', 490, 'blau', 44, ein='@Stützpunkt'),
            n('3. Grenzen für s und t', 580, 'blau', 44, ein='@Grenzen'),
            graf(W, AX5 + haus5() + DF5 + pkt(S5, A5, 'A', 5, -0.36, 0.12) + PU5 + PV5, ein=0.05)),
         JETZT_DU,
     ])

# ---------------------------------------------------------------- Kontrollclip 5
AK5, UK5, VK5 = (0, 0, 2.5), (6, 0, 0), (0, 4, 1)
GEG5 = f(glE(AK5, UK5, VK5), 250, 40, ein=0.05)
clip('kontrolle-modellieren', 10, 'Ebenen sehen: Kontrollfragen zum Modellieren',
     'Vier Fragen zu einem Flugdach als Stück einer Ebene: die Grenzen für s und t, die Höhe über einem Bodenpunkt, '
     'ein Punkt neben dem Dach und die Bedeutung der Komponenten eines Spannvektors.',
     ['Modellieren', 'Ebene', 'Dachfläche', 'Parameterbereich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Bei s gleich null und s gleich eins liegen die seitlichen Kanten, bei t gleich null und t gleich eins '
            'die vordere und die hintere. Dazwischen liegt das Dach.',
            GEG5,
            f(r'\text{Dach:}\quad 0 \leq s \leq 1,\quad 0 \leq t \leq 1', 620, 46, ein=1.0)),
         sz('Frage 2',
            'Die y-Zeile: vier t gleich eins, also t gleich null Komma zwei fünf. Die z-Zeile: zwei Komma fünf plus '
            'null Komma zwei fünf gibt zwei Komma sieben fünf Meter.',
            GEG5,
            f(r'y\!:\ \ 4t = 1\ \ \Rightarrow\ \ \fb{t = 0.25}', 600, 46, ein=1.0),
            f(r'z = 2.5 + 0.25 = \fc{2.75\,\text{m}}', 700, 46, ein='@plus')),
         sz('Frage 3',
            'Sieben Sechstel ist grösser als eins. Der Punkt liegt in der Ebene, aber neben dem Dach: '
            'einen Meter ausserhalb der rechten Kante.',
            GEG5,
            f(r's = \tfrac{7}{6}\ \fd{> 1}', 620, 48, ein=1.0),
            n('neben dem Dach', 740, 'rot', 46, ein='@neben')),
         sz('Frage 4',
            'Der Vektor v führt von der Vorderkante zur Hinterkante: vier Meter nach hinten und einen Meter nach oben. '
            'Die Hinterkante liegt also einen Meter höher, auf drei Komma fünf Metern.',
            GEG5,
            f(r'\fb{\vec v = %s}\!:\ \text{4 m nach hinten, 1 m nach oben}' % pm(*VK5), 630, 40, ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Die Gleichung beschreibt die ganze Ebene. Das Bauteil ist nur der Ausschnitt, '
            'den die Grenzen für s und t festlegen.',
            titel('Zum Mitnehmen', 250, 76),
            n('Gleichung: die ganze Ebene|Grenzen für s und t: das Bauteil', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'Die Gleichung beschreibt ein Flugdach (in Metern). Welche Punkte gehören zur Dachfläche?',
              ['s, t von 0 bis 1', 'alle s, t', 's, t grösser als 0'], 0,
              {0: 'Ja.', 1: 'Das ist die ganze Ebene. Das Dach hat Kanten.', 2: 'Dann hätte das Dach hinten und rechts keine Kante.'},
              sprich='Die Gleichung beschreibt ein Flugdach, in Metern. Welche Punkte gehören zur Dachfläche?',
              rueck_sprich={1: 'Das ist die ganze Ebene. Das Dach hat Kanten.', 2: 'Dann hätte das Dach hinten und rechts keine Kante.'}, k=2),
         wahl('Frage 2', 'Wie hoch liegt das Dach über dem Bodenpunkt (3 | 1)?', ['2.75 m', '3.5 m', '3 m'], 0,
              {0: 'Ja.', 1: 'So hoch liegt die Hinterkante. Welches t gehört zu y = 1?', 2: 'Das ist mit s gerechnet. Welcher Parameter steht in der z-Zeile?'},
              sprich='Wie hoch liegt das Dach über dem Bodenpunkt drei, eins?',
              rueck_sprich={1: 'So hoch liegt die Hinterkante. Welches t gehört zu y gleich eins?', 2: 'Das ist mit s gerechnet. Welcher Parameter steht in der z-Zeile?'}, k=1),
         wahl('Frage 3', 'Über dem Bodenpunkt (7 | 2) ergibt sich s = 7/6. Was heisst das?',
              ['neben dem Dach', 'an der Kante', 'darunter'], 0,
              {0: 'Ja.', 1: 'An der Kante wäre s genau 1.', 2: 'Vergleiche s mit der Grenze 1.'},
              sprich='Über dem Bodenpunkt sieben, zwei ergibt sich s gleich sieben Sechstel. Was heisst das?',
              rueck_sprich={1: 'An der Kante wäre s genau eins.', 2: 'Vergleiche s mit der Grenze eins.'}, k=0),
         wahl('Frage 4', 'Welche Zahl in der Gleichung sagt, wie viel höher die Hinterkante liegt als die Vorderkante?',
              ['die 1 in v', 'die 4 in v', 'die 2.5 im Stützvektor'], 0,
              {0: 'Ja.', 1: 'Die 4 misst, wie weit es nach hinten geht.', 2: 'Das ist die Höhe der Vorderkante.'},
              sprich='Welche Zahl in der Gleichung sagt, wie viel höher die Hinterkante liegt als die Vorderkante?',
              rueck_sprich={1: 'Die Vier misst, wie weit es nach hinten geht.', 2: 'Das ist die Höhe der Vorderkante.'}, k=1),
     ], art='Kontrollclip')

# ---------------------------------------------------------------- Meldungen
if FEHLT:
    print('ohne gemessene Wortzeit (geschätzt):', len(FEHLT))
    if os.environ.get('FEHLT'):
        for c_, s_, w_ in FEHLT:
            print('   ', c_.replace(PRAEFIX, ''), '|', s_, '|', w_)
if os.environ.get('ANKER'):
    for a_ in ANKER:
        print('  %-22s %-26s @%-18s #%d → %-18s %5.1f s' % a_)
