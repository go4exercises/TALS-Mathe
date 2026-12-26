# Bauskripte: Leitprogramm «Gleichungen: Typ und Strategie» (SP 2.1)

Seite `leitprogramme/gleichungen-strategie.html`, Clips `clips/s2-1-lp-*`, PDFs unter
`downloads/leitprogramme/gleichungen-strategie/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Abgrenzung zu GF 2.1 und SP 2.2a–c) |
| `seite.js` | Leiste und Umformer (aus `gleichungen-grundlagen`), Koordinatensystem (aus `polynomfunktionen`), Typ-Baukasten, Gerade verschieben, Wertetabelle, zehn Übungstypen, Sperrliste `SPERRE`, Bilder der Aufgaben (`BILDER`) |
| `clips.py` | erzeugt die acht Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst (`ANKER=1` zeigt jede Auflösung) |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |
| `pruefe_zahlen.py` | rechnet alle festen Gleichungen (Liste `FEST`), einzelne Zahlen (`WERTE`) und je Typ 300 Zufallsübungen in python3 nach |
| `pruefe_sperre.mjs` | 20 000 Würfe je Übungstyp gegen alle festen Gleichungen aus Seite, Clips, PDFs, Themenseite und GF-Leitprogramm; prüft auch, dass die festen Aufgaben unter sich und gegen alles Übrige verschieden sind |
| `sperre_fuellen.py` | trägt die Treffer von `pruefe_sperre.mjs` in `seite.js` ein (zwischen `SPERRE-AUTO:ANFANG` und `SPERRE-AUTO:ENDE`), bis keiner bleibt |
| `pruef-sims.mjs` | löst alle 18 Aufgaben der drei Simulationen mit Leiste wirklich, prüft «fast richtig», Reglerenden, 360/1280/1600 px, hell und dunkel (braucht einen Server, Vorgabe Port 8954) |
| `pruefe_gegenprobe.mjs` | Gegenproben zur Prüfung vom 26.12.2026: Wertetabelle der Simulation 4 über alle Gleichungen, Steps und Starts (keine gerundete 0, links ≠ rechts, jeder Vorzeichenwechsel sichtbar); Übung «Methode wählen» (Musterantwort je Fall nachgerechnet, beide Fälle etwa gleich oft); Verteilung der Übung «Potenzgleichung» |
| `dump.mjs`, `bilder.mjs` | Stichproben der Übungen (für `pruefe_zahlen.py`); Bildschirmfotos einzelner Abschnitte |

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/gleichungen-strategie/clips.py
python3 scripts/build-clip-ton.py s2-1-lp-<name>                       # nur einzelne Szenen: --szenen 1,2 (siehe unten)
python3 scripts/lp/gleichungen-strategie/wortzeiten.py <name>
python3 scripts/lp/gleichungen-strategie/clips.py
python3 scripts/build-clip-fragen-ton.py s2-1-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/gleichungen-strategie/kuerzen.py <name>
python3 scripts/build-clips.py s2-1-lp-<name>                          # nie ohne Namen
python3 scripts/lp/gleichungen-strategie/seite.py
```

Nur eine Frage oder Rückmeldung neu sprechen: `build-clip-fragen-ton.py <clip> --fragen 2,5:r1`. Ändert der Fragetext
(`text`), dreht `wahl()` die Antworten neu — dann die ganze Frage neu sprechen, weil die Tondateien nach der Lage der
Antwort heissen, und nachsehen, dass die richtige Antwort nicht in jeder Frage an derselben Stelle steht.

Nur einzelne Szenen neu sprechen (`--szenen 1,2`): `clips.py` rettet die `dauer` einer Szene nur bei gleichem
Sprechertext. Eine Szene mit neuem Text steht danach ohne `dauer` im Drehbuch, und `build-clip-ton.py --szenen` bricht
ab («Spur … passt nicht mehr zusammen»). Darum vorher die alte `dauer` dieser Szenen ins Drehbuch zurückschreiben (aus
der Sicherung oder aus `git show HEAD:clips/<clip>.json`), dann `--szenen`, `wortzeiten.py`, `clips.py`, `kuerzen.py`.
`wahl(..., platz=0)` legt die Lage der richtigen Antwort fest (sonst dreht der Fragetext); wer `platz` ändert, spricht
die ganze Frage neu.

Nach jeder Änderung an festen Aufgaben (Seite, Clips, PDFs): `sperre_fuellen.py`, dann `pruefe_zahlen.py`
(Liste `FEST` nachführen). PDFs: `python3 scripts/build-lp-pdf.py gleichungen-strategie`.

## Entscheide

- **Mit Taschenrechner.** Der RLP trägt bei SP 2.1 keinen Vermerk «auch ohne Hilfsmittel». Kapitel 4 und G10 brauchen
  die Wertetabelle.
