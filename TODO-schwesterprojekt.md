# TODO — Übertrag ins Schwesterprojekt (TALS Physik)

Hier sammeln sich Änderungen aus TALS-Mathe, die auch in TALS-Physik gehören
(gemeinsame CSS-Muster, didaktische Module, Nav-Logik, geteilte JS-Helfer).
Claude Code editiert NIE über Repos hinweg — Einträge werden hier vermerkt und
später in einer Physik-Session von Hand portiert.

Format pro Eintrag: Datum · was · wo (Datei/Selektor) · warum.
Als Listenpunkt `- **Datum · Titel**` unter «## Offen»: Nur diese Form meldet Physiks Pre-Flight (`check_todo_schwester`), eine
`###`-Überschrift übersieht er.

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
**Abgeräumt am 28.12.2026:** die Einträge «`build-lp-pdf.py`: Absturz bei Umlaut» (26.12.2026) und «Regel «abgleichen»»
(28.12.2026), der Trainer-Rahmen (11.10.2026) auf den offenen Entscheid gekürzt — in Physik umgesetzt (`791431d`; nachgesehen:
`errors="replace"` in Z. 26, Abschnitt ««Abgleichen» heisst …» in Physiks `CLAUDE.md`; Physiks `abgleich.py` hier übernommen).
**Abgeräumt am 28.12.2026 (zweiter Durchgang):** die zwei Einträge zum Clip-Abspieler (Klickfragen, 26.12.2026;
Fragekasten am Handy, 27.12.2026) — in Physik umgesetzt (`4c03211`; nachgesehen: `FRAGEN_JS` und `pruef-fragen.mjs`
gleich, 114 Clips neu gebaut; Physiks `abgleich.py` hier übernommen).
**Abgeglichen am 28.12.2026 (dritter Durchgang):** Kompetenzmatrix ohne Etiketten, Prüfaufgaben nicht im Suchindex — in Physik
umgesetzt (`1d9c2b0`; nachgesehen: Einleitung gleichlautend, `km-mehr`/`km-stand` in `SKIP_CLASSES`; Warteschlange beidseits leer).
**Abgeräumt am 28.12.2026 (vierter Durchgang):** der Trainer-Rahmen (11.10.2026) — entschieden: `einheitentrainer.html` und
`formeln-umstellen.html` bleiben in Physik auf ihrem eigenen Skript (`1a00b0b`; nachgesehen: `werkzeuge/CLAUDE.md` in Physik).

**Abgeglichen am 30.12.2026:** Lernpfade — Marke «oHm» und Satz zum Niveau aus Physik übernommen. Danach auch Filter,
Ordnung und Aufgabenblatt. In der Warteschlange `OFFEN` stehen das Feld `lernpfad` der Kompetenzmatrix,
die Leiste in einer Zeile und die Anleitung (Quelle Mathe).

**Abgeglichen am 31.12.2026:** der Eintrag zu den Lernpfaden (Übersicht, Liste, Karopapier) — in Physik umgesetzt (`cb91fe7`; nachgesehen:
`uebersicht()`, `--nur` und `karo` in Physiks `build-lernpfade.py`; Physiks `abgleich.py` hier übernommen). Neu in `OFFEN`: Namen wie im
Lehrplan, `steht_da()`.

**Abgeglichen am 31.12.2026 (zweiter Durchgang):** Namen wie im Lehrplan — in Physik umgesetzt (`055d1bd`; nachgesehen: alle zehn
Titel, 4.1 und 4.4 in `kompetenzen_lg4.py`). `steht_da()` gestrichen: In Physik ist kein Resultat eine Figur. Aus Physik übernommen: Der
Prüfer misst, ob Figuren auf dem Aufgabenblatt in die Satzbreite passen (`3c295ab`; hier alle 15 ohne Befund). Nicht übernommen: Lösungsplatz,
der am Seitenende abbricht; in Mathe entstehen keine leeren Seiten. Neu in `OFFEN`: horizontal und vertikal.

**Abgeglichen am 31.12.2026 (dritter Durchgang):** am geteilten Werkzeug nichts Neues. Physik hat die Aufgaben der Themenseiten und die
Prüfaufgaben der Matrix nachgerechnet (`c990fb3`); die Vorlage dazu ist in `TODO-lernpfade.md` §4 vermerkt.

**Abgeglichen am 31.12.2026 (vierter Durchgang, nach den Lernpfaden des Grundlagenfachs):** aus Physik nichts Neues (dort seither nur
`481e402`, ein Inhalt zu 0.5). `build-lernpfade.py` steht neu unter `FACH`, weil die beiden Erzeuger verschieden gliedern; Aussehen, Leiste und Druck
weiterhin per `OFFEN`. «Horizontal und vertikal» wartet noch in Physik.

**Abgeglichen am 01.01.2027:** «Horizontal und vertikal» gestrichen, der Auftraggeber hat für Physik entschieden: Dort bleiben beide Wortpaare.
Aus Physik übernommen: Stern am Merkkasten der Druckseiten (`downloads/print.css`, `.merksatz`).

## Offen

Auch in `OFFEN` in `scripts/abgleich.py`.

- **01.01.2027 · Menü «Über», Reihenfolge der Lernformen, Tab-Zeichen, Home-Knopf** (Entscheide des Auftraggebers)
  - In Mathe umgesetzt; Stellen in Physik mit Zeilen im Eintrag in `OFFEN`, Auftrag `/home/paps/TODO-orientierung.md`, Regeln STYLEGUIDE §5.3.2.
  - In Physik nachgezählt (nur gelesen): siehe Auftrag; `heim.css` ist fachfrei und kann ganz übernommen werden.
