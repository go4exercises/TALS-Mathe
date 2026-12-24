# Bauskripte: Leitprogramm Zahlen und Grundoperationen

Leitprogramm zur Themenseite GF 1.2 (`grundlagen/g1-2-zahlen-grundoperationen.html`), gebaut am 24.12.2026 im
Kapitelmuster (HOWTO-leitprogramme §4). Gerüst, Aufgabenleiste und Übungsgerüst stammen vom Leitprogramm
*Lineare Gleichungen* (`scripts/lp/lineare-gleichungen/`); der Umformer ist hier ein **Rechenweg** für Terme
(Kapitel 5). Fünf Kapitel: Zahlenmengen · Bruch, Dezimalzahl, Prozent und Runden · Ordnen und Intervalle ·
Vorzeichen und Betrag · Hierarchie der Operationen und Brüche. Alles ohne Taschenrechner; der bestehende
Rechner-Clip `g1-2-ti30x-grundrechenarten` ist am Ende von Kapitel 5 nur verlinkt.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/zahlen-grundoperationen.html` (Gerüst beim ersten Lauf aus `lineare-gleichungen.html`, danach aus der eigenen Seite; Inhalt hier, Clipzeiten aus den Drehbüchern) | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | Zahlengeraden-Helfer `Gerade()`, vier Simulationen (Kapitel 1–4) mit Aufgabenleiste, Rechenweg (Kapitel 5), 13 Übungstypen, kleine Zahlengeraden `svg.zgmini` | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g1-2-lp-*.json` (Reihe «Zahlen sehen») | **ja** — rettet die gemessenen `dauer` |
| `sperre.mjs` | gleicht die Sperrliste der Übungen maschinell gegen alle festen Texte ab (Seite, Clips, Gesamttest, Bewertungspaket) und weist mit 200 000 Würfen je Typ nach, dass keine feste Aufgabe würfelbar ist | nach jeder Änderung an einer festen Aufgabe |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/zahlen-grundoperationen/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py /zahlen-grundoperationen/`.

## Zeiten im Drehbuch: Anker statt Sekunden

Wie im Vorbild: `'@wort'`, `'@wort#3'`, `'@wort+0.7'`, `'@wort>'`. `sz()` legt Einblendungen und Bewegungen
auf die gemessene Wortzeit; schreibt Whisper ein Wort anders, wird zwischen den Nachbarn interpoliert (Liste
«interpoliert» am Ende der Ausgabe, Stand 24.12.2026: 25 Anker). Ohne Wortzeiten wird geschätzt. Reihenfolge:

```sh
python3 scripts/lp/zahlen-grundoperationen/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g1-2-lp-<name>
python3 scripts/lp/zahlen-grundoperationen/wortzeiten.py <name>
python3 scripts/lp/zahlen-grundoperationen/clips.py                 # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g1-2-lp-<name>             # nur Kontrollclips
python3 scripts/build-clips.py           g1-2-lp-<name>
python3 scripts/lp/zahlen-grundoperationen/seite.py                 # Clipzeiten
```

## Bilder in den Clips

Klasse `ZG` in `clips.py` baut eine Zahlengerade als `graf` ohne Achsenkreuz (Punkte, Ringe, Pfeile, Klammern,
Bänder). `rechts()` setzt sie in Kontrollclips neben die Frage, `breit()` bei den drei Klickfragen über die
ganze Breite darunter (Trefferfläche am Handy), `kette()` lässt eine Rechenkette Glied um Glied zum Wort erscheinen, `leiter()` zeichnet die vier Stufen der
Hierarchie, `streifen()` den Bruchstreifen. In Frageszenen erscheint alles ausser dem Gegebenen frühestens
1.0 s nach der Antwort (`sz` prüft das); das Fragebild zeigt nur, was die Frage nennt.

## Sperrliste der Übungen

Keine Zufallsübung darf eine feste Aufgabe des Leitprogramms würfeln (Clips, Simulationen, Rechenweg,
Kapitelaufgaben, Vortest, Gesamttest): Liste `SPERRE` in `seite.js`, je Typ ein Schlüssel (`zm|…` Zahl
einordnen, `um|p|q`, `ab|p|q`, `ru|Zahl|Stellen`, `ve|links|rechts` in beiden Reihenfolgen, `iv|a|b|zu|zu`,
`st|…`, `pk|…`, `bt|…`, `hi|…`, `bs|…`, `bp|…`).

Die Liste hat zwei Teile. Der obere ist von Hand gepflegt (nötig nur für ganze Zahlen in «Zahl einordnen» und für
Aufgaben, die nicht als Text dastehen). Den Block zwischen `SPERRE-AUTO:ANFANG` und `SPERRE-AUTO:ENDE` schreibt
`sperre.mjs` — seit der Prüfung vom 24.12.2026, die in der Handliste fehlende und falsch geschlüsselte Einträge
fand. **Nach jeder Änderung an einer festen Aufgabe** (Seite, Clip, `.tex`):

```sh
node scripts/lp/zahlen-grundoperationen/sperre.mjs --schreiben     # Block neu schreiben
python3 scripts/lp/zahlen-grundoperationen/seite.py
node scripts/lp/zahlen-grundoperationen/sperre.mjs                 # Nachweis: SPERRLISTE BESTANDEN
```

Das Skript zieht die Aufgaben über den Testhaken `window.__sperre` aus der gebauten Seite, normalisiert Term
und Text (Farbmakros, `\tfrac`, Leerraum, echtes Minus) und sperrt lieber zu viel als zu wenig: Steht ein Term
als Teil eines längeren da, ist er gesperrt. Sonderregeln: Umwandeln sperrt erst, wenn zwei der drei
Schreibweisen im selben Textstück stehen; Runden sperrt jede Dezimalzahl aus einem Textstück mit Rundungsbezug
(der Wurfraum ist dort zu gross für Stichproben). Stand 24.12.2026: gesperrter Anteil der Würfe zwischen 0.5 %
(Runden, Hierarchie) und rund 53 % (Umwandeln, Als Bruch — dort bleiben 78 bzw. 90 verschiedene Aufgaben).

## Farben — eine Farbe, eine Bedeutung

1 blau = erste Zahl (a, Zähler, linke Grenze, Start) · 2 orange = zweite Zahl (b, Nenner, rechte Grenze),
der Schritt, in Kapitel 5 der Teil, der zuerst gerechnet wird · 3 grün = Ergebnis (Ort, Menge, Abstand) ·
4 rot = Fehler · 5 Tinte = neutral.

## Notation

Mengen aufgezählt mit Strichpunkt, Intervalle mit nach aussen gedrehter Klammer für offene Grenzen
(`]a; b[`), im Bild dieselbe Klammer wie in der Schreibweise. Periode mit Überstrich. Dezimalpunkt.

## Prüfen

```sh
python3 .claude/skills/preflight/preflight.py leitprogramme/zahlen-grundoperationen.html
node .claude/tools/render-check.mjs    leitprogramme/zahlen-grundoperationen.html
node .claude/tools/pruef-uebungen.mjs  leitprogramme/zahlen-grundoperationen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/zahlen-grundoperationen.html 60
node .claude/tools/pruef-leiste.mjs    leitprogramme/zahlen-grundoperationen.html
node .claude/tools/pruef-umformer.mjs  leitprogramme/zahlen-grundoperationen.html
node scripts/lp/zahlen-grundoperationen/sperre.mjs
node .claude/tools/pruef-fragen.mjs    g1-2-lp-kontrolle-zahlenmengen g1-2-lp-kontrolle-darstellen g1-2-lp-kontrolle-intervalle g1-2-lp-kontrolle-vorzeichen g1-2-lp-kontrolle-hierarchie
SP=<Ordner> node .claude/tools/pruef-clip.mjs clips/g1-2-lp-<name>.html <sekunden…>
```

## Nach der Prüfung vom 24.12.2026

Zeiten: 10 + 35 + 40 + 40 + 40 + 50 + 25 = 240 min (Kapitel 5 von 45 auf 50). Gesamttest weiter 25 Punkte
(A 14, B 11), aber G3(b), G4(c), G5, G6(c), G7(b), G8(b), G8(c) neu gestellt. Kontrollfrage 4 in Kapitel 2
fragt 3.849 statt 3.85: «bei 5 aufrunden» steht erst im Festhalten danach. Neu gesprochen: nur
`kontrolle-darstellen` Szene «Frage 4» samt Fragetönen und die Frage von `kontrolle-intervalle` Frage 4.
