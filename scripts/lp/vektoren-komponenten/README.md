# Leitprogramm Vektoren: Begriff und Komponenten (SP 4.3a) — Bauskripte

Seite: `leitprogramme/vektoren-komponenten.html` · Clips: `clips/s4-3a-lp-*.json` (zehn, Reihe «Pfeile rechnen») ·
PDFs: `downloads/leitprogramme/vektoren-komponenten/` · gebaut am 27.12.2026.

Vorwissen sind die Leitprogramme Dreiecke (Pythagoras), Trigonometrische Berechnungen, Einheitskreis, Gleichungssysteme und
Raumgeometrie: Grundlagen (Raumdiagonale); keine feste Aufgabe von dort kommt hier wieder vor. Nicht Stoff: Skalarprodukt
(4.3b), Geraden (4.3c), Ebenen (4.3d).

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Planung im Kopfkommentar, Kapitel, Festhalten, Aufgaben; ruft `sperre.py` für die Sperrliste auf; Laufzeiten der Clipkarten aus den Drehbüchern |
| `seite.js` | fünf Simulationen mit Aufgabenleiste (Pfeile an Griffen ziehen, Regler), 15 Übungstypen mit Rückmeldung, Minigrafen; `[/*FEST*/]` setzt `seite.py` ein. Beginnt mit `<script>` — `node --check` direkt darauf schlägt fehl, der Pre-Flight prüft den Block in der Seite |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `vertonen.sh` | der ganze Clip-Ablauf in einem Zug (Ton, Wortzeiten, Fragen-Ton, Kürzen, Bau, Seite): `bash …/vertonen.sh [clip …]` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | passt die Szenendauern an Ton und Bewegungen an (kürzt Stille, verlängert, wo eine Bewegung sonst abbricht), ohne neuen Ton |
| `szenenzeiten.py` | Szenenanfänge je Clip, für `.claude/tools/pruef-clip.mjs` |
| `sperre.py` | erzeugt die Sperrliste in Normalform aus seite.py, Leistenzielen, Drehbüchern, beiden `.tex`, der Themenseite und den Vorwissens-Leitprogrammen; `python3 sperre.py` druckt Schlüssel mit Herkunft |
| `zahlen.py` | rechnet die Zahlen der Seite, der Clips und der PDFs (auch die Fehlerfälle des Bewertungspakets) in python3 nach |
| `pruef-sims.mjs` | löst jede Leistenaufgabe mit echter Maus (Griffe ziehen, Regler klicken) bei 1280/360/1600 px, hell und dunkel; Reglerenden; Fingerzug bei 390 px; meldet Überstand und rohen Text |
| `pruef-finger.mjs` | löst jede Leistenaufgabe bei 360 px mit echtem Touch (`hasTouch`, Finger über `Input.dispatchTouchEvent`), Griffe in vielen kleinen Bewegungen; meldet `pointercancel`, Rollen der Seite beim Ziehen, ein springendes Bild und eine Formelzeile, die bei gleichem Schalterzustand ihre Höhe ändert; prüft, dass die Seite neben dem Bild rollt |
| `pruef-eigen.mjs` | 20 000 Würfe je Übungstyp gegen eine zweite, von Hand geführte Aufstellung der festen Aufgaben (`FEST` dort); unsinnige Eingaben (leer, Text, `1/0`) in jedem Feld; rohes LaTeX |
| `pruef-kasten.mjs` | Fragekasten der Kontrollclips in jedem Zustand (gestellt, jede Antwort, jede Falle, daneben, Treffer): ganz in der Bühne, nichts läuft über, keine Formel verdeckt (Muster aus `scripts/lp/ebenen-im-raum/pruef-seite.mjs`) |
| `pruef-klick.mjs` | Kontrollclips eingebettet im Leitprogramm bei 1600 und 390 px: jeder Fragekasten liegt in der Bühne; echte Tipps auf Ziel, Toleranzrand, die vier Nachbar-Gitterpunkte und jede Falle; nennt Toleranz und Gitterweite in px. Ports aller Prüfskripte über `PORT` (Vorgabe 8963) |

## Ablauf

```bash
python3 scripts/lp/vektoren-komponenten/seite.py
python3 .claude/skills/preflight/preflight.py leitprogramme/vektoren-komponenten.html
python3 scripts/build-lp-pdf.py vektoren-komponenten
```

