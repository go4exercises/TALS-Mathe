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

**Stand 28.12.2026 (nachgesehen, nur gelesen): grösstenteils erledigt.** Physik hat seit dem 26.12.2026 einen eigenen
Rahmen (`werkzeuge/trainer-rahmen.js`/`.css`, HOWTO-werkzeuge Z. 97 ff.) mit neun Trainern darauf. Offen ist nur, ob
`einheitentrainer.html` und `formeln-umstellen.html` darauf umziehen; das entscheidet Physik. Der Text unten ist der
Stand vom 11.10.2026.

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
Klickfrage), 2324 und 2329 (Zahleneingabe). In Mathe **behoben am 28.12.2026**, Einzelheiten am Schluss des Eintrags.
**Warum.** Befunde aus den Prüfungen von zwanzig Mathe-Leitprogrammen (Dezember 2026, `TODO.md`):
1. *Ziel vor Fallen* (Z. 2297): `if (nah(x, y, F.ziel)) return … 'Getroffen.'` steht vor der Suche nach der nächsten
   Falle (Z. 2305). Ein Tipp auf eine falsche Strecke nahe der gemeinsamen Ecke gilt als richtig — gemessen 9 bis 49 %
   der falschen Strecke (SP 4.1, SP 4.2a). In Mathe mit den Drehbüchern umgangen (keine gemeinsame Ecke, sonst
   Wahlfrage). Vorschlag: liegt der Tipp in Ziel **und** Falle, entscheidet der kleinere Abstand.
2. *Typografisches Minus* (Z. 2329): `parseFloat(i.value.replace(',', '.'))` verwirft «−3» stumm. Vorschlag:
   `i.value.replace(/[−–]/g, '-').replace(',', '.')`; dazu Z. 2324 `inputmode="text"` statt `"decimal"`, sobald ein
   Ziel negativ ist (der Ziffernblock mancher Handys hat kein Minus — nicht am Gerät geprüft).
3. *Trefferfläche am Handy:* Eingebettet im Leitprogramm ist die Bühne bei 390 px 374 px breit; eine Toleranz von
   0.45 Einheiten gibt dort 5 bis 16 px. (Der Fragekasten, der aus der Bühne wuchs: in Mathe behoben am 28.12.2026,
   siehe den Eintrag vom 27.12.)
**Was.** Nachgezählt am 26.12.2026 (nur gelesen): Mathe hat 99 Klickfragen, alle mit Fallen, 71 mit `eingabe`, 25 davon
mit negativer Zielkoordinate; grob gezählt liegt in 13 eine Falle näher als die doppelte Toleranz am Ziel (auch in
älteren Leitprogrammen — dort nicht mit Tipps nachgemessen). Physik hat 6 Klickfragen, alle mit Fallen und `eingabe`,
keine mit negativem Ziel und keine mit einer Falle in Zielnähe: Physik ist heute nicht betroffen, erbt die Fehler aber
mit jeder neuen Klickfrage. Wer den Abspieler ändert, tut es in beiden Repos gleich und baut alle Clips neu.
**In Mathe umgesetzt am 28.12.2026 (Punkte 1 und 2), alles in `FRAGEN_JS`** — kommt mit, wenn Physik den ganzen Block
übernimmt (Eintrag vom 27.12.2026):
- `pruefePunkt()`: Die nächste Falle wird zuerst gesucht; liegt sie näher als das Ziel, gilt die Falle. Durchgerechnet
  für alle 109 Klickfragen: 13 berührt, kein Punkt eines Ziels geht verloren. Tipps bei 8 % der falschen Strecke (g5.2a, g5.2d)
  hiessen vorher «Getroffen», jetzt kommt die Rückmeldung der Falle.
- Zahleneingabe: «−», «–» und Leerzeichen werden angenommen (vorher 0 von 27 negativen Zielen, jetzt 27 von 27).
  `inputmode="text"`, wenn die **Achse** ins Negative reicht — nicht nach dem Ziel, sonst verriete die Tastatur das
  Vorzeichen. Nicht am Gerät geprüft.
