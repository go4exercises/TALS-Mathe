# Bauskripte: Leitprogramm Ebenen im Raum

Leitprogramm zur Themenseite SP 4.3d Vektorgeometrie: Ebenen (`schwerpunkt/s4-3d-ebenen.html`), gebaut am 27.12.2026 im
Kapitelmuster mit dem Geometrie-Arbeitsbereich im drehbaren Raumbild (Vorbild `scripts/lp/raumgeometrie-grundlagen/`,
Sperrliste nach `scripts/lp/funktionen-transformationen/`). Kapitel: Zwei Vektoren spannen auf · Ebene durch drei
Punkte · Punktprobe · Gerade trifft Ebene · Flächen modellieren. **Das Teilgebiet ist eine TALS-Ergänzung**: Der RLP-BM
nennt in 4.3 (gedruckte Seite 81) keine Ebenen; Kopf und Kompetenzen-Kasten sagen das, die Kompetenzen K1–K5 stammen
wörtlich von der Themenseite. Kein Vermerk «ohne Hilfsmittel»: Taschenrechner überall erlaubt, gebraucht wird er kaum.
Keine Angabe zum TI-30X (kein vorhandener Clip belegt eine).

Vorwissen (genannt und verlinkt, nicht neu hergeleitet): Leitprogramme SP 4.3a (Vektoren in Komponenten), 4.3b
(Skalarprodukt — hier nicht gebraucht), 4.3c (Geraden im Raum: Parametergleichung, Punktprobe, windschief), GF 2.3
(Gleichungssysteme), SP 4.1 (Raumbild lesen). **Nicht hier** (steht ausdrücklich im Abschnitt «Weiter»): Normalen-
und Koordinatenform, Vektorprodukt, Abstand Punkt–Ebene, Winkel Gerade–Ebene in Koordinaten, Berechnung der Schnittgeraden.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/ebenen-im-raum.html` (SEO-Block nur `noindex`, bis `build-seo.py` die Seite kennt); setzt die Sperrliste aus `sperre.py` in `seite.js` ein (`[/*FEST*/]`) | **ja**, nach jeder Änderung an `seite.py`, `seite.js`, `seite.css`, an Clips, an den `.tex` oder nach einer Neuvertonung (Clipzeiten) |
| `seite.css` | eigener Teil des `<style>` | wird eingebunden |
| `seite.js` | fünf Arbeitsbereiche mit Aufgabenleiste (Raumbild mit `Sicht(az, 30°)`), zwölf Übungstypen, Bilder der Aufgaben (`geo-mini`) | wird eingebunden |
| `raum.py` | Raum-Helfer für `seite.py` und `clips.py`: `Sicht` (senkrechte Parallelprojektion), Vektorrechnung | benutzt |
| `sperre.py` | **Sperrliste, maschinell**: liest alle festen Aufgaben (Seiteninhalt, Arbeitsbereiche, Clips, alle `downloads/leitprogramme/*/*.tex`, Themenseite, die Vorwissen-Leitprogramme) und bildet Schlüssel `uv:…` (Paar von Vektoren im selben Textstück) und `p3:…` (Punktetripel). Erkennt Spalten `pmatrix`, Punkte `(a ∣ b ∣ c)`, Listen `[a, b, c]` und LaTeX-Makros `\vek{a}{b}{c}` | von `seite.py` aufgerufen; `python3 sperre.py` zeigt die Herkunft |
| `clips.py` | erzeugt die zehn Drehbücher `clips/s4-3d-lp-*.json` (Reihe «Ebenen sehen») | **ja** — rettet die gemessenen `dauer`, setzt «@wort»-Zeiten aus `wortzeiten.json`; `FEHLT=1` listet geschätzte Anker, `ANKER=1` alle gemessenen |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) → `wortzeiten.json` | nach einer Neuvertonung |
| `kuerzen.py` | kürzt stille Szenenenden | nach `wortzeiten.py` und `clips.py` |
| `zahlen.py` | rechnet alle Zahlen exakt nach (Brüche): Vortest, Clip-Beispiele, Kontrollfragen, Arbeitsbereiche, Kapitelaufgaben, Gesamttest samt Fehlerfällen des Rasters; dazu die Bildregel der Arbeitsbereiche (schmalste Ebene in px) | **ja**, Schlusszeile `ALLE ZAHLEN STIMMEN` |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp: kein Wurf trifft eine feste Aufgabe, der Wurfraum bleibt gross, die Auswahl-Antworten sind gleich häufig; **unabhängige Gegenrechnung** jeder Aufgabe über Normalenvektor und Determinante; eine von Hand geführte Liste fester Aufgaben muss in der maschinellen stehen | **ja**, braucht einen Server (Vorgabe `http://127.0.0.1:8966`) |
| `pruef-seite.mjs` | Rohes LaTeX im gesetzten Text, Unsinn-Eingaben in allen Übungen (leer, Text, `1/0`, Dezimalkomma), Regler mit Maus erreichbar bei 360 px, Fragekasten der Kontrollclips in jedem Zustand innerhalb der Bühne | **ja**, braucht den Server |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/ebenen-im-raum/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py ebenen-im-raum`.

## Ablauf nach einer Änderung an den Clips

```sh
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/ebenen-im-raum/clips.py
python3 scripts/build-clip-ton.py s4-3d-lp-<name>            # oder --szenen n für einzelne Szenen
python3 scripts/lp/ebenen-im-raum/wortzeiten.py <name>
python3 scripts/lp/ebenen-im-raum/clips.py
python3 scripts/build-clip-fragen-ton.py s4-3d-lp-kontrolle-<name>
python3 scripts/lp/ebenen-im-raum/kuerzen.py <name>
python3 scripts/build-clips.py s4-3d-lp-<name>               # nie ohne Namen: clips.json ist geteilt
python3 scripts/lp/ebenen-im-raum/seite.py
```

Nur das Bild geändert (Lage, Figur), Sprechertext gleich: `clips.py` → `kuerzen.py` → `build-clips.py` → `seite.py`.

## Bezeichnungen, Notation, Farben

- Ebene `E: r = r_A + s·u + t·v`; Stützpunkt `A`, Spannvektoren `u`, `v` (Wort der Themenseite; «Richtungsvektoren» nur
  als Klammerzusatz). Gerade `g: r = r_Q + r·d` — **immer ein eigener Parameter `r`**. Punkte `(x ∣ y ∣ z)`, Vektoren als
  Spalten, Parameterpaar `(s; t)`.
- Achsen wie auf der Themenseite: x nach vorn rechts, y nach hinten rechts, z nach oben; senkrechte Parallelprojektion,
  Höhenwinkel 30°, Azimut am Regler 10°–60° (Clips: fest, je Clip so gewählt, dass die Ebene nicht auf der Kante steht —
  Kontrollclip 1 stand bei 30° genau auf der Kante).
- **Eine Farbe, eine Bedeutung**, in Seite und Clips gleich: blau = `u` und `s`; orange = `v` und `t`; grün = das
  Gesuchte (Punkt `P`, Durchstosspunkt `D`); rot = Fehler, Sonderfall; dunkel = Gegebenes (Punkte, Gerade `g`). Das
  Ebenenstück ist auf der Seite violett getönt (Bereichsfarbe), in den Clips neutral grau (das Clip-Thema kennt kein
  Violett).
- **Punktprobe:** Zwei Zeilen bestimmen `s` und `t`, die dritte prüft — überall, auch in Lösungen und im Raster.
  Die Übung «Punktprobe» baut `P` so, dass die x- und die y-Zeile `s` und `t` eindeutig bestimmen.
- **Durchstosspunkt:** Gleichsetzen → 3×3-System in `r`, `s`, `t`; Sonderfälle am Ergebnis (Widerspruch → echt
  parallel, wahre Aussage → `g` liegt in `E`). Zwei Ebenen: beide Spannvektoren von `F` aus denen von `E` kombinierbar
  → gleiche Stellung, dann Punktprobe mit dem Stützpunkt. «Lagen im Überblick» mit den Wörtern der Themenseite
  (schneidend · echt parallel · enthalten; Schnittgerade · echt parallel · identisch).

## Feste Aufgaben (paarweise verschieden) und Sperrliste

| Ort | Ebene / Punkte |
|---|---|
| Clip 1, Festhalten 1 | `(1∣0∣1) + s(2∣1∣0) + t(0∣1∣2)`; kollinear `(4∣2∣0)` |
| Kontrollclip 1 | `(2∣1∣0) + s(1∣0∣2) + t(0∣2∣1)` |
| Arbeitsbereich 1 | `(0∣1∣1) + s(2∣0∣1) + t·v(k)` |
| Clip 2, Festhalten 2 | `A(2∣0∣1)`, `B(4∣1∣2)`, `C(1∣3∣3)`; `C′(6∣2∣3)` |
| Kontrollclip 2 | `A(1∣1∣0)`, `B(2∣3∣1)`, `C(4∣2∣3)` (eigene Zahlen seit der Durchsicht; vorher dieselbe Figur wie Clip 2 und Arbeitsbereich 2) |
| Arbeitsbereich 2 | `A(1∣1∣1)`, `B(3∣2∣2)`, `C(5∣3∣c)` |
| Clip 3, Festhalten 3 | `(1∣0∣2) + s(2∣1∣0) + t(1∣3∣1)`, `P(6∣5∣3)`, `Q(6∣5∣4)` |
| Kontrollclip 3 | `(0∣1∣1) + s(1∣1∣0) + t(0∣2∣1)` |
| Arbeitsbereich 3 | `(1∣1∣0) + s(2∣0∣1) + t(0∣2∣1)` |
| Clip 4, Festhalten 4 | `(1∣0∣0) + s(1∣1∣0) + t(0∣1∣2)`, `g: (0∣4∣6) + r(1∣−1∣−2)` → `D(2∣2∣2)` |
| Kontrollclip 4 | `(0∣0∣1) + s(1∣0∣1) + t(0∣1∣1)`, `g: (4∣3∣2) + r(−1∣−1∣0)` → `D(1∣0∣2)` |
| Arbeitsbereich 4 | `(0∣0∣4) + s(1∣0∣−1) + t(0∣2∣0)`, `g: (3∣0∣h) + r(0∣1∣c)` |
| Clip 5, Festhalten 5 | Flugdach 8 m × 4 m, 3 m → 5 m |
| Kontrollclip 5 | Flugdach 6 m × 4 m, 2.5 m → 3.5 m |
| Arbeitsbereich 5 | Pultdach der Themenseite: `(0∣0∣4) + s(6∣0∣0) + t(0∣5∣h−4)` |
| Kapitelaufgaben, Vortest | siehe `zahlen.py` (jede Aufgabe mit Namen) |
| Gesamttest | G1 `(3∣0∣−1) + s(1∣2∣0) + t(−2∣1∣1)`; G2 `A(1∣−1∣2)`, `B(4∣0∣3)`, `C(2∣2∣0)`; G3 `(0∣2∣1) + s(3∣0∣1) + t(1∣1∣−1)` und `F: (4∣3∣1) + s(4∣1∣0) + t(2∣−1∣2)`; G4 `(1∣1∣0) + s(1∣0∣2) + t(0∣1∣1)` mit `g: (2∣2∣1) + r(1∣−1∣2)` und `h: (1∣3∣2) + r(2∣1∣5)`; G5 Glasvordach 8 m × 6 m, 2.4 m → 3.3 m, Ecke über `(2∣0∣0)`, schräge Stütze ab `(3∣−2∣0)` in Richtung `(1∣2∣1)` |

Bauart verschieden gehalten (Stand nach der Durchsicht vom 27.12.2026, 11 von 26 Punkten in einer Bauart, die auf der
Seite so nicht vorkommt): G1 (b) fragt umgekehrt («für welches k keine Ebene mehr?») und verlangt die Deutung; G2 (b) und
G3 (a) sind Fehlersuchen (G3 a: eine vorgerechnete Punktprobe, der die dritte Zeile fehlt); G3 (b) lässt «dieselbe
Ebene» zeigen; G4 (b) ist der Fall «Gerade liegt in der Ebene» (0 = 0); G4 (c) widerlegt einen Fehlschluss. G5 (b) ist
die **schräge** Stütze mit Bereichsprüfung — diese Bauart zeigt Festhalten 5 mit Schritten (Kasten «Schräge Stange, Seil,
Strahl», Flugdach, Stange ab `(3∣0∣0)` in Richtung `(1∣1∣2)`), geübt wird sie in der Übung `schraeg` und in Aufgabe 5e
(Sonnensegel `A(0∣0∣2)`, `B(6∣0∣2)`, `D(0∣3∣3.5)`, Scheinwerfer ab `(2∣−1∣0)` in Richtung `(1∣1∣1)`). Die Kontrollclips haben nur Wahlfragen.

Die Zufallsübungen würfeln nie eine feste Aufgabe: Jeder Typ hat `sperr(A)` (Schlüssel gegen die Sperrliste) und
`schl(A)` (Schlüssel der Aufgabe); `seite.py` schreibt die Liste aus `sperre.py` in die Seite. **Lehre:** Die erste
Fassung von `sperre.py` kannte das Makro `\vek{…}{…}{…}` der eigenen `.tex` nicht und liess den ganzen Gesamttest
aus — aufgefallen ist es nur, weil `pruef-sperre.mjs` eine zweite, von Hand geführte Liste gegenprüft.

## Zufallsübungen: was garantiert ist

- Spannvektoren nie kollinear, drei Punkte nie auf einer Geraden — ausser die Aufgabe fragt genau danach
  («Spannen sie auf?», «Drei Punkte»); dort wird die Antwort **vor** der Wurfschleife gewürfelt (sonst verschieben
  verworfene Würfe die Anteile: gemessen 41.5 % statt 50 %).
- Schöne Lösungen: ganzzahlige `s`, `t`, `r` (Dach: Vielfache von 0.2, 0.25, 0.5); Durchstosspunkt mit `r ≠ 0`.
- Jede Aufgabe hat Fehlermuster mit eigener Diagnose (Stützvektor vergessen, `s`/`t` vertauscht, Ortsvektor statt
  Verbindungsvektor, dritte Zeile nicht geprüft, Parameter als Koordinaten, Höhe statt Höhenunterschied); kein
  Fehlwert fällt mit dem Sollwert zusammen (`pruef-sperre.mjs` zählt).
- Eingaben: Komponenten in getrennten Feldern, Lagen als Auswahl.

## Fragekasten der Kontrollclips (Lehre vom 27.12.2026)

Der Kasten steht fest bei 560 px von oben und wächst nach unten. Zwei Textzeilen, zwei Knopfreihen, eine Rückmeldung und
«Weiter» ragen schon 10 px aus der Bühne. **Am Bildschirm sieht man das nicht**: Der Fokus auf «Weiter» rollt die Bühne,
der Kasten sitzt scheinbar richtig, aber das ganze Bild ist nach oben verschoben; `pruef-clip.mjs` und `pruef-fragen.mjs`
melden es nicht. `pruef-seite.mjs` (Teil 4) misst darum in Bühnenmass (`offsetTop + offsetHeight ≤ 1080`, `scrollTop = 0`)
in jedem Zustand. Abhilfe hier: Antworten so kurz, dass drei Knöpfe in eine Reihe passen («AB, AC», «liegt in E»), oder
die Frage einzeilig. Gesprochen wird nur `sprich`/`rueck_sprich` — kürzere Knopftexte brauchen keine Neuvertonung.
In den Kontrollclips steht links nur das Gegebene (Gleichungen), kein Raumbild: Die Auflösung folgt ab y = 600 nach
der Antwort.

## Bildregel

Arbeitsbereiche: Das Ebenenstück ist in jeder Reglerstellung mindestens 12 px breit (`zahlen.py`, schmalste Ebene je
Arbeitsbereich; sim1 wird absichtlich schmal, wenn `v` auf `u` zudreht — das ist der Lerninhalt). Die Gerade ist hinter
der Ebene gestrichelt. Clips: `blick()` bricht ab, wenn etwas aus dem Fenster fiele; die Bilder jeder Szene sind
angesehen (`pruef-clip.mjs`).

## Prüfungen (alle grün am 27.12.2026)

```sh
python3 scripts/lp/ebenen-im-raum/zahlen.py
python3 .claude/skills/preflight/preflight.py leitprogramme/ebenen-im-raum.html
node .claude/tools/render-check.mjs leitprogramme/ebenen-im-raum.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/ebenen-im-raum.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/ebenen-im-raum.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/ebenen-im-raum.html
node .claude/tools/pruef-geo.mjs leitprogramme/ebenen-im-raum.html
node scripts/lp/ebenen-im-raum/pruef-sperre.mjs http://127.0.0.1:8966 20000
node scripts/lp/ebenen-im-raum/pruef-seite.mjs http://127.0.0.1:8966
node .claude/tools/pruef-fragen.mjs clips/s4-3d-lp-kontrolle-<name>.html
SP=<ordner> node .claude/tools/pruef-clip.mjs clips/s4-3d-lp-<name>.html <sekunden…>
python3 .claude/tools/sprechzeiten.py clips/s4-3d-lp-*.json
```

## Widersprüche der Themenseite (gemeldet, nicht geändert)

1. Der Clip `s4-3d-ebene` auf der Themenseite führt den Normalenvektor und die Koordinatenform ein, die Seite selbst
   bleibt bei der Parameterform. Das Leitprogramm verweist nicht auf diesen Clip.
2. Der «Parallel-Test» der Themenseite für zwei Ebenen sagt nicht, wie man prüft, ob ein Spannvektor sich aus den
   anderen kombinieren lässt. Das Leitprogramm sagt es (Ansatz `w = a·u + b·v`, zwei Zeilen bestimmen, die dritte
   testet) und bleibt sonst bei den Wörtern der Seite.

## Nachtrag 27.12.2026 — Behebung nach der Durchsicht

- **Zeiten:** Kapitel 4 neu 75 min (drei Übungen mit 3×3-Systemen von Hand, 14 Punkte Aufgaben; nicht geteilt, weil
  Gerade–Ebene und Ebene–Ebene an derselben Frage hängen: «lässt es sich aus den Spannvektoren kombinieren?»), Kapitel 5
  neu 55 min (Beispiel «schräge Stange», Übung `schraeg`, Aufgabe 5e), Gesamttest 45 min. Summe 10 + 40 + 35 + 45 + 75 +
  55 + 45 = **305 min, rund sieben Lektionen**.
- **Gleichwertige Gleichungen sind nie ein Fehler:** `AB` und `BC` mit jedem der drei Punkte als Stützpunkt ist eine
  richtige Gleichung. Rückmeldungen sagen darum «auch das spannt die Ebene auf — verlangt ist hier aber …».
  `pruef-sperre.mjs` prüft das für die Übung `spannvektoren` in jedem Wurf: Ein Fehlpaar, das dieselbe Ebene aufspannt,
  muss diesen Wortlaut tragen. Ebenen durch den Ursprung sind dort ausgeschlossen (sonst lägen Ortsvektoren in der Ebene).
- **Punktprobe:** keine Allaussage «zwei Gleichungen haben immer eine Lösung». Die zwei Zeilen müssen s und t festlegen
  (Gegenbeispiel Pultdach: y- und z-Zeile enthalten nur t). Kontrollfragen nennen darum keine bestimmte Zeile als «die,
  die nicht passt» — welche scheitert, hängt vom Rechenweg ab.
- **Rückmeldung unter den Reglern** (`bereich()` in `seite.py`): Sie schiebt sonst die Regler unter dem Finger weg;
  `pruef-seite.mjs` (Teil 3) misst die Lage vor und nach dem ersten Tipp.
- **Clips:** `zeiten()` bricht ab, wenn die Stützpunkte einer Bewegung nicht aufsteigen (zwei grüne Punkte zugleich);
  `wann()` zählt exakte Wortanfänge vor ähnlichen Wörtern («zweite» war ein Treffer für «Zeile»). Ergebnisse stehen als
  `kette()` erst beim Ergebniswort da. Szene «Zwei Ebenen»: F rot, nicht deckungsgleich mit E, Abstand auf der z-Achse.
- **Fragekasten:** Knopftexte bleiben kurz genug für eine Reihe, wenn der Fragetext zwei Zeilen braucht; Fragetext und
  Ton sagen dasselbe. Einstellige Antworten sind ausgeschrieben («drei», «y = 6»), damit der Knopf am Handy breiter ist;
  die Knopfhöhe am Handy ist Sache des Abspielers.

## Nachtrag 27.12.2026 — Durchsicht check-quali

- Übung `durchstoss`: Die Lösung zeigt jetzt den Weg (aus der Zeile ohne `t`: `s` durch `r` ausgedrückt, aus der Zeile
  ohne `s`: `t`, beides in die dritte eingesetzt) statt nur der drei Gleichungen und des Ergebnisses (Seite N6).
- Wortlaut: Aufgabe 1d («nicht kollinear» statt «verschiedene Richtungen» — Gegenrichtung ist auch kollinear),
  Festhalten 4 («Kombination der Spannvektoren: echt parallel **oder** in E»), Arbeitsbereich 4 Aufgabe 3 (woher `4 − 3`
  kommt), Ziel von Kapitel 5 (Komma).

## Nachtrag 27.12.2026 — freigegebene Vorschläge zum Gesamttest

- **G4 (c)** nennt die verlangte Rechnung: «Zeig, dass der Richtungsvektor von h eine Kombination der Spannvektoren von
  E ist, und erkläre damit, was an Lenas Schluss falsch ist.» Raster: Zeile «Kombination, Lenas Schluss» (Kombination mit
  den Zahlen 2 und 1 und die Erklärung); wer die Kombination schon in (b) gezeigt hat und darauf verweist, erhält den Punkt.
- **G5 neu 5 P, Gesamttest neu 26 P** (4 + 4 + 5 + 8 + 5): (b) verlangt Geradengleichung und Treffpunkt T (zwei Zeilen:
  «Gerade, Gleichsetzen» und «Treffpunkt»), die Frage «Liegt T auf dem Dach?» ist Teil (c). Die Arbeit ist dieselbe wie
  vorher, darum bleibt die Zeit bei 45 min (Summe 305 min). Selbsteinschätzung: 23–26 · 18–22 · 12–17 · 0–11 (dieselben
  Anteile wie vorher bei 25 P), in `bewertungspaket.tex` und in `seite.py` gleich. Die Vorgabe «20–25 Punkte» aus
  HOWTO-leitprogramme ist damit um einen Punkt überschritten.
- **Aufgabe 3d (Tisch)**: realistische Masse. Der Tisch liegt umgedreht auf der Werkbank, Fussenden in Zentimetern
  `A(0∣0∣72)`, `B(120∣0∣72.2)`, `C(0∣80∣71.9)`, `D(120∣80∣72.3)`; `s = 1`, `t = 1`, z-Zeile `72.1 ≠ 72.3` (D liegt 0.2 cm
  über der Ebene). Nachgeführt: `zahlen.py` («3d») und die Handliste in `pruef-sperre.mjs` (`HAND_UV`, `HAND_P3`).

## Nachtrag 01.01.2027 — NIEDRIG-Befunde der Prüfung

- **Schilder** rückt `entzerren()` nach jedem Zeichnen auseinander (Kästen aus `getBBox`, also passend zur Handyschrift).
- **Ansicht drehen** geht auch durch horizontales Ziehen im Bild (`.drehbar`, `touch-action:pan-y`: die Seite scrollt weiter).
- **Auswahl statt Zahl:** `frage` kennt `optionen: [[wert, text], …]` (Ja/Nein, Lage zweier Ebenen); `pruef-geo.mjs` füllt auch `select`.
- **Verdeckter Punkt** im Arbeitsbereich 3 ist offen gezeichnet (`hinterStueck()`), ebenso der Läufer im Clip «durchstoss».
- Kontrollclip 3 fragt neu nach `P(3∣4∣1)` (`s = 3`, `t = 0`), Kontrollclip 5 nach dem Bodenpunkt `(3∣1)` (`2.75 m`).
- `seite.py` lässt einen vorhandenen Footer stehen; die Verweise auf die Themenseite zeigen auf deren heutige Anker.
- Die Handliste in `pruef-sperre.mjs` folgt der Themenseite (Stand 01.01.2027).
