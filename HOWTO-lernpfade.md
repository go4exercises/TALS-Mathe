# HOWTO — Lernpfade

**Gilt seit 30.12.2026** (Freigabe des Piloten durch den Auftraggeber). Wie ein Lernpfad entsteht, geprüft und verlinkt wird.
**Vorbild:** `lernpfade/logarithmen.html` (SP 1.3) mit `scripts/lernpfad_s1_3.py`. Was noch gebaut wird: `TODO-lernpfade.md`.
Bei Widerspruch gilt `STYLEGUIDE.md`. Physik hat dasselbe Verfahren mit eigenen Regeln für Einheiten und Kräfteskizzen.

---

## 1 · Wozu und Abgrenzung

Ein Lernpfad ist die Spalte **«Üben»** der Kompetenzmatrix: eine Aufgabensammlung zu einem Teilgebiet, je Aufgabe mit Resultat und
ganzem Lösungsweg. Wer nur damit arbeitet, übt den ganzen Stoff des Teilgebiets.

| Angebot | Rolle | Im Lernpfad |
|---|---|---|
| Präsentation | Lernen | **die** Seite zum Nachlesen, bei jeder Aufgabe auf das passende Thema |
| Themenseite | Lernen | im Kasten «Lernen», für das Handy; zum Nachlesen, wo es keine Präsentation gibt |
| Leitprogramm | führt selbst durch Theorie und Aufgaben | **nie verlinkt**, es ist ein Konkurrenzangebot |
| Werkzeuge, Kurzserien | Automatisieren | Kasten nach den Kernaufgaben, kein Ersatz für Aufgaben |
| Simulationen | Verknüpfen | Kasten am Schluss des Abschnitts |

Dass ein Trainer oder das Leitprogramm einen Aufgabentyp schon übt, ist kein Grund, ihn hier wegzulassen.

## 2 · Niveau und Umfang

| Stufe | Massstab | Vorlage 1.3 |
|---|---|---|
| **Kern** | Niveau der Abschlussprüfung und der Schwerpunkt-Kurzserien, auch Aufgaben, die mehrere Regeln verknüpfen | 30 Aufgaben, 134 Teile |
| **Vertiefung** | geht bewusst über den Kern hinaus, wie eine Prüfung im Schuljahr | 7 / 22 |
| **Zusatz** | freiwillig, über dem Testniveau | 4 / 8 |
| **Anwendung** | Sachkontext, einfach / mittel / anspruchsvoll, mehrere Kompetenzen | 7 / 16 |

- **Kern und Vertiefung sollen alle sicher können.** So steht es auch auf der Seite.
- **Mengen sind Richtwerte**, keine Vorgabe. Die 15 Lernpfade des Schwerpunktfachs haben 26 bis 57 Aufgaben mit 63 bis 182 Teilen, die meisten
  100 bis 140; bei mehr prüfen, welche entbehrlich sind. Jeder Aufgabentyp des Teilgebiets kommt vor; mit einfachen Aufgaben beginnen.
- Auch andere Formen als Rechnen: Richtig/Falsch mit Begründung, Zuordnen, Ordnen, Begründen, Ablesen.
- **Abgrenzen**, was ins nächste Teilgebiet gehört (beim Piloten: Exponentialgleichungen gehören zu 2.2).
- Das Wort «Prüfung» oder «Abschlussprüfung» steht nicht auf der Seite (Ausnahme: der Verweis auf die Prüfaufgaben der Matrix).

**Immer beachten (Auftraggeber, 30.12.2026): die Aufgaben des Buchkapitels und die Abschlussprüfungen.** Vor dem Schreiben entstehen zwei
Listen: alle Aufgabentypen des Buchkapitels und alle Typen, die in Abschlussprüfungen zu diesem Teilgebiet vorkommen. Am Schluss steht zu
jedem Typ eine eigene Aufgabe oder ein Grund, warum er fehlt. Typen der Abschlussprüfungen sind **Kern**, auch wenn sie mehrere Themen
verknüpfen und in ihren Antwortformen (ankreuzen, zuordnen, ergänzen, skizzieren). Beides ist nur Massstab, übernommen wird nichts (§3).

## 3 · Aufgaben schreiben

**Das Repo ist öffentlich.** Keine Aufgaben, Zahlen, Bilder oder Formulierungen aus Lehrbüchern, Sammlungen oder fremden Prüfungen,
auch nicht in Kommentaren. Lehrmittel dienen nur als Massstab für Menge, Typen und Niveau.

1. **Zuerst lesen, was es gibt:** Themenseite, «Teste dich selbst», Aufgabenserie, Leitprogramm mit Gesamttest, Prüfaufgaben der Matrix,
   Kurzserien. Gleiche Typen sind erwünscht, dieselben Zahlen und Sachkontexte nicht.
