"""Erzeugt die zehn Drehbücher des Leitprogramms Zahlen und Grundoperationen (GF 1.2, 24.12.2026).

  python3 scripts/lp/zahlen-grundoperationen/clips.py

Clips `g1-2-lp-*`, Reihe «Zahlen sehen», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern (HOWTO §15).
Ankerlogik (_anker, _aufloesen), wahl(), klick() und clip() wie in scripts/lp/lineare-gleichungen/clips.py.

Das Skript rettet beim Neulauf die gemessenen `dauer` (Szenenname und Sprechertext gleich). Darum darf es
nach der Vertonung erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Bild: die Zahlengerade als `graf` ohne Achsen und Karo (Klasse ZG; Muster aus scripts/lp/betragsfunktionen/
clips.py). In den Einführungsclips liegt sie breit unter den Formeln (x 150, 1620 breit), in den Kontrollclips
rechts (x 1010, 760 breit), weil links die Frage steht. Alles Bewegte sind Figuren mit `bewegung`.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = erste Zahl: a, Zähler, linke Grenze, Start          \\fa{…}
  2 orange = zweite Zahl: b, Nenner, rechte Grenze, der Schritt,   \\fb{…}
             in Kapitel 5 der Teil, der zuerst gerechnet wird
  3 grün   = Ergebnis: der Ort der Zahl, die Menge, der Abstand    \\fc{…}
  4 rot    = Fehler                                                 \\fd{…}
  5 Tinte  = neutral (Zahlengerade, Teilstriche)

Fragebild (HOWTO §15): Beim Erscheinen einer Frage zeigt das Bild nur das Gegebene — die leere Zahlengerade
oder was die Frage «im Bild» nennt. Alles Weitere erscheint ab 1.0 s (nach der Antwort).
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 'g1-2-lp-'
LX, RX = 150, 1010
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
    Wort anders geschrieben, wird zwischen den Nachbarn interpoliert."""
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


def strecke(von, bis, farbe=5, dicke=4, **kw):
    return dict(art='strecke', von=list(von), bis=list(bis), farbe=farbe, dicke=dicke, **kw)


def zt(v):
    """Zahl als Beschriftung: echtes Minus, Dezimalpunkt, keine überflüssigen Nullen."""
    s = ('%.3f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    return s.replace('-', '−')


class ZG:
    """Zahlengerade als graf ohne Achsen. Höhen (h) in Pixeln über der Geraden; P rechnet Pixel in
    Fenstereinheiten um (das Fenster ist gleich geteilt). `ab` = Anteil der Bildhöhe unter der Geraden."""

    def __init__(self, x0, x1, breite=1620, hoehe=330, x=LX, y=610, ab=0.42):
        self.x0, self.x1, self.B, self.H, self.x, self.y = x0, x1, breite, hoehe, x, y
        self.P = (x1 - x0) / breite
        ys = (x1 - x0) * hoehe / breite
        self.yb = [round(-ys * ab, 6), round(ys * (1 - ab), 6)]

    def graf(self, teile, ein=0.05, **kw):
        g = dict(typ='graf', x=self.x, y=self.y, breite=self.B, hoehe=self.H, abstand=0, anim='fade', ein=ein,
                 xbereich=[self.x0, self.x1], ybereich=self.yb, achsen=False, raster=False, pfeile=False, tippbar=True,
                 kurven=[], geraden=[], punkte=[], figuren=list(teile))
        g.update(kw)
        return g

    def achse(self, marken=(), schritt=1, klein=None, h=0, von=None, bis=None, groesse=30, **kw):
        P, y = self.P, h * self.P
        a = self.x0 + 10 * P if von is None else von
        b = self.x1 - 10 * P if bis is None else bis
        T = [strecke((a, y), (b - 14 * P, y), dicke=3, **kw),
             dict(art='vieleck', punkte=[[b, y], [b - 20 * P, y + 8 * P], [b - 20 * P, y - 8 * P]], farbe=5, fuellung=1, dicke=1, **kw)]
        eps = 1e-9
        if klein:
            k = int((a + 12 * P) / klein - eps) + (1 if a + 12 * P > 0 else 0)
            while k * klein <= b - 30 * P + eps:
                T.append(strecke((k * klein, y - 7 * P), (k * klein, y + 7 * P), dicke=2, **kw))
                k += 1
        k = int((a + 12 * P) / schritt - eps) + (1 if a + 12 * P > 0 else 0)
        while k * schritt <= b - 30 * P + eps:
            T.append(strecke((k * schritt, y - 13 * P), (k * schritt, y + 13 * P), dicke=3, **kw))
            k += 1
        for m in marken:
            m = m if isinstance(m, (list, tuple)) else (m, zt(m))
            T.append(dict(art='text', bei=[m[0], y - 46 * P], text=m[1], farbe=5, groesse=groesse, **kw))
        return T

    def striche(self, stellen, farbe=5, hoch=13, dicke=3, h=0, **kw):
        P = self.P
        return [strecke((s, (h - hoch) * P), (s, (h + hoch) * P), farbe=farbe, dicke=dicke, **kw) for s in stellen]

    def punkt(self, x, farbe=3, r=11, h=0, **kw):
        return dict(art='kreis', m=[x, h * self.P], r=r * self.P, farbe=farbe, fuellung=1, dicke=2, **kw)

    def ring(self, x, farbe=3, r=13, **kw):
        return dict(art='kreis', m=[x, 0], r=r * self.P, farbe=farbe, dicke=5, **kw)

    def txt(self, x, h, t, farbe=5, groesse=30, **kw):
        return dict(art='text', bei=[x, h * self.P], text=t, farbe=farbe, groesse=groesse, **kw)

    def _spitze(self, b, y, r, n=22, br=10):
        P = self.P
        return [[b, y], [b - r * n * P, y + br * P], [b - r * n * P, y - br * P]]

    def pfeil(self, a, b, h, farbe, dicke=7, gestrichelt=False, **kw):
        """Fester Pfeil von a nach b auf der Höhe h."""
        P, y, r = self.P, h * self.P, (1 if b > a else -1)
        s = strecke((a, y), (b - r * 16 * P, y), farbe=farbe, dicke=dicke, **kw)
        if gestrichelt:
            s['gestrichelt'] = True
        return [s, dict(art='vieleck', punkte=self._spitze(b, y, r), farbe=farbe, fuellung=1, dicke=1, **kw)]

    def pfeil_w(self, a, b, h, farbe, t0, t1, dicke=7, **kw):
        """Pfeil, der zwischen t0 und t1 von a nach b wächst."""
        P, y, r = self.P, h * self.P, (1 if b > a else -1)
        a1 = a + r * 24 * P
        return [dict(strecke((a, y), (a1 - r * 16 * P, y), farbe=farbe, dicke=dicke), ein=t0,
                     bewegung=[[t0, {}], [t1, {'bis': [b - r * 16 * P, y]}]], **kw),
                dict(art='vieleck', punkte=self._spitze(a1, y, r), farbe=farbe, fuellung=1, dicke=1, ein=t0,
                     bewegung=[[t0, {}], [t1, {'punkte': self._spitze(b, y, r)}]], **kw)]

    def klammer(self, x, form, farbe, hoch=22, dicke=7, **kw):
        """Intervallklammer bei x: '[' öffnet nach rechts, ']' nach links."""
        P, r = self.P, (1 if form == '[' else -1)
        return [strecke((x, -hoch * P), (x, hoch * P), farbe=farbe, dicke=dicke, **kw),
                strecke((x, hoch * P), (x + r * 15 * P, hoch * P), farbe=farbe, dicke=dicke, **kw),
                strecke((x, -hoch * P), (x + r * 15 * P, -hoch * P), farbe=farbe, dicke=dicke, **kw)]

    def band(self, a, b, farbe=3, dicke=12, **kw):
        return strecke((a, 0), (b, 0), farbe=farbe, dicke=dicke, **kw)


def rechteck(x0, y0, x1, y1, farbe=5, fuellung=0, dicke=3, **kw):
    return dict(art='vieleck', punkte=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], farbe=farbe, fuellung=fuellung, dicke=dicke, **kw)


def f(t, y, g=56, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def kette(teile, y, g=56, x=LX):
    """Rechenkette, die Glied um Glied erscheint (Prüfung 24.12.2026, Clips M3: Ergebnisse standen Sekunden vor
    dem Wort im Bild). teile = [(LaTeX, Anker), …]. Jede Stufe ist die ganze Zeile, der noch nicht gesprochene Rest
    als \phantom — die Zeile steht darum von Anfang an am selben Ort; die vorige Stufe blendet beim Anker der
    nächsten aus."""
    aus = []
    for i in range(len(teile)):
        sicht = ' '.join(t for t, _ in teile[:i + 1])
        rest = ' '.join(t for t, _ in teile[i + 1:])
        e = dict(typ='formel', text=sicht + (r' \phantom{' + rest + '}' if rest else ''), x=x, y=y, groesse=g, ein=teile[i][1])
        if i + 1 < len(teile):
            e['aus'] = teile[i + 1][1]
        aus.append(e)
    return aus


def n(t, y, farbe='blau', g=44, ein=2.4, x=LX):
    return dict(typ='notiz', text=t, x=x, y=y, groesse=g, farbe=farbe, ein=ein)


def titel(t, y=270, g=70):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    if name.startswith('Frage'):
        # Fragebild (HOWTO §15): Die Frage steht bei 0.3 s; alle Formeln und Notizen erscheinen erst nach der
        # Antwort (ab 1.0 s), links in der Reihenfolge des Drehbuchs und je mindestens 0.6 s nach der vorigen Zeile.
        vorher = None
        for e in s['elemente']:
            if e['typ'] in ('formel', 'notiz'):
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None and e.get('x') == LX:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                if e.get('x') == LX:
                    vorher = t
            elif e['typ'] == 'graf':
                # Teile des Bildes, die nicht von Anfang an da sind, dürfen nicht vor 1.0 s kommen.
                for liste in ('figuren', 'punkte'):
                    for teil in e.get(liste, []):
                        if 'ein' in teil and teil['ein'] < 1.0:
                            teil['ein'] = 1.0
                        for st in teil.get('bewegung', []):
                            if st[0] < 1.0:
                                st[0] = 1.0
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


def klick(szene, text, ziel, richtig_text, fallen, falsch_text, sprich=None, falsch_sprich=None, tol=0.45, bei=0.3):
    """Tipp auf die Zahlengerade. Ohne `eingabe`: Das Bild hat keine Achsen mit zwei Koordinaten (wie in der
    Planimetrie); die Höhe des Tipps zählt nicht (grosse Toleranz in y)."""
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'text': text, 'ziel': ziel, 'toleranz': tol,
         'richtig_text': richtig_text, 'fallen': fallen, 'falsch_text': falsch_text}
    if sprich:
        d['sprich'] = sprich
    if falsch_sprich:
        d['falsch_sprich'] = falsch_sprich
    return d


def jetzt_du(wo='animation'):
    if wo == 'rechenweg':
        return sz('Jetzt du', 'Jetzt du: Löse die Aufgaben im Rechenweg unter dem Clip.',
                  titel('Jetzt du', 280, 86),
                  n('Löse die Aufgaben|im Rechenweg unter dem Clip.', 430, 'blau', 50, ein=0.6))
    return sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


def MERKE(spr, notiz, g=44):
    return sz('Merke', spr, titel('Zum Mitnehmen', 250, 76), n(notiz, 390, 'blau', g, ein=1.2))


