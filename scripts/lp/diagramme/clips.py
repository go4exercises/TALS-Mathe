"""Erzeugt die zehn Drehbücher des Leitprogramms Diagramme (GF 4.2, 24.12.2026).

  python3 scripts/lp/diagramme/clips.py            # alle zehn
  NUR=form,klassen python3 scripts/lp/diagramme/clips.py     # nur diese schreiben
  SPRICH=1 python3 scripts/lp/diagramme/clips.py   # dazu die gesprochenen Fragetexte ausgeben (gegenlesen)

Clips `g4-2-lp-*`, Reihe «Daten darstellen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text.
Ankermaschine wörtlich aus scripts/lp/datenanalyse-grundlagen/clips.py.

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Bild: Das Bild rechts (x 1010, y 175, 760 × 760) ist ein `graf` ohne Achsen und Karo mit dem Fenster
0…10 × 0…10 (76 px je Einheit). Alle Diagramme entstehen aus `figuren`: Balken und Histogramm als Vielecke
(`balken`, wachsen und wandern über `bewegung`), Kuchen als Sektoren (`kuchen`), Boxplot aus Strecken und
einem Rechteck (`boxfig`), Streudiagramm aus Kreisen über einem gezeichneten Achsenkreuz (`streu`).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Daten: Balken, Punkte, Box, Fachbegriff beim Einführen           \\fa{…}
  2 orange = worauf gerade gezeigt wird: Klasse, Grenze, markierter Wert, Schwanz  \\fb{…}
  3 grün   = Ergebnis: berechnete Kennzahl (Median, Quartil, Anteil), richtig      \\fc{…}
  4 rot    = Fehler, Täuschung, Warnung
  5 Tinte  = neutral (Achsen, Beschriftung)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene (Tabelle, Histogramm,
Boxplot, Punktwolke). Alles andere — links wie im Bild — erscheint frühestens 1.0 s nach der Antwort; `sz()`
erzwingt es für jede Figur, die nicht `gegeben=True` trägt.
"""
import math
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g4-2-lp-'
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




# ════════════════════════════════════════════════ Bausteine
def _plus(t, dt):
    """Zeit oder Anker um dt Sekunden versetzen ('@wort' → '@wort+0.7')."""
    if not isinstance(t, str):
        return round(t + dt, 2)
    m = re.match(r'(.*?)([+\-]\d+(?:\.\d+)?)?$', t)
    v = round(float(m.group(2) or 0) + dt, 2)
    return m.group(1) + ('+%g' % v if v >= 0 else '%g' % v)


def bild(figuren, ein=0.05, **kw):
    """Das Bild rechts: Fenster 0…10 × 0…10 ohne Achsen und Karo, nur Figuren."""
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             xbereich=[0, 10], ybereich=[0, 10], achsen=False, raster=False, figuren=figuren)
    g.update(kw)
    return g


def zs(v):
    return ('%g' % v).replace('-', '−')


def pkt(x, y, farbe=1, voll=True, r=0.13, **kw):
    d = dict(art='kreis', m=[x, y], r=r, farbe=farbe, fuellung=1 if voll else 0, dicke=3)
    d.update(kw)
    return d


def txt(x, y, text, farbe=5, g=30, anker='middle', **kw):
    d = dict(art='text', bei=[x, y], text=text, farbe=farbe, groesse=g, kursiv=False, anker=anker)
    d.update(kw)
    return d


def recht(x0, y0, x1, y1, farbe=5, fuellung=0, dicke=3, **kw):
    d = dict(art='vieleck', punkte=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], farbe=farbe, fuellung=fuellung, dicke=dicke)
    d.update(kw)
    return d


def linie(x0, y0, x1, y1, farbe=5, dicke=3, **kw):
    d = dict(art='strecke', von=[x0, y0], bis=[x1, y1], farbe=farbe, dicke=dicke)
    d.update(kw)
    return d


def karte(x, y, text, farbe=5, g=36, kb=0.4, kh=0.4, **kw):
    """Eine Wertkarte (Rahmen + Zahl)."""
    return [recht(x - kb, y - kh, x + kb, y + kh, farbe, 0.08, 3, **kw), txt(x, y - 0.16, text, farbe, g, **kw)]


def kx(i, anzahl, dx=0.86):
    return round(5.0 + (i - (anzahl - 1) / 2) * dx, 3)


def karten(werte, y, farbe=5, dx=0.86, kb=0.38, g=34, **kw):
    fig = []
    for i, v in enumerate(werte):
        fig += karte(kx(i, len(werte), dx), y, zs(v), farbe, g, kb, **kw)
    return fig


def rahmen(i0, i1, y, anzahl, farbe, dx=0.86, h=0.52, **kw):
    return recht(kx(i0, anzahl, dx) - 0.45, y - h, kx(i1, anzahl, dx) + 0.45, y + h, farbe, 0, 6, **kw)


def f(t, y, g=46, ein=0.8, x=LX, **kw):
    d = dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)
    d.update(kw)
    return d


def n(t, y, farbe='blau', g=40, ein=2.4, **kw):
    d = dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)
    d.update(kw)
    return d


def titel(t, y=270, g=76):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


# ---------------------------------------------------------------- Diagramme im Fenster 0…10 × 0…10
X0, X1, Y0, YH = 1.5, 9.5, 2.0, 6.2          # Zeichenfläche: Achsenkreuz bei (X0 | Y0), Höhe YH


def yachse(ymax, schritt, ystart=0, name=None, x0=X0, x1=X1, y0=Y0, yh=YH, bruch=False, **kw):
    """Achsenkreuz mit Teilung der Häufigkeitsachse. bruch=True: Zickzack am Fuss (Achse beginnt nicht bei 0)."""
    fig = [linie(x0, y0, x1 + 0.2, y0, 5, 3, **kw), linie(x0, y0, x0, y0 + yh + 0.35, 5, 3, **kw)]
    v = ystart
    while v <= ymax + 1e-9:
        y = y0 + yh * (v - ystart) / (ymax - ystart)
        fig += [linie(x0 - 0.13, y, x0, y, 5, 2, **kw), txt(x0 - 0.25, y - 0.13, zs(v), 5, 26, 'end', **kw)]
        v += schritt
    if name:
        fig.append(txt(x0 - 0.9, y0 + yh + 0.75, name, 5, 26, 'start', **kw))
    return fig


def balken(werte, ymax, namen=None, grenzen=None, luecke=0.3, farbe=1, fuell=0.35, wachsen=None, zahlen=None,
           ystart=0, x0=X0, x1=X1, y0=Y0, yh=YH, g=26, morph=None, **kw):
    """Balken über der Achse. namen: Beschriftung unter jedem Balken (Balkendiagramm); grenzen: Zahlen an den
    Klassengrenzen (Histogramm, luecke=0). wachsen: Zeit oder Liste von Zeiten, ab der der Balken hochwächst.
    zahlen: True/Zeit/Liste — die Häufigkeit über dem Balken. morph: [(t0, t1, neue Werte), …] — Balken ändern
    ihre Höhe."""
    k = len(werte)
    b = (x1 - x0) / k
    fig = []
    H = lambda w: max(0.012, yh * (w - ystart) / (ymax - ystart))
    for i, w in enumerate(werte):
        xa, xb = x0 + b * i + b * luecke / 2, x0 + b * (i + 1) - b * luecke / 2
        P = lambda hh: [[xa, y0], [xb, y0], [xb, y0 + hh], [xa, y0 + hh]]
        d = dict(art='vieleck', punkte=P(H(w)), farbe=farbe[i] if isinstance(farbe, list) else farbe,
                 fuellung=fuell[i] if isinstance(fuell, list) else fuell, dicke=3)
        d.update(kw)
        if wachsen is not None:
            t = wachsen[i] if isinstance(wachsen, list) else wachsen
            d['punkte'] = P(0.012)
            d['bewegung'] = [[t, {}], [_plus(t, 0.7), {'punkte': P(H(w))}]]
        if morph:
            d['bewegung'] = []
            for t0, t1, neu in morph:
                d['bewegung'] += [[t0, {}], [t1, {'punkte': P(H(neu[i]))}]]
        fig.append(d)
        if zahlen is not None:
            kz = dict(kw)
            if zahlen is not True:
                kz['ein'] = zahlen[i] if isinstance(zahlen, list) else zahlen
            fig.append(txt((xa + xb) / 2, y0 + H(w) + 0.18, zs(w), d['farbe'], g, **kz))
        if namen:
            fig.append(txt((xa + xb) / 2, y0 - 0.55, namen[i], 5, g, **kw))
    if grenzen:
        for i, v in enumerate(grenzen):
            if v is not None:
                fig.append(txt(x0 + b * i, y0 - 0.5, zs(v), 5, g - 2, **kw))
    return fig


def boxfig(mn, q1, md, q3, mx, amin, amax, schritt, y=4.6, h=1.1, x0=1.0, x1=9.3, farbe=1, t=None, name=None,
           zahlen=True, achse=True, **kw):
    """Boxplot über einer Zahlenachse. t = dict(achse, box, strich, antennen): Einblendzeiten der Teile."""
    t = t or {}
    X = lambda v: round(x0 + (x1 - x0) * (v - amin) / (amax - amin), 3)

    def mit(teil):
        d = dict(kw)
        if teil in t:
            d['ein'] = t[teil]
        return d
    fig = []
    if achse:
        ya = y - h / 2 - 0.9
        fig.append(linie(x0 - 0.3, ya, x1 + 0.35, ya, 5, 3, **mit('achse')))
        v = amin
        while v <= amax + 1e-9:
            fig += [linie(X(v), ya - 0.12, X(v), ya + 0.12, 5, 2, **mit('achse')), txt(X(v), ya - 0.6, zs(v), 5, 26, **mit('achse'))]
            v += schritt
        if name:
            fig.append(txt(x1 + 0.35, ya - 1.2, name, 5, 26, 'end', **mit('achse')))
    fig.append(recht(X(q1), y - h / 2, X(q3), y + h / 2, farbe, 0.22, 4, **mit('box')))
    fig.append(linie(X(md), y - h / 2, X(md), y + h / 2, 3, 7, **mit('strich')))
    for a, b_ in ((mn, q1), (q3, mx)):
        fig.append(linie(X(a), y, X(b_), y, farbe, 4, **mit('antennen')))
    for v in (mn, mx):
        fig.append(linie(X(v), y - h / 4, X(v), y + h / 4, farbe, 4, **mit('antennen')))
    if zahlen:
        for v, teil, fa in ((mn, 'antennen', farbe), (q1, 'box', farbe), (md, 'strich', 3), (q3, 'box', farbe), (mx, 'antennen', farbe)):
            fig.append(txt(X(v), y + h / 2 + 0.25, zs(v), fa, 28, **mit(teil)))
    return fig


def streu(xb, yb, xname, yname, x0=1.7, x1=9.3, y0=1.9, y1=8.6, **kw):
    """Achsenkreuz eines Streudiagramms: xb, yb = (von, bis, Schritt). Liefert (Figuren, X, Y)."""
    X = lambda v: round(x0 + (x1 - x0) * (v - xb[0]) / (xb[1] - xb[0]), 3)
    Y = lambda v: round(y0 + (y1 - y0) * (v - yb[0]) / (yb[1] - yb[0]), 3)
    fig = [linie(x0, y0, x1 + 0.35, y0, 5, 3, **kw), linie(x0, y0, x0, y1 + 0.45, 5, 3, **kw),
           dict(dict(art='vieleck', punkte=[[x1 + 0.35, y0 - 0.12], [x1 + 0.6, y0], [x1 + 0.35, y0 + 0.12]], farbe=5, fuellung=1, dicke=2), **kw),
           dict(dict(art='vieleck', punkte=[[x0 - 0.12, y1 + 0.45], [x0, y1 + 0.7], [x0 + 0.12, y1 + 0.45]], farbe=5, fuellung=1, dicke=2), **kw)]
    v = xb[0]
    while v <= xb[1] + 1e-9:
        fig += [linie(X(v), y0 - 0.12, X(v), y0, 5, 2, **kw), txt(X(v), y0 - 0.55, zs(v), 5, 24, **kw)]
        v += xb[2]
    v = yb[0]
    while v <= yb[1] + 1e-9:
        fig += [linie(x0 - 0.12, Y(v), x0, Y(v), 5, 2, **kw), txt(x0 - 0.22, Y(v) - 0.12, zs(v), 5, 24, 'end', **kw)]
        v += yb[2]
    fig += [txt(x1 + 0.6, y0 - 1.15, xname, 5, 26, 'end', **kw), txt(x0 - 1.3, y1 + 0.95, yname, 5, 26, 'start', **kw)]
    return fig, X, Y


