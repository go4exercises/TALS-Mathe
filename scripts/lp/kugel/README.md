# Leitprogramm «Kugel und zusammengesetzte Körper» (SP 4.2c) — Bauskripte

Seite: `leitprogramme/kugel.html` · Themenseite: `schwerpunkt/s4-2c-kugel.html` ·
Clips: `clips/s4-2c-lp-*.json` (zehn, alle `"probe": true`) · PDFs: `downloads/leitprogramme/kugel/`.
Gebaut am 27.12.2026 nach `HOWTO-leitprogramme.md`; Gerüst, Aufgabenleiste und Übungen wie im Leitprogramm
Prismen und Zylinder (`scripts/lp/prismen-zylinder/`). Alles hier wird von Hand gepflegt; die Seite, die Clip-Seiten
und die PDFs sind erzeugt.

## Dateien

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Texte, Aufgaben, Festhalten, Planungskommentar; setzt `teile/*.js` und die Sperrliste ein |
| `teile/1-kern.js` | Helfer, Zeichenfläche (`Bild`, mit `ring` und `kreis`), Ellipsenbogen `ell`, Aufgabenleiste |
| `teile/2-sims.js` | die fünf Simulationen samt Leistenaufgaben |
| `teile/3-uebungen.js` | 12 Übungstypen mit Rückmeldung und Fehlerdiagnose |
| `clips.py` | schreibt die zehn Drehbücher (`clips/s4-2c-lp-*.json`) |
| `wortzeiten.py` → `wortzeiten.json` | misst mit faster-whisper, wann jedes Wort gesprochen wird (Anker `@wort`) |
| `kuerzen.py` | schneidet die Stille am Szenenende weg, ohne neu zu sprechen |
| `szenenzeiten.py` | nennt je Szene Mitte und Ende als Prüfzeitpunkte für `pruef-clip.mjs` |
| `feste.json` | **von Hand geführt:** jede Stelle, die eine feste Aufgabe tragen kann (Vortest, Festhalten, Kapitelaufgabe, Start und Leistenaufgabe jeder Simulation, jede Clipszene, jede Testaufgabe, Themenseite), mit ihren Schlüsseln; dazu «frei» mit Begründung |
| `fest.json` | Sperrliste der Seite, **erzeugt** aus `feste.json` (`pruefe_fest.py --schreiben`) — nie von Hand ändern |
| `zahlen.py` | rechnet jede Zahl aus Seite, Clips und PDFs nach und prüft, dass sie dort so steht |
| `pruefe_sperre.mjs` | würfelt 20 000-mal je Übungstyp gegen `feste.json` (nicht gegen die Liste, die die Seite trägt), mit Gegenprobe ohne Sperrliste; zählt Würfe, in denen ein benannter Denkfehler die richtige Zahl liefert (muss 0 sein, Gegenprobe ohne Filter > 0); `--dump` schreibt alle würfelbaren Aufgaben |
| `pruefe_fest.py` | zählt die Stellen in Seite, Drehbüchern und `.tex` nach (jede braucht einen Eintrag in `feste.json`), schreibt `fest.json` und liest mit `<wuerfe.json>` die Texte maschinell zur Gegenprobe: eigene Texte, Themenseite samt Clips und Druckseiten, **alle** anderen Leitprogramme; nennt den Wurfraum je Bauart |
| `sims.mjs` | Bilder der Simulationen (Start, Regler an beiden Enden, alle Ecken, jede Auswahl, jede Leistenaufgabe); meldet Zeichnung ausserhalb des Rahmens, «NaN» und Live-Zeilen, die aus ihrem Kasten laufen |
| `seitenbilder.mjs` | ganze Seite bei 360/1280/1600 px, hell und dunkel, dazu Bedienproben |
| `pruef-seite.mjs` | rohes LaTeX im gesetzten Text, Unsinn-Eingaben in jeder Übung (leer, Text, 1/0 …; ein Dezimalkomma gibt einen Hinweis, nie «falsch»), Regler bei 360 px erreichbar, Fragekasten in jedem Zustand (aus `scripts/lp/ebenen-im-raum/` übernommen) |

