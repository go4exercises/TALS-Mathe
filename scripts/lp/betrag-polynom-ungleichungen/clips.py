"""Erzeugt die zehn Drehbücher des Leitprogramms Betragsgleichungen, Polynomgleichungen, Ungleichungen
(SP 2.2c, 25.12.2026).

  python3 scripts/lp/betrag-polynom-ungleichungen/clips.py

Reihe «Beträge, Polynome, Ungleichungen lösen», Dateien clips/s2-2c-lp-*.json, alle "probe": true. Je Kapitel ein
Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7). Anker, Helfer und Farben aus
scripts/lp/quadratische-gleichungen/clips.py; neu sind Zahlenstrahl mit Intervallklammern (strahl, stueck, klam)
und Vorzeichentabelle (vtab), beide aus `figuren` im graf.

Zeiten auf dem Ton: Ein `ein`, `aus` oder Stützpunkt einer `bewegung` darf statt einer Zahl ein Anker sein,
'~Wort' oder '~zwei Wörter', mit Versatz '~Wort+0.6', bei Wiederholung '~Wort#2'. Gibt es wortzeiten.json
(wortzeiten.py, faster-whisper auf der Tonspur), steht der Anker auf dem gesprochenen Wort; sonst wird er aus der
Lage im Sprechertext geschätzt. Anker nie auf Zahlwörter legen: Whisper schreibt Ziffern. Ein Anker trifft das
ERSTE Vorkommen in der Szene — bei jedem prüfen, ob das Wort früher schon fällt (#2).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Wer den Text einer
Szene ändert, vertont sie neu (build-clip-ton.py <clip> --szenen n), misst die Wortzeiten neu und lässt das Skript
noch einmal laufen. Ablauf: README.md.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Gleichung, Ungleichung, Kurve                   \\fa{…}
  2 orange = Umformung («| −5»), Fallbedingung, rechte Seite \\fb{…}
  3 grün   = Lösungen, Lösungsmenge                          \\fc{…}
  4 rot    = Fehler, verworfener Kandidat                    \\fd{…}
  5 Tinte  = neutral

Intervallgrenzen am Zahlenstrahl sind Klammern wie in der Schreibweise (STYLEGUIDE §2.7), keine hohlen Punkte.
"""
import json
import os
import re
import sys
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
PRAEFIX = 's2-2c-lp-'
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
WARNUNGEN = []
ANKERLISTE = []      # Anker, deren Wort mehrmals in der Szene steht (mit --anker ausgeben und einzeln ansehen)


# ────────────────────────────────────────────────────────────── Anker
def _norm(w):
    return re.sub(r'[^\wäöü]', '', w.lower().replace('ß', 'ss'))


ZAHLWOERTER = ('null', 'eins', 'ein', 'eine', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn',
               'elf', 'zwölf', 'zwanzig', 'dreissig', 'vierzig', 'fünfzig', 'sechzig', 'siebzig', 'achtzig', 'neunzig',
               'hundert', 'tausend', 'komma', 'halb', 'viertel', 'drittel')


def _zahlwort(w):
    return any(z in w for z in ZAHLWOERTER) and len(w) > 2 or w in ('null', 'elf', 'acht', 'drei', 'vier', 'zwei', 'fünf', 'sechs', 'neun', 'zehn')


def _passt(sw, ww):
    """Passt ein Wort des Sprechertexts (sw) zu einem Whisper-Wort (ww)? Whisper schreibt Ziffern, x² und klebt
    Wörter zusammen («0a», «49x»)."""
    if not sw or not ww:
        return False
    if sw == ww:
        return True
    if any(c.isdigit() for c in ww) and (_zahlwort(sw) or sw in ('minus', 'plus')):
        return True
    if len(sw) >= 1 and (ww.startswith(sw) or ww.endswith(sw)) and (len(sw) > 2 or any(c.isdigit() for c in ww)):
        return True
    if len(sw) > 4 and len(ww) > 4 and sw[:5] == ww[:5]:
        return True
    return False


def _zeiten(szene, wz):
    """Ordnet jedem Wort des Sprechertexts eine Startzeit zu: Ausrichtung (Needleman-Wunsch) gegen die Whisper-Wörter;
    Wörter ohne Partner werden zwischen den Nachbarn nach Zeichen verteilt."""
    S = [_norm(w) for w in szene['sprecher'].split()]
    W = [(_norm(w), t0) for w, t0, _ in wz['woerter']]
    n_, m_ = len(S), len(W)
    INF = -10 ** 9
    H = [[0] * (m_ + 1) for _ in range(n_ + 1)]
    for i in range(1, n_ + 1):
        H[i][0] = -i
    for j in range(1, m_ + 1):
        H[0][j] = -j
    for i in range(1, n_ + 1):
        for j in range(1, m_ + 1):
            H[i][j] = max(H[i - 1][j - 1] + (2 if _passt(S[i - 1], W[j - 1][0]) else -1), H[i - 1][j] - 1, H[i][j - 1] - 1)
    zu = [None] * n_
    i, j = n_, m_
    while i > 0 and j > 0:
        if H[i][j] == H[i - 1][j - 1] + (2 if _passt(S[i - 1], W[j - 1][0]) else -1):
            if _passt(S[i - 1], W[j - 1][0]):
                zu[i - 1] = W[j - 1][1]
            i, j = i - 1, j - 1
        elif H[i][j] == H[i - 1][j] - 1:
            # zusammengeklebte Whisper-Wörter: dasselbe Wort passt auch zum vorigen Sprecherwort
            if _passt(S[i - 1], W[j - 1][0]) if j > 0 else False:
                zu[i - 1] = W[j - 1][1]
            i -= 1
        else:
            j -= 1
    # Lücken füllen
    bek = [k for k in range(n_) if zu[k] is not None]
    for k in range(n_):
        if zu[k] is None:
            vor = max([b for b in bek if b < k], default=None)
            nach = min([b for b in bek if b > k], default=None)
            if vor is not None and nach is not None:
                zu[k] = zu[vor] + (zu[nach] - zu[vor]) * (k - vor) / (nach - vor)
            elif vor is not None:
                zu[k] = zu[vor] + 0.35 * (k - vor)
            elif nach is not None:
                zu[k] = max(0.4, zu[nach] - 0.35 * (nach - k))
            else:
                zu[k] = 0.4 + 0.35 * k
    return zu, sum(1 for b in bek) / max(1, n_)


def anker(clip, szene, a):
    """'~Wort[ Wort][#n][±s]' → Sekunden ab Szenenbeginn."""
    m = re.match(r'~(.+?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$', a)
    if not m:
        raise SystemExit('Anker unlesbar: %r' % a)
    woerter, nr, vers = m.group(1).split(), int(m.group(2) or 1), float(m.group(3) or 0)
    ziel = [_norm(w) for w in woerter]
    S = [_norm(w) for w in szene['sprecher'].split()]
    funde = [i for i in range(len(S) - len(ziel) + 1) if S[i:i + len(ziel)] == ziel]
    if len(funde) < nr:
        raise SystemExit('%s/%s: Anker %r steht nicht im Sprechertext' % (clip, szene['name'], a))
    k = funde[nr - 1]
    if len(funde) > 1:
        ANKERLISTE.append('%s/%s: %r trifft Vorkommen %d von %d («… %s …»)' % (
            clip, szene['name'], a, nr, len(funde), ' '.join(szene['sprecher'].split()[max(0, k - 3):k + 4])))
    wz = (WZ.get(clip) or WZ.get(clip[len(PRAEFIX):], {})).get(szene['name'])
    if wz and wz.get('sprecher') == szene['sprecher']:
        zu, anteil = _zeiten(szene, wz)
        if anteil < 0.6:
            WARNUNGEN.append('%s/%s: nur %d %% der Wörter ausgerichtet' % (clip, szene['name'], 100 * anteil))
        return round(max(0.45, zu[k] + vers), 2)
    # Schätzung aus dem Sprechertext (vor der Vertonung)
    pos = len(' '.join(szene['sprecher'].split()[:k]))
    return round(max(0.05, 0.4 + pos / 18.0 + vers), 2)


def aufloesen(clip, szene, x):
    """Ersetzt alle Anker in einer Szene (ein, aus, Stützpunkte von bewegung/bahn/parameter)."""
    if isinstance(x, dict):
        for k, v in list(x.items()):
            if k in ('ein', 'aus') and isinstance(v, str) and v.startswith('~'):
                x[k] = anker(clip, szene, v)
            elif k in ('bewegung', 'bahn', 'parameter', 'farbwechsel', 'grenzen') and isinstance(v, list):
                for st in v:
                    if isinstance(st, list) and st and isinstance(st[0], str) and st[0].startswith('~'):
                        st[0] = anker(clip, szene, st[0])
            else:
                aufloesen(clip, szene, v)
    elif isinstance(x, list):
        for v in x:
            aufloesen(clip, szene, v)


# ────────────────────────────────────────────────────────────── Bausteine (wie im Vorbild)
def graf(W, kurven=(), punkte=(), ein=0.05, geraden=(), parabeln=(), **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=list(kurven), geraden=list(geraden), parabeln=list(parabeln), punkte=list(punkte),
             pfeile=True, tippbar=True, **W)
    g.update(kw)
    return g


def auflage(W, ein, **kw):
    """Zweite Lage über einem graf mit demselben Fenster: ohne Karo und Achsen, nur die eigenen Elemente."""
    return graf(W, ein=ein, achsen=False, raster=False, tippbar=False, **kw)


def par(a, u, v, farbe=1, null=True, beschr=True, bew=None):
    """Parabel y = a(x − u)² + v, mit grünen Nullstellen; bew = Liste [t, a, u, v] statt fest."""
    d = {'bewegung': bew or [[0, a, u, v]], 'farbe': farbe}
    if null:
        d['nullstellen'] = {'farbe': 3, 'beschriftung': beschr}
    return d


def ger(m, q, farbe=1, gestrichelt=False, dicke=None):
    d = dict(m=m, q=q, farbe=farbe)
    if gestrichelt:
        d['gestrichelt'] = True
        d['dicke'] = dicke or 3
    elif dicke:
        d['dicke'] = dicke
    return d


def pt(x, y, farbe=3, text=None, bei=None, anker_='start', ein=None):
    d = dict(x=x, y=y, farbe=farbe, anker=anker_)
    if text:
        d['beschriftung'] = text
        if bei:
            d['beschriftung_bei'] = bei
    if ein is not None:
        d['ein'] = ein
    return d


def f(t, y, g=56, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def f2(a, b, y, g, ein1, ein2, x=LX):
    """Eine Formelzeile in zwei Schritten: zuerst der Ansatz a (das Ergebnis b als \\phantom, damit nichts springt),
    am zweiten Anker die ganze Zeile. So steht kein Ergebnis im Bild, bevor es gesprochen ist (Prüfung M5)."""
    erst = f(a + r'\phantom{' + b + '}', y, g, ein1, x)
    erst['aus'] = ein2
    return [erst, f(a + b, y, g, ein2, x)]


def op(t, y, ein, g=50):
    """Die Umformung rechts neben der Zeile, orange (wie im Heft)."""
    return f(r'\fb{\mid ' + t + '}', y, g, ein, OX)


def n(t, y, farbe='blau', g=46, ein=2.4):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)


def titel(t, y=280, g=86):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    flach = []
    for e in el:
        flach.extend(e if isinstance(e, list) else [e])
    return dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=flach)


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, platz=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild)."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt)
    if platz is not None:                      # Platz der richtigen Antwort vorgeben, wo der Zufall sie häuft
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
          tol=0.9, bei=0.3, eingabe=('x', 'y')):
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    if eingabe:
        d['eingabe'] = list(eingabe)   # Antwort ohne Zeigegerät: zwei Zahlfelder (build-clips.py)
    return d


NICHT_GANZ = 'Nicht ganz. Der grüne Kreis zeigt die Stelle.'
JETZT_DU = sz('Jetzt du', 'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.',
              titel('Jetzt du', 280, 86),
              n('Löse die Aufgaben|im Umformer unter dem Clip.', 430, 'blau', 50, ein=0.6))
JETZT_DU_ANIM = sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
                   titel('Jetzt du', 280, 86),
                   n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))

