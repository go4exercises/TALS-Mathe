---
name: einbau
description: Eine extern gebaute HTML-Datei (Simulation, Werkzeug/Trainer oder Präsentation/Foliensatz) prüfen und in die Site einbinden — einordnen, offene Entscheide gebündelt fragen, nach HOWTO-werkzeuge §9 bzw. HOWTO-praesentationen umbauen, Zahlen in python3 nachrechnen, Selbsttest mit Gegenprobe, im Browser ansehen, an allen Stellen einhängen, Pre-Flight und Commit. Aufruf mit dem Pfad der Datei, z. B. /einbau ../Schraegbild-Werkstatt.html. Auch für «prüfe … und binde es ein» oder «als was würdest du … einbinden?».
---

# Extern gebaute Datei einbinden

Argument: Pfad der Datei, meist `../<Name>.html` im Home-Ordner. Ohne Argument nachfragen.
Vom Repo-Wurzelverzeichnis arbeiten. Grundsatz aus `HOWTO-werkzeuge.md` §9: **eigenes Aussehen bleibt,
sonst gelten die Regeln der Site.** Was der Auftraggeber nicht verlangt, wird nicht verbessert.

Vorbilder, je nach Art:

| Art | Vorbild | Anleitung | Ordnerregeln |
|---|---|---|---|
| Werkzeug mit eigenem Aussehen | `werkzeuge/schraegbild-werkstatt.html`, `werkzeuge/parabeltrainer.html` | `HOWTO-werkzeuge.md` §9 | `werkzeuge/CLAUDE.md` |
| Simulation | `simulationen/standardabweichung.html` | `HOWTO-simulationen.md` §9 → §9 Werkzeuge | `simulationen/CLAUDE.md` |
| Präsentation | `praesentationen/sinussatz-cosinussatz.html` (Folien), `einheitskreis.html` (Themenwahl) | `HOWTO-praesentationen.md` | `praesentationen/CLAUDE.md` |

## 1 · Lesen und sichern

```bash
SP=<Scratchpad>; cp ../<Datei>.html $SP/original.html          # Original zum Vergleich, nie ins Repo
wc -lc ../<Datei>.html; grep -c "ß" ../<Datei>.html
grep -n -o -E "(https?:)?//[a-zA-Z0-9.-]+\.[a-z]{2,}[^\"' )]*" ../<Datei>.html | sort | uniq -c   # fremde Hosts
grep -n -o "localStorage\|sessionStorage\|indexedDB\|fetch(\|XMLHttpRequest\|sendBeacon\|createObjectURL\|FileReader" ../<Datei>.html | sort | uniq -c
grep -n -i "mathjax\|katex\|\\\\(" ../<Datei>.html | head
```

Hinweise auf Buch oder Lehrmittel suchen (ugrep verträgt die lange Alternative nicht, darum python3):

```bash
python3 - ../<Datei>.html <<'EOF'
import re, sys
t = open(sys.argv[1], encoding='utf8').read()
W = (r"buch|lehrmittel|verlag|auflage|isbn|kapitel|quelle|seite\s*\d|s\.\s*\d|nr\.\s*\d|band\s*\d|theorieteil|"
     r"übungsteil|arbeitsblatt|dossier|skript\b|heft\b|frommenwiler|marthaler|fundamentum|klett|orell|compendio|"
     r"lambacher|mathbu|©|copyright|lizenz|cc[- ]by|autor")
for m in re.finditer(W, t, re.I):
    print(t.count('\n', 0, m.start()) + 1, repr(t[max(0, m.start() - 60):m.end() + 60]))
EOF
```

Jeden Treffer einordnen: Verweis auf ein Buch, eine Seite, eine Aufgabennummer oder einen fremden Urheber
gehört in Schritt 2 als offener Entscheid (streichen, umformulieren oder mit Quelle belassen). Unbedenklich sind
«im Heft» als Auftrag an die Klasse, eigene Aufgabennummern und die eigene Lizenzzeile. Nach dem Einbau dieselbe
Suche auf der eingebauten Datei: Neu dazu kommt nur die Fusszeile der Site.

Die ganze Datei lesen (bei mehr als ~600 Zeilen in Teilen: Gerüst, Abschnittsköpfe mit
`grep -n "^// ----\|^function \|^const [A-Z]"`, dann die Teile, die rechnen oder Text erzeugen).
Wurde eine Datei schon einmal eingebaut, zuerst `cmp` gegen die eingebaute Fassung bzw. ihr Original.

