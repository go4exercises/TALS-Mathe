"""Erzeugt die acht Drehbücher des Leitprogramms Datenanalyse: Grundlagen (GF 4.1, 24.12.2026).

  python3 scripts/lp/datenanalyse-grundlagen/clips.py

Clips `g4-1-lp-*`, Reihe «Daten erheben», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text.
Ankermaschine wörtlich aus scripts/lp/lineare-gleichungen/clips.py.

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Bild: In der Datenanalyse gibt es kein Koordinatensystem. Das Bild rechts (x 1010, y 175, 760 × 760) ist ein
`graf` ohne Achsen und Karo mit dem Fenster 0…10 × 0…10 (76 px je Einheit); gezeichnet wird mit `figuren`
(Punkte = Personen, Karten = Werte, Tabellenzellen), bewegt mit `bewegung` an den Figuren.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Grundgesamtheit; die Daten (betrachteter Wert, Datenbereich)       \\fa{…}
  2 orange = Stichprobe; Rang bzw. k; was ausgewählt ist                         \\fb{…}
  3 grün   = Ergebnis (was eine Formel liefert, wahrer Wert, richtig)            \\fc{…}
  4 rot    = Fehler, Verzerrung                                                  \\fd{…}
  5 Tinte  = neutral

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene (Urliste, Tabelle). Alles
andere — links wie im Bild — erscheint frühestens 1.0 s nach der Antwort; `sz()` erzwingt es für jede Figur,
die nicht `gegeben=True` trägt.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g4-1-lp-'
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

FOLGE = {'stichprobe': 1, 'kontrolle-stichprobe': 2, 'rangliste': 3, 'kontrolle-rangliste': 4, 'tabelle': 5,
         'kontrolle-tabelle': 6, 'qualitaet': 7, 'kontrolle-qualitaet': 8}
RICHTIG = {}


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
         'schlagworte': schlag, 'themenbereich': 'Datenanalyse · Grundlagen',
         'fach': 'Grundlagenfach', 'lerngebiet': '4 · Datenanalyse',
         'lektion': ['g4-1'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Daten erheben', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms datenanalyse-grundlagen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        RICHTIG[name] = [q['richtig'] for q in fragen]
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


# ---------------------------------------------------------------- Punktfeld (Personen)
def feld(spalten=12, zeilen=10, x0=0.6, dx=0.8, y0=9.2, dy=0.55):
    """Mittelpunkte eines Felds von Personen, spaltenweise: Index = spalte · zeilen + zeile."""
    return [(round(x0 + dx * i, 3), round(y0 - dy * j, 3)) for i in range(spalten) for j in range(zeilen)]


def zufall(k, anzahl, saat):
    """Feste «zufällige» Auswahl (linearer Kongruenzgenerator, damit jeder Lauf dasselbe Drehbuch schreibt)."""
    x, aus = saat, []
    while len(aus) < k:
        x = (x * 1103515245 + 12345) % 2 ** 31
        i = x % anzahl
        if i not in aus:
            aus.append(i)
    return aus


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# Beispiel der Themenseite: «Wie viele Stunden hast du letzte Woche für Mathe gelernt?», Klasse mit 22 Lernenden,
# Grundgesamtheit «alle BM-Lernenden in der Schweiz»; Anna 3 h (Tabellenbeispiel der Themenseite).
CLIP = 'stichprobe'
F1 = feld(12, 8, 0.6, 0.8, 9.3, 0.6)                # 96 Punkte, y von 9.3 bis 5.1
S1 = list(range(32, 54))                             # die 22 der Stichprobe: ein Block (eine Klasse), nicht verstreut
ZIEL1 = [(round(0.9 + 0.78 * (k % 11), 2), 2.6 - 0.9 * (k // 11)) for k in range(22)]   # zwei Reihen im Kasten


def feld1(stichprobe_ab=None, wandern=None):
    """Feld der Grundgesamtheit (blau, hohl). Ab `stichprobe_ab` werden die 22 orange; `wandern` = (t0, t1):
    sie fahren in den Kasten unten."""
    fig = []
    for i, (x, y) in enumerate(F1):
        if i in S1 and stichprobe_ab is not None:
            k = S1.index(i)
            p = pkt(x, y, 1)
            bw = [[stichprobe_ab, {}], [_plus(stichprobe_ab, 0.3), {'farbe': 2, 'fuellung': 1}]]
            if wandern:
                bw += [[wandern[0], {}], [wandern[1], {'m': list(ZIEL1[k])}]]
            p['bewegung'] = bw
            fig.append(p)
        else:
            fig.append(pkt(x, y, 1))
    return fig


def kasten1(farbe=2, **kw):
    return recht(0.35, 1.15, 9.25, 3.15, farbe, 0.05, 3, **kw)


clip('stichprobe', 'Daten erheben: Grundgesamtheit, Stichprobe, Merkmal',
     'Über wen soll die Aussage gelten, und wer wird wirklich befragt? Grundgesamtheit, Stichprobe und '
     'Stichprobenumfang n an der Klassenumfrage zur Lernzeit, dazu Merkmalsträger, Merkmal und Ausprägung — '
     'und warum dieselbe Klasse je nach Fragestellung Stichprobe oder Grundgesamtheit ist.',
     ['Grundgesamtheit', 'Stichprobe', 'Stichprobenumfang', 'Merkmal', 'Ausprägung'], [
         sz('Über wen',
            'Wie viele Stunden lernen die Lernenden der Berufsmaturität pro Woche für Mathe? Bevor du jemanden fragst, '
            'legst du fest, über wen die Aussage gelten soll. Diese Menge heisst Grundgesamtheit: '
            'hier alle Lernenden der Berufsmaturität in der Schweiz.',
            titel('Über wen?', 270, 80),
            n('«Wie viele Stunden hast du|letzte Woche für Mathe gelernt?»', 400, 'tinte', 42, ein=0.5),
            f(r'\fa{\text{Grundgesamtheit}}', 580, 54, ein='@Grundgesamtheit'),
            n('alle, über die die Aussage gelten soll', 660, 'blau', 40, ein='@hier'),
            bild([p for p in feld1()] + [txt(5.0, 4.2, 'alle BM-Lernenden der Schweiz', 1, 34, ein='@hier')], ein='@über')),
         sz('Stichprobe',
            'Alle zu befragen, ist kaum möglich. Darum wählst du einen Teil aus, an dem du wirklich misst: '
            'die Stichprobe. Hier sind es die zweiundzwanzig Lernenden einer Klasse. '
            'Ihre Anzahl heisst Stichprobenumfang, kurz n.',
            f(r'\fa{\text{Grundgesamtheit}}', 280, 50, ein=0.2),
            f(r'\fb{\text{Stichprobe}}', 390, 50, ein='@Stichprobe'),
            n('der Teil, an dem wirklich gemessen wird', 470, 'blau', 40, ein='@Stichprobe+0.8'),
            f(r'\text{Stichprobenumfang } \fb{n = 22}', 620, 50, ein='@Stichprobenumfang'),
            bild(feld1('@Teil', ('@Stichprobe', '@Stichprobe+1.6'))
                 + [kasten1(ein='@Stichprobe'), txt(4.8, 0.45, 'Stichprobe: eine Klasse', 2, 34, ein='@Hier')], ein=0.05)),
         sz('Merkmal',
            'Jede befragte Person ist ein Merkmalsträger. Gefragt wird nach einem Merkmal, hier der Lernzeit pro Woche. '
            'Der Wert, den eine Person angibt, heisst Ausprägung: Anna zum Beispiel lernt drei Stunden.',
            f(r'\text{Merkmalsträger: } \fb{\text{Anna}}', 290, 48, ein='@Merkmalsträger'),
            f(r'\text{Merkmal: Lernzeit pro Woche}', 400, 48, ein='@Gefragt'),
            f(r'\text{Ausprägung: } \fc{3\,\mathrm{h}}', 510, 48, ein='@Anna'),
            n('wer, was, welcher Wert', 640, 'blau', 40, ein='@drei'),
            bild([kasten1()] + [pkt(x, y, 2, True) for (x, y) in ZIEL1]
                 + [dict(art='kreis', m=list(ZIEL1[4]), r=0.36, farbe=2, fuellung=0, dicke=5, ein='@Merkmalsträger'),
                    linie(ZIEL1[4][0], ZIEL1[4][1] + 0.4, ZIEL1[4][0], 4.6, 2, 3, ein='@Merkmalsträger'),
                    txt(ZIEL1[4][0], 4.85, 'Anna', 2, 40, ein='@Merkmalsträger'),
                    txt(ZIEL1[4][0], 5.75, 'Lernzeit pro Woche', 5, 34, ein='@Gefragt'),
                    recht(ZIEL1[4][0] - 0.9, 6.45, ZIEL1[4][0] + 0.9, 7.45, 3, 0.1, 3, ein='@Anna'),
                    txt(ZIEL1[4][0], 6.78, '3 h', 3, 44, ein='@Anna'),
                    txt(4.8, 0.45, 'Stichprobe: n = 22', 2, 34)], ein=0.05)),
         sz('Je nach Frage',
            'Die Begriffe hängen von der Fragestellung ab. Interessiert dich nur diese eine Klasse, '
            'dann sind die zweiundzwanzig selbst die Grundgesamtheit. '
            'Befragst du davon bloss fünf, sind diese fünf die Stichprobe.',
            n('Andere Fragestellung:|«Wie lange lernt diese Klasse?»', 290, 'tinte', 42, ein='@Interessiert'),
            f(r'\fa{\text{Grundgesamtheit: } 22}', 470, 50, ein='@selbst'),
            f(r'\fb{\text{Stichprobe: } n = 5}', 580, 50, ein='@davon+0.6'),
            bild([kasten1(2, bewegung=[['@selbst', {}], ['@selbst+0.3', {'farbe': 1}]])]
                 + [pkt(x, y, 2, True, bewegung=([['@selbst', {}], ['@selbst+0.3', {'farbe': 1, 'fuellung': 0}]]
                                                + ([['@davon', {}], ['@davon+0.3', {'farbe': 2, 'fuellung': 1}]] if k in (2, 7, 11, 15, 20) else [])))
                    for k, (x, y) in enumerate(ZIEL1)]
                 + [txt(4.8, 3.6, 'Grundgesamtheit: diese Klasse', 1, 34, ein='@selbst'),
                    txt(4.8, 0.45, 'Stichprobe: fünf davon', 2, 34, ein='@davon+0.6')], ein=0.05)),
         MERKE('Zum Mitnehmen: Die Grundgesamtheit sind alle, über die du etwas aussagen willst. Die Stichprobe ist der Teil, '
               'an dem du misst, und n ist ihre Anzahl. Jede Person ist ein Merkmalsträger, gefragt wird nach einem Merkmal, '
               'und die Antwort ist eine Ausprägung.',
               'Grundgesamtheit: alle, über die die Aussage gilt|Stichprobe: der Teil, an dem gemessen wird|'
               '@n@: Anzahl der Merkmalsträger in der Stichprobe|Merkmalsträger, Merkmal, Ausprägung'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-stichprobe'
FK = feld(10, 6, 0.9, 0.9, 8.6, 0.7)                 # 60 Punkte für die Auflösungen
SK = sorted(zufall(8, 60, 11))


def aufl_feld(t_gg, t_st, text_gg, text_st, alle=False):
    """Auflösung: Grundgesamtheit blau beschriftet, die Stichprobe orange (bei alle=True bleibt alles blau)."""
    fig = []
    for i, (x, y) in enumerate(FK):
        if i in SK and not alle:
            fig.append(pkt(x, y, 1, ein=t_gg, bewegung=[[t_st, {}], [_plus(t_st, 0.4), {'farbe': 2, 'fuellung': 1}]]))
        else:
            fig.append(pkt(x, y, 1, ein=t_gg))
    fig.append(txt(5.0, 9.35, text_gg, 1, 34, ein=t_gg))
    if text_st:
        fig.append(txt(5.0, 3.9, text_st, 2, 34, ein=_plus(t_st, 0.4)))
    return fig


clip('kontrolle-stichprobe', 'Daten erheben: Kontrollfragen zu Grundgesamtheit und Stichprobe',
     'Fünf Fragen: Grundgesamtheit einer Gemeindeumfrage, Stichprobenumfang einer Schraubenkontrolle, Merkmal und '
     'Ausprägung, ein Team als Grundgesamtheit und n bei mehreren Merkmalen.',
     ['Grundgesamtheit', 'Stichprobe', 'Stichprobenumfang', 'Merkmal', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Aussage soll für alle fünftausendzweihundert Stimmberechtigten gelten: Sie sind die Grundgesamtheit. '
            'Die vierhundert Befragten sind die Stichprobe.',
            f(r'\fa{\text{Grundgesamtheit: } 5200 \text{ Stimmberechtigte}}', 280, 44, ein='@Aussage'),
            f(r'\fb{\text{Stichprobe: } 400 \text{ Befragte}}', 380, 44, ein='@Befragten'),
            bild(aufl_feld('@Aussage', '@Befragten', 'Grundgesamtheit: 5200', 'Stichprobe: 400'), ein=0.05)),
         sz('Frage 2',
            'Gemessen werden fünfzig Schrauben, also ist n gleich fünfzig. '
            'Die zweitausend Schrauben der Lieferung sind die Grundgesamtheit.',
            f(r'\fb{n = 50}', 280, 54, ein='@Gemessen'),
            f(r'\fa{\text{Grundgesamtheit: } 2000 \text{ Schrauben}}', 390, 44, ein='@Lieferung'),
            bild(aufl_feld(1.0, '@Gemessen', 'Lieferung: 2000 Schrauben', 'gemessen: 50'), ein=0.05)),
         sz('Frage 3',
            'Das Merkmal ist die Länge. Die einzelne Schraube ist der Merkmalsträger, '
            'und ein Messwert wie vierundzwanzig Komma acht Millimeter ist eine Ausprägung.',
            f(r'\text{Merkmal: Länge}', 270, 46, ein='@Länge'),
            f(r'\text{Merkmalsträger: } \fb{\text{eine Schraube}}', 365, 46, ein='@einzelne'),
            f(r'\text{Ausprägung: } \fc{24.8\,\mathrm{mm}}', 460, 46, ein='@Messwert'),
            bild([recht(2.2, 5.3, 7.6, 5.9, 2, 0.25, 3, ein=1.0), recht(1.4, 5.0, 2.2, 6.2, 2, 0.25, 3, ein=1.0),
                  txt(4.9, 6.6, 'Merkmalsträger', 2, 36, ein='@einzelne'),
                  linie(1.4, 4.4, 7.6, 4.4, 5, 3, ein='@Länge'), linie(1.4, 4.2, 1.4, 4.6, 5, 3, ein='@Länge'),
                  linie(7.6, 4.2, 7.6, 4.6, 5, 3, ein='@Länge'), txt(4.5, 3.6, 'Länge', 5, 36, ein='@Länge'),
                  txt(4.5, 2.6, '24.8 mm', 3, 44, ein='@Messwert')], ein=0.05)),
         sz('Frage 4',
            'Die Aussage soll bloss für dieses Team gelten, und alle achtzehn werden gemessen. '
            'Sie sind die Grundgesamtheit. Eine Erhebung, die niemanden auslässt, heisst Vollerhebung.',
            n('Niemand fehlt: Alle werden gemessen.', 290, 'blau', 40, ein='@alle'),
            f(r'\fa{\text{Grundgesamtheit: } 18 \text{ Spielerinnen}}', 390, 42, ein='@Sie'),
            n('Vollerhebung: Niemand wird ausgelassen.', 500, 'blau', 40, ein='@Vollerhebung'),
            bild([pkt(1.6 + 1.2 * (k % 6), 6.6 - 1.2 * (k // 6), 1, ein='@Aussage',
                      bewegung=[['@alle', {}], ['@alle+0.4', {'fuellung': 1}]]) for k in range(18)]
                 + [txt(4.6, 7.7, 'das Team', 1, 36, ein='@Aussage'),
                    txt(4.6, 3.0, 'Grundgesamtheit', 1, 40, ein='@Sie')], ein=0.05)),
         sz('Frage 5',
            'Der Stichprobenumfang zählt die befragten Personen, nicht ihre Antworten. '
            'Fünfunddreissig Personen heisst n gleich fünfunddreissig, auch wenn jede zu vier Merkmalen antwortet.',
            f(r'\fb{n = 35}', 280, 54, ein='@heisst'),
            n('35 Merkmalsträger, 4 Merkmale', 390, 'blau', 40, ein='@auch'),
            bild([pkt(1.0 + 1.3 * (k % 7), 8.2 - 0.9 * (k // 7), 2, True, ein='@Personen') for k in range(35)]
                 + [txt(4.9, 9.1, '35 Personen', 2, 36, ein='@Personen'),
                    txt(4.9, 3.2, 'je 4 Merkmale: Alter, Wohnort,', 5, 32, ein='@auch'),
                    txt(4.9, 2.55, 'Schulweg, Verkehrsmittel', 5, 32, ein='@auch')], ein=0.05)),
     ], [
         wahl('Frage 1', 'Eine Gemeinde möchte wissen, wie zufrieden ihre 5200 Stimmberechtigten mit dem Busangebot sind. '
              '400 von ihnen werden befragt. Was ist die Grundgesamtheit?',
              ['die 400 Befragten', 'die 5200 Stimmberechtigten', 'alle Buslinien der Gemeinde'], 1,
              {0: 'Die 400 sind der Teil, an dem gemessen wird. Über wen soll die Aussage gelten?',
               2: 'Befragt werden Personen, nicht Buslinien. Über wen soll die Aussage gelten?'},
              'Eine Gemeinde möchte wissen, wie zufrieden ihre fünftausendzweihundert Stimmberechtigten mit dem Busangebot sind. '
              'Vierhundert von ihnen werden befragt. Was ist die Grundgesamtheit?',
              {0: 'Die vierhundert sind der Teil, an dem gemessen wird. Über wen soll die Aussage gelten?',
               2: 'Befragt werden Personen, nicht Buslinien. Über wen soll die Aussage gelten?'}),
         wahl('Frage 2', 'Aus einer Lieferung von 2000 Schrauben werden 50 herausgegriffen und nachgemessen. '
              'Wie gross ist der Stichprobenumfang n?',
              ['n = 2000', 'n = 40', 'n = 50'], 2,
              {0: '2000 Schrauben sind die ganze Lieferung. Wie viele werden wirklich gemessen?',
               1: '2000 : 50 = 40 sagt, dass im Schnitt eine von vierzig gemessen wird. Gefragt ist die Anzahl der gemessenen.'},
              'Aus einer Lieferung von zweitausend Schrauben werden fünfzig herausgegriffen und nachgemessen. '
              'Wie gross ist der Stichprobenumfang n?',
              {0: 'Zweitausend Schrauben sind die ganze Lieferung. Wie viele werden wirklich gemessen?',
               1: 'Zweitausend durch fünfzig gleich vierzig sagt, dass im Schnitt eine von vierzig gemessen wird. Gefragt ist die Anzahl der gemessenen.'}),
         wahl('Frage 3', 'Bei jeder der 50 Schrauben wird die Länge in Millimetern gemessen. Was ist hier das Merkmal?',
              ['die Länge', 'die einzelne Schraube', '24.8 mm'], 0,
              {1: 'Die Schraube trägt das Merkmal: Sie ist der Merkmalsträger. Was wird an ihr gemessen?',
               2: '24.8 mm ist ein einzelner Messwert. Wie heisst die Eigenschaft, die gemessen wird?'},
              'Bei jeder der fünfzig Schrauben wird die Länge in Millimetern gemessen. Was ist hier das Merkmal?',
              {1: 'Die Schraube trägt das Merkmal: Sie ist der Merkmalsträger. Was wird an ihr gemessen?',
               2: 'Vierundzwanzig Komma acht Millimeter ist ein einzelner Messwert. Wie heisst die Eigenschaft, die gemessen wird?'}),
         wahl('Frage 4', 'Ein Trainer wertet die Sprintzeiten aller 18 Spielerinnen seines Teams aus. '
              'Er will nur etwas über dieses Team wissen. Was sind die 18 Spielerinnen?',
              ['eine Stichprobe', 'das Merkmal', 'die Grundgesamtheit'], 2,
              {0: 'Eine Stichprobe ist eine Auswahl aus der Grundgesamtheit. Wird hier jemand ausgelassen?',
               1: 'Das Merkmal ist die Sprintzeit. Was sind die Spielerinnen?'},
              'Ein Trainer wertet die Sprintzeiten aller achtzehn Spielerinnen seines Teams aus. '
              'Er will nur etwas über dieses Team wissen. Was sind die achtzehn Spielerinnen?',
              {0: 'Eine Stichprobe ist eine Auswahl aus der Grundgesamtheit. Wird hier jemand ausgelassen?',
               1: 'Das Merkmal ist die Sprintzeit. Was sind die Spielerinnen?'}),
         wahl('Frage 5', 'In einer Umfrage beantworten 35 Personen je 4 Fragen: zu Alter, Wohnort, Schulweg und Verkehrsmittel. '
              'Wie gross ist der Stichprobenumfang?',
              ['n = 4', 'n = 35', 'n = 140'], 1,
              {0: 'Vier ist die Anzahl der Merkmale. Was zählt der Stichprobenumfang?',
               2: '35 · 4 = 140 ist die Anzahl der Antworten. Was zählt der Stichprobenumfang?'},
              'In einer Umfrage beantworten fünfunddreissig Personen je vier Fragen: zu Alter, Wohnort, Schulweg und Verkehrsmittel. '
              'Wie gross ist der Stichprobenumfang?',
              {0: 'Vier ist die Anzahl der Merkmale. Was zählt der Stichprobenumfang?',
               2: 'Fünfunddreissig mal vier gleich hundertvierzig ist die Anzahl der Antworten. Was zählt der Stichprobenumfang?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Die ersten zehn Antworten der Klassenumfrage der Themenseite (Urliste 3, 5, 2, 4, 6, 3, 0, 7, 4, 5, …).
CLIP = 'rangliste'
U2 = [3, 5, 2, 4, 6, 3, 0, 7, 4, 5]
ORD2 = sorted(range(len(U2)), key=lambda i: (U2[i], i))        # stabile Ordnung: Index in der Urliste je Rang
R2 = [U2[i] for i in ORD2]
assert R2 == [0, 2, 3, 3, 4, 4, 5, 5, 6, 7] and R2.index(6) + 1 == 9
YU, YR, YN = 8.0, 5.0, 3.95                                     # Zeilen: Urliste, Rangliste, Rangnummern


def kx(i, anzahl=10):
    """x der i-ten Karte, die Reihe mittig im Bild."""
    return round(5.0 + (i - (anzahl - 1) / 2) * 0.96, 3)


def zs(v):
    return ('%g' % v).replace('-', '−')


def urliste(werte, ein=None, y=YU, gegeben=False, farbe=5):
    fig = []
    for i, v in enumerate(werte):
        kw = {}
        if ein is not None:
            kw['ein'] = ein[i] if isinstance(ein, list) else ein
        if gegeben:
            kw['gegeben'] = True
        fig += karte(kx(i, len(werte)), y, zs(v), farbe, **kw)
    return fig


def rangliste(werte, y=YR, farbe=5, **kw):
    r = sorted(werte)
    fig = []
    for i, v in enumerate(r):
        fig += karte(kx(i, len(r)), y, zs(v), farbe, **kw)
    return fig


def sortieren(werte, t0, dt=0.11, dauer_=1.3, y0=YU, y1=YR, farbe=5):
    """Kopien der Urliste-Karten fahren an ihren Platz in der Rangliste (gestaffelt in der Reihenfolge der Ränge)."""
    ordnung = sorted(range(len(werte)), key=lambda i: (werte[i], i))
    fig = []
    for rang, i in enumerate(ordnung):
        a = _plus(t0, round(rang * dt, 2))
        fig += karte(kx(i, len(werte)), y0, zs(werte[i]), farbe, nach=(a, _plus(a, dauer_), kx(rang, len(werte)), y1), ein=t0)
    return fig


def raenge(anzahl, ein, y=YN, farbe=2, g=30):
    return [txt(kx(i, anzahl), y, str(i + 1), farbe, g, ein=ein) for i in range(anzahl)]


def rahmen(i0, i1, y, anzahl, farbe, ein, aus=None, h=0.52):
    d = recht(kx(i0, anzahl) - 0.5, y - h, kx(i1, anzahl) + 0.5, y + h, farbe, 0, 6, ein=ein)
    if aus is not None:
        d['aus'] = aus
    return d


clip('rangliste', 'Daten erheben: von der Urliste zur Rangliste',
     'Zehn Antworten der Klassenumfrage als Urliste, ihr Stichprobenumfang n, das Ordnen zur Rangliste und der Rang '
     'als Position darin — samt gleicher Werte mit verschiedenen Rängen und dem Unterschied zwischen Rang und Wert.',
     ['Urliste', 'Rangliste', 'Rang', 'Stichprobenumfang'], [
         sz('Urliste',
            'Die ersten zehn Antworten der Klassenumfrage, in der Reihenfolge, in der sie eingegangen sind: '
            'drei, fünf, zwei, vier, sechs, drei, null, sieben, vier, fünf. Das ist die Urliste. '
            'Sie hat zehn Werte, also ist n gleich zehn.',
            titel('Urliste', 270, 80),
            n('Lernzeit pro Woche in Stunden,|so notiert, wie geantwortet wurde', 400, 'tinte', 42, ein=0.6),
            f(r'n = 10', 580, 56, ein='@also'),
            bild(urliste(U2, ['@drei', '@fünf', '@zwei', '@vier', '@sechs', '@drei#2', '@null', '@sieben', '@vier#2', '@fünf#2'])
                 + [txt(kx(0) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start', ein='@Urliste')], ein=0.05)),
         sz('Ordnen',
            'Jetzt ordnest du die Werte der Grösse nach, vom kleinsten zum grössten. '
            'Jeder Wert wandert an seinen Platz. So entsteht die Rangliste.',
            f(r'\text{ordnen: vom kleinsten zum grössten}', 300, 44, ein='@ordnest'),
            n('Urliste: Reihenfolge der Erhebung|Rangliste: Reihenfolge der Grösse', 440, 'blau', 42, ein='@entsteht'),
            bild(urliste(U2) + [txt(kx(0) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start')]
                 + sortieren(U2, '@wandert')
                 + [txt(kx(0) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start', ein='@entsteht')], ein=0.05)),
         sz('Rang',
            'Der Rang eines Werts ist seine Position in der Rangliste. Der kleinste Wert hat Rang eins, '
            'der grösste Rang n, hier zehn. Der Wert sechs steht an neunter Stelle: Er hat Rang neun.',
            f(r'\text{Rang} = \text{Position in der Rangliste}', 290, 44, ein='@Position'),
            f(r'\text{kleinster Wert: Rang } \fb{1}', 400, 44, ein='@kleinste'),
            f(r'\text{grösster Wert: Rang } \fb{n}', 490, 44, ein='@grösste'),
            f(r'\text{Wert } \fa{6} \;\longrightarrow\; \text{Rang } \fb{9}', 620, 48, ein='@Er'),
            bild(urliste(U2) + [txt(kx(0) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start')]
                 + rangliste(U2) + [txt(kx(0) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start')]
                 + raenge(10, '@Position') + [txt(kx(0) - 0.42, YN - 0.75, 'Rang', 2, 32, 'start', ein='@Position')]
                 + [rahmen(0, 0, YR, 10, 1, '@kleinste', '@grösste'), rahmen(9, 9, YR, 10, 1, '@grösste', '@steht'),
                    rahmen(8, 8, YR, 10, 1, '@steht'),
                    dict(art='kreis', m=[kx(8), YN + 0.11], r=0.3, farbe=2, fuellung=0, dicke=4, ein='@Er')], ein=0.05)),
         sz('Gleiche Werte',
            'Die Drei kommt zweimal vor. In diesem Lehrmittel gilt die Vereinbarung: Jede der beiden Dreien bekommt '
            'einen eigenen Rang, nämlich drei und vier. So bleibt der Rang die Position in der Rangliste. '
            'Und Vorsicht: Der Rang ist eine Platznummer, nicht der Wert selbst. Der Wert null hat Rang eins.',
            f(r'\fa{3;\ 3} \;\longrightarrow\; \text{Rang } \fb{3} \text{ und Rang } \fb{4}', 290, 46, ein='@nämlich'),
            n('Vereinbarung: gleiche Werte, je ein eigener Rang', 390, 'blau', 40, ein='@bleibt'),
            f(r'\text{Wert } \fa{0} \;\longrightarrow\; \text{Rang } \fb{1}', 540, 46, ein='@Wert#2'),
            n('Rang = Platznummer, nicht der Wert', 640, 'rot', 42, ein='@Platznummer'),
            bild(urliste(U2) + [txt(kx(0) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start')]
                 + rangliste(U2) + [txt(kx(0) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start')]
                 + raenge(10, 0.05) + [txt(kx(0) - 0.42, YN - 0.75, 'Rang', 2, 32, 'start')]
                 + [rahmen(2, 3, YR, 10, 1, '@zweimal', '@Vorsicht'), rahmen(2, 3, YN + 0.11, 10, 2, '@nämlich', '@Vorsicht', 0.38),
                    rahmen(0, 0, YR, 10, 1, '@Wert#2'), rahmen(0, 0, YN + 0.11, 10, 2, '@Wert#2', None, 0.38)], ein=0.05)),
         MERKE('Zum Mitnehmen: Die Urliste hält die Werte in der Reihenfolge der Erhebung fest, und n zählt alle Werte, '
               'auch die doppelten. Geordnet ergibt sie die Rangliste. Der Rang ist die Position darin, '
               'von eins für den kleinsten bis n für den grössten Wert.',
               'Urliste: Werte in der Reihenfolge der Erhebung|@n@: Anzahl aller Werte, doppelte zählen mit|'
               'Rangliste: der Grösse nach geordnet|Rang: Position in der Rangliste, @1@ bis @n@'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-rangliste'
UA = [12, 7, 9, 15, 7, 10]                 # Liste A (Fragen 1–3)
UB = [11.8, 12.4, 11.5, 13.0, 12.1]        # Liste B: Sprintzeiten in s (Fragen 4–5)
assert sorted(UA) == [7, 7, 9, 10, 12, 15] and sorted(UA).index(10) + 1 == 4 and UA.index(10) + 1 == 6
assert sorted(UB)[-1] == 13.0 and UB[4] == 12.1 and min(UB) == 11.5 and 11.2 < min(UB)
ZB = lambda v: '%.1f' % v


def urlisteB(**kw):
    fig = []
    for i, v in enumerate(UB):
        fig += karte(round(5.0 + (i - 2) * 1.5, 2), YU, ZB(v), 5, 34, KB=0.6, **kw)
    return fig


def kxB(i, anzahl=5):
    return round(5.0 + (i - (anzahl - 1) / 2) * 1.5, 2)


clip('kontrolle-rangliste', 'Daten erheben: Kontrollfragen zu Urliste und Rang',
     'Fünf Fragen an zwei neuen Urlisten: Stichprobenumfang mit doppeltem Wert, Rang eines Werts, Ränge gleicher Werte, '
     'der Wert zum höchsten Rang und was ein neuer kleinster Wert verändert.',
     ['Urliste', 'Rangliste', 'Rang', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Urliste hat sechs Werte. Die doppelte Sieben zählt zweimal mit: n gleich sechs.',
            f(r'n = \fc{6}', 290, 56, ein='@Urliste'),
            n('Gezählt wird jede Karte,|auch die doppelte 7.', 400, 'blau', 42, ein='@doppelte'),
            bild(urliste(UA, gegeben=True) + [txt(kx(0, 6) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start', gegeben=True)]
                 + [txt(kx(i, 6), YU - 1.0, str(i + 1), 3, 30, ein=round(1.0 + 0.25 * i, 2)) for i in range(6)], ein=0.05)),
         sz('Frage 2',
            'Geordnet: sieben, sieben, neun, zehn, zwölf, fünfzehn. Die Zehn steht an vierter Stelle, sie hat Rang vier.',
            f(r'\text{Wert } \fa{10} \;\longrightarrow\; \text{Rang } \fb{4}', 290, 50, ein='@sie'),
            bild(urliste(UA, gegeben=True) + [txt(kx(0, 6) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start', gegeben=True)]
                 + sortieren(UA, 1.0, 0.15, 1.2)
                 + [txt(kx(0, 6) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start', ein=1.0)]
                 + raenge(6, '@steht') + [rahmen(3, 3, YR, 6, 1, '@steht')], ein=0.05)),
         sz('Frage 3',
            'Die beiden Siebenen sind die kleinsten Werte. Sie belegen die ersten zwei Plätze der Rangliste: '
            'Rang eins und Rang zwei.',
            f(r'\fa{7;\ 7} \;\longrightarrow\; \text{Rang } \fb{1} \text{ und Rang } \fb{2}', 290, 46, ein='@Rang#2'),
            n('gleiche Werte, je ein eigener Rang', 400, 'blau', 42, ein='@Rang#3+0.4'),
            bild(urliste(UA, gegeben=True) + [txt(kx(0, 6) - 0.42, YU + 0.75, 'Urliste', 5, 34, 'start', gegeben=True)]
                 + sortieren(UA, 1.0, 0.15, 1.2)
                 + [txt(kx(0, 6) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start', ein=1.0)]
                 + raenge(6, '@belegen') + [rahmen(0, 1, YR, 6, 1, '@belegen')], ein=0.05)),
         sz('Frage 4',
            'Bei fünf Werten ist Rang fünf der höchste Rang. Ihn hat der grösste Wert: dreizehn Komma null.',
            f(r'\text{Rang } \fb{5} \;\longrightarrow\; \text{Wert } \fa{13.0}', 290, 50, ein='@dreizehn'),
            bild(urlisteB(gegeben=True) + [txt(kxB(0) - 0.42, YU + 0.75, 'Urliste (Zeiten in s)', 5, 34, 'start', gegeben=True)]
                 + sum([karte(kxB(i), YU, ZB(UB[i]), 5, 34, KB=0.6, ein=1.0, nach=(round(1.0 + 0.15 * r_, 2), round(2.2 + 0.15 * r_, 2), kxB(r_), YR))
                        for r_, i in enumerate(sorted(range(5), key=lambda i: UB[i]))], [])
                 + [txt(kxB(0) - 0.42, YR + 0.75, 'Rangliste', 5, 34, 'start', ein=1.0)]
                 + [txt(kxB(i), YN, str(i + 1), 2, 30, ein='@höchste') for i in range(5)]
                 + [recht(kxB(4) - 0.68, YR - 0.52, kxB(4) + 0.68, YR + 0.52, 1, 0, 6, ein='@Ihn')], ein=0.05)),
         sz('Frage 5',
            'Elf Komma zwei ist kleiner als alle bisherigen Werte und bekommt Rang eins. '
            'Alle anderen rücken einen Platz nach hinten, und n ist jetzt sechs.',
            f(r'\fa{11.2} \;\longrightarrow\; \text{Rang } \fb{1}', 290, 50, ein='@bekommt'),
            f(r'n = \fc{6}', 400, 50, ein='@jetzt'),
            # gegeben: die Rangliste der fünf Zeiten; nach der Antwort rückt sie nach rechts, 11.2 kommt vorn dazu
            bild(sum([karte(kxB(r_), YU, ZB(v), 5, 34, KB=0.56, gegeben=True,
                            nach=('@anderen', '@anderen+1.2', round(5.0 + (r_ + 1 - 2.5) * 1.3, 2), YU))
                      for r_, v in enumerate(sorted(UB))], [])
                 + [txt(kxB(0) - 0.42, YU + 0.75, 'Rangliste (Zeiten in s)', 5, 34, 'start', gegeben=True)]
                 + karte(round(5.0 - 2.5 * 1.3, 2), YU - 2.2, '11.2', 1, 34, KB=0.56, ein='@Elf',
                         nach=('@anderen+1.2', '@anderen+2.2', round(5.0 - 2.5 * 1.3, 2), YU))
                 + [txt(round(5.0 + (i - 2.5) * 1.3, 2), YU - 1.1, str(i + 1), 2, 30, ein='@jetzt') for i in range(6)], ein=0.05)),
     ], [
         wahl('Frage 1', 'Im Bild steht eine Urliste. Wie gross ist der Stichprobenumfang n?',
              ['n = 5', 'n = 6', 'n = 15'], 1,
              {0: 'Die 7 steht zweimal da, und beide zählen. Zähl alle Karten.',
               2: '15 ist der grösste Wert. Gefragt ist die Anzahl der Werte.'},
              'Im Bild steht eine Urliste. Wie gross ist der Stichprobenumfang n?',
              {0: 'Die Sieben steht zweimal da, und beide zählen. Zähl alle Karten.',
               2: 'Fünfzehn ist der grösste Wert. Gefragt ist die Anzahl der Werte.'}),
         wahl('Frage 2', 'Dieselbe Urliste: Welchen Rang hat der Wert 10?',
              ['Rang 6', 'Rang 3', 'Rang 4'], 2,
              {0: 'Sechs ist sein Platz in der Urliste. Der Rang zählt in der Rangliste.',
               1: 'Die 7 kommt zweimal vor und belegt zwei Ränge. Zähl nochmals.'},
              'Dieselbe Urliste: Welchen Rang hat der Wert zehn?',
              {0: 'Sechs ist sein Platz in der Urliste. Der Rang zählt in der Rangliste.',
               1: 'Die Sieben kommt zweimal vor und belegt zwei Ränge. Zähl nochmals.'}),
         wahl('Frage 3', 'Und welche Ränge haben die beiden Siebenen?',
              ['Rang 1 und Rang 2', 'beide Rang 1', 'Rang 2 und Rang 5'], 0,
              {1: 'Gleiche Werte bekommen hier verschiedene Ränge. Wie viele Plätze belegen zwei Karten?',
               2: 'Zwei und fünf sind ihre Plätze in der Urliste. Ordne zuerst.'},
              'Und welche Ränge haben die beiden Siebenen?',
              {1: 'Gleiche Werte bekommen hier verschiedene Ränge. Wie viele Plätze belegen zwei Karten?',
               2: 'Zwei und fünf sind ihre Plätze in der Urliste. Ordne zuerst.'}),
         wahl('Frage 4', 'Fünf Sprintzeiten in Sekunden als Urliste. Welcher Wert hat Rang 5?',
              ['11.5', '12.1', '13.0'], 2,
              {0: '11.5 ist der kleinste Wert, er hat Rang 1. An welchem Ende der Rangliste steht der höchste Rang?',
               1: '12.1 steht in der Urliste an fünfter Stelle. Der Rang zählt in der Rangliste.'},
              'Fünf Sprintzeiten in Sekunden als Urliste. Welcher Wert hat Rang fünf?',
              {0: 'Elf Komma fünf ist der kleinste Wert, er hat Rang eins. An welchem Ende der Rangliste steht der höchste Rang?',
               1: 'Zwölf Komma eins steht in der Urliste an fünfter Stelle. Der Rang zählt in der Rangliste.'}),
         wahl('Frage 5', 'Jetzt siehst du die Rangliste der fünf Zeiten. Eine sechste Zeit kommt dazu: 11.2 s. Was ändert sich?',
              ['Nur n ändert sich.', 'n und alle bisherigen Ränge ändern sich.', 'Nur n und der Rang von 11.5 ändern sich.'], 1,
              {0: 'n ändert sich, das stimmt. Wo landet 11.2 in der Rangliste, und was heisst das für die anderen?',
               2: '11.5 verliert Rang 1, das stimmt. Was ist mit den Werten dahinter?'},
              'Jetzt siehst du die Rangliste der fünf Zeiten. Eine sechste Zeit kommt dazu: elf Komma zwei Sekunden. Was ändert sich?',
              {0: 'n ändert sich, das stimmt. Wo landet elf Komma zwei in der Rangliste, und was heisst das für die anderen?',
               2: 'Elf Komma fünf verliert Rang eins, das stimmt. Was ist mit den Werten dahinter?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# Tabelle der Themenseite (Anna 3, Ben 5, Clara 2, Dario 4), um zwei Zeilen verlängert.
CLIP = 'tabelle'
T3 = [('Anna', 3), ('Ben', 5), ('Clara', 2), ('Dario', 4), ('Elif', 6), ('Fabio', 3)]
W3 = [w for _, w in T3]
assert len(W3) == 6 and min(W3) == 2 and sorted(W3)[4] == 5
W3b = [3, 5, 7, 4, 6, 3]                                  # Clara korrigiert: 2 → 7
assert min(W3b) == 3 and sorted(W3b)[4] == 6
ZH = 0.85                                                 # Zeilenhöhe
XA0, XB0, XB1 = 0.75, 2.95, 5.15                             # Spaltengrenzen A | B
XF = 7.65                                                 # Mitte des Formelfelds rechts


def zy(z):
    """Mitte der Tabellenzeile z (1 = Kopfzeile)."""
    return round(8.5 - (z - 1) * ZH, 3)


def tabelle(zeilen, kopf=('Name', 'Lernzeit [h]'), gegeben=False, bis=None, nur_b=False):
    """Tabellenblatt: Spaltenbuchstaben, Zeilennummern, Gitter und Inhalte. zeilen = [(Text A, Text B), …] ab Zeile 2."""
    kw = {'gegeben': True} if gegeben else {}
    nz = (bis or len(zeilen) + 1)
    fig = [txt((XA0 + XB0) / 2, zy(0) - 0.12, 'A', 5, 28, **kw), txt((XB0 + XB1) / 2, zy(0) - 0.12, 'B', 5, 28, **kw)]
    for z in range(1, nz + 1):
        fig.append(txt(0.35, zy(z) - 0.12, str(z), 5, 28, **kw))
        fig.append(recht(XA0, zy(z) - ZH / 2, XB0, zy(z) + ZH / 2, 5, 0, 2, **kw))
        fig.append(recht(XB0, zy(z) - ZH / 2, XB1, zy(z) + ZH / 2, 5, 0, 2, **kw))
    fig.append(txt(XA0 + 0.2, zy(1) - 0.12, kopf[0], 5, 28, 'start', **kw))
    fig.append(txt((XB0 + XB1) / 2, zy(1) - 0.12, kopf[1], 5, 27, **kw))
    for i, (a, b) in enumerate(zeilen):
        if a:
            fig.append(txt(XA0 + 0.2, zy(i + 2) - 0.13, a, 5, 32, 'start', **kw))
        if b is not None:
            fig.append(b if isinstance(b, dict) else txt((XB0 + XB1) / 2, zy(i + 2) - 0.13, str(b), 5, 32, **kw))
    return fig


def bereich(z0, z1, farbe=1, **kw):
    """Rahmen um B<z0>:B<z1>."""
    return recht(XB0, zy(z1) - ZH / 2, XB1, zy(z0) + ZH / 2, farbe, 0.12, 6, **kw)


def formel_feld(y, text, ergebnis, ein, ein_erg, farbe=3, aus=None, g=30):
    """Rechts neben der Tabelle: die Formel als Text, darunter die Zelle mit dem, was sie anzeigt."""
    a = [txt(XF, y, text, 5, g, ein=ein), recht(XF - 0.9, y - 1.25, XF + 0.9, y - 0.35, farbe, 0.1, 3, ein=ein_erg),
         txt(XF, y - 0.95, ergebnis, farbe, 38, ein=ein_erg)]
    if aus is not None:
        for q in a:
            q['aus'] = aus
    return a


ZEILEN3 = [(nm, w) for nm, w in T3]

clip('tabelle', 'Daten erheben: die Urliste in der Tabellenkalkulation',
     'Wie eine Urliste in die Tabellenkalkulation kommt: Spalte gleich Merkmal, Zeile gleich Person, der Bereich B2:B7 '
     'und die Formeln ANZAHL, MIN und KKLEINSTE — und was geschieht, wenn ein Wert korrigiert wird oder eine Zeile dazukommt.',
     ['Tabellenkalkulation', 'ANZAHL', 'MIN', 'KKLEINSTE', 'Zellbereich'], [
         sz('Aufbau',
            'Eine Urliste gehört in eine Tabelle. Jede Spalte steht für ein Merkmal, jede Zeile für eine Person. '
            'In Zelle B zwei steht Annas Lernzeit. Alle sechs Werte zusammen bilden den Bereich B zwei bis B sieben.',
            titel('In der Tabelle', 260, 76),
            n('Spalte = Merkmal|Zeile = Merkmalsträger', 380, 'blau', 44, ein='@Spalte'),
            f(r'\text{Zelle } \fa{\text{B2}}: \text{ Annas Lernzeit}', 560, 44, ein='@Zelle'),
            f(r'\text{Bereich } \fa{\text{B2:B7}}', 660, 48, ein='@Bereich'),
            bild(tabelle(ZEILEN3) + [bereich(2, 2, 1, ein='@Zelle', aus='@Alle'), bereich(2, 7, 1, ein='@Bereich')], ein='@Tabelle')),
         sz('Anzahl',
            'Eine Formel beginnt mit einem Gleichheitszeichen. Die Formel Anzahl zählt, wie viele Zahlen im Bereich stehen. '
            'Hier liefert sie sechs. Das ist der Stichprobenumfang n.',
            n('Jede Formel beginnt mit «=».', 280, 'blau', 42, ein='@Gleichheitszeichen'),
            f(r'\text{=ANZAHL(}\fa{\text{B2:B7}}\text{)}', 380, 48, ein='@Anzahl'),
            f(r'\longrightarrow\; \fc{6}', 475, 52, ein='@liefert'),
            n('zählt die Zahlen im Bereich:|der Stichprobenumfang @n@', 600, 'blau', 42, ein='@Stichprobenumfang'),
            bild(tabelle(ZEILEN3) + [bereich(2, 7, 1)]
                 + formel_feld(7.0, '=ANZAHL(B2:B7)', '6', '@Anzahl', '@liefert'), ein=0.05)),
         sz('Min und K-kleinste',
            'Die Formel Min liefert den kleinsten Wert im Bereich, hier zwei. '
            'Die Formel K kleinste liefert den Wert mit einem bestimmten Rang. '
            'Mit k gleich fünf bekommst du den Wert mit Rang fünf, und das ist die Fünf.',
            f(r'\text{=MIN(}\fa{\text{B2:B7}}\text{)} \;\longrightarrow\; \fc{2}', 280, 44, ein='@hier'),
            f(r'\text{=KKLEINSTE(}\fa{\text{B2:B7}}\text{; }\fb{5}\text{)}', 400, 44, ein='@Mit#2'),
            n('Rangliste: 2; 3; 3; 4; 5; 6', 495, 'blau', 42, ein='@Rang#2'),
            f(r'\longrightarrow\; \fc{5}', 590, 50, ein='@das'),
            bild(tabelle(ZEILEN3) + [bereich(2, 7, 1)]
                 + formel_feld(8.0, '=MIN(B2:B7)', '2', 0.4, '@hier')
                 + formel_feld(5.0, '=KKLEINSTE(B2:B7; 5)', '5', '@Mit#2', '@das'), ein=0.05)),
         sz('Rechnet neu',
            'Der grosse Vorteil: Änderst du einen Wert, rechnen alle Formeln sofort neu. '
            'Clara korrigiert ihre Angabe von zwei auf sieben. Jetzt liefert Min drei, und K kleinste mit k gleich fünf liefert sechs.',
            n('Wert ändern: Formeln rechnen neu', 280, 'blau', 44, ein='@rechnen'),
            f(r'\text{Clara: } 2 \;\to\; \fa{7}', 390, 48, ein='@sieben'),
            f(r'\text{=MIN(…)} \;\longrightarrow\; \fc{3}', 500, 44, ein='@Jetzt'),
            f(r'\text{=KKLEINSTE(…; }\fb{5}\text{)} \;\longrightarrow\; \fc{6}', 600, 44, ein='@kleinste+0.4'),
            bild(tabelle([(nm, (None if nm == 'Clara' else w)) for nm, w in T3]) + [bereich(2, 7, 1)]
                 + [txt((XB0 + XB1) / 2, zy(4) - 0.13, '2', 5, 32, aus='@sieben'),
                    txt((XB0 + XB1) / 2, zy(4) - 0.13, '7', 1, 32, ein='@sieben')]
                 + formel_feld(8.0, '=MIN(B2:B7)', '2', 0.05, 0.05, aus='@Jetzt')
                 + formel_feld(8.0, '=MIN(B2:B7)', '3', '@Jetzt', '@Jetzt')
                 + formel_feld(5.0, '=KKLEINSTE(B2:B7; 5)', '5', 0.05, 0.05, aus='@kleinste+0.4')
                 + formel_feld(5.0, '=KKLEINSTE(B2:B7; 5)', '6', '@kleinste+0.4', '@kleinste+0.4'), ein=0.05)),
         sz('Bereich prüfen',
            'Aber Achtung: Kommt eine Zeile dazu, hier Gina mit einer Stunde, liegt sie ausserhalb des Bereichs. '
            'Die Formel zählt weiterhin sechs. Erst wenn du den Bereich bis B acht erweiterst, liefert sie sieben.',
            n('Neue Zeile 8: ausserhalb von B2:B7', 280, 'rot', 42, ein='@ausserhalb'),
            f(r'\text{=ANZAHL(}\fa{\text{B2:B7}}\text{)} \;\longrightarrow\; \fd{6}', 390, 44, ein='@weiterhin'),
            f(r'\text{=ANZAHL(}\fa{\text{B2:B8}}\text{)} \;\longrightarrow\; \fc{7}', 500, 44, ein='@erweiterst'),
            n('Immer prüfen: Deckt der Bereich|alle Daten ab?', 620, 'blau', 42, ein='@liefert'),
            bild(tabelle([(nm, (7 if nm == 'Clara' else w)) for nm, w in T3] + [(None, None)])
                 + [txt(XA0 + 0.2, zy(8) - 0.13, 'Gina', 5, 32, 'start', ein='@Gina'),
                    txt((XB0 + XB1) / 2, zy(8) - 0.13, '1', 5, 32, ein='@Gina'),
                    bereich(2, 7, 1, aus='@erweiterst'), bereich(2, 8, 1, ein='@erweiterst')]
                 + formel_feld(7.0, '=ANZAHL(B2:B7)', '6', 0.05, 0.05, aus='@weiterhin')
                 + formel_feld(7.0, '=ANZAHL(B2:B7)', '6', '@weiterhin', '@weiterhin', farbe=4, aus='@erweiterst')
                 + formel_feld(7.0, '=ANZAHL(B2:B8)', '7', '@erweiterst', '@erweiterst+0.6'), ein=0.05)),
         MERKE('Zum Mitnehmen: In der Tabelle steht jede Spalte für ein Merkmal und jede Zeile für eine Person. '
               'Anzahl liefert n, Min den kleinsten Wert und K kleinste den Wert mit Rang k. '
               'Formeln rechnen von selbst neu, aber nur über den Bereich, den du angibst.',
               'Spalte = Merkmal, Zeile = Merkmalsträger|ANZAHL: @n@ · MIN: kleinster Wert|'
               'KKLEINSTE(Bereich; @k@): Wert mit Rang @k@|Der Bereich muss alle Daten abdecken.'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-tabelle'
WK = [8, 5, 3, 9, 3]                       # B2:B6, Merkmal «Anzahl Bücher»
assert len(WK) == 5 and sorted(WK) == [3, 3, 5, 8, 9] and sorted(WK)[2] == 5 and sorted(set(WK))[2] == 8
assert min(WK) == 3 and min(WK + [1]) == 1 and sorted(WK)[4] == 9 and min([8, 2, 3, 9, 3]) == 2
ZK = [('', w) for w in WK]
KOPFK = ('Name', 'Bücher')
NK = ['Lia', 'Max', 'Noa', 'Oli', 'Pia']          # Namen statt Nummern: keine Verwechslung «Nr. 3 / Wert 3»


def tabK(extra=()):
    z = [(NK[i], w) for i, w in enumerate(WK)]
    return tabelle(z, KOPFK, gegeben=True) + list(extra)


def gegeben_formel(text, y=7.0):
    return [txt(XF, y, text, 5, 30, gegeben=True), recht(XF - 0.9, y - 1.25, XF + 0.9, y - 0.35, 5, 0.05, 3, gegeben=True),
            txt(XF, y - 0.95, '?', 5, 38, gegeben=True, aus=1.0)]


clip('kontrolle-tabelle', 'Daten erheben: Kontrollfragen zur Tabellenkalkulation',
     'Fünf Fragen an einer neuen Tabelle: was ANZAHL und KKLEINSTE liefern, was ein Wert ausserhalb des Bereichs bewirkt, '
     'welche Formel den grössten Wert findet und was nach einer Korrektur geschieht.',
     ['Tabellenkalkulation', 'ANZAHL', 'KKLEINSTE', 'Zellbereich', 'Kontrollfragen'], [
         sz('Frage 1',
            'Im Bereich B zwei bis B sechs stehen fünf Zahlen. Die doppelte Drei zählt zweimal: Die Formel liefert fünf.',
            f(r'\text{=ANZAHL(}\fa{\text{B2:B6}}\text{)} \;\longrightarrow\; \fc{5}', 290, 44, ein='@liefert'),
            bild(tabK([bereich(2, 6, 1, ein='@Bereich')]) + gegeben_formel('=ANZAHL(B2:B6)')
                 + [txt(XF, 6.05, '5', 3, 38, ein='@liefert')], ein=0.05)),
         sz('Frage 2',
            'Geordnet stehen die Werte so: drei, drei, fünf, acht, neun. Rang drei hat die Fünf.',
            n('Rangliste: 3; 3; 5; 8; 9', 280, 'blau', 44, ein='@Geordnet'),
            f(r'\text{=KKLEINSTE(}\fa{\text{B2:B6}}\text{; }\fb{3}\text{)} \;\longrightarrow\; \fc{5}', 390, 42, ein='@Rang'),
            bild(tabK([bereich(2, 6, 1, ein='@Geordnet')]) + gegeben_formel('=KKLEINSTE(B2:B6; 3)')
                 + [txt(XF, 6.05, '5', 3, 38, ein='@Rang')], ein=0.05)),
         sz('Frage 3',
            'Zelle B sieben liegt ausserhalb des Bereichs. Die Formel sieht die Eins nicht und liefert weiterhin drei.',
            n('B7 liegt ausserhalb von B2:B6.', 280, 'rot', 44, ein='@ausserhalb'),
            f(r'\text{=MIN(}\fa{\text{B2:B6}}\text{)} \;\longrightarrow\; \fc{3}', 390, 44, ein='@weiterhin'),
            bild(tabelle([(NK[i], w) for i, w in enumerate(WK)] + [('Rea', 1)], KOPFK, gegeben=True)
                 + [bereich(2, 6, 1, ein='@ausserhalb')] + gegeben_formel('=MIN(B2:B6)')
                 + [txt(XF, 6.05, '3', 3, 38, ein='@weiterhin')], ein=0.05)),
         sz('Frage 4',
            'Der grösste von fünf Werten hat Rang fünf. Also brauchst du k gleich fünf, und die Formel liefert neun.',
            f(r'\text{grösster Wert} = \text{Rang } \fb{5}', 280, 44, ein='@Rang'),
            f(r'\text{=KKLEINSTE(}\fa{\text{B2:B6}}\text{; }\fb{5}\text{)} \;\longrightarrow\; \fc{9}', 390, 42, ein='@brauchst'),
            bild(tabK([bereich(2, 6, 1, ein='@Rang'), recht(XB0, zy(5) - ZH / 2, XB1, zy(5) + ZH / 2, 3, 0, 7, ein='@liefert')])
                 + [txt(XF, 7.0, '=KKLEINSTE(B2:B6; 5)', 5, 30, ein='@brauchst'),
                    recht(XF - 0.9, 5.75, XF + 0.9, 6.65, 3, 0.1, 3, ein='@liefert'), txt(XF, 6.05, '9', 3, 38, ein='@liefert')], ein=0.05)),
         sz('Frage 5',
            'Formeln rechnen sofort neu. Der kleinste Wert im Bereich ist jetzt die Zwei, also zeigt die Zelle zwei.',
            n('Formeln rechnen von selbst neu.', 280, 'blau', 44, ein='@Formeln'),
            f(r'\text{=MIN(}\fa{\text{B2:B6}}\text{)} \;\longrightarrow\; \fc{2}', 390, 44, ein='@zeigt'),
            bild(tabelle([(NK[i], (None if i == 1 else w)) for i, w in enumerate(WK)], KOPFK, gegeben=True)
                 + [txt((XB0 + XB1) / 2, zy(3) - 0.13, '2', 1, 32, gegeben=True),
                    bereich(2, 6, 1, ein='@Formeln')]
                 + [txt(XF, 7.0, '=MIN(B2:B6)', 5, 30, gegeben=True), recht(XF - 0.9, 5.75, XF + 0.9, 6.65, 5, 0.05, 3, gegeben=True),
                    txt(XF, 6.05, '?', 5, 38, gegeben=True, aus=1.0), txt(XF, 6.05, '2', 3, 38, ein='@zeigt')], ein=0.05)),
     ], [
         wahl('Frage 1', 'In Spalte B steht, wie viele Bücher die Befragten im letzten Jahr gelesen haben. '
              'Was liefert =ANZAHL(B2:B6)?',
              ['4', '5', '6'], 1,
              {0: 'Die 3 steht in zwei Zellen, und beide zählen. Wie viele Zellen mit Zahlen hat der Bereich?',
               2: '6 ist die Nummer der letzten Zeile. Der Bereich beginnt aber erst in Zeile 2.'},
              'In Spalte B steht, wie viele Bücher die Befragten im letzten Jahr gelesen haben. '
              'Was liefert die Formel Anzahl über B zwei bis B sechs?',
              {0: 'Die Drei steht in zwei Zellen, und beide zählen. Wie viele Zellen mit Zahlen hat der Bereich?',
               2: 'Sechs ist die Nummer der letzten Zeile. Der Bereich beginnt aber erst in Zeile zwei.'}),
         wahl('Frage 2', 'Dieselbe Tabelle: Was liefert =KKLEINSTE(B2:B6; 3)?',
              ['5', '3', '8'], 0,
              {1: '3 steht in der dritten Zelle des Bereichs. Die Formel ordnet aber zuerst der Grösse nach.',
               2: 'Die 3 kommt zweimal vor und belegt zwei Ränge. Ordne nochmals alle fünf Werte.'},
              'Dieselbe Tabelle: Was liefert die Formel K kleinste über B zwei bis B sechs mit k gleich drei?',
              {1: 'Drei steht in der dritten Zelle des Bereichs. Die Formel ordnet aber zuerst der Grösse nach.',
               2: 'Die Drei kommt zweimal vor und belegt zwei Ränge. Ordne nochmals alle fünf Werte.'}),
         wahl('Frage 3', 'Eine sechste Person kommt dazu, in B7 steht ihre Zahl 1. Was liefert =MIN(B2:B6) jetzt?',
              ['1', 'eine Fehlermeldung', '3'], 2,
              {0: '1 ist der kleinste Wert der Spalte. Schau genau hin, welche Zellen die Formel anschaut.',
               1: 'Die Formel ist in Ordnung und rechnet. Welche Zellen schaut sie an?'},
              'Eine sechste Person kommt dazu, in B sieben steht ihre Zahl eins. '
              'Was liefert die Formel Min über B zwei bis B sechs jetzt?',
              {0: 'Eins ist der kleinste Wert der Spalte. Schau genau hin, welche Zellen die Formel anschaut.',
               1: 'Die Formel ist in Ordnung und rechnet. Welche Zellen schaut sie an?'}),
         wahl('Frage 4', 'Wieder die Tabelle mit fünf Personen. Welche Formel liefert den grössten Wert?',
              ['=KKLEINSTE(B2:B6; 5)', '=KKLEINSTE(B2:B6; 1)', '=KKLEINSTE(B2:B6; 9)'], 0,
              {1: 'k = 1 liefert den Wert mit Rang 1. Ist das der grösste?',
               2: '9 ist der grösste Wert selbst. Die Formel braucht aber seinen Rang.'},
              'Wieder die Tabelle mit fünf Personen. Welche Formel liefert den grössten Wert?',
              {1: 'k gleich eins liefert den Wert mit Rang eins. Ist das der grösste?',
               2: 'Neun ist der grösste Wert selbst. Die Formel braucht aber seinen Rang.'}),
         wahl('Frage 5', 'Max korrigiert seine Angabe: In B3 steht neu 2 statt 5. Was zeigt die Zelle mit =MIN(B2:B6)?',
              ['Sie zeigt 3, bis du die Formel neu eintippst.', 'Sie zeigt sofort 2.', 'Sie zeigt 5.'], 1,
              {0: 'Eine Formel ist kein fester Wert. Was geschieht, wenn sich eine Zelle im Bereich ändert?',
               2: '5 stand vorher in B3. Welches ist jetzt der kleinste Wert im Bereich?'},
              'Max korrigiert seine Angabe: In B drei steht neu zwei statt fünf. '
              'Was zeigt die Zelle mit der Formel Min über B zwei bis B sechs?',
              {0: 'Eine Formel ist kein fester Wert. Was geschieht, wenn sich eine Zelle im Bereich ändert?',
               2: 'Fünf stand vorher in B drei. Welches ist jetzt der kleinste Wert im Bereich?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# Erfundene Schule mit 100 Lernenden (10 × 10 Punkte); 40 sind mit dem Mensa-Essen zufrieden (gefüllt).
# Die zwei linken Spalten essen oft in der Mensa: 9 und 8 Zufriedene; unter den übrigen 80 sind es 23.
CLIP = 'qualitaet'
F4 = feld(10, 10, 0.9, 0.9, 9.3, 0.62)
JA4 = set(list(range(0, 9)) + list(range(10, 18))) | set(20 + i for i in zufall(23, 80, 5))
assert len(JA4) == 40
MENSA4 = list(range(10))                                   # die Befragten in der Mensa: Spalte 1
assert sum(1 for i in MENSA4 if i in JA4) == 9


def _saat4():
    for s in range(1, 400):
        z = zufall(20, 100, s)
        if sum(1 for i in z if i in JA4) == 9 and sum(1 for i in z if i < 20) in (3, 4, 5):
            return s, z


SAAT4, ZUF4 = _saat4()
assert sum(1 for i in ZUF4 if i in JA4) == 9 and len(ZUF4) == 20      # 9 von 20 = 45 %


def feld4(markiert=None, ein=None, aus=None, gegeben=False):
    """Die 100 Lernenden (gefüllt = zufrieden) und orange Ringe um die Befragten."""
    fig = [pkt(x, y, 1, i in JA4, 0.16) for i, (x, y) in enumerate(F4)]
    for i in (markiert or []):
        r = dict(art='kreis', m=list(F4[i]), r=0.27, farbe=2, fuellung=0, dicke=5)
        if ein is not None:
            r['ein'] = ein
        if aus is not None:
            r['aus'] = aus
        fig.append(r)
    return fig


def streifen(y, wahr, punkte, t_punkte, titel_, t_titel, farbe=2):
    """Zahlenstrahl 0 … 100 % mit dem wahren Anteil (grün) und den Ergebnissen einzelner Stichproben (orange)."""
    x = lambda p: round(1.0 + 8.0 * p / 100, 3)
    fig = [linie(1.0, y, 9.0, y, 5, 3, ein=t_titel), txt(1.0, y - 0.65, '0 %', 5, 26, ein=t_titel),
           txt(9.0, y - 0.65, '100 %', 5, 26, ein=t_titel), txt(1.0, y + 1.25, titel_, 5, 32, 'start', ein=t_titel),
           linie(x(wahr), y - 0.45, x(wahr), y + 0.45, 3, 5, ein=t_titel), txt(x(wahr), y - 1.0, 'wahr: %d %%' % wahr, 3, 26, ein=t_titel)]
    gesetzt = []
    for k, p in enumerate(punkte):
        stufe = 0
        while any(abs(p - q) < 3.9 and st == stufe for q, st in gesetzt):      # gleiche Ergebnisse stapeln sich
            stufe += 1
        gesetzt.append((p, stufe))
        # t_punkte: ein Anker (Staffel von 0.35 s) oder eine Liste von Zeiten; nach ihrem Ende läuft die Staffel weiter
        if isinstance(t_punkte, list):
            t = t_punkte[k] if k < len(t_punkte) else _plus(t_punkte[-1], round(0.35 * (k - len(t_punkte) + 1), 2))
        else:
            t = _plus(t_punkte, round(0.35 * k, 2))
        fig.append(pkt(x(p), round(y + 0.33 * stufe, 3), farbe, True, 0.15, ein=t))
    return fig


clip('qualitaet', 'Daten erheben: wie gut sind die Daten?',
     'Vier Prüffragen an jede Erhebung: Wer wurde gefragt, wie wurde gefragt, wie viele wurden gefragt und wie wurde gemessen? '
     'Verzerrte Auswahl, Suggestivfrage, schwankende kleine Stichproben und warum ein grosser Umfang eine Verzerrung nicht heilt.',
     ['Datenqualität', 'Repräsentativität', 'Verzerrung', 'Zufallsstichprobe', 'Stichprobenumfang'], [
         sz('Wer wird gefragt',
            'Eine Schule hat hundert Lernende. Vierzig davon sind mit dem Mensa-Essen zufrieden, das sind vierzig Prozent. '
            'Befragst du zehn Personen in der Mensa, sind neun zufrieden: neunzig Prozent. '
            'Die Auswahl ist verzerrt, denn wer unzufrieden ist, isst seltener dort.',
            titel('Wer wird gefragt?', 260, 72),
            f(r'\text{wahr: } \fc{40\,\%} \text{ zufrieden}', 400, 46, ein='@Prozent'),
            f(r'\text{in der Mensa befragt: } \fd{90\,\%}', 500, 46, ein='@neunzig'),
            n('verzerrte Auswahl', 610, 'rot', 46, ein='@verzerrt'),
            bild(feld4(MENSA4, '@Befragst') + [txt(5.0, 2.6, 'gefüllt = zufrieden', 1, 30, ein='@Vierzig'),
                                              txt(0.9, 9.85, 'Mensa', 2, 28, ein='@Befragst')], ein='@hundert')),
         sz('Zufall',
            'Besser ist eine Zufallsstichprobe: Jede Person hat dieselbe Chance, befragt zu werden. '
            'Von zwanzig zufällig Ausgewählten sind hier neun zufrieden, also fünfundvierzig Prozent. '
            'Das liegt nahe beim wahren Wert. Eine Stichprobe, die die Grundgesamtheit im Kleinen abbildet, '
            'heisst repräsentativ. Am sichersten gelingt das mit dem Zufall und mit genügend vielen Befragten.',
            f(r'\text{Zufallsstichprobe, } \fb{n = 20}', 290, 46, ein='@Zufallsstichprobe'),
            f(r'\tfrac{9}{20} = \fb{45\,\%}', 400, 50, ein='@also'),
            f(r'\text{wahr: } \fc{40\,\%}', 500, 46, ein='@nahe'),
            n('repräsentativ: die Grundgesamtheit|im Kleinen', 610, 'blau', 42, ein='@Kleinen'),
            bild(feld4(ZUF4, '@zwanzig') + [txt(5.0, 2.6, 'gefüllt = zufrieden', 1, 30)], ein=0.05)),
         sz('Wie wird gefragt',
            'Auch die Frage selbst kann verzerren. Wer fragt: Findest du nicht auch, dass das Essen zu teuer ist?, '
            'legt die Antwort schon nahe. Neutral heisst die Frage: Wie beurteilst du den Preis? '
            'Und wer anonym antworten darf, antwortet ehrlicher.',
            titel('Wie wird gefragt?', 260, 72),
            n('Suggestivfrage: legt die Antwort nahe', 400, 'rot', 42, ein='@legt'),
            n('neutral fragen', 500, 'blau', 42, ein='@Neutral'),
            n('anonym: ehrlichere Antworten', 600, 'blau', 42, ein='@anonym'),
            bild([recht(0.6, 6.6, 9.4, 8.9, 4, 0.06, 3, ein='@Findest'),
                  txt(5.0, 7.95, '«Findest du nicht auch, dass', 4, 32, ein='@Findest'),
                  txt(5.0, 7.15, 'das Essen zu teuer ist?»', 4, 32, ein='@Findest'),
                  recht(0.6, 3.6, 9.4, 5.4, 1, 0.06, 3, ein='@Neutral'),
                  txt(5.0, 4.35, '«Wie beurteilst du den Preis?»', 1, 32, ein='@Neutral')], ein=0.05)),
         sz('Wie viele',
            'Wie viele gefragt werden, zählt ebenfalls. Kleine Zufallsstichproben schwanken stark: '
            'Mit n gleich fünf liegt das Ergebnis einmal bei zwanzig, einmal bei sechzig Prozent. '
            'Mit n gleich fünfzig liegen die Ergebnisse viel näher beim wahren Wert. '
            'Aber Vorsicht: Ein grosses n heilt keine verzerrte Auswahl.',
            titel('Wie viele?', 260, 72),
            f(r'\fb{n = 5}: \text{ schwankt stark}', 390, 46, ein='@fünf'),
            f(r'\fb{n = 50}: \text{ nahe beim wahren Wert}', 490, 46, ein='@fünfzig'),
            n('Grosses @n@ heilt keine Verzerrung.', 610, 'rot', 42, ein='@heilt'),
            bild(streifen(7.4, 40, [20, 60, 40, 80, 20, 40], ['@zwanzig', '@sechzig'], 'sechs Stichproben mit n = 5', '@Kleine')
                 + streifen(3.4, 40, [36, 44, 42, 34, 46, 40], '@liegen', 'sechs Stichproben mit n = 50', '@fünfzig'), ein=0.05)),
         sz('Wie wird gemessen',
            'Bleibt die Frage, wie gemessen wird. Bei der Lernzeit schätzt die eine Person aus dem Gedächtnis, '
            'die andere hat jede Stunde notiert. Solche Werte lassen sich schlecht vergleichen. '
            'Miss darum bei allen auf dieselbe Art, und so genau, wie es die Frage verlangt.',
            titel('Wie wird gemessen?', 260, 72),
            n('bei allen auf dieselbe Art', 400, 'blau', 42, ein='@darum'),
            n('so genau, wie die Frage es verlangt', 500, 'blau', 42, ein='@genau'),
            bild([recht(0.6, 6.4, 4.6, 8.9, 4, 0.06, 3, ein='@schätzt'),
                  txt(2.6, 7.95, 'geschätzt:', 4, 30, ein='@schätzt'),
                  txt(2.6, 7.05, '«etwa 5 h»', 4, 36, ein='@schätzt'),
                  recht(5.4, 6.4, 9.4, 8.9, 1, 0.06, 3, ein='@andere'),
                  txt(7.4, 7.95, 'notiert:', 1, 30, ein='@andere'),
                  txt(7.4, 7.05, '3.5 h', 1, 36, ein='@andere'),
                  txt(5.0, 5.2, 'Merkmal: Lernzeit pro Woche', 5, 30, ein='@Lernzeit'),
                  txt(5.0, 3.9, 'verschieden gemessen:', 4, 32, ein='@Solche'),
                  txt(5.0, 3.15, 'schlecht vergleichbar', 4, 32, ein='@Solche')], ein=0.05)),
         MERKE('Zum Mitnehmen: Prüfe jede Erhebung mit vier Fragen. Wer wurde gefragt? Wie wurde gefragt? '
               'Wie viele wurden gefragt? Und wie wurde gemessen: bei allen gleich und genau genug?',
               'Wer wurde gefragt? Auswahl|Wie wurde gefragt? Frage und Antwort|'
               'Wie viele? Stichprobenumfang @n@|Wie wurde gemessen? gleich und genau'),
         JETZT(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-qualitaet'


def zettel(zeilen, y0=8.6, farbe=5, **kw):
    """Das Gegebene als Notizzettel: Rahmen mit Textzeilen."""
    h = 0.8 * len(zeilen) + 0.7
    fig = [recht(0.5, y0 - h, 9.5, y0, farbe, 0.05, 3, **kw)]
    for i, z in enumerate(zeilen):
        fig.append(txt(5.0, y0 - 0.95 - 0.8 * i, z, farbe, 30, **kw))
    return fig


clip('kontrolle-qualitaet', 'Daten erheben: Kontrollfragen zur Datenqualität',
     'Fünf Fragen: eine Umfrage vor dem Fitnessstudio, eine Suggestivfrage, eine Befragung durch die Chefin, '
     'zwei Zufallsstichproben verschiedener Grösse und eine Online-Umfrage mit 5000 Freiwilligen.',
     ['Datenqualität', 'Verzerrung', 'Suggestivfrage', 'Zufallsstichprobe', 'Kontrollfragen'], [
         sz('Frage 1',
            'Vor dem Fitnessstudio triffst du vor allem Leute, die Sport treiben. Die Auswahl ist verzerrt.',
            n('verzerrte Auswahl', 290, 'rot', 46, ein='@Auswahl'),
            n('Nicht jede Person der Stadt hat|dieselbe Chance, befragt zu werden.', 390, 'blau', 40, ein='@Auswahl+1.2'),
            bild(zettel(['Aussage über: alle Erwachsenen der Stadt', 'Frage: «Wie oft treibst du Sport?»',
                         'Befragt: 80 Personen vor dem Fitnessstudio'], gegeben=True), ein=0.05)),
         sz('Frage 2',
            'Die Formulierung findest du nicht auch drängt zur Zustimmung. Das ist eine Suggestivfrage.',
            n('Suggestivfrage', 290, 'rot', 46, ein='@Suggestivfrage'),
            n('neutral: «Wie beurteilst du|die Menge der Hausaufgaben?»', 390, 'blau', 40, ein='@Suggestivfrage+1.0'),
            bild(zettel(['Befragt: 60 zufällig ausgewählte Lernende', '«Findest du nicht auch, dass es',
                         'zu viele Hausaufgaben gibt?»'], gegeben=True), ein=0.05)),
         sz('Frage 3',
            'Wer der Chefin gegenübersitzt, sagt ungern etwas Kritisches. Die Antworten fallen zu freundlich aus.',
            n('verzerrte Antworten', 290, 'rot', 46, ein='@Antworten'),
            n('besser: schriftlich und anonym', 390, 'blau', 40, ein='@Antworten+1.2'),
            bild(zettel(['Befragt: alle 14 Angestellten, einzeln', 'Wer fragt: die Chefin persönlich',
                         'Frage: «Wie zufrieden bist du mit der Führung?»'], gegeben=True), ein=0.05)),
         sz('Frage 4',
            'Je kleiner die Stichprobe, desto stärker schwankt ihr Ergebnis von Zug zu Zug. Mit n gleich zwölf schwankt es deutlich mehr.',
            f(r'\fb{n = 12}: \text{ schwankt stärker}', 290, 46, ein='@schwankt#2'),
            bild(zettel(['Zwei Zufallsstichproben aus derselben Schule:', 'Stichprobe A mit n = 12', 'Stichprobe B mit n = 400'], gegeben=True)
                 + streifen(2.6, 40, [25, 58, 42, 17, 50], '@zwölf', 'fünfmal n = 12 (Beispiel)', '@zwölf'), ein=0.05)),
         sz('Frage 5',
            'Wer freiwillig mitmacht, hat oft eine besonders starke Meinung. Fünftausend Antworten ändern daran nichts: '
            'Ein grosses n heilt keine verzerrte Auswahl.',
            n('Freiwillige sind keine Zufallsauswahl.', 290, 'rot', 44, ein='@freiwillig'),
            n('Grosses @n@ heilt keine Verzerrung.', 390, 'rot', 44, ein='@heilt'),
            bild(zettel(['Online-Umfrage einer Zeitung:', '«Soll das Tempolimit gesenkt werden?»',
                         '5000 Personen machen freiwillig mit.'], gegeben=True), ein=0.05)),
     ], [
         wahl('Frage 1', 'Eine Studentin will wissen, wie oft die Erwachsenen ihrer Stadt Sport treiben. '
              'Sie befragt 80 Personen vor einem Fitnessstudio. Wo liegt die Schwäche?',
              ['in der Auswahl der Befragten', 'in der Formulierung der Frage', 'in der Messgenauigkeit'], 0,
              {1: 'Die Frage ist neutral gestellt. Wen trifft man vor einem Fitnessstudio?',
               2: 'Gemessen wird hier nichts. Wen trifft man vor einem Fitnessstudio?'},
              'Eine Studentin will wissen, wie oft die Erwachsenen ihrer Stadt Sport treiben. '
              'Sie befragt achtzig Personen vor einem Fitnessstudio. Wo liegt die Schwäche?',
              {1: 'Die Frage ist neutral gestellt. Wen trifft man vor einem Fitnessstudio?',
               2: 'Gemessen wird hier nichts. Wen trifft man vor einem Fitnessstudio?'}),
         wahl('Frage 2', 'Sechzig zufällig ausgewählte Lernende bekommen die Frage im Bild. Wo liegt hier die Schwäche?',
              ['in der Auswahl der Befragten', 'in der Formulierung der Frage', 'im Stichprobenumfang'], 1,
              {0: 'Die Befragten sind zufällig ausgewählt, das passt. Lies die Frage laut: Welche Antwort erwartet sie?',
               2: 'Sechzig zufällig Ausgewählte sind brauchbar. Lies die Frage laut: Welche Antwort erwartet sie?'},
              'Sechzig zufällig ausgewählte Lernende bekommen die Frage im Bild. Wo liegt hier die Schwäche?',
              {0: 'Die Befragten sind zufällig ausgewählt, das passt. Lies die Frage laut: Welche Antwort erwartet sie?',
               2: 'Sechzig zufällig Ausgewählte sind brauchbar. Lies die Frage laut: Welche Antwort erwartet sie?'}),
         wahl('Frage 3', 'Die Chefin eines Betriebs befragt alle 14 Angestellten einzeln und persönlich. Was ist zu erwarten?',
              ['ehrliche Antworten, weil alle befragt werden', 'zu kritische Antworten', 'zu freundliche Antworten'], 2,
              {0: 'Alle zu befragen, löst das Problem der Auswahl. Aber wer sitzt den Angestellten gegenüber?',
               1: 'Überleg, was du deiner Chefin ins Gesicht sagen würdest.'},
              'Die Chefin eines Betriebs befragt alle vierzehn Angestellten einzeln und persönlich. Was ist zu erwarten?',
              {0: 'Alle zu befragen, löst das Problem der Auswahl. Aber wer sitzt den Angestellten gegenüber?',
               1: 'Überleg, was du deiner Chefin ins Gesicht sagen würdest.'}),
         wahl('Frage 4', 'Aus derselben Schule werden mehrmals Zufallsstichproben gezogen. Bei welchem Umfang schwankt das Ergebnis stärker?',
              ['bei n = 12', 'bei n = 400', 'bei beiden gleich stark'], 0,
              {1: 'Denk an die Animation: Wann lagen die Ergebnisse weit auseinander?',
               2: 'Bei wenigen Befragten kann schon eine einzelne Person das Ergebnis stark verschieben.'},
              'Aus derselben Schule werden mehrmals Zufallsstichproben gezogen. Bei welchem Umfang schwankt das Ergebnis stärker?',
              {1: 'Denk an die Animation: Wann lagen die Ergebnisse weit auseinander?',
               2: 'Bei wenigen Befragten kann schon eine einzelne Person das Ergebnis stark verschieben.'}),
         wahl('Frage 5', 'Bei einer Online-Umfrage machen 5000 Personen freiwillig mit. Ist das Ergebnis damit repräsentativ?',
              ['Ja, weil n so gross ist.', 'Nein, denn Freiwillige sind keine Zufallsauswahl.', 'Ja, weil online alle mitmachen können.'], 1,
              {0: 'Ein grosses n verkleinert die Schwankung. Was macht es mit einer verzerrten Auswahl?',
               2: 'Mitmachen können heisst nicht mitmachen. Wer nimmt sich die Zeit dafür?'},
              'Bei einer Online-Umfrage machen fünftausend Personen freiwillig mit. Ist das Ergebnis damit repräsentativ?',
              {0: 'Ein grosses n verkleinert die Schwankung. Was macht es mit einer verzerrten Auswahl?',
               2: 'Mitmachen können heisst nicht mitmachen. Wer nimmt sich die Zeit dafür?'}),
     ], art='Kontrollclip')

# ---------------------------------------------------------------- Schlussprüfung
lage = [0, 0, 0]
for name, rr in RICHTIG.items():
    for r_ in rr:
        lage[r_] += 1
print('Lage der richtigen Antwort (1./2./3.):', lage, '·', RICHTIG)
assert min(lage) >= 5, 'richtige Antwort zu einseitig verteilt'
if UNAUFGELOEST:
    print('UNAUFGELOESTE ANKER:', UNAUFGELOEST)
