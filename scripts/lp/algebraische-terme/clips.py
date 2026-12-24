"""Erzeugt die zehn Drehbücher des Leitprogramms Algebraische Terme (GF 1.3, 24.12.2026).

  python3 scripts/lp/algebraische-terme/clips.py

Clips `g1-3-lp-*`, Reihe «Terme umformen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Aufbau wie in den anderen Leitprogrammen: Rechnung links (x 150), die Regel rechts neben der Zeile (x 700),
ein Bild rechts (x 1010, y 175, 760 × 760). Die Bilder sind Flächen- und Streifenmodelle aus `figuren`
(HOWTO-clips «Figuren im Graf», `"achsen": false`, `"raster": false`), das Fenster ist 10 × 10 Einheiten,
in x und y gleich geteilt. Bewegt wird mit `bewegung` an den Figuren: Die Länge x wächst und schrumpft,
Teile wandern an ihren Platz. Alle Lagen rechnet das Skript aus denselben Zahlen wie die Beschriftung.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = der Term; im Flächenbild der Anteil mit x (bzw. a)            \\fa{…}
  2 orange = die Regel, der Schritt; im Flächenbild der Zahl-Anteil (b)     \\fb{…}
  3 grün   = Ergebnis; im Flächenbild die gemischten Rechtecke (a·b)        \\fc{…}
  4 rot    = Fehler, ausgeschlossene Zahlen                                 \\fd{…}
  5 Tinte  = neutral (Beschriftung, Bezugslinien)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — Formeln und Notizen links
erscheinen ab 1.0 s (nach der Antwort, das besorgt `sz()`), Lösungsteile im Bild tragen ein eigenes `ein` ≥ 1.0.
Alle Rechnungen stehen auch in pruefe_terme.py (Liste FEST) und sind dort mit python3 nachgerechnet.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g1-3-lp-'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []


def _norm(w):
    return re.sub(r'[^a-zäöüéè0-9]', '', w.lower())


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


def f(t, y, g=52, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def op(t, y, ein, g=40, falsch=False, x=None):
    """Die Regel rechts neben der Zeile, orange (wie im Umformer der Seite); rot, wenn der Schritt falsch ist."""
    return dict(typ='notiz', text=t, x=x or OX, y=y - 6, groesse=g, farbe='rot' if falsch else 'orange', ein=ein)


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


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild)."""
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


def jetzt_du(text='Löse die Aufgaben|im Umformer unter dem Clip.', spr='Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.'):
    return sz('Jetzt du', spr, titel('Jetzt du', 280, 86), n(text, 430, 'blau', 50, ein=0.6))


