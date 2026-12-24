"""Erzeugt die zehn Drehbücher des Leitprogramms Zehnerpotenzen und Quadratwurzeln (GF 1.4, 24.12.2026).

  python3 scripts/lp/zehnerpotenzen-quadratwurzeln/clips.py

Clips `g1-4-lp-*`, Reihe «Zehnerpotenzen und Quadratwurzeln», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern.
Die Ankermaschine (_anker, _aufloesen) ist unverändert aus scripts/lp/lineare-gleichungen/clips.py.

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Aufbau: Formeln links (x 150), ein Bild rechts (x 1010, y 175, 760 × 760) ohne Achsen und ohne Raster, aus
`figuren` (Vieleck, Strecke, Text, Kreis) mit `bewegung`: der wandernde Dezimalpunkt, Faktor-Kacheln, das
wachsende Quadrat, der Zeiger auf dem Zahlenstrahl, das zerlegte Quadrat. Kapitel 5 kommt ohne Bild aus.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Basis, Mantisse, erste Potenz, Seite       \\fa{…}
  2 orange = Exponent, zweite Potenz, Teilquadrat       \\fb{…}
  3 grün   = Ergebnis, Ziel                             \\fc{…}
  4 rot    = Fehler                                     \\fd{…}
  5 Tinte  = neutral

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — in den Frage-Szenen
erscheint alles ab 1.0 s (nach der Antwort); die Frage-Szenen tragen kein Bild.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g1-4-lp-'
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


def f(t, y, g=52, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def op(t, y, ein, g=46, falsch=False):
    """Die Umformung rechts neben der Zeile, orange (wie im Heft); rot, wenn sie keine Äquivalenzumformung ist."""
    return f((r'\fd{\mid ' if falsch else r'\fb{\mid ') + t + '}', y, g, ein, OX)


def n(t, y, farbe='blau', g=44, ein=2.4):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)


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




def r3(p):
    return [round(p[0], 3), round(p[1], 3)]


def geo(x0, y0, span):
    return dict(xbereich=[x0, x0 + span], ybereich=[y0, y0 + span], achsen=False, raster=False)


def V(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def S(a, b, farbe=5, gest=False, dicke=4, **kw):
    d = dict(art='strecke', von=r3(a), bis=r3(b), farbe=farbe, dicke=dicke, **kw)
    if gest:
        d['gestrichelt'] = True
    return d


def T(x, y, text, farbe=5, anker='middle', g=30, kursiv=False, **kw):
    return dict(art='text', bei=[round(x, 3), round(y, 3)], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def K(m, r, farbe=5, fu=1, **kw):
    return dict(art='kreis', m=r3(m), r=r, farbe=farbe, fuellung=fu, **kw)


def mit(fg, **kw):
    d = dict(fg)
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def graf(W, figuren=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=[], geraden=[], punkte=[], figuren=list(figuren), pfeile=False, **W)
    g.update(kw)
    return g


def qu(x, y, s):
    return [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]


def kachel(x, y, farbe, text='a', nach=None, t0=None, t1=None, **kw):
    """Eine Faktor-Kachel (Seite 0.9) mit Buchstabe; mit nach=(x1, y1) fährt sie zwischen t0 und t1 dorthin."""
    v = V(qu(x, y, 0.9), farbe, 0.18, **kw)
    t = T(x + 0.45, y + 0.3, text, 5, g=34, kursiv=True, **kw)
    if nach:
        v['bewegung'] = [[t0, {}], [t1, {'punkte': [r3(p) for p in qu(nach[0], nach[1], 0.9)]}]]
        t['bewegung'] = [[t0, {}], [t1, {'bei': [round(nach[0] + 0.45, 3), round(nach[1] + 0.3, 3)]}]]
    return [v, t]


def jetzt_du(sim):
    if sim == 'umformer':
        return sz('Jetzt du', 'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.',
                  titel('Jetzt du', 280, 86),
                  n('Löse die Aufgaben|im Umformer unter dem Clip.', 430, 'blau', 50, ein=0.6))
    return sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


FOLGE = {'zehnerpotenzen': 1, 'kontrolle-zehnerpotenzen': 2, 'potenzgesetze': 3, 'kontrolle-potenzgesetze': 4,
         'wurzel': 5, 'kontrolle-wurzel': 6, 'wurzelgesetze': 7, 'kontrolle-wurzelgesetze': 8,
         'hierarchie': 9, 'kontrolle-hierarchie': 10}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        # Gleicher Name und gleicher Text: die gemessene Dauer bleibt. Gleicher Name, neuer Text: die alte Dauer bleibt
        # vorerst auch — build-clip-ton.py --szenen braucht sie, um das alte Stück aus der Spur zu schneiden, und trägt
        # danach die neue ein (24.12.2026). Eine Szene mit neuem Namen hat keine Dauer: dann den ganzen Clip vertonen.
        alt_sz = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alt_sz}
        nach_name = {q['name']: q.get('dauer') for q in alt_sz}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher'])) or nach_name.get(q['name'])
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Arithmetik · Potenzen',
         'fach': 'Grundlagenfach', 'lerngebiet': '1 · Arithmetik/Algebra',
         'lektion': ['g1-4'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Zehnerpotenzen und Quadratwurzeln', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms zehnerpotenzen-quadratwurzeln; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))
W = geo(0, 0, 10)


def ziffern(zs, x0=3, y=4.7, farben=None, **kw):
    """Ziffern nebeneinander im Abstand 1 (Mitte der ersten bei x0)."""
    return [T(x0 + i, y, z, (farben or {}).get(i, 5), g=92, **kw) for i, z in enumerate(zs)]


def punkt(x, y=4.78, **kw):
    return K((x, y), 0.11, 2, 1, **kw)


def huepfer(x0, schritte, zeiten, y=4.78):
    """Stützpunkte für den Dezimalpunkt: von x0 aus je Zeitpaar eine Stelle weiter (schritte = +1 oder −1)."""
    st, x = [], x0
    for (ta, tb) in zeiten:
        st.append([ta, {}] if not st else [ta, {'m': r3((x, y))}])
        x += schritte
        st.append([tb, {'m': r3((x, y))}])
    return st


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# 46 000 = 4.6 · 10^4 und 0.0023 = 2.3 · 10^-3 (Tabelle der Themenseite, Abschnitt Wissenschaftliche Notation).
CLIP = 'zehnerpotenzen'
clip('zehnerpotenzen', 'Zehnerpotenzen: der Punkt wandert',
     'Zehnerpotenzen mit positiven und negativen Exponenten, die wissenschaftliche Notation an 46 000 und 0.0023 — '
     'der Dezimalpunkt wandert, der Exponent zählt die Stellen — und wie man zwei solche Zahlen vergleicht.',
     ['Zehnerpotenz', 'wissenschaftliche Notation', 'Mantisse', 'negativer Exponent'], [
         sz('Zehnerpotenzen',
            'Eine Zehnerpotenz ist eine Potenz mit der Basis zehn. Der Exponent zählt die Faktoren: Zehn hoch drei ist '
            'zehn mal zehn mal zehn, also tausend. Mit jedem Schritt nach unten wird durch zehn geteilt. So kommst du über '
            'zehn hoch null gleich eins zu den negativen Exponenten: Zehn hoch minus eins ist ein Zehntel.',
            titel('Zehnerpotenzen', 250, 76),
            f(r'10^{\fb{3}} = 10 \cdot 10 \cdot 10 = 1000', 380, 52, ein='@Exponent'),
            f(r'10^{\fb{2}} = 100', 470, 52, ein='@Schritt'),
            f(r'10^{\fb{1}} = 10', 550, 52, ein='@Schritt+0.8'),
            f(r'10^{\fb{0}} = 1', 630, 52, ein='@kommst'),
            f(r'10^{\fb{-1}} = \dfrac{1}{10} = 0.1', 730, 52, ein='@negativen'),
            n('je Schritt: @: 10@', 480, 'orange', 44, ein='@geteilt') | dict(x=620)),
         sz('Grosse Zahl',
            'Sechsundvierzigtausend in wissenschaftlicher Notation: Der Dezimalpunkt wandert nach links, bis genau eine '
            'Ziffer vor ihm steht. Das sind vier Stellen. Die Mantisse ist vier Komma sechs, der Exponent ist vier.',
            f(r'46\,000', 300, 60, ein=0.4),
            f(r'= \fa{4.6} \cdot 10^{\fb{4}}', 400, 60, ein='@Mantisse'),
            n('Mantisse @a@: @1 \\leq |a| \\lt 10@', 540, 'blau', 44, ein='@Mantisse+1.5'),
            graf(W, ziffern('46000', farben={0: 1, 1: 1}) + [
                punkt(7.5, bewegung=huepfer(7.5, -1, [('@wandert', '@wandert+0.6'), ('@wandert+0.9', '@wandert+1.5'),
                                                     ('@wandert+1.8', '@wandert+2.4'), ('@wandert+2.7', '@wandert+3.3')])),
                mit(S((3.5, 3.9), (7.5, 3.9), 2, dicke=3), ein='@Stellen'),
                mit(T(5.5, 3.2, '4 Stellen nach links', 2, g=34), ein='@Stellen')], ein=0.3)),
         sz('Kleine Zahl',
            'Bei null Komma null null zwei drei wandert der Punkt nach rechts, hinter die erste Ziffer, die nicht null ist. '
            'Das sind drei Stellen. Die Zahl ist kleiner als eins, darum ist der Exponent negativ: zwei Komma drei mal '
            'zehn hoch minus drei.',
            f(r'0.0023', 300, 60, ein=0.4),
            f(r'= \fa{2.3} \cdot 10^{\fb{-3}}', 400, 60, ein='@darum+1.6'),
            n('Punkt nach rechts:|Exponent negativ', 540, 'orange', 44, ein='@darum'),
            graf(W, ziffern('00023', farben={3: 1, 4: 1}) + [
                punkt(3.5, bewegung=huepfer(3.5, 1, [('@wandert', '@wandert+0.6'), ('@wandert+0.9', '@wandert+1.5'),
                                                    ('@wandert+1.8', '@wandert+2.4')])),
                mit(S((3.5, 3.9), (6.5, 3.9), 2, dicke=3), ein='@Stellen'),
                mit(T(5, 3.2, '3 Stellen nach rechts', 2, g=34), ein='@Stellen')], ein=0.3)),
         sz('Klein, nicht negativ',
            'Achtung: Der negative Exponent macht die Zahl klein, nicht negativ. Zehn hoch minus drei ist ein Tausendstel, '
            'also null Komma null null eins.',
            f(r'10^{-3}', 300, 56, ein=0.4),
            f(r'\fd{10^{-3} \neq -1000}', 400, 56, ein='@nicht'),
            f(r'10^{-3} = \dfrac{1}{10^3} = \fc{0.001}', 540, 56, ein='@Tausendstel')),
         sz('Vergleichen',
            'Welche Zahl ist grösser? Beide Zahlen sind positiv und normiert. Dann entscheidet zuerst der Exponent, erst bei '
            'gleichem Exponenten die Mantisse. '
            'Fünf ist grösser als vier, also ist die erste Zahl grösser, obwohl ihre Mantisse kleiner ist.',
            f(r'\fa{3.1} \cdot 10^{\fb{5}} \qquad \fa{9.8} \cdot 10^{\fb{4}}', 320, 56, ein=0.4),
            f(r'310\,000 \;\gt\; 98\,000', 440, 56, ein='@also'),
            n('positiv und normiert:|zuerst der Exponent,|dann die Mantisse', 570, 'blau', 44, ein='@positiv')),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-zehnerpotenzen'
clip('kontrolle-zehnerpotenzen', 'Zehnerpotenzen: Kontrollfragen',
     'Fünf Fragen: negativer Exponent, wissenschaftliche Notation einer grossen und einer kleinen Zahl, zurück zur '
     'Dezimalzahl und Vergleichen.',
     ['Zehnerpotenz', 'wissenschaftliche Notation', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zehn hoch minus zwei ist eins durch zehn hoch zwei, also ein Hundertstel. Die Zahl ist klein, aber positiv.',
            f(r'10^{-2} = \dfrac{1}{10^2} = \dfrac{1}{100} = \fc{0.01}', 320, 56, ein=1.0)),
         sz('Frage 2',
            'Der Punkt wandert hinter die Acht, das sind vier Stellen nach links. Also acht Komma drei mal zehn hoch vier.',
            f(r'83\,000', 300, 60, ein=1.0),
            f(r'= \fa{8.3} \cdot 10^{\fb{4}}', 400, 60, ein='@Also')),
         sz('Frage 3',
            'Der Punkt wandert hinter die Fünf, das sind vier Stellen nach rechts. Der Exponent ist darum minus vier.',
            f(r'0.000\,56', 300, 60, ein=1.0),
            f(r'= \fa{5.6} \cdot 10^{\fb{-4}}', 400, 60, ein='@Exponent')),
         sz('Frage 4',
            'Zehn hoch drei heisst: Der Punkt wandert drei Stellen nach rechts. Aus zwei Komma neun wird '
            'zweitausendneunhundert.',
            f(r'\fa{2.9} \cdot 10^{\fb{3}} = 2.9 \cdot 1000', 300, 56, ein=1.0),
            f(r'= \fc{2900}', 400, 60, ein='@Aus')),
         sz('Frage 5',
            'Zuerst die Exponenten: Minus drei ist der grösste. Also ist eins Komma eins mal zehn hoch minus drei die '
            'grösste Zahl, trotz der kleinsten Mantisse.',
            f(r'8.9 \cdot 10^{\fb{-5}} \;\lt\; 3.2 \cdot 10^{\fb{-4}} \;\lt\; \fc{1.1 \cdot 10^{-3}}', 320, 50, ein=1.0),
            f(r'0.000\,089 \;\lt\; 0.000\,32 \;\lt\; 0.0011', 440, 50, ein='@trotz-1.5')),
         MERKE('Zum Mitnehmen: In der wissenschaftlichen Notation steht genau eine Ziffer vor dem Punkt, und sie ist nicht '
               'null. Der Exponent zählt die Stellen, um die der Punkt wandert. Ein negativer Exponent macht die Zahl klein, '
               'nicht negativ.',
               '@a \\cdot 10^n@ mit @1 \\leq |a| \\lt 10@|Exponent = Anzahl Stellen|negativer Exponent: kleine Zahl'),
     ], [
         wahl('Frage 1', 'Wie gross ist 10⁻²?',
              ['0.01', '−100', '−20'], 0,
              {0: 'Ja.',
               1: 'Der negative Exponent macht die Zahl nicht negativ. 10⁻² heisst 1 durch 10².',
               2: 'Der Exponent ist kein Faktor. 10⁻² heisst 1 durch 10².'},
              sprich='Wie gross ist zehn hoch minus zwei?',
              rueck_sprich={1: 'Der negative Exponent macht die Zahl nicht negativ. Zehn hoch minus zwei heisst eins durch zehn hoch zwei.',
                            2: 'Der Exponent ist kein Faktor. Zehn hoch minus zwei heisst eins durch zehn hoch zwei.'}),
         wahl('Frage 2', '83 000 in wissenschaftlicher Notation?',
              ['8.3 · 10⁴', '83 · 10³', '8.3 · 10³'], 0,
              {0: 'Ja.',
               1: 'Der Wert stimmt, aber die Mantisse 83 liegt nicht zwischen 1 und 10.',
               2: 'Zähl die Stellen, um die der Punkt wandert, bis er hinter der 8 steht.'},
              sprich='Dreiundachtzigtausend in wissenschaftlicher Notation?',
              rueck_sprich={1: 'Der Wert stimmt, aber die Mantisse dreiundachtzig liegt nicht zwischen eins und zehn.',
                            2: 'Zähl die Stellen, um die der Punkt wandert, bis er hinter der Acht steht.'}),
         wahl('Frage 3', 'Die Zahl 0.000 56 in wissenschaftlicher Notation?',
              ['5.6 · 10⁻⁴', '5.6 · 10⁻³', '5.6 · 10⁴'], 0,
              {0: 'Ja.',
               1: 'Zähl nicht die Nullen, sondern die Stellen, um die der Punkt wandert.',
               2: 'Die Zahl ist kleiner als 1. Welches Vorzeichen hat dann der Exponent?'},
              sprich='Die Zahl null Komma null null null fünf sechs in wissenschaftlicher Notation?',
              rueck_sprich={2: 'Die Zahl ist kleiner als eins. Welches Vorzeichen hat dann der Exponent?'}),
         wahl('Frage 4', 'Welche Dezimalzahl ist 2.9 · 10³?',
              ['2900', '29 000', '0.0029'], 0,
              {0: 'Ja.',
               1: 'Der Punkt wandert um 3 Stellen, nicht um 4.',
               2: 'Der Exponent ist positiv: Die Zahl wird grösser.'},
              sprich='Welche Dezimalzahl ist zwei Komma neun mal zehn hoch drei?',
              rueck_sprich={1: 'Der Punkt wandert um drei Stellen, nicht um vier.'}),
         wahl('Frage 5', 'Am grössten ist welche Zahl?',
              ['1.1 · 10⁻³', '8.9 · 10⁻⁵', '3.2 · 10⁻⁴'], 0,
              {0: 'Ja.',
               1: 'Die Mantisse ist am grössten. Bei positiven, normierten Zahlen entscheidet aber zuerst der Exponent.',
               2: 'Alle drei Zahlen sind positiv und normiert. Vergleich zuerst die Exponenten: Welcher ist am grössten?'},
              sprich='Am grössten ist welche Zahl?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Kacheln: Seite 0.9, Abstand 1.0. (2.4 · 10^3) · (8 · 10^9) = 1.92 · 10^13 ist das Beispiel der Themenseite.
CLIP = 'potenzgesetze'
BL = [0.3 + i for i in range(3)]              # drei blaue Kacheln
OR0 = [4.6 + i for i in range(4)]             # vier orange, zuerst mit Lücke
OR1 = [3.3 + i for i in range(4)]             # … dann angeschlossen
clip('potenzgesetze', 'Potenzgesetze: der Exponent zählt Faktoren',
     'Warum sich beim Multiplizieren gleicher Basen die Exponenten addieren und beim Dividieren subtrahieren, was '
     'daraus für den Exponenten null und negative Exponenten folgt, Potenz einer Potenz, gleiche Exponenten und das '
     'Rechnen in wissenschaftlicher Notation.',
     ['Potenzgesetze', 'Exponent', 'negativer Exponent', 'wissenschaftliche Notation'], [
         sz('Faktoren zählen',
            'Der Exponent zählt die Faktoren. A hoch drei sind drei Faktoren a, a hoch vier sind vier. Multiplizierst du '
            'beide, stehen sieben Faktoren nebeneinander. Bei gleicher Basis werden die Exponenten addiert.',
            f(r'\fa{a^3} \cdot \fb{a^4}', 300, 60, ein=0.4),
            f(r'= a^{\fa{3} + \fb{4}} = \fc{a^7}', 400, 60, ein='@sieben'),
            f(r'a^n \cdot a^m = a^{n+m}', 560, 56, ein='@gleicher'),
            graf(W, sum([kachel(x, 5, 1) for x in BL], [])
                 + sum([kachel(x0, 5, 2, nach=(x1, 5), t0='@Multiplizierst', t1='@Multiplizierst+1.4') for x0, x1 in zip(OR0, OR1)], [])
                 + [mit(T(3.9, 5.3, '·', 5, g=44), aus='@Multiplizierst'),
                    mit(T(3.75, 4.0, '7 Faktoren', 3, g=36), ein='@sieben')], ein=0.3)),
         sz('Kürzen',
            'Beim Dividieren wird gekürzt. Oben stehen fünf Faktoren, unten zwei. Zwei Paare fallen weg, oben bleiben drei. '
            'Bei gleicher Basis werden die Exponenten subtrahiert.',
            f(r'\dfrac{\fa{a^5}}{\fb{a^2}} = a^{\fa{5} - \fb{2}} = \fc{a^3}', 330, 60, ein='@bleiben'),
            f(r'\dfrac{a^n}{a^m} = a^{n-m} \quad (a \neq 0)', 520, 56, ein='@gleicher'),
            graf(W, sum([kachel(2.5 + i, 5.6, 1, aus='@Paare+1.0') for i in range(2)], [])
                 + sum([kachel(4.5 + i, 5.6, 1) for i in range(3)], [])
                 + sum([kachel(2.5 + i, 3.9, 2, aus='@Paare+1.0') for i in range(2)], [])
                 + [S((2.2, 5.2), (7.7, 5.2), 5, dicke=4), mit(T(5, 4.2, '1', 5, g=40), ein='@Paare+1.0')]
                 + [mit(S((2.5 + i, y), (3.4 + i, y + 0.9), 4, dicke=4), ein='@Paare', aus='@Paare+1.0') for i in range(2) for y in (5.6, 3.9)],
                 ein=0.3)),
         sz('Null und negativ',
            'Stehen oben und unten gleich viele Faktoren, fällt alles weg: A hoch null ist eins. Stehen unten mehr, bleibt '
            'der Rest im Nenner. Das schreibt man mit einem negativen Exponenten.',
            f(r'\dfrac{a^2}{a^2}', 300, 56, ein=0.4),
            f(r'= a^{2-2} = a^0 = \fc{1}', 300, 56, ein='@fällt', x=LX + 120),
            f(r'\dfrac{a^2}{a^5}', 480, 56, ein='@mehr'),
            f(r'= a^{2-5} = a^{-3} = \fc{\dfrac{1}{a^3}}', 480, 56, ein='@Rest', x=LX + 120),
            f(r'a^{-n} = \dfrac{1}{a^n} \quad (a \neq 0)', 680, 56, ein='@schreibt')),
         sz('Potenz einer Potenz',
            'A hoch zwei, das Ganze hoch drei: Das sind drei Reihen mit je zwei Faktoren, zusammen sechs. '
            'Hier werden die Exponenten multipliziert. Verwechsle das nicht mit dem ersten Gesetz.',
            f(r'\left(a^{\fa{2}}\right)^{\fb{3}}', 290, 60, ein=0.4),
            f(r'= a^{\fa{2} \cdot \fb{3}} = \fc{a^6}', 390, 60, ein='@zusammen'),
            f(r'(a^n)^m = a^{n \cdot m}', 510, 56, ein='@Hier'),
            f(r'a^2 \cdot a^3 = a^5 \ \fd{\neq a^6}', 650, 50, ein='@Verwechsle'),
            graf(W, sum([kachel(4 + i, 6.2 - r * 1.2, 1, ein=t) for r, t in enumerate(('@Reihen', '@Reihen+0.6', '@Reihen+1.2')) for i in range(2)], [])
                 + [mit(T(5, 2.6, '3 · 2 = 6 Faktoren', 3, g=36), ein='@zusammen')], ein=0.3)),
         sz('Gleiche Exponenten',
            'Und wenn nicht die Basen gleich sind, sondern die Exponenten? A hoch drei mal b hoch drei: drei Faktoren a, '
            'drei Faktoren b. Ordne sie zu Paaren. Das sind drei Paare a mal b, also a mal b, das Ganze hoch drei. '
            'Mit Zahlen: Zwei hoch zwei mal fünf hoch zwei ist zehn hoch zwei, also hundert.',
            f(r'\fa{a^3} \cdot \fb{b^3}', 290, 60, ein='@Faktoren'),
            f(r'= (\fa{a} \cdot \fb{b})^3', 390, 60, ein='@Ganze'),
            f(r'a^n \cdot b^n = (a \cdot b)^n', 520, 56, ein='@Ganze+1.6'),
            f(r'2^2 \cdot 5^2 = (2 \cdot 5)^2 = 10^2', 650, 50, ein='@Zahlen+1.0'),
            f(r'= \fc{100}', 740, 50, ein='@hundert'),
            graf(W, sum([kachel(0.8 + i, 6, 1, nach=(0.6 + 3.1 * i, 3.6), t0='@Ordne', t1='@Ordne+1.4') for i in range(3)], [])
                 + sum([kachel(4.6 + i, 6, 2, 'b', nach=(1.6 + 3.1 * i, 3.6), t0='@Ordne', t1='@Ordne+1.4') for i in range(3)], [])
                 + [mit(T(4.2, 6.3, '·', 5, g=44), aus='@Ordne'),
                    mit(T(5, 2.5, '3 Paare a · b', 3, g=36), ein='@Paare')], ein=0.3)),
         sz('Wissenschaftliche Notation',
            'So rechnest du mit Zahlen in wissenschaftlicher Notation: Mantissen für sich, Zehnerpotenzen für sich. '
            'Zwei Komma vier mal acht gibt neunzehn Komma zwei, und die Exponenten werden addiert. Zum Schluss normierst du: '
            'Die Mantisse wird zehnmal kleiner, der Exponent um eins grösser.',
            f(r'(\fa{2.4} \cdot 10^{\fb{3}}) \cdot (\fa{8} \cdot 10^{\fb{9}})', 300, 52, ein=0.4),
            f(r'= (\fa{2.4 \cdot 8}) \cdot 10^{\fb{3 + 9}}', 400, 52, ein='@Mantissen'),
            f(r'= 19.2 \cdot 10^{12}', 500, 52, ein='@gibt'),
            f(r'= \fc{1.92 \cdot 10^{13}}', 600, 56, ein='@normierst')),
         sz('Achtung',
            'Exponenten addieren und subtrahieren darfst du nur bei gleicher Basis. Und für eine Summe gibt es kein '
            'Potenzgesetz: Zwei hoch drei plus zwei hoch vier ist acht plus sechzehn, also vierundzwanzig.',
            n('Exponenten addieren, subtrahieren:|nur bei gleicher Basis', 290, 'blau', 44, ein=0.6),
            f(r'2^3 + 2^4', 460, 56, ein='@Summe'),
            f(r'= 8 + 16 = \fc{24}', 550, 56, ein='@acht'),
            f(r'\fd{2^3 + 2^4 \neq 2^7}', 670, 56, ein='@vierundzwanzig+0.8')),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-potenzgesetze'
clip('kontrolle-potenzgesetze', 'Potenzgesetze: Kontrollfragen',
     'Fünf Fragen: gleiche Basis multiplizieren, negativer Exponent, Potenz einer Potenz, Rechnen in wissenschaftlicher '
     'Notation und gleiche Exponenten.',
     ['Potenzgesetze', 'Exponent', 'Kontrollfragen'], [
         sz('Frage 1',
            'Gleiche Basis, also werden die Exponenten addiert: vier plus zwei gibt sechs. Die Basis bleibt drei.',
            f(r'3^4 \cdot 3^2 = 3^{4+2} = \fc{3^6}', 320, 58, ein=1.0)),
         sz('Frage 2',
            'Der negative Exponent schickt die Potenz in den Nenner: eins durch fünf hoch zwei, also ein Fünfundzwanzigstel.',
            f(r'5^{-2} = \dfrac{1}{5^2} = \fc{\dfrac{1}{25}}', 340, 58, ein=1.0)),
         sz('Frage 3',
            'Potenz einer Potenz: Die Exponenten werden multipliziert. Drei mal zwei gibt sechs.',
            f(r'\left(x^3\right)^2 = x^3 \cdot x^3', 300, 58, ein=1.0),
            f(r'= x^{3 \cdot 2} = \fc{x^6}', 400, 58, ein='@Exponenten')),
         sz('Frage 4',
            'Drei mal fünf gibt fünfzehn. Vier plus minus neun gibt minus fünf. Dann normieren: Die Mantisse wird '
            'eins Komma fünf, der Exponent steigt auf minus vier.',
            f(r'(3 \cdot 10^4) \cdot (5 \cdot 10^{-9}) = 15 \cdot 10^{-5}', 300, 50, ein=1.0),
            f(r'= \fc{1.5 \cdot 10^{-4}}', 400, 56, ein='@normieren')),
         sz('Frage 5',
            'Die Exponenten sind gleich. Je ein Faktor zwei und ein Faktor fünf bilden ein Paar, das zehn ergibt. '
            'Drei Paare: zehn hoch drei.',
            f(r'2^3 \cdot 5^3 = (2 \cdot 5)^3', 300, 58, ein=1.0),
            f(r'= \fc{10^3}', 400, 58, ein='@Paare'),
            f(r'(a \cdot b)^n = a^n \cdot b^n', 540, 52, ein='@Paare+1.5')),
         MERKE('Zum Mitnehmen: Gleiche Basis multiplizieren heisst Exponenten addieren, dividieren heisst subtrahieren. '
               'Potenz einer Potenz: Exponenten multiplizieren. Gleiche Exponenten: Basen zusammenfassen. '
               'Ein negativer Exponent steht für den Kehrwert.',
               '@a^n \\cdot a^m = a^{n+m}@|@a^n : a^m = a^{n-m}@|@(a^n)^m = a^{n \\cdot m}@|@a^n \\cdot b^n = (a \\cdot b)^n@|@a^{-n} = \\frac{1}{a^n}@, @a^0 = 1@ @(a \\neq 0)@', 42),
     ], [
         wahl('Frage 1', '3⁴ · 3² als eine Potenz?',
              ['3⁶', '3⁸', '9⁶'], 0,
              {0: 'Ja.',
               1: 'Zähl die Faktoren 3: vier und nochmals zwei.',
               2: 'Die Basis bleibt 3. Es sind lauter Faktoren 3.'},
              sprich='Drei hoch vier mal drei hoch zwei als eine Potenz?',
              rueck_sprich={1: 'Zähl die Faktoren drei: vier und nochmals zwei.',
                            2: 'Die Basis bleibt drei. Es sind lauter Faktoren drei.'}),
         wahl('Frage 2', 'Wie gross ist 5⁻²?',
              ['1/25', '−25', '−10'], 0,
              {0: 'Ja.',
               1: 'Der negative Exponent macht die Zahl nicht negativ. Er steht für den Kehrwert.',
               2: 'Der Exponent ist kein Faktor. 5⁻² heisst 1 durch 5².'},
              sprich='Wie gross ist fünf hoch minus zwei?',
              rueck_sprich={2: 'Der Exponent ist kein Faktor. Fünf hoch minus zwei heisst eins durch fünf hoch zwei.'}),
         wahl('Frage 3', '(x³)² vereinfacht?',
              ['x⁶', 'x⁵', 'x⁹'], 0,
              {0: 'Ja.',
               1: 'Addiert wird bei x³ · x². Hier steht x³ · x³.',
               2: 'Der Exponent 3 wird nicht quadriert. Schreib (x³)² als x³ · x³.'},
              sprich='Klammer x hoch drei, hoch zwei, vereinfacht?',
              rueck_sprich={1: 'Addiert wird bei x hoch drei mal x hoch zwei. Hier steht x hoch drei mal x hoch drei.',
                            2: 'Der Exponent drei wird nicht quadriert. Schreib den Term als x hoch drei mal x hoch drei.'}),
         wahl('Frage 4', 'Das Produkt (3 · 10⁴) · (5 · 10⁻⁹) normiert?',
              ['1.5 · 10⁻⁴', '1.5 · 10⁻⁶', '1.5 · 10⁻⁵'], 0,
              {0: 'Ja.',
               1: 'Aus 15 wird 1.5: Die Mantisse wird kleiner, also muss der Exponent grösser werden.',
               2: '3 · 5 = 15, nicht 1.5. Beim Normieren ändert der Exponent.'},
              sprich='Das Produkt drei mal zehn hoch vier, mal fünf mal zehn hoch minus neun, normiert?',
              rueck_sprich={1: 'Aus fünfzehn wird eins Komma fünf. Die Mantisse wird kleiner, also muss der Exponent grösser werden.',
                            2: 'Drei mal fünf ist fünfzehn, nicht eins Komma fünf. Beim Normieren ändert der Exponent.'}),
         wahl('Frage 5', 'Zusammengefasst ist 2³ · 5³ gleich …',
              ['10³', '10⁶', '10⁹'], 0,
              {0: 'Ja.',
               1: 'Addiert werden Exponenten nur bei gleicher Basis. Hier sind die Exponenten gleich.',
               2: 'Die Exponenten werden hier weder addiert noch multipliziert. Bilde Paare 2 · 5.'},
              sprich='Zusammengefasst ist zwei hoch drei mal fünf hoch drei gleich?',
              rueck_sprich={2: 'Die Exponenten werden hier weder addiert noch multipliziert. Bilde Paare zwei mal fünf.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# √30 wie in der Animation der Themenseite: 5² = 25 < 30 < 36 = 6², 5.4² = 29.16 < 30 < 30.25 = 5.5²; √30 = 5.477…
CLIP = 'wurzel'
W3 = geo(-1, -1, 8.5)
R30 = 5.477
WZS = geo(4.82, -0.68, 1.36)                 # Zahlenstrahl von 5 bis 6
strahl = ([S((4.95, 0), (6.05, 0), 5, dicke=4)]
          + [S((5 + i / 10, -0.035 if i % 10 else -0.06), (5 + i / 10, 0.035 if i % 10 else 0.06), 5, dicke=3) for i in range(11)]
          + [T(5, -0.2, '5', 5, g=32), T(6, -0.2, '6', 5, g=32), T(5.5, -0.2, '5.5', 5, g=28), T(5.4, -0.2, '5.4', 5, g=28)])
clip('wurzel', 'Quadratwurzel: die Seite zur Fläche',
     'Die Quadratwurzel als Seite eines Quadrats mit gegebener Fläche, warum sie nie negativ ist, und wie man die '
     'Wurzel aus 30 ohne Taschenrechner Stelle für Stelle einschachtelt.',
     ['Quadratwurzel', 'Radikand', 'einschachteln', 'Betrag'], [
         sz('Seite zur Fläche',
            'Ein Quadrat hat die Fläche neun. Wie lang ist seine Seite? Gesucht ist die Zahl, die mit sich selbst multipliziert '
            'neun ergibt. Das ist drei. Diese Zahl heisst Quadratwurzel aus neun.',
            f(r'\fa{s}^2 = \fc{9}', 300, 60, ein='@Gesucht'),
            f(r'\sqrt{\fc{9}} = \fa{3}, \ \text{denn } 3^2 = 9', 420, 56, ein='@Diese'),
            n('@\\sqrt{a}@ für @a \\geq 0@: die nichtnegative|Zahl, deren Quadrat @a@ ergibt', 560, 'blau', 44, ein='@Diese+2.5'),
            graf(W, [V(qu(2, 2, 6), 3, 0.14),
                     T(5, 4.8, 'A = 9', 3, g=44),
                     mit(S((4, 2), (4, 8), 3, dicke=2), ein='@Das'), mit(S((6, 2), (6, 8), 3, dicke=2), ein='@Das'),
                     mit(S((2, 4), (8, 4), 3, dicke=2), ein='@Das'), mit(S((2, 6), (8, 6), 3, dicke=2), ein='@Das'),
                     mit(S((2, 1.7), (8, 1.7), 1, dicke=5), ein='@Das'),
                     mit(T(5, 0.9, 's = 3', 1, g=40), ein='@Das')], ein=0.3)),
         sz('Nie negativ',
            'Auch minus drei im Quadrat gibt neun. Die Gleichung x Quadrat gleich neun hat darum zwei Lösungen. Die Wurzel '
            'aus neun ist aber nur eine Zahl, die nichtnegative: drei. Darum ist die Wurzel aus a Quadrat der Betrag von a.',
            f(r'(-3)^2 = 9', 290, 52, ein=0.4),
            f(r'x^2 = 9: \quad x = 3 \ \text{oder} \ x = -3', 390, 52, ein='@Gleichung'),
            f(r'\sqrt{9} = \fc{3}', 500, 58, ein='@aber'),
            f(r'\sqrt{(-3)^2} = \sqrt{9} = 3', 620, 52, ein='@Darum#2'),
            f(r'\sqrt{a^2} = |a|', 730, 58, ein='@Betrag')),
         sz('Zwischen zwei Zahlen',
            'Die Fläche dreissig ist keine Quadratzahl. Das Quadrat mit der Seite fünf ist zu klein, denn fünf im Quadrat '
            'ist fünfundzwanzig. Lass die Seite wachsen: Bei sechs ist die Fläche sechsunddreissig, das ist zu gross. '
            'Die Wurzel aus dreissig liegt also zwischen fünf und sechs.',
            f(r'5^2 = 25 \;\lt\; \fc{30}', 300, 56, ein='@klein'),
            f(r'6^2 = 36 \;\gt\; \fc{30}', 400, 56, ein='@gross'),
            f(r'5 \;\lt\; \sqrt{30} \;\lt\; 6', 540, 58, ein='@liegt'),
            graf(W3, [mit(V(qu(0, 0, 5), 1, 0.16), bewegung=[['@Lass', {}], ['@Lass+2.2', {'punkte': [r3(p) for p in qu(0, 0, 6)]}]]),
                      S((0, R30), (R30, R30), 3, True, 4), S((R30, 0), (R30, R30), 3, True, 4),
                      S((0, 0), (R30, 0), 3, True, 4), S((0, 0), (0, R30), 3, True, 4),
                      T(2.7, 6.5, 'Fläche 30', 3, g=34),
                      mit(T(2.5, -0.65, 's = 5', 1, g=36), aus='@Lass'),
                      mit(T(3, -0.65, 's = 6', 1, g=36), ein='@Lass+2.2')], ein=0.3)),
         sz('Stelle für Stelle',
            'Jetzt die erste Stelle nach dem Punkt. Probier fünf Komma vier: Das Quadrat ist neunundzwanzig Komma eins sechs, '
            'noch zu klein. Fünf Komma fünf gibt dreissig Komma zwei fünf, schon zu gross. Die Wurzel liegt dazwischen. '
            'So gewinnst du Stelle um Stelle.',
            f(r'5.4^2 = 29.16 \;\lt\; \fc{30}', 300, 54, ein='@noch'),
            f(r'5.5^2 = 30.25 \;\gt\; \fc{30}', 400, 54, ein='@schon'),
            f(r'5.4 \;\lt\; \sqrt{30} \;\lt\; 5.5', 540, 58, ein='@dazwischen'),
            graf(WZS, strahl + [K((R30, 0), 0.016, 3, 1), T(R30, 0.1, '√30', 3, g=34),
                                mit(K((5, -0.07), 0.02, 1, 1), bewegung=[['@Probier', {}], ['@Probier+1.2', {'m': [5.4, -0.07]}],
                                                                          ['@schon-2.2', {'m': [5.4, -0.07]}], ['@schon-1.0', {'m': [5.5, -0.07]}]])],
                 ein=0.3)),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-wurzel'
clip('kontrolle-wurzel', 'Quadratwurzel: Kontrollfragen',
     'Fünf Fragen: Wurzel aus einer Quadratzahl, einschachteln, Wurzel aus einem Quadrat, Gleichung und Wurzel, '
     'Wurzel aus einer Dezimalzahl.',
     ['Quadratwurzel', 'einschachteln', 'Kontrollfragen'], [
         sz('Frage 1',
            'Sieben mal sieben gibt neunundvierzig. Die Wurzel ist eine einzige Zahl, die nichtnegative: sieben.',
            f(r'\sqrt{49} = \fc{7}, \ \text{denn } 7^2 = 49', 320, 58, ein=1.0)),
         sz('Frage 2',
            'Such die benachbarten Quadratzahlen: neunundvierzig und vierundsechzig. Die Wurzel aus fünfzig liegt darum '
            'zwischen sieben und acht.',
            f(r'7^2 = 49 \;\lt\; 50 \;\lt\; 64 = 8^2', 300, 56, ein=1.0),
            f(r'\fc{7 \;\lt\; \sqrt{50} \;\lt\; 8}', 420, 58, ein='@darum')),
         sz('Frage 3',
            'Zuerst das Quadrat: Minus fünf im Quadrat gibt fünfundzwanzig. Die Wurzel daraus ist fünf, der Betrag von '
            'minus fünf.',
            f(r'\sqrt{(-5)^2} = \sqrt{25} = \fc{5}', 320, 58, ein=1.0),
            f(r'\sqrt{a^2} = |a|', 460, 54, ein='@Betrag')),
         sz('Frage 4',
            'Sechs im Quadrat und minus sechs im Quadrat geben beide sechsunddreissig. Die Gleichung hat zwei Lösungen. '
            'Nur die Wurzel selbst ist auf die nichtnegative Zahl festgelegt.',
            f(r'x^2 = 36: \quad \fc{x = 6 \ \text{oder} \ x = -6}', 320, 54, ein=1.0),
            f(r'\sqrt{36} = 6', 440, 54, ein='@Nur')),
         sz('Frage 5',
            'Null Komma fünf mal null Komma fünf gibt null Komma zwei fünf. Halbieren wäre falsch: Gesucht ist die Zahl, '
            'deren Quadrat den Radikanden ergibt.',
            f(r'\sqrt{0.25} = \fc{0.5}, \ \text{denn } 0.5^2 = 0.25', 320, 56, ein=1.0)),
         MERKE('Zum Mitnehmen: Die Quadratwurzel aus a ist die nichtnegative Zahl, deren Quadrat a ergibt. Eine Wurzel, die '
               'nicht aufgeht, schachtelst du zwischen benachbarten Quadratzahlen ein.',
               'für @a \\geq 0@: @\\sqrt{a} \\geq 0@ und @(\\sqrt{a})^2 = a@|@\\sqrt{a^2} = |a|@|einschachteln: @5^2 \\lt 30 \\lt 6^2@'),
     ], [
         wahl('Frage 1', 'Wie gross ist √49?',
              ['7', '24.5', '7 und −7'], 0,
              {0: 'Ja.',
               1: 'Das ist die Hälfte. Gesucht ist die Zahl, deren Quadrat 49 ergibt.',
               2: 'Die Wurzel ist eine einzige Zahl: die nichtnegative.'},
              sprich='Wie gross ist die Wurzel aus neunundvierzig?',
              rueck_sprich={1: 'Das ist die Hälfte. Gesucht ist die Zahl, deren Quadrat neunundvierzig ergibt.'}),
         wahl('Frage 2', 'Zwischen welchen ganzen Zahlen liegt √50?',
              ['zwischen 7 und 8', 'zwischen 6 und 7', 'zwischen 24 und 26'], 0,
              {0: 'Ja.',
               1: '7² = 49 ist noch kleiner als 50.',
               2: 'Das ist rund die Hälfte von 50. Such die benachbarten Quadratzahlen.'},
              sprich='Zwischen welchen ganzen Zahlen liegt die Wurzel aus fünfzig?',
              rueck_sprich={1: 'Sieben im Quadrat ist neunundvierzig, das ist noch kleiner als fünfzig.',
                            2: 'Das ist rund die Hälfte von fünfzig. Such die benachbarten Quadratzahlen.'}),
         wahl('Frage 3', 'Die Wurzel aus (−5)² ist …',
              ['5', '−5', '25'], 0,
              {0: 'Ja.',
               1: 'Eine Wurzel ist nie negativ. Rechne zuerst das Quadrat aus.',
               2: 'Das ist erst das Quadrat. Daraus fehlt noch die Wurzel.'},
              sprich='Die Wurzel aus Klammer minus fünf im Quadrat ist?'),
         wahl('Frage 4', 'Welche Lösungen hat die Gleichung x² = 36?',
              ['6 und −6', 'nur 6', 'nur 18'], 0,
              {0: 'Ja.',
               1: 'Setz auch −6 ein: (−6)² = 36.',
               2: 'Das ist die Hälfte. Gesucht sind Zahlen, deren Quadrat 36 ergibt.'},
              sprich='Welche Lösungen hat die Gleichung x Quadrat gleich sechsunddreissig?',
              rueck_sprich={1: 'Setz auch minus sechs ein: Minus sechs im Quadrat gibt sechsunddreissig.',
                            2: 'Das ist die Hälfte. Gesucht sind Zahlen, deren Quadrat sechsunddreissig ergibt.'}),
         wahl('Frage 5', '√0.25 ist gleich …',
              ['0.5', '0.05', '0.125'], 0,
              {0: 'Ja.',
               1: 'Probe: 0.05 · 0.05 = 0.0025. Das ist zu klein.',
               2: 'Das ist die Hälfte. Gesucht ist die Zahl, deren Quadrat 0.25 ergibt.'},
              sprich='Die Wurzel aus null Komma zwei fünf ist gleich?',
              rueck_sprich={1: 'Probe: Null Komma null fünf mal null Komma null fünf gibt null Komma null null zwei fünf. Das ist zu klein.',
                            2: 'Das ist die Hälfte. Gesucht ist die Zahl, deren Quadrat null Komma zwei fünf ergibt.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# √72 = 6√2, 1/√2 = √2/2 und √(9 + 16) sind die Beispiele der Themenseite (Abschnitt Wurzelgesetze).
CLIP = 'wurzelgesetze'
gitter = ([mit(S((1 + 8 * i / 6, 1), (1 + 8 * i / 6, 9), 1, dicke=2), ein='@Zerleg') for i in range(1, 6)]
          + [mit(S((1, 1 + 8 * i / 6), (9, 1 + 8 * i / 6), 1, dicke=2), ein='@Zerleg') for i in range(1, 6)])
clip('wurzelgesetze', 'Wurzelgesetze: Produkt ja, Summe nein',
     'Produkt- und Quotientenwurzel mit Begründung, teilweises Wurzelziehen an der Wurzel aus 72, den Nenner rational '
     'machen — und warum es für Summen kein Wurzelgesetz gibt.',
     ['Wurzelgesetze', 'teilweises Wurzelziehen', 'Nenner rational machen', 'Radikand'], [
         sz('Produkt',
            'Wurzel aus vier mal Wurzel aus neun ist zwei mal drei, also sechs. Und sechs ist die Wurzel aus sechsunddreissig, '
            'also aus vier mal neun. Wurzeln darfst du miteinander multiplizieren, indem du die Radikanden multiplizierst.',
            f(r'\sqrt{4} \cdot \sqrt{9} = 2 \cdot 3 = \fc{6}', 300, 56, ein=0.4),
            f(r'\sqrt{4 \cdot 9} = \sqrt{36} = \fc{6}', 400, 56, ein='@Und'),
            f(r'\sqrt{a} \cdot \sqrt{b} = \sqrt{a \cdot b}', 560, 58, ein='@darfst')),
         sz('Warum',
            'Warum gilt das immer? Quadriere das Produkt der Wurzeln. Nach dem Potenzgesetz wird jeder Faktor quadriert, '
            'und es bleibt a mal b. Das Produkt ist nicht negativ, und sein Quadrat ist a mal b. Genau so ist die Wurzel '
            'aus a mal b festgelegt.',
            f(r'\left(\sqrt{a} \cdot \sqrt{b}\right)^2', 300, 56, ein='@Quadriere'),
            f(r'= \left(\sqrt{a}\right)^2 \cdot \left(\sqrt{b}\right)^2', 420, 56, ein='@Potenzgesetz'),
            f(r'= \fc{a \cdot b}', 540, 56, ein='@bleibt'),
            n('gilt für @a, b \\geq 0@', 670, 'blau', 44, ein='@Genau')),
         sz('Teilweise ziehen',
            'Die Wurzel aus zweiundsiebzig geht nicht auf. Aber in zweiundsiebzig steckt die Quadratzahl sechsunddreissig. '
            'Zerleg das Quadrat in sechs mal sechs Teilquadrate, jedes mit der Fläche zwei. Die Seite ist dann sechs mal '
            'Wurzel aus zwei. Das heisst teilweises Wurzelziehen.',
            f(r'\sqrt{72} = \sqrt{\fa{36} \cdot \fb{2}}', 300, 56, ein='@steckt'),
            f(r'= \sqrt{\fa{36}} \cdot \sqrt{\fb{2}}', 400, 56, ein='@Zerleg+2.0'),
            f(r'= \fc{6\sqrt{2}}', 500, 58, ein='@Seite'),
            n('grösste Quadratzahl suchen —|ihre Wurzel kommt vor die Wurzel', 640, 'blau', 42, ein='@heisst'),
            graf(W, [V(qu(1, 1, 8), 1, 0.12), mit(T(5, 4.8, 'Fläche 72', 1, g=44), aus='@Zerleg')] + gitter
                 + [mit(V(qu(1, 1, 8 / 6), 2, 0.22), ein='@jedes'), mit(T(1 + 4 / 6, 1.45, '2', 5, g=34), ein='@jedes'),
                    mit(T(5, 0.25, 'Seite: 6 · √2', 3, g=38), ein='@Seite')], ein=0.3)),
         sz('Quotient und Nenner',
            'Für den Quotienten gilt dasselbe. Damit räumst du auch eine Wurzel aus dem Nenner: Erweitere den Bruch mit '
            'dieser Wurzel. Im Nenner steht dann Wurzel zwei mal Wurzel zwei, also zwei.',
            f(r'\dfrac{\sqrt{a}}{\sqrt{b}} = \sqrt{\dfrac{a}{b}} \quad (b \gt 0)', 280, 50, ein=0.6),
            f(r'\dfrac{\sqrt{75}}{\sqrt{3}} = \sqrt{\dfrac{75}{3}} = \sqrt{25} = \fc{5}', 440, 50, ein='@dasselbe'),
            f(r'\dfrac{1}{\sqrt{2}} = \dfrac{1 \cdot \fb{\sqrt{2}}}{\sqrt{2} \cdot \fb{\sqrt{2}}}', 620, 50, ein='@Erweitere'),
            f(r'= \fc{\dfrac{\sqrt{2}}{2}}', 620, 50, ein='@also', x=LX + 400),
            n('Nenner rational machen', 800, 'blau', 42, ein='@Nenner#2')),
         sz('Keine Summenwurzel',
            'Achtung: Für Summen gibt es kein Wurzelgesetz. Die Wurzel aus neun plus sechzehn ist die Wurzel aus '
            'fünfundzwanzig, also fünf. Einzeln gezogen käme drei plus vier heraus, also sieben. Das ist falsch.',
            f(r'\sqrt{9 + 16} = \sqrt{25} = \fc{5}', 300, 56, ein='@Die'),
            f(r'\fd{\sqrt{9 + 16} \neq \sqrt{9} + \sqrt{16} = 7}', 420, 56, ein='@Einzeln'),
            f(r'\sqrt{a + b} \neq \sqrt{a} + \sqrt{b}', 580, 56, ein='@falsch')),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-wurzelgesetze'
clip('kontrolle-wurzelgesetze', 'Wurzelgesetze: Kontrollfragen',
     'Fünf Fragen: Wurzeln multiplizieren, teilweise die Wurzel ziehen, Wurzel aus einer Summe, Nenner rational machen '
     'und Wurzeln dividieren.',
     ['Wurzelgesetze', 'teilweises Wurzelziehen', 'Kontrollfragen'], [
         sz('Frage 1',
            'Multiplizier die Radikanden: zwei mal acht gibt sechzehn. Die Wurzel aus sechzehn ist vier.',
            f(r'\sqrt{2} \cdot \sqrt{8} = \sqrt{16} = \fc{4}', 320, 58, ein=1.0)),
         sz('Frage 2',
            'In fünfzig steckt die Quadratzahl fünfundzwanzig. Ihre Wurzel, die Fünf, kommt vor die Wurzel. '
            'Unter der Wurzel bleibt zwei.',
            f(r'\sqrt{50} = \sqrt{25 \cdot 2}', 300, 58, ein=1.0),
            f(r'= \fc{5\sqrt{2}}', 400, 58, ein='@Ihre')),
         sz('Frage 3',
            'Zuerst die Summe unter der Wurzel: sechzehn plus neun gibt fünfundzwanzig. Die Wurzel daraus ist fünf. '
            'Für Summen gibt es kein Wurzelgesetz.',
            f(r'\sqrt{16 + 9} = \sqrt{25} = \fc{5}', 320, 58, ein=1.0),
            f(r'\fd{\text{nicht } 4 + 3}', 440, 52, ein='@Summen')),
         sz('Frage 4',
            'Erweitere mit Wurzel drei. Im Nenner steht dann drei. Sechs durch drei gibt zwei, also zwei mal Wurzel drei.',
            f(r'\dfrac{6}{\sqrt{3}} = \dfrac{6 \cdot \sqrt{3}}{\sqrt{3} \cdot \sqrt{3}} = \dfrac{6\sqrt{3}}{3}', 320, 52, ein=1.0),
            f(r'= \fc{2\sqrt{3}}', 470, 58, ein='@also')),
         sz('Frage 5',
            'Dividier die Radikanden: achtundvierzig durch drei gibt sechzehn. Die Wurzel aus sechzehn ist vier.',
            f(r'\dfrac{\sqrt{48}}{\sqrt{3}} = \sqrt{\dfrac{48}{3}} = \sqrt{16} = \fc{4}', 330, 56, ein=1.0)),
         MERKE('Zum Mitnehmen: Wurzeln multiplizierst und dividierst du über die Radikanden. Beim teilweisen Wurzelziehen '
               'suchst du die grösste Quadratzahl im Radikanden; ihre Wurzel kommt vor das Wurzelzeichen. Für Summen gibt es '
               'kein Wurzelgesetz.',
               '@\\sqrt{a} \\cdot \\sqrt{b} = \\sqrt{a \\cdot b}@|@\\sqrt{72} = 6\\sqrt{2}@|@\\sqrt{a + b} \\neq \\sqrt{a} + \\sqrt{b}@'),
     ], [
         wahl('Frage 1', 'Wie gross ist √2 · √8?',
              ['4', '√10', '16'], 0,
              {0: 'Ja.',
               1: 'Die Radikanden werden multipliziert, nicht addiert.',
               2: 'Das ist erst der Radikand. Daraus fehlt noch die Wurzel.'},
              sprich='Wie gross ist Wurzel zwei mal Wurzel acht?'),
         wahl('Frage 2', '√50, teilweise gezogen?',
              ['5√2', '25√2', '2√5'], 0,
              {0: 'Ja.',
               1: 'Vor die Wurzel kommt die Wurzel aus 25, nicht 25 selbst.',
               2: 'Die Quadratzahl in 50 ist 25, nicht 2.'},
              sprich='Die Wurzel aus fünfzig, teilweise gezogen?',
              rueck_sprich={1: 'Vor die Wurzel kommt die Wurzel aus fünfundzwanzig, nicht fünfundzwanzig selbst.',
                            2: 'Die Quadratzahl in fünfzig ist fünfundzwanzig, nicht zwei.'}),
         wahl('Frage 3', 'Der Wert von √(16 + 9)?',
              ['5', '7', '25'], 0,
              {0: 'Ja.',
               1: 'Für Summen gibt es kein Wurzelgesetz. Rechne zuerst 16 + 9.',
               2: 'Das ist erst die Summe. Daraus fehlt noch die Wurzel.'},
              sprich='Der Wert der Wurzel aus sechzehn plus neun?',
              rueck_sprich={1: 'Für Summen gibt es kein Wurzelgesetz. Rechne zuerst sechzehn plus neun.'}),
         wahl('Frage 4', '6/√3 mit rationalem Nenner?',
              ['2√3', '2', '√3/2'], 0,
              {0: 'Ja.',
               1: 'Beim Erweitern mit √3 bleibt im Zähler eine Wurzel stehen.',
               2: 'Erweitere mit √3: Im Zähler steht 6√3, im Nenner 3.'},
              sprich='Sechs durch Wurzel drei mit rationalem Nenner?',
              rueck_sprich={1: 'Beim Erweitern mit Wurzel drei bleibt im Zähler eine Wurzel stehen.',
                            2: 'Erweitere mit Wurzel drei: Im Zähler steht sechs Wurzel drei, im Nenner drei.'}),
         wahl('Frage 5', 'Und √48 : √3 ergibt …',
              ['4', '16', '√45'], 0,
              {0: 'Ja.',
               1: 'Das ist erst der Radikand. Daraus fehlt noch die Wurzel.',
               2: 'Die Radikanden werden dividiert, nicht subtrahiert.'},
              sprich='Und Wurzel achtundvierzig durch Wurzel drei ergibt?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# 3 + 2 · √16 − (5 − 1)² = −5 und −3² / (−3)² sind die Beispiele der Themenseite (Abschnitt Hierarchie).
CLIP = 'hierarchie'
clip('hierarchie', 'Hierarchie: was zuerst gerechnet wird',
     'Die Reihenfolge Klammern, Potenzen und Wurzeln, Punkt, Strich an einem Term mit allen vier Stufen; dazu das '
     'Minus vor einer Potenz, das Wurzelzeichen als Klammer und wie Klammern den Wert ändern.',
     ['Hierarchie der Operationen', 'Punkt vor Strich', 'Potenz', 'Klammern'], [
         sz('Reihenfolge',
            'In einem Term wird nicht einfach von links nach rechts gerechnet. Es gilt eine feste Reihenfolge: '
            'zuerst die Klammern, dann Potenzen und Wurzeln, dann die Punktrechnungen und zuletzt die Strichrechnungen.',
            titel('Hierarchie der Operationen', 250, 70),
            n('1. Klammern', 380, 'blau', 48, ein='@Klammern'),
            n('2. Potenzen und Wurzeln', 460, 'blau', 48, ein='@Potenzen'),
            n('3. Punktrechnungen @\\cdot@ @:@', 540, 'blau', 48, ein='@Punktrechnungen'),
            n('4. Strichrechnungen @+@ @-@', 620, 'blau', 48, ein='@zuletzt')),
         sz('Vier Stufen',
            'Ein Term mit allen vier Stufen. Zuerst die Klammer: fünf minus eins ist vier. Dann die Wurzel und die Potenz: '
            'Wurzel aus sechzehn ist vier, vier im Quadrat ist sechzehn. Dann das Produkt: zwei mal vier ist acht. '
            'Zuletzt von links nach rechts: drei plus acht minus sechzehn gibt minus fünf.',
            f(r'3 + 2 \cdot \sqrt{16} - \fb{(5 - 1)}^2', 280, 54, ein=0.4),
            f(r'= 3 + 2 \cdot \fb{\sqrt{16}} - \fb{4^2}', 380, 54, ein='@Klammer+1.6'),
            f(r'= 3 + \fb{2 \cdot 4} - 16', 480, 54, ein='@Quadrat+0.6'),
            f(r'= 3 + 8 - 16', 580, 54, ein='@Produkt+1.0'),
            f(r'= \fc{-5}', 680, 58, ein='@gibt'),
            n('Klammer', 280, 'orange', 40, ein='@Klammer') | dict(x=1050),
            n('Wurzel, Potenz', 380, 'orange', 40, ein='@Potenz') | dict(x=1050),
            n('Punkt', 480, 'orange', 40, ein='@Produkt') | dict(x=1050),
            n('Strich', 580, 'orange', 40, ein='@Zuletzt') | dict(x=1050)),
         sz('Minus und Potenz',
            'Eine Falle: Minus drei hoch zwei ohne Klammer. Die Potenz bindet stärker als das Vorzeichen. Der Exponent '
            'gehört nur zur Drei, das Ergebnis ist minus neun. Mit Klammer ist minus drei die Basis, und das Ergebnis ist '
            'plus neun.',
            f(r'-3^2', 290, 58, ein=0.4),
            f(r'= -(3 \cdot 3) = \fc{-9}', 380, 58, ein='@Ergebnis'),
            f(r'(-3)^2', 500, 58, ein='@Mit'),
            f(r'= (-3) \cdot (-3) = \fc{9}', 590, 58, ein='@Ergebnis#2'),
            n('Der Exponent gehört zu dem,|was direkt vor ihm steht.', 720, 'blau', 42, ein='@Ergebnis#2+2.0')),
         sz('Wurzel wie Klammer',
            'Das Wurzelzeichen wirkt wie eine Klammer: Was darunter steht, wird zuerst zusammengerechnet. '
            'Fünfundzwanzig minus neun gibt sechzehn, die Wurzel daraus ist vier. Einzeln gezogen wäre es fünf minus drei, '
            'und das ist falsch.',
            f(r'\sqrt{25 - 9}', 300, 58, ein=0.4),
            f(r'= \sqrt{16} = \fc{4}', 400, 58, ein='@daraus'),
            f(r'\fd{\sqrt{25 - 9} \neq \sqrt{25} - \sqrt{9} = 2}', 550, 56, ein='@Einzeln')),
         sz('Klammern ändern den Wert',
            'Dieselben Zahlen, zwei Terme. Ohne Klammer kommt zuerst die Potenz, dann das Produkt, dann die Summe: fünfzig. '
            'Mit Klammer kommt zuerst die Summe: fünf mal sechzehn gibt achtzig.',
            f(r'2 + 3 \cdot 4^2', 290, 52, ein=0.4),
            f(r'= 2 + 3 \cdot 16 = 2 + 48 = \fc{50}', 380, 52, ein='@Produkt'),
            f(r'\fb{(2 + 3)} \cdot 4^2', 520, 52, ein=0.4),
            f(r'= 5 \cdot 16 = \fc{80}', 610, 52, ein='@Summe#2')),
         jetzt_du('umformer'),
     ])

CLIP = 'kontrolle-hierarchie'
clip('kontrolle-hierarchie', 'Hierarchie: Kontrollfragen',
     'Fünf Fragen: Potenz vor Punkt vor Strich, Minus vor einer Potenz, Differenz unter der Wurzel, der erste Schritt bei '
     'einer Klammer und ein Term mit allen Stufen.',
     ['Hierarchie der Operationen', 'Punkt vor Strich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zuerst die Potenz: drei im Quadrat ist neun. Dann das Produkt: zwei mal neun ist achtzehn. Zuletzt die Summe: '
            'fünf plus achtzehn gibt dreiundzwanzig.',
            f(r'5 + 2 \cdot 3^2 = 5 + 2 \cdot 9', 300, 56, ein=1.0),
            f(r'= 5 + 18 = \fc{23}', 400, 56, ein='@Zuletzt')),
         sz('Frage 2',
            'Ohne Klammer gehört der Exponent nur zur Zwei. Zwei hoch vier ist sechzehn, davor steht das Minus.',
            f(r'-2^4 = -(2 \cdot 2 \cdot 2 \cdot 2) = \fc{-16}', 320, 56, ein=1.0),
            f(r'(-2)^4 = 16', 440, 52, ein='@davor')),
         sz('Frage 3',
            'Zuerst die Differenz unter der Wurzel: vierundsechzig. Die Wurzel daraus ist acht, und acht mal zwei gibt sechzehn.',
            f(r'\sqrt{100 - 36} \cdot 2 = \sqrt{64} \cdot 2', 300, 56, ein=1.0),
            f(r'= 8 \cdot 2 = \fc{16}', 400, 56, ein='@Wurzel#2')),
         sz('Frage 4',
            'Die Klammer kommt zuerst: vier minus eins ist drei. Dann die Potenz: drei im Quadrat ist neun. '
            'Zuletzt das Produkt: neun mal zwei gibt achtzehn.',
            f(r'\fb{(4 - 1)}^2 \cdot 2 = 3^2 \cdot 2', 300, 56, ein=1.0),
            f(r'= 9 \cdot 2 = \fc{18}', 400, 56, ein='@Dann')),
         sz('Frage 5',
            'Klammer: eins plus zwei ist drei. Potenz: drei im Quadrat ist neun. Produkt: zwei mal neun ist achtzehn. '
            'Differenz: zwanzig minus achtzehn gibt zwei.',
            f(r'20 - 2 \cdot (1 + 2)^2 = 20 - 2 \cdot 3^2', 300, 52, ein=1.0),
            f(r'= 20 - 2 \cdot 9 = 20 - 18', 400, 52, ein='@Potenz'),
            f(r'= \fc{2}', 500, 56, ein='@Differenz')),
         MERKE('Zum Mitnehmen: Klammern zuerst, dann Potenzen und Wurzeln, dann Punkt, dann Strich. Das Wurzelzeichen '
               'wirkt wie eine Klammer. Und ein Minus vor einer Potenz gehört nicht zur Basis.',
               'Klammer → Potenz und Wurzel → Punkt → Strich|@-3^2 = -9@, aber @(-3)^2 = 9@|@\\sqrt{25 - 9} = \\sqrt{16}@'),
     ], [
         wahl('Frage 1', 'Wie gross ist 5 + 2 · 3²?',
              ['23', '63', '41'], 0,
              {0: 'Ja.',
               1: 'Das wäre (5 + 2) · 3². Ohne Klammer kommt die Summe zuletzt.',
               2: 'Das wäre 5 + (2 · 3)². Der Exponent gehört nur zur 3.'},
              sprich='Wie gross ist fünf plus zwei mal drei hoch zwei?',
              rueck_sprich={1: 'Das wäre Klammer fünf plus zwei, mal drei hoch zwei. Ohne Klammer kommt die Summe zuletzt.',
                            2: 'Das wäre fünf plus das Quadrat von zwei mal drei. Der Exponent gehört nur zur Drei.'}),
         wahl('Frage 2', 'Der Wert von −2⁴?',
              ['−16', '16', '−8'], 0,
              {0: 'Ja.',
               1: 'Das wäre (−2)⁴. Ohne Klammer gehört der Exponent nur zur 2.',
               2: '2⁴ heisst 2 · 2 · 2 · 2, nicht 2 · 4.'},
              sprich='Der Wert von minus zwei hoch vier, ohne Klammer?',
              rueck_sprich={1: 'Das wäre mit Klammer um minus zwei. Ohne Klammer gehört der Exponent nur zur Zwei.',
                            2: 'Zwei hoch vier heisst zwei mal zwei mal zwei mal zwei, nicht zwei mal vier.'}),
         wahl('Frage 3', 'Berechne √(100 − 36) · 2.',
              ['16', '8', '128'], 0,
              {0: 'Ja.',
               1: 'Auch für Differenzen gibt es kein Wurzelgesetz. Rechne zuerst 100 − 36.',
               2: 'Aus der Differenz 64 fehlt noch die Wurzel.'},
              sprich='Berechne die Wurzel aus hundert minus sechsunddreissig, mal zwei.',
              rueck_sprich={1: 'Auch für Differenzen gibt es kein Wurzelgesetz. Rechne zuerst hundert minus sechsunddreissig.',
                            2: 'Aus der Differenz vierundsechzig fehlt noch die Wurzel.'}),
         wahl('Frage 4', '(4 − 1)² · 2: Was rechnest du zuerst?',
              ['die Differenz 4 − 1', 'die Potenz 1²', 'das Produkt 1² · 2'], 0,
              {0: 'Ja.',
               1: 'Der Exponent gehört zur ganzen Klammer, nicht nur zur 1.',
               2: 'Punkt kommt nach Klammer und Potenz.'},
              sprich='Klammer vier minus eins, hoch zwei, mal zwei: Was rechnest du zuerst?',
              rueck_sprich={1: 'Der Exponent gehört zur ganzen Klammer, nicht nur zur Eins.'}),
         wahl('Frage 5', 'Und 20 − 2 · (1 + 2)² ergibt …',
              ['2', '162', '−16'], 0,
              {0: 'Ja.',
               1: 'Das wäre (20 − 2) · 9. Punkt kommt vor Strich.',
               2: 'Das wäre 20 − (2 · 3)². Der Exponent gehört nur zur Klammer.'},
              sprich='Und zwanzig minus zwei mal Klammer eins plus zwei, hoch zwei, ergibt?',
              rueck_sprich={1: 'Das wäre Klammer zwanzig minus zwei, mal neun. Punkt kommt vor Strich.',
                            2: 'Das wäre zwanzig minus das Quadrat von zwei mal drei. Der Exponent gehört nur zur Klammer.'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
