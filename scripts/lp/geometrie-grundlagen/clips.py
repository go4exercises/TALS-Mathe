"""Erzeugt die acht Drehbücher des Leitprogramms Geometrie-Grundlagen (GF 5.1, 24.12.2026).

  python3 scripts/lp/geometrie-grundlagen/clips.py

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich); nur Szenen mit neuem Text
müssen danach vertont werden (build-clip-ton.py --szenen). Einblendungen und Bewegungen stehen als «@wort» auf dem Wort,
das sie nennen: wortzeiten.py misst die Wortzeiten der vertonten Clips mit faster-whisper (wortzeiten.json), dieses
Skript setzt daraus die Sekunden ein. Ohne Messung wird aus der Lage des Wortes im Sprechertext geschätzt.
Ablauf: clips.py → build-clip-ton.py → wortzeiten.py → clips.py → build-clips.py (je mit Namensfilter g5-1-lp-…).

Aufbau wie im Leitprogramm Kreis und Kreisteile (von dort stammen die Helfer): Rechnung und Notizen links (x 150), die
Figur rechts (x 1010, y 175, 760 × 760), gezeichnet mit `graf` und "figuren", "achsen": false.

Fragebild (HOWTO-leitprogramme §15): Die Kontrollclips zeigen beim Erscheinen einer Frage nur das Gegebene (bei Fragen
ohne Bild nichts); Rechnung und Auflösung erscheinen erst ab 1.0 s (nach der Antwort).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Figur (Geraden, Schenkel, Wegstücke, Leiter)              \\fa{…}
  2 orange = das Gegebene oder Hervorgehobene (Winkel α, Bogen, Hilfslinie) \\fb{…}
  3 grün   = das Gesuchte, das Ergebnis                                     \\fc{…}
  4 rot    = Fehler                                                         \\fd{…}
  5 Tinte  = neutral (Boden, Wand, Beschriftung)
Alle Zahlen in zahlen.py nachgerechnet.
"""
import difflib
import json
import math
import os
import re
import zlib

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
PRAEFIX = 'g5-1-lp-'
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
         'schlagworte': schlag, 'themenbereich': 'Geometrie · Grundlagen',
         'fach': 'Grundlagenfach', 'lerngebiet': '5 · Geometrie',
         'lektion': ['g5-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Geometrie-Grundlagen sehen', 'folge': folge,
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms geometrie-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + dname + '.json', 'w'), ensure_ascii=False, indent=1)
    print(dname, len(szenen), 'Szenen', len(fragen or []), 'Fragen')




def G(p, w, vor, nach, farbe=1, dicke=4, **kw):
    """Gerade durch p in Richtung w (Grad): von −vor bis +nach."""
    return S(pol(p, -vor, w), pol(p, nach, w), farbe, dicke=dicke, **kw)


def WL(p, w0, w1, text, farbe=2, r=56, ab=1.3, g=30, kursiv=True, tief=0.15, **kw):
    """Winkelbogen mit Beschriftung auf der Winkelhalbierenden (ab in Fenstereinheiten)."""
    q = pol(p, ab, (w0 + w1) / 2)
    return [WI(p, w0, w1, farbe, r, **kw), T(q[0], q[1] - tief, text, farbe, 'middle', g, kursiv, **kw)]


FALSCH = 'Nicht ganz. Grün siehst du die gesuchte Stelle.'
M0 = (0, 0)

# ════════════════════════════════════════════════ Kapitel 1 · Einführung: Winkel und Winkelpaare
# Fenster 0 … 10. Zwei Geraden schneiden sich in P(5 | 5) unter 55°. Parallelen g: y = 3 und h: y = 7, Schneidende durch
# P1(3.5 | 3) unter 55° → Q1(3.5 + 4/tan 55° | 7) = (6.301 | 7). Zahlen: 180 − 55 = 125, 90 − 55 = 35 (zahlen.py).
W1 = geo(0, 0, 10)
P = (5, 5)
P1 = (3.5, 3)
Q1 = (3.5 + 4 / math.tan(rad(55)), 7)
KREUZ = [S((0.5, 5), (9.5, 5), 1), G(P, 55, 4.5, 4.5)]
PAR = [S((0.3, 3), (9.7, 3), 1), S((0.3, 7), (9.7, 7), 1), G(P1, 55, 2.4, 8.3, 5, 3, gestrichelt=True),
       T(9.4, 3.3, 'g', 1), T(9.4, 7.3, 'h', 1)]
DREH1 = [[0.4, {'w': 0}], ['@dreht', {'w': 0}], ['@dreht+2.4', {'w': 50}]]
DREHH = [[0.3, {'d': 0}], ['@Dreht', {'d': 0}], ['@Dreht+2.2', {'d': 15}]]
SCH = (2.5, 4)

