#!/usr/bin/env python3
"""
Generator für die HTML-Druckseiten der g4-Themen (Datenanalyse).
Erzeugt 12 Dateien: g4-1, g4-2, g4-3 × {handout, formelauszug, teste-dich-selbst, aufgabenserie}.

Pattern-Vorlage: downloads/grundlagen/g5-1-grundlagen/*.html (schlanker Stil).
"""
import os

# ─── Header-Skelett (gleich für alle 4 Druckseiten-Typen) ─────────
HEAD_FULL = '''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{druck_titel} · {thema_titel} — Mathe begreifbar</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&family=Source+Sans+3:ital,wght@0,300;0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../print.css">
{extra_style}<script>
MathJax = {{
  tex: {{ inlineMath: [['\\\\(','\\\\)']], displayMath: [['\\\\[','\\\\]']] }},
  svg: {{ fontCache: 'global', scale: {mj_scale} }},
  options: {{ skipHtmlTags: ['script','noscript','style','textarea'] }}
}};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
</head>
<body>

<div class="druck-bar no-print">
  <a class="db-back" href="../../../grundlagen/{themenseite}#downloads">← zurück zur Themenseite</a>
  <span class="db-info">{druck_titel} · A4 · Bereit zum Drucken</span>
  <button class="db-print" onclick="window.print()">Seite drucken</button>
</div>

<div class="druck-wrapper">

  <header class="doc-kopf">
    <div class="dk-bereich">Mathe begreifbar · Grundlagenfach · {nr} {thema_titel}</div>
    <h1>{druck_titel_h1}</h1>{subtitle}
  </header>

{body}

</div>

</body>
</html>
'''

FORMELAUSZUG_EXTRA_STYLE = '''<style>
  body { font-size: 10pt; }
  .druck-wrapper h2 { font-size: 12pt; margin-top: 4mm; }
  .druck-wrapper p { margin: 0 0 1.5mm; font-size: 9.5pt; }
  .druck-wrapper table.ftb-tabelle { font-size: 9.2pt; margin: 2mm 0; }
  .druck-wrapper table.ftb-tabelle th,
  .druck-wrapper table.ftb-tabelle td { padding: 1.2mm 2mm; }
</style>
'''


def render(druck_titel, druck_titel_h1, themenseite, nr, thema_titel,
           body, subtitle='', extra_style='', mj_scale=1.0):
    sub = ('\n    <p style="margin-top:2mm;font-size:9.5pt;color:var(--tinte-2)">' +
           subtitle + '</p>') if subtitle else ''
    return HEAD_FULL.format(
        druck_titel=druck_titel, druck_titel_h1=druck_titel_h1,
        themenseite=themenseite, nr=nr, thema_titel=thema_titel,
        body=body, subtitle=sub, extra_style=extra_style, mj_scale=mj_scale
    )


# ════════════════════════════════════════════════════════════════════
# G4-1 — Grundlagen Datenanalyse
# ════════════════════════════════════════════════════════════════════
G4_1 = dict(themenseite='g4-1-grundlagen.html', nr='4.1', thema_titel='Grundlagen Datenanalyse')

G4_1_HANDOUT = '''  <h2>1. Grundbegriffe</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definition</div>
    <p>Die <strong>Grundgesamtheit</strong> ist die Menge <em>aller</em> Objekte, über die eine Aussage getroffen werden soll. Eine <strong>Stichprobe</strong> ist eine Teilmenge der Grundgesamtheit, die tatsächlich untersucht wird. Der <strong>Stichprobenumfang</strong> \\(n\\) ist die Anzahl ihrer Elemente. Werden alle Objekte der Grundgesamtheit untersucht, heisst das <strong>Vollerhebung</strong>.</p>
    <p>Jedes untersuchte Objekt ist ein <strong>Merkmalsträger</strong> (Anna), die untersuchte Eigenschaft ist das <strong>Merkmal</strong> (Lernzeit), der Wert dazu ist die <strong>Ausprägung</strong> (3 h).</p>
  </div>

  <h3>Urliste, sortierte Liste, Rang</h3>
  <p>Die <strong>Urliste</strong> enthält alle erhobenen Werte in der Reihenfolge der Erhebung. Wird sie aufsteigend sortiert, entsteht die <strong>sortierte Liste</strong>. Der <strong>Rang</strong> eines Wertes ist seine Position in der sortierten Liste. Gleiche Werte belegen mehrere Ränge.</p>
  <p>Beispiel: Aus der Urliste 7, 3, 9, 3, 5 wird die sortierte Liste 3, 3, 5, 7, 9 mit \\(n = 5\\). Der Wert 3 belegt die Ränge 1 und 2, der Wert 9 hat den Rang 5.</p>

  <table class="ftb-tabelle">
    <thead><tr><th>Begriff</th><th>Bedeutung</th></tr></thead>
    <tbody>
      <tr><td class="li">Grundgesamtheit</td><td>alle Objekte, über die eine Aussage gemacht werden soll</td></tr>
      <tr><td class="li">Stichprobe</td><td>tatsächlich untersuchte Teilmenge</td></tr>
      <tr><td class="li">Merkmal / Ausprägung</td><td>untersuchte Eigenschaft / ihr Wert</td></tr>
      <tr><td class="li">Stichprobenumfang \\(n\\)</td><td>Anzahl Elemente der Stichprobe</td></tr>
      <tr><td class="li">Urliste</td><td>Werte in Erhebungsreihenfolge</td></tr>
      <tr><td class="li">Sortierte Liste</td><td>aufsteigend sortierte Urliste</td></tr>
      <tr><td class="li">Rang</td><td>Position in der sortierten Liste</td></tr>
    </tbody>
  </table>


  <h2>2. Merkmalstypen</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definition</div>
    <p>Der Typ hängt von der Bedeutung der Werte ab, nicht von der Schreibweise: Eine Postleitzahl ist eine Zahl und trotzdem kategorial. Vom Typ hängt ab, welches Diagramm und welche Masszahl passen.</p>
  </div>

  <table class="ftb-tabelle">
    <thead><tr><th>Typ</th><th>Bedeutung</th><th>Beispiele</th></tr></thead>
    <tbody>
      <tr><td class="li"><strong>kategorial: nominal</strong></td><td>Namen ohne Reihenfolge</td><td class="li">Lieblingsfach, Augenfarbe, Postleitzahl</td></tr>
      <tr><td class="li"><strong>kategorial: ordinal</strong></td><td>Stufen mit Reihenfolge</td><td class="li">T-Shirt-Grösse, Zufriedenheit, Schulnote</td></tr>
      <tr><td class="li"><strong>diskret</strong></td><td>Zahlen, nur einzelne Werte möglich</td><td class="li">Kinderzahl, Würfelaugen, Anzahl Fehler</td></tr>
      <tr><td class="li"><strong>stetig</strong></td><td>Zahlen, beliebig fein abstufbar</td><td class="li">Körpergrösse, Wartezeit, Temperatur</td></tr>
    </tbody>
  </table>

  <div class="block block-tipp">
    <div class="block-titel">💡 Faustregel</div>
    <p>Bei diskreten Daten passt das <em>Balkendiagramm</em>, bei stetigen das <em>Histogramm</em>, bei kategorialen das <em>Kuchen- oder Balkendiagramm</em>. Einen Mittelwert bildet man nur bei diskreten und stetigen Daten. Notendurchschnitte sind üblich, obwohl Noten ordinal sind.</p>
  </div>


  <h2>3. Tabellenkalkulation als Werkzeug</h2>

  <p>Bei mehr als ca. 20 Werten ist Handrechnung ineffizient. Standard-Werkzeuge: <strong>Microsoft Excel</strong>, <strong>LibreOffice Calc</strong>, <strong>Google Sheets</strong>. Die Funktionsnamen unterscheiden sich (deutsch / englisch), die Logik ist identisch.</p>

  <table class="ftb-tabelle">
    <thead><tr><th>Aufgabe</th><th>deutsch</th><th>englisch</th></tr></thead>
    <tbody>
      <tr><td class="li">Anzahl Werte</td><td>=ANZAHL(A1:A100)</td><td>=COUNT(A1:A100)</td></tr>
      <tr><td class="li">k-kleinster Wert (Rang k)</td><td>=KKLEINSTE(A:A;k)</td><td>=SMALL(A:A;k)</td></tr>
      <tr><td class="li">Häufigkeiten</td><td>=ZÄHLENWENN(A:A;"Wert")</td><td>=COUNTIF(A:A;"Wert")</td></tr>
      <tr><td class="li">Anteil</td><td>=ZÄHLENWENN(A:A;3)/ANZAHL(A:A)</td><td>=COUNTIF(A:A;3)/COUNT(A:A)</td></tr>
      <tr><td class="li">Maximum / Minimum</td><td>=MAX(A:A) / =MIN(A:A)</td><td>=MAX(A:A) / =MIN(A:A)</td></tr>
    </tbody>
  </table>

  <div class="block block-tipp">
    <div class="block-titel">💡 Sortier-Trick mit KKLEINSTE und ZEILE()</div>
    <p>Eine ganze Liste sortiert in eine Hilfsspalte schreiben? Statt manuell <code>=KKLEINSTE(A:A;1)</code>,
    <code>=KKLEINSTE(A:A;2)</code>, … einzutippen, in die Hilfsspalte (z.B. Spalte B ab Zeile 1) eintragen:</p>
    <pre style="font-family:var(--mono);font-size:9pt;background:#f5f5f5;padding:2mm;margin:1mm 0">=KKLEINSTE($A$1:$A$100; ZEILE())</pre>
    <p>und nach unten ziehen. <code>ZEILE()</code> liefert in Zeile 1 die Zahl 1, in Zeile 2 die 2 usw. —
    so wird automatisch der 1., 2., 3., … kleinste Wert berechnet. Steht in Zeile 1 eine Überschrift und
    beginnen die Werte in Zeile 2, braucht es <code>ZEILE()-1</code>.</p>
  </div>


  <h2>4. Datengewinnung und Datenqualität</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Qualitätsmerkmale</div>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>Repräsentativität</strong> — bildet die Stichprobe die Grundgesamtheit treu ab? Am besten gelingt das, wenn das Los entscheidet (<strong>Zufallsstichprobe</strong>).</li>
      <li><strong>Stichprobenumfang</strong> — je grösser \\(n\\), desto kleiner die zufälligen Schwankungen. Gegen eine einseitige Auswahl hilft ein grosses \\(n\\) nicht.</li>
      <li><strong>Objektivität</strong> — würde eine andere Person dieselben Werte messen?</li>
      <li><strong>Genauigkeit</strong> — passt die Messpräzision zum Zweck? (Körpergrösse auf cm, nicht auf 0.001 mm.)</li>
    </ul>
  </div>

  <div class="block block-fehler">
    <div class="block-titel">⚠ Häufige Fehlerquellen</div>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>Auswahl-Bias</strong> — ein Teil der Grundgesamtheit fehlt, zum Beispiel Personen ohne Internet bei einer Online-Umfrage.</li>
      <li><strong>Selbstselektion</strong> — wer freiwillig antwortet, ist nicht zufällig ausgewählt.</li>
      <li><strong>Antwort-Bias</strong> — viele antworten so, wie es erwünscht scheint.</li>
      <li><strong>Suggestive Frageformulierung</strong> — „Bist du auch gegen Tierquälerei?" liefert kein neutrales Bild.</li>
      <li><strong>Zu kleine Stichproben</strong> — \\(n = 5\\) liefert für eine ganze Schule keine belastbare Aussage.</li>
      <li><strong>Falsche Erhebungszeit</strong> — Wartezeit am Bankschalter um 11:00 ≠ Wartezeit um 16:30.</li>
    </ul>
  </div>

  <h3>Vier Arten von Fehlern</h3>
  <table class="ftb-tabelle">
    <thead><tr><th>Fehlerart</th><th>Was geschieht</th></tr></thead>
    <tbody>
      <tr><td class="li">zufällig</td><td class="li">Die Werte schwanken nach oben und nach unten. Viele Messungen gleichen das weitgehend aus.</td></tr>
      <tr><td class="li">systematisch</td><td class="li">Alle Werte sind in dieselbe Richtung verschoben. Viele Messungen helfen nicht.</td></tr>
      <tr><td class="li">Übertragungsfehler</td><td class="li">Ein Wert wird falsch notiert oder abgetippt.</td></tr>
      <tr><td class="li">Fälschung</td><td class="li">Daten werden absichtlich verändert oder entfernt.</td></tr>
    </tbody>
  </table>
'''

