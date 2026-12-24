"""Erzeugt die acht Drehbücher des Leitprogramms Arithmetik/Algebra: Grundlagen (GF 1.1, 24.12.2026).

  python3 scripts/lp/arithmetik-grundlagen/clips.py

Clips `g1-1-lp-*`, Reihe «Terme lesen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Aufbau: Rechnung links (x 150), ein Bild rechts (x 1010, y 175, 760 × 760) ohne Achsen — Stufenleiter
(Kapitel 1), Strukturbaum (Kapitel 2), Zahlenstrahl (Kapitel 3), Rechteck aus zwei Teilflächen (Kapitel 4).
Zahlen- und Ankerteil (bis _aufloesen) wie im Leitprogramm Lineare Gleichungen.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = erster Baustein, linker Term                \\fa{…}
  2 orange = zweiter Baustein, rechter Term              \\fb{…}
  3 grün   = Ergebnis, Zwischenergebnis, Marke «hier»    \\fc{…}
  4 rot    = Fehler                                      \\fd{…}
  5 Tinte  = Hauptoperation, Operationen, Bezugslinien
(Die Animationsclips der Themenseite färben die Hauptoperation blau; hier steht sie ungefärbt zwischen ihren
zwei farbigen Bausteinen, damit Blau und Orange überall «erster» und «zweiter» heissen.)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — in den Formel-Szenen
erscheint alles ab 1.0 s (nach der Antwort); der Baum und das Rechteck der Bildfragen sind das Gegebene.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g1-1-lp-'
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
    if os.environ.get('ANKER_AUDIT') and len(treffer) > 1:
        print('  AUDIT %s / %s: @%s#%d → «%s» (Wort %d); gleicher Anfang: %s' % (
            CLIP, szene, m.group(1), nr, spr.split()[i], i, ', '.join('%s[%d]' % (spr.split()[k], k) for k in treffer)))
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



# ---------------------------------------------------------------- Bild: Figuren ohne Achsen
def geo(x0, y0, span):
    return dict(xbereich=[x0, x0 + span], ybereich=[y0, y0 + span], achsen=False, raster=False)


def mit(fg, **kw):
    d = dict(fg)
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def V(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[[round(x, 3), round(y, 3)] for x, y in pkte], farbe=farbe, fuellung=fu, **kw)


def S(a, b, farbe=5, dicke=3, **kw):
    return dict(art='strecke', von=[round(a[0], 3), round(a[1], 3)], bis=[round(b[0], 3), round(b[1], 3)], farbe=farbe, dicke=dicke, **kw)


def T(x, y, text, farbe=5, g=40, anker='middle', kursiv=False, **kw):
    return dict(art='text', bei=[round(x, 3), round(y, 3)], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def K(x, y, r, farbe=3, fu=1, **kw):
    return dict(art='kreis', m=[round(x, 3), round(y, 3)], r=r, farbe=farbe, fuellung=fu, **kw)


def re4(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def graf(W, figuren=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=[], geraden=[], punkte=[], figuren=list(figuren), pfeile=False, tippbar=True, **W)
    g.update(kw)
    return g


def f(t, y, g=52, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def n(t, y, farbe='blau', g=44, ein=2.4):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)


def titel(t, y=280, g=80):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    if name.startswith('Frage'):
        # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s; alle Formeln und Notizen links erscheinen erst nach der
        # Antwort (ab 1.0 s) und in der Reihenfolge des Drehbuchs, je mindestens 0.6 s nach der vorigen Zeile.
        vorher = None
        for e in s['elemente']:
            if e['typ'] in ('formel', 'notiz') and e.get('x') == LX:
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, k=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild). Mit «k» ist die
    Drehung fest: nötig, wenn ein Fragetext ändert und die Tondateien (nach Optionsnummer benannt) bleiben sollen,
    oder wenn die richtige Antwort sonst in einem Clip immer am selben Platz stünde."""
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


def klick(szene, text, ziel, richtig_text, fallen, falsch_text, sprich=None, falsch_sprich=None, tol=0.6, bei=0.3):
    """Klickfrage im Bild ohne Achsen: keine Zahlfelder, das Bild ist tippbar."""
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    return d


def jetzt_du(spr, notiz):
    return sz('Jetzt du', spr, titel('Jetzt du', 280, 86), n(notiz, 430, 'blau', 50, ein=0.6))


JETZT_SIM = ('Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
             'Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.')