## 2 · Einordnen und Entscheide bündeln — dann anhalten

Dem Auftraggeber in einer Antwort vorlegen und **erst nach seiner Antwort bauen**
(ausser er hat schon «binde ein» gesagt und es gibt keinen offenen Entscheid):

- **Art** mit Begründung: *führt die Lehrperson* (Präsentation) · *beobachten und Grössen verändern*
  (Simulation) · *selbst zeichnen, rechnen, üben mit Rückmeldung* (Werkzeug). Passt keine Rubrik,
  das sagen und eine neue vorschlagen (so entstand `praesentationen/` am 23.11.2026).
- **Themenseiten und Abschnitte**, aus denen verlinkt wird: `grep -l -i "<Stichwort>" grundlagen/*.html schwerpunkt/*.html`,
  dann `grep -o '<h[23] id="[^"]*">[^<]*'` auf den Treffern. Bei Teilübereinstimmung (z. B. Werkstatt kann Prismen,
  aber keine Zylinder) den Baustein-Text auf das beschränken, was das Werkzeug kann.
- **Formeln**: Hat die Datei Mathematik als HTML-Text (`a²`, `sin α`, Bruch-Spans), fragen: auf MathJax
  umstellen (Präsentationen: ja, so entschieden) oder als vermerkte Ausnahme lassen (Schrägbild-Werkstatt).
- **Hinweise auf Buch oder Lehrmittel** aus Schritt 1, je mit Zeile und Vorschlag.
- **Notation**, die von der Themenseite abweicht: angleichen oder vermerken (bisher immer: vermerken).
- **Aufwandstabelle**: was klein ist, was gross ist, was nicht behebbar ist (z. B. am Handy unlesbar).

## 3 · Umbauen

Datei nach `werkzeuge/`, `simulationen/` oder `praesentationen/` kopieren, Name klein, mit Bindestrich, ohne Nummer.
Nur diese Eingriffe, je mit einem Python-Skript, das jede Ersetzung mit `assert t.count(alt) == 1` absichert:

- `<html lang="de-CH">`, leere SEO- und FUSS-Marken **wörtlich** aus dem Vorbild (samt «— generiert von …»).
  Footer-CSS ins eigene `<style>` (Vorbild kopieren; einzeilig, Farbe aus den Variablen der Datei, im Vollbild/Druck aus).
- Kein fremder Host: Google Fonts → `../schriften.css`; MathJax nur `../vendor/mathjax/tex-svg.js`. Systemschriften dürfen bleiben.
- **Rücklink** auf den Abschnitt der Themenseite (mit Anker), im Aussehen der Datei: Titelfolie, Kopfzeile oder Marke.
  Präsentationen zusätzlich: Fusszeile «· mathe.begreifbar.ch» als absoluter Link.
- Kein Karoraster auf Präsentationsfolien.
- Speicher-Schlüssel → `tals-mathe-<name>-v1` (solange unveröffentlicht), Absatz in `rechtliches.html`,
  der genau sagt, was gespeichert wird — vorher im Code nachweisen, dass nichts übermittelt wird.
- Bedienbarkeit bei 360 px: Leisten umbrechen lassen (`@media (max-width:700px)`), sonst nichts am Aussehen.
- Rechnung zwischen `// ── KERN:ANFANG` und `// ── KERN:ENDE`, ohne DOM. Liegt Rechnung verstreut, in einen Block
  zusammenziehen. Braucht der Test weitere Teile (Texte, Rechenwege), zweites Paar `KERN-ZUSATZ:ANFANG/ENDE`.

**Fallen, die schon Zeit gekostet haben:**

- **Escaping**: TeX in JS-Strings braucht `\\(`. Ein einfacher `\` vor `; , ! :` verschwindet still. Python-Ersetzungen
  mit `r'''…'''`; Testkopien mit absichtlichen Fehlern **mit node bauen** und mit `od -c` kontrollieren — sed, perl und
  Python-Heredocs haben dabei schon falsch ersetzt, und der Test sah dann eine heile Datei.
- **MathJax**: Erweiterungen in `loader.load` vorladen (`tex2svg` arbeitet synchron); Farben in Makros mit `##`
  (`\\color{##1c6fb8}`), `[HTML]` gibt es nicht; `<option>` kann kein MathJax → Klartext in der Liste, TeX auf der Folie;
  Skript-Texte über `mjHTML` (Vorlage in `praesentationen/einheitskreis.html`).
