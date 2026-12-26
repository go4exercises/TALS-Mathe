"""Erzeugt die acht Drehbücher des Leitprogramms «Gleichungen: Typ und Strategie» (SP 2.1, 25.12.2026; nach der Prüfung vom 26.12.2026 nachgeführt).

  python3 scripts/lp/gleichungen-strategie/clips.py            # ANKER=1 davor: zeigt, welches Wort jeder Anker trifft

Clips `s2-1-lp-*`, Reihe «Typ und Strategie», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Gerüst (Anker, sz, wahl, klick, clip) aus scripts/lp/terme-strukturen/clips.py übernommen; `graf()` nimmt hier auch
Formelkurven (`kurven`). Aufbau: Rechnung links (x 150), die Umformung rechts neben der Zeile (x 700), ein Bild rechts
(x 1010, y 175, 760 × 760): Koordinatensystem mit beiden Seiten der Gleichung als Kurven, oder ein Schema aus
`figuren` im Fenster 10 × 10 (`"achsen": false`, `"raster": false`).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = linke Seite der Gleichung, die Unbekannte x        \\fa{…}
  2 orange = rechte Seite, die Umformung                         \\fb{…}
  3 grün   = Lösungen                                            \\fc{…}
  4 rot    = Fehler, Scheinlösung, verlorene Lösung              \\fd{…}
  5 Tinte  = neutral (Beschriftung, Bezugslinien)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — Formeln und Notizen links
erscheinen ab 1.0 s (nach der Antwort, das besorgt `sz()`), Lösungsteile im Bild tragen ein eigenes `ein` ≥ 1.0.
Alle Zahlen sind in pruefe_zahlen.py mit python3 nachgerechnet.

Rechner: Belegt ist nur, was die Clips g3-1-ti30x-wertetabelle und g3-3-ti30x-scheitel-tabelle zeigen (`table`,
`f(x)=`, `Start`, `Step`). Tabellenwerte stehen hier als «gerechnet», nie als Rechneranzeige.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's2-1-lp-'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []
ANKERLOG = []      # (Clip, Szene, Anker, getroffenes Wort, Wörter davor) — mit ANKER=1 ausgegeben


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
    ANKERLOG.append((CLIP, szene, a, ' '.join(spr.split()[max(0, i - 3):i]) + ' [' + spr.split()[i] + ']'))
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
            elif k in ('bewegung', 'bahn', 'farbwechsel', 'parameter') and isinstance(v, list):
                for st in v:
                    if isinstance(st, list) and st and isinstance(st[0], str):
                        st[0] = _anker(szene, spr, st[0])
                _aufloesen(v, szene, spr)
            else:
                _aufloesen(v, szene, spr)
    elif isinstance(o, list):
        for v in o:
            _aufloesen(v, szene, spr)


def graf(W, kurven=(), geraden=(), punkte=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=list(kurven), geraden=list(geraden), punkte=list(punkte), pfeile=True, tippbar=True, **W)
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


def n(t, y, farbe='blau', g=44, ein=2.4, x=LX, **kw):
    """`aus=` blendet die Notiz mitten in der Szene aus; `gegeben=True` lässt sie in einer Frage-Szene von Anfang an
    stehen (sie gehört zum Gegebenen der Frage, sz() verschiebt sie nicht hinter die Antwort)."""
    return dict(typ='notiz', text=t, x=x, y=y, groesse=g, farbe=farbe, ein=ein, **kw)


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
            if e.pop('gegeben', False):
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


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, platz=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild). `platz` (0, 1, 2)
    legt ihre Lage fest, wo die Drehung aus dem Fragetext die Plätze zu ungleich verteilt (Prüfung 26.12.2026, N10:
    Platz 1 nur dreimal). Wer `platz` ändert, spricht die ganze Frage neu: Die Tondateien heissen nach der Lage."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt)
    if platz is not None:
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
         'schlagworte': schlag, 'themenbereich': 'Gleichungen · Grundlagen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '2 · Gleichungen, Ungleichungen und Gleichungssysteme',
         'lektion': ['s2-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-25',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Typ und Strategie', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms gleichungen-strategie; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


MERKE = lambda spr, notiz, g=44: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))


# ---------------------------------------------------------------- Bildhelfer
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


def KR(x, y, r, farbe=5, fu=1, **kw):
    return dict(art='kreis', m=[r3(x), r3(y)], r=r, farbe=farbe, fuellung=fu, **kw)


def bild(*figuren, ein=0.2, **kw):
    return graf(W10, figuren=list(figuren), ein=ein, **kw)


def fest(formel, farbe=1, gestrichelt=False, **kw):
    d = dict(formel=formel, farbe=farbe)
    if gestrichelt:
        d['gestrichelt'] = True
        d['dicke'] = 3
    d.update(kw)
    return d


def strahl(y, v0, v1, marken, x0=0.7, x1=9.3, farbe=5, spaet=None, tief=0.62):
    """Zahlenstrahl im Fenster 10 × 10: Werte v0 … v1 auf x0 … x1, Striche mit Zahl an den `marken`.
    `spaet` = {Marke: Anker}: Diese Marken (Strich und Zahl) erscheinen erst dann — eine Marke, die die Lösung nennt,
    steht nicht vor ihrer Herleitung (Prüfung 26.12.2026, M4). `tief`: Abstand der Zahl unter dem Strahl.
    Gibt (Figuren, X) zurück; X(v) rechnet einen Wert in die Bildkoordinate um."""
    X = lambda v: x0 + (v - v0) / (v1 - v0) * (x1 - x0)
    fig = [ST((x0 - 0.3, y), (x1 + 0.3, y), farbe, 3, pfeil=True)]
    for m in marken:
        kw = {'ein': spaet[m]} if spaet and m in spaet else {}
        fig.append(ST((X(m), y - 0.14), (X(m), y + 0.14), farbe, 3, **kw))
        fig.append(TX(X(m), y - tief, str(m).replace('-', '−'), farbe, 30, **kw))
    return fig, X


FOLGE = {'typ': 1, 'kontrolle-typ': 2, 'umkehren': 3, 'kontrolle-umkehren': 4, 'gefahr': 5, 'kontrolle-gefahr': 6,
         'pruefen': 7, 'kontrolle-pruefen': 8}

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiele der Themenseite (Landkarte): √(2x + 1) = 7, 6/(x + 1) = 2, |x − 4| = 9, lg(x + 3) = 2. Das Paar x² = 4 und
# 2^x = 4 ist der Startwert der Simulation 1 (Themenseite: x⁴ = 81 gegen 4^x = 81, hier kleinere Zahlen fürs Bild).
CLIP = 'typ'
WT = dict(xbereich=[-4, 4], ybereich=[-2, 6])
# Schema «Tausch»: zwei Plätze (Basis unten links, Exponent oben rechts); x und 2 tauschen die Plätze.
PB, PE = (3.3, 4.6), (4.75, 6.25)
clip('typ', 'Wo steht die Unbekannte? Typ und Methode',
     'Die Stelle der Unbekannten verrät den Typ einer Gleichung und damit die Methode: Basis, Exponent, Radikand, Nenner, '
     'Betrag, Logarithmus. Gezeigt am Paar x² = 4 und 2^x = 4, an zwei Fallen und am Bild der beiden Seiten.',
     ['Gleichungstyp', 'Potenzgleichung', 'Exponentialgleichung', 'Wurzelgleichung', 'rationale Gleichung', 'Betragsgleichung'], [
         sz('Tausch',
            'Zwei Gleichungen aus denselben Zeichen: x hoch zwei gleich vier, und zwei hoch x gleich vier. Nur die Stelle von x ist anders. '
            'Steht x in der Basis, ist es eine Potenzgleichung: Du ziehst die Wurzel und erhältst hier zwei Lösungen, zwei und minus zwei. '
            'Wandert x in den Exponenten, entsteht eine Exponentialgleichung: Vier ist zwei hoch zwei, also ist x gleich zwei. '
            'Mehr Lösungen gibt es nicht.',
            f(r'\fa{x}^2 = 4', 230, 56, ein='@hoch'),
            n('@x@ in der Basis: Potenzgleichung', 315, 'blau', 42, ein='@Basis'),
            f(r'\fc{\mathbb{L} = \{-2;\ 2\}}', 390, 52, ein='@erhältst+1.3'),
            f(r'2^{\fa{x}} = 4', 520, 56, ein='@Wandert+0.8'),
            n('@x@ im Exponenten: Exponentialgleichung', 605, 'blau', 42, ein='@entsteht'),
            f(r'2^x = 2^2 \;\Rightarrow\; \fc{\mathbb{L} = \{2\}}', 680, 52, ein='@also'),
            bild(RE(PB[0] - 0.75, PB[1] - 0.85, PB[0] + 0.75, PB[1] + 0.85, 5, 0.05),
                 RE(PE[0] - 0.6, PE[1] - 0.7, PE[0] + 0.6, PE[1] + 0.7, 5, 0.05),
                 TX(PB[0], PB[1] - 1.45, 'Basis', 5, 30), TX(PE[0], PE[1] + 0.95, 'Exponent', 5, 30),
                 TX(PB[0], PB[1] - 0.3, 'x', 1, 84, True,
                    bewegung=[['@Wandert', {}], ['@Wandert+1.4', {'bei': [PE[0], PE[1] - 0.3]}]]),
                 TX(PE[0], PE[1] - 0.3, '2', 5, 84,
                    bewegung=[['@Wandert', {}], ['@Wandert+1.4', {'bei': [PB[0], PB[1] - 0.3]}]]),
                 TX(6.9, PB[1] - 0.3, '= 4', 2, 84),
                 ein=0.2)),
         sz('Stellen',
            'Die Frage «Wo steht x?» verrät den Typ, und der Typ nennt die Methode. Unter der Wurzel: eine Wurzelgleichung. Du quadrierst und machst die Probe. '
            'Im Nenner: eine rationale Gleichung. Zuerst die Definitionsmenge, dann mit dem Nenner multiplizieren. '
            'Zwischen Betragsstrichen: eine Betragsgleichung mit zwei Fällen. '
            'Im Logarithmus: eine Logarithmusgleichung. Du schreibst sie als Potenz.',
            n('Wo steht @x@?  Stelle → Typ → Methode', 760, 'blau', 44, ein='@Frage'),
            f(r'\sqrt{2\fa{x} + 1} = 7', 220, 50, ein='@Unter'),
            n('Wurzelgleichung: quadrieren, Probe', 217, 'orange', 40, ein='@Wurzelgleichung', x=760),
            f(r'\dfrac{6}{\fa{x} + 1} = 2', 335, 50, ein='@Nenner'),
            n('rationale Gleichung: @\\mathbb{D}@, mal Nenner', 342, 'orange', 40, ein='@rationale', x=760),
            f(r'|\fa{x} - 4| = 9', 510, 50, ein='@Zwischen'),
            n('Betragsgleichung: zwei Fälle', 507, 'orange', 40, ein='@Betragsgleichung', x=760),
            f(r'\lg(\fa{x} + 3) = 2', 635, 50, ein='@Logarithmus'),
            n('Logarithmusgleichung: als Potenz schreiben', 632, 'orange', 40, ein='@Logarithmusgleichung', x=760)),
         sz('Fallen',
            'Zwei Fallen. Erstens: Ein Bruchstrich allein macht keine rationale Gleichung. Hier steht im Nenner nur die Zahl vier, kein x: '
            'Die Gleichung ist linear. Zweitens: Steht links ein Produkt und rechts null, ist das die Produktform. '
            'Dann muss ein Faktor null sein: der Satz vom Nullprodukt.',
            f(r'\dfrac{\fa{x} + 1}{4} = 3', 250, 52, ein='@Erstens'),
            n('im Nenner kein @x@: linear', 400, 'rot', 42, ein='@linear-0.6'),
            f(r'\fa{x}\,(\fa{x} - 3)(\fa{x} + 2) = 0', 500, 52, ein='@Zweitens'),
            n('Produkt gleich null: Satz vom Nullprodukt', 590, 'blau', 42, ein='@Faktor')),
         sz('Im Bild',
            'In der Simulation siehst du beide Seiten als Kurven. Links x Quadrat, rechts die Vier: Die Parabel trifft die Waagrechte zweimal. '
            'Jeder Schnittpunkt gehört zu einer Lösung. Dann der Tausch: Die Kurve zwei hoch x trifft die Waagrechte nur einmal.',
            f(r'\fa{x^2} = \fb{4}', 260, 56, ein='@Links'),
            n('zwei Schnittpunkte, zwei Lösungen', 350, 'gruen', 42, ein='@zweimal'),
            f(r'\fa{2^x} = \fb{4}', 500, 56, ein='@Tausch'),
            n('ein Schnittpunkt, eine Lösung', 590, 'gruen', 42, ein='@einmal'),
            graf(WT, [fest('x**2', 1, aus='@Tausch'), fest('4', 2), fest('2**x', 1, ein='@Tausch')],
                 punkte=[pt(-2, 4, 3, '(−2 | 4)', [-2.1, 4.75], 'end', ein='@zweimal', aus='@Tausch'),
                         pt(2, 4, 3, '(2 | 4)', [2.15, 3.3], 'start', ein='@zweimal')], ein=0.3)),
         MERKE('Zum Mitnehmen: Frag zuerst, wo x steht. Basis, Exponent, Radikand, Nenner, Betrag oder Logarithmus: '
               'Die Stelle verrät den Typ, und der Typ nennt die Methode.',
               'Wo steht @x@?|Basis · Exponent · Radikand · Nenner · Betrag · Logarithmus|Stelle → Typ → Methode', 44),
         jetzt_du('Bau sieben Gleichungen|in der Simulation unter dem Clip.', 'Jetzt du: Bau die Gleichungen in der Simulation unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-typ'
WK1 = dict(xbereich=[-4, 6], ybereich=[-2, 6])
clip('kontrolle-typ', 'Kontrollfragen: Typ und Methode',
     'Fünf Fragen: Exponential- oder Potenzgleichung, die passende Methode, Lösungen am Bild zählen, die Definitionsmenge '
     'zuerst und ein Bruch, der keine rationale Gleichung macht.',
     ['Gleichungstyp', 'Methode', 'Definitionsmenge', 'Kontrollfragen'], [
         sz('Frage 1',
            'x steht im Exponenten: Das ist eine Exponentialgleichung. Hundertfünfundzwanzig ist fünf hoch drei, also ist x gleich drei.',
            f(r'5^{\fa{x}} = 125', 270, 56, ein=1.0),
            n('@x@ im Exponenten: Exponentialgleichung', 370, 'blau', 44, ein='@Exponentialgleichung'),
            f(r'5^x = 5^3 \;\Rightarrow\; \fc{x = 3}', 480, 56, ein='@also')),
         sz('Frage 2',
            'x steht in der Basis: Das ist eine Potenzgleichung. Die Umkehrung ist die fünfte Wurzel. Zwei hoch fünf ist zweiunddreissig, also ist x gleich zwei. '
            'Der Exponent ist ungerade: Es bleibt bei dieser einen Lösung.',
            f(r'\fa{x}^5 = 32', 270, 56, ein=1.0),
            n('@x@ in der Basis: Potenzgleichung', 370, 'blau', 44, ein='@Potenzgleichung'),
            f(r'x = \sqrt[5]{32} = \fc{2}', 480, 56, ein='@also')),
         sz('Frage 3',
            'Die blaue Kurve gehört zur linken Seite, die orange Waagrechte zur rechten. Sie schneiden sich zweimal: bei minus zwei und bei vier. '
            'Die Betragsgleichung hat zwei Lösungen.',
            f(r'\fa{|x - 1|} = \fb{3}', 270, 56, ein=1.0),
            # Das Bild zählt die Lösungen und zeigt, wo sie etwa liegen; bestätigt werden sie durch Einsetzen (ohne Ton).
            f(r'|{-2} - 1| = 3\ \fc{\checkmark} \qquad |4 - 1| = 3\ \fc{\checkmark}', 390, 46, ein='@bei#2+0.9'),
            f(r'\fc{\mathbb{L} = \{-2;\ 4\}}', 500, 56, ein='@Betragsgleichung'),
            graf(WK1, [fest('abs(x-1)', 1), fest('3', 2)],
                 punkte=[pt(-2, 3, 3, '(−2 | 3)', [-2.3, 2.3], 'end', ein='@zweimal'), pt(4, 3, 3, '(4 | 3)', [4.3, 2.3], 'start', ein='@zweimal')],
                 ein=0.05)),
         sz('Frage 4',
            'x steht im Nenner: eine rationale Gleichung. Der Nenner x minus zwei darf nicht null werden. '
            'Darum zuerst die Definitionsmenge: alle reellen Zahlen ohne die Zwei.',
            f(r'\dfrac{9}{\fa{x} - 2} = 3', 280, 54, ein=1.0),
            f(r'x - 2 \neq 0', 450, 54, ein='@darf'),
            f(r'\fc{\mathbb{D} = \mathbb{R} \setminus \{2\}}', 550, 54, ein='@alle')),
         sz('Frage 5',
            'Im Nenner steht nur die Zahl sieben, kein x. Die Gleichung ist linear: mal sieben, dann minus vier. x ist zehn.',
            f(r'\dfrac{\fa{x} + 4}{7} = 2', 280, 54, ein=1.0),
            op(r'@\mid \cdot 7@', 290, '@mal'),
            f(r'x + 4 = 14', 450, 54, ein='@mal+0.5'),
            op(r'@\mid -4@', 450, '@dann'),
            f(r'\fc{x = 10}', 550, 54, ein='@dann+0.9')),
     ], [
         wahl('Frage 1', 'Welcher Typ ist 5ˣ = 125?', ['Exponentialgleichung', 'Potenzgleichung', 'Wurzelgleichung'], 0,
              {0: 'Ja.', 1: 'Dort stünde x in der Basis. Und hier?',
               2: 'Dort stünde x unter einer Wurzel. Und hier?'},
              sprich='Welcher Typ ist fünf hoch x gleich hundertfünfundzwanzig?'),
         wahl('Frage 2', 'x⁵ = 32: Welche Methode passt?', ['5. Wurzel ziehen', 'durch 5 teilen', 'quadrieren'], 0,
              {0: 'Ja.', 1: 'Die 5 ist ein Exponent, kein Faktor.',
               2: 'Quadrieren hebt eine Quadratwurzel auf.'},
              sprich='x hoch fünf gleich zweiunddreissig: Welche Methode passt?',
              rueck_sprich={1: 'Die Fünf ist ein Exponent, kein Faktor.'}, platz=0),
         wahl('Frage 3', 'Im Bild: |x − 1| (blau) und 3 (orange). Wie viele Lösungen hat |x − 1| = 3?', ['zwei', 'eine', 'keine'], 0,
              {0: 'Ja.', 1: 'Zähl die Schnittpunkte von Kurve und Waagrechter.', 2: 'Zähl die Schnittpunkte von Kurve und Waagrechter.'},
              sprich='Im Bild siehst du blau den Betrag von x minus eins und orange die Drei. Wie viele Lösungen hat die Gleichung Betrag von x minus eins gleich drei?'),
         wahl('Frage 4', '9/(x − 2) = 3: Was notierst du zuerst?', ['𝔻 = ℝ ohne 2', '𝔻 = ℝ ohne 9', 'die Probe'], 0,
              {0: 'Ja.', 1: 'Die 9 steht im Zähler. Welcher Term darf nicht null werden?',
               2: 'Die Probe kommt am Schluss. Was verlangt ein x im Nenner am Anfang?'},
              sprich='Neun durch, x minus zwei, gleich drei: Was notierst du zuerst?',
              rueck_sprich={1: 'Die Neun steht im Zähler. Welcher Term darf nicht null werden?',
                            2: 'Die Probe kommt am Schluss. Was verlangt ein x im Nenner am Anfang?'}),
         wahl('Frage 5', 'Der Typ von (x + 4)/7 = 2?', ['linear', 'rational', 'Potenzgleichung'], 0,
              {0: 'Ja.', 1: 'Rational heisst: x steht im Nenner. Was steht hier im Nenner?',
               2: 'Bei einer Potenzgleichung steht x in der Basis einer Potenz. Siehst du eine?'},
              sprich='Welchen Typ hat die Gleichung: x plus vier, geteilt durch sieben, gleich zwei?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Beispiele der Themenseite (Landkarte): x⁴ = 81, |x − 4| = 9, lg(x + 3) = 2, x(x − 3)(x + 2) = 0. Die Schichten-Gleichung
# 3 · 2^x + 1 = 25 ist eigen (Themenseite Beispiel 3: 5 · 2^x = 80, eine Schicht weniger).
CLIP = 'umkehren'
# Ohne die Achsenzahl −27: Die orange Waagrechte y = −27 striche sie durch; der Punkt (−3 | −27) nennt den Wert.
WP = dict(xbereich=[-4, 4], ybereich=[-45, 120], yteilung=[[27, '27'], [54, '54'], [81, '81'], [108, '108']])
ZS, ZX = strahl(4.2, -8, 16, [-5, 0, 4, 13], spaet={-5: '@Lösungen', 13: '@Lösungen'})
clip('umkehren', 'Umkehren, Schicht um Schicht',
     'Um die Unbekannte liegen Schichten; abgetragen wird von aussen nach innen, jede mit ihrer Umkehrung. Dazu, was jeder Typ '
     'verlangt: zwei Lösungen bei geradem Exponenten, zwei Fälle beim Betrag, der Logarithmus als Potenz, das Nullprodukt.',
     ['Umkehroperation', 'Potenzgleichung', 'Exponentialgleichung', 'Betragsgleichung', 'Logarithmusgleichung', 'Nullprodukt'], [
         sz('Schichten',
            'Drei mal zwei hoch x, plus eins, gleich fünfundzwanzig. Um x liegen drei Schichten: hoch, mal drei, plus eins. '
            'Abgetragen wird von aussen nach innen, jede Schicht mit ihrer Umkehrung. Minus eins: Es bleibt vierundzwanzig. '
            'Durch drei: Es bleibt acht. Jetzt steht der Typ rein da: zwei hoch x gleich acht. Acht ist zwei hoch drei, also ist x gleich drei.',
            f(r'3 \cdot 2^{\fa{x}} + 1 = 25', 240, 54, ein='@plus'),
            op(r'@\mid -1@', 240, '@Minus'),
            f(r'3 \cdot 2^{\fa{x}} = 24', 345, 54, ein='@Minus+0.9'),
            op(r'@\mid :3@', 345, '@Durch'),
            f(r'2^{\fa{x}} = 8', 450, 54, ein='@Durch+0.9'),
            f(r'2^x = 2^3 \;\Rightarrow\; \fc{x = 3}', 590, 54, ein='@also'),
            bild(RE(1.0, 3.0, 7.7, 7.3, 2, 0.10, aus='@Minus+0.9'), TX(6.9, 4.75, '+ 1', 2, 54, aus='@Minus+0.9'),
                 RE(1.5, 3.45, 6.0, 6.85, 2, 0.14, aus='@Durch+0.9'), TX(2.2, 4.75, '3 ·', 2, 54, aus='@Durch+0.9'),
                 RE(3.0, 3.9, 5.6, 6.4, 5, 0.08), TX(3.6, 4.45, '2', 5, 64),
                 RE(4.2, 4.95, 5.25, 6.0, 1, 0.3), TX(4.725, 5.22, 'x', 1, 54, True),
                 TX(8.75, 4.75, '= 25', 5, 54, aus='@Minus+0.9'),
                 TX(8.75, 4.75, '= 24', 5, 54, ein='@Minus+0.9', aus='@Durch+0.9'),
                 TX(8.75, 4.75, '= 8', 5, 54, ein='@Durch+0.9'),
                 TX(4.3, 8.1, 'von aussen nach innen', 5, 34, ein='@Abgetragen'),
                 ein=0.2)),
         sz('Gerade oder ungerade',
            'Potenzgleichung: x hoch vier gleich einundachtzig. Die vierte Wurzel aus einundachtzig ist drei. '
            'Aber auch minus drei, hoch vier gerechnet, gibt einundachtzig: zwei Lösungen. '
            'Sinkt die rechte Seite unter null, trifft die Waagrechte die Kurve nicht mehr: keine Lösung. '
            'Bei ungeradem Exponenten ist das anders: x hoch drei gleich minus siebenundzwanzig hat genau eine Lösung, minus drei.',
            f(r'\fa{x^4} = \fb{81}', 240, 54, ein='@hoch'),
            f(r'\fc{\mathbb{L} = \{-3;\ 3\}}', 335, 54, ein='@Lösungen'),
            n('rechte Seite negativ: keine Lösung', 440, 'rot', 42, ein='@Sinkt+1.7'),
            f(r'\fa{x^3} = \fb{-27}', 570, 54, ein='@anders+0.5'),
            f(r'\fc{\mathbb{L} = \{-3\}}', 665, 54, ein='@genau'),
            graf(WP, [fest('x**4', 1, aus='@ungeradem'), fest('x**3', 1, ein='@ungeradem')],
                 geraden=[{'bewegung': [[0, 0, 81], ['@Sinkt', 0, 81], ['@Sinkt+2.2', 0, -27]], 'farbe': 2,
                           'schnitte': {'kurve': 0, 'farbe': 3, 'beschriftung': False}, 'aus': '@ungeradem'},
                          dict(m=0, q=-27, farbe=2, ein='@ungeradem')],
                 punkte=[pt(-3, -27, 3, '(−3 | −27)', [-2.7, -38], 'start', ein='@genau')], ein=0.3)),
         sz('Betrag',
            'Betragsgleichung: Betrag von x minus vier gleich neun. Dieser Betrag ist der Abstand zwischen x und vier. '
            'Der Abstand ist neun, wenn x minus vier gleich neun ist oder gleich minus neun. Zwei Fälle, zwei Lösungen: dreizehn und minus fünf.',
            f(r'|\fa{x} - 4| = 9', 240, 54, ein='@Betrag#2'),
            f(r'x - 4 = 9 \quad\text{oder}\quad x - 4 = -9', 370, 48, ein='@wenn'),
            f(r'\fc{\mathbb{L} = \{-5;\ 13\}}', 500, 54, ein='@Lösungen'),
            bild(*ZS, KR(ZX(4), 4.2, 0.13, 1),
                 ST((ZX(4), 5.0), (ZX(4), 5.0), 2, 7, ein='@Abstand#2', bewegung=[['@Abstand#2', {}], ['@Abstand#2+1.2', {'bis': [r3(ZX(13)), 5.0]}]]),
                 ST((ZX(4), 5.0), (ZX(4), 5.0), 2, 7, ein='@Abstand#2', bewegung=[['@Abstand#2', {}], ['@Abstand#2+1.2', {'bis': [r3(ZX(-5)), 5.0]}]]),
                 TX(ZX(8.5), 5.3, '9', 2, 36, ein='@Abstand#2+1.2'), TX(ZX(-0.5), 5.3, '9', 2, 36, ein='@Abstand#2+1.2'),
                 KR(ZX(13), 4.2, 0.15, 3, ein='@Lösungen'), KR(ZX(-5), 4.2, 0.15, 3, ein='@Lösungen'),
                 ein='@Abstand-0.3')),
         sz('Logarithmus und Nullprodukt',
            'Logarithmusgleichung: Zehnerlogarithmus von x plus drei gleich zwei. Der Logarithmus ist der gesuchte Exponent, '
            'also ist x plus drei gleich zehn hoch zwei. x ist siebenundneunzig. '
            'Und die Produktform: Ein Produkt ist null, wenn ein Faktor null ist. Jeder Faktor liefert eine Lösung: null, drei und minus zwei.',
            f(r'\lg(\fa{x} + 3) = 2', 230, 52, ein='@Zehnerlogarithmus'),
            f(r'x + 3 = 10^2 = 100', 320, 52, ein='@also'),
            f(r'\fc{x = 97}', 410, 52, ein='@ist#3'),
            f(r'\fa{x}\,(\fa{x} - 3)(\fa{x} + 2) = 0', 550, 52, ein='@Produktform'),
            f(r'\fc{\mathbb{L} = \{-2;\ 0;\ 3\}}', 640, 52, ein='@liefert+1.4')),
         MERKE('Zum Mitnehmen: Schicht um Schicht von aussen nach innen, jede mit ihrer Umkehrung. '
               'Gerader Exponent und positive rechte Seite: zwei Lösungen. Betrag gleich einer positiven Zahl: zwei Fälle. Produkt gleich null: jeder Faktor einzeln.',
               'von aussen nach innen, jede Schicht mit ihrer Umkehrung|gerader Exponent, rechte Seite positiv: zwei Lösungen|'
               '@|A| = c@ mit @c \\gt 0@: zwei Fälle|Produkt @= 0@: jeder Faktor einzeln', 42),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-umkehren'
ZS2, ZX2 = strahl(4.2, -10, 6, [-8, -2, 0, 4])
clip('kontrolle-umkehren', 'Kontrollfragen: Umkehren',
     'Fünf Fragen: gerader Exponent, die äusserste Schicht zuerst, zwei Fälle beim Betrag, der Logarithmus als Potenz und das Nullprodukt.',
     ['Umkehroperation', 'Potenzgleichung', 'Betragsgleichung', 'Nullprodukt', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Exponent sechs ist gerade, die rechte Seite positiv. Zwei hoch sechs ist vierundsechzig, und minus zwei, hoch sechs gerechnet, auch. '
            'Die Gleichung hat zwei Lösungen.',
            f(r'\fa{x}^6 = 64', 270, 56, ein=1.0),
            f(r'2^6 = 64', 380, 52, ein='@hoch'),
            f(r'(-2)^6 = 64', 380, 52, ein='@hoch#2', x=LX + 330),
            f(r'\fc{\mathbb{L} = \{-2;\ 2\}}', 490, 56, ein='@Gleichung')),
         sz('Frage 2',
            'Die äusserste Schicht ist hoch drei. Sie kommt zuerst weg: mit der dritten Wurzel. Zwei x minus eins gleich drei. '
            'Dann plus eins und durch zwei: x gleich zwei.',
            f(r'(2\fa{x} - 1)^3 = 27', 260, 54, ein=1.0),
            op(r'@\mid@ 3. Wurzel', 260, '@Wurzel'),
            f(r'2\fa{x} - 1 = 3', 365, 54, ein='@Wurzel+0.9'),
            op(r'@\mid +1@', 365, '@Dann'),
            f(r'2\fa{x} = 4', 470, 54, ein='@Dann+0.8'),
            op(r'@\mid :2@', 470, '@durch'),
            f(r'\fc{x = 2}', 575, 54, ein='@durch+0.8')),
         sz('Frage 3',
            'Der Betrag ist sechs, wenn x plus zwei gleich sechs ist oder gleich minus sechs. Das gibt x gleich vier und x gleich minus acht. '
            'Beide liegen sechs Einheiten von minus zwei entfernt.',
            f(r'|\fa{x} + 2| = 6', 260, 54, ein=1.0),
            f(r'x + 2 = 6 \quad\text{oder}\quad x + 2 = -6', 380, 48, ein='@wenn'),
            f(r'\fc{\mathbb{L} = \{-8;\ 4\}}', 500, 54, ein='@gibt+0.6'),
            bild(*ZS2, KR(ZX2(-2), 4.2, 0.13, 1),
                 ST((ZX2(-2), 5.0), (ZX2(-2), 5.0), 2, 7, bewegung=[['@Beide', {}], ['@Beide+1.2', {'bis': [r3(ZX2(4)), 5.0]}]]),
                 ST((ZX2(-2), 5.0), (ZX2(-2), 5.0), 2, 7, bewegung=[['@Beide', {}], ['@Beide+1.2', {'bis': [r3(ZX2(-8)), 5.0]}]]),
                 TX(ZX2(1), 5.3, '6', 2, 36, ein='@Beide+1.2'), TX(ZX2(-5), 5.3, '6', 2, 36, ein='@Beide+1.2'),
                 KR(ZX2(4), 4.2, 0.15, 3, ein='@gibt+0.6'), KR(ZX2(-8), 4.2, 0.15, 3, ein='@gibt+0.6'),
                 ein='@gibt-0.4')),
         sz('Frage 4',
            'Der Zehnerlogarithmus ist der Exponent zur Basis zehn. Zehn hoch drei ist tausend, also ist x gleich tausend.',
            f(r'\lg(\fa{x}) = 3', 270, 56, ein=1.0),
            f(r'x = 10^3', 380, 56, ein='@hoch'),
            f(r'\fc{x = 1000}', 490, 56, ein='@also')),
         sz('Frage 5',
            'Ein Produkt ist null, wenn ein Faktor null ist. x minus fünf gleich null gibt fünf. Zwei x plus vier gleich null gibt minus zwei.',
            f(r'(\fa{x} - 5)(2\fa{x} + 4) = 0', 260, 54, ein=1.0),
            f(r'x - 5 = 0 \;\Rightarrow\; x = 5', 370, 50, ein='@gibt'),
            f(r'2x + 4 = 0 \;\Rightarrow\; x = -2', 460, 50, ein='@gibt#2'),
            f(r'\fc{\mathbb{L} = \{-2;\ 5\}}', 570, 54, ein='@gibt#2+0.4')),
     ], [
         wahl('Frage 1', 'x⁶ = 64: Wie viele Lösungen?', ['zwei', 'eine', 'sechs'], 0,
              {0: 'Ja.', 1: 'Der Exponent ist gerade. Was gibt (−2)⁶?', 2: 'Der Exponent zählt nicht die Lösungen. Welche Zahlen geben hoch 6 genau 64?'},
              sprich='x hoch sechs gleich vierundsechzig: Wie viele Lösungen hat die Gleichung?',
              rueck_sprich={1: 'Der Exponent ist gerade. Was gibt minus zwei, hoch sechs gerechnet?',
                            2: 'Der Exponent zählt nicht die Lösungen. Welche Zahlen geben hoch sechs genau vierundsechzig?'}),
         wahl('Frage 2', '(2x − 1)³ = 27: Welcher Schritt zuerst?', ['3. Wurzel ziehen', 'beidseitig + 1', 'beidseitig : 2'], 0,
              {0: 'Ja.', 1: 'Die −1 steht innen. Was liegt aussen?', 2: 'Die 2 steht innen. Was liegt aussen?'},
              sprich='Klammer, zwei x minus eins, hoch drei, gleich siebenundzwanzig: Welcher Schritt kommt zuerst?',
              rueck_sprich={1: 'Die minus eins steht innen. Was liegt aussen?', 2: 'Die Zwei steht innen. Was liegt aussen?'}),
         wahl('Frage 3', '|x + 2| = 6: Welche Lösungsmenge?', ['{−8; 4}', '{4}', '{−4; 8}'], 0,
              {0: 'Ja.', 1: 'Das ist erst ein Fall. Welche zweite Zahl hat den Betrag 6?', 2: 'Setz 8 ein: Was gibt |8 + 2|?'},
              sprich='Betrag von x plus zwei gleich sechs: Welche Lösungsmenge?',
              rueck_sprich={1: 'Das ist erst ein Fall. Welche zweite Zahl hat den Betrag sechs?', 2: 'Setz acht ein: Was gibt der Betrag von acht plus zwei?'}),
         wahl('Frage 4', 'lg(x) = 3: Wie gross ist x?', ['1000', '30', '3¹⁰'], 0,
              {0: 'Ja.', 1: 'Der Logarithmus ist ein Exponent, kein Faktor. Zu welcher Basis gehört lg?', 2: 'Basis und Exponent sind vertauscht. Zu welcher Basis gehört lg?'},
              sprich='Zehnerlogarithmus von x gleich drei: Wie gross ist x?',
              rueck_sprich={1: 'Der Logarithmus ist ein Exponent, kein Faktor. Zu welcher Basis gehört der Zehnerlogarithmus?',
                            2: 'Basis und Exponent sind vertauscht. Zu welcher Basis gehört der Zehnerlogarithmus?'}),
         wahl('Frage 5', '(x − 5)(2x + 4) = 0: Welche Lösungsmenge?', ['{−2; 5}', '{−5; 2}', '{5}'], 0,
              {0: 'Ja.', 1: 'Setz 2 ein: Wird ein Faktor null?', 2: 'Auch der zweite Faktor kann null werden. Für welches x?'},
              sprich='Klammer, x minus fünf, mal, Klammer, zwei x plus vier, gleich null: Welche Lösungsmenge?',
              rueck_sprich={1: 'Setz zwei ein: Wird ein Faktor null?', 2: 'Auch der zweite Faktor kann null werden. Für welches x?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Beispiel der Themenseite: √x = x − 2 mit den Kandidaten 1 und 4 (Animation «Scheinlösungs-Grafik»). Neu hier: der
# gespiegelte Ast −√x und die verschobene Gerade (Startwert der Simulation 3: b = 2). x² = 3x ist eigen
# (Themenseite A7: x² = 4x).
CLIP = 'gefahr'
WG = dict(xbereich=[-1, 7], ybereich=[-3, 4])
WD = dict(xbereich=[-2, 5], ybereich=[-2, 12])
DS1, DX = strahl(7.6, 0, 6, [3], tief=0.8)
DS1 = [DS1[0], DS1[2]]      # ohne den Strich bei 3: Er stünde als Kreuz im hohlen Kreis
DS2, _ = strahl(5.0, 0, 6, [3], tief=0.8)
DS3, _ = strahl(2.4, 0, 6, [3], tief=0.8)
clip('gefahr', 'Gefährliche Umformungen: Scheinlösung und verlorene Lösung',
     'Quadrieren und Multiplizieren mit einem Term können Scheinlösungen bringen, Dividieren durch einen Term kann eine Lösung '
     'kosten. Gezeigt an √x = x − 2 mit dem gespiegelten Ast, an der Definitionsmenge und an x² = 3x.',
     ['Scheinlösung', 'Äquivalenzumformung', 'quadrieren', 'Definitionsmenge', 'Probe', 'Nullprodukt'], [
         sz('Quadrieren',
            'Wurzel x gleich x minus zwei. Quadriert steht da: x gleich, Klammer, x minus zwei, im Quadrat. '
            'Geordnet und faktorisiert ergeben sich die Kandidaten eins und vier. Die Probe in der Ausgangsgleichung: '
            'Bei vier treffen sich Kurve und Gerade. Bei eins liegt die Kurve bei eins, die Gerade bei minus eins: eine Scheinlösung.',
            f(r'\fa{\sqrt{x}} = \fb{x - 2}', 230, 52, ein='@Wurzel'),
            op(r'quadrieren', 230, '@Quadriert'),
            f(r'x = (x - 2)^2', 320, 52, ein='@Quadriert+0.8'),
            f(r'x^2 - 5x + 4 = 0', 410, 52, ein='@Geordnet'),
            f(r'(x - 1)(x - 4) = 0', 500, 52, ein='@faktorisiert'),
            n('@x = 4@:  @2 = 2@ ✓', 600, 'gruen', 44, ein='@treffen'),
            n('@x = 1@:  @1 \\neq -1@  Scheinlösung', 670, 'rot', 44, ein='@Scheinlösung-0.8'),
            graf(WG, [fest('sqrt(x)', 1), fest('x-2', 2)],
                 punkte=[pt(4, 2, 3, '(4 | 2)', [4.1, 2.75], 'end', ein='@treffen'),
                         pt(1, 1, 4, None, ein='@liegt'), pt(1, -1, 4, None, ein='@liegt')],
                 strecken=[dict(von=[1, 1], bis=[1, -1], farbe=4, gestrichelt=True, ein='@liegt')], ein=0.3)),
         sz('Woher',
            'Woher kommt sie? Quadriert geben eins und minus eins dasselbe. Die quadrierte Gleichung gilt darum auch dort, '
            'wo die Gerade den gespiegelten Ast trifft, minus Wurzel x. Schieb die Gerade nach links: '
            'Jetzt liegen beide Schnittpunkte auf dem oberen Ast, und beide Kandidaten sind echt. '
            'Quadrieren kann eine Scheinlösung bringen, muss aber nicht. Darum entscheidet die Probe.',
            f(r'1^2 = (-1)^2', 250, 52, ein='@dasselbe-0.8'),
            n('gestrichelt: @-\\sqrt{x}@, der gespiegelte Ast', 350, 'blau', 42, ein='@gespiegelten'),
            n('unten getroffen: Scheinlösung', 430, 'rot', 42, ein='@gespiegelten+1.6'),
            f(r'\fa{\sqrt{x}} = \fb{x}', 540, 52, ein='@Jetzt'),
            n('Kandidaten @0@ und @1@: beide echt', 630, 'gruen', 42, ein='@beide#2'),
            graf(WG, [fest('sqrt(x)', 1), fest('-sqrt(x)', 1, True, ein='@gespiegelten')],
                 geraden=[{'bewegung': [[0, 1, -2], ['@Schieb', 1, -2], ['@Schieb+2.4', 1, 0]], 'farbe': 2,
                           'schnitte': {'kurve': 1, 'farbe': 4, 'beschriftung': False}, 'ein': '@gespiegelten'},
                          {'bewegung': [[0, 1, -2], ['@Schieb', 1, -2], ['@Schieb+2.4', 1, 0]], 'farbe': 2,
                           'schnitte': {'kurve': 0, 'farbe': 3, 'beschriftung': False}}],
                 ein=0.05)),
         sz('Definitionsmenge',
            'Die zweite Gefahr kennst du aus dem Grundlagenfach: Wer mit einem Nenner multipliziert, kann eine Zahl einschleppen, '
            'für die der Nenner null ist. Darum steht die Definitionsmenge am Anfang. Drei Bedingungen gehören dazu: '
            'Ein Nenner ist nicht null. Ein Radikand ist nicht negativ. Das Argument eines Logarithmus ist positiv.',
            # Die ersten drei Sätze stehen nicht vor leerer Bühne (Prüfung 26.12.2026, M3); die Notizen weichen dem Bild.
            n('Zweite Gefahr: mit einem Term multiplizieren', 230, 'orange', 44, ein=0.4, aus='@Drei-0.4'),
            n('mal Nenner: Scheinlösung möglich', 330, 'rot', 44, ein='@Nenner', aus='@Drei-0.4'),
            n('darum zuerst: @\\mathbb{D}@ notieren', 430, 'blau', 44, ein='@Darum', aus='@Drei-0.4'),
            f(r'\dfrac{5}{x - 3}', 300, 46, ein='@Nenner#3'),
            f(r'\sqrt{x - 3}', 525, 46, ein='@Radikand'),
            f(r'\lg(x - 3)', 722, 46, ein='@Argument'),
            # x ≠ 3: hohler Kreis, die grüne Linie setzt an ihm aus (gefüllt hiesse «gehört dazu»).
            bild(*DS1, ST((0.5, 7.6), (DX(3) - 0.2, 7.6), 3, 7, ein='@Nenner#3+0.4'), ST((DX(3) + 0.2, 7.6), (9.5, 7.6), 3, 7, ein='@Nenner#3+0.4'),
                 KR(DX(3), 7.6, 0.2, 4, 0, ein='@Nenner#3+0.4'),
                 TX(7.2, 8.35, 'x ≠ 3', 3, 40, ein='@Nenner#3+0.4'),
                 *DS2, ST((DX(3), 5.0), (9.5, 5.0), 3, 7, ein='@Radikand+0.4'), TX(DX(3) - 0.02, 4.78, '[', 2, 64, ein='@Radikand+0.4'),
                 TX(7.2, 5.75, 'x ≥ 3', 3, 40, ein='@Radikand+0.4'),
                 *DS3, ST((DX(3), 2.4), (9.5, 2.4), 3, 7, ein='@Argument+0.4'), TX(DX(3) - 0.02, 2.18, ']', 2, 64, ein='@Argument+0.4'),
                 TX(7.2, 3.15, 'x > 3', 3, 40, ein='@Argument+0.4'),
                 ein='@Drei-0.3')),
         sz('Dividieren',
            'Die dritte Gefahr: durch einen Term dividieren. x Quadrat gleich drei x. Wer durch x teilt, erhält nur x gleich drei. '
            'Im Bild schneiden sich Parabel und Gerade aber zweimal. Die Lösung null ist verloren, denn für x gleich null wurde durch null geteilt. '
            'Richtig: alles auf eine Seite, x ausklammern, Nullprodukt.',
            f(r'\fa{x^2} = \fb{3x}', 230, 52, ein='@Quadrat'),
            op(r'@\mid :x@', 230, '@teilt', falsch=True),
            f(r'x = 3', 320, 52, ein='@erhält'),
            n('die Lösung @0@ ist verloren', 400, 'rot', 42, ein='@verloren-0.6'),
            f(r'x^2 - 3x = 0', 510, 52, ein='@alles'),
            f(r'x\,(x - 3) = 0', 600, 52, ein='@ausklammern'),
            f(r'\fc{\mathbb{L} = \{0;\ 3\}}', 690, 52, ein='@Nullprodukt'),
            graf(WD, [fest('x**2', 1), fest('3*x', 2)],
                 punkte=[pt(3, 9, 3, '(3 | 9)', [3.2, 8.6], 'start', ein='@erhält'),
                         pt(0, 0, 4, 'verloren', [0.3, -1.0], 'start', ein='@verloren-0.6', aus='@Nullprodukt'),
                         pt(0, 0, 3, '(0 | 0)', [0.3, -1.0], 'start', ein='@Nullprodukt')], ein=0.3)),
         MERKE('Zum Mitnehmen: Quadrieren und Multiplizieren mit einem Term können Scheinlösungen bringen. Dagegen helfen Definitionsmenge und Probe. '
               'Dividieren durch einen Term kann Lösungen kosten. Dagegen hilft Ausklammern.',
               'quadrieren, mal Term: Scheinlösung möglich|→ @\\mathbb{D}@ notieren, Probe in der Ausgangsgleichung|'
               'durch Term teilen: Lösung kann verloren gehen|→ ausklammern, Nullprodukt', 42),
         jetzt_du('Schieb die Gerade|in der Simulation unter dem Clip.', 'Jetzt du: Schieb die Gerade in der Simulation unter dem Clip.'),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-gefahr'
WK3 = dict(xbereich=[-4, 8], ybereich=[-4, 5])
clip('kontrolle-gefahr', 'Kontrollfragen: gefährliche Umformungen',
     'Fünf Fragen: eine verlorene Lösung, die echte Lösung im Bild antippen, zwei Definitionsmengen und die Probe nach dem Quadrieren.',
     ['Scheinlösung', 'Definitionsmenge', 'Probe', 'Kontrollfragen'], [
         sz('Frage 1',
            'Bring alles auf eine Seite: x Quadrat minus acht x gleich null. Ausgeklammert: x mal, Klammer, x minus acht. '
            'Die Lösungen sind null und acht. Wer durch x teilt, behält nur die Acht: Die Null geht verloren.',
            f(r'x\,(x - 6) = 2x', 250, 54, ein=1.0),
            f(r'x^2 - 8x = 0', 350, 54, ein='@Quadrat'),
            f(r'x\,(x - 8) = 0', 450, 54, ein='@Ausgeklammert'),
            f(r'\fc{\mathbb{L} = \{0;\ 8\}}', 550, 54, ein='@Lösungen'),
            n('durch @x@ geteilt: @0@ verloren', 650, 'rot', 44, ein='@behält')),
         sz('Frage 2',
            'Bei x gleich sechs trifft die Gerade die Wurzelkurve: Wurzel aus neun ist drei, und sechs minus drei auch. '
            'Bei x gleich eins trifft sie nur den gespiegelten Ast. Dort steht links zwei, rechts minus zwei: eine Scheinlösung.',
            f(r'\fa{\sqrt{x + 3}} = \fb{x - 3}', 260, 52, ein=1.0),
            n('@x = 6@:  @3 = 3@ ✓', 370, 'gruen', 44, ein='@auch'),
            n('@x = 1@:  @2 \\neq -2@  Scheinlösung', 450, 'rot', 44, ein='@Dort'),
            f(r'\fc{\mathbb{L} = \{6\}}', 560, 54, ein='@Dort+2.5'),
            graf(WK3, [fest('sqrt(x+3)', 1), fest('-sqrt(x+3)', 1, True), fest('x-3', 2)],
                 punkte=[pt(6, 3, 3, '(6 | 3)', [5.8, 3.7], 'end', ein='@auch'), pt(1, -2, 4, '(1 | −2)', [1.4, -2.6], 'start', ein='@gespiegelten')],
                 ein=0.05)),
         sz('Frage 3',
            'Der Nenner x plus fünf wird null für x gleich minus fünf. Genau diese Zahl ist ausgeschlossen.',
            f(r'\dfrac{4}{x + 5} = x', 280, 54, ein=1.0),
            f(r'x + 5 \neq 0', 450, 54, ein='@null'),
            f(r'\fc{\mathbb{D} = \mathbb{R} \setminus \{-5\}}', 550, 54, ein='@Genau')),
         sz('Frage 4',
            'Der Radikand darf nicht negativ sein: Zwei x minus sechs ist grösser oder gleich null. Das gilt ab x gleich drei. '
            'Die Drei selbst gehört dazu, denn die Wurzel aus null ist null.',
            f(r'\sqrt{2x - 6}', 270, 54, ein=1.0),
            f(r'2x - 6 \geq 0', 380, 54, ein='@grösser-0.8'),
            f(r'\fc{x \geq 3}', 490, 54, ein='@gilt')),
         sz('Frage 5',
            'Die Probe in der Ausgangsgleichung entscheidet. Mit drei: Die Wurzel aus neun ist drei, rechts steht drei. '
            'Mit minus zwei: Die Wurzel aus vier ist zwei, rechts steht minus zwei. Minus zwei ist eine Scheinlösung.',
            f(r'\sqrt{x + 6} = x', 260, 54, ein=1.0),
            n('@x = 3@:  @\\sqrt{9} = 3@ ✓', 370, 'gruen', 44, ein='@rechts'),
            n('@x = -2@:  @\\sqrt{4} = 2 \\neq -2@', 450, 'rot', 44, ein='@rechts#2'),
            f(r'\fc{\mathbb{L} = \{3\}}', 560, 54, ein='@Scheinlösung-0.6')),
     ], [
         wahl('Frage 1', 'x(x − 6) = 2x: Jemand teilt durch x. Welche Lösung geht verloren?', ['0', '6', '8'], 0,
              {0: 'Ja.', 1: 'Setz 6 ein: Stimmt die Gleichung dann überhaupt?', 2: 'Die 8 bleibt nach dem Teilen übrig. Für welches x wurde durch null geteilt?'},
              sprich='x mal, Klammer, x minus sechs, gleich zwei x. Jemand teilt durch x. Welche Lösung geht verloren?',
              rueck_sprich={1: 'Setz sechs ein: Stimmt die Gleichung dann überhaupt?', 2: 'Die Acht bleibt nach dem Teilen übrig. Für welches x wurde durch null geteilt?'}),
         klick('Frage 2', '√(x + 3) = x − 3 quadriert gibt die Kandidaten 1 und 6. Gestrichelt: der gespiegelte Ast. Tipp auf die echte Lösung.',
               [6, 3], 'Ja.', [{'bei': [1, -2], 'text': 'Hier trifft die Gerade den gestrichelten Ast. Welche Kurve gehört zur Ausgangsgleichung?',
                                 'sprich': 'Hier trifft die Gerade den gestrichelten Ast. Welche Kurve gehört zur Ausgangsgleichung?'},
                                {'bei': [1, 2], 'text': 'Hier liegt die Wurzelkurve, die Gerade aber nicht. Wo treffen sich beide?',
                                 'sprich': 'Hier liegt die Wurzelkurve, die Gerade aber nicht. Wo treffen sich beide?'}],
               'Such den Punkt, in dem die Gerade die durchgezogene Kurve trifft.',
               sprich='Quadrieren liefert die Kandidaten eins und sechs. Blau ist die Wurzelkurve, gestrichelt ihr Spiegelbild, orange die Gerade. Tipp auf den Punkt, der zur echten Lösung gehört.',
               tol=1.6),
         wahl('Frage 3', 'Welche Definitionsmenge hat 4/(x + 5) = x?', ['ℝ ohne −5', 'ℝ ohne 5', 'ℝ ohne 4'], 0,
              {0: 'Ja.', 1: 'Setz 5 ein: Wird der Nenner null?', 2: 'Die 4 steht im Zähler. Welcher Term darf nicht null werden?'},
              sprich='Welche Definitionsmenge hat die Gleichung: vier durch, x plus fünf, gleich x?',
              rueck_sprich={1: 'Setz fünf ein: Wird der Nenner null?', 2: 'Die Vier steht im Zähler. Welcher Term darf nicht null werden?'}),
         wahl('Frage 4', 'Für welche x ist √(2x − 6) definiert?', ['x ≥ 3', 'x > 3', 'x ≥ −3'], 0,
              {0: 'Ja.', 1: 'Setz 3 ein: Was steht dann unter der Wurzel?', 2: 'Setz −3 ein: Was steht dann unter der Wurzel?'},
              sprich='Für welche x ist die Wurzel aus zwei x minus sechs definiert?',
              rueck_sprich={1: 'Setz drei ein: Was steht dann unter der Wurzel?', 2: 'Setz minus drei ein: Was steht dann unter der Wurzel?'}, platz=0),
         wahl('Frage 5', '√(x + 6) = x quadriert gibt die Kandidaten 3 und −2. Die Lösungsmenge?', ['{3}', '{−2; 3}', '{−2}'], 0,
              {0: 'Ja.', 1: 'Setz −2 in die Ausgangsgleichung ein: links, dann rechts.', 2: 'Setz beide Zahlen in die Ausgangsgleichung ein: links, dann rechts.'},
              sprich='Die Gleichung Wurzel aus x plus sechs gleich x gibt nach dem Quadrieren die Kandidaten drei und minus zwei. Wie heisst die Lösungsmenge?',
              rueck_sprich={1: 'Setz minus zwei in die Ausgangsgleichung ein: links, dann rechts.', 2: 'Setz beide Zahlen in die Ausgangsgleichung ein: links, dann rechts.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# 2^x = x + 2 ist der Startwert der Simulation 4. Lösung 2 exakt; zweite Lösung −1.6901 (pruefe_zahlen.py):
# f(x) = 2^x − (x + 2): f(−2) = 0.25, f(−1) = −0.5, f(−1.7) ≈ 0.008, f(−1.6) ≈ −0.070.
CLIP = 'pruefen'
WE = dict(xbereich=[-4, 4], ybereich=[-2, 7])
clip('pruefen', 'Überprüfen: Probe, Bild und Plausibilität',
     'Am Bild der beiden Seiten zählen, wie viele Lösungen zu erwarten sind; eine Lösung ohne Rechenweg mit der Wertetabelle '
     'des Rechners einkreisen; mit Probe, Bild und Plausibilität kontrollieren. Dazu der Fahrplan in vier Schritten.',
     ['Probe', 'grafische Kontrolle', 'Wertetabelle', 'Vorzeichenwechsel', 'Plausibilität', 'Fahrplan'], [
         sz('Zählen',
            'Zwei hoch x gleich x plus zwei. x steht im Exponenten und daneben nochmals: Kein Typ passt. '
            'Zeichne beide Seiten: links die Kurve, rechts die Gerade. Sie schneiden sich zweimal, also sind zwei Lösungen zu erwarten. '
            'Eine findest du durch Probieren: Zwei hoch zwei ist vier, und zwei plus zwei auch.',
            f(r'\fa{2^x} = \fb{x + 2}', 250, 56, ein='@hoch'),
            n('kein Typ passt', 345, 'rot', 44, ein='@Kein'),
            n('zwei Schnittpunkte: zwei Lösungen', 450, 'blau', 44, ein='@zweimal'),
            f(r'x = 2:\quad 2^2 = 4,\quad 2 + 2 = 4\ \fc{\checkmark}', 560, 46, ein='@Probieren+0.9'),
            graf(WE, [fest('2**x', 1), fest('x+2', 2)],
                 punkte=[pt(2, 4, 3, '(2 | 4)', [2.2, 3.5], 'start', ein='@Probieren+0.9'),
                         pt(-1.69, 0.31, 5, '?', [-1.9, 1.0], 'end', ein='@zweimal')], ein='@Zeichne-0.3')),
         sz('Einkreisen',
            'Die zweite Lösung kreist du mit der Wertetabelle des Rechners ein. Als f von x gibst du ein: linke Seite minus rechte Seite. '
            'Wo f null ist, liegt eine Lösung. Mit Start minus zwei und Step eins wechselt das Vorzeichen zwischen minus zwei und minus eins. '
            'Mit Step null Komma eins wechselt es zwischen minus eins Komma sieben und minus eins Komma sechs. '
            'So rückst du Stelle um Stelle näher: Die Lösung ist rund minus eins Komma sieben.',
            f(r'f(x) = \fa{2^x} - (\fb{x + 2})', 225, 48, ein='@gibst'),
            n('Start @-2@, Step @1@', 315, 'orange', 40, ein='@Start'),
            f(r'f(-2) = 0.25 \qquad f(-1) = -0.5', 380, 42, ein='@wechselt'),
            n('Start @-2@, Step @0.1@', 480, 'orange', 40, ein='@Step#2'),
            f(r'f(-1.7) \approx 0.008 \qquad f(-1.6) \approx -0.070', 545, 42, ein='@wechselt#2'),
            f(r'\fc{x \approx -1.7}', 660, 52, ein='@rund'),
            graf(WE, [fest('2**x', 1), fest('x+2', 2)], punkte=[pt(2, 4, 3)],
                 figuren=[ST((-2, -2), (-2, 7), 4, 3, gestrichelt=True, ein='@wechselt',
                             bewegung=[['@wechselt#2', {}], ['@wechselt#2+1.2', {'von': [-1.7, -2], 'bis': [-1.7, 7]}]]),
                          ST((-1, -2), (-1, 7), 4, 3, gestrichelt=True, ein='@wechselt',
                             bewegung=[['@wechselt#2', {}], ['@wechselt#2+1.2', {'von': [-1.6, -2], 'bis': [-1.6, 7]}]])],
                 ein=0.05)),
         sz('Plausibilität',
            'Zur Kontrolle gehört dreierlei. Die Probe in der Ausgangsgleichung. Das Bild: Stimmt die Zahl der Lösungen mit den Schnittpunkten überein? '
            'Und in Anwendungen die Plausibilität. Eine Terrasse ist einen Meter länger als breit und zwanzig Quadratmeter gross. '
            'Die Gleichung hat die Lösungen vier und minus fünf. Eine Breite von minus fünf Metern gibt es nicht: Nur vier passt.',
            n('Probe · Bild · Plausibilität', 235, 'blau', 44, ein='@dreierlei'),
            f(r'x\,(x + 1) = 20', 350, 52, ein='@Terrasse'),
            f(r'x^2 + x - 20 = 0', 440, 52, ein='@Gleichung'),
            f(r'(x - 4)(x + 5) = 0', 530, 52, ein='@Lösungen#2'),
            n('@x = -5@: keine Breite', 620, 'rot', 44, ein='@Breite'),
            f(r'\fc{x = 4\ \text{m}}', 690, 52, ein='@Nur'),
            bild(RE(2.0, 2.6, 7.0, 6.6, 1, 0.18), TX(4.5, 1.95, 'x + 1', 5, 40, True), TX(1.45, 4.45, 'x', 5, 40, True),
                 TX(4.5, 4.45, '20 m²', 1, 44),
                 TX(4.5, 7.2, '4 m breit, 5 m lang', 3, 38, ein='@Nur'),
                 ein='@Terrasse')),
         MERKE('Zum Mitnehmen, der Fahrplan: Typ bestimmen. Definitionsmenge notieren. Mit der passenden Methode lösen, und wenn kein Typ passt, '
               'mit der Tabelle einkreisen. Dann kontrollieren: Probe, Bild, Plausibilität.',
               '① Typ bestimmen|② Definitionsmenge notieren|③ Methode anwenden, sonst mit der Tabelle einkreisen|④ kontrollieren: Probe · Bild · Plausibilität', 42),
         jetzt_du('Kreise die Lösungen ein|in der Simulation unter dem Clip.', 'Jetzt du: Kreise die Lösungen in der Simulation unter dem Clip ein.'),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-pruefen'
WK4 = dict(xbereich=[-3, 9], ybereich=[-2, 7])
WK5 = dict(xbereich=[-1, 3], ybereich=[-6, 6])
clip('kontrolle-pruefen', 'Kontrollfragen: Überprüfen',
     'Fünf Fragen: Lösungen am Bild zählen, einen Vorzeichenwechsel deuten, die Tabelle verfeinern, die Plausibilität prüfen '
     'und wissen, welche Kontrolle eine verlorene Lösung findet.',
     ['grafische Kontrolle', 'Wertetabelle', 'Plausibilität', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Kurven schneiden sich zweimal, also sind zwei Lösungen zu erwarten. Gefunden ist nur die Sechs. '
            'Es fehlt der zweite Fall des Betrags: zwei minus x gleich ein halb x plus eins. Das gibt x gleich zwei Drittel.',
            f(r'\fa{|x - 2|} = \fb{0.5x + 1}', 250, 50, ein=1.0),
            n('zwei Schnittpunkte, eine Lösung gefunden', 345, 'rot', 42, ein='@Gefunden'),
            f(r'2 - x = 0.5x + 1', 460, 50, ein='@Fall'),
            f(r'\fc{\mathbb{L} = \left\{\tfrac{2}{3};\ 6\right\}}', 570, 52, ein='@gibt'),
            graf(WK4, [fest('abs(x-2)', 1), fest('0.5*x+1', 2)],
                 punkte=[pt(6, 4, 3, '(6 | 4)', [6.1, 3.2], 'start', ein='@Gefunden'), pt(2 / 3, 4 / 3, 3, None, ein='@gibt')], ein=0.05)),
         sz('Frage 2',
            'f von eins ist negativ, f von zwei ist positiv. Dazwischen wechselt das Vorzeichen: Zwischen eins und zwei liegt eine Lösung.',
            f(r'f(x) = x^3 + x - 5', 260, 52, ein=1.0),
            f(r'f(1) = -3 \qquad f(2) = 5', 370, 52, ein='@negativ-0.8'),
            n('Vorzeichenwechsel: Lösung zwischen @1@ und @2@', 480, 'gruen', 42, ein='@Dazwischen'),
            graf(WK5, [fest('x**3+x-5', 1, ein='@Dazwischen')],
                 punkte=[pt(1, -3, 5, '(1 | −3)', [1.1, -3.6], 'start', ein=1.0), pt(2, 5, 5, '(2 | 5)', [1.9, 5.2], 'end', ein=1.0)], ein=1.0)),
         sz('Frage 3',
            'Die Lösung liegt zwischen eins und zwei. Also Start eins und Step null Komma eins: Die Tabelle läuft in Zehnteln von eins bis zwei. '
            'Gerechnet: f von eins Komma fünf ist negativ, f von eins Komma sechs ist positiv.',
            # Das Gegebene steht von Anfang an da: Ohne es hätte die Frage «diese Lösung» keinen Bezug (Prüfung, M6).
            n('@f(1) = -3@,  @f(2) = 5@:  Lösung zwischen @1@ und @2@', 250, 'blau', 44, ein=0.05, gegeben=True),
            n('Start @1@, Step @0.1@', 360, 'orange', 46, ein=1.0),
            f(r'f(1.5) = -0.125 \qquad f(1.6) = 0.696', 470, 46, ein='@Gerechnet'),
            n('Lösung zwischen @1.5@ und @1.6@', 580, 'gruen', 44, ein='@positiv-0.6')),
         sz('Frage 4',
            'Beide Zahlen erfüllen die Gleichung. Aber x ist eine Breite in Metern, und eine Breite ist nicht negativ. '
            'Nur fünf passt: Das Beet ist fünf Meter breit und acht Meter lang.',
            f(r'x\,(x + 3) = 40', 260, 54, ein=1.0),
            n('@5 \\cdot 8 = 40@ ✓   @(-8) \\cdot (-5) = 40@ ✓', 370, 'blau', 42, ein='@erfüllen-0.5'),
            n('Breite @-8@ m: nicht plausibel', 460, 'rot', 44, ein='@negativ-0.6'),
            f(r'\fc{x = 5\ \text{m}}', 570, 54, ein='@Nur')),
         sz('Frage 5',
            'Die Probe prüft nur die Zahlen, die du gefunden hast. Eine Lösung, die unterwegs verloren ging, kommt in ihr gar nicht vor. '
            'Das Bild zeigt sie: ein Schnittpunkt mehr als gefundene Lösungen.',
            n('Probe: fängt Rechenfehler und Scheinlösungen', 280, 'blau', 44, ein=1.0),
            n('Bild: zeigt, wie viele Lösungen im Ausschnitt liegen', 400, 'gruen', 44, ein='@Bild'),
            n('Plausibilität: passt die Lösung zur Aufgabe?', 520, 'orange', 44, ein='@Schnittpunkt')),
     ], [
         wahl('Frage 1', 'Blau: |x − 2|. Orange: 0.5x + 1. Gerechnet: nur x = 6. Was sagt das Bild?',
              ['Eine fehlt.', '6 ist falsch.', 'Alles gefunden.'], 0,
              {0: 'Ja.', 1: 'Schau bei x = 6: Treffen sich die Kurven dort?', 2: 'Zähl die Schnittpunkte der beiden Kurven.'},
              sprich='Im Bild siehst du blau den Betrag von x minus zwei und orange die Gerade ein halb x plus eins. Eine Rechnung liefert nur x gleich sechs. Was sagt das Bild dazu?',
              rueck_sprich={1: 'Schau bei x gleich sechs: Treffen sich die Kurven dort?', 2: 'Zähl die Schnittpunkte der beiden Kurven.'}),
         wahl('Frage 2', 'f(x) = x³ + x − 5: f(1) = −3, f(2) = 5. Wo wird f(x) null?',
              ['1 < x < 2', 'x = 5', '2 < x < 5'], 0,
              {0: 'Ja.', 1: '5 ist ein Wert von f, kein x.', 2: 'Bei x = 2 ist f schon positiv. Wo wechselt das Vorzeichen?'},
              sprich='f von x ist x hoch drei plus x minus fünf. Gerechnet: f von eins ist minus drei, f von zwei ist fünf. Wo wird f von x null?',
              rueck_sprich={1: 'Fünf ist ein Wert von f, kein x.', 2: 'Bei x gleich zwei ist f schon positiv. Wo wechselt das Vorzeichen?'}, platz=0),
         wahl('Frage 3', 'Welche Tabelle kreist diese Lösung enger ein?', ['Start 1, Step 0.1', 'Start 2, Step 1', 'Start −3, Step 2'], 0,
              {0: 'Ja.', 1: 'Diese Tabelle beginnt erst hinter der Lösung.', 2: 'Ein grösserer Step sucht gröber.'},
              sprich='Welche Tabelle kreist diese Lösung enger ein?'),
         wahl('Frage 4', 'x(x + 3) = 40 gibt x = 5 oder x = −8. Dabei ist x die Breite eines Beets in Metern. Was gilt?',
              ['Nur 5 passt.', 'Beide passen.', 'Nur −8 passt.'], 0,
              {0: 'Ja.', 1: 'Rechnerisch stimmen beide. Was bedeutet x in der Aufgabe?', 2: 'Was bedeutet x in der Aufgabe?'},
              sprich='x mal, Klammer, x plus drei, gleich vierzig gibt x gleich fünf oder x gleich minus acht. Dabei ist x die Breite eines Beets in Metern. Was gilt?', platz=0),
         wahl('Frage 5', 'Welche Kontrolle findet eine Lösung, die unterwegs verloren ging?', ['das Bild', 'die Probe', 'keine'], 0,
              {0: 'Ja.', 1: 'Welche Zahlen setzt du bei der Probe ein? Ist die verlorene dabei?', 2: 'Denk an die Gleichung x² = 3x: Was hat dort die zweite Lösung gezeigt?'},
              sprich='Welche Kontrolle findet eine Lösung, die unterwegs verloren ging?',
              rueck_sprich={2: 'Denk an die Gleichung x Quadrat gleich drei x: Was hat dort die zweite Lösung gezeigt?'}),
     ], art='Kontrollclip')

if os.environ.get('ANKER'):
    for a in ANKERLOG:
        print('%-20s %-28s %-22s %s' % a)
if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
