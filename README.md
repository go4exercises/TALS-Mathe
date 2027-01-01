# Mathe begreifbar — Interaktives Lernmaterial

> **Freies, interaktives Lernmaterial für die Berufsmaturität Technik, Architektur, Life Sciences (TALS)**
> Struktur 1:1 nach RLP 2030 · Notation nach *Formeln, Tabellen, Begriffe* (Orell Füssli) · GitHub Pages

**Version 2.0 · Stand 10. Oktober 2026** · [Online-Ausgabe](https://mathe.begreifbar.ch/)

---

## Über dieses Projekt

Dieses Repository enthält ein vollständiges, interaktives Mathematik-Lehrmittel für die Berufsmaturität in den Ausrichtungen **Technik, Architektur und Life Sciences (TALS)**.

Die Inhalte richten sich an Lernende der Berufsmaturität sowie an Lehrpersonen, die ihr Unterrichtsmaterial ergänzen oder teilen möchten. Alle Seiten sind frei zugänglich, ohne Registrierung, ohne Werbung — direkt im Browser.

Alle 31 RLP-Teilgebiete sind ausgearbeitet und verfügbar — dazu kommen die TALS-Ergänzungen 3.6 Betragsfunktionen und 4.3d Ebenen (über den RLP hinaus). Das Material wird laufend gepflegt und erweitert.

---

## Was Version 2.0 dazubringt

- **44 Leitprogramme nach Kapitelmuster** (Stand 27.12.2026; je Themenseite eines; sichtbar unter *Nachschlagen → Leitprogramme*). Im
  Dezember 2026 kamen 26 dazu: im Grundlagenfach 1.1–1.4, 2.1, 3.1, 4.1–4.3 und 5.1, im
  Schwerpunktfach 1.1–1.3, 2.1, 2.2a–c, 3.1, 4.1, 4.2a–c und 4.3a–d. Schon vorher:
  Quadratische, lineare, Potenz- und Wurzel-, Polynom-, Exponential- und Logarithmus-,
  trigonometrische und Betragsfunktionen; lineare und quadratische Gleichungen;
  Textaufgaben modellieren; Dreiecke, Vierecke, Kreis und Kreisteile, Ähnlichkeit;
  trigonometrische Berechnungen, Einheitskreis, trigonometrische Gleichungen. Je Kapitel
  ein Einführungs- und ein Kontrollclip mit Fragen, eine Simulation mit Aufgabenleiste,
  Übungen mit Rückmeldung, «Gemischt üben» vor dem Schluss; Gesamttest und Bewertungspaket als PDF. Die älteren
  Leitprogramme sind seit 30.11.2026 nicht mehr verlinkt.
- **18 Präsentationen** für den Unterricht am Beamer (*Nachschlagen → Präsentationen*): vier zum Grundlagenfach,
  seit 24.12.2026 je eine zu den 14 Teilgebieten des Schwerpunktfachs.
- **Vertonte Clips:** 391 zu den Themenseiten, dazu 475 Clips der Leitprogramme und
  Übungsprüfungen; *Nachschlagen → Clips* zeigt 811, ohne die der ausgeblendeten alten Leitprogramme — alle mit Tonspur; die Aussprache der Stimme nach Hörproben abgestimmt.
- **Kompetenzmatrix** (*Nachschlagen → Kompetenzmatrix*, seit 28.12.2026): je Kompetenz des Lehrplans das passende Material, Prüfaufgaben in drei
  Stufen und eine Selbsteinschätzung, die im eigenen Browser bleibt; getrennt nach Grundlagen- und Schwerpunktfach. Gepflegt in
  `scripts/kompetenzen_*.py`, gebaut mit `python3 scripts/build-kompetenzen.py`.
- **Lernpfade** (*Nachschlagen → Lernpfade*, seit 30.12.2026, zu allen 33 Teilgebieten: 673 Aufgaben im Grundlagenfach, 625 im Schwerpunktfach): Übungsaufgaben zu einem Teilgebiet
  in vier Stufen, je mit Resultat und Lösungsweg; Richtig/Falsch und Zuordnen zum Anklicken; filtern, ordnen und als Aufgabenblatt drucken. Verlinkt
  aus Startseite, Themenseite, Leitprogramm und Kompetenzmatrix.
- **40 Kurzserien** mit Zeitlimit und Auswertung, ohne und mit Hilfsmitteln, für beide Fächer (seit 7. Dezember 2026,
  *Nachschlagen → Werkzeuge*).
- **Simulationen und Werkzeuge** als eigene Rubriken mit Übersicht; der
  **Notationstrainer** ist nach `werkzeuge/` umgezogen (die alte Adresse leitet weiter).
- **Keine fremden Hosts:** Schriften und MathJax werden lokal ausgeliefert.
- **Anleitung** zu allen Lehrmitteln und Lernformen auf [begreifbar.ch/anleitung](https://begreifbar.ch/anleitung/) (Menü *Über → Anleitung*);
  der Knopf oben links führt von jeder Seite zu begreifbar.ch.
- **Suche** über Themenseiten, Clips, Leitprogramme, Glossar und Formelsammlung.
- **Eine Version für das ganze Lehrmittel:** Der Footer jeder Seite wird erzeugt und
  trägt dieselbe Versionszeile.

## Was Version 1.0 enthält

- **47 Themenseiten** — alle 31 RLP-Teilgebiete plus die TALS-Ergänzungen 3.6 und 4.3d
  und der Modellier-Baukasten 2.M für Textaufgaben
- **Interaktive Canvas-Animationen** auf jeder Seite, mit Rollover-Hinweisen
  „Worauf achten?" und „Erkenntnis"
- **391 Clips** — kurze, vertonte Animationen, die einen Gedankengang Zeile für Zeile
  aufbauen (zusammen 363:47 min, davon 223 zu den Animationen der Seiten); auf der Themenseite und gesammelt unter *Nachschlagen → Clips*.
  22 davon führen den Taschenrechner TI-30X Pro MathPrint vor — jeweils dort, wo sein
  Stoff steht, nicht in einem eigenen Kapitel
- **Volltextsuche** über alle Seiten, Glossar und Formelsammlung (Tastenkürzel `/`)
- **Zusatzmaterial je Thema**: Handout, Teste dich selbst, Aufgabenserie (Druckseiten)
  und ein Anki-Deck
- **Leitprogramme** — zum selbstständigen Durcharbeiten, in zwei Arten: *nach Thema*
  mit Vorwissenstest, Kapiteln und Gesamttest (*Potenzen*, *Quadratische Gleichungen*,
  *Gleichungssysteme*), und *nach Prüfungsbogen*, wo jede Teilaufgabe einer
  Übungsprüfung ihren eigenen Clip, ihre Musterlösung und ihre Punktezeile bekommt
- **Nachschlagen**: Glossar, Formelsammlung, Clips und Leitprogramme
- **Rechtliches & Datenschutz** — keine Cookies, kein Tracking

---

## Ziele

- Den gesamten TALS-Mathematikstoff **strukturiert, verständlich und interaktiv** aufbereiten
- Die **Lehrplanstruktur des RLP 2030** (SBFI, 13. Juni 2025) **1:1 abbilden** — jedes der 31 Teilgebiete hat eine eigene Seite (umfangreiche Teilgebiete werden per Sub-Split auf mehrere Seiten aufgeteilt, siehe STYLEGUIDE §4.1; aktuell betrifft das im Grundlagenfach 2.2 → a/b und 5.2 → a–d, im Schwerpunktfach 2.2 → a/b/c, 3.2 → a/b, 3.4 → a/b, 4.2 → a/b/c und 4.3 → a–d)
- **Notation und Symbolik** konsistent nach *Formeln, Tabellen, Begriffe* (Orell Füssli Lehrmittel) halten
- Formeln in **echtem LaTeX** darstellen (via MathJax), wie aus gedruckten Lehrmitteln gewohnt
- Ein **didaktisches Design-System** verwenden, das auf jeder Seite gleich funktioniert:

| Farbe | Bedeutung |
|-------|-----------|
| 🔵 Blau | Definition / Begriff |
| 🟢 Grün | Beispiel / Rechenweg / Lösung |
| 🟠 Orange | Aufgabe / Übung |
| 🔴 Rot | Häufiger Fehler / Achtung |
| 🟣 Lila | Beweis / Herleitung |

---

## Inhalt — 31 Teilgebiete in 9 Lerngebieten

### Grundlagenfach — RLP 2030, Kap. 6.4.4.1 Gruppe 1 (200 Lektionen, 18 Teilgebiete + 1 Praxisbeispiel)

| Nr. | Teilgebiet | Status |
|-----|------------|--------|
| 1.1 | Grundlagen | ✅ verfügbar |
| 1.2 | Zahlen und zugehörige Grundoperationen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 1.3 | Grundoperationen mit algebraischen Termen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 1.4 | Zehnerpotenzen und Quadratwurzeln  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.1 | Grundlagen | ✅ verfügbar |
| 2.2a | Lineare Gleichungen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.2b | Quadratische Gleichungen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.3 | Lineare Gleichungssysteme  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.1 | Grundlagen | ✅ verfügbar |
| 3.2 | Lineare Funktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.3 | Quadratische Funktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 4.0 | Praxisbeispiel BM2-Klasse  *(über RLP hinaus — Datenerhebung als Anwendungsfall)* | ✅ verfügbar |
| 4.1 | Grundlagen | ✅ verfügbar |
| 4.2 | Diagramme | ✅ verfügbar |
| 4.3 | Masszahlen | ✅ verfügbar |
| 5.1 | Grundlagen | ✅ verfügbar |
| 5.2a | Dreiecke | ✅ verfügbar |
| 5.2b | Vierecke | ✅ verfügbar |
| 5.2c | Kreis und Kreisteile | ✅ verfügbar |
| 5.2d | Zentrische Streckung und Ähnlichkeit | ✅ verfügbar |
| 5.3 | Trigonometrische Berechnungen | ✅ verfügbar |
| 5.4 | Einheitskreis  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 5.5 | Trigonometrische Gleichungen | ✅ verfügbar |

### Schwerpunktfach — RLP 2030, Kap. 7.4.4 (200 Lektionen, 13 Teilgebiete + 2 Ergänzungen)

| Nr. | Teilgebiet | Status |
|-----|------------|--------|
| 1.1 | Grundlagen | ✅ verfügbar |
| 1.2 | Potenzen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 1.3 | Logarithmen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.1 | Grundlagen | ✅ verfügbar |
| 2.2a | Potenz-, Wurzel- und rationale Gleichungen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.2b | Exponential- und logarithmische Gleichungen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 2.2c | Betrags- und Polynomgleichungen, Ungleichungen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.1 | Grundlagen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.2a | Potenzfunktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.2b | Wurzelfunktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.3 | Polynomfunktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.4a | Exponentialfunktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.4b | Logarithmusfunktionen  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 3.5 | Trigonometrische Funktionen | ✅ verfügbar |
| 3.6 | Betragsfunktionen  *(Ergänzung TALS — über den RLP hinaus)* | ✅ verfügbar |
| 4.1 | Grundlagen | ✅ verfügbar |
| 4.2a | Prismen und Zylinder | ✅ verfügbar |
| 4.2b | Pyramiden, Kegel und Stümpfe | ✅ verfügbar |
| 4.2c | Kugel und zusammengesetzte Körper | ✅ verfügbar |
| 4.3a | Vektorbegriff und Komponenten  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 4.3b | Skalarprodukt  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 4.3c | Geraden  *(auch ohne Hilfsmittel)* | ✅ verfügbar |
| 4.3d | Ebenen  *(Ergänzung TALS — über den RLP hinaus)* | ✅ verfügbar |

---

## Features

- **Interaktive Grafiken** — Schieberegler, Canvas-Koordinatensysteme, Steigungsdreiecke
- **LaTeX-Formeln** via MathJax SVG — identische Darstellung wie gedruckte Lehrmittel
- **Vertonte Clips** — eine Animation je Gedankengang, mit Sprecherton und Transkript
- **Aufklappbare Lösungen** — Aufgaben mit Musterlösung, die erst auf Wunsch sichtbar wird
- **Sticky Inhaltsverzeichnis** — auf Desktop immer sichtbar, auf Mobile als Dropdown
- **Breadcrumb-Navigation** — jederzeit weiss man, wo man ist
- **Prev/Next-Links** — direkter Sprung zum nächsten oder vorherigen Teilgebiet
- **Vollständig statisch** — kein Server, keine Datenbank, kein Login
- **Mobile-freundlich** — funktioniert auf Smartphone und Tablet

---

## Auffindbarkeit

Jede Seite trägt eine eigene Beschreibung, `canonical`, Open-Graph-Daten für
Link-Vorschauen und strukturierte Daten nach `schema.org/LearningResource` (LRMI) —
inklusive Lizenz, Bildungsstufe, Zielgruppe und der RLP-Kompetenzen, die direkt aus
der Seite gelesen werden. Dazu `sitemap.xml` und `robots.txt`.

```bash
python3 scripts/build-seo.py            # Metadaten, sitemap.xml, robots.txt schreiben
python3 scripts/build-seo.py --check    # prüft, ob sie zum Stand passen
```

Gepflegt wird die Tabelle `SEITEN` im Skript; der Block in den Seiten selbst ist
generiert. Die Suche nimmt `?q=…` entgegen (`…/index.html?q=parabel`), darauf stützt
sich die `SearchAction` in den strukturierten Daten.

---

## Technologie

```
HTML5 · CSS3 · JavaScript (vanilla) · MathJax 3.2.2 (lokal) · Schriften lokal
```

Kein Framework, kein Build-Schritt, keine Abhängigkeiten — jede `.html`-Datei
funktioniert direkt im Browser. Hosting via GitHub Pages.

**Keine Seite lädt etwas von einem fremden Host.** MathJax liegt unter
`vendor/mathjax/`, die Schriften unter `schriften/` — damit stimmt «keine Cookies,
kein Tracking» vollständig, und die Seiten laufen auch ohne Netz.

---

## Dateistruktur

```
index.html              ← Homepage (Übersicht aller Teilgebiete)
style.css               ← Gemeinsames Stylesheet (Design-System)
nav.js                  ← Navigation (Header, Breadcrumb, ToC, Prev/Next)
suche.js                ← Volltextsuche über die ganze Site
suchindex.js            ← GENERIERT — `python3 scripts/build-suchindex.py`
sitemap.xml             ← GENERIERT — `python3 scripts/build-seo.py`
robots.txt              ← GENERIERT — `python3 scripts/build-seo.py`
favicon.svg             ← Fachzeichen (blaue Kachel mit M), dazu favicon-32.png,
                          apple-touch-icon.png und og-bild.png (Link-Vorschau)
zeichen/                ← Zeichen im Browser-Tab je Seitenart und Hauptzeichen von begreifbar.ch
heim.css                ← Home-Knopf für Seiten ohne nav.js
mathlib.js              ← Canvas-Helper, Beschriftungen, Term-Parser, Zahlen-Formatierer
rechtliches.html        ← Verantwortlich, Haftung, Datenschutz
feedback.html           ← Kontakt & Feedback (Formular)
STYLEGUIDE.md           ← Verbindliche Konventionen für neue Themen
TEMPLATE.html           ← Vorlage für neue Teilgebiete
grundlagen/             ← 24 HTML-Dateien (g1-1 … g5-5, inkl. Sub-Splits und g2-modellieren)
schwerpunkt/            ← 23 HTML-Dateien (s1-1 … s4-3d, inkl. Sub-Splits)
leitprogramme/          ← Seiten zum selbstständigen Durcharbeiten
simulationen/           ← Modelle zum Beobachten und Verändern
werkzeuge/              ← Trainer und Rechner
lernpfade/              ← Übungsaufgaben mit Lösungsweg, generiert (Anleitung: HOWTO-lernpfade.md)
kurzserien/             ← 40 gemischte Serien mit Zeitlimit
praesentationen/        ← Foliensätze für den Beamer
clips/                  ← vertonte Clips (Drehbuch .json, der Rest GENERIERT)
scripts/                ← Bau- und Prüfskripte
downloads/              ← Materialien pro Teilgebiet
  README.md
  grundlagen/<datei-id>/  handout.html, aufgabenserie.html,
                          teste-dich-selbst.html, ankideck.apkg
  schwerpunkt/<datei-id>/  …
```

**Naming-Schema:** `<bereich><lerngebiet>-<teilgebiet>-<kurzname>.html`
Beispiele: `g3-2-lineare-funktionen.html`, `s4-3b-skalarprodukt.html`

---

## Lokal verwenden

Kein Build-Schritt nötig. Repository klonen oder als ZIP herunterladen, dann `index.html` im Browser öffnen.

```bash
git clone https://github.com/go4exercises/tals-mathe.git
cd tals-mathe
# index.html im Browser öffnen
```

---

## Online ansehen

👉 **[mathe.begreifbar.ch](https://mathe.begreifbar.ch/)**

*(Die alte Adresse `go4exercises.github.io/TALS-Mathe/` leitet weiterhin hierher um.)*

---

## Mitmachen / Feedback

Fehler gefunden, Verbesserungsvorschlag, fehlendes Thema?
→ [Issue erstellen](../../issues/new)

Beiträge sind willkommen — insbesondere:
- Korrekturen inhaltlicher Fehler
- Neue Aufgaben mit Lösungen
- Übersetzungen ins Französische oder Englische

---

## Lizenz

Dieses Lernmaterial steht unter der Lizenz
**Creative Commons Attribution–NonCommercial 4.0 International (CC BY-NC 4.0)**

| | |
|---|---|
| ✅ | Frei verwendbar für nicht-kommerzielle Zwecke |
| ✅ | Veränderungen und Anpassungen erlaubt |
| ✅ | Verwendung im Schulunterricht ausdrücklich erwünscht |
| ❌ | Keine kommerzielle Nutzung ohne Rückfrage |

---

## Quellen & Grundlagen

- **Rahmenlehrplan Berufsmaturität 2030** (RLP 2030, SBFI, 13. Juni 2025) — Lehrplanstruktur
- **Formeln, Tabellen, Begriffe** (Orell Füssli Lehrmittel) — Notation und Symbolik
- **MathJax** (mathjax.org, Apache 2.0) — LaTeX-Rendering im Browser, lokal ausgeliefert
- **Source Serif 4 / Source Sans 3 / Caveat / JetBrains Mono** (Fontsource, SIL OFL 1.1) — lokal ausgeliefert
- **Piper** (OHF-Voice, GPL-3.0) mit der Stimme *de_DE-thorsten* (Datensatz CC0) — Sprecherton der Clips

---

*Zürich, 10. Oktober 2026 · Version 2.0*
