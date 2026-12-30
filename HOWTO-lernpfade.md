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
| Themenseite | Lernen | im Kasten «Lernen», für das Handy |
| Leitprogramm | führt selbst durch Theorie und Aufgaben | **nie verlinkt**, es ist ein Konkurrenzangebot |
| Werkzeuge, Kurzserien | Automatisieren | Kasten nach den Kernaufgaben, kein Ersatz für Aufgaben |
| Simulationen | Verknüpfen | Kasten am Schluss des Abschnitts |

Dass ein Trainer oder das Leitprogramm einen Aufgabentyp schon übt, ist kein Grund, ihn hier wegzulassen.

## 2 · Niveau und Umfang

| Stufe | Massstab | Pilot 1.3 |
|---|---|---|
| **Kern** | Niveau der Abschlussprüfung und der Schwerpunkt-Kurzserien, auch Aufgaben, die mehrere Regeln verknüpfen | 25 Aufgaben, 123 Teile |
| **Vertiefung** | geht bewusst über den Kern hinaus, wie eine Prüfung im Schuljahr | 7 / 23 |
| **Zusatz** | freiwillig, über dem Testniveau | 4 / 8 |
| **Anwendung** | Sachkontext, einfach / mittel / anspruchsvoll, mehrere Kompetenzen | 7 / 16 |

- **Kern und Vertiefung sollen alle sicher können.** So steht es auch auf der Seite.
- **Mengen sind Richtwerte**, keine Vorgabe. Jeder Aufgabentyp des Teilgebiets kommt vor; mit einfachen Aufgaben beginnen.
- Auch andere Formen als Rechnen: Richtig/Falsch mit Begründung, Zuordnen, Ordnen, Begründen, Ablesen.
- **Abgrenzen**, was ins nächste Teilgebiet gehört (beim Piloten: Exponentialgleichungen gehören zu 2.2).
- Das Wort «Prüfung» oder «Abschlussprüfung» steht nicht auf der Seite (Ausnahme: der Verweis auf die Prüfaufgaben der Matrix).

## 3 · Aufgaben schreiben

**Das Repo ist öffentlich.** Keine Aufgaben, Zahlen, Bilder oder Formulierungen aus Lehrbüchern, Sammlungen oder fremden Prüfungen,
auch nicht in Kommentaren. Lehrmittel dienen nur als Massstab für Menge, Typen und Niveau.

1. **Zuerst lesen, was es gibt:** Themenseite, «Teste dich selbst», Aufgabenserie, Leitprogramm mit Gesamttest, Prüfaufgaben der Matrix,
   Kurzserien. Gleiche Typen sind erwünscht, dieselben Zahlen und Sachkontexte nicht.
2. **Titel und Auftrag verraten keine Methode.** «Werte verrechnen», nicht «Mit dem Basiswechsel».
3. **Voraussetzungen stehen im Auftrag** (\(a \gt 0\), \(a \neq 1\)); die Teilaufgaben steigen von leicht zu schwer.
4. **Der Lösungsweg steht für sich** und nennt die Regel, nicht nur die Umformung. Rechnereingaben wie am TI-30X Pro MathPrint.
5. **oHm** erscheint von selbst, wenn der Lehrplan die Kompetenz «auch ohne Hilfsmittel» verlangt und `rechner=False` ist.
6. **Bilder** zeigen nur das Gegebene und werden gross angesehen, bevor sie als fertig gelten.

Felder je Aufgabe und Teil: im Kopf von `scripts/lernpfad_s1_3.py`. Zwei sind leicht zu unterschätzen:

- **`pruefung`** wird aus dem **Auftrag** gebildet, nie aus dem Resultat abgeschrieben. Sonst prüft der Test sich selbst.
- **`lernen`** (`p1`, `p2`, …) nennt das Thema der Präsentation. Es bestimmt den Link «Nachlesen» **und** die Ordnung nach Teilkapitel.