G4_1_FORMELAUSZUG = '''  <h2>Grundbegriffe</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Begriff</th><th>Bedeutung</th></tr></thead>
    <tbody>
      <tr><td class="li">Grundgesamtheit</td><td>alle Objekte, über die eine Aussage gemacht werden soll</td></tr>
      <tr><td class="li">Stichprobe</td><td>tatsächlich untersuchte Teilmenge der Grundgesamtheit</td></tr>
      <tr><td class="li">Stichprobenumfang \\(n\\)</td><td>Anzahl Elemente der Stichprobe</td></tr>
      <tr><td class="li">Merkmal / Ausprägung</td><td>untersuchte Eigenschaft / ihr Wert</td></tr>
      <tr><td class="li">Urliste</td><td>Werte in Erhebungsreihenfolge</td></tr>
      <tr><td class="li">Sortierte Liste</td><td>aufsteigend sortierte Urliste</td></tr>
      <tr><td class="li">Rang</td><td>Position in der sortierten Liste, gleiche Werte belegen mehrere Ränge</td></tr>
    </tbody>
  </table>

  <h2>Merkmalstypen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Typ</th><th>Beschreibung</th><th>Beispiele</th></tr></thead>
    <tbody>
      <tr><td class="li">kategorial: nominal</td><td>Namen ohne Reihenfolge</td><td class="li">Lieblingsfach, Augenfarbe</td></tr>
      <tr><td class="li">kategorial: ordinal</td><td>Stufen mit Reihenfolge</td><td class="li">T-Shirt-Grösse, Zufriedenheit</td></tr>
      <tr><td class="li">diskret</td><td>Zahlen, nur einzelne Werte möglich</td><td class="li">Kinderzahl, Würfelaugen</td></tr>
      <tr><td class="li">stetig</td><td>Zahlen, beliebig fein abstufbar</td><td class="li">Körpergrösse, Wartezeit</td></tr>
    </tbody>
  </table>

  <h2>Tabellenkalkulation — Funktionsnamen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Aufgabe</th><th>deutsch</th><th>englisch</th></tr></thead>
    <tbody>
      <tr><td class="li">Anzahl</td><td>=ANZAHL(A1:A100)</td><td>=COUNT(A1:A100)</td></tr>
      <tr><td class="li">Häufigkeit</td><td>=ZÄHLENWENN(A:A;"x")</td><td>=COUNTIF(A:A;"x")</td></tr>
      <tr><td class="li">Maximum</td><td>=MAX(A:A)</td><td>=MAX(A:A)</td></tr>
      <tr><td class="li">Minimum</td><td>=MIN(A:A)</td><td>=MIN(A:A)</td></tr>
      <tr><td class="li">k-kleinster Wert</td><td>=KKLEINSTE(A:A;k)</td><td>=SMALL(A:A;k)</td></tr>
    </tbody>
  </table>

  <h2>Qualitätsmerkmale einer Datenerhebung</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Merkmal</th><th>Frage</th></tr></thead>
    <tbody>
      <tr><td class="li">Repräsentativität</td><td>Bildet die Stichprobe die Grundgesamtheit treu ab?</td></tr>
      <tr><td class="li">Objektivität</td><td>Würde eine andere Person dieselben Werte messen?</td></tr>
      <tr><td class="li">Genauigkeit</td><td>Passt die Messpräzision zum Zweck?</td></tr>
    </tbody>
  </table>

  <p style="font-size:8.5pt;color:var(--tinte-2);font-style:italic;margin-top:5mm">Quelle: Anlehnung an „Formeln, Tabellen, Begriffe", Orell Füssli Lehrmittel.</p>
'''

G4_1_TESTE = '''  <h2>Aufgaben</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.5">
    <li class="kein-umbruch">Erkläre den Unterschied zwischen <em>Grundgesamtheit</em> und <em>Stichprobe</em> in eigenen Worten und an einem eigenen Beispiel.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Eine Lehrperson erhebt die Schuhgrössen aller 22 Lernenden ihrer Klasse.<br>a) Sie will etwas über alle 800 Lernenden der Schule aussagen. Nenne Grundgesamtheit und Stichprobenumfang.<br>b) Sie interessiert sich nur für ihre eigene Klasse. Wie heisst eine solche Erhebung?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Wandle die Urliste 14, 9, 12, 14, 17, 9, 11 in eine sortierte Liste um. Welche Ränge belegt der Wert 14?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Bestimme den Merkmalstyp (nominal, ordinal, diskret oder stetig): a) Anzahl Geschwister, b) Lieblingssportart, c) Hotelkategorie (1 bis 5 Sterne), d) Körpergrösse in cm, e) Postleitzahl.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">In einer Umfrage werden 50 Personen nach ihrem Velotyp und nach den gefahrenen Kilometern pro Woche gefragt. Nenne den Merkmalsträger, die beiden Merkmale und zu jedem Merkmal zwei mögliche Ausprägungen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Bei einem Massband fehlt der erste Zentimeter, die Skala beginnt bei 1. Eine Gruppe misst damit viele Körpergrössen und merkt es nicht. Welche Fehlerart liegt vor? Hilft es, mehr Personen zu messen?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Schreibe die Formel, die in Spalte A zählt, wie oft der Wert „blau" vorkommt.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Schreibe die Formel für den drittkleinsten Wert in A1 bis A50.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Eine Umfrage zur Lebenszufriedenheit von Seniorinnen und Senioren wird per E-Mail verschickt. Welches Qualitätsproblem entsteht?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Beim Erheben der Wartezeit am Bahnschalter werden alle Kundinnen und Kunden zwischen 11:00 und 12:00 erfasst. Welches Problem hat das?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Eine Lehrperson misst die Körpergrössen der Klasse auf 1 cm genau, eine andere mit dem Laser auf 0.1 mm genau. Welches Qualitätsmerkmal wird hier verglichen? Was genügt?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">„Bist du auch dafür, dass die Pause länger sein sollte?" Was ist an dieser Frage problematisch? Formuliere sie neutral.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Eine Stichprobe von 4 Personen soll eine Aussage über eine Schule mit 800 Lernenden liefern. Beurteile.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Richtig oder falsch? „Wenn eine Stichprobe gross genug ist, ist sie auch repräsentativ." Begründe.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">In einer Stichprobe vom Umfang \\(n = 100\\) hat ein Wert angeblich den Rang 0. Kann das stimmen?
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
  </ol>

  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.6">
    <li>Grundgesamtheit = <em>alle</em> Objekte, über die man etwas aussagen will. Stichprobe = der Teil davon, den man <em>tatsächlich untersucht</em>. Beispiel: Eine Bäckerei bäckt 400 Brote (Grundgesamtheit) und wiegt 12 davon (Stichprobe).</li>
    <li>a) Grundgesamtheit: die 800 Lernenden der Schule. Stichprobenumfang: \\(n = 22\\). Eine einzelne Klasse ist möglicherweise nicht repräsentativ für die ganze Schule.<br>b) Vollerhebung: Die Klasse ist dann die Grundgesamtheit, und alle werden befragt.</li>
    <li>Sortiert: 9, 9, 11, 12, 14, 14, 17. Der Wert 14 belegt die Ränge 5 und 6.</li>
    <li>a) diskret  b) nominal  c) ordinal (Stufen mit Reihenfolge, die Abstände sind nicht unbedingt gleich)  d) stetig  e) nominal (ein Code, keine Zahl zum Rechnen)</li>
    <li>Merkmalsträger: jede einzelne befragte Person. Merkmal 1: Velotyp, Ausprägungen zum Beispiel „Rennvelo" und „E-Bike". Merkmal 2: Kilometer pro Woche, Ausprägungen zum Beispiel 12 km und 40 km.</li>
    <li>Systematischer Fehler: Alle Werte sind 1 cm zu gross. Mehr Messungen helfen nicht, denn der Fehler ist jedes Mal derselbe.</li>
    <li><code>=ZÄHLENWENN(A:A;"blau")</code>, englisch <code>COUNTIF</code>.</li>
    <li><code>=KKLEINSTE(A1:A50;3)</code>, englisch <code>SMALL</code>.</li>
    <li>Fehlende <strong>Repräsentativität</strong> durch einen <strong>Auswahl-Bias</strong>: Wer kein Internet nutzt, wird nicht erreicht.</li>
    <li>Die <strong>Erhebungszeit</strong> ist einseitig. Eine einzige Stunde vor Mittag ist nicht repräsentativ für den ganzen Tag.</li>
    <li>Die <strong>Genauigkeit</strong>. Für Körpergrössen genügt 1 cm. Die Grösse schwankt im Lauf eines Tages um mehr als 0.1 mm.</li>
    <li>Sie ist suggestiv: Das Wort „auch" drängt zur Zustimmung. Neutral: „Soll die Pause kürzer werden, gleich bleiben oder länger werden?"</li>
    <li>Die Stichprobe ist zu klein. Bei \\(n = 4\\) macht jede Person \\(25\\,\\%\\) des Ergebnisses aus, der Zufall ist viel zu gross. Entscheidend ist die Zahl 4 selbst, nicht ihr Anteil an den 800.</li>
    <li>Falsch. Ein grosses \\(n\\) verkleinert nur die zufälligen Schwankungen. Ist die Auswahl einseitig, bleibt sie es auch mit vielen Antworten.</li>
    <li>Nein. Die Ränge beginnen bei 1 und gehen bis \\(n\\), hier also von 1 bis 100.</li>
  </ol>
'''

G4_1_AUFGABEN = '''  <h2>Aufgaben</h2>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 1 — Klassenumfrage planen</div>
    <p>Du willst wissen, welche Streamingplattform in deiner Klasse am beliebtesten ist.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Alle 24 Lernenden der Klasse sind da und antworten. Was ist die Grundgesamtheit? Wie heisst eine solche Erhebung?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Nenne das Merkmal, drei mögliche Ausprägungen und den Merkmalstyp.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Formuliere die Frage so, dass jede Person genau eine Antwort geben kann.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Nenne zwei Probleme, welche die Datenqualität gefährden können.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 2 — Wartezeiten in der Praxis</div>
    <p>Eine Hausärztin will die Wartezeiten verkürzen. Sie erfasst im Februar bei jedem Besuch die Zeit zwischen dem vereinbarten Termin und dem Aufruf, insgesamt 312 Werte in Minuten. Sie stehen in A1 bis A312.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Sie will etwas über das ganze Jahr aussagen. Was ist die Stichprobe, was die Grundgesamtheit?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Welcher Merkmalstyp liegt vor?
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
      <li>Welche Formeln liefern die längste Wartezeit und den Anteil der Wartezeiten über 15 Minuten?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Im Februar war eine Grippewelle. Was bedeutet das für die Aussage?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 3 — Sortieren mit Excel</div>
    <p>In Spalte A (A2 bis A21) stehen die Punktzahlen von 20 Prüfungen.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Welche Formel gehört in B2, damit beim Kopieren nach unten in Spalte B die sortierte Liste entsteht? (Tipp: KKLEINSTE und ZEILE)
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>In B9 und B10 steht danach beide Male 34. Welche Ränge belegt die Punktzahl 34?
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
      <li>In A22 kommt eine weitere Punktzahl dazu. Was musst du an der Formel und in Spalte B ändern?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 4 — Bias erkennen</div>
    <p>Eine Tageszeitung schreibt: „76&nbsp;% unserer Online-Leserinnen und Online-Leser finden den neuen Tarif gut!"</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Nenne zwei Gründe, warum dieses Ergebnis nicht für die ganze Bevölkerung gilt.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Würde es helfen, zehnmal so viele Online-Leserinnen und Online-Leser zu befragen? Begründe.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 5 — Frageformulierung</div>
    <p>Eine Schule will wissen, was die Lernenden von 5 Minuten längeren Pausen halten. Formuliere zwei Versionen der Frage: eine <em>suggestive</em> und eine <em>neutrale</em>. Begründe, was an der ersten suggestiv ist.</p>
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 6 — Stichprobenumfang abschätzen</div>
    <p>Eine Studie soll die durchschnittliche tägliche Bildschirmzeit der Jugendlichen in der Schweiz schätzen (Annahme: 800 000 Personen). Zur Wahl stehen die Stichprobenumfänge 50, 500, 5 000 und 50 000. Welche Grössenordnung ist sinnvoll, wenn zufällig ausgelost wird? Begründe ohne Rechnung.</p>
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>

  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 1 — Klassenumfrage planen</div>
    <ol type="a">
      <li>Grundgesamtheit: die 24 Lernenden der Klasse. Weil alle antworten, ist es eine <strong>Vollerhebung</strong>. Fehlt jemand oder antwortet nicht, hat man nur noch eine Stichprobe.</li>
      <li>Merkmal: meistgenutzte Streamingplattform. Ausprägungen: drei Namen von Plattformen. Typ: kategorial, genauer <strong>nominal</strong>.</li>
      <li>Zum Beispiel: „Auf welcher Streamingplattform hast du in den letzten sieben Tagen am meisten Zeit verbracht? Nenne genau eine."</li>
      <li>Zum Beispiel: (1) Viele nutzen mehrere Plattformen und zählen verschieden. (2) Bei einer offenen Umfrage im Klassenzimmer richten sich einige nach den anderen. (3) Wer nichts streamt, findet keine passende Antwort.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 2 — Wartezeiten in der Praxis</div>
    <ol type="a">
      <li>Stichprobe: die 312 Wartezeiten vom Februar. Grundgesamtheit: alle Wartezeiten des Jahres in dieser Praxis.</li>
      <li><strong>Stetig</strong>, denn eine Zeit lässt sich beliebig genau messen.</li>
      <li>Längste Wartezeit: <code>=MAX(A1:A312)</code>. Anteil über 15 Minuten: <code>=ZÄHLENWENN(A1:A312;"&gt;15")/ANZAHL(A1:A312)</code>.</li>
      <li>Im Februar kamen wohl mehr Kranke als sonst, die Wartezeiten sind eher zu lang. Die Stichprobe ist nicht repräsentativ für das Jahr. Besser: Tage auslosen, die über das ganze Jahr verteilt sind.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 3 — Sortieren mit Excel</div>
    <ol type="a">
      <li><code>=KKLEINSTE($A$2:$A$21; ZEILE()-1)</code>, kopiert bis B21. <code>ZEILE()</code> gibt die Nummer der eigenen Zeile, in B2 also 2. <code>ZEILE()-1</code> wird so zu 1 in B2, zu 2 in B3 und so weiter. Die <code>$</code>-Zeichen halten den Bereich fest.</li>
      <li>In Zeile 2 steht Rang 1, also ist der Rang die Zeilennummer minus 1: Ränge 8 und 9.</li>
      <li>Der Bereich muss bis A22 reichen: <code>=KKLEINSTE($A$2:$A$22; ZEILE()-1)</code>. Diese Formel kopiert man bis B22, sonst fehlt der grösste Wert.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 4 — Bias erkennen</div>
    <ol type="a">
      <li><strong>Auswahl-Bias:</strong> Nur Personen, welche die Zeitung online lesen, können mitmachen. Alle anderen fehlen.<br><strong>Selbstselektion:</strong> Wer freiwillig mitmacht, ist vom Thema meist stärker betroffen als der Durchschnitt. Die Antwortenden sind nicht zufällig ausgewählt.</li>
      <li>Nein. Mehr Antworten verkleinern nur die zufälligen Schwankungen. Es fehlen weiterhin dieselben Personen, die Verzerrung bleibt.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 5 — Frageformulierung</div>
    <p><strong>Suggestiv:</strong> „Wärst du auch dafür, dass die Pausen verlängert werden, damit man sich besser erholen kann?"</p>
    <p><strong>Neutral:</strong> „Sollen die Pausen 5 Minuten länger werden? Ja / Nein / Weiss nicht"</p>
    <p>Die suggestive Version enthält das Wort „auch" (als wären alle anderen dafür) und nennt nur einen Vorteil. Beides drängt zur Zustimmung. Neutral wäre auch, den Nachteil zu nennen: Der Unterricht endet dann später.</p>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 6 — Stichprobenumfang abschätzen</div>
    <p>Sinnvoll sind <strong>500 bis 5 000</strong>.</p>
    <p>Bei 50 Personen schwankt das Ergebnis von Stichprobe zu Stichprobe noch stark. Bei 50 000 ist der Aufwand sehr gross, der Gewinn aber klein: Um die zufällige Schwankung zu halbieren, braucht es viermal so viele Personen.</p>
    <p>Wichtig ist die Zahl der Befragten, nicht ihr Anteil an den 800 000. Und die Auslosung ist wichtiger als der Umfang: 500 ausgeloste Jugendliche sagen in der Regel mehr aus als 50 000, die sich freiwillig melden.</p>
  </div>
'''


