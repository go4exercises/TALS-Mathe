# Bauskripte: Leitprogramm «Exponential- und Logarithmusgleichungen» (SP 2.2b)

Seite `leitprogramme/exp-log-gleichungen.html`, Clips `clips/s2-2b-lp-*`, PDFs unter
`downloads/leitprogramme/exp-log-gleichungen/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Abgrenzung zu SP 3.4, SP 2.2a/c und den vier vorausgesetzten Leitprogrammen) |
| `seite.js` | Leiste und Umformer (fünf Umformer mit je sechs Aufgaben), 13 Übungstypen, Sperrliste `SPERRE_NF` (maschinell: Abdrücke der festen Gleichungen in Normalform) und `SPERRE_S` (Schlüssel der Sachaufgaben und der Rücksubstitution, von Hand), Serienspeicher gegen Dubletten |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |
| `pruefe_zahlen.py` | rechnet jede feste Gleichung, Näherung, Probe und Fehlerantwort aus Seite, Clips und PDFs unabhängig nach (Lösungen per Nullstellensuche, nicht aus der Formel der Seite) |
| `pruefe_sperre.mjs` | 20 000 Würfe je Übungstyp gegen die **gestellten** festen Aufgaben: Seite, Umformer, eigene Clips, Gesamttest und Bewertungspaket, dazu die Themenseite `schwerpunkt/s2-2b-…` mit ihren Clips (im Browser gelesen) und die Gesamttests der vorausgesetzten Leitprogramme. Verglichen wird der **Abdruck** der Gleichung (Wert von links − rechts an 12 festen Stellen, bis aufs Vorzeichen), nicht die Schreibweise: `2^{x+3} = 4^x` und `4^x = 2^{x+3}` sind dieselbe Aufgabe. Gegenproben `MUSS`, `GLEICH`, `VERSCHIEDEN`. `--fuellen` trägt die Abdrücke in `SPERRE_NF` ein |
| `pruefe_eigen.mjs` | über http (MathJax an): jede Musterlösung der Übungen in die gestellte Gleichung eingesetzt (exakt, gerundete Dezimalzahl für einen nicht abbrechenden Bruch gilt nicht); ein Komma in einer Mengeneingabe gibt einen Hinweis, nie richtig oder falsch; kein roher Rückstrich im gesetzten Text von Umformern, Übungen und Seite; «1/0», «0/0», leer, Text gelten nirgends als richtig; keine Dublette in einer Fünferserie; Ziffernhöhe der Umformer bei 360 px |
| `dump.mjs` | Stichproben der Übungen mit Rückmeldungen |

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/exp-log-gleichungen/clips.py
python3 scripts/build-clip-ton.py s2-2b-lp-<name>
python3 scripts/lp/exp-log-gleichungen/wortzeiten.py <name>
python3 scripts/lp/exp-log-gleichungen/clips.py
python3 scripts/build-clip-fragen-ton.py s2-2b-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/exp-log-gleichungen/kuerzen.py <name>
python3 scripts/build-clips.py s2-2b-lp-<name>                          # nie ohne Namen
python3 scripts/lp/exp-log-gleichungen/seite.py
```

**Nur einzelne Szenen neu sprechen:** `clips.py` meldet «NEU ZU SPRECHEN: … --szenen N» für jede Szene mit geändertem
Sprechertext und lässt deren alte Dauer stehen; dann `build-clip-ton.py s2-2b-lp-<name> --szenen N,M` und
`build-clip-fragen-ton.py s2-2b-lp-kontrolle-<name> --fragen K`.

Ändert der Fragetext (`text`) einer Kontrollfrage, dreht `wahl()` die Antworten neu — dann die Frage neu sprechen,
oder den alten Text als `dreh_text=` mitgeben (die Drehung und die Tondateien bleiben). Das Gegebene einer
Kontrollfrage trägt `geg=True`: Es steht als Formel auf der Bühne, sobald die Frage erscheint.

