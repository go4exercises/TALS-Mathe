# CLAUDE.md — werkzeuge/

Lädt nur, wenn Claude an Dateien in `werkzeuge/` arbeitet. Die Regeln für alle Simulationen und Werkzeuge stehen
in der Haupt-`CLAUDE.md` (Projektstruktur), Aufbau und Eintragen in `HOWTO-werkzeuge.md`. Hier: die einzelnen Seiten.

**Alle dreizehn Trainer laufen im gemeinsamen Rahmen** `trainer.css` + `trainer.js` (Klassen `tr-`, HOWTO-werkzeuge §3
«Trainer-Rahmen», Vorbild `systemtrainer.html`): Karte bis zum unteren Bildschirmrand, «Nächster Schritt» oben rechts
im Kopf, Lösung wächst in der Arbeitsfläche unter der Aufgabe, Bedienleiste unten. Geprüft bei 1280×800 und 360×740:
Karte ganz im Fenster, Seite scrollt nicht. Seiteneigenes `<style>` nur noch für Besonderheiten (Palette, Kreis,
Phasen, Verlauf). Was mehrere Trainer brauchen, gehört in `trainer.css`, nicht in die Seiten. In Zeichenketten im
Skript `'</div>'` nicht unausgeglichen notieren — die div-Bilanz des Pre-Flights zählt sie mit.

**Alle dreizehn Trainer haben die Taste «Nächster Schritt»** (seit 11.10.2026): Sie deckt die Lösung Schritt für Schritt
auf, jeder Schritt mit Kopf «Schritt n · Bezeichnung» (Regel bzw. Operation, nie nur «Schritt 2»). Zählt nicht als
Fehler, aber nicht mehr als «auf Anhieb»; nach dem letzten Schritt ist die Aufgabe abgeschlossen (Notationstrainer:
Karte dreht sich um und geht zurück in Fach 1). Eingabe-Trainer bilden die Schritte im Kern mit `schrittListe(a)`
→ `[{ titel, zeilen }]`, gezeigt von `wegHtml(a, k)`; ihre Selbsttests prüfen Titel und dass keine Wegzeile verloren
geht. Strategie- und Systemtrainer führen den nächsten passenden Schritt aus (Taste N) und schreiben jeden Schritt mit
Kopf in den Verlauf. Einheitskreistrainer: Schritte stehen neben `herleitung()` ein zweites Mal, der Selbsttest
meldet, wenn sie auseinanderlaufen.

- `werkzeuge/notationstrainer.html` — Lernkartei (3 Fächer, Stand in `localStorage` unter
  `tals-mathe-notationstrainer-v1`, in `rechtliches.html` genannt) zur Notation von
  𝔻, 𝕃 und Intervallen mit wechselnder Grundmenge. Die Karten stehen als Array `KARTEN`
  im Seitenskript und nennen das **Ergebnis** der Rechnung, nicht die Aufgabe — geübt wird
  nur die Schreibweise; jede Lösung vor dem Eintrag mit `python3` nachrechnen. Verlinkt aus
  g2.1 (`#definition`); seit 10.10.2026 nur Grundlagenfach (116 Karten, die 25 des
  Schwerpunktfachs und der Fach-Filter sind entfernt). Bis 10.10.2026 lag er als `notationstrainer.html` im Root.
- `werkzeuge/strategietrainer.html` (seit 10.10.2026): Zufallsaufgaben aus sieben Bereichen —
  lineare, quadratische und Bruchgleichungen, Faktorisieren, Bruchterme, lineare Systeme und Systeme
  mit Parabel (SF). Man wählt den nächsten Schritt aus einer festen Liste je Familie (Gleichungen 15,
  Terme 10, Systeme 7); das Werkzeug führt ihn aus (✓), weist einen erlaubten Umweg grau ab (≈) oder
  begründet den Fehlgriff (✗; Tipp beim zweiten, Lösung beim dritten). Aufgaben werden von hinten
  gebaut, gerechnet wird exakt (Brüche, Wurzeln, ganzzahlige Paare). Der Kern steht zwischen
  `KERN:ANFANG`/`KERN:ENDE` und wird von `scripts/verify_strategietrainer.js` (im Pre-Flight) mit
  Zufallsaufgaben durchgespielt: alle Wege, Lösungen gegen die gestellte Aufgabe, Terme an
  Zufallsstellen, 𝔻 gegen den Nenner. Neue Vorlage oder Regel → dort zuerst grün. Vorwahl über
  `#bereich=fakt,bruchterm` (kein `?`: `check_sim_wz` liest die Adresse bis `#` als Dateinamen).
  Verlinkt aus g1.3, g2.2a, g2.2b, g2.3, s2.2a, s3.1. Weitere Trainer-Ideen: `../TODO-trainer-mathe.md`.