# ════════════════════════════════════════════════════════════════════
# G4-2 — Diagramme
# ════════════════════════════════════════════════════════════════════
G4_2 = dict(themenseite='g4-2-diagramme.html', nr='4.2', thema_titel='Diagramme')

G4_2_HANDOUT = '''  <h2>1. Klassieren — der Schritt vor dem Diagramm</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definition</div>
    <p><strong>Klassieren</strong> bedeutet, einen Wertebereich in Intervalle (Klassen) gleicher Breite zu unterteilen und für jede Klasse die Anzahl der hineinfallenden Werte zu zählen, die <strong>absolute Häufigkeit</strong> \\(h_i\\). Der Anteil \\(h_i / n\\) ist die <strong>relative Häufigkeit</strong>. Notwendig vor allem bei <strong>stetigen</strong> Daten.</p>
    <p>Klassen sind halboffen: \\([160; 165[\\) enthält 160, aber nicht 165.</p>
  </div>

  <h3>Faustregel zur Klassenanzahl</h3>
  <p>Anzahl Klassen \\(k \\approx \\sqrt{n}\\), gerundet auf eine sinnvolle Zahl. Klassenbreite: \\((\\text{max} - \\text{min}) / k\\) rechnen und auf einen einfachen Wert aufrunden.</p>

  <table class="ftb-tabelle">
    <thead><tr><th>n</th><th>k (Faustregel)</th><th>typisch verwendet</th></tr></thead>
    <tbody>
      <tr><td>10–25</td><td>3–5</td><td class="li">5 Klassen</td></tr>
      <tr><td>25–100</td><td>5–10</td><td class="li">5–8 Klassen</td></tr>
      <tr><td>100–500</td><td>10–22</td><td class="li">10–15 Klassen</td></tr>
      <tr><td>>500</td><td>>22</td><td class="li">je nach Auflösung</td></tr>
    </tbody>
  </table>


  <h2>2. Die vier Standarddiagramme</h2>

  <table class="ftb-tabelle">
    <thead><tr><th>Diagramm</th><th>für welchen Datentyp</th><th>was zeigt es</th></tr></thead>
    <tbody>
      <tr><td class="li"><strong>Balkendiagramm</strong></td><td>kategorial oder diskret</td><td class="li">Häufigkeiten vergleichen</td></tr>
      <tr><td class="li"><strong>Kuchendiagramm</strong></td><td>kategorial (max. ~6 Kategorien)</td><td class="li">Anteile am Ganzen</td></tr>
      <tr><td class="li"><strong>Histogramm</strong></td><td>stetig (klassiert)</td><td class="li">Verteilungsform</td></tr>
      <tr><td class="li"><strong>Boxplot</strong></td><td>stetig oder diskret</td><td class="li">Lage, Streuung, Schiefe</td></tr>
    </tbody>
  </table>

  <p><strong>Kuchendiagramm:</strong> Winkel des Sektors \\(\\alpha_i = \\dfrac{h_i}{n} \\cdot 360°\\). Nur sinnvoll, wenn die Anteile zusammen 100 % ergeben.</p>

  <div class="block block-fehler">
    <div class="block-titel">⚠ Häufiger Fehler — Histogramm vs. Balkendiagramm</div>
    <p>Im <strong>Histogramm</strong> berühren sich die Säulen (stetiger Wertebereich, in Klassen unterteilt). Im <strong>Balkendiagramm</strong> stehen die Balken mit Lücken (kategoriale oder diskrete Werte). Mit stehenden Balken heisst es auch Säulendiagramm. Wer einem stetigen Merkmal Lücken gibt, behauptet implizit, dass „nichts dazwischen" möglich ist — das ist falsch.</p>
  </div>


  <h2 class="neue-seite" style="margin-top:0">3. Boxplot</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Fünf Kennzahlen</div>
    <p>Minimum, unteres Quartil \\(Q_1\\), Median, oberes Quartil \\(Q_3\\), Maximum. Die Box reicht von \\(Q_1\\) bis \\(Q_3\\) und umfasst die mittleren 50 % der Werte. Ihre Länge ist die <strong>Quartilsdifferenz</strong> \\(\\text{QD} = Q_3 - Q_1\\).</p>
  </div>
  <ol style="margin:2mm 0 0 6mm">
    <li><strong>Ordnen</strong> (Rangliste), Minimum und Maximum ablesen.</li>
    <li><strong>Median:</strong> mittlerer Wert, bei geradem \\(n\\) das Mittel der beiden mittleren Werte.</li>
    <li><strong>Quartile:</strong> \\(Q_1\\) ist der Median der unteren Hälfte, \\(Q_3\\) der Median der oberen Hälfte. Bei ungeradem \\(n\\) gehört der Median zu keiner Hälfte.</li>
    <li><strong>Zeichnen:</strong> Skala, Box, Strich beim Median, Whisker bis Minimum und Maximum.</li>
  </ol>
  <p style="margin-top:2mm"><strong>Ausreisser:</strong> Liegt ein Wert mehr als \\(1.5 \\cdot \\text{QD}\\) ausserhalb der Box, wird er oft als einzelner Punkt gezeichnet. Der Whisker endet dann beim letzten Wert vor dieser Grenze.</p>


  <h2>4. Verteilungen charakterisieren</h2>

  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaft</th><th>Bedeutung</th></tr></thead>
    <tbody>
      <tr><td class="li"><strong>symmetrisch</strong></td><td>linke und rechte Hälfte spiegelbildlich</td></tr>
      <tr><td class="li"><strong>linksschief</strong></td><td>langer Schwanz nach links, meist Mittelwert &lt; Median</td></tr>
      <tr><td class="li"><strong>rechtsschief</strong></td><td>langer Schwanz nach rechts, meist Mittelwert &gt; Median</td></tr>
      <tr><td class="li"><strong>unimodal</strong></td><td>ein einziger Gipfel</td></tr>
      <tr><td class="li"><strong>bimodal / multimodal</strong></td><td>zwei oder mehr Gipfel</td></tr>
    </tbody>
  </table>


  <h2>5. Bivariate Daten — Streudiagramm</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definition</div>
    <p>Bei <strong>bivariaten</strong> Daten wird zu jedem Objekt ein Wertepaar \\((x \\mid y)\\) erhoben. Das <strong>Streudiagramm</strong> trägt jedes Paar als Punkt in einem Koordinatensystem ein. Es zeigt, ob ein <em>Zusammenhang</em> zwischen den beiden Merkmalen besteht.</p>
  </div>

  <h3>Zusammenhangs-Typen</h3>
  <ul style="margin:2mm 0 0 6mm">
    <li><strong>positiver Zusammenhang</strong>: x↑ → y↑ (z. B. Körpergrösse / Schuhgrösse)</li>
    <li><strong>negativer Zusammenhang</strong>: x↑ → y↓ (z. B. Lernzeit / Fehlerzahl)</li>
    <li><strong>kein Zusammenhang</strong>: Wolke ohne erkennbares Muster</li>
    <li><strong>nichtlinearer Zusammenhang</strong>: Bogen oder Kurve sichtbar</li>
  </ul>

  <div class="block block-tipp">
    <div class="block-titel">💡 Korrelation ≠ Kausalität</div>
    <p>Ein erkennbarer Zusammenhang im Streudiagramm beweist nicht, dass das eine das andere <em>verursacht</em>. Beispiel: Eisverkauf und Sonnenbrand korrelieren — beide hängen aber an der Sonne, nicht aneinander.</p>
  </div>
'''

G4_2_FORMELAUSZUG = '''  <h2>Klassieren bei stetigen Daten</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Grösse</th><th>Formel / Faustregel</th></tr></thead>
    <tbody>
      <tr><td class="li">Anzahl Klassen \\(k\\)</td><td>\\(\\approx \\sqrt{n}\\), gerundet</td></tr>
      <tr><td class="li">Klassenbreite \\(b\\)</td><td>\\(b \\approx (\\text{max} - \\text{min}) / k\\), aufgerundet</td></tr>
      <tr><td class="li">Klassenmitte</td><td>\\(\\text{Untergrenze} + b/2\\)</td></tr>
    </tbody>
  </table>

  <h2>Diagrammwahl nach Datentyp</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Datentyp</th><th>Standarddiagramm</th><th>auch möglich</th></tr></thead>
    <tbody>
      <tr><td class="li">kategorial</td><td>Balken- oder Kuchendiagramm</td><td>Tabelle</td></tr>
      <tr><td class="li">diskret</td><td>Balkendiagramm (mit Lücken)</td><td>Boxplot</td></tr>
      <tr><td class="li">stetig</td><td>Histogramm (ohne Lücken)</td><td>Boxplot</td></tr>
      <tr><td class="li">bivariat</td><td>Streudiagramm</td><td>—</td></tr>
    </tbody>
  </table>

  <h2>Verteilungsformen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Form</th><th>Erkennen</th><th>typisch bei</th></tr></thead>
    <tbody>
      <tr><td class="li">symmetrisch</td><td>spiegelbildlich um den Gipfel</td><td>Körpergrössen, Messfehler</td></tr>
      <tr><td class="li">rechtsschief</td><td>langer Schwanz rechts</td><td>Einkommen, Wartezeiten</td></tr>
      <tr><td class="li">linksschief</td><td>langer Schwanz links</td><td>Punktzahlen einer leichten Prüfung</td></tr>
      <tr><td class="li">bimodal</td><td>zwei Gipfel</td><td>Körpergrössen von Kindern und Erwachsenen</td></tr>
    </tbody>
  </table>

  <h2>Boxplot — die fünf Zahlen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Element</th><th>Bedeutung</th></tr></thead>
    <tbody>
      <tr><td class="li">Whisker links</td><td>Minimum (ohne einzeln gezeichnete Ausreisser)</td></tr>
      <tr><td class="li">Box-links</td><td>Q1 (unteres Quartil)</td></tr>
      <tr><td class="li">Mittellinie</td><td>Median</td></tr>
      <tr><td class="li">Box-rechts</td><td>Q3 (oberes Quartil)</td></tr>
      <tr><td class="li">Whisker rechts</td><td>Maximum (ohne einzeln gezeichnete Ausreisser)</td></tr>
    </tbody>
  </table>

  <h2>Streudiagramm — Zusammenhangs-Typen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Typ</th><th>Punktwolke</th></tr></thead>
    <tbody>
      <tr><td class="li">positiv</td><td>steigend von links unten nach rechts oben</td></tr>
      <tr><td class="li">negativ</td><td>fallend von links oben nach rechts unten</td></tr>
      <tr><td class="li">kein Zusammenhang</td><td>ohne erkennbares Muster</td></tr>
      <tr><td class="li">nichtlinear</td><td>klar erkennbarer Bogen oder Kurve</td></tr>
    </tbody>
  </table>

  <p style="font-size:8.5pt;color:var(--tinte-2);font-style:italic;margin-top:5mm">Quelle: Anlehnung an „Formeln, Tabellen, Begriffe", Orell Füssli Lehrmittel.</p>
'''

