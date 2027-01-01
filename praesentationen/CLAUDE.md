# CLAUDE.md — praesentationen/

Lädt nur, wenn Claude an Dateien in `praesentationen/` arbeitet. Aufbau, Eintragen und Prüfen stehen in
`HOWTO-praesentationen.md`. Hier: die einzelnen Präsentationen.

Die vier zum Grundlagenfach sind extern gebaut und mit wenig Eingriff übernommen; die 14 zum Schwerpunktfach (unten) sind im Repo gebaut. Sie haben ihr eigenes Aussehen (Heft-Look,
Bühne 1600 × 900, eigene Navigationsleiste) und öffnen sich in einem neuen Fenster. Alle Formeln stehen
in MathJax; Texte aus dem Skript laufen über `mjHTML`. Beschriftungen in den SVG-Figuren sind Text.
Das Karoraster des Originals ist entfernt (Wunsch vom 23.11.2026, gilt für jede neue Präsentation).
Auf den Folien steht seit 30.11.2026 (Wunsch des Auftraggebers) weder Name noch Datum, und im Kopf der Folie kein
«Mathe begreifbar» mehr, nur das Kapitel rechts; links steht seit 01.01.2027 der Home-Knopf zu begreifbar.ch (`../heim.css`, HOWTO §3). Die Fusszeile jeder Folie trägt links nur noch den Link
https://mathe.begreifbar.ch/ (absolut, damit er auch in einer heruntergeladenen Datei funktioniert), rechts die Foliennummer,
wo das Original eine hatte. Neben «Vollbild» führt die Taste «Präsentationen» (`#praes`) zur Übersicht.
Ist der Index ausgeblendet (Taste «Index», unter 900 px von Anfang an), erscheint rechts daneben eine Auswahlliste der Folien
(`select#folienwahl`, nach Kapiteln, Einträge «n · Titel» in Klartext; aus Physik übernommen, dort `id="wahl"` — in Mathe
anders, weil `sinussatz-cosinussatz.html` schon ein `#wahl` auf einer Folie hat). Im Skript heisst sie `wahlListe`.
Im Vollbild blendet sich der Index von selbst aus und kommt beim Verlassen im vorigen Zustand zurück (`fullscreenchange`,
Merker `indexVorher`; seit 26.12.2026 in allen 18, aus Physik übernommen).

- `praesentationen/planimetrie.html` (seit 30.11.2026, Vorlage `Planimetrie-kompakt.html`), gebaut wie `einheitskreis.html`:
  14 Themen über den Index rechts (seit 30.11.2026 statt der Auswahlliste oben), je mit Schritten und Auftrag mit Lösung. Winkel an Geraden, Winkel im Dreieck, Winkel am
  Kreis und Thales, besondere Linien, Kongruenzsätze (g5.2a); Flächen der Vierecke, regelmässige Vielecke, Sehnen- und
  Tangentenviereck (g5.2b); Kreis, Kreisteile (g5.2c); zentrische Streckung, Strahlensätze, Strecken teilen, Goldener
  Schnitt (g5.2d). Der Rücklink von Thema 1 (Winkel an Geraden) zeigt seit 30.11.2026 auf g5.1 `#winkelpaare`, wo Scheitel-,
  Stufen- und Wechselwinkel stehen. Strecken teilen und Goldener Schnitt stehen auf keiner Themenseite; ihr Rücklink zeigt auf g5.2d.
  **Rücklink wechselt mit dem Thema** (`STOFF`, `TS`; seit 30.11.2026 rechts in der Fusszeile jeder Folie), **Vorwahl** über `planimetrie.html#thema=N`
  (N ab 1); die Bausteine auf g5.2a–d öffnen beim ersten Thema der Seite (1, 6, 9, 11). Beides auf Wunsch vom 30.11.2026.
  Die eingebetteten Schriften des Originals (Source Sans 3, Source Serif 4, rund 290 KB) sind durch `../schriften.css`
  ersetzt. Rechenkern (`bes`, `sehne`, `zweitC`, `vieleck`, `tangE`, `kreisteil`, `streck`, `zweitB`, `teilung`, `teilText`, `G`)
  zwischen den KERN-Marken; Selbsttest `scripts/verify_planimetrie.js` gegen Konstruktionen aus Koordinaten in python3.
  Beschriftungen und Messwerte in den Figuren (`info`) sind Text.
  **Notation vom Original, auf Wunsch nicht an g5.2a angeglichen:** Kongruenzsätze sss, sws, wsw, Ssw, sSw, wo g5.2a SSS,
  SWS, WSW, SsW, sSW schreibt.
  Angepasst: sSw hiess «zwei Lösungen»; jetzt «nicht eindeutig: zwei, eine oder keine Lösung, hier zwei».