- `werkzeuge/rechentrainer.html` (seit 11.10.2026): Rechnen ohne Taschenrechner (GF 1.1/1.2) in sechs
  Themen — Hierarchie der Operationen, Vorzeichen, Brüche, Bruch–Dezimal–Prozent, Perioden, Zahlenmengen. Kern ist die
  **Fehlerdiagnose**: Jede Aufgabe wird zusätzlich mit typischen Denkfehlern gerechnet (Parser mit
  umschaltbaren Regeln: Strich vor Punkt, −3² als 9, a − (−b) als a − b …); trifft die Antwort einen
  davon, nennt die Rückmeldung den Fehler mit Link (`FEHLER`). Lösungsweg Stufe für Stufe nach g1.1.
  Vorwahl `#thema=reihenfolge,vorzeichen`. Selbsttest `scripts/verify_rechentrainer.js` rechnet jede
  Aufgabe in `python3` mit `Fraction` nach.
- `werkzeuge/einheitskreistrainer.html` (seit 11.10.2026, erweitert 07.12.2026): Grad ↔ Bogenmass, exakte Werte von sin/cos/tan
  (Palette, Diagnose: Vorzeichen, sin/cos bzw. 30°/60° vertauscht, Kehrwert, «nicht definiert»), vom Wert zum Winkel (Punkte am
  Kreis anklicken). Seit 07.12.2026 dazu «Gleichungen lösen» (`gleichung`: alle Lösungen in [0°; 360°[ bzw. [0; 2π[, auch
  Taschenrechnerwerte und k·f(φ) + b = d (auch k negativ, exakt oder ohne Lösung), Eingabe als Liste mit «;» oder «keine»,
  Toleranz halbe Rundungsstelle in Grad, 0.001 im Bogenmass (wer φ₁ rundet und dann π − φ₁ rechnet, rundet zweimal), Denkfehler
  `cos180`, `sin360`, `umkehrSymTan`, `umkehrVz`, Winkelmass, `umformen`, `umformenVz`), «Symmetrien» (`symmetrie`: wahr/falsch nach der
  Tabelle in g5-4 `#symmetrie`) und «Terme vereinfachen» (`terme`: Kandidaten mit Vorzeichen- und sin/cos-Ablenkern). Vorwahl
  `#teil=gleichung,symmetrie,terme&mass=rad`. Verlinkt aus g5.1, g5.4 (auch `#symmetrie`) und g5.5 (`#schemata`). Selbsttest
  `scripts/verify_einheitskreistrainer.js`: python3 löst jede Gleichung durch Abtasten und Halbieren, rechnet Symmetrieregeln an
  vielen Stellen und Terme an 37 Stellen nach.
- `werkzeuge/termtrainer.html` (seit 11.10.2026): Terme umformen (GF 1.3, SF 1.1) in sieben Themen — Zusammenfassen,
  Klammern, Klammer mal Klammer, binomische Formeln, Ausklammern, Faktorisieren, Bruchterme kürzen. Die Eingabe
  (`3x^2-2x+1`, `2x(x+3)(x-3)`, `(x-3)/(x+3)`) wird exakt als Quotient zweier Polynome verglichen; die Form
  (ausmultipliziert, vollständig faktorisiert, gekürzt) am Syntaxbaum. Aufgaben stehen als Eingabetext,
  Lösungsweg und Denkfehler ebenso (`diag`, `FEHLER`). Vorwahl `#thema=binome,faktorisieren`. Selbsttest
  `scripts/verify_termtrainer.js` wertet alles in `python3` mit `Fraction` aus und prüft Unzerlegbarkeit.
- `werkzeuge/gesetzetrainer.html` (seit 11.10.2026): Potenz-, Wurzel- und Logarithmengesetze (GF 1.4, SF 1.2, 1.3),
  Bereiche wählbar (`#bereich=potenzen,wurzeln,rational,logarithmen`; `wurzeln` nur GF-1.4-Stoff mit
  ⁿ√x = x^{1/n}, m/n-Exponenten im Bereich `rational` (SF)). Antwort in Feldern einer Zielform (`ziel`, z.B.
  `x^{{n}}`, `{k}\sqrt{{r}}`); Potenzterme als Exponentenbäume, Denkfehler durch umgeschaltete Regeln
  (`expo(x, 'p1mal')` …), dazu «Regel prüfen» (`FALLEN`). Selbsttest `scripts/verify_gesetzetrainer.js` rechnet
  in `python3` unabhängig nach (Wurzeln als `(x**m)**(1/n)`, `math.log`).
- `werkzeuge/systemtrainer.html` (seit 11.10.2026): lineare Gleichungssysteme (GF 2.3) in vier Themen — 2×2 lösen,
  Sonderfälle 2×2, 3×3 lösen, Lösungsfall erkennen (`#thema=zwei,sonder,drei,lage`). Seit 11.10.2026 ein **Trainer für
  das Vorgehen, nicht für das Rechnen**: Man wählt konkrete Schritte, das Werkzeug führt sie aus. Phasen: Verfahren
  wählen oder zuerst umformen (ordnen, nach einer Variablen auflösen, vervielfachen; beide Reihenfolgen gehen) →
  vorbereiten → anwenden (einsetzen, gleichsetzen, I ± II) → Gleichung mit einer Variablen deuten (auflösen,
  Widerspruch, immer wahr) → zurück einsetzen; bei 3×3 davor Variable und Gleichung zum Eliminieren. Bewertung wie
  im Strategietrainer: ok / um (Umweg, grau, kein Fehler) / x (Begründung, Code für die Bilanz), Tipp beim zweiten,
  Schritt beim dritten Fehlgriff. Die Eingabe von 𝕃 gibt es nicht mehr; 𝕃 schreibt das Werkzeug ans Ende des Wegs.
  Erzeuger mit Formen std, roh (ungeordnet), nach x oder y aufgelöst. Selbsttest `scripts/verify_systemtrainer.js`:
  je Aufgabe vier Zufallswege über passende Schritte, nie eine Sackgasse, Ende beim Gauss-Ergebnis, jede Art von
  Schritt und Fehlgriff kommt vor; python3 prüft jede Zeile jedes Wegs gegen den Zeilenraum.
  `STATISTIK.widerspruch` muss 0 bleiben, sonst verwirft der Erzeuger kaputte Wege still.
- `werkzeuge/zehnerpotenztrainer.html` (seit 07.12.2026): wissenschaftliche Notation (umschreiben, zurück, normieren), Summen
  und Differenzen mit verschiedenen Exponenten, Vorsilben Piko bis Tera und Zahlwörter (Billion = \(10^{12}\)), Flächen- und
  Volumeneinheiten (Liter, Milliliter, Mikroliter), kurze Sachaufgaben. Vorwahl `#thema=notation,summe,vorsilben,einheiten,sach`.
  Exakt mit BigInt-Zahlen `{ c, e }`; Antwort als Mantisse und Exponent, nicht normierte Mantisse = Hinweis, kein Fehler.
  Produkte und Quotienten übt der Gesetzetrainer (`wissenschaftlich`), hier nicht. Verlinkt aus g1.4 (`#wissenschaftlich`).
  Selbsttest `scripts/verify_zehnerpotenztrainer.js`: python3 liest jede Aufgabe aus dem angezeigten Text und rechnet mit
  `Fraction` und eigenen Tabellen nach; jsdom spielt zwei Runden.
- `werkzeuge/parametertrainer.html` (seit 07.12.2026): quadratische Gleichungen mit Parameter — für welche Werte keine, genau eine
  oder zwei Lösungen. Themen `#thema=anzahl,sonderfall,achse,gerade` (Parameter in \(b\) oder \(c\); vor \(x^2\) mit
  Sonderfall zuerst wie g2.2b; Parabel und \(x\)-Achse; Parabel und Gerade). Schritte: Gleichsetzen bzw. Sonderfall, \(D(k)\)
  (Auswahl mit Denkfehlern), Grenzfall \(D = 0\) (Eingabe, exakt, auch `±4`, Taste «\(D\) wird nie null»), Bereich (Auswahl,
  Bedingung in Worten, Intervallschreibweise der Site). Gleichungssysteme mit Parameter bewusst nicht. Verlinkt aus g2.2b
  (`#parameter`) und g3.3 (`#diskriminante`). Selbsttest `scripts/verify_parametertrainer.js`: python3 zählt die Lösungen über den
  Scheitel statt über \(D\) an je drei Stellen jedes Bereichs und an jedem Grenzwert.
- `werkzeuge/steckbrieftrainer.html` (seit 07.12.2026): Funktionsgleichungen aus Angaben aufstellen (`#thema=gerade,parabel,schnitt`):
  Geraden aus zwei Punkten, Punkt und Steigung, parallel bzw. senkrecht; Parabeln aus Scheitel und Punkt, Nullstellen und Punkt,
  zwei Punkten bei bekanntem \(a\) oder bekannter Symmetrieachse; Schnittpunkte Parabel/Gerade und grösster vertikaler Abstand.
  Schreibweise der Themenseiten (\(m, b\); \(S(u \mid v)\); \(a, b, c\)), nicht die des Parabeltrainers, der Gleichungen aus dem
  Graphen abliest. Exakt mit Brüchen, Eingabe auch als Bruch; Kontrolle im Graphen. Verlinkt aus g3.2 (`#gleichung-aufstellen`)
  und g3.3 (`#aufstellen`). Selbsttest `scripts/verify_steckbrieftrainer.js`: python3 mit `Fraction` setzt die Angaben ein, löst
  die Schnittpunkte selbst und tastet den Abstand ab.
- `werkzeuge/kennzahlentrainer.html` (seit 07.12.2026): Datenanalyse (GF 4.2, 4.3), Themen `#thema=mitte,quartile,boxplot,haeufigkeit,ausreisser`
  und «Eigene Daten auswerten» (`#thema=eigene`). Konventionen wie g4.3: Quartile als Median der unteren bzw. oberen Hälfte, bei
  ungeradem \(n\) ohne Median; Ausreisser über \(1.5 \cdot \text{QD}\). Boxplot-Aussagen zählt der Erzeuger in den Daten nach
  (`passt`). Verlinkt aus g4.2 und g4.3 (`#darstellungen`). Selbsttest `scripts/verify_kennzahlentrainer.js`: python3 mit
  `statistics`, Quartile über Indizes, Aussagen nachgezählt; jsdom spielt zwei Runden und Eigene Daten.
- Die Kachel «Ansatz-Trainer» in `werkzeuge.html` (seit 07.12.2026) führt zur Animation in g2.M (`#trainer`); eine eigene Datei
  gibt es dafür nicht.
- `werkzeuge/winkeltrainer.html` (seit 30.11.2026, Idee aus der Präsentation Planimetrie): fehlende Winkel bestimmen und
  begründen, in vier Themen (`#thema=geraden,dreieck,kreis,vieleck`): Winkel an Geraden (Scheitel-, Neben-, Stufen-,
  Wechselwinkel), im Dreieck (Winkelsumme, Aussenwinkelsatz, Basiswinkel, Beweisfigur mit Parallele), am Kreis (Zentri- und
  Peripheriewinkel, Thales) und «Vielecke, Viereck und Kreis» (Zentri-, Innenwinkel und Winkelsumme im regelmässigen
  \(n\)-Eck, \(n\) aus dem Innenwinkel, Sehnenviereck, Tangentenviereck). Je Schritt zuerst die Begründung aus der Liste des
  Themas (`REGELN`, Bewertung ok/um/x wie im Systemtrainer), dann der Wert (Denkfehler-Werte `falle`). Mehrschrittige Aufgaben
  mit Hilfswinkel \(\varepsilon\). Jede Figur ist massstäblich aus denselben Zufallswerten gebaut wie die Aufgabe (`fig.winkel`
  mit Scheitel, Schenkelpunkten und Wert). Peripheriewinkel und Thales stehen auf keiner Themenseite; die Bilanz verweist dafür
  auf die Präsentation Planimetrie (`#thema=3`). Verlinkt aus g5.1 (`#typen`), g5.2a (`#darstellungen`), g5.2b (`#typen`).
  Selbsttest `scripts/verify_winkeltrainer.js`: python3 misst jeden Winkel jeder Figur nach, dazu Winkelsumme, \(n\) und das
  Tangentenviereck aus der Zeichnung; Denkfehler ≠ Lösung; die Seite wird in jsdom zwei Runden lang gespielt.
- `werkzeuge/kongruenztrainer.html` (seit 30.11.2026): Zu drei gegebenen Stücken (Skizze, nicht massstäblich) den Fall wählen
  (SSS, SWS, WSW, WWS, SsW, sSW, WWW — Schreibweise von g5.2a, WWS aus g5.3), dann die Anzahl Dreiecke (0, 1, 2, unendlich viele),
  im Thema «Womit rechnen?» dazu den ersten Satz (Cosinus-, Sinussatz, Winkelsumme; bei WSW gelten Winkelsumme und
  Sinussatz wie in g5.3). Danach die Dreiecke massstäblich, bei sSW mit Zirkelkreis. Themen `#thema=eindeutig,ssw,grenz,satz`.
  Verlinkt aus g5.2a (`#kongruenz`) und g5.3 (`#strategie`). Selbsttest `scripts/verify_kongruenztrainer.js`: python3
  konstruiert jedes Dreieck aus Koordinaten (Kreise, Strahlen, Kreis und Strahl), vergleicht Anzahl, Lösungen und die erste
  Rechnung; die Seite wird je Thema zwei Runden lang gespielt.
- `werkzeuge/parabeltrainer.html` (seit 29.10.2026): Geraden- und Parabeltrainer (GF 3.2, 3.3), **bewusste Ausnahme vom
  Trainer-Rahmen**: extern gebaut und auf Wunsch des Auftraggebers fast unverändert übernommen, mit eigenem `<style>`,
  ohne `nav.js`, `style.css` und Taste «Nächster Schritt». Er **öffnet in einem neuen Fenster**: Baustein auf g3.2
  (`#gleichung-aufstellen`) und g3.3 (`#darstellungen`) und Kachel in `werkzeuge.html` mit `target="_blank"`. Darum steht
  die Datei in `EIGENES_SKELETT` des Pre-Flights (kein `page-wrap`, keine nav). Angepasst wurde nur der Rahmen:
  HTML-Gerüst, `../schriften.css` statt Google Fonts (Titelschrift Source Sans 3 statt Bricolage Grotesque),
  `../vendor/mathjax/tex-svg.js` statt CDN, SEO- und FUSS-Marken samt `.site-footer`-Regel im `<style>`, KERN-Marken.
  Zwei Modi (Zeichnen: Gleichung → Graph, Ablesen: Graph → Gleichung), vier Formen (Gerade `mx + q`, Scheitelform,
  Produktform, Grundform; seit 07.12.2026 so benannt, vorher «allgemeine Form»), Zufallsaufgaben oder eigene Parameter, Punkte setzen oder vorführen, Skizze mit
  Abweichungsprüfung. Kein `localStorage`. Gerechnet wird exakt mit der Bruchklasse `Q`. **Notation weicht von den
  Themenseiten ab** (`q` statt `b`, «Produktform» statt «Linearfaktorform», \(x_S, y_S\) statt \(u, v\)) — vom
  Auftraggeber so übernommen. Selbsttest `scripts/verify_parabeltrainer.js`: je Form und Modus 2000 Zufallsaufgaben,
  jeder Zielpunkt eines Zeichenschritts exakt auf dem Graphen, Formen, Nullstellen und Rückwege (`mkParABC`,
  `mkParRoots`) in `python3` mit `Fraction` nachgerechnet, Schritttexte ohne `undefined`/`NaN`/Dezimalkomma.
  Die Zustandsvariablen `F` und `form` stehen als `let` im Kern; der Test setzt sie über `setze()`.
- `werkzeuge/schraegbild-werkstatt.html` (seit 24.11.2026): Schrägbild-Werkstatt (SF 4.1), **zweite bewusste Ausnahme
  vom Trainer-Rahmen** nach HOWTO-werkzeuge §9: extern gebaut, eigenes Aussehen (auch dunkler Modus), Systemschriften,
  ohne `nav.js` und `style.css`, öffnet in einem neuen Fenster (Bausteine in s4.1 `#definition`, s4.2a `#typen` — dort nur Prismen genannt — und s4.2b `#definition` — dort nur die Pyramide —, Kachel in
  `werkzeuge.html` unter SF 4 Geometrie). Darum in `EIGENES_SKELETT`. Körper als Schrägbild oder in der
  Dreitafelprojektion von Hand zeichnen (Stift, Maus, Lineal), Erkennung baut daraus einen 3D-Körper, «Prüfen» vergleicht
  mit der Vorlage; neun Übungen (`TASKS`), Beispiele mit den fünf platonischen Körpern (`EXAMPLES`), drehbares Modell,
  Netz, Details mit Oberfläche und Volumen, Druck mit Bastelbogen. Angepasst nur: `lang`, SEO-/FUSS-Marken mit
  einzeiligem Footer (`.site-footer` mit `var(--muted)`), Rücklink im Kopf (`.brand small a`), Speicher-Schlüssel
  `tals-mathe-schraegbild-werkstatt-v1` (nur die Häkchen im Druckdialog; Absatz in `rechtliches.html`; Zeichnungen
  nur als Datei über «Speichern»/«Laden»), KERN-Marken. **Formeln bleiben Klartext** (Details: «½ · a · b», «√(…)»),
  auf Wunsch des Auftraggebers vom 24.11.2026 — kein MathJax in dieser Datei.
  Zwei Blöcke für den Selbsttest: `KERN` (Geometrie bis Prüfen) und `KERN-ZUSATZ` (Details, Drucken, Striche aus einem
  Modell). `scripts/verify_schraegbild.js` lädt beide mit Platzhaltern für DOM und Zeichenblatt: Musterlösung jeder Übung
  als Handzeichnung (mit Zittern) muss in Schrägbild und Dreitafel «Richtig» ergeben, mit fehlender Kante nicht;
  Oberfläche und Volumen aller Körper in python3 aus den Flächen und mit der Formel des Körpers, Euler.
  Braucht das Skript einen weiteren Zustand von ausserhalb der Blöcke, gehört er in die Platzhalter des Tests.
- `kurzserien/` (seit 07.12.2026, eigener Ordner neben `werkzeuge/`): **40 gemischte Serien mit Zeitlimit**, je zehn ohne
  (`oh`) und mit Hilfsmitteln (`mh`) für Grundlagenfach (`glf`) und Schwerpunktfach (`spf`), Namen
  `kurzserie-<fach>-<oh|mh>-<nn>.html`; Übersichten `grundlagenfach.html` und `schwerpunktfach.html`, verlinkt aus
  `werkzeuge.html` (Abschnitt «Gemischte Serien», Anker `#kurzserien-gf`/`#kurzserien-sf`, zuoberst je Fach), nicht von
  den Themenseiten (jede Serie mischt alle Themenbereiche; der Weg führt umgekehrt aus der Auswertung zur Themenseite).
  Extern gebaut, eigenes Aussehen, ohne `nav.js`/`style.css` (Ordner im Pre-Flight vom Skelett-Check ausgenommen),
  öffnet im selben Fenster. Feste Aufgaben im Objekt `SERIE` (JSON) je Datei, Auswertung bei Abgabe oder Ablauf der Uhr;
  kein Speicher. Beim Einbau angepasst (Auftrag 07.12.2026): **nie «Prüfung»/«Abschlussprüfung»**, keine
  Herkunftssätze, Verweise relativ, lokales MathJax und `../schriften.css`, Liter gross, Definitionsmenge/Wertemenge,
  Fusszeile der Site, Trainer-Verweise ergänzt (Zehnerpotenz-, Steckbrief-, Parameter-, Kennzahlen-, Ansatz-Trainer),
  breite Formeln am Handy scrollbar. Alle 200 Aufgaben wurden beim Einbau unabhängig mit python3 nachgerechnet; drei
  Befunde korrigiert. **Notation vermerkt:** «GLF»/«SPF» in den Titeln, \(\mathbb{D}\) für die Definitionsmenge.
  Selbsttest `scripts/verify_kurzserien.js` (python3 liest die Musterzahlen mit `fractions` gegen Sollwert und Fallen;
  jsdom wertet jede Serie mit Musterantworten, leer und mit Fallenwerten aus; Verweise samt Anker und Paralleltaufgabe).
  Neue Aufgabe: Sollwert vorher mit python3 nachrechnen.
  Home-Knopf seit 01.01.2027 vor dem Rücklink (`.marke`), aus `../heim.css`.