G4_2_TESTE = '''  <h2>Aufgaben</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.9">
    <li>Welches Diagramm passt am besten zu einem Datensatz von n = 12 Lieblingsfächern? Begründe.</li>
    <li>Bestimme die fünf Kennzahlen für den Boxplot der acht Werte 3, 9, 4, 7, 12, 5, 8, 6.</li>
    <li>Welches Diagramm passt, wenn du wissen willst, ob bei n = 30 Lernenden die Lernzeit (in Stunden) und die Punktzahl in der Prüfung zusammenhängen?</li>
    <li>Bei einem Histogramm berühren sich die Säulen. Warum?</li>
    <li>Eine Stichprobe hat n = 64 Werte. Wie viele Klassen empfiehlt die Faustregel?</li>
    <li>Werte zwischen 12.0 und 27.0; Anzahl Klassen 5. Wie gross ist die Klassenbreite?</li>
    <li>Ein Histogramm hat einen langen Schwanz nach rechts. Wie heisst diese Form? Welcher Wert ist in der Regel grösser, der Mittelwert oder der Median?</li>
    <li>In einem Boxplot liegt der Median näher bei \\(Q_3\\) als bei \\(Q_1\\), und der untere Whisker ist länger als der obere. Welche Form hat die Verteilung?</li>
    <li>In einem Boxplot ist die Box viel kürzer als die beiden Whisker. Was bedeutet das?</li>
    <li>Ein Streudiagramm zeigt Punkte, die wie eine fallende Gerade liegen. Welcher Zusammenhang?</li>
    <li>„Je mehr Feuerwehrleute bei einem Brand im Einsatz sind, desto grösser ist der Schaden. Also verursachen Feuerwehrleute Schaden." Was ist der Denkfehler?</li>
    <li>Welches Diagramm passt? a) Anzahl Geschwister von 25 Lernenden, b) Geburtsmonat von 25 Lernenden, c) Wartezeit von 200 Personen am Bankschalter.</li>
    <li>40 von 250 Personen kommen mit dem Velo zur Arbeit. Wie gross ist der Winkel dieses Sektors im Kuchendiagramm?</li>
    <li>Was ist der Unterschied zwischen <em>univariat</em> und <em>bivariat</em>?</li>
    <li>Ein Histogramm hat zwei deutliche Gipfel. Wie heisst das? Was kann das bedeuten?</li>
  </ol>

  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.7">
    <li><strong>Kuchen- oder Balkendiagramm</strong> — kategoriales Merkmal. Bei vielen verschiedenen Fächern ist das Balkendiagramm besser lesbar.</li>
    <li>Geordnet: 3, 4, 5, 6, 7, 8, 9, 12. Minimum <strong>3</strong>, \\(Q_1 = (4 + 5)/2 = 4.5\\), Median \\((6 + 7)/2 = 6.5\\), \\(Q_3 = (8 + 9)/2 = 8.5\\), Maximum <strong>12</strong>.</li>
    <li><strong>Streudiagramm</strong> — bivariate Daten (zwei Werte pro Objekt). Lernzeit auf der x-Achse, Punktzahl auf der y-Achse.</li>
    <li>Weil die Daten <em>stetig</em> sind und der Wertebereich lückenlos ist. Lücken zwischen den Säulen würden suggerieren, dass es Werte „dazwischen" nicht gibt — falsch.</li>
    <li>\\(\\sqrt{64} = 8\\) Klassen.</li>
    <li>Klassenbreite = (27.0 − 12.0) / 5 = 15.0 / 5 = <strong>3.0</strong>.</li>
    <li><strong>Rechtsschief</strong>. Die wenigen hohen Werte ziehen den Mittelwert nach oben. Er ist in der Regel grösser als der Median.</li>
    <li><strong>Linksschief</strong>. Die Werte unterhalb des Medians liegen weiter auseinander als die oberhalb, der Schwanz läuft nach links aus.</li>
    <li>Die mittleren 50 % der Werte (= Boxbreite, Quartilsdifferenz) liegen eng beieinander. Das unterste und das oberste Viertel der Werte streuen viel stärker, vielleicht gibt es Ausreisser.</li>
    <li><strong>Negativer Zusammenhang</strong>: x↑ → y↓.</li>
    <li>Ein Zusammenhang ist noch keine Ursache. Dahinter steckt eine <strong>dritte Grösse</strong>, die Grösse des Brandes: Ein grosser Brand richtet mehr Schaden an und braucht mehr Feuerwehrleute.</li>
    <li>a) <strong>Balkendiagramm</strong> (diskret, mit Lücken)  b) <strong>Balkendiagramm</strong> (kategorial, 12 Kategorien sind zu viele für ein Kuchendiagramm)  c) <strong>Histogramm</strong> (stetig, n gross genug zum Klassieren).</li>
    <li>\\(\\tfrac{40}{250} = 0.16 = 16\\,\\%\\), Winkel \\(0.16 \\cdot 360° = 57.6°\\).</li>
    <li><strong>univariat</strong>: ein Wert pro Objekt (z.B. nur Körpergrösse). <strong>bivariat</strong>: zwei Werte pro Objekt (z.B. Körpergrösse <em>und</em> Schuhgrösse).</li>
    <li><strong>Bimodal</strong>. Häufig ein Hinweis auf zwei <em>Untergruppen</em> in den Daten — z.B. Körpergrössen von Kindern und Erwachsenen oder Reaktionszeiten von Geübten und Ungeübten.</li>
  </ol>
'''

