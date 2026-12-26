# Leitprogramm «Prismen und Zylinder» (SP 4.2a) — Bauskripte

Seite: `leitprogramme/prismen-zylinder.html` · Themenseite: `schwerpunkt/s4-2a-prismen-zylinder.html` ·
Clips: `clips/s4-2a-lp-*.json` (zehn, alle `"probe": true`) · PDFs: `downloads/leitprogramme/prismen-zylinder/`.
Gebaut am 26.12.2026 nach `HOWTO-leitprogramme.md`; Gerüst, Aufgabenleiste und Übungen wie im Leitprogramm
Logarithmen (`scripts/lp/logarithmen/`). Alles hier wird von Hand gepflegt; die Seite, die Clip-Seiten und die PDFs
sind erzeugt.

## Dateien

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Texte, Aufgaben, Festhalten, Planungskommentar; setzt `teile/*.js` und die Sperrliste ein |
| `teile/1-kern.js` | Helfer, Raumkern (Sicht, Prisma, Sichtbarkeit, Netz), Zeichenfläche, Aufgabenleiste |
| `teile/2-sims.js` | die fünf Simulationen samt Leistenaufgaben |
| `teile/3-uebungen.js` | 13 Übungstypen mit Rückmeldung und Fehlerdiagnose |
| `raum.py` | derselbe Raumkern in Python, für die Clip-Figuren |
| `clips.py` | schreibt die zehn Drehbücher (`clips/s4-2a-lp-*.json`) |
| `wortzeiten.py` → `wortzeiten.json` | misst mit faster-whisper, wann jedes Wort gesprochen wird (Anker `@wort`) |
| `kuerzen.py` | schneidet die Stille am Szenenende weg, ohne neu zu sprechen |
| `szenenzeiten.py` | zeigt Szenenstarts und -dauern eines Clips |
| `fest.json` | alle festen Aufgaben und Beispiele als Schlüssel der Übungen, je mit Fundort (Sperrliste) |
| `zahlen.py` | rechnet jede Zahl aus Seite, Clips und PDFs nach und prüft, dass sie dort so steht |
| `pruefe_sperre.mjs` | würfelt 20 000-mal je Übungstyp gegen `fest.json`, mit Gegenprobe ohne Sperrliste; zählt Würfe, in denen ein benannter Denkfehler die richtige Zahl liefert (muss 0 sein, Gegenprobe ohne Filter > 0); `--dump` schreibt alle würfelbaren Aufgaben |
| `pruefe_fest.py` | liest die Zahlengruppen der festen Aufgaben aus Seite, Clips, Gesamttest, Themenseite (samt TI-30X-Clip und Druckseiten) und Leitprogramm Raumgeometrie und gleicht sie mit `fest.json` ab; `--nachtragen` ergänzt |
| `sims.mjs` | Bilder der Simulationen (Start, Regler an beiden Enden, jede Leistenaufgabe) |
| `seitenbilder.mjs` | ganze Seite bei 360/1280/1600 px, hell und dunkel, dazu Bedienproben |
| `klick.mjs` | Klickfrage (Trog) mit echten Tipps **im Leitprogramm** (eingebettete Bühne), 390 und 1600 px; Tipps aus `klickpunkte.json` (schreibt `clips.py`) |
| `kasten.mjs` | Fragekasten jedes Kontrollclips in jedem Zustand: in der Bühne, überdeckt nichts |

## Bauen

Seite (nach jeder Änderung an `seite.py`, `teile/` oder `fest.json`):

    python3 scripts/lp/prismen-zylinder/seite.py

Clips — Reihenfolge einhalten; `build-clips.py` **immer mit Namen**, weil `clips.json` und `clips.html` geteilt sind:

    export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
    python3 scripts/lp/prismen-zylinder/clips.py                 # Drehbücher
    python3 scripts/build-clip-ton.py s4-2a-lp-<name>            # nur bei geändertem Sprechertext
    python3 scripts/lp/prismen-zylinder/wortzeiten.py            # mit dem System-python3 (ruft die whisper-venv selbst)
    python3 scripts/lp/prismen-zylinder/clips.py                 # Anker auf die gemessenen Wörter
    python3 scripts/build-clip-fragen-ton.py s4-2a-lp-kontrolle-<name>
    python3 scripts/lp/prismen-zylinder/kuerzen.py               # Stille am Szenenende
    python3 scripts/lp/prismen-zylinder/clips.py
    python3 scripts/build-clips.py s4-2a-lp-<name>
    python3 scripts/lp/prismen-zylinder/seite.py                 # Laufzeiten auf den Clipkarten

`clips.py` meldet Anker, die es in der Messung nicht findet («geschätzt») — das muss leer bleiben. Mit
`ANKER=1 python3 …/clips.py` listet es zu jedem Anker das gehörte Wort und die Zeit: so fällt auf, wenn ein Anker
ein früheres, ähnliches Wort trifft («Zusammen» → «zusammengesetzt»); dann `@Wort#2`.
Whisper schreibt Zahlen als Ziffern; `passt()` gleicht Zahlwörter darum mit Ziffern ab.

PDFs:

    python3 scripts/build-lp-pdf.py prismen-zylinder