# ---------------------------------------------------------------- Szenen, Fragen, Clips
def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    if name.startswith('Frage'):
        # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s. Links erscheint alles erst nach der Antwort (ab 1.0 s),
        # in der Reihenfolge des Drehbuchs; im Bild bleibt nur, was `gegeben` trägt.
        vorher = None
        for e in s['elemente']:
            if e['typ'] in ('formel', 'notiz'):
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
            elif e['typ'] == 'graf':
                for fg in e['figuren']:
                    if fg.get('gegeben'):
                        continue
                    if 'bewegung' in fg:
                        for st in fg['bewegung']:
                            st[0] = max(st[0], 1.0)
                        if 'ein' in fg:
                            fg['ein'] = max(fg['ein'], 1.0)
                    else:
                        fg['ein'] = max(fg.get('ein', 1.0), 1.0)
    for e in s['elemente']:
        if e['typ'] == 'graf':
            for fg in e['figuren']:
                fg.pop('gegeben', None)
    return s


_E = ['null', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf', 'dreizehn',
      'vierzehn', 'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn']
_Z = {2: 'zwanzig', 3: 'dreissig', 4: 'vierzig', 5: 'fünfzig', 6: 'sechzig', 7: 'siebzig', 8: 'achtzig', 9: 'neunzig'}


def wort(k):
    """Ganze Zahl 0…9999 als Zahlwort."""
    k = int(k)
    if k < 20:
        return _E[k]
    if k < 100:
        e, z = k % 10, k // 10
        return _Z[z] if e == 0 else ('ein' if e == 1 else _E[e]) + 'und' + _Z[z]
    if k < 1000:
        h, r = k // 100, k % 100
        return ('' if h == 1 else _E[h]) + 'hundert' + (wort(r) if r else '')
    t, r = k // 1000, k % 1000
    return ('' if t == 1 else _E[t]) + 'tausend' + (wort(r) if r else '')


def sprechbar(t):
    """Angezeigter Fragetext → gesprochener Wortlaut (Zahlen ausgeschrieben, Zeichen ersetzt)."""
    t = re.sub(r'\[(\d+); (\d+)\[', lambda m: wort(m.group(1)) + ' bis ' + wort(m.group(2)), t)
    t = re.sub(r'(\d+)\.(\d+)', lambda m: wort(m.group(1)) + ' Komma ' + ' '.join(wort(c) for c in m.group(2)), t)
    t = re.sub(r'\d+', lambda m: wort(m.group(0)), t)
    for a, b in ((' %', ' Prozent'), ('°', ' Grad'), (' cm', ' Zentimeter'), ('«', ''), ('»', ''), (' = ', ' gleich '), (' …', ' und so weiter.')):
        t = t.replace(a, b)
    return t


def wahl(szene, text, opt, richtig, rueck, sprich=None, bei=0.3):
    """Reihenfolge der Antworten wie angegeben — die Lage der richtigen ist von Hand über die Fragen verteilt
    (Prüfung am Schluss des Skripts). Vorgelesen wird nur die Frage, nicht die Antworten; der gesprochene Wortlaut
    entsteht aus dem angezeigten (sprechbar), ausser `sprich` gibt ihn vor."""
    r = {str(i): v for i, v in rueck.items()}
    r[str(richtig)] = 'Ja.'
    return {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': opt, 'richtig': richtig,
            'rueck': r, 'sprich': sprich or sprechbar(text), 'rueck_sprich': {str(i): sprechbar(v) for i, v in rueck.items()}}


JETZT = lambda: sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
                   titel('Jetzt du', 280, 86),
                   n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))
MERKE = lambda spr, notiz, g=40: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))

FOLGE = {'haeufigkeit': 1, 'kontrolle-haeufigkeit': 2, 'klassen': 3, 'kontrolle-klassen': 4, 'form': 5, 'kontrolle-form': 6,
         'boxplot': 7, 'kontrolle-boxplot': 8, 'streudiagramm': 9, 'kontrolle-streudiagramm': 10}