- **01.01.2027 · Clip-Abspieler und Ton-Werkzeuge: Play bei offener Frage, Tastatur, Fingerbreite, Listen, neuer Text**
  - **Was und warum**
    - `scripts/build-clips.py`, Abspieler: Play und Leertaste liessen den Clip an der offenen Frage vorbeilaufen, sie schloss
      nach 1 s unbeantwortet. Jetzt hält er und hebt den Kasten hervor; Spulen schliesst die Frage und läuft weiter.
    - Klickfragen mit der Tastatur: Fadenkreuz (Pfeile, Umschalt feiner, Enter); Lage und Rückmeldung für Bildschirmleser
      (`#fr-sag`); nach einer richtigen Antwort «Weiter» statt 1.3 s bei Tastatur oder «Bewegung reduzieren».
    - Unsichtbare Ebenen tragen `aria-hidden` (in allen Clips, Bild pixelgleich).
    - Handy: nach der Antwort ohne Kopfzeile und mit flachen Knöpfen (18 statt 117 von 338 Zuständen rollen);
      Tipps zählen bis 12 px neben dem Ziel; `<meta name="viewport">` für den Clip im eigenen Tab.
    - Bauer: Begleiter an festen Geraden und Parabeln werden gezeichnet statt still verworfen; Klickziel als Winkelfeld
      `{"scheitel", "von", "bis", "radius"}`; `liste` im Layout `zentriert` als Block in der Mitte.
    - `scripts/build-clip-ton.py`, `scripts/build-clip-fragen-ton.py`: `clips/ton/texte.json` hält fest, was gesprochen ist;
      `--szenen neu`, `--fragen neu`, `--pruefen`, `--merken`; Hinweis bei mehr als 4 s Stille am Szenenende.
    - `.claude/tools/pruef-clip.mjs`: eine Ablösung am selben Ort (bis 0.5 s) gilt nicht mehr als Überlappung.
      `.claude/tools/pruef-fragen.mjs`: Fälle P und T, Winkelfeld, gesperrte Knöpfe ohne Mindesthöhe.
  - **In Physik nachgezählt (01.01.2027, nur gelesen)**
    - 347 Clips, 346 vertont, 114 mit Fragen (331 Wahlfragen, 6 Klickfragen, alle 6 mit `eingabe`).
    - `build-clips.py` weicht vom Stand vor dieser Änderung nur in den bekannten vier Stellen ab (zwei Projektwerte, zweimal
      der Name, das Feld `werkzeug`): Datei übernehmen, diese Stellen behalten, alle 347 Clips neu bauen.
    - `build-clip-ton.py` und `pruef-fragen.mjs` sind byte-gleich mit Mathes altem Stand: ganze Datei übernehmen.
      `build-clip-fragen-ton.py` weicht in 7 Zeilen ab, `pruef-clip.mjs` in 18: nur die neuen Stellen einsetzen.
    - 1 Liste im Layout `zentriert` ohne `x`: `p6-2-anim-multimeter-bedienen`, Szene 6. Nach dem Bau ansehen.
    - Kein Läufer an einer festen Geraden oder Parabel, kein Winkelfeld nötig. `pruef-umformer.mjs` gibt es dort nicht.
  - **Ablauf drüben:** zuerst prüfen, ob jeder heutige Text dem gesprochenen entspricht (je Tondatei den letzten Commit suchen und
    das Drehbuch von damals mit dem heutigen vergleichen; in Mathe 866 Clips und 3479 Fragetöne ohne Abweichung), dann
    `python3 scripts/build-clip-ton.py --merken` und mit `--pruefen` nachsehen. HOWTO-clips nachführen.
- **01.01.2027 · Sperrlisten der Leitprogramme nach Änderungen an Themenseiten**
  - Nach der Prüfung der Themenseiten konnten hier Übungen in zehn Leitprogrammen feste Aufgaben der neuen Themenseiten würfeln, und drei
    Aufgaben standen wörtlich in einem Gesamttest. Hat Physik Themenseiten geändert, die Sperrlisten-Prüfer der Leitprogramme laufen lassen.
- **01.01.2027 · Leitprogramme: «Gemischt üben» vor dem Gesamttest**
  - `leitprogramme/gemischt.js` zeigt alle Zufallsübungen eines Leitprogramms durcheinander, eine auf einmal; Misslungenes kommt am Schluss nochmals,
    danach die Auswertung je Kapitel mit Verweis. Die Datei ist fachfrei: übernehmen und als erste Zeile in `<section class="kap" id="gesamttest">`
    `<div id="gemischt"></div><script src="gemischt.js"></script>` setzen (vor dem Grundskript der Seite), auch in den Bauskripten.
  - In Physik nachgezählt (nur gelesen): 10 von 21 Seiten haben `.uebung`, zusammen 168; alle 10 mit `section.kap`, `#gesamttest` und denselben
    Klassen. Danach jede Seite im Browser durchspielen (1280 und 360 px).
- **01.01.2027 · `style.css`: Druck**
  - Wer mitten aus einer Seite druckt, hat die klebende Kopfleiste (`#nav-root`) über dem Text; Formeln druckt Chrome fett, weil MathJax einen
    Rand der Breite 0 setzt. Der Block `@media print` am Ende von `style.css` behebt beides. Physiks `style.css` hat dieselbe klebende Leiste und keinen Druckblock.
