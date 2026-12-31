#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
#  TALS — Suchindex-Generator (Physik und Mathe, eine Implementierung)
#
#  Liest die Themen-/Kapitelseiten, das Glossar und die Formelsammlung,
#  schneidet den *Fliesstext* an den <h2 id="…">-Ankern in Abschnitte und
#  schreibt daraus  suchindex.js  (window.SUCHINDEX = {…}).
#
#  Die Seitenliste kommt aus `nav.js` (Block `const SITE = {…}`) — egal ob
#  das Projekt eine Liste fuehrt (Physik: `themen`) oder mehrere
#  (Mathe: `grundlagen` + `schwerpunkt`). Das Projekt wird an der
#  Canvas-Bibliothek erkannt (physiklib.js / mathlib.js); daran haengen nur
#  die projekteigenen Skip-Klassen, alles Uebrige ist gemeinsam.
#
#  Ausgabe bewusst als .js und nicht als .json: so funktioniert die Suche
#  auch, wenn eine Seite lokal per file:// geoeffnet wird (fetch() auf JSON
#  scheitert dort an CORS).
#
#  ABWEICHUNG ZUR PHYSIK-FASSUNG (bewusst): Die Leitprogramme stehen hier
#  als Handliste ZUSATZSEITEN, nicht als Auto-Erkennung von
#  leitprogramme/*.html. Nur so laesst sich eine unverlinkte
#  Uebungspruefung aus dem Index halten — siehe HOWTO-uebungspruefung.md,
#  Schritt 6b. Beim naechsten Abgleich mit Physik nicht wegportieren.
#
#  Aufruf (immer vom Repo-Root):
#      python3 scripts/build-suchindex.py              # neu bauen
#      python3 scripts/build-suchindex.py --check      # Gatter: Exit 1 = veraltet
#      python3 scripts/build-suchindex.py --dry-run    # bauen, nur berichten
#      python3 scripts/build-suchindex.py --root PFAD  # anderes Repo (schreibt
#                                                      # dorthin — mit --dry-run
#                                                      # gefahrlos pruefbar)
#
#  --check ist das Gatter fuer den Pre-Flight und interessiert sich nur fuer
#  den Exit-Code; --dry-run ist zum Hinschauen und sagt, OB und WIE STARK
#  sich der Index aendern wuerde. Exit dort immer 0.
#
#  Unbekannte Schalter brechen ab, statt durchzufallen — frueher wurde nur
#  auf '--check' und '--dry-run' in argv geprueft, und ein Tippfehler baute
#  den Index still neu. Ein `--root` ohne Pfad brach mit IndexError ab.
#
#  Was NICHT in den Index kommt (Entscheid: nur Fliesstext):
#    - Mini-Checks (.minicheck) und Verstaendnisfragen (.frage)
#    - Aufgaben (Sektion #aufgaben, .block-aufg, .aufg-liste)
#    - Zusatzmaterial (#downloads) und externe Ressourcen (#ressourcen)
#    - Animationen: Bedienelemente und Live-Werte — in Physik .widget-body,
#      in Mathe .regler/.legende/.formel; Titel, Hinweis und (in Mathe) die
#      .erklaerung bleiben drin
#    - Bedienelemente aller Art (<button>, <select>, <input>), <canvas>
#    - Navigation, Footer, Scripts, Styles
#    - die Transkript-Aufklapper der Lektionsseiten (.clip-transkripte):
#      Jeder Clip steht einmal als eigener Eintrag unter clips.html — sonst
#      faende man denselben Satz zweimal, und der Treffer fuehrte auf eine
#      Seite statt auf den Clip.
# ─────────────────────────────────────────────────────────────

import argparse
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── Was uebersprungen wird ────────────────────────────────────
SKIP_TAGS = {'script', 'style', 'canvas', 'svg', 'noscript', 'template', 'head',
             'button', 'select'}
VOID_TAGS = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'col',
             'area', 'base', 'embed', 'param', 'track', 'wbr'}

# In beiden Projekten gleich
SKIP_CLASSES = {
    'minicheck', 'mc-item', 'mc-kopf',       # Mini-Checks
    'frage',                                 # Verstaendnisfragen ❓
    'block-aufg', 'aufg-liste', 'aufg',      # Aufgaben
    'loesung-toggle', 'loesung-body',        # Loesungen zu Aufgaben
    'km-mehr', 'km-stand',                   # Kompetenzmatrix: Pruefaufgaben, naechster Schritt, Ankreuzen
    'dl-grid', 'links-grid',                 # Kachel-/Linklisten
    'clip-transkripte',                      # Clips stehen einzeln im Index
    'toc-wrap', 'site-footer', 'mobile-nav', 'site-hdr',
}
SKIP_IDS = {'nav-root', 'toc'}

# Ganze Abschnitte, die uebersprungen werden (h2-Anker) — in beiden Projekten
# heissen sie gleich.
SKIP_SECTIONS = {'aufgaben', 'downloads', 'ressourcen'}