## Prüfen

    python3 scripts/lp/prismen-zylinder/zahlen.py                         # ALLE ZAHLEN STIMMEN
    python3 .claude/skills/preflight/preflight.py leitprogramme/prismen-zylinder.html
    node .claude/tools/render-check.mjs leitprogramme/prismen-zylinder.html
    node .claude/tools/pruef-uebungen.mjs leitprogramme/prismen-zylinder.html 1000
    node .claude/tools/pruef-formelsatz.mjs leitprogramme/prismen-zylinder.html 60
    node .claude/tools/pruef-leiste.mjs leitprogramme/prismen-zylinder.html
    node .claude/tools/pruef-fragen.mjs s4-2a-lp-kontrolle-<name> …
    SP=<ordner> node .claude/tools/pruef-clip.mjs clips/s4-2a-lp-<name>.html <sekunden …>
    # die folgenden brauchen den Vorschau-Server: python3 -m http.server 8960 (im Repo-Root)
    node scripts/lp/prismen-zylinder/pruefe_sperre.mjs 20000
    node scripts/lp/prismen-zylinder/sims.mjs <ordner> [breite] [dunkel]
    node scripts/lp/prismen-zylinder/seitenbilder.mjs <ordner>
    node scripts/lp/prismen-zylinder/klick.mjs <ordner>
    node scripts/lp/prismen-zylinder/kasten.mjs [<ordner>]
    node scripts/lp/prismen-zylinder/pruefe_sperre.mjs --dump <wuerfe.json> && python3 scripts/lp/prismen-zylinder/pruefe_fest.py <wuerfe.json>

## Was man wissen muss

- **Nach der unabhängigen Prüfung (26.12.2026) geändert — nicht zurückbauen:**
  - *Runden:* eine Regel für Seite, Clips und Gesamttest. Was nicht aufgeht, auf zwei Dezimalen, Endnullen bleiben
    (150.80), Ton und Bild gleich; was aufgeht, genau (0.216 m³). Die Übungen melden «richtig gerechnet, aber zu grob
    gerundet» getrennt von «mit 3.14 gerechnet».
  - *Keine Zahlengleichheit im Beispiel:* kein Dreieck 6-8-10 oder 5-12-13 als Grundfläche (U = G), kein Zylinder
    r = 2 neben Mantel und Volumen (M = V), kein Würfel a = 6 (O = V = 216). Die Übungen verwerfen solche Würfe
    (`T.unsauber`, Schalter `SAUBER`); `pruefe_sperre.mjs` zählt nach.
  - *Klickfragen:* Der Spieler prüft das Ziel **vor** den Fallen und kennt nur Punkt oder Strecke mit Toleranz. Die
    Frage «Höhe des schiefen Prismas» ist darum eine Wahlfrage mit den Strecken p, q, u. Der Trog steht fast frontal:
    Ziel = Mitte des Trapezes mit Toleranz [dx, dy] (ein Rechteck), Falle = Strecke längs der Öffnung. Am Handy ist
    die Bühne im Leitprogramm 374 px breit (1 Einheit = 14.5 px) — gemessen wird eingebettet, nie an der Clip-Datei.
  - *Oberfläche aufeinanderstehender Körper* (Gesamttest G7): Beispiel im Festhalten 5, Aufgabe 5f, Übung
    «Zusammengesetzte Körper» (Arten `turmw`, `turmz`, zwei Felder V und O).
  - *Clips und Themenseite:* Die Clips rechnen Körper der Themenseite vor (A3a, A3c–e, A4, A5, A6); «Mehr dazu»
    verweist zum Üben nur auf A1, A2, A7.
  - *Sperrliste:* `fest.json` hat von Hand gepflegte und maschinell nachgetragene Einträge («maschinell: …»). Das
    Leitprogramm Raumgeometrie ist Quelle; ändert es sich, `pruefe_fest.py` neu laufen lassen.

- **Raumbild:** Parallelprojektion, x nach rechts, y nach hinten, z nach oben. Ein Prisma ist konvex; eine Kante ist
  verdeckt (gestrichelt), wenn keine ihrer beiden Flächen zum Betrachter zeigt. Der Zylinder ist ein Prisma mit vielen
  Ecken und geglättetem Mantel. Dieselbe Rechnung steht in `raum.py` und in `teile/1-kern.js` — wer eine ändert,
  ändert beide.
- **Netz:** Fläche 0 bleibt liegen, die übrigen klappen um ihre gemeinsame Kante auf; Grund- und Deckfläche hängen an
  Fläche 0. Der Blick dreht dabei von schräg nach frontal.
- **Sperrliste:** Die Übungen nennen ihre Aufgabe als Schlüssel aus Körper und Massen (`zyl:3,8`, `quader:2,3,4`
  sortiert, `dreieck:a,b,h`, `schief:G,s,v`, `rzyl:V,h` …). `fest.json` führt alle festen Aufgaben in dieser
  Schreibweise, mit Fundort; `seite.py` setzt die Liste ein. Neue feste Aufgabe (Clip, Festhalten, Leiste, Kapitel,
  Gesamttest) → dort eintragen, dann `seite.py` und `pruefe_sperre.mjs`. Die Liste ist von Hand zusammengetragen (ein
  Körper steht im Text in Worten); maschinell geprüft ist, dass keine ihrer Aufgaben gewürfelt wird und dass die
  Schlüssel greifen (Gegenprobe).
- **Leiste:** `aufl` erscheint nach dem ✓; Grössen, nach denen eine Aufgabe fragt, zeigt die Live-Zeile bis dahin als
  «?» (`verb`, `lv()`). Beim Aufgabenwechsel stellt die Leiste Regler, Schalter, Auswahl und Eingabefeld zurück.
- **Fragebild:** Im Kontrollclip steht während einer Frage nur das Gegebene im Bild. Bei der Klickfrage «Höhe»
  erscheint der rechte Winkel darum erst in der Auflösung.
- **Liter** immer als `\text{L}`; gerechnet wird mit der π-Taste, gerundet am Schluss, gerundete Werte mit «≈».
- **Nicht in diesem Leitprogramm:** Pyramide, Kegel, Stümpfe (4.2b), Kugel (4.2c), Ähnlichkeit im Raum (K3, steht auf
  4.2b), Mantel schiefer Körper, Dichte und Masse.
