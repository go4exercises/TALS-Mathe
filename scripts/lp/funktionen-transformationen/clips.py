"""Erzeugt die zehn Drehbücher des Leitprogramms Funktionen: Graphen und Transformationen (26.12.2026).

  python3 scripts/lp/funktionen-transformationen/clips.py

Schreibt clips/s3-1-lp-*.json. Danach vertonen und bauen (README.md). Das Skript darf auch nach der
Vertonung wieder laufen: Wo Szenenname und Sprechertext gleich geblieben sind, rettet es die gemessene
`dauer`; nur Szenen mit neuem Text brauchen danach `build-clip-ton.py --szenen …`.

Aufbau und Bausteine wie in scripts/lp/funktionen-grundlagen/clips.py (Bild rechts, Formeln links,
Theme begreifbar-schlicht, Ankermaschine '@wort', '@wort#2', '@wort+0.6', '@wort>' über wortzeiten.json).
Nie auf ein Zahlwort ankern — Whisper schreibt Zahlen als Ziffern.

Farben im ganzen Leitprogramm — eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15):
  1 blau   = die Kurve f und ihr Faktor a                           \\fa{…}
  2 orange = Verschiebung u, Stellen auf der x-Achse                \\fb{…}
  3 grün   = Verschiebung v, Werte, Lösungsbereich, Zielgrösse      \\fc{…}
  4 rot    = Gegenbeispiel                                          \\fd{…}
  5 Tinte  = Grundkurve (gestrichelt), zweite Funktion g, gegebene Punkte

Bewegung: Die verwandelte Kurve ist eine Formelkurve mit `parameter` (Buchstaben a, u, v), ihre Punkte
fahren mit; Asymptoten und Rechteckseiten sind Figuren mit denselben Parametern.
Rechner: Die Clips zeigen Tabellenwerte als Formeltabelle, keine Rechneranzeige und keine Tastenfolge —
belegt ist nur, was clips/g3-1-ti30x-wertetabelle.json und clips/g3-3-ti30x-scheitel-tabelle.json zeigen;
diese beiden Clips sind auf der Seite eingebunden.

Fragen: je Kontrollclip vier vom Typ `wahl` und eine vom Typ `klick`. Beim Erscheinen der Frage zeigt das
Bild nur, was die Frage gibt: Teile mit `gegeben=True`. Alles andere erscheint frühestens bei 1.0 s.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's3-1-lp-'
NAMEN = ['grundgraphen', 'kontrolle-grundgraphen', 'verschieben', 'kontrolle-verschieben', 'strecken-spiegeln',
         'kontrolle-strecken-spiegeln', 'ungleichung-sehen', 'kontrolle-ungleichung-sehen', 'extremwert', 'kontrolle-extremwert']
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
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
            elif k in ('bewegung', 'bahn', 'farbwechsel', 'parameter', 'grenzen') and isinstance(v, list):
                for st in v:
                    if isinstance(st, list) and st and isinstance(st[0], str):
                        st[0] = _anker(szene, spr, st[0])
                # Stützpunktzeiten müssen streng steigen — sonst springt die Bewegung (Prüfung 26.12.2026, M1:
                # «@Aus» traf «Wurzel aus» statt «Aus vier»; zu sehen war das nur in der Abtastung).
                zt = [st[0] for st in v if isinstance(st, list) and st and isinstance(st[0], (int, float))]
                if any(b <= a for a, b in zip(zt, zt[1:])):
                    raise SystemExit('[FEHLER] %s / %s: Stützpunktzeiten in «%s» steigen nicht: %r' % (CLIP, szene, k, zt))
                _aufloesen(v, szene, spr)
            else:
                _aufloesen(v, szene, spr)
    elif isinstance(o, list):
        for v in o:
            _aufloesen(v, szene, spr)


# ───────────────────────────────────────────── Bausteine

def fen(x0, x1, y0, y1, xt=None, yt=None, **kw):
    """Fenster; xt/yt sind Listen der beschrifteten Stellen (sonst die ganzen Zahlen)."""
    d = dict(xbereich=[x0, x1], ybereich=[y0, y1])
    if xt is not None:
        d['xteilung'] = [[w, ('%g' % w).replace('-', '−')] for w in xt]
    if yt is not None:
        d['yteilung'] = [[w, ('%g' % w).replace('-', '−')] for w in yt]
    d.update(kw)
    return d


def graf(W, ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein, pfeile=True, tippbar=True, **W)
    g.update(kw)
    return g


def kurve(formel, farbe=1, **kw):
    d = dict(formel=formel, farbe=farbe)
    d.update(kw)
    return d


def ger(m, q, farbe=1, **kw):
    d = dict(m=m, q=q, farbe=farbe)
    d.update(kw)
    return d


def bew(stuetzen, farbe=1, **kw):
    d = {'bewegung': [list(s) for s in stuetzen], 'farbe': farbe}
    d.update(kw)
    return d


def pt(x, y, farbe=5, text=None, bei=None, anker='start', **kw):
    d = dict(x=x, y=y, farbe=farbe, anker=anker)
    if text:
        d['beschriftung'] = text
        if bei:
            d['beschriftung_bei'] = bei
    d.update(kw)
    return d


def lot(von, bis, farbe=5, **kw):
    """Gestrichelte Hilfslinie (Liste `strecken`)."""
    d = dict(von=von, bis=bis, farbe=farbe, gestrichelt=True)
    d.update(kw)
    return d


def balken(von, bis, farbe, **kw):
    """Dicker Balken auf einer Achse: orange = Definitionsmenge, grün = Wertemenge (Liste `figuren`)."""
    d = dict(art='strecke', von=von, bis=bis, farbe=farbe, dicke=11, deckkraft=0.75)
    d.update(kw)
    return d


def klammer(W, x, offen_nach, farbe, ein=None, **kw):
    """Randklammer eines Intervalls auf der x-Achse, in derselben Notation wie in der Schreibweise (Liste `figuren`):
    drei Strecken; `offen_nach` = 'links' oder 'rechts' sagt, wohin die Häkchen zeigen. Offenes Intervall ]a; b[:
    Häkchen vom Intervall weg; geschlossenes [a; b]: Häkchen zum Intervall hin."""
    # Die Klammer sitzt auf der Achse: oben hoch, unten nur knapp unter dem Balken — sonst deckt sie die Achsenzahl.
    H = W['ybereich'][1] - W['ybereich'][0]
    h, u = 0.042 * H, -0.014 * H
    b = 0.017 * (W['xbereich'][1] - W['xbereich'][0]) * (1 if offen_nach == 'rechts' else -1)
    aus = []
    for von, bis in (([x, u], [x, h]), ([x, h], [x + b, h]), ([x, u], [x + b, u])):
        d = dict(art='strecke', von=von, bis=bis, farbe=farbe, dicke=5)
        if ein is not None:
            d['ein'] = ein
        d.update(kw)
        aus.append(d)
    return aus


def intervall(W, a, b, farbe, offen=True, ein=None, **kw):
    """Balken von a bis b auf der x-Achse mit Randklammern: offen ]a; b[ oder geschlossen [a; b]."""
    e = {} if ein is None else {'ein': ein}
    return ([balken([a, 0], [b, 0], farbe, **e, **kw)]
            + klammer(W, a, 'links' if offen else 'rechts', farbe, ein, **kw)
            + klammer(W, b, 'rechts' if offen else 'links', farbe, ein, **kw))


def f(t, y, g=52, ein=0.8, x=LX, **kw):
    d = dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)
    d.update(kw)
    return d


def n(t, y, farbe='blau', g=44, ein=2.4, **kw):
    d = dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)
    d.update(kw)
    return d


def titel(t, y=280, g=80):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


TEILE = ('kurven', 'geraden', 'parabeln', 'punkte', 'strecken', 'figuren', 'texte', 'flaechen')


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    frage = name.startswith('Frage')
    vorher = None
    for e in s['elemente']:
        geg = e.pop('gegeben', False)
        if e['typ'] == 'graf':
            for liste in TEILE:
                for teil in e.get(liste, []):
                    g2 = teil.pop('gegeben', False)
                    if frage and not g2 and teil.get('ein', 0) < 1.0:
                        raise SystemExit('[FEHLER] %s / %s: Teil in «%s» erscheint vor der Antwort und ist nicht als gegeben markiert: %r'
                                         % (CLIP, name, liste, teil))
            continue
        if frage and not geg:
            # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s; was die Auflösung zeigt, erscheint erst nach der
            # Antwort (ab 1.0 s), in der Reihenfolge des Drehbuchs und je mindestens 0.6 s nach der Zeile davor.
            t = max(e.get('ein', 1.0), 1.0)
            if vorher is not None:
                t = max(t, vorher + 0.6)
            e['ein'] = round(t, 2)
            vorher = t
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, dreh_um=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild).

    `dreh_um` legt die Drehung von Hand fest, wo der Zufall der Prüfsumme die richtige Antwort in einem
    Clip viermal an dieselbe Stelle gesetzt hätte (Verteilung am Schluss des Skripts)."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt) if dreh_um is None else dreh_um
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
          tol=0.49, bei=0.3, eingabe=('x', 'y')):
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    if eingabe:
        d['eingabe'] = list(eingabe)   # Antwort ohne Zeigegerät: zwei Zahlfelder (build-clips.py)
    return d


def jetzt_du():
    return sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


def merke(spr, notiz, bild, g=42, y=400):
    return sz('Merke', spr, titel('Zum Mitnehmen', 260, 76), n(notiz, y, 'blau', g, ein=1.2), bild)


FOLGE = {name: i + 1 for i, name in enumerate(NAMEN)}
RICHTIG = {}          # Clip → Positionen der richtigen Antwort (für die Verteilungsprüfung am Schluss)


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        # Gemessene Dauern retten: Wo Szenenname und Sprechertext gleich geblieben sind, gilt die Zeit
        # aus der vertonten Fassung weiter (HOWTO-clips.md, «Werkstatt»).
        alt_sz = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alt_sz}
        nach_name = {q['name']: q.get('dauer') for q in alt_sz}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
            elif nach_name.get(q['name']):
                # Sprechertext geändert: Die alte Dauer bleibt als Platzhalter stehen, damit die Spur zum Drehbuch
                # passt und `build-clip-ton.py --szenen N` nur diese Szene neu sprechen kann (setzt die Dauer neu).
                q['dauer'] = nach_name[q['name']]
                print('   NEU ZU VERTONEN: %s / %s (Szene %d)' % (name, q['name'], szenen.index(q) + 1))
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Funktionen · Grundlagen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '3 · Funktionen',
         'lektion': ['s3-1'], 'stufe': ['BM2'], 'datum': '2026-12-26',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Graphen verwandeln', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms funktionen-transformationen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        namen_ = [q['name'] for q in szenen]
        anf = [q['text'][:20] for q in fragen]
        assert len(set(anf)) == len(anf), ('Fragen beginnen gleich', name, anf)
        for q in fragen:
            assert q['szene'] in namen_, (name, q['szene'])
            assert not q['text'].startswith('Stelle'), q['text']
        RICHTIG[name] = [q['richtig'] for q in fragen if q['typ'] == 'wahl']
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')



# ───────────────────────────────────────────── Fenster
W10 = fen(-5.5, 5.5, -5.5, 5.5)
W_WU = fen(-3.5, 9.5, -6.5, 6.5)                                   # Wurzelkurven: mehr Platz rechts
W_SIN = fen(-7, 7, -7, 7, yt=[-1, 1],
            xteilung=[[-6.2832, '−2π'], [-3.1416, '−π'], [3.1416, 'π'], [6.2832, '2π']])
W_UG = fen(-4.5, 5.5, -4.5, 5.5)                                   # f = x² − 3, g = x − 1
W_EX = fen(-3.5, 6.5, -2.5, 7.5)                                   # 2^x und 5 − x
LOG2 = 'log(x)/log(2)'
TAB3 = lambda zeilen: (r'\begin{array}{c|%s} ' % ('c' * (len(zeilen[0]) - 1))
                       + r' \\ \hline '.join([' & '.join(str(v) for v in zeilen[0])]
                                             + [r' \\ '.join(' & '.join(str(v) for v in z) for z in zeilen[1:])])
                       + r' \end{array}')

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
CLIP = 'grundgraphen'
clip('grundgraphen', 'Graphen verwandeln: acht Grundkurven, acht Steckbriefe',
     'Die elementaren Funktionen im Steckbrief: Gerade, Parabel und kubische Parabel, Wurzelkurve, Hyperbel, Exponential- und '
     'Logarithmuskurve, Sinuskurve — je mit Definitionsmenge, markanten Punkten und Asymptoten.',
     ['Grundfunktionen', 'Steckbrief', 'Asymptote', 'Definitionsmenge', 'Graph skizzieren'], [
         sz('Steckbrief',
            'Jede Grundfunktion hat ihr eigenes Gesicht. Wer ihren Steckbrief kennt, skizziert den Graphen ohne Wertetabelle: '
            'ein paar markante Punkte, die Ränder, der Verlauf.',
            titel('Acht Grundkurven', 270, 74),
            n('markante Punkte|Ränder und Asymptoten|Verlauf', 430, 'blau', 50, ein='@markante'),
            graf(W10, kurven=[kurve('x**2', 1, ein='@Gesicht')],
                 punkte=[pt(0, 0, 5, ein='@markante'), pt(1, 1, 5, ein='@markante+0.3'), pt(-1, 1, 5, ein='@markante+0.6'),
                         pt(2, 4, 5, ein='@markante+0.9'), pt(-2, 4, 5, ein='@markante+1.2')])),
         sz('Parabel und Kubik',
            'Die Gerade y gleich x kennst du: Sie läuft durch den Ursprung und hat die Steigung eins. '
            'Auch x Quadrat ist eine alte Bekannte: die Parabel mit dem Scheitel im Ursprung, symmetrisch zur y-Achse. '
            'x hoch drei läuft auch durch den Ursprung, geht aber links nach unten: Minus eins hoch drei bleibt minus eins.',
            f(r'y = x', 290, 56, ein='@Gerade'),
            f(r'\fa{y = x^2}', 390, 60, ein='@Auch'),
            f(r'y = x^3', 490, 60, ein='@hoch'),
            n('@(-1)^3 = -1@:|punktsymmetrisch zum Ursprung', 600, 'blau', ein='@Minus'),
            graf(W10, kurven=[kurve('x', 5, gestrichelt=True, ein='@Gerade'), kurve('x**2', 1, ein='@Auch'), kurve('x**3', 5, ein='@hoch')],
                 punkte=[pt(1, 1, 5, '(1 | 1)', [1.4, 0.7], ein='@Ursprung#2'),
                         pt(-1, -1, 5, '(−1 | −1)', [-1.35, -1.1], 'end', ein='@Minus')])),
         sz('Wurzel',
            'Die Wurzelkurve beginnt im Ursprung, denn aus negativen Zahlen gibt es keine Wurzel. '
            'Sie steigt immer langsamer: Für den Wert zwei braucht sie schon die Stelle vier.',
            f(r'\fa{y = \sqrt{x}}', 300, 60, ein=0.4),
            f(r'D = [0;\, \infty[', 420, 54, ein='@negativen'),
            n('steigt immer langsamer:', 540, 'blau', ein='@langsamer'),
            n('@\\sqrt{\\fb{4}} = \\fc{2}@', 604, 'blau', ein='@Wert'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 1, ein=0.4)],
                 punkte=[pt(0, 0, 5, '(0 | 0)', [0.3, -0.9], ein='@beginnt'), pt(1, 1, 5, '(1 | 1)', [0.6, 1.7], ein='@langsamer'),
                         pt(4, 2, 5, '(4 | 2)', [3.6, 2.8], ein='@Wert')])),
         sz('Hyperbel',
            'Eins durch x ist bei null nicht definiert. Der Graph hat zwei Äste. Für grosse x werden die Werte winzig, '
            'nahe bei null riesig: Beide Achsen sind Asymptoten — der Graph kommt ihnen beliebig nahe, erreicht sie aber nie.',
            f(r'\fa{y = \dfrac{1}{x}}', 310, 60, ein=0.4),
            f(r'D = \mathbb{R} \setminus \{0\}', 460, 54, ein='@definiert'),
            n('beide Achsen sind|Asymptoten', 580, 'blau', ein='@Achsen'),
            graf(W10, kurven=[kurve('1/x', 1, ein=0.4)],
                 punkte=[pt(1, 1, 5, '(1 | 1)', [1.3, 1.5], ein='@Äste'), pt(-1, -1, 5, '(−1 | −1)', [-1.3, -1.9], 'end', ein='@Äste+0.5')])),
         sz('Exponential und Logarithmus',
            'Zwei hoch x läuft durch null, eins und wird nie null: Die x-Achse ist Asymptote. '
            'Der Logarithmus zur Basis zwei macht es umgekehrt: Er läuft durch eins, null, und die y-Achse ist seine Asymptote.',
            f(r'\fa{y = 2^x}', 300, 60, ein=0.4),
            f(r'y = \log_2 x', 420, 60, ein='@Logarithmus'),
            n('@2^x@: nie null, @D = \\mathbb{R}@|@\\log_2 x@: nur für @x \\gt 0@', 550, 'blau', ein='@umgekehrt'),
            graf(W10, kurven=[kurve('2**x', 1, ein=0.4), kurve(LOG2, 5, ein='@Logarithmus')],
                 punkte=[pt(0, 1, 5, '(0 | 1)', [-0.4, 1.6], 'end', ein='@läuft'),
                         pt(1, 0, 5, '(1 | 0)', [1.3, -0.9], ein='@läuft#2')])),
         sz('Sinus',
            'Bleibt die Sinuskurve: eine Welle durch den Ursprung. Sie pendelt zwischen minus eins und eins '
            'und wiederholt sich nach zwei Pi.',
            f(r'\fa{y = \sin x}', 300, 60, ein=0.4),
            f(r'W = [-1;\, 1]', 420, 54, ein='@pendelt'),
            n('wiederholt sich nach @2\\pi@', 540, 'blau', ein='@wiederholt'),
            graf(W_SIN, kurven=[kurve('sin(x)', 1, ein=0.4)],
                 strecken=[lot([-7, 1], [7, 1], 3, ein='@pendelt'), lot([-7, -1], [7, -1], 3, ein='@pendelt')])),
         sz('Merke',
            'Zum Mitnehmen: Drei Fragen machen den Steckbrief aus. Wo ist die Funktion definiert? '
            'Durch welche markanten Punkte läuft sie? Und welcher Geraden schmiegt sie sich an?',
            titel('Zum Mitnehmen', 260, 76),
            n('Wo definiert?|Welche markanten Punkte?|Welche Asymptoten?', 400, 'blau', 48, ein='@definiert'),
            graf(W10, kurven=[kurve('2**x', 1), kurve('sqrt(x)', 5, ein='@läuft'), kurve('1/x', 5, ein='@Und')])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-grundgraphen'
clip('kontrolle-grundgraphen', 'Graphen verwandeln: Kontrollfragen zu den Grundkurven',
     'Fünf Fragen zu den Grundkurven: eine Kurve erkennen, einen Punkt der Wurzelkurve setzen, Definitionsmenge, '
     'Asymptoten und ein Wert der kubischen Parabel. Der Clip hält an, fragt und löst dann auf.',
     ['Grundfunktionen', 'Steckbrief', 'Asymptote', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Kurve läuft durch null, eins, nicht durch den Ursprung, und sie schmiegt sich links an die x-Achse. '
            'Das ist die Exponentialkurve zwei hoch x.',
            f(r'\fa{y = 2^x}', 300, 60, ein=1.0),
            n('durch @(0 \\mid 1)@,|Asymptote: die @x@-Achse', 430, 'blau', ein='@schmiegt'),
            graf(W10, kurven=[kurve('2**x', 1, gegeben=True)],
                 punkte=[pt(0, 1, 5, '(0 | 1)', [-0.4, 1.6], 'end', ein=1.0), pt(1, 2, 5, '(1 | 2)', [1.4, 1.7], ein='@Exponentialkurve')])),
         sz('Frage 2',
            'Die Wurzel aus neun ist drei, denn drei mal drei gibt neun. Der Punkt liegt bei neun, drei — '
            'weit rechts, aber nur drei hoch.',
            f(r'\sqrt{\fb{9}} = \fc{3}', 300, 60, ein=1.0),
            n('Punkt @(\\fb{9} \\mid \\fc{3})@', 430, 'blau', ein='@Punkt'),
            graf(fen(-1.5, 10.5, -1.5, 10.5), kurven=[kurve('sqrt(x)', 1, ein=1.0)],
                 strecken=[lot([9, 0], [9, 3], 2, ein='@Punkt'), lot([9, 3], [0, 3], 3, ein='@Punkt')],
                 punkte=[pt(9, 3, 3, '(9 | 3)', [8.6, 3.8], 'end', ein='@Punkt')])),
         sz('Frage 3',
            'Der Logarithmus fragt nach einem Exponenten. Zwei hoch irgendetwas ist immer positiv — '
            'also gibt es den Logarithmus nur für positive Zahlen. Die Null gehört nicht dazu.',
            f(r'y = \log_2 x', 300, 60, ein=0.05, gegeben=True),
            f(r'D = \,]0;\, \infty[', 430, 56, ein='@positive'),
            n('@2^{\\ldots}@ ist immer positiv', 550, 'blau', ein='@immer'),
            graf(W10, kurven=[kurve(LOG2, 1, ein=1.0)],
                 punkte=[pt(1, 0, 5, '(1 | 0)', [1.3, -0.9], ein='@positive')])),
         sz('Frage 4',
            'Für grosse x wird eins durch x winzig: Der Graph nähert sich der x-Achse. Nahe bei null wird es riesig: '
            'Er nähert sich der y-Achse. Also zwei Asymptoten.',
            f(r'y = \dfrac{1}{x}', 310, 60, ein=0.05, gegeben=True),
            n('@x@-Achse und @y@-Achse:|zwei Asymptoten', 470, 'blau', ein='@Also'),
            graf(W10, kurven=[kurve('1/x', 1, ein=1.0)])),
         sz('Frage 5',
            'Minus zwei mal minus zwei ist plus vier, mal minus zwei gibt minus acht. '
            'Drei negative Faktoren: Das Ergebnis bleibt negativ.',
            f(r'(\fb{-2})^3 = (-2) \cdot (-2) \cdot (-2) = \fc{-8}', 300, 48, ein=1.0),
            n('drei negative Faktoren:|das Ergebnis ist negativ', 430, 'blau', ein='@Faktoren'),
            graf(fen(-5.5, 5.5, -9.5, 9.5, yt=[-8, -4, 4, 8]), kurven=[kurve('x**3', 1, ein=1.0)],
                 punkte=[pt(-2, -8, 3, '(−2 | −8)', [-1.6, -8.2], ein='@Faktoren')])),
         sz('Merke',
            'Zum Mitnehmen: Erkenn die Kurve an ihren markanten Punkten und an ihren Asymptoten. '
            'Und Werte an einfachen Stellen rechnest du im Kopf.',
            titel('Zum Mitnehmen', 260, 76),
            n('markante Punkte|Asymptoten|einfache Werte im Kopf', 400, 'blau', 48, ein='@markanten'),
            graf(W10, kurven=[kurve('2**x', 1), kurve(LOG2, 5, ein='@Werte')])),
     ], [
         wahl('Frage 1', 'Welche Grundfunktion ist im Bild gezeichnet?',
              ['y = 2ˣ', 'y = x²', 'y = √x'], 0,
              {0: 'Ja.',
               1: 'Die Parabel hat ihren Scheitel im Ursprung. Wo schneidet diese Kurve die y-Achse?',
               2: 'Die Wurzelkurve beginnt im Ursprung und hat links davon keine Punkte.'},
              rueck_sprich={1: 'Die Parabel hat ihren Scheitel im Ursprung. Wo schneidet diese Kurve die y-Achse?',
                            2: 'Die Wurzelkurve beginnt im Ursprung und hat links davon keine Punkte.'}, dreh_um=1),
         klick('Frage 2', 'y = √x: Tipp den Punkt des Graphen an der Stelle x = 9 ins Bild.',
               [9, 3], 'Getroffen: (9 | 3).',
               [{'bei': [3, 9], 'text': 'Vertauscht: Zuerst kommt die Stelle x, dann der Wert.',
                 'sprich': 'Vertauscht: Zuerst kommt die Stelle x, dann der Wert.'},
                {'bei': [9, 4.5], 'text': 'Die Stelle stimmt. Die Wurzel ist aber nicht die Hälfte: Welche Zahl mal sich selbst gibt 9?',
                 'sprich': 'Die Stelle stimmt. Die Wurzel ist aber nicht die Hälfte: Welche Zahl mal sich selbst gibt neun?'},
                {'bei': [9, 0], 'text': 'Die Stelle stimmt. Wie hoch liegt der Graph dort?',
                 'sprich': 'Die Stelle stimmt. Wie hoch liegt der Graph dort?'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — rechne die Wurzel aus 9.',
               sprich='y gleich Wurzel x: Tipp den Punkt des Graphen an der Stelle x gleich neun ins Bild.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Rechne die Wurzel aus neun.'),
         wahl('Frage 3', 'Für welche x ist y = log₂ x definiert?',
              ['für alle x > 0', 'für alle x ≥ 0', 'für alle reellen x'], 0,
              {0: 'Ja.',
               1: 'Fast. Gibt es einen Exponenten, mit dem 2 hoch diesen Exponenten null ergibt?',
               2: 'Der Logarithmus fragt nach einem Exponenten. Kann 2 hoch etwas negativ werden?'},
              sprich='Für welche x ist der Logarithmus zur Basis zwei von x definiert?',
              rueck_sprich={1: 'Fast. Gibt es einen Exponenten, mit dem zwei hoch diesen Exponenten null ergibt?',
                            2: 'Der Logarithmus fragt nach einem Exponenten. Kann zwei hoch etwas negativ werden?'}, dreh_um=2),
         wahl('Frage 4', 'Wie viele Asymptoten hat der Graph von y = 1/x?',
              ['zwei: beide Achsen', 'eine: x-Achse', 'keine'], 0,
              {0: 'Ja.',
               1: 'Die x-Achse stimmt. Was passiert mit den Werten nahe bei x = 0?',
               2: 'Überleg, was mit 1/x für sehr grosse x passiert.'},
              sprich='Wie viele Asymptoten hat der Graph von y gleich eins durch x?',
              rueck_sprich={1: 'Die x-Achse stimmt. Was passiert mit den Werten nahe bei x gleich null?',
                            2: 'Überleg, was mit eins durch x für sehr grosse x passiert.'}, dreh_um=0),
         wahl('Frage 5', 'Rechne im Kopf: Welchen Wert hat y = x³ an der Stelle x = −2?',
              ['−8', '8', '−6'], 0,
              {0: 'Ja.',
               1: 'Der Betrag stimmt. Zähl die negativen Faktoren.',
               2: 'x³ heisst x · x · x, nicht 3 · x.'},
              sprich='Rechne im Kopf: Welchen Wert hat y gleich x hoch drei an der Stelle x gleich minus zwei?',
              rueck_sprich={1: 'Der Betrag stimmt. Zähl die negativen Faktoren.',
                            2: 'x hoch drei heisst x mal x mal x, nicht drei mal x.'}, dreh_um=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'verschieben'
clip('verschieben', 'Graphen verwandeln: die ganze Kurve verschieben',
     'Wie aus y = f(x) der Graph von y = f(x − u) + v wird: v schiebt senkrecht, u waagrecht und gegenläufig. '
     'Startpunkt und Asymptoten wandern mit.',
     ['Verschiebung', 'Transformation', 'Parameter u und v', 'Asymptote', 'Wurzelkurve'], [
         sz('Nach oben',
            'Nimm die Wurzelkurve. Zählst du zu jedem Wert zwei dazu, wandert jeder Punkt um zwei nach oben. '
            'Die Zahl hinter der Funktion verschiebt senkrecht: Plus hebt, Minus senkt.',
            f(r'y = \sqrt{x} \fc{\,+\, 2}', 300, 60, ein='@dazu', aus='@Minus'),
            f(r'y = \sqrt{x} \fc{\,-\, 2}', 300, 60, ein='@Minus'),
            n('Zahl ausserhalb:|verschiebt senkrecht', 430, 'gruen', ein='@hinter'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('sqrt(x)+v', 1, parameter=[['@dazu', {'v': 0}], ['@oben', {'v': 2}], ['@hebt', {'v': 2}], ['@senkt>', {'v': -2}]],
                                     punkte=[{'x': 0, 'text': '({x} | {y})', 'farbe': 3, 'lage': 'oben links'}])])),
         sz('Nach rechts',
            'Jetzt steht die Zahl bei x: Wurzel aus x minus drei. Die Kurve beginnt dort, wo unter der Wurzel null steht — '
            'bei x gleich drei. Minus drei schiebt also nach rechts, nicht nach links.',
            f(r'y = \sqrt{x \fb{\,-\, 3}}', 300, 60, ein='@Wurzel'),
            f(r'x - 3 = 0', 430, 52, ein='@unter'),
            f(r'\Rightarrow\; \fb{x = 3}', 430, 52, x=LX + 270, ein='@bei#2'),
            n('Zahl bei @x@:|verschiebt waagrecht, gegenläufig', 550, 'orange', ein='@schiebt'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('sqrt(x-u)', 1, parameter=[['@beginnt', {'u': 0}], ['@schiebt', {'u': 3}]],
                                     punkte=[{'x': 'u', 'text': '({x} | {y})', 'farbe': 2, 'lage': 'unten rechts'}])])),
         sz('Beides',
            'Beides zusammen: Wurzel aus x minus drei, plus eins. Der Startpunkt wandert vom Ursprung nach drei, eins. '
            'Jeder andere Punkt macht dieselbe Reise: drei nach rechts, eins nach oben.',
            f(r'y = \sqrt{x \fb{\,-\, 3}} \fc{\,+\, 1}', 300, 60, ein=0.4),
            n('@\\fb{3}@ nach rechts, @\\fc{1}@ nach oben', 430, 'blau', ein='@Reise'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('sqrt(x-u)+v', 1, parameter=[['@Startpunkt', {'u': 0, 'v': 0}], ['@wandert>+0.8', {'u': 3, 'v': 0}], ['@andere', {'u': 3, 'v': 1}]],
                                     punkte=[{'x': 'u', 'text': '({x} | {y})', 'farbe': 5, 'lage': 'unten rechts'},
                                             {'x': 'u+4', 'text': '({x} | {y})', 'farbe': 5, 'lage': 'oben links', 'ein': '@Reise'}])])),
         sz('Allgemein',
            'Das gilt für jede Funktion: f von x minus u, plus v. u schiebt waagrecht, v senkrecht. '
            'Hier dieselbe Idee mit der kubischen Parabel: zwei nach rechts, eins nach oben.',
            f(r'y = f(x \fb{\,-\, u}) \fc{\,+\, v}', 290, 60, ein=0.4),
            f(r'(x_0 \mid y_0) \;\mapsto\; (x_0 \fb{+ u} \mid y_0 \fc{+ v})', 410, 46, ein='@schiebt'),
            f(r'y = (x \fb{\,-\, 2})^3 \fc{\,+\, 1}', 540, 56, ein='@kubischen'),
            graf(W10, kurven=[kurve('x**3', 5, gestrichelt=True, ein='@kubischen'),
                              kurve('(x-u)**3+v', 1, ein='@kubischen', parameter=[['@kubischen+0.6', {'u': 0, 'v': 0}], ['@rechts>', {'u': 2, 'v': 0}], ['@oben>', {'u': 2, 'v': 1}]],
                                    punkte=[{'x': 'u', 'text': '({x} | {y})', 'farbe': 5, 'lage': 'unten rechts'}])])),
         sz('Asymptoten',
            'Auch Asymptoten wandern mit. Die Hyperbel eins durch x hat die Achsen als Asymptoten. '
            'Verschoben um zwei nach rechts und eins nach unten liegen sie bei x gleich zwei und y gleich minus eins.',
            f(r'y = \dfrac{1}{x \fb{\,-\, 2}} \fc{\,-\, 1}', 310, 58, ein='@Verschoben'),
            n('Asymptoten:|@\\fb{x = 2}@ und @\\fc{y = -1}@', 480, 'blau', ein='@bei'),
            graf(W10, kurven=[kurve('1/(x-u)+v', 1, parameter=[['@Verschoben', {'u': 0, 'v': 0}], ['@rechts>', {'u': 2, 'v': 0}], ['@unten>', {'u': 2, 'v': -1}]])],
                 figuren=[dict(art='strecke', von=['u', -5.5], bis=['u', 5.5], farbe=2, gestrichelt=True, dicke=3,
                               parameter=[['@Verschoben', {'u': 0, 'v': 0}], ['@rechts>', {'u': 2, 'v': 0}], ['@unten>', {'u': 2, 'v': -1}]]),
                          dict(art='strecke', von=[-5.5, 'v'], bis=[5.5, 'v'], farbe=3, gestrichelt=True, dicke=3,
                               parameter=[['@Verschoben', {'u': 0, 'v': 0}], ['@rechts>', {'u': 2, 'v': 0}], ['@unten>', {'u': 2, 'v': -1}]])])),
         sz('Merke',
            'Zum Mitnehmen: Die Zahl bei x wirkt gegenläufig — x minus u schiebt nach rechts. '
            'Die Zahl ausserhalb wirkt gleichsinnig — plus v hebt. Punkte, Asymptoten, Definitionsmenge und Wertemenge wandern alle mit.',
            titel('Zum Mitnehmen', 260, 76),
            f(r'y = f(x \fb{\,-\, u}) \fc{\,+\, v}', 390, 60, ein=0.4),
            n('@\\fb{u}@: nach rechts (gegenläufig)|@\\fc{v}@: nach oben (gleichsinnig)|alles wandert mit', 520, 'blau', 42, ein='@gegenläufig'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('sqrt(x-u)+v', 1, parameter=[['@gegenläufig', {'u': 0, 'v': 0}], ['@rechts>', {'u': 3, 'v': 0}], ['@Definitionsmenge', {'u': 3, 'v': 2}]])])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-verschieben'
clip('kontrolle-verschieben', 'Graphen verwandeln: Kontrollfragen zum Verschieben',
     'Fünf Fragen zum Verschieben: Startpunkt einer Wurzelkurve, ein wandernder Punkt der Exponentialkurve, '
     'die Gleichung einer verschobenen Hyperbel, Definitionsmenge und Wertemenge.',
     ['Verschiebung', 'Transformation', 'Asymptote', 'Kontrollfragen'], [
         sz('Frage 1',
            'Unter der Wurzel steht x plus drei. Das wird null bei x gleich minus drei: Die Kurve ist nach links gerutscht. '
            'Plus eins hebt sie um eins. Der Startpunkt ist minus drei, eins.',
            f(r'y = \sqrt{x + 3} + 1', 300, 56, ein=0.05, gegeben=True),
            f(r'x + 3 = 0 \;\Rightarrow\; \fb{x = -3}', 420, 52, ein='@wird'),
            n('Startpunkt @(\\fb{-3} \\mid \\fc{1})@', 540, 'blau', ein='@Startpunkt'),
            graf(W10, kurven=[kurve('sqrt(x)', 5, gestrichelt=True, ein=1.0), kurve('sqrt(x+3)+1', 1, ein=1.0)],
                 punkte=[pt(-3, 1, 5, '(−3 | 1)', [-3.2, 1.7], 'end', ein='@Startpunkt')])),
         sz('Frage 2',
            'Im Exponenten steht x minus eins: eins nach rechts. Dahinter minus zwei: zwei nach unten. '
            'Aus null, eins wird eins, minus eins.',
            f(r'y = 2^{x \fb{- 1}} \fc{\,-\, 2}', 300, 58, ein=0.05, gegeben=True),
            f(r'(0 \mid 1) \;\mapsto\; (0 \fb{+ 1} \mid 1 \fc{- 2})', 420, 48, ein='@rechts'),
            n('neuer Punkt @(1 \\mid -1)@', 540, 'blau', ein='@Aus'),
            graf(W10, kurven=[kurve('2**x', 5, gestrichelt=True, gegeben=True), kurve('2**(x-1)-2', 1, ein=1.0)],
                 strecken=[lot([-5.5, -2], [5.5, -2], 3, ein='@unten')],
                 punkte=[pt(0, 1, 5, '(0 | 1)', [-0.4, 1.6], 'end', gegeben=True), pt(1, -1, 3, '(1 | −1)', [1.4, -1.4], ein='@Aus')])),
         sz('Frage 3',
            'Die Asymptoten kreuzen sich bei minus eins, zwei. Das sind u und v. '
            'In der Gleichung steht darum x plus eins im Nenner, und dahinter plus zwei.',
            f(r'u = \fb{-1}, \quad v = \fc{2}', 300, 56, ein=1.0),
            f(r'y = \dfrac{1}{x \fb{+ 1}} \fc{\,+\, 2}', 440, 58, ein='@Gleichung'),
            graf(W10, kurven=[kurve('1/(x+1)+2', 1, gegeben=True)],
                 strecken=[lot([-1, -5.5], [-1, 5.5], 5, gegeben=True), lot([-5.5, 2], [5.5, 2], 5, gegeben=True)],
                 punkte=[pt(-1, 2, 5, '(−1 | 2)', [-1.3, 2.6], 'end', ein='@kreuzen')])),
         sz('Frage 4',
            'Der Logarithmus ist nur für positive Zahlen definiert. Hier muss also x minus drei grösser als null sein: '
            'x grösser als drei. Die Asymptote ist mit nach rechts gewandert.',
            f(r'y = \log_2(x - 3) + 1', 300, 56, ein=0.05, gegeben=True),
            f(r'x - 3 \gt 0 \;\Rightarrow\; \fb{x \gt 3}', 420, 52, ein='@muss'),
            n('@D = \\,]3;\\, \\infty[@', 540, 'blau', ein='@nach'),
            graf(fen(-1.5, 9.5, -5.5, 5.5), kurven=[kurve('log(x-3)/log(2)+1', 1, ein=1.0, von=3.02)],
                 strecken=[lot([3, -5.5], [3, 5.5], 2, ein='@nach')])),
         sz('Frage 5',
            'Die Wurzel selbst ist nie negativ: Ihr kleinster Wert ist null. Minus eins senkt alle Werte um eins. '
            'Der tiefste Punkt ist der Startpunkt zwei, minus eins — die Werte beginnen bei minus eins.',
            f(r'y = \sqrt{x - 2} - 1', 300, 56, ein=0.05, gegeben=True),
            f(r'\sqrt{\ldots} \geq 0 \;\Rightarrow\; y \geq \fc{-1}', 420, 52, ein='@senkt'),
            n('@W = [-1;\\, \\infty[@', 540, 'gruen', ein='@tiefste+2.5'),
            graf(W_WU, kurven=[kurve('sqrt(x-2)-1', 1, ein=1.0)],
                 punkte=[pt(2, -1, 5, '(2 | −1)', [2.3, -1.8], ein='@Startpunkt')])),
         sz('Merke',
            'Zum Mitnehmen: Such zuerst den Ankerpunkt oder die Asymptoten. Die Zahl bei x liest du mit umgekehrtem Vorzeichen, '
            'die Zahl ausserhalb so, wie sie dasteht.',
            titel('Zum Mitnehmen', 260, 76),
            n('Ankerpunkt oder Asymptoten suchen|Zahl bei @x@: Vorzeichen umkehren|Zahl ausserhalb: wie sie dasteht', 400, 'blau', 42, ein='@Ankerpunkt'),
            graf(W10, kurven=[kurve('1/(x+1)+2', 1)],
                 strecken=[lot([-1, -5.5], [-1, 5.5], 2, ein='@umgekehrtem'), lot([-5.5, 2], [5.5, 2], 3, ein='@Vorzeichen+0.8')])),
     ], [
         wahl('Frage 1', 'Wo liegt der Startpunkt der Kurve y = √(x + 3) + 1?',
              ['(−3 | 1)', '(3 | 1)', '(1 | −3)'], 0,
              {0: 'Ja.',
               1: 'Für welches x wird der Ausdruck unter der Wurzel null?',
               2: 'Vertauscht: Die Zahl bei x schiebt waagrecht, die Zahl ausserhalb senkrecht.'},
              sprich='Wo liegt der Startpunkt der Kurve y gleich Wurzel aus x plus drei, plus eins?',
              rueck_sprich={1: 'Für welches x wird der Ausdruck unter der Wurzel null?',
                            2: 'Vertauscht: Die Zahl bei x schiebt waagrecht, die Zahl ausserhalb senkrecht.'}, dreh_um=2),
         klick('Frage 2', 'Gestrichelt ist y = 2ˣ. Tipp ins Bild, wohin ihr Punkt (0 | 1) bei y = 2^(x − 1) − 2 wandert.',
               [1, -1], 'Getroffen: (1 | −1).',
               [{'bei': [-1, -1], 'text': 'Die Höhe stimmt. x − 1 schiebt aber nach rechts.',
                 'sprich': 'Die Höhe stimmt. x minus eins schiebt aber nach rechts.'},
                {'bei': [1, 3], 'text': 'Die Stelle stimmt. Minus 2 senkt den Punkt.',
                 'sprich': 'Die Stelle stimmt. Minus zwei senkt den Punkt.'},
                {'bei': [-2, 0], 'text': 'Vertauscht: Die Zahl im Exponenten schiebt waagrecht, die Zahl dahinter senkrecht.',
                 'sprich': 'Vertauscht: Die Zahl im Exponenten schiebt waagrecht, die Zahl dahinter senkrecht.'}],
               'Nicht ganz. Lies u im Exponenten und v dahinter ab.',
               sprich='Gestrichelt ist y gleich zwei hoch x. Tipp ins Bild, wohin ihr Punkt null, eins wandert, '
                      'wenn die Gleichung y gleich zwei hoch x minus eins, minus zwei heisst.',
               falsch_sprich='Nicht ganz. Lies u im Exponenten und v dahinter ab.'),
         wahl('Frage 3', 'Im Bild ist eine verschobene Hyperbel. Welche Gleichung gehört dazu?',
              ['y = 1/(x + 1) + 2', 'y = 1/(x − 1) + 2', 'y = 1/(x + 2) − 1'], 0,
              {0: 'Ja.',
               1: 'v stimmt. Die senkrechte Asymptote liegt links der y-Achse: Für welches x wird der Nenner null?',
               2: 'Vertauscht: Die senkrechte Asymptote gibt u, die waagrechte gibt v.'},
              rueck_sprich={1: 'v stimmt. Die senkrechte Asymptote liegt links der y-Achse: Für welches x wird der Nenner null?',
                            2: 'Vertauscht: Die senkrechte Asymptote gibt u, die waagrechte gibt v.'}, dreh_um=1),
         wahl('Frage 4', 'Die Kurve y = log₂(x − 3) + 1 ist definiert für …',
              ['alle x > 3', 'alle x > −3', 'alle x > 1'], 0,
              {0: 'Ja.',
               1: 'Setz zur Probe x = 0 ein: Was steht dann im Logarithmus?',
               2: 'Die 1 steht ausserhalb: Sie ändert die Werte, nicht die Definitionsmenge.'},
              sprich='Die Kurve y gleich Logarithmus zur Basis zwei von x minus drei, plus eins, ist definiert für …',
              rueck_sprich={1: 'Setz zur Probe x gleich null ein: Was steht dann im Logarithmus?',
                            2: 'Die Eins steht ausserhalb: Sie ändert die Werte, nicht die Definitionsmenge.'}, dreh_um=0),
         wahl('Frage 5', 'Und nun die Wertemenge: Welche Werte nimmt y = √(x − 2) − 1 an?',
              ['alle y ≥ −1', 'alle y ≥ 2', 'alle y ≥ 0'], 0,
              {0: 'Ja.',
               1: 'Die 2 gehört zu x: Sie verschiebt die Definitionsmenge, nicht die Werte.',
               2: 'Das gilt für die Grundkurve. Was macht die Zahl ausserhalb mit den Werten?'},
              sprich='Und nun die Wertemenge: Welche Werte nimmt y gleich Wurzel aus x minus zwei, minus eins an?',
              rueck_sprich={1: 'Die Zwei gehört zu x: Sie verschiebt die Definitionsmenge, nicht die Werte.',
                            2: 'Das gilt für die Grundkurve. Was macht die Zahl ausserhalb mit den Werten?'}, dreh_um=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
CLIP = 'strecken-spiegeln'
clip('strecken-spiegeln', 'Graphen verwandeln: strecken, stauchen, spiegeln',
     'Der Faktor a in y = a · f(x − u) + v: strecken, stauchen und an der x-Achse spiegeln. Dazu die Spiegelung an der '
     'y-Achse, die Reihenfolge der Schritte und der Weg vom Graphen zur Gleichung.',
     ['Streckung', 'Stauchung', 'Spiegelung', 'Parameter a', 'Funktionsgleichung bestimmen'], [
         sz('Strecken',
            'Ein Faktor vor der Funktion multipliziert jeden Wert. Bei zwei mal Wurzel x liegt jeder Punkt doppelt so hoch: '
            'Die Kurve wird in y-Richtung gestreckt. Mit dem Faktor ein halb wird sie gestaucht.',
            f(r'y = \fa{a} \cdot \sqrt{x}', 300, 60, ein=0.4),
            n('@\\fa{a = 2}@: gestreckt', 430, 'blau', ein='@gestreckt'),
            n('@\\fa{a = 0.5}@: gestaucht', 520, 'blau', ein='@gestaucht'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('a*sqrt(x)', 1, parameter=[['@Wurzel', {'a': 1}], ['@doppelt>', {'a': 2}], ['@Mit', {'a': 2}], ['@gestaucht', {'a': 0.5}]],
                                     punkte=[{'x': 4, 'text': '({x} | {y})', 'farbe': 1, 'lage': 'unten rechts'}])],
                 punkte=[pt(4, 2, 5)])),
         sz('Spiegeln',
            'Ein negativer Faktor klappt die Kurve um: Aus jedem Wert wird seine Gegenzahl. '
            'Minus Wurzel x ist die Wurzelkurve, gespiegelt an der x-Achse.',
            f(r'y = \fa{-}\sqrt{x}', 300, 60, ein='@Minus'),
            n('@\\fa{a \\lt 0}@:|an der @x@-Achse gespiegelt', 430, 'blau', ein='@gespiegelt'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('a*sqrt(x)', 1, parameter=[['@klappt', {'a': 1}], ['@Gegenzahl', {'a': -1}]],
                                     punkte=[{'x': 4, 'text': '({x} | {y})', 'farbe': 1, 'lage': 'unten rechts'}])])),
         sz('Andere Spiegelung',
            'Etwas anderes passiert, wenn das Minus bei x steht. Wurzel aus minus x gibt es nur für negative x und für null: '
            'Die Kurve klappt nach links, gespiegelt an der y-Achse.',
            f(r'y = \sqrt{\fb{-}x}', 300, 60, ein='@Wurzel'),
            n('Minus bei @x@:|an der @y@-Achse gespiegelt', 430, 'orange', ein='@gespiegelt'),
            graf(fen(-6.5, 6.5, -6.5, 6.5), kurven=[kurve('sqrt(x)', 5, gestrichelt=True), kurve('sqrt(-x)', 1, ein='@klappt')],
                 punkte=[pt(4, 2, 5, '(4 | 2)', [4, 2.8], 'middle'), pt(-4, 2, 1, '(−4 | 2)', [-4, 2.8], 'middle', ein='@links')])),
         sz('Reihenfolge',
            'Alles zusammen: zwei mal Wurzel aus x minus eins, minus drei. Zuerst strecken: Aus vier, zwei wird vier, vier. '
            'Dann verschieben, eins nach rechts und drei nach unten: Der Punkt landet bei fünf, eins.',
            f(r'y = \fa{2}\sqrt{x \fb{\,-\, 1}} \fc{\,-\, 3}', 300, 58, ein=0.4),
            f(r'(x_0 \mid y_0) \;\mapsto\; (x_0 \fb{+ u} \mid \fa{a} \cdot y_0 \fc{+ v})', 430, 44, ein='@Dann'),
            n('zuerst strecken,|dann verschieben', 550, 'blau', ein='@landet'),
            graf(W_WU, kurven=[kurve('sqrt(x)', 5, gestrichelt=True),
                               kurve('a*sqrt(x-u)+v', 1, parameter=[['@Aus#2', {'a': 1, 'u': 0, 'v': 0}], ['@wird>', {'a': 2, 'u': 0, 'v': 0}],
                                                                    ['@Dann', {'a': 2, 'u': 0, 'v': 0}], ['@rechts>', {'a': 2, 'u': 1, 'v': 0}], ['@unten>', {'a': 2, 'u': 1, 'v': -3}]],
                                     punkte=[{'x': 'u+4', 'text': '({x} | {y})', 'farbe': 1, 'lage': 'unten rechts'}])],
                 punkte=[pt(4, 2, 5)])),
         sz('Rückwärts',
            'Und rückwärts, vom Graphen zur Gleichung. Diese Hyperbel hat die Asymptoten x gleich eins und y gleich minus eins: '
            'Das sind u und v. Für a brauchst du einen weiteren Punkt, hier drei, null. '
            'Einsetzen: null gleich a durch zwei, minus eins. Also ist a gleich zwei.',
            f(r'y = \dfrac{\fa{a}}{x \fb{\,-\, 1}} \fc{\,-\, 1}', 300, 54, ein='@Das'),
            f(r'0 = \dfrac{\fa{a}}{3 - 1} - 1', 450, 50, ein='@hier+1.6'),
            f(r'\fa{a = 2}', 590, 56, ein='@Also'),
            graf(W10, kurven=[kurve('2/(x-1)-1', 1)],
                 strecken=[lot([1, -5.5], [1, 5.5], 2, ein='@hat'), lot([-5.5, -1], [5.5, -1], 3, ein='@hat+0.6')],
                 punkte=[pt(3, 0, 5, '(3 | 0)', [3.2, 0.7], ein='@weiteren')])),
         sz('Merke',
            'Zum Mitnehmen: a streckt oder staucht in y-Richtung, ein negatives a spiegelt an der x-Achse. '
            'Zuerst strecken, dann verschieben. Vom Graphen zur Gleichung: Typ erkennen, u und v ablesen, a mit einem Punkt berechnen.',
            titel('Zum Mitnehmen', 260, 76),
            f(r'y = \fa{a} \cdot f(x \fb{\,-\, u}) \fc{\,+\, v}', 390, 56, ein=0.4),
            n('Typ erkennen|@\\fb{u}@ und @\\fc{v}@ ablesen|@\\fa{a}@ mit einem Punkt berechnen', 520, 'blau', 42, ein='@Typ'),
            graf(W10, kurven=[kurve('2/(x-1)-1', 1)],
                 strecken=[lot([1, -5.5], [1, 5.5], 2), lot([-5.5, -1], [5.5, -1], 3)],
                 punkte=[pt(3, 0, 5, ein='@Punkt')])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-strecken-spiegeln'
clip('kontrolle-strecken-spiegeln', 'Graphen verwandeln: Kontrollfragen zu Strecken und Spiegeln',
     'Fünf Fragen zu Faktor und Spiegelung: eine gespiegelte Wurzelkurve erkennen, einen Punkt mitnehmen, a berechnen, '
     'die Spiegelung an der y-Achse und die Reihenfolge der Schritte.',
     ['Streckung', 'Spiegelung', 'Parameter a', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Kurve beginnt bei null, zwei und fällt nach rechts. Sie ist an der x-Achse gespiegelt und um zwei gehoben: '
            'minus Wurzel x, plus zwei. Nach links geklappt ist sie nicht.',
            f(r'y = \fa{-}\sqrt{x} \fc{\,+\, 2}', 300, 58, ein=1.0),
            n('fällt nach rechts: @\\fa{a = -1}@|Startpunkt @(0 \\mid \\fc{2})@', 430, 'blau', ein='@gespiegelt'),
            graf(W_WU, kurven=[kurve('-sqrt(x)+2', 1, gegeben=True), kurve('sqrt(x)', 5, gestrichelt=True, ein=1.0)],
                 punkte=[pt(0, 2, 5, '(0 | 2)', [0.4, 2.7], ein=1.0), pt(4, 0, 5, '(4 | 0)', [4.2, 0.7], ein='@gehoben')])),
         sz('Frage 2',
            'Zuerst strecken: vier mal zwei gibt acht. Dann verschieben: eins nach rechts, zwei nach unten. '
            'Aus zwei, vier wird drei, sechs.',
            f(r'y = \fa{2}(x \fb{\,-\, 1})^2 \fc{\,-\, 2}', 300, 56, ein=0.05, gegeben=True),
            f(r'(2 \mid 4) \;\mapsto\; (2 \fb{+ 1} \mid \fa{2} \cdot 4 \fc{- 2})', 420, 46, ein='@Dann'),
            n('neuer Punkt @(3 \\mid 6)@', 540, 'blau', ein='@Aus'),
            graf(fen(-3.5, 6.5, -2.5, 7.5), kurven=[kurve('x**2', 5, gestrichelt=True, gegeben=True), kurve('2*(x-1)**2-2', 1, ein=1.0)],
                 punkte=[pt(2, 4, 5, '(2 | 4)', [1.6, 4.4], 'end', gegeben=True), pt(3, 6, 3, '(3 | 6)', [3.4, 5.6], ein='@Aus')])),
         sz('Frage 3',
            'Setz den Punkt ein: null gleich a durch zwei, plus eins. Also ist a durch zwei gleich minus eins, '
            'und a gleich minus zwei. Die Hyperbel ist gespiegelt.',
            f(r'y = \dfrac{\fa{a}}{x} + 1, \quad (2 \mid 0)', 300, 52, ein=0.05, gegeben=True),
            f(r'0 = \dfrac{\fa{a}}{2} + 1', 450, 48, ein='@null'),
            f(r'\Rightarrow\; \dfrac{\fa{a}}{2} = -1', 450, 48, x=LX + 300, ein='@Also'),
            f(r'\fa{a = -2}', 590, 56, ein='@und'),
            graf(W10, kurven=[kurve('-2/x+1', 1, ein=1.0)],
                 strecken=[lot([-5.5, 1], [5.5, 1], 3, ein=1.0)],
                 punkte=[pt(2, 0, 5, '(2 | 0)', [2.3, -0.9], ein=1.0)])),
         sz('Frage 4',
            'Das Minus steht bei x. Aus dem Punkt eins, zwei wird minus eins, zwei: '
            'Die Stelle wechselt das Vorzeichen, der Wert bleibt. Das ist die Spiegelung an der y-Achse — die Kurve fällt jetzt.',
            f(r'y = 2^{\fb{-}x}', 300, 60, ein=0.05, gegeben=True),
            f(r'(1 \mid 2) \;\mapsto\; (\fb{-1} \mid 2)', 420, 50, ein='@Aus'),
            n('an der @y@-Achse gespiegelt', 540, 'orange', ein='@Spiegelung'),
            graf(W10, kurven=[kurve('2**x', 5, gestrichelt=True, ein=1.0), kurve('2**(-x)', 1, ein=1.0)],
                 punkte=[pt(1, 2, 5, '(1 | 2)', [1.4, 1.7], ein='@Aus'), pt(-1, 2, 1, '(−1 | 2)', [-1.4, 1.7], 'end', ein='@wird')])),
         sz('Frage 5',
            'Die Stelle: eins minus zwei gibt minus eins. Der Wert: zuerst mal drei, das gibt drei, dann minus eins, das gibt zwei. '
            'Der Punkt wandert nach minus eins, zwei.',
            f(r'y = \fa{3}\sqrt{x \fb{\,+\, 2}} \fc{\,-\, 1}', 300, 56, ein=0.05, gegeben=True),
            f(r'(1 \mid 1) \;\mapsto\; (1 \fb{- 2} \mid \fa{3} \cdot 1 \fc{- 1})', 420, 46, ein='@Wert'),
            n('neuer Punkt @(-1 \\mid 2)@', 540, 'blau', ein='@wandert'),
            graf(W10, kurven=[kurve('sqrt(x)', 5, gestrichelt=True, ein=1.0), kurve('3*sqrt(x+2)-1', 1, ein=1.0)],
                 punkte=[pt(1, 1, 5, '(1 | 1)', [1.4, 0.4], ein=1.0), pt(-1, 2, 3, '(−1 | 2)', [-1.4, 2.5], 'end', ein='@wandert')])),
         sz('Merke',
            'Zum Mitnehmen: Das Minus vor der Funktion klappt nach unten, das Minus bei x klappt nach links. '
            'Beim Mitnehmen eines Punktes zuerst mit a multiplizieren, dann v dazuzählen.',
            titel('Zum Mitnehmen', 260, 76),
            n('@-f(x)@: an der @x@-Achse gespiegelt|@f(-x)@: an der @y@-Achse gespiegelt|zuerst mal @\\fa{a}@, dann plus @\\fc{v}@', 400, 'blau', 42, ein='@vor'),
            graf(fen(-6.5, 6.5, -6.5, 6.5), kurven=[kurve('sqrt(x)', 5, gestrichelt=True), kurve('-sqrt(x)', 1, ein='@unten'), kurve('sqrt(-x)', 2, ein='@links')])),
     ], [
         wahl('Frage 1', 'Welche Gleichung passt zur Kurve im Bild?',
              ['y = −√x + 2', 'y = √(−x) + 2', 'y = √x − 2'], 0,
              {0: 'Ja.',
               1: 'Das Minus bei x würde die Kurve nach links klappen. Diese läuft nach rechts.',
               2: 'Wo beginnt die Kurve — über oder unter der x-Achse? Und steigt sie?'},
              rueck_sprich={1: 'Das Minus bei x würde die Kurve nach links klappen. Diese läuft nach rechts.',
                            2: 'Wo beginnt die Kurve — über oder unter der x-Achse? Und steigt sie?'}, dreh_um=0),
         klick('Frage 2', 'Der Punkt (2 | 4) liegt auf y = x². Tipp ins Bild, wo er auf y = 2(x − 1)² − 2 landet.',
               [3, 6], 'Getroffen: (3 | 6).',
               [{'bei': [3, 2], 'text': 'Die Stelle stimmt. Beim Wert fehlt der Faktor 2: zuerst strecken, dann verschieben.',
                 'sprich': 'Die Stelle stimmt. Beim Wert fehlt der Faktor zwei: zuerst strecken, dann verschieben.'},
                {'bei': [3, 4], 'text': 'Die Stelle stimmt. Die Reihenfolge beim Wert: zuerst mal 2, dann minus 2.',
                 'sprich': 'Die Stelle stimmt. Die Reihenfolge beim Wert: zuerst mal zwei, dann minus zwei.'},
                {'bei': [1, 6], 'text': 'Der Wert stimmt. x − 1 schiebt aber nach rechts.',
                 'sprich': 'Der Wert stimmt. x minus eins schiebt aber nach rechts.'}],
               'Nicht ganz. Neue Stelle: x plus u. Neuer Wert: a mal y, dann plus v.',
               sprich='Der Punkt zwei, vier liegt auf y gleich x Quadrat. Tipp ins Bild, wo er landet, '
                      'wenn die Gleichung y gleich zwei mal Klammer x minus eins im Quadrat, minus zwei heisst.',
               falsch_sprich='Nicht ganz. Neue Stelle: x plus u. Neuer Wert: a mal y, dann plus v.'),
         wahl('Frage 3', 'Eine Hyperbel y = a/x + 1 läuft durch (2 | 0). Wie gross ist a?',
              ['a = −2', 'a = 2', 'a = −1'], 0,
              {0: 'Ja.',
               1: 'Der Betrag stimmt. Setz den Punkt ein und achte auf das Vorzeichen.',
               2: 'Du hast erst a/2. Was fehlt noch?'},
              sprich='Eine Hyperbel y gleich a durch x, plus eins, läuft durch den Punkt zwei, null. Wie gross ist a?',
              rueck_sprich={1: 'Der Betrag stimmt. Setz den Punkt ein und achte auf das Vorzeichen.',
                            2: 'Du hast erst a durch zwei. Was fehlt noch?'}, dreh_um=2),
         wahl('Frage 4', 'Aus y = 2ˣ wird y = 2^(−x). Was passiert mit dem Graphen?',
              ['Spiegelung an der y-Achse', 'Spiegelung an der x-Achse', 'Verschiebung nach links'], 0,
              {0: 'Ja.',
               1: 'Dafür müsste das Minus vor der ganzen Funktion stehen. Wo steht es hier?',
               2: 'Verschoben wird mit einer Zahl, die zu x addiert wird. Hier wechselt x das Vorzeichen.'},
              sprich='Aus y gleich zwei hoch x wird y gleich zwei hoch minus x. Was passiert mit dem Graphen?',
              rueck_sprich={1: 'Dafür müsste das Minus vor der ganzen Funktion stehen. Wo steht es hier?',
                            2: 'Verschoben wird mit einer Zahl, die zu x addiert wird. Hier wechselt x das Vorzeichen.'}, dreh_um=1),
         wahl('Frage 5', 'Wohin wandert der Punkt (1 | 1) von y = √x auf der Kurve y = 3√(x + 2) − 1?',
              ['(−1 | 2)', '(3 | 2)', '(−1 | 0)'], 0,
              {0: 'Ja.',
               1: 'Der Wert stimmt. x + 2 schiebt aber nach links.',
               2: 'Die Stelle stimmt. Beim Wert: zuerst mal 3, dann minus 1.'},
              sprich='Wohin wandert der Punkt eins, eins von y gleich Wurzel x auf der Kurve y gleich drei mal Wurzel aus x plus zwei, minus eins?',
              rueck_sprich={1: 'Der Wert stimmt. x plus zwei schiebt aber nach links.',
                            2: 'Die Stelle stimmt. Beim Wert: zuerst mal drei, dann minus eins.'}, dreh_um=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
CLIP = 'ungleichung-sehen'
FU, GU = 'x**2-3', 'x-1'
UG = lambda **kw: [kurve(FU, 1, **kw), kurve(GU, 5, **kw)]
clip('ungleichung-sehen', 'Graphen verwandeln: wo eine Kurve unter der anderen liegt',
     'Gleichungen und Ungleichungen am Graphen: Schnittstellen und Definitionslücken teilen die x-Achse in Abschnitte, ein Testwert entscheidet. '
     'Was sich nicht ausrechnen lässt, wird in der Tabelle eingekreist.',
     ['Ungleichung', 'Schnittpunkt', 'Lösungsmenge', 'Intervall', 'Testwert', 'Wertetabelle'], [
         sz('Zwei Graphen',
            'Zwei Graphen im selben Bild: die Parabel f und die Gerade g. Wo sie sich schneiden, haben beide denselben Wert. '
            'Die Schnittstellen berechnest du durch Gleichsetzen: minus eins und zwei.',
            f(r'\fa{f(x) = x^2 - 3}, \quad g(x) = x - 1', 290, 46, ein=0.4),
            f(r'x^2 - 3 = x - 1', 400, 50, ein='@Schnittstellen'),
            f(r'x^2 - x - 2 = 0', 490, 50, ein='@Gleichsetzen'),
            f(r'\fb{x_1 = -1}, \quad \fb{x_2 = 2}', 590, 52, ein='@minus'),
            graf(W_UG, kurven=UG(),
                 punkte=[pt(-1, -2, 2, ein='@schneiden'), pt(2, 1, 2, ein='@schneiden+0.4'),
                         pt(-1, -2, 2, '(−1 | −2)', [-1.4, -2.1], 'end', ein='@minus'), pt(2, 1, 2, '(2 | 1)', [2.4, 0.6], ein='@minus+0.5')])),
         sz('Darunter',
            'Zwischen den Schnittstellen liegt die Parabel unter der Geraden. Dort ist f von x kleiner als g von x. '
            'Prüf es mit einem Testwert, zum Beispiel null: f gibt minus drei, g gibt minus eins. Stimmt.',
            f(r'\fa{f(x)} \lt g(x)', 300, 58, ein='@kleiner'),
            f(r'\text{Testwert } 0: \quad \fa{-3} \lt -1 \;\checkmark', 430, 48, ein='@Testwert'),
            graf(W_UG, kurven=UG(),
                 figuren=intervall(W_UG, -1, 2, 3, ein='@Zwischen'),
                 strecken=[lot([0, -3], [0, -1], 2, ein='@Testwert')],
                 punkte=[pt(-1, -2, 2), pt(2, 1, 2), pt(0, -3, 1, '−3', [0.35, -3.3], ein='@gibt'), pt(0, -1, 5, '−1', [0.35, -0.75], ein='@gibt#2')])),
         sz('Lösungsmenge',
            'Die Lösung der Ungleichung sind also Stellen auf der x-Achse: alle x zwischen minus eins und zwei. '
            'Die Schnittstellen selbst gehören nicht dazu, denn dort sind die Werte gleich.',
            f(r'x^2 - 3 \lt x - 1', 300, 54, ein=0.4),
            f(r'\mathbb{L} = \,]\fc{-1};\, \fc{2}[', 430, 58, ein='@alle'),
            n('Schnittstellen gehören|bei @\\lt@ nicht dazu', 550, 'gruen', ein='@selbst'),
            graf(W_UG, kurven=UG(), figuren=intervall(W_UG, -1, 2, 3),
                 strecken=[lot([-1, -2], [-1, 0], 2, ein='@Stellen'), lot([2, 1], [2, 0], 2, ein='@Stellen')],
                 punkte=[pt(-1, -2, 2), pt(2, 1, 2)])),
         sz('Darüber',
            'Ausserhalb liegt die Parabel über der Geraden. Dort gilt f grösser als g: links von minus eins und rechts von zwei. '
            'Das sind zwei Intervalle.',
            f(r'x^2 - 3 \gt x - 1', 300, 54, ein=0.4),
            f(r'\mathbb{L} = \,]{-}\infty;\, \fc{-1}[ \;\cup\; ]\fc{2};\, \infty[', 430, 46, ein='@links'),
            graf(W_UG, kurven=UG(),
                 figuren=[balken([-4.5, 0], [-1, 0], 3, ein='@links'), balken([2, 0], [5.5, 0], 3, ein='@rechts')]
                         + klammer(W_UG, -1, 'rechts', 3, '@links') + klammer(W_UG, 2, 'links', 3, '@rechts'),
                 punkte=[pt(-1, -2, 2), pt(2, 1, 2)])),
         sz('Eine Lösung',
            'Wie viele Lösungen hat zwei hoch x gleich fünf minus x? Die Exponentialkurve steigt überall, die Gerade fällt überall. '
            'Sie können sich nur einmal treffen. Ausrechnen lässt sich die Stelle aber nicht.',
            f(r'\fa{2^x} = 5 - x', 300, 58, ein=0.4),
            n('@\\fa{f}@ steigt, @g@ fällt:|höchstens eine Schnittstelle', 430, 'blau', ein='@einmal'),
            graf(W_EX, kurven=[kurve('2**x', 1, ein='@Exponentialkurve'), kurve('5-x', 5, ein='@Gerade')])),
         sz('Einkreisen',
            'Dann hilft die Tabelle des Rechners. Bei eins Komma sieben ist f noch kleiner als g, bei eins Komma acht schon grösser. '
            'Dazwischen liegt die Schnittstelle. Mit kleinerem Schritt kreist du sie weiter ein.',
            f(TAB3([['x', '1.6', '1.7', '1.8'], ['f(x)', '3.03', '3.25', '3.48'], ['g(x)', '3.4', '3.3', '3.2']]), 320, 48, ein='@Tabelle'),
            n('Wechsel zwischen @\\fb{1.7}@ und @\\fb{1.8}@', 545, 'orange', ein='@Dazwischen'),
            n('Step 0.01: zwischen @1.71@ und @1.72@|bei @1.715@ noch @f \\lt g@: @x \\approx 1.72@', 620, 'blau', 40, ein='@kleinerem'),
            graf(W_EX, kurven=[kurve('2**x', 1), kurve('5-x', 5)],
                 figuren=[balken([1.7, 0], [1.8, 0], 2, ein='@Dazwischen')],
                 strecken=[lot([1.75, 0], [1.75, 3.3], 2, ein='@Dazwischen')])),
         sz('Merke',
            'Zum Mitnehmen: Schnittstellen berechnen. Sie teilen die x-Achse in Abschnitte — genauso wie Stellen, an denen eine '
            'Funktion nicht definiert ist. In jedem Abschnitt entscheidet ein Testwert, '
            'welcher Graph oben liegt. Und was sich nicht ausrechnen lässt, wird in der Tabelle eingekreist.',
            titel('Zum Mitnehmen', 260, 76),
            n('Schnittstellen berechnen|Testwert je Abschnitt|(auch Lücken von @D@ trennen)|Lösungsmenge als Intervall|sonst: Tabelle, Step verkleinern', 390, 'blau', 42, ein='@teilen'),
            graf(W_UG, kurven=UG(), figuren=intervall(W_UG, -1, 2, 3, ein='@Testwert'), punkte=[pt(-1, -2, 2), pt(2, 1, 2)])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-ungleichung-sehen'
W_K1 = fen(-4.5, 7.5, -2.5, 9.5)
W_K2 = fen(-3.5, 5.5, -3.5, 5.5)                                   # Klickfrage: enger als W10, grösseres Ziel am Handy
W_K5 = fen(-5.5, 6.5, -5.5, 6.5)
clip('kontrolle-ungleichung-sehen', 'Graphen verwandeln: Kontrollfragen zu Ungleichungen am Graphen',
     'Fünf Fragen: eine Ungleichung am Bild lösen, den Schnittpunkt zweier Parabeln setzen, die Anzahl Lösungen begründen, '
     'eine Schnittstelle in der Tabelle einkreisen und die Ränder der Lösungsmenge.',
     ['Ungleichung', 'Schnittpunkt', 'Lösungsmenge', 'Wertetabelle', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Parabel liegt zwischen den beiden Schnittpunkten unter der Geraden. Die Schnittstellen sind minus eins und drei. '
            'Weil nur kleiner verlangt ist, gehören sie nicht dazu.',
            f(r'\fa{x^2 - 1} \lt 2x + 2', 300, 54, ein=0.05, gegeben=True),
            f(r'\mathbb{L} = \,]\fc{-1};\, \fc{3}[', 430, 58, ein='@Schnittstellen'),
            graf(W_K1, kurven=[kurve('x**2-1', 1, gegeben=True), kurve('2*x+2', 5, gegeben=True)],
                 figuren=intervall(W_K1, -1, 3, 3, ein='@zwischen'),
                 punkte=[pt(-1, 0, 2, gegeben=True), pt(3, 8, 2, '(3 | 8)', [3.4, 7.6], gegeben=True)])),
         sz('Frage 2',
            'Gleichsetzen und alles auf eine Seite: zwei x Quadrat minus vier x gleich null. Ausgeklammert: '
            'zwei x mal Klammer x minus zwei. Also x gleich null oder x gleich zwei. Das grössere x ist zwei, und f von zwei ist drei.',
            f(r'x^2 - 1 = -x^2 + 4x - 1', 290, 46, ein=1.0),
            f(r'2x^2 - 4x = 0', 385, 46, ein='@Seite'),
            f(r'2x \cdot (x - 2) = 0 \;\Rightarrow\; x = 0,\; x = 2', 480, 42, ein='@Ausgeklammert'),
            f(r'f(2) = 2^2 - 1 = \fc{3}', 575, 50, ein='@und#2'),
            graf(W_K2, kurven=[kurve('x**2-1', 1, ein=1.0), kurve('-x**2+4*x-1', 5, ein=1.0)],
                 punkte=[pt(0, -1, 5, '(0 | −1)', [0.5, -1.9], ein='@Also'), pt(2, 3, 3, '(2 | 3)', [2.6, 3.2], ein='@und#2+0.8')])),
         sz('Frage 3',
            'Steigt die eine Kurve überall und fällt die andere überall, dann wächst der Abstand nach dem Treffen nur noch. '
            'Ein zweites Treffen ist unmöglich: höchstens ein Schnittpunkt.',
            n('@\\fa{f}@ steigt, @g@ fällt:|höchstens ein Schnittpunkt', 300, 'blau', ein='@höchstens'),
            graf(W_EX, kurven=[kurve('2**x', 1, ein=1.0), kurve('5-x', 5, ein=1.0)])),
         sz('Frage 4',
            'Vergleich Zeile für Zeile. Bei eins Komma drei ist f noch kleiner als g. Bei eins Komma vier ist f grösser. '
            'Der Wechsel und damit die Schnittstelle liegt dazwischen.',
            f(TAB3([['x', '1.2', '1.3', '1.4'], ['f(x)', '1.728', '2.197', '2.744'], ['g(x)', '2.8', '2.7', '2.6']]), 320, 46, ein=0.05, gegeben=True),
            n('@\\fb{1.3}@: @f \\lt g@|@\\fb{1.4}@: @f \\gt g@', 545, 'orange', ein='@kleiner+1.2'),
            n('Schnittstelle zwischen @1.3@ und @1.4@', 665, 'blau', ein='@Wechsel'),
            graf(fen(-1.5, 4.5, -1.5, 4.5), kurven=[kurve('x**3', 1, ein=1.0), kurve('4-x', 5, ein=1.0)],
                 figuren=[balken([1.3, 0], [1.4, 0], 2, ein='@Wechsel')])),
         sz('Frage 5',
            'Zwischen minus zwei und drei liegt die Parabel unter der Geraden. Verlangt ist kleiner oder gleich: '
            'An den Schnittstellen sind die Werte gleich, also gehören sie dazu. Das Intervall ist geschlossen.',
            f(r'\fa{x^2 - 4} \leq x + 2', 300, 54, ein=0.05, gegeben=True),
            f(r'\mathbb{L} = [\fc{-2};\, \fc{3}]', 430, 58, ein='@gehören'),
            n('bei @\\leq@ gehören die|Schnittstellen dazu', 550, 'gruen', ein='@geschlossen'),
            graf(W_K5, kurven=[kurve('x**2-4', 1, ein=1.0), kurve('x+2', 5, ein=1.0)],
                 figuren=intervall(W_K5, -2, 3, 3, offen=False, ein='@Verlangt'),
                 punkte=[pt(-2, 0, 2, ein=1.0), pt(3, 5, 2, '(3 | 5)', [3.4, 4.6], ein=1.0)])),
         sz('Merke',
            'Zum Mitnehmen: Die Lösung einer Ungleichung sind Stellen auf der x-Achse. Schau auf das Zeichen: '
            'Nur bei kleiner gleich und grösser gleich gehören die Schnittstellen dazu.',
            titel('Zum Mitnehmen', 260, 76),
            n('Lösung: Stellen auf der @x@-Achse|@\\lt@, @\\gt@: Ränder offen|@\\leq@, @\\geq@: Ränder gehören dazu', 400, 'blau', 42, ein='@Stellen'),
            graf(W_UG, kurven=UG(), figuren=intervall(W_UG, -1, 2, 3, ein='@Stellen'), punkte=[pt(-1, -2, 2), pt(2, 1, 2)])),
     ], [
         wahl('Frage 1', 'Blau ist f(x) = x² − 1, dunkel g(x) = 2x + 2. Für welche x gilt f(x) < g(x)?',
              ['−1 < x < 3', 'x < −1 oder x > 3', '−1 ≤ x ≤ 3'], 0,
              {0: 'Ja.',
               1: 'Dort liegt die Parabel über der Geraden. Gefragt ist, wo sie darunter liegt.',
               2: 'Der Bereich stimmt. Gilt an den Schnittstellen «kleiner»?'},
              sprich='Blau ist f von x gleich x Quadrat minus eins, dunkel g von x gleich zwei x plus zwei. Für welche x gilt f von x kleiner als g von x?',
              rueck_sprich={1: 'Dort liegt die Parabel über der Geraden. Gefragt ist, wo sie darunter liegt.',
                            2: 'Der Bereich stimmt. Gilt an den Schnittstellen kleiner?'}, dreh_um=1),
         klick('Frage 2', 'f(x) = x² − 1 und g(x) = −x² + 4x − 1 schneiden sich zweimal. Tipp den Schnittpunkt mit dem grösseren x ins Bild.',
               [2, 3], 'Getroffen: (2 | 3).',
               [{'bei': [0, -1], 'text': 'Das ist der andere Schnittpunkt. Gefragt ist der mit dem grösseren x.',
                 'sprich': 'Das ist der andere Schnittpunkt. Gefragt ist der mit dem grösseren x.'},
                {'bei': [2, 0], 'text': 'Die Stelle stimmt. Setz sie in f ein für den y-Wert.',
                 'sprich': 'Die Stelle stimmt. Setz sie in f ein für den y-Wert.'},
                {'bei': [-2, 3], 'text': 'Prüf das Vorzeichen deiner Lösungen durch Einsetzen in beide Terme.',
                 'sprich': 'Prüf das Vorzeichen deiner Lösungen durch Einsetzen in beide Terme.'}],
               'Nicht ganz. Setz die Terme gleich, bring alles auf eine Seite und löse.',
               sprich='f von x gleich x Quadrat minus eins und g von x gleich minus x Quadrat plus vier x minus eins schneiden sich zweimal. '
                      'Tipp den Schnittpunkt mit dem grösseren x ins Bild.',
               falsch_sprich='Nicht ganz. Setz die Terme gleich, bring alles auf eine Seite und löse.'),
         wahl('Frage 3', 'Eine Funktion steigt überall, eine andere fällt überall. Wie viele Schnittpunkte können ihre Graphen haben?',
              ['höchstens einen', 'genau zwei', 'beliebig viele'], 0,
              {0: 'Ja.',
               1: 'Stell dir vor, sie haben sich getroffen. Kommen sie sich danach noch einmal näher?',
               2: 'Stell dir vor, sie haben sich getroffen. Kommen sie sich danach noch einmal näher?'},
              rueck_sprich={1: 'Stell dir vor, sie haben sich getroffen. Kommen sie sich danach noch einmal näher?',
                            2: 'Stell dir vor, sie haben sich getroffen. Kommen sie sich danach noch einmal näher?'}, dreh_um=2),
         wahl('Frage 4', 'Tabelle zu f(x) = x³ und g(x) = 4 − x: Wo liegt die Schnittstelle?',
              ['1.3 bis 1.4', '1.2 bis 1.3', 'rechts von 1.4'], 0,
              {0: 'Ja.',
               1: 'Vergleich bei 1.2 und bei 1.3: Ist f dort grösser oder kleiner als g?',
               2: 'Bei 1.4 ist f schon grösser als g. Wo war es noch umgekehrt?'},
              sprich='Die Tabelle gehört zu f von x gleich x hoch drei und g von x gleich vier minus x. Wo liegt die Schnittstelle?',
              rueck_sprich={1: 'Vergleich bei eins Komma zwei und bei eins Komma drei: Ist f dort grösser oder kleiner als g?',
                            2: 'Bei eins Komma vier ist f schon grösser als g. Wo war es noch umgekehrt?'}, dreh_um=1),
         wahl('Frage 5', 'x² − 4 ≤ x + 2: Die Schnittstellen sind −2 und 3. Welche Lösungsmenge stimmt?',
              ['[−2; 3]', ']−2; 3[', ']−∞; −2] ∪ [3; ∞['], 0,
              {0: 'Ja.',
               1: 'Der Bereich stimmt. Schau auf das Zeichen: Ist Gleichheit erlaubt?',
               2: 'Setz den Testwert 0 ein: Stimmt die Ungleichung dort?'},
              sprich='x Quadrat minus vier kleiner gleich x plus zwei: Die Schnittstellen sind minus zwei und drei. Welche Lösungsmenge stimmt?',
              rueck_sprich={1: 'Der Bereich stimmt. Schau auf das Zeichen: Ist Gleichheit erlaubt?',
                            2: 'Setz den Testwert null ein: Stimmt die Ungleichung dort?'}, dreh_um=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
CLIP = 'extremwert'
W_PLAN = fen(-4, 44, -14, 34, xt=[0, 10, 20, 30, 40], yt=[0, 10, 20], xname='', yname='')   # Grundriss in Metern: x und y heissen die Seiten, nicht die Achsen
W_ZIEL = fen(-3, 23, -30, 230, xt=[0, 5, 10, 15, 20], yt=[0, 50, 100, 150, 200], xname='x', yname='A')
W_PAR = fen(-0.8, 3.8, -2, 11, xt=[0, 1, 2, 3], yt=[0, 3, 6, 9])
W_AP = fen(-0.5, 3.5, -1.5, 12, xt=[0, 1, 2, 3], yt=[0, 5, 10], xname='x', yname='A')
RECHTECK = lambda weg, **kw: [dict(art='strecke', von=[0, 0], bis=[0, 'w'], farbe=2, dicke=7, parameter=weg(), **kw),
                              dict(art='strecke', von=[0, 'w'], bis=['40-2*w', 'w'], farbe=5, dicke=7, parameter=weg(), **kw),
                              dict(art='strecke', von=['40-2*w', 'w'], bis=['40-2*w', 0], farbe=2, dicke=7, parameter=weg(), **kw)]
clip('extremwert', 'Graphen verwandeln: vom Sachverhalt zur Zielfunktion',
     'Extremwertaufgaben Schritt für Schritt: Zielgrösse, Nebenbedingung, Zielfunktion mit Definitionsmenge. '
     'Quadratisch und als Produkt geschrieben: Scheitel in der Mitte der Nullstellen. Sonst: mit der Tabelle einkreisen.',
     ['Extremwertaufgabe', 'Zielfunktion', 'Nebenbedingung', 'Maximum', 'Wertetabelle'], [
         sz('Aufgabe',
            'Vierzig Meter Zaun, eine Mauer, ein rechteckiges Gehege. An der Mauer braucht es keinen Zaun. '
            'Machst du das Gehege tief, wird es schmal. Machst du es breit, wird es flach. Wann ist die Fläche am grössten?',
            titel('40 m Zaun an einer Mauer', 270, 62),
            n('@\\fb{x}@: Seite senkrecht zur Mauer|@y@: Seite parallel zur Mauer', 420, 'blau', ein='@tief'),
            graf(W_PLAN, pfeile=False,
                 figuren=RECHTECK(lambda: [['@Gehege', {'w': 6}], ['@tief', {'w': 6}], ['@wird+0.5', {'w': 17}], ['@breit', {'w': 17}], ['@flach', {'w': 3}], ['@Fläche>', {'w': 6}]]),
                 strecken=[dict(von=[-4, 0], bis=[44, 0], farbe=5, dicke=9)],
                 texte=[dict(bei=[20, -5], text='Mauer', farbe=5, groesse=34)])),
         sz('Übersetzen',
            'Übersetz die Aufgabe. Die Zielgrösse ist die Fläche: x mal y. Die Nebenbedingung ist der Zaun: '
            'zweimal x plus y gibt vierzig. Aufgelöst: y gleich vierzig minus zwei x.',
            f(r'\text{Zielgrösse:} \quad \fc{A} = \fb{x} \cdot y', 300, 50, ein='@Fläche'),
            f(r'\text{Nebenbedingung:} \quad 2\fb{x} + y = 40', 420, 50, ein='@Nebenbedingung'),
            f(r'y = 40 - 2\fb{x}', 540, 54, ein='@Aufgelöst'),
            graf(W_PLAN, pfeile=False,
                 figuren=RECHTECK(lambda: [[0, {'w': 6}]]),   # nicht das Optimum 10 × 20 zeigen (Prüfung M5)
                 strecken=[dict(von=[-4, 0], bis=[44, 0], farbe=5, dicke=9)],
                 texte=[dict(bei=[20, -5], text='Mauer', farbe=5, groesse=34), dict(bei=[-2.2, 2], text='x', farbe=2, groesse=38, ein='@Zaun'),
                        dict(bei=[30.2, 2], text='x', farbe=2, groesse=38, ein='@Zaun'), dict(bei=[14, 8.5], text='y', farbe=5, groesse=38, ein='@Zaun')])),
         sz('Zielfunktion',
            'Eingesetzt hängt die Fläche nur noch von x ab: A von x gleich x mal Klammer vierzig minus zwei x. '
            'Sinnvoll sind nur x zwischen null und zwanzig — sonst gibt es kein Rechteck.',
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (40 - 2\fb{x})', 300, 54, ein='@hängt'),
            f(r'D = \,]0;\, 20[', 430, 54, ein='@Sinnvoll'),
            graf(W_ZIEL, kurven=[kurve('x*(40-2*x)', 3, von=0, bis=20, ein='@hängt+1.0',
                                       laeufer={'bahn': [['@Sinnvoll', 1], ['@gibt>', 19]], 'text': '', 'farbe': 2})])),
         sz('Scheitel',
            'Die Zielfunktion ist quadratisch, ihr Graph eine Parabel mit den Nullstellen null und zwanzig. '
            'Der Scheitel liegt in der Mitte, bei x gleich zehn. Dann ist y gleich zwanzig und die Fläche zweihundert Quadratmeter.',
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (40 - 2\fb{x})', 290, 50, ein=0.4),
            f(r'\text{Nullstellen } 0 \text{ und } 20 \;\Rightarrow\; \fb{x = 10}', 400, 44, ein='@Mitte'),
            f(r'y = 20,', 510, 50, ein='@Dann'),
            f(r'\fc{A = 200\ \text{m}^2}', 510, 50, x=LX + 230, ein='@Fläche'),
            graf(W_ZIEL, kurven=[kurve('x*(40-2*x)', 3, von=0, bis=20)],
                 strecken=[lot([10, 0], [10, 200], 2, ein='@Mitte')],
                 punkte=[pt(0, 0, 5, ein='@Parabel'), pt(20, 0, 5, ein='@Parabel+0.4'), pt(10, 200, 3, '(10 | 200)', [10.8, 212], ein='@Fläche')])),
         sz('Nicht quadratisch',
            'Nicht jede Zielfunktion ist quadratisch. Bei diesem Rechteck liegt eine Ecke auf der Parabel y gleich neun minus x Quadrat. '
            'Seine Fläche ist x mal Klammer neun minus x Quadrat. Da gibt es keinen Scheitel zum Ausrechnen.',
            f(r'y = 9 - \fb{x}^2', 300, 54, ein='@Parabel'),
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (9 - \fb{x}^2)', 410, 54, ein='@Seine'),
            f(r'D = \,]0;\, 3[', 510, 48, ein='@Seine+3.2'),
            n('nicht quadratisch:|kein Scheitel zum Ausrechnen', 610, 'rot', ein='@keinen'),
            graf(W_PAR, kurven=[kurve('9-x**2', 5, von=0, bis=3)],
                 figuren=[dict(art='strecke', von=['w', 0], bis=['w', '9-w**2'], farbe=3, dicke=7, parameter=[['@liegt', {'w': 1}], ['@Seine', {'w': 2.5}], ['@keinen>', {'w': 1.7}]]),
                          dict(art='strecke', von=[0, '9-w**2'], bis=['w', '9-w**2'], farbe=3, dicke=7, parameter=[['@liegt', {'w': 1}], ['@Seine', {'w': 2.5}], ['@keinen>', {'w': 1.7}]]),
                          dict(art='kreis', m=['w', '9-w**2'], r=0.07, farbe=5, fuellung=1, parameter=[['@liegt', {'w': 1}], ['@Seine', {'w': 2.5}], ['@keinen>', {'w': 1.7}]])])),
         sz('Tabelle',
            'Dann kreist du das Maximum in der Tabelle des Rechners ein. Die Werte steigen bis eins Komma sieben und fallen danach. '
            'Das Maximum liegt zwischen den beiden Nachbarn. Mit kleinerem Schritt wird es genauer.',
            f(TAB3([['x', '1.6', '1.7', '1.8'], ['A(x)', '10.304', '10.387', '10.368']]), 320, 48, ein='@Tabelle'),
            n('Maximum zwischen @\\fb{1.6}@ und @\\fb{1.8}@', 480, 'orange', ein='@Nachbarn'),
            n('Step 0.01: zwischen @1.72@ und @1.74@|@\\fb{x \\approx 1.73}@, @\\fc{A \\approx 10.39}@', 565, 'blau', ein='@kleinerem'),
            graf(W_AP, kurven=[kurve('x*(9-x**2)', 3, von=0, bis=3)],
                 figuren=[balken([1.6, 0], [1.8, 0], 2, ein='@Nachbarn')],
                 punkte=[pt(1.6, 10.304, 5, ein='@steigen'), pt(1.7, 10.387, 3, ein='@steigen+0.4'), pt(1.8, 10.368, 5, ein='@fallen')])),
         sz('Merke',
            'Zum Mitnehmen: Zielgrösse aufschreiben, Nebenbedingung auflösen, einsetzen, Definitionsmenge angeben. '
            'Ist die Zielfunktion quadratisch und als Produkt geschrieben, liegt der Scheitel in der Mitte der Nullstellen. '
            'Sonst: mit der Tabelle einkreisen. Und am Schluss alle gefragten Grössen nennen.',
            titel('Zum Mitnehmen', 260, 76),
            n('Zielgrösse · Nebenbedingung|Zielfunktion mit @D@|quadratisch als Produkt: Scheitel|in der Mitte der Nullstellen|sonst: Tabelle einkreisen', 390, 'blau', 42, ein='@auflösen'),
            graf(W_ZIEL, kurven=[kurve('x*(40-2*x)', 3, von=0, bis=20)],
                 punkte=[pt(10, 200, 3, '(10 | 200)', [10.8, 212], ein='@Scheitel')])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-extremwert'
W_K5E = fen(-1.5, 11.5, -10, 90, xt=[0, 2, 4, 6, 8, 10], yt=[0, 25, 50, 75], xname='x', yname='A')
clip('kontrolle-extremwert', 'Graphen verwandeln: Kontrollfragen zu Extremwertaufgaben',
     'Fünf Fragen: Nebenbedingung erkennen, Scheitel einer Zielfunktion, den höchsten Punkt setzen, ein Maximum in der '
     'Tabelle einkreisen und die Definitionsmenge der Zielfunktion.',
     ['Extremwertaufgabe', 'Zielfunktion', 'Nebenbedingung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Rundum heisst: Jede Seite kommt zweimal vor. Zweimal x plus zweimal y gibt achtundzwanzig. '
            'x mal y wäre die Fläche — das ist die Zielgrösse, nicht die Nebenbedingung.',
            f(r'2\fb{x} + 2y = 28', 300, 58, ein=1.0),
            n('Nebenbedingung: was fest ist|Zielgrösse: was gross werden soll', 430, 'blau', ein='@Fläche'),
            graf(fen(-4, 24, -10, 18, xt=[0, 10, 20], yt=[0, 10], xname='', yname=''), pfeile=False,
                 figuren=[dict(art='strecke', von=[0, 0], bis=[8, 0], farbe=5, dicke=7, gegeben=True), dict(art='strecke', von=[8, 0], bis=[8, 6], farbe=2, dicke=7, gegeben=True),
                          dict(art='strecke', von=[8, 6], bis=[0, 6], farbe=5, dicke=7, gegeben=True), dict(art='strecke', von=[0, 6], bis=[0, 0], farbe=2, dicke=7, gegeben=True)],
                 texte=[dict(bei=[4, 8], text='y', farbe=5, groesse=38, gegeben=True), dict(bei=[10, 2.4], text='x', farbe=2, groesse=38, gegeben=True)])),
         sz('Frage 2',
            'Die Nullstellen liest du an den Faktoren ab: null und vier. Der Scheitel liegt in der Mitte, bei x gleich zwei. '
            'Bei vier wäre die Fläche null.',
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (8 - 2\fb{x})', 300, 54, ein=0.05, gegeben=True),
            f(r'\text{Nullstellen } 0 \text{ und } 4 \;\Rightarrow\; \fb{x = 2}', 430, 46, ein='@Mitte'),
            graf(fen(-1.5, 5.5, -2, 10, yt=[0, 2, 4, 6, 8], xname='x', yname='A'), kurven=[kurve('x*(8-2*x)', 3, von=0, bis=4, ein=1.0)],
                 strecken=[lot([2, 0], [2, 8], 2, ein='@Mitte')],
                 punkte=[pt(0, 0, 5, ein=1.0), pt(4, 0, 5, ein=1.0), pt(2, 8, 3, '(2 | 8)', [2.3, 8.6], ein='@Mitte')])),
         sz('Frage 3',
            'Nullstellen null und sechs, der Scheitel liegt in der Mitte bei drei. Der Wert dort: drei mal drei gibt neun. '
            'Der höchste Punkt ist drei, neun.',
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (6 - \fb{x})', 300, 54, ein=0.05, gegeben=True),
            f(r'\fc{A}(\fb{3}) = 3 \cdot 3 = \fc{9}', 430, 52, ein='@Wert'),
            graf(fen(-2.5, 9.5, -1.5, 10.5, xname='x', yname='A'), kurven=[kurve('x*(6-x)', 3, von=0, bis=6, ein=1.0)],
                 strecken=[lot([3, 0], [3, 9], 2, ein='@Mitte')],
                 punkte=[pt(3, 9, 3, '(3 | 9)', [3.4, 9.5], ein='@höchste')])),
         sz('Frage 4',
            'Der grösste Wert der Tabelle steht bei vier. Das Maximum der Kurve kann aber knapp davor oder knapp danach liegen. '
            'Sicher ist nur: Es liegt zwischen den Nachbarn drei und fünf.',
            f(TAB3([['x', '2', '3', '4', '5'], ['V(x)', '832', '1008', '1056', '1000']]), 320, 48, ein=0.05, gegeben=True),
            n('sicher: zwischen @\\fb{3}@ und @\\fb{5}@|dann Step verkleinern', 480, 'orange', ein='@Sicher'),
            graf(fen(-1, 11, -150, 1250, xt=[0, 2, 4, 6, 8, 10], yt=[0, 500, 1000], xname='x', yname='V'),
                 kurven=[kurve('x*(20-2*x)*(30-2*x)', 3, von=0, bis=10, ein=1.0)],
                 figuren=[balken([3, 0], [5, 0], 2, ein='@Sicher')],
                 punkte=[pt(3, 1008, 5, ein=1.0), pt(4, 1056, 3, ein=1.0), pt(5, 1000, 5, ein=1.0)])),
         sz('Frage 5',
            'x ist eine Seitenlänge, also positiv. Und die andere Seite, dreissig minus drei x, muss auch positiv sein: '
            'x kleiner als zehn. Die Definitionsmenge ist das offene Intervall von null bis zehn.',
            f(r'\fc{A}(\fb{x}) = \fb{x} \cdot (30 - 3\fb{x})', 300, 54, ein=0.05, gegeben=True),
            f(r'\fb{x} \gt 0 \;\text{ und }\; 30 - 3\fb{x} \gt 0', 420, 48, ein='@andere'),
            f(r'D = \,]0;\, 10[', 540, 56, ein='@Definitionsmenge'),
            graf(W_K5E, kurven=[kurve('x*(30-3*x)', 3, von=0, bis=10, ein=1.0)],
                 figuren=intervall(W_K5E, 0, 10, 2, ein='@Definitionsmenge'))),
         sz('Merke',
            'Zum Mitnehmen: Die Nebenbedingung sagt, was fest ist. Die Zielfunktion hat eine Definitionsmenge aus dem Sachverhalt. '
            'Und eine Tabelle zeigt das Maximum nur zwischen zwei Nachbarn — danach verfeinern.',
            titel('Zum Mitnehmen', 260, 76),
            n('Nebenbedingung: was fest ist|@D@ aus dem Sachverhalt|Tabelle: zwischen den Nachbarn', 400, 'blau', 42, ein='@fest'),
            graf(W_ZIEL, kurven=[kurve('x*(40-2*x)', 3, von=0, bis=20)], punkte=[pt(10, 200, 3, '(10 | 200)', [10.8, 212], ein='@Maximum')])),
     ], [
         wahl('Frage 1', 'Mit 28 m Zaun wird ein Rechteck rundum eingezäunt. Welche Nebenbedingung gilt für die Seiten x und y?',
              ['2x + 2y = 28', 'x + y = 28', 'x · y = 28'], 0,
              {0: 'Ja.',
               1: 'Zähl die Zaunstücke im Bild: Wie oft kommt jede Seite vor?',
               2: 'x · y ist die Fläche. Die 28 m sind aber die Länge des Zauns.'},
              sprich='Mit achtundzwanzig Metern Zaun wird ein Rechteck rundum eingezäunt. Welche Nebenbedingung gilt für die Seiten x und y?',
              rueck_sprich={1: 'Zähl die Zaunstücke im Bild: Wie oft kommt jede Seite vor?',
                            2: 'x mal y ist die Fläche. Die achtundzwanzig Meter sind aber die Länge des Zauns.'}, dreh_um=2),
         wahl('Frage 2', 'A(x) = x · (8 − 2x). Bei welchem x ist A am grössten?',
              ['x = 2', 'x = 4', 'x = 8'], 0,
              {0: 'Ja.',
               1: 'Setz 4 ein: Wie gross ist die Fläche dort?',
               2: 'Setz 8 ein: Was gibt die Klammer?'},
              sprich='A von x gleich x mal Klammer acht minus zwei x. Bei welchem x ist A am grössten?',
              rueck_sprich={1: 'Setz vier ein: Wie gross ist die Fläche dort?',
                            2: 'Setz acht ein: Was gibt die Klammer?'}, dreh_um=0),
         klick('Frage 3', 'Zielfunktion A(x) = x · (6 − x): Tipp den höchsten Punkt ihres Graphen ins Bild.',
               [3, 9], 'Getroffen: (3 | 9).',
               [{'bei': [6, 0], 'text': 'Das ist eine Nullstelle: Dort ist A null. Der höchste Punkt liegt zwischen den Nullstellen.',
                 'sprich': 'Das ist eine Nullstelle: Dort ist A null. Der höchste Punkt liegt zwischen den Nullstellen.'},
                {'bei': [3, 0], 'text': 'Die Stelle stimmt. Wie gross ist A dort?',
                 'sprich': 'Die Stelle stimmt. Wie gross ist A dort?'},
                {'bei': [9, 3], 'text': 'Vertauscht: Zuerst die Stelle x, dann der Wert A.',
                 'sprich': 'Vertauscht: Zuerst die Stelle x, dann der Wert A.'}],
               'Nicht ganz. Such die Nullstellen — der Scheitel liegt in der Mitte dazwischen.',
               sprich='Die Zielfunktion heisst A von x gleich x mal Klammer sechs minus x. Tipp den höchsten Punkt ihres Graphen ins Bild.',
               falsch_sprich='Nicht ganz. Such die Nullstellen. Der Scheitel liegt in der Mitte dazwischen.'),
         wahl('Frage 4', 'Die Tabelle zeigt das Volumen V einer Schachtel. Wo liegt das grösste Volumen sicher?',
              ['zwischen 3 und 5', 'bei x = 4', 'zwischen 4 und 5'], 0,
              {0: 'Ja.',
               1: 'Die Tabelle kennt nur ganze x. Könnte V bei 3.9 oder 4.1 noch grösser sein?',
               2: 'Könnte das Maximum nicht auch knapp vor 4 liegen?'},
              rueck_sprich={1: 'Die Tabelle kennt nur ganze x. Könnte V bei drei Komma neun oder vier Komma eins noch grösser sein?',
                            2: 'Könnte das Maximum nicht auch knapp vor vier liegen?'}, dreh_um=1),
         wahl('Frage 5', 'In A(x) = x · (30 − 3x) sind x und 30 − 3x Seitenlängen. Welche x sind sinnvoll?',
              ['0 < x < 10', '0 < x < 30', 'alle reellen x'], 0,
              {0: 'Ja.',
               1: 'Setz x = 20 ein: Wie lang wäre die andere Seite?',
               2: 'x ist eine Seitenlänge. Kann sie negativ sein?'},
              sprich='In A von x gleich x mal Klammer dreissig minus drei x sind x und dreissig minus drei x Seitenlängen. Welche x sind sinnvoll?',
              rueck_sprich={1: 'Setz x gleich zwanzig ein: Wie lang wäre die andere Seite?',
                            2: 'x ist eine Seitenlänge. Kann sie negativ sein?'}, dreh_um=2),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (interpoliert):')
    for u in UNAUFGELOEST:
        print('  ', u)
# Wo steht die richtige Antwort? Über alle Wahlfragen soll keine Position überwiegen (HOWTO §15).
alle = [p for l in RICHTIG.values() for p in l]
print('richtige Antwort an Position 1/2/3:', [alle.count(i) for i in range(3)], RICHTIG)

