#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
#  TALS Mathe — Auffindbarkeit: Seiten-Metadaten, sitemap.xml, robots.txt
#
#  Schreibt in jede Seite einen generierten Kopfblock zwischen den Marken
#      <!-- SEO:ANFANG … -->  …  <!-- SEO:ENDE -->
#  (Beschreibung, canonical, Favicons, Open Graph, JSON-LD nach schema.org).
#  Der Block wird bei jedem Lauf ersetzt — von Hand aendert man ihn nie,
#  sondern die Tabelle SEITEN weiter unten.
#
#  Die JSON-LD-Daten folgen schema.org/LearningResource (LRMI). Die
#  RLP-Kompetenzen werden direkt aus der Seite gelesen (.rlp-kompetenzen li),
#  damit Metadaten und sichtbarer Inhalt nicht auseinanderlaufen.
#
#  Schwesterprojekt: TALS Physik hat dieselbe Mechanik (Commit fc4ed40).
#  Aenderungen an Aufbau oder Feldern gehoeren dort ebenfalls hin —
#  Eintrag in TODO-schwesterprojekt.md.
#
#  Aufruf vom Repo-Root:
#      python3 scripts/build-seo.py             # schreiben
#      python3 scripts/build-seo.py --check     # Gatter: Exit 1, wenn veraltet
#      python3 scripts/build-seo.py --dry-run   # Trockenlauf: zeigt, was sich
#                                               # aendern wuerde; Exit immer 0
#      python3 scripts/build-seo.py --dry-run --diff   # dazu die Zeilen selbst
#
#  --check und --dry-run unterscheiden sich in der Absicht: --check ist das
#  Gatter fuer den Pre-Flight und interessiert sich nur fuer den Exit-Code,
#  --dry-run ist zum Hinschauen, bevor man 58 Dateien anfasst.
#
#  Unbekannte Schalter brechen ab, statt durchzufallen. Frueher schrieb ein
#  `--help` die Metadaten, weil nur auf '--check' in argv geprueft wurde.
#
#  Achtung, zwei Laeufe: dateModified und lastmod kommen aus dem Git-Datum der
#  jeweiligen Datei. Ein Commit, der eine Seite anfasst, macht damit deren
#  eigenen Block um eine Generation veraltet. Nach dem Commit also noch einmal
#  laufen lassen und die Datumsaenderung mitcommitten — danach ist es stabil.
# ─────────────────────────────────────────────────────────────

import argparse
import difflib
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASIS = 'https://mathe.begreifbar.ch/'
SEITENNAME = 'Mathe begreifbar'
AUTOR = 'Raphael Arnold Kohler'
LIZENZ = 'https://creativecommons.org/licenses/by-nc/4.0/deed.de'
RLP = ('Rahmenlehrplan für die Berufsmaturität RLP-BM 2030, '
       'Gruppe Technik, Architektur, Life Sciences')
STAND = '2026-08-02'

# Footer jeder Seite (seit 10.10.2026 erzeugt wie der SEO-Kopf). Eine Version fuer das
# ganze Lehrmittel; Korrekturen aendern nur VERSION_STAND, eine Gruppe neuer
# Leitprogramme/Simulationen/Werkzeuge die Nummer (2.1, 2.2 …).
VERSION = '2.0'
VERSION_STAND = '10. Oktober 2026'          # Anzeigeform, nicht ISO
FUSS_UNTERTITEL = 'Lernmaterial für die Berufsmaturität Technik, Architektur, Life Sciences · RLP-BM 2030'

# Lerngebiete je Fachbereich — Quelle: index.html
GF = 'Grundlagenfach Mathematik'
SF = 'Schwerpunktfach Mathematik'
LG_G = {'1': 'Lerngebiet 1 Arithmetik/Algebra',
        '2': 'Lerngebiet 2 Gleichungen, Ungleichungen und Gleichungssysteme',
        '3': 'Lerngebiet 3 Funktionen',
        '4': 'Lerngebiet 4 Datenanalyse',
        '5': 'Lerngebiet 5 Geometrie'}
LG_S = {'1': 'Lerngebiet 1 Arithmetik/Algebra',
        '2': 'Lerngebiet 2 Gleichungen',
        '3': 'Lerngebiet 3 Funktionen',
        '4': 'Lerngebiet 4 Geometrie'}

