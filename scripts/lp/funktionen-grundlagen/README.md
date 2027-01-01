# Bauskripte: Leitprogramm Funktionen: Grundlagen

| Datei | Zweck | laufen lassen? |
|---|---|---|
| `seite.py` | baut `leitprogramme/funktionen-grundlagen.html` aus einer Kapitelbeschreibung (Kopf und Grundskript werden aus der bestehenden Seite übernommen) | **ja** — für Änderungen an Text, Aufgaben, Kapitelaufbau |
| `seite.js` | Seitenskript: Koordinatensysteme, Aufgabenleiste, Simulationen sim1–sim5, Übungen mit Rückmeldung (`TYPEN`), Sperrliste in Normalform (`FEST_Q`, `FEST_E`, `FEST_L`, `FEST`), Minigrafen | wird von `seite.py` eingesetzt |
| `clips.py` | erzeugt die zehn Drehbücher `clips/g3-1-lp-*.json`; Anker `@wort` legen Einblendungen und Bewegungen auf das gesprochene Wort | **ja** — rettet die gemessenen `dauer`, wo Szenenname und Sprechertext gleich geblieben sind |
| `wortzeiten.py` | misst nach der Vertonung die Wortzeiten mit faster-whisper und schreibt `wortzeiten.json` | nach jeder neuen Vertonung, dann `clips.py` nochmals |
| `pruef-eigen.mjs` | löst jede Aufgabe der fünf Aufgabenleisten mit Zielwerten und würfelt je Übungstyp 20 000-mal und prüft jeden Wurf gegen eine eigene, unabhängige Aufstellung aller festen Aufgaben (`GESTELLT`) und gegen die Texte von Seite, Clips, Gesamttest und Themenseite `g3-1` | nach jeder Änderung an `seite.js` (braucht einen Server auf Port 8946) |

## Ablauf bei einer Änderung

```sh
python3 scripts/lp/funktionen-grundlagen/seite.py
python3 scripts/build-seo.py
python3 .claude/skills/preflight/preflight.py leitprogramme/funktionen-grundlagen.html
```

Änderungen **nur hier** machen, nicht direkt in der HTML-Datei — sonst überschreibt der
nächste Lauf sie. Ausnahme: der Kopf (`<style>`-Grundteil, SEO-Block) und der Footer, die
`seite.py` aus der Seite liest und stehen lässt.

Clips ändern: in `clips.py`, dann

```sh
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/funktionen-grundlagen/clips.py
python3 scripts/build-clip-ton.py        g3-1-lp-<name>   # wenn Sprechertext oder Szenen ändern
python3 scripts/build-clip-fragen-ton.py g3-1-lp-<name>   # nur Kontrollclips
python3 scripts/lp/funktionen-grundlagen/wortzeiten.py <name>
python3 scripts/lp/funktionen-grundlagen/clips.py          # Anker landen jetzt auf den gemessenen Wörtern
python3 scripts/build-clips.py           g3-1-lp-<name>
```

Anker nie auf ein Zahlwort legen (Whisper schreibt Zahlen als Ziffern), und `_anker` vergleicht
mit `startswith`: «@gleich» trifft auch «gleichsetzen». `clips.py` listet am Schluss jeden Anker,
der keine gemessene Wortzeit gefunden hat.

Laufzeiten auf den Clip-Karten (`ZEIT` in `seite.py`) nach jeder Vertonung nachführen (und, sobald
das Leitprogramm freigeschaltet ist, die Gesamtzeit auf dem Kärtchen in `leitprogramme.html`).

Gesamttest und Bewertungspaket: `downloads/leitprogramme/funktionen-grundlagen/*.tex`,
bauen mit `python3 scripts/build-lp-pdf.py funktionen-grundlagen`. Dort kein `\lt`/`\gt`.

## Regeln dieses Leitprogramms

- **Farben:** Blau = Funktion und Graph · Orange = Stelle \(x\), Definitionsmenge · Grün = Wert \(y\),
  Wertemenge, Waagrechte \(y = c\) · Rot = Gegenbeispiel, verbotene Stelle · Tinte/Grau = zweite Funktion.
- **Abgrenzung:** Vorgänger von «Lineare Funktionen» (3.2) und «Quadratische Funktionen» (3.3). Hier
  keine Steigung, kein Steigungsdreieck, kein Aufstellen von Geradengleichungen, kein Scheitelpunkt,
  keine Formen der Parabelgleichung. Geraden und Parabeln kommen nur als Beispiele für Funktionen vor.
- **Rechner:** Zum TI-30X Pro MathPrint steht nur, was `clips/g3-1-ti30x-wertetabelle.json` belegt
  (`table`, `1:Add/Edit Func`, Start, Step, Auto). Kein eigener Rechnerclip — die Seite verweist auf den bestehenden.
- **Sperrliste:** Jede feste Aufgabe (Clips, Rechnerclip, Simulationen mit Leistenzielen, Festhalten, Aufgaben,
  Gesamttest, seit 01.01.2027 auch Themenseite `g3-1` samt ihren Clips) ist in `seite.js` gesperrt — in Normalform, nicht in einer Schreibweise: Funktion ausmultipliziert
  (`Q:a,b,c`), quadratische Gleichung als \(x^2 + px + q = 0\) (`E:p,q`), Gerade (`L:m,b`), Geradenpaar, Definitionsmenge,
  Tabelle. Die Übungen würfeln daran vorbei und wiederholen nie die Aufgabe von eben. `pruef-eigen.mjs` prüft nicht
  gegen diese Liste, sondern gegen `GESTELLT` (zweite Aufstellung, aus den rohen Feldern des Wurfs gerechnet) und
  sucht jeden gewürfelten Term wörtlich in den festen Texten. Neue feste Aufgabe = Eintrag an beiden Orten.

## Prüfen

```sh
node .claude/tools/pruef-uebungen.mjs leitprogramme/funktionen-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/funktionen-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs   leitprogramme/funktionen-grundlagen.html
node .claude/tools/pruef-fragen.mjs   g3-1-lp-kontrolle-zuordnung g3-1-lp-kontrolle-darstellungen \
                                      g3-1-lp-kontrolle-definitionsmenge g3-1-lp-kontrolle-gleichung-sehen \
                                      g3-1-lp-kontrolle-schnittpunkte
node .claude/tools/render-check.mjs   leitprogramme/funktionen-grundlagen.html
node scripts/lp/funktionen-grundlagen/pruef-eigen.mjs      # Server: python3 -m http.server 8946
```

## Footer

Den Footer schreibt `scripts/build-seo.py`. Solange die Seite dort nicht eingetragen ist, bleiben
die FUSS-Marken leer (der Pre-Flight meldet es).
