# Bauskripte: Leitprogramm Datenanalyse: Grundlagen

Leitprogramm zur Themenseite GF 4.1 (`grundlagen/g4-1-grundlagen.html`), gebaut am 24.12.2026 im Kapitelmuster
(HOWTO-leitprogramme §4). Vier Kapitel: Grundgesamtheit, Stichprobe, Merkmal · Urliste, Rangliste, Rang ·
Tabellenkalkulation (ANZAHL, MIN, KKLEINSTE, Bereich) · Datengewinnung und Datenqualität. Ohne Diagramme (4.2)
und ohne Masszahlen (4.3); der Taschenrechner ist erlaubt, aber nirgends nötig.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/datenanalyse-grundlagen.html` (Gerüst beim ersten Lauf aus `lineare-gleichungen.html`, danach aus der eigenen Seite; Inhalt hier; Clipzeiten aus den Drehbüchern; Sperrliste aus `FEST`) | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | vier Simulationen mit Aufgabenleiste (Stichprobe ziehen · Ein Wert wandert · Mini-Tabelle · Stichproben im Vergleich), 8 Übungstypen | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die acht Drehbücher `clips/g4-1-lp-*.json` (Reihe «Daten erheben») | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |
| `pruef-sims.mjs` | löst jede Aufgabe der vier Leisten, prüft die Anzeigen an den Reglerenden, legt Bilder bei 360/1280/1600 px hell und dunkel ab | `node … http://127.0.0.1:<port> <bildordner>` |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp gegen die Sperrliste | `node … http://127.0.0.1:<port>` |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/datenanalyse-grundlagen/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py /datenanalyse-grundlagen/`.

## Reihenfolge beim Bauen

```sh
python3 scripts/lp/datenanalyse-grundlagen/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g4-1-lp-<name>
python3 scripts/lp/datenanalyse-grundlagen/wortzeiten.py <name>
python3 scripts/lp/datenanalyse-grundlagen/clips.py                 # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g4-1-lp-<name>             # nur Kontrollclips
python3 scripts/build-clips.py           g4-1-lp-<name>
python3 scripts/lp/datenanalyse-grundlagen/seite.py                 # Clipzeiten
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
Themenseite); daraus entsteht `SPERRE` in der Seite. Schlüssel je Typ: `pn|N|n` (Anteil, Rücklauf),
`li|sortierte Werte` (Rang), `tb|Werte in Zellfolge` (Formel), `br|erste Zeile|Anzahl` (Bereich). Die
Fallbeispiele der Typen `begriffe` und `verzerrung` (`sz|…`) sind eigene Texte und werden nicht gesperrt.
**Neue feste Zahl = Eintrag in `FEST`**, danach `pruef-sperre.mjs`.

## Entscheide

- **Rang:** wie auf der Themenseite der Platz in der Rangliste; gleiche Werte belegen aufeinanderfolgende
  Ränge (kein geteilter Rang). So liefert `KKLEINSTE(…; k)` genau den Wert mit Rang k.
- **Rang als Vereinbarung:** Clip, Festhalten und Lösungen nennen die eigenen Ränge für gleiche Werte eine
  Vereinbarung dieses Lehrmittels (anderswo teilen sich gleiche Werte einen Rang), nicht eine Tatsache.
- **N** für den Umfang der Grundgesamtheit und **Vollerhebung** (n = N) sind hier eingeführt (die Themenseite
  nennt nur n). Simulation 1 zeigt bei n = N «Vollerhebung: n = N = …», Kontrollfrage 4 des ersten Kontrollclips
  benennt sie ebenso.
- **Regler und Auswahlliste:** `grenzen()` liest den alten Reglerwert, bevor `max` gesetzt wird (der Browser klemmt
  den Wert sonst selbst), und setzt beim Wechsel auf eine Klasse n = 10 — kein Griff in die Liste löst eine Aufgabe.
  `pruef-sims.mjs` prüft das mit.
- **Gesamttest** hat andere Bauart als die Kapitelaufgaben (Fehlersuche, Bereich ab Zeile 3, k zu gross, Text in
  einer Zelle, Messung, zu kleiner Umfang); das Bewertungspaket ordnet Schwächen in G4 vier Arten zu.
- **Formelnamen** deutsch (ANZAHL, MIN, KKLEINSTE); die englischen stehen einmal im Festhalten.
- **Merkmalstypen** (qualitativ/quantitativ, Skalen) gehören zu 4.2 und fehlen hier.
- **Kein «Prüfung»:** Vortest, Selbsttest, Gesamttest.

## Farben — eine Farbe, eine Bedeutung

1 blau = Grundgesamtheit, Daten, Bereich · 2 orange = Stichprobe, Rang, k · 3 grün = Ergebnis, wahrer Wert ·
4 rot = Fehler, Verzerrung.

## Prüfen

```sh
python3 .claude/skills/preflight/preflight.py leitprogramme/datenanalyse-grundlagen.html
node .claude/tools/render-check.mjs     leitprogramme/datenanalyse-grundlagen.html
node .claude/tools/pruef-uebungen.mjs   leitprogramme/datenanalyse-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/datenanalyse-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs     leitprogramme/datenanalyse-grundlagen.html
node .claude/tools/pruef-fragen.mjs     clips/g4-1-lp-kontrolle-<name>.html
SP=<bildordner> node .claude/tools/pruef-clip.mjs clips/g4-1-lp-<name>.html <sekunden…>
python3 .claude/tools/sprechzeiten.py   g4-1-lp-<name>
```