G4_2_AUFGABEN = '''  <h2>Aufgaben</h2>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 1 — Histogramm konstruieren</div>
    <p>Körpergrössen (in cm) von 25 Lernenden, bereits geordnet:</p>
    <p style="font-family:var(--mono);font-size:0.92rem">158, 162, 165, 167, 168, 169, 170, 170, 171, 171, 172, 173, 173, 174, 175, 176, 177, 178, 179, 180, 182, 183, 185, 187, 189</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Wie viele Klassen empfiehlt die Faustregel?</li>
      <li>Bestimme Klassenbreite und Klassengrenzen.</li>
      <li>Bestimme die Klassenhäufigkeiten und zeichne das Histogramm.</li>
      <li>Charakterisiere die Verteilung (symmetrisch, schief, unimodal, bimodal).</li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 2 — Aussagen zu einem Datensatz beurteilen</div>
    <p>Ein Betrieb fragt 240 Angestellte, wie zufrieden sie mit der Kantine sind: sehr zufrieden 66, zufrieden 102, teils-teils 42, unzufrieden 30. Wahr oder falsch? Begründe.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Ein Balkendiagramm passt zu diesen Daten.</li>
      <li>Ein Boxplot passt zu diesen Daten.</li>
      <li>Im Kuchendiagramm ist der Sektor «zufrieden» grösser als 150°.</li>
      <li>Aus der Tabelle lässt sich der Mittelwert der Zufriedenheit berechnen.</li>
      <li>Mindestens 70 % sind zufrieden oder sehr zufrieden.</li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 3 — Verteilungsform aus Kontext erraten</div>
    <p>Welche Verteilungsform erwartest du für die folgenden Erhebungen? Begründe in einem Satz.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Vermögen aller Bewohnerinnen und Bewohner einer Stadt.</li>
      <li>Körpergrösse aller Personen an einem Elternabend, an dem auch die Erstklässler dabei sind.</li>
      <li>Masse von 500 Brötchen aus derselben Backmaschine.</li>
      <li>Augenfarbe in einer Klasse.</li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 4 — Histogramme und Boxplots zuordnen</div>
    <p>Die drei Histogramme zeigen die Häufigkeiten der Wartezeiten von je 20 Personen an drei Schaltern. Drei der vier Boxplots gehören dazu.</p>
    <svg viewBox="0 0 640 160" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Histogramme mit sechs Klassen der Breite 2 von 0 bis 12 Minuten. A: 1, 3, 6, 6, 3, 1. B: 7, 2, 1, 1, 2, 7. C: 7, 6, 3, 2, 1, 1" style="display:block;max-width:165mm;width:100%;height:auto;margin:2mm 0">
      <rect x="34" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="62" y="87" width="28" height="33" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="90" y="54" width="28" height="66" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="118" y="54" width="28" height="66" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="146" y="87" width="28" height="33" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="174" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <line x1="34" y1="120" x2="202" y2="120" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="34" y1="120" x2="34" y2="44" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="30" y1="120" x2="34" y2="120" stroke="#1f2937" stroke-width="1"/>
      <text x="26" y="123.85" font-size="11" text-anchor="end">0</text>
      <line x1="30" y1="98" x2="34" y2="98" stroke="#1f2937" stroke-width="1"/>
      <text x="26" y="101.85" font-size="11" text-anchor="end">2</text>
      <line x1="30" y1="76" x2="34" y2="76" stroke="#1f2937" stroke-width="1"/>
      <text x="26" y="79.85" font-size="11" text-anchor="end">4</text>
      <line x1="30" y1="54" x2="34" y2="54" stroke="#1f2937" stroke-width="1"/>
      <text x="26" y="57.85" font-size="11" text-anchor="end">6</text>
      <line x1="34" y1="120" x2="34" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="34" y="138" font-size="11" text-anchor="middle">0</text>
      <line x1="62" y1="120" x2="62" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="62" y="138" font-size="11" text-anchor="middle">2</text>
      <line x1="90" y1="120" x2="90" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="90" y="138" font-size="11" text-anchor="middle">4</text>
      <line x1="118" y1="120" x2="118" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="118" y="138" font-size="11" text-anchor="middle">6</text>
      <line x1="146" y1="120" x2="146" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="146" y="138" font-size="11" text-anchor="middle">8</text>
      <line x1="174" y1="120" x2="174" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="174" y="138" font-size="11" text-anchor="middle">10</text>
      <line x1="202" y1="120" x2="202" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="202" y="138" font-size="11" text-anchor="middle">12</text>
      <text x="118" y="154" font-size="11" text-anchor="middle">Zeit [min]</text>
      <text x="118" y="22" font-size="14" font-weight="700" text-anchor="middle">A</text>
      <rect x="244" y="43" width="28" height="77" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="272" y="98" width="28" height="22" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="300" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="328" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="356" y="98" width="28" height="22" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="384" y="43" width="28" height="77" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <line x1="244" y1="120" x2="412" y2="120" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="244" y1="120" x2="244" y2="33" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="240" y1="120" x2="244" y2="120" stroke="#1f2937" stroke-width="1"/>
      <text x="236" y="123.85" font-size="11" text-anchor="end">0</text>
      <line x1="240" y1="98" x2="244" y2="98" stroke="#1f2937" stroke-width="1"/>
      <text x="236" y="101.85" font-size="11" text-anchor="end">2</text>
      <line x1="240" y1="76" x2="244" y2="76" stroke="#1f2937" stroke-width="1"/>
      <text x="236" y="79.85" font-size="11" text-anchor="end">4</text>
      <line x1="240" y1="54" x2="244" y2="54" stroke="#1f2937" stroke-width="1"/>
      <text x="236" y="57.85" font-size="11" text-anchor="end">6</text>
      <line x1="244" y1="120" x2="244" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="244" y="138" font-size="11" text-anchor="middle">0</text>
      <line x1="272" y1="120" x2="272" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="272" y="138" font-size="11" text-anchor="middle">2</text>
      <line x1="300" y1="120" x2="300" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="300" y="138" font-size="11" text-anchor="middle">4</text>
      <line x1="328" y1="120" x2="328" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="328" y="138" font-size="11" text-anchor="middle">6</text>
      <line x1="356" y1="120" x2="356" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="356" y="138" font-size="11" text-anchor="middle">8</text>
      <line x1="384" y1="120" x2="384" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="384" y="138" font-size="11" text-anchor="middle">10</text>
      <line x1="412" y1="120" x2="412" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="412" y="138" font-size="11" text-anchor="middle">12</text>
      <text x="328" y="154" font-size="11" text-anchor="middle">Zeit [min]</text>
      <text x="328" y="22" font-size="14" font-weight="700" text-anchor="middle">B</text>
      <rect x="454" y="43" width="28" height="77" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="482" y="54" width="28" height="66" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="510" y="87" width="28" height="33" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="538" y="98" width="28" height="22" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="566" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <rect x="594" y="109" width="28" height="11" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
      <line x1="454" y1="120" x2="622" y2="120" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="454" y1="120" x2="454" y2="33" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="450" y1="120" x2="454" y2="120" stroke="#1f2937" stroke-width="1"/>
      <text x="446" y="123.85" font-size="11" text-anchor="end">0</text>
      <line x1="450" y1="98" x2="454" y2="98" stroke="#1f2937" stroke-width="1"/>
      <text x="446" y="101.85" font-size="11" text-anchor="end">2</text>
      <line x1="450" y1="76" x2="454" y2="76" stroke="#1f2937" stroke-width="1"/>
      <text x="446" y="79.85" font-size="11" text-anchor="end">4</text>
      <line x1="450" y1="54" x2="454" y2="54" stroke="#1f2937" stroke-width="1"/>
      <text x="446" y="57.85" font-size="11" text-anchor="end">6</text>
      <line x1="454" y1="120" x2="454" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="454" y="138" font-size="11" text-anchor="middle">0</text>
      <line x1="482" y1="120" x2="482" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="482" y="138" font-size="11" text-anchor="middle">2</text>
      <line x1="510" y1="120" x2="510" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="510" y="138" font-size="11" text-anchor="middle">4</text>
      <line x1="538" y1="120" x2="538" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="538" y="138" font-size="11" text-anchor="middle">6</text>
      <line x1="566" y1="120" x2="566" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="566" y="138" font-size="11" text-anchor="middle">8</text>
      <line x1="594" y1="120" x2="594" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="594" y="138" font-size="11" text-anchor="middle">10</text>
      <line x1="622" y1="120" x2="622" y2="125" stroke="#1f2937" stroke-width="1"/>
      <text x="622" y="138" font-size="11" text-anchor="middle">12</text>
      <text x="538" y="154" font-size="11" text-anchor="middle">Zeit [min]</text>
      <text x="538" y="22" font-size="14" font-weight="700" text-anchor="middle">C</text>
    </svg>
    <svg viewBox="0 0 600 198" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Vier Boxplots. 1: 1, 6.5, 9, 10.5, 11.5. 2: 0.5, 1.5, 3, 5.5, 11. 3: 1, 4.5, 6, 7.5, 11. 4: 0.5, 1.5, 6, 10.5, 11.5" style="display:block;max-width:130mm;width:100%;height:auto;margin:2mm 0">
      <line x1="568" y1="2" x2="568" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="524" y1="2" x2="524" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="480" y1="2" x2="480" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="436" y1="2" x2="436" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="392" y1="2" x2="392" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="348" y1="2" x2="348" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="304" y1="2" x2="304" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="260" y1="2" x2="260" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="216" y1="2" x2="216" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="172" y1="2" x2="172" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="128" y1="2" x2="128" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="84" y1="2" x2="84" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <line x1="40" y1="2" x2="40" y2="154" stroke="#d6d3cb" stroke-width="0.8"/>
      <text x="8" y="26" font-size="14" font-weight="700">1</text>
      <line x1="84" y1="9" x2="84" y2="33" stroke="#1f2937" stroke-width="2"/>
      <line x1="546" y1="9" x2="546" y2="33" stroke="#1f2937" stroke-width="2"/>
      <line x1="84" y1="21" x2="326" y2="21" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <line x1="502" y1="21" x2="546" y2="21" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <rect x="326" y="8" width="176" height="26" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
      <line x1="436" y1="8" x2="436" y2="34" stroke="#1d4ed8" stroke-width="3"/>
      <text x="8" y="62" font-size="14" font-weight="700">2</text>
      <line x1="62" y1="45" x2="62" y2="69" stroke="#1f2937" stroke-width="2"/>
      <line x1="524" y1="45" x2="524" y2="69" stroke="#1f2937" stroke-width="2"/>
      <line x1="62" y1="57" x2="106" y2="57" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <line x1="282" y1="57" x2="524" y2="57" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <rect x="106" y="44" width="176" height="26" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
      <line x1="172" y1="44" x2="172" y2="70" stroke="#1d4ed8" stroke-width="3"/>
      <text x="8" y="98" font-size="14" font-weight="700">3</text>
      <line x1="84" y1="81" x2="84" y2="105" stroke="#1f2937" stroke-width="2"/>
      <line x1="524" y1="81" x2="524" y2="105" stroke="#1f2937" stroke-width="2"/>
      <line x1="84" y1="93" x2="238" y2="93" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <line x1="370" y1="93" x2="524" y2="93" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <rect x="238" y="80" width="132" height="26" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
      <line x1="304" y1="80" x2="304" y2="106" stroke="#1d4ed8" stroke-width="3"/>
      <text x="8" y="134" font-size="14" font-weight="700">4</text>
      <line x1="62" y1="117" x2="62" y2="141" stroke="#1f2937" stroke-width="2"/>
      <line x1="546" y1="117" x2="546" y2="141" stroke="#1f2937" stroke-width="2"/>
      <line x1="62" y1="129" x2="106" y2="129" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <line x1="502" y1="129" x2="546" y2="129" stroke="#1f2937" stroke-width="1.5" stroke-dasharray="4,3"/>
      <rect x="106" y="116" width="396" height="26" fill="#dbeafe" stroke="#3b82f6" stroke-width="2"/>
      <line x1="304" y1="116" x2="304" y2="142" stroke="#1d4ed8" stroke-width="3"/>
      <line x1="40" y1="154" x2="568" y2="154" stroke="#1f2937" stroke-width="1.5"/>
      <line x1="40" y1="154" x2="40" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="40" y="178" font-size="12" text-anchor="middle">0</text>
      <line x1="84" y1="154" x2="84" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="128" y1="154" x2="128" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="128" y="178" font-size="12" text-anchor="middle">2</text>
      <line x1="172" y1="154" x2="172" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="216" y1="154" x2="216" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="216" y="178" font-size="12" text-anchor="middle">4</text>
      <line x1="260" y1="154" x2="260" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="304" y1="154" x2="304" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="304" y="178" font-size="12" text-anchor="middle">6</text>
      <line x1="348" y1="154" x2="348" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="392" y1="154" x2="392" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="392" y="178" font-size="12" text-anchor="middle">8</text>
      <line x1="436" y1="154" x2="436" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="480" y1="154" x2="480" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="480" y="178" font-size="12" text-anchor="middle">10</text>
      <line x1="524" y1="154" x2="524" y2="161" stroke="#1f2937" stroke-width="1"/>
      <line x1="568" y1="154" x2="568" y2="164" stroke="#1f2937" stroke-width="1"/>
      <text x="568" y="178" font-size="12" text-anchor="middle">12</text>
      <text x="304" y="196" font-size="12" text-anchor="middle">Zeit [min]</text>
    </svg>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Ordne jedem Histogramm einen Boxplot zu und begründe.</li>
      <li>Welche Form hat die Verteilung zum Boxplot, der übrig bleibt? Skizziere ein passendes Histogramm.</li>
      <li>Was sieht man im Histogramm B, aber nicht im zugehörigen Boxplot?</li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 5 — Streudiagramm zeichnen und deuten</div>
    <p>In einem Haus wurden an neun Tagen die mittlere Aussentemperatur und die Heizenergie notiert:</p>
    <table class="ftb-tabelle">
      <tbody>
        <tr><td class="li">Temperatur [°C]</td><td>−4</td><td>−1</td><td>2</td><td>4</td><td>5</td><td>6</td><td>9</td><td>11</td><td>14</td></tr>
        <tr><td class="li">Heizenergie [kWh]</td><td>62</td><td>55</td><td>48</td><td>46</td><td>12</td><td>37</td><td>30</td><td>24</td><td>15</td></tr>
      </tbody>
    </table>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Zeichne das Streudiagramm mit der Temperatur auf der x-Achse.</li>
      <li>Beschreibe den Zusammenhang in einem Satz und nenne das Fachwort.</li>
      <li>Welcher Tag passt nicht zur Punktwolke? Nenne einen möglichen Grund.</li>
      <li>An Tagen mit viel Heizenergie wird im Dorf auch mehr Fondue gekauft. Verursacht das Heizen den Fonduekauf?</li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 6 — Diagramm-Kritik</div>
    <p>Eine Zeitung zeigt ein Kuchendiagramm der Wahlergebnisse mit 11 Parteien. Der grösste Sektor hat 28 %, der kleinste 0.3 %.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Berechne die Winkel dieser beiden Sektoren.</li>
      <li>Nenne zwei konkrete Probleme dieser Darstellung und schlage eine bessere vor.</li>
    </ol>
  </div>


  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 1 — Histogramm konstruieren</div>
    <ol type="a">
      <li>\\(\\sqrt{25} = 5\\) Klassen.</li>
      <li>min = 158, max = 189, Spannweite 31. \\(31/5 = 6.2\\), aufgerundet auf die Klassenbreite <strong>7 cm</strong>. Klassen: [158; 165[, [165; 172[, [172; 179[, [179; 186[, [186; 193[. Andere Einteilungen sind auch möglich, zum Beispiel ab 155 mit Breite 7 oder 8.</li>
      <li>Klassenhäufigkeiten: 2, 8, 8, 5, 2 (Kontrolle: Summe 25).
      <svg viewBox="0 0 460 215" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Histogramm der Körpergrössen mit den Häufigkeiten 2, 8, 8, 5 und 2" style="display:block;max-width:95mm;width:100%;height:auto;margin:2mm 0">
        <rect x="50" y="132" width="70" height="28" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="85" y="127" font-size="14" text-anchor="middle" font-weight="600">2</text>
        <rect x="120" y="48" width="70" height="112" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="155" y="43" font-size="14" text-anchor="middle" font-weight="600">8</text>
        <rect x="190" y="48" width="70" height="112" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="225" y="43" font-size="14" text-anchor="middle" font-weight="600">8</text>
        <rect x="260" y="90" width="70" height="70" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="295" y="85" font-size="14" text-anchor="middle" font-weight="600">5</text>
        <rect x="330" y="132" width="70" height="28" fill="#dbeafe" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="365" y="127" font-size="14" text-anchor="middle" font-weight="600">2</text>
        <line x1="50" y1="160" x2="400" y2="160" stroke="#1f2937" stroke-width="1.5"/>
        <line x1="50" y1="160" x2="50" y2="38" stroke="#1f2937" stroke-width="1.5"/>
        <line x1="46" y1="160" x2="50" y2="160" stroke="#1f2937" stroke-width="1"/>
        <text x="42" y="164.9" font-size="14" text-anchor="end">0</text>
        <line x1="46" y1="132" x2="50" y2="132" stroke="#1f2937" stroke-width="1"/>
        <text x="42" y="136.9" font-size="14" text-anchor="end">2</text>
        <line x1="46" y1="104" x2="50" y2="104" stroke="#1f2937" stroke-width="1"/>
        <text x="42" y="108.9" font-size="14" text-anchor="end">4</text>
        <line x1="46" y1="76" x2="50" y2="76" stroke="#1f2937" stroke-width="1"/>
        <text x="42" y="80.9" font-size="14" text-anchor="end">6</text>
        <line x1="46" y1="48" x2="50" y2="48" stroke="#1f2937" stroke-width="1"/>
        <text x="42" y="52.9" font-size="14" text-anchor="end">8</text>
        <line x1="50" y1="160" x2="50" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="50" y="181" font-size="14" text-anchor="middle">158</text>
        <line x1="120" y1="160" x2="120" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="120" y="181" font-size="14" text-anchor="middle">165</text>
        <line x1="190" y1="160" x2="190" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="190" y="181" font-size="14" text-anchor="middle">172</text>
        <line x1="260" y1="160" x2="260" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="260" y="181" font-size="14" text-anchor="middle">179</text>
        <line x1="330" y1="160" x2="330" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="330" y="181" font-size="14" text-anchor="middle">186</text>
        <line x1="400" y1="160" x2="400" y2="165" stroke="#1f2937" stroke-width="1"/>
        <text x="400" y="181" font-size="14" text-anchor="middle">193</text>
        <text x="225" y="200" font-size="14" text-anchor="middle">Körpergrösse [cm]</text>
        <text x="24" y="30" font-size="14">Häufigkeit</text>
      </svg>
      </li>
      <li><strong>Annähernd symmetrisch und unimodal</strong> mit einem breiten Gipfel von 165 bis 179 cm.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 2 — Aussagen beurteilen</div>
    <ol type="a">
      <li><strong>Wahr.</strong> Das Merkmal ist kategorial. Die Balken stehen mit Lücken, in der Reihenfolge der Stufen.</li>
      <li><strong>Falsch.</strong> Ein Boxplot braucht Zahlen auf einer Skala. Zwischen den Stufen gibt es keine messbaren Abstände.</li>
      <li><strong>Wahr.</strong> \\(\\tfrac{102}{240} = 0.425\\), Winkel \\(0.425 \\cdot 360° = 153°\\).</li>
      <li><strong>Falsch.</strong> Mit Stufen kann man nicht rechnen. Erst wenn jemand den Stufen Zahlen zuordnet, entsteht ein Mittelwert, und er hängt von dieser Zuordnung ab.</li>
      <li><strong>Wahr.</strong> \\(\\tfrac{66 + 102}{240} = \\tfrac{168}{240} = 0.70\\), also genau 70 %.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 3 — Verteilungsform</div>
    <ol type="a">
      <li><strong>Rechtsschief</strong> — viele haben wenig, einzelne sehr viel. Das ergibt einen langen Schwanz nach rechts.</li>
      <li><strong>Bimodal</strong> — ein Gipfel bei den Kindern, einer bei den Erwachsenen.</li>
      <li><strong>Symmetrisch und unimodal</strong> — die Maschine trifft den Sollwert meist gut, kleine Abweichungen nach oben und unten sind etwa gleich häufig.</li>
      <li>Keine dieser Formen — die Augenfarbe ist kategorial und hat keine Zahlenachse. Es passt ein Balken- oder Kuchendiagramm, kein Histogramm.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 4 — Zuordnen</div>
    <ol type="a">
      <li><strong>A gehört zu 3:</strong> symmetrisch, viele Werte in der Mitte, darum eine kurze Box. <strong>B gehört zu 4:</strong> symmetrisch, aber viele Werte aussen, darum eine lange Box. <strong>C gehört zu 2:</strong> rechtsschief, der Median liegt links und der obere Whisker ist lang.</li>
      <li>Übrig bleibt Boxplot 1. Er ist <strong>linksschief</strong>: Die Säulen sind rechts hoch und werden nach links immer niedriger.</li>
      <li>Die <strong>zwei Gipfel</strong>. Der Boxplot zeigt nur fünf Kennzahlen. Er verrät nicht, dass um den Median herum fast keine Werte liegen.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 5 — Streudiagramm</div>
    <ol type="a">
      <li>Jeder Tag ist ein Punkt, zum Beispiel \\((-4 \\mid 62)\\).
      <svg viewBox="0 0 470 254" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Streudiagramm: fallende Punktwolke von minus 4 Grad und 62 Kilowattstunden bis 14 Grad und 15 Kilowattstunden, ein Punkt bei 5 Grad und 12 Kilowattstunden liegt weit darunter" style="display:block;max-width:95mm;width:100%;height:auto;margin:2mm 0">
        <line x1="60" y1="210" x2="460" y2="210" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="214" font-size="12" text-anchor="end">0</text>
        <line x1="60" y1="183" x2="460" y2="183" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="187" font-size="12" text-anchor="end">10</text>
        <line x1="60" y1="156" x2="460" y2="156" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="160" font-size="12" text-anchor="end">20</text>
        <line x1="60" y1="129" x2="460" y2="129" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="133" font-size="12" text-anchor="end">30</text>
        <line x1="60" y1="102" x2="460" y2="102" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="106" font-size="12" text-anchor="end">40</text>
        <line x1="60" y1="75" x2="460" y2="75" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="79" font-size="12" text-anchor="end">50</text>
        <line x1="60" y1="48" x2="460" y2="48" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="52" font-size="12" text-anchor="end">60</text>
        <line x1="60" y1="21" x2="460" y2="21" stroke="#d6d3cb" stroke-width="0.8"/>
        <text x="52" y="25" font-size="12" text-anchor="end">70</text>
        <line x1="60" y1="210" x2="60" y2="215" stroke="#1f2937" stroke-width="1"/>
        <text x="60" y="229" font-size="12" text-anchor="middle">−5</text>
        <line x1="160" y1="210" x2="160" y2="215" stroke="#1f2937" stroke-width="1"/>
        <text x="160" y="229" font-size="12" text-anchor="middle">0</text>
        <line x1="260" y1="210" x2="260" y2="215" stroke="#1f2937" stroke-width="1"/>
        <text x="260" y="229" font-size="12" text-anchor="middle">5</text>
        <line x1="360" y1="210" x2="360" y2="215" stroke="#1f2937" stroke-width="1"/>
        <text x="360" y="229" font-size="12" text-anchor="middle">10</text>
        <line x1="460" y1="210" x2="460" y2="215" stroke="#1f2937" stroke-width="1"/>
        <text x="460" y="229" font-size="12" text-anchor="middle">15</text>
        <line x1="60" y1="210" x2="460" y2="210" stroke="#1f2937" stroke-width="1.5"/>
        <line x1="60" y1="210" x2="60" y2="16" stroke="#1f2937" stroke-width="1.5"/>
        <circle cx="80" cy="42.6" r="4" fill="#3b82f6"/>
        <circle cx="140" cy="61.5" r="4" fill="#3b82f6"/>
        <circle cx="200" cy="80.4" r="4" fill="#3b82f6"/>
        <circle cx="240" cy="85.8" r="4" fill="#3b82f6"/>
        <circle cx="260" cy="177.6" r="4" fill="#b3261e"/>
        <circle cx="280" cy="110.1" r="4" fill="#3b82f6"/>
        <circle cx="340" cy="129" r="4" fill="#3b82f6"/>
        <circle cx="380" cy="145.2" r="4" fill="#3b82f6"/>
        <circle cx="440" cy="169.5" r="4" fill="#3b82f6"/>
        <text x="260" y="248" font-size="12" text-anchor="middle">Aussentemperatur [°C]</text>
        <text x="16" y="110" font-size="12" text-anchor="middle" transform="rotate(-90, 16, 110)">Heizenergie [kWh]</text>
      </svg>
      </li>
      <li>Je wärmer es draussen ist, desto weniger Heizenergie braucht das Haus. Es ist ein <strong>negativer Zusammenhang</strong>, die Punkte liegen fast auf einer Geraden.</li>
      <li>Der Punkt \\((5 \\mid 12)\\). Bei etwa 5 °C wären rund 40 kWh zu erwarten. Vielleicht war niemand zu Hause und die Heizung war heruntergestellt. Das Diagramm zeigt die Abweichung, nicht den Grund.</li>
      <li>Nein. Hinter beidem steckt eine dritte Grösse: Bei Kälte wird mehr geheizt und auch mehr Fondue gegessen. Ein Zusammenhang allein beweist keine Ursache.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 6 — Diagramm-Kritik</div>
    <ol type="a">
      <li>\\(0.28 \\cdot 360° = 100.8°\\) und \\(0.003 \\cdot 360° = 1.08°\\).</li>
      <li>Mögliche Probleme:
        <ul style="margin:1mm 0 0 5mm">
          <li>11 Sektoren sind zu viele. Ein Sektor von rund 1° ist praktisch unsichtbar.</li>
          <li>Die Beschriftung hat keinen Platz. Mit einer Legende muss man elf Farben hin und her vergleichen.</li>
          <li>Ähnlich grosse Sektoren lassen sich schlecht vergleichen. Das Auge vergleicht Längen besser als Winkel.</li>
        </ul>
        Besser: ein <strong>Balkendiagramm</strong>, Parteien nach Grösse geordnet. So sind alle Werte direkt vergleichbar.</li>
    </ol>
  </div>
'''


