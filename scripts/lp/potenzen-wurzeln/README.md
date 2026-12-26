# Bauskripte: Leitprogramm Potenzen und Wurzeln

Leitprogramm zur Themenseite SP 1.2 (`schwerpunkt/s1-2-potenzen.html`), gebaut am 24./25.12.2026 im Kapitelmuster
(HOWTO-leitprogramme §4). Seitengerüst vom Leitprogramm Polynomfunktionen, Aufgabenleiste, Umformer und Übungsrahmen
vom Leitprogramm Zehnerpotenzen und Quadratwurzeln (`scripts/lp/zehnerpotenzen-quadratwurzeln/`). Es baut auf jenem
auf (GF 1.4) und wiederholt es nicht: Was GF 1.4 trägt (Zehnerpotenzen, die fünf Potenzgesetze mit ganzzahligen
Exponenten an einfachen Termen, Quadratwurzeln), steht im Vortest mit Verweis. Fünf Kapitel: Potenzterme mit
mehreren Basen und negativen Exponenten · n-te Wurzeln · rationale Exponenten · Wurzelterme · Hierarchie der
Operationen. Alles ohne Taschenrechner. 245 Minuten. Das ältere `leitprogramme/potenzen.html` bleibt unberührt.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/potenzen-wurzeln.html` (Inhalt hier, Clipzeiten aus den Drehbüchern); idempotent | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | drei Simulationen mit Aufgabenleiste (Kacheln am Bruchstrich, Faktor-Kette, Exponenten-Leiter), zwei Umformer (Wurzelterme, «Was zuerst?»), 11 Übungstypen, Liste `SPERRE` | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/s1-2-lp-*.json` (Reihe «Potenzen und Wurzeln») | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |
| `kuerzen.py` | schneidet die Stille am Szenenende und führt `dauer` nach | nach der Vertonung, vor `build-clips.py` |
| `szenenzeiten.py` | gibt je Clip die Prüfzeitpunkte für `.claude/tools/pruef-clip.mjs` aus | vor der Clip-Sichtung |
| `pruefe_sperre.mjs` | zieht alle festen Formelstücke aus Seite, Clips und den beiden `.tex` und würfelt jeden Übungstyp dagegen (`node … 20000`) | nach jeder neuen festen Aufgabe |
| `pruefe_roh.mjs` | liest jeden Leisten-, Umformer- und Übungstext ohne MathJax (roher Formelsatz wie `\gt 0\)\)` fällt `pruef-formelsatz.mjs` nicht auf), gibt Unsinn ein (`1/0`, `0/0`, Text) und schreibt alle Reglerstellungen als JSON (`node … 400 regler.json`, Server auf 8952) | nach jeder Änderung an `seite.js` |
| `pruefe_leiter.py` | rechnet die 816 Stellungen der Exponenten-Leiter und die 3500 der Faktor-Kette in `python3` nach (`python3 … regler.json`) | zusammen mit `pruefe_roh.mjs` |
| `bilder.mjs`, `bilder-sims.mjs` | Bildschirmfotos der Seite und der Simulationen an den Reglerenden (Vorschau-Server nötig) | zur Sichtung |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/potenzen-wurzeln/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py potenzen-wurzeln`.

## Ton und Zeiten

In `clips.py` stehen Einblendungen und Bewegungsstützpunkte als Anker (`'@wort'`, `'@wort#2'`, `'@wort+0.6'`);
die Ankermaschine ist unverändert aus `scripts/lp/lineare-gleichungen/clips.py` (dort das README). Anker nie auf
Zahlwörter legen und nie auf Wörter, die Whisper bei dieser Stimme verhört («Kehrwert», «subtrahiert»,
«nichtnegative», «Nenner», «heisst»): `clips.py` listet sie am Schluss unter «Anker ohne Wortzeit» — die Liste muss
leer sein. `scripts/build-clips.py` nimmt genau einen Clipnamen je Aufruf.

```sh
python3 scripts/lp/potenzen-wurzeln/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        s1-2-lp-<name>            # oder --szenen 2,5
python3 scripts/lp/potenzen-wurzeln/wortzeiten.py <name>
python3 scripts/lp/potenzen-wurzeln/clips.py                       # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py s1-2-lp-kontrolle-<name>  # nur Kontrollclips
python3 scripts/lp/potenzen-wurzeln/kuerzen.py
python3 scripts/build-clips.py           s1-2-lp-<name>
python3 scripts/lp/potenzen-wurzeln/seite.py                       # Clipzeiten
```

`clips.py` behält die gemessene `dauer` einer Szene, solange ihr Name gleich bleibt. Darum **zuerst `clips.py`, dann
`--szenen`**, und bei einer Szene mit neuem Namen den ganzen Clip vertonen. Die Fragen werden nicht mit
Antwortmöglichkeiten vorgelesen: `wahl()` dreht die Reihenfolge der Optionen.

Eigene Bildhelfer in `clips.py`: `leiter()` (Faktor-Leiter: gleicher Faktor = gleich langer Schritt) und `bogen()`
(ein Schritt darauf). `MERKE()` setzt jede Zeile des Schlussbilds als eigenes Element mit 124 px Abstand —
Brüche und gebrochene Exponenten stossen in einer mehrzeiligen Notiz aneinander.

## Aus der Prüfung vom 25.12.2026

- **Klammern in den Formelsatz ziehen nie mit einer Ersetzung über JS-Zeichenketten.** In `seite.js` heisst der
  Schluss `\\)` (zwei Rückstriche); eine Ersetzung liess zehnmal `\)\)` stehen, und auf der Seite stand roh
  «\((x \gt 0)).». `pruefe_roh.mjs` findet das.
- **Exponenten-Leiter:** Hinter «=» steht nur Exaktes (ganze Zahl bis neun Stellen, reine Zehnerpotenz, `1/N`),
  alles andere hinter «≈» mit mindestens drei geltenden Ziffern (`naehe`, `zehner`, `wert` in `seite.js`).
- **Faktor-Kette:** Knöpfe «−0.1 / +0.1» neben dem Regler (100 Stufen auf rund 190 px waren 1–2 px je Ziel).
- **Formelkasten** der drei Simulationen hat unter 560 px eine feste Mindesthöhe (gemessen), sonst springt das Bild.
- **Eingaben:** `zahl()` weist `1/0` ab, `rel()` vergleicht nur endliche Zahlen. Ein ungekürzter Bruch gilt als
  richtig und bekommt den Hinweis «(Gekürzt: …)». Jede Übung merkt sich die letzten vier Aufgaben (`zuletzt`).
- **Sonderwert 4^(1/2):** 4 · ½ = 2 = √4 verdeckt den Fehler «Exponent als Faktor» — nicht als Beispiel für diese
  Regel und nicht in `hierarchie-rational` (Liste `W`).
- **Fragekasten setzt nur Text.** Wo die Frage einen Term mit Bruchexponent gibt, steht er als `geg()` auf der Bühne
  (ab 0 s, also beim Stellen sichtbar), die Fortsetzung der Zeile kommt mit `fo()`. Wer nur den angezeigten Fragetext
  ändert, gibt `wahl(…, alt='alter Text')` mit: An der Drehung der Optionen hängen die Tondateien `r0/r1/r2`.
- **Grenzen der Zufallsübungen («im Kopf rechenbar»):** `wurzel-n` Radikand höchstens 1000 oder reine Zehnerpotenz;
  `rational-wert` Basis höchstens 1000 oder 10 000, Ergebnis höchstens 1000.

## Simulationen

Die Erklärzeilen der Simulationen stehen als `<span class="sim-notiz">` im Formel-Kasten, nicht im SVG: SVG-Text
wird bei 360 px Breite zu klein. Die Exponenten-Leiter merkt sich in `merk.sechstel`, ob ein Sechstel-Exponent
eingestellt war; Merk-Objekte werden beim Aufgabenwechsel geleert, nicht neu zugewiesen.

## Umformer rechnen Terme, keine Gleichungen

Wie im Leitprogramm GF 1.4: Eine Aufgabe endet auf einem Endknoten mit `ende: 'Text'` und der Marke `L: 'ENDE'`
(sonst meldet `.claude/tools/pruef-umformer.mjs` eine Sackgasse). Die Knöpfe jedes Knotens werden fest gedreht.
Im Umformer «Was zuerst?» steht bewusst kein Turm \(3^{2^2}\): Dort gäben «von oben» und «von unten» dasselbe (81).

## Sperrliste der Übungen

Keine Zufallsübung darf eine feste Aufgabe des Leitprogramms würfeln. Liste `SPERRE` in `seite.js`, je Typ ein
Schlüssel (`te|…`, `kp|…`, `ge|…`, `wn|…`, `en|…`, `rw|…`, `es|…`, `er|op|p|q`, `wz|…`, `hr|…`, `tm|…`).
Gesperrt wird nur, was als Aufgabe gestellt ist (Clip-Beispiele und -Fragen, Festhalten, Aufgaben, Gesamttest, Leistenziele), keine Zwischenschritte — sonst bleiben einer Übung nur Randfälle.
**Neue feste Aufgabe = Eintrag in `SPERRE`**, danach `node scripts/lp/potenzen-wurzeln/pruefe_sperre.mjs 20000`:
Das Skript nennt fehlende Schlüssel wörtlich («Für SPERRE: …»).

## Festlegungen und Zweifel

- **Basis bei rationalen Exponenten:** \(a^{\frac{m}{n}}\) ist durchgehend nur für \(a \gt 0\) erklärt, die n-te
  Wurzel für \(a \geq 0\) als nichtnegative Zahl. Das Leitprogramm Potenz- und Wurzelfunktionen (SP 3.2) lässt bei
  ungeradem Wurzelexponenten negative Radikanden zu (\(\sqrt[3]{-8} = -2\)). Der Clip «Wurzelterme» zeigt, warum das
  für gebrochene Exponenten nicht trägt (\(\tfrac{1}{3} = \tfrac{2}{6}\)); für das Wurzelzeichen selbst bleibt der
  Unterschied zwischen den beiden Leitprogrammen bestehen und ist ein Entscheid der Lehrperson.
- **Die Themenseite definiert \(\sqrt[n]{a}\) nicht in einem eigenen Kasten**; die Definition hier folgt GF 1.4
  (Quadratwurzel) und verallgemeinert sie.
- **Weggelassen:** das Lernziel «exponentielles und lineares Wachstum vergleichen» der Themenseite (gehört zu
  SP 3.4), Logarithmen (SP 1.3), Graphen von Potenz- und Wurzelfunktionen (SP 3.2), Termstruktur als eigenes Thema
  (SP 1.1), der Taschenrechner (dafür der Clip `s1-2-ti30x-op` der Themenseite; hier wird alles ohne Hilfsmittel gerechnet).
- **Sachkontext im Gesamttest (G5):** drittes Gesetz von Kepler in der Form \(T = a^{\frac{3}{2}}\) (Jahre,
  Astronomische Einheiten), als gegebene Formel ohne Quellenangabe und ohne reale Planetendaten.
