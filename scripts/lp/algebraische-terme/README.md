# Bauskripte: Leitprogramm Algebraische Terme

Leitprogramm zur Themenseite GF 1.3 (`grundlagen/g1-3-algebraische-terme.html`), gebaut am 24.12.2026 im
Kapitelmuster (HOWTO-leitprogramme §4). Gerüst, Aufgabenleiste und Übungsgerüst stammen vom Leitprogramm
Lineare Gleichungen (`scripts/lp/lineare-gleichungen/`); der Umformer ist auf Terme umgebaut (siehe unten).
Fünf Kapitel: Zusammenfassen und Klammern auflösen · Klammer mal Klammer und binomische Formeln ·
Faktorisieren · Bruchterme: Definitionsmenge, kürzen, mal und durch · Bruchterme addieren und subtrahieren.
Alles ohne Taschenrechner.

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/algebraische-terme.html` (Gerüst aus der bestehenden Seite, Inhalt hier, Clipzeiten aus den Drehbüchern) | **ja**, nach jeder Änderung an `seite.py` oder `seite.js`, danach `python3 scripts/build-seo.py` |
| `seite.js` | Termkern (lesen, vergleichen, setzen), Term-Umformer mit Wertprobe (Kapitel 1–5), Flächenmodell (Kapitel 2) mit Aufgabenleiste, 12 Übungstypen | wird von `seite.py` eingebunden |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g1-3-lp-*.json` (Reihe «Terme umformen») | **ja** — rettet die gemessenen `dauer` |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips mit faster-whisper → `wortzeiten.json` | nach jeder (Teil-)Vertonung |
| `kuerzen.py` | schneidet die Stille am Szenenende weg, ohne neuen Ton (setzt `dauer` und die MP3 neu zusammen) | nach einer Vertonung und nach `clips.py`, wenn Anker verschoben wurden; danach `build-clips.py` und `seite.py` |
| `pruefe_sperre.mjs` | gleicht die Zufallsübungen mit allen festen Termen ab (Seite, Clips, `.tex`) — 20 000 Würfe je Typ | **ja**, nach jeder neuen festen Aufgabe |
| `dump.mjs` | liest im Browser alle Umformer-Knoten und je Übungstyp 300 Zufallsaufgaben aus (JSON) | wird von `pruefe_terme.py` gebraucht |
| `pruefe_terme.py` | rechnet alles mit `fractions.Fraction` nach: Umformer-Knoten, Musterfelder, Definitionsmengen, Übungen samt Fehlerkandidaten, feste Rechnungen der Seite, der Clips und der PDFs (Listen `FEST`, `ZAHLEN`, `DMENGEN`) | **ja**, nach jeder inhaltlichen Änderung; Schlusszeile «ALLE TERME NACHGERECHNET» |

Gesamttest und Bewertungspaket: `downloads/leitprogramme/algebraische-terme/*.tex`, gebaut mit
`python3 scripts/build-lp-pdf.py /algebraische-terme/`.

## Der Termkern (seite.js)

`lies(text)` liest einen Term wie `3x(2x+3)`, `(x^2-9)/(x+3)^2` oder `a/b : c/d` und liefert `{baum, w}`.
`w = {z, n}` ist der Wert als Bruch zweier Polynome; ein Polynom ist ein Objekt Monom → Koeffizient (Schlüssel
wie `a2,x1`). `gleich(u, v)` vergleicht exakt über Kreuz (z₁·n₂ = z₂·n₁) — kein Einsetzen von Zufallszahlen.
Die **Form** prüfen eigene Funktionen am Baum: `summenform` (keine Klammer mehr, jeder Summand ausgerechnet —
`monomFertig`: höchstens eine Zahl, jede Variable einmal, also weder `2·4` noch `3x·3x` noch `(3x)^2` — und
zusammengefasst), `produktform` (Anzahl nicht konstanter Faktoren gegen das Soll, Zahlfaktor und Brüche in der
Klammer), `bruchPruefen` (gleichwertig, Zähler = ± Sollzähler, also gekürzt, und Zähler wie Nenner fertig:
`teilFertig` — Summe in Summenform oder Produkt solcher Summen). `tx()`/`mx()` setzen Termtext in LaTeX (`\dfrac`, der Doppelpunkt bleibt).
`num()` rechnet einen Term für eine Zahl exakt aus; `null` heisst «nicht definiert» (Wertprobe in Kapitel 4).

## Der Term-Umformer

Eine Aufgabe ist ein Graph aus Knoten: `{t, frage, w: [[Knopf, Ziel | '!Fehler' | '?Umweg', Regel, Hinweis]],
feld: {…}, L: 'T'}`. `t` ist der Term der Zeile, `w` die wählbaren Schritte. Ein Ziel, das mit `!` beginnt, ist
ein Denkfehler (rote Rückmeldung, kein Schritt), mit `?` ein erlaubter, aber ungünstiger Weg (gelber Hinweis).
Ein Knoten mit `feld` verlangt eine Eingabe; die Erzeuger dafür: `TF(soll, form, nach, o)` (Term), `BF(Z, N,
nach, o)` (Bruch mit Zähler- und Nennerfeld), `DF([…], nach)` (ausgeschlossene Zahlen), `ZF(r, s, summe,
produkt, nach)` (Zahlenpaar des Zweiklammersatzes).