- `praesentationen/einheitskreis.html` (seit 23.11.2026), **anders gebaut als die beiden anderen**: keine Folienfolge,
  sondern acht Themen über den Index rechts (seit 30.11.2026 statt der Auswahlliste oben), je mit Schritten («Weiter» und «Zurück», seit 30.11.2026 über das Thema hinaus wie in den
  Folien-Präsentationen; «Von vorn» und «Alle Schritte» seither entfernt) und einem Auftrag mit umschaltbarer Lösung unten in der Figur (`AUF`, `LOE`). Themen: Grad und
  Bogenmass, Sinus und Cosinus, Tangens, Vorzeichen/Wertebereich/Periode, Symmetrien, vom Wert zum Winkel, spezielle
  Winkel, elementare Gleichungen (sieben Beispiele in `BSP`, Auswahlliste). Keine Titelfolie: Der Rücklink steht rechts in
  der Fusszeile jeder Folie. Verlinkt aus g5.4 (`#definition`) und g5.5 (`#grundgleichung`).
  Rechenkern (`piTeX`, `loesungen`, `exakt`, `UMK`, `BSP`) zwischen den KERN-Marken; Selbsttest
  `scripts/verify_einheitskreis.js`: Lösungen in python3 durch Abtasten und Halbieren, exakte Werte aus dem TeX-Text
  zurückgerechnet. In der Auswahlliste der Beispiele (`<option>`) steht Klartext, weil dort kein MathJax möglich ist; die
  Beispiele tragen darum `t` (Liste) und `tt` (TeX für die Folie). Beschriftungen der Figuren mit `g1` (Klartext),
  Folientexte mit `gT` (TeX).
- `praesentationen/rechtwinkliges-dreieck.html` (seit 23.11.2026), 18 Folien: rechtwinkliges Dreieck,
  Thaleskreis, Satz des Pythagoras, Kathetensatz und Höhensatz (je mit Scherungen bewiesen),
  \(\sqrt{n}\) mit dem Höhensatz konstruieren, drei ähnliche Dreiecke, Seitenverhältnisse und
  Sinus/Cosinus/Tangens, dazu sieben Aufgabenfolien mit 20 Aufgaben (alle Lösungen am 23.11.2026 in
  `python3` nachgerechnet). Verlinkt aus g5.2a (`#pythagoras`) und g5.3 (`#recht-dreieck`).
  **Folienindex** rechts neben der Folie (seit 30.11.2026, wie in `sinussatz-cosinussatz.html`): `#buehne` mit `#deck` und
  `nav#index`, je Folie ein Knopf, Kapitel (`sec`) als Zwischentitel; Taste «Index» (`#idx`) blendet ihn aus, unter 900 px
  zu Beginn ausgeblendet.
  Farbmakros `\ca`, `\cb`, `\cc`, `\ch`, `\cr` in der MathJax-Einstellung (Farben wie `--a`, `--b`, `--c`,
  `--h`, `--rot`). Ergebnisse über `E(tex)` (fett, grün durch `.loes b`). Kein Rechenkern; geprüft von
  `verify_praesentationen.js`.
  **Notation vom Original:** GK, AK, H für die Seiten, \(p\) bei \(a\), \(q\) bei \(b\).