# ── Projekte ──────────────────────────────────────────────────
# Erkannt wird an der Canvas-Bibliothek im Repo-Root. Nur die Klassen der
# Animations-Bedienung unterscheiden sich; wer ein Projekt umbaut, ergaenzt
# hier — nicht im Parser.
PROJEKTE = [
    {'name': 'TALS Physik', 'kennung': 'physiklib.js',
     # .widget-body umfasst Regler, Live-Boxen und Canvas; Titel und
     # „Worauf achten?"-Hinweis stehen im .widget-header und bleiben drin.
     'skip_classes': {'widget-body'}},
    {'name': 'TALS Mathe', 'kennung': 'mathlib.js',
     # Mathe hat kein .widget-body: die Bedienung liegt in .bedien, wo neben
     # Reglern und Legenden auch die .erklaerung steht — darum die Kinder
     # einzeln ausschliessen und .bedien selbst behalten.
     'skip_classes': {'regler', 'regler-label', 'legende', 'legende-zeile',
                      'legende-titel', 'formel', 'wert', 'val', 'lab',
                      'eingabe-row', 'btn-pruef', 'cr'}},
]


def projekt_erkennen(root):
    for p in PROJEKTE:
        if os.path.exists(os.path.join(root, p['kennung'])):
            return p
    raise SystemExit('[FEHLER] Kein bekanntes TALS-Repo: weder ' +
                     ' noch '.join(p['kennung'] for p in PROJEKTE) +
                     f' in {root} gefunden.')

# ── LaTeX-Bereinigung ─────────────────────────────────────────
# Griechische Buchstaben und ein paar Begriffe behalten ihren Namen als Wort,
# alle uebrigen Makros fliegen raus (sonst findet man „frac" statt „Bruch").
KEEP_MACROS = {
    'alpha', 'beta', 'gamma', 'Gamma', 'delta', 'Delta', 'epsilon', 'zeta',
    'eta', 'theta', 'Theta', 'lambda', 'Lambda', 'mu', 'nu', 'xi', 'pi', 'Pi',
    'rho', 'sigma', 'Sigma', 'tau', 'phi', 'Phi', 'chi', 'psi', 'Psi',
    'omega', 'Omega', 'sin', 'cos', 'tan', 'log', 'ln', 'sqrt',
}

# Makros, die als Zeichen erhalten bleiben (damit „°C" oder „≈" suchbar sind)
MACRO_ZEICHEN = [
    (r'\\circ', '°'), (r'\\cdot', '·'), (r'\\approx', '≈'), (r'\\times', '×'),
    (r'\\pm', '±'), (r'\\leq', '≤'), (r'\\geq', '≥'), (r'\\neq', '≠'),
    (r'\\Rightarrow', '⇒'), (r'\\rightarrow', '→'), (r'\\to', '→'),
]


def clean_math(t):
    t = t.replace('\\(', ' ').replace('\\)', ' ')
    t = t.replace('\\[', ' ').replace('\\]', ' ')
    # Abstands-Makros (\; \, \! \: \ ) restlos weg — sonst bleiben ; und , stehen
    t = re.sub(r'\\[;,!:\s]', ' ', t)
    for pat, zeichen in MACRO_ZEICHEN:
        t = re.sub(pat + r'(?![a-zA-Z])', zeichen, t)
    # \text{kg} → kg   (zweimal, wegen einfacher Verschachtelung)
    for _ in range(2):
        t = re.sub(r'\\(?:text|mathrm|mathbf|mathit|operatorname|mathsf)\s*\{([^{}]*)\}',
                   r' \1 ', t)
    t = re.sub(r'\\([a-zA-Z]+)',
               lambda m: ' ' + m.group(1) + ' ' if m.group(1) in KEEP_MACROS else ' ', t)
    t = re.sub(r'[\\{}$^_&~|]', ' ', t)
    return t


def normalize(t):
    t = clean_math(t)
    t = t.replace('\u00ad', '').replace('\u200b', '')
    t = t.replace('\u00a0', ' ')
    t = re.sub(r'\s+', ' ', t)
    return t.strip()


