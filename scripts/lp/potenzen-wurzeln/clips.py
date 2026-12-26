"""Erzeugt die zehn Drehbücher des Leitprogramms Potenzen und Wurzeln (SP 1.2, 24.12.2026).

  python3 scripts/lp/potenzen-wurzeln/clips.py

Clips `s1-2-lp-*`, Reihe «Potenzen und Wurzeln», Theme `begreifbar-schlicht`, alle `"probe": true`.
Je Kapitel ein Einführungsclip und ein Kontrollclip (HOWTO-leitprogramme §7).

Zeiten auf dem Ton: Einblendungen und Bewegungsstützpunkte stehen als Anker '@wort' (erstes Wort, das so
beginnt), '@wort#2' (zweites Vorkommen), '@wort+0.6' / '@wort-0.3' (versetzt) oder '@wort>' (Wortende).
`sz()` löst sie auf: mit den gemessenen Wortzeiten aus `wortzeiten.json` (wortzeiten.py, faster-whisper),
solange der Sprechertext der Szene dort unverändert steht — sonst mit einer Schätzung aus der Lage im Text
(14 Zeichen je Sekunde ab 0.4 s). Anker nie auf Zahlwörter legen: Whisper schreibt sie als Ziffern.
Die Ankermaschine (_anker, _aufloesen) und die Helfer bis graf() sind unverändert aus
scripts/lp/zehnerpotenzen-quadratwurzeln/clips.py (dort aus lineare-gleichungen).

Das Skript rettet beim Neulauf die gemessenen `dauer` (gleicher Szenenname). Darum darf es nach der Vertonung
erneut laufen; nur Szenen mit neuem Text brauchen danach build-clip-ton.py --szenen.

Aufbau: Formeln links (x 150), ein Bild rechts (x 1010, y 175, 760 × 760) ohne Achsen und ohne Raster, aus
`figuren` mit `bewegung`: Faktor-Kacheln, die über den Bruchstrich wandern (Kapitel 1), und die Faktor-Leiter
(Kapitel 2 und 3: gleicher Faktor = gleich langer Schritt, ein Punkt wandert Schritt um Schritt).
Kapitel 4 und 5 kommen ohne Bild aus (Rechenzeilen, die Zeile um Zeile zum Wort erscheinen).

Farben — eine Farbe, eine Bedeutung, gleich wie auf der Seite:
  1 blau   = Basis, Faktor                       \\fa{…}
  2 orange = Exponent (auch Wurzelexponent)      \\fb{…}
  3 grün   = Ergebnis, Ziel                      \\fc{…}
  4 rot    = Fehler, nicht Definiertes           \\fd{…}
  5 Tinte  = neutral

Fragebild (HOWTO §15): Die Frage-Szenen tragen kein Bild; alles erscheint ab 1.0 s (nach der Antwort).
Die Fragen werden ohne Antwortmöglichkeiten vorgelesen; wahl() dreht die Reihenfolge der Optionen fest.
"""
import difflib
import json
import os
import re
import zlib

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
PREFIX = 's1-2-lp-'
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


def f(t, y, g=52, ein=0.8, x=LX):
    return dict(typ='formel', text=t, x=x, y=y, groesse=g, ein=ein)


def geg(t, y=320, g=58):
    """Der gegebene Term einer Kontrollfrage: steht schon beim Stellen der Frage auf der Bühne (Prüfung 25.12.2026,
    M7). Der Fragekasten setzt nur Text — «x hoch 5/2» liesse sich als x^(5/2) oder x^5/2 lesen."""
    return dict(typ='formel', text=t, x=LX, y=y, groesse=g, ein=0.0, gegeben=True)


def fo(t, y, g, dx, ein=1.0):
    """Fortsetzung der gegebenen Zeile rechts daneben; reiht sich in die Abfolge der Lösungszeilen ein."""
    return dict(typ='formel', text=t, x=LX + dx, y=y, groesse=g, ein=ein, folge=True)


def op(t, y, ein, g=46, falsch=False):
    """Die Umformung rechts neben der Zeile, orange (wie im Heft); rot, wenn sie keine Äquivalenzumformung ist."""
    return f((r'\fd{\mid ' if falsch else r'\fb{\mid ') + t + '}', y, g, ein, OX)


def n(t, y, farbe='blau', g=44, ein=2.4):
    return dict(typ='notiz', text=t, x=LX, y=y, groesse=g, farbe=farbe, ein=ein)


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
            if e['typ'] in ('formel', 'notiz') and (e.get('x') == LX or e.pop('folge', False)):
                t = max(e.get('ein', 1.0), 1.0)
                if vorher is not None:
                    t = max(t, vorher + 0.6)
                e['ein'] = round(t, 2)
                vorher = t
            elif e['typ'] in ('formel',) and e.get('ein', 1.0) < 1.0:
                e['ein'] = 1.0
    return s


# Fragetext → Platz der richtigen Antwort (0, 1, 2), wo die feste Drehung sie häufte
ZIEL = {'2x⁻³ ohne negativen Exponenten?': 2, 'Und x³ + x³ ergibt …': 2, 'Die vierte Wurzel aus 16 ist …': 1, 'Zwischen welchen ganzen Zahlen liegt ³√50?': 1, 'Wie gross ist 25 hoch −1/2?': 1, 'Berechne 81 hoch 0.75.': 1}


def wahl(szene, text, opt, richtig, rueck, sprich=None, rueck_sprich=None, bei=0.3, alt=None):
    """Die richtige Antwort steht nicht immer zuoberst (deterministisch gedreht, wie im Vorbild).
    alt: der frühere Fragetext — die Drehung hängt am Text, und an der Drehung hängen die Namen der Tondateien der
    Rückmeldungen (r0, r1, r2). Wer nur den angezeigten Text ändert, behält mit alt die Drehung und damit den Ton."""
    k = zlib.crc32((szene + '|' + (alt or text)).encode('utf-8')) % len(opt)
    if (alt or text) in ZIEL:   # Ausgleich: sonst stünde die richtige Antwort in einem Clip fast immer an derselben Stelle
        k = (richtig - ZIEL[alt or text]) % len(opt)
    dreh = lambda i: (i - k) % len(opt)
    opt = [opt[(i + k) % len(opt)] for i in range(len(opt))]
    d = {'szene': szene, 'bei': bei, 'typ': 'wahl', 'text': text, 'optionen': opt,
         'richtig': dreh(richtig), 'rueck': {str(dreh(i)): v for i, v in rueck.items()}}
    if sprich:
        d['sprich'] = sprich
    if rueck_sprich:
        d['rueck_sprich'] = {str(dreh(i)): v for i, v in rueck_sprich.items()}
    return d




def r3(p):
    return [round(p[0], 3), round(p[1], 3)]


def geo(x0, y0, span):
    return dict(xbereich=[x0, x0 + span], ybereich=[y0, y0 + span], achsen=False, raster=False)


def V(pkte, farbe=1, fu=0.12, **kw):
    return dict(art='vieleck', punkte=[r3(p) for p in pkte], farbe=farbe, fuellung=fu, **kw)


def S(a, b, farbe=5, gest=False, dicke=4, **kw):
    d = dict(art='strecke', von=r3(a), bis=r3(b), farbe=farbe, dicke=dicke, **kw)
    if gest:
        d['gestrichelt'] = True
    return d


def T(x, y, text, farbe=5, anker='middle', g=30, kursiv=False, **kw):
    return dict(art='text', bei=[round(x, 3), round(y, 3)], text=text, farbe=farbe, anker=anker, groesse=g, kursiv=kursiv, **kw)


def K(m, r, farbe=5, fu=1, **kw):
    return dict(art='kreis', m=r3(m), r=r, farbe=farbe, fuellung=fu, **kw)


def mit(fg, **kw):
    d = dict(fg)
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def graf(W, figuren=(), ein=0.05, **kw):
    g = dict(typ='graf', x=GX, y=GY, breite=GB, hoehe=GH, abstand=0, anim='fade', ein=ein,
             kurven=[], geraden=[], punkte=[], figuren=list(figuren), pfeile=False, **W)
    g.update(kw)
    return g


def qu(x, y, s):
    return [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]


def kachel(x, y, farbe, text='a', nach=None, t0=None, t1=None, **kw):
    """Eine Faktor-Kachel (Seite 0.9) mit Buchstabe; mit nach=(x1, y1) fährt sie zwischen t0 und t1 dorthin."""
    v = V(qu(x, y, 0.9), farbe, 0.18, **kw)
    t = T(x + 0.45, y + 0.3, text, 5, g=34, kursiv=True, **kw)
    if nach:
        v['bewegung'] = [[t0, {}], [t1, {'punkte': [r3(p) for p in qu(nach[0], nach[1], 0.9)]}]]
        t['bewegung'] = [[t0, {}], [t1, {'bei': [round(nach[0] + 0.45, 3), round(nach[1] + 0.3, 3)]}]]
    return [v, t]



def jetzt_du(sim):
    if sim == 'umformer':
        return sz('Jetzt du', 'Jetzt du: Löse die Aufgaben im Umformer unter dem Clip.',
                  titel('Jetzt du', 280, 86),
                  n('Löse die Aufgaben|im Umformer unter dem Clip.', 430, 'blau', 50, ein=0.6))
    return sz('Jetzt du', 'Jetzt du: Erkunde diese Zusammenhänge in der nachfolgenden Animation und löse die Aufgaben.',
              titel('Jetzt du', 280, 86),
              n('Erkunde diese Zusammenhänge|in der nachfolgenden Animation|und löse die Aufgaben.', 430, 'blau', 50, ein=0.6))


FOLGE = {'potenzterme': 1, 'kontrolle-potenzterme': 2, 'nte-wurzel': 3, 'kontrolle-nte-wurzel': 4,
         'rationale-exponenten': 5, 'kontrolle-rationale-exponenten': 6, 'wurzelterme': 7, 'kontrolle-wurzelterme': 8,
         'hierarchie': 9, 'kontrolle-hierarchie': 10}


