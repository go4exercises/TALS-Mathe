# TODO — Übertrag ins Schwesterprojekt (TALS Physik)

Hier sammeln sich Änderungen aus TALS-Mathe, die auch in TALS-Physik gehören
(gemeinsame CSS-Muster, didaktische Module, Nav-Logik, geteilte JS-Helfer).
Claude Code editiert NIE über Repos hinweg — Einträge werden hier vermerkt und
später in einer Physik-Session von Hand portiert.

Format pro Eintrag: Datum · was · wo (Datei/Selektor) · warum.

**Bereinigt am 28.09.2026:** Alle Einträge wurden gegen das Physik-Repo geprüft
(Stand `f115899`, nur gelesen). Erledigte und gegenstandslose sind entfernt —
ihr Wortlaut steht in der Git-Geschichte dieser Datei. Übrig waren danach drei; neue kommen unten dazu.
**Abgeräumt am 06.10.2026:** vier Einträge vom 30.09.–03.10.2026 (Styleguide-Regeln, `build-clips.py`
mit Bewegung und Fragen, drei Werkzeuge, Leitprogramm-Erstellung) — in Physik umgesetzt
(Warteschlange `OFFEN` in `scripts/abgleich.py`, Quelle Physik, 03.10.2026; nachgesehen: STYLEGUIDE §2.6a
und §5.5, `scripts/lp/` mit sechs Leitprogrammen, Skill `lp-pruefung`, vier Prüfwerkzeuge).
**Abgeräumt am 07.10.2026:** die zwei Einträge vom 06.10.2026 (Leitprogramme-Seite mit Kacheln,
`clips.html` in drei Spalten) — in Physik umgesetzt (Commit `2641b57`; nachgesehen: `scripts/clips_bibliothek.py`,
21 Tabellen in `clips.html`, Kachelzeilen in `leitprogramme.html`).
**Abgeräumt am 08.10.2026:** die zwei Einträge vom 07.10.2026 (`abgleich.py` mit DATEN und Suchtitel der
Leitprogramme; gemeinsamer `build-clips.py`) — in Physik umgesetzt (Eintrag in `OFFEN`, Quelle Physik, 07.10.2026;
nachgesehen: `TEXTBREITE_BEGRENZEN` in Physiks `build-clips.py`, Ähnlichkeit 99.8 %).
**Abgeräumt am 10.10.2026:** der Eintrag vom 08.10.2026 (`clips_bibliothek.py`, Clipnamen mit Grossbuchstaben) —
in Physik umgesetzt (Eintrag in `OFFEN`, Quelle Physik; Physiks `abgleich.py` hier übernommen).
**Abgeräumt am 11.10.2026:** der Eintrag «Marken wörtlich kopieren» vom 11.10.2026 — in Physik umgesetzt
(nachgesehen: HOWTO-werkzeuge Z.42, HOWTO-simulationen Z.39; Physiks `abgleich.py` hier übernommen).
**Abgeräumt am 10.10.2026 (zweiter Durchgang):** der Eintrag vom 10.10.2026 (`build-clip-ton.py`, sieben
Aussprache-Einträge) — in Physik umgesetzt (`1aca43e`; nachgesehen: `build-clip-ton.py` deckungsgleich, 12 Clips und
2 Fragen neu vertont, «ppm, parts per million,» in drei Clips).
**Abgeräumt am 08.10.2026 (zweiter Durchgang):** die zwei Einträge vom 08.10.2026 (`build-clips.py` dritte Runde;
Teilvertonung `--szenen`/`--fragen`) — in Physik umgesetzt (Eintrag in `OFFEN`, Quelle Physik, 08.10.2026;
nachgesehen: `build-clip-ton.py` byte-gleich, `abgleich.py` meldet keine Drift in `build-clips.py`).
**Abgeräumt am 11.10.2026:** die drei Einträge vom 10.10.2026 («Footer aus einer Quelle») und 11.10.2026 (Selbsttest
prüft auch Rückmeldung; kompakte Kacheln) — in Physik umgesetzt (Eintrag in `OFFEN`, Quelle Physik; nachgesehen:
`VERSION = '2.0'` und `fuss()` in Physiks `build-seo.py`, neun `verify_*.js`, `.lp-pillen` in `werkzeuge.html`,
`simulationen.html` und beiden HOWTOs, keine `.lp-zeile` mehr; Physiks `abgleich.py` hier übernommen).
Ein erledigter Eintrag wird künftig gelöscht, nicht als «erledigt» markiert.
Übertrage an geteiltem Werkzeug laufen zusätzlich über die Warteschlange `OFFEN`
in `scripts/abgleich.py`.

