"""Erzeugt die zehn Drehbücher des Leitprogramms Potenz-, Wurzel- und Bruchgleichungen (SP 2.2a, 25.12.2026).

  python3 scripts/lp/potenz-wurzel-bruchgleichungen/clips.py

Clips `s2-2a-lp-*`, Reihe «Potenz-, Wurzel- und Bruchgleichungen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip mit vier Fragen (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Gerüst (Anker, sz, clip) aus scripts/lp/terme-strukturen/clips.py, Kurvenhelfer wie in
scripts/lp/funktionen-grundlagen/clips.py. Aufbau: Rechnung links (x 150), die Umformung rechts neben der Zeile
(x 700), ein Bild rechts (x 1010, y 175, 760 × 760). Bewegung im Bild: eine wandernde Waagrechte mit Schnittpunkten
(Kapitel 1), ein Läufer auf der Wurzelkurve bis zum Rand der Definitionsmenge und auf der Geraden zur Scheinlösung
(Kapitel 2), ein Läufer auf der Summenkurve (Kapitel 3), ein Läufer zur Polstelle und zwei Läufer mit festem Abstand
(Kapitel 4), eine wandernde Gerade über der Hyperbel (Kapitel 5).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Gleichung, linke Seite, Kurve                    \\fa{…}
  2 orange = Umformung, rechte Seite, Gerade, Parameter      \\fb{…}
  3 grün   = Lösung, Ergebnis                                \\fc{…}
  4 rot    = Fehler, Scheinlösung, ausgeschlossene Stelle    \\fd{…}
  5 Tinte  = neutral (Hilfslinien, gespiegelte Kurve)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — die Gleichung, nach der gefragt
wird, als gesetzte Formel (`ein=GEG`). Alle anderen Formeln und Notizen erscheinen ab 1.0 s (nach der Antwort, das
besorgt `sz()`); Kontrollclips haben kein Kurvenbild.
Die Antworten stehen in der Reihenfolge des Drehbuchs, die richtige ist von Hand verteilt (Ausgabe am Schluss).
Alle Gleichungen stehen in feste.py und sind von pruefe.py nachgerechnet.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's2-2a-lp-'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
GEG = 0.0            # «ein» des Gegebenen in einer Frage-Szene: steht schon, wenn die Frage gestellt wird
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
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein, pfeile=True, **W)
    g.update(kw)
    return g


def kurve(formel, farbe=1, **kw):
    d = dict(formel=formel, farbe=farbe)
    d.update(kw)
    return d


def ger(m, q, farbe=2, **kw):
    d = dict(m=m, q=q, farbe=farbe)
    d.update(kw)
    return d


def bew(stuetzen, farbe=2, **kw):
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


SCHN = {'kurve': 0, 'farbe': 3, 'beschriftung': False}
RICHTIG = {}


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
        # Seit der Prüfung vom 26.12.2026: Das Gegebene (die Gleichung, nach der gefragt wird; ein=GEG) steht ab 0 s als
        # gesetzte Formel auf der Bühne — der Fragekasten setzt keine Formeln, und «x + 6/x = 5» ist als Fliesstext
        # zweideutig. Umformungsnotizen rechts (op) erscheinen wie alles andere erst nach der Antwort.
        vorher = None
        for e in s['elemente']:
            if e.get('ein') is GEG:
                continue
            if e['typ'] in ('formel', 'notiz') and e.get('x') == LX:
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
            elif e['typ'] in ('formel', 'notiz') and e.get('ein', 1.0) < 1.0:
                e['ein'] = 1.0
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3):
    """Antworten in der Reihenfolge des Drehbuchs; die richtige ist von Hand über die Fragen verteilt (RICHTIG unten)."""
    assert set(rueck) == set(range(len(opt))) - {richtig}, (szene, 'Rückmeldung je falscher Antwort')
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': list(opt),
         'richtig': richtig, 'rueck': dict({str(richtig): 'Ja.'}, **{str(i): v for i, v in rueck.items()})}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(i): v for i, v in rueck_sprich.items()}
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
         'schlagworte': schlag, 'themenbereich': 'Gleichungen · Potenzen, Wurzeln, Brüche',
         'fach': 'Schwerpunktfach', 'lerngebiet': '2 · Gleichungen, Ungleichungen und Gleichungssysteme',
         'lektion': ['s2-2a'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-25',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Potenz-, Wurzel- und Bruchgleichungen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms potenz-wurzel-bruchgleichungen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        namen_ = [q['name'] for q in szenen]
        anf = [q['text'][:18] for q in fragen]
        assert len(set(anf)) == len(anf), ('Fragen beginnen gleich', name, anf)
        for q in fragen:
            assert q['szene'] in namen_, (name, q['szene'])
            assert not q['text'].startswith('Stell'), q['text']
        RICHTIG[name] = [q['richtig'] for q in fragen]
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

FOLGE = {'potenz': 1, 'kontrolle-potenz': 2, 'wurzel': 3, 'kontrolle-wurzel': 4, 'zweiwurzeln': 5, 'kontrolle-zweiwurzeln': 6,
         'bruch': 7, 'kontrolle-bruch': 8, 'bruchquad': 9, 'kontrolle-bruchquad': 10}
LL = r'\mathbb{L}'
DD = r'\mathbb{D}'

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Themenseiten-Clip s2-2a-potenzgleichungen rechnet x⁵ = 32, x³ = −8, x⁴ = ±16 — hier andere Zahlen.
CLIP = 'potenz'
W_X4 = fen(-3, 3, -10, 22, xt=[-2, -1, 1, 2], yt=[-8, 8, 16])
W_X3 = fen(-3, 3, -22, 22, xt=[-2, -1, 1, 2], yt=[-16, -8, 8, 16])
clip('potenz', 'Potenzgleichungen: Wie viele Lösungen?',
     'x hoch n gleich a: Bei geradem Exponenten gibt es zwei, eine oder keine Lösung, bei ungeradem immer genau eine. '
     'Gezeigt an der Kurve und einer wandernden Waagrechten, gerechnet an x⁴ = 256 und x³ = −125.',
     ['Potenzgleichung', 'gerader Exponent', 'ungerader Exponent', 'n-te Wurzel', 'Lösungsmenge'], [
         sz('Gerader Exponent',
            'x hoch vier gleich a. Gesucht sind alle Zahlen, deren vierte Potenz a ist. Im Bild: die Kurve von x hoch vier und eine Waagrechte auf der Höhe a. '
            'Liegt die Waagrechte oben, trifft sie die Kurve zweimal: zwei Lösungen, eine positive Zahl und ihre Gegenzahl. '
            'Schieb sie nach unten. Bei null bleibt ein einziger Punkt, die Lösung null. Darunter trifft sie die Kurve nicht mehr: keine Lösung.',
            f(r'\fa{x^4} = \fb{a}', 250, 60, ein=0.4),
            n('@\\fb{a} \\gt 0@:  zwei Lösungen', 400, 'gruen', 46, ein='@zweimal'),
            n('@\\fb{a} = 0@:  eine Lösung', 490, 'gruen', 46, ein='@einziger'),
            n('@\\fb{a} \\lt 0@:  keine Lösung', 580, 'rot', 46, ein='@nicht'),
            graf(W_X4, kurven=[kurve('x**4', 1)],
                 # anzahl 2: Bei a = 0 fände der Abspieler auf der flachen Kurve sonst sechs Berührstellen nebeneinander.
                 geraden=[bew([[0, 0, 12], ['@Schieb', 0, 12], ['@einziger', 0, 0], ['@Darunter', 0, 0], ['@nicht>', 0, -6]], 2, schnitte=dict(SCHN, anzahl=2))],
                 ein='@Bild')),
         sz('Gerade gerechnet',
            'Gerechnet: x hoch vier gleich zweihundertsechsundfünfzig. Vier hoch vier ist zweihundertsechsundfünfzig. Minus vier hoch vier aber auch, '
            'denn eine gerade Anzahl Minuszeichen hebt sich auf. Die Lösungen sind plus und minus die vierte Wurzel: vier und minus vier. '
            'Steht rechts eine negative Zahl, gibt es keine Lösung: Eine Potenz mit geradem Exponenten ist nie negativ.',
            f(r'\fa{x^4} = \fb{256}', 240, 56, ein='@hoch'),
            f(r'4^4 = 256', 335, 50, ein='@Vier#2'),
            f(r'(-4)^4 = 256', 335, 50, ein='@Minus', x=LX + 330),
            f(r'x = \pm\sqrt[4]{256}', 430, 54, ein='@Lösungen'),
            f(r'x = \pm 4: \quad \fc{' + LL + r' = \{-4;\ 4\}}', 525, 54, ein='@Wurzel>'),
            f(r'\fa{x^4} = \fb{-256}: \quad \fd{' + LL + r' = \{\,\}}', 660, 54, ein='@negative')),
         sz('Ungerader Exponent',
            'Bei x hoch drei sieht die Kurve anders aus: Sie kommt von unten und steigt nach oben. Schieb die Waagrechte von oben nach unten: '
            'Sie trifft die Kurve immer genau einmal. Ein ungerader Exponent gibt also immer genau eine Lösung, auch wenn rechts eine negative Zahl steht.',
            f(r'\fa{x^3} = \fb{a}', 250, 60, ein=0.4),
            n('immer genau eine Lösung', 400, 'gruen', 46, ein='@immer#2'),
            n('auch für @\\fb{a} \\lt 0@', 490, 'gruen', 46, ein='@auch'),
            graf(W_X3, kurven=[kurve('x**3', 1)],
                 geraden=[bew([[0, 0, 15], ['@Schieb', 0, 15], ['@einmal>', 0, -15]], 2, schnitte=SCHN)],
                 ein=0.3)),
         sz('Ungerade gerechnet',
            'x hoch drei gleich minus hundertfünfundzwanzig. Eine negative Zahl hoch drei ist negativ: Minus fünf hoch drei ist minus hundertfünfundzwanzig. '
            'Die Lösung ist minus fünf. Geschrieben wird das Minus vor die Wurzel: x gleich minus dritte Wurzel aus hundertfünfundzwanzig. '
            'Plus fünf ist dagegen keine Lösung, denn fünf hoch drei ist plus hundertfünfundzwanzig.',
            f(r'\fa{x^3} = \fb{-125}', 240, 56, ein='@hoch'),
            f(r'(-5)^3 = -125', 335, 50, ein='@Minus#2'),
            f(r'x = -\sqrt[3]{125} = -5', 430, 54, ein='@Geschrieben'),
            f(r'\fc{' + LL + r' = \{-5\}}', 525, 54, ein='@Geschrieben+4.4'),
            f(r'\fd{5^3 = +125 \neq -125}', 660, 50, ein='@Plus')),
         sz('Erst allein stellen',
            'Steht die Potenz nicht allein, stellst du sie zuerst allein. Vier x hoch drei plus drei gleich hundertelf. '
            'Zieh drei ab: vier x hoch drei gleich hundertacht. Teile durch vier: x hoch drei gleich siebenundzwanzig. '
            'Der Exponent ist ungerade, also gibt es genau eine Lösung: x gleich drei.',
            f(r'4\fa{x^3} + 3 = 111', 240, 56, ein=1.2), op(r'@\mid -3@', 240, '@Zieh'),
            f(r'4\fa{x^3} = 108', 335, 56, ein='@Zieh+1.0'), op(r'@\mid :4@', 335, '@Teile'),
            f(r'\fa{x^3} = 27', 430, 56, ein='@Teile+1.2'),
            f(r'x = \sqrt[3]{27} = 3', 525, 56, ein='@genau'),
            f(r'\fc{' + LL + r' = \{3\}}', 620, 56, ein='@genau+1.6')),
         MERKE('Zum Mitnehmen: Stell die Potenz allein. Ist der Exponent gerade, gibt es zwei Lösungen, wenn rechts eine positive Zahl steht, eine bei null, '
               'keine bei einer negativen Zahl. Ist der Exponent ungerade, gibt es immer genau eine Lösung, mit dem Vorzeichen der rechten Seite.',
               'Potenz allein stellen: @x^n = a@|Exponent gerade, @a \\gt 0@:  @x = \\pm\\sqrt[n]{a}@|Exponent gerade, @a = 0@:  @x = 0@|Exponent gerade, @a \\lt 0@:  keine Lösung|'
               'Exponent ungerade:  genau eine Lösung|für @a \\lt 0@:  @x = -\\sqrt[n]{|a|}@', 42),
         jetzt_du('Löse die Aufgaben|in der Simulation unter dem Clip.', 'Jetzt du: Löse die Aufgaben in der Simulation unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-potenz'
clip('kontrolle-potenz', 'Kontrollfragen zu Potenzgleichungen',
     'Vier Fragen: gerader Exponent und negative rechte Seite, ungerader Exponent, Potenz zuerst allein stellen, die vergessene zweite Lösung.',
     ['Potenzgleichung', 'Exponent', 'Lösungsmenge', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Exponent sechs ist gerade. Eine solche Potenz ist nie negativ: Auch minus zwei hoch sechs ist plus vierundsechzig. Die Gleichung hat keine Lösung.',
            f(r'\fa{x^6} = \fb{-64}', 260, 58, ein=GEG),
            f(r'(-2)^6 = +64', 370, 54, ein='@Auch'),
            f(r'\fa{x^6} \geq 0: \quad \fc{' + LL + r' = \{\,\}}', 480, 56, ein='@keine')),
         sz('Frage 2',
            'Der Exponent drei ist ungerade: Es gibt genau eine Lösung. Minus sechs hoch drei ist minus zweihundertsechzehn. Die Lösungsmenge enthält nur minus sechs.',
            f(r'\fa{x^3} = \fb{-216}', 260, 58, ein=GEG),
            f(r'(-6)^3 = -216', 370, 54, ein='@Minus'),
            f(r'x = -\sqrt[3]{216} = -6: \quad \fc{' + LL + r' = \{-6\}}', 480, 54, ein='@Lösungsmenge')),
         sz('Frage 3',
            'Zuerst die Potenz allein stellen. Minus sieben: zwei x hoch drei gleich hundertachtundzwanzig. Durch zwei: x hoch drei gleich vierundsechzig. '
            'Der Exponent ist ungerade, also eine Lösung: x gleich vier.',
            f(r'2\fa{x^3} + 7 = 135', 250, 56, ein=GEG), op(r'@\mid -7@', 250, '@Minus'),
            f(r'2\fa{x^3} = 128', 345, 56, ein='@Minus+0.8'), op(r'@\mid :2@', 345, '@Durch'),
            f(r'\fa{x^3} = 64', 440, 56, ein='@Durch+1.0'),
            f(r'x = \sqrt[3]{64} = 4: \quad \fc{' + LL + r' = \{4\}}', 535, 54, ein='@also')),
         sz('Frage 4',
            'Zehn hoch vier ist zehntausend, das stimmt. Aber der Exponent ist gerade: Auch minus zehn hoch vier ist zehntausend. Es fehlt die zweite Lösung, minus zehn.',
            f(r'\fa{x^4} = \fb{10\,000}', 260, 58, ein=GEG),
            f(r'10^4 = 10\,000 \qquad (-10)^4 = 10\,000', 370, 50, ein='@Auch'),
            f(r'\fc{' + LL + r' = \{-10;\ 10\}}', 480, 56, ein='@fehlt')),
     ], [
         wahl('Frage 1', 'Wie viele Lösungen hat x⁶ = −64?', ['keine', 'eine', 'zwei'], 0,
              {1: 'Der Exponent ist gerade. Kann x⁶ negativ sein?', 2: 'Setz −2 ein: Welches Vorzeichen hat (−2)⁶?'},
              sprich='Wie viele Lösungen hat x hoch sechs gleich minus vierundsechzig?',
              rueck_sprich={1: 'Der Exponent ist gerade. Kann x hoch sechs negativ sein?', 2: 'Setz minus zwei ein: Welches Vorzeichen hat minus zwei in Klammern, hoch sechs?'}),
         wahl('Frage 2', 'Welche Lösungsmenge hat x³ = −216?', ['{−6; 6}', '{ }', '{−6}'], 2,
              {0: 'Setz 6 ein: Welches Vorzeichen hat 6³?', 1: 'Der Exponent ist ungerade. Welches Vorzeichen hat (−6)³?'},
              sprich='Welche Lösungsmenge hat x hoch drei gleich minus zweihundertsechzehn?',
              rueck_sprich={0: 'Setz sechs ein: Welches Vorzeichen hat sechs hoch drei?', 1: 'Der Exponent ist ungerade. Welches Vorzeichen hat minus sechs hoch drei?'}),
         wahl('Frage 3', '2x³ + 7 = 135: Welche Lösungsmenge?', ['{−4; 4}', '{4}', '{64}'], 1,
              {0: 'Der Exponent ist ungerade: Setz −4 ein.', 2: '64 ist der Wert von x³, nicht von x.'},
              sprich='Zwei x hoch drei plus sieben gleich hundertfünfunddreissig: Welche Lösungsmenge hat die Gleichung?',
              rueck_sprich={0: 'Der Exponent ist ungerade: Setz minus vier ein.', 2: 'Vierundsechzig ist der Wert von x hoch drei, nicht von x.'}),
         wahl('Frage 4', 'Zu x⁴ = 10 000 schreibt jemand 𝕃 = {10}. Stimmt das?', ['Nein, −10 fehlt.', 'Ja.', 'Nein, 𝕃 = { }.'], 0,
              {1: 'Der Exponent ist gerade. Setz auch −10 ein.', 2: '10⁴ = 10 000. Gibt es noch eine Lösung?'},
              sprich='Zu x hoch vier gleich zehntausend schreibt jemand als Lösungsmenge nur die Zahl zehn. Stimmt das?',
              rueck_sprich={1: 'Der Exponent ist gerade. Setz auch minus zehn ein.', 2: 'Zehn hoch vier ist zehntausend. Gibt es noch eine Lösung?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Themenseiten-Clip s2-2a-wurzelgleichungen rechnet √(2x + 3) = x (3 und Scheinlösung −1) — hier √(x + 6) = x.
CLIP = 'wurzel'
W_DEF = fen(-1, 9, -2, 5, xt=[1, 3, 5, 7], yt=[1, 2, 3, 4])
W_SCH = fen(-7, 6, -4.5, 5.5, xt=[-4, -2, 2, 4], yt=[-4, -2, 2, 4])
clip('wurzel', 'Wurzelgleichungen: quadrieren und Probe',
     'Wo die Wurzel definiert ist, warum Quadrieren keine Äquivalenzumformung ist und woher Scheinlösungen kommen: '
     'gerechnet an √(x + 6) = x mit den Kandidaten 3 und −2, im Bild mit der gespiegelten Wurzelkurve.',
     ['Wurzelgleichung', 'quadrieren', 'Probe', 'Scheinlösung', 'Definitionsmenge', 'Radikand'], [
         sz('Wo es die Wurzel gibt',
            'In einer Wurzelgleichung steht die Unbekannte unter der Wurzel. Zuerst die Frage: Wo gibt es die Wurzel überhaupt? Nimm Wurzel aus zwei x minus sechs. '
            'Der Punkt wandert auf der Kurve nach links, und bei x gleich drei ist Schluss. Links davon wäre der Radikand negativ. '
            'Die Wurzel ist nur für x grösser oder gleich drei definiert.',
            f(r'\fa{\sqrt{2x - 6}}', 250, 60, ein=1.2),
            n('Radikand nicht negativ:', 400, 'blau', 46, ein='@Radikand'),
            f(r'2x - 6 \geq 0 \iff \fc{x \geq 3}', 490, 54, ein='@nur'),
            graf(W_DEF, kurven=[kurve('sqrt(2*x-6)', 1, laeufer={'bahn': [[0, 8], ['@wandert', 8], ['@Schluss', 3]], 'text': '({x} | {y})', 'farbe': 2, 'ein': '@Punkt'})],
                 strecken=[{'von': [3, -2], 'bis': [3, 5], 'farbe': 5, 'gestrichelt': True, 'ein': '@Schluss'}],
                 ein='@Frage')),
         sz('Quadrieren',
            'Wurzel aus drei x plus eins gleich vier. Die Wurzel steht allein. Quadrieren hebt sie auf: drei x plus eins gleich sechzehn. Also x gleich fünf. '
            'Probe: Wurzel aus sechzehn ist vier. Stimmt.',
            f(r'\fa{\sqrt{3x + 1}} = 4', 240, 56, ein=0.4), op(r'@\mid (\ldots)^2@', 240, '@Quadrieren'),
            f(r'3x + 1 = 16', 335, 56, ein='@hebt+0.8'), op(r'@\mid -1,\ :3@', 335, '@Also'),
            f(r'x = 5', 430, 56, ein='@Also+0.6'),
            n('Probe:  @\\sqrt{3 \\cdot 5 + 1} = \\sqrt{16} = 4@  ✓', 540, 'gruen', 46, ein='@Probe'),
            f(r'\fc{' + LL + r' = \{5\}}', 640, 56, ein='@Stimmt')),
         sz('Warum die Probe',
            'Aber Vorsicht: Quadrieren ist keine Äquivalenzumformung. Minus drei gleich drei, das ist falsch. Quadriert steht da neun gleich neun, und das ist wahr. '
            'Quadrieren kann also aus etwas Falschem etwas Wahres machen. Darum gehört die Probe in der Ausgangsgleichung zur Lösung.',
            f(r'\fd{-3 = 3}', 260, 60, ein='@Minus'), n('falsch', 266, 'rot', 44, ein='@falsch', x=520),
            op(r'@\mid (\ldots)^2@', 260, '@Quadriert'),
            f(r'\fc{9 = 9}', 380, 60, ein='@neun'), n('wahr', 386, 'gruen', 44, ein='@wahr', x=520),
            n('Quadrieren ist keine Äquivalenzumformung.', 540, 'blau', 46, ein=1.2),
            n('Die Probe gehört zur Lösung.', 610, 'blau', 46, ein='@Darum')),
         sz('Scheinlösung',
            'Wurzel aus x plus sechs gleich x. Quadriert: x plus sechs gleich x Quadrat. Alles auf eine Seite und faktorisieren: x gleich drei oder x gleich minus zwei. '
            'Das sind erst Kandidaten. Probe mit drei: Wurzel aus neun ist drei. Stimmt. Probe mit minus zwei: Wurzel aus vier ist zwei, rechts steht aber minus zwei. '
            'Minus zwei ist eine Scheinlösung.',
            f(r'\fa{\sqrt{x + 6}} = x', 230, 54, ein=0.4), op(r'@\mid (\ldots)^2@', 230, '@Quadriert'),
            f(r'x + 6 = x^2', 315, 54, ein='@Quadriert+0.8'),
            f(r'x^2 - x - 6 = 0 \iff (x - 3)(x + 2) = 0', 400, 46, ein='@Alles'),
            n('Kandidaten:  @x = 3@  und  @x = -2@', 485, 'blau', 44, ein='@Kandidaten'),
            n('@x = 3@:   @\\sqrt{9} = 3@  ✓', 570, 'gruen', 44, ein='@Stimmt'),
            n('@x = -2@:   @\\sqrt{4} = 2 \\neq -2@', 650, 'rot', 44, ein='@aber'),
            n('@-2@ ist Scheinlösung:   @\\fc{' + LL + ' = \\{3\\}}@', 740, 'rot', 46, ein='@Scheinlösung')),
         sz('Im Bild',
            'Im Bild: die Wurzelkurve und die Gerade y gleich x. Sie schneiden sich bei x gleich drei. Woher kommt die minus zwei? '
            'Quadrieren unterscheidet nicht zwischen der Wurzel und ihrem Negativen. Es findet darum auch den Schnittpunkt mit der gespiegelten Kurve, '
            'und der liegt bei minus zwei.',
            f(r'\fa{y = \sqrt{x + 6}}', 250, 52, ein=0.4),
            f(r'\fb{y = x}', 340, 52, ein='@Gerade'),
            n('Lösung:  @x = 3@', 450, 'gruen', 46, ein='@schneiden'),
            f(r'y = -\sqrt{x + 6}', 560, 52, ein='@Negativen'),
            n('Scheinlösung:  @x = -2@', 660, 'rot', 46, ein='@liegt'),
            graf(W_SCH, kurven=[kurve('sqrt(x+6)', 1), kurve('-sqrt(x+6)', 5, gestrichelt=True, ein='@Negativen')],
                 # Die Gerade steht still, trägt aber «bewegung»: build-clips.py baut einen Läufer nur an einer bewegten Geraden
                 # und lässt ihn an einer festen (m, q) ohne Meldung weg (Prüfung 26.12.2026, Clips M5).
                 geraden=[bew([[0, 1, 0]], 2, ein='@Gerade', laeufer={'bahn': [[0, 3], ['@findet', 3], ['@liegt', -2]], 'text': '', 'farbe': 2, 'ein': '@findet'})],
                 punkte=[pt(3, 3, 3, ein='@schneiden'), pt(-2, -2, 4, ein='@liegt')])),
         sz('Erst allein stellen',
            'Steht die Wurzel nicht allein, stellst du sie zuerst allein. Wurzel aus x minus zwei, plus fünf, gleich acht. Zieh fünf ab: Die Wurzel ist drei. '
            'Erst jetzt quadrieren: x minus zwei gleich neun, also x gleich elf. Stünde rechts eine Drei statt der Acht, bliebe Wurzel gleich minus zwei. '
            'Dann bist du fertig: Eine Wurzel ist nie negativ, es gibt keine Lösung.',
            f(r'\fa{\sqrt{x - 2}} + 5 = 8', 230, 54, ein=1.2), op(r'@\mid -5@', 230, '@Zieh'),
            f(r'\fa{\sqrt{x - 2}} = 3', 315, 54, ein='@Zieh+1.0'), op(r'@\mid (\ldots)^2@', 315, '@Erst'),
            f(r'x - 2 = 9 \iff x = 11', 400, 54, ein='@Erst+1.4'),
            n('Probe:  @\\sqrt{9} + 5 = 8@  ✓', 485, 'gruen', 44, ein='@elf'),
            f(r'\fa{\sqrt{x - 2}} + 5 = 3', 610, 46, ein='@Drei'),
            f(r'\iff \fa{\sqrt{x - 2}} = \fd{-2}', 610, 46, ein='@bliebe', x=LX + 360),
            n('Eine Wurzel ist nie negativ:  @' + LL + ' = \\{\\,\\}@', 700, 'rot', 44, ein='@nie')),
         MERKE('Zum Mitnehmen: Wurzel allein stellen. Quadrieren. Lösen: Das gibt die Kandidaten. Dann die Probe in der Ausgangsgleichung, mit jedem Kandidaten. '
               'Was die Probe nicht besteht, ist eine Scheinlösung.',
               '1. Wurzel allein stellen|2. beide Seiten quadrieren|3. lösen: Kandidaten|4. Probe in der Ausgangsgleichung|Wurzel = negative Zahl: keine Lösung', 44),
         jetzt_du('Löse die Aufgaben|in der Simulation unter dem Clip.', 'Jetzt du: Löse die Aufgaben in der Simulation unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-wurzel'
clip('kontrolle-wurzel', 'Kontrollfragen zu Wurzelgleichungen',
     'Vier Fragen: Wurzel gleich negative Zahl, richtig quadrieren, Kandidaten mit der Probe prüfen und der erste Schritt, wenn die Wurzel nicht allein steht.',
     ['Wurzelgleichung', 'Probe', 'Scheinlösung', 'Kontrollfragen'], [
         sz('Frage 1',
            'Eine Wurzel ist nie negativ. Sie kann nicht minus drei sein: Die Gleichung hat keine Lösung. Wer trotzdem quadriert, findet zehn. '
            'Die Probe zeigt: Wurzel aus neun ist drei, nicht minus drei.',
            f(r'\fa{\sqrt{x - 1}} = \fd{-3}', 260, 58, ein=GEG),
            n('Eine Wurzel ist nie negativ:  @' + LL + ' = \\{\\,\\}@', 370, 'gruen', 46, ein='@keine'),
            n('quadriert:  @x - 1 = 9@,  @x = 10@', 480, 'blau', 44, ein='@trotzdem'),
            n('Probe:  @\\sqrt{10 - 1} = 3 \\neq -3@', 570, 'rot', 44, ein='@Probe')),
         sz('Frage 2',
            'Quadrieren heisst jede Seite mit sich selbst multiplizieren. Links fällt die Wurzel weg, rechts steht fünf mal fünf: drei x minus zwei gleich fünfundzwanzig. '
            'Das gibt x gleich neun, und die Probe stimmt.',
            f(r'\fa{\sqrt{3x - 2}} = 5', 250, 56, ein=GEG), op(r'@\mid (\ldots)^2@', 250, '@Links'),
            f(r'3x - 2 = \fc{25}', 345, 56, ein='@rechts'),
            f(r'x = 9', 440, 56, ein='@gibt'),
            n('Probe:  @\\sqrt{27 - 2} = \\sqrt{25} = 5@  ✓', 550, 'gruen', 44, ein='@Probe')),
         sz('Frage 3',
            'Kandidaten sind noch keine Lösungen. Probe mit vier: Wurzel aus neun ist drei, und vier minus eins ist drei. Stimmt. '
            'Probe mit minus eins: Wurzel aus vier ist zwei, rechts steht minus zwei. Minus eins ist eine Scheinlösung.',
            f(r'\fa{\sqrt{x + 5}} = x - 1', 250, 56, ein=GEG),
            n('@x = 4@:   @\\sqrt{9} = 3@  und  @4 - 1 = 3@  ✓', 370, 'gruen', 44, ein='@Stimmt'),
            n('@x = -1@:   @\\sqrt{4} = 2@,  aber  @-1 - 1 = -2@', 460, 'rot', 44, ein='@rechts'),
            f(r'\fc{' + LL + r' = \{4\}}', 570, 56, ein='@Scheinlösung')),
         sz('Frage 4',
            'Die Wurzel steht nicht allein. Darum zuerst drei abziehen: Wurzel aus x plus zwei gleich vier. Erst jetzt quadrieren: x plus zwei gleich sechzehn, '
            'also x gleich vierzehn. Probe: vier plus drei gleich sieben.',
            f(r'\fa{\sqrt{x + 2}} + 3 = 7', 250, 56, ein=GEG), op(r'@\mid -3@', 250, '@Darum'),
            f(r'\fa{\sqrt{x + 2}} = 4', 345, 56, ein='@abziehen'), op(r'@\mid (\ldots)^2@', 345, '@Erst'),
            f(r'x + 2 = 16 \iff x = 14', 440, 56, ein='@Erst+1.4'),
            n('Probe:  @\\sqrt{16} + 3 = 7@  ✓', 550, 'gruen', 44, ein='@Probe')),
     ], [
         wahl('Frage 1', 'Wie viele Lösungen hat √(x − 1) = −3?', ['eine', 'keine', 'zwei'], 1,
              {0: 'Mach die Probe mit deinem Kandidaten.', 2: 'Welche Werte kann eine Wurzel annehmen?'},
              sprich='Wie viele Lösungen hat die Gleichung: Wurzel aus x minus eins, gleich minus drei?'),
         wahl('Frage 2', '√(3x − 2) = 5 wird quadriert. Was steht dann da?', ['3x − 2 = 10', '3x − 2 = √5', '3x − 2 = 25'], 2,
              {0: 'Quadrieren heisst mit sich selbst multiplizieren.', 1: 'Quadriert wird, nicht die Wurzel gezogen.'},
              sprich='Wurzel aus drei x minus zwei, gleich fünf, wird quadriert. Was steht dann da?'),
         wahl('Frage 3', 'Für √(x + 5) = x − 1 findest du die Kandidaten 4 und −1. Welche Lösungsmenge?', ['{4}', '{−1; 4}', '{−1}'], 0,
              {1: 'Mach die Probe mit −1 in der Ausgangsgleichung.', 2: 'Mach die Probe mit beiden Kandidaten.'},
              sprich='Für die Gleichung, Wurzel aus x plus fünf, gleich x minus eins, findest du die Kandidaten vier und minus eins. Welche Lösungsmenge hat die Gleichung?',
              rueck_sprich={1: 'Mach die Probe mit minus eins in der Ausgangsgleichung.'}),
         wahl('Frage 4', 'Was ist bei √(x + 2) + 3 = 7 der erste Schritt?', ['quadrieren: x + 2 + 9 = 49', 'die Wurzel allein stellen', 'die Probe machen'], 1,
              {0: 'Was muss vor dem Quadrieren allein stehen?', 2: 'Für die Probe brauchst du einen Kandidaten.'},
              sprich='Was ist bei der Gleichung, Wurzel aus x plus zwei, plus drei, gleich sieben, der erste Schritt?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Themenseite: √(a − 4) = 1 − √(a + 3) (Scheinlösung 13), 9√(5x + 1) = 20 + 4√(5x + 1) — hier andere Gleichungen.
CLIP = 'zweiwurzeln'
W_SUM = fen(-1, 12, -1, 8.5, xt=[2, 4, 6, 8, 10], yt=[1, 3, 5, 7])
clip('zweiwurzeln', 'Zwei Wurzeln: zusammenfassen oder zweimal quadrieren',
     'Gleiche Wurzeln fasst man zusammen, bei «Wurzel gleich Wurzel» quadriert man einmal. Bei zwei verschiedenen Wurzeln: eine allein stellen, '
     'quadrieren, die übrige allein stellen, nochmals quadrieren — gezeigt an √(x + 5) + √x = 5 samt dem typischen Fehler.',
     ['Wurzelgleichung', 'zwei Wurzeln', 'binomische Formel', 'Mittelglied', 'Probe', 'Scheinlösung'], [
         sz('Gleiche Wurzeln',
            'Steht dieselbe Wurzel mehrmals da, behandelst du sie wie eine Variable. Drei Wurzel x gleich zehn plus Wurzel x. '
            'Zieh auf beiden Seiten eine Wurzel x ab: zwei Wurzel x gleich zehn. Also ist Wurzel x gleich fünf, und x gleich fünfundzwanzig. '
            'Probe: drei mal fünf ist fünfzehn, und zehn plus fünf auch.',
            f(r'3\fa{\sqrt{x}} = 10 + \fa{\sqrt{x}}', 240, 56, ein=1.2), op(r'@\mid -\sqrt{x}@', 240, '@Zieh'),
            f(r'2\fa{\sqrt{x}} = 10', 335, 56, ein='@Zieh+2.2'), op(r'@\mid :2@', 335, '@Also'),
            f(r'\fa{\sqrt{x}} = 5', 430, 56, ein='@Also+0.6'), op(r'@\mid (\ldots)^2@', 430, '@Also+2.0'),
            f(r'x = 25', 525, 56, ein='@Also+2.4'),
            n('Probe:  @3 \\cdot 5 = 15@  und  @10 + 5 = 15@  ✓', 640, 'gruen', 44, ein='@Probe')),
         sz('Wurzel gleich Wurzel',
            'Steht links eine Wurzel und rechts eine Wurzel, quadrierst du einmal. Wurzel aus zwei x plus eins gleich Wurzel aus x plus vier. '
            'Quadriert: zwei x plus eins gleich x plus vier, also x gleich drei. Probe: Beide Radikanden sind sieben, also nicht negativ. Drei ist die Lösung.',
            f(r'\fa{\sqrt{2x + 1}} = \fa{\sqrt{x + 4}}', 240, 56, ein=1.2), op(r'@\mid (\ldots)^2@', 240, '@Quadriert', x=760),
            f(r'2x + 1 = x + 4', 335, 56, ein='@Quadriert+0.8'),
            f(r'x = 3', 430, 56, ein='@also'),
            n('Probe:  @2 \\cdot 3 + 1 = 7@  und  @3 + 4 = 7@  ✓', 540, 'gruen', 44, ein='@Beide'),
            f(r'\fc{' + LL + r' = \{3\}}', 640, 56, ein='@Lösung')),
         sz('Der falsche Weg',
            'Jetzt zwei verschiedene Wurzeln und eine Zahl: Wurzel aus x plus fünf, plus Wurzel x, gleich fünf. Die Versuchung: gleich quadrieren, Glied für Glied. '
            'Das gäbe x plus fünf plus x gleich fünfundzwanzig, also x gleich zehn. Die Probe entlarvt den Fehler: Wurzel fünfzehn plus Wurzel zehn ist rund sieben, nicht fünf. '
            'Das Quadrat einer Summe hat ein Mittelglied.',
            f(r'\fa{\sqrt{x + 5}} + \fa{\sqrt{x}} = 5', 240, 56, ein=1.2),
            f(r'\fd{x + 5 + x = 25}', 345, 56, ein='@gäbe'), n('gliedweise quadriert', 351, 'rot', 40, ein='@gäbe', x=620),
            f(r'\fd{x = 10}', 440, 56, ein='@also'),
            n('Probe:  @\\sqrt{15} + \\sqrt{10} \\approx 7 \\neq 5@', 550, 'rot', 46, ein='@rund-0.4'),
            n('@(a + b)^2 = a^2 + 2ab + b^2@', 660, 'blau', 46, ein='@Mittelglied')),
         sz('Der richtige Weg',
            'Richtig geht es so. Stell eine Wurzel allein: Wurzel aus x plus fünf gleich fünf minus Wurzel x. Jetzt quadrieren, rechts mit der binomischen Formel: '
            'fünfundzwanzig, minus zehn Wurzel x, plus x. Das x fällt auf beiden Seiten weg. Es bleibt zehn Wurzel x gleich zwanzig, also Wurzel x gleich zwei. '
            'Nochmals quadrieren: x gleich vier. Probe: drei plus zwei gleich fünf. Im Bild erreicht die Summe der Wurzeln die Höhe fünf genau bei x gleich vier.',
            f(r'\fa{\sqrt{x + 5}} = 5 - \fa{\sqrt{x}}', 230, 50, ein='@allein'), op(r'@\mid (\ldots)^2@', 230, '@Jetzt', x=640),
            f(r'x + 5 = 25 - 10\fa{\sqrt{x}} + x', 315, 50, ein='@binomischen'),
            f(r'10\fa{\sqrt{x}} = 20', 400, 50, ein='@bleibt'),
            f(r'\fa{\sqrt{x}} = 2', 485, 50, ein='@also'), op(r'@\mid (\ldots)^2@', 485, '@Nochmals', x=640),
            f(r'x = 4', 570, 50, ein='@Nochmals+1.2'),
            n('Probe:  @\\sqrt{9} + \\sqrt{4} = 5@  ✓', 660, 'gruen', 44, ein='@Probe'),
            f(r'\fc{' + LL + r' = \{4\}}', 750, 50, ein='@Probe+2.4'),
            graf(W_SUM, kurven=[kurve('sqrt(x+5)+sqrt(x)', 1, laeufer={'bahn': [[0, 0], ['@Bild', 0], ['@genau', 4]], 'text': '({x} | {y})', 'farbe': 3, 'ein': '@Bild'})],
                 geraden=[ger(0, 5, 2)], ein='@Bild-0.4')),
         sz('Keine Lösung',
            'Mit einem Minus dazwischen: Wurzel aus x plus fünf, minus Wurzel x, gleich fünf. Allein stellen und quadrieren: x plus fünf gleich fünfundzwanzig, plus zehn Wurzel x, plus x. '
            'Es bleibt zehn Wurzel x gleich minus zwanzig, also Wurzel x gleich minus zwei. Eine Wurzel ist nie negativ: keine Lösung. '
            'Wer trotzdem quadriert, findet vier, und die Probe zeigt: drei minus zwei ist eins, nicht fünf.',
            f(r'\fa{\sqrt{x + 5}} - \fa{\sqrt{x}} = 5', 230, 52, ein='@Wurzel'),
            f(r'\fa{\sqrt{x + 5}} = 5 + \fa{\sqrt{x}}', 315, 52, ein='@Allein'),
            f(r'x + 5 = 25 + 10\fa{\sqrt{x}} + x', 400, 52, ein='@quadrieren+0.8'),
            f(r'\fa{\sqrt{x}} = \fd{-2}', 485, 52, ein='@also'),
            n('Eine Wurzel ist nie negativ:  @' + LL + ' = \\{\\,\\}@', 580, 'rot', 44, ein='@nie'),
            n('Kandidat @4@:   @\\sqrt{9} - \\sqrt{4} = 1 \\neq 5@', 670, 'rot', 44, ein='@Probe')),
         MERKE('Zum Mitnehmen: Gleiche Wurzeln zusammenfassen. Wurzel gleich Wurzel: einmal quadrieren. Sonst eine Wurzel allein stellen, quadrieren mit der binomischen Formel, '
               'die übrige Wurzel allein stellen und nochmals quadrieren. Die Probe in der Ausgangsgleichung bleibt Pflicht.',
               'gleiche Wurzeln: zusammenfassen|Wurzel = Wurzel: einmal quadrieren|sonst: eine Wurzel allein, quadrieren,|übrige Wurzel allein, nochmals quadrieren|'
               'Summe quadrieren: Mittelglied!|Probe in der Ausgangsgleichung', 42),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-zweiwurzeln'
clip('kontrolle-zweiwurzeln', 'Kontrollfragen zu Gleichungen mit zwei Wurzeln',
     'Vier Fragen: eine Summe mit Wurzel quadrieren, gleiche Wurzeln zusammenfassen, ein Kandidat mit negativen Radikanden und wie oft quadriert werden muss.',
     ['Wurzelgleichung', 'zwei Wurzeln', 'Mittelglied', 'Kontrollfragen'], [
         sz('Frage 1',
            'Rechts steht eine Summe. Ihr Quadrat hat ein Mittelglied, das doppelte Produkt: zwei mal zwei mal Wurzel x. Das gibt vier, plus vier Wurzel x, plus x. '
            'Damit weiter: Wurzel x gleich eins, also x gleich eins.',
            f(r'\fa{\sqrt{x + 8}} = 2 + \fa{\sqrt{x}}', 250, 54, ein=GEG),
            f(r'(2 + \fa{\sqrt{x}})^2 = 4 + \fc{4\sqrt{x}} + x', 345, 54, ein='@gibt'),
            f(r'x + 8 = 4 + 4\fa{\sqrt{x}} + x \iff \fa{\sqrt{x}} = 1', 440, 48, ein='@Damit'),
            n('@x = 1@;   Probe:  @\\sqrt{9} = 2 + \\sqrt{1}@  ✓', 550, 'gruen', 44, ein='@also')),
         sz('Frage 2',
            'Auf beiden Seiten steht dieselbe Wurzel. Fass sie zusammen: drei Wurzel x gleich fünfzehn. Also Wurzel x gleich fünf und x gleich fünfundzwanzig. '
            'Die Probe stimmt: Beide Seiten geben neunzehn. Sofort zu quadrieren gäbe auf beiden Seiten ein Mittelglied.',
            f(r'5\fa{\sqrt{x}} - 6 = 2\fa{\sqrt{x}} + 9', 250, 54, ein=GEG), op(r'@\mid -2\sqrt{x} + 6@', 250, '@Fass', x=760),
            f(r'3\fa{\sqrt{x}} = 15', 345, 54, ein='@Fass+1.2'),
            f(r'\fa{\sqrt{x}} = 5 \iff x = 25', 440, 54, ein='@Also'),
            n('Probe:  @25 - 6 = 19@  und  @10 + 9 = 19@  ✓', 550, 'gruen', 44, ein='@Probe')),
         sz('Frage 3',
            'Vier erfüllt die quadrierte Gleichung. Setz vier in die Ausgangsgleichung ein: Unter beiden Wurzeln steht minus zwei. '
            'Eine Wurzel aus einer negativen Zahl gibt es nicht. Vier ist eine Scheinlösung, die Gleichung hat keine Lösung.',
            f(r'\fa{\sqrt{x - 6}} = \fa{\sqrt{2x - 10}}', 250, 54, ein=GEG),
            n('quadriert:  @x - 6 = 2x - 10@,  @x = 4@', 350, 'blau', 44, ein='@quadrierte'),
            n('@x = 4@:   @4 - 6 = -2@  und  @8 - 10 = -2@', 440, 'rot', 44, ein='@Unter'),
            f(r'\fc{' + LL + r' = \{\,\}}', 550, 56, ein='@Scheinlösung')),
         sz('Frage 4',
            'Zwei verschiedene Wurzeln und eine Zahl. Nach dem ersten Quadrieren bleibt im Mittelglied eine Wurzel stehen: zehn mal Wurzel aus x minus zwei. '
            'Die stellst du allein und quadrierst ein zweites Mal. Das gibt x gleich sechs, und die Probe stimmt: drei plus zwei gleich fünf.',
            f(r'\fa{\sqrt{x + 3}} = 5 - \fa{\sqrt{x - 2}}', 250, 52, ein=GEG),
            f(r'x + 3 = 25 - 10\fa{\sqrt{x - 2}} + x - 2', 345, 48, ein='@ersten'),
            f(r'10\fa{\sqrt{x - 2}} = 20 \iff x - 2 = 4', 440, 48, ein='@allein'),
            n('@x = 6@;   Probe:  @\\sqrt{9} + \\sqrt{4} = 5@  ✓', 550, 'gruen', 44, ein='@gibt')),
     ], [
         wahl('Frage 1', '√(x + 8) = 2 + √x: Was gibt die rechte Seite quadriert?', ['4 + x', '4 + 4√x + x', '4 + 2√x + x'], 1,
              {0: 'Das Quadrat einer Summe hat ein Mittelglied.', 2: 'Das Mittelglied ist das doppelte Produkt der beiden Glieder.'},
              sprich='Wurzel aus x plus acht, gleich zwei plus Wurzel x. Was gibt die rechte Seite, wenn du sie quadrierst?'),
         wahl('Frage 2', 'Was ist hier der geschickteste erste Schritt?',   # die Gleichung steht als Formel im Bild; mit ihr bräche der Kasten um (Unterkante 1090)
               ['quadrieren', 'durch √x teilen', 'Wurzeln zusammenfassen'], 2,
              {0: 'Was haben die beiden Wurzeln gemeinsam?', 1: 'Dann steht √x im Nenner. Geht es einfacher?'},
              sprich='Fünf Wurzel x minus sechs, gleich zwei Wurzel x plus neun. Was ist der geschickteste erste Schritt?',
              rueck_sprich={1: 'Dann steht Wurzel x im Nenner. Geht es einfacher?'}),
         wahl('Frage 3', '√(x − 6) = √(2x − 10) gibt quadriert x = 4. Welche Lösungsmenge?', ['{ }', '{4}', '{−4; 4}'], 0,
              {1: 'Setz 4 ein: Was steht unter den Wurzeln?', 2: 'Quadriert bleibt eine lineare Gleichung. Prüfe ihre Lösung.'},
              sprich='Die Gleichung, Wurzel aus x minus sechs, gleich Wurzel aus zwei x minus zehn, gibt quadriert x gleich vier. Welche Lösungsmenge hat sie?',
              rueck_sprich={1: 'Setz vier ein: Was steht unter den Wurzeln?'}),
         wahl('Frage 4', 'Wie oft musst du bei √(x + 3) + √(x − 2) = 5 quadrieren?', ['einmal', 'zweimal', 'gar nicht'], 1,
              {0: 'Nach dem ersten Quadrieren bleibt im Mittelglied eine Wurzel stehen.', 2: 'Die Wurzeln sind verschieden: Zusammenfassen geht nicht.'},
              sprich='Wie oft musst du bei der Gleichung, Wurzel aus x plus drei, plus Wurzel aus x minus zwei, gleich fünf, quadrieren?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Themenseiten-Clips: 6/x = x − 1, x/(x − 2) = 8/x, 3/x = 6/(x + 1), 6/(x − n) = 3x/(x − n) — hier andere Gleichungen.
CLIP = 'bruch'
W_HYP = fen(-5, 7, -7, 7.5, xt=[-4, -2, 2, 4, 6], yt=[-6, -4, -2, 2, 4, 6])
W_PAR = fen(-3, 11, -6, 9, xt=[-2, 2, 4, 6, 8, 10], yt=[-4, -2, 2, 4, 6, 8])
clip('bruch', 'Bruchgleichungen: Definitionsmenge und Hauptnenner',
     'Zuerst die Definitionsmenge, dann mit dem Hauptnenner multiplizieren, lösen und den Kandidaten mit der Definitionsmenge vergleichen. '
     'Gerechnet an 4/(x − 1) = 2/(x + 3) und an einer Gleichung, deren einziger Kandidat ausgeschlossen ist.',
     ['Bruchgleichung', 'Definitionsmenge', 'Hauptnenner', 'Scheinlösung', 'rationale Gleichung'], [
         sz('Definitionsmenge',
            'In einer Bruchgleichung steht die Unbekannte im Nenner. Schau dir vier durch x minus eins an. Der Punkt wandert nach links, auf die Eins zu: '
            'Der Nenner wird immer kleiner, der Wert immer grösser. Bei x gleich eins selbst wäre der Nenner null. Dort gibt es keinen Wert. '
            'Die Eins ist ausgeschlossen: Das hältst du in der Definitionsmenge fest.',
            f(r'\fa{\dfrac{4}{x - 1}}', 270, 56, ein=1.2),
            f(r'x - 1 = 0 \iff x = 1', 420, 52, ein='@selbst'),
            f(r'\fc{' + DD + r' = \mathbb{R} \setminus \{1\}}', 530, 54, ein='@ausgeschlossen'),
            graf(W_HYP, kurven=[kurve('4/(x-1)', 1, laeufer={'bahn': [[0, 6], ['@wandert', 6], ['@grösser', 1.6]], 'text': '({x} | {y})', 'farbe': 2, 'ein': '@Punkt'})],
                 strecken=[{'von': [1, -7], 'bis': [1, 7.5], 'farbe': 4, 'gestrichelt': True, 'ein': '@selbst'}],
                 ein='@Schau')),
         sz('Hauptnenner',
            'Vier durch x minus eins gleich zwei durch x plus drei. Zwei Nenner, zwei ausgeschlossene Zahlen: eins und minus drei. '
            'Multipliziere beide Seiten mit dem Hauptnenner, dem kleinsten gemeinsamen Nenner. Die beiden Nenner haben keinen gemeinsamen Faktor, '
            'darum ist er hier ihr Produkt. Links kürzt sich x minus eins weg, rechts x plus drei. '
            'Es bleibt vier mal x plus drei gleich zwei mal x minus eins. Ausmultipliziert: vier x plus zwölf gleich zwei x minus zwei. Also x gleich minus sieben. '
            'Minus sieben ist nicht ausgeschlossen: Das ist die Lösung.',
            f(r'\dfrac{4}{\fa{x - 1}} = \dfrac{2}{\fb{x + 3}}', 250, 50, ein=0.4),
            n('@' + DD + ' = \\mathbb{R} \\setminus \\{-3;\\ 1\\}@', 270, 'blau', 44, ein='@ausgeschlossene', x=760),
            n('Hauptnenner:|kleinster gemeinsamer Nenner', 380, 'blau', 40, ein='@Hauptnenner', x=760),
            op(r'@\mid \cdot (x - 1)(x + 3)@', 530, '@Produkt', x=760),
            f(r'4\fb{(x + 3)} = 2\fa{(x - 1)}', 400, 52, ein='@bleibt'),
            f(r'4x + 12 = 2x - 2', 495, 52, ein='@Ausmultipliziert'),
            f(r'x = -7', 590, 52, ein='@Also'),
            n('@-7 \\in ' + DD + '@:   @' + LL + ' = \\{-7\\}@', 700, 'gruen', 46, ein='@nicht')),
         sz('Scheinlösung',
            'Jetzt diese Gleichung: x durch x minus vier, gleich vier durch x minus vier, plus zwei. Ausgeschlossen ist die Vier. Multipliziere jedes Glied mit x minus vier, auch die Zwei: x gleich vier plus zwei mal x minus vier. '
            'Das gibt x gleich zwei x minus vier, also x gleich vier. Aber die Vier ist ausgeschlossen. Der Kandidat ist eine Scheinlösung: Die Gleichung hat keine Lösung.',
            f(r'\dfrac{x}{\fa{x - 4}} = \dfrac{4}{\fa{x - 4}} + 2', 250, 50, ein=0.4),
            n('@' + DD + ' = \\mathbb{R} \\setminus \\{4\\}@', 270, 'blau', 44, ein='@Ausgeschlossen', x=760),
            op(r'@\mid \cdot (x - 4)@', 370, '@Multipliziere', x=760),
            f(r'x = 4 + 2\fa{(x - 4)}', 400, 52, ein='@auch+1.0'),
            f(r'x = 2x - 4', 495, 52, ein='@gibt'),
            f(r'x = \fd{4}', 590, 52, ein='@also'),
            n('@4 \\notin ' + DD + '@:   ausgeschlossen', 690, 'rot', 46, ein='@Aber'),
            n('Scheinlösung:   @' + LL + ' = \\{\\,\\}@', 770, 'rot', 46, ein='@Scheinlösung')),
         sz('Warum',
            'Woher kommt die Scheinlösung? Für x gleich vier gibt es die Brüche der Ausgangsgleichung gar nicht. Die neue Gleichung hat keinen Nenner mehr: Sie lässt die Vier zu. '
            'Das Multiplizieren mit dem Hauptnenner ist nur für die Zahlen der Definitionsmenge eine Äquivalenzumformung. '
            'Das Bild zeigt es: Die Kurven der beiden Seiten haben überall den Abstand eins. Sie treffen sich nie. '
            'Darum vergleichst du am Schluss jeden Kandidaten mit der Definitionsmenge.',
            n('mit Nenner:  @x = 4@ ausgeschlossen', 230, 'rot', 42, ein='@Für'),
            n('ohne Nenner:  @x = 4@ erlaubt', 300, 'blau', 42, ein='@neue'),
            f(r'\fa{y = \dfrac{x}{x - 4}}', 410, 44, ein='@Bild'),
            f(r'\fb{y = \dfrac{4}{x - 4} + 2}', 530, 44, ein='@Bild+0.6'),
            n('Abstand überall @1@:|kein Schnittpunkt', 660, 'rot', 42, ein='@Abstand'),
            n('Kandidat mit @' + DD + '@ vergleichen', 810, 'blau', 42, ein='@Darum'),
            graf(W_PAR, kurven=[kurve('x/(x-4)', 1, laeufer={'bahn': [[0, 5.5], ['@Kurven', 5.5], ['@nie', 10]], 'text': '{y}', 'farbe': 1, 'ein': '@Kurven'}),
                                kurve('4/(x-4)+2', 2, laeufer={'bahn': [[0, 5.5], ['@Kurven', 5.5], ['@nie', 10]], 'text': '{y}', 'farbe': 2, 'ein': '@Kurven', 'lage': 'oben'})],
                 strecken=[{'von': [4, -6], 'bis': [4, 9], 'farbe': 4, 'gestrichelt': True}],
                 ein='@Bild-0.4')),
         MERKE('Zum Mitnehmen: Erstens die Definitionsmenge: Wo wird ein Nenner null? Zweitens jedes Glied mit dem Hauptnenner multiplizieren. Drittens lösen. '
               'Viertens jeden Kandidaten mit der Definitionsmenge vergleichen.',
               '1. Definitionsmenge: Nenner = 0?|2. jedes Glied mit dem Hauptnenner multiplizieren|3. lösen: Kandidaten|4. Kandidaten mit @' + DD + '@ vergleichen', 44),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-bruch'
clip('kontrolle-bruch', 'Kontrollfragen zu Bruchgleichungen',
     'Vier Fragen: ausgeschlossene Zahlen, der Hauptnenner, ein Kandidat ausserhalb der Definitionsmenge und richtig mit dem Nenner multiplizieren.',
     ['Bruchgleichung', 'Definitionsmenge', 'Hauptnenner', 'Kontrollfragen'], [
         sz('Frage 1',
            'Setz jeden Nenner gleich null. x plus fünf ist null für x gleich minus fünf. Der zweite Nenner ist x selbst: null für x gleich null. Ausgeschlossen sind minus fünf und null.',
            f(r'\dfrac{3}{\fa{x + 5}} = \dfrac{2}{\fb{x}}', 260, 52, ein=GEG),
            n('@\\fa{x + 5} = 0@  für  @x = -5@', 400, 'blau', 44, ein='@plus'),
            n('@\\fb{x} = 0@  für  @x = 0@', 480, 'blau', 44, ein='@zweite'),
            f(r'\fc{' + DD + r' = \mathbb{R} \setminus \{-5;\ 0\}}', 590, 54, ein='@Ausgeschlossen')),
         sz('Frage 2',
            'Der Hauptnenner ist der kleinste gemeinsame Nenner. Zwei x und x minus eins haben keinen gemeinsamen Faktor, darum ist er ihr Produkt: '
            'zwei x mal x minus eins. Multipliziert bleibt: x minus eins, plus sechs x, gleich null. Das gibt x gleich ein Siebtel.',
            f(r'\dfrac{1}{\fa{2x}} + \dfrac{3}{\fb{x - 1}} = 0', 260, 52, ein=GEG),
            n('Hauptnenner:  @\\fa{2x}\\,\\fb{(x - 1)}@', 400, 'gruen', 46, ein='@Produkt'),
            f(r'(x - 1) + 6x = 0', 500, 52, ein='@Multipliziert'),
            f(r'7x = 1 \iff x = \tfrac{1}{7}', 590, 52, ein='@gibt')),
         sz('Frage 3',
            'Die Zwei ist ausgeschlossen: Für sie wäre ein Nenner null. Der einzige Kandidat ist also eine Scheinlösung. Keine Zahl erfüllt die Gleichung: Die Lösungsmenge ist leer.',
            f(DD + r' = \mathbb{R} \setminus \{2\}', 260, 54, ein=GEG),
            n('Kandidat:  @x = \\fd{2}@,   aber  @2 \\notin ' + DD + '@', 370, 'rot', 46, ein='@Scheinlösung'),
            f(r'\fc{' + LL + r' = \{\,\}}', 480, 56, ein='@leer')),
         sz('Frage 4',
            'Links kürzt sich der Nenner weg: Es bleibt vier. Rechts wird die Zwei mit dem ganzen Nenner multipliziert, darum die Klammer: zwei mal x minus drei. '
            'Ausmultipliziert vier gleich zwei x minus sechs, also x gleich fünf.',
            f(r'\dfrac{4}{\fa{x - 3}} = 2', 260, 52, ein=GEG), op(r'@\mid \cdot (x - 3)@', 270, '@Links'),
            f(r'4 = 2\fa{(x - 3)}', 400, 54, ein='@Klammer'),
            f(r'4 = 2x - 6 \iff x = 5', 495, 54, ein='@Ausmultipliziert'),
            n('@5 \\in ' + DD + '@,   Probe:  @\\tfrac{4}{2} = 2@  ✓', 600, 'gruen', 44, ein='@also')),
     ], [
         wahl('Frage 1', 'Welche Zahlen sind bei 3/(x + 5) = 2/x ausgeschlossen?', ['−5 und 0', '5 und 0', 'nur −5'], 0,
              {1: 'Für welche Zahl ist x + 5 null?', 2: 'Auch der zweite Nenner kann null werden.'},
              sprich='Welche Zahlen sind bei der Gleichung, drei durch x plus fünf, gleich zwei durch x, ausgeschlossen?',
              rueck_sprich={1: 'Für welche Zahl ist x plus fünf null?'}),
         wahl('Frage 2', 'Was ist der Hauptnenner von 1/(2x) + 3/(x − 1) = 0?', ['2x + x − 1', 'x(x − 1)', '2x(x − 1)'], 2,
              {0: 'Jeder Nenner muss im Hauptnenner als Faktor stecken.', 1: 'Der erste Nenner ist 2x. Geht er in deinem Hauptnenner auf?'},
              sprich='Was ist der Hauptnenner der Gleichung: eins durch zwei x, plus drei durch x minus eins, gleich null?',
              rueck_sprich={1: 'Der erste Nenner ist zwei x. Geht er in deinem Hauptnenner auf?'}),
         wahl('Frage 3', 'Es ist 𝔻 = ℝ ∖ {2}. Dein einziger Kandidat ist 2. Welche Lösungsmenge?', ['{2}', '{ }', 'ℝ ∖ {2}'], 1,
              {0: 'Darf man 2 in die Gleichung einsetzen?', 2: 'Das ist 𝔻. Welche Zahlen erfüllen die Gleichung?'},
              sprich='Bei einer Bruchgleichung ist die Zwei ausgeschlossen. Dein einziger Kandidat ist zwei. Welche Lösungsmenge hat die Gleichung?',
              rueck_sprich={0: 'Darf man zwei in die Gleichung einsetzen?', 2: 'Das ist die Definitionsmenge. Welche Zahlen erfüllen die Gleichung?'}),
         wahl('Frage 4', '4/(x − 3) = 2 wird mit x − 3 multipliziert. Was steht dann da?', ['4 = 2(x − 3)', '4 = 2x − 3', '4(x − 3) = 2'], 0,
              {1: 'Die 2 wird mit dem ganzen Nenner multipliziert.', 2: 'Links kürzt sich der Nenner weg. Was geschieht rechts?'},
              sprich='Vier durch x minus drei, gleich zwei, wird mit x minus drei multipliziert. Was steht dann da?',
              rueck_sprich={1: 'Die Zwei wird mit dem ganzen Nenner multipliziert.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Themenseiten-Clips: 6/x = x − 1, x/(x − 2) = 8/x, 2/(x − 1) + 1 = x — hier 10/x = x + 3 und 1/(x − 2) + 1 = 4/(x² − 4).
CLIP = 'bruchquad'
W_HG = fen(-8, 8, -8, 8, xt=[-6, -4, -2, 2, 4, 6], yt=[-6, -4, -2, 2, 4, 6])
clip('bruchquad', 'Bruchgleichungen, die quadratisch werden',
     'Bleibt nach dem Multiplizieren mit dem Hauptnenner ein x² stehen, entsteht eine quadratische Gleichung mit bis zu zwei Kandidaten. '
     'Gezeigt an 10/x = x + 3 (Hyperbel und Gerade), an einem Nenner, der zuerst faktorisiert wird, und an einer Sachaufgabe.',
     ['Bruchgleichung', 'quadratische Gleichung', 'Hauptnenner', 'faktorisieren', 'Definitionsmenge', 'Sachaufgabe'], [
         sz('Hyperbel und Gerade',
            'Zehn durch x gleich x plus drei. Links steht eine Hyperbel, rechts eine Gerade. Schieb die Gerade hin und her: Sie trifft die Hyperbel immer zweimal. '
            'Zwei Schnittpunkte, das passt zu einer quadratischen Gleichung.',
            f(r'\fa{\dfrac{10}{x}} = \fb{x + 3}', 270, 56, ein=0.4),
            n('hier zwei Schnittpunkte:|zwei Kandidaten', 450, 'gruen', 46, ein='@zweimal'),
            graf(W_HG, kurven=[kurve('10/x', 1)],
                 geraden=[bew([[0, 1, 3], ['@Schieb', 1, 3], ['@her', 1, -4], ['@immer', 1, 5], ['@Schnittpunkte', 1, 3]], 2, schnitte=SCHN)],
                 ein=0.4)),
         sz('Rechnen',
            'Gerechnet: Ausgeschlossen ist die Null. Multipliziere jedes Glied mit x: zehn gleich x Quadrat plus drei x. Alles auf eine Seite: x Quadrat plus drei x minus zehn gleich null. '
            'Faktorisiert: x plus fünf, mal x minus zwei. Die Kandidaten sind minus fünf und zwei. Beide liegen in der Definitionsmenge, beide sind Lösungen.',
            f(r'\fa{\dfrac{10}{x}} = \fb{x + 3}', 250, 50, ein=0.3),
            n('@' + DD + ' = \\mathbb{R} \\setminus \\{0\\}@', 270, 'blau', 44, ein='@Ausgeschlossen', x=560),
            op(r'@\mid \cdot x@', 350, '@Multipliziere', x=560),
            f(r'10 = x^2 + 3x', 380, 52, ein='@Multipliziere+1.6'),
            f(r'x^2 + 3x - 10 = 0', 465, 52, ein='@Alles+1.2'),
            f(r'(x + 5)(x - 2) = 0', 550, 52, ein='@Faktorisiert'),
            f(r'\fc{' + LL + r' = \{-5;\ 2\}}', 660, 54, ein='@beide#2'),
            graf(W_HG, kurven=[kurve('10/x', 1)], geraden=[ger(1, 3, 2)],
                 punkte=[pt(2, 5, 3, '(2 | 5)', [2.5, 4.6], ein='@Kandidaten'), pt(-5, -2, 3, '(−5 | −2)', [-5.3, -1.2], 'end', ein='@Kandidaten')],
                 ein=0.05)),
         sz('Nenner faktorisieren',
            'Eins durch x minus zwei, plus eins, gleich vier durch x Quadrat minus vier. Faktorisiere zuerst den Nenner rechts: x Quadrat minus vier ist x minus zwei, mal x plus zwei. '
            'Ausgeschlossen sind also zwei und minus zwei. Der Hauptnenner ist der kleinste gemeinsame Nenner: Jeder Faktor kommt nur einmal vor. '
            'Er ist darum x minus zwei, mal x plus zwei. Multipliziert: x plus zwei, plus x Quadrat minus vier, gleich vier. '
            'Geordnet: x Quadrat plus x minus sechs gleich null. Die Kandidaten sind zwei und minus drei. Die Zwei ist ausgeschlossen: Die Lösungsmenge enthält nur minus drei.',
            f(r'\dfrac{1}{x - 2} + 1 = \dfrac{4}{\fa{x^2 - 4}}', 240, 48, ein=0.3),
            n('@\\fa{x^2 - 4} = (x - 2)(x + 2)@', 256, 'blau', 42, ein='@Nenner', x=800),
            n('@' + DD + ' = \\mathbb{R} \\setminus \\{-2;\\ 2\\}@', 336, 'blau', 42, ein='@Ausgeschlossen', x=800),
            op(r'@\mid \cdot (x - 2)(x + 2)@', 422, '@darum', x=800),
            f(r'(x + 2) + (x^2 - 4) = 4', 380, 50, ein='@Multipliziert'),
            f(r'x^2 + x - 6 = 0', 465, 50, ein='@Geordnet'),
            f(r'(x - 2)(x + 3) = 0', 550, 50, ein='@Kandidaten'),
            n('@x = \\fd{2} \\notin ' + DD + '@   und   @x = -3@', 640, 'rot', 44, ein='@ist#4'),
            f(r'\fc{' + LL + r' = \{-3\}}', 730, 54, ein='@enthält')),
         sz('Sachaufgabe',
            'Eine Gruppe teilt eine Rechnung von zweihundertvierzig Franken. Kämen zwei Personen dazu, zahlte jede vier Franken weniger. Mit n Personen zahlt jede zweihundertvierzig durch n. '
            'Die Gleichung: zweihundertvierzig durch n, minus zweihundertvierzig durch n plus zwei, gleich vier. Mit dem Hauptnenner multipliziert und geordnet: '
            'n Quadrat plus zwei n minus hundertzwanzig gleich null. Die Lösungen sind zehn und minus zwölf. Eine Anzahl Personen ist nicht negativ: Es sind zehn Personen.',
            n('Rechnung: 240 Fr.,  @n@ Personen|2 Personen mehr: je 4 Fr. weniger', 240, 'blau', 42, ein=0.4),
            f(r'\dfrac{240}{n} - \dfrac{240}{n + 2} = 4', 375, 50, ein='@Gleichung'), op(r'@\mid \cdot n(n + 2)@', 389, '@Hauptnenner', x=760),
            f(r'240(n + 2) - 240n = 4n(n + 2)', 505, 46, ein='@multipliziert'),
            f(r'n^2 + 2n - 120 = 0', 583, 46, ein='@geordnet+0.5'),
            f(r'(n - 10)(n + 12) = 0', 661, 46, ein='@Lösungen'),
            n('@n = 10@   (@n = -12@ passt nicht zur Frage)', 745, 'gruen', 42, ein='@Anzahl'),
            n('Es sind 10 Personen:  @24 - 20 = 4@  ✓', 815, 'gruen', 42, ein='@Es')),
         MERKE('Zum Mitnehmen: Nenner faktorisieren. Definitionsmenge bestimmen. Mit dem Hauptnenner multiplizieren. Die quadratische Gleichung lösen: Das gibt höchstens zwei Kandidaten. '
               'Jeden mit der Definitionsmenge vergleichen, und in Sachaufgaben mit der Frage.',
               '1. Nenner faktorisieren, @' + DD + '@ bestimmen|2. mit dem Hauptnenner multiplizieren|3. quadratische Gleichung lösen|4. Kandidaten mit @' + DD + '@ vergleichen|'
               'Sachaufgabe: Passt die Lösung zur Frage?', 44),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-bruchquad'
clip('kontrolle-bruchquad', 'Kontrollfragen zu quadratischen Bruchgleichungen',
     'Vier Fragen: jedes Glied mit x multiplizieren, Kandidaten mit der Definitionsmenge vergleichen, der Hauptnenner bei x² − 9 und die Anzahl Lösungen von 5/x = x.',
     ['Bruchgleichung', 'quadratische Gleichung', 'Hauptnenner', 'Kontrollfragen'], [
         sz('Frage 1',
            'Jedes Glied wird mit x multipliziert. x mal x ist x Quadrat, sechs durch x mal x ist sechs, und rechts steht fünf x. '
            'Geordnet: x Quadrat minus fünf x plus sechs gleich null, mit den Lösungen zwei und drei.',
            f(r'x + \dfrac{6}{x} = 5', 260, 52, ein=GEG), op(r'@\mid \cdot x@', 270, '@Jedes'),
            f(r'\fc{x^2 + 6 = 5x}', 400, 54, ein='@rechts'),
            f(r'x^2 - 5x + 6 = 0 \iff (x - 2)(x - 3) = 0', 495, 46, ein='@Geordnet'),
            f(LL + r' = \{2;\ 3\}', 590, 54, ein='@Lösungen')),
         sz('Frage 2',
            'Vergleiche jeden Kandidaten mit den ausgeschlossenen Zahlen. Die Zwei ist ausgeschlossen, sie fällt weg. Minus fünf ist erlaubt. Die Lösungsmenge enthält nur minus fünf.',
            n('Kandidaten:  @2@  und  @-5@', 260, 'blau', 46, ein=GEG),
            n('ausgeschlossen:  @0@  und  @2@', 350, 'blau', 46, ein=GEG),
            n('@\\fd{2}@ fällt weg,  @-5@ bleibt', 460, 'rot', 46, ein='@fällt'),
            f(r'\fc{' + LL + r' = \{-5\}}', 570, 56, ein='@enthält')),
         sz('Frage 3',
            'Faktorisiere zuerst: x Quadrat minus neun ist x minus drei, mal x plus drei. Der erste Nenner steckt schon darin. '
            'Der Hauptnenner ist also x minus drei, mal x plus drei.',
            f(r'\dfrac{1}{x - 3} \qquad \dfrac{5}{\fa{x^2 - 9}}', 260, 50, ein=GEG),
            f(r'\fa{x^2 - 9} = (x - 3)(x + 3)', 410, 54, ein='@Faktorisiere'),
            n('Hauptnenner:  @\\fc{(x - 3)(x + 3)}@', 510, 'gruen', 48, ein='@also')),
         sz('Frage 4',
            'Multipliziere mit x: fünf gleich x Quadrat. Das ist eine Potenzgleichung mit geradem Exponenten und positiver rechter Seite: zwei Lösungen, plus und minus Wurzel fünf. '
            'Beide sind nicht null, liegen also in der Definitionsmenge.',
            f(r'\fa{\dfrac{5}{x}} = x', 260, 52, ein=GEG), op(r'@\mid \cdot x@', 270, '@Multipliziere'),
            f(r'5 = x^2', 400, 54, ein='@gleich'),
            f(r'x = \pm\sqrt{5}', 495, 54, ein='@plus'),
            f(r'\fc{' + LL + r' = \{-\sqrt{5};\ \sqrt{5}\}}', 600, 54, ein='@Beide')),
     ], [
         wahl('Frage 1', 'x + 6/x = 5 wird mit x multipliziert. Was steht dann da?', ['x + 6 = 5x', 'x² + 6 = 5x', 'x² + 6 = 5'], 1,
              {0: 'Auch das erste Glied wird mit x multipliziert.', 2: 'Auch die rechte Seite wird mit x multipliziert.'},
              sprich='x, plus sechs durch x, gleich fünf, wird mit x multipliziert. Was steht dann da?'),
         wahl('Frage 2', 'Die Kandidaten sind 2 und −5. Ausgeschlossen sind 0 und 2. Welche Lösungsmenge?', ['{−5; 2}', '{ }', '{−5}'], 2,
              {0: 'Ist einer der Kandidaten ausgeschlossen?', 1: 'Nur ein Kandidat ist ausgeschlossen.'},
              sprich='Die Kandidaten sind zwei und minus fünf. Ausgeschlossen sind null und zwei. Welche Lösungsmenge hat die Gleichung?'),
         wahl('Frage 3', 'Was ist der Hauptnenner von 1/(x − 3) und 5/(x² − 9)?', ['(x − 3)(x + 3)', '(x − 3)(x² − 9)', 'x² − 9 + x − 3'], 0,
              {1: 'Faktorisiere x² − 9: Steckt x − 3 schon darin?', 2: 'Der Hauptnenner ist ein Produkt, keine Summe.'},
              sprich='Was ist der Hauptnenner von eins durch x minus drei, und fünf durch x Quadrat minus neun?',
              rueck_sprich={1: 'Faktorisiere x Quadrat minus neun: Steckt x minus drei schon darin?'}),
         wahl('Frage 4', 'Wie viele Lösungen hat 5/x = x?', ['keine', 'eine', 'zwei'], 2,
              {0: 'Multipliziere mit x: Welche Gleichung entsteht?', 1: 'Multipliziere mit x. Wie viele Lösungen hat eine solche Gleichung?'},
              sprich='Wie viele Lösungen hat die Gleichung: fünf durch x, gleich x?'),
     ], art='Kontrollclip')

print('richtige Antwort je Frage (Stelle):', RICHTIG)
for name_, r_ in RICHTIG.items():
    assert len(set(r_)) >= 2, ('richtige Antwort immer an derselben Stelle', name_, r_)
if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
