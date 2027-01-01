# Leitprogramm Skalarprodukt (SP 4.3b) — Bauskripte

Seite: `leitprogramme/skalarprodukt.html` · Clips: `clips/s4-3b-lp-*.json` (zehn, Reihe «Skalarprodukt sehen») ·
PDFs: `downloads/leitprogramme/skalarprodukt/` · gebaut am 27.12.2026.

Vorwissen sind die Leitprogramme Vektoren: Komponenten (SP 4.3a), Trigonometrische Berechnungen (GF 5.3, Cosinussatz),
Einheitskreis (GF 5.4, Cosinus stumpfer Winkel) und Raumgeometrie: Grundlagen (SP 4.1, Hilfsdreieck im Quader). Keine
feste Aufgabe von dort kommt hier wieder vor; die festen Quader von Raumgeometrie: Grundlagen stehen in der Sperrliste.
Nicht hier: Geraden und Lote (→ Geraden im Raum), Ebenen (→ Ebenen im Raum), Vektorprodukt, Normalenform.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Planung im Kopfkommentar, Vortest, Kapitel, Festhalten, Aufgaben, Abschnitt Gesamttest; ruft `sperre.py`; Laufzeiten der Clipkarten aus den Drehbüchern; schaltet das MathJax-Paket `html` ein (für `\class{tx-…}`) |
| `seite.js` | sechs Simulationen mit Aufgabenleiste (Pfeile ziehen, auch mit Pfeiltasten), 14 Übungstypen mit Rückmeldung; `[/*FEST*/]` setzt `seite.py` ein |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst; Pfeile, Schatten, Winkelbögen als Figuren mit Formeln (bewegte Pfeile) |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) → `wortzeiten.json` |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Szenenenden (mit `--mitte` auch Szenenmitten) je Clip, für `.claude/tools/pruef-clip.mjs` |
| `sperre.py` | erzeugt die Sperrliste in Normalform aus Seite, Leisten, Drehbüchern, beiden `.tex` und der Themenseite; dazu drei Handlisten für das, was nicht als Text dasteht (`QUADER`, `PAARE`, `ARBEIT`); `python3 sperre.py` druckt Schlüssel mit Herkunft |
| `pruef-eigen.mjs` | 20 000 Würfe je Übungstyp gegen eine zweite, von Hand geführte Aufstellung der festen Aufgaben (`FEST` dort); `GEGENPROBE=1` leert die Sperrliste — dann müssen Treffer fallen |
| `pruef-sims.mjs` | jede Simulation im Browser: Formelsatz, Überstand, Farben, Ziehen mit der Maus, Pfeiltasten, Griffgrösse bei 360 px, Bildregel des Quaders über alle Stellungen, jede Leistenaufgabe lösbar; Bilder mit `SP=<Ordner>` |
| `pruef-eingaben.mjs` | unsinnige Eingaben (leer, Text, 1/0, 0/0) in jedem Feld jedes Übungstyps; rohes LaTeX im sichtbaren Text jeder Leistenaufgabe und Übung (MathJax läuft) |
| `pruef-klick.mjs` | Kontrollclips eingebettet im Leitprogramm bei 1600 und 390 px: jeder Fragekasten in der Bühne, Klickfragen mit echten Tipps (Ziel, Rand der Toleranz, knapp daneben, jede Falle) |
| `pruef-kasten.mjs` | Fragekasten jedes Kontrollclips in jedem Zustand (gestellt, jede Antwort, Tipp auf Ziel, jede Falle, daneben): ganz in der Bühne, nichts läuft über, keine Zeile verdeckt |
| `pruef-bewegung.mjs` | tastet die bewegten Szenen der Clips ab: Die Figuren ändern sich über die Zeit, kein NaN |
| `zahlen.py` | rechnet die Zahlen der Seite, der Clips und der PDFs in python3 nach (auch Punkte- und Zeitsumme) |

## Ablauf

```bash
python3 scripts/lp/skalarprodukt/seite.py
python3 .claude/skills/preflight/preflight.py leitprogramme/skalarprodukt.html
python3 scripts/build-lp-pdf.py skalarprodukt
```

