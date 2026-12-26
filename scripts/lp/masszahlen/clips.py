"""Erzeugt die zehn Drehbücher des Leitprogramms Masszahlen (GF 4.3, 24.12.2026).

  python3 scripts/lp/masszahlen/clips.py

Clips `g4-3-lp-*`, Reihe «Daten zusammenfassen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text.
Ankermaschine und Bausteine wörtlich aus scripts/lp/datenanalyse-grundlagen/clips.py (Leitprogramm GF 4.1).

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Bild: wie im Leitprogramm 4.1 ein `graf` ohne Achsen und Karo mit dem Fenster 0…10 × 0…10 (76 px je Einheit);
gezeichnet wird mit `figuren` (Wertkarten, Punkte auf dem Zahlenstrahl, Säulen, Tabellenzellen), bewegt mit
`bewegung` an den Figuren.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = die Daten (Werte, betrachteter Wert, Datenbereich)                      \\fa{…}
  2 orange = was mit Rängen arbeitet: Rang, Median, Quartile, Quartilsdifferenz        \\fb{…}
  3 grün   = was mit allen Werten rechnet: Mittelwert, Abweichungen, Standardabweichung \\fc{…}
  4 rot    = Fehler, Ausreisser                                                       \\fd{…}
  5 Tinte  = neutral (auch der Modus)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene (Urliste, Rangliste, Angaben).
Alles andere — links wie im Bild — erscheint frühestens 1.0 s nach der Antwort; `sz()` erzwingt es für jede
Figur, die nicht `gegeben=True` trägt.

Feste Datensätze: Jede Liste, die ein Clip zeigt, wird mit `DATEN()` angemeldet und am Schluss nach
`feste-listen.json` geschrieben; seite.py sperrt sie für die Zufallsübungen (HOWTO §15, Sperrliste maschinell).
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g4-3-lp-'
GX, GY, GB, GH, LX, OX = 1010, 175, 760, 760, 150, 700
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []
MEHRDEUTIG = set()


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
    if len(treffer) > 1:
        # Der Anker passt auf mehrere Wörter (auch als Wortanfang: «@Q» trifft «Quartile»). Mit ANKERLISTE=1 druckt das
        # Skript am Schluss jede solche Stelle mit dem gewählten Wort im Zusammenhang — von Hand durchsehen (Prüfung M2–M4).
        W_ = spr.split()
        MEHRDEUTIG.add('%s / %s: «%s» → Nr. %d von %d: %s' % (CLIP, szene, a, nr, len(treffer), ' | '.join(
            ('▶ ' if k == i else '') + ' '.join(W_[max(0, k - 3):k + 3]) for k in treffer)))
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
def bild(figuren, ein=0.05, **kw):
    """Das Bild rechts: Fenster 0…10 × 0…10 ohne Achsen und Karo, nur Figuren."""
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             xbereich=[0, 10], ybereich=[0, 10], achsen=False, raster=False, figuren=figuren)
    g.update(kw)
    return g


def pkt(x, y, farbe=5, voll=False, r=0.17, **kw):
    """Eine Person: Kreis, gefüllt oder hohl."""
    d = dict(art='kreis', m=[x, y], r=r, farbe=farbe, fuellung=1 if voll else 0, dicke=3)
    d.update(kw)
    return d


def txt(x, y, text, farbe=5, g=34, anker='middle', **kw):
    d = dict(art='text', bei=[x, y], text=text, farbe=farbe, groesse=g, kursiv=False, anker=anker)
    d.update(kw)
    return d


def recht(x0, y0, x1, y1, farbe=5, fuellung=0, dicke=3, **kw):
    d = dict(art='vieleck', punkte=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], farbe=farbe, fuellung=fuellung, dicke=dicke)
    d.update(kw)
    return d


def linie(x0, y0, x1, y1, farbe=5, dicke=2, **kw):
    d = dict(art='strecke', von=[x0, y0], bis=[x1, y1], farbe=farbe, dicke=dicke)
    d.update(kw)
    return d


KB, KH = 0.42, 0.40          # halbe Kartenbreite und -höhe


def karte(x, y, text, farbe=5, g=40, nach=None, KB=KB, **kw):
    """Eine Wertkarte (Rahmen + Zahl). nach = (t0, t1, x2, y2): fährt zwischen t0 und t1 nach (x2 | y2)."""
    r = recht(x - KB, y - KH, x + KB, y + KH, farbe, 0.08, 3, **kw)
    t = txt(x, y - 0.17, text, farbe, g, **kw)
    if nach:
        t0, t1, x2, y2 = nach
        r['bewegung'] = [[t0, {}], [t1, {'punkte': [[x2 - KB, y2 - KH], [x2 + KB, y2 - KH], [x2 + KB, y2 + KH], [x2 - KB, y2 + KH]]}]]
        t['bewegung'] = [[t0, {}], [t1, {'bei': [x2, y2 - 0.17]}]]
    return [r, t]


def f(t, y, g=50, ein=0.8, x=LX, **kw):
    d = dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)
    d.update(kw)
    return d


def n(t, y, farbe='blau', g=42, ein=2.4, **kw):
    d = dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)
    d.update(kw)
    return d


def titel(t, y=270, g=76):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def _plus(t, dt):
    """Zeit plus Versatz — auch für Wortanker: '@wort' + 0.22 → '@wort+0.22', '@wort+0.6' + 0.4 → '@wort+1.00'."""
    if not isinstance(t, str):
        return round(t + dt, 2)
    m = re.match(r'(.*?)([+\-]\d+(?:\.\d+)?)?$', t)
    return '%s%+.2f' % (m.group(1), float(m.group(2) or 0) + dt)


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


def wahl(szene, text, opt, richtig, rueck, sprich, rueck_sprich, bei=0.3):
    """Reihenfolge der Antworten wie angegeben — die Lage der richtigen ist von Hand über die Fragen verteilt
    (Prüfung am Schluss des Skripts). Vorgelesen wird nur die Frage, nicht die Antworten."""
    r = {str(i): v for i, v in rueck.items()}
    r[str(richtig)] = 'Ja.'
    return {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': opt, 'richtig': richtig,
            'rueck': r, 'sprich': sprich, 'rueck_sprich': {str(i): v for i, v in rueck_sprich.items()}}


JETZT = lambda: sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
                   titel('Jetzt du', 280, 86),
                   n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))
MERKE = lambda spr, notiz, g=42: sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))


FOLGE = {'lagemasse': 1, 'kontrolle-lagemasse': 2, 'quartile': 3, 'kontrolle-quartile': 4, 'standardabweichung': 5,
         'kontrolle-standardabweichung': 6, 'hilfsmittel': 7, 'kontrolle-hilfsmittel': 8, 'entscheiden': 9,
         'kontrolle-entscheiden': 10}
RICHTIG = {}
FESTE = {}           # Name → Liste: jeder Datensatz, den ein Clip zeigt (→ feste-listen.json → Sperrliste der Seite)


def DATEN(name, werte):
    FESTE[name] = list(werte)
    return list(werte)


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        alte = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alte}
        je_name = {q['name']: q.get('dauer') for q in alte}
        for q in szenen:
            # Geänderter Sprechertext: die alte Dauer der gleichnamigen Szene bleibt stehen, bis die Szene neu vertont
            # ist — `build-clip-ton.py --szenen` braucht sie, um die bisherige Spur zu zerlegen.
            d_ = frueher.get((q['name'], q['sprecher'])) or je_name.get(q['name'])
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Datenanalyse · Masszahlen',
         'fach': 'Grundlagenfach', 'lerngebiet': '4 · Datenanalyse',
         'lektion': ['g4-3'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Daten zusammenfassen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms masszahlen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        RICHTIG[name] = [q['richtig'] for q in fragen]
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


# ---------------------------------------------------------------- Wertkarten in einer Reihe
YU, YR, YN = 8.0, 5.0, 3.95                                     # Zeilen: Urliste, Rangliste, Rangnummern


def kx(i, anzahl, dx=1.1):
    """x der i-ten Karte, die Reihe mittig im Bild."""
    return round(5.0 + (i - (anzahl - 1) / 2) * dx, 3)


def zs(v):
    return ('%g' % v).replace('-', '−')


def reihe(werte, y, ein=None, gegeben=False, farbe=5, dx=1.1, g=40, **kw):
    """Karten in der angegebenen Reihenfolge; ein = eine Zeit für alle oder eine Liste."""
    fig = []
    for i, v in enumerate(werte):
        k = dict(kw)
        if ein is not None:
            k['ein'] = ein[i] if isinstance(ein, list) else ein
        if gegeben:
            k['gegeben'] = True
        fig += karte(kx(i, len(werte), dx), y, v if isinstance(v, str) else zs(v), farbe, g, **k)
    return fig


def sortieren(werte, t0, dt=0.11, dauer_=1.3, y0=YU, y1=YR, farbe=5, dx=1.1):
    """Kopien der Urliste-Karten fahren an ihren Platz in der Rangliste (gestaffelt in der Reihenfolge der Ränge)."""
    ordnung = sorted(range(len(werte)), key=lambda i: (werte[i], i))
    fig = []
    for rang, i in enumerate(ordnung):
        a = _plus(t0, round(rang * dt, 2))
        fig += karte(kx(i, len(werte), dx), y0, zs(werte[i]), farbe,
                     nach=(a, _plus(a, dauer_), kx(rang, len(werte), dx), y1), ein=t0)
    return fig


def raenge(anzahl, ein, y=YN, farbe=2, g=30, dx=1.1, **kw):
    return [txt(kx(i, anzahl, dx), y, str(i + 1), farbe, g, ein=ein, **kw) for i in range(anzahl)]


def rahmen(i0, i1, y, anzahl, farbe, ein=None, aus=None, h=0.52, dx=1.1, **kw):
    d = recht(kx(i0, anzahl, dx) - 0.5, y - h, kx(i1, anzahl, dx) + 0.5, y + h, farbe, 0, 6, **kw)
    if ein is not None:
        d['ein'] = ein
    if aus is not None:
        d['aus'] = aus
    return d


def titelzeile(text, y, x=None, anzahl=7, dx=1.1, farbe=5, **kw):
    return txt((kx(0, anzahl, dx) - 0.42) if x is None else x, y + 0.75, text, farbe, 34, 'start', **kw)


# ---------------------------------------------------------------- Zahlenstrahl mit Punkten
def strahl(v0, v1, y, marken, x0=1.0, x1=9.0, name=None, g=28, text=None, **kw):
    """Zahlenstrahl von v0 bis v1 auf der Höhe y; gibt (Figuren, xv) zurück, xv rechnet einen Wert in x um."""
    def xv(v):
        return round(x0 + (v - v0) / (v1 - v0) * (x1 - x0), 3)
    fig = [linie(x0 - 0.35, y, x1 + 0.35, y, 5, 3, **kw)]
    for m in marken:
        fig.append(linie(xv(m), y - 0.13, xv(m), y + 0.13, 5, 3, **kw))
        fig.append(txt(xv(m), y - 0.62, (text or zs)(m), 5, g, **kw))
    if name:
        fig.append(txt(x1 + 0.35, y - 1.2, name, 5, 26, 'end', **kw))
    return fig, xv


def stapel(werte, y, xv, farbe=1, r=0.2, dy=0.46, ein=None, **kw):
    """Ein Punkt je Wert über dem Zahlenstrahl; gleiche Werte stapeln sich."""
    hoehe, fig = {}, []
    for i, v in enumerate(werte):
        h = hoehe.get(v, 0)
        hoehe[v] = h + 1
        k = dict(kw)
        if ein is not None:
            k['ein'] = ein[i] if isinstance(ein, list) else ein
        fig.append(pkt(xv(v), round(y + 0.36 + h * dy, 3), farbe, True, r, **k))
    return fig


def marke(x, y0, y1, farbe, text, g=30, dicke=4, anker='middle', **kw):
    """Senkrechter Strich vom Zahlenstrahl nach oben, Beschriftung darüber."""
    return [linie(x, y0, x, y1, farbe, dicke, **kw), txt(x, y1 + 0.18, text, farbe, g, anker, **kw)]


def band(xa, xb, y0, y1, farbe, text=None, g=30, ty=None, **kw):
    fig = [recht(xa, y0, xb, y1, farbe, 0.16, 3, **kw)]
    if text:
        fig.append(txt((xa + xb) / 2, (y1 + 0.2) if ty is None else ty, text, farbe, g, **kw))
    return fig


def zettel(zeilen, y0=8.6, farbe=5, g=32, x=0.7, dy=0.9, **kw):
    return [txt(x, round(y0 - dy * i, 2), z, farbe, g, 'start', **kw) for i, z in enumerate(zeilen)]


def quart(l):
    """Median der Hälften wie auf der Themenseite 4.3: bei ungeradem n gehört der Median zu keiner Hälfte."""
    s = sorted(l)
    h = len(s) // 2
    med = lambda q: q[len(q) // 2] if len(q) % 2 else (q[len(q) // 2 - 1] + q[len(q) // 2]) / 2
    return med(s[:h]), med(s), med(s[len(s) - h:])


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Datenwelt der Themenseite 4.1 (Klassenumfrage «Wie viele Stunden hast du letzte Woche für Mathe gelernt?»):
# sieben Lernende einer Lerngruppe. Ein Datensatz für alle Kapitel 1 bis 3, damit die Masszahlen vergleichbar sind:
# Mittelwert 4, Median 3, Modus 2, Q1 = 2, Q3 = 7, QD = 5, s = 3.
CLIP = 'lagemasse'
D7 = DATEN('Lerngruppe', [3, 7, 2, 0, 8, 2, 6])
D8 = DATEN('Lerngruppe mit achter Person', D7 + [4])
R7, R8 = sorted(D7), sorted(D8)
assert sum(D7) == 28 and sum(D7) / 7 == 4 and R7 == [0, 2, 2, 3, 6, 7, 8] and R7[3] == 3 and D7.count(2) == 2
assert quart(D7) == (2, 3, 7) and sum((v - 4) ** 2 for v in D7) == 54 and 54 / 6 == 9
assert R8 == [0, 2, 2, 3, 4, 6, 7, 8] and quart(D8) == (2, 3.5, 6.5) and sum(D8) / 8 == 4
SX0, SH = 1.0, 0.78                                              # Säulen: linker Rand, Höhe je Stunde
SY0 = 1.6


def saeule(i, v, t0=None, t1=None, ziel=4, farbe=1, **kw):
    x = round(SX0 + i * 1.2, 2)
    p = lambda h: [[x, SY0], [x + 0.9, SY0], [x + 0.9, round(SY0 + SH * h, 3)], [x, round(SY0 + SH * h, 3)]]
    d = dict(art='vieleck', punkte=p(v), farbe=farbe, fuellung=0.3, dicke=3)
    if t0 is not None:
        d['bewegung'] = [[t0, {}], [t1, {'punkte': p(ziel)}]]
    d.update(kw)
    return d


ST1, XV1 = strahl(0, 8, 3.0, range(0, 9), name='Lernzeit [h]')

clip('lagemasse', 'Daten zusammenfassen: Mittelwert, Median, Modus',
     'Sieben Lernzeiten, drei Antworten auf die Frage nach der Mitte: der Mittelwert als gleichmässige Verteilung, '
     'der Median als mittlerer Wert der Rangliste — auch bei gerader Anzahl — und der Modus als häufigster Wert.',
     ['Mittelwert', 'Median', 'Modus', 'Lagemasse', 'Rangliste'], [
         sz('Daten',
            'Sieben Lernende haben notiert, wie viele Stunden sie letzte Woche für Mathe gelernt haben: '
            'drei, sieben, zwei, null, acht, zwei, sechs. Wo liegt die Mitte dieser Daten? '
            'Darauf gibt es drei Antworten. Sie heissen Lagemasse.',
            titel('Wo liegt die Mitte?', 270, 76),
            n('Lernzeit pro Woche in Stunden,|sieben Lernende: @n = 7@', 400, 'tinte', 42, ein=0.6),
            f(r'\text{Lagemasse}', 590, 56, ein='@Lagemasse'),
            n('Mittelwert, Median, Modus', 680, 'blau', 42, ein='@Lagemasse+0.5'),
            bild(reihe(D7, YU, ['@drei', '@sieben#2', '@zwei', '@null', '@acht', '@zwei#2', '@sechs'])
                 + [titelzeile('Urliste', YU, ein='@drei')]
                 + [dict(q, ein='@Mitte') for q in ST1] + stapel(D7, 3.0, XV1, ein='@Mitte'), ein=0.05)),
         sz('Mittelwert',
            'Der Mittelwert verteilt alles gleichmässig. Zähl die sieben Werte zusammen: Das gibt achtundzwanzig Stunden. '
            'Geteilt durch sieben sind es vier Stunden für jede Person. Der Mittelwert ist vier.',
            f(r'3 + 7 + 2 + 0 + 8 + 2 + 6 = 28', 290, 44, ein='@zusammen'),
            f(r'\fc{\bar{x}} = \frac{28}{7} = \fc{4}', 420, 54, ein='@Geteilt'),
            n('Mittelwert = Summe : Anzahl', 570, 'blau', 42, ein='@Mittelwert#2'),
            bild([linie(0.7, SY0, 9.6, SY0, 5, 3)]
                 + [saeule(i, v, '@Geteilt', '@Geteilt+1.6') for i, v in enumerate(D7)]
                 + [txt(SX0 + i * 1.2 + 0.45, round(SY0 + SH * v + 0.2, 3), str(v), 1, 34, aus='@Geteilt') for i, v in enumerate(D7)]
                 + [linie(0.7, SY0 + 4 * SH, 9.6, SY0 + 4 * SH, 3, 4, gestrichelt=True, ein='@Geteilt+1.6'),
                    txt(9.6, SY0 + 4 * SH + 0.2, 'je 4 h', 3, 34, 'end', ein='@Geteilt+1.6'),
                    txt(5.0, 0.6, 'zusammen 28 h', 1, 34, ein='@zusammen')], ein=0.05)),
         sz('Median',
            'Der Median ist der Wert in der Mitte der Rangliste. Ordne also zuerst der Grösse nach. '
            'Bei sieben Werten steht der vierte in der Mitte: Vor ihm stehen drei Werte, nach ihm auch. Der Median ist drei.',
            f(r'\text{ordnen} \;\to\; \text{Rangliste}', 290, 46, ein='@Ordne'),
            f(r'\text{Rang } \fb{\tfrac{n + 1}{2}} = \fb{\tfrac{7 + 1}{2}} = \fb{4}', 410, 46, ein='@vierte'),
            f(r'\fb{\tilde{x}} = \fb{3}', 540, 56, ein='@Median#2'),
            bild(reihe(D7, YU) + [titelzeile('Urliste', YU)]
                 + sortieren(D7, '@Ordne') + [titelzeile('Rangliste', YR, ein='@Ordne')]
                 + raenge(7, '@vierte') + [txt(kx(0, 7) - 0.42, YN - 0.75, 'Rang', 2, 32, 'start', ein='@vierte')]
                 + [rahmen(3, 3, YR, 7, 2, '@vierte'),
                    rahmen(0, 2, YR - 2.3, 7, 5, '@Vor', h=0.08), txt(kx(1, 7), YR - 3.0, '3 Werte', 5, 30, ein='@Vor'),
                    rahmen(4, 6, YR - 2.3, 7, 5, '@nach#2', h=0.08), txt(kx(5, 7), YR - 3.0, '3 Werte', 5, 30, ein='@nach#2')], ein=0.05)),
         sz('Gerade Anzahl',
            'Kommt eine achte Person mit vier Stunden dazu, gibt es keinen einzelnen Wert in der Mitte. '
            'Dann nimmst du die beiden mittleren Werte, hier drei und vier, und bildest ihren Mittelwert. '
            'Der Median ist drei Komma fünf.',
            n('@n = 8@: kein einzelner Wert in der Mitte', 290, 'blau', 42, ein='@keinen'),
            f(r'\text{Rang } \fb{4} \text{ und Rang } \fb{5}', 410, 46, ein='@beiden'),
            f(r'\fb{\tilde{x}} = \frac{3 + 4}{2} = \fb{3.5}', 540, 54, ein='@bildest'),
            bild(sum([karte(kx(i, 7), YR, zs(v), 5,
                            nach=('@dazu', '@dazu+0.9', kx(i if i < 4 else i + 1, 8), YR)) for i, v in enumerate(R7)], [])
                 + karte(kx(4, 8), YR + 2.4, '4', 1, ein='@achte', nach=('@dazu+0.3', '@dazu+1.2', kx(4, 8), YR))
                 + [titelzeile('Rangliste', YR, x=kx(0, 8) - 0.42)]
                 + raenge(8, '@keinen') + [rahmen(3, 4, YR, 8, 2, '@beiden')], ein=0.05)),
         sz('Modus',
            'Der Modus ist der Wert, der am häufigsten vorkommt. In den sieben Antworten steht die Zwei zweimal, '
            'alle anderen Werte einmal. Der Modus ist zwei. Einen Modus gibt es sogar bei Daten ohne Zahlen: '
            'Das häufigste Lieblingsfach lässt sich angeben, ein mittleres nicht.',
            f(r'\text{Modus} = \text{häufigster Wert}', 290, 46, ein='@häufigsten'),
            f(r'\hat{x} = 2', 410, 56, ein='@Modus#2'),
            n('Geht auch ohne Zahlen:|das häufigste Lieblingsfach', 560, 'blau', 42, ein='@sogar'),
            bild([dict(q) for q in strahl(0, 8, 4.2, range(0, 9), name='Lernzeit [h]')[0]]
                 + stapel(D7, 4.2, XV1)
                 + [recht(XV1(2) - 0.36, 4.3, XV1(2) + 0.36, 5.5, 5, 0, 5, ein='@Zwei'),
                    txt(XV1(2), 5.75, 'zweimal', 5, 32, ein='@Zwei'),
                    txt(XV1(2), 6.5, 'Modus', 5, 38, ein='@Modus#2')], ein=0.05)),
         MERKE('Zum Mitnehmen: Der Mittelwert ist Summe durch Anzahl. Der Median ist der mittlere Wert der Rangliste, '
               'bei gerader Anzahl der Mittelwert der beiden mittleren. Der Modus ist der häufigste Wert. '
               'Hier sind das drei verschiedene Zahlen: vier, drei und zwei.',
               'Mittelwert @\\bar{x}@: Summe durch Anzahl|Median @\\tilde{x}@: mittlerer Wert der Rangliste|'
               'Modus @\\hat{x}@: häufigster Wert|hier: @\\bar{x} = 4@, @\\tilde{x} = 3@, @\\hat{x} = 2@'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-lagemasse'
UK1 = DATEN('Schulwege', [9, 4, 12, 4, 6])            # Schulweg in km (Fragen 1 und 2)
RK1 = DATEN('Rangliste sechs Werte', [2, 5, 6, 9, 10, 16])   # Frage 3
VK1 = ['Bus', 'Velo', 'Bus', 'Zug', 'Velo', 'Bus', 'Tram']      # Frage 4
assert sum(UK1) == 35 and sum(UK1) / 5 == 7 and sorted(UK1) == [4, 4, 6, 9, 12] and UK1[2] == 12 and sorted(UK1)[2] == 6
assert sum(RK1) == 48 and sum(RK1) / 6 == 8 and (RK1[2] + RK1[3]) / 2 == 7.5 and RK1 == sorted(RK1)
assert VK1.count('Bus') == 3 and VK1.count('Velo') == 2


def verkehr(**kw):
    fig = []
    for i, v in enumerate(VK1):
        x = round(1.4 + (i % 4) * 2.3 + (1.15 if i >= 4 else 0), 2)
        fig += karte(x, 7.6 - 1.5 * (i // 4), v, 5, 34, KB=0.95, **kw)
    return fig


clip('kontrolle-lagemasse', 'Daten zusammenfassen: Kontrollfragen zu Mittelwert, Median und Modus',
     'Vier Fragen: Mittelwert und Median einer Urliste mit fünf Schulwegen, Median bei gerader Anzahl und das Lagemass, '
     'das bei Verkehrsmitteln noch möglich ist.',
     ['Mittelwert', 'Median', 'Modus', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Summe der fünf Werte ist fünfunddreissig. Geteilt durch fünf gibt das sieben Kilometer.',
            f(r'9 + 4 + 12 + 4 + 6 = 35', 290, 46, ein='@Summe'),
            f(r'\fc{\bar{x}} = \frac{35}{5} = \fc{7}\,\mathrm{km}', 420, 52, ein='@Geteilt'),
            bild(reihe(UK1, YU, gegeben=True) + [titelzeile('Urliste: Schulweg in km', YU, anzahl=5, gegeben=True)], ein=0.05)),
         sz('Frage 2',
            'Zuerst ordnen: vier, vier, sechs, neun, zwölf. In der Mitte der Rangliste steht die Sechs. Der Median ist sechs Kilometer.',
            f(r'\fb{\tilde{x}} = \fb{6}\,\mathrm{km}', 290, 52, ein='@Median'),
            n('Median: immer aus der Rangliste', 400, 'blau', 42, ein='@Median+0.8'),
            bild(reihe(UK1, YU, gegeben=True) + [titelzeile('Urliste: Schulweg in km', YU, anzahl=5, gegeben=True)]
                 + sortieren(UK1, 1.0, 0.15, 1.2) + [titelzeile('Rangliste', YR, anzahl=5, ein=1.0)]
                 + [rahmen(2, 2, YR, 5, 2, '@Mitte')], ein=0.05)),
         sz('Frage 3',
            'Bei sechs Werten stehen zwei in der Mitte: sechs und neun. Ihr Mittelwert ist sieben Komma fünf.',
            f(r'\fb{\tilde{x}} = \frac{6 + 9}{2} = \fb{7.5}', 290, 52, ein='@Ihr'),
            bild(reihe(RK1, YU, gegeben=True) + [titelzeile('Rangliste', YU, anzahl=6, gegeben=True)]
                 + raenge(6, 1.0, YU - 1.05) + [rahmen(2, 3, YU, 6, 2, '@zwei')], ein=0.05)),
         sz('Frage 4',
            'Verkehrsmittel lassen sich weder zusammenzählen noch der Grösse nach ordnen. '
            'Zählen kannst du aber, was am häufigsten vorkommt: Bus, dreimal. Das ist der Modus.',
            n('kein Mittelwert: nichts zum Rechnen', 290, 'blau', 40, ein='@weder'),
            n('kein Median: keine Rangliste', 380, 'blau', 40, ein='@noch'),
            f(r'\text{Modus: Bus}', 500, 50, ein='@Modus'),
            bild(verkehr(gegeben=True) + [txt(0.5, 9.0, 'Verkehrsmittel für den Schulweg', 5, 34, 'start', gegeben=True)]
                 + [recht(1.4 + (i % 4) * 2.3 + (1.15 if i >= 4 else 0) - 1.05, 7.6 - 1.5 * (i // 4) - 0.52,
                          1.4 + (i % 4) * 2.3 + (1.15 if i >= 4 else 0) + 1.05, 7.6 - 1.5 * (i // 4) + 0.52, 5, 0, 6, ein='@Bus')
                    for i, v in enumerate(VK1) if v == 'Bus'], ein=0.05)),
     ], [
         wahl('Frage 1', 'Fünf Schulwege in Kilometern. Wie gross ist der Mittelwert?',
              ['6 km', '7 km', '4 km'], 1,
              {0: '6 km ist der mittlere Wert der Rangliste, also der Median. Was rechnest du für den Mittelwert?',
               2: '4 km ist der häufigste Wert, also der Modus. Was rechnest du für den Mittelwert?'},
              'Fünf Schulwege in Kilometern. Wie gross ist der Mittelwert?',
              {0: 'Sechs Kilometer ist der mittlere Wert der Rangliste, also der Median. Was rechnest du für den Mittelwert?',
               2: 'Vier Kilometer ist der häufigste Wert, also der Modus. Was rechnest du für den Mittelwert?'}),
         wahl('Frage 2', 'Dieselbe Urliste: Wie gross ist der Median?',
              ['12 km', '7 km', '6 km'], 2,
              {0: 'Die 12 steht in der Mitte der Urliste. In welcher Liste muss der Wert in der Mitte stehen?',
               1: '7 km ist der Mittelwert. Der Median wird in der Rangliste abgezählt, nicht aus der Summe berechnet.'},
              'Dieselbe Urliste: Wie gross ist der Median?',
              {0: 'Die Zwölf steht in der Mitte der Urliste. In welcher Liste muss der Wert in der Mitte stehen?',
               1: 'Sieben Kilometer ist der Mittelwert. Der Median wird in der Rangliste abgezählt, nicht aus der Summe berechnet.'}),
         wahl('Frage 3', 'Jetzt eine Rangliste mit sechs Werten. Wie gross ist der Median?',
              ['7.5', '6', '8'], 0,
              {1: '6 ist nur einer der beiden mittleren Werte. Was tust du bei gerader Anzahl?',
               2: '8 ist der Mittelwert aller sechs Werte. Gefragt ist der Median.'},
              'Jetzt eine Rangliste mit sechs Werten. Wie gross ist der Median?',
              {1: 'Sechs ist nur einer der beiden mittleren Werte. Was tust du bei gerader Anzahl?',
               2: 'Acht ist der Mittelwert aller sechs Werte. Gefragt ist der Median.'}),
         wahl('Frage 4', 'Sieben Lernende nennen ihr Verkehrsmittel. Welches Lagemass gibt es hier?',
              ['Mittelwert', 'Modus', 'Median und Modus'], 1,
              {0: 'Für einen Mittelwert brauchst du Zahlen, mit denen sich rechnen lässt. Was lässt sich hier zählen?',
               2: 'Für den Median brauchst du eine Rangliste. Lassen sich Verkehrsmittel der Grösse nach ordnen?'},
              'Sieben Lernende nennen ihr Verkehrsmittel. Welches Lagemass gibt es hier?',
              {0: 'Für einen Mittelwert brauchst du Zahlen, mit denen sich rechnen lässt. Was lässt sich hier zählen?',
               2: 'Für den Median brauchst du eine Rangliste. Lassen sich Verkehrsmittel der Grösse nach ordnen?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'quartile'
GRB = DATEN('Lerngruppe B', [2, 3, 3, 3, 4, 4, 5])      # zweite Lerngruppe: gleicher Median 3, QD nur 1
assert quart(GRB) == (3, 3, 4) and max(D7) - min(D7) == 8 and 7 - 2 == 5 and 6.5 - 2 == 4.5
YQ = 7.2                                                # Zeile der Rangliste in diesem Clip


def halb(i, n_):
    """Versatz der i-ten Karte beim Auseinanderrücken der Hälften (der Median einer ungeraden Liste bleibt stehen)."""
    h = n_ // 2
    return -0.45 if i < h else (0.45 if i >= n_ - h else 0)


def geteilt(werte, t0=None, y=YQ, **kw):
    """Rangliste; ab t0 rücken die Hälften auseinander (ohne t0 stehen sie schon auseinander)."""
    r, n_ = sorted(werte), len(werte)
    fig = []
    for i, v in enumerate(r):
        x = kx(i, n_, 1.05)
        if t0 is None:
            fig += karte(x + halb(i, n_), y, zs(v), 5, **kw)
        else:
            fig += karte(x, y, zs(v), 5, nach=(t0, _plus(t0, 0.9), round(x + halb(i, n_), 3), y), **kw)
    return fig


def hx(i, n_):
    return round(kx(i, n_, 1.05) + halb(i, n_), 3)


def klammer(xa, xb, y, farbe, text, g=30, **kw):
    return [linie(xa, y, xb, y, farbe, 4, **kw), linie(xa, y, xa, y + 0.2, farbe, 4, **kw), linie(xb, y, xb, y + 0.2, farbe, 4, **kw),
            txt((xa + xb) / 2, y - 0.55, text, farbe, g, **kw)]


ST2, XV2 = strahl(0, 8, 2.2, range(0, 9), name='Lernzeit [h]')

clip('quartile', 'Daten zusammenfassen: Quartile und Quartilsdifferenz',
     'Wie breit liegen die Werte? Von der Spannweite zur mittleren Hälfte: Hälften der Rangliste bilden, Q1 und Q3 als '
     'Mediane der Hälften bestimmen — bei ungerader und gerader Anzahl — und die Quartilsdifferenz als Breite der '
     'mittleren Hälfte deuten.',
     ['Quartile', 'Quartilsdifferenz', 'Streumasse', 'Median der Hälften', 'Spannweite'], [
         sz('Wie breit',
            'Der Median sagt, wo die Mitte der Daten liegt. Er sagt nicht, wie weit die Werte auseinanderliegen. '
            'Das messen die Streumasse. Das einfachste ist die Spannweite: grösster minus kleinster Wert, hier acht. '
            'Sie hängt aber allein an den beiden äussersten Werten.',
            titel('Wie breit?', 270, 80),
            f(r'\text{Streumasse}', 400, 52, ein='@Streumasse'),
            f(r'\text{Spannweite} = 8 - 0 = 8', 520, 46, ein='@Spannweite'),
            n('hängt nur an zwei Werten', 620, 'rot', 42, ein='@allein'),
            bild(reihe(R7, YQ, dx=1.05) + [titelzeile('Rangliste', YQ, anzahl=7, dx=1.05), rahmen(3, 3, YQ, 7, 2, dx=1.05),
                                           txt(kx(3, 7, 1.05), YQ - 1.05, 'Median', 2, 30)]
                 + ST2 + stapel(D7, 2.2, XV2)
                 + klammer(XV2(0), XV2(8), 4.3, 5, 'Spannweite 8', ein='@Spannweite'), ein=0.05)),
         sz('Hälften',
            'Genauer schaust du auf die mittlere Hälfte. Der Median teilt die Rangliste in eine untere und eine obere Hälfte. '
            'Bei ungerader Anzahl gehört der Median selbst zu keiner von beiden. '
            'Der Median der unteren Hälfte heisst Q eins, hier zwei. Der Median der oberen Hälfte heisst Q drei, hier sieben.',
            n('ungerades @n@: Der Median gehört|zu keiner Hälfte.', 290, 'blau', 42, ein='@keiner'),
            f(r'\fb{Q_1} = \fb{2} \quad \text{(Median der unteren Hälfte)}', 470, 42, ein='@Q'),
            f(r'\fb{Q_3} = \fb{7} \quad \text{(Median der oberen Hälfte)}', 570, 42, ein='@Q#2'),
            bild(geteilt(D7, '@teilt') + [titelzeile('Rangliste', YQ + 0.75, x=kx(0, 7, 1.05) - 0.87),
                                          rahmen(3, 3, YQ, 7, 2, dx=1.05), txt(kx(3, 7, 1.05), YQ - 1.05, 'Median', 2, 30)]
                 + klammer(hx(0, 7) - 0.45, hx(2, 7) + 0.45, YQ - 1.3, 5, 'untere Hälfte', ein='@untere')
                 + klammer(hx(4, 7) - 0.45, hx(6, 7) + 0.45, YQ - 1.3, 5, 'obere Hälfte', ein='@obere')
                 + [recht(hx(1, 7) - 0.5, YQ - 0.52, hx(1, 7) + 0.5, YQ + 0.52, 2, 0, 6, ein='@Q'),
                    txt(hx(1, 7), YQ + 0.85, 'Q₁', 2, 36, ein='@Q'),
                    recht(hx(5, 7) - 0.5, YQ - 0.52, hx(5, 7) + 0.5, YQ + 0.52, 2, 0, 6, ein='@Q#2'),
                    txt(hx(5, 7), YQ + 0.85, 'Q₃', 2, 36, ein='@Q#2')], ein=0.05)),
         sz('Quartilsdifferenz',
            'Die Quartilsdifferenz ist der Abstand der beiden: Q drei minus Q eins, also sieben minus zwei gleich fünf. '
            'Zwischen Q eins und Q drei liegt rund die mittlere Hälfte der Werte. '
            'Die Quartilsdifferenz sagt, wie breit diese mittlere Hälfte ist.',
            f(r'\fb{\text{QD}} = \fb{Q_3} - \fb{Q_1}', 290, 50, ein='@Abstand'),
            f(r'\fb{\text{QD}} = 7 - 2 = \fb{5}', 400, 50, ein='@also'),
            n('Breite der mittleren Hälfte', 540, 'blau', 44, ein='@breit'),
            bild([dict(q) for q in strahl(0, 8, 4.0, range(0, 9), name='Lernzeit [h]')[0]] + stapel(D7, 4.0, XV2)
                 + band(XV2(2), XV2(7), 4.0, 5.6, 2, 'QD = 5', 36, ein='@also')
                 + marke(XV2(2), 4.0, 6.5, 2, 'Q₁', 34, ein='@Abstand') + marke(XV2(7), 4.0, 6.5, 2, 'Q₃', 34, ein='@Abstand')
                 + [txt(XV2(4.5), 7.6, 'rund die mittlere Hälfte', 2, 32, ein='@Zwischen')], ein=0.05)),
         sz('Gerade Anzahl',
            'Mit der achten Person entstehen zwei Hälften zu je vier Werten, und jeder Wert gehört zu einer Hälfte. '
            'Q eins liegt zwischen zwei und zwei, ist also zwei. Q drei liegt zwischen sechs und sieben: sechs Komma fünf. '
            'Die Quartilsdifferenz ist vier Komma fünf.',
            n('gerades @n@: Jeder Wert gehört|zu einer Hälfte.', 290, 'blau', 42, ein='@jeder'),
            f(r'\fb{Q_1} = \frac{2 + 2}{2} = \fb{2}', 440, 44, ein='@also'),
            f(r'\fb{Q_3} = \frac{6 + 7}{2} = \fb{6.5}', 550, 44, ein='@sechs#2'),
            f(r'\fb{\text{QD}} = 6.5 - 2 = \fb{4.5}', 660, 44, ein='@Quartilsdifferenz'),
            bild(geteilt(D8, '@entstehen') + [titelzeile('Rangliste', YQ + 0.75, x=kx(0, 8, 1.05) - 0.87)]
                 + klammer(hx(0, 8) - 0.45, hx(3, 8) + 0.45, YQ - 1.3, 5, 'untere Hälfte', ein='@entstehen+0.9')
                 + klammer(hx(4, 8) - 0.45, hx(7, 8) + 0.45, YQ - 1.3, 5, 'obere Hälfte', ein='@entstehen+0.9')
                 + [recht(hx(1, 8) - 0.5, YQ - 0.52, hx(2, 8) + 0.5, YQ + 0.52, 2, 0, 6, ein='@Q'),
                    txt((hx(1, 8) + hx(2, 8)) / 2, YQ + 0.85, 'Q₁ = 2', 2, 34, ein='@also'),
                    recht(hx(5, 8) - 0.5, YQ - 0.52, hx(6, 8) + 0.5, YQ + 0.52, 2, 0, 6, ein='@Q#2'),
                    txt((hx(5, 8) + hx(6, 8)) / 2, YQ + 0.85, 'Q₃ = 6.5', 2, 34, ein='@sechs#2')], ein=0.05)),
         sz('Vergleichen',
            'Wozu das Ganze? Eine zweite Lerngruppe hat denselben Median drei. Ihre Werte liegen aber viel enger zusammen: '
            'Q eins ist drei, Q drei ist vier, die Quartilsdifferenz nur eins. Gleiche Mitte, ganz andere Streuung.',
            f(r'\text{Gruppe A: } \fb{\tilde{x}} = 3,\ \fb{\text{QD}} = 5', 300, 44, ein=0.3),
            f(r'\text{Gruppe B: } \fb{\tilde{x}} = 3,\ \fb{\text{QD}} = 1', 420, 44, ein='@nur'),
            n('gleiche Mitte, andere Streuung', 560, 'blau', 44, ein='@Gleiche'),
            bild([dict(q) for q in strahl(0, 8, 6.2, range(0, 9))[0]] + stapel(D7, 6.2, XV2)
                 + band(XV2(2), XV2(7), 6.2, 7.4, 2) + [txt(0.6, 8.3, 'Gruppe A', 5, 34, 'start')]
                 + [dict(q, ein='@zweite') for q in strahl(0, 8, 1.8, range(0, 9), name='Lernzeit [h]')[0]]
                 + stapel(GRB, 1.8, XV2, ein='@zweite')
                 + [txt(0.6, 4.3, 'Gruppe B', 5, 34, 'start', ein='@zweite')]
                 + band(XV2(3), XV2(4), 1.8, 3.4, 2, ein='@nur'), ein=0.05)),
         MERKE('Zum Mitnehmen: Ordnen, Median bestimmen, Hälften bilden. Q eins ist der Median der unteren Hälfte, '
               'Q drei der Median der oberen. Die Quartilsdifferenz, Q drei minus Q eins, misst die Breite der mittleren Hälfte.',
               'ordnen, Median, Hälften bilden|@Q_1@: Median der unteren Hälfte|@Q_3@: Median der oberen Hälfte|'
               '@\\text{QD} = Q_3 - Q_1@: Breite der mittleren Hälfte'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-quartile'
RK2 = DATEN('Rangliste neun Werte', [1, 3, 4, 4, 6, 8, 9, 11, 15])
assert RK2 == sorted(RK2) and quart(RK2) == (3.5, 6, 10) and 10 - 3.5 == 6.5 and 15 - 1 == 14 and 3.5 + 10 == 13.5
DK = 1.0


def rk2(**kw):
    return reihe(RK2, YU, dx=DK, **kw) + [titelzeile('Rangliste', YU, anzahl=9, dx=DK, **kw)]


clip('kontrolle-quartile', 'Daten zusammenfassen: Kontrollfragen zu Quartilen und Quartilsdifferenz',
     'Vier Fragen an einer Rangliste mit neun Werten: die untere Hälfte, Q1 als Mittel zweier Werte, die '
     'Quartilsdifferenz und was sie beim Vergleich zweier Gruppen aussagt.',
     ['Quartile', 'Quartilsdifferenz', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Median ist der fünfte Wert, die Sechs. Bei ungerader Anzahl gehört er zu keiner Hälfte. '
            'Die untere Hälfte sind die vier Werte davor.',
            n('Median: Rang 5, gehört zu keiner Hälfte', 290, 'blau', 40, ein='@fünfte'),
            f(r'\text{untere Hälfte: } 1;\ 3;\ 4;\ 4', 400, 46, ein='@untere'),
            bild(rk2(gegeben=True) + [rahmen(4, 4, YU, 9, 2, '@fünfte', dx=DK), txt(kx(4, 9, DK), YU - 1.05, 'Median', 2, 30, ein='@fünfte')]
                 + klammer(kx(0, 9, DK) - 0.45, kx(3, 9, DK) + 0.45, YU - 1.3, 5, 'untere Hälfte', ein='@untere'), ein=0.05)),
         sz('Frage 2',
            'Die untere Hälfte hat vier Werte. In ihrer Mitte stehen drei und vier: Q eins ist drei Komma fünf. '
            'In der oberen Hälfte sind es neun und elf: Q drei ist zehn.',
            f(r'\fb{Q_1} = \frac{3 + 4}{2} = \fb{3.5}', 290, 48, ein='@Q'),
            f(r'\fb{Q_3} = \frac{9 + 11}{2} = \fb{10}', 420, 48, ein='@Q#2'),
            bild(rk2(gegeben=True) + [rahmen(4, 4, YU, 9, 2, dx=DK, gegeben=True), txt(kx(4, 9, DK), YU - 1.05, 'Median', 2, 30, gegeben=True)]
                 + [dict(q, gegeben=True) for q in klammer(kx(0, 9, DK) - 0.45, kx(3, 9, DK) + 0.45, YU - 1.3, 5, 'untere Hälfte')]
                 + [rahmen(1, 2, YU, 9, 2, '@Mitte', dx=DK)]
                 + klammer(kx(5, 9, DK) - 0.45, kx(8, 9, DK) + 0.45, YU - 1.3, 5, 'obere Hälfte', ein='@oberen')
                 + [rahmen(6, 7, YU, 9, 2, '@oberen', dx=DK)], ein=0.05)),
         sz('Frage 3',
            'Zehn minus drei Komma fünf gleich sechs Komma fünf. So breit ist die mittlere Hälfte der Werte.',
            f(r'\fb{\text{QD}} = 10 - 3.5 = \fb{6.5}', 290, 50, ein='@gleich'),
            bild(rk2(gegeben=True) + [rahmen(1, 2, YU, 9, 2, dx=DK, gegeben=True), rahmen(6, 7, YU, 9, 2, dx=DK, gegeben=True),
                                      txt((kx(1, 9, DK) + kx(2, 9, DK)) / 2, YU - 1.05, 'Q₁ = 3.5', 2, 30, gegeben=True),
                                      txt((kx(6, 9, DK) + kx(7, 9, DK)) / 2, YU - 1.05, 'Q₃ = 10', 2, 30, gegeben=True)]
                 + klammer((kx(1, 9, DK) + kx(2, 9, DK)) / 2, (kx(6, 9, DK) + kx(7, 9, DK)) / 2, YU - 2.2, 2, 'QD = 6.5', 34, ein='@gleich'), ein=0.05)),
         sz('Frage 4',
            'Die Quartilsdifferenz misst die Breite der mittleren Hälfte. In Gruppe B ist diese Hälfte dreimal so breit: '
            'Die Werte streuen dort stärker. Über die Lage und über die Anzahl der Werte sagt sie nichts.',
            n('QD: Breite der mittleren Hälfte', 290, 'blau', 42, ein='@Breite'),
            n('B streut stärker.', 390, 'blau', 42, ein='@streuen'),
            bild(zettel(['Gruppe A: Median 10, Quartilsdifferenz 2', 'Gruppe B: Median 10, Quartilsdifferenz 6'], 8.8, gegeben=True)
                 + [dict(q, ein=1.0) for q in strahl(4, 16, 2.0, range(4, 17, 2))[0]]
                 + band(1.0 + 5 / 12 * 8, 1.0 + 7 / 12 * 8, 4.6, 5.4, 2, ein='@Breite')
                 + band(1.0 + 3 / 12 * 8, 1.0 + 9 / 12 * 8, 2.6, 3.4, 2, ein='@Gruppe')
                 + [txt(1.0 + 2 / 12 * 8, 4.8, 'A', 2, 32, ein='@Breite'), txt(1.0 + 2 / 12 * 8, 2.8, 'B', 2, 32, ein='@Gruppe')]
                 + [linie(1.0 + 6 / 12 * 8, 2.0, 1.0 + 6 / 12 * 8, 6.4, 5, 3, gestrichelt=True, ein=1.0),
                    txt(1.0 + 6 / 12 * 8, 6.6, 'Median', 5, 30, ein=1.0)], ein=0.05)),
     ], [
         wahl('Frage 1', 'Im Bild steht eine Rangliste mit neun Werten. Welche Werte bilden die untere Hälfte?',
              ['1; 3; 4; 4', '1; 3; 4; 4; 6', '1; 3; 4'], 0,
              {1: 'Die 6 ist der Median. Zu welcher Hälfte gehört er bei ungerader Anzahl?',
               2: 'Neben dem Median bleiben auf jeder Seite gleich viele Werte. Zähl nach.'},
              'Im Bild steht eine Rangliste mit neun Werten. Welche Werte bilden die untere Hälfte?',
              {1: 'Die Sechs ist der Median. Zu welcher Hälfte gehört er bei ungerader Anzahl?',
               2: 'Neben dem Median bleiben auf jeder Seite gleich viele Werte. Zähl nach.'}),
         wahl('Frage 2', 'Die untere Hälfte ist jetzt eingeklammert. Wie gross ist Q1?',
              ['3', '4', '3.5'], 2,
              {0: '3 ist nur einer der beiden mittleren Werte dieser Hälfte. Wie viele Werte hat sie?',
               1: '4 ist nur einer der beiden mittleren Werte dieser Hälfte. Wie viele Werte hat sie?'},
              'Die untere Hälfte ist jetzt eingeklammert. Wie gross ist Q eins?',
              {0: 'Drei ist nur einer der beiden mittleren Werte dieser Hälfte. Wie viele Werte hat sie?',
               1: 'Vier ist nur einer der beiden mittleren Werte dieser Hälfte. Wie viele Werte hat sie?'}),
         wahl('Frage 3', 'Q1 = 3.5 und Q3 = 10 stehen im Bild. Wie gross ist die Quartilsdifferenz?',
              ['14', '6.5', '13.5'], 1,
              {0: '14 ist die Spannweite. Welche zwei Zahlen braucht die Quartilsdifferenz?',
               2: '13.5 ist die Summe der beiden Quartile. Gefragt ist ihr Abstand.'},
              'Q eins gleich drei Komma fünf und Q drei gleich zehn stehen im Bild. Wie gross ist die Quartilsdifferenz?',
              {0: 'Vierzehn ist die Spannweite. Welche zwei Zahlen braucht die Quartilsdifferenz?',
               2: 'Dreizehn Komma fünf ist die Summe der beiden Quartile. Gefragt ist ihr Abstand.'}),
         wahl('Frage 4', 'Derselbe Median, aber Quartilsdifferenz 2 in A und 6 in B. Was gilt für B?',
              ['streut stärker', 'liegt höher', 'mehr Werte'], 0,
              {1: 'Wo die Werte liegen, sagt der Median, und der ist gleich. Was misst die Quartilsdifferenz?',
               2: 'Die Anzahl der Werte kommt in der Quartilsdifferenz nicht vor. Was misst sie?'},
              'Derselbe Median, aber Quartilsdifferenz zwei in A und sechs in B. Was gilt für B?',
              {1: 'Wo die Werte liegen, sagt der Median, und der ist gleich. Was misst die Quartilsdifferenz?',
               2: 'Die Anzahl der Werte kommt in der Quartilsdifferenz nicht vor. Was misst sie?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
CLIP = 'standardabweichung'
GC = DATEN('Lerngruppe C', [3, 3, 4, 4, 4, 5, 5])       # gleicher Mittelwert 4, s ≈ 0.82
AB7 = [v - 4 for v in D7]
QU7 = [a * a for a in AB7]
assert AB7 == [-1, 3, -2, -4, 4, -2, 2] and sum(AB7) == 0 and QU7 == [1, 9, 4, 16, 16, 4, 4] and sum(QU7) == 54
assert sum(GC) / 7 == 4 and sum((v - 4) ** 2 for v in GC) == 4 and round((4 / 6) ** 0.5, 2) == 0.82
assert len([v for v in D7 if 1 <= v <= 7]) == 5
ZY = lambda i: round(8.7 - 0.8 * i, 2)                   # Zeile i der Abweichungstabelle
XT = lambda v: round(0.7 + v * 0.6, 3)                   # Zahlenstrahl links: 0 … 8
XA, XQ = 7.2, 9.0                                        # Spalten «x − x̄» und «(x − x̄)²»


def tab3(t_punkt=None, t_ab=None, t_qu=None, kopf_ab=None, kopf_qu=None):
    """Sieben Zeilen: Punkt auf dem Zahlenstrahl, Strecke zum Mittelwert, Abweichung, Quadrat.
    t_* = None (steht schon), eine Liste von sieben Zeiten oder False (fehlt)."""
    z = lambda t, i: {} if t is None else {'ein': t[i] if isinstance(t, list) else t}
    fig = [linie(XT(0) - 0.25, 3.1, XT(8) + 0.25, 3.1, 5, 3)]
    for m in (0, 2, 4, 6, 8):
        fig += [linie(XT(m), 2.98, XT(m), 3.22, 5, 3), txt(XT(m), 2.5, str(m), 5, 26)]
    fig += [linie(XT(4), 3.1, XT(4), 9.3, 3, 4), txt(XT(4), 9.5, 'x̄ = 4', 3, 32)]
    for i, v in enumerate(D7):
        fig.append(pkt(XT(v), ZY(i), 1, True, 0.17, **z(t_punkt, i)))
        if t_ab is not False:
            fig.append(linie(XT(4), ZY(i), XT(v), ZY(i), 3, 5, **z(t_ab, i)))
            fig.append(txt(XA, ZY(i) - 0.14, zs(AB7[i]), 3, 32, **z(t_ab, i)))
        if t_qu is not False:
            fig.append(txt(XQ, ZY(i) - 0.14, str(QU7[i]), 3, 32, **z(t_qu, i)))
    if t_ab is not False:
        fig.append(txt(XA, 9.5, 'x − x̄', 3, 30, **({} if kopf_ab is None else {'ein': kopf_ab})))
    if t_qu is not False:
        fig.append(txt(XQ, 9.5, '(x − x̄)²', 3, 30, **({} if kopf_qu is None else {'ein': kopf_qu})))
    return fig


ST3, XV3 = strahl(0, 8, 6.0, range(0, 9))

clip('standardabweichung', 'Daten zusammenfassen: die Standardabweichung',
     'Wie weit liegen die Werte vom Mittelwert weg? Abweichungen bilden, sehen, dass ihre Summe null ist, quadrieren, '
     'durch n − 1 teilen und die Wurzel ziehen: die Standardabweichung der sieben Lernzeiten Schritt für Schritt, '
     'samt Deutung und Einheit.',
     ['Standardabweichung', 'Varianz', 'Abweichung', 'Streumasse'], [
         sz('Abweichungen',
            'Die Quartilsdifferenz schaut nur auf Ränge. Die Standardabweichung benutzt jeden einzelnen Wert. '
            'Sie fragt: Wie weit liegen die Werte vom Mittelwert weg? Der Mittelwert der sieben Lernzeiten ist vier. '
            'Die Drei liegt eins darunter: Abweichung minus eins. Die Sieben liegt drei darüber: Abweichung plus drei.',
            titel('Wie weit vom Mittelwert?', 260, 64),
            f(r'\text{Abweichung} = x - \fc{\bar{x}}', 400, 48, ein='@weit'),
            f(r'3 - 4 = \fc{-1}', 530, 46, ein='@Abweichung'),
            f(r'7 - 4 = \fc{+3}', 630, 46, ein='@Abweichung#2'),
            bild(tab3(None, ['@Abweichung', '@Abweichung#2'] + [999] * 5, False, kopf_ab='@Abweichung'), ein=0.05)),
         sz('Summe null',
            'Für alle sieben Werte: minus eins, drei, minus zwei, minus vier, vier, minus zwei, zwei. '
            'Zählst du diese Abweichungen zusammen, heben sich Plus und Minus genau auf. '
            'Die Summe ist null, und zwar bei jedem Datensatz. Als Mass für die Streuung taugt sie also nicht.',
            n('Abweichungen zusammenzählen?', 290, 'tinte', 42, ein='@Zählst'),
            f(r'-1 + 3 - 2 - 4 + 4 - 2 + 2 = \fd{0}', 410, 42, ein='@Summe'),
            n('Die Summe der Abweichungen|ist immer null.', 540, 'rot', 42, ein='@jedem'),
            bild(tab3(None, [0.05, 0.05, '@minus#2', '@minus#3', '@vier#2', '@minus#4', '@zwei#3'], False)
                 + [linie(XA - 0.7, 3.5, XA + 0.7, 3.5, 5, 3, ein='@Summe'), txt(XA, 2.75, '0', 4, 36, ein='@Summe')], ein=0.05)),
         sz('Quadrieren',
            'Darum quadrierst du jede Abweichung. Dann ist nichts mehr negativ, und grosse Abweichungen zählen besonders stark: '
            'eins, neun, vier, sechzehn, sechzehn, vier, vier. Die Summe der Quadrate ist vierundfünfzig.',
            f(r'(x - \fc{\bar{x}})^2', 290, 50, ein='@quadrierst'),
            n('nichts mehr negativ;|grosse Abweichungen zählen stark', 400, 'blau', 40, ein='@negativ'),
            f(r'1 + 9 + 4 + 16 + 16 + 4 + 4 = \fc{54}', 580, 42, ein='@Summe'),
            bild(tab3(None, None, ['@eins', '@neun', '@vier', '@sechzehn', '@sechzehn#2', '@vier#2', '@vier#3'], kopf_qu='@quadrierst')
                 + [linie(XQ - 0.8, 3.5, XQ + 0.8, 3.5, 5, 3, ein='@Summe'), txt(XQ, 2.75, '54', 3, 36, ein='@Summe')], ein=0.05)),
         sz('Teilen und Wurzel',
            'Jetzt teilst du durch n minus eins, bei sieben Werten also durch sechs: vierundfünfzig durch sechs gleich neun. '
            'Das ist die Varianz. Daraus ziehst du die Wurzel: Die Standardabweichung ist drei, und zwar drei Stunden. '
            'Sie hat dieselbe Einheit wie die Daten.',
            f(r'\fc{s^2} = \frac{54}{7 - 1} = \frac{54}{6} = \fc{9}', 290, 48, ein='@vierundfünfzig'),
            n('Varianz: geteilt durch @n - 1@', 420, 'blau', 40, ein='@Varianz'),
            f(r'\fc{s} = \sqrt{9} = \fc{3}\,\mathrm{h}', 540, 54, ein='@Wurzel'),
            n('gleiche Einheit wie die Daten', 660, 'blau', 40, ein='@Einheit'),
            bild(tab3(None, None, None)
                 + [linie(XQ - 0.8, 3.5, XQ + 0.8, 3.5, 5, 3), txt(XQ, 2.75, '54', 3, 36),
                    txt(XQ, 1.75, ': 6 = 9', 3, 32, 'middle', ein='@vierundfünfzig'),
                    txt(XQ, 0.85, '√9 = 3', 3, 36, 'middle', ein='@Wurzel')], ein=0.05)),
         sz('Deuten',
            'Was sagt die Drei? Die Lernzeiten weichen typischerweise etwa drei Stunden vom Mittelwert ab. '
            'Eine andere Gruppe mit den Werten drei, drei, vier, vier, vier, fünf, fünf hat denselben Mittelwert vier, '
            'aber eine Standardabweichung von nur rund null Komma acht.',
            f(r'\text{Gruppe A: } \fc{\bar{x}} = 4,\ \fc{s} = 3', 300, 44, ein=0.3),
            n('typische Abweichung vom Mittelwert', 400, 'blau', 40, ein='@typischerweise'),
            f(r'\text{Gruppe C: } \fc{\bar{x}} = 4,\ \fc{s} \approx 0.8', 540, 44, ein='@nur'),
            bild(ST3 + stapel(D7, 6.0, XV3) + [txt(0.6, 8.6, 'Gruppe A', 5, 34, 'start')]
                 + band(XV3(1), XV3(7), 6.0, 7.5, 3, 'x̄ ± s', 30, ein='@typischerweise')
                 + [linie(XV3(4), 6.0, XV3(4), 7.5, 3, 4)]
                 + [dict(q, ein='@andere') for q in strahl(0, 8, 1.6, range(0, 9), name='Lernzeit [h]')[0]]
                 + stapel(GC, 1.6, XV3, ein='@andere') + [txt(0.6, 4.3, 'Gruppe C', 5, 34, 'start', ein='@andere')]
                 + band(XV3(4 - 0.82), XV3(4 + 0.82), 1.6, 3.5, 3, ein='@nur')
                 + [linie(XV3(4), 1.6, XV3(4), 3.9, 3, 4, ein='@denselben')], ein=0.05)),
         MERKE('Zum Mitnehmen: Mittelwert bestimmen, Abweichungen bilden, quadrieren, zusammenzählen, durch n minus eins teilen, '
               'Wurzel ziehen. Die Standardabweichung ist die typische Abweichung vom Mittelwert.',
               'Mittelwert, dann Abweichungen @x - \\bar{x}@|quadrieren und zusammenzählen|durch @n - 1@ teilen: Varianz @s^2@|'
               'Wurzel ziehen: Standardabweichung @s@', 40),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-standardabweichung'
UK3 = DATEN('Fünf Messwerte', [6, 3, 8, 4, 4])
AK3 = [v - 5 for v in UK3]
assert sum(UK3) / 5 == 5 and AK3 == [1, -2, 3, -1, -1] and sum(AK3) == 0 and sum(abs(a) for a in AK3) == 8
assert sum(a * a for a in AK3) == 16 and 16 / 4 == 4 and 4 ** 0.5 == 2 and round((16 / 5) ** 0.5, 2) == 1.79 and 3 + 5 == 8


def uk3(mit_ab=False, **kw):
    fig = reihe(UK3, YU, **kw) + [titelzeile('Messwerte', YU, anzahl=5, **kw), txt(kx(4, 5) + 0.42, YU + 0.75, 'x̄ = 5', 3, 34, 'end', **kw)]
    if mit_ab:
        fig += [txt(kx(i, 5), YU - 1.15, zs(a), 3, 34, **kw) for i, a in enumerate(AK3)]
        fig += [txt(kx(0, 5) - 0.42, YU - 1.95, 'Abweichungen vom Mittelwert', 3, 30, 'start', **kw)]
    return fig


clip('kontrolle-standardabweichung', 'Daten zusammenfassen: Kontrollfragen zur Standardabweichung',
     'Vier Fragen an fünf Messwerten mit Mittelwert 5: eine Abweichung mit Vorzeichen, die Summe der Quadrate, '
     'von der Quadratsumme zur Standardabweichung und ihre Einheit.',
     ['Standardabweichung', 'Varianz', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Abweichung ist Wert minus Mittelwert: drei minus fünf gleich minus zwei. '
            'Die Drei liegt unter dem Mittelwert, darum das Minus.',
            f(r'3 - \fc{5} = \fc{-2}', 290, 52, ein='@drei'),
            n('unter dem Mittelwert: negativ', 400, 'blau', 42, ein='@unter'),
            bild(uk3(gegeben=True) + [rahmen(1, 1, YU, 5, 1, 1.0)], ein=0.05)),
         sz('Frage 2',
            'Quadriert geben die fünf Abweichungen eins, vier, neun, eins und eins. Zusammen sind das sechzehn.',
            f(r'1 + 4 + 9 + 1 + 1 = \fc{16}', 290, 48, ein='@Zusammen'),
            bild(uk3(True, gegeben=True)
                 + [txt(kx(i, 5), YU - 3.0, str(a * a), 3, 38, ein=t) for i, (a, t) in enumerate(zip(AK3, ['@eins', '@vier', '@neun', '@eins#2', '@eins#3']))]
                 + [txt(kx(0, 5) - 0.42, YU - 3.8, 'Quadrate', 3, 30, 'start', ein='@eins')], ein=0.05)),
         sz('Frage 3',
            'Geteilt wird durch n minus eins, bei fünf Werten also durch vier. Sechzehn durch vier gleich vier: Das ist die Varianz. '
            'Die Wurzel daraus ist zwei.',
            f(r'\fc{s^2} = \frac{16}{5 - 1} = \fc{4}', 290, 48, ein='@Sechzehn'),
            f(r'\fc{s} = \sqrt{4} = \fc{2}', 420, 52, ein='@Wurzel'),
            bild(zettel(['Summe der Quadrate: 16', 'Anzahl Werte: n = 5'], 8.6, g=36, gegeben=True), ein=0.05)),
         sz('Frage 4',
            'Die Varianz hat die Einheit Quadratzentimeter. Die Wurzel macht daraus wieder Zentimeter: '
            'Die Standardabweichung beträgt zwei Zentimeter, in derselben Einheit wie die Messwerte.',
            f(r'\fc{s^2} = 4\,\mathrm{cm^2}', 290, 48, ein='@Varianz'),
            f(r'\fc{s} = 2\,\mathrm{cm}', 400, 52, ein='@Wurzel'),
            n('gleiche Einheit wie die Daten', 520, 'blau', 42, ein='@derselben'),
            bild(zettel(['Die fünf Messwerte sind', 'Längen in Zentimetern:', '6 cm; 3 cm; 8 cm; 4 cm; 4 cm'], 8.6, g=36, gegeben=True), ein=0.05)),
     ], [
         wahl('Frage 1', 'Fünf Messwerte mit dem Mittelwert 5. Welche Abweichung vom Mittelwert hat der Wert 3?',
              ['2', '−2', '8'], 1,
              {0: 'Der Abstand stimmt. Liegt die 3 über oder unter dem Mittelwert?',
               2: 'Du hast zusammengezählt. Die Abweichung ist Wert minus Mittelwert.'},
              'Fünf Messwerte mit dem Mittelwert fünf. Welche Abweichung vom Mittelwert hat der Wert drei?',
              {0: 'Der Abstand stimmt. Liegt die Drei über oder unter dem Mittelwert?',
               2: 'Du hast zusammengezählt. Die Abweichung ist Wert minus Mittelwert.'}),
         wahl('Frage 2', 'Wie gross ist die Summe der Quadrate dieser fünf Abweichungen?',
              ['0', '8', '16'], 2,
              {0: '0 ist die Summe der Abweichungen selbst. Was tust du vor dem Zusammenzählen?',
               1: '8 ist die Summe ohne Minuszeichen. Was tust du vor dem Zusammenzählen?'},
              'Wie gross ist die Summe der Quadrate dieser fünf Abweichungen?',
              {0: 'Null ist die Summe der Abweichungen selbst. Was tust du vor dem Zusammenzählen?',
               1: 'Acht ist die Summe ohne Minuszeichen. Was tust du vor dem Zusammenzählen?'}),
         wahl('Frage 3', 'Summe der Quadrate 16, fünf Werte. Wie gross ist die Standardabweichung?',
              ['2', '4', 'rund 1.79'], 0,
              {1: '4 ist die Varianz. Welcher Schritt fehlt noch?',
               2: 'Du hast durch 5 geteilt. Wodurch teilst du, bevor du die Wurzel ziehst?'},
              'Summe der Quadrate sechzehn, fünf Werte. Wie gross ist die Standardabweichung?',
              {1: 'Vier ist die Varianz. Welcher Schritt fehlt noch?',
               2: 'Du hast durch fünf geteilt. Wodurch teilst du, bevor du die Wurzel ziehst?'}),
         wahl('Frage 4', 'Die Messwerte seien Längen in cm. Welche Einheit hat die Standardabweichung?',
              ['Zentimeter', 'Quadratzentimeter', 'keine'], 0,
              {1: 'Quadratzentimeter hat die Varianz. Was macht die Wurzel mit der Einheit?',
               2: 'Die Standardabweichung ist ein Abstand auf dem Zahlenstrahl. Welche Einheit hat er?'},
              'Die Messwerte seien Längen in Zentimetern. Welche Einheit hat die Standardabweichung?',
              {1: 'Quadratzentimeter hat die Varianz. Was macht die Wurzel mit der Einheit?',
               2: 'Die Standardabweichung ist ein Abstand auf dem Zahlenstrahl. Welche Einheit hat er?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Die ganze Klasse der Themenseite 4.1: Urliste mit n = 22 (dort «Beispiel-Urliste»).
CLIP = 'hilfsmittel'
K22 = DATEN('Klasse', [3, 5, 2, 4, 6, 3, 0, 7, 4, 5, 8, 3, 4, 2, 5, 6, 4, 3, 5, 4, 7, 4])
K22F = K22[:10] + [80] + K22[11:]                       # Tippfehler in B12: 80 statt 8
_m = lambda l: sum(l) / len(l)
_s = lambda l: (sum((v - _m(l)) ** 2 for v in l) / (len(l) - 1)) ** 0.5
assert len(K22) == 22 and sum(K22) == 94 and round(_m(K22), 2) == 4.27 and quart(K22) == (3, 4, 5) and K22.count(4) == 6
assert round(_s(K22), 2) == 1.86 and K22[10] == 8 and round(_m(K22F), 2) == 7.55 and quart(K22F)[1] == 4
assert max(v for i, v in enumerate(K22F) if i != 10) == 7 and min(K22) == 0 and max(K22) == 8
TZ = 0.7                                                # Zeilenhöhe der Tabelle


def ty(z):
    """Mitte der Zeile z; Zeilen 2–12 im linken Block, 13–23 im rechten."""
    return round(8.9 - ((z - 2) % 11) * TZ, 3)


def tx(z):
    return 1.0 if z <= 12 else 4.0


def blatt(werte, fehler=None, t_fehler=None, **kw):
    fig = []
    for b in (1.0, 4.0):
        fig.append(txt(b + 0.8, 9.55, 'B', 5, 28, **kw))
    for z in range(2, 24):
        x = tx(z)
        fig.append(txt(x - 0.45, ty(z) - 0.12, str(z), 5, 24, **kw))
        fig.append(recht(x, ty(z) - TZ / 2, x + 1.6, ty(z) + TZ / 2, 5, 0, 2, **kw))
        if fehler == z:
            fig.append(txt(x + 0.8, ty(z) - 0.13, str(werte[z - 2]), 5, 30, aus=t_fehler))
            fig.append(txt(x + 0.8, ty(z) - 0.13, '80', 4, 30, ein=t_fehler))
            fig.append(recht(x, ty(z) - TZ / 2, x + 1.6, ty(z) + TZ / 2, 4, 0.12, 5, ein=t_fehler))
        else:
            fig.append(txt(x + 0.8, ty(z) - 0.13, str(werte[z - 2]), 5, 30, **kw))
    return fig


def bereich4(**kw):
    return [recht(1.0, ty(12) - TZ / 2, 2.6, ty(2) + TZ / 2, 1, 0.1, 5, **kw),
            recht(4.0, ty(23) - TZ / 2, 5.6, ty(13) + TZ / 2, 1, 0.1, 5, **kw)]


def feld4(y, name, wert, ein, ein_w, farbe=3, aus=None, g=28):
    """Rechts neben der Tabelle: Name der Formel und was sie liefert."""
    a = [txt(6.2, y, name, 5, g, 'start', ein=ein), recht(8.35, y - 0.28, 9.85, y + 0.52, farbe, 0.1, 3, ein=ein_w),
         txt(9.1, y - 0.03, wert, farbe, 32, ein=ein_w)]
    if aus is not None:
        for q in a:
            q['aus'] = aus
    return a


clip('hilfsmittel', 'Daten zusammenfassen: grosse Stichproben und Plausibilität',
     'Zweiundzwanzig Lernzeiten in der Tabellenkalkulation: die Formeln für Mittelwert, Median, Modus und '
     'Standardabweichung, die Warnung bei den Quartilen — und wie ein Tippfehler an Mittelwert, Median, Minimum und '
     'Maximum auffällt.',
     ['Tabellenkalkulation', 'MITTELWERT', 'MEDIAN', 'STABW.S', 'Plausibilität'], [
         sz('Ganze Klasse',
            'Jetzt geht es um die ganze Klasse: zweiundzwanzig Lernzeiten. Von Hand wird das mühsam und fehleranfällig. '
            'Die Werte stehen darum in einer Tabellenkalkulation, in den Zellen B zwei bis B dreiundzwanzig.',
            titel('Grosse Stichprobe', 260, 72),
            n('Lernzeit pro Woche in Stunden,|ganze Klasse: @n = 22@', 390, 'tinte', 42, ein='@zweiundzwanzig'),
            f(r'\text{Bereich } \fa{\text{B2:B23}}', 580, 50, ein='@Zellen'),
            bild(blatt(K22) + bereich4(ein='@Zellen'), ein='@ganze')),
         sz('Formeln',
            'Für jede Masszahl gibt es eine Formel. Die Formel für den Mittelwert liefert rund vier Komma zwei sieben. '
            'Die Formel für den Median liefert vier, die für den Modus ebenfalls vier. '
            'Und die Formel für die Standardabweichung einer Stichprobe liefert rund eins Komma acht sechs.',
            f(r'\text{=MITTELWERT(}\fa{\text{B2:B23}}\text{)}', 280, 38, ein='@Mittelwert'),
            f(r'\text{=MEDIAN(}\fa{\text{B2:B23}}\text{)}', 380, 38, ein='@Median'),
            f(r'\text{=MODUS.EINF(}\fa{\text{B2:B23}}\text{)}', 480, 38, ein='@Modus'),
            f(r'\text{=STABW.S(}\fa{\text{B2:B23}}\text{)}', 580, 38, ein='@Standardabweichung'),
            n('Die Namen gelten für deutsch|eingestellte Programme.', 700, 'blau', 36, ein='@Standardabweichung+2.0'),
            bild(blatt(K22) + bereich4()
                 + feld4(8.6, 'Mittelwert', '≈ 4.27', '@Mittelwert', '@rund')
                 + feld4(7.1, 'Median', '4', '@Median', '@vier#2', 2)
                 + feld4(5.6, 'Modus', '4', '@Modus', '@ebenfalls', 5)
                 + feld4(4.1, 's', '≈ 1.86', '@Standardabweichung', '@rund#2'), ein=0.05)),
         sz('Quartile',
            'Auch für die Quartile gibt es eine Formel. Aber Vorsicht: Das Programm rechnet sie nach einem anderen Verfahren '
            'als du von Hand. Bei kleinen Stichproben können die Ergebnisse deshalb voneinander abweichen. '
            'Hier stimmen sie überein: Q eins ist drei, Q drei ist fünf.',
            f(r'\text{=QUARTILE.INKL(}\fa{\text{B2:B23}}\text{; 1)}', 280, 36, ein='@Formel'),
            f(r'\text{=QUARTILE.INKL(}\fa{\text{B2:B23}}\text{; 3)}', 370, 36, ein='@Formel+0.6'),
            n('anderes Verfahren als|«Median der Hälften»', 480, 'rot', 40, ein='@anderen'),
            f(r'\text{hier beide: } \fb{Q_1} = 3,\ \fb{Q_3} = 5', 640, 42, ein='@überein'),
            bild(blatt(K22) + bereich4()
                 + feld4(8.6, 'Q₁', '3', '@Formel', '@Q#2', 2) + feld4(7.1, 'Q₃', '5', '@Formel+0.6', '@Q#3', 2), ein=0.05)),
         sz('Kann das stimmen',
            'Ein Programm rechnet richtig, aber es rechnet mit dem, was du eintippst. In Zelle B zwölf steht jetzt achtzig statt acht. '
            'Der Mittelwert springt auf rund sieben Komma fünf fünf. Das ist mehr als jeder der übrigen einundzwanzig Werte. '
            'Der Median bleibt vier. Ein so grosser Unterschied ist ein Warnsignal: Schau dir Minimum und Maximum an.',
            n('Tippfehler in B12: 80 statt 8', 280, 'rot', 42, ein='@achtzig'),
            f(r'\fc{\bar{x}} \approx 4.27 \;\to\; \fc{\bar{x}} \approx 7.55', 390, 42, ein='@springt'),
            f(r'\fb{\tilde{x}} = 4 \;\to\; \fb{\tilde{x}} = 4', 490, 42, ein='@Median'),
            n('Warnsignal: Mittelwert und Median|weit auseinander', 610, 'blau', 40, ein='@Warnsignal'),
            bild(blatt(K22, 12, '@achtzig') + bereich4()
                 + feld4(8.6, 'Mittelwert', '≈ 4.27', 0.05, 0.05, aus='@springt') + feld4(8.6, 'Mittelwert', '≈ 7.55', '@springt', '@springt')
                 + feld4(7.1, 'Median', '4', 0.05, 0.05, 2)
                 + feld4(5.6, 'Minimum', '0', '@Minimum', '@Minimum', 5) + feld4(4.1, 'Maximum', '80', '@Maximum', '@Maximum', 4), ein=0.05)),
         MERKE('Zum Mitnehmen: Drei schnelle Proben. Erstens: Stimmt die Anzahl der Werte? '
               'Zweitens: Mittelwert und Median liegen nie unter dem kleinsten und nie über dem grössten Wert. '
               'Drittens: Die Standardabweichung ist nie negativ und nie grösser als die Spannweite.',
               'Stimmt die Anzahl @n@?|@\\bar{x}@ und @\\tilde{x}@ liegen zwischen Minimum und Maximum.|'
               '@s@ ist nie negativ und nie grösser|als die Spannweite.', 40),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-hilfsmittel'
TA1 = DATEN('Punktzahlen Themenseite A1', [12, 12, 14, 15, 17, 18, 20])       # Themenseite 4.3, Aufgabe A1
assert quart(TA1) == (12, 15, 18) and 194 - 158 == 36
# QUARTILE.INKL rechnet mit linearer Interpolation: Platz 1 + (n − 1) · 0.25 = 2.5 → 12 + 0.5 · (14 − 12) = 13 (so auch die Themenseite)
assert TA1[1] + 0.5 * (TA1[2] - TA1[1]) == 13

clip('kontrolle-hilfsmittel', 'Daten zusammenfassen: Kontrollfragen zu Hilfsmitteln und Plausibilität',
     'Vier Fragen: die Formel für die Standardabweichung, ein unmöglicher Mittelwert, eine plausible '
     'Standardabweichung und zwei verschiedene Ergebnisse für Q1.',
     ['Tabellenkalkulation', 'Plausibilität', 'STABW.S', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die erste Formel liefert die Standardabweichung einer Stichprobe: Ihr Name ist die Abkürzung dafür. '
            'Mittelwert und Median sind Lagemasse: Sie sagen, wo die Daten liegen, nicht, wie weit sie streuen.',
            f(r'\text{=STABW.S(}\fa{\text{B2:B41}}\text{)}', 290, 46, ein='@erste'),
            n('Standardabweichung der Stichprobe', 390, 'blau', 40, ein='@Standardabweichung'),
            bild(zettel(['In B2 bis B41 stehen', '40 Körpergrössen in cm.'], 8.6, g=36, gegeben=True), ein=0.05)),
         sz('Frage 2',
            'Jeder der vierzig Werte ist mindestens hundertachtundfünfzig. Dann ist es auch ihr Mittelwert. '
            'Hundertneunundvierzig kann nicht stimmen. Prüf, welchen Bereich die Formel erfasst.',
            f(r'158 \le \fc{\bar{x}} \le 194', 290, 50, ein='@auch'),
            n('149 cm kann nicht stimmen.', 400, 'rot', 42, ein='@nicht'),
            bild(zettel(['40 Körpergrössen', 'kleinster Wert: 158 cm', 'grösster Wert: 194 cm', 'Das Programm zeigt:', 'Mittelwert 149 cm'], 8.6, g=36, gegeben=True)
                 + [dict(q, ein=1.0) for q in strahl(140, 200, 2.2, range(140, 201, 10))[0]]
                 + band(1.0 + 18 / 60 * 8, 1.0 + 54 / 60 * 8, 2.2, 3.0, 1, 'alle 40 Werte', 28, ein=1.0)
                 + marke(1.0 + 9 / 60 * 8, 2.2, 3.4, 4, '149', 30, ein='@Hundertneunundvierzig'), ein=0.05)),
         sz('Frage 3',
            'Die Standardabweichung ist nie negativ, und sie ist nie grösser als die Spannweite, hier sechsunddreissig Zentimeter. '
            'Von den drei Zahlen kann nur acht Zentimeter stimmen.',
            f(r'0 \le \fc{s} \le \text{Spannweite}', 290, 46, ein='@nie'),
            f(r'194 - 158 = 36', 400, 46, ein='@Spannweite'),
            n('möglich: 8 cm', 520, 'blau', 42, ein='@nur'),
            bild(zettel(['40 Körpergrössen', 'kleinster Wert: 158 cm', 'grösster Wert: 194 cm'], 8.6, g=36, gegeben=True), ein=0.05)),
         sz('Frage 4',
            'Von Hand: Die untere Hälfte ist zwölf, zwölf, vierzehn, ihr Median ist zwölf. '
            'Das Programm benutzt ein anderes Verfahren und kommt auf dreizehn. '
            'Beide Ergebnisse sind nach ihrem Verfahren richtig.',
            f(r'\text{von Hand: } \fb{Q_1} = 12', 290, 46, ein='@Median'),
            f(r'\text{Programm: } 13', 390, 46, ein='@dreizehn'),
            n('zwei Verfahren, beide richtig', 510, 'blau', 42, ein='@Beide'),
            bild(reihe(TA1, YU, gegeben=True) + [titelzeile('Rangliste: Punktzahlen', YU, anzahl=7, gegeben=True)]
                 + klammer(kx(0, 7) - 0.45, kx(2, 7) + 0.45, YU - 1.3, 5, 'untere Hälfte', ein='@untere')
                 + [rahmen(1, 1, YU, 7, 2, '@Median')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Welche Formel liefert die Standardabweichung der Stichprobe?',
              ['STABW.S', 'MEDIAN', 'MITTELWERT'], 0,
              {1: 'Der Median ist ein Lagemass. Gefragt ist ein Streumass.',
               2: 'Der Mittelwert ist ein Lagemass. Gefragt ist ein Streumass.'},
              'Welche Formel liefert die Standardabweichung der Stichprobe?',
              {1: 'Der Median ist ein Lagemass. Gefragt ist ein Streumass.',
               2: 'Der Mittelwert ist ein Lagemass. Gefragt ist ein Streumass.'}),
         wahl('Frage 2', 'Werte von 158 cm bis 194 cm, Mittelwert 149 cm. Kann das stimmen?',
              ['Ja: kleine Werte', 'Nein', 'Ja: Ausreisser'], 1,
              {0: 'Auch die kleinsten Werte sind hier 158 cm oder grösser. Kann ihr Mittelwert darunter liegen?',
               2: 'Ein Ausreisser zieht den Mittelwert zu sich hin. Liegt hier ein Wert unter 158 cm?'},
              'Werte von hundertachtundfünfzig bis hundertvierundneunzig Zentimeter, Mittelwert hundertneunundvierzig Zentimeter. Kann das stimmen?',
              {0: 'Auch die kleinsten Werte sind hier hundertachtundfünfzig Zentimeter oder grösser. Kann ihr Mittelwert darunter liegen?',
               2: 'Ein Ausreisser zieht den Mittelwert zu sich hin. Liegt hier ein Wert unter hundertachtundfünfzig Zentimetern?'}),
         wahl('Frage 3', 'Welche Zahl kann die Standardabweichung dieser 40 Körpergrössen sein?',
              ['−4 cm', '8 cm', '52 cm'], 1,
              {0: 'Die Standardabweichung ist eine Wurzel. Kann sie negativ sein?',
               2: 'Grösster minus kleinster Wert ist hier 36 cm. Kann die typische Abweichung vom Mittelwert grösser sein?'},
              'Welche Zahl kann die Standardabweichung dieser vierzig Körpergrössen sein?',
              {0: 'Die Standardabweichung ist eine Wurzel. Kann sie negativ sein?',
               2: 'Grösster minus kleinster Wert ist hier sechsunddreissig Zentimeter. Kann die typische Abweichung vom Mittelwert grösser sein?'}),
         wahl('Frage 4', 'Von Hand ist Q1 = 12, die Formel liefert 13. Wer hat sich verrechnet?',
              ['das Programm', 'du', 'niemand'], 2,
              {0: 'Das Programm rechnet richtig, aber nach seinem eigenen Verfahren. Ist es dasselbe wie deines?',
               1: 'Rechne nach: Die untere Hälfte ist 12; 12; 14. Rechnet das Programm nach demselben Verfahren wie du?'},
              'Von Hand ist Q eins gleich zwölf, die Formel liefert dreizehn. Wer hat sich verrechnet?',
              {0: 'Das Programm rechnet richtig, aber nach seinem eigenen Verfahren. Ist es dasselbe wie deines?',
               1: 'Rechne nach: Die untere Hälfte ist zwölf, zwölf, vierzehn. Rechnet das Programm nach demselben Verfahren wie du?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# Beispiel der Themenseite 4.3 («Robustheit»): Löhne in einem kleinen Betrieb.
CLIP = 'entscheiden'
LO = DATEN('Löhne', [3500, 3800, 4000, 4200, 4400, 4600, 25000])
LO40 = LO[:6] + [40000]
assert sum(LO) == 49500 and round(_m(LO)) == 7071 and quart(LO) == (3800, 4200, 4600) and 4600 - 3800 == 800
assert round(_s(LO)) == 7914 and round(_m(LO40)) == 9214 and quart(LO40) == (3800, 4200, 4600)
LOX = lambda v: round(0.7 + v / 40000 * 8.6, 3)           # Zahlenstrahl 0 … 40 000 Fr.
LY = 3.0
tsd = lambda v: '0' if v == 0 else ('%d' % v)[:-3] + '\u202f' + ('%d' % v)[-3:]


def lohnbild(t_weg=None, t_an=None, mittel=True, median=True, **kw):
    fig = [dict(q, **kw) for q in strahl(0, 40000, LY, range(0, 40001, 10000), 0.7, 9.3, name='Monatslohn [Fr.]', text=tsd, g=26)[0]]
    for i, v in enumerate(LO[:6]):
        fig.append(pkt(LOX(v), round(LY + 0.34 + 0.34 * i, 2), 1, True, 0.15, **kw))
    fig.append(txt(LOX(4000) + 0.5, LY + 1.5, '6 Angestellte', 1, 28, 'start', **kw))
    chefin = pkt(LOX(25000), LY + 0.34, 4, True, 0.2, **kw)
    cht = txt(LOX(25000), LY + 0.85, 'Inhaberin', 4, 28, **kw)
    mw = dict(art='vieleck', punkte=[[LOX(7071), LY - 1.25], [LOX(7071) - 0.24, LY - 1.75], [LOX(7071) + 0.24, LY - 1.75]], farbe=3, fuellung=1, dicke=3)
    mwt = txt(LOX(7071), LY - 2.4, 'Mittelwert', 3, 30)
    if t_weg is not None:
        chefin['bewegung'] = [[t_weg, {}], [t_an, {'m': [LOX(40000), LY + 0.34]}]]
        cht['bewegung'] = [[t_weg, {}], [t_an, {'bei': [LOX(40000) - 0.3, LY + 0.85]}]]
        mw['bewegung'] = [[t_weg, {}], [t_an, {'punkte': [[LOX(9214), LY - 1.25], [LOX(9214) - 0.24, LY - 1.75], [LOX(9214) + 0.24, LY - 1.75]]}]]
        mwt['bewegung'] = [[t_weg, {}], [t_an, {'bei': [LOX(9214), LY - 2.4]}]]
    fig += [chefin, cht]
    if mittel:
        fig += [dict(mw, **({'ein': mittel} if mittel is not True else {})), dict(mwt, **({'ein': mittel} if mittel is not True else {}))]
    if median:
        k = {'ein': median} if median is not True else {}
        fig += [dict(art='vieleck', punkte=[[LOX(4200), LY + 2.55], [LOX(4200) - 0.24, LY + 3.05], [LOX(4200) + 0.24, LY + 3.05]], farbe=2, fuellung=1, dicke=3, **k),
                txt(LOX(4200), LY + 3.3, 'Median', 2, 30, **k)]
    return fig


def huegel(anz, x0, y, farbe=1, dx=0.42, **kw):
    """Kleines Punktdiagramm: anz[i] Punkte über der Stelle i."""
    fig = [linie(x0 - 0.3, y, x0 + dx * (len(anz) - 1) + 0.3, y, 5, 3, **kw)]
    for i, a in enumerate(anz):
        fig += [pkt(round(x0 + dx * i, 2), round(y + 0.28 + 0.36 * j, 2), farbe, True, 0.14, **kw) for j in range(a)]
    return fig


clip('entscheiden', 'Daten zusammenfassen: Welche Masszahl passt?',
     'Sechs Löhne und einer weit daneben: Der Mittelwert wandert mit dem Ausreisser, der Median bleibt; die '
     'Standardabweichung wird aufgeblasen, die Quartilsdifferenz nicht. Daraus die Regel, welches Paar von Masszahlen '
     'zu welchen Daten passt — und wann trotzdem der Mittelwert gefragt ist.',
     ['Robustheit', 'Ausreisser', 'Mittelwert', 'Median', 'Masszahl wählen'], [
         sz('Löhne',
            'In einem kleinen Betrieb verdienen sechs Angestellte zwischen dreitausendfünfhundert und viertausendsechshundert Franken im Monat, '
            'die Inhaberin fünfundzwanzigtausend. Der Mittelwert liegt bei rund siebentausendeinundsiebzig Franken. '
            'So viel verdient hier niemand, nicht einmal annähernd. Der Median ist viertausendzweihundert Franken.',
            titel('Welche Zahl passt?', 260, 72),
            f(r'\fc{\bar{x}} \approx 7071\ \text{Fr.}', 400, 50, ein='@Mittelwert'),
            n('So viel verdient hier niemand.', 490, 'rot', 40, ein='@niemand'),
            f(r'\fb{\tilde{x}} = 4200\ \text{Fr.}', 620, 50, ein='@Median'),
            bild(lohnbild(mittel='@Mittelwert', median='@Median'), ein=0.05)),
         sz('Robust',
            'Steigt der Lohn der Inhaberin, wandert der Mittelwert mit. Der Median rührt sich nicht: '
            'Er schaut nur auf den Rang, und die Inhaberin bleibt die Letzte der Rangliste. Darum heisst der Median robust.',
            n('Der Mittelwert wandert mit.', 290, 'gruen', 42, ein='@wandert'),
            n('Der Median bleibt: Er zählt nur den Rang.', 400, 'orange', 40, ein='@rührt'),
            f(r'\text{Median: } \fb{\text{robust}}', 540, 52, ein='@robust'),
            bild(lohnbild('@Steigt', '@Steigt+3.0'), ein=0.05)),
         sz('Streuung',
            'Bei den Streumassen ist es gleich. Die Standardabweichung rechnet mit allen Werten: Sie beträgt hier '
            'rund siebentausendneunhundert Franken, obwohl sechs der sieben Löhne nahe beieinanderliegen. '
            'Die Quartilsdifferenz schaut auf Ränge: Sie beträgt achthundert Franken.',
            f(r'\fc{s} \approx 7914\ \text{Fr.}', 300, 50, ein='@rund'),
            n('vom Ausreisser aufgeblasen', 390, 'rot', 40, ein='@obwohl'),
            f(r'\fb{\text{QD}} = 4600 - 3800 = \fb{800}\ \text{Fr.}', 530, 44, ein='@achthundert'),
            bild(lohnbild()
                 + [linie(LOX(7071), LY - 2.7, LOX(7071 + 7914), LY - 2.7, 3, 6, ein='@rund'),
                    txt(LOX(7071 + 7914) + 0.2, LY - 2.82, 's ≈ 7914', 3, 30, 'start', ein='@rund'),
                    linie(LOX(3800), LY + 4.6, LOX(4600), LY + 4.6, 2, 8, ein='@achthundert'),
                    txt(LOX(4600) + 0.25, LY + 4.48, 'QD = 800', 2, 30, 'start', ein='@achthundert')], ein=0.05)),
         sz('Paare',
            'Daraus folgt die Regel. Sind die Daten etwa symmetrisch und ohne Ausreisser, passen Mittelwert und Standardabweichung. '
            'Sind sie schief oder gibt es Ausreisser, passen Median und Quartilsdifferenz. '
            'Und bei Merkmalen ohne Reihenfolge, wie dem Verkehrsmittel, bleibt nur der Modus. '
            'Er passt auch immer dann, wenn nach dem Häufigsten gefragt ist.',
            f(r'\fc{\bar{x}} \text{ und } \fc{s}', 300, 52, ein='@passen'),
            f(r'\fb{\tilde{x}} \text{ und } \fb{\text{QD}}', 480, 52, ein='@passen#2'),
            f(r'\text{Modus}', 660, 48, ein='@Modus'),
            bild(huegel([1, 2, 4, 5, 4, 2, 1], 3.6, 7.2, ein='@symmetrisch')
                 + [txt(5.0, 6.4, 'symmetrisch, ohne Ausreisser', 5, 30, ein='@symmetrisch')]
                 + huegel([5, 4, 2, 1, 1, 0, 0, 0, 0, 0, 0, 1], 2.6, 3.4, ein='@schief')
                 + [txt(5.0, 2.6, 'schief oder mit Ausreissern', 5, 30, ein='@schief'),
                    txt(5.0, 0.8, 'ohne Reihenfolge: Bus, Velo, Bus, Zug …', 5, 30, ein='@Merkmalen')], ein=0.05)),
         sz('Die Frage entscheidet',
            'Robust heisst aber nicht immer besser. Will die Inhaberin wissen, wie viel Lohn der Betrieb im Monat insgesamt auszahlt, '
            'hilft ihr nur der Mittelwert: Sieben mal der Mittelwert gibt die Lohnsumme. '
            'Es kommt also auf die Frage an, die du beantworten willst.',
            n('Robust heisst nicht immer besser.', 290, 'rot', 42, ein='@nicht'),
            f(r'7 \cdot \fc{\bar{x}} = 49\,500\ \text{Fr.}', 420, 48, ein='@Sieben'),
            n('Lohnsumme: nur mit dem Mittelwert', 520, 'blau', 40, ein='@Lohnsumme'),
            n('Entscheidend ist die Frage.', 660, 'blau', 44, ein='@Frage'),
            bild(lohnbild(), ein=0.05)),
         MERKE('Zum Mitnehmen: Mittelwert und Standardabweichung gehören zusammen, Median und Quartilsdifferenz gehören zusammen. '
               'Ausreisser und schiefe Daten sprechen für das zweite Paar. '
               'Liegen Mittelwert und Median weit auseinander, ist das ein Hinweis auf schiefe Daten.',
               '@\\bar{x}@ mit @s@: symmetrische Daten ohne Ausreisser|@\\tilde{x}@ mit QD: schiefe Daten, Ausreisser|'
               'Modus: Merkmale ohne Reihenfolge; Frage nach dem Häufigsten|@\\bar{x}@ und @\\tilde{x}@ weit auseinander: schiefe Daten', 40),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-entscheiden'

# Punktbilder, die sich nachrechnen lassen (Prüfung M8, N3): Wartezeiten in Schritten von 2.5 min, Schuhgrössen 38 … 43
_W4 = [3, 6, 5, 3, 2, 1, 0, 1, 0, 0, 0, 0, 1, 0, 3, 1, 1]
_w4 = [2.5 * i for i, k in enumerate(_W4) for _ in range(k)]
assert len(_w4) == 27 and round(sum(_w4) / 27, 1) == 12.0 and sorted(_w4)[13] == 5.0
_S2 = [1, 3, 5, 3, 2, 1]
_s2 = [38 + i for i, k in enumerate(_S2) for _ in range(k)]
assert round(sum(_s2) / len(_s2), 1) == 40.3 and max(_S2) == _S2[2]

clip('kontrolle-entscheiden', 'Daten zusammenfassen: Kontrollfragen zur Wahl der Masszahl',
     'Vier Fragen: der typische Preis bei einem Ausreisser, die Schuhgrösse zum Nachbestellen, das Streumass zum '
     'Mittelwert und was ein grosser Unterschied zwischen Mittelwert und Median verrät.',
     ['Masszahl wählen', 'Robustheit', 'Ausreisser', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Villa ist ein Ausreisser. Sie geht mit ihrer ganzen Grösse in den Mittelwert ein und zieht ihn weit nach oben. '
            'Der Median bleibt bei den gewöhnlichen Wohnungen.',
            n('Villa: Ausreisser', 290, 'rot', 42, ein='@Ausreisser'),
            n('Der Mittelwert wird hochgezogen.', 390, 'gruen', 40, ein='@zieht'),
            f(r'\text{typischer Preis: } \fb{\text{Median}}', 520, 46, ein='@Median'),
            bild(zettel(['Zehn Wohnungen zum Verkauf:', 'neun für 400 000 bis 700 000 Fr.,', 'eine Villa für 6 Millionen Fr.'], 8.6, gegeben=True)
                 + [dict(q, ein=1.0) for q in strahl(0, 6, 2.4, range(0, 7), name='Preis [Mio. Fr.]')[0]]
                 + [pkt(1.0 + (0.4 + 0.035 * i) / 6 * 8, 2.4 + 0.34 + 0.3 * i, 1, True, 0.13, ein=1.0) for i in range(9)]
                 + [pkt(9.0, 2.74, 4, True, 0.18, ein='@Ausreisser'), txt(9.0, 3.2, 'Villa', 4, 28, ein='@Ausreisser')], ein=0.05)),
         sz('Frage 2',
            'Gefragt ist die Grösse, die am häufigsten verkauft wird. Das ist genau der Modus.',
            f(r'\text{häufigster Wert} = \text{Modus}', 290, 48, ein='@Modus'),
            bild(zettel(['Ein Schuhgeschäft fragt:', 'Welche Grösse müssen wir', 'am häufigsten nachbestellen?'], 8.6, gegeben=True)
                 + huegel(_S2, 3.9, 2.6, ein=1.0)
                 + [txt(3.9 + 0.42 * i, 1.95, str(38 + i), 5, 24, ein=1.0) for i in range(6)]
                 + [recht(3.9 + 0.84 - 0.2, 2.7, 3.9 + 0.84 + 0.2, 4.75, 5, 0, 5, ein='@häufigsten')], ein=0.05)),
         sz('Frage 3',
            'Mittelwert und Standardabweichung gehören zusammen: Die Standardabweichung misst die Abweichungen vom Mittelwert. '
            'Die Quartilsdifferenz gehört zum Median.',
            f(r'\fc{\bar{x}} \text{ und } \fc{s}', 290, 52, ein='@gehören'),
            f(r'\fb{\tilde{x}} \text{ und } \fb{\text{QD}}', 420, 52, ein='@Quartilsdifferenz'),
            bild(zettel(['Körpergrössen von 25 Lernenden,', 'etwa symmetrisch verteilt,', 'ohne Ausreisser.', 'Angegeben wird der Mittelwert.'], 8.6, gegeben=True)
                 + huegel([1, 3, 5, 7, 5, 3, 1], 3.7, 1.6, ein=1.0), ein=0.05)),
         sz('Frage 4',
            'Der Mittelwert ist viel grösser als der Median. Das spricht für schiefe Daten: '
            'Die meisten warten kurz, einige wenige sehr lange. Die langen Wartezeiten ziehen den Mittelwert nach oben.',
            n('@\\bar{x}@ viel grösser als @\\tilde{x}@: schiefe Daten', 290, 'blau', 40, ein='@schiefe'),
            n('wenige sehr lange Wartezeiten', 390, 'rot', 40, ein='@wenige'),
            bild(zettel(['Wartezeit an einem Schalter:', 'Mittelwert 12 Minuten,', 'Median 5 Minuten'], 8.6, gegeben=True)
                 + huegel(_W4, 1.4, 2.2, ein=1.0)
                 + [txt(1.4 + 0.42 * i, 1.55, str(2.5 * i).rstrip('0').rstrip('.'), 5, 22, ein=1.0) for i in range(0, 17, 4)]
                 + [txt(9.0, 0.8, 'Wartezeit [min]', 5, 26, 'end', ein=1.0)], ein=0.05)),
     ], [
         wahl('Frage 1', 'Neun Wohnungen und eine Villa: Welches Lagemass zeigt den typischen Preis?',
              ['der Mittelwert', 'der Modus', 'der Median'], 2,
              {0: 'Die Villa geht mit ihrer ganzen Grösse in den Mittelwert ein. Wohin zieht sie ihn?',
               1: 'Bei Preisen kommt kaum ein Wert zweimal vor. Was wäre dann der häufigste Wert?'},
              'Neun Wohnungen und eine Villa: Welches Lagemass zeigt den typischen Preis?',
              {0: 'Die Villa geht mit ihrer ganzen Grösse in den Mittelwert ein. Wohin zieht sie ihn?',
               1: 'Bei Preisen kommt kaum ein Wert zweimal vor. Was wäre dann der häufigste Wert?'}),
         wahl('Frage 2', 'Welches Lagemass nennt die Schuhgrösse, die am häufigsten verkauft wird?',
              ['der Mittelwert', 'der Median', 'der Modus'], 2,
              {0: 'Der Mittelwert könnte 40.3 sein. Gibt es diese Grösse zu kaufen?',
               1: 'Der Median teilt die Verkäufe in zwei Hälften. Sagt er, welche Grösse am meisten verkauft wird?'},
              'Welches Lagemass nennt die Schuhgrösse, die am häufigsten verkauft wird?',
              {0: 'Der Mittelwert könnte vierzig Komma drei sein. Gibt es diese Grösse zu kaufen?',
               1: 'Der Median teilt die Verkäufe in zwei Hälften. Sagt er, welche Grösse am meisten verkauft wird?'}),
         wahl('Frage 3', 'Welches Streumass gehört zum Mittelwert?',
              ['Standardabweichung', 'Quartilsdifferenz', 'Modus'], 0,
              {1: 'Sie arbeitet mit Rängen, wie der Median.',
               2: 'Der Modus ist ein Lagemass, kein Streumass.'},
              'Welches Streumass gehört zum Mittelwert?',
              {1: 'Sie arbeitet mit Rängen, wie der Median.',
               2: 'Der Modus ist ein Lagemass, kein Streumass.'}),
         wahl('Frage 4', 'Mittelwert 12 Minuten, Median 5 Minuten. Was steckt dahinter?',
              ['Symmetrie', 'lange Wartezeiten', 'Fehler'], 1,
              {0: 'Bei symmetrischen Daten liegen Mittelwert und Median nahe beieinander. Ist das hier so?',
               2: 'Beide Zahlen können stimmen. Welche der beiden reagiert auf einzelne sehr grosse Werte?'},
              'Mittelwert zwölf Minuten, Median fünf Minuten. Was steckt dahinter?',
              {0: 'Bei symmetrischen Daten liegen Mittelwert und Median nahe beieinander. Ist das hier so?',
               2: 'Beide Zahlen können stimmen. Welche der beiden reagiert auf einzelne sehr grosse Werte?'}),
     ], art='Kontrollclip')

# ---------------------------------------------------------------- Schlussprüfung
lage = [0, 0, 0]
for name, rr in RICHTIG.items():
    for r_ in rr:
        lage[r_] += 1
print('Lage der richtigen Antwort (1./2./3.):', lage, '·', RICHTIG)
assert min(lage) >= 6, 'richtige Antwort zu einseitig verteilt'
json.dump(FESTE, open(HIER + 'feste-listen.json', 'w'), ensure_ascii=False, indent=1)
print(len(FESTE), 'feste Datensätze → feste-listen.json')
if UNAUFGELOEST:
    print('UNAUFGELOESTE ANKER:', UNAUFGELOEST)
if os.environ.get('ANKERLISTE'):
    print('\nMEHRDEUTIGE ANKER (%d):' % len(MEHRDEUTIG))
    for z_ in sorted(MEHRDEUTIG):
        print('  ' + z_)
