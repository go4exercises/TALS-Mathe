# Bauskripte: Leitprogramm Datenanalyse: Masszahlen

Leitprogramm zur Themenseite GF 4.3 (`grundlagen/g4-3-masszahlen.html`), gebaut am 24.12.2026 im Kapitelmuster, nach der unabhängigen Prüfung überarbeitet am 25.12.2026
(HOWTO-leitprogramme §4). Fünf Kapitel: Mittelwert, Median, Modus · Quartile und Quartilsdifferenz ·
Standardabweichung · Hilfsmittel und Plausibilität · Welche Masszahl passt? Ohne Rangliste-Grundlagen (4.1) und
ohne Boxplot (4.2). 235 Minuten, 5 bis 6 Lektionen.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/masszahlen.html` (Gerüst beim ersten Lauf aus `lineare-gleichungen.html`, danach aus der eigenen Seite; Inhalt hier; Clipzeiten aus den Drehbüchern; Sperrliste maschinell) | **ja**, nach jeder Änderung |
| `seite.js` | fünf Simulationen mit Aufgabenleiste (Ein Wert wandert · Hälften bilden · Abweichungstabelle · Tabelle mit Tippfehler · Löhne), 10 Übungstypen | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g4-3-lp-*.json` (Reihe «Daten zusammenfassen») und `feste-listen.json` | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |
| `kuerzen.py` | kürzt stille Szenenenden auf Sprechende + Nachlauf | einmal nach der Vertonung, danach wieder `wortzeiten.py` und `clips.py` |
| `pruef-sims.mjs` | löst jede Aufgabe der fünf Leisten (mit Gegenproben), prüft Anzeigen gegen python3-Werte, legt Bilder bei 360/1280/1600 px hell und dunkel ab | `node … http://127.0.0.1:<port> <bildordner>` |
| `pruef-sperre.mjs` | 20 000 Würfe je Übungstyp gegen die Sperrliste | `node … http://127.0.0.1:<port>` |
| `pruef-pdf.py` | rechnet jede Zahl aus `gesamttest.tex` und `bewertungspaket.tex` nach, Fehlerwerte und QUARTILE.INKL-Werte eingeschlossen | nach jeder Änderung an den `.tex` |
| `pruef-quartile.py` | vergleicht an jeder festen Liste «Median der Hälften» mit QUARTILE.INKL | nach neuen festen Listen |
| `pruef-plausibel.mjs` | Gegenprobe zur Übung «Kann das stimmen?»: 100 000 Würfe gegen die Schranken, die aus kleinstem Wert, grösstem Wert und \(n\) folgen | `node … http://127.0.0.1:<port> 100000` |
| `pruef-pixel.mjs` | klickt bei 360 und 1280 px jeden Pixel jedes Reglers an und löst jede Leistenaufgabe mit echten Mausklicks; verlangt mindestens 2 px je nötigem Reglerwert | `node … http://127.0.0.1:<port> [sim4,sim5]`, rund 10 Minuten |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/masszahlen/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py masszahlen`.

## Reihenfolge beim Bauen

```sh
python3 scripts/lp/masszahlen/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g4-3-lp-<name>
python3 scripts/lp/masszahlen/wortzeiten.py
python3 scripts/lp/masszahlen/clips.py                 # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g4-3-lp-<name>             # nur Kontrollclips
python3 scripts/build-clips.py           g4-3-lp-<name>
python3 scripts/build-lp-pdf.py masszahlen             # vor seite.py: die .tex-Listen gehen in die Sperrliste
python3 scripts/lp/masszahlen/seite.py                 # Clipzeiten, Sperrliste
```

Zeiten im Drehbuch stehen als Anker (`'@wort'`, `'@wort#2'`, `'@wort+0.6'`); hat Whisper ein Wort anders
geschrieben, wird zwischen den Nachbarn interpoliert (Liste «UNAUFGELOESTE ANKER» am Ende der Ausgabe von
`clips.py`). Stand 25.12.2026: 22 interpolierte Anker, alle gegen die Wortzeiten nachgesehen, grösste Abweichung
rund 0.6 s nach dem Wort.

Ein Anker trifft das erste Wort, das so **beginnt**: `'@Q'` trifft auch «Quartile», `'@sieben'` das «Sieben» am
Satzanfang. `ANKERLISTE=1 python3 scripts/lp/masszahlen/clips.py` druckt jeden Anker, der auf mehrere Wörter passt,
mit dem gewählten Wort im Zusammenhang — nach jeder Textänderung durchsehen (bei der Prüfung vom 25.12.2026 lagen
drei Anker auf dem falschen Wort).

Nur einzelne Szenen oder Fragen neu sprechen: `build-clip-ton.py g4-3-lp-<name> --szenen 4`, danach
`wortzeiten.py <name>`, `clips.py`, `kuerzen.py`, `wortzeiten.py <name>`, `clips.py`, `build-clips.py`;
`build-clip-fragen-ton.py g4-3-lp-<name> --fragen 2,3:frage,3:r1`. `kuerzen.py` übergeht Einblendungen ab 900 s
(`999` heisst «erscheint in dieser Szene nie»).

**Fragekasten:** Der Kasten des Abspielers beginnt bei 560 px und hat bis zum Bühnenrand 520 px. Das reicht für
zwei Zeilen Frage und zwei Zeilen Rückmeldung (oder eine und drei), wenn die drei Antworten in eine Reihe passen
(zusammen höchstens rund 40 Zeichen). Das Gegebene steht darum im Bild, nicht im Fragetext. Gemessen sind alle
160 Zustände (gestellt, jede falsche Antwort, richtig; 1600 und 390 px): grösste Unterkante 1051 px.

## Quartile: ein Verfahren, und wo die Tabellenkalkulation abweicht

Massgebend ist die Definition der Themenseite g4-3 (Block «Definition — Quartile»): **Median der Hälften**; bei
ungeradem \(n\) gehört der Median zu keiner Hälfte. Jede Quartilzahl in Seite, Clips, Übungen, Gesamttest und
Raster ist so gerechnet (`quart()` in `seite.py`/`clips.py`, `quartile()` in `seite.js`, `quart()` in `pruef-pdf.py`).

Die Themenseite nennt daneben `=QUARTILE.INKL(…)`. Diese Formel interpoliert linear am Platz \(1 + (n-1)\cdot p\)
und liefert im Allgemeinen andere Werte. Das Leitprogramm zeigt sie nur in Kapitel 4 und immer mit dem Hinweis,
dass das Programm anders rechnet; als Kontrolle der Handrechnung wird sie ausdrücklich ausgeschlossen
(Festhalten Kapitel 4, Bildlegende der Simulation 4, Aufgabe 4d, Kontrollclip Kapitel 4 Frage 4, Gesamttest G4e).
Die Quartilsdifferenz «mit Hilfsmitteln» bildet Kapitel 4 einmal als Differenz der beiden Formeln (Simulation 4,
Aufgabe 4a), mit demselben Vorbehalt und dem Rat, für das Verfahren des Leitprogramms die sortierte Spalte zu
halbieren (`=MEDIAN(B2:B12)`, `=MEDIAN(B13:B23)`).
Im Gesamttest steht das Verfahren in G1(b) und G3(a) in der Aufgabe; das Raster hat bei G1 und G3 je eine eigene
Zeile «Werte der Tabellenkalkulation».

`python3 scripts/lp/masszahlen/pruef-quartile.py` vergleicht beide Verfahren an jeder Strichpunkt-Liste ab vier
Zahlen (auch Teilstücke wie Hälften und Abweichungslisten). Die Datensätze, an denen im Leitprogramm wirklich
Quartile bestimmt werden:

| Datensatz | wo | Hand \(Q_1\) / \(Q_3\) | QUARTILE.INKL | gleich? |
|---|---|---|---|---|
| 0; 2; 2; 3; 6; 7; 8 (Lerngruppe) | Clip, Sim 2, Festhalten K2 | 2 / 7 | 2 / 6.5 | nein |
| 0; 2; 2; 3; 4; 6; 7; 8 (mit achter Person) | Clip, Sim 2 | 2 / 6.5 | 2 / 6.25 | nein |
| 2; 3; 3; 3; 4; 4; 5 (Lerngruppe B) | Clip K2 | 3 / 4 | 3 / 4 | ja |
| 3; 3; 4; 4; 4; 5; 5 (Lerngruppe C) | Clip K3 (nur s) | 3 / 5 | 3.5 / 4.5 | nein |
| 1; 3; 4; 4; 6; 8; 9; 11; 15 | Kontrollclip K2 | 3.5 / 10 | 4 / 9 | nein |
| 3; 5; 6; 8; 10 | Aufgabe 2c | 4 / 9 | 5 / 8 | nein |
| 8; 10; 12; 12; 15; 18; 20; 21; 25; 30; 42 | Aufgabe 2b | 12 / 25 | 12 / 23 | nein |
| 12; 12; 14; 15; 17; 18; 20 (Themenseite A1) | Festhalten K4, Kontrollclip K4 | 12 / 18 | 13 / 17.5 | nein — als Beispiel gezeigt |
| 18; 20; 22; 25; 27; 30; 31; 36 | Aufgabe 4d | 21 / 30.5 | 21.5 / 30.25 | nein — Thema der Aufgabe |
| Klasse, 22 Werte (B2:B23) | Clip K4, Sim 4, Aufgabe 4a (dort B9 = 70) | 3 / 5 | 3 / 5 | ja, für jeden Wert in B12 von 0 bis 80 und für B9 = 70 |
| 3500 … 4600; 25 000 (Löhne) | Clip K5, Sim 5 | 3800 / 4600 | 3900 / 4500 | nein |
| 2; 3; 3; 4; 5; 25 (Trinkgeld) | Aufgabe 5b (gefragt sind nur Mittelwert und Median) | 3 / 5 | 3 / 4.75 | nein |
| 0; 3; 3; 4; 5; 6; 7; 12 | Gesamttest G1 | 3 / 6.5 | 3 / 6.25 | nein — Rasterzeile |
| 2; 4; 4; 5; 7; 9; 11 | Gesamttest G3(a) | 4 / 9 | 4 / 8 | nein — Rasterzeile |
| 2; 4; 4; 5; 7; 9; 11; 30 | Gesamttest G3(b) | 4 / 10 | 4 / 9.5 | nein — Rasterzeile |

Alle übrigen Listen stehen in der Ausgabe des Skripts (Stand 25.12.2026: 55 Listen, 4 gleich, 51 verschieden).
Der typische Fehler «Median in beide Hälften mitgenommen» liefert bei **jedem ungeraden** \(n\) genau die
INKL-Werte (Aufgabe 2c: 5 / 8, Gesamttest G3(a): 4 / 8). Das Raster regelt es so: Massgebend sind die Zahlen, nicht
der vermutete Weg; als Fehlerart wird «Median mitgenommen» genannt, ausser der Rechenweg zeigt etwas anderes.

Die Simulation 4 zeigt die INKL-Werte der Klasse; dort stimmen beide Verfahren überein, die Bildlegende sagt, dass
das bei anderen Listen nicht so ist. Die Zufallsübungen «Quartile» und «Quartilsdifferenz» rechnen nur nach dem
Median der Hälften; der Übungstyp «Welche Formel?» fragt nach MITTELWERT, MEDIAN, MODUS.EINF, STABW.S, MAX und
ANZAHL — `QUARTILE.INKL` kommt dort nicht vor, weil die Formel nicht «das» \(Q_1\) des Leitprogramms liefert.

## Sperrliste

`seite.py` sammelt jede Strichpunkt-Liste (ab drei Zahlen) aus dem gebauten Seitentext samt `aria-label` der
Bilder, aus `bewertungspaket.tex` (dort stehen die Listen des Gesamttests in den Zeilen «Gegeben»; in
`gesamttest.tex` selbst trennt `\quad`, darum zählt die Ausgabe dort 0), aus der Themenseite, aus
`feste-listen.json` (Clips) und aus `ZUSATZ`. Schlüssel `li|<sortierte Werte>`, für den Typ «plausibel»
`pl|min|max`. Die Übungen würfeln neu, wenn ein Schlüssel getroffen wird; `pruef-sperre.mjs` weist es nach.
In `ZUSATZ` stehen auch die Liste des verlinkten TI-Clips (3; 4; 4; 5; 5; 6; 9), Aufgabe 4a und die Wurfweiten
von G2 (im `.tex` steht dort nur die Viererliste).

## Entscheide

- **Rang** wie in 4.1 (nicht «Position» wie auf der Themenseite 4.3; ein Satz im Festhalten von Kapitel 1 verbindet beides).
- **Standardabweichung** immer mit \(n - 1\) (`STABW.S`); `STABW.N` wird nur als Verwechslung genannt.
- **Taschenrechner:** nur der bestehende Clip `g4-3-ti30x-lagemasse` ist verlinkt (Listen über `data`, 1-Var; n, x̄, Med).
  Sx, Q1 und Q3 am TI-30X sind durch keinen Clip belegt und kommen nicht vor.
- **Spannweite** nur als Vergleich und als Obergrenze für \(s\) in der Plausibilitätsprobe; Boxplot und Ausreisserregel bleiben in 4.2.
- **MODUS.EINF** bei mehreren Modi: In Simulation 4 ist der Modus 4 für jeden Reglerwert eindeutig; das Festhalten sagt
  in einem Halbsatz, dass die Formel bei mehreren Modi nur einen nennt. *Nicht im Programm geprüft.*
- **ANZAHL** zählt nur Zahlen: Eine mit erfasste Überschrift fällt damit nicht auf, eine Summenzeile oder fehlende
  Werte schon. So steht es im Festhalten von Kapitel 4. *Nicht im Programm geprüft* (Verhalten nach der Dokumentation
  von Excel und LibreOffice Calc; am Gerät nachsehen, wenn die Formulierung enger werden soll).
- **Merkmale:** «ohne Reihenfolge» (nominal) → nur der Modus; lässt sich ordnen (T-Shirt-Grössen) → auch der Median;
  der Mittelwert braucht Zahlen. So in Festhalten 1, Tabelle Kapitel 5 und Clip Kapitel 5 — wie im Leitprogramm 4.1.
- **Quartile aus 4.2:** Kapitel 2 ruft das Verfahren in einem Satz auf und verweist auf `diagramme.html`; neu ist
  hier die Quartilsdifferenz als Streumass. Die Ausreisserregel \(1.5 \cdot \text{QD}\) steht als Ausblick in einem
  Satz der Kompetenzbox (mit Verweis auf die Themenseite 4.2), wird aber weder geübt noch getestet.
- **Übung «Kann das stimmen?»:** «kann stimmen» wird nur gewürfelt, wenn die Zahl sicher möglich ist (Mittelwert
  mindestens ein Zehntel der Spannweite vom Rand; \(s\) zwischen einem Fünftel und einem Drittel der Spannweite —
  die Schranken sind \(R/\sqrt{2(n-1)}\) und rund \(R/2\), bei \(n \ge 24\) also sicher eingehalten).
- **Simulation 5:** Regler in Schritten von 500 Fr., Ziele als Bereiche; bei schmalem Bildschirm steht jeder Regler
  in voller Breite unter seiner Beschriftung. `pruef-pixel.mjs` weist nach, dass jedes Ziel anklickbar ist.
- **Gesamttest:** G2 als Lückenaufgabe, G4 mit Fehlersuche, G5 an Kurierstrecken — bewusst anders gebaut als die
  Kapitelaufgaben und Kontrollfragen. G2(c) nennt «durch \(n - 1\)» in der Aufgabe. 5 Punkte je Aufgabe.
- **Farben:** Blau = Daten und betrachteter Wert, Orange = was mit Rängen arbeitet (Median, Quartile, QD),
  Grün = was mit allen Werten rechnet (Mittelwert, Abweichungen, s), Rot = Fehler und Ausreisser.
- **Übungsvorlagen:** `{x}` ist ein Eingabefeld. LaTeX im Muster darum als `\bar x`, nie `\bar{x}` — sonst ersetzt die
  Vorlage die Klammer durch das Feld (am 25.12.2026 so passiert und nur im Bild aufgefallen).
- Die Seite ist bis zum Eintragen durch den Hauptagenten unverlinkt; der Fuss ist leer, bis `build-seo.py` sie kennt.