# ════════════════════════════════════════════════════════════════════
# G4-3 — Masszahlen
# ════════════════════════════════════════════════════════════════════
G4_3 = dict(themenseite='g4-3-masszahlen.html', nr='4.3', thema_titel='Masszahlen')

G4_3_HANDOUT = '''  <h2>1. Lagemasse — wo liegt die Mitte?</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definitionen</div>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>Mittelwert</strong> \\(\\bar{x}\\) = Summe aller Werte geteilt durch ihre Anzahl: \\[\\bar{x} = \\dfrac{1}{n}\\sum_{i=1}^{n} x_i\\]</li>
      <li><strong>Median</strong> \\(\\tilde{x}\\) = mittlerer Wert der <em>sortierten</em> Liste. Ungerades \\(n\\): Wert an Position \\(\\frac{n+1}{2}\\). Gerades \\(n\\): Mittelwert der Werte an den Positionen \\(\\frac{n}{2}\\) und \\(\\frac{n}{2}+1\\).</li>
      <li><strong>Modus</strong> \\(\\hat{x}\\) = häufigster Wert. Geht auch für Daten ohne Reihenfolge (nominal). Es kann mehrere Modi geben (bei zwei: <em>bimodal</em>, allgemein <em>multimodal</em>). Kommt jeder Wert gleich oft vor, gibt es keinen Modus.</li>
      <li><strong>Häufigkeitstabelle:</strong> Jeder Wert zählt so oft, wie er vorkommt. Summe = Wert mal Anzahl, geteilt durch die Anzahl aller Werte \\(n\\).</li>
      <li><strong>Fehlender Wert:</strong> Mittelwert mal Anzahl = Summe. Davon die bekannten Werte abziehen.</li>
    </ul>
  </div>

  <h3>Wann welches Lagemass?</h3>
  <table class="ftb-tabelle">
    <thead><tr><th>Situation</th><th>besser geeignet</th></tr></thead>
    <tbody>
      <tr><td class="li">Symmetrische Verteilung, keine Ausreisser</td><td>Mittelwert</td></tr>
      <tr><td class="li">Schiefe Verteilung oder Ausreisser</td><td>Median</td></tr>
      <tr><td class="li">Gefragt ist eine Summe (Jahresbedarf, Gesamtkosten)</td><td>Mittelwert</td></tr>
      <tr><td class="li">Kategorien ohne Reihenfolge; Frage nach dem häufigsten Wert</td><td>Modus</td></tr>
      <tr><td class="li">Kategorien mit Reihenfolge (schlecht, genügend, gut)</td><td>Median oder Modus</td></tr>
    </tbody>
  </table>


  <h2>2. Streumasse — wie breit verteilt?</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Definitionen</div>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>Spannweite</strong> \\(R = x_{\\max} - x_{\\min}\\). Hängt nur von den zwei Randwerten ab.</li>
      <li><strong>Standardabweichung</strong> \\(s\\) = typische Abweichung vom Mittelwert: \\[s = \\sqrt{\\dfrac{1}{n-1}\\sum_{i=1}^{n}(x_i - \\bar{x})^2}\\] (Quadratwurzel der <em>Varianz</em> \\(s^2\\)).</li>
      <li><strong>Quartile</strong> \\(Q_1\\), \\(Q_2 = \\tilde{x}\\), \\(Q_3\\) teilen die sortierte Liste in vier Teile mit je rund einem Viertel der Werte. \\(Q_1\\) ist der Median der unteren Hälfte, \\(Q_3\\) der Median der oberen Hälfte. Bei ungeradem \\(n\\) gehört der Median zu keiner Hälfte.</li>
      <li><strong>Quartilsdifferenz</strong> \\(\\text{QD} = Q_3 - Q_1\\) — Breite der mittleren 50 % der Daten (= Boxbreite im Boxplot).</li>
      <li><strong>Faustregel für Ausreisser:</strong> Ein Wert gilt als Ausreisser, wenn er unter \\(Q_1 - 1.5 \\cdot \\text{QD}\\) oder über \\(Q_3 + 1.5 \\cdot \\text{QD}\\) liegt.</li>
    </ul>
  </div>

  <div class="block block-tipp">
    <div class="block-titel"><span>💡 Warum \\(n-1\\) statt \\(n\\) bei der Standardabweichung?</span></div>
    <p>Bei einer <em>Stichprobe</em> liefert die Division durch \\(n-1\\) eine bessere Schätzung der wahren Streuung in der Grundgesamtheit. So rechnen wir hier immer (Funktion <code>STABW.S</code>). Bei einer Vollerhebung teilt man durch \\(n\\) (<code>STABW.N</code>).</p>
  </div>


  <h2>3. Tabellenkalkulation</h2>

  <table class="ftb-tabelle">
    <thead><tr><th>Masszahl</th><th>Excel/Calc deutsch</th><th>Englisch</th></tr></thead>
    <tbody>
      <tr><td class="li">Mittelwert</td><td>=MITTELWERT(A1:A100)</td><td>=AVERAGE(...)</td></tr>
      <tr><td class="li">Median</td><td>=MEDIAN(A1:A100)</td><td>=MEDIAN(...)</td></tr>
      <tr><td class="li">Modus</td><td>=MODUS.EINF(A1:A100)</td><td>=MODE(...)</td></tr>
      <tr><td class="li">Standardabweichung</td><td>=STABW.S(A1:A100)</td><td>=STDEV.S(...)</td></tr>
      <tr><td class="li">Q1</td><td>=QUARTILE.INKL(...;1)</td><td>=QUARTILE.INC(...;1)</td></tr>
      <tr><td class="li">Q3</td><td>=QUARTILE.INKL(...;3)</td><td>=QUARTILE.INC(...;3)</td></tr>
    </tbody>
  </table>


  <h2>4. Robustheit — Mittelwert oder Median?</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Robustheit</div>
    <p>Eine Kennzahl heisst <strong>robust</strong>, wenn sie durch einzelne Extremwerte (Ausreisser) <em>kaum verändert</em> wird.</p>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>Median</strong> — robust. Verschieben einzelner Werte ändert die Mitte der sortierten Liste kaum.</li>
      <li><strong>Mittelwert</strong> — nicht robust. Jeder Wert geht mit voller Stärke in die Summe ein.</li>
      <li>Streumasse: Die <strong>Quartilsdifferenz</strong> ist robust, <strong>Standardabweichung</strong> und <strong>Spannweite</strong> sind es nicht.</li>
    </ul>
  </div>

  <div class="block block-tipp">
    <div class="block-titel">💡 Faustregel zur Lagemass-Wahl</div>
    <p>Mittelwert und Median <em>weit auseinander</em>: schief, oft mit Ausreissern, Median bevorzugen. Mittelwert grösser: <strong>rechtsschief</strong>, kleiner: <strong>linksschief</strong>. <em>Nahe beieinander</em> (Unterschied bis etwa \\(0.3 \\cdot s\\)): spricht für eine annähernd symmetrische Verteilung.</p>
  </div>


  <h2>5. Zusammenhang mit dem Boxplot (Kapitel 4.2)</h2>

  <p>Die fünf Zahlen jedes Boxplots sind genau die Masszahlen aus diesem Kapitel:</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Element</th><th>Wert</th></tr></thead>
    <tbody>
      <tr><td class="li">linker Whisker</td><td>Minimum</td></tr>
      <tr><td class="li">Box-links</td><td>\\(Q_1\\)</td></tr>
      <tr><td class="li">Mittellinie</td><td>Median \\(\\tilde{x}\\)</td></tr>
      <tr><td class="li">Box-rechts</td><td>\\(Q_3\\)</td></tr>
      <tr><td class="li">rechter Whisker</td><td>Maximum</td></tr>
      <tr><td class="li">Boxbreite</td><td>QD = \\(Q_3 - Q_1\\)</td></tr>
    </tbody>
  </table>

  <div class="block block-tipp">
    <div class="block-titel">💡 Whisker — zwei verbreitete Konventionen</div>
    <p>In diesem Lehrmittel reichen die Whisker bis zum tatsächlichen Minimum bzw. Maximum.
    In Excel, R, Matplotlib und vielen Statistik-Programmen werden die Whisker dagegen oft
    nur bis zu den <em>Datenpunkten innerhalb 1.5·QD</em> ab Box-Rand gezogen
    (Tukey-Konvention); Werte ausserhalb heissen <strong>Ausreisser</strong> und werden einzeln
    als Punkte eingezeichnet. Beide Konventionen sind gebräuchlich — beim Vergleichen
    von Boxplots immer prüfen, welche verwendet wurde.</p>
  </div>

  <div class="merksatz">
    <strong>🎯 Merksatz:</strong> Eine Stichprobe ist erst dann beschrieben, wenn man <em>beide</em> Aspekte angibt: <strong>Lage</strong> (Mitte) und <strong>Streuung</strong> (Breite). Mittelwert und Standardabweichung gehen zusammen — Median und Quartilsdifferenz gehen zusammen. Die Paare nicht mischen.
  </div>

  <div class="block block-fehler">
    <div class="block-titel">⚠ Häufige Fehlerquellen</div>
    <ul style="margin:2mm 0 0 6mm">
      <li><strong>\\(n\\) oder \\(n-1\\) in der Standardabweichung</strong> — <code>STABW.S</code> teilt durch \\(n-1\\) (Stichprobe), <code>STABW.N</code> durch \\(n\\) (Vollerhebung).</li>
      <li><strong>Median ohne Sortierung</strong> — der Median ist der mittlere Wert der <em>sortierten</em> Liste. Ohne Sortieren ist der abgelesene Wert meistens falsch.</li>
      <li><strong>Quartile von Hand und in Excel</strong> — die Rechnung von Hand (Median der Hälften) und Excels <code>QUARTILE.INKL</code> (lineare Interpolation) können unterschiedliche Werte liefern, besonders bei kleinen Stichproben.</li>
      <li><strong>Mittelwert von Daten ohne Reihenfolge</strong> — bei Postleitzahlen oder Lieblingsfächern ist der Mittelwert sinnlos. Modus verwenden.</li>
      <li><strong>Unmögliche Werte</strong> — Mittelwert und Median liegen zwischen dem kleinsten und dem grössten Wert. \\(s\\) ist nie negativ und nie grösser als die Spannweite. \\(s = 0\\) heisst: Alle Werte sind gleich.</li>
    </ul>
  </div>
'''

