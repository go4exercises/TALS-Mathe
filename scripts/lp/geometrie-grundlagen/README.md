# Bauskripte: Leitprogramm Geometrie-Grundlagen

Leitprogramm zur Themenseite GF 5.1 Geometrie: Grundlagen (`grundlagen/g5-1-grundlagen.html`), gebaut am 24.12.2026 im
Kapitelmuster mit dem Geometrie-Arbeitsbereich des Leitprogramms Dreiecke (Vorbild `scripts/lp/dreiecke/`).
Kapitel: Winkel und Winkelpaare · Grad und Radiant · Vom Text zur Skizze · Plausibilität prüfen. RLP 5.1 (gedruckte
Seite 43) trägt keinen Vermerk «auch ohne Hilfsmittel»: Taschenrechner erlaubt. Vorwissen: Winkelarten, Pythagoras aus
der Sekundarstufe I (Clip `g5-1-winkelarten`); weiter: Leitprogramm Dreiecke (5.2a).

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/geometrie-grundlagen.html` (erster Lauf: Gerüst aus `dreiecke.html`, SEO-Block nur `noindex`; danach bleibt ein vorhandener SEO-Block unangetastet) | **ja**, nach jeder Änderung an `seite.py`, `seite.js`, `seite.css` oder nach einer Neuvertonung (Clipzeiten) |
| `seite.css` | eigener Teil des `<style>` (Block aus Dreiecke, Ergänzungen am Schluss: Sektor-Kandidaten, Einheitskreis, Zahlenstrahl, Wertetabelle) | wird eingebunden |
| `seite.js` | vier Arbeitsbereiche mit Aufgabenleiste, neun Übungstypen, Figuren zu den Aufgaben, Sperrliste | wird eingebunden |
| `geom.py` | Geometrie-Helfer (aus Dreiecke) | von `seite.py` benutzt |
| `clips.py` | erzeugt die acht Drehbücher `clips/g5-1-lp-*.json` (Reihe «Geometrie-Grundlagen sehen») | **ja** — rettet die gemessenen `dauer`, setzt «@wort»-Zeiten aus `wortzeiten.json` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) → `wortzeiten.json` | nach einer Neuvertonung |
| `zahlen.py` | rechnet alle Zahlen nach (Seite, Arbeitsbereiche, Clips, Kontrollfragen, Gesamttest samt Fehlerwerten) und prüft, dass jede feste Aufgabe auf der Sperrliste steht | **ja**, muss «ALLE ZAHLEN STIMMEN» melden |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp: kein Wurf trifft eine feste Aufgabe, der Wurfraum bleibt gross | **ja**, braucht einen Server (Vorgabe Port 8948) |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/geometrie-grundlagen/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py leitprogramme/geometrie-grundlagen/` (mit `leitprogramme/` davor — sonst trifft der
Filter auch `raumgeometrie-grundlagen`).

## Arbeitsbereiche

Wie in `scripts/lp/dreiecke/README.md` (`arbeitsbereich('simN', …)`, Aufgaben mit `ziel`/`probe`, `wahl`, `frage`, dazu
`fest`, `verdeckt`, `setup`). Eigenheiten:
- **Sektor-Kandidaten** (`F.kandidatSektor(id, m, w0, w1, rpx, wahl)`): Winkel zum Antippen. Der sichtbare Sektor trägt
  die Endpunkte seines Bogens als `x1 … y2`, weil `pruef-geo.mjs` daran misst, ob zwei Kandidaten aufeinanderliegen.
  Die Umleitung «nächste Linie gewinnt» ist für Sektoren ausgeschaltet (sie überlappen nicht).
- **sim1** zwei Geraden g und h, Schneidende unter α (Regler 25°–155°), h dreht um d (−15°…15°) aus der Parallelen.
  Antipp-Aufgaben mit sieben Sektoren (p2–p4 bei g, q1–q4 bei h).
- **sim2** Einheitskreis, φ in Schritten von 15°; `zeig: 'grad' | 'rad'` verdeckt je ein Mass in der Zeile.
- **sim3** Boot (4 km, Drehwinkel δ, 3 km) und `form: 'masten'` (2 m und 6.5 m im Abstand 6 m) mit Hilfslinien zum Antippen.
- **sim4** Weg aus a = 4 km und b, Drehwinkel δ; darunter ein Zahlenstrahl mit dem Band Unterschied … Summe und der
  Luftlinie d als Marke. In Aufgabe 6 stehen drei Resultate als Striche zum Antippen; die Tippfläche (36 px breit) reicht bis über die Zahl.
  Regler δ von sim3: 30°–150°, Regler b von sim4: 1.5–6 km (an den alten Enden liefen Beschriftungen ineinander).

## Farben — eine Farbe, eine Bedeutung

1 blau = Figur (Geraden, Wegstücke, Leiter) · 2 orange = das Gegebene oder Hervorgehobene (α, Bogen, Hilfslinie) ·
3 grün = das Gesuchte, das Ergebnis (Luftlinie, Seil) · 4 rot = Fehler · 5 Tinte = neutral.
Bekannte Abweichungen (Prüfung 24.12.2026, Clips N8, hingenommen): Im Clip Winkelpaare trägt die Szene «Parallelen» zwei
Farben für zwei Winkelarten (Stufenwinkel orange, Wechselwinkel grün), und der Stufenwinkel an nicht parallelen Geraden
(40°, Kontrollfrage 4: 48°) ist rot — rot heisst dort «ungleich», nicht «falsch gerechnet».

## Feste Aufgaben

