# Leitprogramm «Pyramiden, Kegel und Stümpfe» (SP 4.2b) — Bauskripte

Seite: `leitprogramme/pyramiden-kegel-stuempfe.html` · Themenseite: `schwerpunkt/s4-2b-pyramiden-kegel-stuempfe.html` ·
Clips: `clips/s4-2b-lp-*.json` (zehn, alle `"probe": true`) · PDFs: `downloads/leitprogramme/pyramiden-kegel-stuempfe/`.
Gebaut am 27.12.2026 nach `HOWTO-leitprogramme.md`; Gerüst, Aufgabenleiste, Übungen und Raumbilder wie im Leitprogramm
Prismen und Zylinder (`scripts/lp/prismen-zylinder/`). Alles hier wird von Hand gepflegt; die Seite, die Clip-Seiten
und die PDFs sind erzeugt.

## Dateien

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Texte, Aufgaben, Festhalten, Planungskommentar; setzt `teile/*.js` und die Sperrliste ein |
| `teile/1-kern.js` | Helfer, Raumkern (Sicht, Vieleck, Prisma, `spitz` für Pyramide/Kegel/Stumpf, Sichtbarkeit), Zeichenfläche, Aufgabenleiste |
| `teile/2-sims.js` | die fünf Simulationen samt Leistenaufgaben |
| `teile/3-uebungen.js` | 12 Übungstypen mit Rückmeldung und Fehlerdiagnose |
| `raum.py` | derselbe Raumkern in Python, für die Clip-Figuren |
| `clips.py` | schreibt die zehn Drehbücher (`clips/s4-2b-lp-*.json`) |
| `wortzeiten.py` → `wortzeiten.json` | misst mit faster-whisper, wann jedes Wort gesprochen wird (Anker `@wort`) |
| `kuerzen.py` | schneidet die Stille am Szenenende weg, ohne neu zu sprechen |
| `szenenzeiten.py` | zeigt Szenenstarts und -dauern eines Clips |
| `fest.json` | alle festen Aufgaben und Beispiele als Schlüssel der Übungen, je mit Fundort (Sperrliste, maschinell gefüllt) |
| `zahlen.py` | rechnet jede Zahl aus Seite, Clips und PDFs nach und prüft, dass sie dort so steht |
| `pruefe_sperre.mjs` | würfelt 20 000-mal je Übungstyp gegen `fest.json`, mit Gegenprobe ohne Sperrliste; zählt Würfe, in denen ein benannter Denkfehler die richtige Zahl liefert (muss 0 sein, Gegenprobe ohne Filter > 0); `--dump` schreibt jede würfelbare Aufgabe in eine Datei |
| `pruefe_fest.py` | liest die Zahlengruppen der festen Aufgaben aus Seite, Clips, Gesamttest, Themenseite (samt Clips und Druckseiten) und den Leitprogrammen des Vorwissens und gleicht sie mit `fest.json` ab; `--nachtragen` ergänzt |
| `sims.mjs` | Bilder der Simulationen (Start, Regler an beiden Enden, jede Leistenaufgabe) |
| `leisten.mjs` | löst jede Leistenaufgabe mit ihren Zielwerten: vorher offen, Gefragtes verborgen, danach ✓ |
| `seitenbilder.mjs` | ganze Seite bei 360/1280/1600 px, hell und dunkel, dazu Bedienproben (unsinnige Eingaben, Reglerenden) |

## Bauen

Seite (nach jeder Änderung an `seite.py`, `teile/` oder `fest.json`):

    python3 scripts/lp/pyramiden-kegel-stuempfe/seite.py

Clips — Reihenfolge einhalten; `build-clips.py` **immer mit einem Namen** (es nimmt nur einen; `clips.json` und
`clips.html` sind geteilt):

    export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
    python3 scripts/lp/pyramiden-kegel-stuempfe/clips.py                 # Drehbücher
    python3 scripts/build-clip-ton.py s4-2b-lp-<name>                    # nur bei geändertem Sprechertext
    python3 scripts/lp/pyramiden-kegel-stuempfe/wortzeiten.py            # mit dem System-python3 (ruft die whisper-venv selbst)
    python3 scripts/lp/pyramiden-kegel-stuempfe/clips.py                 # Anker auf die gemessenen Wörter
    python3 scripts/build-clip-fragen-ton.py s4-2b-lp-kontrolle-<name>
    python3 scripts/lp/pyramiden-kegel-stuempfe/kuerzen.py               # Stille am Szenenende
    python3 scripts/lp/pyramiden-kegel-stuempfe/clips.py
    python3 scripts/build-clips.py s4-2b-lp-<name>
    python3 scripts/lp/pyramiden-kegel-stuempfe/seite.py                 # Laufzeiten auf den Clipkarten

