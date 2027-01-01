"""Baut die zehn Clips des Leitprogramms «Vektoren: Begriff und Komponenten» (SP 4.3a): je Kapitel ein
Einführungsclip und ein Kontrollclip (vier Wahlfragen, eine Klickfrage). Reihe «Pfeile rechnen».

    python3 scripts/lp/vektoren-komponenten/clips.py        # schreibt clips/s4-3a-lp-*.json

Danach vertonen, messen, kürzen und bauen — der ganze Ablauf steht in README.md. Gebaut wird immer mit Namen
(`python3 scripts/build-clips.py s4-3a-lp-<clip>`), nie ohne: clips.json und clips.html gehören allen.

Farben wie auf der Seite: Blau = a, Orange = b, Grün = Ergebnis oder Ziel, Rot = Fehlerbild, Tinte = Punkte, Schritte.
Pfeile, die stehen, sind `strecken` mit "pfeil"; Pfeile, die wandern, wachsen oder drehen, sind aus zwei Figuren
gebaut (Schaft und Spitze), weil der Clip-Bauer nur Figuren bewegt. Fragetexte und Antworten sind reiner Text:
Vektoren stehen dort als «oben …, unten …»; die Spalte dazu zeigt die Bühne. `_vektor` am Grafen nennt der
Sperrliste (sperre.py) die Vektoren, die nur in solchem Text vorkommen.
"""
import math
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's4-3a-lp-'
NAMEN = ['pfeil-vektor', 'kontrolle-pfeil-vektor', 'addieren', 'kontrolle-addieren', 'betrag', 'kontrolle-betrag',
         'polarform', 'kontrolle-polarform', 'zerlegen', 'kontrolle-zerlegen']
GX, GY, GB, GH, LX = 1010, 175, 760, 760, 150
WZ = json.load(open(HIER + 'wortzeiten.json')) if os.path.exists(HIER + 'wortzeiten.json') else {}
CLIP = None          # Name des Clips, dessen Szenen gerade entstehen (für die Wortzeiten)
UNAUFGELOEST = []
GESCHAETZT = []      # Anker ohne Wortzeiten (Clip oder Szene fehlt in wortzeiten.json, oder der Sprechertext ist neu)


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
            # Klammer = Abstand der beiden gemessenen Nachbarwörter: so weit kann die Interpolation höchstens danebenliegen
            # (erstes oder letztes Wort der Szene: nur ein Nachbar, 0.35 s je Wort daneben — keine Klammer zu messen)
            klammer = (W[zu[nach]][1] - W[zu[vor]][2]) if (vor is not None and nach is not None) else 0.0
            UNAUFGELOEST.append('%s / %s: «%s» #%d interpoliert (%.2f s, Klammer %.2f s)' % (CLIP, szene, wort, nr, t, klammer))
            if klammer > 1.5:
                print('   WEITE KLAMMER: %s / %s: «%s» #%d bei %.2f s, Nachbarn %.2f s auseinander' % (CLIP, szene, wort, nr, t, klammer))
            return round(t + (0.35 if ende else 0) + dt, 2)
    # Schätzung aus der Lage im Text (vor der Vertonung). Gibt es Wortzeiten, ist das ein Fehler: Am Schluss bricht
    # das Skript ab (ausser mit VOR_VERTONUNG=1) — sonst bleibt ein überschriebener Name oder ein fehlender Clip still.
    GESCHAETZT.append('%s / %s: «%s» #%d' % (CLIP, szene, wort, nr))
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


def f(t, y, g=52, ein=0.8, x=LX, **kw):
    d = dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)
    d.update(kw)
    return d


def n(t, y, farbe='blau', g=44, ein=2.4, **kw):
    d = dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)
    d.update(kw)
    return d


def stufen(y, g, *teile, **kw):
    """Eine Formelzeile, die in Stufen erscheint: teile = (TeX, ein), … — die Rechnung beim Satz, der sie nennt, das
    Ergebnis erst beim gesprochenen Ergebniswort (Prüfung 27.12.2026, M1/M2: Ergebnisse standen bis 6 s vor dem Wort
    im Bild). Jede Stufe ist ein eigenes Formel-Element mit der GANZEN Zeile; was nicht dran ist, steht als \\phantom.
    So liegen alle Stufen deckungsgleich (pruef-clip.mjs nimmt deckungsgleiche Kästen als Stapel)."""
    # Jede Stufe in eigenen Klammern (ein Ord-Atom): Sonst setzt TeX nach einer Spalte (Inner-Atom) einen schmalen
    # Abstand, den das \\phantom derselben Spalte nicht bekommt — die Stufen lägen 8 px auseinander.
    seg = ['{' + ('' if j == 0 else '{}') + t + '}' for j, (t, _) in enumerate(teile)]
    return [f(''.join(sg if j == i else r'\phantom{' + sg + '}' for j, sg in enumerate(seg)), y, g, ein=ein, **kw)
            for i, (_, ein) in enumerate(teile)]


def titel(t, y=280, g=80):
    return dict(typ='titel', text=t, x=LX, y=y, groesse=g)


TEILE = ('kurven', 'geraden', 'parabeln', 'punkte', 'strecken', 'figuren', 'texte', 'flaechen')