# ── Parser ────────────────────────────────────────────────────
class Extractor(HTMLParser):
    """Zerlegt eine Seite in Abschnitte {anker, titel, text}."""

    def __init__(self, mode='thema', skip_classes=SKIP_CLASSES):
        super().__init__(convert_charrefs=True)
        self.mode = mode            # 'thema' | 'glossar' | 'formeln'
        self.skip_classes = skip_classes
        self.eintraege = []
        self.skipdepth = 0
        self.depth = 0
        self.stack = []             # (tag, war_skip_start)
        self.cur = None             # aktueller Eintrag
        self.cur_anchor = ''        # letzter h2-Anker (fuer Untereintraege)
        self.grab = None            # sammelt Titeltext (h2/h3/ge-begriff)
        self.grab_end = None        # Tag, bei dessen Schluss der Titel fertig ist
        self.section_skipped = False

    # -- Hilfen -------------------------------------------------
    def _flush(self):
        if self.cur:
            txt = normalize(' '.join(self.cur['buf']))
            if txt or self.cur['titel']:
                self.eintraege.append({
                    'anker': self.cur['anker'],
                    'titel': normalize(self.cur['titel']),
                    'text': txt,
                })
        self.cur = None

    def _start(self, anker, titel=''):
        self._flush()
        self.cur = {'anker': anker, 'titel': titel, 'buf': []}

    def _grab_start(self, tag):
        self.grab = []
        self.grab_end = tag

    # -- HTMLParser --------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = set((a.get('class') or '').split())
        eid = a.get('id', '')

        if tag not in VOID_TAGS:
            self.stack.append(tag)

        if self.skipdepth:
            if tag not in VOID_TAGS:
                self.skipdepth += 1
            return

        # Abschnittswechsel an h2[id]
        if tag == 'h2' and eid:
            self._flush()
            self.section_skipped = eid in SKIP_SECTIONS
            self.cur_anchor = eid
            if not self.section_skipped:
                self._start(eid)
                self._grab_start('h2')
            return

        if self.section_skipped:
            return

        # Untereintraege
        if self.mode == 'glossar' and 'glossar-eintrag' in cls:
            self._start(self.cur_anchor)
            return
        if self.mode == 'glossar' and 'ge-begriff' in cls and self.cur is not None:
            self._grab_start('span')
            return
        if self.mode == 'glossar' and 'ge-quer' in cls:
            self.skipdepth = 1
            return
        if self.mode == 'formeln' and tag == 'h3':
            self._start(self.cur_anchor)
            self._grab_start('h3')
            return
        if self.mode == 'formeln' and 'fs-link' in cls:
            self.skipdepth = 1
            return

        if (tag in SKIP_TAGS or eid in SKIP_IDS or (cls & self.skip_classes)):
            self.skipdepth = 1
            return

        # Seitentitel = erster Eintrag (Intro, Anker = Seitenanfang)
        if tag == 'h1' and self.cur is None:
            self._start('')
            self._grab_start('h1')

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:                 # unsauber geschachtelt: aufraeumen
            while self.stack and self.stack.pop() != tag:
                pass

        if self.skipdepth:
            self.skipdepth -= 1
            return

        if self.grab is not None and tag == self.grab_end:
            titel = normalize(' '.join(self.grab))
            if self.cur is not None:
                self.cur['titel'] = titel
            self.grab = None
            self.grab_end = None

    def handle_data(self, data):
        if self.skipdepth or self.section_skipped:
            return
        if self.grab is not None:
            self.grab.append(data)
        if self.cur is not None:
            self.cur['buf'].append(data)

    def close(self):
        super().close()
        self._flush()


# ── Seitenliste aus nav.js (einzige Quelle der Wahrheit) ──────
def _site_block(src):
    """Der `const SITE = { … }`-Block, ueber die Klammerbilanz abgegrenzt."""
    i = src.index('const SITE')
    j = src.index('{', i)
    tiefe = 0
    for k in range(j, len(src)):
        if src[k] == '{':
            tiefe += 1
        elif src[k] == '}':
            tiefe -= 1
            if tiefe == 0:
                return src[j:k + 1]
    raise SystemExit('[FEHLER] nav.js: const SITE ist nicht sauber geklammert.')


def seiten_aus_navjs(root):
    """Alle Seiteneintraege in Quelltext-Reihenfolge.

    Physik fuehrt eine Liste (`themen`), Mathe zwei (`grundlagen`,
    `schwerpunkt`). Beides faellt hier zusammen — entscheidend ist nur die
    Reihenfolge, in der die Eintraege in nav.js stehen.
    """
    src = open(os.path.join(root, 'nav.js'), encoding='utf-8').read()
    block = _site_block(src)
    seiten, gesehen = [], set()
    for m in re.finditer(r"nr:\s*'([^']+)'\s*,\s*titel:\s*'([^']+)'\s*,\s*url:\s*'([^']+)'", block):
        url = m.group(3)
        if url in gesehen:
            continue
        gesehen.add(url)
        seiten.append({'nr': m.group(1), 'titel': m.group(2), 'url': url, 'mode': 'thema'})
    if not seiten:
        raise SystemExit('[FEHLER] nav.js: keine Seiteneintraege im SITE-Block gefunden.')

    # Nachschlagewerke und Leitprogramme, sofern vorhanden (Liste ZUSATZSEITEN unten)
    for url, nr, titel, mode in ZUSATZSEITEN:
        if os.path.exists(os.path.join(root, url)):
            seiten.append({'nr': nr, 'titel': titel, 'url': url, 'mode': mode})
    return seiten


