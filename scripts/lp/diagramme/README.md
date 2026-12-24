# Bauskripte: Leitprogramm Diagramme

Leitprogramm zur Themenseite GF 4.2 (`grundlagen/g4-2-diagramme.html`), gebaut am 24.12.2026 im Kapitelmuster
(HOWTO-leitprogramme §4). Fünf Kapitel: Merkmal, Häufigkeit, Balken- und Kuchendiagramm · Klassen und Histogramm ·
Form einer Verteilung · Boxplot · Streudiagramm und Diagrammwahl. Folgt im Lernweg auf 4.1 (Stichprobe, Urliste,
Rangliste, Tabellenkalkulation, Datenqualität: dort) und kommt ohne Masszahlen aus (Mittelwert, Standardabweichung,
Quartilsabstand als Streumass, Ausreisserregel: 4.3). Der Boxplot gehört laut RLP zu 4.2 (K1).

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/diagramme.html` (Gerüst beim ersten Lauf aus `lineare-gleichungen.html`, danach aus der eigenen Seite; Inhalt hier; Clipzeiten aus den Drehbüchern; Sperrliste aus `FEST`; jede feste Zahl als `assert`) | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | fünf Simulationen mit Aufgabenleiste (Vom Zählen zum Diagramm · Klassenbreite · Form · Vom Wert zum Boxplot · Punktwolke), 10 Übungstypen, Zeichner `histoSvg`, `boxSvg`, `wolkeSvg` für Übungen und feste Bilder (`.bildchen`) | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g4-2-lp-*.json` (Reihe «Daten darstellen») | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |
| `pruef-sims.mjs` | löst jede Aufgabe der fünf Leisten, prüft die Anzeigen an den Reglerenden und seitliches Scrollen, legt Bilder bei 360/1280/1600 px hell und dunkel ab | `node … http://127.0.0.1:<port> <bildordner>` |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp gegen die Sperrliste | `node … http://127.0.0.1:<port>` |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/diagramme/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py /diagramme/`.

## Reihenfolge beim Bauen

```sh
python3 scripts/lp/diagramme/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g4-2-lp-<name>
python3 scripts/lp/diagramme/wortzeiten.py <name>
python3 scripts/lp/diagramme/clips.py                 # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g4-2-lp-<name>             # nur Kontrollclips
python3 scripts/build-clips.py           g4-2-lp-<name>
python3 scripts/lp/diagramme/seite.py                 # Clipzeiten
```

Zeiten im Drehbuch stehen als Anker (`'@wort'`, `'@wort#2'`, `'@wort+0.6'`); hat Whisper ein Wort anders
geschrieben, wird zwischen den Nachbarn interpoliert (Liste am Ende der Ausgabe von `clips.py`).

**Nur einzelne Szenen neu sprechen** (nach geändertem Sprechtext): `clips.py` behält die gemessene Dauer einer Szene
auch dann, wenn ihr Text geändert hat (Rückfall über den Szenennamen) — `build-clip-ton.py <clip> --szenen N` braucht
sie, weil die alte Spur zur Drehbuchlänge passen muss. Stehen in der Szene Anker, die vor dem Vertonen nur geschätzt
sind, bläht der erste Lauf die Dauer auf (letzter Einsatz + Nachlauf): nach `wortzeiten.py` und `clips.py` dieselbe
Szene nochmals mit `--szenen N` sprechen, dann wieder `wortzeiten.py` und `clips.py`. Fragetöne einzeln:
`build-clip-fragen-ton.py <clip> --fragen N`.

## Sperrliste der Übungen

`FEST` in `seite.py` sammelt jede feste Zahlenangabe (Clips, Simulationen, Kapitelaufgaben, Vortest, Gesamttest,
Themenseite); daraus entsteht `SPERRE` in der Seite. Schlüssel je Typ: `hn|h|n` (Anteil, Winkel),
`kz|unten|oben|sortierte Werte` (Klasse auszählen), `fr|n|min|max` (Faustregel), `hf|Häufigkeiten` (Form, aus
Bild oder Tabelle), `li|sortierte Werte` (fünf Kennzahlen), `bp|fünf Kennzahlen` (Boxplot lesen). Die Fallbeispiele
der Typen `typ`, `zusammenhang` und `diagrammwahl` (`sz|…`, `pw|…`) sind eigene Texte und werden nicht gesperrt.
**Neue feste Zahl = Eintrag in `FEST`**, danach `pruef-sperre.mjs`.

## Entscheide

- **Quartile:** Median der unteren und der oberen Hälfte der Rangliste; bei ungeradem n gehört der Median zu
  keiner Hälfte (wie auf der Themenseite). Tabellenkalkulationen rechnen anders — das Bewertungspaket nennt es.
- **Antennen** reichen bis zum kleinsten und zum grössten Wert. Die Ausreisserregel (1.5 Boxlängen) und der
  Quartilsabstand als Streumass gehören zu 4.3; Kapitel 4 verlinkt die Simulation `simulationen/boxplot.html`
  unter «Mehr dazu» statt sie nachzubauen.
- **Schiefe** heisst nach der Seite, auf der die Verteilung lang ausläuft (rechtsschief = Schwanz rechts).
- **Gipfel:** benachbarte gleich hohe Säulen sind ein Gipfel (`gipfel()` in `seite.py` und `seite.js`).
- **Klassen** halboffen `[a; b[`, auch die letzte (die Themenseite schliesst in A2 die letzte Klasse).
- **Faustregel** für die Klassenzahl: etwa Wurzel aus n; Breite = Spannweite durch Klassenzahl, auf eine runde
  Zahl aufgerundet. «Spannweite» wird im Clip `klassen` eingeführt.
- **Wörter:** Balkendiagramm (auch für senkrechte Balken, wie im RLP), Kuchendiagramm (Kreisdiagramm), Antennen
  (nicht «Whisker»), Streudiagramm und Punktwolke.
- **Simulationen nennen das Ergebnis nicht:** Simulation 1 zeigt weder Anteil noch Winkel, Simulation 3 nennt
  die Form nicht — die Aufgaben der Leiste verlangen sie.
- **Simulation 2** nutzt die 60 Körpergrössen der Themenseite ohne eine 170 (`assert` in `seite.py` vergleicht
  die Liste in `seite.js` damit).
- **Zusammenhang ist keine Ursache:** Kapitel 5 bleibt beim Beschreiben (Richtung, Stärke, einzelner Punkt);
  Korrelationskoeffizient und Regressionsgerade fehlen (nicht im RLP von 4.2).
- **Gesamttest:** je Kapitel eine Aufgabe, jede mit einer Begründung oder Fehlersuche; 26 Punkte, rund 35 Minuten. Karofelder für Balkendiagramm und Histogramm sind vorgedruckt; das Raster regelt eigens: andere Quartilverfahren (Tabellenkalkulation), Klassen ]a; b], «multimodal» für zwei Gipfel.
- **Kein «Prüfung»:** Vortest, Selbsttest, Gesamttest.

## Farben — eine Farbe, eine Bedeutung

1 blau = Daten, einzelner Wert, eigener Punkt · 2 orange = was der Regler einstellt (Häufigkeit, Klassengrenzen,
Form, Wolke) · 3 grün = Median, Ergebnis · 4 rot = Fehler, abgeschnittene Achse.

## Prüfen

```sh
python3 .claude/skills/preflight/preflight.py leitprogramme/diagramme.html
node .claude/tools/render-check.mjs     leitprogramme/diagramme.html
node .claude/tools/pruef-uebungen.mjs   leitprogramme/diagramme.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/diagramme.html 60
node .claude/tools/pruef-leiste.mjs     leitprogramme/diagramme.html
node .claude/tools/pruef-fragen.mjs     clips/g4-2-lp-kontrolle-<name>.html
SP=<bildordner> node .claude/tools/pruef-clip.mjs clips/g4-2-lp-<name>.html <sekunden…>
python3 .claude/tools/sprechzeiten.py   g4-2-lp-<name>
```

## Behebung nach der Prüfung (24.12.2026)

- **Letzte Klasse geschlossen** `[a; b]`, alle anderen `[a; b[` (wie Themenseite A2): Festhalten 2, Aufgabe 2a, Anzeige der Simulation 2, Gesamttest G2.
- **Gipfel:** eine Klasse (oder mehrere gleich hohe nebeneinander), höher als die Klassen links und rechts; am Rand zählt der eine Nachbar. **Symmetrisch:** linke und rechte Hälfte spiegelbildlich (Simulation 3 misst das an den Daten).
- **Simulation 5:** Die Abweichungen `ES` sind gegen `XS` orthogonalisiert (r = 0 bei Richtung 0) und auf höchstens 1 skaliert; `korr(m, s)` rechnet r der gezeichneten Wolke, Aufgabe 3 misst daran (r ≤ −0.8). Offen gelegt in `window.__lpWolke`.
- **Leiste:** Feld `danach` einer Aufgabe = Auflösung, die nach dem ✓ unter dem Aufgabentext steht (für Fragen, die die Simulation nicht selbst beantwortet).
- **`histoSvg`:** Optionen `schritt` und `fein` (Aufgabe 2c: Zahlen alle 5, feine Linien alle 1).
- **Kontrollfragen:** Frage höchstens zwei Zeilen, Antworten in einer Zeile, Rückmeldung höchstens zwei Zeilen, damit der Fragekasten in jedem Zustand in die Bühne passt (nachmessen mit echten Klicks).
- **`clips.py`:** Ändert der Sprechertext einer Szene, bleibt ihre alte Dauer stehen, bis neu vertont ist (`--szenen` braucht die alte Spurlänge).