G4_3_FORMELAUSZUG = '''  <h2>Lagemasse</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Mass</th><th>Symbol</th><th>Berechnung</th></tr></thead>
    <tbody>
      <tr><td class="li">Mittelwert</td><td>\\(\\bar{x}\\)</td><td>\\(\\bar{x} = \\dfrac{1}{n}\\sum x_i\\)</td></tr>
      <tr><td class="li">Median (n ungerade)</td><td>\\(\\tilde{x}\\)</td><td>Wert an Position \\(\\frac{n+1}{2}\\) der sortierten Liste</td></tr>
      <tr><td class="li">Median (n gerade)</td><td>\\(\\tilde{x}\\)</td><td>Mittelwert der Werte an Positionen \\(\\frac{n}{2}\\) und \\(\\frac{n}{2}+1\\)</td></tr>
      <tr><td class="li">Modus</td><td>\\(\\hat{x}\\)</td><td>häufigster Wert (mehrere Modi: <em>multimodal</em>)</td></tr>
    </tbody>
  </table>

  <h2>Streumasse</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Mass</th><th>Symbol</th><th>Formel</th></tr></thead>
    <tbody>
      <tr><td class="li">Spannweite</td><td>\\(R\\)</td><td>\\(R = x_{\\max} - x_{\\min}\\)</td></tr>
      <tr><td class="li">Varianz</td><td>\\(s^2\\)</td><td>\\(s^2 = \\dfrac{1}{n-1}\\sum (x_i - \\bar{x})^2\\)</td></tr>
      <tr><td class="li">Standardabweichung</td><td>\\(s\\)</td><td>\\(s = \\sqrt{s^2}\\)</td></tr>
      <tr><td class="li">Quartilsdifferenz (IQR)</td><td>QD</td><td>\\(\\text{QD} = Q_3 - Q_1\\)</td></tr>
      <tr><td class="li">Ausreisser (Faustregel)</td><td></td><td>unter \\(Q_1 - 1.5 \\cdot \\text{QD}\\) oder über \\(Q_3 + 1.5 \\cdot \\text{QD}\\)</td></tr>
      <tr><td class="li">Boxplot, fünf Zahlen</td><td></td><td>\\(x_{\\min}\\), \\(Q_1\\), \\(\\tilde{x}\\), \\(Q_3\\), \\(x_{\\max}\\)</td></tr>
    </tbody>
  </table>

  <h2>Tabellenkalkulation</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Mass</th><th>deutsch</th><th>englisch</th></tr></thead>
    <tbody>
      <tr><td class="li">Mittelwert</td><td>=MITTELWERT(A:A)</td><td>=AVERAGE(A:A)</td></tr>
      <tr><td class="li">Median</td><td>=MEDIAN(A:A)</td><td>=MEDIAN(A:A)</td></tr>
      <tr><td class="li">Modus</td><td>=MODUS.EINF(A:A)</td><td>=MODE(A:A)</td></tr>
      <tr><td class="li">Standardabw. (Stichprobe)</td><td>=STABW.S(A:A)</td><td>=STDEV.S(A:A)</td></tr>
      <tr><td class="li">1. Quartil</td><td>=QUARTILE.INKL(A:A;1)</td><td>=QUARTILE.INC(A:A;1)</td></tr>
      <tr><td class="li">3. Quartil</td><td>=QUARTILE.INKL(A:A;3)</td><td>=QUARTILE.INC(A:A;3)</td></tr>
    </tbody>
  </table>

  <h2>Faustregel zur Lagemass-Wahl</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Verteilung</th><th>Lagemass</th><th>passendes Streumass</th></tr></thead>
    <tbody>
      <tr><td class="li">symmetrisch, ohne Ausreisser</td><td>Mittelwert \\(\\bar{x}\\)</td><td>Standardabweichung \\(s\\)</td></tr>
      <tr><td class="li">schief oder mit Ausreissern</td><td>Median \\(\\tilde{x}\\)</td><td>Quartilsdifferenz QD</td></tr>
      <tr><td class="li">Kategorien ohne Reihenfolge (nominal)</td><td>Modus \\(\\hat{x}\\)</td><td>—</td></tr>
    </tbody>
  </table>

  <p style="font-size:8.5pt;color:var(--tinte-2);font-style:italic;margin-top:2mm">Quelle: Anlehnung an „Formeln, Tabellen, Begriffe", Orell Füssli Lehrmittel.</p>
'''

G4_3_TESTE = '''  <h2>Aufgaben</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.5">
    <li class="kein-umbruch">Berechne den Mittelwert von 4, 7, 2, 9, 8.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Berechne den Median von 4, 7, 2, 9, 8.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Berechne den Median von 3, 5, 8, 10.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Bestimme den Modus von 2, 3, 3, 5, 7, 3, 9, 5, 5, 5.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Welches Lagemass passt zu Lieblingsfarben in einer Klasse? Begründe.
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Eine Stichprobe hat \\(\\bar{x} = 50\\), \\(\\tilde{x} = 30\\) und \\(s = 40\\). Welche Form hat die Verteilung wahrscheinlich?
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Wie gross ist die Standardabweichung von 4, 4, 4, 4, 4? Was bedeutet das Ergebnis?
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Berechne die Standardabweichung von 2, 4, 6 (teile durch \\(n-1\\)).
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Welche Excel-Formel berechnet die Standardabweichung der Stichprobe in den Zellen B2 bis B100?
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Sortierte Liste: 1, 2, 3, 4, 5, 6, 7, 8. Bestimme \\(Q_1\\), \\(Q_3\\) und QD.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Sortierte Liste: 10, 12, 14, 18, 22, 27, 30. Bestimme \\(Q_1\\) und \\(Q_3\\). (Hinweis: \\(n\\) ist ungerade.)
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Vier Werte sind bekannt: 5, 8, 9, 12. Der Mittelwert aller fünf Werte ist 9. Wie gross ist der fünfte Wert?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">In einem Betrieb verdienen alle 4500 CHF im Monat ausser der Inhaberin (50 000 CHF). Welches Lagemass beschreibt das typische Einkommen besser?
      <div class="lin-mehr"><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Zwei Datenreihen: P: 3, 5, 6, 6, 10 und Q: 5, 5, 6, 7, 7. Richtig oder falsch?<br>a) Die Mittelwerte sind gleich.<br>b) Der Median von P ist grösser als der Median von Q.<br>c) Q streut weniger als P.<br>d) \\(s_Q = \\sqrt{\\frac{1+1+0+1+1}{5}}\\)
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
    <li class="kein-umbruch">Boxplot: Minimum 5, \\(Q_1 = 12\\), Median 14, \\(Q_3 = 16\\), Maximum 21. Wie gross ist QD? Sind Minimum und Maximum nach der Faustregel Ausreisser?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
    </li>
  </ol>

  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <ol style="margin:2mm 0 0 6mm;line-height:1.7">
    <li>\\(\\bar{x} = (4+7+2+9+8)/5 = 30/5 = \\mathbf{6}\\).</li>
    <li>Sortiert: 2, 4, 7, 8, 9. Mittlere Position (Position 3): \\(\\tilde{x} = \\mathbf{7}\\).</li>
    <li>Die Liste ist schon sortiert, \\(n\\) ist gerade → Mittel der Werte an Position 2 und 3: \\(\\tilde{x} = (5+8)/2 = \\mathbf{6.5}\\).</li>
    <li>Modus = <strong>5</strong> (kommt viermal vor, häufiger als alle anderen Werte).</li>
    <li><strong>Modus</strong> — Farben haben keine Reihenfolge, darum gibt es weder Mittelwert noch Median.</li>
    <li><strong>Rechtsschief</strong>. Der Mittelwert ist deutlich grösser als der Median: Einige sehr grosse Werte ziehen ihn nach oben.</li>
    <li>\\(s = 0\\). Alle Werte sind gleich, es gibt keine Streuung.</li>
    <li>\\(\\bar{x} = (2+4+6)/3 = 4\\). Abweichungen: −2, 0, 2. Quadrate: 4, 0, 4. Summe: 8. \\(s = \\sqrt{8/(3-1)} = \\sqrt{4} = \\mathbf{2}\\).</li>
    <li><code>=STABW.S(B2:B100)</code>, englisch <code>=STDEV.S(B2:B100)</code>.</li>
    <li>Untere Hälfte: 1, 2, 3, 4 → \\(Q_1 = (2+3)/2 = 2.5\\). Obere Hälfte: 5, 6, 7, 8 → \\(Q_3 = (6+7)/2 = 6.5\\). \\(\\text{QD} = 6.5 - 2.5 = \\mathbf{4}\\).</li>
    <li>Der Median ist der Wert an Position 4, also 18. Er gehört zu keiner Hälfte. Untere Hälfte: 10, 12, 14 → \\(Q_1 = 12\\). Obere Hälfte: 22, 27, 30 → \\(Q_3 = 27\\).</li>
    <li>Summe aller fünf Werte: \\(5 \\cdot 9 = 45\\). Bekannt: \\(5+8+9+12 = 34\\). Der fünfte Wert ist \\(45 - 34 = \\mathbf{11}\\).</li>
    <li>Der <strong>Median</strong>: 4500 CHF. Der Mittelwert wird durch den Lohn der Inhaberin stark nach oben gezogen.</li>
    <li>a) richtig, beide 6  b) falsch, beide Mediane sind 6  c) richtig, die Werte von Q liegen viel näher bei 6 (\\(s_P \\approx 2.55\\), \\(s_Q = 1\\))  d) falsch, geteilt wird durch \\(n - 1 = 4\\).</li>
    <li>\\(\\text{QD} = 16 - 12 = \\mathbf{4}\\). Grenzen: \\(12 - 1.5 \\cdot 4 = 6\\) und \\(16 + 1.5 \\cdot 4 = 22\\). Das Minimum 5 liegt unter 6 und ist ein Ausreisser, das Maximum 21 nicht.</li>
  </ol>
'''