Clips (immer mit Namen — `build-clips.py` ohne Namen schreibt die geteilten Sammeldateien neu):

```bash
bash scripts/lp/vektoren-komponenten/vertonen.sh                  # alle zehn
bash scripts/lp/vektoren-komponenten/vertonen.sh betrag kontrolle-betrag
```

Ändert nur, was auf der Bühne steht (Bild, Formel, Notiz), genügen `clips.py` und `build-clips.py s4-3a-lp-<name>`.

## Prüfen

```bash
python3 -m http.server 8963 &      # im Repo-Root; am Schluss per PID beenden
python3 scripts/lp/vektoren-komponenten/zahlen.py
SP=<Ordner> node scripts/lp/vektoren-komponenten/pruef-sims.mjs
node scripts/lp/vektoren-komponenten/pruef-finger.mjs
node scripts/lp/vektoren-komponenten/pruef-eigen.mjs              # GEGENPROBE=1 …: dann müssen Treffer fallen
BILDER=<Ordner> node scripts/lp/vektoren-komponenten/pruef-klick.mjs
node scripts/lp/vektoren-komponenten/pruef-kasten.mjs
node .claude/tools/pruef-uebungen.mjs leitprogramme/vektoren-komponenten.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/vektoren-komponenten.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/vektoren-komponenten.html
node .claude/tools/pruef-fragen.mjs s4-3a-lp-kontrolle-<name>
SP=<Ordner> node .claude/tools/pruef-clip.mjs clips/s4-3a-lp-<name>.html <sekunden…>
```

## Umfang

- **Zeit:** 10 + 40 + 45 + 40 + 50 + 55 + 45 = 285 min, gut sechs Lektionen (Vorwissen, Kapitel 1 bis 5, Gesamttest).
- **Punkte:** Vortest 10 (Schwelle 7) · Aufgabenblöcke 11 / 13 / 13 / 13 / 14 · Gesamttest 25, rund 45 min.
- **Gesamttest:** Teil A ohne Rechner (G1 bis G4, 16 P), Teil B mit Rechner (G5, G6, 9 P), rund 45 min. G1 Vektor aus dem Bild,
  Anfangspunkt, Ortsvektor, Abstand im Raum → Kapitel 1 (Teil d: 3) · G2 Vektorgleichung, Summe und Differenz zeichnen, k für kollinear → 2 ·
  G3 Betrag, Einheitsvektor, 50 Einheiten in Richtung a, \(|\vec a + \vec b|\) → 3 · G4 Vorzeichen am Bild, Gleichungssystem, Probe → 5 ·
  G5 Polarform beide Richtungen, Rechnerwinkel deuten → 4 · G6 Flugzeug im Wind, rückwärts (\(\vec v = \vec g - \vec w\)) → 4 und 2.
  10 von 25 Punkten in einer Bauart, die keine Kapitelaufgabe hat; keine Zahlen von Seite oder Clips (Prüfung PDFs M1, M2).

## Festlegungen

- **Vektor ≠ Pfeil.** Ein Vektor hat viele Pfeile; «derselbe Vektor» heisst gleiche Komponenten. Simulation 1 lässt den Pfeil am
  Fuss verschieben, ohne dass sich die Spalte ändert.
- **Schreibweise:** Punkt in einer Zeile mit Strich `P(x \mid y)`, Vektor als Spalte (`pmatrix`, nicht `\binom` wie auf der
  Themenseite — `\binom` setzt zu klein und kann keine drei Zeilen). In Fragetexten der Clips (reiner Text) steht
  «oben …, unten …». Polarform `(r;\ \varphi)`, Winkel in Grad, \(0^\circ \leq \varphi \lt 360^\circ\).
- **Winkel:** Rechnerwert \(\varphi' = \arctan(a_2/a_1)\) ist nie die Antwort, bevor der Quadrant geprüft ist (Tabelle im
  Festhalten 4). Gerundetes steht mit «≈», zwei Dezimalen; Übungen nehmen ±0.015 an.
- **Rechner:** Für Polarumrechnung und Vektoren ist keine Tastenfolge des TI-30X Pro MathPrint durch einen Clip belegt. Darum
  nur «Rechner auf Grad» und die gewöhnlichen Tasten für cos, sin, arctan — keine Rechneranzeige, kein Menüname.