`clips.py` meldet Anker, die es in der Messung nicht findet («geschätzt») — das muss leer bleiben. Mit
`ANKER=1 python3 …/clips.py` listet es zu jedem Anker das gehörte Wort und die Zeit: so fällt auf, wenn ein Anker
ein früheres, ähnliches Wort trifft (`@dritte` traf «Drittel?», `@Seitenhöhe` das verhörte «Seitendreieck»); dann
`@Wort#2` oder ein anderes Wort. Whisper schreibt Zahlen als Ziffern; `passt()` gleicht Zahlwörter darum mit Ziffern
ab — Dezimalzahlen («sieben Komma sieben null») aber nicht: Darauf nie ankern, sondern auf «rund» davor.
Wer in einer Wahlfrage den **Fragetext** ändert, dreht damit die Reihenfolge der Antworten (`wahl()` dreht nach
einer Prüfsumme des Texts): danach `build-clip-fragen-ton.py` für diesen Clip neu.

PDFs:

    python3 scripts/build-lp-pdf.py pyramiden-kegel-stuempfe

`build-lp-pdf.py` liest die Ausgabe von latexmk als UTF-8 und bricht ab, wenn LaTeX eine Warnung mit Umlaut in
Latin-1 ausgibt («Underfull \hbox … Stützdreieck»). Dann den Absatz umformulieren, bis die Warnung weg ist.

## Prüfen

    python3 scripts/lp/pyramiden-kegel-stuempfe/zahlen.py                         # ALLE ZAHLEN STIMMEN
    python3 .claude/skills/preflight/preflight.py leitprogramme/pyramiden-kegel-stuempfe.html
    node .claude/tools/render-check.mjs leitprogramme/pyramiden-kegel-stuempfe.html
    node .claude/tools/pruef-uebungen.mjs leitprogramme/pyramiden-kegel-stuempfe.html 1000
    node .claude/tools/pruef-formelsatz.mjs leitprogramme/pyramiden-kegel-stuempfe.html 60
    node .claude/tools/pruef-leiste.mjs leitprogramme/pyramiden-kegel-stuempfe.html
    node .claude/tools/pruef-fragen.mjs clips/s4-2b-lp-kontrolle-<name>.html
    SP=<ordner> node .claude/tools/pruef-clip.mjs clips/s4-2b-lp-<name>.html <sekunden …>
    # die folgenden brauchen den Vorschau-Server: python3 -m http.server 8961 (im Repo-Root)
    node scripts/lp/pyramiden-kegel-stuempfe/pruefe_sperre.mjs 20000
    node scripts/lp/pyramiden-kegel-stuempfe/sims.mjs <ordner> [breite] [dunkel]
    node scripts/lp/pyramiden-kegel-stuempfe/leisten.mjs
    node scripts/lp/pyramiden-kegel-stuempfe/seitenbilder.mjs <ordner>
    node scripts/lp/pyramiden-kegel-stuempfe/pruefe_sperre.mjs --dump <wuerfe.json> && python3 scripts/lp/pyramiden-kegel-stuempfe/pruefe_fest.py <wuerfe.json>

## Was man wissen muss

- **Bezeichnungen wie auf der Themenseite:** Pyramide a, h, h_s (Seitenhöhe), s (Seitenkante); Kegel r, h,
  Mantellinie **m** (nicht s — s ist die Seitenkante der Pyramide), Öffnungswinkel w, Sektorwinkel α; Stumpf G₁/R
  unten, G₂/r oben, Höhe der fehlenden Spitze x; Faktor k.
- **Drei «Höhen», zwei Stützdreiecke:** h_s aus h und a/2, s aus h und d/2 — je mit der Begründung «h steht senkrecht
  auf der Grundfläche». Im Mantel steht h_s (bzw. m), im Volumen h. Jede Übung diagnostiziert die Verwechslung.