## 4 · Bauen

1. `scripts/lernpfad_<fach><lg>_<nr>.py` anlegen (Kopie des Piloten, Inhalt ersetzen); Kürzel in `PFADE` von
   `build-lernpfade.py` **und** `verify_lernpfade.py`, dort auch `UMFANG` und `OFFEN_MAX`.
2. `python3 scripts/verify_lernpfade.py --offen` — rechnet alles nach; «nicht auswertbar» soll 0 sein.
3. `python3 scripts/build-lernpfade.py` — die HTML-Datei ist ganz generiert, nie von Hand ändern.
4. Einbinden (§6), dann `build-kompetenzen.py`, `build-seo.py`, `build-suchindex.py`.

Der Erzeuger liest die Themen aus den Zeilen `folie(…,'Titel'` der Präsentation. Das geht bei allen 14 Präsentationen des
Schwerpunktfachs, nicht bei `einheitskreis`, `rechtwinkliges-dreieck` und `sinussatz-cosinussatz`. Teilgebiete **ohne** Präsentation
(viele im Grundlagenfach) kann er noch nicht: siehe `TODO-lernpfade.md`.

## 5 · Prüfen

| Was | Womit |
|---|---|
| Resultate, Lösungswege, Rechneranzeigen | `verify_lernpfade.py` (im Pre-Flight) |
| Merkt der Test Fehler überhaupt? | `verify_lernpfade.py --gegenprobe`: bei den Resultaten muss «0 nicht gemerkt» stehen |
| Knöpfe, Antippen, Filter, Ordnung, Breite, Druck | `node .claude/tools/pruef-lernpfad.mjs <url> <ordner>` |
| Aussehen | die Bilder und **jede Seite** des Aufgabenblatts ansehen, auch die letzten |
| Fachlich und didaktisch | Skill `check-quali`, beim Bau durch Agenten ein frischer Prüfer, der die Lösungen erst nach dem eigenen Rechnen sieht |

**Was der Selbsttest nicht sieht:** Zahlen, die im Lösungsweg allein im Satz stehen («die Basis ist 2»). Beim Piloten sind das 339 von
2245 Ziffern. Sie werden gelesen, nicht gerechnet. Ebenso wenig sieht er unklare Aufträge, Doppelungen und ein falsches Niveau.

## 6 · Einbinden

Fehlt eine Stelle, ist der Lernpfad schwer zu finden:

1. **Kompetenzmatrix:** Feld `lernpfad` je Kompetenz in `scripts/kompetenzen_*.py` (Anker `#k1`, `#k2`, … und `#anwendungen`).
2. **Themenseite:** Kasten «✏️ Aufgaben zum Üben» nach «🧭 Lieber geführt?».
3. **Leitprogramm:** eine Zeile am Schluss (in `scripts/lp/<name>/seite.py`), dann neu bauen.
4. **Startseite:** Kachel «Lernpfad» unter «Üben».
5. **`build-seo.py`** (Tabelle `SEITEN`) und **`build-suchindex.py`** (Kürzel `ÜB`).
6. **`nav.js`**, Panel «Ausblick», `README.md`, `CHANGELOG.md`, und den Punkt in `TODO-lernpfade.md` abhaken.

## 7 · Die Seite

Der Kopf ist kompakt: «So arbeitest du» eingeklappt, Übersicht, darunter **eine Zeile** mit zwei Auswahllisten (Niveau, Ordnung) und
dem Druckknopf, auch bei 360 px. Das Aufgabenblatt zeigt die gewählte Ansicht ohne Lösungen: jede Aufgabe mit allen Teilaufgaben am
Stück, danach der Platz zum Lösen aus `platz()`. Gespeichert wird nichts. Änderungen am Aussehen gehören in `build-lernpfade.py` und über
die Warteschlange `OFFEN` in `scripts/abgleich.py` auch nach Physik.