Nach jeder Änderung an festen Aufgaben (Seite, Clips, Gesamttest): `pruefe_sperre.mjs --fuellen`, `seite.py`,
`pruefe_sperre.mjs`, dann `pruefe_zahlen.py` (Einträge nachführen). Neue Sachaufgaben brauchen zusätzlich ihren
Schlüssel in `SPERRE_S` (seite.js) und `FEST_S` (pruefe_sperre.mjs).
PDFs: `python3 scripts/build-lp-pdf.py exp-log-gleichungen`.

## Entscheide

- **Hilfsmittel.** Der RLP verlangt «elementare Exponential- und Logarithmusgleichungen lösen (auch ohne
  Hilfsmittel)». Kapitel 1, 3 und 4 sowie die Teile A bis D des Gesamttests sind darum ohne Taschenrechner gestellt
  (exakte Lösungen); der Rechner kommt nur für Näherungswerte (Kapitel 2 und 5, Teil E).
- **Keine Angabe zu Tasten oder Anzeige des TI-30X.** Der Basiswechsel steht als Formel da; für das Einkreisen in
  Aufgabe 5e verweist die Seite auf den Clip `g3-1-ti30x-wertetabelle`. Lösungen werden nie «am Graphen abgelesen».
- **Definitionsmenge zuerst** (Kapitel 4): Sie wird an der gegebenen Gleichung bestimmt, vor dem Zusammenfassen. Die
  Themenseite sagt «Entlogarithmieren ist keine Äquivalenzumformung». Das Leitprogramm weicht bewusst ab
  (Entscheid 26.12.2026): log_a(T) = c und T = a^c haben dieselben Lösungen. Scheinlösungen entstehen beim
  Zusammenfassen lg(a) + lg(b) = lg(a·b) und beim Gleichsetzen der Argumente (lg(T₁) = lg(T₂) ⇒ T₁ = T₂); beide
  können die Definitionsmenge vergrössern (Festhalten Kapitel 4, Aufgabe 4g, Gesamttest G6). Die Themenseite ist
  nicht geändert.
- **Substitution mit u** wie auf der Themenseite; im Raster ist der Buchstabe frei.
- **Notation:** `\mathbb{L}`, `\mathbb{D}` (HOWTO §10), Argumente immer in Klammern: `\lg(x)`.
- **Sachaufgaben:** n ist eine natürliche Zahl (Zins am Jahresende); die Antwort ist das nächste ganze Jahr, mit den
  beiden Beträgen als Kontrolle.
- **Gesamttest:** 26 Punkte, rund 40 Minuten; 9 von 26 Punkten in neuer Bauart (G1b, G4, G6, G8, G9a). Keine
  Gleichung des Tests steht auf der Seite, in den Clips oder auf der Themenseite (`pruefe_sperre.mjs` prüft es).
  Das Raster regelt «Probe fehlt» (kein Abzug), «Ergebnis ohne Weg», «Logarithmen ausrechnen» und «Näherungswert
  nur durch Probieren» (G9b höchstens 1 Punkt, im Test angekündigt) sowie die Wertetabelle (G9a: Stellen
  vorgegeben; G10: Gleichung plus Jahrestabelle mit den Beträgen nach 7 und 8 Jahren gibt 3 Punkte, Tabelle ohne
  Gleichung 2).
- **Zeit:** rund 285 Minuten (Vortest 10, Kapitel 40 · 50 · 50 · 50 · 45, Gesamttest 40).
- **Mengeneingabe:** Ein Komma wird nie umgedeutet (weder als Trennzeichen noch als Dezimalkomma); es gibt einen
  Hinweis, die Eingabe zählt weder als richtig noch als falsch.
- **Bildaufgaben** 1f und 4g: gezählt werden nur Schnittpunkte, abgelesen wird nichts; je ein Verweis auf die
  Animation der Themenseite.
- **Umformer:** Erlaubte, aber nutzlose Schritte sind Umwege (grau, `'?…'`), keine Fehler.
- **Sperrliste nur für gestellte Aufgaben**, nicht für Zwischenschritte (sonst blieben den Übungen nur unschöne
  Zahlen).
- **Schmale Bildschirme:** Unter 560 px rückt die Umformung im Umformer unter die Gleichung; daneben wäre die
  Gleichung auf 7 px Ziffernhöhe geschrumpft.