- **Raumbild:** Parallelprojektion, x nach rechts, y nach hinten, z nach oben. `spitz(G, h, q, z0)` gibt Pyramide
  (q = 0), Stumpf (0 < q < 1) oder Prisma; der Kegel ist eine Pyramide mit vielen Ecken und geglättetem Mantel.
  Dieselbe Rechnung steht in `raum.py` und in `teile/1-kern.js` — wer eine ändert, ändert beide.
- **Kleine Körper (Simulationen 1, 3, 5):** `gross(punkte, k)` vergrössert den Massstab, bis der Körper mindestens `MINB`
  Bildpunkte breit oder hoch ist; sonst liegen die Beschriftungen aufeinander. In Simulation 2 werden die Striche der Schichten mit
  ihrer Zahl dünner. In `clips.py` steht das «h» mit `hlinie()` in der Mitte der Höhenlinie.
- **Kegelmantel abrollen:** Der Mantel ist ein Fächer aus 48 Dreiecken; jeder Zwischenstand dreht die Dreiecke um
  ihre Mantellinie in die Ebene (Clip: `rollstand`/`abrollen` mit dem Umriss in Polarkoordinaten; Simulation 3:
  Regler «abrollen»). Der Sektorwinkel ist α = r/m · 360°; mit dem Öffnungswinkel w (an der Spitze des Kegels)
  wird er gern verwechselt — Rückmeldung in den Übungen «Sektor» und «Öffnungswinkel».
- **Sperrliste:** Die Übungen nennen ihre Aufgabe als Schlüssel aus Körper und Massen (`pyr:a,h`, `rpyr:b,a,h`,
  `pyrG:G,h`, `kegel:r,h`, `kegelV:V,h`, `sek:r,m`, `aehn:k,L,O,V`, `koepf:H,x,V`, `kV:V1,V2`, `kst:R,r,h`,
  `pst:a1,a2,h`). `fest.json` ist **maschinell gefüllt** (`pruefe_fest.py --nachtragen`): drei und mehr Zahlen einer
  Aufgabe in einem Fenster von 110 Zeichen; zwei Zahlen nur unmittelbar nacheinander und in der Reihenfolge der
  Aufgabe — sonst träfe jedes Zahlenpaar einer Rechnung, und die Hälfte aller Kegel wäre gesperrt. Texte über einen
  Stumpf sperren keinen Kegel und keine Pyramide. Der Typ «aehnlich» kennt rund 260 000 Aufgaben; darum würfelt
  `--dump` zwei Millionen Mal je Typ. Nach jeder Änderung an festen Aufgaben: Auszug, `--nachtragen`, `seite.py`,
  wiederholen, bis `pruefe_fest.py` grün ist; dann `pruefe_sperre.mjs`.
- **Der Auszug ist fest, nicht gewürfelt (Nacharbeit 27.12.2026):** `pruefe_sperre.mjs --dump` würfelt mit festem
  Zufall (mulberry32, feste Saat) und hält **jede Textvariante** eines Schlüssels fest (Radius oder Durchmesser, Höhe
  oder Seitenhöhe, Sektor mit Winkel oder mit Radius, Spitze oder Stumpf), «aehnlich» mit 8 Millionen Würfen, bis alle
  263 070 Schlüssel gefallen sind. Zwei Auszüge derselben Seite sind Zeichen für Zeichen gleich. Vorher hielt der
  Auszug je Schlüssel nur die zuerst gewürfelte Variante fest, und `pruefe_fest.py` meldete mit jedem Auszug andere
  fehlende Schlüssel. Port des Vorschau-Servers: Umgebungsvariable `PORT`, Vorgabe 8961 (alle `.mjs` hier).
- **Feste Körper ausdrücklich (seit der Behebung vom 27.12.2026):** Das Zahlengruppen-Verfahren verfehlt Körper, die
  nicht als würfelbare Zahlengruppe neben einem Stichwort stehen. `pruefe_fest.py` kennt darum zusätzlich die Tabelle
  `KOERPER` (von Hand: Zielkörper der Leistenaufgaben, Körper der Clips und Kontrollfragen, der Clips der Themenseite
  und des Gesamttests) und liest aus den Texten jede Zuweisung «a = …, h = …», «r = …, m = …», «R = …, r = …, h = …».
  `ableiten()` nennt zu jedem Körper die Schlüssel aller Übungen, die ihn stellen können (Pyramide a, h → `pyr:` und
  `pyrG:a²,h`; Kegel r, h → `kegel:` und, bei glatter Mantellinie, `sek:r,m`). **Wer eine Leistenaufgabe, eine
  Clipszene, eine Kontrollfrage oder den Gesamttest ändert, führt `KOERPER` nach**, dann `--dump`, `pruefe_fest.py
  --nachtragen`, `seite.py`, `pruefe_sperre.mjs 20000`. `fest.json` enthält nichts von Hand: Sie lässt sich leeren
  und ganz neu füllen.
