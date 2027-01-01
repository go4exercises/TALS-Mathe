"""Erzeugt die zehn Drehbücher des Leitprogramms Logarithmen (SP 1.3, 24.12.2026).

  python3 scripts/lp/logarithmen/clips.py

Clips `s1-3-lp-*`, Reihe «Logarithmen verstehen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Gerüst (Anker, sz, wahl, clip, Bildhelfer) aus scripts/lp/terme-strukturen/clips.py übernommen. Aufbau: Rechnung
links (x 150), ein Bild rechts (x 1010, y 175, 760 × 760). Die Bilder sind aus `figuren` gebaut (`"achsen": false`,
`"raster": false`) im Fenster 10 × 10: die Potenz-Leiter (Sprossen = Potenzen der Basis, Schritte = Exponenten)
und Balken für den Basiswechsel.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Basis                                              \\fa{…}
  2 orange = der Exponent = der Wert des Logarithmus (die Schritte)  \\fb{…}
  3 grün   = das Argument (die Potenz, die Zahl in der Klammer)      \\fc{…}
  4 rot    = Fehler, Verbotenes                                      \\fd{…}
  5 Tinte  = neutral (Leiter, Beschriftung)

Sprechweise: «Logarithmus von b zur Basis a» (wie die Themenseite), «Zehner-Logarithmus» mit Bindestrich — die
Aussprachetabelle in build-clip-ton.py greift nur am Wortanfang.
Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — Formeln und Notizen links
erscheinen ab 1.0 s (nach der Antwort, das besorgt `sz()`).
Alle Rechnungen stehen auch in pruefe_zahlen.py und sind dort mit python3 nachgerechnet.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's1-3-lp-'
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


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, pos=None):
    """pos = Stelle, an der die richtige Antwort steht (0 = zuoberst). Jeder Kontrollclip verteilt sie über alle
    Stellen; ohne Angabe wird deterministisch gedreht (wie im Vorbild)."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt) if pos is None else (richtig - pos) % len(opt)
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
         'schlagworte': schlag, 'themenbereich': 'Algebra · Logarithmen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '1 · Arithmetik und Algebra',
         'lektion': ['s1-3'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Logarithmen verstehen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms logarithmen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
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


# ---------------------------------------------------------------- Bilder: Leiter und Balken im Fenster 10 × 10
def leiter(exps, werte, y0=1.3, dy=1.5, ein=None, x1=3.7, x2=6.3, kopf=True, mal=None, g=36):
    """Potenz-Leiter: je Sprosse links der Exponent (orange), rechts die Potenz (grün); zwischen den Sprossen
    der Faktor (blau, die Basis). ein = Liste der Einblendzeiten je Sprosse (None: von Anfang an)."""
    top = y0 + dy * (len(exps) - 1)
    fig = [ST((x1, y0 - 0.5), (x1, top + 0.5), 5, 5), ST((x2, y0 - 0.5), (x2, top + 0.5), 5, 5)]
    for k, (e, w) in enumerate(zip(exps, werte)):
        y = y0 + k * dy
        kw = {'ein': ein[k]} if ein and ein[k] is not None else {}
        fig.append(ST((x1, y), (x2, y), 5, 5, **kw))
        fig.append(TX(x1 - 0.45, y - 0.14, e, 2, g, anker='end', **kw))
        fig.append(TX(x2 + 0.45, y - 0.14, w, 3, g, anker='start', **kw))
        if mal and k > 0:
            fig.append(TX((x1 + x2) / 2, y - dy / 2 - 0.14, mal, 1, 28, **kw))
    if kopf:
        fig.append(TX(x1 - 0.45, top + 0.95, 'Exponent', 2, 30, anker='end'))
        fig.append(TX(x2 + 0.45, top + 0.95, 'Potenz', 3, 30, anker='start'))
    return fig


FOLGE = {'exponent': 1, 'kontrolle-exponent': 2, 'ohne-rechner': 3, 'kontrolle-ohne-rechner': 4, 'produkt': 5,
         'kontrolle-produkt': 6, 'potenz': 7, 'kontrolle-potenz': 8, 'basiswechsel': 9, 'kontrolle-basiswechsel': 10}

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiele: 2⁵ = 32 (eigenes), 3⁴ = 81, 10⁴ = 10 000, 6² = 36 (eigene; die Themenseite und ihr Clip nehmen 2³ = 8,
# 10³ = 1000, 5² = 25), Leiter nach unten wie die Potenz-Leiter der Themenseite («Einstieg»).
CLIP = 'exponent'
clip('exponent', 'Der Logarithmus: der gesuchte Exponent',
     'Der Logarithmus von b zur Basis a ist der Exponent, mit dem a die Zahl b ergibt. Gezeigt an der Leiter der '
     'Zweierpotenzen, in beide Richtungen übersetzt, nach unten fortgesetzt bis zu negativen Werten, mit den Bedingungen '
     'für Basis und Argument.',
     ['Logarithmus', 'Exponent', 'Basis', 'Argument', 'Potenzgleichung', 'Definition'], [
         sz('Zwei Fragen',
            'Zwei hoch fünf: Das rechnest du aus, es gibt zweiunddreissig. Jetzt die umgekehrte Frage: Zwei hoch wie viel gibt zweiunddreissig? '
            'Gesucht ist der Exponent. Auf der Leiter der Zweierpotenzen zählst du die Sprossen: zwei, vier, acht, sechzehn, zweiunddreissig. '
            'Fünf Schritte. Diese Zahl heisst Logarithmus von zweiunddreissig zur Basis zwei.',
            f(r'\fa{2}^{\fb{5}} = \fc{32}', 250, 56, ein='@rechnest'),
            f(r'\fa{2}^{\fb{?}} = \fc{32}', 350, 56, ein='@umgekehrte'),
            n('gesucht: der Exponent', 450, 'orange', 44, ein='@Gesucht'),
            f(r'\log_{\fa{2}}(\fc{32}) = \fb{5}', 580, 56, ein='@heisst'),
            # Die Sprosse 0 | 1 steht von Anfang an da: Von ihr aus sind es fünf Schritte «· 2» bis zur 32.
            bild(*leiter(['0', '1', '2', '3', '4', '5'], ['1', '2', '4', '8', '16', '32'], mal='· 2', y0=1.0, dy=1.45,
                         ein=[None] + ['@Sprossen>+%.2f' % (0.2 + 0.6 * k) for k in range(5)]),
                 ein='@Leiter-0.4')),
         sz('Definition',
            'Allgemein: a hoch x gleich b bedeutet dasselbe wie x gleich Logarithmus von b zur Basis a. '
            'Der Logarithmus ist also ein Exponent: der Exponent, mit dem die Basis a die Zahl b ergibt. '
            'Die Zahl in der Klammer heisst Argument. Ein Beispiel mit der Basis drei: Drei hoch vier ist einundachtzig. '
            'Also ist der Logarithmus von einundachtzig zur Basis drei gleich vier.',
            f(r'\fa{a}^{\fb{x}} = \fc{b} \;\Longleftrightarrow\; \fb{x} = \log_{\fa{a}}(\fc{b})', 260, 56, ein='@Allgemein'),
            n('Der Logarithmus ist ein Exponent.', 380, 'orange', 46, ein='@also'),
            n('Basis @\\fa{a}@,  Exponent @\\fb{x}@,  Argument @\\fc{b}@', 470, 'blau', 44, ein='@Klammer'),
            f(r'\fa{3}^{\fb{4}} = \fc{81}', 600, 56, ein='@Beispiel+1.6'),
            f(r'\Longleftrightarrow\; \log_{\fa{3}}(\fc{81}) = \fb{4}', 695, 56, ein='@Also#2')),
         sz('Beide Richtungen',
            'Jede Potenzgleichung lässt sich so umschreiben, und jede Logarithmusgleichung zurück. '
            'Zehn hoch vier ist zehntausend: Der Logarithmus von zehntausend zur Basis zehn ist vier. '
            'Und umgekehrt: Der Logarithmus von sechsunddreissig zur Basis sechs ist zwei, denn sechs hoch zwei ist sechsunddreissig. '
            'Lies jede Logarithmusgleichung als Frage: Basis hoch was gibt das Argument?',
            f(r'\fa{10}^{\fb{4}} = \fc{10\,000}', 250, 56, ein='@zurück>+0.3'),
            f(r'\Longleftrightarrow\; \log_{\fa{10}}(\fc{10\,000}) = \fb{4}', 345, 56, ein='@Logarithmus#2'),
            f(r'\log_{\fa{6}}(\fc{36}) = \fb{2}', 500, 56, ein='@umgekehrt'),
            f(r'\Longleftrightarrow\; \fa{6}^{\fb{2}} = \fc{36}', 595, 56, ein='@denn'),
            n('Basis hoch was gibt das Argument?', 730, 'blau', 46, ein='@Frage')),
         sz('Unter eins',
            'Die Leiter geht auch nach unten weiter. Jede Sprosse tiefer heisst: durch zwei teilen. '
            'Unter der Zwei steht die Eins, mit dem Exponenten null. Dann ein Halb, mit dem Exponenten minus eins, '
            'und ein Viertel, mit dem Exponenten minus zwei. Der Logarithmus von einem Viertel zur Basis zwei ist darum minus zwei. '
            'Und der Logarithmus von eins ist null, bei jeder Basis.',
            f(r'\log_{\fa{2}}\!\left(\fc{\tfrac{1}{4}}\right) = \fb{-2}', 300, 56, ein='@darum-1.8'),
            f(r'\log_{\fa{2}}(\fc{1}) = \fb{0}', 430, 56, ein='@jeder-2.4'),
            n('@\\log_a(1) = 0@  bei jeder Basis', 550, 'blau', 44, ein='@jeder'),
            bild(*leiter(['−2', '−1', '0', '1', '2'], ['1/4', '1/2', '1', '2', '4'], mal=': 2',
                         ein=['@Viertel', '@Halb', '@Unter', None, None]),
                 ein=0.2)),
         sz('Bedingungen',
            'Drei Bedingungen gehören dazu. Die Basis ist positiv und nicht eins: Eins hoch irgendetwas bleibt eins, '
            'damit lässt sich keine andere Zahl erreichen. Und das Argument ist positiv: Eine Potenz mit positiver Basis '
            'wird nie null und nie negativ. Den Logarithmus von null oder von minus vier gibt es darum nicht.',
            f(r'\log_{\fa{a}}(\fc{b})', 250, 56, ein='@Bedingungen'),
            n('Basis:   @\\fa{a \\gt 0}@,   @\\fa{a \\neq 1}@', 350, 'blau', 46, ein='@Basis'),
            n('@1^x = 1@  für jedes @x@', 430, 'blau', 42, ein='@irgendetwas'),
            n('Argument:   @\\fc{b \\gt 0}@', 540, 'blau', 46, ein='@Argument'),
            n('@2^x \\gt 0@  für jedes @x@', 620, 'blau', 42, ein='@Potenz'),
            n('@\\log_2(0)@ und @\\log_2(-4)@ gibt es nicht.', 740, 'rot', 46, ein='@Den')),
         MERKE('Zum Mitnehmen: Der Logarithmus von b zur Basis a ist der Exponent, mit dem a die Zahl b ergibt. '
               'Potenzgleichung und Logarithmusgleichung sagen dasselbe. Der Logarithmus von eins ist null, '
               'der Logarithmus der Basis selbst ist eins. Die Basis ist positiv und nicht eins, das Argument ist positiv.',
               '@a^x = b \\;\\Longleftrightarrow\\; x = \\log_a(b)@|Der Logarithmus ist ein Exponent.|'
               '@\\log_a(1) = 0@  und  @\\log_a(a) = 1@|Bedingungen:  @a \\gt 0@,  @a \\neq 1@,  @b \\gt 0@', 44),
         jetzt_du('Löse sieben Aufgaben|an der Potenz-Leiter unter dem Clip.', 'Jetzt du: Löse die Aufgaben an der Potenz-Leiter unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-exponent'
clip('kontrolle-exponent', 'Kontrollfragen: der gesuchte Exponent',
     'Fünf Fragen: welche Frage ein Logarithmus stellt, eine Potenzgleichung übersetzen, ein Logarithmus mit negativem Wert, '
     'ein Ausdruck, den es nicht gibt, und eine Basis zwischen 0 und 1.',
     ['Logarithmus', 'Exponent', 'Definition', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Logarithmus fragt nach dem Exponenten: Vier hoch was gibt sechzehn? Vier hoch zwei ist sechzehn, '
            'der Logarithmus ist darum zwei.',
            f(r'\log_{\fa{4}}(\fc{16})', 270, 56, ein=1.0),
            f(r'\fa{4}^{\fb{?}} = \fc{16}', 370, 56, ein='@Exponenten'),
            f(r'\fa{4}^{\fb{2}} = \fc{16} \;\Longrightarrow\; \log_{\fa{4}}(\fc{16}) = \fb{2}', 500, 56, ein='@darum-1.2')),
         sz('Frage 2',
            'Die Basis bleibt die Basis: sieben. Das Ergebnis der Potenz wird zum Argument, '
            'und der Exponent ist der Wert des Logarithmus.',
            f(r'\fa{7}^{\fb{2}} = \fc{49}', 270, 56, ein=1.0),
            f(r'\Longleftrightarrow\; \log_{\fa{7}}(\fc{49}) = \fb{2}', 370, 56, ein='@Ergebnis'),
            n('Basis bleibt Basis, das Ergebnis wird zum Argument.', 510, 'blau', 44, ein='@Wert')),
         sz('Frage 3',
            'Zwei hoch drei ist acht. Für den Kehrwert, ein Achtel, braucht es den negativen Exponenten: '
            'zwei hoch minus drei. Der Logarithmus ist minus drei.',
            f(r'\fa{2}^{\fb{3}} = \fc{8}', 270, 56, ein=1.0),
            f(r'\fa{2}^{\fb{-3}} = \fc{\tfrac{1}{8}}', 380, 56, ein='@negativen'),
            f(r'\log_{\fa{2}}\!\left(\fc{\tfrac{1}{8}}\right) = \fb{-3}', 510, 56, ein='@Logarithmus')),
         sz('Frage 4',
            'Eine Potenz von drei ist immer positiv. Minus neun lässt sich nicht erreichen, darum gibt es diesen Logarithmus nicht. '
            'Die anderen beiden gibt es: Der Logarithmus von eins ist null, der von einem Neuntel ist minus zwei.',
            f(r'3^x \gt 0 \ \text{für jedes } x', 270, 54, ein=1.0),
            n('@\\log_3(-9)@ gibt es nicht.', 380, 'rot', 46, ein='@darum'),
            f(r'\log_3(1) = 0 \qquad \log_3\!\left(\tfrac{1}{9}\right) = -2', 520, 54, ein='@anderen')),
         # Basis zwischen 0 und 1 (Prüfung 25.12.2026): vorbereitet durch Aufgabe 7 der Potenz-Leiter
         sz('Frage 5',
            'Ein Halb hoch zwei ist ein Viertel. Für den Kehrwert, also vier, braucht es den negativen Exponenten: '
            'ein Halb hoch minus zwei. Der Logarithmus ist minus zwei. '
            'Bei einer Basis zwischen null und eins haben Zahlen über eins einen negativen Logarithmus.',
            f(r'\left(\fa{\tfrac{1}{2}}\right)^{\fb{2}} = \fc{\tfrac{1}{4}}', 270, 56, ein=1.0),
            f(r'\left(\fa{\tfrac{1}{2}}\right)^{\fb{-2}} = \fc{4}', 400, 56, ein='@negativen'),
            f(r'\log_{\fa{\frac{1}{2}}}(\fc{4}) = \fb{-2}', 530, 56, ein='@Logarithmus'),
            n('Basis zwischen 0 und 1:  Zahlen über 1 haben einen negativen Logarithmus.', 670, 'blau', 40, ein='@Bei')),
     ], [
         wahl('Frage 1', 'Welche Frage beantwortet log₄(16)?', ['4 hoch was gibt 16?', '16 hoch was gibt 4?', '4 mal was gibt 16?'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Die Basis steht unten. Sie wird potenziert.',
               2: 'Gesucht ist ein Exponent, kein Faktor.'},
              sprich='Welche Frage beantwortet der Logarithmus von sechzehn zur Basis vier?',
              rueck_sprich={1: 'Die Basis steht unten. Sie wird potenziert.',
                            2: 'Gesucht ist ein Exponent, kein Faktor.'}),
         wahl('Frage 2', 'Schreib 7² = 49 als Logarithmus.', ['log₇(49) = 2', 'log₂(49) = 7', 'log₄₉(7) = 2'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Die Basis der Potenz bleibt die Basis des Logarithmus.',
               2: 'Das hiesse 49² = 7. Welche Zahl wird potenziert?'},
              sprich='Schreib sieben hoch zwei gleich neunundvierzig als Logarithmus.',
              rueck_sprich={1: 'Die Basis der Potenz bleibt die Basis des Logarithmus.',
                            2: 'Das hiesse: neunundvierzig hoch zwei gleich sieben. Welche Zahl wird potenziert?'}),
         wahl('Frage 3', 'Wie viel ist log₂(1/8)?', ['−3', '3', '1/3'], 0, pos=0, rueck=
              {0: 'Ja.', 1: '2³ ist 8, nicht ein Achtel.',
               2: 'Ein Kehrwert entsteht durch einen negativen Exponenten, nicht durch einen Bruch als Exponenten.'},
              sprich='Wie viel ist der Logarithmus von einem Achtel zur Basis zwei?',
              rueck_sprich={1: 'Zwei hoch drei ist acht, nicht ein Achtel.',
                            2: 'Ein Kehrwert entsteht durch einen negativen Exponenten, nicht durch einen Bruch als Exponenten.'}),
         wahl('Frage 4', 'Einen dieser Ausdrücke gibt es nicht. Welchen?', ['log₃(−9)', 'log₃(1)', 'log₃(1/9)'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Diesen gibt es: 3⁰ = 1. Welche Zahl erreicht eine Potenz von 3 nie?',
               2: 'Diesen gibt es: 3 hoch −2 ist 1/9. Welche Zahl erreicht eine Potenz von 3 nie?'},
              sprich='Einen dieser drei Ausdrücke gibt es nicht. Welchen?',
              rueck_sprich={1: 'Diesen gibt es: Drei hoch null ist eins. Welche Zahl erreicht eine Potenz von drei nie?',
                            2: 'Diesen gibt es: Drei hoch minus zwei ist ein Neuntel. Welche Zahl erreicht eine Potenz von drei nie?'}),
         wahl('Frage 5', 'Wie viel ist der Logarithmus von 4 zur Basis 1/2?', ['−2', '2', '1/2'], 0,
              {0: 'Ja.', 1: '1/2 hoch 2 ist 1/4, nicht 4.',
               2: 'Das ist die Basis. Gesucht ist ein Exponent: 1/2 hoch was gibt 4?'},
              sprich='Wie viel ist der Logarithmus von vier zur Basis ein Halb?',
              rueck_sprich={1: 'Ein Halb hoch zwei ist ein Viertel, nicht vier.',
                            2: 'Das ist die Basis. Gesucht ist ein Exponent: Ein Halb hoch was gibt vier?'}, pos=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Beispiele: log₅(125), lg(100 000), lg(0.01), log₉(3), log₈(2), log₂(20) (alle eigene).
CLIP = 'ohne-rechner'
clip('ohne-rechner', 'Logarithmen ohne Rechner bestimmen',
     'Das Argument als Potenz der Basis schreiben, beim Zehnerlogarithmus die Nullen zählen, Wurzeln als gebrochene '
     'Exponenten lesen und Logarithmen, die nicht aufgehen, zwischen zwei ganzen Zahlen einschachteln.',
     ['Logarithmus', 'Zehnerlogarithmus', 'ohne Taschenrechner', 'einschachteln', 'Wurzel'], [
         sz('Als Potenz der Basis',
            'Gesucht ist der Logarithmus von hundertfünfundzwanzig zur Basis fünf. Schreib das Argument als Potenz der Basis: '
            'Hundertfünfundzwanzig ist fünf hoch drei. Der gesuchte Exponent steht jetzt da: drei. '
            'Das geht immer so: Der Logarithmus von a hoch n zur Basis a ist n.',
            f(r'\log_{\fa{5}}(\fc{125})', 250, 56, ein=0.6),
            f(r'= \log_{\fa{5}}(\fa{5}^{\fb{3}})', 350, 56, ein='@ist#2'),
            f(r'= \fb{3}', 450, 56, ein='@steht'),
            f(r'\log_{\fa{a}}(\fa{a}^{\fb{n}}) = \fb{n}', 620, 56, ein='@immer'),
            # Die Sprossen 2 und 3 kommen erst mit «ist fünf hoch drei»: Sonst stünde das Ergebnis vor der Rechnung da.
            bild(*leiter(['0', '1', '2', '3'], ['1', '5', '25', '125'], y0=1.5, dy=1.9, mal='· 5', ein=[None, None, '@ist#2', '@ist#2+0.5']), ein=0.2)),
         sz('Zehnerlogarithmus',
            'Die Basis zehn ist so häufig, dass sie einen eigenen Namen und eine eigene Schreibweise hat: der Zehner-Logarithmus. '
            'Bei Zehnerpotenzen zählst du nur. Hunderttausend hat fünf Nullen, das ist zehn hoch fünf: Der Zehner-Logarithmus ist fünf. '
            'Null Komma null eins hat zwei Stellen nach dem Punkt, das ist zehn hoch minus zwei: Der Zehner-Logarithmus ist minus zwei.',
            f(r'\lg(b) = \log_{\fa{10}}(b)', 250, 56, ein='@Schreibweise'),
            f(r'\fc{100\,000} = \fa{10}^{\fb{5}}', 375, 54, ein='@nur>+0.4'),
            f(r'\lg(\fc{100\,000}) = \fb{5}', 460, 54, ein='@Der#2'),
            f(r'\fc{0.01} = \fa{10}^{\fb{-2}}', 575, 54, ein='@Stellen-0.8'),
            f(r'\lg(\fc{0.01}) = \fb{-2}', 660, 54, ein='@Der#3'),
            n('@\\lg@:  Zahlen über 1 positiv,  Zahlen zwischen 0 und 1 negativ', 775, 'blau', 40, ein='@Der#3+1.6')),
         sz('Wurzeln',
            'Auch Brüche kommen als Logarithmen vor. Neun hoch was gibt drei? Drei ist die Wurzel aus neun, '
            'und die Wurzel ist der Exponent ein Halb. Der Logarithmus von drei zur Basis neun ist ein Halb. '
            'Genauso: Zwei ist die dritte Wurzel aus acht. Der Logarithmus von zwei zur Basis acht ist ein Drittel.',
            f(r'\fa{9}^{\fb{?}} = \fc{3}', 250, 56, ein='@Neun'),
            f(r'\fa{9}^{\fb{\frac{1}{2}}} = \sqrt{9} = \fc{3}', 355, 54, ein='@Wurzel'),
            f(r'\Longrightarrow\; \log_{\fa{9}}(\fc{3}) = \fb{\tfrac{1}{2}}', 455, 54, ein='@Der#2'),
            f(r'\fa{8}^{\fb{\frac{1}{3}}} = \sqrt[3]{8} = \fc{2}', 590, 54, ein='@Genauso'),
            f(r'\Longrightarrow\; \log_{\fa{8}}(\fc{2}) = \fb{\tfrac{1}{3}}', 690, 54, ein='@Der#3')),
         sz('Einschachteln',
            'Meistens geht der Logarithmus nicht auf. Zwanzig ist keine Potenz von zwei. Aber zwanzig liegt zwischen sechzehn '
            'und zweiunddreissig, also zwischen zwei hoch vier und zwei hoch fünf. Der Logarithmus von zwanzig zur Basis zwei '
            'liegt darum zwischen vier und fünf. Wo genau dazwischen, findest du mit feineren Schritten heraus.',
            f(r'\fc{16} \lt \fc{20} \lt \fc{32}', 260, 56, ein='@liegt'),
            f(r'\fa{2}^{\fb{4}} \lt 20 \lt \fa{2}^{\fb{5}}', 360, 56, ein='@also'),
            f(r'\fb{4} \lt \log_{\fa{2}}(\fc{20}) \lt \fb{5}', 490, 56, ein='@darum-1.5'),
            bild(*leiter(['3', '4', '5'], ['8', '16', '32'], y0=1.8, dy=2.6, mal='· 2'),
                 ST((3.7, 5.24), (6.3, 5.24), 3, 5, gestrichelt=True, ein='@liegt'),
                 TX(6.75, 5.1, '20', 3, 36, anker='start', ein='@liegt'),
                 TX(3.25, 5.1, '?', 2, 36, anker='end', ein='@liegt'),
                 ein=0.2)),
         sz('Hin und zurück',
            'Potenzieren und Logarithmieren heben sich auf. Nimmst du den Logarithmus von zwanzig als Exponenten zur Basis zwei, '
            'kommt wieder zwanzig heraus: Der Logarithmus ist ja genau der Exponent, der zwanzig liefert. '
            'Und der Logarithmus einer Potenz der Basis gibt den Exponenten zurück.',
            f(r'\fa{2}^{\,\log_{2}(\fc{20})} = \fc{20}', 270, 60, ein='@kommt-0.4'),
            f(r'\fa{a}^{\,\log_{a}(\fc{b})} = \fc{b}', 420, 56, ein='@genau'),
            f(r'\log_{\fa{a}}(\fa{a}^{\fb{x}}) = \fb{x}', 550, 56, ein='@Und#2')),
         MERKE('Zum Mitnehmen: Schreib das Argument als Potenz der Basis, dann steht der Logarithmus da. '
               'Wurzeln geben gebrochene Werte. Beim Zehner-Logarithmus haben Zahlen zwischen null und eins negative Werte. '
               'Geht es nicht auf, schachtelst du zwischen zwei Potenzen der Basis ein.',
               '@\\log_a(a^n) = n@  und  @a^{\\log_a(b)} = b@|@\\lg(b) = \\log_{10}(b)@|'
               '@\\log_9(3) = \\tfrac{1}{2}@,  weil  @\\sqrt{9} = 3@|einschachteln:  @4 \\lt \\log_2(20) \\lt 5@', 44),
         jetzt_du('Löse fünf Aufgaben|in der Simulation unter dem Clip.', 'Jetzt du: Schachtle die Logarithmen in der Simulation unter dem Clip ein.'),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-ohne-rechner'
clip('kontrolle-ohne-rechner', 'Kontrollfragen: Logarithmen ohne Rechner',
     'Vier Fragen: ein Logarithmus, der aufgeht, ein Zehnerlogarithmus unter eins, ein gebrochener Wert und ein '
     'Logarithmus zwischen zwei ganzen Zahlen.',
     ['Logarithmus', 'Zehnerlogarithmus', 'einschachteln', 'Kontrollfragen'], [
         sz('Frage 1',
            'Schreib das Argument als Potenz der Basis: Vier mal vier ist sechzehn, mal vier ist vierundsechzig, '
            'mal vier ist zweihundertsechsundfünfzig. Das ist vier hoch vier, der Logarithmus ist vier.',
            f(r'\log_{\fa{4}}(\fc{256})', 270, 56, ein=1.0),
            f(r'\fc{256} = 4 \cdot 4 \cdot 4 \cdot 4', 370, 56, ein='@Basis>+0.2'),
            f(r'\fc{256} = \fa{4}^{\fb{4}}', 470, 56, ein='@Das#2'),
            f(r'\log_{\fa{4}}(\fa{4}^{\fb{4}}) = \fb{4}', 600, 56, ein='@Logarithmus')),
         sz('Frage 2',
            'Null Komma null null eins ist ein Tausendstel, also zehn hoch minus drei. Der Zehner-Logarithmus ist minus drei.',
            f(r'\lg(\fc{0.001})', 270, 56, ein=1.0),
            f(r'\fc{0.001} = \tfrac{1}{1000} = \fa{10}^{\fb{-3}}', 370, 56, ein='@Tausendstel'),
            f(r'\lg(\fc{0.001}) = \fb{-3}', 500, 56, ein='@Der')),
         sz('Frage 3',
            'Sechzehn hoch was gibt vier? Vier ist die Wurzel aus sechzehn, und die Wurzel ist der Exponent ein Halb. '
            'Der Logarithmus ist ein Halb.',
            f(r'\fa{16}^{\fb{?}} = \fc{4}', 270, 56, ein=1.0),
            f(r'\fa{16}^{\fb{\frac{1}{2}}} = \sqrt{16} = \fc{4}', 380, 56, ein='@Wurzel'),
            f(r'\log_{\fa{16}}(\fc{4}) = \fb{\tfrac{1}{2}}', 510, 56, ein='@Der#2')),
         sz('Frage 4',
            'Vergleiche mit den Potenzen von drei: siebenundzwanzig ist drei hoch drei, einundachtzig ist drei hoch vier. '
            'Vierzig liegt dazwischen, der Logarithmus also zwischen drei und vier.',
            f(r'\fa{3}^{\fb{3}} = 27 \qquad \fa{3}^{\fb{4}} = 81', 270, 56, ein=1.0),
            f(r'27 \lt \fc{40} \lt 81', 380, 56, ein='@dazwischen-0.8'),
            f(r'\fb{3} \lt \log_{\fa{3}}(\fc{40}) \lt \fb{4}', 510, 56, ein='@also')),
     ], [
         wahl('Frage 1', 'Wie viel ist log₄(256)?', ['4', '64', '8'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Das ist 256 : 4. Gesucht ist der Exponent: 4 hoch was gibt 256?',
               2: 'Das wäre richtig für die Basis 2. Hier ist die Basis 4.'},
              sprich='Wie viel ist der Logarithmus von zweihundertsechsundfünfzig zur Basis vier?',
              rueck_sprich={1: 'Das ist zweihundertsechsundfünfzig durch vier. Gesucht ist der Exponent: Vier hoch was gibt zweihundertsechsundfünfzig?',
                            2: 'Das wäre richtig für die Basis zwei. Hier ist die Basis vier.'}),
         wahl('Frage 2', 'Bestimme lg(0.001).', ['−3', '3', '−2'], 0, pos=0, rueck=
              {0: 'Ja.', 1: 'Zahlen zwischen 0 und 1 haben einen negativen Zehnerlogarithmus.',
               2: '0.001 ist ein Tausendstel: 10 hoch minus wie viel?'},
              sprich='Bestimme den Zehner-Logarithmus von null Komma null null eins.',
              rueck_sprich={1: 'Zahlen zwischen null und eins haben einen negativen Zehner-Logarithmus.',
                            2: 'Null Komma null null eins ist ein Tausendstel: zehn hoch minus wie viel?'}),
         wahl('Frage 3', 'Welchen Wert hat log₁₆(4)?', ['1/2', '2', '4'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Das wäre log₄(16). Hier ist 16 die Basis.',
               2: 'Das ist 16 : 4. Gesucht ist der Exponent: 16 hoch was gibt 4?'},
              sprich='Welchen Wert hat der Logarithmus von vier zur Basis sechzehn?',
              rueck_sprich={1: 'Das wäre der Logarithmus von sechzehn zur Basis vier. Hier ist sechzehn die Basis.',
                            2: 'Das ist sechzehn durch vier. Gesucht ist der Exponent: Sechzehn hoch was gibt vier?'}),
         wahl('Frage 4', 'Zwischen welchen ganzen Zahlen liegt log₃(40)?', ['3 und 4', '4 und 5', '13 und 14'], 0, pos=2, rueck=
              {0: 'Ja.', 1: '3⁴ = 81 ist schon grösser als 40.',
               2: 'Das ist 40 : 3. Gesucht ist ein Exponent: Vergleiche 40 mit den Potenzen von 3.'},
              sprich='Zwischen welchen ganzen Zahlen liegt der Logarithmus von vierzig zur Basis drei?',
              rueck_sprich={1: 'Drei hoch vier ist einundachtzig, und das ist schon grösser als vierzig.',
                            2: 'Das ist vierzig durch drei. Gesucht ist ein Exponent: Vergleiche vierzig mit den Potenzen von drei.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Beispiele: log₂(4 · 8) an der Leiter (eigenes; die Themenseite zeigt dasselbe am Rechenschieber), log₆(4) + log₆(9),
# log₃(54) − log₃(2) (eigene), lg(10 + 90) (Themenseite «Logarithmengesetze», Fehlerkasten).
CLIP = 'produkt'
YL = lambda k: 1.2 + 1.4 * k          # Höhe der Sprosse k in der Leiter der Zweierpotenzen (Kapitel 3)
L2 = leiter(['0', '1', '2', '3', '4', '5'], ['1', '2', '4', '8', '16', '32'], y0=1.2, dy=1.4, x1=4.6, x2=6.8)
clip('produkt', 'Logarithmengesetze: Produkt und Quotient',
     'Beim Multiplizieren addieren sich die Schritte auf der Potenz-Leiter, beim Dividieren ziehen sie sich ab: '
     'Produktregel und Quotientenregel mit Begründung aus den Potenzgesetzen, der Kehrwert als Sonderfall, und warum es '
     'für Summen im Argument kein Gesetz gibt.',
     ['Logarithmengesetze', 'Produktregel', 'Quotientenregel', 'Kehrwert', 'Potenzgesetze'], [
         sz('Schritte addieren',
            'Auf der Leiter der Zweierpotenzen liegt die Vier zwei Schritte über der Eins, die Acht drei Schritte. '
            'Multiplizierst du vier mit acht, hängst du die Schritte aneinander: zwei plus drei, also fünf Schritte, '
            'und landest bei zweiunddreissig. Der Logarithmus des Produkts ist die Summe der Logarithmen.',
            f(r'\log_2(\fc{4}) = \fb{2} \qquad \log_2(\fc{8}) = \fb{3}', 250, 52, ein='@liegt'),
            f(r'\log_2(\fc{4 \cdot 8}) = \fb{2} + \fb{3} = \fb{5}', 370, 52, ein='@aneinander'),
            f(r'\log_2(\fc{32}) = \fb{5}\ \ \checkmark', 465, 52, ein='@landest'),
            n('Produkt  →  Summe der Logarithmen', 610, 'blau', 44, ein='@Summe-0.8'),
            bild(*L2,
                 ST((2.9, YL(0)), (2.9, YL(2)), 2, 12, ein='@Schritte-0.6'),
                 TX(2.55, YL(1) - 0.14, '2', 2, 34, anker='end', ein='@Schritte-0.6'),
                 ST((1.5, YL(0)), (1.5, YL(3)), 2, 12, ein='@Schritte#2-0.6',
                    bewegung=[['@aneinander-0.4', {}], ['@aneinander+0.8', {'von': [2.9, r3(YL(2) + 0.08)], 'bis': [2.9, YL(5)]}]]),
                 TX(1.15, YL(1.5) - 0.14, '3', 2, 34, anker='end', ein='@Schritte#2-0.6',
                    bewegung=[['@aneinander-0.4', {}], ['@aneinander+0.8', {'bei': [2.55, r3(YL(3.5) - 0.14)]}]]),
                 ein=0.2)),
         sz('Warum',
            'Der Grund ist ein Potenzgesetz. Schreib u als a hoch r und v als a hoch s. Dann ist u mal v gleich a hoch r plus s: '
            'Beim Multiplizieren addieren sich die Exponenten. Und r und s sind gerade die Logarithmen von u und v. '
            'Das gilt für jede erlaubte Basis und für alle positiven Zahlen u und v.',
            f(r'u = a^{\fb{r}}, \qquad v = a^{\fb{s}}', 250, 56, ein='@Schreib'),
            f(r'u \cdot v = a^{\fb{r}} \cdot a^{\fb{s}} = a^{\fb{r + s}}', 350, 56, ein='@Dann'),
            f(r'\log_a(u \cdot v) = \fb{r + s} = \log_a(u) + \log_a(v)', 490, 56, ein='@gerade'),
            n('@a \\gt 0@,  @a \\neq 1@,  @u \\gt 0@,  @v \\gt 0@', 620, 'blau', 44, ein='@erlaubte')),
         sz('Quotient und Kehrwert',
            'Beim Dividieren gehst du die Schritte zurück. Zweiunddreissig durch vier: fünf Schritte minus zwei Schritte, '
            'also drei, und das ist die Acht. Der Logarithmus des Quotienten ist die Differenz der Logarithmen. '
            'Ein Sonderfall ist der Kehrwert: Der Logarithmus von eins durch v ist null minus Logarithmus von v, also das Negative.',
            f(r'\log_2\!\left(\fc{\tfrac{32}{4}}\right) = \fb{5} - \fb{2} = \fb{3}', 250, 52, ein='@durch'),
            f(r'\log_a\!\left(\tfrac{u}{v}\right) = \log_a(u) - \log_a(v)', 380, 52, ein='@Quotienten-0.8'),
            n('@a \\gt 0@, @a \\neq 1@, @u \\gt 0@, @v \\gt 0@', 458, 'blau', 38, ein='@Quotienten+1.2'),
            f(r'\log_a\!\left(\tfrac{1}{v}\right) = -\log_a(v)', 560, 52, ein='@Negative-1.5'),
            bild(*L2,
                 ST((2.9, YL(0)), (2.9, YL(5)), 2, 12, ein='@durch'),
                 TX(2.55, YL(4.4) - 0.14, '5', 2, 34, anker='end', ein='@durch'),
                 ST((1.9, YL(5)), (1.9, YL(3)), 2, 12, gestrichelt=True, ein='@minus'),
                 TX(1.55, YL(4) - 0.14, '−2', 2, 34, anker='end', ein='@minus'),
                 ein=0.2)),
         sz('Rechnen',
            'Damit rechnest du Logarithmen aus, die einzeln nicht aufgehen. Logarithmus von vier plus Logarithmus von neun, '
            'beide zur Basis sechs: Fasse zusammen zum Logarithmus von sechsunddreissig, und der ist zwei. '
            'Oder: Logarithmus von vierundfünfzig minus Logarithmus von zwei, zur Basis drei. '
            'Das ist der Logarithmus von siebenundzwanzig, also drei.',
            f(r'\log_6(4) + \log_6(9)', 250, 56, ein='@einzeln'),
            f(r'= \log_6(4 \cdot 9) = \log_6(36)', 340, 56, ein='@Fasse'),
            f(r'= \fb{2}', 430, 56, ein='@der'),
            f(r'\log_3(54) - \log_3(2)', 550, 56, ein='@Oder'),
            f(r'= \log_3\!\left(\tfrac{54}{2}\right) = \log_3(27)', 650, 56, ein='@Das'),
            f(r'= \fb{3}', 750, 56, ein='@also-0.6')),
         sz('Kein Gesetz für Summen',
            'Vorsicht: Für eine Summe im Argument gibt es kein Gesetz. Der Zehner-Logarithmus von zehn plus neunzig ist der von hundert, '
            'also zwei. Wer stattdessen die einzelnen Logarithmen addiert, erhält den Logarithmus von neunhundert, '
            'rund zwei Komma neun fünf. Die Summe zweier Logarithmen gehört zum Produkt im Argument, nicht zur Summe.',
            f(r'\lg(10 + 90) = \lg(100) = \fb{2}', 250, 56, ein='@Der+0.3'),
            f(r'\lg(10) + \lg(90) = \lg(10 \cdot 90) = \lg(900)', 370, 56, ein='@stattdessen'),
            f(r'\approx \fb{2.95}', 460, 56, ein='@rund'),
            f(r'\fd{\lg(10 + 90) \;\neq\; \lg(10) + \lg(90)}', 600, 56, ein='@Die#2'),
            n('Summe im Argument: kein Gesetz', 720, 'rot', 46, ein='@nicht')),
         MERKE('Zum Mitnehmen: Aus einem Produkt im Argument wird eine Summe von Logarithmen, aus einem Quotienten eine Differenz. '
               'Der Kehrwert kehrt das Vorzeichen. Für Summen im Argument gibt es kein Gesetz.',
               '@\\log_a(u \\cdot v) = \\log_a(u) + \\log_a(v)@|@\\log_a\\!\\left(\\tfrac{u}{v}\\right) = \\log_a(u) - \\log_a(v)@|'
               '@\\log_a\\!\\left(\\tfrac{1}{v}\\right) = -\\log_a(v)@|für @a \\gt 0@, @a \\neq 1@ und @u, v \\gt 0@|kein Gesetz für @\\log_a(u + v)@', 42),
         jetzt_du('Löse sechs Aufgaben|am Rechenschieber unter dem Clip.', 'Jetzt du: Löse die Aufgaben am Rechenschieber unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-produkt'
clip('kontrolle-produkt', 'Kontrollfragen: Produkt und Quotient',
     'Vier Fragen: der Logarithmus eines Produkts, eine Summe zweier Logarithmen, das Minus vor dem Logarithmus und '
     'welche Umformung für alle positiven Zahlen gilt.',
     ['Logarithmengesetze', 'Produktregel', 'Quotientenregel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Neun ist drei hoch zwei, siebenundzwanzig ist drei hoch drei. Beim Produkt addieren sich die Logarithmen: '
            'zwei plus drei gleich fünf.',
            f(r'\log_3(9 \cdot 27)', 270, 56, ein=1.0),
            f(r'= \log_3(9) + \log_3(27)', 370, 56, ein='@Produkt'),
            f(r'= \fb{2} + \fb{3} = \fb{5}', 470, 56, ein='@addieren+1.2')),
         sz('Frage 2',
            'Die Summe zweier Logarithmen gehört zu einem Produkt: zwei mal fünfzig ist hundert. '
            'Der Zehner-Logarithmus von hundert ist zwei.',
            f(r'\lg(2) + \lg(50)', 270, 56, ein=1.0),
            f(r'= \lg(2 \cdot 50) = \lg(100)', 370, 56, ein='@Produkt'),
            f(r'= \fb{2}', 470, 56, ein='@Der')),
         sz('Frage 3',
            'Das Minus vor dem Logarithmus gehört zum Kehrwert im Argument: minus Logarithmus von vier ist der Logarithmus von einem Viertel. '
            'Ein negatives Argument gibt es nicht.',
            f(r'-\lg(4) = \lg\!\left(\tfrac{1}{4}\right)', 280, 56, ein=1.0),
            n('Kehrwert im Argument  ↔  Minus vor dem Logarithmus', 410, 'blau', 44, ein='@Kehrwert'),
            n('@\\lg(-4)@ gibt es nicht.', 510, 'rot', 46, ein='@negatives')),
         sz('Frage 4',
            'Aus der Differenz zweier Logarithmen wird ein Quotient im Argument. Die beiden anderen scheitern an Zahlen: '
            'Der Zehner-Logarithmus von hundert minus der von zehn ist eins. '
            'Der Zehner-Logarithmus von hundert minus zehn, also von neunzig, ist aber fast zwei. '
            'Und der Quotient der beiden Logarithmen ist zwei.',
            f(r'\log_a(u) - \log_a(v) = \log_a\!\left(\tfrac{u}{v}\right)\ \ \fc{\checkmark}', 270, 54, ein=1.0),
            n('@\\lg(100) - \\lg(10) = 2 - 1 = 1@', 400, 'blau', 44, ein='@Zahlen'),
            n('@\\lg(100 - 10) = \\lg(90) \\approx 1.95@', 490, 'rot', 44, ein='@Der#4+0.6'),
            n('@\\lg(100) : \\lg(10) = 2 : 1 = 2@', 580, 'rot', 44, ein='@Und')),
     ], [
         wahl('Frage 1', 'Wie viel ist log₃(9 · 27)?', ['5', '6', '243'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Bei einem Produkt im Argument werden die Logarithmen nicht multipliziert. Was dann?',
               2: 'Das ist das Produkt 9 · 27. Gefragt ist sein Logarithmus.'},
              sprich='Wie viel ist der Logarithmus von neun mal siebenundzwanzig zur Basis drei?',
              rueck_sprich={1: 'Bei einem Produkt im Argument werden die Logarithmen nicht multipliziert. Was dann?',
                            2: 'Das ist das Produkt neun mal siebenundzwanzig. Gefragt ist sein Logarithmus.'}),
         wahl('Frage 2', 'Berechne lg(2) + lg(50).', ['2', 'lg(52)', '100'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Aus der Summe zweier Logarithmen wird ein Produkt im Argument, keine Summe.',
               2: 'Das ist das Argument 2 · 50. Wie gross ist sein Zehnerlogarithmus?'},
              sprich='Berechne: Zehner-Logarithmus von zwei plus Zehner-Logarithmus von fünfzig.',
              rueck_sprich={1: 'Aus der Summe zweier Logarithmen wird ein Produkt im Argument, keine Summe.',
                            2: 'Das ist das Argument zwei mal fünfzig. Wie gross ist sein Zehner-Logarithmus?'}),
         wahl('Frage 3', 'Was ist dasselbe wie −lg(4)?', ['lg(1/4)', 'lg(−4)', '1/lg(4)'], 0, pos=0, rueck=
              {0: 'Ja.', 1: 'Ein negatives Argument gibt es nicht. Das Minus steht vor dem Logarithmus.',
               2: 'Das Minus kehrt das Vorzeichen des Logarithmus. Was geschieht dabei mit dem Argument?'},
              sprich='Was ist dasselbe wie minus Zehner-Logarithmus von vier?',
              rueck_sprich={1: 'Ein negatives Argument gibt es nicht. Das Minus steht vor dem Logarithmus.',
                            2: 'Das Minus kehrt das Vorzeichen des Logarithmus. Was geschieht dabei mit dem Argument?'}),
         wahl('Frage 4', 'Was ist für alle u, v > 0 gleich logₐ(u) − logₐ(v)?',
              ['logₐ(u : v)', 'logₐ(u − v)', 'logₐ(u) : logₐ(v)'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Prüfe mit dem Zehnerlogarithmus, u = 100 und v = 10.',
               2: 'Prüfe mit dem Zehnerlogarithmus, u = 100 und v = 10.'},
              sprich='Welcher Ausdruck ist für alle positiven Zahlen u und v gleich dem Logarithmus von u minus dem Logarithmus von v?',
              rueck_sprich={1: 'Prüfe mit dem Zehner-Logarithmus, mit u gleich hundert und v gleich zehn.',
                            2: 'Prüfe mit dem Zehner-Logarithmus, mit u gleich hundert und v gleich zehn.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Beispiele: log₂(8²) an der Leiter, lg(√1000), 3 · log₆(2) + log₆(27) (eigene); lg(100x³/y) (Themenseite Beispiel 1).
CLIP = 'potenz'
YP = lambda k: 1.1 + 1.2 * k
clip('potenz', 'Die Potenzregel: zerlegen und zusammenfassen',
     'Ein Exponent im Argument wird zum Faktor vor dem Logarithmus, auch bei Wurzeln. Mit den drei Regeln wird ein '
     'Logarithmus zerlegt und eine Summe von Logarithmen zusammengefasst; dazu zwei typische Fallen.',
     ['Logarithmengesetze', 'Potenzregel', 'zerlegen', 'zusammenfassen', 'Wurzel'], [
         sz('Exponent wird Faktor',
            'Acht im Quadrat ist acht mal acht. Nach der Produktregel ist der Logarithmus davon drei plus drei, also zwei mal drei. '
            'Der Exponent im Argument wird zum Faktor vor dem Logarithmus. '
            'Allgemein: Der Logarithmus von u hoch k ist k mal Logarithmus von u.',
            f(r'\log_2(\fc{8^2}) = \log_2(\fc{8 \cdot 8})', 250, 54, ein=0.6),
            f(r'= \fb{3} + \fb{3} = 2 \cdot \fb{3} = \fb{6}', 350, 54, ein='@Produktregel'),
            f(r'\log_a(u^{k}) = k \cdot \log_a(u)', 540, 58, ein='@Allgemein'),
            bild(*leiter(['0', '1', '2', '3', '4', '5', '6'], ['1', '2', '4', '8', '16', '32', '64'], y0=1.1, dy=1.2, x1=4.6, x2=6.8, g=34),
                 ST((2.9, YP(0)), (2.9, YP(3) - 0.06), 2, 12, ein='@Produktregel'),
                 TX(2.55, YP(1.5) - 0.14, '3', 2, 34, anker='end', ein='@Produktregel'),
                 ST((2.9, YP(3) + 0.06), (2.9, YP(6)), 2, 12, ein='@plus'),
                 TX(2.55, YP(4.5) - 0.14, '3', 2, 34, anker='end', ein='@plus'),
                 ein=0.2)),
         sz('Auch Wurzeln',
            'Die Regel gilt für jeden Exponenten, auch für Brüche. Die Wurzel aus tausend ist tausend hoch ein Halb. '
            'Ihr Zehner-Logarithmus ist darum ein Halb mal drei, also eins Komma fünf. Bedingung: Die Zahl u ist positiv.',
            f(r'\lg\!\left(\sqrt{1000}\right) = \lg\!\left(1000^{\frac{1}{2}}\right)', 260, 56, ein='@Wurzel'),
            f(r'= \tfrac{1}{2} \cdot \lg(1000) = \tfrac{1}{2} \cdot 3 = \fb{1.5}', 380, 56, ein='@darum'),
            n('@\\log_a(u^k) = k \\cdot \\log_a(u)@   für @u \\gt 0@ und jede Zahl @k@', 540, 'blau', 44, ein='@Bedingung')),
         sz('Zerlegen',
            'Mit den drei Regeln zerlegst du einen Logarithmus in einfache Teile. Im Argument steht ein Quotient, im Zähler ein Produkt. '
            'Also: Zehner-Logarithmus von hundert, plus der von x hoch drei, minus der von y. '
            'Der erste ist zwei, beim zweiten kommt die Drei nach vorn. Fertig: zwei plus drei mal Logarithmus x minus Logarithmus y.',
            f(r'\lg\!\left(\dfrac{100\,x^3}{y}\right)', 270, 56, ein=0.6),
            f(r'= \lg(100) + \lg(x^3) - \lg(y)', 420, 56, ein='@Also'),
            f(r'= \fb{2} + \fb{3} \cdot \lg(x) - \lg(y)', 520, 56, ein='@Fertig'),
            n('für @x \\gt 0@ und @y \\gt 0@', 640, 'blau', 44, ein='@Fertig+1.5')),
         sz('Zusammenfassen',
            'Rückwärts fasst du zusammen. Wichtig ist die Reihenfolge: Zuerst kommt jeder Faktor als Exponent ins Argument. '
            'Drei mal Logarithmus von zwei wird zum Logarithmus von zwei hoch drei, also von acht. '
            'Erst dann die Produktregel: acht mal siebenundzwanzig ist zweihundertsechzehn, und das ist sechs hoch drei. '
            'Das Ergebnis ist drei.',
            f(r'3 \cdot \log_6(2) + \log_6(27)', 250, 56, ein=0.6),
            f(r'= \log_6(2^3) + \log_6(27)', 350, 56, ein='@wird'),
            f(r'= \log_6(8 \cdot 27) = \log_6(216)', 450, 56, ein='@Produktregel'),
            f(r'= \log_6(6^3) = \fb{3}', 550, 56, ein='@Ergebnis'),
            n('zuerst Faktor → Exponent, dann zusammenfassen', 680, 'blau', 42, ein='@Ergebnis+1.0')),
         sz('Zwei Fallen',
            'Zwei Fallen. Erstens: Der Logarithmus von x im Quadrat ist nicht das Quadrat des Logarithmus. '
            'Mit x gleich tausend: Der Zehner-Logarithmus von einer Million ist sechs, drei im Quadrat aber neun. '
            'Zweitens: Der Faktor gehört nur zu seinem Logarithmus. Zwei mal Logarithmus von fünf, plus Logarithmus von vier, '
            'ist nicht zwei mal Logarithmus von zwanzig. Richtig: Logarithmus von fünfundzwanzig mal vier, also zwei.',
            f(r'\lg(x^2) = 2 \cdot \lg(x) \;\;\fd{\neq\; (\lg(x))^2}', 250, 54, ein='@Erstens'),
            n('@x = 1000@:   @\\lg(1000^2) = \\lg(1\\,000\\,000) = 6@', 345, 'blau', 42, ein='@Million-0.6'),
            n('aber   @(\\lg(1000))^2 = 3^2 = 9@', 425, 'blau', 42, ein='@Quadrat#3-0.4'),
            f(r'2 \cdot \lg(5) + \lg(4) \;\;\fd{\neq\; 2 \cdot \lg(5 \cdot 4)}', 545, 54, ein='@Zweitens+3.0'),
            n('@2 \\cdot \\lg(5) + \\lg(4) = \\lg(25 \\cdot 4)@', 650, 'gruen', 44, ein='@Richtig'),
            n('@= \\lg(100) = 2@', 730, 'gruen', 44, ein='@also-0.6')),
         MERKE('Zum Mitnehmen: Ein Exponent im Argument wird zum Faktor vor dem Logarithmus, und umgekehrt. '
               'Zerlegen heisst: Produkt, Quotient und Potenz einzeln auflösen. '
               'Zusammenfassen heisst: zuerst die Faktoren als Exponenten ins Argument, dann Summe und Differenz verbinden.',
               '@\\log_a(u^k) = k \\cdot \\log_a(u)@   für @a \\gt 0@, @a \\neq 1@, @u \\gt 0@|'
               'zerlegen:  @\\lg\\!\\left(\\tfrac{100x^3}{y}\\right) = 2 + 3\\lg(x) - \\lg(y)@|'
               'zusammenfassen: zuerst Faktor → Exponent|Achtung:  @\\lg(1000^2) = 6@,  aber  @(\\lg(1000))^2 = 9@', 44),
         jetzt_du('Löse fünf Aufgaben|im Umformer unter dem Clip.', 'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-potenz'
clip('kontrolle-potenz', 'Kontrollfragen: die Potenzregel',
     'Vier Fragen: ein Exponent im Argument, eine dritte Wurzel, ein Logarithmus zum Zerlegen und eine Summe zum Zusammenfassen.',
     ['Logarithmengesetze', 'Potenzregel', 'zerlegen', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Exponent fünf kommt als Faktor nach vorn: fünf mal Logarithmus von neun. '
            'Der Logarithmus von neun zur Basis drei ist zwei, also fünf mal zwei gleich zehn.',
            f(r'\log_3(9^5)', 270, 56, ein=1.0),
            f(r'= 5 \cdot \log_3(9)', 370, 56, ein='@Faktor'),
            f(r'= 5 \cdot 2 = \fb{10}', 470, 56, ein='@also')),
         sz('Frage 2',
            'Die dritte Wurzel ist der Exponent ein Drittel. Er kommt nach vorn: ein Drittel mal Zehner-Logarithmus von hundert, '
            'also ein Drittel mal zwei. Das sind zwei Drittel.',
            f(r'\lg\!\left(\sqrt[3]{100}\right) = \lg\!\left(100^{\frac{1}{3}}\right)', 280, 56, ein=1.0),
            f(r'= \tfrac{1}{3} \cdot \lg(100) = \tfrac{1}{3} \cdot 2', 400, 56, ein='@vorn'),
            f(r'= \fb{\tfrac{2}{3}}', 510, 56, ein='@Das')),
         sz('Frage 3',
            'Im Argument steht ein Produkt: acht mal x hoch fünf. Zuerst die Produktregel: Logarithmus von acht plus Logarithmus von x hoch fünf. '
            'Der erste ist drei, beim zweiten kommt die Fünf nach vorn.',
            f(r'\log_2(8x^5)', 270, 56, ein=1.0),
            f(r'= \log_2(8) + \log_2(x^5)', 370, 56, ein='@Zuerst'),
            f(r'= \fb{3} + \fb{5} \cdot \log_2(x)', 470, 56, ein='@erste')),
         sz('Frage 4',
            'Zuerst der Faktor: drei mal Logarithmus von zwei ist der Logarithmus von acht. '
            'Dann die Produktregel: acht mal hundertfünfundzwanzig ist tausend. Der Zehner-Logarithmus von tausend ist drei.',
            f(r'3 \cdot \lg(2) + \lg(125)', 270, 56, ein=1.0),
            f(r'= \lg(2^3) + \lg(125)', 365, 56, ein='@Faktor'),
            f(r'= \lg(8 \cdot 125)', 460, 56, ein='@Produktregel'),
            f(r'= \lg(1000) = \fb{3}', 555, 56, ein='@Der#3')),
     ], [
         wahl('Frage 1', 'Wie viel ist log₃(9⁵)?', ['10', '7', '45'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Der Exponent 5 wird zum Faktor, nicht zum Summanden.',
               2: 'Das ist 9 · 5. Der Faktor 5 gehört vor den Logarithmus von 9.'},
              sprich='Wie viel ist der Logarithmus von neun hoch fünf zur Basis drei?',
              rueck_sprich={1: 'Der Exponent fünf wird zum Faktor, nicht zum Summanden.',
                            2: 'Das ist neun mal fünf. Der Faktor fünf gehört vor den Logarithmus von neun.'}),
         wahl('Frage 2', 'Bestimme den Zehnerlogarithmus der dritten Wurzel aus 100.', ['2/3', '6', '3/2'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Die dritte Wurzel ist der Exponent 1/3, nicht 3.',
               2: 'Welcher Exponent gehört zur dritten Wurzel, und wo steht er nach der Potenzregel?'},
              sprich='Bestimme den Zehner-Logarithmus der dritten Wurzel aus hundert.',
              rueck_sprich={1: 'Die dritte Wurzel ist der Exponent ein Drittel, nicht drei.',
                            2: 'Welcher Exponent gehört zur dritten Wurzel, und wo steht er nach der Potenzregel?'}),
         wahl('Frage 3', 'Zerlege log₂(8x⁵) für x > 0.', ['3 + 5 · log₂(x)', '15 · log₂(x)', '5 · log₂(8x)'], 0, pos=0, rueck=
              {0: 'Ja.', 1: 'Die 8 gibt einen eigenen Summanden: log₂(8) = 3. Summanden werden nicht multipliziert.',
               2: 'Der Exponent 5 gehört nur zu x, nicht zu 8x.'},
              sprich='Zerlege den Logarithmus von acht x hoch fünf zur Basis zwei, für positives x.',
              rueck_sprich={1: 'Die Acht gibt einen eigenen Summanden: Ihr Logarithmus ist drei. Summanden werden nicht multipliziert.',
                            2: 'Der Exponent fünf gehört nur zu x, nicht zu acht x.'}),
         wahl('Frage 4', 'Fasse zusammen: 3 · lg(2) + lg(125).', ['3', 'lg(750)', 'lg(131)'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Der Faktor 3 wird zum Exponenten: 2³ = 8, nicht 3 · 2 = 6.',
               2: 'Hier stecken zwei Fehler: Was wird aus dem Faktor 3, und was aus der Summe zweier Logarithmen?'},
              sprich='Fasse zusammen: drei mal Zehner-Logarithmus von zwei, plus Zehner-Logarithmus von hundertfünfundzwanzig.',
              rueck_sprich={1: 'Der Faktor drei wird zum Exponenten: zwei hoch drei ist acht, nicht drei mal zwei gleich sechs.',
                            2: 'Hier stecken zwei Fehler: Was wird aus dem Faktor drei, und was aus der Summe zweier Logarithmen?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Beispiele: log₂(20) ≈ 4.32 (eigenes, schliesst an Kapitel 2 an), log₄(8) = 3/2 (Themenseite «Basiswechsel», Beispiel 2).
CLIP = 'basiswechsel'
E5 = 7.5 / 1.30103            # Länge einer Einheit im Balkenbild: lg(20) ≈ 1.301 wird 7.5 breit
B2 = 0.30103 * E5             # Länge von lg(2)
clip('basiswechsel', 'Basiswechsel: jeden Logarithmus mit einer anderen Basis berechnen',
     'Der Logarithmus zu einer beliebigen Basis als Quotient zweier Logarithmen derselben Basis: hergeleitet an '
     'log₂(20), allgemein formuliert, exakt ausgewertet bei log₄(8), mit dem Kehrwert beim Tauschen von Basis und '
     'Argument und einer typischen Falle.',
     ['Basiswechsel', 'Logarithmus', 'Zehnerlogarithmus', 'natürlicher Logarithmus', 'Kehrwert'], [
         sz('Genauer als einschachteln',
            'Der Logarithmus von zwanzig zur Basis zwei liegt zwischen vier und fünf. Genauer geht es mit einem Trick. '
            'Gesucht ist x mit zwei hoch x gleich zwanzig. Nimm auf beiden Seiten den Zehner-Logarithmus. '
            'Links kommt der Exponent x nach vorn: x mal Logarithmus von zwei. Teile durch den Logarithmus von zwei: '
            'x ist Logarithmus von zwanzig durch Logarithmus von zwei, rund vier Komma drei zwei.',
            f(r'\fa{2}^{\fb{x}} = \fc{20}', 240, 54, ein='@Gesucht'),
            f(r'\lg(\fa{2}^{\fb{x}}) = \lg(\fc{20})', 330, 54, ein='@Nimm'),
            f(r'\fb{x} \cdot \lg(\fa{2}) = \lg(\fc{20})', 420, 54, ein='@Links'),
            f(r'\fb{x} = \dfrac{\lg(\fc{20})}{\lg(\fa{2})} \approx \dfrac{1.301}{0.301}', 560, 50, ein='@Teile'),
            f(r'\approx \fb{4.32}', 690, 54, ein='@rund'),
            bild(ST((1.2, 6.4), (1.2 + 7.5, 6.4), 3, 16),
                 TX(1.2 + 3.75, 6.9, 'lg(20) ≈ 1.301', 3, 34),
                 *[ST((r3(1.2 + k * B2 + 0.05), 5.0), (r3(1.2 + (k + 1) * B2 - 0.05), 5.0), 1, 16, ein='@Teile+%.2f' % (1.0 + 0.45 * k)) for k in range(4)],
                 ST((r3(1.2 + 4 * B2 + 0.05), 5.0), (8.7, 5.0), 1, 16, deckkraft=0.45, ein='@Teile+2.8'),
                 TX(r3(1.2 + B2 / 2), 4.3, 'lg(2)', 1, 30, ein='@Teile+1.0'),
                 TX(1.2 + 3.75, 3.3, 'lg(2) passt 4.32-mal in lg(20)', 2, 32, ein='@rund'),
                 ein='@Teile+0.6')),
         sz('Der Basiswechsel',
            'Das gilt allgemein und heisst Basiswechsel: Der Logarithmus von b zur Basis a ist der Logarithmus von b '
            'durch den Logarithmus von a, beide zur selben neuen Basis c. Welche neue Basis du nimmst, ist egal. '
            'Üblich sind der Zehner-Logarithmus und der natürliche Logarithmus mit der Basis e, rund zwei Komma sieben eins acht. '
            'Mit beiden kommt dasselbe heraus.',
            f(r'\log_{\fa{a}}(\fc{b}) = \dfrac{\log_c(\fc{b})}{\log_c(\fa{a})}', 280, 58, ein='@Basiswechsel'),
            n('@a, c \\gt 0@;   @a, c \\neq 1@;   @b \\gt 0@', 430, 'blau', 44, ein='@egal'),
            n('@\\lg = \\log_{10}@  und  @\\ln = \\log_e@  mit  @e \\approx 2.718@', 530, 'blau', 44, ein='@Üblich'),
            f(r'\log_2(20) = \dfrac{\ln(20)}{\ln(2)} \approx \dfrac{2.996}{0.693} \approx \fb{4.32}', 680, 50, ein='@beiden')),
         sz('Exakt mit passender Basis',
            'Manchmal geht es ohne Rechner. Gesucht ist der Logarithmus von acht zur Basis vier. '
            'Vier und acht sind beides Potenzen von zwei. Wähle darum die neue Basis zwei: '
            'Logarithmus von acht ist drei, Logarithmus von vier ist zwei. Das Ergebnis ist drei Halbe. '
            'Die Probe: Vier hoch drei Halbe ist die Wurzel aus vier, hoch drei, also acht.',
            f(r'\log_{\fa{4}}(\fc{8}) = \dfrac{\log_2(\fc{8})}{\log_2(\fa{4})}', 290, 56, ein='@Wähle'),
            f(r'= \dfrac{3}{2}', 450, 56, ein='@Ergebnis'),
            n('Probe:  @4^{\\frac{3}{2}} = \\left(\\sqrt{4}\\right)^3 = 2^3 = 8@', 600, 'gruen', 46, ein='@Probe')),
         sz('Basis und Argument tauschen',
            'Tauschst du Basis und Argument, entsteht der Kehrwert. Der Logarithmus von vier zur Basis acht ist zwei Drittel, '
            'denn im Bruch tauschen Zähler und Nenner die Plätze. Das Produkt der beiden ist immer eins.',
            f(r'\log_{\fa{8}}(\fc{4}) = \dfrac{\log_2(\fc{4})}{\log_2(\fa{8})} = \dfrac{2}{3}', 290, 56, ein='@Kehrwert>+0.3'),
            f(r'\log_a(b) \cdot \log_b(a) = 1', 480, 56, ein='@Produkt'),
            n('für @a, b \\gt 0@ und @a, b \\neq 1@', 600, 'blau', 44, ein='@immer')),
         sz('Die Falle',
            'Eine Falle zum Schluss: Der Quotient zweier Logarithmen ist nicht der Logarithmus des Quotienten. '
            'Logarithmus von zwanzig durch Logarithmus von zwei ist rund vier Komma drei zwei. '
            'Der Logarithmus von zwanzig durch zwei wäre der Zehner-Logarithmus von zehn, also eins.',
            f(r'\dfrac{\lg(20)}{\lg(2)} \approx 4.32', 280, 56, ein='@rund-2.5'),
            f(r'\fd{\lg\!\left(\dfrac{20}{2}\right) = \lg(10) = 1}', 450, 56, ein='@wäre-1.5'),
            n('Quotient zweier Logarithmen  ≠  Logarithmus des Quotienten', 610, 'rot', 42, ein='@wäre+1.5')),
         MERKE('Zum Mitnehmen: Mit dem Basiswechsel schreibst du jeden Logarithmus als Quotienten zweier Logarithmen derselben Basis: '
               'Argument oben, alte Basis unten. Sind Basis und Argument Potenzen derselben Zahl, geht es exakt. Sonst hilft der Rechner.',
               '@\\log_a(b) = \\dfrac{\\log_c(b)}{\\log_c(a)}@   für @a, c \\gt 0@; @a, c \\neq 1@; @b \\gt 0@|Argument oben, alte Basis unten|'
               'exakt:  @\\log_4(8) = \\tfrac{3}{2}@      mit Rechner:  @\\log_2(20) \\approx 4.32@|@\\log_a(b) \\cdot \\log_b(a) = 1@', 44),
         jetzt_du('Löse fünf Aufgaben|in der Simulation unter dem Clip.', 'Jetzt du: Löse die Aufgaben in der Simulation unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-basiswechsel'
clip('kontrolle-basiswechsel', 'Kontrollfragen: Basiswechsel',
     'Vier Fragen: den Basiswechsel richtig ansetzen, einen Logarithmus exakt bestimmen, Basis und Argument tauschen '
     'und einen Quotienten zweier Logarithmen deuten.',
     ['Basiswechsel', 'Logarithmus', 'Kehrwert', 'Kontrollfragen'], [
         sz('Frage 1',
            'Argument oben, alte Basis unten: der Logarithmus von zwölf, geteilt durch den Logarithmus von fünf. '
            'Das gibt rund eins Komma fünf vier. '
            'Das passt: Fünf hoch eins ist fünf, fünf hoch zwei ist fünfundzwanzig, und zwölf liegt dazwischen.',
            f(r'\log_{\fa{5}}(\fc{12}) = \dfrac{\lg(\fc{12})}{\lg(\fa{5})}', 290, 56, ein=1.0),
            f(r'\approx 1.54', 440, 56, ein='@rund'),
            n('@5^1 = 5 \\lt 12 \\lt 25 = 5^2@', 560, 'gruen', 46, ein='@passt')),
         sz('Frage 2',
            'Neun und zweihundertdreiundvierzig sind Potenzen von drei. Mit der neuen Basis drei: Logarithmus von zweihundertdreiundvierzig ist fünf, '
            'Logarithmus von neun ist zwei. Das Ergebnis ist fünf Halbe.',
            f(r'\log_{\fa{9}}(\fc{243}) = \dfrac{\log_3(\fc{243})}{\log_3(\fa{9})}', 290, 56, ein=1.0),
            f(r'= \dfrac{5}{2}', 450, 56, ein='@Ergebnis')),
         sz('Frage 3',
            'Basis und Argument sind getauscht, also entsteht der Kehrwert: eins durch zwei Komma acht eins, rund null Komma drei sechs. '
            'Das passt: Sieben hoch null Komma drei sechs ist etwa zwei.',
            f(r'\log_7(2) = \dfrac{1}{\log_2(7)} \approx \dfrac{1}{2.81}', 290, 56, ein=1.0),
            f(r'\approx 0.36', 440, 56, ein='@rund'),
            n('Probe:  @7^{0.36} \\approx 2@', 560, 'gruen', 46, ein='@passt')),
         sz('Frage 4',
            'Ein Quotient zweier Logarithmen derselben Basis ist ein Basiswechsel, rückwärts gelesen: '
            'der Logarithmus von achtzig zur Basis zwei, rund sechs Komma drei zwei.',
            f(r'\dfrac{\lg(\fc{80})}{\lg(\fa{2})} = \log_{\fa{2}}(\fc{80})', 290, 56, ein=1.0),
            n('nicht @\\lg(80 : 2)@ und nicht @\\lg(80 - 2)@', 560, 'rot', 44, ein='@rückwärts'),
            f(r'\approx 6.32', 440, 56, ein='@rund')),
     ], [
         wahl('Frage 1', 'Wie berechnest du log₅(12) mit dem Zehnerlogarithmus?', ['lg(12) : lg(5)', 'lg(5) : lg(12)', 'lg(12 : 5)'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Das Argument steht oben, die alte Basis unten.',
               2: 'Das ist der Logarithmus eines Quotienten. Gebraucht wird der Quotient zweier Logarithmen.'},
              sprich='Wie berechnest du den Logarithmus von zwölf zur Basis fünf mit dem Zehner-Logarithmus?',
              rueck_sprich={1: 'Das Argument steht oben, die alte Basis unten.',
                            2: 'Das ist der Logarithmus eines Quotienten. Gebraucht wird der Quotient zweier Logarithmen.'}),
         wahl('Frage 2', 'Bestimme log₉(243) ohne Rechner.', ['5/2', '27', '2/5'], 0, pos=0, rueck=
              {0: 'Ja.', 1: 'Das ist 243 : 9. Schreib beide Zahlen als Potenzen von 3.',
               2: 'Zähler und Nenner sind vertauscht: Das Argument 243 gehört nach oben.'},
              sprich='Bestimme den Logarithmus von zweihundertdreiundvierzig zur Basis neun ohne Rechner.',
              rueck_sprich={1: 'Das ist zweihundertdreiundvierzig durch neun. Schreib beide Zahlen als Potenzen von drei.',
                            2: 'Zähler und Nenner sind vertauscht: Das Argument zweihundertdreiundvierzig gehört nach oben.'}),
         wahl('Frage 3', 'log₂(7) ≈ 2.81. Wie gross ist log₇(2)?', ['≈ 0.36', '≈ −2.81', '≈ 2.81'], 0, pos=2, rueck=
              {0: 'Ja.', 1: 'Tauschen von Basis und Argument gibt den Kehrwert, nicht die Gegenzahl.',
               2: '7 hoch 2.81 ist viel grösser als 2. Was geschieht beim Tauschen?'},
              sprich='Der Logarithmus von sieben zur Basis zwei ist rund zwei Komma acht eins. Wie gross ist der Logarithmus von zwei zur Basis sieben?',
              rueck_sprich={1: 'Tauschen von Basis und Argument gibt den Kehrwert, nicht die Gegenzahl.',
                            2: 'Sieben hoch zwei Komma acht eins ist viel grösser als zwei. Was geschieht beim Tauschen?'}),
         wahl('Frage 4', 'Was ist dasselbe wie lg(80) : lg(2)?', ['log₂(80)', 'lg(40)', 'lg(78)'], 0, pos=1, rueck=
              {0: 'Ja.', 1: 'Das wäre lg(80 : 2). Hier steht aber ein Quotient zweier Logarithmen.',
               2: 'Das wäre lg(80 − 2). Für eine Differenz im Argument gibt es kein Gesetz.'},
              sprich='Was ist dasselbe wie Zehner-Logarithmus von achtzig, geteilt durch Zehner-Logarithmus von zwei?',
              rueck_sprich={1: 'Das wäre der Logarithmus von achtzig durch zwei. Hier steht aber ein Quotient zweier Logarithmen.',
                            2: 'Das wäre der Logarithmus von achtzig minus zwei. Für eine Differenz im Argument gibt es kein Gesetz.'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