Clips (immer mit Namen — `build-clips.py` ohne Namen schreibt die geteilten Sammeldateien neu):

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/skalarprodukt/clips.py
python3 scripts/build-clip-ton.py s4-3b-lp-<name>
python3 scripts/lp/skalarprodukt/wortzeiten.py <name>
python3 scripts/lp/skalarprodukt/clips.py                       # Anker auf die gemessenen Wörter
python3 scripts/build-clip-fragen-ton.py s4-3b-lp-kontrolle-<name>   # nur Kontrollclips
python3 scripts/lp/skalarprodukt/kuerzen.py <name>
python3 scripts/build-clips.py s4-3b-lp-<name>
python3 scripts/lp/skalarprodukt/seite.py                       # Laufzeiten der Clipkarten
```

Ändert nur, was auf der Bühne steht (Formel, Notiz, Figur), genügen `clips.py` und `build-clips.py s4-3b-lp-<name>`.

## Prüfen

```bash
python3 -m http.server 8964 &      # im Repo-Root; am Schluss per PID beenden
python3 scripts/lp/skalarprodukt/zahlen.py
node scripts/lp/skalarprodukt/pruef-eigen.mjs
node scripts/lp/skalarprodukt/pruef-eingaben.mjs
SP=<Ordner> node scripts/lp/skalarprodukt/pruef-sims.mjs
BILDER=<Ordner> node scripts/lp/skalarprodukt/pruef-klick.mjs
BILDER=<Ordner> node scripts/lp/skalarprodukt/pruef-kasten.mjs
node scripts/lp/skalarprodukt/pruef-bewegung.mjs
node .claude/tools/pruef-uebungen.mjs leitprogramme/skalarprodukt.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/skalarprodukt.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/skalarprodukt.html
node .claude/tools/pruef-fragen.mjs s4-3b-lp-kontrolle-<name>
SP=<Ordner> node .claude/tools/pruef-clip.mjs clips/s4-3b-lp-<name>.html $(python3 scripts/lp/skalarprodukt/szenenzeiten.py <name> --mitte)
```

## Umfang

- **Zeit:** 10 + 40 + 45 + 40 + 40 + 45 + 45 = 265 min, sechs Lektionen (Vortest, fünf Kapitel, Gesamttest).
- **Punkte:** Vortest 10 · Aufgabenblöcke 12 / 12 / 12 / 13 / 15 · Gesamttest 25 (Teil A 13, Teil B 12), rund 45 min, fünf Seiten.
- **Kapitel:** 1 Komponentenformel und Rechenregeln · 2 geometrische Bedeutung (Länge mal Schatten, Vorzeichen, senkrecht) ·
  3 Zwischenwinkel · 4 Normalprojektion und Arbeit · 5 Winkel in Figuren (Dreieck, Viereck, Quader).
- **Gesamttest:** Teil A ohne Rechner — G1 Rechnen und Regeln → Kapitel 1 · G2 Schatten am Bild lesen und beide Formeln
  vergleichen, Vorzeichen, Parameter in beiden Vektoren (geübt in 2c (iii)), vom Produkt zum Schatten → 2 ·
  G3 (5 P) Normalprojektion zeichnen, rechnen, Länge, Probe; Winkel aus der Arbeit → 4. Teil B mit Rechner — G4 Winkel im Raum mit Fehlersuche → 3 ·
  G5 Parallelogramm → 5 · G6 Quader mit zweitem Weg über das rechtwinklige Dreieck → 5 (und 3).

## Festlegungen

- **Das Skalarprodukt ist eine Zahl.** Darum gibt es kein Produkt dreier Vektoren ohne Klammer und kein Kürzen
  (Festhalten 1, Aufgaben 1c, 1d, Gesamttest G1d).
- **Zwei Formeln, eine Grösse:** Die Gleichheit von \(a_1b_1 + a_2b_2\) und \(|\vec a| \cdot |\vec b| \cdot \cos\varphi\) wird mit dem
  Cosinussatz begründet (Festhalten 2, aus Trigonometrische Berechnungen aufgerufen), nicht bloss behauptet.
- **Senkrecht nur für Vektoren ungleich dem Nullvektor:** \(\vec a \cdot \vec b = 0\) heisst «senkrecht» nur, wenn keiner der
  beiden der Nullvektor ist; der Nullvektor hat keine Richtung und keinen Zwischenwinkel (Simulation 2 und 3, Übung «senkrecht»).
- **Zwischenwinkel in \([0^\circ;\,180^\circ]\).** Die Vorzeichentabelle (Kapitel 2) nennt \(0^\circ\) in der
  positiven Zeile als «gleich gerichtet», \(180^\circ\) in der negativen als «entgegengesetzt» (nicht «spitz» und «stumpf»);
  so zeigen es auch die Simulationen und die Diagnosen. Die Vorzeichenregel bleibt.
- **Winkel an einer Ecke:** beide Vektoren von der Ecke weg. Zeigt einer zur Ecke hin, entsteht der Nebenwinkel
  (Simulation 5 mit Schalter, Festhalten 5, Aufgabe 5e, Gesamttest G5).
- **Normalprojektion:** \(\vec b_a\) ist ein Vektor (Faktor \(\frac{\vec a \cdot \vec b}{|\vec a|^2}\) mal \(\vec a\)); seine Länge trägt
  Betragsstriche: \(|\vec b_a| = \frac{|\vec a \cdot \vec b|}{|\vec a|}\). Probe: Das Lot \(\vec b - \vec b_a\) steht senkrecht auf \(\vec a\).
- **Cosinus nicht vorrunden:** Der Winkel wird aus dem ungerundeten Bruch gerechnet; angezeigte Cosinuswerte tragen vier
  Dezimalen und «≈». Im Gesamttest gilt eine einzige Regel (Anleitung, KI-Auftrag, Raster): Ein Winkel zählt, wenn er
  höchstens 0.05° vom genauen Wert abweicht; ein vorgerundeter Cosinus kostet den Punkt nur, wenn der Winkel deshalb
  ausserhalb liegt. `zahlen.py` rechnet jedes Beispiel des Rasters gegen diese Grenze.
- **Raster:** (E) und (A) stehen nur auf Zeilen ohne Vorgänger; Winkelzeilen sind Folgezeilen. So kostet ein Rechenfehler
  überall genau einen Punkt. Winkel in G4 (b), G5 (b), G6 (b) sind «mit dem Skalarprodukt» verlangt (steht in der
  Anleitung und in jeder Aufgabe); der Cosinussatz gibt dort keinen Punkt, und ohne Vektoren, Skalarprodukt und Beträge
  gibt die Winkelzeile 0. G5 (c) gehört seit 27.12.2026 nicht mehr zu diesen strengen Zeilen: Dort genügen die beiden
  Vektoren von B weg mit ihrem Skalarprodukt, der Winkel darf als 180° − α folgen. Die Anleitung nennt G3 (e) und G6 (d)
  als Winkel ohne Skalarprodukt und sagt, dass G5 (b) zwei Punkte gibt. G4 (c) ist kein Folgepunkt: Wer in (a) selbst
  das Minus verliert und Bens Wert erhält, bekommt (c) nur, wenn der Vorzeichenfehler trotzdem benannt ist.
- **«Über Kreuz»:** `vpaar` verwirft in der Ebene Würfe mit \(a_1 = a_2\) oder \(b_1 = b_2\), weil dort «über Kreuz
  multipliziert» zufällig stimmt; `pruef-eigen.mjs` zählt solche Würfe (muss 0 sein).
- **Namen der Vektoren in den Bildern:** `vname()` rückt einen Namen weg, wenn dort ein Achsenname, ein Griff oder eine andere Beschriftung steht.
- **Zieh-Simulationen:** `touch-action:none` liegt auf dem `<svg>` (Chromium beachtet es auf inneren Elementen nicht). Das ✓
  fällt erst beim Loslassen, und die Formelzeile behält ihre grösste Höhe, damit das Bild beim Ziehen nicht springt.
  `pruef-sims.mjs` löst jede Leistenaufgabe auch mit echtem Finger (CDP, 360 px); `GEGENPROBE=1` nimmt die Regel weg.
- **Clipzeiten:** Ergebnisse erscheinen auf dem gesprochenen Wort (`stufen`); Anker, die Whisper anders schreibt, werden
  unscharf gesucht (`clips.py` meldet sie). `kuerzen.py --dehnen` verlängert Szenen, deren letzte Einblendung sonst zu spät käme.
- **Schreibweise:** Vektoren als Spalten (`pmatrix`), die Themenseite schreibt `\binom`; Punkte \(A(x \mid y)\).
- **Rechner:** nur «\(\cos^{-1}\) im Modus DEG». Keine Tastenfolgen, keine Anzeige behauptet.
- **Farben:** blau = \(\vec a\) · orange = \(\vec b\) · grün = Schatten, Ergebnis · rot = negativer Fall, Gegenbeispiel ·
  Tinte = Lot, Hilfslinien. Gleich auf der Seite, in den Simulationen und in den Clips.
- **Sperrliste:** entsteht bei jedem Lauf von `seite.py` neu. Was nicht als zwei Spalten im Text steht (Zielstellungen der
  Leisten, Pfeile der Clipbilder, Paare mit eingesetztem Parameter), steht in `PAARE` in `sperre.py`. Kommt eine feste Aufgabe
  dazu, gehört sie zusätzlich in die zweite Aufstellung `FEST` in `pruef-eigen.mjs` — dort fiel am 27.12.2026 auf, dass
  das Makro `\vk{…}` der `.tex`-Quellen und die Clipbilder nicht gelesen wurden.
- **Fragekasten:** Frage, drei Antworten in einer Zeile und die längste Rückmeldung müssen in die Bühne passen (Unterkante
  höchstens 1080 px in Bühnenmass). Am 27.12.2026 ragten vier Fragen bis 135 px hinaus; darum kurze Antworten und
  Rückmeldungen, und nach jeder Textänderung `pruef-kasten.mjs`.
- **Klickfragen:** Ziel ist ein Punkt (Pfeilspitze, Ecke) mit Toleranz 0.9 Einheiten; die Kandidaten liegen mindestens
  2.2 Einheiten auseinander, keiner teilt den Ort mit dem Ziel.
