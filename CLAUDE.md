# CLAUDE.md — TALS Mathe

Statisches HTML/CSS/JS-Lehrmittel für die BM (RLP-BM 2030), gehostet via GitHub Pages.
Schwester-Projekt zu TALS Physik.

**Autoritative Detail-Konventionen stehen in `STYLEGUIDE.md` (im Repo). Diese Datei ist
die Kurzfassung + der verbindliche Pre-Flight. Bei Widerspruch gilt STYLEGUIDE.md.**

## Sprache & Notation (nicht verhandelbar)

- Schweizer Hochdeutsch. **Kein ß** — immer „dass", „muss", „Schluss".
- **Dezimaltrennzeichen ist der Punkt, nie das Komma** — überall: LaTeX (`9.81`, nicht
  `9{,}81`), Aufgabentexte, Live-Anzeigen, JS-Code.
- MathJax-Delimiter: `\(…\)` inline, `\[…\]` abgesetzt. Niemals `$…$`.
- **Horizontal und vertikal**, nicht waagrecht und senkrecht; «senkrecht» heisst nur «im rechten Winkel zu» (STYLEGUIDE §2.5).
- **Leere Menge als `\{\,\}`**, nie `\emptyset` oder `∅` (STYLEGUIDE §2.11).
- Alles Mathematische in LaTeX/MathJax.

## Bereichs- & Farbsystem (STYLEGUIDE §5)

- **Bereichsfarben:** Grundlagenfach = **Blau** (`--blau`, `--blau-hell`),
  Schwerpunktfach = **Violett** (`--lila`, `--lila-hell`). Das ist die Mathe-Identität
  (Physik dagegen Bernstein/Amber).
- **Didaktische Farben — kapitelübergreifend IMMER dieselbe Bedeutung:**
  Blau = Definition/Theorie (`block-def`, 📘) · Grün = Beispiel/Lösung · Orange =
  Aufgabe/Übung (`block-aufg`) · Rot = Fehler/Achtung · Lila = Beweis/Herleitung ·
  Blau-Variante = Merksatz/Schlussfazit (`block-merksatz`, ⭐). Farben nie umdeuten.

## Projektstruktur

- `grundlagen/` — Grundlagenfach: `g1-*` … `g5-*` (24 Seiten, inkl. Sub-Splits `g2-2a/b`, `g5-2a–d` und der
  Modellier-Seite `g2-modellieren` mit nav-Kürzel `g2-M` / `2.M`).
- `schwerpunkt/` — Schwerpunktfach: `s1-*` … `s4-*` (23 Seiten, inkl. Sub-Splits `s2-2a–c`,
  `s3-2a/b`, `s3-4a/b`, `s4-2a–c`, `s4-3a–d` und Ergänzungen `s3-6`, `s4-3d`). Alle Teilgebiete
  sind ausgebaut — es gibt keine Stubs mehr.
- `mathlib.js` — Canvas-Bibliothek + globale Helfer (`toggleL` u.a.).
- `minicheck.js` (Mini-Check-Akkordeon), `anim-hinweise.js` (👁/💡-Rollover, Pflicht bei
  interaktiven Animationen), `nav.js` (`buildNav`), `style.css`.
- `formelsammlung.html`, `glossar.html`, `kompetenzen.html`, `clips.html`, `leitprogramme.html`,
  `simulationen.html`, `werkzeuge.html`, `praesentationen.html`, `lernpfade.html` — neun Nachschlag-Seiten im Repo-Root.