def clip(name, titel_, kurz, schlag, szenen, fragen=None, art='Einführungsclip'):
    alt = R + 'clips/' + PREFIX + name + '.json'
    if os.path.exists(alt):
        # Gleicher Name: die gemessene (und gekürzte) Dauer bleibt — auch bei neuem Text, denn build-clip-ton.py
        # --szenen braucht die alte Dauer, um das alte Stück aus der Spur zu schneiden. Neuer Name: ganzen Clip vertonen.
        alt_sz = json.load(open(alt))['szenen']
        frueher = {(q['name'], q['sprecher']): q.get('dauer') for q in alt_sz}
        nach_name = {q['name']: q.get('dauer') for q in alt_sz}
        for q in szenen:
            d_ = frueher.get((q['name'], q['sprecher'])) or nach_name.get(q['name'])
            if d_:
                q['dauer'] = d_
    d = {'titel': titel_, 'dateiname': PREFIX + name, 'kurzbeschrieb': kurz,
         'schlagworte': schlag, 'themenbereich': 'Arithmetik · Potenzen',
         'fach': 'Schwerpunktfach', 'lerngebiet': '1 · Arithmetik/Algebra',
         'lektion': ['s1-2'], 'stufe': ['BM1'], 'datum': '2026-12-24',
         'theme': 'begreifbar-schlicht', 'latex': True, 'reihe': 'Potenzen und Wurzeln', 'folge': FOLGE[name],
         'nachlauf': 2.6, 'probe': True,
         '_probe': '%s des Leitprogramms potenzen-wurzeln; gehoert dorthin, nicht in die Clip-Bibliothek.' % art,
         'szenen': szenen}
    if fragen:
        d['fragen'] = fragen
    json.dump(d, open(R + 'clips/' + d['dateiname'] + '.json', 'w'), ensure_ascii=False, indent=1)
    print(d['dateiname'], len(szenen), 'Szenen', len(fragen or []), 'Fragen')


def MERKE(spr, notiz, g=50):
    """Schlussbild: jede Zeile ein eigenes Element mit genug Abstand — Brüche und gebrochene Exponenten brauchen Höhe,
    in einer mehrzeiligen Notiz stiessen sie aneinander (Sichtung 25.12.2026)."""
    zeilen = notiz.split('|')
    return sz('Merke', spr, titel('Zum Mitnehmen', 250, 76),
              *[n(z, 390 + 124 * i, 'blau', g, ein=round(1.2 + 0.5 * i, 1)) for i, z in enumerate(zeilen)])
W = geo(0, 0, 10)


def bogen(x0, x1, y=5.0, farbe=2, **kw):
    """Ein Schritt auf der Faktor-Leiter: Halbkreis von x0 nach x1 über der Leiter."""
    return dict(art='bogen', m=[round((x0 + x1) / 2, 3), y], r=round(abs(x1 - x0) / 2, 3), von=0, bis=180, farbe=farbe, dicke=4, **kw)


def leiter(marken, y=5.0, x0=0.5, x1=9.6):
    """Die Faktor-Leiter: eine Linie mit Marken [(x, Text unten, Text oben, kw)]. Gleicher Faktor = gleich langer
    Schritt (logarithmische Skala wie im Falt-Labor der Themenseite)."""
    fg = [S((x0, y), (x1, y), 5, dicke=4)]
    for m in marken:
        x, unten, oben = m[0], m[1], m[2]
        kw = m[3] if len(m) > 3 else {}
        fg.append(mit(S((x, y - 0.22), (x, y + 0.22), 5, dicke=4), **kw))
        if unten:
            fg.append(mit(T(x, y - 0.95, unten, 5, g=38), **kw))
        if oben:
            fg.append(mit(T(x, y + 1.75, oben, 2, g=34), **kw))
    return fg