- **`clips.py` ist die einzige Quelle der Drehbücher** und wird direkt gepflegt. Nach einer Änderung am Sprechertext
  nur die betroffenen Szenen neu vertonen (`build-clip-ton.py <clip> --szenen 2,3`, Zählung ab 1; Fragen:
  `build-clip-fragen-ton.py <clip> --fragen 4`), dann `wortzeiten.py <name>`, `clips.py`, `kuerzen.py`, `clips.py`,
  `build-clips.py` je Clip. Den Bildtext einer Frage nicht ändern: Aus ihm wird die Reihenfolge der Antworten
  gebildet, und die Tondateien der Rückmeldungen hängen daran.
- **Gesamttest:** 25 Punkte (seit 27.12.2026, G7 (b) mit zwei Zeilen), rund 40 Minuten, sieben Aufgaben; G2 (Begründung des Drittels), G3d, G4a (rückwärts mit
  dritter Wurzel), G6 (Pyramidenstumpf) und G7b sind anders gebaut als die Aufgaben der Seite. Hilfsmittel: ein
  eigenes Formelblatt, keine «Formelsammlung» (die der Site enthält weder Kegel noch Stumpf). Arbeitszeit der Seite:
  280 Minuten (40 + 40 + 55 + 40 + 55, Gesamttest 40, Vorwissen 10).
- **Keine Zahlengleichheit:** Die Übungen verwerfen Würfe, in denen ein benannter Denkfehler die richtige Zahl
  liefert oder zwei Denkfehler dieselbe (`T.unsauber`, Schalter `SAUBER`); `pruefe_sperre.mjs` zählt nach.
- **Ähnliche Körper in der Übung:** Die Oberfläche wird passend zu Volumen und Höhe gewürfelt (kein Körper hat
  weniger Oberfläche als die Kugel gleichen Volumens) — sonst stellt die Übung unmögliche Körper.
- **Leiste:** `aufl` erscheint nach dem ✓; Grössen, nach denen eine Aufgabe fragt, zeigt die Live-Zeile bis dahin als
  «?» (`verb`, `lv()`). Beim Aufgabenwechsel stellt die Leiste Regler, Schalter und Auswahl zurück.
- **Fragebild:** Im Kontrollclip steht während einer Frage nur das Gegebene im Bild; Stützdreieck, Ergänzungskegel
  und Sektor erscheinen erst in der Auflösung. Alle 25 Fragen sind Wahlfragen (keine Klickfrage).
- **Fragekasten:** Lange Antworten brechen um; Antworten kurz halten. Die Lage des Kastens misst
  `node .claude/tools/pruef-fragen.mjs --kasten <clip>`.
- **Runden:** eine Regel für Seite, Clips und Gesamttest. Was nicht aufgeht, auf zwei Dezimalen, Endnullen bleiben
  (204.20), Ton und Bild gleich; was aufgeht, genau. Gerechnet wird mit der π-Taste, gerundet am Schluss, gerundete
  Werte mit «≈».
- **Clips und Themenseite:** Die Clips rechnen Körper der Themenseite vor (Pyramide a = 6, h = 4; Kegel r = 3, h = 4;
  Beispiel 3; A3d); «Mehr dazu» verweist zum Üben nur auf A1, A2, A4–A7.
- **Kein TI-30X:** Zu 4.2b gibt es keinen Rechner-Clip; das Leitprogramm macht keine Aussage zur Bedienung.
- **Nicht in diesem Leitprogramm:** Prisma und Zylinder (4.2a), Kugel (4.2c), geschlossene Mantelformel des
  Pyramidenstumpfs (die Themenseite rechnet die Trapeze einzeln; hier 5b), Mantel schiefer Körper, Dichte und Masse.
