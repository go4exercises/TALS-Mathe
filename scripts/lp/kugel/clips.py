"""Erzeugt die zehn Drehbücher des Leitprogramms Kugel und zusammengesetzte Körper (SP 4.2c, 27.12.2026).

  python3 scripts/lp/kugel/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clip-fragen-ton.py → kuerzen.py →
build-clips.py (je mit Namensfilter s4-2c-lp-…). Nach der Vertonung den Sprechertext nicht mehr ändern.

Die Helfer bis `clip` stammen aus dem Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/clips.py):
Rechnung und Notizen links (x 150), die Figur rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren",
"achsen": false, ohne Karo.

Rotationskörper: Ansicht von schräg oben mit der Blickhöhe EL. Ein waagrechter Kreis mit Radius q in der Höhe z wird
zur Ellipse mit der Mitte (0 | z · cos EL) und den Halbachsen q und q · sin EL (Helfer KE); der Umriss einer Kugel
bleibt ein Kreis. Verdecktes ist gestrichelt und dünn. Bewegung: Der Schnitt wandert durch Halbkugel und
Vergleichskörper (`lauf`: Stützpunkte alle 0.05 s, denn der Radius des Schnittkreises hängt nicht linear an der Höhe);
Teile eines Körpers rücken auseinander (eine Verschiebung, linear).

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (bei Fragen
ohne Bild nichts); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort). Nur Wahlfragen, keine Klickfragen.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Kugel und ihr Radius r                                     \\fa{…}
  2 orange = Schnittkreis, Schnittfläche und ihr Radius a                   \\fb{…}
  3 grün   = die Höhe h                                                     \\fc{…}
  4 rot    = Fehler; Flächen, die im zusammengesetzten Körper innen liegen  \\fd{…}
  5 Tinte  = neutral (Vergleichskörper, Beschriftung, Hilfslinien)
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
PRAEFIX = 's4-2c-lp-'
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
         'schlagworte': schlag, 'themenbereich': 'Stereometrie · Kugel',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-2c'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-27',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Kugel sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms kugel; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')


W = dict(geo(0, 0, 10), raster=False)
EL = 20.0
SE, CE = math.sin(rad(EL)), math.cos(rad(EL))


# ---------------------------------------------------------------- Rotationskörper
def ELL(c, a, b, w0=0.0, w1=360.0, n_=48):
    """Punkte einer Ellipse um c mit den Halbachsen a, b von w0 bis w1 (Grad)."""
    return [(c[0] + a * math.cos(rad(w0 + (w1 - w0) * i / n_)), c[1] + b * math.sin(rad(w0 + (w1 - w0) * i / n_))) for i in range(n_ + 1)]


def KE(o, k, z, q, w0=0.0, w1=360.0, n_=48):
    """Waagrechter Kreis mit Radius q in der Höhe z über dem Fusspunkt o (Zentimeter; k Fenstereinheiten je Zentimeter)."""
    return ELL((o[0], o[1] + k * z * CE), k * q, k * q * SE, w0, w1, n_)


def zug(pts, farbe=5, dicke=3, **kw):
    return [S(pts[i], pts[i + 1], farbe, dicke=dicke, **kw) for i in range(len(pts) - 1)]


def strichel(pts, farbe=5, dicke=2, **kw):
    """Verdeckte Linie: jedes zweite Stück."""
    return [S(pts[i], pts[i + 1], farbe, dicke=dicke, **kw) for i in range(0, len(pts) - 1, 2)]


def alle(figs, **kw):
    return [mit(x, **kw) for x in figs]


def halbkugel(o, k, r, fu=0.12, unten=False):
    """Halbkugel über (oder, unten=True, unter) dem Kreis um o: Umriss und verdeckte Hälfte des Randkreises."""
    if unten:
        return [V(ELL(o, k * r, k * r, 180, 360, 36) + KE(o, k, 0, r, 0, 180, 36)[1:-1], 1, fu, dicke=4)] + zug(KE(o, k, 0, r, 180, 360, 24), 1, 3)
    return [V(ELL(o, k * r, k * r, 0, 180, 36) + KE(o, k, 0, r, 180, 360, 36)[1:-1], 1, fu, dicke=4)] + strichel(KE(o, k, 0, r, 0, 180, 24), 1)


def zylinder(o, k, r, h, fu=0.08, farbe=5, deckel=True):
    figs = [V(KE(o, k, 0, r, 180, 360, 36) + KE(o, k, h, r, 0, 180, 36), farbe, fu, dicke=4)] + strichel(KE(o, k, 0, r, 0, 180, 24), farbe)
    if deckel:
        figs += zug(KE(o, k, h, r, 180, 360, 24), farbe, 3)
    return figs


def kegellinien(o, k, r, h, farbe=5):
    """Umrisslinien eines Kegels mit der Spitze in o und dem Grundkreis (Radius r) in der Höhe h, verdeckt."""
    t = -math.degrees(math.asin(min(1.0, r * SE / (h * CE))))
    T1 = (o[0] + k * r * math.cos(rad(t)), o[1] + k * h * CE + k * r * SE * math.sin(rad(t)))
    return [S(o, T1, farbe, True, 2), S(o, (2 * o[0] - T1[0], T1[1]), farbe, True, 2)]


def vergleich(o, k, r):
    """Zylinder mit Radius r und Höhe r, aus dem ein Kegel mit der Spitze unten herausgenommen ist."""
    return zylinder(o, k, r, r) + kegellinien(o, k, r, r)


def kreis_pts(o, k, r, h):
    return [r3(p) for p in KE(o, k, h, math.sqrt(max(0.0, r * r - h * h)))[:-1]]


def ring_pts(o, k, r, h):
    return [r3(p) for p in KE(o, k, h, r) + KE(o, k, h, h)[::-1]]


def innen_pts(o, k, r, h):
    return [r3(p) for p in KE(o, k, h, h)[:-1]]


def aussen_pts(o, k, r, h):
    return [r3(p) for p in KE(o, k, h, r)[:-1]]


def lauf(wort, dauer, h0, h1, fn):
    """Stützpunkte alle 0.05 s: Die Höhe läuft weich von h0 nach h1, fn(h) liefert die Punkte."""
    n_ = max(1, int(round(dauer / 0.05)))
    return [['%s+%.2f' % (wort, i * dauer / n_), {'punkte': fn(h0 + (h1 - h0) * weich(i / n_))}] for i in range(n_ + 1)]


def schnitte(o1, o2, k, r, h, wort=None, dauer=0.0, h1=None, dann=None, **kw):
    """Schnitt in der Höhe h durch Halbkugel (o1) und Vergleichskörper (o2); mit wort wandert er in dauer Sekunden nach h1,
    mit dann=(wort, dauer, h2) danach weiter nach h2."""
    teile = [(kreis_pts, o1, dict(farbe=2, fuellung=0.35, dicke=3)), (ring_pts, o2, dict(farbe=2, fuellung=0.35, dicke=0)),
             (aussen_pts, o2, dict(farbe=2, fuellung=0, dicke=3)), (innen_pts, o2, dict(farbe=2, fuellung=0, dicke=3))]
    figs = []
    for fn, o, stil in teile:
        fg = dict(art='vieleck', punkte=fn(o, k, r, h), **stil)
        if wort:
            fg['bewegung'] = lauf(wort, dauer, h, h1, lambda x, fn=fn, o=o: fn(o, k, r, x))
            if dann:
                fg['bewegung'] += lauf(dann[0], dann[1], h1, dann[2], lambda x, fn=fn, o=o: fn(o, k, r, x))
        fg.update(kw)
        figs.append(fg)
    return figs


def kugel(m, R, fu=0.10, farbe=1, **kw):
    """Kugel als Kreis mit einem Äquator (vorn voll, hinten gestrichelt)."""
    return alle([KR(m, R, farbe, fu, 4)] + zug(ELL(m, R, 0.3 * R, 180, 360, 24), farbe, 2) + strichel(ELL(m, R, 0.3 * R, 0, 180, 24), farbe), **kw)


def querschnitt(m, k, r, h):
    """Querschnitt einer Kugel mit dem Schnitt in der Höhe h unter dem Pol: Mittelpunkt, Fusspunkt, Randpunkte, Pol, halber Öffnungswinkel."""
    phi = math.degrees(math.acos((r - h) / r))
    F = (m[0], m[1] + k * (r - h))
    a = k * math.sqrt(h * (2 * r - h))
    return dict(F=F, P=(F[0] + a, F[1]), Q=(F[0] - a, F[1]), N=(m[0], m[1] + k * r), w0=90 - phi, w1=90 + phi)


# ================================================================ Kapitel 1: das Volumen der Kugel
O1, O2, K1 = (2.5, 3.9), (7.5, 3.9), 0.46          # Fusspunkte von Halbkugel und Vergleichskörper, r = 5 cm


def paar_bild(r=5, k=K1):
    return halbkugel(O1, k, r) + vergleich(O2, k, r) + [
        T(O1[0], 7.9, 'Halbkugel', 1, 'middle', 28, False), T(O2[0], 7.9, 'Zylinder ohne Kegel', 5, 'middle', 28, False)]


def dreieck_links(h, a_txt='a', r_txt='r', h_txt='h', k=K1, r=5, **kw):
    """Hilfsdreieck in der Halbkugel: Höhe h grün, Radius a des Schnittkreises orange, Kugelradius blau."""
    a = math.sqrt(r * r - h * h)
    F, P = (O1[0], O1[1] + k * h * CE), (O1[0] + k * a, O1[1] + k * h * CE)
    return alle([S(O1, F, 3, dicke=6), S(F, P, 2, dicke=6), S(O1, P, 1, dicke=5), PKT(O1, 1, 0.08),
                 T(O1[0] - 0.18, (O1[1] + F[1]) / 2 - 0.1, h_txt, 3, 'end', 30), T((F[0] + P[0]) / 2, F[1] + 0.22, a_txt, 2, 'middle', 30),
                 T((O1[0] + P[0]) / 2 + 0.25, (O1[1] + P[1]) / 2 - 0.42, r_txt, 1, 'middle', 30)], **kw)


def masse_rechts(h, r_txt='r', h_txt='h', k=K1, r=5, **kw):
    """Am Ring: äusserer Radius blau, innerer Radius (gleich der Höhe) grün."""
    F = (O2[0], O2[1] + k * h * CE)
    return alle([S(F, (F[0] + k * r, F[1]), 1, dicke=5), S(F, (F[0] - k * h, F[1]), 3, dicke=6),
                 T(F[0] + k * r * 0.6, F[1] + 0.22, r_txt, 1, 'middle', 30), T(F[0] - k * h / 2, F[1] + 0.22, h_txt, 3, 'middle', 30)], **kw)


def clip_volumen():
    M, RK = (5, 4.9), 3.1
    s1 = sz('Die Kugel',
            'Bei einer Kugel sind alle Punkte der Oberfläche vom Mittelpunkt gleich weit entfernt. Dieser Abstand ist der '
            'Radius. Ein ebener Schnitt durch den Mittelpunkt ist ein Grosskreis. Jeder andere ebene Schnitt ist ein '
            'kleinerer Kreis. Wie viel fasst eine Kugel? Schichten wie beim Zylinder helfen hier nicht weiter, denn jede '
            'Schicht ist anders gross. Es hilft ein Vergleich.',
            n('Kugel', 270, 'blau', 60, ein=0.4),
            f(r'\fa{r}\text{: Radius}', 390, 50, '@Radius'),
            f(r'\fb{\text{Grosskreis}}\text{: Schnitt durch } M', 490, 46, '@Grosskreis'),
            n('jeder andere Schnitt:|ein kleinerer Kreis', 600, 'orange', 42, ein='@kleinerer'),
            graf(W, [KR(M, RK, 1, 0.10, 4), PKT(M, 1, 0.09), T(M[0] - 0.3, M[1] - 0.35, 'M', 5, 'middle', 30),
                     mit(S(M, (M[0] + RK, M[1]), 1, dicke=6), ein='@Radius'), mit(T(M[0] + RK / 2, M[1] - 0.45, 'r', 1, 'middle', 34), ein='@Radius'),
                     mit(V(ELL(M, RK, 0.3 * RK)[:-1], 2, 0.22, dicke=3), ein='@Grosskreis'),
                     mit(V(ELL((M[0], M[1] + 2.0), math.sqrt(RK * RK - 4.0), 0.3 * math.sqrt(RK * RK - 4.0))[:-1], 2, 0.22, dicke=3), ein='@kleinerer')]))
    s2 = sz('Der Vergleich',
            'Nimm eine Halbkugel mit fünf Zentimeter Radius. Daneben steht ein Zylinder, gleich breit und gleich hoch: '
            'Radius fünf, Höhe fünf Zentimeter. Aus ihm wird ein Kegel herausgenommen, mit der Spitze unten. Jetzt wandert '
            'ein waagrechter Schnitt durch beide Körper, immer auf gleicher Höhe.',
            f(r'\text{Halbkugel: } \fa{r = 5\ \text{cm}}', 290, 46, '@Nimm+0.7'),
            f(r'\text{Zylinder: } \fa{r = 5\ \text{cm}},\ h = 5\ \text{cm}', 390, 46, '@Zylinder'),
            n('ohne den Kegel|mit der Spitze unten', 500, 'blau', 44, ein='@herausgenommen-0.3'),
            n('ein Schnitt auf gleicher Höhe', 660, 'orange', 44, ein='@wandert'),
            graf(W, alle(halbkugel(O1, K1, 5), ein='@Nimm+0.7') + alle(zylinder(O2, K1, 5, 5), ein='@Zylinder') + alle(kegellinien(O2, K1, 5, 5), ein='@herausgenommen-0.3')
                 + [mit(T(O1[0], 7.9, 'Halbkugel', 1, 'middle', 28, False), ein='@Nimm+0.7'), mit(T(O2[0], 7.9, 'Zylinder ohne Kegel', 5, 'middle', 28, False), ein='@herausgenommen-0.3')]
                 + schnitte(O1, O2, K1, 5, 0.0, '@wandert', 3.6, 4.4, ein='@wandert')))
    s3 = sz('Schnitt in der Höhe drei',
            'In drei Zentimeter Höhe ist der Schnitt durch die Halbkugel ein Kreis. Sein Radius folgt aus dem Satz des '
            'Pythagoras: fünf Quadrat minus drei Quadrat gleich sechzehn. Die Kreisfläche misst sechzehn Pi. Beim '
            'Vergleichskörper ist der Schnitt ein Ring. Aussen hat er den Radius fünf. Innen fehlt der Kegel. Der Kegel '
            'ist so hoch wie sein Radius, darum ist der innere Radius gleich der Höhe, also drei. Die Ringfläche ist '
            'fünfundzwanzig Pi minus neun Pi. Das sind wieder sechzehn Pi.',
            f(r'\fb{a}^2 = \fa{5}^2 - \fc{3}^2 = 16', 290, 50, '@Pythagoras'),
            f(r'\text{Kreis: } \pi \cdot \fb{a}^2 = 16\pi', 390, 50, '@Kreisfläche'),
            f(r'\text{Ring: } \pi \cdot \fa{5}^2 - \pi \cdot \fc{3}^2', 540, 50, '@Ringfläche'),
            f(r'= 25\pi - 9\pi = 16\pi', 630, 50, '@wieder'),
            graf(W, paar_bild() + schnitte(O1, O2, K1, 5, 3.0) + dreieck_links(3, 'a', '5', '3', ein='@Radius') + masse_rechts(3, '5', '3', ein='@Aussen')))
    s4 = sz('In jeder Höhe',
            'Das ist kein Zufall. In jeder Höhe misst der Kreis Pi mal, r Quadrat minus h Quadrat. Der Ring misst Pi r '
            'Quadrat minus Pi h Quadrat. Das ist dasselbe. Zum Beispiel in vier Zentimeter Höhe: beide Male neun Pi. '
            'Die Schnittflächen sind in jeder Höhe gleich gross. Nach dem Prinzip von Cavalieri haben die beiden Körper '
            'darum dasselbe Volumen.',
            f(r'\text{Kreis: } \pi \cdot (\fa{r}^2 - \fc{h}^2)', 290, 50, '@Kreis'),
            f(r'\text{Ring: } \pi \fa{r}^2 - \pi \fc{h}^2', 390, 50, '@Ring'),
            n('in jeder Höhe gleich gross', 510, 'orange', 46, ein='@jeder#2'),
            n('Cavalieri: gleiches Volumen', 620, 'blau', 46, ein='@Cavalieri'),
            graf(W, paar_bild() + schnitte(O1, O2, K1, 5, 3.0, '@Beispiel', 1.6, 4.0, dann=('@Schnittflächen', 3.6, 0.5))))
    s5 = sz('Die Formel',
            'Das Volumen des Vergleichskörpers kennst du: Zylinder minus Kegel. Der Zylinder fasst Pi r Quadrat mal r. '
            'Der Kegel fasst einen Drittel davon. Es bleiben zwei Drittel Pi r hoch drei. So viel fasst auch die '
            'Halbkugel. Die ganze Kugel fasst das Doppelte: vier Drittel Pi r hoch drei.',
            f(r'\pi \fa{r}^2 \cdot \fa{r} - \tfrac{1}{3}\pi \fa{r}^2 \cdot \fa{r}', 290, 48, '@Zylinder#2'),
            f(r'V_{\text{Halbkugel}} = \tfrac{2}{3}\pi \fa{r}^3', 410, 50, '@bleiben'),
            f(r'V_{\text{Kugel}} = \tfrac{4}{3}\pi \fa{r}^3', 560, 64, '@Doppelte'),
            graf(W, paar_bild()))
    MB, RB = (5, 4.8), 3.0
    s6 = sz('Ein Beispiel',
            'Ein Ball hat den Durchmesser vierundzwanzig Zentimeter. In die Formel gehört der Radius, also zwölf Zentimeter. '
            'Vier Drittel Pi mal zwölf hoch drei gibt zweitausenddreihundertvier Pi. Das sind rund '
            'siebentausendzweihundertachtunddreissig Komma zwei drei Kubikzentimeter, gut sieben Liter. Gerechnet wird '
            'mit der Pi-Taste, gerundet erst am Schluss.',
            f(r'd = 24\ \text{cm} \;\Rightarrow\; \fa{r = 12\ \text{cm}}', 290, 48, '@Radius'),
            kette(r'V = \tfrac{4}{3}\pi \cdot \fa{12}^3', r' = 2304\pi', 400, 48, '@Vier', '@zweitausenddreihundertvier'),
            f(r'\approx 7238.23\ \text{cm}^3', 500, 48, '@rund'),
            f(r'\approx 7.24\ \text{L}', 590, 48, '@gut'),
            n('π-Taste, erst am Schluss runden', 700, 'blau', 40, ein='@Taste'),
            graf(W, kugel(MB, RB) + [S((MB[0] - RB, MB[1]), (MB[0] + RB, MB[1]), 5, True, 2),
                                    T(MB[0], MB[1] + RB + 0.4, 'd = 24 cm', 5, 'middle', 28, False),
                                    mit(S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), ein='@Radius'), mit(PKT(MB, 1, 0.09), ein='@Radius'),
                                    mit(T(MB[0] + RB / 2, MB[1] + 0.3, '12 cm', 1, 'middle', 28, False), ein='@Radius')]))
    clip('volumen', 1, 'Das Volumen der Kugel: Schnitt für Schnitt',
         'Ein Schnitt wandert durch eine Halbkugel und durch einen Zylinder, aus dem ein Kegel herausgenommen ist. In '
         'jeder Höhe sind die Schnittflächen gleich gross; nach Cavalieri folgt die Formel für das Kugelvolumen.',
         ['Kugel', 'Volumen', 'Cavalieri', 'Halbkugel', 'Grosskreis'], [s1, s2, s3, s4, s5, s6, JETZT_DU])


def clip_kontrolle_volumen():
    k, r, h = 0.3, 10, 6
    o = (5, 3.4)
    a = 8
    F, P = (o[0], o[1] + k * h * CE), (o[0] + k * a, o[1] + k * h * CE)
    hk = halbkugel(o, k, r) + [dict(art='vieleck', punkte=kreis_pts(o, k, r, h), farbe=2, fuellung=0.3, dicke=3),
                               S(o, F, 3, dicke=6), S(o, P, 1, dicke=5), PKT(o, 1, 0.08),
                               T(o[0] - 0.2, (o[1] + F[1]) / 2 - 0.1, '6 cm', 3, 'end', 28, False),
                               T((o[0] + P[0]) / 2 + 0.75, (o[1] + P[1]) / 2 - 0.5, '10 cm', 1, 'middle', 28, False)]
    f1 = sz('Frage 1',
            'Kugelradius, Höhe und der Radius des Schnittkreises bilden ein rechtwinkliges Dreieck. Die Hypotenuse ist '
            'der Kugelradius. Hundert minus sechsunddreissig gleich vierundsechzig, die Wurzel davon ist acht Zentimeter.',
            kette(r'\fb{a}^2 = \fa{10}^2 - \fc{6}^2', r' = 64', 380, 50, 1.0, '@gleich'),
            f(r'\fb{a = 8\ \text{cm}}', 500, 56, '@Wurzel'),
            graf(W, hk + [S(F, P, 2, dicke=6), T((F[0] + P[0]) / 2, F[1] + 0.25, 'a', 2, 'middle', 32)]))
    vk = vergleich(o, k, r) + [dict(art='vieleck', punkte=ring_pts(o, k, r, h), farbe=2, fuellung=0.3, dicke=0),
                               dict(art='vieleck', punkte=aussen_pts(o, k, r, h), farbe=2, fuellung=0, dicke=3),
                               dict(art='vieleck', punkte=innen_pts(o, k, r, h), farbe=2, fuellung=0, dicke=3),
                               S(F, (F[0] + k * r, F[1]), 1, dicke=5), T(F[0] + k * r * 0.62, F[1] + 0.25, '10 cm', 1, 'middle', 28, False),
                               S((o[0] + k * r + 0.35, o[1]), (o[0] + k * r + 0.35, F[1]), 3, dicke=6),
                               T(o[0] + k * r + 0.5, (o[1] + F[1]) / 2, '6 cm', 3, 'start', 28, False)]
    f2 = sz('Frage 2',
            'Der Kegel ist so hoch wie sein Radius. In sechs Zentimeter Höhe hat das Loch darum den Radius sechs. Die Ringfläche '
            'ist hundert Pi minus sechsunddreissig Pi, also vierundsechzig Pi. Das ist genau die Fläche des Schnittkreises '
            'der Halbkugel in derselben Höhe.',
            f(r'\pi \cdot \fa{10}^2 - \pi \cdot \fc{6}^2', 380, 50, 1.0),
            f(r'= 100\pi - 36\pi = 64\pi\ \text{cm}^2', 480, 50, '@hundert'),
            n('wie der Kreis in der Halbkugel', 610, 'orange', 42, ein='@genau'),
            graf(W, vk + [mit(S(F, (F[0] - k * h, F[1]), 3, dicke=6), ein=1.0), mit(T(F[0] - k * h / 2, F[1] + 0.25, '6 cm', 3, 'middle', 28, False), ein=1.0)]))
    f3 = sz('Frage 3',
            'Der Zylinder fasst Pi r hoch drei, der Kegel einen Drittel davon. Es bleiben zwei Drittel Pi r hoch drei. '
            'So viel fasst die Halbkugel. Vier Drittel wären die ganze Kugel.',
            kette(r'\pi \fa{r}^3 - \tfrac{1}{3}\pi \fa{r}^3', r' = \tfrac{2}{3}\pi \fa{r}^3', 380, 52, 1.0, '@bleiben'),
            n('Halbkugel', 500, 'blau', 46, ein='@Halbkugel'),
            f(r'\text{ganze Kugel: } \tfrac{4}{3}\pi \fa{r}^3', 610, 46, '@Vier'))
    MB, RB = (5, 4.8), 2.6
    f4 = sz('Frage 4',
            'In die Formel gehört der Radius, die Hälfte des Durchmessers: eins Komma fünf Zentimeter. Vier Drittel Pi mal '
            'eins Komma fünf hoch drei gibt vier Komma fünf Pi, rund vierzehn Komma eins vier Kubikzentimeter.',
            f(r'\fa{r = 1.5\ \text{cm}}', 360, 52, '@Durchmessers+0.8'),
            kette(r'V = \tfrac{4}{3}\pi \cdot \fa{1.5}^3', r' = 4.5\pi', 470, 48, '@Vier', '@vier#2'),
            f(r'\approx 14.14\ \text{cm}^3', 570, 48, '@rund'),
            graf(W, kugel(MB, RB) + [S((MB[0] - RB, MB[1]), (MB[0] + RB, MB[1]), 5, True, 2), T(MB[0], MB[1] + RB + 0.4, 'd = 3 cm', 5, 'middle', 28, False),
                                    mit(S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), ein=1.0), mit(T(MB[0] + RB / 2, MB[1] + 0.3, '1.5 cm', 1, 'middle', 28, False), ein='@Durchmessers+0.8')]))
    fragen = [
        wahl('Frage 1', 'Wie gross ist der Radius a des Schnittkreises?', ['8 cm', '4 cm', '6 cm'], 0,
             {0: 'Ja.', 1: 'Rechne mit Pythagoras.', 2: 'Das ist die Höhe.'},
             'Wie gross ist der Radius a des Schnittkreises?',
             {1: 'Rechne mit Pythagoras, nicht mit der Differenz.', 2: 'Sechs ist die Höhe.'}, k=1),
        wahl('Frage 2', 'Wie gross ist die Ringfläche in dieser Höhe?', ['64π cm²', '36π cm²', '100π cm²'], 0,
             {0: 'Ja.', 1: 'Das ist die Fläche des Lochs.', 2: 'Zieh das Loch noch ab.'},
             'Wie gross ist die Ringfläche in dieser Höhe?',
             {1: 'Das ist die Fläche des Lochs.', 2: 'Zieh das Loch noch ab.'}, k=2),
        wahl('Frage 3', 'Zylinder minus Kegel: πr³ − ⅓ πr³. Welchem Körper entspricht das?', ['der Halbkugel', 'der Kugel', 'dem Kegel'], 0,
             {0: 'Ja.', 1: 'Die ganze Kugel fasst doppelt so viel.', 2: 'Der Kegel ist schon abgezogen.'},
             'Zylinder minus Kegel: Pi r hoch drei minus ein Drittel Pi r hoch drei. Welchem Körper entspricht dieses Volumen?',
             {1: 'Die ganze Kugel fasst doppelt so viel.', 2: 'Der Kegel ist schon abgezogen.'}, k=0),
        wahl('Frage 4', 'Wie gross ist das Volumen dieser Kugel?', ['4.5π cm³', '36π cm³', '2.25π cm³'], 0,
             {0: 'Ja.', 1: 'Nimm den Radius.', 2: 'Das ist erst die Halbkugel.'},
             'Wie gross ist das Volumen dieser Kugel?',
             {1: 'Nimm den Radius, nicht den Durchmesser.', 2: 'Das ist erst die Halbkugel.'}, k=1),
    ]
    clip('kontrolle-volumen', 2, 'Kontrolle: Schnittflächen und Kugelvolumen',
         'Vier Fragen: der Radius eines Schnittkreises, die Ringfläche im Vergleichskörper, Zylinder minus Kegel und das '
         'Volumen einer Kugel, von der der Durchmesser gegeben ist.',
         ['Kugel', 'Schnittkreis', 'Cavalieri', 'Kontrollfragen'], [f1, f2, f3, f4], fragen, 'Kontrollclip')


# ================================================================ Kapitel 2: Oberfläche und Radius
def kugel_im_zylinder(o, k, r):
    """Kugel im engsten Zylinder: o ist der Fusspunkt des Zylinders."""
    m = (o[0], o[1] + k * r * CE)
    return dict(m=m, zyl=zylinder(o, k, r, 2 * r, fu=0.05), kugel=[KR(m, k * r, 1, 0.12, 4)] + zug(ELL(m, k * r, k * r * SE, 180, 360, 24), 1, 2) + strichel(ELL(m, k * r, k * r * SE, 0, 180, 24), 1))


def clip_oberflaeche():
    M, RK = (5, 4.9), 3.1
    keile = [SEK(M, RK, w, w + 15, 1, 0.0, 2) for w in range(0, 360, 15)]
    s1 = sz('Viele Pyramiden',
            'Wie gross ist die Oberfläche einer Kugel? Denk dir die Kugel in sehr viele schmale Pyramiden zerlegt. Ihre '
            'Spitzen liegen alle im Mittelpunkt. Ihre Grundflächen bedecken zusammen die ganze Oberfläche. Jede Pyramide '
            'ist so hoch wie der Radius. Eine Pyramide fasst einen Drittel mal Grundfläche mal Höhe. Alle zusammen '
            'fassen darum einen Drittel mal Oberfläche mal Radius.',
            n('viele schmale Pyramiden', 270, 'blau', 48, ein='@Pyramiden'),
            f(r'\text{Spitzen in } M', 380, 46, '@Spitzen'),
            f(r'\text{Höhe} = \fa{r}', 470, 46, '@hoch'),
            f(r'V = \tfrac{1}{3} \cdot O \cdot \fa{r}', 600, 60, '@Alle#2'),
            graf(W, [KR(M, RK, 1, 0.08, 4), PKT(M, 1, 0.09)] + alle(keile, ein='@Pyramiden')
                 + [mit(SEK(M, RK, 30, 45, 1, 0.45, 3), ein='@Jede'), mit(T(M[0] + 1.95, M[1] + 0.75, 'r', 1, 'middle', 32), ein='@hoch')]))
    s2 = sz('Die Formel',
            'Das Volumen der Kugel kennst du schon: vier Drittel Pi r hoch drei. Setz beides gleich und löse nach der '
            'Oberfläche auf: Sie ist dreimal das Volumen, geteilt durch den Radius. Das gibt vier Pi r Quadrat. Pi r '
            'Quadrat ist die Fläche eines Grosskreises. Die Kugeloberfläche ist also genau so gross wie vier Grosskreise.',
            f(r'\tfrac{1}{3} \cdot O \cdot \fa{r} = \tfrac{4}{3}\pi \fa{r}^3', 290, 50, '@gleich'),
            f(r'O = 4\pi \fa{r}^2', 430, 68, '@gibt'),
            n('so gross wie|vier Grosskreise', 570, 'orange', 46, ein='@genau'),
            graf(W, [KR(M, RK, 1, 0.10, 4), PKT(M, 1, 0.09), S(M, (M[0] + RK, M[1]), 1, dicke=6), T(M[0] + RK / 2, M[1] - 0.45, 'r', 1, 'middle', 34),
                     mit(V(ELL(M, RK, 0.3 * RK)[:-1], 2, 0.22, dicke=3), ein='@Grosskreises')]))
    kz = kugel_im_zylinder((5, 2.1), 0.6, 5)
    s3 = sz('Der engste Zylinder',
            'Stell die Kugel in den engsten Zylinder, der sie umschliesst. Er hat denselben Radius und ist so hoch wie '
            'die Kugel, also zwei r. Sein Mantel ist Umfang mal Höhe: zwei Pi r mal zwei r. Das gibt vier Pi r Quadrat. '
            'Die Kugel hat genau die gleiche Oberfläche wie der Mantel dieses Zylinders. Ein Beispiel: Bei zehn '
            'Zentimeter Radius sind es vierhundert Pi, rund zwölfhundertsechsundfünfzig Komma sechs vier '
            'Quadratzentimeter.',
            kette(r'M_{\text{Zylinder}} = 2\pi \fa{r} \cdot 2\fa{r}', r' = 4\pi \fa{r}^2', 290, 46, '@Mantel', '@gibt'),
            n('Kugeloberfläche = Mantel|des engsten Zylinders', 420, 'blau', 44, ein='@genau'),
            kette(r'\fa{r = 10\ \text{cm}}{:}\quad O = 400\pi', r' \approx 1256.64\ \text{cm}^2', 600, 42, '@Beispiel', '@rund'),
            graf(W, kz['kugel'] + [PKT(kz['m'], 1, 0.08), S(kz['m'], (kz['m'][0] + 3.0, kz['m'][1]), 1, dicke=5), T(kz['m'][0] + 1.5, kz['m'][1] + 0.28, 'r', 1, 'middle', 32)]
                 + alle(kz['zyl'], ein='@Zylinder')
                 + [mit(S((8.45, 2.1), (8.45, 2.1 + 6 * CE), 3, dicke=6), ein='@hoch'), mit(T(8.65, 2.1 + 3 * CE, '2r', 3, 'start', 32), ein='@hoch')]))
    MB, RB = (5, 4.8), 2.8
    s4 = sz('Vom Radius zurück: Oberfläche',
            'Oft ist die Oberfläche gegeben und der Radius gesucht. Dann löst du die Formel nach dem Radius auf. Ein '
            'Beispiel: Die Oberfläche misst dreihundert Quadratzentimeter. Teile durch vier Pi: r Quadrat ist rund '
            'dreiundzwanzig Komma acht sieben. Zieh die Wurzel: Der Radius ist rund vier Komma acht neun Zentimeter. '
            'Die Gleichung hat auch eine negative Lösung. Ein Radius ist aber eine Länge, darum zählt nur die positive.',
            f(r'O = 300\ \text{cm}^2', 280, 46, '@dreihundert'),
            kette(r'\fa{r}^2 = \dfrac{O}{4\pi} = \dfrac{300}{4\pi}', r' \approx 23.87', 400, 44, '@Teile', '@dreiundzwanzig'),
            f(r'\fa{r} = \sqrt{\dfrac{O}{4\pi}} \approx 4.89\ \text{cm}', 550, 46, '@Wurzel'),
            n('nur die positive Lösung', 690, 'blau', 42, ein='@positive'),
            graf(W, kugel(MB, RB) + [PKT(MB, 1, 0.08), S(MB, (MB[0] + RB, MB[1]), 1, dicke=6),
                                    mit(T(MB[0] + RB / 2, MB[1] + 0.3, 'r = ?', 1, 'middle', 30), aus='@Wurzel'),
                                    mit(T(MB[0] + RB / 2, MB[1] + 0.3, '4.89 cm', 1, 'middle', 28, False), ein='@Wurzel'),
                                    T(MB[0], MB[1] + RB + 0.4, 'O = 300 cm²', 5, 'middle', 28, False)]))
    s5 = sz('Vom Radius zurück: Volumen',
            'Ist das Volumen gegeben, so steht der Radius hoch drei in der Formel. Ein Beispiel: fünfhundert '
            'Kubikzentimeter. Multipliziere mit drei und teile durch vier Pi: r hoch drei ist rund hundertneunzehn Komma '
            'drei sieben. Jetzt braucht es die dritte Wurzel: Der Radius ist rund vier Komma neun zwei Zentimeter. '
            'Rechne dabei mit dem ungerundeten Zwischenwert weiter.',
            f(r'V = 500\ \text{cm}^3', 280, 46, '@Beispiel+0.5'),
            kette(r'\fa{r}^3 = \dfrac{3V}{4\pi} = \dfrac{1500}{4\pi}', r' \approx 119.37', 400, 44, '@Multipliziere', '@hundertneunzehn'),
            f(r'\fa{r} = \sqrt[3]{\dfrac{3V}{4\pi}} \approx 4.92\ \text{cm}', 550, 46, '@dritte'),
            n('Zwischenwert nicht runden', 690, 'blau', 42, ein='@ungerundeten'),
            graf(W, kugel(MB, RB) + [PKT(MB, 1, 0.08), S(MB, (MB[0] + RB, MB[1]), 1, dicke=6),
                                    mit(T(MB[0] + RB / 2, MB[1] + 0.3, 'r = ?', 1, 'middle', 30), aus='@dritte'),
                                    mit(T(MB[0] + RB / 2, MB[1] + 0.3, '4.92 cm', 1, 'middle', 28, False), ein='@dritte'),
                                    T(MB[0], MB[1] + RB + 0.4, 'V = 500 cm³', 5, 'middle', 28, False)]))
    clip('oberflaeche', 3, 'Die Oberfläche der Kugel und der Weg zurück zum Radius',
         'Die Kugel wird in viele Pyramiden mit der Spitze im Mittelpunkt zerlegt; daraus folgt die Formel für die '
         'Oberfläche. Sie ist so gross wie der Mantel des engsten Zylinders. Dann rückwärts: der Radius aus Oberfläche '
         'oder Volumen.',
         ['Kugel', 'Oberfläche', 'Radius', 'dritte Wurzel', 'Zylinder'], [s1, s2, s3, s4, s5, JETZT_DU])


def clip_kontrolle_oberflaeche():
    MB, RB = (5, 4.8), 2.6
    bild = lambda oben: kugel(MB, RB) + [PKT(MB, 1, 0.08), T(MB[0], MB[1] + RB + 0.4, oben, 5, 'middle', 28, False)]
    f1 = sz('Frage 1',
            'Die Oberfläche ist vier Pi r Quadrat: vier Pi mal zwei Quadrat gleich sechzehn Pi Quadratzentimeter. '
            'Vier Pi wäre nur ein Grosskreis.',
            kette(r'O = 4\pi \cdot \fa{2}^2', r' = 16\pi\ \text{cm}^2', 400, 52, 1.0, '@sechzehn'),
            n('ein Grosskreis: 4π cm²', 530, 'orange', 42, ein='@nur'),
            graf(W, bild('r = 2 cm') + [S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), T(MB[0] + RB / 2, MB[1] + 0.3, '2 cm', 1, 'middle', 28, False),
                                        mit(V(ELL(MB, RB, 0.3 * RB)[:-1], 2, 0.22, dicke=3), ein='@nur')]))
    kz = kugel_im_zylinder((5, 2.3), 0.56, 5)
    f2 = sz('Frage 2',
            'Der Mantel des Zylinders ist Umfang mal Höhe: zwei Pi r mal zwei r, also vier Pi r Quadrat. Das ist genau '
            'die Oberfläche der Kugel. Die beiden Flächen sind gleich gross.',
            kette(r'M = 2\pi \fa{r} \cdot 2\fa{r}', r' = 4\pi \fa{r}^2', 380, 50, 1.0, '@also'),
            f(r'O_{\text{Kugel}} = 4\pi \fa{r}^2', 490, 50, '@genau'),
            n('gleich gross', 610, 'blau', 48, ein='@gleich'),
            graf(W, kz['kugel'] + kz['zyl'] + [PKT(kz['m'], 1, 0.08), S(kz['m'], (kz['m'][0] + 2.8, kz['m'][1]), 1, dicke=5), T(kz['m'][0] + 1.4, kz['m'][1] + 0.28, 'r', 1, 'middle', 32),
                                               S((8.25, 2.3), (8.25, 2.3 + 5.6 * CE), 3, dicke=6), T(8.45, 2.3 + 2.8 * CE, '2r', 3, 'start', 32)]))
    f3 = sz('Frage 3',
            'Teile zuerst durch vier Pi: r Quadrat ist sechzehn. Dann die Wurzel: Der Radius ist vier Zentimeter. Es '
            'zählt nur die positive Lösung.',
            f(r'\fa{r}^2 = \dfrac{64\pi}{4\pi} = 16', 380, 50, 1.0),
            f(r'\fa{r = 4\ \text{cm}}', 520, 56, '@Wurzel'),
            graf(W, bild('O = 64π cm²') + [S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), mit(T(MB[0] + RB / 2, MB[1] + 0.3, '4 cm', 1, 'middle', 28, False), ein='@Wurzel')]))
    f4 = sz('Frage 4',
            'Sechsunddreissig Pi gleich vier Drittel Pi r hoch drei. Mal drei, durch vier Pi: r hoch drei ist '
            'siebenundzwanzig. Die dritte Wurzel davon ist drei Zentimeter.',
            kette(r'\fa{r}^3 = \dfrac{3 \cdot 36\pi}{4\pi}', r' = 27', 380, 50, 1.0, '@ist'),
            f(r'\fa{r} = \sqrt[3]{27}\ \text{cm} = 3\ \text{cm}', 520, 50, '@dritte'),
            graf(W, bild('V = 36π cm³') + [S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), mit(T(MB[0] + RB / 2, MB[1] + 0.3, '3 cm', 1, 'middle', 28, False), ein='@dritte')]))
    fragen = [
        wahl('Frage 1', 'Wie gross ist die Oberfläche dieser Kugel?', ['16π cm²', '4π cm²', '8π cm²'], 0,
             {0: 'Ja.', 1: 'Das ist nur ein Grosskreis.', 2: 'Der Radius steht im Quadrat.'},
             'Wie gross ist die Oberfläche dieser Kugel?',
             {1: 'Das ist nur ein Grosskreis.', 2: 'Der Radius steht im Quadrat.'}, k=2),
        wahl('Frage 2', 'Mantel des Zylinders oder Oberfläche der Kugel: Was ist grösser?', ['beide gleich', 'der Mantel', 'die Kugel'], 0,
             {0: 'Ja.', 1: 'Rechne den Mantel aus.', 2: 'Rechne den Mantel aus.'},
             'Die Kugel steckt im engsten Zylinder. Was ist grösser: der Mantel des Zylinders oder die Oberfläche der Kugel?',
             {1: 'Rechne den Mantel aus: Umfang mal Höhe.', 2: 'Rechne den Mantel aus: Umfang mal Höhe.'}, k=1),
        wahl('Frage 3', 'Die Oberfläche ist gegeben. Wie gross ist der Radius?', ['4 cm', '8 cm', '16 cm'], 0,
             {0: 'Ja.', 1: 'Teile zuerst durch 4π.', 2: 'Die Wurzel fehlt noch.'},
             'Die Oberfläche dieser Kugel ist gegeben. Wie gross ist ihr Radius?',
             {1: 'Teile zuerst durch vier Pi.', 2: 'Die Wurzel fehlt noch.'}, k=0),
        wahl('Frage 4', 'Das Volumen ist gegeben. Wie gross ist der Radius?', ['3 cm', '9 cm', '27 cm'], 0,
             {0: 'Ja.', 1: 'Dritte Wurzel, nicht durch drei.', 2: 'Das ist r hoch drei.'},
             'Das Volumen dieser Kugel ist gegeben. Wie gross ist ihr Radius?',
             {1: 'Zieh die dritte Wurzel, statt durch drei zu teilen.', 2: 'Siebenundzwanzig ist r hoch drei.'}, k=2),
    ]
    clip('kontrolle-oberflaeche', 4, 'Kontrolle: Oberfläche und Radius',
         'Vier Fragen: die Oberfläche einer Kugel, der Vergleich mit dem Mantel des engsten Zylinders, der Radius aus der '
         'Oberfläche und der Radius aus dem Volumen.',
         ['Kugel', 'Oberfläche', 'Radius', 'Kontrollfragen'], [f1, f2, f3, f4], fragen, 'Kontrollclip')


# ================================================================ Kapitel 3: Kugelteile
def teile_bild(m, k, r, h, r_txt=None, h_txt=None):
    """Querschnitt: Kreis, Schnittlinie, Pol, Höhenmarke links. Liefert (Figuren, Punkte)."""
    q = querschnitt(m, k, r, h)
    x0 = m[0] - k * r - 0.45
    figs = [KR(m, k * r, 1, 0.0, 4), S(q['Q'], q['P'], 2, dicke=3), PKT(m, 1, 0.08), T(m[0] - 0.32, m[1] - 0.32, 'M', 5, 'middle', 28),
            T(m[0], q['N'][1] + 0.3, 'Pol', 5, 'middle', 26, False)]
    hoehe = [S((x0, q['F'][1]), (x0, q['N'][1]), 3, dicke=6), S((x0 - 0.15, q['F'][1]), (x0 + 0.15, q['F'][1]), 3, dicke=4),
             S((x0 - 0.15, q['N'][1]), (x0 + 0.15, q['N'][1]), 3, dicke=4), T(x0 - 0.2, (q['F'][1] + q['N'][1]) / 2 - 0.1, h_txt or 'h', 3, 'end', 30, h_txt is None)]
    return figs, hoehe, q


def hilfsdreieck(m, q, kat='r − h', a_txt='a', r_txt='r', **kw):
    return alle([S(m, q['F'], 5, dicke=4), S(q['F'], q['P'], 2, dicke=7), S(m, q['P'], 1, dicke=5),
                 RW(q['F'], 270, 0), T(m[0] - 0.15, (m[1] + q['F'][1]) / 2 - 0.1, kat, 5, 'end', 26, False),
                 T((q['F'][0] + q['P'][0]) / 2, q['F'][1] + 0.25, a_txt, 2, 'middle', 30, a_txt == 'a'),
                 T((m[0] + q['P'][0]) / 2 + 0.3, (m[1] + q['P'][1]) / 2 - 0.4, r_txt, 1, 'middle', 30, r_txt == 'r')], **kw)


def clip_kugelteile():
    m, k, r, h = (5.3, 4.2), 3.5 / 13, 13, 8
    figs, hoehe, q = teile_bild(m, k, r, h)
    R = k * r
    s1 = sz('Ein Schnitt, drei Namen',
            'Eine Ebene schneidet von der Kugel ein Stück ab. Die gewölbte Fläche dieses Stücks heisst Kugelkappe. Sie '
            'ist eine Fläche. Der abgeschnittene Körper heisst Kugelsegment. Nimmst du den Kegel dazu, der vom '
            'Schnittkreis zum Mittelpunkt führt, so entsteht der Kugelsektor. Die Höhe misst immer vom Pol bis zur '
            'Schnittebene.',
            f(r'\fa{\text{Kugelkappe}}\text{: Fläche}', 290, 48, '@Kugelkappe'),
            f(r'\fa{\text{Kugelsegment}}\text{: Körper}', 390, 48, '@Kugelsegment'),
            f(r'\fa{\text{Kugelsektor}}\text{: Segment + Kegel}', 490, 46, '@Kugelsektor'),
            f(r'\fc{h}\text{: vom Pol zur Schnittebene}', 620, 44, '@Höhe'),
            graf(W, figs + [mit(BOG(m, R, q['w0'], q['w1'], 1, 10), ein='@Kugelkappe'),
                            mit(SEG(m, R, q['w0'], q['w1'], 1, 0.3, 0), ein='@Kugelsegment'),
                            mit(V([m, q['P'], q['Q']], 1, 0.16, dicke=3), ein='@Nimmst+0.4')] + alle(hoehe, ein='@Höhe')))
    s2 = sz('Das Hilfsdreieck',
            'Wie gross ist der Schnittkreis? Das zeigt ein Hilfsdreieck: vom Mittelpunkt senkrecht zur Schnittebene, '
            'weiter zum Rand des Schnittkreises und zurück zum Mittelpunkt. Die Hypotenuse ist der Kugelradius. Eine '
            'Kathete ist Radius minus Höhe. Die andere ist der Radius des Schnittkreises. Ein Beispiel: Der Kugelradius '
            'ist dreizehn, die Höhe acht Zentimeter. Dann misst die eine Kathete fünf Zentimeter. Hundertneunundsechzig '
            'minus fünfundzwanzig gibt hundertvierundvierzig. Der Schnittkreis hat den Radius zwölf Zentimeter.',
            f(r'\fb{a}^2 = \fa{r}^2 - (\fa{r} - \fc{h})^2', 290, 50, '@andere'),
            f(r'\fa{r = 13},\ \fc{h = 8}{:}\quad \fa{r} - \fc{h} = 5', 420, 46, '@Beispiel'),
            kette(r'\fb{a}^2 = 13^2 - 5^2', r' = 144', 520, 48, '@Hundertneunundsechzig', '@hundertvierundvierzig'),
            f(r'\fb{a = 12\ \text{cm}}', 630, 54, '@zwölf'),
            graf(W, figs + hoehe + [SEG(m, R, q['w0'], q['w1'], 1, 0.12, 0)] + hilfsdreieck(m, q, ein='@Hilfsdreieck')))
    s3 = sz('Kappe und Segment',
            'Für die Kappe gilt: Fläche gleich zwei Pi mal Kugelradius mal Höhe. Hier sind das zwei Pi mal dreizehn mal '
            'acht, also zweihundertacht Pi, rund sechshundertdreiundfünfzig Komma vier fünf Quadratzentimeter. Für das '
            'Segment gilt: Volumen gleich ein Drittel Pi h Quadrat mal, drei r minus h. Hier sind das rund '
            'zweitausendsiebenundsiebzig Komma sechs vier Kubikzentimeter.',
            f(r'A_{\text{Kappe}} = 2\pi \fa{r} \fc{h}', 270, 50, '@Fläche'),
            kette(r'= 2\pi \cdot 13 \cdot 8 = 208\pi', r' \approx 653.45\ \text{cm}^2', 360, 42, '@zwei#2', '@rund'),
            f(r'V_{\text{Segment}} = \tfrac{1}{3}\pi \fc{h}^2 (3\fa{r} - \fc{h})', 500, 46, '@Volumen'),
            kette(r'= \tfrac{1}{3}\pi \cdot 64 \cdot 31', r' \approx 2077.64\ \text{cm}^3', 600, 42, '@Hier#2', '@rund#2'),
            graf(W, figs + hoehe + [T(q['P'][0] - 1.2, q['P'][1] - 0.35, '13', 1, 'middle', 28, False), S(m, q['P'], 1, dicke=4),
                                    mit(BOG(m, R, q['w0'], q['w1'], 1, 10), ein='@Kappe', aus='@Segment'),
                                    mit(SEG(m, R, q['w0'], q['w1'], 1, 0.3, 0), ein='@Segment')]))
    s4 = sz('Der Sektor',
            'Der Sektor hat das Volumen zwei Drittel Pi r Quadrat mal h. Hier sind das rund '
            'zweitausendachthunderteinunddreissig Komma sechs zwei Kubikzentimeter. Die Probe: Der Kegel im Sektor hat '
            'den Radius zwölf und die Höhe fünf, also das Volumen zweihundertvierzig Pi. Segment und Kegel zusammen '
            'geben genau den Sektor.',
            f(r'V_{\text{Sektor}} = \tfrac{2}{3}\pi \fa{r}^2 \fc{h}', 280, 50, '@Volumen'),
            f(r'= \tfrac{2}{3}\pi \cdot 13^2 \cdot 8 \approx 2831.62\ \text{cm}^3', 380, 42, '@rund'),
            kette(r'\text{Kegel: } \tfrac{1}{3}\pi \cdot \fb{12}^2 \cdot 5', r' = 240\pi', 510, 44, '@Kegel', '@also'),
            f(r'\tfrac{1984}{3}\pi + 240\pi = \tfrac{2704}{3}\pi', 620, 44, '@zusammen'),
            graf(W, figs + hoehe + [SEG(m, R, q['w0'], q['w1'], 1, 0.3, 0), V([m, q['P'], q['Q']], 1, 0.16, dicke=3),
                                    mit(T((q['F'][0] + q['P'][0]) / 2, q['F'][1] + 0.25, '12', 2, 'middle', 28, False), ein='@Kegel'),
                                    mit(S(m, q['F'], 5, dicke=4), ein='@Kegel'), mit(T(m[0] - 0.15, (m[1] + q['F'][1]) / 2, '5', 5, 'end', 28, False), ein='@Kegel')]))
    clip('kugelteile', 5, 'Kugelteile: Kappe, Segment und Sektor',
         'Eine Ebene schneidet von der Kugel ein Stück ab: Kugelkappe, Kugelsegment und Kugelsektor werden unterschieden. '
         'Das Hilfsdreieck liefert den Radius des Schnittkreises; dann werden Kappe, Segment und Sektor berechnet.',
         ['Kugelkappe', 'Kugelsegment', 'Kugelsektor', 'Hilfsdreieck', 'Schnittkreis'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_kugelteile():
    m, k, r, h = (5.3, 0.9), 6.6 / 17, 17, 2
    figs, hoehe, q = teile_bild(m, k, r, h, h_txt='2 cm')
    R = k * r
    # nur der obere Teil der Kugel ist im Bild: Bogen statt Kreis
    figs = [BOG(m, R, 28, 152, 1, 4)] + figs[1:]
    hoehe = [S(q['F'], q['N'], 3, dicke=7), T(q['F'][0] - 0.2, (q['F'][1] + q['N'][1]) / 2 - 0.1, '2 cm', 3, 'end', 28, False)]
    f1 = sz('Frage 1',
            'Die Kugelkappe ist die gewölbte Fläche über dem Schnittkreis. Kugelsegment und Kugelsektor sind Körper: Sie '
            'haben ein Volumen.',
            f(r'\fa{\text{Kugelkappe}}\text{: Fläche}', 380, 50, 1.0),
            f(r'\text{Segment, Sektor: Körper}', 490, 46, '@Körper'))
    geg = figs + hoehe + [S(m, q['P'], 1, dicke=5), T((m[0] + q['P'][0]) / 2 + 0.55, (m[1] + q['P'][1]) / 2 - 0.3, '17 cm', 1, 'middle', 28, False)]
    f2 = sz('Frage 2',
            'Im Hilfsdreieck ist die Hypotenuse der Kugelradius, siebzehn Zentimeter. Die eine Kathete ist Radius minus '
            'Höhe, also fünfzehn. Zweihundertneunundachtzig minus zweihundertfünfundzwanzig gibt vierundsechzig. Der '
            'Schnittkreis hat den Radius acht Zentimeter.',
            kette(r'\fa{r} - \fc{h} = 17 - 2', r' = 15', 360, 48, 1.0, '@also'),
            kette(r'\fb{a}^2 = 17^2 - 15^2', r' = 64', 470, 48, '@Zweihundertneunundachtzig', '@vierundsechzig'),
            f(r'\fb{a = 8\ \text{cm}}', 580, 54, '@acht'),
            graf(W, geg + [mit(S(m, q['F'], 5, dicke=4), ein=1.0), mit(RW(q['F'], 270, 0), ein=1.0), mit(T(m[0] - 0.15, (m[1] + q['F'][1]) / 2, '15', 5, 'end', 28, False), ein='@also'),
                           S(q['F'], q['P'], 2, dicke=7), T((q['F'][0] + q['P'][0]) / 2, q['F'][1] - 0.35, 'a', 2, 'middle', 32)]))
    f3 = sz('Frage 3',
            'Die Kappe misst zwei Pi mal Kugelradius mal Höhe: zwei Pi mal siebzehn mal zwei, also achtundsechzig Pi '
            'Quadratzentimeter. Vierundsechzig Pi ist der ebene Schnittkreis. Die gewölbte Kappe ist grösser.',
            f(r'A = 2\pi \fa{r} \fc{h}', 360, 54, 1.0),
            kette(r'= 2\pi \cdot 17 \cdot 2', r' = 68\pi\ \text{cm}^2', 460, 48, '@siebzehn', '@achtundsechzig'),
            n('Schnittkreis: 64π cm²', 590, 'orange', 42, ein='@Vierundsechzig'),
            graf(W, geg + [S(q['F'], q['P'], 2, dicke=5), T((q['F'][0] + q['P'][0]) / 2, q['F'][1] - 0.35, '8 cm', 2, 'middle', 28, False),
                           mit(BOG(m, R, q['w0'], q['w1'], 1, 10), ein=1.0)]))
    m4, k4, r4, h4 = (5.3, 4.2), 3.4 / 10, 10, 3
    fig4, hoehe4, q4 = teile_bild(m4, k4, r4, h4)
    f4 = sz('Frage 4',
            'Der Sektor reicht bis zum Mittelpunkt der Kugel. Zum Segment kommt darum ein Kegel dazu: Seine Grundfläche '
            'ist der Schnittkreis, seine Spitze der Mittelpunkt.',
            f(r'\text{Sektor} = \text{Segment} + \text{Kegel}', 400, 48, 1.0),
            n('Spitze im Mittelpunkt (für h < r)', 520, 'blau', 44, ein='@Spitze'),
            graf(W, fig4 + [SEG(m4, k4 * r4, q4['w0'], q4['w1'], 1, 0.3, 0), mit(V([m4, q4['P'], q4['Q']], 1, 0.16, dicke=3), ein=1.0)]))
    fragen = [
        wahl('Frage 1', 'Welches Kugelteil ist eine Fläche?', ['Kugelkappe', 'Kugelsegment', 'Kugelsektor'], 0,
             {0: 'Ja.', 1: 'Das ist ein Körper.', 2: 'Das ist ein Körper.'},
             'Welches Kugelteil ist eine Fläche und kein Körper?',
             {1: 'Das Segment ist ein Körper.', 2: 'Der Sektor ist ein Körper.'}, k=1),
        wahl('Frage 2', 'Wie gross ist der Radius a des Schnittkreises?', ['8 cm', '15 cm', '16.88 cm'], 0,
             {0: 'Ja.', 1: 'Das ist r − h.', 2: 'Die Kathete ist r − h.'},
             'Wie gross ist der Radius a des Schnittkreises?',
             {1: 'Fünfzehn ist Radius minus Höhe.', 2: 'Die Kathete ist Radius minus Höhe, nicht die Höhe.'}, k=0),
        wahl('Frage 3', 'Wie gross ist die Kugelkappe?', ['68π cm²', '64π cm²', '34π cm²'], 0,
             {0: 'Ja.', 1: 'Das ist der ebene Schnittkreis.', 2: 'Der Faktor 2 fehlt.'},
             'Wie gross ist die Kugelkappe?',
             {1: 'Das ist der ebene Schnittkreis.', 2: 'Der Faktor zwei fehlt.'}, k=2),
        wahl('Frage 4', 'Welcher Körper macht aus dem Segment einen Sektor?', ['ein Kegel', 'ein Zylinder', 'eine Halbkugel'], 0,
             {0: 'Ja.', 1: 'Der Körper läuft spitz zu.', 2: 'Der Körper läuft spitz zu.'},
             'Welcher Körper macht aus dem Kugelsegment einen Kugelsektor?',
             {1: 'Der Körper läuft zum Mittelpunkt spitz zu.', 2: 'Der Körper läuft zum Mittelpunkt spitz zu.'}, k=1),
    ]
    clip('kontrolle-kugelteile', 6, 'Kontrolle: Kugelteile',
         'Vier Fragen: Fläche oder Körper, der Radius des Schnittkreises aus dem Hilfsdreieck, die Fläche der Kugelkappe '
         'und der Kegel im Kugelsektor.',
         ['Kugelkappe', 'Kugelsegment', 'Kugelsektor', 'Kontrollfragen'], [f1, f2, f3, f4], fragen, 'Kontrollclip')


# ================================================================ Kapitel 4: zusammengesetzte Körper
def silo(o, k, r, h, luecke=0.0):
    """Zylinder mit Halbkugel als Dach; luecke hebt das Dach an (Fenstereinheiten)."""
    od = (o[0], o[1] + k * h * CE + luecke)
    return zylinder(o, k, r, h), halbkugel(od, k, r), od


def hoch(figs, dy, wort, dauer, zurueck=None):
    """Verschiebt Figuren ab `wort` in `dauer` Sekunden um dy nach oben (und ab `zurueck` wieder hinunter)."""
    aus = []
    for fg in figs:
        d = dict(fg)
        if d['art'] == 'vieleck':
            feld = {'punkte': [[p[0], round(p[1] + dy, 3)] for p in d['punkte']]}
            start = {'punkte': d['punkte']}
        else:
            feld = {'von': [d['von'][0], round(d['von'][1] + dy, 3)], 'bis': [d['bis'][0], round(d['bis'][1] + dy, 3)]}
            start = {'von': d['von'], 'bis': d['bis']}
        d['bewegung'] = [[wort, {}], ['%s+%.2f' % (wort, dauer), feld]]
        if zurueck:
            d['bewegung'] += [[zurueck, {}], ['%s+%.2f' % (zurueck, dauer), start]]
        aus.append(d)
    return aus


def clip_zusammen():
    o, k, r, h = (4.7, 1.3), 0.4, 5, 12
    zy, dach, od = silo(o, k, r, h)
    top = o[1] + k * h * CE
    masse = [T(o[0] + k * r + 0.55, o[1] + k * h * CE / 2, '12 m', 3, 'start', 28, False), S((o[0] + k * r + 0.35, o[1]), (o[0] + k * r + 0.35, top), 3, dicke=6),
             S(o, (o[0] + k * r, o[1]), 1, dicke=5), T(o[0] + k * r / 2, o[1] + 0.25, '5 m', 1, 'middle', 28, False)]
    s1 = sz('Zerlegen',
            'Viele Körper sind aus bekannten Teilen zusammengesetzt. Dieses Silo besteht aus einem Zylinder und einer '
            'Halbkugel als Dach. Der Radius ist fünf Meter, der Zylinder ist zwölf Meter hoch. Zerlege den Körper in '
            'Gedanken: unten der Zylinder, oben die Halbkugel.',
            n('zusammengesetzter Körper', 270, 'blau', 48, ein=0.4),
            f(r'\text{Zylinder: } \fa{r = 5\ \text{m}},\ \fc{h = 12\ \text{m}}', 400, 44, '@Radius'),
            f(r'\text{Halbkugel: } \fa{r = 5\ \text{m}}', 500, 44, '@Zerlege'),
            n('zuerst zerlegen', 640, 'blau', 46, ein='@Zerlege'),
            graf(W, zy + hoch(dach, 0.9, '@Zerlege', 1.4) + alle(masse, ein='@Radius')))
    s2 = sz('Das Volumen',
            'Die Volumen der Teile werden addiert. Der Zylinder fasst Pi mal fünf Quadrat mal zwölf, also dreihundert Pi. '
            'Die Halbkugel fasst zwei Drittel Pi mal fünf hoch drei. Zusammen sind das rund zwölfhundertvier Komma zwei '
            'acht Kubikmeter.',
            f(r'V = V_{\text{Zylinder}} + V_{\text{Halbkugel}}', 280, 46, '@addiert'),
            kette(r'\pi \cdot \fa{5}^2 \cdot \fc{12}', r' = 300\pi', 390, 46, '@Zylinder', '@dreihundert'),
            f(r'\tfrac{2}{3}\pi \cdot \fa{5}^3 = \tfrac{250}{3}\pi', 490, 46, '@Halbkugel'),
            f(r'V = \tfrac{1150}{3}\pi \approx 1204.28\ \text{m}^3', 620, 46, '@Zusammen'),
            graf(W, zy + dach + masse))
    od2 = silo(o, k, r, h, 0.9)[2]          # Mitte des angehobenen Dachs
    rot_unten = [mit(V(KE(o, k, h, r)[:-1], 4, 0.3, dicke=3), ein='@berühren', aus='@aussen#2')]
    rot_oben = [mit(x, ein='@berühren', aus='@aussen#2') for x in zug(KE(od2, k, 0, r, 180, 360, 24), 4, 5)]
    s3 = sz('Die Oberfläche',
            'Bei der Oberfläche zählt nur, was aussen liegt. Wo die Teile sich berühren, liegt ein Kreis innen. Er zählt '
            'weder beim Zylinder noch bei der Halbkugel. Aussen bleiben der Mantel des Zylinders, zwei Pi mal fünf mal '
            'zwölf gleich hundertzwanzig Pi, und die halbe Kugelfläche, zwei Pi mal fünf Quadrat gleich fünfzig Pi. Ohne '
            'den Boden sind das hundertsiebzig Pi, rund fünfhundertvierunddreissig Komma null sieben Quadratmeter.',
            n('nur was aussen liegt', 260, 'blau', 46, ein='@aussen'),
            f(r'\fd{\text{Kreis an der Naht: innen}}', 350, 42, '@berühren'),
            kette(r'\text{Mantel: } 2\pi \cdot \fa{5} \cdot \fc{12}', r' = 120\pi', 450, 42, '@Mantel', '@hundertzwanzig'),
            kette(r'\text{Halbkugel: } 2\pi \cdot \fa{5}^2', r' = 50\pi', 540, 42, '@halbe', '@fünfzig'),
            f(r'170\pi \approx 534.07\ \text{m}^2', 660, 48, '@hundertsiebzig'),
            graf(W, zy + hoch(dach, 0.9, '@zählt', 1.2, '@aussen#2') + rot_unten + rot_oben))
    # Würfel mit Mulde im Querschnitt: Kante 12 cm, Mulde r = 5 cm
    kq, x0, y0 = 0.5, 2.0, 1.9
    a, rm = 12 * kq, 5 * kq
    mx, oy = x0 + a / 2, y0 + a
    bogen = [(mx + rm * math.cos(rad(w)), oy + rm * math.sin(rad(w))) for w in [180 + 180 * i / 36 for i in range(37)]]
    koerper_q = V([(x0, y0), (x0 + a, y0), (x0 + a, oy)] + bogen[::-1] + [(x0, oy)], 5, 0.10, dicke=4)
    s4 = sz('Eine Mulde',
            'Manchmal wird etwas weggenommen. Aus einem Würfel mit zwölf Zentimeter Kantenlänge wird oben eine Mulde '
            'gefräst: eine Halbkugel mit dem Radius fünf Zentimeter. Das Bild zeigt den Querschnitt. Das Volumen wird '
            'kleiner: Würfel minus Halbkugel, rund vierzehnhundertsechsundsechzig Komma zwei null Kubikzentimeter. Die '
            'Oberfläche wird grösser. Oben fällt ein Kreis weg, dafür kommt die gewölbte Fläche der Mulde dazu. Das sind '
            'fünfundzwanzig Pi mehr als beim Würfel, rund neunhundertzweiundvierzig Komma fünf vier Quadratzentimeter.',
            f(r'V = 12^3 - \tfrac{2}{3}\pi \cdot \fa{5}^3', 270, 44, '@Volumen'),
            f(r'\approx 1466.20\ \text{cm}^3', 350, 44, '@rund'),
            f(r'O = 6 \cdot 12^2 \fd{{} - \pi \cdot 5^2} + 2\pi \cdot \fa{5}^2', 480, 42, '@Oberfläche'),
            f(r'= 864 + 25\pi', 570, 44, '@fünfundzwanzig'),
            f(r'\approx 942.54\ \text{cm}^2', 650, 44, '@rund#2'),
            graf(W, [koerper_q, T(mx, y0 - 0.4, '12 cm', 5, 'middle', 28, False),
                     S((mx, oy), (mx + rm, oy), 1, dicke=5), T(mx + rm / 2, oy + 0.28, '5 cm', 1, 'middle', 28, False), PKT((mx, oy), 1, 0.08),
                     mit(S((mx - rm, oy), (mx + rm, oy), 4, True, 4), ein='@fällt'),
                     mit(dict(art='bogen', m=r3((mx, oy)), r=round(rm, 3), von=180, bis=360, farbe=1, dicke=9), ein='@gewölbte')]))
    clip('zusammen', 7, 'Zusammengesetzte Körper: zerlegen und zählen, was aussen liegt',
         'Ein Silo aus Zylinder und Halbkugel wird zerlegt: Die Volumen werden addiert, bei der Oberfläche zählt nur, was '
         'aussen liegt. Ein Würfel mit einer Mulde zeigt, dass das Volumen kleiner und die Oberfläche grösser wird.',
         ['zusammengesetzte Körper', 'Halbkugel', 'Zylinder', 'Oberfläche', 'Volumen'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_zusammen():
    o, k, r, h = (5, 1.6), 0.5, 4, 9
    zy, dach, od = silo(o, k, r, h)
    f1 = sz('Frage 1',
            'Gestrichen werden der Mantel des Zylinders und die gewölbte Fläche der Halbkugel. Der Kreis zwischen den '
            'beiden Teilen liegt innen, und der Boden wird nicht gestrichen.',
            f(r'\text{Mantel} + \text{halbe Kugelfläche}', 380, 48, 1.0),
            f(r'2\pi \fa{r} \fc{h} + 2\pi \fa{r}^2', 490, 50, '@gewölbte'),
            n('Kreis an der Naht: innen', 620, 'rot', 42, ein='@innen'),
            graf(W, zy + dach + [mit(V(KE(o, k, h, r)[:-1], 4, 0.25, dicke=3), ein='@innen')]))
    # Kegel (Spitze unten) mit Halbkugel: r = 3, h = 5
    o2, k2, r2, h2 = (5, 1.6), 0.62, 3, 5
    top2 = (o2[0], o2[1] + k2 * h2 * CE)
    t = -math.degrees(math.asin(r2 * SE / (h2 * CE)))
    kegel = [V([o2] + ELL(top2, k2 * r2, k2 * r2 * SE, t, 180 - t, 36)[::-1], 5, 0.10, dicke=4)]
    hk = halbkugel(top2, k2, r2)
    geg2 = kegel + hk + [S(top2, (top2[0] + k2 * r2, top2[1]), 1, dicke=5), T(top2[0] + k2 * r2 / 2, top2[1] + 0.25, '3 cm', 1, 'middle', 28, False),
                         S((o2[0] + k2 * r2 + 0.4, o2[1]), (o2[0] + k2 * r2 + 0.4, top2[1]), 3, dicke=6), T(o2[0] + k2 * r2 + 0.6, (o2[1] + top2[1]) / 2, '5 cm', 3, 'start', 28, False)]
    f2 = sz('Frage 2',
            'Der Kegel fasst einen Drittel Pi mal neun mal fünf, also fünfzehn Pi. Die Halbkugel fasst zwei Drittel Pi mal '
            'siebenundzwanzig, also achtzehn Pi. Zusammen sind das dreiunddreissig Pi Kubikzentimeter.',
            kette(r'\text{Kegel: } \tfrac{1}{3}\pi \cdot \fa{3}^2 \cdot \fc{5}', r' = 15\pi', 360, 44, 1.0, '@fünfzehn'),
            kette(r'\text{Halbkugel: } \tfrac{2}{3}\pi \cdot \fa{3}^3', r' = 18\pi', 460, 44, '@Halbkugel', '@achtzehn'),
            f(r'V = 33\pi\ \text{cm}^3', 590, 54, '@Zusammen'),
            graf(W, geg2))
    M3 = (5, 4.8)
    f3 = sz('Frage 3',
            'Abgezogen werden die Volumen, nicht die Radien: äussere Kugel minus Hohlraum. Das sind vier Drittel Pi mal, '
            'hundertfünfundzwanzig minus vierundsechzig.',
            f(r'V = \tfrac{4}{3}\pi \cdot 5^3 - \tfrac{4}{3}\pi \cdot 4^3', 380, 46, 1.0),
            f(r'= \tfrac{4}{3}\pi \cdot (125 - 64)', 490, 46, '@vier'),
            graf(W, [V(ELL(M3, 3.25, 3.25, 0, 360, 72) + ELL(M3, 2.6, 2.6, 360, 0, 72), 1, 0.25, dicke=0), KR(M3, 3.25, 1, 0.0, 4), KR(M3, 2.6, 1, 0.0, 3),
                     PKT(M3, 1, 0.08), S(M3, (M3[0] + 3.25, M3[1]), 1, dicke=5), T(M3[0] + 2.95, M3[1] + 0.32, '5 cm', 1, 'middle', 26, False),
                     S(M3, pol(M3, 2.6, 215), 1, dicke=5), T(M3[0] - 1.35, M3[1] - 0.45, '4 cm', 1, 'middle', 26, False),
                     T(M3[0], M3[1] + 3.25 + 0.4, 'Hohlkugel im Querschnitt', 5, 'middle', 26, False)]))
    # Kapsel: Zylinder mit zwei Halbkugeln
    o4, k4, r4, h4 = (5, 3.0), 0.5, 3, 6
    top4 = (o4[0], o4[1] + k4 * h4 * CE)
    kap = zylinder(o4, k4, r4, h4, deckel=False) + halbkugel(top4, k4, r4) + halbkugel(o4, k4, r4, unten=True)
    f4 = sz('Frage 4',
            'Zwei Halbkugeln haben zusammen die Fläche einer ganzen Kugel. Dazu kommt der Mantel des Zylinders. Die '
            'Kreise an den zwei Nähten liegen innen und zählen nicht.',
            f(r'O = 2\pi \fa{r} \fc{h} + 4\pi \fa{r}^2', 400, 52, 1.0),
            n('Kreise an den Nähten: innen', 530, 'rot', 42, ein='@Kreise'),
            graf(W, kap + [mit(V(KE(o4, k4, h4, r4)[:-1], 4, 0.25, dicke=3), ein='@Kreise'), mit(V(KE(o4, k4, 0, r4)[:-1], 4, 0.25, dicke=3), ein='@Kreise'),
                           S(top4, (top4[0] + k4 * r4, top4[1]), 1, dicke=5), T(top4[0] + k4 * r4 / 2, top4[1] + 0.25, 'r', 1, 'middle', 32),
                           S((o4[0] + k4 * r4 + 0.4, o4[1]), (o4[0] + k4 * r4 + 0.4, top4[1]), 3, dicke=6), T(o4[0] + k4 * r4 + 0.6, (o4[1] + top4[1]) / 2, 'h', 3, 'start', 32)]))
    fragen = [
        wahl('Frage 1', 'Anstrich ohne Boden: Was zählt?', ['Mantel + Dach', 'Mantel + Dach + Kreis', 'nur Mantel'], 0,
             {0: 'Ja.', 1: 'Der Kreis liegt innen.', 2: 'Das Dach fehlt.'},
             'Das Silo wird aussen gestrichen, ohne den Boden. Welche Flächen zählen?',
             {1: 'Der Kreis liegt innen.', 2: 'Das Dach fehlt.'}, k=2),
        wahl('Frage 2', 'Wie gross ist das Volumen dieses Körpers?', ['33π cm³', '51π cm³', '63π cm³'], 0,
             {0: 'Ja.', 1: 'Oben sitzt nur eine Halbkugel.', 2: 'Kegel: ein Drittel.'},
             'Ein Kegel mit einer Halbkugel obendrauf. Wie gross ist das Volumen dieses Körpers?',
             {1: 'Oben sitzt nur eine Halbkugel.', 2: 'Beim Kegel fehlt der Faktor ein Drittel.'}, k=0),
        wahl('Frage 3', 'Wie viel Material steckt in der Wand der Hohlkugel?', ['4/3 · π · (125 − 64)', '4/3 · π · 1³', '4/3 · π · 125'], 0,
             {0: 'Ja.', 1: 'Volumen abziehen, nicht Radien.', 2: 'Zieh den Hohlraum ab.'},
             'Wie viel Material steckt in der Wand der Hohlkugel?',
             {1: 'Zieh die Volumen ab, nicht die Radien.', 2: 'Zieh den Hohlraum ab.'}, k=1),
        wahl('Frage 4', 'Woraus besteht die Oberfläche dieses Körpers?', ['2πrh + 4πr²', '2πrh + 2πr²', '2πrh + 6πr²'], 0,
             {0: 'Ja.', 1: 'Es sind zwei Halbkugeln.', 2: 'Die Kreise liegen innen.'},
             'Ein Zylinder mit zwei Halbkugeln an den Enden. Woraus besteht seine Oberfläche?',
             {1: 'Es sind zwei Halbkugeln.', 2: 'Die Kreise liegen innen.'}, k=2),
    ]
    clip('kontrolle-zusammen', 8, 'Kontrolle: zusammengesetzte Körper',
         'Vier Fragen: welche Flächen eines Silos aussen liegen, das Volumen von Kegel und Halbkugel, das Material einer '
         'Hohlkugel und die Oberfläche eines Zylinders mit zwei Halbkugeln.',
         ['zusammengesetzte Körper', 'Halbkugel', 'Hohlkugel', 'Kontrollfragen'], [f1, f2, f3, f4], fragen, 'Kontrollclip')


# ================================================================ Kapitel 5: Ähnlichkeit und Dichte
def clip_aehnlich_dichte():
    y0 = 2.2
    m1, R1 = (2.0, y0 + 1.25), 1.25
    m2, R2 = (6.6, y0 + 2.5), 2.5
    boden = S((0.4, y0), (9.6, y0), 5, dicke=2)
    s1 = sz('Alle Kugeln sind ähnlich',
            'Jede Kugel ist eine vergrösserte oder verkleinerte Kopie jeder anderen: Alle Kugeln sind zueinander ähnlich. '
            'Verdoppelst du den Radius, so ist der Streckfaktor zwei. Alle Längen werden doppelt so gross. Die '
            'Oberfläche wächst mit dem Quadrat des Faktors, sie wird viermal so gross. Das Volumen wächst mit der '
            'dritten Potenz, es wird achtmal so gross.',
            n('alle Kugeln sind ähnlich', 270, 'blau', 48, ein='@ähnlich'),
            f(r'\text{Radius: } k = 2', 380, 46, '@Streckfaktor'),
            f(r'\text{Oberfläche: } k^2 = 4', 480, 46, '@viermal'),
            f(r'\text{Volumen: } k^3 = 8', 580, 46, '@achtmal'),
            graf(W, [boden] + kugel(m1, R1) + [S(m1, (m1[0] + R1, m1[1]), 1, dicke=5), T(m1[0] + R1 / 2, m1[1] + 0.42, 'r', 1, 'middle', 30)]
                 + kugel(m2, R2, ein='@Verdoppelst') + [mit(S(m2, (m2[0] + R2, m2[1]), 1, dicke=5), ein='@Verdoppelst'),
                                                        mit(T(m2[0] + R2 / 2, m2[1] + 0.28, '2r', 1, 'middle', 30), ein='@Verdoppelst')]))
    s2 = sz('Der Grund',
            'Den Grund zeigen die Formeln. In der Oberfläche steht der Radius im Quadrat, im Volumen hoch drei. Wird der '
            'Radius mit dem Faktor k gestreckt, so ändert sich die Oberfläche mit k Quadrat und das Volumen mit k hoch '
            'drei. Ein Beispiel: Aus einer Kugel Knetmasse mit zehn Zentimeter Radius lassen sich tausend Kügelchen mit '
            'einem Zentimeter Radius formen, denn zehn hoch drei ist tausend.',
            f(r'O = 4\pi \fa{r}^2 \;\to\; k^2 \cdot O', 290, 48, '@Oberfläche'),
            f(r'V = \tfrac{4}{3}\pi \fa{r}^3 \;\to\; k^3 \cdot V', 400, 48, '@Volumen'),
            f(r'k = 10{:}\quad k^3 = 1000', 540, 48, '@tausend'),
            n('1000 Kügelchen', 650, 'blau', 44, ein='@Kügelchen'),
            graf(W, [boden] + kugel((6.2, y0 + 3.0), 3.0) + [T(6.2, y0 + 6.4, 'r = 10 cm', 5, 'middle', 28, False)]
                 + kugel((1.3, y0 + 0.3), 0.3, ein='@Kügelchen') + [mit(T(1.3, y0 + 1.0, 'r = 1 cm', 5, 'middle', 26, False), ein='@Kügelchen')]))
    MB, RB = (5, 4.8), 2.6
    s3 = sz('Die Dichte',
            'Wie schwer ist eine Kugel? Das hängt vom Material ab. Die Dichte sagt, wie viel Masse in einem '
            'Kubikzentimeter steckt. Masse gleich Dichte mal Volumen. Stahl hat die Dichte sieben Komma acht fünf Gramm '
            'pro Kubikzentimeter. Eine Stahlkugel mit zwei Zentimeter Radius hat das Volumen rund dreiunddreissig Komma fünf '
            'eins Kubikzentimeter. Mal sieben Komma acht fünf gibt rund zweihundertdreiundsechzig Komma null sechs Gramm.',
            f(r'm = \rho \cdot V', 270, 60, '@Masse#2'),
            f(r'\text{Stahl: } \rho = 7.85\ \text{g/cm}^3', 380, 44, '@Stahl'),
            f(r'V = \tfrac{4}{3}\pi \cdot \fa{2}^3 \approx 33.51\ \text{cm}^3', 500, 44, '@Stahlkugel'),
            f(r'm = 7.85 \cdot V \approx 263.06\ \text{g}', 610, 46, '@Mal#2'),
            graf(W, kugel(MB, RB, ein='@Stahlkugel') + [mit(S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), ein='@Stahlkugel'), mit(PKT(MB, 1, 0.08), ein='@Stahlkugel'),
                                                       mit(T(MB[0] + RB / 2, MB[1] + 0.3, '2 cm', 1, 'middle', 28, False), ein='@Stahlkugel'),
                                                       mit(T(MB[0], MB[1] + RB + 0.4, 'Stahl', 5, 'middle', 28, False), ein='@Stahlkugel')]))
    s4 = sz('Einheiten der Dichte',
            'Achte auf die Einheiten. Ein Gramm pro Kubikzentimeter ist dasselbe wie ein Kilogramm pro Kubikdezimeter und '
            'wie eine Tonne pro Kubikmeter. In Kilogramm pro Kubikmeter ist die Zahl tausendmal so gross. Beton hat zwei '
            'Komma vier Tonnen pro Kubikmeter. Eine Betonkugel mit einem Meter Durchmesser hat den Radius null Komma fünf '
            'Meter und das Volumen rund null Komma fünf zwei drei sechs Kubikmeter. Sie wiegt rund eins Komma zwei sechs '
            'Tonnen.',
            f(r'1\ \text{g/cm}^3 = 1\ \text{kg/dm}^3 = 1\ \text{t/m}^3', 270, 42, '@dasselbe'),
            f(r'= 1000\ \text{kg/m}^3', 350, 42, '@tausendmal'),
            f(r'\text{Beton: } \rho = 2.4\ \text{t/m}^3', 460, 42, '@Beton'),
            f(r'V = \tfrac{4}{3}\pi \cdot \fa{0.5}^3 \approx 0.5236\ \text{m}^3', 560, 42, '@Volumen'),
            f(r'm = 2.4 \cdot V \approx 1.26\ \text{t}', 660, 44, '@rund#2-0.2'),
            graf(W, kugel(MB, RB, ein='@Betonkugel') + [mit(S((MB[0] - RB, MB[1]), (MB[0] + RB, MB[1]), 5, True, 2), ein='@Betonkugel'),
                                                       mit(T(MB[0], MB[1] + RB + 0.4, 'd = 1 m', 5, 'middle', 28, False), ein='@Betonkugel'),
                                                       mit(S(MB, (MB[0] + RB, MB[1]), 1, dicke=6), ein='@Radius'),
                                                       mit(T(MB[0] + RB / 2, MB[1] + 0.3, '0.5 m', 1, 'middle', 28, False), ein='@Radius')]))
    clip('aehnlich-dichte', 9, 'Ähnliche Kugeln und die Dichte',
         'Alle Kugeln sind ähnlich: Mit dem Streckfaktor k ändern sich Oberfläche und Volumen mit k² und k³. Mit der '
         'Dichte wird aus dem Volumen eine Masse; die Einheiten der Dichte werden verglichen.',
         ['Ähnlichkeit', 'Streckfaktor', 'Dichte', 'Masse', 'Kugel'], [s1, s2, s3, s4, JETZT_DU])


def clip_kontrolle_aehnlich_dichte():
    y0 = 2.6
    boden = S((0.4, y0), (9.6, y0), 5, dicke=2)
    zwei = lambda t1, t2: [boden] + kugel((1.6, y0 + 0.6), 0.6) + kugel((6.2, y0 + 3.0), 3.0) + [
        T(1.6, y0 + 1.5, t1, 5, 'middle', 30), T(6.2, y0 + 6.4, t2, 5, 'middle', 30)]
    f1 = sz('Frage 1',
            'Das Volumen wächst mit der dritten Potenz des Streckfaktors: fünf hoch drei gleich hundertfünfundzwanzig. '
            'Fünfundzwanzig wäre der Faktor der Oberfläche.',
            kette(r'k = 5{:}\quad k^3', r' = 125', 400, 54, 1.0, '@gleich'),
            f(r'\text{Oberfläche: } k^2 = 25', 520, 44, '@Fünfundzwanzig'),
            graf(W, zwei('r', '5r')))
    f2 = sz('Frage 2',
            'Gesucht ist der Faktor, der hoch drei tausend gibt. Das ist die dritte Wurzel aus tausend, also zehn. Die '
            'Quadratwurzel gehört zur Oberfläche.',
            f(r'k^3 = 1000', 380, 54, 1.0),
            f(r'k = \sqrt[3]{1000} = 10', 500, 54, '@dritte'))
    f3 = sz('Frage 3',
            'Eine Tonne pro Kubikmeter ist dasselbe wie ein Gramm pro Kubikzentimeter. Die Zahl bleibt gleich: zwei Komma '
            'vier. Zweitausendvierhundert wäre die Dichte in Kilogramm pro Kubikmeter.',
            f(r'1\ \text{t/m}^3 = 1\ \text{g/cm}^3', 380, 50, 1.0),
            f(r'2.4\ \text{t/m}^3 = 2.4\ \text{g/cm}^3', 490, 50, '@gleich'),
            f(r'= 2400\ \text{kg/m}^3', 590, 46, '@Zweitausendvierhundert'))
    f4 = sz('Frage 4',
            'Beide Kugeln sind aus demselben Material. Die Masse wächst darum wie das Volumen, mit der dritten Potenz: '
            'drei hoch drei gleich siebenundzwanzig.',
            f(r'm = \rho \cdot V', 380, 54, 1.0),
            f(r'k = 3{:}\quad k^3 = 27', 500, 54, '@drei'),
            graf(W, [boden] + kugel((1.8, y0 + 1.0), 1.0) + kugel((6.2, y0 + 3.0), 3.0) + [
                T(1.8, y0 + 2.4, 'r', 5, 'middle', 28), T(6.2, y0 + 6.4, '3r', 5, 'middle', 28)]))
    fragen = [
        wahl('Frage 1', 'Der Radius ist 5-mal so gross. Und das Volumen?', ['125-mal', '25-mal', '15-mal'], 0,
             {0: 'Ja.', 1: 'So wächst die Oberfläche.', 2: 'Hoch drei, nicht mal drei.'},
             'Eine Kugel hat den fünffachen Radius einer anderen. Wie viel mal so gross ist ihr Volumen?',
             {1: 'So wächst die Oberfläche.', 2: 'Rechne hoch drei, nicht mal drei.'}, k=1),
        wahl('Frage 2', 'Das Volumen ist 1000-mal so gross. Und der Radius?', ['10-mal', '100-mal', '31.62-mal'], 0,
             {0: 'Ja.', 1: 'Zieh die dritte Wurzel.', 2: 'Dritte Wurzel, nicht Quadratwurzel.'},
             'Eine Kugel hat das tausendfache Volumen einer anderen. Wie viel mal so gross ist ihr Radius?',
             {1: 'Zieh die dritte Wurzel.', 2: 'Nimm die dritte Wurzel, nicht die Quadratwurzel.'}, k=2),
        wahl('Frage 3', 'Beton hat die Dichte 2.4 t/m³. Wie viel ist das in g/cm³?', ['2.4 g/cm³', '2400 g/cm³', '0.0024 g/cm³'], 0,
             {0: 'Ja.', 1: 'Das gilt für kg/m³.', 2: 'Die beiden Einheiten sind gleich gross.'},
             'Beton hat die Dichte zwei Komma vier Tonnen pro Kubikmeter. Wie viel ist das in Gramm pro Kubikzentimeter?',
             {1: 'Zweitausendvierhundert gilt für Kilogramm pro Kubikmeter.', 2: 'Die beiden Einheiten sind gleich gross.'}, k=0),
        wahl('Frage 4', 'Stahlkugel mit dreifachem Radius: Sie ist … so schwer.', ['27-mal', '9-mal', '3-mal'], 0,
             {0: 'Ja.', 1: 'So wächst die Oberfläche.', 2: 'So wächst nur der Radius.'},
             'Zwei Stahlkugeln: Die zweite hat den dreifachen Radius. Wie viel mal so schwer ist sie?',
             {1: 'So wächst die Oberfläche.', 2: 'So wächst nur der Radius.'}, k=1),
    ]
    clip('kontrolle-aehnlich-dichte', 10, 'Kontrolle: Ähnlichkeit und Dichte',
         'Vier Fragen: das Volumen beim fünffachen Radius, der Radius beim tausendfachen Volumen, die Dichte von Beton in '
         'einer anderen Einheit und die Masse einer Stahlkugel mit dreifachem Radius.',
         ['Ähnlichkeit', 'Streckfaktor', 'Dichte', 'Kontrollfragen'], [f1, f2, f3, f4], fragen, 'Kontrollclip')


CLIPS = [clip_volumen, clip_kontrolle_volumen, clip_oberflaeche, clip_kontrolle_oberflaeche, clip_kugelteile, clip_kontrolle_kugelteile,
         clip_zusammen, clip_kontrolle_zusammen, clip_aehnlich_dichte, clip_kontrolle_aehnlich_dichte]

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