clip('winkelpaare', 1, 'Geometrie-Grundlagen sehen: Winkel und Winkelpaare',
     'Scheitel und Schenkel; Nebenwinkel ergänzen sich zu 180°, Scheitelwinkel sind gleich gross (mit Begründung); Stufen- und '
     'Wechselwinkel sind nur an Parallelen gleich gross; Komplement- und Supplementwinkel. Beispiel mit 55°.',
     ['Winkel', 'Nebenwinkel', 'Scheitelwinkel', 'Stufenwinkel', 'Wechselwinkel', 'Parallelen'], [
         sz('Winkel',
            'Ein Winkel entsteht, wenn sich ein Strahl um seinen Anfangspunkt dreht. Der Anfangspunkt heisst Scheitel, die beiden '
            'Strahlen heissen Schenkel. Die Grösse des Winkels sagt, wie weit gedreht wurde. Eine volle Drehung misst '
            'dreihundertsechzig Grad.',
            n('Scheitel und zwei Schenkel', 300, 'blau', 46, ein='@Scheitel'),
            n('Grösse: wie weit gedreht wurde', 410, 'blau', 46, ein='@Grösse'),
            f(r'\text{volle Drehung: } 360^\circ', 540, 52, ein='@volle'),
            graf(W1, [S(SCH, (9, 4), 1),
                      mit(WI(SCH, 0, 0, 2, 80), parameter=DREH1, bis='w'),
                      mit(S(SCH, (9, 4), 1), parameter=DREH1, bis=['2.5+6.5*cosd(w)', '4+6.5*sind(w)']),
                      PKT(SCH, 5, 0.13),
                      mit(T(2.4, 3.2, 'Scheitel', 5, 'middle', 28, False), ein='@Scheitel'),
                      mit(T(7.3, 3.3, 'Schenkel', 1, 'middle', 28, False), ein='@Schenkel#2'),
                      mit(T(4.6, 7.4, 'Schenkel', 1, 'end', 28, False), ein='@Schenkel#2')], ein=0.3)),
         sz('Nebenwinkel',
            'Schneiden sich zwei Geraden, entstehen vier Winkel. Alpha und Beta liegen nebeneinander an derselben Geraden: '
            'Sie heissen Nebenwinkel. Zusammen bilden sie einen gestreckten Winkel, also hundertachtzig Grad.',
            n('Nebenwinkel:|nebeneinander an einer Geraden', 300, 'blau', 44, ein='@Nebenwinkel'),
            f(r'\fb{\alpha} + \beta = 180^\circ', 500, 58, ein='@also'),
            graf(W1, KREUZ + [mit(x, ein='@Alpha') for x in WL(P, 0, 55, 'α', 2)]
                 + [mit(x, ein='@Beta') for x in WL(P, 55, 180, 'β', 5)], ein=0.3)),
         sz('Scheitelwinkel',
            'Alpha und Gamma liegen sich gegenüber: Sie heissen Scheitelwinkel. Beide haben denselben Nebenwinkel Beta. '
            'Alpha ist hundertachtzig Grad minus Beta, Gamma ebenfalls. Darum sind Scheitelwinkel immer gleich gross.',
            n('Scheitelwinkel: liegen sich gegenüber', 280, 'blau', 44, ein='@Scheitelwinkel'),
            f(r'\fb{\alpha} = 180^\circ - \beta', 390, 50, ein='@180'),
            f(r'\fc{\gamma} = 180^\circ - \beta', 490, 50, ein='@ebenfalls-0.6'),
            f(r'\Rightarrow\; \fb{\alpha} = \fc{\gamma}', 610, 58, ein='@Darum'),
            graf(W1, KREUZ + WL(P, 0, 55, 'α', 2) + [mit(x, ein='@Gamma') for x in WL(P, 180, 235, 'γ', 3)]
                 + [mit(x, ein='@Nebenwinkel') for x in WL(P, 55, 180, 'β', 5)], ein=0.3)),
         sz('Parallelen',
            'Jetzt schneidet eine Gerade zwei Parallelen g und h. Der Winkel Alpha Strich liegt an der gleichen Stelle wie Alpha, '
            'nur am anderen Schnittpunkt: ein Stufenwinkel. Der Wechselwinkel liegt am anderen Schnittpunkt auf der anderen Seite '
            'der schneidenden Geraden, zwischen den Parallelen. An Parallelen sind Stufenwinkel gleich gross, und Wechselwinkel auch.',
            n('Stufenwinkel: gleiche Lage', 290, 'orange', 44, ein='@Stufenwinkel'),
            n('Wechselwinkel: andere Seite,|zwischen den Parallelen', 400, 'gruen', 44, ein='@Wechselwinkel'),
            f(r'g \parallel h \;\Rightarrow\; \text{beide so gross wie } \fb{\alpha}', 600, 44, ein='@gleich#2'),
            graf(W1, PAR + WL(P1, 0, 55, 'α', 2) + [mit(x, ein='@Strich') for x in WL(Q1, 0, 55, 'α′', 2)]
                 + [mit(x, ein='@Wechselwinkel') for x in WL(Q1, 180, 235, 'α″', 3)], ein=0.3)),
         sz('Nur an Parallelen',
            'Das gilt nur an Parallelen. Dreht sich h, bleibt Alpha fünfundfünfzig Grad, der Stufenwinkel aber schrumpft auf '
            'vierzig Grad. Die Namen bleiben, die Gleichheit nicht.',
            n('nur an Parallelen gleich gross', 300, 'blau', 46, ein=0.5),
            f(r'g \nparallel h\!: \quad \fb{55^\circ} \ne \fd{40^\circ}', 440, 50, ein='@40'),
            n('Die Namen bleiben,|die Gleichheit nicht.', 570, 'rot', 44, ein='@Namen'),
            graf(W1, [S((0.3, 3), (9.7, 3), 1), G(P1, 55, 2.4, 8.3, 5, 3, gestrichelt=True), T(9.4, 3.3, 'g', 1),
                      mit(S((0.3, 7), (9.6, 7), 1), parameter=DREHH,
                          von=['%.3f-6*cosd(d)' % Q1[0], '7-6*sind(d)'], bis=['%.3f+3.3*cosd(d)' % Q1[0], '7+3.3*sind(d)']),
                      mit(T(0.7, 7.3, 'h', 1), aus='@Dreht'), mit(T(0.9, 6.1, 'h', 1), ein='@Dreht+2.2'),
                      mit(WI(Q1, 0, 55, 2, 56), parameter=DREHH, von='d')]
                 + WL(P1, 0, 55, '55°', 2, kursiv=False)
                 + [mit(T(7.55, 7.75, '55°', 2, 'middle', 30, False), aus='@Dreht'),
                    mit(T(7.6, 8.25, '40°', 4, 'middle', 30, False), ein='@40')], ein=0.3)),
         sz('Vorgelöst',
            'Ein Beispiel: g und h sind parallel, und Alpha misst fünfundfünfzig Grad. Sein Nebenwinkel Beta ist hundertachtzig '
            'minus fünfundfünfzig, also hundertfünfundzwanzig Grad. Der Stufenwinkel am anderen Schnittpunkt ist wieder '
            'fünfundfünfzig Grad, der Wechselwinkel ebenfalls. Unter allen acht Winkeln gibt es nur diese zwei Grössen.',
            f(r'g \parallel h, \quad \fb{\alpha = 55^\circ}', 270, 48, ein='@parallel'),
            kette(r'\beta = 180^\circ - 55^\circ', r' = \fc{125^\circ}', 380, 48, '@Nebenwinkel', '@also'),
            f(r'\text{Stufen- und Wechselwinkel: } \fc{55^\circ}', 490, 44, ein='@Schnittpunkt+1.0'),
            n('acht Winkel, zwei Grössen', 610, 'blau', 44, ein='@acht'),
            graf(W1, PAR + WL(P1, 0, 55, '55°', 2, kursiv=False)
                 + [mit(x, ein=e_) for x, e_ in zip(WL(P1, 55, 180, '125°', 3, kursiv=False), ('@Nebenwinkel', '@also'))]
                 + [mit(x, ein=e_) for x, e_ in zip(WL(Q1, 0, 55, '55°', 3, kursiv=False), ('@Stufenwinkel', '@Schnittpunkt+1.0'))]
                 + [mit(x, ein=e_) for x, e_ in zip(WL(Q1, 180, 235, '55°', 3, kursiv=False), ('@Wechselwinkel', '@ebenfalls'))]
                 + [mit(x, ein='@acht') for x in WL(P1, 180, 235, '55°', 5, kursiv=False) + WL(P1, 235, 360, '125°', 5, kursiv=False)
                    + WL(Q1, 55, 180, '125°', 5, kursiv=False) + WL(Q1, 235, 360, '125°', 5, kursiv=False)], ein=0.3)),
         sz('Komplement und Supplement',
            'Zwei weitere Namen: Komplementwinkel ergänzen sich zu neunzig Grad, Supplementwinkel zu hundertachtzig Grad. '
            'Zu fünfundfünfzig Grad gehört der Komplementwinkel fünfunddreissig Grad und der Supplementwinkel '
            'hundertfünfundzwanzig Grad. Die beiden Winkel müssen dazu nicht nebeneinanderliegen.',
            n('Komplement: zusammen @90^\\circ@', 280, 'blau', 44, ein='@Komplementwinkel'),
            n('Supplement: zusammen @180^\\circ@', 380, 'blau', 44, ein='@Supplementwinkel'),
            f(r'\fb{55^\circ} + \fc{35^\circ} = 90^\circ', 500, 48, ein='@35'),
            f(r'\fb{55^\circ} + \fc{125^\circ} = 180^\circ', 600, 48, ein='@125'),
            graf(W1, [S((2, 2.5), (9, 2.5), 1), S((2, 2.5), (2, 9), 1), S((2, 2.5), pol((2, 2.5), 6.6, 55), 5, dicke=3)]
                 + WL((2, 2.5), 0, 55, '55°', 2, 90, 1.9, kursiv=False)
                 + [mit(x, ein='@35') for x in WL((2, 2.5), 55, 90, '35°', 3, 90, 2.0, kursiv=False)]
                 + [RW((2, 2.5), 0, 90, 5, px=20)], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Nebenwinkel ergänzen sich zu hundertachtzig Grad, Scheitelwinkel sind gleich gross. Stufenwinkel und '
            'Wechselwinkel sind nur an Parallelen gleich gross.',
            titel('Zum Mitnehmen', 250, 76),
            n('Nebenwinkel: zusammen @180^\\circ@|Scheitelwinkel: gleich gross|Stufen- und Wechselwinkel:|gleich gross nur an Parallelen',
              380, 'blau', 44, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrollfragen
# F1: Geraden unter 75° in P; F3: Parallelen, Schneidende unter 60° durch P1 → Q3(3.5 + 4/tan 60° | 7) = (5.809 | 7).
Q3 = (3.5 + 4 / math.tan(rad(60)), 7)
KREUZ75 = [S((0.5, 5), (9.5, 5), 1), G(P, 75, 4.5, 4.5)]


def mittel(p, w, r0=0.5, r1=2.6):
    """Klickfläche eines Winkels: Strecke auf der Winkelhalbierenden (Richtung w), die am Scheitel beginnt (r0 = Toleranz):
    Der Abspieler kennt als Ziel nur Punkt oder Strecke, kein Winkelfeld. Mit r0 = Toleranz = 0.5 (bei 60°: 0.45) liegt
    der ganze markierte Winkelbogen (Radius 56 px = 0.74 Einheiten) im Ziel; nachgemessen mit echten Tipps (README)."""
    return [r3(pol(p, r0, w)), r3(pol(p, r1, w))]


def boegen(p, *bereiche):
    """Graue Winkelbögen: zeigen im Fragebild, wohin man tippen kann, ohne etwas zu verraten."""
    return [WI(p, a_, b_, 5, 56) for a_, b_ in bereiche]
PAR60 = [S((0.3, 3), (9.7, 3), 1), S((0.3, 7), (9.7, 7), 1), G(P1, 60, 2.4, 7.4, 5, 3, gestrichelt=True),
         T(9.4, 3.3, 'g', 1), T(9.4, 7.3, 'h', 1)]
clip('kontrolle-winkelpaare', 2, 'Geometrie-Grundlagen sehen: Kontrollfragen zu Winkelpaaren',
     'Fünf Fragen: den Scheitelwinkel antippen, einen Nebenwinkel berechnen, den Wechselwinkel antippen, Stufenwinkel an '
     'nicht parallelen Geraden und ein Komplementwinkel.',
     ['Winkelpaare', 'Scheitelwinkel', 'Wechselwinkel', 'Komplementwinkel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Scheitelwinkel liegt Alpha gegenüber, auf der anderen Seite des Schnittpunkts.',
            n('Scheitelwinkel: gegenüber', 300, 'blau', 46, ein=1.0),
            graf(W1, KREUZ75 + boegen(P, (75, 180), (180, 255), (255, 360)) + WL(P, 0, 75, 'α', 2), ein=0.05),
            graf(W1, WL(P, 180, 255, '', 3), ein=1.0, raster=False)),
         sz('Frage 2',
            'Nebenwinkel ergänzen sich zu hundertachtzig Grad. Hundertachtzig minus vierundsechzig ist hundertsechzehn Grad.',
            f(r'180^\circ - 64^\circ = \fc{116^\circ}', 300, 52, ein=1.0),
            graf(W1, [S((0.5, 5), (9.5, 5), 1), G(P, 64, 4.5, 4.5)] + WL(P, 0, 64, '64°', 2, kursiv=False), ein=0.05),
            graf(W1, WL(P, 64, 180, '116°', 3, kursiv=False), ein=1.0, raster=False)),
         sz('Frage 3',
            'Der Wechselwinkel liegt am anderen Schnittpunkt, auf der anderen Seite der schneidenden Geraden und zwischen den Parallelen.',
            n('Wechselwinkel: anderer Schnittpunkt,|andere Seite, zwischen @g@ und @h@', 300, 'blau', 42, ein=1.0),
            graf(W1, PAR60 + boegen(P1, (60, 180), (180, 240), (240, 360)) + boegen(Q3, (0, 60), (60, 180), (180, 240), (240, 360))
                 + WL(P1, 0, 60, 'α', 2), ein=0.05),
            graf(W1, WL(Q3, 180, 240, '', 3), ein=1.0, raster=False)),
         sz('Frage 4',
            'Stufenwinkel sind nur an Parallelen gleich gross. Sind die Geraden nicht parallel, unterscheiden sie sich.',
            n('gleich gross nur an Parallelen', 300, 'blau', 46, ein=1.0),
            graf(W1, [S((0.3, 3), (9.7, 3), 1), G(Q3, 12, 5.5, 3.8, 1), G(P1, 60, 2.4, 7.4, 5, 3, gestrichelt=True)], ein=0.05),
            graf(W1, WL(P1, 0, 60, '60°', 2, kursiv=False) + WL(Q3, 12, 60, '48°', 4, 56, 1.45, kursiv=False), ein=1.0, raster=False)),
         sz('Frage 5',
            'Komplementwinkel ergänzen sich zu neunzig Grad. Neunzig minus siebenunddreissig ist dreiundfünfzig Grad.',
            f(r'90^\circ - 37^\circ = \fc{53^\circ}', 300, 52, ein=1.0),
            graf(W1, [S((2, 2.5), (9, 2.5), 1), S((2, 2.5), (2, 9), 1), S((2, 2.5), pol((2, 2.5), 6.6, 37), 5, dicke=3),
                      RW((2, 2.5), 0, 90, 5, px=20)] + WL((2, 2.5), 0, 37, '37°', 2, 100, 2.2, kursiv=False)
                 + WL((2, 2.5), 37, 90, '53°', 3, 100, 2.1, kursiv=False), ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Frag bei jedem Winkelpaar zuerst nach der Lage. Und bei Stufenwinkeln und Wechselwinkeln: Sind die '
            'Geraden wirklich parallel?',
            titel('Zum Mitnehmen', 250, 76),
            n('zuerst die Lage: neben, gegenüber,|gleiche Stelle, andere Seite|dann: Sind die Geraden parallel?', 400, 'blau', 44, ein=1.0)),
     ], [
         klick('Frage 1', 'Zwei Geraden schneiden sich. Tipp in den Scheitelwinkel von α.', mittel(P, 217.5),
               'Getroffen: Er liegt α gegenüber.',
               [{'bei': mittel(P, 127.5), 'text': 'Das ist ein Nebenwinkel: Er liegt neben α an derselben Geraden.',
                 'sprich': 'Das ist ein Nebenwinkel: Er liegt neben Alpha an derselben Geraden.'},
                {'bei': mittel(P, 307.5), 'text': 'Das ist ein Nebenwinkel: Er liegt neben α an derselben Geraden.',
                 'sprich': 'Das ist ein Nebenwinkel: Er liegt neben Alpha an derselben Geraden.'},
                {'bei': mittel(P, 37.5), 'text': 'Das ist α selbst. Sein Scheitelwinkel liegt ihm gegenüber.',
                 'sprich': 'Das ist Alpha selbst. Sein Scheitelwinkel liegt ihm gegenüber.'}],
               'Nicht ganz. Grün siehst du den gesuchten Winkel.', sprich='Zwei Geraden schneiden sich. Tipp in den Scheitelwinkel von Alpha.', tol=0.5),
         wahl('Frage 2', 'Ein Winkel misst 64°. Wie gross ist sein Nebenwinkel?', ['26°', '116°', '64°'], 1,
              {1: 'Ja.', 0: 'Das ist die Ergänzung auf 90°. Wozu ergänzen sich Nebenwinkel?', 2: 'Gleich gross sind Scheitelwinkel. Nebenwinkel ergänzen sich.'},
              sprich='Ein Winkel misst vierundsechzig Grad. Wie gross ist sein Nebenwinkel?',
              rueck_sprich={0: 'Das ist die Ergänzung auf neunzig Grad. Wozu ergänzen sich Nebenwinkel?',
                            2: 'Gleich gross sind Scheitelwinkel. Nebenwinkel ergänzen sich.'}),
         klick('Frage 3', 'g und h sind parallel. Tipp in den Wechselwinkel von α.', mittel(Q3, 210, 0.45, 2.0),
               'Getroffen: anderer Schnittpunkt, andere Seite, zwischen den Parallelen.',
               [{'bei': mittel(Q3, 30, 0.45, 2.0), 'text': 'Das ist der Stufenwinkel: gleiche Lage wie α.',
                 'sprich': 'Das ist der Stufenwinkel: gleiche Lage wie Alpha.'},
                {'bei': mittel(P1, 210, 0.45, 2.0), 'text': 'Das ist der Scheitelwinkel von α: Er liegt am gleichen Schnittpunkt.',
                 'sprich': 'Das ist der Scheitelwinkel von Alpha: Er liegt am gleichen Schnittpunkt.'},
                {'bei': mittel(P1, 30, 0.45, 2.0), 'text': 'Das ist α selbst. Der Wechselwinkel liegt am anderen Schnittpunkt.',
                 'sprich': 'Das ist Alpha selbst. Der Wechselwinkel liegt am anderen Schnittpunkt.'},
                {'bei': mittel(P1, 120, 0.45, 2.0), 'text': 'Das ist ein Nebenwinkel von α: gleicher Schnittpunkt. Der Wechselwinkel liegt am anderen.',
                 'sprich': 'Das ist ein Nebenwinkel von Alpha: gleicher Schnittpunkt. Der Wechselwinkel liegt am anderen.'},
                {'bei': mittel(P1, 300, 0.45, 2.0), 'text': 'Das ist ein Nebenwinkel von α: gleicher Schnittpunkt. Der Wechselwinkel liegt am anderen.',
                 'sprich': 'Das ist ein Nebenwinkel von Alpha: gleicher Schnittpunkt. Der Wechselwinkel liegt am anderen.'},
                {'bei': mittel(Q3, 300, 0.45, 2.0), 'text': 'Richtiger Schnittpunkt, zwischen den Parallelen — aber auf derselben Seite der schneidenden Geraden wie α.',
                 'sprich': 'Richtiger Schnittpunkt, zwischen den Parallelen, aber auf derselben Seite der schneidenden Geraden wie Alpha.'},
                {'bei': mittel(Q3, 120, 0.45, 2.0), 'text': 'Dieser Winkel liegt ausserhalb der Parallelen. α und sein Wechselwinkel liegen beide dazwischen.',
                 'sprich': 'Dieser Winkel liegt ausserhalb der Parallelen. Alpha und sein Wechselwinkel liegen beide dazwischen.'}],
               'Nicht ganz. Grün siehst du den gesuchten Winkel.', sprich='g und h sind parallel. Tipp in den Wechselwinkel von Alpha.', tol=0.45),
         wahl('Frage 4', 'Eine Gerade schneidet zwei Geraden, die nicht parallel sind. Sind die Stufenwinkel gleich gross?',
              ['Ja, Stufenwinkel sind immer gleich gross.', 'Nein, gleich gross sind sie nur an Parallelen.', 'Nein, sie ergänzen sich dann zu 180°.'], 1,
              {1: 'Ja.', 0: 'Der Name sagt nur, wo die Winkel liegen. Was braucht es für die Gleichheit?',
               2: 'Zu 180° ergänzen sich Nebenwinkel. Stufenwinkel liegen an zwei Schnittpunkten.'},
              rueck_sprich={2: 'Zu hundertachtzig Grad ergänzen sich Nebenwinkel. Stufenwinkel liegen an zwei Schnittpunkten.'}),
         wahl('Frage 5', 'Wie gross ist der Komplementwinkel von 37°?', ['53°', '143°', '323°'], 0,
              {0: 'Ja.', 1: 'Das ist der Supplementwinkel: die Ergänzung auf 180°.', 2: 'Das ist die Ergänzung auf die volle Drehung.'},
              sprich='Wie gross ist der Komplementwinkel von siebenunddreissig Grad?',
              rueck_sprich={1: 'Das ist der Supplementwinkel: die Ergänzung auf hundertachtzig Grad.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung: Grad und Radiant
# Einheitskreis um M(0 | 0) im Fenster −1.6 … 1.6. Zahlen (zahlen.py): 1 rad = 57.30°; 75° = 5π/12 = 1.309 rad;
# 2π/3 = 120°; π/5 = 36°, Nebenwinkel 4π/5 = 144°.
WE = geo(-1.6, -1.6, 3.2)
EK = [KR(M0, 1, 5, 0, 2), S(M0, (1, 0), 1)]
MP = PKT(M0, 5, 0.03)


def lauf(t0, t1, w0, w1, vor=0.3):
    return [[vor, {'w': w0}], [t0, {'w': w0}], [t1, {'w': w1}]]


def zeiger(par, farbe=1):
    """Bewegter Radius mit orangem Bogen, Winkelmarke und Punkt auf dem Kreis."""
    return [mit(WI(M0, 0, 0, 2, 64), parameter=par, bis='w'),
            mit(BOG(M0, 1, 0, 0, 2, 9), parameter=par, bis='w'),
            mit(S(M0, (1, 0), farbe), parameter=par, bis=['cosd(w)', 'sind(w)']),
            mit(PKT((1, 0), 5, 0.035), parameter=par, m=['cosd(w)', 'sind(w)'])]


L1 = lauf('@Bogen', '@Bogen+2.6', 0.5, 60)
L2 = lauf('@dreht', '@dreht+3.0', 0.5, 57.3)
L3 = lauf('@Umfang', '@Umfang+3.4', 0.5, 359.5)
L4 = [[0.3, {'w': 75}], ['@Zurück', {'w': 75}], ['@Zurück+1.6', {'w': 120}]]
clip('radiant', 3, 'Geometrie-Grundlagen sehen: Grad und Radiant',
     'Zwei Winkelmasse: Grad teilt die volle Drehung in 360 Teile, Radiant misst den Bogen im Kreis mit Radius 1. '
     '1 rad ≈ 57.3°, 180° = π rad; umrechnen in beide Richtungen (75° = 5π/12, 2π/3 = 120°) und in beiden Massen gleich rechnen.',
     ['Radiant', 'Bogenmass', 'Gradmass', 'Winkelmass', 'umrechnen', 'Einheitskreis'], [
         sz('Zwei Masse',
            'Für Winkel gibt es zwei Masse. Das Gradmass teilt die volle Drehung in dreihundertsechzig gleiche Teile. '
            'Das Bogenmass misst stattdessen eine Länge: den Bogen, den der Winkel aus einem Kreis mit Radius eins ausschneidet. '
            'Die Einheit des Bogenmasses heisst Radiant.',
            n('Gradmass: volle Drehung @= 360^\\circ@', 290, 'blau', 44, ein='@teilt-0.6'),
            n('Bogenmass: Länge des Bogens|im Kreis mit Radius 1', 420, 'orange', 44, ein='@Bogenmass'),
            n('Einheit: Radiant (rad)', 600, 'blau', 44, ein='@Radiant-0.8'),
            graf(WE, EK + zeiger(L1) + [MP, T(0.5, -0.17, '1', 1, 'middle', 30, False)], ein=0.3)),
         sz('Ein Radiant',
            'Der Radius dreht sich so weit, bis der Bogen genau so lang ist wie der Radius selbst. Dieser Winkel misst ein Radiant. '
            'In Grad sind das etwa siebenundfünfzig Komma drei Grad.',
            f(r'\fb{\text{Bogen}} = \text{Radius} \;\Rightarrow\; \fb{1\,\mathrm{rad}}', 310, 46, ein='@Radiant'),
            f(r'1\,\mathrm{rad} \approx 57.3^\circ', 450, 56, ein='@etwa'),
            graf(WE, EK + zeiger(L2) + [MP, T(0.5, -0.17, '1', 1, 'middle', 30, False),
                                        mit(T(1.08, 0.5, '1', 2, 'start', 30, False), ein='@Radiant')], ein=0.3)),
         sz('Voller Kreis',
            'Wie viel Radiant hat die volle Drehung? So viel, wie der ganze Kreis lang ist. Der Umfang ist zwei Pi mal Radius, '
            'beim Radius eins also zwei Pi. Die volle Drehung misst zwei Pi Radiant, die halbe Drehung Pi Radiant. Das ist die '
            'Brücke zwischen den Massen: hundertachtzig Grad sind Pi Radiant.',
            kette(r'u = 2\pi \cdot 1', r' = 2\pi', 280, 48, '@Umfang+1.0', '@also'),
            f(r'360^\circ = 2\pi\,\mathrm{rad}', 390, 48, ein='@volle#2'),
            f(r'\fc{180^\circ = \pi\,\mathrm{rad}}', 520, 62, ein='@180'),
            graf(WE, EK + zeiger(L3) + [MP, mit(BOG(M0, 1, 0, 180, 3, 11), ein='@halbe'),
                                        mit(S((-1, 0), (1, 0), 3, dicke=3), ein='@halbe'),
                                        mit(T(0, 1.15, 'π', 3, 'middle', 34, False), ein='@halbe')], ein=0.3)),
         sz('Umrechnen',
            'Zum Umrechnen brauchst du nur diese Brücke. Von Grad zu Radiant multiplizierst du mit Pi durch hundertachtzig. '
            'Fünfundsiebzig Grad sind fünfundsiebzig Hundertachtzigstel Pi, gekürzt fünf Zwölftel Pi. Das sind etwa eins Komma '
            'drei eins Radiant. Zurück multiplizierst du mit hundertachtzig durch Pi: Zwei Drittel Pi sind hundertzwanzig Grad.',
            kette(r'\fb{75^\circ} \cdot \tfrac{\pi}{180^\circ} = \tfrac{75\pi}{180}', r' = \fc{\tfrac{5\pi}{12}}', 280, 46, '@75', '@gekürzt'),
            f(r'\approx 1.31\,\mathrm{rad}', 390, 46, ein='@etwa'),
            kette(r'\fb{\tfrac{2\pi}{3}} \cdot \tfrac{180^\circ}{\pi}', r' = \fc{120^\circ}', 540, 46, '@Zurück+1.0', '@sind#3'),
            graf(WE, EK + zeiger(L4) + [MP, mit(T(1.05, 0.75, '75°', 2, 'start', 30, False), aus='@Zurück'),
                                        mit(T(0.95, 0.85, '2π/3', 2, 'start', 30, False), ein='@Zurück+1.6')], ein=0.3)),
         sz('Wichtige Winkel',
            'Vier Winkel begegnen dir immer wieder: dreissig Grad sind Pi Sechstel, fünfundvierzig Grad Pi Viertel, sechzig Grad '
            'Pi Drittel und neunzig Grad Pi Halbe. Als Bruchteil von Pi geschrieben ist der Wert exakt; die Dezimalzahl ist gerundet.',
            f(r'30^\circ = \tfrac{\pi}{6} \qquad 45^\circ = \tfrac{\pi}{4}', 300, 48, ein='@30'),
            f(r'60^\circ = \tfrac{\pi}{3} \qquad 90^\circ = \tfrac{\pi}{2}', 420, 48, ein='@60'),
            n('Bruchteil von @\\pi@: exakt', 570, 'blau', 44, ein='@Bruchteil'),
            graf(WE, EK + [MP]
                 + [mit(S(M0, pol(M0, 1, w_), 2, dicke=3), ein=e_) for w_, e_ in ((30, '@30'), (45, '@45'), (60, '@60'), (90, '@90'))]
                 + [mit(T(pol(M0, 1.2, w_)[0], pol(M0, 1.2, w_)[1] - 0.04, t_, 2, 'middle', 28, False), ein=e_)
                    for w_, t_, e_ in ((28, 'π/6', '@30'), (45, 'π/4', '@45'), (62, 'π/3', '@60'), (90, 'π/2', '@90'))], ein=0.3)),
         sz('Gleichwertig',
            'Mit beiden Massen rechnest du genau gleich. Der Nebenwinkel von Pi Fünftel ist Pi minus Pi Fünftel, also vier Fünftel Pi. '
            'In Grad dieselbe Rechnung: hundertachtzig minus sechsunddreissig, gleich hundertvierundvierzig Grad. Nur mischen darfst '
            'du die Masse nicht. Am Taschenrechner zeigt die Kopfzeile, welches Mass eingestellt ist: DEG für Grad, RAD für Radiant.',
            kette(r'\pi - \fb{\tfrac{\pi}{5}}', r' = \fc{\tfrac{4\pi}{5}}', 280, 50, '@minus', '@also'),
            kette(r'180^\circ - \fb{36^\circ}', r' = \fc{144^\circ}', 400, 50, '@Grad', '@gleich#2'),
            n('Masse nicht mischen', 520, 'rot', 44, ein='@mischen'),
            n('Kopfzeile: DEG oder RAD', 620, 'blau', 44, ein='@Kopfzeile'),
            graf(WE, [S((-1.45, 0), (1.45, 0), 1), S(M0, pol(M0, 1.35, 36), 1), MP]
                 + WL(M0, 0, 36, 'π/5', 2, 110, 0.66, 30, False, 0.04)
                 + [mit(x, ein='@also') for x in WL(M0, 36, 180, '4π/5', 3, 70, 0.48, 30, False, 0.04)], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Hundertachtzig Grad sind Pi Radiant. Von Grad zu Radiant mal Pi durch hundertachtzig, zurück mal '
            'hundertachtzig durch Pi. Und ein Radiant sind etwa siebenundfünfzig Grad.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'180^\circ = \pi\,\mathrm{rad}', 395, 56, ein=1.0),
            f(r'\text{Grad} \to \text{rad: } \cdot \tfrac{\pi}{180^\circ} \qquad \text{rad} \to \text{Grad: } \cdot \tfrac{180^\circ}{\pi}', 520, 40, ein='@Von'),
            f(r'1\,\mathrm{rad} \approx 57^\circ', 640, 48, ein='@Und')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrollfragen
STRICHE = [S(pol(M0, 0.93, k * 45), pol(M0, 1.07, k * 45), 5, dicke=3) for k in range(8)]
clip('kontrolle-radiant', 4, 'Geometrie-Grundlagen sehen: Kontrollfragen zu Grad und Radiant',
     'Fünf Fragen: 72° in Radiant, π/10 in Grad, 7π/4 am Kreis antippen, 1 rad mit 60° vergleichen und ein Nebenwinkel in Radiant.',
     ['Radiant', 'Gradmass', 'umrechnen', 'Einheitskreis', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zweiundsiebzig Hundertachtzigstel Pi, gekürzt mit sechsunddreissig: zwei Fünftel Pi.',
            f(r'72^\circ \cdot \tfrac{\pi}{180^\circ} = \tfrac{72\pi}{180} = \fc{\tfrac{2\pi}{5}}', 300, 50, ein=1.0),
            graf(WE, EK + [MP, S(M0, pol(M0, 1, 72), 1), BOG(M0, 1, 0, 72, 2, 9)] + WL(M0, 0, 72, '72°', 2, 64, 0.45, 30, False, 0.04), ein=1.0)),
         sz('Frage 2',
            'Pi sind hundertachtzig Grad. Ein Zehntel davon sind achtzehn Grad.',
            f(r'\tfrac{\pi}{10} = \tfrac{180^\circ}{10} = \fc{18^\circ}', 300, 52, ein=1.0),
            graf(WE, EK + [MP, S(M0, pol(M0, 1, 18), 1), BOG(M0, 1, 0, 18, 2, 9), T(1.1, 0.12, 'π/10', 2, 'start', 30, False)], ein=1.0)),
         sz('Frage 3',
            'Pi Viertel sind fünfundvierzig Grad. Sieben davon sind dreihundertfünfzehn Grad: gegen den Uhrzeigersinn gezählt, '
            'liegt der Punkt rechts unten.',
            f(r'\tfrac{7\pi}{4} = 7 \cdot 45^\circ = \fc{315^\circ}', 300, 52, ein=1.0),
            graf(WE, EK + STRICHE + [MP, T(1.15, 0.1, '0', 5, 'start', 28, False)], ein=0.05),
            graf(WE, [BOG(M0, 1, 0, 315, 3, 9), S(M0, pol(M0, 1, 315), 3), PKT(pol(M0, 1, 315), 3, 0.045)], ein=1.0, raster=False)),
         sz('Frage 4',
            'Ein Radiant sind etwa siebenundfünfzig Komma drei Grad. Sechzig Grad sind also ein wenig grösser.',
            f(r'1\,\mathrm{rad} \approx 57.3^\circ \lt \fc{60^\circ}', 300, 52, ein=1.0),
            graf(WE, EK + [MP, S(M0, pol(M0, 1, 57.3), 2), S(M0, pol(M0, 1, 60), 3), T(1.02, 0.72, '1 rad', 2, 'start', 28, False),
                           T(0.45, 1.08, '60°', 3, 'middle', 28, False)], ein=1.0)),
         sz('Frage 5',
            'Nebenwinkel ergänzen sich zu Pi. Pi minus ein Achtel Pi sind sieben Achtel Pi.',
            f(r'\pi - \tfrac{\pi}{8} = \fc{\tfrac{7\pi}{8}}', 300, 54, ein=1.0),
            graf(WE, [S((-1.45, 0), (1.45, 0), 1), S(M0, pol(M0, 1.35, 22.5), 1), MP]
                 + WL(M0, 0, 22.5, 'π/8', 2, 150, 0.85, 30, False, 0.04) + WL(M0, 22.5, 180, '7π/8', 3, 70, 0.48, 30, False, 0.04), ein=1.0)),
         sz('Merke',
            'Zum Mitnehmen: Denk bei Pi an hundertachtzig Grad. Dann wird aus jedem Bruchteil von Pi ein Winkel, den du dir '
            'vorstellen kannst.',
            titel('Zum Mitnehmen', 250, 76),
            f(r'\pi \;\widehat{=}\; 180^\circ', 400, 60, ein=1.0),
            n('Bruchteil von @\\pi@ → Bruchteil von @180^\\circ@', 540, 'blau', 42, ein='@Dann')),
     ], [
         wahl('Frage 1', 'Wie viel Radiant sind 72°?', ['π/5', '2π/5', '5π/2'], 1,
              {1: 'Ja.', 0: 'Wie viel Grad sind π/5? Vergleich mit 72°.', 2: 'Verkehrt herum: Zu Radiant geht es mit π durch 180°.'},
              sprich='Wie viel Radiant sind zweiundsiebzig Grad?',
              rueck_sprich={0: 'Wie viel Grad sind Pi Fünftel? Vergleich mit zweiundsiebzig Grad.',
                            2: 'Verkehrt herum: Zu Radiant geht es mit Pi durch hundertachtzig Grad.'}, k=1),
         wahl('Frage 2', 'Wie viel Grad sind π/10?', ['10°', '36°', '18°'], 2,
              {2: 'Ja.', 0: 'Die 10 ist der Nenner. Wie viel Grad sind π?', 1: 'Das wäre ein Zehntel der vollen Drehung. π ist die halbe.'},
              sprich='Wie viel Grad sind Pi Zehntel?',
              rueck_sprich={0: 'Die Zehn ist der Nenner. Wie viel Grad sind Pi?', 1: 'Das wäre ein Zehntel der vollen Drehung. Pi ist die halbe.'}, k=0),
         klick('Frage 3', 'Die Striche teilen den Kreis in Schritte von π/4, gezählt wird von 0 aus gegen den Uhrzeigersinn. Tipp den Punkt zu 7π/4 an.',
               r3(pol(M0, 1, 315)), 'Getroffen: sieben Schritte von 45°, also 315°.',
               [{'bei': r3(pol(M0, 1, 45)), 'text': 'Das ist π/4. Du hast im Uhrzeigersinn gezählt.', 'sprich': 'Das ist Pi Viertel. Du hast im Uhrzeigersinn gezählt.'},
                {'bei': r3(pol(M0, 1, 270)), 'text': 'Das sind sechs Schritte: 3π/2.', 'sprich': 'Das sind sechs Schritte: drei Halbe Pi.'},
                {'bei': r3(pol(M0, 1, 225)), 'text': 'Das sind fünf Schritte: 5π/4.', 'sprich': 'Das sind fünf Schritte: fünf Viertel Pi.'}],
               FALSCH, sprich='Die Striche teilen den Kreis in Schritte von Pi Viertel, gezählt wird von null aus gegen den Uhrzeigersinn. '
               'Tipp den Punkt zu sieben Viertel Pi an.', tol=0.22),
         wahl('Frage 4', 'Welcher Winkel ist grösser: 1 rad oder 60°?', ['1 rad', '60°', 'Beide sind gleich gross.'], 1,
              {1: 'Ja.', 0: 'Wie viel Grad sind 1 rad ungefähr?', 2: 'Fast, aber nicht genau. Wie viel Grad sind 1 rad ungefähr?'},
              sprich='Welcher Winkel ist grösser: ein Radiant oder sechzig Grad?',
              rueck_sprich={0: 'Wie viel Grad sind ein Radiant ungefähr?', 2: 'Fast, aber nicht genau. Wie viel Grad sind ein Radiant ungefähr?'}),
         wahl('Frage 5', 'Wie gross ist der Nebenwinkel von π/8?', ['3π/8', '9π/8', '7π/8'], 2,
              {2: 'Ja.', 0: 'Das ist die Ergänzung auf π/2, den rechten Winkel.', 1: 'Zusammen sind Nebenwinkel π. Liegt der gesuchte Winkel über oder unter π?'},
              sprich='Wie gross ist der Nebenwinkel von Pi Achtel?',
              rueck_sprich={0: 'Das ist die Ergänzung auf Pi Halbe, den rechten Winkel.', 1: 'Zusammen sind Nebenwinkel Pi. Liegt der gesuchte Winkel über oder unter Pi?'}, k=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung: Vom Text zur Skizze
# Fenster 0 … 10. Leiter 5 m, Abstand 3 m, Höhe 4 m (1.5 Einheiten je Meter): Fuss L(2.5 | 1.5), Wandfuss W(7 | 1.5),
# Spitze T(7 | 7.5). Masten 3 m und 11 m im Abstand 15 m (0.5 Einheiten je Meter): Seil √(15² + 8²) = 17 m.
# Giebel 16 m breit, 6 m hoch: Dachschräge √(8² + 6²) = 10 m (zahlen.py).
LF, WF, TP = (2.5, 1.5), (7, 1.5), (7, 7.5)
# Szene Drehwinkel: Start (1 | 3), Knick K(5.5 | 3), Drehung 110° nach links, zweites Wegstück 3.4 Einheiten; im Dreieck 70°.
DS, DK = (1, 3), (5.5, 3)
DZ = pol(DK, 3.4, 110)
BODEN = S((0.8, 1.5), (9.2, 1.5), 5, dicke=3)
WAND = S((7, 1.5), (7, 9), 5, dicke=7)
LEITER = S(LF, TP, 1, dicke=6)
MA, MB, SA_, SB_ = (1.5, 1.5), (9, 1.5), (1.5, 3), (9, 7)
MASTEN = [S((0.6, 1.5), (9.8, 1.5), 5, dicke=3), S(MA, SA_, 1, dicke=7), S(MB, SB_, 1, dicke=7)]
VERZ = [[0.3, {'a': 2.5, 'b': 7.5}], ['@sein+0.2', {'a': 2.5, 'b': 7.5}], ['@sein+2.4', {'a': 0.8, 'b': 4.6}]]
clip('skizze', 5, 'Geometrie-Grundlagen sehen: Vom Text zur Skizze',
     'Vier Schritte — lesen, skizzieren, beschriften, prüfen — an der Leiter (5 m, 3 m von der Wand: 4 m hoch). Eine Skizze muss '
     'nicht massstäblich sein, aber die Beziehungen müssen stimmen. Der Drehwinkel liegt an der Verlängerung (110°: im Dreieck 70°). '
     'Hilfslinien erzeugen rechtwinklige Dreiecke (Masten, Giebel).',
     ['Skizze', 'Textaufgabe', 'Hilfslinie', 'Drehwinkel', 'rechter Winkel', 'beschriften', 'Pythagoras'], [
         sz('Lesen',
            'Eine Leiter von fünf Metern Länge lehnt an einer Wand. Ihr Fuss steht drei Meter von der Wand entfernt. Wie hoch '
            'reicht sie? Lies zuerst genau: Was ist gegeben, was ist gesucht?',
            n('Leiter, 5 m lang, an einer Wand;|Fuss 3 m von der Wand entfernt', 280, 'tinte', 42, ein=0.4),
            n('gegeben: Leiter 5 m, Abstand 3 m', 470, 'orange', 42, ein='@gegeben'),
            n('gesucht: Höhe @h@', 570, 'gruen', 42, ein='@gesucht'),
            graf(W1, [mit(BODEN, ein='@steht'), mit(WAND, ein='@Wand'), mit(LEITER, ein='@Leiter')], ein=0.3)),
         sz('Skizzieren',
            'Dann skizzierst du: den Boden waagrecht, die Wand senkrecht, die Leiter schräg. Boden und Wand schliessen einen rechten '
            'Winkel ein. Zeichne ihn ein, denn er entscheidet über die Rechnung.',
            n('Skizze: Boden, Wand, Leiter', 300, 'blau', 44, ein='@Boden'),
            n('rechten Winkel einzeichnen', 410, 'blau', 44, ein='@rechten'),
            graf(W1, [mit(BODEN, ein='@Boden'), mit(WAND, ein='@senkrecht-0.2'), mit(LEITER, ein='@Leiter'),
                      mit(RW(WF, 90, 180, 5, px=26), ein='@rechten')], ein=0.3)),
         sz('Beschriften',
            'Jetzt beschriftest du: fünf Meter an die Leiter, drei Meter an den Boden, h an die Wand. Die Leiter liegt dem rechten '
            'Winkel gegenüber. Sie ist die Hypotenuse.',
            n('jede Zahl an ihre Strecke', 300, 'blau', 44, ein='@beschriftest'),
            n('Leiter = Hypotenuse', 410, 'blau', 44, ein='@Hypotenuse'),
            graf(W1, [BODEN, WAND, LEITER, RW(WF, 90, 180, 5, px=26),
                      mit(T(4.2, 4.9, '5 m', 2, 'end', 32, False), ein='@fünf'),
                      mit(T(4.75, 0.75, '3 m', 2, 'middle', 32, False), ein='@drei'),
                      mit(T(7.5, 4.4, 'h', 3, 'start', 34), ein='@h')], ein=0.3)),
         sz('Rechnen',
            'Erst jetzt rechnest du: h Quadrat plus drei Quadrat gleich fünf Quadrat. h ist die Wurzel aus sechzehn, also vier Meter. '
            'Ein Blick zurück auf die Skizze: h ist kürzer als die Leiter. Das passt.',
            f(r'\fc{h}^2 + 3^2 = 5^2', 290, 52, ein='@rechnest+0.8'),
            f(r'\fc{h} = \sqrt{25 - 9} = \sqrt{16} = \fc{4\,\mathrm{m}}', 410, 48, ein='@Wurzel'),
            n('@4\\,\\mathrm{m} \\lt 5\\,\\mathrm{m}@: passt zur Skizze', 550, 'gruen', 44, ein='@Blick'),
            graf(W1, [BODEN, WAND, LEITER, RW(WF, 90, 180, 5, px=26), T(4.2, 4.9, '5 m', 2, 'end', 32, False),
                      T(4.75, 0.75, '3 m', 2, 'middle', 32, False), mit(T(7.5, 4.4, 'h', 3, 'start', 34), aus='@also'),
                      mit(T(7.5, 4.4, 'h = 4 m', 3, 'start', 32, False), ein='@also')], ein=0.3)),
         sz('Nicht massstäblich',
            'Eine Skizze muss nicht massstäblich sein. Auch verzerrt führt sie zur gleichen Rechnung. Entscheidend sind die '
            'Beziehungen: Was steht senkrecht, was liegt wo, und welche Zahl gehört an welche Strecke?',
            n('nicht massstäblich — macht nichts', 300, 'blau', 44, ein='@massstäblich'),
            n('entscheidend: rechter Winkel, Lage,|Zahl an der richtigen Strecke', 430, 'blau', 44, ein='@Entscheidend'),
            graf(W1, [BODEN, mit(S((7, 1.5), (7, 9), 5, dicke=7), parameter=VERZ, bis=[7, 'b+1.5']),
                      mit(S(LF, TP, 1, dicke=6), parameter=VERZ, von=['a', 1.5], bis=[7, 'b']),
                      RW(WF, 90, 180, 5, px=26),
                      mit(T(4.2, 4.9, '5 m', 2, 'end', 32, False), parameter=VERZ, bei=['(a+7)/2-0.55', '(1.5+b)/2+0.4']),
                      mit(T(4.75, 0.75, '3 m', 2, 'middle', 32, False), parameter=VERZ, bei=['(a+7)/2', 0.75]),
                      mit(T(7.5, 4.4, 'h', 3, 'start', 34), parameter=VERZ, bei=[7.5, '(1.5+b)/2-0.1'])], ein=0.3)),
         sz('Drehwinkel',
            'Auch Winkel brauchen ihren Platz. Ein Schiff fährt geradeaus und dreht dann um hundertzehn Grad nach links. Gedreht '
            'wird gegenüber der bisherigen Richtung: Der Drehwinkel liegt zwischen der Verlängerung des ersten Wegstücks und dem '
            'neuen Kurs. Im Dreieck aus Start, Wendepunkt und Ziel liegt sein Nebenwinkel: hundertachtzig minus hundertzehn, also '
            'siebzig Grad. Zeichne einen gegebenen Winkel deutlich so, wie er ist: stumpf als stumpf, spitz als spitz.',
            n('Drehwinkel: zwischen Verlängerung|und neuem Kurs', 270, 'orange', 42, ein='@Drehwinkel'),
            kette(r'\text{im Dreieck: } 180^\circ - \fb{110^\circ}', r' = \fc{70^\circ}', 440, 44, '@Nebenwinkel', '@also'),
            n('gegebene Winkel deutlich zeichnen:|stumpf als stumpf, spitz als spitz', 560, 'blau', 42, ein='@Zeichne'),
            graf(W1, [S(DS, DK, 1), PKT(DS), PKT(DK), T(1, 2.3, 'Start', 5, 'middle', 28, False), T(5.3, 2.3, 'K', 5, 'middle', 28, False),
                      mit(S(DK, DZ, 1), ein='@dann'), mit(PKT(DZ), ein='@dann'),
                      mit(T(DZ[0], DZ[1] + 0.35, 'Ziel', 5, 'middle', 28, False), ein='@dann'),
                      mit(S(DK, (9.4, 3), 5, True, 3), ein='@Verlängerung')]
                 + [mit(x, ein=e_) for x, e_ in zip(WL(DK, 0, 110, '110°', 2, 70, 1.55, kursiv=False), ('@Verlängerung', '@Verlängerung'))]
                 + [mit(S(DS, DZ, 3, True, 3), ein='@Dreieck')]
                 + [mit(x, ein=e_) for x, e_ in zip(WL(DK, 110, 180, '70°', 3, 44, 1.2, kursiv=False), ('@Nebenwinkel', '@also'))], ein=0.3)),
         sz('Hilfslinie',
            'Manchmal fehlt das Dreieck noch. Zwei Masten, drei und elf Meter hoch, stehen fünfzehn Meter auseinander. Gesucht ist '
            'die Länge des Seils zwischen den Spitzen. Eine waagrechte Hilfslinie von der tieferen Spitze zum höheren Mast erzeugt '
            'ein rechtwinkliges Dreieck. Seine Katheten sind fünfzehn Meter und elf minus drei, also acht Meter. Das Seil ist die '
            'Wurzel aus fünfzehn Quadrat plus acht Quadrat: siebzehn Meter.',
            n('Hilfslinie: waagrecht|von der tieferen Spitze', 270, 'orange', 42, ein='@Hilfslinie'),
            kette(r'\text{Katheten: } \fb{15\,\mathrm{m}} \text{ und } 11 - 3', r' = \fb{8\,\mathrm{m}}', 440, 42, '@Seine', '@also'),
            kette(r'\sqrt{15^2 + 8^2} = \sqrt{289}', r' = \fc{17\,\mathrm{m}}', 560, 46, '@Wurzel', '@Wurzel+3.0', '@Wurzel+3.3'),
            graf(W1, MASTEN + [T(1.0, 2.1, '3 m', 5, 'end', 28, False), T(9.25, 4.2, '11 m', 5, 'start', 28, False),
                               T(5.25, 0.8, '15 m', 5, 'middle', 28, False),
                               mit(S(SA_, SB_, 3, True, 5), ein='@Länge'),
                               mit(S(SA_, (9, 3), 2, dicke=4), ein='@Hilfslinie'), mit(RW((9, 3), 90, 180, 2, px=22), ein='@erzeugt'),
                               mit(T(5.25, 2.3, '15 m', 2, 'middle', 28, False), ein='@Seine'),
                               mit(T(8.6, 4.8, '8 m', 2, 'end', 28, False), ein='@also'),
                               mit(T(4.7, 5.6, '17 m', 3, 'end', 30, False), ein='@Wurzel+3.0')], ein=0.3)),
         sz('Symmetrie',
            'Im gleichschenkligen Dreieck hilft die Höhe auf die Basis: Sie halbiert die Basis und erzeugt zwei rechtwinklige '
            'Dreiecke. Ein Dachgiebel ist sechzehn Meter breit und sechs Meter hoch. Die halbe Breite ist acht Meter, die Dachschräge '
            'also die Wurzel aus acht Quadrat plus sechs Quadrat: zehn Meter.',
            n('Höhe auf die Basis:|halbiert die Basis', 280, 'orange', 42, ein='@Höhe'),
            f(r'\tfrac{16\,\mathrm{m}}{2} = \fb{8\,\mathrm{m}}', 450, 46, ein='@halbe#2'),
            kette(r'\sqrt{8^2 + 6^2} = \sqrt{100}', r' = \fc{10\,\mathrm{m}}', 570, 46, '@Wurzel', '@Wurzel+2.6', '@Wurzel+2.9'),
            graf(W1, [V([(1, 3), (9, 3), (5, 6)], 1, 0.1), mit(S((5, 3), (5, 6), 2, True, 4), ein='@Höhe'),
                      mit(RW((5, 3), 0, 90, 2, px=22), ein='@erzeugt'),
                      mit(T(5, 2.2, '16 m', 5, 'middle', 28, False), ein='@Dachgiebel+0.8', aus='@halbe#2'),
                      mit(T(5.3, 4.2, '6 m', 2, 'start', 28, False), ein='@hoch'),
                      mit(T(7, 2.2, '8 m', 2, 'middle', 28, False), ein='@halbe#2'),
                      mit(T(7.5, 5.0, '10 m', 3, 'start', 30, False), ein='@Wurzel+2.6')], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: vier Schritte. Lesen, skizzieren, beschriften, und nach dem Rechnen prüfen. Zeichne rechte Winkel '
            'ein, schreib jede Zahl an ihre Strecke, und such bei Bedarf eine Hilfslinie, die ein rechtwinkliges Dreieck erzeugt.',
            titel('Zum Mitnehmen', 250, 76),
            n('1 lesen, 2 skizzieren, 3 beschriften,|rechnen, dann 4 prüfen', 380, 'blau', 44, ein=0.8),
            n('rechte Winkel einzeichnen|Hilfslinie → rechtwinkliges Dreieck', 540, 'blau', 44, ein='@Zeichne')),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrollfragen
# F1: Leiter 6.5 m, Abstand 2.5 m, Höhe 6 m (1 Einheit je Meter): L(4.5 | 1.5), W(7 | 1.5), T(7 | 7.5).
# F2: Start (1 | 6), Knick K(5.5 | 6), Drehung 40° nach rechts. F3: Masten 2 m und 5 m, Abstand 7 m (1 Einheit je Meter).
L2_, K2 = (4.5, 1.5), (5.5, 6)
# F1: An jeder Seite steht ein leeres Feld für die Beschriftung (1.2 × 0.7), direkt neben der Seite. Getippt werden darf die
# Seite oder ihr Feld. Der Abspieler kennt nur Strecke + Toleranz; darum läuft jede Tippfläche als Streifen NEBEN der Seite
# (Achse im Abstand 0.745, Toleranz 0.75): Er reicht von der Seite selbst bis zum äusseren Rand des Feldes, aber nicht über
# die Seite hinaus — so zählt kein Punkt von Boden oder Wand als «Leiter», obwohl alle drei Linien in Ecken zusammenlaufen.
_LU, _LN = (2.5 / 6.5, 6 / 6.5), (-6 / 6.5, 2.5 / 6.5)          # Leiter: Richtung und Normale nach links oben


def _leiter(t, ab):
    return (4.5 + 2.5 * t + ab * _LN[0], 1.5 + 6 * t + ab * _LN[1])


FL, FB, FW = _leiter(0.5, 0.8), (5.75, 1.0), (7.75, 4.5)
ZL = [_leiter(0.12, 0.745), _leiter(0.92, 0.745)]
ZB = [(4.9, 1.1), (6.4, 1.1)]
ZW = [(7.65, 2.1), (7.65, 8.3)]


def feld(q, b=1.2, h=0.7):
    return V([(q[0] - b / 2, q[1] - h / 2), (q[0] + b / 2, q[1] - h / 2), (q[0] + b / 2, q[1] + h / 2), (q[0] - b / 2, q[1] + h / 2)], 5, 0.06, dicke=2)
Z2 = pol(K2, 3.6, -40)
clip('kontrolle-skizze', 6, 'Geometrie-Grundlagen sehen: Kontrollfragen zur Skizze',
     'Fünf Fragen: die Zahl an die richtige Seite setzen, der Winkel im Dreieck bei einer Drehung um 40°, das Ende einer '
     'Hilfslinie antippen, muss eine Skizze massstäblich sein, und die halbe Basis am Giebel.',
     ['Skizze', 'Hilfslinie', 'Drehwinkel', 'beschriften', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Leiter liegt dem rechten Winkel gegenüber. Ihre Länge gehört an die schräge Seite, die Hypotenuse.',
            n('Leiter = schräge Seite = Hypotenuse', 300, 'blau', 44, ein=1.0),
            graf(W1, [BODEN, WAND, S(L2_, TP, 1, dicke=6), RW(WF, 90, 180, 5, px=26)] + [feld(q) for q in (FL, FB, FW)], ein=0.05, raster=False),
            graf(W1, [S(L2_, TP, 3, dicke=9), T(FL[0], FL[1] - 0.15, '6.5 m', 3, 'middle', 30, False),
                      T(FB[0], FB[1] - 0.15, '2.5 m', 5, 'middle', 30, False)], ein=1.0, raster=False)),
         sz('Frage 2',
            'Der Drehwinkel liegt zwischen der Verlängerung des ersten Wegstücks und dem neuen Kurs. Der Winkel im Dreieck ist '
            'sein Nebenwinkel: hundertachtzig minus vierzig, gleich hundertvierzig Grad.',
            f(r'180^\circ - \fb{40^\circ} = \fc{140^\circ}', 300, 52, ein=1.0),
            graf(W1, [S((1, 6), K2, 1), S(K2, Z2, 1), S(K2, (9.4, 6), 5, True, 3), PKT((1, 6)), PKT(K2), PKT(Z2),
                      T(1, 6.5, 'Start', 5, 'middle', 28, False), T(5.5, 6.5, 'K', 5, 'middle', 28, False),
                      T(Z2[0] + 0.3, Z2[1] - 0.6, 'Ziel', 5, 'middle', 28, False)] + WL(K2, 320, 360, '40°', 2, 80, 1.75, kursiv=False), ein=0.05),
            graf(W1, WL(K2, 180, 320, '140°', 3, 50, 1.25, kursiv=False), ein=1.0, raster=False)),
         sz('Frage 3',
            'Die Hilfslinie läuft waagrecht von der tieferen Spitze zum höheren Mast. Sie endet dort auf zwei Metern Höhe und '
            'schneidet das Hilfsdreieck mit den Katheten sieben und drei Meter ab.',
            n('waagrecht bis zum höheren Mast', 300, 'blau', 44, ein=1.0),
            f(r'\text{Katheten: } 7\,\mathrm{m} \text{ und } 5 - 2 = 3\,\mathrm{m}', 420, 42, ein=1.0),
            graf(W1, [S((0.6, 1.5), (9.8, 1.5), 5, dicke=3), S((1.5, 1.5), (1.5, 3.5), 1, dicke=7), S((8.5, 1.5), (8.5, 6.5), 1, dicke=7),
                      S((1.5, 3.5), (8.5, 6.5), 5, True, 3), T(1.0, 2.4, '2 m', 5, 'end', 28, False), T(8.95, 4.2, '5 m', 5, 'start', 28, False),
                      T(5, 0.8, '7 m', 5, 'middle', 28, False), PKT((1.5, 3.5), 2, 0.13)], ein=0.05),
            graf(W1, [S((1.5, 3.5), (8.5, 3.5), 3, dicke=5), PKT((8.5, 3.5), 3, 0.16), RW((8.5, 3.5), 90, 180, 3, px=22)], ein=1.0, raster=False)),
         sz('Frage 4',
            'Eine Skizze ist ein Denkwerkzeug, kein Messbild. Gerechnet wird mit den Zahlen, die an den Strecken stehen. '
            'Stimmen müssen die Beziehungen und die Beschriftung.',
            n('Skizze: Denkwerkzeug, kein Messbild', 300, 'blau', 44, ein=1.0),
            n('gerechnet wird mit den Zahlen|an den Strecken', 420, 'blau', 44, ein=1.0)),
         sz('Frage 5',
            'Die Höhe halbiert die Basis. Die waagrechte Kathete ist die halbe Breite: zwölf Meter.',
            f(r'\tfrac{24\,\mathrm{m}}{2} = \fc{12\,\mathrm{m}}', 300, 52, ein=1.0),
            graf(W1, [V([(1, 3), (9, 3), (5, 4.67)], 1, 0.1), T(5, 2.2, '24 m', 5, 'middle', 28, False)], ein=0.05),
            graf(W1, [S((5, 3), (5, 4.67), 2, True, 4), RW((5, 3), 0, 90, 2, px=20), S((5, 3), (9, 3), 3, dicke=7),
                      T(7, 3.35, '12 m', 3, 'middle', 28, False), T(4.7, 3.6, '5 m', 2, 'end', 28, False)], ein=1.0, raster=False)),
         sz('Merke',
            'Zum Mitnehmen: Jede Zahl gehört an ihre Strecke, der Drehwinkel liegt aussen an der Verlängerung, und eine Hilfslinie '
            'macht aus einer schiefen Figur ein rechtwinkliges Dreieck.',
            titel('Zum Mitnehmen', 250, 76),
            n('Zahl an die richtige Strecke|Drehwinkel: aussen, an der Verlängerung|Hilfslinie → rechtwinkliges Dreieck', 400, 'blau', 42, ein=1.0)),
     ], [
         klick('Frage 1', 'Eine Leiter ist 6.5 m lang und steht 2.5 m von der Wand entfernt. An jeder Seite der Skizze ist ein Feld für die Beschriftung. '
               'Tipp die Seite oder ihr Feld an, zu der 6.5 m gehört.',
               [r3(ZL[0]), r3(ZL[1])], 'Getroffen: Die Leiter ist die schräge Seite.',
               [{'bei': [r3(ZB[0]), r3(ZB[1])], 'text': 'Das ist der Boden zwischen Leiterfuss und Wand: Dorthin gehören die 2.5 m.',
                 'sprich': 'Das ist der Boden zwischen Leiterfuss und Wand: Dorthin gehören die zwei Komma fünf Meter.'},
                {'bei': [r3(ZW[0]), r3(ZW[1])], 'text': 'Das ist die Wand: Dort steht die gesuchte Höhe.'}],
               'Nicht ganz. Grün siehst du, wohin die 6.5 m gehören.',
               sprich='Eine Leiter ist sechs Komma fünf Meter lang und steht zwei Komma fünf Meter von der Wand entfernt. '
               'An jeder Seite der Skizze ist ein Feld für die Beschriftung. Tipp die Seite oder ihr Feld an, zu der sechs Komma fünf Meter gehört.',
               falsch_sprich='Nicht ganz. Grün siehst du, wohin die sechs Komma fünf Meter gehören.', tol=0.75),
         wahl('Frage 2', 'Ein Schiff fährt geradeaus und dreht bei K um 40° nach rechts. Wie gross ist der Winkel bei K im Dreieck Start–K–Ziel?',
              ['40°', '50°', '140°'], 2,
              {2: 'Ja.', 0: '40° liegt zwischen der Verlängerung und dem neuen Kurs. Welcher Winkel liegt im Dreieck?',
               1: 'Das wäre die Ergänzung auf 90°. An der Geraden durch Start und K ergänzen sich die Winkel anders.'},
              sprich='Ein Schiff fährt geradeaus und dreht bei K um vierzig Grad nach rechts. Wie gross ist der Winkel bei K im Dreieck '
              'Start, K, Ziel?',
              rueck_sprich={0: 'Vierzig Grad liegt zwischen der Verlängerung und dem neuen Kurs. Welcher Winkel liegt im Dreieck?',
                            1: 'Das wäre die Ergänzung auf neunzig Grad. An der Geraden durch Start und K ergänzen sich die Winkel anders.'}),
         klick('Frage 3', 'Zwei Masten, 2 m und 5 m hoch, stehen 7 m auseinander. Die waagrechte Hilfslinie beginnt an der tieferen Spitze. '
               'Tipp den Punkt an, wo sie endet.', [8.5, 3.5], 'Getroffen: auf 2 m Höhe am höheren Mast.',
               [{'bei': [8.5, 1.5], 'text': 'Das ist der Fuss des Masts. Die Linie am Boden ist waagrecht, beginnt aber nicht an der Spitze.'},
                {'bei': [8.5, 6.5], 'text': 'Das ist die höhere Spitze: Dorthin läuft die gestrichelte Verbindung der Spitzen, und die ist nicht waagrecht.'}],
               FALSCH, sprich='Zwei Masten, zwei und fünf Meter hoch, stehen sieben Meter auseinander. Die waagrechte Hilfslinie beginnt '
               'an der tieferen Spitze. Tipp den Punkt an, wo sie endet.', tol=0.8),
         wahl('Frage 4', 'Muss eine Skizze massstäblich sein, damit die Rechnung stimmt?',
              ['Ja, sonst wird das Resultat falsch.', 'Nur bei rechtwinkligen Dreiecken.', 'Nein. Stimmen müssen die Beziehungen und die Beschriftung.'], 2,
              {2: 'Ja.', 0: 'Womit rechnest du: mit gemessenen Längen aus der Skizze oder mit den Zahlen aus dem Text?',
               1: 'Die Art des Dreiecks ändert nichts daran, woher die Zahlen für die Rechnung kommen.'}),
         wahl('Frage 5', 'Ein Dachgiebel ist 24 m breit und 5 m hoch. Die Höhe teilt ihn in zwei rechtwinklige Dreiecke. Wie lang ist deren waagrechte Kathete?',
              ['12 m', '24 m', '13 m'], 0,
              {0: 'Ja.', 1: 'Das ist die ganze Breite. Was macht die Höhe mit der Basis?', 2: 'Das ist die Dachschräge, die Hypotenuse. Gefragt ist die waagrechte Kathete.'},
              sprich='Ein Dachgiebel ist vierundzwanzig Meter breit und fünf Meter hoch. Die Höhe teilt ihn in zwei rechtwinklige Dreiecke. '
              'Wie lang ist deren waagrechte Kathete?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung: Plausibilität prüfen
# Leiter wie in Kapitel 3; Fehlrechnung √(5² + 3²) = 5.83. Boot: 5 km und 2 km, Luftlinie zwischen 3 km und 7 km; bei 90°:
# √29 = 5.39. Platz 48 m × 21 m: Diagonale √2745 = 52.39 m, Weg aussen herum 69 m, Fläche 1008 m². 1.05 rad = 60.16° (zahlen.py).
BS, BK = (1.5, 4), (6.5, 4)
# Szene Winkel: rechtwinkliges Dreieck mit dem rechten Winkel bei WB und 60° bei WA (3.4 · tan 60° = 5.889).
WA, WB = (2.2, 2.5), (5.6, 2.5)
WC = (5.6, 2.5 + 3.4 * math.tan(rad(60)))
BOOT = [[0.3, {'w': 60}], ['@höchstens', {'w': 60}], ['@höchstens+1.8', {'w': 0}], ['@mindestens', {'w': 0}], ['@mindestens+2.4', {'w': 180}]]
ZX, ZY = '6.5+2*cosd(w)', '4+2*sind(w)'
RE = [(0.7, 3), (9.34, 3), (9.34, 6.78), (0.7, 6.78)]
clip('plausibel', 7, 'Geometrie-Grundlagen sehen: Plausibilität prüfen',
     'Ein Resultat an der Skizze prüfen: Die Hypotenuse ist die längste Seite; eine Strecke im Dreieck liegt zwischen Unterschied '
     'und Summe der beiden anderen (5 km und 2 km: 3 bis 7 km); Grössenordnung und Überschlag; Winkel in Grad und Radiant.',
     ['Plausibilität', 'Abschätzen', 'Überschlag', 'Schranken', 'Hypotenuse', 'Skizze'], [
         sz('Stimmt das?',
            'Noch einmal die Leiter: fünf Meter lang, drei Meter von der Wand. Jemand rechnet die Wurzel aus fünf Quadrat plus drei '
            'Quadrat und erhält fünf Komma acht drei Meter. Die Skizze entlarvt das Resultat sofort: Die Leiter selbst ist nur fünf '
            'Meter lang. Höher als ihre eigene Länge kann sie nicht reichen.',
            kette(r'\fd{h = \sqrt{5^2 + 3^2}}', r'\fd{{} \approx 5.83\,\mathrm{m}}', 300, 46, '@Wurzel', '@erhält'),
            n('Leiter: nur 5 m lang', 430, 'blau', 44, ein='@selbst'),
            n('@5.83\\,\\mathrm{m} \\gt 5\\,\\mathrm{m}@: unmöglich', 540, 'rot', 44, ein='@Höher'),
            graf(W1, [BODEN, WAND, LEITER, RW(WF, 90, 180, 5, px=26), T(4.2, 4.9, '5 m', 2, 'end', 32, False),
                      T(4.75, 0.75, '3 m', 2, 'middle', 32, False), mit(T(7.5, 4.4, 'h', 5, 'start', 34), aus='@erhält'),
                      mit(T(7.5, 4.4, '5.83 m ?', 4, 'start', 30, False), ein='@erhält')], ein=0.3)),
         sz('Längste Seite',
            'Im rechtwinkligen Dreieck ist die Hypotenuse die längste Seite. Kommt eine Kathete länger heraus als die Hypotenuse, '
            'ist die Rechnung sicher falsch. Richtig ist die Wurzel aus fünf Quadrat minus drei Quadrat, also vier Meter.',
            n('Hypotenuse: längste Seite', 290, 'blau', 46, ein='@Hypotenuse'),
            n('Kathete länger? Sicher falsch.', 400, 'rot', 44, ein='@Kathete'),
            kette(r'h = \sqrt{5^2 - 3^2}', r' = \fc{4\,\mathrm{m}}', 540, 48, '@Richtig', '@also'),
            graf(W1, [BODEN, WAND, LEITER, RW(WF, 90, 180, 5, px=26), T(4.2, 4.9, '5 m', 2, 'end', 32, False),
                      T(4.75, 0.75, '3 m', 2, 'middle', 32, False), mit(T(7.5, 4.4, '4 m', 3, 'start', 32, False), ein='@also')], ein=0.3)),
         sz('Schranken',
            'Für jede Strecke in einem Dreieck gibt es zwei Schranken. Ein Boot fährt fünf Kilometer, dreht und fährt zwei Kilometer '
            'weiter. Die Luftlinie vom Start zum Ziel ist höchstens die Summe, sieben Kilometer: dann, wenn das Boot gar nicht dreht. '
            'Und sie ist mindestens der Unterschied, drei Kilometer: dann, wenn es umkehrt. Jedes richtige Resultat liegt dazwischen.',
            f(r'd \le 5\,\mathrm{km} + 2\,\mathrm{km} = 7\,\mathrm{km}', 290, 44, ein='@Summe'),
            f(r'd \ge 5\,\mathrm{km} - 2\,\mathrm{km} = 3\,\mathrm{km}', 400, 44, ein='@Unterschied'),
            f(r'\fc{3\,\mathrm{km} \le d \le 7\,\mathrm{km}}', 540, 52, ein='@richtige'),
            graf(W1, [S(BS, BK, 1), S(BK, (9.3, 4), 5, True, 2),
                      mit(S(BK, pol(BK, 2, 60), 1), parameter=BOOT, bis=[ZX, ZY]),
                      mit(S(BS, pol(BK, 2, 60), 3, True, 4), parameter=BOOT, bis=[ZX, ZY]),
                      PKT(BS), PKT(BK), mit(PKT(pol(BK, 2, 60), 3, 0.15), parameter=BOOT, m=[ZX, ZY]),
                      T(1.5, 3.3, 'Start', 5, 'middle', 28, False), T(4, 3.3, '5 km', 1, 'middle', 28, False),
                      mit(T(7.4, 4.6, '2 km', 1, 'middle', 28, False), parameter=BOOT, bei=['6.5+cosd(w)+0.7*sind(w)', '3.9+sind(w)-0.7*cosd(w)']),
                      mit(T(7.6, 5.6, 'Ziel', 3, 'start', 28, False), parameter=BOOT, bei=['6.5+2.5*cosd(w)', '4.35+2.5*sind(w)']),
                      mit(T(5, 6.6, 'Luftlinie d', 3, 'middle', 30, False), ein='@Luftlinie')], ein=0.3)),
         sz('Dazwischen',
            'Dreht das Boot um neunzig Grad, ist die Luftlinie die Wurzel aus fünf Quadrat plus zwei Quadrat, etwa fünf Komma drei '
            'neun Kilometer. Das liegt zwischen drei und sieben: plausibel. Ein Resultat wie acht Kilometer oder zwei Komma fünf '
            'Kilometer wäre unmöglich, ganz gleich, wie das Boot dreht.',
            kette(r'd = \sqrt{5^2 + 2^2} = \sqrt{29}', r' \approx \fc{5.39\,\mathrm{km}}', 290, 44, '@Wurzel', '@etwa'),
            f(r'3 \lt \fc{5.39} \lt 7 \quad \text{plausibel}', 410, 46, ein='@zwischen'),
            f(r'\fd{8\,\mathrm{km}}, \; \fd{2.5\,\mathrm{km}}\!: \text{ unmöglich}', 540, 46, ein='@Resultat'),
            graf(W1, [S(BS, BK, 1), S(BK, (6.5, 6), 1), S(BS, (6.5, 6), 3, True, 4), RW(BK, 90, 180, 5, px=22), PKT(BS), PKT(BK),
                      PKT((6.5, 6), 3, 0.15), T(1.5, 3.3, 'Start', 5, 'middle', 28, False), T(4, 3.3, '5 km', 1, 'middle', 28, False),
                      T(6.9, 4.9, '2 km', 1, 'start', 28, False), T(6.5, 6.4, 'Ziel', 3, 'middle', 28, False),
                      mit(T(3.6, 5.5, '5.39 km', 3, 'end', 30, False), ein='@etwa')], ein=0.3)),
         sz('Grössenordnung',
            'Auch die Grössenordnung lässt sich prüfen. Ein Platz ist achtundvierzig Meter lang und einundzwanzig Meter breit. '
            'Die Diagonale ist länger als die lange Seite, aber kürzer als der Weg aussen herum, neunundsechzig Meter. Gerechnet '
            'sind es rund zweiundfünfzig Komma vier Meter: Das passt. Zweitausendsiebenhundertfünfundvierzig dagegen wäre viel zu '
            'gross. Dort ging die Wurzel vergessen.',
            kette(r'48\,\mathrm{m} \lt d', r' \lt 48\,\mathrm{m} + 21\,\mathrm{m} = 69\,\mathrm{m}', 290, 42, '@länger', '@aussen'),
            f(r'd = \sqrt{48^2 + 21^2} \approx \fc{52.39\,\mathrm{m}}', 410, 44, ein='@sind-0.4'),
            f(r'\fd{2745}\!: \text{ Wurzel vergessen}', 540, 44, ein='@dagegen-1.6'),
            graf(W1, [V(RE, 1, 0.08), T(5, 2.35, '48 m', 1, 'middle', 28, False), T(9.15, 4.8, '21 m', 1, 'end', 26, False),
                      mit(S(RE[0], RE[2], 3, True, 4), ein='@Diagonale'),
                      mit(S(RE[0], RE[1], 2, dicke=7), ein='@aussen'), mit(S(RE[1], RE[2], 2, dicke=7), ein='@aussen'),
                      mit(T(4.6, 5.45, 'd', 3, 'end', 32), ein='@Diagonale')], ein=0.3)),
         sz('Überschlag',
            'Bei Flächen hilft ein Überschlag mit runden Zahlen. Achtundvierzig mal einundzwanzig ist ungefähr fünfzig mal zwanzig, '
            'also tausend Quadratmeter. Der genaue Wert, tausendacht, passt dazu. Zehntausend oder hundert wären ein Stellenfehler.',
            f(r'48 \cdot 21 \approx 50 \cdot 20 = 1000', 300, 48, ein='@ungefähr'),
            f(r'A = \fc{1008\,\mathrm{m}^2}', 420, 50, ein='@genaue'),
            n('10 000 oder 100: Stellenfehler', 550, 'rot', 44, ein='@dazu+0.4'),
            graf(W1, [V(RE, 1, 0.2), T(5, 2.35, '48 m', 1, 'middle', 28, False), T(9.15, 4.8, '21 m', 1, 'end', 26, False),
                      mit(T(5, 4.75, '≈ 1000 m²', 3, 'middle', 34, False), ein='@also')], ein=0.3)),
         sz('Winkel',
            'Dasselbe gilt für Winkel. Im rechtwinkligen Dreieck sind die beiden anderen Winkel immer spitz. Kommt dort '
            'hundertzwanzig Grad heraus, stimmt etwas nicht. Und eins Komma null fünf Radiant sind etwa sechzig Grad, denn ein Radiant '
            'sind rund siebenundfünfzig Grad. Zeigt der Rechner etwas ganz anderes, lohnt sich der Blick auf die Kopfzeile: DEG oder RAD?',
            n('neben dem rechten Winkel:|sicher unter @90^\\circ@', 280, 'blau', 44, ein='@spitz'),
            f(r'1.05\,\mathrm{rad} \approx 1.05 \cdot 57^\circ \approx \fc{60^\circ}', 460, 44, ein='@Radiant'),
            n('Kopfzeile: DEG oder RAD?', 590, 'blau', 44, ein='@Kopfzeile'),
            graf(W1, [V([WA, WB, WC], 1, 0.08), RW(WB, 90, 180, 5, px=24)]
                 + [mit(x, ein='@Radiant') for x in WL(WA, 0, 60, '1.05 rad', 2, 90, 2.5, kursiv=False)], ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Vergleich jedes Resultat mit der Skizze. Die Hypotenuse ist die längste Seite, eine Strecke im Dreieck '
            'liegt zwischen Unterschied und Summe der beiden anderen, und ein Überschlag zeigt die Grössenordnung.',
            titel('Zum Mitnehmen', 250, 76),
            n('Resultat mit der Skizze vergleichen|Hypotenuse: längste Seite|zwischen Unterschied und Summe|Überschlag: Grössenordnung',
              380, 'blau', 44, ein=1.0)),
         JETZT_DU])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrollfragen
clip('kontrolle-plausibel', 8, 'Geometrie-Grundlagen sehen: Kontrollfragen zur Plausibilität',
     'Fünf Fragen: eine Leiter, die höher reichen soll als ihre Länge; eine unmögliche Luftlinie; die plausible Hypotenuse; '
     'der Spezialfall 180°; die Grössenordnung einer Fläche.',
     ['Plausibilität', 'Schranken', 'Überschlag', 'Hypotenuse', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Leiter ist die Hypotenuse, die längste Seite. Die Höhe ist eine Kathete und muss kürzer sein als drei Meter.',
            n('Höhe = Kathete @\\lt@ Hypotenuse', 300, 'blau', 46, ein=1.0),
            f(r'\fd{3.4\,\mathrm{m}} \gt 3\,\mathrm{m}\!: \text{ unmöglich}', 420, 48, ein=1.0),
            graf(W1, [BODEN, WAND, S((4.6, 1.5), (7, 7), 1, dicke=6), RW(WF, 90, 180, 5, px=26), T(5.3, 4.5, '3 m', 2, 'end', 32, False)], ein=0.05, raster=False)),
         sz('Frage 2',
            'Die Luftlinie liegt zwischen acht minus drei, also fünf, und acht plus drei, also elf Kilometer. Vier Komma fünf ist zu kurz.',
            f(r'8 - 3 = 5 \;\le\; d \;\le\; 8 + 3 = 11', 300, 48, ein=1.0),
            f(r'\fd{4.5\,\mathrm{km}} \lt 5\,\mathrm{km}', 420, 48, ein=1.0)),
         sz('Frage 3',
            'Die Hypotenuse ist länger als achtundvierzig und kürzer als achtundsechzig Zentimeter. Nur zweiundfünfzig passt. '
            'Gerechnet: Die Wurzel aus zweitausendsiebenhundertvier ist zweiundfünfzig.',
            f(r'48 \lt c \lt 20 + 48 = 68', 300, 48, ein=1.0),
            f(r'c = \sqrt{20^2 + 48^2} = \sqrt{2704} = \fc{52\,\mathrm{cm}}', 420, 44, ein=1.0),
            graf(W1, [V([(1.5, 2), (8.7, 2), (8.7, 5)], 1, 0.1), RW((8.7, 2), 90, 180, 5, px=22), T(5.1, 1.3, '48 cm', 1, 'middle', 28, False),
                      T(9.0, 3.4, '20 cm', 1, 'start', 26, False)], ein=0.05, raster=False),
            graf(W1, [S((1.5, 2), (8.7, 5), 3, dicke=7), T(4.8, 4.1, '52 cm', 3, 'end', 30, False)], ein=1.0, raster=False)),
         sz('Frage 4',
            'Bei hundertachtzig Grad kehrt das Boot um und fährt vier Kilometer zurück. Es bleibt der Unterschied: neun minus vier, '
            'gleich fünf Kilometer.',
            f(r'9\,\mathrm{km} - 4\,\mathrm{km} = \fc{5\,\mathrm{km}}', 300, 50, ein=1.0),
            graf(W1, [S((0.5, 5), (9.5, 5), 1), PKT((0.5, 5)), PKT((9.5, 5)), T(0.6, 5.5, 'Start', 5, 'start', 28, False),
                      T(5, 5.5, '9 km', 1, 'middle', 28, False), S((9.5, 4.4), (5.5, 4.4), 2, dicke=5), PKT((5.5, 4.4), 3, 0.15),
                      T(7.5, 3.6, '4 km zurück', 2, 'middle', 28, False), S((0.5, 3.4), (5.5, 3.4), 3, True, 4),
                      T(3, 2.6, '5 km', 3, 'middle', 30, False)], ein=1.0)),
         sz('Frage 5',
            'Überschlag: dreissig mal zwanzig ist sechshundert. Fünfhundertneunundachtzig liegt nahe daran, die anderen Werte '
            'liegen um den Faktor zehn daneben.',
            f(r'31 \cdot 19 \approx 30 \cdot 20 = 600', 300, 48, ein=1.0),
            f(r'A = \fc{589\,\mathrm{m}^2}', 420, 50, ein=1.0),
            graf(W1, [V([(1.5, 2.5), (8.94, 2.5), (8.94, 7.06), (1.5, 7.06)], 1, 0.12), T(5.2, 1.8, '31 m', 1, 'middle', 28, False),
                      T(9.2, 4.7, '19 m', 1, 'start', 26, False)], ein=0.05, raster=False)),
         sz('Merke',
            'Zum Mitnehmen: Ein Resultat ist erst fertig, wenn es zur Skizze passt. Frag nach der längsten Seite, nach Unterschied '
            'und Summe und nach der Grössenordnung.',
            titel('Zum Mitnehmen', 250, 76),
            n('Passt das Resultat zur Skizze?|längste Seite, Unterschied und Summe,|Grössenordnung', 400, 'blau', 44, ein=1.0)),
     ], [
         wahl('Frage 1', 'Eine Leiter ist 3 m lang. Eine Rechnung ergibt, dass sie an der Wand 3.4 m hoch reicht. Kann das stimmen?',
              ['Ja, wenn sie steil genug steht.', 'Das hängt vom Abstand zur Wand ab.', 'Nein, höher als ihre Länge reicht sie nie.'], 2,
              {2: 'Ja.', 0: 'Welche Seite des Dreiecks ist die Leiter, und was gilt für diese Seite?',
               1: 'Der Abstand ändert die Höhe. Aber gibt es eine Grenze, die für jeden Abstand gilt?'},
              sprich='Eine Leiter ist drei Meter lang. Eine Rechnung ergibt, dass sie an der Wand drei Komma vier Meter hoch reicht. Kann das stimmen?'),
         wahl('Frage 2', 'Zwei Wegstücke messen 8 km und 3 km, der Drehwinkel ist unbekannt. Welche Luftlinie ist unmöglich?',
              ['4.5 km', '6 km', '10.5 km'], 0,
              {0: 'Ja.', 1: 'Rechne Unterschied und Summe der Wegstücke aus. Wo liegt 6?', 2: 'Rechne Unterschied und Summe der Wegstücke aus. Wo liegt 10.5?'},
              sprich='Zwei Wegstücke messen acht Kilometer und drei Kilometer, der Drehwinkel ist unbekannt. Welche Luftlinie ist unmöglich?',
              rueck_sprich={1: 'Rechne Unterschied und Summe der Wegstücke aus. Wo liegt sechs?',
                            2: 'Rechne Unterschied und Summe der Wegstücke aus. Wo liegt zehn Komma fünf?'}),
         wahl('Frage 3', 'Ein rechtwinkliges Dreieck hat die Katheten 20 cm und 48 cm. Welche Länge der Hypotenuse ist plausibel?',
              ['68 cm', '44 cm', '52 cm'], 2,
              {2: 'Ja.', 0: 'Das ist die Summe der Katheten: der Umweg über die Ecke. Ist der direkte Weg gleich lang?',
               1: 'Kann die Hypotenuse kürzer sein als eine Kathete?'},
              sprich='Ein rechtwinkliges Dreieck hat die Katheten zwanzig Zentimeter und achtundvierzig Zentimeter. Welche Länge der Hypotenuse ist plausibel?'),
         wahl('Frage 4', 'Ein Boot fährt 9 km, dreht um 180° und fährt 4 km. Wie lang ist die Luftlinie vom Start zum Ziel?',
              ['13 km', '5 km', '0 km'], 1,
              {1: 'Ja.', 0: 'Das ist der gefahrene Weg. In welche Richtung fährt das Boot nach einer Drehung um 180°?',
               2: 'Am Start wäre es erst nach 9 km Rückweg.'},
              sprich='Ein Boot fährt neun Kilometer, dreht um hundertachtzig Grad und fährt vier Kilometer. Wie lang ist die Luftlinie vom Start zum Ziel?',
              rueck_sprich={0: 'Das ist der gefahrene Weg. In welche Richtung fährt das Boot nach einer Drehung um hundertachtzig Grad?',
                            2: 'Am Start wäre es erst nach neun Kilometern Rückweg.'}),
         wahl('Frage 5', 'Ein Rechteck ist 31 m lang und 19 m breit. Welche Fläche ist plausibel?',
              ['58.9 m²', '589 m²', '5890 m²'], 1,
              {1: 'Ja.', 0: 'Überschlag mit runden Zahlen: Wie viel ist 30 mal 20?', 2: 'Überschlag mit runden Zahlen: Wie viel ist 30 mal 20?'},
              sprich='Ein Rechteck ist einunddreissig Meter lang und neunzehn Meter breit. Welche Fläche ist plausibel?',
              rueck_sprich={0: 'Überschlag mit runden Zahlen: Wie viel ist dreissig mal zwanzig?', 2: 'Überschlag mit runden Zahlen: Wie viel ist dreissig mal zwanzig?'}),
     ], art='Kontrollclip')

if FEHLT:
    print('ohne gemessene Wortzeit (geschätzt):', len(FEHLT))
    for c_, s_, w_ in FEHLT:
        print('   ', c_.replace(PRAEFIX, ''), '|', s_, '|', w_)
if os.environ.get('ANKER'):
    for a_ in ANKER:
        print('  %-22s %-26s @%-18s #%d → %-18s %5.1f s' % a_)