Was eine Zufallsübung nicht würfeln darf (Schlüssel in `seite.js`, `SPERRE`; gegengeprüft von `zahlen.py`, Liste `FEST`).
Keine Zahl steht zweimal: Clip, Arbeitsbereich, Kontrollfragen, Kapitelaufgaben und Gesamttest haben je eigene Werte.
Einzige gewollte Wiederaufnahme: die Leiter 5 m / 3 m (Beispiel der Themenseite) trägt Clip 3 und eröffnet Clip 4 mit
der falschen Rechnung.

| Kapitel | Clip | Arbeitsbereich | Kontrollfragen | Aufgaben | Gesamttest |
|---|---|---|---|---|---|
| 1 Winkelpaare | α = 55° (125°, 35°); h um 15° gedreht: 40° | 60°, 90°, 65°, 115°, 70°, 40° | 75° (Bild), 64°, 60° (Bild), 37° | 38°, 112°, 34°, 74°/104° | G1: 122° (58°, 32°) |
| 2 Grad und Radiant | 1 rad, 75°, 2π/3, 30°/45°/60°/90°, π/5 | 90°, 3π/4, 11π/6, 240°, π/3 + 45°, 1.5 rad, 50°, 2.5 rad | 72°, π/10, 7π/4, 1 rad gegen 60°, π/8 | 20°, 150°, 252°, 3π/10, 5π/4, 1.2 rad, 3π/5, 110°, 2 rad, 4π/9 | G2: 84°, 11π/12, 4 rad, π/4 + 50°; G3: 13π/20 |
| 3 Skizze | Leiter 5 m / 3 m; Drehwinkel 110°; Masten 3 m, 11 m, 15 m; Giebel 16 m × 6 m | Boot 4 km + 3 km, δ = 60°, 75°, Innenwinkel 40°; Masten 2 m, 6.5 m, 6 m | Leiter 6.5 m / 2.5 m; 40°; Masten 2 m, 5 m, 7 m; Giebel 24 m × 5 m | Seil 12 m / 3.5 m; 50°; Giebel 9 m × 2.4 m; Leiter 6 m / 2 m | G4: 3 km, 35° rechts, 1.6 km; G5: 1150 m, 1870 m, 960 m |
| 4 Plausibilität | Leiter 5.83 m; 5 km + 2 km; Platz 48 m × 21 m; 1.05 rad | a = 4 km mit b = 3, 4, 1.5, 6, 5.5 km | Leiter 3 m / 3.4 m; 8 km + 3 km; Katheten 20 cm, 48 cm; 9 km − 4 km; 31 m × 19 m | 20 × 21; 7 km + 4 km; Quadrat 98 m; 0.87 s gegen 1.73 s; 2.2 rad | G4(c), (d): 4.41 km, 5.1 km; G5(c): 2102 m; G6: 62 cm × 35 cm (21 700 cm², 51.18 cm), 0.51 rad |

## Klickfragen der Kontrollclips

Der Abspieler kennt als Ziel nur Punkt oder Strecke mit Toleranz und prüft das Ziel vor den Fallen. Darum:
- **Winkel antippen** (Kontrolle Winkelpaare, Fragen 1 und 3): Ziel und Fallen sind Strecken auf der Winkelhalbierenden,
  die beim Scheitel beginnen (`mittel(p, w, r0, r1)`, r0 = Toleranz). Das Fragebild zeigt an jedem wählbaren Winkel einen
  grauen Bogen (56 px = 0.74 Einheiten): Der ganze Bogen liegt in der Tippfläche. Ein echtes Winkelfeld (Scheitel,
  Winkelbereich, Radius) bräuchte eine Änderung an `scripts/build-clips.py`.
- **Beschriftung zuordnen** (Kontrolle Skizze, Frage 1): An jeder Seite steht ein leeres Feld; Ziel und Fallen sind die
  Strecken vom Feld zur Seitenmitte. So liegt kein Punkt einer anderen Seite in der Tippfläche (Linien aus derselben Ecke).
Nachmessen mit echten Tipps: `tipp.mjs` und `klick.py` der Prüfung (Scratchpad) — `pruef-fragen` tippt nur die Mitte an.

## Prüfen

```sh
python3 scripts/lp/geometrie-grundlagen/zahlen.py
python3 .claude/skills/preflight/preflight.py leitprogramme/geometrie-grundlagen.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/geometrie-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/geometrie-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/geometrie-grundlagen.html
node .claude/tools/pruef-geo.mjs leitprogramme/geometrie-grundlagen.html
node scripts/lp/geometrie-grundlagen/pruef-sperre.mjs http://localhost:8948
node .claude/tools/pruef-fragen.mjs g5-1-lp-kontrolle-winkelpaare g5-1-lp-kontrolle-radiant g5-1-lp-kontrolle-skizze g5-1-lp-kontrolle-plausibel
python3 .claude/tools/sprechzeiten.py clips/g5-1-lp-*.json
```

Clips: `python3 scripts/lp/geometrie-grundlagen/clips.py`, dann je Clip `python3 scripts/build-clip-ton.py g5-1-lp-<name>`
(Kontrollclips zusätzlich `build-clip-fragen-ton.py`), `wortzeiten.py`, nochmals `clips.py`, zum Schluss je Clip
`python3 scripts/build-clips.py g5-1-lp-<name>` — immer mit Namen, nie ohne Filter.

## Footer

Den Footer schreibt `scripts/build-seo.py` (eine Version für das ganze Lehrmittel): `seite.py` gibt nur leere
FUSS-Marken aus. **Nach dem Eintragen in `SEITEN` und nach jedem Bau `python3 scripts/build-seo.py`**, sonst fehlt der
Footer (der Pre-Flight meldet es).