# ── Seiten-Tabelle: hier wird gepflegt ───────────────────────────────
# beschreibung: 140–165 Zeichen, eigenstaendig lesbar, mit den Suchbegriffen,
#               die jemand tatsaechlich eingibt.
# themen:       Stichworte fuer schema.org/about
# titel:        nur setzen, wo der <title> der Seite mehrdeutig ist — «1.1
#               Grundlagen» gibt es im Grundlagen- UND im Schwerpunktfach.
# tg:           Teilgebiet fuer educationalAlignment; lg/fach werden aus dem
#               Dateinamen abgeleitet.
# ort:          zweite Footerzeile («Grundlagenfach · 2.1 Grundlagen»); fehlt sie, entfaellt die Zeile.
# fuss:         False fuer Seiten ohne Footer (mit Kommentar warum).
SEITEN = {
 'index.html': dict(
   typ='website',
   titel='Mathe begreifbar — interaktives Lehrmittel für die Berufsmaturität',
   beschreibung='Kostenloses interaktives Mathematik-Lehrmittel für die Berufsmaturität TALS nach RLP-BM 2030: Algebra, Gleichungen, Funktionen, Geometrie und Datenanalyse.',
   themen=['Mathematik', 'Berufsmaturität', 'RLP-BM 2030', 'Lehrmittel', 'Algebra', 'Funktionen', 'Geometrie']),
 'glossar.html': dict(
   ort='Nachschlagen · Glossar',
   typ='article', lrt='Glossar',
   titel='Glossar — mathematische Begriffe von A bis Z',
   beschreibung='Mathematik-Glossar der Berufsmaturität: die zentralen Begriffe von A bis Z kurz erklärt, jeweils mit Formel und Verweis auf die passende Themenseite.',
   themen=['Mathematik', 'Glossar', 'Fachbegriffe', 'Berufsmaturität']),
 'kompetenzen.html': dict(
   ort='Nachschlagen · Kompetenzmatrix',
   typ='article', lrt='Kompetenzraster',
   titel='Kompetenzmatrix — was der Lehrplan verlangt und wo du stehst',
   beschreibung='Die Kompetenzen des RLP-BM 2030 in Mathematik, getrennt nach Grundlagenfach und Schwerpunktfach: Lernmaterial, Prüfaufgaben in drei Stufen und Selbsteinschätzung.',
   themen=['Mathematik', 'Kompetenzen', 'RLP-BM 2030', 'Selbsteinschätzung', 'Berufsmaturität']),
 'clips.html': dict(
   ort='Nachschlagen · Clips',
   typ='article', lrt='Erklärclip',
   titel='Clips — kurze Animationen zu den Rechenwegen',
   beschreibung='Kurze Animationen der BM-Mathematik: Ein Clip baut einen Rechenweg Zeile für Zeile auf, mit Farbführung und Text zum Mitlesen. Nach Lerngebieten geordnet.',
   themen=['Mathematik', 'Erklärclip', 'Animation', 'Berufsmaturität', 'Rechenweg']),
 'leitprogramme.html': dict(
   ort='Nachschlagen · Leitprogramme',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramme — selbstständig durch ein Thema',
   beschreibung='Leitprogramme der BM-Mathematik: Ein Thema in Kapiteln zum selbstständigen Durcharbeiten, mit Vorwissenstest, Beispielen, Aufgaben und Gesamttest.',
   themen=['Mathematik', 'Leitprogramm', 'Selbststudium', 'Berufsmaturität']),
 'lernpfade.html': dict(
   ort='Nachschlagen · Lernpfade',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfade — Übungsaufgaben mit Lösungsweg',
   beschreibung='Lernpfade zur Mathematik der Berufsmaturität: Übungsaufgaben zu einem Teilgebiet in vier Stufen, je mit Resultat und ganzem Lösungsweg, auch als Aufgabenblatt.',
   themen=['Mathematik', 'Aufgaben mit Lösungen', 'Übungen', 'Berufsmaturität']),
 'simulationen.html': dict(
   ort='Nachschlagen · Simulationen',
   typ='article', lrt='Simulation',
   titel='Simulationen — Mathematik zum Beobachten und Verändern',
   beschreibung='Simulationen zur Mathematik der Berufsmaturität: eigene Seiten, an denen du ein Modell beobachtest und seine Grössen veränderst, verlinkt von den Themenseiten.',
   themen=['Mathematik', 'Simulation', 'Berufsmaturität']),
 'werkzeuge.html': dict(
   ort='Nachschlagen · Werkzeuge',
   typ='article', lrt='Werkzeug',
   titel='Werkzeuge — Mathematik üben und rechnen',
   beschreibung='Werkzeuge zur Mathematik der Berufsmaturität: Trainer mit Rückmeldung, Rechner für eigene Daten und gemischte Kurzserien mit Zeitlimit für beide Fächer.',
   themen=['Mathematik', 'Werkzeug', 'Übungen', 'Berufsmaturität']),
 'praesentationen.html': dict(
   ort='Nachschlagen · Präsentationen',
   typ='article', lrt='Präsentation',
   titel='Präsentationen — Foliensätze für den Unterricht',
   beschreibung='Präsentationen zur Mathematik der Berufsmaturität: Foliensätze für den Beamer, Schritt für Schritt mit bewegten Figuren und Aufgaben, verlinkt von den Themenseiten.',
   themen=['Mathematik', 'Präsentation', 'Unterricht', 'Berufsmaturität']),
 'praesentationen/einheitskreis.html': dict(
   ort='Präsentationen · Einheitskreis',
   typ='article', lrt='Präsentation',
   titel='Einheitskreis — Präsentation: von Bogenmass und Sinus bis zu elementaren Gleichungen',
   beschreibung='Foliensatz zum Einheitskreis in acht Themen: Bogenmass, Sinus, Cosinus, Tangens, Vorzeichen, Symmetrien, Umkehrung, spezielle Winkel und elementare Gleichungen.',
   themen=['Mathematik', 'Einheitskreis', 'Bogenmass', 'Sinus', 'Cosinus', 'Tangens', 'Trigonometrische Gleichungen', 'Präsentation']),
 'praesentationen/planimetrie.html': dict(
   ort='Präsentationen · Planimetrie kompakt',
   typ='article', lrt='Präsentation',
   titel='Planimetrie kompakt — Präsentation: Winkel, Dreiecke, Vierecke, Kreis und Strahlensätze',
   beschreibung='Foliensatz zur Planimetrie in 14 Themen: Winkel, besondere Linien und Kongruenz im Dreieck, Flächen der Vierecke, Kreis und Kreisteile, Streckung und Strahlensätze.',
   themen=['Mathematik', 'Planimetrie', 'Dreieck', 'Viereck', 'Kreis', 'Strahlensätze', 'Präsentation']),
 'praesentationen/rechtwinkliges-dreieck.html': dict(
   ort='Präsentationen · Das rechtwinklige Dreieck',
   typ='article', lrt='Präsentation',
   titel='Das rechtwinklige Dreieck — Präsentation: Thaleskreis, Pythagoras, Sinus, Cosinus, Tangens',
   beschreibung='Foliensatz zum rechtwinkligen Dreieck: Thaleskreis, Pythagoras, Kathetensatz und Höhensatz mit Scherungen bewiesen, dazu Sinus, Cosinus und Tangens mit Aufgaben.',
   themen=['Mathematik', 'Rechtwinkliges Dreieck', 'Thaleskreis', 'Satz des Pythagoras', 'Kathetensatz', 'Höhensatz', 'Sinus', 'Cosinus', 'Tangens', 'Präsentation']),
 'praesentationen/sinussatz-cosinussatz.html': dict(
   ort='Präsentationen · Sinussatz und Cosinussatz',
   typ='article', lrt='Präsentation',
   titel='Sinussatz und Cosinussatz — Präsentation: herleiten und den passenden Satz wählen',
   beschreibung='Foliensatz zum allgemeinen Dreieck: Sinussatz und Cosinussatz mit der Höhe herleiten und für SSS, SWS, WSW, SWW, SsW und sSw den passenden Satz mit Rechenweg wählen.',
   themen=['Mathematik', 'Sinussatz', 'Cosinussatz', 'Allgemeines Dreieck', 'Trigonometrie', 'Präsentation']),
 'praesentationen/terme-strukturen.html': dict(
   ort='Präsentationen · Terme und ihre Struktur',
   typ='article', lrt='Präsentation',
   titel='Terme und ihre Struktur — Präsentation: Termbaum, Flächenmodell, Faktorisieren und Bruchterme',
   beschreibung='Foliensatz zu Termen in zehn Themen: Termbaum und letzte Operation, Hierarchie, Flächenmodell, binomische Formeln, Faktorisieren, Kürzen und Bruchterme addieren.',
   themen=['Mathematik', 'Terme', 'Termbaum', 'Flächenmodell', 'Binomische Formeln', 'Faktorisieren', 'Kürzen', 'Bruchterme', 'Hauptnenner', 'Präsentation']),
 'praesentationen/potenzen.html': dict(
   ort='Präsentationen · Potenzen und Wurzeln',
   typ='article', lrt='Präsentation',
   titel='Potenzen und Wurzeln — Präsentation: Potenzgesetze, negative und rationale Exponenten',
   beschreibung='Präsentation zu Potenzen und Wurzeln: Potenzgesetze, negative und rationale Exponenten, Hierarchie der Operationen, Zehnerpotenzen und teilweises Radizieren.',
   themen=['Mathematik', 'Potenzgesetze', 'Negative Exponenten', 'Rationale Exponenten', 'Wurzeln', 'Hierarchie der Operationen', 'Wissenschaftliche Schreibweise', 'Teilweise radizieren', 'Präsentation']),
 'praesentationen/logarithmen.html': dict(
   ort='Präsentationen · Logarithmen',
   typ='article', lrt='Präsentation',
   titel='Logarithmen — Präsentation: Definition, Logarithmengesetze, Basiswechsel',
   beschreibung='Zehn Themen von der Frage nach dem Exponenten über die Logarithmengesetze am Rechenschieber bis zum Basiswechsel und zu logarithmischen Skalen, mit Reglern.',
   themen=['Mathematik', 'Logarithmus', 'Logarithmengesetze', 'Basiswechsel', 'Zehnerlogarithmus', 'Natürlicher Logarithmus', 'Rechenschieber', 'Logarithmische Skala', 'Präsentation']),
 'praesentationen/gleichungen-strategie.html': dict(
   ort='Präsentationen · Gleichungen: Typ erkennen, Weg wählen',
   typ='article', lrt='Präsentation',
   titel='Gleichungen: Typ erkennen, Weg wählen — Präsentation: Äquivalenzumformungen, Scheinlösungen, Strategien',
   beschreibung='Neun animierte Folien für den Beamer: Gleichung als Schnitt zweier Graphen, Äquivalenzumformungen, Scheinlösungen, Typ erkennen, Strategie wählen, Probe.',
   themen=['Mathematik', 'Gleichung', 'Äquivalenzumformung', 'Scheinlösung', 'Definitionsmenge', 'Lösungsmenge', 'Gleichungstyp', 'Substitution', 'Parameter', 'Präsentation']),
 'praesentationen/gleichungstypen.html': dict(
   ort='Präsentationen · Gleichungstypen',
   typ='article', lrt='Präsentation',
   titel='Gleichungstypen — Präsentation: Wurzel-, Bruch-, Exponential-, Betragsgleichungen, Ungleichungen',
   beschreibung='Foliensatz Gleichungstypen für den Beamer: Potenz-, Wurzel-, Bruch-, Exponential-, Logarithmus- und Betragsgleichungen, Ungleichungen mit Vorzeichentabelle.',
   themen=['Mathematik', 'Gleichungstypen', 'Wurzelgleichung', 'Bruchgleichung', 'Exponentialgleichung', 'Logarithmusgleichung', 'Betragsgleichung', 'Ungleichung', 'Vorzeichentabelle', 'Präsentation']),
 'praesentationen/funktionen-transformationen.html': dict(
   ort='Präsentationen · Funktionen und ihre Transformationen',
   typ='article', lrt='Präsentation',
   titel='Funktionen und ihre Transformationen — Präsentation: Grundfunktionen, Verschieben, Strecken, Spiegeln',
   beschreibung='Zwölf animierte Folien für den Beamer: Funktionsbegriff, acht Grundfunktionen, Verschieben, Strecken und Spiegeln, Schnittpunkte, Ungleichungen und Extremwerte.',
   themen=['Mathematik', 'Funktion', 'Definitionsmenge', 'Wertemenge', 'Grundfunktionen', 'Verschieben', 'Strecken und Spiegeln', 'Schnittpunkte', 'Extremwertaufgabe', 'Präsentation']),
 'praesentationen/potenz-wurzelfunktionen.html': dict(
   ort='Präsentationen · Potenz- und Wurzelfunktionen',
   typ='article', lrt='Präsentation',
   titel='Potenz- und Wurzelfunktionen — Präsentation: Hyperbeln, Symmetrie, Umkehrfunktion, Wurzelfunktionen',
   beschreibung='Zwölf Themen für den Beamer: Potenzfunktionen mit geraden, ungeraden und negativen Exponenten, Umkehrfunktion und Wurzelfunktionen, mit Reglern und Aufträgen.',
   themen=['Mathematik', 'Potenzfunktion', 'Hyperbel', 'Asymptote', 'Symmetrie', 'Umkehrfunktion', 'Wurzelfunktion', 'Definitionsmenge', 'Scheinlösung', 'Präsentation']),
 'praesentationen/polynomfunktionen.html': dict(
   ort='Präsentationen · Polynomfunktionen',
   typ='article', lrt='Präsentation',
   titel='Polynomfunktionen — Präsentation: Linearfaktoren, Nullstellen, Verlauf, Extrempunkte',
   beschreibung='Foliensatz zu Polynomfunktionen in elf Themen: Grad und Verlauf, Linearfaktoren, mehrfache Nullstellen, Symmetrie, Extremwerte, Polynomgleichungen, Anwendung.',
   themen=['Mathematik', 'Polynomfunktion', 'Linearfaktoren', 'Mehrfache Nullstellen', 'Symmetrie', 'Extrempunkte', 'Wertetabelle', 'Polynomgleichung', 'Präsentation']),
 'praesentationen/exponential-logarithmusfunktionen.html': dict(
   ort='Präsentationen · Exponential- und Logarithmusfunktionen',
   typ='article', lrt='Präsentation',
   titel='Exponential- und Logarithmusfunktionen — Präsentation: Wachstum, Zerfall, Zahl e, Umkehrfunktion',
   beschreibung='Animierte Folien zu Exponential- und Logarithmusfunktionen: Wachstum und Zerfall, Halbwertszeit, Zahl e, Sättigung, Umkehrfunktion und halblogarithmisches Bild.',
   themen=['Mathematik', 'Exponentialfunktion', 'Logarithmusfunktion', 'Wachstum und Zerfall', 'Halbwertszeit', 'Verdopplungszeit', 'Eulersche Zahl', 'Beschränktes Wachstum', 'Halblogarithmisch', 'Präsentation']),
 'praesentationen/trigonometrische-funktionen.html': dict(
   ort='Präsentationen · Trigonometrische Funktionen',
   typ='article', lrt='Präsentation',
   titel='Trigonometrische Funktionen — Präsentation: Sinus, Cosinus, Tangens, allgemeine Sinusfunktion',
   beschreibung='13 animierte Folien zu Sinus, Cosinus und Tangens: vom Einheitskreis zur Kurve, Amplitude, Periode, Verschiebung, harmonische Schwingung, Gleichung aus dem Graphen.',
   themen=['Mathematik', 'Sinusfunktion', 'Cosinusfunktion', 'Tangensfunktion', 'Bogenmass', 'Amplitude', 'Periode', 'Phasenverschiebung', 'Harmonische Schwingung', 'Präsentation']),
 'praesentationen/betragsfunktionen.html': dict(
   ort='Präsentationen · Betragsfunktionen',
   typ='article', lrt='Präsentation',
   titel='Betragsfunktionen — Präsentation: Betrag als Abstand, V mit Knick, Umklappen',
   beschreibung='Elf animierte Folien zu Betragsfunktionen: Betrag als Abstand, das V mit Knick, verschieben und strecken, Umklappen, Betragsgleichungen, Ungleichungen, Toleranz.',
   themen=['Mathematik', 'Betragsfunktion', 'Betrag', 'Abstand', 'Knick', 'Umklappen', 'Betragsgleichung', 'Betragsungleichung', 'Toleranz', 'Präsentation']),
 'praesentationen/raumgeometrie-grundlagen.html': dict(
   ort='Präsentationen · Raumgeometrie: sehen, skizzieren, abschätzen',
   typ='article', lrt='Präsentation',
   titel='Raumgeometrie: sehen, skizzieren, abschätzen — Präsentation: Schrägbild, Netz, Lagen und Winkel im Raum',
   beschreibung='Elf animierte Folien zur Raumgeometrie: Schrägbild, Netz, Lage von Geraden und Ebenen, Winkel im Raum, Stützdreieck, Skizze und Plausibilität, Cavalieri.',
   themen=['Mathematik', 'Raumgeometrie', 'Schrägbild', 'Würfelnetz', 'Windschief', 'Winkel im Raum', 'Stützdreieck', 'Plausibilität', 'Cavalieri', 'Präsentation']),
 'praesentationen/stereometrie.html': dict(
   ort='Präsentationen · Stereometrie',
   typ='article', lrt='Präsentation',
   titel='Stereometrie — Präsentation: Prisma, Zylinder, Pyramide, Kegel, Stumpf, Kugel',
   beschreibung='Dreizehn Themen zu Prisma, Zylinder, Pyramide, Kegel, Stumpf und Kugel: drehbare Körper, Abwicklungen, Cavalieri und Ähnlichkeit, je mit Auftrag und Lösung.',
   themen=['Mathematik', 'Stereometrie', 'Prisma', 'Zylinder', 'Pyramide', 'Kegel', 'Pyramidenstumpf', 'Kugel', 'Cavalieri', 'Präsentation']),
 'praesentationen/vektorgeometrie.html': dict(
   ort='Präsentationen · Vektorgeometrie',
   typ='article', lrt='Präsentation',
   titel='Vektorgeometrie — Präsentation: Vektoren, Skalarprodukt, Geraden und Ebenen',
   beschreibung='Animierter Foliensatz zur Vektorgeometrie: Komponenten, Betrag, Skalarprodukt, Winkel, Geraden und Ebenen in Parameterform, Schnittpunkt, Abstand, Durchstosspunkt.',
   themen=['Mathematik', 'Vektor', 'Skalarprodukt', 'Normalprojektion', 'Parametergleichung', 'Gerade', 'Ebene', 'Windschief', 'Durchstosspunkt', 'Präsentation']),
 'werkzeuge/notationstrainer.html': dict(
   ort='Werkzeuge · Notationstrainer',
   typ='article', lrt=['Werkzeug', 'Lernkartei'],
   titel='Notationstrainer — Definitions- und Lösungsmengen richtig aufschreiben',
   beschreibung='Lernkartei zur mathematischen Notation: Definitionsmenge von Bruchgleichungen, Lösungsmengen mit verschiedenen Grundmengen, Intervalle und Mengenschreibweise — mit drei Fächern zum Wiederholen.',
   themen=['Mathematik', 'Definitionsmenge', 'Lösungsmenge', 'Intervall', 'Grundmenge', 'Lernkartei']),
 'werkzeuge/strategietrainer.html': dict(
   ort='Werkzeuge · Strategietrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Strategietrainer — den passenden Lösungsschritt wählen',
   beschreibung='Strategietrainer zu Gleichungen, Bruchgleichungen, Faktorisieren, Bruchtermen und Gleichungssystemen: Du wählst den Schritt, das Werkzeug rechnet und begründet.',
   themen=['Mathematik', 'Gleichung', 'Bruchgleichung', 'Faktorisieren', 'Bruchterm', 'Gleichungssystem', 'Lösungsverfahren', 'Übung']),
 'werkzeuge/rechentrainer.html': dict(
   ort='Werkzeuge · Rechentrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Rechentrainer — Rechnen ohne Taschenrechner mit Fehlerdiagnose',
   beschreibung='Ohne Taschenrechner: Hierarchie der Operationen, Vorzeichen, Brüche, Dezimal und Prozent, Perioden, Zahlenmengen. Bei Fehlern nennt der Trainer den Denkfehler.',
   themen=['Mathematik', 'Hierarchie der Operationen', 'Vorzeichenregeln', 'Bruchrechnen', 'Prozent', 'Zahlenmengen', 'Übung']),
 'werkzeuge/einheitskreistrainer.html': dict(
   ort='Werkzeuge · Einheitskreistrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Einheitskreistrainer — exakte Werte, Bogenmass, Gleichungen und Symmetrien',
   beschreibung='Einheitskreis üben: Grad und Bogenmass, exakte Werte von sin, cos und tan, Gleichungen mit allen Lösungen, Symmetrien und Terme vereinfachen, mit Rückmeldung.',
   themen=['Mathematik', 'Einheitskreis', 'Bogenmass', 'Sinus', 'Cosinus', 'Tangens', 'Trigonometrische Gleichungen', 'Übung']),
 'werkzeuge/termtrainer.html': dict(
   ort='Werkzeuge · Termtrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Termtrainer — Terme umformen mit Formprüfung und Fehlerdiagnose',
   beschreibung='Termtrainer: Klammern auflösen, binomische Formeln, ausklammern, faktorisieren und Bruchterme kürzen — mit Prüfung der Form und Diagnose des Denkfehlers.',
   themen=['Mathematik', 'Terme', 'Binomische Formeln', 'Faktorisieren', 'Ausklammern', 'Bruchterm', 'Übung']),
 'werkzeuge/gesetzetrainer.html': dict(
   ort='Werkzeuge · Gesetzetrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Gesetzetrainer — Potenzen, Wurzeln und Logarithmen ohne Taschenrechner',
   beschreibung='Potenz-, Wurzel- und Logarithmengesetze ohne Taschenrechner üben, nach Bereich wählbar — mit Lösungsweg und der verwechselten Regel bei jedem Fehler.',
   themen=['Mathematik', 'Potenzgesetze', 'Wurzelgesetze', 'Logarithmengesetze', 'Rationale Exponenten', 'Basiswechsel', 'Übung']),
 'werkzeuge/systemtrainer.html': dict(
   ort='Werkzeuge · Systemtrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Systemtrainer — das Vorgehen bei linearen Gleichungssystemen üben',
   beschreibung='Lineare Gleichungssysteme mit zwei und drei Variablen Schritt für Schritt: Verfahren wählen, Gleichungen vorbereiten, anwenden, Lösungsfall deuten — das Werkzeug rechnet.',
   themen=['Mathematik', 'Lineare Gleichungssysteme', 'Einsetzverfahren', 'Additionsverfahren', 'Lösungsmenge', 'Übung']),
 'werkzeuge/winkeltrainer.html': dict(
   ort='Werkzeuge · Winkeltrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Winkeltrainer — fehlende Winkel bestimmen und begründen',
   beschreibung='Fehlende Winkel bestimmen und begründen: Scheitel-, Neben-, Stufen- und Wechselwinkel, Winkelsumme, Peripheriewinkel, Thales und regelmässige Vielecke.',
   themen=['Mathematik', 'Winkel', 'Winkelpaare', 'Winkelsumme', 'Peripheriewinkel', 'Vielecke', 'Übung']),
 'werkzeuge/kongruenztrainer.html': dict(
   ort='Werkzeuge · Kongruenztrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Kongruenztrainer — Kongruenzsätze erkennen und den passenden Satz wählen',
   beschreibung='Drei Stücke eines Dreiecks: Kongruenzsatz erkennen, entscheiden, ob kein, ein, zwei oder unendlich viele Dreiecke passen, und den Satz für die Rechnung wählen.',
   themen=['Mathematik', 'Kongruenzsätze', 'Dreieck', 'Sinussatz', 'Cosinussatz', 'Übung']),
 'werkzeuge/zehnerpotenztrainer.html': dict(
   ort='Werkzeuge · Zehnerpotenztrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Zehnerpotenztrainer — wissenschaftliche Notation, Vorsilben und Einheiten üben',
   beschreibung='Zahlen in wissenschaftlicher Notation schreiben, Summen mit verschiedenen Exponenten, Vorsilben, Zahlwörter und Flächen- und Volumeneinheiten umrechnen.',
   themen=['Mathematik', 'Zehnerpotenzen', 'Wissenschaftliche Notation', 'Vorsilben', 'Einheiten', 'Übung']),
 'werkzeuge/parametertrainer.html': dict(
   ort='Werkzeuge · Parametertrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Parametertrainer — für welche Werte keine, eine oder zwei Lösungen?',
   beschreibung='Quadratische Gleichungen mit Parameter: für welche Werte keine, eine oder zwei Lösungen? Diskriminante aufstellen, Grenzfall lösen, Bereich wählen, Sonderfall a = 0.',
   themen=['Mathematik', 'Quadratische Gleichungen', 'Diskriminante', 'Parameter', 'Parabel', 'Übung']),
 'werkzeuge/steckbrieftrainer.html': dict(
   ort='Werkzeuge · Steckbrieftrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Steckbrieftrainer — Funktionsgleichungen von Geraden und Parabeln aufstellen',
   beschreibung='Funktionsgleichungen aufstellen: Geraden aus Punkten, Steigung, parallel und senkrecht; Parabeln aus Scheitel, Nullstellen oder Punkten; Schnittpunkte und Abstand.',
   themen=['Mathematik', 'Lineare Funktionen', 'Quadratische Funktionen', 'Funktionsgleichung', 'Schnittpunkte', 'Übung']),
 'werkzeuge/kennzahlentrainer.html': dict(
   ort='Werkzeuge · Kennzahlentrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Kennzahlentrainer — Mittelwert, Median, Quartile und Boxplot üben',
   beschreibung='Mittelwert, Median, Quartile und Boxplot an Zufallsdaten üben, relative Häufigkeiten und Ausreisser bestimmen oder eigene Daten mit Rechenweg auswerten.',
   themen=['Mathematik', 'Mittelwert', 'Median', 'Quartile', 'Boxplot', 'Ausreisser', 'Übung']),
 'werkzeuge/parabeltrainer.html': dict(
   ort='Werkzeuge · Geraden- und Parabeltrainer',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Geraden- und Parabeltrainer — vom Graphen zur Gleichung und zurück',
   beschreibung='Geraden und Parabeln zeichnen aus Scheitel-, Produkt- oder Grundform und umgekehrt die Gleichung aus dem Graphen ablesen, Schritt für Schritt mit Rückmeldung.',
   themen=['Mathematik', 'Lineare Funktionen', 'Quadratische Funktionen', 'Parabel', 'Scheitelform', 'Steigung', 'Übung']),
 'werkzeuge/schraegbild-werkstatt.html': dict(
   ort='Werkzeuge · Schrägbild-Werkstatt',
   typ='article', lrt=['Werkzeug', 'Übung'],
   titel='Schrägbild-Werkstatt — Körper zeichnen, prüfen, drehen und abwickeln',
   beschreibung='Körper als Schrägbild oder in der Dreitafelprojektion selbst zeichnen und prüfen lassen, mit drehbarem 3D-Modell, Netz, Oberfläche, Volumen und Bastelbogen.',
   themen=['Mathematik', 'Schrägbild', 'Dreitafelprojektion', 'Körpernetz', 'Oberfläche', 'Volumen', 'Raumgeometrie', 'Übung']),
 'simulationen/boxplot.html': dict(
   ort='Simulationen · Boxplot',
   typ='article', lrt='Simulation',
   titel='Boxplot — Simulation: vom Punktdiagramm zu den fünf Zahlen',
   beschreibung='Werte verschieben und sehen, wie ein Boxplot entsteht: sortieren, Quartile ablesen, Box und Whisker — dazu Form der Verteilung, Ausreisser und Gruppenvergleich.',
   themen=['Mathematik', 'Boxplot', 'Quartile', 'Median', 'Quartilsdifferenz', 'Ausreisser', 'Simulation']),
 'simulationen/standardabweichung.html': dict(
   ort='Simulationen · Standardabweichung',
   typ='article', lrt='Simulation',
   titel='Standardabweichung — Simulation: von den Abweichungen zur Formel',
   beschreibung='Messwerte verschieben und sehen, woher die Standardabweichung kommt: Abweichungen, Quadrate als Flächen, Varianz, Wurzel — dazu Spannweite und Quartilsdifferenz.',
   themen=['Mathematik', 'Standardabweichung', 'Varianz', 'Streumasse', 'Quartilsdifferenz', 'Simulation']),
 'leitprogramme/potenzen.html': dict(
   ort='Leitprogramm · Potenzen',
   typ='article', lrt='Leitprogramm',
   # ausgeblendet seit 06.10.2026 (nur die Leitprogramme mit Kontrollfragen sind sichtbar)
   noindex=True,
   titel='Leitprogramm Potenzen — von ℕ über ℤ zu ℚ',
   beschreibung='Leitprogramm Potenzen: die Potenzregeln erst mit natürlichen, dann mit ganzen, dann mit rationalen Exponenten — und Wurzeln ganz ohne Wurzelgesetze.',
   themen=['Mathematik', 'Potenzen', 'Potenzgesetze', 'Wurzeln', 'Leitprogramm']),
 'leitprogramme/quadratische-gleichungen.html': dict(
   ort='Leitprogramm · Quadratische Gleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Quadratische Gleichungen — Wurzelziehen, Nullprodukt, Mitternachtsformel, Parameter',
   beschreibung='Leitprogramm zu den quadratischen Gleichungen nach RLP GF 2.2b: Wurzelziehen, Satz vom Nullprodukt und Faktorisieren, quadratische Ergänzung, Mitternachtsformel und Diskriminante, das passende Verfahren wählen und die Parameterdiskussion — mit Clips, einem Umformer zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Quadratische Gleichungen', 'Mitternachtsformel', 'Diskriminante', 'Parameterdiskussion', 'Leitprogramm']),
 'leitprogramme/gleichungssysteme.html': dict(
   ort='Leitprogramm · Lineare Gleichungssysteme',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Lineare Gleichungssysteme — Schnittpunkt, Einsetzen, Addieren, drei Variablen',
   beschreibung='Leitprogramm zu den linearen Gleichungssystemen nach RLP GF 2.3: die Lösung als Schnittpunkt, Einsetz-, Gleichsetz- und Additionsverfahren, keine oder unendlich viele Lösungen grafisch deuten und Systeme mit drei Variablen — mit Clips, einem Umformer zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Gleichungssysteme', 'Additionsverfahren', 'Einsetzverfahren', 'Lösungsmenge', 'Leitprogramm']),
 'leitprogramme/uebungspruefung-1.html': dict(
   ort='Leitprogramm · Übungsprüfung 1',
   typ='article', lrt='Leitprogramm',
   # ausgeblendet seit 06.10.2026 (nur die Leitprogramme mit Kontrollfragen sind sichtbar)
   noindex=True,
   titel='Übungsprüfung 1 — Arithmetik, Algebra, Gleichungen',
   beschreibung='Eine vollständige BM2-Übungsprüfung zu Arithmetik, Algebra und linearen Gleichungen: Prüfungsbogen, Musterlösung mit Punkteschlüssel und zu jeder der 26 Teilaufgaben ein vertonter Clip.',
   themen=['Mathematik', 'Übungsprüfung', 'Arithmetik', 'Algebra', 'Lineare Gleichungen', 'Leitprogramm']),
 'leitprogramme/trigo2.html': dict(
   fuss=False,  # eigener Seitenabschluss (.fuss-eigen) wie ein Pruefungsbogen; ausgeblendet (noindex)
   typ='article', lrt='Leitprogramm',
   # ausgeblendet seit 06.10.2026 (nur die Leitprogramme mit Kontrollfragen sind sichtbar)
   noindex=True,
   titel='Trigonometrie — Definitionen, Identitäten und Einheitskreis',
   beschreibung='Ein Prüfungsbogen zur Trigonometrie mit vollständiger Musterlösung: Sinus, Cosinus und Tangens am rechtwinkligen Dreieck, Kofunktion und trigonometrischer Pythagoras, Fehlersuche an einer Ballonaufgabe und Winkel am Einheitskreis — zu jeder der 9 Teilaufgaben ein vertonter Clip.',
   themen=['Mathematik', 'Trigonometrie', 'Einheitskreis', 'Übungsprüfung', 'Leitprogramm']),
 'leitprogramme/quadratische-funktionen.html': dict(
   ort='Leitprogramm · Quadratische Funktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Quadratische Funktionen — lesen, umformen, aufstellen, optimieren',
   beschreibung='Leitprogramm zu den quadratischen Funktionen nach RLP GF 3.3: Scheitelform lesen, zwischen den drei Formen wechseln, Nullstellen und Scheitel berechnen, Funktionsgleichungen aufstellen und Extremwertaufgaben lösen — mit Clips, Erkundungen und Selbsttests.',
   themen=['Mathematik', 'Quadratische Funktionen', 'Parabel', 'Scheitelform', 'Extremwertaufgaben', 'Leitprogramm']),
 'leitprogramme/lineare-funktionen.html': dict(
   ort='Leitprogramm · Lineare Funktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Lineare Funktionen — lesen, messen, unterscheiden, aufstellen',
   beschreibung='Leitprogramm zu den linearen Funktionen nach RLP GF 3.2: Steigung und y-Achsenabschnitt aus Gleichung und Graph lesen, das Steigungsdreieck und die Nullstelle, Typen und Lagebeziehungen, die Geradengleichung aufstellen — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Lineare Funktionen', 'Gerade', 'Steigung', 'Achsenabschnitt', 'Leitprogramm']),
 'leitprogramme/potenz-wurzelfunktionen.html': dict(
   ort='Leitprogramm · Potenz- und Wurzelfunktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Potenz- und Wurzelfunktionen — formen, verschieben, umkehren',
   beschreibung='Leitprogramm zu den Potenz- und Wurzelfunktionen nach RLP SP 3.2: der Exponent und die Symmetrie, Hyperbeln mit ihren Asymptoten, Verschieben und Strecken, die Wurzelfunktion als Umkehrfunktion der Potenzfunktion und ihre Definitionsmenge — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Potenzfunktionen', 'Wurzelfunktionen', 'Umkehrfunktion', 'Hyperbel', 'Leitprogramm']),
 'leitprogramme/polynomfunktionen.html': dict(
   ort='Leitprogramm · Polynomfunktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Polynomfunktionen — Nullstellen, Verlauf, Hoch- und Tiefpunkte',
   beschreibung='Leitprogramm zu den Polynomfunktionen nach RLP SP 3.3: Linearfaktoren und Nullstellen, mehrfache Nullstellen am Graphen, der Globalverlauf aus Grad und Leitkoeffizient, Nullstellen berechnen sowie Hoch- und Tiefpunkte lokal und absolut — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Polynomfunktionen', 'Linearfaktor', 'Nullstellen', 'Extremwerte', 'Leitprogramm']),
 'leitprogramme/exp-log-funktionen.html': dict(
   ort='Leitprogramm · Exponential- und Logarithmusfunktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Exponential- und Logarithmusfunktionen — Wachstum, Zerfall, Sättigung, Umkehrung',
   beschreibung='Leitprogramm zu den Exponential- und Logarithmusfunktionen nach RLP SP 3.4: der Graph von aˣ, Wachstum und Zerfall mit Prozent, Verdopplungs- und Halbwertszeit, e-Funktion und Basiswechsel, Sättigungsprozesse und die Logarithmusfunktion als Umkehrfunktion — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Exponentialfunktion', 'Logarithmusfunktion', 'Wachstum', 'Zerfall', 'Leitprogramm']),
 'leitprogramme/trigonometrische-funktionen.html': dict(
   ort='Leitprogramm · Trigonometrische Funktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Trigonometrische Funktionen — Einheitskreis, Periode, Symmetrie, Parameter',
   beschreibung='Leitprogramm zu den trigonometrischen Funktionen nach RLP SP 3.5: Sinus und Cosinus vom Einheitskreis zur Kurve, Periode und Symmetrie, die Tangenskurve mit ihren Polen, Amplitude, Periode und Verschiebung von y = a·sin(b(x − u)) + v und alle Lösungen von sin x = c über die Symmetrie — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Trigonometrische Funktionen', 'Sinusfunktion', 'Einheitskreis', 'Periode', 'Leitprogramm']),
 'leitprogramme/planimetrie.html': dict(
   ort='Leitprogramm · Planimetrie',
   typ='article', lrt='Leitprogramm',
   # abgelöst am 08.10.2026 durch je ein Leitprogramm zu 5.2a–d (seit 30.11.2026 nicht mehr verlinkt)
   noindex=True,
   titel='Leitprogramm Planimetrie — Dreiecke, Vierecke, Kreis und Ähnlichkeit',
   beschreibung='Leitprogramm zur Planimetrie nach RLP GF 5.2: Dreiecke beschreiben und ihre Elemente, Dreiecksfläche und zugehörige Höhe, Vierecke mit Mittellinie und Pythagoras, Kreis und Kreisteile, zentrische Streckung, Ähnlichkeit und Strahlensätze — mit Clips, einem Geometrie-Arbeitsbereich zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Planimetrie', 'Dreieck', 'Kreis', 'Ähnlichkeit', 'Leitprogramm']),
 'leitprogramme/arithmetik-grundlagen.html': dict(
   ort='Leitprogramm · Terme lesen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Terme lesen — Hierarchie, Struktur, Rechengesetze',
   beschreibung='Leitprogramm zu Termen nach RLP GF 1.1: Hierarchie der Operationen, Hauptoperation, Strukturbaum, Termwert berechnen und Rechengesetze — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Term', 'Hauptoperation', 'Strukturbaum', 'Rechengesetze', 'Leitprogramm']),
 'leitprogramme/zehnerpotenzen-quadratwurzeln.html': dict(
   ort='Leitprogramm · Zehnerpotenzen und Quadratwurzeln',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Zehnerpotenzen und Quadratwurzeln — wissenschaftliche Notation, Potenz- und Wurzelgesetze',
   beschreibung='Leitprogramm zu Zehnerpotenzen und Quadratwurzeln nach RLP GF 1.4: wissenschaftliche Notation, Potenzgesetze, Quadratwurzeln, Wurzelgesetze und Hierarchie der Operationen — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Zehnerpotenzen', 'Wissenschaftliche Notation', 'Potenzgesetze', 'Quadratwurzeln', 'Leitprogramm']),
 'leitprogramme/algebraische-terme.html': dict(
   ort='Leitprogramm · Algebraische Terme',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Algebraische Terme — Klammern, Binome, Faktorisieren, Bruchterme',
   beschreibung='Leitprogramm zu den algebraischen Termen nach RLP GF 1.3: Klammern auflösen, binomische Formeln, Faktorisieren und Bruchterme — mit Clips, einem Umformer zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Terme umformen', 'Binomische Formeln', 'Faktorisieren', 'Bruchterme', 'Leitprogramm']),
 'leitprogramme/zahlen-grundoperationen.html': dict(
   ort='Leitprogramm · Zahlen und Grundoperationen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Zahlen und Grundoperationen — Zahlenmengen, Intervalle, Vorzeichen, Hierarchie',
   beschreibung='Leitprogramm zu Zahlen und Grundoperationen nach RLP GF 1.2: Zahlenmengen, Bruch–Dezimalzahl–Prozent, Runden, Intervalle, Vorzeichen, Betrag und Hierarchie der Operationen — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Zahlenmengen', 'Intervall', 'Betrag', 'Hierarchie der Operationen', 'Leitprogramm']),
 'leitprogramme/datenanalyse-grundlagen.html': dict(
   ort='Leitprogramm · Datenanalyse: Grundlagen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Datenanalyse: Grundlagen — Stichprobe, Rangliste, Tabellenkalkulation, Datenqualität',
   beschreibung='Leitprogramm zu den Grundlagen der Datenanalyse nach RLP GF 4.1: Grundgesamtheit und Stichprobe, Urliste und Rangliste, Formeln der Tabellenkalkulation und Datenqualität beurteilen — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Datenanalyse', 'Stichprobe', 'Rangliste', 'Tabellenkalkulation', 'Datenqualität', 'Leitprogramm']),
 'leitprogramme/geometrie-grundlagen.html': dict(
   ort='Leitprogramm · Geometrie: Grundlagen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Geometrie: Grundlagen — Winkelpaare, Grad und Radiant, Skizze, Plausibilität',
   beschreibung='Leitprogramm zu den Grundlagen der Geometrie nach RLP GF 5.1: Winkelpaare an Geraden und Parallelen, Grad und Radiant umrechnen, vom Text zur Skizze und Resultate auf Plausibilität prüfen — mit Clips, Arbeitsbereichen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Geometrie', 'Winkelpaare', 'Radiant', 'Skizze', 'Plausibilität', 'Leitprogramm']),
 'leitprogramme/diagramme.html': dict(
   ort='Leitprogramm · Diagramme',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Diagramme — Histogramm, Boxplot, Streudiagramm',
   beschreibung='Leitprogramm zu den Diagrammen nach RLP GF 4.2: Häufigkeiten, Balken- und Kuchendiagramm, Klassen und Histogramm, Form einer Verteilung, Boxplot und Streudiagramm — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Datenanalyse', 'Histogramm', 'Boxplot', 'Streudiagramm', 'Häufigkeit', 'Leitprogramm']),
 'leitprogramme/terme-strukturen.html': dict(
   ort='Leitprogramm · Struktur-Blick auf Terme',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Struktur-Blick auf Terme — Strukturen erkennen und nutzen',
   beschreibung='Leitprogramm zu den Termstrukturen nach RLP SP 1.1: erkennen, was sich verteilt, Bausteine in Binomen mit zwei Variablen sehen, geschickt rechnen und Bruchterme und Doppelbrüche nach Fahrplan umformen — mit Clips, Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Termstruktur', 'Binomische Formeln', 'Rechenvorteil', 'Doppelbruch', 'Leitprogramm']),
 'leitprogramme/gleichungen-grundlagen.html': dict(
   ort='Leitprogramm · Gleichungen: Grundlagen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Gleichungen: Grundlagen – Lösung, Probe, Äquivalenz, Formulieren',
   beschreibung='Gleichungen von Grund auf: Lösung und Probe, Äquivalenzumformungen, Gleichungstypen, Sachverhalte als Gleichung, Ungleichung oder Gleichungssystem formulieren — mit Clips, Waage, Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Gleichung', 'Lösungsmenge', 'Probe', 'Äquivalenzumformung', 'Scheinlösung', 'Leitprogramm']),
 'leitprogramme/masszahlen.html': dict(
   ort='Leitprogramm · Datenanalyse: Masszahlen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Datenanalyse: Masszahlen',
   beschreibung='Leitprogramm zu den Masszahlen der Datenanalyse: Mittelwert, Median, Modus, Quartile, Quartilsdifferenz und Standardabweichung berechnen, mit der Tabellenkalkulation prüfen und passend wählen — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Mittelwert', 'Median', 'Modus', 'Quartilsdifferenz', 'Standardabweichung', 'Leitprogramm']),
 'leitprogramme/logarithmen.html': dict(
   ort='Leitprogramm · Logarithmen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Logarithmen — gesuchter Exponent, Logarithmengesetze, Basiswechsel',
   beschreibung='Logarithmen selbstständig erarbeiten: der Logarithmus als gesuchter Exponent, Logarithmen ohne Rechner, Logarithmengesetze und Basiswechsel — mit Clips, Simulationen, einem Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Logarithmus', 'Logarithmengesetze', 'Basiswechsel', 'Zehnerlogarithmus', 'natürlicher Logarithmus', 'Leitprogramm']),
 'lernpfade/zahlen-grundoperationen.html': dict(
   ort='Lernpfad · 1.2 Zahlen und zugehörige Grundoperationen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Zahlen und zugehörige Grundoperationen (GF 1.2): Aufgaben mit Lösungsweg',
   beschreibung='40 Übungsaufgaben mit Lösungsweg zu Zahlen: Zahlenmengen, Prozent, periodische Dezimalzahlen, Betrag, Runden, Intervalle, Vorzeichen und Bruchrechnen.',
   themen=['Zahlenmengen', 'Bruchrechnen', 'Prozentrechnen', 'periodische Dezimalzahl', 'Betrag', 'Intervall', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/zehnerpotenzen-quadratwurzeln.html': dict(
   ort='Lernpfad · 1.4 Zehnerpotenzen und Quadratwurzeln',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Zehnerpotenzen und Quadratwurzeln (GF 1.4): Aufgaben mit Lösungsweg',
   beschreibung='41 Übungsaufgaben mit Lösungsweg zu Potenzgesetzen mit ganzen Exponenten, wissenschaftlicher Schreibweise, Vorsätzen, Quadratwurzeln und Rechenreihenfolge.',
   themen=['Potenzgesetze', 'Zehnerpotenzen', 'wissenschaftliche Schreibweise', 'Quadratwurzeln', 'teilweise radizieren', 'Hierarchie der Operationen', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/algebraische-terme.html': dict(
   ort='Lernpfad · 1.3 Grundoperationen mit algebraischen Termen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundoperationen mit algebraischen Termen (GF 1.3): Aufgaben mit Lösungsweg',
   beschreibung='45 Übungsaufgaben mit Lösungsweg zu Termen: ausmultiplizieren, binomische Formeln, faktorisieren, Bruchterme kürzen und addieren, Doppelbrüche.',
   themen=['Terme vereinfachen', 'binomische Formeln', 'Faktorisieren', 'Zweiklammersatz', 'Bruchterme', 'Doppelbrüche', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/arithmetik-grundlagen.html': dict(
   ort='Lernpfad · 1.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (GF 1.1): Aufgaben mit Lösungsweg',
   beschreibung='26 Übungsaufgaben mit Lösungsweg zur Struktur von Termen: Hauptoperation, Klammern, Einsetzen, erlaubte Werte, Rechengesetze, gleichwertige Terme.',
   themen=['Term', 'Hauptoperation', 'Strukturbaum', 'Klammern', 'Definitionsmenge', 'gleichwertige Terme', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/lineare-quadratische-gleichungen.html': dict(
   ort='Lernpfad · 2.2 Lineare und quadratische Gleichungen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Lineare und quadratische Gleichungen (GF 2.2): Aufgaben mit Lösungsweg',
   beschreibung='52 Übungsaufgaben mit Lösungsweg zu linearen und quadratischen Gleichungen: Parameter, Diskriminante, Bruchgleichungen, Ungleichungen, Textaufgaben.',
   themen=['lineare Gleichung', 'quadratische Gleichung', 'Diskriminante', 'Parameter', 'Bruchgleichung', 'Satz von Vieta', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/gleichungssysteme.html': dict(
   ort='Lernpfad · 2.3 Lineare Gleichungssysteme',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Lineare Gleichungssysteme (GF 2.3): Aufgaben mit Lösungsweg',
   beschreibung='38 Übungsaufgaben mit Lösungsweg zu linearen Gleichungssystemen: rechnerisch und grafisch lösen, Sonderfälle, Parameter, drei Variablen, Textaufgaben.',
   themen=['lineares Gleichungssystem', 'Einsetzverfahren', 'Additionsverfahren', 'Lösungsmenge', 'Parameter', 'drei Unbekannte', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/gleichungen-grundlagen.html': dict(
   ort='Lernpfad · 2.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (GF 2.1): Aufgaben mit Lösungsweg',
   beschreibung='35 Übungsaufgaben mit Lösungsweg zu den Grundlagen der Gleichungen: Ansatz aufstellen, Äquivalenz, Typ und Lösungsmenge, Probe, Formeln umstellen.',
   themen=['Gleichung aufstellen', 'Äquivalenzumformung', 'Lösungsmenge', 'Definitionsmenge', 'Formel umstellen', 'Ungleichung', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/funktionen-grundlagen.html': dict(
   ort='Lernpfad · 3.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (GF 3.1): Aufgaben mit Lösungsweg',
   beschreibung='44 Übungsaufgaben mit Lösungsweg zu den Grundlagen der Funktionen: Definitions- und Wertemenge, Graphen und Tabellen lesen, Schreibweisen, Schnittpunkte.',
   themen=['Funktion', 'Definitionsmenge', 'Wertemenge', 'Funktionsgraph', 'Nullstelle', 'Schnittpunkt', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/lineare-funktionen.html': dict(
   ort='Lernpfad · 3.2 Lineare Funktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Lineare Funktionen (GF 3.2): Aufgaben mit Lösungsweg',
   beschreibung='37 Übungsaufgaben mit Lösungsweg zu linearen Funktionen: Geraden zeichnen, Steigung und Achsenabschnitt deuten, Gleichungen aufstellen, Tarife vergleichen.',
   themen=['lineare Funktion', 'Gerade', 'Steigung', 'Achsenabschnitt', 'Geradengleichung', 'parallel und senkrecht', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/datenanalyse-grundlagen.html': dict(
   ort='Lernpfad · 4.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (GF 4.1): Aufgaben mit Lösungsweg',
   beschreibung='25 Übungsaufgaben mit Lösungsweg zur Datenanalyse: Grundbegriffe, Rang, Häufigkeiten, Formeln der Tabellenkalkulation, Datengewinnung und Datenqualität.',
   themen=['Grundgesamtheit', 'Stichprobe', 'Urliste und Rang', 'Merkmalstypen', 'Tabellenkalkulation', 'Datenqualität', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/masszahlen.html': dict(
   ort='Lernpfad · 4.3 Masszahlen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Masszahlen (GF 4.3): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Masszahlen: 37 Aufgaben mit 109 Teilaufgaben zu Mittelwert, Median, Modus, Quartilen und Standardabweichung, je mit Resultat und Lösungsweg.',
   themen=['Mittelwert', 'Median', 'Modus', 'Quartilsdifferenz', 'Standardabweichung', 'Ausreisser', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/quadratische-funktionen.html': dict(
   ort='Lernpfad · 3.3 Quadratische Funktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Quadratische Funktionen (GF 3.3): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Quadratische Funktionen: 42 Aufgaben mit 121 Teilaufgaben und Lösungsweg zu Scheitelform, Nullstellen, Tangenten, Parabelgleichung und Extremwerten.',
   themen=['Parabel', 'Scheitelform', 'Nullstellen', 'Diskriminante', 'Parabelgleichung aufstellen', 'Extremwertaufgaben', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/diagramme.html': dict(
   ort='Lernpfad · 4.2 Diagramme',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Diagramme (GF 4.2): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad 4.2 Diagramme: 33 Aufgaben mit 103 Teilaufgaben zu Balken- und Kuchendiagramm, Histogramm, Boxplot und Streudiagramm, mit ganzem Lösungsweg.',
   themen=['Histogramm', 'Boxplot', 'Kuchendiagramm', 'Streudiagramm', 'Klassenbreite', 'irreführende Diagramme', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/geometrie-grundlagen.html': dict(
   ort='Lernpfad · 5.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (GF 5.1): Aufgaben mit Lösungsweg',
   beschreibung='Grundlagen der Geometrie üben: 25 Aufgaben mit 80 Teilaufgaben zu Skizze, Plausibilität, Grad, Radiant und Winkelpaaren, mit Resultat und Lösungsweg.',
   themen=['Bogenmass', 'Grad und Radiant umrechnen', 'Winkelarten', 'Winkelpaare', 'geometrische Skizze', 'Plausibilität', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/einheitskreis.html': dict(
   ort='Lernpfad · 5.4 Einheitskreis',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Einheitskreis (GF 5.4): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Einheitskreis: 35 Aufgaben mit 113 Teilaufgaben und Lösungsweg zu Sinus, Cosinus und Tangens, Bogenmass, exakten Werten und Symmetrien.',
   themen=['Einheitskreis', 'Bogenmass', 'exakte Werte', 'Quadranten', 'Arkusfunktionen', 'trigonometrischer Pythagoras', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/planimetrie.html': dict(
   ort='Lernpfad · 5.2 Planimetrie',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Planimetrie (GF 5.2): Aufgaben mit Lösungsweg',
   beschreibung='50 Aufgaben mit 134 Teilaufgaben zur Planimetrie: Winkel, Dreiecke, Vierecke, Kreisteile, Strahlensätze und Ähnlichkeit, mit Resultat und Lösungsweg.',
   themen=['Planimetrie', 'Kreisteile', 'Strahlensatz', 'Ähnlichkeit', 'Satz des Pythagoras', 'Satz des Thales', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/trigonometrische-berechnungen.html': dict(
   ort='Lernpfad · 5.3 Trigonometrische Berechnungen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Trigonometrische Berechnungen (GF 5.3): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad zu trigonometrischen Berechnungen: 39 Aufgaben mit 105 Teilaufgaben und Lösungsweg zu Sinus, Cosinus, Tangens, Sinussatz, Cosinussatz und Fläche.',
   themen=['Trigonometrie', 'Sinussatz', 'Cosinussatz', 'rechtwinkliges Dreieck', 'Dreiecksfläche', 'Höhenwinkel', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/trigonometrische-gleichungen.html': dict(
   ort='Lernpfad · 5.5 Trigonometrische Gleichungen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Trigonometrische Gleichungen (GF 5.5): Aufgaben mit Lösungsweg',
   beschreibung='29 Aufgaben mit Lösungsweg zu trigonometrischen Gleichungen: zweite Lösung am Einheitskreis, exakte Werte, Rechner, Bogenmass, Intervalle und Anwendungen.',
   themen=['trigonometrische Gleichung', 'zweite Lösung', 'Einheitskreis', 'Arkusfunktion', 'Lösungsmenge', 'Bogenmass', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/terme-strukturen.html': dict(
   ort='Lernpfad · 1.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (SP 1.1): Aufgaben mit Lösungsweg',
   beschreibung='33 Übungsaufgaben zu Termen im Schwerpunktfach: Struktur erkennen, faktorisieren, Bruchterme kürzen und addieren, Doppelbrüche. Mit Resultat und Lösungsweg.',
   themen=['Terme umformen', 'Faktorisieren', 'Binomische Formeln', 'Bruchterme', 'Doppelbruch', 'Ausklammern', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/potenzen.html': dict(
   ort='Lernpfad · 1.2 Potenzen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Potenzen (SP 1.2): Aufgaben mit Lösungsweg',
   beschreibung='Übungsaufgaben zu Potenzen und Wurzeln in vier Stufen: Potenzgesetze, rationale Exponenten, Wurzelterme, Zehnerpotenzen und Rechenreihenfolge, mit Lösungsweg.',
   themen=['Potenzgesetze', 'Wurzeln', 'rationale Exponenten', 'wissenschaftliche Schreibweise', 'Nenner rational machen', 'Hierarchie der Operationen', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/gleichungen-strategie.html': dict(
   ort='Lernpfad · 2.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (SP 2.1): Aufgaben mit Lösungsweg',
   beschreibung='36 Übungsaufgaben zu Gleichungen: Typ erkennen, Definitionsmenge bestimmen, Lösungsweg wählen, Scheinlösungen finden, Probe machen. Mit allen Lösungswegen.',
   themen=['Gleichungstyp', 'Definitionsmenge', 'Äquivalenzumformung', 'Scheinlösung', 'Substitution', 'Gleichung mit Parameter', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/gleichungen.html': dict(
   ort='Lernpfad · 2.2 Gleichungstypen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Gleichungstypen (SP 2.2): Aufgaben mit Lösungsweg',
   beschreibung='56 Übungsaufgaben mit Lösungsweg zu Potenz-, Wurzel-, Bruch-, Exponential-, Logarithmus-, Betrags- und Polynomgleichungen und zu Ungleichungen, für die BM.',
   themen=['Wurzelgleichung', 'Bruchgleichung', 'Exponentialgleichung', 'Logarithmusgleichung', 'Betragsgleichung', 'Ungleichung', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/funktionen-transformationen.html': dict(
   ort='Lernpfad · 3.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (SP 3.1): Aufgaben mit Lösungsweg',
   beschreibung='46 Übungsaufgaben zu Funktionen und Transformationen (SP 3.1): Graph und Gleichung, Schnittpunkte, Extremwertaufgaben und Abbildungen, mit ganzem Lösungsweg.',
   themen=['Funktionsgraph', 'Transformationen', 'Schnittpunkte', 'Extremwertaufgaben', 'Asymptoten', 'Ungleichungen am Graphen', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/potenz-wurzelfunktionen.html': dict(
   ort='Lernpfad · 3.2 Potenz- und Wurzelfunktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Potenz- und Wurzelfunktionen (SP 3.2): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Potenz- und Wurzelfunktionen: 39 Aufgaben zu Graphen, Asymptoten, Umkehrfunktion, Definitions- und Wertemenge, mit Resultat und Lösungsweg.',
   themen=['Potenzfunktion', 'Wurzelfunktion', 'Umkehrfunktion', 'Definitionsmenge und Wertemenge', 'Hyperbel und Asymptoten', 'Umkehrbarkeit', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/exponential-logarithmusfunktionen.html': dict(
   ort='Lernpfad · 3.4 Exponential- und Logarithmusfunktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Exponential- und Logarithmusfunktionen (SP 3.4): Aufgaben mit Lösungsweg',
   beschreibung='Exponential- und Logarithmusfunktionen üben: 49 Aufgaben mit Lösungsweg zu Graphen, Wachstum, Zerfall, Sättigung, e-Funktion, Basiswechsel und Umkehrfunktion.',
   themen=['Exponentialfunktion', 'Logarithmusfunktion', 'Wachstum und Zerfall', 'Halbwertszeit', 'Sättigung', 'e-Funktion', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/trigonometrische-funktionen.html': dict(
   ort='Lernpfad · 3.5 Trigonometrische Funktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Trigonometrische Funktionen (SP 3.5): Aufgaben mit Lösungsweg',
   beschreibung='Übungsaufgaben zu Sinus, Cosinus und Tangens: Einheitskreis, Graphen zeichnen und lesen, Schwingungen, Gleichungen. Mit Resultat und ganzem Lösungsweg.',
   themen=['Sinusfunktion', 'Cosinusfunktion', 'Tangensfunktion', 'Amplitude und Periode', 'harmonische Schwingung', 'trigonometrische Gleichungen', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/polynomfunktionen.html': dict(
   ort='Lernpfad · 3.3 Polynomfunktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Polynomfunktionen (SP 3.3): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Polynomfunktionen: 39 Aufgaben zu Linearfaktoren, mehrfachen Nullstellen, Verlauf des Graphen und Extrempunkten, jede mit Resultat und Lösungsweg.',
   themen=['Polynomfunktion', 'Linearfaktoren', 'mehrfache Nullstellen', 'Verlauf des Graphen', 'Hochpunkt und Tiefpunkt', 'Extremwertaufgabe', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/betragsfunktionen.html': dict(
   ort='Lernpfad · 3.6 Betragsfunktionen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Betragsfunktionen (SP 3.6): Aufgaben mit Lösungsweg',
   beschreibung='Betragsfunktionen üben: 32 Aufgaben mit 79 Teilaufgaben zu Knickpunkt, |f(x)|, abschnittsweisen Termen, Gleichungen und Ungleichungen, mit Lösungsweg.',
   themen=['Betragsfunktion', 'Knickpunkt', 'abschnittsweise definierte Funktion', 'Betragsgleichung', 'Betragsungleichung', 'Betrag einer Funktion', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/raumgeometrie-grundlagen.html': dict(
   ort='Lernpfad · 4.1 Grundlagen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Grundlagen (SP 4.1): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad zu den Grundlagen der Raumgeometrie: Aufgaben mit Lösungsweg zu Schrägbild, Netz, Lage, Winkeln im Raum, Plausibilität und Satz von Cavalieri.',
   themen=['Raumgeometrie', 'Schrägbild', 'Netz', 'Stützdreieck', 'Winkel zwischen Gerade und Ebene', 'Satz von Cavalieri', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/ebenen.html': dict(
   ort='Lernpfad · 4.3d Ebenen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Ebenen (SP 4.3d): Aufgaben mit Lösungsweg',
   beschreibung='Ebenen im Raum üben: 26 Aufgaben zu Parametergleichung, Punktprobe, Durchstosspunkt, Lage und Schnittgerade, je mit Resultat und vollständigem Lösungsweg.',
   themen=['Ebene', 'Parametergleichung', 'Punktprobe', 'Durchstosspunkt', 'Schnittgerade', 'Spannvektoren', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/vektorgeometrie.html': dict(
   ort='Lernpfad · 4.3 Zwei- und dreidimensionale Vektorgeometrie',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Zwei- und dreidimensionale Vektorgeometrie (SP 4.3): Aufgaben mit Lösungsweg',
   beschreibung='Aufgaben zur Vektorgeometrie im Schwerpunktfach der BM: Vektoren, Polarform, Linearkombination, Skalarprodukt, Geraden und Abstände, mit ganzem Lösungsweg.',
   themen=['Vektorgeometrie', 'Skalarprodukt', 'Linearkombination', 'Parametergleichung der Geraden', 'Polarkoordinaten', 'Abstand Punkt Gerade', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/stereometrie.html': dict(
   ort='Lernpfad · 4.2 Stereometrie',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Stereometrie (SP 4.2): Aufgaben mit Lösungsweg',
   beschreibung='Lernpfad Stereometrie: 45 Aufgaben mit Lösungsweg zu Prisma, Zylinder, Pyramide, Kegel, Stumpf und Kugel, von Volumen und Oberfläche bis zur Ähnlichkeit.',
   themen=['Stereometrie', 'Volumen und Oberfläche', 'Pyramide und Kegel', 'Kegelstumpf', 'Kugelsegment', 'ähnliche Körper', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'lernpfade/logarithmen.html': dict(
   ort='Lernpfad · 1.3 Logarithmen',
   typ='article', lrt='Aufgabensammlung',
   titel='Lernpfad Logarithmen (SP 1.3): Aufgaben mit Lösungsweg',
   beschreibung='Übungsaufgaben zu Logarithmen, Logarithmengesetzen und Basiswechsel: Kernaufgaben, Vertiefung, Zusatz und Anwendungen, je mit Resultat und ganzem Lösungsweg.',
   themen=['Mathematik', 'Logarithmus', 'Logarithmengesetze', 'Basiswechsel', 'Aufgaben mit Lösungen', 'Lernpfad']),
 'leitprogramme/potenzen-wurzeln.html': dict(
   ort='Leitprogramm · Potenzen und Wurzeln',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Potenzen und Wurzeln (SP 1.2)',
   beschreibung='Leitprogramm zu SP 1.2: Potenzterme mit negativen Exponenten, n-te Wurzeln, rationale Exponenten, Wurzelterme und Hierarchie der Operationen — ohne Taschenrechner, mit Clips, Simulationen, Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Potenzgesetze', 'negative Exponenten', 'n-te Wurzel', 'rationale Exponenten', 'Hierarchie der Operationen', 'Leitprogramm']),
 'leitprogramme/gleichungen-strategie.html': dict(
   ort='Leitprogramm · Gleichungen: Typ und Strategie',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Gleichungen: Typ und Strategie (SP 2.1)',
   beschreibung='Leitprogramm zu SP 2.1: den Typ einer Gleichung erkennen, die passende Umkehroperation wählen, Definitionsmenge und Scheinlösungen beachten, Lösungen am Bild und mit der Wertetabelle überprüfen — mit Clips, Simulationen, Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Gleichungstypen', 'Umkehroperation', 'Definitionsmenge', 'Scheinlösung', 'Wertetabelle', 'Leitprogramm']),
 'leitprogramme/funktionen-grundlagen.html': dict(
   ort='Leitprogramm · Funktionen: Grundlagen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Funktionen: Grundlagen (GF 3.1)',
   beschreibung='Leitprogramm zu GF 3.1: Funktion als eindeutige Zuordnung, Darstellungen (Gleichung, Tabelle, Graph), Definitions- und Wertemenge, Gleichungen am Graphen sehen, Schnittpunkte von Graphen — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Funktionsbegriff', 'Wertetabelle', 'Definitionsmenge', 'Wertemenge', 'Schnittpunkte', 'Leitprogramm']),
 'leitprogramme/exp-log-gleichungen.html': dict(
   ort='Leitprogramm · Exponential- und Logarithmusgleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Exponential- und Logarithmusgleichungen (SP 2.2b)',
   beschreibung='Leitprogramm zu SP 2.2b: Exponentialgleichungen durch Exponentenvergleich, Logarithmieren und Substitution lösen, Logarithmusgleichungen mit Definitionsmenge und Scheinlösungen — mit Clips, Umformer, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Exponentialgleichung', 'Logarithmusgleichung', 'Exponentenvergleich', 'Substitution', 'Scheinlösung', 'Leitprogramm']),
 'leitprogramme/potenz-wurzel-bruchgleichungen.html': dict(
   ort='Leitprogramm · Potenz-, Wurzel- und Bruchgleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Potenz-, Wurzel- und Bruchgleichungen (SP 2.2a)',
   beschreibung='Leitprogramm zu SP 2.2a: Potenzgleichungen und ihre Anzahl Lösungen, Wurzelgleichungen mit Probe, Gleichungen mit zwei Wurzeln, Bruchgleichungen mit Definitionsmenge und Hauptnenner — ohne Taschenrechner, mit Clips, Simulationen, Umformer, Übungen und Gesamttest.',
   themen=['Mathematik', 'Potenzgleichung', 'Wurzelgleichung', 'Bruchgleichung', 'Scheinlösung', 'Hauptnenner', 'Leitprogramm']),
 'leitprogramme/betrag-polynom-ungleichungen.html': dict(
   ort='Leitprogramm · Betragsgleichungen, Polynomgleichungen, Ungleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen (SP 2.2c)',
   beschreibung='Leitprogramm zu SP 2.2c: Betragsgleichungen mit Fallunterscheidung, Polynomgleichungen mit dem Nullprodukt, lineare und nichtlineare Ungleichungen mit Vorzeichentabelle — ohne Taschenrechner, mit Clips, Simulationen, Umformer, Übungen und Gesamttest.',
   themen=['Mathematik', 'Betragsgleichung', 'Fallunterscheidung', 'Nullprodukt', 'Ungleichung', 'Vorzeichentabelle', 'Leitprogramm']),
 'leitprogramme/prismen-zylinder.html': dict(
   ort='Leitprogramm · Prismen und Zylinder',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Prismen und Zylinder (SP 4.2a)',
   beschreibung='Leitprogramm Prismen und Zylinder: Netz, Mantel, Oberfläche, Volumen als Grundfläche mal Höhe, schiefe Körper nach Cavalieri – mit Clips, Simulationen, Gesamttest.',
   themen=['Mathematik', 'Prisma', 'Kreiszylinder', 'Netz', 'Mantel', 'Oberfläche', 'Volumen', 'Cavalieri', 'Leitprogramm']),
 'leitprogramme/raumgeometrie-grundlagen.html': dict(
   ort='Leitprogramm · Raumgeometrie: Grundlagen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Raumgeometrie: Grundlagen (SP 4.1)',
   beschreibung='Leitprogramm Raumgeometrie für die BM: Schrägbild und Netz lesen, Lagen im Raum, Hilfsdreieck, Winkel zwischen Gerade und Ebene und zwischen Ebenen, Plausibilität.',
   themen=['Mathematik', 'Schrägbild', 'Netz', 'windschief', 'Raumdiagonale', 'Hilfsdreieck', 'Winkel Gerade Ebene', 'Winkel zwischen Ebenen', 'Leitprogramm']),
 'leitprogramme/funktionen-transformationen.html': dict(
   ort='Leitprogramm · Funktionen: Graphen und Transformationen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Funktionen: Graphen und Transformationen (SP 3.1)',
   beschreibung='Leitprogramm zu Funktionsgraphen: acht Grundkurven, Verschieben, Strecken, Spiegeln, Ungleichungen am Graphen und Extremwertaufgaben. Mit Clips, Übungen, Gesamttest.',
   themen=['Mathematik', 'Grundfunktionen', 'Verschieben', 'Strecken', 'Spiegeln', 'Asymptote', 'Ungleichung am Graphen', 'Extremwertaufgabe', 'Leitprogramm']),
 'leitprogramme/ebenen-im-raum.html': dict(
   ort='Leitprogramm · Ebenen im Raum',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Ebenen im Raum (SP 4.3d)',
   beschreibung='Leitprogramm Ebenen im Raum: Parametergleichung aus zwei Spannvektoren oder drei Punkten, Punktprobe, Durchstosspunkt und Lagen. Mit Clips, Übungen und Test.',
   themen=['Mathematik', 'Ebene', 'Parametergleichung', 'Spannvektoren', 'Stützpunkt', 'Punktprobe', 'Durchstosspunkt', 'Lage Gerade–Ebene', 'Pultdach', 'Leitprogramm']),
 'leitprogramme/geraden-im-raum.html': dict(
   ort='Leitprogramm · Geraden in Ebene und Raum',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Geraden in Ebene und Raum (SP 4.3c)',
   beschreibung='Leitprogramm Geraden für die BM: Parametergleichung, Punktprobe, gegenseitige Lage zweier Geraden, Schnittpunkt, Schnittwinkel, Lotfusspunkt, Abstand Punkt–Gerade.',
   themen=['Mathematik', 'Parametergleichung', 'Punktprobe', 'gegenseitige Lage', 'windschief', 'Schnittwinkel', 'Lotfusspunkt', 'Abstand Punkt–Gerade', 'Leitprogramm']),
 'leitprogramme/pyramiden-kegel-stuempfe.html': dict(
   ort='Leitprogramm · Pyramiden, Kegel und Stümpfe',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Pyramiden, Kegel und Stümpfe (SP 4.2b)',
   beschreibung='Leitprogramm zu Pyramide, Kegel und Stumpf: Stützdreiecke, Mantel und Oberfläche, Volumen mit dem Faktor ein Drittel, Ähnlichkeit im Raum. Mit Clips und Übungen.',
   themen=['Mathematik', 'Pyramide', 'Kegel', 'Pyramidenstumpf', 'Kegelstumpf', 'Seitenhöhe', 'Mantellinie', 'Öffnungswinkel', 'Ähnlichkeit im Raum', 'Leitprogramm']),
 'leitprogramme/kugel.html': dict(
   ort='Leitprogramm · Kugel und zusammengesetzte Körper',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Kugel und zusammengesetzte Körper (SP 4.2c)',
   beschreibung='Leitprogramm zur Kugel: Volumen mit Cavalieri, Oberfläche, Radius zurückrechnen, Kappe, Segment und Sektor, zusammengesetzte Körper, Ähnlichkeit und Dichte.',
   themen=['Mathematik', 'Kugel', 'Kugelvolumen', 'Kugeloberfläche', 'Cavalieri', 'Kugelkappe', 'Kugelsegment', 'Kugelsektor', 'zusammengesetzte Körper', 'Dichte', 'Leitprogramm']),
 'leitprogramme/skalarprodukt.html': dict(
   ort='Leitprogramm · Skalarprodukt',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Skalarprodukt (SP 4.3b)',
   beschreibung='Leitprogramm zum Skalarprodukt: Komponentenformel, Länge mal Schatten, Winkel zwischen Vektoren, Normalprojektion, Arbeit und Winkel in Figuren, mit Clips.',
   themen=['Mathematik', 'Skalarprodukt', 'Zwischenwinkel', 'senkrechte Vektoren', 'Normalprojektion', 'Arbeit', 'Cosinussatz', 'Winkel im Dreieck', 'Leitprogramm']),
 'leitprogramme/vektoren-komponenten.html': dict(
   ort='Leitprogramm · Vektoren: Begriff und Komponenten',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Vektoren: Begriff und Komponenten (SP 4.3a)',
   beschreibung='Leitprogramm zu Vektoren: Pfeile ziehen, Komponenten ablesen, addieren und vervielfachen, Betrag, Einheitsvektor, Polarform und Zerlegung – mit Clips und Übungen.',
   themen=['Mathematik', 'Vektor', 'Komponenten', 'Ortsvektor', 'Betrag', 'Einheitsvektor', 'Polarform', 'Linearkombination', 'kollinear', 'Leitprogramm']),
 'leitprogramme/lineare-gleichungen.html': dict(
   ort='Leitprogramm · Lineare Gleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Lineare Gleichungen — umformen, Klammern und Brüche, Lösungsfälle, Parameter',
   beschreibung='Leitprogramm zu den linearen Gleichungen nach RLP GF 2.2a: Äquivalenzumformungen und Probe, Klammern und Brüche, die drei Lösungsfälle, Normalform, Tabelle und Graph und die Parameterdiskussion — mit Clips, einem Umformer zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Lineare Gleichungen', 'Äquivalenzumformung', 'Parameterdiskussion', 'Leitprogramm']),
 'leitprogramme/lineare-quadratische-gleichungen.html': dict(
   ort='Leitprogramm · Lineare und quadratische Gleichungen',
   typ='article', lrt='Leitprogramm',
   # abgelöst am 12.10.2026 durch je ein Leitprogramm zu 2.2a und 2.2b (seit 30.11.2026 nicht mehr verlinkt)
   noindex=True,
   titel='Leitprogramm Lineare und quadratische Gleichungen — umformen, Nullprodukt, Mitternachtsformel, Parameter',
   beschreibung='Leitprogramm zu den linearen und quadratischen Gleichungen nach RLP GF 2.2: Äquivalenzumformungen und die drei Lösungsfälle, Ausklammern und Satz vom Nullprodukt, Wurzelziehen, quadratische Ergänzung und Mitternachtsformel, das passende Verfahren wählen und die Parameterdiskussion — mit Clips, einem Umformer zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Lineare Gleichungen', 'Quadratische Gleichungen', 'Mitternachtsformel', 'Parameterdiskussion', 'Leitprogramm']),
 'leitprogramme/betragsfunktionen.html': dict(
   ort='Leitprogramm · Betragsfunktionen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Betragsfunktionen — Knick, Umklappen, abschnittsweise, Gleichungen',
   beschreibung='Leitprogramm zu den Betragsfunktionen (Teilgebiet 3.6, Ergänzung TALS): der Betrag als Abstand, das V mit Knickpunkt, y = a·|x − u| + v, das Umklapp-Prinzip für |f(x)|, Betragsterme abschnittsweise schreiben und Betragsgleichungen und -ungleichungen grafisch und rechnerisch lösen — mit Clips, Animationen zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Betragsfunktion', 'Betragsgleichung', 'abschnittsweise definierte Funktion', 'Leitprogramm']),
 'leitprogramme/trigonometrische-berechnungen.html': dict(
   ort='Leitprogramm · Trigonometrische Berechnungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Trigonometrische Berechnungen — rechtwinkliges Dreieck, Sinussatz, Cosinussatz',
   beschreibung='Leitprogramm zu den trigonometrischen Berechnungen nach RLP GF 5.3: Sinus, Cosinus und Tangens im rechtwinkligen Dreieck, Winkel mit arcsin, arccos und arctan, Höhen und Distanzen mit Höhen- und Tiefenwinkel, Sinussatz mit dem Fall SSW, Cosinussatz und Dreiecksfläche — mit Clips, einem Geometrie-Arbeitsbereich zum Tüfteln, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Trigonometrie', 'Sinussatz', 'Cosinussatz', 'rechtwinkliges Dreieck', 'Leitprogramm']),
 'leitprogramme/einheitskreis.html': dict(
   ort='Leitprogramm · Einheitskreis',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Einheitskreis — Koordinaten, besondere Winkel, Symmetrien, Umkehrung',
   beschreibung='Leitprogramm zum Einheitskreis nach RLP GF 5.4: Sinus und Cosinus als Koordinaten, besondere Winkel ohne Taschenrechner, Tangens und trigonometrischer Pythagoras, Symmetrien, Periode und Umkehroperationen — mit Clips, Simulationen am Einheitskreis, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Einheitskreis', 'Sinus', 'Cosinus', 'trigonometrischer Pythagoras', 'Leitprogramm']),
 'leitprogramme/trigonometrische-gleichungen.html': dict(
   ort='Leitprogramm · Trigonometrische Gleichungen',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Trigonometrische Gleichungen — Einheitskreis, Arkusfunktion, Lösungsmenge',
   beschreibung='Leitprogramm zu den trigonometrischen Gleichungen nach RLP GF 5.5: sin φ = c, cos φ = c und tan φ = c am Einheitskreis sehen, mit der Arkusfunktion und der Symmetrie lösen, alle Lösungen mit der Periode angeben — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Trigonometrische Gleichung', 'Arkusfunktion', 'Einheitskreis', 'Lösungsmenge', 'Leitprogramm']),
 'leitprogramme/modellieren.html': dict(
   ort='Leitprogramm · Textaufgaben modellieren',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Textaufgaben modellieren — Zahlenrätsel, Mischen, Verteilen, Zins',
   beschreibung='Leitprogramm zum Modellieren von Textaufgaben nach RLP GF 2.1 und 2.3: Zahlenrätsel, Mischen, Verteilen und Zins Schritt für Schritt vom Text über die Deklaration zum Ansatz, in die Grundform und mit dem TI-30X Pro gelöst — mit Clips, Simulationen, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Textaufgabe', 'Modellieren', 'Deklaration', 'Mischungsaufgabe', 'Zinseszins', 'Gleichungssystem', 'Leitprogramm']),
 'leitprogramme/dreiecke.html': dict(
   ort='Leitprogramm · Dreiecke',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Dreiecke — Winkel, besondere Linien, Fläche und Pythagoras',
   beschreibung='Leitprogramm Dreiecke nach RLP GF 5.2: Winkelsumme und Aussenwinkel, Höhen, Seiten- und Winkelhalbierende, Mittelsenkrechte mit ihren Schnittpunkten, Fläche, Umfang und Pythagoras — mit Clips, Geometrie-Arbeitsbereich, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Dreieck', 'Winkelsumme', 'Höhe', 'Seitenhalbierende', 'Mittelsenkrechte', 'Pythagoras', 'Leitprogramm']),
 'leitprogramme/vierecke.html': dict(
   ort='Leitprogramm · Vierecke',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Vierecke — Vierecks-Familie, Fläche, Trapez und fehlende Längen',
   beschreibung='Leitprogramm Vierecke nach RLP GF 5.2: Vierecks-Familie und Winkel, Fläche und Umfang von Rechteck, Parallelogramm und Rhombus, Trapez mit Mittellinie und fehlende Längen mit Pythagoras — mit Clips, Geometrie-Arbeitsbereich, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Viereck', 'Parallelogramm', 'Rhombus', 'Trapez', 'Mittellinie', 'Diagonale', 'Leitprogramm']),
 'leitprogramme/kreis-kreisteile.html': dict(
   ort='Leitprogramm · Kreis und Kreisteile',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Kreis und Kreisteile — Linien am Kreis, π, Bogen, Sektor, Segment',
   beschreibung='Leitprogramm zu Kreis und Kreisteilen nach RLP GF 5.2: Sehne, Sekante, Tangente und Abstand, Umfang und Fläche mit π, Bogen und Sektor, Segment und Kreisring — mit Clips, Geometrie-Arbeitsbereich, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'Kreis', 'Tangente', 'Kreiszahl π', 'Bogenlänge', 'Kreissektor', 'Kreissegment', 'Leitprogramm']),
 'leitprogramme/aehnlichkeit.html': dict(
   ort='Leitprogramm · Zentrische Streckung und Ähnlichkeit',
   typ='article', lrt='Leitprogramm',
   titel='Leitprogramm Zentrische Streckung und Ähnlichkeit — Strahlensätze, ähnliche Figuren',
   beschreibung='Leitprogramm zur zentrischen Streckung und Ähnlichkeit nach RLP GF 5.2: Streckung mit Zentrum und Faktor, Strahlensätze, ähnliche Figuren mit k und k², Massstab, Ähnlichkeitssätze und Höhensatz — mit Clips, Geometrie-Arbeitsbereich, Übungen mit Rückmeldung und Gesamttest.',
   themen=['Mathematik', 'zentrische Streckung', 'Strahlensatz', 'Ähnlichkeit', 'Massstab', 'Ähnlichkeitssätze', 'Leitprogramm']),
 'formelsammlung.html': dict(
   ort='Nachschlagen · Formelsammlung',
   typ='article', lrt='Formelsammlung',
   titel='Formelsammlung Mathematik — alle Formeln nach Lerngebieten',
   beschreibung='Alle Formeln der BM-Mathematik auf einer Seite: Arithmetik, Gleichungen, Funktionen, Datenanalyse und Geometrie, geordnet nach den Lerngebieten des RLP-BM 2030.',
   themen=['Mathematik', 'Formelsammlung', 'Formeln', 'Berufsmaturität']),
 'rechtliches.html': dict(
   ort='Nachschlagen · Rechtliches &amp; Datenschutz',
   typ='website',
   titel='Rechtliches & Datenschutz',
   beschreibung='Verantwortlichkeit, Haftung, Lizenz und Datenschutz von Mathe begreifbar — ohne Cookies, ohne Tracking, alle Inhalte unter CC BY-NC 4.0.',
   themen=['Impressum', 'Datenschutz', 'Lizenz']),
 'feedback.html': dict(
   fuss=False,  # eigener kleiner Fuss in der Formularkarte; Datei mit Physik geteilt (KERN)
   typ='website',
   titel='Kontakt & Feedback',
   beschreibung='Fehler melden, Verbesserungen vorschlagen oder Rückmeldung geben zu Mathe begreifbar — ohne Anmeldung, Name und E-Mail freiwillig.',
   themen=['Kontakt', 'Feedback']),

 # ── Grundlagenfach ────────────────────────────────────────────────
 'grundlagen/g1-1-grundlagen.html': dict(
   ort='Grundlagenfach · 1.1 Grundlagen',
   titel='1.1 Grundlagen der Termstruktur — Grundlagenfach — Mathe begreifbar',
   beschreibung='Struktur algebraischer Terme: Hauptoperation erkennen, Strukturbaum lesen, Hierarchie der Operationen und die Rechengesetze für sicheres Umformen.',
   themen=['Term', 'Variable', 'Hauptoperation', 'Hierarchie der Operationen', 'Rechengesetze'],
   tg='1.1 Grundlagen'),
 'grundlagen/g1-2-zahlen-grundoperationen.html': dict(
   ort='Grundlagenfach · 1.2 Zahlen und zugehörige Grundoperationen',
   beschreibung='Die Zahlenmengen ℕ, ℤ, ℚ und ℝ, Bruch-, Dezimal- und Prozentdarstellung, Vorzeichenregeln, Betrag, Runden und Intervalle auf der Zahlengeraden.',
   themen=['Zahlenmengen', 'Bruchrechnen', 'Vorzeichenregeln', 'Betrag', 'Intervalle', 'Runden'],
   tg='1.2 Zahlen und zugehörige Grundoperationen'),
 'grundlagen/g1-3-algebraische-terme.html': dict(
   ort='Grundlagenfach · 1.3 Grundoperationen mit algebraischen Termen',
   beschreibung='Rechnen mit algebraischen Termen: gleichartige Glieder zusammenfassen, Klammern auflösen, die binomischen Formeln und das Faktorisieren in Produkte.',
   themen=['Algebraische Terme', 'Binomische Formeln', 'Ausklammern', 'Faktorisieren', 'Klammerregeln'],
   tg='1.3 Grundoperationen mit algebraischen Termen'),
 'grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html': dict(
   ort='Grundlagenfach · 1.4 Zehnerpotenzen und Quadratwurzeln',
   beschreibung='Zehnerpotenzen und wissenschaftliche Notation, Potenz- und Wurzelgesetze, Quadratwurzeln — und die Hierarchie, wenn Potenzen und Wurzeln zusammentreffen.',
   themen=['Zehnerpotenzen', 'Wissenschaftliche Notation', 'Potenzgesetze', 'Quadratwurzel', 'Wurzelgesetze'],
   tg='1.4 Zehnerpotenzen und Quadratwurzeln'),
 'grundlagen/g2-1-grundlagen.html': dict(
   ort='Grundlagenfach · 2.1 Grundlagen',
   titel='2.1 Grundlagen der Gleichungslehre — Grundlagenfach — Mathe begreifbar',
   beschreibung='Die Waage als Modell: Sachverhalte als Gleichung oder Ungleichung formulieren, algebraische Äquivalenz, Gleichungstypen erkennen, lösen und Probe machen.',
   themen=['Gleichung', 'Ungleichung', 'Äquivalenzumformung', 'Lösungsmenge', 'Probe'],
   tg='2.1 Grundlagen'),
 'grundlagen/g2-2a-lineare-gleichungen.html': dict(
   ort='Grundlagenfach · 2.2a Lineare Gleichungen',
   beschreibung='Lineare Gleichungen und Ungleichungen: Normalform, Äquivalenzumformungen, die drei Lösungsfälle, Parameterdiskussion und die grafische Deutung als Gerade.',
   themen=['Lineare Gleichung', 'Äquivalenzumformung', 'Lösungsfälle', 'Parameterdiskussion', 'Lineare Ungleichung'],
   tg='2.2 Lineare und quadratische Gleichungen'),
 'grundlagen/g2-2b-quadratische-gleichungen.html': dict(
   ort='Grundlagenfach · 2.2b Quadratische Gleichungen',
   beschreibung='Quadratische Gleichungen lösen: Lösungsformel, Faktorisieren, Diskriminante, Parameter, Satz von Vieta, Bruchgleichungen, Substitution und quadratische Ungleichungen.',
   themen=['Quadratische Gleichung', 'Lösungsformel', 'Diskriminante', 'Satz von Vieta', 'Quadratisches Ergänzen', 'Biquadratische Gleichung', 'Quadratische Ungleichung'],
   tg='2.2 Lineare und quadratische Gleichungen'),
 'grundlagen/g2-3-lineare-gleichungssysteme.html': dict(
   ort='Grundlagenfach · 2.3 Lineare Gleichungssysteme',
   beschreibung='Lineare Gleichungssysteme mit zwei und drei Variablen: Einsetz-, Gleichsetz- und Additionsverfahren, Substitution, die drei Lösungsfälle mit Parameter und ihre grafische Deutung.',
   themen=['Lineares Gleichungssystem', 'Einsetzverfahren', 'Gleichsetzverfahren', 'Additionsverfahren', 'Lösungsfälle', 'Parameter'],
   tg='2.3 Lineare Gleichungssysteme'),
 'grundlagen/g2-modellieren.html': dict(
   ort='Grundlagenfach · 2.M Textaufgaben modellieren',
   beschreibung='Textaufgaben modellieren: Unbekannte deklarieren, Mengen- und Wertbilanz aufstellen — für Zahlenrätsel, Misch-, Verteil- und Zinsaufgaben, mit Ansatz-Trainer.',
   themen=['Textaufgabe', 'Gleichungssystem aufstellen', 'Mischungsaufgabe', 'Zinsaufgabe', 'Zahlenrätsel', 'Modellieren'],
   tg='2.1 Grundlagen und 2.3 Lineare Gleichungssysteme'),
   # Ergaenzung ohne eigene RLP-Nummer (nav.js: id 'g2-M', nr '2.M'); die Seite
   # vertieft 2.1 (Sachverhalte formulieren) und 2.3 (Gleichungssysteme).
 'grundlagen/g3-1-grundlagen.html': dict(
   ort='Grundlagenfach · 3.1 Grundlagen',
   titel='3.1 Grundlagen der Funktionenlehre — Grundlagenfach — Mathe begreifbar',
   beschreibung='Was eine Funktion ist: vier Darstellungsformen, Schreibweisen, Definitions- und Wertemenge, Vertikaltest sowie Schnittpunkte mit den Achsen und untereinander.',
   themen=['Funktion', 'Definitionsmenge', 'Wertemenge', 'Funktionsgraph', 'Nullstelle', 'Schnittpunkt'],
   tg='3.1 Grundlagen'),
 'grundlagen/g3-2-lineare-funktionen.html': dict(
   ort='Grundlagenfach · 3.2 Lineare Funktionen',
   beschreibung='Lineare Funktionen: Steigung und Achsenabschnitt geometrisch deuten, Nullstelle berechnen, Typen unterscheiden und die Funktionsgleichung einer Geraden aufstellen.',
   themen=['Lineare Funktion', 'Steigung', 'y-Achsenabschnitt', 'Gerade', 'Steigungsdreieck'],
   tg='3.2 Lineare Funktionen'),
 'grundlagen/g3-3-quadratische-funktionen.html': dict(
   ort='Grundlagenfach · 3.3 Quadratische Funktionen',
   beschreibung='Quadratische Funktionen: Grund-, Scheitel- und Produktform, Öffnung, Scheitelpunkt und Nullstellen, Diskriminante sowie Extremwertaufgaben lösen.',
   themen=['Quadratische Funktion', 'Parabel', 'Scheitelform', 'Produktform', 'Diskriminante', 'Extremwertaufgabe'],
   tg='3.3 Quadratische Funktionen'),
 'grundlagen/g4-0-praxisbeispiel-bm2-klasse.html': dict(
   ort='Grundlagenfach · 4.0 Praxisbeispiel — Datenerhebung in einer BM2-Klasse',
   beschreibung='Datenanalyse an einem durchgehenden Beispiel: Erhebung in einer BM2-Klasse, Urliste, Kennzahlen, alle vier Diagrammtypen, Stichprobe und Datenqualität.',
   themen=['Datenanalyse', 'Urliste', 'Stichprobe', 'Kennzahlen', 'Diagramme', 'Datenqualität']),
   # kein tg: die Seite ist eine TALS-Ergaenzung und traegt keine RLP-Kompetenzbox
 'grundlagen/g4-1-grundlagen.html': dict(
   ort='Grundlagenfach · 4.1 Grundlagen',
   titel='4.1 Grundlagen der Datenanalyse — Grundlagenfach — Mathe begreifbar',
   beschreibung='Grundbegriffe der Datenanalyse: Grundgesamtheit, Urliste, Stichprobe und Rang, Merkmalstypen, Tabellenkalkulation als Werkzeug und die Frage der Datenqualität.',
   themen=['Datenanalyse', 'Grundgesamtheit', 'Stichprobe', 'Merkmalstypen', 'Tabellenkalkulation'],
   tg='4.1 Grundlagen'),
 'grundlagen/g4-2-diagramme.html': dict(
   ort='Grundlagenfach · 4.2 Diagramme',
   beschreibung='Diagramme der Datenanalyse: Klassieren, die vier Standarddiagramme, symmetrisch oder schief charakterisieren und bivariate Daten im Streudiagramm.',
   themen=['Diagramm', 'Histogramm', 'Boxplot', 'Streudiagramm', 'Klassieren', 'Bivariate Daten'],
   tg='4.2 Diagramme'),
 'grundlagen/g4-3-masszahlen.html': dict(
   ort='Grundlagenfach · 4.3 Masszahlen',
   beschreibung='Lage- und Streumasse: Mittelwert, Median und Modus, Standardabweichung und Quartilsdifferenz — und wann der Median die ehrlichere Auskunft gibt.',
   themen=['Mittelwert', 'Median', 'Modus', 'Standardabweichung', 'Quartilsdifferenz', 'Robustheit'],
   tg='4.3 Masszahlen'),
 'grundlagen/g5-1-grundlagen.html': dict(
   ort='Grundlagenfach · 5.1 Grundlagen',
   titel='5.1 Grundlagen der Geometrie — Grundlagenfach — Mathe begreifbar',
   beschreibung='Geometrische Grundlagen: Winkeltypen und Winkelpaare, Grad und Radiant ineinander umrechnen sowie Skizzieren als Workflow zur Plausibilitätsprüfung.',
   themen=['Winkel', 'Radiant', 'Gradmass', 'Skizze', 'Plausibilität'],
   tg='5.1 Grundlagen'),
 'grundlagen/g5-2a-dreiecke.html': dict(
   ort='Grundlagenfach · 5.2a Dreiecke',
   beschreibung='Dreiecke: Eckpunkte, Seiten und Winkel, Innenwinkelsumme mit Beweis, spezielle Dreiecke und Transversalen, Umfang, Fläche, Kongruenz und Pythagoras.',
   themen=['Dreieck', 'Innenwinkelsumme', 'Satz des Pythagoras', 'Kongruenz', 'Höhe', 'Mittelsenkrechte'],
   tg='5.2 Planimetrie'),
 'grundlagen/g5-2b-vierecke.html': dict(
   ort='Grundlagenfach · 5.2b Vierecke',
   beschreibung='Vierecke und ihre Hierarchie: Quadrat, Rechteck, Raute, Parallelogramm, Trapez und Drachen — Zerlegung in Dreiecke, Umfang und Flächeninhalt.',
   themen=['Viereck', 'Parallelogramm', 'Trapez', 'Raute', 'Drachenviereck', 'Flächeninhalt'],
   tg='5.2 Planimetrie'),
 'grundlagen/g5-2c-kreis-und-kreisteile.html': dict(
   ort='Grundlagenfach · 5.2c Kreis und Kreisteile',
   beschreibung='Kreis und Kreisteile: Radius, Durchmesser, Sehne, Sekante und Tangente, die Kreiszahl π, Umfang und Fläche sowie Kreissektor und Kreisbogen berechnen.',
   themen=['Kreis', 'Kreiszahl Pi', 'Kreissektor', 'Kreisbogen', 'Tangente', 'Sehne'],
   tg='5.2 Planimetrie'),
 'grundlagen/g5-2d-zentrische-streckung-aehnlichkeit.html': dict(
   ort='Grundlagenfach · 5.2d Zentrische Streckung und Ähnlichkeit',
   beschreibung='Zentrische Streckung und Ähnlichkeit: Streckzentrum und Streckfaktor, die Strahlensätze, ähnliche Figuren und die Ähnlichkeitssätze für Dreiecke.',
   themen=['Zentrische Streckung', 'Strahlensatz', 'Ähnlichkeit', 'Streckfaktor', 'Ähnlichkeitssätze'],
   tg='5.2 Planimetrie'),
 'grundlagen/g5-3-trigonometrische-berechnungen.html': dict(
   ort='Grundlagenfach · 5.3 Trigonometrische Berechnungen',
   beschreibung='Trigonometrie am Dreieck: Sinus, Cosinus und Tangens am rechtwinkligen Dreieck, dazu Sinussatz und Cosinussatz für beliebige schiefwinklige Dreiecke.',
   themen=['Trigonometrie', 'Sinus', 'Cosinus', 'Tangens', 'Sinussatz', 'Cosinussatz'],
   tg='5.3 Trigonometrische Berechnungen'),
 'grundlagen/g5-4-einheitskreis.html': dict(
   ort='Grundlagenfach · 5.4 Einheitskreis',
   beschreibung='Der Einheitskreis: Sinus, Cosinus und Tangens für beliebige Winkel definieren, Funktionswerte ablesen, trigonometrischer Pythagoras und Symmetrien.',
   themen=['Einheitskreis', 'Sinus', 'Cosinus', 'Tangens', 'Trigonometrischer Pythagoras', 'Periodizität'],
   tg='5.4 Einheitskreis'),
 'grundlagen/g5-5-trigonometrische-gleichungen.html': dict(
   ort='Grundlagenfach · 5.5 Trigonometrische Gleichungen',
   beschreibung='Trigonometrische Gleichungen lösen: die drei Grundtypen, Visualisierung am Einheitskreis und an der Sinuskurve, Arkusfunktionen und die volle Lösungsmenge.',
   themen=['Trigonometrische Gleichung', 'Arkusfunktion', 'Einheitskreis', 'Periodizität', 'Lösungsmenge'],
   tg='5.5 Trigonometrische Gleichungen'),

 # ── Schwerpunktfach ───────────────────────────────────────────────
 'schwerpunkt/s1-1-grundlagen.html': dict(
   ort='Schwerpunktfach · 1.1 Grundlagen',
   titel='1.1 Struktur algebraischer Ausdrücke — Schwerpunktfach — Mathe begreifbar',
   beschreibung='Struktur statt Rezept: warum (a+b)² nicht a²+b² ist, welche Umform-Werkzeuge in welche Richtung wirken und welche Struktur-Regeln wann erlaubt sind.',
   themen=['Termstruktur', 'Umformen', 'Binomische Formeln', 'Rechengesetze', 'Gegenbeispiel'],
   tg='1.1 Grundlagen'),
 'schwerpunkt/s1-2-potenzen.html': dict(
   ort='Schwerpunktfach · 1.2 Potenzen',
   beschreibung='Potenzen mit ganzzahligen und rationalen Exponenten: die fünf Potenzgesetze, Wurzeln als Potenzen schreiben und die Hierarchie mit Zehnerpotenzen.',
   themen=['Potenzen', 'Potenzgesetze', 'Rationale Exponenten', 'Wurzeln als Potenzen', 'Zehnerpotenzen'],
   tg='1.2 Potenzen'),
 'schwerpunkt/s1-3-logarithmen.html': dict(
   ort='Schwerpunktfach · 1.3 Logarithmen',
   beschreibung='Logarithmen: Definition und die Spezialbasen lg, ln und log₂, die drei Logarithmengesetze, der Basiswechsel und das Lösen von Exponentialgleichungen.',
   themen=['Logarithmus', 'Logarithmengesetze', 'Basiswechsel', 'Natürlicher Logarithmus', 'Exponentialgleichung'],
   tg='1.3 Logarithmen'),
 'schwerpunkt/s2-1-grundlagen.html': dict(
   ort='Schwerpunktfach · 2.1 Grundlagen',
   titel='2.1 Gleichungstypen bestimmen — Schwerpunktfach — Mathe begreifbar',
   beschreibung='Den Typ einer Gleichung am Ort der Unbekannten erkennen — Landkarte aller Typen, passende Lösungsmethode wählen und das Ergebnis mit der Probe absichern.',
   themen=['Gleichungstypen', 'Unbekannte', 'Lösungsmethode', 'Probe', 'Scheinlösung'],
   tg='2.1 Grundlagen'),
 'schwerpunkt/s2-2a-potenz-wurzel-rationale-gleichungen.html': dict(
   ort='Schwerpunktfach · 2.2a Potenz-, Wurzel- und rationale Gleichungen',
   beschreibung='Potenz-, Wurzel- und rationale Gleichungen lösen: Paritätsregel, Quadrieren mit Probe, Definitionsmenge bei Brüchen und Substitution bei mehrfacher Wurzel.',
   themen=['Potenzgleichung', 'Wurzelgleichung', 'Rationale Gleichung', 'Scheinlösung', 'Substitution'],
   tg='2.2 Gleichungstypen'),
 'schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html': dict(
   ort='Schwerpunktfach · 2.2b Exponential- und logarithmische Gleichungen',
   beschreibung='Exponential- und Logarithmusgleichungen: Exponentenvergleich, Logarithmieren, Ausklammern und Substitution — dazu Definitionsmenge und Probe.',
   themen=['Exponentialgleichung', 'Logarithmusgleichung', 'Exponentenvergleich', 'Substitution', 'Definitionsmenge'],
   tg='2.2 Gleichungstypen'),
 'schwerpunkt/s2-2c-betrag-polynom-ungleichungen.html': dict(
   ort='Schwerpunktfach · 2.2c Betrags- und Polynomgleichungen, Ungleichungen',
   beschreibung='Betrags- und Polynomgleichungen sowie Ungleichungen: Fallunterscheidung, Nullprodukt, Vorzeichentabelle und der Betrag als Abstand auf der Zahlengeraden.',
   themen=['Betragsgleichung', 'Polynomgleichung', 'Ungleichung', 'Vorzeichentabelle', 'Nullprodukt'],
   tg='2.2 Gleichungstypen'),
 'schwerpunkt/s3-1-grundlagen.html': dict(
   ort='Schwerpunktfach · 3.1 Grundlagen',
   titel='3.1 Elementare Funktionen und Transformationen — Schwerpunktfach — Mathe begreifbar',
   beschreibung='Die Grundgraphen im Steckbrief und ein Transformationsschema für alle Funktionen — dazu Schnittpunkte, Ungleichungen grafisch und Extremwertaufgaben.',
   themen=['Elementare Funktionen', 'Funktionstransformation', 'Verschiebung', 'Streckung', 'Extremwertaufgabe'],
   tg='3.1 Grundlagen'),
 'schwerpunkt/s3-2a-potenzfunktionen.html': dict(
   ort='Schwerpunktfach · 3.2a Potenzfunktionen',
   beschreibung='Potenzfunktionen y = a·xⁿ: Parabeln und Hyperbeln n-ter Ordnung, Symmetrie über die Parität des Exponenten, Asymptoten und Transformationen.',
   themen=['Potenzfunktion', 'Hyperbel', 'Parabel n-ter Ordnung', 'Asymptote', 'Symmetrie'],
   tg='3.2 Potenz- und Wurzelfunktionen'),
 'schwerpunkt/s3-2b-wurzelfunktionen.html': dict(
   ort='Schwerpunktfach · 3.2b Wurzelfunktionen',
   beschreibung='Wurzelfunktionen als Umkehrung der Potenzfunktion: Spiegelung an y = x, Definitionsmenge, Eigenschaften, Transformationen und Wurzelgleichungen.',
   themen=['Wurzelfunktion', 'Umkehrfunktion', 'Spiegelung an y = x', 'Definitionsmenge', 'Wurzelgleichung'],
   tg='3.2 Potenz- und Wurzelfunktionen'),
 'schwerpunkt/s3-3-polynomfunktionen.html': dict(
   ort='Schwerpunktfach · 3.3 Polynomfunktionen',
   beschreibung='Polynomfunktionen: Linearfaktoren und Nullstellen, Vielfachheit am Graphen ablesen, Verlauf aus Grad und Leitkoeffizient sowie Extremalstellen.',
   themen=['Polynomfunktion', 'Linearfaktor', 'Nullstelle', 'Vielfachheit', 'Leitkoeffizient', 'Globalverlauf'],
   tg='3.3 Polynomfunktionen'),
 'schwerpunkt/s3-4a-exponentialfunktionen.html': dict(
   ort='Schwerpunktfach · 3.4a Exponentialfunktionen',
   beschreibung='Exponentialfunktionen y = aˣ: die Basis bestimmt Wachstum oder Zerfall, Asymptote und der Punkt (0|1), Transformationen und die natürliche e-Funktion.',
   themen=['Exponentialfunktion', 'Wachstum', 'Zerfall', 'e-Funktion', 'Asymptote', 'Halbwertszeit'],
   tg='3.4 Exponential- und Logarithmusfunktionen'),
 'schwerpunkt/s3-4b-logarithmusfunktionen.html': dict(
   ort='Schwerpunktfach · 3.4b Logarithmusfunktionen',
   beschreibung='Logarithmusfunktionen als Umkehrung der Exponentialfunktion: Spiegelung an y = x, Nullstelle (1|0), vertikale Asymptote und die ln-Funktion.',
   themen=['Logarithmusfunktion', 'Umkehrfunktion', 'ln-Funktion', 'Asymptote', 'Basiswechsel'],
   tg='3.4 Exponential- und Logarithmusfunktionen'),
 'schwerpunkt/s3-5-trigonometrische-funktionen.html': dict(
   ort='Schwerpunktfach · 3.5 Trigonometrische Funktionen',
   beschreibung='Sinus, Cosinus und Tangens als Funktionen: vom Einheitskreis zur Kurve, Periodizität und Symmetrie, allgemeine Sinusfunktion und harmonische Schwingungen.',
   themen=['Sinusfunktion', 'Cosinusfunktion', 'Tangensfunktion', 'Periode', 'Amplitude', 'Schwingung'],
   tg='3.5 Trigonometrische Funktionen'),
 'schwerpunkt/s3-6-betragsfunktionen.html': dict(
   ort='Schwerpunktfach · 3.6 Betragsfunktionen (Ergänzung)',
   beschreibung='Betragsfunktionen: das V verschieben und strecken, das Umklapp-Prinzip für y = |f(x)|, abschnittsweises Schreiben und das grafische Lösen von Gleichungen.',
   themen=['Betragsfunktion', 'Umklapp-Prinzip', 'Knickpunkt', 'Abschnittsweise Definition', 'Betragsungleichung'],
   tg='3.6 Betragsfunktionen (Ergänzung TALS)'),
 'schwerpunkt/s4-1-grundlagen.html': dict(
   ort='Schwerpunktfach · 4.1 Grundlagen',
   titel='4.1 Grundlagen der Raumgeometrie — Schwerpunktfach — Mathe begreifbar',
   beschreibung='Raumgeometrie in zwei Dimensionen darstellen: Schrägbild und Netz, Lage von Punkt, Gerade und Ebene, Winkel im Raum und die Plausibilitäts-Strategie.',
   themen=['Raumgeometrie', 'Schrägbild', 'Körpernetz', 'Windschief', 'Winkel im Raum'],
   tg='4.1 Grundlagen'),
 'schwerpunkt/s4-2a-prismen-zylinder.html': dict(
   ort='Schwerpunktfach · 4.2a Prismen und Zylinder',
   beschreibung='Prismen und Kreiszylinder: das Prinzip von Cavalieri, Quader und Würfel, Raumdiagonale, Volumen und Oberfläche sowie das Umstellen der Formeln.',
   themen=['Prisma', 'Zylinder', 'Quader', 'Cavalieri', 'Raumdiagonale', 'Volumen'],
   tg='4.2 Stereometrie'),
 'schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html': dict(
   ort='Schwerpunktfach · 4.2b Pyramiden, Kegel und Stümpfe',
   beschreibung='Pyramide, Kegel und Stümpfe: warum der Faktor ein Drittel gilt, Mantellinie und Seitenhöhe, Öffnungswinkel, Volumen, Oberfläche und Rückwärtsrechnen.',
   themen=['Pyramide', 'Kegel', 'Pyramidenstumpf', 'Mantellinie', 'Öffnungswinkel', 'Volumen'],
   tg='4.2 Stereometrie'),
 'schwerpunkt/s4-2c-kugel.html': dict(
   ort='Schwerpunktfach · 4.2c Kugel und zusammengesetzte Körper',
   beschreibung='Kugel und zusammengesetzte Körper: Archimedes und der Zylinder, Volumen und Oberfläche, Kugelkappe, -segment und -sektor sowie Ähnlichkeit und Dichte.',
   themen=['Kugel', 'Kugelkappe', 'Kugelsektor', 'Archimedes', 'Zusammengesetzte Körper', 'Dichte'],
   tg='4.2 Stereometrie'),
 'schwerpunkt/s4-3a-vektorbegriff-komponenten.html': dict(
   ort='Schwerpunktfach · 4.3a Vektorbegriff und Komponenten',
   beschreibung='Vektoren: Betrag, Gegenvektor und Komponenten, Addition und Skalierung, Polarform mit Betrag und Winkel, Einheitsvektoren und Linearkombinationen.',
   themen=['Vektor', 'Komponenten', 'Betrag', 'Polarform', 'Einheitsvektor', 'Linearkombination'],
   tg='4.3 Zwei- und dreidimensionale Vektorgeometrie'),
 'schwerpunkt/s4-3b-skalarprodukt.html': dict(
   ort='Schwerpunktfach · 4.3b Skalarprodukt',
   beschreibung='Das Skalarprodukt zweier Vektoren: beide Formeln, das Vorzeichen als Winkelaussage, der Nulltest auf Rechtwinkligkeit, Projektion und Winkel in Figuren.',
   themen=['Skalarprodukt', 'Winkel zwischen Vektoren', 'Orthogonalität', 'Projektion', 'Rechtwinkligkeit'],
   tg='4.3 Zwei- und dreidimensionale Vektorgeometrie'),
 'schwerpunkt/s4-3c-geraden.html': dict(
   ort='Schwerpunktfach · 4.3c Geraden',
   beschreibung='Geraden in Parameterform: Punktprobe, gegenseitige Lage von zwei Geraden inklusive windschief, Schnittwinkel und Abstände über das Lot, als Ergänzung auch zwischen windschiefen Geraden.',
   themen=['Parametergleichung', 'Gerade', 'Windschief', 'Schnittwinkel', 'Lotfusspunkt', 'Abstand'],
   tg='4.3 Zwei- und dreidimensionale Vektorgeometrie'),
 'schwerpunkt/s4-3d-ebenen.html': dict(
   ort='Schwerpunktfach · 4.3d Ebenen (Ergänzung)',
   beschreibung='Ebenen in Parameterform: aus Punkt und zwei Richtungen oder aus drei Punkten, Punktprobe, Durchstosspunkt einer Geraden und Lagen im Überblick.',
   themen=['Ebene', 'Parametergleichung', 'Durchstosspunkt', 'Punktprobe', 'Lagebeziehung'],
   tg='4.3 Zwei- und dreidimensionale Vektorgeometrie (Ergänzung TALS)'),
}

# Kurzserien (kurzserien/, werkzeuge/CLAUDE.md): zwei Übersichten und je 20 gleich gebaute Serien.
# Eine einzige Zuweisung an SEITEN, damit scripts/abgleich.py sie als Projektdaten (DATEN) weglässt.
SEITEN = {**SEITEN, **{
    f'kurzserien/{datei}.html': dict(
        ort=f'Werkzeuge · Kurzserien {fach}',
        typ='article', lrt=['Werkzeug', 'Übung'],
        titel=f'Kurzserien {fach} — gemischte Serien mit Zeitlimit',
        beschreibung=f'Zwanzig gemischte Serien mit Zeitlimit im {fach}, ohne und mit Hilfsmitteln: '
                     'Aufgaben aus allen Themenbereichen mit Auswertung und Lösungsweg.',
        themen=['Mathematik', 'Gemischte Aufgaben', 'Zeitlimit', 'Übung', fach])
    for fach, datei in (('Grundlagenfach', 'grundlagenfach'), ('Schwerpunktfach', 'schwerpunktfach'))}, **{
    f'kurzserien/kurzserie-{k}-{hm}-{n:02d}.html': dict(
        ort=f'Werkzeuge · Kurzserie {fach} {n} {hm_text} Hilfsmittel',
        typ='article', lrt=['Werkzeug', 'Übung'],
        titel=f'Kurzserie {fach} {n} {hm_text} Hilfsmittel — gemischte Serie mit Zeitlimit',
        beschreibung=f'Serie {n} {hm_text} Hilfsmittel im {fach}: gemischte Aufgaben in 30 Minuten, '
                     'danach Punkte, Lösungsweg, typische Fehler und Links zum gezielten Üben.',
        themen=['Mathematik', 'Gemischte Aufgaben', 'Zeitlimit', 'Übung', fach])
    for k, fach in (('glf', 'Grundlagenfach'), ('spf', 'Schwerpunktfach'))
    for hm, hm_text in (('oh', 'ohne'), ('mh', 'mit'))
    for n in range(1, 11)}}


MARKE_AUF = '<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->'
MARKE_ZU = '<!-- SEO:ENDE -->'
FUSS_AUF = '<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->'
FUSS_ZU = '<!-- FUSS:ENDE -->'

MAKROS = {'cdot': '·', 'Delta': 'Δ', 'delta': 'δ', 'lambda': 'λ', 'alpha': 'α',
          'beta': 'β', 'gamma': 'γ', 'rho': 'ρ', 'omega': 'ω', 'pi': 'π', 'mu': 'µ',
          'circ': '°', 'approx': '≈', 'cdots': '…', 'times': '×',
          'frac': '/', 'tfrac': '/', 'dfrac': '/',   # Rueckfall, s. bruch_auf()
          'mathbb': '', 'mathbf': '', 'longmapsto': '↦', 'longrightarrow': '→',
          'Longleftrightarrow': '⇔', 'Rightarrow': '⇒', 'leq': '≤', 'geq': '≥',
          'neq': '≠', 'in': '∈', 'sqrt': '√', 'varphi': 'φ', 'setminus': '\\',
          'log': 'log', 'ln': 'ln', 'lg': 'lg', 'sin': 'sin', 'cos': 'cos', 'tan': 'tan',
          'vec': '', 'text': '', 'mathrm': '', 'left': '', 'right': '', 'quad': ' '}


def bruch_auf(x):
    """\\frac{a}{b} zu a/b aufloesen, von innen nach aussen.

    Ohne das wird aus \\tfrac{1}{2} erst «/{1}{2}» und dann «12» — in
    Metadaten ist das eine falsche Zahl, kein Bruch.
    """
    muster = re.compile(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}')
    for _ in range(4):
        x, n = muster.subn(r'\1/\2', x)
        if not n:
            break
    return x


def tex_weg(t):
    """LaTeX aus Fliesstext in lesbaren Klartext ueberfuehren."""
    def innen(m):
        x = bruch_auf(m.group(1))
        x = re.sub(r'\\[ ,;:!]', ' ', x)            # LaTeX-Abstaende
        x = re.sub(r'\^\s*\\circ', '°', x)         # ^\circ C -> °C, nicht ^°C
        x = re.sub(r'\\([a-zA-Z]+)', lambda k: MAKROS.get(k.group(1), ' '), x)
        # ^ und _ bleiben stehen: ohne sie wird aus a^x ein «ax» und aus
        # log_a(b) ein «a(b)» — in Metadaten waere das schlicht falsch.
        return re.sub(r'[{}$]', '', x).replace('\\', '')
    t = re.sub(r'\\\((.*?)\\\)', innen, t, flags=re.S)
    t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def kompetenzen(seite_html):
    # bis zum Ende der Liste lesen — das erste </div> schliesst nur .rlp-titel
    m = re.search(r'<div class="rlp-kompetenzen">(.*?)</ul>', seite_html, re.S)
    if not m:
        return []
    return [tex_weg(li) for li in re.findall(r'<li>(.*?)</li>', m.group(1), re.S)]


def titel_von(seite_html):
    m = re.search(r'<title>(.*?)</title>', seite_html, re.S)
    return html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip() if m else ''


def git_datum(pfad):
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', pfad],
                           cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return d or STAND
    except Exception:
        return STAND


def fach_lg(datei):
    """Fachbereich und Lerngebiet aus dem Dateinamen ableiten."""
    name = os.path.basename(datei)
    if datei.startswith('grundlagen/'):
        return GF, LG_G.get(name[1], '')
    if datei.startswith('schwerpunkt/'):
        return SF, LG_S.get(name[1], '')
    return '', ''


def jsonld(url, cfg, titel, komp, ist_thema):
    person = {'@type': 'Person', 'name': AUTOR}
    knoten = {
        '@type': ['LearningResource', 'WebPage'] if ist_thema else 'WebPage',
        '@id': url + '#inhalt',
        'url': url,
        'name': titel,
        'description': cfg['beschreibung'],
        'inLanguage': 'de-CH',
        'isAccessibleForFree': True,
        'license': LIZENZ,
        'creator': person,
        'publisher': person,
        'dateModified': cfg['datum'],
        'isPartOf': {'@id': BASIS + '#website'},
    }
    if cfg.get('themen'):
        knoten['about'] = [{'@type': 'DefinedTerm', 'name': t} for t in cfg['themen']]
        knoten['keywords'] = ', '.join(cfg['themen'])
    if ist_thema or cfg.get('lrt'):
        knoten['learningResourceType'] = cfg.get('lrt', ['Lerneinheit', 'interaktive Simulation', 'Aufgabensammlung'])
        knoten['educationalLevel'] = 'Sekundarstufe II — Berufsmaturität (Schweiz)'
        knoten['typicalAgeRange'] = '16-20'
        knoten['audience'] = {'@type': 'EducationalAudience',
                              'educationalRole': ['student', 'teacher']}
        knoten['interactivityType'] = 'active'
    if komp:
        knoten['teaches'] = komp
    if cfg.get('tg'):
        knoten['educationalAlignment'] = [{
            '@type': 'AlignmentObject',
            'alignmentType': 'teaches',
            'educationalFramework': RLP,
            'targetName': f"{cfg['fach']} · {cfg['lg']} · {cfg['tg']}",
        }]
    graph = [knoten]

    if cfg['datei'] == 'index.html':
        graph.append({
            '@type': 'WebSite', '@id': BASIS + '#website', 'url': BASIS,
            'name': SEITENNAME, 'inLanguage': 'de-CH', 'license': LIZENZ,
            'publisher': person,
            'potentialAction': {
                '@type': 'SearchAction',
                'target': {'@type': 'EntryPoint', 'urlTemplate': BASIS + '?q={search_term_string}'},
                'query-input': 'required name=search_term_string',
            },
        })
    else:
        graph.append({'@type': 'WebSite', '@id': BASIS + '#website', 'url': BASIS, 'name': SEITENNAME})

    if ist_thema:
        graph.append({
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': SEITENNAME, 'item': BASIS},
                {'@type': 'ListItem', 'position': 2, 'name': cfg['fach']},
                {'@type': 'ListItem', 'position': 3, 'name': cfg['lg']},
                {'@type': 'ListItem', 'position': 4, 'name': cfg.get('tg', titel), 'item': url},
            ],
        })
    return {'@context': 'https://schema.org', '@graph': graph}


# Zeichen im Browser-Tab: Bild = Seitenart, Farbe = Fach. Die Dateien in zeichen/ sind Kopien aus dem Repo begreifbar
# (dort gezeichnet, zeichen/bauen.py). Was hier fehlt, behaelt das Fachzeichen favicon.svg.
ZEICHEN = (('kompetenzen.html', 'kompetenzmatrix'), ('praesentationen', 'praesentation'), ('grundlagen/', 'themenseite'),
           ('schwerpunkt/', 'themenseite'), ('themen/', 'themenseite'), ('leitprogramme', 'leitprogramm'),
           ('clips.html', 'clips'), ('lernpfade', 'lernpfad'), ('werkzeuge', 'werkzeug'), ('simulationen', 'simulation'),
           ('kurzserien/', 'pruefung'), ('formelsammlung.html', 'formelsammlung'), ('glossar.html', 'glossar'))


def zeichen(datei):
    """Pfad des Tab-Zeichens ohne Endung, vom Repo-Root aus."""
    return next(('zeichen/' + z for anfang, z in ZEICHEN if datei.startswith(anfang)), 'favicon')


def block(datei, cfg, seite_html):
    tief = datei.count('/')
    auf = '../' * tief
    url = BASIS + datei
    titel = cfg.get('titel') or titel_von(seite_html)
    ist_thema = datei.startswith(('grundlagen/', 'schwerpunkt/'))
    komp = kompetenzen(seite_html) if ist_thema else []
    fach, lg = fach_lg(datei)
    cfg = dict(cfg, datei=datei, datum=git_datum(datei), fach=fach, lg=lg)
    b = cfg['beschreibung']
    z = [MARKE_AUF,
         f'<meta name="description" content="{html.escape(b, quote=True)}">',
         f'<meta name="author" content="{AUTOR}">']
    # Unverlinkte Seite: nur ueber den Direktlink erreichbar. Das Weglassen aus
    # der Sitemap allein genuegt dafuer nicht — eine Suchmaschine, die die URL
    # anderswoher kennt (geteilter Link, Referrer, Browserleiste), indexiert sie
    # trotzdem. Erst das robots-Meta haelt sie draussen. "nofollow" dazu, damit
    # von hier aus auch die eingebetteten Clipdateien nicht aufgenommen werden;
    # die stehen aus demselben Grund nicht in der Sitemap.
    if cfg.get('noindex'):
        z.append('<meta name="robots" content="noindex, nofollow">')
    z += [
         f'<link rel="canonical" href="{url}">',
         f'<link rel="icon" href="{auf}{zeichen(datei)}.svg" type="image/svg+xml">',
         f'<link rel="icon" href="{auf}{zeichen(datei)}-32.png" sizes="32x32" type="image/png">',
         f'<link rel="apple-touch-icon" href="{auf}apple-touch-icon.png">',
         f'<meta property="og:type" content="{cfg.get("typ", "article")}">',
         f'<meta property="og:site_name" content="{SEITENNAME}">',
         '<meta property="og:locale" content="de_CH">',
         f'<meta property="og:title" content="{html.escape(titel, quote=True)}">',
         f'<meta property="og:description" content="{html.escape(b, quote=True)}">',
         f'<meta property="og:url" content="{url}">',
         f'<meta property="og:image" content="{BASIS}og-bild.png">',
         '<meta name="twitter:card" content="summary_large_image">',
         '<script type="application/ld+json">',
         json.dumps(jsonld(url, cfg, titel, komp, ist_thema), ensure_ascii=False, indent=1),
         '</script>',
         MARKE_ZU]
    return '\n'.join(z)


def fuss(datei, cfg):
    """Footer der Seite, samt Marken. Fachneutral: was je Fach anders ist, steht in
    SEITENNAME, FUSS_UNTERTITEL und in SEITEN (ort)."""
    auf = '../' * datei.count('/')
    z = [FUSS_AUF, '<footer class="site-footer">',
         f'  <p><strong>{SEITENNAME}</strong> — {FUSS_UNTERTITEL}</p>']
    if cfg.get('ort'):
        z.append(f"  <p>{cfg['ort']}</p>")
    z.append('  <p>© 2026 Raphael Arnold Kohler · <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.de" '
             'target="_blank" rel="noopener">CC BY-NC 4.0</a></p>')
    extra = (f'<a href="{auf}leitprogramme.html">Alle Leitprogramme</a> · <a href="{auf}clips.html">Clips</a> · '
             if datei.startswith('leitprogramme/') else '')
    z.append(f'  <p>{extra}<a href="{auf}feedback.html">Kontakt &amp; Feedback</a> · '
             f'<a href="{auf}rechtliches.html">Rechtliches &amp; Datenschutz</a></p>')
    z.append(f'  <p>Keine Cookies · Kein Tracking · Version {VERSION} · Stand {VERSION_STAND}</p>')
    z += ['</footer>', FUSS_ZU]
    return '\n'.join(z)


FUSS_MARKEN = re.compile(re.escape(FUSS_AUF) + r'.*?' + re.escape(FUSS_ZU), re.S)
FUSS_ALT = re.compile(r'<footer class="site-footer">.*?</footer>', re.S)


def fuss_ausserhalb(s):
    """site-footer, der nicht zwischen den FUSS-Marken steht (fuer --check)."""
    return bool(FUSS_ALT.search(FUSS_MARKEN.sub('', s)))


def einsetzen(datei, cfg):
    pfad = os.path.join(ROOT, datei)
    s = open(pfad, encoding='utf-8').read()
    neu = block(datei, cfg, s)
    if MARKE_AUF in s:
        s2 = re.sub(re.escape(MARKE_AUF) + r'.*?' + re.escape(MARKE_ZU), lambda _: neu, s, flags=re.S)
    else:
        m = re.search(r'</title>\n?', s)
        assert m, f'{datei}: kein <title>'
        s2 = s[:m.end()] + neu + '\n' + s[m.end():]
    if cfg.get('fuss', True):
        f = fuss(datei, cfg)
        if FUSS_AUF in s2:
            s2 = FUSS_MARKEN.sub(lambda _: f, s2, count=1)
        elif FUSS_ALT.search(s2):                       # einmalige Umstellung
            s2 = FUSS_ALT.sub(lambda _: f, s2, count=1)
    return s, s2


def zeilenbilanz(alt, neu):
    """Wie viele Zeilen kaemen dazu, wie viele fielen weg."""
    plus = minus = 0
    for z in difflib.unified_diff(alt.splitlines(), neu.splitlines(), lineterm='', n=0):
        if z.startswith('+') and not z.startswith('+++'):
            plus += 1
        elif z.startswith('-') and not z.startswith('---'):
            minus += 1
    return plus, minus


def sitemap():
    eintraege = []
    for datei in SEITEN:
        if SEITEN[datei].get('noindex'):
            continue
        eintraege.append((BASIS + datei, git_datum(datei),
                          '1.0' if datei == 'index.html' else
                          '0.8' if datei.startswith(('grundlagen/', 'schwerpunkt/')) else '0.5'))
    z = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, datum, prio in eintraege:
        z += ['  <url>', f'    <loc>{url}</loc>', f'    <lastmod>{datum}</lastmod>',
              f'    <priority>{prio}</priority>', '  </url>']
    z.append('</urlset>')
    return '\n'.join(z) + '\n'


ROBOTS = f"""# {SEITENNAME} — alles darf indexiert werden.
User-agent: *
Allow: /

Sitemap: {BASIS}sitemap.xml
"""


def main(argv):
    ap = argparse.ArgumentParser(
        prog='build-seo.py',
        description='Setzt die generierten Kopfbloecke und Footer in die Seiten und schreibt '
                    'sitemap.xml und robots.txt. Gepflegt wird die Tabelle SEITEN '
                    'im Skript, nie der Block in der Seite.',
        epilog='Ohne Schalter wird geschrieben.')
    modus = ap.add_mutually_exclusive_group()
    modus.add_argument('--check', action='store_true',
                       help='nur pruefen, nichts schreiben; Exit 1, wenn etwas veraltet ist, '
                            'Exit 2 bei einem Footer ausserhalb der FUSS-Marken '
                            '(so ruft der Pre-Flight das Skript auf)')
    modus.add_argument('--dry-run', action='store_true',
                       help='Trockenlauf: zeigt, was sich aendern wuerde, und schreibt nichts')
    ap.add_argument('--diff', action='store_true',
                    help='nur mit --dry-run: zusaetzlich die betroffenen Zeilen zeigen')
    a = ap.parse_args(argv)
    if a.diff and not a.dry_run:
        ap.error('--diff gibt es nur zusammen mit --dry-run')

    schreiben = not (a.check or a.dry_run)
    aenderungen = []                         # (Name, alter Stand, neuer Stand)

    for datei, cfg in SEITEN.items():
        alt, neu = einsetzen(datei, cfg)
        if alt != neu:
            aenderungen.append((datei, alt, neu))
            if schreiben:
                open(os.path.join(ROOT, datei), 'w', encoding='utf-8').write(neu)

    for name, inhalt in (('sitemap.xml', sitemap()), ('robots.txt', ROBOTS)):
        pfad = os.path.join(ROOT, name)
        alt = open(pfad, encoding='utf-8').read() if os.path.exists(pfad) else ''
        if alt != inhalt:
            aenderungen.append((name, alt, inhalt))
            if schreiben:
                open(pfad, 'w', encoding='utf-8').write(inhalt)

    namen = [n for n, _, _ in aenderungen]

    ausserhalb = [d for d, c in SEITEN.items() if c.get('fuss', True)
                  and fuss_ausserhalb(open(os.path.join(ROOT, d), encoding='utf-8').read())]
    if a.check and ausserhalb:
        print('FEHLER: site-footer ausserhalb der FUSS-Marken:', ', '.join(ausserhalb))
        return 2                           # Pre-Flight: Fehler, nicht nur Warnung

    if a.check:
        if aenderungen:
            print('SEO-Metadaten/Footer VERALTET:', ', '.join(namen))
            return 1
        print(f'SEO-Metadaten aktuell ({len(SEITEN)} Seiten).')
        return 0

    if a.dry_run:
        if not aenderungen:
            print(f'[Trockenlauf] nichts zu tun — {len(SEITEN)} Seiten, sitemap.xml '
                  f'und robots.txt sind aktuell.')
            return 0
        print(f'[Trockenlauf] nichts geschrieben. {len(aenderungen)} Datei(en) '
              f'wuerden sich aendern:')
        for name, alt, neu in aenderungen:
            plus, minus = zeilenbilanz(alt, neu)
            print(f'  {name:<52s} +{plus} / -{minus} Zeilen')
            if a.diff:
                for z in difflib.unified_diff(
                        alt.splitlines(), neu.splitlines(),
                        fromfile=name + '  (jetzt)', tofile=name + '  (neu)',
                        lineterm='', n=1):
                    print('    ' + z)
        return 0

    print(f'{len(SEITEN)} Seiten mit Metadaten versehen, sitemap.xml und robots.txt geschrieben.')
    if aenderungen:
        print('  geändert:', ', '.join(namen))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
