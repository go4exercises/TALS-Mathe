# Bauskripte: Leitprogramm «Logarithmen» (SP 1.3)

Seite `leitprogramme/logarithmen.html`, Clips `clips/s1-3-lp-*`, PDFs unter
`downloads/leitprogramme/logarithmen/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Abgrenzung zu SP 2.2b und SP 3.4b) |
| `seite.js` | Aufgabenleiste (aus `terme-strukturen` übernommen), Potenz-Leiter, Einschachteln, Rechenschieber, Umformer für Logarithmen (Zeilen als LaTeX, Lücken als Zahlenfelder), Basiswechsel-Balken, fünfzehn Übungstypen, Sperrliste `SPERRE` |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |
| `pruefe_zahlen.py` | rechnet alle festen Zahlen (Seite, Clips, PDFs samt Fehlerwerten) in python3 nach; Liste `FEST` |
| `pruefe_sperre.mjs` | 20 000 Würfe je Übungstyp gegen alle gestellten Logarithmen aus Seite, Clips und Gesamttest; mit `--fuellen` trägt er Treffer in `SPERRE` ein und baut neu, bis keiner bleibt. Gegenprobe: Liste `MUSS` — liest er ein Pflichtstück nicht, bricht er ab |
| `teilton.py` | bereitet `build-clip-ton.py --szenen` vor, wenn sich der Text einzelner Szenen geändert hat (alte Dauer eintragen, neue Szene mit Stille) |
| `pruef-sims.mjs` | löst alle Aufgaben der vier Simulationen mit Zielwerten, prüft «fast richtig», die Ecken des Reglerbereichs und Text, der aus dem Bild ragt, bei 1280 und 360 px |

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/logarithmen/clips.py
python3 scripts/build-clip-ton.py s1-3-lp-<name>
python3 scripts/lp/logarithmen/wortzeiten.py <name>
python3 scripts/lp/logarithmen/clips.py
python3 scripts/build-clip-fragen-ton.py s1-3-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/logarithmen/kuerzen.py <name>
python3 scripts/build-clips.py s1-3-lp-<name>                          # nie ohne Namen
python3 scripts/lp/logarithmen/seite.py
```

Ändert nur, was auf der Bühne steht (Formel, Notiz), genügen `clips.py` und `build-clips.py s1-3-lp-<name>`.

Nach jeder Änderung an festen Aufgaben (Seite, Clips, PDFs): `node scripts/lp/logarithmen/pruefe_sperre.mjs --fuellen`,
dann `pruefe_zahlen.py` (Liste `FEST` nachführen). PDFs: `python3 scripts/build-lp-pdf.py logarithmen`.

## Sperrliste

Jede Übung nennt ihre Aufgabe im Feld `term`: «Basis|Argument» (Argument ausgerechnet), dazu Bauarten wie `P:2:8:2`
(log₂(8²)), `W:10:1000:2` (lg(√1000)), `K:7:2`, `Z:10:100:3:/1` (lg(100x³/y)), `e|3` und Paare wie `6|4+6|9` oder
`3*6|2+6|27`. Der Prüfer liest dieselben Schlüssel aus allen festen Stellen, auch Potenzgleichungen (6^x = 1296) und
Gleichungen mit unbekannter Basis (log_a(343) = 3, eigener Schlüssel `U:7|343` für die Übung «unbekannte»).

Gesperrt ist seit der Prüfung vom 25.12.2026 nur, was als Aufgabe oder Beispiel **gestellt** ist: Aufgabentexte,
Festhalten, Leistentexte, Startterme des Umformers, Formeln und Notizen der Clips, Fragetexte, Gesamttest — von jeder
Rechenkette nur der Teil vor dem ersten Gleichheitszeichen. Lösungen, Rückmeldungen und das Bewertungspaket zählen
nicht; sonst blieben den Übungen nur die schweren Fälle (damals ∛6859 «im Kopf»). Leistenziele, die nur in Worten
dastehen, nennt die Liste `WORT` im Prüfer. Die Übungen haben eigene Schranken für «im Kopf rechenbar» (Potenzen bis
1024, Basen bis 12) und merken sich die Aufgaben der laufenden Serie (`gestellt`).

## Entscheide

- **Hilfsmittel.** Der RLP trägt bei K1 und K2 den Vermerk «auch ohne Hilfsmittel», bei K3 nicht. Kapitel 1 bis 4 und
  die Teile A bis D des Gesamttests sind ohne Taschenrechner, Kapitel 5 und Teil E mit.
- **Taschenrechner.** Keine eigene Aussage zur Bedienung des TI-30X: Kapitel 5 bettet den bestehenden Clip
  `s1-3-ti30x-logbase` der Themenseite ein.
- **Abgrenzung.** Gleichungen werden nicht gelöst (SP 2.2b): 1e, 5e und G8b übersetzen eine Potenzgleichung in einen
  Logarithmus und berechnen ihn. Die Herleitung des Basiswechsels (Clip, Festhalten 5) sagt «dann sind auch die
  Logarithmen beider Seiten gleich» — das ist die einzige Stelle, die an das Logarithmieren einer Gleichung grenzt.
  Kein Graph (SP 3.4b).
- **Basis zwischen 0 und 1.** Als Zahl geübt, nicht als Graph: Potenz-Leiter (Regler ganz links = ½, Aufgabe 7),
  Kontrollfrage 5, Festhalten 1, Übung «Logarithmus im Kopf» (Variante `bruch`), 1b, 5b, 5e, G2a. Allaussagen über das
  Vorzeichen tragen darum «bei einer Basis über 1».
- **Runden.** Einschachteln ist nicht Runden (Festhalten 2, Sim 2 Aufgabe 5). Kein Lösungsweg zeigt gerundete
  Zwischenwerte als Rechnung; «=» steht in den Simulationen nur vor exakten Werten (`pruef-sims.mjs` prüft alle
  Reglerstellungen). Ein ungekürzter richtiger Bruch zählt, ausser die Aufgabe verlangt «gekürzt» (`streng`).
- **Gesamttest.** G7 (exakt mit Basiswechsel) steht im Teil ohne Rechner; im Raster zählt die Direkteingabe
  (logBASE) wie der Quotient. 28 Punkte, rund 35 Minuten.
- **Bedingungen.** Jede Regel steht mit a > 0, a ≠ 1 und positivem Argument da; die Themenseite nennt bei den Gesetzen
  a ≠ 1 nicht.
- **Rechenschieber.** Die Regler von Kapitel 3 und 5 laufen über eine Liste runder Zahlen (Index 0–15), nicht über
  die Zahlen selbst: So treffen Produkt und Quotient die Marken der Skala.