- `simulationen/` und `werkzeuge/` — eigene Seiten neben den Themenseiten, seit 10.10.2026
  streng getrennt: **Simulation** = ein Modell beobachten und seine Grössen verändern,
  **Werkzeug** = eigene Aufgaben oder Daten eingeben bzw. üben (Trainer, Rechner). Je eine
  Übersicht (`simulationen.html`, `werkzeuge.html`), verlinkt aus dem Abschnitt der
  Themenseite, zu dem sie gehören (Baustein `🛠 Werkzeug:` / `🧪 Simulation:` in
  `.block-tipp`) — **nicht** am Seitenanfang und **nicht** auf den Kacheln von
  `index.html`. Jede Kachel der drei Übersichten (auch `praesentationen.html`) trägt seit 26.12.2026 ein Vorschaubild
  `<ordner>/bilder/<name>.jpg` (480 × 270) aus `.claude/tools/build-sim-bilder.mjs`; fehlt eines, meldet der Pre-Flight einen Fehler. Anleitung: `HOWTO-simulationen.md`, `HOWTO-werkzeuge.md`; der Pre-Flight
  prüft mit `check_sim_wz`. **Extern gebaute Datei übernehmen** (eigenes Aussehen, sonst Site-Regeln, neues Tab):
  `HOWTO-werkzeuge.md` §9, gilt auch für Simulationen; der ganze Ablauf mit Prüfung als Skill `/einbau ../<Datei>.html`
  (auch für Präsentationen). Alte Adressen leitet `404.html` weiter (Tabelle `WEITERLEITUNGEN`).
- `praesentationen/` — seit 23.11.2026 dritte Rubrik neben Simulationen und Werkzeugen: **Foliensätze für den
  Unterricht am Beamer** (16:9, am Handy nicht lesbar), extern oder im Repo gebaut (18, davon 14 zum Schwerpunktfach), mit eigenem Aussehen, ohne `style.css` und
  `nav.js`; jeder Link darauf öffnet ein neues Fenster. Übersicht `praesentationen.html`, Baustein `📽 Präsentation:`.
  Alle Formeln in MathJax, auch die im Skript erzeugten (`mjHTML`). Selbsttest `scripts/verify_praesentationen.js`
  für alle (Laufzeit, Formelsatz jedes Zustands), ein eigener für jede Präsentation, die rechnet. Anleitung:
  `HOWTO-praesentationen.md`, einzelne Präsentationen in `praesentationen/CLAUDE.md`.
- `kompetenzen.html` — **Kompetenzmatrix** (seit 28.12.2026, alle 97 Kompetenzen: 48 im Grundlagenfach, 49 im Schwerpunktfach, davon 10
  TALS-Ergänzung; Menü «Nachschlagen», Knopf neben dem Titel der Startseite). Zwei Teile: `#glf` (blau) und `#spf` (violett); `#tg-g3-2`
  zeigt ein Teilgebiet (Verweis «Meinen Stand einschätzen» auf Themenseite und im Leitprogramm), `#k-g3-2-1` eine Kompetenz. Je Kompetenz
  Lernen, Üben (Lernpfad), Automatisieren, Verknüpfen, drei Stufen mit Prüfaufgabe und die Selbsteinschätzung (`localStorage`,
  `tals-mathe-kompetenzen-v1`, Schlüssel nie umbenennen). **Generiert** zwischen den MATRIX- und AUSWAHL-Marken: gepflegt werden
  `scripts/kompetenzen_g1.py` bis `_g5.py` und `_s1.py` bis `_s4b.py` (Regeln in `kompetenzen_daten.py`, Bilder mit `kompetenzen_bild.py`), gebaut
  mit `python3 scripts/build-kompetenzen.py` (`--nur g4 VORSCHAU.html` prüft eine Datei für sich); der Pre-Flight prüft `--check`. Der Wortlaut kommt aus
  `.rlp-kompetenzen` der Themenseite. **Verstehen, Anwenden, Übertragen sind unsere Einteilung, nicht die des Lehrplans**: nie «Ziel des
  Lehrplans» oder «weiterführend» (Auftraggeber, 28.12.2026); braucht Stufe 3 eine weitere Kompetenz, nennt sie das Feld `verbindet`.