2. **Titel und Auftrag verraten keine Methode.** «Werte verrechnen», nicht «Mit dem Basiswechsel».
3. **Voraussetzungen stehen im Auftrag** (\(a \gt 0\), \(a \neq 1\)); die Teilaufgaben steigen von leicht zu schwer.
4. **Der Lösungsweg steht für sich** und nennt die Regel, nicht nur die Umformung. Rechnereingaben wie am TI-30X Pro MathPrint, geteilt mit `÷`, gewöhnliches Minus.
5. **oHm** erscheint von selbst, wenn der Lehrplan die Kompetenz «auch ohne Hilfsmittel» verlangt und `rechner=False` ist.
6. **Bilder** zeigen nur das Gegebene und werden gross angesehen, bevor sie als fertig gelten.

**Der Titel des Lernpfads** (`SEITE['titel']`) ist der Name des Teilgebiets im Rahmenlehrplan, wie auf der Startseite («Grundlagen»,
«Gleichungstypen»), bei Ergänzungen der Name der Themenseite. Keine eigenen Namen (Auftraggeber, 31.12.2026). Wo der Titel steht, geht die
Nummer voran («Lernpfad 1.1 Grundlagen»), denn «Grundlagen» gibt es mehrmals.

Felder je Aufgabe und Teil: im Kopf von `scripts/lernpfad_s1_3.py`. Zwei sind leicht zu unterschätzen:

- **`pruefung`** wird aus dem **Auftrag** gebildet, nie aus dem Resultat abgeschrieben. Sonst prüft der Test sich selbst.
- **`lernen`** (`p1`, `p2`, …) nennt das Thema der Präsentation. Es bestimmt den Link «Nachlesen» **und** die Ordnung nach Teilkapitel.

## 4 · Bauen

**Ablauf mit Agenten** (bei allen 33 Lernpfaden bewährt, höchstens drei bauen gleichzeitig): Einer baut, ein **frischer** prüft und schreibt
nur einen Bericht, der erste setzt ihn um. Danach selber die Bilder und Aufgabenansichten ansehen und einbinden. Die Prüfer fanden kaum
falsche Resultate, aber Aufgaben, die dem Buch oder einer Abschlussprüfung zu ähnlich waren, und entbehrliche Teilaufgaben: beides
ausdrücklich fragen. Beim Ersetzen darf kein Aufgabentyp der Abschlussprüfungen verloren gehen: Er bleibt in anderer Verknüpfung, mit
eigenen Zahlen und eigenem Kontext.
Kompetenzmatrix, Themenseiten und gemeinsame Skripte ändert nur, wer einbindet, und nie, während ein Pre-Flight läuft. Fehlt auf der
Themenseite, was der Lernpfad im Kern übt, wird sie kurz ergänzt (Abschnitt mit `id`), sonst führt «Nachlesen» ins Leere.

1. `scripts/lernpfad_<fach><lg>_<nr>.py` anlegen, Aufbau wie `lernpfad_s1_3.py` (dort stehen die Felder), mit `UMFANG` und `OFFEN_MAX`.
   Was `pruefung` und `werte` können (Lösungsmengen, Intervalle, Punkte, Vektoren, Funktionen), steht im Kopf von `verify_lernpfade.py`.
   Fallen: offene Intervalle als `\left]-2; 3\right[` setzen; eine Zeile «… = 0» muss jede Lösung erfüllen, sonst die Scheinlösung ins Feld
   `schein`; eine Lücke im Auftrag ist `\square`; lange Terme oder Text in jeder Teilaufgabe brauchen `lang=True` bei der Aufgabe.
   Bilder kommen aus `scripts/lernpfad_bild.py` (`graph_frei`, `tafel`, `zug`, `tabelle`, `vztabelle`, `Raum`; liegt eine Achsenzahl oder ein Achsenname auf der Kurve, helfen `schiebe`, `ruecke` und `achse`; vor dem Selberzeichnen nachsehen), Körper und Netze aus
   `scripts/lernpfad_raum.py` (`Koerperbild`, `Blatt`, `netz`, `flach`), Zeichenaufgaben bekommen mit `karo=60` Karopapier auf dem Aufgabenblatt.
2. `python3 scripts/verify_lernpfade.py --nur s1_2 --offen --lose` — rechnet alles nach. «Nicht auswertbar» soll 0 sein. «Lose» sind Teilaufgaben,
   deren Wortlaut der Test nicht mit der Rechnung verbinden kann: selber lesen. Dazu nennt `--lose` Zeilen bei Ungleichungen und Polynomen, die nicht dasselbe sagen wie das Resultat: Fallunterscheidung oder
   Fehler?