# Nachschlagewerke und Leitprogramme fuer den Index, in dieser Reihenfolge. Projektdaten:
# scripts/abgleich.py laesst diesen Block beim Vergleich mit Physik aus (DATEN).
# Ein Leitprogramm haengt an drei Stellen zusammen: Kaertchen in
# leitprogramme.html, Eintrag in build-seo.py (ohne noindex, damit es
# in die Sitemap kommt) und diese Liste. Wer eines verstecken will,
# nimmt es an allen dreien heraus (so seit 06.10.2026 die aelteren
# Leitprogramme und die beiden nach Pruefungsbogen).
# Die zugehoerigen Clips bleiben davon unberuehrt: Sie tragen
# "probe": true und stehen weiterhin weder in clips.json noch auf
# einer Lektionsseite.
ZUSATZSEITEN = [
    ('glossar.html', 'A–Z', 'Glossar', 'glossar'),
    ('kompetenzen.html', 'KM', 'Kompetenzmatrix', 'thema'),
    ('formelsammlung.html', '∑', 'Formelsammlung', 'formeln'),
    ('clips.html', '▶', 'Clips', 'thema'),
    ('leitprogramme.html', '▤', 'Leitprogramme', 'thema'),
    ('lernpfade.html', 'ÜB', 'Lernpfade', 'thema'),
    ('simulationen.html', 'SIM', 'Simulationen', 'thema'),
    ('werkzeuge.html', 'WZ', 'Werkzeuge', 'thema'),
    ('praesentationen.html', 'PRÄ', 'Präsentationen', 'thema'),
    # Simulationen und Werkzeuge selbst (HOWTO-simulationen.md / HOWTO-werkzeuge.md)
    ('werkzeuge/notationstrainer.html', 'WZ', 'Notationstrainer', 'thema'),
    ('werkzeuge/strategietrainer.html', 'WZ', 'Strategietrainer', 'thema'),
    ('werkzeuge/rechentrainer.html', 'WZ', 'Rechentrainer', 'thema'),
    ('werkzeuge/einheitskreistrainer.html', 'WZ', 'Einheitskreistrainer', 'thema'),
    ('werkzeuge/termtrainer.html', 'WZ', 'Termtrainer', 'thema'),
    ('werkzeuge/gesetzetrainer.html', 'WZ', 'Gesetzetrainer', 'thema'),
    ('werkzeuge/systemtrainer.html', 'WZ', 'Systemtrainer', 'thema'),
    ('werkzeuge/zehnerpotenztrainer.html', 'WZ', 'Zehnerpotenztrainer', 'thema'),
    ('werkzeuge/parametertrainer.html', 'WZ', 'Parametertrainer', 'thema'),
    ('werkzeuge/steckbrieftrainer.html', 'WZ', 'Steckbrieftrainer', 'thema'),
    ('werkzeuge/kennzahlentrainer.html', 'WZ', 'Kennzahlentrainer', 'thema'),
    ('werkzeuge/winkeltrainer.html', 'WZ', 'Winkeltrainer', 'thema'),
    ('werkzeuge/kongruenztrainer.html', 'WZ', 'Kongruenztrainer', 'thema'),
    ('werkzeuge/parabeltrainer.html', 'WZ', 'Geraden- und Parabeltrainer', 'thema'),
    ('werkzeuge/schraegbild-werkstatt.html', 'WZ', 'Schrägbild-Werkstatt', 'thema'),
    ('kurzserien/grundlagenfach.html', 'WZ', 'Kurzserien Grundlagenfach', 'thema'),
    ('kurzserien/schwerpunktfach.html', 'WZ', 'Kurzserien Schwerpunktfach', 'thema'),
    ('simulationen/boxplot.html', 'SIM', 'Boxplot', 'thema'),
    ('simulationen/standardabweichung.html', 'SIM', 'Standardabweichung', 'thema'),
    # Präsentationen (HOWTO-praesentationen.md)
    ('praesentationen/einheitskreis.html', 'PRÄ', 'Einheitskreis', 'thema'),
    ('praesentationen/rechtwinkliges-dreieck.html', 'PRÄ', 'Das rechtwinklige Dreieck', 'thema'),
    ('praesentationen/planimetrie.html', 'PRÄ', 'Planimetrie kompakt', 'thema'),
    ('praesentationen/sinussatz-cosinussatz.html', 'PRÄ', 'Sinussatz und Cosinussatz', 'thema'),
    ('praesentationen/terme-strukturen.html', 'PRÄ', 'Terme und ihre Struktur', 'thema'),
    ('praesentationen/potenzen.html', 'PRÄ', 'Potenzen und Wurzeln', 'thema'),
    ('praesentationen/logarithmen.html', 'PRÄ', 'Logarithmen', 'thema'),
    ('praesentationen/gleichungen-strategie.html', 'PRÄ', 'Gleichungen: Typ erkennen, Weg wählen', 'thema'),
    ('praesentationen/gleichungstypen.html', 'PRÄ', 'Gleichungstypen', 'thema'),
    ('praesentationen/funktionen-transformationen.html', 'PRÄ', 'Funktionen und ihre Transformationen', 'thema'),
    ('praesentationen/potenz-wurzelfunktionen.html', 'PRÄ', 'Potenz- und Wurzelfunktionen', 'thema'),
    ('praesentationen/polynomfunktionen.html', 'PRÄ', 'Polynomfunktionen', 'thema'),
    ('praesentationen/exponential-logarithmusfunktionen.html', 'PRÄ', 'Exponential- und Logarithmusfunktionen', 'thema'),
    ('praesentationen/trigonometrische-funktionen.html', 'PRÄ', 'Trigonometrische Funktionen', 'thema'),
    ('praesentationen/betragsfunktionen.html', 'PRÄ', 'Betragsfunktionen', 'thema'),
    ('praesentationen/raumgeometrie-grundlagen.html', 'PRÄ', 'Raumgeometrie: sehen, skizzieren, abschätzen', 'thema'),
    ('praesentationen/stereometrie.html', 'PRÄ', 'Stereometrie', 'thema'),
    ('praesentationen/vektorgeometrie.html', 'PRÄ', 'Vektorgeometrie', 'thema'),
    ('leitprogramme/quadratische-funktionen.html', '▤',
     'Leitprogramm Quadratische Funktionen', 'thema'),
    ('leitprogramme/lineare-funktionen.html', '▤',
     'Leitprogramm Lineare Funktionen', 'thema'),
    # ältere Leitprogramme (Potenzen, Quadratische Gleichungen,
    # Gleichungssysteme, die zwei Übungsprüfungen) seit 06.10.2026
    # ausgeblendet: nicht in der Suche, noindex in build-seo.py
    ('leitprogramme/potenz-wurzelfunktionen.html', '▤',
     'Leitprogramm Potenz- und Wurzelfunktionen', 'thema'),
    ('leitprogramme/polynomfunktionen.html', '▤',
     'Leitprogramm Polynomfunktionen', 'thema'),
    ('leitprogramme/exp-log-funktionen.html', '▤',
     'Leitprogramm Exponential- und Logarithmusfunktionen', 'thema'),
    ('leitprogramme/trigonometrische-funktionen.html', '▤',
     'Leitprogramm Trigonometrische Funktionen', 'thema'),
    ('leitprogramme/betragsfunktionen.html', '▤',
     'Leitprogramm Betragsfunktionen', 'thema'),
    ('leitprogramme/dreiecke.html', '▤',
     'Leitprogramm Dreiecke', 'thema'),
    ('leitprogramme/vierecke.html', '▤',
     'Leitprogramm Vierecke', 'thema'),
    ('leitprogramme/kreis-kreisteile.html', '▤',
     'Leitprogramm Kreis und Kreisteile', 'thema'),
    ('leitprogramme/aehnlichkeit.html', '▤',
     'Leitprogramm Zentrische Streckung und Ähnlichkeit', 'thema'),
    ('leitprogramme/arithmetik-grundlagen.html', '▤',
     'Leitprogramm Terme lesen', 'thema'),
    ('leitprogramme/zehnerpotenzen-quadratwurzeln.html', '▤',
     'Leitprogramm Zehnerpotenzen und Quadratwurzeln', 'thema'),
    ('leitprogramme/algebraische-terme.html', '▤',
     'Leitprogramm Algebraische Terme', 'thema'),
    ('leitprogramme/zahlen-grundoperationen.html', '▤',
     'Leitprogramm Zahlen und Grundoperationen', 'thema'),
    ('leitprogramme/datenanalyse-grundlagen.html', '▤',
     'Leitprogramm Datenanalyse: Grundlagen', 'thema'),
    ('leitprogramme/geometrie-grundlagen.html', '▤',
     'Leitprogramm Geometrie: Grundlagen', 'thema'),
    ('leitprogramme/diagramme.html', '▤',
     'Leitprogramm Diagramme', 'thema'),
    ('leitprogramme/terme-strukturen.html', '▤',
     'Leitprogramm Struktur-Blick auf Terme', 'thema'),
    ('leitprogramme/gleichungen-grundlagen.html', '▤',
     'Leitprogramm Gleichungen: Grundlagen', 'thema'),
    ('leitprogramme/masszahlen.html', '▤',
     'Leitprogramm Datenanalyse: Masszahlen', 'thema'),
    ('lernpfade/zahlen-grundoperationen.html', 'ÜB', 'Lernpfad 1.2 Zahlen und zugehörige Grundoperationen', 'thema'),
    ('lernpfade/zehnerpotenzen-quadratwurzeln.html', 'ÜB', 'Lernpfad 1.4 Zehnerpotenzen und Quadratwurzeln', 'thema'),
    ('lernpfade/algebraische-terme.html', 'ÜB', 'Lernpfad 1.3 Grundoperationen mit algebraischen Termen', 'thema'),
    ('lernpfade/arithmetik-grundlagen.html', 'ÜB', 'Lernpfad 1.1 Grundlagen', 'thema'),
    ('lernpfade/lineare-quadratische-gleichungen.html', 'ÜB', 'Lernpfad 2.2 Lineare und quadratische Gleichungen', 'thema'),
    ('lernpfade/gleichungssysteme.html', 'ÜB', 'Lernpfad 2.3 Lineare Gleichungssysteme', 'thema'),
    ('lernpfade/gleichungen-grundlagen.html', 'ÜB', 'Lernpfad 2.1 Grundlagen', 'thema'),
    ('lernpfade/funktionen-grundlagen.html', 'ÜB', 'Lernpfad 3.1 Grundlagen', 'thema'),
    ('lernpfade/lineare-funktionen.html', 'ÜB', 'Lernpfad 3.2 Lineare Funktionen', 'thema'),
    ('lernpfade/datenanalyse-grundlagen.html', 'ÜB', 'Lernpfad 4.1 Grundlagen', 'thema'),
    ('lernpfade/masszahlen.html', 'ÜB', 'Lernpfad 4.3 Masszahlen', 'thema'),
    ('lernpfade/quadratische-funktionen.html', 'ÜB', 'Lernpfad 3.3 Quadratische Funktionen', 'thema'),
    ('lernpfade/diagramme.html', 'ÜB', 'Lernpfad 4.2 Diagramme', 'thema'),
    ('lernpfade/geometrie-grundlagen.html', 'ÜB', 'Lernpfad 5.1 Grundlagen', 'thema'),
    ('lernpfade/einheitskreis.html', 'ÜB', 'Lernpfad 5.4 Einheitskreis', 'thema'),
    ('lernpfade/planimetrie.html', 'ÜB', 'Lernpfad 5.2 Planimetrie', 'thema'),
    ('lernpfade/trigonometrische-berechnungen.html', 'ÜB', 'Lernpfad 5.3 Trigonometrische Berechnungen', 'thema'),
    ('lernpfade/trigonometrische-gleichungen.html', 'ÜB', 'Lernpfad 5.5 Trigonometrische Gleichungen', 'thema'),
    ('lernpfade/logarithmen.html', 'ÜB', 'Lernpfad 1.3 Logarithmen', 'thema'),
    ('lernpfade/stereometrie.html', 'ÜB', 'Lernpfad 4.2 Stereometrie', 'thema'),
    ('lernpfade/vektorgeometrie.html', 'ÜB', 'Lernpfad 4.3 Zwei- und dreidimensionale Vektorgeometrie', 'thema'),
    ('lernpfade/ebenen.html', 'ÜB', 'Lernpfad 4.3d Ebenen', 'thema'),
    ('lernpfade/raumgeometrie-grundlagen.html', 'ÜB', 'Lernpfad 4.1 Grundlagen', 'thema'),
    ('lernpfade/betragsfunktionen.html', 'ÜB', 'Lernpfad 3.6 Betragsfunktionen', 'thema'),
    ('lernpfade/polynomfunktionen.html', 'ÜB', 'Lernpfad 3.3 Polynomfunktionen', 'thema'),
    ('lernpfade/trigonometrische-funktionen.html', 'ÜB', 'Lernpfad 3.5 Trigonometrische Funktionen', 'thema'),
    ('lernpfade/exponential-logarithmusfunktionen.html', 'ÜB', 'Lernpfad 3.4 Exponential- und Logarithmusfunktionen', 'thema'),
    ('lernpfade/potenz-wurzelfunktionen.html', 'ÜB', 'Lernpfad 3.2 Potenz- und Wurzelfunktionen', 'thema'),
    ('lernpfade/funktionen-transformationen.html', 'ÜB', 'Lernpfad 3.1 Grundlagen', 'thema'),
    ('lernpfade/gleichungen.html', 'ÜB', 'Lernpfad 2.2 Gleichungstypen', 'thema'),
    ('lernpfade/gleichungen-strategie.html', 'ÜB', 'Lernpfad 2.1 Grundlagen', 'thema'),
    ('lernpfade/potenzen.html', 'ÜB', 'Lernpfad 1.2 Potenzen', 'thema'),
    ('lernpfade/terme-strukturen.html', 'ÜB', 'Lernpfad 1.1 Grundlagen', 'thema'),
    ('leitprogramme/logarithmen.html', '▤',
     'Leitprogramm Logarithmen', 'thema'),
    ('leitprogramme/potenzen-wurzeln.html', '▤',
     'Leitprogramm Potenzen und Wurzeln', 'thema'),
    ('leitprogramme/gleichungen-strategie.html', '▤',
     'Leitprogramm Gleichungen: Typ und Strategie', 'thema'),
    ('leitprogramme/funktionen-grundlagen.html', '▤',
     'Leitprogramm Funktionen: Grundlagen', 'thema'),
    ('leitprogramme/exp-log-gleichungen.html', '▤',
     'Leitprogramm Exponential- und Logarithmusgleichungen', 'thema'),
    ('leitprogramme/potenz-wurzel-bruchgleichungen.html', '▤',
     'Leitprogramm Potenz-, Wurzel- und Bruchgleichungen', 'thema'),
    ('leitprogramme/betrag-polynom-ungleichungen.html', '▤',
     'Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen', 'thema'),
    ('leitprogramme/prismen-zylinder.html', '▤',
     'Leitprogramm Prismen und Zylinder', 'thema'),
    ('leitprogramme/raumgeometrie-grundlagen.html', '▤',
     'Leitprogramm Raumgeometrie: Grundlagen', 'thema'),
    ('leitprogramme/funktionen-transformationen.html', '▤',
     'Leitprogramm Funktionen: Graphen und Transformationen', 'thema'),
    ('leitprogramme/ebenen-im-raum.html', '▤',
     'Leitprogramm Ebenen im Raum', 'thema'),
    ('leitprogramme/geraden-im-raum.html', '▤',
     'Leitprogramm Geraden in Ebene und Raum', 'thema'),
    ('leitprogramme/pyramiden-kegel-stuempfe.html', '▤',
     'Leitprogramm Pyramiden, Kegel und Stümpfe', 'thema'),
    ('leitprogramme/kugel.html', '▤',
     'Leitprogramm Kugel und zusammengesetzte Körper', 'thema'),
    ('leitprogramme/skalarprodukt.html', '▤',
     'Leitprogramm Skalarprodukt', 'thema'),
    ('leitprogramme/vektoren-komponenten.html', '▤',
     'Leitprogramm Vektoren: Begriff und Komponenten', 'thema'),
    ('leitprogramme/lineare-gleichungen.html', '▤',
     'Leitprogramm Lineare Gleichungen', 'thema'),
    ('leitprogramme/quadratische-gleichungen.html', '▤',
     'Leitprogramm Quadratische Gleichungen', 'thema'),
    ('leitprogramme/gleichungssysteme.html', '▤',
     'Leitprogramm Lineare Gleichungssysteme', 'thema'),
    ('leitprogramme/trigonometrische-berechnungen.html', '▤',
     'Leitprogramm Trigonometrische Berechnungen', 'thema'),
    ('leitprogramme/einheitskreis.html', '▤',
     'Leitprogramm Einheitskreis', 'thema'),
    ('leitprogramme/trigonometrische-gleichungen.html', '▤',
     'Leitprogramm Trigonometrische Gleichungen', 'thema'),
    ('leitprogramme/modellieren.html', '▤',
     'Leitprogramm Textaufgaben modellieren', 'thema'),
]


