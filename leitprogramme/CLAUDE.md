# CLAUDE.md — leitprogramme/

Aus der Haupt-`CLAUDE.md` hierher verschoben (24.12.2026), wörtlich; lädt nur, wenn in `leitprogramme/` gearbeitet wird.
Pfade sind vom Repo-Root aus gelesen. Bei Widerspruch gilt STYLEGUIDE.md.

- `leitprogramme/` — 43 Seiten zum selbstständigen Durcharbeiten, je eine
  eigenständige Seite mit eigenem `<style>` (wie `clips/`, darum vom Skelett-Check
  ausgenommen). Schriften über `../schriften.css`, MathJax über
  `../vendor/mathjax/tex-svg.js` — **kein fremder Host**. Farben, Kopf, Fuss und
  Clip-Bühne werden von der Site *geerbt*, nicht kopiert. Die Übersicht
  `leitprogramme.html` wird von Hand gepflegt. **Seit dem 06.10.2026 sind dort nur die
  neuen Leitprogramme mit Clips, Animationen und Kontrollfragen sichtbar** (Liste in `leitprogramme.html`). Die fünf älteren (`potenzen`, `uebungspruefung-1`, `trigo2`, seit 08.10.2026 `planimetrie`, abgelöst durch je ein
  Leitprogramm zu 5.2a–d, und seit 12.10.2026 `lineare-quadratische-gleichungen`, abgelöst durch je eines zu 2.2a und
  2.2b; `quadratische-gleichungen` und `gleichungssysteme` sind seither neu gebaut und sichtbar) bleiben als Dateien bestehen, seit
  30.11.2026 aber nicht mehr in `leitprogramme.html` verlinkt (nur noch über ihre Adresse erreichbar); sie tragen `noindex` und fehlen
  im Suchindex. Die Indexseite zeigt neben jeder Themenseite mit Leitprogramm eine
  kleine Pille «LP» (`.karte-lp`/`.lp-link` in `index.html`). Die zwei Arten:
  - *nach Thema* (42, davon 38 sichtbar, Liste in `leitprogramme.html`; seit 24.12.2026 kommt zu jeder Themenseite ohne
    Leitprogramm eines dazu — Stand 26.12.2026: 20 neue, das Grundlagenfach vollständig (GF 1.1–1.4, 2.1, 3.1, 4.1–4.3, 5.1),
    im Schwerpunktfach SP 1.1–1.3, 2.1, 2.2a–c, 3.1, 4.1, 4.2a; **es fehlen SP 4.2b, 4.2c, 4.3a–d**.
    `zehnerpotenzen-quadratwurzeln` löst das ausgeblendete `potenzen` ab. Befunde jeder Prüfung in `TODO.md`)
    — Vorwissenstest, 4–5 Kapitel,
    Gesamttest. `quadratische-funktionen.html` ist das Vorbild für neue (Kapitelmuster mit
    Einführungs- und Kontrollclip, Animation mit Aufgabenleiste, Übungen mit Rückmeldung,
    Gesamttest und Bewertungspaket als PDF aus LaTeX unter `downloads/leitprogramme/`).
    Aufbau, Didaktik und Technik: **`HOWTO-leitprogramme.md`** (seit 02.10.2026 Gesamtfassung;
    Vorbild `quadratische-funktionen.html`, Bauskript unter `scripts/lp/quadratische-funktionen/`;
    `lineare-funktionen.html` ist nach demselben Muster gebaut, mit **bewegten Geraden** in
    den Clips und Fragen beider Typen — Bauskripte unter `scripts/lp/lineare-funktionen/`).
    Extern gebaute Datei hereinholen: dort §12, Punkt für Punkt.
    **Vor der Freischaltung** unabhängig prüfen: Skill `/lp-pruefung leitprogramme/<name>.html`
    (§15, drei Agenten gegen die Prüfliste, Befunde nach `TODO.md`); Prüfwerkzeuge
    `.claude/tools/pruef-uebungen.mjs`, `pruef-formelsatz.mjs`, `pruef-leiste.mjs`, `pruef-fragen.mjs`, `sprechzeiten.py`.
  - *nach Prüfungsbogen* (2: `uebungspruefung-1.html`, `trigo2.html`) — jede
    Teilaufgabe mit eigenem
    Clip, Musterlösung und Punktezeile. Der ganze Weg vom PDF zur Seite steht in
    **`HOWTO-uebungspruefung.md`**; er hat eigene Fallstricke (verlorene Hoch- und
    Überstriche in der PDF-Extraktion, `"probe": true` an den Clips).
  **Ein Leitprogramm hängt an fünf Stellen**: Pille «LP» auf der Indexseite, eine Kachel je Leitprogramm in `leitprogramme.html` (führt zum Leitprogramm; darauf je Themenseite ihr Titel und eine Pille mit der Nummer wie `g5.2a`, die zur Themenseite führt; nach Fach und Themenbereich gegliedert, nach Nummer sortiert), Eintrag
  in `scripts/build-seo.py` (Sitemap), in `scripts/build-suchindex.py` (Volltext­suche)
  und ein Kasten «🧭 Lieber geführt?» auf der Themenseite nach den Lernzielen.
  Fehlt eine, ist die Seite entweder unsichtbar oder unauffindbar. Die `"probe": true`
  an den Prüfungsclips bleibt davon unberührt — sie hält die Clips aus der Bibliothek,
  nicht die Seite aus der Site.

  Das Verbindliche für beide: STYLEGUIDE §6.5.
