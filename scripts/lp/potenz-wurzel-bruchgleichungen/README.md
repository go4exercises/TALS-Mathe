# Bauskripte: Leitprogramm «Potenz-, Wurzel- und Bruchgleichungen» (SP 2.2a)

Seite `leitprogramme/potenz-wurzel-bruchgleichungen.html`, Clips `clips/s2-2a-lp-*`, PDFs unter
`downloads/leitprogramme/potenz-wurzel-bruchgleichungen/`. Aufbau und Regeln: `HOWTO-leitprogramme.md`.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Seite, eigener Stil, Inhalt, `seite.js`); zweimal gebaut = gleich. Oben der Planungskommentar (Kompetenzmatrix, Planung, Weggelassenes, Abweichungen von der Themenseite) |
| `seite.js` | Zahl- und Mengenkern, Leiste und Umformer (aus `quadratische-gleichungen` übernommen, erweitert um Knoten ohne eigene Zeile `z: null` und um die Auflösung `nach` einer Leistenaufgabe), zwei Simulationen (Kurve und Waagrechte; Wurzelkurve mit gespiegeltem Ast), drei Umformer, 14 Übungstypen, Sperrliste `SPERRE` |
| `feste.py` | **alle festen Gleichungen** des Leitprogramms (Seite, Clips, Kontrollfragen, Gesamttest) mit Lösungen, Scheinlösungen und Sperrschlüssel; dazu `FREMD`: Gleichungen der Themenseite und der Nachbar-Gesamttests (GF 2.1, SP 2.1), die ein Übungstyp würfeln könnte |
| `pruefe.py` | rechnet jede Gleichung aus `feste.py` in python3 nach (Lösungen, Scheinlösungen, Raster −60…60), meldet doppelte Gleichungen und rechnet die Fehlerwerte des Bewertungspakets nach |
| `sperre_fuellen.py` | schreibt die Sperrliste aus `feste.py` nach `seite.js` (zwischen `SPERRE:ANFANG` und `SPERRE:ENDE`), samt abgeleiteter Schlüssel für Gleichungen, die in einem zweiten Übungstyp fallen könnten |
| `pruefe_sperre.mjs` | 20 000 Würfe je Übungstyp: kein Schlüssel aus der Sperrliste und kein Aufgabentext, der als Formel in Seite, Clips oder PDFs steht — auch nicht mit vertauschten Seiten, und auch nicht in der Themenseite 2.2a oder in den Gesamttests `gleichungen-grundlagen` und `gleichungen-strategie` |
| `pruef-seite.mjs` | im Browser (Vorschauserver): kein rohes LaTeX in Leisten, Umformern und Übungen (auch nach «Neue Zahlen»), «1/0», «abc» und leere Eingaben nie richtig, keine Dublette in einer Fünferserie, Formelgrösse im Umformer bei 360 px, jede Reglerstufe bei 360 px mit Mausklick erreichbar, «zieh über den ganzen Bereich» mit Mausziehen; seit der Prüfung vom 26.12.2026 dazu: ein Komma in der Mengeneingabe wird nie gewertet (Übungen und Umformer, mit den Kandidaten und den typischen falschen Mengen), Ziffernhöhe ≥ 6.5 px in jedem Schritt jedes Umformers und in den Lösungen der Übungen bei 360 px, Regler und Live-Zeile ändern beim Ziehen ihre Grösse nicht, Knöpfe − / + erreichen jede Stufe |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Prüfzeitpunkte je Szene für `pruef-clip.mjs` |