3. `python3 scripts/build-lernpfade.py --nur s1_2` — die HTML-Datei ist ganz generiert, nie von Hand ändern.
4. Ist der Lernpfad fertig geprüft, das Kürzel in `scripts/lernpfade_liste.py` eintragen: Von dort lesen beide Skripte, und daraus entsteht die
   Übersicht `lernpfade.html`.
5. Einbinden (§6), dann `build-kompetenzen.py`, `build-seo.py`, `build-suchindex.py`.

**Teilkapitel und «Nachlesen».** Ohne weitere Angabe liest der Erzeuger die Themen aus den Zeilen `folie(…,'Titel'` der Präsentation, die in der
Kompetenzmatrix steht; `LERNEN` nennt die Links. Gibt es keine Präsentation, oder zwei, oder eine mit Aufgabenfolien dazwischen
(`rechtwinkliges-dreieck`, `sinussatz-cosinussatz`), stehen die Teilkapitel in der Datendatei: `SEITE['themen'] = [('Titel', 'grundlagen/g2-3-….html#verfahren'), …]`
in Lernreihenfolge (`p1` ist der erste Eintrag, `LERNEN` entfällt) und `SEITE['einstieg']` mit den Links für «Beginne mit …». Bei
Präsentationen lautet das Ziel `praesentationen/<name>.html#thema=<Foliennummer>`. Jede Zielseite muss in der Kompetenzmatrix unter «Lernen»
stehen, jeder Anker auf der Seite vorhanden sein. Ob der Link «Thema 3» oder «Folie 3» heisst, richtet sich nach der Zählung, die die
Präsentation selbst anzeigt; die Nummern einmal im Browser kontrollieren.

**Grundlagenfach:** gleiches Verfahren, Bereichsfarbe Blau (macht der Erzeuger), `matrix='g2'`, `nav='g2-3'`, Massstab sind die Abschlussprüfungen im
Grundlagenfach und die Kurzserien `kurzserie-glf-*`. Vom Lernpfad des Schwerpunktfachs zum verwandten Thema abgrenzen.

## 5 · Prüfen

| Was | Womit |
|---|---|
| Resultate, Lösungswege, Rechneranzeigen | `verify_lernpfade.py` (im Pre-Flight) |
| Merkt der Test Fehler überhaupt? | `verify_lernpfade.py --gegenprobe`: bei den Resultaten muss «0 nicht gemerkt» stehen |
| Knöpfe, Antippen, Filter, Ordnung, Breite, Druck | `node .claude/tools/pruef-lernpfad.mjs <url> <ordner>` |
| Aussehen | die Bilder und **jede Seite** des Aufgabenblatts ansehen, auch die letzten |
| Fachlich und didaktisch | Skill `check-quali`, beim Bau durch Agenten ein frischer Prüfer, der die Lösungen erst nach dem eigenen Rechnen sieht |

**Was der Selbsttest nicht sieht:** Zahlen, die im Lösungsweg allein im Satz stehen («die Basis ist 2»). Bei der Vorlage sind das 373 von
2526 Ziffern. Sie werden gelesen, nicht gerechnet. Ebenso wenig sieht er unklare Aufträge, Doppelungen und ein falsches Niveau.

## 6 · Einbinden

Fehlt eine Stelle, ist der Lernpfad schwer zu finden:

1. **Kompetenzmatrix:** Feld `lernpfad` je Kompetenz in `scripts/kompetenzen_*.py` (Anker `#k1`, `#k2`, … und `#anwendungen`).
2. **Themenseite:** Kasten «✏️ Aufgaben zum Üben» nach «🧭 Lieber geführt?».
3. **Leitprogramm:** eine Zeile am Schluss (in `scripts/lp/<name>/seite.py`), dann neu bauen.
4. **Übersicht** `lernpfade.html`: entsteht aus `lernpfade_liste.py` (Startseite und Menü «Nachschlagen» zeigen dorthin).
5. **`build-seo.py`** (Tabelle `SEITEN`) und **`build-suchindex.py`** (Kürzel `ÜB`).
6. `README.md`, `CHANGELOG.md`, und den Punkt in `TODO-lernpfade.md` abhaken.

## 7 · Die Seite

Der Kopf ist kompakt: «So arbeitest du» eingeklappt, Übersicht, darunter **eine Zeile** mit zwei Auswahllisten (Niveau, Ordnung) und
dem Druckknopf, auch bei 360 px. Das Aufgabenblatt zeigt die gewählte Ansicht ohne Lösungen: jede Aufgabe mit allen Teilaufgaben am
Stück, danach der Platz zum Lösen aus `platz()` und `platz_ganz()` (geschätzt, höchstens 130 mm; ein Feld `platz` am Teil geht vor). Gespeichert wird nichts. Änderungen am Aussehen gehören in `build-lernpfade.py` und über
die Warteschlange `OFFEN` in `scripts/abgleich.py` auch nach Physik.
