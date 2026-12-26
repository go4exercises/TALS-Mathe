"""Erzeugt die zehn Drehbücher des Leitprogramms Prismen und Zylinder (SP 4.2a, 26.12.2026).

  python3 scripts/lp/prismen-zylinder/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-2a-lp-…). Nach der Vertonung den Sprechertext nicht mehr ändern.

Die Helfer bis `clip` stammen aus dem Leitprogramm Geometrie-Grundlagen (scripts/lp/geometrie-grundlagen/clips.py):
Rechnung und Notizen links (x 150), die Figur rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren",
"achsen": false, ohne Karo.

Raumbilder: Jeder Körper wird in raum.py projiziert (senkrechte Parallelprojektion), verdeckte Kanten gestrichelt und
dünner. Bewegung: Die Deckfläche wird hochgeschoben (`bewegung` der Eckpunkte — eine Verschiebung ist linear), das Netz
klappt auf und der Mantel rollt ab (`klappen`: Stützpunkte alle 0.05 s aus raum.netz), der Münzstapel wird geschert
(jede Münze wird verschoben).

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (bei Fragen
ohne Bild nichts); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Grundfläche und Deckfläche (G), die Kanten des Körpers        \\fa{…}
  2 orange = Mantel (M), Umfang (U), Seitenkante und Mantellinie (s)       \\fb{…}
  3 grün   = die Höhe h                                                    \\fc{…}
  4 rot    = Fehler                                                        \\fd{…}
  5 Tinte  = neutral (Beschriftung, Hilfslinien)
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
PRAEFIX = 's4-2a-lp-'
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
FEHLT = []
KLICKPUNKTE = {}   # Clip → [[Name, x, y, erwartet]]: Tipps, die klick.mjs im Leitprogramm setzt (ok, fall<k>, falsch)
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
         'schlagworte': schlag, 'themenbereich': 'Stereometrie · Prismen und Zylinder',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-2a'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-26',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Prismen und Zylinder sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms prismen-zylinder; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')





sys.path.insert(0, HIER)
from raum import Sicht, prisma, vieleck, sichtbar, kanten, netz, netzsicht   # noqa: E402

FALSCH = 'Nicht ganz. Grün siehst du die gesuchte Stelle.'
W = dict(geo(0, 0, 10), raster=False)


# ---------------------------------------------------------------- Raumbilder
def mitte_auf(sicht, punkte, ziel=(5, 5)):
    """Verschiebt die Sicht so, dass die Mitte des Bildrahmens der Raumpunkte auf `ziel` liegt."""
    sicht.ox = sicht.oy = 0.0
    q = [sicht.p(P) for P in punkte]
    sicht.ox = ziel[0] - (min(x for x, _ in q) + max(x for x, _ in q)) / 2
    sicht.oy = ziel[1] - (min(y for _, y in q) + max(y for _, y in q)) / 2
    return sicht


def koerper(E, F, si, glatt=False, fg=0.20, fm=0.10, mantel=1, kante=1, deckel=True, ein=None, aus=None, dick=4):
    """Figuren eines konvexen Prismas mit den Ecken E (F[0] Boden, F[1] Deckel, F[2:] Seitenflächen): sichtbare Flächen
    getönt (Deckel blau, Mantel in der Farbe `mantel`), verdeckte Kanten gestrichelt und dünn, sichtbare voll.
    glatt (Zylinder): der sichtbare Mantel als eine Fläche, Seitenkanten nur am Umriss."""
    vis = sichtbar(E, F, si)
    n_ = len(F) - 2
    figs = []
    p = lambda i: si.p(E[i])
    if glatt:
        sichtb = [i for i in range(n_) if vis[2 + i]]
        start = next(i for i in sichtb if (i - 1) % n_ not in sichtb)
        lauf = [(start + j) % n_ for j in range(len(sichtb))]
        unten = [p(i) for i in lauf] + [p((lauf[-1] + 1) % n_)]
        oben = [p(n_ + i) for i in lauf] + [p(n_ + (lauf[-1] + 1) % n_)]
        figs.append(V_(unten + oben[::-1], mantel, fm, dicke=dick))
        verd = [i for i in range(n_) if not vis[2 + i]]
        for j, i in enumerate(verd):          # verdeckter Teil des unteren Randes: jede zweite Kante als Strich
            if j % 2 == 0:
                figs.append(S(p(i), p((i + 1) % n_), kante, dicke=2))
    else:
        for fi in range(2, len(F)):
            if vis[fi]:
                figs.append(V_([p(i) for i in F[fi]], mantel, fm, dicke=0))
        for i, j, s_, u in kanten(E, F, si):
            if not s_:
                figs.append(S(p(i), p(j), kante, True, 2))
    for fi in (0, 1):
        if vis[fi] and (deckel or glatt):
            figs.append(V_([p(i) for i in F[fi]], 1, fg if deckel else 0, dicke=dick if glatt else 0))
    if not glatt:
        for i, j, s_, u in kanten(E, F, si):
            if s_:
                figs.append(S(p(i), p(j), kante, dicke=dick))
    for fgr in figs:
        if ein is not None:
            fgr['ein'] = ein
        if aus is not None:
            fgr['aus'] = aus
    return figs


def V_(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def klappen(G, h, az, el, k, wort, dauer, deckel=True, boden=True, glatt=False, t0=0.0, t1=1.0, ziel=(5, 5)):
    """Das Netz des geraden Prismas über G klappt ab dem Wort `wort` in `dauer` Sekunden von t0 nach t1 auf (0 = Körper,
    1 = flach). Liefert die Figuren: Mantel orange, Boden und Deckel blau. glatt: der Mantel als ein Streifen."""
    schritte = max(1, int(round(dauer / 0.05)))
    bilder = []
    for i in range(schritte + 1):
        t = t0 + (t1 - t0) * weich(i / schritte)
        fl = netz(G, h, t, deckel, boden)
        si = netzsicht(az, el, t, k=k)
        mitte_auf(si, [P for _, pk in fl for P in pk], ziel)
        bilder.append([[art, [r3(si.p(P)) for P in pk]] for art, pk in fl])
    n = len(G)
    rechts = (n - 1) // 2 + (n - 1) % 2
    def zeit(i):
        if isinstance(wort, (int, float)):
            return round(wort + i * dauer / schritte, 3)
        return '%s+%.2f' % (wort, i * dauer / schritte)
    figs = []
    def bewegt(farbe, fu, punkte_je_bild, dicke=3):
        fg = dict(art='vieleck', punkte=punkte_je_bild[0], farbe=farbe, fuellung=fu, dicke=dicke)
        if schritte > 1 or punkte_je_bild[0] != punkte_je_bild[-1]:
            fg['bewegung'] = [[zeit(i), {'punkte': punkte_je_bild[i]}] for i in range(schritte + 1)]
        return fg
    lids = [j for j, (art, _) in enumerate(bilder[0]) if art != 'seite']
    for j in lids:
        figs.append(bewegt(1, 0.20, [b[j][1] for b in bilder]))
    if glatt:
        # Streifen: Fläche 0, dann die rechten 1 … rechts, links die Flächen rechts+1 … n−1 (in der Reihenfolge von netz)
        def streifen(b):
            seiten = [pk for art, pk in b if art == 'seite']
            re_, li = seiten[1:rechts + 1], seiten[rechts + 1:]
            folge = li[::-1] + [seiten[0]] + re_
            unten = [folge[0][0]] + [q[1] for q in folge]
            oben = [folge[0][3]] + [q[2] for q in folge]
            return unten + oben[::-1]
        figs.append(bewegt(2, 0.16, [streifen(b) for b in bilder]))
    else:
        for j, (art, _) in enumerate(bilder[0]):
            if art == 'seite':
                figs.append(bewegt(2, 0.16, [b[j][1] for b in bilder]))
    return figs, bilder[-1]


def ellipse(si, m, r, n_=48):
    return [si.p((m[0] + r * math.cos(2 * math.pi * i / n_), m[1] + r * math.sin(2 * math.pi * i / n_), m[2])) for i in range(n_)]


def scheibe(si, m, r, d, n_=48):
    """Umriss einer flachen Scheibe (gerader Zylinder der Dicke d) mit der Bodenmitte m: vordere Hälfte des unteren
    Randes von links nach rechts, dann die hintere Hälfte des oberen Randes von rechts nach links."""
    w0 = rad(si.az) + math.pi                 # linker Umrisspunkt (Richtung −rx)
    h_ = n_ // 2
    unten = [si.p((m[0] + r * math.cos(w0 + math.pi * i / h_), m[1] + r * math.sin(w0 + math.pi * i / h_), m[2])) for i in range(h_ + 1)]
    oben = [si.p((m[0] + r * math.cos(w0 + math.pi + math.pi * i / h_), m[1] + r * math.sin(w0 + math.pi + math.pi * i / h_), m[2] + d))
            for i in range(h_ + 1)]
    return unten + oben


def masslinie(a, b, text, farbe=5, ab=(0, -0.45), g=28, **kw):
    """Beschriftung in der Mitte der Strecke ab, um `ab` versetzt (Fenstereinheiten)."""
    return T((a[0] + b[0]) / 2 + ab[0], (a[1] + b[1]) / 2 + ab[1], text, farbe, 'middle', g, False, **kw)


def liegend(G, L):
    """Liegendes Prisma: das Vieleck G steht senkrecht (in der y-z-Ebene), der Körper ist L lang (in x-Richtung)."""
    E, F = prisma(G, L)
    return [(z, x, y) for x, y, z in E], F


def wachsen(G, h, si, wort, dauer, v=(0.0, 0.0), fg=0.20):
    """Der Körper entsteht: Die Grundfläche wird ab `wort` in `dauer` Sekunden um h nach oben geschoben (eine
    Verschiebung, im Bild linear). Verdeckte Kanten gestrichelt (Sichtbarkeit des fertigen Körpers)."""
    E, F = prisma(G, h, v)
    n_ = len(G)
    p = lambda i: r3(si.p(E[i]))
    t1 = '%s+%.2f' % (wort, dauer)
    figs = []
    for i, j, s_, u in kanten(E, F, si):
        if i < n_ and j < n_:                                  # Kanten der Grundfläche
            figs.append(S(p(i), p(j), 1, not s_, 4 if s_ else 2))
    for i, j, s_, u in kanten(E, F, si):
        if i < n_ <= j:                                        # Seitenkanten wachsen
            figs.append(dict(S(p(i), p(i), 1, not s_, 4 if s_ else 2), bewegung=[[wort, {}], [t1, {'bis': p(j)}]]))
    unten = [p(i) for i in range(n_)]
    oben = [p(n_ + i) for i in range(n_)]
    figs.append(dict(art='vieleck', punkte=unten, farbe=1, fuellung=fg, dicke=4,
                     bewegung=[[wort, {}], [t1, {'punkte': oben}]]))
    return figs, E, F


def mittel(pkte):
    return (sum(q[0] for q in pkte) / len(pkte), sum(q[1] for q in pkte) / len(pkte))


# ================================================================ Kapitel 1: Prisma, Netz, Mantel, Oberfläche
def clip_prisma():
    a, h = 6, 10
    G = vieleck(3, a)
    # Szene 1: der Körper entsteht
    si = mitte_auf(Sicht(50, 22, k=0.6), prisma(G, h)[0], (5, 4.9))
    w, E, F = wachsen(G, h, si, '@senkrecht', 2.6)
    P = [si.p(q) for q in E]
    vis = sichtbar(E, F, si)
    seiten = [mit(V_([P[i] for i in F[fi]], 2, 0.16, dicke=0), ein='@stehen+0.4') for fi in range(2, 5) if vis[fi]]
    s1 = sz('Ein Prisma entsteht',
            'Ein gleichseitiges Dreieck mit sechs Zentimeter Seitenlänge liegt auf dem Tisch. Schiebst du es senkrecht '
            'nach oben, zehn Zentimeter weit, so entsteht ein Körper: ein gerades Prisma. Unten liegt die Grundfläche, '
            'oben die gleich grosse Deckfläche. Dazwischen stehen die Seitenflächen. Beim geraden Prisma sind es '
            'Rechtecke, zusammen bilden sie den Mantel.',
            n('gerades Prisma', 270, 'blau', 56, ein='@gerades'),
            f(r'\fa{\text{Grundfläche } G}', 390, 50, '@Grundfläche'),
            f(r'\fc{\text{Höhe } h = 10\ \text{cm}}', 480, 50, '@zehn'),
            f(r'\fb{\text{Mantel } M}', 570, 50, '@Mantel'),
            n('Seitenflächen: Rechtecke', 680, 'orange', 40, ein='@Rechtecke'),
            graf(W, w + seiten + [
                T(mittel(P[:2])[0] - 0.9, mittel(P[:2])[1] - 0.55, '6 cm', 1, 'middle', 28, False),
                mit(S(P[1], P[4], 3, dicke=6), ein='@senkrecht+2.7'),      # erst, wenn das Prisma fertig gewachsen ist
                mit(T(P[1][0] + 0.25, (P[1][1] + P[4][1]) / 2, 'h', 3, 'start', 34), ein='@senkrecht+2.7'),
                mit(T(mittel(P[3:6])[0], mittel(P[3:6])[1] - 0.12, 'Deckfläche', 1, 'middle', 24, False), ein='@Deckfläche'),
            ]))
    # Szene 2: das Netz klappt auf
    k2 = 0.40
    nf, ende = klappen(G, h, 50, 22, k2, '@klappst', 3.4, ziel=(5, 5))
    seit = [pk for art, pk in ende if art == 'seite']
    xs = [q[0] for pk in seit for q in pk]
    ys = [q[1] for pk in seit for q in pk]
    xl, xr, yu, yo = min(xs), max(xs), min(ys), max(ys)
    s2 = sz('Das Netz',
            'Schneidest du das Prisma entlang einiger Kanten auf und klappst es flach, so entsteht sein Netz. Die drei '
            'Seitenflächen liegen nebeneinander und bilden ein einziges Rechteck. Seine Breite ist der Umfang der '
            'Grundfläche, dreimal sechs gleich achtzehn Zentimeter. Seine Höhe ist die Höhe des Prismas. Der Mantel '
            'misst darum Umfang mal Höhe: achtzehn mal zehn gleich hundertachtzig Quadratzentimeter.',
            n('Netz: alle Flächen|in einer Ebene', 270, 'blau', 46, ein='@Netz'),
            f(r'\fb{U} = 3 \cdot 6\ \text{cm} = 18\ \text{cm}', 440, 48, '@Grundfläche+0.9'),
            f(r'\fb{M} = \fb{U} \cdot \fc{h}', 540, 56, '@Umfang#2'),
            kette(r'\fb{M} = 18 \cdot 10\ \text{cm}^2', r' = 180\ \text{cm}^2', 640, 48, '@achtzehn#2', '@hundertachtzig'),
            graf(W, nf + [
                mit(S((xl, yu - 0.35), (xr, yu - 0.35), 2, dicke=5), ein='@Breite'),
                mit(T((xl + xr) / 2 + 2.0, yu - 0.95, 'U = 18 cm', 2, 'middle', 28, False), ein='@Grundfläche+0.9'),
                mit(S((xr + 0.35, yu), (xr + 0.35, yo), 3, dicke=5), ein='@Höhe'),
                mit(T(xr + 0.55, (yu + yo) / 2, 'h', 3, 'start', 34), ein='@Höhe'),
            ]))
    # Szene 3: die Oberfläche (das fertige Netz steht)
    fest, _ = klappen(G, h, 50, 22, k2, 0, 0.05, t0=1.0, t1=1.0, ziel=(5, 5))
    s3 = sz('Die Oberfläche',
            'Zur Oberfläche gehören alle Flächen des Netzes: der Mantel und dazu Grundfläche und Deckfläche. Das '
            'gleichseitige Dreieck hat den Flächeninhalt fünfzehn Komma fünf neun Quadratzentimeter. Die Oberfläche '
            'ist zweimal die Grundfläche plus der Mantel, hier rund zweihundertelf Komma eins acht Quadratzentimeter.',
            f(r'O = 2 \cdot \fa{G} + \fb{M}', 280, 60, '@ist'),
            f(r'\fa{G} \approx 15.59\ \text{cm}^2', 400, 48, '@fünfzehn'),
            f(r'\fb{M} = 180\ \text{cm}^2', 490, 48, '@Mantel#2'),
            f(r'O \approx 2 \cdot 15.59 + 180 \approx 211.18\ \text{cm}^2', 610, 46, '@Mantel#2+0.7'),
            graf(W, fest + [
                T((xl + xr) / 2, (yu + yo) / 2, 'M', 2, 'middle', 40),
                mit(T((xl + xr) / 2, yo + 0.75, 'G', 1, 'middle', 34), ein='@Grundfläche'),
                mit(T((xl + xr) / 2, yu - 0.85, 'G', 1, 'middle', 34), ein='@Grundfläche'),
            ]))
    # Szene 4: der Quader ist auch ein Prisma
    Gq = [(-2, -1.5), (2, -1.5), (2, 1.5), (-2, 1.5)]
    sq = mitte_auf(Sicht(30, 24, k=1.25), prisma(Gq, 2)[0], (5, 5.2))
    Eq, Fq = prisma(Gq, 2)
    Q = [sq.p(q) for q in Eq]
    s4 = sz('Der Quader',
            'Auch der Quader ist ein gerades Prisma: Seine Grundfläche ist ein Rechteck. Mit den Kanten vier, drei und '
            'zwei Zentimeter hat die Grundfläche den Umfang vierzehn Zentimeter. Der Mantel misst vierzehn mal zwei '
            'gleich achtundzwanzig, die Oberfläche zweimal zwölf plus achtundzwanzig, also zweiundfünfzig '
            'Quadratzentimeter.',
            n('Quader: Prisma mit|einem Rechteck als Grundfläche', 270, 'blau', 44, ein='@Rechteck'),
            f(r'\fb{U} = 2 \cdot (4 + 3)\ \text{cm} = 14\ \text{cm}', 440, 46, '@Umfang'),
            kette(r'\fb{M} = 14 \cdot 2\ \text{cm}^2', r' = 28\ \text{cm}^2', 530, 46, '@Mantel', '@achtundzwanzig'),
            kette(r'O = 2 \cdot \fa{12} + \fb{28}', r' = 52\ \text{cm}^2', 620, 46, '@Oberfläche', '@zweiundfünfzig'),
            graf(W, koerper(Eq, Fq, sq, mantel=2, fm=0.14) + [
                T(mittel(Q[0:2])[0] - 0.1, mittel(Q[0:2])[1] - 0.5, '4 cm', 5, 'middle', 28, False),
                T(mittel(Q[1:3])[0] + 0.75, mittel(Q[1:3])[1] - 0.3, '3 cm', 5, 'middle', 28, False),
                T(Q[0][0] - 0.2, (Q[0][1] + Q[4][1]) / 2, '2 cm', 3, 'end', 28, False),
            ]))
    clip('prisma', 1, 'Das gerade Prisma: Netz, Mantel und Oberfläche',
         'Ein gleichseitiges Dreieck wird senkrecht nach oben geschoben und überstreicht ein gerades Prisma. Das Netz '
         'klappt auf: Die Seitenflächen bilden ein Rechteck mit dem Umfang als Breite. Daraus folgen M = U · h und '
         'O = 2G + M, gezeigt auch am Quader.',
         ['Prisma', 'Netz', 'Mantel', 'Oberfläche', 'Grundfläche', 'Quader'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_prisma():
    # Frage 1: fünfseitiges Prisma — Bild erst zur Auflösung
    G5 = vieleck(5, 3)
    s5 = mitte_auf(Sicht(20, 24, k=0.95), prisma(G5, 5)[0], (5, 5))
    E5, F5 = prisma(G5, 5)
    f1 = sz('Frage 1',
            'Das Prisma hat fünf Seitenflächen, eine über jeder Seite des Fünfecks. Dazu kommen Grundfläche und '
            'Deckfläche. Das sind zusammen sieben Flächen.',
            f(r'\fb{5} \text{ Seitenflächen} + \fa{2} = 7 \text{ Flächen}', 420, 48, 1.0),
            graf(W, [mit(x, ein=1.0) for x in koerper(E5, F5, s5, mantel=2, fm=0.14)]))
    # Frage 2: liegendes Dachprisma
    Gd = [(-2, 0), (2, 0), (0, 2)]
    Ed, Fd = liegend(Gd, 9)
    sd = mitte_auf(Sicht(-52, 20, k=0.78), Ed, (5, 5))
    D = [sd.p(q) for q in Ed]
    dach = koerper(Ed, Fd, sd, fg=0.10)
    la, lb = next((i, j) for i, j, s_, u in kanten(Ed, Fd, sd) if s_ and (i, j) in ((0, 3), (1, 4)))   # sichtbare untere Längskante          # alle Flächen gleich getönt: Das Fragebild verrät die Grundfläche nicht
    f2 = sz('Frage 2',
            'Die Grundfläche eines Prismas muss nicht unten liegen. Hier sind die beiden Giebeldreiecke Grundfläche '
            'und Deckfläche, denn sie sind gleich und parallel. Die Höhe des Prismas ist ihr Abstand, also die '
            'Länge des Dachs: neun Meter.',
            f(r'\fa{\text{Grundfläche: Giebeldreieck}}', 360, 44, 1.0),
            f(r'\fc{h = 9\ \text{m}}', 470, 56, '@Abstand'),
            graf(W, dach + [
                T(mittel(D[0:2])[0] - 0.15, mittel(D[0:2])[1] - 0.5, '4 m', 5, 'middle', 28, False),
                S(mittel(D[0:2]), D[2], 5, True, 2),
                T(mittel(D[0:2])[0] + 0.12, (mittel(D[0:2])[1] + D[2][1]) / 2 - 0.1, '2 m', 5, 'start', 26, False),
                T((D[la][0] + D[lb][0]) / 2 + 0.4, (D[la][1] + D[lb][1]) / 2 - 0.45, '9 m', 5, 'middle', 28, False),
                mit(V_(D[0:3], 1, 0.28, dicke=5), ein=1.0),
                mit(S(D[la], D[lb], 3, dicke=7), ein='@Abstand'),
            ]))
    # Frage 3: Mantel eines Quaders
    Gr = [(-2.25, -1.25), (2.25, -1.25), (2.25, 1.25), (-2.25, 1.25)]
    Er, Fr = prisma(Gr, 5)
    sr = mitte_auf(Sicht(32, 22, k=0.95), Er, (5, 5))
    Rp = [sr.p(q) for q in Er]
    f3 = sz('Frage 3',
            'Der Mantel ist Umfang mal Höhe. Der Umfang des Rechtecks ist zweimal vier Komma fünf plus zweimal zwei '
            'Komma fünf, also vierzehn Zentimeter. Mal fünf gibt siebzig Quadratzentimeter. Grundfläche mal Höhe '
            'wäre das Volumen.',
            f(r'\fb{U} = 2 \cdot (4.5 + 2.5)\ \text{cm} = 14\ \text{cm}', 400, 44, '@Umfang#2'),
            kette(r'\fb{M} = \fb{U} \cdot \fc{h} = 14 \cdot 5\ \text{cm}^2', r' = 70\ \text{cm}^2', 500, 44, '@Mal#2', '@siebzig'),
            graf(W, koerper(Er, Fr, sr) + [
                T(mittel(Rp[0:2])[0] - 0.1, mittel(Rp[0:2])[1] - 0.5, '4.5 cm', 5, 'middle', 28, False),
                T(mittel(Rp[1:3])[0] + 0.85, mittel(Rp[1:3])[1] - 0.3, '2.5 cm', 5, 'middle', 28, False),
                T(Rp[0][0] - 0.2, (Rp[0][1] + Rp[4][1]) / 2, '5 cm', 5, 'end', 28, False),
            ] + [mit(V_([Rp[i] for i in Fr[fi]], 2, 0.22, dicke=0), ein=1.0) for fi in range(2, 6) if sichtbar(Er, Fr, sr)[fi]]))
    # Frage 4: Oberfläche, rechtwinkliges Dreieck 3-4-5, h = 4
    Gt = [(0, 0), (4, 0), (0, 3)]
    Et, Ft = prisma(Gt, 4)
    st = mitte_auf(Sicht(-28, 26, k=1.0), Et, (5, 5))
    Tp = [st.p(q) for q in Et]
    f4 = sz('Frage 4',
            'Die Grundfläche ist ein rechtwinkliges Dreieck: drei mal vier durch zwei gleich sechs Quadratzentimeter. '
            'Der Umfang ist drei plus vier plus fünf gleich zwölf Zentimeter, der Mantel zwölf mal vier gleich '
            'achtundvierzig. Die Oberfläche ist zweimal sechs plus achtundvierzig, also sechzig Quadratzentimeter.',
            f(r'\fa{G} = \tfrac{1}{2} \cdot 3 \cdot 4\ \text{cm}^2 = 6\ \text{cm}^2', 330, 42, 1.0),
            f(r'\fb{M} = (3 + 4 + 5) \cdot 4\ \text{cm}^2 = 48\ \text{cm}^2', 430, 42, '@Umfang'),
            kette(r'O = 2 \cdot \fa{6} + \fb{48}', r' = 60\ \text{cm}^2', 540, 46, '@Oberfläche', '@sechzig'),
            graf(W, koerper(Et, Ft, st) + [
                T(mittel(Tp[0:2])[0], mittel(Tp[0:2])[1] - 0.5, '4 cm', 5, 'middle', 28, False),
                T(mittel([Tp[3], Tp[5]])[0] - 0.55, mittel([Tp[3], Tp[5]])[1] + 0.25, '3 cm', 5, 'middle', 28, False),
                T(mittel([Tp[4], Tp[5]])[0] + 0.55, mittel([Tp[4], Tp[5]])[1] + 0.3, '5 cm', 5, 'middle', 28, False),
                T(Tp[1][0] + 0.2, (Tp[1][1] + Tp[4][1]) / 2, '4 cm', 5, 'start', 28, False),
                RW(Tp[3], richtung(Tp[3], Tp[4]), richtung(Tp[3], Tp[5])),
            ]))
    # Frage 5: ohne Bild
    f5 = sz('Frage 5',
            'Bei jedem geraden Prisma lassen sich die Seitenflächen zu einem einzigen Rechteck abwickeln. Seine '
            'Breite ist der Umfang der Grundfläche, seine Höhe die Höhe des Prismas. Die Form der Grundfläche spielt '
            'keine Rolle.',
            f(r'\fb{M} = \fb{U} \cdot \fc{h}', 380, 64, 1.0),
            n('gilt für jedes gerade Prisma', 500, 'blau', 46, ein='@Form'))
    fragen = [
        wahl('Frage 1', 'Ein Prisma hat ein Fünfeck als Grundfläche. Wie viele Flächen hat es?', ['7', '5', '10'], 0,
             {0: 'Ja.', 1: 'Das sind nur die Seitenflächen.', 2: 'Das sind die Ecken.'},
             'Ein Prisma hat ein Fünfeck als Grundfläche. Wie viele Flächen hat es insgesamt?',
             {1: 'Das sind nur die Seitenflächen.', 2: 'Zehn ist die Zahl der Ecken.'}),
        wahl('Frage 2', 'Das Dach ist ein liegendes Prisma. Wie gross ist seine Höhe h?', ['9 m', '2 m', '4 m'], 0,
             {0: 'Ja.', 1: 'Das ist die Höhe des Giebeldreiecks.', 2: 'Das ist eine Seite der Grundfläche.'},
             'Das Dach ist ein liegendes Prisma. Wie gross ist die Höhe h des Prismas?',
             {1: 'Das ist die Höhe des Giebeldreiecks.', 2: 'Das ist eine Seite der Grundfläche.'}),
        wahl('Frage 3', 'Wie gross ist der Mantel dieses Quaders?', ['70 cm²', '56.25 cm²', '35 cm²'], 0,
             {0: 'Ja.', 1: 'Das ist G · h, nicht U · h.', 2: 'Der Umfang hat vier Seiten.'},
             'Wie gross ist der Mantel dieses Quaders?',
             {1: 'Das ist Grundfläche mal Höhe, nicht Umfang mal Höhe.', 2: 'Der Umfang hat vier Seiten, nicht zwei.'}),
        wahl('Frage 4', 'Die Oberfläche dieses Prismas misst …', ['60 cm²', '48 cm²', '54 cm²'], 0,
             {0: 'Ja.', 1: 'Das ist nur der Mantel.', 2: 'Zähl die Flächen nach.'},
             'Wie gross ist die Oberfläche dieses Prismas?',
             {1: 'Das ist nur der Mantel.', 2: 'Zähl nach, welche Flächen zur Oberfläche gehören.'}),
        wahl('Frage 5', 'Für welche Prismen gilt M = U · h?', ['für jedes gerade Prisma', 'nur für Quader', 'nur für regelmässige Grundflächen'], 0,
             {0: 'Ja.', 1: 'Auch ein Dreieck lässt sich abwickeln.', 2: 'Die Form spielt keine Rolle.'},
             'Für welche Prismen gilt: Mantel gleich Umfang mal Höhe?',
             {1: 'Auch ein Prisma mit einem Dreieck lässt sich abwickeln.', 2: 'Die Form der Grundfläche spielt keine Rolle.'}),
    ]
    clip('kontrolle-prisma', 2, 'Kontrolle: Prisma, Mantel und Oberfläche',
         'Fünf Fragen zum geraden Prisma: Flächen zählen, die Höhe eines liegenden Prismas erkennen, Mantel und '
         'Oberfläche berechnen.',
         ['Prisma', 'Mantel', 'Oberfläche', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 2: Volumen = Grundfläche mal Höhe
def zyl(r, h, v=(0.0, 0.0), N=48, z0=0.0):
    return prisma(vieleck(N, r=r), h, v, z0)


def lbl(P, i, j, text, dx=0.0, dy=-0.5, farbe=5, g=28, **kw):
    """Beschriftung an der Mitte der Kante P[i]P[j], um (dx, dy) versetzt."""
    m = mittel([P[i], P[j]])
    return T(m[0] + dx, m[1] + dy, text, farbe, 'middle', g, False, **kw)


def schichtlinien(si, a0, a1, b0, b1, z, oben=True, vorn=True, rechts=True, d=1.0, farbe=1, **kw):
    """Karolinien einer 1-cm-Schicht eines Quaders [a0, a1] × [b0, b1], Oberkante z: auf der Deckfläche und als
    senkrechte Striche auf der vorderen (y = b0) und der rechten (x = a1) Seitenfläche."""
    L = []
    nx, ny = int(round((a1 - a0) / d)), int(round((b1 - b0) / d))
    for i in range(1, nx):
        x = a0 + i * d
        if oben:
            L.append(S(si.p((x, b0, z)), si.p((x, b1, z)), farbe, dicke=2, **kw))
        if vorn:
            L.append(S(si.p((x, b0, z - d)), si.p((x, b0, z)), farbe, dicke=2, **kw))
    for j in range(1, ny):
        y = b0 + j * d
        if oben:
            L.append(S(si.p((a0, y, z)), si.p((a1, y, z)), farbe, dicke=2, **kw))
        if rechts:
            L.append(S(si.p((a1, y, z - d)), si.p((a1, y, z)), farbe, dicke=2, **kw))
    return L


def clip_volumen():
    # Szene 1: Schichten im Quader 4 × 3 × 2
    Gq = [(-2, -1.5), (2, -1.5), (2, 1.5), (-2, 1.5)]
    si = mitte_auf(Sicht(30, 24, k=1.25), prisma(Gq, 2)[0], (5, 5.0))
    E1, F1 = prisma(Gq, 1)
    E2, F2 = prisma(Gq, 1, z0=1)
    P = [si.p(q) for q in E1]
    P2 = [si.p(q) for q in E2]
    s1 = sz('Schicht um Schicht',
            'Die Grundfläche dieses Quaders misst vier mal drei Zentimeter. Darauf liegen Würfel von einem '
            'Kubikzentimeter. Die erste Schicht fasst zwölf Würfel: so viele, wie die Grundfläche Quadratzentimeter '
            'hat. Der Quader ist zwei Zentimeter hoch, es passen zwei Schichten hinein. Das Volumen ist darum zwölf '
            'mal zwei gleich vierundzwanzig Kubikzentimeter. Volumen gleich Grundfläche mal Höhe.',
            kette(r'\fa{G} = 4 \cdot 3\ \text{cm}^2', r' = 12\ \text{cm}^2', 280, 46, '@Grundfläche', '@zwölf'),
            n('1 Schicht: 12 Würfel', 380, 'blau', 44, ein='@zwölf'),
            n('2 Schichten', 450, 'gruen', 44, ein='@Schichten#2'),
            kette(r'V = \fa{12} \cdot \fc{2}\ \text{cm}^3', r' = 24\ \text{cm}^3', 560, 48, '@zwölf#2', '@vierundzwanzig'),
            f(r'V = \fa{G} \cdot \fc{h}', 680, 64, '@Volumen#2'),
            graf(W, koerper(E1, F1, si, deckel=False, ein='@Würfel')
                 + [mit(V_([P[i] for i in F1[0]], 1, 0.20, dicke=4), ein=0.05, aus='@Würfel')]
                 + [mit(V_([P[i] for i in F1[1]], 1, 0.20, dicke=0), ein='@Würfel', aus='@Schichten#2')]
                 + [mit(x, ein='@Würfel', aus='@Schichten#2') for x in schichtlinien(si, -2, 2, -1.5, 1.5, 1, vorn=False, rechts=False)]
                 + [mit(x, ein='@Würfel') for x in schichtlinien(si, -2, 2, -1.5, 1.5, 1, oben=False)]
                 + koerper(E2, F2, si, ein='@Schichten#2')
                 + [mit(x, ein='@Schichten#2') for x in schichtlinien(si, -2, 2, -1.5, 1.5, 2)]
                 + [lbl(P, 0, 1, '4 cm', -0.1), lbl(P, 1, 2, '3 cm', 0.75, -0.3),
                    mit(T(P[0][0] - 0.2, (P[0][1] + P2[4][1]) / 2, '2 cm', 3, 'end', 28, False), ein='@Schichten#2')]))
    # Szene 2: Dreiecksprisma mit Schichten
    a, h = 6, 10
    G = vieleck(3, a)
    st = mitte_auf(Sicht(50, 22, k=0.6), prisma(G, h)[0], (5, 4.9))
    E, F = prisma(G, h)
    Pt = [st.p(q) for q in E]
    linien = []
    for z in range(1, 10):
        linien.append(S(st.p((G[0][0], G[0][1], z)), st.p((G[1][0], G[1][1], z)), 1, dicke=2, ein='@Schicht'))
        linien.append(S(st.p((G[1][0], G[1][1], z)), st.p((G[2][0], G[2][1], z)), 1, dicke=2, ein='@Schicht'))
    s2 = sz('Jedes Prisma',
            'Das gilt für jedes Prisma, auch wenn die Grundfläche kein Rechteck ist. Jede Schicht von einem Zentimeter '
            'Höhe fasst so viele Kubikzentimeter, wie die Grundfläche Quadratzentimeter misst. Beispiel: Die '
            'Grundfläche ist ein gleichseitiges Dreieck mit fünfzehn Komma fünf neun Quadratzentimetern, die Höhe '
            'zehn Zentimeter. Das Volumen ist rund hundertfünfundfünfzig Komma acht acht Kubikzentimeter.',
            f(r'V = \fa{G} \cdot \fc{h}', 280, 64, 0.6),
            f(r'\fa{G} \approx 15.59\ \text{cm}^2', 410, 48, '@fünfzehn'),
            f(r'\fc{h} = 10\ \text{cm}', 500, 48, '@zehn'),
            f(r'V \approx 155.88\ \text{cm}^3', 610, 52, '@rund'),
            graf(W, koerper(E, F, st) + linien + [
                mit(S(Pt[1], Pt[4], 3, dicke=6), ein='@zehn'),
                mit(T(Pt[1][0] + 0.25, (Pt[1][1] + Pt[4][1]) / 2, 'h', 3, 'start', 34), ein='@zehn'),
                T(mittel(Pt[3:6])[0], mittel(Pt[3:6])[1] - 0.12, 'G', 1, 'middle', 30)]))
    # Szene 3: liegendes Prisma (Dach)
    Gd = [(-3, 0), (3, 0), (0, 1.5)]
    Ed, Fd = liegend(Gd, 10)
    sd = mitte_auf(Sicht(-50, 22, k=0.72), Ed, (5, 5))
    D = [sd.p(q) for q in Ed]
    s3 = sz('Liegendes Prisma',
            'Dieses Dach ist ein liegendes Prisma. Seine Grundfläche ist das Giebeldreieck: sechs Meter breit und '
            'ein Komma fünf Meter hoch, also vier Komma fünf Quadratmeter. Die Höhe des Prismas ist die Länge des '
            'Dachs, zehn Meter. Das Volumen ist vier Komma fünf mal zehn gleich fünfundvierzig Kubikmeter.',
            n('Grundfläche: das Giebeldreieck', 270, 'blau', 44, ein='@Grundfläche+0.9'),
            f(r'\fa{G} = \tfrac{1}{2} \cdot 6 \cdot 1.5\ \text{m}^2 = 4.5\ \text{m}^2', 380, 44, '@sechs'),
            f(r'\fc{h} = 10\ \text{m}', 480, 48, '@Länge'),
            kette(r'V = \fa{4.5} \cdot \fc{10}\ \text{m}^3', r' = 45\ \text{m}^3', 590, 48, '@Volumen', '@fünfundvierzig'),
            graf(W, koerper(Ed, Fd, sd) + [
                lbl(D, 0, 1, '6 m', -0.15), S(mittel(D[0:2]), D[2], 5, True, 2),
                T(mittel(D[0:2])[0] + 0.12, (mittel(D[0:2])[1] + D[2][1]) / 2 - 0.12, '1.5 m', 5, 'start', 24, False),
                mit(S(D[1], D[4], 3, dicke=7), ein='@Länge'),
                mit(lbl(D, 1, 4, 'h = 10 m', 0.6, -0.55, 3), ein='@Länge')]))
    # Szene 4: Einheiten — der Würfel von 1 dm Kantenlänge
    Gw = [(0, 0), (10, 0), (10, 10), (0, 10)]
    Ew, Fw = prisma(Gw, 10)
    sw = mitte_auf(Sicht(30, 24, k=0.42), Ew, (5, 5))
    Pw = [sw.p(q) for q in Ew]
    karo = []
    for i in range(1, 10):
        karo += [S(sw.p((i, 0, 10)), sw.p((i, 10, 10)), 1, dicke=1), S(sw.p((0, i, 10)), sw.p((10, i, 10)), 1, dicke=1),
                 S(sw.p((i, 0, 0)), sw.p((i, 0, 10)), 1, dicke=1), S(sw.p((0, 0, i)), sw.p((10, 0, i)), 1, dicke=1),
                 S(sw.p((10, i, 0)), sw.p((10, i, 10)), 1, dicke=1), S(sw.p((10, 0, i)), sw.p((10, 10, i)), 1, dicke=1)]
    s4 = sz('Einheiten',
            'Volumen misst du in Kubikzentimetern, Kubikdezimetern oder Kubikmetern. Ein Würfel von einem Dezimeter '
            'Kantenlänge fasst zehn mal zehn mal zehn, also tausend Kubikzentimeter. Das ist genau ein Liter. Der '
            'Faktor von einer Einheit zur nächsten ist beim Volumen tausend, nicht zehn und nicht hundert. Ein '
            'Aquarium mit hundertzwölftausend Kubikzentimetern fasst darum hundertzwölf Liter.',
            f(r'1\ \text{dm}^3 = 10 \cdot 10 \cdot 10\ \text{cm}^3 = 1000\ \text{cm}^3', 290, 42, '@zehn'),
            f(r'1\ \text{dm}^3 = 1\ \text{L}', 390, 52, '@Liter'),
            f(r'1\ \text{m}^3 = 1000\ \text{dm}^3 = 1000\ \text{L}', 490, 44, '@Faktor'),
            n('Volumen: Faktor 1000', 590, 'orange', 44, ein='@tausend#2'),
            f(r'112\,000\ \text{cm}^3 = 112\ \text{dm}^3 = 112\ \text{L}', 690, 42, '@Aquarium'),
            graf(W, koerper(Ew, Fw, sw) + [mit(x, ein='@zehn') for x in karo] + [
                lbl(Pw, 0, 1, '1 dm = 10 cm', -0.1, -0.5)]))
    clip('volumen', 3, 'Volumen: Grundfläche mal Höhe',
         'Schicht um Schicht füllt sich ein Quader: Jede Schicht fasst so viele Einheitswürfel, wie die Grundfläche '
         'Einheitsquadrate hat. Daraus folgt V = G · h für jedes Prisma, auch für das liegende. Dazu die '
         'Volumeneinheiten: 1 dm³ = 1000 cm³ = 1 L.',
         ['Volumen', 'Grundfläche', 'Höhe', 'Prisma', 'Liter', 'Kubikdezimeter'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_volumen():
    # Frage 1 (Klick): Trog als liegendes Prisma. Der Spieler kennt als Ziel nur Punkt oder Strecke mit Toleranz, und er
    # prüft das Ziel vor den Fallen. Darum steht der Trog fast frontal: Sichtbar sind nur das Trapez vorn und die
    # Öffnung oben, das Trapez liegt waagrecht im Bild, und ein Rechteck (Punkt mit Toleranz [dx, dy]) deckt es bis auf
    # schmale Zwickel. Die Öffnung ist eine Strecke längs ihrer Mittellinie mit derselben Toleranz. Am Handy ist die
    # Bühne im Leitprogramm 374 px breit (1 Einheit = 14.5 px): dy = 1.12 Einheiten sind ±16 px. klick.mjs tippt alle
    # Punkte aus klickpunkte.json im Leitprogramm an (390 und 1600 px).
    Gt = [(-2, 0), (2, 0), (2.5, 2), (-2.5, 2)]
    Et, Ft = liegend(Gt, 6)
    st = mitte_auf(Sicht(-87, 30, k=1.2), Et, (5, 5))
    Tp = [st.p(q) for q in Et]
    vis_t = sichtbar(Et, Ft, st)
    assert vis_t[0] and sum(vis_t) == 2, vis_t          # nur Trapez vorn und Öffnung
    vorn = mittel(Tp[0:4])
    yu_, yo_ = (Tp[0][1] + Tp[1][1]) / 2, (Tp[2][1] + Tp[3][1]) / 2
    tol_t = [round((abs(Tp[1][0] - Tp[0][0]) + abs(Tp[2][0] - Tp[3][0])) / 4, 3), round((yo_ - yu_) / 2 + 0.08, 3)]
    vorn = (vorn[0], (yu_ + yo_) / 2)
    oa, ob = mittel([Tp[2], Tp[3]]), mittel([Tp[6], Tp[7]])
    q_ = tol_t[1] / (ob[1] - oa[1])
    oeff = [r3(oa), r3((ob[0] - (ob[0] - oa[0]) * q_, ob[1] - (ob[1] - oa[1]) * q_))]
    oeffnung = [Tp[3], Tp[2], Tp[6], Tp[7]]
    ein_ = lambda P_, m_, s_: (m_[0] + (P_[0] - m_[0]) * s_, m_[1] + (P_[1] - m_[1]) * s_)
    mo = mittel(oeffnung)
    KLICKPUNKTE['s4-2a-lp-kontrolle-volumen'] = (
        [['Trapez Mitte', vorn[0], vorn[1], 'ok'],
         ['Trapez Rand links', vorn[0] - tol_t[0] + 0.12, vorn[1], 'ok'], ['Trapez Rand rechts', vorn[0] + tol_t[0] - 0.12, vorn[1], 'ok'],
         ['Trapez Rand unten', vorn[0], yu_ + 0.12, 'ok'], ['Trapez Rand oben', vorn[0], yo_ - 0.12, 'ok']]
        + [['Trapez Ecke %d' % (i + 1), *ein_(Tp[i], vorn, 0.86), 'ok'] for i in range(4)]
        + [['Öffnung Mitte', mo[0], mo[1], 'fall0'], ['Öffnung vorn (knapp über der gemeinsamen Kante)', oa[0], oa[1] + 0.25, 'fall0'],
           ['Öffnung hinten', ob[0], ob[1] - 0.2, 'fall0']]
        + [['Öffnung Ecke %d' % (i + 1), *ein_(oeffnung[i], mo, 0.8), 'fall0'] for i in range(4)]
        + [['daneben unten', vorn[0], yu_ - 0.9, 'falsch'], ['daneben links', 0.6, 5.0, 'falsch'], ['daneben rechts', 9.4, 5.0, 'falsch']])
    f1 = sz('Frage 1',
            'Grundfläche und Deckfläche eines Prismas sind gleich und parallel. Beim Trog sind das die beiden Trapeze '
            'vorn und hinten. Die Höhe des Prismas ist die Länge des Trogs.',
            n('Grundfläche: das Trapez', 380, 'blau', 46, ein=1.0),
            n('Höhe: die Länge des Trogs', 470, 'gruen', 46, ein='@Höhe'),
            graf(W, koerper(Et, Ft, st, fg=0.10) + [                 # alle Flächen gleich getönt
                mit(V_(Tp[0:4], 1, 0.28, dicke=5), ein=1.0),
                mit(S(Tp[2], Tp[6], 3, dicke=7), ein='@Höhe')]))
    # Frage 2: rechtwinkliges Dreieck 9, 4; h = 5
    Gr = [(0, 0), (9, 0), (0, 4)]
    Er, Fr = prisma(Gr, 5)
    sr = mitte_auf(Sicht(-25, 28, k=0.62), Er, (5, 5))
    Rp = [sr.p(q) for q in Er]
    f2 = sz('Frage 2',
            'Die Grundfläche ist ein rechtwinkliges Dreieck: neun mal vier durch zwei gleich achtzehn '
            'Quadratzentimeter. Mal die Höhe fünf gibt neunzig Kubikzentimeter. Wer den Faktor ein Halb vergisst, '
            'rechnet einen Quader aus.',
            f(r'\fa{G} = \tfrac{1}{2} \cdot 9 \cdot 4\ \text{cm}^2 = 18\ \text{cm}^2', 380, 44, 1.0),
            kette(r'V = \fa{18} \cdot \fc{5}\ \text{cm}^3', r' = 90\ \text{cm}^3', 480, 46, '@Mal', '@neunzig'),
            graf(W, koerper(Er, Fr, sr) + [
                lbl(Rp, 0, 1, '9 cm', 0, -0.5), lbl(Rp, 3, 5, '4 cm', -0.6, 0.2),
                T(Rp[1][0] + 0.2, (Rp[1][1] + Rp[4][1]) / 2, '5 cm', 5, 'start', 28, False),
                RW(Rp[3], richtung(Rp[3], Rp[4]), richtung(Rp[3], Rp[5]))]))
    f3 = sz('Frage 3',
            'Ein Kubikdezimeter sind tausend Kubikzentimeter. Zwei Komma fünf Kubikdezimeter sind darum '
            'zweitausendfünfhundert Kubikzentimeter.',
            f(r'1\ \text{dm}^3 = 1000\ \text{cm}^3', 380, 50, 1.0),
            f(r'2.5\ \text{dm}^3 = 2.5 \cdot 1000\ \text{cm}^3 = 2500\ \text{cm}^3', 490, 46, '@Zwei'))
    f4 = sz('Frage 4',
            'Ein Kubikmeter sind tausend Kubikdezimeter, also tausend Liter. Null Komma drei Kubikmeter sind '
            'dreihundert Liter.',
            f(r'1\ \text{m}^3 = 1000\ \text{dm}^3 = 1000\ \text{L}', 380, 48, 1.0),
            f(r'0.3\ \text{m}^3 = 0.3 \cdot 1000\ \text{L} = 300\ \text{L}', 490, 46, '@Null'))
    f5 = sz('Frage 5',
            'Das Quadrat hat die Fläche vier mal vier gleich sechzehn, das Rechteck acht mal zwei gleich sechzehn '
            'Quadratzentimeter. Gleiche Grundfläche und gleiche Höhe: Die beiden Prismen haben dasselbe Volumen. Auf '
            'die Form der Grundfläche kommt es nicht an.',
            f(r'\fa{G_1} = 4 \cdot 4 = 16 \qquad \fa{G_2} = 8 \cdot 2 = 16', 400, 44, 1.0),
            f(r'V_1 = V_2', 520, 60, '@dasselbe'),
            graf(W, [V([(1, 5.6), (4, 5.6), (4, 8.6), (1, 8.6)], 1, 0.2),
                     T(2.5, 5.2, '4 cm', 5, 'middle', 28, False), T(0.85, 7.1, '4 cm', 5, 'end', 28, False),
                     V([(2, 1.8), (8, 1.8), (8, 3.3), (2, 3.3)], 1, 0.2),
                     T(5, 1.35, '8 cm', 5, 'middle', 28, False), T(1.85, 2.55, '2 cm', 5, 'end', 28, False)]))
    fragen = [
        klick('Frage 1', 'Dieser Trog ist ein liegendes Prisma. Tipp auf seine Grundfläche.', r3(vorn),
              'Getroffen: das Trapez. Hinten liegt dasselbe noch einmal.',
              [{'bei': oeff, 'text': 'Das ist die Öffnung oben. Gesucht sind zwei gleiche, parallele Flächen.',
                'sprich': 'Das ist die Öffnung oben. Gesucht sind zwei gleiche, parallele Flächen.'}],
              FALSCH, 'Dieser Trog ist ein liegendes Prisma. Tipp auf seine Grundfläche.', FALSCH, tol=tol_t),
        wahl('Frage 2', 'Wie gross ist das Volumen dieses Prismas?', ['90 cm³', '180 cm³', '45 cm³'], 0,
             {0: 'Ja.', 1: 'Welche Form hat die Grundfläche?', 2: 'G · h, nicht Kathete · h.'},
             'Wie gross ist das Volumen dieses Prismas?',
             {1: 'Welche Form hat die Grundfläche?', 2: 'Grundfläche mal Höhe, nicht Kathete mal Höhe.'}),
        wahl('Frage 3', '2.5 dm³ sind wie viele cm³?', ['2500 cm³', '250 cm³', '25 cm³'], 0,
             {0: 'Ja.', 1: 'Faktor 100 gilt für Flächen.', 2: 'Faktor 10 gilt für Längen.'},
             'Zwei Komma fünf Kubikdezimeter sind wie viele Kubikzentimeter?',
             {1: 'Der Faktor hundert gilt für Flächen.', 2: 'Der Faktor zehn gilt für Längen.'}, k=0),
        wahl('Frage 4', 'Ein Tank fasst 0.3 m³. Wie viele Liter sind das?', ['300 L', '30 L', '3000 L'], 0,
             {0: 'Ja.', 1: '1 m³ sind 1000 L.', 2: '1 m³ sind 1000 L, nicht 10 000 L.'},
             'Ein Tank fasst null Komma drei Kubikmeter. Wie viele Liter sind das?',
             {1: 'Ein Kubikmeter sind tausend Liter.', 2: 'Ein Kubikmeter sind tausend Liter, nicht zehntausend.'}),
        wahl('Frage 5', 'Zwei Prismen, gleich hoch. Welches Volumen ist grösser?',
             ['beide gleich', 'Quadrat', 'Rechteck'], 0,
             {0: 'Ja.', 1: 'Rechne beide Flächen aus.', 2: 'Rechne beide Flächen aus.'},
             'Zwei gleich hohe Prismen haben diese Grundflächen. Welches hat das grössere Volumen?',
             {1: 'Rechne beide Flächen aus.', 2: 'Rechne beide Flächen aus.'}, k=1),
    ]
    clip('kontrolle-volumen', 4, 'Kontrolle: Volumen und Einheiten',
         'Fünf Fragen zum Volumen des Prismas: die Grundfläche eines liegenden Prismas antippen, V = G · h anwenden, '
         'Kubikdezimeter, Kubikmeter und Liter umrechnen.',
         ['Volumen', 'Prisma', 'Liter', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 3: der Kreiszylinder
def zylbild(r, h, si, deckel=True, **kw):
    E, F = zyl(r, h)
    return koerper(E, F, si, glatt=True, deckel=deckel, **kw)


def clip_zylinder():
    r, h = 3, 8
    si = mitte_auf(Sicht(30, 22, k=0.68), zyl(r, h)[0], (5, 5))
    # Szene 1: vom Prisma zum Zylinder
    stufen = [(6, 0.05, '@zwölf'), (12, '@zwölf', '@vierundzwanzig'), (24, '@vierundzwanzig', '@Kreiszylinder')]
    figs = []
    for n_, ein, aus in stufen:
        E, F = prisma(vieleck(n_, r=r), h)
        figs += koerper(E, F, si, ein=ein, aus=aus, dick=3)
    figs += zylbild(r, h, si, ein='@Kreiszylinder')
    s1 = sz('Vom Prisma zum Zylinder',
            'Ein Prisma mit regelmässiger Grundfläche, zuerst mit sechs Ecken. Jetzt mit zwölf, dann mit '
            'vierundzwanzig. Die Grundfläche nähert sich einem Kreis, der Körper einem Kreiszylinder. Was für das '
            'Prisma gilt, gilt auch hier: Das Volumen ist Grundfläche mal Höhe. Die Grundfläche ist ein Kreis, also '
            'Pi r Quadrat.',
            n('Ecken: 6, 12, 24, …', 280, 'blau', 46, ein=0.6),
            n('Kreiszylinder', 370, 'blau', 56, ein='@Kreiszylinder'),
            f(r'V = \fa{G} \cdot \fc{h}', 490, 56, '@Volumen'),
            f(r'V = \fa{\pi r^2} \cdot \fc{h}', 600, 64, '@also'),
            graf(W, figs))
    # Szene 2: Volumen mit r = 3, h = 8
    E, F = zyl(r, h)
    M0, M1 = si.p((0, 0, h)), si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), h))
    R0, R1 = si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), 0)), M1
    masse = [S(M0, M1, 1, dicke=5), PKT(M0, 1, 0.08), T((M0[0] + M1[0]) / 2, M0[1] + 0.3, 'r = 3 cm', 1, 'middle', 26, False),
             S((R0[0] + 0.3, R0[1]), (R1[0] + 0.3, R1[1]), 3, dicke=5),
             T(R0[0] + 0.5, (R0[1] + R1[1]) / 2, 'h = 8 cm', 3, 'start', 26, False)]
    s2 = sz('Das Volumen',
            'Ein Beispiel: Radius drei Zentimeter, Höhe acht Zentimeter. Die Grundfläche ist Pi mal drei Quadrat, also '
            'neun Pi. Mal acht gibt zweiundsiebzig Pi, rund zweihundertsechsundzwanzig Komma eins neun Kubikzentimeter. '
            'Rechne mit der Pi-Taste und runde erst am Schluss.',
            kette(r'\fa{G} = \pi \cdot 3^2\ \text{cm}^2', r' = 9\pi\ \text{cm}^2', 290, 46, '@Grundfläche', '@neun'),
            kette(r'V = \fa{9\pi} \cdot \fc{8}\ \text{cm}^3', r' = 72\pi\ \text{cm}^3', 400, 46, '@Mal#2', '@zweiundsiebzig'),
            f(r'V \approx 226.19\ \text{cm}^3', 510, 52, '@rund'),
            n('π-Taste, erst am Schluss runden', 630, 'orange', 42, ein='@Rechne'),
            graf(W, zylbild(r, h, si) + masse))
    # Szene 3: der Mantel rollt ab
    k3 = 0.40
    G36 = vieleck(36, r=r)
    nf, ende = klappen(G36, h, 30, 22, k3, '@rollst', 3.6, glatt=True)
    for x in nf:                               # bis zum Abrollen steht der ganze Zylinder da, nicht zwei Scheiben
        x['ein'] = '@rollst'
    s0 = mitte_auf(netzsicht(30, 22, 0.0, k=k3), [P_ for _, pk in netz(G36, h, 0.0, True, True) for P_ in pk], (5, 5))
    nf = zylbild(r, h, s0, aus='@rollst') + nf
    seit = [pk for art, pk in ende if art == 'seite']
    xs = [q[0] for pk in seit for q in pk]
    ys = [q[1] for pk in seit for q in pk]
    xl, xr, yu, yo = min(xs), max(xs), min(ys), max(ys)
    s3 = sz('Der Mantel rollt ab',
            'Schneidest du den Mantel entlang einer Mantellinie auf und rollst ihn ab, so entsteht ein Rechteck. Seine '
            'Breite ist der Umfang des Kreises, zwei Pi r. Seine Höhe ist h. Der Mantel misst darum zwei Pi r mal h, '
            'hier achtundvierzig Pi, rund hundertfünfzig Komma acht null Quadratzentimeter.',
            n('Mantel: ein Rechteck', 270, 'orange', 46, ein='@entsteht+0.5'),
            f(r'\fb{U} = 2\pi r', 380, 52, '@Umfang'),
            f(r'\fb{M} = \fb{2\pi r} \cdot \fc{h}', 490, 60, '@Mantel#3'),
            kette(r'\fb{M} = 2\pi \cdot 3 \cdot 8\ \text{cm}^2 = 48\pi\ \text{cm}^2', r' \approx 150.80\ \text{cm}^2', 610, 38, '@achtundvierzig', '@rund'),
            graf(W, nf + [
                mit(S((xl, yu - 0.3), (xr, yu - 0.3), 2, dicke=5), ein='@Breite'),
                mit(T(xr - 1.3, yu - 0.85, 'U = 2πr', 2, 'middle', 28, False), ein='@Umfang'),
                mit(S((xr + 0.3, yu), (xr + 0.3, yo), 3, dicke=5), ein='@Höhe'),
                mit(T(xr + 0.5, (yu + yo) / 2, 'h', 3, 'start', 34), ein='@Höhe')]))
    # Szene 4: Oberfläche, offene Gefässe, Durchmesser
    so = mitte_auf(Sicht(30, 26, k=0.62), zyl(4, 6)[0], (5, 5))
    d0 = so.p((-4 * math.cos(rad(30)), -4 * math.sin(rad(30)), 6))
    d1 = so.p((4 * math.cos(rad(30)), 4 * math.sin(rad(30)), 6))
    s4 = sz('Die Oberfläche',
            'Für die Oberfläche kommen zwei Kreise dazu: zweimal Pi r Quadrat plus zwei Pi r h. Im Beispiel sind das '
            'sechsundsechzig Pi, rund zweihundertsieben Komma drei fünf Quadratzentimeter. Zwei Dinge gehen oft '
            'vergessen. Eine Tonne ohne Deckel hat nur einen Kreis. Und ist der Durchmesser gegeben, so halbierst du '
            'ihn zuerst: Achtzig Zentimeter Durchmesser heisst vierzig Zentimeter Radius.',
            f(r'O = 2 \cdot \fa{\pi r^2} + \fb{2\pi r h}', 280, 54, '@dazu+0.7'),
            f(r'O = 18\pi + 48\pi = 66\pi \approx 207.35\ \text{cm}^2', 380, 42, '@sechsundsechzig'),
            n('ohne Deckel: nur ein Kreis', 480, 'rot', 44, ein='@Tonne'),
            f(r'O_{\text{offen}} = \fa{\pi r^2} + \fb{2\pi r h}', 570, 46, '@Tonne+1.2'),
            f(r'd = 80\ \text{cm} \;\Longrightarrow\; r = 40\ \text{cm}', 680, 46, '@Durchmesser'),
            graf(W, zylbild(r, h, si, aus='@Tonne') + zylbild(4, 6, so, deckel=False, mantel=2, fm=0.14, ein='@Tonne') + [
                mit(S(d0, d1, 5, True, 3), ein='@Durchmesser'),
                mit(T((d0[0] + d1[0]) / 2, (d0[1] + d1[1]) / 2 + 0.3, 'd', 5, 'middle', 32), ein='@Durchmesser')]))
    clip('zylinder', 5, 'Der Kreiszylinder: Volumen, Mantel, Oberfläche',
         'Aus dem Prisma mit immer mehr Ecken wird der Kreiszylinder: V = πr²h. Der Mantel rollt zu einem Rechteck mit '
         'der Breite 2πr ab, daraus M = 2πrh und O = 2πr² + 2πrh. Mit den zwei häufigen Fehlern: Deckel und '
         'Durchmesser.',
         ['Zylinder', 'Volumen', 'Mantel', 'Oberfläche', 'Mantellinie', 'Radius'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_zylinder():
    def bild(r, h, k, ziel=(5, 5), deckel=True, az=30, el=22, **kw):
        si = mitte_auf(Sicht(az, el, k=k), zyl(r, h)[0], ziel)
        return si, zylbild(r, h, si, deckel=deckel, **kw)

    def durchm(si, r, h, text, **kw):
        a = si.p((-r * math.cos(rad(si.az)), -r * math.sin(rad(si.az)), h))
        b = si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), h))
        return [S(a, b, 5, dicke=3, **kw), T((a[0] + b[0]) / 2, a[1] + 0.3, text, 5, 'middle', 26, False, **kw)]

    def radius(si, r, h, text, **kw):
        a = si.p((0, 0, h))
        b = si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), h))
        return [S(a, b, 5, dicke=3, **kw), PKT(a, 5, 0.07, **kw), T((a[0] + b[0]) / 2, a[1] + 0.3, text, 5, 'middle', 26, False, **kw)]

    def hoehe(si, r, h, text, **kw):
        a = si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), 0))
        b = si.p((r * math.cos(rad(si.az)), r * math.sin(rad(si.az)), h))
        return [T(a[0] + 0.25, (a[1] + b[1]) / 2, text, 5, 'start', 26, False, **kw)]

    s1_, b1 = bild(5, 12, 0.5)
    f1 = sz('Frage 1',
            'Gegeben ist der Durchmesser, zehn Zentimeter. Der Radius ist darum fünf Zentimeter. Das Volumen ist Pi mal '
            'fünf Quadrat mal zwölf, also dreihundert Pi, rund neunhundertzweiundvierzig Komma vier acht Kubikzentimeter.',
            f(r'd = 10\ \text{cm} \;\Longrightarrow\; r = 5\ \text{cm}', 360, 46, 1.0),
            kette(r'V = \pi \cdot 5^2 \cdot 12\ \text{cm}^3', r' = 300\pi\ \text{cm}^3', 460, 44, '@Volumen', '@dreihundert'),
            f(r'V \approx 942.48\ \text{cm}^3', 560, 50, '@rund'),
            graf(W, b1 + durchm(s1_, 5, 12, 'd = 10 cm') + hoehe(s1_, 5, 12, '12 cm')))
    s2_, b2 = bild(4, 7, 0.62, mantel=2, fm=0.16)
    f2 = sz('Frage 2',
            'Das Etikett ist der abgerollte Mantel. Seine Länge ist der Umfang der Dose: zwei Pi mal vier, also acht '
            'Pi, rund fünfundzwanzig Komma eins drei Zentimeter.',
            f(r'\fb{U} = 2\pi r = 2\pi \cdot 4\ \text{cm}', 400, 46, 1.0),
            f(r'\fb{U} = 8\pi\ \text{cm} \approx 25.13\ \text{cm}', 500, 48, '@acht'),
            graf(W, b2 + radius(s2_, 4, 7, 'r = 4 cm')))
    s3_, b3 = bild(3, 10, 0.55, deckel=False)
    f3 = sz('Frage 3',
            'Der Becher ist oben offen: ein Kreis als Boden und der Mantel. Der Boden misst neun Pi, der Mantel zwei Pi '
            'mal drei mal zehn, also sechzig Pi. Zusammen neunundsechzig Pi, rund zweihundertsechzehn Komma sieben sieben '
            'Quadratzentimeter.',
            f(r'\fa{G} = \pi \cdot 3^2 = 9\pi', 340, 44, '@Boden#2'),
            f(r'\fb{M} = 2\pi \cdot 3 \cdot 10 = 60\pi', 430, 44, '@Mantel#2'),
            kette(r'\fa{G} + \fb{M} = 69\pi', r' \approx 216.77\ \text{cm}^2', 540, 46, '@Zusammen', '@rund'),
            graf(W, b3 + radius(s3_, 3, 10, 'r = 3 cm') + hoehe(s3_, 3, 10, '10 cm') + [
                T(5, 8.6, 'oben offen', 5, 'middle', 26, False)]))
    f4 = sz('Frage 4',
            'Im Mantel zwei Pi r h steht der Radius in der ersten Potenz. Verdoppelst du r, so verdoppelt sich der '
            'Mantel. Im Volumen steht r im Quadrat: Das Volumen wird viermal so gross.',
            f(r'\fb{M} = 2\pi \cdot (2r) \cdot h = 2 \cdot 2\pi r h', 380, 46, 1.0),
            f(r'V = \pi \cdot (2r)^2 \cdot h = 4 \cdot \pi r^2 h', 490, 46, '@Volumen'))
    sa, ba = bild(4, 3, 0.42, (2.8, 5))
    sb, bb = bild(3, 4, 0.42, (7.4, 5))
    f5 = sz('Frage 5',
            'Zylinder A: Pi mal vier Quadrat mal drei gleich achtundvierzig Pi. Zylinder B: Pi mal drei Quadrat mal '
            'vier gleich sechsunddreissig Pi. A ist grösser, denn der Radius zählt im Quadrat, die Höhe nur einfach.',
            f(r'V_A = \pi \cdot 4^2 \cdot 3 = 48\pi', 380, 46, 1.0),
            f(r'V_B = \pi \cdot 3^2 \cdot 4 = 36\pi', 480, 46, '@B'),
            n('r zählt im Quadrat', 590, 'blau', 46, ein='@Radius'),
            graf(W, ba + bb + radius(sa, 4, 3, 'r = 4') + radius(sb, 3, 4, 'r = 3') + [
                T(2.8, 2.6, 'A: h = 3', 5, 'middle', 28, False), T(7.4, 2.6, 'B: h = 4', 5, 'middle', 28, False)]))
    fragen = [
        wahl('Frage 1', 'Wie gross ist das Volumen dieser Dose?', ['≈ 942.48 cm³', '≈ 3769.91 cm³', '≈ 376.99 cm³'], 0,
             {0: 'Ja.', 1: 'd ist nicht r.', 2: 'Das ist der Mantel.'},
             'Wie gross ist das Volumen dieser Dose?',
             {1: 'Gegeben ist der Durchmesser, nicht der Radius.', 2: 'Das ist der Mantel, nicht das Volumen.'}),
        wahl('Frage 2', 'Ein Etikett läuft einmal um die Dose. Wie lang ist es?', ['≈ 25.13 cm', '≈ 50.27 cm', '8 cm'], 0,
             {0: 'Ja.', 1: 'Das ist π · r².', 2: 'Das ist der Durchmesser.'},
             'Ein Etikett läuft einmal um die Dose. Wie lang ist es?',
             {1: 'Das ist Pi r Quadrat, die Kreisfläche.', 2: 'Das ist der Durchmesser.'}),
        wahl('Frage 3', 'Der Becher ist oben offen. Wie gross ist seine Aussenfläche?', ['≈ 216.77 cm²', '≈ 245.04 cm²', '≈ 188.50 cm²'], 0,
             {0: 'Ja.', 1: 'Oben fehlt der Kreis.', 2: 'Der Boden fehlt.'},
             'Der Becher ist oben offen. Wie gross ist seine Aussenfläche?',
             {1: 'Oben ist er offen, dort fehlt der Kreis.', 2: 'Der Boden fehlt.'}),
        wahl('Frage 4', 'Radius verdoppelt: Der Mantel wird …', ['doppelt so gross', 'viermal so gross', 'nicht grösser'], 0,
             {0: 'Ja.', 1: 'Das gilt für das Volumen.', 2: 'Der Umfang wächst mit r.'},
             'Der Radius eines Zylinders wird verdoppelt, die Höhe bleibt. Wie ändert sich der Mantel?',
             {1: 'Viermal so gross wird das Volumen.', 2: 'Der Umfang wächst mit dem Radius.'}, k=2),
        wahl('Frage 5', 'Welcher Zylinder hat das grössere Volumen?', ['Zylinder A', 'Zylinder B', 'beide gleich'], 0,
             {0: 'Ja.', 1: 'Rechne beide aus.', 2: 'Rechne beide aus.'},
             'Welcher Zylinder hat das grössere Volumen?',
             {1: 'Rechne beide aus.', 2: 'Rechne beide aus.'}),
    ]
    clip('kontrolle-zylinder', 6, 'Kontrolle: der Kreiszylinder',
         'Fünf Fragen zum Kreiszylinder: Volumen aus dem Durchmesser, Länge eines Etiketts, Aussenfläche eines offenen '
         'Bechers, Verdoppeln des Radius.',
         ['Zylinder', 'Mantel', 'Volumen', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 4: schiefe Körper, Cavalieri
def band(si, m, r, d, n_=24):
    """Sichtbare Seitenwand einer Münze: vorderer Bogen unten (links → rechts), vorderer Bogen oben zurück."""
    w0 = rad(si.az) + math.pi
    unten = [si.p((m[0] + r * math.cos(w0 + math.pi * i / n_), m[1] + r * math.sin(w0 + math.pi * i / n_), m[2])) for i in range(n_ + 1)]
    oben = [si.p((m[0] + r * math.cos(w0 + math.pi * i / n_), m[1] + r * math.sin(w0 + math.pi * i / n_), m[2] + d)) for i in range(n_ + 1)]
    return unten + oben[::-1]


def schiefbild(si, G, h, v, glatt=False, **kw):
    E, F = prisma(G, h, v)
    return E, F, koerper(E, F, si, glatt=glatt, **kw)


def clip_schief():
    r, h, N, vmax = 2, 6, 12, 2.5
    d = h / N
    si = Sicht(0, 16, k=0.82)
    mitte_auf(si, [(-r, 0, 0), (r + vmax, 0, 0), (0, r, h), (0, -r, 0)], (5, 5))
    muenzen = []
    for i in range(N):
        v0 = 0.0
        v1 = vmax * (i + 0.5) / N
        a = [r3(q) for q in band(si, (v0, 0, i * d), r, d)]
        b = [r3(q) for q in band(si, (v1, 0, i * d), r, d)]
        muenzen.append(dict(art='vieleck', punkte=a, farbe=1, fuellung=0.16, dicke=3,
                            bewegung=[['@schräg', {}], ['@schräg+2.60', {'punkte': b}]]))
    da = [r3(q) for q in ellipse(si, (0, 0, h), r)]
    db = [r3(q) for q in ellipse(si, (vmax * (N - 0.5) / N, 0, h), r)]
    muenzen.append(dict(art='vieleck', punkte=da, farbe=1, fuellung=0.22, dicke=3,
                        bewegung=[['@schräg', {}], ['@schräg+2.60', {'punkte': db}]]))
    s1 = sz('Der Stapel wird geschoben',
            'Ein Stapel aus zwölf Münzen: ein gerader Zylinder mit Radius zwei und Höhe sechs Zentimeter. Schiebst du '
            'den Stapel schräg, so entsteht ein schiefer Zylinder. Keine Münze ist dazugekommen, keine fehlt. Das '
            'Volumen bleibt vierundzwanzig Pi, rund fünfundsiebzig Komma vier null Kubikzentimeter. Das ist das Prinzip von '
            'Cavalieri: Zwei Körper mit gleicher Höhe und in jeder Höhe gleich grossen Schnittflächen haben dasselbe '
            'Volumen.',
            f(r'V = \pi \cdot 2^2 \cdot 6\ \text{cm}^3', 280, 44, '@gerader'),
            n('schiefer Zylinder', 380, 'blau', 50, ein='@schiefer'),
            kette(r'V = 24\pi\ \text{cm}^3', r' \approx 75.40\ \text{cm}^3', 480, 46, '@vierundzwanzig', '@rund'),
            n('Prinzip von Cavalieri:|gleiche Höhe, gleiche Schnittflächen|⟹ gleiches Volumen', 590, 'orange', 42, ein='@Prinzip'),
            graf(W, muenzen))
    # Szene 2: Höhe und Mantellinie
    G48 = vieleck(48, r=r)
    s2i = Sicht(0, 16, k=0.82)
    mitte_auf(s2i, [(-r, 0, 0), (r + vmax, 0, 0), (0, r, h), (0, -r, 0)], (5, 5))
    E, F, kb = schiefbild(s2i, G48, h, (vmax, 0), glatt=True)
    B, Tt, Fu = s2i.p((r, 0, 0)), s2i.p((r + vmax, 0, h)), s2i.p((r + vmax, 0, 0))
    s2 = sz('Höhe und Mantellinie',
            'Aufgepasst: Die Höhe ist der senkrechte Abstand zwischen Grundfläche und Deckfläche. Sie misst immer noch '
            'sechs Zentimeter. Die Mantellinie ist beim schiefen Zylinder länger. Ist die Deckfläche um zwei Komma '
            'fünf Zentimeter verschoben, so misst die Mantellinie nach Pythagoras sechs Komma fünf Zentimeter. Ins '
            'Volumen gehört die Höhe, nicht die Mantellinie.',
            f(r'\fc{h} = 6\ \text{cm}', 280, 52, '@Höhe'),
            f(r'\fb{s} = \sqrt{6^2 + 2.5^2}\ \text{cm} = 6.5\ \text{cm}', 390, 46, '@nach'),
            f(r'V = \fa{G} \cdot \fc{h}', 510, 60, '@Volumen'),
            n('nicht G · s', 620, 'rot', 46, ein='@nicht'),
            graf(W, kb + [
                mit(S(Tt, Fu, 3, True, 5), ein='@Höhe'), mit(T(Fu[0] + 0.2, (Tt[1] + Fu[1]) / 2, 'h', 3, 'start', 34), ein='@Höhe'),
                mit(S(B, Tt, 2, dicke=7), ein='@Mantellinie'),
                mit(T((B[0] + Tt[0]) / 2 - 0.3, (B[1] + Tt[1]) / 2 + 0.1, 's', 2, 'end', 34), ein='@Mantellinie'),
                mit(S(B, Fu, 5, True, 3), ein='@verschoben'), mit(T((B[0] + Fu[0]) / 2, B[1] - 0.45, '2.5 cm', 5, 'middle', 26, False), ein='@verschoben'),
                mit(RW(Fu, 90, 180), ein='@nach')]))
    # Szene 3: schiefes Prisma mit Neigungswinkel
    hh = 10 * math.sin(rad(60))
    Gq = [(-2, -2), (2, -2), (2, 2), (-2, 2)]
    s3i = Sicht(14, 18, k=0.6)
    mitte_auf(s3i, prisma(Gq, hh, (5, 0))[0], (5, 5))
    E3, F3, k3 = schiefbild(s3i, Gq, hh, (5, 0))
    P3 = [s3i.p(q) for q in E3]
    fuss = s3i.p((7, -2, 0))
    bild3 = k3 + [
        mit(S(P3[1], P3[5], 2, dicke=7), ein='@Seitenkante'),
        mit(T((P3[1][0] + P3[5][0]) / 2 - 0.25, (P3[1][1] + P3[5][1]) / 2 + 0.15, '10 cm', 2, 'end', 26, False), ein='@Seitenkante'),
        mit(S(P3[1], fuss, 5, True, 3), ein='@Neigungswinkel'),
        mit(WI(P3[1], richtung(P3[1], fuss), richtung(P3[1], P3[5]), 2, 50), ein='@Neigungswinkel'),
        mit(T(P3[1][0] + 0.95, P3[1][1] + 0.3, '60°', 2, 'middle', 24, False), ein='@Neigungswinkel'),
        mit(S(P3[5], fuss, 3, True, 5), ein='@Sinus'), mit(T(fuss[0] + 0.2, (P3[5][1] + fuss[1]) / 2, 'h', 3, 'start', 34), ein='@Sinus')]
    s3 = sz('Mit dem Neigungswinkel',
            'Oft ist statt der Höhe die Seitenkante gegeben, zusammen mit ihrem Neigungswinkel gegen die Grundfläche. '
            'Dann hilft der Sinus. Bei einer Seitenkante von zehn Zentimetern und sechzig Grad ist die Höhe zehn mal '
            'Sinus sechzig Grad, rund acht Komma sechs sechs Zentimeter. Die Grundfläche ist ein Quadrat mit vier '
            'Zentimeter Seitenlänge. Das Volumen ist sechzehn mal die Höhe, rund hundertachtunddreissig Komma fünf sechs '
            'Kubikzentimeter.',
            f(r'\fc{h} = \fb{s} \cdot \sin(60^\circ)', 280, 52, '@Sinus'),
            kette(r'\fc{h} = 10 \cdot \sin(60^\circ)\ \text{cm}', r' \approx 8.66\ \text{cm}', 380, 44, '@zehn#2', '@acht'),   # Whisper hört das erste «rund» als «und»
            f(r'\fa{G} = 4^2\ \text{cm}^2 = 16\ \text{cm}^2', 480, 44, '@Quadrat'),
            kette(r'V = \fa{G} \cdot \fc{h}', r' \approx 138.56\ \text{cm}^3', 590, 48, '@Volumen', '@rund'),
            graf(W, bild3))
    s4 = sz('Was nicht mehr gilt',
            'Eines gilt beim schiefen Körper nicht mehr: Der Mantel ist nicht Umfang mal Höhe. Die Seitenflächen sind '
            'nicht mehr alle Rechtecke: Hier sind zwei davon Parallelogramme. In diesem Leitprogramm berechnest du '
            'darum bei schiefen Körpern nur das Volumen.',
            n('schief: nicht mehr alle|Seitenflächen sind Rechtecke', 280, 'blau', 46, ein='@Rechtecke'),
            f(r'\fd{M \ne U \cdot h}', 440, 60, '@nicht#2'),
            f(r'V = \fa{G} \cdot \fc{h} \quad \text{gilt weiter}', 560, 50, '@nur'),
            graf(W, schiefbild(s3i, Gq, hh, (5, 0), mantel=2, fm=0.16)[2]))
    clip('schief', 7, 'Schiefe Körper und das Prinzip von Cavalieri',
         'Ein Münzstapel wird geschert: Aus dem geraden wird ein schiefer Zylinder mit gleichem Volumen (Prinzip von '
         'Cavalieri). Die Höhe ist der senkrechte Abstand der Grundflächen, nicht die Mantellinie; sie folgt aus '
         'Pythagoras oder aus dem Neigungswinkel.',
         ['schiefes Prisma', 'schiefer Zylinder', 'Cavalieri', 'Höhe', 'Mantellinie', 'Scherung'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_schief():
    # gemeinsames Bild: schiefes Prisma mit quadratischer Grundfläche, frontal genug, dass die Höhe senkrecht steht
    Gq = [(-2, -2), (2, -2), (2, 2), (-2, 2)]
    hh, vv = 6.0, 2.5
    si = Sicht(14, 18, k=0.72)
    mitte_auf(si, prisma(Gq, hh, (vv, 0))[0] + [(2 + vv, -2, 0)], (5, 5))
    E, F, kb = schiefbild(si, Gq, hh, (vv, 0))
    P = [si.p(q) for q in E]
    fuss = si.p((2 + vv, -2, 0))
    hilfen = [S(P[1], fuss, 5, True, 3), S(P[5], fuss, 5, dicke=5), RW(fuss, 90, 180), S(P[1], P[5], 5, dicke=5)]
    # Frage 1 war eine Klickfrage («Tipp auf die Höhe»). Der Spieler prüft das Ziel vor den Fallen, und die Höhe teilt
    # eine Ecke mit der Seitenkante: Ein Viertel der Seitenkante galt als Höhe, am Handy lagen beide 13 px auseinander.
    # Darum eine Wahlfrage mit drei neutral bezeichneten Strecken p, q, u.
    namen = [T((P[1][0] + P[5][0]) / 2 - 0.25, (P[1][1] + P[5][1]) / 2 + 0.15, 'p', 5, 'end', 34),
             T(fuss[0] + 0.22, (P[5][1] + fuss[1]) / 2, 'q', 5, 'start', 34),
             T((P[1][0] + fuss[0]) / 2, fuss[1] - 0.55, 'u', 5, 'middle', 34)]
    f1 = sz('Frage 1',
            'Die Höhe ist der senkrechte Abstand zwischen Grundfläche und Deckfläche. Sie steht senkrecht auf der '
            'Grundfläche. Die Seitenkante steht schief und ist länger.',
            n('Höhe: q, senkrecht zur Grundfläche', 380, 'gruen', 46, ein=1.0),
            n('Seitenkante p: schief, länger', 470, 'orange', 46, ein='@Seitenkante'),
            # der rechte Winkel erst in der Auflösung: Im Fragebild verriete er die Höhe
            graf(W, kb + [x for x in hilfen if x.get('art') != 'rechts'] + namen + [
                mit(RW(fuss, 90, 180), ein='@senkrecht#2'),
                mit(S(P[5], fuss, 3, dicke=8), ein=1.0),
                mit(S(P[1], P[5], 2, dicke=8), ein='@Seitenkante')]))
    f2 = sz('Frage 2',
            'Ins Volumen gehört die Höhe, nicht die Seitenkante: zwanzig mal zwölf gleich zweihundertvierzig '
            'Kubikzentimeter. Das Prisma hat dasselbe Volumen wie ein gerades Prisma mit gleicher Grundfläche und '
            'gleicher Höhe.',
            f(r'V = \fa{G} \cdot \fc{h}', 360, 56, 1.0),
            kette(r'V = \fa{20} \cdot \fc{12}\ \text{cm}^3', r' = 240\ \text{cm}^3', 470, 48, '@zwanzig', '@zweihundertvierzig'),
            graf(W, kb + hilfen + [
                T(fuss[0] + 0.2, (P[5][1] + fuss[1]) / 2, '12 cm', 5, 'start', 26, False),
                T((P[1][0] + P[5][0]) / 2 - 0.25, (P[1][1] + P[5][1]) / 2 + 0.15, '13 cm', 5, 'end', 26, False),
                T(mittel(P[4:8])[0], mittel(P[4:8])[1] - 0.1, 'G = 20 cm²', 5, 'middle', 24, False)]))
    f3 = sz('Frage 3',
            'Beim Scheren bleibt jede Schicht, wie sie ist, sie wird nur verschoben. Grundfläche und Höhe bleiben '
            'gleich, also auch das Volumen. Länger wird nur die Mantellinie.',
            n('G bleibt, h bleibt ⟹ V bleibt', 380, 'blau', 46, ein=1.0),
            n('die Mantellinie wird länger', 470, 'orange', 46, ein='@Länger'))
    # Frage 4: frontale Skizze, schiefer Zylinder
    G48 = vieleck(48, r=2.5)
    s4i = Sicht(0, 14, k=0.62)
    mitte_auf(s4i, [(-2.5, 0, 0), (8.5, 0, 0), (0, 2.5, 8), (0, -2.5, 0)], (5, 5))
    E4, F4, k4 = schiefbild(s4i, G48, 8, (6, 0), glatt=True)
    B, Tt, Fu = s4i.p((2.5, 0, 0)), s4i.p((8.5, 0, 8)), s4i.p((8.5, 0, 0))
    f4 = sz('Frage 4',
            'Mantellinie, Verschiebung und Höhe bilden ein rechtwinkliges Dreieck. Die Mantellinie ist die Hypotenuse. '
            'Die Höhe ist Wurzel aus zehn Quadrat minus sechs Quadrat, also Wurzel aus vierundsechzig: acht '
            'Zentimeter.',
            f(r'\fc{h}^2 + 6^2 = \fb{10}^2', 370, 50, 1.0),
            kette(r'\fc{h} = \sqrt{100 - 36}\ \text{cm}', r' = 8\ \text{cm}', 480, 48, '@Wurzel', '@acht'),
            graf(W, k4 + [S(B, Tt, 5, dicke=5), S(Tt, Fu, 5, True, 4), S(B, Fu, 5, True, 3), RW(Fu, 90, 180),
                          T((B[0] + Tt[0]) / 2 - 0.3, (B[1] + Tt[1]) / 2 + 0.2, '10 cm', 5, 'end', 26, False),
                          T((B[0] + Fu[0]) / 2, B[1] - 0.45, '6 cm', 5, 'middle', 26, False),
                          T(Fu[0] + 0.2, (Tt[1] + Fu[1]) / 2, 'h = ?', 5, 'start', 28, False)]))
    f5 = sz('Frage 5',
            'Gleiche Höhe allein genügt nicht: Die Schnittflächen müssen in jeder Höhe gleich gross sein. Dann besteht '
            'der eine Körper aus denselben Schichten wie der andere, und die Volumen sind gleich.',
            n('Cavalieri:', 340, 'orange', 50, ein=1.0),
            n('gleiche Höhe und|in jeder Höhe gleich grosse Schnittflächen', 430, 'blau', 42, ein='@Schnittflächen'))
    fragen = [
        wahl('Frage 1', 'Welche Strecke ist die Höhe dieses schiefen Prismas?', ['p', 'q', 'u'], 1,
             {1: 'Ja.', 0: 'Das ist eine Seitenkante. Sie steht schief.', 2: 'Das ist die Verschiebung. Sie liegt in der Grundfläche.'},
             'Welche der drei bezeichneten Strecken ist die Höhe dieses schiefen Prismas?',
             {0: 'Das ist eine Seitenkante. Sie steht schief.', 2: 'Das ist die Verschiebung. Sie liegt in der Grundfläche.'}, k=0),
        wahl('Frage 2', 'Wie gross ist das Volumen dieses schiefen Prismas?', ['240 cm³', '260 cm³', '120 cm³'], 0,
             {0: 'Ja.', 1: 'Das ist G · s.', 2: 'Kein Faktor ½ beim Prisma.'},
             'Wie gross ist das Volumen dieses schiefen Prismas?',
             {1: 'Das ist Grundfläche mal Seitenkante.', 2: 'Beim Prisma gibt es keinen Faktor ein Halb.'}),
        wahl('Frage 3', 'Ein gerader Zylinder wird geschert. Was ändert sich?', ['die Mantellinie', 'das Volumen', 'die Höhe'], 0,
             {0: 'Ja.', 1: 'Jede Schicht bleibt gleich.', 2: 'Der Abstand der Flächen bleibt.'},
             'Ein gerader Zylinder wird zu einem schiefen geschert. Was ändert sich?',
             {1: 'Jede Schicht bleibt gleich gross.', 2: 'Der Abstand von Grundfläche und Deckfläche bleibt.'}),
        wahl('Frage 4', 'Wie hoch ist dieser schiefe Zylinder?', ['8 cm', '4 cm', '≈ 11.66 cm'], 0,
             {0: 'Ja.', 1: 'Pythagoras, nicht subtrahieren.', 2: '10 cm ist die Hypotenuse.'},
             'Wie hoch ist dieser schiefe Zylinder?',
             {1: 'Rechne mit Pythagoras, nicht mit einer Differenz.', 2: 'Die Mantellinie ist die Hypotenuse.'}),
        wahl('Frage 5', 'Wann sind zwei Volumen sicher gleich?',
             ['Höhe und Schnittflächen gleich', 'Höhe gleich', 'Oberfläche gleich'], 0,
             {0: 'Ja.', 1: 'Das genügt nicht.', 2: 'Die Oberfläche sagt nichts.'},
             'Wann haben zwei Körper sicher dasselbe Volumen?',
             {1: 'Gleiche Höhe allein genügt nicht.', 2: 'Die Oberfläche sagt nichts über das Volumen.'}, k=0),
    ]
    clip('kontrolle-schief', 8, 'Kontrolle: schiefe Körper',
         'Fünf Fragen zu schiefen Prismen und Zylindern: die Höhe erkennen, das Volumen mit der Höhe statt mit der '
         'Seitenkante rechnen, die Höhe mit Pythagoras bestimmen, das Prinzip von Cavalieri.',
         ['schiefes Prisma', 'Cavalieri', 'Höhe', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


# ================================================================ Kapitel 5: rückwärts rechnen, zusammensetzen
def bohrung(si, m, r, h, farbe=5, **kw):
    """Durchgehende Bohrung (Achse senkrecht) von der Mitte m der Bodenfläche: oben der sichtbare Kreis, innen
    gestrichelt die zwei Umrisslinien und der untere Kreis."""
    oben = ellipse(si, (m[0], m[1], m[2] + h), r, 36)
    unten = ellipse(si, m, r, 36)
    L = [V_(oben, farbe, 0.25, dicke=3, **kw)]
    for i in range(0, 36, 2):
        L.append(S(unten[i], unten[i + 1], farbe, dicke=2, **kw))
    for w in (rad(si.az), rad(si.az) + math.pi):
        q = (m[0] + r * math.cos(w), m[1] + r * math.sin(w))
        L.append(S(si.p((q[0], q[1], m[2])), si.p((q[0], q[1], m[2] + h)), farbe, True, 2, **kw))
    return L


def clip_rueckwaerts():
    # Szene 1: r aus V und h
    si = mitte_auf(Sicht(30, 22, k=0.56), zyl(4, 10)[0], (5, 5))
    M0, M1 = si.p((0, 0, 10)), si.p((4 * math.cos(rad(30)), 4 * math.sin(rad(30)), 10))
    R0 = si.p((4 * math.cos(rad(30)), 4 * math.sin(rad(30)), 0))
    s1 = sz('Den Radius suchen',
            'Eine Dose soll fünfhundert Kubikzentimeter fassen und zehn Zentimeter hoch sein. Wie gross ist der '
            'Radius? Starte mit der Volumenformel und löse nach r Quadrat auf: V durch Pi mal h, also fünfhundert '
            'durch zehn Pi, rund fünfzehn Komma neun zwei. Jetzt die Wurzel: r ist rund drei Komma neun neun '
            'Zentimeter. Die negative Lösung fällt weg, denn ein Radius ist eine Länge.',
            f(r'V = \pi r^2 \cdot h', 270, 52, '@Volumenformel'),
            kette(r'r^2 = \dfrac{V}{\pi \cdot h} = \dfrac{500}{10\pi}', r' \approx 15.92', 390, 44, '@auf', '@rund'),
            f(r'r = \sqrt{\dfrac{V}{\pi \cdot h}} \approx 3.99\ \text{cm}', 540, 46, '@Wurzel'),
            n('nur r > 0: eine Länge', 670, 'orange', 44, ein='@negative'),
            graf(W, zylbild(4, 10, si) + [
                S(M0, M1, 1, dicke=5), PKT(M0, 1, 0.08), T((M0[0] + M1[0]) / 2, M0[1] + 0.3, 'r = ?', 1, 'middle', 28, False),
                T(R0[0] + 0.25, (R0[1] + M1[1]) / 2, 'h = 10 cm', 3, 'start', 26, False),
                T(5, 1.2, 'V = 500 cm³', 5, 'middle', 28, False)]))
    # Szene 2: Würfel aus der Oberfläche
    Gw = [(-2, -2), (2, -2), (2, 2), (-2, 2)]
    Ew, Fw = prisma(Gw, 4)
    sw = mitte_auf(Sicht(30, 24, k=1.0), Ew, (5, 5))
    Pw = [sw.p(q) for q in Ew]
    s2 = sz('Der Würfel aus der Oberfläche',
            'Von einem Würfel kennst du die Oberfläche: sechsundneunzig Quadratzentimeter. Sie besteht aus sechs '
            'gleichen Quadraten. Also ist a Quadrat gleich sechzehn und a gleich vier Zentimeter. Daraus folgt das '
            'Volumen: vier hoch drei gleich vierundsechzig Kubikzentimeter.',
            f(r'O = 6a^2 = 96\ \text{cm}^2', 280, 50, '@sechsundneunzig'),
            f(r'a^2 = 16\ \text{cm}^2', 380, 50, '@sechzehn'),
            f(r'a = 4\ \text{cm}', 480, 50, '@vier'),
            kette(r'V = a^3 = 4^3\ \text{cm}^3', r' = 64\ \text{cm}^3', 600, 50, '@Volumen', '@vierundsechzig'),
            graf(W, koerper(Ew, Fw, sw) + [T(mittel(Pw[0:2])[0] - 0.1, mittel(Pw[0:2])[1] - 0.5, 'a', 5, 'middle', 34)]))
    # Szene 3: zusammensetzen — die Halle
    Gh = [(-3, 0), (3, 0), (3, 3), (0, 4.5), (-3, 3)]
    Eh, Fh = liegend(Gh, 10)
    sh = mitte_auf(Sicht(-50, 22, k=0.62), Eh, (5, 5))
    H = [sh.p(q) for q in Eh]
    s3 = sz('Zusammensetzen',
            'Viele Körper sind zusammengesetzt. Zerlege sie in bekannte Teile. Diese Halle besteht aus einem Quader, '
            'zehn mal sechs mal drei Meter, und einem liegenden Dreiecksprisma als Dach. Der Quader fasst '
            'hundertachtzig Kubikmeter, das Dach vier Komma fünf mal zehn gleich fünfundvierzig. Zusammen sind es '
            'zweihundertfünfundzwanzig Kubikmeter.',
            f(r'V_{\text{Quader}} = 10 \cdot 6 \cdot 3\ \text{m}^3 = 180\ \text{m}^3', 290, 42, '@hundertachtzig'),
            f(r'V_{\text{Dach}} = \tfrac{1}{2} \cdot 6 \cdot 1.5 \cdot 10\ \text{m}^3 = 45\ \text{m}^3', 400, 42, '@Dach#2'),
            f(r'V = 180\ \text{m}^3 + 45\ \text{m}^3 = 225\ \text{m}^3', 530, 46, '@Zusammen#2'),
            graf(W, koerper(Eh, Fh, sh) + [
                mit(S(H[4], H[2], 5, True, 3), ein='@Quader'),
                mit(V_([H[2], H[3], H[4]], 2, 0.25, dicke=0), ein='@liegenden+0.4'),
                lbl(H, 0, 1, '6 m', -0.15, -0.45), lbl(H, 0, 5, '10 m', 0.6, -0.4),
                T(H[1][0] - 0.2, (H[1][1] + H[2][1]) / 2, '3 m', 5, 'end', 26, False),
                T(H[3][0] - 0.25, H[3][1] + 0.3, '1.5 m', 5, 'end', 24, False)]))
    # Szene 4: abziehen — Würfel mit Bohrung
    Gb = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
    Eb, Fb = prisma(Gb, 6)
    sb = mitte_auf(Sicht(30, 26, k=0.72), Eb, (5, 5))
    Pb = [sb.p(q) for q in Eb]
    s4 = sz('Abziehen',
            'Bei einer Bohrung ziehst du ab. Ein Würfel mit sechs Zentimeter Kantenlänge wird mit Radius ein Zentimeter '
            'durchbohrt. Der Würfel allein hat zweihundertsechzehn Kubikzentimeter. Das Loch ist ein Zylinder mit '
            'dem Volumen Pi mal eins Quadrat mal sechs, also sechs Pi. Es bleiben zweihundertsechzehn minus sechs Pi, '
            'rund hundertsiebenundneunzig Komma eins fünf Kubikzentimeter. Was dabei mit der Oberfläche geschieht, '
            'überlegst du dir gleich in den Kontrollfragen.',
            kette(r'V_{\text{Würfel}} = 6^3\ \text{cm}^3', r' = 216\ \text{cm}^3', 280, 44, '@allein', '@zweihundertsechzehn'),
            kette(r'V_{\text{Loch}} = \pi \cdot 1^2 \cdot 6\ \text{cm}^3', r' = 6\pi\ \text{cm}^3', 380, 44, '@Loch', '@also'),
            kette(r'V = 216 - 6\pi', r' \approx 197.15\ \text{cm}^3', 500, 48, '@bleiben', '@rund'),
            n('Und die Oberfläche?', 620, 'orange', 42, ein='@Oberfläche'),
            graf(W, koerper(Eb, Fb, sb) + bohrung(sb, (0, 0, 0), 1, 6) + [lbl(Pb, 0, 1, '6 cm', -0.1, -0.5)]))
    clip('rueckwaerts', 9, 'Rückwärts rechnen und zusammensetzen',
         'Aus dem Volumen den Radius bestimmen: Formel nach r² auflösen, dann die Wurzel ziehen. Aus der Oberfläche '
         'eines Würfels die Kante. Zusammengesetzte Körper: Volumen addieren (Halle mit Dach) oder abziehen '
         '(Bohrung).',
         ['Formel umstellen', 'Radius', 'Würfel', 'zusammengesetzte Körper', 'Bohrung', 'Volumen'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_rueckwaerts():
    f1 = sz('Frage 1',
            'Volumen gleich Grundfläche mal Höhe. Teilst du beide Seiten durch die Grundfläche, so steht die Höhe '
            'allein: h gleich V durch G.',
            f(r'V = \fa{G} \cdot \fc{h} \quad | : \fa{G}', 380, 50, 1.0),
            f(r'\fc{h} = \dfrac{V}{\fa{G}}', 510, 60, '@allein'))
    Gq = [(-4, -4.5), (4, -4.5), (4, 4.5), (-4, 4.5)]
    Eq, Fq = prisma(Gq, 5)
    sq = mitte_auf(Sicht(30, 24, k=0.55), Eq, (5, 5))
    Q = [sq.p(q) for q in Eq]
    f2 = sz('Frage 2',
            'Die Grundfläche misst acht mal neun gleich zweiundsiebzig Quadratzentimeter. Die Höhe ist Volumen durch '
            'Grundfläche: dreihundertsechzig durch zweiundsiebzig gleich fünf Zentimeter.',
            f(r'\fa{G} = 8 \cdot 9\ \text{cm}^2 = 72\ \text{cm}^2', 370, 46, 1.0),
            kette(r'\fc{c} = \dfrac{360}{72}\ \text{cm}', r' = 5\ \text{cm}', 500, 48, '@Höhe', '@fünf'),
            graf(W, koerper(Eq, Fq, sq) + [
                lbl(Q, 0, 1, '8 cm', -0.1, -0.5), lbl(Q, 1, 2, '9 cm', 0.75, -0.3),
                T(Q[0][0] - 0.2, (Q[0][1] + Q[4][1]) / 2, 'c = ?', 5, 'end', 28, False),
                T(5, 1.6, 'V = 360 cm³', 5, 'middle', 28, False)]))
    sz_ = mitte_auf(Sicht(30, 22, k=0.55), zyl(5, 8)[0], (5, 5.2))
    f3 = sz('Frage 3',
            'Aus V gleich Pi r Quadrat mal h folgt r Quadrat gleich V durch Pi mal h: zweihundert Pi durch acht Pi '
            'gleich fünfundzwanzig. Jetzt noch die Wurzel: r gleich fünf Zentimeter. Fünfundzwanzig ist erst r '
            'Quadrat.',
            f(r'r^2 = \dfrac{V}{\pi \cdot h} = \dfrac{200\pi}{8\pi} = 25', 380, 46, 1.0),
            f(r'r = \sqrt{25}\ \text{cm} = 5\ \text{cm}', 520, 50, '@Wurzel'),
            graf(W, zylbild(5, 8, sz_) + [T(5, 1.5, 'V = 200π cm³,  h = 8 cm', 5, 'middle', 28, False)]))
    f4 = sz('Frage 4',
            'Aus dem Volumen folgt zuerst die Kante: Die dritte Wurzel aus hundertfünfundzwanzig ist fünf. Die '
            'Oberfläche ist sechsmal fünf Quadrat, also hundertfünfzig Quadratzentimeter.',
            f(r'a = \sqrt[3]{125}\ \text{cm} = 5\ \text{cm}', 380, 48, 1.0),
            kette(r'O = 6 \cdot 5^2\ \text{cm}^2', r' = 150\ \text{cm}^2', 490, 48, '@Oberfläche', '@hundertfünfzig'))
    Gb = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
    Eb, Fb = prisma(Gb, 6)
    sb = mitte_auf(Sicht(30, 26, k=0.72), Eb, (5, 5))
    Pb = [sb.p(q) for q in Eb]
    f5 = sz('Frage 5',
            'Oben und unten fällt je ein Kreis weg: zweimal Pi mal eins Quadrat, also zwei Pi. Dazu kommt die '
            'Innenwand des Lochs, ein Zylindermantel: zwei Pi mal eins mal sechs gleich zwölf Pi. Die Oberfläche '
            'wächst um zehn Pi, rund einunddreissig Komma vier zwei Quadratzentimeter.',
            f(r'\text{weg: } 2 \cdot \pi \cdot 1^2 = 2\pi', 360, 46, 1.0),
            f(r'\text{dazu: } 2\pi \cdot 1 \cdot 6 = 12\pi', 460, 46, '@Dazu'),
            kette(r'12\pi - 2\pi = 10\pi', r' \approx 31.42\ \text{cm}^2', 570, 46, '@zehn', '@rund'),
            graf(W, koerper(Eb, Fb, sb) + bohrung(sb, (0, 0, 0), 1, 6) + [
                lbl(Pb, 0, 1, '6 cm', -0.1, -0.5), T(5, 8.9, 'Bohrung: r = 1 cm', 5, 'middle', 26, False)]))
    fragen = [
        wahl('Frage 1', 'V = G · h. Wie berechnest du die Höhe h?', ['h = V : G', 'h = G : V', 'h = V · G'], 0,
             {0: 'Ja.', 1: 'Zähler und Nenner vertauscht.', 2: 'Teile durch G.'},
             'Volumen gleich Grundfläche mal Höhe. Wie berechnest du die Höhe?',
             {1: 'Zähler und Nenner sind vertauscht.', 2: 'Teile durch die Grundfläche.'}),
        wahl('Frage 2', 'Wie lang ist die dritte Kante c dieses Quaders?', ['5 cm', '72 cm', '40 cm'], 0,
             {0: 'Ja.', 1: 'Das ist die Grundfläche.', 2: 'Teile durch beide Kanten.'},
             'Wie lang ist die dritte Kante c dieses Quaders?',
             {1: 'Zweiundsiebzig ist die Grundfläche.', 2: 'Teile durch beide Kanten, nicht nur durch eine.'}, k=0),
        wahl('Frage 3', 'Wie gross ist der Radius dieses Zylinders?', ['5 cm', '25 cm', '12.5 cm'], 0,
             {0: 'Ja.', 1: 'Ein Schritt fehlt noch.', 2: 'Halbieren ist hier falsch.'},
             'Wie gross ist der Radius dieses Zylinders?',
             {1: 'Ein Schritt fehlt noch.', 2: 'Halbieren ist hier falsch.'}),
        wahl('Frage 4', 'Ein Würfel hat das Volumen 125 cm³. Wie gross ist seine Oberfläche?', ['150 cm²', '25 cm²', '750 cm²'], 0,
             {0: 'Ja.', 1: 'Das ist nur eine der sechs Flächen.', 2: 'Zuerst die Kante bestimmen.'},
             'Ein Würfel hat das Volumen hundertfünfundzwanzig Kubikzentimeter. Wie gross ist seine Oberfläche?',
             {1: 'Das ist nur eine der sechs Flächen.', 2: 'Bestimme zuerst die Kante.'}, k=2),
        wahl('Frage 5', 'Der Würfel wird durchbohrt. Seine Oberfläche wird …', ['grösser', 'kleiner', 'nicht anders'], 0,
             {0: 'Ja.', 1: 'Was fällt weg, was kommt dazu?', 2: 'Was fällt weg, was kommt dazu?'},
             'Der Würfel wird durchbohrt. Wie ändert sich seine Oberfläche?',
             {1: 'Überleg: Was fällt weg, und was kommt dazu?', 2: 'Überleg: Was fällt weg, und was kommt dazu?'}),
    ]
    clip('kontrolle-rueckwaerts', 10, 'Kontrolle: rückwärts rechnen und zusammensetzen',
         'Fünf Fragen: die Volumenformel nach der Höhe und nach dem Radius auflösen, vom Volumen eines Würfels zur '
         'Oberfläche, die Oberfläche eines durchbohrten Würfels.',
         ['Formel umstellen', 'Radius', 'Würfel', 'Kontrollfragen'], [f1, f2, f3, f4, f5], fragen, 'Kontrollclip')


CLIPS = [clip_prisma, clip_kontrolle_prisma, clip_volumen, clip_kontrolle_volumen, clip_zylinder, clip_kontrolle_zylinder,
         clip_schief, clip_kontrolle_schief, clip_rueckwaerts, clip_kontrolle_rueckwaerts]

if __name__ == '__main__':
    for c in CLIPS:
        c()
    json.dump({k: [[n_, round(x, 3), round(y, 3), e] for n_, x, y, e in v] for k, v in KLICKPUNKTE.items()},
              open(HIER + 'klickpunkte.json', 'w'), ensure_ascii=False, indent=1)
    if FEHLT and WZ:
        print('Anker ohne gemessenes Wort (geschätzt):')
        for x in FEHLT:
            print('  ', x)
    if os.environ.get('ANKER'):
        for x in ANKER:
            print(x)
