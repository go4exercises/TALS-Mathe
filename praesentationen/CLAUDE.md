# CLAUDE.md — praesentationen/

Lädt nur, wenn Claude an Dateien in `praesentationen/` arbeitet. Aufbau, Eintragen und Prüfen stehen in
`HOWTO-praesentationen.md`. Hier: die einzelnen Präsentationen.

Alle sind extern gebaut und mit wenig Eingriff übernommen. Sie haben ihr eigenes Aussehen (Heft-Look,
Bühne 1600 × 900, eigene Navigationsleiste) und öffnen sich in einem neuen Fenster. Alle Formeln stehen
in MathJax; Texte aus dem Skript laufen über `mjHTML`. Beschriftungen in den SVG-Figuren sind Text.
Das Karoraster des Originals ist entfernt (Wunsch vom 23.11.2026, gilt für jede neue Präsentation).
Auf den Folien steht seit 30.11.2026 (Wunsch des Auftraggebers) weder Name noch Datum, und im Kopf der Folie kein
«Mathe begreifbar» mehr, nur das Kapitel rechts. Die Fusszeile jeder Folie trägt links nur noch den Link
https://mathe.begreifbar.ch/ (absolut, damit er auch in einer heruntergeladenen Datei funktioniert), rechts die Foliennummer,
wo das Original eine hatte. Neben «Vollbild» führt die Taste «Präsentationen» (`#praes`) zur Übersicht.
Ist der Index ausgeblendet (Taste «Index», unter 900 px von Anfang an), erscheint rechts daneben eine Auswahlliste der Folien
(`select#folienwahl`, nach Kapiteln, Einträge «n · Titel» in Klartext; aus Physik übernommen, dort `id="wahl"` — in Mathe
anders, weil `sinussatz-cosinussatz.html` schon ein `#wahl` auf einer Folie hat). Im Skript heisst sie `wahlListe`.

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