## Reihenfolge nach einer Textänderung an einem Clip

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/potenz-wurzel-bruchgleichungen/clips.py
python3 scripts/build-clip-ton.py s2-2a-lp-<name>
python3 scripts/lp/potenz-wurzel-bruchgleichungen/wortzeiten.py <name>
python3 scripts/lp/potenz-wurzel-bruchgleichungen/clips.py
python3 scripts/build-clip-fragen-ton.py s2-2a-lp-kontrolle-<name>     # nur Kontrollclips
python3 scripts/lp/potenz-wurzel-bruchgleichungen/kuerzen.py <name>
python3 scripts/build-clips.py s2-2a-lp-<name>                          # nie ohne Namen
python3 scripts/lp/potenz-wurzel-bruchgleichungen/seite.py
```

Nach jeder Änderung an festen Aufgaben (Seite, Clips, PDFs): `feste.py` nachführen, dann `pruefe.py`,
`sperre_fuellen.py`, `seite.py`, `pruefe_sperre.mjs 20000`. PDFs: `python3 scripts/build-lp-pdf.py potenz-wurzel-bruchgleichungen`.

## Nur einzelne Szenen oder Fragen neu sprechen

`clips.py` nimmt einer Szene mit geändertem Sprechertext die `dauer`; `build-clip-ton.py --szenen` verlangt aber, dass
die bisherige Spur zum Plan passt. Darum vor dem Aufruf die alte `dauer` der geänderten Szene nochmals ins Drehbuch
setzen (aus einer Kopie des alten `.json`), dann `--szenen N`, `wortzeiten.py <name>`, `clips.py`, `kuerzen.py`.
Fragen: `build-clip-fragen-ton.py <clip> --fragen 2,3:r1`. Die Antworten stehen hier in der Reihenfolge des Drehbuchs
(`wahl()` dreht nicht); wer Antworten umstellt, spricht die ganze Frage neu, weil die Tondateien nach der Lage der
Antwort heissen. `clips.py` druckt am Schluss, an welcher Stelle die richtige Antwort je Frage steht.

## Entscheide

- **Sperrschlüssel in Normalform** (seit 26.12.2026): Gleichungen mit vertauschbaren Seiten («Wurzel = Wurzel»,
  «Bruch = Bruch», 𝔻-Übung) tragen einen Schlüssel, der von der Reihenfolge der Seiten nicht abhängt (`paar()` in
  `seite.js` und `feste.py`); quadratische Bruchgleichungen heissen nach ihren Kandidaten (`bq|r1|r2`).
- **Komma in einer Menge wird nie gedeutet:** «{1,5}» kann {1; 5} oder {1.5} heissen. Die Eingabe bekommt einen
  Hinweis (Strichpunkt, Dezimalpunkt) und zählt weder als richtig noch als falsch.
- **Probe in Kurzform:** Steht die Wurzel allein, zählt «die andere Seite ist nicht negativ» überall wie die Probe
  (Festhalten Kapitel 2, Bewertungspaket). Die Probe gehört zu *jeder* Wurzelgleichung, auch zu «gleiche Wurzeln».
- **Hauptnenner = kleinster gemeinsamer Nenner** von Anfang an (Kapitel 4: bei Nennern ohne gemeinsamen Faktor ihr
  Produkt), damit Kapitel 5 nicht widerspricht.
- **Scheinlösung bei Bruchgleichungen:** Für die ausgeschlossene Zahl gibt es die Ausgangsgleichung nicht; das
  Multiplizieren mit dem Hauptnenner ist nur für die Zahlen der Definitionsmenge eine Äquivalenzumformung. Nicht:
  «mit null multiplizieren macht 0 = 0».
- **Clips: das Gegebene einer Frage steht ab 0 s als gesetzte Formel** (`ein=GEG` in `clips.py`); alles andere,
  auch die Umformungsnotiz rechts, erst nach der Antwort.
- **Läufer auf einer festen Geraden:** `build-clips.py` baut `laeufer` nur an einer Geraden mit `bewegung`. Die
  Gerade in `wurzel` / «Im Bild» trägt darum `bewegung: [[0, 1, 0]]` (ein Stützpunkt, steht still).
- **Hauptbeispiele der Clips bleiben** (\(x^4 = 256\), \(\sqrt{x+6} = x\)), obwohl sie auch im Festhalten von
  SP 2.1 stehen: Sie sind dort Vorwissen, hier der Ausgangspunkt; ihre Schlüssel sind gesperrt.

- **Ohne Taschenrechner.** Beide RLP-Kompetenzen tragen den Vermerk «auch ohne Hilfsmittel». Das ganze Leitprogramm
  und der Gesamttest kommen ohne Rechner aus; es gibt darum keine Angaben zum TI-30X.
- **Wurzeln nur aus nicht negativen Radikanden**, auch bei ungeradem Wurzelexponenten: \(x^3 = -125\) hat die Lösung
  \(x = -\sqrt[3]{125}\). Das folgt der Tabelle der Themenseite; ihr Mini-Check und ihre Lösung A3 schreiben dagegen
  \(\sqrt[3]{-27} = -3\).
- **Probe und Definitionsmenge gehören zur Lösung.** Bei Wurzelgleichungen ist die Probe in der Ausgangsgleichung
  Pflicht (Quadrieren ist keine Äquivalenzumformung), bei Bruchgleichungen die Definitionsmenge vor dem Umformen und
  der Vergleich der Kandidaten danach. Der Gesamttest kündigt beides an und gibt dafür eigene Punkte.
- **Vorzeigebeispiele, bei denen der typische Fehler ein anderes Ergebnis gibt:** \(\sqrt{x+5} + \sqrt{x} = 5\)
  (richtig 4, gliedweise quadriert 10), \(\tfrac{x}{x-4} = \tfrac{4}{x-4} + 2\) (keine Lösung; ohne die 2 zu
  multiplizieren 6).
- **Substitution weggelassen** (Themenseite, Vertiefung): Jede Gleichung des Leitprogramms geht ohne sie.
- **Abgrenzung:** Lineare und quadratische Gleichungen, Äquivalenzumformungen und binomische Formeln sind Vorwissen
  (Vortest mit Verweis auf die Leitprogramme des Grundlagenfachs); deren feste Aufgaben kommen nicht vor. Die
  quadratischen Gleichungen, die hier beim Umformen entstehen, sind Zwischenschritte und können dort vorkommen.
