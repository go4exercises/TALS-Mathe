# Bauskripte: Leitprogramm Zehnerpotenzen und Quadratwurzeln

Leitprogramm zur Themenseite GF 1.4 (`grundlagen/g1-4-zehnerpotenzen-quadratwurzeln.html`), gebaut am 24.12.2026 im
Kapitelmuster (HOWTO-leitprogramme §4). Löst das ältere, ausgeblendete Leitprogramm `leitprogramme/potenzen.html`
(klassisches Format) ab; jenes bleibt als Datei unverändert. Gerüst (Aufgabenleiste, Umformer, Übungsrahmen) vom
Leitprogramm Lineare Gleichungen (`scripts/lp/lineare-gleichungen/`). Fünf Kapitel: Zehnerpotenzen und
wissenschaftliche Notation · Potenzgesetze · Quadratwurzeln · Wurzelgesetze · Hierarchie der Operationen.
Alles ohne Taschenrechner (RLP 1.4: «auch ohne Hilfsmittel»). 245 Minuten.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/zehnerpotenzen-quadratwurzeln.html` (Gerüst aus der bestehenden Seite, Inhalt hier, Clipzeiten aus den Drehbüchern) | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | vier Simulationen mit Aufgabenleiste (Stellentafel, Faktor-Kacheln, Quadrat einschachteln, Quadrat zerlegen), Umformer «Was zuerst?» (Kapitel 5), 11 Übungstypen | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g1-4-lp-*.json` (Reihe «Zehnerpotenzen und Quadratwurzeln») | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/zehnerpotenzen-quadratwurzeln/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py /zehnerpotenzen-quadratwurzeln/`.

## Ton und Zeiten

In `clips.py` stehen Einblendungen und Bewegungsstützpunkte als Anker (`'@wort'`, `'@wort#2'`, `'@wort+0.6'`);
die Ankermaschine ist unverändert aus `scripts/lp/lineare-gleichungen/clips.py` (dort das README). Anker nie auf
Zahlwörter legen. `scripts/build-clips.py` nimmt genau einen Clipnamen je Aufruf.

```sh
python3 scripts/lp/zehnerpotenzen-quadratwurzeln/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g1-4-lp-<name>            # oder --szenen 2,5
python3 scripts/lp/zehnerpotenzen-quadratwurzeln/wortzeiten.py <name>
python3 scripts/lp/zehnerpotenzen-quadratwurzeln/clips.py          # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g1-4-lp-<name>            # nur Kontrollclips
python3 scripts/build-clips.py           g1-4-lp-<name>
python3 scripts/lp/zehnerpotenzen-quadratwurzeln/seite.py          # Clipzeiten
```

`clips.py` behält die gemessene `dauer` einer Szene, solange ihr Name gleich bleibt — auch bei neuem Sprechertext,
denn `build-clip-ton.py --szenen` braucht die alte Dauer, um das alte Stück aus der Spur zu schneiden. Darum
**zuerst `clips.py`, dann `--szenen`** (nie umgekehrt), und bei einer Szene mit neuem Namen den ganzen Clip vertonen.
Die Fragen werden nicht mit Antwortmöglichkeiten vorgelesen (`sprich` ohne Aufzählung): `wahl()` dreht die
Reihenfolge der Optionen, eine vorgelesene Aufzählung stünde sonst anders da als im Bild.

## Der Umformer in Kapitel 5 rechnet Terme, keine Gleichungen

Der Umformer des Vorbilds endet auf einer Lösungsmenge (`L`). Hier endet eine Aufgabe auf einem Endknoten mit
`ende: 'Text'`; er trägt zusätzlich die Marke `L: 'ENDE'`, weil `.claude/tools/pruef-umformer.mjs` einen Knoten ohne
`w`, `feld` und `L` als Sackgasse meldet. Ausgewertet wird `L` nie (`ende` geht vor). Die Knöpfe jedes Knotens werden
fest gedreht (`gedreht()`), damit die richtige Wahl nicht immer zuvorderst steht.

## Sperrliste der Übungen

Keine Zufallsübung darf eine feste Aufgabe des Leitprogramms würfeln (Clips, Simulationen, Umformer,
Kapitelaufgaben, Vortest, Gesamttest, Beispiele im Festhalten): Liste `SPERRE` in `seite.js`, je Typ ein Schlüssel
(`ws|Ziffern|n`, `pe|op|n|m`, `wr|…`, `ww|…`, `es|n`, `tw|N`, `wp|…`, `nr|k|a`, `hi|Vorlage|Zahlen`, `mq|…`).
**Neue feste Aufgabe = Eintrag in `SPERRE`.**

Abgleich von Hand reicht nicht (Prüfung 24.12.2026): Die Schlüssel lassen sich aus den Formeln in `seite.py`,
`seite.js` (Simulationen, Umformer), `clips.py` und den beiden `.tex` ableiten und mit der Liste vergleichen.
Bewusst nicht gesperrt sind Quadratwurzeln, die nur als Zwischenschritt vorkommen (`ww|g|…`: sonst blieben von 18
Werten 5), und Radikanden aus Teilwurzel- oder Produktaufgaben als Einschachtel-Aufgabe (`es|…`).
In `hierarchie-wert` ist die quadrierte Basis mindestens 3 — bei Basis 2 gäbe «hoch 2 = mal 2» das richtige Ergebnis.

## Farben — eine Farbe, eine Bedeutung

1 blau = Basis, Mantisse, erste Potenz, Seite · 2 orange = Exponent, zweite Potenz, Teilquadrat ·
3 grün = Ergebnis, Ziel · 4 rot = Fehler · 5 Tinte = neutral.
Rot steht nur auf Falschem: eine Fehlerzeile wird als Ungleichung geschrieben (\(\sqrt{9 + 16} \neq \sqrt{9} + \sqrt{16}\)),
nie als richtige Gleichung in Rot. In Kapitel 5 markiert Orange im Clip die Stelle, die als Nächstes gerechnet wird
(dort gibt es keine Exponenten-Rolle zu unterscheiden).

## Bewusst anders als die Themenseite

- **Einschachteln Stelle für Stelle** statt durch Halbieren (Animation «Einschachteln» der Themenseite): So entsteht
  die Dezimalzahl direkt, und die Simulation braucht einen Regler je Stelle. Im Festhalten sind beide genannt.
- Von W0–W9 stehen nur Produktwurzel, Quotientenwurzel und \((\sqrt{a})^2 = a\) im Festhalten; Wurzeln als Potenzen
  mit Bruchexponent, n-te Wurzeln, der Nenner mit einer Summe, Engineering-Notation und der Taschenrechner bleiben
  auf der Themenseite.

## Auffälligkeiten in der Themenseite (gemeldet, nicht geändert)

- Abschnitt Irrationalität: «Wurzeln aus Zahlen, die keine perfekten Quadrate sind, sind irrational» — stimmt nur
  für natürliche Zahlen (\(\sqrt{0.36} = 0.6\)). Das Leitprogramm schreibt «aus natürlichen Zahlen».
- Mini-Check zum Vergleichen: «zuerst der Exponent» ohne die Bedingung «positiv und normiert».

- Der Mini-Check zur wissenschaftlichen Notation nennt die Mantisse \(m\) und schreibt \(1 \leq m <\) …, die
  Definition darüber \(a\) mit \(1 \leq |a| < 10\).
- Abschnitt Hierarchie, Warnkasten: «Diesen Unterschied prüfen Taschenrechner unterschiedlich aus» — gemeint ist
  wohl «werten … unterschiedlich aus».

## Prüfen

```sh
python3 .claude/skills/preflight/preflight.py leitprogramme/zehnerpotenzen-quadratwurzeln.html
node .claude/tools/render-check.mjs    leitprogramme/zehnerpotenzen-quadratwurzeln.html
node .claude/tools/pruef-uebungen.mjs  leitprogramme/zehnerpotenzen-quadratwurzeln.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/zehnerpotenzen-quadratwurzeln.html 60
node .claude/tools/pruef-leiste.mjs    leitprogramme/zehnerpotenzen-quadratwurzeln.html
node .claude/tools/pruef-umformer.mjs  leitprogramme/zehnerpotenzen-quadratwurzeln.html
node .claude/tools/pruef-fragen.mjs    g1-4-lp-kontrolle-zehnerpotenzen g1-4-lp-kontrolle-potenzgesetze g1-4-lp-kontrolle-wurzel g1-4-lp-kontrolle-wurzelgesetze g1-4-lp-kontrolle-hierarchie
SP=<Ordner> node .claude/tools/pruef-clip.mjs clips/g1-4-lp-<name>.html <sekunden…>
```
