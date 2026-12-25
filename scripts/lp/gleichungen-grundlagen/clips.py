"""Erzeugt die zehn Drehbücher des Leitprogramms Gleichungen: Grundlagen (GF 2.1, 24.12.2026).

  python3 scripts/lp/gleichungen-grundlagen/clips.py

Clips `g2-1-lp-*`, Reihe «Gleichungen von Grund auf», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text.
Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Aufbau: Formeln links (x 150), die Umformung rechts neben der Zeile wie im Heft («| −3», x 700), ein Bild rechts
(x 1010, y 175, 760 × 760; Fenster 10 × 10 ohne Achsen). Helfer (Anker, sz, wahl, clip) wie im Leitprogramm
Lineare Gleichungen, Figuren (RE, TX, ST, bild, weg) wie im Leitprogramm Algebraische Terme.
Bilder mit Bewegung: Waage (kippt als starre Wippe um ihren Drehpunkt), Wertebalken (Probe), Balkenmodell
(Sachaufgabe), Zahlenstrahl (Läufer, Lösungsmenge einer Ungleichung mit Klammer an der Grenze), Lastbalken.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Gleichung, linke Seite, Kisten (x)        \\fa{…}
  2 orange = die Umformung («| −3»), rechte Seite,      \\fb{…}
             Grenze einer Ungleichung
  3 grün   = Lösungen, Lösungsmenge                    \\fc{…}
  4 rot    = Fehler, Scheinlösung, ausgeschlossene Zahl \\fd{…}
  5 Tinte  = neutral (Gewichte, Gestell, Zahlenstrahl)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — in den Formel-Szenen
erscheint alles ab 1.0 s (nach der Antwort); das Bild der Zahlenstrahl-Frage zeigt nur, was die Frage «im Bild» gibt.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g2-1-lp-'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []


def _norm(w):
    return re.sub(r'[^a-zäöüéè0-9]', '', w.lower().replace('ß', 'ss'))


_EINER = {'null': 0, 'ein': 1, 'eins': 1, 'eine': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5, 'sechs': 6, 'sieben': 7,
          'acht': 8, 'neun': 9, 'zehn': 10, 'elf': 11, 'zwölf': 12, 'sechzehn': 16, 'siebzehn': 17}
_ZEHNER = {'zwanzig': 20, 'dreissig': 30, 'vierzig': 40, 'fünfzig': 50, 'sechzig': 60, 'siebzig': 70, 'achtzig': 80,
           'neunzig': 90}


def _zahl(w):
    """Deutsches Zahlwort bis 999 → Ziffern (Whisper schreibt Zahlen als Ziffern), sonst None."""
    if w in _EINER:
        return _EINER[w]
    if w in _ZEHNER:
        return _ZEHNER[w]
    if w.startswith('hundert'):
        r = w[7:]
        return 100 if not r else (100 + _zahl(r) if _zahl(r) is not None else None)
    for e, v in _EINER.items():
        if w.startswith(e + 'hundert'):
            r = w[len(e) + 7:]
            return v * 100 if not r else (v * 100 + _zahl(r) if _zahl(r) is not None else None)
    if w.endswith('zehn') and w[:-4] in ('drei', 'vier', 'fünf', 'acht', 'neun'):
        return 10 + _EINER[w[:-4]]
    if 'und' in w:
        a, b = w.split('und', 1)
        if a in _EINER and b in _ZEHNER:
            return _ZEHNER[b] + _EINER[a]
    return None


def _token_s(w):
    n = _norm(w)
    z = _zahl(n)
    return [str(z)] if z is not None else [n]


def _token_w(w):
    n = _norm(w)
    return [t for t in re.split(r'(?<=\d)(?=[a-z])|(?<=[a-z])(?=\d)', n) if t]


def _anker(szene, spr, a):
    """'@wort#n+dt' → Sekunden ab Szenenbeginn. Gesucht wird das n-te Wort des Sprechertexts, das so beginnt;
    seine Zeit kommt aus den Wortzeiten über eine Zuordnung Sprechertext ↔ Whisper (difflib). Hat Whisper das
    Wort anders geschrieben («beizahdig», «2» für «zwei»), wird zwischen den Nachbarn interpoliert."""
    m = re.match(r'@([^#+\-<>]+)(?:#(\d+))?(>)?([+\-]\d+(?:\.\d+)?)?$', a)
    if not m:
        raise ValueError('Anker unlesbar: ' + a)
    wort, nr, ende, dt = _norm(m.group(1)), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    S = [_norm(w) for w in spr.split()]
    treffer = [i for i, w in enumerate(S) if w.startswith(wort)]
    if len(treffer) < nr:
        raise ValueError('%s / %s: Anker «%s» #%d nicht im Sprechertext' % (CLIP, szene, wort, nr))
    i = treffer[nr - 1]
    eintrag = WZ.get(CLIP, {}).get(szene)
    if eintrag and eintrag.get('sprecher') == spr and eintrag['woerter']:
        W0 = eintrag['woerter']
        # Token-Ebene: Zahlwörter als Ziffern, «2x» getrennt; je Token der Index des Worts
        St, Si, Wt, W = [], [], [], []
        for k, w in enumerate(spr.split()):
            for t in _token_s(w):
                St.append(t)
                Si.append(k)
        for w in W0:
            for t in _token_w(w[0]):
                Wt.append(t)
                W.append(w)
        zu = {}
        for blk in difflib.SequenceMatcher(None, St, Wt, autojunk=False).get_matching_blocks():
            for k in range(blk.size):
                zu.setdefault(Si[blk.a + k], blk.b + k)
        if i in zu:
            t0, t1 = W[zu[i]][1], W[zu[i]][2]
            return round((t1 if ende else t0) + dt, 2)
        vor = max([k for k in zu if k < i], default=None)
        nach = min([k for k in zu if k > i], default=None)
        if vor is not None and nach is not None:
            ta, tb = W[zu[vor]][2], W[zu[nach]][1]
            t = ta + (tb - ta) * (i - vor) / (nach - vor)
        elif vor is not None:
            t = W[zu[vor]][2] + 0.35 * (i - vor)
        elif nach is not None:
            t = max(0.3, W[zu[nach]][1] - 0.35 * (nach - i))
        else:
            t = None
        if t is not None:
            UNAUFGELOEST.append('%s / %s: «%s» #%d interpoliert (%.2f s)' % (CLIP, szene, wort, nr, t))
            return round(t + (0.35 if ende else 0) + dt, 2)
    # Schätzung aus der Lage im Text (vor der Vertonung)
    pos = sum(len(w) + 1 for w in spr.split()[:i])
    return round(0.4 + pos / 14.0 + (0.4 if ende else 0) + dt, 2)


def _aufloesen(o, szene, spr):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in ('ein', 'aus') and isinstance(v, str):
                o[k] = _anker(szene, spr, v)
            elif k in ('bewegung', 'bahn', 'farbwechsel') and isinstance(v, list):
                for st in v:
                    if isinstance(st, list) and st and isinstance(st[0], str):
                        st[0] = _anker(szene, spr, st[0])
                _aufloesen(v, szene, spr)
            else:
                _aufloesen(v, szene, spr)
    elif isinstance(o, list):
        for v in o:
            _aufloesen(v, szene, spr)


def graf(W, geraden=(), punkte=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             geraden=list(geraden), punkte=list(punkte), pfeile=True, tippbar=True, **W)
    g.update(kw)
    return g


def ger(m, q, farbe=1, gestrichelt=False, dicke=None, **kw):
    d = dict(m=m, q=q, farbe=farbe)
    if gestrichelt:
        d['gestrichelt'] = True
        d['dicke'] = dicke or 3
    elif dicke:
        d['dicke'] = dicke
    d.update(kw)
    return d


def bew(stuetzen, farbe=1, **kw):
    d = {'bewegung': [list(s) for s in stuetzen], 'farbe': farbe}
    d.update(kw)
    return d


def pt(x, y, farbe=3, text=None, bei=None, anker='start', **kw):
    d = dict(x=x, y=y, farbe=farbe, anker=anker)
    if text:
        d['beschriftung'] = text
        if bei:
            d['beschriftung_bei'] = bei
    d.update(kw)
    return d


def senkrecht(x, y0, y1, ein, farbe=3):
    """Gestrichelte Senkrechte bei der Lösung — dort bleibt der Schnittpunkt bei jeder Umformung."""
    return dict(von=[x, y0], bis=[x, y1], farbe=farbe, gestrichelt=True, ein=ein)


def f(t, y, g=52, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def op(t, y, ein, g=46, falsch=False, x=None):
    """Die Umformung rechts neben der Zeile, orange (wie im Heft); rot, wenn sie keine Äquivalenzumformung ist."""
    return f((r'\fd{\mid ' if falsch else r'\fb{\mid ') + t + '}', y, g, ein, x or OX)


def n(t, y, farbe='blau', g=44, ein=2.4, x=LX):
    return dict(typ='notiz', text=t, x=x, y=y, groesse=g, farbe=farbe, ein=ein)


def titel(t, y=280, g=80):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    if name.startswith('Frage'):
        # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s; alle Formeln und Notizen links erscheinen erst nach der
        # Antwort (ab 1.0 s) und in der Reihenfolge des Drehbuchs, je mindestens 0.6 s nach der vorigen Zeile — sonst
        # stünde eine Ergebniszeile vor der Ausgangsgleichung (Prüfung 11.10.2026, H5/M4). Gegebene Bilder bleiben.
        vorher = None
        for e in s['elemente']:
            if e['typ'] in ('formel', 'notiz') and e.get('x') == LX:
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
            elif e['typ'] in ('formel',) and e.get('ein', 1.0) < 1.0:
                e['ein'] = 1.0
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, platz=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild)."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt)
    if platz is not None:            # Lage der richtigen Antwort von Hand: gleichmässig über die Plätze verteilt
        k = (richtig - platz) % len(opt)
    dreh = lambda i: (i - k) % len(opt)
    opt = [opt[(i + k) % len(opt)] for i in range(len(opt))]
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': opt,
         'richtig': dreh(richtig), 'rueck': {str(dreh(i)): v for i, v in rueck.items()}}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(dreh(i)): v for i, v in rueck_sprich.items()}
    return d


def klick(szene, text, ziel, richtig_text, fallen, falsch_text, sprich=None, falsch_sprich=None,
          tol=0.45, bei=0.3, eingabe=('x', 'y')):
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    if eingabe:
        d['eingabe'] = list(eingabe)   # Antwort ohne Zeigegerät: zwei Zahlfelder (build-clips.py)
    return d


def jetzt_du(sim):
    if sim == 'umformer':
        return sz('Jetzt du', 'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.',
                  titel('Jetzt du', 280, 86),
                  n('Löse die Aufgaben|im Umformer unter dem Clip.', 430, 'blau', 50, ein=0.6))
    return sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


FOLGE = {'gleichung': 1, 'kontrolle-gleichung': 2, 'aequivalenz': 3, 'kontrolle-aequivalenz': 4, 'typen': 5,
         'kontrolle-typen': 6, 'formulieren': 7, 'kontrolle-formulieren': 8, 'ungleichung': 9, 'kontrolle-ungleichung': 10}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        alte = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alte}
        nach_name = {q['name']: q.get('dauer') for q in alte}
        for k, q in enumerate(szenen):
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
            elif nach_name.get(q['name']):
                # Sprechertext geändert: Die alte Dauer bleibt als Platzhalter stehen, damit die Spur noch zum Drehbuch
                # passt und «build-clip-ton.py --szenen» nur diese Szene neu sprechen kann (es misst die Dauer neu).
                q['dauer'] = nach_name[q['name']]
                print('  NEU VERTONEN: %s%s, Szene %d «%s»' % (PREFIX, name, k + 1, q['name']))
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Gleichungen · Grundlagen',
         'fach': 'Grundlagenfach', 'lerngebiet': '2 · Gleichungen, Ungleichungen und Gleichungssysteme',
         'lektion': ['g2-1'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Gleichungen von Grund auf', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms gleichungen-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

# ---------------------------------------------------------------- Bilder im Fenster 10 × 10
W10 = dict(xbereich=[0, 10], ybereich=[0, 10], achsen=False, raster=False)


def r3(v):
    return round(v, 3)


def pk(x0, y0, x1, y1):
    """Ecken eines achsenparallelen Rechtecks."""
    return [[r3(x0), r3(y0)], [r3(x1), r3(y0)], [r3(x1), r3(y1)], [r3(x0), r3(y1)]]


def RE(x0, y0, x1, y1, farbe=1, fu=0.2, **kw):
    return dict(art='vieleck', punkte=pk(x0, y0, x1, y1), farbe=farbe, fuellung=fu, **kw)


def TX(x, y, text, farbe=5, g=32, kursiv=False, anker='middle', **kw):
    return dict(art='text', bei=[r3(x), r3(y)], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def ST(a, b, farbe=5, dicke=3, **kw):
    return dict(art='strecke', von=[r3(a[0]), r3(a[1])], bis=[r3(b[0]), r3(b[1])], farbe=farbe, dicke=dicke, **kw)


def KR(x, y, r=0.17, farbe=3, fu=0.9, **kw):
    return dict(art='kreis', m=[r3(x), r3(y)], r=r, farbe=farbe, fuellung=fu, **kw)


def bild(*figuren, ein=0.2, **kw):
    flach = []
    for fg in figuren:
        flach.extend(fg if isinstance(fg, list) else [fg])
    return graf(W10, figuren=flach, ein=ein, **kw)


# ---- Waage: starre Wippe um den Drehpunkt P. dreh = [(Anker, Grad), …]: ab dem Anker kippt sie in 0.8 s auf den
# Winkel (positiv = gegen den Uhrzeigersinn = linke Schale sinkt). Alle Teile tragen dieselbe Bewegung.
P = [5.0, 3.4]
CX = {'l': 1.95, 'r': 8.05}
SCH = 4.0            # Höhe der Schalen


def _dreh(fg, dreh, start=0):
    fg['drehung'] = start
    fg['um'] = P
    if dreh:
        b = []
        for a, grad in dreh:
            b.append([a, {}])
            b.append([a + '+0.8', {'drehung': grad}])
        fg['bewegung'] = b
    return fg


def gestell(dreh=None, start=0):
    fig = [dict(art='vieleck', punkte=[[5.0, 3.4], [4.25, 1.3], [5.75, 1.3]], farbe=5, fuellung=0.12),
           ST((3.5, 1.3), (6.5, 1.3), 5, 4)]
    bew_ = [ST((1.2, 3.4), (8.8, 3.4), 5, 5)]
    for s in 'lr':
        bew_.append(ST((CX[s], 3.4), (CX[s], SCH), 5, 4))
        bew_.append(ST((CX[s] - 1.7, SCH), (CX[s] + 1.7, SCH), 5, 6))
    return fig + [_dreh(b, dreh, start) for b in bew_] + [KR(5.0, 3.4, 0.14, 5, 1.0)]


def kisten(seite, anzahl, dreh=None, start=0, ab=0, breit=True, **kw):
    """Kisten x auf einer Schale, in Zweierreihen; «ab» zählt weiter, wenn eine zweite Gruppe (mit eigenem aus)
    daneben steht. breit: rechts daneben bleibt Platz für ein Gewicht."""
    x0 = CX[seite] - (1.55 if breit else 0.85)
    fig = []
    for k in range(ab, ab + anzahl):
        sp, rh = k % 2, k // 2
        bx, by = x0 + sp * 0.86, SCH + 0.06 + rh * 0.86
        fig.append(_dreh(RE(bx, by, bx + 0.8, by + 0.8, 1, 0.22, **kw), dreh, start))
        fig.append(_dreh(TX(bx + 0.4, by + 0.27, 'x', 1, 30, True, **kw), dreh, start))
    return fig


def gewicht(seite, text, dreh=None, start=0, mitte=False, **kw):
    """Gewichtsstück mit Zahl; mitte: allein auf der Schale."""
    gx = CX[seite] - 0.7 if mitte else CX[seite] + 0.25
    return [_dreh(dict(art='vieleck', punkte=[[r3(gx), SCH + 0.06], [r3(gx + 1.4), SCH + 0.06], [r3(gx + 1.2), SCH + 1.06], [r3(gx + 0.2), SCH + 1.06]],
                       farbe=5, fuellung=0.14, **kw), dreh, start),
            _dreh(TX(gx + 0.7, SCH + 0.36, text, 5, 32, **kw), dreh, start)]


# ---- Zahlenstrahl von v0 bis v1 über die Fensterbreite
def strahl(v0, v1, zahlen, y=5.0, striche=None):
    X = lambda v: r3(0.8 + (v - v0) / (v1 - v0) * 8.4)
    fig = [ST((0.3, y), (9.7, y), 5, 3)]
    for v in (striche or zahlen):
        fig.append(ST((X(v), y - 0.13), (X(v), y + 0.13), 5, 3))
    for v in zahlen:
        fig.append(TX(X(v), y - 0.95, ('%g' % v).replace('-', '−'), 5, 30))
    return fig, X


def menge(X, zeichen, g, y=5.0, **kw):
    """Lösungsmenge einer Ungleichung: grüner Strahl ab der Grenze, an der Grenze die Klammer der
    Intervallschreibweise (STYLEGUIDE §2.7) — zur Menge hin offen, wenn die Grenze dazugehört."""
    rechts = zeichen in ('≥', '>')
    dabei = zeichen in ('≤', '≥')
    xg, ende = X(g), (9.7 if rechts else 0.3)
    h = (1 if rechts else -1) * (1 if dabei else -1) * 0.28
    return [ST((xg, y), (ende, y), 3, 9, **kw),
            ST((xg, y - 0.42), (xg, y + 0.42), 2, 6, **kw),
            ST((xg, y + 0.42), (xg + h, y + 0.42), 2, 6, **kw),
            ST((xg, y - 0.42), (xg + h, y - 0.42), 2, 6, **kw)]


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# 4x + 3 = 15 ist der Einstieg der Themenseite (Werkstatt-Waage). Die Probe läuft an 7x − 6 = 3x + 10: Das Beispiel der
# Themenseite, 5x − 7 = 2x + 8, ist das Musterbeispiel im Festhalten des Leitprogramms 2.2a (Prüfung M9).
CLIP = 'gleichung'
U1 = 0.34      # Wertebalken: 22 → 7.48 Einheiten
ZP = ['@Mit', '@Mit+1.2']
SN, XN = strahl(0, 7, range(0, 8), 5.2)
clip('gleichung', 'Gleichungen von Grund auf: Gleichung, Lösung und Probe',
     'Was eine Gleichung ist und wann eine Zahl sie löst: 4x + 3 = 15 an der Waage, die Probe mit beiden Seiten an '
     '7x − 6 = 3x + 10, die Grundmenge an 2x = 7 und zwei Lösungen bei x² = 9.',
     ['Gleichung', 'Lösung', 'Lösungsmenge', 'Probe', 'Grundmenge', 'Waage'], [
         sz('Was ist eine Gleichung?',
            'Vier gleiche Kisten und ein Gewicht von drei Kilogramm halten fünfzehn Kilogramm die Waage. Wie schwer ist eine Kiste? '
            'Das unbekannte Gewicht heisst x. Links liegt dann vier x plus drei, rechts fünfzehn. '
            'Zwei Terme mit einem Gleichheitszeichen dazwischen: Das ist eine Gleichung.',
            titel('Was ist eine Gleichung?', 280, 72),
            f(r'\fa{4x + 3} = \fb{15}', 430, 64, ein='@Links'),
            n('zwei Terme, dazwischen ein @=@', 560, 'blau', 44, ein='@Terme'),
            bild(gestell(), kisten('l', 4), gewicht('l', '3'), gewicht('r', '15', mitte=True))),
         sz('Einsetzen',
            'Solange x offen ist, ist eine Gleichung weder wahr noch falsch. Setz für x die Zwei ein: vier mal zwei plus drei gibt elf. '
            'Elf ist nicht fünfzehn. Die linke Schale ist zu leicht. Setz die Vier ein: Jetzt sind es neunzehn. Die linke Schale ist zu schwer.',
            f(r'\fa{4x + 3} = \fb{15}', 260, 60, ein=0.3),
            f(r'x = 2: \quad 4 \cdot 2 + 3 = 11 \;\fd{\neq 15}', 400, 50, ein='@Setz'),
            f(r'x = 4: \quad 4 \cdot 4 + 3 = 19 \;\fd{\neq 15}', 520, 50, ein='@Setz#2'),
            bild(gestell([('@leicht', -7), ('@schwer', 7)]), kisten('l', 4, [('@leicht', -7), ('@schwer', 7)]),
                 gewicht('l', '3', [('@leicht', -7), ('@schwer', 7)]), gewicht('r', '15', [('@leicht', -7), ('@schwer', 7)], mitte=True))),
         sz('Lösung',
            'Mit der Drei steht links vier mal drei plus drei, also fünfzehn. Beide Seiten haben denselben Wert: Die Waage steht waagrecht. '
            'Die Drei ist eine Lösung der Gleichung. Alle Lösungen zusammen bilden die Lösungsmenge L.',
            f(r'\fa{4x + 3} = \fb{15}', 260, 60, ein=0.3),
            f(r'x = 3: \quad 4 \cdot 3 + 3 = 15 \;\fc{\checkmark}', 400, 50, ein='@steht'),
            f(r'\fc{\mathbb{L} = \{3\}}', 540, 58, ein='@Lösungsmenge'),
            bild(gestell([('@Beide', 0)], 7), kisten('l', 4, [('@Beide', 0)], 7),
                 gewicht('l', '3', [('@Beide', 0)], 7), gewicht('r', '15', [('@Beide', 0)], 7, mitte=True))),
         sz('Probe',
            'Ob eine Zahl eine Lösung ist, entscheidet die Probe: einsetzen, beide Seiten getrennt ausrechnen, vergleichen. '
            'Ist die Zwei eine Lösung von sieben x minus sechs gleich drei x plus zehn? Links sieben mal zwei minus sechs, das gibt acht. '
            'Rechts drei mal zwei plus zehn, das gibt sechzehn. Verschieden: keine Lösung. '
            'Mit der Vier steht links zweiundzwanzig und rechts zweiundzwanzig. Gleich: Die Vier ist eine Lösung.',
            f(r'\fa{7x - 6} = \fb{3x + 10}', 250, 58, ein='@Ist#2'),
            f(r'x = 2: \quad \fa{8} \;\fd{\neq}\; \fb{16}', 380, 52, ein='@Verschieden'),
            f(r'x = 4: \quad \fa{22} = \fb{22} \;\fc{\checkmark}', 500, 52, ein='@Gleich#2'),
            bild(TX(1.0, 7.0, 'links', 1, 30, anker='start', ein='@Links'), TX(1.0, 4.4, 'rechts', 2, 30, anker='start', ein='@Rechts'),
                 RE(1.0, 5.7, 1.0 + 8 * U1, 6.6, 1, 0.3, ein='@Links', bewegung=[[ZP[0], {}], [ZP[1], {'punkte': pk(1.0, 5.7, 1.0 + 22 * U1, 6.6)}]]),
                 RE(1.0, 3.1, 1.0 + 16 * U1, 4.0, 2, 0.3, ein='@Rechts', bewegung=[[ZP[0], {}], [ZP[1], {'punkte': pk(1.0, 3.1, 1.0 + 22 * U1, 4.0)}]]),
                 TX(1.0 + 8 * U1 + 0.35, 5.95, '8', 1, 34, anker='start', ein='@Links+2.0', aus=ZP[0]),
                 TX(1.0 + 16 * U1 + 0.35, 3.35, '16', 2, 34, anker='start', ein='@Rechts+2.0', aus=ZP[0]),
                 TX(1.0 + 22 * U1 + 0.35, 5.95, '22', 1, 34, anker='start', ein=ZP[1]),
                 TX(1.0 + 22 * U1 + 0.35, 3.35, '22', 2, 34, anker='start', ein=ZP[1]),
                 ein=0.2)),
         sz('Grundmenge',
            'Welche Zahlen überhaupt in Frage kommen, sagt die Grundmenge G. Zwei x gleich sieben hat in den reellen Zahlen die Lösung drei Komma fünf. '
            'In den natürlichen Zahlen liegt diese Zahl nicht: Dort ist die Lösungsmenge leer.',
            f(r'2x = 7', 260, 60, ein='@Zwei'),
            f(r'\mathbb{G} = \mathbb{R}: \quad \fc{\mathbb{L} = \{3.5\}}', 400, 52, ein='@reellen'),
            f(r'\mathbb{G} = \mathbb{N}: \quad \fc{\mathbb{L} = \{\,\}}', 520, 52, ein='@Dort'),
            bild(SN, KR(XN(0), 5.2, 0.2, 3, 0.9, ein='@reellen-0.4', bewegung=[['@reellen', {}], ['@Lösung', {'m': [XN(3.5), 5.2]}]]),
                 TX(XN(3.5), 6.0, '3.5', 3, 34, ein='@Lösung+0.2'),
                 TX(5.0, 2.8, 'zwischen 3 und 4: keine natürliche Zahl', 5, 28, ein='@natürlichen'))),
         sz('Mehr als eine Lösung',
            'Eine Gleichung kann mehrere Lösungen haben. x Quadrat gleich neun: Drei mal drei ist neun. '
            'Aber auch minus drei mal minus drei ist neun. Die Lösungsmenge enthält beide Zahlen.',
            f(r'x^2 = 9', 260, 60, ein='@Quadrat'),
            f(r'3 \cdot 3 = 9 \;\fc{\checkmark}', 380, 52, ein='@mal'),
            f(r'(-3) \cdot (-3) = 9 \;\fc{\checkmark}', 480, 52, ein='@Aber'),
            f(r'\fc{\mathbb{L} = \{-3;\ 3\}}', 600, 58, ein='@enthält')),
         jetzt_du('animation'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-gleichung'
clip('kontrolle-gleichung', 'Gleichungen von Grund auf: Kontrollfragen zu Gleichung und Probe',
     'Fünf Fragen: eine Lösung durch Einsetzen finden, die Probe mit einer negativen Zahl, zwei Lösungen bei x² = 16 '
     'und die Lösungsmenge in der Grundmenge ℕ.',
     ['Gleichung', 'Probe', 'Lösungsmenge', 'Grundmenge', 'Kontrollfragen'], [
         sz('Frage 1',
            'Setz die Vier ein: drei mal vier plus zwei gibt vierzehn. Beide Seiten sind gleich.',
            f(r'3x + 2 = 14', 280, 56, ein=1.0),
            f(r'3 \cdot 4 + 2 = 14 \;\fc{\checkmark}', 400, 54, ein='@mal')),
         sz('Frage 2',
            'Mit der Fünf steht links zwei mal fünf plus eins, also elf. Rechts fünf plus sechs, auch elf.',
            f(r'2x + 1 = x + 6', 260, 56, ein=1.0),
            f(r'\text{links: } 2 \cdot 5 + 1 = 11', 380, 50, ein='@links'),
            f(r'\text{rechts: } 5 + 6 = 11 \;\fc{\checkmark}', 480, 50, ein='@Rechts')),
         sz('Frage 3',
            'Die negative Zahl gehört in Klammern: zwei minus minus zwei gibt vier. Links steht minus zwei plus sechs, auch vier. '
            'Minus zwei ist also eine Lösung.',
            f(r'x + 6 = 2 - x', 260, 56, ein=1.0),
            f(r'\text{rechts: } 2 - (-2) = 4', 380, 50, ein='@Klammern'),
            f(r'\text{links: } -2 + 6 = 4 \;\fc{\checkmark}', 480, 50, ein='@Links')),
         sz('Frage 4',
            'Vier mal vier ist sechzehn, und minus vier mal minus vier auch. Die Gleichung hat zwei Lösungen.',
            f(r'x^2 = 16', 280, 56, ein=1.0),
            f(r'4^2 = 16, \quad (-4)^2 = 16', 400, 52, ein='@mal'),
            f(r'\fc{\mathbb{L} = \{-4;\ 4\}}', 520, 56, ein='@Gleichung')),
         sz('Frage 5',
            'Die einzige Zahl, die passt, ist zwei Komma fünf. Sie ist keine natürliche Zahl: Die Lösungsmenge ist leer.',
            f(r'4x = 10, \quad \mathbb{G} = \mathbb{N}', 280, 54, ein=1.0),
            f(r'4 \cdot 2.5 = 10, \quad 2.5 \notin \mathbb{N}', 400, 50, ein='@passt'),
            f(r'\fc{\mathbb{L} = \{\,\}}', 520, 56, ein='@leer-1.2')),
         MERKE('Zum Mitnehmen: Eine Zahl ist eine Lösung, wenn beide Seiten denselben Wert ergeben. '
               'Für die Probe rechnest du beide Seiten getrennt aus, in der Ausgangsgleichung. Die Grundmenge sagt, welche Zahlen zählen.',
               'Lösung: beide Seiten gleicher Wert|Probe: beide Seiten getrennt ausrechnen|Grundmenge @\\mathbb{G}@: Welche Zahlen zählen?', 42),
     ], [
         wahl('Frage 1', 'Welche Zahl löst 3x + 2 = 14?',
              ['4', '12', '3'], 0,
              {0: 'Ja.',
               1: 'Setz 12 ein: 3 · 12 + 2 ist viel grösser als 14.',
               2: 'Setz 3 ein: 3 · 3 + 2 = 11, nicht 14.'},
              sprich='Welche Zahl löst drei x plus zwei gleich vierzehn?',
              rueck_sprich={1: 'Setz zwölf ein. Drei mal zwölf plus zwei ist viel grösser als vierzehn.',
                            2: 'Setz drei ein. Drei mal drei plus zwei gibt elf, nicht vierzehn.'}),
         wahl('Frage 2', '2x + 1 = x + 6: Welche Zahl ist eine Lösung?',
              ['5', '7', '2.5'], 0,
              {0: 'Ja.',
               1: 'Setz 7 ein: Rechne beide Seiten aus und vergleiche.',
               2: 'Setz 2.5 ein: Rechne beide Seiten aus und vergleiche.'},
              sprich='Zwei x plus eins gleich x plus sechs: Welche Zahl ist eine Lösung?',
              rueck_sprich={1: 'Setz sieben ein. Rechne beide Seiten aus und vergleiche.',
                            2: 'Setz zwei Komma fünf ein. Rechne beide Seiten aus und vergleiche.'}),
         wahl('Frage 3', 'Probe mit x = −2 in x + 6 = 2 − x: Welchen Wert hat die rechte Seite?',
              ['4', '0', '−4'], 0,
              {0: 'Ja.',
               1: 'Setz die −2 in Klammern ein: 2 − (−2). Was macht minus minus?',
               2: 'Rechts steht 2 − x, nicht −2 − x. Setz −2 in Klammern ein.'},
              sprich='Probe mit x gleich minus zwei in x plus sechs gleich zwei minus x: Welchen Wert hat die rechte Seite?',
              rueck_sprich={1: 'Setz die minus zwei in Klammern ein: zwei minus, Klammer, minus zwei. Was macht minus minus?',
                            2: 'Rechts steht zwei minus x, nicht minus zwei minus x. Setz minus zwei in Klammern ein.'}),
         wahl('Frage 4', 'x² = 16: Welche Lösungsmenge?',
              ['{−4; 4}', '{4}', '{8}'], 0,
              {0: 'Ja.',
               1: 'Prüf auch eine negative Zahl: Was gibt (−4) · (−4)?',
               2: 'Quadrieren heisst mal sich selbst: 8 · 8 ist nicht 16.'},
              sprich='x Quadrat gleich sechzehn: Welche Lösungsmenge?',
              rueck_sprich={1: 'Prüf auch eine negative Zahl. Was gibt minus vier mal minus vier?',
                            2: 'Quadrieren heisst mal sich selbst. Acht mal acht ist nicht sechzehn.'}),
         wahl('Frage 5', '4x = 10 mit der Grundmenge ℕ: Welche Lösungsmenge?',
              ['{ }', '{2.5}', '{2}'], 0,
              {0: 'Ja.',
               1: 'Schau auf die Grundmenge: Ist 2.5 eine natürliche Zahl?',
               2: 'Mach die Probe: 4 · 2 = 8, nicht 10.'},
              sprich='Vier x gleich zehn mit der Grundmenge der natürlichen Zahlen: Welche Lösungsmenge?',
              rueck_sprich={1: 'Schau auf die Grundmenge. Ist zwei Komma fünf eine natürliche Zahl?',
                            2: 'Mach die Probe. Vier mal zwei gibt acht, nicht zehn.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'aequivalenz'
clip('aequivalenz', 'Gleichungen von Grund auf: Äquivalenzumformungen an der Waage',
     'Wann zwei Gleichungen äquivalent sind und welche vier Umformungen die Lösungsmenge erhalten: 4x + 3 = 15 an der Waage. '
     'Dazu, was keine Äquivalenzumformung ist: nur eine Seite verändern, mal null, quadrieren.',
     ['äquivalent', 'Äquivalenzumformung', 'Waage', 'Lösungsmenge'], [
         sz('Gleiche Lösungsmenge',
            'Zwei Gleichungen heissen äquivalent, wenn sie dieselbe Lösungsmenge haben. Vier x plus drei gleich fünfzehn und x gleich drei sind äquivalent: '
            'Beide haben nur die Lösung drei. Von der einen zur anderen führen Äquivalenzumformungen.',
            titel('Äquivalent', 270, 78),
            f(r'4x + 3 = 15 \quad\Longleftrightarrow\quad x = 3', 420, 54, ein='@Vier'),
            f(r'\text{beide: } \fc{\mathbb{L} = \{3\}}', 540, 52, ein='@Beide')),
         sz('Beidseitig minus drei',
            'An der Waage: Nimm auf beiden Seiten drei weg. Links bleiben vier Kisten, rechts zwölf. '
            'Die Waage bleibt im Gleichgewicht, die Lösung bleibt dieselbe.',
            f(r'4x + 3 = 15', 280, 58, ein=0.3),
            op('-3', 280, '@Nimm'),
            f(r'4x = 12', 400, 58, ein='@bleiben'),
            bild(gestell(), kisten('l', 4), gewicht('l', '3', aus='@weg'), gewicht('r', '15', mitte=True, aus='@weg'),
                 gewicht('r', '12', mitte=True, ein='@weg'))),
         sz('Beidseitig durch vier',
            'Jetzt teil beide Seiten durch vier: Links bleibt eine Kiste, rechts drei. Die Umformung schreibst du rechts neben die Zeile, hinter einen senkrechten Strich.',
            f(r'4x + 3 = 15', 280, 58, ein=0.3), op('-3', 280, 0.3),
            f(r'4x = 12', 400, 58, ein=0.3),
            op(':4', 400, '@teil'),
            f(r'x = \fc{3}', 520, 58, ein='@bleibt'),
            bild(gestell(), kisten('l', 1), kisten('l', 3, ab=1, aus='@bleibt'), gewicht('r', '12', mitte=True, aus='@bleibt'),
                 gewicht('r', '3', mitte=True, ein='@bleibt'))),
         sz('Vier Umformungen',
            'Vier Umformungen ändern die Lösungsmenge nicht: auf beiden Seiten dasselbe addieren, dasselbe subtrahieren, '
            'mit derselben Zahl multiplizieren oder durch dieselbe Zahl teilen. Beim Multiplizieren und Teilen darf die Zahl nicht null sein.',
            titel('Äquivalenzumformungen', 250, 68),
            n('beidseitig dasselbe addieren', 380, 'blau', 44, ein='@addieren-0.6'),
            n('beidseitig dasselbe subtrahieren', 460, 'blau', 44, ein='@subtrahieren-0.6'),
            n('beidseitig mal dieselbe Zahl @c \\neq 0@', 540, 'blau', 44, ein='@multiplizieren-0.8'),
            n('beidseitig durch dieselbe Zahl @c \\neq 0@', 620, 'blau', 44, ein='@teilen-0.8')),
         sz('Nur eine Seite',
            'Was geschieht, wenn du nur links drei wegnimmst? Links liegen vier Kisten, rechts immer noch fünfzehn: Die Waage kippt. '
            'Die neue Gleichung, vier x gleich fünfzehn, hat eine andere Lösung.',
            f(r'4x + 3 = 15', 280, 58, ein=0.3),
            op(r'\text{nur links } -3', 280, '@nur', g=40, falsch=True, x=600),
            f(r'\fd{4x = 15}', 400, 58, ein='@neue'),
            f(r'x = 3.75 \;\fd{\neq 3}', 520, 52, ein='@andere'),
            bild(gestell([('@kippt', -7)]), kisten('l', 4, [('@kippt', -7)]), gewicht('l', '3', [('@kippt', -7)], aus='@wegnimmst'),
                 gewicht('r', '15', [('@kippt', -7)], mitte=True))),
         sz('Mal null und Quadrieren',
            'Auf beiden Seiten dasselbe zu tun, genügt nicht immer. x gleich eins, mal null: Es bleibt null gleich null. Das ist für jede Zahl wahr. '
            'Und x gleich drei, quadriert: x Quadrat gleich neun. Jetzt ist auch minus drei eine Lösung. Beides sind keine Äquivalenzumformungen.',
            f(r'x = 1', 260, 54, ein='@gleich'), op(r'\cdot 0', 260, '@mal', falsch=True),
            f(r'0 = 0 \quad \fd{\mathbb{L} = \mathbb{R}}', 350, 54, ein='@bleibt'),
            f(r'x = 3', 480, 54, ein='@Und'), op(r'\text{quadrieren}', 480, '@quadriert', falsch=True),
            f(r'x^2 = 9 \quad \fd{\mathbb{L} = \{-3;\ 3\}}', 570, 54, ein='@Quadrat')),
         jetzt_du('umformer'),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-aequivalenz'
clip('kontrolle-aequivalenz', 'Gleichungen von Grund auf: Kontrollfragen zu den Äquivalenzumformungen',
     'Fünf Fragen: die Umformung zwischen zwei Zeilen erkennen, eine äquivalente Gleichung finden, eine Umformung '
     'ausführen, «mal null» erkennen und zwei Gleichungen auf Äquivalenz prüfen.',
     ['Äquivalenzumformung', 'äquivalent', 'Kontrollfragen'], [
         sz('Frage 1',
            'Links ist die plus fünf verschwunden, rechts steht sechs statt elf: beidseitig minus fünf.',
            f(r'2x + 5 = 11', 280, 56, ein=1.0), op('-5', 280, '@beidseitig'),
            f(r'2x = 6', 400, 56, ein=1.6)),
         sz('Frage 2',
            'Drei x gleich zwölf hat die Lösung vier. Sechs x gleich vierundzwanzig auch: Es ist dieselbe Gleichung, beidseitig mal zwei.',
            f(r'3x = 12', 280, 56, ein=1.0), op(r'\cdot 2', 280, '@beidseitig'),
            f(r'6x = 24', 400, 56, ein='@Sechs'),
            f(r'\text{beide: } \fc{\mathbb{L} = \{4\}}', 520, 52, ein='@dieselbe')),
         sz('Frage 3',
            'Mal null macht aus jeder Gleichung null gleich null. Das lässt sich nicht rückgängig machen.',
            f(r'\ldots = \ldots', 280, 56, ein=1.0), op(r'\cdot 0', 280, 1.0, falsch=True),
            f(r'0 = 0', 400, 56, ein='@null#2')),
         sz('Frage 4',
            'Die Gegenoperation zu minus sieben ist plus sieben, auf beiden Seiten: x gleich neun.',
            f(r'x - 7 = 2', 280, 56, ein=1.0), op('+7', 280, '@plus'),
            f(r'x = \fc{9}', 400, 56, ein='@gleich')),
         sz('Frage 5',
            'Sieben mal sieben ist neunundvierzig, minus sieben mal minus sieben auch. Die erste Gleichung hat zwei Lösungen, die zweite nur eine. '
            'Die Lösungsmengen sind verschieden: nicht äquivalent.',
            f(r'x^2 = 49: \quad \fc{\mathbb{L} = \{-7;\ 7\}}', 280, 54, ein=1.0),
            f(r'x = 7: \quad \fc{\mathbb{L} = \{7\}}', 400, 54, ein='@zweite'),
            n('verschiedene Lösungsmengen:|nicht äquivalent', 530, 'blau', 46, ein='@verschieden')),
         MERKE('Zum Mitnehmen: Äquivalent heisst gleiche Lösungsmenge. Erlaubt ist, auf beiden Seiten dasselbe zu addieren oder zu subtrahieren '
               'und mit derselben Zahl ungleich null zu multiplizieren oder zu teilen. Mal null und Quadrieren gehören nicht dazu.',
               'äquivalent: gleiche Lösungsmenge|beidseitig @+@, @-@, @\\cdot c@, @: c@ mit @c \\neq 0@|nicht: mal @0@, quadrieren', 42),
     ], [
         wahl('Frage 1', 'Von 2x + 5 = 11 zu 2x = 6: Welche Umformung war das?',
              ['beidseitig − 5', 'beidseitig + 5', 'beidseitig : 2'], 0,
              {0: 'Ja.',
               1: 'Mit + 5 stünde links 2x + 10. Was hebt + 5 auf?',
               2: 'Nach : 2 stünde links x + 2.5. Vergleiche die linken Seiten.'},
              sprich='Von zwei x plus fünf gleich elf zu zwei x gleich sechs: Welche Umformung war das?',
              rueck_sprich={1: 'Mit plus fünf stünde links zwei x plus zehn. Was hebt plus fünf auf?',
                            2: 'Nach durch zwei stünde links x plus zwei Komma fünf. Vergleiche die linken Seiten.'}),
         wahl('Frage 2', 'Welche Gleichung ist äquivalent zu 3x = 12?',
              ['6x = 24', '3x + 1 = 12', 'x = 9'], 0,
              {0: 'Ja.',
               1: 'Hier wurde nur die linke Seite verändert. Vergleiche die Lösungen.',
               2: 'Setz 9 in 3x = 12 ein: 27, nicht 12.'},
              sprich='Welche Gleichung ist äquivalent zu drei x gleich zwölf?',
              rueck_sprich={1: 'Hier wurde nur die linke Seite verändert. Vergleiche die Lösungen.',
                            2: 'Setz neun in drei x gleich zwölf ein. Das gibt siebenundzwanzig, nicht zwölf.'}),
         # Kurze Antworten: Der Fragekasten muss in jedem Zustand auf die Bühne passen (Prüfung M5; gemessen mit mass.mjs).
         wahl('Frage 3', 'Auf beiden Seiten: Welche Umformung ist keine Äquivalenzumformung?',
              ['· 0', '− 7', ': (−2)'], 0,
              {0: 'Ja.',
               1: 'Mit + 7 machst du das rückgängig. Bei welcher geht das nicht?',
               2: 'Mit · (−2) machst du das rückgängig. Bei welcher geht das nicht?'},
              sprich='Auf beiden Seiten: Welche Umformung ist keine Äquivalenzumformung?',
              rueck_sprich={1: 'Mit plus sieben machst du das rückgängig. Bei welcher geht das nicht?',
                            2: 'Mit mal minus zwei machst du das rückgängig. Bei welcher geht das nicht?'}, platz=0),
         wahl('Frage 4', 'x − 7 = 2, beidseitig + 7: Was steht dann da?',
              ['x = 9', 'x = −5', 'x = 2'], 0,
              {0: 'Ja.',
               1: 'Rechts kommt 7 dazu, nicht weg: 2 + 7.',
               2: 'Auch die rechte Seite bekommt + 7.'},
              sprich='x minus sieben gleich zwei, beidseitig plus sieben: Was steht dann da?',
              rueck_sprich={1: 'Rechts kommt sieben dazu, nicht weg: zwei plus sieben.',
                            2: 'Auch die rechte Seite bekommt plus sieben.'}),
         # Nicht nochmals «aus x = a wird x² = a²» (Umformer Kapitel 2, Clip): hier die Umkehrung als Frage nach der Äquivalenz (Prüfung N6).
         wahl('Frage 5', 'Sind x² = 49 und x = 7 äquivalent?',
              ['nein, wegen −7', 'ja', 'nein, wegen 7'], 0,
              {0: 'Ja.',
               1: 'Prüf auch die Gegenzahl: Was gibt (−7) · (−7)?',
               2: 'Rechne nach: Was gibt 7 · 7?'},
              sprich='Sind x Quadrat gleich neunundvierzig und x gleich sieben äquivalent?',
              rueck_sprich={1: 'Prüf auch die Gegenzahl. Was gibt minus sieben mal minus sieben?',
                            2: 'Rechne nach. Was gibt sieben mal sieben?'}, platz=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Die vier Typen und ihre Beispiele stehen in der Typentabelle der Themenseite; √(x + 3) = 2 ist hier die einfachste
# Wurzelgleichung (die der Themenseite, √(x + 3) = x − 1, führt auf eine quadratische Gleichung).
CLIP = 'typen'
SB, XB = strahl(0, 3, [0, 1, 2, 3], 5.2, striche=[0, 0.5, 1, 1.5, 2, 2.5, 3])
SW, XW = strahl(-5, 5, range(-5, 6), 5.2)
clip('typen', 'Gleichungen von Grund auf: Gleichungstyp und Lösungsweg',
     'Linear, quadratisch, Bruchgleichung, Wurzelgleichung: Der Typ bestimmt den Lösungsweg. Mit Definitionsmenge bei '
     '2/(x − 1) = 4, Probe und Scheinlösung bei √(x + 3) = 2 und √(x + 3) = −2.',
     ['Gleichungstyp', 'Bruchgleichung', 'Wurzelgleichung', 'Definitionsmenge', 'Scheinlösung', 'Probe'], [
         sz('Vier Typen',
            'Bevor du eine Gleichung löst, schau, wo die Variable steht. Nur in der ersten Potenz: linear. Ist x Quadrat die höchste Potenz: quadratisch. '
            'Im Nenner: eine Bruchgleichung. Unter der Wurzel: eine Wurzelgleichung. Der Typ bestimmt den Lösungsweg.',
            titel('Wo steht die Variable?', 250, 70),
            f(r'3x + 5 = 14', 380, 50, ein='@Nur'), n('linear', 380, 'blau', 42, ein='@linear', x=820),
            f(r'x^2 - 5x + 6 = 0', 480, 50, ein='@Ist'), n('quadratisch', 480, 'blau', 42, ein='@quadratisch', x=820),
            f(r'\dfrac{2}{x - 1} = 4', 600, 50, ein='@Im'), n('Bruchgleichung', 600, 'blau', 42, ein='@Bruchgleichung', x=820),
            f(r'\sqrt{x + 3} = 2', 770, 50, ein='@Unter'), n('Wurzelgleichung', 770, 'blau', 42, ein='@Wurzelgleichung', x=820)),
         sz('Linear',
            'Eine lineare Gleichung löst du allein mit Äquivalenzumformungen: beidseitig minus fünf, dann durch drei. '
            'Die Lösungsmenge bleibt in jedem Schritt dieselbe.',
            f(r'3x + 5 = 14', 280, 58, ein=0.3), op('-5', 280, '@beidseitig'),
            f(r'3x = 9', 400, 58, ein='@minus>'), op(':3', 400, '@dann'),
            f(r'x = \fc{3}', 520, 58, ein='@durch>+0.4')),
         sz('Bruchgleichung',
            'Bei der Bruchgleichung kommt zuerst die Definitionsmenge: Der Nenner darf nicht null werden, also ist die Eins ausgeschlossen. '
            'Darum darfst du mit dem Nenner multiplizieren: zwei gleich vier mal Klammer x minus eins. Durch vier geteilt: '
            'null Komma fünf gleich x minus eins. Plus eins: x gleich eins Komma fünf. Diese Zahl liegt in der Definitionsmenge, sie ist die Lösung.',
            # Die Umformung steht neben der Zeile, auf die sie wirkt; 𝔻 hat eine eigene Zeile (Prüfung M6).
            f(r'\dfrac{2}{x - 1} = 4', 215, 54, ein=0.3), op(r'\cdot (x - 1)', 215, '@multiplizieren', g=42, x=560),
            f(r'\fd{\mathbb{D} = \mathbb{R} \setminus \{1\}}', 355, 46, ein='@ausgeschlossen-0.8'),
            f(r'2 = 4(x - 1)', 450, 54, ein='@gleich'), op(':4', 450, '@Durch', g=42, x=560),
            f(r'0.5 = x - 1', 550, 54, ein='@gleich#2'), op('+1', 550, '@Plus', g=42, x=560),
            f(r'x = \fc{1.5}', 650, 54, ein='@gleich#3'),
            f(r'\fc{\mathbb{L} = \{1.5\}}', 750, 54, ein='@Lösung'),
            bild(SB, KR(XB(1), 5.2, 0.24, 4, 0.0, dicke=5, ein='@ausgeschlossen-0.8'),
                 TX(XB(1), 6.1, 'ausgeschlossen', 4, 28, ein='@ausgeschlossen-0.8'),
                 KR(XB(0), 5.2, 0.19, 3, 0.9, ein='@gleich#3-0.6', bewegung=[['@gleich#3', {}], ['@Diese', {'m': [XB(1.5), 5.2]}]]),
                 TX(XB(1.5), 3.3, '1.5', 3, 34, ein='@Diese'))),
         sz('Wurzelgleichung',
            'Bei der Wurzelgleichung quadrierst du beide Seiten: x plus drei gleich vier, also x gleich eins. '
            'Quadrieren ist keine Äquivalenzumformung. Darum ist die Eins erst ein Kandidat. Die Probe: Wurzel aus eins plus drei ist zwei. Stimmt.',
            f(r'\sqrt{x + 3} = 2', 260, 56, ein=0.3), op(r'\text{quadrieren}', 260, '@quadrierst'),
            f(r'x + 3 = 4', 370, 56, ein='@plus'),
            f(r'x = 1 \quad \text{(Kandidat)}', 480, 52, ein='@also'),
            f(r'\text{Probe: } \sqrt{1 + 3} = 2 \;\fc{\checkmark}', 610, 50, ein='@Probe'),
            f(r'\fc{\mathbb{L} = \{1\}}', 720, 54, ein='@Stimmt')),
         sz('Scheinlösung',
            'Jetzt steht rechts minus zwei. Eine Wurzel ist nie negativ: Diese Gleichung kann gar keine Lösung haben. '
            'Wer trotzdem rechnet, merkt es erst bei der Probe. Beim Quadrieren landen zwei und minus zwei auf derselben Zahl, auf vier. '
            'Darum entsteht wieder x plus drei gleich vier, wieder der Kandidat eins. Aber die Probe: Links steht die Wurzel aus vier, also zwei. '
            'Rechts steht minus zwei. Die Eins ist eine Scheinlösung, die Lösungsmenge ist leer.',
            f(r'\sqrt{x + 3} = -2', 250, 56, ein=0.3), op(r'\text{quadrieren}', 250, '@Quadrieren'),
            n('Eine Wurzel ist nie negativ.', 340, 'orange', 40, ein='@Wurzel'),
            f(r'x + 3 = 4, \quad x = 1', 440, 54, ein='@Darum'),
            f(r'\text{Probe: } \sqrt{1 + 3} = 2 \;\fd{\neq -2}', 560, 50, ein='@Probe#2'),
            f(r'\fd{\text{Scheinlösung}}, \quad \fc{\mathbb{L} = \{\,\}}', 680, 52, ein='@Scheinlösung'),
            bild(SW, KR(XW(2), 5.2, 0.2, 1, 0.9, bewegung=[['@landen', {}], ['@derselben', {'m': [XW(4), 5.5]}]]),
                 KR(XW(-2), 5.2, 0.2, 2, 0.9, bewegung=[['@landen', {}], ['@derselben', {'m': [XW(4), 4.9]}]]),
                 TX(5.0, 7.2, 'quadrieren: 2 und −2 werden beide 4', 5, 28, ein='@derselben'))),
         sz('Quadratisch',
            'Eine quadratische Gleichung kann zwei Lösungen haben. Wie du sie findest, lernst du später. Prüfen kannst du schon jetzt: '
            'Mit der Zwei gibt die linke Seite vier minus zehn plus sechs, also null. Mit der Drei neun minus fünfzehn plus sechs, auch null. Beide sind Lösungen.',
            f(r'x^2 - 5x + 6 = 0', 260, 56, ein=0.3),
            f(r'x = 2: \quad 4 - 10 + 6 = 0 \;\fc{\checkmark}', 390, 50, ein='@Mit'),
            f(r'x = 3: \quad 9 - 15 + 6 = 0 \;\fc{\checkmark}', 490, 50, ein='@Mit#2'),
            f(r'\fc{\mathbb{L} = \{2;\ 3\}}', 610, 56, ein='@Beide')),
         sz('Drei Phasen',
            'Immer drei Phasen: den Typ bestimmen, mit der passenden Umformung lösbar machen, die Kandidaten prüfen. '
            'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.',
            titel('Drei Phasen', 250, 76),
            n('① Typ bestimmen', 370, 'blau', 46, ein='@Typ-0.3'),
            n('② lösbar machen', 450, 'blau', 46, ein='@passenden-0.4'),
            n('③ Kandidaten prüfen', 530, 'blau', 46, ein='@Kandidaten-0.3'),
            n('Jetzt du: Umformer unter dem Clip', 660, 'orange', 44, ein='@Jetzt')),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-typen'
clip('kontrolle-typen', 'Gleichungen von Grund auf: Kontrollfragen zu Typ und Lösungsweg',
     'Fünf Fragen: den Typ erkennen, den ersten Schritt wählen, die ausgeschlossene Zahl einer Bruchgleichung, '
     'eine Scheinlösung entlarven und eine Lösung einer quadratischen Gleichung durch Einsetzen finden.',
     ['Gleichungstyp', 'Definitionsmenge', 'Scheinlösung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Variable steht im Nenner: Das ist eine Bruchgleichung.',
            f(r'\dfrac{5}{x + 2} = 1', 300, 56, ein=1.0),
            n('@x@ im Nenner: Bruchgleichung', 450, 'blau', 46, ein='@Nenner')),
         sz('Frage 2',
            'Zuerst muss die Wurzel weg: beidseitig quadrieren. Das gibt x minus eins gleich sechzehn.',
            f(r'\sqrt{x - 1} = 4', 280, 56, ein=1.0), op(r'\text{quadrieren}', 280, '@beidseitig'),
            f(r'x - 1 = 16', 400, 56, ein='@gibt')),
         sz('Frage 3',
            'Der Nenner x minus fünf wird null für x gleich fünf. Diese Zahl ist ausgeschlossen.',
            f(r'\dfrac{3}{x - 5} = 1', 300, 56, ein=1.0),
            f(r'x - 5 = 0 \;\Rightarrow\; x = 5', 440, 52, ein='@wird'),
            f(r'\fd{\mathbb{D} = \mathbb{R} \setminus \{5\}}', 550, 52, ein='@ausgeschlossen-0.6')),
         sz('Frage 4',
            'Die Probe: Wurzel aus sieben plus zwei ist drei, nicht minus drei. Der Kandidat fällt weg, die Lösungsmenge ist leer.',
            f(r'\sqrt{x + 2} = -3', 280, 56, ein=1.0),
            f(r'\sqrt{7 + 2} = 3 \;\fd{\neq -3}', 400, 54, ein='@Wurzel'),
            f(r'\fc{\mathbb{L} = \{\,\}}', 520, 56, ein='@Kandidat')),
         sz('Frage 5',
            'Mit der Zwei gibt die linke Seite vier minus zwölf plus acht, also null.',
            f(r'x^2 - 6x + 8 = 0', 280, 56, ein=1.0),
            f(r'x = 2: \quad 4 - 12 + 8 = 0 \;\fc{\checkmark}', 400, 52, ein='@gibt')),
         MERKE('Zum Mitnehmen: Zuerst den Typ bestimmen. Bei der Bruchgleichung die Definitionsmenge festhalten, '
               'bei der Wurzelgleichung nach dem Quadrieren die Probe machen. Erst dann steht die Lösungsmenge fest.',
               'zuerst: Typ bestimmen|Bruchgleichung: Definitionsmenge @\\mathbb{D}@|Wurzelgleichung: nach dem Quadrieren Probe', 42),
     ], [
         wahl('Frage 1', 'Welcher Typ ist 5/(x + 2) = 1?',
              ['Bruchgleichung', 'linear', 'Wurzelgleichung'], 0,
              {0: 'Ja.',
               1: 'Linear heisst: x nicht im Nenner. Wo steht x hier?',
               2: 'Hier kommt keine Wurzel vor. Wo steht x?'},
              sprich='Welcher Typ ist fünf durch Klammer x plus zwei, gleich eins?',
              rueck_sprich={1: 'Linear heisst: x nicht im Nenner. Wo steht x hier?',
                            2: 'Hier kommt keine Wurzel vor. Wo steht x?'}),
         wahl('Frage 2', '√(x − 1) = 4: Welcher Schritt kommt zuerst?',
              ['beidseitig quadrieren', 'beidseitig + 1', 'beidseitig : 4'], 0,
              {0: 'Ja.',
               1: 'Die 1 steht unter der Wurzel. Was muss zuerst weg?',
               2: 'Teilen hebt keine Wurzel auf. Was hebt sie auf?'},
              sprich='Wurzel aus x minus eins, gleich vier: Welcher Schritt kommt zuerst?',
              rueck_sprich={1: 'Die Eins steht unter der Wurzel. Was muss zuerst weg?',
                            2: 'Teilen hebt keine Wurzel auf. Was hebt sie auf?'}, platz=0),
         wahl('Frage 3', '3/(x − 5) = 1: Welche Zahl ist aus der Definitionsmenge ausgeschlossen?',
              ['5', '−5', '3'], 0,
              {0: 'Ja.',
               1: 'Setz −5 in den Nenner ein: −5 − 5 ist nicht null.',
               2: 'Die 3 steht im Zähler. Entscheidend ist der Nenner.'},
              sprich='Drei durch Klammer x minus fünf, gleich eins: Welche Zahl ist aus der Definitionsmenge ausgeschlossen?',
              rueck_sprich={1: 'Setz minus fünf in den Nenner ein. Minus fünf minus fünf ist nicht null.',
                            2: 'Die Drei steht im Zähler. Entscheidend ist der Nenner.'}),
         wahl('Frage 4', '√(x + 2) = −3 führt nach dem Quadrieren auf den Kandidaten x = 7. Was zeigt die Probe?',
              ['7: Scheinlösung', '7: Lösung', '−7: Lösung'], 0,
              {0: 'Ja.',
               1: 'Rechne die linke Seite mit 7 aus und vergleiche mit der rechten.',
               2: 'Mach die Probe mit −7: Kann links −3 herauskommen?'},
              sprich='Wurzel aus x plus zwei, gleich minus drei, führt nach dem Quadrieren auf den Kandidaten x gleich sieben. Was zeigt die Probe?',
              rueck_sprich={1: 'Rechne die linke Seite mit sieben aus und vergleiche mit der rechten.',
                            2: 'Mach die Probe mit minus sieben. Kann links minus drei herauskommen?'}, platz=2),
         wahl('Frage 5', 'x² − 6x + 8 = 0: Welche Zahl ist eine Lösung?',
              ['2', '3', '−2'], 0,
              {0: 'Ja.',
               1: 'Setz 3 ein: 9 − 18 + 8. Ist das null?',
               2: 'Setz −2 in Klammern ein. Ist das Ergebnis null?'},
              sprich='x Quadrat minus sechs x plus acht gleich null: Welche Zahl ist eine Lösung?',
              rueck_sprich={1: 'Setz drei ein: neun minus achtzehn plus acht. Ist das null?',
                            2: 'Setz minus zwei in Klammern ein. Ist das Ergebnis null?'}, platz=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Mietkosten 12 · t + 50 = 170 ist das Beispiel der Themenseite (Abschnitt «Sachverhalte als Gleichung formulieren»).
CLIP = 'formulieren'
U4 = 0.05      # Balkenmodell: 170 CHF → 8.5 Einheiten
XA = 0.7


def balken4(t_wachsen=None, t=10, total=True, fest=True, pro=True, texte=(), ein_pro=None):
    fig = []
    if total:
        fig += [RE(XA, 6.4, XA + 170 * U4, 7.4, 2, 0.28), TX(XA + 85 * U4, 6.72, 'Rechnung: 170 CHF', 2, 30)]
    if fest:
        fig += [RE(XA, 4.0, XA + 50 * U4, 5.0, 5, 0.16), TX(XA + 25 * U4, 4.32, '50', 5, 30)]
    if pro:
        ende = XA + (50 + 12 * t) * U4
        kw = {'ein': ein_pro} if ein_pro else {}
        if t_wachsen:
            fig.append(RE(XA + 50 * U4, 4.0, XA + 50 * U4 + 0.02, 5.0, 1, 0.28,
                          bewegung=[[t_wachsen[0], {}], [t_wachsen[1], {'punkte': pk(XA + 50 * U4, 4.0, ende, 5.0)}]], **kw))
        else:
            fig.append(RE(XA + 50 * U4, 4.0, ende, 5.0, 1, 0.28, **kw))
    return fig + list(texte)


clip('formulieren', 'Gleichungen von Grund auf: vom Sachverhalt zur Gleichung',
     'Drei Fragen führen vom Text zur Gleichung: Was ist gesucht, was ist gegeben, welche Gleichheit gilt? Am Beispiel '
     'der Mietkosten 12 · t + 50 = 170, mit Probe am Text, Antwortsatz und dem Fehler «fest und pro Tag vertauscht».',
     ['Sachaufgabe', 'Gleichung aufstellen', 'Variable', 'Probe', 'Antwortsatz'], [
         sz('Drei Fragen',
            'Aus einem Sachverhalt wird in drei Schritten eine Gleichung. Erstens: Was ist gesucht? Dafür legst du die Variable fest. '
            'Zweitens: Was ist gegeben? Drittens: Welche Gleichheit gilt?',
            titel('Vom Text zur Gleichung', 250, 72),
            n('① Was ist gesucht? → Variable', 380, 'blau', 46, ein='@Erstens'),
            n('② Was ist gegeben?', 460, 'blau', 46, ein='@Zweitens'),
            n('③ Welche Gleichheit gilt?', 540, 'blau', 46, ein='@Drittens')),
         sz('Gesucht und gegeben',
            'Eine Maschine kostet fünfzig Franken Grundgebühr und zwölf Franken pro Tag. Die Rechnung beträgt hundertsiebzig Franken. '
            'Gesucht ist die Mietdauer. Sie heisst t, gemessen in Tagen.',
            n('50 CHF Grundgebühr', 280, 'blau', 44, ein='@Grundgebühr-0.8'),
            n('12 CHF pro Tag', 350, 'blau', 44, ein='@pro-0.6'),
            n('Rechnung: 170 CHF', 420, 'blau', 44, ein='@Rechnung'),
            f(r'\fa{t} = \text{Mietdauer in Tagen}', 560, 48, ein='@heisst'),
            bild(balken4(pro=False, total=False), RE(XA, 6.4, XA + 170 * U4, 7.4, 2, 0.28, ein='@Rechnung'),
                 TX(XA + 85 * U4, 6.72, 'Rechnung: 170 CHF', 2, 30, ein='@Rechnung'), ein='@Grundgebühr-0.8')),
         sz('Fest oder pro Tag',
            'Die zwölf Franken zählen für jeden Tag neu: zwölf mal t. Die fünfzig Franken fallen nur einmal an. '
            'Beides zusammen ergibt die Rechnung: zwölf t plus fünfzig gleich hundertsiebzig.',
            f(r'\fa{12 \cdot t}', 280, 56, ein='@mal'),
            f(r'\fa{12 \cdot t} + 50', 400, 56, ein='@einmal-0.6'),
            f(r'\fa{12 \cdot t} + 50 = \fb{170}', 520, 56, ein='@zusammen'),
            bild(balken4(t=4, ein_pro='@mal', texte=[TX(XA + 74 * U4, 4.32, '12 · t', 1, 30, kursiv=False, ein='@mal'),
                                                     TX(XA + 98 * U4 + 0.5, 4.32, '?', 1, 34, ein='@mal')]))),
         sz('Lösen',
            'Jetzt wird gelöst: beidseitig minus fünfzig gibt zwölf t gleich hundertzwanzig. Durch zwölf: t gleich zehn. '
            'Mit jedem Tag wächst der blaue Balken um zwölf Franken, nach zehn Tagen ist er so lang wie die Rechnung.',
            f(r'12t + 50 = 170', 280, 56, ein=0.3), op('-50', 280, '@beidseitig'),
            f(r'12t = 120', 400, 56, ein='@gibt'), op(':12', 400, '@Durch'),
            f(r't = \fc{10}', 520, 56, ein='@Durch+1.0'),
            bild(balken4(t_wachsen=['@wächst', '@lang'], texte=[TX(XA + 110 * U4, 4.32, '12 · 10 = 120', 1, 30, ein='@lang')]))),
         sz('Probe am Text',
            'Die Probe machst du am Text, nicht nur an deiner Gleichung. Zehn Tage zu zwölf Franken sind hundertzwanzig Franken, '
            'dazu die Grundgebühr: hundertsiebzig. Das stimmt. Die Antwort ist ein Satz mit Einheit: Die Maschine wurde zehn Tage gemietet.',
            f(r'10 \cdot 12 + 50 = 170 \;\fc{\checkmark}', 300, 54, ein='@Tage'),
            n('Antwort: Die Maschine wurde|10 Tage gemietet.', 450, 'gruen', 46, ein='@Antwort'),
            bild(balken4(texte=[TX(XA + 110 * U4, 4.32, '12 · 10 = 120', 1, 30)]))),
         sz('Vertauscht',
            'Ein häufiger Fehler: fest und pro Tag vertauschen. Fünfzig t plus zwölf hiesse fünfzig Franken pro Tag. '
            'Schon nach vier Tagen wären das zweihundertzwölf Franken. Lies darum genau: Was zählt für jeden Tag, was nur einmal?',
            f(r'\fd{50 \cdot t + 12 = 170}', 280, 56, ein='@vertauschen-0.8'),
            f(r'50 \cdot 4 + 12 = 212', 400, 52, ein='@Schon'),
            n('Was zählt für jeden Tag?|Was nur einmal?', 530, 'blau', 46, ein='@Lies')),
         jetzt_du('umformer'),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-formulieren'
clip('kontrolle-formulieren', 'Gleichungen von Grund auf: Kontrollfragen zum Formulieren',
     'Fünf Fragen: fest oder pro Einheit, ein Text als Term, ein Sachverhalt als Gleichung, die Antwort auf die gestellte '
     'Frage und die Probe am Text.',
     ['Sachaufgabe', 'Gleichung aufstellen', 'Probe', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die fünfundzwanzig Franken zählen für jede Stunde: fünfundzwanzig mal n. Die Anfahrt kommt einmal dazu.',
            f(r'\fa{25 \cdot n} + 90', 300, 58, ein=1.0),
            n('pro Stunde: mal @n@|einmal: plus', 440, 'blau', 46, ein='@Anfahrt')),
         sz('Frage 2',
            'Die Hälfte von x ist x durch zwei. Vermindert um fünf heisst: Davon ziehst du fünf ab.',
            f(r'\dfrac{x}{2}', 290, 56, ein=1.0),
            f(r'\dfrac{x}{2} - 5', 440, 56, ein='@Vermindert')),
         sz('Frage 3',
            'Achtzehn Platten kosten achtzehn mal x. Der Rabatt wird einmal abgezogen: achtzehn x minus dreissig gleich hundertfünfzig.',
            f(r'18x', 280, 56, ein=1.0),
            f(r'18x - 30 = 150', 400, 56, ein='@Rabatt')),
         sz('Frage 4',
            'Die Gleichung liefert x gleich sechs: Ein Stück ist sechs Zentimeter lang. Gefragt war aber nach allen sechs Stücken: sechsunddreissig Zentimeter.',
            f(r'6x + 4 = 40 \;\Rightarrow\; x = 6', 280, 54, ein=1.0),
            f(r'6 \cdot 6\,\text{cm} = \fc{36\,\text{cm}}', 400, 54, ein='@Gefragt')),
         sz('Frage 5',
            'Neun Tage zu fünfzehn Franken sind hundertfünfunddreissig, dazu vierzig Grundgebühr: hundertfünfundsiebzig. '
            'Auf der Rechnung stehen hundertsechzig. Neun Tage stimmen nicht.',
            f(r'9 \cdot 15 + 40 = 175', 280, 54, ein=1.0),
            f(r'175 \;\fd{\neq 160}', 400, 54, ein='@Auf')),
         MERKE('Zum Mitnehmen: Variable mit Einheit festlegen. Was für jede Einheit zählt, steht mal der Variablen, was einmal zählt, als Zahl daneben. '
               'Die Probe machst du am Text, und die Antwort passt zur Frage.',
               'Variable mit Einheit festlegen|pro Einheit: mal Variable; einmal: Zahl|Probe am Text, Antwort zur Frage', 42),
     ], [
         wahl('Frage 1', '25 CHF pro Stunde und 90 CHF Anfahrt: Welcher Term gibt die Kosten für n Stunden?',
              ['25 · n + 90', '90 · n + 25', '(25 + 90) · n'], 0,
              {0: 'Ja.',
               1: 'Welcher Betrag zählt für jede Stunde neu, welcher nur einmal?',
               2: 'So würde auch die Anfahrt jede Stunde verrechnet.'},
              sprich='Fünfundzwanzig Franken pro Stunde und neunzig Franken Anfahrt: Welcher Term gibt die Kosten für n Stunden?',
              rueck_sprich={1: 'Welcher Betrag zählt für jede Stunde neu, welcher nur einmal?',
                            2: 'So würde auch die Anfahrt jede Stunde verrechnet.'}),
         wahl('Frage 2', 'Die Hälfte einer Zahl x, vermindert um 5: Welcher Term?',
              ['x/2 − 5', '(x − 5)/2', '2x − 5'], 0,
              {0: 'Ja.',
               1: 'Hier wird zuerst vermindert und dann halbiert. Lies die Reihenfolge im Text.',
               2: '2x ist das Doppelte, nicht die Hälfte.'},
              sprich='Die Hälfte einer Zahl x, vermindert um fünf: Welcher Term?',
              rueck_sprich={1: 'Hier wird zuerst vermindert und dann halbiert. Lies die Reihenfolge im Text.',
                            2: 'Zwei x ist das Doppelte, nicht die Hälfte.'}),
         wahl('Frage 3', '18 Platten zu je x CHF, 30 CHF Rabatt, bezahlt werden 150 CHF: Welcher Term ist gleich 150?',
              ['18x − 30', '18x + 30', '18(x − 30)'], 0,
              {0: 'Ja.',
               1: 'Ein Rabatt macht den Betrag kleiner, nicht grösser.',
               2: 'So gäbe es den Rabatt auf jede Platte einzeln.'},
              sprich='Achtzehn Platten zu je x Franken, dreissig Franken Rabatt, bezahlt werden hundertfünfzig Franken: Welcher Term ist gleich hundertfünfzig?',
              rueck_sprich={1: 'Ein Rabatt macht den Betrag kleiner, nicht grösser.',
                            2: 'So gäbe es den Rabatt auf jede Platte einzeln.'}, platz=0),
         wahl('Frage 4', '6x + 4 = 40 beschreibt: 6 Stücke der Länge x cm und 4 cm Rest aus einer Stange von 40 cm. Wie lang sind alle 6 Stücke zusammen?',
              ['36 cm', '6 cm', '40 cm'], 0,
              {0: 'Ja.',
               1: 'Das ist ein Stück. Lies nochmals, wonach gefragt ist.',
               2: 'Das ist die ganze Stange, samt Rest.'},
              sprich='Sechs x plus vier gleich vierzig beschreibt: sechs Stücke der Länge x Zentimeter und vier Zentimeter Rest aus einer Stange von vierzig Zentimetern. Wie lang sind alle sechs Stücke zusammen?',
              rueck_sprich={1: 'Das ist ein Stück. Lies nochmals, wonach gefragt ist.',
                            2: 'Das ist die ganze Stange, samt Rest.'}),
         wahl('Frage 5', 'Miete: 15 CHF pro Tag, 40 CHF Grundgebühr, Rechnung 160 CHF. Was ergibt die Probe für 9 Tage?',
              ['175 CHF', '160 CHF', '135 CHF'], 0,
              {0: 'Ja.',
               1: 'Rechne nach: 9 · 15, dann die Grundgebühr dazu.',
               2: 'Die Grundgebühr gehört auch dazu.'},
              sprich='Miete: fünfzehn Franken pro Tag, vierzig Franken Grundgebühr, Rechnung hundertsechzig Franken. Was ergibt die Probe für neun Tage?',
              rueck_sprich={1: 'Rechne nach: neun mal fünfzehn, dann die Grundgebühr dazu.',
                            2: 'Die Grundgebühr gehört auch dazu.'}, platz=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Aufzug 75n ≤ 600, Gerüst 18n + 25 ≤ 450 und das System a + b = 7, a − b = 1 sind Beispiele der Themenseite.
CLIP = 'ungleichung'
S5, X5 = strahl(0, 50, [0, 10, 20, 30, 40, 50], 5.0)
XL = lambda v: r3(0.8 + (v - 400) * 0.12)        # Lastbalken: Ausschnitt 400 … 470 kg
UA = 1.1                                           # Werkstücke: 1 cm → 1.1 Einheiten
ZW = ['@Fünf', '@Fünf+1.2']


def stuecke(a, b, bewegt=False):
    x0 = 1.0
    A = RE(x0, 6.0, x0 + a * UA, 7.0, 1, 0.28)
    B = RE(x0 + a * UA, 6.0, x0 + 7 * UA, 7.0, 2, 0.28)
    D = RE(x0, 3.2, x0 + (a - b) * UA, 4.2, 3, 0.28)
    if bewegt:
        A['bewegung'] = [[ZW[0], {}], [ZW[1], {'punkte': pk(x0, 6.0, x0 + 5 * UA, 7.0)}]]
        B['bewegung'] = [[ZW[0], {}], [ZW[1], {'punkte': pk(x0 + 5 * UA, 6.0, x0 + 7 * UA, 7.0)}]]
        D['bewegung'] = [[ZW[0], {}], [ZW[1], {'punkte': pk(x0, 3.2, x0 + 3 * UA, 4.2)}]]
    return A, B, D


A5, B5, D5 = stuecke(4, 3, True)
clip('ungleichung', 'Gleichungen von Grund auf: Ungleichung und Gleichungssystem aufstellen',
     'Signalwörter wie «höchstens» und «mindestens» werden zu ≤ und ≥, die Lösungsmenge steht am Zahlenstrahl. '
     'Beim Gerüst 18n + 25 ≤ 450 zählt nur eine ganze Anzahl. Zwei Unbekannte brauchen zwei Gleichungen: a + b = 7, a − b = 1.',
     ['Ungleichung', 'Signalwort', 'Zahlenstrahl', 'Gleichungssystem', 'Zahlenpaar'], [
         sz('Mehr als gleich',
            'Nicht jeder Sachverhalt ist eine Gleichheit. Ein Aufzug trägt höchstens sechshundert Kilogramm, eine Person wiegt im Mittel fünfundsiebzig. '
            'Für n Personen heisst das: fünfundsiebzig mal n ist kleiner oder gleich sechshundert. Das ist eine Ungleichung.',
            titel('Höchstens, mindestens', 260, 72),
            f(r'\fa{75 \cdot n} \le \fb{600}', 420, 62, ein='@mal'),
            n('Ungleichung', 540, 'blau', 46, ein='@Ungleichung')),
         sz('Signalwörter',
            'Das Signalwort bestimmt das Zeichen. Höchstens dreissig: kleiner oder gleich. Die Grenze gehört dazu, die Klammer umfasst sie. '
            'Weniger als dreissig: kleiner. Die Grenze gehört nicht dazu, die Klammer wendet sich ab. '
            'Mindestens dreissig: grösser oder gleich, mit der Grenze. Mehr als dreissig: grösser, ohne die Grenze.',
            n('höchstens 30:   @x \\le 30@', 290, 'blau', 46, ein='@Höchstens'),
            n('weniger als 30:   @x \\lt 30@', 380, 'blau', 46, ein='@Weniger'),
            n('mindestens 30:   @x \\ge 30@', 470, 'blau', 46, ein='@Mindestens'),
            n('mehr als 30:   @x \\gt 30@', 560, 'blau', 46, ein='@Mehr'),
            n('Klammer zur Menge hin: Die Grenze gehört dazu.', 680, 'orange', 36, ein='@Klammer'),
            n('Klammer von der Menge weg: Sie gehört nicht dazu.', 740, 'orange', 36, ein='@Klammer#2'),
            bild(S5, menge(X5, '≤', 30, ein='@Höchstens', aus='@Weniger'), menge(X5, '<', 30, ein='@Weniger', aus='@Mindestens'),
                 menge(X5, '≥', 30, ein='@Mindestens', aus='@Mehr'), menge(X5, '>', 30, ein='@Mehr'))),
         sz('Gerüst',
            'Ein Gerüst trägt höchstens vierhundertfünfzig Kilogramm. Darauf liegen fünfundzwanzig Kilogramm Werkzeug, dazu kommen Bretter zu je achtzehn Kilogramm: '
            'achtzehn n plus fünfundzwanzig, kleiner oder gleich vierhundertfünfzig. Auch eine Ungleichung formst du auf beiden Seiten gleich um. '
            'Minus fünfundzwanzig: achtzehn n kleiner oder gleich vierhundertfünfundzwanzig. Durch achtzehn: n kleiner oder gleich dreiundzwanzig Komma sechs eins. '
            'Das Zeichen bleibt, solange du mit einer positiven Zahl multiplizierst oder durch sie teilst.',
            # Nur positive Faktoren (Abgrenzung zu 2.2a); die Regel wird gesprochen, jede Zeile kommt an ihrem Wort (Prüfung M3).
            n('höchstens 450 kg · Werkzeug 25 kg · je Brett 18 kg', 170, 'blau', 38, ein='@höchstens'),
            f(r'\fa{18n + 25} \le \fb{450}', 280, 56, ein='@plus'), op('-25', 280, '@Minus'),
            f(r'18n \le 425', 400, 56, ein='@achtzehn#3'), op(':18', 400, '@Durch'),
            f(r'n \le 23.61\ldots', 520, 56, ein='@kleiner#3'),
            n('mal oder durch eine positive Zahl:|Das Zeichen bleibt.', 650, 'orange', 40, ein='@Zeichen')),
         sz('Ganze Bretter',
            'Bretter gibt es nur ganze. Mit dreiundzwanzig Brettern sind es vierhundertneununddreissig Kilogramm: Das geht. '
            'Mit vierundzwanzig wären es vierhundertsiebenundfünfzig: zu viel. Also höchstens dreiundzwanzig. Hier wird nicht aufgerundet.',
            f(r'n = 23: \quad 18 \cdot 23 + 25 = 439 \;\fc{\le 450}', 290, 46, ein='@Brettern'),
            f(r'n = 24: \quad 18 \cdot 24 + 25 = 457 \;\fd{\gt 450}', 400, 46, ein='@wären'),
            f(r'\fc{n = 23}', 530, 58, ein='@Also'),
            bild(ST((0.4, 4.2), (9.6, 4.2), 5, 3), ST((XL(400), 4.05), (XL(400), 4.35), 5, 3), TX(XL(400), 3.4, '400', 5, 28),
                 TX(XL(450), 3.4, '450', 2, 28), TX(9.3, 3.4, 'kg', 5, 28),
                 ST((XL(450), 3.9), (XL(450), 6.9), 2, 5), TX(XL(450), 7.25, 'höchstens', 2, 28),
                 RE(0.4, 4.7, XL(439), 5.7, 1, 0.3, bewegung=[['@Mit#2', {}], ['@wären', {'punkte': pk(0.4, 4.7, XL(457), 5.7)}],
                                                             ['@Also', {}], ['@Also+0.8', {'punkte': pk(0.4, 4.7, XL(439), 5.7)}]]),
                 TX(2.6, 5.02, 'Last', 1, 30),
                 TX(XL(457), 6.1, '457', 4, 30, ein='@wären', aus='@Also'), TX(XL(439), 6.1, '439', 3, 30, ein='@Also+0.8'),
                 ein='@Brettern-0.5')),
         sz('Zwei Unbekannte',
            'Manchmal sind zwei Grössen gesucht. Zwei Werkstücke sind zusammen sieben Zentimeter lang, das eine ist einen Zentimeter länger als das andere. '
            'Zwei Unbekannte brauchen zwei Gleichungen: a plus b gleich sieben und a minus b gleich eins. Zusammen bilden sie ein Gleichungssystem.',
            f(r'\fa{a} + \fb{b} = 7', 300, 58, ein='@plus'),
            f(r'\fa{a} - \fb{b} = 1', 400, 58, ein='@minus'),
            n('Gleichungssystem:|Beide Gleichungen gelten gleichzeitig.', 540, 'blau', 44, ein='@Zusammen#2'),
            bild(RE(1.0, 6.0, 1.0 + 4 * UA, 7.0, 1, 0.28), RE(1.0 + 4 * UA, 6.0, 1.0 + 7 * UA, 7.0, 2, 0.28),
                 TX(1.0 + 2 * UA, 6.32, 'a', 1, 34, True), TX(1.0 + 5.5 * UA, 6.32, 'b', 2, 34, True),
                 TX(1.0 + 3.5 * UA, 7.5, 'zusammen 7 cm', 5, 28), ein='@Werkstücke')),
         sz('Probe mit einem Paar',
            'Eine Lösung ist ein Zahlenpaar, das beide Gleichungen erfüllt. Vier und drei: Die Summe ist sieben, der Unterschied eins. Beide stimmen. '
            'Fünf und zwei erfüllt nur die erste Gleichung: Der Unterschied ist drei. Keine Lösung.',
            f(r'a + b = 7, \quad a - b = 1', 260, 50, ein=0.3),
            f(r'(4 \mid 3): \quad 4 + 3 = 7 \;\fc{\checkmark} \quad 4 - 3 = 1 \;\fc{\checkmark}', 400, 44, ein='@Summe'),
            f(r'(5 \mid 2): \quad 5 + 2 = 7 \;\fc{\checkmark} \quad 5 - 2 = 3 \;\fd{\neq 1}', 520, 44, ein='@erfüllt#2'),
            bild(A5, B5, D5, TX(1.0, 7.5, 'a und b zusammen', 5, 28, anker='start'), TX(1.0, 4.7, 'Unterschied a − b', 3, 28, anker='start'),
                 TX(1.0 + 1 * UA + 0.3, 3.52, '1', 3, 32, anker='start', aus=ZW[0]), TX(1.0 + 3 * UA + 0.3, 3.52, '3', 4, 32, anker='start', ein=ZW[1]))),
         jetzt_du('animation'),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-ungleichung'
SK, XK = strahl(0, 50, [0, 10, 20, 30, 40, 50], 5.0)
clip('kontrolle-ungleichung', 'Gleichungen von Grund auf: Kontrollfragen zu Ungleichung und Gleichungssystem',
     'Fünf Fragen: ein Signalwort übersetzen, eine Ungleichung am Zahlenstrahl ablesen, eine Ungleichung auflösen, '
     'die grösste passende Anzahl finden und ein Gleichungssystem ergänzen.',
     ['Ungleichung', 'Signalwort', 'Zahlenstrahl', 'Gleichungssystem', 'Kontrollfragen'], [
         sz('Frage 1',
            'Nicht mehr als achtzig heisst höchstens achtzig: kleiner oder gleich. Die Grenze gehört dazu.',
            f(r'T \le 80', 300, 60, ein=1.0),
            n('nicht mehr als = höchstens', 430, 'blau', 46, ein='@höchstens')),
         sz('Frage 2',
            'Der Strahl läuft von zwanzig nach rechts, und die Klammer wendet sich von der Menge ab: Die Zwanzig gehört nicht dazu. x ist grösser als zwanzig.',
            f(r'x \gt 20', 300, 60, ein='@grösser-0.5'),
            f(r'\fc{\mathbb{L} = \,]20;\ +\infty[}', 430, 54, ein='@grösser+0.8'),
            bild(SK, menge(XK, '>', 20), ein=0.05)),
         sz('Frage 3',
            'Beidseitig minus zehn: fünf x grösser oder gleich fünfzig. Durch fünf: x grösser oder gleich zehn.',
            f(r'5x + 10 \ge 60', 280, 56, ein=1.0), op('-10', 280, 1.0),
            f(r'5x \ge 50', 400, 56, ein='@grösser'), op(':5', 400, '@Durch'),
            f(r'x \ge 10', 520, 56, ein='@Durch+0.8')),
         sz('Frage 4',
            'Fünfhundert durch dreissig gibt sechzehn Komma sechs sieben. Eine Anzahl ist ganz: höchstens sechzehn. Mit siebzehn wären es fünfhundertzehn.',
            f(r'30n \le 500 \;\Rightarrow\; n \le 16.67', 280, 52, ein=1.0),
            f(r'30 \cdot 16 = 480 \;\fc{\le 500}', 400, 50, ein='@Anzahl'),
            f(r'30 \cdot 17 = 510 \;\fd{\gt 500}', 500, 50, ein='@Mit')),
         sz('Frage 5',
            'Zusammen heisst Summe: x plus y gleich fünfzig. Die Differenz ist x minus y: gleich acht.',
            f(r'x + y = 50', 300, 58, ein=1.0),
            f(r'x - y = 8', 400, 58, ein='@Differenz')),
         MERKE('Zum Mitnehmen: Höchstens und mindestens schliessen die Grenze ein, weniger als und mehr als nicht. '
               'Bei einer Anzahl zählt nur eine ganze Zahl. Und ein Gleichungssystem ist erst gelöst, wenn ein Paar beide Gleichungen erfüllt.',
               'höchstens @\\le@, mindestens @\\ge@: Grenze dabei|Anzahl: ganze Zahl, Probe mit der Nachbarzahl|System: Das Paar erfüllt beide Gleichungen.', 40),
     ], [
         wahl('Frage 1', 'Die Temperatur T darf nicht mehr als 80 °C betragen. Welche Ungleichung?',
              ['T ≤ 80', 'T < 80', 'T ≥ 80'], 0,
              {0: 'Ja.',
               1: 'Sind genau 80 °C nach diesem Satz erlaubt?',
               2: 'Darf T nach diesem Satz grösser als 80 sein?'},
              sprich='Die Temperatur T darf nicht mehr als achtzig Grad betragen. Welche Ungleichung?',
              rueck_sprich={1: 'Sind genau achtzig Grad nach diesem Satz erlaubt?',
                            2: 'Darf T nach diesem Satz grösser als achtzig sein?'}, platz=0),
         wahl('Frage 2', 'Im Bild: eine Lösungsmenge am Zahlenstrahl. Welche Ungleichung gehört dazu?',
              ['x > 20', 'x ≥ 20', 'x < 20'], 0,
              {0: 'Ja.',
               1: 'Schau auf die Klammer: Öffnet sie sich zur Menge hin oder von ihr weg?',
               2: 'Auf welcher Seite der Grenze liegt der grüne Strahl?'},
              sprich='Im Bild siehst du eine Lösungsmenge am Zahlenstrahl. Welche Ungleichung gehört dazu?',
              rueck_sprich={1: 'Schau auf die Klammer. Öffnet sie sich zur Menge hin oder von ihr weg?',
                            2: 'Auf welcher Seite der Grenze liegt der grüne Strahl?'}),
         wahl('Frage 3', '5x + 10 ≥ 60: Welche Zahlen erfüllen die Ungleichung?',
              ['x ≥ 10', 'x ≥ 14', 'x ≤ 10'], 0,
              {0: 'Ja.',
               1: 'Die 10 wird auf beiden Seiten subtrahiert, nicht addiert.',
               2: 'Setz eine grosse Zahl ein, zum Beispiel 100. Erfüllt sie die Ungleichung?'},
              sprich='Fünf x plus zehn grösser oder gleich sechzig: Welche Zahlen erfüllen die Ungleichung?',
              rueck_sprich={1: 'Die Zehn wird auf beiden Seiten subtrahiert, nicht addiert.',
                            2: 'Setz eine grosse Zahl ein, zum Beispiel hundert. Erfüllt sie die Ungleichung?'}, platz=0),
         wahl('Frage 4', '30 · n ≤ 500, und n ist eine Anzahl: Wie gross darf n höchstens sein?',
              ['16', '17', '16.67'], 0,
              {0: 'Ja.',
               1: 'Mach die Probe: 30 · 17. Liegt das noch unter der Grenze?',
               2: 'Eine Anzahl ist eine ganze Zahl.'},
              sprich='Dreissig mal n kleiner oder gleich fünfhundert, und n ist eine Anzahl: Wie gross darf n höchstens sein?',
              rueck_sprich={1: 'Mach die Probe: dreissig mal siebzehn. Liegt das noch unter der Grenze?',
                            2: 'Eine Anzahl ist eine ganze Zahl.'}),
         wahl('Frage 5', 'Zwei Zahlen x und y sind zusammen 50, ihre Differenz ist 8. Eine Gleichung heisst x + y = 50. Und die andere?',
              ['x − y = 8', 'x − y = 50', 'x · y = 8'], 0,
              {0: 'Ja.',
               1: 'Die 50 ist die Summe. Welche Zahl ist die Differenz?',
               2: 'Eine Differenz entsteht beim Subtrahieren.'},
              sprich='Zwei Zahlen x und y sind zusammen fünfzig, ihre Differenz ist acht. Eine Gleichung heisst x plus y gleich fünfzig. Und die andere?',
              rueck_sprich={1: 'Die Fünfzig ist die Summe. Welche Zahl ist die Differenz?',
                            2: 'Eine Differenz entsteht beim Subtrahieren.'}, platz=1),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