- **Endknoten tragen `L: 'T'`** — das ist die Schnittstelle von `.claude/tools/pruef-umformer.mjs`, das alle
  Wege abläuft. Die Ankunft dort schliesst die Aufgabe ab.
- **Platzhalter im Muster eines Feldes ist `«f»`**, nicht `{f}`: Geschweifte Klammern kommen in LaTeX vor
  (`\mathbb{R}`) und würden als Feld gelesen.
- **Wertprobe:** Der Regler (−6 … 6, Vorgabe 4) setzt eine Zahl in den Ausgangsterm und in die letzte Zeile
  ein. Gleiche Werte bei jeder Zahl zeigen die Äquivalenz; bei Bruchtermen erscheint «nicht definiert».
  Hat eine Aufgabe ein Feld für die Definitionsmenge (`DF`, Merkmal `istD`), bleibt der Regler gesperrt, bis
  dieses Feld gelöst ist — sonst liesse sich D am Regler ablesen.

## Zeiten im Drehbuch: Anker statt Sekunden

In `clips.py` stehen Einblendungen und Bewegungsstützpunkte als Anker: `'@Rechteck'` (erstes Wort des
Sprechertexts, das so beginnt), `'@also#2'` (zweites), `'@gibt+0.7'` (versetzt). Ohne Wortzeiten (neuer Text)
wird geschätzt; nie auf Zahlwörter ankern (Whisper schreibt sie als Ziffern). Darum:

```sh
python3 scripts/lp/algebraische-terme/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/build-clip-ton.py        g1-3-lp-<name>            # oder --szenen 2,5
python3 scripts/lp/algebraische-terme/wortzeiten.py <name>
python3 scripts/lp/algebraische-terme/clips.py                     # Anker auf den neuen Ton
python3 scripts/build-clip-fragen-ton.py g1-3-lp-<name>            # nur Kontrollclips
python3 scripts/lp/algebraische-terme/kuerzen.py <name>            # Stille am Szenenende weg (kein neuer Ton)
python3 scripts/build-clips.py           g1-3-lp-<name>
python3 scripts/lp/algebraische-terme/seite.py                     # Clipzeiten
```

## Bilder in den Clips

Alle Bilder sind `figuren` in einem Fenster 10 × 10 ohne Achsen (`W10`), gebaut mit `RE` (Rechteck), `TX`
(Text), `ST` (Strecke) und `bild(…)`. `weg(zeiten, werte, form)` macht aus einer Grösse (Länge von x, Breite
von b) die Stützpunkte einer Bewegung; `flaeche4` zeichnet das Rechteck (x + r)(x + s) aus vier Teilen.
Farben wie auf der Seite: Blau = x bzw. a (Farbe 1), Orange = Zahlen bzw. b (2), Grün = gemischte Teile und
Ergebnis (3), Rot = Fehler und ausgeschlossene Stellen (4), Tinte = Gegebenes (5). In den Formeln: `\fb` =
orange (was sich gerade ändert), `\fc` = grün (Ergebnis), `\fd` = rot (Fehler). Kontrollfragen zeigen im Bild
nur das Gegebene; die Auflösung (Teilflächen, feinere Teilung) erscheint erst in der Antwortszene.

## Sperrliste der Übungen

`SPERRE` in `seite.js` nennt alle festen Terme aus Clips, Umformer, Kapitelaufgaben, Vortest und Gesamttest.
Eine Zufallsübung würfelt neu, wenn ihr Aufgabenterm denselben **Wert** hat wie einer davon — unabhängig vom
Namen der Variablen (`aufX`). Neue feste Aufgabe → `node scripts/lp/algebraische-terme/pruefe_sperre.mjs`: Das
Skript liest alle Formeln der gebauten Seite, der Drehbücher und der `.tex`, würfelt je Typ 20 000-mal und
nennt die Terme, die in `SPERRE` fehlen (Zeile «Für SPERRE: …»); eintragen, `seite.py`, nochmals. Es zeigt auch,
wie viele verschiedene Aufgaben ein Typ hat und wie oft die häufigste kommt.

## Prüfen

```sh
python3 scripts/lp/algebraische-terme/pruefe_terme.py                    # braucht Playwright (dump.mjs)
node .claude/tools/pruef-umformer.mjs leitprogramme/algebraische-terme.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/algebraische-terme.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/algebraische-terme.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/algebraische-terme.html
node .claude/tools/pruef-fragen.mjs clips/g1-3-lp-kontrolle-<name>.html
node scripts/lp/algebraische-terme/pruefe_sperre.mjs                     # Sperrliste, 20 000 Würfe je Typ
```