def sz(name, spr, *el):
    s = dict(name=name, layout='zentriert', oben=200, sprecher=spr, elemente=list(el))
    _aufloesen(s['elemente'], name, spr)
    frage = name.startswith('Frage')
    spaeter = []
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
            # Antwort (ab 1.0 s).
            e['ein'] = round(max(e.get('ein', 1.0), 1.0), 2)
            spaeter.append(e)
    # … und je mindestens 0.6 s nach der Zeile davor — geordnet nach der ZEIT, nicht nach der Stelle im Drehbuch:
    # Sonst schiebt eine späte Formel die Notiz, die zum ersten Satz gehört, hinter ihren Satz (Prüfung 27.12.2026, M2).
    vorher = None
    for e in sorted(spaeter, key=lambda e: e['ein']):
        if vorher is not None and e['ein'] < vorher + 0.6:
            e['ein'] = round(vorher + 0.6, 2)
        vorher = e['ein']
    return s


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.4, dreh_um=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild).

    `dreh_um` legt die Drehung von Hand fest, wo der Zufall der Prüfsumme die richtige Antwort in einem
    Clip viermal an dieselbe Stelle gesetzt hätte (Verteilung am Schluss des Skripts)."""
    k = zlib.crc32((szene + '|' + text).encode('utf-8')) % len(opt) if dreh_um is None else dreh_um
    dreh = lambda i: (i - k) % len(opt)
    opt = [opt[(i + k) % len(opt)] for i in range(len(opt))]
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'kopf': 'Kontrollfrage', 'text': text, 'optionen': opt,
         'richtig': dreh(richtig), 'rueck': {str(dreh(i)): v for i, v in rueck.items()}}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(dreh(i)): v for i, v in rueck_sprich.items()}
    return d


def klick(szene, text, ziel, richtig_text, fallen, falsch_text, sprich=None, falsch_sprich=None,
          tol=0.49, bei=0.4, eingabe=('x', 'y')):
    d = {'szene': szene, 'bei': bei, 'typ': 'klick', 'kopf': 'Kontrollfrage', 'text': text, 'ziel': ziel, 'toleranz': tol,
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
         'schlagworte': schlag, 'themenbereich': 'Vektorgeometrie · Grundlagen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '4 · Stereometrie und Vektorgeometrie',
         'lektion': ['s4-3a'], 'stufe': ['BM1', 'BM2'], 'datum': '2026-12-27' if name in ('pfeil-vektor', 'zerlegen') else '2027-01-01',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Pfeile rechnen', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms vektoren-komponenten; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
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




# ───────────────────────────────────────────── Bild mit Pfeilen

W8 = fen(-7.5, 7.5, -7.5, 7.5)
W11 = fen(-11, 11, -11, 11, xt=[-10, -8, -6, -4, -2, 2, 4, 6, 8, 10], yt=[-10, -8, -6, -4, -2, 2, 4, 6, 8, 10])
VEKTORBUCHSTABEN = set('abcevFR')       # bekommen im Bild einen kleinen Pfeil über den Buchstaben (s, t sind Zahlen)


def _z(v):
    return ('%g' % v).replace('-', '−')


class Bild:
    """Sammelt die Teile eines Grafen. Alle Masse in Fensterkoordinaten; die Pfeilspitze ist so gross wie die der
    stehenden Pfeile (22 px), umgerechnet auf das Fenster."""

    def __init__(self, W, **kw):
        self.W, self.kw = W, kw
        self.e = (W['xbereich'][1] - W['xbereich'][0]) / GB      # Fenstereinheiten je Pixel
        self.st, self.tx, self.pk, self.fg, self.vek = [], [], [], [], []

    # stehender Pfeil; name: Beschriftung neben der Mitte (seite = +1 links der Pfeilrichtung, −1 rechts)
    def pfeil(self, a, b, farbe=1, name=None, seite=1, ab=30, lage=0.5, **kw):
        d = dict(von=list(a), bis=list(b), farbe=farbe, pfeil=True, dicke=6)
        d.update({k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben', 'gestrichelt', 'dicke')})
        self.st.append(d)
        if name:
            self.name(a, b, name, farbe, seite, ab, lage, **{k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')})
        return self

    def name(self, a, b, text, farbe=1, seite=1, ab=30, lage=0.5, **kw):
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / L * seite, (b[0] - a[0]) / L * seite
        self.vname(text, [a[0] + (b[0] - a[0]) * lage + nx * ab * self.e, a[1] + (b[1] - a[1]) * lage + ny * ab * self.e - 10 * self.e],
                   farbe, **kw)
        return self

    def vname(self, text, bei, farbe=1, g=34, **kw):
        """Vektorname mit eigenem Pfeil über dem Buchstaben, um `bei` zentriert. Der Pfeil ist gezeichnet, nicht das
        Zeichen U+20D7: Das fehlt in manchen Schriften und säße je nach Gerät anders."""
        zeit = {k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')}
        stuecke = re.findall(r'[A-Za-z][₁₂]?|[^A-Za-z]+', text)
        breite = lambda t: sum({' ': 0.26, '·': 0.3, '₁': 0.36, '₂': 0.36}.get(c, 0.58) for c in t) * g
        x = bei[0] - sum(breite(t) for t in stuecke) / 2 * self.e
        for t in stuecke:
            w = breite(t) * self.e
            self.tx.append(dict(text=t, bei=[round(x + w / 2, 3), round(bei[1], 3)], farbe=farbe, groesse=g, anker='middle', **zeit))
            if t[0] in VEKTORBUCHSTABEN:
                wb = 0.58 * g * self.e
                h = (0.98 if t[0] in 'bFR' else 0.76) * g * self.e
                self.st.append(dict(von=[round(x + 0.04 * g * self.e, 3), round(bei[1] + h, 3)],
                                    bis=[round(x + wb + 0.06 * g * self.e, 3), round(bei[1] + h, 3)],
                                    farbe=farbe, pfeil=True, dicke=3, spitze=9, _name=True, **zeit))
            x += w
        return self

    def text(self, text, bei, farbe=5, g=34, anker='middle', **kw):
        d = dict(text=text, bei=list(bei), farbe=farbe, groesse=g, anker=anker)
        d.update(kw)
        self.tx.append(d)
        return self

    def punkt(self, x, y, text=None, bei=None, anker='start', farbe=5, **kw):
        self.pk.append(pt(x, y, farbe, text, bei, anker, **kw))
        return self

    def linie(self, a, b, farbe=5, **kw):
        self.st.append(lot(list(a), list(b), farbe, **kw))
        return self

    # Komponentenschritte: erst waagrecht, dann senkrecht, mit den Zahlen daran
    def schritte(self, a, b, ein=None, ein2=None, farbe=5, zahlen=True, einheit='', **kw):
        dx, dy = b[0] - a[0], b[1] - a[1]
        zeit = {k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')}
        e1 = dict(zeit, **({'ein': ein} if ein is not None else {}))
        e2 = dict(zeit, **({'ein': ein2 if ein2 is not None else ein} if (ein2 is not None or ein is not None) else {}))
        if dx:
            self.linie(a, [b[0], a[1]], farbe, **e1)
            if zahlen:
                # unter dem Schritt, wenn es nach oben geht (ausserhalb des Dreiecks),
                # und nie in das Band der Skalenzahlen unter der x-Achse
                unten = dy >= 0
                if -62 * self.e < a[1] + (-42 if unten else 18) * self.e < 6 * self.e and not kw.get('achsenfrei'):
                    unten = not unten
                self.text(_z(dx) + einheit, [a[0] + dx / 2, a[1] + (-42 if unten else 18) * self.e], farbe, 30, **e1)
        if dy:
            self.linie([b[0], a[1]], b, farbe, **e2)
            if zahlen:
                rechts = dx >= 0                     # ausserhalb des Dreiecks — aber nie im Band der Skalenzahlen links der y-Achse
                xl = b[0] + (14 if rechts else -14) * self.e
                if not kw.get('achsenfrei') and ((rechts and -90 * self.e < xl < -6 * self.e) or (not rechts and -48 * self.e < xl < 34 * self.e)):
                    rechts = not rechts
                if kw.get('innen'):                  # ins Dreieck hinein, wenn aussen ein anderer Pfeil liegt
                    rechts = not rechts
                # nicht auf die x-Achse und nicht in ihr Zahlenband: sonst rutscht die Zahl den Schritt entlang
                ym = next((y for y in (a[1] + q * dy - 10 * self.e for q in (0.5, 0.32, 0.68, 0.2, 0.8))
                           if kw.get('achsenfrei') or not -62 * self.e < y < 6 * self.e), a[1] + dy / 2 - 10 * self.e)
                self.text(_z(dy) + einheit, [b[0] + (14 if rechts else -14) * self.e, ym], farbe, 30,
                          'start' if rechts else 'end', **e2)
        return self

    def _kopf(self, a, b, r=None):
        h = 22 * self.e
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            u = r or (1, 0)
        else:
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        k = min(h, L) if L >= 1e-9 else 0
        return ([list(a), [b[0] - u[0] * k * 0.8, b[1] - u[1] * k * 0.8]],
                [list(b), [b[0] - u[0] * k - u[1] * k * 0.45, b[1] - u[1] * k + u[0] * k * 0.45],
                 [b[0] - u[0] * k + u[1] * k * 0.45, b[1] - u[1] * k - u[0] * k * 0.45]])

    # Pfeil, der wandert oder wächst: stuetzen = [[t, Fuss, Spitze], …]; zwischen zwei Stützpunkten läuft jede Ecke
    # geradlinig — richtig für Verschieben und für Strecken in fester Richtung.
    def wander(self, stuetzen, farbe=1, **kw):
        s0, k0 = self._kopf(stuetzen[0][1], stuetzen[0][2])
        zeit = {k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')}
        schaft = dict(art='strecke', von=s0[0], bis=s0[1], farbe=farbe, dicke=kw.get('dicke', 6), bewegung=[], **zeit)
        spitze = dict(art='vieleck', punkte=k0, farbe=farbe, fuellung=1, dicke=1, bewegung=[], **zeit)
        for t, a, b in stuetzen:
            s, k = self._kopf(a, b)
            schaft['bewegung'].append([t, {'von': s[0], 'bis': s[1]}])
            spitze['bewegung'].append([t, {'punkte': k}])
        self.fg += [schaft, spitze]
        return self

    # Pfeil vom Ursprung, der dreht: Länge r, Winkel w (Grad) aus `parameter` = [[t, {'w': …}], …]
    def dreh(self, r, parameter, farbe=1, bogen=None, **kw):
        h = 22 * self.e
        zeit = {k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')}
        P = lambda: [list(p) for p in parameter]
        self.fg.append(dict(art='strecke', von=[0, 0], bis=['%g*cosd(w)' % (r - 0.8 * h), '%g*sind(w)' % (r - 0.8 * h)],
                            farbe=farbe, dicke=6, parameter=P(), **zeit))
        self.fg.append(dict(art='vieleck', farbe=farbe, fuellung=1, dicke=1, parameter=P(), **zeit,
                            punkte=[['%g*cosd(w)' % r, '%g*sind(w)' % r],
                                    ['%g*cosd(w)+%g*sind(w)' % (r - h, 0.45 * h), '%g*sind(w)-%g*cosd(w)' % (r - h, 0.45 * h)],
                                    ['%g*cosd(w)-%g*sind(w)' % (r - h, 0.45 * h), '%g*sind(w)+%g*cosd(w)' % (r - h, 0.45 * h)]]))
        if bogen:
            self.fg.append(dict(art='bogen', m=[0, 0], r=bogen, von=0, bis='w', farbe=2, dicke=5, parameter=P(), **zeit))
        return self

    def bogen(self, r, von, bis, farbe=2, **kw):
        self.fg.append(dict(art='bogen', m=[0, 0], r=r, von=von, bis=bis, farbe=farbe, dicke=5, **kw))
        return self

    def figur(self, **kw):
        self.fg.append(kw)
        return self

    def merk(self, *vektoren):
        self.vek += [list(v) for v in vektoren]
        return self

    def g(self, **kw):
        teile = dict(self.kw)
        for k, v in (('strecken', self.st), ('texte', self.tx), ('punkte', self.pk), ('figuren', self.fg)):
            if v:
                teile[k] = v
        if self.vek:
            teile['_vektor'] = self.vek
        teile.update(kw)
        return graf(self.W, **teile)


def spalte(*k):
    return r'\begin{pmatrix} ' + r' \\ '.join(str(v) for v in k) + r' \end{pmatrix}'


VA, VB, VC = r'\fa{\vec{a}}', r'\fb{\vec{b}}', r'\fc{\vec{c}}'

# ════════════════════════════════════════════════ Kapitel 1 · Einführung
CLIP = 'pfeil-vektor'
clip('pfeil-vektor', 'Pfeile rechnen: Vektor, Pfeil und Komponenten',
     'Ein Vektor ist eine Verschiebung; viele Pfeile zeigen denselben Vektor. Komponenten als Schritte ablesen, den '
     'Verbindungsvektor als «Spitze minus Fuss» rechnen, Ortsvektor und Punkt auseinanderhalten — in der Ebene und im Raum.',
     ['Vektor', 'Pfeil', 'Komponenten', 'Verbindungsvektor', 'Ortsvektor', 'Spitze minus Fuss'], [
         sz('Verschiebung',
            'Vier Schritte nach rechts, fünf nach oben. Diese Anweisung sagt nicht, wo du startest. '
            'Sie sagt nur, wie weit es geht und in welche Richtung. Genau das ist ein Vektor: eine Verschiebung.',
            titel('Was ist ein Vektor?', 270, 70),
            n('4 nach rechts,|5 nach oben', 420, 'tinte', 50, ein=0.4),
            n('ein Vektor ist|eine Verschiebung', 610, 'blau', 52, ein='@Genau'),
            Bild(W8).punkt(-6, -5, ein=0.3).schritte([-6, -5], [-2, 0], ein='@Schritte', ein2='@oben-0.4')
            .pfeil([-6, -5], [-2, 0], 1, ein='@oben+0.5')
            .punkt(1, -2, ein='@startest-0.4').pfeil([1, -2], [5, 3], 1, ein='@startest+0.3').g()),
         sz('Viele Pfeile',
            'Gezeichnet wird ein Vektor als Pfeil. Aber Achtung: Der Pfeil ist nicht der Vektor. '
            'Verschieb den Pfeil, ohne ihn zu drehen: Er zeigt immer noch dieselbe Verschiebung. '
            'Alle diese Pfeile sind gleich lang, parallel und gleich gerichtet. Sie zeigen denselben Vektor.',
            n('ein Vektor —|viele Pfeile', 330, 'blau', 58, ein='@Achtung'),
            n('gleich lang, parallel,|gleich gerichtet', 570, 'tinte', 46, ein='@Alle'),
            Bild(W8).pfeil([-6, -5], [-2, 0], 1, 'a', ein=0.3)
            .wander([['@Verschieb', [-6, -5], [-2, 0]], ['@Verschieb+1.6', [1, -7], [5, -2]], ['@Er', [1, -7], [5, -2]],
                     ['@Er+1.6', [-3, 1], [1, 6]], ['@Alle', [-3, 1], [1, 6]], ['@Alle+1.6', [3, 1], [7, 6]]], 1, ein='@Verschieb')
            .pfeil([1, -7], [5, -2], 1, 'a', -1, ein='@Verschieb+1.6').pfeil([-3, 1], [1, 6], 1, 'a', ein='@Er+1.6')
            .pfeil([3, 1], [7, 6], 1, 'a', -1, ein='@Alle+1.6').g()),
         sz('Komponenten',
            'Aufgeschrieben wird der Vektor als Spalte: oben die Schritte in x-Richtung, unten die Schritte in y-Richtung. '
            'Das sind seine Komponenten. Nach links und nach unten zählen negativ. '
            'Minus drei, zwei heisst also: drei nach links, zwei nach oben.',
            f(VA + ' = ' + spalte(4, 5), 260, 58, ein='@Spalte'),
            n('oben: Schritte in @x@-Richtung|unten: Schritte in @y@-Richtung', 455, 'tinte', 40, ein='@oben'),
            f(VB + ' = ' + spalte(-3, 2), 610, 58, ein='@Minus'),
            n('links und unten: negativ', 810, 'blau', 42, ein='@negativ-0.5'),
            Bild(W8).pfeil([1, 1], [5, 6], 1, 'a', ein=0.3).schritte([1, 1], [5, 6], ein='@oben', ein2='@unten')
            .pfeil([-1, -5], [-4, -3], 2, 'b', ein='@Minus').schritte([-1, -5], [-4, -3], ein='@heisst', ein2='@heisst+1.4').g()),
         sz('Verbindungsvektor',
            'Zwei Punkte legen einen Vektor fest: den Verbindungsvektor von A nach B. '
            'Die Regel heisst Spitze minus Fuss: die Koordinaten von B minus die Koordinaten von A. '
            'Hier geht es sieben nach rechts und vier nach unten. '
            'Beachte die Schreibweise: Punkte stehen in einer Zeile, Vektoren in einer Spalte.',
            n('@A(-6 \\mid 2)@,  @B(1 \\mid -2)@', 270, 'tinte', 46, ein=0.4),
            *stufen(400, 50, (r'\vec{AB} = ' + spalte('1 - (-6)', '-2 - 2'), '@Regel'), (r'= \fa{' + spalte(7, -4) + '}', '@sieben')),
            n('Spitze minus Fuss', 570, 'blau', 50, ein='@Spitze'),
            n('Punkt: Zeile  ·  Vektor: Spalte', 690, 'tinte', 40, ein='@Beachte'),
            Bild(W8).punkt(-6, 2, 'A', [-6.3, 2.6], 'end', ein=0.3).punkt(1, -2, 'B', [1.4, -2.9], ein=0.3)
            .pfeil([-6, 2], [1, -2], 1, ein='@Verbindungsvektor').schritte([-6, 2], [1, -2], ein='@Hier', ein2='@rechts').g()),
         sz('Ortsvektor',
            'Ein besonderer Fall: Der Pfeil startet im Ursprung. Dann endet er in dem Punkt, der dieselben Zahlen trägt. '
            'Dieser Vektor heisst Ortsvektor des Punkts. Gleiche Zahlen, aber zwei verschiedene Dinge: '
            'Der Punkt ist ein Ort, der Vektor eine Verschiebung.',
            n('@P(-4 \\mid 5)@', 280, 'tinte', 50, ein=0.4),
            f(r'\fa{\vec{r}_P} = ' + spalte(-4, 5), 400, 58, ein='@Ortsvektor'),
            n('Punkt: ein Ort|Vektor: eine Verschiebung', 590, 'blau', 46, ein='@Gleiche'),
            Bild(W8).punkt(-4, 5, 'P', [-4.4, 5.6], 'end', ein=0.3)
            .wander([['@startet', [0, 0], [0, 0]], ['@startet+1.4', [0, 0], [-4, 5]]], 1, ein='@startet').merk([-4, 5])
            .schritte([0, 0], [-4, 5], ein='@dieselben', ein2='@dieselben+0.5').g()),
         sz('Im Raum',
            'Im Raum kommt eine dritte Komponente dazu: die Schritte in z-Richtung. '
            'Gerechnet wird genau gleich: Spitze minus Fuss, Zeile für Zeile.',
            n('@A(2 \\mid -3 \\mid 1)@,  @B(5 \\mid 1 \\mid -1)@', 290, 'tinte', 46, ein=0.4),
            f(r'\vec{AB} = ' + spalte('5 - 2', '1 - (-3)', '-1 - 1') + r' = \fa{' + spalte(3, 4, -2) + '}', 440, 52, ein='@Gerechnet'),
            n('drei Komponenten:|@x@, @y@ und @z@', 690, 'blau', 46, ein='@dritte')),
         merke('Zum Mitnehmen: Ein Vektor ist eine Verschiebung. Jeder Pfeil mit dieser Länge und Richtung zeigt ihn. '
               'Seine Komponenten liest du als Schritte ab — oder du rechnest Spitze minus Fuss.',
               'Vektor = Verschiebung|ein Vektor, viele Pfeile|Komponenten: Spitze minus Fuss',
               Bild(W8).pfeil([-6, -5], [-2, 0], 1, 'a').pfeil([1, -7], [5, -2], 1, 'a', -1, ein='@Jeder')
               .pfeil([-3, 1], [1, 6], 1, 'a', ein='@Jeder+0.4').schritte([-3, 1], [1, 6], ein='@Schritte').g()),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 1 · Kontrolle
CLIP = 'kontrolle-pfeil-vektor'
OU = lambda o, u: 'oben %s, unten %s' % (_z(o), _z(u))
WK6 = fen(-2.5, 3.5, -1.5, 4.5)
clip('kontrolle-pfeil-vektor', 'Pfeile rechnen: Kontrollfragen zu Vektor und Pfeil',
     'Fünf Fragen zu Vektor und Pfeil: Komponenten ablesen, einen Pfeil ansetzen, Spitze minus Fuss rechnen, '
     'Vektor und Gegenrichtung unterscheiden, Ortsvektor und Punkt. Der Clip hält an, fragt und löst dann auf.',
     ['Vektor', 'Komponenten', 'Verbindungsvektor', 'Ortsvektor', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zähl die Schritte vom Fuss zur Spitze: sieben nach rechts, zwei nach unten. '
            'Wo der Pfeil im Bild liegt, spielt keine Rolle.',
            f(VA + ' = ' + spalte(7, -2), 310, 60, ein='@zwei'),
            n('Schritte vom Fuss|zur Spitze zählen', 500, 'blau', 46, ein=1.0),
            Bild(W8).pfeil([-5, 5], [2, 3], 1, gegeben=True).schritte([-5, 5], [2, 3], ein='@Schritte+0.5', ein2='@unten-0.3').g()),
         sz('Frage 2',
            'Starte in A und geh eins nach links und zwei nach oben. Die Spitze liegt im Punkt eins, drei.',
            f(VA + ' = ' + spalte(-1, 2), 300, 56, ein=0.05, gegeben=True),
            n('von @A(2 \\mid 1)@ aus:|1 nach links, 2 nach oben', 470, 'tinte', 44, ein=1.0),
            n('Spitze: @(1 \\mid 3)@', 640, 'blau', 50, ein='@Spitze'),
            # enges Fenster (6 Zellen): Am Handy zählt jeder Pixel je Gitterzelle (Prüfung 27.12.2026, M6)
            Bild(WK6).punkt(2, 1, 'A', [2.2, 0.5], gegeben=True).schritte([2, 1], [1, 3], ein='@geh', ein2='@oben-0.4')
            .pfeil([2, 1], [1, 3], 1, ein='@Spitze-0.6').punkt(1, 3, '(1 | 3)', [0.85, 3.2], 'end', 3, ein='@Spitze').g()),
         sz('Frage 3',
            'Spitze minus Fuss: fünf minus minus zwei gibt sieben, eins minus sechs gibt minus fünf. '
            'Der Pfeil geht nach rechts unten.',
            n('@A(-2 \\mid 6)@,  @B(5 \\mid 1)@', 280, 'tinte', 46, ein=0.05, gegeben=True),
            *stufen(420, 50, (r'\vec{AB} = ' + spalte('5 - (-2)', '1 - 6'), 1.0), (r'= \fa{' + spalte(7, -5) + '}', '@gibt#2')),
            n('Spitze minus Fuss', 600, 'blau', 48, ein=1.0),
            Bild(W8).punkt(-2, 6, 'A', [-2.4, 6.5], 'end', gegeben=True).punkt(5, 1, 'B', [5.4, 1.4], gegeben=True)
            .pfeil([-2, 6], [5, 1], 1, ein='@Pfeil').schritte([-2, 6], [5, 1], ein='@Pfeil+0.4').g()),
         sz('Frage 4',
            'Zu einem Vektor gehören Länge und Richtung. Der eine Pfeil geht nach rechts oben, der andere nach links unten. '
            'Das sind zwei verschiedene Vektoren: ein Vektor und sein Gegenvektor.',
            f(r'\fa{' + spalte(4, 4) + r'} \neq \fb{' + spalte(-4, -4) + '}', 320, 58, ein='@verschiedene'),
            n('Länge und Richtung|gehören zum Vektor', 520, 'blau', 46, ein=1.0),
            Bild(W8).pfeil([-6, -2], [-2, 2], 5, gegeben=True).pfeil([5, 1], [1, -3], 5, gegeben=True)
            .schritte([-6, -2], [-2, 2], ein='@Pfeil', farbe=1).schritte([5, 1], [1, -3], ein='@andere', farbe=2).g()),
         sz('Frage 5',
            'Der Ortsvektor startet im Ursprung. Seine Spitze liegt darum im Punkt mit denselben Zahlen: fünf, minus sechs.',
            f(r'\fa{\vec{r}_P} = ' + spalte(5, -6), 300, 56, ein=0.05, gegeben=True),
            n('Pfeil ab Ursprung:|Spitze in @P(5 \\mid -6)@', 480, 'blau', 46, ein='@Spitze'),
            Bild(W8).wander([[1.0, [0, 0], [0, 0]], [2.4, [0, 0], [5, -6]]], 1, ein=1.0).merk([5, -6])
            .punkt(5, -6, 'P', [5.4, -6.3], farbe=3, ein='@Spitze').g()),
         merke('Zum Mitnehmen: Komponenten sind die Schritte vom Fuss zur Spitze. Gerechnet heisst das Spitze minus Fuss. '
               'Und die Richtung gehört zum Vektor.',
               'Schritte vom Fuss zur Spitze|Spitze minus Fuss|die Richtung zählt',
               Bild(W8).pfeil([-5, -3], [2, 1], 1, 'a', lage=0.25).schritte([-5, -3], [2, 1], ein='@Schritte').g()),
     ], [
         wahl('Frage 1', 'Welche Komponenten hat dieser Vektor?',
              [OU(7, -2), OU(2, 3), OU(-7, 2)], 0,
              {0: 'Ja.',
               1: 'Das ist die Spitze. Gefragt sind die Schritte.',
               2: 'Verkehrt herum: von der Spitze zum Fuss gezählt.'}, dreh_um=1),
         klick('Frage 2', 'Der Pfeil von a wird im Punkt A(2 | 1) angesetzt. Tipp auf den Punkt, in dem seine Spitze liegt.',
               [1, 3], 'Getroffen: (1 | 3).',
               [{'bei': [-1, 2], 'text': 'Das ist der Punkt mit den Zahlen des Vektors. Der Pfeil startet aber in A, nicht im Ursprung.',
                 'sprich': 'Das ist der Punkt mit den Zahlen des Vektors. Der Pfeil startet aber in A, nicht im Ursprung.'},
                {'bei': [1, -1], 'text': 'Nach links stimmt. Die zweite Komponente ist positiv: 2 nach oben.',
                 'sprich': 'Nach links stimmt. Die zweite Komponente ist positiv: zwei nach oben.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — geh von A aus 1 nach links und 2 nach oben.',
               sprich='Der Pfeil von a wird im Punkt A angesetzt. Tipp auf den Punkt, in dem seine Spitze liegt.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Geh von A aus eins nach links und zwei nach oben.'),
         wahl('Frage 3', 'Welcher Vektor führt von A nach B?',
              [OU(7, -5), OU(-7, 5), OU(3, 7)], 0,
              {0: 'Ja.',
               1: 'Das ist B nach A. Gerechnet wird Spitze minus Fuss.',
               2: 'Du hast addiert. Gesucht ist B minus A.'}, dreh_um=2),
         wahl('Frage 4', 'Zwei gleich lange, parallele Pfeile zeigen in Gegenrichtungen. Derselbe Vektor?',
              ['nein', 'ja', 'nur bei gleichem Fuss'], 0,
              {0: 'Richtig: Es sind zwei verschiedene Vektoren.',
               1: 'Gleich lang und parallel genügt nicht. Vergleich die Schritte: Wohin führt der eine, wohin der andere?',
               2: 'Wo ein Pfeil beginnt, spielt für den Vektor keine Rolle. Vergleich stattdessen die Richtungen.'},
              rueck_sprich={0: 'Richtig: Es sind zwei verschiedene Vektoren.',
                            1: 'Gleich lang und parallel genügt nicht. Vergleich die Schritte: Wohin führt der eine, wohin der andere?',
                            2: 'Wo ein Pfeil beginnt, spielt für den Vektor keine Rolle. Vergleich stattdessen die Richtungen.'}, dreh_um=0),
         wahl('Frage 5', 'Der Ortsvektor des Punkts P steht auf der Bühne. Wo liegt P?',
              ['P(5 | −6)', 'P(−6 | 5)', 'P(−5 | 6)'], 0,
              {0: 'Ja.',
               1: 'Vertauscht: Die obere Komponente gehört zu x, die untere zu y.',
               2: 'Das ist die Spitze des Gegenvektors. Der Ortsvektor führt vom Ursprung zum Punkt.'},
              sprich='Der Ortsvektor des Punkts P steht auf der Bühne. Wo liegt P?',
              rueck_sprich={1: 'Vertauscht: Die obere Komponente gehört zu x, die untere zu y.',
                            2: 'Das ist die Spitze des Gegenvektors. Der Ortsvektor führt vom Ursprung zum Punkt.'}, dreh_um=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
CLIP = 'addieren'
A2, B2 = [6, -1], [-1, 5]


def kette2(b):
    """a ab Ursprung, b an der Spitze von a (Kapitel 2)."""
    return b.pfeil([0, 0], A2, 1, 'a', -1).pfeil(A2, [5, 4], 2, 'b', -1)


clip('addieren', 'Pfeile rechnen: addieren, subtrahieren, vervielfachen',
     'Vektoren addieren heisst Pfeile aneinanderhängen — als Kette oder als Parallelogramm, gerechnet Zeile für Zeile. '
     'Dazu der Gegenvektor, die Differenz als Summe mit dem Gegenvektor, das Vielfache und kollineare Vektoren.',
     ['Vektoraddition', 'Gegenvektor', 'Differenz', 'Vielfaches', 'kollinear', 'Parallelogramm'], [
         sz('Kette',
            'Zwei Verschiebungen nacheinander: erst a, dann b. Häng dazu den Pfeil von b an die Spitze von a. '
            'Der Pfeil vom Start bis zum Ziel ist die Summe a plus b.',
            f(VA + ' = ' + spalte(6, -1) + r', \quad ' + VB + ' = ' + spalte(-1, 5), 260, 50, ein=0.4),
            n('@\\fb{\\vec{b}}@ an die Spitze|von @\\fa{\\vec{a}}@ hängen', 460, 'tinte', 44, ein='@Häng'),
            f(r'\fc{\vec{a} + \vec{b}}', 640, 62, ein='@Summe'),
            Bild(W8).pfeil([0, 0], A2, 1, 'a', -1, ein=0.3).pfeil([0, 0], B2, 2, 'b', ein=0.3, aus='@Häng')
            .wander([['@Häng', [0, 0], B2], ['@Häng+1.8', A2, [5, 4]]], 2, ein='@Häng')
            .name(A2, [5, 4], 'b', 2, -1, ein='@Häng+1.8')
            .pfeil([0, 0], [5, 4], 3, 'a + b', ein='@Summe').g()),
         sz('Zeile für Zeile',
            'Gerechnet wird Zeile für Zeile: oben sechs plus minus eins, unten minus eins plus fünf. '
            'Die Summe hat die Komponenten fünf und vier. Zähl im Bild nach: fünf nach rechts, vier nach oben.',
            *stufen(290, 48, (VA + ' + ' + VB + ' = ' + spalte('6 + (-1)', '-1 + 5'), '@Zeile'), (r'= \fc{' + spalte(5, 4) + '}', '@Komponenten')),
            n('Zeile für Zeile addieren', 500, 'blau', 48, ein='@oben'),
            kette2(Bild(W8)).pfeil([0, 0], [5, 4], 3).schritte([0, 0], [5, 4], ein='@rechts', ein2='@oben#2', farbe=3, innen=True).g()),
         sz('Parallelogramm',
            'Die Reihenfolge spielt keine Rolle: Erst b und dann a führt zum selben Ziel. '
            'Die beiden Wege bilden zusammen ein Parallelogramm. Die Summe ist seine Diagonale.',
            f(VA + ' + ' + VB + ' = ' + VB + ' + ' + VA, 300, 58, ein='@Reihenfolge'),
            n('Parallelogramm:|die Summe ist die Diagonale', 470, 'blau', 46, ein='@Parallelogramm'),
            kette2(Bild(W8)).pfeil([0, 0], [5, 4], 3).pfeil([0, 0], B2, 2, 'b', ein='@Erst')
            .wander([['@dann', [0, 0], A2], ['@dann+1.8', B2, [5, 4]]], 1, ein='@dann')
            .name(B2, [5, 4], 'a', 1, ein='@dann+1.8').g()),
         sz('Gegenvektor',
            'Der Gegenvektor minus a ist gleich lang wie a, zeigt aber in die Gegenrichtung: Beide Vorzeichen kehren. '
            'Zusammen heben sich die beiden auf: a plus minus a gibt den Nullvektor. Du stehst wieder am Start.',
            f(r'-' + VA + ' = ' + spalte(-6, 1), 260, 56, ein='@Gegenvektor'),
            f(VA + r' + (-' + VA + ') = ' + spalte(0, 0) + r' = \vec{0}', 470, 50, ein='@Zusammen'),
            n('Nullvektor: keine Verschiebung', 680, 'blau', 44, ein='@Nullvektor'),
            Bild(W8).pfeil([0, 0], A2, 1, 'a', -1, ein=0.3).pfeil([0, 0], [-6, 1], 5, '−a', ein='@Gegenvektor', aus='@Zusammen')
            .wander([['@Zusammen', [0, 0], [-6, 1]], ['@Zusammen+1.8', A2, [0, 0]]], 5, ein='@Zusammen')
            .name(A2, [0, 0], '−a', 5, -1, 74, ein='@Zusammen+1.8').punkt(0, 0, farbe=3, ein='@Nullvektor').g()),
         sz('Differenz',
            'Subtrahieren heisst: den Gegenvektor addieren. a minus b ist a plus minus b. '
            'Häng also minus b an die Spitze von a. Gerechnet: oben sechs minus minus eins, unten minus eins minus fünf. '
            'Das gibt sieben und minus sechs.',
            f(VA + ' - ' + VB + ' = ' + VA + r' + (-' + VB + ')', 260, 52, ein='@Subtrahieren'),
            *stufen(430, 50, ('= ' + spalte('6 - (-1)', '-1 - 5'), '@Gerechnet'), (r'= \fc{' + spalte(7, -6) + '}', '@gibt')),
            n('Minus: Gegenvektor anhängen', 640, 'blau', 44, ein='@Häng'),
            Bild(W8).pfeil([0, 0], A2, 1, 'a', 1, 62, 0.62, ein=0.3).pfeil([0, 0], B2, 2, 'b', ein=0.3)
            .pfeil([0, 0], [1, -5], 2, '−b', ein='@Gegenvektor', aus='@Häng')
            .wander([['@Häng', [0, 0], [1, -5]], ['@Häng+1.8', A2, [7, -6]]], 2, ein='@Häng')
            .name(A2, [7, -6], '−b', 2, 1, ein='@Häng+1.8')
            .pfeil([0, 0], [7, -6], 3, 'a − b', -1, 78, ein='@Gerechnet').g()),
         sz('Vielfaches',
            'Jetzt ein neuer Vektor a: minus drei, eins. Eine Zahl mal einen Vektor heisst: Jede Komponente wird multipliziert. '
            'Zwei mal a ist doppelt so lang und zeigt in dieselbe Richtung. '
            'Ein negativer Faktor dreht den Pfeil um: Minus zwei mal a zeigt in die Gegenrichtung.',
            f(VA + ' = ' + spalte(-3, 1), 250, 52, ein=0.4),
            f(r'2 \cdot ' + VA + r' = \fc{' + spalte(-6, 2) + '}', 430, 52, ein='@doppelt-0.6'),
            f(r'-2 \cdot ' + VA + r' = \fc{' + spalte(6, -2) + '}', 610, 52, ein='@dreht'),
            Bild(W8).wander([[0.3, [0, 0], [-3, 1]], ['@doppelt-0.6', [0, 0], [-3, 1]], ['@doppelt+0.8', [0, 0], [-6, 2]],
                             ['@dreht', [0, 0], [-6, 2]], ['@dreht+2.2', [0, 0], [6, -2]]], 3, ein=0.3)
            .pfeil([0, 0], [-3, 1], 1, 'a', -1, ein=0.3).merk([-6, 2], [6, -2]).g()),
         sz('Kollinear',
            'Alle Vielfachen eines Vektors liegen auf einer Geraden durch den Ursprung. Solche Vektoren heissen kollinear. '
            'Du erkennst sie am Faktor: Er muss für beide Komponenten derselbe sein.',
            n('kollinear:|Vielfache voneinander', 290, 'blau', 52, ein='@kollinear'),
            f(spalte(6, -2) + r' = \fc{-2} \cdot ' + spalte(-3, 1), 480, 52, ein='@Faktor'),
            n('derselbe Faktor|in beiden Zeilen', 680, 'tinte', 44, ein='@beide'),
            Bild(W8).linie([-7.5, 2.5], [7.5, -2.5], 5, ein='@Geraden').pfeil([0, 0], [-6, 2], 3, ein=0.3)
            .pfeil([0, 0], [6, -2], 3, '−2·a', -1, ein=0.3).pfeil([0, 0], [-3, 1], 1, 'a', -1, ein=0.3).g()),
         merke('Zum Mitnehmen: Addiert und subtrahiert wird Zeile für Zeile. Im Bild heisst das: Pfeile aneinanderhängen. '
               'Und eine Zahl mal einen Vektor streckt den Pfeil — ein Minus dreht ihn um.',
               'Zeile für Zeile rechnen|Pfeile aneinanderhängen|Zahl mal Vektor: strecken',
               kette2(Bild(W8)).pfeil([0, 0], [5, 4], 3, 'a + b', ein='@Pfeile').g()),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 2 · Kontrolle
CLIP = 'kontrolle-addieren'
W10 = fen(-9.5, 9.5, -9.5, 9.5)
clip('kontrolle-addieren', 'Pfeile rechnen: Kontrollfragen zum Rechnen mit Vektoren',
     'Fünf Fragen zum Rechnen mit Vektoren: Summe in Komponenten, die Kette im Bild, Gegenvektor, Vielfaches und '
     'kollineare Vektoren. Der Clip hält an, fragt und löst dann auf.',
     ['Vektoraddition', 'Gegenvektor', 'Vielfaches', 'kollinear', 'Kontrollfragen'], [
         sz('Frage 1',
            'Addiert wird Zeile für Zeile: oben drei plus minus vier gibt minus eins, unten minus fünf plus zwei gibt minus drei.',
            f(VA + ' = ' + spalte(3, -5) + r', \quad ' + VB + ' = ' + spalte(-4, 2), 260, 50, ein=0.05, gegeben=True),
            *stufen(470, 46, (VA + ' + ' + VB + ' = ' + spalte('3 + (-4)', '-5 + 2'), 1.0), (r'= \fc{' + spalte(-1, -3) + '}', '@gibt#2')),
            n('Zeile für Zeile', 680, 'blau', 48, ein='@Zeile'),
            Bild(W8).pfeil([0, 0], [3, -5], 1, 'a', 1, ein=1.0).pfeil([3, -5], [-1, -3], 2, 'b', 1, ein='@oben')
            .pfeil([0, 0], [-1, -3], 3, ein='@gibt#2').g()),
         sz('Frage 2',
            'Häng b an die Spitze von a: von dort zwei nach rechts und eins nach unten. Die Kette endet im Punkt drei, zwei.',
            *stufen(300, 46, (VA + ' + ' + VB + ' = ' + spalte('1 + 2', '3 + (-1)'), 1.0), (r'= \fc{' + spalte(3, 2) + '}', '@Kette')),
            n('Kette: @\\fb{\\vec{b}}@ an die Spitze von @\\fa{\\vec{a}}@', 510, 'blau', 42, ein='@Häng'),
            # enges Fenster (6 Zellen), Ziel mit zwei nichtnegativen Koordinaten (Prüfung 27.12.2026, M6)
            Bild(fen(-1.5, 4.5, -1.5, 4.5)).pfeil([0, 0], [1, 3], 1, 'a', 1, gegeben=True).pfeil([0, 0], [2, -1], 2, 'b', -1, gegeben=True)
            .wander([[1.0, [0, 0], [2, -1]], [2.8, [1, 3], [3, 2]]], 2, ein=1.0)
            .pfeil([0, 0], [3, 2], 3, ein='@Kette').punkt(3, 2, '(3 | 2)', [3.15, 2.2], 'start', 3, ein='@Kette').g()),
         sz('Frage 3',
            'Der Gegenvektor kehrt beide Vorzeichen: Aus minus sechs wird sechs, aus fünf wird minus fünf. '
            'Er ist gleich lang und zeigt in die Gegenrichtung.',
            f(VA + ' = ' + spalte(-6, 5), 260, 54, ein=0.05, gegeben=True),
            f('-' + VA + r' = \fc{' + spalte(6, -5) + '}', 460, 54, ein='@wird#2'),
            n('beide Vorzeichen kehren', 660, 'blau', 46, ein='@beide'),
            Bild(W8).pfeil([0, 0], [-6, 5], 1, 'a', ein=1.0).pfeil([0, 0], [6, -5], 3, '−a', ein='@wird#2').g()),
         sz('Frage 4',
            'Jede Komponente wird mit minus zwei multipliziert: Minus zwei mal vier gibt minus acht, '
            'minus zwei mal minus fünf gibt plus zehn. Der Pfeil wird doppelt so lang und dreht um.',
            f(VA + ' = ' + spalte(4, -5), 260, 54, ein=0.05, gegeben=True),
            *stufen(460, 46, (r'-2 \cdot ' + VA + ' = ' + spalte(r'-2 \cdot 4', r'-2 \cdot (-5)'), 1.0), (r'= \fc{' + spalte(-8, 10) + '}', '@plus')),
            n('minus mal minus gibt plus', 670, 'blau', 46, ein='@plus+0.8'),
            Bild(W11).pfeil([0, 0], [4, -5], 1, 'a', ein=1.0)
            .wander([['@Pfeil', [0, 0], [4, -5]], ['@Pfeil+2.2', [0, 0], [-8, 10]]], 3, ein='@Pfeil').merk([-8, 10]).g()),
         sz('Frage 5',
            'Kollinear heisst: ein Vielfaches. Minus ein Drittel mal neun gibt minus drei, '
            'und minus ein Drittel mal minus sechs gibt zwei. Derselbe Faktor passt für beide Zeilen.',
            f(VA + ' = ' + spalte(9, -6), 260, 54, ein=0.05, gegeben=True),
            *stufen(460, 50, (r'\fc{-\tfrac{1}{3}} \cdot ' + spalte(9, -6), '@Minus'), ('= ' + spalte(-3, 2), '@gibt#2')),
            n('derselbe Faktor|in beiden Zeilen', 660, 'blau', 46, ein='@Derselbe'),
            Bild(W10).linie([-9.5, 6.33], [9.5, -6.33], 5, ein='@Vielfaches').pfeil([0, 0], [9, -6], 1, 'a', ein=1.0)
            .pfeil([0, 0], [-3, 2], 3, ein='@Drittel').g()),
         merke('Zum Mitnehmen: Rechne Zeile für Zeile und achte auf die Vorzeichen. '
               'Kollineare Vektoren erkennst du am gemeinsamen Faktor.',
               'Zeile für Zeile|Vorzeichen beachten|kollinear: gemeinsamer Faktor',
               Bild(W8).pfeil([0, 0], [2, 6], 1, 'a', -1).pfeil([2, 6], [-3, 3], 2, 'b', -1).pfeil([0, 0], [-3, 3], 3, ein='@Vorzeichen').g()),
     ], [
         wahl('Frage 1', 'Summe: Welche Komponenten hat a + b?',
              [OU(-1, -3), OU(7, -7), OU(-1, -7)], 0,
              {0: 'Ja.',
               1: 'Das ist a − b. Gefragt ist die Summe: oben 3 + (−4).',
               2: 'Oben stimmt. Rechne unten nochmals: −5 + 2.'},
              sprich='Summe: Welche Komponenten hat a plus b?',
              rueck_sprich={1: 'Das ist a minus b. Gefragt ist die Summe: oben drei plus minus vier.',
                            2: 'Oben stimmt. Rechne unten nochmals: minus fünf plus zwei.'}, dreh_um=2),
         klick('Frage 2', 'Die Pfeile von a (blau) und b (orange) starten im Ursprung. Tipp auf den Punkt, in dem die Kette a + b endet.',
               [3, 2], 'Getroffen: (3 | 2).',
               [{'bei': [2, -1], 'text': 'Das ist die Spitze von b allein. Für die Kette hängst du b an die Spitze von a.',
                 'sprich': 'Das ist die Spitze von b allein. Für die Kette hängst du b an die Spitze von a.'},
                {'bei': [1, 3], 'text': 'Das ist die Spitze von a. Von hier aus geht es mit b weiter.',
                 'sprich': 'Das ist die Spitze von a. Von hier aus geht es mit b weiter.'},
                {'bei': [-1, 4], 'text': 'Das ist a − b. Häng b so an, wie sein Pfeil zeigt: 2 nach rechts, 1 nach unten.',
                 'sprich': 'Das ist a minus b. Häng b so an, wie sein Pfeil zeigt: zwei nach rechts, eins nach unten.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — häng b an die Spitze von a.',
               sprich='Die Pfeile von a und b starten im Ursprung. Tipp auf den Punkt, in dem die Kette a plus b endet.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Häng b an die Spitze von a.'),
         wahl('Frage 3', 'Gegenvektor: Welche Komponenten hat −a?',
              [OU(6, -5), OU(6, 5), OU(5, -6)], 0,
              {0: 'Ja.',
               1: 'Oben stimmt. Auch unten kehrt das Vorzeichen.',
               2: 'Nur die Vorzeichen kehren, nicht die Plätze.'},
              sprich='Gegenvektor: Welche Komponenten hat minus a?',
              rueck_sprich={1: 'Oben stimmt. Auch unten kehrt das Vorzeichen.',
                            2: 'Nur die Vorzeichen kehren, nicht die Plätze.'}, dreh_um=0),
         wahl('Frage 4', 'Vielfaches: Welche Komponenten hat −2 · a?',
              [OU(-8, 10), OU(-8, -10), OU(2, -7)], 0,
              {0: 'Ja.',
               1: 'Oben stimmt. Unten: Was gibt minus mal minus?',
               2: 'Du hast −2 addiert statt multipliziert.'},
              sprich='Vielfaches: Welche Komponenten hat minus zwei mal a?',
              rueck_sprich={1: 'Oben stimmt. Unten: Was gibt minus mal minus?',
                            2: 'Du hast minus zwei addiert statt multipliziert.'}, dreh_um=1),
         wahl('Frage 5', 'Welcher Vektor ist kollinear zu a?',
              [OU(-3, 2), OU(6, -9), OU(9, 6)], 0,
              {0: 'Ja.',
               1: 'Vertauscht. Der Faktor muss oben und unten passen.',
               2: 'Oben Faktor 1, unten −1: nicht derselbe Faktor.'},
              rueck_sprich={1: 'Vertauscht. Der Faktor muss oben und unten passen.',
                            2: 'Oben Faktor eins, unten minus eins: nicht derselbe Faktor.'}, dreh_um=2),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
CLIP = 'betrag'
WB = fen(-2.5, 10.5, -2.5, 10.5)
RECHTER = lambda bei, r1, r2, **kw: dict(art='rechts', bei=bei, r1=r1, r2=r2, farbe=5, **kw)
clip('betrag', 'Pfeile rechnen: Betrag und Einheitsvektor',
     'Die Länge eines Pfeils mit dem Satz des Pythagoras: Betrag in der Ebene und im Raum, negative Komponenten in Klammern, '
     'runden mit «≈». Dazu der Einheitsvektor, der Nullvektor und die Falle |a + b| ≠ |a| + |b|.',
     ['Betrag', 'Länge', 'Pythagoras', 'Einheitsvektor', 'Nullvektor', 'Dreiecksungleichung'], [
         sz('Länge',
            'Wie lang ist ein Pfeil? Zeichne die Schritte ein: acht nach rechts, sechs nach oben. '
            'Es entsteht ein rechtwinkliges Dreieck. Die Schritte sind die Katheten, der Pfeil ist die Hypotenuse. '
            'Also hilft der Satz des Pythagoras: Der Betrag ist die Wurzel aus acht Quadrat plus sechs Quadrat, also zehn.',
            f(VA + ' = ' + spalte(8, 6), 250, 54, ein=0.4),
            *stufen(450, 48, (r'|\vec{a}| = \sqrt{8^2 + 6^2}', '@Betrag'), (r'= \sqrt{100} = 10', '@also#2')),
            n('Betrag = Länge des Pfeils', 600, 'blau', 46, ein='@Betrag+2.5'),
            Bild(WB).pfeil([0, 0], [8, 6], 1, 'a', ein=0.3).schritte([0, 0], [8, 6], ein='@rechts-0.5', ein2='@oben-0.5')
            .figur(**RECHTER([8, 0], 180, 90, ein='@rechtwinkliges')).g()),
         sz('Negative Komponenten',
            'Auch mit negativen Komponenten klappt das. Setz sie beim Quadrieren in Klammern: '
            'Minus vier im Quadrat gibt plus sechzehn, drei im Quadrat neun. Die Wurzel aus fünfundzwanzig ist fünf. '
            'Der Betrag ist eine Länge und darum niemals negativ.',
            f(VB + ' = ' + spalte(-4, 3), 250, 54, ein=0.4),
            *stufen(450, 48, (r'|\vec{b}| = \sqrt{(-4)^2 + 3^2}', '@Klammern-0.6'), (r'= \sqrt{25} = 5', '@Wurzel')),
            n('Klammern setzen|der Betrag ist nie negativ', 600, 'blau', 44, ein='@niemals-0.8'),
            Bild(W8).pfeil([0, 0], [-4, 3], 2, 'b', -1, ein=0.3).schritte([0, 0], [-4, 3], ein='@Setz').g()),
         sz('Runden',
            'Meistens geht die Wurzel nicht auf. Für den Vektor fünf, minus drei steht unter der Wurzel vierunddreissig. '
            'Dann rundest du und schreibst das Ungefähr-Zeichen.',
            *stufen(270, 48, (r'\left|' + spalte(5, -3) + r'\right| = \sqrt{5^2 + (-3)^2}', '@Vektor'), (r'= \sqrt{34}', '@vierunddreissig')),
            f(r'\sqrt{34} \approx 5.83', 480, 54, ein='@rundest'),
            n('gerundet: @\\approx@ statt @=@', 620, 'blau', 46, ein='@Ungefähr'),
            Bild(W8).pfeil([0, 0], [5, -3], 1, ein=0.3).schritte([0, 0], [5, -3], ein='@Vektor').g()),
         sz('Einheitsvektor',
            'Manchmal zählt nur die Richtung. Der Einheitsvektor zeigt wie a, hat aber die Länge eins. '
            'Du bekommst ihn, indem du jede Komponente durch den Betrag teilst: acht durch zehn und sechs durch zehn.',
            f(r'\fc{\vec{e}_a} = \dfrac{1}{|\vec{a}|} \cdot ' + VA, 260, 52, ein='@Einheitsvektor'),
            *stufen(450, 50, (r'= \dfrac{1}{10} \cdot ' + spalte(8, 6), '@teilst-1.2'), (r'= \fc{' + spalte('0.8', '0.6') + '}', '@acht')),
            n('gleiche Richtung, Länge 1', 660, 'blau', 46, ein='@Länge'),
            Bild(WB).pfeil([0, 0], [8, 6], 1, 'a', ein=0.3)
            .figur(art='kreis', m=[0, 0], r=1, farbe=5, dicke=2.5, gestrichelt=True, ein='@Länge')
            .wander([['@teilst-1.2', [0, 0], [8, 6]], ['@teilst+0.8', [0, 0], [0.8, 0.6]]], 3, dicke=8, ein='@teilst-1.2')
            .merk([0.8, 0.6]).g()),
         sz('Nullvektor',
            'Eine Ausnahme ist der Nullvektor. Er hat den Betrag null und keine Richtung. '
            'Darum hat er auch keinen Einheitsvektor: Durch null teilen geht nicht.',
            f(r'\vec{0} = ' + spalte(0, 0) + r', \qquad |\vec{0}| = 0', 280, 52, ein=0.4),
            n('keine Richtung,|kein Einheitsvektor', 490, 'blau', 48, ein='@keine'),
            Bild(W8).wander([[0.3, [0, 0], [5, -3]], ['@Betrag', [0, 0], [5, -3]], ['@Betrag+1.6', [0, 0], [0, 0]]], 1, ein=0.3,
                            aus='@Betrag+1.6').punkt(0, 0, farbe=1, ein='@Betrag+1.6').g()),
         sz('Falle',
            'Achtung, Falle: Der Betrag einer Summe ist meist kleiner als die Summe der Beträge. '
            'Hier hat a den Betrag zehn und b den Betrag fünf. Die Summe a plus b ist aber nicht fünfzehn lang, '
            'sondern nur rund neun Komma acht fünf. Der direkte Weg ist kürzer als der Umweg.',
            f(VA + ' + ' + VB + ' = ' + spalte(8, 6) + ' + ' + spalte(-4, 3) + r' = \fc{' + spalte(4, 9) + '}', 250, 44, ein=0.5),
            *stufen(440, 46, (r'|\vec{a} + \vec{b}| = \sqrt{4^2 + 9^2} = \sqrt{97}', '@Summe#3'), (r'\approx 9.85', '@neun')),
            n('@10 + 5 = 15@ wäre falsch:|der direkte Weg ist kürzer', 590, 'rot', 44, ein='@direkte'),
            Bild(WB).pfeil([0, 0], [8, 6], 1, 'a', -1, ein=0.3).pfeil([8, 6], [4, 9], 2, 'b', -1, ein=0.3)
            .pfeil([0, 0], [4, 9], 3, 'a + b', ein='@Summe#3').g()),
         sz('Im Raum',
            'Im Raum kommt ein drittes Quadrat unter die Wurzel. Für zwei, drei, sechs gibt das '
            'vier plus neun plus sechsunddreissig, also neunundvierzig. Der Betrag ist sieben.',
            *stufen(320, 48, (r'\left|' + spalte(2, 3, 6) + r'\right| = \sqrt{2^2 + 3^2 + 6^2}', '@Für'), (r'= \sqrt{49}', '@neunundvierzig'),
                    ('= 7', '@sieben')),
            n('im Raum: drei Quadrate', 640, 'blau', 46, ein='@drittes')),
         merke('Zum Mitnehmen: Der Betrag ist die Länge des Pfeils — Pythagoras mit den Komponenten. '
               'Teilst du durch den Betrag, bekommst du den Einheitsvektor. Und Beträge darfst du nicht einfach addieren.',
               'Betrag: Pythagoras|Einheitsvektor: durch den Betrag teilen|Beträge nicht einfach addieren',
               Bild(WB).pfeil([0, 0], [8, 6], 1, 'a').schritte([0, 0], [8, 6])
               .pfeil([0, 0], [0.8, 0.6], 3, dicke=8, ein='@Teilst').g(), g=40),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 3 · Kontrolle
CLIP = 'kontrolle-betrag'
W25 = fen(-2.5, 27.5, -2.5, 27.5, xt=[5, 10, 15, 20, 25], yt=[5, 10, 15, 20, 25])
clip('kontrolle-betrag', 'Pfeile rechnen: Kontrollfragen zu Betrag und Einheitsvektor',
     'Fünf Fragen zum Betrag: Länge mit negativer Komponente, Einheitsvektor, eine Pfeilspitze aus Betrag und Komponente, '
     'der Betrag einer Summe und ein Vektor im Raum. Der Clip hält an, fragt und löst dann auf.',
     ['Betrag', 'Einheitsvektor', 'Pythagoras', 'Kontrollfragen'], [
         sz('Frage 1',
            'Pythagoras: Minus fünf im Quadrat gibt fünfundzwanzig, zwölf im Quadrat hundertvierundvierzig. '
            'Zusammen hundertneunundsechzig — und die Wurzel daraus ist dreizehn.',
            f(VA + ' = ' + spalte(-5, 12), 260, 54, ein=0.05, gegeben=True),
            *stufen(470, 46, (r'|\vec{a}| = \sqrt{(-5)^2 + 12^2}', 1.0), (r'= \sqrt{169}', '@Zusammen'), ('= 13', '@dreizehn')),
            n('quadrieren, addieren,|Wurzel ziehen', 620, 'blau', 46, ein='@Wurzel'),
            Bild(fen(-10.5, 4.5, -1.5, 13.5)).pfeil([0, 0], [-5, 12], 1, 'a', -1, ein=1.0).schritte([0, 0], [-5, 12], ein='@Quadrat').g()),
         sz('Frage 2',
            'Der Betrag ist fünfzehn. Teil jede Komponente durch fünfzehn: minus null Komma sechs und minus null Komma acht. '
            'Die Vorzeichen bleiben, denn die Richtung bleibt.',
            f(VA + ' = ' + spalte(-9, -12), 230, 54, ein=0.05, gegeben=True),
            f(r'|\vec{a}| = \sqrt{81 + 144} = 15', 415, 44, ein=1.0),
            *stufen(555, 46, (r'\fc{\vec{e}_a} = \dfrac{1}{15} \cdot ' + spalte(-9, -12), '@Teil'), (r'= \fc{' + spalte('-0.6', '-0.8') + '}', '@minus')),
            n('Vorzeichen bleiben', 755, 'blau', 46, ein='@Vorzeichen'),
            Bild(fen(-14.5, 3.5, -14.5, 3.5, xt=[-12, -9, -6, -3, 3], yt=[-12, -9, -6, -3, 3])).pfeil([0, 0], [-9, -12], 1, 'a', ein=1.0)
            .figur(art='kreis', m=[0, 0], r=1, farbe=5, dicke=2.5, gestrichelt=True, ein='@Teil')
            .pfeil([0, 0], [-0.6, -0.8], 3, dicke=8, ein='@Teil').g()),
         sz('Frage 3',
            'Fünfundzwanzig im Quadrat minus fünfzehn im Quadrat gibt vierhundert. Die zweite Komponente ist also zwanzig oder minus zwanzig. '
            'Der Pfeil zeigt nach oben, darum zwanzig.',
            *stufen(290, 50, (r'a_2^2 = 25^2 - 15^2', 1.0), ('= 400', '@vierhundert')),
            f(VA + ' = ' + spalte(15, 20), 450, 54, ein='@darum'),
            n('nach oben: @a_2@ positiv', 660, 'blau', 46, ein='@oben'),
            # grobes Gitter (Linien alle 5): sechs Zellen statt elf, Ziel im ersten Quadranten (Prüfung 27.12.2026, M4/M6)
            Bild(W25).pfeil([0, 0], [15, 20], 1, ein='@Pfeil').schritte([0, 0], [15, 20], ein='@Pfeil')
            .punkt(15, 20, '(15 | 20)', [15, 22.2], 'middle', 3, ein='@darum').g()),
         sz('Frage 4',
            'Die Kette aus a und b ist ein Umweg. Der direkte Pfeil ist nie länger als der Umweg — und genau gleich lang nur, '
            'wenn beide in dieselbe Richtung zeigen. Im Beispiel sind es rund drei Komma eins sechs statt acht.',
            f(r'|\vec{a} + \vec{b}| \le |\vec{a}| + |\vec{b}| = 8', 290, 50, ein='@nie'),
            n('Beispiel: @\\sqrt{10} \\approx 3.16@', 470, 'tinte', 46, ein='@rund'),
            n('gleich nur bei|gleicher Richtung', 590, 'blau', 46, ein='@genau'),
            Bild(W8).pfeil([0, 0], [-4, 3], 1, 'a', 1, ein=1.0).pfeil([-4, 3], [-1, 3], 2, 'b', ein=1.0)
            .pfeil([0, 0], [-1, 3], 3, 'a + b', -1, 86, ein='@direkte').g()),
         sz('Frage 5',
            'Im Raum stehen drei Quadrate unter der Wurzel: vier plus eins plus vier gibt neun. Die Wurzel aus neun ist drei.',
            f(VA + ' = ' + spalte(-2, 1, 2), 250, 52, ein=0.05, gegeben=True),
            *stufen(520, 46, (r'|\vec{a}| = \sqrt{(-2)^2 + 1^2 + 2^2}', 1.0), (r'= \sqrt{9}', '@gibt'), ('= 3', '@drei#2')),
            n('drei Quadrate', 680, 'blau', 46, ein='@Quadrate')),
         merke('Zum Mitnehmen: Quadrieren, addieren, Wurzel ziehen — negative Komponenten in Klammern. '
               'Und der Betrag einer Summe ist höchstens so gross wie die Summe der Beträge.',
               'quadrieren, addieren, Wurzel|Minus in Klammern|Summe: höchstens so lang wie der Umweg',
               Bild(W8).pfeil([0, 0], [-4, 3], 1, 'a', -1).schritte([0, 0], [-4, 3]).g(), g=40),
     ], [
         wahl('Frage 1', 'Welchen Betrag hat der Vektor a?',
              ['13', '7', '17'], 0,
              {0: 'Ja.',
               1: 'Du hast die Komponenten addiert. Quadriere sie zuerst.',
               2: 'Du hast die Beträge der Komponenten addiert. Der Pfeil ist die Hypotenuse, nicht der Umweg über die Katheten.'},
              rueck_sprich={1: 'Du hast die Komponenten addiert. Quadriere sie zuerst.',
                            2: 'Du hast die Beträge der Komponenten addiert. Der Pfeil ist die Hypotenuse, nicht der Umweg über die Katheten.'},
              dreh_um=0),
         wahl('Frage 2', 'Welcher ist der Einheitsvektor von a?',
              [OU(-0.6, -0.8), OU(0.6, 0.8), OU(-1, -1)], 0,
              {0: 'Ja.',
               1: 'Länge stimmt. Gesucht ist die Richtung von a.',
               2: 'Teil beide Komponenten durch den Betrag von a.'}, dreh_um=1),
         klick('Frage 3', 'Ein Pfeil startet im Ursprung. Er hat a₁ = 15 und den Betrag 25, und er zeigt nach oben. Tipp auf seine Spitze.',
               [15, 20], 'Getroffen: (15 | 20).',
               [{'bei': [20, 15], 'text': 'Der Betrag stimmt. Die erste Komponente soll aber 15 sein.',
                 'sprich': 'Der Betrag stimmt. Die erste Komponente soll aber fünfzehn sein.'},
                {'bei': [15, 10], 'text': 'Die erste Komponente stimmt. Die zweite ist aber nicht 25 − 15: Rechne mit Pythagoras.',
                 'sprich': 'Die erste Komponente stimmt. Die zweite ist aber nicht fünfundzwanzig minus fünfzehn: Rechne mit Pythagoras.'},
                {'bei': [15, 25], 'text': 'So wäre der Pfeil länger als 25. Der Betrag ist die Hypotenuse.',
                 'sprich': 'So wäre der Pfeil länger als fünfundzwanzig. Der Betrag ist die Hypotenuse.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — rechne 25² − 15² und zieh die Wurzel.',
               sprich='Ein Pfeil startet im Ursprung. Er hat a eins gleich fünfzehn und den Betrag fünfundzwanzig, und er zeigt nach oben. '
                      'Tipp auf seine Spitze.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Rechne fünfundzwanzig Quadrat minus fünfzehn Quadrat und zieh die Wurzel.',
               tol=2.4),
         wahl('Frage 4', 'a hat den Betrag 5, b den Betrag 3. Was gilt für den Betrag von a + b?',
              ['höchstens 8', 'genau 8', 'mindestens 8'], 0,
              {0: 'Ja.',
               1: 'Nur bei gleicher Richtung. Und wenn b zurückführt?',
               2: 'Direkter Weg oder Umweg über die Spitze von a?'},
              sprich='a hat den Betrag fünf, b den Betrag drei. Was gilt für den Betrag von a plus b?', dreh_um=2),
         wahl('Frage 5', 'Im Raum: Welchen Betrag hat dieser Vektor?',
              ['3', '1', '9'], 0,
              {0: 'Ja.',
               1: 'Du hast die Komponenten addiert. Quadriere sie zuerst.',
               2: 'Die Summe der Quadrate stimmt. Es fehlt noch die Wurzel.'},
              rueck_sprich={1: 'Du hast die Komponenten addiert. Quadriere sie zuerst.',
                            2: 'Die Summe der Quadrate stimmt. Es fehlt noch die Wurzel.'}, dreh_um=1),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
CLIP = 'polarform'


def zahlschritte(b, tip, tx, ty, lagex=0.5, tein=None, tein2=None, **kw):
    """Schritte zu einer gerundeten Spitze: die Zahlen als Text (zwei Nachkommastellen), nicht als %g.
    tein/tein2: eigene Einblendung der Zahlen (auf dem gesprochenen Ergebnis), die Striche bleiben bei ein/ein2."""
    b.schritte([0, 0], tip, zahlen=False, **kw)
    zeit = {k: v for k, v in kw.items() if k in ('ein', 'aus', 'gegeben')}
    if 'ein2' in kw:
        zeit2 = dict(zeit, ein=kw['ein2'])
    else:
        zeit2 = zeit
    if tein is not None:
        zeit, zeit2 = dict(zeit, ein=tein), dict(zeit2, ein=tein2 if tein2 is not None else tein)
    b.text(tx, [tip[0] * lagex, 18 * b.e], 5, 30, **zeit)      # über der x-Achse: darunter stehen die Skalenzahlen
    b.text(ty, [tip[0] + (14 if tip[0] >= 0 else -14) * b.e, tip[1] / 2 - 10 * b.e], 5, 30, 'start' if tip[0] >= 0 else 'end', **zeit2)
    return b


clip('polarform', 'Pfeile rechnen: Polarform und Komponenten',
     'Ein Pfeil mit Länge und Winkel: von der Polarform zu den Komponenten mit Kosinus und Sinus, zurück mit Betrag und Tangens. '
     'Mit der Quadrantenfalle: Bei negativer erster Komponente fehlen dem Rechnerwinkel 180°.',
     ['Polarform', 'Komponenten', 'Winkel', 'Tangens', 'Quadrant', 'Kosinus und Sinus'], [
         sz('Zwei Beschreibungen',
            'Ein Pfeil lässt sich auf zwei Arten beschreiben: mit seinen Komponenten — oder mit Länge und Richtung. '
            'Die Länge heisst r. Die Richtung ist der Winkel Phi, gemessen von der positiven x-Achse aus im Gegenuhrzeigersinn. '
            'Das ist die Polarform.',
            n('Komponenten: @a_1@ und @a_2@', 280, 'tinte', 46, ein='@Komponenten'),
            n('Polarform: @\\fa{r}@ und @\\fb{\\varphi}@', 400, 'blau', 52, ein='@Länge'),
            n('@\\fb{\\varphi}@: ab der positiven @x@-Achse,|im Gegenuhrzeigersinn', 560, 'tinte', 40, ein='@gemessen'),
            Bild(W8).dreh(5, [[0.3, {'w': 0}], ['@gemessen', {'w': 0}], ['@gemessen+3.2', {'w': 35}]], 1, bogen=1.8, ein=0.3)
            .text('φ', [2.3, 0.35], 2, 34, ein='@gemessen+3.2').text('r', [1.7, 2.1], 1, 34, ein='@Länge#2').g()),
         sz('Zu den Komponenten',
            'Von der Polarform zu den Komponenten helfen Kosinus und Sinus, wie am Einheitskreis: '
            'a eins ist r mal Kosinus Phi, a zwei ist r mal Sinus Phi. '
            'Für r gleich fünf und Phi gleich fünfunddreissig Grad gibt das rund vier Komma eins null und zwei Komma acht sieben. '
            'Stell den Rechner dafür auf Grad.',
            f(r'a_1 = \fa{r} \cdot \cos\fb{\varphi}, \qquad a_2 = \fa{r} \cdot \sin\fb{\varphi}', 270, 46, ein='@Kosinus#2-1.0'),
            *stufen(420, 46, (r'\vec{a} = ' + spalte(r'5 \cdot \cos 35^\circ', r'5 \cdot \sin 35^\circ'), '@Für'),
                    (r'\approx ' + spalte('4.10', '2.87'), '@vier')),
            n('Rechner auf Grad', 640, 'rot', 46, ein='@Stell'),
            zahlschritte(Bild(W8).pfeil([0, 0], [4.1, 2.87], 1, ein=0.3).bogen(1.8, 0, 35, ein=0.3)
                         .text('35°', [0.95, 0.12], 2, 26, 'start', ein=0.3).text('5', [1.7, 2.0], 1, 32, ein=0.3),
                         [4.1, 2.87], '4.10', '2.87', 0.7, ein='@Kosinus#2', ein2='@Sinus#2', tein='@vier', tein2='@zwei#2').g()),
         sz('Stumpfer Winkel',
            'Dreh den Pfeil weiter auf hundertfünfundvierzig Grad. Jetzt zeigt er nach links oben. '
            'Der Kosinus wird dabei von selbst negativ: Die erste Komponente ist rund minus vier Komma eins null. '
            'Um die Vorzeichen musst du dich nicht kümmern.',
            *stufen(290, 46, (r'\vec{a} = ' + spalte(r'5 \cdot \cos 145^\circ', r'5 \cdot \sin 145^\circ'), '@Kosinus'),
                    (r'\approx ' + spalte('-4.10', '2.87'), '@rund')),
            n('Vorzeichen kommen|von selbst', 520, 'blau', 48, ein='@Vorzeichen'),
            zahlschritte(Bild(W8).dreh(5, [[0.3, {'w': 35}], ['@Dreh', {'w': 35}], ['@Dreh+2.8', {'w': 145}]], 1, bogen=1.8, ein=0.3)
                         .text('145°', [0.6, 2.2], 2, 30, 'start', ein='@Dreh+2.8').merk([-4.1, 2.87]),
                         [-4.1, 2.87], '−4.10', '2.87', ein='@Kosinus', tein='@rund').g()),
         sz('Zur Polarform',
            'Jetzt umgekehrt: Gegeben sind die Komponenten sechs und fünf. Die Länge r ist der Betrag: rund sieben Komma acht eins. '
            'Für den Winkel schaust du ins Steigungsdreieck: Der Tangens von Phi ist a zwei durch a eins. '
            'Der Rechner liefert rund neununddreissig Komma acht eins Grad.',
            f(VA + ' = ' + spalte(6, 5), 240, 52, ein=0.4),
            *stufen(420, 46, (r'\fa{r} = \sqrt{6^2 + 5^2} = \sqrt{61}', '@Länge'), (r'\approx 7.81', '@rund')),
            *stufen(560, 44, (r'\tan\fb{\varphi} = \dfrac{a_2}{a_1} = \dfrac{5}{6}', '@Tangens'),
                    (r'\ \Rightarrow \ \fb{\varphi} \approx 39.81^\circ', '@neununddreissig')),
            Bild(W8).pfeil([0, 0], [6, 5], 1, 'a', ein=0.3).schritte([0, 0], [6, 5], ein='@Steigungsdreieck')
            .bogen(1.8, 0, 39.81, ein='@Winkel').text('φ', [2.2, 0.5], 2, 34, ein='@Winkel').g()),
         sz('Falle',
            'Und jetzt die Falle. Der Vektor minus sechs, minus fünf zeigt nach links unten. '
            'Der Quotient ist aber derselbe wie vorher. Der Rechner liefert darum wieder neununddreissig Komma acht eins Grad — '
            'das ist die Gegenrichtung! Ist a eins negativ, zählst du hundertachtzig Grad dazu. '
            'Das gibt rund zweihundertneunzehn Komma acht eins Grad.',
            f(VA + ' = ' + spalte(-6, -5), 240, 52, ein=0.4),
            *stufen(420, 46, (r'\dfrac{a_2}{a_1} = \dfrac{-5}{-6} = \dfrac{5}{6}', '@Quotient'), (r'\ \Rightarrow \ \fd{39.81^\circ}', '@neununddreissig')),
            *stufen(600, 46, (r'\fb{\varphi} \approx 39.81^\circ + 180^\circ', '@zählst'), (r'= 219.81^\circ', '@gibt')),
            n('@a_1@ negativ: @+\\,180^\\circ@', 730, 'blau', 46, ein='@zählst+0.8'),
            Bild(W8).pfeil([0, 0], [-6, -5], 1, 'a', ein=0.3)
            .pfeil([0, 0], [6, 5], 4, gestrichelt=True, dicke=4, ein='@Rechner').text('Rechner', [4.3, 5.4], 4, 28, ein='@Rechner')
            .bogen(1.8, 0, 219.81, ein='@zählst').text('φ', [-1.7, 1.6], 2, 34, ein='@zählst').g()),
         sz('Rechts unten',
            'Zeigt der Pfeil nach rechts unten, liefert der Rechner einen negativen Winkel: hier minus neununddreissig Komma acht eins Grad. '
            'Die Richtung stimmt, sie ist nur im Uhrzeigersinn gemessen. Zähl dreihundertsechzig Grad dazu. '
            'Am sichersten ist immer eine Skizze: In welchem Quadranten liegt der Pfeil?',
            *stufen(260, 44, (VA + ' = ' + spalte(6, -5) + r': \quad \arctan\dfrac{-5}{6}', 0.4), (r'\approx -39.81^\circ', '@hier')),
            f(r'\fb{\varphi} \approx -39.81^\circ + 360^\circ = 320.19^\circ', 460, 46, ein='@Zähl'),
            n('immer eine Skizze:|welcher Quadrant?', 610, 'blau', 48, ein='@Skizze'),
            Bild(W8).pfeil([0, 0], [6, -5], 1, 'a', ein=0.3).bogen(1.8, 0, 320.19, ein='@Zähl')
            .text('φ', [-1.9, 1.5], 2, 34, ein='@Zähl').g()),
         merke('Zum Mitnehmen: Kosinus und Sinus machen aus der Polarform die Komponenten. '
               'Zurück geht es mit Betrag und Tangens. Und wenn a eins negativ ist: hundertachtzig Grad dazu.',
               '@a_1 = r \\cdot \\cos\\varphi@,  @a_2 = r \\cdot \\sin\\varphi@|zurück: Betrag und Tangens|@a_1@ negativ: @+\\,180^\\circ@',
               Bild(W8).pfeil([0, 0], [-6, -5], 1, 'a').bogen(1.8, 0, 219.81, ein='@wenn').text('φ', [-1.7, 1.6], 2, 34, ein='@wenn').g(), g=40),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 4 · Kontrolle
CLIP = 'kontrolle-polarform'
W12 = fen(-12.5, 12.5, -12.5, 12.5, xt=[-10, -5, 5, 10], yt=[-10, -5, 5, 10])
clip('kontrolle-polarform', 'Pfeile rechnen: Kontrollfragen zur Polarform',
     'Fünf Fragen zur Polarform: Vorzeichen der Komponenten aus dem Winkel, eine Komponente im Kopf, eine Pfeilspitze setzen, '
     'den Rechnerwert vorhersagen und erkennen, wann er stimmt. Der Clip hält an, fragt und löst dann auf.',
     ['Polarform', 'Winkel', 'Quadrant', 'Tangens', 'Kontrollfragen'], [
         sz('Frage 1',
            'Hundertzwanzig Grad liegt im zweiten Quadranten: Der Pfeil zeigt nach links oben. '
            'Der Kosinus ist dort negativ, der Sinus positiv.',
            f(r'\vec{a} = ' + spalte(r'10 \cdot \cos 120^\circ', r'10 \cdot \sin 120^\circ') + r' \approx ' + spalte(-5, '8.66'), 300, 44, ein='@Kosinus'),
            n('links oben:|@a_1@ negativ, @a_2@ positiv', 520, 'blau', 46, ein='@links'),
            Bild(W12).dreh(10, [[1.0, {'w': 0}], [3.6, {'w': 120}]], 1, bogen=3, ein=1.0).text('120°', [1.2, 3.6], 2, 30, 'start', ein=3.6)
            .merk([-5, 8.66]).g()),
         sz('Frage 2',
            'Die zweite Komponente gehört zum Sinus: acht mal Sinus dreissig Grad. '
            'Der Sinus von dreissig Grad ist ein halb, also vier.',
            *stufen(300, 46, (r'a_2 = \fa{r} \cdot \sin\fb{\varphi} = 8 \cdot \sin 30^\circ', 1.0), ('= 4', '@also')),
            n('@a_1 = 8 \\cdot \\cos 30^\\circ \\approx 6.93@', 470, 'tinte', 44, ein='@also+0.9'),
            zahlschritte(Bild(fen(-2.5, 10.5, -4.5, 8.5)).pfeil([0, 0], [6.93, 4], 1, ein=1.0).bogen(2.2, 0, 30, ein=1.0)
                         .text('30°', [1.15, 0.14], 2, 26, 'start', ein=1.0).text('8', [3.0, 2.6], 1, 32, ein=1.0),
                         [6.93, 4], '6.93', '4', 0.68, ein='@Sinus', tein='@also').g()),
         sz('Frage 3',
            'Neunzig Grad sind ein Viertel einer ganzen Drehung: Der Pfeil zeigt senkrecht nach oben. '
            'Die Spitze liegt in null, zwei.',
            f(r'\vec{a} = ' + spalte(r'2 \cdot \cos 90^\circ', r'2 \cdot \sin 90^\circ') + ' = ' + spalte(0, 2), 300, 46, ein='@Spitze'),
            n('@90^\\circ@: senkrecht nach oben', 520, 'blau', 44, ein='@senkrecht'),
            # enges Fenster (7 Zellen), andere Achsenlage als Leiste 4 Aufgabe 2 (Prüfung 27.12.2026, M5/M6).
            # r = 2, nicht 3: Ein Ziel am Fensterrand (0 | 3) wertete am Handy einen Tipp knapp darüber als falsch.
            Bild(fen(-3.5, 3.5, -3.5, 3.5)).dreh(2, [[1.0, {'w': 0}], [2.8, {'w': 90}]], 1, bogen=0.8, ein=1.0)
            .punkt(0, 2, '(0 | 2)', [0.3, 2.3], farbe=3, ein='@Spitze').g()),
         sz('Frage 4',
            'a zwei durch a eins ist drei durch minus drei, also minus eins. Der Rechner liefert darum minus fünfundvierzig Grad. '
            'Das ist die Gegenrichtung, denn der Pfeil zeigt nach links oben. '
            'Zähl hundertachtzig Grad dazu: Der Winkel Phi ist hundertfünfunddreissig Grad.',
            f(VA + ' = ' + spalte(-3, 3), 240, 54, ein=0.05, gegeben=True),
            *stufen(420, 44, (r'\arctan\dfrac{3}{-3} = \arctan(-1)', 1.0), (r'= \fd{-45^\circ}', '@darum')),
            *stufen(570, 46, (r'\fb{\varphi} = -45^\circ + 180^\circ', '@Zähl'), (r'= 135^\circ', '@Winkel')),
            n('@a_1@ negativ: @+\\,180^\\circ@', 690, 'blau', 46, ein='@Zähl+0.8'),
            Bild(W8).pfeil([0, 0], [-3, 3], 1, 'a', ein=1.0)
            .pfeil([0, 0], [3, -3], 4, gestrichelt=True, dicke=4, ein='@darum').text('Rechner: −45°', [3.3, -4.2], 4, 28, ein='@darum')
            .bogen(1.6, 0, 135, ein='@Zähl').text('135°', [0.9, 1.9], 2, 30, 'start', ein='@Winkel').g()),
         sz('Frage 5',
            'Der Rechner liefert nur Winkel zwischen minus neunzig und neunzig Grad — also Pfeile, die nach rechts zeigen. '
            'Direkt stimmt der Wert darum nur im ersten Quadranten. Ist a eins negativ, fehlen hundertachtzig Grad. '
            'Und zeigt der Pfeil nach rechts unten, zählst du dreihundertsechzig Grad dazu.',
            n('der Rechner liefert nur|Winkel von @-90^\\circ@ bis @90^\\circ@', 270, 'tinte', 44, ein=1.0),
            n('@a_1 \\gt 0@ und @a_2 \\gt 0@: direkt richtig', 450, 'blau', 42, ein='@Direkt'),
            n('@a_1 \\lt 0@: @+\\,180^\\circ@', 560, 'blau', 46, ein='@fehlen'),
            n('@a_1 \\gt 0@ und @a_2 \\lt 0@: @+\\,360^\\circ@', 670, 'blau', 42, ein='@zählst'),
            Bild(W10).pfeil([0, 0], [3, 8], 3, ein=1.0).pfeil([0, 0], [-3, 8], 5, ein='@fehlen').pfeil([0, 0], [-3, -8], 5, ein='@fehlen')
            .pfeil([0, 0], [3, -8], 2, ein='@unten').g()),
         merke('Zum Mitnehmen: Der Winkel verrät den Quadranten und damit die Vorzeichen. '
               'Prüf den Rechnerwinkel: Ist a eins negativ, kommen hundertachtzig Grad dazu. '
               'Ist nur a zwei negativ, dreihundertsechzig Grad.',
               'Winkel → Quadrant → Vorzeichen|@a_1@ negativ: @+\\,180^\\circ@|nur @a_2@ negativ: @+\\,360^\\circ@',
               Bild(W8).pfeil([0, 0], [-3, 3], 1, 'a').bogen(1.6, 0, 135, ein='@Prüf').g(), g=42),
     ], [
         wahl('Frage 1', 'Ein Vektor hat r = 10 und φ = 120°. Welche Vorzeichen haben a₁ und a₂?',
              ['minus, plus', 'plus, plus', 'plus, minus'], 0,
              {0: 'Ja.',
               1: 'Das gilt bis 90°. Wohin zeigt ein Pfeil bei 120°?',
               2: 'So zeigt der Pfeil nach rechts unten. Dreh im Gegenuhrzeigersinn.'},
              sprich='Ein Vektor hat r gleich zehn und Phi gleich hundertzwanzig Grad. Welche Vorzeichen haben a eins und a zwei?',
              rueck_sprich={1: 'Das gilt bis neunzig Grad. Wohin zeigt ein Pfeil bei hundertzwanzig Grad?',
                            2: 'So zeigt der Pfeil nach rechts unten. Dreh im Gegenuhrzeigersinn.'}, dreh_um=1),
         wahl('Frage 2', 'r = 8 und φ = 30°. Wie gross ist a₂? Rechne im Kopf.',
              ['4', '6.93', '8'], 0,
              {0: 'Ja.',
               1: 'Das ist a₁, gerechnet mit dem Kosinus. Zu a₂ gehört der Sinus.',
               2: 'Das ist die Länge des Pfeils. Eine Komponente ist hier kürzer.'},
              sprich='r gleich acht und Phi gleich dreissig Grad. Wie gross ist a zwei? Rechne im Kopf.',
              rueck_sprich={1: 'Das ist a eins, gerechnet mit dem Kosinus. Zu a zwei gehört der Sinus.',
                            2: 'Das ist die Länge des Pfeils. Eine Komponente ist hier kürzer.'}, dreh_um=2),
         klick('Frage 3', 'Ein Pfeil startet im Ursprung und hat r = 2 und φ = 90°. Tipp auf seine Spitze.',
               [0, 2], 'Getroffen: (0 | 2).',
               [{'bei': [-2, 0], 'text': 'Das wäre φ = 180°. Das ist eine Vierteldrehung zu weit.',
                 'sprich': 'Das wäre Phi gleich hundertachtzig Grad. Das ist eine Vierteldrehung zu weit.'},
                {'bei': [0, -2], 'text': 'Das wäre φ = 270°. Der Winkel dreht im Gegenuhrzeigersinn, also zuerst nach oben.',
                 'sprich': 'Das wäre Phi gleich zweihundertsiebzig Grad. Der Winkel dreht im Gegenuhrzeigersinn, also zuerst nach oben.'},
                {'bei': [2, 0], 'text': 'Hier beginnt die Drehung: φ = 0°. Dreh ein Viertel einer ganzen Drehung.',
                 'sprich': 'Hier beginnt die Drehung, bei null Grad. Dreh ein Viertel einer ganzen Drehung.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — dreh von der positiven x-Achse aus um 90° im Gegenuhrzeigersinn.',
               sprich='Ein Pfeil startet im Ursprung und hat r gleich zwei und Phi gleich neunzig Grad. Tipp auf seine Spitze.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Dreh von der positiven x-Achse aus '
                             'um neunzig Grad im Gegenuhrzeigersinn.'),
         # Andere Bauart als Leiste 4 Aufgabe 4 (dort: aus dem Rechnerwert den Winkel einstellen): hier den Rechnerwert
         # vorhersagen. Keine Rückmeldung nennt die Rechnung zur Lösung (Prüfung 27.12.2026, M5).
         wahl('Frage 4', 'Was zeigt der Rechner für arctan(a₂ / a₁) an?',
              ['−45°', '135°', '45°'], 0,
              {0: 'Ja.',
               1: 'Das ist der Winkel φ von a. Der Rechner kennt aber nur den Quotienten.',
               2: 'Achte auf das Vorzeichen: 3 durch −3 ist negativ.'},
              sprich='Was zeigt der Rechner für den Arkustangens von a zwei durch a eins an?',
              rueck_sprich={1: 'Das ist der Winkel Phi von a. Der Rechner kennt aber nur den Quotienten.',
                            2: 'Achte auf das Vorzeichen: drei durch minus drei ist negativ.'}, dreh_um=0),
         wahl('Frage 5', 'Bei welchen Komponenten a₁ und a₂ liefert arctan(a₂ / a₁) direkt φ?',
              ['3 und 8', '−3 und 8', '−3 und −8'], 0,
              {0: 'Ja.',
               1: 'Dieser Pfeil zeigt nach links oben. Dem Rechnerwinkel fehlen 180°.',
               2: 'Links unten ist der Quotient positiv. Der Rechner liefert die Gegenrichtung.'},
              sprich='Bei welchen Komponenten a eins und a zwei liefert der Arkustangens von a zwei durch a eins direkt Phi?',
              rueck_sprich={1: 'Dieser Pfeil zeigt nach links oben. Dem Rechnerwinkel fehlen hundertachtzig Grad.',
                            2: 'Links unten ist der Quotient positiv. Der Rechner liefert die Gegenrichtung.'},
              dreh_um=0),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
CLIP = 'zerlegen'
A5, B5 = [1, -2], [3, 3]
WZF = fen(-2.5, 10.5, -6.5, 6.5)      # Fenster Kapitel 5 — nicht «WZ»: so heissen die Wortzeiten (Prüfung 27.12.2026, H1)
GS = lambda z1, z2: r'\begin{array}{rcl} ' + z1 + r' \\ ' + z2 + r' \end{array}'


def zerlegt(b, **kw):
    """Das fertige Bild der Zerlegung c = 2a + 2b (Kapitel 5)."""
    return (b.linie([-1.25, 2.5], [3.25, -6.5], 1, **kw).linie([-2.5, -2.5], [6.5, 6.5], 2, **kw)
            .linie([8, 2], [6, 6], 1, **kw).linie([8, 2], [2, -4], 2, **kw))


clip('zerlegen', 'Pfeile rechnen: zerlegen in zwei Richtungen',
     'Linearkombination s · a + t · b: aus zwei Vektoren neue bauen und umgekehrt einen Vektor in zwei Richtungen zerlegen — '
     'zeichnerisch mit Parallelen, rechnerisch mit zwei Gleichungen. Mit negativen Faktoren, dem kollinearen Sonderfall und Kräften.',
     ['Linearkombination', 'Zerlegung', 'Gleichungssystem', 'kollinear', 'Resultierende', 'Kräfte'], [
         sz('Bauen',
            'Aus zwei Vektoren lassen sich viele neue bauen. Zum Beispiel so: Streck a auf das Doppelte und häng b an. '
            'Das Ergebnis ist zwei mal a plus ein mal b. So ein Ausdruck heisst Linearkombination von a und b.',
            f(VA + ' = ' + spalte(1, -2) + r', \quad ' + VB + ' = ' + spalte(3, 3), 250, 48, ein=0.4),
            f(r'2 \cdot ' + VA + r' + 1 \cdot ' + VB + ' = ' + spalte(2, -4) + ' + ' + spalte(3, 3) + r' = \fc{' + spalte(5, -1) + '}', 430, 40,
              ein='@Ergebnis'),
            n('Linearkombination:|@s \\cdot \\fa{\\vec{a}} + t \\cdot \\fb{\\vec{b}}@', 630, 'blau', 46, ein='@Linearkombination'),
            Bild(WZF).pfeil([0, 0], B5, 2, 'b', ein=0.3, aus='@häng')
            .wander([[0.3, [0, 0], A5], ['@Streck', [0, 0], A5], ['@Streck+1.6', [0, 0], [2, -4]]], 1, ein=0.3)
            .wander([['@häng', [0, 0], B5], ['@häng+1.6', [2, -4], [5, -1]]], 2, ein='@häng')
            .name([0, 0], [2, -4], '2·a', 1, 1, ein='@Streck+1.6').name([2, -4], [5, -1], 'b', 2, -1, ein='@häng+1.6')
            .pfeil([0, 0], [5, -1], 3, ein='@Ergebnis').merk([2, -4]).g()),
         sz('Zerlegen',
            'Jetzt umgekehrt: Der Vektor c ist gegeben, gesucht sind die Zahlen s und t. Zeichnerisch geht das so: '
            'Zieh durch die Spitze von c eine Parallele zu a und eine Parallele zu b. '
            'Sie schneiden die Geraden, auf denen a und b liegen. Es entsteht ein Parallelogramm: '
            'Seine Seiten sind s mal a und t mal b. Hier liest du ab: s gleich zwei, t gleich zwei.',
            f(VC + ' = ' + spalte(8, 2) + r' = s \cdot ' + VA + r' + t \cdot ' + VB, 250, 46, ein=0.4),
            n('Parallelen durch|die Spitze von @\\fc{\\vec{c}}@', 440, 'tinte', 44, ein='@Zieh'),
            f(r's = 2, \qquad t = 2', 620, 56, ein='@liest'),
            Bild(WZF).pfeil([0, 0], A5, 1, 'a', 1, ein=0.3, aus='@Seiten').pfeil([0, 0], B5, 2, 'b', ein=0.3, aus='@Seiten')
            .pfeil([0, 0], [8, 2], 3, 'c', -1, lage=0.8, ein=0.3)
            .linie([-1.25, 2.5], [3.25, -6.5], 1, ein='@Geraden').linie([-2.5, -2.5], [6.5, 6.5], 2, ein='@Geraden')
            .linie([8, 2], [6, 6], 1, ein='@Parallele').linie([8, 2], [2, -4], 2, ein='@Parallele#2')
            .pfeil([0, 0], [2, -4], 1, '2·a', 1, ein='@Seiten').pfeil([0, 0], [6, 6], 2, '2·b', ein='@Seiten').g()),
         sz('Rechnen',
            'Rechnerisch liefert jede Zeile eine Gleichung: oben s plus drei t gleich acht, unten minus zwei s plus drei t gleich zwei. '
            'Das ist ein Gleichungssystem mit zwei Unbekannten. Zieh die untere Gleichung von der oberen ab: '
            'Es bleibt drei s gleich sechs. Also ist s gleich zwei, und damit auch t gleich zwei. Das passt zum Bild.',
            f(r's \cdot ' + spalte(1, -2) + r' + t \cdot ' + spalte(3, 3) + ' = ' + spalte(8, 2), 240, 46, ein=0.4),
            f(GS(r's + 3t & = & 8', r'-2s + 3t & = & 2'), 420, 48, ein='@oben'),
            *stufen(620, 48, ('3s = 6', '@bleibt'), (r'\ \Rightarrow \ s = 2,', '@Also'), (r'\quad t = 2', '@damit')),
            zerlegt(Bild(WZF)).pfeil([0, 0], [8, 2], 3, 'c', -1, lage=0.8).pfeil([0, 0], [2, -4], 1, '2·a', 1)
            .pfeil([0, 0], [6, 6], 2, '2·b').g()),
         sz('Negative Faktoren',
            'Die Faktoren dürfen auch negativ sein. Für das Ziel eins, sieben brauchst du minus zwei mal a: '
            'Du gehst rückwärts, gegen die Richtung von a. Dann folgt noch ein mal b.',
            *stufen(270, 46, (VC + ' = ' + spalte(1, 7), 0.4), (r'= -2 \cdot ' + VA, '@minus'), (r'+ 1 \cdot ' + VB, '@Dann')),
            n('negativer Faktor:|rückwärts gehen', 470, 'blau', 48, ein='@rückwärts'),
            Bild(fen(-5.5, 7.5, -4.5, 8.5)).pfeil([0, 0], A5, 1, 'a', 1, ein=0.3).pfeil([0, 0], B5, 2, 'b', -1, ein=0.3)
            .pfeil([0, 0], [1, 7], 3, 'c', -1, lage=0.75, ein=0.3)
            .wander([['@brauchst', [0, 0], A5], ['@brauchst+2.2', [0, 0], [-2, 4]]], 1, ein='@brauchst')
            .name([0, 0], [-2, 4], '−2·a', 1, 1, ein='@brauchst+2.2')
            .wander([['@Dann', [0, 0], B5], ['@Dann+1.6', [-2, 4], [1, 7]]], 2, ein='@Dann').merk([-2, 4]).g()),
         sz('Kollinear',
            'Ein Sonderfall: Sind a und b kollinear, liegen alle Kombinationen auf derselben Geraden. '
            'Ein Ziel neben dieser Geraden erreichst du nie. Das Gleichungssystem hat dann keine Lösung.',
            f(VA + ' = ' + spalte(3, -1) + r', \quad ' + VB + ' = ' + spalte(-6, 2), 260, 48, ein=0.4),
            n('kollinear: nur eine Richtung', 460, 'blau', 46, ein='@kollinear'),
            n('@\\fc{\\vec{c}}@ liegt daneben: keine Lösung', 580, 'rot', 44, ein='@Ziel'),
            Bild(W8).linie([-7.5, 2.5], [7.5, -2.5], 5, ein='@Geraden').pfeil([0, 0], [-6, 2], 2, 'b', ein=0.3)
            .pfeil([0, 0], [3, -1], 1, 'a', -1, ein=0.3).pfeil([0, 0], [2, 4], 3, 'c', ein='@Ziel').g()),
         sz('Kräfte',
            'In der Physik brauchst du beide Richtungen. Zusammensetzen: Zwei Kräfte greifen am selben Punkt an. '
            'Ihre Resultierende ist die Summe: erst die Komponenten addieren, dann den Betrag rechnen — '
            'rund achtundfünfzig Komma drei eins Newton. Und zerlegen: Eine Kraft wird in zwei vorgegebene Richtungen aufgeteilt.',
            f(r'\fc{\vec{R}} = ' + spalte(40, 30) + r'\,\text{N} + ' + spalte(-10, 20) + r'\,\text{N} = ' + spalte(30, 50) + r'\,\text{N}', 260, 42,
              ein='@Resultierende'),
            *stufen(450, 46, (r'|\vec{R}| = \sqrt{30^2 + 50^2}\,\text{N}', '@Betrag'), (r'\approx 58.31\,\text{N}', '@rund')),
            n('zusammensetzen und zerlegen', 610, 'blau', 46, ein='@zerlegen'),
            Bild(fen(-25, 65, -15, 75, xt=[-20, 20, 40, 60], yt=[20, 40, 60]), xname='x [N]', yname='y [N]')
            .pfeil([0, 0], [40, 30], 1, 'F₁', -1, ein=0.3).pfeil([0, 0], [-10, 20], 2, 'F₂', ein=0.3, aus='@Resultierende')
            .wander([['@Resultierende', [0, 0], [-10, 20]], ['@Resultierende+1.8', [40, 30], [30, 50]]], 2, ein='@Resultierende')
            .name([40, 30], [30, 50], 'F₂', 2, -1, ein='@Resultierende+1.8')
            .pfeil([0, 0], [30, 50], 3, 'R', ein='@Komponenten').g()),
         merke('Zum Mitnehmen: Eine Linearkombination ist eine Kette aus gestreckten Pfeilen. '
               'Zerlegen heisst die Faktoren suchen — mit Parallelen im Bild oder mit zwei Gleichungen in der Rechnung.',
               '@s \\cdot \\vec{a} + t \\cdot \\vec{b}@: Kette aus gestreckten Pfeilen|im Bild: Parallelen|in der Rechnung: zwei Gleichungen',
               zerlegt(Bild(WZF)).pfeil([0, 0], [8, 2], 3, 'c', -1, lage=0.8).pfeil([0, 0], [2, -4], 1, '2·a', 1, ein='@Parallelen')
               .pfeil([0, 0], [6, 6], 2, '2·b', ein='@Parallelen').g(), g=40),
         jetzt_du(),
     ])

# ════════════════════════════════════════════════ Kapitel 5 · Kontrolle
CLIP = 'kontrolle-zerlegen'
clip('kontrolle-zerlegen', 'Pfeile rechnen: Kontrollfragen zur Linearkombination',
     'Fünf Fragen zur Linearkombination: eine Kette im Bild setzen, Faktoren im Kopf finden, das Gleichungssystem aufstellen, '
     'den kollinearen Sonderfall erkennen und zwei Kräfte zusammensetzen. Der Clip hält an, fragt und löst dann auf.',
     ['Linearkombination', 'Zerlegung', 'Gleichungssystem', 'Resultierende', 'Kontrollfragen'], [
         sz('Frage 1',
            'Zwei mal a führt nach zwei, vier. Von dort geht es mit b eins nach rechts und eins nach unten. '
            'Die Kette endet im Punkt drei, drei.',
            *stufen(300, 46, (r'2 \cdot ' + spalte(1, 2) + ' + ' + spalte(1, -1), 1.0), (r'= \fc{' + spalte(3, 3) + '}', '@Kette')),
            n('erst strecken,|dann anhängen', 520, 'blau', 46, ein='@dort'),
            # enges Fenster (6 Zellen), Ziel mit zwei nichtnegativen Koordinaten (Prüfung 27.12.2026, M6)
            Bild(fen(-1.5, 4.5, -1.5, 4.5)).pfeil([0, 0], [1, 2], 1, 'a', 1, gegeben=True).pfeil([0, 0], [1, -1], 2, 'b', -1, gegeben=True)
            .wander([[1.0, [0, 0], [1, 2]], [2.6, [0, 0], [2, 4]]], 1, ein=1.0)
            .wander([['@dort', [0, 0], [1, -1]], ['@dort+1.8', [2, 4], [3, 3]]], 2, ein='@dort')
            .punkt(3, 3, '(3 | 3)', [3.2, 3.1], 'start', 3, ein='@Kette').merk([2, 4]).g()),
         sz('Frage 2',
            'Jede Zeile gibt eine Gleichung. Oben: zwei s gleich sechs, also s gleich drei. '
            'Unten: drei t gleich minus sechs, also t gleich minus zwei.',
            f(VA + ' = ' + spalte(2, 0) + r', \ ' + VB + ' = ' + spalte(0, 3) + r', \ ' + VC + ' = ' + spalte(6, -6), 250, 44, ein=0.05,
              gegeben=True),
            f(GS(r'2s & = & 6', r'3t & = & -6'), 440, 48, ein=1.0),
            *stufen(640, 52, ('s = 3,', '@also'), (r'\qquad t = -2', '@also#2')),
            Bild(W8).pfeil([0, 0], [6, 0], 1, '3·a', ein='@Oben').pfeil([6, 0], [6, -6], 2, '−2·b', -1, 64, ein='@Unten')
            .pfeil([0, 0], [6, -6], 3, 'c', -1, ein=1.0).g()),
         sz('Frage 3',
            'Lies Zeile für Zeile: Oben stehen vier, minus zwei und acht. Unten stehen eins, drei und neun. '
            'Die Lösung ist übrigens s gleich drei und t gleich zwei.',
            f(r's \cdot ' + spalte(4, 1) + r' + t \cdot ' + spalte(-2, 3) + ' = ' + spalte(8, 9), 260, 48, ein=0.05, gegeben=True),
            f(GS(r'4s - 2t & = & 8', r's + 3t & = & 9'), 470, 48, ein=1.0),
            n('jede Zeile: eine Gleichung', 680, 'blau', 46, ein='@Unten')),
         sz('Frage 4',
            'a ist minus zwei mal b: Die beiden sind kollinear. Alle Kombinationen liegen darum auf einer Geraden durch den Ursprung — '
            'und c liegt daneben.',
            f(VA + ' = ' + spalte(4, -2) + r', \ ' + VB + ' = ' + spalte(-2, 1) + r', \ ' + VC + ' = ' + spalte(2, 2), 250, 44, ein=0.05,
              gegeben=True),
            f(VA + r' = -2 \cdot ' + VB, 450, 52, ein=1.0),
            n('kollinear: @\\fc{\\vec{c}}@ ist nicht erreichbar', 620, 'rot', 44, ein='@daneben'),
            Bild(W8).linie([-7.5, 3.75], [7.5, -3.75], 5, ein='@kollinear').pfeil([0, 0], [4, -2], 1, 'a', -1, ein=1.0)
            .pfeil([0, 0], [-2, 1], 2, 'b', -1, lage=0.8, ein=1.0).pfeil([0, 0], [2, 2], 3, 'c', ein='@daneben').g()),
         sz('Frage 5',
            'Addier zuerst die Komponenten: Die waagrechten heben sich auf, die senkrechten geben zusammen achtzig Newton. '
            'Die Beträge zu addieren wäre falsch: Fünfzig plus fünfzig ist zu viel.',
            f(r'\fa{\vec{F}_1} = ' + spalte(30, 40) + r'\,\text{N}, \quad \fb{\vec{F}_2} = ' + spalte(-30, 40) + r'\,\text{N}', 250, 44, ein=0.05,
              gegeben=True),
            *stufen(450, 44, (r'\fc{\vec{R}} = ' + spalte('30 + (-30)', '40 + 40') + r'\,\text{N}', 1.0),
                    ('= ' + spalte(0, 80) + r'\,\text{N}', '@achtzig')),
            n('@|\\vec{R}| = 80\\,\\text{N}@, nicht @100\\,\\text{N}@', 650, 'blau', 46, ein='@Beträge'),
            Bild(fen(-50, 50, -10, 90, xt=[-40, -20, 20, 40], yt=[20, 40, 60, 80]), xname='x [N]', yname='y [N]')
            .pfeil([0, 0], [30, 40], 1, 'F₁', -1, ein=1.0).pfeil([30, 40], [0, 80], 2, 'F₂', -1, ein='@waagrechten')
            .pfeil([0, 0], [0, 80], 3, 'R', -1, ein='@senkrechten').g()),
         merke('Zum Mitnehmen: Jede Zeile der Vektorgleichung ist eine Gleichung für s und t. '
               'Sind die beiden Vektoren kollinear, gibt es meist keine Lösung. '
               'Und bei Kräften gilt: erst die Komponenten addieren, dann den Betrag rechnen.',
               'jede Zeile: eine Gleichung|kollinear: meist keine Lösung|Kräfte: erst Komponenten, dann Betrag',
               zerlegt(Bild(WZF)).pfeil([0, 0], [8, 2], 3, 'c', -1, lage=0.8).pfeil([0, 0], [2, -4], 1, '2·a', 1)
               .pfeil([0, 0], [6, 6], 2, '2·b').g(), g=40),
     ], [
         klick('Frage 1', 'Die Pfeile von a (blau) und b (orange) starten im Ursprung. Tipp auf den Punkt, in dem die Kette 2 · a + b endet.',
               [3, 3], 'Getroffen: (3 | 3).',
               [{'bei': [2, 1], 'text': 'Das ist a + b. Verlangt ist 2 · a: Geh den Pfeil von a zweimal.',
                 'sprich': 'Das ist a plus b. Verlangt ist zwei mal a: Geh den Pfeil von a zweimal.'},
                {'bei': [3, 0], 'text': 'Das ist a + 2 · b. Der Faktor 2 gehört zu a.',
                 'sprich': 'Das ist a plus zwei mal b. Der Faktor zwei gehört zu a.'},
                {'bei': [2, 4], 'text': 'Das ist 2 · a. Jetzt fehlt noch b: von hier 1 nach rechts und 1 nach unten.',
                 'sprich': 'Das ist zwei mal a. Jetzt fehlt noch b: von hier eins nach rechts und eins nach unten.'}],
               'Nicht ganz. Der grüne Kreis zeigt die Stelle — geh zweimal a und häng dann b an.',
               sprich='Die Pfeile von a und b starten im Ursprung. Tipp auf den Punkt, in dem die Kette zwei mal a plus b endet.',
               falsch_sprich='Nicht ganz. Der grüne Kreis zeigt die Stelle. Geh zweimal a und häng dann b an.'),
         wahl('Frage 2', 'Für welche Zahlen gilt s · a + t · b = c?',
              ['s = 3, t = −2', 's = 3, t = 2', 's = −2, t = 3'], 0,
              {0: 'Ja.',
               1: 's stimmt. Unten soll 3 · t = −6 geben.',
               2: 'Vertauscht: s gehört zu a, t gehört zu b.'},
              sprich='Für welche Zahlen gilt s mal a plus t mal b gleich c?',
              rueck_sprich={1: 's stimmt. Unten soll drei mal t gleich minus sechs geben.',
                            2: 'Vertauscht: s gehört zu a, t gehört zu b.'}, dreh_um=2),
         wahl('Frage 3', 'Welche Gleichung liefert die obere Zeile?',
              ['4s − 2t = 8', '4s + t = 8', '4s − 2t = 9'], 0,
              {0: 'Ja.',
               1: 'Das sind die zwei Zahlen von a. Lies waagrecht: 4, −2 und 8.',
               2: 'Links stimmt. Rechts steht die obere Zahl von c.'},
              rueck_sprich={1: 'Das sind die zwei Zahlen von a. Lies waagrecht: vier, minus zwei und acht.',
                            2: 'Links stimmt. Rechts steht die obere Zahl von c.'}, dreh_um=0),
         wahl('Frage 4', 'Lässt sich c als s · a + t · b schreiben?',
              ['nein', 'ja, mit s = 1 und t = 1', 'ja, das geht immer'], 0,
              {0: 'Richtig.',
               1: 'Rechne nach: oben 2, unten aber −1 statt 2.',
               2: 'Nicht immer. Vergleich a mit b.'},
              sprich='Lässt sich c als s mal a plus t mal b schreiben?',
              rueck_sprich={0: 'Richtig.',
                            1: 'Rechne nach: oben zwei, unten aber minus eins statt zwei.',
                            2: 'Nicht immer. Vergleich a mit b.'}, dreh_um=1),
         wahl('Frage 5', 'Zwei Kräfte greifen am selben Punkt an. Wie gross ist der Betrag der Resultierenden?',
              ['80 N', '100 N', '0 N'], 0,
              {0: 'Ja.',
               1: 'Du hast die Beträge addiert. Addier zuerst die Komponenten.',
               2: 'Das stimmt nur für die waagrechten Komponenten. Was geben die senkrechten?'},
              rueck_sprich={1: 'Du hast die Beträge addiert. Addier zuerst die Komponenten.',
                            2: 'Das stimmt nur für die waagrechten Komponenten. Was geben die senkrechten?'}, dreh_um=2),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (interpoliert): %d' % len(UNAUFGELOEST))
    for u in UNAUFGELOEST:
        print('  ', u)
# Wo steht die richtige Antwort? Über alle Wahlfragen soll keine Position überwiegen (HOWTO §15).
alle = [p for l in RICHTIG.values() for p in l]
print('richtige Antwort an Position 1/2/3:', [alle.count(i) for i in range(3)], RICHTIG)
if GESCHAETZT:
    print('Anker GESCHÄTZT (keine Wortzeiten zu Clip, Szene oder Sprechertext): %d' % len(GESCHAETZT))
    for u in GESCHAETZT:
        print('  ', u)
    if WZ and not os.environ.get('VOR_VERTONUNG'):
        raise SystemExit('[FEHLER] %d Anker sind geschätzt, obwohl wortzeiten.json vorliegt. Neu vertonte Szenen zuerst '
                         'messen (wortzeiten.py); vor der Vertonung mit VOR_VERTONUNG=1 aufrufen.' % len(GESCHAETZT))
