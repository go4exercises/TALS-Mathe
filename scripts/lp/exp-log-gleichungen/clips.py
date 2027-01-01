"""Erzeugt die zehn Drehbücher des Leitprogramms Exponential- und Logarithmusgleichungen (SP 2.2b, 25.12.2026).

  python3 scripts/lp/exp-log-gleichungen/clips.py

Clips `s2-2b-lp-*`, Reihe «Exponential- und Logarithmusgleichungen (Leitprogramm)», Theme `begreifbar-schlicht`,
alle `"probe": true`. Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen stehen als Anker '@wort' (erstes Wort, das so beginnt), '@wort#2' (zweites
Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende). `sz()` löst sie auf: mit den gemessenen
Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper), solange der Sprechertext der Szene dort unverändert
steht — sonst mit einer Schätzung aus der Lage im Text. Anker nie auf Zahlwörter legen: Whisper schreibt sie als
Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es nach der
Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Gerüst (Anker, sz, wahl, clip) aus scripts/lp/terme-strukturen/clips.py übernommen. Aufbau: Rechnung links (x 150),
die Umformung rechts neben der Zeile (x 700), wo es hilft ein Bild rechts (x 1010, y 175, 760 × 760): die Kurve der
Potenz a^x oder des Logarithmus als Formelkurve («formel»), dazu waagrechte Linien für die rechte Seite.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Gleichung, die Potenz, die Basis            \\fa{…}
  2 orange = die Umformung, die Substitution u               \\fb{…}
  3 grün   = Lösung                                          \\fc{…}
  4 rot    = Fehler, Scheinlösung, was wegfällt              \\fd{…}
  5 Tinte  = neutral

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — Formeln und Notizen links
erscheinen ab 1.0 s (nach der Antwort, das besorgt `sz()`); die Kontrollclips haben keine Grafik.
Alle Rechnungen stehen auch in pruefe_zahlen.py und sind dort mit python3 nachgerechnet.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's2-2b-lp-'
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
             geraden=list(geraden), punkte=list(punkte), pfeile=True, **W)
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


def f(t, y, g=52, ein=0.8, x=LX, geg=False):
    d = dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)
    if geg:
        d['_geg'] = True     # das Gegebene einer Kontrollfrage: steht schon da, wenn die Frage erscheint (sz)
    return d


def op(t, y, ein, g=40, falsch=False, x=None):
    """Die Regel rechts neben der Zeile, orange (wie im Umformer der Seite); rot, wenn der Schritt falsch ist."""
    return dict(typ='notiz', text=t, x=x or OX, y=y - 6, groesse=g, farbe='rot' if falsch else 'orange', ein=ein)


def n(t, y, farbe='blau', g=44, ein=2.4, x=LX, geg=False):
    d = dict(typ='notiz', text=t, x=x, y=y, groesse=g, farbe=farbe, ein=ein)
    if geg:
        d['_geg'] = True
    return d


def titel(t, y=280, g=80):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    if name.startswith('Frage'):
        # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s; alle Formeln und Notizen links erscheinen erst nach der
        # Antwort (ab 1.0 s) und in der Reihenfolge des Drehbuchs, je mindestens 0.6 s nach der vorigen Zeile — sonst
        # stünde eine Ergebniszeile vor der Ausgangsgleichung (Prüfung 11.10.2026, H5/M4). Gegebene Bilder bleiben.
        # Das GEGEBENE (geg=True: die Gleichung, nach der gefragt wird) steht dagegen von Anfang an als Formel da:
        # Hochzeichen im Fragetext sind am Handy nicht lesbar (Prüfung 26.12.2026, M6).
        vorher = None
        for e in s['elemente']:
            if e.pop('_geg', False):
                e['ein'] = 0.0
                continue
            if e['typ'] in ('formel', 'notiz') and e.get('x') == LX:
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
            elif e['typ'] in ('formel',) and e.get('ein', 1.0) < 1.0:
                e['ein'] = 1.0
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, dreh_text=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild).
    dreh_text: früherer Fragetext, an dem die Drehung hängt — so bleibt die Reihenfolge der Antworten (und damit die
    Zuordnung der schon gesprochenen Rückmeldungen f<i>-r<k>) gleich, wenn nur der angezeigte Text ändert."""
    k = zlib.crc32((szene + '|' + (dreh_text or text)).encode('utf-8')) % len(opt)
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
        alte = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alte}
        nach_name = {q['name']: q.get('dauer') for q in alte}
        for i_, q in enumerate(szenen):
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
            elif nach_name.get(q['name']):
                # Text geändert: Die alte Dauer bleibt stehen, damit build-clip-ton.py --szenen die Spur schneiden kann.
                q['dauer'] = nach_name[q['name']]
                print('   NEU ZU SPRECHEN: %s%s --szenen %d  («%s»)' % (PREFIX, name, i_ + 1, q['name']))
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Gleichungen · Exponential und Logarithmus',
         'fach': 'Schwerpunktfach', 'lerngebiet': '2 · Gleichungen, Ungleichungen und Gleichungssysteme',
         'lektion': ['s2-2b'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-25',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Exponential- und Logarithmusgleichungen (Leitprogramm)', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms exp-log-gleichungen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

# ---------------------------------------------------------------- Bilder: Flächen und Streifen im Fenster 10 × 10
W10 = dict(xbereich=[0, 10], ybereich=[0, 10], achsen=False, raster=False)

# ---------------------------------------------------------------- Bilder: Formelkurven
def yt(*werte):
    return [[w, ('%g' % w).replace('-', '−')] for w in werte]


def kv(formel, farbe=1, **kw):
    d = dict(formel=formel, farbe=farbe)
    d.update(kw)
    return d


def hl(y, farbe=2, x0=None, x1=None, **kw):
    """Waagrechte gestrichelte Linie auf der Höhe y (die rechte Seite der Gleichung)."""
    d = {'von': [x0, y], 'bis': [x1, y], 'farbe': farbe, 'gestrichelt': True, 'dicke': 4}
    d.update(kw)
    return d


FOLGE = {'vergleichen': 1, 'kontrolle-vergleichen': 2, 'logarithmieren': 3, 'kontrolle-logarithmieren': 4,
         'substituieren': 5, 'kontrolle-substituieren': 6, 'logarithmusgleichungen': 7,
         'kontrolle-logarithmusgleichungen': 8, 'weg': 9, 'kontrolle-weg': 10}
UF = 'Löse sechs Aufgaben|im Umformer unter dem Clip.'
UFS = 'Jetzt du: sechs Aufgaben im Umformer.'

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiele: 2^x = 64, 5^{2x−1} = 125, 4^x = 8 (typischer Fehler 8 : 4 = 2 gibt ein anderes Resultat als 3/2),
# 3^x = −9 und 3^x = 1/9. Die Themenseite nimmt 5^{2x−3} = 625.
CLIP = 'vergleichen'
WA = dict(xbereich=[-1.5, 7.5], ybereich=[-8, 76], xteilung=yt(2, 4, 6), yteilung=yt(16, 32, 48, 64))
WB = dict(xbereich=[-3.5, 3.5], ybereich=[-11, 11], xteilung=yt(-3, -2, -1, 1, 2, 3), yteilung=yt(-9, -6, -3, 3, 6, 9))
clip('vergleichen', 'Gleiche Basis: Exponenten vergleichen',
     'Die Unbekannte steht im Exponenten: beide Seiten als Potenz derselben Basis schreiben und die Exponenten gleichsetzen. '
     'Gezeigt an 2ˣ = 64, an 4ˣ = 8 und an 3ˣ = −9, das keine Lösung hat.',
     ['Exponentialgleichung', 'gleiche Basis', 'Exponentenvergleich', 'Potenzgesetze', 'keine Lösung'], [
         sz('Die Unbekannte im Exponenten',
            'Zwei hoch x gleich vierundsechzig. Die Unbekannte steht im Exponenten: Das ist eine Exponentialgleichung. '
            'Schreib vierundsechzig als Potenz von zwei: zwei hoch sechs. Jetzt stehen links und rechts Potenzen mit derselben Basis. '
            'Die Kurve von zwei hoch x steigt ständig, jede positive Höhe erreicht sie genau einmal. '
            'Darum sind die Potenzen nur gleich, wenn die Exponenten gleich sind: x gleich sechs.',
            f(r'\fa{2}^{x} = 64', 250, 58, ein=0.6),
            n('Exponentialgleichung', 340, 'blau', 42, ein='@Exponentialgleichung'),
            f(r'\fa{2}^{x} = \fa{2}^{6}', 440, 58, ein='@Schreib+1.6'),
            n('gleiche Basis:|Exponenten vergleichen', 545, 'orange', 42, ein='@Darum'),
            f(r'\fc{x = 6}', 690, 58, ein='@Exponenten#2+0.6'),
            graf(WA, kurven=[kv('2**x', 1, bis=6.25)], ein='@Kurve-0.3',
                 strecken=[hl(64, 2, -1.5, 7.5, ein='@Höhe'),
                           {'von': [6, 64], 'bis': [6, 0], 'farbe': 3, 'gestrichelt': True, 'dicke': 4, 'ein': '@Exponenten#2+0.6'}],
                 punkte=[pt(6, 64, 3, '(6 | 64)', [3.7, 67], ein='@Exponenten#2+0.6')])),
         sz('Ein Term im Exponenten',
            'Auch wenn oben ein ganzer Term steht, geht es so. Fünf hoch, zwei x minus eins, gleich hundertfünfundzwanzig. '
            'Hundertfünfundzwanzig ist fünf hoch drei. Die Basis ist gleich, also vergleichst du die Exponenten: zwei x minus eins gleich drei. '
            'Das ist eine lineare Gleichung mit der Lösung x gleich zwei. Die Probe: Fünf hoch drei ist hundertfünfundzwanzig.',
            f(r'\fa{5}^{2x-1} = 125', 250, 58, ein=1.0),
            f(r'\fa{5}^{\fb{2x-1}} = \fa{5}^{\fb{3}}', 350, 58, ein='@ist'),
            op('Exponenten vergleichen', 350, '@vergleichst', 38),
            f(r'\fb{2x - 1 = 3}', 450, 58, ein='@Exponenten+0.8'),
            f(r'\fc{x = 2}', 550, 58, ein='@Lösung'),
            n('Probe: @5^{2 \\cdot 2 - 1} = 5^3 = 125@', 670, 'gruen', 44, ein='@Probe')),
         sz('Die Basis umschreiben',
            'Vier hoch x gleich acht. Acht ist keine Potenz von vier. Aber beide Zahlen sind Potenzen von zwei: '
            'Vier ist zwei Quadrat, acht ist zwei hoch drei. Bei der Potenz einer Potenz werden die Exponenten multipliziert: '
            'Links steht zwei hoch zwei x. Jetzt vergleichen: zwei x gleich drei, also x gleich drei Halbe. '
            'Der typische Fehler: acht durch vier rechnen. Das gäbe zwei, aber vier hoch zwei ist sechzehn.',
            f(r'4^{x} = 8', 250, 58, ein=0.6),
            f(r'\left(\fa{2}^2\right)^{x} = \fa{2}^3', 340, 58, ein='@Quadrat+0.8'),
            f(r'\fa{2}^{\fb{2x}} = \fa{2}^{\fb{3}}', 430, 58, ein='@multipliziert'),
            f(r'\fb{2x = 3}', 520, 58, ein='@Jetzt+0.8'),
            f(r'\fc{x = \tfrac{3}{2}}', 610, 58, ein='@also'),
            n('nicht @8 : 4 = 2@, denn @4^2 = 16@', 730, 'rot', 44, ein='@typische')),
         sz('Keine Lösung',
            'Drei hoch x gleich minus neun. Schau auf die Kurve von drei hoch x: Sie liegt überall über der x-Achse. '
            'Nach links kommt sie der Achse beliebig nahe, erreicht sie aber nie. Eine Potenz mit positiver Basis ist immer positiv. '
            'Die Höhe minus neun erreicht sie nicht: Die Lösungsmenge ist leer. Anders bei einem Neuntel. Das ist positiv, '
            'nämlich drei hoch minus zwei. Also ist x gleich minus zwei. Der Exponent darf negativ sein, die rechte Seite nicht.',
            f(r'\fa{3}^{x} = \fd{-9}', 250, 58, ein=0.6),
            n('@3^x \\gt 0@ für jedes @x@', 350, 'blau', 44, ein='@Potenz'),
            f(r'\fc{\mathbb{L} = \{\,\}}', 440, 58, ein='@leer-0.6'),
            f(r'\fa{3}^{x} = \tfrac{1}{9} = \fa{3}^{-2}', 570, 58, ein='@nämlich'),
            f(r'\fc{x = -2}', 680, 58, ein='@Also'),
            graf(WB, kurven=[kv('3**x', 1, bis=2.15)], ein='@Schau',
                 strecken=[hl(-9, 4, -3.5, 3.5, ein='@Höhe')],
                 punkte=[pt(-2, 1 / 9, 3, '(−2 | 1/9)', [-3.3, 1.5], ein='@Also')])),
         MERKE('Zum Mitnehmen: Schreib beide Seiten als Potenz derselben Basis. Dann setzt du die Exponenten gleich. '
               'Ist die Potenz gleich null oder gleich einer negativen Zahl, gibt es keine Lösung.',
               'beide Seiten als Potenz derselben Basis|Exponenten gleichsetzen, lösen, Probe|'
               '@a^{T} = b@ mit @b \\leq 0@: keine Lösung|der Exponent darf negativ oder ein Bruch sein', 42),
         jetzt_du(UF, UFS),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-vergleichen'
clip('kontrolle-vergleichen', 'Kontrollfragen: Exponenten vergleichen',
     'Vier Fragen: gleiche Basis herstellen, eine negative rechte Seite, Exponenten gleichsetzen und ein Bruch als Lösung.',
     ['Exponentialgleichung', 'Exponentenvergleich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Neun und siebenundzwanzig sind beide Potenzen von drei. Links steht darum drei hoch zwei x, rechts drei hoch drei. '
            'Die Exponenten: zwei x gleich drei. Also ist x gleich drei Halbe.',
            f(r'9^{x} = 27', 270, 58, geg=True),
            f(r'\fa{3}^{\fb{2x}} = \fa{3}^{\fb{3}}', 370, 58, ein='@Links'),
            f(r'\fb{2x = 3} \;\Rightarrow\; \fc{x = \tfrac{3}{2}}', 470, 58, ein='@Exponenten+1.4')),
         sz('Frage 2',
            'Eine Potenz von fünf ist immer positiv. Minus hundertfünfundzwanzig erreicht sie nie. '
            'Die Lösungsmenge ist leer. Minus drei löst eine andere Gleichung: Fünf hoch minus drei ist ein Hundertfünfundzwanzigstel.',
            f(r'5^{x} = -125', 270, 58, geg=True),
            n('@5^x \\gt 0@ für jedes @x@', 370, 'blau', 44, ein='@immer'),
            f(r'\fc{\mathbb{L} = \{\,\}}', 460, 58, ein='@leer-0.6'),
            n('@5^{-3} = \\tfrac{1}{125}@, nicht @-125@', 590, 'rot', 44, ein='@löst')),
         sz('Frage 3',
            'Die Basis ist auf beiden Seiten zwei. Also sind die Exponenten gleich: x plus eins gleich drei x minus fünf. '
            'Bring die x nach rechts und die Zahlen nach links: sechs gleich zwei x. Also ist x gleich drei.',
            f(r'\fa{2}^{x+1} = \fa{2}^{3x-5}', 270, 58, geg=True),
            f(r'\fb{x + 1 = 3x - 5}', 370, 58, ein='@Exponenten'),
            f(r'6 = 2x', 470, 58, ein='@Bring+2.0'),
            f(r'\fc{x = 3}', 570, 58, ein='@Also#2')),
         sz('Frage 4',
            'Acht ist zwei hoch drei. Links steht also zwei hoch drei x, rechts zwei hoch eins. '
            'Die Exponenten: drei x gleich eins. Die Lösung ist ein Drittel.',
            f(r'8^{x} = 2', 270, 58, geg=True),
            f(r'\fa{2}^{\fb{3x}} = \fa{2}^{\fb{1}}', 370, 58, ein='@Links'),
            f(r'\fb{3x = 1}', 470, 58, ein='@Exponenten+0.8'),
            f(r'\fc{x = \tfrac{1}{3}}', 570, 58, ein='@Lösung')),
     ], [
         wahl('Frage 1', 'Welche Lösung hat 9ˣ = 27?', ['x = 3/2', 'x = 3', 'x = 2/3'], 0,
              {0: 'Ja.', 1: 'Das wäre 27 : 9. Prüfe: 9³ ist 729.', 2: 'Schreib 9 und 27 als Potenzen von 3. Welcher Exponent gehört zu welcher Zahl?'},
              sprich='Welche Lösung hat die Gleichung neun hoch x gleich siebenundzwanzig?',
              rueck_sprich={1: 'Das wäre siebenundzwanzig geteilt durch neun. Prüfe: Neun hoch drei ist siebenhundertneunundzwanzig.',
                            2: 'Schreib neun und siebenundzwanzig als Potenzen von drei. Welcher Exponent gehört zu welcher Zahl?'}),
         wahl('Frage 2', 'Welche Lösungsmenge hat 5ˣ = −125?', ['{ }', '{−3}', '{3}'], 0,
              {0: 'Ja.', 1: 'Rechne nach: Wie viel ist 5 hoch −3?', 2: 'Rechne nach: 5³ ist 125, nicht −125.'},
              sprich='Welche Lösungsmenge hat die Gleichung fünf hoch x gleich minus hundertfünfundzwanzig?',
              rueck_sprich={1: 'Rechne nach: Wie viel ist fünf hoch minus drei?',
                            2: 'Rechne nach: Fünf hoch drei ist hundertfünfundzwanzig, nicht minus hundertfünfundzwanzig.'}),
         wahl('Frage 3', 'Gleiche Basis links und rechts: Welche Lösung hat die Gleichung?', ['x = 3', 'x = −2', 'keine'], 0, dreh_text='Welche Lösung hat 2ˣ⁺¹ = 2³ˣ⁻⁵?',
              rueck={0: 'Ja.', 1: 'Achte auf die Vorzeichen, wenn du die Glieder auf die andere Seite bringst.',
               2: 'Die Basis ist gleich: Setz die Exponenten gleich und löse die lineare Gleichung.'},
              sprich='Welche Lösung hat die Gleichung: zwei hoch, x plus eins, gleich zwei hoch, drei x minus fünf?',
              rueck_sprich={1: 'Achte auf die Vorzeichen, wenn du die Glieder auf die andere Seite bringst.',
                            2: 'Die Basis ist gleich: Setz die Exponenten gleich und löse die lineare Gleichung.'}),
         wahl('Frage 4', 'Welche Lösung hat 8ˣ = 2?', ['x = 1/3', 'x = 1/4', 'x = 3'], 0,
              {0: 'Ja.', 1: 'Das wäre 2 : 8. Schreib 8 als Potenz von 2.', 2: 'Prüfe: 8³ ist 512. Welche Seite trägt den Exponenten 3?'},
              sprich='Welche Lösung hat die Gleichung acht hoch x gleich zwei?',
              rueck_sprich={1: 'Das wäre zwei geteilt durch acht. Schreib acht als Potenz von zwei.',
                            2: 'Prüfe: Acht hoch drei ist fünfhundertzwölf. Welche Seite trägt den Exponenten drei?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Beispiele: 3^x = 20 (≈ 2.727), 5 · 2^x = 60 (Fehler 10^x = 60 gäbe 1.778 statt 3.585), 2^{x+1} = 3^x (≈ 1.710).
# Die Themenseite nimmt 6^x = 50.
CLIP = 'logarithmieren'
WC = dict(xbereich=[-1.2, 4.2], ybereich=[-4, 32], xteilung=yt(1, 2, 3, 4), yteilung=yt(9, 20, 27))
clip('logarithmieren', 'Logarithmieren: wenn die Basen nicht passen',
     'Lässt sich die rechte Seite nicht als Potenz der Basis schreiben, liefert der Logarithmus den Exponenten: exakt als '
     'Logarithmus, genähert mit dem Basiswechsel. Dazu: die Potenz zuerst allein stellen und zwei verschiedene Basen.',
     ['Exponentialgleichung', 'Logarithmieren', 'Basiswechsel', 'exakte Lösung', 'Näherung'], [
         sz('Zwischen zwei Potenzen',
            'Drei hoch x gleich zwanzig. Zwanzig ist keine Potenz von drei: Drei Quadrat ist neun, drei hoch drei ist schon siebenundzwanzig. '
            'Die Kurve zeigt: Die Lösung liegt zwischen zwei und drei. Für genau diesen Exponenten gibt es einen Namen: '
            'den Logarithmus von zwanzig zur Basis drei. Das ist die exakte Lösung.',
            f(r'\fa{3}^{x} = 20', 250, 58, ein=0.6),
            n('@3^2 = 9 \\ \\lt\\ 20 \\ \\lt\\ 27 = 3^3@', 370, 'blau', 44, ein='@schon'),
            f(r'\fc{x = \log_{\fa{3}}(20)}', 500, 58, ein='@Namen'),
            n('die exakte Lösung', 600, 'gruen', 44, ein='@exakte'),
            graf(WC, kurven=[kv('3**x', 1, bis=3.12)], ein='@keine',
                 strecken=[hl(20, 2, -1.2, 4.2, ein='@Kurve'),
                           {'von': [2.727, 20], 'bis': [2.727, 0], 'farbe': 3, 'gestrichelt': True, 'dicke': 4, 'ein': '@Lösung'}],
                 punkte=[pt(2, 9, 5, '(2 | 9)', [1.0, 10.8], ein='@Quadrat'), pt(3, 27, 5, '(3 | 27)', [1.75, 28.3], ein='@schon'),
                         pt(2.727, 20, 3, ein='@Lösung')])),
         sz('Die Näherung',
            'Für den Zahlenwert nimmst du den Taschenrechner. Dabei hilft der Basiswechsel: Logarithmus von zwanzig, geteilt durch Logarithmus von drei. '
            'Das gibt ungefähr zwei Komma sieben zwei sieben. Kontrolle: Der Wert liegt zwischen zwei und drei. '
            'Schreib bei einer Näherung das Ungefähr-Zeichen, und runde erst am Schluss.',
            f(r'x = \log_{3}(20)', 240, 58, ein=0.6),
            f(r'= \dfrac{\lg(20)}{\lg(3)}', 360, 58, ein='@Basiswechsel'),
            f(r'\approx \fc{2.727}', 530, 58, ein='@ungefähr'),
            n('Kontrolle: @2 \\lt 2.727 \\lt 3@', 630, 'gruen', 44, ein='@Kontrolle'),
            n('exakt: @x = \\log_3(20)@|genähert: @x \\approx 2.727@', 715, 'blau', 42, ein='@Schreib')),
         sz('Erst die Potenz allein',
            'Fünf mal zwei hoch x gleich sechzig. Vorsicht: Der Exponent gehört nur zur Zwei. Fünf mal zwei hoch x ist nicht zehn hoch x. '
            'Stell zuerst die Potenz allein: Teile beide Seiten durch fünf. Dann steht da: zwei hoch x gleich zwölf. '
            'Jetzt logarithmieren: x ist der Logarithmus von zwölf zur Basis zwei, ungefähr drei Komma fünf acht fünf.',
            f(r'5 \cdot \fa{2}^{x} = 60', 250, 58, ein=0.6),
            n('nicht @10^x@: Der Exponent gehört nur zur @2@.', 350, 'rot', 42, ein='@Vorsicht'),
            op('@\\mid\\ : 5@', 250, '@Teile', 42),
            f(r'\fa{2}^{x} = 12', 460, 58, ein='@Dann'),
            f(r'\fc{x = \log_{2}(12) \approx 3.585}', 570, 58, ein='@Jetzt+1.2')),
         sz('Zwei verschiedene Basen',
            'Zwei hoch, x plus eins, gleich drei hoch x. Zwei verschiedene Basen, und keine ist eine Potenz der anderen. '
            'Beide Seiten sind positiv, darum darfst du beide logarithmieren. Die Potenzregel holt die Exponenten nach vorn: '
            'x plus eins, in Klammern, mal Logarithmus von zwei, gleich x mal Logarithmus von drei. Das ist eine lineare Gleichung in x. '
            'Ausmultiplizieren, die Glieder mit x sammeln und auflösen: x ist ungefähr eins Komma sieben eins null.',
            f(r'\fa{2}^{x+1} = \fa{3}^{x}', 250, 56, ein=0.6),
            op('beide Seiten logarithmieren', 250, '@darum', 38),
            f(r'\fb{(x+1)} \cdot \lg(2) = \fb{x} \cdot \lg(3)', 350, 54, ein='@Klammern-1.2'),
            f(r'x \cdot \lg(2) + \lg(2) = x \cdot \lg(3)', 450, 54, ein='@Ausmultiplizieren'),
            f(r'\lg(2) = x \cdot \left(\lg(3) - \lg(2)\right)', 550, 54, ein='@sammeln'),
            f(r'\fc{x = \dfrac{\lg(2)}{\lg(3) - \lg(2)} \approx 1.710}', 680, 54, ein='@auflösen')),
         MERKE('Zum Mitnehmen: Stell die Potenz allein. Der Logarithmus liefert den Exponenten: exakt als Logarithmus, '
               'genähert mit dem Basiswechsel. Lassen sich zwei Basen nicht auf dieselbe Basis bringen, logarithmierst du beide Seiten.',
               'Potenz allein stellen|@a^x = b@  gibt  @x = \\log_a(b)@  (für @b \\gt 0@)|'
               'Näherung: @\\log_a(b) = \\dfrac{\\lg(b)}{\\lg(a)}@, mit @\\approx@|zwei Basen, keine gemeinsame möglich: beide Seiten logarithmieren', 42),
         jetzt_du(UF, UFS),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-logarithmieren'
clip('kontrolle-logarithmieren', 'Kontrollfragen: Logarithmieren',
     'Vier Fragen: die exakte Lösung als Logarithmus, der erste Schritt bei einem Faktor vor der Potenz, die Lösung einschachteln '
     'und beide Seiten richtig logarithmieren.',
     ['Exponentialgleichung', 'Logarithmieren', 'Kontrollfragen'], [
         sz('Frage 1',
            'Gesucht ist der Exponent: Fünf hoch was gibt dreissig? Das ist der Logarithmus von dreissig zur Basis fünf. '
            'Die Basis der Potenz ist auch die Basis des Logarithmus.',
            f(r'\fa{5}^{x} = 30', 270, 58, geg=True),
            f(r'\fc{x = \log_{\fa{5}}(30)}', 380, 58, ein='@Logarithmus'),
            n('Basis der Potenz = Basis des Logarithmus', 500, 'blau', 42, ein='@Basis#2-0.4')),
         sz('Frage 2',
            'Der Exponent gehört nur zur Sieben. Darum stellst du zuerst die Potenz allein: Teile durch vier. '
            'Dann steht da: sieben hoch x gleich zwanzig. Erst jetzt wird logarithmiert.',
            f(r'4 \cdot \fa{7}^{x} = 80', 270, 58, geg=True),
            op('@\\mid\\ : 4@', 270, '@Teile', 42),
            f(r'\fa{7}^{x} = 20', 380, 58, ein='@Dann'),
            f(r'\fc{x = \log_{7}(20) \approx 1.540}', 490, 58, ein='@Erst')),
         sz('Frage 3',
            'Zwei hoch fünf ist zweiunddreissig, zwei hoch sechs ist vierundsechzig. Fünfzig liegt dazwischen. '
            'Also liegt die Lösung zwischen fünf und sechs. Mit dem Rechner: ungefähr fünf Komma sechs vier vier.',
            f(r'\fa{2}^{x} = 50', 270, 58, geg=True),
            n('@2^5 = 32 \\ \\lt\\ 50 \\ \\lt\\ 64 = 2^6@', 390, 'blau', 46, ein='@dazwischen-1.0'),
            f(r'\fc{5 \lt x \lt 6}', 500, 58, ein='@Also'),
            n('@x = \\log_2(50) \\approx 5.644@', 610, 'gruen', 44, ein='@Rechner')),
         sz('Frage 4',
            'Der Logarithmus holt den ganzen Exponenten nach vorn. Rechts ist das x minus eins, und zwar mit Klammer. '
            'Ohne Klammer würde nur die Eins mit dem Logarithmus multipliziert.',
            f(r'\fa{2}^{x} = \fa{3}^{x-1}', 270, 58, geg=True),
            f(r'\fb{x} \cdot \lg(2) = \fb{(x - 1)} \cdot \lg(3)', 380, 54, ein='@Rechts'),
            n('mit Klammer um den ganzen Exponenten', 490, 'orange', 42, ein='@Klammer'),
            n('@x = \\dfrac{\\lg(3)}{\\lg(3) - \\lg(2)} \\approx 2.710@', 620, 'gruen', 44, ein='@Ohne+1.5')),
     ], [
         wahl('Frage 1', 'Wie heisst die exakte Lösung von 5ˣ = 30?', ['x = log₅(30)', 'x = log₃₀(5)', 'x = 6'], 0,
              {0: 'Ja.', 1: 'Frag: 5 hoch was gibt 30? Welche Zahl ist die Basis?', 2: 'Das wäre 30 : 5. Prüfe: Wie viel ist 5 hoch 6?'},
              sprich='Wie heisst die exakte Lösung der Gleichung fünf hoch x gleich dreissig?',
              rueck_sprich={1: 'Frag: Fünf hoch was gibt dreissig? Welche Zahl ist die Basis?',
                            2: 'Das wäre dreissig geteilt durch fünf. Prüfe: Wie viel ist fünf hoch sechs?'}),
         wahl('Frage 2', 'Was ist bei 4 · 7ˣ = 80 der erste Schritt?', ['durch 4 teilen', '28ˣ = 80 schreiben', 'durch 7 teilen'], 0,
              {0: 'Ja.', 1: 'Zu welcher Zahl gehört der Exponent x?', 2: 'Die 7 ist die Basis der Potenz, kein Faktor.'},
              sprich='Was ist bei der Gleichung vier mal sieben hoch x gleich achtzig der erste Schritt?',
              rueck_sprich={1: 'Zu welcher Zahl gehört der Exponent x?', 2: 'Die Sieben ist die Basis der Potenz, kein Faktor.'}),
         wahl('Frage 3', 'Zwischen welchen ganzen Zahlen liegt die Lösung von 2ˣ = 50?', ['5 und 6', '6 und 7', '24 und 26'], 0,
              {0: 'Ja.', 1: 'Rechne die Potenzen von 2 aus: Wie viel ist 2 hoch 6?', 2: 'Das wäre 50 : 2. Gesucht ist ein Exponent.'},
              sprich='Zwischen welchen ganzen Zahlen liegt die Lösung der Gleichung zwei hoch x gleich fünfzig?',
              rueck_sprich={1: 'Rechne die Potenzen von zwei aus: Wie viel ist zwei hoch sechs?',
                            2: 'Das wäre fünfzig geteilt durch zwei. Gesucht ist ein Exponent.'}),
         wahl('Frage 4', 'Logarithmiere beide Seiten der Gleichung. Was steht dann da?', dreh_text='Logarithmiere 2ˣ = 3ˣ⁻¹. Was steht dann da?',
              opt=['x · lg(2) = (x − 1) · lg(3)', 'x · lg(2) = x − 1 · lg(3)', 'lg(2x) = lg(3x − 3)'], richtig=0,
              rueck={0: 'Ja.', 1: 'Kommt der ganze Exponent nach vorn?', 2: 'Wo steht der Exponent nach dem Logarithmieren?'},
              sprich='Die Gleichung zwei hoch x gleich drei hoch, x minus eins, wird auf beiden Seiten logarithmiert. Was steht dann da?',
              rueck_sprich={1: 'Kommt der ganze Exponent nach vorn?',
                            2: 'Wo steht der Exponent nach dem Logarithmieren?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Beispiele: 2^{x+3} + 2^x = 45 (gliedweise logarithmiert: x ≈ 1.246, Probe 21.3 statt 45; richtig log₂(5) ≈ 2.322),
# 4^x − 2 · 2^x − 8 = 0 (u = 4 oder u = −2, 𝕃 = {2}). Die Themenseite nimmt 2^{x+3} − 2^x = 63 und 4^x + 32 = 12 · 2^x.
CLIP = 'substituieren'
WD = dict(xbereich=[-3.5, 3.5], ybereich=[-4, 8], xteilung=yt(-3, -2, -1, 1, 2, 3), yteilung=yt(-2, 2, 4, 6))
clip('substituieren', 'Summen von Potenzen: ausklammern und substituieren',
     'Stehen Potenzen in einer Summe, hilft Logarithmieren nicht direkt. Ausklammern macht aus 2ˣ⁺³ + 2ˣ ein Produkt; '
     'die Substitution u = 2ˣ macht aus 4ˣ − 2 · 2ˣ − 8 = 0 eine quadratische Gleichung, und u = −2 fällt weg.',
     ['Exponentialgleichung', 'Ausklammern', 'Substitution', 'Rücksubstitution', 'quadratische Gleichung'], [
         sz('Eine Summe von Potenzen',
            'Zwei hoch, x plus drei, plus zwei hoch x, gleich fünfundvierzig. Links steht eine Summe. Logarithmieren hilft hier nicht direkt: '
            'Für den Logarithmus einer Summe gibt es kein Gesetz. Wer trotzdem jedes Glied einzeln logarithmiert, '
            'erhält ungefähr eins Komma zwei fünf. Die Probe gibt dann rund einundzwanzig statt fünfundvierzig.',
            f(r'\fa{2^{x+3}} + \fa{2^{x}} = 45', 250, 58, ein=0.6),
            n('eine Summe von Potenzen', 335, 'blau', 42, ein='@Links'),
            n('@\\lg(a + b)@ ist nicht @\\lg(a) + \\lg(b)@', 420, 'rot', 44, ein='@Für'),
            # Der Fehler ist zu sehen, nicht nur genannt (Prüfung 26.12.2026, M5): die falsche Zeile, ihr Ergebnis, die Probe
            n('falsch, gliedweise logarithmiert:', 520, 'rot', 38, ein='@Wer+1.2'),
            f(r'\fd{(x+3) \cdot \lg(2) + x \cdot \lg(2) = \lg(45)}', 575, 46, ein='@Wer+1.6'),
            n('gibt @x \\approx 1.246@', 665, 'rot', 42, ein='@erhält+0.9'),
            n('Probe: @2^{4.246} + 2^{1.246} \\approx 21.3 \\neq 45@', 745, 'rot', 42, ein='@Probe+0.9')),
         sz('Ausklammern',
            'Der Ausweg: Aus der Summe muss ein Produkt werden. Zwei hoch, x plus drei, ist zwei hoch x mal zwei hoch drei. '
            'Jetzt kommt zwei hoch x in beiden Gliedern vor: Klammere es aus. In der Klammer bleibt acht plus eins, also neun. '
            'Teile durch neun: zwei hoch x gleich fünf. Jetzt steht eine einzige Potenz da, und du kannst logarithmieren: '
            'x ist der Logarithmus von fünf zur Basis zwei, ungefähr zwei Komma drei zwei zwei.',
            f(r'\fa{2^{x+3}} + \fa{2^{x}} = 45', 240, 56, ein=0.5),
            f(r'\fa{2^{x}} \cdot 2^{3} + \fa{2^{x}} = 45', 335, 56, ein='@Produkt+0.8'),
            op('@2^x@ ausklammern', 335, '@Klammere', 38),
            f(r'\fa{2^{x}} \cdot \fb{(8 + 1)} = 45', 430, 56, ein='@Klammer#2'),
            op('@\\mid\\ : 9@', 430, '@Teile', 42),
            f(r'\fa{2^{x}} = 5', 525, 56, ein='@Teile+1.2'),
            f(r'\fc{x = \log_{2}(5) \approx 2.322}', 640, 56, ein='@ungefähr-0.6')),
         sz('Eine Potenz und ihr Quadrat',
            'Vier hoch x, minus zwei mal zwei hoch x, minus acht, gleich null. Ausklammern hilft hier nicht. '
            'Aber vier ist zwei Quadrat. Darum ist vier hoch x das Quadrat von zwei hoch x. Nenne zwei hoch x einfach u. '
            'Dann steht da: u Quadrat minus zwei u minus acht gleich null. Das ist eine quadratische Gleichung.',
            f(r'4^{x} - 2 \cdot 2^{x} - 8 = 0', 250, 58, ein=0.6),
            f(r'\left(\fb{2^{x}}\right)^2 - 2 \cdot \fb{2^{x}} - 8 = 0', 360, 58, ein='@Darum'),
            n('Substitution: @\\fb{u} = 2^x@', 470, 'orange', 44, ein='@Nenne'),
            f(r'\fb{u}^2 - 2\fb{u} - 8 = 0', 580, 58, ein='@Dann')),
         sz('Zurück zu x',
            'Die quadratische Gleichung hat die Lösungen u gleich vier und u gleich minus zwei. Aber u steht für zwei hoch x, '
            'und diese Potenz ist immer positiv: Die Kurve erreicht die Höhe minus zwei nie. Dieser Wert fällt weg. '
            'Es bleibt u gleich vier. Fertig bist du noch nicht, denn gesucht ist x. Die Rücksubstitution: '
            'zwei hoch x gleich vier, also x gleich zwei. Die Lösungsmenge enthält nur die Zwei.',
            f(r'(\fb{u} - 4)(\fb{u} + 2) = 0', 250, 56, ein=0.6),
            n('@\\fb{u} = 4@   oder   @\\fb{u} = -2@', 350, 'orange', 46, ein='@Lösungen'),
            n('@u = 2^x \\gt 0@:  @u = -2@ fällt weg', 450, 'rot', 44, ein='@fällt-0.6'),
            f(r'2^{x} = 4 \;\Rightarrow\; \fc{x = 2}', 560, 56, ein='@Rücksubstitution+1.0'),
            f(r'\fc{\mathbb{L} = \{2\}}', 670, 56, ein='@Lösungsmenge'),
            graf(WD, kurven=[kv('2**x', 1, bis=2.95)], ein='@Aber',
                 strecken=[hl(4, 3, -3.5, 3.5, ein='@Aber'), hl(-2, 4, -3.5, 3.5, ein='@Aber')],
                 texte=[{'bei': [-3.3, 4.45], 'text': 'y = 4', 'farbe': 3, 'anker': 'start', 'ein': '@Aber'},
                        {'bei': [-3.3, -1.55], 'text': 'y = −2', 'farbe': 4, 'anker': 'start', 'ein': '@Aber'}],
                 punkte=[pt(2, 4, 3, '(2 | 4)', [2.2, 3.1], ein='@Rücksubstitution+1.0')])),
         MERKE('Zum Mitnehmen: '
               'Kommt dieselbe Potenz mehrmals vor, klammerst du aus. Ist eine Potenz das Quadrat der anderen, substituierst du. '
               'Negative Werte von u fallen weg, und am Schluss kommt die Rücksubstitution.',
               'Summe von Potenzen: nicht gliedweise logarithmieren|dieselbe Potenz, verschoben: ausklammern|'
               'Potenz und ihr Quadrat: @u = a^x@ substituieren|@u \\leq 0@ fällt weg|Rücksubstitution: @a^x = u@ lösen', 42),
         jetzt_du(UF, UFS),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-substituieren'
clip('kontrolle-substituieren', 'Kontrollfragen: ausklammern und substituieren',
     'Vier Fragen: das Quadrat in der Substitution erkennen, einen negativen Wert von u verwerfen, richtig ausklammern '
     'und u = 1 nicht vergessen.',
     ['Exponentialgleichung', 'Substitution', 'Ausklammern', 'Kontrollfragen'], [
         sz('Frage 1',
            'Neun ist drei Quadrat. Darum ist neun hoch x dasselbe wie drei hoch x, im Quadrat. Mit u für drei hoch x ist das u Quadrat.',
            n('@\\fb{u} = 3^x@', 190, 'orange', 46, geg=True),
            f(r'9^{x} = \left(3^2\right)^{x}', 270, 58, ein=1.0),
            f(r'= \left(\fb{3^{x}}\right)^2', 380, 58, ein='@Darum'),
            f(r'= \fc{\fb{u}^2}', 490, 58, ein='@Mit+1.0')),
         sz('Frage 2',
            'Der Wert minus drei fällt weg, denn drei hoch x ist nie negativ. Es bleibt u gleich neun. '
            'Die Rücksubstitution: drei hoch x gleich neun, also x gleich zwei. Minus drei und neun sind Werte von u, nicht von x.',
            n('@\\fb{u} = 3^x@:   @\\fb{u} = 9@   oder   @\\fb{u} = -3@', 270, 'orange', 48, geg=True),
            n('@u = 3^x \\gt 0@:  @u = -3@ fällt weg', 370, 'rot', 44, ein='@fällt'),
            f(r'3^{x} = 9 \;\Rightarrow\; x = 2', 480, 58, ein='@Rücksubstitution+0.8'),
            f(r'\fc{\mathbb{L} = \{2\}}', 590, 58, ein='@also')),
         sz('Frage 3',
            'Fünf hoch, x plus eins, ist fünf mal fünf hoch x. Dazu kommt einmal fünf hoch x: zusammen sechs mal fünf hoch x. '
            'Geteilt durch sechs: fünf hoch x gleich fünfundzwanzig, also x gleich zwei.',
            f(r'5^{x+1} + 5^{x} = 150', 270, 58, geg=True),
            f(r'\fa{5^{x}} \cdot \fb{(5 + 1)} = 150', 380, 58, ein='@Dazu'),
            f(r'\fc{6 \cdot 5^{x} = 150}', 490, 58, ein='@zusammen'),
            n('@5^x = 25@, also @x = 2@', 610, 'gruen', 44, ein='@Geteilt+1.5')),
         sz('Frage 4',
            'Beide Werte sind positiv, also liefern beide eine Lösung. Fünf hoch x gleich eins gilt für x gleich null. '
            'Fünf hoch x gleich fünfundzwanzig gilt für x gleich zwei. Die Lösungsmenge enthält null und zwei.',
            n('@\\fb{u} = 5^x@:   @\\fb{u} = 1@   oder   @\\fb{u} = 25@', 270, 'orange', 48, geg=True),
            f(r'5^{x} = 1 \;\Rightarrow\; x = 0', 380, 58, ein='@gilt-1.2'),
            f(r'5^{x} = 25 \;\Rightarrow\; x = 2', 480, 58, ein='@gilt#2-1.2'),
            f(r'\fc{\mathbb{L} = \{0;\ 2\}}', 590, 58, ein='@Lösungsmenge')),
     ], [
         wahl('Frage 1', 'Mit u = 3ˣ: Wie heisst 9ˣ?', ['u²', '2u', '3u'], 0,
              {0: 'Ja.', 1: 'Prüfe mit x = 2: Dann ist u = 9 und 9ˣ = 81.', 2: 'Prüfe mit x = 2: Dann ist u = 9 und 9ˣ = 81.'},
              sprich='Du substituierst u gleich drei hoch x. Wie heisst dann neun hoch x?',
              rueck_sprich={1: 'Prüfe mit x gleich zwei: Dann ist u gleich neun, und neun hoch x ist einundachtzig.',
                            2: 'Prüfe mit x gleich zwei: Dann ist u gleich neun, und neun hoch x ist einundachtzig.'}),
         wahl('Frage 2', 'u = 3ˣ führt zu u = 9 und u = −3. Welche Lösungsmenge hat die Gleichung?', ['{2}', '{−3; 9}', '{−1; 2}'], 0,
              {0: 'Ja.', 1: 'Das sind Werte von u. Gesucht ist x mit 3ˣ = u.', 2: 'Rechne nach: Wie viel ist 3 hoch −1?'},
              sprich='Die Substitution u gleich drei hoch x führt zu u gleich neun und u gleich minus drei. Welche Lösungsmenge hat die Exponentialgleichung?',
              rueck_sprich={1: 'Das sind Werte von u. Gesucht ist x mit drei hoch x gleich u.',
                            2: 'Rechne nach: Wie viel ist drei hoch minus eins?'}),
         wahl('Frage 3', 'Klammere in der Gleichung aus. Was steht dann da?', ['6 · 5ˣ = 150', '5 hoch (2x + 1) = 150', '5 · 5ˣ = 150'], 0,
              dreh_text='5ˣ⁺¹ + 5ˣ = 150: Was steht nach dem Ausklammern da?', rueck={0: 'Ja.', 1: 'Exponenten addiert man nur beim Multiplizieren. Hier steht eine Summe.', 2: 'Wie oft kommt 5ˣ im zweiten Glied vor?'},
              sprich='Fünf hoch, x plus eins, plus fünf hoch x, gleich hundertfünfzig. Was steht nach dem Ausklammern da?',
              rueck_sprich={1: 'Exponenten addiert man nur beim Multiplizieren. Hier steht eine Summe.',
                            2: 'Wie oft kommt fünf hoch x im zweiten Glied vor?'}),
         wahl('Frage 4', 'u = 5ˣ führt zu u = 1 und u = 25. Welche Lösungsmenge hat die Gleichung?', ['{0; 2}', '{2}', '{1; 25}'], 0,
              {0: 'Ja.', 1: 'Nur u ≤ 0 fällt weg. Ist 1 positiv?', 2: 'Das sind Werte von u. Gesucht ist x mit 5ˣ = u.'},
              sprich='Die Substitution u gleich fünf hoch x führt zu u gleich eins und u gleich fünfundzwanzig. Welche Lösungsmenge hat die Exponentialgleichung?',
              rueck_sprich={1: 'Nur Werte von u, die null oder negativ sind, fallen weg. Ist eins positiv?',
                            2: 'Das sind Werte von u. Gesucht ist x mit fünf hoch x gleich u.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Beispiele: log₂(x − 1) = 3 (x = 9), log₂(x) + log₂(x − 6) = 4 (Kandidaten 8 und −2, 𝕃 = {8}).
# Die Themenseite nimmt log₃(5x − 1) = 2 + log₃(x − 1) und log₂(x − 3) + log₂(x + 4) = 3.
CLIP = 'logarithmusgleichungen'
WL = dict(xbereich=[-2.5, 11], ybereich=[-3.5, 5], xteilung=yt(2, 4, 6, 8, 10), yteilung=yt(-3, -2, -1, 1, 2, 3, 4))
WN = dict(xbereich=[-4.5, 11], ybereich=[-4, 4], achsen=False, raster=False)      # Zahlenstrahl, selbst gezeichnet
clip('logarithmusgleichungen', 'Logarithmusgleichungen: Definitionsmenge zuerst',
     'Die Unbekannte steht im Argument eines Logarithmus: Definitionsmenge bestimmen, zusammenfassen, entlogarithmieren und die '
     'Kandidaten prüfen. An log₂(x) + log₂(x − 6) = 4 zeigt sich, wie die Scheinlösung −2 entsteht.',
     ['Logarithmusgleichung', 'Definitionsmenge', 'Entlogarithmieren', 'Scheinlösung', 'Logarithmengesetze'], [
         sz('Entlogarithmieren',
            'Logarithmus von x minus eins zur Basis zwei, gleich drei. Die Unbekannte steht im Argument eines Logarithmus. '
            'Zuerst die Definitionsmenge: Das Argument muss positiv sein, also muss x grösser als eins sein. '
            'Dann hilft die Bedeutung des Logarithmus: Er ist ein Exponent. Zwei hoch drei gibt das Argument. '
            'Also ist x minus eins gleich acht und x gleich neun. '
            'Die Kurve der linken Seite bestätigt es: Die Höhe drei erreicht sie bei x gleich neun. '
            'Neun liegt in der Definitionsmenge.',
            f(r'\log_{\fa{2}}(x - 1) = \fb{3}', 250, 56, ein=0.6),
            n('@\\mathbb{D}:\\ x \\gt 1@', 340, 'blau', 46, ein='@positiv'),
            f(r'x - 1 = \fa{2}^{\fb{3}}', 430, 56, ein='@hoch-0.4'),
            f(r'x - 1 = 8', 520, 56, ein='@Also#2+0.8'),
            f(r'\fc{x = 9}', 610, 56, ein='@Also#2+2.6'),
            f(r'\fc{\mathbb{L} = \{9\}}', 700, 56, ein='@liegt'),
            # Bild und Rechnung zeigen dieselbe Gleichung (Prüfung 26.12.2026, M2): die linke Seite log₂(x − 1) als
            # Funktion von x, mit der Lücke bei x = 1 und dem Punkt (9 | 3). log₂(0.09) = −3.47 liegt im Fenster.
            graf(WL, kurven=[kv('log(x-1)/log(2)', 1, von=1.09)], ein='@Kurve-0.3',
                 strecken=[{'von': [1, -3.5], 'bis': [1, 5], 'farbe': 5, 'gestrichelt': True, 'dicke': 2, 'ein': '@Kurve-0.3'},
                           {'von': [0, 3], 'bis': [9, 3], 'farbe': 2, 'gestrichelt': True, 'dicke': 4, 'ein': '@Höhe'},
                           {'von': [9, 0], 'bis': [9, 3], 'farbe': 3, 'gestrichelt': True, 'dicke': 4, 'ein': '@erreicht'}],
                 punkte=[pt(9, 3, 3, '(9 | 3)', [7.0, 3.6], ein='@erreicht')])),
         sz('Zwei Logarithmen',
            'Logarithmus von x plus Logarithmus von x minus sechs, beide zur Basis zwei, gleich vier. Zuerst die Definitionsmenge. '
            'Beide Argumente müssen positiv sein: x grösser als null und x grösser als sechs. Beides zusammen heisst: x grösser als sechs. '
            'Dann zusammenfassen: Eine Summe von Logarithmen ist der Logarithmus des Produkts. '
            'Entlogarithmieren: Das Produkt ist zwei hoch vier, also sechzehn.',
            f(r'\log_2(x) + \log_2(x - 6) = 4', 250, 52, ein=0.6),
            n('@x \\gt 0@   und   @x - 6 \\gt 0@', 350, 'blau', 44, ein='@Beide#2'),
            f(r'\fa{\mathbb{D}:\ x \gt 6}', 440, 54, ein='@Beides+1.0'),
            op('zusammenfassen', 550, '@zusammenfassen', 38),
            f(r'\log_2\left(\fb{x \cdot (x - 6)}\right) = 4', 550, 52, ein='@Summe'),
            op('entlogarithmieren', 660, '@Entlogarithmieren', 38),
            f(r'\fb{x \cdot (x - 6)} = 2^4 = 16', 660, 52, ein='@Entlogarithmieren+1.0')),
         sz('Kandidaten prüfen',
            'Ausmultipliziert und geordnet: x Quadrat minus sechs x minus sechzehn gleich null. Diese Gleichung hat die Lösungen acht und minus zwei. '
            'Das sind erst Kandidaten. Vergleiche sie mit der Definitionsmenge: Acht ist grösser als sechs, das passt. '
            'Minus zwei liegt nicht in der Definitionsmenge, denn den Logarithmus von minus zwei gibt es nicht. '
            'Minus zwei ist eine Scheinlösung. Die Lösungsmenge enthält nur die Acht.',
            f(r'x^2 - 6x - 16 = 0', 250, 54, ein=0.6),
            f(r'(x - 8)(x + 2) = 0', 345, 54, ein='@Diese'),
            n('Kandidaten: @8@ und @-2@', 445, 'orange', 44, ein='@Kandidaten'),
            n('@8 \\gt 6@: in @\\mathbb{D}@', 530, 'gruen', 44, ein='@passt-1.2'),
            n('@-2@: nicht in @\\mathbb{D}@, Scheinlösung', 610, 'rot', 44, ein='@nicht'),
            f(r'\fc{\mathbb{L} = \{8\}}', 700, 54, ein='@Lösungsmenge'),
            graf(WN, kurven=[], ein='@Vergleiche-0.4',
                 strecken=[{'von': [-4.5, 0], 'bis': [11, 0], 'farbe': 5, 'dicke': 3, 'pfeil': True},
                           *[{'von': [k_, -0.12], 'bis': [k_, 0.12], 'farbe': 5, 'dicke': 3} for k_ in range(-4, 11, 2)],
                           {'von': [6, 0], 'bis': [10.6, 0], 'farbe': 1, 'dicke': 12}],
                 texte=[{'bei': [6.6, 1.1], 'text': '𝔻: x > 6', 'farbe': 1, 'groesse': 40},
                        *[{'bei': [k_, -0.62], 'text': ('%d' % k_).replace('-', '−'), 'farbe': 5, 'anker': 'middle'} for k_ in (-4, 0, 2, 4, 6, 10)],
                        {'bei': [5.75, -0.33], 'text': '(', 'farbe': 1, 'groesse': 64}],
                 punkte=[pt(8, 0, 3, '8', [7.8, -0.75], ein='@passt-1.2'), pt(-2, 0, 4, '−2', [-2.5, -0.75], ein='@nicht')])),
         sz('Woher die Scheinlösung kommt',
            'Woher kommt die Scheinlösung? Setz minus zwei in die zusammengefasste Gleichung ein: Minus zwei mal minus acht ist sechzehn, '
            'und der Logarithmus von sechzehn ist vier. Dort passt es. In der ursprünglichen Gleichung stehen aber die Logarithmen '
            'von minus zwei und von minus acht, und die gibt es nicht. Das Zusammenfassen hat die Definitionsmenge vergrössert. '
            'Darum zählt immer die Definitionsmenge der ursprünglichen Gleichung.',
            n('@x = -2@ einsetzen', 250, 'orange', 44, ein='@Setz'),
            f(r'\log_2\left((-2) \cdot (-8)\right) = \log_2(16) = 4', 350, 50, ein='@Setz+2.5'),
            f(r'\fd{\log_2(-2) + \log_2(-8)}', 470, 50, ein='@ursprünglichen'),
            n('nicht definiert', 550, 'rot', 44, ein='@gibt'),
            n('Zusammenfassen kann die Definitionsmenge vergrössern.|Es zählt @\\mathbb{D}@ der ursprünglichen Gleichung.', 660, 'blau', 44, ein='@Zusammenfassen')),
         MERKE('Zum Mitnehmen: Bestimme zuerst die Definitionsmenge. Fasse zusammen und entlogarithmiere. '
               'Die Lösungen der neuen Gleichung sind Kandidaten. Was nicht in der Definitionsmenge liegt, ist eine Scheinlösung.',
               'zuerst @\\mathbb{D}@: jedes Argument positiv|zusammenfassen, dann entlogarithmieren:|'
               '@\\log_a(T) = c@  heisst  @T = a^c@|Lösungen sind Kandidaten|Kandidaten mit @\\mathbb{D}@ vergleichen', 42),
         jetzt_du(UF, UFS),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-logarithmusgleichungen'
clip('kontrolle-logarithmusgleichungen', 'Kontrollfragen: Logarithmusgleichungen',
     'Vier Fragen: die Definitionsmenge bei zwei Logarithmen, ein negativer Wert des Logarithmus, Kandidaten prüfen '
     'und zwei Logarithmen zusammenfassen.',
     ['Logarithmusgleichung', 'Definitionsmenge', 'Scheinlösung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Jedes Argument muss positiv sein. Das erste verlangt x grösser als minus zwei, das zweite x grösser als fünf. '
            'Beide Bedingungen gelten zugleich: Es zählt die strengere, also x grösser als fünf.',
            f(r'\lg(x + 2) + \lg(x - 5) = 1', 270, 54, geg=True),
            n('@x + 2 \\gt 0@:  @x \\gt -2@', 380, 'blau', 44, ein='@erste'),
            n('@x - 5 \\gt 0@:  @x \\gt 5@', 460, 'blau', 44, ein='@zweite'),
            f(r'\fc{\mathbb{D}:\ x \gt 5}', 570, 56, ein='@strengere')),
         sz('Frage 2',
            'Der Logarithmus ist ein Exponent, und ein Exponent darf negativ sein. x ist drei hoch minus zwei, also ein Neuntel. '
            'Ein Neuntel ist positiv und liegt in der Definitionsmenge.',
            f(r'\log_{\fa{3}}(x) = \fb{-2}', 270, 58, geg=True),
            f(r'x = \fa{3}^{\fb{-2}}', 380, 58, ein='@hoch-0.6'),
            f(r'\fc{x = \tfrac{1}{9}}', 490, 58, ein='@also'),
            n('@\\tfrac{1}{9} \\gt 0@: in @\\mathbb{D}@', 610, 'gruen', 44, ein='@positiv')),
         sz('Frage 3',
            'Die Definitionsmenge: x grösser als fünf. Der Kandidat sechs liegt darin. Minus eins nicht: '
            'Den Logarithmus von minus eins gibt es nicht. Die Lösungsmenge enthält nur die Sechs.',
            f(r'\lg(x) + \lg(x - 5) = \lg(6)', 270, 54, geg=True),
            n('@\\mathbb{D}:\\ x \\gt 5@', 380, 'blau', 46, ein='@Definitionsmenge'),
            n('@6@: in @\\mathbb{D}@', 470, 'gruen', 44, ein='@Kandidat'),
            n('@-1@: nicht in @\\mathbb{D}@, Scheinlösung', 550, 'rot', 44, ein='@nicht'),
            f(r'\fc{\mathbb{L} = \{6\}}', 650, 56, ein='@Lösungsmenge')),
         sz('Frage 4',
            'Eine Summe von Logarithmen ist der Logarithmus des Produkts. Das Produkt ist x mal x minus drei, '
            'ausmultipliziert x Quadrat minus drei x. Die Argumente werden multipliziert, nicht addiert.',
            f(r'\lg(x) + \lg(x - 3)', 270, 56, geg=True),
            f(r'= \lg\left(\fb{x \cdot (x - 3)}\right)', 380, 56, ein='@Produkts-0.8'),
            f(r'= \fc{\lg\left(x^2 - 3x\right)}', 490, 56, ein='@ausmultipliziert'),
            n('Argumente multiplizieren, nicht addieren', 610, 'orange', 42, ein='@Argumente')),
     ], [
         wahl('Frage 1', 'Für welche x ist lg(x + 2) + lg(x − 5) = 1 definiert?', ['x > 5', 'x > −2', 'x > 2'], 0,
              {0: 'Ja.', 1: 'Teste x = 0: Was steht dann im zweiten Logarithmus?', 2: 'Teste x = 3: Was steht dann im zweiten Logarithmus?'},
              sprich='Für welche x ist die Gleichung definiert: Logarithmus von x plus zwei, plus Logarithmus von x minus fünf, gleich eins?',
              rueck_sprich={1: 'Teste x gleich null: Was steht dann im zweiten Logarithmus?',
                            2: 'Teste x gleich drei: Was steht dann im zweiten Logarithmus?'}),
         wahl('Frage 2', 'Welche Lösung hat log₃(x) = −2?', ['x = 1/9', 'keine', 'x = −6'], 0,
              {0: 'Ja.', 1: 'Positiv sein muss das Argument. Darf der Wert eines Logarithmus negativ sein?', 2: 'Der Logarithmus ist ein Exponent: 3 hoch was?'},
              sprich='Welche Lösung hat die Gleichung: Logarithmus von x zur Basis drei, gleich minus zwei?',
              rueck_sprich={1: 'Positiv sein muss das Argument. Darf der Wert eines Logarithmus negativ sein?',
                            2: 'Der Logarithmus ist ein Exponent: Drei hoch was?'}),
         wahl('Frage 3', 'lg(x) + lg(x − 5) = lg(6) hat die Kandidaten 6 und −1. Welche Lösungsmenge?', ['{6}', '{−1; 6}', '{ }'], 0,
              {0: 'Ja.', 1: 'Setz −1 in die ursprüngliche Gleichung ein: Was steht im ersten Logarithmus?', 2: 'Prüfe beide Kandidaten einzeln an der Definitionsmenge.'},
              sprich='Die Gleichung: Logarithmus von x, plus Logarithmus von x minus fünf, gleich Logarithmus von sechs, hat die Kandidaten sechs und minus eins. Welche Lösungsmenge hat sie?',
              rueck_sprich={1: 'Setz minus eins in die ursprüngliche Gleichung ein: Was steht im ersten Logarithmus?',
                            2: 'Prüfe beide Kandidaten einzeln an der Definitionsmenge.'}),
         wahl('Frage 4', 'Was ist lg(x) + lg(x − 3), zusammengefasst?', ['lg(x² − 3x)', 'lg(2x − 3)', 'lg(x) · lg(x − 3)'], 0,
              {0: 'Ja.', 1: 'Prüfe mit x = 5: lg(5) + lg(2) ist lg(10), also 1.', 2: 'Gesucht ist ein einziger Logarithmus. Was geschieht mit den Argumenten?'},
              sprich='Was ist Logarithmus von x, plus Logarithmus von x minus drei, zu einem Logarithmus zusammengefasst?',
              rueck_sprich={1: 'Prüfe mit x gleich fünf: Logarithmus von fünf plus Logarithmus von zwei ist Logarithmus von zehn, also eins.',
                            2: 'Gesucht ist ein einziger Logarithmus. Was geschieht mit den Argumenten?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Beispiele: 8^x = 4^{x+1} (x = 2), 5^x = 12 (≈ 1.544), 4^x − 6 · 2^x + 8 = 0 (nur benannt),
# 4000 · 1.025^n = 5000 (n ≈ 9.04; nach 9 Jahren 4995.45 CHF, nach 10 Jahren 5120.34 CHF).
CLIP = 'weg'
clip('weg', 'Den Weg wählen und anwenden',
     'Erst die Form ansehen, dann rechnen: Exponenten vergleichen, logarithmieren, substituieren oder mit der Definitionsmenge '
     'beginnen. Dazu eine Sachaufgabe, bei der die Lösung der Gleichung noch nicht die Antwort ist.',
     ['Exponentialgleichung', 'Lösungsverfahren', 'Sachaufgabe', 'Zinseszins', 'Grundmenge'], [
         sz('Erst schauen',
            'Vor dem Rechnen: Schau die Gleichung an. Wo steht die Unbekannte, und wie viele Potenzen gibt es? '
            'Acht hoch x gleich vier hoch, x plus eins. Je eine Potenz links und rechts, und beide Basen sind Potenzen von zwei. '
            'Der Weg: gleiche Basis herstellen und die Exponenten vergleichen. Drei x gleich zwei x plus zwei, also x gleich zwei.',
            n('Wo steht @x@? Wie viele Potenzen?', 250, 'blau', 44, ein='@Wo'),
            f(r'8^{x} = 4^{x+1}', 360, 58, ein='@Potenzen+1.2'),
            n('je eine Potenz, gleiche Basis möglich', 460, 'orange', 42, ein='@Je'),
            f(r'\fa{2}^{3x} = \fa{2}^{2x+2}', 570, 58, ein='@herstellen-0.6'),
            f(r'\fc{x = 2}', 680, 58, ein='@also')),
         sz('Logarithmieren oder substituieren',
            'Fünf hoch x gleich zwölf. Eine Potenz, aber zwölf ist keine Potenz von fünf: logarithmieren. '
            'Die Lösung ist der Logarithmus von zwölf zur Basis fünf, ungefähr eins Komma fünf vier vier. '
            'Und hier: vier hoch x, minus sechs mal zwei hoch x, plus acht, gleich null. Drei Glieder, und vier hoch x ist das Quadrat von zwei hoch x: substituieren. '
            'Steht die Unbekannte im Argument eines Logarithmus, beginnst du mit der Definitionsmenge.',
            f(r'5^{x} = 12', 250, 56, ein=0.6),
            f(r'\fc{x = \log_{5}(12) \approx 1.544}', 345, 56, ein='@logarithmieren'),
            f(r'4^{x} - 6 \cdot 2^{x} + 8 = 0', 470, 56, ein='@hier'),
            n('Substitution: @\\fb{u} = 2^x@', 560, 'orange', 44, ein='@substituieren'),
            n('@\\log_a(\\ldots) = c@:  zuerst @\\mathbb{D}@', 680, 'blau', 44, ein='@Steht+1.5')),
         sz('Eine Sachaufgabe',
            'Ein Kapital von viertausend Franken wächst jedes Jahr um zwei Komma fünf Prozent. Wann sind es erstmals mehr als fünftausend Franken? '
            'Jedes Jahr wird der Betrag mit eins Komma null zwei fünf multipliziert. Nach n Jahren steht dieser Faktor n-mal da, also als Potenz. '
            'Setz den Term gleich fünftausend und teile durch viertausend. Dann logarithmieren: n ist ungefähr neun Komma null vier.',
            n('@4000@ CHF,  jedes Jahr @+2.5\\,\\%@', 240, 'blau', 44, ein='@Kapital'),
            n('gesucht: erstmals mehr als @5000@ CHF', 310, 'blau', 44, ein='@Wann'),
            n('jedes Jahr:  @\\cdot\\ \\fa{1.025}@', 390, 'orange', 44, ein='@Betrag'),
            f(r'4000 \cdot \fa{1.025}^{n} = 5000', 480, 56, ein='@Setz+0.8'),
            op('@\\mid\\ : 4000@', 480, '@teile-0.3', 42, x=800),
            f(r'\fa{1.025}^{n} = 1.25', 570, 56, ein='@teile+0.5'),
            f(r'n = \dfrac{\lg(1.25)}{\lg(1.025)} \approx 9.04', 690, 56, ein='@logarithmieren+0.6')),
         sz('Die Antwort',
            'Neun Komma null vier Jahre: Ist das schon die Antwort? Der Zins wird nur am Jahresende gutgeschrieben. Es zählen also nur ganze Jahre. '
            'Nach neun Jahren sind es viertausendneunhundertfünfundneunzig Franken: knapp zu wenig. '
            'Nach zehn Jahren sind es fünftausendeinhundertzwanzig Franken. Erstmals mehr als fünftausend Franken sind es darum nach zehn Jahren.',
            f(r'n \approx 9.04', 250, 56, ein=0.6),
            n('nur ganze Jahre: @n@ ist eine natürliche Zahl', 350, 'orange', 44, ein='@ganze-0.6'),
            # Jede Zeile kommt mit ihrem Satz (Prüfung 26.12.2026, M4): Der Betrag nach 10 Jahren stand vorher 5 s zu früh da.
            n('nach @9@ Jahren:  @\\fd{4995.45}@ CHF', 460, 'blau', 46, ein='@Nach+0.6'),
            n('nach @10@ Jahren:  @\\fc{5120.34}@ CHF', 545, 'blau', 46, ein='@Nach#2+0.6'),
            n('Antwort: nach @10@ Jahren', 660, 'gruen', 48, ein='@darum')),
         MERKE('Zum Mitnehmen: Schau zuerst auf die Form der Gleichung und wähl dann den Weg. '
               'In einer Sachaufgabe gehört die Antwort in die Zahlenmenge, die zum Sachverhalt passt.',
               'gleiche Basis möglich: Exponenten vergleichen|eine Potenz gleich einer Zahl: logarithmieren|'
               'Summe von Potenzen: ausklammern oder substituieren|Logarithmus: zuerst @\\mathbb{D}@|'
               'Sachaufgabe: Welche Zahlen kommen in Frage?', 42),
         jetzt_du(UF, UFS),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-weg'
clip('kontrolle-weg', 'Kontrollfragen: den Weg wählen',
     'Vier Fragen: drei Gleichungen, drei Wege, und eine Sachaufgabe, deren Antwort eine ganze Zahl sein muss.',
     ['Exponentialgleichung', 'Lösungsverfahren', 'Sachaufgabe', 'Kontrollfragen'], [
         sz('Frage 1',
            'Fünfundzwanzig hoch x ist das Quadrat von fünf hoch x. Mit u für fünf hoch x entsteht eine quadratische Gleichung.',
            f(r'25^{x} - 7 \cdot 5^{x} + 10 = 0', 270, 56, geg=True),
            n('Substitution: @\\fb{u} = 5^x@', 370, 'orange', 44, ein='@Mit'),
            f(r'\fb{u}^2 - 7\fb{u} + 10 = 0', 470, 56, ein='@quadratische')),
         sz('Frage 2',
            'Drei ist keine Potenz von sieben, darum lassen sich die Exponenten nicht vergleichen. Aber drei ist positiv: '
            'Es gibt eine Lösung, den Logarithmus von drei zur Basis sieben.',
            f(r'\fa{7}^{x} = 3', 270, 58, geg=True),
            n('@3 \\gt 0@: Es gibt eine Lösung.', 370, 'blau', 44, ein='@positiv'),
            f(r'\fc{x = \log_{7}(3) \approx 0.565}', 480, 58, ein='@Logarithmus')),
         sz('Frage 3',
            'Siebenundzwanzig und neun sind Potenzen von drei. Mit der Basis drei steht links drei hoch drei x, rechts drei hoch, zwei x plus zwei. '
            'Die Exponenten: drei x gleich zwei x plus zwei. Die Lösung ist exakt zwei, ganz ohne Rechner.',
            f(r'27^{x} = 9^{x+1}', 270, 58, geg=True),
            f(r'\fa{3}^{3x} = \fa{3}^{2x+2}', 380, 58, ein='@links'),
            f(r'3x = 2x + 2', 490, 58, ein='@Exponenten'),
            f(r'\fc{x = 2}', 600, 58, ein='@exakt')),
         # 5 % statt 6 % (Prüfung 26.12.2026, M6): n = lg(2)/lg(1.05) ≈ 14.21 — gewöhnliches Runden gäbe 14, richtig ist 15
         # (1.05^14 ≈ 1.980, 1.05^15 ≈ 2.079). Bei 6 % (n ≈ 11.9) unterschied die Frage Runden und Aufrunden nicht.
         sz('Frage 4',
            'Der Zins kommt nur am Jahresende. Nach vierzehn Jahren ist der Faktor erst rund eins Komma neun acht. '
            'Nach fünfzehn Jahren ist er rund zwei Komma null acht. Verdoppelt ist das Kapital also erstmals nach fünfzehn Jahren.',
            f(r'1.05^{n} = 2 \;\Rightarrow\; n \approx 14.2', 270, 56, geg=True),
            n('nur ganze Jahre', 370, 'orange', 44, ein='@Jahresende-0.6'),
            f(r'1.05^{14} \approx \fd{1.98}', 470, 54, ein='@Nach+0.8'),
            f(r'1.05^{15} \approx \fc{2.08}', 560, 54, ein='@Nach#2+0.8'),
            n('erstmals verdoppelt: nach @15@ Jahren', 670, 'gruen', 46, ein='@Verdoppelt')),
     ], [
         wahl('Frage 1', 'Welcher Weg passt zu 25ˣ − 7 · 5ˣ + 10 = 0?', ['substituieren', 'Exponenten vergleichen', 'jedes Glied logarithmieren'], 0,
              {0: 'Ja.', 1: 'Stehen hier nur zwei Potenzen?', 2: 'Für den Logarithmus einer Summe gibt es kein Gesetz.'},
              sprich='Welcher Weg passt zur Gleichung: fünfundzwanzig hoch x, minus sieben mal fünf hoch x, plus zehn, gleich null?',
              rueck_sprich={1: 'Stehen hier nur zwei Potenzen?',
                            2: 'Für den Logarithmus einer Summe gibt es kein Gesetz.'}),
         wahl('Frage 2', '7ˣ = 3: Welcher Weg passt?', ['logarithmieren', 'Exponenten vergleichen', 'keiner: Es gibt keine Lösung.'], 0,
              {0: 'Ja.', 1: 'Ist 3 eine Potenz von 7?', 2: 'Ist die rechte Seite null oder negativ?'},
              sprich='Welcher Weg passt zur Gleichung sieben hoch x gleich drei?',
              rueck_sprich={1: 'Ist drei eine Potenz von sieben?',
                            2: 'Ist die rechte Seite null oder negativ?'}),
         wahl('Frage 3', 'Welcher Weg löst diese Gleichung exakt?', ['Exponenten vergleichen', 'substituieren', 'ausklammern'], 0, dreh_text='Welcher Weg löst 27ˣ = 9ˣ⁺¹ exakt?',
              rueck={0: 'Ja.', 1: 'Substituieren braucht eine Summe. Steht hier eine?', 2: 'Ausklammern braucht eine Summe. Steht hier eine?'},
              sprich='Welcher Weg führt bei der Gleichung siebenundzwanzig hoch x gleich neun hoch, x plus eins, zur exakten Lösung?',
              rueck_sprich={1: 'Substituieren braucht eine Summe. Steht hier eine?',
                            2: 'Ausklammern braucht eine Summe. Steht hier eine?'}),
         wahl('Frage 4', 'Kapital mit 5 % Zins am Jahresende, n ≈ 14.2: Nach wie vielen Jahren ist es erstmals verdoppelt?',
              ['15 Jahre', '14 Jahre', '14.2 Jahre'], 0,
              {0: 'Ja.', 1: 'Ist der Faktor nach 14 Jahren schon 2?', 2: 'Wann wird der Zins gutgeschrieben?'},
              sprich='Ein Kapital wächst um fünf Prozent pro Jahr, der Zins kommt am Jahresende. Die Gleichung liefert n ungefähr vierzehn Komma zwei. Nach wie vielen Jahren ist das Kapital erstmals verdoppelt?',
              rueck_sprich={1: 'Ist der Faktor nach vierzehn Jahren schon zwei?', 2: 'Wann wird der Zins gutgeschrieben?'},
              dreh_text='Zins am Jahresende, n ≈ 11.9: Nach wie vielen Jahren ist das Kapital erstmals verdoppelt?'),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