- `praesentationen/sinussatz-cosinussatz.html` (seit 23.11.2026), 6 Folien: allgemeines Dreieck, Herleitung
  von Sinussatz (mit Umkreis) und Cosinussatz über die Höhe, «Welcher Satz führt zum Ziel?» mit sechs Fällen
  (Konstruktion und Rechenweg, Werte über Regler), Überblick. Verlinkt aus g5.3 (`#strategie`, Rücklink auf
  `#schief-dreieck`). Rechenkern (`FALL`, `loese`, `punkte`, `rechnung`) zwischen den KERN-Marken; Selbsttest
  `scripts/verify_sinussatz-cosinussatz.js` mit allen ganzzahligen Reglerwerten (bis 20000 je Fall) gegen eine
  Konstruktion aus Koordinaten in `python3`.
  **Notation vom Original, auf Wunsch nicht an g5.3 angeglichen:** Fälle SsW, sSw (zwei Lösungen) und SWW,
  wo g5.3 SSW und WWS schreibt.
  **Folienindex** rechts neben der Folie (seit 30.11.2026, Aufbau wie in `rechtwinkliges-dreieck.html`).
  Angepasst: Im Überblick stand «Cosinussatz» rot (Rot = Fehler/Achtung); jetzt blau.

## Schwerpunktfach: 14 Präsentationen (seit 24.12.2026)

Je Teilgebiet des Schwerpunktfachs eine Präsentation, **im Repo gebaut** (keine externe Vorlage), alle nach dem Muster von
`planimetrie.html`: Themen über den Index rechts, je vier Schritte, bewegte Figur mit Reglern, Auftrag mit Lösung
(`AUF`, `LOE`), Rücklink je Thema (`TS`, `STOFF`), Vorwahl `#thema=N`. Pilot und Vorlage der anderen 13 ist
`polynomfunktionen.html`; sein **GRAPH-BAUKASTEN** (zwischen `GRAPH-BAUKASTEN:ANFANG/ENDE`: `Fig`, `achsen`, `kurve`,
`flaeche`, `lot`, `zieh`, `info` …) und die Deckmaschine stehen wörtlich in allen. Sub-Seiten (2.2a–c, 3.2a/b, 3.4a/b,
4.2a–c, 4.3a–d) sind Abschnitte **einer** Präsentation mit Zwischentiteln im Index. Jede hat einen Rechenkern zwischen
den KERN-Marken und einen eigenen Selbsttest `scripts/verify_<name>.js` mit Gegenrechnung in `python3` (alle im Pre-Flight).
Die Buch-PDFs in `../math` dienten nur zur Abgrenzung des Umfangs; alle Beispiele und Aufträge sind eigene.

| Datei | Teilgebiet | Themen | Bausteine (Abschnitt, `#thema`) |
|---|---|---|---|
| `terme-strukturen.html` | 1.1 | 10 | s1-1 `#definition` 1 |
| `potenzen.html` | 1.2 | 11 | s1-2 `#potenzgesetze` 1 |
| `logarithmen.html` | 1.3 | 10 | s1-3 `#definition` 1 |
| `gleichungen-strategie.html` | 2.1 | 9 | s2-1 `#definition` 1 |
| `gleichungstypen.html` | 2.2a–c | 14 | s2-2a `#darstellungen` 1 · s2-2b `#typen` 5 · s2-2c `#typen` 9 |
| `funktionen-transformationen.html` | 3.1 | 12 | s3-1 `#typen` 3 |
| `potenz-wurzelfunktionen.html` | 3.2a/b | 12 | s3-2a `#typen` 1 · s3-2b `#darstellungen` 7 |
| `polynomfunktionen.html` | 3.3 | 11 | s3-3 `#definition` 1 · s2-2c `#darstellungen` 10 |
| `exponential-logarithmusfunktionen.html` | 3.4a/b | 13 | s3-4a `#einstieg` 1 · s3-4b `#definition` 10 |
| `trigonometrische-funktionen.html` | 3.5 | 13 | s3-5 `#darstellungen` 1 |
| `betragsfunktionen.html` | 3.6 | 11 | s3-6 `#definition` 3 · s2-2c `#definition` 7 |
| `raumgeometrie-grundlagen.html` | 4.1 | 11 | s4-1 `#einstieg` 1 |
| `stereometrie.html` | 4.2a–c | 13 | s4-2a `#definition` 1 · s4-2b `#definition` 4 · s4-2c `#definition` 10 |
| `vektorgeometrie.html` | 4.3a–d | 19 | s4-3a/b/c/d `#definition` 1 · 9 · 12 · 18 |

