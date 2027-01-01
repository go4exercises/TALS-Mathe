"""Erzeugt die zehn Drehbücher des Leitprogramms Pyramiden, Kegel und Stümpfe (SP 4.2b, 27.12.2026).

  python3 scripts/lp/pyramiden-kegel-stuempfe/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-2b-lp-…). Nach der Vertonung den Sprechertext nicht mehr ändern.

Die Helfer bis `clip` stammen aus dem Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/clips.py):
Rechnung und Notizen links (x 150), die Figur rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren",
"achsen": false, ohne Karo.

Raumbilder: Jeder Körper wird in raum.py projiziert (senkrechte Parallelprojektion), verdeckte Kanten gestrichelt und
dünner. Bewegung: Die Höhe wächst, die Spitze wandert (linear im Bild), ein Stützdreieck wird aus dem Körper
herausgehoben (seine Ecken wandern in die wahre Gestalt), der Kegelmantel rollt zum Sektor ab (`abrollen`:
Stützpunkte alle 0.05 s), die abgeschnittene Spitze hebt ab (Verschiebung).

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (bei Fragen
ohne Bild nichts); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort). Alle Fragen sind Wahlfragen.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Grundfläche (G), Grundkante a, Radius r                        \\fa{…}
  2 orange = Mantel (M), Seitenhöhe h_s, Mantellinie m                      \\fb{…}
  3 grün   = die Körperhöhe h (auch x, die Höhe der Ergänzungsspitze)       \\fc{…}
  4 rot    = Fehler                                                        \\fd{…}
  5 Tinte  = Seitenkante s, neutral (Beschriftung, Hilfslinien)
Alle Zahlen in zahlen.py nachgerechnet.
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
PRAEFIX = 's4-2b-lp-'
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


EINER = {'null': 0, 'ein': 1, 'eins': 1, 'eine': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5, 'sechs': 6, 'sieben': 7, 'acht': 8,
         'neun': 9, 'zehn': 10, 'elf': 11, 'zwölf': 12, 'dreizehn': 13, 'vierzehn': 14, 'fünfzehn': 15, 'sechzehn': 16,
         'siebzehn': 17, 'achtzehn': 18, 'neunzehn': 19, 'zwanzig': 20, 'dreissig': 30, 'vierzig': 40, 'fünfzig': 50,
         'sechzig': 60, 'siebzig': 70, 'achtzig': 80, 'neunzig': 90}


def zahlwort(w):
    """«zweihundertsechsundzwanzig» → 226; None, wenn w kein Zahlwort ist. Whisper schreibt Zahlen als Ziffern."""
    w, n = w.lower(), 0
    if 'tausend' in w:
        a, w = w.split('tausend', 1)
        t = zahlwort(a) if a else 1
        if t is None:
            return None
        n += 1000 * t
    if 'hundert' in w:
        a, w = w.split('hundert', 1)
        if a and a not in EINER:
            return None
        n += 100 * (EINER[a] if a else 1)
    if w:
        if w in EINER:
            n += EINER[w]
        elif 'und' in w and w.split('und', 1)[0] in EINER and w.split('und', 1)[1] in EINER:
            n += EINER[w.split('und', 1)[0]] + EINER[w.split('und', 1)[1]]
        else:
            return None
    return n


def passt(wort, gehoert):
    g = re.sub(r'[^\wäöü]', '', gehoert.lower())
    w_ = wort.lower()
    if not g:
        return False
    zw = zahlwort(w_)
    m = re.match(r'\d+', g)
    if zw is not None and m and int(m.group(0)) == zw:
        return True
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


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.5, k=None):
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


JETZT_DU = sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der Simulation unter dem Clip und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der Simulation unter dem Clip|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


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
         'schlagworte': schlag, 'themenbereich': 'Stereometrie · Pyramiden, Kegel und Stümpfe',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-2b'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-27',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Pyramiden, Kegel und Stümpfe sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms pyramiden-kegel-stuempfe; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')





sys.path.insert(0, HIER)
from raum import Sicht, prisma, spitz, vieleck, sichtbar, kanten, aussen   # noqa: E402

W = dict(geo(0, 0, 10), raster=False)


# ---------------------------------------------------------------- Raumbilder
def mitte_auf(sicht, punkte, ziel=(5, 5)):
    """Verschiebt die Sicht so, dass die Mitte des Bildrahmens der Raumpunkte auf `ziel` liegt."""
    sicht.ox = sicht.oy = 0.0
    q = [sicht.p(P) for P in punkte]
    sicht.ox = ziel[0] - (min(x for x, _ in q) + max(x for x, _ in q)) / 2
    sicht.oy = ziel[1] - (min(y for _, y in q) + max(y for _, y in q)) / 2
    return sicht


def V_(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def mittel(pkte):
    return (sum(q[0] for q in pkte) / len(pkte), sum(q[1] for q in pkte) / len(pkte))


def zeit(fgs, ein=None, aus=None):
    return [mit(x, ein=ein, aus=aus) for x in fgs]


def quad(a):
    return [(-a / 2, -a / 2), (a / 2, -a / 2), (a / 2, a / 2), (-a / 2, a / 2)]


def kbild(E, F, si, glatt=False, fg=0.20, fm=0.14, mantel=2, kante=5, rand=1, ein=None, aus=None, dick=4, flaechen=True):
    """Figuren eines konvexen Körpers aus raum.prisma oder raum.spitz (F[0] Boden, F[1] Deckfläche — bei einer Spitze
    leer —, F[2:] Seitenflächen): sichtbare Seitenflächen in der Farbe `mantel` getönt, Boden und Deckfläche blau,
    verdeckte Kanten gestrichelt und dünn, sichtbare voll (Grundkanten in `rand`, Seitenkanten in `kante`).
    glatt (Kegel, Kegelstumpf, Zylinder): der sichtbare Mantel als eine Fläche."""
    vis = sichtbar(E, F, si)
    n_ = len(F) - 2
    spitze = len(F[1]) == 0
    p = lambda i: si.p(E[i])
    ob = lambda i: n_ if spitze else n_ + i % n_
    figs = []
    if glatt:
        sichtb = [i for i in range(n_) if vis[2 + i]]
        if len(sichtb) == n_:
            start = 0
        else:
            start = next(i for i in sichtb if (i - 1) % n_ not in sichtb)
        lauf = [(start + j) % n_ for j in range(len(sichtb))]
        unten = [p(i) for i in lauf] + [p((lauf[-1] + 1) % n_)]
        oben = [p(n_)] if spitze else [p(ob(i)) for i in lauf] + [p(ob(lauf[-1] + 1))]
        verd = [i for i in range(n_) if not vis[2 + i]]
        for j, i in enumerate(verd):          # verdeckter Teil des unteren Randes: jede zweite Kante als Strich
            if j % 2 == 0:
                figs.append(S(p(i), p((i + 1) % n_), rand, dicke=2))
        figs.append(V_(unten + oben[::-1], mantel, fm if flaechen else 0, dicke=dick))
        for fi in (0, 1):
            if F[fi] and vis[fi]:
                figs.append(V_([p(i) for i in F[fi]], 1, fg if flaechen else 0, dicke=dick))
    else:
        if flaechen:
            for fi in range(2, len(F)):
                if vis[fi]:
                    figs.append(V_([p(i) for i in F[fi]], mantel, fm, dicke=0))
            for fi in (0, 1):
                if F[fi] and vis[fi]:
                    figs.append(V_([p(i) for i in F[fi]], 1, fg, dicke=0))
        fb = lambda i, j: rand if (i < n_ and j < n_) or (not spitze and i >= n_ and j >= n_) else kante
        K = kanten(E, F, si)
        for i, j, s_, u in K:
            if not s_:
                figs.append(S(p(i), p(j), fb(i, j), True, 2))
        for i, j, s_, u in K:
            if s_:
                figs.append(S(p(i), p(j), fb(i, j), dicke=dick))
    return zeit(figs, ein, aus)


def vielflach(E, F, si, farbe=2, fu=0.14, kante=5, ein=None, aus=None, dick=4, grund=None):
    """Beliebiger konvexer Körper (Flächen nach aussen gedreht): sichtbare Flächen getönt (die Fläche `grund` blau),
    verdeckte Kanten gestrichelt."""
    F = aussen(E, F)
    vis = sichtbar(E, F, si)
    p = lambda i: si.p(E[i])
    figs = []
    for fi, fl in enumerate(F):
        if vis[fi] and fu:
            figs.append(V_([p(i) for i in fl], 1 if fi == grund else farbe, 0.24 if fi == grund else fu, dicke=0))
    K = kanten(E, F, si)
    for i, j, s_, u in K:
        if not s_:
            figs.append(S(p(i), p(j), kante, True, 2))
    for i, j, s_, u in K:
        if s_:
            figs.append(S(p(i), p(j), kante, dicke=dick))
    return zeit(figs, ein, aus)


def hs(x, y, farbe=2, g=30, danach='', anker='start', **kw):
    """«h_s» als Bildbeschriftung (Bildtexte kennen kein Tiefstellen): h, daneben klein und tiefer das s; danach
    aufrecht der Rest (« = 5 cm»)."""
    b = 0.0066 * g                                  # Breite eines Zeichens in Fenstereinheiten
    x0 = x if anker == 'start' else x - 1.7 * b - (len(danach) * 0.9 * b if danach else 0)
    figs = [T(x0, y, 'h', farbe, 'start', g, True, **kw), T(x0 + 0.95 * b, y - 0.55 * b, 's', farbe, 'start', round(g * 0.68), True, **kw)]
    if danach:
        figs.append(T(x0 + 1.9 * b, y, danach, farbe, 'start', g, False, **kw))
    return figs


def heraus(P3, Q3, wort, dauer, farbe=2, fu=0.26):
    """Ein Dreieck wandert ab `wort` in `dauer` Sekunden aus dem Körper (Bildpunkte P3) in seine wahre Gestalt Q3."""
    return dict(V_(P3, farbe, fu, dicke=4), ein=wort,
                bewegung=[[wort, {}], ['%s+%.2f' % (wort, dauer), {'punkte': [r3(q) for q in Q3]}]])


def umriss(apex, rand, n_=180):
    """Umriss der Fläche, die die Strecken vom Bildpunkt `apex` zu den Punkten der Kurve `rand` überstreichen (ein
    Kegelmantel im Bild): Die Fläche ist von apex aus sternförmig, also genügt je Richtung die weiteste Stelle.
    Liefert n_ Punkte (gleich viele in jedem Bild einer Bewegung)."""
    ax, ay = apex
    aus = []
    for k in range(n_):
        w = 2 * math.pi * k / n_
        ux, uy = math.cos(w), math.sin(w)
        best = 0.0
        for (x1, y1), (x2, y2) in zip(rand, rand[1:]):
            dx, dy = x2 - x1, y2 - y1
            det = ux * (-dy) - uy * (-dx)
            if abs(det) < 1e-12:
                continue
            s_ = ((x1 - ax) * (-dy) - (y1 - ay) * (-dx)) / det
            q = (ux * (y1 - ay) - uy * (x1 - ax)) / det
            if s_ > best and -1e-9 <= q <= 1 + 1e-9:
                best = s_
        aus.append((ax + best * ux, ay + best * uy))
    return aus


def rollstand(r, h, t, el0, k0, k1, ziel, N=48):
    """Der Kegelmantel zum Abrollstand t = 0 … 1: Er liegt auf einem Kegel mit derselben Mantellinie m und dem
    Grundradius ρ = r + (m − r) · t und überdeckt davon den Anteil r/ρ; bei t = 1 ist er der flache Sektor. Der Blick
    dreht von der Höhe el0 nach senkrecht von oben, der Massstab von k0 nach k1. Liefert (Umriss des Mantels,
    Grundkreis, Bildpunkt der Spitze, Sicht, Winkel φ des halben Sektors im Bogenmass)."""
    m = math.hypot(r, h)
    rho = r + (m - r) * t
    ht = math.sqrt(max(0.0, m * m - rho * rho))
    phi = math.pi * r / rho
    bogen = [(rho * math.cos(math.pi / 2 - phi + 2 * phi * j / (2 * N)), rho * math.sin(math.pi / 2 - phi + 2 * phi * j / (2 * N)), 0.0)
             for j in range(2 * N + 1)]
    cy = rho + r * (2 * t - 1)
    kreis = [(r * math.cos(2 * math.pi * j / N), cy + r * math.sin(2 * math.pi * j / N), 0.0) for j in range(N)]
    si = Sicht(0, el0 + (90 - el0) * t, k=k0 + (k1 - k0) * t)
    mitte_auf(si, bogen + kreis + [(0, 0, ht)], ziel)
    return umriss(si.p((0, 0, ht)), [si.p(P) for P in bogen]), [si.p(P) for P in kreis], si.p((0, 0, ht)), si, phi


def abrollen(r, h, wort, dauer, el0=22, k0=0.9, k1=0.6, ziel=(5, 5), schritt=0.08):
    """Der Mantel des Kegels rollt ab `wort` in `dauer` Sekunden zum Kreissektor ab; der Grundkreis rutscht nach oben
    weg. Liefert die zwei bewegten Figuren und den Endstand (rollstand bei t = 1)."""
    n_ = max(1, int(round(dauer / schritt)))
    st = [rollstand(r, h, weich(i / n_), el0, k0, k1, ziel) for i in range(n_ + 1)]
    zt = lambda i: '%s+%.2f' % (wort, i * dauer / n_)
    kreis = dict(V_(st[0][1], 1, 0.20, dicke=4), bewegung=[[zt(i), {'punkte': [r3(q) for q in st[i][1]]}] for i in range(n_ + 1)])
    mantel = dict(V_(st[0][0], 2, 0.16, dicke=4), bewegung=[[zt(i), {'punkte': [r3(q) for q in st[i][0]]}] for i in range(n_ + 1)])
    return [kreis, mantel], st[-1]


def kegel(r, h, q=0.0, z0=0.0, N=48):
    return spitz(vieleck(N, r=r), h, q, z0)


# ================================================================ Kapitel 1: die gerade Pyramide
def clip_pyramide():
    a, h = 6, 4
    E, F = spitz(quad(a), h)
    M0, Sp, Km, Ek = (0, 0, 0), (0, 0, h), (a / 2, 0, 0), (-a / 2, -a / 2, 0)
    # Szene 1: die Pyramide entsteht
    si = mitte_auf(Sicht(25, 20, k=0.95), E, (5, 5.2))
    P = [si.p(q) for q in E]
    pM, pS = si.p(M0), si.p(Sp)
    s1 = sz('Eine Pyramide entsteht',
            'Ein Quadrat mit sechs Zentimeter Seitenlänge liegt auf dem Tisch: die Grundfläche. Senkrecht über seinem '
            'Mittelpunkt, vier Zentimeter hoch, liegt die Spitze. Verbindest du die Spitze mit den vier Ecken, so '
            'entsteht eine gerade Pyramide. Ihre Seitenflächen sind vier gleiche Dreiecke; zusammen bilden sie den '
            'Mantel.',
            n('gerade Pyramide', 270, 'blau', 56, ein='@Pyramide'),
            f(r'\fa{\text{Grundfläche: Quadrat, } a = 6\ \text{cm}}', 390, 44, '@Grundfläche'),
            f(r'\fc{\text{Höhe } h = 4\ \text{cm}}', 480, 48, '@hoch'),
            f(r'\fb{\text{Mantel } M}', 570, 48, '@Mantel'),
            n('Seitenflächen: vier Dreiecke', 670, 'orange', 40, ein='@Dreiecke'),
            graf(W, [mit(V_(P[0:4], 1, 0.20, dicke=4), aus='@Verbindest'),
                     T(mittel(P[0:2])[0] - 0.2, mittel(P[0:2])[1] - 0.55, 'a = 6 cm', 1, 'middle', 28, False),
                     mit(PKT(pM, 1, 0.09), ein='@Mittelpunkt')]
                 + kbild(E, F, si, flaechen=False, ein='@Verbindest')
                 + [mit(V_([P[i] for i in F[fi]], 2, 0.14, dicke=0), ein='@Ihre') for fi in range(2, 6) if sichtbar(E, F, si)[fi]]
                 + [dict(mit(S(pM, pM, 3, True, 5), ein='@vier'), bewegung=[['@vier', {}], ['@vier+1.40', {'bis': r3(pS)}]]),
                    mit(PKT(pS, 5, 0.09), ein='@Spitze'),
                    mit(T(pM[0] - 0.2, (pM[1] + pS[1]) / 2, 'h', 3, 'end', 34), ein='@hoch')]))
    # Szene 2: Seitenhöhe — das Stützdreieck wird herausgehoben
    si2 = mitte_auf(Sicht(25, 20, k=0.72), E, (5.2, 7.2))
    qM, qS, qK, qE = si2.p(M0), si2.p(Sp), si2.p(Km), si2.p(Ek)
    u = 0.85
    D0 = (3.4, 0.8)
    D = [D0, (D0[0] + 3 * u, D0[1]), (D0[0], D0[1] + 4 * u)]           # rechter Winkel, Kantenmitte, Spitze
    s2 = sz('Die Seitenhöhe',
            'Wie hoch ist ein Seitendreieck? Seine Höhe heisst Seitenhöhe. Sie läuft von der Spitze zur Mitte einer '
            'Grundkante. Zusammen mit der Höhe der Pyramide und der halben Grundkante bildet sie ein rechtwinkliges '
            'Dreieck, denn die Höhe steht senkrecht auf der Grundfläche. Heb das Dreieck heraus: Seine Katheten messen '
            'vier und drei Zentimeter. Nach Pythagoras ist die Seitenhöhe fünf Zentimeter lang.',
            n('Seitenhöhe: von der Spitze|zur Mitte einer Grundkante', 270, 'orange', 44, ein='@Seine+0.8'),
            n('rechter Winkel beim Fusspunkt:|h steht senkrecht auf der Grundfläche', 420, 'blau', 38, ein='@rechtwinkliges'),
            f(r'\fb{h_s} = \sqrt{\fc{h}^2 + \left(\tfrac{\fa{a}}{2}\right)^2}', 560, 50, '@Seine#2'),
            kette(r'\fb{h_s} = \sqrt{4^2 + 3^2}\ \text{cm}', r' = 5\ \text{cm}', 680, 46, '@Pythagoras', '@fünf'),
            graf(W, kbild(E, F, si2) + [
                S(qM, qS, 3, True, 5),
                mit(S(qK, qS, 2, dicke=6), ein='@Seine+0.8'),
                mit(S(qM, qK, 1, dicke=5), ein='@bildet-0.7'),
                mit(V_([qM, qK, qS], 2, 0.30, dicke=0), ein='@rechtwinkliges'),
                heraus([qM, qK, qS], D, '@Dreieck#2', 1.6),
                mit(S(D[0], D[2], 3, dicke=6), ein='@Dreieck#2+1.6'), mit(S(D[0], D[1], 1, dicke=6), ein='@Dreieck#2+1.6'),
                mit(S(D[1], D[2], 2, dicke=6), ein='@Dreieck#2+1.6'),
                mit(RW(D[0], 0, 90), ein='@Dreieck#2+1.6'),
                mit(T(D[0][0] - 0.2, (D[0][1] + D[2][1]) / 2, 'h = 4 cm', 3, 'end', 28, False), ein='@Dreieck#2+1.6'),
                mit(T((D[0][0] + D[1][0]) / 2, D[0][1] - 0.5, 'a/2 = 3 cm', 1, 'middle', 28, False), ein='@Dreieck#2+1.6'),
            ] + zeit(hs((D[1][0] + D[2][0]) / 2 + 0.25, (D[1][1] + D[2][1]) / 2 + 0.1, 2, 30, ' = 5 cm'), ein='@fünf')))
    # Szene 3: Seitenkante — das zweite Stützdreieck
    hd = a * math.sqrt(2) / 2
    # rechter Winkel rechts, Ecke links — wie im Körper (Fusspunkt rechts der Ecke): Das Dreieck verschiebt sich, ohne umzuklappen
    D2 = [(D0[0] + hd * u, D0[1]), D0, (D0[0] + hd * u, D0[1] + 4 * u)]
    s3 = sz('Die Seitenkante',
            'Die Seitenkante s läuft von der Spitze zu einer Ecke. Auch sie gehört zu einem rechtwinkligen Dreieck, '
            'zusammen mit der Höhe und der halben Diagonale der Grundfläche. Die halbe Diagonale misst drei mal Wurzel '
            'zwei Zentimeter, ihr Quadrat ist achtzehn. Damit ist s gleich Wurzel aus sechzehn plus achtzehn, also '
            'Wurzel vierunddreissig, rund fünf Komma acht drei Zentimeter. Merke: Die Höhe ist die kürzeste der drei '
            'Strecken, die Seitenkante die längste.',
            n('Seitenkante s: von der Spitze|zu einer Ecke', 270, 'blau', 44, ein='@Seitenkante'),
            kette(r'\tfrac{d}{2} = 3\sqrt{2}\ \text{cm}', r', \quad \left(\tfrac{d}{2}\right)^2 = 18\ \text{cm}^2', 420, 42, '@Diagonale#2', '@Quadrat'),
            kette(r's = \sqrt{16 + 18}\ \text{cm} = \sqrt{34}\ \text{cm}', r' \approx 5.83\ \text{cm}', 540, 42, '@Damit', '@rund'),
            f(r'\fc{h} \lt \fb{h_s} \lt s', 670, 60, '@Merke'),
            graf(W, kbild(E, F, si2) + [
                S(qM, qS, 3, True, 5),
                mit(S(qE, qS, 5, dicke=7), ein='@Seitenkante'),
                mit(S(qM, qE, 5, True, 3), ein='@halben'),
                mit(V_([qM, qE, qS], 5, 0.22, dicke=0), ein='@rechtwinkligen'),
                heraus([qM, qE, qS], D2, '@Diagonale#2', 1.6, 5, 0.18),
                mit(S(D2[0], D2[2], 3, dicke=6), ein='@Diagonale#2+1.6'), mit(S(D2[1], D2[2], 5, dicke=6), ein='@Diagonale#2+1.6'),
                mit(RW(D2[0], 90, 180), ein='@Diagonale#2+1.6'),
                mit(T(D2[0][0] + 0.2, (D2[0][1] + D2[2][1]) / 2, 'h = 4 cm', 3, 'start', 28, False), ein='@Diagonale#2+1.6'),
                mit(T((D2[0][0] + D2[1][0]) / 2, D2[0][1] - 0.5, 'd/2 = 3√2 cm', 5, 'middle', 28, False), ein='@Diagonale#2+1.6'),
                mit(T((D2[1][0] + D2[2][0]) / 2 - 0.25, (D2[1][1] + D2[2][1]) / 2 + 0.1, 's ≈ 5.83 cm', 5, 'end', 28, False), ein='@rund'),
            ]))
    # Szene 4: Mantel und Oberfläche
    vis = sichtbar(E, F, si)
    pK = si.p(Km)
    s4 = sz('Mantel und Oberfläche',
            'Jetzt der Mantel. Jedes der vier Dreiecke hat die Grundseite sechs und die Höhe fünf Zentimeter, also den '
            'Flächeninhalt fünfzehn Quadratzentimeter. Der Mantel misst viermal fünfzehn gleich sechzig '
            'Quadratzentimeter. Für die Oberfläche kommt die Grundfläche dazu: sechsunddreissig plus sechzig gleich '
            'sechsundneunzig Quadratzentimeter. Achtung: Im Mantel steht die Seitenhöhe, nicht die Höhe der Pyramide.',
            f(r'\fb{M} = 4 \cdot \tfrac{1}{2} \cdot \fa{a} \cdot \fb{h_s} = 2 \cdot \fa{a} \cdot \fb{h_s}', 280, 46, '@Jedes'),
            kette(r'\fb{M} = 4 \cdot 15\ \text{cm}^2', r' = 60\ \text{cm}^2', 400, 46, '@misst', '@sechzig'),
            f(r'O = \fa{a^2} + \fb{M}', 520, 50, '@Oberfläche'),
            kette(r'O = \fa{36} + \fb{60}', r' = 96\ \text{cm}^2', 610, 46, '@sechsunddreissig', '@sechsundneunzig'),
            n('im Mantel: Seitenhöhe, nicht Höhe', 720, 'rot', 40, ein='@Achtung'),
            graf(W, kbild(E, F, si) + [
                mit(V_([P[1], P[2], P[4]], 2, 0.30, dicke=0), ein='@Jedes'),
                mit(S(pK, pS, 2, dicke=6), ein='@Jedes'),
                T(mittel(P[0:2])[0] - 0.2, mittel(P[0:2])[1] - 0.55, 'a = 6 cm', 1, 'middle', 28, False),
            ] + zeit(hs(pK[0] + 0.25, pK[1] - 0.5, 2, 30, ' = 5 cm'), ein='@Jedes')))
    clip('pyramide', 1, 'Die Pyramide: Höhe, Seitenhöhe, Seitenkante',
         'Aus einem Quadrat und einer Spitze entsteht die gerade Pyramide. Zwei Stützdreiecke werden herausgehoben: '
         'Höhe, halbe Grundkante und Seitenhöhe; Höhe, halbe Diagonale und Seitenkante. Daraus Mantel und Oberfläche.',
         ['Pyramide', 'Seitenhöhe', 'Seitenkante', 'Stützdreieck', 'Mantel', 'Oberfläche'], [s1, s2, s3, s4, JETZT_DU])


def hlinie(si, h, **kw):
    """«h» an der Mitte der gestrichelten Höhe — die Masszahl steht ausserhalb des Körpers."""
    return T(si.p((0, 0, h / 2))[0] - 0.18, si.p((0, 0, h / 2))[1], 'h', 3, 'end', 30, **kw)


def pyr_gegeben(a, h, si, E, F, ta, th, flaechen=True, flach=False):
    """Pyramide im Fragebild: Körper, Höhe gestrichelt, die zwei gegebenen Masse. flach: Die Höhe ist zu kurz für ein
    eigenes «h», ihre Masszahl steht rechts daneben (links der Spitze läge sie auf einer Kante)."""
    P = [si.p(q) for q in E]
    pM, pS = si.p((0, 0, 0)), si.p((0, 0, h))
    return kbild(E, F, si, flaechen=flaechen) + [
        S(pM, pS, 3, True, 5), PKT(pM, 1, 0.08),
        T(mittel(P[0:2])[0] - 0.2, mittel(P[0:2])[1] - 0.55, ta, 1, 'middle', 28, False),
        T(pS[0] + 0.4, pS[1] - 0.6, th, 3, 'start', 28, False) if flach else T(pS[0] - 0.3, pS[1] + 0.05, th, 3, 'end', 28, False)
    ] + ([] if flach else [hlinie(si, h)])


def clip_kontrolle_pyramide():
    # Frage 1: a = 10, h = 12 → h_s = 13
    E, F = spitz(quad(10), 12)
    si = mitte_auf(Sicht(25, 18, k=0.56), E, (5, 4.8))
    qM, qS, qK = si.p((0, 0, 0)), si.p((0, 0, 12)), si.p((5, 0, 0))
    f1 = sz('Frage 1',
            'Die Seitenhöhe ist die Hypotenuse im Stützdreieck mit der Höhe zwölf und der halben Grundkante fünf '
            'Zentimeter. Wurzel aus hundertvierundvierzig plus fünfundzwanzig gibt dreizehn Zentimeter.',
            kette(r'\fb{h_s} = \sqrt{12^2 + 5^2}\ \text{cm}', r' = 13\ \text{cm}', 420, 48, 1.0, '@dreizehn'),
            graf(W, pyr_gegeben(10, 12, si, E, F, 'a = 10 cm', 'h = 12 cm') + [
                mit(V_([qM, qK, qS], 2, 0.30, dicke=0), ein=1.0), mit(S(qK, qS, 2, dicke=6), ein=1.0), mit(S(qM, qK, 1, dicke=5), ein=1.0)]))
    # Frage 2: a = 8, h = 2 → s = 6
    E2, F2 = spitz(quad(8), 2)
    s2_ = mitte_auf(Sicht(25, 36, k=0.8), E2, (5, 5))
    rM, rS, rE = s2_.p((0, 0, 0)), s2_.p((0, 0, 2)), s2_.p((-4, -4, 0))
    f2 = sz('Frage 2',
            'Zur Ecke führt die halbe Diagonale: vier mal Wurzel zwei, ihr Quadrat ist zweiunddreissig. Dazu das '
            'Quadrat der Höhe, vier. Die Seitenkante ist Wurzel aus sechsunddreissig, also sechs Zentimeter.',
            kette(r'\left(\tfrac{d}{2}\right)^2 = \left(4\sqrt{2}\right)^2', r' = 32', 380, 46, 1.0, '@zweiunddreissig'),
            kette(r's = \sqrt{2^2 + 32}\ \text{cm}', r' = 6\ \text{cm}', 500, 48, '@Dazu', '@sechs'),
            graf(W, pyr_gegeben(8, 2, s2_, E2, F2, 'a = 8 cm', 'h = 2 cm', flach=True) + [
                mit(V_([rM, rE, rS], 5, 0.22, dicke=0), ein=1.0), mit(S(rE, rS, 5, dicke=7), ein=1.0), mit(S(rM, rE, 5, True, 3), ein=1.0)]))
    # Frage 3: a = 16, h = 6 → M = 320
    E3, F3 = spitz(quad(16), 6)
    s3_ = mitte_auf(Sicht(25, 24, k=0.42), E3, (5, 5))
    tM, tS, tK = s3_.p((0, 0, 0)), s3_.p((0, 0, 6)), s3_.p((8, 0, 0))
    f3 = sz('Frage 3',
            'Zuerst die Seitenhöhe: Wurzel aus sechs Quadrat plus acht Quadrat gleich zehn Zentimeter. Der Mantel ist '
            'zwei mal Grundkante mal Seitenhöhe: zwei mal sechzehn mal zehn gleich dreihundertzwanzig '
            'Quadratzentimeter.',
            kette(r'\fb{h_s} = \sqrt{6^2 + 8^2}\ \text{cm}', r' = 10\ \text{cm}', 380, 46, 1.0, '@zehn'),
            kette(r'\fb{M} = 2 \cdot 16 \cdot 10\ \text{cm}^2', r' = 320\ \text{cm}^2', 500, 46, '@Mantel', '@dreihundertzwanzig'),
            graf(W, pyr_gegeben(16, 6, s3_, E3, F3, 'a = 16 cm', 'h = 6 cm') + [
                mit(S(tK, tS, 2, dicke=6), ein=1.0), mit(S(tM, tK, 1, dicke=5), ein=1.0)]))
    # Frage 4 und 5: ohne Bild im Fragebild
    E4, F4 = spitz(quad(6), 5)
    s4_ = mitte_auf(Sicht(25, 20, k=0.8), E4, (5, 5))
    uM, uS, uK, uE = s4_.p((0, 0, 0)), s4_.p((0, 0, 5)), s4_.p((3, 0, 0)), s4_.p((-3, -3, 0))
    f4 = sz('Frage 4',
            'Die Höhe steht senkrecht auf der Grundfläche. Darum steht sie senkrecht auf jeder Strecke, die in der '
            'Grundfläche durch ihren Fusspunkt geht. So entsteht der rechte Winkel, in beiden Stützdreiecken.',
            n('h steht senkrecht auf der Grundfläche', 400, 'blau', 44, ein=1.0),
            n('also senkrecht auf jeder Strecke|durch den Fusspunkt', 500, 'blau', 40, ein='@Darum'),
            graf(W, zeit(kbild(E4, F4, s4_) + [S(uM, uS, 3, True, 5), S(uM, uK, 1, dicke=5), S(uM, uE, 5, True, 3),
                                              S(uK, uS, 2, dicke=5), S(uE, uS, 5, dicke=6)], ein=1.0)))
    f5 = sz('Frage 5',
            'In beiden Stützdreiecken ist die Höhe eine Kathete. Die Hypotenuse ist länger: Seitenhöhe und Seitenkante '
            'sind beide länger als die Höhe. Und weil die halbe Diagonale länger ist als die halbe Grundkante, ist die '
            'Seitenkante die längste.',
            f(r'\fc{h} \lt \fb{h_s} \lt s', 420, 64, 1.0),
            n('halbe Diagonale > halbe Grundkante', 540, 'blau', 42, ein='@weil'),
            graf(W, zeit(kbild(E4, F4, s4_) + [S(uM, uS, 3, True, 5), S(uM, uK, 1, dicke=5), S(uM, uE, 5, True, 3),
                                              S(uK, uS, 2, dicke=5), S(uE, uS, 5, dicke=6)], ein=1.0)))
    fragen = [
        wahl('Frage 1', 'Wie lang ist die Seitenhöhe dieser Pyramide?', ['13 cm', '15.62 cm', '17 cm'], 0,
             {0: 'Ja.', 1: 'Nur die halbe Grundkante zählt.', 2: 'Addieren reicht nicht.'},
             'Wie lang ist die Seitenhöhe dieser Pyramide?',
             {1: 'Ins Stützdreieck gehört nur die halbe Grundkante.', 2: 'Addieren reicht nicht: Hier gilt der Satz des Pythagoras.'}),
        wahl('Frage 2', 'Bestimme die Länge der Seitenkante s.', ['6 cm', '4.47 cm', '11.49 cm'], 0,
             {0: 'Ja.', 1: 'Das ist die Seitenhöhe.', 2: 'Nur die halbe Diagonale zählt.'},
             'Bestimme die Länge der Seitenkante s.',
             {1: 'Das ist die Seitenhöhe.', 2: 'Ins Stützdreieck gehört nur die halbe Diagonale.'}),
        wahl('Frage 3', 'Der Mantel dieser Pyramide misst …', ['320 cm²', '192 cm²', '640 cm²'], 0,
             {0: 'Ja.', 1: 'Im Mantel steht die Seitenhöhe.', 2: 'Jede Seitenfläche ist ein Dreieck.'},
             'Wie gross ist der Mantel dieser Pyramide?',
             {1: 'Im Mantel steht die Seitenhöhe, nicht die Höhe.', 2: 'Jede Seitenfläche ist ein Dreieck: Der Faktor ein Halb fehlt.'}),
        wahl('Frage 4', 'Die Stützdreiecke sind rechtwinklig. Welche Strecke steht senkrecht auf der Grundfläche?',
             ['die Höhe', 'die Seitenhöhe', 'die Seitenkante'], 0,
             {0: 'Ja.', 1: 'Sie liegt schräg in der Seitenfläche.', 2: 'Sie läuft schräg zu einer Ecke.'},
             'Die Stützdreiecke sind rechtwinklig. Welche Strecke steht senkrecht auf der Grundfläche?',
             {1: 'Die Seitenhöhe liegt schräg in der Seitenfläche.', 2: 'Die Seitenkante läuft schräg zu einer Ecke.'}),
        wahl('Frage 5', 'Welche der drei Strecken ist in jeder geraden Pyramide die längste?',
             ['die Seitenkante', 'die Seitenhöhe', 'die Höhe'], 0,
             {0: 'Ja.', 1: 'Vergleiche die Katheten der Stützdreiecke.', 2: 'Die Höhe ist in beiden Dreiecken eine Kathete.'},
             'Welche der drei Strecken ist in jeder geraden Pyramide die längste?',
             {1: 'Vergleiche die Katheten der beiden Stützdreiecke.', 2: 'Die Höhe ist in beiden Dreiecken eine Kathete.'}),
    ]
    clip('kontrolle-pyramide', 2, 'Kontrolle: Pyramide und Stützdreiecke',
         'Fünf Fragen zur geraden Pyramide: Seitenhöhe, Seitenkante und Mantel berechnen, den rechten Winkel im '
         'Stützdreieck begründen, die drei Strecken der Länge nach ordnen.',
         ['Pyramide', 'Seitenhöhe', 'Seitenkante', 'Mantel', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 2: Volumen — ein Drittel
def treppe(a, h, n_, si, ein=None, aus=None):
    """Äussere Treppe aus n_ gleich dicken Schichten um die Pyramide (Grundkante a, Höhe h), Sicht von rechts vorn
    (0° < az < 90°). Gezeichnet ist nur, was man sieht: vordere und rechte Fläche jeder Schicht, von ihrer Deckfläche der
    Rand, den die nächste Schicht frei lässt. Darüber gestrichelt die vorderen Kanten der Pyramide."""
    figs, dz = [], h / n_
    def auf(p0, p1, x):                                       # Punkt der Geraden p0–p1 über der Bildstelle x
        return (x, p0[1] + (p1[1] - p0[1]) * (x - p0[0]) / (p1[0] - p0[0]))
    for i in range(n_):
        U = [si.p((x, y, i * dz)) for x, y in quad(a * (1 - i / n_))]
        O = [si.p((x, y, (i + 1) * dz)) for x, y in quad(a * (1 - i / n_))]
        if i < n_ - 1:
            N = [si.p((x, y, (i + 1) * dz)) for x, y in quad(a * (1 - (i + 1) / n_))]
            deck = [N[0], auf(O[0], O[3], N[0][0]), O[0], O[1], O[2], auf(O[2], O[3], N[2][0]), N[2], N[1]]
        else:
            deck = O
        figs += [V_([U[0], U[1], O[1], O[0]], 2, 0.16, dicke=0), V_([U[1], U[2], O[2], O[1]], 2, 0.26, dicke=0),
                 V_(deck, 1, 0.20, dicke=0)]
        zug = [U[0], U[1], U[2], O[2], O[1], O[0], U[0]]
        figs += [S(zug[j], zug[j + 1], 5, dicke=2) for j in range(6)] + [S(U[1], O[1], 5, dicke=2)]
        rand = deck[1:6] if i < n_ - 1 else O + O[:1]
        figs += [S(rand[j], rand[j + 1], 5, dicke=2) for j in range(len(rand) - 1) if i == n_ - 1 or j in (0, 3)]
    B, Sp = [si.p((x, y, 0)) for x, y in quad(a)], si.p((0, 0, h))
    figs += [S(B[j], Sp, 2, True, 3) for j in (0, 1, 2)]
    return zeit(figs, ein, aus)


def clip_drittel():
    a = 6
    # Würfel [0, 6]³; Spitze der drei Pyramiden in der Ecke hinten unten links
    Wf = [(0, 0, 0), (a, 0, 0), (a, a, 0), (0, a, 0), (0, 0, a), (a, 0, a), (a, a, a), (0, a, a)]
    FW = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    si = mitte_auf(Sicht(30, 22, k=0.62), Wf, (5, 5))
    A = 3                                                            # Ecke (0, a, 0)
    def pyr(grund):
        """Pyramide mit der Würfelfläche `grund` (vier Eckennummern) und der Spitze in A."""
        E = [Wf[i] for i in grund] + [Wf[A]]
        F = [[0, 1, 2, 3]] + [[i, (i + 1) % 4, 4] for i in range(4)]
        return E, F
    oben, vorn, rechts = [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5]
    p = lambda i: si.p(Wf[i])
    wuerfel = vielflach(Wf, FW, si, fu=0, kante=5, dick=2)
    figs = wuerfel + [mit(PKT(p(A), 5, 0.11), ein='@Ecke')]
    for grund, ein, aus in ((oben, '@erste', '@zweite'), (vorn, '@zweite', '@dritte#2'), (rechts, '@dritte#2', '@gleich')):
        E, F = pyr(grund)
        figs += vielflach(E, F, si, grund=0, ein=ein, aus=aus)
    # alle drei zusammen: die drei sichtbaren Würfelflächen getönt, dazu die Kanten von der Spitze zu den Ecken
    for grund in (oben, vorn, rechts):
        figs.append(mit(V_([p(i) for i in grund], 2, 0.14, dicke=4), ein='@gleich'))
    for i in (1, 4, 5, 6):
        figs.append(mit(S(p(A), p(i), 5, True, 2), ein='@gleich'))
    s1 = sz('Drei Pyramiden im Würfel',
            'Warum ein Drittel? Schau dir einen Würfel mit sechs Zentimeter Kantenlänge an. Wähle eine Ecke, hier '
            'hinten unten links. Die erste Pyramide hat die Deckfläche des Würfels als Grundfläche und ihre Spitze in '
            'dieser Ecke. Die zweite steht auf der vorderen Fläche, die dritte auf der rechten. Die drei Pyramiden '
            'sind gleich gross und füllen den Würfel genau aus. Jede hat darum einen Drittel seines Volumens: '
            'zweihundertsechzehn durch drei gleich zweiundsiebzig Kubikzentimeter.',
            n('Würfel, Kante 6 cm', 270, 'blau', 50, ein=0.6),
            n('drei deckungsgleiche Pyramiden:|jede hat ein Quadrat als Grundfläche|und die Kante als Höhe; eine Drehung|des Würfels vertauscht sie', 350, 'orange', 36, ein='@gleich'),
            f(r'V_{\text{Würfel}} = 6^3\ \text{cm}^3 = 216\ \text{cm}^3', 590, 44, '@zweihundertsechzehn'),
            kette(r'V_{\text{Pyramide}} = 216\ \text{cm}^3 : 3', r' = 72\ \text{cm}^3', 690, 44, '@zweihundertsechzehn', '@zweiundsiebzig'),
            graf(W, figs + [T(mittel([p(0), p(1)])[0], mittel([p(0), p(1)])[1] - 0.5, '6 cm', 5, 'middle', 28, False)]))
    # Szene 2: eine dieser Pyramiden, auf ihre Grundfläche gestellt; die Spitze wandert über die Mitte (Cavalieri)
    G = [(0, 0), (a, 0), (a, a), (0, a)]
    s2i = mitte_auf(Sicht(30, 22, k=0.62), Wf, (5, 5))
    B = [s2i.p((x, y, 0)) for x, y in G]
    Dk = [s2i.p((x, y, a)) for x, y in G]
    S0, S1 = s2i.p((0, a, a)), s2i.p((a / 2, a / 2, a))
    t0, t1 = '@Verschiebst', '@Verschiebst+2.60'
    bew = lambda fg, **kw: dict(fg, bewegung=[[t0, {}], [t1, kw]])
    rahmen = [S(Dk[i], Dk[(i + 1) % 4], 5, True, 2) for i in range(4)] + [S(B[i], Dk[i], 5, True, 2) for i in (0, 1, 2)]
    figs2 = rahmen + [
        V_(B, 1, 0.20, dicke=0),
        S(B[0], B[1], 1, dicke=4), S(B[1], B[2], 1, dicke=4), S(B[2], B[3], 1, True, 2), S(B[3], B[0], 1, True, 2),
        bew(V_([B[0], B[1], S0], 2, 0.14, dicke=0), punkte=[r3(B[0]), r3(B[1]), r3(S1)]),
        bew(V_([B[1], B[2], S0], 2, 0.14, dicke=0), punkte=[r3(B[1]), r3(B[2]), r3(S1)]),
        bew(S(B[3], S0, 5, True, 2), bis=r3(S1)),
        bew(S(B[0], S0, 5, dicke=4), bis=r3(S1)), bew(S(B[1], S0, 5, dicke=4), bis=r3(S1)), bew(S(B[2], S0, 5, dicke=4), bis=r3(S1)),
        bew(PKT(S0, 5, 0.1), m=r3(S1)),
        S((B[0][0] - 0.45, B[0][1]), (B[0][0] - 0.45, Dk[0][1]), 3, dicke=5),
        T(B[0][0] - 0.65, (B[0][1] + Dk[0][1]) / 2, 'h = 6 cm', 3, 'end', 28, False),
        T(mittel([B[0], B[1]])[0] - 0.5, mittel([B[0], B[1]])[1] - 0.8, 'G = 36 cm²', 1, 'middle', 28, False),
    ]
    s2 = sz('Grundfläche mal Höhe durch drei',
            'Stell eine dieser Pyramiden auf ihre Grundfläche. Sie misst sechsunddreissig Quadratzentimeter, die Höhe '
            'ist sechs Zentimeter. Grundfläche mal Höhe wäre der ganze Würfel. Die Pyramide ist ein Drittel davon. '
            'Verschiebst du die Spitze parallel zur Grundfläche, so bleibt die Schnittfläche in jeder Höhe gleich gross. '
            'Nach dem Prinzip von Cavalieri ändert das Volumen dann nicht. Also gilt die Formel auch für die gerade '
            'Pyramide.',
            f(r'\fa{G} \cdot \fc{h} = 36 \cdot 6\ \text{cm}^3 = 216\ \text{cm}^3', 290, 44, '@wäre'),
            f(r'V = \tfrac{1}{3} \cdot \fa{G} \cdot \fc{h}', 420, 64, '@Drittel'),
            n('Spitze verschieben: in jeder Höhe|gleiche Schnittfläche, also gleiches|Volumen (Prinzip von Cavalieri)', 540, 'blau', 38, ein='@Verschiebst'),
            n('gilt auch für die gerade Pyramide', 720, 'blau', 40, ein='@Also'),
            graf(W, figs2))
    # Szene 3: Schichten — doppelte Höhe, doppeltes Volumen; der Kegel
    s3a = mitte_auf(Sicht(25, 20, k=0.85), spitz(quad(a), 6)[0], (5, 4.6))
    Ek, Fk = kegel(3, 6)
    Ez, Fz = prisma(vieleck(48, r=3), 6)
    s3k = mitte_auf(Sicht(0, 20, k=0.8), Ez, (5, 5))
    zyl_ = [S(s3k.p((-3, 0, 0)), s3k.p((-3, 0, 6)), 5, True, 2), S(s3k.p((3, 0, 0)), s3k.p((3, 0, 6)), 5, True, 2),
            V_([s3k.p(q) for q in Ez[48:]], 5, 0, dicke=2, gestrichelt=True)]
    s3 = sz('Schichten',
            'Und wenn die Höhe eine andere ist? Zerschneide die Pyramide in dünne Schichten. Wird sie doppelt so hoch, '
            'so wird jede Schicht doppelt so dick, und das Volumen verdoppelt sich. Das Prisma wächst gleich: Die Formel '
            'bleibt richtig. Und der Kegel? Hat er dieselbe Grundfläche und dieselbe Höhe wie eine Pyramide, so ist die '
            'Schnittfläche in jeder Höhe bei beiden gleich stark verkleinert, also gleich gross. Nach Cavalieri fasst er '
            'gleich viel: ein Drittel des Zylinders mit gleicher Grundfläche und gleicher Höhe.',
            n('doppelte Höhe:|jede Schicht doppelt so dick', 260, 'blau', 42, ein='@doppelt'),
            f(r'V = \tfrac{1}{3} \cdot \fa{G} \cdot \fc{h}', 400, 56, '@Formel'),
            n('Kegel und Pyramide, gleiches G und h:|in jeder Höhe gleich grosse Schnittfläche,|also gleiches Volumen (Cavalieri)', 500, 'blau', 34, ein='@Schnittfläche'),
            f(r'\text{Kegel: } V = \tfrac{1}{3} \cdot \fa{\pi r^2} \cdot \fc{h}', 690, 52, '@Drittel'),
            graf(W, treppe(a, 3, 12, s3a, aus='@doppelt') + treppe(a, 6, 12, s3a, ein='@doppelt', aus='@Kegel')
                 + zeit(zyl_ + kbild(Ek, Fk, s3k, glatt=True), ein='@Kegel')))
    # Szene 4: zwei Beispiele
    Ep, Fp = spitz(quad(6), 4)
    sp = mitte_auf(Sicht(25, 20, k=0.62), Ep, (5, 7.4))
    Ec, Fc = kegel(3, 4)
    sc = mitte_auf(Sicht(0, 20, k=0.62), Ec, (5, 2.9))
    pp = [sp.p(q) for q in Ep]
    s4 = sz('Zwei Beispiele',
            'Zwei Beispiele. Die Pyramide mit der Grundkante sechs und der Höhe vier Zentimeter: ein Drittel mal '
            'sechsunddreissig mal vier gleich achtundvierzig Kubikzentimeter. Der Kegel mit Radius drei und Höhe vier '
            'Zentimeter: ein Drittel mal neun Pi mal vier, also zwölf Pi, rund siebenunddreissig Komma sieben null '
            'Kubikzentimeter. In die Formel gehört immer die Höhe, die senkrecht auf der Grundfläche steht.',
            kette(r'V = \tfrac{1}{3} \cdot \fa{36} \cdot \fc{4}\ \text{cm}^3', r' = 48\ \text{cm}^3', 300, 46, '@Pyramide', '@achtundvierzig'),
            kette(r'V = \tfrac{1}{3} \cdot \fa{9\pi} \cdot \fc{4}\ \text{cm}^3 = 12\pi\ \text{cm}^3', r' \approx 37.70\ \text{cm}^3', 470, 40, '@Kegel', '@rund'),
            n('immer die Höhe h: senkrecht|auf der Grundfläche', 620, 'rot', 42, ein='@Formel'),
            graf(W, kbild(Ep, Fp, sp) + [
                S(sp.p((0, 0, 0)), sp.p((0, 0, 4)), 3, True, 5),
                T(mittel(pp[0:2])[0] - 0.2, mittel(pp[0:2])[1] - 0.5, 'a = 6 cm', 1, 'middle', 26, False),
                T(sp.p((0, 0, 4))[0] - 0.3, sp.p((0, 0, 4))[1] + 0.05, 'h = 4 cm', 3, 'end', 26, False), hlinie(sp, 4)]
                 + zeit(kbild(Ec, Fc, sc, glatt=True) + [
                     S(sc.p((0, 0, 0)), sc.p((0, 0, 4)), 3, True, 5), S(sc.p((0, 0, 0)), sc.p((3, 0, 0)), 1, dicke=5),
                     T(sc.p((1.5, 0, 0))[0], sc.p((1.5, 0, 0))[1] - 3 * 0.62 * math.sin(rad(20)) - 0.5, 'r = 3 cm', 1, 'middle', 26, False),
                     T(sc.p((0, 0, 4))[0] - 0.3, sc.p((0, 0, 4))[1] + 0.05, 'h = 4 cm', 3, 'end', 26, False), hlinie(sc, 4)], ein='@Kegel')))
    clip('drittel', 3, 'Volumen: warum ein Drittel?',
         'Ein Würfel zerfällt in drei deckungsgleiche Pyramiden mit gemeinsamer Spitze: Jede fasst ein Drittel. Mit dem '
         'Prinzip von Cavalieri und mit Schichten folgt V = ⅓ · G · h für andere Pyramiden und für den Kegel. Zwei Beispiele.',
         ['Pyramide', 'Kegel', 'Volumen', 'ein Drittel', 'Cavalieri', 'Schichten'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_drittel():
    # Frage 1: ohne Bild
    f1 = sz('Frage 1',
            'Das Volumen ist ein Drittel mal Grundfläche mal Höhe: ein Drittel mal dreissig mal sieben gleich siebzig '
            'Kubikzentimeter. Grundfläche mal Höhe allein wäre das Prisma.',
            kette(r'V = \tfrac{1}{3} \cdot \fa{30} \cdot \fc{7}\ \text{cm}^3', r' = 70\ \text{cm}^3', 420, 50, 1.0, '@siebzig'))
    # Frage 2: Kegel im Zylinder
    Ek, Fk = kegel(3, 5)
    Ez, Fz = prisma(vieleck(48, r=3), 5)
    sk = mitte_auf(Sicht(0, 20, k=0.85), Ez, (5, 5))
    zyl_ = [S(sk.p((-3, 0, 0)), sk.p((-3, 0, 5)), 5, True, 2), S(sk.p((3, 0, 0)), sk.p((3, 0, 5)), 5, True, 2),
            V_([sk.p(q) for q in Ez[48:]], 5, 0, dicke=2, gestrichelt=True)]
    f2 = sz('Frage 2',
            'Der Kegel fasst einen Drittel des Zylinders mit gleicher Grundfläche und Höhe. Der Zylinder fasst also '
            'dreimal so viel: fünfundvierzig Kubikzentimeter.',
            f(r'V_{\text{Kegel}} = \tfrac{1}{3} \cdot V_{\text{Zylinder}}', 380, 48, 1.0),
            kette(r'V_{\text{Zylinder}} = 3 \cdot 15\ \text{cm}^3', r' = 45\ \text{cm}^3', 500, 48, '@dreimal', '@fünfundvierzig'),
            graf(W, zyl_ + kbild(Ek, Fk, sk, glatt=True)))
    # Frage 3: Höhe aus V und G
    f3 = sz('Frage 3',
            'Löse die Formel nach der Höhe auf: h gleich drei mal V durch G. Drei mal vierundsechzig ist '
            'hundertzweiundneunzig, geteilt durch vierundzwanzig gibt acht Zentimeter.',
            f(r'V = \tfrac{1}{3} \cdot \fa{G} \cdot \fc{h} \;\Longrightarrow\; \fc{h} = \dfrac{3V}{\fa{G}}', 380, 46, 1.0),
            kette(r'\fc{h} = \dfrac{3 \cdot 64}{24}\ \text{cm}', r' = 8\ \text{cm}', 540, 48, '@Drei#2', '@acht'))
    # Frage 4: Spitze verschieben
    a = 5
    G = quad(a)
    si = mitte_auf(Sicht(35, 20, k=0.7), prisma(G, 5)[0], (5, 4.6))
    B = [si.p((x, y, 0)) for x, y in G]
    S1, S0 = si.p((0, 0, 5)), si.p((2.5, 2.5, 5))
    fest = [V_(B, 1, 0.20, dicke=0), S(B[0], B[1], 1, dicke=4), S(B[1], B[2], 1, dicke=4), S(B[2], B[3], 1, True, 2), S(B[3], B[0], 1, True, 2)]
    def pyr_(Sx, **kw):
        return zeit([V_([B[0], B[1], Sx], 2, 0.14, dicke=0), V_([B[1], B[2], Sx], 2, 0.14, dicke=0), S(B[3], Sx, 5, True, 2),
                     S(B[0], Sx, 5, dicke=4), S(B[1], Sx, 5, dicke=4), S(B[2], Sx, 5, dicke=4), PKT(Sx, 5, 0.1)], **kw)
    f4 = sz('Frage 4',
            'Das Volumen bleibt gleich. Grundfläche und Höhe ändern nicht, und in jeder Höhe ist die Schnittfläche '
            'gleich gross wie vorher. Das ist das Prinzip von Cavalieri.',
            n('G und h bleiben gleich', 400, 'blau', 46, ein=1.0),
            f(r'V = \tfrac{1}{3} \cdot \fa{G} \cdot \fc{h} \text{ bleibt}', 500, 50, '@Cavalieri'),
            graf(W, fest + pyr_(S1, aus=1.0) + pyr_(S0, ein=1.0) + [
                mit(S(S1, S0, 5, True, 2), ein=1.0)]))
    # Frage 5: Radius aus V und h
    f5 = sz('Frage 5',
            'Löse zuerst nach r Quadrat auf: drei mal V durch Pi mal h. Das ist dreihundert Pi durch zwölf Pi, also '
            'fünfundzwanzig. Der Radius ist die Wurzel daraus: fünf Zentimeter. Nur die positive Lösung zählt, denn '
            'ein Radius ist eine Länge.',
            kette(r'\fa{r}^2 = \dfrac{3V}{\pi \fc{h}} = \dfrac{300\pi}{12\pi}', r' = 25', 380, 46, 1.0, '@fünfundzwanzig'),
            kette(r'\fa{r} = \sqrt{25}\ \text{cm}', r' = 5\ \text{cm}', 520, 50, '@Radius', '@fünf'),
            n('nur die positive Lösung', 630, 'blau', 42, ein='@positive'))
    fragen = [
        wahl('Frage 1', 'Eine Pyramide hat die Grundfläche 30 cm² und die Höhe 7 cm. Ihr Volumen misst …', ['70 cm³', '210 cm³', '105 cm³'], 0,
             {0: 'Ja.', 1: 'Das wäre das Prisma.', 2: 'Der Faktor ist ein Drittel.'},
             'Eine Pyramide hat die Grundfläche dreissig Quadratzentimeter und die Höhe sieben Zentimeter. Wie gross ist ihr Volumen?',
             {1: 'Das wäre das Prisma.', 2: 'Der Faktor ist ein Drittel, nicht ein Halb.'}),
        wahl('Frage 2', 'Der Kegel fasst 15 cm³. Wie viel fasst der Zylinder um ihn herum?', ['45 cm³', '30 cm³', '5 cm³'], 0,
             {0: 'Ja.', 1: 'Der Kegel fasst einen Drittel.', 2: 'Der Zylinder ist der grössere Körper.'},
             'Der Kegel fasst fünfzehn Kubikzentimeter. Wie viel fasst der Zylinder um ihn herum?',
             {1: 'Der Kegel fasst einen Drittel, nicht die Hälfte.', 2: 'Der Zylinder ist der grössere Körper.'}),
        wahl('Frage 3', 'Volumen 64 cm³, Grundfläche 24 cm²: Wie hoch ist die Pyramide?', ['8 cm', '2.67 cm', '0.89 cm'], 0,
             {0: 'Ja.', 1: 'So hoch wäre ein Prisma.', 2: 'Die 3 steht auf der falschen Seite.'},
             'Eine Pyramide hat das Volumen vierundsechzig Kubikzentimeter und die Grundfläche vierundzwanzig Quadratzentimeter. Wie hoch ist sie?',
             {1: 'So hoch wäre ein Prisma.', 2: 'Die Drei steht auf der falschen Seite.'}),
        wahl('Frage 4', 'Die Spitze wird parallel zur Grundfläche verschoben. Das Volumen …', ['bleibt gleich', 'wird kleiner', 'wird grösser'], 0,
             {0: 'Ja.', 1: 'Was ändert an G und h?', 2: 'Was ändert an G und h?'},
             'Die Spitze der Pyramide wird parallel zur Grundfläche verschoben. Was geschieht mit dem Volumen?',
             {1: 'Überleg: Was ändert an Grundfläche und Höhe?', 2: 'Überleg: Was ändert an Grundfläche und Höhe?'}),
        wahl('Frage 5', 'Ein Kegel hat das Volumen 100π cm³ und die Höhe 12 cm. Sein Radius misst …', ['5 cm', '25 cm', '2.89 cm'], 0,
             {0: 'Ja.', 1: 'Ein Schritt fehlt noch.', 2: 'Der Faktor ein Drittel fehlt.'},
             'Ein Kegel hat das Volumen hundert Pi Kubikzentimeter und die Höhe zwölf Zentimeter. Wie gross ist sein Radius?',
             {1: 'Ein Schritt fehlt noch.', 2: 'Der Faktor ein Drittel fehlt.'}),
    ]
    clip('kontrolle-drittel', 4, 'Kontrolle: Volumen von Pyramide und Kegel',
         'Fünf Fragen zum Volumen: Pyramide berechnen, Kegel und Zylinder vergleichen, die Formel nach der Höhe und '
         'nach dem Radius auflösen, die Spitze verschieben.',
         ['Pyramide', 'Kegel', 'Volumen', 'Formel umstellen', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 3: der Kreiskegel
def kegelmasse(si, r, h, tr=None, th=None, tm=None, z0=0.0, g=28, mlinie=True, **kw):
    """Radius (blau), Höhe (grün, gestrichelt) und Mantellinie (orange) eines Kegels, je mit Beschriftung."""
    pM, pR, pS = si.p((0, 0, z0)), si.p((r, 0, z0)), si.p((0, 0, z0 + h))
    figs = [S(pM, pS, 3, True, 5), S(pM, pR, 1, dicke=5), PKT(pM, 1, 0.08)]
    if mlinie:
        figs.append(S(pR, pS, 2, dicke=6))
    unten = r * si.k * math.sin(rad(si.el))                          # halbe Höhe der Grundellipse im Bild
    if tr:
        kurz = len(tr) < 3
        figs.append(T((pM[0] + pR[0]) / 2, pM[1] + 0.16 if kurz else pM[1] - unten - 0.5, tr, 1, 'middle', g, kurz))
    if th:
        kurz = len(th) < 3
        figs.append(T(pM[0] - 0.18 if kurz else pM[0] - r * si.k / 2 - 0.3, (pM[1] + pS[1]) / 2, th, 3, 'end', g, kurz))
    if tm:
        figs.append(T((pR[0] + pS[0]) / 2 + 0.25, (pR[1] + pS[1]) / 2 + 0.1, tm, 2, 'start', g, False))
    return zeit(figs, **kw)


def clip_kegel():
    r, h, m = 3, 4, 5
    E, F = kegel(r, h)
    # Szene 1: der Kegel entsteht, das Stützdreieck wird herausgenommen
    si = mitte_auf(Sicht(0, 20, k=0.8), E, (5.2, 7.1))
    pM, pR, pS = si.p((0, 0, 0)), si.p((r, 0, 0)), si.p((0, 0, h))
    u = 0.85
    D0 = (3.9, 0.8)
    D = [D0, (D0[0] + r * u, D0[1]), (D0[0], D0[1] + h * u)]
    kreis = [si.p(q) for q in E[:48]]
    s1 = sz('Ein Kegel entsteht',
            'Ein Kreis mit drei Zentimeter Radius ist die Grundfläche. Senkrecht über dem Mittelpunkt, vier Zentimeter '
            'hoch, liegt die Spitze. Jede Strecke von der Spitze zum Kreis heisst Mantellinie, kurz m. Radius, Höhe und '
            'Mantellinie bilden ein rechtwinkliges Dreieck. Nimm es heraus: Nach Pythagoras ist m gleich Wurzel aus '
            'neun plus sechzehn, also fünf Zentimeter.',
            n('gerader Kreiskegel', 270, 'blau', 54, ein=0.6),
            f(r'\fa{r = 3\ \text{cm}} \qquad \fc{h = 4\ \text{cm}}', 380, 46, '@hoch'),
            n('Mantellinie m: von der Spitze|zum Kreis', 480, 'orange', 42, ein='@Mantellinie'),
            f(r'\fb{m} = \sqrt{\fa{r}^2 + \fc{h}^2}', 620, 50, '@Nach'),
            kette(r'\fb{m} = \sqrt{9 + 16}\ \text{cm}', r' = 5\ \text{cm}', 720, 44, '@Wurzel', '@also'),
            graf(W, [mit(V_(kreis, 1, 0.20, dicke=4), aus='@Jede'),
                     S(pM, pR, 1, dicke=5), PKT(pM, 1, 0.08),
                     T((pM[0] + pR[0]) / 2, pM[1] - 0.45, 'r', 1, 'middle', 32),
                     dict(mit(S(pM, pM, 3, True, 5), ein='@vier'), bewegung=[['@vier', {}], ['@vier+1.40', {'bis': r3(pS)}]]),
                     mit(T(pM[0] - 0.18, (pM[1] + pS[1]) / 2, 'h', 3, 'end', 32), ein='@hoch'),
                     mit(PKT(pS, 5, 0.09), ein='@Spitze')]
                 + kbild(E, F, si, glatt=True, ein='@Jede')
                 + [mit(S(pM, pS, 3, True, 5), ein='@Jede'), mit(S(pM, pR, 1, dicke=5), ein='@Jede'),
                    mit(S(pR, pS, 2, dicke=6), ein='@Mantellinie'),
                    mit(T((pR[0] + pS[0]) / 2 + 0.25, (pR[1] + pS[1]) / 2 + 0.1, 'm', 2, 'start', 32), ein='@Mantellinie'),
                    mit(V_([pM, pR, pS], 2, 0.30, dicke=0), ein='@rechtwinkliges'),
                    heraus([pM, pR, pS], D, '@Nimm', 1.6),
                    mit(S(D[0], D[2], 3, dicke=6), ein='@Nimm+1.6'), mit(S(D[0], D[1], 1, dicke=6), ein='@Nimm+1.6'),
                    mit(S(D[1], D[2], 2, dicke=6), ein='@Nimm+1.6'), mit(RW(D[0], 0, 90), ein='@Nimm+1.6'),
                    mit(T(D[0][0] - 0.2, (D[0][1] + D[2][1]) / 2, 'h = 4 cm', 3, 'end', 28, False), ein='@Nimm+1.6'),
                    mit(T((D[0][0] + D[1][0]) / 2, D[0][1] - 0.5, 'r = 3 cm', 1, 'middle', 28, False), ein='@Nimm+1.6'),
                    mit(T((D[1][0] + D[2][0]) / 2 + 0.25, (D[1][1] + D[2][1]) / 2 + 0.1, 'm = 5 cm', 2, 'start', 28, False), ein='@also')]))
    # Szene 2: der Mantel rollt ab
    k0, k1 = 0.8, 0.62
    roll, ende = abrollen(r, h, '@rollst', 3.6, 20, k0, k1, (5, 4.9))
    for x in roll:
        x['ein'] = '@rollst'
    _, _, _, si0, _ = rollstand(r, h, 0.0, 20, k0, k1, (5, 4.9))
    um, kr, ap, si1, phi = ende
    wr, wl = 90 - math.degrees(phi), 90 + math.degrees(phi)                 # Richtungen der beiden geraden Ränder
    Er, El = pol(ap, m * k1, wr), pol(ap, m * k1, wl)
    km = si1.p((0, m + r, 0))
    s2 = sz('Der Mantel rollt ab',
            'Schneidest du den Mantel entlang einer Mantellinie auf und rollst ihn ab, so entsteht ein Kreissektor. '
            'Sein Radius ist die Mantellinie, fünf Zentimeter. Sein Bogen ist so lang wie der Umfang des Grundkreises, '
            'also sechs Pi Zentimeter. Der ganze Kreis mit Radius fünf hätte den Umfang zehn Pi. Der Sektor ist darum '
            'sechs Zehntel des Kreises, und sein Winkel misst sechs Zehntel von dreihundertsechzig Grad: '
            'zweihundertsechzehn Grad.',
            n('Mantel: ein Kreissektor', 270, 'orange', 46, ein='@Kreissektor'),
            f(r'\text{Radius: } \fb{m} = 5\ \text{cm}', 370, 44, '@Radius'),
            f(r'\text{Bogen: } 2\pi \fa{r} = 6\pi\ \text{cm}', 460, 44, '@Bogen'),
            f(r'\dfrac{6\pi}{10\pi} = \dfrac{\fa{r}}{\fb{m}} = \dfrac{3}{5}', 580, 44, '@darum'),
            kette(r'\alpha = \tfrac{3}{5} \cdot 360^\circ', r' = 216^\circ', 710, 46, '@Winkel', '@zweihundertsechzehn'),
            graf(W, kbild(E, F, si0, glatt=True, aus='@rollst') + roll + [
                mit(S(ap, Er, 2, dicke=7), ein='@rollst+3.60'),
                mit(T((ap[0] + Er[0]) / 2 + 0.25, (ap[1] + Er[1]) / 2 - 0.7, 'm = 5 cm', 2, 'middle', 28, False), ein='@rollst+3.60'),
                mit(BOG(ap, m * k1, wr, wl, 2, 8), ein='@Bogen'),
                mit(T(ap[0], ap[1] + m * k1 - 0.95, 'Bogen = 6π cm', 5, 'middle', 26, False), ein='@Bogen'),
                mit(S(km, (km[0] + r * k1, km[1]), 1, dicke=5), ein='@Umfang'),
                mit(T(km[0] + r * k1 / 2, km[1] + 0.25, 'r', 1, 'middle', 30), ein='@Umfang'),
                mit(WI(ap, wr, wl, 5, 40), ein='@Winkel'),
                mit(T(ap[0], ap[1] + 0.75, 'α', 5, 'middle', 32), ein='@Winkel')]))
    # Szene 3: Mantel und Oberfläche (der abgerollte Stand steht)
    flach = [V_(kr, 1, 0.20, dicke=4), V_(um, 2, 0.16, dicke=4)]
    s3 = sz('Mantel und Oberfläche',
            'Auch die Fläche des Sektors ist sechs Zehntel der Kreisfläche: drei Fünftel mal Pi mal fünf Quadrat gleich '
            'fünfzehn Pi. Allgemein ist der Mantel Pi mal r mal m, hier rund siebenundvierzig Komma eins zwei '
            'Quadratzentimeter. Für die Oberfläche kommt der Grundkreis dazu: neun Pi plus fünfzehn Pi gleich '
            'vierundzwanzig Pi, rund fünfundsiebzig Komma vier null Quadratzentimeter.',
            f(r'\fb{M} = \tfrac{3}{5} \cdot \pi \cdot 5^2\ \text{cm}^2 = 15\pi\ \text{cm}^2', 280, 42, '@Fünftel'),
            f(r'\fb{M} = \pi \cdot \fa{r} \cdot \fb{m}', 400, 58, '@Allgemein'),
            f(r'\fb{M} \approx 47.12\ \text{cm}^2', 500, 46, '@hier'),
            f(r'O = \fa{\pi r^2} + \fb{\pi r m}', 610, 46, '@Oberfläche'),
            kette(r'O = \fa{9\pi} + \fb{15\pi} = 24\pi\ \text{cm}^2', r' \approx 75.40\ \text{cm}^2', 710, 40, '@neun', '@rund#2'),
            graf(W, flach + [
                T(ap[0], ap[1] + 1.5, 'M', 2, 'middle', 40),
                mit(T(km[0], km[1] - 0.15, 'G', 1, 'middle', 36), ein='@Grundkreis')]))
    # Szene 4: Öffnungswinkel
    so = mitte_auf(Sicht(0, 8, k=1.05), E, (5, 5))
    oM, oR, oL, oS = so.p((0, 0, 0)), so.p((r, 0, 0)), so.p((-r, 0, 0)), so.p((0, 0, h))
    s4 = sz('Der Öffnungswinkel',
            'Der Winkel an der Spitze zwischen zwei gegenüberliegenden Mantellinien heisst Öffnungswinkel, kurz w. Die '
            'Achse des Kegels halbiert ihn. Im Stützdreieck liegt der halbe Öffnungswinkel dem Radius gegenüber: Sein '
            'Sinus ist r durch m, also drei Fünftel. Der halbe Winkel misst rund sechsunddreissig Komma acht sieben '
            'Grad, der Öffnungswinkel das Doppelte: rund dreiundsiebzig Komma sieben vier Grad.',
            n('Öffnungswinkel w:|an der Spitze', 270, 'blau', 46, ein='@Öffnungswinkel'),
            f(r'\sin\left(\tfrac{w}{2}\right) = \dfrac{\fa{r}}{\fb{m}} = \dfrac{3}{5}', 440, 48, '@Sinus'),
            f(r'\tfrac{w}{2} \approx 36.87^\circ', 570, 46, '@misst'),
            f(r'w \approx 73.74^\circ', 670, 56, '@Doppelte'),
            graf(W, kbild(E, F, so, glatt=True) + kegelmasse(so, r, h, 'r = 3 cm', None, 'm = 5 cm') + [
                S(oL, oS, 2, dicke=6),
                mit(WI(oS, richtung(oS, oL), richtung(oS, oR), 5, 70), ein='@Öffnungswinkel'),
                mit(T(oS[0], oS[1] + 0.3, 'w', 5, 'middle', 34), ein='@Öffnungswinkel'),
                mit(V_([oM, oR, oS], 2, 0.30, dicke=0), ein='@liegt'),
                mit(WI(oS, richtung(oS, oM), richtung(oS, oR), 1, 110), ein='@liegt')]))
    clip('kegel', 5, 'Der Kegel: Mantellinie und abgerollter Mantel',
         'Ein Kreis und eine Spitze: der gerade Kreiskegel mit Radius, Höhe und Mantellinie im Stützdreieck. Der Mantel '
         'rollt zu einem Kreissektor ab; daraus der Sektorwinkel, M = π · r · m und die Oberfläche. Zum Schluss der '
         'Öffnungswinkel.',
         ['Kegel', 'Mantellinie', 'Mantel', 'Kreissektor', 'Oberfläche', 'Öffnungswinkel'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_kegel():
    # Frage 1: r = 5, h = 12 → m = 13
    E, F = kegel(5, 12)
    si = mitte_auf(Sicht(0, 16, k=0.55), E, (5, 5))
    f1 = sz('Frage 1',
            'Radius, Höhe und Mantellinie bilden ein rechtwinkliges Dreieck. Die Mantellinie ist die Hypotenuse: '
            'Wurzel aus fünfundzwanzig plus hundertvierundvierzig gleich dreizehn Zentimeter.',
            kette(r'\fb{m} = \sqrt{5^2 + 12^2}\ \text{cm}', r' = 13\ \text{cm}', 420, 48, 1.0, '@dreizehn'),
            graf(W, kbild(E, F, si, glatt=True) + kegelmasse(si, 5, 12, 'r = 5 cm', 'h = 12 cm', mlinie=False) + [
                mit(S(si.p((5, 0, 0)), si.p((0, 0, 12)), 2, dicke=6), ein=1.0)]))
    # Frage 2: r = 2, m = 8 → α = 90°
    h2 = math.sqrt(60)
    E2, F2 = kegel(2, h2)
    s2_ = mitte_auf(Sicht(0, 16, k=0.72), E2, (2.2, 5))
    ms = (7.4, 3.4)
    f2 = sz('Frage 2',
            'Der Bogen des Sektors ist der Umfang des Grundkreises. Der Sektor ist darum der Anteil r durch m des '
            'ganzen Kreises: zwei Achtel, also ein Viertel. Ein Viertel von dreihundertsechzig Grad ist neunzig Grad.',
            f(r'\alpha = \dfrac{\fa{r}}{\fb{m}} \cdot 360^\circ', 380, 44, 1.0),
            kette(r'\alpha = \dfrac{2}{8} \cdot 360^\circ', r' = 90^\circ', 520, 44, '@zwei', '@neunzig'),
            graf(W, kbild(E2, F2, s2_, glatt=True) + kegelmasse(s2_, 2, h2, 'r = 2 cm', None, 'm = 8 cm') + [
                mit(SEK(ms, 8 * 0.42, 45, 135, 2, 0.16, 4), ein=1.0),
                mit(WI(ms, 45, 135, 5, 44), ein='@neunzig')]))
    # Frage 3: Sektor 12 cm, 120° → r = 4
    ms3 = (5, 2.6)
    f3 = sz('Frage 3',
            'Der Radius des Sektors wird zur Mantellinie. Sein Bogen wird zum Umfang des Grundkreises. Der Sektor ist '
            'ein Drittel des ganzen Kreises, also ist der Radius des Kegels ein Drittel von zwölf: vier Zentimeter.',
            f(r'\fb{m} = 12\ \text{cm}', 360, 46, 1.0),
            kette(r'\fa{r} = 12 \cdot \dfrac{120}{360}\ \text{cm}', r' = 4\ \text{cm}', 480, 48, '@Drittel', '@vier'),
            graf(W, [SEK(ms3, 12 * 0.42, 30, 150, 2, 0.16, 4), WI(ms3, 30, 150, 5, 50),
                     T(ms3[0], ms3[1] + 1.0, '120°', 5, 'middle', 28, False),
                     T(pol(ms3, 6 * 0.42, 30)[0] + 0.3, pol(ms3, 6 * 0.42, 30)[1] - 0.45, '12 cm', 5, 'middle', 28, False),
                     mit(BOG(ms3, 12 * 0.42, 30, 150, 1, 8), ein='@Bogen')]))
    # Frage 4: r = 8, m = 17 → M = 136π
    E4, F4 = kegel(8, 15)
    s4_ = mitte_auf(Sicht(0, 16, k=0.42), E4, (5, 5))
    f4 = sz('Frage 4',
            'Der Mantel ist Pi mal Radius mal Mantellinie: Pi mal acht mal siebzehn gleich hundertsechsunddreissig Pi, '
            'rund vierhundertsiebenundzwanzig Komma zwei sechs Quadratzentimeter. Die Höhe braucht es dafür nicht.',
            f(r'\fb{M} = \pi \cdot \fa{r} \cdot \fb{m}', 360, 52, 1.0),
            kette(r'\fb{M} = \pi \cdot 8 \cdot 17\ \text{cm}^2 = 136\pi\ \text{cm}^2', r' \approx 427.26\ \text{cm}^2', 480, 38, '@acht', '@Pi#3'),
            graf(W, kbild(E4, F4, s4_, glatt=True) + kegelmasse(s4_, 8, 15, 'r = 8 cm', None, 'm = 17 cm')))
    # Frage 5: r = 6, m = 12 → w = 60°
    h5 = math.sqrt(108)
    E5, F5 = kegel(6, h5)
    s5_ = mitte_auf(Sicht(0, 8, k=0.6), E5, (5, 5))
    qM, qR, qL, qS = s5_.p((0, 0, 0)), s5_.p((6, 0, 0)), s5_.p((-6, 0, 0)), s5_.p((0, 0, h5))
    f5 = sz('Frage 5',
            'Im Stützdreieck liegt der halbe Öffnungswinkel dem Radius gegenüber. Sein Sinus ist sechs durch zwölf, '
            'also ein Halb: Der halbe Winkel misst dreissig Grad. Der Öffnungswinkel ist das Doppelte, sechzig Grad.',
            kette(r'\sin\left(\tfrac{w}{2}\right) = \dfrac{6}{12}', r' = \dfrac{1}{2}', 360, 46, '@Sinus', '@Halb'),
            f(r'\tfrac{w}{2} = 30^\circ', 490, 46, '@dreissig'),
            f(r'w = 60^\circ', 590, 56, '@Doppelte'),
            graf(W, kbild(E5, F5, s5_, glatt=True) + kegelmasse(s5_, 6, h5, 'r = 6 cm', None, 'm = 12 cm') + [
                S(qL, qS, 2, dicke=6), WI(qS, richtung(qS, qL), richtung(qS, qR), 5, 60),
                T(qS[0], qS[1] + 0.3, 'w', 5, 'middle', 34),
                mit(V_([qM, qR, qS], 2, 0.30, dicke=0), ein=1.0)]))
    fragen = [
        wahl('Frage 1', 'Wie lang ist die Mantellinie dieses Kegels?', ['13 cm', '17 cm', '10.91 cm'], 0,
             {0: 'Ja.', 1: 'Addieren reicht nicht.', 2: 'Die Mantellinie ist die Hypotenuse.'},
             'Wie lang ist die Mantellinie dieses Kegels?',
             {1: 'Addieren reicht nicht: Hier gilt der Satz des Pythagoras.', 2: 'Die Mantellinie ist die Hypotenuse, nicht eine Kathete.'}),
        wahl('Frage 2', 'Der Mantel wird abgerollt. Welchen Winkel hat der Sektor?', ['90°', '45°', '28.96°'], 0,
             {0: 'Ja.', 1: 'Der ganze Kreis hat 360°.', 2: 'Das ist der Öffnungswinkel.'},
             'Der Mantel dieses Kegels wird abgerollt. Welchen Winkel hat der Sektor?',
             {1: 'Der ganze Kreis hat dreihundertsechzig Grad.', 2: 'Das ist der Öffnungswinkel des Kegels.'}),
        wahl('Frage 3', 'Aus diesem Sektor wird ein Kegel gerollt. Sein Radius misst …', ['4 cm', '12 cm', '25.13 cm'], 0,
             {0: 'Ja.', 1: 'Das wird die Mantellinie.', 2: 'Das ist die Länge des Bogens.'},
             'Aus diesem Sektor wird ein Kegel gerollt. Wie gross ist sein Radius?',
             {1: 'Der Radius des Sektors wird zur Mantellinie.', 2: 'Das ist die Länge des Bogens.'}),
        wahl('Frage 4', 'Berechne den Mantel dieses Kegels.', ['427.26 cm²', '376.99 cm²', '854.51 cm²'], 0,
             {0: 'Ja.', 1: 'Im Mantel steht die Mantellinie.', 2: 'Der Mantel ist kein Rechteck.'},
             'Berechne den Mantel dieses Kegels.',
             {1: 'Im Mantel steht die Mantellinie, nicht die Höhe.', 2: 'Der abgerollte Mantel ist ein Sektor, kein Rechteck.'}),
        wahl('Frage 5', 'Öffnungswinkel dieses Kegels?', ['60°', '30°', '120°'], 0,
             {0: 'Ja.', 1: 'Das ist der halbe Öffnungswinkel.', 2: 'Was liegt dem halben Winkel gegenüber?'},
             'Wie gross ist der Öffnungswinkel dieses Kegels?',
             {1: 'Das ist erst der halbe Öffnungswinkel.', 2: 'Überleg, welche Seite dem halben Winkel gegenüberliegt.'}),
    ]
    clip('kontrolle-kegel', 6, 'Kontrolle: Kegel, Mantel und Sektor',
         'Fünf Fragen zum Kreiskegel: Mantellinie, Sektorwinkel des abgerollten Mantels, vom Sektor zum Kegel, Mantel '
         'und Öffnungswinkel.',
         ['Kegel', 'Mantellinie', 'Kreissektor', 'Öffnungswinkel', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 4: Ähnlichkeit im Raum
def schieben(figs, dx, dy, t0, t1):
    """Alle Figuren wandern von t0 bis t1 um (dx, dy) (eine Verschiebung, im Bild linear)."""
    aus = []
    for fg in figs:
        ziel = {}
        for feld in ('von', 'bis', 'm', 'bei'):
            if feld in fg:
                ziel[feld] = [round(fg[feld][0] + dx, 3), round(fg[feld][1] + dy, 3)]
        if 'punkte' in fg:
            ziel['punkte'] = [[round(x + dx, 3), round(y + dy, 3)] for x, y in fg['punkte']]
        aus.append(dict(fg, bewegung=[[t0, {}], [t1, ziel]]))
    return aus


def wuerfel(a, si, linien=False, **kw):
    """Würfel mit der Kante a (Ecke im Ursprung); linien: jede sichtbare Fläche in vier Felder geteilt."""
    E = [(0, 0, 0), (a, 0, 0), (a, a, 0), (0, a, 0), (0, 0, a), (a, 0, a), (a, a, a), (0, a, a)]
    F = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    figs = vielflach(E, F, si, farbe=1, fu=0.14, kante=1)
    if linien:
        h = a / 2
        for A_, B_ in (((h, 0, 0), (h, 0, a)), ((0, 0, h), (a, 0, h)), ((a, h, 0), (a, h, a)), ((a, 0, h), (a, a, h)),
                       ((h, 0, a), (h, a, a)), ((0, h, a), (a, h, a))):
            figs.append(S(si.p(A_), si.p(B_), 1, dicke=2))
    return zeit(figs, **kw), E


def clip_aehnlichkeit():
    # Szene 1: der Würfel wächst
    sa = Sicht(30, 22, k=1.0)
    sa.ox, sa.oy = 1.6, 3.2
    sb = Sicht(30, 22, k=1.0)
    sb.ox, sb.oy = 5.2, 2.2
    klein, Ek_ = wuerfel(1.6, sa)
    gross, Eg_ = wuerfel(3.2, sb, linien=True, ein='@Verdopple')
    s1 = sz('Der Würfel wächst',
            'Verdopple alle Kanten eines Würfels. Jede Seitenfläche wird doppelt so breit und doppelt so hoch, also '
            'viermal so gross. Und in den grossen Würfel passen acht kleine. Allgemein: Werden alle Längen mit dem '
            'Faktor k multipliziert, so ändern Flächen mit k Quadrat und Volumen mit k hoch drei. Das gilt für jeden '
            'Körper, nicht nur für den Würfel.',
            n('alle Längen mal 2', 270, 'blau', 48, ein='@Verdopple'),
            f(r'\text{Flächen} \cdot 4 = 2^2', 370, 46, '@viermal'),
            f(r'\text{Volumen} \cdot 8 = 2^3', 460, 46, '@acht'),
            f(r'\text{Längen} \cdot k', 580, 48, '@Faktor'),
            f(r'\text{Flächen} \cdot k^2', 660, 48, '@mit#2'),
            f(r'\text{Volumen} \cdot k^3', 740, 48, '@hoch#2'),
            graf(W, klein + gross))
    # Szene 2: der Kegel wird geköpft
    R_, H_ = 6, 12
    Est, Fst = kegel(R_, H_ / 2, 0.5)
    Ekl, Fkl = kegel(R_ / 2, H_ / 2, 0.0, H_ / 2)
    si = mitte_auf(Sicht(0, 18, k=0.5), kegel(R_, H_ + 3)[0], (5, 5))
    hub = 1.4 * si.k * math.cos(rad(18))
    spitze = kbild(Ekl, Fkl, si, glatt=True, mantel=2, fm=0.26)
    pM, pR, pS = si.p((0, 0, 0)), si.p((R_, 0, 0)), si.p((0, 0, H_))
    qM, qR = si.p((0, 0, 6)), si.p((3, 0, 6))
    s2 = sz('Der Kegel wird geköpft',
            'Ein Kegel mit Radius sechs und Höhe zwölf Zentimeter wird in halber Höhe parallel zur Grundfläche '
            'durchgeschnitten. Die abgeschnittene Spitze ist wieder ein Kegel. Nach dem Strahlensatz ist bei ihr alles '
            'halb so lang: die Höhe sechs, der Radius drei Zentimeter. Sie ist eine Kopie des ganzen Kegels mit dem '
            'Faktor k gleich ein Halb.',
            f(r'\fa{r = 6\ \text{cm}} \qquad \fc{h = 12\ \text{cm}}', 280, 46, 0.6),
            n('Schnitt in halber Höhe,|parallel zur Grundfläche', 380, 'blau', 42, ein='@halber'),
            f(r'\text{Spitze: } \fa{r = 3\ \text{cm}} \quad \fc{h = 6\ \text{cm}}', 540, 44, '@Strahlensatz'),
            f(r'k = \tfrac{1}{2}', 660, 64, '@Faktor'),
            graf(W, kbild(*kegel(R_, H_), si, glatt=True, aus='@durchgeschnitten') + kbild(Est, Fst, si, glatt=True, ein='@durchgeschnitten')
                 + [S(pM, pR, 1, dicke=5), T((pM[0] + pR[0]) / 2, pM[1] + 0.16, '6 cm', 1, 'middle', 26, False)]
                 + schieben(zeit(spitze + [S(qM, qR, 1, dicke=5), S(qM, (pS[0], pS[1]), 3, True, 5)], ein='@durchgeschnitten'), 0, hub, '@abgeschnittene', '@abgeschnittene+1.40')
                 + [mit(T(qR[0] + 0.3, qR[1] + hub, '3 cm', 1, 'start', 26, False), ein='@Strahlensatz'),
                    mit(T(pS[0] - 1.5 * si.k - 0.3, (qM[1] + pS[1]) / 2 + hub, '6 cm', 3, 'end', 26, False), ein='@Strahlensatz')]))
    # Szene 3: ein Achtel
    def hoch(figs):
        aus = []
        for fg in figs:
            g_ = dict(fg)
            for feld in ('von', 'bis', 'm', 'bei'):
                if feld in g_:
                    g_[feld] = [g_[feld][0], round(g_[feld][1] + hub, 3)]
            if 'punkte' in g_:
                g_['punkte'] = [[x, round(y + hub, 3)] for x, y in g_['punkte']]
            aus.append(g_)
        return aus
    s3 = sz('Ein Achtel',
            'Wie viel fasst die Spitze? Ihr Volumen ist k hoch drei mal das ganze Volumen, also ein Achtel davon. Der '
            'ganze Kegel fasst hundertvierundvierzig Pi Kubikzentimeter, die Spitze achtzehn Pi. Für den Stumpf bleiben '
            'sieben Achtel: hundertsechsundzwanzig Pi, rund dreihundertfünfundneunzig Komma acht vier '
            'Kubikzentimeter. Halbe Höhe heisst also nicht halbes Volumen.',
            f(r'k^3 = \left(\tfrac{1}{2}\right)^3 = \tfrac{1}{8}', 280, 50, '@hoch'),
            kette(r'V_{\text{Spitze}} = \tfrac{1}{8} \cdot 144\pi\ \text{cm}^3', r' = 18\pi\ \text{cm}^3', 400, 42, '@ganze#2', '@Spitze#2'),
            kette(r'V_{\text{Stumpf}} = 126\pi\ \text{cm}^3', r' \approx 395.84\ \text{cm}^3', 510, 42, '@Stumpf', '@rund'),
            n('halbe Höhe ≠ halbes Volumen', 640, 'rot', 46, ein='@Halbe'),
            graf(W, kbild(Est, Fst, si, glatt=True) + hoch(spitze) + [
                mit(T(qM[0], qM[1] + hub + 1.1, '1/8', 5, 'middle', 36, False), ein='@Achtel'),
                mit(T(pM[0], pM[1] + 0.9, '7/8', 5, 'middle', 36, False), ein='@sieben')]))
    # Szene 4: rückwärts — zwei ähnliche Pyramiden, k = 4
    Ea, Fa = spitz(quad(1), 1.5)
    Eb, Fb = spitz(quad(4), 6)
    s4a = mitte_auf(Sicht(25, 20, k=0.95), Ea, (1.9, 2.2))
    s4b = mitte_auf(Sicht(25, 20, k=0.95), Eb, (6.2, 5.0))
    s4 = sz('Rückwärts',
            'Auch rückwärts geht es. Zwei ähnliche Pyramiden fassen zehn und sechshundertvierzig Kubikzentimeter. Das '
            'Verhältnis der Volumen ist vierundsechzig, und das ist k hoch drei. Also ist k die dritte Wurzel aus '
            'vierundsechzig, gleich vier. Die grosse Pyramide ist viermal so hoch wie die kleine, und ihre Oberfläche '
            'ist sechzehnmal so gross.',
            f(r'k^3 = \dfrac{640}{10} = 64', 300, 50, '@Verhältnis'),
            kette(r'k = \sqrt[3]{64}', r' = 4', 440, 54, '@dritte', '@gleich'),
            f(r'\text{Höhe} \cdot 4', 570, 46, '@hoch#2'),
            f(r'\text{Oberfläche} \cdot 4^2 = \text{Oberfläche} \cdot 16', 660, 42, '@Oberfläche'),
            graf(W, kbild(Ea, Fa, s4a) + kbild(Eb, Fb, s4b) + [
                T(1.9, 0.9, '10 cm³', 5, 'middle', 28, False), T(6.2, 1.0, '640 cm³', 5, 'middle', 28, False)]))
    clip('aehnlichkeit', 7, 'Ähnliche Körper: k, k² und k³',
         'Am Würfel: doppelte Kanten, vierfache Flächen, achtfaches Volumen. Allgemein ändern Längen mit k, Flächen '
         'mit k², Volumen mit k³. Ein Kegel wird in halber Höhe geköpft: Die Spitze fasst nur einen Achtel. Und '
         'rückwärts vom Volumenverhältnis zu k.',
         ['Ähnlichkeit', 'Streckfaktor', 'Volumen', 'Kegel', 'Strahlensatz', 'Stumpf'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_aehnlichkeit():
    f1 = sz('Frage 1',
            'Volumen ändern mit k hoch drei. Fünf hoch drei ist hundertfünfundzwanzig: Das Volumen wird '
            'hundertfünfundzwanzigmal so gross.',
            kette(r'k = 5: \quad k^3 = 5^3', r' = 125', 420, 52, 1.0, '@hundertfünfundzwanzig'))
    f2 = sz('Frage 2',
            'Der Faktor ist zehn. Eine Oberfläche ändert mit k Quadrat, also mit hundert. Vier mal hundert gibt '
            'vierhundert Quadratdezimeter, das sind vier Quadratmeter.',
            f(r'k = 10: \quad k^2 = 100', 380, 50, 1.0),
            kette(r'O = 4\ \text{dm}^2 \cdot 100', r' = 400\ \text{dm}^2', 500, 48, '@Vier', '@vierhundert'))
    # Frage 3: Pyramide, 10 cm hoch, 4 cm unter der Spitze geschnitten
    Est, Fst = spitz(quad(6), 6, 0.4)
    Ekl, Fkl = spitz(quad(2.4), 4, 0.0, 6)
    si = mitte_auf(Sicht(25, 18, k=0.6), spitz(quad(6), 10)[0], (5.2, 5))
    pS, pC, pM = si.p((0, 0, 10)), si.p((0, 0, 6)), si.p((0, 0, 0))
    xr = max(si.p(q)[0] for q in Est) + 0.45
    f3 = sz('Frage 3',
            'Die Spitze ist eine Kopie der ganzen Pyramide mit dem Faktor vier Zehntel. Ihr Volumen ist null Komma vier '
            'hoch drei mal zweihundertfünfzig. Das gibt null Komma null sechs vier mal zweihundertfünfzig, also '
            'sechzehn Kubikzentimeter.',
            kette(r'k = \tfrac{4}{10} = 0.4', r', \quad k^3 = 0.064', 380, 46, 1.0, '@Das'),
            kette(r'V = 0.064 \cdot 250\ \text{cm}^3', r' = 16\ \text{cm}^3', 500, 48, '@Das', '@sechzehn'),
            graf(W, kbild(Est, Fst, si) + kbild(Ekl, Fkl, si) + [
                S((xr, pM[1]), (xr, pS[1]), 3, dicke=5), T(xr + 0.2, (pM[1] + pC[1]) / 2, '10 cm', 3, 'start', 28, False),
                S((xr - 1.9, pC[1]), (xr - 1.9, pS[1]), 3, dicke=5), T(xr - 1.7, (pC[1] + pS[1]) / 2 + 0.3, '4 cm', 3, 'start', 28, False),
                T(pM[0], pM[1] - 1.75, 'ganze Pyramide: 250 cm³', 5, 'middle', 28, False),
                mit(V_([si.p(Ekl[i]) for i in (0, 1, 4)], 2, 0.3, dicke=0), ein=1.0)]))
    f4 = sz('Frage 4',
            'Das Verhältnis der Volumen ist vierundfünfzig durch zwei, also siebenundzwanzig. Das ist k hoch drei, '
            'darum ist k gleich drei. Längen ändern mit k: Der grosse Kegel ist dreimal so hoch, fünfzehn Zentimeter.',
            kette(r'k^3 = \dfrac{54}{2} = 27', r' \;\Longrightarrow\; k = 3', 380, 48, '@siebenundzwanzig', '@darum'),
            kette(r'\text{Höhe} = 3 \cdot 5\ \text{cm}', r' = 15\ \text{cm}', 520, 48, '@Längen', '@fünfzehn'))
    # Frage 5: Schnitt in einem Drittel der Höhe (von der Spitze aus)
    E5, F5 = kegel(4.5, 6, 2 / 6 * 0 + 1 / 3)
    E5k, F5k = kegel(1.5, 3, 0.0, 6)
    s5 = mitte_auf(Sicht(0, 18, k=0.75), kegel(4.5, 9)[0], (5, 5))
    f5 = sz('Frage 5',
            'Die Spitze hat den Faktor ein Drittel. Flächen ändern mit k Quadrat: Die Schnittfläche ist ein Neuntel '
            'der Grundfläche. Ein Siebenundzwanzigstel wäre der Anteil am Volumen.',
            kette(r'k = \tfrac{1}{3}:', r' \quad k^2 = \tfrac{1}{9}', 400, 52, 1.0, '@Neuntel'),
            n('1/27 wäre das Volumen', 520, 'blau', 42, ein='@wäre'),
            graf(W, kbild(E5, F5, s5, glatt=True) + kbild(E5k, F5k, s5, glatt=True) + [
                mit(V_([s5.p(q) for q in E5[48:]], 1, 0.35, dicke=4), ein=1.0)]))
    fragen = [
        wahl('Frage 1', 'Alle Längen eines Körpers werden verfünffacht. Sein Volumen wird … so gross.', ['125-mal', '25-mal', '15-mal'], 0,
             {0: 'Ja.', 1: 'So ändern Flächen.', 2: 'Dreimal der Faktor: 5 · 5 · 5.'},
             'Alle Längen eines Körpers werden verfünffacht. Wie ändert sich sein Volumen?',
             {1: 'So ändern Flächen, nicht Volumen.', 2: 'Der Faktor wirkt dreimal: fünf mal fünf mal fünf.'}),
        wahl('Frage 2', 'Ein Modell im Massstab 1 : 10 hat die Oberfläche 4 dm². Das Original hat …', ['400 dm²', '40 dm²', '4000 dm²'], 0,
             {0: 'Ja.', 1: 'So ändern Längen.', 2: 'So ändern Volumen.'},
             'Ein Modell im Massstab eins zu zehn hat die Oberfläche vier Quadratdezimeter. Wie gross ist die Oberfläche des Originals?',
             {1: 'So ändern Längen, nicht Flächen.', 2: 'So ändern Volumen, nicht Flächen.'}),
        wahl('Frage 3', 'Wie viel fasst die abgeschnittene Spitze?', ['16 cm³', '100 cm³', '40 cm³'], 0,
             {0: 'Ja.', 1: 'Volumen ändern mit k³.', 2: 'Volumen ändern mit k³, nicht k².'},
             'Wie viel fasst die abgeschnittene Spitze?',
             {1: 'Volumen ändern mit k hoch drei, nicht mit k.', 2: 'Volumen ändern mit k hoch drei, nicht mit k Quadrat.'}),
        wahl('Frage 4', 'Zwei ähnliche Kegel fassen 2 cm³ und 54 cm³. Der kleine ist 5 cm hoch, der grosse …', ['15 cm', '135 cm', '45 cm'], 0,
             {0: 'Ja.', 1: '27 ist k³, nicht k.', 2: '9 ist k², nicht k.'},
             'Zwei ähnliche Kegel fassen zwei und vierundfünfzig Kubikzentimeter. Der kleine ist fünf Zentimeter hoch. Wie hoch ist der grosse?',
             {1: 'Siebenundzwanzig ist k hoch drei, nicht k.', 2: 'Neun ist k Quadrat, nicht k.'}),
        wahl('Frage 5', 'Der Schnitt liegt einen Drittel der Höhe unter der Spitze. Schnittfläche : Grundfläche = …', ['1 : 9', '1 : 3', '1 : 27'], 0,
             {0: 'Ja.', 1: 'So ändern Längen.', 2: 'So ändern Volumen.'},
             'Der Schnitt liegt einen Drittel der Höhe unter der Spitze. Welchen Bruchteil der Grundfläche misst die Schnittfläche?',
             {1: 'So ändern Längen, nicht Flächen.', 2: 'So ändern Volumen, nicht Flächen.'}),
    ]
    clip('kontrolle-aehnlichkeit', 8, 'Kontrolle: Ähnlichkeit im Raum',
         'Fünf Fragen zur Ähnlichkeit im Raum: Volumen und Oberfläche bei gegebenem Faktor, eine geköpfte Pyramide, '
         'vom Volumenverhältnis zur Höhe, die Schnittfläche eines Kegels.',
         ['Ähnlichkeit', 'Streckfaktor', 'Volumen', 'Oberfläche', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 5: Stümpfe
def stumpfmasse(si, R_, r_, h, tR=None, tr=None, th=None, tm=None, g=28, mlinie=False, **kw):
    pM, pR, pm, pr = si.p((0, 0, 0)), si.p((R_, 0, 0)), si.p((0, 0, h)), si.p((r_, 0, h))
    figs = [S(pM, pm, 3, True, 5), S(pM, pR, 1, dicke=5), S(pm, pr, 1, dicke=5), PKT(pM, 1, 0.08), PKT(pm, 1, 0.08)]
    if mlinie:
        figs.append(S(pR, pr, 2, dicke=6))
    unten = R_ * si.k * math.sin(rad(si.el))
    if tR:
        figs.append(T((pM[0] + pR[0]) / 2, pM[1] + 0.16 if len(tR) < 3 else pM[1] - unten - 0.5, tR, 1, 'middle', g, len(tR) < 3))
    if tr:
        if len(tr) < 3:
            figs.append(T((pm[0] + pr[0]) / 2, pm[1] + 0.16, tr, 1, 'middle', g, True))
        else:
            figs.append(T(pr[0] + 0.3, pr[1] + 0.12, tr, 1, 'start', g, False))
    if th:
        figs.append(T(pM[0] - 0.18, (pM[1] + pm[1]) / 2, th, 3, 'end', g, len(th) < 3))
    if tm:
        figs.append(T((pR[0] + pr[0]) / 2 + 0.3, (pR[1] + pr[1]) / 2, tm, 2, 'start', g, False))
    return zeit(figs, **kw)


def ergaenzung(si, r_, h, x, **kw):
    """Der Ergänzungskegel über dem Stumpf, gestrichelt: zwei Mantellinien und die Achse."""
    pS = si.p((0, 0, h + x))
    return zeit([S(si.p((r_, 0, h)), pS, 5, True, 3), S(si.p((-r_, 0, h)), pS, 5, True, 3), S(si.p((0, 0, h)), pS, 3, True, 5)], **kw)


def clip_stumpf():
    R_, r_, h, x = 5, 3, 6, 9
    E, F = kegel(R_, h, r_ / R_)
    si = mitte_auf(Sicht(0, 18, k=0.46), kegel(R_, h + x)[0], (5, 5))
    pm, pS = si.p((0, 0, h)), si.p((0, 0, h + x))
    # Szene 1
    s1 = sz('Der Stumpf',
            'Schneidest du von einem Kegel parallel zur Grundfläche die Spitze ab, so bleibt ein Kegelstumpf. Dieser '
            'hier hat unten den Radius fünf, oben den Radius drei Zentimeter und ist sechs Zentimeter hoch. Sein Volumen '
            'bekommst du als Differenz: ganzer Kegel minus abgeschnittene Spitze. Dazu brauchst du die Höhe der Spitze. '
            'Nenne sie x.',
            n('Kegelstumpf', 270, 'blau', 56, ein='@bleibt'),
            f(r'\fa{R = 5\ \text{cm}} \quad \fa{r = 3\ \text{cm}} \quad \fc{h = 6\ \text{cm}}', 380, 42, '@unten'),
            f(r'V = V_{\text{ganzer Kegel}} - V_{\text{Spitze}}', 520, 44, '@Differenz'),
            n('Höhe der Spitze: x', 640, 'gruen', 46, ein='@Nenne'),
            graf(W, zeit(kbild(kegel(R_, h + x)[0], kegel(R_, h + x)[1], si, glatt=True), aus='@ab')
                 + kbild(E, F, si, glatt=True, ein='@ab') + stumpfmasse(si, R_, r_, h, 'R', 'r', 'h', ein='@unten')
                 + ergaenzung(si, r_, h, x, ein='@ab')
                 + [mit(T(pm[0] - 0.18, (pm[1] + pS[1]) / 2, 'x', 3, 'end', 34), ein='@Nenne')]))
    # Szene 2: Achsenschnitt, rechte Hälfte — Strahlensatz
    u = 0.5
    O_ = (3.6, 1.2)
    A0, AR, Am, Ar, AS = O_, (O_[0] + R_ * u, O_[1]), (O_[0], O_[1] + h * u), (O_[0] + r_ * u, O_[1] + h * u), (O_[0], O_[1] + (h + x) * u)
    s2 = sz('Die Höhe der Spitze',
            'Schau dir den halben Achsenschnitt an. Die Spitze ist dem ganzen Kegel ähnlich. Nach dem Strahlensatz '
            'verhält sich x zu x plus sechs wie drei zu fünf. Daraus folgt: fünf x gleich drei x plus achtzehn, also '
            'x gleich neun Zentimeter. Der ganze Kegel war fünfzehn Zentimeter hoch.',
            n('Strahlensatz', 270, 'blau', 50, ein='@Nach'),
            f(r'\dfrac{\fc{x}}{\fc{x} + 6} = \dfrac{\fa{3}}{\fa{5}}', 400, 54, '@verhält'),
            f(r'5\fc{x} = 3\fc{x} + 18', 540, 48, '@Daraus'),
            f(r'\fc{x} = 9\ \text{cm}', 630, 54, '@also'),
            n('ganzer Kegel: 15 cm hoch', 730, 'gruen', 42, ein='@ganze#2'),
            graf(W, [V_([A0, AR, Ar, Am], 2, 0.14, dicke=0), V_([Am, Ar, AS], 5, 0.08, dicke=0),
                     S(A0, AR, 1, dicke=6), S(Am, Ar, 1, dicke=6), S(A0, Am, 3, dicke=6), S(Am, AS, 3, True, 5),
                     S(AR, Ar, 2, dicke=6), S(Ar, AS, 5, True, 3), RW(A0, 0, 90), RW(Am, 0, 90),
                     T((A0[0] + AR[0]) / 2, A0[1] - 0.5, 'R = 5 cm', 1, 'middle', 28, False),
                     T(Ar[0] + 0.3, Ar[1] - 0.1, 'r = 3 cm', 1, 'start', 26, False),
                     T(A0[0] - 0.2, (A0[1] + Am[1]) / 2, 'h = 6 cm', 3, 'end', 28, False),
                     mit(T(Am[0] - 0.2, (Am[1] + AS[1]) / 2, 'x', 3, 'end', 34), aus='@also'),
                     mit(T(Am[0] - 0.2, (Am[1] + AS[1]) / 2, 'x = 9 cm', 3, 'end', 28, False), ein='@also')]))
    # Szene 3: gross minus klein
    s3 = sz('Gross minus klein',
            'Jetzt die Differenz. Der ganze Kegel: ein Drittel mal Pi mal fünfundzwanzig mal fünfzehn gleich '
            'hundertfünfundzwanzig Pi. Die Spitze: ein Drittel mal Pi mal neun mal neun gleich siebenundzwanzig Pi. Der '
            'Stumpf fasst achtundneunzig Pi, rund dreihundertsieben Komma acht acht Kubikzentimeter. Dasselbe liefert '
            'die Formel: Pi mal h durch drei, mal die Summe aus gross R Quadrat, gross R mal klein r und klein r Quadrat.',
            kette(r'V_{\text{ganz}} = \tfrac{1}{3} \pi \cdot 25 \cdot 15', r' = 125\pi', 290, 42, '@ganze', '@hundertfünfundzwanzig'),
            kette(r'V_{\text{Spitze}} = \tfrac{1}{3} \pi \cdot 9 \cdot 9', r' = 27\pi', 390, 42, '@Spitze', '@siebenundzwanzig'),
            kette(r'V = 98\pi\ \text{cm}^3', r' \approx 307.88\ \text{cm}^3', 500, 46, '@Stumpf', '@rund'),
            f(r'V = \dfrac{\pi \fc{h}}{3} \cdot \left(\fa{R}^2 + \fa{R} \cdot \fa{r} + \fa{r}^2\right)', 650, 44, '@Formel'),
            graf(W, kbild(E, F, si, glatt=True) + stumpfmasse(si, R_, r_, h, 'R = 5 cm', 'r = 3 cm', 'h = 6 cm') + ergaenzung(si, r_, h, x)
                 + [T(pm[0] - r_ * si.k / 2 - 0.3, (pm[1] + pS[1]) / 2, 'x = 9 cm', 3, 'end', 28, False)]))
    # Szene 4: Mantel des Kegelstumpfs
    s4i = mitte_auf(Sicht(0, 18, k=0.72), E, (5, 5))
    a0, a1, a2 = s4i.p((r_, 0, 0)), s4i.p((R_, 0, 0)), s4i.p((r_, 0, h))
    s4 = sz('Der Mantel',
            'Der Mantel des Stumpfs ist der grosse Sektor minus den kleinen. Seine Mantellinie, kurz m, ist die '
            'Hypotenuse im Stützdreieck mit den Katheten h und gross R minus klein r: Wurzel aus sechsunddreissig plus vier, rund sechs Komma '
            'drei zwei Zentimeter. Der Mantel ist Pi mal die Summe der Radien mal m, hier rund '
            'hundertachtundfünfzig Komma neun fünf Quadratzentimeter.',
            f(r'\fb{m} = \sqrt{\fc{h}^2 + (\fa{R} - \fa{r})^2}', 290, 48, '@Stützdreieck'),
            kette(r'\fb{m} = \sqrt{36 + 4}\ \text{cm}', r' \approx 6.32\ \text{cm}', 400, 44, '@Wurzel', '@rund'),
            f(r'\fb{M} = \pi \cdot (\fa{R} + \fa{r}) \cdot \fb{m}', 540, 50, '@Summe'),
            f(r'\fb{M} \approx 158.95\ \text{cm}^2', 650, 48, '@hier'),
            graf(W, kbild(E, F, s4i, glatt=True) + stumpfmasse(s4i, R_, r_, h, None, 'r = 3 cm', 'h') + [
                mit(V_([a0, a1, a2], 2, 0.30, dicke=0), ein='@Stützdreieck'),
                mit(S(a0, a2, 3, True, 4), ein='@Stützdreieck'), mit(S(a1, a2, 2, dicke=7), ein='@Mantellinie'),
                mit(T((a1[0] + a2[0]) / 2 + 0.3, (a1[1] + a2[1]) / 2, 'm', 2, 'start', 34), ein='@Mantellinie'),
                mit(T(s4i.p((2.5, 0, 0))[0], a0[1] - 5 * 0.72 * math.sin(rad(18)) - 0.5, 'R = 5 cm', 1, 'middle', 26, False), aus='@Stützdreieck'),
                mit(T(s4i.p((1.5, 0, 0))[0], a0[1] + 0.16, '3 cm', 1, 'middle', 26, False), ein='@Stützdreieck'),
                mit(T((a0[0] + a1[0]) / 2, a0[1] - 5 * 0.72 * math.sin(rad(18)) - 0.5, 'R − r = 2 cm', 1, 'middle', 26, False), ein='@Stützdreieck')]))
    # Szene 5: Pyramidenstumpf
    Ep, Fp = spitz(quad(8), 6, 0.5)
    sp = mitte_auf(Sicht(25, 20, k=0.62), Ep, (5, 5))
    pp = [sp.p(q) for q in Ep]
    s5 = sz('Der Pyramidenstumpf',
            'Beim Pyramidenstumpf geht es gleich: grosse Pyramide minus kleine. Die Formel: h durch drei, mal die '
            'Summe aus Grundfläche, Deckfläche und der Wurzel aus ihrem Produkt. Ein Beispiel mit den Flächen '
            'vierundsechzig und sechzehn Quadratzentimeter und der Höhe sechs Zentimeter: zwei mal die Summe aus '
            'vierundsechzig, zweiunddreissig und sechzehn. Das gibt zweihundertvierundzwanzig Kubikzentimeter.',
            f(r'V = \dfrac{\fc{h}}{3} \cdot \left(\fa{G_1} + \sqrt{\fa{G_1} \cdot \fa{G_2}} + \fa{G_2}\right)', 300, 44, '@Formel'),
            f(r'\sqrt{64 \cdot 16} = 32', 440, 44, '@zwei'),
            kette(r'V = \tfrac{6}{3} \cdot (64 + 32 + 16)\ \text{cm}^3', r' = 224\ \text{cm}^3', 560, 42, '@zwei', '@zweihundertvierundzwanzig'),
            graf(W, kbild(Ep, Fp, sp) + [
                S(sp.p((0, 0, 0)), sp.p((0, 0, 6)), 3, True, 5), hlinie(sp, 6),
                T(mittel(pp[0:2])[0] - 0.5, mittel(pp[0:2])[1] - 0.8, 'G₁ = 64 cm²', 1, 'middle', 28, False),
                T(mittel(pp[4:8])[0], max(q[1] for q in pp[4:8]) + 0.3, 'G₂ = 16 cm²', 1, 'middle', 28, False),
                T(max(q[0] for q in pp) + 0.25, (pp[1][1] + pp[5][1]) / 2, 'h = 6 cm', 3, 'start', 28, False)]))
    clip('stumpf', 9, 'Stümpfe: gross minus klein',
         'Ein Kegelstumpf als Differenz: Der Strahlensatz liefert die Höhe der abgeschnittenen Spitze, daraus das '
         'Volumen und die Formel. Die Mantellinie aus dem Stützdreieck gibt den Mantel. Zum Schluss der '
         'Pyramidenstumpf.',
         ['Kegelstumpf', 'Pyramidenstumpf', 'Strahlensatz', 'Volumen', 'Mantel', 'Ergänzungskegel'], [s1, s2, s3, s4, s5, JETZT_DU])


def clip_kontrolle_stumpf():
    # Frage 1: R = 6, r = 2, h = 8 → x = 4
    E, F = kegel(6, 8, 2 / 6)
    si = mitte_auf(Sicht(0, 18, k=0.5), kegel(6, 12)[0], (5, 5))
    pm, pS = si.p((0, 0, 8)), si.p((0, 0, 12))
    f1 = sz('Frage 1',
            'Die Spitze ist dem ganzen Kegel ähnlich: x verhält sich zu x plus acht wie zwei zu sechs. Daraus folgt: '
            'sechs x gleich zwei x plus sechzehn, also x gleich vier Zentimeter.',
            f(r'\dfrac{\fc{x}}{\fc{x} + 8} = \dfrac{2}{6}', 380, 50, 1.0),
            kette(r'6\fc{x} = 2\fc{x} + 16 \;\Longrightarrow\; \fc{x}', r' = 4\ \text{cm}', 520, 46, '@Daraus', '@also'),
            graf(W, kbild(E, F, si, glatt=True) + stumpfmasse(si, 6, 2, 8, 'R = 6 cm', 'r = 2 cm', 'h = 8 cm')
                 + ergaenzung(si, 2, 8, 4, ein=1.0) + [mit(T(pm[0] - 0.18, (pm[1] + pS[1]) / 2, 'x', 3, 'end', 34), ein=1.0)]))
    # Frage 2: R = 7, r = 4, h = 4 → m = 5
    E2, F2 = kegel(7, 4, 4 / 7)
    s2_ = mitte_auf(Sicht(0, 18, k=0.6), E2, (5, 5))
    a0, a1, a2 = s2_.p((4, 0, 0)), s2_.p((7, 0, 0)), s2_.p((4, 0, 4))
    f2 = sz('Frage 2',
            'Im Stützdreieck sind die Katheten die Höhe vier und die Differenz der Radien, sieben minus vier gleich '
            'drei Zentimeter. Die Mantellinie ist Wurzel aus sechzehn plus neun, also fünf Zentimeter.',
            kette(r'\fb{m} = \sqrt{4^2 + (7 - 4)^2}\ \text{cm}', r' = 5\ \text{cm}', 420, 46, 1.0, '@also'),
            graf(W, kbild(E2, F2, s2_, glatt=True) + stumpfmasse(s2_, 7, 4, 4, 'R = 7 cm', 'r = 4 cm', 'h = 4 cm') + [
                mit(V_([a0, a1, a2], 2, 0.30, dicke=0), ein=1.0), mit(S(a0, a2, 3, True, 4), ein=1.0), mit(S(a1, a2, 2, dicke=7), ein=1.0)]))
    # Frage 3: Pyramidenstumpf 36 / 9 / 5
    Ep, Fp = spitz(quad(6), 5, 0.5)
    sp = mitte_auf(Sicht(25, 20, k=0.78), Ep, (5, 5))
    pp = [sp.p(q) for q in Ep]
    f3 = sz('Frage 3',
            'In die Formel gehört auch die Wurzel aus dem Produkt der beiden Flächen: Wurzel aus sechsunddreissig mal '
            'neun ist achtzehn. Fünf Drittel mal die Summe aus sechsunddreissig, achtzehn und neun gibt hundertfünf '
            'Kubikzentimeter.',
            kette(r'\sqrt{36 \cdot 9}', r' = 18', 370, 46, 1.0, '@achtzehn'),
            kette(r'V = \tfrac{5}{3} \cdot (36 + 18 + 9)\ \text{cm}^3', r' = 105\ \text{cm}^3', 490, 44, '@Fünf', '@hundertfünf'),
            graf(W, kbild(Ep, Fp, sp) + [
                S(sp.p((0, 0, 0)), sp.p((0, 0, 5)), 3, True, 5), hlinie(sp, 5),
                T(mittel(pp[0:2])[0] - 0.5, mittel(pp[0:2])[1] - 0.8, 'G₁ = 36 cm²', 1, 'middle', 28, False),
                T(mittel(pp[4:8])[0], max(q[1] for q in pp[4:8]) + 0.3, 'G₂ = 9 cm²', 1, 'middle', 28, False),
                T(max(q[0] for q in pp) + 0.25, (pp[1][1] + pp[5][1]) / 2, 'h = 5 cm', 3, 'start', 28, False)]))
    f4 = sz('Frage 4',
            'Setzt du für klein r die Zahl null ein, so fallen zwei Summanden weg. Es bleibt Pi mal h durch drei mal '
            'gross R Quadrat: die Formel des Kegels. Der Stumpf ohne Deckfläche ist der ganze Kegel.',
            f(r'V = \dfrac{\pi \fc{h}}{3} \cdot \left(\fa{R}^2 + \fa{R} \cdot 0 + 0^2\right)', 380, 44, 1.0),
            f(r'V = \tfrac{1}{3} \cdot \pi \fa{R}^2 \cdot \fc{h}', 520, 54, '@bleibt'))
    # Frage 5: R = 8, r = 2, m = 10 → M = 100π
    E5, F5 = kegel(8, 8, 2 / 8)
    s5 = mitte_auf(Sicht(0, 18, k=0.5), E5, (5, 5))
    f5 = sz('Frage 5',
            'Der Mantel ist Pi mal die Summe der Radien mal die Mantellinie: Pi mal zehn mal zehn gleich hundert Pi, '
            'rund dreihundertvierzehn Komma eins sechs Quadratzentimeter.',
            f(r'\fb{M} = \pi \cdot (\fa{R} + \fa{r}) \cdot \fb{m}', 370, 50, 1.0),
            kette(r'\fb{M} = \pi \cdot 10 \cdot 10\ \text{cm}^2 = 100\pi\ \text{cm}^2', r' \approx 314.16\ \text{cm}^2', 490, 38, '@zehn', '@rund'),
            graf(W, kbild(E5, F5, s5, glatt=True) + stumpfmasse(s5, 8, 2, 8, 'R = 8 cm', 'r = 2 cm', None, 'm = 10 cm', mlinie=True)))
    fragen = [
        wahl('Frage 1', 'Wie hoch ist die Spitze, die diesem Stumpf fehlt?', ['4 cm', '2.67 cm', '24 cm'], 0,
             {0: 'Ja.', 1: 'Vergleiche mit der ganzen Höhe, nicht mit h.', 2: 'Das Verhältnis steht verkehrt.'},
             'Wie hoch ist die Spitze, die diesem Kegelstumpf fehlt?',
             {1: 'Vergleiche die Höhe der Spitze mit der ganzen Höhe, nicht mit der Höhe des Stumpfs.', 2: 'Das Verhältnis der Radien steht verkehrt herum.'}),
        wahl('Frage 2', 'Bestimme die Mantellinie dieses Kegelstumpfs.', ['5 cm', '8.06 cm', '11.70 cm'], 0,
             {0: 'Ja.', 1: 'Nur die Differenz der Radien zählt.', 2: 'Differenz, nicht Summe.'},
             'Bestimme die Mantellinie dieses Kegelstumpfs.',
             {1: 'Ins Stützdreieck gehört nur die Differenz der Radien.', 2: 'Ins Stützdreieck gehört die Differenz der Radien, nicht ihre Summe.'}),
        wahl('Frage 3', 'Das Volumen dieses Pyramidenstumpfs misst …', ['105 cm³', '112.5 cm³', '75 cm³'], 0,
             {0: 'Ja.', 1: 'Der Mittelwert gibt zu viel.', 2: 'Ein Summand fehlt.'},
             'Wie gross ist das Volumen dieses Pyramidenstumpfs?',
             {1: 'Der Mittelwert der beiden Flächen gibt zu viel.', 2: 'In der Klammer fehlt ein Summand.'}),
        wahl('Frage 4', 'In der Formel des Kegelstumpfs wird r = 0 gesetzt. Es entsteht die Formel für …', ['den Kegel', 'den Zylinder', 'nichts: V = 0'], 0,
             {0: 'Ja.', 1: 'Der Zylinder hat r = R.', 2: 'Ein Summand bleibt.'},
             'In der Formel des Kegelstumpfs wird für den oberen Radius die Zahl null eingesetzt. Welche Formel entsteht?',
             {1: 'Beim Zylinder sind beide Radien gleich.', 2: 'Ein Summand bleibt stehen.'}),
        wahl('Frage 5', 'Wie gross ist der Mantel dieses Kegelstumpfs?', ['314.16 cm²', '188.50 cm²', '628.32 cm²'], 0,
             {0: 'Ja.', 1: 'Summe der Radien, nicht Differenz.', 2: 'Der Faktor 2 ist zu viel.'},
             'Wie gross ist der Mantel dieses Kegelstumpfs?',
             {1: 'Im Mantel steht die Summe der Radien, nicht ihre Differenz.', 2: 'Der Faktor zwei ist zu viel.'}),
    ]
    clip('kontrolle-stumpf', 10, 'Kontrolle: Pyramidenstumpf und Kegelstumpf',
         'Fünf Fragen zu den Stümpfen: Höhe der fehlenden Spitze mit dem Strahlensatz, Mantellinie, Volumen eines '
         'Pyramidenstumpfs, der Sonderfall r = 0, Mantel des Kegelstumpfs.',
         ['Kegelstumpf', 'Pyramidenstumpf', 'Strahlensatz', 'Mantellinie', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


CLIPS = [clip_pyramide, clip_kontrolle_pyramide, clip_drittel, clip_kontrolle_drittel, clip_kegel, clip_kontrolle_kegel,
         clip_aehnlichkeit, clip_kontrolle_aehnlichkeit, clip_stumpf, clip_kontrolle_stumpf]

if __name__ == '__main__':
    for c in CLIPS:
        c()
    if FEHLT and WZ:
        print('Anker ohne gemessenes Wort (geschätzt):')
        for x in FEHLT:
            print('  ', x)
    if os.environ.get('ANKER'):
        for x in ANKER:
            print(x)
