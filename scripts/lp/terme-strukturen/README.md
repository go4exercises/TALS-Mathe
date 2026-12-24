# Bauskripte: Leitprogramm «Struktur-Blick auf Terme» (SP 1.1)

Seite `leitprogramme/terme-strukturen.html`, Clips `clips/s1-1-lp-*`, PDFs unter
`downloads/leitprogramme/terme-strukturen/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Abgrenzung zu GF 1.1/1.3 und SP 1.2/1.3) |
| `seite.js` | Termkern, Leiste und Umformer (aus `algebraische-terme` übernommen), Regel-Prüfstand, Flächen-Umbau, elf Übungstypen, Sperrlisten `SPERRE_T`/`SPERRE_Z` |
| `clips.py` | erzeugt die acht Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |
| `pruefe_terme.py` | rechnet Umformer, Übungen (300 je Typ) und alle festen Rechnungen in python3 nach |
| `pruefe_sperre.mjs` | 20 000 Würfe je Übungstyp gegen alle festen Terme aus Seite, Clips und PDFs; mit Gegenprobe (Liste `MUSS`, Doppelbrüche samt vertauschter Form) — fehlt ein Pflichtstück, bricht der Prüfer ab |
| `sperre_fuellen.py` | trägt die Treffer von `pruefe_sperre.mjs` in `seite.js` ein, bis keiner bleibt |
| `pruef-sims.mjs` | löst alle Aufgaben der beiden Simulationen, prüft «fast richtig», vier Ansichten; am Regel-Prüfstand zusätzlich je Aufgabe an den Ecken des Reglerbereichs: Regel im Kopf, Zahlenzeile, beide Balken samt Zahl im Bild, längerer Balken = grösserer Betrag |
| `dump.mjs`, `bilder.mjs` | Stichproben der Übungen; Bildschirmfotos einzelner Abschnitte |

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/terme-strukturen/clips.py
python3 scripts/build-clip-ton.py s1-1-lp-<name>
python3 scripts/lp/terme-strukturen/wortzeiten.py <name>
python3 scripts/lp/terme-strukturen/clips.py
python3 scripts/build-clip-fragen-ton.py s1-1-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/terme-strukturen/kuerzen.py <name>
python3 scripts/build-clips.py s1-1-lp-<name>                          # nie ohne Namen
python3 scripts/lp/terme-strukturen/seite.py
```

Nach jeder Änderung an festen Aufgaben (Seite, Clips, PDFs): `sperre_fuellen.py`, dann `pruefe_terme.py`
(Liste `FEST` nachführen). PDFs: `python3 scripts/build-lp-pdf.py terme-strukturen`.

## Nur einzelne Szenen oder Fragen neu sprechen

`clips.py` nimmt einer Szene mit geändertem Sprechertext die `dauer`; `build-clip-ton.py --szenen` verlangt aber, dass
die bisherige Spur zum Plan passt. Darum vor dem Aufruf die alte `dauer` der geänderten Szene nochmals ins Drehbuch
setzen (aus einer Kopie des alten `.json`), dann `--szenen N`, `wortzeiten.py <name>`, `clips.py`, `kuerzen.py`.
Fragen: `build-clip-fragen-ton.py <clip> --fragen 2,5:r1`. Ändert der Fragetext (`text`), dreht `wahl()` die Antworten
neu — dann die ganze Frage neu sprechen, weil die Tondateien nach der Lage der Antwort heissen.

## Entscheide

- **Ohne Taschenrechner.** Der RLP trägt bei SP 1.1 keinen Vermerk «auch ohne Hilfsmittel». Kapitel 3 und der
  Gesamttest sind trotzdem bewusst ohne Taschenrechner gestellt, weil der Rechner die Kompetenz (Struktur beim
  Berechnen nutzen) verdecken würde. Das ist ein Entscheid dieses Leitprogramms, keine RLP-Vorgabe; die Seite und der
  Test geben es nicht als solche aus.
- **G5 und G6: nur die sichtbare Umformung zählt.** Die Aufgabe kündigt es an, das Raster sagt, was als «Struktur
  genutzt» gilt, der Auftrag an die KI nennt die Ausnahme von «andere richtige Wege zählen voll».
- **Fahrplan-Beispiel (x² − 4)/(2x − 4)** statt (x² − 9)/(x + 3) der Themenseite: Dort gibt auch das falsche
  gliedweise Kürzen x − 3, und die Zahlenprobe bestätigt den Fehler.
- **Abgrenzung zum Grundlagenfach:** Binome, Faktorisieren und Kürzen werden in Kapitel 2 und 4 mit einem Satz und
  einem Verweis aufgerufen, nicht neu hergeleitet; feste Beispiele der GF-Leitprogramme kommen nicht vor.