## Bauen

Seite (nach jeder Änderung an `seite.py`, `teile/` oder `fest.json`):

    python3 scripts/lp/kugel/seite.py

Clips — Reihenfolge einhalten; `build-clips.py` **immer mit Namen** (ein Name je Aufruf), weil `clips.json` und
`clips.html` geteilt sind:

    export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
    python3 scripts/lp/kugel/clips.py                            # Drehbücher
    python3 scripts/build-clip-ton.py s4-2c-lp-<name>            # nur bei geändertem Sprechertext
    python3 scripts/lp/kugel/wortzeiten.py                       # mit dem System-python3 (ruft die whisper-venv selbst)
    python3 scripts/lp/kugel/clips.py                            # Anker auf die gemessenen Wörter
    python3 scripts/build-clip-fragen-ton.py s4-2c-lp-kontrolle-<name>
    python3 scripts/lp/kugel/kuerzen.py                          # Stille am Szenenende
    python3 scripts/lp/kugel/clips.py
    python3 scripts/build-clips.py s4-2c-lp-<name>
    python3 scripts/lp/kugel/seite.py                            # Laufzeiten auf den Clipkarten

`clips.py` meldet Anker, die es in der Messung nicht findet («geschätzt») — das muss leer bleiben. Mit
`ANKER=1 python3 …/clips.py` listet es zu jedem Anker das gehörte Wort und die Zeit: so fällt auf, wenn ein Anker
ein früheres, ähnliches Wort trifft; dann `@Wort#2`. Whisper schreibt Zahlen als Ziffern; `passt()` gleicht Zahlwörter
darum mit Ziffern ab.

PDFs:

    python3 scripts/build-lp-pdf.py kugel

## Prüfen

    python3 scripts/lp/kugel/zahlen.py                                    # ALLE ZAHLEN STIMMEN
    python3 .claude/skills/preflight/preflight.py leitprogramme/kugel.html
    node .claude/tools/render-check.mjs leitprogramme/kugel.html
    node .claude/tools/pruef-uebungen.mjs leitprogramme/kugel.html 1000
    node .claude/tools/pruef-formelsatz.mjs leitprogramme/kugel.html 60
    node .claude/tools/pruef-leiste.mjs leitprogramme/kugel.html
    node .claude/tools/pruef-fragen.mjs s4-2c-lp-kontrolle-<name> …
    SP=<ordner> node .claude/tools/pruef-clip.mjs clips/s4-2c-lp-<name>.html <sekunden …>   # je Clip ein eigener Ordner
    # die folgenden brauchen den Vorschau-Server: python3 -m http.server 8962 (im Repo-Root)
    node scripts/lp/kugel/pruefe_sperre.mjs 20000
    node scripts/lp/kugel/sims.mjs <ordner> [breite] [dunkel]
    node scripts/lp/kugel/seitenbilder.mjs <ordner>
    node scripts/lp/kugel/pruef-seite.mjs
    node scripts/lp/kugel/pruefe_sperre.mjs --dump <wuerfe.json> && python3 scripts/lp/kugel/pruefe_fest.py <wuerfe.json>   # Gegenprobe aus den Texten, Wurfraum
    python3 scripts/lp/kugel/pruefe_fest.py                               # Stellen vollständig, fest.json aktuell (ohne Server)

## Was man wissen muss

- **Drei Namen, drei Dinge:** Die Kugel**kappe** ist eine Fläche (\(A = 2\pi r h\)), das Kugel**segment** der
  abgeschnittene Körper (\(V = \tfrac{1}{3}\pi h^2(3r - h)\)), der Kugel**sektor** Segment plus Kegel zum Mittelpunkt
  (\(V = \tfrac{2}{3}\pi r^2 h\)). Die Höhe \(h\) misst immer vom Pol zur Schnittebene. Formeln wie auf der Themenseite;
  der Radius \(a\) des Schnittkreises kommt immer aus dem Hilfsdreieck (Hypotenuse \(r\), Katheten \(r - h\) und \(a\)).