def clip_eintraege(root):
    """Ein Eintrag je Clip — Kurzbeschrieb, Transkript, Stichworte.

    Ein Clip ist ein Film: Im HTML der Bibliothek steht von seinem Inhalt
    kein Wort, und im Aufklapper der Lektionsseite stehen alle Transkripte
    einer Seite in einem einzigen Abschnitt. Wer «Bremsweg» sucht, landete
    darum auf einer Seite und musste den Clip dort selbst suchen. Hier
    entsteht statt dessen je Clip ein Eintrag, der auf
    `clips.html#clip-<name>` zeigt; die Bibliothek klappt sein Lerngebiet
    beim Ankommen auf.

    Quelle sind die erzeugten Dateien neben den Clips: `clips/clips.json`
    fuer Titel, Kurzbeschrieb und Stichworte, `clips/sprechertext-*.txt`
    fuer den gesprochenen Text. Gibt es sie nicht, bleibt alles beim Alten.

    Zahlen stehen im Transkript ausgeschrieben («zweiundsiebzig») — die
    Stelle wird also ueber Wort und Kurzbeschrieb gefunden, nicht ueber
    die Ziffer.
    """
    pfad = os.path.join(root, 'clips', 'clips.json')
    if not os.path.exists(pfad):
        return []
    daten = json.load(open(pfad, encoding='utf-8'))
    aus = []
    for c in daten.get('clips', []):
        stamm = c.get('datei', '').replace('.html', '')
        if not stamm:
            continue
        teile = [c.get('kurzbeschrieb', '')]
        tk = os.path.join(root, 'clips', f'sprechertext-{stamm}.txt')
        if os.path.exists(tk):
            for z in open(tk, encoding='utf-8'):
                if '\t' in z:
                    teile.append(z.split('\t', 1)[1].strip())
        sw = [w for w in (c.get('schlagworte') or []) if w]
        if sw:
            teile.append('Stichworte: ' + ', '.join(sw) + '.')
        if c.get('reihe'):
            teile.append('Reihe: ' + c['reihe'] + '.')
        aus.append({'anker': 'clip-' + stamm,
                    'titel': normalize(c.get('titel', stamm)),
                    'text': normalize(' '.join(t for t in teile if t))})
    return aus