# ════════════════════════════════════════════════ Kapitel 1 · Einführung
# (a³)² · b / (a⁴ · b⁻²) = a² b³ und 15⁴ : 5⁴ = 81 sind Aufgabe A2 der Themenseite; a² + a³ mit der Probe a = 2 steht
# dort im Kasten «Häufiger Fehler». Die Kacheln sind die des Leitprogramms GF 1.4 (ein Faktor = eine Kachel).
CLIP = 'potenzterme'
clip('potenzterme', 'Potenzterme: jede Basis für sich',
     'Die fünf Potenzgesetze im Überblick, negative Exponenten als Seitenwechsel am Bruchstrich, ein Term mit zwei '
     'Basen Schritt für Schritt, gleiche Exponenten — und warum es für Summen kein Potenzgesetz gibt.',
     ['Potenzgesetze', 'negativer Exponent', 'Potenzterm', 'gleicher Exponent'], [
         sz('Fünf Gesetze',
            'Fünf Potenzgesetze kennst du schon. Drei gelten bei gleicher Basis: Beim Multiplizieren werden die Exponenten '
            'addiert, beim Dividieren subtrahiert, beim Potenzieren multipliziert. Zwei gelten bei gleichem Exponenten: '
            'Dann werden die Basen multipliziert oder dividiert.',
            titel('Die fünf Potenzgesetze', 230, 70),
            f(r'a^{\fb{m}} \cdot a^{\fb{n}} = a^{\fb{m+n}}', 350, 50, ein='@addiert'),
            f(r'\dfrac{a^{\fb{m}}}{a^{\fb{n}}} = a^{\fb{m-n}}', 460, 50, ein='@Dividieren'),
            f(r'\left(a^{\fb{m}}\right)^{\fb{n}} = a^{\fb{m \cdot n}}', 590, 50, ein='@Potenzieren'),
            f(r'\fa{a}^n \cdot \fa{b}^n = (\fa{a \cdot b})^n', 720, 50, ein='@Basen'),
            f(r'\dfrac{\fa{a}^n}{\fa{b}^n} = \left(\fa{\dfrac{a}{b}}\right)^{n}', 830, 50, ein='@oder'),
            n('gleiche Basis:|Exponenten verrechnen', 440, 'orange', 42, ein='@gleicher') | dict(x=1000),
            n('gleicher Exponent:|Basen verrechnen', 740, 'blau', 42, ein='@gleichem') | dict(x=1000)),
         sz('Seitenwechsel',
            'Ein negativer Exponent steht für den Kehrwert. A hoch minus zwei ist eins durch a hoch zwei. Die beiden '
            'Faktoren wandern also unter den Bruchstrich, und der Exponent wird positiv. Umgekehrt wandert eine Potenz mit '
            'negativem Exponenten aus dem Nenner nach oben.',
            f(r'\fa{a}^{\fb{-2}} = \dfrac{1}{\fa{a}^{\fb{2}}}', 310, 56, ein='@steht+0.5'),
            f(r'\dfrac{1}{\fa{b}^{\fb{-3}}} = \fa{b}^{\fb{3}}', 480, 56, ein='@Umgekehrt+1.2'),
            f(r'\dfrac{a^{-2}}{b^{-3}} = \fc{\dfrac{b^{3}}{a^{2}}}', 680, 58, ein='@oben'),
            graf(W, [S((1.6, 5.0), (8.4, 5.0), 5, dicke=4),
                     mit(T(3.0, 6.0, 'a⁻²', 1, g=56), aus='@wandern-0.3'),
                     mit(T(3.0, 2.7, 'a²', 1, g=44), ein='@wandern+1.4'),
                     mit(T(6.45, 3.75, 'b⁻³', 2, g=56), aus='@Umgekehrt-0.3'),
                     mit(T(6.45, 7.0, 'b³', 2, g=44), ein='@Umgekehrt+1.4')]
                 + sum([kachel(2.05 + i, 5.5, 1, nach=(2.05 + i, 3.6), t0='@wandern', t1='@wandern+1.4', ein='@wandern') for i in range(2)], [])
                 + sum([kachel(5.0 + i, 3.6, 2, 'b', nach=(5.0 + i, 5.5), t0='@Umgekehrt', t1='@Umgekehrt+1.4', ein='@Umgekehrt') for i in range(3)], []),
                 ein=0.3),
            n('für @a, b \\neq 0@', 860, 'blau', 42, ein='@oben+1.2')),
         sz('Jede Basis für sich',
            'In einem Term mit mehreren Basen rechnest du jede Basis für sich. Zuerst die Klammer: a hoch drei, das Ganze '
            'hoch zwei, gibt a hoch sechs. Dann die Basis a: sechs minus vier gibt zwei. Dann die Basis b: eins minus '
            'minus zwei gibt drei. Das Ergebnis ist a hoch zwei mal b hoch drei.',
            f(r'\dfrac{\left(a^3\right)^2 \cdot b}{a^4 \cdot b^{-2}}', 310, 56, ein=0.4),
            f(r'= \dfrac{a^{6} \cdot b}{a^4 \cdot b^{-2}}', 480, 56, ein='@Ganze'),
            f(r'= \fa{a}^{\fb{6-4}}', 640, 56, ein='@Dann'),
            f(r'\cdot\; \fa{b}^{\fb{1-(-2)}}', 640, 56, ein='@Dann#2', x=LX + 290),
            f(r'= \fc{a^2 b^3}', 770, 58, ein='@Ergebnis'),
            n('Potenz einer Potenz', 310, 'orange', 40, ein='@Klammer') | dict(x=1000),
            n('Basis @a@: Exponenten subtrahieren', 560, 'orange', 40, ein='@Dann') | dict(x=1000),
            n('Basis @b@: @b = b^1@', 650, 'orange', 40, ein='@Dann#2') | dict(x=1000)),
         sz('Gleicher Exponent',
            'Sind die Exponenten gleich, fasst du die Basen zusammen. Fünfzehn hoch vier durch fünf hoch vier: Rechne nicht '
            'beide Potenzen aus. Teile zuerst die Basen, fünfzehn durch fünf gibt drei. Drei hoch vier ist einundachtzig.',
            f(r'\dfrac{\fa{15}^{4}}{\fa{5}^{4}}', 320, 58, ein=0.4),
            f(r'= \left(\dfrac{\fa{15}}{\fa{5}}\right)^{4}', 320, 58, ein='@Teile', x=LX + 170),
            f(r'= \fa{3}^{4}', 320, 58, ein='@gibt', x=LX + 480),
            f(r'= \fc{81}', 500, 60, ein='@ist'),
            n('@15^4 = 50\\,625@ und @5^4 = 625@|brauchst du gar nicht', 660, 'blau', 42, ein='@ist+1.6')),
         sz('Summen',
            'Achtung: Für Summen gibt es kein Potenzgesetz. A hoch zwei plus a hoch drei ist nicht a hoch fünf. Mach die '
            'Probe mit a gleich zwei: vier plus acht gibt zwölf, zwei hoch fünf wäre zweiunddreissig. Eine Summe von '
            'Potenzen kannst du höchstens ausklammern.',
            f(r'a^2 + a^3', 300, 58, ein=0.4),
            f(r'\fd{\neq a^5}', 300, 58, ein='@nicht', x=LX + 222),
            f(r'a = 2: \quad 2^2 + 2^3 = 4 + 8', 430, 52, ein='@Probe'),
            f(r'= 12', 430, 52, ein='@zwölf', x=LX + 628),
            f(r'2^5 = 32', 530, 52, ein='@wäre'),
            f(r'a^2 + a^3 = a^2 \cdot (1 + a)', 680, 54, ein='@ausklammern')),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-potenzterme'
clip('kontrolle-potenzterme', 'Potenzterme: Kontrollfragen',
     'Fünf Fragen: drei Potenzen mit gleicher Basis, ein Faktor vor der Potenz, ein Produkt in der Klammer, gleiche '
     'Exponenten und eine Summe gleicher Potenzen.',
     ['Potenzgesetze', 'negativer Exponent', 'Kontrollfragen'], [
         sz('Frage 1',
            'Gleiche Basis, also werden die Exponenten addiert: vier minus sieben plus fünf gibt zwei. Es bleibt x hoch zwei.',
            f(r'x^4 \cdot x^{-7} \cdot x^5 = x^{4 - 7 + 5}', 320, 58, ein=1.0),
            f(r'= \fc{x^2}', 430, 58, ein='@bleibt')),
         sz('Frage 2',
            'Der Exponent minus drei gehört nur zum x. Nur x hoch drei wandert in den Nenner, die Zwei bleibt oben.',
            f(r'2x^{-3} = 2 \cdot \dfrac{1}{x^3}', 330, 58, ein=1.0),
            f(r'= \fc{\dfrac{2}{x^3}}', 500, 58, ein='@wandert')),
         sz('Frage 3',
            'Der Exponent drei gilt für jeden Faktor in der Klammer: zwei hoch drei ist acht, a hoch minus drei, b hoch '
            'sechs. A hoch minus drei wandert in den Nenner.',
            f(r'\left(2a^{-1}b^2\right)^3 = 2^3 \cdot a^{-3} \cdot b^{6}', 320, 56, ein=1.0),
            f(r'= \fc{\dfrac{8b^6}{a^3}}', 470, 58, ein='@wandert')),
         sz('Frage 4',
            'Gleicher Exponent: Teile zuerst die Basen. Zwölf durch vier gibt drei, und drei hoch drei ist siebenundzwanzig.',
            f(r'\dfrac{12^3}{4^3} = \left(\dfrac{12}{4}\right)^3 = 3^3', 330, 56, ein=1.0),
            f(r'= \fc{27}', 490, 58, ein='@und')),
         sz('Frage 5',
            'Zwei gleiche Summanden: Das sind zwei mal x hoch drei. Die Exponenten bleiben stehen, gezählt werden die '
            'Summanden. X hoch sechs wäre x hoch drei mal x hoch drei.',
            f(r'x^3 + x^3 = \fc{2x^3}', 320, 58, ein=1.0),
            f(r'x^3 \cdot x^3 = x^6', 450, 54, ein='@wäre')),
         MERKE('Zum Mitnehmen: Rechne jede Basis für sich. Ein negativer Exponent lässt die Potenz die Seite des '
               'Bruchstrichs wechseln. Bei gleichem Exponenten fasst du die Basen zusammen. Und für Summen gibt es kein '
               'Potenzgesetz.',
               '@a^{-n} = \\dfrac{1}{a^n}@ @(a \\neq 0)@|@\\dfrac{a^{-2}}{b^{-3}} = \\dfrac{b^3}{a^2}@|@a^n \\cdot b^n = (a \\cdot b)^n@|@a^2 + a^3 \\neq a^5@'),
     ], [
         wahl('Frage 1', 'x⁴ · x⁻⁷ · x⁵ als eine Potenz?',
              ['x²', 'x⁻¹⁴⁰', 'x¹⁶'], 0,
              {0: 'Ja.',
               1: 'Multipliziert werden Exponenten nur bei der Potenz einer Potenz. Hier stehen drei Potenzen mit gleicher Basis nebeneinander.',
               2: 'Achte auf das Vorzeichen des mittleren Exponenten.'},
              sprich='x hoch vier mal x hoch minus sieben mal x hoch fünf, als eine Potenz?'),
         wahl('Frage 2', '2x⁻³ ohne negativen Exponenten?',
              ['2/x³', '1/(2x³)', '−2x³'], 0,
              {0: 'Ja.',
               1: 'Wozu gehört der Exponent −3: zur 2, zum x oder zu beiden?',
               2: 'Ein negativer Exponent macht den Term nicht negativ. Er steht für den Kehrwert.'},
              sprich='Zwei x hoch minus drei, ohne negativen Exponenten?',
              rueck_sprich={1: 'Wozu gehört der Exponent minus drei: zur Zwei, zum x oder zu beiden?'}),
         wahl('Frage 3', '(2a⁻¹b²)³ vereinfacht?',
              ['8b⁶/a³', '2b⁶/a³', '8b⁵/a²'], 0,
              {0: 'Ja.',
               1: 'Der Exponent 3 gilt für jeden Faktor in der Klammer, auch für die 2.',
               2: 'Potenz einer Potenz: Was geschieht mit den Exponenten −1 und 2, wenn die Klammer hoch 3 genommen wird?'},
              sprich='Klammer zwei mal a hoch minus eins mal b hoch zwei, das Ganze hoch drei, vereinfacht?',
              rueck_sprich={1: 'Der Exponent drei gilt für jeden Faktor in der Klammer, auch für die Zwei.',
                            2: 'Potenz einer Potenz: Was geschieht mit den Exponenten minus eins und zwei, wenn die Klammer hoch drei genommen wird?'}),
         wahl('Frage 4', 'Wie gross ist 12³ : 4³?',
              ['27', '3', '9'], 0,
              {0: 'Ja.',
               1: 'Das ist erst der Quotient der Basen. Der Exponent 3 gehört noch dazu.',
               2: '3³ heisst 3 · 3 · 3, nicht 3 · 3.'},
              sprich='Wie gross ist zwölf hoch drei durch vier hoch drei?',
              rueck_sprich={1: 'Das ist erst der Quotient der Basen. Der Exponent drei gehört noch dazu.',
                            2: 'Drei hoch drei heisst drei mal drei mal drei, nicht drei mal drei.'}),
         wahl('Frage 5', 'Und x³ + x³ ergibt …',
              ['2x³', 'x⁶', 'x⁹'], 0,
              {0: 'Ja.',
               1: 'x⁶ wäre x³ · x³. Hier steht ein Plus: Zähl die gleichen Summanden.',
               2: 'Für Summen gibt es kein Potenzgesetz. Zähl die gleichen Summanden.'},
              sprich='Und x hoch drei plus x hoch drei ergibt?',
              rueck_sprich={1: 'x hoch sechs wäre x hoch drei mal x hoch drei. Hier steht ein Plus: Zähl die gleichen Summanden.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 2 · Einführung
# Faktor-Leiter für 64: 1 bei x = 1, 64 bei x = 9, je Verdopplung 8/6 (python3: 1 + log2(v) · 8/6).
CLIP = 'nte-wurzel'
P64 = {1: 1.0, 2: 2.333, 4: 3.667, 8: 5.0, 16: 6.333, 32: 7.667, 64: 9.0}
clip('nte-wurzel', 'n-te Wurzel: gleiche Faktoren gesucht',
     'Die dritte Wurzel aus 64 als drei gleiche Schritte auf der Faktor-Leiter, die Definition der n-ten Wurzel und '
     'warum sie als Potenz den Exponenten 1/n trägt.',
     ['n-te Wurzel', 'Wurzelexponent', 'Radikand', 'rationaler Exponent'], [
         sz('Drei gleiche Faktoren',
            'Welche Zahl ergibt vierundsechzig, wenn sie dreimal als Faktor steht? Auf dieser Leiter ist jeder gleiche '
            'Faktor ein gleich langer Schritt. Drei gleiche Schritte führen von eins zu vierundsechzig: mal vier, mal vier, '
            'mal vier. Die gesuchte Zahl ist vier. Sie heisst dritte Wurzel aus vierundsechzig.',
            f(r'\fa{x} \cdot \fa{x} \cdot \fa{x} = \fc{64}', 300, 58, ein=0.4),
            f(r'\fa{4} \cdot \fa{4} \cdot \fa{4} = \fc{64}', 420, 58, ein='@gesuchte'),
            f(r'\sqrt[\fb{3}]{\fc{64}} = \fa{4}', 570, 62, ein='@dritte'),
            graf(W, leiter([(P64[1], '1', ''), (P64[64], '64', ''),
                            (P64[4], '4', '', dict(ein='@mal+0.5')), (P64[16], '16', '', dict(ein='@mal#2+0.5'))])
                 + [mit(bogen(P64[1], P64[4]), ein='@mal'), mit(bogen(P64[4], P64[16]), ein='@mal#2'),
                    mit(bogen(P64[16], P64[64]), ein='@mal#3'),
                    mit(T(2.333, 6.75, '· 4', 2, g=34), ein='@mal'), mit(T(5.0, 6.75, '· 4', 2, g=34), ein='@mal#2'),
                    mit(T(7.667, 6.75, '· 4', 2, g=34), ein='@mal#3'),
                    K((P64[1], 5.0), 0.17, 1, 1, bewegung=[['@mal', {}], ['@mal+0.5', {'m': [P64[4], 5.0]}],
                                                           ['@mal#2', {'m': [P64[4], 5.0]}], ['@mal#2+0.5', {'m': [P64[16], 5.0]}],
                                                           ['@mal#3', {'m': [P64[16], 5.0]}], ['@mal#3+0.5', {'m': [P64[64], 5.0]}]])],
                 ein=0.3)),
         sz('Definition',
            'Allgemein: Die n-te Wurzel aus a ist die nichtnegative Zahl, deren n-te Potenz a ergibt. Die Zahl n heisst '
            'Wurzelexponent, a ist der Radikand. Die vierte Wurzel aus einundachtzig ist drei, denn drei hoch vier ist '
            'einundachtzig. Nicht jede Wurzel geht auf: Die dritte Wurzel aus zehn liegt zwischen zwei und drei, denn zwei hoch '
            'drei ist acht und drei hoch drei ist siebenundzwanzig.',
            f(r'\sqrt[\fb{n}]{a} = b \quad \Longleftrightarrow \quad b^{\fb{n}} = a', 290, 56, ein='@Wurzel'),
            n('für @a \\geq 0@, @b \\geq 0@ und @n = 2, 3, 4, \\ldots@', 390, 'blau', 44, ein='@Potenz'),
            n('@n@: Wurzelexponent, @a@: Radikand', 470, 'orange', 44, ein='@Zahl#2'),
            f(r'\sqrt[\fb{4}]{81} = \fc{3}, \ \text{denn } 3^{\fb{4}} = 81', 590, 56, ein='@vierte'),
            f(r'2 \;\lt\; \sqrt[\fb{3}]{10} \;\lt\; 3', 720, 54, ein='@liegt'),
            f(r'2^{\fb{3}} = 8 \;\lt\; 10 \;\lt\; 27 = 3^{\fb{3}}', 830, 52, ein='@denn#2')),
         sz('Halber Exponent',
            'Lässt sich eine Wurzel als Potenz schreiben? Was soll a hoch ein Halb bedeuten? Quadriere: Soll das dritte '
            'Potenzgesetz auch hier gelten, dann werden die Exponenten multipliziert, ein Halb mal zwei gibt eins, und es '
            'kommt a heraus. Darum legt man fest: A hoch ein Halb ist die nichtnegative Zahl, deren Quadrat a ergibt, also '
            'die Quadratwurzel.',
            f(r'a^{\fb{\frac{1}{2}}} = \;?', 300, 58, ein=0.4),
            f(r'\left(a^{\fb{\frac{1}{2}}}\right)^{\fb{2}}', 440, 58, ein='@Quadriere'),
            f(r'= a^{\fb{\frac{1}{2} \cdot 2}} = a^{\fb{1}} = a', 440, 58, ein='@multipliziert', x=LX + 210),
            f(r'a^{\fb{\frac{1}{2}}} = \fc{\sqrt{a}}', 620, 62, ein='@fest'),
            n('Festlegung, für @a \\gt 0@', 760, 'blau', 46, ein='@fest+1.5')),
         sz('Stammbruch',
            'Genauso mit jedem n: A hoch ein Drittel, hoch drei genommen, gibt a. Also ist a hoch ein Drittel die dritte '
            'Wurzel. Der Nenner des Exponenten ist der Wurzelexponent. Das gilt für positive Basen.',
            f(r'\left(a^{\fb{\frac{1}{3}}}\right)^{\fb{3}}', 300, 58, ein=0.4),
            f(r'= a^{\fb{1}} = a', 300, 58, ein='@genommen', x=LX + 210),
            f(r'a^{\fb{\frac{1}{3}}} = \sqrt[\fb{3}]{a}', 450, 58, ein='@Also'),
            f(r'a^{\fb{\frac{1}{n}}} = \sqrt[\fb{n}]{a}', 630, 64, ein='@Exponenten'),
            n('für @a \\gt 0@', 760, 'blau', 46, ein='@gilt')),
         sz('Auf der Leiter',
            'Auf der Leiter siehst du es: Der ganze Weg von eins bis vierundsechzig gehört zum Exponenten eins. Der halbe '
            'Weg endet bei acht, das ist vierundsechzig hoch ein Halb. Ein Drittel des Wegs endet bei vier, das ist '
            'vierundsechzig hoch ein Drittel.',
            f(r'64^{\fb{1}} = 64', 300, 56, ein='@ganze'),
            f(r'64^{\fb{\frac{1}{2}}} = \sqrt{64} = \fc{8}', 440, 56, ein='@endet'),
            f(r'64^{\fb{\frac{1}{3}}} = \sqrt[3]{64} = \fc{4}', 600, 56, ein='@endet#2'),
            graf(W, leiter([(P64[1], '1', '0'), (P64[64], '64', '1'),
                            (P64[8], '8', '1/2', dict(ein='@endet')), (P64[4], '4', '1/3', dict(ein='@endet#2'))])
                 + [T(5.0, 8.2, 'Exponent', 2, g=34), T(5.0, 2.9, 'Wert', 5, g=34),
                    K((P64[64], 5.0), 0.17, 1, 1, bewegung=[['@halbe', {}], ['@endet', {'m': [P64[8], 5.0]}],
                                                            ['@Drittel', {'m': [P64[8], 5.0]}], ['@endet#2', {'m': [P64[4], 5.0]}]])],
                 ein=0.3)),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-nte-wurzel'
clip('kontrolle-nte-wurzel', 'n-te Wurzel: Kontrollfragen',
     'Fünf Fragen: dritte und vierte Wurzel, eine Potenz mit dem Exponenten 1/3, Wurzel als Potenz schreiben und eine '
     'dritte Wurzel zwischen zwei ganzen Zahlen.',
     ['n-te Wurzel', 'rationaler Exponent', 'Kontrollfragen'], [
         sz('Frage 1',
            'Drei mal drei mal drei gibt siebenundzwanzig. Die dritte Wurzel ist darum drei. Teilen durch drei wäre falsch: '
            'Gesucht ist ein Faktor, der dreimal dasteht.',
            f(r'\sqrt[3]{27} = \fc{3}, \ \text{denn } 3^3 = 27', 320, 58, ein=1.0)),
         sz('Frage 2',
            'Zwei hoch vier ist sechzehn, also ist die vierte Wurzel zwei. Die Vier wäre die Quadratwurzel.',
            f(r'\sqrt[4]{16} = \fc{2}, \ \text{denn } 2^4 = 16', 320, 58, ein=1.0),
            f(r'\sqrt{16} = 4', 450, 54, ein='@wäre')),
         sz('Frage 3',
            'Der Exponent ein Drittel steht für die dritte Wurzel. Fünf hoch drei ist hundertfünfundzwanzig, also ist das '
            'Ergebnis fünf.',
            geg(r'125^{\frac{1}{3}}'), fo(r'= \sqrt[3]{125}', 320, 58, 156),
            f(r'= \fc{5}', 440, 58, ein='@Ergebnis')),
         sz('Frage 4',
            'Der Wurzelexponent wandert in den Nenner des Exponenten: a hoch ein Fünftel. Probe: Hoch fünf genommen gibt es '
            'a hoch eins.',
            f(r'\sqrt[5]{a} = \fc{a^{\frac{1}{5}}}', 320, 60, ein=1.0),
            f(r'\left(a^{\frac{1}{5}}\right)^5 = a^1 = a', 480, 54, ein='@Probe')),
         sz('Frage 5',
            'Such die benachbarten dritten Potenzen: drei hoch drei ist siebenundzwanzig, vier hoch drei ist vierundsechzig. '
            'Fünfzig liegt dazwischen, die dritte Wurzel also zwischen drei und vier.',
            f(r'3^3 = 27 \;\lt\; 50 \;\lt\; 64 = 4^3', 320, 56, ein=1.0),
            f(r'\fc{3 \;\lt\; \sqrt[3]{50} \;\lt\; 4}', 450, 58, ein='@dazwischen')),
         MERKE('Zum Mitnehmen: Die n-te Wurzel aus a ist die nichtnegative Zahl, deren n-te Potenz a ergibt. Als Potenz '
               'geschrieben ist sie a hoch eins durch n, für positive a.',
               '@\\sqrt[n]{a} = b@ heisst @b^n = a@ @(a, b \\geq 0)@|@a^{\\frac{1}{n}} = \\sqrt[n]{a}@ @(a \\gt 0)@|@\\sqrt[3]{64} = 4@, denn @4^3 = 64@'),
     ], [
         wahl('Frage 1', 'Wie gross ist ³√27?',
              ['3', '9', '13.5'], 0,
              {0: 'Ja.',
               1: 'Das ist 27 : 3. Gesucht ist die Zahl, die dreimal als Faktor 27 ergibt.',
               2: 'Das ist die Hälfte. Gesucht ist die Zahl, die dreimal als Faktor 27 ergibt.'},
              sprich='Wie gross ist die dritte Wurzel aus siebenundzwanzig?',
              rueck_sprich={1: 'Das ist siebenundzwanzig durch drei. Gesucht ist die Zahl, die dreimal als Faktor siebenundzwanzig ergibt.',
                            2: 'Das ist die Hälfte. Gesucht ist die Zahl, die dreimal als Faktor siebenundzwanzig ergibt.'}),
         wahl('Frage 2', 'Die vierte Wurzel aus 16 ist …',
              ['2', '4', '8'], 0,
              {0: 'Ja.',
               1: 'Mach die Probe mit der vierten Potenz: 4 · 4 · 4 · 4.',
               2: 'Das ist die Hälfte. Mach die Probe mit der vierten Potenz.'},
              sprich='Die vierte Wurzel aus sechzehn ist?',
              rueck_sprich={1: 'Mach die Probe mit der vierten Potenz: vier mal vier mal vier mal vier.'}),
         wahl('Frage 3', 'Welchen Wert hat diese Potenz?',
              ['5', 'rund 41.7', '25'], 0,
              {0: 'Ja.',
               1: 'Das ist 125 : 3. Der Exponent 1/3 ist kein Faktor.',
               2: 'Mach die Probe: 25 · 25 · 25 ist viel grösser als 125.'},
              sprich='Hundertfünfundzwanzig hoch ein Drittel ist gleich?',
              rueck_sprich={1: 'Das ist hundertfünfundzwanzig durch drei. Der Exponent ein Drittel ist kein Faktor.',
                            2: 'Mach die Probe: Fünfundzwanzig mal fünfundzwanzig mal fünfundzwanzig ist viel grösser als hundertfünfundzwanzig.'},
              alt='125 hoch 1/3 ist gleich …'),
         wahl('Frage 4', 'Die fünfte Wurzel aus a ist a hoch …',
              ['1/5', '5', '−5'], 0,
              {0: 'Ja.',
               1: 'Die fünfte Potenz macht die fünfte Wurzel rückgängig. Sie ist nicht die Wurzel.',
               2: 'Ein negativer Exponent steht für den Kehrwert, nicht für die Wurzel.'},
              sprich='Welche Potenz ist die fünfte Wurzel aus a?',
              alt='Welche Potenz ist die fünfte Wurzel aus a?'),
         wahl('Frage 5', 'Zwischen welchen ganzen Zahlen liegt ³√50?',
              ['3 und 4', '7 und 8', '16 und 17'], 0,
              {0: 'Ja.',
               1: 'Das wäre die Quadratwurzel. Gefragt ist die dritte Wurzel.',
               2: 'Das ist rund 50 : 3. Such dritte Potenzen.'},
              sprich='Zwischen welchen ganzen Zahlen liegt die dritte Wurzel aus fünfzig?',
              rueck_sprich={1: 'Das wäre die Quadratwurzel. Gefragt ist die dritte Wurzel.',
                            2: 'Das ist rund fünfzig durch drei. Such dritte Potenzen.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 3 · Einführung
# 8^(2/3) = 4 und 16^(−1/2) = 0.25 sind Beispiel 2 der Themenseite; 16^0.75 = 8 steht in ihrer Exponenten-Treppe.
# Leiter für 8: 1 bei x = 1, 8 bei x = 9, je Verdopplung 8/3.
CLIP = 'rationale-exponenten'
P8 = {1: 1.0, 2: 3.667, 4: 6.333, 8: 9.0}
clip('rationale-exponenten', 'Rationale Exponenten: Wurzel und Potenz in einem',
     'Was 8 hoch 2/3 bedeutet — der Nenner ist der Wurzelexponent, der Zähler die Potenz —, negative gebrochene '
     'Exponenten, der Wechsel zwischen Wurzel- und Potenzschreibweise und Dezimalzahlen als Exponenten.',
     ['rationaler Exponent', 'n-te Wurzel', 'Potenz', 'Kehrwert'], [
         sz('Zwei Drittel',
            'Acht hoch zwei Drittel: Was bedeutet das? Zwei Drittel ist zwei mal ein Drittel. Also zuerst acht hoch ein '
            'Drittel, das ist die dritte Wurzel aus acht, also zwei. Dann hoch zwei: Das Ergebnis ist vier.',
            f(r'\fa{8}^{\fb{\frac{2}{3}}}', 300, 62, ein=0.4),
            f(r'= \left(\fa{8}^{\fb{\frac{1}{3}}}\right)^{\fb{2}}', 430, 58, ein='@zuerst'),
            f(r'= \left(\sqrt[\fb{3}]{\fa{8}}\right)^{\fb{2}} = 2^{\fb{2}}', 580, 58, ein='@Wurzel'),
            f(r'= \fc{4}', 720, 62, ein='@Ergebnis'),
            graf(W, leiter([(P8[1], '1', '0'), (P8[8], '8', '1'),
                            (P8[2], '2', '1/3', dict(ein='@zuerst+0.6')), (P8[4], '4', '2/3', dict(ein='@Dann+0.6'))])
                 + [T(5.0, 8.2, 'Exponent', 2, g=34), T(5.0, 2.9, 'Wert', 5, g=34),
                    mit(bogen(P8[1], P8[2]), ein='@zuerst'), mit(bogen(P8[2], P8[4]), ein='@Dann'),
                    K((P8[1], 5.0), 0.17, 1, 1, bewegung=[['@zuerst', {}], ['@zuerst+0.6', {'m': [P8[2], 5.0]}],
                                                          ['@Dann', {'m': [P8[2], 5.0]}], ['@Dann+0.6', {'m': [P8[4], 5.0]}]])],
                 ein=0.3)),
         sz('Nenner und Zähler',
            'Der Nenner des Exponenten ist der Wurzelexponent, der Zähler ist die Potenz. Die Reihenfolge darfst du '
            'wählen: zuerst die Wurzel, dann die Potenz, oder umgekehrt. Zuerst die Wurzel ist meist leichter, weil die '
            'Zahlen klein bleiben.',
            f(r'a^{\fb{\frac{m}{n}}} = \left(\sqrt[\fb{n}]{a}\right)^{\fb{m}} = \sqrt[\fb{n}]{a^{\fb{m}}}', 310, 58, ein='@Nenner'),
            n('für @a \\gt 0@', 430, 'blau', 44, ein='@Zähler'),
            f(r'8^{\frac{2}{3}} = \left(\sqrt[3]{8}\right)^2 = 2^2 = \fc{4}', 570, 52, ein='@zuerst'),
            f(r'8^{\frac{2}{3}} = \sqrt[3]{8^2} = \sqrt[3]{64} = \fc{4}', 700, 52, ein='@umgekehrt'),
            n('zuerst die Wurzel: kleine Zahlen', 820, 'blau', 42, ein='@leichter')),
         sz('Negativ',
            'Ein negativer Exponent steht auch hier für den Kehrwert. Sechzehn hoch minus ein Halb ist eins durch sechzehn '
            'hoch ein Halb, also eins durch vier. Das Minus bildet den Kehrwert, es macht die Zahl nicht negativ.',
            f(r'16^{\fb{-\frac{1}{2}}}', 310, 60, ein=0.4),
            f(r'= \dfrac{1}{16^{\fb{\frac{1}{2}}}}', 310, 60, ein='@durch', x=LX + 190),
            f(r'= \dfrac{1}{\sqrt{16}} = \fc{\dfrac{1}{4}} = 0.25', 500, 58, ein='@also'),
            f(r'\fd{16^{-\frac{1}{2}} \neq -4}', 690, 56, ein='@nicht')),
         sz('Schreibweise wechseln',
            'So wechselst du die Schreibweise. Die vierte Wurzel aus x hoch drei ist x hoch drei Viertel. Und eins durch '
            'die Wurzel aus x ist x hoch minus ein Halb.',
            f(r'\sqrt[\fb{4}]{x^{\fb{3}}}', 330, 62, ein=0.4),
            f(r'= x^{\fb{\frac{3}{4}}}', 330, 62, ein='@vierte+1.6', x=LX + 152),
            f(r'\dfrac{1}{\sqrt{x}} = \dfrac{1}{x^{\fb{\frac{1}{2}}}} = x^{\fb{-\frac{1}{2}}}', 540, 60, ein='@Und'),
            n('Wurzelexponent → Nenner|Potenz → Zähler|Kehrwert → Minus', 700, 'blau', 42, ein='@Und+3.0'),
            n('für @x \\gt 0@', 880, 'blau', 42, ein='@Und+3.6')),
         sz('Dezimal',
            'Der Exponent darf auch eine Dezimalzahl sein. Null Komma sieben fünf ist drei Viertel. Sechzehn hoch null Komma '
            'sieben fünf ist darum die vierte Wurzel aus sechzehn, hoch drei: zwei hoch drei, also acht.',
            f(r'16^{\fb{0.75}} = 16^{\fb{\frac{3}{4}}}', 320, 58, ein='@Dezimalzahl'),
            f(r'= \left(\sqrt[4]{16}\right)^3 = 2^3', 460, 58, ein='@darum'),
            f(r'= \fc{8}', 590, 62, ein='@also')),
         jetzt_du('animation'),
     ])

CLIP = 'kontrolle-rationale-exponenten'
clip('kontrolle-rationale-exponenten', 'Rationale Exponenten: Kontrollfragen',
     'Fünf Fragen: eine Potenz mit dem Exponenten 3/2, ein negativer gebrochener Exponent, Wurzel als Potenz schreiben, '
     'eine Tausenderpotenz und ein Dezimalexponent.',
     ['rationaler Exponent', 'Wurzel', 'Kontrollfragen'], [
         sz('Frage 1',
            'Der Nenner zwei heisst Quadratwurzel: Wurzel aus vier ist zwei. Der Zähler drei heisst hoch drei: Zwei hoch '
            'drei gibt acht.',
            geg(r'4^{\frac{3}{2}}'), fo(r'= \left(\sqrt{4}\right)^3 = 2^3', 320, 58, 100),
            f(r'= \fc{8}', 450, 58, ein='@gibt')),
         sz('Frage 2',
            'Das Minus steht für den Kehrwert, der Nenner zwei für die Quadratwurzel: eins durch Wurzel aus fünfundzwanzig, '
            'also ein Fünftel.',
            geg(r'25^{-\frac{1}{2}}', 330), fo(r'= \dfrac{1}{\sqrt{25}}', 330, 58, 160),
            f(r'= \fc{\dfrac{1}{5}}', 500, 58, ein='@also')),
         sz('Frage 3',
            'Der Wurzelexponent fünf kommt in den Nenner, die Potenz zwei in den Zähler: x hoch zwei Fünftel.',
            f(r'\sqrt[\fb{5}]{x^{\fb{2}}} = \fc{x^{\frac{2}{5}}}', 330, 62, ein=1.0)),
         sz('Frage 4',
            'Zuerst die dritte Wurzel aus tausend, das ist zehn. Dann hoch zwei: hundert.',
            geg(r'1000^{\frac{2}{3}}', 320, 56), fo(r'= \left(\sqrt[3]{1000}\right)^2 = 10^2', 320, 56, 182),
            f(r'= \fc{100}', 450, 58, ein='@hoch')),
         sz('Frage 5',
            'Null Komma sieben fünf ist drei Viertel. Die vierte Wurzel aus einundachtzig ist drei, und drei hoch drei gibt '
            'siebenundzwanzig.',
            f(r'81^{0.75} = 81^{\frac{3}{4}} = \left(\sqrt[4]{81}\right)^3 = 3^3', 320, 54, ein=1.0),
            f(r'= \fc{27}', 450, 58, ein='@und')),
         MERKE('Zum Mitnehmen: Bei a hoch m durch n ist der Nenner der Wurzelexponent und der Zähler die Potenz. Ein Minus '
               'im Exponenten steht für den Kehrwert. All das gilt für positive Basen.',
               '@a^{\\frac{m}{n}} = \\left(\\sqrt[n]{a}\\right)^m = \\sqrt[n]{a^m}@ @(a \\gt 0)@|@a^{-\\frac{m}{n}} = \\dfrac{1}{a^{\\frac{m}{n}}}@|zuerst die Wurzel, dann die Potenz'),
     ], [
         wahl('Frage 1', 'Welchen Wert hat diese Potenz?',
              ['8', '6', '64'], 0,
              {0: 'Ja.',
               1: 'Das ist 4 mal 3/2. Der Exponent ist kein Faktor.',
               2: 'Das ist 4 hoch 3. Was sagt der Nenner 2 im Exponenten?'},
              sprich='Vier hoch drei Halbe ist gleich?',
              rueck_sprich={1: 'Das ist vier mal drei Halbe. Der Exponent ist kein Faktor.',
                            2: 'Das ist vier hoch drei. Was sagt der Nenner zwei im Exponenten?'},
              alt='4 hoch 3/2 ist gleich …'),
         wahl('Frage 2', 'Wie gross ist diese Potenz?',
              ['1/5', '−5', '−12.5'], 0,
              {0: 'Ja.',
               1: 'Ein negativer Exponent macht die Zahl nicht negativ. Wofür steht das Minus im Exponenten?',
               2: 'Der Exponent ist kein Faktor. Wofür stehen das Minus und der Nenner 2?'},
              sprich='Wie gross ist fünfundzwanzig hoch minus ein Halb?',
              rueck_sprich={2: 'Der Exponent ist kein Faktor. Wofür stehen das Minus und der Nenner zwei?'},
              alt='Wie gross ist 25 hoch −1/2?'),
         wahl('Frage 3', 'Die fünfte Wurzel aus x² ist x hoch …',
              ['2/5', '5/2', '10'], 0,
              {0: 'Ja.',
               1: 'Zähler und Nenner sind vertauscht. Wohin gehört der Wurzelexponent?',
               2: 'Multipliziert werden Exponenten bei der Potenz einer Potenz. Eine Wurzel ist ein Exponent mit Nenner.'},
              sprich='Die fünfte Wurzel aus x Quadrat als Potenz?',
              alt='Die fünfte Wurzel aus x² als Potenz?'),
         wahl('Frage 4', 'Diese Potenz ergibt …',
              ['100', '10', '1 000 000'], 0,
              {0: 'Ja.',
               1: 'Das ist erst die dritte Wurzel. Der Zähler 2 fehlt noch.',
               2: 'Das ist erst das Quadrat. Der Nenner 3 fehlt noch.'},
              sprich='Tausend hoch zwei Drittel ergibt?',
              rueck_sprich={1: 'Das ist erst die dritte Wurzel. Der Zähler zwei fehlt noch.',
                            2: 'Das ist erst das Quadrat. Der Nenner drei fehlt noch.'},
              alt='1000 hoch 2/3 ergibt …'),
         wahl('Frage 5', 'Berechne 81 hoch 0.75.',
              ['27', '60.75', '9'], 0,
              {0: 'Ja.',
               1: 'Das ist 81 mal 0.75. Schreib den Exponenten als Bruch.',
               2: 'Das ist 81 hoch 0.5. Schreib 0.75 als Bruch.'},
              sprich='Berechne einundachtzig hoch null Komma sieben fünf.',
              rueck_sprich={1: 'Das ist einundachtzig mal null Komma sieben fünf. Schreib den Exponenten als Bruch.',
                            2: 'Das ist einundachtzig hoch null Komma fünf. Schreib null Komma sieben fünf als Bruch.'}),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 4 · Einführung
# √x · ⁴√x = x^(3/4) ist Aufgabe A2 der Themenseite. Gegenbeispiel zur negativen Basis: 1/3 = 2/6, aber
# ³√(−8) = −2 und ⁶√((−8)²) = ⁶√64 = 2.
CLIP = 'wurzelterme'
clip('wurzelterme', 'Wurzelterme: mit Potenzgesetzen rechnen',
     'Wurzeln als Potenzen schreiben und mit den Potenzgesetzen verrechnen: Produkt, Wurzel aus einer Wurzel, Quotient, '
     'gleiche Exponenten — und warum gebrochene Exponenten eine positive Basis brauchen.',
     ['rationaler Exponent', 'Potenzgesetze', 'Wurzelgesetze', 'Wurzelterm'], [
         sz('Eine Sprache',
            'Wurzeln mit verschiedenen Wurzelexponenten lassen sich nicht direkt verrechnen. Schreib sie darum als Potenzen: '
            'Wurzel aus x ist x hoch ein Halb, die vierte Wurzel aus x ist x hoch ein Viertel. Jetzt gilt das erste '
            'Potenzgesetz: Die Exponenten werden addiert. Ein Halb plus ein Viertel gibt drei Viertel.',
            f(r'\sqrt{x} \cdot \sqrt[4]{x}', 300, 58, ein=0.4),
            f(r'= x^{\fb{\frac{1}{2}}} \cdot x^{\fb{\frac{1}{4}}}', 420, 58, ein='@Potenzen'),
            f(r'= x^{\fb{\frac{1}{2} + \frac{1}{4}}}', 550, 58, ein='@addiert'),
            f(r'= \fc{x^{\frac{3}{4}}} = \sqrt[4]{x^3}', 690, 58, ein='@gibt'),
            n('@\\frac{1}{2} + \\frac{1}{4} = \\frac{2}{4} + \\frac{1}{4}@', 560, 'orange', 42, ein='@plus') | dict(x=1000)),
         sz('Wurzel aus Wurzel',
            'Eine Wurzel aus einer Wurzel ist eine Potenz einer Potenz. Die Quadratwurzel aus der dritten Wurzel aus a: Die '
            'Exponenten werden multipliziert, ein Drittel mal ein Halb gibt ein Sechstel. Das ist die sechste Wurzel.',
            f(r'\sqrt{\sqrt[3]{a}}', 320, 58, ein=0.4),
            f(r'= \left(a^{\fb{\frac{1}{3}}}\right)^{\fb{\frac{1}{2}}}', 320, 58, ein='@Quadratwurzel+1.5', x=LX + 170),
            f(r'= a^{\fb{\frac{1}{3} \cdot \frac{1}{2}}} = a^{\fb{\frac{1}{6}}}', 480, 58, ein='@multipliziert'),
            f(r'= \fc{\sqrt[6]{a}}', 630, 60, ein='@Das')),
         sz('Dividieren',
            'Beim Dividieren werden die Exponenten subtrahiert. X hoch zwei durch die dritte Wurzel aus x: zwei minus ein '
            'Drittel gibt fünf Drittel.',
            f(r'\dfrac{x^2}{\sqrt[3]{x}} = \dfrac{x^{\fb{2}}}{x^{\fb{\frac{1}{3}}}}', 330, 58, ein=0.6),
            f(r'= x^{\fb{2 - \frac{1}{3}}}', 520, 58, ein='@minus'),
            f(r'= \fc{x^{\frac{5}{3}}}', 660, 60, ein='@gibt'),
            n('@2 = \\frac{6}{3}@', 530, 'orange', 42, ein='@minus') | dict(x=1000)),
         sz('Gleicher Exponent',
            'Auch die Gesetze für gleiche Exponenten gelten weiter. Dritte Wurzel aus drei mal dritte Wurzel aus neun: Beide '
            'haben den Exponenten ein Drittel. Also darfst du die Basen multiplizieren: siebenundzwanzig hoch ein Drittel, '
            'das ist drei. Die Wurzelgesetze sind Potenzgesetze.',
            f(r'\sqrt[3]{\fa{3}} \cdot \sqrt[3]{\fa{9}}', 300, 58, ein=0.4),
            f(r'= \fa{3}^{\frac{1}{3}} \cdot \fa{9}^{\frac{1}{3}}', 420, 58, ein='@Beide'),
            f(r'= (\fa{3 \cdot 9})^{\frac{1}{3}} = \fa{27}^{\frac{1}{3}}', 550, 58, ein='@Basen'),
            f(r'= \fc{3}', 670, 60, ein='@das'),
            f(r'\sqrt[n]{a} \cdot \sqrt[n]{b} = \sqrt[n]{a \cdot b}', 820, 50, ein='@Wurzelgesetze')),
         sz('Nur positive Basen',
            'Warum nur positive Basen? Ein Drittel und zwei Sechstel sind derselbe Exponent. Mit der Basis minus acht käme '
            'aber Verschiedenes heraus: Die dritte Wurzel wäre minus zwei, die sechste Wurzel aus minus acht im Quadrat ist '
            'plus zwei. Darum sind gebrochene Exponenten nur für positive Basen erklärt.',
            f(r'\tfrac{1}{3} = \tfrac{2}{6}', 290, 56, ein='@Basen+0.5'),
            f(r'\fd{(-8)^{\frac{1}{3}}} \ \text{wäre} \ \sqrt[3]{-8} = -2', 430, 52, ein='@dritte#2'),
            f(r'\fd{(-8)^{\frac{2}{6}}} \ \text{wäre} \ \sqrt[6]{(-8)^2} = \sqrt[6]{64} = 2', 570, 52, ein='@sechste#2'),
            n('@a^{\\frac{m}{n}}@ nur für @a \\gt 0@', 720, 'blau', 48, ein='@Darum')),
         jetzt_du('umformer'),
     ])

CLIP = 'kontrolle-wurzelterme'
clip('kontrolle-wurzelterme', 'Wurzelterme: Kontrollfragen',
     'Fünf Fragen: Exponenten mit verschiedenen Nennern addieren, Potenz einer Potenz, Wurzel aus einer Wurzel, eine '
     'negative Basis und zwei dritte Wurzeln.',
     ['rationaler Exponent', 'Potenzgesetze', 'Kontrollfragen'], [
         sz('Frage 1',
            'Gleiche Basis, also werden die Exponenten addiert. Ein Halb plus ein Drittel: Mach die Brüche gleichnamig, '
            'drei Sechstel plus zwei Sechstel gibt fünf Sechstel.',
            geg(r'x^{\frac{1}{2}} \cdot x^{\frac{1}{3}}'), fo(r'= x^{\frac{1}{2} + \frac{1}{3}}', 320, 58, 220),
            f(r'= x^{\frac{3}{6} + \frac{2}{6}} = \fc{x^{\frac{5}{6}}}', 460, 58, ein='@gleichnamig')),
         sz('Frage 2',
            'Potenz einer Potenz: Die Exponenten werden multipliziert. Drei Viertel mal zwei gibt sechs Viertel, gekürzt '
            'drei Halbe.',
            geg(r'\left(a^{\frac{3}{4}}\right)^2'), fo(r'= a^{\frac{3}{4} \cdot 2}', 320, 58, 198),
            f(r'= a^{\frac{6}{4}} = \fc{a^{\frac{3}{2}}}', 460, 58, ein='@gekürzt-1.4')),
         sz('Frage 3',
            'Beide Wurzeln sind der Exponent ein Halb. Potenz einer Potenz: ein Halb mal ein Halb gibt ein Viertel. Das ist '
            'die vierte Wurzel aus x.',
            f(r'\sqrt{\sqrt{x}} = \left(x^{\frac{1}{2}}\right)^{\frac{1}{2}} = x^{\frac{1}{4}}', 320, 58, ein=1.0),
            f(r'= \fc{\sqrt[4]{x}}', 470, 58, ein='@Das')),
         sz('Frage 4',
            'Minus eins hoch drei ist minus eins, die dritte Wurzel wäre also minus eins. Minus eins im Quadrat ist eins, '
            'und die sechste Wurzel aus eins ist eins. Ein Drittel und zwei Sechstel sind aber derselbe Exponent. Darum muss '
            'die Basis positiv sein.',
            geg(r'\sqrt[3]{-1} \quad \text{und} \quad \sqrt[6]{(-1)^2}', 310, 56),
            f(r'\fd{\sqrt[3]{-1}} \ \text{wäre} \ {-1}, \ \text{denn } (-1)^3 = -1', 440, 52, ein='@wäre'),
            f(r'\sqrt[6]{(-1)^2} = \sqrt[6]{1} = 1', 560, 52, ein='@sechste'),
            f(r'\tfrac{1}{3} = \tfrac{2}{6}', 690, 54, ein='@Drittel'),
            n('derselbe Exponent, zwei Werte:|@a^{\\frac{m}{n}}@ nur für @a \\gt 0@', 780, 'blau', 44, ein='@Darum')),
         sz('Frage 5',
            'Gleicher Exponent ein Drittel: Multiplizier die Basen. Fünf mal fünfundzwanzig gibt hundertfünfundzwanzig, und '
            'die dritte Wurzel daraus ist fünf.',
            f(r'\sqrt[3]{5} \cdot \sqrt[3]{25} = \sqrt[3]{125}', 320, 58, ein=1.0),
            f(r'= \fc{5}', 440, 58, ein='@daraus')),
         MERKE('Zum Mitnehmen: Schreib Wurzeln als Potenzen, dann gelten die fünf Potenzgesetze unverändert. Die Exponenten '
               'sind jetzt Brüche: Mach sie gleichnamig, bevor du addierst oder subtrahierst. Und die Basis muss positiv sein.',
               '@\\sqrt[n]{a^m} = a^{\\frac{m}{n}}@ @(a \\gt 0)@|@x^{\\frac{1}{2}} \\cdot x^{\\frac{1}{4}} = x^{\\frac{3}{4}}@|@\\sqrt{\\sqrt[3]{a}} = a^{\\frac{1}{6}}@'),
     ], [
         wahl('Frage 1', 'Dieses Produkt ergibt x hoch …',
              ['5/6', '1/6', '2/5'], 0,
              {0: 'Ja.',
               1: 'Das ist 1/2 mal 1/3. Was geschieht mit den Exponenten, wenn Potenzen mit gleicher Basis multipliziert werden?',
               2: 'Brüche addiert man nicht Zähler plus Zähler und Nenner plus Nenner. Mach sie gleichnamig.'},
              sprich='x hoch ein Halb mal x hoch ein Drittel ergibt x hoch?',
              rueck_sprich={1: 'Das ist ein Halb mal ein Drittel. Was geschieht mit den Exponenten, wenn Potenzen mit gleicher Basis multipliziert werden?'},
              alt='x hoch 1/2 mal x hoch 1/3 ergibt x hoch …'),
         wahl('Frage 2', 'Als eine Potenz von a: Welcher Exponent?',
              ['3/2', '11/4', '9/16'], 0,
              {0: 'Ja.',
               1: 'Das ist 3/4 plus 2. Addiert wird, wenn Potenzen mit gleicher Basis multipliziert werden.',
               2: 'Quadriert wird die Potenz, nicht der Exponent. Schreib die Klammer zweimal als Faktor.'},
              sprich='Klammer a hoch drei Viertel, das Ganze hoch zwei: Welcher Exponent?',
              rueck_sprich={1: 'Das ist drei Viertel plus zwei. Addiert wird, wenn Potenzen mit gleicher Basis multipliziert werden.'},
              alt='Klammer a hoch 3/4, das Ganze hoch 2: Welcher Exponent?'),
         wahl('Frage 3', 'Die Wurzel aus der Wurzel aus x ist …',
              ['⁴√x', 'x', '√x'], 0,
              {0: 'Ja.',
               1: 'Zwei Wurzeln heben sich nicht auf. Schreib sie als Potenzen.',
               2: 'Die zweite Wurzel ändert den Wert. Schreib sie als Potenzen.'},
              sprich='Die Wurzel aus der Wurzel aus x ist?'),
         wahl('Frage 4', 'Negative Basis: Was gäben diese zwei Wurzeln?',
              ['−1 und 1', '−1 und −1', '1 und 1'], 0,
              {0: 'Ja.',
               1: 'Rechne zuerst das Quadrat: (−1)² ist 1.',
               2: '1 hoch 3 ist 1. Welche Zahl gibt hoch 3 genommen −1?'},
              sprich='Nimm die negative Basis minus eins. Was gäbe die dritte Wurzel aus minus eins, und was die sechste Wurzel aus minus eins im Quadrat?',
              rueck_sprich={1: 'Rechne zuerst das Quadrat: Minus eins im Quadrat ist eins.',
                            2: 'Eins hoch drei ist eins. Welche Zahl gibt hoch drei genommen minus eins?'},
              alt='Vereinfache a geteilt durch Wurzel a.'),
         wahl('Frage 5', 'Wie gross ist ³√5 · ³√25?',
              ['5', '³√30', '125'], 0,
              {0: 'Ja.',
               1: 'Die Radikanden werden multipliziert, nicht addiert.',
               2: 'Das ist erst der Radikand. Die dritte Wurzel fehlt noch.'},
              sprich='Wie gross ist dritte Wurzel aus fünf mal dritte Wurzel aus fünfundzwanzig?'),
     ], art='Kontrollclip')

# ════════════════════════════════════════════════ Kapitel 5 · Einführung
# 5 + 3 · 2⁴ − (4 − 6)² = 49 ist Beispiel 3 der Themenseite; 2^(3^2) = 512 gegen (2³)² = 64 und −3² = −9 stehen dort
# im Kasten «Die Rangordnung».
CLIP = 'hierarchie'
clip('hierarchie', 'Hierarchie: Exponent zuerst, Turm von oben',
     'Die Rangordnung Klammern, Potenzen, Punkt, Strich an einem Term mit allen Stufen; der Exponent als Ganzes, auch '
     'negativ oder gebrochen, das Minus vor einer Potenz und der Potenzturm.',
     ['Hierarchie der Operationen', 'Potenzturm', 'Vorzeichen', 'Exponent'], [
         sz('Rangordnung',
            'In einem Term gilt eine feste Rangordnung: zuerst die Klammern, von innen nach aussen. Dann die Potenzen und '
            'Wurzeln. Dann die Punktrechnungen, zuletzt die Strichrechnungen. Auf gleicher Stufe rechnest du von links nach '
            'rechts.',
            titel('Rangordnung', 250, 74),
            n('1. Klammern (von innen nach aussen)', 380, 'blau', 46, ein='@Klammern'),
            n('2. Potenzen (und Wurzeln)', 460, 'blau', 46, ein='@Potenzen'),
            n('3. Punktrechnung @\\cdot@ @:@', 540, 'blau', 46, ein='@Punktrechnungen'),
            n('4. Strichrechnung @+@ @-@', 620, 'blau', 46, ein='@zuletzt'),
            n('gleiche Stufe: von links nach rechts', 740, 'orange', 46, ein='@gleicher')),
         sz('Schritt für Schritt',
            'Ein Beispiel mit allen Stufen. Zuerst die Klammer: vier minus sechs gibt minus zwei. Dann die Potenzen: zwei '
            'hoch vier ist sechzehn, minus zwei im Quadrat ist vier. Dann das Produkt: drei mal sechzehn gibt '
            'achtundvierzig. Zuletzt von links nach rechts: fünf plus achtundvierzig minus vier gibt neunundvierzig.',
            f(r'5 + 3 \cdot 2^{4} - \fb{(4 - 6)}^2', 280, 54, ein=0.4),
            f(r'= 5 + 3 \cdot \fb{2^{4}} - \fb{(-2)^2}', 380, 54, ein='@gibt+0.9'),
            f(r'= 5 + \fb{3 \cdot 16} - 4', 480, 54, ein='@Quadrat+0.9'),
            f(r'= 5 + 48 - 4', 580, 54, ein='@gibt#2+0.9'),
            f(r'= \fc{49}', 680, 58, ein='@gibt#3'),
            n('Klammer', 280, 'orange', 40, ein='@Klammer') | dict(x=1050),
            n('Potenzen', 380, 'orange', 40, ein='@Potenzen') | dict(x=1050),
            n('Punkt', 480, 'orange', 40, ein='@Produkt') | dict(x=1050),
            n('Strich', 580, 'orange', 40, ein='@Zuletzt') | dict(x=1050)),
         sz('Exponent als Ganzes',
            'Was hochgestellt ist, gehört zusammen und wird zuerst ausgerechnet, als stünde es in einer Klammer. Zwei mal '
            'drei hoch minus zwei: Der Exponent ist minus zwei, die Potenz ist ein Neuntel, mal zwei gibt zwei Neuntel. '
            'Und fünf mal vier hoch ein Halb: zuerst die Potenz, also zwei, dann mal fünf.',
            f(r'2 \cdot 3^{\fb{-2}}', 310, 58, ein=0.4),
            f(r'= 2 \cdot \dfrac{1}{9}', 310, 58, ein='@Potenz', x=LX + 250),
            f(r'= \fc{\dfrac{2}{9}}', 310, 58, ein='@gibt', x=LX + 500),
            f(r'5 \cdot 4^{\fb{\frac{1}{2}}}', 530, 58, ein='@Und#2'),
            f(r'= 5 \cdot 2', 530, 58, ein='@also', x=LX + 250),
            f(r'= \fc{10}', 530, 58, ein='@dann', x=LX + 500),
            n('nicht @(2 \\cdot 3)^{-2}@, nicht @(5 \\cdot 4)^{\\frac{1}{2}}@', 720, 'blau', 42, ein='@dann+1.2')),
         sz('Minus',
            'Das Minus vor einer Potenz gehört nicht zur Basis. Minus drei hoch zwei ist minus neun. Nur mit Klammer wird '
            'minus drei quadriert, das gibt plus neun.',
            f(r'-3^2', 330, 58, ein=0.4),
            f(r'= -\left(3^2\right)', 330, 58, ein='@Basis', x=LX + 130),
            f(r'= \fc{-9}', 330, 58, ein='@ist', x=LX + 400),
            f(r'(-3)^2 = (-3) \cdot (-3) = \fc{9}', 500, 58, ein='@Klammer')),
         sz('Potenzturm',
            'Und ein Exponent, der selbst einen Exponenten trägt? Ein Potenzturm wird von oben ausgewertet: Drei hoch zwei '
            'ist neun, also zwei hoch neun, das ist fünfhundertzwölf. Mit Klammer ist es anders: Zwei hoch drei ist acht, '
            'acht im Quadrat ist vierundsechzig.',
            f(r'2^{3^{2}}', 300, 64, ein=0.4),
            f(r'= 2^{\fb{\left(3^{2}\right)}} = 2^{\fb{9}}', 300, 60, ein='@oben', x=LX + 150),
            f(r'= \fc{512}', 430, 60, ein='@das'),
            f(r'\left(2^{3}\right)^{2} = 8^2 = \fc{64}', 600, 58, ein='@anders'),
            n('Turm: von oben|mit Klammer: drittes Potenzgesetz', 740, 'blau', 42, ein='@anders+3.5')),
         jetzt_du('umformer'),
     ])

CLIP = 'kontrolle-hierarchie'
clip('kontrolle-hierarchie', 'Hierarchie: Kontrollfragen',
     'Fünf Fragen: ein Potenzturm, das Minus vor einer Potenz mit gebrochenem Exponenten, ein negativer Exponent im '
     'Produkt, der erste Schritt bei einer Klammer und Punktrechnungen von links nach rechts.',
     ['Hierarchie der Operationen', 'Potenzturm', 'Kontrollfragen'], [
         sz('Frage 1',
            'Ein Turm wird von oben ausgewertet: Zwei hoch drei ist acht. Es bleibt fünf hoch acht.',
            geg(r'5^{2^{3}}', 320, 60), fo(r'= 5^{\left(2^{3}\right)}', 320, 60, 110),
            f(r'= \fc{5^{8}}', 450, 60, ein='@bleibt')),
         sz('Frage 2',
            'Ohne Klammer gehört der Exponent nur zur Vier. Vier hoch ein Halb ist zwei, davor steht das Minus: minus zwei. '
            'Nicht definiert wäre es nur mit Klammer um minus vier.',
            geg(r'-4^{\frac{1}{2}}'), fo(r'= -\left(4^{\frac{1}{2}}\right)', 320, 58, 142),
            f(r'= \fc{-2}', 450, 58, ein='@davor'),
            f(r'\fd{(-4)^{\frac{1}{2}}} \ \text{ist nicht definiert}', 600, 52, ein='@wäre')),
         sz('Frage 3',
            'Zuerst die Potenz: fünf hoch minus eins ist ein Fünftel. Dann mal zwei: zwei Fünftel.',
            f(r'2 \cdot 5^{-1} = 2 \cdot \dfrac{1}{5}', 330, 58, ein=1.0),
            f(r'= \fc{\dfrac{2}{5}}', 500, 58, ein='@Dann')),
         sz('Frage 4',
            'Zuerst die Klammer: sechs minus zwei gibt vier. Dann die Potenz: vier hoch ein Halb ist zwei. Dann das Produkt: '
            'acht. Zuletzt die Summe: elf.',
            geg(r'3 + 4 \cdot (6 - 2)^{\frac{1}{2}}', 320, 54), fo(r'= 3 + 4 \cdot 4^{\frac{1}{2}}', 320, 54, 404),
            f(r'= 3 + 4 \cdot 2 = 3 + 8', 440, 54, ein='@Potenz'),
            f(r'= \fc{11}', 550, 58, ein='@Zuletzt')),
         sz('Frage 5',
            'Zuerst die Potenz: drei im Quadrat ist neun. Punktrechnungen von links nach rechts: achtzehn durch neun gibt '
            'zwei, mal zwei gibt vier.',
            f(r'18 : 3^2 \cdot 2 = 18 : 9 \cdot 2', 320, 56, ein=1.0),
            f(r'= 2 \cdot 2 = \fc{4}', 440, 56, ein='@links')),
         MERKE('Zum Mitnehmen: Klammern, dann Potenzen und Wurzeln, dann Punkt, dann Strich. Der Exponent wird als Ganzes '
               'zuerst ausgerechnet, ein Turm von oben. Und ein Minus vor einer Potenz gehört nicht zur Basis.',
               'Klammer → Potenz → Punkt → Strich|@2^{3^2} = 2^9@, aber @(2^3)^2 = 2^6@|@-3^2 = -9@, aber @(-3)^2 = 9@'),
     ], [
         wahl('Frage 1', 'Dieser Potenzturm (ohne Klammern) ist gleich …',
              ['5⁸', '5⁶', '5⁵'], 0,
              {0: 'Ja.',
               1: 'Das wäre mit Klammer um 5². Wo beginnt man bei einem Turm ohne Klammern?',
               2: 'Addiert werden Exponenten beim Multiplizieren gleicher Basen. Wo beginnt man bei einem Turm?'},
              sprich='Der Potenzturm fünf hoch zwei hoch drei, ohne Klammern, ist gleich?',
              rueck_sprich={1: 'Das wäre mit Klammer um fünf hoch zwei. Wo beginnt man bei einem Turm ohne Klammern?'},
              alt='Der Potenzturm 5 hoch 2 hoch 3 (ohne Klammern) ist gleich …'),
         wahl('Frage 2', 'Welchen Wert hat dieser Term?',
              ['−2', '2', 'keinen: nicht definiert'], 0,
              {0: 'Ja.',
               1: 'Wohin gehört das Minus: zur Basis oder vor die Potenz?',
               2: 'Nicht definiert wäre die Potenz mit der Basis −4. Steht hier eine Klammer?'},
              sprich='Welchen Wert hat minus vier hoch ein Halb, ohne Klammer?',
              rueck_sprich={2: 'Nicht definiert wäre die Potenz mit der Basis minus vier. Steht hier eine Klammer?'},
              alt='Welchen Wert hat −4 hoch 1/2 (ohne Klammer)?'),
         wahl('Frage 3', 'Berechne 2 · 5⁻¹.',
              ['2/5', '1/10', '−10'], 0,
              {0: 'Ja.',
               1: 'Das wäre (2 · 5)⁻¹. Wozu gehört der Exponent?',
               2: 'Ein negativer Exponent macht die Zahl nicht negativ. Rechne zuerst die Potenz aus.'},
              sprich='Berechne zwei mal fünf hoch minus eins.',
              rueck_sprich={1: 'Das wäre Klammer zwei mal fünf, hoch minus eins. Wozu gehört der Exponent?'},
              alt='Berechne 2 · 5 hoch −1.'),
         wahl('Frage 4', 'Was rechnest du in diesem Term zuerst?',
              ['6 − 2', '4 · 6', '3 + 4'], 0,
              {0: 'Ja.',
               1: 'Die 6 steht in einer Klammer. Was kommt zuerst?',
               2: 'Die Summe kommt zuletzt. Was kommt zuerst?'},
              sprich='Drei plus vier mal Klammer sechs minus zwei, hoch ein Halb: Was rechnest du zuerst?',
              rueck_sprich={1: 'Die Sechs steht in einer Klammer. Was kommt zuerst?'},
              alt='3 + 4 · (6 − 2) hoch 1/2: Was rechnest du zuerst?'),
         wahl('Frage 5', 'Wie gross ist 18 : 3² · 2?',
              ['4', '1', '72'], 0,
              {0: 'Ja.',
               1: 'Das wäre 18 : (3² · 2). Gleiche Stufe heisst: von links nach rechts.',
               2: 'Das wäre (18 : 3)² · 2. Wozu gehört der Exponent?'},
              sprich='Wie gross ist achtzehn durch drei im Quadrat mal zwei?',
              rueck_sprich={1: 'Das wäre achtzehn durch Klammer drei im Quadrat mal zwei. Gleiche Stufe heisst: von links nach rechts.',
                            2: 'Das wäre Klammer achtzehn durch drei, im Quadrat, mal zwei. Wozu gehört der Exponent?'}),
     ], art='Kontrollclip')

if UNAUFGELOEST:
    print('Anker ohne Wortzeit (geschätzt):')
    for u in UNAUFGELOEST:
        print('  ', u)
