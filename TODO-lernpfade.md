# TODO — Lernpfade und Nachrechnen der Aufgaben

Stand 30.12.2026. Der Pilot `lernpfade/logarithmen.html` ist freigegeben und dient als Vorlage; Verfahren: `HOWTO-lernpfade.md`.
Erledigtes abhaken. Ist die Liste leer, wird die Datei gelöscht (sie steht in der Git-Geschichte).

## 1 · Vor dem zweiten Lernpfad

- [ ] **Übersicht `lernpfade.html`** wie bei Simulationen und Werkzeugen, sobald es zwei gibt. Dann zeigt die Kachel «Lernpfad» der
  Startseite dorthin statt direkt auf Logarithmen, und das Menü «Nachschlagen» bekommt einen Eintrag.
- [ ] **`HOWTO-lernpfade.md` am zweiten Lernpfad erproben** und danach berichtigen: Bisher kennt sie nur einen Fall.

## 2 · Schwerpunktfach (15 Teilgebiete, alle mit Präsentation)

Vorschlag für die Reihenfolge: zuerst Potenzen, weil 1.3 darauf aufbaut, dann die Teilgebiete mit den meisten Kompetenzen «auch ohne
Hilfsmittel». Höchstens drei nebeneinander, je ein Bau-Agent und ein frischer Prüfer; der Auftraggeber beurteilt jeden Schub, bevor
der nächste beginnt.

| Schub | Teilgebiet | Kompetenzen | davon auch oHm |
|---|---|---|---|
| fertig | [x] 1.3 Logarithmen | 3 | 2 |
| 1 | [ ] 1.2 Potenzen | 2 | 1 |
| 1 | [ ] 2.2 Gleichungen und Ungleichungen | 6 | 6 |
| 2 | [ ] 3.4 Exponential- und Logarithmusfunktionen | 4 | 4 |
| 2 | [ ] 3.3 Polynomfunktionen | 3 | 2 |
| 2 | [ ] 3.2 Potenz- und Wurzelfunktionen | 1 | 1 |
| 3 | [ ] 4.3 Vektorgeometrie | 7 | 4 |
| 3 | [ ] 4.2 Stereometrie | 3 | 0 |
| 3 | [ ] 3.5 Trigonometrische Funktionen | 1 | 0 |
| 4 | [ ] 3.6 Betragsfunktionen | 5 | 2 |
| 4 | [ ] 4.3d Ebenen | 5 | 0 |
| 5 | [ ] 3.1 Grundlagen (Funktionen) | 5 | 1 |
| 5 | [ ] 1.1, 2.1, 4.1 Grundlagen | 1, 2, 1 | 0 |

**Zu entscheiden:** Bekommen die kleinen Grundlagen-Teilgebiete (1.1, 2.1, 4.1) einen eigenen Lernpfad, oder kommen ihre Aufgaben in den
des nächsten Teilgebiets?

## 3 · Grundlagenfach (18 Teilgebiete)

- [ ] **Zuerst klären, wohin «Nachlesen» führt.** Eine Präsentation haben nur 1.1, 1.3, 1.4 (Terme, Potenzen), 5.1, 5.4, 5.5
  (Einheitskreis), 5.2 (Planimetrie) und 5.3 (rechtwinkliges Dreieck, Sinus- und Cosinussatz). Zu 1.2, 2.1 bis 2.3, 3.1 bis 3.3 und 4.1
  bis 4.3 gibt es keine. Entweder zuerst die Präsentation bauen oder dort auf die Themenseite verweisen.
- [ ] **Erzeuger anpassen:** Er verlangt heute eine Präsentation und liest die Teilkapitel aus ihren Folientiteln. Ohne Präsentation
  müssen die Teilkapitel in der Datendatei stehen, ebenso bei `einheitskreis`, `rechtwinkliges-dreieck` und `sinussatz-cosinussatz`.
- [ ] Danach die Reihenfolge festlegen.

## 4 · Aufgaben unabhängig nachrechnen

Ausgangslage: Lernpfad, Trainer und Kurzserien haben Selbsttests. Die Prüfaufgaben der Kompetenzmatrix und die Leitprogramme wurden je
einmal unabhängig geprüft. Die Themenseiten wurden nur beim Schreiben nachgerechnet.

- [ ] **Probe an SP 1** (`s1-1`, `s1-2`, `s1-3`): Ein frischer Agent bekommt nur die Aufgaben ohne Lösung, löst sie mit `python3` und
  vergleicht erst danach mit der Seite, auch bei Beispielen und Mini-Checks. Er ändert nichts, sondern meldet Abweichungen und unklare
  Aufträge. Nach der Probe entscheidet der Auftraggeber, ob alle Seiten drankommen.
- [ ] **Übrige Themenseiten** (insgesamt 47 Seiten mit rund 330 nummerierten Aufgaben und 205 Mini-Checks), kapitelweise.
- [ ] **Prüfaufgaben der Matrix dauerhaft absichern** (291): je Aufgabe ein Feld `pruefung` wie im Lernpfad, nachgerechnet im Pre-Flight.
  Begründungs- und Zeichenaufgaben gehen so nicht; sie werden gezählt und bleiben beim unabhängigen Prüfer.
