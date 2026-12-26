"""Erzeugt die zehn Drehbücher des Leitprogramms Funktionen: Grundlagen (24.12.2026).

  python3 scripts/lp/funktionen-grundlagen/clips.py

Schreibt clips/g3-1-lp-*.json. Danach vertonen und bauen (README.md). Das Skript darf auch nach der
Vertonung wieder laufen: Wo Szenenname und Sprechertext gleich geblieben sind, rettet es die gemessene
`dauer`; nur Szenen mit neuem Text brauchen danach `build-clip-ton.py --szenen …`.

Aufbau wie in scripts/lp/lineare-funktionen/clips.py: Bild rechts (x 1010, y 175, 760 × 760), Formeln und
Notizen links (x 150), Theme begreifbar-schlicht. Die Ankermaschine ('@wort', '@wort#2', '@wort+0.6',
'@wort>') stammt aus scripts/lp/lineare-gleichungen/clips.py: Einblendungen und Bewegungen liegen auf dem
Wort, das sie nennt; die Wortzeiten misst wortzeiten.py nach der Vertonung (wortzeiten.json), davor wird
aus der Lage im Text geschätzt. Nie auf ein Zahlwort ankern — Whisper schreibt Zahlen als Ziffern.

Farben im ganzen Leitprogramm — eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15):
  1 blau   = die Funktion f und ihr Graph                    \\fa{…}
  2 orange = Argument, Stelle x, Definitionsmenge            \\fb{…}
  3 grün   = Funktionswert y, Wertemenge, Waagrechte y = c   \\fc{…}
  4 rot    = Gegenbeispiel (keine Funktion), verbotene Stelle \\fd{…}
  5 Tinte  = zweite Funktion g, gegebene Punkte

Bewegung: Punkte, die auf einem Graphen laufen, und Balken, die mitwachsen, sind Figuren mit `parameter`
(ein Buchstabe w, alle Lagen als Formeln in w) — so laufen Punkt, Lot und Balken aus derselben Zeit.
Die wandernde Waagrechte ist eine bewegte Gerade [t, 0, c] mit `schnitte` auf der festen Formelkurve.

Fragen: je Kontrollclip vier vom Typ `wahl` und eine vom Typ `klick`. Beim Erscheinen der Frage zeigt das
Bild nur, was die Frage gibt: Teile mit `gegeben=True`. Alles andere erscheint frühestens bei 1.0 s, nach
der Antwort — `sz()` bricht ab, wenn ein Teil einer Fragenszene früher käme und nicht als gegeben markiert ist.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g3-1-lp-'
NAMEN = ['zuordnung', 'kontrolle-zuordnung', 'darstellungen', 'kontrolle-darstellungen', 'definitionsmenge',
         'kontrolle-definitionsmenge', 'gleichung-sehen', 'kontrolle-gleichung-sehen', 'schnittpunkte', 'kontrolle-schnittpunkte']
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
        # Hat sich der Sprechertext geändert, bleibt die alte Dauer der Szene stehen, bis
        # `build-clip-ton.py <clip> --szenen N` sie neu misst — ohne Dauer passt die Spur nicht mehr zum Drehbuch,
        # und --szenen bricht ab.
        alte = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alte}
        nach_name = {q['name']: q.get('dauer') for q in alte}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher'])) or nach_name.get(q['name'])
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Funktionen · Grundlagen',
         'fach': 'Grundlagenfach', 'lerngebiet': '3 · Funktionen',
         'lektion': ['g3-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Funktion sehen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms funktionen-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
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
W_P = fen(-4.5, 4.5, -6.5, 5.5)                                    # f(x) = x² − 5
W_KREIS = fen(-6.5, 6.5, -6.5, 6.5, xt=[-5, 5], yt=[-5, 5])        # quadratisch: der Kreis bleibt rund
W_KERZE = fen(-1, 9, -2, 18, xt=[0, 2, 4, 6, 8], yt=[0, 4, 8, 12, 16], xname='t', yname='h')
W_QUAD = fen(-0.5, 4.5, -1.5, 17, xt=[0, 1, 2, 3, 4], yt=[0, 4, 8, 12, 16], xname='s', yname='A')
W_STICH = fen(-1, 5, -1, 7)
W_GL = fen(-4, 6, -6.5, 8.5)                                       # f(x) = x² − 2x − 3; ganzzahlige y-Teilung
W_BEH = fen(-1, 11, -8, 72, xt=[0, 5, 10], yt=[0, 20, 40, 60], xname='t', yname='V')

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
CLIP = 'zuordnung'
P1 = 'x**2-5'
clip('zuordnung', 'Funktion sehen: jedem x genau ein y',
     'Was eine Funktion zur Funktion macht: Zu jedem x gehört genau ein y. Einsetzen mit Klammer, gleiche Werte bei '
     'verschiedenen x — und warum ein Kreis kein Funktionsgraph ist.',
     ['Funktion', 'Zuordnung', 'Funktionswert', 'Argument', 'Senkrechten-Test'], [
         sz('Zuordnung',
            'Eine Funktion ist eine Zuordnung: Zu jeder Zahl x, die du hineingibst, gehört genau eine Zahl y. '
            'Die Vorschrift hier heisst: x quadrieren, dann fünf abziehen.',
            titel('Jedem x genau ein y', 270, 74),
            f(r'\fb{x} \;\longmapsto\; \fc{y} = \fb{x}^2 - 5', 430, 60, ein='@Vorschrift'),
            graf(W_P, kurven=[kurve(P1, 1, ein='@Vorschrift+1.2',
                                    laeufer={'bahn': [['@quadrieren', -3], ['@abziehen>+0.4', 3]], 'text': '', 'farbe': 3})])),
         sz('Einsetzen',
            'Setz für x die Zwei ein: zwei im Quadrat ist vier, minus fünf gibt minus eins. '
            'Man schreibt: f von zwei gleich minus eins. Im Bild ist das der Punkt zwei, minus eins.',
            f(r'f(\fb{x}) = \fb{x}^2 - 5', 300, 60, ein=0.4),
            f(r'f(\fb{2}) = \fb{2}^2 - 5 = \fc{-1}', 420, 60, ein='@gibt'),
            n('Stelle @\\fb{2}@, Funktionswert @\\fc{-1}@|Punkt @(\\fb{2} \\mid \\fc{-1})@', 550, 'blau', ein='@schreibt'),
            graf(W_P, kurven=[kurve(P1)],
                 strecken=[lot([2, 0], [2, -1], 2, ein='@Bild'), lot([2, -1], [0, -1], 3, ein='@Bild+0.5')],
                 punkte=[pt(2, -1, 3, '(2 | −1)', [2.3, -1.7], ein='@Punkt')])),
         sz('Negative Zahl',
            'Jetzt die Minus zwei. Die Klammer ist wichtig: minus zwei im Quadrat ist plus vier. '
            'Wieder kommt minus eins heraus. Zwei verschiedene x dürfen denselben Wert haben — das ist erlaubt.',
            f(r'f(\fb{-2}) = (\fb{-2})^2 - 5 = \fc{-1}', 300, 56, ein='@Wieder'),
            n('zwei verschiedene @\\fb{x}@,|derselbe Wert @\\fc{y}@: erlaubt', 440, 'gruen', ein='@verschiedene'),
            graf(W_P, kurven=[kurve(P1)],
                 strecken=[lot([-2, -1], [2, -1], 3, ein='@verschiedene')],
                 punkte=[pt(2, -1, 3, '(2 | −1)', [2.3, -1.7]),
                         pt(-2, -1, 3, '(−2 | −1)', [-2.3, -1.7], 'end', ein='@Wieder')])),
         sz('Nicht erlaubt',
            'Umgekehrt geht es nicht. Bei diesem Kreis gehören zur Stelle drei zwei Werte: vier und minus vier. '
            'Welcher soll es sein? Eine Funktion muss sich entscheiden — der Kreis ist kein Funktionsgraph.',
            f(r'\fb{x = 3}: \quad \fd{y = 4}\ \text{ und }\ \fd{y = -4}', 300, 54, ein='@Werte+0.5'),
            n('ein @\\fb{x}@, zwei Werte:|keine Funktion', 440, 'rot', ein='@entscheiden'),
            graf(W_KREIS, figuren=[dict(art='kreis', m=[0, 0], r=5, farbe=4)],
                 strecken=[lot([3, -6.5], [3, 6.5], 2, ein='@Stelle')],
                 punkte=[pt(3, 4, 4, '(3 | 4)', [3.4, 4.5], ein='@Werte'), pt(3, -4, 4, '(3 | −4)', [3.4, -4.9], ein='@Werte+0.6')])),
         sz('Senkrechte',
            'Das lässt sich am Bild prüfen: Schieb eine Senkrechte über den Graphen. Trifft sie ihn überall höchstens '
            'einmal, ist es eine Funktion. Bei der Parabel stimmt das an jeder Stelle.',
            f(r'f(x) = x^2 - 5', 300, 60, ein=0.4),
            n('jede Senkrechte trifft|höchstens einmal:|Funktion', 440, 'blau', ein='@höchstens'),
            graf(W_P, kurven=[kurve(P1)],
                 figuren=[dict(art='strecke', von=['w', -6.5], bis=['w', 5.5], farbe=2, gestrichelt=True, dicke=3,
                               parameter=[['@Schieb', {'w': -3.2}], ['@jeder>', {'w': 3.2}]]),
                          dict(art='kreis', m=['w', 'w**2-5'], r=0.14, farbe=3, fuellung=1,
                               parameter=[['@Schieb', {'w': -3.2}], ['@jeder>', {'w': 3.2}]])])),
         sz('Merke',
            'Zum Mitnehmen: Eine Funktion ordnet jedem x genau ein y zu. f von x ist der Wert an der Stelle x — '
            'einsetzen, ausrechnen. Gleiche Werte bei verschiedenen x sind erlaubt, zwei Werte bei einem x nicht.',
            titel('Zum Mitnehmen', 260, 76),
            f(r'\fb{x} \longmapsto \fc{f(x)}', 400, 64, ein=0.4),
            n('jedem @\\fb{x}@ genau ein @\\fc{y}@|@f(\\fb{x})@: Wert an der Stelle @\\fb{x}@|Test: Senkrechte trifft höchstens einmal',
              540, 'blau', 42, ein='@einsetzen'),
            graf(W_P, kurven=[kurve(P1, laeufer={'bahn': [[0.6, -3], ['@Gleiche', 0], ['@nicht>', 3]], 'text': '', 'farbe': 3})])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-zuordnung'
TAB = lambda kopf, xs, ys: (r'\begin{array}{c|%s} %s & %s \\ \hline %s & %s \end{array}'
                            % ('c' * len(xs), kopf[0], ' & '.join(str(v) for v in xs), kopf[1], ' & '.join(str(v) for v in ys)))
clip('kontrolle-zuordnung', 'Funktion sehen: Kontrollfragen zur Zuordnung',
     'Fünf Fragen zum Funktionsbegriff: ein Punkt des Graphen, zwei Tabellen, eine Kurve und ein Funktionswert '
     'mit negativem Argument. Der Clip hält an, fragt und löst dann auf.',
     ['Funktion', 'Funktionswert', 'Wertetabelle', 'Kontrollfragen'], [
         sz('Frage 1',
            'Einsetzen: null Komma fünf mal vier ist zwei, minus eins gibt eins. Der Punkt ist vier, eins — '
            'zuerst die Stelle, dann der Wert.',
            f(r'f(\fb{4}) = 0.5 \cdot \fb{4} - 1 = \fc{1}', 300, 56, ein=1.0),
            n('Punkt @(\\fb{4} \\mid \\fc{1})@:|zuerst die Stelle, dann der Wert', 430, 'blau', ein='@Punkt'),
            graf(fen(-2, 7, -4, 5), kurven=[kurve('0.5*x-1', 1, ein=1.0)],
                 strecken=[lot([4, 0], [4, 1], 2, ein='@Punkt'), lot([4, 1], [0, 1], 3, ein='@Punkt')],
                 punkte=[pt(4, 1, 3, '(4 | 1)', [4.2, 0.3], ein='@Punkt')])),
         sz('Frage 2',
            'Schau auf die Zeile der x: Die Zwei steht zweimal da, einmal mit fünf, einmal mit sieben. '
            'Ein x mit zwei Werten — das ist keine Funktion.',
            f(TAB('xy', [1, 2, 2, 3], [4, 5, 7, 8]), 300, 52, ein=0.05, gegeben=True),
            f(r'\fb{x = 2}: \quad \fd{y = 5}\ \text{ und }\ \fd{y = 7}', 480, 52, ein='@zweimal'),
            n('ein @\\fb{x}@, zwei Werte:|keine Funktion', 600, 'rot', ein='@keine'),
            graf(fen(-1, 5, -1, 9), punkte=[pt(1, 4, 5, ein=1.0), pt(3, 8, 5, ein=1.0),
                                             pt(2, 5, 4, '(2 | 5)', [2.25, 4.6], ein='@zweimal'), pt(2, 7, 4, '(2 | 7)', [2.25, 6.9], ein='@zweimal')],
                 strecken=[lot([2, -1], [2, 9], 2, ein='@Werten')])),
         sz('Frage 3',
            'Hier wiederholen sich nur die Werte: Die Vier kommt zweimal vor, die Eins auch. '
            'Aber jedes x steht nur einmal da und hat genau einen Wert. Das ist eine Funktion.',
            f(TAB('xy', [-2, -1, 1, 2], [4, 1, 1, 4]), 300, 52, ein=0.05, gegeben=True),
            n('gleiche Werte @\\fc{y}@ sind erlaubt —|jedes @\\fb{x}@ kommt nur einmal vor', 480, 'gruen', ein='@jedes'),
            graf(fen(-4, 4, -2, 6), punkte=[pt(-2, 4, 1, ein=1.0), pt(-1, 1, 1, ein=1.0), pt(1, 1, 1, ein=1.0), pt(2, 4, 1, ein=1.0)],
                 strecken=[lot([-2, 4], [2, 4], 3, ein='@Vier'), lot([-1, 1], [1, 1], 3, ein='@Eins')])),
         sz('Frage 4',
            'Leg eine Senkrechte an, zum Beispiel bei x gleich eins: Sie trifft die Kurve zweimal, bei zwei und bei '
            'minus zwei. Also kein Funktionsgraph — auch wenn die Kurve wie eine Parabel aussieht.',
            n('Senkrechte bei @\\fb{x = 1}@|trifft zweimal:|keine Funktion', 300, 'rot', ein='@zweimal'),
            graf(fen(-5, 5, -5, 5), kurven=[kurve('sqrt(x+3)', 5, gegeben=True), kurve('-sqrt(x+3)', 5, gegeben=True)],
                 strecken=[lot([1, -5], [1, 5], 2, ein='@Senkrechte')],
                 punkte=[pt(1, 2, 4, '(1 | 2)', [1.3, 2.5], ein='@zweimal'), pt(1, -2, 4, '(1 | −2)', [1.3, -2.9], ein='@zweimal+0.5')])),
         sz('Frage 5',
            'Mit Klammer einsetzen: minus zwei im Quadrat ist vier. Drei mal minus zwei ist minus sechs. '
            'Vier minus sechs gibt minus zwei.',
            f(r'f(\fb{-2}) = (\fb{-2})^2 + 3 \cdot (\fb{-2})', 300, 52, ein=1.0),
            f(r'= 4 - 6 = \fc{-2}', 420, 56, ein='@mal'),
            n('negative Zahlen|in Klammern einsetzen', 540, 'blau', ein='@gibt'),
            graf(fen(-5, 3, -4, 5), kurven=[kurve('x**2+3*x', 1, ein=1.0)],
                 strecken=[lot([-2, 0], [-2, -2], 2, ein='@gibt')],
                 punkte=[pt(-2, -2, 3, '(−2 | −2)', [-2.3, -2.7], 'end', ein='@gibt')])),
         sz('Merke',
            'Zum Mitnehmen: Auf die x schauen. Jedes x braucht genau einen Wert — in der Tabelle steht es nur einmal, '
            'im Bild trifft jede Senkrechte höchstens einmal. Und beim Einsetzen: negative Zahlen in Klammern.',
            titel('Zum Mitnehmen', 260, 76),
            n('Tabelle: jedes @\\fb{x}@ nur einmal|Bild: jede Senkrechte höchstens einmal|Einsetzen: negative Zahlen in Klammern',
              400, 'blau', 42, ein='@Jedes'),
            graf(W_P, kurven=[kurve(P1)],
                 figuren=[dict(art='strecke', von=['w', -6.5], bis=['w', 5.5], farbe=2, gestrichelt=True, dicke=3,
                               parameter=[['@Bild', {'w': -3.2}], ['@Einsetzen', {'w': 3.2}]]),
                          dict(art='kreis', m=['w', 'w**2-5'], r=0.14, farbe=3, fuellung=1,
                               parameter=[['@Bild', {'w': -3.2}], ['@Einsetzen', {'w': 3.2}]])])),
     ], [
         klick('Frage 1', 'f(x) = 0.5x − 1: Tipp den Punkt des Graphen an der Stelle x = 4 ins Bild.',
               [4, 1], 'Getroffen: (4 | 1).',
               [{'bei': [1, 4], 'text': 'Vertauscht: Zuerst kommt die Stelle x, dann der Wert.',
                 'sprich': 'Vertauscht: Zuerst kommt die Stelle x, dann der Wert.'},
                {'bei': [4, 0], 'text': 'Die Stelle stimmt. Wie hoch liegt der Graph dort? Setz 4 in den Term ein.',
                 'sprich': 'Die Stelle stimmt. Wie hoch liegt der Graph dort? Setz vier in den Term ein.'},
                {'bei': [4, 3], 'text': 'Die Stelle stimmt. Rechne nochmals: Wird die 1 dazugezählt oder abgezogen?',
                 'sprich': 'Die Stelle stimmt. Rechne nochmals: Wird die Eins dazugezählt oder abgezogen?'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — setz x = 4 in den Term ein.',
               sprich='f von x gleich null Komma fünf x minus eins: Tipp den Punkt des Graphen an der Stelle x gleich vier ins Bild.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Setz x gleich vier in den Term ein.'),
         wahl('Frage 2', 'Tabelle mit x und y: eine Funktion?',
              ['nein: ein x, zwei y', 'ja: jedes y einmal', 'ja: vier Paare'], 0,
              {0: 'Richtig.',
               1: 'Auf die y kommt es nicht an. Schau auf die x.',
               2: 'Die Anzahl entscheidet nichts. Schau auf die x.'},
              sprich='Eine Tabelle mit x und y: Ist das eine Funktion?'),
         wahl('Frage 3', 'Und diese Tabelle: Funktion oder nicht?',
              ['Funktion: jedes x einmal', 'keine: die 4 doppelt', 'nicht entscheidbar'], 0,
              {0: 'Richtig.',
               1: 'Die 4 ist ein y. Dürfen sich y wiederholen?',
               2: 'Doch: Zähl für jedes x seine Werte.'},
              rueck_sprich={1: 'Die Vier ist ein y. Dürfen sich y wiederholen?',
                            2: 'Doch: Zähl für jedes x seine Werte.'}),
         wahl('Frage 4', 'Ist die Kurve ein Funktionsgraph?',
              ['nein: zwei y zu einem x', 'ja: wie eine Parabel', 'ja: ein x zu jedem y'], 0,
              {0: 'Richtig.',
               1: 'Die Form zählt nicht. Leg eine Senkrechte an.',
               2: 'Andere Richtung: Wie viele y hat ein x?'}),
         wahl('Frage 5', 'f(x) = x² + 3x. Wie gross ist f(−2)?',
              ['−2', '−10', '10'], 0,
              {0: 'Richtig.',
               1: 'Schau auf das Quadrat: Welches Vorzeichen hat (−2)²?',
               2: 'Das Quadrat stimmt. Welches Vorzeichen hat 3 · (−2)?'},
              sprich='f von x gleich x Quadrat plus drei x. Wie gross ist f von minus zwei?',
              rueck_sprich={1: 'Schau auf das Quadrat: Welches Vorzeichen hat minus zwei im Quadrat?',
                            2: 'Das Quadrat stimmt. Welches Vorzeichen hat drei mal minus zwei?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'darstellungen'
KERZE = '16-2*x'
KP = lambda farbe=1, **kw: [pt(t, 16 - 2 * t, farbe, **kw) for t in range(5)]
clip('darstellungen', 'Funktion sehen: Worte, Tabelle, Graph, Term',
     'Eine Kerze brennt ab — dieselbe Funktion in Worten, als Tabelle, als Graph und als Term h(t) = 16 − 2t. '
     'Dazu: wie eine Funktion Änderungen zeigt und warum eine Tabelle nur eine Stichprobe ist.',
     ['Darstellungsformen', 'Wertetabelle', 'Graph', 'Funktionsterm', 'Änderung'], [
         sz('In Worten',
            'Eine Kerze ist sechzehn Zentimeter hoch. Jede Stunde brennt sie zwei Zentimeter ab. '
            'Das ist eine Funktion: Zu jeder Zeit gehört genau eine Höhe. Dieselbe Funktion lässt sich auf vier Arten zeigen.',
            titel('Vier Darstellungen', 270, 76),
            n('«16 cm hoch,|pro Stunde 2 cm weniger»', 420, 'blau', 50, ein='@Kerze'),
            n('in Worten · als Tabelle|als Graph · als Term', 610, 'orange', 44, ein='@Arten'),
            graf(fen(-5, 5, -2, 18), achsen=False, raster=False, tippbar=False,
                 figuren=[dict(art='vieleck', punkte=[[-0.8, 0], [0.8, 0], [0.8, 'h'], [-0.8, 'h']], farbe=1, fuellung=0.25,
                               parameter=[['@Jede', {'h': 16}], ['@Arten>', {'h': 8}]]),
                          dict(art='kreis', m=[0, 'h+0.9'], r=0.45, farbe=2, fuellung=0.9,
                               parameter=[['@Jede', {'h': 16}], ['@Arten>', {'h': 8}]]),
                          dict(art='strecke', von=[-2.2, 0], bis=[2.2, 0], farbe=5),
                          dict(art='strecke', von=[1.8, 0], bis=[1.8, 'h'], farbe=3, dicke=3,
                               parameter=[['@Jede', {'h': 16}], ['@Arten>', {'h': 8}]]),
                          dict(art='text', bei=[2.9, 'h/2'], text='h', farbe=3, groesse=40,
                               parameter=[['@Jede', {'h': 16}], ['@Arten>', {'h': 8}]])])),
         sz('Tabelle',
            'Als Tabelle: nach null Stunden sechzehn Zentimeter, nach einer Stunde vierzehn, dann zwölf, zehn, acht. '
            'Die Tabelle gibt genaue Werte — aber nur an den Stellen, die du gewählt hast.',
            f(TAB(['t', 'h'], [0, 1, 2, 3, 4], [16, 14, 12, 10, 8]), 300, 50, ein=0.5),
            n('genaue Werte,|aber nur an einzelnen Stellen', 480, 'blau', ein='@genaue'),
            graf(W_KERZE, punkte=[pt(0, 16, 1, ein='@nach'), pt(1, 14, 1, ein='@nach#2'), pt(2, 12, 1, ein='@dann'),
                                  pt(3, 10, 1, ein='@dann+0.7'), pt(4, 8, 1, ein='@dann+1.4')])),
         sz('Graph',
            'Jedes Paar der Tabelle wird ein Punkt: nach rechts die Zeit, nach oben die Höhe. '
            'Verbunden zeigen die Punkte den Verlauf als Ganzes: Die Kerze wird gleichmässig kleiner, und nach acht Stunden ist sie abgebrannt.',
            n('nach rechts: Zeit @\\fb{t}@ in Stunden|nach oben: Höhe @\\fc{h}@ in cm', 300, 'blau', ein='@rechts'),
            n('der Verlauf als Ganzes', 490, 'blau', ein='@Verlauf'),
            graf(W_KERZE, punkte=KP() + [pt(8, 0, 3, '(8 | 0)', [7.4, -1.35], 'end', ein='@abgebrannt')],
                 kurven=[kurve(KERZE, 1, von=0, bis=8, ein='@Verbunden',
                               laeufer={'bahn': [['@gleichmässig', 0], ['@abgebrannt', 8]], 'text': '', 'farbe': 3, 'ein': '@gleichmässig'})])),
         sz('Term',
            'Und als Term: h von t gleich sechzehn minus zwei t. Die Buchstaben sind frei gewählt — h für die Höhe, t für die Zeit. '
            'Mit dem Term rechnest du jeden Wert aus, auch zwischen den Zeilen der Tabelle: '
            'Nach zwei Komma fünf Stunden sind es elf Zentimeter.',
            f(r'\fc{h}(\fb{t}) = 16 - 2\,\fb{t}', 300, 64, ein='@Term'),
            n('@\\fc{h}@: Höhe in cm, @\\fb{t}@: Zeit in Stunden', 420, 'blau', 40, ein='@Buchstaben'),
            f(r'\fc{h}(\fb{2.5}) = 16 - 2 \cdot \fb{2.5} = \fc{11}', 540, 52, ein='@sind#2'),
            graf(W_KERZE, punkte=KP() + [pt(2.5, 11, 3, '(2.5 | 11)', [2.9, 11.6], ein='@Stunden')],
                 kurven=[kurve(KERZE, 1, von=0, bis=8)],
                 strecken=[lot([2.5, 0], [2.5, 11], 2, ein='@zwischen'), lot([2.5, 11], [0, 11], 3, ein='@Stunden')])),
         sz('Änderung',
            'Eine Funktion zeigt auch, wie sich etwas ändert. Bei der Kerze: Jede Stunde mehr macht die Höhe um zwei Zentimeter kleiner — '
            'immer gleich viel.',
            f(r'\fb{t}: +1 \quad\Longrightarrow\quad \fc{h}: -2', 300, 58, ein='@Jede'),
            n('gleiche Schritte,|gleiche Änderung', 440, 'blau', ein='@immer'),
            graf(W_KERZE, kurven=[kurve(KERZE, 1, von=0, bis=8)], punkte=KP(),
                 strecken=[lot([1, 14], [2, 14], 2, ein='@Jede'), lot([2, 14], [2, 12], 3, ein='@Jede+0.5'),
                           lot([2, 12], [3, 12], 2, ein='@Höhe'), lot([3, 12], [3, 10], 3, ein='@Höhe+0.5'),
                           lot([3, 10], [4, 10], 2, ein='@immer'), lot([4, 10], [4, 8], 3, ein='@immer+0.5')])),
         sz('Anders',
            'Anders beim Quadrat: Die Fläche A von s ist s im Quadrat. Wächst die Seite von eins auf zwei, kommen drei dazu; '
            'von zwei auf drei schon fünf. Gleiche Schritte, aber immer grössere Änderung — der Graph wird steiler.',
            f(r'A(\fb{s}) = \fb{s}^2', 300, 64, ein='@Fläche'),
            f(TAB(['s', 'A'], [1, 2, 3, 4], [1, 4, 9, 16]), 430, 46, ein='@Wächst'),
            n('gleiche Schritte,|wachsende Änderung', 610, 'blau', ein='@Gleiche'),
            graf(W_QUAD, kurven=[kurve('x**2', 1, von=0, bis=4.1, ein='@Fläche')],
                 punkte=[pt(s_, s_ * s_, 1, ein='@Wächst') for s_ in (1, 2, 3, 4)],
                 strecken=[lot([1, 1], [2, 1], 2, ein='@kommen'),
                           lot([2, 1], [2, 4], 3, ein='@kommen', beschriftung='+3', beschriftung_bei=[2.2, 2.3], anker='start'),
                           lot([2, 4], [3, 4], 2, ein='@schon'),
                           lot([3, 4], [3, 9], 3, ein='@schon', beschriftung='+5', beschriftung_bei=[3.2, 6.3], anker='start')])),
         sz('Stichprobe',
            'Vorsicht mit Tabellen: Diese drei Punkte liegen auf einer Linie. Trotzdem kann der Graph dazwischen ganz anders verlaufen. '
            'Die Tabelle ist nur eine Stichprobe — sicher ist erst der Term.',
            n('drei Punkte,|viele mögliche Graphen', 300, 'rot', ein='@Trotzdem'),
            n('Tabelle = Stichprobe', 480, 'blau', ein='@Stichprobe'),
            graf(W_STICH, punkte=[pt(0, 1, 5), pt(2, 3, 5), pt(4, 5, 5)],
                 kurven=[kurve('x+1', 5, gestrichelt=True, dicke=3, ein='@Linie'),
                         kurve('x+1+1.5*sin(pi*x/2)', 1, ein='@Trotzdem')])),
         merke('Zum Mitnehmen: Worte, Tabelle, Graph und Term zeigen dieselbe Funktion. Die Tabelle gibt einzelne Werte, '
               'der Graph den Verlauf, der Term jeden Wert. Und die Buchstaben darfst du passend zur Sache wählen.',
               'Worte · Tabelle · Graph · Term|Tabelle: einzelne Werte|Graph: der Verlauf als Ganzes|Term: jeder Wert, durch Einsetzen',
               graf(W_KERZE, punkte=KP(),
                    kurven=[kurve(KERZE, 1, von=0, bis=8,
                                  laeufer={'bahn': [['@Tabelle#2', 0], ['@Buchstaben', 8]], 'text': '', 'farbe': 3})])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-darstellungen'
W_BECKEN = fen(-1, 9, -1, 7, xname='t', yname='h')
BECKEN = lambda: [dict(von=[0, 1], bis=[2, 5], farbe=1, gegeben=True), dict(von=[2, 5], bis=[5, 5], farbe=1, gegeben=True),
                  dict(von=[5, 5], bis=[8, 0], farbe=1, gegeben=True)]
clip('kontrolle-darstellungen', 'Funktion sehen: Kontrollfragen zu den Darstellungen',
     'Fünf Fragen zum Wechsel zwischen Tabelle, Graph, Term und Sachverhalt: einen Term zur Tabelle finden, '
     'einen Graphen deuten, eine Änderung vorhersagen. Der Clip hält an, fragt und löst dann auf.',
     ['Darstellungsformen', 'Wertetabelle', 'Graph deuten', 'Kontrollfragen'], [
         sz('Frage 1',
            'Bei x gleich null steht die Fünf: Sie bleibt allein stehen. Von Zeile zu Zeile kommen drei dazu: '
            'Das ist der Faktor vor x. Probe mit x gleich zwei: sechs plus fünf ist elf.',
            f(TAB(['x', 'f(x)'], [0, 1, 2, 3], [5, 8, 11, 14]), 300, 50, ein=0.05, gegeben=True),
            f(r'f(x) = 3x + 5', 480, 60, ein='@Faktor'),
            f(r'f(\fb{2}) = 6 + 5 = \fc{11}', 600, 52, ein='@Probe'),
            graf(fen(-1, 5, -2, 16, yt=[0, 5, 10, 15]),
                 punkte=[pt(x_, 3 * x_ + 5, 1, ein=1.0) for x_ in range(4)],
                 kurven=[kurve('3*x+5', 1, ein='@Faktor')])),
         sz('Frage 2',
            'Zwischen zwei und fünf verläuft der Graph waagrecht: Die Zeit läuft weiter, die Höhe bleibt bei fünf. '
            'Der Stand ändert sich nicht. Davor steigt er, danach sinkt er.',
            n('waagrecht: die Höhe|ändert sich nicht', 300, 'blau', ein='@Höhe'),
            n('davor: steigt|danach: sinkt', 480, 'blau', ein='@Davor'),
            graf(W_BECKEN, strecken=BECKEN(),
                 figuren=[dict(art='kreis', m=['w', 5], r=0.13, farbe=3, fuellung=1, ein=1.0,
                               parameter=[['@waagrecht', {'w': 2}], ['@bleibt>', {'w': 5}]])])),
         sz('Frage 3',
            'Leer heisst: Höhe null. Der Graph erreicht die t-Achse bei acht — nach acht Stunden ist das Becken leer.',
            n('leer: @\\fc{h = 0}@|bei @\\fb{t = 8}@', 300, 'blau', ein='@Graph'),
            graf(W_BECKEN, strecken=BECKEN(), punkte=[pt(8, 0, 3, '(8 | 0)', [7.2, 0.45], 'end', ein='@erreicht')])),
         sz('Frage 4',
            'Setz ein: Bei s gleich eins ist die Fläche eins, bei s gleich drei ist sie neun. '
            'Dreimal so lang gibt neunmal so gross — denn die Drei wird mitquadriert.',
            f(r'A(\fb{1}) = \fc{1} \qquad A(\fb{3}) = \fc{9}', 300, 56, ein=1.0),
            f(r'(3s)^2 = 9\,s^2', 430, 56, ein='@denn'),
            graf(fen(-0.5, 4, -0.5, 4), achsen=False, tippbar=False,
                 figuren=[dict(art='vieleck', punkte=[[0, 0], [3, 0], [3, 3], [0, 3]], farbe=1, fuellung=0.12, ein='@bei#2'),
                          dict(art='vieleck', punkte=[[0, 0], [1, 0], [1, 1], [0, 1]], farbe=2, fuellung=0.35, ein=1.0),
                          dict(art='strecke', von=[1, 0], bis=[1, 3], farbe=1, gestrichelt=True, dicke=2, ein='@Dreimal'),
                          dict(art='strecke', von=[2, 0], bis=[2, 3], farbe=1, gestrichelt=True, dicke=2, ein='@Dreimal'),
                          dict(art='strecke', von=[0, 1], bis=[3, 1], farbe=1, gestrichelt=True, dicke=2, ein='@Dreimal'),
                          dict(art='strecke', von=[0, 2], bis=[3, 2], farbe=1, gestrichelt=True, dicke=2, ein='@Dreimal'),
                          dict(art='text', bei=[0.5, -0.3], text='s = 1', farbe=2, groesse=30, ein=1.0),
                          dict(art='text', bei=[1.5, 3.3], text='s = 3', farbe=1, groesse=30, ein='@bei#2')])),
         sz('Frage 5',
            'Drei wäre richtig, wenn der Graph eine Gerade ist. Aber das sagt die Tabelle nicht: '
            'Zwischen den Stellen kann er auch anders verlaufen. Sicher ist f von eins erst mit dem Term.',
            f(TAB(['x', 'f(x)'], [0, 2, 4], [1, 5, 9]), 300, 50, ein=0.05, gegeben=True),
            n('Tabelle = Stichprobe:|dazwischen ist alles offen', 480, 'blau', ein='@Zwischen'),
            graf(fen(-1, 5, -1, 11, yt=[0, 5, 10]),
                 punkte=[pt(0, 1, 5, ein=1.0), pt(2, 5, 5, ein=1.0), pt(4, 9, 5, ein=1.0)],
                 kurven=[kurve('2*x+1', 5, gestrichelt=True, dicke=3, ein='@Gerade'),
                         kurve('2*x+1+2*sin(pi*x/2)', 1, ein='@anders')])),
         merke('Zum Mitnehmen: Beim Wechseln der Darstellung immer prüfen — mit einem Wert, der in beiden vorkommt. '
               'Am Graphen heisst waagrecht: Es ändert sich nichts. Und eine Tabelle zeigt nur ihre eigenen Zeilen.',
               'Wechsel prüfen: ein Wert in beiden|waagrecht: keine Änderung|Tabelle: nur ihre eigenen Zeilen',
               graf(W_BECKEN, strecken=[dict(von=[0, 1], bis=[2, 5], farbe=1), dict(von=[2, 5], bis=[5, 5], farbe=1),
                                        dict(von=[5, 5], bis=[8, 0], farbe=1)],
                    figuren=[dict(art='kreis', m=['w', 5], r=0.13, farbe=3, fuellung=1,
                                  parameter=[['@waagrecht', {'w': 2}], ['@nichts>', {'w': 5}]])])),
     ], [
         wahl('Frage 1', 'Welcher Term passt zur Tabelle?',
              ['f(x) = 3x + 5', 'f(x) = 5x + 3', 'f(x) = x + 5'], 0,
              {0: 'Richtig.',
               1: 'Prüf mit x = 0: Welcher Wert kommt bei deinem Term heraus?',
               2: 'Der Anfang stimmt. Um wie viel wächst der Wert von Zeile zu Zeile?'},
              rueck_sprich={1: 'Prüf mit x gleich null: Welcher Wert kommt bei deinem Term heraus?',
                            2: 'Der Anfang stimmt. Um wie viel wächst der Wert von Zeile zu Zeile?'}),
         wahl('Frage 2', 'Der Graph zeigt den Wasserstand h in einem Becken nach t Stunden. Was passiert zwischen t = 2 und t = 5?',
              ['bleibt gleich', 'Becken leer', 'steigt weiter'], 0,
              {0: 'Richtig.',
               1: 'Leer hiesse Höhe null. Wie hoch steht es hier?',
               2: 'Vergleich die Höhe bei t = 2 mit der bei t = 5.'},
              sprich='Der Graph zeigt den Wasserstand h in einem Becken nach t Stunden. Was passiert zwischen t gleich zwei und t gleich fünf?',
              rueck_sprich={1: 'Leer hiesse Höhe null. Wie hoch steht es hier?',
                            2: 'Vergleich die Höhe bei t gleich zwei mit der bei t gleich fünf.'}),
         klick('Frage 3', 'Nochmals das Becken: Tipp den Punkt des Graphen an, an dem es leer ist.',
               [8, 0], 'Getroffen: (8 | 0).',
               [{'bei': [0, 1], 'text': 'Das ist der Stand zu Beginn. Leer heisst: Höhe null.',
                 'sprich': 'Das ist der Stand zu Beginn. Leer heisst: Höhe null.'},
                {'bei': [0, 0], 'text': 'Im Ursprung liegt kein Punkt des Graphen. Wo erreicht er die Höhe null?',
                 'sprich': 'Im Ursprung liegt kein Punkt des Graphen. Wo erreicht er die Höhe null?'},
                {'bei': [5, 5], 'text': 'Dort beginnt das Wasser erst zu sinken. Leer heisst: Höhe null.',
                 'sprich': 'Dort beginnt das Wasser erst zu sinken. Leer heisst: Höhe null.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — leer heisst Höhe null.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Leer heisst Höhe null.',
               tol=0.8, eingabe=('t', 'h')),
         wahl('Frage 4', 'A(s) = s². Die Seite s wird dreimal so lang. Was passiert mit der Fläche A?',
              ['das 9-Fache', 'das 3-Fache', 'das 6-Fache'], 0,
              {0: 'Richtig.',
               1: 'Probier es aus: s = 1 und s = 3 einsetzen und vergleichen.',
               2: 'Quadrieren heisst mal sich selbst, nicht mal 2. Setz s = 1 und s = 3 ein.'},
              sprich='A von s gleich s Quadrat. Die Seite s wird dreimal so lang. Was passiert mit der Fläche A?',
              rueck_sprich={1: 'Probier es aus: s gleich eins und s gleich drei einsetzen und vergleichen.',
                            2: 'Quadrieren heisst mal sich selbst, nicht mal zwei. Setz s gleich eins und s gleich drei ein.'}),
         wahl('Frage 5', 'Wie gross ist f(1), wenn du nur diese Tabelle kennst?',
              ['nicht sicher', 'sicher 3', 'sicher 2'], 0,
              {0: 'Richtig.',
               1: '3 passt, wenn der Graph eine Gerade ist. Sagt die Tabelle das?',
               2: 'Sagt die Tabelle überhaupt etwas über die Stelle x = 1?'},
              sprich='Wie gross ist f von eins, wenn du nur diese Tabelle kennst?',
              rueck_sprich={1: 'Drei passt, wenn der Graph eine Gerade ist. Sagt die Tabelle das?',
                            2: 'Sagt die Tabelle überhaupt etwas über die Stelle x gleich eins?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
CLIP = 'definitionsmenge'
W_D1 = fen(-5, 7, -4, 5)
W_D2 = fen(-5, 7, -7, 7, yt=[-5, 5])
W_W = fen(-4, 6, -3, 9)                                            # ganzzahlige y-Teilung: −1 und 7 sind ablesbar
WF = '0.5*w**2-1'
UNTEN = '0.5*((w-abs(w))/2)**2-1'                    # tiefster bisher erreichter Wert auf dem Weg von −2 nach w
OBEN = '(1+(0.5*w**2-1)+abs(1-(0.5*w**2-1)))/2'      # höchster bisher erreichter Wert: max(1, f(w))
WEG = lambda: [['@läuft', {'w': -2}], ['@sinkt>+0.3', {'w': 0}], ['@sieben>', {'w': 4}]]
clip('definitionsmenge', 'Funktion sehen: was hinein darf, was herauskommt',
     'Definitionsmenge und Wertemenge: Was Wurzel, Nenner und Sachverhalt verbieten — und warum die Wertemenge '
     'nicht immer an den Rändern endet.',
     ['Definitionsmenge', 'Wertemenge', 'Wurzel', 'Nenner', 'Intervall'], [
         sz('Wurzel',
            'Nicht jede Zahl darf in jede Funktion. Die Wurzel aus x plus zwei gibt es nur, wenn unter der Wurzel nichts Negatives steht. '
            'Also muss x mindestens minus zwei sein. Der Graph beginnt dort — links davon gibt es ihn nicht.',
            titel('Was darf hinein?', 260, 76),
            f(r'f(x) = \sqrt{x + 2}', 400, 58, ein='@Wurzel'),
            f(r'x + 2 \geq 0 \;\Longrightarrow\; \fb{x \geq -2}', 520, 50, ein='@Also'),
            f(r'\fb{D = [-2;\, \infty[}', 640, 56, ein='@beginnt'),
            graf(W_D1, kurven=[kurve('sqrt(x+2)', 1, ein='@Wurzel+1.0')],
                 figuren=[balken([-2, 0], [7, 0], 2, ein='@beginnt')],
                 punkte=[pt(-2, 0, 2, '−2', [-2, -0.75], 'middle', ein='@beginnt')])),
         sz('Nenner',
            'Beim Bruch sechs durch x minus eins ist es der Nenner: Er darf nicht null sein. Nur die Eins ist verboten. '
            'Der Graph hat dort eine Lücke — links und rechts davon ist alles erlaubt.',
            f(r'g(x) = \dfrac{6}{x - 1}', 310, 58, ein=0.4),
            f(r'x - 1 \neq 0 \;\Longrightarrow\; \fb{x \neq 1}', 470, 50, ein='@Nenner'),
            f(r'\fb{D = \mathbb{R} \setminus \{1\}}', 590, 56, ein='@verboten'),
            graf(W_D2, kurven=[kurve('6/(x-1)', 1, von=-5, bis=0.2), kurve('6/(x-1)', 1, von=1.8, bis=7)],
                 strecken=[lot([1, -7], [1, 7], 4, ein='@verboten')],
                 figuren=[balken([-5, 0], [0.85, 0], 2, ein='@Lücke'), balken([1.15, 0], [7, 0], 2, ein='@Lücke')])),
         sz('Sachverhalt',
            'Auch die Sache schränkt ein. Die Kerze mit h von t gleich sechzehn minus zwei t brennt von null bis acht Stunden. '
            'Davor und danach hat der Term zwar Werte, aber keinen Sinn.',
            f(r'h(t) = 16 - 2t', 300, 60, ein=0.4),
            f(r'\fb{D = [0;\, 8]}', 430, 56, ein='@brennt'),
            n('der Term rechnet weiter —|die Kerze nicht', 560, 'blau', ein='@Davor'),
            graf(fen(-3, 11, -6, 20, xt=[0, 4, 8], yt=[0, 8, 16], xname='t', yname='h'),
                 kurven=[kurve('16-2*x', 5, gestrichelt=True, dicke=3, ein='@Davor'), kurve('16-2*x', 1, von=0, bis=8)],
                 figuren=[balken([0, 0], [8, 0], 2, ein='@brennt')])),
         sz('Wertemenge',
            'Die Wertemenge sammelt alle Funktionswerte. Bei null Komma fünf x Quadrat minus eins auf dem Intervall von minus zwei bis vier '
            'läuft der Punkt den Graphen ab: Er sinkt bis minus eins und steigt dann bis sieben.',
            f(r'f(x) = 0.5x^2 - 1', 300, 54, ein=0.4),
            f(r'\fb{D = [-2;\, 4]}', 410, 54, ein='@Intervall'),
            n('@\\fc{W}@: alle Werte, die vorkommen', 530, 'gruen', ein='@läuft'),
            graf(W_W, kurven=[kurve('0.5*x**2-1', 1, von=-2, bis=4)],
                 punkte=[pt(-2, 1, 1), pt(4, 7, 1),
                         pt(0, -1, 3, '−1', [0.45, -1.75], ein='@sinkt>+0.3'), pt(0, 7, 3, '7', [0.45, 7.35], ein='@sieben>')],
                 figuren=[balken([-2, 0], [4, 0], 2, ein='@Intervall'),
                          dict(art='strecke', von=[0, UNTEN], bis=[0, OBEN], farbe=3, dicke=11, deckkraft=0.75, ein='@läuft', parameter=WEG()),
                          dict(art='strecke', von=['w', WF], bis=[0, WF], farbe=3, gestrichelt=True, dicke=2, ein='@läuft', parameter=WEG()),
                          dict(art='kreis', m=['w', WF], r=0.16, farbe=3, fuellung=1, ein='@läuft', parameter=WEG())])),
         sz('Randwerte',
            'Achtung: Die Wertemenge geht von minus eins bis sieben — nicht von eins bis sieben. '
            'Der tiefste Punkt liegt nicht am Rand, sondern mitten im Intervall.',
            f(r'\fc{W = [-1;\, 7]}', 300, 60, ein=0.5),
            f(r'\fd{\text{nicht } [f(-2);\, f(4)] = [1;\, 7]}', 430, 44, ein='@nicht'),
            n('tiefster Punkt bei @\\fb{x = 0}@,|mitten in @\\fb{D}@', 550, 'blau', ein='@tiefste'),
            graf(W_W, kurven=[kurve('0.5*x**2-1', 1, von=-2, bis=4)],
                 punkte=[pt(-2, 1, 1, '(−2 | 1)', [-2.2, 1.7], 'end'), pt(4, 7, 1, '(4 | 7)', [3.8, 7.5], 'end'),
                         pt(0, -1, 3, '(0 | −1)', [0.3, -1.8], ein='@tiefste')],
                 figuren=[balken([-2, 0], [4, 0], 2), balken([0, -1], [0, 7], 3)])),
         sz('Schreibweise',
            'Zusammen schreibt man: f bildet D nach W ab, und x wird abgebildet auf f von x. '
            'Die Definitionsmenge steht vor dem Pfeil, die Wertemenge dahinter.',
            f(r'f\colon \fb{D} \to \fc{W}', 320, 70, ein='@bildet'),
            f(r'\fb{x} \mapsto \fc{f(x)}', 460, 64, ein='@wird'),
            n('@\\fb{D}@: was hinein darf|@\\fc{W}@: was herauskommt', 590, 'blau', ein='@Definitionsmenge'),
            graf(W_W, kurven=[kurve('0.5*x**2-1', 1, von=-2, bis=4)],
                 figuren=[balken([-2, 0], [4, 0], 2), balken([0, -1], [0, 7], 3),
                          dict(art='strecke', von=['w', 0], bis=['w', WF], farbe=2, gestrichelt=True, dicke=2,
                               parameter=[['@bildet', {'w': -2}], ['@dahinter>', {'w': 4}]]),
                          dict(art='strecke', von=['w', WF], bis=[0, WF], farbe=3, gestrichelt=True, dicke=2,
                               parameter=[['@bildet', {'w': -2}], ['@dahinter>', {'w': 4}]]),
                          dict(art='kreis', m=['w', WF], r=0.16, farbe=1, fuellung=1,
                               parameter=[['@bildet', {'w': -2}], ['@dahinter>', {'w': 4}]])])),
         merke('Zum Mitnehmen: Die Definitionsmenge sagt, was hinein darf — Nenner nicht null, nichts Negatives unter der Wurzel, '
               'und was zur Sache passt. Die Wertemenge sagt, was herauskommt: alle Höhen, die der Graph erreicht.',
               '@\\fb{D}@: Nenner @\\neq 0@, unter der Wurzel @\\geq 0@,|und was zur Sache passt|@\\fc{W}@: alle Höhen,|die der Graph erreicht',
               graf(W_W, kurven=[kurve('0.5*x**2-1', 1, von=-2, bis=4)],
                    figuren=[balken([-2, 0], [4, 0], 2, ein='@Definitionsmenge'), balken([0, -1], [0, 7], 3, ein='@Wertemenge'),
                             dict(art='kreis', m=['w', WF], r=0.16, farbe=3, fuellung=1, ein='@Wertemenge',
                                  parameter=[['@Wertemenge', {'w': -2}], ['@Höhen', {'w': 0}], ['@erreicht>', {'w': 4}]])])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-definitionsmenge'
BOGEN = '-(x-1)**2+3'
clip('kontrolle-definitionsmenge', 'Funktion sehen: Kontrollfragen zu D und W',
     'Fünf Fragen zu Definitionsmenge und Wertemenge: Nenner, Wurzel, ein Graph über einem Intervall und ein Sachverhalt. '
     'Der Clip hält an, fragt und löst dann auf.',
     ['Definitionsmenge', 'Wertemenge', 'Intervall', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Nenner x plus zwei wird null bei x gleich minus zwei. Nur diese Stelle ist verboten: '
            'D ist die Menge der reellen Zahlen ohne minus zwei.',
            f(r'x + 2 = 0 \iff \fb{x = -2}', 300, 56, ein=1.0),
            f(r'\fb{D = \mathbb{R} \setminus \{-2\}}', 430, 56, ein='@verboten'),
            graf(fen(-8, 4, -7, 7, yt=[-5, 5]), kurven=[kurve('5/(x+2)', 1, von=-8, bis=-2.75, ein=1.0), kurve('5/(x+2)', 1, von=-1.25, bis=4, ein=1.0)],
                 strecken=[lot([-2, -7], [-2, 7], 4, ein='@verboten')])),
         sz('Frage 2',
            'Unter der Wurzel darf nichts Negatives stehen: x minus drei muss mindestens null sein, also x mindestens drei. '
            'Die Drei selbst gehört dazu, denn die Wurzel aus null ist null.',
            f(r'x - 3 \geq 0 \iff \fb{x \geq 3}', 300, 56, ein=1.0),
            f(r'\fb{D = [3;\, \infty[}', 430, 56, ein='@gehört'),
            graf(fen(-2, 10, -4, 5), kurven=[kurve('sqrt(x-3)', 1, ein=1.0)],
                 figuren=[balken([3, 0], [10, 0], 2, ein='@also')],
                 punkte=[pt(3, 0, 2, '3', [3, -0.75], 'middle', ein='@gehört')])),
         sz('Frage 3',
            'Der höchste Punkt liegt bei eins, drei. Seine Höhe drei ist der grösste Funktionswert. '
            'Der kleinste ist minus eins, an beiden Enden. Also reicht die Wertemenge von minus eins bis drei.',
            n('grösster Wert @\\fc{3}@,|kleinster Wert @\\fc{-1}@', 300, 'blau', ein='@Höhe'),
            f(r'\fc{W = [-1;\, 3]}', 470, 60, ein='@Also'),
            graf(fen(-3, 5, -3, 5), kurven=[kurve(BOGEN, 1, von=-1, bis=3, gegeben=True)],
                 punkte=[pt(-1, -1, 1, gegeben=True), pt(3, -1, 1, gegeben=True), pt(1, 3, 3, '(1 | 3)', [1.3, 3.5], ein=1.0)],
                 strecken=[lot([1, 3], [0, 3], 3, ein='@Höhe'), lot([-1, -1], [0, -1], 3, ein='@kleinste')],
                 figuren=[balken([0, -1], [0, 3], 3, ein='@Also')])),
         sz('Frage 4',
            'An den Rändern stehen vier und neun. Aber dazwischen liegt die Null, und dort ist x Quadrat null — tiefer geht es nicht. '
            'Die Wertemenge reicht von null bis neun.',
            f(r'g(-2) = 4, \quad g(3) = 9, \quad g(0) = \fc{0}', 300, 46, ein=1.0),
            f(r'\fc{W = [0;\, 9]}', 430, 60, ein='@reicht'),
            graf(fen(-4, 5, -2, 11, yt=[0, 5, 10]), kurven=[kurve('x**2', 1, von=-2, bis=3, ein=1.0)],
                 punkte=[pt(-2, 4, 1, ein=1.0), pt(3, 9, 1, ein=1.0), pt(0, 0, 3, ein='@dazwischen')],
                 figuren=[balken([-2, 0], [3, 0], 2, gegeben=True), balken([0, 0], [0, 9], 3, ein='@reicht')])),
         sz('Frage 5',
            'Die Zeit beginnt bei null und endet bei zehn Stunden: D ist das Intervall von null bis zehn. '
            'Die Kosten laufen dabei von null bis zwanzig Franken — das ist die Wertemenge.',
            f(r'\fb{D = [0;\, 10]}', 300, 58, ein=1.0),
            f(r'\fc{W = [0;\, 20]}', 430, 58, ein='@Kosten'),
            graf(fen(-2, 13, -4, 26, xt=[0, 5, 10], yt=[0, 10, 20], xname='t', yname='K'),
                 kurven=[kurve('2*x', 1, von=0, bis=10, ein=1.0)],
                 figuren=[balken([0, 0], [10, 0], 2, ein='@Intervall'), balken([0, 0], [0, 20], 3, ein='@Kosten')],
                 punkte=[pt(10, 20, 1, '(10 | 20)', [9.6, 21.3], 'end', ein='@Kosten')])),
         merke('Zum Mitnehmen: Für die Definitionsmenge Nenner und Wurzel prüfen — und die Grenze selbst einsetzen. '
               'Für die Wertemenge nicht nur die Ränder anschauen, sondern den ganzen Graphen.',
               '@\\fb{D}@: Nenner und Wurzel prüfen,|die Grenze selbst einsetzen|@\\fc{W}@: den ganzen Graphen anschauen,|nicht nur die Ränder',
               graf(fen(-3, 5, -3, 5), kurven=[kurve(BOGEN, 1, von=-1, bis=3)],
                    figuren=[balken([-1, 0], [3, 0], 2, ein='@Definitionsmenge'), balken([0, -1], [0, 3], 3, ein='@Wertemenge'),
                             dict(art='kreis', m=['w', '-(w-1)**2+3'], r=0.13, farbe=3, fuellung=1, ein='@Wertemenge',
                                  parameter=[['@Wertemenge', {'w': -1}], ['@Graphen>', {'w': 3}]])])),
     ], [
         wahl('Frage 1', 'f(x) = 5/(x + 2): Welche Zahl gehört nicht zur Definitionsmenge?',
              ['−2', '2', '0'], 0,
              {0: 'Richtig.',
               1: 'Setz 2 ein: Wird der Nenner dann null?',
               2: 'Setz 0 ein: Der Nenner ist dann 2 — erlaubt. Wann wird er null?'},
              sprich='f von x gleich fünf durch Klammer x plus zwei: Welche Zahl gehört nicht zur Definitionsmenge?',
              rueck_sprich={1: 'Setz zwei ein: Wird der Nenner dann null?',
                            2: 'Setz null ein: Der Nenner ist dann zwei, das ist erlaubt. Wann wird er null?'}, dreh_um=0),
         wahl('Frage 2', 'g(x) = √(x − 3): Welche Definitionsmenge ist richtig?',
              ['[3; ∞[', ']3; ∞[', ']−∞; 3]'], 0,
              {0: 'Richtig.',
               1: 'Prüf die Grenze selbst: Gibt es die Wurzel aus null?',
               2: 'Setz eine Zahl aus deiner Menge ein, etwa 0: Was steht dann unter der Wurzel?'},
              sprich='g von x gleich Wurzel aus x minus drei: Welche Definitionsmenge ist richtig?',
              rueck_sprich={1: 'Prüf die Grenze selbst: Gibt es die Wurzel aus null?',
                            2: 'Setz eine Zahl aus deiner Menge ein, etwa null: Was steht dann unter der Wurzel?'}, dreh_um=2),
         klick('Frage 3', 'Der Graph ist nur über D = [−1; 3] gezeichnet. Tipp seinen höchsten Punkt an.',
               [1, 3], 'Getroffen: (1 | 3).',
               [{'bei': [3, -1], 'text': 'Das ist ein Endpunkt — dort liegt der Graph am tiefsten.',
                 'sprich': 'Das ist ein Endpunkt. Dort liegt der Graph am tiefsten.'},
                {'bei': [-1, -1], 'text': 'Das ist ein Endpunkt — dort liegt der Graph am tiefsten.',
                 'sprich': 'Das ist ein Endpunkt. Dort liegt der Graph am tiefsten.'},
                {'bei': [0, 3], 'text': 'Die Höhe stimmt. Aber der Punkt soll auf dem Graphen liegen.',
                 'sprich': 'Die Höhe stimmt. Aber der Punkt soll auf dem Graphen liegen.'}],
               'Nicht ganz. Der grüne Kreis zeigt den höchsten Punkt des Graphen.',
               sprich='Der Graph ist nur über dem Intervall von minus eins bis drei gezeichnet. Tipp seinen höchsten Punkt an.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt den höchsten Punkt des Graphen.'),
         wahl('Frage 4', 'g(x) = x² mit D = [−2; 3] (orange im Bild): Welche Wertemenge hat g?',
              ['[0; 9]', '[4; 9]', '[−2; 3]'], 0,
              {0: 'Richtig.',
               1: 'Das sind die Werte an den Rändern. Liegt dazwischen ein tieferer Punkt?',
               2: 'Das ist die Definitionsmenge. Gefragt sind die Werte, die herauskommen.'},
              sprich='g von x gleich x Quadrat auf dem Intervall von minus zwei bis drei, orange im Bild: Welche Wertemenge hat g?',
              rueck_sprich={1: 'Das sind die Werte an den Rändern. Liegt dazwischen ein tieferer Punkt?',
                            2: 'Das ist die Definitionsmenge. Gefragt sind die Werte, die herauskommen.'}),
         wahl('Frage 5', 'Ein Parkhaus verlangt 2 CHF pro Stunde, höchstens 10 Stunden lang: K(t) = 2t. Welche Definitionsmenge passt zur Sache?',
              ['[0; 10]', 'alle reellen Zahlen', '[0; 20]'], 0,
              {0: 'Richtig.',
               1: 'Kann man −3 Stunden parkieren?',
               2: '20 sind die Kosten. Gefragt sind die Zeiten t.'},
              sprich='Ein Parkhaus verlangt zwei Franken pro Stunde, höchstens zehn Stunden lang: K von t gleich zwei t. Welche Definitionsmenge passt zur Sache?',
              rueck_sprich={1: 'Kann man minus drei Stunden parkieren?',
                            2: 'Zwanzig sind die Kosten. Gefragt sind die Zeiten t.'}, dreh_um=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
CLIP = 'gleichung-sehen'
G4 = 'x**2-2*x-3'
SCHN = lambda besch=True: {'kurve': 0, 'farbe': 2, 'beschriftung': besch}
clip('gleichung-sehen', 'Funktion sehen: eine Gleichung ist eine Höhe',
     'Die Gleichung f(x) = c als Schnitt des Graphen mit einer Waagrechten: zwei, eine oder keine Lösung. '
     'Nullstellen als Sonderfall c = 0 — und der Unterschied zum y-Achsenabschnitt.',
     ['Gleichung grafisch', 'Nullstelle', 'y-Achsenabschnitt', 'Lösungsmenge', 'Waagrechte'], [
         sz('Eine Frage',
            'Die Gleichung x Quadrat minus zwei x minus drei gleich fünf fragt: An welchen Stellen hat die Funktion f den Wert fünf? '
            'Der Graph antwortet mit einem Blick: Zeichne die Waagrechte auf der Höhe fünf. Sie schneidet ihn bei minus zwei und bei vier.',
            f(r'\fa{x^2 - 2x - 3} = \fc{5}', 300, 58, ein=0.5),
            f(r'\fa{f(x)} = \fc{5}', 420, 60, ein='@fragt'),
            f(r'\mathbb{L} = \{\fb{-2};\, \fb{4}\}', 540, 56, ein='@schneidet'),
            graf(W_GL, kurven=[kurve(G4, 1, ein=0.3)],
                 geraden=[ger(0, 5, 3, ein='@Waagrechte')],
                 strecken=[lot([-2, 5], [-2, 0], 2, ein='@schneidet'), lot([4, 5], [4, 0], 2, ein='@schneidet+0.5')],
                 punkte=[pt(-2, 5, 5, ein='@schneidet'), pt(4, 5, 5, ein='@schneidet+0.5'),
                         pt(-2, 0, 2, '−2', [-2, -1.6], 'middle', ein='@schneidet'), pt(4, 0, 2, '4', [4, -1.6], 'middle', ein='@schneidet+0.5')])),
         sz('Die Höhe wandert',
            'Ändere die Höhe, und die Lösungen wandern mit. Tiefer rücken sie zusammen. '
            'Auf der Höhe minus vier bleibt nur noch eine: x gleich eins. Und noch tiefer gibt es keine mehr.',
            f(r'\fa{f(x)} = \fc{c}', 300, 64, ein=0.4),
            n('zwei Lösungen', 430, 'blau', ein='@wandern'),
            n('eine Lösung: @\\fb{x = 1}@', 520, 'blau', ein='@bleibt'),
            n('keine Lösung: @\\mathbb{L} = \\{\\,\\}@', 610, 'rot', ein='@keine'),
            graf(W_GL, kurven=[kurve(G4, 1)],
                 geraden=[bew([['@Tiefer', 0, 5], ['@Auf+0.8', 0, -4], ['@noch#2', 0, -4], ['@keine', 0, -5.5]], 3, schnitte=SCHN(False))],
                 punkte=[pt(1, -4, 2, '(1 | −4)', [1.45, -4.75], ein='@bleibt')])),
         sz('Nullstellen',
            'Die wichtigste Höhe ist null: Dann liegt die Waagrechte auf der x-Achse. Die Lösungen von f von x gleich null heissen Nullstellen. '
            'Hier sind es minus eins und drei — nachgerechnet: neun minus sechs minus drei ist null.',
            f(r'\fa{f(x)} = \fc{0}', 300, 64, ein=0.4),
            f(r'\text{Nullstellen: } \fb{x_1 = -1},\ \fb{x_2 = 3}', 430, 48, ein='@Hier'),
            f(r'f(\fb{3}) = 9 - 6 - 3 = \fc{0}', 550, 50, ein='@nachgerechnet'),
            graf(W_GL, kurven=[kurve(G4, 1)],
                 geraden=[bew([['@wichtigste', 0, 5], ['@liegt>', 0, 0]], 3, schnitte=SCHN(False))],
                 punkte=[pt(-1, 0, 2, '(−1 | 0)', [-1.3, 0.7], 'end', ein='@Hier'), pt(3, 0, 2, '(3 | 0)', [3.3, 0.7], ein='@Hier+0.8')])),
         sz('y-Achsenabschnitt',
            'Nicht verwechseln: Der y-Achsenabschnitt ist f von null. Dafür setzt du x gleich null ein und erhältst minus drei. '
            'Die Nullstellen liegen auf der x-Achse, der y-Achsenabschnitt auf der y-Achse.',
            f(r'f(\fb{0}) = \fc{-3}', 300, 64, ein='@setzt'),
            n('Nullstelle: @f(x) = 0@ setzen,|nach @x@ auflösen', 430, 'blau', 40, ein='@Nullstellen'),
            n('@y@-Achsenabschnitt:|@x = 0@ einsetzen', 590, 'gruen', 40, ein='@yAchsenabschnitt#2'),
            graf(W_GL, kurven=[kurve(G4, 1)],
                 punkte=[pt(-1, 0, 2, '(−1 | 0)', [-1.3, 0.7], 'end', ein='@Nullstellen'), pt(3, 0, 2, '(3 | 0)', [3.3, 0.7], ein='@Nullstellen'),
                         pt(0, -3, 3, '(0 | −3)', [0.35, -3.2], ein='@setzt')])),
         sz('Jede Gleichung',
            'So lässt sich jede Gleichung sehen. x Quadrat gleich zwei x plus drei: Bring alles auf eine Seite, und es steht wieder '
            'x Quadrat minus zwei x minus drei gleich null da. Die Lösungen sind die Nullstellen von f: minus eins und drei.',
            f(r'x^2 = 2x + 3', 300, 60, ein='@Quadrat'),
            f(r'\fa{x^2 - 2x - 3} = 0', 420, 60, ein='@Bring'),
            f(r'\mathbb{L} = \{\fb{-1};\, \fb{3}\}', 540, 58, ein='@von+0.5'),
            graf(W_GL, kurven=[kurve(G4, 1, laeufer={'bahn': [['@Bring', -2.5], ['@Lösungen', -1], ['@Lösungen+1.6', -1], ['@drei#3>', 3]],
                                                    'text': '', 'farbe': 3, 'ein': '@Bring'})],
                 punkte=[pt(-1, 0, 2, ein='@von+0.5'), pt(3, 0, 2, ein='@von+1.6')])),
         merke('Zum Mitnehmen: Eine Gleichung f von x gleich c ist eine Höhe. Die Schnittstellen der Waagrechten mit dem Graphen '
               'sind die Lösungen — bei dieser Parabel zwei, eine oder keine. Für c gleich null heissen sie Nullstellen.',
               '@\\fa{f(x)} = \\fc{c}@: Waagrechte auf der Höhe @\\fc{c}@|so viele Lösungen wie Schnittstellen|@\\fc{c} = 0@: Nullstellen',
               graf(W_GL, kurven=[kurve(G4, 1)],
                    geraden=[bew([['@Höhe', 0, 5], ['@Lösungen', 0, 2], ['@keine', 0, -5.5], ['@Für', 0, -5.5], ['@Nullstellen', 0, 0]], 3,
                                 schnitte=SCHN(False))])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-gleichung-sehen'
H8 = '-x**2+4*x'
W_H8 = fen(-2, 6, -3, 6.5)
clip('kontrolle-gleichung-sehen', 'Funktion sehen: Kontrollfragen zu Gleichung und Graph',
     'Fünf Fragen zu Nullstellen, y-Achsenabschnitt und der Anzahl Lösungen von f(x) = c am Graphen. '
     'Der Clip hält an, fragt und löst dann auf.',
     ['Nullstelle', 'y-Achsenabschnitt', 'Gleichung grafisch', 'Kontrollfragen'], [
         sz('Frage 1',
            'Nullstellen sind die Stellen, an denen der Graph die x-Achse trifft. Rechts vom Ursprung ist das bei vier. '
            'Die zweite liegt bei minus zwei. Der Punkt auf der y-Achse ist der y-Achsenabschnitt minus vier.',
            n('Nullstellen: @\\fb{-2}@ und @\\fb{4}@', 300, 'blau', ein='@zweite'),
            n('@y@-Achsenabschnitt: @\\fc{-4}@', 420, 'gruen', ein='@Punkt'),
            graf(fen(-5, 7, -6, 6), kurven=[kurve('0.5*x**2-x-4', 1, gegeben=True)],
                 punkte=[pt(4, 0, 2, '(4 | 0)', [4.3, 0.7], ein=1.0), pt(-2, 0, 2, '(−2 | 0)', [-2.3, 0.7], 'end', ein='@zweite'),
                         pt(0, -4, 3, '(0 | −4)', [0.4, -4.0], ein='@Punkt')])),
         sz('Frage 2',
            'Die Waagrechte auf der Höhe drei trifft den Graphen zweimal: bei eins und bei drei. '
            'Probe mit eins: minus eins plus vier gibt drei.',
            f(r'\mathbb{L} = \{\fb{1};\, \fb{3}\}', 300, 60, ein=1.0),
            f(r'f(\fb{1}) = -1 + 4 = \fc{3}', 430, 54, ein='@Probe'),
            graf(W_H8, kurven=[kurve(H8, 1, gegeben=True)], geraden=[ger(0, 3, 3, gegeben=True)],
                 strecken=[lot([1, 3], [1, 0], 2, ein=1.0), lot([3, 3], [3, 0], 2, ein=1.0)],
                 punkte=[pt(1, 3, 5, ein=1.0), pt(3, 3, 5, ein=1.0),
                         pt(1, 0, 2, '1', [1, -1.0], 'middle', ein=1.0), pt(3, 0, 2, '3', [3, -1.0], 'middle', ein=1.0)])),
         sz('Frage 3',
            'Der höchste Punkt des Graphen liegt auf der Höhe vier. Die Waagrechte bei fünf liegt darüber und trifft ihn nie: '
            'Die Lösungsmenge ist leer.',
            f(r'f(x) = 5: \quad \mathbb{L} = \{\,\}', 300, 58, ein='@Lösungsmenge'),
            n('höchster Punkt auf der Höhe 4:|darüber trifft keine Waagrechte', 430, 'blau', ein='@darüber'),
            graf(W_H8, kurven=[kurve(H8, 1, gegeben=True)],
                 geraden=[bew([[1.0, 0, 3], ['@Waagrechte', 0, 3], ['@darüber>', 0, 5]], 3, ein=1.0, schnitte=SCHN(False))],
                 punkte=[pt(2, 4, 5, '(2 | 4)', [2.3, 4.4], ein='@liegt')])),
         sz('Frage 4',
            'Für die Nullstelle setzt du den Term gleich null: drei x minus sechs gleich null, also x gleich zwei. '
            'Die Minus sechs ist etwas anderes — der y-Achsenabschnitt.',
            f(r'3x - 6 = 0 \iff \fb{x = 2}', 300, 56, ein=1.0),
            n('@f(0) = \\fc{-6}@: @y@-Achsenabschnitt', 430, 'gruen', ein='@anderes'),
            graf(fen(-3, 6, -8, 5, yt=[-6, -3, 0, 3]), kurven=[kurve('3*x-6', 1, ein=1.0)],
                 punkte=[pt(2, 0, 2, '(2 | 0)', [2.5, -1.2], ein='@also'), pt(0, -6, 3, '(0 | −6)', [0.35, -6.3], ein='@anderes')])),
         sz('Frage 5',
            'Alles auf eine Seite: x Quadrat minus zwei x minus acht gleich null. Das ist f von x gleich null — gesucht sind die Nullstellen. '
            'Sie liegen bei minus zwei und vier.',
            f(r'x^2 - 2x - 8 = 0', 300, 58, ein=1.0),
            f(r'\mathbb{L} = \{\fb{-2};\, \fb{4}\}', 430, 58, ein='@liegen'),
            graf(fen(-5, 7, -10, 8, yt=[-8, -4, 0, 4]), kurven=[kurve('x**2-2*x-8', 1, ein=1.0)],
                 punkte=[pt(-2, 0, 2, '(−2 | 0)', [-2.3, 0.9], 'end', ein='@liegen'), pt(4, 0, 2, '(4 | 0)', [4.3, 0.9], ein='@liegen')])),
         merke('Zum Mitnehmen: Nullstelle heisst f von x gleich null und liegt auf der x-Achse. '
               'Der y-Achsenabschnitt heisst f von null und liegt auf der y-Achse. Und die Anzahl der Lösungen siehst du an der Waagrechten.',
               'Nullstelle: @f(x) = 0@, auf der @x@-Achse|@y@-Achsenabschnitt: @f(0)@, auf der @y@-Achse|Anzahl Lösungen: an der Waagrechten',
               graf(W_H8, kurven=[kurve(H8, 1)],
                    geraden=[bew([['@Anzahl', 0, 0], ['@Waagrechten>', 0, 5]], 3, schnitte=SCHN(False))],
                    punkte=[pt(0, 0, 2, ein='@Nullstelle'), pt(4, 0, 2, ein='@Nullstelle')])),
     ], [
         klick('Frage 1', 'Der Graph von f ist gezeichnet. Tipp die positive Nullstelle an.',
               [4, 0], 'Getroffen: Die Nullstelle ist x = 4, der Punkt (4 | 0).',
               [{'bei': [-2, 0], 'text': 'Das ist auch eine Nullstelle — aber die negative.',
                 'sprich': 'Das ist auch eine Nullstelle, aber die negative.'},
                {'bei': [0, -4], 'text': 'Das ist der y-Achsenabschnitt: Dort ist x = 0, nicht f(x) = 0.',
                 'sprich': 'Das ist der y-Achsenabschnitt: Dort ist x gleich null, nicht f von x gleich null.'},
                {'bei': [1, -4.5], 'text': 'Das ist der tiefste Punkt. Eine Nullstelle liegt auf der x-Achse.',
                 'sprich': 'Das ist der tiefste Punkt. Eine Nullstelle liegt auf der x-Achse.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — Nullstellen liegen auf der x-Achse.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Nullstellen liegen auf der x-Achse.', tol=0.8),
         wahl('Frage 2', 'Im Bild: der Graph von f und die Waagrechte y = 3. Welche Lösungen hat f(x) = 3?',
              ['x = 1 und x = 3', 'x = 0 und x = 4', 'nur x = 2'], 0,
              {0: 'Richtig.',
               1: 'Das sind die Nullstellen, also die Lösungen von f(x) = 0. Gefragt ist die Höhe 3.',
               2: 'Bei x = 2 liegt der höchste Punkt. Wo trifft die Waagrechte den Graphen?'},
              sprich='Im Bild: der Graph von f und die Waagrechte y gleich drei. Welche Lösungen hat f von x gleich drei?',
              rueck_sprich={1: 'Das sind die Nullstellen, also die Lösungen von f von x gleich null. Gefragt ist die Höhe drei.',
                            2: 'Bei x gleich zwei liegt der höchste Punkt. Wo trifft die Waagrechte den Graphen?'}),
         wahl('Frage 3', 'Wie viele Lösungen hat f(x) = 5 beim Graphen im Bild?',
              ['keine', 'genau eine', 'zwei'], 0,
              {0: 'Richtig.',
               1: 'Wie hoch liegt der höchste Punkt des Graphen? Vergleich mit 5.',
               2: 'Zwei sind es nur unterhalb des höchsten Punkts. Wie hoch liegt er?'},
              sprich='Wie viele Lösungen hat f von x gleich fünf beim Graphen im Bild?',
              rueck_sprich={1: 'Wie hoch liegt der höchste Punkt des Graphen? Vergleich mit fünf.',
                            2: 'Zwei sind es nur unterhalb des höchsten Punkts. Wie hoch liegt er?'}),
         wahl('Frage 4', 'f(x) = 3x − 6: An welcher Stelle liegt die Nullstelle?',
              ['x = 2', 'x = −6', 'x = 6'], 0,
              {0: 'Richtig.',
               1: '−6 ist f(0), der y-Achsenabschnitt. Für die Nullstelle wird f(x) = 0 gesetzt.',
               2: 'Setz 6 ein: Kommt null heraus?'},
              sprich='f von x gleich drei x minus sechs: An welcher Stelle liegt die Nullstelle?',
              rueck_sprich={1: 'Minus sechs ist f von null, der y-Achsenabschnitt. Für die Nullstelle wird f von x gleich null gesetzt.',
                            2: 'Setz sechs ein: Kommt null heraus?'}),
         wahl('Frage 5', 'x² = 2x + 8 lösen: Was suchst du am Graphen von f(x) = x² − 2x − 8?',
              ['Nullstellen', 'Wert f(0)', 'tiefster Punkt'], 0,
              {0: 'Richtig.',
               1: 'Bring alles auf eine Seite: Was steht dann da?',
               2: 'Bring alles auf eine Seite: Was steht dann da?'},
              sprich='x Quadrat gleich zwei x plus acht lösen: Was suchst du am Graphen von f von x gleich x Quadrat minus zwei x minus acht?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
CLIP = 'schnittpunkte'
BEH = lambda **kw: [kurve('60-4*x', 1, von=0, bis=10, **kw), kurve('10+6*x', 5, von=0, bis=10, **kw)]
AB = lambda: [dict(bei=[8.3, 33], text='A', farbe=1, groesse=36), dict(bei=[8.3, 66], text='B', farbe=5, groesse=36)]
W_PG = fen(-3.5, 3.5, -2, 6.5)
clip('schnittpunkte', 'Funktion sehen: wo zwei Graphen sich treffen',
     'Schnittpunkte zweier Funktionsgraphen: im Bild ablesen und rechnen — gleichsetzen, lösen, einsetzen, Probe. '
     'Mit zwei Behältern und mit Gerade und Parabel, die sich zweimal, einmal oder gar nicht treffen.',
     ['Schnittpunkt', 'gleichsetzen', 'Gerade und Parabel', 'Probe'], [
         sz('Zwei Behälter',
            'Zwei Behälter: Aus dem ersten fliessen pro Minute vier Liter ab, er startet mit sechzig. '
            'In den zweiten fliessen sechs Liter pro Minute, er startet mit zehn. Wann ist in beiden gleich viel?',
            titel('Wo zwei Graphen|sich treffen', 250, 64),
            f(r'\fa{A(t) = 60 - 4t}', 440, 54, ein='@ersten'),
            f(r'B(t) = 10 + 6t', 550, 54, ein='@zweiten'),
            graf(W_BEH, kurven=[kurve('60-4*x', 1, von=0, bis=10, ein='@ersten'), kurve('10+6*x', 5, von=0, bis=10, ein='@zweiten')],
                 texte=[dict(bei=[8.3, 33], text='A', farbe=1, groesse=36, ein='@ersten'), dict(bei=[8.3, 66], text='B', farbe=5, groesse=36, ein='@zweiten')])),
         sz('Im Bild',
            'Im Bild ist es der Punkt, in dem sich die Graphen schneiden: gleiche Zeit, gleicher Inhalt. '
            'Abgelesen: nach fünf Minuten, vierzig Liter.',
            n('Schnittpunkt:|gleiche Stelle, gleicher Wert', 300, 'blau', ein='@schneiden'),
            f(r'S(\fb{5} \mid \fc{40})', 470, 60, ein='@Abgelesen'),
            graf(W_BEH, texte=AB(),
                 kurven=[kurve('60-4*x', 1, von=0, bis=10, laeufer={'bahn': [['@Im', 0], ['@schneiden>', 5]], 'text': '', 'farbe': 1}),
                         kurve('10+6*x', 5, von=0, bis=10, laeufer={'bahn': [['@Im', 0], ['@schneiden>', 5]], 'text': '', 'farbe': 5})],
                 strecken=[lot([5, 40], [5, 0], 2, ein='@Abgelesen'), lot([5, 40], [0, 40], 3, ein='@Abgelesen+0.6')],
                 punkte=[pt(5, 40, 3, 'S(5 | 40)', [5.5, 41], ein='@Abgelesen')])),
         sz('Gleichsetzen',
            'Gerechnet wird genau das: beide Terme gleichsetzen. Sechzig minus vier t gleich zehn plus sechs t. '
            'Fünfzig gleich zehn t, also t gleich fünf.',
            f(r'\fa{60 - 4t} = 10 + 6t', 300, 58, ein='@Terme'),
            f(r'50 = 10t', 420, 58, ein='@gleich#3-0.6'),
            f(r'\fb{t = 5}', 540, 60, ein='@also'),
            graf(W_BEH, kurven=BEH(), texte=AB(), strecken=[lot([5, 40], [5, 0], 2, ein='@also')],
                 punkte=[pt(5, 40, 5), pt(5, 0, 2, '5', [5, -7], 'middle', ein='@also')])),
         sz('Einsetzen',
            'Dann die Stelle in einen der Terme einsetzen: sechzig minus zwanzig gibt vierzig. '
            'Zur Probe in den anderen: zehn plus dreissig, auch vierzig. Der Schnittpunkt ist fünf, vierzig.',
            f(r'\fa{A(\fb{5})} = 60 - 20 = \fc{40}', 300, 54, ein='@gibt'),
            f(r'B(\fb{5}) = 10 + 30 = \fc{40}', 420, 54, ein='@auch'),
            f(r'S(\fb{5} \mid \fc{40})', 540, 60, ein='@Schnittpunkt'),
            graf(W_BEH, kurven=BEH(), texte=AB(), strecken=[lot([5, 40], [5, 0], 2), lot([5, 40], [0, 40], 3, ein='@gibt')],
                 punkte=[pt(5, 40, 3, 'S(5 | 40)', [5.5, 41], ein='@Schnittpunkt'), pt(5, 0, 2)])),
         sz('Gerade und Parabel',
            'Bei einer Parabel und einer Geraden kann es zwei Schnittpunkte geben. Schieb die Gerade nach unten: '
            'Die Punkte rücken zusammen, fallen in einem Berührpunkt zusammen — und dann gibt es keinen mehr.',
            f(r'\fa{f(x) = x^2} \qquad g(x) = x + b', 300, 48, ein=0.4),
            n('zwei Schnittpunkte', 430, 'blau', ein='@Schnittpunkte'),
            n('ein Berührpunkt', 520, 'blau', ein='@Berührpunkt'),
            n('kein gemeinsamer Punkt', 610, 'rot', ein='@keinen'),
            graf(W_PG, kurven=[kurve('x**2', 1)],
                 geraden=[bew([['@Schieb', 1, 2], ['@Berührpunkt', 1, -0.25], ['@dann', 1, -0.25], ['@keinen>', 1, -1.5]], 5,
                              schnitte={'kurve': 0, 'farbe': 3, 'beschriftung': False})])),
         sz('Rechnen',
            'Gerechnet für g von x gleich x plus zwei: x Quadrat gleich x plus zwei. Alles auf eine Seite, faktorisieren: '
            'x gleich zwei oder x gleich minus eins. Eingesetzt in g: die Punkte zwei, vier und minus eins, eins.',
            f(r'\fa{x^2} = x + 2', 300, 56, ein='@Quadrat'),
            f(r'x^2 - x - 2 = 0 \iff (x - 2)(x + 1) = 0', 410, 40, ein='@Alles'),
            f(r'\fb{x_1 = 2}, \quad \fb{x_2 = -1}', 520, 52, ein='@faktorisieren>'),
            f(r'S_1(\fb{2} \mid \fc{4}), \quad S_2(\fb{-1} \mid \fc{1})', 630, 48, ein='@Punkte'),
            graf(W_PG, kurven=[kurve('x**2', 1)], geraden=[ger(1, 2, 5)],
                 punkte=[pt(2, 4, 3, '(2 | 4)', [2.25, 3.6], ein='@Punkte'), pt(-1, 1, 3, '(−1 | 1)', [-1.5, 1.9], 'end', ein='@Punkte+1.0')])),
         merke('Zum Mitnehmen: Schnittpunkt heisst gleiche Stelle, gleicher Wert. Also: gleichsetzen, lösen, einsetzen, Probe. '
               'Zum Punkt gehören immer beide Koordinaten.',
               '1. gleichsetzen: @f(x) = g(x)@|2. lösen: Schnittstelle @\\fb{x_S}@|3. einsetzen: @\\fc{y_S}@|4. Probe, dann @S(\\fb{x_S} \\mid \\fc{y_S})@',
               graf(W_PG, kurven=[kurve('x**2', 1)],
                    geraden=[bew([['@Schnittpunkt', 1, -0.25], ['@Koordinaten', 1, 2]], 5, schnitte={'kurve': 0, 'farbe': 3, 'beschriftung': False})])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-schnittpunkte'
clip('kontrolle-schnittpunkte', 'Funktion sehen: Kontrollfragen zu Schnittpunkten',
     'Fünf Fragen zu Schnittpunkten: im Bild antippen, gleichsetzen, die zweite Koordinate finden und einen Tarifvergleich deuten. '
     'Der Clip hält an, fragt und löst dann auf.',
     ['Schnittpunkt', 'gleichsetzen', 'Tarifvergleich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der gemeinsame Punkt ist zwei, zwei. Probe: null Komma fünf mal zwei plus eins ist zwei, '
            'und minus zwei plus vier ist auch zwei.',
            f(r'S(\fb{2} \mid \fc{2})', 300, 60, ein=1.0),
            f(r'\fa{0.5 \cdot 2 + 1} = \fc{2} \qquad -2 + 4 = \fc{2}', 430, 44, ein='@Probe'),
            graf(fen(-2, 6, -2, 6), kurven=[kurve('0.5*x+1', 1, gegeben=True), kurve('-x+4', 5, gegeben=True)],
                 punkte=[pt(2, 2, 3, 'S(2 | 2)', [2.2, 2.75], ein=1.0)])),
         sz('Frage 2',
            'Gleichsetzen: zwei x minus zwei gleich minus x plus zehn. Das x nach links, die Zwei nach rechts: '
            'drei x gleich zwölf, also x gleich vier.',
            f(r'\fa{2x - 2} = -x + 10', 300, 56, ein=1.0),
            f(r'3x = 12', 420, 56, ein='@rechts'),
            f(r'\fb{x = 4}', 540, 60, ein='@also'),
            graf(fen(-2, 8, -4, 12, yt=[0, 5, 10]), kurven=[kurve('2*x-2', 1, ein=1.0), kurve('-x+10', 5, ein=1.0)],
                 strecken=[lot([4, 6], [4, 0], 2, ein='@also')],
                 punkte=[pt(4, 6, 5, ein='@also'), pt(4, 0, 2, '4', [4, -1.7], 'middle', ein='@also')])),
         sz('Frage 3',
            'Einsetzen in g: zwei mal drei minus eins ist fünf. Probe in f: neun minus vier, auch fünf. '
            'Der Punkt ist drei, fünf — zuerst die Stelle, dann der Wert.',
            f(r'g(\fb{3}) = 6 - 1 = \fc{5}', 300, 54, ein=1.0),
            f(r'\fa{f(\fb{3})} = 9 - 4 = \fc{5}', 420, 54, ein='@Probe'),
            f(r'S(\fb{3} \mid \fc{5})', 540, 60, ein='@Punkt'),
            graf(fen(-4, 5, -6, 8, yt=[-5, 0, 5]), kurven=[kurve('x**2-4', 1, ein=1.0), kurve('2*x-1', 5, ein=1.0)],
                 punkte=[pt(3, 5, 3, 'S(3 | 5)', [2.7, 5.6], 'end', ein='@Punkt'),
                         pt(-1, -3, 5, '(−1 | −3)', [-1.75, -3.95], 'end', ein='@Punkt+1.0')])),   # der zweite Schnittpunkt, ungefragt
         sz('Frage 4',
            'Im Schnittpunkt haben beide Funktionen an derselben Stelle denselben Wert: f von vier gleich g von vier. '
            'Wie gross dieser Wert ist, sagt erst das Einsetzen.',
            f(r'\fa{f(\fb{4})} = g(\fb{4})', 300, 64, ein=1.0),
            n('gleiche Stelle, gleicher Wert', 430, 'blau', ein='@denselben'),
            graf(fen(-1, 7, -1, 7), kurven=[kurve('sqrt(x)', 1, ein=1.0), kurve('-x+6', 5, ein=1.0)],
                 strecken=[lot([4, 0], [4, 2], 2, ein='@derselben')],
                 punkte=[pt(4, 2, 3, ein='@denselben')])),
         sz('Frage 5',
            'Gleich teuer sind beide, wenn dreissig plus x gleich vier x ist: bei zehn Besuchen, je vierzig Franken. '
            'Danach wächst A langsamer — ab dem elften Besuch ist A günstiger.',
            f(r'\fa{30 + x} = 4x \iff \fb{x = 10}', 300, 54, ein=1.0),
            n('unter 10 Besuchen: B günstiger|über 10 Besuchen: A günstiger', 430, 'blau', 40, ein='@Danach'),
            graf(fen(-1, 16, -5, 68, xt=[0, 5, 10, 15], yt=[0, 20, 40, 60]),
                 kurven=[kurve('30+x', 1, von=0, bis=16, ein=1.0), kurve('4*x', 5, von=0, bis=16, ein=1.0)],
                 texte=[dict(bei=[14.6, 39], text='A', farbe=1, groesse=36, ein=1.0), dict(bei=[13.2, 62], text='B', farbe=5, groesse=36, ein=1.0)],
                 punkte=[pt(10, 40, 3, '(10 | 40)', [9.6, 44], 'end', ein='@Besuchen')])),
         merke('Zum Mitnehmen: Gleichsetzen gibt die Stelle, Einsetzen den Wert, die Probe die Sicherheit. '
               'Und im Sachverhalt sagt der Schnittpunkt, wo zwei Angebote gleich teuer sind.',
               'gleichsetzen: die Stelle|einsetzen: der Wert|Probe: die Sicherheit|Sachverhalt: dort sind beide gleich',
               graf(fen(-2, 6, -2, 6), kurven=[kurve('0.5*x+1', 1, laeufer={'bahn': [['@Gleichsetzen', -1.5], ['@Sicherheit>', 2]], 'text': '', 'farbe': 1}),
                                               kurve('-x+4', 5, laeufer={'bahn': [['@Gleichsetzen', -1.5], ['@Sicherheit>', 2]], 'text': '', 'farbe': 5})],
                    punkte=[pt(2, 2, 3, 'S(2 | 2)', [2.2, 2.75], ein='@Sicherheit>')])),
     ], [
         klick('Frage 1', 'Tipp den Schnittpunkt der beiden Geraden an.',
               [2, 2], 'Getroffen: (2 | 2).',
               [{'bei': [0, 1], 'text': 'Dort schneidet nur eine der Geraden die y-Achse. Gesucht ist der Punkt, der auf beiden liegt.',
                 'sprich': 'Dort schneidet nur eine der Geraden die y-Achse. Gesucht ist der Punkt, der auf beiden liegt.'},
                {'bei': [0, 4], 'text': 'Dort schneidet nur eine der Geraden die y-Achse. Gesucht ist der Punkt, der auf beiden liegt.',
                 'sprich': 'Dort schneidet nur eine der Geraden die y-Achse. Gesucht ist der Punkt, der auf beiden liegt.'},
                {'bei': [4, 0], 'text': 'Dort schneidet eine Gerade die x-Achse. Gesucht ist der Punkt, der auf beiden liegt.',
                 'sprich': 'Dort schneidet eine Gerade die x-Achse. Gesucht ist der Punkt, der auf beiden liegt.'}],
               'Nicht ganz. Der grüne Kreis zeigt den Punkt, der auf beiden Geraden liegt.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt den Punkt, der auf beiden Geraden liegt.', tol=0.8),
         wahl('Frage 2', 'f(x) = 2x − 2 und g(x) = −x + 10: An welcher Stelle schneiden sich die Graphen?',
              ['x = 4', 'x = 12', 'x = 6'], 0,
              {0: 'Richtig.',
               1: 'Schau deinen letzten Schritt an: Steht dort schon x allein?',
               2: 'Beim Sammeln der x: Aus −x rechts wird links + x. Wie viele x sind es dann?'},
              sprich='f von x gleich zwei x minus zwei und g von x gleich minus x plus zehn: An welcher Stelle schneiden sich die Graphen?',
              rueck_sprich={1: 'Schau deinen letzten Schritt an: Steht dort schon x allein?',
                            2: 'Beim Sammeln der x: Aus minus x rechts wird links plus x. Wie viele x sind es dann?'}),
         wahl('Frage 3', 'Die Graphen von f(x) = x² − 4 und g(x) = 2x − 1 schneiden sich bei x = 3. Welcher Punkt ist das?',
              ['(3 | 5)', '(3 | 0)', '(5 | 3)'], 0,
              {0: 'Richtig.',
               1: 'Die Stelle stimmt. Setz sie in f oder g ein.',
               2: 'Vertauscht: Zuerst steht die Stelle x, dann der Wert.'},
              sprich='Die Graphen von f von x gleich x Quadrat minus vier und g von x gleich zwei x minus eins schneiden sich bei x gleich drei. Welcher Punkt ist das?',
              rueck_sprich={1: 'Die Stelle stimmt. Setz sie in f oder g ein.',
                            2: 'Vertauscht: Zuerst steht die Stelle x, dann der Wert.'}),
         wahl('Frage 4', 'Zwei Graphen schneiden sich an der Stelle x = 4. Was gilt dort sicher?',
              ['f(4) = g(4)', 'f(4) = 0', 'f(0) = g(0)'], 0,
              {0: 'Richtig.',
               1: 'Das hiesse: f hat bei 4 eine Nullstelle. Schneiden heisst etwas anderes.',
               2: 'Das wäre ein gemeinsamer Punkt auf der y-Achse. Die Stelle ist aber 4.'},
              sprich='Zwei Graphen schneiden sich an der Stelle x gleich vier. Was gilt dort sicher?',
              rueck_sprich={1: 'Das hiesse: f hat bei vier eine Nullstelle. Schneiden heisst etwas anderes.',
                            2: 'Das wäre ein gemeinsamer Punkt auf der y-Achse. Die Stelle ist aber vier.'}),
         wahl('Frage 5', 'Abo A kostet 30 CHF fest und 1 CHF pro Besuch, Abo B nichts fest und 4 CHF pro Besuch. Wann ist A günstiger?',
              ['ab 11 Besuchen', 'bis 9 Besuche', 'immer'], 0,
              {0: 'Richtig.',
               1: 'Rechne einen Besuch nach: Was kosten A und B?',
               2: 'Rechne einen Besuch nach: Was kosten A und B?'},
              sprich='Abo A kostet dreissig Franken fest und einen Franken pro Besuch, Abo B nichts fest und vier Franken pro Besuch. Wann ist A günstiger?',
              ),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (interpoliert):')
    for u in UNAUFGELOEST:
        print('  ', u)
# Wo steht die richtige Antwort? Über alle Wahlfragen soll keine Position überwiegen (HOWTO §15).
alle = [p for l in RICHTIG.values() for p in l]
print('richtige Antwort an Position 1/2/3:', [alle.count(i) for i in range(3)], RICHTIG)
