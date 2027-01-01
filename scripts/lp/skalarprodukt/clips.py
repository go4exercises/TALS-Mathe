"""Erzeugt die zehn Drehbücher des Leitprogramms Skalarprodukt (SP 4.3b, 27.12.2026).

  python3 scripts/lp/skalarprodukt/clips.py

Schreibt clips/s4-3b-lp-*.json. Danach vertonen und bauen (README.md). Das Skript darf auch nach der
Vertonung wieder laufen: Wo Szenenname und Sprechertext gleich geblieben sind, rettet es die gemessene
`dauer`; nur Szenen mit neuem Text brauchen danach `build-clip-ton.py --szenen …`.

Aufbau und Bausteine wie in scripts/lp/funktionen-transformationen/clips.py (Bild rechts, Formeln links,
Theme begreifbar-schlicht, Ankermaschine '@wort', '@wort#2', '@wort+0.6', '@wort>' über wortzeiten.json).
Nie auf ein Zahlwort ankern — Whisper schreibt Zahlen als Ziffern. Ein Anker trifft das ERSTE Wort der Szene,
das so beginnt («@sich» träfe «lässt sich»): bei jedem Anker den Text davor lesen.

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = der erste Vektor (a, Weg s)                                    \\fa{…}
  2 orange = der zweite Vektor (b, Kraft F), Kandidaten einer Klickfrage    \\fb{…}
  3 grün   = Schatten in Richtung von a, Ergebnis, Winkel in der Figur      \\fc{…}
  4 rot    = Schatten gegen a, negatives Skalarprodukt, stumpfer Winkel     \\fd{…}
  5 Tinte  = Figur, Punkte, Lot, Trägergerade, rechter Winkel
Rot heisst hier «negativ», nicht «falsch»: Falsche Wege stehen in Tinte (gestrichelt).

Vektoren sind Figuren (Schaft + Spitze, `pfeil`), damit sie sich bewegen können: Formeln in `von`/`bis` mit
`parameter` (Buchstaben p, q für die Spitze oder w für den Drehwinkel). Der Schatten ist ein dicker, halb
durchsichtiger Balken; er wechselt von Grün zu Rot über die Deckkraft zweier Balken (Formel in w).
Vektornamen: kursiver Buchstabe mit «→» darüber (zwei Textfiguren, am bewegten Pfeil mit `folgt`).

Fragen: je Kontrollclip vier vom Typ `wahl` und eine vom Typ `klick`. Beim Erscheinen der Frage zeigt das
Bild nur, was die Frage gibt: Teile mit `gegeben=True`. Alles andere erscheint frühestens bei 1.0 s.
Klickfragen: Die Kandidaten (Pfeilspitzen, markierte Punkte, Ecken) liegen mindestens 2.2 Einheiten
auseinander, Toleranz 0.9 — am Handy ist das Ziel so rund 30 px gross. Kein Kandidat teilt eine Ecke mit dem Ziel.
Fragetexte sind reiner Text (kein LaTeX); die Vektoren stehen als Formel links im Bild.
Rechner: keine Anzeige, keine Tastenfolge. Alle Zahlen in zahlen.py nachgerechnet.
"""
import copy
import math
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's4-3b-lp-'
NAMEN = ['komponenten', 'kontrolle-komponenten', 'schatten', 'kontrolle-schatten', 'winkel', 'kontrolle-winkel',
         'projektion', 'kontrolle-projektion', 'figuren', 'kontrolle-figuren']
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []
UNSCHARF = []        # Anker, deren Wort Whisper anders geschrieben hat: Zeit des ähnlichsten Worts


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
        # Whisper hat das Wort anders geschrieben («Skalaprodukt», «zentrecht», «Skala -Produkt»): unter den Wörtern
        # zwischen den beiden sicheren Nachbarn das ähnlichste suchen (auch zwei oder drei zusammengezogen). Erst wenn
        # keines passt, wird interpoliert (Prüfung 27.12.2026, Clips M5: rund 30 geschätzte Anker).
        a0 = zu[vor] + 1 if vor is not None else 0
        b0 = zu[nach] if nach is not None else len(Wt)
        best = (0.0, None, None)
        for j in range(a0, b0):
            for l in (1, 2, 3):
                if j + l <= b0:
                    q = difflib.SequenceMatcher(None, S[i], ''.join(Wt[j:j + l])).ratio()
                    if q > best[0]:
                        best = (q, j, j + l - 1)
        if best[0] >= 0.6:
            UNSCHARF.append('%s / %s: «%s» ≈ «%s» (%.2f) bei %.2f s' % (CLIP, szene, wort, ' '.join(Wt[best[1]:best[2] + 1]), best[0], W[best[1]][1]))
            return round((W[best[2]][2] if ende else W[best[1]][1]) + dt, 2)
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
            UNAUFGELOEST.append('%s / %s: «%s» #%d interpoliert (%.2f s; Nachbarn enden/beginnen bei %s / %s s)'
                                % (CLIP, szene, wort, nr, t, '%.2f' % W[zu[vor]][2] if vor is not None else '–', '%.2f' % W[zu[nach]][1] if nach is not None else '–'))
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
                # Stützpunktzeiten müssen streng steigen — sonst springt die Bewegung (Prüfung 26.12.2026, M1:
                # «@Aus» traf «Wurzel aus» statt «Aus vier»; zu sehen war das nur in der Abtastung).
                zt = [st[0] for st in v if isinstance(st, list) and st and isinstance(st[0], (int, float))]
                if any(b <= a for a, b in zip(zt, zt[1:])):
                    raise SystemExit('[FEHLER] %s / %s: Stützpunktzeiten in «%s» steigen nicht: %r' % (CLIP, szene, k, zt))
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


def klammer(W, x, offen_nach, farbe, ein=None, **kw):
    """Randklammer eines Intervalls auf der x-Achse, in derselben Notation wie in der Schreibweise (Liste `figuren`):
    drei Strecken; `offen_nach` = 'links' oder 'rechts' sagt, wohin die Häkchen zeigen. Offenes Intervall ]a; b[:
    Häkchen vom Intervall weg; geschlossenes [a; b]: Häkchen zum Intervall hin."""
    # Die Klammer sitzt auf der Achse: oben hoch, unten nur knapp unter dem Balken — sonst deckt sie die Achsenzahl.
    H = W['ybereich'][1] - W['ybereich'][0]
    h, u = 0.042 * H, -0.014 * H
    b = 0.017 * (W['xbereich'][1] - W['xbereich'][0]) * (1 if offen_nach == 'rechts' else -1)
    aus = []
    for von, bis in (([x, u], [x, h]), ([x, h], [x + b, h]), ([x, u], [x + b, u])):
        d = dict(art='strecke', von=von, bis=bis, farbe=farbe, dicke=5)
        if ein is not None:
            d['ein'] = ein
        d.update(kw)
        aus.append(d)
    return aus


def intervall(W, a, b, farbe, offen=True, ein=None, **kw):
    """Balken von a bis b auf der x-Achse mit Randklammern: offen ]a; b[ oder geschlossen [a; b]."""
    e = {} if ein is None else {'ein': ein}
    return ([balken([a, 0], [b, 0], farbe, **e, **kw)]
            + klammer(W, a, 'links' if offen else 'rechts', farbe, ein, **kw)
            + klammer(W, b, 'rechts' if offen else 'links', farbe, ein, **kw))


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
          tol=0.9, bei=0.3, eingabe=('x', 'y')):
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
        alt_sz = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alt_sz}
        nach_name = {q['name']: q.get('dauer') for q in alt_sz}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher']))
            if d_:
                q['dauer'] = d_
            elif nach_name.get(q['name']):
                # Sprechertext geändert: Die alte Dauer bleibt als Platzhalter stehen, damit die Spur zum Drehbuch
                # passt und `build-clip-ton.py --szenen N` nur diese Szene neu sprechen kann (setzt die Dauer neu).
                q['dauer'] = nach_name[q['name']]
                print('   NEU ZU VERTONEN: %s / %s (Szene %d)' % (name, q['name'], szenen.index(q) + 1))
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Vektorgeometrie · Skalarprodukt',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-3b'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-27' if name in ('komponenten', 'figuren') else '2027-01-01',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Skalarprodukt sehen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms skalarprodukt; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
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


# ───────────────────────────────────────────── Vektoren, Schatten, Winkel (eigene Bausteine)
def pm(*k):
    return r'\begin{pmatrix}' + r' \\ '.join(str(x) for x in k) + r'\end{pmatrix}'


def _mit(d, kw):
    d = dict(d)
    d.update(copy.deepcopy(kw))
    return d


def pfeil(von, bis, farbe, dicke=6, h=0.42, gestrichelt=False, **kw):
    """Vektorpfeil als zwei Figuren: Schaft (strecke) und Spitze (vieleck). von/bis sind Zahlen oder — zusammen mit
    parameter=[…] — Formeln in den Parametern; dann fährt der Pfeil."""
    q = 0.42 * h
    if any(isinstance(v, str) for v in list(von) + list(bis)):
        ax, ay, bx, by = ['(%s)' % v for v in (von[0], von[1], bis[0], bis[1])]
        L = 'sqrt((%s-%s)**2+(%s-%s)**2)' % (bx, ax, by, ay)
        ux, uy = '((%s-%s)/%s)' % (bx, ax, L), '((%s-%s)/%s)' % (by, ay, L)
        ende = ['%s-%s*%g' % (bx, ux, h * 0.8), '%s-%s*%g' % (by, uy, h * 0.8)]
        kopf = [[bx, by],
                ['%s-%s*%g-%s*%g' % (bx, ux, h, uy, q), '%s-%s*%g+%s*%g' % (by, uy, h, ux, q)],
                ['%s-%s*%g+%s*%g' % (bx, ux, h, uy, q), '%s-%s*%g-%s*%g' % (by, uy, h, ux, q)]]
    else:
        L = math.hypot(bis[0] - von[0], bis[1] - von[1])
        ux, uy = (bis[0] - von[0]) / L, (bis[1] - von[1]) / L
        ende = [round(bis[0] - ux * h * 0.8, 3), round(bis[1] - uy * h * 0.8, 3)]
        kopf = [[bis[0], bis[1]], [round(bis[0] - ux * h - uy * q, 3), round(bis[1] - uy * h + ux * q, 3)],
                [round(bis[0] - ux * h + uy * q, 3), round(bis[1] - uy * h - ux * q, 3)]]
    schaft = dict(art='strecke', von=list(von), bis=ende, farbe=farbe, dicke=dicke)
    if gestrichelt:
        schaft['gestrichelt'] = True
    return [_mit(schaft, kw), _mit(dict(art='vieleck', punkte=kopf, farbe=farbe, fuellung=1, dicke=1), kw)]


def txt(x, y, text, farbe=5, g=30, kursiv=False, anker='middle', **kw):
    return _mit(dict(art='text', bei=[x, y], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv), kw)


def vn(x, y, name, farbe, g=44, dy=0.5, **kw):
    """Name eines Vektors: kursiver Buchstabe mit Pfeil darüber (zwei Textfiguren)."""
    return [txt(x, y, name, farbe, g, True, **kw), txt(x, y + dy, '→', farbe, int(g * 0.72), False, **kw)]


def vn_folgt(i, name, farbe, versatz=(0, 0.4), g=44, dy=0.5, **kw):
    """Name, der an der Spitze des bewegten Pfeils hängt (i = Index der Spitze in der Figurenliste)."""
    a = dict(art='text', bei=[0, 0], text=name, farbe=farbe, anker='middle', groesse=g, kursiv=True, folgt=i, ecke=0,
             versatz=[versatz[0], versatz[1]])
    b = dict(art='text', bei=[0, 0], text='→', farbe=farbe, anker='middle', groesse=int(g * 0.72), kursiv=False, folgt=i, ecke=0,
             versatz=[versatz[0], versatz[1] + dy])
    return [_mit(a, kw), _mit(b, kw)]


def schatten(von, bis, farbe=3, **kw):
    """Der Schatten: dicker, halb durchsichtiger Balken auf der Geraden von a (grün: in Richtung von a, rot: dagegen)."""
    return _mit(dict(art='strecke', von=list(von), bis=list(bis), farbe=farbe, dicke=18, deckkraft=0.5), kw)


def lotl(von, bis, **kw):
    return _mit(dict(art='strecke', von=list(von), bis=list(bis), farbe=5, dicke=3, gestrichelt=True), kw)


def traeger(von, bis, **kw):
    return _mit(dict(art='strecke', von=list(von), bis=list(bis), farbe=5, dicke=2, gestrichelt=True, deckkraft=0.5), kw)


def wink(bei, w0, w1, farbe=5, r=62, **kw):
    return _mit(dict(art='winkel', bei=list(bei), von=w0, bis=w1, farbe=farbe, r_px=r), kw)


def recht(bei, r1, r2, px=26, **kw):
    return _mit(dict(art='rechts', bei=list(bei), r1=r1, r2=r2, farbe=5, px=px), kw)