Der Baustein steht am **Ende** des genannten Abschnitts. Einzelne Rücklinks zeigen ins Grundlagenfach, wo die
Schwerpunktseite keinen eigenen Abschnitt hat (g1-3, g2-2a, g3-1).

- **Extrempunkte mit der Tabelle des TI-30X Pro MathPrint** (Wunsch vom 24.12.2026): nie «am Graphen ablesen», sondern
  numerisch einkreisen (`table`, `f(x)=`, `Start`, `Step`; `anzeige`, Kern `tabelle`/`einkreisen`). So in
  `polynomfunktionen.html` (Thema 9 und 11); in `gleichungen-strategie.html` (Thema 8) dieselbe Tabelle für den
  Vorzeichenwechsel. Belegt ist nur, was die Clips `g3-1-ti30x-wertetabelle` und `g3-3-ti30x-scheitel-tabelle` zeigen;
  Stellenzahl und Zeilenzahl der nachgebildeten Anzeige sind **nicht am Gerät geprüft**.
- **Notation folgt den Schwerpunkt-Themenseiten:** Lösungsmenge `L`, Definitionsmenge `D` (nicht `\mathbb{L}`), Intervalle
  `[a; b]`, `]a; b[`; ungerade Wurzeln nur für nichtnegative Radikanden (wie s3-2b). Vereinigungen von Intervallen stehen
  mit `\cup` (`gleichungstypen`, `funktionen-transformationen`), wo s2-2c die Mengenschreibweise mit «∨» hat.
- **Raumbilder:** `stereometrie.html`, `raumgeometrie-grundlagen.html` und `vektorgeometrie.html` haben je eine eigene
  Klasse `Raum` (drehbare Parallelprojektion, verdeckte Kanten gestrichelt); die drei Fassungen sind nicht dieselbe.
- **Umlaute in `\text{…}`** setzt MathJax-SVG als `<text>` in der Seitenschrift (fett, serifenlos). `betragsfunktionen.html`
  behebt das mit `mjx-container svg text{font-family:var(--serif);font-weight:400}`; die anderen 13 haben keine Umlaute
  in Formeltexten. Wer einen einführt, braucht die Regel auch.
- Vektoren in den Figuren von `vektorgeometrie.html` tragen einen gezeichneten Pfeil, Spalten stehen als `pmatrix`.
- **Entschieden am 24.12.2026** (der Auftraggeber überliess die Wahl): `L`/`D` bleiben, weil die Schwerpunkt-Themenseiten
  so schreiben; `\cup` bleibt, es steht schon auf g2-2b; Pfeil und `pmatrix` in der Vektorgeometrie bleiben (die
  Themenseiten schreiben ebenfalls `\vec`). Teilweises Radizieren und Nenner rational machen (`potenzen.html`, Thema 9)
  bleiben, sie stehen auf g1-4; Bruchungleichungen (`gleichungstypen.html`, Thema 14) bleiben, g2-2b weist sie
  ausdrücklich dem Schwerpunktfach zu.
