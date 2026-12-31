# TODO — Lernpfade und Nachrechnen der Aufgaben

Stand 31.12.2026: Das Schwerpunktfach ist fertig (15 Lernpfade, 625 Aufgaben mit 1851 Teilaufgaben), offen sind Abschnitt 3 und 4.
Vorlage ist `lernpfade/logarithmen.html`; Verfahren: `HOWTO-lernpfade.md`.
Erledigtes abhaken. Ist die Liste leer, wird die Datei gelöscht (sie steht in der Git-Geschichte).

## 1 · Vor dem zweiten Lernpfad (erledigt)

- [x] **Übersicht `lernpfade.html`**, generiert; Startseite und Menü «Nachschlagen» zeigen dorthin (31.12.2026).
- [x] **`HOWTO-lernpfade.md`** nach den ersten vier Lernpfaden berichtigen.

## 2 · Schwerpunktfach (15 Teilgebiete, erledigt am 31.12.2026)

Der Reihe nach (Auftraggeber, 30.12.2026). Massstab sind die Aufgaben des Buchkapitels und die Abschlussprüfungen (`HOWTO-lernpfade.md` §2).
Je Lernpfad ein Bau-Agent und ein frischer Prüfer, höchstens drei nebeneinander, ein Commit je Lernpfad. Auch die kleinen
Grundlagen-Teilgebiete bekommen einen eigenen, weil jedes eine eigene Präsentation mit rund zehn Themen hat.

- [x] 1.1 Grundlagen
- [x] 1.2 Potenzen
- [x] 1.3 Logarithmen
- [x] 2.1 Grundlagen
- [x] 2.2 Gleichungstypen
- [x] 3.1 Grundlagen
- [x] 3.2 Potenz- und Wurzelfunktionen
- [x] 3.3 Polynomfunktionen
- [x] 3.4 Exponential- und Logarithmusfunktionen
- [x] 3.5 Trigonometrische Funktionen
- [x] 3.6 Betragsfunktionen
- [x] 4.1 Grundlagen
- [x] 4.2 Stereometrie
- [x] 4.3 Zwei- und dreidimensionale Vektorgeometrie
- [x] 4.3d Ebenen
- [x] **1.3 Logarithmen nochmals gegen die Abschlussprüfungen gehalten** (31.12.2026): fünf Kernaufgaben ergänzt.

## 3 · Grundlagenfach (18 Teilgebiete)

- [ ] **Zuerst klären, wohin «Nachlesen» führt.** Eine Präsentation haben nur 1.1, 1.3, 1.4 (Terme, Potenzen), 5.1, 5.4, 5.5
  (Einheitskreis), 5.2 (Planimetrie) und 5.3 (rechtwinkliges Dreieck, Sinus- und Cosinussatz). Zu 1.2, 2.1 bis 2.3, 3.1 bis 3.3 und 4.1
  bis 4.3 gibt es keine. Entweder zuerst die Präsentation bauen oder dort auf die Themenseite verweisen.
- [ ] **Erzeuger anpassen:** Er verlangt heute eine Präsentation und liest die Teilkapitel aus ihren Folientiteln. Ohne Präsentation
  müssen die Teilkapitel in der Datendatei stehen, ebenso bei `einheitskreis`, `rechtwinkliges-dreieck` und `sinussatz-cosinussatz`.
- [ ] Danach die Reihenfolge festlegen.

## 4 · Aufgaben unabhängig nachrechnen

Ausgangslage: Lernpfade, Trainer und Kurzserien haben Selbsttests. Die Prüfaufgaben der Kompetenzmatrix und die Leitprogramme wurden je
einmal unabhängig geprüft. Die Themenseiten wurden nur beim Schreiben nachgerechnet.

**Erfahrung aus Physik (31.12.2026, dort `c990fb3`):** Das Nachrechnen aller Themenseiten brachte Korrekturen auf 16 Seiten (falsche Werte,
Begründungen, unklare Aufträge), dazu 13 Verständnisfragen im falschen Abschnitt. Es lohnt sich also auch hier.

- [x] **Probe an SP 1** (`s1-1`, `s1-2`, `s1-3`, 31.12.2026): je Seite ein frischer Agent, der zuerst nur die Aufträge sah. Geprüft: 60 Mini-Checks, die
  Aufgaben A1 bis A7, Beispiele, Sätze, Code der Animationen, vier Druckseiten je Thema. **Kein Resultat war falsch.** Falsch oder unvollständig waren Aussagen und
  Voraussetzungen (rund 50 Stellen, alle behoben), Live-Anzeigen (gerundet mit «=», zu grob gerundet) und drei gesprochene Sätze in zwei Clips.
  **Für die übrigen Seiten merken:** auch Merksätze, Fehlermeldungen, Druckseiten und die Transkripte der Clips lesen lassen; nach Aussagen mit «jede», «immer», «nie»
  suchen; prüfen, ob eine Aufgabe nur ein Beispiel der Seite wiederholt.
  **Falle:** `build_print_s3.py` und `build_print_g4.py` nicht laufen lassen, sie bauen noch fremde Hosts ein. Druckseite und Skript gleich ändern.
- [ ] **Übrige Themenseiten** (insgesamt 47 Seiten mit rund 330 nummerierten Aufgaben und 205 Mini-Checks), kapitelweise.
- [ ] **Prüfaufgaben der Matrix dauerhaft absichern** (291): je Aufgabe ein Feld `pruefung` wie im Lernpfad, nachgerechnet im Pre-Flight.
  Begründungs- und Zeichenaufgaben gehen so nicht; sie werden gezählt und bleiben beim unabhängigen Prüfer.
  Vorlage in Physik (nur lesen): `verify_kompetenzen.py` und `kompetenzen_pruefung.py`. Dort stehen die Rechnungen in einer eigenen Datei, nur aus
  dem Auftrag gebildet, und jede Zahl der Lösung muss gedeckt sein, dazu eine Gegenprobe. Der Aufbau passt; der Leser rechnet dort mit
  Einheiten, hier gehört der aus `verify_lernpfade.py` hinein (Terme, Lösungsmengen, Vektoren).