def vieleck(pkte, farbe=5, fu=0.08, dicke=3, **kw):
    return _mit(dict(art='vieleck', punkte=[list(p) for p in pkte], farbe=farbe, fuellung=fu, dicke=dicke), kw)


def stufen(teile, y, g, zeiten, x=LX):
    """Eine Rechenzeile, die Glied um Glied zum Wort wächst: Der Rest steht unsichtbar da, damit nichts verrutscht."""
    aus = []
    for k in range(len(teile)):
        e = dict(typ='formel', text=''.join(teile[:k + 1]) + (r'\phantom{' + ''.join(teile[k + 1:]) + '}' if k + 1 < len(teile) else ''),
                 x=x, y=y, groesse=g, ein=zeiten[k])
        if k + 1 < len(teile):
            e['aus'] = zeiten[k + 1]
        if k:
            e['anim'] = 'fade'
        aus.append(e)
    return aus


def flach(*teile):
    aus = []
    for t in teile:
        aus.extend(t if isinstance(t, list) else [t])
    return aus


_sz = sz


def sz(name, spr, *el):          # nimmt auch Listen von Elementen (stufen)
    return _sz(name, spr, *flach(*el))


def drehpfeil(L, farbe, par, **kw):
    return pfeil([0, 0], ['%g*cosd(w)' % L, '%g*sind(w)' % L], farbe, parameter=par, **kw)


def drehbild(La, Lb, par, name_b='b', name_a='a', mit_namen=True, winkel=True, ein=None):
    """a liegt auf der x-Achse, b (Länge Lb) dreht um den Ursprung (Parameter w in Grad). Schatten grün, solange er in
    Richtung von a zeigt, sonst rot; dazu das Lot und der Winkel."""
    c = '%g*cosd(w)' % Lb
    fig = [traeger([-6.3, 0], [6.3, 0]),
           _mit(schatten([0, 0], [c, 0], 3), dict(parameter=par, deckkraft='0.5*(cosd(w)>0.001)')),
           _mit(schatten([0, 0], [c, 0], 4), dict(parameter=par, deckkraft='0.5*(cosd(w)<-0.001)')),
           lotl([c, '%g*sind(w)' % Lb], [c, 0], parameter=par)]
    if winkel:
        fig.append(wink([0, 0], 0, 'w', 5, 70, parameter=par))
    fig += pfeil([0, 0], [La, 0], 1)
    if mit_namen:
        fig += vn(La - 0.45, -1.5, name_a, 1)
    i = len(fig)
    fig += drehpfeil(Lb, 2, par)
    if mit_namen:
        fig += vn_folgt(i + 1, name_b, 2, versatz=(0.55, 0.25))      # rechts neben der Spitze: darüber läge der Name bei 90° auf der y-Achse und ihren Zahlen
    if ein is not None:
        for t in fig:
            t['ein'] = ein
    return fig


