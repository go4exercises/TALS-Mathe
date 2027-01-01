# Bauskripte: Leitprogramm «Betragsgleichungen, Polynomgleichungen, Ungleichungen» (SP 2.2c)

Seite `leitprogramme/betrag-polynom-ungleichungen.html`, Clips `clips/s2-2c-lp-*`, PDFs unter
`downloads/leitprogramme/betrag-polynom-ungleichungen/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Planungstabelle, Abgrenzung) |
| `seite.js` | Zahlen- und Mengenleser, Leiste (mit Auflösung `aufl` nach dem ✓), Umformer (aus `quadratische-gleichungen`), Testwert am Zahlenstrahl (`sim4`), Vorzeichentabelle zum Ausfüllen (`sim5`), 13 Übungstypen, Sperrliste `FESTE` (zwischen den Marken, von `feste.py` geschrieben), Minigrafen und Zahlenstrahlen |
| `feste.py` | Liste aller gestellten festen Aufgaben (Seite, Clips, Themenseite, eigener Gesamttest, Gesamttests von Betragsfunktionen, Polynomfunktionen, Gleichungen: Grundlagen, Gleichungen: Typ und Strategie) mit Schlüssel in **Normalform**; schreibt die Sperrliste nach `seite.js` |
| `pruefe_sperre.mjs` | Zweite, unabhängige Aufstellung: liest alle Gleichungen und Ungleichungen in x maschinell aus den Quellen, rechnet sie zu Funktionen um und vergleicht 20 000 Würfe je Übungstyp rechnerisch (auch Vielfache, ausmultipliziert, faktorisiert); Gegenprobe ohne Sperre; Sonderwerte; Verteilung zwei/eine/keine Lösung der Fallunterscheidung. `--liste` zeigt die gelesenen Aufgaben |
| `pruefe_zahlen.py` | rechnet alle festen Gleichungen, Ungleichungen und Fehlerwerte (Clips, Simulationen, Aufgaben, Gesamttest) auf einem Zwölftel-Raster nach |
| `pruef-sims.mjs` | Übungen: kein rohes LaTeX, «1/0» nie richtig; Leistentexte; `sim4` mit echter Maus bei 1280 und 360 px, jede Reglerstufe per Klick erreichbar; `sim5` jede Aufgabe mit echten Klicks samt falschen Wegen; Umformer bei 360 px (Zeichenhöhe); Bilder 360/1280/1600, hell und dunkel |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'~Wort'` werden mit `wortzeiten.json` aufgelöst. Zahlenstrahl (`strahl`, `stueck`, `klam`) und Vorzeichentabelle (`vtab`) sind Figuren im `graf` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |

Der Vorschau-Server für `pruefe_sperre.mjs` und `pruef-sims.mjs`: `python3 -m http.server 8957` vom Repo-Root.

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/betrag-polynom-ungleichungen/clips.py
python3 scripts/build-clip-ton.py s2-2c-lp-<name>
python3 scripts/lp/betrag-polynom-ungleichungen/wortzeiten.py <name>
python3 scripts/lp/betrag-polynom-ungleichungen/clips.py
python3 scripts/build-clip-fragen-ton.py s2-2c-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/betrag-polynom-ungleichungen/kuerzen.py <name>
python3 scripts/build-clips.py s2-2c-lp-<name>                          # nie ohne Namen
python3 scripts/lp/betrag-polynom-ungleichungen/seite.py
```

Nach jeder Änderung an festen Aufgaben (Seite, Clips, PDFs): in `feste.py` und `pruefe_zahlen.py` nachführen, dann
`feste.py`, `seite.py`, `pruefe_sperre.mjs`, `pruefe_zahlen.py`. PDFs: `python3 scripts/build-lp-pdf.py betrag-polynom-ungleichungen`.

Ändert der Fragetext (`text`) einer Kontrollfrage, dreht `wahl()` die Antworten neu — dann die ganze Frage neu
sprechen, weil die Tondateien nach der Lage der Antwort heissen.

## Entscheide

- **Ohne Taschenrechner.** Die drei RLP-Kompetenzen von 2.2, die das Leitprogramm trägt (Ungleichungen,
  Betragsgleichungen, Polynomgleichungen), haben alle den Vermerk «auch ohne Hilfsmittel». Es gibt darum keinen
  Rechner-Clip und kein numerisches Lösen.
- **Kapitel 4 erarbeitet «das Zeichen dreht» ganz.** Die vorausgesetzten Leitprogramme (Grundlagen der Gleichungen,
  Lineare Gleichungen) lösen Ungleichungen nur mit positiven Zahlen bzw. gar nicht; das Drehen steht nur auf der
  Themenseite 2.2a. Der Vortest prüft darum Intervallschreibweise, nicht das Drehen.
- **Lösungsmengen von Ungleichungen als Intervall und Vereinigung** (`]a; b[`, `∪`, STYLEGUIDE §2.7). Die Themenseite
  schreibt zwei Stücke als `{x | x < a ∨ x > b}`; das Leitprogramm führt `∪` im Clip «Ungleichungen» ein und nennt
  die Mengenschreibweise im Bewertungsraster als gleichwertig.
- **Am Zahlenstrahl Klammern wie in der Schreibweise**, keine hohlen und gefüllten Punkte für Intervallgrenzen. Ein
  hohler Punkt steht nur für eine einzelne ausgeschlossene Stelle (doppelte Nullstelle, Definitionslücke).
- **Vorzeigebeispiele zeigen den Fehler.** 3|x − 2| − 4 = 11: Fälle zu früh geben −1/3 (Probe 3 ≠ 11). |x − 3| = 2x:
  der ungeprüfte Kandidat −3. x³ = 49x: Teilen durch x verliert 0. (x + 1)/(x − 2) ≥ 0: Multiplizieren mit dem Nenner
  gäbe x ≥ −1, x = 0 widerlegt es. Alle Werte in `pruefe_zahlen.py`.
- **Kontrollfragen sind anders gebaut als die Aufgaben der Simulation davor** (Gleichung zu gegebenen Lösungen,
  Abstand als Gleichung, «für welches c», Ungleichung zu gegebener Lösungsmenge).
- **Knöpfe im Umformer und in der Vorzeichentabelle sind gemischt** (`gemischt()`): fest, aber von Frage zu Frage
  verschieden, damit der richtige Schritt nicht immer zuoberst steht. Der Umformer mischt die Listen selbst, weil
  `pruef-umformer.mjs` nach Listenplatz klickt.
- **Gesamttest 30 Punkte, 40 Minuten** (über dem Richtwert von 25–30 min): neun Aufgaben, damit jedes Kapitelziel
  geprüft wird; 10 Punkte in neuer Bauart (G2, G6b, G7b, G9).
- **Minus und Plus in Mengen und Intervallen** stehen in Klammern (`;\ {-}3`, `{+\infty}`): Nach `\ ` setzt MathJax
  das Vorzeichen sonst als Rechenzeichen mit Abstand.

## Nach der Prüfung vom 26.12.2026

- **Mengeneingabe:** Ein Komma wird nie umgedeutet und nie als Trennzeichen angenommen (`menge()` → `komma`), immer
  derselbe Hinweis `KOMMA_HINWEIS`. Jeder Formatfehler ist im Übungsrahmen ein Hinweis: kein Fehlversuch, die Serie
  bleibt. Geprüft in `pruef-sims.mjs` (D3).
- **Sperre:** Jeder Übungstyp hat `schl(A)` (wörtlich, gegen Dubletten in der Serie) und `sperr(A)` (Normalform, gegen
  die Sperrliste). Die Normalformen stehen im Kopf von `feste.py`; `uNorm()` in `seite.js` und `U()` in `feste.py`
  rechnen gleich. Meldet `pruefe_sperre.mjs` eine gestellte feste Aufgabe, fehlt sie in `feste.py`.
- **Fallunterscheidung:** `fallNeu()` würfelt zuerst die Zahl der Lösungen (0, 1, 2) und sucht dann eine Aufgabe dazu.
- **Formelgrösse:** Tabellen und Ketten in «Festhalten» brechen um oder rollen (`.tab-roll`, `.kette`), MathJax
  verkleinert sie nicht mehr. `pruef-sims.mjs` (D4) misst jede Formel gegen den Median der Seite.
- **Clips:** `f2()` setzt eine Zeile in zwei Schritten (`\phantom` + `aus`), damit kein Ergebnis vor dem Ton steht.
  Klickfragen auf der Zahlengeraden: `BREIT` (breite Achse, wenige Marken) und `TOL_ACHSE = [0.45, 1.5]` — die
  Toleranz bleibt unter einer halben Einheit, die Fläche ist am Handy trotzdem fingergross.
- **Zeiten und Punkte:** 280 min; Vortest 10 P; Gesamttest 30 P in rund 45 min, davon 5 P aus der Erweiterung
  (G3, G9). Beispiele im Auftrag an die KI dürfen keine Lösung einer Testaufgabe sein.