- `lernpfade/` — seit 30.12.2026, 33 Seiten: alle Teilgebiete des Grundlagenfachs (18) und des Schwerpunktfachs (15), Vorlage ist `logarithmen.html` (SP 1.3). **Anleitung `HOWTO-lernpfade.md`, was offen ist: `TODO-lernpfade.md`.** Übungsaufgaben je Kompetenz in vier Stufen (Kern, Vertiefung,
  Zusatz, Anwendung), Resultat und Lösungsweg getrennt aufklappbar, Zuordnen und Richtig/Falsch anklickbar. Kern = Niveau der
  Schwerpunkt-Kurzserien, auch verknüpfende Aufgaben; Vertiefung geht darüber hinaus; beides sollen alle sicher können.
  Marke «oHm» nur, wo der Lehrplan «auch ohne Hilfsmittel» verlangt. Über den Aufgaben in einer Zeile: Auswahllisten für
  Niveau und Ordnung, Knopf «Aufgabenblatt drucken». Geordnet wird nach Kompetenz oder Teilkapitel (= Themen der Präsentation, aus dem
  Feld `lernen`; Anwendungen bleiben am Schluss), gedruckt die gewählte Ansicht ohne Lösungen, jede Aufgabe am Stück, danach Platz aus `platz()`. «Nachlesen» führt zur Präsentation
  (dazu Themenseite), im Grundlagenfach ohne Präsentation zum Abschnitt der Themenseite, **nie zum Leitprogramm** (Konkurrenzangebot, Auftraggeber 30.12.2026). **Generiert**: gepflegt wird je Lernpfad `scripts/lernpfad_<kürzel>.py` (Felder im Kopf von `lernpfad_s1_3.py`), die Liste der fertigen in
  `scripts/lernpfade_liste.py` (daraus auch die Übersicht `lernpfade.html`), Bilder aus `scripts/lernpfad_bild.py` und `lernpfad_raum.py` (Körper, Netze); gebaut mit `python3 scripts/build-lernpfade.py`, nachgerechnet mit `scripts/verify_lernpfade.py` (beide im Pre-Flight), im Browser durchgespielt mit `.claude/tools/pruef-lernpfad.mjs`. **Massstab für jede Aufgabe: Buchkapitel und Abschlussprüfungen** (Auftraggeber, 30.12.2026). **Titel = Name des Teilgebiets im RLP**, Nummer davor, bei Ergänzungen wie auf der Themenseite, nie eigene Namen (Auftraggeber, 31.12.2026); gilt auch für die Kompetenzmatrix und `tg=` in `build-seo.py`. Nie Zahlen
  oder Wortlaut aus Lehrbüchern. In der Kompetenzmatrix steht der Link im Feld `lernpfad`.
- `kurzserien/` — seit 07.12.2026: 40 gemischte Serien mit Zeitlimit und zwei Übersichten, verlinkt aus
  `werkzeuge.html`, eigenes Aussehen; Einzelheiten am Ende von `werkzeuge/CLAUDE.md`. Nie «Prüfung» nennen.
- **Einzelne Simulationen und Werkzeuge** (Zweck, Themen, Vorwahl, Besonderheiten) stehen in
  `simulationen/CLAUDE.md` und `werkzeuge/CLAUDE.md` (laden, sobald dort gearbeitet wird). Für alle gilt: Rechnung
  zwischen `KERN:ANFANG`/`KERN:ENDE`, Selbsttest `scripts/verify_<name>.js` im Pre-Flight mit Gegenrechnung in
  `python3`; neue Vorlage oder Regel → dort zuerst grün. Vorwahl nur mit `#` (`#thema=…`), nie mit `?`:
  `check_sim_wz` liest die Adresse bis `#` als Dateinamen. Ein Erzeuger, der kaputte Wege still verwirft, braucht
  einen Zähler, der 0 bleiben muss (Muster `STATISTIK.widerspruch` im Systemtrainer), sonst sieht der Selbsttest den
  Fehler nie. Notationstrainer: Karten nennen das Ergebnis, jede Lösung vor dem Eintrag mit `python3` nachrechnen;
  sein `localStorage`-Schlüssel ist in `rechtliches.html` genannt.