# ───────────────────────────────────────────── Fenster
W9 = fen(-1.5, 7.5, -1.5, 7.5)
W_LI = fen(-4.5, 5.5, -2.5, 7.5)
W_SCH = fen(-1.5, 7.5, -2.5, 6.5)
W_DREH = fen(-6.5, 6.5, -4.5, 8.5)
W_SENK = fen(-4.5, 4.5, -2, 7)
W_KAND = fen(-4.5, 4.5, -3, 6)
AB1 = [*pfeil([0, 0], [4, 1], 1), *vn(4.6, 0.55, 'a', 1), *pfeil([0, 0], [2, 3], 2), *vn(2.15, 3.45, 'b', 2)]

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
CLIP = 'komponenten'
clip('komponenten', 'Skalarprodukt sehen: zwei Vektoren, eine Zahl',
     'Wie aus zwei Vektoren eine Zahl wird: Gleiches mit Gleichem multiplizieren, dann addieren — in der Ebene und im Raum. '
     'Dazu die Rechenregeln und was mit dem Skalarprodukt nicht geht.',
     ['Skalarprodukt', 'Komponenten', 'Vektor', 'Rechenregeln', 'Skalar'], [
         sz('Zwei Vektoren',
            'Vektoren kannst du addieren und mit einer Zahl vervielfachen. Kannst du zwei Vektoren auch miteinander multiplizieren? '
            'Ja — und das Ergebnis überrascht: Es ist kein Vektor, sondern eine einzige Zahl.',
            f(r'\fa{\vec a} = ' + pm(4, 1) + r', \quad \fb{\vec b} = ' + pm(2, 3), 300, 52, ein=0.4),
            f(r'\fa{\vec a} \cdot \fb{\vec b} = \;?', 490, 60, ein='@miteinander'),
            n('Ergebnis: eine Zahl,|kein Vektor', 630, 'gruen', ein='@kein'),
            graf(W9, figuren=AB1)),
         sz('Rechnung',
            'So wird gerechnet: Multiplizier die ersten Komponenten, vier mal zwei. Dann die zweiten, eins mal drei. '
            'Zähl beide Produkte zusammen: acht plus drei gibt elf. Das Skalarprodukt von a und b ist elf.',
            f(r'\fa{\vec a} \cdot \fb{\vec b} = ' + pm(r'\fa{4}', r'\fa{1}') + r' \cdot ' + pm(r'\fb{2}', r'\fb{3}'), 300, 52, ein=0.4),
            stufen([r'= \fa{4} \cdot \fb{2}', r' + \fa{1} \cdot \fb{3}'], 480, 56, ['@ersten', '@zweiten']),
            stufen([r'= 8 + 3', r' = \fc{11}'], 600, 56, ['@Zähl', '@gibt']),
            graf(W9, figuren=AB1)),
         sz('Allgemein',
            'Allgemein heisst das: a eins mal b eins, plus a zwei mal b zwei. Gleiches mit Gleichem multiplizieren, dann addieren. '
            'Der Name Skalarprodukt sagt, was herauskommt: ein Skalar, also eine Zahl ohne Richtung.',
            f(r'\fa{\vec a} \cdot \fb{\vec b} = \fa{a_1} \fb{b_1} + \fa{a_2} \fb{b_2}', 320, 60, ein=0.4),
            n('Gleiches mit Gleichem,|dann addieren', 470, 'blau', ein='@Gleiches'),
            n('Skalar: Zahl ohne Richtung', 650, 'gruen', ein='@Skalar#2'),
            graf(W9, figuren=AB1)),
         sz('Vorzeichen',
            'Das Ergebnis kann auch negativ sein. Zeigt b nach links oben, auf minus zwei, drei, gibt die Rechnung minus acht plus drei, '
            'also minus fünf. Und für minus eins, vier kommt genau null heraus. Was das Vorzeichen bedeutet, klärt das nächste Kapitel.',
            stufen([pm(4, 1) + r' \cdot ' + pm(-2, 3) + r' = -8 + 3', r' = \fd{-5}'], 320, 50, ['@Rechnung', '@also']),
            f(pm(4, 1) + r' \cdot ' + pm(-1, 4) + r' = -4 + 4 = 0', 520, 50, ein='@genau'),
            graf(W_LI, figuren=[*pfeil([0, 0], [4, 1], 1), *vn(4.6, 0.55, 'a', 1),
                                *pfeil([0, 0], ['p', 'q'], 2, parameter=[['@Zeigt', {'p': 2, 'q': 3}], ['@links>+0.6', {'p': -2, 'q': 3}],
                                                                           ['@Und', {'p': -2, 'q': 3}], ['@genau', {'p': -1, 'q': 4}]]),
                                *vn_folgt(5, 'b', 2)])),
         sz('Im Raum',
            'Im Raum kommt eine dritte Komponente dazu, sonst bleibt alles gleich. Zwei mal vier, plus minus eins mal fünf, '
            'plus drei mal minus zwei: acht minus fünf minus sechs, das gibt minus drei.',
            f(pm(2, -1, 3) + r' \cdot ' + pm(4, 5, -2), 340, 54, ein=0.4),
            f(r'= 2 \cdot 4 + (-1) \cdot 5 + 3 \cdot (-2)', 590, 50, ein='@gleich+0.6'),
            stufen([r'= 8 - 5 - 6', r' = \fd{-3}'], 710, 54, ['@das-1.7', '@gibt'])),
         sz('Regeln',
            'Rechnen darfst du fast wie mit Zahlen: Die Reihenfolge lässt sich vertauschen, und Klammern lassen sich ausmultiplizieren. '
            'Ein Vektor mal sich selbst gibt das Quadrat seiner Länge: Für a ist das sechzehn plus eins, also siebzehn — '
            'und a ist Wurzel aus siebzehn lang.',
            f(r'\vec a \cdot \vec b = \vec b \cdot \vec a', 290, 50, ein='@Reihenfolge'),
            f(r'\vec a \cdot (\vec b + \vec c) = \vec a \cdot \vec b + \vec a \cdot \vec c', 400, 46, ein='@Klammern'),
            f(r'\vec a \cdot \vec a = |\vec a|^2', 510, 50, ein='@selbst'),
            stufen([pm(4, 1) + r' \cdot ' + pm(4, 1), r' = 17', r' \;\Rightarrow\; |\vec a| = \sqrt{17}'], 660, 44, ['@Für', '@also', '@Wurzel']),
            graf(W9, figuren=[*pfeil([0, 0], [4, 1], 1), *vn(4.6, 0.55, 'a', 1)])),
         sz('Vorsicht',
            'Zwei Dinge gehen nicht. Erstens: drei Vektoren multiplizieren. a mal b ist schon eine Zahl, und Zahl mal Vektor ist wieder '
            'ein Vektor — je nach Klammer ein anderer. Zweitens: kürzen. Durch einen Vektor lässt sich nicht teilen.',
            f(r'\vec a \cdot \vec b \cdot \vec c', 300, 56, ein='@Erstens'),
            n('ohne Klammern sinnlos:|@(\\vec a \\cdot \\vec b)\\,\\vec c \\;\\neq\\; \\vec a\\,(\\vec b \\cdot \\vec c)@', 400, 'blau', ein='@je'),
            f(r'\vec a \cdot \vec b = \vec a \cdot \vec c \;\;\not\Rightarrow\;\; \vec b = \vec c', 610, 48, ein='@Zweitens'),
            n('kürzen geht nicht', 710, 'blau', ein='@teilen')),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-komponenten'
KAND1 = [(1, 2, 'u', [1.75, 2.05]), (3, -1, 'v', [3.45, -1.65]), (-1, 3, 'w', [-1.45, 3.3]), (4, 3, 'z', [4.45, 3.3])]
clip('kontrolle-komponenten', 'Skalarprodukt sehen: Kontrollfragen zur Komponentenformel',
     'Fünf Fragen zum Skalarprodukt in Komponenten: rechnen, Vorzeichen, den passenden Vektor finden, drei Vektoren, ein Vektor mal sich selbst.',
     ['Skalarprodukt', 'Komponenten', 'Rechenregeln', 'Kontrollfragen'], [
         sz('Frage 1',
            'Gleiches mit Gleichem: drei mal eins ist drei, zwei mal fünf ist zehn. Zusammen dreizehn — eine Zahl, kein Vektor.',
            f(pm(3, 2) + r' \cdot ' + pm(1, 5) + r' = \;?', 300, 56, ein=0.05, gegeben=True),
            f(r'= 3 \cdot 1 + 2 \cdot 5 = \fc{13}', 500, 54, ein='@Zusammen')),
         sz('Frage 2',
            'Minus zwei mal drei ist minus sechs. Vier mal eins ist vier. Minus sechs plus vier gibt minus zwei: Das Skalarprodukt ist negativ.',
            f(pm(-2, 4) + r' \cdot ' + pm(3, 1) + r' = \;?', 300, 56, ein=0.05, gegeben=True),
            f(r'= -6 + 4 = \fd{-2}', 500, 54, ein='@gibt')),
         sz('Frage 3',
            'Rechne für jeden Kandidaten. Für u: drei mal eins plus eins mal zwei, das gibt fünf. '
            'Die anderen drei ergeben acht, null und fünfzehn.',
            f(r'\fa{\vec a} = ' + pm(3, 1), 290, 50, ein=0.05, gegeben=True),
            f(pm(3, 1) + r' \cdot ' + pm(1, 2) + r' = 3 + 2 = \fc{5}', 480, 50, ein='@gibt'),
            n('@\\vec v@: 8  @\\vec w@: 0  @\\vec z@: 15', 640, 'blau', ein='@anderen'),
            graf(fen(-2.5, 5.5, -2.5, 5.5),
                 figuren=flach(*[pfeil([0, 0], [x, y], 2, gegeben=True) for x, y, _, _ in KAND1],
                               *[vn(*ort, nm, 2, 34, 0.36, gegeben=True) for _, _, nm, ort in KAND1],
                               pfeil([0, 0], [3, 1], 1, dicke=8, gegeben=True), vn(3.4, 0.75, 'a', 1, gegeben=True),
                               [dict(art='kreis', m=[1, 2], r=0.5, farbe=3, fuellung=0, dicke=5, ein='@gibt')]))),
         sz('Frage 4',
            'a mal b ist eine Zahl. Zahl mal Vektor c gibt wieder einen Vektor: ein Vielfaches von c.',
            f(r'(\vec a \cdot \vec b) \cdot \vec c', 300, 58, ein=0.05, gegeben=True),
            f(r'\underbrace{(\vec a \cdot \vec b)}_{\text{Zahl } k} \cdot \vec c = k \cdot \vec c', 470, 54, ein='@Zahl#2')),
         sz('Frage 5',
            'Ein Vektor mal sich selbst gibt das Quadrat seines Betrags. Sechs im Quadrat ist sechsunddreissig.',
            f(r'|\vec a| = 6', 300, 56, ein=0.05, gegeben=True),
            stufen([r'\vec a \cdot \vec a = |\vec a|^2', r' = 6^2 = \fc{36}'], 460, 54, ['@Quadrat', '@Quadrat#2'])),
         merke('Zum Mitnehmen: Gleiches mit Gleichem multiplizieren, dann addieren. Heraus kommt eine Zahl — positiv, negativ oder null. '
               'Ein Vektor mal sich selbst gibt das Quadrat seiner Länge.',
               'Gleiches mit Gleichem, dann addieren|Ergebnis: eine Zahl|@\\vec a \\cdot \\vec a = |\\vec a|^2@',
               graf(W9, figuren=AB1)),
     ], [
         wahl('Frage 1', 'Wie gross ist das Skalarprodukt der beiden Vektoren?',
              ['13', 'der Vektor (3 | 10)', '30'], 0,
              {0: 'Ja.',
               1: 'Das Ergebnis ist eine Zahl. Was geschieht mit den beiden Produkten?',
               2: 'Die beiden Produkte werden nicht miteinander multipliziert.'},
              sprich='Wie gross ist das Skalarprodukt der Vektoren drei, zwei und eins, fünf?',
              rueck_sprich={1: 'Das Ergebnis ist eine Zahl. Was geschieht mit den beiden Produkten?',
                            2: 'Die beiden Produkte werden nicht miteinander multipliziert.'}, dreh_um=1),
         wahl('Frage 2', 'Rechne im Kopf: Welche Zahl ergibt dieses Skalarprodukt?',
              ['−2', '2', '10'], 0,
              {0: 'Ja.',
               1: 'Der Betrag stimmt. Welches der beiden Produkte ist negativ?',
               2: 'Eines der beiden Produkte ist negativ.'},
              sprich='Rechne im Kopf: Welche Zahl ergibt das Skalarprodukt von minus zwei, vier und drei, eins?',
              rueck_sprich={1: 'Der Betrag stimmt. Welches der beiden Produkte ist negativ?',
                            2: 'Eines der beiden Produkte ist negativ.'}, dreh_um=0),
         klick('Frage 3', 'Blau ist der Vektor a. Tipp auf die Spitze des orangen Pfeils, der mit a das Skalarprodukt 5 hat.',
               [1, 2], 'Getroffen: Der Vektor u gibt 3 + 2 = 5.',
               [{'bei': [3, -1], 'text': 'Mit diesem Pfeil gibt die Rechnung 8.',
                 'sprich': 'Mit diesem Pfeil gibt die Rechnung acht.'},
                {'bei': [-1, 3], 'text': 'Mit diesem Pfeil gibt die Rechnung 0.',
                 'sprich': 'Mit diesem Pfeil gibt die Rechnung null.'},
                {'bei': [4, 3], 'text': 'Mit diesem Pfeil gibt die Rechnung 15.',
                 'sprich': 'Mit diesem Pfeil gibt die Rechnung fünfzehn.'}],
               'Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.',
               sprich='Blau ist der Vektor a. Tipp auf die Spitze des orangen Pfeils, der mit a das Skalarprodukt fünf hat.',
               falsch_sprich='Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.'),
         wahl('Frage 4', 'Was ist (a · b) · c für drei Vektoren a, b und c?',
              ['ein Vielfaches von c', 'eine Zahl', 'ein Vielfaches von a'], 0,
              {0: 'Ja.',
               1: 'Die Klammer ist eine Zahl. Und Zahl mal Vektor?',
               2: 'Welcher Vektor steht ausserhalb der Klammer?'},
              sprich='Was ist Klammer a mal b, mal c, für drei Vektoren a, b und c?',
              rueck_sprich={1: 'Die Klammer ist eine Zahl. Und Zahl mal Vektor?',
                            2: 'Welcher Vektor steht ausserhalb der Klammer?'}, dreh_um=2),
         wahl('Frage 5', 'Der Vektor a ist 6 lang. Wie gross ist a · a?',
              ['36', '6', '12'], 0,
              {0: 'Ja.',
               1: 'Das ist die Länge selbst. Was ergibt ein Vektor mal sich selbst?',
               2: 'Mal sich selbst — nicht mal zwei.'},
              sprich='Der Vektor a ist sechs lang. Wie gross ist a mal a?',
              rueck_sprich={1: 'Das ist die Länge selbst. Was ergibt ein Vektor mal sich selbst?',
                            2: 'Mal sich selbst, nicht mal zwei.'}, dreh_um=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'schatten'
AB2 = [*pfeil([0, 0], [5, 0], 1), *vn(5.5, -0.95, 'a', 1), *pfeil([0, 0], [3, 4], 2), *vn(3.0, 4.4, 'b', 2)]
clip('schatten', 'Skalarprodukt sehen: Länge mal Schatten',
     'Die geometrische Form des Skalarprodukts: Länge von a mal Schatten von b. Der Winkel öffnet sich, bei 90° kippt das Vorzeichen. '
     'Dazu die Begründung mit dem Cosinussatz und die Regel für senkrechte Vektoren.',
     ['Skalarprodukt', 'Zwischenwinkel', 'Cosinus', 'orthogonal', 'Projektion'], [
         sz('Schatten',
            'Leg den Vektor a auf die x-Achse und lass Licht senkrecht von oben auf b fallen. Dann wirft b einen Schatten auf a. '
            'Hier ist er drei Einheiten lang — so lang wie die erste Komponente von b.',
            f(r'\fa{\vec a} = ' + pm(5, 0) + r', \quad \fb{\vec b} = ' + pm(3, 4), 300, 52, ein=0.4),
            n('Schatten von @\\fb{\\vec b}@ auf @\\fa{\\vec a}@:|Länge @\\fc{3}@', 490, 'gruen', ein='@Schatten'),
            graf(W_SCH, figuren=[schatten([0, 0], [3, 0], 3, ein='@Schatten'), lotl([3, 4], [3, 0], ein='@Licht'), *AB2])),
         sz('Länge mal Schatten',
            'Jetzt das Skalarprodukt: fünf mal drei plus null mal vier, also fünfzehn. Dieselbe Zahl entsteht anders: '
            'Länge von a mal Länge des Schattens, fünf mal drei. Das Skalarprodukt misst, wie viel von b in die Richtung von a zeigt.',
            stufen([r'\fa{\vec a} \cdot \fb{\vec b} = 5 \cdot 3 + 0 \cdot 4', r' = 15'], 300, 52, ['@Skalarprodukt', '@also']),
            stufen([r'|\fa{\vec a}| \cdot \fc{\text{Schatten}}', r' = 5 \cdot \fc{3} = 15'], 440, 52, ['@Länge', '@Schattens>']),
            n('Skalarprodukt =|Länge mal Schatten', 580, 'blau', ein='@misst'),
            graf(W_SCH, figuren=[schatten([0, 0], [3, 0], 3), lotl([3, 4], [3, 0]), *AB2])),
         sz('Cosinus',
            'Wie lang ist der Schatten allgemein? Im rechtwinkligen Dreieck ist er die Ankathete zum Winkel Phi: Betrag von b mal Cosinus Phi. '
            'So entsteht die zweite Formel: Betrag von a, mal Betrag von b, mal Cosinus des Zwischenwinkels.',
            f(r'\fc{\text{Schatten}} = |\fb{\vec b}| \cdot \cos\varphi', 300, 52, ein='@Ankathete'),
            f(r'\fa{\vec a} \cdot \fb{\vec b} = |\fa{\vec a}| \cdot |\fb{\vec b}| \cdot \cos\varphi', 460, 54, ein='@Formel'),
            n('@\\varphi@: Zwischenwinkel,|@0^\\circ \\le \\varphi \\le 180^\\circ@', 600, 'blau', ein='@Zwischenwinkels'),
            graf(W_SCH, figuren=[schatten([0, 0], [3, 0], 3), lotl([3, 4], [3, 0]), recht([3, 0], 90, 180),
                                 wink([0, 0], 0, 53.13, 5, 78, ein='@Winkel'), txt(1.25, 0.5, 'φ', 5, 34, True, ein='@Winkel'), *AB2])),
         sz('Drehen',
            'Dreh b von a weg. Der Schatten schrumpft, das Skalarprodukt wird kleiner. Bei neunzig Grad ist der Schatten verschwunden: '
            'Das Skalarprodukt ist null. Dreht b noch weiter, fällt der Schatten auf die andere Seite. Er zeigt gegen a, '
            'und das Skalarprodukt wird negativ.',
            n('spitzer Winkel:|Skalarprodukt positiv', 290, 'gruen', ein='@schrumpft'),
            n('@90^\\circ@: Skalarprodukt null', 470, 'blau', ein='@verschwunden'),
            n('stumpfer Winkel:|Skalarprodukt negativ', 600, 'rot', ein='@gegen'),
            graf(W_DREH, figuren=drehbild(5, 5, [['@Dreh', {'w': 30}], ['@schrumpft>+0.8', {'w': 70}], ['@Bei', {'w': 70}],
                                                 ['@verschwunden', {'w': 90}], ['@Dreht', {'w': 90}], ['@andere>+0.4', {'w': 150}]]))),
         sz('Warum',
            'Warum liefern beide Formeln dieselbe Zahl? a, b und der Verbindungsvektor a minus b bilden ein Dreieck. '
            'Das Quadrat seiner dritten Seite liefert der Cosinussatz — und ebenso die Rechnung mit Komponenten. '
            'Beide Zeilen beginnen gleich. Also stimmt auch der Rest überein: Cosinusform und Komponentenform.',
            f(r'|\vec a - \vec b|^2 = |\vec a|^2 + |\vec b|^2 - 2\,|\vec a|\,|\vec b| \cos\varphi', 300, 40, ein='@Cosinussatz'),
            f(r'|\vec a - \vec b|^2 = |\vec a|^2 + |\vec b|^2 - 2\,(a_1 b_1 + a_2 b_2)', 420, 40, ein='@Komponenten'),
            f(r'\Rightarrow\;\; |\vec a|\,|\vec b| \cos\varphi = a_1 b_1 + a_2 b_2', 570, 44, ein='@Rest'),
            graf(W_SCH, figuren=[wink([0, 0], 0, 53.13, 5, 78), txt(1.25, 0.5, 'φ', 5, 34, True), *AB2,
                                 *pfeil([3, 4], [5, 0], 5, ein='@Verbindungsvektor'),
                                 *vn(4.75, 2.3, 'a', 5, 34, 0.4, ein='@Verbindungsvektor'), txt(5.2, 2.3, '−', 5, 34, ein='@Verbindungsvektor'),
                                 *vn(5.65, 2.3, 'b', 5, 34, 0.4, ein='@Verbindungsvektor')])),
         sz('Senkrecht',
            'Besonders nützlich ist der Fall null. Stehen zwei Vektoren senkrecht aufeinander, ist ihr Skalarprodukt null — '
            'und umgekehrt, solange keiner der Nullvektor ist. Ein Beispiel: zwei, vier und minus zwei, eins. Minus vier plus vier gibt null.',
            f(r'\vec a \perp \vec b \;\;\Leftrightarrow\;\; \vec a \cdot \vec b = 0', 300, 54, ein='@senkrecht'),
            n('für @\\vec a \\neq \\vec 0@ und @\\vec b \\neq \\vec 0@', 420, 'blau', ein='@solange'),
            stufen([pm(2, 4) + r' \cdot ' + pm(-2, 1), r' = -4 + 4', r' = 0'], 590, 50, ['@Beispiel', '@Minus#2', '@gibt']),
            graf(W_SENK, figuren=[recht([0, 0], 63.43, 153.43, 30, ein='@senkrecht'),
                                  *pfeil([0, 0], [2, 4], 1), *vn(2.55, 4.1, 'a', 1), *pfeil([0, 0], [-2, 1], 2), *vn(-2.5, 1.2, 'b', 2)])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-schatten'
KAND2 = [(-1, 3), (2, 3), (-3, 1), (1, -2)]
FUSS1 = (-10 / 17 * 4, -10 / 17 * 1)          # Fusspunkt des Lots von b = (−3, 2) auf die Gerade von a = (4, 1)
clip('kontrolle-schatten', 'Skalarprodukt sehen: Kontrollfragen zu Schatten und Vorzeichen',
     'Fünf Fragen zur geometrischen Form: Vorzeichen aus dem Bild, Beträge und Winkel, senkrechte Vektoren, der Nullvektor, Länge mal Schatten.',
     ['Skalarprodukt', 'Zwischenwinkel', 'orthogonal', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Winkel zwischen a und b ist stumpf. Der Schatten von b fällt auf die Verlängerung von a nach hinten: '
            'Er zeigt gegen a. Das Skalarprodukt ist negativ.',
            n('stumpfer Winkel:|Schatten gegen @\\vec a@', 320, 'rot', ein='@Schatten'),
            f(pm(4, 1) + r' \cdot ' + pm(-3, 2) + r' = -12 + 2 = \fd{-10}', 520, 48, ein='@negativ'),
            graf(fen(-5.5, 5.5, -3.5, 7.5),
                 figuren=[traeger([-5.2, -1.3], [5.2, 1.3], ein=1.0), schatten([0, 0], [round(FUSS1[0], 3), round(FUSS1[1], 3)], 4, ein='@Schatten'),
                          lotl([-3, 2], [round(FUSS1[0], 3), round(FUSS1[1], 3)], ein='@Schatten'),
                          *pfeil([0, 0], [4, 1], 1, gegeben=True), *vn(4.6, 0.55, 'a', 1, gegeben=True),
                          *pfeil([0, 0], [-3, 2], 2, gegeben=True), *vn(-3.4, 2.35, 'b', 2, gegeben=True)])),
         sz('Frage 2',
            'Betrag mal Betrag mal Cosinus: vier mal drei mal Cosinus sechzig Grad. Der Cosinus von sechzig Grad ist ein halb. '
            'Zwölf mal ein halb gibt sechs.',
            f(r'|\vec a| = 4, \quad |\vec b| = 3, \quad \varphi = 60^\circ', 300, 52, ein=0.05, gegeben=True),
            f(r'\vec a \cdot \vec b = 4 \cdot 3 \cdot \cos 60^\circ', 450, 50, ein='@Cosinus'),
            f(r'= 12 \cdot 0.5 = \fc{6}', 570, 52, ein='@gibt')),
         sz('Frage 3',
            'Gesucht ist das Skalarprodukt null. Für den Pfeil nach minus eins, drei gibt die Rechnung minus drei plus drei, also null. '
            'Dieser Pfeil steht senkrecht auf a.',
            f(r'\fa{\vec a} = ' + pm(3, 1), 290, 50, ein=0.05, gegeben=True),
            f(pm(3, 1) + r' \cdot ' + pm(-1, 3) + r' = -3 + 3 = 0', 480, 50, ein='@Rechnung'),
            graf(fen(-4.5, 4.5, -4, 5),
                 figuren=flach(*[pfeil([0, 0], [x, y], 2, gegeben=True) for x, y in KAND2],
                               pfeil([0, 0], [3, 1], 1, dicke=8, gegeben=True), vn(3.55, 0.6, 'a', 1, gegeben=True),
                               [recht([0, 0], 18.43, 108.43, 30, ein='@senkrecht')]))),
         sz('Frage 4',
            'Das Produkt Betrag mal Betrag mal Cosinus wird auf zwei Arten null. Entweder ist der Cosinus null: Dann stehen die Vektoren senkrecht. '
            'Oder ein Betrag ist null: Dann ist ein Nullvektor dabei, und einen Winkel gibt es nicht.',
            f(r'\vec a \cdot \vec b = 0', 290, 56, ein=0.05, gegeben=True),
            f(r'|\vec a| \cdot |\vec b| \cdot \cos\varphi = 0', 430, 52, ein='@Produkt'),
            n('@\\cos\\varphi = 0@: senkrecht|oder ein Betrag ist @0@: Nullvektor', 570, 'blau', ein='@Entweder')),
         sz('Frage 5',
            'Länge von a mal Länge des Schattens: sechs mal zwei, zwölf. Der Schatten zeigt gegen a, '
            'also ist das Skalarprodukt negativ: minus zwölf.',
            f(r'|\vec a| = 6, \quad \fd{\text{Schatten}} = 2', 300, 52, ein=0.05, gegeben=True),
            f(r'\vec a \cdot \vec b = -(6 \cdot 2) = \fd{-12}', 460, 52, ein='@negativ'),
            graf(fen(-4.5, 7.5, -4, 8),
                 figuren=[traeger([-4.3, 0], [7.3, 0], gegeben=True), schatten([0, 0], [-2, 0], 4, gegeben=True), lotl([-2, 3], [-2, 0], gegeben=True),
                          *pfeil([0, 0], [6, 0], 1, gegeben=True), *vn(5.55, -1.5, 'a', 1, gegeben=True),
                          *pfeil([0, 0], [-2, 3], 2, gegeben=True), *vn(-2.3, 3.4, 'b', 2, gegeben=True)])),
         merke('Zum Mitnehmen: Das Skalarprodukt ist Länge mal Schatten. Spitzer Winkel: positiv. Rechter Winkel: null. '
               'Stumpfer Winkel: negativ.',
               'Skalarprodukt = Länge mal Schatten|spitz: positiv, recht: null, stumpf: negativ',
               graf(W_DREH, figuren=drehbild(5, 5, [['@Spitzer', {'w': 35}], ['@Rechter', {'w': 90}], ['@Stumpfer', {'w': 90}], ['@negativ', {'w': 145}]]))),
     ], [
         wahl('Frage 1', 'Im Bild: a blau, b orange. Welches Vorzeichen hat ihr Skalarprodukt?',
              ['negativ', 'positiv', 'es ist null'], 0,
              {0: 'Ja.',
               1: 'Ist der Winkel zwischen den Pfeilen spitz oder stumpf?',
               2: 'Null wäre es bei einem rechten Winkel.'},
              rueck_sprich={1: 'Ist der Winkel zwischen den Pfeilen spitz oder stumpf?',
                            2: 'Null wäre es bei einem rechten Winkel.'}, dreh_um=2),
         wahl('Frage 2', 'Die Beträge und der Winkel stehen links. Wie gross ist a · b?',
              ['6', '12', '10.39'], 0,
              {0: 'Ja.',
               1: 'Das ist nur das Produkt der Beträge. Welcher Faktor fehlt?',
               2: 'Zum Schatten gehört die Ankathete. Welche Winkelfunktion passt dazu?'},
              sprich='Die Beträge und der Winkel stehen links. Wie gross ist das Skalarprodukt von a und b?',
              rueck_sprich={1: 'Das ist nur das Produkt der Beträge. Welcher Faktor fehlt?',
                            2: 'Zum Schatten gehört die Ankathete. Welche Winkelfunktion passt dazu?'}, dreh_um=1),
         klick('Frage 3', 'Tipp auf die Spitze des orangen Pfeils, der senkrecht auf dem blauen Vektor a steht.',
               [-1, 3], 'Getroffen: −3 + 3 = 0.',
               [{'bei': [2, 3], 'text': 'Bilde das Skalarprodukt mit a: Ist es null?',
                 'sprich': 'Bilde das Skalarprodukt mit a: Ist es null?'},
                {'bei': [-3, 1], 'text': 'Hier ist nur ein Vorzeichen geändert. Bilde das Skalarprodukt mit a.',
                 'sprich': 'Hier ist nur ein Vorzeichen geändert. Bilde das Skalarprodukt mit a.'},
                {'bei': [1, -2], 'text': 'Fast senkrecht — aber das Skalarprodukt ist nicht null. Rechne nach.',
                 'sprich': 'Fast senkrecht, aber das Skalarprodukt ist nicht null. Rechne nach.'}],
               'Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.',
               falsch_sprich='Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.'),
         wahl('Frage 4', 'Du weisst nur: Das Skalarprodukt von a und b ist null. Was folgt sicher?',
              ['senkrecht oder Nullvektor', 'sicher senkrecht', 'sicher ein Nullvektor'], 0,
              {0: 'Ja.',
               1: 'Welchen Sonderfall vergisst du?',
               2: 'Auch senkrechte Pfeile geben null.'},
              sprich='Du weisst nur: Das Skalarprodukt von a und b ist null. Was folgt sicher?',
              rueck_sprich={1: 'Welchen Sonderfall vergisst du?',
                            2: 'Auch senkrechte Pfeile geben null.'}, dreh_um=0),
         wahl('Frage 5', 'Der Schatten von b ist 2 lang und zeigt gegen a; a ist 6 lang. Wie gross ist a · b?',
              ['−12', '12', '−8'], 0,
              {0: 'Ja.',
               1: 'Wohin zeigt der Schatten? Was heisst das für das Vorzeichen?',
               2: 'Länge mal Schatten — nicht Länge plus Schatten.'},
              sprich='Der Schatten von b ist zwei lang und zeigt gegen a. a ist sechs lang. Wie gross ist das Skalarprodukt von a und b?',
              rueck_sprich={1: 'Wohin zeigt der Schatten? Was heisst das für das Vorzeichen?',
                            2: 'Länge mal Schatten, nicht Länge plus Schatten.'}, dreh_um=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
CLIP = 'winkel'
AB3 = [wink([0, 0], 21.80, 75.96, 5, 84), txt(1.0, 1.15, 'φ', 5, 34, True),
       *pfeil([0, 0], [5, 2], 1), *vn(5.6, 1.7, 'a', 1), *pfeil([0, 0], [1, 4], 2), *vn(1.0, 4.4, 'b', 2)]
clip('winkel', 'Skalarprodukt sehen: der Winkel zwischen zwei Vektoren',
     'Aus den beiden Formeln für das Skalarprodukt entsteht die Winkelformel. Ein Beispiel Schritt für Schritt, ein stumpfer Winkel, '
     'warum das Ergebnis eindeutig ist und warum der Cosinus nicht vorgerundet wird.',
     ['Zwischenwinkel', 'Winkelformel', 'Skalarprodukt', 'Cosinus', 'Betrag'], [
         sz('Umstellen',
            'Zwei Formeln für dieselbe Zahl: Komponenten und Cosinus. Setz sie gleich und lös nach dem Cosinus auf. '
            'Cosinus Phi ist das Skalarprodukt, geteilt durch das Produkt der beiden Beträge. So wird aus Komponenten ein Winkel.',
            f(r'a_1 b_1 + a_2 b_2 = |\vec a| \cdot |\vec b| \cdot \cos\varphi', 300, 46, ein='@gleich'),
            f(r'\cos\varphi = \dfrac{\vec a \cdot \vec b}{|\vec a| \cdot |\vec b|}', 490, 60, ein='@geteilt'),
            graf(W9, figuren=AB3)),
         sz('Beispiel',
            'Ein Beispiel mit fünf, zwei und eins, vier. Erstens das Skalarprodukt: fünf plus acht, dreizehn. '
            'Zweitens die Beträge: Wurzel aus neunundzwanzig und Wurzel aus siebzehn. Drittens teilen: rund null Komma fünf acht fünf fünf. '
            'Die Umkehrung des Cosinus macht daraus den Winkel: rund vierundfünfzig Komma eins sechs Grad.',
            f(r'\fa{\vec a} = ' + pm(5, 2) + r', \quad \fb{\vec b} = ' + pm(1, 4), 270, 46, ein=0.4),
            stufen([r'\vec a \cdot \vec b', r' = 5 + 8 = 13'], 410, 46, ['@Erstens', '@Skalarprodukt>']),
            stufen([r'|\vec a| = \sqrt{29}', r', \quad |\vec b| = \sqrt{17}'], 510, 46, ['@Wurzel', '@Wurzel#2']),
            stufen([r'\cos\varphi = \dfrac{13}{\sqrt{29} \cdot \sqrt{17}}', r' \approx 0.5855'], 630, 46, ['@Drittens', '@rund']),
            f(r'\varphi \approx \fc{54.16^\circ}', 770, 52, ein='@rund#2'),
            graf(W9, figuren=AB3)),
         sz('Stumpf',
            'Ist das Skalarprodukt negativ, wird auch der Cosinus negativ — und der Winkel stumpf. Für drei, minus eins und minus zwei, vier '
            'ist der Bruch rund minus null Komma sieben null sieben eins. Der Winkel misst hundertfünfunddreissig Grad. '
            'Korrigieren musst du nichts: Die Umkehrung des Cosinus liefert stumpfe Winkel von selbst.',
            f(pm(3, -1) + r' \cdot ' + pm(-2, 4) + r' = -6 - 4 = \fd{-10}', 300, 46, ein='@Für'),
            f(r'\cos\varphi = \dfrac{-10}{\sqrt{10} \cdot \sqrt{20}} \approx -0.7071', 480, 46, ein='@Bruch'),
            f(r'\varphi = \fd{135^\circ}', 620, 52, ein='@misst'),
            graf(fen(-4.5, 4.5, -3, 6), figuren=[wink([0, 0], -18.43, 116.57, 4, 70, ein='@stumpf'),
                                                *pfeil([0, 0], [3, -1], 1), *vn(3.6, -1.25, 'a', 1), *pfeil([0, 0], [-2, 4], 2), *vn(-2.3, 4.4, 'b', 2)])),
         sz('Eindeutig',
            'Warum ist das Ergebnis eindeutig? Dreht b einmal von a weg bis ganz auf die Gegenseite, fällt der Cosinus von eins über null '
            'bis minus eins — ohne je umzukehren. Zu jedem Cosinuswert gehört darum genau ein Winkel zwischen null und hundertachtzig Grad.',
            f(r'0^\circ \le \varphi \le 180^\circ', 300, 54, ein='@eindeutig'),
            f(r'1 \;\geq\; \cos\varphi \;\geq\; -1', 440, 54, ein='@fällt'),
            n('ein Cosinuswert —|genau ein Winkel', 580, 'blau', ein='@genau'),
            graf(W_DREH, figuren=drehbild(5, 4, [['@Dreht', {'w': 12}], ['@Gegenseite>+0.6', {'w': 180}]]))),
         sz('Runden',
            'Eine Falle: den Cosinus zu früh runden. Mit null Komma fünf neun statt null Komma fünf acht fünf fünf käme '
            'dreiundfünfzig Komma acht vier Grad heraus statt vierundfünfzig Komma eins sechs. '
            'Lass den Bruch im Rechner stehen und runde erst den Winkel.',
            stufen([r'\cos\varphi \approx 0.59', r' \;\Rightarrow\; \varphi \approx 53.84^\circ'], 300, 46, ['@Mit', '@käme']),
            f(r'\cos\varphi = \dfrac{13}{\sqrt{29} \cdot \sqrt{17}} \;\Rightarrow\; \varphi \approx \fc{54.16^\circ}', 450, 46, ein='@statt#2'),
            n('erst am Schluss runden', 620, 'blau', ein='@Lass'),
            graf(W9, figuren=AB3)),
         sz('Im Raum',
            'Im Raum ändert sich nur die Zahl der Komponenten. Für zwei, zwei, eins und vier, null, drei ist das Skalarprodukt elf. '
            'Die Beträge sind drei und fünf. Elf Fünfzehntel: Das gibt einen Winkel von rund zweiundvierzig Komma acht drei Grad.',
            f(pm(2, 2, 1) + r' \cdot ' + pm(4, 0, 3) + r'\phantom{ = 8 + 0 + 3 = 11}', 310, 46, ein='@Für', aus='@Skalarprodukt'),
            f(pm(2, 2, 1) + r' \cdot ' + pm(4, 0, 3) + r' = 8 + 0 + 3 = 11', 310, 46, ein='@Skalarprodukt', anim='fade'),
            f(r'|\vec a| = \sqrt{9} = 3, \quad |\vec b| = \sqrt{25} = 5', 500, 46, ein='@Beträge'),
            f(r'\cos\varphi = \dfrac{11}{15} \;\Rightarrow\; \varphi \approx \fc{42.83^\circ}', 640, 46, ein='@gibt')),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-winkel'
KAND3 = [(-2, 2), (2, 2), (0, 3), (-3, 0)]
clip('kontrolle-winkel', 'Skalarprodukt sehen: Kontrollfragen zur Winkelformel',
     'Fünf Fragen zum Zwischenwinkel: der Nenner der Winkelformel, ein rechter Winkel, ein negativer Cosinus, ein Winkel von 135° im Bild, ein unmöglicher Cosinus.',
     ['Zwischenwinkel', 'Winkelformel', 'Cosinus', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Cosinusform heisst: Skalarprodukt gleich Betrag mal Betrag mal Cosinus. '
            'Aufgelöst nach dem Cosinus steht das Produkt der beiden Beträge im Nenner.',
            f(r'\vec a \cdot \vec b = |\vec a| \cdot |\vec b| \cdot \cos\varphi', 300, 50, ein='@Cosinusform'),
            f(r'\cos\varphi = \dfrac{\vec a \cdot \vec b}{\fc{|\vec a| \cdot |\vec b|}}', 470, 58, ein='@Aufgelöst')),
         sz('Frage 2',
            'Das Skalarprodukt ist eins mal sechs plus drei mal minus zwei, also null. Der Cosinus ist null, der Winkel neunzig Grad — '
            'das Bild bestätigt es.',
            # Prüfbefund Clips M3: Die Vektoren liegen nicht auf den Achsen, und das Bild erscheint erst in der Auflösung —
            # sonst wäre der rechte Winkel abgelesen statt gerechnet.
            f(r'\fa{\vec a} = ' + pm(1, 3) + r', \quad \fb{\vec b} = ' + pm(6, -2), 300, 50, ein=0.05, gegeben=True),
            f(r'\vec a \cdot \vec b = 6 - 6 = 0 \;\Rightarrow\; \cos\varphi = 0', 490, 46, ein='@also'),
            f(r'\varphi = \fc{90^\circ}', 610, 52, ein='@Winkel'),
            graf(fen(-2.5, 7.5, -4.5, 5.5), ein='@Bild-0.6',
                 figuren=[recht([0, 0], -18.43, 71.57, 30, ein='@Bild'),
                          *pfeil([0, 0], [1, 3], 1, ein='@Bild-0.6'), *vn(1.0, 3.4, 'a', 1, ein='@Bild-0.6'),
                          *pfeil([0, 0], [6, -2], 2, ein='@Bild-0.6'), *vn(6.55, -2.5, 'b', 2, ein='@Bild-0.6')])),
         sz('Frage 3',
            'Ein negativer Cosinus heisst: stumpfer Winkel. Zu null Komma fünf gehören sechzig Grad, zu minus null Komma fünf '
            'die Ergänzung auf hundertachtzig: hundertzwanzig Grad.',
            f(r'\cos\varphi = -0.5', 300, 56, ein=0.05, gegeben=True),
            f(r'\cos 60^\circ = 0.5 \;\Rightarrow\; \varphi = 180^\circ - 60^\circ = \fc{120^\circ}', 450, 44, ein='@Ergänzung'),
            graf(fen(-4.5, 5.5, -3, 7), figuren=[wink([0, 0], 0, 120, 4, 70, ein=1.0),
                                                *pfeil([0, 0], [4, 0], 1, ein=1.0), *vn(4.5, -0.95, 'a', 1, ein=1.0),
                                                *pfeil([0, 0], [-2, 3.464], 2, ein=1.0), *vn(-2.3, 3.85, 'b', 2, ein=1.0)])),
         sz('Frage 4',
            'Hundertfünfunddreissig Grad ist ein stumpfer Winkel: neunzig plus fünfundvierzig. Der Pfeil nach minus zwei, zwei '
            'liegt fünfundvierzig Grad hinter der Senkrechten. Die Rechnung bestätigt es: Der Cosinus ist rund minus null Komma sieben null sieben eins.',
            f(r'\fa{\vec a} = ' + pm(3, 0), 290, 50, ein=0.05, gegeben=True),
            f(r'\cos\varphi = \dfrac{-6}{3 \cdot \sqrt{8}} \approx -0.7071', 480, 46, ein='@Rechnung'),
            f(r'\varphi = \fc{135^\circ}', 620, 52, ein='@Rechnung+2.5'),
            graf(W_KAND, figuren=flach(*[pfeil([0, 0], [x, y], 2, gegeben=True) for x, y in KAND3],
                                       pfeil([0, 0], [3, 0], 1, dicke=8, gegeben=True), vn(3.5, -0.95, 'a', 1, gegeben=True),
                                       [wink([0, 0], 0, 135, 4, 70, ein='@Pfeil')]))),
         sz('Frage 5',
            'Ein Cosinus liegt immer zwischen minus eins und eins. Eins Komma vier kann nicht stimmen. '
            'Meist ist der Nenner zu klein: Es fehlt ein Betrag, oder die Beträge wurden addiert statt multipliziert.',
            f(r'\cos\varphi = 1.4 \;\;?', 300, 56, ein=0.05, gegeben=True),
            f(r'-1 \;\le\; \cos\varphi \;\le\; 1', 450, 54, ein='@zwischen'),
            n('Nenner zu klein?|fehlt ein Betrag?|addiert statt multipliziert?', 590, 'blau', ein='@Meist')),
         merke('Zum Mitnehmen: Skalarprodukt durch Produkt der Beträge gibt den Cosinus. Ein negativer Cosinus heisst stumpfer Winkel. '
               'Runde erst den Winkel, nicht den Cosinus.',
               '@\\cos\\varphi = \\dfrac{\\vec a \\cdot \\vec b}{|\\vec a| \\cdot |\\vec b|}@|negativer Cosinus: stumpfer Winkel|erst den Winkel runden',
               graf(W9, figuren=AB3), g=40),
     ], [
         wahl('Frage 1', 'Was steht in der Winkelformel im Nenner?',
              ['|a| · |b|', '|a| + |b|', 'a · b'], 0,
              {0: 'Ja.',
               1: 'Schau auf die Cosinusform: Wie sind die Beträge dort verknüpft?',
               2: 'Das Skalarprodukt steht an anderer Stelle des Bruchs.'},
              rueck_sprich={1: 'Schau auf die Cosinusform: Wie sind die Beträge dort verknüpft?',
                            2: 'Das Skalarprodukt steht an anderer Stelle des Bruchs.'}, dreh_um=0),
         wahl('Frage 2', 'Wie gross ist der Zwischenwinkel der beiden Vektoren?',
              ['90°', '0°', '45°'], 0,
              {0: 'Ja.',
               1: 'Was ist hier null: der Winkel oder das Skalarprodukt?',
               2: 'Bilde zuerst das Skalarprodukt.'},
              sprich='Wie gross ist der Zwischenwinkel der Vektoren eins, drei und sechs, minus zwei?',
              rueck_sprich={1: 'Was ist hier null: der Winkel oder das Skalarprodukt?',
                            2: 'Bilde zuerst das Skalarprodukt.'}, dreh_um=2),
         wahl('Frage 3', 'Der Cosinus des Zwischenwinkels ist −0.5. Welcher Winkel gehört dazu?',
              ['120°', '60°', '−60°'], 0,
              {0: 'Ja.',
               1: 'Das gehört zu plus 0.5. Was bedeutet das Minus?',
               2: 'Der Zwischenwinkel liegt zwischen 0° und 180°.'},
              sprich='Der Cosinus des Zwischenwinkels ist minus null Komma fünf. Welcher Winkel gehört dazu?',
              rueck_sprich={1: 'Das gehört zu plus null Komma fünf. Was bedeutet das Minus?',
                            2: 'Der Zwischenwinkel liegt zwischen null und hundertachtzig Grad.'}, dreh_um=1),
         klick('Frage 4', 'Tipp auf die Spitze des orangen Pfeils, der mit dem blauen Vektor a den Winkel 135° einschliesst.',
               [-2, 2], 'Getroffen: 135° = 90° + 45°.',
               [{'bei': [2, 2], 'text': 'Dieser Winkel ist spitz. Gesucht ist ein stumpfer.',
                 'sprich': 'Dieser Winkel ist spitz. Gesucht ist ein stumpfer.'},
                {'bei': [0, 3], 'text': 'Das ist ein rechter Winkel.',
                 'sprich': 'Das ist ein rechter Winkel.'},
                {'bei': [-3, 0], 'text': 'Dieser Pfeil zeigt genau gegen a: 180°.',
                 'sprich': 'Dieser Pfeil zeigt genau gegen a: hundertachtzig Grad.'}],
               'Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.',
               sprich='Tipp auf die Spitze des orangen Pfeils, der mit dem blauen Vektor a den Winkel hundertfünfunddreissig Grad einschliesst.',
               falsch_sprich='Nicht getroffen. Tipp auf die Spitze eines orangen Pfeils.'),
         wahl('Frage 5', 'Lia erhält cos φ = 1.4. Was heisst das?',
              ['Sie hat sich verrechnet', 'Winkel über 180°', 'Die Vektoren sind parallel'], 0,
              {0: 'Ja.',
               1: 'Welche Werte kann ein Cosinus annehmen?',
               2: 'Parallel heisst: Cosinus 1 oder −1.'},
              sprich='Lia erhält für den Cosinus eins Komma vier. Was heisst das?',
              rueck_sprich={1: 'Welche Werte kann ein Cosinus annehmen?',
                            2: 'Parallel heisst: Cosinus eins oder minus eins.'}, dreh_um=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
CLIP = 'projektion'
W_PR = fen(-4.5, 5.5, -2.5, 7.5)
PR_A = [*pfeil([0, 0], [4, 2], 1), *vn(4.65, 1.75, 'a', 1)]
PR_B = [*pfeil([0, 0], [1, 3], 2), *vn(0.85, 3.45, 'b', 2)]
# b = (1, 3) dreht um 90° auf (−3, 1): gleiche Länge √10, die Spitze läuft auf dem Kreis (Prüfbefund Clips M4 — vorher fuhr sie
# auf der Sehne, und der Pfeil schrumpfte unterwegs auf √5).
PAR_PR = [['@Dreht', {'w': 71.565}], ['@hinaus>+1.0', {'w': 161.565}]]
BP, BQ = '3.162278*cosd(w)', '3.162278*sind(w)'
KF = '(4*%s+2*%s)/20' % (BP, BQ)                  # der Faktor k der Projektion von b auf a = (4, 2)
PAR_F = [['@Steht', {'w': 60}], ['@senkrecht>+0.3', {'w': 90}], ['@Und', {'w': 90}], ['@hinten>+0.3', {'w': 135}]]
clip('projektion', 'Skalarprodukt sehen: der Schatten als Vektor',
     'Die Normalprojektion eines Vektors auf einen anderen: ein Vielfaches von a, der Faktor aus dem Skalarprodukt. '
     'Probe mit dem Lot, der Schatten gegen a, und die Arbeit als Kraft in Wegrichtung mal Weg.',
     ['Normalprojektion', 'Skalarprodukt', 'Lot', 'Arbeit', 'Kraft in Wegrichtung'], [
         sz('Schatten als Vektor',
            'Bisher war der Schatten eine Länge. Jetzt wird er selbst zum Vektor: Das ist die Normalprojektion von b auf a, '
            'geschrieben b mit Index a. Sie liegt auf der Geraden von a und endet dort, wo das Lot von der Spitze von b auftrifft.',
            f(r'\fa{\vec a} = ' + pm(4, 2) + r', \quad \fb{\vec b} = ' + pm(1, 3), 290, 48, ein=0.4),
            n('Normalprojektion @\\fc{\\vec b_a}@:|Schatten von @\\fb{\\vec b}@ auf @\\fa{\\vec a}@', 470, 'gruen', ein='@Normalprojektion'),
            graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65]), *PR_A, *PR_B,
                                lotl([1, 3], [2, 1], ein='@Lot'), recht([2, 1], 26.57, 116.57, 24, ein='@Lot'),
                                *pfeil([0, 0], [2, 1], 3, dicke=10, ein='@Normalprojektion')])),
         sz('Faktor',
            'Der Schatten ist ein Vielfaches von a: k mal a. Den Faktor k liefert das Skalarprodukt: a mal b, geteilt durch das Quadrat '
            'des Betrags von a. Hier ist das zehn durch zwanzig, also ein halb. Der Schatten ist halb so lang wie a: zwei, eins.',
            f(r'\fc{\vec b_a} = k \cdot \fa{\vec a}', 280, 52, ein='@Vielfaches'),
            f(r'k = \dfrac{\vec a \cdot \vec b}{|\vec a|^2}', 430, 52, ein='@liefert'),
            stufen([r'= \dfrac{4 + 6}{16 + 4}', r' = 0.5'], 430, 46, ['@Hier', '@also'], x=LX + 330),
            f(r'\fc{\vec b_a} = 0.5 \cdot ' + pm(4, 2) + ' = ' + pm(2, 1), 620, 50, ein='@halb#2'),
            graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65]), *PR_A, *PR_B,
                                lotl([1, 3], [2, 1]), recht([2, 1], 26.57, 116.57, 24), *pfeil([0, 0], [2, 1], 3, dicke=10)])),
         sz('Probe',
            'Die Probe macht das Lot. Es ist b minus Schatten, also minus eins, zwei. Es muss senkrecht auf a stehen: '
            'vier mal minus eins plus zwei mal zwei gibt null. Die Rechnung stimmt.',
            f(r'\vec b - \fc{\vec b_a} = ' + pm(1, 3) + ' - ' + pm(2, 1) + ' = ' + pm(-1, 2), 300, 46, ein='@minus'),
            stufen([pm(4, 2) + r' \cdot ' + pm(-1, 2) + r' = -4 + 4', r' = 0'], 500, 46, ['@senkrecht', '@gibt']),
            n('Lot senkrecht auf @\\vec a@: stimmt', 650, 'gruen', ein='@stimmt'),
            graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65]), *PR_A, *PR_B, recht([2, 1], 26.57, 116.57, 24),
                                *pfeil([0, 0], [2, 1], 3, dicke=10), *pfeil([2, 1], [1, 3], 5, dicke=4, h=0.34)])),
         sz('Gegen a',
            'Dreht b über den rechten Winkel hinaus, wird das Skalarprodukt negativ — und der Faktor k auch. '
            'Der Schatten zeigt jetzt gegen a. Seine Länge bleibt trotzdem positiv: Darum stehen in der Formel für die Länge Betragsstriche.',
            f(r'\fb{\vec b} = ' + pm(-3, 1) + r': \quad \vec a \cdot \vec b = -12 + 2 = \fd{-10}', 290, 44, ein='@negativ'),
            f(r'k = \dfrac{-10}{20} = -0.5, \quad \fd{\vec b_a} = ' + pm(-2, -1), 430, 44, ein='@gegen'),
            f(r'|\vec b_a| = \dfrac{|\vec a \cdot \vec b|}{|\vec a|} = \dfrac{10}{\sqrt{20}} \approx 2.24', 620, 44, ein='@Darum'),
            graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65]),
                                _mit(schatten([0, 0], ['4*' + KF, '2*' + KF], 3), dict(parameter=PAR_PR, deckkraft='0.5*((4*%s+2*%s)>0.01)' % (BP, BQ))),
                                _mit(schatten([0, 0], ['4*' + KF, '2*' + KF], 4), dict(parameter=PAR_PR, deckkraft='0.5*((4*%s+2*%s)<-0.01)' % (BP, BQ))),
                                lotl([BP, BQ], ['4*' + KF, '2*' + KF], parameter=PAR_PR),
                                *PR_A, *pfeil([0, 0], [BP, BQ], 2, parameter=PAR_PR), *vn_folgt(9, 'b', 2)])),
         sz('Arbeit',
            'Die Physik braucht genau diesen Schatten. Zieht eine Kraft schräg zum Weg, zählt für die Arbeit nur ihr Anteil in Wegrichtung. '
            'Arbeit ist das Skalarprodukt von Kraft und Weg. Zwanzig Newton, sechs Meter, sechzig Grad: '
            'zwanzig mal sechs mal ein halb gibt sechzig Joule.',
            n('Kraft in Wegrichtung:|@20\\,\\text{N} \\cdot \\cos 60^\\circ = 10\\,\\text{N}@', 290, 'gruen', ein='@Anteil'),
            f(r'W = \fb{\vec F} \cdot \fa{\vec s} = |\vec F| \cdot |\vec s| \cdot \cos\varphi', 480, 46, ein='@Arbeit#2'),
            f(r'W = 20\,\text{N} \cdot 6\,\text{m} \cdot \cos 60^\circ = \fc{60\,\text{J}}', 610, 46, ein='@gibt'),
            graf(W_SCH, figuren=[schatten([0, 0], [2, 0], 3, ein='@Anteil'), lotl([2, 3.464], [2, 0], ein='@Anteil'),
                                 wink([0, 0], 0, 60, 5, 74), txt(1.5, 0.45, '60°', 5, 28),
                                 *pfeil([0, 0], [6, 0], 1), *vn(5.5, -1.5, 's', 1), *pfeil([0, 0], [2, 3.464], 2), *vn(2.0, 3.9, 'F', 2)])),
         sz('Bremsen',
            'Steht die Kraft senkrecht zum Weg, leistet sie keine Arbeit — wie stark sie auch ist. '
            'Und zeigt sie schräg nach hinten, wird die Arbeit negativ: Die Kraft bremst.',
            n('@90^\\circ@: keine Arbeit', 320, 'blau', ein='@keine'),
            n('stumpfer Winkel:|Arbeit negativ, die Kraft bremst', 480, 'rot', ein='@negativ'),
            graf(W_DREH, figuren=drehbild(6, 4, PAR_F, name_b='F', name_a='s'))),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-projektion'