- **Numerische Näherung nur mit der Wertetabelle** (Vorzeichenwechsel einkreisen), nie «am Graphen ablesen». Das Bild
  beider Seiten dient zum Zählen der Lösungen und als Kontrolle. Vom TI-30X Pro MathPrint ist nur genannt, was die
  Clips `g3-1-ti30x-wertetabelle` und `g3-3-ti30x-scheitel-tabelle` belegen: Tabelle mit Start und Step. Keine
  Tastenfolge, keine Anzeige im eigenen Clip; für die Bedienung verweist Kapitel 4 auf den Rechner-Clip.
- **Am Bild ablesen heisst zählen.** Wo eine Aufgabe ein Bild gibt (1d, 2e, Kontrollfrage 3 in Kapitel 1, G9), wird
  abgelesen, wie viele Lösungen es gibt und wo sie etwa liegen; bestätigt wird durch Einsetzen.
- **Wertetabelle der Simulation 4:** Eine «0» steht nur bei exakter Gleichheit. Werte sind auf drei Stellen gerundet
  (ab Step 0.01 auf fünf); ein Wert, der so zu null würde, bekommt mehr Stellen. Die Startgleichung ist x² = 2^x
  (Lösungen 2, 4 und −0.7667), nicht das Clip-Beispiel 2^x = x + 2. `pruefe_gegenprobe.mjs` prüft alle Lagen.
- **Simulation 3** verschiebt die Gerade in 2√x = x − b (nicht im Clip-Beispiel √x = x − 2): Kandidaten
  b + 2 ± 2√(b + 1); einer ist Scheinlösung für b > 0, beide sind echt für −1 < b ≤ 0, keiner für b < −1.
- **Mengeneingabe:** Elemente mit Strichpunkt. Ein Komma wird nie still umgedeutet (`{0,5}` könnte 0.5 oder zwei
  Elemente meinen): Es löst den Hinweis «Elemente mit Strichpunkt trennen, Dezimalpunkt» aus und zählt weder als
  richtig noch als falsch (Umformer und Übungen).
- **Übung «Methode wählen»:** Bei Exponentialgleichungen hängt die Musterantwort am Fall — lässt sich die rechte
  Seite als Potenz derselben Basis schreiben, «Exponenten vergleichen», sonst «logarithmieren» (je etwa die Hälfte).
- **𝕃 und 𝔻** wie in den Leitprogrammen des Grundlagenfachs; die Themenseite schreibt L und D (Festhalten Kapitel 1
  sagt es einmal).
- **Entlogarithmieren, bewusst anders als die Themenseite:** Die Themenseite zählt das Entlogarithmieren zu den
  Umformungen, die keine Äquivalenzumformungen sind. Hier gilt für log_b(T) = c: «Als Potenz schreiben» ist
  äquivalent, weil b^c positiv ist; die Definitionsmenge wird trotzdem notiert (Festhalten Kapitel 3, mit Ausblick
  auf 2.2b, wo sie bei mehreren Logarithmen über Scheinlösungen entscheidet). Entscheid des Hauptagenten, 26.12.2026.
- **Vorwissen GF 3.1:** Funktionswert, Wertetabelle und Graph sind vorausgesetzt (Kapitel 0 nennt es, Vortest 0f,
  Verweis auf `funktionen-grundlagen.html`). Die Kurven werden hier nur gelesen: Jeder Schnittpunkt ist eine Lösung.
- **Gesamttest (25 P, 11 Aufgaben):** 11 Punkte in einer Bauart, die die Kapitelaufgaben nicht haben — G2 eigene
  Gleichungen angeben, G3 Zahl der Lösungen begründen, G4 Schichten um einen Logarithmus, G9 fremde Rechnung am Bild
  prüfen, G11 positive Lösung, die nicht zur Sache passt.
- **Abgrenzung zum Grundlagenfach** (`gleichungen-grundlagen`): Gleichung, Probe, Äquivalenzumformung, die vier
  GF-Typen und die Scheinlösung bei «Wurzel = Zahl» sind Vorwissen (Vortest, ein Satz im Festhalten von Kapitel 3).
  Feste Aufgaben jenes Leitprogramms und der Themenseite kommen nicht vor (`pruefe_sperre.mjs` prüft es).
- **Abgrenzung zu SP 2.2a–c:** Hier nur Gleichungen, deren Typ nach dem Abtragen der Schichten rein dasteht und
  deren Lösung im Kopf geht (Exponenten vergleichen). Logarithmieren mit beliebigen Zahlen, Substitution,
  Hauptnenner und Wurzelgleichungen mit zwei Wurzeln folgen dort.
- **Fragekasten:** Antworten und Rückmeldungen der Kontrollfragen sind so kurz, dass der Kasten in jedem Zustand in
  der Bühne bleibt (gemessen in jedem Zustand, auch nach einem Fehltipp in der Klickfrage: höchstens 1051 von 1080).
  Die Klickfrage hat die Toleranz 1.6 Einheiten (bei 390 px rund 40 × 54 px; die Fallen liegen 4 und mehr auseinander). Neben einem Bild ist der Kasten schmaler; lange Antworten
  brechen dort um.