- `pruef-fragen.mjs` (Fall K, K2): Ein Tipp auf Ziel oder Falle muss genau deren Rückmeldung bringen; die Zahlfelder
  füllt er mit «−».
- Physik ist bei den sechs Klickfragen von Punkt 1 nicht betroffen: Keine Falle liegt in Zielnähe (Koordinaten nachgesehen).

### 26.12.2026 · `scripts/build-lp-pdf.py`: Absturz bei Umlaut in der latexmk-Ausgabe

**Wo.** `scripts/build-lp-pdf.py`, Mathe Z. 22, Physik Z. 26: `subprocess.run(…, capture_output=True, text=True)`.
**Warum.** Gibt latexmk eine Warnung mit einem Umlaut in Latin-1 aus, bricht das Skript mit `UnicodeDecodeError` ab,
obwohl das PDF gebaut ist (aufgefallen beim Leitprogramm SP 2.2b). In Mathe **behoben am 28.12.2026**.
**Was.** In Physik `errors="replace"` in dieser Zeile ergänzen (nicht die Datei kopieren, sie ist dort weiter). Die Zeile ist in Physik gleich, nur vier Zeilen tiefer.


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

**In Mathe umgesetzt am 27.12.2026 (Punkte 1, 2 und 4; Punkt 3 bleibt eine notierte Grenze).** Physik übernimmt beides
unverändert: Vor der Änderung waren `FRAGEN_JS` in beiden Repos Zeichen für Zeichen gleich und `pruef-fragen.mjs` bis
auf drei Zeilen (Mathe tippt bei einer Strecke als Ziel ihre Mitte an — Physiks Abspieler kann Strecken schon, nur der
Prüfer nicht). Am einfachsten: **den Block `FRAGEN_JS` samt Kommentar davor (Mathe `scripts/build-clips.py` Z. 2182–2438)
und die ganze Datei `.claude/tools/pruef-fragen.mjs` aus Mathe übernehmen**, dann alle Clips neu bauen. Die übrige
`build-clips.py` (auch `fit()` und die Vorlage) ist unberührt. Im Einzelnen, Zeilen nach dem Stand in Mathe:

*`scripts/build-clips.py`, alles in `FRAGEN_JS` (+52 Zeilen):*
- Z. 2187–2195: Kommentar «Schmale Buehne».
- Z. 2218–2236 (CSS, nach `.fr-tippbar…`): `#frage .fr-bild{display:none}` und die Regeln `#frage.fr-schmal …`:
  Kasten `left:0;right:0;bottom:0;top:auto;width:auto;max-height:100%;overflow-y:auto;z-index:100` (über `#ui`,
  z-index 99), deckend weiss, Schrift ausdrücklich gesetzt (er erbt nicht mehr von `#stage`); `.fr-kopf` 12 px,
  `.fr-text` 16 px, Knöpfe 16 px mit `min-height:44px`, `.fr-rueck` 15 px, Eingabefelder 16 px/44 px, `.fr-bild`
  rechts fliessend mit `min-height:40px`; `.fr-klein` blendet alles ausser Kopfzeile und Knopf aus (58 px hoch).
  Die alten Regeln (Z. 2203–2217, darunter `.fr-text{font-size:38px}` und `.fr-knoepfe`) sind **nicht** geändert.
- Z. 2239–2253 (nach `stage.appendChild(box)`): `SCHMAL = 600`; Knopf `bild` («Bild zeigen»/«Frage zeigen»);
  `klein(an)` klappt zusammen; `lage()` hängt den Kasten je nach `#wrap.clientWidth < SCHMAL` in `<body>` oder in
  `#stage` und setzt `fr-schmal`; aufgerufen bei `resize`, `fullscreenchange`, beim Laden und in `zeigen()`.
- `schliessen()` Z. 2272: `delete box.dataset.frage`.
- `antwort()` Z. 2285–2291, 2298: `klein(false)`; `rollen()` setzt schmal `box.scrollTop` auf die Rückmeldung (nach
  dem Anhängen von «Weiter» nochmals); `w.focus({ preventScroll: schmal })` statt `w.focus()`.
