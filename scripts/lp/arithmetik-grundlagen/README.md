# Leitprogramm Arithmetik/Algebra: Grundlagen (GF 1.1) — Bauskripte

Seite `leitprogramme/arithmetik-grundlagen.html` («Terme lesen: Hierarchie, Struktur, Rechengesetze»),
Themenseite `grundlagen/g1-1-grundlagen.html`. Gerüst vom Leitprogramm Lineare Gleichungen.

| Datei | Zweck |
|---|---|
| `seite.py` | baut die Seite (Kopf und Grundskript aus der bestehenden Datei, eigener CSS-Block, Kapitel, `seite.js`) |
| `seite.js` | Termbaum (lesen, setzen, auswerten), Auswerter, Strukturbaum, Termpaare, Flächenmodell, Aufgabenleiste, 9 Übungstypen |
| `clips.py` | erzeugt die acht Drehbücher `clips/g1-1-lp-*.json` (Reihe «Terme lesen») |
| `wortzeiten.py` / `wortzeiten.json` | gemessene Wortzeiten (faster-whisper) für die Anker in `clips.py` |
| `pruef-sims.mjs` | löst jede Aufgabe der vier Leisten wirklich und legt Bilder ab (braucht einen Server im Repo-Root) |

## Ablauf

```bash
python3 scripts/lp/arithmetik-grundlagen/clips.py
export PATH="$HOME/.local/bin:$PATH" PIPER_MODELL=$HOME/piper-stimmen/de_DE-thorsten-high.onnx
for c in einfuehrung-hauptoperation kontrolle-hauptoperation einfuehrung-strukturbaum kontrolle-strukturbaum \
         einfuehrung-termwert kontrolle-termwert einfuehrung-rechengesetze kontrolle-rechengesetze; do
  python3 scripts/build-clip-ton.py g1-1-lp-$c; done
python3 scripts/lp/arithmetik-grundlagen/wortzeiten.py          # danach clips.py nochmals (Anker auf dem Ton)
python3 scripts/lp/arithmetik-grundlagen/clips.py
for c in hauptoperation strukturbaum termwert rechengesetze; do python3 scripts/build-clip-fragen-ton.py g1-1-lp-kontrolle-$c; done
for c in …; do python3 scripts/build-clips.py g1-1-lp-$c; done   # je Clip einzeln, nie ohne Namen
python3 scripts/lp/arithmetik-grundlagen/seite.py                # liest die Clipzeiten
python3 scripts/build-lp-pdf.py /arithmetik-grundlagen/
python3 scripts/build-seo.py                                     # Footer und SEO-Kopf (braucht den Eintrag in SEITEN)
```

`clips.py` rettet die gemessenen `dauer` (Szenenname und Sprechertext gleich) und darf darum nach der Vertonung
erneut laufen. Ändert ein Sprechertext, braucht die Szene neuen Ton und neue Wortzeiten.

## Prüfen

```bash
python3 .claude/skills/preflight/preflight.py leitprogramme/arithmetik-grundlagen.html
node .claude/tools/render-check.mjs leitprogramme/arithmetik-grundlagen.html
node .claude/tools/pruef-uebungen.mjs leitprogramme/arithmetik-grundlagen.html 1000
node .claude/tools/pruef-formelsatz.mjs leitprogramme/arithmetik-grundlagen.html 60
node .claude/tools/pruef-leiste.mjs leitprogramme/arithmetik-grundlagen.html
python3 -m http.server 8941 &   # im Repo-Root; am Schluss über die PID beenden
node scripts/lp/arithmetik-grundlagen/pruef-sims.mjs http://localhost:8941 <Bildordner>
node .claude/tools/pruef-fragen.mjs clips/g1-1-lp-kontrolle-<kapitel>.html
```

`pruef-umformer.mjs` und `pruef-geo.mjs` treffen nicht zu (kein Umformer, kein Arbeitsbereich); ihre Aufgabe
übernimmt `pruef-sims.mjs`.

## Entscheide

- **Eine RLP-Kompetenz, vier Teile** K1–K4 (Planungskommentar im Kopf der Seite).
- **Farben:** erster Baustein blau, zweiter orange, Ergebnis grün, Fehler rot; die Hauptoperation ungefärbt
  dazwischen. Die Animationen der Themenseite färben die Hauptoperation blau — bewusst anders, damit Blau im
  Baum, im Termpaar und im Flächenmodell dasselbe heisst.
- **−x²:** «Potenz vor Vorzeichen», Name «Gegenzahl»; die Themenseite nennt es einmal «Negation einer Potenz»,
  einmal «Multiplikation mit −1».
- **Kein Taschenrechner**, keine Aussage zum TI-30X: RLP 1.1 trägt keinen Vermerk, die Zahlen sind klein.
- **Feste Aufgaben und Zufallsübungen:** Liste `SPERRE` in `seite.js`; bei neuen festen Aufgaben nachführen.

## Nach der Prüfung vom 24.12.2026 dazugekommen

- `pruef-sperre.mjs [würfe] [--roh]` — sucht jede würfelbare Aufgabe der neun Übungstypen in allen festen Texten
  (seite.py, Leistenaufgaben in seite.js, Clips samt Fragen, beide .tex). Ohne Schalter: Beweis, dass mit der
  Sperrliste nichts Festes fällt (Exit 1 sonst). Mit `--roh`: Liste der Schlüssel für `SPERRE` in seite.js.
  Nach jeder neuen festen Aufgabe laufen lassen.
- `dauern.py [--schreiben]` — stellt Szenendauern nach, ohne neu zu sprechen (Stille am Szenenende kürzen,
  fehlenden Nachlauf anfügen). Nach `wortzeiten.py` und `clips.py`, vor `build-clips.py`.
- `ANKER_AUDIT=1 python3 clips.py` — zeigt jeden Anker, dessen Wortanfang im Sprechertext mehrfach vorkommt
  («@Beide» traf «beiden»).
- Teilvertonung einer Szene mit neuem Text: `clips.py` streicht deren `dauer`; für `build-clip-ton.py --szenen`
  muss die alte Dauer vorher wieder ins Drehbuch, sonst passt die Spur nicht zum Plan.