- **Farben:** blau = \(\vec a\) und sein Faktor · orange = \(\vec b\), Winkel \(\varphi\) · grün = Ergebnis (Summe, Differenz,
  Ziel \(\vec c\), Einheitsvektor) · rot = Fehlerbild · Tinte = gegebene Punkte. Gleich auf Seite, in den Reglern und in den
  Clips. (Die Themenseite zeichnet die Summe violett; hier ist Violett die Bereichsfarbe und Grün das Ergebnis.)
- **Eingabe:** je Komponente ein Feld (Spalte), Punkte als Zeile mit Strich. Leere Felder, Text und `1/0` geben einen Hinweis
  und zählen nicht als Versuch; Brüche (`7/2`) und Dezimalkomma werden gelesen.
- **Leiste:** Solange ein Griff gezogen wird, zählt nichts (`ziehend`); gewertet wird beim Loslassen (`griff-los`), bei Reglern
  und Pfeiltasten sofort. So löst niemand eine Aufgabe im Vorbeifahren, und das Bild springt nicht unter dem Finger.
  Die Livezeile (`formel()`) wächst, schrumpft aber nicht — sonst verschiebt ein Zeilenumbruch das Bild mitten im Zug.
- **Simulation 5, letzte Aufgabe:** kollineare Richtungen; verlangt sind zwei verschiedene Einstellungen (unendlich viele Zerlegungen), der Fall «keine» steht in der Auflösung.
- **Griffe:** Fangfläche 19 Einheiten Radius (bei 360 px Breite 37.5 px, bei 390 px 41 px); `touch-action:none` auf dem Griff **und** auf dem `<svg>` der drei Bilder mit Griffen (Simulation 1 bis 3; die Bilder mit Reglern behalten `pan-y`), sonst kann ein Fingerzug abbrechen; mit Tab erreichbar, Pfeiltasten verschieben.
- **Griffe übereinander:** Der Griff, der eine Aufgabe lösen muss, liegt oben (Simulation 1 die Spitze, Simulation 3 b, Simulation 2 a); der untere bekommt, sobald beide auf demselben Punkt liegen, einen um 22 Bildeinheiten zur Bildmitte versetzten Knopf an einem kurzen Strich (`entdecken()`, `G.versetze()`). Ohne das war der Nullvektor eine Sackgasse (Prüfung Seite H1). `pruef-finger.mjs` stellt den Nullvektor in Simulation 1 und 3 her und löst ihn mit dem Finger wieder auf.
- **Fehlwege:** Kein Wurf darf so gebaut sein, dass ein diagnostizierter Fehlweg den Sollwert liefert (Faktor nur auf eine Komponente, Komponenten addiert, Beträge der Ortsvektoren subtrahiert, Gleichungen aus den Vektoren statt aus den Zeilen). `pruef-eigen.mjs` rechnet jeden Fehlweg unabhängig nach und verlangt 0 Treffer; es prüft auch die Verteilung (Raumanteil in «Betrag», Grundvektoren in «Vektor mit Länge») und die Rückmeldung «Fast» beim gerundeten Einheitsvektor.
- **Formelzeile über dem Bild:** feste Mindesthöhe je Simulation und Schalterzustand (Klassen `an-ev`, `an-su`, `an-rw` aus `formel()` in `seite.js`, gemessen bei 320 bis 700 px). Ändert sie ihre Höhe beim Ziehen, springt das Bild unter dem Finger und der Zug landet ein Kästchen daneben (so gefunden bei Simulation 3, Spitze in den Ursprung). Neue oder längere Formelzeile → `pruef-finger.mjs` und die Höhen in `seite.py` nachführen.
- **Clips:** Pfeile als `strecken` mit `"pfeil": true`; wandernde und drehende Pfeile als `figuren` (`Bild.wander`, `Bild.dreh`).
  Der Vektorpfeil über einem Buchstaben ist selbst gezeichnet (`Bild.vname`, Strecken mit `_name`) — das Zeichen U+20D7 kommt
  sonst aus einer Ersatzschrift. Eine zweizeilige Spalte der Grösse g braucht rund 3.2·g Höhe bis zum nächsten Element.