FOLGE = {'zahlenmengen': 1, 'kontrolle-zahlenmengen': 2, 'darstellen': 3, 'kontrolle-darstellen': 4, 'intervalle': 5,
         'kontrolle-intervalle': 6, 'vorzeichen': 7, 'kontrolle-vorzeichen': 8, 'hierarchie': 9, 'kontrolle-hierarchie': 10}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in json.load(open(alt))['szenen']}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Arithmetik · Zahlen und Grundoperationen',
         'fach': 'Grundlagenfach', 'lerngebiet': '1 · Arithmetik und Algebra',
         'lektion': ['g1-2'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Zahlen sehen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms zahlen-grundoperationen; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
        anf = [q['text'][:20] for q in fragen]
        assert len(set(anf)) == len(anf), ('Fragen beginnen gleich', name, anf)
        assert not any(q['text'].startswith('Stelle') for q in fragen), name
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


NICHT_GANZ = 'Nicht ganz. Der grüne Kreis zeigt die Stelle.'


def breit(x0, x1, hoehe=300, y=520, ab=0.42):
    """Zahlengerade der Klickfragen: über die ganze Breite unter der Frage. Neben der Frage (760 px) war das Ziel am
    Handy nur 7 bis 12 px breit (Prüfung 24.12.2026, Clips M2)."""
    return ZG(x0, x1, breite=1620, hoehe=hoehe, x=LX, y=y, ab=ab)


def rechts(x0, x1, hoehe=300, y=330, ab=0.42):
    """Zahlengerade der Kontrollclips: rechts neben der Frage."""
    return ZG(x0, x1, breite=760, hoehe=hoehe, x=RX, y=y, ab=ab)


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
CLIP = 'zahlenmengen'
A = ZG(-6.8, 6.8)
B = ZG(-1.25, 2.25)
C = ZG(0.88, 2.12)
W2 = 2 ** 0.5
MG = dict(typ='graf', x=RX, y=230, breite=760, hoehe=560, abstand=0, anim='fade', ein=0.05, xbereich=[0, 10],
          ybereich=[0, 7.368], achsen=False, raster=False, pfeile=False, tippbar=True, kurven=[], geraden=[], punkte=[])
clip('zahlenmengen', 'Zahlen sehen: vier Mengen, eine Zahlengerade',
     'Natürliche, ganze, rationale und reelle Zahlen auf der Zahlengeraden: was jede Menge dazubringt, wo die '
     'Wurzel aus zwei liegt und warum man nach der kleinsten Menge fragt.',
     ['Zahlenmengen', 'natürliche Zahlen', 'ganze Zahlen', 'rationale Zahlen', 'reelle Zahlen', 'irrational'], [
         sz('Zählen',
            'Mit den natürlichen Zahlen zählst du: null, eins, zwei, drei und so weiter. Auf der Zahlengeraden sind das '
            'Punkte in gleichen Abständen, nach rechts ohne Ende.',
            titel('Vier Mengen, eine Zahlengerade', 270, 70),
            f(r'\fc{\mathbb{N}} = \{0;\,1;\,2;\,3;\,\ldots\}', 410, 58, ein='@zählst'),
            A.graf(A.achse(marken=range(-6, 7))
                   + [A.punkt(k, 3, ein='@Punkte+%.2f' % (0.18 * k)) for k in range(0, 7)])),
         sz('Nach links',
            'Drei minus fünf geht in den natürlichen Zahlen nicht auf. Spiegle sie an der Null: Jetzt kommen die negativen '
            'Zahlen dazu. Zusammen sind das die ganzen Zahlen.',
            f(r'3 - 5 = \fd{?}', 300, 58, ein=0.5),
            f(r'3 - 5 = \fc{-2}', 300, 58, ein='@Jetzt', x=RX - 330),
            f(r'\fc{\mathbb{Z}} = \{\ldots;\,-2;\,-1;\,0;\,1;\,2;\,\ldots\}', 430, 56, ein='@Zusammen'),
            A.graf(A.achse(marken=range(-6, 7))
                   + [A.punkt(k, 3) for k in range(0, 7)]
                   + [A.punkt(k, 3, ein='@Spiegle', bewegung=[['@Spiegle+0.3', {}], ['@Jetzt', {'m': [-k, 0]}]])
                      for k in range(1, 7)])),
         sz('Dazwischen',
            'Zwischen zwei ganzen Zahlen ist noch Platz. Teile die Strecke von null bis eins in vier gleiche Teile: Der dritte '
            'Teilstrich ist drei Viertel. Jeder Bruch aus ganzen Zahlen hat so seinen Punkt. Das sind die rationalen '
            'Zahlen. Als Dezimalzahl brechen sie ab oder werden periodisch.',
            f(r'\tfrac{\fa{3}}{\fb{4}} = 0.75', 310, 62, ein='@Teilstrich>'),
            f(r'\fc{\mathbb{Q}}: \text{ alle Brüche } \tfrac{p}{q},\ q \neq 0', 440, 54, ein='@rationalen'),
            n('Dezimalzahl bricht ab|oder ist periodisch', 310, 'blau', 42, ein='@Dezimalzahl', x=RX),
            B.graf(B.achse(marken=(-1, 0, 1, 2))
                   + B.striche([0.25, 0.5, 0.75], farbe=2, hoch=10, ein='@Teile')
                   + [B.punkt(0, 3, ein='@dritte-0.3', bewegung=[['@dritte', {}], ['@Teilstrich>', {'m': [0.75, 0]}]]),
                      B.txt(0.75, 44, '3/4', 3, 34, ein='@Teilstrich>+0.2')]
                   + [B.punkt(x, 3, r=8, ein='@Jeder+%.2f' % (0.15 * i)) for i, x in enumerate((-0.5, 1.25, 1.5, 0.2, -0.8, 1.9))])),
         sz('Lücken',
            'Sind damit alle Punkte der Geraden besetzt? Nein. Die Wurzel aus zwei liegt zwischen den Brüchen. Ihre '
            'Dezimalzahl bricht nie ab und wird nie periodisch: Sie ist kein Bruch, sie ist irrational. Erst die reellen '
            'Zahlen füllen die Zahlengerade ohne Lücke.',
            f(r'\sqrt{2} = 1.41421356\ldots', 310, 58, ein='@Wurzel'),
            n('nie abbrechend, nie periodisch:|irrational', 420, 'blau', 42, ein='@irrational'),
            f(r'\fc{\mathbb{R}}: \text{ alle Punkte der Zahlengeraden}', 320, 46, ein='@reellen', x=RX - 60),
            C.graf(C.achse(marken=(1, (1.5, '1.5'), 2), schritt=0.5, klein=0.1)
                   + [C.punkt(1.4, 1, r=8), C.txt(1.4, -90, '7/5', 1, 30), C.punkt(1.5, 1, r=8), C.txt(1.5, -90, '3/2', 1, 30),
                      C.ring(W2, 3, ein='@Wurzel'), C.txt(W2, 48, '√2', 3, 36, ein='@Wurzel'),
                      dict(C.band(0.9, 0.9, 3, 9, deckkraft=0.45), ein='@füllen',
                           bewegung=[['@füllen', {}], ['@Lücke', {'bis': [2.08, 0]}]])])),
         sz('Kleinste Menge',
            'Jede Menge steckt in der nächsten. Darum fragt man nach der kleinsten Menge, in der eine Zahl liegt. Vorsicht '
            'bei verkleideten Zahlen: Zwölf Viertel ist drei, also eine natürliche Zahl. Und minus Wurzel aus sechzehn ist '
            'minus vier, also eine ganze Zahl.',
            f(r'\mathbb{N} \subset \mathbb{Z} \subset \mathbb{Q} \subset \mathbb{R}', 300, 60, ein='@steckt'),
            f(r'\tfrac{12}{4} = 3 \in \fc{\mathbb{N}}', 440, 56, ein='@Vorsicht+2.4'),
            f(r'-\sqrt{16} = -4 \in \fc{\mathbb{Z}}', 560, 56, ein='@Und'),
            dict(MG, figuren=[
                rechteck(4.4, 1.5, 9.0, 3.5, 5, 0, 4), dict(art='text', bei=[5.5, 3.1], text='natürlich', farbe=5, groesse=28, kursiv=False),
                rechteck(3.2, 1.1, 9.3, 4.7, 5, 0, 4, ein='@steckt'), dict(art='text', bei=[3.9, 4.3], text='ganz', farbe=5, groesse=28, kursiv=False, ein='@steckt'),
                rechteck(2.0, 0.7, 9.6, 5.9, 5, 0, 4, ein='@steckt+0.5'), dict(art='text', bei=[2.95, 5.5], text='rational', farbe=5, groesse=28, kursiv=False, ein='@steckt+0.5'),
                rechteck(0.5, 0.3, 9.9, 7.1, 5, 0, 4, ein='@steckt+1.0'), dict(art='text', bei=[1.2, 6.7], text='reell', farbe=5, groesse=28, kursiv=False, ein='@steckt+1.0'),
                rechteck(4.4, 1.5, 9.0, 3.5, 3, 0.18, 5, ein='@natürliche'), dict(art='text', bei=[6.9, 2.3], text='3', farbe=3, groesse=44, ein='@natürliche'),
                rechteck(3.2, 1.1, 9.3, 4.7, 3, 0.10, 5, ein='@ganze'), dict(art='text', bei=[3.8, 2.3], text='−4', farbe=3, groesse=44, ein='@ganze')])),
         MERKE('Zum Mitnehmen: Natürliche Zahlen zählen, ganze Zahlen haben ein Vorzeichen, rationale Zahlen sind Brüche, '
               'und die reellen Zahlen füllen die ganze Zahlengerade. Vor dem Einordnen immer zuerst vereinfachen.',
               '@\\mathbb{N}@: zum Zählen|@\\mathbb{Z}@: dazu die negativen|@\\mathbb{Q}@: alle Brüche|'
               '@\\mathbb{R}@: alle Punkte der Zahlengeraden|zuerst vereinfachen, dann einordnen'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-zahlenmengen'
K1 = rechts(-7.6, 2.6)
K2 = rechts(-1.6, 5.6)
K3 = breit(-0.3, 2.8)
K4 = rechts(1.75, 3.25)
K5 = rechts(-0.35, 1.35)
clip('kontrolle-zahlenmengen', 'Zahlen sehen: Kontrollfragen zu den Zahlenmengen',
     'Fünf Fragen: kleinste Menge einer negativen Zahl, ein Bruch, der eine natürliche Zahl ist, 7/4 auf der '
     'Zahlengeraden, irrational erkennen, 0.25 einordnen.',
     ['Zahlenmengen', 'kleinste Menge', 'irrational', 'Kontrollfragen'], [
         sz('Frage 1',
            'Minus fünf liegt links der Null: keine natürliche Zahl. Aber sie hat keinen Bruchteil, also ist sie eine '
            'ganze Zahl.',
            f(r'-5 \in \fc{\mathbb{Z}}', 320, 62, ein='@ganze'),
            K1.graf(K1.achse(marken=(-6, -4, -2, 0, 2)) + [K1.punkt(-5, 3, ein='@links'), K1.txt(-5, 46, '−5', 3, 34, ein='@links')])),
         sz('Frage 2',
            'Achtzehn Sechstel sieht aus wie ein Bruch. Gekürzt ist es drei: eine natürliche Zahl. Es zählt der Wert, '
            'nicht die Schreibweise.',
            f(r'\tfrac{18}{6} = 3 \in \fc{\mathbb{N}}', 320, 62, ein='@Gekürzt'),
            K2.graf(K2.achse(marken=range(-1, 6)) + [K2.punkt(3, 3, ein='@Gekürzt+0.8')])),
         sz('Frage 3',
            'Jede Einheit ist in vier Teile geteilt. Sieben Viertel sind vier Viertel und noch drei dazu: eins Komma '
            'sieben fünf.',
            f(r'\tfrac{7}{4} = 1 + \tfrac{3}{4} = 1.75', 320, 58, ein='@geteilt>+0.4'),
            K3.graf(K3.achse(marken=(0, 1, 2), klein=0.25) + [K3.punkt(1.75, 3, ein='@dazu'), K3.txt(1.75, 46, '7/4', 3, 34, ein='@dazu')])),
         sz('Frage 4',
            'Wurzel aus neun ist drei, und null Komma drei Periode ist ein Drittel: beide rational. Fünf ist keine '
            'Quadratzahl. Die Wurzel aus fünf bricht nie ab und wird nie periodisch.',
            f(r'\sqrt{9} = 3', 290, 56, ein=1.0),
            f(r'0.\overline{3} = \tfrac{1}{3}', 400, 56, ein='@Periode'),
            f(r'\sqrt{5} = 2.2360\ldots \;\; \fc{\text{irrational}}', 510, 54, ein='@Quadratzahl'),
            K4.graf(K4.achse(marken=(2, (2.5, '2.5'), 3), schritt=0.5, klein=0.1)
                    + [K4.ring(5 ** 0.5, 3, ein='@bricht'), K4.txt(5 ** 0.5, 48, '√5', 3, 34, ein='@bricht')])),
         sz('Frage 5',
            'Null Komma zwei fünf ist ein Viertel: ein Bruch, also rational, und damit auch reell. Eine ganze Zahl ist '
            'es nicht.',
            f(r'0.25 = \tfrac{1}{4}', 300, 58, ein=1.0),
            f(r'\tfrac{1}{4} \in \fc{\mathbb{Q}}, \quad \tfrac{1}{4} \in \fc{\mathbb{R}}', 420, 54, ein='@rational'),
            f(r'\tfrac{1}{4} \notin \mathbb{Z}', 540, 54, ein='@ganze'),
            K5.graf(K5.achse(marken=(0, 1), klein=0.25) + [K5.punkt(0.25, 3, ein=1.4), K5.txt(0.25, 46, '0.25', 3, 32, ein=1.4)])),
         MERKE('Zum Mitnehmen: Erst vereinfachen, dann einordnen. Gesucht ist die kleinste Menge. Und irrational ist nur, '
               'was als Dezimalzahl nie abbricht und nie periodisch wird.',
               'erst vereinfachen, dann einordnen|gesucht: die kleinste Menge|irrational: nie abbrechend, nie periodisch'),
     ], [
         wahl('Frage 1', 'Welche ist die kleinste Menge, in der −5 liegt?',
              ['ℤ (ganze Zahlen)', 'ℕ (natürliche Zahlen)', 'ℚ (rationale Zahlen)'], 0,
              {0: 'Ja.',
               1: 'Die natürlichen Zahlen beginnen bei 0 und gehen nach rechts. Wo liegt −5?',
               2: '−5 ist rational, das stimmt. Gibt es eine kleinere Menge, in der −5 schon liegt?'},
              sprich='Welche ist die kleinste Menge, in der minus fünf liegt?',
              rueck_sprich={1: 'Die natürlichen Zahlen beginnen bei null und gehen nach rechts. Wo liegt minus fünf?',
                            2: 'Minus fünf ist rational, das stimmt. Gibt es eine kleinere Menge, in der minus fünf schon liegt?'}),
         wahl('Frage 2', '18/6: In welcher Menge liegt diese Zahl schon?',
              ['in ℕ (natürliche Zahlen)', 'erst in ℚ (rationale Zahlen)', 'in ℤ, aber nicht in ℕ'], 0,
              {0: 'Ja.',
               1: 'Sieht aus wie ein Bruch. Kürze zuerst: Was gibt 18 : 6?',
               2: 'Kürze zuerst: 18 : 6. Ist das Ergebnis negativ?'},
              sprich='Achtzehn Sechstel: In welcher Menge liegt diese Zahl schon?',
              rueck_sprich={1: 'Sieht aus wie ein Bruch. Kürze zuerst: Was gibt achtzehn geteilt durch sechs?',
                            2: 'Kürze zuerst: achtzehn geteilt durch sechs. Ist das Ergebnis negativ?'}),
         klick('Frage 3', 'Tipp auf der Zahlengeraden die Stelle von 7/4 an.',
               [1.75, 0], 'Getroffen: 7/4 = 1.75.',
               [{'bei': [0.75, 0], 'text': 'Das sind drei Viertel. Sieben Viertel sind mehr als ein Ganzes.',
                 'sprich': 'Das sind drei Viertel. Sieben Viertel sind mehr als ein Ganzes.'},
                {'bei': [1.25, 0], 'text': 'Das sind fünf Viertel. Zähl sieben Teilstriche ab der Null.',
                 'sprich': 'Das sind fünf Viertel. Zähl sieben Teilstriche ab der Null.'}],
               NICHT_GANZ, sprich='Tipp auf der Zahlengeraden die Stelle von sieben Vierteln an.',
               falsch_sprich=NICHT_GANZ, tol=[0.12, 5]),
         wahl('Frage 4', 'Eine dieser Zahlen ist irrational. Welche?',
              ['√5', '√9', '0.333…'], 0,
              {0: 'Ja.',
               1: 'Zieh die Wurzel: Welche Zahl mal sich selbst gibt 9?',
               2: 'Die Dezimalzahl ist periodisch. Welcher Bruch gehört dazu?'},
              sprich='Eine dieser Zahlen ist irrational. Welche?',
              rueck_sprich={1: 'Zieh die Wurzel: Welche Zahl mal sich selbst gibt neun?',
                            2: 'Die Dezimalzahl ist periodisch. Welcher Bruch gehört dazu?'}),
         wahl('Frage 5', 'Wo überall liegt die Zahl 0.25?',
              ['in ℚ und ℝ, nicht in ℤ', 'nur in ℝ', 'in allen vier Mengen'], 0,
              {0: 'Ja.',
               1: '0.25 hat nur zwei Nachkommastellen. Lässt sich die Zahl als Bruch schreiben?',
               2: 'Ist 0.25 eine ganze Zahl?'},
              sprich='Wo überall liegt die Zahl null Komma zwei fünf?',
              rueck_sprich={1: 'Null Komma zwei fünf hat nur zwei Nachkommastellen. Lässt sich die Zahl als Bruch schreiben?',
                            2: 'Ist null Komma zwei fünf eine ganze Zahl?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# 3/8 = 0.375 = 37.5 % ist das Beispiel der Themenseite (Abschnitt Zahlendarstellungen), 0.45 = 9/20 ebenso.
CLIP = 'darstellen'
D1 = ZG(-0.1, 1.25)
D2 = ZG(-0.24, 1.14, hoehe=440, y=560, ab=0.2)
D4a = ZG(-0.1, 1.15)
D4b = ZG(0.588, 0.713)
D4c = ZG(0.6588, 0.6713)
D5 = ZG(2.33, 2.57)
clip('darstellen', 'Zahlen sehen: ein Ort, drei Schreibweisen',
     'Bruch, Dezimalzahl und Prozent als drei Namen für denselben Punkt der Zahlengeraden; warum 2/3 periodisch '
     'wird und wie man richtig rundet.',
     ['Bruch', 'Dezimalzahl', 'Prozent', 'Periode', 'Runden'], [
         sz('Drei Achtel',
            'Drei Achtel: Teile die Strecke von null bis eins in acht gleiche Teile und geh drei davon. Der Bruchstrich '
            'heisst geteilt durch. Drei geteilt durch acht gibt null Komma drei sieben fünf.',
            titel('Ein Ort, drei Schreibweisen', 270, 70),
            *kette([(r'\tfrac{\fa{3}}{\fb{8}} = \fa{3} : \fb{8}', '@Bruchstrich'), (r'= \fc{0.375}', '@gibt')], 420, 62),
            D1.graf(D1.achse(marken=(0, 1))
                    + D1.striche([k / 8 for k in range(1, 8)], farbe=2, hoch=10, ein='@Teile')
                    + [D1.punkt(0, 3, ein='@geh-0.2', bewegung=[['@geh', {}], ['@davon>', {'m': [0.375, 0]}]]),
                       D1.txt(0.375, 46, '3/8', 3, 34, ein='@davon>')])),
         sz('Hundertstel',
            'Prozent heisst Hundertstel. Null Komma drei sieben fünf sind siebenunddreissig Komma fünf Hundertstel, also '
            'siebenunddreissig Komma fünf Prozent. Bruch, Dezimalzahl und Prozent sind drei Namen für denselben Ort.',
            *kette([(r'\fc{0.375} = \tfrac{37.5}{100}', '@sind'), (r'= \fc{37.5\,\%}', '@also')], 300, 58),
            n('ein Ort, drei Schreibweisen', 420, 'blau', 44, ein='@Namen'),
            D2.graf(D2.achse(marken=(0, 1), h=260, von=-0.02, bis=1.1) + D2.striche([k / 8 for k in range(1, 8)], hoch=9, dicke=2, h=260)
                    + D2.achse(marken=(0, (0.5, '0.5'), 1), schritt=0.5, klein=0.1, h=130, von=-0.02, bis=1.1)
                    + D2.achse(marken=((0, '0 %'), (0.5, '50 %'), (1, '100 %')), schritt=0.5, klein=0.1, h=0, von=-0.02, bis=1.1)
                    + [D2.txt(-0.14, 260, 'Bruch', 5, 30), D2.txt(-0.14, 130, 'Dezimalzahl', 5, 30), D2.txt(-0.14, 0, 'Prozent', 5, 30),
                       D2.punkt(0.375, 3, h=260), D2.txt(0.42, 306, '3/8', 3, 32),
                       D2.punkt(0.375, 3, h=130, ein=0.8), D2.txt(0.44, 176, '0.375', 3, 32, ein=0.8),
                       D2.punkt(0.375, 3, h=0, ein='@also'), D2.txt(0.45, 46, '37.5 %', 3, 32, ein='@also'),
                       dict(strecke((0.375, 0), (0.375, 260 * D2.P), 3, 3, gestrichelt=True), ein='@Namen')])),
         sz('Zurück zum Bruch',
            'Und zurück: Null Komma vier fünf hat zwei Nachkommastellen, das sind fünfundvierzig Hundertstel. Kürze mit '
            'fünf: neun Zwanzigstel.',
            f(r'0.45 = \tfrac{45}{100}', 310, 60, ein='@Nachkommastellen'),
            f(r'\tfrac{45}{100} = \fc{\tfrac{9}{20}}', 440, 60, ein='@Kürze'),
            D4a.graf(D4a.achse(marken=(0, (0.5, '0.5'), 1), schritt=0.5, klein=0.1)
                     + D4a.striche([k / 20 for k in range(1, 20, 2)], farbe=2, hoch=8, dicke=2, ein='@Kürze')
                     + [D4a.punkt(0.45, 3), D4a.txt(0.45, 46, '0.45', 3, 32), D4a.txt(0.45, 92, '9/20', 3, 32, ein='@Kürze+0.8')])),
         sz('Periode',
            'Nicht jede Division geht auf. Zwei geteilt durch drei gibt null Komma sechs sechs sechs und so weiter, ohne '
            'Ende: eine Periode. Abbrechen kann die Dezimalzahl nur, wenn der gekürzte Nenner allein aus den Faktoren '
            'zwei und fünf besteht.',
            f(r'\tfrac{2}{3} = 0.666\ldots = 0.\overline{6}', 300, 60, ein='@geteilt'),
            n('bricht ab: Nenner nur aus @2@ und @5@|@8 = 2 \\cdot 2 \\cdot 2@,  @20 = 2 \\cdot 2 \\cdot 5@|'
              'periodisch: @3@,  @6 = 2 \\cdot 3@', 410, 'blau', 38, ein='@Abbrechen'),
            # Zoom in drei Stufen (kein bewegtes Fenster): Zehntel, Hundertstel, Tausendstel — 2/3 trifft nie einen Strich.
            D4a.graf(D4a.achse(marken=(0, (0.5, '0.5'), 1), schritt=0.5, klein=0.1)
                     + [D4a.punkt(2 / 3, 3), D4a.txt(2 / 3, 46, '2/3', 3, 32)], aus='@gibt+1.2'),
            D4b.graf(D4b.achse(marken=((0.6, '0.6'), (0.65, '0.65'), (0.7, '0.7')), schritt=0.05, klein=0.01)
                     + [D4b.punkt(2 / 3, 3), D4b.txt(2 / 3, 46, '2/3', 3, 32)], ein='@gibt+1.2', aus='@weiter'),
            D4c.graf(D4c.achse(marken=((0.66, '0.66'), (0.665, '0.665'), (0.67, '0.67')), schritt=0.005, klein=0.001)
                     + [D4c.punkt(2 / 3, 3), D4c.txt(2 / 3, 46, '2/3', 3, 32)], ein='@weiter')),
         sz('Runden',
            'Runden heisst: zum nächsten Teilstrich gehen. Zwei Komma vier vier neun auf eine Nachkommastelle: Die erste '
            'Ziffer, die wegfällt, ist die Vier. Also abrunden auf zwei Komma vier. Wer zuerst auf zwei Komma vier fünf '
            'rundet und dann nochmals, landet fälschlich bei zwei Komma fünf.',
            *kette([(r'2.4\fb{4}9', '@Ziffer'), (r'\approx \fc{2.4}', '@abrunden')], 300, 62),
            f(r'\fd{2.449 \approx 2.45 \approx 2.5}', 420, 54, ein='@Wer'),
            n('falsch: in zwei Stufen gerundet', 520, 'rot', 40, ein='@nochmals'),
            D5.graf(D5.achse(marken=((2.4, '2.4'), (2.5, '2.5')), schritt=0.1, klein=0.01)
                    + [dict(strecke((2.45, -40 * D5.P), (2.45, 70 * D5.P), 5, 3, gestrichelt=True)), D5.txt(2.45, 96, 'Mitte 2.45', 5, 28),
                       D5.punkt(2.449, 1), D5.txt(2.449, -92, '2.449', 1, 32),
                       D5.punkt(2.449, 3, ein='@Also', bewegung=[['@Also', {}], ['@abrunden>+0.4', {'m': [2.4, 0]}]]),
                       D5.ring(2.5, 4, ein='@landet')])),
         MERKE('Zum Mitnehmen: Der Bruchstrich heisst geteilt durch. Prozent heisst Hundertstel. Die Dezimalzahl bricht '
               'ab, wenn der gekürzte Nenner nur die Faktoren zwei und fünf hat. Und beim Runden entscheidet allein die '
               'erste Ziffer, die wegfällt.',
               '@\\tfrac{p}{q} = p : q@|@1\\,\\% = \\tfrac{1}{100}@|Nenner nur @2@ und @5@: bricht ab|'
               'Runden: die erste weggelassene Ziffer'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-darstellen'
E4 = rechts(3.74, 3.96)
E1 = rechts(-0.15, 1.85)            # alle Angebote (0.6, 0.35, 1.67) im Fenster
E2 = rechts(-0.1, 1.1)              # ebenso 8 %, 0.8 %, 80 %
E5 = rechts(-0.2, 2.25)
clip('kontrolle-darstellen', 'Zahlen sehen: Kontrollfragen zu Bruch, Dezimalzahl und Prozent',
     'Fünf Fragen: 3/5 als Dezimalzahl, 0.08 in Prozent, abbrechend oder periodisch, 3.849 runden, 150 % als Bruch.',
     ['Bruch', 'Dezimalzahl', 'Prozent', 'Runden', 'Kontrollfragen'], [
         sz('Frage 1',
            'Drei geteilt durch fünf. Oder erweitert mit zwei: sechs Zehntel, also null Komma sechs.',
            f(r'\tfrac{3}{5} = \tfrac{6}{10} = \fc{0.6}', 320, 60, ein=1.2),
            E1.graf(E1.achse(marken=(0, (0.5, '0.5'), 1, (1.5, '1.5')), schritt=0.5, klein=0.1)
                    + [E1.punkt(0.6, 3, ein='@erweitert'), E1.txt(0.6, 46, '3/5', 3, 34, ein='@erweitert')])),
         sz('Frage 2',
            'Null Komma null acht sind acht Hundertstel, also acht Prozent. Mal hundert rückt den Dezimalpunkt zwei '
            'Stellen nach rechts.',
            f(r'0.08 = \tfrac{8}{100} = \fc{8\,\%}', 320, 60, ein=1.0),
            E2.graf(E2.achse(marken=((0, '0 %'), (0.5, '50 %'), (1, '100 %')), schritt=0.5, klein=0.1)
                    + [E2.punkt(0.08, 3, ein='@also'), E2.txt(0.08, 46, '8 %', 3, 34, ein='@also')])),
         sz('Frage 3',
            'Zwanzig ist zwei mal zwei mal fünf: nur Zweien und Fünfen. Sieben Zwanzigstel sind fünfunddreissig Hundertstel '
            'und brechen ab. Sechs und neun enthalten den Faktor drei: periodisch.',
            f(r'20 = 2 \cdot 2 \cdot 5', 290, 56, ein=1.0),
            f(r'\tfrac{7}{20} = \tfrac{35}{100} = \fc{0.35}', 400, 56, ein='@Hundertstel'),
            f(r'\tfrac{1}{6} = 0.1\overline{6}, \quad \tfrac{2}{9} = 0.\overline{2}', 520, 50, ein='@enthalten')),
         # Nach der Prüfung 24.12.2026 (Clips H1): 3.849 statt 3.85. «Bei 5 aufrunden» steht erst im Festhalten nach
         # diesem Clip; der Einführungsclip zeigt nur «die erste Ziffer, die wegfällt» und die Falle der zwei Stufen.
         sz('Frage 4',
            'Die erste Ziffer, die wegfällt, ist die Vier. Also abrunden auf drei Komma acht. Die Neun dahinter zählt nicht.',
            f(r'3.8\fb{4}9 \approx \fc{3.8}', 320, 62, ein=1.0),
            E4.graf(E4.achse(marken=((3.8, '3.8'), (3.9, '3.9')), schritt=0.1, klein=0.01)
                    + [E4.punkt(3.849, 1), E4.txt(3.849, -92, '3.849', 1, 32),
                       E4.punkt(3.849, 3, ein='@abrunden', bewegung=[['@abrunden', {}], ['@abrunden>+0.6', {'m': [3.8, 0]}]])])),
         sz('Frage 5',
            'Hundertfünfzig Prozent sind hundertfünfzig Hundertstel. Gekürzt mit fünfzig: drei Halbe, also eins Komma fünf.',
            f(r'150\,\% = \tfrac{150}{100} = \fc{\tfrac{3}{2}} = 1.5', 320, 58, ein=1.0),
            E5.graf(E5.achse(marken=(0, 1, 2), klein=0.5)
                    + [E5.punkt(1.5, 3, ein='@Gekürzt'), E5.txt(1.5, 46, '150 %', 3, 32, ein='@Gekürzt')])),
         MERKE('Zum Mitnehmen: Zähler durch Nenner gibt die Dezimalzahl. Mal hundert gibt Prozent. Vor dem Urteil über '
               'den Nenner kürzen. Und beim Runden nur auf die erste weggelassene Ziffer schauen.',
               'Zähler durch Nenner: Dezimalzahl|mal @100@: Prozent|erst kürzen, dann den Nenner zerlegen|'
               'Runden: nur die erste weggelassene Ziffer'),
     ], [
         wahl('Frage 1', 'Welche Dezimalzahl gehört zum Bruch 3/5?',
              ['0.6', '0.35', '1.67'], 0,
              {0: 'Ja.',
               1: 'Zähler und Nenner nebeneinanderschreiben geht nicht. Der Bruchstrich heisst geteilt durch.',
               2: 'Das ist 5 : 3. Der Zähler wird durch den Nenner geteilt.'},
              sprich='Welche Dezimalzahl gehört zum Bruch drei Fünftel?',
              rueck_sprich={2: 'Das ist fünf geteilt durch drei. Der Zähler wird durch den Nenner geteilt.'}),
         wahl('Frage 2', '0.08 in Prozent: Wie viel ist das?',
              ['8 %', '0.8 %', '80 %'], 0,
              {0: 'Ja.',
               1: 'Prozent heisst Hundertstel. Wie viele Hundertstel sind 0.08?',
               2: '80 % wären 0.80. Zähl die Stellen.'},
              sprich='Null Komma null acht in Prozent: Wie viel ist das?',
              rueck_sprich={1: 'Prozent heisst Hundertstel. Wie viele Hundertstel sind null Komma null acht?',
                            2: 'Achtzig Prozent wären null Komma acht null. Zähl die Stellen.'}),
         wahl('Frage 3', 'Nur einer dieser Brüche gibt eine abbrechende Dezimalzahl. Welcher?',
              ['7/20', '1/6', '2/9'], 0,
              {0: 'Ja.',
               1: 'Zerlege den Nenner: 6 = 2 · 3. Stört einer der Faktoren?',
               2: '9 = 3 · 3. Erlaubt sind nur die Faktoren 2 und 5.'},
              sprich='Nur einer dieser Brüche gibt eine abbrechende Dezimalzahl. Welcher?',
              rueck_sprich={1: 'Zerlege den Nenner: Sechs ist zwei mal drei. Stört einer der Faktoren?',
                            2: 'Neun ist drei mal drei. Erlaubt sind nur die Faktoren zwei und fünf.'}),
         wahl('Frage 4', 'Runde 3.849 auf eine Nachkommastelle.',
              ['3.8', '3.9', '3.85'], 0,
              {0: 'Ja.',
               1: 'In zwei Stufen gerundet? Es zählt nur die erste Ziffer, die wegfällt.',
               2: 'Gefragt ist eine Nachkommastelle.'},
              sprich='Runde drei Komma acht vier neun auf eine Nachkommastelle.'),
         wahl('Frage 5', '150 % als Bruch: Was stimmt?',
              ['3/2', '1/150', '15/100'], 0,
              {0: 'Ja.',
               1: 'Prozent heisst Hundertstel: 150 % sind 150 Hundertstel.',
               2: '15/100 sind 15 %. Wie viele Hundertstel sind 150 %?'},
              sprich='Hundertfünfzig Prozent als Bruch: Was stimmt?',
              rueck_sprich={1: 'Prozent heisst Hundertstel: Hundertfünfzig Prozent sind hundertfünfzig Hundertstel.',
                            2: 'Fünfzehn Hundertstel sind fünfzehn Prozent. Wie viele Hundertstel sind hundertfünfzig Prozent?'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# [2; 5] ist das Startbeispiel der Themenseite (Animation Intervalle); 2/3 < 3/4 im Sinn ihres Abschnitts «Brüche vergleichen».
CLIP = 'intervalle'
I1 = ZG(-7.6, 7.6)
I2 = ZG(-0.1, 1.15)
I3 = ZG(-2.6, 8.6)
clip('intervalle', 'Zahlen sehen: links ist kleiner — ordnen und Intervalle',
     'Ordnen auf der Zahlengeraden, auch bei negativen Zahlen und Brüchen; Intervalle mit Klammern, als Menge und '
     'im Bild, offen, abgeschlossen und ohne Ende.',
     ['Ordnungsrelation', 'kleiner', 'Intervall', 'Zahlengerade', 'unendlich'], [
         sz('Links ist kleiner',
            'Auf der Zahlengeraden gilt: Was weiter links liegt, ist kleiner. Minus fünf liegt links von minus drei. Also '
            'ist minus fünf kleiner als minus drei, obwohl fünf grösser ist als drei.',
            titel('Links ist kleiner', 270, 70),
            f(r'\fa{-5} \lt \fb{-3}', 410, 62, ein='@Also'),
            f(r'3 \lt 5', 410, 62, ein='@obwohl', x=RX),
            I1.graf(I1.achse(marken=range(-7, 8))
                    + [I1.txt(-6.2, 110, '← kleiner', 5, 32, ein='@links'), I1.txt(6.0, 110, 'grösser →', 5, 32, ein='@links'),
                       I1.punkt(-5, 1, ein='@Minus'), I1.punkt(-3, 2, ein='@Minus+1.2'),
                       I1.punkt(3, 5, r=9, ein='@obwohl'), I1.punkt(5, 5, r=9, ein='@obwohl')])),
         sz('Brüche vergleichen',
            'Zwei Drittel oder drei Viertel, was ist grösser? Bring beide auf Zwölftel: acht Zwölftel und neun Zwölftel. '
            'Drei Viertel liegt weiter rechts und ist grösser.',
            f(r'\fa{\tfrac{2}{3}} \;\,?\;\, \fb{\tfrac{3}{4}}', 310, 60, ein=0.4),
            f(r'\fa{\tfrac{8}{12}} \lt \fb{\tfrac{9}{12}}', 450, 60, ein='@Bring+1.6'),
            I2.graf(I2.achse(marken=(0, 1))
                    + I2.striche([k / 12 for k in range(1, 12)], hoch=8, dicke=2, ein='@Bring')
                    + [I2.punkt(2 / 3, 1, ein=0.5), I2.txt(2 / 3, 50, '2/3', 1, 34, ein=0.5),
                       I2.punkt(0.75, 2, ein=1.4), I2.txt(0.75, 50, '3/4', 2, 34, ein=1.4),
                       I2.txt(2 / 3, -92, '8/12', 1, 30, ein='@Bring+1.6'), I2.txt(0.75, -92, '9/12', 2, 30, ein='@Bring+1.6')])),
         sz('Ein Stück der Geraden',
            'Alle Zahlen von zwei bis fünf bilden ein Intervall. Gehören beide Grenzen dazu, stehen eckige Klammern, die '
            'sich zum Intervall hin öffnen. Als Menge geschrieben: alle x mit zwei kleiner gleich x kleiner gleich fünf.',
            f(r'[\fa{2};\,\fb{5}]', 310, 66, ein='@eckige'),
            f(r'\{x \in \mathbb{R} \mid \fa{2} \leq x \leq \fb{5}\}', 440, 54, ein='@Menge'),
            I3.graf(I3.achse(marken=range(-2, 9))
                    + [dict(I3.band(2, 2.02), ein='@Alle+0.5', bewegung=[['@Alle+0.5', {}], ['@bilden', {'bis': [5, 0]}]])]
                    + I3.klammer(2, '[', 1, ein='@eckige') + I3.klammer(5, ']', 2, ein='@eckige'))),
         sz('Offen',
            'Soll die Fünf nicht mehr dazugehören, dreht sich die Klammer nach aussen. Das Intervall ist rechts offen: Vier '
            'Komma neun neun ist noch drin, fünf selbst nicht mehr. Aus kleiner gleich wird kleiner.',
            f(r'[\fa{2};\,\fb{5}[', 310, 66, ein='@aussen'),
            f(r'\{x \in \mathbb{R} \mid \fa{2} \leq x \lt \fb{5}\}', 440, 54, ein='@kleiner'),
            I3.graf(I3.achse(marken=range(-2, 9)) + [I3.band(2, 5)] + I3.klammer(2, '[', 1)
                    + [dict(t, um=[5, 0], bewegung=[['@dreht', {'drehung': 0}], ['@aussen>', {'drehung': 180}]])
                       for t in I3.klammer(5, ']', 2)]
                    + [I3.punkt(4.99, 5, r=6, h=0, ein='@drin'), I3.txt(4.75, 60, '4.99', 5, 28, ein='@drin')])),
         sz('Ohne Ende',
            'Alle Zahlen ab minus eins haben rechts kein Ende. Dafür steht das Zeichen unendlich. Unendlich ist keine '
            'Zahl und gehört nie dazu: Dort ist die Klammer immer offen.',
            f(r'[\fa{-1};\,+\infty[', 310, 66, ein='@Zeichen'),
            f(r'\{x \in \mathbb{R} \mid x \geq \fa{-1}\}', 440, 54, ein='@Zeichen+1.5'),
            n('bei @\\infty@ immer offen', 320, 'blau', 44, ein='@Dort', x=RX),
            I3.graf(I3.achse(marken=range(-2, 9)) + I3.klammer(-1, '[', 1, ein=0.4)
                    + [dict(I3.band(-1, -0.98), ein='@haben', bewegung=[['@haben', {}], ['@Ende>', {'bis': [8.3, 0]}]])])),
         MERKE('Zum Mitnehmen: Links ist kleiner, auch bei negativen Zahlen. Eine Klammer, die sich zum Intervall hin '
               'öffnet, nimmt die Grenze mit. Öffnet sie sich nach aussen, gehört die Grenze nicht dazu. Und bei '
               'unendlich ist die Klammer immer offen.',
               '@a \\lt b@: @a@ liegt links von @b@|@[a;\\,b]@: Grenzen gehören dazu|'
               '@]a;\\,b[@: Grenzen gehören nicht dazu|bei @\\pm\\infty@ immer offen'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-intervalle'
J1 = rechts(-9.2, 1.2)
J2 = rechts(0.47, 0.74)
J3 = rechts(-4.6, 5.6)
J4 = breit(-5.6, 4.6)
J5 = rechts(-3.6, 6.6)
clip('kontrolle-intervalle', 'Zahlen sehen: Kontrollfragen zu Ordnung und Intervallen',
     'Fünf Fragen: zwei negative Zahlen vergleichen, zwei Brüche vergleichen, ein Intervall aus dem Bild lesen, '
     'die grösste ganze Zahl eines offenen Intervalls, Intervall ohne Ende.',
     ['Ordnungsrelation', 'Intervall', 'Zahlengerade', 'Kontrollfragen'], [
         sz('Frage 1',
            'Minus sieben liegt links von minus vier, also ist minus sieben die kleinere Zahl.',
            f(r'-7 \lt -4', 320, 66, ein='@also'),
            J1.graf(J1.achse(marken=(-8, -6, -4, -2, 0))
                    + [J1.punkt(-7, 1, ein='@liegt'), J1.punkt(-4, 2, ein='@liegt')])),
         sz('Frage 2',
            'Auf Vierzigstel gebracht: vierundzwanzig Vierzigstel und fünfundzwanzig Vierzigstel. Fünf Achtel ist grösser. '
            'Oder dezimal: null Komma sechs und null Komma sechs zwei fünf.',
            f(r'\tfrac{3}{5} = \tfrac{24}{40} \lt \tfrac{25}{40} = \tfrac{5}{8}', 320, 56, ein=1.0),
            f(r'0.6 \lt 0.625', 450, 56, ein='@dezimal'),
            J2.graf(J2.achse(marken=((0.5, '0.5'), (0.6, '0.6'), (0.7, '0.7')), schritt=0.1, klein=0.025)
                    + [J2.punkt(0.6, 1, ein='@gebracht'), J2.txt(0.6, 50, '3/5', 1, 34, ein='@gebracht'),
                       J2.punkt(0.625, 2, ein='@gebracht'), J2.txt(0.655, 50, '5/8', 2, 34, ein='@gebracht')])),
         sz('Frage 3',
            'Die linke Klammer öffnet sich nach aussen: Minus zwei gehört nicht dazu. Die rechte öffnet sich zum Intervall '
            'hin: Drei gehört dazu.',
            f(r']{-2};\,3]', 320, 66, ein=1.2),
            f(r'\{x \in \mathbb{R} \mid -2 \lt x \leq 3\}', 450, 48, ein='@rechte'),
            J3.graf(J3.achse(marken=(-4, -2, 0, 2, 4)) + [J3.band(-2, 3)] + J3.klammer(-2, ']', 1) + J3.klammer(3, ']', 2))),
         sz('Frage 4',
            'Das Intervall ist rechts offen: Die Zwei gehört nicht dazu. Die grösste ganze Zahl darin ist die Eins.',
            f(r']{-4};\,2[', 320, 66, ein=1.0),
            J4.graf(J4.achse(marken=(-4, -2, 0, 2, 4))
                    + [dict(J4.band(-4, 2), ein=1.2)] + J4.klammer(-4, ']', 1, ein=1.2) + J4.klammer(2, '[', 2, ein=1.2)
                    + [J4.punkt(1, 5, r=12, ein='@grösste'), J4.txt(1, 60, '1', 5, 34, ein='@grösste')])),
         sz('Frage 5',
            'Kleiner als vier: Die Vier gehört nicht dazu, die Klammer ist offen. Und bei unendlich ist sie immer offen.',
            f(r']{-\infty};\,4[', 320, 66, ein=1.0),
            J5.graf(J5.achse(marken=(-2, 0, 2, 4, 6))
                    + [dict(J5.band(-3.5, 4), ein='@Klammer')] + J5.klammer(4, '[', 2, ein='@Klammer'))),
         MERKE('Zum Mitnehmen: Kleiner heisst weiter links. Die Klammer zeigt, ob die Grenze dazugehört. Und unendlich '
               'gehört nie dazu.',
               'kleiner = weiter links|Klammer zum Intervall hin: Grenze gehört dazu|bei @\\pm\\infty@ immer offen'),
     ], [
         wahl('Frage 1', 'Welches Zeichen gehört zwischen −7 und −4?',
              ['−7 < −4', '−7 > −4', '−7 = −4'], 0,
              {0: 'Ja.',
               1: 'Wo liegt −7 auf der Zahlengeraden: links oder rechts von −4?',
               2: 'Die beiden Zahlen liegen an verschiedenen Orten.'},
              sprich='Welches Zeichen gehört zwischen minus sieben und minus vier?',
              rueck_sprich={1: 'Wo liegt minus sieben auf der Zahlengeraden: links oder rechts von minus vier?'}),
         wahl('Frage 2', 'Was ist grösser: 3/5 oder 5/8?',
              ['5/8', '3/5', 'Beide sind gleich gross.'], 0,
              {0: 'Ja.',
               1: 'Bring beide auf denselben Nenner, zum Beispiel 40.',
               2: 'Rechne nach: 3 : 5 und 5 : 8 als Dezimalzahl.'},
              sprich='Was ist grösser: drei Fünftel oder fünf Achtel?',
              rueck_sprich={1: 'Bring beide auf denselben Nenner, zum Beispiel vierzig.',
                            2: 'Rechne nach: drei geteilt durch fünf und fünf geteilt durch acht als Dezimalzahl.'}),
         wahl('Frage 3', 'Im Bild ist ein Intervall markiert. Wie heisst es?',
              [']−2; 3]', '[−2; 3[', '[−2; 3]'], 0,
              {0: 'Ja.',
               1: 'Schau die Klammern im Bild an: Welche öffnet sich zum Intervall hin?',
               2: 'Die linke Klammer öffnet sich nach aussen. Gehört −2 dann dazu?'},
              sprich='Im Bild ist ein Intervall markiert. Wie heisst es?',
              rueck_sprich={2: 'Die linke Klammer öffnet sich nach aussen. Gehört minus zwei dann dazu?'}),
         klick('Frage 4', 'Tipp die grösste ganze Zahl an, die im Intervall ]−4; 2[ liegt.',
               [1, 0], 'Getroffen: 1.',
               [{'bei': [2, 0], 'text': 'Die 2 gehört nicht dazu: Die Klammer ist offen.',
                 'sprich': 'Die Zwei gehört nicht dazu: Die Klammer ist offen.'},
                {'bei': [-3, 0], 'text': 'Das ist die kleinste ganze Zahl im Intervall. Gesucht ist die grösste.',
                 'sprich': 'Das ist die kleinste ganze Zahl im Intervall. Gesucht ist die grösste.'}],
               NICHT_GANZ, sprich='Tipp die grösste ganze Zahl an, die im angezeigten Intervall liegt.',
               falsch_sprich=NICHT_GANZ, tol=[0.45, 8]),
         wahl('Frage 5', 'Alle reellen Zahlen, die kleiner als 4 sind: Welches Intervall ist das?',
              [']−∞; 4[', ']−∞; 4]', '[−∞; 4['], 0,
              {0: 'Ja.',
               1: 'Kleiner als 4 heisst: Die 4 selbst gehört nicht dazu.',
               2: 'Unendlich ist keine Zahl. Kann es zum Intervall gehören?'},
              sprich='Alle reellen Zahlen, die kleiner als vier sind: Welches Intervall ist das?',
              rueck_sprich={1: 'Kleiner als vier heisst: Die Vier selbst gehört nicht dazu.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# 7 − (−2) = 9 ist das Startbeispiel der Themenseite (Animation «Plus und Minus als Pfeile»).
CLIP = 'vorzeichen'
V = ZG(-9.7, 9.7)
VM = [(-9, -6, -3, 0, 3, 6, 9)]
clip('vorzeichen', 'Zahlen sehen: Vorzeichen — Richtung und Schritt',
     'Zahlen als Pfeile auf der Zahlengeraden: Plus folgt dem Pfeil, Minus kehrt ihn um; warum minus mal minus plus '
     'gibt; der Betrag als Abstand.',
     ['Vorzeichen', 'negative Zahlen', 'Vorzeichenregeln', 'Betrag', 'Abstand'], [
         sz('Richtung',
            'Jede Zahl ausser der Null hat ein Vorzeichen und einen Betrag. Plus vier zeigt nach rechts, minus vier zeigt '
            'nach links. Der Betrag ist die Länge des Pfeils, also der Abstand zur Null: beide Male vier.',
            titel('Richtung und Schritt', 270, 70),
            f(r'|\fa{+4}| = |\fb{{-4}}| = \fc{4}', 420, 62, ein='@Länge'),
            V.graf(V.achse(marken=range(-9, 10, 3))
                   + V.pfeil_w(0, 4, 50, 1, '@Plus', '@rechts>') + [V.txt(2, 92, '+4', 1, 36, ein='@rechts>')]
                   + V.pfeil_w(0, -4, 50, 2, '@minus', '@links>') + [V.txt(-2, 92, '−4', 2, 36, ein='@links>')])),
         sz('Plus folgt dem Pfeil',
            'Addieren heisst: dem Pfeil der Zahl folgen. Fünf plus minus acht: Starte bei fünf und geh acht nach links. Du '
            'landest bei minus drei. Plus eine negative Zahl ist dasselbe wie abziehen.',
            f(r'\fa{5} + \fb{(-8)}', 300, 62, ein=0.5),
            f(r'= \fa{5} - \fb{8} = \fc{-3}', 420, 62, ein='@landest'),
            n('plus eine negative Zahl|= abziehen', 310, 'blau', 44, ein='@dasselbe', x=RX),
            V.graf(V.achse(marken=range(-9, 10, 3))
                   + [V.punkt(5, 1, ein='@Starte'), V.txt(5, -92, 'Start 5', 1, 30, ein='@Starte')]
                   + V.pfeil_w(5, -3, 50, 2, '@geh', '@links>') + [V.txt(1, 92, '−8', 2, 36, ein='@links>')]
                   + [V.punkt(-3, 3, ein='@landest'), V.txt(-3, -92, 'Ziel −3', 3, 30, ein='@landest')])),
         sz('Minus kehrt um',
            'Subtrahieren kehrt die Richtung um. Sieben minus minus zwei: Die Zahl minus zwei zeigt nach links. Das Minus '
            'davor dreht den Pfeil um, nach rechts. Du landest bei neun. Minus eine negative Zahl ist dasselbe wie '
            'dazuzählen.',
            f(r'\fa{7} - \fb{(-2)}', 300, 62, ein=0.5),
            f(r'= \fa{7} + \fb{2} = \fc{9}', 420, 62, ein='@landest'),
            n('minus eine negative Zahl|= dazuzählen', 310, 'blau', 44, ein='@dasselbe', x=RX),
            V.graf(V.achse(marken=range(-9, 10, 3))
                   + [V.punkt(7, 1, ein=0.5), V.txt(7, -92, 'Start 7', 1, 30, ein=0.5)]
                   + [dict(t, ein='@zeigt') for t in V.pfeil(7, 5, 100, 2, dicke=4, gestrichelt=True)]
                   + [V.txt(5.4, 138, 'die Zahl −2', 2, 28, ein='@zeigt')]
                   + [dict(t, ein='@dreht', um=[7, 50 * V.P], bewegung=[['@dreht', {'drehung': 0}], ['@um#2>+0.4', {'drehung': 180}]])
                      for t in V.pfeil(7, 5, 50, 2)]
                   + [V.punkt(9, 3, ein='@landest'), V.txt(9.0, -92, 'Ziel 9', 3, 30, ein='@landest')])),
         sz('Minus mal minus',
            'Und beim Multiplizieren? Schau auf das Muster. Drei mal minus zwei ist minus sechs. Zwei mal minus zwei ist '
            'minus vier. Eins mal minus zwei ist minus zwei. Null mal minus zwei ist null. Jede Zeile wächst um zwei. '
            'Also geht es so weiter: Minus eins mal minus zwei ist plus zwei. Minus mal minus gibt plus.',
            f(r'3 \cdot (-2) = -6', 250, 46, ein='@mal-0.4'),
            f(r'2 \cdot (-2) = -4', 318, 46, ein='@mal#2-0.4'),
            f(r'1 \cdot (-2) = -2', 386, 46, ein='@mal#3-0.4'),
            f(r'0 \cdot (-2) = 0', 454, 46, ein='@mal#4-0.4'),
            f(r'\fb{(-1)} \cdot \fb{(-2)} = \fc{+2}', 522, 46, ein='@mal#5-0.6'),
            n('jede Zeile: @+2@', 300, 'blau', 44, ein='@Jede', x=RX),
            n('minus mal minus gibt plus', 420, 'blau', 44, ein='@gibt', x=RX),
            V.graf(V.achse(marken=range(-9, 10, 3))
                   + [V.punkt(-6, 3, ein='@mal-0.4', bewegung=[['@mal#2-0.9', {}], ['@mal#2-0.4', {'m': [-4, 0]}], ['@mal#3-0.9', {}],
                                                              ['@mal#3-0.4', {'m': [-2, 0]}], ['@mal#4-0.9', {}], ['@mal#4-0.4', {'m': [0, 0]}],
                                                              ['@mal#5-1.1', {}], ['@mal#5-0.6', {'m': [2, 0]}]])]
                   + [V.ring(x, 5, r=9, ein=t) for x, t in ((-6, '@mal#2-0.4'), (-4, '@mal#3-0.4'), (-2, '@mal#4-0.4'), (0, '@mal#5-0.6'))])),
         sz('Abstand',
            'Der Betrag misst auch den Abstand zweier Zahlen. Von minus drei bis zwei sind es fünf Schritte. Gerechnet: '
            'der Betrag von minus drei minus zwei. Ein Abstand ist nie negativ.',
            f(r'|\fa{-3} - \fb{2}| = |{-5}| = \fc{5}', 320, 62, ein='@Gerechnet'),
            V.graf(V.achse(marken=range(-9, 10, 3))
                   + [V.punkt(-3, 1, ein=0.4), V.txt(-3, -92, '−3', 1, 32, ein=0.4), V.punkt(2, 2, ein=0.4), V.txt(2, -92, '2', 2, 32, ein=0.4)]
                   + [dict(t, ein='@Von') for t in V.pfeil(-3, 2, 50, 3)]
                   + [dict(art='vieleck', punkte=V._spitze(-3, 50 * V.P, -1), farbe=3, fuellung=1, dicke=1, ein='@Von'),
                      V.txt(-0.5, 94, '5', 3, 38, ein='@Schritte')])),
         MERKE('Zum Mitnehmen: Plus folgt dem Pfeil der Zahl, Minus kehrt ihn um. Beim Multiplizieren und Dividieren '
               'geben gleiche Vorzeichen plus, verschiedene minus. Und der Betrag ist ein Abstand, nie negativ.',
               '@a + (-b) = a - b@|@a - (-b) = a + b@|gleiche Vorzeichen: @+@, verschiedene: @-@|'
               '@|a - b|@: Abstand von @a@ und @b@'),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-vorzeichen'
L1 = rechts(-10.8, 10.8)
L5 = rechts(-8.8, 12.8)          # alle drei Angebote (7, −7, 11) liegen im Fenster
L3 = breit(-9.5, 7.5)
LM = (-10, -5, 0, 5, 10)
clip('kontrolle-vorzeichen', 'Zahlen sehen: Kontrollfragen zu Vorzeichen und Betrag',
     'Fünf Fragen: −4 + 9, 6 − (−3), das Ziel von −2 − 5 auf der Zahlengeraden, drei negative Faktoren, |2 − 9|.',
     ['Vorzeichen', 'Vorzeichenregeln', 'Betrag', 'Kontrollfragen'], [
         sz('Frage 1',
            'Start bei minus vier, dann neun nach rechts: über die Null hinaus bis fünf.',
            f(r'-4 + 9 = \fc{5}', 320, 62, ein='@bis'),
            L1.graf(L1.achse(marken=LM) + [L1.punkt(-4, 1, ein=1.0)] + L1.pfeil_w(-4, 5, 46, 2, '@dann', '@rechts>')
                    + [L1.punkt(5, 3, ein='@bis')])),
         sz('Frage 2',
            'Minus drei zeigt nach links. Das Minus davor kehrt die Richtung um: drei nach rechts. Sechs plus drei gibt neun.',
            f(r'6 - (-3) = 6 + 3 = \fc{9}', 320, 58, ein='@kehrt+1.6'),
            L1.graf(L1.achse(marken=LM) + [L1.punkt(6, 1, ein=1.0)]
                    + [dict(t, ein='@zeigt') for t in L1.pfeil(6, 3, 90, 2, dicke=4, gestrichelt=True)]
                    + L1.pfeil_w(6, 9, 46, 2, '@kehrt', '@rechts>') + [L1.punkt(9, 3, ein='@gibt')])),
         sz('Frage 3',
            'Von minus zwei aus fünf nach links: Du landest bei minus sieben.',
            f(r'-2 - 5 = \fc{-7}', 320, 62, ein='@landest'),
            L3.graf(L3.achse(marken=(-8, -6, -4, -2, 0, 2, 4, 6)) + [L3.punkt(-2, 1), L3.txt(-2, -92, 'Start', 1, 30)]
                    + L3.pfeil_w(-2, -7, 46, 2, '@aus+0.2', '@links>') + [L3.punkt(-7, 3, ein='@landest')])),
         sz('Frage 4',
            'Drei Minuszeichen, eine ungerade Anzahl: Das Ergebnis ist negativ. Drei mal vier mal eins ist zwölf, also '
            'minus zwölf.',
            f(r'(-3) \cdot (-4) = 12', 300, 58, ein=1.0),
            f(r'12 \cdot (-1) = \fc{-12}', 420, 58, ein='@negativ')),
         sz('Frage 5',
            'Zwei minus neun ist minus sieben. Der Betrag davon ist sieben: der Abstand zwischen zwei und neun.',
            f(r'|2 - 9| = |{-7}| = \fc{7}', 320, 62, ein=1.0),
            L5.graf(L5.achse(marken=(-8, -4, 0, 4, 8, 12)) + [L5.punkt(2, 1, ein=1.2), L5.punkt(9, 2, ein=1.2)]
                    + [dict(t, ein='@Abstand') for t in L5.pfeil(2, 9, 46, 3)]
                    + [dict(art='vieleck', punkte=L5._spitze(2, 46 * L5.P, -1), farbe=3, fuellung=1, dicke=1, ein='@Abstand'),
                       L5.txt(5.5, 88, '7', 3, 36, ein='@Abstand')])),
         MERKE('Zum Mitnehmen: Bei Plus und Minus auf der Zahlengeraden gehen. Bei Mal und Geteilt die Minuszeichen '
               'zählen. Und ein Betrag ist nie negativ.',
               'Plus und Minus: auf der Zahlengeraden gehen|Mal und Geteilt: Minuszeichen zählen|Betrag: nie negativ'),
     ], [
         wahl('Frage 1', 'Wie viel gibt −4 + 9?',
              ['5', '−13', '−5'], 0,
              {0: 'Ja.',
               1: 'Das Plus heisst: von −4 aus 9 nach rechts.',
               2: 'Von −4 aus 9 nach rechts: Du kommst über die Null hinaus.'},
              sprich='Wie viel gibt minus vier plus neun?',
              rueck_sprich={1: 'Das Plus heisst: von minus vier aus neun nach rechts.',
                            2: 'Von minus vier aus neun nach rechts: Du kommst über die Null hinaus.'}),
         wahl('Frage 2', '6 − (−3): Was kommt heraus?',
              ['9', '3', '−9'], 0,
              {0: 'Ja.',
               1: 'Das wäre 6 − 3. Hier wird eine negative Zahl abgezogen.',
               2: 'Start ist 6, rechts der Null. Wohin dreht das Minus den Pfeil von −3?'},
              sprich='Sechs minus minus drei: Was kommt heraus?',
              rueck_sprich={1: 'Das wäre sechs minus drei. Hier wird eine negative Zahl abgezogen.',
                            2: 'Start ist sechs, rechts der Null. Wohin dreht das Minus den Pfeil von minus drei?'}),
         klick('Frage 3', 'Start bei −2, dann 5 abziehen: Tipp das Ziel an.',
               [-7, 0], 'Getroffen: −7.',
               [{'bei': [3, 0], 'text': 'Das wäre −2 + 5. Abziehen heisst: nach links.',
                 'sprich': 'Das wäre minus zwei plus fünf. Abziehen heisst: nach links.'},
                {'bei': [7, 0], 'text': '«Minus und minus gibt plus» gilt hier nicht: Von −2 aus fünf nach links.',
                 'sprich': 'Minus und minus gibt plus gilt hier nicht: Von minus zwei aus fünf nach links.'}],
               NICHT_GANZ, sprich='Start bei minus zwei, dann fünf abziehen: Tipp das Ziel an.',
               falsch_sprich=NICHT_GANZ, tol=[0.49, 20]),
         wahl('Frage 4', '(−3) · (−4) · (−1): Welches Ergebnis stimmt?',
              ['−12', '12', '−8'], 0,
              {0: 'Ja.',
               1: 'Zähl die Minuszeichen. Ist ihre Anzahl gerade oder ungerade?',
               2: 'Hier wird multipliziert, nicht addiert.'},
              sprich='Minus drei mal minus vier mal minus eins: Welches Ergebnis stimmt?'),
         wahl('Frage 5', 'Der Betrag |2 − 9| ist gleich …',
              ['7', '−7', '11'], 0,
              {0: 'Ja.',
               1: 'Ein Betrag ist ein Abstand. Kann ein Abstand negativ sein?',
               2: 'Rechne zuerst aus, was zwischen den Betragsstrichen steht.'},
              sprich='Wie gross ist der Betrag von zwei minus neun?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# 2 + 3 · 4 = 14: Beispiel des TI-Clips der Themenseite; 20 − 3 · (4 − 7) = 29: Themenseite A3; −3² = −9, 2 · 3² = 18,
# 8 : 4 · 2: Themenseite 1.1 (Hierarchie); 2/3 + 1/4, 3/5 · 10/9, 4/7 : 2/3: Bruchregeln der Themenseite 1.2.
CLIP = 'hierarchie'
H1 = ZG(-1.6, 22.6)
HB = ZG(-0.08, 1.12, hoehe=330, y=610, ab=0.5)       # Bruchstreifen: Fenster 0 … 1


def leiter(aktiv, text_unten=None):
    """Vier Stufen rechts: Klammer, Potenz, Punkt, Strich. `aktiv` = {Stufe: (ein, aus)} hebt eine Stufe hervor."""
    namen = ['1  Klammern  ( )', '2  Potenzen  a²', '3  Punkt  ·  :', '4  Strich  +  −']
    T = []
    for i, nm in enumerate(namen):
        y1 = 6.3 - i * 1.5
        T.append(rechteck(1.0, y1 - 1.2, 9.0, y1, 5, 0, 3))
        if i in aktiv:
            T.append(rechteck(1.0, y1 - 1.2, 9.0, y1, 2, 0.28, 5, ein=aktiv[i][0], **({'aus': aktiv[i][1]} if aktiv[i][1] else {})))
        T.append(dict(art='text', bei=[5.0, y1 - 0.6], text=nm, farbe=5, groesse=34, kursiv=False))
    if text_unten:
        T.append(dict(art='text', bei=[5.0, 0.0], text=text_unten[0], farbe=2, groesse=30, ein=text_unten[1]))
    return dict(typ='graf', x=RX, y=230, breite=760, hoehe=560, abstand=0, anim='fade', ein=0.05, xbereich=[0, 10],
                ybereich=[-0.6, 6.768], achsen=False, raster=False, pfeile=False, tippbar=True, kurven=[], geraden=[],
                punkte=[], figuren=T)


def streifen(Z, teile):
    """Rahmen des Bruchstreifens von 0 bis 1 samt Beschriftung."""
    P = Z.P
    return ([rechteck(0, 20 * P, 1, 80 * P, 5, 0, 3), Z.txt(0, -14, '0', 5, 30), Z.txt(1, -14, '1', 5, 30)] + list(teile))


clip('hierarchie', 'Zahlen sehen: Was zuerst? Die Hierarchie der Operationen',
     'Klammer vor Potenz vor Punkt vor Strich, auf gleicher Stufe von links nach rechts; dazu die Bruchregeln für '
     'plus, mal und geteilt.',
     ['Hierarchie der Operationen', 'Punkt vor Strich', 'Klammern', 'Potenz', 'Bruchrechnen'], [
         sz('Punkt vor Strich',
            'Zwei plus drei mal vier. Wer einfach von links nach rechts rechnet, erhält zwanzig und liegt falsch. Die '
            'Malrechnung bindet stärker: Drei mal vier ist ein Block, zwölf. Erst dann kommt zwei plus zwölf, das gibt '
            'vierzehn. Punkt vor Strich.',
            titel('Was zuerst?', 270, 70),
            f(r'\fa{2} + \fb{3 \cdot 4}', 400, 62, ein=0.4),
            *kette([(r'= \fa{2} + \fb{12}', '@Block'), (r'= \fc{14}', '@gibt')], 510, 60),
            f(r'\fd{2 + 3 \cdot 4 = 20}', 400, 54, ein='@erhält', x=RX),
            n('Punkt vor Strich', 510, 'blau', 48, ein='@Punkt', x=RX),
            H1.graf(H1.achse(marken=range(0, 23, 2))
                    + [dict(H1.ring(20, 4), ein='@erhält', aus='@Malrechnung'), H1.txt(20, 60, 'falsch', 4, 30, ein='@erhält', aus='@Malrechnung')]
                    + H1.pfeil_w(0, 2, 50, 1, '@Malrechnung-0.6', '@Malrechnung')
                    + H1.pfeil_w(2, 6, 50, 2, '@bindet', '@bindet+0.5') + H1.pfeil_w(6, 10, 50, 2, '@bindet+0.6', '@bindet+1.1')
                    + H1.pfeil_w(10, 14, 50, 2, '@bindet+1.2', '@bindet+1.7')
                    + [H1.txt(8, 96, '3 · 4', 2, 34, ein='@Block'), H1.punkt(14, 3, ein='@gibt'), H1.txt(14, -92, '14', 3, 34, ein='@gibt')])),
         sz('Klammern',
            'Soll zuerst addiert werden, braucht es eine Klammer. Klammern kommen vor allem anderen. Zwanzig minus drei mal '
            'Klammer vier minus sieben: Die Klammer gibt minus drei. Drei mal minus drei ist minus neun. Und zwanzig '
            'minus minus neun ist neunundzwanzig.',
            f(r'20 - 3 \cdot \fb{(4 - 7)}', 280, 54, ein='@kommen'),
            f(r'= 20 - \fb{3 \cdot (-3)}', 380, 54, ein='@gibt'),
            f(r'= 20 - \fb{(-9)}', 480, 54, ein='@mal#2'),
            f(r'= 20 + 9 = \fc{29}', 580, 54, ein='@Und+1.2'),
            leiter({0: ('@kommen', '@mal#2'), 2: ('@mal#2', '@Und'), 3: ('@Und', None)})),
         sz('Potenzen',
            'Potenzen kommen vor der Punktrechnung. Zwei mal drei hoch zwei ist zwei mal neun, also achtzehn. Und Achtung '
            'beim Minus: Minus drei hoch zwei heisst minus, drei mal drei, also minus neun. Erst eine Klammer nimmt das '
            'Minus mit ins Quadrat: Das gibt neun.',
            *kette([(r'2 \cdot \fb{3^2}', '@hoch-0.8'), (r'= 2 \cdot \fb{9}', '@ist'), (r'= \fc{18}', '@also')], 290),
            *kette([(r'-\fb{3^2}', '@Achtung'), (r'= -(3 \cdot 3)', '@heisst'), (r'= \fc{-9}', '@also#2')], 410),
            *kette([(r'\fb{(-3)^2} = (-3) \cdot (-3)', '@Erst'), (r'= \fc{9}', '@gibt')], 530),
            leiter({1: ('@Potenzen', '@Erst'), 0: ('@Erst', None)})),
         sz('Gleiche Stufe',
            'Stehen nur Operationen derselben Stufe da, rechnest du von links nach rechts. Acht geteilt durch vier mal zwei '
            'ist zwei mal zwei, also vier, nicht eins.',
            *kette([(r'\fb{8 : 4} \cdot 2', '@geteilt-0.5'), (r'= \fb{2} \cdot 2', '@ist'), (r'= \fc{4}', '@also')], 320, 58),
            f(r'\fd{8 : 4 \cdot 2 = 1}', 450, 52, ein='@nicht'),
            leiter({2: ('@Stufe', None)}, ('gleiche Stufe: von links nach rechts →', '@links'))),
         sz('Brüche addieren',
            'Dieselben Regeln gelten für Brüche. Zusammenzählen kannst du nur gleich grosse Stücke. Zwei Drittel sind acht '
            'Zwölftel, ein Viertel sind drei Zwölftel. Zusammen elf Zwölftel.',
            f(r'\fa{\tfrac{2}{3}} + \fb{\tfrac{1}{4}}', 310, 60, ein='@Zusammenzählen'),
            f(r'= \fa{\tfrac{8}{12}} + \fb{\tfrac{3}{12}} = \fc{\tfrac{11}{12}}', 440, 60, ein='@sind#2+0.9'),
            HB.graf(streifen(HB, [
                rechteck(0, 20 * HB.P, 2 / 3, 80 * HB.P, 1, 0.45, 3, ein='@Zusammenzählen'),
                rechteck(0, 100 * HB.P, 0.25, 160 * HB.P, 2, 0.5, 3, ein='@Zusammenzählen',
                         bewegung=[['@Zusammen#2', {}],
                                   ['@Zusammen#2+1.0', {'punkte': [[2 / 3, 20 * HB.P], [11 / 12, 20 * HB.P], [11 / 12, 80 * HB.P], [2 / 3, 80 * HB.P]]}]])]
                + [strecke((k / 3, 20 * HB.P), (k / 3, 80 * HB.P), 5, 3, aus='@sind') for k in (1, 2)]
                + [strecke((k / 12, 20 * HB.P), (k / 12, 80 * HB.P), 5, 2, ein='@sind') for k in range(1, 12)]
                + [strecke((k / 12, 100 * HB.P), (k / 12, 160 * HB.P), 5, 2, ein='@sind#2', aus='@Zusammen#2') for k in (1, 2)]
                + [HB.txt(11 / 12, -14, '11/12', 3, 32, ein='@Zusammen#2+1.0')]))),
         sz('Mal und geteilt',
            'Multiplizieren: Zähler mal Zähler, Nenner mal Nenner, dann kürzen. Drei Fünftel mal zehn Neuntel gibt dreissig '
            'Fünfundvierzigstel, gekürzt zwei Drittel. Dividieren: mit dem Kehrwert multiplizieren. Vier Siebtel durch '
            'zwei Drittel ist vier Siebtel mal drei Halbe, also sechs Siebtel.',
            *kette([(r'\tfrac{3}{5} \cdot \tfrac{10}{9}', '@Zähler'), (r'= \tfrac{3 \cdot 10}{5 \cdot 9} = \tfrac{30}{45}', '@gibt'),
                    (r'= \fc{\tfrac{2}{3}}', '@gekürzt')], 330, 60),
            *kette([(r'\tfrac{4}{7} : \fb{\tfrac{2}{3}}', '@Dividieren'), (r'= \tfrac{4}{7} \cdot \fb{\tfrac{3}{2}}', '@ist'),
                    (r'= \tfrac{12}{14} = \fc{\tfrac{6}{7}}', '@also')], 540, 60),
            n('Kehrwert: Zähler und Nenner tauschen', 690, 'blau', 44, ein='@Kehrwert')),
         MERKE('Zum Mitnehmen: Klammer vor Potenz vor Punkt vor Strich, auf gleicher Stufe von links nach rechts. Brüche '
               'vor dem Addieren auf den Hauptnenner bringen. Und durch einen Bruch teilen heisst: mit dem Kehrwert '
               'multiplizieren.',
               '1. Klammern   2. Potenzen|3. Punkt: @\\cdot@ und @:@   4. Strich: @+@ und @-@|gleiche Stufe: von links nach rechts|'
               'Brüche addieren: Hauptnenner|durch einen Bruch teilen: mal Kehrwert', 42),
         jetzt_du('rechenweg'),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-hierarchie'
HK = ZG(-0.1, 1.1, breite=760, hoehe=300, x=RX, y=330, ab=0.4)
clip('kontrolle-hierarchie', 'Zahlen sehen: Kontrollfragen zur Hierarchie und zu Brüchen',
     'Fünf Fragen: Punkt vor Strich, Potenz und Vorzeichen, gleiche Stufe von links nach rechts, zwei Brüche addieren, '
     'durch einen Bruch teilen.',
     ['Hierarchie der Operationen', 'Punkt vor Strich', 'Bruchrechnen', 'Kontrollfragen'], [
         sz('Frage 1',
            'Punkt vor Strich: zuerst zwei mal fünf, das ist zehn. Dann zwölf minus zehn: zwei.',
            f(r'12 - \fb{2 \cdot 5} = 12 - \fb{10} = \fc{2}', 320, 58, ein=1.0)),
         sz('Frage 2',
            'Mit Klammer wird minus fünf mit sich selbst multipliziert: fünfundzwanzig. Ohne Klammer kommt die Potenz vor '
            'dem Vorzeichen: minus fünfundzwanzig.',
            f(r'(-5)^2 = (-5) \cdot (-5) = \fc{25}', 300, 56, ein=1.0),
            f(r'-5^2 = -(5 \cdot 5) = \fc{-25}', 430, 56, ein='@Ohne')),
         sz('Frage 3',
            'Gleiche Stufe, also von links nach rechts: achtzehn durch drei ist sechs, mal zwei gibt zwölf.',
            f(r'\fb{18 : 3} \cdot 2 = \fb{6} \cdot 2 = \fc{12}', 320, 58, ein=1.0)),
         sz('Frage 4',
            'Ein Halb sind zwei Viertel. Zwei Viertel und ein Viertel sind drei Viertel.',
            f(r'\tfrac{1}{2} + \tfrac{1}{4} = \tfrac{2}{4} + \tfrac{1}{4} = \fc{\tfrac{3}{4}}', 320, 56, ein=1.0),
            HK.graf(streifen(HK, [
                rechteck(0, 20 * HK.P, 0.5, 80 * HK.P, 1, 0.45, 3),
                rechteck(0, 100 * HK.P, 0.25, 160 * HK.P, 2, 0.5, 3,
                         bewegung=[['@und', {}], ['@und+1.0', {'punkte': [[0.5, 20 * HK.P], [0.75, 20 * HK.P], [0.75, 80 * HK.P], [0.5, 80 * HK.P]]}]]),
                HK.txt(0.25, 36, '1/2', 5, 30, aus='@sind'), HK.txt(0.32, 118, '1/4', 2, 30, aus='@und')]
                + [strecke((k / 4, 20 * HK.P), (k / 4, 80 * HK.P), 5, 2, ein='@sind') for k in (1, 2, 3)]
                + [HK.txt(0.75, -14, '3/4', 3, 30, ein='@und+1.0')]))),
         sz('Frage 5',
            'Durch ein Halb teilen heisst mit zwei multiplizieren. Drei Viertel mal zwei sind sechs Viertel, gekürzt drei '
            'Halbe.',
            f(r'\tfrac{3}{4} : \fb{\tfrac{1}{2}} = \tfrac{3}{4} \cdot \fb{\tfrac{2}{1}} = \tfrac{6}{4} = \fc{\tfrac{3}{2}}', 320, 56, ein=1.0)),
         MERKE('Zum Mitnehmen: Klammer, Potenz, Punkt, Strich. Auf gleicher Stufe von links nach rechts. Brüche erst '
               'gleichnamig machen, dann addieren. Und teilen heisst mit dem Kehrwert multiplizieren.',
               'Klammer, Potenz, Punkt, Strich|gleiche Stufe: von links nach rechts|Brüche addieren: erst gleichnamig|'
               'teilen: mal Kehrwert'),
     ], [
         wahl('Frage 1', 'Wie viel gibt 12 − 2 · 5?',
              ['2', '50', '−2'], 0,
              {0: 'Ja.',
               1: 'Das ist (12 − 2) · 5. Welche Rechnung kommt ohne Klammer zuerst?',
               2: '2 · 5 = 10 stimmt. Dann 12 − 10, nicht 10 − 12.'},
              sprich='Wie viel gibt zwölf minus zwei mal fünf?',
              rueck_sprich={1: 'Das wäre, in Klammern, zwölf minus zwei, mal fünf. Welche Rechnung kommt ohne Klammer zuerst?',
                            2: 'Zwei mal fünf ist zehn, das stimmt. Dann zwölf minus zehn, nicht zehn minus zwölf.'}),
         wahl('Frage 2', '(−5)² und −5²: Was stimmt?',
              ['(−5)² = 25 und −5² = −25', 'Beide sind 25.', 'Beide sind −25.'], 0,
              {0: 'Ja.',
               1: 'Ohne Klammer gehört das Minus nicht zur Basis. Was wird dann quadriert?',
               2: 'In (−5)² steht (−5) · (−5). Welches Vorzeichen hat das?'},
              sprich='Minus fünf in Klammern hoch zwei, und minus fünf hoch zwei ohne Klammer: Was stimmt?',
              rueck_sprich={2: 'Mit Klammer steht da: minus fünf mal minus fünf. Welches Vorzeichen hat das?'}),
         wahl('Frage 3', '18 : 3 · 2 — welches Ergebnis ist richtig?',
              ['12', '3', '9'], 0,
              {0: 'Ja.',
               1: 'Geteilt und mal stehen auf derselben Stufe. In welcher Richtung wird dann gerechnet?',
               2: 'Rechne Schritt für Schritt von links: zuerst 18 : 3.'},
              sprich='Achtzehn geteilt durch drei mal zwei: Welches Ergebnis ist richtig?',
              rueck_sprich={2: 'Rechne Schritt für Schritt von links: zuerst achtzehn geteilt durch drei.'}),
         wahl('Frage 4', 'Das Bild zeigt 1/2 und 1/4. Wie gross ist ihre Summe?',
              ['3/4', '2/6', '1/6'], 0,
              {0: 'Ja.',
               1: 'Zähler plus Zähler und Nenner plus Nenner? 2/6 wäre weniger als 1/2 allein.',
               2: 'Schau ins Bild: Ist die Summe kleiner als jedes der beiden Stücke?'},
              sprich='Das Bild zeigt ein Halb und ein Viertel. Wie gross ist ihre Summe?',
              rueck_sprich={1: 'Zähler plus Zähler und Nenner plus Nenner? Zwei Sechstel wären weniger als ein Halb allein.'}),
         wahl('Frage 5', '3/4 : 1/2 — was kommt heraus?',
              ['3/2', '3/8', '2/3'], 0,
              {0: 'Ja.',
               1: 'Das ist 3/4 · 1/2. Beim Dividieren wird mit dem Kehrwert multipliziert.',
               2: 'Umgekehrt wird nur der zweite Bruch.'},
              sprich='Drei Viertel geteilt durch ein Halb: Was kommt heraus?',
              rueck_sprich={1: 'Das ist drei Viertel mal ein Halb. Beim Dividieren wird mit dem Kehrwert multipliziert.'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('\nInterpolierte Anker (Whisper schrieb das Wort anders):')
    for u in UNAUFGELOEST:
        print('  ', u)