- **CSS des Originals** trifft auch MathJax-SVGs: `.fig svg`, `.karte svg` → `.fig>svg`, `.karte>svg`. Formeln in
  Flex-Leisten mit `gap` in ein `<span>` fassen.
- **Skript sucht ohne Einschränkung** (`querySelectorAll('svg')`): jedes zusätzliche SVG verschiebt die Zuordnung.

## 4 · Prüfen

1. **Jede Zahl** in Aufgaben, Lösungen, Beispielen mit `python3` nachrechnen, bevor die Texte angefasst werden.
2. **Selbsttest** `scripts/verify_<name>.js`: KERN in `node:vm` laden (Zustände von ausserhalb als Platzhalter
   voranstellen, `Math.random` mit festem Startwert), Gegenrechnung in `python3` **auf einem anderen Weg**
   (Konstruktion aus Koordinaten, Abtasten und Halbieren, Formel des Körpers). Bei Werkzeugen mit «Prüfen»: die
   Musterlösung als Eingabe muss angenommen, eine verstümmelte abgelehnt werden. In `preflight.py` in die Liste der
   Selbsttests eintragen.
3. **Gegenprobe**: zwei Fehler absichtlich einbauen (Prüfung immer «richtig», Rechnung um 1 % falsch), Test muss
   anschlagen, dann Original zurück (`cp … .bak` vorher).
4. Präsentationen: `node scripts/verify_praesentationen.js` (klickt jeden Knopf, jeden Regler, jede Option, setzt
   jede Formel).
5. **Browser**: Server `python3 -m http.server 8899 --bind 127.0.0.1`, Playwright aus `node_modules`; 1280×800 (hell
   und, falls die Datei es kann, dunkel), 1024, 360: Konsolenfehler, 404, seitliches Scrollen, Rücklink, Footer, kein
   rohes `\(`. **Jede Folie, jedes Thema, jede Übung im letzten Schritt aufnehmen und die Bilder ansehen.**
   Server danach über den Port beenden (`ss -ltnp | grep :8899` → pid → `kill`), **nicht** mit `pkill -f`
   (trifft die eigene Shell).

## 5 · Einhängen

- Übersicht (`werkzeuge.html` / `simulationen.html` / `praesentationen.html`): Kachel unter Fach und Themenbereich,
  je Themenseite eine Pille mit Anker; Link mit `target="_blank" rel="noopener"` und «(öffnet in neuem Fenster)» im
  `aria-label`, wenn die Datei kein `nav.js` hat.
- Baustein im Abschnitt jeder Themenseite, nach Definition/Beispiel, vor dem Mini-Check
  (`🛠 Werkzeug:` / `🧪 Simulation:` / `📽 Präsentation:`, Link «Zum … (neues Fenster) →»).
- `scripts/build-seo.py` (`SEITEN`, Beschreibung 140–165 Zeichen nachzählen), `scripts/build-suchindex.py`
  (`ZUSATZSEITEN`), beide laufen lassen.
- Pre-Flight: Datei ohne `style.css`/`nav.js` in `EIGENES_SKELETT` (Präsentationen sind als Ordner ausgenommen).
- Absatz in der `CLAUDE.md` des Ordners: was es ist, wo verlinkt, was angepasst wurde, welche Ausnahmen
  (Klartext-Formeln, Notation) auf wessen Wunsch. CHANGELOG-Zeile.
- Änderung am geteilten Werkzeug (`preflight.py`, `nav.js`, Prüfskripte): vorher
  `python3 scripts/abgleich.py --diff scripts/abgleich.py`, dann Eintrag in `OFFEN`.

## 6 · Abschliessen

`python3 .claude/skills/preflight/preflight.py <neue Datei> <geänderte Themenseiten> <Übersicht>`; bei
`nav.js`/`style.css`-Änderungen über alle Seiten. Nur bei `ALLE CHECKS BESTANDEN` committen, danach
`build-seo.py` ein zweites Mal und die Datumsänderung mitcommitten. Commit-Hashes im Bericht mit
`git log --oneline` nachsehen, nicht aus dem Gedächtnis. **Nie pushen.**

Bericht an den Auftraggeber: was angepasst wurde, was bewusst nicht, was geprüft wurde (mit Zahlen), welche Fehler
beim Einbau auftraten und behoben sind, was offen bleibt (Handy, Ausnahmen), und eine Frage, falls ein
weiterer Verlinkungsort naheliegt.
