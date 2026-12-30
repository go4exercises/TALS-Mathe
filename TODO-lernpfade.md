# TODO — Lernpfade und Nachrechnen der Aufgaben

Stand 30.12.2026. Der Pilot `lernpfade/logarithmen.html` ist freigegeben und dient als Vorlage; Verfahren: `HOWTO-lernpfade.md`.
Erledigtes abhaken. Ist die Liste leer, wird die Datei gelöscht (sie steht in der Git-Geschichte).

## 1 · Vor dem zweiten Lernpfad

- [x] **Übersicht `lernpfade.html`**, generiert; Startseite und Menü «Nachschlagen» zeigen dorthin (31.12.2026).
- [ ] **`HOWTO-lernpfade.md`** nach den ersten vier Lernpfaden berichtigen.

## 2 · Schwerpunktfach (15 Teilgebiete, alle mit Präsentation)

Der Reihe nach (Auftraggeber, 30.12.2026). Massstab sind die Aufgaben des Buchkapitels und die Abschlussprüfungen (`HOWTO-lernpfade.md` §2).
Je Lernpfad ein Bau-Agent und ein frischer Prüfer, höchstens drei nebeneinander, ein Commit je Lernpfad. Auch die kleinen
Grundlagen-Teilgebiete bekommen einen eigenen, weil jedes eine eigene Präsentation mit rund zehn Themen hat.

- [ ] 1.1 Grundlagen (Terme und ihre Struktur)
- [ ] 1.2 Potenzen
- [x] 1.3 Logarithmen
- [ ] 2.1 Grundlagen (Gleichungstyp und Strategie)
- [ ] 2.2 Gleichungen und Ungleichungen
- [ ] 3.1 Grundlagen (Funktionen und Transformationen)
- [ ] 3.2 Potenz- und Wurzelfunktionen
- [ ] 3.3 Polynomfunktionen
- [ ] 3.4 Exponential- und Logarithmusfunktionen
- [ ] 3.5 Trigonometrische Funktionen
- [ ] 3.6 Betragsfunktionen
- [ ] 4.1 Grundlagen (Raumgeometrie)
- [ ] 4.2 Stereometrie
- [ ] 4.3 Vektorgeometrie
- [ ] 4.3d Ebenen
- [ ] **1.3 Logarithmen nochmals gegen die Abschlussprüfungen halten**: Beim Bau lagen nur die Kurzserien als Massstab vor.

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
