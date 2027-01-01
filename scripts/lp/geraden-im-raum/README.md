# Bauskripte: Leitprogramm Geraden in Ebene und Raum

Leitprogramm zur Themenseite SP 4.3c Vektorgeometrie: Geraden (`schwerpunkt/s4-3c-geraden.html`), gebaut am 27.12.2026
im Kapitelmuster (Vorbilder `scripts/lp/raumgeometrie-grundlagen/` und `scripts/lp/funktionen-transformationen/`).
Kapitel: Die Gerade als Fahrplan · Punktprobe und viele Gleichungen für eine Gerade · Gegenseitige Lage zweier
Geraden · Schnittwinkel · Abstand Punkt–Gerade (Lotfusspunkt). RLP SP 4.3 (gedruckte Seite 82), von den sieben
Kompetenzen die letzten zwei: Parametergleichung aufstellen und gegenseitige Lage bestimmen; Längen-, Winkel- und
Abstandsprobleme lösen, «numerisch einfache Fälle … auch ohne Hilfsmittel» — darum Gesamttest Teil A ohne
Taschenrechner. Vorwissen: Leitprogramme SP 4.3a (Vektoren in Komponenten), SP 4.3b (Skalarprodukt), GF 2.3
(Gleichungssysteme). Nicht hier: Ebenen, Durchstosspunkt, Lage Gerade–Ebene (Leitprogramm `ebenen-im-raum`),
Normalen- und Koordinatenform, Vektorprodukt, Abstand windschiefer Geraden als Verfahren.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/geraden-im-raum.html` (liest die gebaute Seite als Gerüst, ersetzt Inhalt, eigenes CSS und das Skript; SEO-Block nur `noindex`, bis `build-seo.py` die Seite kennt) | **ja**, nach jeder Änderung an `seite.py`, `seite.js`, einem Drehbuch, einer `.tex` oder nach einer Neuvertonung (Clipzeiten, Sperrliste) |
| `seite.js` | fünf Simulationen mit Aufgabenleiste, zwölf Übungstypen, Sperrliste `FEST` (Platzhalter `/*FEST*/`, von `seite.py` gefüllt); beginnt mit `<script>` — `node --check` nur auf den Inhalt ohne die Tags | wird eingebunden |
| `sperre.py` | liest alle festen Geraden und Richtungspaare aus Seite, Simulationen (`SIMFEST`, `SIMWINKEL` in `seite.js`), Clips, `.tex`, Themenseite und den anderen Leitprogrammen und bildet die Schlüssel `G:…`, `W:…`, `K:…` | von `seite.py` benutzt; allein gestartet druckt es die Zahl der Schlüssel je Quelle (`--alle`: jeden Schlüssel) |
| `clips.py` | erzeugt die zehn Drehbücher `clips/s4-3c-lp-*.json` (Reihe «Geraden sehen») | **ja** — rettet die gemessenen `dauer`, setzt «@wort»-Zeiten aus `wortzeiten.json`; `ANKER=1` druckt die Ankertabelle |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) → `wortzeiten.json` | nach einer Neuvertonung |
| `kuerzen.py` | kürzt stille Szenenenden auf höchstens 3 s (zählt auch Stützpunkte von `parameter` als Bewegung) | nach `wortzeiten.py` und `clips.py` |
| `szenenzeiten.py` | druckt je Clip die Sekunden für `pruef-clip.mjs` (Mitte und Ende jeder Szene) | bei Bedarf |
| `pruefe_zahlen.py` | rechnet jede feste Zahl mit exakten Brüchen nach (Vortest, Beispiele, Aufgaben, Simulationen, Clips, Gesamttest samt Fehlerfällen), prüft Punktsummen und Raster, die Verteilung der richtigen Antworten und dass feste Aufgaben paarweise verschieden sind | **ja**, muss «ALLE ZAHLEN BESTÄTIGT» melden |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp gegen `FEST` und eine zweite, von Hand geschriebene Liste; Zähler `STATISTIK.widerspruch` bleibt 0; Antworten verteilt | **ja**, braucht einen Server (Vorgabe `http://127.0.0.1:8965`) |
| `pruef-sims.mjs` | jede Simulation durch alle Reglerstufen bei 1280 und 360 px (kein NaN, Stufenzahl ≤ Pixel/3); jede einstellbare Gerade steht in `FEST` | **ja**, braucht einen Server |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/geraden-im-raum/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py geraden-im-raum`.

## Ablauf nach einer Änderung an den Clips

```sh
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/geraden-im-raum/clips.py
python3 scripts/build-clip-ton.py s4-3c-lp-<name>            # oder --szenen n für einzelne Szenen
python3 scripts/lp/geraden-im-raum/wortzeiten.py <name>
python3 scripts/lp/geraden-im-raum/clips.py
python3 scripts/build-clip-fragen-ton.py s4-3c-lp-kontrolle-<name>
python3 scripts/lp/geraden-im-raum/kuerzen.py <name>
python3 scripts/build-clips.py s4-3c-lp-<name>               # nie ohne Namen: clips.json ist geteilt
python3 scripts/lp/geraden-im-raum/seite.py
```

## Was man wissen muss

- **Schlüssel einer Geraden** (`gkey`, gleich in `seite.js` und `sperre.py`): gekürzter Richtungsvektor (erste
  Komponente ≠ 0 positiv) und Moment `A × d`. Jede Gleichung derselben Geraden gibt denselben Schlüssel — eine
  gewürfelte Aufgabe ist auch dann gesperrt, wenn sie eine feste Gerade mit anderem Stützpunkt zeigt.
- **Gewürfelte Lagen werden nachgerechnet:** Der Erzeuger baut jede Lage aus ihrer Konstruktion (Schnittpunkt
  vorgeben, Stützpunkt verschieben …), die Funktion `lage()` bestimmt sie unabhängig davon. Sind beide uneins, wird
  der Wurf verworfen und `STATISTIK.widerspruch` gezählt; der Zähler muss 0 bleiben (`pruef-sperre.mjs`).
- **Derselbe Buchstabe:** `schnittpaar()` würfelt t ≠ s. Sonst führte der Fehler «beide Geraden mit t» zufällig zum
  richtigen Punkt, und die Rückmeldung könnte ihn nicht erkennen.
- **Schnittwinkel:** Die Geraden einer Winkelaufgabe gehen durch einen gemeinsamen Punkt (sie schneiden sich
  wirklich). Würfe mit exaktem Winkel (0°, 90°) und solche, bei denen ein Fehlwert auf das richtige Ergebnis fällt
  (Winkel der Vektoren = Schnittwinkel bei positivem Skalarprodukt), werden verworfen oder nicht als Fehler gemeldet.
- **Eingaben:** Punkte und Vektoren in getrennten Komponentenfeldern (Muster je Aufgabe, weil die Dimension wechselt),
  Lage als Auswahl. Ein gültiger, aber nicht verlangter Wert (anderer Richtungsvektor derselben Geraden) gibt einen
  grauen Hinweis und zählt nicht als Fehlversuch (`grau()`).
- **Clips:** Vektoren sind Strecke + Dreieck (Figuren kennen kein `pfeil`). Der laufende Punkt fährt mit `parameter`
  q = t; im Clip «lage» dreht `w` die Ansicht und `c` hebt die Gerade h an. `Raum` wählt Massstab und Lage so, dass der
  Kasten in jeder Ansicht der Drehung ins Fenster passt.
- **Anker:** faster-whisper schreibt Zahlen als Ziffern («zwei» → «2») und hört ähnliche Wörter als gleich: `@zweite`
  trifft auch «Zeile», `@Schritte` auch «Schritt». Darum nach jeder Vertonung `ANKER=1 python3 …/clips.py` lesen und
  mit `#n` das richtige Vorkommen wählen; Zahlwörter nie als Anker nehmen.
- **Gesamttest:** G4 nennt absichtlich zweimal dieselbe Gerade (Mia und Noah) — `pruefe_zahlen.py` erwartet darum
  fünf verschiedene ausgeschriebene Geraden.

## Nachtrag 01.01.2027 — NIEDRIG-Befunde der Prüfung

- **Schilder** rückt `entzerren()` nach jedem Zeichnen auseinander; ein Punktschild (`data-pt`) weicht auch den Geraden aus.
- **Ansicht drehen** (Simulation 3) geht auch durch horizontales Ziehen im Bild (`ziehbar()`, `touch-action:pan-y`).
- **g und h in den Übungen** stehen als zwei Formeln in `.ue-paar` (`paar()`): nebeneinander, wo Platz ist, sonst untereinander.
- Übung «Schnittwinkel» erkennt einen auf 2 oder 3 Stellen gerundeten Kosinus.
- Kontrollclip 1, Frage 4: Richtungsvektor `(12∣5)`, 13 m/s. Gleichungen im Clip: g blau, Parameter und Richtungsvektor orange (`GF()`).