- **Fragekasten:** Er sitzt fest bei 560 von 1080 Bühnenpunkten und darf höchstens 520 hoch werden; `pruef-clip` und
  `pruef-fragen` sehen einen Überstand nicht. Gemessen: Frage 1 Zeile, Antworten 2 Reihen, Rückmeldung 2 Zeilen = 524 (zu hoch).
  Je Fragezeile ±49, je Antwortreihe ±78, je Rückmeldezeile ±43. Eine Fragezeile fasst rund 44 Zeichen, eine Rückmeldezeile rund 53,
  eine Antwortreihe 752 Punkte (Knopf ≈ 16 je Zeichen + 57). Darum: «oben 7, unten −2» braucht zwei Reihen — dann Frage und
  Rückmeldung je einzeilig; kurze Antworten in einer Reihe erlauben zwei Zeilen Frage und zwei Zeilen Rückmeldung.
  Gesprochen wird derselbe Wortlaut wie angezeigt (Zahlen und Zeichen ausgeschrieben).
- **Klickfragen:** Fenster so eng wie fachlich möglich (6 bis 7 Gitterzellen), Toleranz knapp unter der halben Gitterweite:
  0.49 Einheiten auf dem Einerraster, 2.4 auf dem Fünferraster (Kontrolle 3: Ziel (15 | 20), Tripel 15-20-25). Am Handy (Bühne 374 px)
  sind das 10 bis 12 px, bei 1600 px 38 bis 44 px. Alle fünf Ziele haben nur nichtnegative Koordinaten — das Zahlenfeld des Abspielers
  bietet am iPhone kein Minus. Ziele: (1 | 3), (3 | 2), (15 | 20), (0 | 2), (3 | 3). Ein Ziel darf nicht am Fensterrand liegen
  (r = 3 im Fenster bis 3.5: ein Tipp knapp darüber zählte am Handy nicht). Fallen müssen im Fenster liegen. `pruef-klick.mjs` tippt
  Ziel, Toleranzrand, die vier Nachbar-Gitterpunkte und jede Falle bei 1600 und 390 px.
- **Bild und Ton:** Ein Resultat erscheint auf dem gesprochenen Wort, nicht mit der Rechnung am Satzanfang (Helfer `stufen()` in
  `clips.py`), auch in den Auflösungen der Kontrollclips. `clips.py` bricht ab, wenn ein Anker geschätzt werden müsste (ausser mit
  `VOR_VERTONUNG=1`, so ruft `vertonen.sh` den ersten Bau auf): Am 27.12.2026 überschrieb ein zweites `WZ = fen(…)` die Wortzeiten,
  und alle 120 Anker von Kapitel 5 waren still geschätzt (bis 4.4 s zu spät). Fenster heissen darum nie wie eine andere Grösse
  des Moduls. `kuerzen.py` kürzt und verlängert (füllt mit Stille auf, wenn eine Bewegung sonst nicht fertig wird).
- **Feste Beispiele je Kapitel 3:** 6-8-10 nur im Lernclip und in Leiste 3; Festhalten 12-16-20, Kontrollfragen 5-12-13, 9-12-15,
  15-20-25; Aufgaben 5-12-13 (3a), 8-15-17 (3c), 10-24-26 (3d); Gesamttest 7-24-25.
- **Sperrliste:** wird bei jedem Lauf von `seite.py` durch `sperre.py` neu erzeugt (nichts von Hand). Schlüssel: `P:` Paar aus
  zwei Punkten oder Vektoren, `B:` Betrag ohne Vorzeichen und Reihenfolge (seit der Prüfung vom 27.12.2026 von keinem Übungstyp mehr gebraucht: «Betrag» und «Vektor mit Länge» sperren nach `E:`, sonst nimmt jedes feste Beispiel acht Vektoren aus dem Wurfraum), `E:` einzelner Vektor, `O:` Polarform. Kommt eine
  feste Aufgabe dazu, deren Zahlen nirgends ausgeschrieben stehen (Lösung einer Leistenaufgabe, Ergebnis einer Teilaufgabe), gehört sie in `ZUSATZ` in `sperre.py`; jede neue feste Aufgabe gehört zusätzlich in die zweite Aufstellung `FEST` in `pruef-eigen.mjs` — sonst prüft die Gegenprobe
  sie nicht.
- **Nicht aufgenommen:** Schwerpunkt eines Dreiecks (Themenseite A6) — nur der Mittelpunkt einer Strecke (Festhalten 2, 2e).