## Offen

### 11.10.2026 · Trainer-Rahmen und «Nächster Schritt»

**Wo.** `werkzeuge/trainer.css`, `werkzeuge/trainer.js`, HOWTO-werkzeuge §3 «Trainer-Rahmen».
**Warum.** Die sieben Mathe-Trainer sahen verschieden aus, ihre Karten passten
nicht auf einen Bildschirm (Oberkante 250–480 px, Höhe 470–785 px bei 800 px Fensterhöhe), und die neue Taste
«Nächster Schritt» stand jedes Mal woanders. Jetzt gemeinsam: Karte bis zum unteren Bildschirmrand (Höhe per
`trainer.js`), Kopf mit «Nächster Schritt» oben rechts, Arbeitsfläche, in der sich die Lösung unter der Aufgabe
Schritt für Schritt entwickelt (nur sie scrollt), Bedienleiste unten. Vorbild `werkzeuge/systemtrainer.html`.
**Was.** In Physik nachgezählt (nur gelesen): sechs Werkzeuge in `werkzeuge/` — `einheitentrainer.html` (2588 Zeilen),
`formeln-umstellen.html` (1117), `bewegungsdiagramme.html` (1120), `fall-und-wurf.html` (1509),
`freischneiden.html` (1992), `schaltungen-zusammenfassen.html` (2195); keins hat «Nächster Schritt» oder einen
gemeinsamen Rahmen, Physiks HOWTO-werkzeuge kennt den Rahmen nicht. Übertrag: zuerst HOWTO-werkzeuge §3 angleichen
(Datei ist in beiden Repos gleich gegliedert), dann entscheiden, welche der sechs Trainer sind (Einheitentrainer,
Formeln umstellen sicher; die übrigen eher Rechner/Simulation-nahe) und nur diese umbauen. Leitfarbe Bernstein statt
Blau beachten (`--blau` in `.tr-opt.aktiv`).

### 26.12.2026 · Clip-Abspieler: Klickfragen (`scripts/build-clips.py`)

**Wo.** `scripts/build-clips.py`, in beiden Repos an denselben Zeilen (Ähnlichkeit 99.8 %): 2297–2306 (Wertung der
Klickfrage), 2324 und 2329 (Zahleneingabe). In Mathe **nicht geändert** — geteiltes Werkzeug, zuerst entscheiden.
**Warum.** Befunde aus den Prüfungen von zwanzig Mathe-Leitprogrammen (Dezember 2026, `TODO.md`):
1. *Ziel vor Fallen* (Z. 2297): `if (nah(x, y, F.ziel)) return … 'Getroffen.'` steht vor der Suche nach der nächsten
   Falle (Z. 2305). Ein Tipp auf eine falsche Strecke nahe der gemeinsamen Ecke gilt als richtig — gemessen 9 bis 49 %
   der falschen Strecke (SP 4.1, SP 4.2a). In Mathe mit den Drehbüchern umgangen (keine gemeinsame Ecke, sonst
   Wahlfrage). Vorschlag: liegt der Tipp in Ziel **und** Falle, entscheidet der kleinere Abstand.
2. *Typografisches Minus* (Z. 2329): `parseFloat(i.value.replace(',', '.'))` verwirft «−3» stumm. Vorschlag:
   `i.value.replace(/[−–]/g, '-').replace(',', '.')`; dazu Z. 2324 `inputmode="text"` statt `"decimal"`, sobald ein
   Ziel negativ ist (der Ziffernblock mancher Handys hat kein Minus — nicht am Gerät geprüft).
3. *Trefferfläche am Handy:* Eingebettet im Leitprogramm ist die Bühne bei 390 px 374 px breit; eine Toleranz von
   0.45 Einheiten gibt dort 5 bis 16 px. Der Fragekasten wächst nach einer langen Rückmeldung unten aus der Bühne.
