# Bauskripte: Leitprogramm Raumgeometrie-Grundlagen

Leitprogramm zur Themenseite SP 4.1 Geometrie: Grundlagen (`schwerpunkt/s4-1-grundlagen.html`), gebaut am 26.12.2026 im
Kapitelmuster mit dem Geometrie-Arbeitsbereich (Vorbild `scripts/lp/geometrie-grundlagen/`, Clip-Ablauf aus
`scripts/lp/logarithmen/`). Kapitel: Schrägbild und Netz · Lagen im Raum · Hilfsdreieck und Winkel Gerade–Ebene ·
Winkel zwischen zwei Ebenen · Plausibilität im Raum. RLP SP 4.1 (gedruckte Seite 81) hat eine einzige Kompetenz
(Aufgabenstellungen mit Skizzen visualisieren, Plausibilität abschätzen) und keinen Vermerk «auch ohne Hilfsmittel»:
Taschenrechner erlaubt. Vorwissen: Leitprogramme GF 5.1, 5.2a–d, 5.3 (Pythagoras, Tangens rückwärts, Diagonale im
Quadrat). Nicht hier: Volumen und Oberfläche (SP 4.2a–c), Vektoren (SP 4.3).

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/raumgeometrie-grundlagen.html` (SEO-Block nur `noindex`, bis `build-seo.py` die Seite kennt) | **ja**, nach jeder Änderung an `seite.py`, `seite.js`, `seite.css` oder nach einer Neuvertonung (Clipzeiten) |
| `seite.css` | eigener Teil des `<style>` | wird eingebunden |
| `seite.js` | fünf Arbeitsbereiche mit Aufgabenleiste, zwölf Übungstypen, Sperrliste; eigener Raum-Kern (`Sicht`, `Schraeg`, `Quader`, `Pyramide`) | wird eingebunden |
| `raum.py` | Raum-Helfer für `seite.py` und `clips.py`: `Sicht` (Schrägbild oder senkrechte Parallelprojektion), Körper, verdeckte Kanten, Lage zweier Geraden | benutzt |
| `clips.py` | erzeugt die zehn Drehbücher `clips/s4-1-lp-*.json` (Reihe «Raumgeometrie sehen»); prüft bei jedem Lauf die Bildregel und die Klickfragen | **ja** — rettet die gemessenen `dauer`, setzt «@wort»-Zeiten aus `wortzeiten.json`; `ANKER=1` druckt die Ankertabelle (ein Anker trifft das erste Wort mit diesem Anfang: `@Nur#2`, `@keine#2`) |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) → `wortzeiten.json` | nach einer Neuvertonung |
| `kuerzen.py` | kürzt stille Szenenenden auf höchstens 3 s (zählt auch Stützpunkte von `parameter` als Bewegung) | nach `wortzeiten.py` und `clips.py` |
| `zahlen.py` | rechnet alle Zahlen nach (Vortest, Kapitel, Arbeitsbereiche samt Fehlerwerten, Clips, Kontrollfragen, Gesamttest und Bewertungsraster), zählt die Lagen am Quader aus, prüft verdeckte Kanten, Bildkreuzungen und Fast-Deckungen, und dass die festen Körper paarweise verschieden sind | **ja**, muss «ALLE ZAHLEN STIMMEN» melden |
| `pruef-bild.mjs` | misst die Bildregel im Browser (Arbeitsbereiche in allen Reglerstellungen, Übungsbilder) | nach Änderungen an Figuren, braucht den Server |
| `pruef-klick.mjs` | echte Tipps auf die Klickfragen, eingebettet im Leitprogramm, bei 1600 und 390 px | nach Änderungen an Klickfragen, braucht den Server |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp: kein Wurf trifft eine feste Aufgabe, der Wurfraum bleibt gross; dazu die Gegenproben (genau eine wahre Strecke, keine Sonderwerte, Lagen gleich häufig) | **ja**, braucht einen Server (Vorgabe `http://127.0.0.1:8959`) |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/raumgeometrie-grundlagen/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py raumgeometrie-grundlagen`.

## Ablauf nach einer Änderung an den Clips

```sh
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/raumgeometrie-grundlagen/clips.py
python3 scripts/build-clip-ton.py s4-1-lp-<name>            # oder --szenen n für einzelne Szenen
python3 scripts/lp/raumgeometrie-grundlagen/wortzeiten.py <name>
python3 scripts/lp/raumgeometrie-grundlagen/clips.py
python3 scripts/build-clip-fragen-ton.py s4-1-lp-kontrolle-<name>
python3 scripts/lp/raumgeometrie-grundlagen/kuerzen.py <name>
python3 scripts/build-clips.py s4-1-lp-<name>               # nie ohne Namen: clips.json ist geteilt
python3 scripts/lp/raumgeometrie-grundlagen/seite.py
```

## Bezeichnungen und Ansichten

Quader `ABCDEFGH`: Boden `ABCD` (A vorn links, im Gegenuhrzeigersinn), `E` über `A`. Pyramide `ABCDS`, `M` Mittelpunkt
der Grundfläche, `N` Mitte von `BC`. Koordinaten: x nach rechts, y in die Tiefe, z nach oben.
- **Schrägbild** (α, q) nur in Kapitel 1, in Aufgabe 2d und in den Übungen «Längen» und «Wahr oder verzerrt?».
- **Was das Schrägbild sicher zeigt** (H1 der Prüfung): Sicher wahr sind nur Längen und Winkel parallel zur Bildebene.
  Alles andere ist im Allgemeinen verzerrt und wird nie gemessen — eine Allaussage «in die Tiefe ist verzerrt» ist
  falsch (Quader 6 × 4 × 3, α = 60°, q = 0.5: `AC` misst im Bild genau √52). Parallelität und Teilverhältnisse bleiben
  immer erhalten. Die Übung «Wahr oder verzerrt?» verwirft Würfe, in denen eine falsche Strecke im Bild auf 5 % an
  ihre wahre Länge kommt; darum zeigt sim1 den Regler α nur bis 60°.
- **Sonst senkrechte Parallelprojektion** `Sicht(az, el)`, el = 20°, az am Regler 15°–75°. Verdeckte Kanten: beim
  Quader in diesem Bereich immer `AD`, `CD`, `DH`; bei der Pyramide wechseln sie und werden je Ansicht berechnet.
- **Bildregel (seit der Prüfung vom 26.12.2026, gilt für jedes Bild).** Keine gezeichnete Strecke läuft näher als
  8 px an einer fremden Ecke vorbei, keine getönte Fläche ist schmaler als 12 px — sonst sieht eine Raumdiagonale wie
  ein Linienzug über fremde Ecken aus (`AG` durch `D` und `F`, wenn sin az = a·tan(el)/c) und eine Ebene wie ein
  Strich. Durchgesetzt wird das an vier Stellen, überall maschinell:
  - **Arbeitsbereiche** (`seite.js`, `bildMass`/`bildEng`, `ECKE_MIN = 8`, `FLAECHE_MIN = 12`): Verletzt eine
    Reglerstellung die Regel, weicht die Ansicht aus (az ±10° in Schritten von 0.5°, dann el 25° bis 40°); die Anzeige
    nennt die wirkliche Ansicht. Echte Inzidenzen (N auf `BC`) erkennt der Code an zwei Probeansichten.
  - **Übungsbilder** (`quaderFrei`, `engRein`): Die Ansicht wird aus `SICHTEN` bzw. `WL_SICHTEN` so gewählt, dass die
    Regel gilt; sonst wird neu gewürfelt.
  - **Figuren der Aufgaben** (`seite.py`, `bildregel()` in `raumfig`): `assert` beim Bau.
  - **Clips** (`clips.py`, `BILDREG`): Jeder Lauf meldet «Bildregel: … Verstösse: 0» (Schwelle 0.25 E ≈ 19 Bühnenpixel).
    Die Szene «Grenzfälle» zeigt den Körper darum von vorn links (az −20°): Für jede Höhe von 1 bis 9 bleibt `AG`
    mindestens 0.40 E von jeder fremden Ecke.
  Nachmessen im Browser: `node scripts/lp/raumgeometrie-grundlagen/pruef-bild.mjs 3000` (alle Reglerstellungen der
  fünf Arbeitsbereiche, 3000 Übungsbilder je Typ) — 0 Verstösse.
- **Dünne Hilfsdreiecke vermeiden.** Das Dreieck `MBS` der Pyramide schrumpft bei az um 45° zum Strich: Die Regel oben
  fängt das ab (Fläche unter 12 px → Ansicht weicht aus).
- **Nie messen lassen.** Keine Aufgabe verlangt, eine Länge oder einen Winkel aus dem Bild abzulesen; wo eine Zahl
  steht, ist sie gegeben oder gerechnet.

## Arbeitsbereiche

Wie in `scripts/lp/geometrie-grundlagen/README.md` (`arbeitsbereich('simN', …)`, Aufgaben mit `ziel`, `wahl`, `frage`,
`setup`, `verdeckt`). Eigenheiten:
- **sim1** Schrägbild des Quaders 6 × 4 × 3, Regler α (15°–60°) und q (0.25–1). Die Live-Zeile nennt eine Bildlänge
  erst, wenn die Aufgabe dazu gelöst ist (sonst stünde die nächste Antwort schon da).
- **sim2** Quader 7 × 5 × 4 zum Drehen; Kanten und Diagonalen zum Antippen; Kreuzung `AC` × `BF` im Bild als Kreis.
  Aufgabe 3 (H2 der Prüfung): Start 25°, Ziel ab 60° — der Kreis wandert auf `AC` von der Hälfte bei `C` in die Hälfte
  bei `A` (rund 83 px bei 1280, 44 px bei 360; `zahlen.py`, «sim2 A3»). Gefragt wird, wo der Kreis liegt.
- **sim3** Quader 8 × 6 × c (Regler c), Hilfsdreieck `ACG`, in Aufgabe 3 die Projektion in die Frontfläche (`AF`,
  Dreieck `AFG`), in Aufgabe 6 `BCG`.
- **sim4** Pyramide mit Grundkante 6 und Höhe h; `Pyramide(a, h, boden)` hält die Grundfläche bei z = boden fest,
  damit die Figur beim Ziehen an h nicht springt.
- **sim5** Kiste 4 × 3 × c mit Schranken und Vergleich Höhe gegen Bodendiagonale; flache Kisten werden grösser
  gezeichnet (`kz`), damit das Hilfsdreieck am Handy nicht verschwindet.
- **Skizzieren** (Entscheid a): Jedes Kapitel hat mindestens eine Aufgabe «Skizziere … und zeichne das Hilfsdreieck
  flach heraus» mit Musterskizze (`flach()` in `seite.py`) und der Selbstkontroll-Liste `SKIZZE`. Der Gesamttest
  verlangt ein Schrägbild und ein herausgezeichnetes Dreieck erst, nachdem beides so geübt ist.
- Schrift der Figuren unter 520 px Breite grösser (`seite.css`), sonst sind die Eckennamen am Handy unlesbar.

## Farben — eine Farbe, eine Bedeutung

1 blau = Körper (Kanten; verdeckte gestrichelt) · 2 orange = Hilfsdreieck, Hilfslinie, das Hervorgehobene ·
3 grün = das Gesuchte, das Ergebnis · 4 rot = Fehler · 5 Tinte = die Gerade, um die es geht (dick) · violett getönt =
eine Ebene.

## Feste Aufgaben

Was eine Zufallsübung nicht würfeln darf (Schlüssel in `seite.js`: `FESTQ` für Quader in jeder Rechenübung, `SPERRE`
für Pyramiden, Dächer, Schrägbild-Längen, Geradenpaare, Gerade–Ebene, Projektionen, Schenkel, Schranken; dazu die
Beispiele und Aufgaben der Themenseite 4.1). `zahlen.py` prüft, dass kein fester Körper zweimal vorkommt (`FEST_Q`,
`FEST_P`). Gewollte Wiederaufnahmen: Der Quader 6 × 4 × 3 des Clips «Schrägbild» ist der von sim1; 7 × 5 × 4 des Clips
«Lagen» ist der von sim2; die Pyramide 6 / 4 trägt die Clips «Hilfsdreieck» und «Ebenenwinkel».

| Kapitel | Clip | Arbeitsbereich | Kontrollfragen | Aufgaben | Gesamttest |
|---|---|---|---|---|---|
| 1 Schrägbild und Netz | Quader 6 × 4 × 3, α = 45°, q = ½ | 6 × 4 × 3; α = 60°, q = 1; sicher wahr bei 45°, ½ (AC 7.55 statt 7.21, BG 4.64 statt 5); BC im Bild 2 cm, 3 cm; ∠ABC; AC = √52 | Tiefe 8 cm · ½; Würfel 4 (AB, FG, EG); 45° → 90°; Netz | 8 × 5 × 4 (Skizze mit Liste); Würfel (BF, BC, BG); α = 30°, q = ⅓, 3 cm; 7 × 2 × 4 (Ameise, √85) | G1: 10 × 6 × 5 selbst zeichnen; CH/AD/AG; ∠BAE, ∠BAD, ∠EHG; Netz Front + rechte Seite (√281) |
| 2 Lagen im Raum | 7 × 5 × 4: AB mit CD, BF, CG; AC × BF im Bild | AB windschief; AG schneidet; AC × BF; 6 windschiefe zu AG; parallel zu ABCD; ABGH ∩ ABCD | AD/BF; schneidet EF: FG (DC parallel, BC windschief); CG zu ABFE; Kreuzung im Bild | AD/FG, AE/FG, AC/BD, BG/DE; AG/BH mit dem Viereck ABGH flach; EG, BH, AH zur Ebene; AG/BF im Schrägbild (Bild 3 × 4 × 5, ohne Masse) | G2: AB/GH, BC/EF, AF/CH, CE/DF; Begründung windschief; EF zur Ebene ABGH; BCHE ∩ ABFE = BE |
| 3 Hilfsdreieck | 8 × 6 × 7 (AC = 10, d ≈ 12.21, φ ≈ 34.99°); Pyramide 6 / 4 | 8 × 6 × c mit c = 5, 9, 10 (45°), 11 (BG); Projektion von AG in die Front: AF | Projektion von BH (Wahlfrage: DH, BD, AB); Würfel 4 → 4√3; 4 × 4 × 2; warum rechtwinklig | 12 × 5 × 9 (Skizze, Dreieck flach); Würfel 5; Dreieck AFG; Pyramide 8 / 3 (Skizze, Dreieck flach) | G3: 6 × 3 × 2 (Skizze und Dreieck; 7; ABG; 16.60°; zur Front 25.38°) |
| 4 Ebenenwinkel | zwei Ebenen öffnen; 5 × 4 × 3 (36.87°); Pyramide 6 / 4 (53.13°; Fehler mit CS: 43.31°) | Pyramide 6 / h mit h = 5, 3 (45°), 8, 7 | Schnittgerade GH (AB, EF, BF); Pyramide 8 / 4 (45°); NM und NS; Fläche steiler | 9 × 6 × 2 (ABGH); Pyramide 10 / 12 (zwei Dreiecke flach); Dach 7 m / 2 m; Pyramide 8 / 6 (Noa) | G4: Pyramide über dem Rechteck 14 × 8, Höhe 5 (35.54°, 51.34°; doppelte Höhe: 68.20°, nicht 102.68°) |
| 5 Plausibilität | 12 × 4 × 3 (12 < d < 19, d = 13, 13.34° gegen 76.66°); Würfel 35.26° | 4 × 3 × c mit c > 5; c = 3 (5 < d < 8); c = 7 (6.4, 8.6, 14.2); flach; c = 1.2 (76.50° → 13.50°) | 8 × 4 × 1 (7.4, 9, 13.5); 12 × 5 × 13 (45°); Seitenkante 8.2 < Höhe 9; plausibel ≠ bewiesen | 20 × 5 × 4 (20.3, 21, 25.4; enge Schranken 20.62 und 24.62); 4 × 4 × 5 (unter 45°, 41.47°); Pyramide 10 / 8 (7.4); Stab 2 m in 1.6 × 1 × 0.8 (1.89 < d < 2.69) | G5: 12 × 9 × 8 dm (e = 15, engste Schranken 15 < d < 23; 14.2, 17, 21.4; φ < 45°, Höhe 15) |

Vortest: Rechteck 40 × 9 (41), Hypotenuse 13 / Kathete 5, Katheten 5 und 8 (32.01°), Quadrat 6 (6√2), Quader zählen.

## Gesamttest (Fassung nach der Prüfung)

25 Punkte (6 + 5 + 5 + 5 + 4), rund 40 Minuten, Geodreieck und Taschenrechner. Keine Aufgabe wiederholt eine
Kapitelaufgabe oder Kontrollfrage wörtlich; neue Bauart haben G1(a) (Schrägbild selbst zeichnen), G1(c), G2(d), G3(c),
G3(e), G4 (Rechteck statt Quadrat, zwei verschiedene Neigungen, «doppelte Höhe — doppelter Winkel?») und G5(a) (engste
Schranken am Hilfsdreieck). G1(d) schreibt die Abwicklung vor (Front und rechte Seite) und nennt sie so; der kürzeste
Weg überhaupt (über die Deckfläche, √221 ≈ 14.87 cm) ist nicht verlangt und im Raster als Folgepunkt-Fall geregelt.
Raster: Skizzen nach Kriterienliste, alle sechs rechtwinkligen Dreiecke mit Hypotenuse `AG` gelten, Folgepunkte,
Rundung auf eine Dezimale, Schranken-Zwischenfälle.

## Übungen: Gegenproben

`pruef-sperre.mjs` prüft neben der Sperrliste (je 20 000 Würfe): «Wahr oder verzerrt?» hat immer genau eine Strecke in
wahrer Bildlänge (in allen drei Ansichten; die nächste falsche weicht um mindestens 5 % ab); keine hinterlegte falsche
Rechnung liefert den Sollwert (Sonderwerte wie 45°, bei denen «Quotient verkehrt» wieder 45° gibt, fallen in
`seite.js` weg — der Vergleich mit 45° hat seinen eigenen Typ); die Lage-Übungen bringen jede Antwort gleich oft.

## Klickfragen der Kontrollclips

Liegt ein Tipp in der Toleranz (Fenstereinheiten) von Ziel und Falle, gewinnt seit 28.12.2026 der kleinere Abstand;
vorher immer das Ziel. **Ziel und Fallen haben keine gemeinsame Ecke** — dort bliebe ein Tipp mehrdeutig. Wo das nicht
geht (Kontrolle Hilfsdreieck, Frage 1: Lot und Bodenkanten treffen die Projektion zwingend in einer Ecke), steht eine
Wahlfrage. `clips.py` rechnet bei jedem Lauf nach: Abstand Ziel – nächste Falle mindestens das Doppelte der Toleranz
(Schrägbild 4.40 E / 0.8; Lagen 1.57 E / 0.7; Ebenenwinkel 1.66 E / 0.8). Alle wählbaren Strecken sind ausgezogen und
gleich dick — die Strichart verrät nichts. Gemessen wird **eingebettet im Leitprogramm** bei 1600 und 390 px (Bühne
am Handy 374 px breit), nicht an der Clip-Datei: echte Tipps auf Ziel (Mitte, Enden), jede Falle (Mitte, Enden,
Zwischenstellen) und daneben — `pruef-klick.mjs`: 150 Tipps, 0 mit falscher Wertung. Das Fragebild entsteht in `clips.py` mit
`raster=False` und zeigt nur das Gegebene.

## Prüfen

```sh
python3 scripts/lp/raumgeometrie-grundlagen/zahlen.py
node scripts/lp/raumgeometrie-grundlagen/pruef-sperre.mjs
node scripts/lp/raumgeometrie-grundlagen/pruef-bild.mjs 3000
node scripts/lp/raumgeometrie-grundlagen/pruef-klick.mjs          # rund 15 Minuten
python3 .claude/skills/preflight/preflight.py leitprogramme/raumgeometrie-grundlagen.html
node .claude/tools/render-check.mjs leitprogramme/raumgeometrie-grundlagen.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/raumgeometrie-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/raumgeometrie-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/raumgeometrie-grundlagen.html
node .claude/tools/pruef-geo.mjs leitprogramme/raumgeometrie-grundlagen.html
node .claude/tools/pruef-fragen.mjs s4-1-lp-kontrolle-schraegbild s4-1-lp-kontrolle-lagen s4-1-lp-kontrolle-hilfsdreieck s4-1-lp-kontrolle-ebenenwinkel s4-1-lp-kontrolle-plausibel
python3 .claude/tools/sprechzeiten.py clips/s4-1-lp-*.json
```