G4_3_AUFGABEN = '''  <h2>Aufgaben</h2>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 1 — Klassenarbeit auswerten</div>
    <p>20 Lernende erreichen folgende Punkte: 12, 18, 15, 14, 17, 16, 20, 14, 13, 15, 16, 18, 11, 17, 19, 14, 16, 15, 12, 18.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Bestimme Mittelwert, Median und Modus.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Bestimme \\(Q_1\\), \\(Q_3\\) und die Quartilsdifferenz.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Bestimme die Standardabweichung mit dem Rechner oder der Tabellenkalkulation.
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
      <li>Beschreibe die Verteilung kurz.
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 2 — Robustheit bei Ausreisser</div>
    <p>Eine Stichprobe hat die 7 Werte 4, 4, 5, 5, 6, 6, 7. Ein achter Wert kommt dazu: <strong>50</strong> (Tippfehler oder Ausreisser).</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Berechne den Mittelwert <em>vor</em> und <em>nach</em> dem Hinzufügen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Bestimme den Median <em>vor</em> und <em>nach</em> dem Hinzufügen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Bestimme Spannweite und Quartilsdifferenz vor und nach dem Hinzufügen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Welche dieser vier Masszahlen sind robust? Begründe mit deinen Zahlen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 3 — Velos im Haushalt</div>
    <p>In 25 Haushalten wurde gezählt, wie viele Velos es gibt.</p>
    <table class="ftb-tabelle">
      <tbody>
        <tr><td class="li">Anzahl Velos</td><td>0</td><td>1</td><td>2</td><td>3</td><td>4</td></tr>
        <tr><td class="li">Anzahl Haushalte</td><td>2</td><td>3</td><td>9</td><td>10</td><td>1</td></tr>
      </tbody>
    </table>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Bestimme Modus, Median und Mittelwert.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Bestimme \\(Q_1\\), \\(Q_3\\) und die Quartilsdifferenz.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Berechne die Standardabweichung.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Jemand rechnet \\(\\frac{0+1+2+3+4}{5} = 2\\) für den Mittelwert. Was ist daran falsch?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 4 — Kurierfahrten</div>
    <p>Ein Kurier fährt an fünf Tagen 42, 55, 48, 61 und 44 km.</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Wie viele Kilometer muss er am sechsten Tag fahren, damit der Mittelwert aller sechs Tage 52 km ist?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Für welche Strecken am sechsten Tag ist der Median 51.5 km?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Eine Kollegin fährt an drei Tagen im Mittel 70 km. Wie gross ist der Mittelwert der acht Tage (seine fünf und ihre drei)? Warum ist er nicht 60 km?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 5 — Kann das stimmen?</div>
    <p>In Spalte A stehen die Nummern 1 bis 200, in Spalte B (B2 bis B201) die Längen von 200 Schrauben in mm. Die Auswertung der Längen zeigt:</p>
    <table class="ftb-tabelle">
      <tbody>
        <tr><td class="li">kleinster Wert</td><td>49.1 mm</td><td class="li">Median</td><td>50.2 mm</td></tr>
        <tr><td class="li">grösster Wert</td><td>51.1 mm</td><td class="li">Standardabweichung</td><td>48.0 mm</td></tr>
        <tr><td class="li">Mittelwert</td><td>50.1 mm</td><td class="li">Quartilsdifferenz</td><td>0.4 mm</td></tr>
      </tbody>
    </table>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>Welche Zahl kann nicht stimmen? Begründe ohne Rechner.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Die Formel lautet <code>=STABW.S(A2:B201)</code>. Erkläre den Fehler und schreibe die richtige Formel auf.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Schreibe die Formel für die Quartilsdifferenz auf.
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
      <li>Richtig gerechnet ist die Standardabweichung 0.35 mm. In welchem Bereich um den Mittelwert liegen typische Schrauben?
      <div class="lin-mehr"><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <div class="block block-aufg">
    <div class="block-titel">🟠 Aufgabe 6 — Zwei Filialen</div>
    <p>Die Bäckereien A und B notieren an 30 Tagen, wie viele Brote sie verkaufen.</p>
    <p style="margin-top:2mm"><strong>Filiale A:</strong> Mittelwert 320, Median 318, Standardabweichung 22, Quartilsdifferenz 30</p>
    <p><strong>Filiale B:</strong> Mittelwert 320, Median 280, Standardabweichung 65, Quartilsdifferenz 50</p>
    <ol type="a" style="margin:2mm 0 0 6mm">
      <li>In welcher Filiale ist der Verkauf gleichmässiger? Begründe.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>In welcher Filiale gibt es Tage mit besonders hohem Verkauf? Begründe aus den Zahlen.
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Welches Lagemass beschreibt einen typischen Tag in Filiale B besser? Warum?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
      <li>Wie viele Brote hat jede Filiale in den 30 Tagen verkauft? Welches Lagemass brauchst du dafür?
      <div class="lin-mehr"><div class="lin"></div><div class="lin"></div></div>
      </li>
    </ol>
  </div>

  <h2 class="neue-seite" style="margin-top:0">Lösungen</h2>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 1 — Klassenarbeit</div>
    <p>Sortiert: 11, 12, 12, 13, 14, 14, 14, 15, 15, 15, 16, 16, 16, 17, 17, 18, 18, 18, 19, 20.</p>
    <ol type="a">
      <li>\\(\\bar{x} = 310/20 = \\mathbf{15.5}\\). Median: \\((15+16)/2 = \\mathbf{15.5}\\). Modus: 14, 15, 16 und 18 kommen je dreimal vor, es gibt vier Modi.</li>
      <li>Untere Hälfte (Positionen 1 bis 10): \\(Q_1 = (14+14)/2 = \\mathbf{14}\\). Obere Hälfte (Positionen 11 bis 20): \\(Q_3 = (17+18)/2 = \\mathbf{17.5}\\). \\(\\text{QD} = 17.5 - 14 = \\mathbf{3.5}\\).</li>
      <li>\\(s \\approx \\mathbf{2.46}\\) Punkte. Kontrolle: Die Summe der quadrierten Abweichungen ist 115, \\(s = \\sqrt{115/19}\\).</li>
      <li>Mittelwert und Median sind gleich, das spricht für eine <strong>annähernd symmetrische</strong> Verteilung. Einen einzelnen klaren Gipfel gibt es nicht. Rund die mittlere Hälfte liegt zwischen 14 und 17.5 Punkten.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 2 — Robustheit</div>
    <ol type="a">
      <li>Vorher: \\(\\bar{x} = 37/7 \\approx 5.29\\). Nachher: \\(\\bar{x} = 87/8 = 10.875\\). Er hat sich mehr als verdoppelt.</li>
      <li>Vorher: 5. Nachher: 4, 4, 5, 5, 6, 6, 7, 50, also \\((5+6)/2 = 5.5\\).</li>
      <li>Spannweite: \\(7 - 4 = 3\\), nachher \\(50 - 4 = 46\\). Quartilsdifferenz vorher: \\(6 - 4 = 2\\) (Hälften 4, 4, 5 und 6, 6, 7). Nachher: \\(6.5 - 4.5 = 2\\) (Hälften 4, 4, 5, 5 und 6, 6, 7, 50).</li>
      <li>Robust sind <strong>Median</strong> (ändert um 0.5) und <strong>Quartilsdifferenz</strong> (bleibt 2). Mittelwert und Spannweite ändern stark.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 3 — Velos im Haushalt</div>
    <ol type="a">
      <li>Modus: 3 Velos (10 Haushalte). Median: Position 13. \\(2+3 = 5\\) und \\(5+9 = 14\\), also liegt Position 13 beim Wert <strong>2</strong>. Mittelwert: \\(\\bar{x} = \\frac{0 \\cdot 2 + 1 \\cdot 3 + 2 \\cdot 9 + 3 \\cdot 10 + 4 \\cdot 1}{25} = \\frac{55}{25} = \\mathbf{2.2}\\).</li>
      <li>Ohne den Median bleiben zwei Hälften mit je 12 Werten. Untere Hälfte: Positionen 6 und 7, beide 2, also \\(Q_1 = 2\\). Obere Hälfte: Positionen 19 und 20, beide 3, also \\(Q_3 = 3\\). \\(\\text{QD} = \\mathbf{1}\\).</li>
      <li>Quadrierte Abweichungen mal Anzahl: \\(2 \\cdot 2.2^2 + 3 \\cdot 1.2^2 + 9 \\cdot 0.2^2 + 10 \\cdot 0.8^2 + 1 \\cdot 1.8^2 = 24\\). \\(s = \\sqrt{24/(25-1)} = \\mathbf{1}\\) Velo.</li>
      <li>So zählt jede Zahl nur einmal. Es sind aber 25 Haushalte, und 3 Velos kommen zehnmal vor, 4 Velos nur einmal. Jeder Wert muss so oft zählen, wie er vorkommt.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 4 — Kurierfahrten</div>
    <ol type="a">
      <li>Summe aller sechs Tage: \\(6 \\cdot 52 = 312\\). Bisher: \\(42+55+48+61+44 = 250\\). Am sechsten Tag: \\(312 - 250 = \\mathbf{62}\\) km.</li>
      <li>Sortiert: 42, 44, 48, 55, 61. Bei sechs Werten ist der Median das Mittel der Werte an den Positionen 3 und 4. \\((48+55)/2 = 51.5\\) ergibt sich, wenn die neue Strecke mindestens 55 km ist: <strong>jede Strecke ab 55 km</strong>.</li>
      <li>Kurier: 250 km an fünf Tagen. Kollegin: \\(3 \\cdot 70 = 210\\) km. \\(\\bar{x} = \\frac{250+210}{8} = \\mathbf{57.5}\\) km. 60 km ist das Mittel aus 50 und 70. Seine fünf Tage zählen aber mehr als ihre drei.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 5 — Kann das stimmen?</div>
    <ol type="a">
      <li>Die <strong>Standardabweichung</strong>. Alle Werte liegen zwischen 49.1 und 51.1 mm, die Spannweite ist 2.0 mm. Die Standardabweichung ist nie grösser als die Spannweite.</li>
      <li>Der Bereich enthält auch Spalte A. Die Nummern 1 bis 200 werden mitgerechnet, darum ist die Streuung so gross. Richtig: <code>=STABW.S(B2:B201)</code>.</li>
      <li><code>=QUARTILE.INKL(B2:B201;3)-QUARTILE.INKL(B2:B201;1)</code></li>
      <li>\\(50.1 - 0.35 = 49.75\\) und \\(50.1 + 0.35 = 50.45\\): typisch zwischen rund 49.8 und 50.5 mm.</li>
    </ol>
  </div>

  <div class="block block-bsp">
    <div class="block-titel">🟢 Lösung 6 — Zwei Filialen</div>
    <ol type="a">
      <li><strong>Filiale A</strong>: kleinere Standardabweichung (22 gegen 65) und kleinere Quartilsdifferenz (30 gegen 50).</li>
      <li><strong>Filiale B</strong>: Der Mittelwert (320) ist viel grösser als der Median (280). Tage mit sehr hohem Verkauf ziehen den Mittelwert nach oben, den Median kaum. Die Verteilung ist <strong>rechtsschief</strong>.</li>
      <li>Der <strong>Median</strong>: An der Hälfte der Tage sind es höchstens 280 Brote. Der Mittelwert 320 ist durch die starken Tage nach oben gezogen.</li>
      <li>Beide gleich viele: \\(30 \\cdot 320 = \\mathbf{9600}\\) Brote. Für eine Summe braucht es den <strong>Mittelwert</strong>, auch bei Filiale B.</li>
    </ol>
  </div>
'''


# ════════════════════════════════════════════════════════════════════
# Generation
# ════════════════════════════════════════════════════════════════════
SPECS = [
    # G4-1
    (G4_1, 'handout',           'Handout',           'Handout — Theorie',           '',                                                                              G4_1_HANDOUT, ''),
    (G4_1, 'formelauszug',      'Formelauszug',      'Formelauszug',                '',                                                                              G4_1_FORMELAUSZUG, FORMELAUSZUG_EXTRA_STYLE),
    (G4_1, 'teste-dich-selbst', 'Teste dich selbst', 'Teste dich selbst',           '15 Grundlagenaufgaben mit Lösungen. Erst rechnen, dann nachschauen.',           G4_1_TESTE, ''),
    (G4_1, 'aufgabenserie',     'Aufgabenserie',     'Aufgabenserie — Anwendungen', 'Sechs Anwendungsaufgaben aus Statistik-Praxis und Empirie. Mit Lösungen.',     G4_1_AUFGABEN, ''),

    # G4-2
    (G4_2, 'handout',           'Handout',           'Handout — Theorie',           '',                                                                              G4_2_HANDOUT, ''),
    (G4_2, 'formelauszug',      'Formelauszug',      'Formelauszug',                '',                                                                              G4_2_FORMELAUSZUG, FORMELAUSZUG_EXTRA_STYLE),
    (G4_2, 'teste-dich-selbst', 'Teste dich selbst', 'Teste dich selbst',           '15 Grundlagenaufgaben mit Lösungen. Löse sie auf einem separaten Blatt und schau erst dann nach.',           G4_2_TESTE, ''),
    (G4_2, 'aufgabenserie',     'Aufgabenserie',     'Aufgabenserie — Anwendungen', 'Sechs Anwendungsaufgaben zu Diagrammen. Löse sie auf einem separaten Blatt (Häuschenpapier). Die Lösungen stehen nach den Aufgaben.', G4_2_AUFGABEN, ''),

    # G4-3
    (G4_3, 'handout',           'Handout',           'Handout — Theorie',           '',                                                                              G4_3_HANDOUT, ''),
    (G4_3, 'formelauszug',      'Formelauszug',      'Formelauszug',                '',                                                                              G4_3_FORMELAUSZUG, FORMELAUSZUG_EXTRA_STYLE),
    (G4_3, 'teste-dich-selbst', 'Teste dich selbst', 'Teste dich selbst',           '15 Grundlagenaufgaben mit Lösungen. Erst rechnen, dann nachschauen.',           G4_3_TESTE, ''),
    (G4_3, 'aufgabenserie',     'Aufgabenserie',     'Anwendungsaufgaben — Masszahlen', 'Sechs Anwendungsaufgaben aus Praxis und Tabellenkalkulation. Mit Lösungen.',   G4_3_AUFGABEN, ''),
]


THEMA_DIR = {
    'g4-1-grundlagen.html':  'g4-1-grundlagen',
    'g4-2-diagramme.html':   'g4-2-diagramme',
    'g4-3-masszahlen.html':  'g4-3-masszahlen',
}

if __name__ == '__main__':
    base = 'downloads/grundlagen'
    written = 0
    for thema, slug, druck_titel, druck_titel_h1, subtitle, body, extra_style in SPECS:
        out_dir = os.path.join(base, THEMA_DIR[thema['themenseite']])
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f'{slug}.html')
        # Formelauszug nutzt scale 0.95 wie in g5-1, sonst 1.0
        mj_scale = 0.95 if slug == 'formelauszug' else 1.0
        html = render(
            druck_titel=druck_titel,
            druck_titel_h1=druck_titel_h1,
            themenseite=thema['themenseite'],
            nr=thema['nr'],
            thema_titel=thema['thema_titel'],
            body=body,
            subtitle=subtitle,
            extra_style=extra_style,
            mj_scale=mj_scale,
        )
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(html)
        written += 1
        print(f'  {out_path}')
    print(f'\n{written} Druckseiten geschrieben.')