**Was.** Nachgezählt am 26.12.2026 (nur gelesen): Mathe hat 99 Klickfragen, alle mit Fallen, 71 mit `eingabe`, 25 davon
mit negativer Zielkoordinate; grob gezählt liegt in 13 eine Falle näher als die doppelte Toleranz am Ziel (auch in
älteren Leitprogrammen — dort nicht mit Tipps nachgemessen). Physik hat 6 Klickfragen, alle mit Fallen und `eingabe`,
keine mit negativem Ziel und keine mit einer Falle in Zielnähe: Physik ist heute nicht betroffen, erbt die Fehler aber
mit jeder neuen Klickfrage. Wer den Abspieler ändert, tut es in beiden Repos gleich und baut alle Clips neu.

### 26.12.2026 · `scripts/build-lp-pdf.py`: Absturz bei Umlaut in der latexmk-Ausgabe

**Wo.** `scripts/build-lp-pdf.py`, Mathe Z. 22, Physik Z. 26: `subprocess.run(…, capture_output=True, text=True)`.
**Warum.** Gibt latexmk eine Warnung mit einem Umlaut in Latin-1 aus, bricht das Skript mit `UnicodeDecodeError` ab,
obwohl das PDF gebaut ist (aufgefallen beim Leitprogramm SP 2.2b). In Mathe **nicht geändert**.
**Was.** Vorschlag in beiden Repos: `errors="replace"` ergänzen. Die Zeile ist in Physik gleich, nur vier Zeilen tiefer.


### 27.12.2026 · Clip-Abspieler: Fragekasten am Handy und zwei Prüfer-Lücken

**Wo.** `scripts/build-clips.py` (in beiden Repos dieselben Zeilen: 2196 `#frage .fr-text{font-size:38px…}`, 2197
`.fr-knoepfe`, 3035 `fit()` skaliert die Bühne 1920 × 1080 als Ganzes) und `.claude/tools/pruef-fragen.mjs` Z. 61
(in beiden Repos gleich). In Mathe **nicht geändert** — geteiltes Werkzeug.
**Warum.** Befunde aus den Prüfungen der letzten sechs Mathe-Leitprogramme (SP 4.2b, 4.2c, 4.3a–d, `TODO.md`):
1. *Schrift und Knöpfe am Handy:* Im Leitprogramm eingebettet ist die Bühne bei 390 px Fensterbreite 374 × 210 px, der
   Faktor also 1080 : 210 ≈ 5.14. Der Fragetext (38 px) erscheint mit 7.4 px, die Antwortknöpfe sind 13 px hoch
   (gemessen mit `getBoundingClientRect`, Chromium mit Touch-Emulation, kein echtes Gerät). Vorschlag: unter einer
   Bühnenbreite von rund 600 px den Fragekasten ausserhalb der skalierten Bühne unter dem Bild setzen.
2. *Fragekasten wächst aus der Bühne:* Nach einer falschen Antwort mit langer Rückmeldung ragt der Kasten unten hinaus.
   `pruef-clip.mjs` und `pruef-fragen.mjs` sehen das nicht. In Mathe je Leitprogramm mit einem eigenen Prüfer gemessen
   (`scripts/lp/<name>/kasten.mjs` bzw. `pruef-kasten.mjs`: jede Antwort jeder Frage bei 1600 und 390 px) und die Texte
   gekürzt. Vorschlag: die Messung nach `pruef-fragen.mjs` übernehmen.
3. *Rest der Vorszene:* Eine Frage, die bei 0.3 s einsetzt, zeigt die Auflösung der vorigen Szene noch mit 1–2 %
   Deckkraft (gemessen, nicht sichtbar). Kein Handlungsbedarf, nur als Grenze notiert: früher als 0.3 s nicht.
4. *`pruef-fragen.mjs` Z. 61* findet die Frage über die ersten 20 Zeichen ihres Texts; zwei Fragen eines Clips mit
   gleichem Anfang werden verwechselt. Vorschlag: über den Index der Szene suchen.
**Was.** Nachgezählt am 27.12.2026 (nur gelesen): Mathe hat 222 Clips mit zusammen 1102 Fragen, Physik 114 Clips mit
337 Fragen. Punkt 1 trifft jede davon, sobald der Clip in einem Leitprogramm eingebettet am Handy läuft (Physik hat
21 Leitprogramme). Punkt 4 trifft heute in Mathe einen Clip, in Physik keinen. Wer den Abspieler ändert, tut es in
beiden Repos gleich und baut alle Clips neu.