- **Cavalieri vollständig:** Verglichen wird die Halbkugel mit dem Zylinder (Radius und Höhe \(r\)), aus dem ein Kegel
  mit der Spitze unten herausgenommen ist. Die Schnittflächen sind in **jeder** Höhe gleich
  (\(\pi(r^2 - h^2)\) gegen \(\pi r^2 - \pi h^2\)); erst daraus folgt das gleiche Volumen. Das Kegelvolumen wird nur
  in einem Satz erinnert (Leitprogramm Pyramiden, Kegel und Stümpfe, SP 4.2b), nicht hergeleitet.
- **Raumbild der Rotationskörper:** Ansicht von schräg oben mit der Blickhöhe 20°. Ein waagrechter Kreis mit Radius
  \(q\) in der Höhe \(z\) wird zur Ellipse mit der Mitte \((0 \mid z \cdot \cos 20°)\) und den Halbachsen \(q\) und
  \(q \cdot \sin 20°\); der Umriss einer Kugel bleibt ein Kreis. Dieselbe Rechnung steht in `teile/2-sims.js`
  (`Ort`, `kreisE`) und in `clips.py` (`KE`) — wer eine ändert, ändert beide.
- **Clips:** Der Schnitt wandert mit Stützpunkten alle 0.05 s (`lauf`), weil der Radius des Schnittkreises nicht linear
  an der Höhe hängt. Nur Wahlfragen, keine Klickfragen (darum kein `klick.mjs`). Im Kontrollclip steht während einer
  Frage nur das Gegebene im Bild; Rechnung und Auflösung ab 1.0 s. Die Frage kommt bei 0.3 s, vor dem
  Sprecherbeginn bei 0.4 s (HOWTO-clips.md: sonst bricht der Satz mitten im Wort ab); die Auflösung der vorigen
  Szene steht dann noch mit 2 % Deckkraft im Bild, was man nicht sieht. Die Auflösungszeilen hängen an Wortankern
  (`@gleich`, `@also` …), nicht an festen Sekunden. Der Bildtext einer Frage muss ohne Ton verständlich sein und
  dasselbe fragen wie der Ton; eine Rückmeldung greift nie auf Stoff eines späteren Kapitels vor. Fragetext und Antworten kurz halten;
  die Lage des Fragekastens misst `node .claude/tools/pruef-fragen.mjs --kasten <clip>`.
- **Massstab der Simulationen 1 und 3:** `massstab(voll, r)` zeichnet kleine Kugeln vergrössert (bei r = 2 gut das
  Doppelte), sonst liegen die Beschriftungen aufeinander. Grosse Kugeln bleiben im Bild grösser. Abstände
  neben dem Körper darum in Bildpunkten (`14 / K`), nicht in cm. `ruhig(formel)` hält die Live-Zeile auf ihrer grössten
  Höhe, `satz()` hält Satzzeichen bei der Formel davor.
- **Farben:** Blau = Kugel und Radius \(r\), Orange = Schnittkreis und sein Radius \(a\), Grün = Höhe \(h\), Rot =
  Fehler und Flächen, die innen liegen. Der Mantel des Zylinders in Simulation 2 ist darum neutral.