FOLGE = {'einfuehrung-hauptoperation': 1, 'kontrolle-hauptoperation': 2, 'einfuehrung-strukturbaum': 3,
         'kontrolle-strukturbaum': 4, 'einfuehrung-termwert': 5, 'kontrolle-termwert': 6,
         'einfuehrung-rechengesetze': 7, 'kontrolle-rechengesetze': 8}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in json.load(open(alt))['szenen']}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Arithmetik · Terme',
         'fach': 'Grundlagenfach', 'lerngebiet': '1 · Arithmetik/Algebra',
         'lektion': ['g1-1'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Terme lesen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms arithmetik-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

# ════════════════════════════════════════════════ Kapitel 1 · Einführung «Vier Stufen und die Hauptoperation»
# Beispiele der Themenseite (Abschnitt Hierarchie): 2 + 3·4 = 14; 3·(x+2)² − 5 mit x = 2: 3·4² − 5 = 43.
WS = geo(0, 0, 10)
STUFEN = ['1  Klammern', '2  Potenzen, Wurzeln', '3  Punkt:  ·  und  :', '4  Strich:  +  und  −']


def stufe_xy(i):
    return 0.9 + 1.0 * i, 7.4 - 1.8 * i


def leiter(eins=(None, None, None, None)):
    fg = []
    for i, name in enumerate(STUFEN):
        x, y = stufe_xy(i)
        fg.append(mit(V(re4(x, y, x + 5.9, y + 1.4), 5, 0.06, dicke=3), ein=eins[i]))
        fg.append(mit(T(x + 2.95, y + 0.52, name, 5, 36), ein=eins[i]))
    return fg


def marke_bei(i):
    x, y = stufe_xy(i)
    return [round(x - 0.5, 3), round(y + 0.7, 3)]


CLIP = 'einfuehrung-hauptoperation'
clip('einfuehrung-hauptoperation', 'Terme lesen: vier Stufen und die Hauptoperation',
     'Klammer, Potenz, Punkt, Strich: Die vier Stufen legen fest, in welcher Reihenfolge ein Term gerechnet wird. '
     'Die zuletzt ausgeführte Operation ist die Hauptoperation und gibt dem Term den Namen.',
     ['Term', 'Hierarchie', 'Punkt vor Strich', 'Hauptoperation', 'Differenz'], [
         sz('Die Reihenfolge zählt',
            'Zwei plus drei mal vier. Wer einfach von links nach rechts rechnet, erhält zwanzig. Richtig ist vierzehn: '
            'Die Multiplikation kommt vor der Addition. Welche Operation wann drankommt, ist genau festgelegt.',
            titel('Die Reihenfolge zählt', 280, 80),
            f(r'2 + 3 \cdot 4', 420, 64, ein=0.5),
            f(r'\fd{5 \cdot 4 = 20}', 540, 56, ein='@erhält'),
            f(r'2 + 12 = \fc{14}', 660, 56, ein='@Richtig'),
            n('Punkt vor Strich', 780, 'blau', 46, ein='@Multiplikation')),
         sz('Vier Stufen',
            'Vier Stufen regeln die Reihenfolge. Zuerst die Klammern. Dann Potenzen und Wurzeln. Dann die Punktrechnung: '
            'mal und geteilt. Zuletzt die Strichrechnung: plus und minus. Auf gleicher Stufe rechnest du von links nach rechts.',
            titel('Vier Stufen', 280, 80),
            n('gleiche Stufe:|von links nach rechts', 440, 'blau', 46, ein='@gleicher'),
            f(r'10 - 3 + 2 = 7 + 2 = 9', 620, 50, ein='@gleicher+1.6'),
            graf(WS, leiter(('@Klammern', '@Potenzen', '@Punktrechnung', '@Strichrechnung')) + [
                mit(K(*marke_bei(0), 0.26), ein='@Klammern',
                    bewegung=[['@Dann', {}], ['@Potenzen', {'m': marke_bei(1)}], ['@Dann#2', {}],
                              ['@Punktrechnung', {'m': marke_bei(2)}], ['@Zuletzt', {}], ['@Strichrechnung', {'m': marke_bei(3)}]])])),
         sz('Stufe um Stufe',
            'Ein Beispiel: drei mal Klammer zwei plus zwei, hoch zwei, minus fünf. Zuerst die Klammer: vier. '
            'Dann die Potenz: sechzehn. Dann der Punkt: achtundvierzig. Zuletzt der Strich: dreiundvierzig.',
            f(r'3 \cdot (2 + 2)^2 - 5', 260, 56, ein=0.5),
            f(r'= 3 \cdot \fc{4}^2 - 5', 370, 56, ein='@Klammer#2>'),
            f(r'= 3 \cdot \fc{16} - 5', 480, 56, ein='@Potenz>'),
            f(r'= \fc{48} - 5', 590, 56, ein='@Punkt>'),
            f(r'= \fc{43}', 700, 56, ein='@Strich>'),
            graf(WS, leiter() + [
                mit(K(*marke_bei(0), 0.26),
                    bewegung=[['@Dann', {}], ['@Potenz', {'m': marke_bei(1)}], ['@Dann#2', {}],
                              ['@Punkt', {'m': marke_bei(2)}], ['@Zuletzt', {}], ['@Strich', {'m': marke_bei(3)}]])])),
         sz('Die Hauptoperation',
            'Die Operation, die zuletzt ausgeführt wird, heisst Hauptoperation. Hier ist es die Subtraktion. '
            'Darum ist der ganze Term eine Differenz: links der Minuend, rechts der Subtrahend. '
            'Die Hauptoperation gibt dem Term seinen Namen.',
            titel('Die Hauptoperation', 250, 76),
            n('zuletzt ausgeführt|= Hauptoperation', 380, 'blau', 46, ein='@zuletzt'),
            n('Subtraktion: der Term ist eine Differenz', 560, 'blau', 44, ein='@Differenz'),
            n('Addition → Summe|Multiplikation → Produkt|Division → Quotient', 670, 'blau', 40, ein='@Namen'),
            graf(geo(0, 0, 10), [
                # Von Anfang an der ganze Term: beide Kästen mit dem Minus dazwischen (Lücke 5.4 … 7.0 für den Kreis).
                mit(V(re4(1.6, 4.3, 5.4, 5.7), 1, 0.14), bewegung=[['@Darum', {}], ['@links>', {'punkte': [list(p) for p in re4(0.5, 4.3, 4.3, 5.7)]}]]),
                mit(T(3.5, 4.82, '3 · (2 + 2)²', 1, 40), bewegung=[['@Darum', {}], ['@links>', {'bei': [2.4, 4.82]}]]),
                mit(V(re4(7.0, 4.3, 8.4, 5.7), 2, 0.14), bewegung=[['@Darum', {}], ['@links>', {'punkte': [list(p) for p in re4(8.1, 4.3, 9.5, 5.7)]}]]),
                mit(T(7.7, 4.82, '5', 2, 40), bewegung=[['@Darum', {}], ['@links>', {'bei': [8.8, 4.82]}]]),
                T(6.2, 4.8, '−', 5, 64),
                K(6.2, 5.0, 0.6, 5, 0, dicke=4, ein='@Subtraktion'),
                T(6.2, 6.3, 'Hauptoperation', 5, 30, ein='@Subtraktion'),
                T(2.4, 3.6, 'Minuend', 1, 32, ein='@links>+0.2'),
                T(8.8, 3.6, 'Subtrahend', 2, 32, ein='@Subtrahend'),
            ])),
         MERKE('Zum Mitnehmen: Klammer, Potenz, Punkt, Strich. Und die Operation, die zuletzt drankommt, ist die Hauptoperation.',
               'Klammer → Potenz → Punkt → Strich|zuletzt ausgeführt = Hauptoperation'),
         jetzt_du('Jetzt du: Tippe im Auswerter unter dem Clip immer die Operation an, die als Nächstes dran ist.',
                  'Tippe im Auswerter unter dem Clip|immer die Operation an,|die als Nächstes dran ist.'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
# 12 − 2·5 = 2 (falsch 50); 2·3² = 18 (falsch 36); 20 − 6 + 4 = 18 (falsch 10); 4·(x+1) Produkt; 4·x + 1 Summe.
CLIP = 'kontrolle-hauptoperation'
clip('kontrolle-hauptoperation', 'Terme lesen: Kontrollfragen zur Hauptoperation',
     'Fünf Fragen: Punkt vor Strich, Potenz vor Punkt, gleiche Stufe von links nach rechts und die Hauptoperation mit und ohne Klammer.',
     ['Hierarchie', 'Hauptoperation', 'Punkt vor Strich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Punkt vor Strich: zuerst zwei mal fünf, das ist zehn. Dann zwölf minus zehn: zwei.',
            f(r'12 - 2 \cdot 5', 280, 56, ein=1.0),
            f(r'= 12 - \fc{10}', 390, 56, ein='@zuerst'),
            f(r'= \fc{2}', 500, 56, ein='@Dann')),
         sz('Frage 2',
            'Potenz vor Punkt: zuerst drei hoch zwei, das ist neun. Dann mal zwei: achtzehn.',
            f(r'2 \cdot 3^2', 280, 56, ein=1.0),
            f(r'= 2 \cdot \fc{9}', 390, 56, ein='@zuerst'),
            f(r'= \fc{18}', 500, 56, ein='@Dann')),
         sz('Frage 3',
            'Minus und plus stehen auf derselben Stufe. Also von links nach rechts: zwanzig minus sechs ist vierzehn, plus vier gibt achtzehn.',
            f(r'20 - 6 + 4', 280, 56, ein=1.0),
            f(r'= \fc{14} + 4', 390, 56, ein='@ist'),
            f(r'= \fc{18}', 500, 56, ein='@gibt')),
         sz('Frage 4',
            'Die Klammer kommt zuerst, die Multiplikation zuletzt. Der Term ist ein Produkt aus vier und der Summe x plus eins.',
            f(r'\fa{4} \cdot \fb{(x + 1)}', 300, 60, ein=1.0),
            n('zuletzt: Multiplikation|der Term ist ein Produkt', 430, 'blau', 46, ein='@Multiplikation')),
         sz('Frage 5',
            'Ohne Klammer gilt Punkt vor Strich: zuerst vier mal x, zuletzt plus eins. Der Term ist eine Summe.',
            f(r'\fa{4 \cdot x} + \fb{1}', 300, 60, ein=1.0),
            n('zuletzt: Addition|der Term ist eine Summe', 430, 'blau', 46, ein='@zuletzt')),
         MERKE('Zum Mitnehmen: Frag bei jedem Term: Was wird zuletzt ausgeführt? Eine Klammer kann die Antwort ändern.',
               'Was wird zuletzt ausgeführt?|Klammern ändern die Hauptoperation.'),
     ], [
         wahl('Frage 1', '12 − 2 · 5: Welchen Wert hat der Term?', ['2', '50', '−2'], 0,
              {0: 'Ja.', 1: 'Das ist (12 − 2) · 5. Welche Operation kommt zuerst?', 2: 'Du hast 12 von 2 · 5 abgezogen. Was wird wovon abgezogen?'},
              sprich='Zwölf minus zwei mal fünf: Welchen Wert hat der Term?',
              rueck_sprich={1: 'Das ist Klammer zwölf minus zwei, mal fünf. Welche Operation kommt zuerst?',
                            2: 'Du hast zwölf von zwei mal fünf abgezogen. Was wird wovon abgezogen?'}),
         wahl('Frage 2', '2 · 3²: Wie gross ist der Wert?', ['18', '36', '12'], 0,
              {0: 'Ja.', 1: 'Das ist (2 · 3)². Was kommt zuerst: Potenz oder Punkt?', 2: '3² heisst 3 · 3, nicht 3 · 2.'},
              sprich='Zwei mal drei hoch zwei: Wie gross ist der Wert?',
              rueck_sprich={1: 'Das ist Klammer zwei mal drei, im Quadrat. Was kommt zuerst: Potenz oder Punkt?',
                            2: 'Drei hoch zwei heisst drei mal drei, nicht drei mal zwei.'}),
         wahl('Frage 3', '20 − 6 + 4: Was ergibt die Rechnung?', ['18', '10', '22'], 0,
              {0: 'Ja.', 1: 'Das ist 20 − (6 + 4). In welcher Richtung rechnest du auf gleicher Stufe?', 2: 'Du hast plus und minus vertauscht. Lies den Term nochmals genau.'},
              sprich='Zwanzig minus sechs plus vier: Was ergibt die Rechnung?',
              rueck_sprich={1: 'Das ist zwanzig minus Klammer sechs plus vier. In welcher Richtung rechnest du auf gleicher Stufe?',
                            2: 'Du hast plus und minus vertauscht. Lies den Term nochmals genau.'}),
         wahl('Frage 4', '4 · (x + 1): Welche Hauptoperation hat der Term?', ['Multiplikation', 'Addition', 'Potenz'], 0,
              {0: 'Ja.', 1: 'Die Addition steht in der Klammer und kommt zuerst. Was kommt zuletzt?', 2: 'Im Term steht kein Exponent. Was wird zuletzt ausgeführt?'},
              sprich='Vier mal Klammer x plus eins: Welche Hauptoperation hat der Term?',
              rueck_sprich={1: 'Die Addition steht in der Klammer und kommt zuerst. Was kommt zuletzt?',
                            2: 'Im Term steht kein Exponent. Was wird zuletzt ausgeführt?'}),
         wahl('Frage 5', 'Ohne Klammer, 4 · x + 1: Was für ein Term ist das?', ['eine Summe', 'ein Produkt', 'eine Differenz'], 0,
              {0: 'Ja.', 1: 'Punkt vor Strich: Die Multiplikation kommt zuerst. Was kommt zuletzt?', 2: 'Im Term steht kein Minus. Was wird zuletzt ausgeführt?'},
              sprich='Ohne Klammer, vier mal x plus eins: Was für ein Term ist das?',
              rueck_sprich={1: 'Punkt vor Strich: Die Multiplikation kommt zuerst. Was kommt zuletzt?',
                            2: 'Im Term steht kein Minus. Was wird zuletzt ausgeführt?'}),
     ], art='Kontrollclip')


# ════════════════════════════════════════════════ Kapitel 2 · Einführung «Ein Term als Baum»
# 3·(x+2)² − 5 ist der erste Term der Animation «Strukturbaum erkunden» der Themenseite. Mit x = 2: 4, 16, 48, 43.
def knoten(x, y, text, farbe=5, name=None, ein=None, aus=None, g=40):
    """Kasten mit Text; mit «name» ein Operationsknoten (Zeichen gross, Name klein darunter)."""
    w = max(1.15, 0.27 * len(name or text) * (0.62 if name else 1) + 0.6, 0.27 * len(text) + 0.6)
    h = 0.66 if name else 0.5
    fg = [mit(V(re4(x - w / 2, y - h, x + w / 2, y + h), farbe, 0.12, dicke=3), ein=ein, aus=aus)]
    if name:
        fg.append(mit(T(x, y + (0.08 if text == 'hoch' else -0.08 if text == '·' else 0.02), text, 5,
                        30 if text == 'hoch' else 72 if text == '·' else 44), ein=ein, aus=aus))
        fg.append(mit(T(x, y - 0.48, name, 5, 24), ein=ein, aus=aus))
    else:
        fg.append(mit(T(x, y - 0.17, text, 5, g), ein=ein, aus=aus))
    return fg


def kante(p, q, ein=None, hp=0.66, hq=0.5):
    return mit(S((p[0], p[1] - hp), (q[0], q[1] + hq), 5, 3), ein=ein)


WB = geo(0, 0, 10)
B_W, B_L, B_R = (5.6, 8.6), (3.4, 6.5), (8.0, 6.5)          # Differenz · Produkt · 5
B_LL, B_LR = (1.4, 4.4), (4.6, 4.4)                         # 3 · Potenz
B_PL, B_PR = (3.4, 2.3), (6.6, 2.3)                         # Summe · Exponent 2
B_SL, B_SR = (2.3, 0.6), (4.5, 0.6)                         # x · 2


def baum_voll(e=None):
    """Ganzer Baum von 3·(x+2)² − 5; e: Einblendzeiten je Teil (dict) oder None für «alles da»."""
    e = e or {}
    g = lambda k: e.get(k)
    return (knoten(*B_W, '−', 5, 'Differenz', ein=g('w')) + [kante(B_W, B_L, g('l'), hq=0.66), kante(B_W, B_R, g('r'))]
            + knoten(*B_L, '·', 1, 'Produkt', ein=g('l')) + knoten(*B_R, '5', 2, ein=g('r'))
            + [kante(B_L, B_LL, g('ll')), kante(B_L, B_LR, g('lr'), hq=0.66)]
            + knoten(*B_LL, '3', 1, ein=g('ll')) + knoten(*B_LR, 'hoch', 2, 'Potenz', ein=g('lr'))
            + [kante(B_LR, B_PL, g('pl'), hq=0.66), kante(B_LR, B_PR, g('pr'))]
            + knoten(*B_PL, '+', 1, 'Summe', ein=g('pl')) + knoten(*B_PR, '2', 2, ein=g('pr'))
            + [kante(B_PL, B_SL, g('s')), kante(B_PL, B_SR, g('s'))]
            + knoten(*B_SL, 'x', 1, ein=g('s')) + knoten(*B_SR, '2', 2, ein=g('s')))


CLIP = 'einfuehrung-strukturbaum'
clip('einfuehrung-strukturbaum', 'Terme lesen: ein Term als Baum',
     'Der Strukturbaum von 3 · (x + 2)² − 5 entsteht von der Hauptoperation aus, Baustein um Baustein — mit den Namen '
     'Minuend, Subtrahend, Faktor, Basis und Exponent. Gerechnet wird von unten nach oben.',
     ['Strukturbaum', 'Hauptoperation', 'Minuend', 'Subtrahend', 'Faktor', 'Basis', 'Exponent'], [
         sz('Von oben her',
            'Jeder Term hat einen Aufbau. Du findest ihn von oben her mit der Frage: Welche Operation wird zuletzt ausgeführt? '
            'Hier ist es die Subtraktion. Sie kommt zuoberst in den Baum. Links hängt der Minuend, rechts der Subtrahend.',
            titel('Ein Term als Baum', 280, 80),
            f(r'3 \cdot (x + 2)^2 - 5', 430, 58, ein=0.6) | {'aus': '@Subtraktion+0.3'},
            f(r'\fa{3 \cdot (x + 2)^2} - \fb{5}', 430, 58, ein='@Subtraktion'),
            n('zuoberst: die Hauptoperation', 560, 'blau', 44, ein='@zuoberst'),
            n('links der Minuend,|rechts der Subtrahend', 660, 'blau', 44, ein='@Minuend'),
            graf(WB, knoten(*B_W, '−', 5, 'Differenz', ein='@Subtraktion')
                 + [kante(B_W, B_L, '@Minuend'), kante(B_W, B_R, '@Subtrahend')]
                 + knoten(*B_L, '3 · (x + 2)²', 1, ein='@Minuend') + knoten(*B_R, '5', 2, ein='@Subtrahend'))),
         sz('Weiter zerlegen',
            'Der Minuend ist selbst ein Term. Seine Hauptoperation ist die Multiplikation: ein Produkt aus dem Faktor drei '
            'und einer Potenz. Die Potenz hat eine Basis und einen Exponenten. Und die Basis ist eine Summe aus x und zwei. '
            'Zuunterst stehen nur noch Zahlen und Variablen.',
            f(r'3 \cdot (x + 2)^2 - 5', 260, 54, ein=0.3),
            n('Produkt: Faktor · Faktor', 400, 'blau', 44, ein='@Produkt'),
            n('Potenz: Basis hoch Exponent', 500, 'blau', 44, ein='@Basis'),
            n('Summe: Summand + Summand', 600, 'blau', 44, ein='@Summe'),
            graf(WB, knoten(*B_W, '−', 5, 'Differenz') + [kante(B_W, B_L, hq=0.66), kante(B_W, B_R)]
                 + knoten(*B_L, '3 · (x + 2)²', 1, aus='@Multiplikation') + knoten(*B_L, '·', 1, 'Produkt', ein='@Multiplikation')
                 + knoten(*B_R, '5', 2)
                 + [kante(B_L, B_LL, '@Faktor'), kante(B_L, B_LR, '@Potenz', hq=0.66)]
                 + knoten(*B_LL, '3', 1, ein='@Faktor') + knoten(*B_LR, 'hoch', 2, 'Potenz', ein='@Potenz')
                 + [kante(B_LR, B_PL, '@Basis', hq=0.66), kante(B_LR, B_PR, '@Exponenten')]
                 + knoten(*B_PL, 'x + 2', 1, ein='@Basis', aus='@Summe') + knoten(*B_PL, '+', 1, 'Summe', ein='@Summe')
                 + knoten(*B_PR, '2', 2, ein='@Exponenten')
                 + [kante(B_PL, B_SL, '@Summe+0.5'), kante(B_PL, B_SR, '@Summe+0.5')]
                 + knoten(*B_SL, 'x', 1, ein='@Summe+0.5') + knoten(*B_SR, '2', 2, ein='@Summe+0.5'))),
         sz('Von unten rechnen',
            'Gerechnet wird von unten nach oben. Mit x gleich zwei gibt die Summe vier. Die Potenz gibt sechzehn. '
            'Das Produkt gibt achtundvierzig. Und zuoberst die Differenz: dreiundvierzig.',
            f(r'x = 2', 260, 54, ein='@Mit'),
            f(r'2 + 2 = \fc{4}', 370, 52, ein='@Summe>'),
            f(r'4^2 = \fc{16}', 470, 52, ein='@Potenz>'),
            f(r'3 \cdot 16 = \fc{48}', 570, 52, ein='@Produkt>'),
            f(r'48 - 5 = \fc{43}', 670, 52, ein='@Differenz>'),
            graf(WB, baum_voll() + [
                mit(K(B_PL[0] - 1.15, B_PL[1], 0.24), ein='@Mit',
                    bewegung=[['@Die#2', {}], ['@Potenz', {'m': [B_LR[0] - 1.15, B_LR[1]]}], ['@Das', {}],
                              ['@Produkt', {'m': [B_L[0] - 1.15, B_L[1]]}], ['@Und', {}], ['@Differenz', {'m': [B_W[0] - 1.25, B_W[1]]}]]),
                T(B_PL[0] + 1.05, B_PL[1] - 0.1, '4', 3, 36, ein='@Summe>'),
                T(B_LR[0] + 1.25, B_LR[1] - 0.1, '16', 3, 36, ein='@Potenz>'),
                T(B_L[0] + 1.3, B_L[1] - 0.1, '48', 3, 36, ein='@Produkt>'),
                T(B_W[0] + 1.45, B_W[1] - 0.1, '43', 3, 40, ein='@Differenz>')])),
         MERKE('Zum Mitnehmen: Zuoberst steht die Hauptoperation. Jeder Ast ist ein Baustein mit eigenem Namen. '
               'Zuunterst stehen nur noch Zahlen und Variablen.',
               'zuoberst: die Hauptoperation|jeder Ast: ein Baustein mit Namen|zuunterst: Zahlen und Variablen'),
         jetzt_du('Jetzt du: Bau die Bäume unter dem Clip selbst. Tippe in jedem Kasten die Operation an, die zuletzt ausgeführt wird.',
                  'Bau die Bäume unter dem Clip selbst:|In jedem Kasten die Operation antippen,|die zuletzt ausgeführt wird.'),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
# Bildfrage: Baum von 9 − 2·x² — Differenz (5|8.4), Minuend 9 (3|6.3), Subtrahend Produkt (7|6.3), darunter 2 und Potenz.
F_W, F_L, F_R = (5.0, 8.4), (3.0, 6.3), (7.0, 6.3)
F_RL, F_RR = (5.6, 4.2), (8.4, 4.2)
F_PL, F_PR = (7.5, 2.1), (9.3, 2.1)
FRAGEBAUM = (knoten(*F_W, '−', 5, 'Differenz') + [kante(F_W, F_L), kante(F_W, F_R, hq=0.66)]
             + knoten(*F_L, '9', 1) + knoten(*F_R, '·', 2, 'Produkt')
             + [kante(F_R, F_RL), kante(F_R, F_RR, hq=0.66)]
             + knoten(*F_RL, '2', 1) + knoten(*F_RR, 'hoch', 2, 'Potenz')
             + [kante(F_RR, F_PL), kante(F_RR, F_PR)]
             + knoten(*F_PL, 'x', 1) + knoten(*F_PR, '2', 2))
CLIP = 'kontrolle-strukturbaum'
clip('kontrolle-strukturbaum', 'Terme lesen: Kontrollfragen zum Strukturbaum',
     'Fünf Fragen: Was steht zuoberst im Baum, Produkt oder Summe, den Subtrahenden im Baum antippen, Basis und Exponent, '
     'der Bruch als Division.',
     ['Strukturbaum', 'Hauptoperation', 'Subtrahend', 'Basis', 'Bruch', 'Kontrollfragen'], [
         sz('Frage 1',
            'Punkt vor Strich: Das Produkt fünf mal x wird zuerst gerechnet, die Addition zuletzt. Zuoberst steht darum die Addition.',
            f(r'\fa{5 \cdot x} + \fb{8}', 300, 60, ein=1.0),
            n('zuoberst: Addition|darunter: Produkt und 8', 430, 'blau', 46, ein='@Zuoberst')),
         sz('Frage 2',
            'Die Klammer wird zuerst gerechnet, die Multiplikation zuletzt. Der Term ist ein Produkt mit den Faktoren fünf und x plus acht.',
            f(r'\fa{5} \cdot \fb{(x + 8)}', 300, 60, ein=1.0),
            n('Produkt aus zwei Faktoren', 430, 'blau', 46, ein='@Produkt')),
         sz('Frage 3',
            'Zuoberst steht die Differenz. Links hängt der Minuend neun. Rechts hängt der Subtrahend: das ganze Produkt zwei mal x Quadrat.',
            f(r'\fa{9} - \fb{2 \cdot x^2}', 260, 56, ein=1.0),
            n('Subtrahend:|der rechte Ast der Differenz', 380, 'blau', 44, ein='@Rechts'),
            graf(WB, FRAGEBAUM + [K(F_R[0], F_R[1], 1.0, 3, 0, dicke=6, ein='@Rechts')])),
         sz('Frage 4',
            'In einer Potenz steht unten die Basis, oben der Exponent. Hier ist die Basis die ganze Klammer x plus vier.',
            f(r'\fa{(x + 4)}^{\fb{2}}', 300, 64, ein=1.0),
            n('Basis: x + 4|Exponent: 2', 430, 'blau', 46, ein='@Hier')),
         sz('Frage 5',
            'Der Bruchstrich klammert Zähler und Nenner. Beide werden zuerst gerechnet, geteilt wird zuletzt. '
            'Die Hauptoperation ist die Division.',
            f(r'\dfrac{\fa{2 \cdot x + 3}}{\fb{x - 1}}', 320, 60, ein=1.0),
            n('zuletzt: Division|Zähler durch Nenner', 500, 'blau', 46, ein='@geteilt')),
         MERKE('Zum Mitnehmen: Der Name eines Bausteins hängt von der Operation direkt über ihm ab. '
               'Und ein Bruchstrich ist eine Division mit zwei unsichtbaren Klammern.',
               'Der Name hängt von der Operation|direkt über dem Baustein ab.|Bruchstrich = Division mit Klammern'),
     ], [
         wahl('Frage 1', '5 · x + 8: Was steht zuoberst im Strukturbaum?', ['die Addition', 'die Multiplikation', 'die Zahl 5'], 0,
              {0: 'Ja.', 1: 'Die Multiplikation wird zuerst ausgeführt. Zuoberst steht, was zuletzt kommt.',
               2: 'Zahlen stehen zuunterst. Zuoberst steht eine Operation — welche?'},
              sprich='Fünf mal x plus acht: Was steht zuoberst im Strukturbaum?',
              rueck_sprich={1: 'Die Multiplikation wird zuerst ausgeführt. Zuoberst steht, was zuletzt kommt.',
                            2: 'Zahlen stehen zuunterst. Zuoberst steht eine Operation. Welche?'}),
         wahl('Frage 2', 'Mit Klammer, 5 · (x + 8): Was für ein Term ist das?', ['ein Produkt', 'eine Summe', 'eine Potenz'], 0,
              {0: 'Ja.', 1: 'Die Summe steht in der Klammer und wird zuerst gerechnet. Was kommt zuletzt?',
               2: 'Im Term steht kein Exponent. Was wird zuletzt ausgeführt?'},
              sprich='Mit Klammer, fünf mal Klammer x plus acht: Was für ein Term ist das?',
              rueck_sprich={1: 'Die Summe steht in der Klammer und wird zuerst gerechnet. Was kommt zuletzt?',
                            2: 'Im Term steht kein Exponent. Was wird zuletzt ausgeführt?'}, k=0),
         klick('Frage 3', 'Der Baum zeigt 9 − 2 · x². Tipp den Subtrahenden an.', [F_R[0], F_R[1]], 'Getroffen: das Produkt 2 · x².',
               [{'bei': [F_L[0], F_L[1]], 'text': 'Das ist der Minuend. Der Subtrahend ist, was abgezogen wird.',
                 'sprich': 'Das ist der Minuend. Der Subtrahend ist, was abgezogen wird.'},
                {'bei': [F_W[0], F_W[1]], 'text': 'Das ist die Hauptoperation. Der Subtrahend hängt an ihrem rechten Ast.',
                 'sprich': 'Das ist die Hauptoperation. Der Subtrahend hängt an ihrem rechten Ast.'},
                {'bei': [F_RR[0], F_RR[1]], 'text': 'Das ist nur ein Faktor des Subtrahenden. Abgezogen wird das ganze Produkt.',
                 'sprich': 'Das ist nur ein Faktor des Subtrahenden. Abgezogen wird das ganze Produkt.'},
                {'bei': [F_RL[0], F_RL[1]], 'text': 'Das ist nur ein Faktor des Subtrahenden. Abgezogen wird das ganze Produkt.',
                 'sprich': 'Das ist nur ein Faktor des Subtrahenden. Abgezogen wird das ganze Produkt.'}],
               'Nicht ganz. Der grüne Kreis zeigt den Subtrahenden.',
               sprich='Der Baum zeigt neun minus zwei mal x Quadrat. Tipp den Subtrahenden an.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt den Subtrahenden.', tol=[0.89, 0.66]),   # Rechteck = Kasten «· Produkt»
         wahl('Frage 4', '(x + 4)²: Wie heisst der Baustein x + 4?', ['Basis', 'Exponent', 'Summand'], 0,
              {0: 'Ja.', 1: 'Der Exponent ist die hochgestellte 2. Wie heisst, was potenziert wird?',
               2: 'x + 4 ist selbst eine Summe; Summanden sind x und 4. Welche Operation steht direkt über x + 4?'},
              sprich='Klammer x plus vier, im Quadrat: Wie heisst der Baustein x plus vier?',
              rueck_sprich={1: 'Der Exponent ist die hochgestellte Zwei. Wie heisst, was potenziert wird?',
                            2: 'x plus vier ist selbst eine Summe; Summanden sind x und vier. Welche Operation steht direkt über x plus vier?'}),
         wahl('Frage 5', 'Bruch mit Zähler 2 · x + 3 und Nenner x − 1: Welche Hauptoperation?', ['Division', 'Addition', 'Subtraktion'], 0,
              {0: 'Ja.', 1: 'Die Addition steht im Zähler. Der Bruchstrich klammert ihn — was kommt zuletzt?',
               2: 'Die Subtraktion steht im Nenner. Der Bruchstrich klammert ihn — was kommt zuletzt?'},
              sprich='Ein Bruch mit dem Zähler zwei mal x plus drei und dem Nenner x minus eins: Welche Hauptoperation?',
              rueck_sprich={1: 'Die Addition steht im Zähler. Der Bruchstrich klammert ihn. Was kommt zuletzt?',
                            2: 'Die Subtraktion steht im Nenner. Der Bruchstrich klammert ihn. Was kommt zuletzt?'}, k=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung «Einsetzen: Die Struktur entscheidet»
# 3·(−4)² − 5 = 43. x = 3: −x² = −9, (−x)² = 9 (Themenseite, Häufige Fehler). x = 4: (x+6)/2 = 5, x + 6/2 = 7.
WZS = geo(-12, -12, 24)


def strahl(marken=(-10, -5, 0, 5, 10)):
    fg = [S((-11.3, 0), (11.3, 0), 5, 4)]
    for v in range(-11, 12):
        fg.append(S((v, -0.25 if v % 5 else -0.5), (v, 0.25 if v % 5 else 0.5), 5, 2.5 if v % 5 else 4))
    for v in marken:
        fg.append(T(v, -1.75, str(v).replace('-', '−'), 5, 30))
    return fg


def laeufer(text, ziel, farbe, oben, t0, t1, wert):
    """Punkt mit Namen, der von 0 zu «ziel» läuft; danach erscheint der Wert. Die Marke erscheint erst mit ihrer
    Bewegung: Vorher stünde sie bei 0, und 0 ist auf dem Zahlenstrahl ein Wert."""
    y, yt, yw = (2.2, 3.4, 5.0) if oben else (-4.0, -5.6, -7.4)
    return [mit(S((0, 0), (0, y), farbe, 2.5), ein=t0, bewegung=[[t0, {}], [t1, {'von': [ziel, 0], 'bis': [ziel, y]}]]),
            mit(K(0, y, 0.5, farbe), ein=t0, bewegung=[[t0, {}], [t1, {'m': [ziel, y]}]]),
            mit(T(0, yt, text, farbe, 38), ein=t0, bewegung=[[t0, {}], [t1, {'bei': [ziel, yt]}]]),
            T(ziel, yw, wert, 3, 40, ein=t1)]


CLIP = 'einfuehrung-termwert'
clip('einfuehrung-termwert', 'Terme lesen: einsetzen und die Struktur beachten',
     'Termwert berechnen: negative Zahlen in Klammern einsetzen und Stufe um Stufe rechnen. Am Zahlenstrahl laufen '
     '−x² und (−x)² auseinander; der Bruchstrich klammert Zähler und Nenner.',
     ['Termwert', 'einsetzen', 'negative Zahl', 'Potenz vor Vorzeichen', 'Bruchstrich'], [
         sz('Einsetzen',
            'Den Wert eines Terms berechnest du in zwei Schritten: einsetzen, dann Stufe um Stufe rechnen. '
            'Ein Beispiel: drei mal x Quadrat minus fünf, für x gleich minus vier. Die negative Zahl kommt in eine Klammer. '
            'Das Quadrat gibt sechzehn, das Produkt achtundvierzig, die Differenz dreiundvierzig.',
            titel('Einsetzen', 250, 80),
            f(r'T(x) = 3 \cdot x^2 - 5', 380, 54, ein='@Beispiel'),
            f(r'T(-4) = 3 \cdot (-4)^2 - 5', 490, 54, ein='@Klammer'),
            f(r'= 3 \cdot \fc{16} - 5', 600, 54, ein='@Quadrat#2>'),
            f(r'= \fc{48} - 5', 710, 54, ein='@Produkt>'),
            f(r'= \fc{43}', 820, 54, ein='@Differenz>'),
            n('negative Zahlen|in Klammern einsetzen', 420, 'blau', 44, ein='@negative') | {'x': 1010}),
         sz('Minus und Quadrat',
            'Jetzt zwei Terme, die fast gleich aussehen: minus x Quadrat, und Klammer minus x, im Quadrat. Setz für x die Drei ein. '
            'Ohne Klammer gilt Potenz vor Vorzeichen: erst das Quadrat, dann das Minus. Der Wert wandert nach links zu minus neun. '
            'Mit Klammer wird die ganze Zahl minus drei quadriert. Der Wert wandert nach rechts zu plus neun.',
            f(r'\fa{-x^2} \qquad \fb{(-x)^2}', 260, 56, ein=0.5),
            f(r'x = 3', 370, 50, ein='@Setz'),
            # Term beim Wort, das ihn nennt; das Ergebnis erst, wenn die Marke angekommen ist (dieselbe Zeile, ergänzt).
            f(r'\fa{-x^2} = -(3^2)', 500, 52, ein='@Ohne') | {'aus': '@links>+0.3'},
            f(r'\fa{-x^2} = -(3^2) = \fc{-9}', 500, 52, ein='@links>'),
            f(r'\fb{(-x)^2} = (-3)^2', 620, 52, ein='@Mit') | {'aus': '@rechts>+0.3'},
            f(r'\fb{(-x)^2} = (-3)^2 = \fc{9}', 620, 52, ein='@rechts>'),
            n('Potenz vor Vorzeichen', 740, 'blau', 44, ein='@Potenz'),
            graf(WZS, strahl() + laeufer('−x²', -9, 1, True, '@Der', '@links>', '−9')
                 + laeufer('(−x)²', 9, 2, False, '@Der#2', '@rechts>', '9'), ein='@Setz')),
         sz('Der Bruchstrich klammert',
            'Auch ein Bruchstrich legt die Struktur fest. Er wirkt wie eine Klammer um den Zähler und um den Nenner. '
            'Steht x plus sechs über dem Bruchstrich, rechnest du für x gleich vier zuerst den Zähler: zehn, geteilt durch zwei, also fünf. '
            'Steht nur die Sechs über dem Bruchstrich, gilt Punkt vor Strich: vier plus drei, also sieben.',
            f(r'x = 4', 250, 50, ein='@für'),
            f(r'\fa{\dfrac{x + 6}{2}}', 400, 52, ein='@Steht') | {'aus': '@Zähler#2>+0.3'},
            f(r'\fa{\dfrac{x + 6}{2}} = \dfrac{10}{2}', 400, 52, ein='@Zähler#2>') | {'aus': '@also+0.3'},
            f(r'\fa{\dfrac{x + 6}{2}} = \dfrac{10}{2} = \fc{5}', 400, 52, ein='@also'),
            f(r'\fb{x + \dfrac{6}{2}}', 600, 52, ein='@Steht#2') | {'aus': '@Strich>+0.3'},
            f(r'\fb{x + \dfrac{6}{2}} = 4 + 3', 600, 52, ein='@Strich>') | {'aus': '@also#2+0.3'},
            f(r'\fb{x + \dfrac{6}{2}} = 4 + 3 = \fc{7}', 600, 52, ein='@also#2'),
            n('Der Bruchstrich klammert|Zähler und Nenner.', 760, 'blau', 44, ein='@Klammer'),
            graf(WZS, strahl() + laeufer('(x + 6) / 2', 5, 1, True, '@Zähler#2>', '@also', '5')
                 + laeufer('x + 6 / 2', 7, 2, False, '@Strich>', '@also#2', '7'), ein='@Steht')),
         MERKE('Zum Mitnehmen: Negative Zahlen in Klammern einsetzen. Potenz vor Vorzeichen. Und der Bruchstrich klammert.',
               'negative Zahlen in Klammern einsetzen|Potenz vor Vorzeichen: @-x^2 = -(x^2)@|Der Bruchstrich klammert.'),
         jetzt_du(*JETZT_SIM),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
# −4² = −16; 2·(−3)² = 18 (falsch −18, 36); 10 − 2·(4+1) = 0 (falsch 40, 3); (2+8)/2 = 5 (falsch 6, 10).
CLIP = 'kontrolle-termwert'
clip('kontrolle-termwert', 'Terme lesen: Kontrollfragen zum Termwert',
     'Fünf Fragen: Minus vor einer Potenz, eine negative Zahl einsetzen, Klammer vor Punkt vor Strich, der Bruchstrich als Klammer '
     'und wann −x² und (−x)² gleich sind.',
     ['Termwert', 'einsetzen', 'Potenz vor Vorzeichen', 'Bruchstrich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Potenz vor Vorzeichen: zuerst vier im Quadrat, das ist sechzehn. Dann das Minus davor: minus sechzehn.',
            f(r'-4^2 = -(4^2)', 280, 56, ein=1.0),
            f(r'= \fc{-16}', 390, 56, ein='@Dann')),
         sz('Frage 2',
            'Die negative Zahl kommt in eine Klammer. Minus drei im Quadrat ist plus neun, mal zwei gibt achtzehn.',
            f(r'2 \cdot (-3)^2', 280, 56, ein=1.0),
            f(r'= 2 \cdot \fc{9}', 390, 56, ein='@Quadrat'),
            f(r'= \fc{18}', 500, 56, ein='@gibt')),
         sz('Frage 3',
            'Zuerst die Klammer: vier plus eins ist fünf. Dann der Punkt: zwei mal fünf ist zehn. Zuletzt der Strich: zehn minus zehn ist null.',
            f(r'10 - 2 \cdot (4 + 1)', 280, 56, ein=1.0),
            f(r'= 10 - 2 \cdot \fc{5}', 390, 56, ein='@Klammer'),
            f(r'= 10 - \fc{10}', 500, 56, ein='@Punkt'),
            f(r'= \fc{0}', 610, 56, ein='@Strich')),
         sz('Frage 4',
            'Der Bruchstrich klammert den Zähler: zuerst zwei plus acht, das ist zehn. Dann geteilt durch zwei: fünf.',
            f(r'\dfrac{2 + 8}{2} = \dfrac{\fc{10}}{2}', 320, 56, ein=1.0),
            f(r'= \fc{5}', 470, 56, ein='@Dann')),
         sz('Frage 5',
            'Minus x Quadrat ist nie positiv, Klammer minus x im Quadrat ist nie negativ. Gleich sind beide nur, wenn beide null sind: bei x gleich null.',
            f(r'\fa{-x^2} \le 0 \qquad \fb{(-x)^2} \ge 0', 300, 54, ein=1.0),
            f(r'x = 0: \quad \fa{0} = \fb{0}', 420, 54, ein='@Gleich'),
            graf(WZS, strahl() + laeufer('−x²', -4, 1, True, 1.2, 2.6, '−4')
                 + laeufer('(−x)²', 4, 2, False, 1.2, 2.6, '4')
                 + [T(0, 8.5, 'zum Beispiel x = 2', 5, 32, ein=1.2)], ein=1.2)),
         MERKE('Zum Mitnehmen: Beim Einsetzen die Klammer nicht vergessen. Und bei jedem Minus fragen: Gehört es zur Basis oder steht es davor?',
               'Einsetzen: Klammer um negative Zahlen|Gehört das Minus zur Basis —|oder steht es davor?'),
     ], [
         wahl('Frage 1', '−4², ohne Klammer: Welchen Wert hat der Term?', ['−16', '16', '−8'], 0,
              {0: 'Ja.', 1: 'Das wäre (−4)². Ohne Klammer: Was kommt zuerst, die Potenz oder das Vorzeichen?', 2: '4² heisst 4 · 4, nicht 4 · 2.'},
              sprich='Minus vier hoch zwei, ohne Klammer: Welchen Wert hat der Term?',
              rueck_sprich={1: 'Das wäre Klammer minus vier, im Quadrat. Ohne Klammer: Was kommt zuerst, die Potenz oder das Vorzeichen?',
                            2: 'Vier hoch zwei heisst vier mal vier, nicht vier mal zwei.'}, k=1),
         wahl('Frage 2', 'T(x) = 2 · x² für x = −3: Welcher Wert?', ['18', '−18', '36'], 0,
              {0: 'Ja.', 1: 'Setz −3 in einer Klammer ein: (−3)² ist positiv.', 2: 'Das ist (2 · (−3))². Was kommt zuerst: Potenz oder Punkt?'},
              sprich='T von x gleich zwei mal x Quadrat, für x gleich minus drei: Welcher Wert?',
              rueck_sprich={1: 'Setz minus drei in einer Klammer ein. Minus drei im Quadrat ist positiv.',
                            2: 'Das ist Klammer zwei mal minus drei, im Quadrat. Was kommt zuerst: Potenz oder Punkt?'}),
         wahl('Frage 3', '10 − 2 · (x + 1) für x = 4: Wie gross ist der Wert?', ['0', '40', '3'], 0,
              {0: 'Ja.', 1: 'Das ist (10 − 2) · 5. Punkt vor Strich: Was gehört zum Produkt?', 2: 'Du hast die Klammer übergangen. Was kommt vor dem Punkt?'},
              sprich='Zehn minus zwei mal Klammer x plus eins, für x gleich vier: Wie gross ist der Wert?',
              rueck_sprich={1: 'Das ist Klammer zehn minus zwei, mal fünf. Punkt vor Strich: Was gehört zum Produkt?',
                            2: 'Du hast die Klammer übergangen. Was kommt vor dem Punkt?'}),
         wahl('Frage 4', 'Bruch mit Zähler x + 8 und Nenner 2, für x = 2: Welcher Wert?', ['5', '6', '10'], 0,
              {0: 'Ja.', 1: 'Das ist 2 + 8 : 2. Der Bruchstrich klammert den ganzen Zähler.', 2: 'Das ist erst der Zähler. Was macht der Bruchstrich damit?'},
              sprich='Ein Bruch mit dem Zähler x plus acht und dem Nenner zwei, für x gleich zwei: Welcher Wert?',
              rueck_sprich={1: 'Das ist zwei plus acht durch zwei. Der Bruchstrich klammert den ganzen Zähler.',
                            2: 'Das ist erst der Zähler. Was macht der Bruchstrich damit?'}),
         wahl('Frage 5', 'Für welche x haben −x² und (−x)² denselben Wert?', ['nur für x = 0', 'für jedes x', 'für kein x'], 0,
              {0: 'Ja.', 1: 'Probier x = 1: −1 und 1. Wann sind beide gleich?', 2: 'Probier x = 0: Was geben beide Terme?'},
              sprich='Für welche x haben minus x Quadrat und Klammer minus x, im Quadrat, denselben Wert?',
              rueck_sprich={1: 'Probier x gleich eins: minus eins und eins. Wann sind beide gleich?',
                            2: 'Probier x gleich null. Was geben beide Terme?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung «Distributivgesetz: Produkt wird Summe»
# a = 3, b = 4, c = 2 wie der Start des Flächenmodells der Themenseite: 3·(4+2) = 3·4 + 3·2 = 12 + 6 = 18.
WR = geo(-1.5, -4.0, 10)
LUECKE = 1.0


def rechteck(a, b, c, t0=None, t1=None, dx=LUECKE, zurueck=False, innen=None):
    """Rechteck a hoch, b + c breit; die orange Teilfläche rückt zwischen t0 und t1 um dx weg (oder zurück)."""
    von, nach = (dx, 0) if zurueck else (0, dx)
    bw = lambda feld, w0, w1: None if t0 is None else [[t0, {}], [t1, {feld: w1}]]
    P = lambda d: [list(p) for p in re4(b + d, 0, b + c + d, a)]
    fg = [V(re4(0, 0, b, a), 1, 0.16), T(-0.5, a / 2 - 0.15, str(a), 5, 40), T(b / 2, a + 0.3, str(b), 1, 40),
          mit(V(re4(b + von, 0, b + c + von, a), 2, 0.16), bewegung=bw('punkte', None, P(nach))),
          mit(T(b + c / 2 + von, a + 0.3, str(c), 2, 40), bewegung=bw('bei', None, [b + c / 2 + nach, a + 0.3]))]
    if innen:
        fg += [T(b / 2, a / 2 - 0.15, '%d · %d' % (a, b), 1, 38, ein=innen),
               mit(T(b + c / 2 + (von if zurueck or t0 is None else nach), a / 2 - 0.15, '%d · %d' % (a, c), 2, 38, ein=innen),
                   bewegung=None if not zurueck or t0 is None else [[t0, {}], [t1, {'bei': [b + c / 2 + nach, a / 2 - 0.15]}]])]
    return fg


CLIP = 'einfuehrung-rechengesetze'
clip('einfuehrung-rechengesetze', 'Terme lesen: Rechengesetze und das Distributivgesetz',
     'Kommutativ- und Assoziativgesetz gelten nur für Addition und Multiplikation. Das Distributivgesetz am Rechteck: '
     'Aus dem Produkt 3 · (4 + 2) wird die Summe 3 · 4 + 3 · 2 — ausmultiplizieren und ausklammern. Dazu das Minus vor der Klammer.',
     ['Kommutativgesetz', 'Assoziativgesetz', 'Distributivgesetz', 'ausmultiplizieren', 'ausklammern', 'Flächenmodell'], [
         sz('Vertauschen und umklammern',
            'Beim Addieren und beim Multiplizieren darfst du vertauschen: Das ist das Kommutativgesetz. Und du darfst Klammern versetzen: '
            'Das ist das Assoziativgesetz. Beim Subtrahieren und beim Dividieren gilt beides nicht. '
            'Sieben minus zwei ist fünf, zwei minus sieben ist minus fünf.',
            titel('Drei Rechengesetze', 250, 78),
            f(r'a + b = b + a \qquad a \cdot b = b \cdot a', 390, 50, ein='@vertauschen'),
            f(r'(a + b) + c = a + (b + c)', 500, 50, ein='@Klammern'),
            n('nur für Addition und Multiplikation', 610, 'blau', 42, ein='@Subtrahieren'),
            f(r'\fd{7 - 2 \neq 2 - 7}', 720, 52, ein='@nicht>')),
         sz('Ein Rechteck, zwei Rechnungen',
            'Das dritte Gesetz verbindet mal und plus. Ein Rechteck mit der Höhe drei und der Breite vier plus zwei. '
            'Seine Fläche ist ein Produkt: drei mal Klammer vier plus zwei. Jetzt trennt ein Schnitt die beiden Teile. '
            'Dieselbe Fläche ist jetzt eine Summe: drei mal vier, plus drei mal zwei. Beide Male achtzehn.',
            f(r'3 \cdot (\fa{4} + \fb{2})', 280, 56, ein='@Fläche'),
            n('ein Produkt', 370, 'blau', 42, ein='@Produkt'),
            f(r'= 3 \cdot \fa{4} + 3 \cdot \fb{2}', 500, 56, ein='@Dieselbe'),
            n('eine Summe', 590, 'blau', 42, ein='@Summe'),
            f(r'= 12 + 6 = \fc{18}', 720, 56, ein='@Beide#2'),
            graf(WR, rechteck(3, 4, 2, '@trennt', '@Teile>', innen='@Dieselbe'), ein='@Rechteck')),
         sz('Hin und zurück',
            'Dieses Gesetz heisst Distributivgesetz, und es gilt in beide Richtungen. Von links nach rechts multiplizierst du aus: '
            'Aus dem Produkt wird eine Summe. Von rechts nach links klammerst du aus: Die Teile rücken zusammen, aus der Summe wird ein Produkt. '
            'Zum Beispiel sechs x plus fünfzehn: Beide Glieder enthalten den Faktor drei. Er kommt vor die Klammer.',
            f(r'a \cdot (b + c) = a \cdot b + a \cdot c', 280, 52, ein=0.5),
            n('→ ausmultiplizieren:|Produkt wird Summe', 410, 'blau', 44, ein='@multiplizierst'),
            n('← ausklammern:|Summe wird Produkt', 580, 'blau', 44, ein='@klammerst'),
            f(r'6x + 15', 730, 50, ein='@Beispiel') | {'aus': '@Glieder+0.3'},
            f(r'6x + 15 = 3 \cdot 2x + 3 \cdot 5', 730, 50, ein='@Glieder'),
            f(r'= \fc{3 \cdot (2x + 5)}', 830, 50, ein='@kommt'),
            graf(WR, rechteck(3, 4, 2, '@rücken', '@zusammen>', zurueck=True, innen=0.05))),
         sz('Minus vor der Klammer',
            'Steht ein Minus vor der Klammer, multiplizierst du mit minus eins. Jedes Glied in der Klammer wechselt das Vorzeichen: '
            'Aus sieben minus Klammer x minus zwei wird sieben minus x plus zwei, also neun minus x.',
            titel('Minus vor der Klammer', 250, 72),
            f(r'7 - (x - 2)', 400, 56, ein='@Aus'),
            f(r'= 7 - x + 2', 510, 56, ein='@wird'),
            f(r'= \fc{9 - x}', 620, 56, ein='@also'),
            n('Jedes Vorzeichen in der Klammer dreht.', 740, 'blau', 42, ein='@Jedes')),
         MERKE('Zum Mitnehmen: Vertauschen und umklammern nur bei plus und mal. Das Distributivgesetz macht aus einem Produkt eine Summe '
               'und umgekehrt. Ein Minus vor der Klammer dreht jedes Vorzeichen.',
               'vertauschen, umklammern: nur bei + und ·|@a \\cdot (b + c) = a \\cdot b + a \\cdot c@|Minus vor der Klammer dreht jedes Vorzeichen'),
         jetzt_du(*JETZT_SIM),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
# 3·(x+4) = 3x + 12; 10x + 15 = 5·(2x+3); 8 − (x − 3) = 11 − x; Bild 2 hoch, 5 und 3 breit: 2·5 + 2·3 = 16.
CLIP = 'kontrolle-rechengesetze'
clip('kontrolle-rechengesetze', 'Terme lesen: Kontrollfragen zu den Rechengesetzen',
     'Fünf Fragen: ausmultiplizieren, ausklammern, Minus vor der Klammer, wo das Kommutativgesetz nicht gilt, und die Fläche eines '
     'geteilten Rechtecks als Summe.',
     ['Distributivgesetz', 'ausmultiplizieren', 'ausklammern', 'Kommutativgesetz', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Faktor drei multipliziert jedes Glied der Klammer: drei mal x und drei mal vier. Das gibt drei x plus zwölf.',
            f(r'3 \cdot (\fa{x} + \fb{4})', 280, 56, ein=1.0),
            f(r'= 3 \cdot \fa{x} + 3 \cdot \fb{4}', 390, 56, ein='@jedes'),
            f(r'= \fc{3x + 12}', 500, 56, ein='@Das')),
         sz('Frage 2',
            'Der grösste gemeinsame Teiler von zehn und fünfzehn ist fünf. In der Klammer bleibt zwei x plus drei. '
            'Die Probe: ausmultiplizieren gibt wieder zehn x plus fünfzehn.',
            f(r'10x + 15', 280, 56, ein=1.0),
            f(r'= 5 \cdot \fa{2x} + 5 \cdot \fb{3}', 390, 56, ein='@Teiler'),
            f(r'= \fc{5 \cdot (2x + 3)}', 500, 56, ein='@bleibt')),
         sz('Frage 3',
            'Das Minus vor der Klammer dreht beide Vorzeichen: acht minus x plus drei. Zusammengefasst: elf minus x.',
            f(r'8 - (x - 3)', 280, 56, ein=1.0),
            f(r'= 8 - x + 3', 390, 56, ein='@dreht'),
            f(r'= \fc{11 - x}', 500, 56, ein='@Zusammengefasst')),
         sz('Frage 4',
            'Bei der Subtraktion darfst du nicht vertauschen. x minus fünf und fünf minus x sind Gegenzahlen. '
            'Mit x gleich eins: minus vier und plus vier.',
            f(r'\fa{x - 5} \qquad \fb{5 - x}', 300, 58, ein=1.0),
            n('Subtraktion: nicht vertauschen', 420, 'blau', 44, ein='@nicht'),
            f(r'x = 1: \quad \fa{-4} \neq \fb{4}', 540, 52, ein='@Mit')),
         sz('Frage 5',
            'Die Höhe zwei gehört zu beiden Teilflächen: zwei mal fünf, plus zwei mal drei. Das ist zehn plus sechs, also sechzehn. '
            'Als Produkt: zwei mal Klammer fünf plus drei.',
            f(r'2 \cdot \fa{5} + 2 \cdot \fb{3}', 280, 56, ein=1.0),
            f(r'= 10 + 6 = \fc{16}', 390, 56, ein='@Das'),
            f(r'= 2 \cdot (\fa{5} + \fb{3})', 500, 56, ein='@Als#2'),
            graf(geo(-1.5, -4.5, 11), rechteck(2, 5, 3))),
         MERKE('Zum Mitnehmen: Der Faktor vor der Klammer gilt für jedes Glied. Nach dem Ausklammern zeigt die Probe durch Ausmultiplizieren, ob alles stimmt.',
               'Der Faktor gilt für jedes Glied.|Ausklammern prüfen:|wieder ausmultiplizieren'),
     ], [
         wahl('Frage 1', '3 · (x + 4): Was gibt Ausmultiplizieren?', ['3x + 12', '3x + 4', 'x + 12'], 0,
              {0: 'Ja.', 1: 'Der Faktor 3 gilt für jedes Glied der Klammer, auch für die 4.', 2: 'Der Faktor 3 gilt für jedes Glied der Klammer, auch für x.'},
              sprich='Drei mal Klammer x plus vier: Was gibt Ausmultiplizieren?',
              rueck_sprich={1: 'Der Faktor drei gilt für jedes Glied der Klammer, auch für die Vier.',
                            2: 'Der Faktor drei gilt für jedes Glied der Klammer, auch für x.'}),
         wahl('Frage 2', 'Ausklammern bei 10x + 15: Welches Produkt stimmt?', ['5 · (2x + 3)', '5 · (2x + 15)', '10 · (x + 5)'], 0,
              {0: 'Ja.', 1: 'Mach die Probe: 5 · 15 ist 75, nicht 15.', 2: 'Mach die Probe: 10 · 5 ist 50, nicht 15.'},
              sprich='Ausklammern bei zehn x plus fünfzehn: Welches Produkt stimmt?',
              rueck_sprich={1: 'Mach die Probe: fünf mal fünfzehn ist fünfundsiebzig, nicht fünfzehn.',
                            2: 'Mach die Probe: zehn mal fünf ist fünfzig, nicht fünfzehn.'}),
         wahl('Frage 3', '8 − (x − 3): Was ergibt die aufgelöste Klammer?', ['11 − x', '5 − x', '11 + x'], 0,
              {0: 'Ja.', 1: 'Das Minus vor der Klammer dreht auch das Vorzeichen der 3.', 2: 'Das Minus vor der Klammer gilt auch für x.'},
              sprich='Acht minus Klammer x minus drei: Was ergibt die aufgelöste Klammer?',
              rueck_sprich={1: 'Das Minus vor der Klammer dreht auch das Vorzeichen der Drei.',
                            2: 'Das Minus vor der Klammer gilt auch für x.'}),
         wahl('Frage 4', 'Welche Umformung ist falsch?', ['x − 5 = 5 − x', 'x + 5 = 5 + x', 'x · 5 = 5 · x'], 0,
              {0: 'Ja.', 1: 'Das ist das Kommutativgesetz der Addition. Bei welcher Operation gilt es nicht?',
               2: 'Das ist das Kommutativgesetz der Multiplikation. Bei welcher Operation gilt es nicht?'},
              sprich='Welche Umformung ist falsch?',
              rueck_sprich={1: 'Das ist das Kommutativgesetz der Addition. Bei welcher Operation gilt es nicht?',
                            2: 'Das ist das Kommutativgesetz der Multiplikation. Bei welcher Operation gilt es nicht?'}),
         wahl('Frage 5', 'Im Bild: Höhe 2, Breiten 5 und 3. Welcher Term gibt die ganze Fläche?', ['2 · 5 + 2 · 3', '2 · 5 + 3', '2 + 5 · 3'], 0,
              {0: 'Ja.', 1: 'Auch die orange Teilfläche hat die Höhe 2.', 2: 'Jede Teilfläche ist Höhe mal Breite. Wie hoch sind beide?'},
              sprich='Im Bild: Höhe zwei, Breiten fünf und drei. Welcher Term gibt die ganze Fläche?',
              rueck_sprich={1: 'Auch die orange Teilfläche hat die Höhe zwei.',
                            2: 'Jede Teilfläche ist Höhe mal Breite. Wie hoch sind beide?'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