# K liegt auf a, vertikal unter der Spitze von b: Wer das Lot auf die x-Achse fällt, tippt dorthin (L, N und K liegen auf a, M nicht)
MARK = [(2, 1, 'K', [2.3, 0.25]), (4, 2, 'L', [4.3, 1.25]), (3, 5, 'M', [3.3, 5.2]), (6, 3, 'N', [6.3, 2.3])]
clip('kontrolle-projektion', 'Skalarprodukt sehen: Kontrollfragen zu Projektion und Arbeit',
     'Fünf Fragen zur Normalprojektion und zur Arbeit: der Fusspunkt des Lots, die Länge der Projektion, ein negativer Faktor, '
     'Arbeit bei 60° und die bremsende Kraft.',
     ['Normalprojektion', 'Arbeit', 'Skalarprodukt', 'Kontrollfragen'], [
         sz('Frage 1',
            'Die Normalprojektion endet im Fusspunkt des Lots von der Spitze von b auf a. Das Lot steht senkrecht auf a — '
            'nicht auf der x-Achse. Es trifft a im Punkt L.',
            f(r'\fa{\vec a} = ' + pm(6, 3) + r', \quad \fb{\vec b} = ' + pm(2, 6), 290, 46, ein=0.05, gegeben=True),
            f(r'k = \dfrac{12 + 18}{36 + 9} = \dfrac{2}{3}, \quad \fc{\vec b_a} = ' + pm(4, 2), 480, 44, ein='@trifft'),
            graf(fen(-1.5, 7.5, -1.5, 7.5),
                 figuren=[*pfeil([0, 0], [6, 3], 1, gegeben=True), *vn(6.75, 3.3, 'a', 1, gegeben=True),
                          *pfeil([0, 0], [2, 6], 2, gegeben=True), *vn(1.8, 6.4, 'b', 2, gegeben=True),
                          lotl([2, 6], [4, 2], ein='@Lot'), recht([4, 2], 26.57, 116.57, 24, ein='@senkrecht'),
                          *pfeil([0, 0], [4, 2], 3, dicke=10, ein='@trifft')],
                 punkte=[pt(x, y, 5, nm, bei, gegeben=True) for x, y, nm, bei in MARK])),
         sz('Frage 2',
            'Die Länge ist der Betrag des Skalarprodukts, geteilt durch den Betrag von a: sechs durch drei, also zwei. '
            'Das Minus sagt nur, dass der Schatten gegen a zeigt.',
            f(r'\vec a \cdot \vec b = -6, \quad |\vec a| = 3', 300, 52, ein=0.05, gegeben=True),
            f(r'|\vec b_a| = \dfrac{|\vec a \cdot \vec b|}{|\vec a|} = \dfrac{6}{3} = \fc{2}', 470, 50, ein='@geteilt')),
         sz('Frage 3',
            'Ein negativer Faktor kehrt die Richtung um: Die Projektion zeigt gegen a. '
            'Das geschieht genau dann, wenn der Zwischenwinkel stumpf ist.',
            f(r'\vec b_a = k \cdot \vec a, \quad k \lt 0', 300, 52, ein=0.05, gegeben=True),
            n('@\\vec b_a@ zeigt gegen @\\vec a@:|der Zwischenwinkel ist stumpf', 460, 'rot', ein='@kehrt'),
            graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65], ein=1.0), lotl([-3, 1], [-2, -1], ein=1.0),
                                *pfeil([0, 0], [4, 2], 1, ein=1.0), *vn(4.65, 1.75, 'a', 1, ein=1.0),
                                *pfeil([0, 0], [-3, 1], 2, ein=1.0), *vn(-3.4, 1.35, 'b', 2, ein=1.0),
                                *pfeil([0, 0], [-2, -1], 4, dicke=10, ein='@kehrt')])),
         sz('Frage 4',
            'In Wegrichtung wirkt nur die halbe Kraft, denn der Cosinus von sechzig Grad ist ein halb: fünf Newton. '
            'Fünf Newton mal vier Meter gibt zwanzig Joule.',
            f(r'|\vec F| = 10\,\text{N}, \quad |\vec s| = 4\,\text{m}, \quad \varphi = 60^\circ', 300, 46, ein=0.05, gegeben=True),
            f(r'W = 10\,\text{N} \cdot 4\,\text{m} \cdot \cos 60^\circ = \fc{20\,\text{J}}', 460, 46, ein='@gibt'),
            graf(fen(-1.5, 6.5, -2.5, 5.5), figuren=[schatten([0, 0], [1.5, 0], 3, ein='@halbe'), lotl([1.5, 2.598], [1.5, 0], ein='@halbe'),
                                                    wink([0, 0], 0, 60, 5, 74, gegeben=True), txt(0.95, 0.3, '60°', 5, 24, gegeben=True),
                                                    *pfeil([0, 0], [4, 0], 1, gegeben=True), *vn(3.6, -1.35, 's', 1, gegeben=True),
                                                    *pfeil([0, 0], [1.5, 2.598], 2, gegeben=True), *vn(1.5, 3.0, 'F', 2, gegeben=True)])),
         sz('Frage 5',
            'Bremsen heisst: negative Arbeit. Das Skalarprodukt von Kraft und Weg ist negativ, wenn der Winkel stumpf ist — '
            'von den drei Winkeln also nur bei hundertfünfzig Grad.',
            n('bremsen: @W \\lt 0@', 300, 'blau', ein='@negative'),
            f(r'\cos\varphi \lt 0 \;\Leftrightarrow\; \varphi \gt 90^\circ', 440, 50, ein='@stumpf'),
            graf(W_DREH, figuren=drehbild(6, 4, [['@Bremsen+1.0', {'w': 30}], ['@stumpf>+0.5', {'w': 150}]], name_b='F', name_a='s', ein=1.0))),
         merke('Zum Mitnehmen: Die Normalprojektion ist ein Vielfaches von a. Der Faktor ist das Skalarprodukt, geteilt durch das Quadrat '
               'des Betrags von a. Ein negativer Faktor heisst: Der Schatten zeigt gegen a.',
               '@\\vec b_a = \\dfrac{\\vec a \\cdot \\vec b}{|\\vec a|^2} \\cdot \\vec a@|negativer Faktor: Schatten gegen @\\vec a@|Arbeit: @W = \\vec F \\cdot \\vec s@',
               graf(W_PR, figuren=[traeger([-4.3, -2.15], [5.3, 2.65]), *PR_A, *PR_B, lotl([1, 3], [2, 1]), *pfeil([0, 0], [2, 1], 3, dicke=10)]), g=40),
     ], [
         klick('Frage 1', 'Vier Punkte sind markiert. Tipp den an, in dem die Normalprojektion von b auf a endet.',
               [4, 2], 'Getroffen: Das Lot trifft a im Punkt L.',
               [{'bei': [2, 1], 'text': 'Das Lot fällt senkrecht auf a, nicht auf die x-Achse.',
                 'sprich': 'Das Lot fällt senkrecht auf a, nicht auf die x-Achse.'},
                {'bei': [3, 5], 'text': 'Die Normalprojektion liegt auf der Geraden von a.',
                 'sprich': 'Die Normalprojektion liegt auf der Geraden von a.'},
                {'bei': [6, 3], 'text': 'Das ist die Spitze von a. Wo trifft das Lot von der Spitze von b auf?',
                 'sprich': 'Das ist die Spitze von a. Wo trifft das Lot von der Spitze von b auf?'}],
               'Nicht getroffen. Tipp auf einen der vier markierten Punkte.',
               falsch_sprich='Nicht getroffen. Tipp auf einen der vier markierten Punkte.'),
         wahl('Frage 2', 'Du kennst a · b = −6 und |a| = 3. Wie lang ist die Normalprojektion von b auf a?',
              ['2', '−2', '18'], 0,
              {0: 'Ja.',
               1: 'Eine Länge ist nie negativ. Wozu dienen die Betragsstriche?',
               2: 'Schau die Formel an: Wird multipliziert oder geteilt?'},
              sprich='Du kennst das Skalarprodukt von a und b, minus sechs, und den Betrag von a, drei. '
                     'Wie lang ist die Normalprojektion von b auf a?',
              rueck_sprich={1: 'Eine Länge ist nie negativ. Wozu dienen die Betragsstriche?',
                            2: 'Schau die Formel an: Wird multipliziert oder geteilt?'}, dreh_um=1),
         wahl('Frage 3', 'Normalprojektion k · a mit negativem k: Was heisst das?',
              ['zeigt gegen a', 'länger als a', 'Rechenfehler'], 0,
              {0: 'Ja.',
               1: 'Die Länge hängt am Betrag von k.',
               2: 'Wann ist ein Skalarprodukt negativ?'},
              sprich='Die Normalprojektion ist k mal a, mit negativem k. Was heisst das?',
              rueck_sprich={1: 'Die Länge hängt am Betrag von k.',
                            2: 'Wann ist ein Skalarprodukt negativ?'}, dreh_um=2),
         wahl('Frage 4', 'Eine Kraft von 10 N zieht unter 60° zum Weg; der Weg ist 4 m lang. Wie gross ist die Arbeit?',
              ['20 J', '40 J', '34.6 J'], 0,
              {0: 'Ja.',
               1: 'Das wäre es, wenn die Kraft genau in Wegrichtung zöge.',
               2: 'Zur Kraft in Wegrichtung gehört die Ankathete. Welche Winkelfunktion passt?'},
              sprich='Eine Kraft von zehn Newton zieht unter sechzig Grad zum Weg. Der Weg ist vier Meter lang. Wie gross ist die Arbeit?',
              rueck_sprich={1: 'Das wäre es, wenn die Kraft genau in Wegrichtung zöge.',
                            2: 'Zur Kraft in Wegrichtung gehört die Ankathete. Welche Winkelfunktion passt?'}, dreh_um=0),
         wahl('Frage 5', 'Bei welchem Winkel zwischen Kraft und Weg bremst die Kraft?',
              ['150°', '90°', '30°'], 0,
              {0: 'Ja.',
               1: 'Bei 90° leistet die Kraft keine Arbeit — sie bremst auch nicht.',
               2: 'Hier zeigt die Kraft schräg nach vorn.'},
              rueck_sprich={1: 'Bei neunzig Grad leistet die Kraft keine Arbeit. Sie bremst auch nicht.',
                            2: 'Hier zeigt die Kraft schräg nach vorn.'}, dreh_um=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
CLIP = 'figuren'
W_DR = fen(-0.5, 8.5, -0.5, 8.5)
W_DR2 = fen(-4.5, 7.5, -2.5, 9.5)
DA, DB, DC = (1, 2), (6, 1), (4, 6)
DREI = [vieleck([DA, DB, DC])]
DREI_P = [pt(1, 2, 5, 'A', [0.45, 1.5], 'middle'), pt(6, 1, 5, 'B', [6.45, 0.6], 'middle'), pt(4, 6, 5, 'C', [4.1, 6.45], 'middle')]


def raumbild():
    """Quader 4 × 3 × 2 in senkrechter Parallelprojektion (Azimut 30°, Höhenwinkel 20°) — dieselbe Sicht wie die
    Simulation der Seite. Verdeckt sind die drei Kanten an der Ecke D."""
    a, el_, m = math.radians(30), math.radians(20), 1.25
    E = {'A': (0, 0, 0), 'B': (4, 0, 0), 'C': (4, 3, 0), 'D': (0, 3, 0), 'E': (0, 0, 2), 'F': (4, 0, 2), 'G': (4, 3, 2), 'H': (0, 3, 2)}

    def pr(p):
        x, y, z = p[0] - 2, p[1] - 1.5, p[2] - 1
        X, d = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        return [round(5 + m * X, 3), round(4.6 + m * (z * math.cos(el_) + d * math.sin(el_)), 3)]
    P = {k: pr(v) for k, v in E.items()}
    kanten = ['AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH']
    fig = [dict(art='strecke', von=P[k[0]], bis=P[k[1]], farbe=5, dicke=2 if 'D' in k else 4, **({'gestrichelt': True} if 'D' in k else {}))
           for k in kanten]
    mitte = pr((2, 1.5, 1))
    for k, p in P.items():
        d = (p[0] - mitte[0], p[1] - mitte[1])
        l = math.hypot(*d)
        fig.append(txt(round(p[0] + 0.42 * d[0] / l, 3), round(p[1] + 0.42 * d[1] / l - 0.14, 3), k, 5, 30))
    return P, fig


RP, RFIG = raumbild()
clip('figuren', 'Skalarprodukt sehen: Winkel in Figuren',
     'Winkel in Dreieck, Viereck und Quader aus den Koordinaten der Ecken: die richtigen zwei Vektoren wählen — beide von der Ecke weg —, '
     'rechte Winkel mit dem Skalarprodukt nachweisen, und dasselbe im Raum.',
     ['Winkel im Dreieck', 'Verbindungsvektor', 'Skalarprodukt', 'rechter Winkel', 'Quader'], [
         sz('Ecke',
            'Im Dreieck sind Punkte gegeben, keine Vektoren. Für den Winkel bei A brauchst du die beiden Vektoren, die in A beginnen: '
            'von A nach B und von A nach C. Beide entstehen als Spitze minus Fuss.',
            f(r'A(1 \mid 2), \quad B(6 \mid 1), \quad C(4 \mid 6)', 290, 46, ein=0.4),
            f(r'\fa{\vec{AB}} = ' + pm('6 - 1', '1 - 2') + ' = ' + pm(5, -1), 440, 46, ein='@nach'),
            f(r'\fb{\vec{AC}} = ' + pm('4 - 1', '6 - 2') + ' = ' + pm(3, 4), 620, 46, ein='@nach#2'),
            graf(W_DR, figuren=[*DREI, wink(DA, -11.31, 53.13, 3, 66, ein='@Winkel'),
                                *pfeil(DA, DB, 1, ein='@nach'), *pfeil(DA, DC, 2, ein='@nach#2')], punkte=DREI_P)),
         sz('Rechnen',
            'Jetzt die Winkelformel. Das Skalarprodukt: fünfzehn minus vier, also elf. Die Beträge: Wurzel aus sechsundzwanzig und fünf. '
            'Der Cosinus ist rund null Komma vier drei eins fünf, der Winkel Alpha rund vierundsechzig Komma vier vier Grad.',
            stufen([r'\fa{\vec{AB}} \cdot \fb{\vec{AC}}', r' = 15 - 4', r' = 11'], 290, 46, ['@Skalarprodukt', '@Skalarprodukt>', '@also']),
            f(r'|\vec{AB}| = \sqrt{26}, \quad |\vec{AC}| = 5', 410, 46, ein='@Beträge'),
            f(r'\cos\alpha = \dfrac{11}{\sqrt{26} \cdot 5} \approx 0.4315', 540, 46, ein='@Cosinus'),
            f(r'\alpha \approx \fc{64.44^\circ}', 690, 52, ein='@Alpha'),
            graf(W_DR, figuren=[*DREI, wink(DA, -11.31, 53.13, 3, 66), txt(2.0, 2.3, 'α', 3, 32, True, ein='@Alpha'),
                                *pfeil(DA, DB, 1), *pfeil(DA, DC, 2)], punkte=DREI_P)),
         sz('Falsche Richtung',
            'Vorsicht mit der Richtung. Nimmst du den Vektor von B nach A, zeigt ein Pfeil zur Ecke hin statt von ihr weg. '
            'Dann wechselt das Skalarprodukt sein Vorzeichen, und heraus kommen hundertfünfzehn Komma fünf sechs Grad: der Nebenwinkel. '
            'Beide Pfeile müssen in der Ecke beginnen.',
            f(r'\vec{BA} = ' + pm(-5, 1), 290, 46, ein='@Nimmst'),
            f(r'\vec{BA} \cdot \vec{AC} = -15 + 4 = -11', 450, 46, ein='@wechselt'),
            f(r'\varphi = 180^\circ - \alpha \approx 115.56^\circ', 570, 46, ein='@heraus'),
            n('Beide Pfeile beginnen in der Ecke.', 700, 'blau', ein='@Beide'),
            graf(W_DR2, figuren=[*DREI, wink(DA, 53.13, 168.69, 4, 60, ein='@heraus'), wink(DA, -11.31, 53.13, 3, 40),
                                 *pfeil(DA, DB, 1, aus='@Nimmst+1.2'), *pfeil(DB, DA, 5, ein='@Nimmst', aus='@zeigt+1.5'),
                                 *pfeil(DA, [-4, 3], 5, gestrichelt=True, ein='@zeigt+1.5'), *pfeil(DA, DC, 2)], punkte=DREI_P)),
         sz('Alle drei',
            'Dieselbe Rechnung bei B und bei C liefert rund sechsundfünfzig Komma acht neun und achtundfünfzig Komma sechs sieben Grad. '
            'Zur Kontrolle: Alle drei Winkel zusammen ergeben hundertachtzig Grad.',
            f(r'\alpha \approx 64.44^\circ', 290, 48, ein=0.4),
            f(r'\beta \approx 56.89^\circ', 400, 48, ein='@liefert'),
            f(r'\gamma \approx 58.67^\circ', 510, 48, ein='@liefert+3.2'),
            f(r'\alpha + \beta + \gamma = \fc{180.00^\circ}', 650, 50, ein='@zusammen'),
            graf(W_DR, figuren=[*DREI, wink(DA, -11.31, 53.13, 3, 66), wink(DB, 111.80, 168.69, 3, 66, ein='@liefert'),
                                wink(DC, 233.13, 291.80, 3, 66, ein='@liefert+3.2')], punkte=DREI_P)),
         sz('Rechter Winkel',
            'Für einen rechten Winkel brauchst du keinen Cosinus. Es genügt, dass das Skalarprodukt null ist. '
            'In diesem Parallelogramm: vier mal minus eins plus zwei mal zwei gibt null. '
            'Bei A steht ein rechter Winkel — das Parallelogramm ist ein Rechteck.',
            f(r'\fa{\vec{AB}} = ' + pm(4, 2) + r', \quad \fb{\vec{AD}} = ' + pm(-1, 2), 300, 46, ein='@Parallelogramm'),
            f(r'\vec{AB} \cdot \vec{AD} = -4 + 4 = 0', 480, 46, ein='@gibt'),
            n('rechter Winkel bei @A@:|ein Rechteck', 610, 'gruen', ein='@Bei'),
            graf(fen(-1.5, 7.5, -1.5, 7.5), figuren=[vieleck([(2, 1), (6, 3), (5, 5), (1, 3)]), recht([2, 1], 26.57, 116.57, 26, ein='@Bei'),
                                                    *pfeil([2, 1], [6, 3], 1, ein='@Parallelogramm'), *pfeil([2, 1], [1, 3], 2, ein='@Parallelogramm')],
                 punkte=[pt(2, 1, 5, 'A', [1.9, 0.35], 'middle'), pt(6, 3, 5, 'B', [6.45, 2.8], 'middle'),
                         pt(5, 5, 5, 'C', [5.2, 5.35], 'middle'), pt(1, 3, 5, 'D', [0.5, 3.1], 'middle')])),
         sz('Im Raum',
            'Im Raum geht es genauso — nur zeigt das Bild den Winkel verzerrt. Ein Quader mit den Kanten vier, drei und zwei: '
            'Die Raumdiagonale von A nach G ist vier, drei, zwei. Die Bodendiagonale von A nach C ist vier, drei, null. '
            'Das Skalarprodukt ist fünfundzwanzig, die Beträge sind Wurzel aus neunundzwanzig und fünf. '
            'Der Winkel misst rund einundzwanzig Komma acht null Grad — genau wie mit dem Hilfsdreieck A, C, G.',
            f(r'\fa{\vec{AG}} = ' + pm(4, 3, 2) + r', \quad \fb{\vec{AC}} = ' + pm(4, 3, 0), 300, 44, ein='@Raumdiagonale'),
            f(r'\vec{AG} \cdot \vec{AC} = 16 + 9 + 0 = 25', 490, 44, ein='@Skalarprodukt'),
            f(r'\cos\varphi = \dfrac{25}{\sqrt{29} \cdot 5} \approx 0.9285', 610, 44, ein='@Beträge'),
            f(r'\varphi \approx \fc{21.80^\circ}', 750, 50, ein='@misst'),
            graf(fen(0, 10, 0, 10, achsen=False),
                 figuren=[*RFIG, *pfeil(RP['A'], RP['G'], 1, ein='@Raumdiagonale'), *pfeil(RP['A'], RP['C'], 2, ein='@Bodendiagonale'),
                          dict(art='strecke', von=RP['C'], bis=RP['G'], farbe=3, dicke=5, ein='@Hilfsdreieck')])),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-figuren'
K1 = [(1, 1), (6, 2), (3, 6)]
K1P = [pt(1, 1, 5, 'A', [0.5, 0.5], 'middle', gegeben=True), pt(6, 2, 5, 'B', [6.45, 1.7], 'middle', gegeben=True),
       pt(3, 6, 5, 'C', [3.0, 6.4], 'middle', gegeben=True)]
K3 = [(1, 4), (3, 0), (7, 2)]
clip('kontrolle-figuren', 'Skalarprodukt sehen: Kontrollfragen zu Winkeln in Figuren',
     'Fünf Fragen zu Winkeln in Figuren: die richtigen Vektoren an einer Ecke, ein Winkel im Dreieck, der rechte Winkel, '
     'der Nebenwinkel und ein Parallelogramm mit rechtem Winkel.',
     ['Winkel im Dreieck', 'rechter Winkel', 'Nebenwinkel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Beide Vektoren beginnen in der Ecke B: von B nach A und von B nach C.',
            n('beide Pfeile von @B@ weg', 330, 'blau', ein='@beginnen'),
            graf(W_DR, figuren=[vieleck(K1, gegeben=True), wink(K1[1], 126.87, 191.31, 3, 60, ein='@beginnen'),
                                *pfeil(K1[1], K1[0], 1, ein='@beginnen'), *pfeil(K1[1], K1[2], 2, ein='@beginnen+1.2')], punkte=K1P)),
         sz('Frage 2',
            'Von A nach B ist vier, null; von A nach C ist zwei, zwei. Das Skalarprodukt ist acht, die Beträge sind vier und Wurzel aus acht. '
            'Der Cosinus ist rund null Komma sieben null sieben eins: fünfundvierzig Grad.',
            f(r'A(1 \mid 1), \quad B(5 \mid 1), \quad C(3 \mid 3)', 290, 46, ein=0.05, gegeben=True),
            f(r'\vec{AB} = ' + pm(4, 0) + r', \quad \vec{AC} = ' + pm(2, 2), 420, 44, ein='@Von'),
            stufen([r'\cos\alpha = \dfrac{8}{4 \cdot \sqrt{8}}', r' \approx 0.7071'], 600, 44, ['@Skalarprodukt', '@rund']),
            f(r'\alpha = \fc{45^\circ}', 730, 50, ein='@rund+2.2'),
            graf(fen(-0.5, 6.5, -1.5, 5.5), figuren=[vieleck([(1, 1), (5, 1), (3, 3)], gegeben=True), wink([1, 1], 0, 45, 3, 66, ein='@rund+2.2'),
                                                    *pfeil([1, 1], [5, 1], 1, ein=1.0), *pfeil([1, 1], [3, 3], 2, ein='@nach#2')],
                 punkte=[pt(1, 1, 5, 'A', [0.6, 0.5], 'middle', gegeben=True), pt(5, 1, 5, 'B', [5.4, 0.5], 'middle', gegeben=True),
                         pt(3, 3, 5, 'C', [3.0, 3.35], 'middle', gegeben=True)])),
         sz('Frage 3',
            'Prüf die Ecke B: Von B nach A ist minus zwei, vier; von B nach C ist vier, zwei. '
            'Minus acht plus acht gibt null. Der rechte Winkel liegt bei B.',
            f(r'A(1 \mid 4), \quad B(3 \mid 0), \quad C(7 \mid 2)', 290, 46, ein=0.05, gegeben=True),
            f(r'\vec{BA} \cdot \vec{BC} = ' + pm(-2, 4) + r' \cdot ' + pm(4, 2) + ' = 0', 460, 44, ein='@gibt'),
            graf(fen(-0.5, 8.5, -2.5, 6.5), figuren=[vieleck(K3, gegeben=True), recht([3, 0], 26.57, 116.57, 26, ein='@rechte'),
                                                    *pfeil([3, 0], [1, 4], 1, ein=1.0), *pfeil([3, 0], [7, 2], 2, ein='@nach#2')],
                 punkte=[pt(1, 4, 5, 'A', [0.9, 4.4], 'middle', gegeben=True), pt(3, 0, 5, 'B', [3.0, -0.95], 'middle', gegeben=True),
                         pt(7, 2, 5, 'C', [7.45, 2.1], 'middle', gegeben=True)])),
         sz('Frage 4',
            'Ein Pfeil zeigt zur Ecke hin: Tom hat den Nebenwinkel berechnet. Der Winkel im Dreieck ist die Ergänzung '
            'auf hundertachtzig Grad, also siebzig Grad.',
            f(r'\vec{BA} \text{ und } \vec{AC}: \quad 110^\circ', 300, 50, ein=0.05, gegeben=True),
            f(r'\alpha = 180^\circ - 110^\circ = \fc{70^\circ}', 460, 50, ein='@Ergänzung')),
         sz('Frage 5',
            'Skalarprodukt null heisst: Die Seiten bei A stehen senkrecht. Ein Parallelogramm mit einem rechten Winkel ist ein Rechteck. '
            'Ob es sogar ein Quadrat ist, verrät das Skalarprodukt nicht: Dafür müssten die Seiten gleich lang sein.',
            f(r'\vec{AB} \cdot \vec{AD} = 0', 300, 54, ein=0.05, gegeben=True),
            n('rechter Winkel bei @A@:|Rechteck', 440, 'gruen', ein='@Rechteck'),
            # Prüfbefund Clips M2: ein echtes Rechteck — AB = (6, 2), AD = (−1, 3), Skalarprodukt 0, Seiten √40 und √10.
            # Vorher stand hier ein Quadrat, und wer «ein Quadrat» gewählt hatte, sah sich vom Bild bestätigt.
            graf(fen(-1.5, 8.5, -1.5, 8.5), figuren=[vieleck([(2, 1), (8, 3), (7, 6), (1, 4)], ein=1.0), recht([2, 1], 18.43, 108.43, 26, ein='@Rechteck')],
                 punkte=[pt(2, 1, 5, 'A', [1.9, 0.3], 'middle', ein=1.0), pt(8, 3, 5, 'B', [8.1, 2.3], 'middle', ein=1.0),
                         pt(7, 6, 5, 'C', [7.2, 6.35], 'middle', ein=1.0), pt(1, 4, 5, 'D', [0.55, 4.3], 'middle', ein=1.0)])),
         merke('Zum Mitnehmen: Für den Winkel an einer Ecke beginnen beide Vektoren in dieser Ecke. Skalarprodukt null heisst rechter Winkel. '
               'Im Raum gilt dieselbe Formel — mit drei Komponenten.',
               'beide Vektoren von der Ecke weg|Skalarprodukt null: rechter Winkel|im Raum: drei Komponenten',
               graf(W_DR, figuren=[*DREI, wink(DA, -11.31, 53.13, 3, 66), *pfeil(DA, DB, 1), *pfeil(DA, DC, 2)], punkte=DREI_P)),
     ], [
         wahl('Frage 1', 'Welche zwei Vektoren brauchst du für den Winkel bei der Ecke B?',
              ['BA und BC', 'AB und BC', 'AB und AC'], 0,
              {0: 'Ja.',
               1: 'Wo beginnt der Vektor AB — und wo sollte er beginnen?',
               2: 'Diese beiden beginnen in A.'},
              rueck_sprich={1: 'Wo beginnt der Vektor von A nach B, und wo sollte er beginnen?',
                            2: 'Diese beiden beginnen in A.'}, dreh_um=1),
         wahl('Frage 2', 'Das Dreieck steht links und im Bild. Wie gross ist der Winkel bei A?',
              ['45°', '135°', '90°'], 0,
              {0: 'Ja.',
               1: 'Zeigen beide Vektoren von A weg?',
               2: 'Bilde das Skalarprodukt der Vektoren von A weg: Ist es null?'},
              rueck_sprich={1: 'Zeigen beide Vektoren von A weg?',
                            2: 'Bilde das Skalarprodukt der Vektoren von A weg: Ist es null?'}, dreh_um=2),
         klick('Frage 3', 'Dieses Dreieck hat einen rechten Winkel. Tipp die Ecke an, bei der er liegt.',
               [3, 0], 'Getroffen: −8 + 8 = 0.',
               [{'bei': [1, 4], 'text': 'Bilde die zwei Vektoren von A weg: Ist ihr Skalarprodukt null?',
                 'sprich': 'Bilde die zwei Vektoren von A weg: Ist ihr Skalarprodukt null?'},
                {'bei': [7, 2], 'text': 'Bilde die zwei Vektoren von C weg: Ist ihr Skalarprodukt null?',
                 'sprich': 'Bilde die zwei Vektoren von C weg: Ist ihr Skalarprodukt null?'}],
               'Nicht getroffen. Tipp auf eine der drei Ecken.',
               falsch_sprich='Nicht getroffen. Tipp auf eine der drei Ecken.'),
         wahl('Frage 4', 'Tom rechnet bei A mit BA und AC und erhält 110°. Wie gross ist der Winkel im Dreieck?',
              ['70°', '110°', '20°'], 0,
              {0: 'Ja.',
               1: 'Ein Pfeil zeigt zur Ecke hin. Was hat Tom berechnet?',
               2: 'Wie gross sind ein Winkel und sein Nebenwinkel zusammen?'},
              sprich='Tom rechnet bei A mit den Vektoren von B nach A und von A nach C. Er erhält hundertzehn Grad. '
                     'Wie gross ist der Winkel im Dreieck?',
              rueck_sprich={1: 'Ein Pfeil zeigt zur Ecke hin. Was hat Tom berechnet?',
                            2: 'Wie gross sind ein Winkel und sein Nebenwinkel zusammen?'}, dreh_um=0),
         wahl('Frage 5', 'Parallelogramm ABCD mit dem Skalarprodukt links: Was für ein Viereck ist es sicher?',
              ['ein Rechteck', 'ein Rhombus', 'ein Quadrat'], 0,
              {0: 'Ja.',
               1: 'Beim Rhombus stehen die Diagonalen senkrecht. Hier geht es um zwei Seiten.',
               2: 'Weisst du etwas über die Seitenlängen?'},
              sprich='In einem Parallelogramm A B C D ist das Skalarprodukt der Seitenvektoren von A nach B und von A nach D null. '
                     'Was für ein Viereck ist es sicher?',
              rueck_sprich={1: 'Beim Rhombus stehen die Diagonalen senkrecht. Hier geht es um zwei Seiten.',
                            2: 'Weisst du etwas über die Seitenlängen?'}, dreh_um=2),
     ], art='Kontrollclip')

if UNSCHARF:
    print('Anker über ein ähnlich geschriebenes Wort (%d verschiedene):' % len(set(UNSCHARF)))
    for u in sorted(set(UNSCHARF), key=UNSCHARF.index):
        print('  ', u)
if UNAUFGELOEST:
    print('Anker ohne Wortzeit (interpoliert, %d verschiedene):' % len(set(UNAUFGELOEST)))
    for u in sorted(set(UNAUFGELOEST), key=UNAUFGELOEST.index):
        print('  ', u)
# Wo steht die richtige Antwort? Über alle Wahlfragen soll keine Position überwiegen (HOWTO §15).
alle = [p for l in RICHTIG.values() for p in l]
print('richtige Antwort an Position 1/2/3:', [alle.count(i) for i in range(3)], RICHTIG)