- `zeigen()` Z. 2302: `box.dataset.frage = i` (Index der offenen Frage, für den Prüfer); Z. 2305: Knopf einsetzen,
  aufklappen, `lage()`, `scrollTop = 0`; Z. 2373: Hinweis der Klickfrage schmal «Tipp ins Bild: zuerst «Bild
  zeigen».», sonst wie bisher «Tipp ins Bild rechts.».
- Ab 600 px Bühnenbreite ändert sich nichts: Der Knopf steht mit `display:none` im Kasten. Nachgewiesen mit 240
  Bildschirmfotos bei 1600 px (12 Clips, jede Frage gestellt und nach jeder Antwort), vorher/nachher bytegleich.
  Clips ohne `fragen` bleiben Byte für Byte gleich (Mathe: 222 von 866 Clipdateien geändert, kein Ton, kein
  Sprechertext, `clips.json` gleich).
- Messwerte eingebettet bei 390 px (Chromium mit Touch-Emulation, Rahmen 374 × 279 px, Bühne 374 × 210 px): Fragetext
  7.4 → 16 px, Knopfschrift 6.2 → 16 px, Knopfhöhe 13.2 → 44 px, Rückmeldung 6.2 → 15 px.
- **Nicht** angefasst: die einbettende Seite. Der Rahmen wächst nicht mit; der Kasten liegt über Bedienleiste und
  unterem Bildteil und rollt in sich, wenn er höher wird als der Clip. Mitwachsen liesse sich an einer Stelle
  (`.cb-rahmen` in `style.css`, Physik Z. 1402, dazu `clipRahmen` in `physiklib.js` Z. 542 bzw. `mathlib.js`), wäre
  aber eine zweite Änderung in beiden Repos und träfe jeden Clip, auch die ohne Fragen. Nicht gemacht, nur notiert.

*`.claude/tools/pruef-fragen.mjs` (138 → 294 Zeilen):*
- Punkt 4, Z. 70–75 (`antworte`): Die offene Frage ist `FRAGEN[+box.dataset.frage]`; trägt ein alter Clip den Index
  nicht, entscheidet die Zeit (nächstes `F.t` zur Anzeige `#tt`). Kein Vergleich von Textanfängen mehr.
- Punkt 2, Z. 97–228: neue Fälle **K** (Fenster 1600 × 960) und **K2** (374 × 270, so gross ist der Clip im
  Leitprogramm am Handy), Funktion `kasten(vw, vh)`: je Frage «gestellt», jede Antwort (Wahlfrage) bzw. Ziel, jede
  Falle, daneben (Klickfrage, echte Maus; liegt die Stelle unter dem Kasten oder ausserhalb des Bildes, über die
  Zahlfelder; beim Ziel ist das ein Befund). K: Kasten ganz in
  der Bühne (Bühnenmass), Bühne nicht gerollt, kein Knopf läuft über. K2: Kasten in `<body>` mit `fr-schmal`, ganz
  im Fenster, nichts seitlich über, Schrift ≥ 14 px, Knöpfe und Felder ≥ 40 px hoch, Rückmeldung sichtbar, «Weiter»
  ohne Rollen erreichbar (ausser die Rückmeldung allein füllt den Clip), «Bild zeigen» gibt die ganze Bühne frei.
  Eine Seite je Breite; jeder Zustand beginnt mit R und einem Sprung 0.4 s vor die Frage.
- Z. 34 Schalter `--kasten` (nur K und K2, rund 35 s je Clip); Z. 285–290 Ausgabe: je Befund eine Zeile, höchstens 12.
- Gegenprobe: An einem noch nicht neu gebauten Clip meldet K2 «Kasten steht in der skalierten Bühne», «nur 7.4 px
  gross», «nur 13 px hoch». **In Physik wird K2 darum bei jedem Clip rot sein, bis die Clips neu gebaut sind.**
