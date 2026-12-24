"""Erzeugt die acht Drehbücher des Leitprogramms Struktur-Blick auf Terme (SP 1.1, 24.12.2026).

  python3 scripts/lp/terme-strukturen/clips.py

Clips `s1-1-lp-*`, Reihe «Struktur-Blick», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Gerüst (Anker, sz, wahl, clip, Bildhelfer) aus scripts/lp/algebraische-terme/clips.py übernommen. Aufbau: Rechnung
links (x 150), die Regel rechts neben der Zeile (x 700), ein Bild rechts (x 1010, y 175, 760 × 760). Die Bilder sind
Flächenmodelle aus `figuren` (`"achsen": false`, `"raster": false`) im Fenster 10 × 10, in x und y gleich geteilt.
Bewegt wird mit `bewegung`: Längen wachsen und schrumpfen, Teile wandern, ein Streifen dreht sich (`drehung`, `um`).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = der Term, linke Seite, erster Baustein (a, 2x)      \\fa{…}
  2 orange = die Regel, rechte Seite, zweiter Baustein (b, 3y)   \\fb{…}
  3 grün   = Ergebnis; im Flächenbild die gemischten Rechtecke  \\fc{…}
  4 rot    = Fehler, das Fehlende                               \\fd{…}
  5 Tinte  = neutral (Beschriftung, Bezugslinien)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — Formeln und Notizen links
erscheinen ab 1.0 s (nach der Antwort, das besorgt `sz()`), Lösungsteile im Bild tragen ein eigenes `ein` ≥ 1.0.
Alle Rechnungen stehen auch in pruefe_terme.py und sind dort mit python3 nachgerechnet.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's1-1-lp-'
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


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in json.load(open(alt))['szenen']}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Algebra · Grundlagen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '1 · Arithmetik und Algebra',
         'lektion': ['s1-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Struktur-Blick', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms terme-strukturen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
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


def quad4(ox, oy, a, b, texte, ein=None, zeiten=None, werte=None, b_aus=None):
    """Quadrat mit der Seite a + b aus vier Teilen: a² unten links (blau), b² oben rechts (orange), zwei Rechtecke a·b
    (Farbe 3; als «fehlend» mit eigener Einblendzeit). texte = [unten a, unten b, links a, links b, a², ab (rechts unten),
    ab (links oben), b²]; ein = Einblendzeit der beiden Rechtecke samt Text (None: von Anfang an).
    zeiten/werte: Bewegung, werte = Liste von (a, b)."""
    def lage(a, b):
        return dict(A=pk(ox, oy, ox + a, oy + a), R1=pk(ox + a, oy, ox + a + b, oy + a), R2=pk(ox, oy + a, ox + a, oy + a + b),
                    B=pk(ox + a, oy + a, ox + a + b, oy + a + b),
                    t=[[ox + a / 2, oy - 0.62], [ox + a + b / 2, oy - 0.62], [ox - 0.55, oy + a / 2 - 0.13], [ox - 0.55, oy + a + b / 2 - 0.13],
                       [ox + a / 2, oy + a / 2 - 0.13], [ox + a + b / 2, oy + a / 2 - 0.13], [ox + a / 2, oy + a + b / 2 - 0.13],
                       [ox + a + b / 2, oy + a + b / 2 - 0.13]])
    L0 = lage(a, b)

    def bw(feld, wahl):
        if not zeiten:
            return {}
        return dict(bewegung=weg(zeiten, werte, lambda v: {feld: wahl(lage(*v))}))
    e = {'ein': ein} if ein is not None else {}
    fig = [dict(art='vieleck', punkte=L0['A'], farbe=1, fuellung=0.22, **bw('punkte', lambda L: L['A'])),
           dict(art='vieleck', punkte=L0['R1'], farbe=3, fuellung=0.22, **e, **bw('punkte', lambda L: L['R1'])),
           dict(art='vieleck', punkte=L0['R2'], farbe=3, fuellung=0.22, **e, **bw('punkte', lambda L: L['R2'])),
           dict(art='vieleck', punkte=L0['B'], farbe=2, fuellung=0.22, **bw('punkte', lambda L: L['B']))]
    farben = [1, 2, 1, 2, 1, 3, 3, 2]
    for k, t in enumerate(texte):
        if t is None:
            continue
        kw = bw('bei', lambda L, k=k: [r3(L['t'][k][0]), r3(L['t'][k][1])])
        if k in (5, 6) and ein is not None:
            kw['ein'] = ein
        if b_aus is not None and k in (1, 3, 5, 6, 7):
            kw['aus'] = b_aus      # Beschriftungen der Teile mit b verschwinden, wenn b auf null schrumpft
        fig.append(TX(L0['t'][k][0], L0['t'][k][1], t, farben[k], 34, **kw))
    return fig


def umbau(ox, oy, A, B, t_dreh, t_schieb, rueck=False):
    """Quadrat A mit Lücke B oben rechts ↔ Rechteck (A + B) mal (A − B). Der Streifen (A − B) mal B oben links dreht
    sich um die Ecke (A − B | A − B) um 90° im Uhrzeigersinn und rückt dann um (B | −(A − B)) an die rechte Seite.
    rueck=True: umgekehrt (Rechteck → Quadrat mit Lücke). t_dreh, t_schieb = (Beginn, Ende)."""
    c = [ox + A - B, oy + A - B]
    oben = pk(ox, oy + A - B, ox + A - B, oy + A)
    verschoben = [[r3(p[0] + B), r3(p[1] - (A - B))] for p in oben]
    c2 = [r3(c[0] + B), r3(c[1] - (A - B))]
    unten = RE(ox, oy, ox + A, oy + A - B, 1, 0.22)
    if not rueck:
        streifen = dict(art='vieleck', punkte=oben, farbe=2, fuellung=0.25, drehung=0, um=c,
                        bewegung=[[t_dreh[0], {}], [t_dreh[1], {'drehung': -90}], [t_schieb[0], {}],
                                  [t_schieb[1], {'punkte': verschoben, 'um': c2}]])
    else:
        streifen = dict(art='vieleck', punkte=verschoben, farbe=2, fuellung=0.25, drehung=-90, um=c2,
                        bewegung=[[t_schieb[0], {}], [t_schieb[1], {'punkte': oben, 'um': c}], [t_dreh[0], {}],
                                  [t_dreh[1], {'drehung': 0}]])
    return [unten, streifen]


FOLGE = {'verteilen': 1, 'kontrolle-verteilen': 2, 'bausteine': 3, 'kontrolle-bausteine': 4, 'rechenvorteil': 5,
         'kontrolle-rechenvorteil': 6, 'fahrplan': 7, 'kontrolle-fahrplan': 8}

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiele der Themenseite: (a + b)² gegen a² + b² («Einstieg»), √(9 + 16) («Struktur-Regeln»).
CLIP = 'verteilen'
U1 = 1.2      # Länge einer Einheit im Bild «(2 · 3)²»
gitter = [ST((1.4 + k * 2 * U1, 1.4), (1.4 + k * 2 * U1, 1.4 + 6 * U1), 2, 3, ein='@Zerlege+0.6') for k in (1, 2)] + \
         [ST((1.4, 1.4 + k * 2 * U1), (1.4 + 6 * U1, 1.4 + k * 2 * U1), 2, 3, ein='@Zerlege+0.6') for k in (1, 2)]
U2 = 1.3
clip('verteilen', 'Die Struktur entscheidet: Was verteilt sich?',
     'Quadrat und Wurzel verteilen sich über ein Produkt, aber nicht über eine Summe: gezeigt an (2 · 3)² und (2 + 3)², '
     'an √(9 · 16) und √(9 + 16). Ein Gegenbeispiel widerlegt eine Regel, ein Treffer mit null beweist keine.',
     ['Termstruktur', 'Produkt', 'Summe', 'Gegenbeispiel', 'Wurzel', 'binomische Formel'], [
         sz('Produkt im Quadrat',
            'Zwei mal drei, das Ganze im Quadrat: ein Quadrat mit der Seite sechs. Zerlege jede Seite in drei Stücke der Länge zwei. '
            'Im grossen Quadrat liegen jetzt drei mal drei kleine Quadrate, jedes mit der Fläche zwei Quadrat. '
            'Das Quadrat verteilt sich also auf beide Faktoren. Allgemein: a mal b, im Quadrat, heisst a mal b mal a mal b. '
            'Faktoren darf man umordnen: a Quadrat mal b Quadrat.',
            f(r'(\fa{2} \cdot \fb{3})^2 = 6^2 = 36', 250, 54, ein='@Ganze'),
            f(r'= \fb{3^2} \cdot \fa{2^2} = 9 \cdot 4', 345, 54, ein='@kleine'),
            f(r'(a \cdot b)^2 = a \cdot b \cdot a \cdot b', 520, 54, ein='@Allgemein'),
            f(r'= \fc{a^2 \cdot b^2}', 615, 54, ein='@umordnen+0.8'),
            bild(RE(1.4, 1.4, 1.4 + 6 * U1, 1.4 + 6 * U1, 5, 0.06),
                 RE(1.4, 1.4, 1.4 + 2 * U1, 1.4 + 2 * U1, 1, 0.3, ein='@jedes'),
                 *gitter,
                 TX(1.4 + 3 * U1, 0.75, '6 = 3 · 2', 5, 36),
                 TX(1.4 + U1, 1.4 + U1 - 0.13, '2²', 1, 36, ein='@jedes'),
                 TX(1.4 + 3 * U1, 1.4 + 6 * U1 + 0.3, '3 · 3 = 9 kleine Quadrate', 2, 34, ein='@kleine'),
                 ein='@Quadrat#2-0.3')),
         sz('Summe im Quadrat',
            'Jetzt steht in der Klammer eine Summe: zwei plus drei, das Ganze im Quadrat. Die Seite ist fünf, die Fläche fünfundzwanzig. '
            'Zwei Quadrat plus drei Quadrat sind nur vier plus neun, also dreizehn. Es fehlen die beiden Rechtecke, zusammen zwölf. '
            'Über eine Summe verteilt sich das Quadrat nicht.',
            f(r'(\fa{2} + \fb{3})^2 = 5^2 = 25', 250, 54, ein='@Seite'),
            f(r'\fa{2^2} + \fb{3^2} = 4 + 9 = 13', 345, 54, ein='@nur-0.6'),
            n('es fehlen @2 \\cdot 6 = 12@', 470, 'rot', 46, ein='@fehlen'),
            n('Summe in der Klammer:|Das Quadrat verteilt sich nicht.', 600, 'rot', 46, ein='@Über'),
            bild(RE(1.9, 1.9, 1.9 + 5 * U2, 1.9 + 5 * U2, 5, 0.06),      # Umriss 5 × 5 von Anfang an (Prüfung M8)
                 *quad4(1.9, 1.9, 2 * U2, 3 * U2, ['2', '3', '2', '3', '2² = 4', '6', '6', '3² = 9'], ein='@fehlen'),
                 ein='@Ganze')),
         sz('Wurzel',
            'Mit der Wurzel ist es genauso. Wurzel aus neun mal sechzehn ist Wurzel aus hundertvierundvierzig, also zwölf, '
            'und das ist drei mal vier. Über das Produkt verteilt sich die Wurzel. Wurzel aus neun plus sechzehn ist aber '
            'Wurzel aus fünfundzwanzig, also fünf, und nicht drei plus vier. Das Dreieck zeigt es: Der Weg über die Seiten drei und vier '
            'ist länger als die schräge Seite fünf.',
            f(r'\sqrt{9 \cdot 16} = \sqrt{144} = 12', 250, 54, ein='@Wurzel#2'),
            f(r'= \sqrt{9} \cdot \sqrt{16} = 3 \cdot 4 \ \fc{\checkmark}', 345, 54, ein='@mal#2-0.4'),
            f(r'\sqrt{9 + 16} = \sqrt{25} = 5', 520, 54, ein='@aber-1.6'),
            f(r'\fd{\neq\ \sqrt{9} + \sqrt{16} = 7}', 615, 54, ein='@nicht'),
            bild(dict(art='vieleck', punkte=[[2.0, 2.2], [8.0, 2.2], [8.0, 6.7]], farbe=5, fuellung=0.06),
                 ST((2.0, 2.2), (8.0, 2.2), 2, 6), ST((8.0, 2.2), (8.0, 6.7), 1, 6), ST((2.0, 2.2), (8.0, 6.7), 3, 6),
                 TX(5.0, 1.55, '√16 = 4', 2, 36), TX(8.25, 4.3, '√9 = 3', 1, 36, anker='start'), TX(4.4, 5.0, '√25 = 5', 3, 36),
                 ST((2.0, 8.6), (2.0, 8.6), 2, 10, ein='@Weg', bewegung=[['@Weg', {}], ['@Weg+0.8', {'bis': [5.2, 8.6]}]]),
                 ST((5.2, 8.6), (5.2, 8.6), 1, 10, ein='@Weg+0.8', bewegung=[['@Weg+0.8', {}], ['@Weg+1.4', {'bis': [7.6, 8.6]}]]),
                 ST((2.0, 7.8), (2.0, 7.8), 3, 10, ein='@schräge', bewegung=[['@schräge', {}], ['@schräge+0.8', {'bis': [6.0, 7.8]}]]),
                 TX(7.85, 8.47, '3 + 4 = 7', 5, 32, anker='start', ein='@Weg+1.4'), TX(6.25, 7.67, '5', 3, 32, anker='start', ein='@schräge+0.8'),
                 ein='@Dreieck-0.4')),
         sz('Gegenbeispiel und Treffer',
            'Eine falsche Regel widerlegst du mit einem einzigen Gegenbeispiel. Behauptung: a plus b, im Quadrat, gleich a Quadrat plus b Quadrat. '
            'Mit a gleich zwei und b gleich drei steht links fünfundzwanzig, rechts dreizehn. Widerlegt. '
            'Vorsicht mit der Null: Schrumpft b auf null, verschwinden die Rechtecke, und beide Seiten sind gleich. '
            'Ein solcher Treffer beweist nichts. Eine Regel muss für alle Zahlen gelten.',
            f(r'(a + b)^2 \overset{?}{=} a^2 + b^2', 250, 54, ein='@Behauptung'),
            n('@a = 2,\\ b = 3@:  links @25@, rechts @13@', 360, 'rot', 44, ein='@Mit#2'),
            n('ein Gegenbeispiel: widerlegt', 440, 'rot', 44, ein='@Widerlegt'),
            n('@b = 0@:  links @a^2@, rechts @a^2@', 570, 'blau', 44, ein='@verschwinden'),
            n('ein Treffer beweist nichts', 650, 'blau', 44, ein='@solcher'),
            bild(*quad4(1.9, 1.9, 2 * U2, 3 * U2, ['a', 'b', None, None, 'a²', 'ab', 'ab', 'b²'],
                        zeiten=['@Schrumpft', '@Schrumpft+2.2'], werte=[(2 * U2, 0.0)], b_aus='@Schrumpft+1.6'),
                 ein='@Behauptung')),
         MERKE('Zum Mitnehmen: Bestimme zuerst die Struktur. Über Produkte und Quotienten verteilen sich Potenz und Wurzel. '
               'Über Summen und Differenzen nicht. Ein Gegenbeispiel widerlegt eine Regel, ein Treffer beweist keine.',
               'Struktur zuerst: Was steht in der Klammer, unter der Wurzel?|Produkt oder Quotient innen: verteilt sich|'
               '@(a \\cdot b)^2 = a^2 \\cdot b^2@,   @\\sqrt{a \\cdot b} = \\sqrt{a} \\cdot \\sqrt{b}@  @(a, b \\geq 0)@|'
               'Summe oder Differenz innen: verteilt sich nicht|ein Gegenbeispiel widerlegt, ein Treffer beweist nichts', 40),
         jetzt_du('Löse sechs Aufgaben|am Regel-Prüfstand unter dem Clip.', 'Jetzt du: Prüfe die Regeln am Regel-Prüfstand unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-verteilen'
W3 = 1.3      # Länge von x im Bild «(5x)²»
clip('kontrolle-verteilen', 'Kontrollfragen: Was verteilt sich?',
     'Vier Fragen: die Potenz eines Produkts, die Wurzel aus einer Summe, welche Regel für alle Zahlen gilt und was ein Treffer mit null zeigt.',
     ['Termstruktur', 'Gegenbeispiel', 'Wurzel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Klammer enthält ein Produkt: fünf mal x. Das Quadrat gilt für jeden Faktor: fünf Quadrat mal x Quadrat, also fünfundzwanzig x Quadrat. '
            'Im Bild sind es fünf mal fünf Quadrate mit der Seite x.',
            f(r'(5x)^2', 270, 56, ein=1.0),
            f(r'= 5^2 \cdot x^2', 370, 56, ein='@jeden'),
            f(r'= \fc{25x^2}', 470, 56, ein='@also'),
            bild(RE(1.6, 1.6, 1.6 + 5 * W3, 1.6 + 5 * W3, 5, 0.06),
                 TX(1.6 + 2.5 * W3, 0.95, '5x', 5, 38),
                 *[ST((1.6 + k * W3, 1.6), (1.6 + k * W3, 1.6 + 5 * W3), 1, 3, ein='@Bild') for k in (1, 2, 3, 4)],
                 *[ST((1.6, 1.6 + k * W3), (1.6 + 5 * W3, 1.6 + k * W3), 1, 3, ein='@Bild') for k in (1, 2, 3, 4)],
                 RE(1.6, 1.6, 1.6 + W3, 1.6 + W3, 1, 0.3, ein='@Bild'),
                 TX(1.6 + W3 / 2, 1.6 + W3 / 2 - 0.13, 'x²', 1, 32, ein='@Bild'), ein=0.05)),
         sz('Frage 2',
            'Unter der Wurzel steht eine Summe. Rechne sie zuerst aus: sechsunddreissig plus vierundsechzig ist hundert. '
            'Die Wurzel aus hundert ist zehn. Sechs plus acht wäre vierzehn, und das ist falsch.',
            f(r'\sqrt{36 + 64}', 270, 56, ein=1.0),
            f(r'= \sqrt{100} = \fc{10}', 370, 56, ein='@hundert'),
            f(r'\fd{\neq\ \sqrt{36} + \sqrt{64} = 14}', 500, 56, ein='@wäre')),
         sz('Frage 3',
            'Über ein Produkt verteilt sich die Wurzel. Die beiden anderen Regeln scheitern an einem Beispiel: '
            'Mit a gleich neun und b gleich sechzehn gibt die Wurzelregel fünf gleich sieben. '
            'Mit a gleich eins und b gleich zwei gibt die Quadratregel neun gleich fünf.',
            f(r'\sqrt{a \cdot b} = \sqrt{a} \cdot \sqrt{b} \ \fc{\checkmark}', 260, 54, ein=1.0),
            n('@\\sqrt{9 + 16} = 5@,  aber  @\\sqrt{9} + \\sqrt{16} = 7@', 400, 'rot', 44, ein='@Wurzelregel-1.5'),
            n('@(1 + 2)^2 = 9@,  aber  @1^2 + 2^2 = 5@', 500, 'rot', 44, ein='@Quadratregel-1.5')),
         sz('Frage 4',
            'Links steht fünf Quadrat, rechts null plus fünf Quadrat. Beide Seiten sind fünfundzwanzig. '
            'Aber mit a gleich eins steht links sechsunddreissig und rechts sechsundzwanzig. Ein Treffer beweist keine Regel.',
            f(r'(0 + 5)^2 = 25 \qquad 0^2 + 5^2 = 25', 270, 52, ein=1.0),
            f(r'\fd{(1 + 5)^2 = 36 \qquad 1^2 + 5^2 = 26}', 400, 52, ein='@Aber'),
            n('Ein Treffer beweist keine Regel.', 530, 'blau', 46, ein='@Treffer')),
     ], [
         wahl('Frage 1', 'Wie heisst (5x)² ohne Klammer?', ['25x²', '5x²', '10x²'], 0,
              {0: 'Ja.', 1: 'Die Klammer enthält das Produkt 5 · x. Für welche Faktoren gilt das Quadrat?',
               2: 'Quadrieren heisst mit sich selbst multiplizieren, nicht verdoppeln.'},
              sprich='Wie heisst, Klammer, fünf x, im Quadrat, ohne Klammer?',
              rueck_sprich={1: 'Die Klammer enthält das Produkt fünf mal x. Für welche Faktoren gilt das Quadrat?',
                            2: 'Quadrieren heisst mit sich selbst multiplizieren, nicht verdoppeln.'}),
         wahl('Frage 2', 'Wie viel ist √(36 + 64)?', ['10', '14', '48'], 0,
              {0: 'Ja.', 1: 'Das wäre √36 + √64. Unter der Wurzel steht aber eine Summe: zuerst addieren.',
               2: 'Das wäre 6 · 8. Unter der Wurzel steht aber kein Produkt.'},
              sprich='Wie viel ist die Wurzel aus sechsunddreissig plus vierundsechzig?',
              rueck_sprich={1: 'Das wäre Wurzel aus sechsunddreissig plus Wurzel aus vierundsechzig. Unter der Wurzel steht aber eine Summe: zuerst addieren.',
                            2: 'Das wäre sechs mal acht. Unter der Wurzel steht aber kein Produkt.'}),
         wahl('Frage 3', 'Welche Regel gilt für alle a, b > 0?',
              ['√(a · b) = √a · √b', '√(a + b) = √a + √b', '(a + b)² = a² + b²'], 0,
              {0: 'Ja.', 1: 'Prüfe mit a = 9, b = 16: links 5, rechts 7.',
               2: 'Prüfe mit a = 1, b = 2: links 9, rechts 5.'},
              sprich='Welche Regel gilt für alle positiven Zahlen a und b?',
              rueck_sprich={1: 'Prüfe mit a gleich neun und b gleich sechzehn: Links steht fünf, rechts sieben.',
                            2: 'Prüfe mit a gleich eins und b gleich zwei: Links steht neun, rechts fünf.'}),
         wahl('Frage 4', 'Mit a = 0 und b = 5 stimmt (a + b)² = a² + b². Was zeigt das?',
              ['Nichts.', 'Sie gilt immer.', 'Sie gilt für b = 5.'], 0,
              {0: 'Ja.', 1: 'Prüfe ein zweites Paar: a = 1 und b = 5.',
               2: 'Prüfe a = 1 und b = 5: links 36, rechts 26.'},
              sprich='Mit a gleich null und b gleich fünf stimmt die Gleichung: a plus b, im Quadrat, gleich a Quadrat plus b Quadrat. Was zeigt das?',
              rueck_sprich={1: 'Prüfe ein zweites Paar, zum Beispiel a gleich eins und b gleich fünf.',
                            2: 'Prüfe a gleich eins und b gleich fünf: Links steht sechsunddreissig, rechts sechsundzwanzig.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Beispiel der Themenseite: 9a² − 12ab + 4b² = (3a − 2b)² (Aufgabe A2) — hier bewusst andere Terme.
CLIP = 'bausteine'
ZB = ['@länger', '@länger+1.2', '@länger+1.6', '@länger+2.8']      # die Rückbewegung endet vor dem Szenenende (Prüfung N3)
OX3, OY3, A3, B3 = 2.6, 2.4, 5.1, 1.7      # Bild «9a² − 4b²»: 3a und 2b in Fenstereinheiten
clip('bausteine', 'Bausteine sehen: Binome mit zwei Variablen',
     'In den binomischen Formeln dürfen a und b beliebige Bausteine sein: 2x und 3y im Flächenbild von (2x + 3y)², '
     'rückwärts in drei Schritten, 9a² − 4b² als umgebautes Rechteck und eine Klammer als Baustein.',
     ['binomische Formel', 'Baustein', 'Mittelglied', 'faktorisieren', 'Differenz zweier Quadrate'], [
         sz('Bausteine statt Buchstaben',
            'Die binomischen Formeln kennst du mit a und b. Für a und b darf aber jeder Baustein stehen. '
            'Hier ist ein Quadrat mit der Seite zwei x plus drei y. Es besteht aus vier Teilen: unten links zwei x im Quadrat, '
            'also vier x Quadrat. Dazu zwei Rechtecke, jedes zwei x mal drei y. Und oben rechts drei y im Quadrat, also neun y Quadrat. '
            'Wird x länger, wachsen die Teile mit. Das Muster bleibt.',
            f(r'(a + b)^2 = a^2 + 2ab + b^2', 240, 50, ein='@kennst'),
            f(r'(\fa{2x} + \fb{3y})^2', 370, 54, ein='@Hier'),
            f(r'= \fa{(2x)^2} + \fc{2 \cdot 2x \cdot 3y} + \fb{(3y)^2}', 465, 46, ein='@Teilen'),
            f(r'= \fa{4x^2} + \fc{12xy} + \fb{9y^2}', 560, 54, ein='@oben'),
            bild(*quad4(1.7, 1.7, 2.8, 3.3, ['2x', '3y', '2x', '3y', '4x²', '6xy', '6xy', '9y²'],
                        zeiten=ZB, werte=[(3.6, 3.3), (2.8, 3.3)]), ein='@Hier')),
         sz('Rückwärts',
            'Rückwärts gehst du in drei Schritten vor. Erstens: die Bausteine suchen. Die Wurzel von vier x Quadrat ist zwei x, '
            'die Wurzel von neun y Quadrat ist drei y. Zweitens: das Mittelglied prüfen. Zwei mal zwei x mal drei y gibt zwölf x y. Das passt. '
            'Drittens: die Formel wählen. Stünde in der Mitte nur sechs x y, wäre der Term kein Quadrat.',
            f(r'4x^2 + 12xy + 9y^2', 240, 54, ein='@gehst'),
            n('1  Bausteine:  @\\fa{2x}@  und  @\\fb{3y}@', 350, 'blau', 44, ein='@Erstens'),
            n('2  Mittelglied:  @2 \\cdot 2x \\cdot 3y = 12xy@  ✓', 430, 'blau', 44, ein='@Zweitens'),
            n('3  Formel:  @\\fc{(2x + 3y)^2}@', 510, 'blau', 44, ein='@Drittens'),
            n('@4x^2 + 6xy + 9y^2@:  kein Quadrat', 640, 'rot', 44, ein='@Stünde'),
            bild(*quad4(1.7, 1.7, 2.8, 3.3, ['2x', '3y', '2x', '3y', '4x²', '6xy', '6xy', '9y²']), ein=0.3)),
         sz('Differenz zweier Quadrate',
            'Zwei Quadrate mit einem Minus dazwischen: neun a Quadrat minus vier b Quadrat. Die Bausteine sind drei a und zwei b. '
            'Im Bild fehlt dem grossen Quadrat oben rechts ein kleines. Der obere Streifen dreht sich und legt sich rechts an. '
            'Es entsteht ein Rechteck: drei a plus zwei b lang, drei a minus zwei b hoch.',
            f(r'9a^2 - 4b^2', 250, 54, ein='@Minus'),
            f(r'= \fa{(3a)}^2 - \fb{(2b)}^2', 345, 54, ein='@Bausteine'),
            f(r'= \fc{(3a + 2b)(3a - 2b)}', 480, 54, ein='@Rechteck'),
            bild(*umbau(OX3, OY3, A3, B3, ('@dreht', '@dreht+1.2'), ('@dreht+1.3', '@dreht+2.5')),
                 dict(art='vieleck', punkte=pk(OX3 + A3 - B3, OY3 + A3 - B3, OX3 + A3, OY3 + A3), farbe=4, fuellung=0.0, gestrichelt=True, aus='@dreht'),
                 TX(OX3 + A3 / 2, OY3 - 0.65, '3a', 1, 36, aus='@dreht+1.3'), TX(OX3 + A3 - B3 / 2, OY3 + A3 + 0.3, '2b', 2, 36, aus='@dreht'),
                 TX(OX3 - 0.3, OY3 + A3 / 2 - 0.13, '3a', 1, 36, anker='end', aus='@dreht'),
                 TX(OX3 + (A3 + B3) / 2, OY3 - 0.65, '3a + 2b', 3, 36, ein='@dreht+2.6'),
                 TX(OX3 - 0.3, OY3 + (A3 - B3) / 2 - 0.13, '3a − 2b', 3, 36, anker='end', ein='@dreht+2.6'),
                 ein='@Bild-0.3')),
         sz('Klammer als Baustein',
            'Ein Baustein kann auch eine Klammer sein. x plus eins, im Quadrat, minus neun: Lies die Klammer als u. '
            'Dann steht da u Quadrat minus drei Quadrat. Das gibt u plus drei, mal u minus drei. '
            'Setz die Klammer wieder ein und fass zusammen: x plus vier, mal x minus zwei.',
            f(r'\fa{(x + 1)}^2 - 9', 240, 54, ein='@plus'),
            op('@u = x + 1@', 240, '@Lies'),
            f(r'= \fa{u}^2 - \fb{3}^2', 335, 54, ein='@Dann'),
            f(r'= (\fa{u} + \fb{3})(\fa{u} - \fb{3})', 430, 54, ein='@gibt'),
            f(r'= (\fa{x + 1} + \fb{3})(\fa{x + 1} - \fb{3})', 525, 54, ein='@Setz'),
            f(r'= \fc{(x + 4)(x - 2)}', 620, 54, ein='@zusammen')),
         MERKE('Zum Mitnehmen: Such die Bausteine, das sind die Wurzeln der Quadratglieder. Prüfe das Mittelglied: Es muss das doppelte Produkt sein. '
               'Zwei Quadrate mit einem Minus dazwischen sind Summe mal Differenz der Bausteine. Auch eine Klammer kann ein Baustein sein.',
               'Bausteine: Wurzeln der Quadratglieder|Mittelglied: doppeltes Produkt der Bausteine|@u^2 - v^2 = (u + v)(u - v)@|auch eine Klammer kann ein Baustein sein'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-bausteine'
clip('kontrolle-bausteine', 'Kontrollfragen: Bausteine sehen',
     'Vier Fragen: ein Quadrat mit zwei Variablen erkennen, die Bausteine einer Differenz zweier Quadrate, das Mittelglied prüfen und eine Klammer als Baustein.',
     ['binomische Formel', 'Baustein', 'Mittelglied', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Bausteine sind x und fünf y. Das doppelte Produkt ist zwei mal x mal fünf y, also zehn x y. '
            'Das Mittelglied passt: x plus fünf y, im Quadrat.',
            f(r'x^2 + 10xy + 25y^2', 270, 56, ein=1.0),
            n('Bausteine  @\\fa{x}@  und  @\\fb{5y}@;   @2 \\cdot x \\cdot 5y = 10xy@  ✓', 380, 'blau', 44, ein='@Bausteine'),
            f(r'= \fc{(x + 5y)^2}', 480, 56, ein='@passt')),
         sz('Frage 2',
            'Die Bausteine sind die Wurzeln der beiden Glieder: sieben a und zwei b. '
            'Der Term ist sieben a plus zwei b, mal sieben a minus zwei b.',
            f(r'49a^2 - 4b^2', 270, 56, ein=1.0),
            f(r'= \fa{(7a)}^2 - \fb{(2b)}^2', 370, 56, ein='@Wurzeln'),
            f(r'= \fc{(7a + 2b)(7a - 2b)}', 470, 56, ein='@Term')),
         sz('Frage 3',
            'Die Bausteine sind drei x und zwei y. Ihr doppeltes Produkt ist zwölf x y. '
            'Nur der Term mit zwölf x y ist das Quadrat einer Summe: drei x plus zwei y, im Quadrat.',
            n('Bausteine  @\\fa{3x}@  und  @\\fb{2y}@', 270, 'blau', 46, ein=1.0),
            n('doppeltes Produkt:  @2 \\cdot 3x \\cdot 2y = 12xy@', 360, 'blau', 46, ein='@doppeltes'),
            f(r'9x^2 + 12xy + 4y^2 = \fc{(3x + 2y)^2}', 480, 54, ein='@Nur')),
         sz('Frage 4',
            'Lies die Klammer als einen Baustein u. Dann steht da u Quadrat minus vier Quadrat. '
            'Das gibt u plus vier, mal u minus vier. Mit u gleich x plus drei: x plus sieben, mal x minus eins.',
            f(r'\fa{(x + 3)}^2 - 16', 260, 56, ein=1.0),
            f(r'= \fa{u}^2 - \fb{4}^2 = (\fa{u} + \fb{4})(\fa{u} - \fb{4})', 360, 52, ein='@Dann'),
            f(r'= (x + 3 + 4)(x + 3 - 4)', 460, 52, ein='@Mit'),
            f(r'= \fc{(x + 7)(x - 1)}', 560, 56, ein='@Mit+2.6')),
     ], [
         wahl('Frage 1', 'x² + 10xy + 25y²: Welches Produkt ist das?', ['(x + 5y)²', '(x + 25y)²', '(x + 5y)(x − 5y)'], 0,
              {0: 'Ja.', 1: 'Der Baustein ist die Wurzel von 25y², nicht 25y selbst.',
               2: 'Das gäbe x² − 25y²: ohne Mittelglied und mit einem Minus.'},
              sprich='x Quadrat plus zehn x y plus fünfundzwanzig y Quadrat: Welches Produkt ist das?',
              rueck_sprich={1: 'Der Baustein ist die Wurzel von fünfundzwanzig y Quadrat, nicht fünfundzwanzig y selbst.',
                            2: 'Das gäbe x Quadrat minus fünfundzwanzig y Quadrat: ohne Mittelglied und mit einem Minus.'}),
         wahl('Frage 2', 'Welches sind die Bausteine von 49a² − 4b²?', ['7a und 2b', '49a und 4b', '7a und 4b'], 0,
              {0: 'Ja.', 1: 'Die Bausteine sind die Wurzeln der Glieder: Ihr Quadrat muss 49a² und 4b² geben.',
               2: 'Quadriere 4b: Das gibt 16b², nicht 4b².'},
              sprich='Welches sind die Bausteine von neunundvierzig a Quadrat minus vier b Quadrat?',
              rueck_sprich={1: 'Die Bausteine sind die Wurzeln der Glieder: Ihr Quadrat muss neunundvierzig a Quadrat und vier b Quadrat geben.',
                            2: 'Quadriere vier b: Das gibt sechzehn b Quadrat, nicht vier b Quadrat.'}),
         wahl('Frage 3', 'Welcher Term ist das Quadrat einer Summe?', ['9x² + 12xy + 4y²', '9x² + 6xy + 4y²', '9x² + 13xy + 4y²'], 0,
              {0: 'Ja.', 1: 'Wie oft steht das Produkt 3x · 2y im Quadrat?',
               2: 'Das Mittelglied ist ein Produkt, nicht 9 + 4.'},
              sprich='Welcher Term ist das Quadrat einer Summe?',
              rueck_sprich={1: 'Die Bausteine sind drei x und zwei y. Wie oft steht ihr Produkt im Quadrat?',
                            2: 'Das Mittelglied entsteht aus dem Produkt der Bausteine, nicht aus neun plus vier.'}),
         wahl('Frage 4', '(x + 3)² − 16 als Produkt?', ['(x + 7)(x − 1)', '(x + 19)(x − 13)', '(x − 1)²'], 0,
              {0: 'Ja.', 1: 'Der zweite Baustein ist nicht 16. Welche Zahl gibt im Quadrat 16?',
               2: 'Zwei Quadrate mit einem Minus dazwischen: Das ist (u + v)(u − v), nicht (u − v)².'},
              sprich='Klammer, x plus drei, im Quadrat, minus sechzehn: Wie heisst der Term als Produkt?',
              rueck_sprich={1: 'Der zweite Baustein ist nicht sechzehn. Welche Zahl gibt im Quadrat sechzehn?',
                            2: 'Zwei Quadrate mit einem Minus dazwischen: Das ist u plus v, mal u minus v, nicht u minus v im Quadrat.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Beispiele der Themenseite: 17 · 23 (Beispiel 2), 25 · 16 + 25 · 4 (Mini-Check).
CLIP = 'rechenvorteil'
UR = 0.36     # Länge einer Einheit im Bild «17 · 23»
# Der überstehende Streifen 3 × 17 (rechts am Rechteck 23 × 17) rückt 0.5 nach rechts, schwenkt um seine obere rechte
# Ecke um 90° im Uhrzeigersinn nach oben und rückt dann nach links an seinen Platz. So bleibt er in jeder Lage im
# Fenster [0, 10] (Prüfung 24.12.2026, M7: vorher stand er bis y = 13.84). Nachgerechnet in pruefe_terme.py.
_ox, _oy, _A, _B, _S = 0.9, 1.6, 20 * UR, 3 * UR, 0.5
_Q = [_ox + _A + _B, _oy + _A - _B]                                  # obere rechte Ecke des stehenden Streifens
_H = pk(_Q[0] - (_A - _B), _Q[1], _Q[0], _Q[1] + _B)                 # liegender Streifen, rechte untere Ecke in Q
STREIFEN17 = dict(art='vieleck', punkte=_H, farbe=2, fuellung=0.25, drehung=90, um=[r3(_Q[0]), r3(_Q[1])],
                  bewegung=[['@rückt', {}], ['@rückt+0.8', {'punkte': [[r3(q[0] + _S), q[1]] for q in _H], 'um': [r3(_Q[0] + _S), r3(_Q[1])]}],
                            ['@dreht', {}], ['@dreht+1.4', {'drehung': 0}],
                            ['@dreht+1.5', {}], ['@dreht+2.5', {'punkte': pk(_ox, _oy + _A - _B, _ox + _A - _B, _oy + _A), 'um': [r3(_ox + _A - _B), r3(_oy + _A - _B)]}]])
clip('rechenvorteil', 'Struktur nutzen: geschickt rechnen',
     'Rechnen mit dem Blick für die Struktur: 17 · 23 als 20² − 3² (das Rechteck wird zum Quadrat mit Lücke), 65² − 35² als Summe mal Differenz, '
     'ein gemeinsamer Faktor und «erst umformen, dann einsetzen».',
     ['Rechenvorteil', 'binomische Formel', 'ausklammern', 'Kopfrechnen', 'Termwert'], [
         sz('Fast ein Quadrat',      # Bild: STREIFEN17 (oben definiert)
            'Siebzehn mal dreiundzwanzig im Kopf? Beide Zahlen liegen gleich weit von zwanzig entfernt: zwanzig minus drei und zwanzig plus drei. '
            'Das ist die dritte binomische Formel: zwanzig Quadrat minus drei Quadrat. Im Bild rückt der überstehende Streifen des Rechtecks weg, '
            'dreht sich und legt sich oben auf. Es entsteht das Quadrat zwanzig mal zwanzig, nur eine Ecke drei mal drei fehlt. '
            'Vierhundert minus neun: dreihunderteinundneunzig.',
            f(r'17 \cdot 23', 240, 54, ein='@Kopf-1.0'),
            f(r'= (\fa{20} - \fb{3})(\fa{20} + \fb{3})', 335, 54, ein='@minus'),
            op('3. binomische Formel', 430, '@dritte'),
            f(r'= \fa{20}^2 - \fb{3}^2', 430, 54, ein='@dritte+1.2'),
            f(r'= 400 - 9 = \fc{391}', 525, 54, ein='@Vierhundert'),
            bild(RE(0.9, 1.6, 0.9 + 20 * UR, 1.6 + 17 * UR, 1, 0.22), STREIFEN17,
                 TX(0.9 + 11.5 * UR, 0.95, '23', 5, 36, aus='@rückt'), TX(0.42, 1.6 + 8.5 * UR - 0.13, '17', 5, 36),
                 TX(0.9 + 10 * UR, 0.95, '20', 1, 36, ein='@entsteht'),
                 dict(art='vieleck', punkte=pk(0.9 + 17 * UR, 1.6 + 17 * UR, 0.9 + 20 * UR, 1.6 + 20 * UR), farbe=4, fuellung=0.12, gestrichelt=True, ein='@Ecke'),
                 TX(0.9 + 18.5 * UR, 1.6 + 18.5 * UR - 0.13, '3²', 4, 32, ein='@Ecke'),
                 TX(0.9 + 8.5 * UR, 1.6 + 8.5 * UR - 0.13, '17 · 20', 1, 34, ein='@entsteht'),
                 ein='@Kopf-1.0')),
         sz('Summe mal Differenz',
            'Umgekehrt geht es auch. Fünfundsechzig Quadrat minus fünfunddreissig Quadrat: Rechne die Quadrate nicht aus. '
            'Bilde Summe und Differenz. Die Summe ist hundert, die Differenz dreissig. Hundert mal dreissig gibt dreitausend.',
            f(r'\fa{65}^2 - \fb{35}^2', 260, 56, ein='@Quadrat'),
            f(r'= (\fa{65} + \fb{35})(\fa{65} - \fb{35})', 360, 56, ein='@Bilde'),
            f(r'= 100 \cdot 30', 460, 56, ein='@Summe#2'),
            f(r'= \fc{3000}', 560, 56, ein='@gibt')),
         sz('Gemeinsamer Faktor',
            'Steckt in jedem Summanden derselbe Faktor, klammere ihn aus. Fünfundzwanzig mal sechzehn plus fünfundzwanzig mal vier: '
            'Beide Rechtecke sind fünfundzwanzig hoch. Schieb sie zusammen: ein Rechteck, fünfundzwanzig hoch und zwanzig breit. Das gibt fünfhundert.',
            f(r'\fc{25} \cdot \fa{16} + \fc{25} \cdot \fb{4}', 260, 56, ein='@mal'),
            f(r'= \fc{25} \cdot (\fa{16} + \fb{4})', 360, 56, ein='@Schieb'),
            f(r'= 25 \cdot 20 = \fc{500}', 460, 56, ein='@gibt'),
            bild(RE(1.0, 1.6, 1.0 + 16 * 0.3, 1.6 + 25 * 0.26, 1, 0.22),
                 dict(art='vieleck', punkte=pk(7.4, 1.6, 7.4 + 4 * 0.3, 1.6 + 25 * 0.26), farbe=2, fuellung=0.25,
                      bewegung=[['@Schieb', {}], ['@Schieb+1.4', {'punkte': pk(5.8, 1.6, 5.8 + 1.2, 1.6 + 6.5)}]]),
                 TX(0.5, 4.7, '25', 3, 36), TX(3.4, 0.95, '16', 1, 36),
                 TX(8.0, 0.95, '4', 2, 36, bewegung=[['@Schieb', {}], ['@Schieb+1.4', {'bei': [6.4, 0.95]}]]),
                 TX(4.0, 8.45, '16 + 4 = 20', 5, 36, ein='@Schieb+1.6'), ein='@Beide-0.3')),
         sz('Erst umformen, dann einsetzen',
            'Auch bei Termen lohnt sich der Blick auf die Struktur. Gesucht ist der Wert von x Quadrat minus neun für x gleich dreizehn. '
            'Direkt wäre das hundertneunundsechzig minus neun. Geschickter: zuerst faktorisieren, dann einsetzen. '
            'Sechzehn mal zehn gibt hundertsechzig.',
            f(r'x^2 - 9 \quad \text{für } x = 13', 260, 54, ein='@Gesucht'),
            n('direkt:  @169 - 9@', 360, 'blau', 44, ein='@Direkt'),
            f(r'x^2 - 9 = (x + 3)(x - 3)', 460, 54, ein='@faktorisieren'),
            f(r'= 16 \cdot 10 = \fc{160}', 560, 54, ein='@gibt')),
         MERKE('Zum Mitnehmen: Zwei Faktoren um eine runde Mitte geben Mitte im Quadrat minus Abweichung im Quadrat. '
               'Eine Differenz zweier Quadrate ist Summe mal Differenz. Einen gemeinsamen Faktor klammerst du aus. Und bei Termen: erst umformen, dann einsetzen.',
               '@(m - d)(m + d) = m^2 - d^2@|@a^2 - b^2 = (a + b)(a - b)@|gemeinsamer Faktor: ausklammern|erst umformen, dann einsetzen'),
         jetzt_du('Bau Rechtecke um:|Flächen-Umbau unter dem Clip.', 'Jetzt du: Bau Rechtecke um, im Flächen-Umbau unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-rechenvorteil'
clip('kontrolle-rechenvorteil', 'Kontrollfragen: geschickt rechnen',
     'Vier Fragen: ein Produkt um eine runde Mitte, die passende Zerlegung, ein gemeinsamer Faktor und ein Termwert nach dem Faktorisieren.',
     ['Rechenvorteil', 'binomische Formel', 'ausklammern', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Mitte ist dreissig, die Abweichung zwei. Dreissig Quadrat minus zwei Quadrat: neunhundert minus vier, also achthundertsechsundneunzig.',
            f(r'28 \cdot 32 = (\fa{30} - \fb{2})(\fa{30} + \fb{2})', 270, 54, ein=1.0),
            f(r'= \fa{30}^2 - \fb{2}^2', 370, 54, ein='@Quadrat'),
            f(r'= 900 - 4 = \fc{896}', 470, 54, ein='@also')),
         sz('Frage 2',
            'Beide Zahlen liegen gleich weit von fünfzig entfernt. Fünfzig minus drei, mal fünfzig plus drei: '
            'Das gibt zweitausendfünfhundert minus neun, also zweitausendvierhunderteinundneunzig.',
            f(r'47 \cdot 53 = (\fa{50} - \fb{3})(\fa{50} + \fb{3})', 270, 54, ein=1.0),
            f(r'= 2500 - 9 = \fc{2491}', 370, 54, ein='@gibt')),
         sz('Frage 3',
            'In beiden Produkten steckt der Faktor zwölf. Klammere ihn aus: zwölf mal die Summe in der Klammer. '
            'Die Klammer gibt hundert. Zwölf mal hundert ist tausendzweihundert.',
            f(r'\fc{12} \cdot 37 + \fc{12} \cdot 63', 270, 54, ein=1.0),
            f(r'= \fc{12} \cdot (37 + 63)', 370, 54, ein='@Klammere'),
            f(r'= 12 \cdot 100 = \fc{1200}', 470, 54, ein='@hundert')),
         sz('Frage 4',
            'Faktorisiere zuerst: x plus vier, mal x minus vier. Für x gleich hundertvier ist das hundertacht mal hundert, also zehntausendachthundert.',
            f(r'x^2 - 16 = (x + 4)(x - 4)', 270, 54, ein=1.0),
            f(r'x = 104:\quad 108 \cdot 100 = \fc{10\,800}', 370, 54, ein='@Für')),
     ], [
         wahl('Frage 1', 'Wie viel ist 28 · 32?', ['896', '900', '904'], 0,
              {0: 'Ja.', 1: 'Das ist 30 · 30. Wie weit liegen 28 und 32 von 30 weg?',
               2: 'Plus mal Minus: Das Quadrat der Abweichung wird abgezogen, nicht dazugezählt.'},
              sprich='Wie viel ist achtundzwanzig mal zweiunddreissig?',
              rueck_sprich={1: 'Das ist dreissig mal dreissig. Wie weit liegen achtundzwanzig und zweiunddreissig von dreissig weg?',
                            2: 'Plus mal Minus: Das Quadrat der Abweichung wird abgezogen, nicht dazugezählt.'}),
         wahl('Frage 2', 'Welche Zerlegung hilft bei 47 · 53 am meisten?', ['(50 − 3)(50 + 3)', '(47 + 3)(53 − 3)', '(40 + 7)(50 + 3)'], 0,
              {0: 'Ja.', 1: 'Das wäre 50 · 50 = 2500, nicht 47 · 53.',
               2: 'Stimmt, gibt aber vier Teilprodukte.'},
              sprich='Welche Zerlegung hilft bei siebenundvierzig mal dreiundfünfzig am meisten?',
              rueck_sprich={1: 'Das wäre fünfzig mal fünfzig, also zweitausendfünfhundert. Der Wert ändert sich, wenn du einen Faktor vergrösserst und den anderen verkleinerst.',
                            2: 'Das stimmt, gibt aber vier Teilprodukte. Schneller geht es mit der Mitte fünfzig.'}),
         wahl('Frage 3', 'Wie viel ist 12 · 37 + 12 · 63?', ['1200', '2400', '1212'], 0,
              {0: 'Ja.', 1: 'Der Faktor 12 wird ausgeklammert, nicht verdoppelt: 12 · (37 + 63).',
               2: 'Rechne die Klammer nach: Wie viel ist 37 + 63?'},
              sprich='Wie viel ist zwölf mal siebenunddreissig plus zwölf mal dreiundsechzig?',
              rueck_sprich={1: 'Der Faktor zwölf wird ausgeklammert, nicht verdoppelt: zwölf mal die Summe aus siebenunddreissig und dreiundsechzig.',
                            2: 'Rechne die Klammer nach: Wie viel ist siebenunddreissig plus dreiundsechzig?'}),
         wahl('Frage 4', 'Welchen Wert hat x² − 16 für x = 104?', ['10 800', '10 816', '10 000'], 0,
              {0: 'Ja.', 1: 'Das ist 104². Lies den Term bis zum Ende.',
               2: 'Das ist 100 · 100. Welche zwei Faktoren entstehen mit x = 104?'},
              sprich='Welchen Wert hat x Quadrat minus sechzehn für x gleich hundertvier?',
              rueck_sprich={1: 'Das ist hundertvier im Quadrat. Lies den Term bis zum Ende.',
                            2: 'Das ist hundert mal hundert. Welche zwei Faktoren entstehen mit x gleich hundertvier?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Beispiele der Themenseite: (6x + 9)/3 und (x + 6)/6 (Fehler-Box), (1/2 + 1/3)/(1/6) (Beispiel 3). Der Fahrplan läuft an
# (x² − 4)/(2x − 4) statt am Beispiel 1 der Themenseite, (x² − 9)/(x + 3): Dort gibt auch das falsche gliedweise Kürzen
# x − 3, die Zahlenprobe bestätigt den Fehler (Prüfung 24.12.2026, M4). Hier gibt es x/2 − 1 statt (x + 2)/2.
CLIP = 'fahrplan'


def gruppen(t0, t1):
    """Drei Reihen aus je zwei x-Streifen und drei Einern: liegen erst dicht beieinander (6x + 9), rücken dann auseinander."""
    fig = []
    for k in range(3):
        y0, y1 = 3.3 + k * 0.9, 2.0 + k * 2.2
        x = 1.2
        for c in 'xx111':
            b = 1.7 if c == 'x' else 0.75
            fig.append(dict(art='vieleck', punkte=pk(x, y0, x + b, y0 + 0.9), farbe=1 if c == 'x' else 2, fuellung=0.25,
                            bewegung=[[t0, {}], [t1, {'punkte': pk(x, y1, x + b, y1 + 0.9)}]]))
            fig.append(TX(x + b / 2, y0 + 0.32, c, 1 if c == 'x' else 2, 30, kursiv=(c == 'x'),
                          bewegung=[[t0, {}], [t1, {'bei': [r3(x + b / 2), r3(y1 + 0.32)]}]]))
            x += b
    return fig


def streifen6():
    """Bruchstreifen der Länge 1 in Sechsteln: 1/2 (drei Felder, blau) + 1/3 (zwei Felder, orange); ein grünes Sechstel misst die fünf Felder ab."""
    b, x0, y = 1.3, 1.1, 5.6
    fig = [RE(x0 + k * b, y, x0 + (k + 1) * b, y + 1.1, 5, 0.04) for k in range(6)]
    fig += [RE(x0 + k * b, y, x0 + (k + 1) * b, y + 1.1, 1, 0.3, ein='@Sechstel#2-0.5') for k in range(3)]
    fig += [RE(x0 + k * b, y, x0 + (k + 1) * b, y + 1.1, 2, 0.3, ein='@Sechstel#2+0.6') for k in (3, 4)]
    fig += [TX(x0 + 1.5 * b, y + 1.4, '1/2 = 3/6', 1, 34, ein='@Sechstel#2-0.5'), TX(x0 + 4 * b, y + 1.4, '1/3 = 2/6', 2, 34, ein='@Sechstel#2+0.6'),
            TX(x0 + 3 * b, y + 2.3, 'ein Ganzes in Sechsteln', 5, 32)]
    zeiten = ['@oft', '@oft+0.5', '@oft+0.8', '@oft+1.3', '@oft+1.6', '@oft+2.1', '@oft+2.4', '@oft+2.9']
    fig.append(dict(art='vieleck', punkte=pk(x0, y - 1.5, x0 + b, y - 0.4), farbe=3, fuellung=0.35, ein='@oft-0.6',
                    bewegung=weg(zeiten, [1, 2, 3, 4], lambda k: {'punkte': pk(x0 + k * b, y - 1.5, x0 + (k + 1) * b, y - 0.4)})))
    fig.append(TX(x0 + b / 2, y - 1.08, '1/6', 3, 32, ein='@oft-0.6',
                  bewegung=weg(zeiten, [1, 2, 3, 4], lambda k: {'bei': [r3(x0 + (k + 0.5) * b), y - 1.08]})))
    fig.append(TX(x0 + 2.5 * b, y - 2.3, 'passt 5-mal', 3, 36, ein='@Fünfmal'))
    return fig


clip('fahrplan', 'Der Struktur-Fahrplan: Bruchterme und Doppelbrüche',
     'Gekürzt werden nur Faktoren: (6x + 9)/3 als drei gleiche Gruppen, (x + 6)/6 mit der Zahlenprobe. Dazu der Struktur-Fahrplan an '
     '(x² − 4)/(2x − 4) und der Doppelbruch (1/2 + 1/3)/(1/6) am Bruchstreifen.',
     ['Bruchterm', 'kürzen', 'Doppelbruch', 'Zahlenprobe', 'Termstruktur', 'faktorisieren'], [
         sz('Kürzen heisst teilen',
            'Sechs x plus neun, geteilt durch drei. Im Zähler steht eine Summe. Kürzen darfst du nur einen Faktor des ganzen Zählers. '
            'Klammere darum zuerst aus: drei mal die Klammer zwei x plus drei. Im Bild lassen sich die Kacheln in drei gleiche Gruppen legen. '
            'Jede Gruppe ist zwei x plus drei.',
            f(r'\dfrac{6x + 9}{3}', 260, 52, ein='@geteilt-0.8'),
            op('ausklammern', 415, '@Klammere'),
            f(r'= \dfrac{\fb{3}(2x + 3)}{\fb{3}}', 415, 52, ein='@Klammere+0.9'),
            f(r'= \fc{2x + 3}', 560, 54, ein='@Jede'),
            bild(*gruppen('@Gruppen-0.6', '@Gruppen+1.0'),
                 TX(4.6, 8.9, '6x + 9', 5, 38, aus='@Gruppen-0.6'), TX(4.6, 8.9, '3 Gruppen, jede 2x + 3', 3, 36, ein='@Gruppen+1.0'),
                 ein='@Bild-0.3')),
         sz('Aus Summen kürzt man nicht',
            'Und x plus sechs, geteilt durch sechs? Die Sechs im Zähler ist ein Summand, kein Faktor. Wer sie streicht, behält x. '
            'Die Probe mit x gleich sechs deckt den Fehler auf: Zwölf durch sechs ist zwei, nicht sechs. Dieser Bruch lässt sich nicht kürzen.',
            f(r'\dfrac{x + 6}{6}', 270, 52, ein='@geteilt-0.8'),
            n('streichen gäbe @x@', 400, 'rot', 46, ein='@streicht'),
            n('Probe @x = 6@:  @\\tfrac{6 + 6}{6} = 2@,  nicht @6@', 500, 'rot', 46, ein='@Probe'),
            n('Summand, kein Faktor: nicht kürzbar', 620, 'blau', 46, ein='@Dieser')),
         sz('Der Fahrplan',
            'Darum der Struktur-Fahrplan. Erstens: Struktur bestimmen. x Quadrat minus vier, durch zwei x minus vier: ein Quotient, im Zähler eine Differenz zweier Quadrate. '
            'Zweitens: Werkzeug wählen, hier faktorisieren, oben und unten. Drittens: umformen. Der Faktor x minus zwei kürzt sich weg, es bleibt x plus zwei, durch zwei. '
            'Viertens: die Zahlenprobe. Mit x gleich vier ist der Bruch zwölf Viertel, also drei. Und sechs Halbe sind auch drei. '
            'Wer gliedweise gekürzt hat, erhält hier eins. Die Probe deckt den Fehler auf.',
            f(r'\dfrac{x^2 - 4}{2x - 4}', 250, 50, ein='@Erstens+1.6'),
            f(r'= \dfrac{(x + 2)(x - 2)}{2(x - 2)}', 395, 50, ein='@Zweitens+1.2'),
            f(r'= \fc{\dfrac{x + 2}{2}} \quad (x \neq 2)', 540, 50, ein='@bleibt'),
            n('Probe @x = 4@:  @\\tfrac{12}{4} = 3@  und  @\\tfrac{6}{2} = 3@  ✓', 665, 'blau', 42, ein='@Mit'),
            n('gliedweise gekürzt:  @\\tfrac{4}{2} - 1 = 1@', 740, 'rot', 42, ein='@gliedweise'),
            n('1  Struktur bestimmen', 260, 'orange', 44, ein='@Erstens', x=1060),
            n('2  Werkzeug wählen', 350, 'orange', 44, ein='@Zweitens', x=1060),
            n('3  umformen', 440, 'orange', 44, ein='@Drittens', x=1060),
            n('4  Zahlenprobe', 530, 'orange', 44, ein='@Viertens', x=1060)),
         sz('Doppelbruch',
            'Ein Doppelbruch ist ein Bruch aus Brüchen: ein Halb plus ein Drittel, geteilt durch ein Sechstel. '
            'Der grosse Bruchstrich wird zuletzt gerechnet. Zuerst kommt die Summe im Zähler: drei Sechstel plus zwei Sechstel sind fünf Sechstel. '
            'Jetzt teilen: Wie oft passt ein Sechstel in fünf Sechstel? Fünfmal. Gerechnet wird das mit dem Kehrwert: fünf Sechstel mal sechs.',
            f(r'\dfrac{\frac{1}{2} + \frac{1}{3}}{\frac{1}{6}}', 270, 50, ein='@Halb-0.5'),
            f(r'= \dfrac{\frac{5}{6}}{\frac{1}{6}}', 440, 50, ein='@sind'),
            f(r'= \dfrac{5}{6} \cdot \dfrac{6}{1} = \fc{5}', 600, 50, ein='@Kehrwert'),
            bild(*streifen6(), ein='@Zuerst-0.3')),
         MERKE('Zum Mitnehmen: Struktur bestimmen, Werkzeug wählen, umformen, mit einer Zahl prüfen. Gekürzt werden nur Faktoren. '
               'Im Doppelbruch rechnest du zuerst Zähler und Nenner aus und multiplizierst dann mit dem Kehrwert.',
               'Struktur → Werkzeug → umformen → Zahlenprobe|gekürzt werden nur Faktoren|Doppelbruch: erst Zähler und Nenner, dann mal Kehrwert'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-fahrplan'
clip('kontrolle-fahrplan', 'Kontrollfragen: der Struktur-Fahrplan',
     'Vier Fragen: einen Faktor ausklammern und kürzen, warum man aus Summen nicht kürzt, die Reihenfolge im Doppelbruch und ein Bruchterm, bei dem gliedweises Kürzen auffliegt.',
     ['Bruchterm', 'kürzen', 'Doppelbruch', 'Kontrollfragen'], [
         sz('Frage 1',
            'Klammere im Zähler vier aus: vier mal die Klammer x plus zwei. Jetzt ist vier ein Faktor des ganzen Zählers und lässt sich kürzen. Es bleibt x plus zwei.',
            f(r'\dfrac{4x + 8}{4}', 270, 52, ein=1.0),
            f(r'= \dfrac{\fb{4}(x + 2)}{\fb{4}}', 410, 52, ein='@Klammere'),
            f(r'= \fc{x + 2}', 540, 54, ein='@bleibt')),
         sz('Frage 2',
            'Die Fünf steht oben und unten in einer Summe. Sie ist kein Faktor. Probe mit x gleich zwei und y gleich fünf: '
            'Sieben Zehntel sind nicht zwei Fünftel. Der Bruch bleibt, wie er ist.',
            f(r'\dfrac{x + 5}{y + 5}', 270, 52, ein=1.0),
            n('@5@ ist oben und unten ein Summand', 400, 'blau', 46, ein='@kein-0.8'),
            n('Probe @x = 2,\\ y = 5@:  @\\tfrac{7}{10}@  ist nicht  @\\tfrac{2}{5}@', 500, 'rot', 46, ein='@Probe')),
         sz('Frage 3',
            'Der grosse Bruchstrich wird zuletzt gerechnet. Zuerst kommt die Summe im Zähler: vier Sechstel plus ein Sechstel sind fünf Sechstel. '
            'Dann mal Kehrwert: fünf Sechstel mal zwölf Fünftel gibt zwei.',
            f(r'\dfrac{\frac{2}{3} + \frac{1}{6}}{\frac{5}{12}}', 280, 50, ein=1.0),
            f(r'= \dfrac{\frac{5}{6}}{\frac{5}{12}}', 450, 50, ein='@sind'),
            f(r'= \dfrac{5}{6} \cdot \dfrac{12}{5} = \fc{2}', 610, 50, ein='@Kehrwert')),
         sz('Frage 4',
            'Klammere im Zähler x aus: x mal die Klammer x minus vier. Der Faktor x minus vier kürzt sich weg. Es bleibt x. '
            'Wer gliedweise teilt, erhält x minus x, also null. Die Probe mit x gleich fünf zeigt den Fehler: Fünf durch eins ist fünf, nicht null.',
            f(r'\dfrac{x^2 - 4x}{x - 4}', 270, 52, ein=1.0),
            f(r'= \dfrac{x(x - 4)}{x - 4}', 410, 52, ein='@Klammere'),
            f(r'= \fc{x} \quad (x \neq 4)', 540, 54, ein='@bleibt'),
            n('Probe @x = 5@:  @\\tfrac{25 - 20}{5 - 4} = 5@,  nicht @0@', 650, 'rot', 44, ein='@Probe')),
     ], [
         wahl('Frage 1', 'Wie heisst (4x + 8)/4 vollständig gekürzt?', ['x + 2', 'x + 8', '4x + 2'], 0,
              {0: 'Ja.', 1: 'Der Nenner teilt jedes Glied des Zählers, auch die 8.',
               2: 'Der Nenner teilt jedes Glied des Zählers, auch 4x.'},
              sprich='Wie heisst vier x plus acht, geteilt durch vier, vollständig gekürzt?',
              rueck_sprich={1: 'Der Nenner teilt jedes Glied des Zählers, auch die Acht.',
                            2: 'Der Nenner teilt jedes Glied des Zählers, auch vier x.'}),
         wahl('Frage 2', 'Darf man in (x + 5)/(y + 5) die 5 kürzen?',
              ['Nein: 5 ist ein Summand.', 'Ja: Es bleibt x/y.', 'Ja: Es bleibt (x + 1)/(y + 1).'], 0,
              {0: 'Ja.', 1: 'Prüfe mit x = 2, y = 5: 7/10 gegen 2/5.',
               2: 'Sind x und y wirklich durch 5 geteilt worden?'},
              sprich='Darf man im Bruch x plus fünf, geteilt durch y plus fünf, die Fünf kürzen?',
              rueck_sprich={1: 'Prüfe mit x gleich zwei und y gleich fünf: Der Bruch ist sieben Zehntel, aber x durch y wäre zwei Fünftel.',
                            2: 'Kürzen heisst: oben und unten durch dieselbe Zahl teilen. Sind x und y durch fünf geteilt?'}),
         wahl('Frage 3', '(2/3 + 1/6) : (5/12) — was zuerst?',
              ['die Summe 2/3 + 1/6', 'nur 1/6 durch 5/12, dann + 2/3', '6 und 12 kürzen'], 0,
              {0: 'Ja.', 1: 'Der Bruchstrich teilt den ganzen Zähler.',
               2: 'Aus einer Summe kürzt man nicht.'},
              sprich='Ein Doppelbruch: zwei Drittel plus ein Sechstel, das Ganze geteilt durch fünf Zwölftel. Was rechnest du zuerst?',
              rueck_sprich={1: 'Der Bruchstrich teilt den ganzen Zähler, nicht nur das letzte Glied.',
                            2: 'Im Zähler steht eine Summe. Aus Summen kürzt man nicht.'}),
         wahl('Frage 4', 'Wie heisst (x² − 4x)/(x − 4) gekürzt?', ['x', '0', 'x − 4'], 0,
              {0: 'Ja.', 1: 'Das ist gliedweise geteilt: x² durch x und 4x durch 4. Prüfe mit x = 5.',
               2: 'x − 4 steht oben und unten als Faktor. Was geschieht mit ihm?'},
              sprich='Wie heisst x Quadrat minus vier x, geteilt durch x minus vier, gekürzt?',
              rueck_sprich={1: 'Das ist gliedweise geteilt: x Quadrat durch x, und vier x durch vier. Prüfe mit x gleich fünf.',
                            2: 'x minus vier steht oben und unten als Faktor. Was geschieht mit ihm?'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