FOLGE = {'klammern': 1, 'kontrolle-klammern': 2, 'binome': 3, 'kontrolle-binome': 4, 'faktorisieren': 5,
         'kontrolle-faktorisieren': 6, 'bruchterme': 7, 'kontrolle-bruchterme': 8, 'hauptnenner': 9,
         'kontrolle-hauptnenner': 10}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in json.load(open(alt))['szenen']}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Algebraische Terme',
         'fach': 'Grundlagenfach', 'lerngebiet': '1 · Arithmetik/Algebra',
         'lektion': ['g1-3'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Terme umformen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms algebraische-terme; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

# ---------------------------------------------------------------- Bilder: Flächen und Streifen im Fenster 10 × 10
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


def bild(*figuren, ein=0.2, **kw):
    return graf(W10, figuren=list(figuren), ein=ein, **kw)


def weg(zeiten, werte, form):
    """Bewegung aus einer Grösse: zeiten = [t0, t1, t2, t3, …] paarweise (Beginn, Ende) je Schritt, werte = Zielwerte.
    form(wert) → Felder der Figur. Zwischen den Schritten ruht die Figur."""
    aus = []
    for k, w in enumerate(werte):
        aus.append([zeiten[2 * k], {}])
        aus.append([zeiten[2 * k + 1], form(w)])
    return aus


def flaeche4(ox, oy, w, r, s, u=1.0, texte=None, ein=None, zeiten=None, werte=None, t_farbe=5):
    """Rechteck (x + s) breit und (x + r) hoch aus vier Teilen: x² (blau), s·x rechts und r·x unten (grün), r·s (orange).
    w = Länge von x in Fenstereinheiten, u = Länge der Einheit. werte = Liste von (w, r, s) für die Bewegung.
    texte = [oben x, oben s, links x, links r, x², s·x, r·x, r·s] (None lässt weg); ein = Einblendzeiten der vier Flächentexte."""
    def lage(w, r, s):
        return dict(a=pk(ox, oy + r * u, ox + w, oy + r * u + w), b=pk(ox + w, oy + r * u, ox + w + s * u, oy + r * u + w),
                    c=pk(ox, oy, ox + w, oy + r * u), d=pk(ox + w, oy, ox + w + s * u, oy + r * u),
                    t=[[ox + w / 2, oy + r * u + w + 0.3], [ox + w + s * u / 2, oy + r * u + w + 0.3],
                       [ox - 0.42, oy + r * u + w / 2 - 0.12], [ox - 0.42, oy + r * u / 2 - 0.12],
                       [ox + w / 2, oy + r * u + w / 2 - 0.12], [ox + w + s * u / 2, oy + r * u + w / 2 - 0.12],
                       [ox + w / 2, oy + r * u / 2 - 0.12], [ox + w + s * u / 2, oy + r * u / 2 - 0.12]])
    L0 = lage(w, r, s)
    def b(feld, wahl):
        if not zeiten:
            return {}
        return dict(bewegung=weg(zeiten, werte, lambda v: {feld: wahl(lage(*v))}))
    fig = [dict(art='vieleck', punkte=L0['a'], farbe=1, fuellung=0.22, **b('punkte', lambda L: L['a'])),
           dict(art='vieleck', punkte=L0['b'], farbe=3, fuellung=0.22, **b('punkte', lambda L: L['b'])),
           dict(art='vieleck', punkte=L0['c'], farbe=3, fuellung=0.22, **b('punkte', lambda L: L['c'])),
           dict(art='vieleck', punkte=L0['d'], farbe=2, fuellung=0.22, **b('punkte', lambda L: L['d']))]
    farben = [t_farbe, t_farbe, t_farbe, t_farbe, 1, 3, 3, 2]
    for k, t in enumerate(texte or []):
        if t is None:
            continue
        kw = b('bei', lambda L, k=k: [r3(L['t'][k][0]), r3(L['t'][k][1])])
        if k >= 4 and ein:
            kw['ein'] = ein[k - 4]
        fig.append(TX(L0['t'][k][0], L0['t'][k][1], t, farben[k], 34, kursiv=(k < 4 and t.isalpha()), **kw))
    return fig


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiele der Themenseite: 5x + 3 − 2x + 7 = 3x + 10 («Zusammenfassen»); Minusklammer und Faktor («Klammern auflösen»).
CLIP = 'klammern'


def kachelreihe(muster, w, x0, u=0.65):
    """Linke Kante und Breite jeder Kachel einer Reihe wie 'xx111x1' (x = Streifen der Länge w, 1 = Einer)."""
    aus, x = [], x0
    for c in muster:
        b = w if c == 'x' else u
        aus.append((x, b))
        x += b
    return aus


def kacheln(y, sortieren, zeiten_sort, zeiten_w, w0=1.6, w1=2.3, w2=1.2, x0=0.25, h=0.9):
    """Sieben Kacheln 2x + 3 + x + 1. sortieren=True: Die Reihe ordnet sich zu 3x + 4 (xxx1111), dann ändert sich x."""
    gemischt, sortiert = 'xx111x1', 'xxx1111'
    platz = [0, 1, 3, 4, 5, 2, 6]          # Kachel k der gemischten Reihe liegt sortiert an Platz platz[k]
    fig = []
    for k, c in enumerate(gemischt):
        def lage(w, sort, k=k):
            x, b = kachelreihe(sortiert, w, x0)[platz[k]] if sort else kachelreihe(gemischt, w, x0)[k]
            return x, b
        def form(v):
            x, b = lage(*v)
            return {'punkte': pk(x, y, x + b, y + h)}
        def formt(v):
            x, b = lage(*v)
            return {'bei': [r3(x + b / 2), r3(y + h / 2 - 0.13)]}
        zeiten = (zeiten_sort if sortieren else []) + zeiten_w
        werte = ([(w0, True)] if sortieren else []) + [(w1, sortieren), (w2, sortieren)]
        x, b = lage(w0, False)
        fig.append(dict(art='vieleck', punkte=pk(x, y, x + b, y + h), farbe=1 if c == 'x' else 2, fuellung=0.25,
                        bewegung=weg(zeiten, werte, form)))
        fig.append(TX(x + b / 2, y + h / 2 - 0.13, c, 1 if c == 'x' else 2, 30, kursiv=(c == 'x'), bewegung=weg(zeiten, werte, formt)))
    return fig


def streifen_bild():
    """x-Streifen, x²-Quadrat und Einer: Wächst x, ändern sie sich verschieden."""
    def q(w):
        return {'punkte': pk(0.8, 0.8, 0.8 + w, 0.8 + w)}
    def s(w):
        return {'punkte': pk(0.8, 6.4, 0.8 + w, 7.4)}
    Z, Wt = ['@Streifen', '@Streifen+1.6', '@Streifen+2.2', '@Streifen+3.8'], [3.6, 2.2]
    return bild(dict(art='vieleck', punkte=q(2.2)['punkte'], farbe=1, fuellung=0.22, bewegung=weg(Z, Wt, q)),
                dict(art='vieleck', punkte=s(2.2)['punkte'], farbe=1, fuellung=0.22, bewegung=weg(Z, Wt, s)),
                RE(0.8, 8.4, 1.8, 9.4, 2, 0.25),
                TX(3.6, 1.7, 'x²', 1, 40, bewegung=weg(Z, Wt, lambda w: {'bei': [r3(1.4 + w), 1.7]})),
                TX(3.6, 6.75, 'x', 1, 40, kursiv=True, bewegung=weg(Z, Wt, lambda w: {'bei': [r3(1.4 + w), 6.75]})),
                TX(2.4, 8.75, '1', 2, 40), ein='@Ein-0.3')


clip('klammern', 'Terme umformen: zusammenfassen und Klammern auflösen',
     'Gleichartige Glieder als Kacheln, das Minus vor der Klammer am Streifen und der Faktor vor der Klammer als Rechteck: '
     'warum 5x + 3 − 2x + 7 = 3x + 10 ist, 10 − (4 − 1) = 10 − 4 + 1 und 3(x + 2) = 3x + 6.',
     ['Term', 'äquivalent', 'gleichartige Glieder', 'Minusklammer', 'Distributivgesetz'], [
         sz('Gleicher Wert, andere Form',
            'Termumformen heisst: die Form ändern, ohne den Wert zu ändern. Oben liegen zwei x-Streifen, drei Einer, noch ein '
            'x-Streifen und ein Einer. Darunter liegen dieselben Teile. Jetzt werden sie sortiert: drei x-Streifen und vier Einer. '
            'Egal, wie lang x ist: Beide Reihen bleiben gleich lang. Solche Terme heissen äquivalent.',
            f(r'2x + 3 + x + 1', 270, 56, ein='@Oben'),
            f(r'= \fc{3x + 4}', 370, 56, ein='@sortiert+1.8'),
            n('äquivalent:|gleicher Wert für jedes @x@', 500, 'blau', 46, ein='@Solche'),
            bild(*(kacheln(6.6, False, [], ['@Egal', '@Egal+1.6', '@Egal+2.3', '@Egal+3.9'])
                   + kacheln(3.6, True, ['@sortiert-0.4', '@sortiert+1.4'], ['@Egal', '@Egal+1.6', '@Egal+2.3', '@Egal+3.9'])
                   + [TX(0.3, 7.85, '2x + 3 + x + 1', 5, 40, anker='start'),
                      TX(0.3, 4.85, '3x + 4', 3, 40, anker='start', ein='@sortiert+1.8')]), ein=0.3)),
         sz('Nur Gleichartiges',
            'Zusammenfassen darfst du nur gleichartige Glieder: gleiche Variable, gleicher Exponent. Fünf x plus drei minus zwei x '
            'plus sieben: Ordne zuerst, jedes Glied mit seinem Vorzeichen. Dann bleiben drei x und zehn. '
            'Ein x und ein x Quadrat sind nicht gleichartig: Wächst x, ändern sich Streifen und Quadrat verschieden. '
            'Drei x plus zwei x Quadrat bleibt darum so stehen.',
            f(r'5x + 3 - 2x + 7', 250, 52, ein='@Exponent+0.8'),
            op('ordnen', 250, '@Ordne'),
            f(r'= 5x - 2x + 3 + 7', 340, 52, ein='@Ordne+0.8'),
            op('zusammenfassen', 340, '@bleiben-0.6'),
            f(r'= \fc{3x + 10}', 430, 52, ein='@bleiben'),
            f(r'3x + 2x^2', 580, 52, ein='@darum-1.5'),
            n('nicht gleichartig — bleibt so', 670, 'rot', 42, ein='@darum'),
            streifen_bild()),
         sz('Minus vor der Klammer',
            'Steht ein Minus vor der Klammer, kehrt sich jedes Vorzeichen in der Klammer. Warum? Zehn minus, Klammer, vier minus '
            'eins: Wer vier wegnimmt, nimmt eins zu viel weg und muss es wieder dazugeben. Also zehn minus vier plus eins. '
            'Genauso mit x: Aus neun minus, Klammer, vier x minus sechs, wird neun minus vier x plus sechs, also fünfzehn minus vier x.',
            f(r'10 - (4 - 1)', 250, 52, ein='@Warum'),
            f(r'= 10 - 4 \fb{+ 1}', 340, 52, ein='@Also'),
            f(r'9 - (4x - 6)', 480, 52, ein='@Genauso'),
            op('Minusklammer', 480, '@wird-0.6'),
            f(r'= 9 - 4x \fb{+ 6}', 570, 52, ein='@wird'),
            f(r'= \fc{15 - 4x}', 660, 52, ein='@also#2'),
            bild(RE(0.5, 6.2, 5.9, 7.2, 1, 0.22),
                 dict(art='vieleck', punkte=pk(6.8, 6.2, 9.5, 7.2), farbe=2, fuellung=0.3,
                      bewegung=[['@wegnimmt', {}], ['@wegnimmt+1.2', {'punkte': pk(6.8, 3.4, 9.5, 4.4)}]]),
                 dict(art='vieleck', punkte=pk(5.9, 6.2, 6.8, 7.2), farbe=3, fuellung=0.3,
                      bewegung=[['@wegnimmt', {}], ['@wegnimmt+1.2', {'punkte': pk(5.9, 3.4, 6.8, 4.4)}],
                                ['@dazugeben-0.4', {}], ['@dazugeben+0.8', {'punkte': pk(5.9, 6.2, 6.8, 7.2)}]]),
                 TX(5.0, 7.55, '10', 5, 36, aus='@wegnimmt'),
                 TX(7.7, 2.75, '− 4', 2, 36, ein='@wegnimmt+1.2', aus='@dazugeben-0.4'),
                 TX(8.15, 2.75, '− (4 − 1)', 2, 36, ein='@dazugeben+0.8'),
                 TX(6.35, 7.55, '+ 1', 3, 36, ein='@dazugeben+0.8'),
                 TX(3.65, 5.5, '10 − 4 + 1 = 7', 5, 36, ein='@Also'), ein='@Warum')),
         sz('Faktor vor der Klammer',
            'Ein Faktor vor der Klammer multipliziert jedes Glied in der Klammer. Das Rechteck zeigt es: Es ist drei hoch und '
            'x plus zwei breit. Seine Fläche besteht aus zwei Teilen: drei mal x und drei mal zwei. Wird x länger, wächst nur '
            'der linke Teil. Mit einem Minus gilt dasselbe, samt Vorzeichen: Minus zwei mal x und minus zwei mal minus fünf, das gibt plus zehn.',
            f(r'3(x + 2)', 250, 52, ein='@Rechteck'),
            op('jedes Glied', 250, '@Teilen-0.5'),
            f(r'= 3 \cdot x + 3 \cdot 2', 340, 52, ein='@Teilen'),
            f(r'= \fc{3x + 6}', 430, 52, ein='@Teilen+2.4'),
            f(r'-2(x - 5)', 570, 52, ein='@Minus'),
            f(r'= -2x \fb{+ 10}', 660, 52, ein='@gibt'),
            bild(dict(art='vieleck', punkte=pk(1.0, 3.2, 4.0, 6.8), farbe=1, fuellung=0.22,
                      bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'punkte': pk(1.0, 3.2, 1.0 + 1.2 * w, 6.8)})),
                 dict(art='vieleck', punkte=pk(4.0, 3.2, 6.4, 6.8), farbe=2, fuellung=0.25,
                      bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'punkte': pk(1.0 + 1.2 * w, 3.2, 3.4 + 1.2 * w, 6.8)})),
                 TX(0.55, 4.85, '3', 5, 36),
                 TX(2.5, 7.1, 'x', 1, 36, kursiv=True, bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'bei': [r3(1.0 + 0.6 * w), 7.1]})),
                 TX(5.2, 7.1, '2', 2, 36, bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'bei': [r3(2.2 + 1.2 * w), 7.1]})),
                 TX(2.5, 4.85, '3 · x', 1, 36, ein='@Teilen', bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'bei': [r3(1.0 + 0.6 * w), 4.85]})),
                 TX(5.2, 4.85, '3 · 2', 2, 36, ein='@Teilen+1.2', bewegung=weg(['@länger', '@länger+1.6', '@länger+2.4', '@länger+4.0'], [4.2, 2.5], lambda w: {'bei': [r3(2.2 + 1.2 * w), 4.85]})),
                 ein='@Rechteck')),
         MERKE('Zum Mitnehmen: Fass nur gleichartige Glieder zusammen. Plus vor der Klammer: Klammer weglassen. '
               'Minus vor der Klammer: jedes Vorzeichen kehren. Faktor vor der Klammer: mit jedem Glied multiplizieren.',
               'nur gleichartige Glieder zusammenfassen|@+(\\ldots)@: Klammer weglassen|@-(\\ldots)@: jedes Vorzeichen kehren|@a(b + c) = ab + ac@: jedes Glied'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-klammern'
clip('kontrolle-klammern', 'Terme umformen: Kontrollfragen zum Zusammenfassen und zu Klammern',
     'Vier Fragen: gleichartige Glieder, Minus vor der Klammer, Faktor vor der Klammer am Rechteck und die Wertprobe.',
     ['Term', 'gleichartige Glieder', 'Minusklammer', 'Kontrollfragen'], [
         sz('Frage 1',
            'Ordne: Drei x plus vier x gibt sieben x, fünf minus zwei gibt drei. Die Zahlen ohne x bleiben für sich.',
            f(r'3x + 5 + 4x - 2', 280, 56, ein=1.0),
            f(r'= 3x + 4x + 5 - 2', 380, 56, ein='@Ordne'),
            f(r'= \fc{7x + 3}', 480, 56, ein='@gibt#2')),
         sz('Frage 2',
            'Das Minus kehrt jedes Vorzeichen in der Klammer: Aus zwei x wird minus zwei x, aus minus vier wird plus vier. '
            'Zusammengefasst: zehn minus zwei x. Probe mit x gleich eins: Beide Terme ergeben acht.',
            f(r'6 - (2x - 4)', 260, 56, ein=1.0),
            f(r'= 6 - 2x \fb{+ 4}', 360, 56, ein='@wird#2'),
            f(r'= \fc{10 - 2x}', 460, 56, ein='@Zusammengefasst'),
            n('Probe @x = 1@:  @6 - (-2) = 8@  und  @10 - 2 = 8@', 600, 'blau', 42, ein='@Probe')),
         sz('Frage 3',
            'Der linke Teil hat die Fläche vier mal x, der rechte vier mal drei, also zwölf. '
            'Der Faktor multipliziert jedes Glied der Klammer.',
            f(r'4(x + 3)', 280, 56, ein=1.0),
            f(r'= 4 \cdot x + 4 \cdot 3', 380, 56, ein='@linke'),
            f(r'= \fc{4x + 12}', 480, 56, ein='@also'),
            bild(RE(1.2, 3.0, 4.6, 7.0, 1, 0.22), RE(4.6, 3.0, 7.6, 7.0, 2, 0.25),
                 TX(0.75, 4.85, '4', 5, 36), TX(2.9, 7.3, 'x', 1, 36, kursiv=True), TX(6.1, 7.3, '3', 2, 36),
                 TX(2.9, 4.85, '4 · x', 1, 36, ein='@linke+0.3'), TX(6.1, 4.85, '4 · 3 = 12', 2, 36, ein='@rechte'), ein=0.05)),
         sz('Frage 4',
            'Für x gleich eins ergibt der erste Term zwei mal vier, also acht, der zweite zwei plus drei, also fünf. '
            'Ein einziges Gegenbeispiel genügt: Die Terme sind nicht äquivalent. Richtig ist zwei x plus sechs.',
            f(r'2(1 + 3) = 8', 270, 56, ein=1.0),
            f(r'2 \cdot 1 + 3 = 5', 370, 56, ein='@zweite'),
            n('nicht äquivalent', 470, 'rot', 46, ein='@Gegenbeispiel'),
            f(r'2(x + 3) = \fc{2x + 6}', 600, 56, ein='@Richtig')),
         MERKE('Zum Mitnehmen: Nur Gleichartiges zusammenfassen. Das Minus vor der Klammer kehrt jedes Vorzeichen, '
               'der Faktor multipliziert jedes Glied. Und eine Wertprobe deckt Fehler auf.',
               'nur Gleichartiges zusammenfassen|Minusklammer: jedes Vorzeichen kehren|Faktor: mit jedem Glied|Wertprobe deckt Fehler auf'),
     ], [
         wahl('Frage 1', 'Fasse zusammen: 3x + 5 + 4x − 2. Was ist richtig?',
              ['7x + 3', '10x', '7x² + 3'], 0,
              {0: 'Ja.',
               1: '5 und −2 haben kein x. Welche Glieder sind gleichartig?',
               2: 'Beim Addieren bleibt x, wie es ist: x + x gibt 2x, nicht x².'},
              sprich='Fasse zusammen: drei x plus fünf plus vier x minus zwei. Was ist richtig?',
              rueck_sprich={1: 'Fünf und minus zwei haben kein x. Welche Glieder sind gleichartig?',
                            2: 'Beim Addieren bleibt x, wie es ist: x plus x gibt zwei x, nicht x Quadrat.'}),
         wahl('Frage 2', 'Ohne Klammer geschrieben: 6 − (2x − 4) ist …',
              ['6 − 2x + 4', '6 − 2x − 4', '6 + 2x − 4'], 0,
              {0: 'Ja.',
               1: 'Das Minus gilt für die ganze Klammer, auch für −4.',
               2: 'Vor 2x steht in der Klammer ein Plus. Was macht das Minus davor daraus?'},
              sprich='Ohne Klammer geschrieben: sechs minus, Klammer, zwei x minus vier, ist …',
              rueck_sprich={1: 'Das Minus gilt für die ganze Klammer, auch für minus vier.',
                            2: 'Vor zwei x steht in der Klammer ein Plus. Was macht das Minus davor daraus?'}),
         wahl('Frage 3', 'Das Rechteck ist 4 hoch und x + 3 breit. Welcher Term gibt seine Fläche?',
              ['4x + 12', '4x + 3', 'x + 12'], 0,
              {0: 'Ja.',
               1: 'Schau auf den rechten Teil: Er ist 4 hoch und 3 breit.',
               2: 'Der linke Teil ist 4 hoch und x breit. Wie gross ist seine Fläche?'},
              sprich='Das Rechteck ist vier hoch und x plus drei breit. Welcher Term gibt seine Fläche?',
              rueck_sprich={1: 'Schau auf den rechten Teil: Er ist vier hoch und drei breit.',
                            2: 'Der linke Teil ist vier hoch und x breit. Wie gross ist seine Fläche?'}),
         wahl('Frage 4', 'Sind 2(x + 3) und 2x + 3 äquivalent? Prüf mit x = 1.',
              ['Nein: 8 und 5', 'Ja: beide 8', 'Ja: beide 5'], 0,
              {0: 'Ja.',
               1: 'Setz x = 1 in 2x + 3 ein: 2 · 1 + 3.',
               2: 'Setz x = 1 in den ersten Term ein: zuerst die Klammer, 1 + 3 = 4, dann mal 2.'},
              sprich='Sind zwei mal, Klammer, x plus drei, und zwei x plus drei äquivalent? Prüf mit x gleich eins.',
              rueck_sprich={1: 'Setz x gleich eins in zwei x plus drei ein: zwei mal eins plus drei.',
                            2: 'Setz x gleich eins in den ersten Term ein: zuerst die Klammer, eins plus drei ist vier, dann mal zwei.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Beispiele der Themenseite («Binomische Formeln»): (x + 3)², (2x − 5)², (3a + 4)(3a − 4).
CLIP = 'binome'
ZL = ['@gilt-0.3', '@gilt+0.9', '@gilt+1.2', '@gilt+2.4']


def quadrat_ab(a, b, ox=1.2, oy=1.2):
    """Quadrat (a + b)²: a² blau, zwei Rechtecke a·b grün, b² orange — Ecken und Textlagen."""
    return dict(a=pk(ox, oy + b, ox + a, oy + b + a), r=pk(ox + a, oy + b, ox + a + b, oy + b + a), u=pk(ox, oy, ox + a, oy + b),
                q=pk(ox + a, oy, ox + a + b, oy + b),
                t=[[ox + a / 2, oy + a + b + 0.3], [ox + a + b / 2, oy + a + b + 0.3], [ox - 0.42, oy + b + a / 2 - 0.12], [ox - 0.42, oy + b / 2 - 0.12],
                   [ox + a / 2, oy + b + a / 2 - 0.12], [ox + a + b / 2, oy + b + a / 2 - 0.12], [ox + a / 2, oy + b / 2 - 0.12], [ox + a + b / 2, oy + b / 2 - 0.12]])


def binom1_bild():
    a, Z, Wb = 3.5, ['@egal-0.2', '@egal+1.5', '@egal+2.1', '@egal+3.7'], [3.0, 2.0]
    L0 = quadrat_ab(a, 1.5)
    def b(feld, wahl):
        return weg(Z, Wb, lambda bb: {feld: wahl(quadrat_ab(a, bb))})
    fig = [dict(art='vieleck', punkte=L0['a'], farbe=1, fuellung=0.22, bewegung=b('punkte', lambda L: L['a'])),
           dict(art='vieleck', punkte=L0['r'], farbe=3, fuellung=0.25, ein='@Rechtecken-0.4', bewegung=b('punkte', lambda L: L['r'])),
           dict(art='vieleck', punkte=L0['u'], farbe=3, fuellung=0.25, ein='@Rechtecken-0.4', bewegung=b('punkte', lambda L: L['u'])),
           dict(art='vieleck', punkte=L0['q'], farbe=2, fuellung=0.25, bewegung=b('punkte', lambda L: L['q']))]
    for k, (t, fa) in enumerate([('a', 1), ('b', 2), ('a', 1), ('b', 2), ('a²', 1), ('a · b', 3), ('a · b', 3), ('b²', 2)]):
        kw = dict(bewegung=b('bei', lambda L, k=k: [r3(L['t'][k][0]), r3(L['t'][k][1])]))
        if k in (5, 6):
            kw['ein'] = '@Rechtecken-0.4'
        fig.append(TX(L0['t'][k][0], L0['t'][k][1], t, fa, 36, kursiv=k < 4, **kw))
    return bild(*fig, ein='@Bild-0.3')


def binom2_bild():
    """(a − b)²: Vom Quadrat a² gehen zwei Streifen a·b weg; die Ecke b² ist doppelt weggenommen."""
    a, ox, oy, Z, Wb = 5.0, 1.6, 1.6, ['@doppelt-0.6', '@doppelt+1.0', '@doppelt+1.8', '@doppelt+3.2'], [2.2, 1.5]
    def L(b):
        return dict(i=pk(ox, oy + b, ox + a - b, oy + a), r=pk(ox + a - b, oy, ox + a, oy + a), u=pk(ox, oy, ox + a, oy + b),
                    t=[[ox + (a - b) / 2, oy + b + (a - b) / 2 - 0.12], [ox + a - b / 2, oy + a + 0.3], [ox + a + 0.42, oy + b / 2 - 0.12],
                       [ox + a - b / 2, oy + b / 2 - 0.12], [ox + (a - b) / 2, oy + a + 0.3]])
    L0 = L(1.2)
    def b(feld, wahl):
        return weg(Z, Wb, lambda bb: {feld: wahl(L(bb))})
    return bild(RE(ox, oy, ox + a, oy + a, 5, 0.0, dicke=3),
                dict(art='vieleck', punkte=L0['i'], farbe=3, fuellung=0.25, bewegung=b('punkte', lambda q: q['i'])),
                dict(art='vieleck', punkte=L0['r'], farbe=5, fuellung=0.14, ein='@Streifen-0.3', bewegung=b('punkte', lambda q: q['r'])),
                dict(art='vieleck', punkte=L0['u'], farbe=5, fuellung=0.14, ein='@Streifen-0.3', bewegung=b('punkte', lambda q: q['u'])),
                TX(*L0['t'][0], '(a − b)²', 3, 36, bewegung=b('bei', lambda q: [r3(v) for v in q['t'][0]])),
                TX(*L0['t'][1], 'b', 2, 36, kursiv=True, bewegung=b('bei', lambda q: [r3(v) for v in q['t'][1]])),
                TX(*L0['t'][2], 'b', 2, 36, kursiv=True, bewegung=b('bei', lambda q: [r3(v) for v in q['t'][2]])),
                TX(*L0['t'][3], 'b²', 4, 32, ein='@doppelt-0.6', bewegung=b('bei', lambda q: [r3(v) for v in q['t'][3]])),
                TX(*L0['t'][4], 'a − b', 3, 36, kursiv=True, bewegung=b('bei', lambda q: [r3(v) for v in q['t'][4]])),
                TX(ox - 0.42, oy + a / 2 - 0.12, 'a', 5, 36, kursiv=True), ein='@Quadrat#2-0.5')


def binom3_bild():
    """(a + b)(a − b): Der rechte Streifen b·(a − b) wandert nach unten; es entsteht a² ohne die Ecke b²."""
    a, b, ox, oy = 4.4, 1.6, 1.0, 1.4
    A, B = '@Leg-0.2', '@Leg+2.0'
    return bild(RE(ox, oy + b, ox + a, oy + a, 1, 0.22),
                dict(art='vieleck', punkte=[[ox + a, oy + b], [ox + a + b, oy + b], [ox + a + b, oy + a], [ox + a, oy + a]], farbe=3, fuellung=0.28,
                     bewegung=[[A, {}], [B, {'punkte': [[ox, oy + b], [ox, oy], [r3(ox + a - b), oy], [r3(ox + a - b), oy + b]]}]]),
                dict(art='vieleck', punkte=pk(ox + a - b, oy, ox + a, oy + b), farbe=4, fuellung=0.0, gestrichelt=True, dicke=3, ein='@Ecke-0.3'),
                TX(ox + a - b / 2, oy + b / 2 - 0.12, 'b²', 4, 34, ein='@Ecke-0.3'),
                TX(ox + a / 2, oy + a + 0.3, 'a', 1, 36, kursiv=True),
                TX(ox + a + b / 2, oy + a + 0.3, 'b', 3, 36, kursiv=True, aus=A),
                TX(ox - 0.2, oy + b + (a - b) / 2 - 0.12, 'a − b', 5, 34, kursiv=True, anker='end'),
                TX(ox + a / 2, oy + b + (a - b) / 2 - 0.12, 'a · (a − b)', 1, 34),
                TX(ox - 0.42, oy + b / 2 - 0.12, 'b', 3, 36, kursiv=True, ein=B),
                ein='@Rechteck-0.3')


clip('binome', 'Terme umformen: Klammer mal Klammer und binomische Formeln',
     'Jedes mit jedem am Rechteck (x + 2)(x + 3), dann die drei binomischen Formeln als Flächen: warum (a + b)² zwei Rechtecke '
     'a·b enthält, bei (a − b)² die Ecke b² zurückkommt und (a + b)(a − b) ein Quadrat ohne Ecke ist.',
     ['ausmultiplizieren', 'binomische Formeln', 'Flächenmodell', 'doppeltes Produkt'], [
         sz('Jedes mit jedem',
            'Klammer mal Klammer heisst: jedes Glied der ersten Klammer mal jedes Glied der zweiten. Das Rechteck ist x plus zwei hoch '
            'und x plus drei breit. Es zerfällt in vier Teile: x Quadrat, drei x, zwei x und sechs. Zusammengefasst: x Quadrat plus fünf x '
            'plus sechs. Das gilt für jede Länge x.',
            f(r'(x + 2)(x + 3)', 260, 54, ein='@Rechteck'),
            op('jedes mit jedem', 260, '@zerfällt-0.4'),
            f(r'= x^2 + 3x + 2x + 6', 350, 54, ein='@zerfällt+1.0'),
            op('zusammenfassen', 350, '@Zusammengefasst-0.4'),
            f(r'= \fc{x^2 + 5x + 6}', 440, 54, ein='@Zusammengefasst+0.6'),
            bild(*flaeche4(1.2, 1.5, 3.0, 2, 3, texte=['x', '3', 'x', '2', 'x²', '3x', '2x', '6'],
                           ein=['@Teile+0.5', '@Teile+1.6', '@Teile+2.5', '@Teile+3.4'], zeiten=ZL, werte=[(4.2, 2, 3), (3.0, 2, 3)]), ein='@Rechteck-0.3')),
         sz('Quadrat einer Summe',
            'Das Quadrat einer Summe: a plus b, im Quadrat. Im Bild ist das ein Quadrat mit der Seite a plus b. Es besteht aus '
            'a Quadrat, b Quadrat und zwei Rechtecken a mal b. Wer nur a Quadrat plus b Quadrat schreibt, vergisst die beiden '
            'Rechtecke, egal, wie gross b ist. Beispiel: x plus drei, im Quadrat, gibt x Quadrat plus sechs x plus neun.',
            f(r'(a + b)^2 = a^2 + \fc{2ab} + b^2', 260, 54, ein='@besteht'),
            n('nicht @a^2 + b^2@:|die zwei Rechtecke fehlen', 370, 'rot', 44, ein='@vergisst'),
            f(r'(x + 3)^2 = x^2 + \fc{6x} + 9', 560, 54, ein='@Beispiel'),
            binom1_bild()),
         sz('Quadrat einer Differenz',
            'Bei a minus b, im Quadrat, bleibt vom Quadrat a mal a das grüne Quadrat übrig. Weg kommen zwei Streifen a mal b. '
            'Die Ecke b Quadrat wird dabei doppelt weggenommen, also kommt sie einmal wieder dazu. Beispiel: zwei x minus fünf, '
            'im Quadrat. Hier ist a gleich zwei x, und auch die Zwei wird quadriert.',
            f(r'(a - b)^2 = a^2 - 2ab + b^2', 260, 54, ein='@dazu-1.2'),
            f(r'(2x - 5)^2', 400, 54, ein='@Beispiel'),
            f(r'= (2x)^2 - 2 \cdot 2x \cdot 5 + 5^2', 490, 50, ein='@Hier'),
            f(r'= \fc{4x^2 - 20x + 25}', 580, 54, ein='@quadriert'),
            binom2_bild()),
         sz('Plus mal Minus',
            'Plus mal Minus: a plus b, mal a minus b. Das Rechteck ist a plus b breit und a minus b hoch. Leg den rechten Streifen '
            'unten an: Es entsteht das Quadrat a mal a, dem die Ecke b Quadrat fehlt. Also a Quadrat minus b Quadrat, die gemischten '
            'Glieder heben sich auf. Beispiel: drei a plus vier, mal drei a minus vier, gibt neun a Quadrat minus sechzehn.',
            f(r'(a + b)(a - b)', 260, 54, ein=0.4),
            f(r'= \fc{a^2 - b^2}', 350, 54, ein='@Also'),
            f(r'(3a + 4)(3a - 4)', 490, 54, ein='@Beispiel'),
            f(r'= (3a)^2 - 4^2 = \fc{9a^2 - 16}', 580, 54, ein='@gibt'),
            binom3_bild()),
         MERKE('Zum Mitnehmen: Klammer mal Klammer heisst jedes mit jedem. Die drei binomischen Formeln sind Abkürzungen dafür. '
               'Vergiss beim Quadrat nie das doppelte Produkt.',
               '@(a + b)^2 = a^2 + 2ab + b^2@|@(a - b)^2 = a^2 - 2ab + b^2@|@(a + b)(a - b) = a^2 - b^2@|nie das doppelte Produkt vergessen', 46),
         jetzt_du('Erkunde das Flächenmodell|und löse die Aufgaben im Umformer.', 'Jetzt du: Erkunde das Flächenmodell und löse die Aufgaben im Umformer.'),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-binome'
clip('kontrolle-binome', 'Terme umformen: Kontrollfragen zum Ausmultiplizieren',
     'Vier Fragen: Rechteck (x + 1)(x + 4), (x + 4)², (3x − 1)² und die dritte binomische Formel.',
     ['ausmultiplizieren', 'binomische Formeln', 'Kontrollfragen'], [
         sz('Frage 1',
            'Vier Teile: x Quadrat, vier x, einmal x und vier. Zusammen x Quadrat plus fünf x plus vier. '
            'Jedes Glied der einen Klammer mal jedes der anderen.',
            f(r'(x + 1)(x + 4)', 280, 56, ein=1.0),
            f(r'= x^2 + 4x + x + 4', 380, 56, ein='@Teile'),
            f(r'= \fc{x^2 + 5x + 4}', 480, 56, ein='@Zusammen'),
            bild(*flaeche4(1.4, 2.4, 3.2, 1, 4, texte=['x', '4', 'x', '1', 'x²', '4x', 'x', '4'],
                           ein=['@Teile+0.3', '@Teile+1.1', '@Teile+1.9', '@Teile+2.7']), ein=0.05)),
         sz('Frage 2',
            'Erste binomische Formel: x Quadrat, plus das doppelte Produkt zwei mal x mal vier, plus vier im Quadrat. '
            'Das gibt x Quadrat plus acht x plus sechzehn.',
            f(r'(x + 4)^2', 280, 56, ein=1.0),
            f(r'= x^2 + \fc{2 \cdot x \cdot 4} + 4^2', 380, 56, ein='@doppelte'),
            f(r'= \fc{x^2 + 8x + 16}', 480, 56, ein='@gibt')),
         sz('Frage 3',
            'Zweite binomische Formel mit a gleich drei x und b gleich eins. Drei x im Quadrat ist neun x Quadrat, '
            'das doppelte Produkt ist sechs x, und eins im Quadrat ist plus eins.',
            f(r'(3x - 1)^2', 280, 56, ein=1.0),
            f(r'= (3x)^2 - 2 \cdot 3x \cdot 1 + 1^2', 380, 52, ein='@Zweite'),
            f(r'= \fc{9x^2 - 6x + 1}', 480, 56, ein='@doppelte')),
         sz('Frage 4',
            'Das ist die dritte binomische Formel: gleiche Glieder, einmal Plus, einmal Minus. Die gemischten Produkte, '
            'minus fünf x und plus fünf x, heben sich auf. Es bleibt x Quadrat minus fünfundzwanzig.',
            f(r'(x + 5)(x - 5)', 280, 56, ein=1.0),
            f(r'= x^2 \fb{- 5x + 5x} - 25', 380, 56, ein='@gemischten'),
            f(r'= \fc{x^2 - 25}', 480, 56, ein='@bleibt')),
         MERKE('Zum Mitnehmen: Jedes mit jedem. Beim Quadrat einer Klammer gehört das doppelte Produkt dazu, '
               'und bei Plus mal Minus fällt es weg.',
               'jedes mit jedem|Quadrat: @a^2 \\pm 2ab + b^2@|Plus mal Minus: @a^2 - b^2@'),
     ], [
         wahl('Frage 1', 'Das Rechteck ist x + 1 hoch und x + 4 breit. Wie gross ist die ganze Fläche?',
              ['x² + 5x + 4', 'x² + 4', 'x² + 4x + 1'], 0,
              {0: 'Ja.',
               1: 'Das sind nur zwei der vier Teile. Zähl die Teile im Bild.',
               2: 'Der Teil unten rechts ist 1 hoch und 4 breit. Und es gibt zwei Teile mit x.'},
              sprich='Das Rechteck ist x plus eins hoch und x plus vier breit. Wie gross ist die ganze Fläche?',
              rueck_sprich={1: 'Das sind nur zwei der vier Teile. Zähl die Teile im Bild.',
                            2: 'Der Teil unten rechts ist eins hoch und vier breit. Und es gibt zwei Teile mit x.'}),
         wahl('Frage 2', 'Was ist (x + 4)² ausmultipliziert?',
              ['x² + 8x + 16', 'x² + 16', 'x² + 4x + 16'], 0,
              {0: 'Ja.',
               1: 'Probe mit x = 1: 5² = 25, aber 1 + 16 = 17. Was fehlt?',
               2: 'Das mittlere Glied ist das doppelte Produkt: 2 · x · 4.'},
              sprich='Was ist x plus vier, im Quadrat, ausmultipliziert?',
              rueck_sprich={1: 'Probe mit x gleich eins: fünf im Quadrat ist fünfundzwanzig, aber eins plus sechzehn ist siebzehn. Was fehlt?',
                            2: 'Das mittlere Glied ist das doppelte Produkt: zwei mal x mal vier.'}),
         wahl('Frage 3', 'Welcher Term ist gleich (3x − 1)²?',
              ['9x² − 6x + 1', '3x² − 6x + 1', '9x² − 6x − 1'], 0,
              {0: 'Ja.',
               1: 'a ist 3x. Was ist (3x)²?',
               2: 'Das letzte Glied ist b². Welches Vorzeichen hat ein Quadrat?'},
              sprich='Welcher Term ist gleich drei x minus eins, im Quadrat?',
              rueck_sprich={1: 'a ist drei x. Was ist drei x im Quadrat?',
                            2: 'Das letzte Glied ist b Quadrat. Welches Vorzeichen hat ein Quadrat?'}),
         wahl('Frage 4', 'Jemand rechnet (x + 5)(x − 5) = x² − 10x + 25. Was stimmt?',
              ['Richtig ist x² − 25.', 'Die Rechnung stimmt.', 'Richtig ist x² + 25.'], 0,
              {0: 'Ja.',
               1: 'Probe mit x = 0: Links steht 5 · (−5) = −25. Und rechts?',
               2: '5 · (−5) ist negativ.'},
              sprich='Jemand rechnet: x plus fünf, mal x minus fünf, gleich x Quadrat minus zehn x plus fünfundzwanzig. Was stimmt?',
              rueck_sprich={1: 'Probe mit x gleich null: Links steht fünf mal minus fünf, also minus fünfundzwanzig. Und rechts?',
                            2: 'Fünf mal minus fünf ist negativ.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Beispiele der Themenseite («Faktorisieren»): 6x + 9, x² + 6x + 9, x² − 49, x² + 5x + 6, 2x³ − 18x.
CLIP = 'faktorisieren'


def ausklammern_bild():
    A, B = '@zusammenschieben-0.6', '@zusammenschieben+1.0'
    return bild(RE(0.8, 4.0, 3.7, 6.7, 1, 0.22),
                dict(art='vieleck', punkte=pk(5.4, 4.0, 8.1, 6.7), farbe=2, fuellung=0.25, bewegung=[[A, {}], [B, {'punkte': pk(3.7, 4.0, 6.4, 6.7)}]]),
                TX(2.25, 5.22, '6x', 1, 38), TX(6.75, 5.22, '9', 2, 38, bewegung=[[A, {}], [B, {'bei': [5.05, 5.22]}]]),
                TX(0.4, 5.22, '3', 5, 36, ein='@Höhe-0.3'), TX(4.95, 5.22, '3', 5, 36, ein='@Höhe-0.3', aus=A),
                TX(2.25, 7.0, '2x', 1, 36, ein=B), TX(5.05, 7.0, '3', 2, 36, ein=B),
                TX(3.6, 3.2, '3 · (2x + 3)', 3, 38, ein=B), ein='@Bild-0.3')


def binom_rueck_bild():
    """Die vier Teile von x² + 6x + 9 schliessen sich zum Quadrat (x + 3)²."""
    ox, oy, w, d, A, B = 1.5, 1.5, 3.4, 2.25, '@schliessen-0.6', '@schliessen+1.2'
    lage = dict(a=(ox, oy + d, ox + w, oy + d + w), r=(ox + w, oy + d, ox + w + d, oy + d + w), u=(ox, oy, ox + w, oy + d), q=(ox + w, oy, ox + w + d, oy + d))
    off = dict(a=(0, 0.6), r=(1.3, 0.6), u=(0, -0.7), q=(1.3, -0.7))
    txt = dict(a=('x²', 1), r=('3x', 3), u=('3x', 3), q=('9', 2))
    fig = []
    for k, (x0, y0, x1, y1) in lage.items():
        dx, dy = off[k]
        fig.append(dict(art='vieleck', punkte=pk(x0 + dx, y0 + dy, x1 + dx, y1 + dy), farbe=txt[k][1], fuellung=0.22,
                        bewegung=[[A, {}], [B, {'punkte': pk(x0, y0, x1, y1)}]]))
        fig.append(TX((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy - 0.12, txt[k][0], txt[k][1], 36,
                      bewegung=[[A, {}], [B, {'bei': [r3((x0 + x1) / 2), r3((y0 + y1) / 2 - 0.12)]}]]))
    fig += [TX(ox + w / 2, oy + d + w + 0.3, 'x', 1, 36, kursiv=True, ein=B), TX(ox + w + d / 2, oy + d + w + 0.3, '3', 2, 36, ein=B),
            TX(ox - 0.42, oy + d + w / 2 - 0.12, 'x', 1, 36, kursiv=True, ein=B), TX(ox - 0.42, oy + d / 2 - 0.12, '3', 2, 36, ein=B)]
    return bild(*fig, ein='@Dann-0.3')


ZZ = ['@passt#2-0.2', '@passt#2+1.8']
clip('faktorisieren', 'Terme umformen: faktorisieren — aus der Summe ein Produkt',
     'Ausklammern als Zusammenschieben zweier Rechtecke, binomische Formeln rückwärts als Quadrat aus vier Teilen, der '
     'Zweiklammersatz als Suche nach dem passenden Rechteck — und die Reihenfolge an 2x³ − 18x.',
     ['faktorisieren', 'ausklammern', 'Zweiklammersatz', 'binomische Formeln'], [
         sz('Rückwärts',
            'Faktorisieren ist Ausmultiplizieren rückwärts: Aus einer Summe wird ein Produkt. Sechs x plus neun: Beide Glieder '
            'enthalten den Faktor drei. Im Bild haben beide Rechtecke die Höhe drei und lassen sich zu einem Rechteck '
            'zusammenschieben: drei mal, Klammer, zwei x plus drei. Klammere immer den grössten gemeinsamen Faktor aus. '
            'Die Kontrolle: wieder ausmultiplizieren.',
            f(r'6x + 9', 260, 54, ein='@Produkt+0.6'),
            f(r'= \fb{3} \cdot 2x + \fb{3} \cdot 3', 350, 54, ein='@Faktor#2'),
            op('ausklammern', 350, '@zusammenschieben'),
            f(r'= \fc{3(2x + 3)}', 440, 54, ein='@zusammenschieben+1.2'),
            n('Kontrolle: ausmultiplizieren', 570, 'blau', 44, ein='@Kontrolle'),
            ausklammern_bild()),
         sz('Binome rückwärts',
            'Drei Glieder, und das erste und das letzte sind Quadrate? Dann prüf die binomische Formel rückwärts. x Quadrat plus '
            'sechs x plus neun: Neun ist drei im Quadrat, und sechs x ist das doppelte Produkt von x und drei. Die vier Teile '
            'schliessen sich zu einem Quadrat mit der Seite x plus drei. Zwei Glieder mit Minus dazwischen, beides Quadrate: '
            'Das ist die dritte Formel. x Quadrat minus neunundvierzig ist x plus sieben, mal x minus sieben.',
            f(r'x^2 + 6x + 9', 250, 54, ein='@Dann'),
            f(r'= x^2 + 2 \cdot x \cdot 3 + 3^2', 340, 54, ein='@doppelte-2.6'),
            f(r'= \fc{(x + 3)^2}', 430, 54, ein='@schliessen+1.2'),
            f(r'x^2 - 49 = x^2 - 7^2', 580, 54, ein='@dritte'),
            f(r'= \fc{(x + 7)(x - 7)}', 670, 54, ein='@dritte+3.5'),
            binom_rueck_bild()),
         sz('Zweiklammersatz',
            'Passt keine binomische Formel, hilft der Zweiklammersatz. x Quadrat plus fünf x plus sechs soll ein Produkt werden: '
            'x plus r, mal x plus s. Ausmultipliziert heisst das: r plus s gibt fünf, und r mal s gibt sechs. Probier die Teilerpaare '
            'von sechs. Mit eins und sechs ist die Summe sieben, das Rechteck hat zu viele x-Streifen. Mit zwei und drei passt es: '
            'Die Summe ist fünf. Das Ergebnis: x plus zwei, mal x plus drei.',
            f(r'x^2 + 5x + 6 = (x + r)(x + s)', 250, 50, ein='@soll'),
            f(r'r + s = 5, \qquad r \cdot s = 6', 340, 50, ein='@Ausmultipliziert'),
            f(r'\fd{1 + 6 = 7}', 450, 50, ein='@Summe'),
            f(r'\fc{2 + 3 = 5}', 530, 50, ein='@passt#2+1.8'),
            f(r'x^2 + 5x + 6 = \fc{(x + 2)(x + 3)}', 660, 50, ein='@Ergebnis'),
            bild(*(flaeche4(1.0, 1.4, 2.4, 1, 6, u=0.8, texte=['x', None, 'x', None, 'x²', None, None, '6'], zeiten=ZZ, werte=[(2.4, 2, 3)])
                   + [TX(5.8, 3.3, '6x', 3, 36, aus='@passt#2-0.2'), TX(2.2, 1.7, 'x', 3, 34, kursiv=True, aus='@passt#2-0.2'),
                      TX(5.8, 5.6, '1 · 6: zusammen 7 x-Streifen', 4, 34, ein='@Summe', aus='@passt#2-0.2'),
                      TX(4.6, 4.08, '3x', 3, 36, ein='@passt#2+1.8'), TX(2.2, 2.08, '2x', 3, 36, ein='@passt#2+1.8'),
                      TX(4.0, 6.7, '2 · 3: zusammen 5 x-Streifen', 3, 34, ein='@passt#2+1.8')]), ein='@Probier-0.3')),
         sz('Die Reihenfolge',
            'Die Reihenfolge ist immer dieselbe. Zuerst: Gibt es einen gemeinsamen Faktor? Dann ausklammern. Danach: Bei zwei '
            'Gliedern an die Differenz von Quadraten denken, bei drei Gliedern an eine binomische Formel oder den Zweiklammersatz. '
            'Zum Schluss jeden Faktor nochmals anschauen. Im Beispiel klammerst du zwei x aus, und die Klammer zerfällt weiter '
            'in x plus drei, mal x minus drei.',
            f(r'2x^3 - 18x', 260, 54, ein=0.4),
            op('ausklammern', 260, '@klammerst'),
            f(r'= \fb{2x}(x^2 - 9)', 350, 54, ein='@klammerst+0.8'),
            op('3. binomische Formel', 350, '@zerfällt'),
            f(r'= \fc{2x(x + 3)(x - 3)}', 440, 54, ein='@zerfällt+0.8'),
            dict(typ='notiz', text='1. gemeinsamer Faktor? ausklammern|2. zwei Glieder: @a^2 - b^2@|   drei Glieder: binomische Formel,|   sonst Zweiklammersatz|3. jeden Faktor nochmals prüfen',
                 x=1010, y=250, groesse=44, farbe='blau', ein='@Zuerst')),
         MERKE('Zum Mitnehmen: Erst ausklammern, dann binomische Formeln rückwärts oder der Zweiklammersatz. '
               'Fertig bist du, wenn kein Faktor mehr zerfällt. Kontrolliere durch Ausmultiplizieren.',
               '1. grössten gemeinsamen Faktor ausklammern|2. @a^2 - b^2 = (a + b)(a - b)@,  @a^2 \\pm 2ab + b^2 = (a \\pm b)^2@|3. @x^2 + px + q = (x + r)(x + s)@ mit @r + s = p@, @r \\cdot s = q@|Kontrolle: ausmultiplizieren', 42),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-faktorisieren'
clip('kontrolle-faktorisieren', 'Terme umformen: Kontrollfragen zum Faktorisieren',
     'Vier Fragen: grösster gemeinsamer Faktor, Differenz von Quadraten, Zweiklammersatz und «vollständig faktorisiert».',
     ['faktorisieren', 'ausklammern', 'Zweiklammersatz', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zwölf und acht haben den grössten gemeinsamen Teiler vier, und beide Glieder enthalten x. '
            'Ausgeklammert wird also vier x. In der Klammer bleibt drei x minus zwei.',
            f(r'12x^2 - 8x', 280, 56, ein=1.0),
            f(r'= \fb{4x} \cdot 3x - \fb{4x} \cdot 2', 380, 56, ein='@beide'),
            f(r'= \fc{4x(3x - 2)}', 480, 56, ein='@Klammer')),
         sz('Frage 2',
            'Zwei Glieder, Minus dazwischen, beides Quadrate: x Quadrat und neun im Quadrat. '
            'Die dritte binomische Formel rückwärts gibt x plus neun, mal x minus neun.',
            f(r'x^2 - 81 = x^2 - 9^2', 280, 56, ein=1.0),
            f(r'= \fc{(x + 9)(x - 9)}', 380, 56, ein='@dritte')),
         sz('Frage 3',
            'Gesucht sind zwei Zahlen mit Produkt zwölf und Summe sieben. Zwei und sechs geben zusammen acht: Das Rechteck hätte '
            'acht x-Streifen. Mit drei und vier passt es.',
            f(r'r \cdot s = 12, \qquad r + s = 7', 270, 52, ein=1.0),
            f(r'\fd{2 + 6 = 8}', 370, 52, ein='@geben'),
            f(r'\fc{3 + 4 = 7}', 450, 52, ein='@passt-0.4'),
            f(r'x^2 + 7x + 12 = \fc{(x + 3)(x + 4)}', 580, 52, ein='@passt+0.6'),
            bild(*(flaeche4(1.0, 1.4, 2.4, 2, 6, u=0.8, texte=['x', None, 'x', None, 'x²', None, None, '12'],
                            zeiten=['@passt-1.4', '@passt+0.2'], werte=[(2.4, 3, 4)])
                   + [TX(5.8, 4.08, '6x', 3, 36, aus='@passt-1.4'), TX(2.2, 2.08, '2x', 3, 36, aus='@passt-1.4'),
                      TX(5.0, 4.88, '4x', 3, 36, ein='@passt+0.2'), TX(2.2, 2.48, '3x', 3, 36, ein='@passt+0.2')]), ein=1.0)),
         sz('Frage 4',
            'In der Klammer steht eine Differenz von Quadraten: x Quadrat minus zwei im Quadrat. Sie zerfällt in x plus zwei, '
            'mal x minus zwei. Fertig ist erst, wenn kein Faktor mehr zerfällt.',
            f(r'3(x^2 - 4) = 3(x^2 - 2^2)', 280, 56, ein=1.0),
            f(r'= \fc{3(x + 2)(x - 2)}', 380, 56, ein='@zerfällt'),
            n('fertig, wenn kein Faktor mehr zerfällt', 500, 'blau', 44, ein='@Fertig')),
         MERKE('Zum Mitnehmen: Zuerst den grössten gemeinsamen Faktor ausklammern, dann die Klammer weiter zerlegen. '
               'Beim Zweiklammersatz zählen Summe und Produkt.',
               'grössten gemeinsamen Faktor zuerst|zwei Glieder: Differenz von Quadraten|Zweiklammersatz: Summe und Produkt|bis kein Faktor mehr zerfällt'),
     ], [
         wahl('Frage 1', 'Welches ist der grösste gemeinsame Faktor von 12x² − 8x?',
              ['4x', '4', '2x'], 0,
              {0: 'Ja.',
               1: '4 stimmt, aber in beiden Gliedern steckt auch noch x.',
               2: '2x ist ein gemeinsamer Faktor, aber nicht der grösste: 12 und 8 haben einen grösseren gemeinsamen Teiler.'},
              sprich='Welches ist der grösste gemeinsame Faktor von zwölf x Quadrat minus acht x?',
              rueck_sprich={1: 'Vier stimmt, aber in beiden Gliedern steckt auch noch x.',
                            2: 'Zwei x ist ein gemeinsamer Faktor, aber nicht der grösste: Zwölf und acht haben einen grösseren gemeinsamen Teiler.'}),
         wahl('Frage 2', 'Faktorisiere x² − 81.',
              ['(x + 9)(x − 9)', '(x − 9)²', 'x(x − 81)'], 0,
              {0: 'Ja.',
               1: '(x − 9)² hätte ein mittleres Glied −18x.',
               2: '81 enthält kein x, also lässt sich x nicht ausklammern.'},
              sprich='Faktorisiere x Quadrat minus einundachtzig.',
              rueck_sprich={1: 'x minus neun, im Quadrat, hätte ein mittleres Glied: minus achtzehn x.',
                            2: 'Einundachtzig enthält kein x, also lässt sich x nicht ausklammern.'}),
         wahl('Frage 3', 'x² + 7x + 12 = (x + r)(x + s). Welche Zahlen sind r und s?',
              ['3 und 4', '2 und 6', '1 und 12'], 0,
              {0: 'Ja.',
               1: 'Das Produkt stimmt. Aber die Summe 2 + 6 ist 8, nicht 7.',
               2: 'Das Produkt stimmt. Aber die Summe 1 + 12 ist 13, nicht 7.'},
              sprich='x Quadrat plus sieben x plus zwölf soll x plus r, mal x plus s sein. Welche Zahlen sind r und s?',
              rueck_sprich={1: 'Das Produkt stimmt. Aber die Summe zwei plus sechs ist acht, nicht sieben.',
                            2: 'Das Produkt stimmt. Aber die Summe eins plus zwölf ist dreizehn, nicht sieben.'}),
         wahl('Frage 4', 'Ist 3(x² − 4) vollständig faktorisiert?',
              ['Nein: 3(x + 2)(x − 2)', 'Ja, mehr geht nicht.', 'Nein: 3(x − 2)²'], 0,
              {0: 'Ja.',
               1: 'Schau die Klammer an: zwei Glieder, Minus dazwischen, beides Quadrate.',
               2: '(x − 2)² wäre x² − 4x + 4. In der Klammer steht x² − 4.'},
              sprich='Ist drei mal, Klammer, x Quadrat minus vier, vollständig faktorisiert?',
              rueck_sprich={1: 'Schau die Klammer an: zwei Glieder, Minus dazwischen, beides Quadrate.',
                            2: 'x minus zwei, im Quadrat, wäre x Quadrat minus vier x plus vier. In der Klammer steht x Quadrat minus vier.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Beispiel der Themenseite («Kürzen»): (x² − 9)/(x² + 6x + 9) = (x − 3)/(x + 3). Fehlerbeispiel hier: (x + 6)/(x + 2).
CLIP = 'bruchterme'


def zx(v):
    """Lage der Zahl v auf dem Zahlenstrahl (−5 … 5) im Fenster."""
    return r3(5 + 0.85 * v)


def zahlenstrahl(y=5.0, loecher=(), ein_loch=None, laeufer=None, texte=()):
    fig = [ST((0.4, y), (9.6, y), 5, 3)]
    for v in range(-5, 6):
        fig.append(ST((zx(v), y - 0.15), (zx(v), y + 0.15), 5, 3))
        fig.append(TX(zx(v), y - 0.7, str(v).replace('-', '−'), 5, 30))
    if laeufer:
        t0, t1 = laeufer
        fig.append(dict(art='kreis', m=[zx(-5), y], r=0.16, farbe=1, fuellung=0.9, ein=t0 + '-0.6',
                        bewegung=[[t0, {}], [t1, {'m': [zx(5), y]}]]))
    for v in loecher:
        fig.append(dict(art='kreis', m=[zx(v), y], r=0.24, farbe=4, fuellung=0.0, dicke=5, ein=ein_loch))
    return fig + list(texte)


def balken_bild():
    """Zähler x + 6 und Nenner x + 2 als Balken; x wächst von 0 über 2 auf 6 — das Verhältnis ändert sich."""
    u, x0 = 0.62, 0.6
    Z = ['@Wächst-0.2', '@Wächst+1.6', '@bei#3', '@bei#3+1.4']
    Wx = [2, 6]
    def xt(y):
        return dict(art='vieleck', punkte=pk(x0, y, x0 + 0.02, y + 0.9), farbe=1, fuellung=0.25,
                    bewegung=weg(Z, Wx, lambda x: {'punkte': pk(x0, y, x0 + x * u, y + 0.9)}))
    def zt(y, k, farbe=2):
        return dict(art='vieleck', punkte=pk(x0, y, x0 + k * u, y + 0.9), farbe=farbe, fuellung=0.25,
                    bewegung=weg(Z, Wx, lambda x: {'punkte': pk(x0 + x * u, y, x0 + (x + k) * u, y + 0.9)}))
    return bild(xt(6.4), zt(6.4, 6), xt(4.0), zt(4.0, 2),
                TX(x0, 7.6, 'Zähler  x + 6', 5, 34, anker='start'), TX(x0, 3.3, 'Nenner  x + 2', 5, 34, anker='start'),
                TX(x0, 1.9, 'x = 0:   6 : 2 = 3', 5, 38, anker='start', ein='@Verhältnis-1.2', aus='@Wächst+0.6'),
                TX(x0, 1.9, 'x = 2:   8 : 4 = 2', 5, 38, anker='start', ein='@bei#2-0.3', aus='@bei#3-0.1'),
                TX(x0, 1.9, 'x = 6:   12 : 8 = 1.5', 5, 38, anker='start', ein='@bei#3+1.4'), ein='@Balken-0.3')


clip('bruchterme', 'Terme umformen: Bruchterme — Definitionsmenge und Kürzen',
     'Wo ein Bruchterm nicht definiert ist (x wandert über den Zahlenstrahl), warum man erst faktorisiert und dann nur '
     'Faktoren kürzt, und wie Bruchterme multipliziert und dividiert werden.',
     ['Bruchterm', 'Definitionsmenge', 'kürzen', 'Kehrwert'], [
         sz('Der Nenner darf nicht null sein',
            'Ein Bruchterm hat die Variable im Nenner. Durch null darf man nicht teilen, also darf der Nenner nicht null werden. '
            'Im Beispiel ist der Nenner x Quadrat minus neun. Faktorisiert: x plus drei, mal x minus drei. Er wird null bei minus drei '
            'und bei drei. Lass x über den Zahlenstrahl wandern: Überall hat der Term einen Wert, nur an diesen beiden Stellen nicht. '
            'Die Definitionsmenge D enthält alle reellen Zahlen ausser minus drei und drei.',
            f(r'\dfrac{x + 1}{x^2 - 9}', 270, 54, ein='@Beispiel-0.4'),
            f(r'= \dfrac{x + 1}{(x + 3)(x - 3)}', 420, 54, ein='@Faktorisiert'),
            f(r'D = \mathbb{R} \setminus \{-3;\, 3\}', 580, 54, ein='@Definitionsmenge'),
            bild(*zahlenstrahl(5.0, (-3, 3), '@Er', ('@wandern', '@wandern+5.2'),
                               [TX(zx(-3), 6.0, 'Nenner = 0', 4, 32, ein='@Er'), TX(zx(3), 6.0, 'Nenner = 0', 4, 32, ein='@Er'),
                                TX(5.0, 3.2, 'nicht definiert bei −3 und 3', 4, 36, ein='@Stellen-0.4')]), ein='@Faktorisiert')),
         sz('Kürzen heisst Faktoren streichen',
            'Kürzen heisst: Zähler und Nenner durch denselben Faktor teilen. Bei Zahlen: Sechs Neuntel ist zwei mal drei durch drei '
            'mal drei, der gemeinsame Faktor drei fällt weg. Bei Termen genauso, aber zuerst faktorisieren: Der Zähler ist x plus drei, '
            'mal x minus drei, der Nenner ist x plus drei im Quadrat. Ein Faktor x plus drei fällt weg. Die Definitionsmenge '
            'bestimmst du vorher, am ursprünglichen Term.',
            f(r'\dfrac{6}{9} = \dfrac{2 \cdot \fb{3}}{3 \cdot \fb{3}} = \fc{\dfrac{2}{3}}', 270, 52, ein='@Zahlen'),
            f(r'\dfrac{x^2 - 9}{x^2 + 6x + 9} = \dfrac{\fb{(x + 3)}(x - 3)}{\fb{(x + 3)}(x + 3)}', 440, 52, ein='@Termen'),
            f(r'= \fc{\dfrac{x - 3}{x + 3}}', 600, 52, ein='@fällt#2'),
            n('@D = \\mathbb{R} \\setminus \\{-3\\}@ — am ursprünglichen Term', 740, 'blau', 42, ein='@Definitionsmenge')),
         sz('Nicht aus Summen',
            'Der häufigste Fehler: aus Summen kürzen. x plus sechs, durch x plus zwei, ist nicht drei. Schau auf die Balken: oben '
            'der Zähler, unten der Nenner. Für x gleich null ist das Verhältnis drei. Wächst x, werden beide Balken länger, und das '
            'Verhältnis sinkt: Bei x gleich zwei ist es zwei, bei x gleich sechs nur noch eins Komma fünf. x ist hier ein Summand, '
            'kein Faktor. Kürzen darfst du nur Faktoren.',
            f(r'\dfrac{x + 6}{x + 2} \;\fd{\neq\; 3}', 290, 54, ein='@durch'),
            n('@x@ und die Zahlen sind Summanden,|keine Faktoren.', 450, 'rot', 44, ein='@Summand'),
            n('Kürzen: nur Faktoren.', 590, 'blau', 46, ein='@Kürzen#2'),
            balken_bild()),
         sz('Mal und durch',
            'Multiplizieren: Zähler mal Zähler, Nenner mal Nenner. Vorher faktorisieren und kürzen. Im Beispiel zerfällt x Quadrat '
            'minus eins in x plus eins, mal x minus eins. Dann fallen x und x plus eins weg, und es bleibt x minus eins, durch zwei. '
            'Dividieren heisst: mit dem Kehrwert des zweiten Bruchs multiplizieren.',
            f(r'\dfrac{x}{x + 1} \cdot \dfrac{x^2 - 1}{2x}', 260, 52, ein='@Vorher'),
            n('@D = \\mathbb{R} \\setminus \\{-1;\\, 0\\}@', 250, 'blau', 42, ein='@Vorher+0.6', x=LX + 520),
            f(r'= \dfrac{\fb{x} \cdot \fb{(x + 1)}(x - 1)}{\fb{(x + 1)} \cdot 2\fb{x}}', 410, 52, ein='@zerfällt'),
            f(r'= \fc{\dfrac{x - 1}{2}}', 560, 52, ein='@bleibt'),
            f(r'\dfrac{a}{b} : \dfrac{c}{d} = \dfrac{a}{b} \cdot \fb{\dfrac{d}{c}}', 720, 52, ein='@Kehrwert')),
         MERKE('Zum Mitnehmen: Bestimme zuerst die Definitionsmenge. Faktorisiere Zähler und Nenner, kürze nur Faktoren. '
               'Beim Dividieren mit dem Kehrwert multiplizieren.',
               '1. @D@ am ursprünglichen Term: Nenner @\\neq 0@|2. faktorisieren|3. gemeinsame Faktoren kürzen, nie Summanden|durch einen Bruch: mal Kehrwert'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-bruchterme'
clip('kontrolle-bruchterme', 'Terme umformen: Kontrollfragen zu Definitionsmenge und Kürzen',
     'Vier Fragen: ausgeschlossene Zahlen am Zahlenstrahl, kürzen nach dem Faktorisieren, Summen nicht kürzen und durch einen Bruch teilen.',
     ['Bruchterm', 'Definitionsmenge', 'kürzen', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Nenner x Quadrat minus vier ist x plus zwei, mal x minus zwei. Er wird null bei minus zwei und bei zwei. '
            'Diese beiden Zahlen sind ausgeschlossen.',
            f(r'x^2 - 4 = (x + 2)(x - 2)', 290, 54, ein=1.0),
            f(r'D = \mathbb{R} \setminus \{-2;\, 2\}', 400, 54, ein='@ausgeschlossen-1.0'),
            bild(*zahlenstrahl(5.0, (-2, 2), '@Er'), ein=0.05)),
         sz('Frage 2',
            'Zähler: x plus zwei, mal x minus zwei. Nenner: x mal, Klammer, x plus zwei. Der gemeinsame Faktor x plus zwei fällt weg, '
            'es bleibt x minus zwei, durch x.',
            f(r'\dfrac{x^2 - 4}{x^2 + 2x} = \dfrac{\fb{(x + 2)}(x - 2)}{x\fb{(x + 2)}}', 300, 54, ein=1.0),
            f(r'= \fc{\dfrac{x - 2}{x}}', 470, 54, ein='@bleibt')),
         sz('Frage 3',
            'x plus acht und x plus vier sind Summen. x und die Zahlen sind Summanden, keine Faktoren. Probe: Für x gleich vier '
            'ergibt der Bruch zwölf Achtel, also eins Komma fünf, nicht zwei. Der Bruch bleibt, wie er ist.',
            f(r'\dfrac{x + 8}{x + 4}', 290, 54, ein=1.0),
            n('kein gemeinsamer Faktor', 430, 'rot', 46, ein='@keine'),
            f(r'x = 4: \quad \dfrac{12}{8} = 1.5 \neq 2', 540, 52, ein='@Probe')),
         sz('Frage 4',
            'Dividieren heisst mit dem Kehrwert multiplizieren: x Drittel mal sechs durch x Quadrat. '
            'Kürze x und drei: Es bleibt zwei durch x.',
            f(r'\dfrac{x}{3} : \dfrac{x^2}{6}', 280, 54, ein=1.0),
            f(r'= \dfrac{x}{3} \cdot \fb{\dfrac{6}{x^2}}', 430, 54, ein='@Kehrwert'),
            f(r'= \fc{\dfrac{2}{x}}', 580, 54, ein='@bleibt')),
         MERKE('Zum Mitnehmen: Ausgeschlossen ist jede Zahl, die einen Nenner null macht. Gekürzt werden nur Faktoren. '
               'Geteilt wird mit dem Kehrwert.',
               'Nenner @= 0@: ausgeschlossen|kürzen: nur Faktoren|teilen: mal Kehrwert'),
     ], [
         wahl('Frage 1', 'Welche Zahlen darfst du in 5/(x² − 4) nicht einsetzen?',
              ['−2 und 2', 'nur 2', '−4 und 4'], 0,
              {0: 'Ja.',
               1: '2 stimmt. Prüf auch −2: (−2)² − 4.',
               2: 'Setz 4 ein: 16 − 4 = 12, der Nenner ist nicht null.'},
              sprich='Welche Zahlen darfst du in fünf durch, Klammer, x Quadrat minus vier, nicht einsetzen?',
              rueck_sprich={1: 'Zwei stimmt. Prüf auch minus zwei: minus zwei im Quadrat, minus vier.',
                            2: 'Setz vier ein: sechzehn minus vier ist zwölf, der Nenner ist nicht null.'}),
         wahl('Frage 2', 'Kürze (x² − 4)/(x² + 2x) vollständig.',
              ['(x − 2)/x', '−2/x', '(x − 2)/(x + 2)'], 0,
              {0: 'Ja.',
               1: 'Aus Summen kürzt man nicht. Faktorisiere zuerst Zähler und Nenner.',
               2: 'Der Nenner ist x(x + 2). Welcher Faktor steht auch im Zähler?'},
              sprich='Kürze x Quadrat minus vier, durch x Quadrat plus zwei x, vollständig.',
              rueck_sprich={1: 'Aus Summen kürzt man nicht. Faktorisiere zuerst Zähler und Nenner.',
                            2: 'Der Nenner ist x mal, Klammer, x plus zwei. Welcher Faktor steht auch im Zähler?'}),
         wahl('Frage 3', 'Darf man in (x + 8)/(x + 4) kürzen?',
              ['Nein, es gibt keinen gemeinsamen Faktor.', 'Ja, das gibt 2.', 'Ja, das gibt (x + 2)/(x + 1).'], 0,
              {0: 'Ja.',
               1: 'Probe mit x = 0: 8/4 = 2. Und mit x = 4: 12/8. Bleibt es bei 2?',
               2: 'Durch 4 teilen müsste man jedes Glied, auch x.'},
              sprich='Darf man in x plus acht, durch x plus vier, kürzen?',
              rueck_sprich={1: 'Probe mit x gleich null: acht Viertel ist zwei. Und mit x gleich vier: zwölf Achtel. Bleibt es bei zwei?',
                            2: 'Durch vier teilen müsste man jedes Glied, auch x.'}),
         wahl('Frage 4', 'Rechne (x/3) : (x²/6).',
              ['2/x', 'x³/18', 'x/2'], 0,
              {0: 'Ja.',
               1: 'Das ist das Produkt der beiden Brüche. Beim Dividieren nimmst du den Kehrwert des zweiten.',
               2: 'Der Kehrwert des zweiten Bruchs ist 6/x². Dann kürzen: x gegen x², 3 gegen 6.'},
              sprich='Rechne x Drittel, geteilt durch x Quadrat Sechstel.',
              rueck_sprich={1: 'Das ist das Produkt der beiden Brüche. Beim Dividieren nimmst du den Kehrwert des zweiten.',
                            2: 'Der Kehrwert des zweiten Bruchs ist sechs durch x Quadrat. Dann kürzen: x gegen x Quadrat, drei gegen sechs.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Beispiele der Themenseite («Strichoperationen»): 3/(x − 2) + 2/(x + 2) und 2x/(x² − 4) − 1/(x − 2) = 1/(x + 2).
CLIP = 'hauptnenner'


def streifen(y, teile, anteil, farbe, x0=1.0, L=8.0, feiner=None, ein_feiner=None, name=None):
    """Bruchstreifen der Länge L: in «teile» Stücke geteilt, «anteil» davon gefärbt; «feiner» teilt später weiter."""
    fig = [RE(x0, y, x0 + L, y + 1.0, 5, 0.0, dicke=3), RE(x0, y, x0 + L * anteil / teile, y + 1.0, farbe, 0.3)]
    for k in range(1, teile):
        fig.append(ST((x0 + L * k / teile, y), (x0 + L * k / teile, y + 1.0), 5, 3))
    for k in range(1, feiner or 0):
        if (k * teile) % feiner:
            fig.append(ST((x0 + L * k / feiner, y), (x0 + L * k / feiner, y + 1.0), 5, 2, gestrichelt=True, ein=ein_feiner))
    if name:
        fig.append(TX(x0 - 0.2, y + 0.38, name, farbe, 36, anker='end'))
    return fig


def halb_drittel_bild():
    A, B = '@aneinanderlegen-0.8', '@aneinanderlegen+1.0'
    return bild(*(streifen(7.6, 2, 1, 1, feiner=6, ein_feiner='@Sechstel-0.3', name='1/2') + streifen(5.2, 3, 1, 2, feiner=6, ein_feiner='@Sechstel-0.3', name='1/3')
                  + [RE(1.0, 1.6, 9.0, 2.6, 5, 0.0, dicke=3, ein=A)]
                  + [ST((1.0 + 8.0 * k / 6, 1.6), (1.0 + 8.0 * k / 6, 2.6), 5, 2, gestrichelt=True, ein=A) for k in range(1, 6)]
                  + [dict(art='vieleck', punkte=pk(1.0, 7.6, 5.0, 8.6), farbe=1, fuellung=0.3, ein=A, bewegung=[[A, {}], [B, {'punkte': pk(1.0, 1.6, 5.0, 2.6)}]]),
                     dict(art='vieleck', punkte=pk(1.0, 5.2, 3.667, 6.2), farbe=2, fuellung=0.3, ein=A, bewegung=[[A, {}], [B, {'punkte': pk(5.0, 1.6, 7.667, 2.6)}]]),
                     TX(3.0, 6.95, '= 3/6', 1, 34, ein='@Sechstel+1.0'), TX(2.33, 4.55, '= 2/6', 2, 34, ein='@Sechstel+2.6'),
                     TX(4.33, 0.95, '3/6 + 2/6 = 5/6', 3, 38, ein=B)]), ein='@Halbe-0.5')


clip('hauptnenner', 'Terme umformen: Bruchterme addieren — der Hauptnenner',
     'Vom Streifenbild ½ + ⅓ zum Hauptnenner bei Bruchtermen: erweitern, auf einen Bruchstrich, zusammenfassen, kürzen — '
     'und warum das Minus vor einem Bruch den ganzen Zähler trifft.',
     ['Bruchterm', 'Hauptnenner', 'erweitern', 'addieren', 'subtrahieren'], [
         sz('Gleiche Nenner',
            'Brüche addierst du nur mit gleichen Nennern. Ein Halb plus ein Drittel: Halbe und Drittel passen nicht zusammen. '
            'Teil beide Streifen in Sechstel: Ein Halb sind drei Sechstel, ein Drittel sind zwei Sechstel. Jetzt lassen sich die '
            'Stücke aneinanderlegen: fünf Sechstel. Der Hauptnenner sechs ist das kleinste gemeinsame Vielfache von zwei und drei.',
            f(r'\dfrac{1}{2} + \dfrac{1}{3}', 270, 54, ein='@Halb'),
            op('erweitern', 250, '@Sechstel'),
            f(r'= \dfrac{3}{6} + \dfrac{2}{6}', 420, 54, ein='@Sechstel+1.0'),
            f(r'= \fc{\dfrac{5}{6}}', 570, 54, ein='@aneinanderlegen+1.0'),
            n('Hauptnenner: kleinstes gemeinsames|Vielfaches der Nenner', 720, 'blau', 42, ein='@Hauptnenner'),
            halb_drittel_bild()),
         sz('Hauptnenner bei Termen',
            'Bei Bruchtermen geht es genauso. Die beiden Nenner, x minus zwei und x plus zwei, haben keinen gemeinsamen Faktor. '
            'Dann ist der Hauptnenner ihr Produkt. Erweitere den ersten Bruch mit x plus zwei, den zweiten mit x minus zwei. '
            'Jetzt kommt alles auf einen Bruchstrich. Ausmultipliziert und zusammengefasst steht im Zähler fünf x plus zwei.',
            f(r'\dfrac{3}{x - 2} + \dfrac{2}{x + 2}', 250, 50, ein='@genauso-0.5'),
            op('erweitern', 250, '@Erweitere'),
            f(r'= \dfrac{3\fb{(x + 2)}}{(x - 2)\fb{(x + 2)}} + \dfrac{2\fb{(x - 2)}}{(x + 2)\fb{(x - 2)}}', 390, 46, ein='@Erweitere+0.6'),
            f(r'= \dfrac{3(x + 2) + 2(x - 2)}{(x - 2)(x + 2)}', 540, 50, ein='@Bruchstrich-0.6'),
            f(r'= \fc{\dfrac{5x + 2}{(x - 2)(x + 2)}}', 690, 50, ein='@Zähler')),
         sz('Minus vor dem Bruch',
            'Vorsicht beim Subtrahieren. Faktorisiere zuerst: x Quadrat minus vier ist x plus zwei, mal x minus zwei. Das ist schon '
            'der Hauptnenner. Nur der zweite Bruch wird erweitert, mit x plus zwei. Auf einem Bruchstrich gilt das Minus für den '
            'ganzen zweiten Zähler: Er kommt in eine Klammer. Im Zähler bleibt x minus zwei. Und jetzt lässt sich kürzen.',
            f(r'\dfrac{2x}{x^2 - 4} - \dfrac{1}{x - 2}', 250, 50, ein=0.4),
            f(r'= \dfrac{2x}{(x + 2)(x - 2)} - \dfrac{1 \cdot \fb{(x + 2)}}{(x - 2)\fb{(x + 2)}}', 390, 46, ein='@Nur'),
            f(r'= \dfrac{2x - \fb{(x + 2)}}{(x + 2)(x - 2)}', 540, 46, ein='@Bruchstrich'),
            f(r'= \dfrac{x - 2}{(x + 2)(x - 2)}', 540, 46, ein='@bleibt', x=LX + 420),
            f(r'= \fc{\dfrac{1}{x + 2}}', 690, 50, ein='@kürzen')),
         sz('Die Probe',
            'Mach die Probe mit einer Zahl aus der Definitionsmenge, zum Beispiel mit x gleich drei. Links: sechs Fünftel minus eins, '
            'das ist ein Fünftel. Rechts: eins durch drei plus zwei, auch ein Fünftel. Eine Probe beweist nichts, '
            'aber sie findet fast jeden Fehler.',
            f(r'x = 3:', 260, 52, ein='@Beispiel'),
            f(r'\dfrac{2 \cdot 3}{3^2 - 4} - \dfrac{1}{3 - 2} = \dfrac{6}{5} - 1 = \dfrac{1}{5}', 380, 50, ein='@Links'),
            f(r'\dfrac{1}{3 + 2} = \dfrac{1}{5} \;\checkmark', 540, 50, ein='@Rechts'),
            n('Die Probe findet Fehler,|sie beweist nichts.', 680, 'blau', 44, ein='@beweist')),
         MERKE('Zum Mitnehmen: Nenner faktorisieren, Hauptnenner bilden, jeden Bruch mit dem fehlenden Faktor erweitern. '
               'Dann die Zähler auf einen Bruchstrich, jeden in einer Klammer, zusammenfassen und kürzen.',
               '1. Nenner faktorisieren|2. Hauptnenner: jeder Faktor so oft wie nötig|3. erweitern mit dem fehlenden Faktor|4. Zähler in Klammern auf einen Bruchstrich|5. zusammenfassen, kürzen'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-hauptnenner'
clip('kontrolle-hauptnenner', 'Terme umformen: Kontrollfragen zum Addieren von Bruchtermen',
     'Vier Fragen: ¼ + ⅙ am Streifen, Hauptnenner ohne und mit gemeinsamem Faktor, das Minus vor dem zweiten Zähler.',
     ['Bruchterm', 'Hauptnenner', 'erweitern', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Hauptnenner ist zwölf, das kleinste gemeinsame Vielfache von vier und sechs. Ein Viertel sind drei Zwölftel, '
            'ein Sechstel sind zwei Zwölftel. Zusammen fünf Zwölftel.',
            f(r'\dfrac{1}{4} + \dfrac{1}{6} = \dfrac{3}{12} + \dfrac{2}{12}', 300, 54, ein=1.0),
            f(r'= \fc{\dfrac{5}{12}}', 460, 54, ein='@Zusammen'),
            bild(*(streifen(7.0, 4, 1, 1, feiner=12, ein_feiner='@Hauptnenner+1.0', name='1/4') + streifen(4.4, 6, 1, 2, feiner=12, ein_feiner='@Hauptnenner+1.0', name='1/6')
                   + [TX(2.0, 6.35, '= 3/12', 1, 34, ein='@Viertel'), TX(1.67, 3.75, '= 2/12', 2, 34, ein='@Sechstel')]), ein=0.05)),
         sz('Frage 2',
            'Die beiden Nenner haben keinen gemeinsamen Faktor. Dann ist der Hauptnenner ihr Produkt: x plus eins, mal x minus drei. '
            'Lass ihn als Produkt stehen.',
            f(r'\dfrac{1}{x + 1} \quad \dfrac{1}{x - 3}', 290, 54, ein=1.0),
            f(r'\text{Hauptnenner: } \fc{(x + 1)(x - 3)}', 450, 52, ein='@Produkt')),
         sz('Frage 3',
            'Faktorisiere zuerst: x Quadrat minus neun ist x plus drei, mal x minus drei. Darin steckt x minus drei schon. '
            'Der Hauptnenner ist also x plus drei, mal x minus drei, und nur der zweite Bruch wird erweitert.',
            f(r'\dfrac{2}{x^2 - 9} \quad \dfrac{1}{x - 3}', 270, 54, ein=1.0),
            f(r'x^2 - 9 = (x + 3)\fb{(x - 3)}', 420, 54, ein='@Faktorisiere+0.6'),
            f(r'\text{Hauptnenner: } \fc{(x + 3)(x - 3)}', 520, 52, ein='@Hauptnenner'),
            n('nur der zweite Bruch wird erweitert', 630, 'blau', 44, ein='@nur')),
         sz('Frage 4',
            'Erweitert steht im Zähler: fünf mal, Klammer, x minus eins, minus zwei mal, Klammer, x plus eins. Das Minus gilt für '
            'die ganze zweite Klammer. Ausmultipliziert: fünf x minus fünf minus zwei x minus zwei. Zusammengefasst: drei x minus sieben.',
            f(r'\dfrac{5}{x + 1} - \dfrac{2}{x - 1}', 270, 54, ein=1.0),
            f(r'5(x - 1) \fb{-\, 2(x + 1)}', 420, 54, ein='@Erweitert+0.4'),
            f(r'= 5x - 5 \fb{- 2x - 2}', 520, 54, ein='@Ausmultipliziert'),
            f(r'= \fc{3x - 7}', 620, 54, ein='@Zusammengefasst')),
         MERKE('Zum Mitnehmen: Der Hauptnenner enthält jeden Faktor so oft wie nötig, nicht öfter. Beim Erweitern wächst auch '
               'der Zähler, und ein Minus trifft den ganzen Zähler.',
               'Hauptnenner: jeder Faktor so oft wie nötig|erweitern: Zähler und Nenner|Minus: ganzer Zähler in Klammern'),
     ], [
         wahl('Frage 1', '1/4 + 1/6: Wie viel ist das?',
              ['5/12', '2/10', '2/24'], 0,
              {0: 'Ja.',
               1: 'Zähler plus Zähler und Nenner plus Nenner: Schau im Bild, ob das stimmen kann. 2/10 ist weniger als 1/4.',
               2: 'Der Nenner 24 geht, aber dann werden auch die Zähler erweitert: 6/24 + 4/24.'},
              sprich='Ein Viertel plus ein Sechstel: Wie viel ist das?',
              rueck_sprich={1: 'Zähler plus Zähler und Nenner plus Nenner: Schau im Bild, ob das stimmen kann. Zwei Zehntel ist weniger als ein Viertel.',
                            2: 'Der Nenner vierundzwanzig geht, aber dann werden auch die Zähler erweitert: sechs Vierundzwanzigstel plus vier Vierundzwanzigstel.'}),
         wahl('Frage 2', 'Welches ist der Hauptnenner von 1/(x + 1) und 1/(x − 3)?',
              ['(x + 1)(x − 3)', '2x − 2', 'x² − 3'], 0,
              {0: 'Ja.',
               1: 'Das ist die Summe der Nenner. Gesucht ist ein gemeinsames Vielfaches.',
               2: 'Multiplizier (x + 1)(x − 3) aus: Das gibt x² − 2x − 3.'},
              sprich='Welches ist der Hauptnenner von eins durch x plus eins und eins durch x minus drei?',
              rueck_sprich={1: 'Das ist die Summe der Nenner. Gesucht ist ein gemeinsames Vielfaches.',
                            2: 'Multiplizier x plus eins, mal x minus drei, aus: Das gibt x Quadrat minus zwei x minus drei.'}),
         wahl('Frage 3', 'Was ist der Hauptnenner von 2/(x² − 9) und 1/(x − 3)?',
              ['(x + 3)(x − 3)', '(x² − 9)(x − 3)', 'x − 3'], 0,
              {0: 'Ja.',
               1: 'Das ist ein gemeinsamer Nenner, aber nicht der kleinste: x − 3 steckt schon in x² − 9.',
               2: 'x² − 9 muss im Hauptnenner aufgehen. Faktorisiere es.'},
              sprich='Was ist der Hauptnenner von zwei durch, Klammer, x Quadrat minus neun, und eins durch x minus drei?',
              rueck_sprich={1: 'Das ist ein gemeinsamer Nenner, aber nicht der kleinste: x minus drei steckt schon in x Quadrat minus neun.',
                            2: 'x Quadrat minus neun muss im Hauptnenner aufgehen. Faktorisiere es.'}),
         wahl('Frage 4', '5/(x + 1) − 2/(x − 1) auf dem Hauptnenner: Wie heisst der Zähler?',
              ['3x − 7', '3x − 3', '3'], 0,
              {0: 'Ja.',
               1: 'Das Minus gilt für den ganzen zweiten Zähler: −2 · 1 = −2.',
               2: 'Beim Erweitern wird auch der Zähler multipliziert: 5(x − 1) und 2(x + 1).'},
              sprich='Fünf durch x plus eins, minus zwei durch x minus eins, auf dem Hauptnenner: Wie heisst der Zähler?',
              rueck_sprich={1: 'Das Minus gilt für den ganzen zweiten Zähler: minus zwei mal eins ist minus zwei.',
                            2: 'Beim Erweitern wird auch der Zähler multipliziert: fünf mal, Klammer, x minus eins, und zwei mal, Klammer, x plus eins.'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