- `leitprogramme/` — Seiten zum selbstständigen Durcharbeiten, je eigenständig mit eigenem `<style>` (vom
  Skelett-Check ausgenommen). **Einzelheiten in `leitprogramme/CLAUDE.md`** — vor jeder Arbeit an einem
  Leitprogramm lesen, auch wenn nur `index.html`, `leitprogramme.html` oder `scripts/lp/` berührt wird.
  **Ein Leitprogramm hängt an sechs Stellen** (Pille «LP» auf der Indexseite, Kachel in `leitprogramme.html`,
  `scripts/build-seo.py`, `scripts/build-suchindex.py`, Kasten «🧭 Lieber geführt?» auf der Themenseite, Kompetenzmatrix);
  fehlt eine, ist die Seite unsichtbar oder unauffindbar. Anleitung: `HOWTO-leitprogramme.md`,
  `HOWTO-uebungspruefung.md`; vor der Freischaltung Skill `/lp-pruefung`. Verbindlich: STYLEGUIDE §6.5.
- `clips/` — Drehbücher, alle vertont. **Einzelheiten in `clips/CLAUDE.md`** — vor jeder Arbeit an Clips lesen.
  Von Hand geschrieben wird nur das Drehbuch `clips/<name>.json`; `.html`, `sprechertext-*.txt`, `clips.json`
  und die Clip-Blöcke auf den Lektionsseiten sind **generiert** (`scripts/build-clips.py`, derselbe Code wie in
  Physik — Korrekturen daran auch nach `TODO-schwesterprojekt.md`). **Jede Angabe zum TI-30X Pro MathPrint
  gehört nachgeschlagen**, nie aus dem Gedächtnis. Anleitung: `HOWTO-clips.md`, verbindlich: STYLEGUIDE §6.4.
- `schriften.css` + `schriften/` — lokal ausgelieferte Schriften (Fontsource 5.3.0,
  OFL). `vendor/mathjax/` — MathJax 3.2.2 (Apache 2.0). **Keine Seite lädt etwas von
  einem fremden Host**; Details und Fallstricke in STYLEGUIDE §5.3.1. Umgestellt wird
  mit `scripts/schriften-lokal.py` und `scripts/mathjax-lokal.py`.
- `scripts/abgleich.py` — vergleicht das **geteilte Werkzeug** mit dem
  Schwesterrepo `tals-physik`. Physik und Mathe teilen rund 5200 Zeilen
  Build-Skripte und Prüfer; gepflegt werden sie zweimal, und sie laufen
  auseinander. Das Skript verhindert das nicht, es macht es sichtbar: drei
  Klassen (`GLEICH` Fremdgut — jeder Unterschied ist ein Befund; `KERN`
  geteiltes Werkzeug, gemessen gegen eine **Grundlinie**, die nur steigen
  darf — Seitenlisten darin, die mit jeder Seite wachsen, nennt `DATEN` und
  misst sie nicht mit; `FACH` bewusst verschieden, mit Begründung). `--check` gibt Exit 1
  bei neuer Drift, `--diff DATEI` zeigt sie, `--gegen PFAD` wählt das
  Gegenüber. Es schreibt nie etwas, und fehlt das Schwesterrepo, endet es
  mit Exit 0. Der Pre-Flight ruft es auf und meldet Drift als **[WARN]** —
  ein Hinweis, kein Blocker. Dieselbe Datei liegt in beiden Repos; wer eine
  Fassung angleicht, trägt die neue, höhere Grundlinie dort ein.
- `scripts/build-seo.py` — erzeugt Seiten-Metadaten (Beschreibung, canonical, Open
  Graph, JSON-LD nach schema.org/LearningResource), `sitemap.xml`, `robots.txt` und den
  **Footer** jeder Seite (zwischen `<!-- FUSS:ANFANG -->` und `<!-- FUSS:ENDE -->`; Ortszeile
  über `ort=` in `SEITEN`, Version über `VERSION`/`VERSION_STAND` — eine für das ganze Lehrmittel).
  Der Kopfblock zwischen `<!-- SEO:ANFANG -->` und `<!-- SEO:ENDE -->` ist
  **generiert** — gepflegt wird die Tabelle `SEITEN` im Skript. Neue Seite = dort
  eintragen, sonst fehlen ihr Beschreibung und Sitemap-Eintrag. Der Pre-Flight
  warnt, wenn die Metadaten veraltet sind.
