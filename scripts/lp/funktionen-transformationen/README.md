# Leitprogramm Funktionen: Graphen und Transformationen (SP 3.1) — Bauskripte

Seite: `leitprogramme/funktionen-transformationen.html` · Clips: `clips/s3-1-lp-*.json` (zehn, Reihe «Graphen verwandeln») ·
PDFs: `downloads/leitprogramme/funktionen-transformationen/` · gebaut am 26.12.2026.

Der Dateiname `funktionen-grundlagen` ist vom Grundlagenfach belegt; darum heisst dieses Leitprogramm nach seinem
Schwerpunkt. Vorwissen sind die Leitprogramme Funktionen: Grundlagen (GF 3.1), Lineare Funktionen (GF 3.2) und
Quadratische Funktionen (GF 3.3); keine feste Aufgabe von dort kommt hier wieder vor.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite: Planung im Kopfkommentar, Kapitel, Festhalten, Aufgaben; ruft `sperre.py` für die Sperrliste auf; Laufzeiten der Clipkarten aus den Drehbüchern |
| `seite.js` | Simulationen mit Aufgabenleiste, 15 Übungstypen mit Rückmeldung, Minigrafen; `[/*FEST*/]` setzt `seite.py` ein |
| `clips.py` | erzeugt die zehn Drehbücher; Anker `'@wort'` werden mit `wortzeiten.json` aufgelöst |
| `wortzeiten.py` | misst die Wortzeiten der vertonten Clips (faster-whisper) |
| `kuerzen.py` | schneidet Stille am Szenenende weg, ohne neuen Ton |
| `szenenzeiten.py` | Szenenanfänge je Clip, für `.claude/tools/pruef-clip.mjs` |
| `sperre.py` | erzeugt die Sperrliste in Normalform aus seite.py, Leistenzielen, Drehbüchern, beiden `.tex` und der Themenseite; `python3 sperre.py` druckt Schlüssel mit Herkunft |
| `pruef-eigen.mjs` | löst jede Leistenaufgabe mit ihren Zielwerten und vergleicht 20 000 Würfe je Übungstyp mit einer zweiten, von Hand geführten Aufstellung der festen Aufgaben (`FEST` dort) |
| `pruef-sim3.mjs` | Simulation 3 und 2: gezeichnete Kurve gegen die angezeigte Gleichung, von python3 ausgewertet, über alle Reglerstellungen |
| `pruef-sims.mjs` | Bilder jeder Leistenaufgabe und der Reglerenden bei 1280/360/1600 px, hell und dunkel; meldet Überstand und rohen Text |
| `pruefe_zahlen.py` | rechnet die Zahlen der Seite, der Clips und der PDFs in python3 nach (auch Zeit- und Punktesummen) |

## Ablauf

```bash
python3 scripts/lp/funktionen-transformationen/seite.py
python3 .claude/skills/preflight/preflight.py leitprogramme/funktionen-transformationen.html
python3 scripts/build-lp-pdf.py funktionen-transformationen
```

Clips (immer mit Namen — `build-clips.py` ohne Namen schreibt die geteilten Sammeldateien neu):

```bash
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
python3 scripts/lp/funktionen-transformationen/clips.py
python3 scripts/build-clip-ton.py s3-1-lp-<name>
python3 scripts/lp/funktionen-transformationen/wortzeiten.py <name>
python3 scripts/lp/funktionen-transformationen/clips.py                 # Anker auf die gemessenen Wörter
python3 scripts/build-clip-fragen-ton.py s3-1-lp-kontrolle-<name>      # nur Kontrollclips
python3 scripts/lp/funktionen-transformationen/kuerzen.py <name>
python3 scripts/build-clips.py s3-1-lp-<name>
python3 scripts/lp/funktionen-transformationen/seite.py                 # Laufzeiten der Clipkarten
```

Ändert nur, was auf der Bühne steht (Formel, Notiz), genügen `clips.py` und `build-clips.py s3-1-lp-<name>`.

## Prüfen

```bash
python3 -m http.server 8958 &      # im Repo-Root; am Schluss per PID beenden
node scripts/lp/funktionen-transformationen/pruef-eigen.mjs
SP=<Ordner> node scripts/lp/funktionen-transformationen/pruef-sims.mjs
python3 scripts/lp/funktionen-transformationen/pruefe_zahlen.py
node .claude/tools/pruef-uebungen.mjs leitprogramme/funktionen-transformationen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/funktionen-transformationen.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/funktionen-transformationen.html
node .claude/tools/pruef-fragen.mjs s3-1-lp-kontrolle-<name>
```

## Umfang (nach der unabhängigen Prüfung vom 26.12.2026)

- **Zeit:** 10 + 40 + 45 + 50 + 55 + 55 + 35 = 290 min, sechs bis sieben Lektionen. Die zwei Rechnerclips
  (`g3-1-ti30x-wertetabelle` in Kapitel 4, `g3-3-ti30x-scheitel-tabelle` in Kapitel 5) sind eingerechnet.
