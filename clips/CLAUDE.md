# CLAUDE.md — clips/

Aus der Haupt-`CLAUDE.md` hierher verschoben (24.12.2026), wörtlich; lädt nur, wenn in `clips/` gearbeitet wird.
Pfade sind vom Repo-Root aus gelesen. Bei Widerspruch gilt STYLEGUIDE.md.

- `clips/` — Drehbücher, alle vertont: die einen in `clips.json`, die anderen mit `"probe": true`
  (Prüfungsclips und Clips der Leitprogramme nach Thema), die im zugehörigen Leitprogramm stehen und
  weder in `clips.json` noch auf einer Lektionsseite auftauchen. Die Clips der *sichtbaren* Leitprogramme zeigt
  `clips.html` seit 06.10.2026 trotzdem: je Themenseite eine Tabelle Animationen · Leitprogramm · Weitere Clips
  (`scripts/clips_bibliothek.py`, HOWTO-clips «Bibliotheksseite»). **46 der 47 Themenseiten tragen Clips** (ohne: `g4-0`). Von Hand geschrieben wird nur das Drehbuch `clips/<name>.json`;
  `.html`, `sprechertext-*.txt`, `clips.json` und die Blöcke auf den Lektionsseiten
  sind **generiert**. Der Bauer `scripts/build-clips.py` ist seit 07.10.2026 **derselbe Code wie in
  Physik**, verschieden sind nur Einstellungen am Dateianfang (HOWTO-clips «Ein Bauer für beide Fächer»);
  eine Korrektur daran gehört darum auch nach `TODO-schwesterprojekt.md`. Formeln stehen in LaTeX — Kleiner/Grösser als `\lt` und `\gt`,
  nicht als HTML-Entität. Vollständig in `HOWTO-clips.md`, das Verbindliche in
  STYLEGUIDE §6.4.
  **Animationsclips** (`animation`, Reihe «Animationen erklärt»): je Animation einer, «▶ Clip» in ihrer Titelzeile. Wie in
  `HOWTO-clips.md`, «Bild einer Animation».
  **Rechner-Clips** (`werkzeug: true`) sind ein eigener Strang:
  keine eigene Reihe, sondern letzter Clip der Reihe, deren Stoff sie bedienen. **Jede
  Angabe zum TI-30X Pro MathPrint gehört nachgeschlagen**: zuerst in der TI-Online-Hilfe
  (Bildschirmfotos, Kapitel zu Lösern, Matrizen, Vektoren), dann im PDF-Handbuch — Links
  und Rezept in `HOWTO-clips.md` («Rechneranzeige»). Was in beiden nicht steht, kommt
  nicht in einen Clip, sondern nach `TODO-ti30x-am-geraet.md` (seit 30.09.2026 gelöscht,
  alle Fragen geklärt; bei der nächsten offenen Frage neu anlegen).