FERTIG = []


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einfuehrungsclip', folge=None):
    voll = PRAEFIX + name
    for q in szenen:
        aufloesen(voll, q, q['elemente'])
    alt = R + 'clips/' + voll + '.json'
    if os.path.exists(alt):
        alte = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alte}
        nach_name = {q['name']: q.get('dauer') for q in alte}
        for i, q in enumerate(szenen):
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
            elif nach_name.get(q['name']):
                # Text geändert: alte dauer behalten, damit build-clip-ton.py --szenen die übrigen Szenen aus der
                # bisherigen Spur schneiden kann; die Szene muss neu vertont werden.
                q['dauer'] = nach_name[q['name']]
                WARNUNGEN.append('%s: Szene %d «%s» hat neuen Text — build-clip-ton.py %s --szenen %d' % (voll, i + 1, q['name'], voll, i + 1))
    d = {'titel': titel_, 'dateiname': voll, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Gleichungen · Betrag, Polynom, Ungleichung',
         'fach': 'Schwerpunktfach', 'lerngebiet': '2 · Gleichungen, Ungleichungen und Gleichungssysteme',
         'lektion': ['s2-2c'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-25',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Beträge, Polynome, Ungleichungen lösen',
         'folge': folge, 'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms betrag-polynom-ungleichungen (SP 2.2c); gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    # Sprechertexte der Fragen-Szenen beginnen erst nach der Frage — die Elemente dürfen nicht vorher erscheinen
    for fr in fragen or []:
        sc = next(s for s in szenen if s['name'] == fr['szene'])
        for el in sc['elemente']:
            if el.get('ein', 1) <= fr['bei'] + 0.05 and el.get('typ') != 'graf':
                raise SystemExit('%s/%s: Element vor der Antwort sichtbar (ein %s)' % (voll, sc['name'], el.get('ein')))
    json.dump(d, open(alt, 'w'), ensure_ascii=False, indent=1)
    FERTIG.append(voll)
    print(voll, len(szenen), 'Szenen', len(fragen or []), 'Fragen')


def yt(*werte):
    return [[w, ('%g' % w).replace('-', '−')] for w in werte]


def fenster(x0, x1, y0, y1, xt, yt_):
    return dict(xbereich=[x0, x1], ybereich=[y0, y1], xteilung=yt(*xt), yteilung=yt(*yt_))



ODER = r'\;\;\text{oder}\;\;'
VER = r'\ \cup\ '


# ────────────────────────────────────────────────────────────── Zahlenstrahl und Vorzeichentabelle (Figuren)
W10 = dict(xbereich=[0, 10], ybereich=[0, 10], xteilung=[], yteilung=[])


def r3(v):
    return round(v, 3)


def ST(a, b, farbe=5, dicke=3, **kw):
    return dict(art='strecke', von=[r3(a[0]), r3(a[1])], bis=[r3(b[0]), r3(b[1])], farbe=farbe, dicke=dicke, **kw)


def TX(x, y, text, farbe=5, g=32, anker_='middle', **kw):
    return dict(art='text', bei=[r3(x), r3(y)], text=text, farbe=farbe, anker=anker_, groesse=g, kursiv=False, **kw)


def mz(v):
    return ('%g' % v).replace('-', '−')


def bild(*figuren, ein=0.2):
    return graf(W10, figuren=list(figuren), ein=ein, achsen=False, raster=False, tippbar=False)


def strahl(lo, hi, y=5.0, zahlen=None):
    """Zahlenstrahl von lo bis hi im Fenster 0 … 10. Gibt (X, Figuren) zurück; X(v) ist die Lage der Zahl v."""
    X = lambda v: r3(0.9 + (v - lo) / (hi - lo) * 8.2)
    fig = [ST((0.3, y), (9.7, y), 5, 3)]
    for v in range(lo, hi + 1):
        fig.append(ST((X(v), y - 0.14), (X(v), y + 0.14), 5, 3))
        if zahlen is None or v in zahlen:
            fig.append(TX(X(v), y - 0.75, mz(v), 5, 28))
    return X, fig


def klam(x, y, oeffnet_rechts, ein, farbe=3):
    """Intervallklammer am Zahlenstrahl — dieselbe wie in der Schreibweise: Sie öffnet zur Menge hin, wenn die Grenze
    dazugehört, und von ihr weg, wenn nicht."""
    d = 0.2 if oeffnet_rechts else -0.2
    return [ST((x, y - 0.42), (x, y + 0.42), farbe, 6, ein=ein), ST((x, y + 0.42), (x + d, y + 0.42), farbe, 6, ein=ein),
            ST((x, y - 0.42), (x + d, y - 0.42), farbe, 6, ein=ein)]


def stueck(X, y, a, b, lz, rz, ein):
    """Grünes Stück der Lösungsmenge von a bis b (None = bis zum Bildrand), lz/rz: Grenze gehört dazu."""
    fig = [ST((0.3 if a is None else X(a), y), (9.7 if b is None else X(b), y), 3, 10, ein=ein)]
    if a is not None:
        fig += klam(X(a), y, lz, ein)
    if b is not None:
        fig += klam(X(b), y, not rz, ein)
    return fig


def vtab(koepfe, zeilen, ein_kopf, y0=8.4, dy=1.35, strich=True):
    """Vorzeichentabelle als Figuren: koepfe = Abschnitte, zeilen = [(Name, [Zeichen …], [ein …], [Farbe …])]."""
    n_ = len(koepfe)
    xs = [r3(3.0 + (k + 0.5) * 6.9 / n_) for k in range(n_)]
    fig = [TX(x, y0, t, 5, 32 if n_ <= 3 else 28, ein=ein_kopf) for x, t in zip(xs, koepfe)]
    fig.append(ST((0.2, y0 - 0.55), (9.9, y0 - 0.55), 5, 2, ein=ein_kopf))
    for i, (name, zeichen, eins, farben) in enumerate(zeilen):
        y = y0 - 1.5 - i * dy
        letzte = strich and i == len(zeilen) - 1
        if letzte:
            fig.append(ST((0.2, y + 0.95), (9.9, y + 0.95), 5, 2, ein=eins[0]))
        fig.append(TX(0.3, y, name, 5, 34, 'start', ein=eins[0]))
        for x, zch, e, fb in zip(xs, zeichen, eins, farben):
            fig.append(TX(x, y, zch, fb, 44, ein=e))
    return fig


JETZT_DU_TAB = sz('Jetzt du', 'Jetzt du: Fülle die Vorzeichentabellen unter dem Clip selbst aus.',
                  titel('Jetzt du', 280, 86),
                  n('Fülle die Vorzeichentabellen|unter dem Clip selbst aus.', 430, 'blau', 50, ein=0.6))
JETZT_DU_STRAHL = sz('Jetzt du', 'Jetzt du: Prüfe die Ungleichungen unter dem Clip mit Testwerten am Zahlenstrahl.',
                     titel('Jetzt du', 280, 86),
                     n('Prüfe die Ungleichungen|unter dem Clip mit Testwerten|am Zahlenstrahl.', 430, 'blau', 50, ein=0.6))

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
X1, S1 = strahl(-5, 7, 5.0)
W1 = fenster(-6, 5, -3, 10, (-5, -4, -3, -2, -1, 1, 2, 3, 4), (2, 4, 6, 8))
clip('betrag', 'Betragsgleichungen: Abstand und zwei Fälle',
     'Der Betrag als Abstand: |x − 1| = 4 am Zahlenstrahl, |2x + 1| = 7 mit zwei Fällen und im Bild — und warum der '
     'Betrag zuerst allein stehen muss.',
     ['Betragsgleichung', 'Betrag', 'Abstand', 'zwei Fälle'], [
         sz('Betrag als Abstand',
            'Der Betrag einer Zahl ist ihr Abstand von null. Betrag von x minus eins ist der Abstand von x zur Zahl eins. '
            'Die Gleichung Betrag von x minus eins gleich vier fragt also: Welche Zahlen sind von eins genau vier entfernt? '
            'Nach rechts ist es die Fünf, nach links die Minus drei.',
            f(r'|x - 1| = 4', 280, 64, ein='~Gleichung'),
            n('Abstand von @x@ zu @1@ ist @4@', 400, 'blau', 44, ein='~Welche'),
            f(r'\mathbb{L} = \{\fc{{-}3};\ \fc{5}\}', 540, 56, ein='~links+0.8'),
            bild(*(S1 + [dict(art='kreis', m=[X1(1), 5.0], r=0.14, farbe=2, fuellung=1, ein='~zur Zahl'),
                         ST((X1(1), 5.9), (X1(5), 5.9), 2, 4, ein='~rechts'), TX(X1(3), 6.25, '4', 2, 32, ein='~rechts'),
                         dict(art='kreis', m=[X1(5), 5.0], r=0.17, farbe=3, fuellung=1, ein='~rechts+0.6'),
                         ST((X1(1), 5.9), (X1(-3), 5.9), 2, 4, ein='~links'), TX(X1(-1), 6.25, '4', 2, 32, ein='~links'),
                         dict(art='kreis', m=[X1(-3), 5.0], r=0.17, farbe=3, fuellung=1, ein='~links+0.6')]), ein=0.2)),
         sz('Zwei Fälle',
            'Rechnerisch heisst das: Der Term im Betrag ist entweder vier oder minus vier. Aus der Betragsgleichung werden '
            'zwei Gleichungen ohne Betrag. x minus eins gleich vier gibt x gleich fünf. x minus eins gleich minus vier gibt '
            'x gleich minus drei.',
            f(r'|x - 1| = 4', 270, 60, ein=0.3),
            f(r'x - 1 = \fb{4}' + ODER + r'x - 1 = \fb{-4}', 400, 54, ein='~entweder'),
            f2(r'x = \fc{5}', ODER + r'x = \fc{{-}3}', 530, 54, '~gibt', '~gibt#2'),
            n('Hier werden aus der Betragsgleichung|zwei Gleichungen.', 670, 'blau', 44, ein='~gibt#2+1.5')),
         sz('Im Bild',
            'Ein zweites Beispiel: Betrag von zwei x plus eins gleich sieben. Zwei x plus eins gleich sieben gibt x gleich drei. '
            'Zwei x plus eins gleich minus sieben gibt x gleich minus vier. Im Bild ist der Betrag eine V-Kurve und die rechte '
            'Seite eine Waagrechte. Sie schneidet das V zweimal.',
            f(r'|2x + 1| = 7', 270, 60, ein=0.3),
            f(r'2x + 1 = 7 \;\Rightarrow\; x = \fc{3}', 390, 52, ein='~gibt'),
            f(r'2x + 1 = -7 \;\Rightarrow\; x = \fc{{-}4}', 490, 52, ein='~gibt#2'),
            f(r'\mathbb{L} = \{\fc{{-}4};\ \fc{3}\}', 620, 54, ein='~schneidet'),
            graf(W1, kurven=[dict(formel='abs(2*x+1)', farbe=1, ein='~Im Bild'), dict(formel='7', farbe=2, gestrichelt=True, dicke=3, ein='~Waagrechte-0.4')],
                 punkte=[pt(-4, 7, 3, '(−4 | 7)', [-3.1, 6.1], 'start', ein='~schneidet'), pt(3, 7, 3, '(3 | 7)', [2.1, 6.1], 'end', ein='~schneidet')], ein=0.3)),
         sz('Zwei, eine, keine',
            'Senkt man die rechte Seite, rücken die Lösungen zusammen. Bei null berührt die Waagrechte nur noch die Spitze: '
            'Es gibt genau eine Lösung. Und ist die rechte Seite negativ, gibt es keine Lösung, denn ein Betrag ist nie negativ.',
            f(r'|2x + 1| = \fb{c}', 270, 60, ein=0.3),
            n('@c \\gt 0@: zwei Lösungen', 390, 'blau', 44, ein='~rücken'),
            n('@c = 0@: eine Lösung', 480, 'blau', 44, ein='~genau'),
            n('@c \\lt 0@: keine Lösung, @\\mathbb{L} = \\{\\,\\}@', 570, 'blau', 44, ein='~negativ'),
            graf(W1, kurven=[dict(formel='abs(2*x+1)', farbe=1)],
                 geraden=[{'bewegung': [[0, 0, 7], ['~Senkt', 0, 7], ['~Senkt+2.2', 0, 3], ['~Bei', 0, 3], ['~Bei+1.4', 0, 0],
                                        ['~Und', 0, 0], ['~Und+1.6', 0, -2]],
                           'farbe': 2, 'gestrichelt': True, 'dicke': 3,
                           'schnitte': {'kurve': 0, 'farbe': 3, 'beschriftung': False}}], ein=0.3)),
         sz('Erst den Betrag allein',
            'Steht der Betrag nicht allein, stellt man ihn zuerst frei. Drei mal Betrag von x minus zwei, minus vier, gleich elf. '
            'Plus vier, dann durch drei: Betrag von x minus zwei gleich fünf. Erst jetzt kommen die zwei Fälle: x gleich sieben '
            'oder x gleich minus drei.',
            f(r'3\,|x - 2| - 4 = 11', 270, 56, ein=0.8),
            op('+4', 270, '~Plus'),
            f(r'3\,|x - 2| = 15', 370, 56, ein='~Plus+0.6'),
            op(':3', 370, '~dann'),
            f(r'|x - 2| = 5', 470, 56, ein='~dann+0.8'),
            f(r'x - 2 = \fb{5}' + ODER + r'x - 2 = \fb{-5}', 590, 50, ein='~Erst jetzt'),
            f(r'\mathbb{L} = \{\fc{{-}3};\ \fc{7}\}', 710, 54, ein='~Fälle+1.2')),
         sz('Der Fehler',
            'Der häufigste Fehler: die Fälle zu früh. Wer die Betragsstriche sofort weglässt und rechts einfach minus elf schreibt, '
            'erhält minus ein Drittel. Die Probe deckt es auf: Drei mal sieben Drittel, minus vier, ist drei und nicht elf.',
            f2(r'3\,(x - 2) - 4 = -11', r' \;\Rightarrow\; x = \fd{-\tfrac{1}{3}}', 290, 50, '~Wer', '~erhält'),
            f2(r'3 \cdot \left|-\tfrac{1}{3} - 2\right| - 4 = 3 \cdot \tfrac{7}{3} - 4', r' = \fd{3 \neq 11}', 430, 46, '~Probe', '~ist drei'),
            n('Die zwei Fälle gehören zum Betrag,|nicht zur ganzen Seite.', 580, 'rot', 44, ein='~Probe+3.5')),
         sz('Merke',
            'Zum Mitnehmen: Erst den Betrag allein stellen. Dann die rechte Seite ansehen: Ist sie positiv, gibt es zwei Fälle. '
            'Ist sie null, gibt es einen. Ist sie negativ, gibt es keine Lösung.',
            titel('Zum Mitnehmen', 250, 76),
            n('erst den Betrag allein stellen', 380, 'blau', 46, ein='~Erst'),
            f(r'|T| = c,\ c \gt 0: \quad T = c' + ODER + r'T = -c', 490, 48, ein='~positiv'),
            f(r'|T| = 0: \quad T = 0', 590, 48, ein='~null'),
            f(r'|T| = c,\ c \lt 0: \quad \mathbb{L} = \{\,\}', 690, 48, ein='~negativ')),
         JETZT_DU,
     ], folge=1)

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
# Klickfragen auf der x-Achse (Prüfung H2): Toleranz 0.45 Einheiten waagrecht — die Nachbarmarke gilt nie —, dafür ein
# breites, flaches Bild mit wenigen Einheiten, damit die Zielfläche am Handy fingerbreit bleibt (senkrecht grosszügig).
BREIT = dict(x=560, y=150, breite=1300, hoehe=400)
TOL_ACHSE = [0.45, 1.5]
W1k = fenster(-6, 1.6, -1.5, 4.5, (-5, -4, -3, -2, -1, 1), (2, 4))
clip('kontrolle-betrag', 'Betragsgleichungen: Kontrollfragen zu den zwei Fällen',
     'Fünf Fragen: |x − 4| = 7, die kleinere Lösung von |x + 3| = 2, ein Abstand als Betragsgleichung, eine Rechnung '
     'zum Prüfen und die Frage, wann es genau eine Lösung gibt.',
     ['Betragsgleichung', 'zwei Fälle', 'Betrag', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Term im Betrag ist sieben oder minus sieben. x minus vier gleich sieben gibt elf. x minus vier gleich minus '
            'sieben gibt minus drei.',
            f(r'x - 4 = \fb{7}' + ODER + r'x - 4 = \fb{-7}', 300, 52, ein='~Der Term'),
            f(r'\mathbb{L} = \{\fc{{-}3};\ \fc{11}\}', 430, 56, ein='~gibt#2')),
         sz('Frage 2',
            'Gesucht sind die Zahlen mit Abstand zwei zu minus drei. Das sind minus eins und minus fünf. Die kleinere ist minus fünf.',
            f(r'x + 3 = \fb{2}' + ODER + r'x + 3 = \fb{-2}', 680, 50, ein='~Gesucht'),
            f(r'x = -1' + ODER + r'x = \fc{{-}5}', 800, 52, ein='~Das sind'),
            graf(W1k, ein=0.05, **BREIT),
            auflage(W1k, '~Gesucht', kurven=[dict(formel='abs(x+3)', farbe=1), dict(formel='2', farbe=2, gestrichelt=True, dicke=3)], **BREIT),
            auflage(W1k, '~kleinere', punkte=[pt(-5, 0, 3, '−5', [-5.4, 0.75], 'middle'), pt(-5, 2, 3), pt(-1, 2, 3)], **BREIT)),
         sz('Frage 3',
            'Der Abstand von x zu einer Zahl ist der Betrag der Differenz. x minus minus vier ist x plus vier.',
            f(r'|x - (-4)| = 1.5', 300, 56, ein='~Betrag'),
            f(r'|x + 4| = 1.5', 420, 58, ein='~ist x')),
         sz('Frage 4',
            'Zuerst den Betrag allein stellen: minus sechs, dann durch zwei. Es bleibt Betrag von x gleich minus eins. '
            'Ein Betrag ist nie negativ: Die Lösungsmenge ist leer.',
            f(r'2\,|x| + 6 = 4', 290, 56, ein='~Zuerst'),
            op('-6', 290, '~allein+0.8'),
            f(r'2\,|x| = -2', 390, 56, ein='~allein+1.4'),
            op(':2', 390, '~dann'),
            f(r'|x| = \fd{-1}', 490, 56, ein='~Es bleibt'),
            f(r'\mathbb{L} = \{\,\}', 610, 56, ein='~Lösungsmenge')),
         sz('Frage 5',
            'Bei positivem c gibt es zwei Fälle, bei negativem c keine Lösung. Nur bei c gleich null fallen beide Fälle zusammen: '
            'x minus drei gleich null, also x gleich drei.',
            f(r'|x - 3| = c', 190, 52, ein=0.5),
            f(r'|x - 3| = \fb{0}', 300, 58, ein='~Nur'),
            f(r'x - 3 = 0 \;\Rightarrow\; \mathbb{L} = \{\fc{3}\}', 430, 54, ein='~zusammen')),
         sz('Merke',
            'Zum Mitnehmen: Betrag allein stellen, rechte Seite ansehen, dann zwei Fälle, ein Fall oder keine Lösung.',
            titel('Zum Mitnehmen', 250, 76),
            n('Betrag allein stellen|rechte Seite ansehen|zwei Fälle, ein Fall oder keine Lösung', 400, 'blau', 44, ein=1.2)),
     ], [
         wahl('Frage 1', '|x − 4| = 7: Welche Lösungsmenge?',
              ['𝕃 = {−3; 11}', '𝕃 = {11}', '𝕃 = {3; 11}'], 0,
              {0: 'Ja.', 1: 'Das ist nur ein Fall. Was, wenn x − 4 = −7 ist?', 2: 'Rechne den zweiten Fall nach: −7 + 4.'},
              sprich='Betrag von x minus vier gleich sieben: Welche Lösungsmenge?',
              rueck_sprich={1: 'Das ist nur ein Fall. Was, wenn x minus vier gleich minus sieben ist?',
                            2: 'Rechne den zweiten Fall nach: minus sieben plus vier.'}),
         klick('Frage 2', '|x + 3| = 2: Tipp die kleinere Lösung auf der x-Achse an.',
               [-5, 0], 'Getroffen: x = −5.',
               [{'bei': [-1, 0], 'text': 'Das ist die grössere Lösung.', 'sprich': 'Das ist die grössere Lösung.'},
                {'bei': [1, 0], 'text': 'Vorzeichen: x + 3 = −2 heisst x = −2 − 3.',
                 'sprich': 'Vorzeichen. x plus drei gleich minus zwei heisst x gleich minus zwei minus drei.'},
                {'bei': [-3, 0], 'text': 'Bei −3 ist der Betrag 0, nicht 2.', 'sprich': 'Bei minus drei ist der Betrag null, nicht zwei.'}],
               NICHT_GANZ, tol=TOL_ACHSE,
               sprich='Betrag von x plus drei gleich zwei: Tipp die kleinere Lösung auf der x-Achse an.',
               falsch_sprich=NICHT_GANZ),
         wahl('Frage 3', 'Welche Gleichung sagt: «x hat von −4 den Abstand 1.5»?',
              ['|x + 4| = 1.5', '|x − 4| = 1.5', '|x + 1.5| = 4'], 0,
              {0: 'Ja.', 1: 'Das ist der Abstand zu +4.', 2: 'Im Betrag steht x minus die Zahl, zu der der Abstand zählt.'},
              sprich='Welche Gleichung sagt: x hat von minus vier den Abstand eins Komma fünf?',
              rueck_sprich={1: 'Das ist der Abstand zu plus vier.', 2: 'Im Betrag steht x minus die Zahl, zu der der Abstand zählt.'}, platz=0),
         wahl('Frage 4', 'Jemand löst 2|x| + 6 = 4 und schreibt 𝕃 = {−1; 1}. Stimmt das?',
              ['nein, 𝕃 = { }', 'ja', 'nein, 𝕃 = {−5; 5}'], 0,
              {0: 'Ja.', 1: 'Setz 1 ein: 2 · 1 + 6 ist nicht 4.', 2: 'Setz 5 ein: 2 · 5 + 6 ist nicht 4.'},
              sprich='Jemand löst zwei mal Betrag von x, plus sechs, gleich vier und erhält als Lösungen minus eins und eins. Stimmt das?',
              rueck_sprich={1: 'Setz eins ein: zwei mal eins plus sechs ist nicht vier.', 2: 'Setz fünf ein: zwei mal fünf plus sechs ist nicht vier.'}),
         wahl('Frage 5', 'Für welches c hat |x − 3| = c genau eine Lösung?',
              ['c = 0', 'c = 3', 'für kein c'], 0,
              {0: 'Ja.', 1: 'Bei c = 3 gibt es zwei Fälle.', 2: 'Wann fallen die zwei Fälle zusammen?'},
              sprich='Für welches c hat Betrag von x minus drei gleich c genau eine Lösung?',
              rueck_sprich={1: 'Bei c gleich drei gibt es zwei Fälle.', 2: 'Wann fallen die zwei Fälle zusammen?'}, platz=1),
     ], art='Kontrollclip', folge=2)

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
W2 = fenster(-5, 6, -8, 9, (-4, -3, -2, -1, 1, 2, 3, 4, 5), (-6, -4, -2, 2, 4, 6, 8))
W2b = fenster(-2, 7, -2, 8, (-1, 1, 2, 3, 4, 5, 6), (2, 4, 6))
clip('faelle', 'Betragsgleichungen: Fallunterscheidung mit Bedingung',
     'Steht x auch ausserhalb des Betrags, braucht jeder Fall seine Bedingung: |x − 3| = 2x liefert zwei Kandidaten, '
     'aber nur eine Lösung. Dazu |2x − 4| = x + 1 und die Probe.',
     ['Betragsgleichung', 'Fallunterscheidung', 'Bedingung', 'Probe'], [
         sz('Wechselstelle',
            'Steht x auch ausserhalb des Betrags, braucht es eine saubere Fallunterscheidung. Betrag von x minus drei gleich zwei x. '
            'Was der Betrag tut, hängt davon ab, ob x minus drei negativ ist oder nicht. Die Wechselstelle ist x gleich drei.',
            f(r'|x - 3| = 2x', 270, 62, ein=0.8),
            f(r'|x - 3| = \begin{cases} x - 3 & \text{für } \fb{x \geq 3} \\ -(x - 3) & \text{für } \fb{x \lt 3} \end{cases}', 440, 48, ein='~Was der Betrag'),
            n('Wechselstelle: @x - 3 = 0@, also @x = \\fb{3}@', 620, 'blau', 44, ein='~Wechselstelle')),
         sz('Fall 1',
            'Erster Fall: x ist mindestens drei. Dann ist der Term nicht negativ, und die Betragsstriche fallen weg. '
            'x minus drei gleich zwei x gibt x gleich minus drei. Aber minus drei ist nicht mindestens drei. '
            'Der Kandidat erfüllt die Bedingung seines Falls nicht: Er wird verworfen.',
            n('Fall 1: @\\fb{x \\geq 3}@', 260, 'orange', 48, ein='~Erster'),
            f(r'x - 3 = 2x', 370, 56, ein='~fallen'),
            f(r'x = -3', 470, 56, ein='~gibt'),
            f(r'-3 \geq 3 \quad \fd{\text{falsch}}', 590, 52, ein='~Aber'),
            n('Kandidat verworfen', 700, 'rot', 46, ein='~verworfen-0.6')),
         sz('Fall 2',
            'Zweiter Fall: x ist kleiner als drei. Dann ist der Term negativ, und der Betrag macht daraus die Gegenzahl: '
            'minus x plus drei. Minus x plus drei gleich zwei x gibt x gleich eins. Eins ist kleiner als drei: Die Bedingung stimmt. '
            'Die Lösungsmenge enthält nur die Eins.',
            n('Fall 2: @\\fb{x \\lt 3}@', 260, 'orange', 48, ein='~Zweiter'),
            f(r'-(x - 3) = 2x', 370, 56, ein='~Gegenzahl'),
            f(r'-x + 3 = 2x \;\Rightarrow\; x = 1', 470, 54, ein='~gibt'),
            f(r'1 \lt 3 \quad \fc{\checkmark}', 580, 52, ein='~Bedingung'),
            f(r'\mathbb{L} = \{\fc{1}\}', 700, 58, ein='~enthält')),
         sz('Im Bild',
            'Im Bild sieht man, warum. Das V schneidet die Gerade y gleich zwei x nur einmal, bei eins. '
            'Der Kandidat minus drei gehört zur gestrichelten Verlängerung des rechten Astes, nicht zum V selbst.',
            f(r'\fa{y = |x - 3|}', 280, 52, ein=0.3),
            f(r'\fb{y = 2x}', 370, 52, ein='~Gerade'),
            n('Schnittpunkt bei @x = \\fc{1}@', 500, 'gruen', 44, ein='~einmal'),
            n('@x = -3@: nur auf der Verlängerung', 600, 'rot', 44, ein='~Kandidat'),
            graf(W2, kurven=[dict(formel='abs(x-3)', farbe=1), dict(formel='2*x', farbe=2, ein='~Gerade'),
                             dict(formel='x-3', farbe=1, gestrichelt=True, dicke=3, bis=3, ein='~gestrichelten-0.5')],
                 punkte=[pt(1, 2, 3, '(1 | 2)', [1.4, 1.6], 'start', ein='~einmal'),
                         pt(-3, -6, 4, 'verworfen', [-2.6, -6.6], 'start', ein='~Kandidat')], ein=0.3)),
         sz('Zweites Beispiel',
            'Noch ein Beispiel: Betrag von zwei x minus vier gleich x plus eins. Die Wechselstelle ist zwei. '
            'Im ersten Fall, x mindestens zwei, bleibt zwei x minus vier gleich x plus eins, also x gleich fünf. Das passt. '
            'Im zweiten Fall, x kleiner als zwei, steht minus zwei x plus vier gleich x plus eins, also x gleich eins. Das passt auch. '
            'Hier gehören beide Kandidaten dazu.',
            f(r'|2x - 4| = x + 1', 250, 54, ein='~Betrag'),
            f2(r'\fb{x \geq 2}:\;\; 2x - 4 = x + 1', r' \;\Rightarrow\; x = 5\ \fc{\checkmark}', 380, 42, '~ersten', '~also'),
            f2(r'\fb{x \lt 2}:\;\; -2x + 4 = x + 1', r' \;\Rightarrow\; x = 1\ \fc{\checkmark}', 490, 42, '~zweiten', '~also#2'),
            f(r'\mathbb{L} = \{\fc{1};\ \fc{5}\}', 620, 54, ein='~beide'),
            graf(W2b, kurven=[dict(formel='abs(2*x-4)', farbe=1), dict(formel='x+1', farbe=2)],
                 punkte=[pt(5, 6, 3, '(5 | 6)', [4.6, 6.6], 'end', ein='~Das passt'), pt(1, 2, 3, '(1 | 2)', [1.45, 1.9], 'start', ein='~Das passt#2')], ein='~Wechselstelle')),
         sz('Probe',
            'Statt die Bedingung zu prüfen, kannst du jeden Kandidaten in die Ausgangsgleichung einsetzen. '
            'Im ersten Beispiel mit minus drei: Links steht sechs, rechts minus sechs. Das stimmt nicht. '
            'Wichtig ist nur: Kein Kandidat kommt ungeprüft in die Lösungsmenge.',
            f(r'|x - 3| = 2x', 280, 50, ein=0.8),
            f(r'\text{mit } x = -3', 280, 50, x=560, ein='~ersten'),
            f(r'|-3 - 3| = 6 \qquad 2 \cdot (-3) = -6', 400, 50, ein='~Links'),
            f(r'6 \neq -6 \quad \fd{\text{keine Lösung}}', 510, 50, ein='~stimmt'),
            n('Kein Kandidat kommt ungeprüft|in die Lösungsmenge.', 650, 'blau', 46, ein='~Wichtig')),
         sz('Merke',
            'Zum Mitnehmen: Wechselstelle bestimmen. Für jeden Fall die Gleichung ohne Betrag lösen. '
            'Jeden Kandidaten gegen die Bedingung seines Falls prüfen oder die Probe machen.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. Wechselstelle bestimmen', 380, 'blau', 46, ein='~Wechselstelle'),
            n('2. je Fall die Gleichung ohne Betrag lösen', 470, 'blau', 46, ein='~Für'),
            n('3. jeden Kandidaten prüfen:|Bedingung oder Probe', 560, 'blau', 46, ein='~Jeden#2')),
         JETZT_DU,
     ], folge=3)

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
W2k = fenster(-3, 6, -2, 9, (-2, -1, 1, 2, 3, 4, 5), (2, 4, 6, 8))
clip('kontrolle-faelle', 'Betragsgleichungen: Kontrollfragen zur Fallunterscheidung',
     'Fünf Fragen: die Bedingung eines Falls, ein Kandidat zum Verwerfen, eine Gleichung ohne Lösung, '
     'Schnittpunkte im Bild und eine ganze Lösung.',
     ['Betragsgleichung', 'Fallunterscheidung', 'Bedingung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Striche dürfen weg, wenn der Term im Betrag nicht negativ ist. x minus fünf ist ab x gleich fünf nicht mehr negativ.',
            f(r'x - 5 \geq 0', 300, 58, ein='~wenn'),
            f(r'|x - 5| = x - 5 \quad \text{für } \fb{x \geq 5}', 430, 52, ein='~ab')),
         sz('Frage 2',
            'Der Fall gilt nur für x ab vier. Minus zwei liegt nicht in diesem Bereich. Der Kandidat wird verworfen.',
            f(r'\fb{x \geq 4}:\quad x - 4 = 3x \;\Rightarrow\; x = -2', 300, 48, ein='~Der Fall'),
            f(r'-2 \geq 4 \quad \fd{\text{falsch}}', 420, 52, ein='~liegt'),
            n('Kandidat verworfen', 540, 'rot', 46, ein='~verworfen-0.6')),
         sz('Frage 3',
            'Im ersten Fall, x mindestens null, bleibt null gleich minus zwei stehen: Das ist falsch. Im zweiten Fall ergibt sich '
            'x gleich eins, aber eins ist nicht kleiner als null. Kein Kandidat besteht.',
            f2(r'\fb{x \geq 0}:\quad x = x - 2', r' \;\Rightarrow\; 0 = -2 \quad \fd{\text{falsch}}', 290, 44, '~ersten', '~bleibt+0.8'),
            f2(r'\fb{x \lt 0}:\quad -x = x - 2 \;\Rightarrow\; x = 1', r' \quad \fd{1 \lt 0\ \text{falsch}}', 400, 44, '~zweiten', '~aber'),
            f(r'\mathbb{L} = \{\,\}', 530, 56, ein='~Kein')),
         sz('Frage 4',
            'Die Wechselstelle liegt bei eins. Links davon, auf dem fallenden Ast, liegt der Schnittpunkt null, zwei. '
            'Der andere, vier, sechs, gehört zum Fall x mindestens eins.',
            f(r'\fb{x \lt 1}:\quad -2x + 2 = x + 2 \;\Rightarrow\; x = \fc{0}', 290, 42, ein='~Links'),
            f(r'\fb{x \geq 1}:\quad 2x - 2 = x + 2 \;\Rightarrow\; x = 4', 400, 42, ein='~andere'),
            graf(W2k, kurven=[dict(formel='abs(2*x-2)', farbe=1), dict(formel='x+2', farbe=2)], ein=0.05),
            auflage(W2k, '~Schnittpunkt', punkte=[pt(0, 2, 3, '(0 | 2)', [0.45, 1.95], 'start')]),
            auflage(W2k, '~andere', punkte=[pt(4, 6, 5, '(4 | 6)', [3.7, 6.7], 'end')])),
         sz('Frage 5',
            'Die Wechselstelle ist eins. Der erste Fall gibt x gleich vier, das passt. Der zweite Fall gibt x gleich minus ein halb, '
            'das passt auch. Beide gehören dazu.',
            f(r'\fb{x \geq 1}:\quad 3x - 3 = x + 5 \;\Rightarrow\; x = 4\ \fc{\checkmark}', 290, 46, ein='~erste'),
            f(r'\fb{x \lt 1}:\quad -3x + 3 = x + 5 \;\Rightarrow\; x = -0.5\ \fc{\checkmark}', 400, 46, ein='~zweite'),
            f(r'\mathbb{L} = \{\fc{{-}0.5};\ \fc{4}\}', 530, 54, ein='~Beide')),
         sz('Merke',
            'Zum Mitnehmen: Jeder Fall hat eine Bedingung. Ein Kandidat zählt nur, wenn er sie erfüllt.',
            titel('Zum Mitnehmen', 250, 76),
            n('Jeder Fall hat eine Bedingung.|Ein Kandidat zählt nur,|wenn er sie erfüllt.', 400, 'blau', 46, ein=1.2)),
     ], [
         wahl('Frage 1', 'Für welche x gilt |x − 5| = x − 5?',
              ['für x ≥ 5', 'für x ≥ 0', 'für x ≥ −5'], 0,
              {0: 'Ja.', 1: 'Entscheidend ist der Term im Betrag: Wann ist x − 5 nicht negativ?', 2: 'Setz x = 0 ein: |−5| ist nicht −5.'},
              sprich='Für welche x ist Betrag von x minus fünf gleich x minus fünf?',
              rueck_sprich={1: 'Entscheidend ist der Term im Betrag: Wann ist x minus fünf nicht negativ?',
                            2: 'Setz x gleich null ein: Betrag von minus fünf ist nicht minus fünf.'}),
         wahl('Frage 2', '|x − 4| = 3x, Fall x ≥ 4: Die Rechnung gibt x = −2. Was folgt?',
              ['verwerfen', 'Lösung: −2', 'Lösung: 2'], 0,
              {0: 'Ja.', 1: 'Erfüllt −2 die Bedingung x ≥ 4?', 2: 'Die Rechnung gibt −2, nicht 2. Erfüllt −2 die Bedingung?'},
              sprich='Betrag von x minus vier gleich drei x, im Fall x mindestens vier: Die Rechnung gibt x gleich minus zwei. Was folgt?',
              rueck_sprich={1: 'Erfüllt minus zwei die Bedingung x mindestens vier?',
                            2: 'Die Rechnung gibt minus zwei, nicht zwei. Erfüllt minus zwei die Bedingung?'}, platz=1),
         wahl('Frage 3', 'Wie viele Lösungen hat |x| = x − 2?',
              ['keine', 'eine', 'zwei'], 0,
              {0: 'Ja.', 1: 'Prüf deinen Kandidaten gegen die Bedingung seines Falls.', 2: 'Rechne beide Fälle und prüf jeden Kandidaten.'},
              sprich='Wie viele Lösungen hat Betrag von x gleich x minus zwei?',
              rueck_sprich={1: 'Prüf deinen Kandidaten gegen die Bedingung seines Falls.', 2: 'Rechne beide Fälle und prüf jeden Kandidaten.'}),
         klick('Frage 4', 'Im Bild: y = |2x − 2| und y = x + 2. Tipp den Schnittpunkt an, der zum Fall x < 1 gehört.',
               [0, 2], 'Getroffen: (0 | 2).',
               [{'bei': [4, 6], 'text': 'Dieser gehört zum Fall x ≥ 1.', 'sprich': 'Dieser gehört zum Fall x mindestens eins.'},
                {'bei': [1, 0], 'text': 'Das ist die Wechselstelle, kein Schnittpunkt.', 'sprich': 'Das ist die Wechselstelle, kein Schnittpunkt.'}],
               NICHT_GANZ,
               sprich='Im Bild siehst du das V zu Betrag von zwei x minus zwei und die Gerade x plus zwei. '
                      'Tipp den Schnittpunkt an, der zum Fall x kleiner als eins gehört.',
               falsch_sprich=NICHT_GANZ),
         wahl('Frage 5', 'Löse |3x − 3| = x + 5. Welche Lösungsmenge?',
              ['𝕃 = {−0.5; 4}', '𝕃 = {4}', '𝕃 = {−4; 0.5}'], 0,
              {0: 'Ja.', 1: 'Prüf auch den Kandidaten aus dem Fall x < 1.', 2: 'Setz −4 ein: links 15, rechts 1.'},
              sprich='Löse Betrag von drei x minus drei gleich x plus fünf. Welche Lösungsmenge?',
              rueck_sprich={1: 'Prüf auch den Kandidaten aus dem Fall x kleiner als eins.', 2: 'Setz minus vier ein: links fünfzehn, rechts eins.'}),
     ], art='Kontrollclip', folge=4)

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
W3 = fenster(-10, 10, -160, 160, (-8, -6, -4, -2, 2, 4, 6, 8), (-120, -80, -40, 40, 80, 120))
clip('nullprodukt', 'Polynomgleichungen: Nullprodukt statt teilen',
     'Der Satz vom Nullprodukt löst (x + 1)(x − 2)(x² − 9) = 0 Faktor für Faktor. Bei x³ = 49x verliert, wer durch x teilt, '
     'eine Lösung — ausklammern findet alle.',
     ['Polynomgleichung', 'Nullprodukt', 'ausklammern', 'Faktorisieren'], [
         sz('Nullprodukt',
            'Ein Produkt ist genau dann null, wenn mindestens ein Faktor null ist. Das ist der Satz vom Nullprodukt. '
            'Steht eine Gleichung als Produkt gleich null da, zerfällt sie in kleine Gleichungen: Jeder Faktor wird einzeln null gesetzt.',
            titel('Satz vom Nullprodukt', 260, 76),
            f(r'A \cdot B = 0 \;\Leftrightarrow\; A = 0' + ODER + r'B = 0', 420, 54, ein='~mindestens'),
            n('Jeden Faktor einzeln null setzen.', 560, 'blau', 46, ein='~Jeder')),
         sz('Faktor für Faktor',
            'Klammer x plus eins, mal Klammer x minus zwei, mal Klammer x Quadrat minus neun, gleich null. '
            'Der erste Faktor wird null bei minus eins. Der zweite bei zwei. Der dritte bei drei und bei minus drei. '
            'Das sind vier Lösungen.',
            f(r'(x + 1)(x - 2)(x^2 - 9) = 0', 270, 54, ein=0.3),
            f(r'x + 1 = 0 \;\Rightarrow\; x = \fc{{-}1}', 390, 50, ein='~erste'),
            f(r'x - 2 = 0 \;\Rightarrow\; x = \fc{2}', 480, 50, ein='~zweite'),
            f(r'x^2 - 9 = 0 \;\Rightarrow\; x = \fc{3}' + ODER + r'x = \fc{{-}3}', 570, 50, ein='~dritte'),
            f(r'\mathbb{L} = \{\fc{{-}3};\ \fc{{-}1};\ \fc{2};\ \fc{3}\}', 700, 52, ein='~Das sind')),
         sz('Faktoren ohne Beitrag',
            'Nicht jeder Faktor liefert etwas. x Quadrat plus vier wird nie null, denn ein Quadrat ist nie negativ. '
            'Und ein Faktor im Quadrat, wie Klammer x minus eins im Quadrat, liefert seine Lösung nur einmal.',
            f(r'(x^2 + 4)(x - 1)^2(x + 3) = 0', 270, 54, ein=0.3),
            n('@x^2 + 4 = 0@: keine reelle Lösung', 400, 'rot', 44, ein='~nie null'),
            n('@(x - 1)^2 = 0@: nur @x = 1@', 490, 'blau', 44, ein='~nur einmal-1.2'),
            f(r'\mathbb{L} = \{\fc{{-}3};\ \fc{1}\}', 620, 54, ein='~nur einmal+0.8')),
         sz('Nicht teilen',
            'Jetzt x hoch drei gleich neunundvierzig x. Verlockend wäre, beide Seiten durch x zu teilen. Dann bleibt x Quadrat gleich neunundvierzig, '
            'also sieben und minus sieben. Aber auch die Null erfüllt die Gleichung. Diese Lösung ist beim Teilen verloren gegangen, '
            'denn durch null darf man nicht teilen.',
            f(r'x^3 = 49x', 270, 60, ein=0.3),
            f(r'\fd{\mid\ : x}', 270, 50, ein='~Verlockend', x=OX),
            f(r'x^2 = 49 \;\Rightarrow\; x = \pm 7', 390, 54, ein='~Dann'),
            f(r'x = 0:\quad 0^3 = 49 \cdot 0 \quad \fc{\checkmark}', 520, 50, ein='~Aber'),
            n('Beim Teilen durch @x@|geht @x = 0@ verloren.', 650, 'rot', 46, ein='~verloren-0.8')),
         sz('Ausklammern',
            'Richtig geht es so: alles auf eine Seite, dann ausklammern. x hoch drei minus neunundvierzig x gleich null. '
            'x mal Klammer x Quadrat minus neunundvierzig gleich null. Jetzt gilt das Nullprodukt: x gleich null, oder x Quadrat gleich neunundvierzig. '
            'Das Bild bestätigt die drei Lösungen als Nullstellen.',
            f(r'x^3 - 49x = 0', 270, 56, ein='~alles'),
            f(r'\fb{x}\,(x^2 - 49) = 0', 380, 56, ein='~ausklammern'),
            f(r'x = 0' + ODER + r'x^2 = 49', 490, 52, ein='~Nullprodukt'),
            f(r'\mathbb{L} = \{\fc{{-}7};\ \fc{0};\ \fc{7}\}', 620, 54, ein='~Nullprodukt+3.2'),
            graf(W3, kurven=[dict(formel='x**3-49*x', farbe=1)],
                 punkte=[pt(-7, 0, 3, '−7', [-8, 21], 'middle', ein='~Bild'), pt(0, 0, 3, '0', [0.9, 21], 'middle', ein='~Bild'),
                         pt(7, 0, 3, '7', [6.1, 21], 'middle', ein='~Bild')], ein='~Bild-0.6')),
         sz('Weiter zerlegen',
            'Bleibt nach dem Ausklammern ein quadratischer Faktor, wird er weiter zerlegt. x hoch drei minus x Quadrat minus sechs x '
            'gleich null. Zuerst x ausklammern. Der Rest zerfällt mit dem Zweiklammersatz in x minus drei und x plus zwei. '
            'Die Lösungen sind minus zwei, null und drei.',
            f(r'x^3 - x^2 - 6x = 0', 270, 56, ein=0.8),
            f(r'\fb{x}\,(x^2 - x - 6) = 0', 390, 56, ein='~Zuerst'),
            f(r'\fb{x}\,(x - 3)(x + 2) = 0', 510, 56, ein='~Rest'),
            f(r'\mathbb{L} = \{\fc{{-}2};\ \fc{0};\ \fc{3}\}', 640, 54, ein='~Lösungen')),
         sz('Merke',
            'Zum Mitnehmen: Alles auf eine Seite, sodass rechts null steht. Ausklammern und faktorisieren. '
            'Jeden Faktor null setzen. Und nie durch einen Term mit x teilen.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. alles auf eine Seite: @\\ldots = 0@', 380, 'blau', 46, ein='~Alles'),
            n('2. ausklammern, faktorisieren', 470, 'blau', 46, ein='~Ausklammern'),
            n('3. jeden Faktor null setzen', 560, 'blau', 46, ein='~Jeden'),
            n('nie durch einen Term mit @x@ teilen', 670, 'rot', 46, ein='~nie')),
         JETZT_DU,
     ], folge=5)

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
W3k = fenster(-4, 5, -5, 8, (-3, -2, -1, 1, 2, 3, 4), (-4, -2, 2, 4, 6))
clip('kontrolle-nullprodukt', 'Polynomgleichungen: Kontrollfragen zum Nullprodukt',
     'Fünf Fragen: die Gleichung zu gegebenen Lösungen, ein Faktor ohne Nullstelle, der erste Schritt bei x³ = 16x, '
     'eine doppelte Lösung und ein Zahlfaktor.',
     ['Polynomgleichung', 'Nullprodukt', 'ausklammern', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zu jeder Lösung gehört ein Faktor, der dort null wird: x plus zwei, x und x minus fünf.',
            f(r'x = \fc{{-}2}:\ (x + 2) \qquad x = \fc{0}:\ x \qquad x = \fc{5}:\ (x - 5)', 300, 42, ein='~Zu jeder'),
            f(r'x\,(x + 2)(x - 5) = 0', 430, 54, ein='~null wird+0.8')),
         sz('Frage 2',
            'x plus sechs wird null bei minus sechs. x Quadrat plus fünf wird nie null. Es bleibt bei einer Lösung.',
            f(r'x + 6 = 0 \;\Rightarrow\; x = \fc{{-}6}', 300, 52, ein='~wird null'),
            f(r'x^2 + 5 = 0 \quad \fd{\text{keine reelle Lösung}}', 410, 50, ein='~nie'),
            f(r'\mathbb{L} = \{\fc{{-}6}\}', 530, 54, ein='~bleibt')),
         sz('Frage 3',
            'Alles auf eine Seite und x ausklammern. So bleibt die Lösung null erhalten. Dazu kommen vier und minus vier.',
            f(r'x^3 - 16x = 0', 290, 54, ein='~Alles'),
            f(r'\fb{x}\,(x^2 - 16) = 0', 400, 54, ein='~ausklammern'),
            f(r'\mathbb{L} = \{\fc{{-}4};\ \fc{0};\ \fc{4}\}', 530, 54, ein='~Dazu')),
         sz('Frage 4',
            'Der Faktor x minus zwei steht im Quadrat. Seine Nullstelle zwei zählt doppelt. Im Bild berührt die Kurve dort '
            'die x-Achse nur, bei minus eins durchquert sie die Achse.',
            f(r'(x + 1)\,\fb{(x - 2)^2} = 0', 290, 54, ein='~Der Faktor'),
            n('@x = \\fc{2}@: vom Faktor im Quadrat|(doppelte Nullstelle, in @\\mathbb{L}@ nur einmal)', 410, 'gruen', 44, ein='~Seine'),
            n('@x = -1@: einfache Lösung', 560, 'blau', 44, ein='~durchquert-0.8'),
            graf(W3k, ein=0.05),
            auflage(W3k, '~Im Bild', kurven=[dict(formel='(x+1)*(x-2)**2', farbe=1)], punkte=[pt(2, 0, 3), pt(-1, 0, 1)])),
         sz('Frage 5',
            'Die Zahl drei wird nie null, sie liefert nichts. Die Faktoren x, x minus zwei und x plus sieben liefern null, zwei und minus sieben.',
            f(r'\fd{3} \cdot x \cdot (x - 2)(x + 7) = 0', 300, 54, ein='~Die Zahl'),
            f(r'\mathbb{L} = \{\fc{{-}7};\ \fc{0};\ \fc{2}\}', 430, 54, ein='~liefern')),
         sz('Merke',
            'Zum Mitnehmen: Jeden Faktor null setzen. Faktoren ohne Nullstelle liefern nichts. Nie durch x teilen.',
            titel('Zum Mitnehmen', 250, 76),
            n('jeden Faktor null setzen|Faktoren ohne Nullstelle liefern nichts|nie durch @x@ teilen', 400, 'blau', 44, ein=1.2)),
     ], [
         wahl('Frage 1', '𝕃 = {−2; 0; 5}: Welche Gleichung passt?',
              ['x(x + 2)(x − 5) = 0', 'x(x − 2)(x + 5) = 0', '(x + 2)(x − 5) = 0'], 0,
              {0: 'Ja.', 1: 'Setz −2 ein: Wird ein Faktor null?', 2: 'Welcher Faktor wird bei x = 0 null?'},
              sprich='Welche Gleichung hat genau die Lösungen minus zwei, null und fünf?',
              rueck_sprich={1: 'Setz minus zwei ein: Wird ein Faktor null?', 2: 'Welcher Faktor wird bei x gleich null null?'}, platz=0),
         wahl('Frage 2', 'Wie viele reelle Lösungen hat (x + 6)(x² + 5) = 0?',
              ['eine', 'drei', 'keine'], 0,
              {0: 'Ja.', 1: 'Wann wäre x² + 5 null?', 2: 'Es genügt, dass ein Faktor null wird.'},
              sprich='Wie viele reelle Lösungen hat Klammer x plus sechs, mal Klammer x Quadrat plus fünf, gleich null?',
              rueck_sprich={1: 'Wann wäre x Quadrat plus fünf null?', 2: 'Es genügt, dass ein Faktor null wird.'}),
         wahl('Frage 3', 'x³ = 16x: Wie beginnst du?',
              ['−16x, dann x ausklammern', 'durch x teilen', 'dritte Wurzel ziehen'], 0,
              {0: 'Ja.', 1: 'Dann geht x = 0 verloren.', 2: 'Rechts steht keine Zahl, sondern ein Term mit x.'},
              sprich='x hoch drei gleich sechzehn x: Wie beginnst du?',
              rueck_sprich={1: 'Dann geht x gleich null verloren.', 2: 'Rechts steht keine Zahl, sondern ein Term mit x.'}, platz=1),
         klick('Frage 4', '(x + 1)(x − 2)² = 0: Welche Lösung kommt vom Faktor im Quadrat? Tipp sie auf der x-Achse an.',
               [2, 0], 'Getroffen: x = 2.',
               [{'bei': [-1, 0], 'text': 'Das ist die einfache Lösung: Ihr Faktor steht nicht im Quadrat.',
                 'sprich': 'Das ist die einfache Lösung: Ihr Faktor steht nicht im Quadrat.'},
                {'bei': [-2, 0], 'text': 'Vorzeichen: (x − 2) wird bei x = 2 null.', 'sprich': 'Vorzeichen. x minus zwei wird bei x gleich zwei null.'}],
               NICHT_GANZ,
               sprich='Klammer x plus eins, mal Klammer x minus zwei im Quadrat, gleich null: Welche Lösung kommt vom Faktor im Quadrat? '
                      'Tipp sie auf der x-Achse an.',
               falsch_sprich=NICHT_GANZ),
         wahl('Frage 5', 'Welche Lösungsmenge hat 3x(x − 2)(x + 7) = 0?',
              ['𝕃 = {−7; 0; 2}', '𝕃 = {−7; 2}', '𝕃 = {−7; 2; 3}'], 0,
              {0: 'Ja.', 1: 'Auch der Faktor x kann null sein.', 2: 'Die Zahl 3 wird nie null. Und der Faktor x?'},
              sprich='Welche Lösungsmenge hat drei x, mal Klammer x minus zwei, mal Klammer x plus sieben, gleich null?',
              rueck_sprich={1: 'Auch der Faktor x kann null sein.', 2: 'Die Zahl drei wird nie null. Und der Faktor x?'}),
     ], art='Kontrollclip', folge=6)

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
X4a, S4a = strahl(-2, 7, 4.6)
X4b, S4b = strahl(-6, 6, 4.6)
X4c, S4c = strahl(-4, 8, 4.6)
clip('ungleichung', 'Ungleichungen: Wann dreht das Zeichen?',
     'Lineare Ungleichungen löst man wie Gleichungen — nur dreht das Zeichen beim Multiplizieren und Teilen mit einer '
     'negativen Zahl. Betragsungleichungen liest man als Abstand: dazwischen oder ausserhalb.',
     ['Ungleichung', 'Intervall', 'Betragsungleichung', 'Relationszeichen'], [
         sz('Viele Lösungen',
            'Eine Ungleichung hat meist nicht eine Lösung, sondern unendlich viele. Zwei x plus eins kleiner als sieben. '
            'Umformen wie bei einer Gleichung: minus eins, dann durch zwei. x ist kleiner als drei. '
            'Die Lösungsmenge ist ein Intervall: alle Zahlen links von drei. Die Drei selbst gehört nicht dazu, darum zeigt die Klammer nach aussen.',
            f(r'2x + 1 \lt 7', 250, 56, ein=0.8),
            op('-1', 250, '~Umformen+2.6'),
            f(r'2x \lt 6', 340, 56, ein='~Umformen+3.2'),
            op(':2', 340, '~dann'),
            f(r'x \lt 3', 430, 56, ein='~dann+0.9'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{3}[', 560, 54, ein='~Intervall'),
            bild(*(S4a + stueck(X4a, 4.6, None, 3, False, False, '~Intervall+0.8')), ein='~Intervall')),
         sz('Das Zeichen dreht',
            'Vorsicht bei negativen Zahlen. Zwei ist kleiner als fünf. Multipliziert man beide Seiten mit minus eins, '
            'werden die Zahlen am Nullpunkt gespiegelt: Minus zwei liegt jetzt rechts von minus fünf. Aus kleiner wird grösser.',
            f(r'\fa{2} \lt \fb{5}', 280, 64, ein='~kleiner-0.8'),
            op(r'\cdot (-1)', 280, '~Multipliziert', 46),
            f(r'\fa{-2} \gt \fb{-5}', 420, 64, ein='~liegt'),
            n('Mal oder durch eine negative Zahl:|Das Zeichen dreht.', 580, 'rot', 46, ein='~Aus'),
            bild(*(S4b + [dict(art='kreis', m=[X4b(2), 4.6], r=0.19, farbe=1, fuellung=1,
                               bewegung=[['~gespiegelt-0.4', {}], ['~gespiegelt+1.6', {'m': [X4b(-2), 4.6]}]]),
                          dict(art='kreis', m=[X4b(5), 4.6], r=0.19, farbe=2, fuellung=1,
                               bewegung=[['~gespiegelt-0.4', {}], ['~gespiegelt+1.6', {'m': [X4b(-5), 4.6]}]])]), ein=0.3)),
         sz('Beispiel',
            'Fünf minus zwei x kleiner als elf. Minus fünf: Minus zwei x ist kleiner als sechs. Jetzt wird durch minus zwei geteilt, '
            'und das Zeichen dreht: x ist grösser als minus drei. Ein Testwert bestätigt es: Die Null liegt in der Lösungsmenge, '
            'und fünf ist wirklich kleiner als elf.',
            f(r'5 - 2x \lt 11', 250, 56, ein=0.3),
            op('-5', 250, '~Minus#2'),
            f(r'-2x \lt 6', 340, 56, ein='~Minus#3'),
            op(r':(-2)', 340, '~Jetzt'),
            f(r'x \fd{\gt} -3', 430, 56, ein='~dreht'),
            f(r'\mathbb{L} = \,]\fc{{-}3};\ {+}\infty[', 540, 54, ein='~dreht+2.4'),
            n('Test mit @x = 0@: @5 - 0 \\lt 11@ stimmt', 660, 'gruen', 44, ein='~Testwert')),
         sz('Betrag kleiner',
            'Betragsungleichungen liest man als Abstand. Betrag von x minus zwei kleiner oder gleich drei heisst: '
            'x ist von zwei höchstens drei entfernt. Das sind alle Zahlen von minus eins bis fünf. '
            'Die Ränder gehören dazu, die Klammern zeigen nach innen.',
            f(r'|x - 2| \leq 3', 260, 58, ein='~Betrag'),
            n('Abstand zu @2@ höchstens @3@', 370, 'blau', 44, ein='~heisst'),
            f(r'-1 \leq x \leq 5', 480, 54, ein='~alle'),
            f(r'\mathbb{L} = [\fc{{-}1};\ \fc{5}]', 600, 56, ein='~Ränder'),
            bild(*(S4c + [dict(art='kreis', m=[X4c(2), 4.6], r=0.14, farbe=2, fuellung=1, ein='~heisst'),
                          ST((X4c(-1), 5.6), (X4c(2), 5.6), 2, 4, ein='~höchstens'), TX(X4c(0.5), 5.95, '3', 2, 32, ein='~höchstens'),
                          ST((X4c(2), 5.6), (X4c(5), 5.6), 2, 4, ein='~höchstens'), TX(X4c(3.5), 5.95, '3', 2, 32, ein='~höchstens')]
                   + stueck(X4c, 4.6, -1, 5, True, True, '~alle')), ein=0.3)),
         sz('Betrag grösser',
            'Dreht man das Zeichen um, bleibt das Äussere übrig. Betrag von x minus zwei grösser als drei heisst: '
            'weiter als drei von zwei entfernt. Das ist links von minus eins oder rechts von fünf. '
            'Die Lösungsmenge besteht aus zwei Stücken. Das Zeichen dazwischen heisst Vereinigung.',
            f(r'|x - 2| \gt 3', 260, 58, ein='~Betrag'),
            f(r'x \lt -1' + ODER + r'x \gt 5', 390, 52, ein='~links'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}1}[' + VER + r']\fc{5};\ {+}\infty[', 520, 46, ein='~Stücken'),
            n('@\\cup@: Vereinigung', 640, 'blau', 44, ein='~Vereinigung-0.4'),
            bild(*(S4c + [dict(art='kreis', m=[X4c(2), 4.6], r=0.14, farbe=2, fuellung=1)]
                   + stueck(X4c, 4.6, None, -1, False, False, '~links') + stueck(X4c, 4.6, 5, None, False, False, '~rechts')), ein=0.3)),
         sz('Merke',
            'Zum Mitnehmen: Umformen wie bei Gleichungen. Beim Multiplizieren oder Teilen mit einer negativen Zahl dreht das Zeichen. '
            'Betrag kleiner heisst dazwischen, Betrag grösser heisst ausserhalb.',
            titel('Zum Mitnehmen', 250, 76),
            n('mal oder durch eine negative Zahl:|Das Zeichen dreht.', 380, 'rot', 46, ein='~Beim'),
            f(r'|x - m| \leq r: \quad m - r \leq x \leq m + r', 540, 46, ein='~dazwischen-0.8'),
            n('(für @r \\gt 0@)', 730, 'blau', 38, ein='~ausserhalb-0.8'),
            f(r'|x - m| \gt r: \quad x \lt m - r' + ODER + r'x \gt m + r', 640, 46, ein='~ausserhalb-0.8')),
         JETZT_DU_STRAHL,
     ], folge=7)

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
W4k = fenster(-0.6, 6.4, -2, 2, (1, 2, 3, 4, 5, 6), (-1, 1))        # breit und flach wie W1k (BREIT, TOL_ACHSE)


def klamD(x, rechts, ein, hy=0.5, dx=0.16, farbe=3, dicke=6):
    """Intervallklammer in den Koordinaten eines Achsenbilds (wie klam am Zahlenstrahl)."""
    d = dx if rechts else -dx
    return [ST((x, -hy), (x, hy), farbe, dicke, ein=ein), ST((x, hy), (x + d, hy), farbe, dicke, ein=ein),
            ST((x, -hy), (x + d, -hy), farbe, dicke, ein=ein)]
X4k, S4k = strahl(-7, 5, 4.6)
clip('kontrolle-ungleichung', 'Ungleichungen: Kontrollfragen zu Zeichen und Intervallen',
     'Fünf Fragen: durch eine negative Zahl teilen, die Lösungsmenge als Intervall, ein Minus vor dem x, '
     'der Rand von |x − 3| ≤ 2 und die zwei Stücke von |x + 1| > 4.',
     ['Ungleichung', 'Intervall', 'Betragsungleichung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Geteilt wird durch minus vier, eine negative Zahl. Das Zeichen dreht: x ist kleiner als minus drei.',
            f(r'-4x \gt 12', 290, 58, ein='~Geteilt'),
            op(r':(-4)', 290, '~Geteilt+0.8'),
            f(r'x \fd{\lt} -3', 410, 58, ein='~dreht')),
         sz('Frage 2',
            'Plus zwei, dann durch drei: x ist kleiner oder gleich vier. Die Vier gehört dazu, die Klammer zeigt nach innen.',
            f(r'3x - 2 \leq 10 \;\Rightarrow\; 3x \leq 12 \;\Rightarrow\; x \leq 4', 300, 46, ein='~Plus'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{4}]', 430, 56, ein='~gehört')),
         sz('Frage 3',
            'Minus sieben gibt minus x grösser oder gleich minus fünf. Mal minus eins, und das Zeichen dreht: x ist kleiner oder gleich fünf.',
            f(r'7 - x \geq 2', 280, 56, ein=0.6),
            op('-7', 280, '~Minus+0.6'),
            f(r'-x \geq -5', 380, 56, ein='~gibt'),
            op(r'\cdot (-1)', 380, '~Mal', 46),
            f(r'x \fd{\leq} 5', 480, 56, ein='~dreht')),
         sz('Frage 4',
            'Die Mitte ist drei, der Abstand höchstens zwei. Die Lösungsmenge reicht von eins bis fünf. Der linke Rand ist eins.',
            f(r'|x - 3| \leq 2', 290, 56, ein='~Die Mitte'),
            f(r'\mathbb{L} = [\fc{1};\ 5]', 410, 56, ein='~reicht'),
            graf(W4k, ein=0.05, **BREIT),
            auflage(W4k, '~reicht', figuren=[ST((1, 0), (5, 0), 3, 9)] + klamD(1, True, 0.05) + klamD(5, False, 0.05)
                    + [TX(3, 0.95, 'Mitte 3', 2, 32), ST((3, -0.18), (3, 0.6), 2, 4)], **BREIT),
            auflage(W4k, '~linke', figuren=[TX(1, 1.25, 'linker Rand: 1', 3, 34)] + klamD(1, True, 0.05, dicke=10), **BREIT)),
         sz('Frage 5',
            'Gesucht ist ein Abstand zu minus eins von mehr als vier. Das ist links von minus fünf oder rechts von drei.',
            f(r'|x + 1| \gt 4', 280, 56, ein='~Gesucht'),
            f(r'x \lt -5' + ODER + r'x \gt 3', 400, 52, ein='~links'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}5}[' + VER + r']\fc{3};\ {+}\infty[', 520, 46, ein='~rechts'),
            bild(*(S4k + [dict(art='kreis', m=[X4k(-1), 4.6], r=0.14, farbe=2, fuellung=1)]
                   + stueck(X4k, 4.6, None, -5, False, False, '~links') + stueck(X4k, 4.6, 3, None, False, False, '~rechts')), ein='~Gesucht')),
         sz('Merke',
            'Zum Mitnehmen: Negative Zahl, Zeichen dreht. Kleiner oder gleich: Rand gehört dazu. Betrag grösser: zwei Stücke.',
            titel('Zum Mitnehmen', 250, 76),
            n('negative Zahl: Zeichen dreht|@\\leq@ und @\\geq@: Rand gehört dazu|Betrag grösser: zwei Stücke', 400, 'blau', 44, ein=1.2)),
     ], [
         wahl('Frage 1', '−4x > 12: Was folgt?',
              ['x < −3', 'x > −3', 'x < 3'], 0,
              {0: 'Ja.', 1: 'Du teilst durch eine negative Zahl. Was geschieht mit dem Zeichen?', 2: '12 : (−4) ist negativ.'},
              sprich='Minus vier x grösser als zwölf: Was folgt?',
              rueck_sprich={1: 'Du teilst durch eine negative Zahl. Was geschieht mit dem Zeichen?', 2: 'Zwölf geteilt durch minus vier ist negativ.'}),
         wahl('Frage 2', 'Welches Intervall ist die Lösungsmenge von 3x − 2 ≤ 10?',
              [']−∞; 4]', ']−∞; 4[', '[4; +∞['], 0,
              {0: 'Ja.', 1: 'Erfüllt x = 4 die Ungleichung?', 2: 'Setz x = 5 ein: 13 ≤ 10 ist falsch.'},
              sprich='Welches Intervall ist die Lösungsmenge von drei x minus zwei kleiner oder gleich zehn?',
              rueck_sprich={1: 'Erfüllt x gleich vier die Ungleichung?', 2: 'Setz x gleich fünf ein: dreizehn kleiner oder gleich zehn ist falsch.'}),
         wahl('Frage 3', '7 − x ≥ 2: Welche x erfüllen die Ungleichung?',
              ['x ≤ 5', 'x ≥ 5', 'x ≤ −5'], 0,
              {0: 'Ja.', 1: 'Test mit x = 6: 7 − 6 = 1. Ist das ≥ 2?', 2: 'Test mit x = 0: 7 ≥ 2 stimmt. Liegt 0 in deiner Menge?'},
              sprich='Sieben minus x grösser oder gleich zwei: Welche x erfüllen die Ungleichung?',
              rueck_sprich={1: 'Teste mit x gleich sechs: Sieben minus sechs ist eins. Ist das mindestens zwei?',
                            2: 'Teste mit x gleich null: Sieben ist mindestens zwei. Liegt null in deiner Menge?'}),
         klick('Frage 4', '|x − 3| ≤ 2: Tipp den linken Rand der Lösungsmenge auf der x-Achse an.',
               [1, 0], 'Getroffen: x = 1.',
               [{'bei': [5, 0], 'text': 'Das ist der rechte Rand.', 'sprich': 'Das ist der rechte Rand.'},
                {'bei': [-1, 0], 'text': 'Die Mitte ist 3: Geh von dort 2 nach links.', 'sprich': 'Die Mitte ist drei: Geh von dort zwei nach links.'},
                {'bei': [3, 0], 'text': 'Das ist die Mitte. Der Rand liegt 2 daneben.', 'sprich': 'Das ist die Mitte. Der Rand liegt zwei daneben.'}],
               NICHT_GANZ, tol=TOL_ACHSE,
               sprich='Betrag von x minus drei kleiner oder gleich zwei: Tipp den linken Rand der Lösungsmenge auf der x-Achse an.',
               falsch_sprich=NICHT_GANZ),
         wahl('Frage 5', 'Für welche x gilt |x + 1| > 4?',
              ['x < −5 oder x > 3', '−5 < x < 3', 'x < −3 oder x > 5'], 0,
              {0: 'Ja.', 1: 'Test mit x = 0: |1| > 4 ist falsch.', 2: 'Die Mitte ist −1, nicht 1.'},
              sprich='Für welche x gilt Betrag von x plus eins grösser als vier?',
              rueck_sprich={1: 'Teste mit x gleich null: Betrag von eins grösser als vier ist falsch.', 2: 'Die Mitte ist minus eins, nicht eins.'}),
     ], art='Kontrollclip', folge=8)

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
W5 = fenster(-5, 4, -4, 8, (-4, -3, -2, -1, 1, 2, 3), (-2, 2, 4, 6))
G, T5 = 3, 5
clip('vorzeichentabelle', 'Nichtlineare Ungleichungen: die Vorzeichentabelle',
     'Wo ist ein Produkt positiv, wo negativ? Die Vorzeichentabelle löst (x + 2)(x − 1) > 0, zeigt, dass ein Faktor im '
     'Quadrat das Vorzeichen nicht wechselt, und schliesst bei Bruchungleichungen die Nullstelle des Nenners aus.',
     ['Ungleichung', 'Vorzeichentabelle', 'Bruchungleichung', 'Vielfachheit'], [
         sz('Nicht multiplizieren',
            'Bei Ungleichungen mit Produkten oder Brüchen hilft Umformen allein nicht weiter. Man darf nicht mit einem Term '
            'multiplizieren oder durch ihn teilen, wenn man sein Vorzeichen nicht kennt: Man wüsste nicht, ob das Zeichen dreht. '
            'Stattdessen fragt man: Wo ist das Produkt positiv, wo negativ?',
            f(r'(x + 2)(x - 1) \gt 0', 280, 58, ein=0.4),
            n('Nie mit einem Term multiplizieren|oder durch ihn teilen,|dessen Vorzeichen unbekannt ist.', 410, 'rot', 44, ein='~Man darf'),
            n('Wo ist das Produkt positiv,|wo negativ?', 640, 'blau', 46, ein='~Stattdessen')),
         sz('Die Tabelle',
            'Klammer x plus zwei, mal Klammer x minus eins, grösser als null. Die Nullstellen minus zwei und eins teilen den '
            'Zahlenstrahl in drei Abschnitte. Der Faktor x plus zwei ist links von minus zwei negativ, danach positiv. '
            'Der Faktor x minus eins ist links von eins negativ, danach positiv. Nun das Produkt: Minus mal minus gibt plus, '
            'plus mal minus gibt minus, plus mal plus gibt plus.',
            f(r'(x + 2)(x - 1) \gt 0', 260, 54, ein=0.3),
            n('Nullstellen: @-2@ und @1@', 380, 'blau', 44, ein='~Nullstellen'),
            n('drei Abschnitte', 460, 'blau', 44, ein='~Abschnitte-0.5'),
            n('@(-)\\cdot(-) = (+)@|@(+)\\cdot(-) = (-)@|@(+)\\cdot(+) = (+)@', 560, 'blau', 42, ein='~Nun'),
            bild(*vtab(['x < −2', '−2 < x < 1', 'x > 1'],
                       [('x + 2', '−++', ['~Der Faktor+1.6', '~danach', '~danach'], [T5] * 3),
                        ('x − 1', '−−+', ['~Der Faktor#2+1.6', '~Der Faktor#2+1.6', '~danach#2'], [T5] * 3),
                        ('Produkt', '+−+', ['~gibt', '~gibt#2', '~gibt#3'], [G, T5, G])], '~teilen'), ein='~teilen-0.3')),
         sz('Ablesen',
            'Gesucht ist grösser als null, also die Abschnitte mit Plus: links von minus zwei und rechts von eins. '
            'Die Nullstellen selbst gehören nicht dazu, denn dort ist das Produkt null. '
            'Im Bild liegt die Parabel genau dort über der x-Achse.',
            f(r'(x + 2)(x - 1) \gt 0', 260, 54, ein=0.3),
            f(r'x \lt -2' + ODER + r'x \gt 1', 390, 52, ein='~links'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}2}[' + VER + r']\fc{1};\ {+}\infty[', 520, 46, ein='~Nullstellen'),
            dict(bild(*vtab(['x < −2', '−2 < x < 1', 'x > 1'],
                            [('x + 2', '−++', [0.05] * 3, [T5] * 3),
                             ('x − 1', '−−+', [0.05] * 3, [T5] * 3),
                             ('Produkt', '+−+', [0.05] * 3, [G, T5, G])], 0.05), ein=0.05), aus='~Im Bild-0.7'),
            graf(W5, kurven=[dict(formel='(x+2)*(x-1)', farbe=1, ein='~Im Bild'),
                             dict(formel='(x+2)*(x-1)', farbe=3, dicke=7, bis=-2, ein='~über'),
                             dict(formel='(x+2)*(x-1)', farbe=3, dicke=7, von=1, ein='~über')],
                 punkte=[pt(-2, 0, 5, '−2', [-2.45, -0.8], 'middle', ein='~Im Bild'), pt(1, 0, 5, '1', [1.4, -0.8], 'middle', ein='~Im Bild')], ein='~Im Bild-0.4')),
         sz('Faktor im Quadrat',
            'Ein Faktor im Quadrat wechselt sein Vorzeichen nicht. Klammer x minus eins im Quadrat, mal Klammer x plus zwei, '
            'kleiner als null. Das Quadrat ist überall positiv, nur bei eins ist es null. Das Vorzeichen bestimmt allein '
            'der Faktor x plus zwei: negativ links von minus zwei. Bei eins wechselt das Produkt sein Vorzeichen nicht.',
            f(r'(x - 1)^2\,(x + 2) \lt 0', 260, 54, ein=0.8),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}2}[', 400, 54, ein='~negativ+1.5'),
            n('Bei @x = 1@: kein Vorzeichenwechsel', 530, 'blau', 44, ein='~Bei eins#2'),
            bild(*vtab(['x < −2', '−2 < x < 1', 'x > 1'],
                       [('(x − 1)²', '+++', ['~überall'] * 3, [T5] * 3),
                        ('x + 2', '−++', ['~allein'] * 3, [T5] * 3),
                        ('Produkt', '−++', ['~negativ'] * 3, [G, T5, T5])], '~Klammer'), ein='~Klammer-0.2')),
         sz('Bruch',
            'Ein Bruch hat dasselbe Vorzeichen wie das Produkt aus Zähler und Nenner. x plus eins, geteilt durch x minus zwei, '
            'grösser oder gleich null. Die Tabelle zeigt Plus links von minus eins und rechts von zwei. '
            'Bei minus eins ist der Bruch null: Das gehört dazu. Bei zwei ist der Nenner null: Dort ist der Bruch nicht definiert, '
            'die Zwei bleibt ausgeschlossen.',
            f(r'\dfrac{x + 1}{x - 2} \geq 0', 270, 52, ein=0.8),
            n('@x = -1@: Bruch ist @0@, gehört dazu', 420, 'gruen', 42, ein='~Bei minus'),
            n('@x = 2@: nicht definiert', 500, 'rot', 42, ein='~Nenner#2-0.6'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}1}]' + VER + r']\fc{2};\ {+}\infty[', 620, 46, ein='~ausgeschlossen-1.0'),
            bild(*vtab(['x < −1', '−1 < x < 2', 'x > 2'],
                       [('x + 1', '−++', ['~Tabelle'] * 3, [T5] * 3),
                        ('x − 2', '−−+', ['~Tabelle'] * 3, [T5] * 3),
                        ('Bruch', '+−+', ['~Plus#2'] * 3, [G, T5, G])], '~geteilt'), ein='~geteilt-0.2')),
         sz('Der Fehler',
            'Wer stattdessen mit dem Nenner multipliziert, erhält x plus eins grösser oder gleich null, also x mindestens minus eins. '
            'Das ist falsch: Die Null liegt darin, aber null eingesetzt gibt minus ein halb. '
            'Und steht rechts nicht null, bringt man zuerst alles nach links und auf einen Bruch.',
            f(r'\dfrac{x + 1}{x - 2} \geq 0', 270, 50, ein=0.3),
            f(r'\fd{\mid \cdot (x - 2)}', 270, 46, ein='~Wer', x=OX),
            f2(r'x + 1 \geq 0 \;\Rightarrow\; x \geq -1', r' \quad \fd{\text{falsch}}', 410, 48, '~erhält', '~falsch'),
            f(r'x = 0:\quad \dfrac{0 + 1}{0 - 2} = -0.5 \quad \fd{\lt 0}', 530, 46, ein='~liegt darin'),
            n('Rechts nicht @0@? Erst alles nach links|und auf einen Bruch bringen.', 680, 'blau', 44, ein='~Und')),
         sz('Merke',
            'Zum Mitnehmen: Rechts muss null stehen. Die Nullstellen von jedem Faktor bestimmen, die Tabelle ausfüllen, '
            'die Abschnitte ablesen. Nullstellen des Nenners gehören nie dazu.',
            titel('Zum Mitnehmen', 250, 76),
            n('1. rechts muss @0@ stehen', 370, 'blau', 46, ein='~Rechts'),
            n('2. Nullstellen von jedem Faktor', 450, 'blau', 46, ein='~Nullstellen'),
            n('3. Tabelle ausfüllen, Abschnitte ablesen', 530, 'blau', 46, ein='~Tabelle'),
            n('Nullstellen des Nenners gehören nie dazu.', 650, 'rot', 46, ein='~Nenners-0.8')),
         JETZT_DU_TAB,
     ], folge=9)

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
W5k = fenster(-4, 4, -6, 6, (-3, -2, -1, 1, 2, 3), (-4, -2, 2, 4))
clip('kontrolle-vorzeichentabelle', 'Nichtlineare Ungleichungen: Kontrollfragen zur Vorzeichentabelle',
     'Fünf Fragen: ein Produkt kleiner als null, x² ≥ 9, der Vorzeichenwechsel bei einem doppelten Faktor, '
     'die Ränder einer Bruchungleichung und die Ungleichung zu einer gegebenen Lösungsmenge.',
     ['Ungleichung', 'Vorzeichentabelle', 'Bruchungleichung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Nullstellen sind minus vier und zwei. Dazwischen ist ein Faktor positiv und einer negativ: Das Produkt ist negativ.',
            f(r'(x - 2)(x + 4) \lt 0', 280, 54, ein='~Die Nullstellen'),
            f(r'\mathbb{L} = \,]\fc{{-}4};\ \fc{2}[', 410, 56, ein='~Produkt'),
            bild(*vtab(['x < −4', '−4 < x < 2', 'x > 2'],
                       [('x + 4', '−++', ['~Dazwischen'] * 3, [T5] * 3),
                        ('x − 2', '−−+', ['~Dazwischen'] * 3, [T5] * 3),
                        ('Produkt', '+−+', ['~Produkt'] * 3, [T5, G, T5])], '~Die Nullstellen'), ein='~Die Nullstellen-0.2')),
         sz('Frage 2',
            'Alles auf eine Seite: x Quadrat minus neun, das ist x minus drei mal x plus drei. Das Produkt ist ausserhalb der '
            'Nullstellen positiv. Die Ränder gehören dazu.',
            f(r'x^2 - 9 \geq 0', 280, 54, ein='~Alles'),
            f(r'(x - 3)(x + 3) \geq 0', 380, 54, ein='~das ist'),
            f(r'\mathbb{L} = \,]{-\infty};\ \fc{{-}3}]' + VER + r'[\fc{3};\ {+}\infty[', 510, 46, ein='~ausserhalb')),
         sz('Frage 3',
            'Der Faktor x plus eins steht im Quadrat und wird nie negativ. Das Vorzeichen wechselt nur bei zwei. '
            'Im Bild berührt die Kurve die Achse bei minus eins und durchquert sie bei zwei.',
            f(r'\fb{(x + 1)^2}\,(x - 2)', 290, 56, ein='~Der Faktor'),
            n('Wechsel nur bei @x = \\fc{2}@', 410, 'gruen', 46, ein='~wechselt'),
            graf(W5k, ein=0.05),
            auflage(W5k, '~Im Bild', kurven=[dict(formel='(x+1)**2*(x-2)', farbe=1)],
                    punkte=[pt(2, 0, 3, '2', [2.45, -0.9], 'middle'), pt(-1, 0, 1, '−1', [-1, 0.95], 'middle')])),
         sz('Frage 4',
            'Bei eins ist der Zähler null, der Bruch also null, und null ist grösser oder gleich null. '
            'Bei minus drei ist der Nenner null: Dort ist der Bruch nicht definiert.',
            f(r'x = 1:\quad \dfrac{0}{4} = 0 \geq 0 \quad \fc{\checkmark}', 300, 48, ein='~Zähler'),
            f(r'x = -3:\quad \text{Nenner } 0 \quad \fd{\text{nicht definiert}}', 450, 46, ein='~Nenner')),
         sz('Frage 5',
            'Die Ränder minus eins und vier sind die Nullstellen: Die Faktoren heissen x plus eins und x minus vier. '
            'Dazwischen ist das Produkt negativ, also muss kleiner als null dastehen.',
            f(r'(x + 1)(x - 4) \lt 0', 290, 54, ein='~Faktoren'),
            f(r'\mathbb{L} = \,]\fc{{-}1};\ \fc{4}[', 420, 56, ein='~Dazwischen'),
            bild(*vtab(['x < −1', '−1 < x < 4', 'x > 4'],
                       [('x + 1', '−++', ['~Faktoren'] * 3, [T5] * 3),
                        ('x − 4', '−−+', ['~Faktoren'] * 3, [T5] * 3),
                        ('Produkt', '+−+', ['~Dazwischen'] * 3, [T5, G, T5])], '~Die Ränder'), ein='~Die Ränder-0.2')),
         sz('Merke',
            'Zum Mitnehmen: Rechts null, dann die Tabelle. Ein Faktor im Quadrat wechselt das Vorzeichen nicht. '
            'Die Nullstelle des Nenners gehört nie zur Lösungsmenge.',
            titel('Zum Mitnehmen', 250, 76),
            n('rechts @0@, dann die Tabelle|Faktor im Quadrat: kein Wechsel|Nullstelle des Nenners: ausgeschlossen', 400, 'blau', 44, ein=1.2)),
     ], [
         wahl('Frage 1', '(x − 2)(x + 4) < 0: Wo liegen die Lösungen?',
              ['zwischen −4 und 2', 'links von −4 und rechts von 2', 'zwischen −2 und 4'], 0,
              {0: 'Ja.', 1: 'Test mit x = 3: 1 · 7 ist positiv.', 2: 'Vorzeichen: (x − 2) wird bei 2 null.'},
              sprich='Klammer x minus zwei, mal Klammer x plus vier, kleiner als null: Wo liegen die Lösungen?',
              rueck_sprich={1: 'Teste mit x gleich drei: eins mal sieben ist positiv.', 2: 'Vorzeichen. x minus zwei wird bei zwei null.'}),
         wahl('Frage 2', 'Welche x erfüllen x² ≥ 9?',
              ['x ≤ −3 oder x ≥ 3', 'x ≥ 3', '−3 ≤ x ≤ 3'], 0,
              {0: 'Ja.', 1: 'Test mit x = −4: 16 ≥ 9 stimmt auch.', 2: 'Test mit x = 0: 0 ≥ 9 ist falsch.'},
              sprich='Welche x erfüllen x Quadrat grösser oder gleich neun?',
              rueck_sprich={1: 'Teste mit x gleich minus vier: sechzehn ist auch mindestens neun.', 2: 'Teste mit x gleich null: null ist nicht mindestens neun.'}),
         klick('Frage 3', 'Bei welcher Nullstelle wechselt (x + 1)²(x − 2) das Vorzeichen? Tipp sie auf der x-Achse an.',
               [2, 0], 'Getroffen: x = 2.',
               [{'bei': [-1, 0], 'text': 'Dieser Faktor steht im Quadrat: Er wird nie negativ.', 'sprich': 'Dieser Faktor steht im Quadrat: Er wird nie negativ.'},
                {'bei': [-2, 0], 'text': 'Vorzeichen: (x − 2) wird bei 2 null.', 'sprich': 'Vorzeichen. x minus zwei wird bei zwei null.'}],
               NICHT_GANZ,
               sprich='Bei welcher Nullstelle wechselt Klammer x plus eins im Quadrat, mal Klammer x minus zwei, das Vorzeichen? '
                      'Tipp sie auf der x-Achse an.',
               falsch_sprich=NICHT_GANZ),
         wahl('Frage 4', '(x − 1)/(x + 3) ≥ 0: Gehören 1 und −3 zur Lösungsmenge?',
              ['1 ja, −3 nein', 'beide', 'keine von beiden'], 0,
              {0: 'Ja.', 1: 'Was geschieht bei x = −3 mit dem Nenner?', 2: 'Bei x = 1 ist der Bruch 0. Erfüllt 0 das Zeichen ≥?'},
              sprich='x minus eins, geteilt durch x plus drei, grösser oder gleich null: Gehören eins und minus drei zur Lösungsmenge?',
              rueck_sprich={1: 'Was geschieht bei x gleich minus drei mit dem Nenner?',
                            2: 'Bei x gleich eins ist der Bruch null. Ist null grösser oder gleich null?'}),
         wahl('Frage 5', '𝕃 = ]−1; 4[: Welche Ungleichung passt?',
              ['(x + 1)(x − 4) < 0', '(x + 1)(x − 4) > 0', '(x − 1)(x + 4) < 0'], 0,
              {0: 'Ja.', 1: 'Test mit x = 0: Ist (1)(−4) grösser als 0?', 2: 'Wo wird (x − 1) null?'},
              sprich='Welche Ungleichung hat als Lösungsmenge das offene Intervall von minus eins bis vier?',
              rueck_sprich={1: 'Teste mit x gleich null: Ist eins mal minus vier grösser als null?', 2: 'Wo wird x minus eins null?'}, platz=0),
     ], art='Kontrollclip', folge=10)

for w in WARNUNGEN:
    print('WARNUNG', w)
if '--anker' in sys.argv:
    for w in ANKERLISTE:
        print('ANKER', w)
if not WZ:
    print('(keine wortzeiten.json — alle Anker geschätzt)')