RICHTIG = {}
NUR = os.environ.get('NUR', '').split(',') if os.environ.get('NUR') else None     # NUR=form,klassen: nur diese schreiben


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in json.load(open(alt))['szenen']}
        nach_name = {q['name']: q.get('dauer') for q in json.load(open(alt))['szenen']}     # geänderter Text: Dauer bleibt, bis neu vertont ist (--szenen braucht sie)
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher'])) or nach_name.get(q['name'])
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Datenanalyse · Diagramme',
         'fach': 'Grundlagenfach', 'lerngebiet': '4 · Datenanalyse',
         'lektion': ['g4-2'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Daten darstellen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms diagramme; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        RICHTIG[name] = [q['richtig'] for q in fragen]
    if NUR and name not in NUR:
        return
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


def tabelle(zeilen, x0=2.2, x1=7.4, y0=8.4, dy=1.0, kopf=None, **kw):
    """Zweispaltige Tabelle als Text: [(Name, Wert), …]; die letzte Zeile ist die Summe (Strich darüber)."""
    fig = []
    ab = dy - 0.3 if dy >= 0.9 else dy * 0.58
    if kopf:
        fig += [txt(x0, y0 + dy, kopf[0], 5, 28, 'start', **kw), txt(x1, y0 + dy, kopf[1], 5, 28, 'end', **kw),
                linie(x0 - 0.2, y0 + ab, x1 + 0.2, y0 + ab, 5, 2, **kw)]
    for i, (a, b) in enumerate(zeilen):
        y = y0 - i * dy
        if i == len(zeilen) - 1:
            fig.append(linie(x0 - 0.2, y + ab, x1 + 0.2, y + ab, 5, 2, **kw))
        fig += [txt(x0, y, a, 5, 32, 'start', **kw), txt(x1, y, b, 5, 32, 'end', **kw)]
    return fig


def kuchen(werte, m=(5.0, 5.2), r=3.3, fuell=(0.55, 0.38, 0.22, 0.08), farben=None, ein=None, namen=None, rn=2.05, **kw):
    """Sektoren im Uhrzeigersinn ab 12 Uhr. ein: Liste der Einblendzeiten."""
    fig, w0, s = [], 90.0, float(sum(werte))
    for i, v in enumerate(werte):
        w1 = w0 - 360.0 * v / s
        d = dict(art='sektor', m=list(m), r=r, von=round(w1, 3), bis=round(w0, 3), farbe=(farben or [1] * len(werte))[i],
                 fuellung=fuell[i % len(fuell)], dicke=3)
        d.update(kw)
        if ein:
            d['ein'] = ein[i]
        fig.append(d)
        if namen:
            wm = math.radians((w0 + w1) / 2)
            kz = dict(kw)
            if ein:
                kz['ein'] = ein[i]
            fig.append(txt(round(m[0] + rn * math.cos(wm), 3), round(m[1] + rn * math.sin(wm) - 0.12, 3), namen[i], 5, 26, **kz))
        w0 = w1
    return fig


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiel: Verkehrsmittel von 20 Lernenden (Verkehrsmittel ist der Kuchen-Datensatz der Themenseite, eigene Zahlen):
# Bus 8, Zug 6, Velo 4, zu Fuss 2.
CLIP = 'haeufigkeit'
VK, VN = [8, 6, 4, 2], ['Bus', 'Zug', 'Velo', 'zu Fuss']
assert sum(VK) == 20 and [v / 20 for v in VK] == [0.4, 0.3, 0.2, 0.1] and [round(v / 20 * 360) for v in VK] == [144, 108, 72, 36]
SX = [2.3, 4.4, 6.5, 8.6]                       # Säulen der vier Ausprägungen
REIHE1 = [0, 1, 0, 2, 0, 1, 3, 0, 1, 2, 0, 1, 0, 2, 1, 0, 3, 2, 1, 0]      # Reihenfolge der 20 Antworten
assert [REIHE1.count(k) for k in range(4)] == VK


def stapel(t=None, farbe=1):
    """20 Punkte: zuerst als Block (Urliste), ab t[k] fährt jede Antwort in ihre Säule. t=None: schon gestapelt."""
    fig, hoch = [], [0, 0, 0, 0]
    for i, k in enumerate(REIHE1):
        ziel = [SX[k], round(2.7 + 0.6 * hoch[k], 2)]
        hoch[k] += 1
        if t is None:
            fig.append(pkt(ziel[0], ziel[1], farbe, r=0.22))
        else:
            start = [round(3.7 + 0.8 * (i % 5), 2), round(9.4 - 0.55 * (i // 5), 2)]
            fig.append(pkt(start[0], start[1], 5, r=0.2, bewegung=[[t[k], {}], [_plus(t[k], 1.0), {'m': ziel, 'farbe': farbe, 'r': 0.22}]]))
    return fig


def stapel_namen(**kw):
    return [txt(SX[k], 1.75, VN[k], 5, 30, **kw) for k in range(4)] + [linie(1.2, 2.3, 9.7, 2.3, 5, 3, **kw)]


clip('haeufigkeit', 'Daten darstellen: vom Merkmal zum Balken- und Kuchendiagramm',
     'Kategorial, diskret oder stetig? An den Verkehrsmitteln von 20 Lernenden entstehen absolute und relative '
     'Häufigkeiten, daraus das Balkendiagramm (mit Achse ab null) und das Kuchendiagramm mit seinen Winkeln.',
     ['Merkmalstyp', 'absolute Häufigkeit', 'relative Häufigkeit', 'Balkendiagramm', 'Kuchendiagramm'], [
         sz('Drei Arten',
            'Bevor du Daten darstellst, fragst du: Welche Art von Merkmal ist das? Das Verkehrsmittel ist kategorial: '
            'Die Ausprägungen sind Namen. Die Anzahl Geschwister ist diskret: Man zählt, es gibt nur einzelne Werte. '
            'Die Körpergrösse ist stetig: Man misst, und jeder Zwischenwert ist möglich.',
            titel('Welche Art?', 270, 80),
            f(r'\fa{\text{kategorial}}\text{: Namen}', 420, 48, ein='@kategorial'),
            f(r'\fa{\text{diskret}}\text{: zählen, einzelne Werte}', 520, 48, ein='@diskret'),
            f(r'\fa{\text{stetig}}\text{: messen, alle Zwischenwerte}', 620, 48, ein='@stetig'),
            bild([txt(1.0, 9.1, 'Verkehrsmittel', 1, 30, 'start', ein='@Verkehrsmittel')]
                 + sum([karte(2.2 + 2.6 * i, 8.1, nm, 5, 32, 1.05, 0.42, ein='@Namen') for i, nm in enumerate(['Bus', 'Velo', 'Zug'])], [])
                 + [txt(1.0, 6.3, 'Anzahl Geschwister', 1, 30, 'start', ein='@Anzahl'),
                    linie(1.2, 5.1, 8.8, 5.1, 5, 3, ein='@Anzahl')]
                 + sum([[linie(1.6 + 1.7 * i, 4.95, 1.6 + 1.7 * i, 5.25, 5, 2, ein='@Anzahl'), txt(1.6 + 1.7 * i, 4.35, str(i), 5, 28, ein='@Anzahl'),
                         pkt(1.6 + 1.7 * i, 5.1, 1, r=0.17, ein='@zählt')] for i in range(5)], [])
                 + [txt(1.0, 2.9, 'Körpergrösse in cm', 1, 30, 'start', ein='@Körpergrösse'),
                    linie(1.2, 1.7, 8.8, 1.7, 5, 3, ein='@Körpergrösse'),
                    linie(1.6, 1.7, 8.4, 1.7, 1, 9, ein='@misst')]
                 + sum([[linie(1.6 + 1.7 * i, 1.55, 1.6 + 1.7 * i, 1.85, 5, 2, ein='@Körpergrösse'), txt(1.6 + 1.7 * i, 0.95, str(150 + 10 * i), 5, 28, ein='@Körpergrösse')] for i in range(5)], [])
                 + [pkt(1.6 + 1.7 * 2.14, 1.7, 2, r=0.17, ein='@Zwischenwert'), txt(1.6 + 1.7 * 2.14, 2.1, '171.4', 2, 28, ein='@Zwischenwert')], ein=0.05)),
         sz('Zählen',
            'Zwanzig Lernende nennen ihr Verkehrsmittel. Du zählst, wie oft jede Ausprägung vorkommt: Bus achtmal, Zug sechsmal, '
            'Velo viermal, zu Fuss zweimal. Diese Anzahlen heissen absolute Häufigkeiten. Zusammen ergeben sie n, hier zwanzig.',
            titel('Zählen', 270, 80),
            f(r'\text{absolute Häufigkeit } \fa{h_i}', 420, 48, ein='@absolute'),
            f(r'8 + 6 + 4 + 2 = 20', 530, 48, ein='@Zusammen'),
            f(r'n = 20', 630, 52, ein='@hier'),
            bild(stapel(['@Bus', '@Zug', '@Velo', '@Fuss']) + stapel_namen(ein='@zählst')
                 + [txt(SX[k], round(2.95 + 0.6 * VK[k], 2), str(VK[k]), 1, 34, ein=_plus(a, 1.0)) for k, a in enumerate(['@Bus', '@Zug', '@Velo', '@Fuss'])], ein=0.05)),
         sz('Relative Häufigkeit',
            'Aussagekräftiger ist oft der Anteil. Die relative Häufigkeit ist die absolute Häufigkeit geteilt durch n. '
            'Beim Bus sind das acht Zwanzigstel, also null Komma vier oder vierzig Prozent. Beim Zug sind es dreissig, '
            'beim Velo zwanzig und zu Fuss zehn Prozent. Zusammen ergibt das immer hundert Prozent.',
            f(r'\text{relative Häufigkeit} = \dfrac{h_i}{n}', 300, 48, ein='@relative'),
            f(r'\text{Bus: } \dfrac{8}{20} = 0.4 = \fc{40\,\%}', 450, 48, ein='@acht'),
            f(r'40\,\% + 30\,\% + 20\,\% + 10\,\% = 100\,\%', 620, 44, ein='@Zusammen'),
            bild(stapel() + stapel_namen()
                 + [txt(SX[k], round(2.95 + 0.6 * VK[k], 2), str(VK[k]), 1, 34) for k in range(4)]
                 + [txt(SX[k], round(3.75 + 0.6 * VK[k], 2), '%d %%' % (5 * VK[k]), 3, 34, ein=a)
                    for k, a in enumerate(['@vierzig', '@dreissig', '@zwanzig#2', '@zehn'])], ein=0.05)),
         sz('Balkendiagramm',
            'Im Balkendiagramm bekommt jede Ausprägung einen Balken. Seine Höhe zeigt die Häufigkeit. Zwischen den Balken bleiben Lücken, '
            'denn zwischen Bus und Zug gibt es nichts. Wichtig: Die Achse beginnt bei null. '
            'Nur dann ist ein doppelt so hoher Balken auch doppelt so häufig.',
            titel('Balkendiagramm', 270, 72),
            n('Höhe = Häufigkeit', 410, 'blau', 44, ein='@Höhe'),
            n('Lücken zwischen den Balken', 500, 'blau', 44, ein='@Lücken'),
            n('Die Achse beginnt bei 0.', 620, 'rot', 44, ein='@Achse'),
            bild(yachse(8, 2, name='Anzahl') + balken(VK, 8, namen=VN, wachsen='@bekommt', zahlen='@Höhe')
                 + [dict(art='kreis', m=[X0 - 0.42, Y0], r=0.36, farbe=4, fuellung=0, dicke=5, ein='@null')], ein=0.05)),
         sz('Kuchendiagramm',
            'Geht es um Anteile am Ganzen, passt das Kuchendiagramm. Der ganze Kreis hat dreihundertsechzig Grad. '
            'Jede Ausprägung bekommt als Winkel ihre relative Häufigkeit mal dreihundertsechzig Grad. '
            'Beim Bus sind das null Komma vier mal dreihundertsechzig, also hundertvierundvierzig Grad. '
            'Dazu kommen hundertacht Grad für den Zug, zweiundsiebzig für das Velo und sechsunddreissig für zu Fuss.',
            titel('Kuchendiagramm', 270, 72),
            f(r'\alpha_i = \dfrac{h_i}{n} \cdot 360^\circ', 420, 50, ein='@Winkel'),
            f(r'\text{Bus: } 0.4 \cdot 360^\circ = \fc{144^\circ}', 570, 46, ein='@Bus'),
            n('Zug 108°; Velo 72°; zu Fuss 36°', 670, 'blau', 40, ein='@Fuss'),
            bild([dict(art='kreis', m=[5.0, 5.2], r=2.7, farbe=5, fuellung=0, dicke=3, ein='@Kreis')]
                 + kuchen(VK, r=2.7, ein=['@Bus', '@Zug', '@Velo', '@Fuss'], namen=['Bus 144°', 'Zug 108°', 'Velo 72°', 'zu Fuss 36°'], rn=3.5), ein=0.05)),
         MERKE('Zum Mitnehmen: Kategorial, diskret oder stetig, das ist die erste Frage. Absolute Häufigkeiten zählst du, '
               'relative sind ihr Anteil an n. Das Balkendiagramm vergleicht Häufigkeiten, das Kuchendiagramm zeigt Anteile am Ganzen.',
               'kategorial: Namen; diskret: zählen; stetig: messen|absolute Häufigkeit: wie oft|'
               'relative Häufigkeit: Anteil an @n@|Balken: Häufigkeiten vergleichen|Kuchen: Anteile am Ganzen'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
# Neue Daten: Farbe von 40 Autos — schwarz 14, weiss 12, rot 6, andere 8.
CLIP = 'kontrolle-haeufigkeit'
AK, AN = [14, 12, 6, 8], ['schwarz', 'weiss', 'rot', 'andere']
assert sum(AK) == 40 and 12 / 40 == 0.3 and 6 / 40 == 0.15 and round(0.15 * 360, 6) == 54 and [v * 9 for v in AK] == [126, 108, 54, 72]
assert (14 - 10) / (12 - 10) == 2
TAB1 = lambda **kw: tabelle(list(zip(AN, map(str, AK))) + [('Summe', '40')], kopf=('Farbe', 'Anzahl'), y0=7.4, **kw)

clip('kontrolle-haeufigkeit', 'Daten darstellen: Kontrollfragen zu Häufigkeit, Balken und Kuchen',
     'Fünf Fragen an einer Autozählung: Merkmalstyp, stetiges Merkmal, relative Häufigkeit, Winkel im Kuchendiagramm '
     'und ein Balkendiagramm, dessen Achse nicht bei null beginnt.',
     ['Merkmalstyp', 'relative Häufigkeit', 'Kuchendiagramm', 'Balkendiagramm', 'Kontrollfragen'], [
         sz('Frage 1',
            'Farben sind Namen, keine Zahlen: Das Merkmal ist kategorial.',
            f(r'\text{Farbe: } \fc{\text{kategorial}}', 290, 50, ein='@kategorial'),
            bild([txt(5.0, 8.6, 'Merkmal: Farbe des Autos', 5, 34, gegeben=True)]
                 + sum([karte(2.2 + 2.8 * i, 6.2, nm, 1, 32, 1.15, 0.45, ein='@Namen') for i, nm in enumerate(['rot', 'schwarz', 'weiss'])], [])
                 + [txt(5.0, 4.3, 'Namen, keine Zahlen', 3, 34, ein='@keine')], ein=0.05)),
         sz('Frage 2',
            'Die Geschwindigkeit wird gemessen, jeder Zwischenwert ist möglich: Sie ist stetig. '
            'Türen zählt man, das ist diskret, und die Marke ist kategorial.',
            f(r'\text{Geschwindigkeit: } \fc{\text{stetig}}', 290, 46, ein='@stetig'),
            bild(sum([karte(5.0, 8.0 - 2.4 * i, nm, 5, 32, 2.6, 0.5, gegeben=True) for i, nm in enumerate(['Anzahl Türen', 'Marke', 'Geschwindigkeit'])], [])
                 + [txt(8.2, 3.05, 'stetig', 3, 32, 'start', ein='@stetig'), txt(8.2, 7.85, 'diskret', 1, 32, 'start', ein='@diskret'),
                    txt(8.2, 5.45, 'kategorial', 1, 32, 'start', ein='@Marke')], ein=0.05)),
         sz('Frage 3',
            'Zwölf von vierzig Autos sind weiss. Zwölf durch vierzig ergibt null Komma drei, also dreissig Prozent.',
            f(r'\dfrac{12}{40} = 0.3 = \fc{30\,\%}', 300, 50, ein='@durch'),
            bild(TAB1(gegeben=True) + [recht(1.8, 6.05, 7.8, 6.95, 2, 0, 5, ein='@weiss')], ein=0.05)),
         sz('Frage 4',
            'Sechs von vierzig sind fünfzehn Prozent. Null Komma eins fünf mal dreihundertsechzig Grad ergibt vierundfünfzig Grad.',
            f(r'\dfrac{6}{40} = 0.15', 290, 46, ein='@Prozent'),
            f(r'0.15 \cdot 360^\circ = \fc{54^\circ}', 420, 46, ein='@ergibt'),
            bild(tabelle(list(zip(AN, map(str, AK))) + [('Summe', '40')], kopf=('Farbe', 'Anzahl'), y0=8.9, dy=0.72, x0=2.6, x1=7.0, gegeben=True)
                 + kuchen(AK, m=(5.0, 2.7), r=2.2, fuell=(0.12, 0.12, 0.6, 0.12), farben=[1, 1, 2, 1], ein=[1.2, 1.2, '@ergibt', 1.2],
                          namen=['', '', '54°', ''], rn=1.5), ein=0.05)),
         sz('Frage 5',
            'Abgelesen sind es vierzehn und zwölf: Schwarz ist nur wenig häufiger als weiss. '
            'Weil die Achse erst bei zehn beginnt, sieht man von den Balken bloss die Stücke vier und zwei.',
            f(r'14 : 12 \approx 1.17', 290, 46, ein='@wenig'),
            n('sichtbar: nur @4@ und @2@', 400, 'rot', 42, ein='@Stücke'),
            bild(yachse(14, 1, ystart=10, name='Anzahl', gegeben=True)
                 + balken([14, 12], 14, namen=['schwarz', 'weiss'], ystart=10, x0=2.6, x1=8.4, gegeben=True)
                 + [dict(art='kreis', m=[X0 - 0.47, Y0], r=0.4, farbe=4, fuellung=0, dicke=5, ein='@Achse')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Von jedem Auto wird die Farbe notiert. Welche Art von Merkmal ist das?',
              ['kategorial', 'diskret', 'stetig'], 0,
              {1: 'Diskret heisst zählen. Lässt sich eine Farbe zählen oder nur benennen?',
               2: 'Stetig heisst messen. Was ist bei einer Farbe die Ausprägung?'}),
         wahl('Frage 2', 'Welches dieser drei Merkmale eines Autos ist stetig?',
              ['Anzahl Türen', 'Marke', 'Geschwindigkeit'], 2,
              {0: 'Türen zählt man: Es gibt nur einzelne Werte. Welches Merkmal misst man?',
               1: 'Eine Marke ist ein Name. Welches Merkmal misst man?'}),
         wahl('Frage 3', 'Die Tabelle zeigt 40 Autos. Wie gross ist die relative Häufigkeit von «weiss»?',
              ['12 %', '30 %', '40 %'], 1,
              {0: 'Zwölf ist die absolute Häufigkeit. Welcher Anteil an allen Autos ist das?',
               2: 'Vierzig ist n, die Anzahl aller Autos. Gefragt ist der Anteil von «weiss».'}),
         wahl('Frage 4', 'Kuchendiagramm zur selben Tabelle: Welchen Winkel bekommt «rot»?',
              ['15°', '6°', '54°'], 2,
              {0: 'Fünfzehn Prozent ist die relative Häufigkeit. Der Kreis hat aber nicht hundert Grad.',
               1: 'Sechs ist die absolute Häufigkeit. Welcher Anteil des Kreises gehört dazu?'}),
         wahl('Frage 5', 'Die Achse beginnt bei 10. Ist «schwarz» wirklich doppelt so häufig wie «weiss»?',
              ['nein', 'ja', 'unklar'], 0,
              {1: 'Das gilt nur, wenn die Achse bei null beginnt. Lies beide Werte an der Achse ab.',
               2: 'Doch: Die Werte stehen an der Achse. Lies sie ab und vergleiche.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Die 60 Körpergrössen der Themenseite (Animation «Klassenbreite» und Beispiel «Körpergrössen klassieren»).
CLIP = 'klassen'
DATEN = [156, 158, 158, 159, 159, 160, 161, 161, 161, 161, 162, 163, 163, 163, 164, 164, 164, 165, 165, 166, 166, 166, 166, 166, 167, 167,
         167, 168, 168, 168, 168, 168, 168, 169, 169, 170, 170, 170, 170, 171, 172, 172, 172, 172, 172, 173, 174, 174, 174, 175, 176, 176,
         176, 177, 178, 178, 179, 181, 182, 184]


def klassen(daten, breite, von, anzahl):
    k = [0] * anzahl
    for v in daten:
        k[(v - von) // breite] += 1
    return k


K1, K5, K15, K4 = klassen(DATEN, 1, 155, 30), klassen(DATEN, 5, 155, 6), klassen(DATEN, 15, 150, 3), klassen(DATEN, 4, 156, 8)
assert len(DATEN) == 60 and K5 == [5, 12, 18, 14, 8, 3] and K15 == [17, 40, 3] and K4 == [5, 9, 13, 13, 10, 7, 2, 1] and max(K1) == 6
assert max(DATEN) - min(DATEN) == 28 and round(60 ** 0.5, 1) == 7.7 and 28 / 8 == 3.5
G5 = [155, 160, 165, 170, 175, 180, 185]
XK = lambda v: round(X0 + (X1 - X0) * (v - 155) / 30, 3)        # Zahlenachse 155 … 185

clip('klassen', 'Daten darstellen: Klassen bilden und das Histogramm',
     'Sechzig Körpergrössen: Warum stetige Daten Klassen brauchen, was die halboffene Klasse [155; 160[ bedeutet, wie aus '
     'dem Auszählen das Histogramm entsteht und wie die Faustregel Wurzel aus n zur Klassenbreite führt.',
     ['Klasseneinteilung', 'Klassenbreite', 'Histogramm', 'Faustregel', 'stetig'], [
         sz('Zu viele Werte',
            'Sechzig Körpergrössen, gemessen in Zentimetern. Die Körpergrösse ist stetig, fast jeder Wert kommt nur wenige Male vor. '
            'Ein Balken für jeden einzelnen Wert zeigt darum bloss Zacken, aber keine klare Form.',
            titel('Zu viele Werte', 270, 76),
            n('60 Körpergrössen in cm', 410, 'tinte', 44, ein=0.6),
            n('ein Balken je Wert: nur Zacken', 520, 'rot', 44, ein='@Zacken'),
            bild(yachse(6, 2, name='Anzahl') + balken(K1, 6, grenzen=[155 + i if i % 5 == 0 else None for i in range(31)], luecke=0.25, wachsen='@Balken')
                 + [txt(X1 + 0.2, Y0 - 1.15, 'Körpergrösse [cm]', 5, 26, 'end')], ein=0.05)),
         sz('Klassen',
            'Darum fasst du die Werte zu Klassen zusammen: gleich breite Abschnitte, die lückenlos aneinanderstossen. '
            'Die erste Klasse reicht von hundertfünfundfünfzig bis hundertsechzig. Die eckige Klammer links heisst: '
            'Hundertfünfundfünfzig gehört dazu. Die Klammer rechts zeigt nach aussen: Hundertsechzig gehört nicht mehr dazu, '
            'sondern in die nächste Klasse.',
            f(r'\fb{[155;\,160[}', 290, 56, ein='@erste'),
            n('155 gehört dazu', 400, 'blau', 44, ein='@links'),
            n('160 gehört nicht mehr dazu', 490, 'rot', 44, ein='@rechts'),
            f(r'160 \in \fb{[160;\,165[}', 620, 50, ein='@nächste'),
            bild([linie(X0 - 0.3, 5.0, X1 + 0.3, 5.0, 5, 3)]
                 + sum([[linie(XK(v), 4.8, XK(v), 5.2, 5, 2), txt(XK(v), 4.15, str(v), 5, 28)] for v in G5], [])
                 + [txt(XK(v) + 0.07, 4.78, '[', 2, 54, ein='@Klassen') for v in G5]
                 + [recht(XK(155), 5.35, XK(160), 6.25, 2, 0.25, 3, ein='@erste'),
                    pkt(XK(155), 5.0, 1, r=0.16, ein='@links'), txt(XK(155), 6.6, '155', 1, 30, ein='@links'),
                    pkt(XK(160), 5.0, 4, r=0.16, ein='@rechts', bewegung=[['@nächste', {}], ['@nächste+0.4', {'farbe': 1}]]),
                    txt(XK(160), 6.6, '160', 4, 30, ein='@rechts', aus='@nächste'),
                    recht(XK(160), 5.35, XK(165), 6.25, 1, 0.25, 3, ein='@nächste'), txt(XK(160), 6.6, '160', 1, 30, ein='@nächste+0.3'),
                    txt(X1 + 0.3, 3.3, 'Körpergrösse [cm]', 5, 26, 'end')], ein=0.05)),
         sz('Auszählen',
            'Jetzt zählst du, wie viele Werte in jede Klasse fallen. Von links nach rechts sind es fünf, zwölf, achtzehn, vierzehn, '
            'acht und drei. Die Summe ist wieder sechzig: Kein Wert geht verloren, und keiner zählt doppelt.',
            titel('Auszählen', 270, 76),
            f(r'5 + 12 + 18 + 14 + 8 + 3 = 60', 430, 46, ein='@Summe'),
            n('jeder Wert in genau einer Klasse', 540, 'blau', 42, ein='@Kein'),
            bild(yachse(18, 6, name='Anzahl')
                 + balken(K5, 18, grenzen=G5, luecke=0, wachsen=['@fünf', '@zwölf', '@achtzehn', '@vierzehn', '@acht#2', '@drei'],
                          zahlen=[_plus(a, 0.6) for a in ['@fünf', '@zwölf', '@achtzehn', '@vierzehn', '@acht#2', '@drei']])
                 + [txt(X1 + 0.2, Y0 - 1.15, 'Körpergrösse [cm]', 5, 26, 'end')], ein=0.05)),
         sz('Histogramm',
            'Dieses Bild heisst Histogramm. Anders als beim Balkendiagramm stossen die Balken aneinander, denn auf der Achse stehen '
            'keine Namen, sondern eine durchgehende Zahlenachse. Abgelesen wird je Klasse: '
            'Zwischen hundertfünfundsechzig und hundertsiebzig liegen achtzehn Werte.',
            titel('Histogramm', 270, 76),
            n('Balken ohne Lücken', 410, 'blau', 44, ein='@stossen'),
            n('Achse: durchgehende Zahlen', 500, 'blau', 44, ein='@durchgehende'),
            f(r'\fb{[165;\,170[}\text{: } 18 \text{ Werte}', 630, 46, ein='@Zwischen'),
            bild(yachse(18, 6, name='Anzahl') + balken(K5, 18, grenzen=G5, luecke=0, zahlen=True)
                 + [txt(X1 + 0.2, Y0 - 1.15, 'Körpergrösse [cm]', 5, 26, 'end'),
                    recht(XK(165), Y0, XK(170), Y0 + YH, 2, 0.15, 6, ein='@Zwischen')], ein=0.05)),
         sz('Klassenbreite',
            'Die Klassenbreite wählst du selbst. Mit fünfzehn Zentimetern bleiben nur drei Klassen, und die Form verschwindet. '
            'Eine Faustregel hilft: etwa Wurzel aus n Klassen. Wurzel aus sechzig ist rund acht. '
            'Die Spannweite, das ist der grösste minus der kleinste Wert, beträgt achtundzwanzig Zentimeter. '
            'Geteilt durch acht ergibt das drei Komma fünf, also Klassen zu vier Zentimetern.',
            n('15 cm breit: nur 3 Klassen', 280, 'rot', 42, ein='@bleiben', aus='@Faustregel'),
            f(r'k \approx \sqrt{n}', 290, 52, ein='@Faustregel+0.5'),
            f(r'\sqrt{60} \approx 7.7 \;\to\; 8 \text{ Klassen}', 400, 46, ein='@rund'),
            f(r'\text{Spannweite: } 184 - 156 = 28', 510, 46, ein='@Spannweite'),
            f(r'28 : 8 = 3.5 \;\to\; \fb{4\,\mathrm{cm}}', 620, 46, ein='@ergibt'),
            bild(yachse(40, 10, name='Anzahl', aus='@also') + balken(K15, 40, grenzen=[150, 165, 180, 195], luecke=0, zahlen=True, aus='@also')
                 + yachse(15, 5, name='Anzahl', ein='@also+0.4')
                 + balken(K4, 15, grenzen=[156 + 4 * i for i in range(9)], luecke=0, zahlen=True, ein='@also+0.4')
                 + [txt(X1 + 0.2, Y0 - 1.15, 'Körpergrösse [cm]', 5, 26, 'end')], ein=0.05)),
         MERKE('Zum Mitnehmen: Stetige Daten teilst du in gleich breite Klassen ein. Die linke Grenze gehört zur Klasse, die rechte nicht. '
               'Im Histogramm stossen die Balken aneinander. Und etwa Wurzel aus n Klassen sind ein guter Start.',
               'Klassen: gleich breit, lückenlos|@[a;\\,b[@: links dabei, rechts nicht|Histogramm: Balken ohne Lücken|'
               'Faustregel: etwa @\\sqrt{n}@ Klassen'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
# Neue Daten: Schulweg von 40 Lernenden in Minuten, Klassen zu 10 min: 6, 14, 11, 6, 3.
CLIP = 'kontrolle-klassen'
SW, GS = [6, 14, 11, 6, 3], [0, 10, 20, 30, 40, 50]
assert sum(SW) == 40 and 6 + 14 == 20 and 11 / 40 == 0.275 and round(40 ** 0.5, 1) == 6.3
XS = lambda v: round(X0 + (X1 - X0) * v / 50, 3)
HISTO2 = lambda **kw: (yachse(14, 2, name='Anzahl', **kw) + balken(SW, 14, grenzen=GS, luecke=0, zahlen=True, **kw)
                       + [txt(X1 + 0.2, Y0 - 1.15, 'Schulweg [min]', 5, 26, 'end', **kw)])

clip('kontrolle-klassen', 'Daten darstellen: Kontrollfragen zu Klassen und Histogramm',
     'Fünf Fragen an den Schulwegen von 40 Lernenden: ein Wert genau auf der Klassengrenze, Ablesen aus dem Histogramm, '
     'relative Häufigkeit einer Klasse, die Faustregel und die Lücken zwischen den Balken.',
     ['Klasseneinteilung', 'Histogramm', 'Klassengrenze', 'Faustregel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die linke Grenze gehört zur Klasse, die rechte nicht. Zwanzig ist die linke Grenze der Klasse von zwanzig bis dreissig, '
            'also gehört der Wert dorthin.',
            f(r'20 \in \fc{[20;\,30[}', 290, 54, ein='@also'),
            bild([linie(X0 - 0.3, 5.0, X1 + 0.3, 5.0, 5, 3, gegeben=True)]
                 + sum([[linie(XS(v), 4.8, XS(v), 5.2, 5, 2, gegeben=True), txt(XS(v), 4.15, str(v), 5, 28, gegeben=True),
                         txt(XS(v) + 0.07, 4.78, '[', 2, 54, gegeben=True)] for v in GS], [])
                 + [txt(X1 + 0.3, 3.3, 'Schulweg [min]', 5, 26, 'end', gegeben=True),
                    pkt(XS(20), 5.0, 1, r=0.17, ein='@Zwanzig'), recht(XS(20), 5.35, XS(30), 6.25, 3, 0.25, 3, ein='@also')], ein=0.05)),
         sz('Frage 2',
            'Unter zwanzig Minuten liegen die ersten zwei Klassen: sechs plus vierzehn, das sind zwanzig Lernende.',
            f(r'6 + 14 = \fc{20}', 290, 54, ein='@plus'),
            bild(HISTO2(gegeben=True) + [recht(XS(0), Y0, XS(20), Y0 + YH, 2, 0.12, 6, ein='@ersten')], ein=0.05)),
         sz('Frage 3',
            'In der Klasse liegen elf von vierzig Werten. Elf durch vierzig ergibt null Komma zwei sieben fünf, '
            'also siebenundzwanzig Komma fünf Prozent.',
            f(r'\dfrac{11}{40} = 0.275 = \fc{27.5\,\%}', 300, 48, ein='@durch'),
            bild(HISTO2(gegeben=True) + [recht(XS(20), Y0, XS(30), Y0 + YH, 2, 0.12, 6, ein='@Klasse')], ein=0.05)),
         sz('Frage 4',
            'Die Faustregel nimmt die Wurzel aus n. Die Wurzel aus vierzig ist rund sechs Komma drei: Etwa sechs Klassen sind ein guter Start.',
            f(r'k \approx \sqrt{n}', 290, 50, ein='@Faustregel'),
            f(r'\sqrt{40} \approx 6.3 \;\to\; \fc{\text{etwa } 6}', 410, 48, ein='@rund'),
            bild([txt(5.0, 7.0, 'n = 40 Werte', 5, 44, gegeben=True), txt(5.0, 5.6, 'Wie viele Klassen?', 5, 36, gegeben=True)]
                 + [recht(2.0 + i, 2.6, 3.0 + i, 2.6 + h, 3, 0.3, 3, ein='@Etwa') for i, h in enumerate([0.5, 1.2, 1.9, 1.5, 0.9, 0.4])], ein=0.05)),
         sz('Frage 5',
            'Auf der Achse steht eine durchgehende Zahlenachse. Die Klassen stossen aneinander, also auch die Balken. '
            'Lücken gehören zum Balkendiagramm mit seinen getrennten Kategorien.',
            n('Zahlenachse: Balken ohne Lücken', 290, 'blau', 42, ein='@stossen'),
            n('Lücken: nur im Balkendiagramm', 390, 'blau', 42, ein='@Lücken'),
            bild(HISTO2(gegeben=True), ein=0.05)),
     ], [
         wahl('Frage 1', 'Klassen [10; 20[ und [20; 30[: Wohin gehört ein Schulweg von genau 20 Minuten?',
              ['[20; 30[', '[10; 20[', 'in beide'], 0,
              {1: 'Schau die Klammer bei 20 an: Zeigt sie in die Klasse von 10 bis 20 hinein oder hinaus?',
               2: 'Jeder Wert gehört in genau eine Klasse. Wohin zeigt die Klammer bei 20?'},
              sprich='Klassen von zehn bis zwanzig und von zwanzig bis dreissig: Wohin gehört ein Schulweg von genau zwanzig Minuten?'),
         wahl('Frage 2', 'Schulwege von 40 Lernenden: Wie viele dauern weniger als 20 Minuten?',
              ['14', '31', '20'], 2,
              {0: 'Vierzehn ist nur die Klasse von 10 bis 20. Welche liegt auch noch unter 20?',
               1: 'Da ist die Klasse von 20 bis 30 mitgezählt. Welche liegen ganz unter 20?'}),
         wahl('Frage 3', 'Welche relative Häufigkeit hat die Klasse [20; 30[?',
              ['11 %', '27.5 %', '30 %'], 1,
              {0: 'Elf ist die absolute Häufigkeit. Teile sie durch die Anzahl aller Werte.',
               2: 'Dreissig ist die rechte Klassengrenze. Gefragt ist der Anteil dieser Klasse an allen 40.'}),
         wahl('Frage 4', 'Du hast 40 Werte und noch keine Klassen. Wie viele Klassen schlägt die Faustregel vor?',
              ['etwa 6', 'etwa 20', 'etwa 40'], 0,
              {1: 'Das wäre die Hälfte von n. Was rechnet die Faustregel mit n?',
               2: 'Dann hätte fast jeder Wert seine eigene Klasse. Was rechnet die Faustregel mit n?'}),
         wahl('Frage 5', 'Histogramm mit Lücken: Was ist falsch?',
              ['Nichts.', 'Die Höhen stimmen nicht.', 'Dazwischen wären keine Werte möglich.'], 2,
              {0: 'Was steht auf der Achse: Namen oder Zahlen?',
               1: 'Die Höhen stimmen. Was sagt eine Lücke?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Sieben Klassen, dieselben Balken wandern von Form zu Form (Schaubilder der Themenseite, Abschnitt «Diagramme charakterisieren»).
CLIP = 'form'
SYM, RE, LI, BI = [2, 5, 9, 12, 9, 5, 2], [6, 12, 9, 6, 3, 2, 1], [1, 2, 3, 6, 9, 12, 6], [3, 9, 6, 2, 5, 10, 4]
assert SYM == SYM[::-1] and LI == RE[::-1]
BX = lambda i: round(X0 + (X1 - X0) * (i + 0.5) / 7, 3)          # Mitte des i-ten Balkens
BH = lambda w: round(Y0 + YH * w / 12, 3)
HF = lambda werte, **kw: yachse(12, 4, name='Anzahl') + balken(werte, 12, luecke=0, **kw)

clip('form', 'Daten darstellen: die Form einer Verteilung',
     'Dasselbe Histogramm wandert von Form zu Form: symmetrisch, rechtsschief, linksschief (der Schwanz gibt den Namen), '
     'dann ein Gipfel oder zwei: unimodal, bimodal, multimodal, und was zwei Gipfel bedeuten können.',
     ['symmetrisch', 'rechtsschief', 'linksschief', 'unimodal', 'bimodal', 'multimodal'], [
         sz('Symmetrisch',
            'Ein Histogramm hat eine Form, und für sie gibt es Namen. Dieses hier ist symmetrisch: '
            'Links und rechts vom Gipfel sieht es spiegelbildlich aus. Die Werte verteilen sich gleichmässig um die Mitte.',
            titel('Form', 270, 80),
            f(r'\fa{\text{symmetrisch}}', 420, 54, ein='@symmetrisch'),
            n('links und rechts spiegelbildlich', 520, 'blau', 42, ein='@spiegelbildlich'),
            bild(HF(SYM, wachsen='@Form')
                 + [linie(BX(3), Y0, BX(3), Y0 + YH + 0.6, 2, 4, gestrichelt=True, ein='@spiegelbildlich'),
                    txt(BX(3), Y0 + YH + 0.8, 'Gipfel', 2, 30, ein='@Gipfel')], ein=0.05)),
         sz('Rechtsschief',
            'Jetzt rutscht der Gipfel nach links, und rechts läuft ein langer Schwanz aus. Diese Form heisst rechtsschief. '
            'Benannt wird nach der Seite des Schwanzes, nicht nach der Seite des Gipfels. '
            'Typisch sind Wartezeiten: meist kurz, selten sehr lang.',
            f(r'\fb{\text{rechtsschief}}', 290, 54, ein='@rechtsschief'),
            n('Schwanz rechts, Gipfel links', 390, 'blau', 42, ein='@rechtsschief+0.8'),
            n('Der Schwanz gibt den Namen.', 510, 'rot', 42, ein='@Benannt'),
            n('Beispiel: Wartezeiten', 630, 'tinte', 40, ein='@Typisch'),
            bild(HF(SYM, morph=[('@rutscht', '@rutscht+1.8', RE)])
                 + [txt(BX(1), BH(12) + 0.25, 'Gipfel', 5, 30, ein='@rutscht+1.8'),
                    linie(BX(3), BH(7.5), BX(6), BH(2.6), 2, 5, ein='@Schwanz'), txt(BX(5), BH(6.2), 'Schwanz', 2, 32, ein='@Schwanz')], ein=0.05)),
         sz('Linksschief',
            'Umgekehrt geht es auch: Der Gipfel liegt rechts, und der Schwanz läuft nach links aus. Das ist linksschief. '
            'So sehen die Punktzahlen einer leichten Prüfung aus: Die meisten sind hoch, nur wenige tief.',
            f(r'\fb{\text{linksschief}}', 290, 54, ein='@linksschief'),
            n('Schwanz links, Gipfel rechts', 390, 'blau', 42, ein='@linksschief+0.8'),
            n('Beispiel: leichte Prüfung', 510, 'tinte', 40, ein='@Punktzahlen'),
            bild(HF(RE, morph=[('@Umgekehrt', '@Umgekehrt+1.8', LI)])
                 + [txt(BX(5), BH(12) + 0.25, 'Gipfel', 5, 30, ein='@Gipfel+0.6'),
                    linie(BX(3), BH(7.5), BX(0), BH(2.6), 2, 5, ein='@Schwanz+0.4'), txt(BX(1), BH(6.2), 'Schwanz', 2, 32, ein='@Schwanz+0.4')], ein=0.05)),
         sz('Gipfel',
            'Die zweite Frage lautet: Wie viele Gipfel hat das Histogramm? Ein einziger Gipfel heisst unimodal. '
            'Bei genau zwei Gipfeln sagt man bimodal, bei mehreren allgemein multimodal. '
            'Mehrere Gipfel sind oft ein Hinweis: Hier sind verschiedene Gruppen gemischt, '
            'zum Beispiel die Körpergrössen von Kindern und Erwachsenen.',
            f(r'\text{ein Gipfel: } \fa{\text{unimodal}}', 290, 46, ein='@unimodal'),
            f(r'\text{zwei Gipfel: } \fb{\text{bimodal}}', 390, 46, ein='@bimodal'),
            f(r'\text{mehrere Gipfel: } \fb{\text{multimodal}}', 490, 46, ein='@multimodal'),
            n('oft: verschiedene Gruppen gemischt', 620, 'blau', 40, ein='@Hinweis'),
            bild(HF(SYM, morph=[('@genau', '@genau+1.8', BI)])
                 + [txt(BX(3), BH(12) + 0.25, 'ein Gipfel', 1, 30, ein='@einziger', aus='@genau'),
                    txt(BX(1), BH(9) + 0.25, 'Gipfel', 2, 30, ein='@bimodal'), txt(BX(5), BH(10) + 0.25, 'Gipfel', 2, 30, ein='@bimodal')], ein=0.05)),
         MERKE('Zum Mitnehmen: Zwei Fragen beschreiben die Form. Erstens: symmetrisch, linksschief oder rechtsschief? '
               'Der Schwanz gibt den Namen. Zweitens: ein Gipfel oder mehrere, also unimodal oder multimodal?',
               'symmetrisch: beide Seiten spiegelbildlich|rechtsschief: Schwanz nach rechts|linksschief: Schwanz nach links|'
               'unimodal: ein Gipfel|bimodal, multimodal: zwei oder mehr Gipfel'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-form'
HA, HB, HC, HD = [4, 11, 8, 5, 3, 1, 1], [3, 6, 10, 6, 3], [2, 5, 10, 6, 3, 8, 4], [1, 1, 2, 4, 8, 12, 7]
HE, GE = [2, 7, 11, 6, 2, 4, 10, 6], [105, 115, 125, 135, 145, 155, 165, 175, 185]
assert HB == HB[::-1] and len(HE) == 8 and HE.index(11) == 2 and (GE[2] + GE[3]) / 2 == 130 and HE.index(10) == 6 and (GE[6] + GE[7]) / 2 == 170


def gipfel(l):
    return [i for i in range(len(l)) if (i == 0 or l[i] > l[i - 1]) and (i == len(l) - 1 or l[i] > l[i + 1])]


assert gipfel(HA) == [1] and gipfel(HB) == [2] and gipfel(HC) == [2, 5] and gipfel(HD) == [5] and gipfel(HE) == [2, 6]
HK = lambda werte, **kw: yachse(12, 4, name='Anzahl', **kw) + balken(werte, 12, luecke=0, **kw)

clip('kontrolle-form', 'Daten darstellen: Kontrollfragen zur Form einer Verteilung',
     'Fünf Fragen: drei Histogramme benennen (rechtsschief, symmetrisch, zwei Gipfel), die Form einer Altersverteilung '
     'voraussagen und zwei Gipfel im Sachzusammenhang deuten.',
     ['symmetrisch', 'schief', 'unimodal', 'bimodal', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Gipfel liegt links, der lange Schwanz läuft nach rechts aus. Die Verteilung ist rechtsschief.',
            f(r'\fc{\text{rechtsschief}}', 290, 54, ein='@rechtsschief'),
            bild(HK(HA, gegeben=True)
                 + [linie(BX(3), BH(7), BX(6), BH(2.2), 2, 5, ein='@Schwanz'), txt(BX(5), BH(5.6), 'Schwanz', 2, 32, ein='@Schwanz')], ein=0.05)),
         sz('Frage 2',
            'Links und rechts vom Gipfel stehen dieselben Höhen. Das ist symmetrisch, und mit einem einzigen Gipfel unimodal.',
            f(r'\fc{\text{symmetrisch, unimodal}}', 290, 50, ein='@symmetrisch'),
            bild(HK(HB, gegeben=True)
                 + [linie(5.5, Y0, 5.5, Y0 + YH + 0.5, 2, 4, gestrichelt=True, ein='@dieselben')], ein=0.05)),
         sz('Frage 3',
            'Zwei Klassen überragen ihre Nachbarn: die dritte und die sechste. Mit zwei Gipfeln ist die Verteilung bimodal.',
            f(r'\fc{\text{bimodal}}', 290, 54, ein='@bimodal'),
            bild(HK(HC, gegeben=True)
                 + [txt(BX(2), BH(10) + 0.25, 'Gipfel', 2, 30, ein='@dritte'), txt(BX(5), BH(8) + 0.25, 'Gipfel', 2, 30, ein='@sechste')], ein=0.05)),
         sz('Frage 4',
            'Die meisten Werte liegen rechts beim hohen Alter. Der Schwanz mit den wenigen Jüngeren läuft nach links aus: '
            'Die Verteilung ist linksschief.',
            f(r'\fc{\text{linksschief}}', 290, 54, ein='@linksschief'),
            bild(yachse(12, 4, name='Anzahl', gegeben=True) + [txt(X1 + 0.2, Y0 - 0.6, 'Alter', 5, 26, 'end', gegeben=True)]
                 + balken(HD, 12, luecke=0, wachsen=1.0, ein=1.0)
                 + [linie(BX(3), BH(7), BX(0), BH(2.4), 2, 5, ein='@Schwanz'), txt(BX(1), BH(5.6), 'Schwanz', 2, 32, ein='@Schwanz')], ein=0.05)),
         sz('Frage 5',
            'Zwei Gipfel deuten auf zwei Gruppen. Rund hundertdreissig Zentimeter passt zu Ponys, '
            'rund hundertsiebzig Zentimeter zu Pferden.',
            n('zwei Gipfel, zwei Gruppen', 290, 'blau', 44, ein='@deuten'),
            bild(yachse(12, 4, name='Anzahl', gegeben=True) + balken(HE, 12, grenzen=GE, luecke=0, gegeben=True)
                 + [txt(X1 + 0.2, Y0 - 1.15, 'Schulterhöhe [cm]', 5, 26, 'end', gegeben=True),
                    txt(round(X0 + 2.5, 2), BH(11) + 0.25, 'Ponys', 2, 30, ein='@Ponys'),
                    txt(round(X0 + 6.5, 2), BH(10) + 0.25, 'Pferde', 2, 30, ein='@Pferden')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Im Bild siehst du ein Histogramm. Welche Form hat die Verteilung?',
              ['symmetrisch', 'linksschief', 'rechtsschief'], 2,
              {0: 'Vergleiche die beiden Seiten des Gipfels: Laufen sie gleich weit aus?',
               1: 'Der Name richtet sich nach dem Schwanz. Auf welcher Seite läuft die Verteilung aus?'}),
         wahl('Frage 2', 'Ein neues Histogramm mit einem Gipfel. Welche Form hat es?',
              ['symmetrisch', 'rechtsschief', 'linksschief'], 0,
              {1: 'Vergleiche die beiden Seiten des Gipfels: Läuft die rechte weiter aus als die linke?',
               2: 'Vergleiche die beiden Seiten des Gipfels: Läuft die linke weiter aus als die rechte?'}),
         wahl('Frage 3', 'Und dieses Histogramm: Wie viele Gipfel hat es?',
              ['einen', 'zwei', 'sieben'], 1,
              {0: 'Such alle Klassen, die höher sind als ihre Nachbarn.',
               2: 'Sieben ist die Anzahl der Klassen. Ein Gipfel ragt über seine Nachbarn hinaus.'}),
         wahl('Frage 4', 'Fast alle Gäste sind über 70, einzelne viel jünger. Welche Form hat das Alter?',
              ['linksschief', 'rechtsschief', 'symmetrisch'], 0,
              {1: 'Wo liegt der Gipfel, bei den Jungen oder bei den Alten? Wo bleibt dann der Schwanz?',
               2: 'Symmetrisch hiesse: Junge und Alte gleich häufig. Wo liegen hier die meisten?'}),
         wahl('Frage 5', 'Reitstall: Die Schulterhöhe der Tiere hat zwei Gipfel, bei 130 cm und 170 cm. Warum?',
              ['Zufall', 'Messfehler', 'zwei Gruppen'], 2,
              {0: 'Zufall gäbe kleine Zacken, nicht zwei so klare Gipfel. Welche Tiere sind 130 cm hoch?',
               1: 'Ein Messfehler träfe einzelne Werte, nicht so viele. Welche Tiere sind 130 cm hoch?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Zehn Lernzeiten (Stunden pro Woche) als Rangliste; Verfahren wie im Clip g4-2-boxplot-erstellen der Themenseite
# (Median der Hälften, bei ungeradem n ohne den Median), andere Zahlen.
CLIP = 'boxplot'
RL = [0, 2, 3, 3, 4, 5, 5, 6, 6, 7]
RL11 = RL + [9]


def med(l):
    k = len(l)
    return l[k // 2] if k % 2 else (l[k // 2 - 1] + l[k // 2]) / 2


def fuenf(l):
    s = sorted(l)
    h = len(s) // 2
    return (s[0], med(s[:h]), med(s), med(s[len(s) - h:]), s[-1])


assert fuenf(RL) == (0, 3, 4.5, 6, 7) and fuenf(RL11) == (0, 3, 5, 6, 9)
YK = 8.4
KARTEN = lambda **kw: karten(RL, YK, **kw) + [txt(kx(0, 10) - 0.4, YK + 0.75, 'Rangliste: Lernzeit in Stunden', 5, 30, 'start', **kw)]
MITTE = lambda **kw: linie(5.0, YK - 0.75, 5.0, YK + 0.55, 3, 6, **kw)
BOX4 = lambda **kw: boxfig(0, 3, 4.5, 6, 7, 0, 8, 1, y=3.9, name='Lernzeit [h]', **kw)
k11 = lambda i: kx(i, 11, 0.8)
K11 = lambda: (sum([karte(k11(i), YK, zs(v), 5, 34, 0.36) for i, v in enumerate(RL)], [])
               + karte(k11(10), YK, '9', 2, 34, 0.36, ein='@Neun'))

clip('boxplot', 'Daten darstellen: der Boxplot',
     'Von der Rangliste zu den fünf Kennzahlen: kleinster und grösster Wert, Median, unteres und oberes Quartil als Mediane '
     'der Hälften. Daraus entsteht der Boxplot; dazu, wie man ihn liest und was bei ungerader Anzahl gilt.',
     ['Boxplot', 'Median', 'Quartil', 'Rangliste', 'Antennen'], [
         sz('Fünf Kennzahlen',
            'Zehn Lernzeiten als Rangliste, vom kleinsten zum grössten Wert geordnet. Ein Boxplot fasst sie in fünf Kennzahlen zusammen. '
            'Zwei davon siehst du sofort: den kleinsten Wert, null, und den grössten Wert, sieben.',
            titel('Fünf Kennzahlen', 270, 76),
            f(r'x_{\min} = \fa{0}', 430, 50, ein='@kleinsten#2'),
            f(r'x_{\max} = \fa{7}', 540, 50, ein='@grössten#2'),
            bild(KARTEN() + [rahmen(0, 0, YK, 10, 1, ein='@kleinsten#2'), rahmen(9, 9, YK, 10, 1, ein='@grössten#2')], ein=0.05)),
         sz('Median',
            'Die dritte Kennzahl ist der Median: der Wert in der Mitte der Rangliste. Bei zehn Werten liegt die Mitte zwischen dem fünften '
            'und dem sechsten Wert. Der fünfte ist vier, der sechste fünf. Der Median liegt genau dazwischen, bei vier Komma fünf. '
            'Er teilt die Rangliste in zwei Hälften mit je fünf Werten.',
            f(r'\text{Median: Mitte der Rangliste}', 290, 44, ein='@Median'),
            f(r'\dfrac{4 + 5}{2} = \fc{4.5}', 430, 50, ein='@dazwischen'),
            n('zwei Hälften mit je 5 Werten', 580, 'blau', 42, ein='@teilt'),
            bild(KARTEN() + [MITTE(ein='@Mitte#2'), rahmen(4, 4, YK, 10, 2, ein='@fünften'), rahmen(5, 5, YK, 10, 2, ein='@sechsten'),
                             txt(5.0, YK - 1.5, 'Median 4.5', 3, 34, ein='@dazwischen'),
                             txt(kx(2, 10), YK - 2.5, 'untere Hälfte', 1, 30, ein='@Hälften'), txt(kx(7, 10), YK - 2.5, 'obere Hälfte', 1, 30, ein='@Hälften')], ein=0.05)),
         sz('Quartile',
            'Jetzt die Hälften. Die untere Hälfte hat fünf Werte, ihr mittlerer ist drei. Das ist das untere Quartil, Q eins. '
            'Die obere Hälfte hat ebenfalls fünf Werte, ihr mittlerer ist sechs: das obere Quartil, Q drei. '
            'Die Quartile sind also die Mediane der beiden Hälften.',
            f(r'Q_1 = \fc{3}', 290, 50, ein='@eins'),
            f(r'Q_3 = \fc{6}', 400, 50, ein='@drei#2'),
            n('Quartile = Mediane der Hälften', 540, 'blau', 42, ein='@Mediane'),
            bild(KARTEN() + [MITTE(), recht(kx(0, 10) - 0.47, YK - 0.6, kx(4, 10) + 0.47, YK + 0.6, 1, 0, 5, ein='@untere'),
                             rahmen(2, 2, YK, 10, 3, h=0.47, ein='@mittlerer'), txt(kx(2, 10), YK - 1.4, 'Q₁ = 3', 3, 34, ein='@eins'),
                             recht(kx(5, 10) - 0.47, YK - 0.6, kx(9, 10) + 0.47, YK + 0.6, 1, 0, 5, ein='@obere'),
                             rahmen(7, 7, YK, 10, 3, h=0.47, ein='@mittlerer#2'), txt(kx(7, 10), YK - 1.4, 'Q₃ = 6', 3, 34, ein='@drei#2')], ein=0.05)),
         sz('Zeichnen',
            'Jetzt zeichnest du. Über einer Zahlenachse entsteht die Box: Sie reicht vom unteren Quartil drei bis zum oberen Quartil sechs. '
            'Der Strich in der Box markiert den Median bei vier Komma fünf. Und die Antennen reichen bis zum kleinsten Wert null '
            'und bis zum grössten Wert sieben.',
            titel('Boxplot', 270, 76),
            n('Box: von @Q_1@ bis @Q_3@', 410, 'blau', 44, ein='@Box'),
            n('Strich: Median', 500, 'blau', 44, ein='@Strich'),
            n('Antennen: bis @x_{\\min}@ und @x_{\\max}@', 590, 'blau', 44, ein='@Antennen'),
            bild(KARTEN() + BOX4(t={'achse': '@Zahlenachse', 'box': '@Box', 'strich': '@Strich', 'antennen': '@Antennen'}), ein=0.05)),
         sz('Lesen',
            'So liest du einen Boxplot: Die fünf Kennzahlen teilen die Daten in vier Stücke mit je etwa einem Viertel der Werte. '
            'In der Box liegt die mittlere Hälfte. Ein langes Stück heisst nicht viele Werte, sondern weit gestreute Werte: '
            'Hier streut das unterste Viertel von null bis drei am weitesten.',
            n('vier Stücke, je etwa ein Viertel der Werte', 290, 'blau', 40, ein='@Stücke'),
            n('Box: die mittlere Hälfte', 400, 'blau', 42, ein='@mittlere'),
            n('langes Stück = weit gestreut,|nicht: viele Werte', 520, 'rot', 42, ein='@langes'),
            bild(BOX4() + [txt(x, 5.4, '¼', 2, 40, ein='@Stücke') for x in (2.56, 4.89, 6.45, 7.74)]
                 + [recht(1.0 + 8.3 * 3 / 8, 3.25, 1.0 + 8.3 * 6 / 8, 4.55, 2, 0, 8, ein='@mittlere', aus='@langes'),
                    linie(1.0, 3.9, 1.0 + 8.3 * 3 / 8, 3.9, 2, 9, ein='@unterste')], ein=0.05)),
         sz('Ungerade',
            'Und wenn die Anzahl ungerade ist? Kommt ein elfter Wert dazu, die Neun, dann steht der Median selbst in der Liste: '
            'Es ist der sechste Wert, die Fünf. Er gehört zu keiner Hälfte. Die Quartile bestimmst du aus den fünf Werten '
            'links und den fünf Werten rechts von ihm: wieder drei und sechs.',
            f(r'n = 11:\ \text{Median} = \fc{5}', 290, 46, ein='@sechste'),
            n('Der Median gehört zu keiner Hälfte.', 400, 'rot', 42, ein='@keiner'),
            f(r'Q_1 = \fc{3}, \quad Q_3 = \fc{6}', 540, 46, ein='@wieder'),
            bild(K11() + [recht(k11(5) - 0.42, YK - 0.52, k11(5) + 0.42, YK + 0.52, 3, 0, 6, ein='@sechste'),
                          recht(k11(0) - 0.44, YK - 0.62, k11(4) + 0.44, YK + 0.62, 1, 0, 5, ein='@links'),
                          recht(k11(6) - 0.44, YK - 0.62, k11(10) + 0.44, YK + 0.62, 1, 0, 5, ein='@rechts'),
                          txt(k11(2), YK - 1.4, 'Q₁ = 3', 3, 32, ein='@wieder'), txt(k11(8), YK - 1.4, 'Q₃ = 6', 3, 32, ein='@wieder')]
                 + boxfig(0, 3, 5, 6, 9, 0, 10, 1, y=3.9, name='Lernzeit [h]', t={'achse': '@wieder+0.8', 'box': '@wieder+0.8', 'strich': '@wieder+0.8', 'antennen': '@wieder+0.8'}), ein=0.05)),
         MERKE('Zum Mitnehmen: Ordnen, dann den Median bestimmen, dann die Quartile als Mediane der beiden Hälften. '
               'Die Box reicht von Q eins bis Q drei, der Strich zeigt den Median, und die Antennen reichen bis zum kleinsten und zum grössten Wert.',
               'ordnen, dann Median, dann Quartile|Box: von @Q_1@ bis @Q_3@, die mittlere Hälfte|Strich: Median|'
               'Antennen: bis zum kleinsten und grössten Wert'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-boxplot'
BP, RK = (10, 20, 25, 40, 55), [3, 5, 6, 8, 9, 11, 12, 15, 20]
assert fuenf(RK) == (3, 5.5, 9, 13.5, 20) and (10 + 55) / 2 == 32.5 and (3 + 20) / 2 == 11.5 and med([3, 5, 6, 8, 9]) == 6
assert [BP[i + 1] - BP[i] for i in range(4)] == [10, 5, 15, 15]
BK = lambda **kw: boxfig(*BP, 0, 60, 5, y=5.4, h=1.3, zahlen=False, name='Punkte', **kw)
XB = lambda v: round(1.0 + 8.3 * v / 60, 3)
KK = lambda **kw: karten(RK, 6.5, dx=0.95, kb=0.42, **kw) + [txt(kx(0, 9, 0.95) - 0.42, 7.3, 'Rangliste', 5, 30, 'start', **kw)]

clip('kontrolle-boxplot', 'Daten darstellen: Kontrollfragen zum Boxplot',
     'Fünf Fragen: an einem Boxplot den Median ablesen, den Anteil der Werte in der Box angeben und das dichteste Stück '
     'finden; an einer Rangliste mit neun Werten Median und unteres Quartil bestimmen.',
     ['Boxplot', 'Median', 'Quartil', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Median ist der Strich in der Box. Er steht bei fünfundzwanzig.',
            f(r'\text{Median} = \fc{25}', 290, 54, ein='@steht'),
            bild(BK(gegeben=True) + [txt(XB(25), 6.4, '25', 3, 34, ein='@steht')], ein=0.05)),
         sz('Frage 2',
            'Die Box reicht vom unteren bis zum oberen Quartil. Sie umfasst zwei der vier Stücke, also etwa die Hälfte der Werte.',
            n('Box: die mittlere Hälfte', 290, 'blau', 44, ein='@Hälfte'),
            bild(BK(gegeben=True) + [txt(XB(v), 6.4, '¼', 2, 38, ein='@Stücke') for v in (15, 22.5, 32.5, 47.5)]
                 + [recht(XB(20), 4.65, XB(40), 6.15, 2, 0, 8, ein='@umfasst')], ein=0.05)),
         sz('Frage 3',
            'Jedes Stück enthält etwa ein Viertel der Werte. Das kürzeste Stück reicht von zwanzig bis fünfundzwanzig: '
            'Dort liegen die Werte am dichtesten beisammen.',
            n('kürzestes Stück = dichteste Werte', 290, 'blau', 42, ein='@kürzeste'),
            bild(BK(gegeben=True) + [recht(XB(20), 4.65, XB(25), 6.15, 2, 0.25, 8, ein='@kürzeste')], ein=0.05)),
         sz('Frage 4',
            'Bei neun Werten ist der fünfte der mittlere: vier Werte stehen vor ihm, vier nach ihm. Der Median ist neun.',
            f(r'\text{Median} = \fc{9}', 290, 54, ein='@Median'),
            bild(KK(gegeben=True) + [rahmen(4, 4, 6.5, 9, 3, dx=0.95, ein='@fünfte')], ein=0.05)),
         sz('Frage 5',
            'Der Median gehört zu keiner Hälfte. Links von ihm stehen drei, fünf, sechs und acht. '
            'Die Mitte liegt zwischen fünf und sechs: Das untere Quartil ist fünf Komma fünf.',
            f(r'Q_1 = \dfrac{5 + 6}{2} = \fc{5.5}', 300, 50, ein='@zwischen'),
            bild(KK(gegeben=True) + [rahmen(4, 4, 6.5, 9, 3, dx=0.95, ein='@Median'),
                                     recht(kx(0, 9, 0.95) - 0.5, 5.85, kx(3, 9, 0.95) + 0.5, 7.15, 1, 0, 5, ein='@Links'),
                                     linie(kx(1.5, 9, 0.95), 5.6, kx(1.5, 9, 0.95), 7.0, 3, 6, ein='@zwischen'),
                                     txt(kx(1.5, 9, 0.95), 4.9, 'Q₁ = 5.5', 3, 34, ein='@zwischen')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Der Boxplot zeigt die Punktzahlen eines Tests. Wie gross ist der Median?',
              ['20', '25', '32.5'], 1,
              {0: 'Bei 20 beginnt die Box: Das ist das untere Quartil. Woran erkennst du den Median?',
               2: '32.5 ist die Mitte zwischen kleinstem und grösstem Wert. Woran erkennst du den Median?'}),
         wahl('Frage 2', 'Welcher Anteil der Punktzahlen liegt in der Box, also zwischen 20 und 40 Punkten?',
              ['etwa die Hälfte', 'etwa ein Viertel', 'fast alle'], 0,
              {1: 'Ein Viertel liegt in jedem der vier Stücke. Aus wie vielen Stücken besteht die Box?',
               2: 'Auch in den Antennen liegen Werte. Wie viele der vier Stücke liegen ausserhalb der Box?'}),
         wahl('Frage 3', 'Wo liegen die Punktzahlen am dichtesten?',
              ['rechte Antenne', 'linke Antenne', 'linke Boxhälfte'], 2,
              {0: 'Welches Stück ist am kürzesten? Dort ist es eng.',
               1: 'Gibt es ein noch kürzeres Stück?'}),
         wahl('Frage 4', 'Eine neue Rangliste mit neun Werten steht im Bild. Wie gross ist der Median?',
              ['11.5', '8', '9'], 2,
              {0: '11.5 ist die Mitte zwischen kleinstem und grösstem Wert. Zähl in der Rangliste ab.',
               1: 'Zähl nochmals: Wie viele Werte stehen vor dem mittleren, wie viele nach ihm?'}),
         wahl('Frage 5', 'Bestimme für dieselbe Rangliste das untere Quartil.',
              ['5.5', '5', '6'], 0,
              {1: 'Die untere Hälfte hat eine gerade Anzahl Werte. Wo liegt dann ihre Mitte?',
               2: 'Zähl die Werte der unteren Hälfte: Gehört der Median dazu?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Körpergrösse und Schuhgrösse (Beispiel der Themenseite, Abschnitt «Bivariate Daten»), eigene Zahlen.
CLIP = 'streudiagramm'
PW = [(155, 36), (158, 37), (160, 37), (162, 38), (163, 39), (165, 38), (166, 39), (168, 40), (169, 39), (171, 41), (172, 40),
      (173, 41), (175, 42), (176, 41), (178, 43), (179, 42), (181, 43), (183, 44), (185, 44), (187, 45)]
assert len(PW) == 20 and all(150 < x < 190 and 34 < y < 46 for x, y in PW)
S5 = lambda: streu((150, 190, 10), (34, 46, 2), 'Körpergrösse [cm]', 'Schuhgrösse')
_, X5, Y5 = S5()
FALL = [(1.0, 8.6), (1.4, 7.6), (2.1, 8.0), (2.6, 6.9), (3.2, 7.3), (3.7, 6.1), (4.3, 6.5), (4.8, 5.4), (5.4, 5.8), (5.9, 4.6), (6.5, 4.9),
        (7.0, 3.8), (7.5, 4.2), (8.1, 3.0), (8.6, 3.4), (9.0, 2.4)]
LOS = [(1.2, 4.1), (1.6, 7.9), (2.2, 2.9), (2.7, 6.2), (3.1, 8.4), (3.8, 3.6), (4.2, 5.5), (4.9, 7.6), (5.3, 2.6), (6.0, 6.6), (6.4, 4.3),
       (7.1, 8.1), (7.4, 3.1), (8.2, 5.9), (8.5, 7.2), (9.0, 4.0)]
assert len(FALL) == len(LOS) == 16
FX = lambda x: round(1.7 + 7.6 * (x - 0.5) / 9.0, 3)
FY = lambda y: round(1.9 + 6.7 * (y - 1.5) / 8.0, 3)
KREUZ = lambda **kw: [linie(1.7, 1.9, 9.65, 1.9, 5, 3, **kw), linie(1.7, 1.9, 1.7, 9.05, 5, 3, **kw),
                      dict(dict(art='vieleck', punkte=[[9.65, 1.78], [9.9, 1.9], [9.65, 2.02]], farbe=5, fuellung=1, dicke=2), **kw),
                      dict(dict(art='vieleck', punkte=[[1.58, 9.05], [1.7, 9.3], [1.82, 9.05]], farbe=5, fuellung=1, dicke=2), **kw)]


def zeile5(i, frage, name, anker):
    y = 8.6 - 1.65 * i
    icon = {
        0: [recht(0.7 + 0.42 * k, y - 0.25, 1.0 + 0.42 * k, y - 0.25 + h, 1, 0.4, 2, ein=anker) for k, h in enumerate([0.9, 0.5, 0.7])],
        1: [dict(art='kreis', m=[1.3, y + 0.2], r=0.55, farbe=1, fuellung=0.12, dicke=2, ein=anker),
            dict(art='sektor', m=[1.3, y + 0.2], r=0.55, von=-30, bis=90, farbe=1, fuellung=0.5, dicke=2, ein=anker)],
        2: [recht(0.7 + 0.32 * k, y - 0.25, 1.02 + 0.32 * k, y - 0.25 + h, 1, 0.4, 2, ein=anker) for k, h in enumerate([0.4, 0.9, 0.7, 0.3])],
        3: [recht(1.0, y - 0.05, 1.6, y + 0.45, 1, 0.3, 2, ein=anker), linie(0.6, y + 0.2, 1.0, y + 0.2, 1, 2, ein=anker),
            linie(1.6, y + 0.2, 2.05, y + 0.2, 1, 2, ein=anker), linie(1.25, y - 0.05, 1.25, y + 0.45, 3, 4, ein=anker)],
        4: [pkt(0.7 + 0.3 * k, y - 0.2 + q, 1, r=0.08, ein=anker) for k, q in enumerate([0.0, 0.25, 0.2, 0.55, 0.6])],
    }[i]
    return icon + [txt(2.5, y + 0.3, frage, 5, 28, 'start', ein=anker), txt(2.5, y - 0.35, name, 1, 34, 'start', ein=_plus(anker, 0.9))]


clip('streudiagramm', 'Daten darstellen: Streudiagramm und Diagrammwahl',
     'Zwei Merkmale je Person: Jede Person wird zu einem Punkt, die Punktwolke zeigt einen positiven, negativen oder keinen '
     'Zusammenhang. Warum ein Zusammenhang keine Ursache ist, und welches der fünf Diagramme zu welchen Daten passt.',
     ['Streudiagramm', 'bivariat', 'Zusammenhang', 'Korrelation', 'Diagrammwahl'], [
         sz('Zwei Merkmale',
            'Bisher ging es um ein einzelnes Merkmal. Jetzt werden bei jeder Person zwei Merkmale erhoben: die Körpergrösse und die Schuhgrösse. '
            'Solche Daten heissen bivariat. Jede Person wird zu einem Punkt: nach rechts die Körpergrösse, nach oben die Schuhgrösse. '
            'Wer hundertsiebzig Zentimeter misst und Schuhgrösse vierzig trägt, steht bei hundertsiebzig, vierzig.',
            titel('Zwei Merkmale', 270, 76),
            f(r'\text{bivariat: zwei Merkmale je Person}', 410, 42, ein='@bivariat'),
            f(r'\text{eine Person} \;\to\; \text{ein Punkt}', 510, 44, ein='@Punkt'),
            f(r'\fb{(170 \mid 40)}', 630, 52, ein='@steht'),
            bild(S5()[0] + [linie(X5(170), Y5(34), X5(170), Y5(40), 2, 3, gestrichelt=True, ein='@misst'),
                       linie(X5(150), Y5(40), X5(170), Y5(40), 2, 3, gestrichelt=True, ein='@trägt'),
                       pkt(X5(170), Y5(40), 2, r=0.17, ein='@steht')], ein=0.05)),
         sz('Punktwolke',
            'Kommen zwanzig weitere Personen dazu, entsteht eine Punktwolke. Sie steigt von links unten nach rechts oben: '
            'Grössere Personen tragen eher grössere Schuhe. Das ist ein positiver Zusammenhang. Dieses Bild heisst Streudiagramm.',
            titel('Streudiagramm', 270, 76),
            f(r'\fa{\text{positiver Zusammenhang}}', 420, 46, ein='@positiver'),
            n('je grösser @x@, desto grösser eher @y@', 520, 'blau', 42, ein='@positiver+1.0'),
            bild(S5()[0] + [pkt(X5(170), Y5(40), 2, r=0.17)]
                 + [pkt(X5(x), Y5(y), 1, r=0.15, ein=_plus('@dazu', round(0.07 * i, 2))) for i, (x, y) in enumerate(PW)]
                 + [linie(X5(154), Y5(35.3), X5(188), Y5(45.3), 1, 4, gestrichelt=True, ein='@steigt', aus='@Zusammenhang')], ein=0.05)),
         sz('Andere Wolken',
            'Fällt die Wolke von links oben nach rechts unten, ist der Zusammenhang negativ: Je älter ein Velo, desto tiefer sein Preis. '
            'Liegt die Wolke dagegen ohne Richtung da, gibt es keinen erkennbaren Zusammenhang, etwa zwischen Schuhgrösse und Mathenote.',
            f(r'\fb{\text{negativer Zusammenhang}}', 290, 46, ein='@negativ', aus='@dagegen'),
            n('je grösser @x@, desto kleiner eher @y@', 390, 'blau', 42, ein='@älter', aus='@dagegen'),
            f(r'\text{kein Zusammenhang}', 540, 46, ein='@keinen'),
            bild(KREUZ() + [pkt(FX(a[0]), FY(a[1]), 1, r=0.15, bewegung=[['@dagegen', {}], ['@dagegen+1.8', {'m': [FX(b[0]), FY(b[1])]}]]) for a, b in zip(FALL, LOS)]
                 + [txt(9.9, 1.15, 'Alter des Velos', 5, 28, 'end', aus='@dagegen'), txt(0.6, 9.55, 'Preis', 5, 28, 'start', aus='@dagegen'),
                    txt(9.9, 1.15, 'Schuhgrösse', 5, 28, 'end', ein='@dagegen+1.0'), txt(0.6, 9.55, 'Mathenote', 5, 28, 'start', ein='@dagegen+1.0')], ein=0.05)),
         sz('Keine Ursache',
            'Vorsicht beim Deuten: Ein Zusammenhang ist noch keine Ursache. An Tagen mit hohem Eisverkauf gibt es auch viele Sonnenbrände. '
            'Aber Eis verursacht keinen Sonnenbrand: Beides hängt von einer dritten Grösse ab, der Sonne.',
            n('Zusammenhang ist nicht Ursache.', 290, 'rot', 44, ein='@Ursache'),
            n('dritte Grösse: die Sonne', 420, 'blau', 44, ein='@dritten'),
            bild(karte(2.6, 3.6, 'Eisverkauf', 1, 32, 1.7, 0.55, ein='@Eisverkauf') + karte(7.4, 3.6, 'Sonnenbrände', 1, 32, 1.9, 0.55, ein='@Sonnenbrände')
                 + [linie(4.4, 3.6, 5.4, 3.6, 4, 4, gestrichelt=True, ein='@Aber'), linie(4.7, 3.3, 5.1, 3.9, 4, 6, ein='@Aber'), linie(4.7, 3.9, 5.1, 3.3, 4, 6, ein='@Aber')]
                 + karte(5.0, 7.6, 'Sonne', 2, 36, 1.3, 0.6, ein='@dritten')
                 + [linie(4.3, 6.9, 2.9, 4.3, 2, 5, ein='@dritten+0.5'), linie(5.7, 6.9, 7.1, 4.3, 2, 5, ein='@dritten+0.5')], ein=0.05)),
         sz('Welches Diagramm',
            'Damit kennst du fünf Diagramme. Welches passt, entscheiden die Daten und die Frage. Kategorien vergleichen: Balkendiagramm. '
            'Anteile am Ganzen: Kuchendiagramm. Die Form einer Verteilung: Histogramm. Median und Streuung, auch für mehrere Gruppen: Boxplot. '
            'Und der Zusammenhang zweier Merkmale: Streudiagramm.',
            titel('Welches Diagramm?', 270, 68),
            n('Erst: Was für Daten?|Dann: Was will ich zeigen?', 420, 'blau', 44, ein='@entscheiden'),
            bild(zeile5(0, 'Kategorien vergleichen', 'Balkendiagramm', '@Kategorien') + zeile5(1, 'Anteile am Ganzen', 'Kuchendiagramm', '@Anteile')
                 + zeile5(2, 'Form einer Verteilung', 'Histogramm', '@Form') + zeile5(3, 'Median und Streuung, Gruppen', 'Boxplot', '@Median')
                 + zeile5(4, 'Zusammenhang zweier Merkmale', 'Streudiagramm', '@Zusammenhang'), ein=0.05)),
         MERKE('Zum Mitnehmen: Im Streudiagramm ist jede Person ein Punkt mit zwei Werten. Steigt die Wolke, ist der Zusammenhang positiv, '
               'fällt sie, ist er negativ. Ein Zusammenhang beweist keine Ursache. Und das Diagramm wählst du nach den Daten und nach der Frage.',
               'Streudiagramm: ein Punkt je Person, zwei Merkmale|Wolke steigt: positiver Zusammenhang|Wolke fällt: negativer Zusammenhang|'
               'Zusammenhang ist nicht Ursache|Diagramm: nach Daten und Frage wählen'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-streudiagramm'
VELO = [(1, 900), (1, 820), (2, 800), (2, 700), (3, 720), (4, 640), (5, 600), (5, 520), (6, 540), (7, 460), (8, 420)]     # Mietzimmer: (Weg ins Zentrum in km, Miete)
S6 = lambda: streu((0, 8, 1), (0, 1000, 200), 'Weg ins Zentrum [km]', 'Miete [Fr.]', gegeben=True)
_, X6, Y6 = S6()
WOLKE6 = lambda **kw: S6()[0] + [pkt(X6(x), Y6(y), 1, r=0.15, gegeben=True) for x, y in VELO] + [pkt(X6(3), Y6(600), kw.get('p', 1), r=0.17, gegeben=True)]
assert len(VELO) + 1 == 12 and (3, 720) in VELO and (3, 600) not in VELO

clip('kontrolle-streudiagramm', 'Daten darstellen: Kontrollfragen zu Streudiagramm und Diagrammwahl',
     'Fünf Fragen: den Zusammenhang einer Punktwolke benennen, einen Punkt deuten, Zusammenhang und Ursache trennen und '
     'zweimal das passende Diagramm wählen.',
     ['Streudiagramm', 'Zusammenhang', 'Ursache', 'Diagrammwahl', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Wolke fällt von links oben nach rechts unten: Je weiter der Weg ins Zentrum, desto tiefer die Miete. Der Zusammenhang ist negativ.',
            f(r'\fc{\text{negativer Zusammenhang}}', 290, 46, ein='@negativ'),
            bild(WOLKE6() + [linie(X6(0.6), Y6(900), X6(8.2), Y6(410), 2, 4, gestrichelt=True, ein='@fällt')], ein=0.05)),
         sz('Frage 2',
            'Jeder Punkt ist ein einzelnes Zimmer mit zwei Werten: Dieses hier liegt drei Kilometer vom Zentrum und kostet sechshundert Franken.',
            f(r'\fb{(3 \mid 600)}', 290, 52, ein='@Dieses'),
            n('3 km zum Zentrum, 600 Franken', 400, 'blau', 42, ein='@kostet'),
            bild(WOLKE6(p=2) + [dict(art='kreis', m=[X6(3), Y6(600)], r=0.36, farbe=2, fuellung=0, dicke=5, gegeben=True),
                                linie(X6(3), Y6(0), X6(3), Y6(600), 2, 3, gestrichelt=True, ein='@drei'),
                                linie(X6(0), Y6(600), X6(3), Y6(600), 2, 3, gestrichelt=True, ein='@kostet')], ein=0.05)),
         sz('Frage 3',
            'Ein grosser Brand braucht viele Feuerwehrleute und richtet viel Schaden an. '
            'Die dritte Grösse, die Grösse des Brandes, erklärt beides.',
            n('dritte Grösse: Grösse des Brandes', 290, 'blau', 42, ein='@dritte'),
            bild(karte(2.6, 3.6, 'Feuerwehrleute', 1, 30, 1.9, 0.55, gegeben=True) + karte(7.4, 3.6, 'Schaden', 1, 30, 1.5, 0.55, gegeben=True)
                 + karte(5.0, 7.6, 'Grösse des Brandes', 2, 32, 2.4, 0.6, ein='@dritte')
                 + [linie(4.3, 6.9, 2.9, 4.3, 2, 5, ein='@erklärt'), linie(5.7, 6.9, 7.1, 4.3, 2, 5, ein='@erklärt')], ein=0.05)),
         sz('Frage 4',
            'Die Musikrichtung ist kategorial. Die Häufigkeiten der fünf Kategorien vergleichst du im Balkendiagramm.',
            f(r'\text{kategorial} \;\to\; \fc{\text{Balkendiagramm}}', 290, 44, ein='@Balkendiagramm'),
            bild([txt(5.0, 9.2, '80 Lernende, 5 Musikrichtungen', 5, 32, gegeben=True)]
                 + yachse(30, 10, yh=5.2) + balken([24, 19, 16, 12, 9], 30, namen=['Pop', 'Rap', 'Rock', 'Techno', 'andere'], yh=5.2, wachsen='@vergleichst', ein=1.0), ein=0.05)),
         sz('Frage 5',
            'Für jede Mannschaft ein Boxplot über derselben Achse: So siehst du auf einen Blick, wer schneller ist und wer stärker streut.',
            n('zwei Boxplots, eine Achse', 290, 'blau', 44, ein='@Boxplot'),
            bild([txt(5.0, 9.2, '2 Mannschaften, je 15 Laufzeiten', 5, 32, gegeben=True)]
                 + boxfig(3.4, 3.7, 3.9, 4.2, 4.6, 3, 5, 0.5, y=6.6, h=0.9, zahlen=False, achse=False, ein='@Boxplot')
                 + boxfig(3.2, 3.9, 4.3, 4.6, 4.9, 3, 5, 0.5, y=4.8, h=0.9, farbe=2, zahlen=False, name='Zeit [min]', ein='@Boxplot')
                 + [txt(0.4, 6.5, 'A', 1, 32, ein='@Boxplot'), txt(0.4, 4.7, 'B', 2, 32, ein='@Boxplot')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Zwölf Mietzimmer: Weg ins Zentrum und Miete. Welchen Zusammenhang siehst du?',
              ['ein positiver', 'ein negativer', 'keiner'], 1,
              {0: 'Positiv hiesse: je weiter weg, desto teurer. Wohin läuft die Wolke von links nach rechts?',
               2: 'Die Punkte liegen nicht ungeordnet da. Wohin läuft die Wolke von links nach rechts?'}),
         wahl('Frage 2', 'Was bedeutet der orange Punkt?',
              ['1 Zimmer: 3 km, 600 Fr.', '3 Zimmer: 600 Fr.', 'jedes Zimmer bei 3 km'], 0,
              {1: 'Ein Punkt ist ein Zimmer. Lies beide Achsen ab.',
               2: 'Bei 3 km liegen zwei Punkte. Wofür steht einer?'},
              sprich='Was bedeutet der orange Punkt?'),
         wahl('Frage 3', 'Je mehr Feuerwehrleute, desto grösser der Schaden. Also weniger schicken?',
              ['ja', 'nein, negativ', 'nein, Brandgrösse'], 2,
              {0: 'Wovon hängt ab, wie viele Feuerwehrleute ausrücken?',
               1: 'Mehr Leute, mehr Schaden: Ist das wirklich ein negativer Zusammenhang?'}),
         wahl('Frage 4', 'Achtzig Lernende nennen ihre liebste Musikrichtung. Welches Diagramm passt?',
              ['Histogramm', 'Balkendiagramm', 'Boxplot'], 1,
              {0: 'Ein Histogramm braucht eine Zahlenachse. Welche Art Merkmal ist die Musikrichtung?',
               2: 'Ein Boxplot braucht eine Rangliste. Lassen sich Musikrichtungen der Grösse nach ordnen?'}),
         wahl('Frage 5', 'Zwei Mannschaften: Median und Streuung der Laufzeiten vergleichen. Womit?',
              ['Boxplot', 'Histogramm', 'Streudiagramm'], 0,
              {1: 'Ein Histogramm zeigt die Form. Den Median liest du dort nicht direkt ab.',
               2: 'Ein Streudiagramm braucht je Objekt zwei Merkmale. Hier ist es eines, in zwei Gruppen.'}),
     ], art='Kontrollclip')

# ---------------------------------------------------------------- Schlussprüfung
lage = [0, 0, 0]
for name, rr in RICHTIG.items():
    for r_ in rr:
        lage[r_] += 1
print('Lage der richtigen Antwort (1./2./3.):', lage, '·', RICHTIG)
assert min(lage) >= 5, 'richtige Antwort zu einseitig verteilt'
if os.environ.get('SPRICH'):
    for nm in FOLGE:
        p = R + 'clips/' + PREFIX + nm + '.json'
        for q in json.load(open(p)).get('fragen', []):
            print(nm, '|', q['sprich'], '|', ' / '.join(q['rueck_sprich'].values()))
if UNAUFGELOEST:
    print('UNAUFGELOESTE ANKER:', UNAUFGELOEST)