- **Sperrliste:** Die Übungen nennen ihre Aufgabe als Schlüssel (`kugel:r`, `halb:r`, `arch:r`, `schnitt:r,d`,
  `rV:V`, `rO:O`, `teil:r,h`, `silo:r,h`, `kapsel:r,h`, `tuete:r,h`, `hohl:R,r`, `mulde:a,r`, `aehn:<art>,k`,
  `anz:R,m`, `masse:<stoff>,…`, `dichte:w,i`, `dw:w`). `feste.json` führt jede Stelle mit ihren Schlüsseln
  (leere Liste = dort steht nichts Würfelbares; `aehn:*,k` = alle fünf Fragerichtungen). Gesperrt ist genau, was dort
  steht — nicht mehr: Die erste Fassung sperrte 560 maschinell gelesene Schlüssel, darunter viele, die nirgends fest
  vorkommen, und liess zwölf echte aus. Neue oder geänderte feste Aufgabe (Clip, Festhalten, Leiste, Start einer
  Simulation, Kapitel, Gesamttest) → in `feste.json` eintragen, dann `pruefe_fest.py --schreiben`, `seite.py`,
  `pruefe_sperre.mjs --dump <wuerfe.json>`, `pruefe_fest.py <wuerfe.json>`, `pruefe_sperre.mjs 20000`. Eine neue
  Stelle ohne Eintrag meldet `pruefe_fest.py` von selbst. Ändert sich die Themenseite oder ein anderes Leitprogramm,
  die Gegenprobe neu laufen lassen: Sie liest alle; ein Treffer dort ist ein Fehler, bis er in «stellen» oder mit
  Begründung in «frei» steht.
- **Kein Wert zweimal:** Eine Zahl, die ein Clip oder ein Festhalten-Beispiel vorrechnet, ist weder Startstellung
  einer Simulation noch Kapitel- oder Testaufgabe (Stahlkugel \(r = 2\) nur im Clip; \(r = 3\) nicht als Aufgabe,
  weil dort \(V\) und \(O\) als Zahl gleich sind). Der Gesamttest fragt zu mindestens einem Drittel in neuer Bauart
  (begründen, Fehler finden, rückwärts, entscheiden) und wiederholt keine Kontrollfrage.
- **Keine Zahlengleichheit im Beispiel:** Bei \(r = 3\) sind Volumen und Oberfläche der Kugel als Zahl gleich
  (\(36\pi\)); die Übungen verwerfen solche Würfe (`unsauber`, Schalter
  `SAUBER`), und `pruefe_sperre.mjs` zählt nach.
- **Dichte:** nur die Werte der Themenseite (Stahl 7.85 g/cm³, Beton 2.4 t/m³, Wasser 1 kg/L); alles andere heisst in
  der Aufgabe «Annahme» oder wird aus Masse und Volumen berechnet. Keine Quellenangaben.
- **Radius aus Volumen oder Oberfläche:** Die Gleichung hat auch eine negative Lösung; gesagt wird jedes Mal, warum
  nur die positive zählt (Festhalten 2, Clip, Aufgabe 2c).
- **Liter** immer als `\text{L}`; gerechnet wird mit der π-Taste, gerundet am Schluss, gerundete Werte mit «≈». Was
  nicht aufgeht, auf zwei Dezimalen (Endnullen bleiben), was aufgeht, genau.
- **TI-30X:** Die Seite zeigt keine Tastenfolge. Für die dritte Wurzel verweist Kapitel 2 auf den bestehenden Clip
  `g1-4-ti30x-potenzen-wurzeln`.
- **Leiste:** `aufl` erscheint nach dem ✓; Grössen, nach denen eine Aufgabe fragt, zeigt die Live-Zeile bis dahin als
  «?» (`verb`, `lv()`). Die Live-Zeilen bestehen aus kurzen, unteilbaren Stücken (`nb()`), damit sie bei 360 px
  umbrechen statt aus dem Kasten zu laufen.
- **`sims.mjs` misst die Zeichnung mit `:scope > svg`:** `fig.querySelector('svg')` träfe das erste MathJax-Bild der
  Leiste.
- **Nicht in diesem Leitprogramm:** Herleitung des Kegelvolumens und Stümpfe (4.2b), Prismen und Zylinder (4.2a),
  Kugelschicht und Kugelzone, Extremwertaufgaben.