- `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `og-bild.png` — Bild-Assets
  der Auffindbarkeit, erzeugt von `.claude/tools/build-bilder.mjs` (braucht einmalig
  Netz für die Google Fonts). Nur neu bauen, wenn Farben oder Wortlaut ändern.
- `zeichen/` + `heim.css` — seit 01.01.2027 (Auftraggeber): **Zeichen im Browser-Tab** nach der Seitenart (Tabelle `ZEICHEN` in
  `scripts/build-seo.py`, nie von Hand in die Seite) und **Home-Knopf** oben links auf jeder Seite zu begreifbar.ch: mit `nav.js` als
  `.logo-hub`, ohne `nav.js` als `.heim` aus `heim.css`; nicht in Druckblättern und Clips. Gezeichnet werden die Bilder nur im Repo `begreifbar`
  (`zeichen/bauen.py`), hier liegen Kopien. Einzelheiten: STYLEGUIDE §5.3.2.
- **Reihenfolge der Lernformen überall gleich** (Auftraggeber, 01.01.2027): Lernen mit Präsentation, Themenseite, Leitprogramm, Clips; dann Üben
  (Lernpfade), Automatisieren (Werkzeuge), Verknüpfen (Simulationen). Gilt für Startseite, Kompetenzmatrix und Menü «Nachschlagen». Erklärt werden
  die Lernformen nur auf begreifbar.ch/anleitung/, verlinkt allein im Menü «Über» (Reiter «Anleitung»), nicht auf der Startseite.
- Skelett-Quelle: `TEMPLATE.html` + `HOWTO-neue-themenseite.md`.

## Inhaltliche Regeln (STYLEGUIDE §4)

- **Master-Schema je Seite vollständig:** eigener Einstieg, eigene Definition, eigene
  Aufgaben A1–A6 (optional A7 Vertiefung), eigene Zusammenfassung. **Keine Verweise auf
  die Schwesterseite** für fehlende Inhalte — jede Sub-Seite steht für sich.
- **Sub-Split-Namen:** Buchstaben-Suffix direkt an die RLP-Nummer (`g2-2a`, `g2-2b`);
  gemeinsames Numerik-Präfix, Unterschied nur im Suffix.
- Aufgaben-Markup: `aufg-nr-tag` (orange Pille, monospace), `aufg-titel-text`, optional
  `aufg-vertiefung`-Pille am Ende.
- **x-y-Skalierung aufgabenbezogen**, nicht zwingend 1:1, wenn die Achsen
  unterschiedliche Grössen/Einheiten tragen (STYLEGUIDE §… „keine 1:1-Forderung").
- Lernziele: aufklappbare „Ich kann …"-Liste direkt nach der RLP-Kompetenzen-Box,
  Blau-Familie, 4–6 Punkte.

## Skelett & Klassen — kopieren, nicht erfinden

- Neue Seite / neuer Block: Skelett aus `TEMPLATE.html` (oder einer Nachbar-Seite)
  **1:1 kopieren**, nur Inhalt anpassen. CSS und `nav.js` sind auf die *exakten*
  Klassennamen ausgerichtet.
- **Niemals eigene Klassennamen, Container-Hierarchien oder API-Signaturen erfinden.**
  Erfundene Klassen fallen still auf Block-Default zurück (Karten werden zu Listen,
  Sidebar überlappt).
- Jede Seite mit `onclick="toggleL(…)"` o.ä. **muss `mathlib.js` einbinden**. Mit
  `.anim-hinweis`-Markup → `anim-hinweise.js`. Mit `.minicheck`-Markup → `minicheck.js`.
- Slider-Farbkopplung: `akz-blau/akz-orange/akz-gruen` auf `.sl-grp`, und dieselben
  Farben in der Live-Formel via `.tx-…`-Spans bzw. `\textcolor{#1a4f8a|#b85c00|#1f6b3a}{…}`.

## Pre-Flight (verbindlich vor jedem Commit)

Nach jeder Änderung an Themenseiten, **bevor** committet wird:

```bash
python3 .claude/skills/preflight/preflight.py grundlagen/<datei>.html
# oder über alle: python3 .claude/skills/preflight/preflight.py grundlagen/*.html schwerpunkt/*.html
```

Erwartete Ausgabe: `ALLE CHECKS BESTANDEN`. Jede `[FEHLER]`-Meldung wird vor dem Commit
behoben (`[WARN]` ist kein Blocker). Zweistufig: (1) schnelle Eigen-Checks — div/details-
Bilanz, doppelte IDs, kein ß, Dezimalkomma in Body-Math, HTML im LaTeX, Skelett, Phantom-Klassen,
mathlib-Einbindung, Ressourcen-Marker; (2) Aufruf der vorhandenen Repo-Skripte
`verify_mathjax.js` (echte Render-Prüfung), `verify_js_runtime.js` (JS-Laufzeit) und
`check_identifier_collisions.py`. Stufe 2 braucht einmalig `npm install mathjax-full jsdom`
im Repo-Root; fehlen die Module, werden diese Checks als `[WARN]` übersprungen.
**Vom Repo-Root aufrufen.**

## Verifikations-Standard

- **Alle Zahlenwerte vor dem Einbau mit `python3` nachrechnen** — nie aus dem Gedächtnis.
- **Geometrie/Funktionsgraphen von Canvas-Animationen vorab in Python durchrechnen**
  (Stützpunkte, Schnittpunkte, Label-Positionen), bevor der Zeichencode geändert wird.
- `node --check` auf jedem Script-Block (der Pre-Flight macht das mit).
- Render-Check bei Graph-Änderungen, wenn ein Browser verfügbar ist: Playwright headless
  bei 1280 px **und** 360 px, Screenshots der Canvases sichten. `npm run render-check`
  (oder `node .claude/tools/render-check.mjs <seiten>`) meldet seitliches Scrollen und
  Formeln/Tabellen, die ein `overflow:hidden` abschneidet. Ob eine *Live-Anzeige* aus
  ihrem eigenen Kasten läuft, sieht er nicht — dafür bleibt `check-breite.mjs`.
- **Clips: Layout vor dem Commit prüfen** — `node .claude/tools/pruef-clip.mjs
  clips/<name>.html <sekunden…>` meldet überlappende Zeilen und Überlauf und legt je
  Zeitpunkt ein Bild ab. **Die Bilder trotzdem ansehen**: Der Prüfer sieht Überlappung,
  nicht Gestaltung.
- **MathJax im Browser prüfen, wenn an `vendor/mathjax/` etwas ändert** —
  `node .claude/tools/pruef-mathjax.mjs http://localhost:8899/<seite>` zählt die
  gesetzten Ausdrücke und meldet 404 auf nachgeladene Bausteine. `verify_mathjax.js`
  im Pre-Flight setzt mit `mathjax-full` aus `node_modules` und sieht nicht, ob unter
  `vendor/` etwas fehlt — ein fehlender Baustein lässt eine *ganze* Seite ohne
  Formelsatz, ohne Fehlermeldung im Bild.
- **Text aus einem PDF ist nicht der Text im PDF.** Die Extraktion verliert stumm
  Hoch- und Überstriche: aus \(3^2\) wird `32`, aus \(0.\overline{6}\) wird `0.6` — beides
  plausibel und falsch. Wo eine mitgelieferte Musterlösung der eigenen Rechnung
  widerspricht, ist meist die Extraktion schuld. Nachweisen lässt sich ein Überstrich
  am Inhaltsstrom (horizontale Linie genau über der Ziffer), eine Hochstellung an der
  kleineren Schriftgrösse im `visitor_text`-Rückruf. Rezept in
  `HOWTO-uebungspruefung.md` Schritt 0.
- **Keine erfundenen Quellen, Zitate oder Lehrplan-Stellen.** Im Zweifel: „muss
  verifiziert werden" schreiben, nicht raten.

## Schwesterprojekt TALS Physik — Übertrag per Todo, nicht direkt

- **Lesen ja, schreiben nie.** Claude Code darf `../tals-physik` jederzeit *lesen* —
  zählen, vergleichen, Zahlen für einen Übertrag holen. Geschrieben wird ausschliesslich
  in diesem Repo. Kein Edit, kein `git`-Befehl, kein Skriptlauf, der dort hineinschreibt.
- **Warum die Trennung nicht Vorsicht, sondern Struktur ist:** Der Harness lädt
  `CLAUDE.md` und `.claude/settings.json` des *primären* Arbeitsverzeichnisses. Aus einer
  Mathe-Session heraus gälten in Physik also Mathes Konventionen, während Physiks eigene
  `CLAUDE.md` und `STYLEGUIDE.md` stumm blieben — und Physiks bewusst enge Allowlist
  (nur `preflight.py` und ein paar `git`-Unterbefehle, **kein** freies `python3`/`sed`)
  wäre umgangen. Dazu kommt: die Werkzeugskripte hier leiten ihr Wurzelverzeichnis aus
  dem eigenen Dateipfad ab und schreiben rekursiv — aus dem falschen Ordner aufgerufen
  patchen sie das falsche Repo, in `acceptEdits` ohne Rückfrage.
- **Auch `--root PFAD` ist Schreiben.** `build-suchindex.py` nimmt den Schalter und
  schreibt damit ins andere Repo. Erlaubt ist er nur zusammen mit `--dry-run`
  beziehungsweise `--check`.
- **`scripts/abgleich.py` liest nur** und ist darum ausdrücklich erlaubt. Sein `[WARN]`
  im Pre-Flight ist der Anlass für einen Eintrag in der Warteschlange `OFFEN` (Liste in
  derselben Datei), nicht für einen Quer-Edit. Die Datei ist in beiden Repos gleich und
  steht in ihrer eigenen KERN-Liste mit Grundlinie `1.000`: Wer einen Eintrag hinzufügt
  oder streicht, macht sie ungleich, und das Schwesterrepo sieht es beim nächsten
  Pre-Flight. `--diff scripts/abgleich.py` zeigt, was drüben neu ist.
  **Vor jedem Hinzufügen oder Streichen eines Eintrags zuerst
  `python3 scripts/abgleich.py --diff scripts/abgleich.py`.** Ist die Datei gedriftet,
  liegt drüben vielleicht eine neuere Fassung — dann zuerst diese übernehmen und ihre
  Einträge sichten, erst danach die eigene Änderung. Nie blind anhängen, nie blind
  überschreiben: Am 28.09.2026 hatten beide Repos die Datei geändert, und jede
  Übernahme der ganzen Datei hätte den Eintrag der anderen Seite gelöscht.
- Änderungen, die auch ins Schwesterprojekt gehören (gemeinsame CSS-Muster, didaktische
  Module, `mathlib`/`physiklib`-Helfer, Nav-Logik), werden **nicht** quer-editiert,
  sondern als Eintrag in **`TODO-schwesterprojekt.md`** vermerkt (was, wo, warum) und
  später in einer Physik-Session von Hand portiert. So bleibt jedes Repo sauber.
- **Ein guter Eintrag ist nachgezählt, nicht geschätzt.** Vor dem Schreiben im Physik-Repo
  nachsehen und die konkreten Zahlen aufnehmen: wie viele Dateien betroffen sind, welche
  Sonderfälle es dort gibt, was dort anders heisst. Ein Eintrag, aus dem sich die
  Portiersitzung direkt abarbeiten lässt, ist die halbe Arbeit; einer aus Vermutungen
  kostet sie doppelt.

### «Abgleichen» heisst: zuerst die MD-Dateien (seit 28.12.2026)

Sagt der Auftraggeber «abgleichen», gehört die Durchsicht der MD-Dateien immer dazu, in dieser Reihenfolge:

1. **MD-Dateien durchsehen und nachführen.** `CLAUDE.md` (auch die in den Ordnern), `README.md`, `STYLEGUIDE.md`,
   `HOWTO-*.md`, `.claude/skills/*/SKILL.md`, `TODO.md`, `CHANGELOG.md`: Bestandszahlen am Bestand nachzählen,
   genannte Dateien und Skripte müssen existieren, Regeln müssen zum heutigen Code passen. Nur Falsches und Fehlendes
   ändern; datierte Angaben («Stand 08.10.2026») sind Geschichte und bleiben.
2. **`TODO-schwesterprojekt.md` gegen Physik prüfen** (nur lesen): dort Umgesetztes abräumen.
3. **Startseite, Menü und neue Seiten von Hand vergleichen** (seit 28.12.2026, wie in Physik): `index.html` und `nav.js`
   sind Klasse `FACH`, und eine Seite, die es nur in einem Repo gibt, meldet `abgleich.py` nicht. Darum `git log` beider
   Repos seit dem letzten Abgleich für `index.html`, `nav.js`, `style.css` und die Seiten im Root durchsehen: Gehört das
   auch ins andere Fach? Wenn ja, in die Liste `OFFEN`; im Zweifel im Bericht vorlegen. «Keine Drift» heisst nur, dass
   das geteilte Werkzeug gleich ist.
4. **`python3 scripts/abgleich.py --diff scripts/abgleich.py`**, Einträge mit Quelle Physik abarbeiten, eigene
   nach `OFFEN`; dann `python3 scripts/abgleich.py --check` und die Drift erklären. Ein grosser Übertrag bleibt in
   `OFFEN` stehen und wird im Bericht vorgelegt.
5. Pre-Flight, Commit, kurzer Bericht: was veraltet war, was übernommen ist, was drüben wartet.

## Externe Ressourcen

Anbieter-Reihenfolge, Negativ-Liste und Verifikation: STYLEGUIDE / `HOWTO-externe-ressourcen.md`.
Max. Slots je Sektion und Playlist-vor-Einzelvideo dort nachschlagen. YouTube-Verifikation
per `web_fetch` auf die Playlist-URL (liefert Owner) — Präfix-Heuristik ist unzuverlässig.

## Arbeitsweise

- **Bei klarem Auftrag direkt umsetzen**, keine Rückfrage. Annahme nötig → inline kurz
  erwähnen. Bei echter Mehrdeutigkeit max. 3 gebündelte Fragen, dann starten.
- **Keine ungebetene Verbesserungs-Initiative.** Was nicht Teil des Auftrags ist, wird
  nicht mit-gepatcht. Kein Refactoring „weil eleganter".
- Mehr als 3 gleichartige Edits → ein Skript (`sed`/`python`), nicht N Einzel-Edits.
- Vor gezielten Edits `grep -n` + enger `view`, um Whitespace/Sonderzeichen exakt zu treffen.

## Automatik: Diffs nicht bestätigen + Commit nach jedem Durchgang

Dieses Repo läuft im Modus `acceptEdits` (siehe `.claude/settings.json`): Datei-Edits
werden ohne einzelne Diff-Bestätigung übernommen. Das Sicherheitsnetz ist Git — darum:

**Nach jedem abgeschlossenen Auftrag (= ein „Durchgang") automatisch, ohne Rückfrage:**

1. Pre-Flight über die geänderten Seiten laufen lassen.
2. **Nur wenn `ALLE CHECKS BESTANDEN`:** `git add -A` und `git commit` mit aussagekräftiger
   Message (Seite + was geändert wurde).
3. Schlägt der Pre-Flight fehl: **nicht committen**, Fehler melden und beheben, dann 1.
4. **Niemals `git push`.** Der Push bleibt manuell beim Auftraggeber.

## Was die Sandbox-Werkstatt (Chat) übernimmt

Abgeleitete Artefakte mit Spezial-Werkzeug bleiben besser im Chat, falls lokal nicht
installiert: **Anki-Decks neu anlegen** (ZIP+SQLite — lokal ok; **bestehende Decks nicht neu bauen**, HOWTO-neue-themenseite §3c),
**xlsx-Recalc** (braucht LibreOffice), **docx-Generierung** (braucht docx-Skill/Libs).
Inhalts-Edit lokal machen, abgeleitetes Artefakt danach regenerieren.