- **Punkte:** Vortest 12 (Schwelle 8) · Aufgabenblöcke 12 / 14 / 15 / 18 / 15 · Gesamttest 24, rund 35 min.
- **Gesamttest:** G1 Grundkurven erkennen (vier Graphen zuordnen, D und Asymptoten) → Kapitel 1 · G2 \(y = -\sqrt{x - 2} + 3\)
  mit Skizze → 2 und 3 · G3 Fehlersuche an der Hyperbel \(y = -4/(x + 1) + 2\) → 3 · G4 zwei Parabeln mit Ungleichung → 4 ·
  G5 \(2^x = 4/x\) einkreisen → 4 · G6 Paket \(V(x) = x^2(100 - 4x)\), Maximum mit der Tabelle → 5. Der Abschnitt «Gesamttest»
  der Seite (Zuordnung, Wiederholen nach Fehlerart) und die Kompetenzmatrix im Kopfkommentar folgen dieser Fassung.

## Festlegungen

- **Ungleichungen:** Schnittstellen **und Definitionslücken** teilen die x-Achse in Abschnitte; in jedem Abschnitt entscheidet
  ein Testwert. Eine Lücke gehört nie zur Lösungsmenge (Festhalten 4 mit \(2/x \gt x + 1\), Aufgabe 4a ii).
- **Einkreisen bis zur gerundeten Angabe:** Aus «Wechsel zwischen 1.71 und 1.72» folgt noch kein «≈ 1.72». Die zweite Dezimale
  entscheidet der Wert in der Mitte (1.715). Gerundete Werte stehen nie mit «=». Beim Extremum sagt die Tabelle nur «zwischen
  den Nachbarn des besten Werts» (5d).
- **Extremwertaufgaben:** Die quadratische Zielfunktion wird aus Quadratische Funktionen, Kapitel 5 aufgerufen, nicht neu
  hergeleitet. Hier neu: Nebenbedingung mit zwei Variablen, D aus dem Sachverhalt, Scheitel nur, wenn er in D liegt — sonst Rand
  (Festhalten 5, Aufgabe 5b) —, nicht quadratische Zielfunktionen mit der Tabelle. «Mitte der Nullstellen» nur bei zwei
  Nullstellen (Produktform), sonst Scheitelform.
- **Exponentialkurve:** \(a \cdot 2^{x-u}\) ist nicht eindeutig (\(2^{x-1} = 0.5 \cdot 2^x\)); mit Faktor heisst die Form
  \(a \cdot 2^x + v\).
- **Je Kapitel** eine Warum-Aufgabe (1d, 2e, 3e, 4c ii, 5b iii, 5d ii) und eine Aufgabe am gegebenen Graphen (2c, 3b, 4e).
  Zwei Kurven in einem Minigraf: `data-q="a,b,c;0,m,q"` (zweite Kurve in Tinte), abzulesende Stellen mit `data-xm`/`data-ym` beschriften.
- **Vorwissen:** ausser GF 3.1–3.3 auch negative Exponenten und Logarithmen ohne Rechner (SP 1.2, 1.3; Vortest 0e); Bogenmass
  nur als Hinweis mit Link.

- **Farben:** blau = Kurve und Faktor a · orange = Verschiebung u und Stellen auf der x-Achse · grün = Verschiebung v, Werte,
  Lösungsbereich, Zielgrösse · rot = Gegenbeispiel · Tinte = Grundkurve (gestrichelt), zweite Funktion, gegebene Punkte.
  Gleich auf Seite, in den Reglern und in den Clips.
- **Rechner:** Nicht exakt Bestimmbares wird mit der Tabelle des TI-30X Pro MathPrint eingekreist (Start, Step verfeinern),
  nie «am Graphen abgelesen». Belegt ist nur, was `clips/g3-1-ti30x-wertetabelle.json` und
  `clips/g3-3-ti30x-scheitel-tabelle.json` zeigen (`table`, `1:Add/Edit Func`, `f(x)=`, `g(x)=`, `Start`, `Step`); beide
  Clips sind in Kapitel 4 und 5 eingebunden. Die eigenen Clips zeigen Tabellenwerte als Formeltabelle, keine Rechneranzeige.
- **Sperrliste:** wird bei jedem Lauf von `seite.py` durch `sperre.py` neu erzeugt (nichts von Hand). Kommt eine feste Aufgabe dazu,
  gehört sie zusätzlich in die zweite Aufstellung `FEST` in `pruef-eigen.mjs` — sonst prüft die Gegenprobe sie nicht.
- **Regler mit Namen:** `anzeige()` beschriftet Regler, die eine Kurve oder Aufgabe wählen; `werte()` lässt sie danach in Ruhe.
- **Abweichungen von der Themenseite** (bewusst, im Kopfkommentar der Seite begründet): 𝕃 statt L, Lösungsmengen von
  Ungleichungen als Intervalle, Einkreisen mit der Tabelle statt «lies ab».