- **K findet Altlasten** — in Mathe in 79 von 222 Clips (alle 222 gemessen, K2 in allen grün): in 77 ragt der Kasten
  nach einer langen Rückmeldung bei 1600 px unten aus der Bühne (bis 234 px, ein Drittel der Fälle höchstens 10 px),
  in 2 liegt das Ziel einer Klickfrage unter dem Kasten (`g1-2-lp-kontrolle-vorzeichen` Frage 3 ohne Zahlfelder, also
  am grossen Bildschirm nicht richtig zu beantworten; `s3-5-lp-kontrolle-parameter` Frage 4). Das war vorher schon so
  und betrifft die älteren Leitprogramme; in Mathe **behoben am
  28.12.2026**, siehe Nachtrag unten. In Physik ist dasselbe zu erwarten.
- Die eigenen Prüfer einzelner Leitprogramme (Mathe: `scripts/lp/<name>/kasten.mjs`) massen bei 390 px die
  Lage in der Bühne und passten dort nicht mehr; K und K2 ersetzen sie, in Mathe sind sie seit 28.12.2026 gelöscht.

**Nachtrag 28.12.2026 — der Kasten in der breiten Bühne.** Ebenfalls in `FRAGEN_JS`; mit dem ganzen Block (von
`# Abspieler-Zusatz fuer "fragen"` bis zum schliessenden `'''`, heute Z. 2182–2484) kommt es mit. Die Zeilennummern
oben gelten für den Stand vom 27.12.
- `platz()`: misst beim Stellen der Frage den höchsten Zustand (jede Rückmeldung samt «Weiter»), strafft bei Platznot
  die Abstände (`fr-eng`) und setzt `style.top` höher (24 px Rand). Kein Drehbuch und kein Ton ändert sich dafür.
- Neues Feld `"kasten": "oben"` je Frage (`fr-oben`, 1700 px breit ab 100 px) für Figuren in Bühnenbreite; der Hinweis
  heisst dort «Tipp ins Bild unten.». Physik hat das Feld noch nirgends (348 Drehbücher durchsucht). Nach dem Neubau
  dort `pruef-fragen --kasten` laufen lassen und Klickfragen mit breiter Figur ansehen: Der Prüfer meldet nur ein
  verdecktes *Ziel*, nicht eine verdeckte Figur.
- In Mathe: 144 Fragen in 77 Clips ragten hinaus, 14 Fragen in 9 Clips verdeckten eine Figur; danach alle 222 Clips
  in K und K2 grün, 925 der 1102 Fragen mit unveränderten Kastenmassen.

*Doku in Mathe nachgeführt:* HOWTO-clips («Fragen im Clip»: schmale Bühne; Schritt 4: `pruef-fragen` mit K/K2),
STYLEGUIDE §6.4 (ein Punkt), HOWTO-leitprogramme (zwei Stolpersteine berichtigt) — in Physik sinngemäss.

### 28.12.2026 · Regel «abgleichen» schliesst die MD-Dateien ein

**Wo.** `CLAUDE.md`, am Ende des Abschnitts «Schwesterprojekt», Mathe: ««Abgleichen» heisst: zuerst die MD-Dateien».
**Warum.** `scripts/abgleich.py` vergleicht nur geteilten Code und lässt die MD-Dateien bewusst aus (Klasse FACH). Wer
nur «abgleichen» schreibt, erwartet aber, dass die Anleitungen stimmen (Rückfrage des Auftraggebers, 28.12.2026). In
Mathe fand die erste Durchsicht nach der Regel elf veraltete Stellen.
**Was.** Den Abschnitt sinngemäss in Physiks `CLAUDE.md` übernehmen. Anders ist dort: Physik führt keine
`TODO-schwesterprojekt.md`; Schritt 2 heisst dort, den Abschnitt «## Offen» in Mathes Datei von Hand zu lesen, weil
Physiks `check_todo_schwester` nur Einträge der Form `- **…**` erkennt (steht in Physiks `CLAUDE.md` als Grenze). Am besten
den Check gleich auf `### Datum · Titel` umstellen.
