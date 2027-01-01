# Leitprogramm Gleichungen: Grundlagen (GF 2.1)

Seite `leitprogramme/gleichungen-grundlagen.html`, Themenseite `grundlagen/g2-1-grundlagen.html`.
Gebaut am 24.12.2026 nach `HOWTO-leitprogramme.md`; Gerüst und Umformer vom Leitprogramm Lineare Gleichungen
(`scripts/lp/lineare-gleichungen/`), dessen Vorgänger im Lernweg es ist.

## Dateien

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Kopf und Grundskript aus der bestehenden Seite (beim ersten Lauf aus `lineare-gleichungen.html`), eigener CSS-Block, Kapitel, Aufgaben, Planung im Kopfkommentar |
| `seite.js` | Seitenskript: Waage (Kapitel 1), Umformer mit Waage (Kapitel 2), Umformer «Typ, Schritt, Probe» (Kapitel 3), Ansatz-Baukasten (Kapitel 4), Zahlenstrahl (Kapitel 5), 12 Übungstypen, Bilder in den Aufgaben |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g2-1-lp-*.json` |
| `wortzeiten.py` | misst nach der Vertonung die Wortzeiten (faster-whisper) → `wortzeiten.json` |
| `sperrliste.py` | liest alle festen Gleichungen aus Seite, Clips, PDFs und Themenseite (samt ihren Clips) und gleicht sie mit `SPERRE` in `seite.js` ab; `--schreiben` schreibt den Block `SPERRE-AUTO` neu |
| `pruefe.mjs` | würfelt je Übungstyp 20 000 Aufgaben: Keine darf gesperrt sein, jeder Typ hat einen Schlüssel |

PDFs: `downloads/leitprogramme/gleichungen-grundlagen/gesamttest.tex`, `bewertungspaket.tex`
→ `python3 scripts/build-lp-pdf.py /gleichungen-grundlagen/`.

## Ablauf

```bash
python3 scripts/lp/gleichungen-grundlagen/clips.py                    # Drehbücher (Zeiten geschätzt)
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py g2-1-lp-<name>                      # Ton, je Clip
python3 scripts/lp/gleichungen-grundlagen/wortzeiten.py [<name>]      # Wortzeiten messen
python3 scripts/lp/gleichungen-grundlagen/clips.py                    # Anker auf den Ton legen (rettet die Dauern)
python3 scripts/build-clip-fragen-ton.py g2-1-lp-kontrolle-<name>     # Ton der Fragen, nur Kontrollclips
python3 scripts/build-clips.py g2-1-lp-<name>                         # HTML, je Clip
python3 scripts/lp/gleichungen-grundlagen/sperrliste.py --schreiben   # nach jeder neuen festen Aufgabe
python3 scripts/lp/gleichungen-grundlagen/seite.py                    # Seite (liest die Clipdauern)
python3 scripts/build-seo.py                                          # Footer und SEO-Kopf (Eintrag in SEITEN nötig)
```

Wer den Sprechertext einer Szene ändert: zuerst `clips.py` (es behält für die geänderte Szene die alte Dauer als
Platzhalter und meldet «NEU VERTONEN», sonst passt die Spur nicht mehr zum Drehbuch), dann
`build-clip-ton.py --szenen n`, `wortzeiten.py <name>`, `clips.py`, `build-clips.py`; bei Kontrollclips für
geänderte Fragen `build-clip-fragen-ton.py <clip> --fragen n`.

`sperrliste.py --schreiben --neu` leert den Block `SPERRE-AUTO` zuerst (nötig, wenn feste Aufgaben ersetzt wurden).

## Prüfen

```bash
python3 scripts/lp/gleichungen-grundlagen/sperrliste.py
node scripts/lp/gleichungen-grundlagen/pruefe.mjs 20000
python3 .claude/skills/preflight/preflight.py leitprogramme/gleichungen-grundlagen.html
node .claude/tools/render-check.mjs leitprogramme/gleichungen-grundlagen.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/gleichungen-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/gleichungen-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/gleichungen-grundlagen.html
node .claude/tools/pruef-umformer.mjs leitprogramme/gleichungen-grundlagen.html
node .claude/tools/pruef-fragen.mjs g2-1-lp-kontrolle-<name>
SP=<ordner> node .claude/tools/pruef-clip.mjs clips/g2-1-lp-<name>.html <sekunden …>
```

## Abgrenzung

Das Leitprogramm deckt genau die drei Kompetenzen von 2.1: formulieren (Gleichung, Ungleichung, Gleichungssystem),
Äquivalenz, Typ und Probe. Es **löst** darum nur, was dafür nötig ist:

- lineare Gleichungen in höchstens drei Schritten, ohne Klammern, Brüche mit Termen, Lösungsfälle, Parameter → 2.2a
- quadratische Gleichungen: nur Kandidaten mit der Probe prüfen → 2.2b
- Gleichungssysteme: nur aufstellen und ein Paar prüfen → 2.3
- Ungleichungen: nur mit positiver Zahl multiplizieren oder dividieren; die Regel ist im Clip und im Festhalten 5
  ausdrücklich so genannt, der Fall der negativen Zahl ist an 2.2a verwiesen. Nirgends ein negativer Faktor.
- Bruch- und Wurzelgleichungen: ein Bruch bzw. eine Wurzel, linearer Rest
- Sachaufgaben: «fest + pro Einheit», Rechteck, zwei Angebote; Mischen, Verteilen, Zins → 2.M

## Besonderheiten

- **Umformer, drei Erweiterungen** gegenüber dem Vorbild: (1) Knoten ohne `z` sind reine Frageknoten und
  schreiben keine Zeile; ihre Umformung hängt an der letzten Zeile davor. (2) `wg: [Kisten l, Gewicht l, Kisten r,
  Gewicht r]` zeigt die Waage zur Zeile; ein Fehlerknopf `[Text, '!Rückmeldung', [wg …, Neigung]]` lässt sie kippen,
  bis neu gewählt wird. (3) `antwort` am Schlussknoten: Antwortsatz unter der Lösungsmenge (Kapitel 4).
  `pruef-umformer.mjs` läuft unverändert.
- **Waage** (`Waage(svg)`): dieselbe Zeichnung in Kapitel 1 (Regler), Kapitel 2 (Umformer) und in den Aufgaben
  (`svg.mini-waage[data-w]`). In den Clips ist sie eine starre Wippe: alle Teile tragen dieselbe `drehung` um `P`.
- **Zahlenstrahl** (`Strahl(svg, …)`): an der Grenze die Klammer der Intervallschreibweise (STYLEGUIDE §2.7), kein
  Punkt; gleich in Simulation, Aufgabenbild (`svg.mini-strahl[data-z]`) und Clip (`menge()` in `clips.py`).
- **Sperrliste**: Der Block `SPERRE-AUTO` in `seite.js` wird geschrieben, nicht getippt. `sperrliste.py` liest zu
  viel lieber als zu wenig (auch Zwischenzeilen und «x = 3»); das schadet nicht. Die Schlüssel sind Normalformen,
  die mehrere Typen teilen (`li|a|b|c|d` für `a·x + b = c·x + d` usw., siehe Kommentar über `SPERRE`). Sachaufgaben
  ohne Formel im Text (`re`, `sw`, `un`, `sy`) stehen von Hand darunter.
- **Fehlwerte paarweise verschieden**: `wurzel`, `bruch` und `anzahl` verwerfen Würfe, bei denen zwei Fehlermuster
  denselben Wert gäben (sonst passt die Rückmeldung nicht zum Fehler; `pruef-uebungen.mjs` findet das).
- **Bewusst genauer als die Themenseite**: «mal 0» ändert die Lösungsmenge nicht immer (bei 𝕃 = ℝ bleibt sie);
  hier heisst es «aus x = 1 wird 0 = 0, wahr für jede Zahl». Das Wurzelbeispiel der Themenseite, √(x + 3) = x − 1,
  führt auf eine quadratische Gleichung und kommt hier nicht vor; der Clip nimmt √(x + 3) = 2 und √(x + 3) = −2.
- **Anker**: nie auf Zahlwörter. Was Whisper anders schreibt, interpoliert `clips.py` zwischen den Nachbarwörtern
  und meldet es am Schluss («interpoliert»).
- **Fragekasten der Kontrollclips**: Er wächst von y = 560 nach unten und darf 1080 nicht überschreiten. Das
  hält nur, wenn Frage höchstens zwei Zeilen, die drei Antworten eine Zeile und jede Rückmeldung höchstens zwei
  Zeilen brauchen (Höhe ≤ 497). Darum sind die Antworten kurz («· 0», «18x − 30») und die Frage trägt den Rest.
  Vor jeder Textänderung messen (alle Zustände: gestellt, richtig, jede falsche Antwort).
- **Sachaufgaben in der Simulation 5** nennen die Grundmenge des Sachverhalts: Anzahlen in ℕ als aufgezählte Menge
  (`grund: 'N'`), positive reelle Grössen als Intervall ab 0 (`grund: 'pos'`).
- **Umformer-Knoten `dm` und `grund`**: `dm` schreibt die Definitionsmenge als eigene Zeile ohne Umformung,
  `grund` setzt den Satz unter die Lösungsmenge im Schlussbild (Probe, Scheinlösung).
- **Stand nach der unabhängigen Prüfung (25.12.2026)**: 240 min; Gesamttest 30 Punkte, 30 min, G1 bis G10;
  Kapitel 5 mit 17 Punkten. Stille Szenenenden sind am Ton gekürzt (keine Sprache entfernt); die Dauern stehen im
  Drehbuch, `clips.py` übernimmt sie von dort.