def js_string(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ') + '"'


def build(root, projekt):
    seiten = seiten_aus_navjs(root)
    skip_classes = SKIP_CLASSES | projekt['skip_classes']
    eintraege = []

    for pi, s in enumerate(seiten):
        pfad = os.path.join(root, s['url'])
        if not os.path.exists(pfad):
            print(f"[WARN] fehlt: {s['url']}", file=sys.stderr)
            continue
        roh = open(pfad, encoding='utf-8').read()
        ex = Extractor(mode=s['mode'], skip_classes=skip_classes)
        ex.feed(roh)
        ex.close()
        n = 0
        zusatz = clip_eintraege(root) if s['url'] == 'clips.html' else []
        for e in list(ex.eintraege) + zusatz:
            if len(e['text']) < 40:      # blosse Zwischenueberschrift ohne Inhalt
                continue
            eintraege.append({'p': pi, 'a': e['anker'], 't': e['titel'], 'x': e['text']})
            n += 1
        print(f"  {s['url']:44s} {n:3d} Abschnitte")

    # Fingerabdruck ueber den *indexierten Inhalt*, nicht ueber die Rohdateien:
    # so meldet --check nur dann „veraltet", wenn sich am Fliesstext etwas
    # geaendert hat — nicht bei jeder Aenderung an Skripten oder Aufgaben.
    fingerprint = hashlib.sha1(
        repr([(s['url'], s['nr'], s['titel']) for s in seiten]).encode('utf-8') +
        repr([(e['p'], e['a'], e['t'], e['x']) for e in eintraege]).encode('utf-8')
    ).hexdigest()[:16]

    zeilen = []
    zeilen.append('// ─────────────────────────────────────────────────────────────')
    zeilen.append(f"//  {projekt['name']} — Suchindex  (GENERIERT, nicht von Hand aendern)")
    zeilen.append('//  Neu bauen:  python3 scripts/build-suchindex.py')
    zeilen.append('// ─────────────────────────────────────────────────────────────')
    zeilen.append('window.SUCHINDEX = {')
    zeilen.append(f'  fp: "{fingerprint}",')
    zeilen.append('  seiten: [')
    for s in seiten:
        zeilen.append('    {u:%s, nr:%s, t:%s},' % (js_string(s['url']), js_string(s['nr']), js_string(s['titel'])))
    zeilen.append('  ],')
    zeilen.append('  eintraege: [')
    for e in eintraege:
        zeilen.append('    {p:%d, a:%s, t:%s, x:%s},' % (e['p'], js_string(e['a']), js_string(e['t']), js_string(e['x'])))
    zeilen.append('  ]')
    zeilen.append('};')
    return '\n'.join(zeilen) + '\n', fingerprint, len(eintraege)


def aktuelle_fp(out):
    if not os.path.exists(out):
        return None
    m = re.search(r'fp:\s*"([0-9a-f]+)"', open(out, encoding='utf-8').read())
    return m.group(1) if m else None


def aktuelle_zahl(out):
    """Abschnitte im bestehenden Index — fuer den Vergleich im Trockenlauf."""
    if not os.path.exists(out):
        return None
    return len(re.findall(r'^\s*\{p:\d+,', open(out, encoding='utf-8').read(), re.M))


def main(argv):
    ap = argparse.ArgumentParser(
        prog='build-suchindex.py',
        description='Schneidet den Fliesstext der Seiten an den h2-Ankern in Abschnitte '
                    'und schreibt daraus suchindex.js. Laeuft in beiden TALS-Repos.',
        epilog='Ohne Schalter wird geschrieben.')
    modus = ap.add_mutually_exclusive_group()
    modus.add_argument('--check', action='store_true',
                       help='nur pruefen, nichts schreiben; Exit 1, wenn der Index veraltet ist '
                            '(so ruft der Pre-Flight das Skript auf)')
    modus.add_argument('--dry-run', action='store_true',
                       help='Trockenlauf: baut den Index und berichtet, schreibt aber nicht')
    ap.add_argument('--root', default=ROOT, metavar='PFAD',
                    help='Projektwurzel, um das Schwesterprojekt zu bauen (Standard: dieses Repo)')
    a = ap.parse_args(argv)

    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        ap.error(f'--root: kein Verzeichnis: {root}')

    projekt = projekt_erkennen(root)
    out = os.path.join(root, 'suchindex.js')
    print(f"Projekt: {projekt['name']}  ({root})")

    inhalt, fp, n = build(root, projekt)
    kb = len(inhalt.encode('utf-8')) / 1024
    alt_fp, alt_n = aktuelle_fp(out), aktuelle_zahl(out)

    if a.check:
        if alt_fp == fp:
            print(f"Suchindex aktuell ({n} Abschnitte).")
            return 0
        print("Suchindex VERALTET — neu bauen mit: python3 scripts/build-suchindex.py")
        return 1

    if a.dry_run:
        print(f"\n[Trockenlauf] nichts geschrieben: {n} Abschnitte, {kb:.0f} KB (fp {fp})")
        if alt_fp is None:
            print("  suchindex.js gibt es noch nicht — er wuerde neu angelegt.")
        elif alt_fp == fp:
            print("  Der bestehende Index ist Zeichen fuer Zeichen derselbe.")
        else:
            d = '' if alt_n is None else f", {n - alt_n:+d} Abschnitte"
            print(f"  Der Index wuerde sich aendern (bisher fp {alt_fp}{d}).")
        return 0

    open(out, 'w', encoding='utf-8').write(inhalt)
    print(f"\nsuchindex.js geschrieben: {n} Abschnitte, {kb:.0f} KB (fp {fp})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
